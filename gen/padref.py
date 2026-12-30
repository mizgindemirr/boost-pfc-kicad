"""Resolve wiring points given as pad references: "Q1.2" = centre of pad 2 of Q1; "F1.1#1" = second pad
numbered 1 (pads of one number sorted by y, then x). Plain (x, y) tuples pass through. Coordinates are mm
from the board's top-left corner (board origin OX, OY on the sheet)."""
import pcbnew

OX, OY = 50.0, 50.0


def pad_table(board):
    t = {}
    for f in board.GetFootprints():
        for p in f.Pads():
            if not p.GetNumber():
                continue
            pos = p.GetPosition()
            t.setdefault(f.GetReference() + "." + p.GetNumber(), []).append(
                (round(pcbnew.ToMM(pos.x) - OX, 4), round(pcbnew.ToMM(pos.y) - OY, 4)))
    for k in t:
        t[k].sort(key=lambda q: (q[1], q[0]))
    return t


def resolve(pt, table):
    if isinstance(pt, str):
        ref, _, k = pt.partition("#")
        return table[ref][int(k) if k else 0]
    return pt


def resolve_path(pts, table):
    return [resolve(p, table) for p in pts]
