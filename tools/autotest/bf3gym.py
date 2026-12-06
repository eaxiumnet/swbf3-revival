"""bf3gym: a gym-shaped scenario runner for the SWBF3 PC recomp (01/12 layout).

env = BF3Env(); obs = env.reset({'map': 'HOTH'}); obs, info = env.step(['rel 300 0'], seconds=30); env.close()

reset() launches the game (refusing if a BattlefrontIII it didn't start is running), drives the menus with SendInput
(`um win drive`), and waits for the match to start. step() sends drive commands, waits, and returns observations parsed
from log.txt, ai_record.csv and an optional Frida crash monitor. close() archives log.txt, ai_record.csv, settings.ini
and the Addon file list into <out>/<run>/ and kills the game by PID.
Coordinates are the 1600x900 client of the windowed game. There is no boot-to-level option (the EXE only knows
--install, --dev-textures and --xbox-textures), so menus are driven by clicks; screen state comes from log lines.
"""
import csv, hashlib, json, os, re, shutil, statistics, subprocess, sys, time
from pathlib import Path

GAME = Path(r'C:\Games\SWBF3_0112')
OUT = Path(os.environ.get('BF3GYM_OUT') or Path.home() / 'Downloads' / 'SWBF3_analysis' / 'autotest')
UM = [shutil.which('bash') or 'bash', os.environ.get('UM_PATH') or (shutil.which('um') or 'um')]  # um is a bash script; set UM_PATH if not on PATH
MAP_ROWS = ['TATOOINE', 'CORUSCANT', 'CATO NEIMOIDIA', 'DANTOOINE', 'DESOLATION STATION', 'YAVIN 4', 'HOTH', 'ENDOR',
            'BESPIN']  # first page of Instant Action's map list, rows 41 px apart from y 263
FACTION_X = {'left': 457, 'auto': 800, 'right': 1140}
CLASS_Y = {'soldier': 185, 'heavy': 296, 'sniper': 407, 'support': 518, 'specialist': 629}
CRASH_JS = r"""
const m = Process.enumerateModules()[0], B = m.base;
const f = a => (a.compare(B) >= 0 && a.compare(B.add(m.size)) < 0) ? 'exe+0x' + a.sub(B).toString(16) : a.toString();
const seen = {};
Process.setExceptionHandler(d => { const k = d.type + '@' + d.address;
  if (!seen[k] && Object.keys(seen).length < 50) { seen[k] = 1; let bt = [];
    try { bt = Thread.backtrace(d.context, Backtracer.FUZZY).slice(0, 8).map(f); } catch (e) {}
    send({exception: d.type, at: f(d.address), bt}); }
  return false; });
"""


def drive(*cmds):
    subprocess.run([*UM, 'win', 'drive', '--proc', 'BattlefrontIII', 'focus', *cmds], capture_output=True, timeout=60)


def game_pids():
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq BattlefrontIII.exe', '/FO', 'CSV', '/NH'],
                         capture_output=True, text=True).stdout
    return [int(r[1]) for r in csv.reader(out.splitlines()) if len(r) > 1 and r[1].isdigit()]


def apply_settings(ini, overrides):
    """Set keys in settings.ini in place (uncommenting '; key = x' lines); unknown keys go under [graphics]."""
    lines, done = ini.read_text(encoding='utf-8').splitlines(), set()
    for i, ln in enumerate(lines):
        m = re.match(r'^\s*;?\s*([A-Za-z0-9_]+)\s*=', ln)
        if m and m.group(1) in overrides and m.group(1) not in done:
            lines[i] = f'{m.group(1)} = {overrides[m.group(1)]}'; done.add(m.group(1))
    rest = [f'{k} = {v}' for k, v in overrides.items() if k not in done]
    if rest:
        at = next((i + 1 for i, ln in enumerate(lines) if ln.strip().lower() == '[graphics]'), len(lines))
        lines[at:at] = rest
    ini.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def ai_metrics(path, since_t=0.0):
    """Bots moving (>0.5 m/s) and, with a seen target within 60 m, firing; from the port's ai_record.csv (version 5)."""
    if not Path(path).exists():
        return {}
    last, mv, st, tg, fire, n = {}, 0, 0, 0, 0, 0
    with open(path, newline='') as fh:
        for r in csv.reader(fh):
            if not r or r[0] != 'S' or len(r) < 17 or r[5] == '1' or float(r[1]) < since_t:
                continue
            n += 1
            p, x, z = r[2], float(r[6]), float(r[8])
            if p in last:
                if ((x - last[p][0]) ** 2 + (z - last[p][1]) ** 2) ** .5 > 0.5: mv += 1
                else: st += 1
            last[p] = (x, z)
            try: d = float(r[13])
            except ValueError: d = -1
            if r[12] not in ('', '-1', '0') and 0 <= d <= 60 and r[14] == '1':
                tg += 1; fire += r[16] not in ('', '0')
    return {'bot_seconds': n, 'moving_pct': round(100 * mv / max(1, mv + st), 1),
            'seen_target_seconds': tg, 'firing_pct': round(100 * fire / max(1, tg), 1)}


