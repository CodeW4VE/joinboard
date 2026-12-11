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


SPANISH = {
    "age": "Abierto hace {time}", "separator": " y ", "empty": "vacío", "unknown": "ni idea",
    "bot": "{n} bot", "bots": "{n} bots", "with_bots": "y {bots}", "random_prefix": "» ",
    "go_to": "Ir a {name}", "you_are_here": "Estás aquí", "here_mark": "> ", "other_mark": "- ",
    "units": {"year": ["año", "años"], "month": ["mes", "meses"], "week": ["semana", "semanas"],
              "day": ["día", "días"]},
    "native": "{language}: lo hablan {n} miembros",
    "greetings": {"es": "¡bienvenido a {name}, no rompas nada!", "pirate": "ahoy, welcome aboard {name}!"},
}


class Customised(unittest.TestCase):
    """Every word and colour from the config: a server in Spanish, a funnier one."""

    def cfg(self, **over):
        return board.settings({"community": "MineWave", "opened": "2020-11-14",
                               "order": ["smp", "cmp", "cmp2", "mirror"], "hide_when_empty": ["plugins"],
                               "text": SPANISH, **over})

    def test_a_whole_board_in_spanish(self):
        msg = board.message("TVTvirus", self.cfg(), weights={"es": 1}, board=BOARD,
                            own_players=[HUMAN, SALT] + BOTS, random_lines=["Spawn proof your shit"],
                            today=datetime.date(2026, 12, 10))
        self.assertEqual(plain(msg).split("\n"), [
            "TVTvirus, ¡bienvenido a MineWave, no rompas nada!",
            "Abierto hace 6 años y 3 semanas y 6 días",
            "» Spawn proof your shit",
            "",
            "> SMP  Alex, Steve y 6 bots",
            "- CMP  1 bot",
            "- CMP2  vacío",
            "- MIRROR  ni idea"])
        cmp = board.servers_block(BOARD, [HUMAN], self.cfg())[1]
        self.assertEqual(find(cmp, "CMP")["hoverEvent"]["contents"]["text"], "Ir a cmp")

    def test_singular_units_and_the_member_hover(self):
        today = datetime.date(2026, 12, 10)
        cfg = self.cfg()
        self.assertEqual(plain(board.age("2025-12-09", today, cfg["text"], cfg["colors"])),
                         "Abierto hace 1 año y 1 día")
        line = board.welcome("x", "MW", {"es": 1}, counts={"es": 4}, text=cfg["text"], colors=cfg["colors"])
        self.assertEqual(line["hoverEvent"]["contents"]["text"], "Spanish: lo hablan 4 miembros")

    def test_a_language_the_plugin_does_not_know_comes_from_the_config(self):
        cfg = self.cfg()
        weights, unknown = board.language_weights({"pirate": 1, "klingon": 1}, cfg["text"]["greetings"])
        self.assertEqual((weights, unknown), ({"pirate": 1}, ["klingon"]))
        line = board.welcome("TVTvirus", "MineWave", weights, text=cfg["text"], colors=cfg["colors"])
        self.assertEqual(plain(line), "TVTvirus, ahoy, welcome aboard MineWave!")

    def test_colours_by_name_or_hex_and_bad_ones_fall_back(self):
        cfg = self.cfg(colors={"player": "#FF8800", "community": "gold", "muted": "§7", "number": 5})
        self.assertEqual(cfg["colors"]["player"], "#FF8800")
        self.assertEqual(cfg["colors"]["community"], "gold")
        self.assertEqual(cfg["colors"]["muted"], "gray")
        self.assertEqual(cfg["colors"]["number"], "yellow")
        line = board.welcome("TVTvirus", "MineWave", {"en": 1}, text=cfg["text"], colors=cfg["colors"])
        self.assertEqual(find(line, "TVTvirus")["color"], "#FF8800")
        self.assertEqual(find(line, "MineWave")["color"], "gold")
        self.assertEqual(find(board.server_line("x", "X", "#00FFAA", [], False, ""), "X")["color"], "#00FFAA")

    def test_wrong_types_fall_back_one_key_at_a_time(self):
        cfg = board.settings({"text": {"empty": ["no"], "bots": 3, "units": {"year": ["yr"], "day": ["d", "ds"]},
                                       "greetings": {"es": 1, "en": "hi {name}"}},
                              "colors": "red"})
        text = cfg["text"]
        self.assertEqual(text["empty"], "empty")
        self.assertEqual(text["bots"], "3")
        self.assertEqual(text["units"]["year"], ["year", "years"])
        self.assertEqual(text["units"]["day"], ["d", "ds"])
        self.assertEqual(text["greetings"], {"en": "hi {name}"})
        self.assertEqual(cfg["colors"], board.COLORS)

    def test_a_typo_in_a_placeholder_shows_instead_of_crashing(self):
        cfg = board.settings({"text": {"go_to": "Go to {nmae}", "age": "Up since forever"}})
        line = board.server_line("cmp", "CMP", "gold", [], False, "/server {name}", cfg["text"], cfg["colors"])
        self.assertEqual(find(line, "CMP")["hoverEvent"]["contents"]["text"], "Go to {nmae}")
        self.assertEqual(plain(board.age("2020-11-14", datetime.date(2026, 12, 10), cfg["text"])),
                         "Up since forever")

    def test_the_shipped_toml_is_exactly_the_defaults(self):
        import tomllib
        with open(ROOT / "w4ve.plugin.toml", "rb") as handle:
            shipped = tomllib.load(handle)["config"]
        cfg = board.settings(shipped)
        self.assertEqual(cfg["text"], board.TEXT)
        self.assertEqual(cfg["colors"], board.COLORS)


if __name__ == "__main__":
    unittest.main()
