# fixpack_ai

The FreeRadicalArchive Xbox 360 fix pack's AI/gameplay constants, merged key-by-key onto the Wii r2.91120a constants
(the port reads loose `data\...\*.res` constants straight from `Addon\`).

- Build: `./build.ps1` (inputs: your Wii DATA\files, the unpatched 360 70217 build, the fix pack's `data`). Output: `out\Addon`.
- Install: copy `out\Addon\*` over `<game>\Addon\`. Uninstall: delete the files in `installed_files.txt`.
- Merge rule (`tools/mods/keymerge.py`): keep the Wii file; for each key the fix pack changed or added relative to
  unpatched 70217, use the fix pack's line. A plain copy is wrong: the 360 and Wii files diverge in 86 of 159 shared files.

Status: tuned and checked against v0.4.2 (game loads it, no constant errors). The 01/12/2026 build reworked AI in code, so
retest before stacking this on top of it.
