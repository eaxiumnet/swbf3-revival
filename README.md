# swbf3-revival

Companion tooling, research and mods for the **Star Wars Battlefront III PC recomp** (KadeFett's static
recompilation of the Wii r2.91120a build). The recomp itself is closed and actively developed upstream; this repo holds
only work done around it. No game files, binaries, archives or decompiled code live here (structured tables in `dumps/` are documented there) (see `.gitignore` and
`scripts/check_tree.ps1`): every mod is rebuilt by a script from your own copy of the game.

## Layout
| path | what |
|---|---|
| `docs/ROADMAP.md` | findings so far, open bugs, work queue |
| `docs/static_analysis_v0.4.2.md` | static/security review of the v0.4.2 EXE (recompiler layout, updater, network) |
| `dumps/` | documented tables: guest symbols, host↔guest maps for v0.4.2 and 01/12, PC bindings, prompt tags, log catalogue |
| `research/` | build/download hashes and verdicts, fix-pack vs Wii diffs |
| `tools/re/` | x64 helpers for the recomp EXE (RIP-relative/IAT xrefs, caller search, .pdata lookup) and `dol2elf.py` (Wii DOL → ELF for Ghidra) |
| `tools/ghidra/` | headless scripts: name host functions after Wii guest symbols, name the DOL, bulk-decompile (inputs `guest_symbols.tsv` / `host_guest_map.tsv`: extractor still to add, see ROADMAP) |
| `tools/triage/` | PE safety triage (`petriage`, `peimports`), build-to-build diffs (`pediff`, `treediff`) |
| `tools/mods/` | `keymerge.py` (3-way `.res` merge), `bs_strings.py` (string tables), `war_preload.py` |
| `tools/autotest/` | `bf3gym`: launches the game, drives the menus into a match, records fps / AI / audio / crashes |
| `tools/x360/`, `tools/textures/` | Xbox 360 `fsys.pak` unpacker, `.x2t` → Wii `.wit` converter (HD UI) |
| `mods/<name>/` | one folder per mod with its README: `patch_order_fix`, `prompt_fixes`, `bolt_range`, `fixedgun_zoom`, `fixpack_ai` |
| `scripts/` | repo guard (`check_tree.ps1`, wired as the pre-commit hook) |

## Credits
See [CREDITS.md](CREDITS.md): the original game, the recomp's authors, the tools used, and what each finding was taken from.

## Setup
```
git config core.hooksPath .githooks
```
Python 3.11+ (`pip install pefile` for `tools/triage`), Ghidra 12.1 for `tools/ghidra`.

## Rules
- Run nothing new before a static review (`tools/triage/petriage.py`) and a hash check.
- Never write into `DATA\` (it is your extracted Wii disc); mods go to `Addon\`.
- Report genuine engine bugs upstream (KadeFett's Discord, bug-reports channel) instead of patching around them.
