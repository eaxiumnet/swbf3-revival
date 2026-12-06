# swbf3-revival: public prior work survey (2026-12-06)

Method: `gh search repos/code`, `gh api` (README, trees, raw files) and web fetches. Read-only; nothing downloaded or run.
Maturity column = what the README/code actually shows, not a guess. "none" under License means GitHub reports no license (all rights reserved by default, so ask before copying code; ideas and documented offsets are fine).

Excluded (leaked material, no URL given): one public repo hosting leaked FRD asset/data trees from the r7/r9 builds. Also seen and skipped as irrelevant: Unity/Godot fan remakes from scratch.
Not used: tcrf.net (no article content was retrievable).

## Coverage gaps (important)
No public documentation or tools were found for: `.war` internals (only a texture-ID xref reader), `.res` / FrdEmbeddedResCompiler format (only used as a black box by an installer), `.x2t` beyond a Noesis plugin, `.wft`, `.bs`, `.dsp` stream layout, nav meshes, `fsys.pak`, Haze formats, SWBF1/2 -> SWBF3 map converters. Most of this probably lives in the Free Radical Archive Discord (login-gated, not visited).

## 1. Free Radical engine formats

| Name | URL | Author | License | Covers | How it helps | Maturity |
|---|---|---|---|---|---|---|
| Wittool | https://github.com/Shiz0id/Wittool | Shiz0id | none | `.wit` (Wii) decode/encode/replace/cube/check/find, CMPR/RGBA8/RGB565/I8/IA8, mips, cube maps; `xref` reads texture IDs out of `ob.war` | Ready-made `.wit` <-> PNG for HD UI textures; ID-from-ob.war xref logic is a partial ob.war spec. Pure Python 3, no deps | README thorough, single `wittool.py`; "loose files work, .pak are empty" matches Wii build. Solid for textures |
| vmstoolchain (BF3 Wii script kit) | https://github.com/Shiz0id/vmstoolchain | Shiz0id | none | `.vms` source -> `.omv` bytecode compiler (vmsc, VmsStudio), 655 registered game functions with descriptions from `context.omv`, LANGUAGE.md, disassembler, equivalence tests | Script layer for AI/cutscene behaviour without touching code; function table is a free symbol list | Real C++ source (include/, src/, tests/) with round-trip tests. Targets Wii build R9; check it matches r2.91120a |
| `swbf3.bms` PAK extractor | http://aluigi.altervista.org/bms/swbf3.bms | Aluigi | not stated on page | `PBCK` pak: header, 0x4000-byte chunks with 15-bit packed sizes, `.str` name file, numbered `.00/.01` parts, per-file CRC/size/zsize/offset | Concrete spec for the `*.pak` + `*.pak.00` layout (e.g. `textures_wii.pak.00`). Port to Python | v0.2.3 script, opened and read; compression algo unnamed (`clog`), platform unstated |
| fmt_SWBF3_x2t.py (Noesis) | https://www.zenhax.com/viewtopic.php@t=7476.html | Acewell; Blender script by Szkaradek123 | not stated | `.x2t` textures and `.rax` models (Xbox 360 side) via Noesis | Only public `.x2t`/`.rax` reader; format/size set by hand, so incomplete | Forum thread read; plugin itself not inspected (full release linked there on forum.xentax.com, not opened); old and partial |
| OpenRadical docs (TS2 PS2 demo) | https://github.com/RyanJGray/OpenRadical | RyanJGray | none | P4CK/P8CK pak spec, known file types (`.raw` generic binary, MSC/MSH/MSB streams), FRD Stream Driver notes from a debug-symbol build | FRD conventions that probably carried to SWBF3 (pak magics, generic raw files, ADPCM streams). Prior for `.dsp`/audio | Docs read. TS2 2001-era, SWBF3 differs; docs only |
| TS-ReSplit | https://github.com/GoomiiV2/TS-ReSplit | GoomiiV2 | MIT | TS1/2/3 + Second Sight PAK, PS2 textures, TS2 models, level data (70%), PAD AI pathing, VAG/MIB audio, C# + Unity | Only public work on an FRD nav/path format ("PAD AI pathing"), relevant to AI navigation; MIT so reusable | README checklist; last push 2021; TS2 PS2, not SWBF3 |
| tspak | https://github.com/OpenRadical/tspak | OpenRadical | GPL-3.0 | P4CK/P5CK/P8CK extractor in C | Reference for older pak variants | Small C tool; TS only |
| OpenRadical/noesis | https://github.com/OpenRadical/noesis | OpenRadical | none | Noesis plugins for TimeSplitters | Example FRD plugins | Only file list seen (plugins/python); TS only |

Haze: nothing public found.

## 2. SWBF3 specifically

