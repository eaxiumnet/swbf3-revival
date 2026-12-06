# ResCompiler round-trip gate and the 01/12/2026 build (2026-12-06)

## FrdEmbeddedResCompiler 1.0.6 (rcases) vs the shipped Wii r2.91120a files
Setup: scratch copy of `DATA\files\data` overlaid with the compiler bundle's `data\`; compiled against the shipped
`templates.war` (`tools/mods/war_roundtrip.ps1`).

| file | result |
|---|---|
| `templates.war` (from `templates_main.res`) | 2,533,032 vs 2,502,064 bytes; decompiled text identical except 13 signed zeros (`-0f`/`0f`) → same data, different layout |
| `mgrsetup/guninfomgr.war` | byte-identical |
| `mgrsetup/hudmgr.war` | same size, decompiled text identical → same data |
| `setup/hoth/hoth.war` | 259,556 vs 321,240 bytes: the shipped file carries a **Preload Entries** block the compiler does not emit |

Verdict: safe for mgrsetup (and templates, untested in game); **not** safe for level/setup files until preloads are
handled (would drop the level's preload list).

## 360 fix pack: mgrsetup changes (70217 unpatched → FreeRadicalArchive fix pack)
Small and opinionated, so hand-pick rather than auto-merge:
- guninfomgr: AT-TE gun `statesTemplate gunanims_aat → gunanims_atte` (looks like a real fix), two attach-position tweaks
- autoaimmgr: lockedTargetModifier 0.5 → 0.3
- teammembermgr: maxPlayers 32 → 40 per team (risky: pools/slots sized for 32)
- difficultymgr: all difficulties flattened to damage ×1.6, hit probability ×1.2 (balance change, not a fix)
- chrtemplatemgr: special classes' AI swapped to basic troopers; `x2_master_of_all_weapons` un-commented; 3 heroes added to a list
- obinstmgr: whitespace only

## 01/12/2026 build startup (archive.org Wii DATA, templates.war sha256 ac6104c0…)
`log.txt`: still **250 "NOT changed"**, same as v0.4.2:
- `[xrveh] …mgrsetup/{guninfomgr,hudmgr,remote_descriptions,vehicle_descriptions}.war: NOT changed (the vehicles' templates aren't in (templates.war))` at log line ~44
- `[level] (pco1) <level>.war: NOT changed (templates.war's strings not known)` for every level
- the `templates.war` patches (where the 360 vehicle templates are added) run later, from log line ~316.

- Both features are on (log lines 11 `(xr3) … on`, 15 `(pco1) … on`); `templates.war: the six vehicles' templates added`
  only at line 328. KadeFett's own install guide uses this same archive.org rar, so a DATA mismatch is unlikely.
- Caution: a recompiled templates.war in Addon is laid out differently (31 KB); the EXE's templates patches may not
  recognise it. Compare the count of `templates.war:` patch lines before/after any such experiment.

In game (run 3, 2026-12-06, 01/12, Hoth Conquest GCW, planet only): loads and plays, ~200–233 fps, game thread
905–937 ms/s. Log line 224: `[level] (pco1) hoth.war: NOT changed (templates.war's strings not known)` → the match
uses the Wii's Hoth layout; the two extra snowspeeders are not added. (Log: SWBF3_analysis\run3_0112_hoth_log.txt.)

### Root cause (v0.4.2 decompile; same messages and behaviour in 01/12)
- The startup patch pass (FUN_141de6a00) iterates a `std::map` keyed by file path, so files are visited in byte order:
  `data/bf/menus/…`, `mgrsetup/…`, `setup/…`, `sound/…`, then `data/bf/templates.war`, then `timelines/…`.
- Per-file hook FUN_141f3cc40 (called from dispatcher FUN_141fbb9c0) caches templates.war's string table and sets
  flag DAT_145b5a230 only when it sees templates.war (exact, case-sensitive suffix `/data/bf/templates.war`, FUN_141f3cb00).
  Level files visited earlier find the flag 0 → "strings not known"; the xrveh checks likewise run before the six
  vehicle templates are added to templates.war.
- Deterministic on every machine (map order), so it is not a DATA difference. Renaming/case tricks fail the exact
  suffix match, but a copy at a path that sorts first (`Addon\assets\bf\aaa\data\bf\templates.war`) works:
  252 → 31 "NOT changed", Hoth +2 speeders, Endor +24 objects, stable match (mods/patch_order_fix, run 4).
  **Proper fix belongs upstream:** visit `data/bf/templates.war` (and its xrveh additions) before the rest of the pass,
  or run the mgrsetup/level hooks in a second pass.
→ Report upstream (KadeFett's server, bug reports) with this root cause.
