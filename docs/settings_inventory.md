# SWBF3 PC recomp: settings.ini inventory

Sources: `C:\Games\SWBF3_0112\settings.ini` (01/12 build) and `C:\Games\SWBF3\settings.ini` (v0.4.2 build). Descriptions come from the ini comments, or from `run4_0112_hoth_orderfix_log.txt` where the log explains the key. Where neither says anything, the description is "unknown".

Conventions:
- "not set (commented: X)" means the key appears only as a `; key = X` line, so the game uses its default.
- "not present" means the key does not appear in that file.
- Keys that appear in both files as commented lines have identical values in both builds.
- Keys named in the log but absent from both files are not listed here.

| key | 01/12 value | v0.4.2 value | category | what it does |
|---|---|---|---|---|
| renderer | dx11 | dx11 | graphics | Graphics system: dx11 (Direct3D 11, fastest) or opengl. |
| fullscreen | 0 | 0 | graphics | 1 = borderless full screen, 0 = window; Alt+Enter switches while playing. |
| window_width | 1600 | 1600 | graphics | Window width in pixels when fullscreen = 0. |
| window_height | 900 | 900 | graphics | Window height in pixels when fullscreen = 0. |
| vsync | 0 | 0 | graphics | 1 = wait for monitor refresh (no tearing); 0 = draw as fast as possible. |
| render_scale | 0 | 0 | graphics | Multiple of the Wii's resolution drawn at (1-8); 0 = picked from screen size. |
| hd_textures | 1 | 1 | graphics | 1 = HD textures from the HD folder; 0 = the Wii's own textures. |
| hd_cache_mb | 2048 | 2048 | graphics | MB kept for decoded HD textures so they are not reloaded; 0 = off. |
| normal_maps | 1 | 1 | graphics | 1 = normal-mapped (bumpy, lit) surfaces from the Xbox 360 version; 0 = flat Wii look. |
| hd_texture_half | not set (commented: 1) | not set (commented: 1) | graphics | HD textures at half size; 1 = on every PC, 0 = never. |
| spec_maps | not set (commented: 1) | not set (commented: 1) | graphics | 1 = specular maps (shine on armour, metal, wet surfaces); 0 = no shine. |
| full_res_textures | not set (commented: 1) | not set (commented: 1) | graphics | 1 = Wii textures drawn at full resolution; 0 = as the Wii drew them. |
| gpu_card_first | not set (commented: 1) | not set (commented: 1) | graphics | 1 = use the graphics card rather than an integrated chip Windows or the driver picks (laptops); 0 = Windows' choice. |
| map_ao | not set (commented: 1) | not set (commented: 1) | graphics | Ambient occlusion (soft shadows in corners and under objects). |
| map_shadows | not set (commented: 1) | not set (commented: 1) | graphics | The sun's shadows. |
| map_heat_haze | not set (commented: 1) | not set (commented: 1) | graphics | Heat haze over hot ground and engines. |
| map_hdr | not set (commented: 1) | not set (commented: 1) | graphics | Eye adaptation: picture brightens and darkens between dark and bright places. |
| map_dof | not set (commented: 1) | not set (commented: 1) | graphics | Depth of field: far objects (and close-up when aiming) out of focus. |
| map_colour | not set (commented: 1) | not set (commented: 1) | graphics | Colour grading of each map as the Xbox 360 version tints it. |
| map_bloom | not set (commented: 1) | not set (commented: 1) | graphics | Soft glow around the brightest parts of the picture. |
| map_glow | not set (commented: 1) | not set (commented: 1) | graphics | Glow on lights and bright surfaces. |
| map_sun_rays | not set (commented: 1) | not set (commented: 1) | graphics | Rays of light from the sun. |
| map_flare | not set (commented: 1) | not set (commented: 1) | graphics | Lens flare when looking towards the sun. |
| map_rim_light | not set (commented: 1) | not set (commented: 1) | graphics | Thin rim light around soldiers and vehicles. |
| map_fog | not set (commented: 1) | not set (commented: 1) | graphics | The maps' fog. |
| map_sky | not set (commented: 1) | not set (commented: 1) | graphics | The Xbox 360's sky dome and suns. |
| map_atmosphere | not set (commented: 1) | not set (commented: 1) | graphics | The sky's atmosphere: distance fading into the sky colour. |
| map_snow | not set (commented: 1) | not set (commented: 1) | graphics | Falling snow on snowy maps. |
| map_steam | not set (commented: 1) | not set (commented: 1) | graphics | Steam and smoke. |
| gpu_tnl | 0 | 0 | graphics | Transform and lighting on the graphics card; marked experimental, 0 = on the CPU. |
| split_two_monitor | 0 | 0 | graphics | 1 = in a two-player match, player 2's screen goes on another monitor (set by VIDEO SETUP). |
| split_two_monitor_screen | 1 | 1 | graphics | Monitor for player 2 when split_two_monitor = 1, numbered as Windows numbers monitors. |
| map_shadows_level | not present | 1 | graphics | Optional world sun shadows (v0.4.1 release notes: `map_shadows_level = 1`); the line is blank in the 01/12 ini. |
| fps_limit | 0 | 0 | performance | Highest frame rate drawn; 0 = no limit. |
| shaders_ahead | not set (commented: 1) | not set (commented: 1) | performance | 1 = compile the game's shaders while menus show, so the first matches don't stutter. |
| render_thread | 1 | 1 | performance | 1 = drawing done on a second CPU thread; 0 = one thread. |
| gpu_thread | 1 | 1 | performance | 1 = graphics commands handed to their own thread; 0 = game thread. |
| gx_front_thread | 1 | 1 | performance | 1 = graphics commands also read on their own thread; 0 = game thread. |
| vertex_threads | 3 | 3 | performance | CPU threads that prepare model vertices (1-4). |
| vertex_pal | 1 | 1 | performance | 1 = vertex threads also do animated models (soldiers); 0 = graphics thread does them. |
| vertex_simd | not set (commented: 1) | not set (commented: 1) | performance | 1 = vertex threads work on 8 vertices at a time on AVX2 processors. |
| physics_thread | 1 | 1 | performance | 1 = physics runs on its own thread while the frame is drawn; 0 = game thread. |
| physics_islands | 1 | 1 | performance | Independent physics body groups solved on several threads; 2 also runs collision checks there; 0 = one after another. |
| physics_island_threads | 3 | 3 | performance | Extra threads for physics_islands (1-7). |
| disc_async | 1 | 1 | performance | 1 = disc file reads on their own thread; 0 = game thread. |
| disc_read_ahead | 1 | 1 | performance | 1 = the next game files are read ahead of need. |
| hd_load_thread | not set (commented: 1) | not set (commented: 1) | performance | 1 = HD textures read and decoded on their own thread; 0 = graphics thread. |
| hd_wait_ms | not set (commented: 2) | not set (commented: 2) | performance | Milliseconds a frame waits for an HD texture before drawing the Wii's picture. |
| cpu_fit | not set (commented: 1) | not set (commented: 1) | performance | 1 = fit helper threads to the CPU's thread count and raise game thread priority on small CPUs; 0 = as set above. |
| cpu_fit_priority | not set (commented: 1) | not set (commented: 1) | performance | 1 = on low-thread CPUs the game thread gets higher priority than helpers; 0 = all normal. |
| match_ai_per_team | 32 | 32 | AI | Match Settings' AI per team at start (1-64); 32 = a 32 v 32 match. |
| ai_rocket_infantry | 0.1 | 0.1 | AI | Share of heavy bots' weapon checks that use the rocket on a soldier more than 10 m away (1 = always, 0 = only vehicles and heroes). |
| ai_rocket_soldier_damage | 1.2 | 1.2 | AI | Most a bot's rocket does to a soldier (a soldier has 1.6 health; the game's rocket does 2.6); 0 = the game's. |
| mouse_sensitivity | 1.0 | 1.0 | gameplay | Mouse turn speed (1.0 = normal). |
| invert_mouse_y | 0 | 0 | gameplay | 1 = moving the mouse forward looks down; 0 = looks up. |
| pointer_flight | 0 | 0 | gameplay | Starfighters: 1 = mouse moves a pointer and the ship turns toward it; 0 = mouse turns the ship directly. |
| controller | 1 | 1 | gameplay | 1 = game controller works (console controls); keyboard and mouse give PC controls; 0 = keyboard and mouse only. |
| keybinds | not set (commented: 1) | not set (commented: 1) | gameplay | 1 = keys as set in Options > Controls (keybinds.ini); 0 = the game's original keys. |
| npc_stand_firm | not set (commented: 1) | not set (commented: 1) | gameplay | 1 = soldiers playing a scripted animation stand firm when walked into; 0 = they can be pushed around. |
| story_walk_guard | not set (commented: 1) | not set (commented: 1) | gameplay | 1 = a campaign character whose scripted walk gets nowhere is moved to where he was going; 0 = the game waits. |
| rocket_splash | 1 | 1 | gameplay | 1 = infantry rocket launchers have very little splash; 0 = the game's own splash. |
| rocket_splash_damage | 0.15 | 0.15 | gameplay | Splash damage at 0.5 m from the blast (the game's is 1.0). |
| rocket_splash_radius | 2.5 | 2.5 | gameplay | Metres from the blast beyond which there is no splash (the game's is 5). |
| sith_infiltrator_scale | 0.5 | 0.5 | gameplay | Sith Infiltrator size (hero ship size; 1 = the game's; range 0.3 to 1.5). |
| falcon_scale | 0.45 | 0.45 | gameplay | Millennium Falcon size (hero ship size; its turrets go with it). |
| jedi_starfighter_scale | 0.67 | 0.67 | gameplay | Jedi starfighter size (hero ship size; 1 = the game's). |
| slave1_scale | 1 | 1 | gameplay | Slave I size (hero ship size; 1 = the game's). |
| volume | 1.0 | 1.0 | audio | Game volume, 0.0 (silent) to 1.0 (full). |
| random_sounds | 0 | 0 | audio | 1 = sounds with several versions (footsteps, shots, voices) pick one at random; 0 = always the first. |
| sound_thread | 1 | 1 | audio | 1 = sound mixed on its own thread; 0 = game thread. |
| show_fps | 1 | 1 | UI/menus | 1 = frame rate counter in the corner (F3 toggles it in play); 0 = hidden. |
| draw_distance_menu | not set (commented: 1) | not set (commented: 1) | UI/menus | 1 = the DRAW DISTANCE row in the game's options; 0 = hidden. |
| graphics_menu | not set (commented: 1) | not set (commented: 1) | UI/menus | 1 = the HD TEXTURES and SCREEN EFFECTS rows in the game's options; 0 = hidden. |
| hints | 0 | 0 | UI/menus | 1 = hint boxes under the score bar shown; 0 = off. |
| talking_head_look | 1 | 1 | UI/menus | Radio talking head: 0 = Wii hologram, 1 = solid, 2 = solid with the hologram over it. |
| help_text_wrap | not set (commented: 1) | not set (commented: 1) | UI/menus | 1 = help pop-up text wraps onto several lines; 0 = as the Wii drew it. |
| minimap_vehicle_icons | not set (commented: 1) | not set (commented: 1) | UI/menus | 1 = vehicles on the minimap with their own top-down pictures; 0 = the Wii's icons. |
| cursor_scale | 0.6 | 0.6 | UI/menus | Size of the menu cursor (1.0 = original). |
| xbox_hangars | 1 | 1 | content-from-360 | 1 = frigate hangars as on Xbox 360, IFT tanks in place of hover tanks, room for more vehicles; 0 = the Wii's hangars and vehicles. |
| xbox_rain | not set (commented: 1) | not set (commented: 1) | content-from-360 | Rain on the maps that have it on the Xbox 360. |
| xbox_lightning | not set (commented: 1) | not set (commented: 1) | content-from-360 | Lightning flashes in the rain (with xbox_rain). |
| xbox_clouds | not set (commented: 1) | not set (commented: 1) | content-from-360 | The Xbox 360's moving clouds. |
| test_cpu_threads | not set (commented: 4) | not set (commented: 4) | debug/other | Runs the game on only this many CPU threads, to test a smaller PC; leave out to use all. |
| ai_log | 1 | 1 | debug/other | 1 = notes on bot activity in log.txt every 30 s, and each side's plan; 0 = off. |
| net_port | 0 | 0 | debug/other | UDP port for multiplayer; 0 = the game's own (60004 or 30000). |
| net_log | 0 | 0 | debug/other | 1 = first 200 multiplayer packets each way written to log.txt; 0 = off. |
| frame_watch | 0 | 0 | debug/other | 1 = record thread timing to frame_watch.fwr (about 90 MB a session); 0 = off. |
| freeze_watch | not set (commented: 1) | not set (commented: 1) | debug/other | 1 = log.txt says where the game was if it stops drawing for 5 s. |
| story_trace | not set (commented: 1) | not set (commented: 1) | debug/other | 1 = campaign objectives and long script waits logged to log.txt. |
| gpu_timing | not set (commented: 1) | not set (commented: 1) | debug/other | 1 = graphics card time per frame part logged to log.txt every 30 s. |
| sound_watch | not set (commented: 1) | not set (commented: 1) | debug/other | 1 = log.txt notes sound problems (distortion, repeats, cut-outs). |
| sound_watch_capture | not set (commented: 1) | not set (commented: 1) | debug/other | 1 = also records the last 20 s of each sound problem as a WAV; 0 = notes only. |
| update_check | not present | 0 | debug/other | Self-updater from GitHub (added in v0.4.1; 0 = off). We keep it off on v0.4.2; the 01/12 EXE has no updater. |

## Counts

Total: 93 keys (91 in the 01/12 file, 93 in the v0.4.2 file). frame_watch appears twice in the 01/12 file (commented and active); it is counted once.

By category: graphics 33, performance 17, AI 3, gameplay 14, audio 3, UI/menus 8, content-from-360 4, debug/other 11.

## Keys present in only one build

- v0.4.2 only: `map_shadows_level = 1` (in the logs and testing section, before [testing]); `update_check = 0` (in a new [update] section).
- 01/12 only: none.

## Keys whose values differ

None. Every key present in both files has the same value in both. The only other difference is a missing blank line before `[testing]` in v0.4.2.
