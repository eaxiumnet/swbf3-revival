# Graphics overhaul, multiple GPUs, Steam Deck and handhelds: plan (2026-12-06)

Status tags: [V] verified (log, EXE import or string), [?] not tested yet.

## Where the frame time goes
- [V] On an RX 7900 XTX the GPU needs **1.2–1.8 ms per frame**, of which ambient occlusion is 0.25–0.38 ms (the log's `[dx11] (gt1)` lines). The **game thread is busy ~950 ms of every second** (`[gpu] per second` lines).
- So the game is CPU-bound on the recompiled game code. There is a lot of GPU headroom for better graphics, and more GPUs will not raise the frame rate.

## 1. Graphics overhaul
What the port already has (settings.ini, see docs/settings_inventory.md) [V]:
- `normal_maps` (normal maps from the 360 version)
- `map_ao`, `map_shadows` / `map_shadows_level`, `map_hdr`, `map_bloom`, `map_fog`, `map_steam`
- `full_res_textures`
- `render_scale` 1–8: draws at a multiple of the Wii's resolution, i.e. supersampling
- `gpu_tnl` (experimental)
- HD textures from the 360 (`HD\`, `--xbox-textures`)

What we can add, best payoff first:

| # | change | route | status |
|---|---|---|---|
| 1 | HD menus, HUD and icons | 274 Xbox 360 UI textures converted to `.wit` (`tools/textures/x2t_to_wit.py`, research/hd_ui.md) | built, install + screenshot check next |
| 2 | More detail in the maps: draw distance, foliage, 360-only props, higher-res world textures | data-side `.res` / level changes; research/map_detail.md (in progress) | researching |
| 3 | AI-upscaled textures for what the 360 never had | the port loads replacement textures (`--dev-textures <folder>`); generate 2–4× versions, keep alpha | [?] check the folder format |
| 4 | Post-processing (sharpening, colour grading, SMAA) | ReShade on Direct3D 11. It needs no code; whether it gets the depth buffer is unknown | [?] |
| 5 | Real mouse/keyboard icons in prompts | swap the icon sheet `misctex/buttons/padbuttons` and the 28-entry icon table at guest `0x806FB330`, as firestar300/swbf3-wii does for the Classic Controller | design |
| 6 | New or better models | needs a writer for FRD model files; no public tool exists (research/prior_work.md) | blocked |

## 2. Multiple graphics accelerators
- [V] The port lists every adapter, picks the fastest one (`(gpu1)`, `(gpu3)` log lines) and has `gpu_card_first` for laptops that default to the integrated chip.
- Direct3D 11 cannot split one game's frames across two GPUs; neither SLI nor CrossFire exists for it any more. The renderer is in the closed EXE, so multi-adapter rendering would have to be done upstream. Because the game is CPU-bound (see above), it would not help anyway.
- What does work with a second GPU, with no changes to the game:
  - **Frame generation on the second card**: Lossless Scaling (paid, third-party), or AMD Fluid Motion Frames in the driver. These raise the frame rate you see, not the game's own rate.
  - **Encoding or streaming on the second card.**
  - We document these and don't build them.
- The real lever for frame rate is the CPU: the game thread. See ROADMAP priority 2 and the threading A/B in research/playtest_2026-12-06.md.

## 3. Steam Deck and other handhelds (ROG Ally, Legion Go, …)
What already fits [V]:
- The EXE loads **XInput** (`xinput1_4/1_3/9_1_0.dll`) and reads **DualSense / DualShock 4** via `hid.dll`. `controller = 1` turns on the console controls.
- Steam Input presents the Deck's controls as an XInput pad.
- The renderer is **Direct3D 11**, which Proton runs through DXVK; there is also `renderer = opengl`.
- `fullscreen = 1` is borderless, and `render_scale = 0` picks the scale from the screen size.
- The Windows handhelds (Ally, Legion Go) run the EXE natively.

To do:

| task | how | status |
|---|---|---|
| Run under DXVK on Windows first: closest to Proton without a Deck | put DXVK's `d3d11.dll` / `dxgi.dll` next to the EXE in a copy of the install, run `tools/autotest` and compare fps and screenshots | [?] next |
| 1280×800 (16:10) layout: menus, HUD, prompts | autotest at a 1280×800 window plus screenshots | [?] |
| Menus with the pad only | the menus already take arrow keys and pad input (`[menu] arrow keys in a menu` in the log); test the whole route to a match with a virtual XInput pad | [?] |
| Deck preset | `fullscreen = 1`, `fps_limit = 60` (or 40/45 for battery), `render_scale` 2, `map_ao = 0` if the GPU is short, `vsync = 1` | draft |
| Mods on Linux | our build scripts are PowerShell; give each a Python equivalent, or ship prebuilt Addon files built from the user's own disc | to do |
| CPU budget | the Deck has 4 Zen 2 cores. The game thread is the limit, so test the threading settings there; `BattlefrontIII_OlderCPU.exe` is for CPUs without newer instruction sets | [?] |
| Gyro aiming | Steam Input can map the Deck's gyro to the mouse; no game change needed | document |

## Next steps (in order)
1. Finish the converted-map AI survey (running).
2. Install the HD UI and screenshot-check it at 1600×900 and 1280×800.
3. Do the DXVK test on Windows (Steam Deck stand-in).
4. Apply the top data-side map-detail changes from research/map_detail.md, A/B them with autotest screenshots and fps.
5. Plan the mouse-icon sheet using swbf3-wii's icon-table notes.
