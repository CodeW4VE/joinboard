"""joinboard as W4VE runs it: a real process behind a real WorkerHost.

The guardian is a fake that records what would reach the console and answers
`players()` and `community()` the way W4VE's does. Console lines are copied
from a real server. Needs a W4VE checkout: ../w4ve, or W4VE=/path/to/w4ve.
"""
import json
import os
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
W4VE = Path(os.environ.get("W4VE") or ROOT.parent / "w4ve")
sys.path.insert(0, str(W4VE))
os.environ["PYTHONPATH"] = os.pathsep.join([str(W4VE / "sdk" / "python"), os.environ.get("PYTHONPATH", "")])

try:
    import worker  # noqa: E402
except ImportError:                       # pragma: no cover
    worker = None

P = "[05:33:42] [Server thread/INFO]: "


class FakeLink:
    def board(self):
        return {"you": "i_smp", "servers": [
            {"instance": "i_smp", "name": "smp", "color": "red", "label": "SMP", "players": []},
            {"instance": "i_cmp", "name": "cmp", "color": "gold", "label": "CMP",
             "players": [{"name": "load", "uuid": "", "bot": True}]}]}


class FakeGuardian:
    def __init__(self):
        self.sent = []
        self.community = FakeLink()
        self.online = []
        outer = self

        class Proc:
            state = "running"
            ready = True

            def send(self, command):
                outer.sent.append(command)
                return True, "sent"
        self.watched = {"server": Proc()}

    def online_players(self):
        return self.online

    def log(self, line):
        pass


@unittest.skipIf(worker is None, "no W4VE checkout at %s" % W4VE)
class AsW4VERunsIt(unittest.TestCase):
    def setUp(self):
        worker.HANDSHAKE_TIMEOUT = 8
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        folder = self.root / "w4ve" / "plugins" / "joinboard"
        shutil.copytree(ROOT, folder, ignore=shutil.ignore_patterns("tests", ".git", "__pycache__"))
        manifest = (folder / "w4ve.plugin.toml").read_text()
        manifest = manifest.replace('command = ["python3", "main.py"]', 'command = ["%s", "main.py"]' % sys.executable)
        manifest = manifest.replace('community = ""', 'community = "MineWave"')
        manifest = manifest.replace('random_file = ""', 'random_file = "motd.txt"')
        manifest = manifest.replace('languages_file = ""', 'languages_file = "langs.json"')
        (folder / "w4ve.plugin.toml").write_text(manifest)
        (self.root / "motd.txt").write_text("Spawn proof your shit\n")
        (self.root / "langs.json").write_text(json.dumps({"native": {"da": 3}}))
        self.guardian = FakeGuardian()
        self.host = worker.WorkerHost(self.root, guardian=self.guardian)
        started, problems = self.host.load(folder.parent)
        self.assertEqual(problems, [])
        self.addCleanup(self.host.stop_all)

    def said(self, before=0, timeout=8):
        deadline = time.time() + timeout
        while len(self.guardian.sent) <= before and time.time() < deadline:
            time.sleep(0.05)
        self.assertGreater(len(self.guardian.sent), before, "nothing reached the console")
        return self.guardian.sent[-1]

    def test_a_person_joining_gets_the_board_in_one_tellraw(self):
        self.guardian.online = [{"name": "TVTvirus", "uuid": "a" * 32, "bot": False}]
        self.host.console_line(P + "TVTvirus[/1.2.3.4:5678] logged in with entity id 1 at (0, 64, 0)")
        command = self.said()
        self.assertTrue(command.startswith("tellraw TVTvirus "), command)
        text = json.loads(command[len("tellraw TVTvirus "):])
        flat = json.dumps(text, ensure_ascii=False)
        self.assertIn("velkommen til ", flat)                    # the language from langs.json
        self.assertIn("Danish · native language of 3 members", flat)
        self.assertIn("Spawn proof your shit", flat)
        self.assertIn('"value": "/server cmp"', flat)
        self.assertEqual(len(self.guardian.sent), 1)

    def test_a_carpet_bot_joining_gets_nothing(self):
        self.guardian.online = [{"name": "gmf_nether", "uuid": "", "bot": True}]
        self.host.console_line(P + "gmf_nether[local] logged in with entity id 3 at (0, 64, 0)")
        time.sleep(1.5)
        self.assertEqual(self.guardian.sent, [])

    def test_typing_it_in_chat_shows_it_again_and_the_console_gets_text(self):
        self.host.console_line(P + "<TVTvirus> !!joinboard")
        self.assertTrue(self.said().startswith("tellraw TVTvirus "))
        claimed, lines = self.host.command("!!joinboard")
        self.assertTrue(claimed)
        self.assertIn("Admin, velkommen til MineWave!", lines)
        self.assertIn("○ CMP  1 bot", lines)


if __name__ == "__main__":
    unittest.main()
