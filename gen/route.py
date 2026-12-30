"""Import the Freerouting session (pfc_fp.ses) into pfc_fp.kicad_pcb, restore the fixed fan-out wiring of
layout.py (the SES import replaces all tracks), widen tracks the router necked down below 0.25 mm,
fill the zones and save."""
import os
import sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout  # noqa: E402

OX, OY = 50.0, 50.0
P = os.path.join(os.path.dirname(HERE), "pfc_fp.kicad_pcb")
b = pcbnew.LoadBoard(P)
print("ses import", pcbnew.ImportSpecctraSES(b, P.replace(".kicad_pcb", ".ses")))
HAS_TOP_ZONE = any(z.GetLayer() == pcbnew.F_Cu for z in b.Zones())
TO_REMOVE = []


def mm(x, y):
    return pcbnew.VECTOR2I_MM(OX + x, OY + y)


import json
NM = json.load(open(os.path.join(HERE, "netmap.json")))
net = {n: b.FindNet(NM.get(n, n)) for n in set(t[0] for t in layout.PREWIRE_TRACKS) | set(v[0] for v in layout.PREWIRE_VIAS)}
have = set()
for t in b.GetTracks():
    if t.GetClass() == "PCB_TRACK":
        have.add((t.GetNetname(), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y))
        have.add((t.GetNetname(), t.GetEnd().x, t.GetEnd().y, t.GetStart().x, t.GetStart().y))
    elif t.GetClass() == "PCB_VIA":
        have.add((t.GetNetname(), t.GetPosition().x, t.GetPosition().y))
added = 0
import padref
PTAB = padref.pad_table(b)
for item in layout.PREWIRE_TRACKS:
    n, w, pts = item[:3]
    pts = padref.resolve_path(pts, PTAB)
    lay = pcbnew.B_Cu if len(item) > 3 and item[3] == "B" else pcbnew.F_Cu
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        s, e = mm(x1, y1), mm(x2, y2)
        if (NM.get(n, n), s.x, s.y, e.x, e.y) in have:
            continue
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(s); t.SetEnd(e); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(lay)
        t.SetNet(net[n]); t.SetLocked(True); b.Add(t); added += 1
for n, x, y, dia, drill in layout.PREWIRE_VIAS:
    if isinstance(x, str):
        x, y = padref.resolve(x, PTAB)
    p = mm(x, y)
    if (NM.get(n, n), p.x, p.y) in have:
        continue
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(p); v.SetWidth(pcbnew.FromMM(dia)); v.SetDrill(pcbnew.FromMM(drill))
    v.SetNet(net[n]); v.SetLocked(True); b.Add(v); added += 1
print("restored fixed items", added)
narrow = 0
for t in b.GetTracks():
    if t.GetClass() == "PCB_TRACK" and t.GetWidth() < pcbnew.FromMM(0.25):
        t.SetWidth(pcbnew.FromMM(0.25)); narrow += 1
print("widened to 0.25 mm", narrow)
# remove short dangling stubs left by the router (an end that touches no pad, via or other track)
def ends(t):
    return (t.GetStart(), t.GetEnd())
pts = {}
for t in b.GetTracks():
    if t.GetClass() == "PCB_TRACK":
        for p in ends(t):
            pts[(t.GetLayer(), p.x, p.y)] = pts.get((t.GetLayer(), p.x, p.y), 0) + 1
removed = 0
for t in []:  # end-point based removal disabled (it cut real connections)
    for p in ends(t):
        on_pad = any(pad.HitTest(p) for pad in b.GetPads() if pad.IsOnLayer(t.GetLayer()))
        on_via = any(o is not t and o.HitTest(p) and o.GetNetCode() == t.GetNetCode() for o in b.GetTracks())
        if pts[(t.GetLayer(), p.x, p.y)] == 1 and not on_pad and not on_via:
            b.Remove(t); removed += 1
            break
