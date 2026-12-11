#!/usr/bin/env python3
"""joinboard: a welcome when somebody joins, and who is on every server of the community.

A native W4VE plugin (RFC-0003). It needs nothing installed: the list of who is
where comes from W4VE itself (`players()` for this server, `community()` for
the others, through the community's hub), and bots are told apart by how they
logged in, not by their names.

    !!joinboard          in chat: show it again, to yourself; in the console: print it
    !!joinboard reload   (console) read random_file and languages_file again
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from w4ve_plugin import Plugin  # noqa: E402  (W4VE puts the SDK on the path)

import board  # noqa: E402

plugin = Plugin("joinboard", "1.1.0", name="joinboard")

_files = {}          # path -> (mtime, parsed)
_warned = set()


def _root():
    return Path(plugin.server_root or os.environ.get("W4VE_SERVER_ROOT") or ".")


def _read(relative, parse):
    """A file next to the server, parsed, re-read only when it changes."""
    if not relative:
        return None
    path = (_root() / relative).resolve()
    try:
        mtime = path.stat().st_mtime
    except OSError:
        if relative not in _warned:
            _warned.add(relative)
            plugin.log("%s is not there; going on without it" % path, "warning")
        return None
    cached = _files.get(path)
    if cached and cached[0] == mtime:
        return cached[1]
    try:
        value = parse(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        plugin.log("cannot read %s: %s" % (path, exc), "warning")
        return cached[1] if cached else None
    _files[path] = (mtime, value)
    return value


def _languages(cfg):
    """Weights from languages_file ({"native": {code: count}}) or from the config."""
    counts = _read(cfg["languages_file"], json.loads)
    counts = counts.get("native") if isinstance(counts, dict) else None
    source = counts if isinstance(counts, dict) and counts else cfg["languages"]
    weights, unknown = board.language_weights(source, cfg["text"]["greetings"])
    for code in unknown:
        if code not in _warned:
            _warned.add(code)
            plugin.log('no greeting for language "%s": add it under [config.text.greetings]' % code, "warning")
    return weights, (counts if isinstance(counts, dict) else None)


def build(player):
    cfg = board.settings(plugin.config)
    weights, counts = _languages(cfg)
    try:
        community = plugin.community() if "servers" in cfg["lines"] else None
    except Exception as exc:                # the hub is down: show this server alone
        plugin.log("community board unavailable: %s" % exc, "warning")
        community = None
    try:
        own = plugin.players()
    except Exception:
        own = None
    lines = _read(cfg["random_file"], str.splitlines)
    return board.message(player, cfg, weights=weights, counts=counts, board=community,
                         own_players=own, random_lines=lines)


@plugin.on("player_joined")
def joined(payload):
    name = payload.get("player")
    if not name:
        return
    try:
        here = plugin.players() or []
    except Exception:
        here = []
    if any(p.get("name") == name and p.get("bot") for p in here):
        return                              # a Carpet bot has nobody to read it
    msg = build(name)
    if msg:
        plugin.say(msg, player=name)


@plugin.on("player_said")
def said(payload):
    """`!!joinboard` typed in chat: show it again to whoever typed it."""
    name, text = payload.get("player"), (payload.get("message") or "").strip()
    if name and text == "!!joinboard":
        msg = build(name)
        if msg:
            plugin.say(msg, player=name)


@plugin.command("!!joinboard", help="show the join board in the console; 'reload' re-reads its files")
def console(source, args):
    if args and args[0] == "reload":
        _files.clear()
        _warned.clear()
        return "joinboard: files will be read again"
    msg = build("Admin")
    return _plain(msg).split("\n") if msg else "joinboard: nothing to show (check `lines` in the config)"


def _plain(component):
    """The same message as text, for the console."""
    if isinstance(component, list):
        return "".join(_plain(c) for c in component)
    text = component.get("text", "")
    return text + "".join(_plain(c) for c in component.get("extra", []))


if __name__ == "__main__":
    plugin.run()
