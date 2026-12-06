// Mouse-wheel zoom for turrets and the ion cannon (01/12 EXE). See research/fixedgun_zoom.md.
// The game reads the digital rules fixedGunZoomIn / fixedGunZoomOut, which the PC key table never binds.
// Each wheel notch makes the matching rule read "held" for PULSE_MS; the game then narrows/widens the FOV itself.
const PULSE_MS = 100, CAP_MS = 500;
const RVA = { wheelEvent: 0x1E4EAC0, getBool: 0x4FCD70, table: 0x52F85E0 };
const GUEST_ZOOM_IN = 0x806F935C, GUEST_ZOOM_OUT = 0x806F9370, GUEST_GETBOOL = 0x800FD568;
const B = Process.enumerateModules()[0].base;

// refuse to patch a build we don't know: check the wheel handler's bytes and the guest->host table entry
const sig = [0x48, 0x83, 0xEC, 0x28, 0x8B, 0x01, 0x48, 0x83, 0xF8, 0x08, 0x0F, 0x87, 0x23, 0x02, 0x00, 0x00];
const got = new Uint8Array(B.add(RVA.wheelEvent).readByteArray(16));
if (sig.some((b, i) => got[i] !== b)) throw new Error('wheel handler bytes differ: not the 01/12 EXE');
function hostOf(guest) {  // table entries: u32 guest, u32 0, u64 host; sorted by guest
  let lo = 0, hi = 31125;
  while (lo <= hi) {
    const mid = (lo + hi) >> 1, e = B.add(RVA.table + mid * 16), g = e.readU32();
    if (g === guest) return e.add(8).readU64().toNumber();
    if (g < guest) lo = mid + 1; else hi = mid - 1;
  }
  return 0;
}
const expect = B.add(RVA.getBool);
if (!ptr(hostOf(GUEST_GETBOOL)).equals(expect))
  throw new Error('GetPlayerDataHandle is not at the expected RVA');

let inUntil = 0, outUntil = 0;
Interceptor.attach(B.add(RVA.wheelEvent), {
  onEnter(args) {
    const ev = args[0];
    if (ev.readU32() !== 3) return;
    const d = ev.add(4).readS32(), now = Date.now(), add = PULSE_MS * Math.max(1, Math.round(Math.abs(d) / 120));
    if (d > 0) { inUntil = Math.min(Math.max(inUntil, now) + add, now + CAP_MS); outUntil = 0; }
    else if (d < 0) { outUntil = Math.min(Math.max(outUntil, now) + add, now + CAP_MS); inUntil = 0; }
  }
});
Interceptor.attach(expect, {
  onEnter(args) {
    const r4 = args[0].add(0x10).readU32();
    this.k = r4 === GUEST_ZOOM_IN ? 1 : r4 === GUEST_ZOOM_OUT ? -1 : 0;
    if (this.k) this.ctx = args[0];
  },
  onLeave() {
    if (this.k && Date.now() < (this.k > 0 ? inUntil : outUntil)) this.ctx.add(0xC).writeU32(1);
  }
});
send({ ready: true });
