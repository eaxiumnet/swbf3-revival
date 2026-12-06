# Runtime memory and guest-to-host mapping (static recompilation)

Targets: v0.4.2 `BattlefrontIII.exe` (sha256 b24ea737...) and the 01/12 build (sha256 c9bab258...).
ImageBase 0x140000000 in both, DYNAMICBASE on (0x8160), so the module base is randomized and **all
addresses below are RVAs** (VA minus 0x140000000). Marked: [V] verified (statically on both EXEs, or
live where stated), [I] inferred from decompiled/disassembled code, [?] not verified.

## 1. Tables in the EXE (found by structure, not by address: `tools/re/extract_symbols.py`)

| | v0.4.2 | 01/12 |
|---|---|---|
| guest symbol table (24-byte records `<I guest, I size, I category, I pad, Q name_va>`, sorted) | RVA 0x51bdcb0, 29,630 recs | RVA 0x5161c10, 29,630 recs |
| guest->host function table (16-byte records `<I guest, I 0, Q host_va>`, sorted by guest) | RVA 0x53595e0, 31,126 entries | RVA 0x52f85e0, 31,126 entries |
| indirect-call dispatcher `(ctx=rcx, target=edx)` | RVA 0x8b96a0 | RVA 0x8b63b0 |
| 8192-entry direct-mapped call cache (qword each) | RVA 0x5607a60 | RVA 0x558f490 |
| pointer to lazily built flat table (2M x 8 bytes) | RVA 0x5607728 | RVA 0x558f158 |
| cache code base (cache hi32 is a signed offset from here) | RVA 0x8b9ab0 | RVA 0x8b77c0 |
| guest memory base variable (qword, BSS) | RVA 0x5b70408 | RVA 0x5af7d38 |

- [V] The extractor reproduces the old `guest_symbols.tsv` / `host_guest_map.tsv` byte-for-byte on v0.4.2
  (the old files use CRLF line endings, the script writes LF; nothing else differs). Both tables have the same
  size and layout in 01/12 (29,630 symbols, 31,126 entries, 27,662 distinct host functions, i.e. some guest
  functions were folded into one host function, so hooking a host function can fire for several guests).
- [V] All 31,126 host pointers in the 01/12 table carry a DIR64 base relocation, so **at runtime the host
  field is already an absolute, relocated address**. Guest keys are native little-endian u32 and
  canonical (0x8xxxxxxx).
- Correction to an earlier note: the symbol record is `{addr,size,cat,pad,name}` (name last). Parsing it
  name-first (as the first extraction script did) shifts every name by one record. The existing TSVs
  were already correct.

## 2. Guest function address -> host function (any guest address, running process)

The recompiled code calls `bctrl`/`bctr` targets as follows [I, from decompile + disassembly of the dispatcher
in both builds, same logic]: it stores the target in `ctx+0x28c` (CTR), probes the cache inline, and on a miss
calls the dispatcher with `edx = target`. The dispatcher: (1) cache; (2) flat table; (3) binary search in the
function table; if the target is not found it dies with "indirect call to %08X, which is not a known function".
Hosts are plain `void fn(ctx)` (ctx in rcx, returns when the guest function returns).

**Formula for Frida (module base `B`)** - the authoritative source is the sorted table (it is complete and never
lazily built):

```
T   = B + 0x52f85e0            // 01/12   (v0.4.2: B + 0x53595e0)
N   = 31126
key = (g & 0x3fffffff) | 0x80000000          // mirror-canonicalise
lower_bound over i in [0,N): u32 at T+16*i  <  key  ->  entry i
if u32(T+16*i) == key:  host = u64 at T+16*i+8      // absolute VA, already relocated
host_rva = host - B
```

Optional fast paths [I]: flat table `F = u64 at B+0x558f158` (null until the first indirect call has run);
for 4-aligned `0x80000000 <= g < 0x80800000`: `host = u64 at F + ((g & 0x7ffffc) * 2)` (zero = not in table).
Cache: `q = u64 at B+0x558f490 + 8*((g>>2)&0x1fff)`; if `(u32)q == g` then
`host = B + 0x8b77c0 + (int32)(q>>32)`.

### Verification (static, on the 01/12 EXE; 5 functions)

For each function the table lookup was done with the dispatcher's own lower_bound algorithm, then the host body
was disassembled in both builds and compared instruction by instruction (rip-relative/absolute operands
masked): identical in all five. SetHealthFraction's body also matches the decompile (reads r3 at ctx+0xc,
loads a float at guest `[r3+0x8c]`, constant at guest 0x8061a4d0).

