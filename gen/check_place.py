"""Courtyard overlap / board-edge check of pfc_fp.kicad_pcb (bounding boxes, board coordinates in mm)."""
import os, sys, pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
b = pcbnew.LoadBoard(os.path.join(os.path.dirname(HERE), "pfc_fp.kicad_pcb"))
OX, OY, W, H = 50.0, 50.0, 100.0, 95.0
box = {}
for f in b.GetFootprints():
    cy = f.GetCourtyard(pcbnew.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False)
    box[f.GetReference()] = [pcbnew.ToMM(bb.GetLeft()) - OX, pcbnew.ToMM(bb.GetTop()) - OY,
                             pcbnew.ToMM(bb.GetRight()) - OX, pcbnew.ToMM(bb.GetBottom()) - OY]
refs = sorted(box)
for i, a in enumerate(refs):
    A = box[a]
    if a != "J1" and (A[0] < 0 or A[1] < 0 or A[2] > W or A[3] > H):
        print(f"EDGE {a}: {A[0]:.1f},{A[1]:.1f} .. {A[2]:.1f},{A[3]:.1f}")
    for c in refs[i + 1:]:
        C = box[c]
        ox = min(A[2], C[2]) - max(A[0], C[0]); oy = min(A[3], C[3]) - max(A[1], C[1])
        if ox > 0 and oy > 0:
            print(f"OVL {a} / {c}: {ox:.1f} x {oy:.1f} mm")
if "-v" in sys.argv:
    for r in refs:
        A = box[r]; print(f"{r:6s} {A[0]:6.1f} {A[1]:6.1f} {A[2]:6.1f} {A[3]:6.1f}")