# short router pieces lying entirely inside another track of the same net (dangling inside a wide power track)
for t in list(b.GetTracks()):
    if t.GetClass() != "PCB_TRACK" or t.IsLocked() or t.GetLength() > pcbnew.FromMM(1.0):
        continue
    for o in b.GetTracks():
        if o is not t and o.GetClass() == "PCB_TRACK" and o.GetNetCode() == t.GetNetCode()                 and o.GetLayer() == t.GetLayer() and o.IsLocked() and o.GetWidth() > t.GetWidth()                 and o.HitTest(t.GetStart()) and o.HitTest(t.GetEnd()):
            TO_REMOVE.append(t); removed += 1
            break
for t in TO_REMOVE:
    b.Remove(t)
print("removed dangling stubs", removed)
# ---- vias out of SMD pads (hand soldering: solder would wick into a via in the pad) ----
# Each router via that lies in an SMD pad (not in an exposed pad) is moved just outside the pad, away from the
# part, with a 0.3 mm stub from the pad; bottom-layer tracks that ended at the via follow it. A move is kept
# only if the new via, stub and moved tracks clear all copper of other nets.
def hole_close(v):
    p, rv = v.GetPosition(), v.GetDrillValue() // 2
    me = v.m_Uuid.AsString()
    for o in list(b.GetTracks()) + list(b.GetPads()):
        if o.m_Uuid.AsString() == me:
            continue
        if o.GetClass() == "PCB_VIA":
            ro = o.GetDrillValue() // 2
        elif o.GetClass() == "PAD" and o.GetDrillSize().x > 0:
            ro = o.GetDrillSize().x // 2
        else:
            continue
        q = o.GetPosition()
        if ((p.x - q.x) ** 2 + (p.y - q.y) ** 2) ** 0.5 < rv + ro + pcbnew.FromMM(0.3):
            return True
    return False


def collides(items, layer_set):
    for it in items:
        for lay in layer_set:
            if not it.IsOnLayer(lay):
                continue
            sh = it.GetEffectiveShape(lay)
            for o in list(b.GetTracks()) + list(b.GetPads()):
                if o.GetNetCode() == it.GetNetCode() or not o.IsOnLayer(lay):
                    continue
                cl = max(it.GetOwnClearance(lay), o.GetOwnClearance(lay))
                if sh.Collide(o.GetEffectiveShape(lay), cl):
                    return True
    return False


moved_v = kept_v = 0
pads_smd = [p for p in b.GetPads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD
            and not ("1EP" in p.GetParentFootprint().GetFPID().GetLibItemName().wx_str() and p.GetNumber() == "9")]
