# Level preload block and the AT-TE gun-animation fix (2026-12-06, static analysis only)

## 1. "Preload Entries" in level .war files
Layout (big-endian, from shipped `setup/hoth/hoth.war`, 321,240 bytes; compiled 259,556):
- Header is 16 u32: `[0]` offset of the tail table, `[12]` end of body, `[14]` start of preload block (0 if none), `[15]` record count.
  Shipped: `[0]=0x4e6bc [12]=0x3f5cc [14]=0x3f5cc [15]=0xa0a`; compiled: `[0]=0x3f5cc [12]=0x3f5cc [14]=0 [15]=0`.
  Everything else in the header is equal.
- Body (0x40..0x3f5cc) has the same length and object table in both files.
- Preload block: 0x3f5cc..0x4e6bc, 2570 records x 24 bytes = 6 u32 each:
  `(property ref, value ref, descriptor ref, owner, flagA, flagB)`.
  - property ref: 0x02xxxxxx, a templates.war ref (0x02002ffb = `soundid`, 0x02000aae etc. = gameeras/gamemodes/...).
  - value ref: offset into the level string table (header `[8]`=0x3cb07, size `[9]`), e.g. 0x1f = "hoth_amb_snowscape_light",
    or a 0x02xxxxxx templates.war string (template default values).
  - descriptor ref: 0x8000xxxx (templates.war); owner: body offset of the object instance (ascending), or 0x8000xxxx for template-level entries.
  - flagA/flagB: mostly 0xffffffff, else small bit flags (0x41, 0x64, 0x44, ...).
  - 1670 records point into templates.war, 900 into the level's own strings. Property mix: gameeras 772, multiplayergamemodes 478,
    gamemodes 393, model 103, parentPropGroup 95, nameKey 94, soundid 83, callback 49, soundmap 48, ...
- Tail table: u32 count + count u32. Compiled: `5, 0xc,0x10,0x18,0x20,0x30`; shipped: `6, 0xc,0x10,0x18,0x20,0x30,0x38` (the added entry covers the block).
- The decompiler prints the block (as a `/* ... */` comment, "Preload Entries") only for the shipped file; the decompiled text lists, per record,
  the property's Meta/Container (its template definition) - this is why the shipped hoth.res has 138k lines vs 36k.

Can it be regenerated from the .res? Not with what we know. Records are per (object, property) for properties the engine flags as load-filtering
(gameLoadingFlags*, asset refs) plus template-level defaults, ordered by object offset, and need templates.war refs.
We cannot derive the selection rule from the compiler (closed source). So: carry over from the shipped file.
Validity: the records hold body offsets, so the transplant is only valid while the compiled body layout is unchanged (the tool checks
body length and the object table; adding or removing objects makes the preload stale -> would need a real regeneration).

Tool: `tools/mods/war_preload.py` (`info`, `transplant SHIPPED COMPILED OUT [--force]`, `selftest [SHIPPED COMPILED]`, run with `python -I`).
Results (compiled with FrdEmbeddedResCompiler 1.0.6 against the shipped templates.war, then transplanted):
- 9 of 19 sampled small level files (`*_scene.war` etc.) are byte-identical to the shipped files.
- `hoth.war`: size 321,240 == shipped, header + preload + tail identical; 4,458 body bytes still differ. Cause: the bundled .res files are decompiler
  output with 6-significant-digit floats (`185.661f`), so float low bits differ from the shipped binary (e.g. 0x4339a91a vs 0x4339a937).
  The decompiled text of the transplanted file differs from the shipped one by 72 lines, all `//TODO: set the type for targets` comments
  above empty `targets []` arrays (the compiler writes those arrays without the type info).
  Other differing files (cs11b, hoth_walkers, jedi_test, ...) show the same kind of low-byte float differences (checked for cs11b only).
- Byte-exact hoth would need the full-precision source (not available) - the floats in the shipped file cannot be recovered from the text.
Practical conclusion: the compiler plus transplant is lossless in structure and preloads, lossy only at float LSBs; do not recompile levels unless needed.

## 2. AT-TE gun fix (guninfomgr)
- The Wii source uses `ga_*` state template names (the 360 pack uses `gunanims_*`). The Wii AT-TE main gun is `gunInfo ATTEmaingun`
  (`guninfomgr.res` line 3854, `statesTemplate = "ga_aat"`); the 360 pack's equivalent change is `gunanims_aat -> gunanims_atte`.
  `fixpack_war\*.merged` are failed merges (360 text appended after the Wii text); `fixpack_war\guninfomgr.res` equals the Wii file.
- Neither `gunanims_atte` nor `ga_atte` exists in the shipped templates.war (grep of the binary and templates_main.res; present are only
  `ga_aat`, `ga_bfwalker`, ... and `gunanims_dc15/lsabggr/rem`, plus the AT-TE assets `am_ATTE`, `AN_Atte*`, `atte_*`).
  So the fix as written would point the gun at a template that does not exist; the 360 `gunanims_atte` template would have to be added to templates.war.
- Built anyway: `SWBF3_work\fixpack_war\src\data\bf\mgrsetup\guninfomgr.res` (Wii source, only that line changed to `"ga_atte"`) ->
  `SWBF3_work\fixpack_war\out\data\bf\mgrsetup\guninfomgr.war` (40,836 bytes vs shipped 40,828). Decompile diff vs shipped: exactly one line,
  `statesTemplate = "ga_aat"` -> `"ga_atte"`. The compiler does not validate the name: an unknown name is stored as a raw string in the string table
  (a known name is stored as a reference, 3 bytes), so the build succeeds but the reference dangles.
- Gotcha: compiler `-I` paths also serve the main file; adding `-I ..\..\rescomp` made it silently compile the Wii copy instead of the patched one. Use only `-I .` from the folder that holds `data\`.
- Run 4 log (`run4_0112_hoth_orderfix_log.txt` line 57): the EXE already patches the loaded `mgrsetup/guninfomgr.war` at startup:
  `[xrveh] ... CisMttGuns, httGuns, bfRebT4BGuns, bfSithSprGuns, bfCisSnailGuns, bfBWingGuns, mountedHTTGun added (40828 -> 44304 bytes)`.
  An Addon override of guninfomgr.war would be patched in the same way if the EXE parses it by structure; if it keys on the exact shipped size/layout,
  the 40,836-byte file may be refused ("NOT changed") and lose the six vehicles' guns. Untested (the game was not launched). Test by checking that
  log line after placing the file in Addon, and check the patch ordering (that line comes before the templates.war additions at line 137).
- Recommendation: do not ship this fix until a real `ga_atte` states template exists (needs a templates.war change and a decision on what the 360 template contains).
