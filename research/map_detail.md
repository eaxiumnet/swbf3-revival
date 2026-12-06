# Map detail: data-side ways to make maps look richer (static analysis, 2026-12-06)

Nothing was launched, nothing written to `DATA\`, `Addon\`, `HD\` or settings. Sources: Wii `.res` trees in `SWBF3_work\rescomp\data` (decompiled from the Wii `.war`), the 360 70217 `.res` sources (`SWBF3_extracted\x360_70217\...\data\bf`, `gendata\bf`, `assets\bf\particle_v0`), 360 textures `SWBF3_work\x360_fsys`, EXE strings (`BattlefrontIII.exe`), logs (`SWBF3_analysis\run*_log.txt`, `C:\Games\SWBF3_0112\log.txt`). Scratch scripts and the round-trip rig: `SWBF3_work\gfx_research\` (dg.py, lv.py, sd.py, tl.py, pa.py, pf.py, cov*.py, rt\).
Tags: **[V]** verified from a file/log/round-trip, **[?]** inferred or needs a game run (not allowed here).

Bottom line: the 360 70217 build is an earlier pre-alpha, so the Wii level files are a **superset** of it in props and objects. The 360's gain is mostly in values (LOD/cull distances, fog/sky, textures, forests), and the port already imports most of those on the EXE side. What is left is a handful of data knobs, listed in section 6.

## 1. LOD / draw / fade distances

| Where | What it holds | Wii | 360 | Evidence |
|---|---|---|---|---|
| EXE ini `draw_distance` (menu VIDEO SETUP > DRAW DISTANCE: 1 = Wii, 2 = far, 4 = furthest) | multiplies objects' LOD and cull distances and the detail geometry's LOD distances, from the next map | 1.0 | n/a | EXE strings `ini draw_distance = %s %s`, `; VIDEO SETUP: DRAW DISTANCE (1 = as the Wii, 2 far, 4 furthest)`; `[dd]` lines. **[V]** |
| EXE ini `detail_draw_distance` | "how far trees, bushes and small props are drawn" (separate from the above) | 1.0 | n/a | log line 1729 of `C:\Games\SWBF3_0112\log.txt`: `[dd] draw_distance 2.00 ..., detail_draw_distance 1.00` **[V]** |
| Current state | `settings.ini` has neither key (only `; draw_distance_menu`), yet the log shows `draw_distance 2.00` and `detail_draw_distance 1.00`, so the defaults are **2.0 and 1.0** | | | settings.ini lines 61-62 vs log **[V]** (that the ini key names equal the log names is **[?]**) |
| Per-object render block: `render { numLods, lodDist[], detailCullDist }` in `templates.war` (source `data\bf\templates\capital_ships.res` etc.) | per-template LOD and cull | `cis_cruiser` (1 LOD, 1000 m, cull 700 m); `rep_venator` 900 / 700; `imp_stardestroyer` 1700 / 700; `reb_frigate_nebulon` 1000 / 700; `millenium_fal` 2 LODs 500, 550 | `cis_cruiser` 2000 / 2000; `rep_venator` 2000; `reb_frigate_nebulon` 2000 / 2000; `millenium_fal` 40 / 90 | `tl.py`: 12 templates in common, all 12 differ. Log `[dd] an object's LOD distance: 1000 m -> 2000 m`, `cull distance: 700 m -> 1400 m` (Wii values x 2). **[V]** So `draw_distance 2` already reaches the 360's capital-ship numbers; `draw_distance 4` goes beyond them. |
| Detail geometry (trees, rocks, plants): per kind `lods "model, distance"` in `gendata\bf\mgrsetup\detailgeommgr.res` = the shipped `DATA\files\assets\bf\embed_wi_v4\gendata\bf\mgrsetup\detailgeommgr.war` (19,580 B; the Wii `.res` header says it is decompiled from that file; distances sit inside strings, not as floats; `dgeom_wi_v10\*\dgeom.war` holds only instances, none of these numbers) | LOD switch distances per kind | `end_tree_01_big` 50 / 150 / 5000; `end_tree_01_mid`, `_sma` 70 / 5000; `end_bush01/02` 100/150/200; `dan_pebbles` 50/100/200 | `end_tree_01_big` **200** / 500 / 3000; `end_tree_01_mid`, `_sma` 100 / 400 / 1000; `dan_pebbles` 50/100/200; Yavin/Dantooine/forest kinds identical | `dg.py` (91 Wii vs 82 360 kinds; Endor trees are the only common kinds that differ). **[V]** (provenance: decompile of the shipped `.war`). Addon-able file: `Addon\assets\bf\embed_wi_v4\gendata\bf\mgrsetup\detailgeommgr.war`; that the engine reads LODs from it at load is **[?]**. The Wii switches Endor trees to the next LOD 4x sooner. Whether the port's `[look] fuller forests` patch also takes the 360 LOD distances is **[?]**: the `[dd] a detail kind's LOD distances` line appears in no log I have. |
| `mgrsetup\decalmgr` `maxViewDist = 100f` | bullet-hole/decal draw distance | 100 | 100 | identical. `war_roundtrip.ps1`: IDENTICAL after recompile **[V]** |
| `mgrsetup\vistablemgr` `maxLineTestDistanceSq = 2500` | AI sight, not graphics | 2500, maxseers 63 | 2500, maxseers 100 | not a graphics knob |
| `scene_descriptors` `farPlane` | far clip per sky | 18000 (hoth, endor, mustafar, dathomir, desolation), 50000 coruscant, 64000 ambient | same values | `sd.py` **[V]**: no gain available |
| `constants\bf_constants.res` `k_bf_muzzleFlashLODDistance = 30` | muzzle-flash LOD | 30 | n/a | **[V]** low value |
| Characters' model LOD | inside `ob.war` binaries (`ob_wi_v194`) | | | no `.res` knob found. The port only raised AI LOD components 100 -> 256 (`[ai]`). Far T-posing soldiers (playtest #21) are animation LOD, not covered here **[?]** |

**Does `draw_distance_menu` already cover it?** Yes for objects' LOD/cull and detail-geometry LOD (2x by default, 4x at "furthest"). It does **not** cover: fog start/end (section 5), terrain LOD (`dbgmgr terraingradientmaxlod = 2f`, a debug constant), decals, shadows (separate `map_shadow_*` keys present in the EXE), light LOD. `detail_draw_distance` is a separate value and is still at the Wii's 1.0.

Safest knobs, in order: `draw_distance` 4 and `detail_draw_distance` 2-3 (ini/menu, nothing on disk to break); capital-ship `lodDist` is already at 360 parity by `draw_distance` 2 so editing templates.war adds nothing.

## 2. Foliage, debris, particles, decals

| Item | Where defined | Wii vs 360 | Evidence / status |
|---|---|---|---|
| Foliage instances | `dgeom_wi_v10\<map>\<map>_dgloc\dgeom.war` (Wii, binary) vs 360 `data\bf\detailgeom\*.res` (`detailgeominstance` blocks) | Endor 360 4,687 (+ `end_ground` 463, `endor_terrain` 278); Yavin 2,012; Dantooine 188 (pebbles). The 360 has **no** Dathomir/Kashyyyk/Mustafar/Tatooine/Desolation instances | counted with grep **[V]**. The port already adds Endor +1,233 and Yavin +1,167 (`[look] fuller forests`, 48,664 -> 66,036 B and 11,548 -> 28,492 B; about 14 B per instance). Wii Endor therefore held about 3,400, so Endor+port is about 4,640 vs the 360's 4,687: **parity [?]** (the dgeom record size is inferred). Nothing more to import from the 360. |
| Wii-only foliage richness | Wii dgeom sizes: Dathomir 35,416 B, Mustafar 22,652, Kashyyyk 8,700, Desolation 6,180 / 5,052, Tatooine 3,996, Dantooine 3,284 | Wii has more detail geometry than the 360 for Dathomir/Kashyyyk/Mustafar | **[V]** sizes. Adding density beyond the Wii needs a dgeom writer (the EXE has one; none in `tools\`) |
| Particle effect definitions | the game opens the compiled `assets\bf\embed_wi_v4\particles.war` and `gendata\bf\mgrsetup\particlemgr.war` (log `[file]` lines); the loose `particle_wi_v1\particles\**\*.res` (794 files, `emitterRate`, `particleLife`, `emitterSpeed`, `particleBloom` ...); 360: 180 files in `particle_v0\particles` | 165 names in common, **only 40 differ**; 15 are 360-only (`hit_blaster_{blue,green,orange,red}`, `jetpacflame2`, `firesmoke4`, test files). Biggest differences are capital-ship effects: `cap_int_spk` emitterRate 250 -> 1910, particleLife 0.3 -> 2.25; `cap_ext_split` rate 8 -> 90, life 1.98 -> 5.13; `cap_int_stm` 10 -> 32 | `pa.py` **[V]** for the numbers. **No log line shows the loose `.res` being opened** and `particle_wi_v1` is not in `data_wii.pak.str`, so they are probably compile sources: editing them may do nothing; the real route is recompiling `particles.war`, untested **[?]**. The 360 file is the older build, so "more" is not proof of "better" |
| Particle budget | EXE `[limits]` (log lines 1043-1045) | effects 150 -> 1000, emitters 225 -> 2048, particle memory 312 -> 3072 KB | **[V]** headroom exists for denser effects |
| Weather | `scene_descriptors` `WeatherParticles*` | 360 only (Hoth/Dathomir, 2 descriptors); Wii has `snow*` params | **[V]**; the port already does `xbox_weather/rain/clouds` in the EXE (`[look] xr8 xr9 xr11`) |
| Decals / bullet holes | `decalmgr` (100 m, identical); `particleDecalSize` in 192 Wii particle files | no difference | **[V]** |
| Corpse / gib fade | `wii_constants_ai.res` `k_ai_death_corpse_startFadeOutAfterTime = 7.0f // 12.0f on other SKUs` | 7 s vs 12 s | **[V]**; the port already did 7 -> 12 (`[patch] bodies start to fade after 12 s`). Also `k_ragdoll_ang_damp_factor 0.35 // 0.25 other skus` (physics, not looks) |
| Untextured white sprites | playtest #16/#23 (Kashyyyk Yoda, Hoth towers) | missing particle texture | **[?]** needs the effect name; likely a particle `.wit` missing |

