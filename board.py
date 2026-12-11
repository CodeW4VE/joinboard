"""What joinboard shows, as Minecraft text components. No SDK in here.

Everything is a pure function of the config and of what W4VE answered, so the
whole message can be built and checked without a server:

    welcome      TVTvirus, welcome to MineWave!          (hover: which language, why)
    age          Open for 6 years, 3 weeks, 6 days
    random       > Spawn proof your shit
    servers      ● SMP  TVTvirus, Alex + 6 bots      (click: /server smp)
                 ○ CMP  Steve + 1 bot                            (hover: the bots' names)
                 ○ CMP2  empty
                 ○ MIRROR  unknown                       (its W4VE has not reported lately)

Any other entry of `lines` is shown as it is; "" is a blank line.

Every word the plugin writes itself, and every colour, comes from `text` and
`colors` in the config (TEXT and COLORS below are what you get without them),
so a server can have it in its own language without touching the code.
"""
import datetime
import random as _random
import re

from greetings import GREETINGS, LANG_ALIASES

DEFAULTS = {
    "community": "",
    "opened": "",
    "lines": ["welcome", "age", "random", "", "servers"],
    "random_file": "",
    "languages": {"en": 1},
    "languages_file": "",
    "order": [],
    "hide_when_empty": [],
    "server_command": "/server {name}",
    "here": "here",
    "text": {},
    "colors": {},
}

# Every word joinboard writes. {placeholders} are filled in; anything else in
# braces is left as it is.
TEXT = {
    "greetings": {},                   # {code: "welcome to {name}!"}, over greetings.py
    "age": "Open for {time}",
    "opened_today": "Opened today",
    "separator": ", ",
    "units": {"year": ["year", "years"], "month": ["month", "months"],
              "week": ["week", "weeks"], "day": ["day", "days"]},
    "random_prefix": "> ",
    "here_mark": "● ",
    "other_mark": "○ ",
    "you_are_here": "You are here",
    "go_to": "Go to {name}",
    "empty": "empty",
    "unknown": "unknown",
    "bot": "{n} bot",
    "bots": "{n} bots",
    "with_bots": "+ {bots}",
    "native_one": "{language} · native language of {n} member",
    "native": "{language} · native language of {n} members",
}

COLORS = {
    "player": "yellow",                # the name of whoever joined
    "community": "aqua",               # the community's name in the welcome
    "text": "white",                   # the welcome, the random line, people's names
    "muted": "gray",                   # "Open for", the prefix, bots, hovers
    "number": "yellow",                # the numbers in the age
    "faint": "dark_gray",              # "empty", "unknown", the other servers' mark
    "here_mark": "white",              # the mark of the server you are on
}

MC_COLORS = {"black", "dark_blue", "dark_green", "dark_aqua", "dark_red", "dark_purple", "gold",
             "gray", "dark_gray", "blue", "green", "aqua", "red", "light_purple", "yellow", "white"}
_HEX = re.compile(r"#[0-9A-Fa-f]{6}")
_NAME = re.compile(r"[A-Za-z0-9_.*-]{1,32}")


def color_ok(value):
    """A colour Minecraft takes: one of its 16 names, or #RRGGBB (1.16 and up)."""
    return isinstance(value, str) and (value in MC_COLORS or bool(_HEX.fullmatch(value)))


def fill(template, **values):
    """`{n} bots` with the values put in. Unknown {words} stay, so a typo shows."""
    out = str(template)
    for key, value in values.items():
        out = out.replace("{%s}" % key, str(value))
    return out


def _text(given):
    """TEXT with what the config overrides, key by key; wrong types fall back."""
    given = given if isinstance(given, dict) else {}
    out = {}
    for key, default in TEXT.items():
        value = given.get(key, default)
        if key == "greetings":
            value = {str(code).strip().lower(): v for code, v in value.items()
                     if isinstance(v, str)} if isinstance(value, dict) else {}
        elif key == "units":
            value = value if isinstance(value, dict) else {}
            value = {unit: ([str(w) for w in value[unit]] if isinstance(value.get(unit), list)
                            and len(value[unit]) == 2 else pair)
                     for unit, pair in default.items()}
        else:
            value = str(value) if isinstance(value, (str, int, float)) else default
        out[key] = value
    return out


