# fixedgun_zoom

Mouse-wheel zoom for turrets and the Hoth ion cannon, for the 01/12 EXE.

The game reads two zoom inputs, `fixedGunZoomIn` and `fixedGunZoomOut`, but the PC key table binds neither, so turrets can't zoom. This mod uses Frida to hook two functions:
- the port's input-event handler, to catch wheel notches
- the game's rule query, so each notch reports the zoom rule as held for 0.1 s

The game then changes the field of view itself, within each gun's own limits. On the ion cannon that range is 4–80°.

To use it, start the game, then run:
```
pip install frida
python run.py
```
Leave `run.py` running while you play. It only works when the game is started this way; a plain launch has no zoom.

Before hooking, the script checks the wheel handler's bytes and the guest→host table entry for `GetPlayerDataHandle`. If either check fails, it refuses to hook. Details are in `research/fixedgun_zoom.md`.

Status: the hooks load and pass both checks. The zoom itself has not yet been confirmed in game.