| Name | URL | Author | License | Covers | How it helps | Maturity |
|---|---|---|---|---|---|---|
| firestar300/swbf3-wii | https://github.com/firestar300/swbf3-wii | firestar300 | MIT | Retail-Wii patches for r2.91120a: investigation log, memory map, DOL layout, heap allocator addrs (`0x803A27FC`, `0x803A3700`), KPAD/Classic Controller remap, button-glyph table and `padbuttons_classic.wit`, minimap fixes, HD texture baker into `textures_wii.pak.00`, Xbox 360-style loading screen, DOL parser / PPC asm / gdb helpers | Best public doc of the exact build. Glyph table at `0x806FB330` (28 entries, 64x60 cells in a 384x240 sheet) maps to "prompt key glyphs"; `hd_textures.py` maps to HD UI textures; open-issues lists missing `dgeom.war` | Most documented project found; tools and docs read. Hardware-test claims are the author's |
| luca-bv decompilation + recomp | https://github.com/luca-bv/star-wars-battlefront-3-wii-decompilation | luca-bv | none | README only: recomp via wiikit (Vulkan/GL, macOS), 486 of ~29,600 functions matching-decompiled, 217 typed jump tables, UDP netcode transport; leftover PC control scheme (71 bindings) in the Wii exe | Confirms a PC control scheme exists in the exe (mouse/zoom bindings). Peer project | Source "not published yet". Nothing reusable until it is |
| SWBF3-Wii-Mod-Installer | https://github.com/MichaelZaugg/SWBF3-Wii-Mod-Installer | MichaelZaugg | GPL-3.0 | Installer; `manifest.json` lists community mods incl. `EmbeddedResCompiler`, `DynamicInputTextures`, `HD_interface`, `4kTexturePacks`, `Unlocked_PC/Xbox_360_Features`, `Music_and_Clone_VO`, `Restored_r7_Vehicles`, `GameRepairFiles` | Index of what the community already built; `Modinstaller.cs` shows how EmbeddedResCompiler is invoked | README, manifest, FAQ read; mod payloads mostly not in repo and not inspected |
| usbloadergx-swbf3-protos | https://github.com/Bird0nWheels/usbloadergx-swbf3-protos | Bird0nWheels | none | USB Loader GX fork + pipeline scripts to boot the prototypes on retail Wii/vWii | Hardware side only; low value for PC recomp | README read |
| BattlefrontIII (Xbox 360 70217) | https://github.com/GandaulkMcNugget/BattlefrontIII | GandaulkMcNugget | none | README only: "bring 70217 to life, RGH/JTAG, Xenia" | Only public trace of 70217 work; no content | Verified empty (size 0) |
| data_BSM (SWBF3 -> SWBF2 port) | (URL omitted: likely leaked-derived assets) | GT-Anakin et al. | custom: single assets reusable with credit | SWBF2 ZeroEditor tree porting SWBF3 sides + Coruscant map | Opposite direction to ours, hand-built, no converter. Likely leaked-derived assets: do not copy | README read; 2016, dormant |

Already known, not re-reported: xbenjames/SWBF3-PC. SWBF1/2 -> SWBF3 map converter: none found.

## 3. Gekko/PowerPC recomp with public conventions

| Name | URL | Author | License | Covers | How it helps | Maturity |
|---|---|---|---|---|---|---|
| wiikit | https://github.com/vs-sr-dev/wiikit | vs-sr-dev | MIT | Python recompiler (`recomp/`) + C++ runtime (`runtime/`: ppc.h, os, ios, gx, wpad, ax, video), RVZ/disc/DOL/RSO/TPL/U8 readers; many per-game ports | `PPCContext`: r[32], f[32] + ps1[32], cr one byte per bit, lr/ctr, xer parts, fpscr, msr, gqr[8], sr[16], spr[1024], reserve; functions `void f_XXXXXXXX(PPCContext&)`; big-endian flat 4 GiB `g_mem`. Compare with the xbenjames recomp's context. `hooks.txt` lists OS functions to replace | Large, active; luca-bv builds on it. Best convention match candidate; ppc.h and hooks.txt read |
| pc-* ports (e.g. pc-thelaststory) | https://github.com/vs-sr-dev/pc-thelaststory | vs-sr-dev | MIT | Finished-style wiikit ports: KPAD forms, relative mouse, gamepad as Classic Controller, shader cache | Reference for mouse/gamepad mapping | Only repo description and wiikit README read |
| GXRuntime | https://github.com/aharonahdoot/GXRuntime | aharonahdoot | GPL-3.0 | GameCube runtime: PPC state, devices, GX renderer, verified vs Dolphin interpreter in lockstep | Alternative semantics reference; copyleft | README read; ~11 FPS in-match per README, WIP |
| GekkoAOT | https://github.com/ant0-blase/GekkoAOT | ant0-blase | "Other" | PPC -> LLVM AOT, NativeOS/VFS | Design comparison only | Pre-alpha per README; GameCube |
| XenonRecomp | https://github.com/hedge-dev/XenonRecomp | hedge-dev | MIT | Xbox 360 PPC recompiler | Only relevant for the Xbox 360 70217 build | Mature; listing only, not Gekko |
| LibSWBF2 (fork) | https://github.com/Shadowfita/LibSWBF2 | Shadowfita (fork of Ben1138) | GPL-3.0 | C++ lib for SWBF2 (2005) mod-tool files | Only for a future SWBF1/2 -> SWBF3 importer | Page read; "still developing", last push 2019 |

