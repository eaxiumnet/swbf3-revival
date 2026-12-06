# Builds and tools reviewed (static only)

| item | source | sha256 | verdict |
|---|---|---|---|
| BattlefrontIII.exe v0.4.2 | GitHub xbenjames/SWBF3-PC release | b24ea737…a4e8 | matches release manifest; updater (GitHub version.txt/manifest, SHA-256 per file, relaunch via CreateProcessW) — disable with `[update] update_check = 0` |
| BattlefrontIII_OlderCPU.exe v0.4.2 | same | b288d5d7…0888 | same |
| SWBF3_PC_01122603.zip (KadeFett, 01/12/2026) | Free Radical Archive Discord (OneDrive link) | 142c6bcc1d0686c31e2e4c81f0ccc6c6339a7fc476a07f7f27401848acbd394c | EXE c9bab258…, OlderCPU a48284e9…. Imports are a strict subset of v0.4.2: updater, CreateProcessW/OpenProcess and the GDI update window removed, no GitHub URL. No new URLs. Addon/HD identical to v0.4.2. No upstream hash to compare (OneDrive). |
| swbf3.exe hotfix (Surestsafe, 27/11/2026) | Free Radical Archive Discord | b206bda67c0b884bc187bd11c19980e9f5325f5d1a2b8efd4d431b43b5e98e38 | a separate recomp of r2.91120a by another developer; not used here |
| r91120a_PC_Recomp_update_2026-11-27.rar (Surestsafe) | Free Radical Archive Discord | d22c35ef06a1f4a33c8e3af6ec9698f80cab0263bc7e304f49247a4f28c3551d | a separate recomp of r2.91120a by another developer; not used here |
| EmbeddedResCompiler_with_templates.zip (rcases, Jan 2025) | Free Radical Archive Discord | a588fd669f98fda9fad2bb985ab5170ec192ae5f5c9d6baf6344124bb0903f57 | FrdEmbeddedResCompiler aeac6c24…, Decompiler 88e9b852…: 32-bit, Winsock init only (no connect/send), dynamic load of userenv only; no process/registry/HTTP. `.res`↔`.war` both ways + r9 `.res` tree |
| SWBF2-v1.3patch_r129.exe | ModDB | 3a8f43a875bc6d5a8b9760fdb936c696a4d625c2f1ac2a62211082f79cb0e1a2 | Inno Setup, extracted with innoextract (not run). Zero-engine UI/Lua `.lvl` only — nothing loadable by the FRD engine |
