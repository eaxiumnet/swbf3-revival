"""Regenerate the tables in dumps/ from your own copies of the game. See dumps/README.md for every column.

usage: python make_dumps.py --exe-0112 <BattlefrontIII.exe> --exe-042 <BattlefrontIII.exe> \
         --controls <playercontrols.res, decompiled with FrdEmbeddedResDecompiler> \
         --strings <DATA/files/assets/bf/strings_wi_v12/english> --log <log.txt> [more log.txt] [--out dumps]
"""
import argparse, collections, os, re, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / 'tools' / 'mods'))
import bs_strings  # noqa: E402

RULE = re.compile(r'PlayerControlMapperRule\s+([A-Za-z0-9_-]+)\s*\{([^}]*)\}')
FIELD = re.compile(r'(\w+)\s*=\s*"([^"]*)"')


def symbols(exe, out_dir, tag):
    with tempfile.TemporaryDirectory() as t:
        subprocess.run([sys.executable, str(ROOT / 'tools' / 're' / 'extract_symbols.py'), exe, t], check=True,
                       capture_output=True)
        g = Path(t, 'guest_symbols.tsv').read_text()
        h = Path(t, 'host_guest_map.tsv').read_text()
        tables = Path(t, 'tables.txt').read_text()
    (out_dir / f'host_guest_{tag}.tsv').write_text(h, newline='\n')
    (out_dir / f'tables_{tag}.txt').write_text(tables, newline='\n')
    return g


def mapper_blocks(text):
    """template name -> list of (rule, fields), parents' rules first (a child's rule of the same name replaces it)."""
    raw, parent, cur, depth, buf = {}, {}, None, 0, []
    for ln in text.splitlines():
        m = re.match(r'\s*template\s+(\w+)\s*(?::\s*(\w+))?', ln)
        if m and depth == 0:
            cur, buf = m.group(1), []
            parent[cur] = m.group(2)
            continue
        if cur:
            depth += ln.count('{') - ln.count('}')
            buf.append(ln)
            if depth == 0 and '}' in ln:
                raw[cur] = [(r, dict(FIELD.findall(f))) for r, f in RULE.findall(chr(10).join(buf))]
                cur = None

    def resolve(name, seen=()):
        if not name or name not in raw or name in seen:
            return []
        rules = dict(resolve(parent.get(name), seen + (name,)))
        rules.update(raw[name])
        return list(rules.items())
    return {n: resolve(n) for n in raw}


def bindings(controls, out_dir):
    blocks = mapper_blocks(Path(controls).read_text(encoding='latin-1'))
    pc = blocks.get('playerInputMapper_pc', [])
    rows = ['rule\tbase_action\tkind\tbinding\tcondition\tfilter\tprompt_shows_key']
    for r, f in pc:
        kind = 'key' if 'key' in f else 'source' if 'source' in f else '?'
        rows.append('\t'.join([r, r.split('-')[0], kind, f.get('key') or f.get('source', ''), f.get('condition', ''),
                               f.get('filter', ''), 'yes' if kind == 'key' else 'no']))
    (out_dir / 'pc_bindings.tsv').write_text('\n'.join(rows) + '\n', newline='\n')
    return pc, blocks


def prompt_tags(strings_dir, pc, blocks, out_dir):
    uses, files = collections.Counter(), collections.defaultdict(set)
    for fn in sorted(os.listdir(strings_dir)):
        if not fn.startswith('strings_') or not fn.endswith('.bs'):
            continue
        b = bs_strings.Bs(Path(strings_dir, fn).read_bytes())
        for i in range(len(b.hashes)):
            for t in re.findall(r'\[([A-Za-z][A-Za-z0-9_]*)\]', b.text(i)):
                uses[t] += 1; files[t].add(fn.replace('strings_', '').replace('.bs', ''))
    pc_by = collections.defaultdict(list)
    for r, f in pc:
        pc_by[r.split('-')[0]].append(f)
    mouse_fix = dict(l.split('\t')[:2] for l in (ROOT / 'mods/prompt_fixes/mouse_tags.tsv').read_text().splitlines()
                     if l and not l.startswith('#'))
    wii = {r.split('-')[0] for name, rules in blocks.items() if name != 'playerInputMapper_pc' for r, _ in rules}
    rows = ['tag\tuses\tfiles\tpc_binding\tstatus']
    for t, n in sorted(uses.items(), key=lambda x: (-x[1], x[0])):
        fs = pc_by.get(t, [])
        keys = [f['key'] for f in fs if 'key' in f]
        srcs = [f['source'] for f in fs if 'source' in f]
        if keys:
            st = 'key rule: shown by the port'
        elif t in mouse_fix:
            st = f'mouse; prompt_fixes writes {mouse_fix[t]}'
        elif srcs:
            st = 'mouse/analog source: expected blank'
        elif t in wii:
            st = 'no PC rule (console-only action): expected blank'
        else:
            st = 'no mapper rule anywhere (markup such as [sfx], or an unknown action)'
        rows.append('\t'.join([t, str(n), ','.join(sorted(files[t])), ' / '.join(keys + srcs), st]))
    (out_dir / 'prompt_tags.tsv').write_text('\n'.join(rows) + '\n', newline='\n')


def log_tags(logs, out_dir):
    fam = collections.OrderedDict()
    for ln in (l for log in logs for l in Path(log).read_text(encoding='utf-8', errors='replace').splitlines()):
        m = re.match(r'^\[([a-z0-9_]+)\](?: \(([a-z]+[0-9]*)\))?', ln)
        if not m:
            continue
        k = (m.group(1), m.group(2) or '')
        if k not in fam:
            fam[k] = [0, ln[:300]]
        fam[k][0] += 1
    rows = ['subsystem\tpatch_id\tlines\tfirst_line']
    for (s, p), (n, ex) in sorted(fam.items()):
        rows.append(f'{s}\t{p}\t{n}\t{ex.replace(chr(9), " ")}')
    (out_dir / 'log_tags.tsv').write_text('\n'.join(rows) + '\n', newline='\n', encoding='utf-8')


def main():
    ap = argparse.ArgumentParser()
    for a in ('--exe-0112', '--exe-042', '--controls', '--strings'):
        ap.add_argument(a, required=True)
    ap.add_argument('--log', nargs='+', required=True)
    ap.add_argument('--out', default=str(ROOT / 'dumps'))
    a = ap.parse_args()
    out = Path(a.out)
    for d in ('symbols', 'input', 'logs'):
        (out / d).mkdir(parents=True, exist_ok=True)
    g1 = symbols(a.exe_0112, out / 'symbols', '01-12')
    g2 = symbols(a.exe_042, out / 'symbols', 'v0.4.2')
    assert g1 == g2, 'guest symbol tables differ between the builds'
    (out / 'symbols' / 'guest_symbols_r2.91120a.tsv').write_text(g1, newline='\n')
    pc, blocks = bindings(a.controls, out / 'input')
    prompt_tags(a.strings, pc, blocks, out / 'input')
    log_tags(a.log, out / 'logs')
    print('wrote', out)


if __name__ == '__main__':
    main()
