# swbf3-mcp

An MCP server that gives an AI agent, or any MCP client, the repo's SWBF3 tools.

| tool | does |
|---|---|
| `lookup_symbol` | Finds functions by name, guest address (`0x80…`) or host address (`0x14…`). It returns the symbol, size, and host address and RVA for the 01/12 or v0.4.2 build. Reads `dumps/symbols`. |
| `input_bindings`, `prompt_tags` | Show the PC control rules, and which prompt tags show a key. Reads `dumps/input`. |
| `find_strings`, `set_string` | Search an English string table, or change one string. Edits are written to `<game>\Addon`, never to `DATA`. |
| `compile_res` | Compiles a `.res` file to `.war` with rcases' FrdEmbeddedResCompiler, which you supply yourself (`SWBF3_RESCOMP`). It refuses to build inside `DATA`. |
| `search_log` | Searches the game's `log.txt` with a regex. |
| `run_match` | Plays an Instant Action match unattended through `tools/autotest/bf3gym.py` and returns fps, bot moving/firing percentages, audio clipping and crashes. |
| `recomp_status` | Read-only status of the open recomp repo: last 5 commits, last 10 `docs/bringup_log.md` headings, branches. Reads `SWBF3_RECOMP`. |
| `recomp_function` | Symbol for a function name or guest address (as `lookup_symbol`), and whether the generated C++ in `<recomp>\build` defines it. Returns file and line only, never code. |
| `recomp_log` | Regex search of the newest `*.log` or stdout file under `SWBF3_RECOMP_RUN\run*\`. Returns the file used and matching lines. |

```
pip install mcp
python tools/mcp/swbf3_mcp.py --selftest
claude mcp add swbf3 -- python <repo>/tools/mcp/swbf3_mcp.py
```
Environment variables:
- `SWBF3_GAME`: the game folder. Defaults to `C:\Games\SWBF3_0112`.
- `SWBF3_RESCOMP`: the folder containing `FrdEmbeddedResCompiler.exe`.
- `SWBF3_RECOMP`: the recomp repo. Defaults to `C:\Users\Support\Downloads\swbf3-recomp`.
- `SWBF3_RECOMP_RUN`: the recomp run folder. Defaults to `C:\Users\Support\Downloads\SWBF3_work\recomp`.
