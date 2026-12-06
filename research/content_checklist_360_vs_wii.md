# Content checklist: Xbox 360 builds vs Wii r2.91120a vs what the recomp already ports (static analysis, 2026-12-06)

Method: file-list/size diffs, text parses of `.res` sources, `FrdEmbeddedResDecompiler` on scratch copies of Wii `.war` (SWBF3_work\content\), the 360's `fsys.pak.str` (49,066 packed-asset paths), the 360 `bf_gold.xenon.map` (class vtables) against `guest_symbols.tsv` (Wii DOL), and the startup log `run4_0112_hoth_orderfix_log.txt`. Nothing was launched. Scripts: scratchpad\agents\content\ (lst.py, ls.py, cmp_ls.py, chr2.py, tpl.py, pakdiff.py). No game data copied into the repo.

Effort key: **D** = data only (Addon overlay, e.g. a levelselect.res row); **W** = needs `.war` editing (templates.war / mgrsetup / level / sound.war); **C** = needs code (new game-mode class, VM/format converter, or EXE hook); **?** = unknown.

## 0. What the sources are (read this first)

| source | what it really is | consequence |
|---|---|---|
| Wii r2.91120a (DATA\files) | latest build here; 226 setup `.war`, 2,624 model dirs, 7,934 anim dirs, 35,017 sound files | **superset of the 360 in models, anims, audio, characters** |
| x360_70217 | pre-alpha 360 dev build (its own README says so); `.res` sources + compiled `embed_xb_v4` (213 setup `.war`) + 5.8 GB paks | earlier than the Wii; many setups are dev leftovers with the menu row commented out or `flags=""` |
| x360_70217_patched | community mod of 70217 (ethicalfall README: Xenia-tuned exe, AI fixes, `mods\` tree, "Copy.res" files) | NOT an official patch; its `levelselect.res` re-enables assault/cruiser rows |
| fixes_data | the fix-pack data dir; its levelselect has the same 5 extra rows as `_patched` (3 assault, `jeditest`, `cruiserconquest`) | community-patch evidence only |
| fixes_overhaul (Mar 17 2008 alpha) | `.res` only (465 files: constants, mgrsetup, templates, levelselect) + xex; no setups, no models | names only; alpha-only rows (`endor_assault`, `reb_mon_calamari`, `rep_crusier_interior`, `shipyard`, `mus_layout_new`) have **no data anywhere** |

Asset-format versions (effort rule: same version = layout probably identical, different = converter needed):

| asset | 360 | Wii | note |
|---|---|---|---|
| embed (setup/mgrsetup/templates `.war`) | embed_xb_v4 | embed_wi_v4 | same version, same big-endian header layout (first 16 bytes comparable); 360 hoth.war 160,660 B vs Wii 321,240 B (Wii carries Preload Entries) |
| anim / sound / atlas / cloud | v21 / v6 / v8 / v1 | v21 / v6 / v8 / v1 | same version; audio is xma vs dsp |
| ob (models) | v184 (.rax) | v194 (.war) | different: model import needs a converter (the recomp's cockpit port proves it is doable per model) |
| nav / terrain / dgeom / omv | 5 / 35 / 7 / 2 | 7 / 44 / 10 / 10 | different: 360 level nav, terrain, VM scripts are older formats |
| textures | x2t (tex_xb_v7) | wit (tex_wi_v2) | recomp already reads x2t via HD\ |

## 1. Already ported by the recomp (per run4 log; "stock" = without mods\patch_order_fix)

| item | log tag | notes |
|---|---|---|
| 6 cut vehicles (MTT, snail tank, HTT, T5-B, B-wing, Sith speeder + HTT turret): 96 templates + guninfo/hud/remote/vehicle_descriptions + per-level slot swaps | [xrveh] (xr3) | **stock build logs 250 "NOT changed"** (patch-order bug); only works with patch_order_fix (31 left, all the converted maps) |
| PC/360-only level objects (Hoth +2 snowspeeders, Endor fleet) | [level] (pco1) | same caveat |
| 360 hangars on 10 maps + Republic IFT + 128 landing pads | [hangars] | works in stock (xbox_hangars=1) |
| 360 cockpits, 10 ships (12 textures) | [cockpits] (xr13), Addon\xbox_cockpits | |
| squad chatter, 296 lines (land spawn/kill/praise/storm, space launch/kill; 4 voice families) | [squad] (xr12), Addon\xbox_squad | the 360 sound db has ~2,030 such speech events (see 5) |
| 360 sound list entries (ship_scrape, gungun_hit, wpn_hothdishlaser) | [xrsnd] (xr5) | only 3 |
| 360 look: sky, colour, bloom, AO, shadows, forests (Endor 1,233 trees, Yavin 1,167), weather/clouds/rain, HDR, screen effects | [look], xr2/6/7/8/9/10/11 | |
| 29 converted SWBF1/SWBF2 maps (16 bf1 + 13 bf2); bf2_fel1 rejected | [maps], Addon\bf2maps, Addon\data\bf\levelselect.res (46 Wii rows + 30) | not 360 content |
| Jedi Arena on (Death Star game types in Instant Action) | [arena] | csgdesc nav/trigger "served as deathstar_h_vs_v" (not on the disc); which game mode actually runs is **unknown** |
| 360 loading screen, thermal-det trail, 360 gun sound events (non_wii) | [patch] | |

## 2. Maps / levels

Same planets and spaces on all builds (no gap): Tatooine, Coruscant, Cato Neimoidia, Dantooine, Desolation, Yavin IV, Hoth, Endor, Bespin, Dathomir, Mustafar, Kashyyyk, Death Star, Star Destroyer, Invisible Hand (+ Tributary, frigate/capital-ship viewers). 360 70217 levelselect = 54 rows, Wii = 46, Wii-only rows are test rooms and `yav_heroesVillains`.

360-only or Wii-menu-less levels (evidence = setup `.res` size / compiled `embed_xb_v4` `.war` size, and menu status):

| level | 360 location (under `Star Wars BattleFront III 70217\`) | 360 menu status | on Wii disc? | recomp | effort |
|---|---|---|---|---|---|
| **Cruiser Conquest** (space+ground stitched: ship + ground setups) | data\bf\setup\cruiser_conquest*.res (_ship: 74,207 B `.res`) | row absent in 70217; enabled in fixes_data/_patched (`cruiserconquest`) | **yes**: cruiser_conquest, _ground, _ship, _net, cruiser_conq_ship_jedi `.war`; csgdesc/nav/trigger for `_ship`; template `sc_cruiser_conquest`; string `STR_LEVELNAME_CRUISERCONQUEST` in keystrings_global.bs | not in Addon levelselect | **D** if the Instant Action list accepts extra conquest rows like the stock ones (log: 16 listed + `converted map rows` from the bf2maps path, decomp_namedae00000.c:16535, so the row source is **?**; otherwise small C). Ground csgdesc not on disc: runtime result **?** |
| Mustafar conquest / H-vs-V / hunt variants | setup\mustafar\mustafar_conquest.res (96,478), _h_vs_v, _hunt (9,780); `.war` 58,408 / 18,964 / 11,876 | rows present but `flags=""` | Wii has plain mustafar + mustafar_hero | no | **W** (Wii mustafar.war has **no** hunt chrlist: grep `mus_hunt` = 0, so a hunt row is not data-only) |
| **Assault** maps: tatooine_assault, coruscant_assault (+`_update`), hoth_ass | setup\tatooine\tatooine_assault.res (138,281; .war 84,516), coruscant\coruscant_assault.res (148,973; 88,136), hoth\hoth_ass.res (258,565; 126,432); omv_v2\scripts\{coruscant,hoth}\assault, tatooine_assault.omv | commented out in 70217; enabled in fix pack | no | no | **C** (needs `CAssaultGMComponent`, absent from Wii DOL) + W + omv |
| **Kashyyyk story** (13th story level) | setup\kashyyyk\kashyyyk_story.res (152,777; .war 89,324) + sounds; omv_v2\scripts\kashyyyk\story\{kashyyyk_story,luke_run,signposting,turfull_holocom} | in 70217 storylevels.res (13 vs Wii's 12) | no setup/omv; story audio `kaskyyyk_wookie_call2armsv1` **is** on Wii | no | **C** (omv v2 -> v10 scripts) + W + storylevels row |
| Challenge levels (18): R2-D2 buzz droids, speeder race, Death Star story/cover-fire/race, Jedi waves (cruiser), tank buster (Dantooine), Kessel run, infantry training (Desolation), escort (Coruscant), Dathomir bounty, AT-AT / cannon (Hoth), Endor marksman/rock-throw/sniper, turret defence (Mustafar) | setup\*\*_chlg_*.res; `.war` 7.8-88 KB each; omv_v2\scripts\*\challenge\ (22 scripts); challengelevels.res | `numChallenges = 0 //18`: all commented out in 70217 | no | no | **C** (challenge track/score classes absent: 360 map has CChallengeInfo/Score/Scores/TrackInfo, Wii symbols only have the frontend select functions) |
| Yavin space conquest | setup\yavin\yavin_spaceconquest.res (120,833; .war 59,680) | **no menu row in any 360 file** | no | no | **W** (+ ? whether its templates exist on Wii) |
| Tatooine ground+space stitched (`tat_wii` = tat_ground_wii + tat_bg_wii + tat_space_wii), `tat_net`, `shipyard`/`shipyard_quake`, `cruiser_conquest_jedi_test` | setup\tat_*.res (tat_space_wii 26,827; .war 16,784), nav_xb_v5 tat_ground/space_wii | no menu row | no (Wii stitch files: cruiser_conquest, _net, testroom_capital only) | no | **W+C?** (nav v5->v7, stitch uses Wii engine only for cruiser) |
| Death Star Jedi Arena (real setup) | setup\deathstar\deathstar_jediarena.res; nav_xb_v5\...\deathstar_jediarena_-_nav.rax; embed_xb_v4 csgdesc\deathstar\deathstar_jediarena*.war | row present with flags Wii/Windows/Local (no `k_ls360` in 70217; the 360 flag appears only in _patched); `k_jediArenaGameMode`, 1p + 2p split | setup .war 3,676 B only; csgdesc/nav missing | served as h_vs_v (see 1) | **W/C** (`CJediArenaGMComponent` is 360-only) |
| Split-screen specific setups (coruscant/tatooine_splitscreen) | setup\*_splitscreen.res (101,541 / 172,817) | not referenced | no | recomp has its own split screen ([split]) | skip |
| Dev: tatooine_vbftest, echo_base, nebulon, duel, terrain_test, testroom_* extras | various | not referenced | partly | - | skip |

## 3. Game modes

Evidence: 360 `bf_gold.xenon.map` vtables (`??_7C*GMComponent`) vs Wii `guest_symbols.tsv`; `k_*GameMode` strings (360 pdb: 11 constants; Wii main.dol: 5).

| mode | 360 | Wii | recomp | effort |
|---|---|---|---|---|
| Conquest | CConquestGMComponent | yes | yes | - |
| Heroes vs Villains | yes | yes | yes | - |
| Hunt | yes | yes | yes | - |
| Story | yes | yes | yes (story not exercised in logs: **?**) | - |
| **Assault** | CAssaultGMComponent, `k_assaultGameMode` | **none** | no | **C** (large) |
| **Jedi Arena** | CJediArenaGMComponent, `k_jediArenaGameMode` | none | "on", via h_vs_v stand-in | **C** to be real; **?** what the stand-in does |
| **Challenge** | CChallengeGMComponent + 4 challenge info/score classes + `k_challengeGameMode` | frontend select functions only | no | **C** (large) |
| **Deathmatch / Team Deathmatch** | CDeathmatchGMComponent, `k_deathmatchGameMode`, `k_teamDeathmatchGameMode` | none (a `deathmatch.omv` exists in both omv sets) | no | **C** (large); no 70217 levelselect row uses it |

## 4. Playable units / heroes / characters

Characters (chrtemplatemgr): Wii 114 entries; 70217 83; alpha 88. The Wii has 41 entries the 360 lacks (x2_*_soldier, wookslave_*, hunt_* ...), so units are mostly a Wii superset. **No 360-only hero** was found in chrtemplatemgr; heromgr was not diffed (**? heroes**: only inferred from chrtemplatemgr).

Recomp column: **no class/unit port appears in run4** (only vehicles, cockpits, squad lines). 360-only character entries (not in Wii chrtemplatemgr), checked against Wii `templates.res` by exact `template <name>` definition, Wii models (`ob_wi_v194`) and anims:

| unit | 360 definition | Wii model | Wii template | Wii anims | effort |
|---|---|---|---|---|---|
| Imperial Royal Guard (melee) `imp_royalguard` | chrs.res `imp_royalguardmelee_{default,npc,player,planningInventory}` | yes (characters/villains/royal_imperial_guard) | **absent** (full `template` grep, no limit: no royal/magna player templates; Wii models also have `_firstpers` variants, so renamed player templates are possible, **?**) | yes (all 360 anim dirs exist on Wii: 0 of 4,705 missing) | **W** (templates.war + chrtemplatemgr; the level class lists and `nameKey` strings in keystrings_global.bs (no writer yet) must also name them: **?**, possibly blocked) |
| Tusken Raider melee `tusken_melee` | chrs.res `tusken_melee_*` | yes | absent (Wii has a playable `tusken_hunt_{player,npc}` for Hunt mode and `tusken_npc_story`; the melee class is the gap) | yes (`am_tuskenraider`) | **W** |
| Republic Lance Trooper `rep_lancetrooper` (+`_trail`) | `rep_lance_trooper_{default,npc,player,trailer}` | yes (vibralance) | absent (only `rep_lance_trooper_npc_story`) | yes (`am_rep_lance`) | **W** |
| Magnaguard `cis_magnadroid` (player + NPC) | chrs.res `cis_magnadroid_{npc,player}` | yes (cis/magnaguard) | absent (anim map `cis_magna2anims` exists) | yes | **W** |
| `reb_sup_no_jet`, `*_challenge` NPCs (Luke ep6, Chewbacca, Han, Leia), `han_solo_challenge` | chrs / chrtemplatemgr | Han yes | absent | ? | low value (challenge-only) |
| `reb_wookieemelee_*`, `kraytdragon`, `x2_moaw_*`, `cis_pilotdroid`, `cis_tridroid`, `reb_c3po/r2d2/r4g9`, `shocktrooper`, `tuskenraid` | chrs.res | models for krayt/c3po/r2d2/r4g9/dwarfspider yes; moaw none | absent as exact templates | ? | **?** (names may be renamed on Wii) |
| `x2_master_of_all_weapons` | only in _patched chrtemplatemgr | - | - | - | skip (mod) |
| Weapon models absent on Wii by name: Han Solo blaster (1st/3rd), Aurra Sing pistol + harpoon, Gamorrean axe, vibrosword, Wookiee combat staff (1st), CIS electrostaff / Force pike (1st-person) | ob_xb_v184 (fsys.pak.str) | **no** | - | - | **C** (ob v184 -> v194 model converter) |
| 360-only model dirs: darktrooper (in-game), newrepublicrebel (in-game), kotavahs_texboned, ex101_cutscene, fuel_cell, turret props (imp_turret_big/small, repfieldgun01, cis_cruiser_turret, reb_turret_infant_*) | ob_xb_v184 | partly (darktrooper/newrepublicrebel have other-LOD/cutscene dirs on Wii) | - | - | **?** (likely renamed dirs; 195 of 1,663 360 model dirs have no Wii path match, 78 distinct basenames) |

## 5. Vehicles

Wii has the **models** for all of these; 360-only are **templates** (exact `template <name>` absent from Wii `templates.res`):

| vehicle | 360 template (templates\ground_vehicles.res / flying_vehicles.res) | Wii model | recomp |
|---|---|---|---|
| MTT, snail tank (+_50/_60/_80 damage variants), HTT, T5-B, Sith speeder, B-wing | cis_mtt, cis_snailtank, reb_htt, reb_t5b, sith_speeder, bwing_fighter | yes | **ported (xr3)** |
| AT-XR (Republic name) | rep_atxr | yes (reb_atxr; Wii template is `reb_atxr`) | n/a (rename) |
| Republic ATTE carrier, CIS gunship, Jedi starfighter, Falcon challenge variant, Y-wing "end", MSE droid, turbolaser, static BARC/hover-tank props | atte_carrier, cis_gunship, jedi_starfighter(_static), mfalcon_challenge, ywing_end, imp_msedroid, rep_turbolaser, static_* | models yes (atte_carrier is referenced by two Wii templates, `cis_gunship` is a Wii editorInstanceName; `millenium_fal`, `jedi_fighter` are in Wii chrlists) | no. **Probably renames, not gaps**: **?**, low value; do not plan work from the 360 names alone |
| Per-level vehicle slots using the new vehicles | in 360 setups | - | ported for bespin, cato, dantooine, desolation, mustafar (log [xrveh]); other maps **?** |

## 6. Sound sets

Audio is **not** a gap: of 7,776 files in the 360 `sound_xb_v6` listing, only **15** have no Wii file with the same stem (all `ingame_signposting` story lines: l00d_020_x1, l00g_060_feroda, l00g_070/080_clone, l00h_*_x1, l00i_*_x1). The Wii has 23,684 files whose stem the 360 lacks (mostly localised speech).

| set | 360 | Wii | recomp | effort |
|---|---|---|---|---|
| Squad/radio chatter events: rdr/sha/wat/tav x lnd/spc (about 260 events each, 2,030 `speech` entries in 360 data\bf\sound\sound.res; 2,030 of 2,032 have a same-named file on the Wii, e.g. rdrlnd001) | present | files present, **events absent from Wii sound.war** (0 hits for rdrlnd001) | 296 lines ported via squad_lines.pak | **W** (extend the xr12 table / add events to sound.war); in-game contexts of the other ~1,700 lines **?** |
| Other 360-only sound events (2,192 total; non-speech ~160: lightsaber idle, force-choke per species, cutscene0..15 music, minigun/disruptor/sniper blasts, AT-AT/ATTE/awing/vulture/trifighter weapon events) | in sound.res | files mostly on disc; event wiring differs (Wii db 21,605 entries vs 360's 5,877) | 3 entries (xr5) | **?** (naming differs; many are probably renamed Wii events, not missing) |
| 15 signposting lines | xma | absent | no | **C/?** (xma to dsp conversion; story-only) |
| Krayt dragon, snail tank, Sith speeder, IFT-T, vehicle sets | .no-footer.wav / xma | present as dsp (stem match) | - | none |

## 7. Space / ground hybrid content

| item | status |
|---|---|
| Stitched setups (`stitchdata` with several setupfiles) | 360: cruiser_conquest, cruiser_conquest_jedi_test, cruiser_conquest_net, shipyard, tat_net, tat_wii, testroom_capital, testroom_capitalship. Wii disc: cruiser_conquest, cruiser_conquest_net, testroom_capital. |
| Cruiser Conquest | on the Wii disc, no menu row (see 2) |
| Hangar to space flow on ground maps | **ported** by xbox_hangars (10 maps) |
| Space conquests Star Destroyer, Invisible Hand, Death Star | on Wii and in Instant Action |
| Yavin space conquest, Tatooine ground+space | 360 only, orphaned (see 2) |
| Frigate/cruiser interiors (`reb_mon_calamari`, `rep_crusier_interior`) | alpha menu names only; no data found |

## 8. Unknowns / not checked

- Whether Cruiser Conquest and the Mustafar rows actually start on the recomp (the ground csgdesc is not on the disc; hunt spawns unknown). Needs a launch, which this task forbids.
- 360 textures (31,106 hashed x2t) vs Wii: not comparable by name; recomp's HD\ folder already uses 360 x2t.
- heromgr, per-level hero lists, difficulty/team-size changes (mostly balance, see rescompiler_and_0112.md).
- Model "absent" findings are by path/basename; renames (e.g. imp_atat vs imp_atat_block) are likely for part of the 78 basenames.
- csgdesc sizes in the merged `data\bf\csgdesc` trees mix `.res` and `.war`; only `embed_xb_v4`/`nav_xb_v5` listings were relied on.
- Whether a recompiled templates.war in Addon is recognised by the EXE's patches (see rescompiler_and_0112.md caution).

## 9. Top 10 missing items, ranked by value / effort

1. **Cruiser Conquest row** (space + ground hybrid, whole level already on the Wii disc): D, add `cruiserconquest` to Addon levelselect.res; verify in game.
2. **Royal Guard, Tusken melee, Lance Trooper, Magnaguard as playable classes**: W (templates.war + chrtemplatemgr); models and anims already on disc, templates/mgrsetup round-trip safe; strings and level class lists unverified, may block.
3. **Hunt rows for Coruscant and Kashyyyk** (not 360 content): D; the Wii coruscant.war and kashyyyk.war carry `mus_hunt1/2` chrlists but no menu row exists on any build. Mustafar hunt is NOT data-only (no chrlist in mustafar.war).
4. **Remaining squad chatter (~1,700 events with audio already on disc)**: W (sound.war events, extend the xr12 table).
5. **Real Jedi Arena** (360 setup + nav_xb_v5): W/C; stand-in already running.
6. **Yavin space conquest** (orphaned 360 setup): W, high value if it loads; Wii template/nav compatibility unknown.
7. **Tatooine ground+space stitched level** (`tat_wii`): W + possibly C; nav v5 vs v7.
8. **Kashyyyk story level**: C (omv v2 to v10) + W; story audio already present.
9. **Assault mode (Tatooine, Coruscant, Hoth)**: C, large; no `CAssaultGMComponent` in the Wii DOL.
10. **Challenge mode (18 levels)**: C, large; disabled even in 70217 (`numChallenges = 0`).

Not worth it: 360-only weapon models (needs an ob v184 to v194 converter), Deathmatch, alpha-only names, the 15 missing signposting lines, 360 vehicle template names (probable renames).
