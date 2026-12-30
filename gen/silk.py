"""Silkscreen of the FP board: place every reference designator where it does not cover a pad or another
reference (greedy, around the courtyard), and add the labels (connectors, test points, fuse, title, warning).
Run after route.py with KiCad's python:  gen\\silk.py
"""
import os
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(HERE), "pfc_fp.kicad_pcb")
OX, OY, W, H = 50.0, 50.0, 100.0, 95.0
b = pcbnew.LoadBoard(P)


def mm(x, y):
    return pcbnew.VECTOR2I_MM(OX + x, OY + y)


# remove labels of an earlier run
for d in list(b.GetDrawings()):
    if d.GetClass() == "PCB_TEXT" and d.GetLayer() == pcbnew.F_SilkS:
        b.Remove(d)

# obstacles: pads (+0.25 mm), board outside, holes
pads = []
for f in b.GetFootprints():
    for p in f.Pads():
        bb = p.GetBoundingBox()
        bb.Inflate(pcbnew.FromMM(0.25))
        pads.append(bb)
board = pcbnew.BOX2I(mm(0.6, 0.6), pcbnew.VECTOR2L(pcbnew.FromMM(W - 1.2), pcbnew.FromMM(H - 1.2)))
placed = []


def free(bb):
    if not board.Contains(bb.GetOrigin()) or not board.Contains(bb.GetEnd()):
        return False
    return not any(bb.Intersects(o) for o in pads + placed)


def text(s, x, y, size=1.0, angle=0, check=True):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s)
    t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I_MM(size, size))
    t.SetTextThickness(pcbnew.FromMM(0.18 if size < 1.1 else 0.2))
    t.SetTextAngleDegrees(angle)
    t.SetPosition(mm(x, y))
    bb = t.GetBoundingBox()
    if check and not free(bb):
        print("label overlaps:", s)
    placed.append(bb)
    b.Add(t)


# ---- labels (text at least 1.0 mm high, 0.18 mm stroke) ----
text("L", 16.5, 16.4, 1.2)
text("N", 16.5, 20.6, 1.2)
text("AC IN 30 V~", 13.5, 37.0, 1.0)
text("T1.6A 5x20", 27.0, 1.7, 1.0)
text("+60V", 86.3, 62.5, 1.0)
text("GND", 86.3, 57.5, 1.0)
text("BUS 60V", 84.5, 53.6, 1.0)
text("LOAD 180R", 94.3, 53.6, 1.0)
for i, s_ in enumerate(("GND", "TP1", "TP2", "TP3", "PWM", "GND")):
    text(s_, 8.0, 67.65 + 2.54 * i, 1.0)
text("NUCLEO", 12.0, 64.4, 1.0)
tp = {"TP1": "TP1 iL", "TP2": "TP2 vbr", "TP3": "TP3 vo", "TP4": "TP4 vGS", "TP5": "TP5 vDS", "TP6": "TP6 PWM",
      "TP7": "TP7 12V", "TP8": "3V3"}
for f in b.GetFootprints():
    r = f.GetReference()
    if r in tp:
        f.Reference().SetVisible(False)
        pd = {p.GetNumber(): p.GetPosition() for p in f.Pads()}
        for num, s_ in (("1", tp[r]), ("2", "GND")):
            x = pcbnew.ToMM(pd[num].x) - OX
            y = pcbnew.ToMM(pd[num].y) - OY
            if r == "TP8":           # vertical pair at the left edge: labels to the right, rotated
                text(s_ if num == "2" else "TP8 3V3", x + 2.8, y, 1.0, 90)
            else:
                text(s_, x, y + (2.4 if r == "TP4" else -2.4), 1.0)
for s_, y, size in (("ELK334E FP", 40.6, 1.2), ("Boost PFC", 42.5, 1.0), ("30V~ > 60V 20W", 44.4, 1.0),
                    ("M. Demir", 46.9, 1.0), ("F. Sahin", 48.8, 1.0), ("ITU 2026", 50.7, 1.0)):
    text(s_, 13.5, y, size)
text("Keep the load", 13.9, 54.8, 1.0)
text("connected!", 13.9, 56.7, 1.0)

# ---- reference designators ----
fps = sorted(b.GetFootprints(), key=lambda f: -f.GetBoundingBox(False).GetArea())
moved, inside = 0, []
for f in fps:
    ref = f.Reference()
    if f.GetReference().startswith("H"):
        ref.SetVisible(False)
        continue
    ref.SetLayer(pcbnew.F_SilkS)
    cy = f.GetCourtyard(pcbnew.F_CrtYd)
    cb = cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False)
    cx, cyy = cb.GetCenter().x, cb.GetCenter().y
    hw, hh = cb.GetWidth() // 2, cb.GetHeight() // 2
    done = False
    for size in (1.0,):
        ref.SetTextSize(pcbnew.VECTOR2I_MM(size, size))
        ref.SetTextThickness(pcbnew.FromMM(0.18))
        g = pcbnew.FromMM(size * 0.75)
        for ang in (0, 90):
            ref.SetTextAngleDegrees(ang)
            cands = [(cx, cyy - hh - g), (cx, cyy + hh + g), (cx - hw - g * 2, cyy), (cx + hw + g * 2, cyy)]
            for k in (-1, 1):
                cands += [(cx + k * hw // 2, cyy - hh - g), (cx + k * hw // 2, cyy + hh + g),
                          (cx - hw - g * 2, cyy + k * hh // 2), (cx + hw + g * 2, cyy + k * hh // 2),
                          (cx + k * (hw + g * 2), cyy - hh - g), (cx + k * (hw + g * 2), cyy + hh + g)]
            cands += [(cx, cyy - hh - 3 * g), (cx, cyy + hh + 3 * g)]
            for px, py in cands:
                ref.SetPosition(pcbnew.VECTOR2I(int(px), int(py)))
                bb = ref.GetBoundingBox()
                if free(bb):
                    placed.append(bb)
                    done = True
                    break
            if done:
                break
        if done:
            break
    if not done:
        inside.append(f.GetReference())
        ref.SetTextSize(pcbnew.VECTOR2I_MM(1.0, 1.0))
        ref.SetTextAngleDegrees(0)
        ref.SetPosition(pcbnew.VECTOR2I(int(cx), int(cyy)))
    moved += 1
# hand-placed references where the search found no free spot or covers another part's outline
MANUAL = {"CD1": (66.3, 38.8, 90), "RGS": (68.4, 39.9, 90), "COCP": (18.3, 59.2, 0), "C6": (70.0, 76.3, 0),
          "RLDO": (88.2, 71.3, 0), "DPC": (96.5, 23.3, 0), "CLDO": (82.6, 56.4, 0), "C9": (73.9, 72.7, 0)}
for f in b.GetFootprints():
    if f.GetReference() in MANUAL:
        x, y, a = MANUAL[f.GetReference()]
        r = f.Reference()
        r.SetTextSize(pcbnew.VECTOR2I_MM(1.0, 1.0)); r.SetTextThickness(pcbnew.FromMM(0.18))
        r.SetTextAngleDegrees(a); r.SetPosition(mm(x, y))
        if f.GetReference() in inside:
            inside.remove(f.GetReference())
print("references placed", moved, "; not free (left at the part centre):", inside)

b.Save(P)
