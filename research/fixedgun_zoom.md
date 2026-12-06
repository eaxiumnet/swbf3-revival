# Turret / ion-cannon zoom with the mouse wheel: findings and hook plan

Status tags: [V] verified in decompile / data, [D] derived (arithmetic on verified values), [?] unverified.
Guest addresses are Wii VAs. Host RVAs are VA - 0x140000000.

## 0. Key finding: the game never reads `fixedGunZoomInOut`

- [V] The DOL contains no `fixedGunZoomInOut` string. `fixedGunZoomInOut` exists only in `playercontrols.res`
  (Wii rule `source = nunTiltZ`, Wii2 rule `source = leftStickY`, both `condition = onFixedGun`). No code queries it.
- [V] The code reads two digital rules instead: `fixedGunZoomIn` (str 0x806F935C) and `fixedGunZoomOut` (str 0x806F9370).
  On Wii they are `digitalRight` / `digitalLeft`. `playerInputMapper_pc` has no rule for either, so the query returns 0.
- So the hook must answer `fixedGunZoomIn` and `fixedGunZoomOut`. A hook on `fixedGunZoomInOut` would never fire.

## 1. Where the zoom input is read and what it does

Only one reader: `CPlayerProp::GetRemoteInputs` @ 0x80376CAC (host RVA v0.4.2 0x12954E0, 01/12 0x1296EE0; the
vtable thunk is 0x80377D80, which adjusts `this` by -0xA0). [V]

It fills a 0x2c-byte "remote inputs" struct (the output pointer is the PPC struct-return arg) [V]:

| offset | meaning | source |
|---|---|---|
| +0 | look up/down | `GetFloat("fixedGunLookUpDown")`, negated |
| +4 | look left/right | `GetFloat("fixedGunLookLeftRight")` |
| +8 | zoom | `fixedGunZoomIn` -> +1.0; `fixedGunZoomOut` -> -1.0; neither -> 0.0 (zoomOut wins if both) |
| +0x24 | fire | `fixedGunFire` |
| +0x26/0x27 | exit / on-off | `fixedGunExit`, `fixedGunOnOff` |

Constants read from main.dol: 0x8061A4C4 = 1.0, 0x8061A4D0 = 0.0, 0x8061A4FC = -1.0. [V]
It only runs while the player is in the fixed-gun / remote-gun context (`CRemoteGunControlProp::ProcessInputs`
@ 0x8017C7A0 sets the "onFixedGun" special bool). [V]

Consumer: `CRemoteControlComponentBF::Tick` @ 0x8019A5D4 (host 0xCE1790 / 01/12 0xCDF640). Each frame it copies the
6 floats of the struct into the component at +0x15C.. so the zoom value lands in `comp+0x164`. [V]
If `weaponZoom` is NOT held (the held case is the auto-zoom-to-target path, default key LCONTROL), then
when |`comp+0x164`| > 1e-5 it calls `remote_control_component_bf::sub_8019C898` @ 0x8019C898 with
f1 = `-dt * comp+0x164`, flags 0x20, mode 0. [V]

`sub_8019C898` (host 0xCED010 / 01/12 0xCEAEC0), mode 0, adds `f1 * cam+0x288` to the FOV and clamps it. [V]
`cam` = `comp+0x9c`, the CRemoteCameraComponentBF:

| field | meaning |
|---|---|
| cam+0x284 | current FOV (radians) |
| cam+0x288 | zoom speed multiplier, constructor default 1.0; the template key `zoomSpeed` is NOT read by the BF serialiser [V] |
| cam+0x28C | minFov (rad) |
| cam+0x290 | minFovManual (rad), the lower clamp used for flag 0x20 |
| cam+0x294 | maxFov (rad) |

Sign and scale [V]: zoom = +1 shrinks the FOV (zoom in); -1 enlarges it. Rate is about 1 rad/s at |z| = 1 [D]
(cam+0x288 = 1.0). The look sensitivity is scaled by the current FOV via `zoomTurnScaler` (cam+0x2BC), so aiming
slows down automatically.

Data (res): `RemoteCameraBF` base = fov 50, minFov 5, minFovManual 12.25, maxFov 50. Turrets override minFov and
maxFov per template. The ion cannon (`ionCannonBase`, remoteguns.res ~4466) sets minFov 5, maxFov 80, minFovManual 4.
So the manual range there is about 4..80 degrees. [V] The ion cannon control component's `vf09` @ 0x8019DA34 calls
`CRemoteControlComponentBF::Tick` first, so the same path applies. [V]
The ~2 km altitude is camera position, unrelated to FOV. FOV zoom is what makes the targets bigger. [D]

## 2. Input query functions (calling convention)

Host functions take the guest ctx in rcx (GPR n = u32 at ctx+4n; r3 = ctx+0xC, r4 = ctx+0x10; f1 = ctx+0x88).

| guest | name | args | return | host RVA 0.4.2 | host RVA 01/12 |
|---|---|---|---|---|---|
| 0x800FD568 | `CVehicleDriverComponent::GetPlayerDataHandle` (bool rule by name) | r3 = player/controller ptr, r4 = guest `char*` rule name | r3 = byte (0/1); 0 if the rule does not exist | 0x4FCE20 | 0x4FCD70 |
| 0x801331F8 | `CPlayerInputMapper::GetFloat` (analog rule by name) | r3 = player, r4 = guest `char*` | f1 = float; 0.0 if missing or not a float rule | 0x2175770 | 0x211DEA0 |