def _colors(given):
    given = given if isinstance(given, dict) else {}
    return {key: (given[key] if color_ok(given.get(key)) else default) for key, default in COLORS.items()}


def settings(config):
    """The config with defaults filled in and types checked; bad values fall back."""
    out = dict(DEFAULTS)
    for key, default in DEFAULTS.items():
        value = (config or {}).get(key, default)
        if isinstance(default, list):
            value = [str(v) for v in value] if isinstance(value, list) else default
        elif isinstance(default, dict):
            value = value if isinstance(value, dict) else default
        else:
            value = str(value) if value is not None else default
        out[key] = value
    out["text"] = _text(out["text"])
    out["colors"] = _colors(out["colors"])
    return out


# ------------------------------------------------------------------- welcome

def language_weights(languages, extra=()):
    """{code: weight} with aliases folded in and unknown codes left out.

    `extra` are codes the config brings its own greeting for (`text.greetings`):
    they count even when greetings.py does not know them.
    """
    known = set(GREETINGS) | set(extra)
    weights, unknown = {}, []
    for code, weight in (languages or {}).items():
        code = str(code).strip().lower()
        code = LANG_ALIASES.get(code, code)
        try:
            weight = float(weight)
        except (TypeError, ValueError):
            continue
        if code not in known:
            unknown.append(code)
            continue
        if weight > 0:
            weights[code] = weights.get(code, 0) + weight
    return weights, unknown


def welcome(player, community, weights, counts=None, rng=_random, text=None, colors=None):
    """`TVTvirus, welcome to MineWave!` in a language picked by weight."""
    if not community:
        return None
    text, colors = text or TEXT, colors or COLORS
    weights = weights or {"en": 1}
    code = rng.choices(list(weights), weights=list(weights.values()), k=1)[0]
    language, template = GREETINGS.get(code, (code, "welcome to {name}!"))
    template = text["greetings"].get(code, template)
    before, found, after = template.partition("{name}")
    parts = [{"text": player, "color": colors["player"]}, {"text": ", ", "color": colors["text"]}]
    if before:
        parts.append({"text": before, "color": colors["text"]})
    if found:
        parts.append({"text": community, "color": colors["community"]})
    if after:
        parts.append({"text": after, "color": colors["text"]})
    line = {"text": "", "extra": parts}
    if counts and counts.get(code):
        n = int(counts[code])
        line["hoverEvent"] = {"action": "show_text", "contents": {
            "text": fill(text["native_one"] if n == 1 else text["native"], language=language, n=n),
            "color": colors["muted"]}}
    return line


# ----------------------------------------------------------------------- age

def age(opened, today=None, text=None, colors=None):
    """`Open for 6 years, 3 weeks, 6 days` since `opened` (YYYY-MM-DD), or None."""
    text, colors = text or TEXT, colors or COLORS
    try:
        start = datetime.date.fromisoformat(str(opened))
    except ValueError:
        return None
    days = ((today or datetime.date.today()) - start).days
    if days < 0:
        return None
    years, rest = divmod(days, 365)
    months, rest = divmod(rest, 30)
    weeks, days = divmod(rest, 7)
    parts = [(n, w) for n, w in ((years, "year"), (months, "month"), (weeks, "week"), (days, "day")) if n]
    muted = colors["muted"]
    if not parts:
        return {"text": text["opened_today"], "color": muted}
    before, found, after = text["age"].partition("{time}")
    extra = [{"text": before, "color": muted}] if before else []
    if found:
        for i, (n, unit) in enumerate(parts):
            if i:
                extra.append({"text": text["separator"], "color": muted})
            extra.append({"text": str(n), "color": colors["number"]})
            extra.append({"text": " " + text["units"][unit][0 if n == 1 else 1], "color": muted})
    if after:
        extra.append({"text": after, "color": muted})
    return {"text": "", "extra": extra}


def random_line(lines, rng=_random, text=None, colors=None):
    text, colors = text or TEXT, colors or COLORS
    options = [line.strip() for line in lines or [] if line.strip()]
    if not options:
        return None
    return {"text": "", "extra": [{"text": text["random_prefix"], "color": colors["muted"]},
                                  {"text": rng.choice(options), "color": colors["text"]}]}


