"""swbf3-mcp: an MCP server that exposes the swbf3-revival tools to an AI agent (or any MCP client).

Tools: symbol/address lookup (dumps/symbols), PC bindings and prompt tags (dumps/input), string tables (read, edit into
Addon), .res -> .war compile (FrdEmbeddedResCompiler, if you have it), log search, and autotest runs (bf3gym).
It never writes into the game's DATA folder.

Run:   python swbf3_mcp.py            (stdio)
Claude Code:  claude mcp add swbf3 -- python <repo>/tools/mcp/swbf3_mcp.py
Env:   SWBF3_GAME (default C:\\Games\\SWBF3_0112), SWBF3_RESCOMP (folder holding FrdEmbeddedResCompiler.exe)
"""
import bisect, csv, json, os, re, subprocess, sys
from pathlib import Path

from mcp.server.fastmcp import FastMCP

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'mods'))
sys.path.insert(0, str(ROOT / 'tools' / 'autotest'))
import bs_strings  # noqa: E402

GAME = Path(os.environ.get('SWBF3_GAME', r'C:\Games\SWBF3_0112'))
STR_REL = Path('assets/bf/strings_wi_v12/english')
mcp = FastMCP('swbf3')


def _tsv(path):
    with open(path, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


_cache = {}


def _syms():
    if 'syms' not in _cache:
        rows = _tsv(ROOT / 'dumps/symbols/guest_symbols_r2.91120a.tsv')
        rows.sort(key=lambda r: int(r['guest_addr'], 16))
        _cache['syms'] = (rows, [int(r['guest_addr'], 16) for r in rows])
    return _cache['syms']


def _hosts(build):
    k = 'host_' + build
    if k not in _cache:
        rows = _tsv(ROOT / f'dumps/symbols/host_guest_{build}.tsv')
        g2h, hs = {}, []
        for r in rows:
            h = int(r['host_addr'], 16)
            hs.append((h, r))
            for g in r['guest_addrs'].split(','):
                g2h[int(g, 16)] = h
        hs.sort(key=lambda x: x[0])
        _cache[k] = (g2h, hs, [h for h, _ in hs])
    return _cache[k]


def _guest_symbol(addr):
    rows, keys = _syms()
    i = bisect.bisect_right(keys, addr) - 1
    if i < 0:
        return None
    r = rows[i]
    off = addr - keys[i]
    return {**r, 'offset': hex(off), 'inside': off < max(1, int(r['size']))}


@mcp.tool()
def lookup_symbol(query: str, build: str = '01-12', limit: int = 20) -> list:
    """Find game functions by name (substring, case-insensitive) or by address. Guest addresses are 0x80xxxxxx
    (Wii main.dol); host addresses are 0x14xxxxxxx in BattlefrontIII.exe. build: '01-12' or 'v0.4.2'.
    Returns guest address, size, name, and the host address/RVA in that build."""
    g2h, hs, hkeys = _hosts(build)
    q = query.strip()
    if re.fullmatch(r'(0x)?[0-9a-fA-F]{8,9}', q):
        a = int(q, 16)
        if a >= 0x140000000:  # host -> guest
            i = bisect.bisect_right(hkeys, a) - 1
            h, r = hs[i]
            return [{'host': hex(h), 'rva': hex(h - 0x140000000), 'offset_in_host_fn': hex(a - h), **r}]
        s = _guest_symbol(a)
        if not s:
            return []
        h = g2h.get(int(s['guest_addr'], 16))
        return [{**s, 'host': hex(h) if h else None, 'rva': hex(h - 0x140000000) if h else None}]
    out = []
    for r in _syms()[0]:
        if q.lower() in r['name'].lower():
            g = int(r['guest_addr'], 16); h = g2h.get(g)
            out.append({**r, 'host': hex(h) if h else None, 'rva': hex(h - 0x140000000) if h else None})
            if len(out) >= limit:
                break
    return out


@mcp.tool()
def input_bindings(action: str = '') -> list:
    """PC control rules (dumps/input/pc_bindings.tsv), optionally filtered by action name substring."""
    return [r for r in _tsv(ROOT / 'dumps/input/pc_bindings.tsv') if action.lower() in r['rule'].lower()]


@mcp.tool()
def prompt_tags(tag: str = '') -> list:
    """[tag]s used in English prompts with their PC binding and whether the player sees a key."""
    return [r for r in _tsv(ROOT / 'dumps/input/prompt_tags.tsv') if tag.lower() in r['tag'].lower()]


def _strings_file(name):
    name = name if name.endswith('.bs') else name + '.bs'
    addon = GAME / 'Addon' / STR_REL / name
    return addon if addon.exists() else GAME / 'DATA/files' / STR_REL / name


@mcp.tool()
def find_strings(text: str, file: str = 'strings_global', limit: int = 30) -> list:
    """Search a string table (Addon copy if present, else the shipped one) by text or STR_ id substring."""
    p = _strings_file(file)
    out = []
    for ln in list(bs_strings.dump(str(p)))[1:]:
        f = ln.split('\t')
        if text.lower() in (f[2] + ' ' + f[3]).lower():
            out.append({'index': f[0], 'hash': f[1], 'id': f[2], 'text': f[3], 'speaker': f[4]})
            if len(out) >= limit:
                break
    return out


@mcp.tool()
def set_string(key: str, text: str, file: str = 'strings_global') -> str:
    """Change one string (KEY = STR_ id, index or 0xHASH) and write the table to the game's Addon folder.
    Starts from the Addon copy if there is one, so earlier edits are kept. Takes effect on the next game start."""
    src = _strings_file(file)
    b = bs_strings.Bs(src.read_bytes())
    i = b.find(key)
    old = b.text(i)
    b.set_text(i, text)
    dst = GAME / 'Addon' / STR_REL / src.name
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(b.build())
    return f'{src.name}[{i}]: {old!r} -> {text!r} (written to {dst})'


@mcp.tool()
def compile_res(work_dir: str, res_path: str) -> str:
    """Compile one .res (path relative to work_dir, e.g. data/bf/mgrsetup/guninfomgr.res) into work_dir/out with
    FrdEmbeddedResCompiler (folder in SWBF3_RESCOMP), using the shipped templates.war as the template list."""
    rc = Path(os.environ.get('SWBF3_RESCOMP', '')) / 'FrdEmbeddedResCompiler.exe'
    if not rc.exists():
        return 'set SWBF3_RESCOMP to the folder holding FrdEmbeddedResCompiler.exe'
    if Path(work_dir).resolve().is_relative_to((GAME / 'DATA').resolve()):
        return 'refusing to build inside the game DATA folder'
    tpl = GAME / 'DATA/files/assets/bf/embed_wi_v4/data/bf/templates.war'
    r = subprocess.run([str(rc), '-I', '.', '-o', 'out', '-l', str(tpl), res_path], cwd=work_dir,
                       capture_output=True, text=True, timeout=300)
    return (r.stdout + r.stderr)[-4000:] + f'\nexit {r.returncode}'


@mcp.tool()
def search_log(pattern: str, limit: int = 50, log: str = '') -> list:
    """Regex search of the game's log.txt (or another log path). Returns matching lines (first `limit`)."""
    p = Path(log) if log else GAME / 'log.txt'
    rx = re.compile(pattern)
    out = []
    for n, ln in enumerate(p.read_text(encoding='utf-8', errors='replace').splitlines(), 1):
        if rx.search(ln):
            out.append(f'{n}: {ln[:400]}')
            if len(out) >= limit:
                break
    return out


@mcp.tool()
def run_match(scenario_json: str, seconds: float = 60) -> dict:
    """Launch the game, play an Instant Action match unattended and return measurements (fps, bots moving/firing,
    audio clipping, crashes); artifacts are saved per run. scenario_json e.g. {"map": "HOTH"} or {"map": 16}.
    Refuses if a game it didn't start is running. Takes about seconds + 90 s."""
    import bf3gym
    env = bf3gym.BF3Env()
    try:
        env.reset(json.loads(scenario_json))
        env.step(['rel 300 0'], seconds)
        return env.close()
    except Exception as e:
        env.close()
        return {'error': str(e)}


def _selftest():
    r = lookup_symbol('GetRemoteInputs')
    assert r and r[0]['guest_addr'].lower().startswith('80376cac'.lower()[:6]), r
    assert lookup_symbol('0x8007b544')[0]['rva'] == '0x9db810', lookup_symbol('0x8007b544')
    assert any(x['rule'] == 'fixedGunFire' for x in input_bindings('fixedGun'))
    print('selftest ok')


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        _selftest()
    else:
        mcp.run()
