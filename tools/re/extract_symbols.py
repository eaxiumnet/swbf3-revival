#!/usr/bin/env python3
"""Extract the guest symbol table and the guest->host function table from a
BattlefrontIII.exe (static recompilation of the Wii main.dol).

Both tables live in .rdata and are located by structure, not by hard-coded
addresses, so the same script works on v0.4.2 and the 01/12 build.

  symbol table  : 24-byte records  <I guest_addr, I size, I category, I pad, Q name_va>
                  name_va -> NUL-terminated string in .rdata; sorted by guest_addr.
  function table: 16-byte records  <I guest_addr, I 0, Q host_va>
                  sorted ascending by guest_addr (binary-searched by the runtime
                  indirect-call dispatcher); host_va is an absolute VA at the
                  preferred ImageBase (rebased by the PE loader at runtime).

Usage: extract_symbols.py BattlefrontIII.exe OUTDIR
Writes OUTDIR/guest_symbols.tsv, OUTDIR/host_guest_map.tsv, OUTDIR/tables.txt
(the .txt gives table VAs/RVAs/counts).  Only stdlib + pefile.
"""
import os
import re
import struct
import sys

import pefile

GUEST_LO, GUEST_HI = 0x80000000, 0x81800000
BAD_NAME = re.compile(r'(.*::)?(sub_|nullsub|ret\d|get_|thunk_|calls_|s_|dtor_like)')


def load(path):
    data = open(path, 'rb').read()
    pe = pefile.PE(data=data, fast_load=True)
    secs = {s.Name.rstrip(b'\0').decode(): s for s in pe.sections}
    return data, pe, secs


def runs(cands, stride, ok):
    """cands: sorted candidate offsets. Return list of (start, count) maximal chains of ok() records."""
    cs = set(cands)
    out = []
    for o in cands:
        if o - stride in cs:
            continue
        n = 0
        p = o
        while ok(p):
            n += 1
            p += stride
        if n:
            out.append((o, n))
    return out


def find_symbol_table(data, pe, secs):
    base = pe.OPTIONAL_HEADER.ImageBase
    rd = secs['.rdata']
    rd_va, rd_ro = base + rd.VirtualAddress, rd.PointerToRawData
    rd_end = rd_va + rd.Misc_VirtualSize

    def ok(o):
        if o + 24 > len(data):
            return False
        a, s, c, _p, n = struct.unpack_from('<IIIIQ', data, o)
        return rd_va <= n < rd_end and GUEST_LO <= a < GUEST_HI and s < 0x100000 and c < 64

    pat = re.compile(rb'(?=.{3}[\x80\x81].{12}.{3}[\x00-\x7f]\x01\x00\x00\x00)', re.S)
    lo, hi = rd_ro, rd_ro + rd.SizeOfRawData
    cands = []
    for m in pat.finditer(data, lo, hi):
        if m.start() % 4 == 0:
            cands.append(m.start())
    best = max(runs(cands, 24, ok), key=lambda r: r[1])
    start, n = best
    recs = []
    for i in range(n):
        a, s, c, _p, nm = struct.unpack_from('<IIIIQ', data, start + i * 24)
        o = nm - rd_va + rd_ro
        recs.append((a, s, c, data[o:data.index(b'\0', o)].decode('latin1')))
    return start - rd_ro + rd_va, recs


def find_func_table(data, pe, secs):
    base = pe.OPTIONAL_HEADER.ImageBase
    tx = secs['.text']
    t_lo, t_hi = base + tx.VirtualAddress, base + tx.VirtualAddress + tx.Misc_VirtualSize
    rd = secs['.rdata']
    rd_va, rd_ro = base + rd.VirtualAddress, rd.PointerToRawData

    def ok(o):
        if o + 16 > len(data):
            return False
        g, pad, h = struct.unpack_from('<IIQ', data, o)
        return pad == 0 and GUEST_LO <= g < GUEST_HI and t_lo <= h < t_hi

    pat = re.compile(rb'.{3}[\x80\x81]\x00\x00\x00\x00.{3}[\x00-\x7f]\x01\x00\x00\x00', re.S)
    cands = [m.start() for m in pat.finditer(data, rd_ro, rd_ro + rd.SizeOfRawData) if m.start() % 8 == 0]
    start, n = max(runs(cands, 16, ok), key=lambda r: r[1])
    tab = [struct.unpack_from('<IIQ', data, start + i * 16) for i in range(n)]
    assert all(tab[i][0] <= tab[i + 1][0] for i in range(n - 1)), 'function table not sorted'
    return start - rd_ro + rd_va, tab


def main():
    exe, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    data, pe, secs = load(exe)
    base = pe.OPTIONAL_HEADER.ImageBase
    sva, recs = find_symbol_table(data, pe, secs)
    fva, tab = find_func_table(data, pe, secs)
    with open(os.path.join(out, 'guest_symbols.tsv'), 'w', newline='\n') as f:
        f.write('guest_addr\tsize\tcategory\tname\n')
        for a, s, c, n in recs:
            f.write(f'{a:08x}\t{s}\t{c}\t{n}\n')
    sym = {a: n for a, _s, _c, n in recs}
    host = {}
    for g, _p, h in tab:
        host.setdefault(h, []).append(g)
    with open(os.path.join(out, 'host_guest_map.tsv'), 'w', newline='\n') as f:
        f.write('host_addr\tguest_addrs\tname\n')
        for h in sorted(host):
            gs = host[h]
            names = [sym.get(g, '') for g in gs]
            best = next((n for n in names if n and not BAD_NAME.match(n)), next((n for n in names if n), ''))
            f.write(f'{h:09x}\t{",".join("%08x" % g for g in gs)}\t{best}\n')
    with open(os.path.join(out, 'tables.txt'), 'w', newline='\n') as f:
        f.write(f'image_base 0x{base:x}\n')
        f.write(f'symbol_table va 0x{sva:x} rva 0x{sva - base:x} records {len(recs)} stride 24\n')
        f.write(f'func_table   va 0x{fva:x} rva 0x{fva - base:x} entries {len(tab)} stride 16 '
                f'end_rva 0x{fva - base + 16 * len(tab):x} distinct_host {len(host)}\n')
    print(open(os.path.join(out, 'tables.txt')).read())


if __name__ == '__main__':
    main()