# ------------------------------------------------------------------- servers

def plural(n, word):
    return "%d %s%s" % (n, word, "" if n == 1 else "s")


def server_line(name, label, color, players, here, command, text=None, colors=None):
    """One server: dot, clickable label, then who is on it."""
    text, colors = text or TEXT, colors or COLORS
    color = color if color_ok(color) else colors["text"]
    head = {"text": label or name, "color": color, "bold": bool(here), "underlined": bool(here)}
    if here:
        head["hoverEvent"] = {"action": "show_text", "contents": {"text": text["you_are_here"],
                                                                  "color": colors["muted"]}}
    elif command and _NAME.fullmatch(name):
        head["clickEvent"] = {"action": "run_command", "value": command.replace("{name}", name)}
        head["hoverEvent"] = {"action": "show_text", "contents": {"text": fill(text["go_to"], name=name),
                                                                  "color": colors["muted"]}}
    extra = [{"text": text["here_mark"] if here else text["other_mark"],
              "color": colors["here_mark"] if here else colors["faint"]}, head, {"text": "  "}]
    if players is None:
        extra.append({"text": text["unknown"], "color": colors["faint"]})
        return {"text": "", "extra": extra}
    people = [p["name"] for p in players if not p.get("bot")]
    bots = [p["name"] for p in players if p.get("bot")]
    if not people and not bots:
        extra.append({"text": text["empty"], "color": colors["faint"]})
        return {"text": "", "extra": extra}
    if people:
        extra.append({"text": ", ".join(people), "color": colors["text"]})
    if bots:
        count = fill(text["bot"] if len(bots) == 1 else text["bots"], n=len(bots))
        extra.append({"text": fill(text["with_bots"], bots=count) if people else count, "color": colors["muted"],
                      "hoverEvent": {"action": "show_text", "contents": {"text": ", ".join(bots),
                                                                         "color": colors["muted"]}}})
        if people:
            extra.insert(-1, {"text": " "})
    return {"text": "", "extra": extra}


def servers_block(board, own_players, cfg):
    """Lines for every server of the community, or for this one alone."""
    if board is None:
        if own_players is None:
            return []
        return [server_line(cfg["here"], cfg["here"], cfg["colors"]["text"], own_players, True, "",
                            cfg["text"], cfg["colors"])]
    you = board.get("you")
    rows = [row for row in board.get("servers") or [] if isinstance(row, dict) and row.get("name")]
    order = [name.lower() for name in cfg["order"]]
    rows.sort(key=lambda row: (order.index(row["name"].lower()) if row["name"].lower() in order else len(order),
                               row["name"].lower()))
    hidden = {name.lower() for name in cfg["hide_when_empty"]}
    lines = []
    for row in rows:
        here = row.get("instance") == you
        players = row.get("players")
        if here and own_players is not None:
            players = own_players           # fresher than what the hub has
        if row["name"].lower() in hidden and not here and not players:
            continue
        lines.append(server_line(row["name"], row.get("label") or row["name"], row.get("color"),
                                 players, here, cfg["server_command"], cfg["text"], cfg["colors"]))
    return lines


# --------------------------------------------------------------------- whole

def message(player, cfg, *, weights, counts=None, board=None, own_players=None,
            random_lines=None, today=None, rng=_random):
    """The whole MOTD as one component, lines joined with newlines."""
    out = []
    for item in cfg["lines"]:
        if item == "welcome":
            line = welcome(player, cfg["community"], weights, counts, rng, cfg["text"], cfg["colors"])
            if line:
                out.append(line)
        elif item == "age":
            line = age(cfg["opened"], today, cfg["text"], cfg["colors"]) if cfg["opened"] else None
            if line:
                out.append(line)
        elif item == "random":
            line = random_line(random_lines, rng, cfg["text"], cfg["colors"])
            if line:
                out.append(line)
        elif item == "servers":
            out.extend(servers_block(board, own_players, cfg))
        else:
            out.append({"text": item})
    while out and out[-1] == {"text": ""}:
        out.pop()
    joined = []
    for i, line in enumerate(out):
        if i:
            joined.append({"text": "\n"})
        joined.append(line)
    return {"text": "", "extra": joined} if joined else None
