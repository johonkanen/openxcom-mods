# openxcom-mods

Personal mods for [OpenXcom Extended (OXCE)](https://github.com/MeridianOXC/OpenXcom).
They also work in vanilla OpenXcom unless noted.

| Mod | What it does | Needs |
| --- | --- | --- |
| `Heavy_Laser_Auto_Shot` | Gives the Heavy Laser a 3-round auto shot (40% accuracy, 40% TUs) and better snap (60%, 30% TUs) and aimed (90%, 65% TUs) shots: still less accurate than the Laser Rifle, but stronger. The Laser Rifle's auto shot costs 33% TUs instead of 34%, so a full turn always has room for three bursts. | Any OpenXcom / OXCE |
| `Incendiary_Grenade` | Adds an orange incendiary grenade, buyable from day one (8 loaded on the starting Skyranger, 5 in base stores), and alien incendiaries: the research Alien Incendiaries (after the Alien Grenade, Stun Bomb or Blaster Bomb, any one) opens an alien incendiary grenade, a Small Launcher round and a Blaster Launcher round, slightly stronger than human ones and burning 2 turns longer (the longer burn needs the `fire-improvements` build). Needs its sprites made once (see below). | OXCE |
| `Fire_Overhaul` | Power-scaled incendiary damage, certain ignition (also on stepping into fire), AI that leaves and routes around fire, fire that climbs, incendiary blasts that reach farther than their HE counterparts (but hurt less) and spread out past doorways, green grass that only carries a fire a few tiles, Cyberdiscs that explode when fire kills them, burning Sectoids and Snakemen that flee and burning Mutons that charge, civilians who run from a fire within 4 tiles and never step into one. Load after `Incendiary_Grenade`. | `fire-improvements` OXCE build |
| `Building_Collapse` | Terrain left without support falls: blow out a building's ground floor (or burn it out) and the floors above come down, hurting whoever is on or under them; tree crowns and lamp heads fall with their trunk. | `fire-improvements` OXCE build |
| `TFTD_Terror_Sites` | Terror from the Deep's port and island maps as UFO terror sites (1 in 5 each), and from month 3 its two-stage cargo ship and cruise liner attacks on the shipping lanes; UFO aliens, weapons and civilians throughout; TFTD's own footstep and door sounds on its terrain. | Your own copy of TFTD (see below) |
| `Mars_Ruins` | The Mars campaign. After The Martian Solution, the research "Exodus to Mars" and a fully fuelled Avenger (press MARS on its destination screen, where Cydonia's button is in UFO) move X-COM off Earth: every base is abandoned, all soldiers, scientists, engineers, crafts and stores go to one new base on a real Mars map (NASA MOLA elevation data), and Earth holds out for 180 days (fewer if countries have left) before the game is lost. On Mars, 8 ancient ruins (TFTD's Mu and Atlantis maps, repainted as dry, half-buried ruins of an alien colony, with greys' faces on the statues), a step pyramid and an alien base are hidden at random; crafts in flight spot them (a ruin only from within 300 nautical miles), and every alien interrogated on Mars gives one or two of them away. Empty ruins are captured without a battle (alloys, weapons, a glyph tablet); from the third week the aliens occupy one every month, a battle with the tablet lying somewhere on the map. The pyramid (TFTD's artefact site, then T'leth's crypt as its vault) is found by studying the tablet or interrogating a navigator or leader, and a keystone lies in its vault. No battle has to be won to get either: a soldier who carries the item back to the way out is enough, and the pyramid stays until its keystone is out. Its garrison is the old colony's own, with UFO-style stats and weapons, autopsies and Ufopaedia pages: from TFTD, Tasoth and a Triscene on the surface and Aquatoids, Bio-Drones and Tentaculats (whose victims become zombies) in the vault; drawn by other modders, armoured Scorpoids on the surface, and in the vault two Sentinels and the Ethereal Regent, who stays close to the keystone. A Mars Crawler joins the aliens in every ruin they occupy. Where TFTD's maps had plants, around the pyramid and in the ruins, Graspers grow: they never move, strike whoever walks next to them, and need not be killed to win. Interrogating a commander (alien base, or defending ours) brings one without the pyramid. Cydonia is then on the map (UFO's own two-stage final mission, with bone-white Calcium Men among its soldiers and, in the last stage, Ethereal Commanders in white robes and an Ethereal Grand Master), but shielded until the keystone is researched. If no ruin is entered in six weeks the aliens attack the base. The aliens also build up to 3 bases on Mars. | `fire-improvements` OXCE build; your own TFTD and UFO files (see below) |
| `UFO_Interior_Breach` | High explosive packs blow open UFO interior walls and doors (interior capped at armour 80, packs hit terrain at 0.8: 88 on their own tile, 80 one tile out); the hull (100) still holds. Heavy lasers hit terrain at 0.68 (a shot does what stock heavy plasma does: about 12% to break an interior wall); heavy plasma at 0.57 (about 28%, still never the hull). Mars and Cydonia interior walls share the cap. | OXCE |

`Fire_Overhaul` is the ruleset half of the fire changes; the engine half lives on the
`fire-improvements` branch of [johonkanen/OpenXcom](https://github.com/johonkanen/OpenXcom/tree/fire-improvements).

## Install

Copy a mod folder into your OpenXcom user `mods/` folder and enable it under
Options → Mods.

- Windows: `Documents\OpenXcom\mods\`
- Linux: `~/.local/share/openxcom/mods/`

## Incendiary_Grenade: making the sprites

The orange grenade and bomb sprites are recoloured from UFO's own, so they are not in this
repository. Make them once from your copy of UFO (needs Python 3 and Pillow):

    python3 tools/incendiary_sprites.py --ufo <UFO data folder>

This writes `Incendiary_Grenade/Resources/`, which the mod needs.

## TFTD_Terror_Sites and Mars_Ruins: importing the maps

The TFTD map files are not in this repository. Copy them in from your own Terror from the Deep:

    python3 tools/tftd_import.py --tftd "<TFTD>/TFD" --ufo <UFO data folder> --sprites <downloaded sprites, see below>

(Steam: `<TFTD>` is `steamapps/common/X-COM Terror from the Deep`.) The script copies the port and island
terrain, maps and routes (port, island, cargo ship, cruise liner), recolours the graphics from the TFTD to the UFO battlescape palette (keeping the
night shading bands), merges TFTD's minimap tiles into a copy of `GEODATA/SCANG.DAT`, and copies TFTD's
footstep and door sounds into `SOUND/`. The terrain sounds need the fire-improvements OXCE build (terrain keys
`walkOffset`, `doorSound`, `slidingDoorSound`); other builds play UFO's sounds on these maps.
It also makes the floors of the cargo ship and the cruise ship breakable, in both parts of each mission: in TFTD their
last damaged stage is indestructible, here the next hit opens a hole (armour 40 or 30, then 40; a high explosive pack goes
straight through if `UFO_Interior_Breach` is on). Floors stay unbreakable where there is nowhere safe to fall: over the sea,
the hull, cargo and pillars, and sealed spaces; so do the cruise ship's lifts. Run the import again if you imported the maps before 0.7.
The same run fills `Mars_Ruins`: the pyramid's five TFTD aliens (`tools/mars_aliens.py`: sprites, corpses, pictures and
sounds; Aquatoid, Tasoth and Triscene in rusty Mars colours; needs Pillow), the Mars globe textures (UFO's own, recoloured into a rust palette band) and
the ruin maps; its terrain sets (named `MR_` + the TFTD name) are repainted by `tools/mars_ruins_art.py`:
UFO's Mars ground instead of rippled sand, no bubbles or sea life, weathered stone, casing courses on the
pyramids with alien alloy inside, statues and obelisks drawn by the script, and dust over the floors and against
the walls. The hit shapes of replaced objects match their new pictures, and the maps use UFO's sounds. Both mods get the same merged
`LOFTEMPS.DAT` and `SCANG.DAT`, so they can be loaded together in any order.
The rules themselves are generated from OXCE's UFO and TFTD rulesets by `tools/gen_tftd_rules.py` and
`tools/gen_mars_rules.py`.
### Mars_Ruins: the aliens other modders drew

Eight of the Mars aliens use sprites by other OpenXcom modders. They are not in this repository: download them first,
into one folder (any layout), and add `--sprites <folder>` to the import (default: `unused-sprites` next to this
repository). The import stops with a list of what is missing.

| Alien | Where on Mars | By | Files | Terms |
| --- | --- | --- | --- | --- |
| Scorpoid, Ethereal Grand Master, white Ethereal Commander (the Legate) | pyramid; Cydonia | [The X-Com Files](https://github.com/SolariusScorch/XComFiles), Solarius Scorch and contributors (Grand Master and Legate: Brain_322, Finnik) | `SCORPOID.png`, `ETHEREAL_GRAND_MASTER.png` and `ETHEREAL_LEGATE.png`, each with its `bigob_`, `floorob_` and `inventory_` pictures | [CC BY-NC](https://creativecommons.org/licenses/by-nc/4.0/) |
| Mars Crawler | ruins held by aliens | Nord, [X-Mars](https://openxcom.org/forum/index.php?topic=12255.0) and [Mars-com](https://mod.io/g/openxcom/m/mars-com) | `crawler_sheet.png`, `floorobs_crawler.png`, `up_crawler.png` (Mars-com) | not stated |
| Sentinel | vault | The Martian, arms by Duke_Falcon and Robin, [forum topic](https://openxcom.org/forum/index.php?topic=9337.0) | `Unit_Sentinel.png`, `BigOb_Sentinel.png`, `FloorOb_Sentinel.png` | not stated |
| Grasper | ruins, pyramid | The Martian, [forum topic](https://openxcom.org/forum/index.php?topic=4960.0) | `Unit_Grasper.png`, `BigOb_Grasper.png`, `FloorOb_Grasper.png`, `Inventory_Grasper.png` | not stated |
| Calcium Man | Cydonia | Gifty, converted by The Martian, same topic | `54466_Calcium_Man_16Rows.png` | not stated |
| Ethereal Regent | vault | Jackstraw2323, [War of Shadows](https://openxcom.org/forum/index.php?topic=3097.0), posted by The Martian in topic 4960 | `54471_ethereal-leader-1.png`, `54473_ethereal-leader-2.png`, `54475_ethereal-leader-3.png` | not stated |

Changes made to them (`tools/mars_downloaded.py`): the Sentinel's green is rust and the Grasper's pink dusty red, the
Legate's golden body on the floor is white like its robe, the
Calcium Man and the Ethereal Regent got corpses made from their own pictures, the Regent's three forms are joined into
one death, and all have new Ufopaedia pages in the style of the others. Their stats and texts are this mod's own.

`--preview PORT01,ISLAND1` (`--tint mars` shows the plain Mars tint, before the repainting) writes a PNG comparing the original and recoloured sprites (needs Pillow).
