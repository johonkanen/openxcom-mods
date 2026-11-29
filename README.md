# openxcom-mods

Personal mods for [OpenXcom Extended (OXCE)](https://github.com/MeridianOXC/OpenXcom).
They also work in vanilla OpenXcom unless noted.

| Mod | What it does | Needs |
| --- | --- | --- |
| `Heavy_Laser_Auto_Shot` | Gives the Heavy Laser a 3-round auto shot (35% accuracy, 45% TUs). | Any OpenXcom / OXCE |
| `Incendiary_Grenade` | Adds an incendiary grenade, buyable from day one; 8 loaded on the starting Skyranger and 5 in base stores. | Any OpenXcom / OXCE |
| `Fire_Overhaul` | Fire damage 8-15 per tick, incendiary blasts scale with weapon power, anyone hurt by fire burns for at least 2 turns. Load after `Incendiary_Grenade`. | OXCE 8.7+ |

`Fire_Overhaul` is the ruleset half of the fire changes; the engine half lives on the
`fire-improvements` branch of [johonkanen/OpenXcom](https://github.com/johonkanen/OpenXcom/tree/fire-improvements).

## Install

Copy a mod folder into your OpenXcom user `mods/` folder and enable it under
Options → Mods.

- Windows: `Documents\OpenXcom\mods\`
- Linux: `~/.local/share/openxcom/mods/`
