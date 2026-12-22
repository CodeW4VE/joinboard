# joinboard

*[Leer en español](README_es.md)*

A welcome when somebody joins your Minecraft server, and who is on every server of your community. The first native plugin for [W4VE](https://github.com/CodeW4VE/w4ve).

![The board in chat: a welcome, how long the server has been open, and who is on each of the four servers](docs/img/joinboard.jpg)

*Four servers of one community. Hovering over "+ 3 bots" shows their names. MIRROR is turned off, so it says "unknown".*

- **Every server of the community, one line each.** Click one to go there (`/server <name>`). The one you are on is marked and bold.
- **People and bots apart, whatever the bots are called.** Carpet's fake players log in from `local`, and W4VE reads that off the console. Hover over "+ 6 bots" to see their names.
- **Unknown is not empty.** A server that has not reported lately says `unknown`, not `empty`.
- **The welcome comes in your members' languages.** 57 of them, each with its own word order. You decide how often each one comes up, or point it at a file your community keeps up to date.
- **Every word and colour is yours.** "Open for", "empty", "+ 6 bots", the welcome itself: all of it is in the config, so the board can speak your language.
- **Nothing to install.** It has no dependencies, and it needs no RCON passwords to the other servers, no MultiRcon and no mod.

## Requirements

- W4VE running the server (`w4ve run`).
- For the other servers' lines: the server is in a W4VE community (`w4ve join <hub> <code>`). Without one, joinboard shows this server alone.

## Installation

Copy this folder into `w4ve/plugins/joinboard/` in your server folder, edit `[config]` in `w4ve.plugin.toml`, and start the server (or `!!w4ve plugin reload joinboard`).

## Configuration

All of it lives in `[config]` in `w4ve.plugin.toml`:

| Key | What it does | Default |
| --- | --- | --- |
| `community` | The name in "welcome to <community>!". Empty hides the welcome line. | `""` |
| `opened` | The day it opened, `YYYY-MM-DD`, for "Open for…". Empty hides that line. | `""` |
| `lines` | What is shown, in order: `welcome`, `age`, `random`, `servers`. `""` is a blank line, and any other text is shown as it is. | `["welcome", "age", "random", "", "servers"]` |
| `random_file` | One line per entry; one is picked at random. The path is relative to the server folder. | `""` |
| `languages` | Greeting languages and their weight, for example `{ es = 10, en = 9, da = 1 }`. | `{ en = 1 }` |
| `languages_file` | A JSON file `{"native": {"es": 10}}` that replaces `languages` while it exists. It is read again whenever it changes. | `""` |
| `order` | Servers listed first, in this order. The rest follow by name. | `[]` |
| `hide_when_empty` | Servers whose line is hidden while nobody is on them. | `[]` |
| `server_command` | What clicking a server runs. Empty makes the lines not clickable. | `"/server {name}"` |
| `here` | This server's name when it is in no community. | `"here"` |
| `[config.text]` | Every word joinboard writes itself. See below. | English |
| `[config.colors]` | Every colour. See below. | as in the example above |

### Your words, your colours

`w4ve.plugin.toml` comes with every text and colour written out, set to the defaults, so you can see what each one does. Change what you want; delete a line to go back to the default. `{words}` in braces are filled in, and a typo in one shows up as it is instead of breaking anything.

```toml
[config.text]
age = "Abierto hace {time}"
separator = " y "
empty = "vacío"
with_bots = "y {bots}"

[config.text.units]
year = ["año", "años"]
week = ["semana", "semanas"]
day = ["día", "días"]

[config.text.greetings]
es = "¡bienvenido a {name}, no rompas nada!"
pirate = "ahoy, welcome aboard {name}!"   # a new language: give it a weight in `languages`

[config.colors]
player = "#FF8800"
community = "gold"
```

Texts: `age` (`{time}`), `opened_today`, `separator`, `units` (singular and plural), `random_prefix`, `here_mark`, `other_mark`, `you_are_here`, `go_to` (`{name}`), `empty`, `unknown`, `bot` and `bots` (`{n}`), `with_bots` (`{bots}`), `native_one` and `native` (`{language}`, `{n}`, the hover on the welcome), and `greetings` (`{name}` is the community; it wins over the built-in greeting).

Colours (a Minecraft colour name or `#RRGGBB`): `player`, `community`, `text`, `muted`, `number`, `faint`, `here_mark`. A colour Minecraft would not take falls back to the default.

Updating joinboard keeps your `w4ve.plugin.toml`. If yours comes from 1.0, it has no `[config.text]` yet: everything still works with the defaults, and W4VE leaves the new file next to yours as `w4ve.plugin.toml.new`, so you can copy the sections you want from there.

Hindi, Bengali and Thai are written in Latin letters on purpose. Minecraft draws those scripts without joining the letters, so they would come out broken.

## Commands

- `!!joinboard` in chat shows the board again, only to you.
- `!!joinboard` in the console prints it as text.
- `!!joinboard reload` in the console reads `random_file` and `languages_file` again.

## How it knows who is where

Each server's W4VE reads its own console: who logged in, from where, and who left. It sends that list to the community's hub whenever it changes, and every 30 seconds anyway. joinboard asks its W4VE for the board, and W4VE asks the hub. The other servers are never contacted directly.

## License

[MIT](LICENSE)