| guest | name | 01/12 host RVA | v0.4.2 host RVA | body identical |
|---|---|---|---|---|
| 0x8007b544 | CHealthComponentBF::SetHealthFraction | 0x9db810 | 0x9ddb60 | yes (24 insns) |
| 0x80052ef4 | CVehicleSpawnerProp::Tick | 0x2530a0 | 0x2530a0 | yes (92) |
| 0x80026280 | CBFGameModeComponent::Restart | 0x91bef0 | 0x91e240 | yes (100) |
| 0x8007b5c4 | base_hlth::vf03 | 0x9db8b0 | 0x9ddc00 | yes (13) |
| 0x800a4b84 | guiGetLocalRect | 0x41470 | 0x41470 | yes (70) |

[?] Not yet done: a live read of the table in the running 01/12 process to confirm that the
runtime values equal `B + (file value - 0x140000000)` (expected, because of the DIR64 relocs).

## 3. Guest memory model

Live observations from the running 01/12 process (reported by the other session) [V live]:
- Guest memory is **identity mapped**: guest 0x80000000 (MEM1, 24 MB) is at host 0x80000000; MEM2 is at host
  0x90000000, expanded to 256 MB. Identical mirrors sit at host 0x1_00000000 and 0x1_40000000 (host =
  0x1_00000000 / 0x1_40000000 + (guest & 0x3FFFFFFF)). All regions are rw. Guest data is **big-endian** in
  memory (host code byte-swaps with `bswap`/`movbe`).
- Consequence: a guest pointer `p` can be used as a host pointer (`ptr(p)`), then read with
  `readU32()` and swap, or with a manual byte swap.

Static support [I]: recompiled code addresses memory as `*(u32*)(membase + guest_addr)` where `membase` is the
BSS qword above (RVA 0x5af7d38 in 01/12). With identity mapping this should read 0. [?] confirm live.
Function-table keys are canonicalised with `(g & 0x3fffffff) | 0x80000000`, which matches the mirrors.
The string "cannot map MEM1's start above the 4 GB" and the VirtualAlloc2/MapViewOfFile3 imports show that the
layout is built by placeholder mappings at startup (v0.4.2 function at VA 0x141f68210).

## 4. Guest CPU context ("ctx", rcx of every host function) [I, from decompile; offsets consistent across many functions]

| offset | field |
|---|---|
| 0x000 + 4*n | GPR r_n as host-endian u32 (r1 stack pointer at +0x04, r3 at +0x0c, r31 at +0x7c) |
| 0x080 + 8*n | FPR f_n as double (FPR block follows GPRs; written as doubles by recompiled code) |
| 0x288 | LR (u32); the crash message "called from" uses `LR-4` |
| 0x28c | CTR (u32); set to the target before an indirect call |
| 0x290 | an 8-byte field read by some functions (probably FPSCR/XER or similar) [?] |

CR/XER/other offsets are [?]. The `ctx` is passed in rcx; guest threads are Win32 fibers, so each guest
thread has its own ctx [I]. The crash/guard code walks the guest stack as `*(u32*)(r1)` chains (back chain),
reading through the memory base.

Initial register values from the DOL's `__init_registers` (guest 0x80006210, called by `__start` 0x800060a4;
main.dol r2.91120a) [V, decoded from the DOL]:

| reg | value | role |
|---|---|---|
| r1 | 0x80AF02F0 | initial stack pointer (main thread; other threads have their own) |
| r2 | 0x80AB7940 | small-data anchor 2 (SDA2, read-only small data) |
| r13 | 0x80AB6680 | small-data anchor 1 (SDA, read/write small data) |

All other GPRs are zeroed. DOL entry point is 0x800060a4.

## 5. Frida sketch

```js
const B = Process.getModuleByName('BattlefrontIII.exe').base;
function guestToHost(g) {
  g = ((g & 0x3fffffff) | 0x80000000) >>> 0;
  const T = B.add(0x52f85e0);              // 01/12; v0.4.2: 0x53595e0
  let lo = 0, n = 31126;
  while (n > 0) { const h = n >> 1; if (T.add(16*(lo+h)).readU32() < g) { lo += h+1; n -= h+1; } else n = h; }
  if (lo < 31126 && T.add(16*lo).readU32() === g) return T.add(16*lo + 8).readPointer();
  return null;
}
Interceptor.attach(guestToHost(0x8007b544), { onEnter(a) { const ctx = a[0]; this.r3 = ctx.add(0xc).readU32(); } });
```

- Live check (01/12, 2026-12-06, Frida): table lookup matched all 5 test functions; the memory base variable at RVA 0x5af7d38 holds 0x80000000 (guest address = host address).