def log_metrics(lines):
    fps, game_ms = [], []
    for ln in lines:
        m = re.match(r"\[gpu\] per second: (\d+) frames; the game thread's CPU time (\d+) ms", ln)
        if m:
            fps.append(int(m.group(1))); game_ms.append(int(m.group(2)))
    full = [int(m.group(1)) for ln in lines for m in [re.search(r'peak [-0-9.]+ dBFS, (\d+) samples at full scale', ln)] if m]
    s = sorted(fps)
    return {'fps_n': len(s), 'fps_min': s[0] if s else None, 'fps_p10': s[len(s) // 10] if s else None,
            'fps_median': statistics.median(s) if s else None,
            'game_thread_ms': round(statistics.mean(game_ms)) if game_ms else None,
            'audio_fullscale_samples': sum(full),
            'warnings': sum('Warning' in ln for ln in lines)}


class BF3Env:
    def __init__(self, game=GAME, out=OUT, use_frida=True):
        self.game, self.out, self.use_frida = Path(game), Path(out), use_frida
        self.pid = None; self.session = None; self.exceptions = []; self.mark = 0; self.run_dir = None

    # -- low level
    def log(self):
        p = self.game / 'log.txt'
        return p.read_text(encoding='utf-8', errors='replace').splitlines() if p.exists() else []

    def wait_log(self, pattern, timeout, start=0):
        rx = re.compile(pattern); t0 = time.time()
        while time.time() - t0 < timeout:
            lines = self.log()
            for ln in lines[start:]:
                if rx.search(ln):
                    return ln
            if self.pid not in game_pids():
                raise RuntimeError('game exited while waiting for ' + pattern)
            time.sleep(1)
        raise TimeoutError(pattern)

    def shot(self):
        drive('key 0x7B'); time.sleep(1.5)
        shots = sorted((self.game / 'screenshots').glob('*.png'), key=os.path.getmtime)
        return str(shots[-1]) if shots else None

    def click(self, x, y, wait=2.5):
        drive(f'click {x} {y}'); time.sleep(wait)

    def _attach(self):
        if not self.use_frida:
            return
        import frida
        self.session = frida.attach(self.pid)
        sc = self.session.create_script(CRASH_JS)
        sc.on('message', lambda msg, _d: self.exceptions.append(msg.get('payload', msg)))
        sc.load()

    # -- gym API
    def reset(self, sc):
        """sc: {'map': name in MAP_ROWS, 'era': row 0/1, 'size': 'planet'|'full', 'faction': left|auto|right,
        'cls': soldier|heavy|sniper|support|specialist, 'name': run label}"""
        foreign = [p for p in game_pids() if p != self.pid]
        if foreign:
            raise RuntimeError(f'BattlefrontIII already running (pid {foreign}); not touching a game I did not start')
        self.run_dir = self.out / (time.strftime('%Y%m%d_%H%M%S_') + (sc.get('name') or str(sc['map']).replace(' ', '_').lower()))
        self.run_dir.mkdir(parents=True, exist_ok=True)
        (self.run_dir / 'scenario.json').write_text(json.dumps(sc, indent=1))
        self.ini_backup = None
        if sc.get('settings'):
            ini = self.game / 'settings.ini'
            self.ini_backup = ini.read_bytes()
            apply_settings(ini, sc['settings'])
        before = set(game_pids())
        old = self.game / 'log.txt'
        if old.exists():
            old.replace(self.game / 'log_prev.txt')  # so waits don't match the previous run's lines
        rec = self.game / 'ai_record.csv'
        if rec.exists():
            rec.replace(self.game / 'ai_record_prev.csv')
        subprocess.Popen([str(self.game / 'BattlefrontIII.exe')], cwd=str(self.game))
        for _ in range(30):
            new = set(game_pids()) - before
            if new: self.pid = new.pop(); break
            time.sleep(1)
        if not self.pid:
            raise RuntimeError('game did not start')
        self.exceptions = []
        self.wait_log(r'^\[keybinds\]', 90)
        self._attach()
        time.sleep(12)                                            # intro to PRESS TO START
        drive('key 0x0D'); time.sleep(4)                          # title screen
        self.click(1235, 754, 4)                                  # profile ACCEPT
        self.click(811, 245, 3)                                   # SINGLE PLAYER
        self.click(810, 500, 4)                                   # INSTANT ACTION
        idx = sc['map'] if isinstance(sc['map'], int) else MAP_ROWS.index(sc['map'])
        for _ in range(idx):                                      # map list: 15 stock maps, then the converted ones
            drive('key 0x28'); time.sleep(0.25)
        start = len(self.log())
        # click the highlighted row: an Enter on a map with no sub-lists adds it AND opens Match Settings
        self.click(249, 263 + 41 * min(idx, 8))                   # after scrolling, the highlight sits on the 9th row
        # the lists after the map (game type, era, size) differ per map: Down x row, Enter, until the game logs the add
        rows = sc.get('rows', [0, 0, 0])                          # first row of each list; a 1-row list + Down lands on MATCH SETTINGS
        for k in range(5):
            try:
                self.wait_log(r'^\[ia\] map added', 3, start); break   # added already (or by the last Enter)
            except TimeoutError:
                pass
            for _ in range(rows[k] if k < len(rows) else 0):
                drive('key 0x28'); time.sleep(0.25)
            drive('key 0x0D')
            try:
                self.wait_log(r'^\[ia\] map added', 6, start); break  # the log can lag a few seconds
            except TimeoutError:
                continue
        if any('Match Settings opened' in ln for ln in self.log()[start:]):
            drive('key 0x1B'); time.sleep(2)                      # an extra Enter opened Match Settings: back out
        start = len(self.log())
        self.click(686, 666, 1)                                   # PROCEED
        self.wait_log(r'^\[ai\] match:', 120, start)
        time.sleep(8)
        self.click(FACTION_X[sc.get('faction', 'left')], 460, 1); self.click(1250, 779, 4)
        self.click(488, CLASS_Y[sc.get('cls', 'soldier')], 1); self.click(1250, 779, 6)
        drive('key 0x71')                                         # decline a hero offer
        self.mark = len(self.log())
        return self.observe()

    def step(self, actions=(), seconds=10.0):
        for a in actions:
            drive(a)
        time.sleep(seconds)
        return self.observe(), {'pid_alive': self.pid in game_pids()}

    def observe(self):
        all_lines = self.log()
        lines = all_lines[self.mark:]
        lvl = [m.group(1) for ln in all_lines for m in [re.match(r'\[minimap\] level setup: map layer 0: misctex/hud/(\w+?)_minimap', ln)] if m]
        obs = {'level': lvl[-1] if lvl else None, 'alive': self.pid in game_pids(), **log_metrics(lines),
               'exceptions': len(self.exceptions)}
        obs.update(ai_metrics(self.game / 'ai_record.csv'))
        return obs

    def close(self, keep_running=False):
        obs = self.observe()
        if self.pid in game_pids():
            obs['screenshot'] = self.shot()
        rd = self.run_dir
        if rd is None:
            return obs
        if obs.get('screenshot'):
            shutil.copy2(obs['screenshot'], rd / 'final.png')
        for n in ('log.txt', 'ai_record.csv', 'settings.ini'):
            if (self.game / n).exists():
                shutil.copy2(self.game / n, rd / n)
        addon = sorted(str(p.relative_to(self.game)) for p in (self.game / 'Addon').rglob('*') if p.is_file())
        (rd / 'addon_files.txt').write_text('\n'.join(addon))
        obs['addon_hash'] = hashlib.sha256('\n'.join(addon).encode()).hexdigest()[:12]
        obs['exception_list'] = self.exceptions
        (rd / 'result.json').write_text(json.dumps(obs, indent=1))
        if self.session:
            try: self.session.detach()
            except Exception: pass
        if not keep_running and self.pid in game_pids():
            subprocess.run(['taskkill', '/PID', str(self.pid), '/F'], capture_output=True)
        if getattr(self, 'ini_backup', None):
            time.sleep(1)
            (self.game / 'settings.ini').write_bytes(self.ini_backup)  # settings overrides last one run only
        return obs


def _selftest():
    import tempfile
    t = Path(tempfile.mkdtemp()) / 's.ini'
    t.write_text('[graphics]\n; draw_distance = 2\nvsync = 0\n')
    apply_settings(t, {'draw_distance': 4, 'detail_draw_distance': 3})
    assert t.read_text().splitlines() == ['[graphics]', 'detail_draw_distance = 3', 'draw_distance = 4', 'vsync = 0'], t.read_text()
    m = log_metrics(["[gpu] per second: 200 frames; the game thread's CPU time 900 ms; x",
                     "[gpu] per second: 100 frames; the game thread's CPU time 950 ms; x",
                     "[sound] (aw1) ... level -12 dBFS, peak 0.0 dBFS, 101 samples at full scale, 1 clicks"])
    assert m['fps_min'] == 100 and m['fps_median'] == 150 and m['audio_fullscale_samples'] == 101, m


if __name__ == '__main__':
    _selftest()
    sc = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {'map': 'HOTH'}
    secs = float(sys.argv[2]) if len(sys.argv) > 2 else 60
    env = BF3Env()
    try:
        env.reset(sc)
        for _ in range(int(secs // 15)):
            env.step(['rel 300 0'], 15)
        print(json.dumps(env.close(), indent=1))
    except Exception as e:
        try: print('FAILED:', e, 'screenshot:', env.shot() if env.pid in game_pids() else None)
        finally: env.close()
        raise
