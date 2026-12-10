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
}

MC_COLORS = {"black", "dark_blue", "dark_green", "dark_aqua", "dark_red", "dark_purple", "gold",
             "gray", "dark_gray", "blue", "green", "aqua", "red", "light_purple", "yellow", "white"}
_NAME = re.compile(r"[A-Za-z0-9_.*-]{1,32}")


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
    return out


# ------------------------------------------------------------------- welcome

def language_weights(languages):
    """{code: weight} with aliases folded in and unknown codes left out."""
    weights, unknown = {}, []
    for code, weight in (languages or {}).items():
        code = str(code).strip().lower()
        code = LANG_ALIASES.get(code, code)
        try:
            weight = float(weight)
        except (TypeError, ValueError):
            continue
        if code not in GREETINGS:
            unknown.append(code)
            continue
        if weight > 0:
            weights[code] = weights.get(code, 0) + weight
    return weights, unknown


def welcome(player, community, weights, counts=None, rng=_random):
    """`TVTvirus, welcome to MineWave!` in a language picked by weight."""
    if not community:
        return None
    weights = weights or {"en": 1}
    code = rng.choices(list(weights), weights=list(weights.values()), k=1)[0]
    language, template = GREETINGS[code]
    before, _, after = template.partition("{name}")
    parts = [{"text": player, "color": "yellow"}, {"text": ", ", "color": "white"}]
    if before:
        parts.append({"text": before, "color": "white"})
    parts.append({"text": community, "color": "aqua"})
    if after:
        parts.append({"text": after, "color": "white"})
    line = {"text": "", "extra": parts}
    if counts and counts.get(code):
        n = int(counts[code])
        line["hoverEvent"] = {"action": "show_text", "contents": {
            "text": "%s · native language of %d member%s" % (language, n, "" if n == 1 else "s"),
            "color": "gray"}}
    return line


# ----------------------------------------------------------------------- age

def age(opened, today=None):
    """`Open for 6 years, 3 weeks, 6 days` since `opened` (YYYY-MM-DD), or None."""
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
    if not parts:
        return {"text": "Opened today", "color": "gray"}
    extra = [{"text": "Open for ", "color": "gray"}]
    for i, (n, word) in enumerate(parts):
        if i:
            extra.append({"text": ", ", "color": "gray"})
        extra.append({"text": str(n), "color": "yellow"})
        extra.append({"text": " %s%s" % (word, "" if n == 1 else "s"), "color": "gray"})
    return {"text": "", "extra": extra}


def random_line(lines, rng=_random):
    options = [line.strip() for line in lines or [] if line.strip()]
    if not options:
        return None
    return {"text": "", "extra": [{"text": "> ", "color": "gray"}, {"text": rng.choice(options), "color": "white"}]}


# ------------------------------------------------------------------- servers

def plural(n, word):
    return "%d %s%s" % (n, word, "" if n == 1 else "s")


def server_line(name, label, color, players, here, command):
    """One server: dot, clickable label, then who is on it."""
    color = color if color in MC_COLORS else "white"
    head = {"text": label or name, "color": color, "bold": bool(here), "underlined": bool(here)}
    if here:
        head["hoverEvent"] = {"action": "show_text", "contents": {"text": "You are here", "color": "gray"}}
    elif command and _NAME.fullmatch(name):
        head["clickEvent"] = {"action": "run_command", "value": command.replace("{name}", name)}
        head["hoverEvent"] = {"action": "show_text", "contents": {"text": "Go to %s" % name, "color": "gray"}}
    extra = [{"text": "● " if here else "○ ", "color": "white" if here else "dark_gray"}, head, {"text": "  "}]
    if players is None:
        extra.append({"text": "unknown", "color": "dark_gray"})
        return {"text": "", "extra": extra}
    people = [p["name"] for p in players if not p.get("bot")]
    bots = [p["name"] for p in players if p.get("bot")]
    if not people and not bots:
        extra.append({"text": "empty", "color": "dark_gray"})
        return {"text": "", "extra": extra}
    if people:
        extra.append({"text": ", ".join(people), "color": "white"})
    if bots:
        extra.append({"text": ("+ " if people else "") + plural(len(bots), "bot"), "color": "gray",
                      "hoverEvent": {"action": "show_text", "contents": {"text": ", ".join(bots), "color": "gray"}}})
        if people:
            extra.insert(-1, {"text": " "})
    return {"text": "", "extra": extra}


def servers_block(board, own_players, cfg):
    """Lines for every server of the community, or for this one alone."""
    if board is None:
        if own_players is None:
            return []
        return [server_line(cfg["here"], cfg["here"], "white", own_players, True, "")]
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
                                 players, here, cfg["server_command"]))
    return lines


# --------------------------------------------------------------------- whole

def message(player, cfg, *, weights, counts=None, board=None, own_players=None,
            random_lines=None, today=None, rng=_random):
    """The whole MOTD as one component, lines joined with newlines."""
    out = []
    for item in cfg["lines"]:
        if item == "welcome":
            line = welcome(player, cfg["community"], weights, counts, rng)
            if line:
                out.append(line)
        elif item == "age":
            line = age(cfg["opened"], today) if cfg["opened"] else None
            if line:
                out.append(line)
        elif item == "random":
            line = random_line(random_lines, rng)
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
