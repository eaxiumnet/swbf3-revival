# patch_order_fix

Makes the EXE's own PC/360 content patches apply. Works on v0.4.2 and 01/12, which both have the bug.

`pwsh -File install.ps1 -Game C:\Games\SWBF3_0112` (or `-Uninstall`).

Verified 2026-12-06 on 01/12 with archive.org Wii DATA:
- "NOT changed" drops from 252 to 31. The remaining 31 are the converted SWBF1/2 maps and frontend files, which are not level set-ups.
- xr3 vehicles are added to guninfomgr, hudmgr, remote_descriptions and vehicle_descriptions.
- Hoth gets 2 extra vehicle spawns (`grd_veh_spwn2_`, `grd_veh_spwn4_`). A new hangar vehicle appears at (-286 37 -6).
- Endor gets 24 PC objects (fleet).
- A Hoth Conquest match ran for 60+ s with no new warnings, at 186–207 fps. Logs: `SWBF3_analysis\run4_0112_hoth_orderfix_log.txt`.

This is a stopgap. The upstream fix is to visit `data/bf/templates.war` first in the startup pass.
