"""Attach zoom.js to a running BattlefrontIII.exe (01/12) and keep it loaded until the game exits or Ctrl+C.
usage: python run.py   (start the game first; needs `pip install frida`)"""
import pathlib, sys, time
import frida

pid = next((p.pid for p in frida.get_local_device().enumerate_processes() if p.name.lower() == 'battlefrontiii.exe'), None)
if pid is None:
    sys.exit('BattlefrontIII.exe is not running')
session = frida.attach(pid)
script = session.create_script(pathlib.Path(__file__).with_name('zoom.js').read_text())
script.on('message', lambda m, _d: print(m.get('payload') or m.get('description') or m, flush=True))
script.load()
print(f'zoom hooks loaded into pid {pid}: mouse wheel zooms turrets and the ion cannon')
detached = []
session.on('detached', lambda reason, *_: detached.append(reason))
try:
    while not detached:
        time.sleep(1)
except KeyboardInterrupt:
    session.detach()
