# Credits and sources

## The game
- **Star Wars Battlefront III** was developed by **Free Radical Design** for **LucasArts** and cancelled in 2008. This repo works with the Wii build r2.91120a.
- Star Wars and Battlefront are trademarks of Lucasfilm Ltd. / Disney and their licensees.
- This project is unofficial and not affiliated with Lucasfilm, Disney, LucasArts, Electronic Arts or Free Radical Design (now Deep Silver Dambuster Studios).

## The PC recomp this repo builds on
- **KadeFett**: the static recompilation of the Wii build to x64 PC (`BattlefrontIII.exe`), its settings and patch families, and the converted SWBF1/SWBF2 maps. The recomp is closed and developed upstream; this repo only works around it.
- **xbenjames**: the public SWBF3-PC releases on GitHub (v0.4.1 and v0.4.2): https://github.com/xbenjames/SWBF3-PC
- **Clonetrooper163**: the `sound.res` voice lists shipped in v0.4.2 (credited in the upstream release notes).
- **Free Radical Archive** community: preservation of the SWBF3 builds, and where the 01/12/2026 build and the modding tools below were shared.

## Tools by others used here
- **rcases**: `FrdEmbeddedResCompiler` / `FrdEmbeddedResDecompiler` (`.res` ↔ `.war`). These are used to build `mods/bolt_range` and the round-trip checks. They are not redistributed.
- [Ghidra](https://ghidra-sre.org/) 12.1 (NSA): static analysis of the Wii `main.dol` and the recomp EXEs.
- [Frida](https://frida.re/) 17: live hooking (`mods/fixedgun_zoom`, crash monitor in `tools/autotest`).
- [innoextract](https://constexpr.org/innoextract/): unpacking installers without running them.
- Python, numpy, pefile; ffmpeg for captures; the universal-modder `um` CLI for window input and screenshots in `tools/autotest`.

## Prior public work
Research by others that we reuse or build on is listed, with authors, links and licences, in
[research/prior_work.md](research/prior_work.md). Highlights: firestar300's [swbf3-wii](https://github.com/firestar300/swbf3-wii)
(MIT; Wii patches, prompt-glyph table, memory map), Shiz0id's [Wittool](https://github.com/Shiz0id/Wittool) and
[vmstoolchain](https://github.com/Shiz0id/vmstoolchain), Aluigi's [swbf3.bms](http://aluigi.altervista.org/bms/swbf3.bms),
the OpenRadical / TS-ReSplit TimeSplitters tooling.

## Where the findings come from
Research notes cite addresses in these binaries:
- **Guest** addresses (0x80xxxxxx): the Wii r2.91120a `main.dol`. Names come from the guest symbol table embedded in the recomp EXE (29,630 entries; see `tools/re/extract_symbols.py`).
- **Host** RVAs: `BattlefrontIII.exe` v0.4.2 (sha256 b24ea737…) and the 01/12/2026 build (sha256 c9bab258…). Hashes are in `research/builds.md`.
- Ghidra function names such as `FUN_14xxxxxxx` refer to the auto-analysis of those EXEs.
- Xbox 360 comparisons use the 70217 build and a March 2008 alpha (`research/content_checklist_360_vs_wii.md`, `research/x360_fsys_pak.md`).
- In-game facts come from the recomp's own `log.txt` lines, quoted as evidence, and from runs of `tools/autotest`.

Structured tables (symbol maps, input bindings, prompt coverage, log catalogue) are published in [dumps/](dumps/README.md), each with its source and columns documented. Decompiler output, game files and binaries are **not** published. Every mod is rebuilt by script from your own copy of the game; `scripts/check_tree.ps1` enforces this on commit.

## This repo
Research, tools and mods by the swbf3-revival contributors, with Claude (Anthropic) as a coding assistant.
