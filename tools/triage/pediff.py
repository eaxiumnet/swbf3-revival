# Diff two PEs: imports added/removed, and URL/host-like strings added/removed.
import sys, re, pefile
def imps(p):
    pe = pefile.PE(p, fast_load=True); pe.parse_data_directories(directories=[1])
    return {f'{e.dll.decode().lower()}!{(i.name or b"#%d" % i.ordinal).decode()}' for e in pe.DIRECTORY_ENTRY_IMPORT for i in e.imports}
URL = re.compile(rb'(?:https?|wss?|ftp)://[\x21-\x7e]{3,}|[a-z0-9.-]+\.(?:com|net|org|io|app|gg|dev|xyz)\b[\x21-\x7e]{0,40}', re.I)
WIDE = re.compile(rb'(?:[\x20-\x7e]\x00){6,}')
def strs(p):
    d = open(p, 'rb').read()
    out = {m.group(0).decode('latin1') for m in URL.finditer(d)}
    for w in WIDE.finditer(d):
        s = w.group(0).decode('utf-16le')
        out |= {m.group(0).decode() for m in URL.finditer(s.encode())}
    return out
a, b = sys.argv[1:3]
ia, ib = imps(a), imps(b)
print('imports added:', sorted(ib - ia)); print('imports removed:', sorted(ia - ib))
sa, sb = strs(a), strs(b)
print('url-ish strings added:'); [print('  ', s[:120]) for s in sorted(sb - sa)]
print('url-ish strings removed:'); [print('  ', s[:120]) for s in sorted(sa - sb)]