## 3. Per-level object counts (360 vs Wii)

Method: top-level object blocks per template in `setup\<map>\<map>.res`, Wii (`lv.py`) vs 360. Totals (Wii / 360): Bespin 1420/360, Cato 1081/336, Coruscant 1161/469, Dantooine 1600/502, Dathomir 1390/401, Desolation 1483/935, Endor 564/420, Hoth 970/448, Kashyyyk 1235/549, Mustafar 1452/576, Tatooine 1482/509, Yavin 1583/515, Death Star 378/220 **[V]**. The Wii is bigger everywhere (soundpads, crates, cover, spawners, doors live only there). The 360 has more of only these things:

| 360-only / more | Where (counts Wii -> 360) | On Wii disc? | Route |
|---|---|---|---|
| Asteroids (`asteroid_small_x2`, `_small`, `_large`, `_medium_x9`) | Desolation 0 -> 88, 0 -> 84, 12 -> 38, 8 -> 34; `asteroid_medium` 12 -> 65 | templates yes (`props.res`) and models in `ob_wi_v194` | level `.war` edit, hits the preload problem **W** |
| Distant sky ships on ground maps: `cis_cruiser_60_scaled_lod`, `_30_scaled_lod`, `cis_cruiser_lod`, `imp_stardestroyer_60_scaled_lod`, `rep_venator`, `reb_mon_calamari`, `cis_droidcontrolship_*` | Dantooine 7+6, Coruscant 4, Tatooine 5+3+2, Kashyyyk 4+3, Mustafar 4+3+3 | models: `cis_cruiser_exterior_60_scaled_lod` and `_30_` **yes**; `imp_stardestroyer_exterior_60_scaled_lod` **no** (Wii has `imp_stardestroyer_60_lod`); templates `cis_cruiser_*_scaled_lod`, `cis_cruiser_lod`, `imp_stardestroyer_60_scaled_lod` **absent** from Wii templates; `rep_venator`, `reb_mon_calamari` present | needs `templates.war` additions plus level edit. High risk |
| Planet cannons: `space_to_ground_cannon`, `ground_to_space_cannon`, `ion_cannon_model`, `remote_gun_control_prop`, `temp_controls_with_health` | on nearly every ground map, 1-4 each | model `props/misc/ion_cannon` yes; templates `space_to_ground_cannon`, `ground_to_space_cannon`, `ion_cannon_model` absent (Wii has `hoth_ion_cannon`, `ion_cannon_remote`) | gameplay feature, not looks |
| `republic_fixed_gun` (Coruscant 4, Cato 3, Mustafar 3), `reb_turret_infant_forest` (Dantooine 3, Endor 6, Yavin 2) | | models `repfieldgun01_barrel`, `reb_turret_infant_forest_barrel` **absent** | not importable without a model converter |
| `guardpoint` Endor 13, Tatooine 10; `desdoorleft/right` Desolation 12 -> 30; Club props Coruscant | | templates present | small |

