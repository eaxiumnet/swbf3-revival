# HD texture override: how it works, coverage, 360 source, pipeline

Static analysis only (HD folder files, run4 log, v0.4.2 decompile strings, extracted archive listings). The game was not run.
Marked **[unverified]** where inferred. Correction to the brief: the live HD folder is keyed by **16-hex renderer hash**, not by Wii path; `.x2t` is used only for 8 skies.

## 1. How the override works (C:\Games\SWBF3_0112\HD)

The EXE hooks the GX texture upload. Key = 64-bit "renderer's hash" of the Wii texture (log: `HD texture 09cde7c928bd71eb: 960x960 instead of 240x240`). It is computed by the EXE over the uploaded texture data **[hash algorithm not recovered; no path involved]**. Lookup order seen in the strings:

| Source | Name | Count | Format |
|---|---|---|---|
| `HD\<hash16>.hdt` | top level | 388 | HDT1 |
| `HD\<hash16>.rgba` | top level | 395 | raw RGBA |
| `HD\frd\<hash16>.hdt` | Free Radical dev sources (DevTextures.bat) | 331 | HDT1 |
| `HD\dolphin\<hash16>.rgba` | Dolphin-dump replacements | 187 | raw RGBA |
| `HD\dolphin\*.hdpack` | 10 packs, `HDPK` | 2093 textures | HDT1 blobs |
| `HD\normal\<id8>.nmp`, `HD\specular\<id8>.smp` | maps; `index.txt` = `<hash16> <id8>` (+`index_frd.txt`) | 1068 / 1038 | NMP1 / SMP1 |
| `HD\sky\<name>.x2t` | `misctex/cubemaps/<name>.wit` -> `HD/sky/<name>.x2t` (decomp string; falls back to the Wii sky if missing or not a readable cube map) | 8 | raw Xbox 360 |

Log: `1087 HD textures found`, `187 texture pack (Dolphin-named)`, packs total 2093.
Distinct hash keys covered across all sources: 3370 (top hdt+rgba, frd, dolphin, hdpack; overlaps: frd/top 23, dolphin/hdpack 1).
Built by `build.bat` / `XboxTextures.bat` (`--xbox-textures <360 build folder>`, expects `assets\bf\tex_xb_v7\misctex`). `HD\xbox_textures_stamp.txt` records the source: 31102 Xbox textures, 10321 Wii textures.
`tex_fullres_index.bin` (`TFX1`) maps the smaller mip-level hashes of Wii textures to their top-level hash, so HD applies when the game uploads a smaller level **[inferred]**. `full_res_textures=1` and `Addon\assets\bf\tex_wi_v2` (1178 .wit, none overlapping DATA) feed this.
Settings: `hd_textures`, `hd_texture_half`, `hd_cache_mb`, `hd_load_thread`, `hd_wait_ms`, `normal_maps`, `spec_maps`, `full_res_textures`.
Wrong-shape packs are rejected: `texture pack: %016llx is WxH, not the shape of this WxH texture`.

### Formats (verified from file sizes)

- **HDT1**: LE `'HDT1', u32 w, u32 h, u32 fmt, u32 0`, then the top mip only, no mip chain. 20-byte header. `fmt 2` = 0.5 B/px (DXT1, 2048x2048 = 2,097,152 B). `fmt 1` = 1 B/px (DXT5 or DXT3, **[unverified which]**). 719 files: 2048² ×182 (the most common), 1024² ×~48 ... 128².
- **.rgba**: LE `u32 w, u32 h` + w*h*4 bytes RGBA8. 8-byte header. Sizes 32² to 2048², plus 1280x720 and 1920x1080.
- **HDPK**: `'HDPK', u32 count`, then count × `{u64 hash, u64 offset, u64 size}`, then HDT1 blobs. 10 packs: a_characters 210, b_bes 168, b_cato 279, b_cor 88, b_dan 294, b_datho 213, b_deso 298, b_hoth 267, b_kas 139, b_yav 137. Blobs are 98% fmt 2 (2073 of 2093), mostly 1024² (886) and 128² (572).
- **NMP1 / SMP1**: 16-byte header `magic, u32 w, u32 h, u32 0`. NMP payload is 1 B/px (BC5/DXT5nm-class **[unverified]**), up to 2048². SMP payload is 0.5 B/px (DXT1/BC4-class **[unverified]**), 4² to 512². The 8-hex id is the 360 texture id (`...06/86` normals, `...0a/8a` specs).
- **.x2t** (360 native): payload plus a **24-byte big-endian footer** `{w, h, bpp-ish (32 or 24), 10, fmt, flags}`.
  - Sky cube: 6 faces back to back, 1024² per face. `hoth_ground_sky` footer `1024,1024,32,10,4,0x10701`, 6,291,480 B = 6×1 MiB + 24. `tat_ground_cubemap` fmt 5, 3,145,752 B, 0.5 B/px.
  - 2D example: `bf_loading.x2t` 1280x720, fmt 3, flags `0x700`. `title_screen_widescreen.x2t` 1920x1080, fmt 3.
  - Reader `FUN_141f5ba90`: validates footer w == h, w in 0x10..0x800, fmt in {1,2,4,5}, size >= 6 faces. fmt 1/4 = 16 B/block, fmt 2/5 = 8 B/block.
  - The payload is Xenos-tiled and 16-bit byte-swapped DXT. The first sky block bytes `85 80 00 00 .. 37 7c 00 0c` fit this. The untile and swap code was not written or round-tripped.

