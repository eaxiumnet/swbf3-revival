# HD menus/HUD: 360 .x2t -> Wii .wit (Addon override)

Static work only; the game was not run and nothing was written to `DATA` or `HD`. Tool: `tools/textures/x2t_to_wit.py`
(numpy; `python -I x2t_to_wit.py selftest|convert --wii <misctex> --x360 <misctex> ...`).
Output tree: `SWBF3_work\hd_ui\Addon\assets\bf\tex_wi_v2\misctex\...` (274 files, 22.8 MB). Log: `SWBF3_work\hd_ui_convert.log`.
Previews: `SWBF3_work\hd_ui_preview\*.png` (left = Wii, middle = 360, both on grey; `out_*.png` = decoded converted .wit).

## Formats (worked out from the files)
.wit = 32-byte BE header `w, h, srcbpp, mips, flags, 1, 0, 0` + all mip levels, each padded to GX tiles (min level 4 px; levels `max(1,w>>i)`).

| (srcbpp, flags) | GX class | note |
|---|---|---|
| 32, 0x201 | CMPR colour plane + CMPR alpha plane | the game makes a 2nd texobj at `+bufsize` (internal fmt 9, `texHWCreate` 803ebe94). Alpha plane = gray CMPR, read as R |
| 24, 0x201 | CMPR | 8x8 tiles of 2x2 blocks |
| 32 / 24 / 16 / 8, 0x200 | RGBA8 / RGB565 / IA8 / I8 | 4x4 tiles (I8 8x4) |
| flags 0x10000 | cubemap | not touched |

.x2t = Xenos-tiled data + 24-byte BE footer `w, h, bpp, mips<<16|0xa, fmt, flags`; fmt 5 DXT1, 4 DXT5 (16-bit byte-swapped blocks), 3 A8R8G8B8 (32-bit BE words).
Tiling is the Xenos `XGAddress2DTiledOffset` (pitch aligned to 32 blocks; the bank/pipe bit is `((y&8)>>2 + x>>3) & 3`, a 1-bit version scrambled wide textures, found through the correlation test).
Mips of the 360 file are not used: lower levels are box-downscaled and re-encoded, and only where the Wii original has mips (mips=0 stays 0; else down to 4 px).

Conversion keeps the Wii class and header fields (flags/bpp/f5 copied). CMPR: 360 DXT1/DXT5 colour blocks are transcoded losslessly (BE colours, MSB-first indices, DXT5 blocks forced to c0>c1 with index remap so GX's "c0<=c1 = 3 colour" rule does not change them), then 8x8 tile order. Alpha plane (CMPR2) re-encoded from the decoded alpha (5-bit gray endpoints like the shipped planes). RGBA8 / RGB565 / IA8 are re-encoded from decoded pixels (RGB565 and IA8 are lossy by nature).

## Verified (selftest PASS)
- Writer: 1414/1414 shipped .wit (every supported class, all mips, padding bytes included) re-serialise byte-exact through the tile (un)packer; 472/472 sampled decode->encode pixel round trips (lossless classes; GX<->DXT block transform is an involution).
- x2t untile/decoder: 360 box-downscaled to Wii size vs the decoded Wii image, composited luma correlation: median 0.94 over 478 pairs; 366 pairs >= 0.6 with median 0.967 (the rest are different art, see below). Alpha plane median 0.98. Converted .wit decoded back vs 360 source: mean abs error 0 (RGBA8), ~1 to 2 (RGB565), 0.8 (CMPR2 alpha plane quantisation).
- All 274 outputs parse with the sizes the loader formula implies and keep Wii class/flags.

## Not verified
- In game: whether the PC recomp accepts a different size under Addon for these, and how it renders. Not run.
- Whether the Addon override really also applies to `misctex` .wit that exist in DATA (per hd_textures.md Addon has 1178 .wit, none overlapping DATA, so overlap behaviour is **unproven**; if Addon only adds, nothing changes).
- That the CMPR gray alpha plane is read via R by the game/recomp (the decoded shipped planes are gray, so any channel works for gray; my encoder writes true gray).
- Orientation: the Wii art for a few (e.g. mwindu_icon) is vertically flipped relative to 360; these fail the gate and are skipped. Within the converted set the correlation is high so no flips are expected, but only the previews were eyeballed.

## Skipped (log lists each)
- 152 not UI (fx, particles, cubemaps, sky, terrain, editors, root fx); 11 `[bars]` textures (draw_bar_thin, frnt_cntr_bdr_*, bullet_icon, health/poi/speed bars): the recomp re-lays their planes (run6 log ~251) and the shipped file sizes differ from the tile formula.
- 94 "different art": luma or alpha correlation < 0.6 against the Wii image (other art, rotation or layout; e.g. hud/bf_loading, many vehicle/weapon icons, spawnmenu map overlays). Drawing them with the Wii UVs would show different content.
- 24 non-uniform scale (e.g. gui/bf3/button_left 18x17 -> 36x35, weapon icons 256x128 -> 128x64, gui/interface/controller 256x512 -> 512x512): layout differs.
- 10 no gain (360 same size or smaller).
- 68 Wii files not parsed (cubemaps, the [bars] ones, 8 particle wits with unpadded smallest mip): none are in the converted set.
- Wii-only UI dirs with no 360 twin (atlas, hud_assets, interface, menu, ...) are untouched, so they stay 480p.

## Risks
- Code that reads texture size for layout (`texGetSize`, `gfxCapWidthForTexture`, `CGuiMenuImageBox::setNewTexture`, `guiGetScreenRect`) now sees 2x to 8x larger sizes. Quads placed from UV rects are fine; anything sized in texels (image boxes with no explicit size, scroller/bar fills, text-box borders) may draw too big. Test the main menu, spawn menu, scoreboard and HUD.
- Atlases/strips: scale is a uniform integer so UVs map the same, but sampling is bilinear without the old texel grid; 1-px borders get softer or bleed. Mips are only generated where the Wii had them.
- Memory: 22.8 MB total (the 1920x1080 title as RGB565 is 4 MB), no concern.
- The hash-keyed `HD\<hash>.hdt` route is the alternative that keeps the game-visible size (this tool does not do that).

## Install / uninstall
Install: copy the contents of `SWBF3_work\hd_ui\Addon` into `C:\Games\SWBF3_0112\Addon` (merge; paths are `assets\bf\tex_wi_v2\misctex\...`). None of the files overlap the 29 minimap wits already in Addon.
Uninstall: delete those files again, or restore a backup of the Addon folder (the output tree lists exactly what was added; `find SWBF3_work\hd_ui -type f`).

## Install result (2026-12-06)
Installed 269 of the 274 into the 01/12 Addon; the list is in SWBF3_analysis/hd_ui_installed_files.txt.

The 5 outputs over 1 MB are not installed: `frontend/bf_logo_alpha` (1280x720 RGBA8, 3.6 MB), `frontend/title_screen_widescreen`, `gui/spawnmenu/maps/map_coruscant_bg`, `hud/cruiser_interior_map` and `hud/sniper_reticule`. With them installed, the title screen drew no logo. Probably a texture-size or memory limit in the game; the next step is a 2x-capped conversion.

Screenshots of the title, menus and the Hoth HUD are fine with the other 269.
