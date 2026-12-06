# SWBF3 PC: extension plan

## Layout
- C:\Games\SWBF3                      clean install (v0.4.2, reviewed EXE, update_check = 0, windowed); DATA = junction to Wii files
- Downloads\SWBF3_sources            archive.org items + verified v0.4.2 release packs
- Downloads\SWBF3_extracted          wii_r2.91120a, fixes_data, fixes_overhaul (360 alpha Mar 2008), x360_save, (70217 next)
- Downloads\SWBF3_analysis           report, Ghidra projects, decompiles, symbol tables, tools

## Decompiles
| what | project | output |
|---|---|---|
| PC EXE (x64), raw | ghidra_proj/SWBF3 | decomp/ (31,721 fns) |
| PC EXE, Wii-named (27,662 renamed) | ghidra_proj/SWBF3 | decomp_named/ |
| Wii main.dol (Gekko), 29,630 named | ghidra_dol/SWBF3_DOL | decomp_dol/ — the real game logic |
| 360 70217 xex (XEXLoaderWV installed) | todo | todo |
Symbols: guest_symbols.tsv (29,630, from the EXE's embedded table), host_guest_map.tsv.

## How changes get in (most stable first)
1. settings.ini toggles (dozens of patch families already in the EXE) — inventory them first.
2. Addon\ overlay: replaces/adds Wii disc files (data\*.res text configs, assets\*.war, textures). No code change.
3. Code: proxy-DLL hook layer keyed by *guest* address (survives upstream rebuilds); caveat: folded/inlined hosts.
   Report genuine engine bugs upstream ("native port chat") instead of patching around them.

## Work items
1. [ ] Baseline run (windowed): boot → menu → one Instant Action match per map; record log.txt, crashes, fps.
2. [ ] 360 fix pack/AI patch: 3-way merge (70217 unpatched → fix pack = delta; apply delta to Wii .res) → Addon\data.
       Plain copy is wrong: fix-pack vs Wii differ in 86/159 shared files mostly due to 360/Wii divergence.
3. [ ] 360 content inventory: 70217 + Mar-2008 alpha vs Wii — maps, modes, units, sounds absent from the port.
4. [ ] Pandemic SWBF1/2: the EXE already has a bf2maps pipeline (Addon\assets\bf\bf2maps, bf1_tat1 = Dune Sea);
       find its expected formats (*_anims.txt, *_water.txt) and port more maps/units/balance.
5. [ ] Free Radical titles (TimeSplitters/Haze): same studio engine family — compare .res/.war formats before planning.
6. [ ] Stability: triage crashes from log.txt via guest addresses → decomp_dol functions.
7. [ ] Performance: profile with the built-in frame_watch / sampler ([why] lines), tune settings.

## Baseline run 1 (2026-12-06, v0.4.2, windowed 1600x900, logs: run1_log.txt)
- Boot → profile → menus → Instant Action Endor Conquest (32v32 AI) 3+ min: no crash, no guest faults, clean exit.
- Menus need real input (SendInput); F12 writes 1600x900 client screenshots to screenshots\ (exact click coords).
- Perf: ~108 fps in match, game thread 890–920 ms busy per second → CPU-bound on recompiled game code
  (AI/physics/scripts), GPU thread ~740 ms. Optimisation target = game thread, not rendering.
- BUG (upstream, reproducible on 2 launches): startup patch pass handles data\bf\mgrsetup\*.war and level .war files
  before data\bf\templates.war gets the six 360 vehicles' templates, so 250 patches log "NOT changed":
  xr3 cut vehicles (guninfomgr/hudmgr/remote_/vehicle_descriptions, per-level slots) and pco1 PC-only level objects
  (Hoth's extra snowspeeders, Endor's fleet...). Check lives in FUN_14210e430 (decomp_named/142100000.c:9294).
  Root cause and local workaround: see research/rescompiler_and_0112.md and mods/patch_order_fix (not a DATA issue).
- 28 converted map rows exist after the game's 16 in Instant Action (SWBF1/2 ports) — to inventory.
- Converted maps (Addon\assets\bf\bf2maps, runtime/extra_maps.cpp; tools/bf2maps convert_bf1.py upstream, not shipped):
  16 SWBF1 (bf1_bes1/2 end1 geo1 hot1 kam1 kas1/2 nab1/2 rhn1/2 tat1/2 yav1/2) + 13 working SWBF2 (cor1 dag1 dea1 geo1
  kam1 kas2 mus1 myg1 nab2 pol1 tan1 tat3 uta1). bf2_fel1 (Felucia) rejected "not a whole map file" by FUN_141e1ad60
  (needs two parsed fields set; its posts use CPn-1 ids). Format: level/planet/name/post lines + optional _fog/_water/_anims.

## SWBF2 mods / web sources (2026-12-06)
- SWBF2 PC mods (ModDB, Nexus) are Zero-engine `.lvl` files: nothing the FRD engine can load.
- A converted map in this port = csgdesc/setup/nav `.war` + `ob.war` + a minimap `.wit` (binary FRD), produced by an
  unreleased upstream converter. More maps are blocked until there is an FRD `.war`/`ob.war` writer.

## Current priorities (2026-12-06, updated)
Done: 01/12 build installed side by side at C:\Games\SWBF3_0112 (DATA junction, windowed). Compiler gate run
(research/rescompiler_and_0112.md): mgrsetup/templates OK, setup/level files lose Preload Entries.
Note: the 01/12 build does NOT fix the patch-order bug with archive.org DATA (still 250 "NOT changed").
1. Report upstream: root cause found (research/rescompiler_and_0112.md): the startup pass walks a path-sorted std::map,
   so templates.war is cached after mgrsetup/ and setup/ were already checked. Confirmed in game: 01/12 Hoth = Wii layout.
   Proper fix = code (templates.war first). Local workaround done: mods/patch_order_fix (252 → 31 "NOT changed").
2. Baseline 01/12: Hoth Conquest ~186–233 fps. Game thread reads 860–984 ms/s at both 108 and 220 fps, so that metric
   does not show the bottleneck; compare frame times on Endor 32v32 vs run1 before choosing an optimisation target.
3. mods/fixpack_war (opt-in): guninfomgr AT-TE gun anim fix first; compile against shipped templates.war, check in game.
4. fixpack_ai on 01/12: compare AI stats from run2 (v0.4.2 + fixpack_ai, SWBF3_analysis\run2_fixpack_ai_log.txt) with 01/12.
5. Preload Entries: find how the shipped .war stores them (decompiler -p) before touching level files.
6. Felucia (bf2_fel1) rejection; symbol-table extractor (tools/re/extract_symbols.py) for the 01/12 EXE.