**Objects already in the Wii files but turned off:** `platformflags = "k_PlatformPC|k_PlatformX360|k_PlatformPS3"` on 52 objects (53 with a platformflags line) in `setup\*` (`pf.py` **[V]**): Endor 24 (20 `imp_stardestroyer_moving`, 1 `imp_superstardestroyer`, 2 CIS + 1 REP ground-vehicle spawners), Kashyyyk 11 (`kas_crate_*` 6, flying spawners 5, one with an empty flag), Hoth 2 (+10 in `hoth_walkers`), Dantooine 4, Dathomir 2. This is exactly what `[level] (pco1)` enables, and it is **already in place** on `C:\Games\SWBF3_0112` (Addon `aaa\data\bf\templates.war` present; the current `log.txt` has pco1 `turned on` lines and 31 `NOT changed`, vs 252 stock **[V]**). Beyond pco1 the data-only object gains are the rows above, and none is cheap.

**Adding more 360 objects via Addon level files:** a recompiled level loses its Preload Entries (hoth.war 259,556 vs 321,240 B). `tools\mods\war_preload.py transplant` restores them only if the body layout is unchanged, so an added object invalidates it. `[?]` Routes that avoid it: (a) the EXE's in-memory level patch (what pco1 does, not data-only); (b) a small separate setup file; the `*_scene.war` files are 15-line dummies (`hoth_scene.res` holds one `dummysceneprop`) and 9 of 19 small setups recompile byte-identical, but I found no reference that loads them, so whether extra objects there would spawn is untested.

