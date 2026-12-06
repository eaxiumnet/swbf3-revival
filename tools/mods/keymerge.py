# Key-level 3-way merge for FRD .res constant files ("k_name = value // comment").
# Result = Wii file, with each key the fix pack changed/added (vs 360 base) set to the fix pack's line.
# usage: keymerge.py wii base fix out   -> prints a summary; out keeps Wii line order, new keys appended.
import re, sys

KEY = re.compile(r'^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=')

def keyed(path):
    out = {}
    for line in open(path, encoding='latin1').read().splitlines():
        m = KEY.match(line)
        if m:
            out[m.group(1)] = line
    return out

def norm(line):
    return re.sub(r'\s+', ' ', line.split('//')[0]).strip()

def merge(wii_lines, base, fix):
    delta = {k: v for k, v in fix.items() if k not in base or norm(base[k]) != norm(v)}
    out, seen = [], set()
    for line in wii_lines:
        m = KEY.match(line)
        if m and m.group(1) in delta:
            out.append(delta[m.group(1)]); seen.add(m.group(1))
        else:
            out.append(line)
    added = [k for k in delta if k not in seen]
    if added:
        out.append('// ---- keys from the 360 fix pack (not in the Wii file) ----')
        out += [delta[k] for k in added]
    return out, len(delta) - len(added), added

def _selfcheck():
    out, changed, added = merge(['a = 1', 'b = 2 // wii', 'w = 9'],
                                {'a': 'a = 1', 'b': 'b = 2'}, {'a': 'a = 5', 'b': 'b = 2', 'n': 'n = 3'})
    assert out == ['a = 5', 'b = 2 // wii', 'w = 9', '// ---- keys from the 360 fix pack (not in the Wii file) ----', 'n = 3'], out
    assert changed == 1 and added == ['n']

if __name__ == '__main__':
    _selfcheck()
    wii, base, fix, dst = sys.argv[1:5]
    out, changed, added = merge(open(wii, encoding='latin1').read().splitlines(), keyed(base), keyed(fix))
    open(dst, 'w', encoding='latin1', newline='\r\n').write('\n'.join(out) + '\n')
    print(f'{changed} keys changed, {len(added)} keys added')