## 4. Current work items

| Item | Best prior work | Verdict |
|---|---|---|
| AI navigation on converted maps | TS-ReSplit "PAD AI pathing" (TS2 only); vmstoolchain function list. Code search for "nav" in firestar300: nothing | No SWBF3 nav-mesh doc exists; reverse ourselves |
| Cutscene audio | OpenRadical stream-driver docs (FRD ADPCM streams) | No SWBF3 `.dsp` doc found |
| HD UI textures | firestar300 `hd_textures.py`; Wittool; installer's `4kTexturePacks` / `HD_interface` | Reusable now |
| Mouse-wheel / turret zoom | luca-bv: PC control scheme in exe; firestar300 KPAD hook method | Idea only, no zoom code |
| Prompt key glyphs | firestar300 `tools/glyphs.py`, `docs/ref/pc_layout_*.png` | Approach directly reusable |

## Reuse plan (top 5)

1. firestar300/swbf3-wii (MIT): vendor `hd_textures.py` + map JSON, the glyph-table docs and `pc_layout_*.png` for key glyphs; memory-map and heap docs for debugging. Safest license.
2. Shiz0id/Wittool: drive HD UI and prompt texture work through `replace`; port its CMPR/RGBA8 codec into our tools (ask author, no license stated).
3. wiikit `ppc.h` + `hooks.txt` (MIT): diff PPCContext and hook list against the xbenjames recomp to confirm conventions; borrow mouse/KPAD/EFB handling ideas.
4. Shiz0id/vmstoolchain: 655-function game API table and `.omv` compiler for scripted AI/cutscene behaviour; also a symbol source. Verify r2.91120a compatibility first.
5. Aluigi `swbf3.bms` PBCK spec + TS-ReSplit pad-path parser (MIT): base for a Python pak reader and the only lead toward nav/path data; OpenRadical docs as FRD-convention background for audio.

Watch: luca-bv repo (symbols, jump tables, decomp) once its source is published.

## Other recomps (added 2026-12-06)
| name | URL | author | license | covers | how it helps us |
|---|---|---|---|---|---|
| swbes-recomp (SW Battlefront: Elite Squadron, PSP) | https://github.com/Revgith/swbes-recomp | Revgith; framework psprecomp by sp00nznet | game layer: no licence stated; psprecomp: MIT | Full open PC recomp: mouse/keyboard driving game actions, rebindable keys, dynamic keyboard/pad glyphs (incl. a mouse-scroll icon), `mods/` folders with disc-file and hash-named texture replacement plus a texture dump mode | Models for us: a per-mod folder + `mod.ini` loader, texture dump/replace by hash (vs our path-based Addon), real mouse glyphs instead of our text prompts, and psprecomp's ORACLE.md approach (diff the recomp against an interpreter/emulator trace, never link GPL code). Different console and engine: ideas only, no code reuse. |

## Added 2026-12-06 (from the project owner)
| name | URL | author | license | covers | how it helps us |
|---|---|---|---|---|---|
| SWBF3-PC `packs` release | https://github.com/xbenjames/SWBF3-PC/releases/tag/packs | xbenjames | upstream's own distribution | 108 Addon-*/HD-* zips (per-asset sha256) that the v0.4.x updater installs | Official source for the port's Addon/HD content; link users here instead of rehosting |
| FidelityFX SDK | https://github.com/GPUOpen-LibrariesAndSDKs/FidelityFX-SDK | AMD | MIT (FSR 4 signed DLLs: check terms per version) | FSR 1/2/3/4, CAS, frame generation | Upscalers for our own renderer (swbf3-recomp) |
| XeSS SDK | https://github.com/intel/xess | Intel | Intel licence (binaries) | XeSS upscaling, XeSS-FG, XeLL | Later upscaler option; read the licence before shipping |
| awesome-reverse-engineering | https://github.com/morluto/awesome-reverse-engineering | morluto | CC0-1.0 | curated RE tools list | Tool lookup before building our own |
| decompdecomp | https://github.com/n-delic/decompdecomp | n-delic | AGPL-3.0 (the app; our output stays ours) | agents write C/C++ that the original compiler rebuilds byte-identically, function by function | Route to a *matching* source decomp of main.dol (needs the Wii CodeWarrior compiler setup); complements the recomp, which doesn't need matching |
| xboxrecomp | https://github.com/sp00nznet/xboxrecomp | sp00nznet | MIT | original Xbox (x86) static recomp: pipeline parser → disasm → func_id → abi_analysis → recomp, kernel HLE, D3D8/NV2A translation | Not our CPU (SWBF3's Xbox build is 360/PPC), but the same author's psprecomp and this pipeline are a model for structure, docs and the oracle approach |
