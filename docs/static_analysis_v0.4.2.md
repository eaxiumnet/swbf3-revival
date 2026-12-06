# BattlefrontIII.exe (v0.4.2) — static analysis

Target: BattlefrontIII.exe, 90,507,776 bytes, SHA-256 b24ea737a1c206d5325cc3f24d515517fe4d24bf918f3146c4e2c6453a02a4e8
Not executed. Findings come from objdump, strings and custom .pdata / RIP-relative / E8-call xref scripts (tools/).
A full Ghidra 12.1.3 auto-analysis finished afterwards (784 s) and is saved in ghidra_proj/SWBF3.gpr for further work;
it was not the source of the findings below.

## Identity
- PE32+ x64 GUI, MSVC 14 (LTO), built 2026-12-05 01:23:49, not signed (no security directory).
- PDB: D:\SWBF3\BF3 (EXE Builder)\build_lto\Release\BattlefrontIII.pdb
- Exports only AmdPowerXpressRequestHighPerformance / NvOptimusEnablement (dGPU hints).
- Sections: .text 34.5 MB, .rdata 53 MB (embedded shaders HLSL/GLSL, symbol names, tables, PNG), .data 288 KB.
- Imports: D3D11/DXGI + OpenGL renderers, WinMM waveOut audio, RawInput, WinHTTP, Winsock (getaddrinfo), IPHLPAPI,
  VirtualAlloc2/MapViewOfFile3 (placeholder mappings), fibers, VEH, CreateProcessW.

## What it is
A static recompilation of the Wii build's main.dol (PowerPC "Broadway") into x64 C/C++, plus a runtime that
emulates Wii OS/GX/DSP services. Game data and main.dol are read from the user's DATA folder at run time.
- Emitter is a Python tool ("emit.py", flags LEAN_PSQ0, LEAN_KEEP_CHECK in diagnostics).
- Guest→host function table at 0x1453595e0: 31,126 entries {u32 guest addr, u32 pad, u64 host fn},
  guest 0x80004000–0x8061A010, 27,662 distinct host functions.
- Indirect-call dispatcher 0x1408b96a0: 8,192-entry direct-mapped cache (0x145607a60), then lazily built
  flat table (2M × 8 bytes, index (addr>>2)&0x1FFFFF for addr < 0x80800000), then binary search;
  unknown target → "indirect call to %08X, which is not a known function". Trap handler 0x1408b9ac0.
- Guest memory 0x141f68210: VirtualAlloc2 placeholders + CreateFileMapping/MapViewOfFile3 views
  (sizes 0x1800000 = 24 MB = MEM1, and an unidentified 0x10000000 region); log: "cannot map MEM1's start above the 4 GB".
  Unmapped accesses get a scratch block (0x141f680c0). MMIO guard at 0x141f3c330.
- Guest threads as Win32 fibers (OSSwitchFiber, "CreateFiber failed" 0x141e22b50).
- Crash handler: VEH + SetUnhandledExceptionFilter at 0x141f43060, prints guest lr/ctr and guest call stack.
- ~13k embedded guest-function names ("Class::sub_8011BFFC", "calls_X_Y_addr") for crash/log symbolization.
- Dozens of tagged patch families in log strings ((xr*), (cpu*), (up*), (wr*) …), toggled from settings.ini;
  restored Xbox 360 assets/effects; "Dolphin-named" texture-pack loader.

## Network behaviour (security-relevant)
1. Auto-updater (fn 0x1420c7340, on by default)
   - UA "SWBF3PC-updater/1"; GET https://github.com/<repo>/releases/latest/download/version.txt,
     then .../releases/download/v<ver>/manifest.txt, files verified by size + SHA-256 from that manifest
     (download/verify 0x14209eca0, HTTP 0x1420d1c40).
   - Repo default "xbenjames/SWBF3-PC", overridable by env var SWBF3_UPDATE_REPO or settings.ini update_repo.
   - Trust = HTTPS to GitHub + manifest hashes from the same release. No code-signature or embedded public key
     found → whoever controls that GitHub repo/release (or a changed update_repo/env var) can push an EXE that
     runs on next start. WinHttpSetOption not imported, so no TLS-validation bypass.
   - Replaces files, keeps old ones in Updates\backup, relaunches itself via CreateProcessW with
     SWBF3_UPDATED_FROM env var (0x1420d0c90).
   - Off switches: update_check = 0 / SWBF3_UPDATE_CHECK, update_ask = 1.
