# For an AI that continues this work

- `wrdkit.py` is the program, `loadout.py` the menus, `fx.py` the effect writer, `effects.py` the effects themselves.
- Write toolkit source only, never packed game files. Let the toolkit validate after each change (its MCP tools can do that too).
- Refer to things by NDF export names (`$/GFX/Everything/...`), not by numbers. New object numbers come from `ids()`.
- Change text cards with exact replacements that must match once (`assert n==1`), so a new toolkit format stops the tool instead of
  damaging the source. Use `write` and `keep`: they make the copies for `undo`.
- The mod's name prefix comes from its `wrd_mod.json` (`OFFSET`). No personal paths, no game files, no pictures or fonts of the game here.
- Before adding a command, check whether the toolkit does it by now. If so, use the toolkit and delete the code here.
