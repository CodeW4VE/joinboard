# joinboard

*[Read in English](README.md)*

Una bienvenida cuando alguien entra a tu server de Minecraft, y quién está en cada server de tu comunidad. Es el primer plugin nativo de [W4VE](https://github.com/CodeW4VE/w4ve).

```
TVTvirus, ¡bienvenido a MineWave!
Open for 6 years, 3 weeks, 6 days
> Spawn proof your shit

● SMP  TVTvirus, Alex + 6 bots
○ CMP  Steve + 1 bot
○ CMP2  empty
○ MIRROR  unknown
```

- **Todos los servers de la comunidad, una línea cada uno.** Haces click en uno y vas para allá (`/server <nombre>`). El tuyo sale marcado y en negrita.
- **Personas y bots por separado, se llamen como se llamen los bots.** Los fake players de Carpet entran desde `local`, y W4VE lo lee de la consola. Si pasas el mouse por "+ 6 bots", ves sus nombres.
- **Desconocido no es vacío.** Un server que no reportó hace rato dice `unknown`, no `empty`.
- **El saludo sale en los idiomas de tus miembros.** Trae 57 idiomas, cada uno con su orden de palabras. Tú decides cuánto sale cada uno, o lo apuntas a un archivo que tu comunidad mantiene al día.
- **No hay que instalar nada.** No tiene dependencias, y no hacen falta contraseñas de RCON de los otros servers, ni MultiRcon, ni ningún mod.

## Requisitos

- Que W4VE corra el server (`w4ve run`).
- Para ver los otros servers, que el server esté en una comunidad W4VE (`w4ve join <hub> <código>`). Sin comunidad, joinboard muestra solo este server.

## Instalar

Copia esta carpeta en `w4ve/plugins/joinboard/`, dentro de la carpeta de tu server. Edita `[config]` en `w4ve.plugin.toml` y arranca el server (o usa `!!w4ve plugin reload joinboard`).

## Configuración

Todo va en `[config]`, dentro de `w4ve.plugin.toml`:

| Clave | Qué hace | Por defecto |
| --- | --- | --- |
| `community` | El nombre en "welcome to <community>!". Si está vacío, no sale el saludo. | `""` |
| `opened` | El día en que abrió, `AAAA-MM-DD`, para "Open for…". Si está vacío, no sale esa línea. | `""` |
| `lines` | Qué sale y en qué orden: `welcome`, `age`, `random`, `servers`. `""` es una línea en blanco, y cualquier otro texto sale tal cual. | `["welcome", "age", "random", "", "servers"]` |
| `random_file` | Una frase por línea, y sale una al azar. La ruta es relativa a la carpeta del server. | `""` |
| `languages` | Idiomas del saludo y su peso, por ejemplo `{ es = 10, en = 9, da = 1 }`. | `{ en = 1 }` |
| `languages_file` | Un JSON `{"native": {"es": 10}}` que reemplaza a `languages` mientras exista. Se vuelve a leer cada vez que cambia. | `""` |
| `order` | Los servers que van primero, en este orden. El resto va después, por nombre. | `[]` |
| `hide_when_empty` | Servers cuya línea no sale mientras no haya nadie. | `[]` |
| `server_command` | Lo que ejecuta el click en un server. Si está vacío, las líneas no son clicables. | `"/server {name}"` |
| `here` | El nombre de este server cuando no está en ninguna comunidad. | `"here"` |

El hindi, el bengalí y el tailandés van en letras latinas a propósito. Minecraft dibuja esas escrituras sin unir las letras, y saldrían rotas.

## Comandos

- `!!joinboard` en el chat te muestra el tablero otra vez, solo a ti.
- `!!joinboard` en la consola lo imprime como texto.
- `!!joinboard reload` en la consola vuelve a leer `random_file` y `languages_file`.

## Cómo sabe quién está dónde

El W4VE de cada server lee su propia consola: quién entró, desde dónde y quién salió. Le manda esa lista al hub de la comunidad cada vez que cambia, y además cada 30 segundos. joinboard le pide el tablero a su W4VE, y W4VE se lo pide al hub. Nunca se contacta directamente a los otros servers.

## Licencia

MIT
