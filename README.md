# openxcom-mods

Personal mods for [OpenXcom Extended (OXCE)](https://github.com/MeridianOXC/OpenXcom).
They also work in vanilla OpenXcom unless noted.

| Mod | What it does | Needs |
| --- | --- | --- |
| `Heavy_Laser_Auto_Shot` | Gives the Heavy Laser a 3-round auto shot (35% accuracy, 45% TUs). | Any OpenXcom / OXCE |
| `Incendiary_Grenade` | Adds an incendiary grenade, buyable from day one; 8 loaded on the starting Skyranger and 5 in base stores. | Any OpenXcom / OXCE |
| `Fire_Overhaul` | Power-scaled incendiary damage, certain ignition (also on stepping into fire), AI that leaves and routes around fire, fire that climbs, Cyberdiscs that explode when fire kills them, burning Sectoids and Snakemen that flee and burning Mutons that charge. Load after `Incendiary_Grenade`. | `fire-improvements` OXCE build |

`Fire_Overhaul` is the ruleset half of the fire changes; the engine half lives on the
`fire-improvements` branch of [johonkanen/OpenXcom](https://github.com/johonkanen/OpenXcom/tree/fire-improvements).

## Install

Copy a mod folder into your OpenXcom user `mods/` folder and enable it under
Options → Mods.

- Windows: `Documents\OpenXcom\mods\`
- Linux: `~/.local/share/openxcom/mods/`
