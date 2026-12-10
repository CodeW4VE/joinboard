"""What joinboard shows, from the config and what W4VE answered."""
import datetime
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import board  # noqa: E402
from greetings import GREETINGS  # noqa: E402


def plain(component):
    if isinstance(component, list):
        return "".join(plain(c) for c in component)
    return component.get("text", "") + "".join(plain(c) for c in component.get("extra", []))


def find(component, text):
    """The part whose own text is `text`."""
    if component.get("text") == text:
        return component
    for child in component.get("extra", []):
        found = find(child, text)
        if found:
            return found
    return None


HUMAN = {"name": "Alex", "uuid": "a" * 32, "bot": False}
SALT = {"name": "Steve", "uuid": "b" * 32, "bot": False}
BOTS = [{"name": "bot_%d" % i, "uuid": "", "bot": True} for i in range(6)]
BOARD = {"you": "i_smp", "servers": [
    {"instance": "i_cmp", "name": "cmp", "color": "gold", "label": "CMP", "players": [{"name": "load", "uuid": "", "bot": True}]},
    {"instance": "i_mirror", "name": "mirror", "color": "light_purple", "label": "MIRROR", "players": None},
    {"instance": "i_plugins", "name": "plugins", "color": "aqua", "label": "PLUGINS", "players": []},
    {"instance": "i_smp", "name": "smp", "color": "red", "label": "SMP", "players": []},
    {"instance": "i_cmp2", "name": "cmp2", "color": "green", "label": "CMP2", "players": []},
]}


class Settings(unittest.TestCase):
    def test_defaults_fill_in_and_wrong_types_fall_back(self):
        cfg = board.settings({"lines": "welcome", "languages": [1], "community": "MineWave"})
        self.assertEqual(cfg["lines"], board.DEFAULTS["lines"])
        self.assertEqual(cfg["languages"], {"en": 1})
        self.assertEqual(cfg["community"], "MineWave")
        self.assertEqual(cfg["server_command"], "/server {name}")


class Welcome(unittest.TestCase):
    def test_every_greeting_has_the_name_once_and_no_section_signs(self):
        for code, (language, template) in GREETINGS.items():
            self.assertEqual(template.count("{name}"), 1, code)
            self.assertNotIn("§", template, code)

    def test_word_order_is_the_language_s_and_the_name_is_coloured(self):
        line = board.welcome("TVTvirus", "MineWave", {"eu": 1})
        self.assertEqual(plain(line), "TVTvirus, ongi etorri MineWave-ra!")
        self.assertEqual(find(line, "MineWave")["color"], "aqua")
        self.assertEqual(plain(board.welcome("TVTvirus", "MineWave", {"ja": 1})), "TVTvirus, MineWaveへようこそ!")

    def test_weights_follow_the_counts_and_aliases_fold_in(self):
        weights, unknown = board.language_weights({"es": 10, "ES": 2, "ua": 1, "zz": 3, "de": 0})
        self.assertEqual(weights, {"es": 12, "uk": 1})
        self.assertEqual(unknown, ["zz"])
        rng = random.Random(7)
        picks = [plain(board.welcome("x", "MW", {"es": 9, "en": 1}, rng=rng)) for _ in range(2000)]
        spanish = sum("bienvenido" in p for p in picks) / len(picks)
        self.assertAlmostEqual(spanish, 0.9, delta=0.03)

    def test_the_hover_says_why_that_language(self):
        line = board.welcome("x", "MW", {"da": 1}, counts={"da": 1})
        self.assertEqual(line["hoverEvent"]["contents"]["text"], "Danish · native language of 1 member")
        self.assertNotIn("hoverEvent", board.welcome("x", "MW", {"da": 1}))

    def test_no_community_name_no_welcome_line(self):
        self.assertIsNone(board.welcome("x", "", {"en": 1}))