## 2. Coverage

Wii: `DATA\files\assets\bf\tex_wi_v2` has **10317 .wit** (the stamp says 10321). There are no other .wit under DATA. `Addon` adds 1178.
Folders: `textures/` 8802 (flat 8-hex names, no category in the name), `misctex/hud` 662, `misctex/gui` 266, `misctex/particles` 164, `misctex/interface` 80, `misctex/frontend` 70, `misctex/particle` 53, `misctex/cubemaps` 48, `misctex/sky` 12, plus ~100 small ones.
Wii id: 32-bit, low 2 bits = type flag. A Wii diffuse `xxxxxx03/83/0b/8b` ↔ the 360 diffuse `xxxxxx02/82/0a/8a`. `.wit` header ≈ 54 B + GC CMPR with a mip chain (size ≈ 4/3 × w*h/2 + 54 for 512² and 1024²).

HD today, ~**3370 distinct hash keys ≈ 33%** of 10317. **Caveat:** keys are hashes, not .wit names. Some wits have several keys (mip levels) and the hash→wit map is not available, so the % is approximate. By source:

| Category | HD today | Evidence |
|---|---|---|
| Sky / cubemaps | 8 x2t (cor, dantooine, dath, end, hoth, mus, tat, yavin) of ~48 cubemap + 12 sky wits | HD\sky |
| Characters | 210 (a_characters pack) + part of the 1639 Xbox diffuse textures that have normals | hdpack |
| World, 9 maps | 1883 in packs (bes, cato, cor, dan, datho, deso, hoth, kas, yav) + part of the top-level hdt | hdpack |
| Vehicles | at least 15 matched (e.g. starfighters 1024→2048/4096; 3 "retoned on the Wii" ones are deliberately not used) | xbox_world_textures.txt |
| FRD dev sources | 316 (Capitalships 84, Bespin 73, imp_stardestroyer_int 65, Cato 32, Coruscant 26, imp_tributary 12, capitalship_components 4) | frd_textures.txt |
| HUD / menus | **unknown**. Probably much of the 395 top-level .rgba (incl. 1280x720 and 1920x1080 images) and the 187 dolphin .rgba | **[unverified]** |
| Normal / spec maps | normals for 4442 Wii names (1055 maps), specs for 4622 names (1038 maps) | log |

A per-category count by .wit name needs the hash→wit table. The EXE has it internally. `frd_textures.txt` gives it only for 316.

## 3. Source of higher-res textures

Dirs under `SWBF3_extracted`: `x360_70217`, `x360_70217_patched`, `fixes_overhaul` (alpha 17 Mar 2008, with `bf_gold.xenonNew.xex`), `fixes_data`, `wii_r2.91120a`, `discord`, `x360_save`.

**Not usable for textures as extracted.**
- `tex_xb_v7` exists only in `x360_70217_patched`, with 2 files: `hud/bf_loading.x2t` 1280x720 and `frontend/title_screen_widescreen.x2t` 1920x1080.
- 70217's textures are inside `pak\xenon\fsys.pak.*` (5 × ~1 GiB parts + 824 MB `.str`), which is **not unpacked**. The rar listing has no `tex_xb` entries.
- The 31102 Xbox textures that `--xbox-textures` read live in some other folder, not found on this machine. Search was incomplete.
- Other recomp `r91120a_PC_Recomp_update` uses a different convention: `hd\<hash16>.dds`, 7 files.

