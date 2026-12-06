# Upstream history (github.com/xbenjames/SWBF3-PC), checked 2026-12-06

- Commits: 1 (`c129a44` 2026-12-04 "Initial commit", README only). No source is published.
- Releases:
  | tag | date (UTC) | notes |
  |---|---|---|
  | `packs` (pre-release) | 2026-12-04 21:29 | 108 zips the updater pulls (Addon-*, HD-*); per-asset sha256 digests |
  | v0.4.1 | 2026-12-04 21:51 | lighting (HDR-ish detail, per-pixel detail maps, optional world sun shadows `map_shadows_level = 1`); version number; self-updater from GitHub (`update_check = 0` disables); single-EXE install. BattlefrontIII.exe sha256 ab4c2a82… |
  | v0.4.2 | 2026-12-05 00:29 | Clonetrooper163's sound.res voice lists (`voice_lists`), PC sound mixer (`sound_pc_mixer`), Instant Action NEXT MATCH fix, updater re-checks every file. EXE b24ea737… |
- Later builds are not on GitHub: the 01/12/2026 build (`SWBF3_PC_01122603.zip`, shared on the Free Radical Archive Discord) has no
  updater at all and blanks the `map_shadows_level` line. Repo metadata `updated_at` 2026-12-06 (description edits only;
  `pushed_at` still 2026-12-05).
- Takeaway: there is no public code history to fork; track builds by hash in `research/builds.md`.