## 4. Textures

| Fact | Number | Evidence |
|---|---|---|
| Wii world textures | 8,802 `.wit` in `tex_wi_v2\textures`; sizes (max side): 64 px 1,275, 256 px 4,207, 512 px 1,162, 1024 px 2,021 | `cov2.py` header scan **[V]** |
| 360 textures on disk | 31,102 `.x2t`; 7,538 are diffuse (the others are `m` normal, `s` spec, `t`), 308 `_backup` | `x360_fsys\...\textures` **[V]** |
| Pairs by id (low 2 bits ignored) | 2,522 of the 8,802 Wii textures have a 360 diffuse with the same id; the 360 is larger for 1,220, equal for 944, smaller for 358 | `cov3.py` **[V]**; id match alone is unreliable (58% of true matches are by id, rest by thumbnail, hd_textures.md) |
| Pairs the EXE actually matched with a normal map | 1,254 Wii textures (1,037 distinct 360 diffuse) in `HD\xbox_world_textures.txt` (normal-mapped matches only); by size 1024 px: 699 of 2,021 (35%), 512 px: 251 of 1,162 (22%), 256 px: 247 of 4,207 (6%), 64 px: 26 of 1,275 | `cov2.py` **[V]**; this list covers normal-mapped textures only, so it is a floor for HD coverage |
| HD hash keys in total | about 3,370 (hd_textures.md), about 33% of 10,317 | no hash to wit map, so a per-map figure is **[?]** |
| Per-map HD packs | `b_bes b_cato b_cor b_dan b_datho b_deso b_hoth b_kas b_yav` plus `a_characters`. **No pack for Endor, Tatooine, Mustafar, Death Star** | `HD\dolphin\*.hdpack` listing **[V]** |
| `[gx]` log lines | only positive lines: `HD texture <hash>: WxH instead of WxH` (83 + 15 lines in run 10), `N HD files read`, `special textures on screen`. No miss counter | log scan **[V]**: hit/miss per match cannot be measured from today's logs. A 'HD miss' log line in the EXE would answer it |
| Typical-match estimate | run 10 (Hoth): 47,903 loader-thread lookups, 112 HD files read + 11,894 served again from cache, 48 `HD texture` lines: roughly a quarter of lookups end in an HD picture **[?]** (a lookup may be a repeat or a miss; no miss counter) | `run10_0112_user_hoth_log.txt` |
| Importer rerun | `HD\xbox_textures_stamp.txt` records 31,102 Xbox textures = the 31,102 `.x2t` on `x360_fsys`, so `--xbox-textures` has **already** been run on this set; rerunning adds nothing | **[V]** counts equal |
| Still Wii-resolution in a typical match | UI: `HD\` has **0** misctex entries (playtest #17); the 360's 565 misctex are 4-60x larger. `hd_ui.md` built 274 `.wit` (22.8 MB) under `SWBF3_work\hd_ui\Addon`, **not installed, overlap with DATA unproven**. Also: Wii 64 px and 256 px world textures outside the normal-map match list (an id scan pairs 1,021 of the 4,207 256 px ones, unproven); Endor/Tatooine/Mustafar/Death Star world textures if not in the 783 top-level hdt/rgba files **[?]** | |
| Not in the 360 at all | terrain: 360 `misctex\terrain` 6 vs Wii 6 (same set); particles 44 vs 48; cubemaps 37 vs 48 (HD skies: 8 x2t in `HD\sky`) | `ls` counts **[V]** |

## 5. Lighting, sky, water, shaders in data

All in `mgrsetup\scene_descriptors` (`scene_descriptor_bf sky_<map>` blocks; Wii 20 descriptors, 360 23, 18 in common). The Wii has Wii-only parameters; the 360 has others. `sd.py` **[V]**:

| Parameter | Wii | 360 | Note |
|---|---|---|---|
| `Wii_fogNear / Wii_fogFar` (fixed-function fog) | Hoth 0 / **400**, Dathomir 50 / **300**, Dantooine 50 / **400**, Kashyyyk 0 / 700, Mustafar 0 / 1000, Yavin 0 / 1000, Endor 100 / 1200, Coruscant 0 / 2000, Cato 200 / 3200, Desolation 200 / 4000, Bespin 200 / 10000 | absent (uses `atmosDensity`, fog volumes) | candidate knob: the Wii hides distant terrain at 300-400 m on three maps. Whether the port's `map_fog`/`map_atmosphere` replaces these is **[?]** |
| `atmosDensity` | Hoth 103, Endor 260, Dathomir 1000, Coruscant 130 | Hoth 180, Endor 38, Dathomir 55, Coruscant 600 | the port uses the 360's table in the EXE (`[look] ... density 40 (the 360's ground volume)`) |
| `sunIntensity` | Coruscant 0.83, Desolation 0.26, Kashyyyk 0.8 | 3.0, 3.0, 2.0 | big brightness differences; `map_sun` already "each map's own sun" **[?] which table** |
| `hdrLumWhite` | Hoth 0.97, Coruscant 0.58, Cato 1.84 | 1.32, 1.97, 0.45 | `map_hdr` handled in EXE (`[look] xr6`) |
| `cloudEnabled` | 8 descriptors | 18 | `xbox_clouds` in EXE |
| `lightLOD` | 9 descriptors (stage, ambient, bespin, testroom, cruiser, dantooine, cato, frontend) | 19 (every sky, incl. hoth, endor, mustafar, desolation) | Wii omits it on Hoth, Endor, Mustafar, Desolation, Dathomir, Kashyyyk, Coruscant. Meaning unproven **[?]** |
| `terrainDrawOuterLayers` | 1 on Desolation, Endor, Dathomir, Brad | absent | Wii-only terrain detail ring; could be tried on others **[?]** |
| `terrainMaterialSpecularPower`, `terrainLightmapScale` | Hoth 60/60/60/20, Endor 100/100/50/17, Kashyyyk lightmap 1 | absent | |
| 360-only | `mistEnabled` (0 everywhere), `fogNoiseAmount`, `terrainSunDistance` 10 (Tatooine, Dathomir), `WeatherParticles*` | | likely engine-version params the Wii EXE path ignores **[?]** |
| `farPlane` | 18000 / 50000 / 64000 | identical | |
| Sun shadows, AO, water, sky | EXE keys `map_shadows`, `map_shadow_distance`, `map_shadow_quality`, `map_shadow_strength`, `map_ao`, `map_ao_radius`, `map_water`, `map_water_quality`, `map_water_waves`, `map_atmosphere` (+ `_xbox`, `_brightness`), `map_forests`, `map_forests_endor`, `map_snow` | | all EXE-side; strings present, most are not in the shipped `settings.ini` (defaults **[?]**) |

**Addon override is proven for `mgrsetup` `.war`**: `Addon\assets\bf\embed_wi_v4\data\bf\mgrsetup\guninfomgr.war` (40,852 B) shadows the DATA copy (40,828 B) and the log shows `[xrveh] ...guninfomgr.war: ... added (40852 -> 44328 bytes)` plus `[file]` for it (log lines 50, 1708); `Addon\data\bf\levelselect.res` shadows too (line 1763) **[V]**. Overriding an existing `.wit`, or a `gendata` `.war`, is still unproven.

Round trip: `decalmgr.res` recompiles byte-IDENTICAL; `vistablemgr` and `scene_descriptors` are SAME-DATA (0 differing decompiled lines, different layout) with `tools\mods\war_roundtrip.ps1` on a scratch copy (`gfx_research\rt`) **[V]**. The three `.war` are loaded with no startup patch lines (no `[patch]` or `[xrveh]` entry mentions them), so an Addon override should not collide with the EXE's patches **[V from log, behaviour in game ?]**.

## 6. Top 5 changes (visual payoff vs risk)

Prerequisite, already in place: `patch_order_fix` / pco1 (see section 3). Addon override of `mgrsetup` `.war` is proven (section 5), so #3 and #4 use the same pipeline as `mods\bolt_range`.

| # | Change | Payoff | Risk | Files | Verify |
|---|---|---|---|---|---|
| 1 | `draw_distance` 4 (menu FURTHEST) and `detail_draw_distance` 2 to 3 | Medium-high on forest maps (Endor, Yavin, Kashyyyk, Dathomir) and capital ships | None on disk; frame-time cost on busy maps | `settings.ini` `[graphics]` or the in-game DRAW DISTANCE row (writes it) | log `[dd] draw_distance 4.00 ..., detail_draw_distance 2.00`; same-spot Endor screenshots; `show_fps` |
| 2 | Restore the 360's detail-geometry LOD distances for Endor trees (`end_tree_01_big` 50/150/5000 -> 200/500/3000; `end_tree_01_mid`, `_sma` 70/5000 -> 100/400/1000) | Medium on Endor (trees keep full models 4x farther), only if the port's forest patch has not already done it **[?]** | Low-medium: compile-safe by construction (decompile of the shipped file) but engine use and `gendata` override unproven | `SWBF3_work\rescomp\gendata\bf\mgrsetup\detailgeommgr.res` (edit 3 lines) -> compile -> `Addon\assets\bf\embed_wi_v4\gendata\bf\mgrsetup\detailgeommgr.war` | no new `NOT changed` in the startup log; Endor screenshot at 150-400 m; delete the file to revert |
| 3 | Push the Wii fog back: `Wii_fogFar` Hoth 400, Dathomir 300, Dantooine 400, Kashyyyk 700, Mustafar/Yavin 1000 (x2 to x4, or toward the 360 atmosphere look) | Medium-high on Hoth/Dathomir/Dantooine if the Wii fog still applies with `map_fog 1`; none otherwise **[?]** | Low: `scene_descriptors.res` round-trip SAME-DATA | `SWBF3_work\rescomp\data\bf\mgrsetup\scene_descriptors.res` -> `FrdEmbeddedResCompiler -I . -o out -l <DATA>\files\assets\bf\embed_wi_v4\data\bf\templates.war data/bf/mgrsetup/scene_descriptors.res` -> `Addon\assets\bf\embed_wi_v4\data\bf\mgrsetup\scene_descriptors.war` | A/B screenshot at the same Hoth spot; delete to revert |
| 4 | Terrain and light detail, same file as #3: `terrainDrawOuterLayers = 1` on Hoth, Kashyyyk, Mustafar, Yavin, Tatooine (Wii has it only on Desolation, Endor, Dathomir, Brad); `lightLOD = 1` where the 360 sets it and the Wii omits it | Low-medium, meaning unknown **[?]** | Low-medium (fps or lighting change) | the same `scene_descriptors.war` (one build, tested separately) | A/B screenshots; fps |
| 5 | HD menu/HUD textures: install the 274 converted `.wit` | High for what is on screen every second (HD has 0 misctex); not map geometry | Medium: overriding DATA `.wit` unproven | `SWBF3_work\hd_ui\Addon\assets\bf\tex_wi_v2\misctex\...` -> `Addon\assets\bf\tex_wi_v2\misctex\` | open the options menu and HUD; `[file]` lines show the Addon path |

Also small: `decalmgr` `maxViewDist` 100 -> 200 (recompile IDENTICAL, Addon-able like #3; bullet-hole range only). Particle tuning is not ranked: the loose `particle_wi_v1` `.res` are probably not read at run time (section 2); the route would be a recompile of `particles.war`.

Not recommended (high risk for what they add): adding the 360 sky cruisers, planet cannons or Desolation asteroids to level `.war` (needs `templates.war` additions plus lost Preload Entries); more 360 foliage (already at parity); the 360-only gun/turret models (no converter).

## 7. Open questions (need a game run, forbidden here)

1. Does `Wii_fog*` still drive fog with `map_fog 1`? Does `lightLOD` change anything?
2. Do `settings.ini` keys `draw_distance` and `detail_draw_distance` use exactly those names? Does `draw_distance` really default to 2?
3. Does the port's forest patch also use the 360's Endor LOD distances (200/500/3000 vs the Wii's 50/150/5000)?
4. Real HD hit rate per map: needs a miss counter in the EXE or the hash-to-wit table.
5. Do `*_scene.war` extra objects spawn? Does Addon override DATA `.wit`?
