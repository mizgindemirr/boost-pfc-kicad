"""Project footprints (pfc_fp.pretty), derived from KiCad library footprints and the datasheet dimensions:
  L_Toroid_Vertical_D32.5mm_W16.5mm_P13.2mm_Bourns_2300LL   Bourns 2300LL-102-V-RC: OD 32.5 max, 16.5 thick max,
                                                            lead spacing 13.2 nom, lead 0.86 mm (2300LL datasheet)
  NTC_Disc_D10mm_T4.5mm_P5.1mm_Vishay_SL10                  Vishay/Ametherm SL105R004: D 10 max, T 4.5 max,
                                                            S 5.1 nom, lead 0.5 mm, straight leads (doc 24503)
  Banana_2x_Cliff_FCR7350_S16N-PC                           two Cliff FCR7350 4 mm shrouded sockets (R = pad 2, AC_L;
                                                            B = pad 1, AC_N), 19.05 mm apart (S16N-PC datasheet)
Run with KiCad's python: gen\\make_fp.py
"""
import os
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PFP = os.path.join(os.path.dirname(HERE), "pfc_fp.pretty")
KFP = os.path.expandvars(r"%LOCALAPPDATA%\Programs\KiCad\10.0\share\kicad\footprints")
os.makedirs(PFP, exist_ok=True)
IO = pcbnew.PCB_IO_MGR.FindPlugin(pcbnew.PCB_IO_MGR.KICAD_SEXP)


def load(lib, name):
    return pcbnew.FootprintLoad(os.path.join(KFP, lib + ".pretty"), name)


def save(fp, name, descr):
    fp.SetFPID(pcbnew.LIB_ID("pfc_fp", name))
    fp.SetLibDescription(descr)
    fp.Reference().SetText("REF**")
    fp.Value().SetText(name)
    IO.FootprintSave(PFP, fp)
    print("saved", name)


def pads(fp):
    return {p.GetNumber(): p for p in fp.Pads()}


# --- L1: Bourns 2300LL vertical toroid -------------------------------------------------------------------
L = load("Inductor_THT", "L_Toroid_Vertical_L33.0mm_W17.8mm_P12.70mm_Pulse_KM-5")
p = pads(L)
p1, p2 = p["1"].GetPosition(), p["2"].GetPosition()
dx, dy = p2.x - p1.x, p2.y - p1.y
d = (dx * dx + dy * dy) ** 0.5
k = pcbnew.FromMM(13.2) / d
p["2"].SetPosition(pcbnew.VECTOR2I(int(p1.x + dx * k), int(p1.y + dy * k)))
for q in p.values():
    q.SetDrillSize(pcbnew.VECTOR2I_MM(1.3, 1.3))
    q.SetSize(pcbnew.VECTOR2I_MM(3.0, 3.0))
save(L, "L_Toroid_Vertical_D32.5mm_W16.5mm_P13.2mm_Bourns_2300LL",
     "Bourns 2300LL-102-V-RC vertical toroid, OD 32.5 mm max, 16.5 mm thick max, lead spacing 13.2 mm, lead 0.86 mm")

# --- NTC1: Vishay SL10 disc ---------------------------------------------------------------------------------
N = load("Varistor", "RV_Disc_D9mm_W4.5mm_P5mm")
p = pads(N)
p1, p2 = p["1"].GetPosition(), p["2"].GetPosition()
dx, dy = p2.x - p1.x, p2.y - p1.y
d = (dx * dx + dy * dy) ** 0.5
k = pcbnew.FromMM(5.1) / d
p["2"].SetPosition(pcbnew.VECTOR2I(int(p1.x + dx * k), int(p1.y + dy * k)))
for q in p.values():
    q.SetDrillSize(pcbnew.VECTOR2I_MM(0.9, 0.9))
    q.SetSize(pcbnew.VECTOR2I_MM(2.0, 2.0))
save(N, "NTC_Disc_D10mm_T4.5mm_P5.1mm_Vishay_SL10",
     "Vishay/Ametherm SL105R004 inrush NTC, disc D 10 mm max, T 4.5 mm max, lead spacing 5.1 mm, lead 0.5 mm")

# --- J1: two Cliff FCR7350 4 mm sockets ---------------------------------------------------------------------
R = load("Connector", "Banana_Cliff_FCR7350R_S16N-PC_Horizontal")
B = load("Connector", "Banana_Cliff_FCR7350B_S16N-PC_Horizontal")
# socket axis direction: from the large pad towards the front (courtyard extent); offset perpendicular to it
bb = R.GetCourtyard(pcbnew.F_CrtYd).BBox()
horizontal_axis = bb.GetWidth() > bb.GetHeight()
off = pcbnew.VECTOR2I_MM(0, 19.05) if horizontal_axis else pcbnew.VECTOR2I_MM(19.05, 0)
J = pcbnew.FOOTPRINT(None)
EDGE_X = pcbnew.FromMM(-13.5)      # board edge relative to the main pin (socket front at the edge)


def keep(item):
    # silkscreen beyond the board edge is dropped (the fab clips it anyway)
    if item.GetLayer() != pcbnew.F_SilkS:
        return True
    bb = item.GetBoundingBox()
    return bb.GetLeft() >= EDGE_X + pcbnew.FromMM(0.3)


