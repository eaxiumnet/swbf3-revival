"""Unpack Xbox 360 SWBF3 pak/xenon/fsys.pak (+ .str names, .00-.05 data parts).
Usage: python -I fsys_unpack.py <pak/xenon dir> [--list] [--all] [--filter SUBSTR] [--out DIR]
Default extracts only names containing 'tex_xb_v7' (the layout --xbox-textures wants).
Format (all big-endian), derived by experiment, see research/x360_fsys_pak.md:
  fsys.pak: 'PBCK', u32 0x18(hdr size), u32 count, u32 off_b, u32 off_c, u32 0x00060003 (parts=6).
    entries at 0x18, 20 bytes each: u32 hash(sorted), u32 usize, u32 csize, u24 offset/256, u8 0,
    u24 unknown(Q), u8 part(0-5). off_b/off_c regions are unused here (unparsed).
  fsys.pak.str: (count+1) u32 name offsets, then NUL-terminated names, same order as entries.
  data: file = run of independent zlib streams (16 KiB output each), then any tail stored raw
    (x2t's 24-byte footer). csize==0 entries (usize 8) have no data; skipped.
"""
import os, struct, sys, zlib

def load(d):
    p = open(os.path.join(d, 'fsys.pak'), 'rb').read()
    s = open(os.path.join(d, 'fsys.pak.str'), 'rb').read()
    assert p[:4] == b'PBCK'
    hs, n, off_b, off_c, ver = struct.unpack('>5I', p[4:24])
    assert hs == 0x18 and hs + 20 * n == off_b and ver == 0x60003, 'unexpected header'
    offs = struct.unpack('>%dI' % (n + 1), s[:4 * n + 4])
    assert offs[0] == 0 and s[4 * n:].count(b'\0') >= n
    names = s[4 * n:].split(b'\0')[:n]
    ents = []
    for i in range(n):
        e = p[hs + 20 * i: hs + 20 * i + 20]
        _h, us, cs = struct.unpack('>3I', e[:12])
        ents.append((names[i].decode('latin1'), us, cs, int.from_bytes(e[12:15], 'big') * 256, e[19]))
    return ents

def inflate(raw, us):
    out, pos = [], 0
    got = 0
    while pos < len(raw) and len(raw) - pos != us - got:  # rest equals missing bytes -> raw tail
        do = zlib.decompressobj()
        o = do.decompress(raw[pos:])
        pos = len(raw) - len(do.unused_data)
        out.append(o); got += len(o)
    out.append(raw[pos:])
    r = b''.join(out)
    assert len(r) == us, (len(r), us)
    return r

def main():
    a = sys.argv[1:]
    d = a[0]; flt = 'tex_xb_v7'
    if '--all' in a: flt = ''
    if '--filter' in a: flt = a[a.index('--filter') + 1]
    out = a[a.index('--out') + 1] if '--out' in a else None
    ents = [e for e in load(d) if flt in e[0]]
    if '--list' in a or not out:
        tot = 0
        for n, us, cs, off, part in ents: print(f'{part} {off:10d} {cs:9d} {us:9d} {n}'); tot += us
        print(len(ents), 'entries', tot, 'bytes'); return
    fh = {}; done = bad = 0
    for n, us, cs, off, part in ents:
        parts = n.replace(chr(92), '/').split('/')
        if cs == 0 or '..' in parts or ':' in n or n.startswith('/'): bad += 1; continue
        f = fh.setdefault(part, open(os.path.join(d, 'fsys.pak.%02d' % part), 'rb'))
        f.seek(off)
        try: data = inflate(f.read(cs), us)
        except Exception as ex: print('FAIL', n, ex); bad += 1; continue
        dst = os.path.join(out, *parts); os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(data); done += 1
    print('extracted', done, 'skipped/failed', bad)

if __name__ == '__main__':
    main()