**Name correspondence is not 1:1 by name.** From `HD\xbox_world_textures.txt`, produced by the EXE's own image-similarity match:
- 1409 diffuse pairs have a printed resolution (282 with dimensions on the line, 1127 "same id" or "nearest thumbnail" lines).
- Same id apart from the low bits: ~58% (118 of 282 + 704 of 1127). The rest were matched by thumbnail (differences 0.0 to 12).
- Named particle textures match by name.
- Scale is always a power of two. Of 282 with sizes: ×2 228, ×4 27, ×8 16, ×16 7, ×32 3, ×64 1.

Sample of 10 pairs (Wii → Xbox, from the log, not re-measured):
`395a4303` 1024² → `395a4302` 2048² · `203e0c03` 1024² → `203e0c02` 2048² · `64bb9003` 1024² → `64bb9002` 2048² · `0eb6680b` 256x128 → `0eb66802` 512x256 · `00cb29fe` 512² → `75b2cb02` 1024² · `42853083` 256² → `1ee38202` 512² · `39172783` 1024² → `39172782` 2048² · `se_test_01` 64² → 256² · `mun_fire` 32² → 256² · `jetpack_mid_grey_volume` 64² → 512².
Typical: Wii 1024² → 360 2048², Wii 512² → 1024², tiny particles ×4 to ×16.

## 4. Pipeline proposal

**A. Textures with a 360 match (~1400 + normals/specs).** The EXE already does the whole conversion (`XboxTextures.bat`), so do not rewrite it. All that is needed is the 360 texture tree:
1. Unpack `fsys.pak.*` from 70217 (patched) to `assets\bf\tex_xb_v7\misctex\...` (a pak tool is needed; none found, **[open]**).
2. Run `BattlefrontIII.exe --xbox-textures <folder>`. It matches by id, then thumbnail, and writes `HD\<hash16>.hdt`, `normal\*.nmp` and `specular\*.smp`.
3. If a manual conversion is wanted: x2t → drop the 24-byte footer, undo the 16-bit swap, Xenos-untile (macro tiles) → linear DXT1/DXT5 → write `HDT1` with fmt 2 for DXT1 and fmt 1 for DXT5, top mip only. Pack many into an `HDPK` to save file count. The key is the Wii renderer hash; get it from the EXE (index.txt / `[gx] HD texture` log lines).
4. Skip "retoned on the Wii" vehicle textures (the EXE flags them as NOT used).

**B. Wii-only textures (~8900 of 10317 have no 360 match; mostly Wii-specific UI, particles and a few retoned ones) → AI upscale.**
1. Decode .wit (GC CMPR, 8x8-tiled DXT1 with mips) top level to PNG.
2. Upscale ×2 to ×4 with an AI upscaler (Real-ESRGAN-class or a diffusion upscaler). Limit to hero textures: characters, vehicles, props, HUD. Keep alpha separate and do not upscale 1-bit masks or palette tricks.
3. Write `<hash16>.rgba` (simplest, 8-byte header; large) or DXT-compress to `.hdt` (4× smaller). Prefer `.hdt` plus `HDPK` for files over 1024².
4. Do not write into DATA. Output goes to `HD\` only.

**Caveats.**
- Normal and spec maps are keyed `hash16 → id8` through `index.txt`, one map per diffuse. Do not upscale a normal map as a colour image (it breaks the vectors). Regenerate normals from the upscaled height or keep the 360 map.
- Detail and tiling maps (fmt 1 with tiny sizes) must keep their repeat size, so do not change the aspect ratio. The engine checks shape.
- Cubemaps/skies are 6-face `.x2t`. An AI upscale there needs 6-face seam handling. Wii skies are already HD-replaced for 8 maps.
- HUD atlases: upscale at integer ratios or UVs shift. 1280x720 and 1920x1080 `.rgba` already exist.
- Memory: `hd_cache_mb` 2048 and `hd_texture_half` bound the cost. 2048² DXT1 ≈ 2 MB, but `.rgba` ≈ 16 MB decoded.

## Not verified
- The hash function and the wit→hash table (needed for B and for exact coverage).
- fmt 1 = DXT5 or DXT3, and the NMP/SMP block codecs.
- The Xenos untile code (not written or round-tripped); no converter was prototyped.
- Where the 31102 360 textures live; the 360 build used for the list is not among the extracted dirs.
- HUD/menu coverage numbers.