2. Online matchmaking (not mentioned in README, which only describes LAN)
   - Defaults at 0x141fa0f70: https://xenia-netplay-2a0298c0e3f4.herokuapp.com (inferred from the hostname to be
     a third-party Xenia-netplay server) and STUN stun.l.google.com:19302; endpoints /sessions, /sessions/search, /players,
     /title/%08x/%08x/data; files online_id.txt, online_open.txt.
   - Log format "hosting online: %s:%u listed on %s as session %s" → hosting lists an address:port on that server
     (inferred; whether it is the public/STUN-mapped or LAN address was not verified).
   - Unknown: whether anything is contacted without choosing online in the menu. Bounded check: the defaults fn is
     called only from net-layer fns 0x141f950c0 / 0x141f92e90; the UDP peer layer 0x141f886c0 (shared with LAN,
     prints "ONLINE: using the matchmaking server") is called from 0x14143ecc0 and 0x1421dcc80. Not traced to UI.
3. LAN: UDP 30000 / 60004.

## Other
- `--make-release <package> <out> <version> <owner/repo> …` builder mode inside the shipping EXE.
- Hidden debug menu (hold F9), log.txt, F12 screenshots.

## Not done / open
- Pseudocode of specific functions from the saved Ghidra project, on request.
- Whether online/STUN contact can happen without user action.
- BattlefrontIII_OlderCPU.exe not analysed (README: same game without AVX2).

## Malicious-code review (both EXEs, static)
Verdict: nothing malicious found. Evidence:
- Hashes match the official GitHub v0.4.2 release asset digests:
  BattlefrontIII.exe b24ea737…a4e8, BattlefrontIII_OlderCPU.exe b288d5d7…0888. Both have identical import tables.
- No ADVAPI32 (no registry, services or persistence), no SHELL32, no WriteProcessMemory/CreateRemoteThread,
  no SetWindowsHookEx/GetAsyncKeyState, no clipboard APIs. Only one embedded PE header (the file itself);
  no high-entropy (packed/encrypted) blocks in .rdata.
- Every sensitive API call site checked:
  - CreateProcessW: only the updater relaunching itself (0x1420d0c90).
  - OpenProcess(SYNCHRONIZE, pid from SWBF3_UPDATED_FROM) + wait: waits for the old copy to exit (0x1420c70d0).
  - SuspendThread/GetThreadContext/ReadProcessMemory(GetCurrentProcess): built-in profiler/"frame_watch"
    sampling its own game thread, plus the crash handler.
  - LoadLibraryA/GetProcAddress: xinput1_4/1_3/9_1_0, setupapi/hid (controllers), d3dcompiler_47,
    opengl32/wgl, kernel32 CPU-set and thread-description functions, K32EnumProcessModules (own modules), CRT.
  - DeleteFileW/MoveFileExW: CRT wrappers; the updater only writes paths from its manifest.
- Manifest v0.4.2 (4,915 files): every destination is under Addon\ or HD\, or is one of the EXEs/README/CHANGELOG/
  settings.ini/VERSION/shadercache; no "..", absolute paths or other executables.
- "SWBF3_KEYLOG" env var = debug log of keys the game polls (0x140231970), written to its own log only.
- Network: GitHub (updater), the herokuapp matchmaking server and Google STUN (online play only), LAN UDP.
Residual risk: the updater runs whatever the GitHub repo owner publishes next (no code signing).
Set update_check = 0 to pin this reviewed version.