def peg(q):
    # the four retention pegs are metal: plated 1.2 mm holes so they can be soldered for strength
    if q.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
        q.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        q.SetLayerSet(pcbnew.PAD.PTHMask())
        q.SetSize(pcbnew.VECTOR2I_MM(2.0, 2.0))
    return q


for item in list(R.GraphicalItems()):
    if keep(item):
        J.Add(item.Duplicate())
for q in R.Pads():
    n = peg(q.Duplicate())
    if n.GetNumber() == "1":
        n.SetNumber("2")          # red socket = AC_L = J1 pin 2
    J.Add(n)
for item in list(B.GraphicalItems()):
    n = item.Duplicate()
    n.Move(off)
    if keep(n):
        J.Add(n)
for q in B.Pads():
    n = peg(q.Duplicate())
    n.Move(off)
    J.Add(n)                       # black socket keeps pad 1 = AC_N
for z in R.Zones():
    J.Add(z.Duplicate())
J.SetAttributes(pcbnew.FP_THROUGH_HOLE)
save(J, "Banana_2x_Cliff_FCR7350_S16N-PC",
     "Two Cliff FCR7350 4 mm shrouded safety sockets, PCB mount, right angle; red FCR7350R = pad 2, black FCR7350B = pad 1; "
     "19.05 mm apart")

# --- exposed-pad packages with thermal vias of 0.3 mm drill (the library uses 0.2 mm) -------------------
for lib, name in (("Package_SO", "SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm_ThermalVias"),
                  ("Package_SO", "MSOP-8-1EP_3x3mm_P0.65mm_EP1.68x1.88mm_ThermalVias")):
    F = load(lib, name)
    for q in F.Pads():
        if q.GetDrillSize().x and q.GetDrillSize().x < pcbnew.FromMM(0.3):
            q.SetDrillSize(pcbnew.VECTOR2I_MM(0.3, 0.3))
            q.SetSize(pcbnew.VECTOR2I_MM(0.6, 0.6))
    save(F, name + "_Drill0.3", F.GetLibDescription() + "; thermal vias 0.3 mm drill (standard PCB process)")

# --- solder-feed hole in the exposed pads (hand soldering from the bottom with an iron) ----------------
for name in ("SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm_ThermalVias_Drill0.3",
             "MSOP-8-1EP_3x3mm_P0.65mm_EP1.68x1.88mm_ThermalVias_Drill0.3"):
    F = pcbnew.FootprintLoad(PFP, name)
    ep = [q for q in F.Pads() if q.GetNumber() == "9" and q.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
    c = ep[0].GetPosition()
    for q in list(F.Pads()):   # thermal vias too close to the feed hole (hole-to-hole < 0.3 mm) are removed
        if q.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
            d = ((q.GetPosition().x - c.x) ** 2 + (q.GetPosition().y - c.y) ** 2) ** 0.5
            if d < pcbnew.FromMM(0.4 + 0.15 + 0.3):
                F.Remove(q)
    h = pcbnew.PAD(F)
    h.SetNumber("9"); h.SetAttribute(pcbnew.PAD_ATTRIB_PTH); h.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    h.SetSize(pcbnew.VECTOR2I_MM(1.3, 1.3)); h.SetDrillSize(pcbnew.VECTOR2I_MM(0.8, 0.8))
    h.SetLayerSet(pcbnew.PAD.PTHMask())
    h.SetPosition(c)
    F.Add(h)
    save(F, name.replace("_Drill0.3", "_Drill0.3_Feed0.8"), F.GetLibDescription() + "; 0.8 mm solder-feed hole in the exposed pad")

# --- test point: separate signal and GND loops (Keystone 5000 red / 5001 black), 7.62 mm apart -------------
T = pcbnew.FOOTPRINT(None)
K = load("TestPoint", "TestPoint_Keystone_5005-5009_Compact")
for num, dx in (("1", 0.0), ("2", 10.16)):
    for item in list(K.GraphicalItems()):
        if item.GetLayer() in (pcbnew.F_SilkS, pcbnew.F_CrtYd, pcbnew.F_Fab):
            n = item.Duplicate(); n.Move(pcbnew.VECTOR2I_MM(dx, 0)); T.Add(n)
    for q in K.Pads():
        n = q.Duplicate(); n.SetNumber(num); n.Move(pcbnew.VECTOR2I_MM(dx, 0)); T.Add(n)
T.SetAttributes(pcbnew.FP_THROUGH_HOLE)
save(T, "TestPoint_2x_Keystone_5005_5006_P10.16mm",
     "Two Keystone compact test loops: pad 1 signal (5005 red), pad 2 GND (5006 black), 10.16 mm apart")

# --- M3 hole between the AC sockets: courtyard = M3 pan head (5.5 mm) + 0.15 mm, to fit the 7 mm gap -------------
M = load("MountingHole", "MountingHole_3.2mm_M3_DIN965")
for item in list(M.GraphicalItems()):
    if item.GetLayer() in (pcbnew.F_CrtYd, pcbnew.B_CrtYd) and item.GetShape() == pcbnew.SHAPE_T_CIRCLE:
        c = item.GetCenter()
        item.SetEnd(pcbnew.VECTOR2I(c.x + pcbnew.FromMM(2.9), c.y))
save(M, "MountingHole_3.2mm_M3_Head5.5", "M3 mounting hole, courtyard for a 5.5 mm screw head")
