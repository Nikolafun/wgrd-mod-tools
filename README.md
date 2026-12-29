# wgrd-mod-tools

Builds whole mechanics for a *Wargame: Red Dragon* mod from short recipes. The output is ordinary source of the WGRD Mod Toolkit
(`source/...`), so the toolkit loads, checks and packs it like anything made by hand. License: Apache 2.0. Not connected with
Eugen Systems or with the author of the toolkit.

| Command | What it makes |
| --- | --- |
| `python wrdkit.py cruise recipes/cruise.json` | planes or launchers with missiles that fly a planned route: missile unit, ammunition, NDF settings, names |
| `python wrdkit.py ballistic UNIT` | a launcher whose missiles fly a ballistic arc |
| `python wrdkit.py loadout recipes/fa18c_cm.json` | a "Customization options" menu in the armory: pictures, window, entries of the units, prices |
| `python menutexts.py go` | the texts and shapes of all menus, from which the add-on draws them (0.76 and later); run it after every change of a menu |
| `python wrdkit.py effects` | own effects, written as short Python in `effects.py` |
| `python wrdkit.py name UNIT "Text"`, `set UNIT Property VALUE` | new name, new value |
| `python wrdkit.py find TEXT`, `state`, `log` | search the source, list what exists, shorten the game log |
| `python wrdkit.py undo` | takes the last command back (copies are kept in the mod's `_backup_wrdkit`) |

## Setup
Python 3.10 or newer, `pip install -r requirements.txt`, then copy `config.example.json` to `config.json` and fill in the source
folder of your mod and the game folder. Close the mod's cards in the toolkit before a command and validate afterwards.

## Menus
A recipe with `"transport": true` puts its menu lower in the unit window, for units that are chosen as a transport in the deck.
There are 22 different looks for normal menus and 24 for transports. Two menus with the same texts share one look.

## Needs
- `cruise`, `ballistic` and `loadout` write NDF objects that only do something with the DLL of the repository `wgrd-provider`.
- `cruise` uses three cards of the mod as patterns: `<prefix>Descriptor_Missile_ATACMS_Steerable`, `<prefix>ATACMS_Flight` and the
  weapon `Ammo_Roquette_ATACMS`. They are made in the toolkit and are not included, because they are copies of game data.
- `effects.py` uses a copy of the game's effect `FX_Destruction_Bateau`, which you save from your own toolkit. The file tells how.
- The menu font is read from the game folder.

The recipes show real examples; their units belong to one mod and have to be replaced by yours.
