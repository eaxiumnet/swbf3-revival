# Xbox 360 fsys.pak format and texture extraction

Static analysis only; the game was not run. Tool: `tools/x360/fsys_unpack.py` (stdlib, run with `python -I`).

## Format (big-endian). Verified = decoded and round-checked on real data
- Parts: `fsys.pak` (index, 2.4 MB), `fsys.pak.str` (names), `fsys.pak.00..05` (data, ~5.9 GB). The patched and unpatched `fsys.pak` are byte-identical.
- `fsys.pak`: `'PBCK'`, u32 0x18 (header size), u32 count (49066), u32 off_b, u32 off_c, u32 0x00060003 (6 parts). **Verified**: 0x18 + 20*count == off_b.
- Entry (20 B, at 0x18): u32 hash (ascending, **unverified** meaning), u32 usize, u32 csize, u24 offset/256, u8 0, u24 unknown (Q), u8 part index 0-5. **Verified**: sum(csize) = 6.12 GB, close to the 6.18 GB of the parts. Offset*256 stays under the part size.
- `fsys.pak.str`: (count+1) u32 name offsets, then NUL-terminated names in entry order, e.g. `assets/bf/tex_xb_v7/textures/4a8ca80es.x2t`. **Verified**.
- Data: a file is a run of independent zlib streams (78 DA, 16 KiB of output each, last one shorter). Anything after them is stored raw (the x2t 24-byte footer). **Verified**: usize matched for all 31102 textures.
- Unparsed: regions at off_b (431 KB, bit-packed) and off_c (980 KB). They look like a directory or hash table; not needed for extraction. Q unknown. 4 entries have csize 0 and usize 8 (e.g. `havok.rax`); the tool skips them.

## Contents (49066 entries)
x2t 31106 (8.65 GB uncompressed), rax 9831, xma 7274, wav 502, tpf 324, ttr 9, others small. Only the pak holds `tex_xb_v7`.

## Extraction done
`python -I tools\x360\fsys_unpack.py "<...>\x360_70217_patched\Star Wars BattleFront III 70217 (Patched)\pak\xenon" --out <work>\SWBF3_work\x360_fsys` (4 min; `--list`, `--all`, `--filter` available).
Result: 31102 .x2t, 4 skipped (the zero-size entries). This equals the 31102 in `HD\xbox_textures_stamp.txt` **(count verified, so it is probably the same build the author used)**. Breakdown: textures 30531, misctex 565, atlas 4, shadowmaps 2. Size about 8.6 GB; the exact `du` was not collected. C: had 710 GB free.
Paths are preserved: `...\x360_fsys\assets\bf\tex_xb_v7\{textures,misctex,atlas,shadowmaps}`.

## Command for the importer (not run)
The EXE's error text: "No Xbox textures in %s (expected assets\bf\tex_xb_v7\misctex)", usage `--xbox-textures <Xbox 360 build folder>`. So:

`BattlefrontIII.exe --xbox-textures <work>\SWBF3_work\x360_fsys`

**Unverified**: that the importer accepts this layout end to end. It was inferred from the EXE strings only. If it wants more of a build (for example `assets\bf\tex_xb_v7` plus other dirs), it should say so in its log. It writes into the `HD` folder next to the EXE, so back that up first.