for v in [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA" and not t.IsLocked()]:
    pad = next((p for p in pads_smd if p.HitTest(v.GetPosition()) and p.GetNetCode() == v.GetNetCode()), None)
    if pad is None:
        continue
    f = pad.GetParentFootprint()
    cyb = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
    c, pp = cyb.GetCenter(), pad.GetPosition()
    dx, dy = pp.x - c.x, pp.y - c.y
    bb = pad.GetBoundingBox()
    r = v.GetWidth(pcbnew.F_Cu) // 2
    gap = pcbnew.FromMM(0.25)
    sx = 1 if dx >= 0 else -1
    sy = 1 if dy >= 0 else -1
    ex = bb.GetWidth() // 2 + gap + r
    ey = bb.GetHeight() // 2 + gap + r
    cand = [(sx * ex, 0), (0, sy * ey), (0, -sy * ey), (-sx * ex, 0)]
    if abs(dy) > abs(dx):
        cand = [(0, sy * ey), (sx * ex, 0), (-sx * ex, 0), (0, -sy * ey)]
    old = v.GetPosition()
    ok = False
    for ox, oy in cand:
        new = pcbnew.VECTOR2I(pp.x + ox, pp.y + oy)
        moved_tracks = []
        for t in b.GetTracks():
            if t.GetClass() == "PCB_TRACK" and t.GetLayer() == pcbnew.B_Cu and t.GetNetCode() == v.GetNetCode():
                if t.GetStart() == old:
                    moved_tracks.append((t, "s")); t.SetStart(new)
                elif t.GetEnd() == old:
                    moved_tracks.append((t, "e")); t.SetEnd(new)
        v.SetPosition(new)
        stub = pcbnew.PCB_TRACK(b)
        stub.SetStart(pp); stub.SetEnd(new); stub.SetWidth(pcbnew.FromMM(0.3)); stub.SetLayer(pcbnew.F_Cu)
        stub.SetNet(v.GetNet()); b.Add(stub)
        if hole_close(v) or collides([v, stub] + [t for t, _ in moved_tracks], (pcbnew.F_Cu, pcbnew.B_Cu)):
            v.SetPosition(old)
            for t, which in moved_tracks:
                (t.SetStart if which == "s" else t.SetEnd)(old)
            b.Remove(stub)
            continue
        ok = True
        break
    if ok:
        moved_v += 1
    else:
        kept_v += 1
print("vias moved out of SMD pads", moved_v, "; left in place (no room)", kept_v)
# GND pour on the top layer too (added after routing, so the router does not treat it as a plane);
# isolated islands are removed
if not HAS_TOP_ZONE:
    zt = pcbnew.ZONE(b)
    zt.SetLayer(pcbnew.F_Cu)
    zt.SetNet(b.FindNet(NM["GND"]))
    zt.SetLocalClearance(pcbnew.FromMM(0.6))
    zt.SetMinThickness(pcbnew.FromMM(0.3))
    zt.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
    zt.SetThermalReliefGap(pcbnew.FromMM(0.5))
    zt.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.6))
    zt.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    ol = zt.Outline()
    ol.NewOutline()
    for px, py in ((0.5, 0.5), (99.5, 0.5), (99.5, 94.5), (0.5, 94.5)):
        ol.Append(pcbnew.VECTOR2I_MM(OX + px, OY + py))
    b.Add(zt)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
# GND stitching vias on a 4 mm grid wherever both GND pours are filled around the via (outside courtyards),
# so that the pieces of the bottom plane cut by signal tracks are joined through the top pour
zF = [z for z in b.Zones() if z.GetLayer() == pcbnew.F_Cu][0]
zB = [z for z in b.Zones() if z.GetLayer() == pcbnew.B_Cu][0]
crt = []
for f in b.GetFootprints():
    for lay in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
        c = f.GetCourtyard(lay)
        if c.OutlineCount():
            crt.append(c.BBox())
gnd = b.FindNet(NM["GND"])
nst = 0
R = pcbnew.FromMM(0.4 + 0.35)
for ix in range(3, 100, 4):
    for iy in range(3, 95, 4):
        c = pcbnew.VECTOR2I_MM(OX + ix, OY + iy)
        if any(bb.Contains(c) for bb in crt):
            continue
        ok = True
        for dx, dy in ((0, 0), (R, 0), (-R, 0), (0, R), (0, -R), (R * 7 // 10, R * 7 // 10), (-R * 7 // 10, R * 7 // 10),
                       (R * 7 // 10, -R * 7 // 10), (-R * 7 // 10, -R * 7 // 10)):
            q = pcbnew.VECTOR2I(c.x + int(dx), c.y + int(dy))
            if not (zF.HitTestFilledArea(pcbnew.F_Cu, q) and zB.HitTestFilledArea(pcbnew.B_Cu, q)):
                ok = False
                break
        if ok:
            v = pcbnew.PCB_VIA(b)
            v.SetPosition(c); v.SetWidth(pcbnew.FromMM(0.8)); v.SetDrill(pcbnew.FromMM(0.4)); v.SetNet(gnd)
            if hole_close(v):
                continue
            b.Add(v); nst += 1
print("stitching vias", nst)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(P)
print("tracks", len(b.GetTracks()))
