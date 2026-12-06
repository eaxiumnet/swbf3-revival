# strings_*.bs format (SWBF3 Wii data, PC recomp)

Source: Wii loader `CStringFile::s_american_80240334` -> `sub_80323000` (parse/relocate), `sub_8032312C` (binary search), `thunk_dictHash_803BC7D4` (hash).

Layout, big-endian, files `strings_global.bs` and `strings_str_*.bs`:

| offset | size | content |
|---|---|---|
| 0 | 4 | N = string count |
| 4 | 4N | N hashes, ascending (binary-searched) |
| 4+4N | 16N | entry i belongs to hash i: `text_off, speaker_id_off, sound_off, flags` |
| 4+20N | rest | pool of NUL-terminated strings; entry offsets are relative to pool start |

- Loader relocates the three offsets by the pool base; lookup = hash(ID) -> bsearch -> entry. `flags` is u32 (often 0/1, in the global file some multiples of 0x10000); meaning unknown.
- Hash: `u=0; for c: u=(u+c)*0x401; u^=u>>6; end: u=(u*9 ^ (u*9)>>11)*0x8001` (u32, case-sensitive).
- `keystrings_global.bs` is NOT this format: u32 N, then NUL-separated ID names (`STR_...`) in the same order as the hash table of `strings_global.bs`. Verified: hash(name[i]) == hashes[i] for all 17267. Gives IDs for the global file.
- `[vehicleBail] Bail` = index 9570, `STR_SHIPPROMPT_BAILOUT`. `[fixedGunExit] Dismount` = 11791 `STR_REMOTEPROMPT_DISMOUNT`. `[vehicleExit] Dismount` = 13958. The EXE key-config has "Bail Out (Hold)" but no hold label for fixedGunExit, so only bail is patched. `STR_LOADINGSCREEN_DESC_BAILING` (11297) says "by pressing [vehicleBail]" (untouched).

## Verified
- Parse -> build is byte-identical for all 25 non-key `.bs` files in `english/` (`bs_strings.py selftest DIR`).
- Hash function and ID order (above). All entry offsets land in the pool and are NUL-terminated.
- Patched file differs from the original only in entry 9570's text offset (3 bytes) plus 27 appended bytes.

## Unverified
- Not tested in game. Editing appends the new text to the pool end and leaves the old text orphaned; loader reads sizes from the file so growth should be fine, but the allocation (`stringsHeapSize`) is untested.
- Other languages' folders were not checked; the speaker/sound fields are only named by content (speaker `STR_CHRNAME_*`, sound clip name).
- PC recomp may not use this exact loader path (assumed same as Wii).