class Age(unittest.TestCase):
    def test_minewave_s_age_and_plurals(self):
        today = datetime.date(2026, 12, 10)
        self.assertEqual(plain(board.age("2020-11-14", today)), "Open for 6 years, 3 weeks, 6 days")
        self.assertEqual(plain(board.age("2026-12-03", today)), "Open for 1 week")
        self.assertEqual(plain(board.age("2026-12-10", today)), "Opened today")
        self.assertIsNone(board.age("someday", today))
        self.assertIsNone(board.age("2027-01-01", today))


class Servers(unittest.TestCase):
    def cfg(self, **over):
        return board.settings({"order": ["smp", "cmp", "cmp2", "mirror", "plugins"],
                               "hide_when_empty": ["plugins"], **over})

    def test_the_block_reads_like_minewave_s(self):
        own = [HUMAN, SALT] + BOTS
        lines = [plain(line) for line in board.servers_block(BOARD, own, self.cfg())]
        self.assertEqual(lines, ["● SMP  Alex, Steve + 6 bots",
                                 "○ CMP  1 bot",
                                 "○ CMP2  empty",
                                 "○ MIRROR  unknown"])

    def test_here_is_bold_and_not_clickable_the_others_click_to_go(self):
        smp, cmp = board.servers_block(BOARD, [HUMAN], self.cfg())[:2]
        head = find(smp, "SMP")
        self.assertTrue(head["bold"] and head["underlined"])
        self.assertNotIn("clickEvent", head)
        self.assertEqual(find(cmp, "CMP")["clickEvent"], {"action": "run_command", "value": "/server cmp"})
        self.assertEqual(find(cmp, "1 bot")["hoverEvent"]["contents"]["text"], "load")
        none = board.servers_block(BOARD, [HUMAN], self.cfg(server_command=""))[1]
        self.assertNotIn("clickEvent", find(none, "CMP"))

    def test_a_hidden_server_shows_when_somebody_is_on_it(self):
        busy = {**BOARD, "servers": [dict(row, players=[HUMAN]) if row["name"] == "plugins" else row
                                     for row in BOARD["servers"]]}
        self.assertIn("○ PLUGINS  Alex", [plain(l) for l in board.servers_block(busy, [], self.cfg())])

    def test_without_a_community_only_this_server(self):
        lines = [plain(l) for l in board.servers_block(None, [HUMAN] + BOTS[:1], self.cfg(here="smp"))]
        self.assertEqual(lines, ["● smp  Alex + 1 bot"])
        self.assertEqual(board.servers_block(None, None, self.cfg()), [])

    def test_an_unknown_colour_is_white(self):
        line = board.server_line("x", "X", "§c", [], False, "")
        self.assertEqual(find(line, "X")["color"], "white")


class Whole(unittest.TestCase):
    def test_the_whole_message_with_a_blank_line_and_free_text(self):
        cfg = board.settings({"community": "MineWave", "opened": "2020-11-14",
                              "lines": ["welcome", "age", "Read the rules!", "random", "", "servers"],
                              "order": ["smp"], "hide_when_empty": ["plugins"]})
        msg = board.message("TVTvirus", cfg, weights={"en": 1}, board=BOARD, own_players=[HUMAN],
                            random_lines=["", "Spawn proof your shit"], today=datetime.date(2026, 12, 10))
        self.assertEqual(plain(msg).split("\n"), [
            "TVTvirus, welcome to MineWave!", "Open for 6 years, 3 weeks, 6 days", "Read the rules!",
            "> Spawn proof your shit", "", "● SMP  Alex", "○ CMP  1 bot", "○ CMP2  empty", "○ MIRROR  unknown"])

    def test_missing_pieces_leave_no_holes(self):
        cfg = board.settings({"lines": ["welcome", "age", "random", "", "servers"]})
        self.assertIsNone(board.message("x", cfg, weights={"en": 1}))


if __name__ == "__main__":
    unittest.main()