[V] bodies: bool returns `*(u8*)(rule+0x30)` when `rule+0x24 == 0`; float returns `*(float*)(rule+0x30)` when
`rule+0x24 == 1`. The name is passed as the literal pointer (no copy before the call), so r4 can be compared to
0x806F935C (`fixedGunZoomIn`) and 0x806F9370 (`fixedGunZoomOut`); reading the C string at r4 also works. [V]
The rule names are not renamed per mapper, so a missing rule is not an error. [V]

## 3. Mouse wheel in the PC port: it exists

- [V] The port already queues wheel events. `FUN_141e4e260` (v0.4.2 RVA 0x1E4E260; 01/12 RVA 0x1E4EAC0) is the event
  handler: `ev = rcx` (u32[3]); `case 3` (`ev[0] == 3`) does `lock add [wheelAccum], ev[1]` (signed int, units of
  1/120 notch, because the menus divide by 0x78). [V; the units by inference from the menu divisor [D]]
- Accumulator: `DAT_145b5476c` = RVA 0x5B5476C (v0.4.2); 01/12 = RVA 0x5ADC0BC (decoded from the case-3 `lock add`
  disp32). BUT it is exchanged to 0 every frame by the menu code (`FUN_141fd36b0`), so reading it from a hook is racy.
- Better: hook `FUN_141e4e260` (Interceptor.attach) and read `ev[0]`/`ev[1]` in onEnter. Do not modify them, so the
  menus keep working. Signature to find it in other builds: first 16 bytes
  `48 83 EC 28 8B 01 48 83 F8 08 0F 87 23 02 00 00` (unique in the 01/12 EXE: single hit at RVA 0x1E4EAC0; the case-3
  body `8B 41 04 F0 01 05 ?? ?? ?? ?? F0 FF 05` matches in both EXEs). [V]
- [?] Not checked: who produces the `{3, delta}` event (WndProc). Wheel menu scrolling is logged as `[menu] mouse
  wheel...`, so the producer works in v0.4.2. The 01/12 EXE has identical handler code, so it should work there too.
- Fallback as you planned: hooking PeekMessageW/WM_MOUSEWHEEL (0x20A) works too, but the event hook is simpler.

## 4. Hook plan

Hook A (wheel): `Interceptor.attach(base + 0x1E4EAC0 /*01/12*/, onEnter(args){ ev = args[0]; if (ev.readU32()==3) {
d = ev.add(4).readS32(); ... } })`. Sign: WHEEL_DELTA > 0 = wheel away from the user = zoom in. Per notch (|d|=120)
add a pulse: `zoomIn += 0.10 s` (d > 0) or `zoomOut += 0.10 s` (d < 0), cap about 0.5 s. At ~1 rad/s that is
about 0.1 rad (~5.7 degrees) per notch [D, tune it].

Hook B (answer the query): attach to `GetPlayerDataHandle` (01/12 RVA 0x4FCD70, v0.4.2 0x4FCE20).
- onEnter: `this.name = args[...]` is ctx-based: `ctx = args[0]; r4 = ctx.add(0x10).readU32()`.
  If r4 == 0x806F935C -> `this.k = +1`; if r4 == 0x806F9370 -> `this.k = -1`; else `this.k = 0`.
- onLeave: if `this.k` is nonzero and the matching pulse timer > 0, write 1 to `ctx.add(0xC)` (u32; the callee sets only
  the low byte, so write the whole u32 as 1). Otherwise leave the real value.
- Decrement the timers once per frame by real dt (e.g. QPC) when the zoomIn query is answered. This function is
  very hot (every rule query), so keep onEnter to the integer compare.
- Do not hook `GetFloat` for this. No float rule is involved.

Alternative without any wheel hook (data only): add rules to `playerInputMapper_pc` in
`data\bf\templates\playercontrols.res` such as
`PlayerControlMapperRule fixedGunZoomIn { key = "PAGEUP" condition = "onFixedGun" }` and a matching
`fixedGunZoomOut` with `PAGEDOWN`. [?] Not tested; the port's keybinds layer ("[keybinds] ... rule(s) changed") may
override or ignore rules it does not know. There is no wheel input in the PC mapper (`IN_EDITOR_*` has no wheel).

## 5. Unverified / risks

- [?] Real-time FOV rate (cam+0x288 may be modified elsewhere), so tune the pulse length at runtime.
  The ion cannon aftertouch phase (`aimingIonCannon`, rules `lookLR-1` / `lookUD-1`) is a separate mode and
  does not use this zoom path.
- [?] `GetRemoteInputs` is also reachable through other callers I did not trace; the hook B approach is independent
  of that because it answers by rule name.
- [?] Argument layout of `GetRemoteInputs` itself (struct-return pointer in r3, `this` in r4): hooking it directly
  (writing +8 of the output struct) is a fallback but was not verified.
- [?] If `GetPlayerDataHandle` is inlined or direct-called by host code in some callers, those callers would bypass the hook.
  The decompile shows normal calls for the zoom reads.
