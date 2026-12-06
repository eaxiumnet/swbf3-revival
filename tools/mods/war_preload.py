#!/usr/bin/env python
"""Transplant the "Preload Entries" block of a shipped level .war into a freshly compiled one.

FrdEmbeddedResCompiler 1.0.6 does not emit the preload block that the shipped Wii level files carry.
Layout of a big-endian level .war (derived from setup/hoth/hoth.war; see research/preload_and_atte.md):

  header, 16 u32:  [0]=offset of the tail table  [12]=end of body  [13]=-1
                   [14]=start of preload block (0 if none)  [15]=number of preload records
  body    ...      up to [12]
  preload block    [14] .. [14]+24*[15]   records of 6 u32 (prop-template ref, value ref, descriptor ref,
                   owner object offset / template ref, flagA, flagB)
  tail table       u32 count + count*u32 (count is one higher in the shipped file: the extra entry is the block)

Usage:  war_preload.py info FILE.war
        war_preload.py transplant SHIPPED.war COMPILED.war OUT.war [--force]
        war_preload.py selftest [SHIPPED.war COMPILED.war]     (assert-based)
The preload records point at object offsets in the body, so a transplant is only valid while the compiled
body has the same layout as the shipped one (checked via the object table; --force skips the check).
Run with python -I. Never write into a game DATA folder.
"""
import struct
import sys

HDR = 64
OBJ_TABLE = 0x50   # (id, offset) pairs of u32 start here; compared as raw bytes up to the first object


def words(d, off, n):
    return list(struct.unpack('>%dI' % n, d[off:off + 4 * n]))


def parse(d):
    h = words(d, 0, 16)
    tail, body_end, pre, cnt = h[0], h[12], h[14], h[15]
    assert body_end <= tail <= len(d), 'bad header'
    n = struct.unpack('>I', d[tail:tail + 4])[0]
    assert tail + 4 + 4 * n == len(d), 'tail table does not end at EOF'
    if cnt:
        assert pre == body_end and pre + 24 * cnt == tail, 'preload block not contiguous with body/tail'
    else:
        assert pre == 0 and tail == body_end
    return dict(h=h, tail=tail, body_end=body_end, pre=pre, cnt=cnt)


def obj_table(d):
    first = struct.unpack('>I', d[OBJ_TABLE + 4:OBJ_TABLE + 8])[0]
    return d[OBJ_TABLE:first]


def transplant(shipped, compiled, force=False):
    s, c = parse(shipped), parse(compiled)
    assert s['cnt'] and not c['cnt'], 'shipped must have preloads, compiled must not'
    if not force:
        assert s['body_end'] == c['body_end'], 'body length differs: preload object refs would be stale'
        assert obj_table(shipped) == obj_table(compiled), 'object table differs: preload refs would be stale'
    body_end = c['body_end']
    pre = shipped[s['pre']:s['tail']]
    tail = shipped[s['tail']:]
    h = list(c['h'])
    h[0] = body_end + len(pre)
    h[14], h[15] = body_end, s['cnt']
    out = struct.pack('>16I', *h) + compiled[HDR:body_end] + pre + tail
    assert parse(out)['cnt'] == s['cnt']
    return out


def _synthetic():
    def mk(cnt):
        # tiny fake: header + object table [(1,0x54)] + one object word, no real data
        objs = struct.pack('>II', 1, 0x58)
        body = b'\0' * 0x50 + objs + b'\xAA' * 8
        be = len(body)
        pre = b''.join(struct.pack('>6I', 0x2002ffb, 0x1f, 0x8000019c, 0x54, 0xffffffff, 0xffffffff) for _ in range(cnt))
        tail = struct.pack('>I', 5 + (1 if cnt else 0)) + struct.pack('>5I', 12, 16, 24, 32, 48) + (struct.pack('>I', 56) if cnt else b'')
        h = [be + len(pre), 0x800, 4, 16, 0x44, 0, 0, 0, 0, 0, 0, 0, be, 0xffffffff, be if cnt else 0, cnt]
        return struct.pack('>16I', *h) + body[64:] + pre + tail
    return mk(3), mk(0)


def selftest(args):
    sh, co = _synthetic()
    out = transplant(sh, co)
    assert out == sh, 'synthetic transplant mismatch'
    stale = co[:0x50] + struct.pack('>II', 2, 0x58) + co[0x58:]
    try:
        transplant(sh, stale)
        raise SystemExit('stale object table not detected')
    except AssertionError:
        pass
    print('synthetic: OK')
    if len(args) == 2:
        S, C = (open(a, 'rb').read() for a in args)
        out = transplant(S, C)
        ps, po = parse(S), parse(out)
        assert len(out) == len(S) and po['h'] == ps['h'], 'size/header mismatch vs shipped'
        assert out[po['body_end']:] == S[ps['body_end']:], 'preload block + tail not identical to shipped'
        diff = sum(a != b for a, b in zip(out, S))
        print('real files: size %d == %d, header identical, preload+tail identical, %d body bytes differ'
              % (len(out), len(S), diff))
        if diff == 0:
            print('BYTE-IDENTICAL to shipped')
    print('selftest OK')


def main(a):
    if len(a) >= 2 and a[0] == 'info':
        d = open(a[1], 'rb').read(); p = parse(d)
        print('size %d  header %s' % (len(d), ' '.join('%x' % x for x in p['h'])))
        print('body_end 0x%x  preload %s  tail 0x%x (%d words)' % (p['body_end'],
              '0x%x x%d records' % (p['pre'], p['cnt']) if p['cnt'] else 'none', p['tail'], (len(d) - p['tail']) // 4))
    elif len(a) >= 4 and a[0] == 'transplant':
        out = transplant(open(a[1], 'rb').read(), open(a[2], 'rb').read(), '--force' in a)
        open(a[3], 'wb').write(out); print('wrote %s (%d bytes)' % (a[3], len(out)))
    elif a and a[0] == 'selftest':
        selftest(a[1:])
    else:
        print(__doc__); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
