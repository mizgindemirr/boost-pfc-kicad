"""Draw the FP schematic with wires (functional blocks, as the TP figures), from the parts and nets of parts.py.
Coordinates in grid units g = 2.54 mm. Labels only between blocks; GND, +3V3 and +12V (= VDD12) as power symbols.
usage: <python> draw_sch.py  -> ../pfc_fp.kicad_sch
"""
import os, sys, uuid, math
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kisym
from parts import PARTS

OUT = os.path.dirname(HERE)
PROJ = "pfc_fp"
CUSTOM = os.path.join(OUT, PROJ + ".kicad_sym")
ROOT = str(uuid.uuid5(uuid.NAMESPACE_URL, "pfc_fp-root"))
G = 2.54
_n = [0]


def uid():
    _n[0] += 1
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"pfc_fp-draw-{_n[0]}"))


def f(v):
    return f"{v * G:.3f}".rstrip("0").rstrip(".")


PART = {(p[1], p[3]): p for p in PARTS}
TREE = {}


def tree(lib_id):
    if lib_id not in TREE:
        lib, name = lib_id.split(":")
        TREE[lib_id] = kisym.get(CUSTOM if lib == PROJ else lib, name)
    return TREE[lib_id]


def rot(x, y, a):
    sx, sy = x / G, -y / G
    c, s = round(math.cos(math.radians(a))), round(math.sin(math.radians(a)))
    return sx * c + sy * s, -sx * s + sy * c


PLACE = {}          # (ref, unit) -> (x, y, angle, ref_at, val_at)
WIRES, LABELS, POWER, TEXTS = [], [], [], []


OPT = {}


def place(ref, x, y, a=0, unit=1, ref_at=None, val_at=None, rj=False, hv=False):
    PLACE[(ref, unit)] = (x, y, a, ref_at, val_at)
    OPT[(ref, unit)] = (rj, hv)


def P(ref, pin, unit=None):
    if unit is None:
        unit = next(u for (r, u) in PLACE if r == ref and pin in kisym.pins(tree(PART[(r, u)][2]))
                    and kisym.pins(tree(PART[(r, u)][2]))[pin][5] in (0, u) and pin in PART[(r, u)][6])
    x, y, a, _, _ = PLACE[(ref, unit)]
    px, py = kisym.pins(tree(PART[(ref, unit)][2]))[pin][:2]
    dx, dy = rot(px, py, a)
    return (round(x + dx, 3), round(y + dy, 3))


def pt(p):
    return P(*p) if isinstance(p[0], str) else p


def wire(*pts):
    pts = [pt(p) for p in pts]
    for a, b in zip(pts, pts[1:]):
        assert a[0] == b[0] or a[1] == b[1], ("non-orthogonal", a, b)
        if a != b:
            WIRES.append((a, b))


def label(p, net, a=0):
    LABELS.append((pt(p), net, a))


def pwr(p, kind, a=0):
    POWER.append((pt(p), kind, a))


def text(x, y, s, size=2.5):
    TEXTS.append((x, y, s, size))


# =====================================================================================================
# 1  POWER STAGE
text(12, 13, "1  Power stage (a1)", 3)
place("J1", 12, 31, 180, ref_at=(11, 28.6), val_at=(9, 33.6))
place("F1", 22, 30, 90, ref_at=(22, 28), val_at=(22, 32.5))
place("NTC1", 28, 30, 90, ref_at=(28, 27.6), val_at=(28, 32.5))
for r, x, y in (("D1", 34, 26.5), ("D3", 34, 33.5), ("D2", 40, 26.5), ("D4", 40, 33.5)):
    place(r, x, y, 270, ref_at=(x - 1.8, y), val_at=(x - 1.8, y + 1), hv=True)
text(30.5, 40.6, "D1-D4: MBRS1100 Schottky bridge", 1.3)
place("CHF", 46, 30.5, 0, ref_at=(47.2, 30), val_at=(47.2, 31.3))
place("RSH", 50, 39.5, 0, ref_at=(51.2, 39), val_at=(51.2, 40.2))
place("L1", 55.5, 24, 90, ref_at=(55.5, 22.2), val_at=(55.5, 26))
place("Q1", 59, 28, 0, ref_at=(61.6, 27.6), val_at=(61.6, 29.6))
place("DB", 63.5, 24, 180, ref_at=(63.5, 22.6), val_at=(63.5, 26))
place("DPC", 56, 18, 180, ref_at=(56, 16.6), val_at=(56, 20))
place("CO", 70, 30.5, 0, ref_at=(71.2, 30), val_at=(71.2, 31.3))
place("J2", 88, 33, 0, ref_at=(89, 31), val_at=(89, 35.5))
place("CSN", 78, 30.5, 0, ref_at=(79.2, 30), val_at=(79.2, 31.3))
place("#FLG01", 56, 42, 0)
place("#FLG02", 80, 24, 0)
# AC side
wire(("J1", "2"), (20.5, 30)); wire(("F1", "2"), ("NTC1", "1"))
wire(("J1", "1"), (17, 31), (17, 34)); label((17, 34), "AC_N", 270)
wire(("NTC1", "2"), (34, 30)); wire(("D1", "2"), (34, 30)); wire((34, 30), ("D3", "1"))
wire(("D2", "2"), (40, 30)); wire((40, 30), ("D4", "1")); wire((40, 30), (42, 30)); label((42, 30), "AC_N", 0)
# VBR rail (y = 24)
wire((32, 24), (34, 24), (40, 24), (44, 24), (46, 24), ("L1", "1"))
label((32, 24), "VBR", 180)
wire(("D1", "1"), (34, 24)); wire(("D2", "1"), (40, 24)); wire((46, 24), ("CHF", "1"))
wire((44, 24), (44, 18), ("DPC", "2"))
# ISH rail (y = 37)
wire((32, 37), (34, 37), (40, 37), (46, 37), (50, 37), ("RSH", "1"))
label((32, 37), "ISH", 180)
wire(("D3", "2"), (34, 37)); wire(("D4", "2"), (40, 37)); wire(("CHF", "2"), (46, 37))
# switch node, MOSFET, boost diode, output
wire(("L1", "2"), (60, 24), ("DB", "2")); wire((60, 24), ("Q1", "2"))
wire((60, 24), (60, 22)); label((60, 22), "SW", 0)
wire(("Q1", "1"), (55, 28)); label((55, 28), "G", 180)
wire(("DB", "1"), (68, 24), (70, 24), (78, 24), (80, 24), (82, 24), (84, 24)); label((84, 24), "VO", 0)
wire(("DPC", "1"), (68, 18), (68, 24)); wire((70, 24), ("CO", "1"))
wire((82, 24), (82, 33), ("J2", "1")); wire((78, 24), ("CSN", "1"))
# GND rail (y = 42)
wire(("RSH", "2"), (50, 42), (56, 42), (60, 42), (70, 42), (78, 42), (84, 42))
wire(("Q1", "3"), (60, 42)); wire(("CO", "2"), (70, 42)); wire(("J2", "2"), (84, 34), (84, 42)); wire(("CSN", "2"), (78, 42))
pwr((50, 42), "GND")

# =====================================================================================================
# 2  SENSING
text(96, 13, "2  Sensing (e1): TP1 current amplifier and clamp, TP2 / TP3 dividers", 3)
place("U4", 120, 25, 0, ref_at=(121.5, 20.9), val_at=(121.5, 22.1))
place("RC", 114, 25.5, 0, ref_at=(112.8, 25), val_at=(112.8, 26.2), rj=True)
place("RIN", 111.5, 31, 270, ref_at=(111.5, 29.4), val_at=(111.5, 32.8))
place("DCL", 116, 34.5, 270, ref_at=(118.2, 34), val_at=(118.2, 35.2))
place("RF", 121.5, 33, 270, ref_at=(121.5, 31.4), val_at=(121.5, 34.8))
place("RFLT", 130.5, 25, 90, ref_at=(130.5, 23.4), val_at=(130.5, 26.8))
place("CFLT", 134, 27.5, 0, ref_at=(135.2, 27), val_at=(135.2, 28.2))
wire(("U4", "3"), ("RC", "1")); pwr(("RC", "2"), "GND")
wire(("U4", "4"), (116, 26), (116, 31)); wire(("RIN", "1"), (116, 31)); wire((116, 31), ("DCL", "3"))
wire(("RIN", "2"), (108, 31)); label((108, 31), "ISH", 180)
pwr(("DCL", "1"), "GND")
wire((116, 31), (118, 31), (118, 33), ("RF", "2"))
wire(("RF", "1"), (126, 33), (126, 25))
wire(("U4", "1"), (126, 25), ("RFLT", "1")); wire((126, 25), (126, 21)); label((126, 21), "AOUT", 90)
wire(("RFLT", "2"), (134, 25), (136, 25)); wire((134, 25), ("CFLT", "1")); label((136, 25), "TP1", 0)
pwr(("CFLT", "2"), "GND")
pwr(("U4", "6"), "+3V3"); pwr(("U4", "2"), "GND")
wire(("U4", "5"), (120, 29), (124, 29)); pwr((124, 29), "+3V3")
# dividers
place("R2A", 142, 20, 0, ref_at=(143.2, 19.5), val_at=(143.2, 20.7))
place("R2B", 142, 27, 0, ref_at=(140.8, 26.5), val_at=(140.8, 27.7), rj=True)
place("C2", 145, 25.5, 0, ref_at=(146.2, 25), val_at=(146.2, 26.2))
wire(("R2A", "1"), (142, 17)); label((142, 17), "VBR", 90)
wire(("R2A", "2"), (142, 23.5), ("R2B", "1")); wire((142, 23.5), (145, 23.5), (148, 23.5)); wire((145, 23.5), ("C2", "1"))
label((148, 23.5), "TP2", 0); pwr(("R2B", "2"), "GND"); pwr(("C2", "2"), "GND")
place("R3A", 154, 20, 0, ref_at=(155.2, 19.5), val_at=(155.2, 20.7))
place("R3B", 154, 27, 0, ref_at=(152.8, 26.5), val_at=(152.8, 27.7), rj=True)
place("C3", 157, 25.5, 0, ref_at=(158.2, 25), val_at=(158.2, 26.2))
wire(("R3A", "1"), (154, 17)); label((154, 17), "VO", 90)
wire(("R3A", "2"), (154, 23.5), ("R3B", "1")); wire((154, 23.5), (157, 23.5), (160, 23.5)); wire((157, 23.5), ("C3", "1"))
label((160, 23.5), "TP3", 0); pwr(("R3B", "2"), "GND"); pwr(("C3", "2"), "GND")

# =====================================================================================================
# 3  OVER-CURRENT PROTECTION AND GATE LOGIC
text(96, 50, "3  Over-current protection and gate logic (e3): cycle-by-cycle latch, AND of PWM, latch, OVP and UVLO", 3)
place("ROCP", 104.5, 61, 90, ref_at=(104.5, 58.3), val_at=(104.5, 59.6))
place("COCP", 108, 63.5, 0, ref_at=(106.8, 63), val_at=(106.8, 64.2), rj=True)
place("RR1", 106.5, 69, 90, ref_at=(106.5, 70.6), val_at=(106.5, 71.8))
place("RR2", 110, 71.5, 0, ref_at=(111.2, 71), val_at=(111.2, 72.2))
place("U5", 115, 62, 0, ref_at=(118.5, 57.5), val_at=(121.5, 64.4))
wire(("ROCP", "1"), (101, 61)); label((101, 61), "AOUT", 180)
wire(("ROCP", "2"), (108, 61), ("U5", "2")); wire((108, 61), ("COCP", "1")); pwr(("COCP", "2"), "GND")
wire(("U5", "3"), (110, 63), (110, 69)); wire(("RR1", "2"), (110, 69), ("RR2", "1"))
pwr(("RR1", "1"), "+3V3"); pwr(("RR2", "2"), "GND")
pwr(("U5", "1"), "+3V3")
wire(("U5", "5"), (116, 57)); pwr((116, 57), "GND", 180)
wire(("U5", "6"), (115, 66), (114, 66)); wire(("U5", "4"), (114, 66)); pwr((114, 66), "GND")
place("U7", 138, 61, 0, unit=1, ref_at=(140, 56.6), val_at=(140, 65.4))
wire(("U5", "8"), (120, 61), (120, 67), (138, 67), ("U7", "1", 1))
wire(("U7", "3", 1), (132, 61)); label((132, 61), "PWM_MCU", 180)
wire(("U7", "2", 1), (134, 60), (134, 57)); pwr((134, 57), "+3V3")
wire(("U7", "4", 1), (138, 57)); pwr((138, 57), "+3V3")
place("U8", 152, 61, 0, unit=2, ref_at=(152, 58), val_at=(152, 64.2))
place("U8", 152, 72, 0, unit=1, ref_at=(152, 69), val_at=(152, 75.2))
wire(("U7", "5", 1), ("U8", "3", 2))
wire(("U8", "4", 2), (147, 61), (147, 65)); label((147, 65), "PWM_MCU", 270)
wire(("U8", "12", 1), (157, 72), (157, 67), (148, 67), (148, 62), ("U8", "5", 2))
wire(("U8", "6", 2), (158, 61)); label((158, 61), "PWM_GATE", 0)
wire(("U8", "1", 1), (145, 71)); label((145, 71), "OVP_OK", 180)
wire(("U8", "2", 1), (145, 72)); label((145, 72), "UVLO_OK", 180)
wire(("U8", "13", 1), (148, 73), (148, 76)); pwr((148, 76), "+3V3", 180)
# unused halves and supply units
place("U7", 172, 61, 0, unit=2, ref_at=(174, 56.6), val_at=(174, 65.4))
wire(("U7", "12", 2), (167, 60), (167, 61), (167, 62)); wire(("U7", "11", 2), (167, 61)); pwr((167, 62), "GND")
wire(("U7", "10", 2), (172, 57)); pwr((172, 57), "+3V3")
wire(("U7", "13", 2), (172, 65)); pwr((172, 65), "+3V3", 180)
place("U8", 186, 61, 0, unit=3, ref_at=(186, 58), val_at=(186, 64.2))
wire(("U8", "9", 3), (181, 60), (181, 61), (181, 62), (181, 63)); wire(("U8", "10", 3), (181, 61)); wire(("U8", "11", 3), (181, 62))
pwr((181, 63), "GND")
place("U7", 198, 61, 0, unit=3, ref_at=(199.5, 60.5), val_at=(199.5, 61.7))
pwr(("U7", "14", 3), "+3V3"); pwr(("U7", "7", 3), "GND")
place("U8", 206, 61, 0, unit=4, ref_at=(207.5, 60.5), val_at=(207.5, 61.7))
pwr(("U8", "14", 4), "+3V3"); pwr(("U8", "7", 4), "GND")

# =====================================================================================================
# 4  OVP AND UVLO
text(96, 79, "4  Over-voltage (68 V) and under-voltage (10.7 V) comparators (e3)", 3)
place("U6", 125, 92, 0, ref_at=(126, 88), val_at=(126, 96.2))
place("RH1", 118, 88.5, 0, ref_at=(119.2, 88), val_at=(119.2, 89.2))
place("RH2", 118, 93.5, 0, ref_at=(116.8, 93), val_at=(116.8, 94.2), rj=True)
place("RHF", 123, 83, 90, ref_at=(123, 81.4), val_at=(123, 84.8))
wire((116, 91), (118, 91), ("U6", "3")); wire(("RH1", "2"), (118, 91)); wire((118, 91), ("RH2", "1"))
pwr(("RH1", "1"), "+3V3"); pwr(("RH2", "2"), "GND")
wire((116, 91), (116, 83), ("RHF", "1")); wire(("RHF", "2"), (130, 83), (130, 92))
wire(("U6", "1"), (130, 92), (133, 92)); label((133, 92), "OVP_OK", 0)
wire(("U6", "4"), (121, 93), (121, 97)); label((121, 97), "TP3", 270)
pwr(("U6", "5"), "+3V3"); pwr(("U6", "2"), "GND")
place("U9", 155, 92, 0, ref_at=(156, 88), val_at=(156, 96.2))
place("RU1", 148, 88.5, 0, ref_at=(149.2, 88), val_at=(149.2, 89.2))
place("RU2", 148, 93.5, 0, ref_at=(146.8, 93), val_at=(146.8, 94.2), rj=True)
place("RUF", 153, 83, 90, ref_at=(153, 81.4), val_at=(153, 84.8))
place("RV1", 147.5, 98, 90, ref_at=(147.5, 99.5), val_at=(147.5, 100.7))
place("RV2", 151, 100.5, 0, ref_at=(152.2, 100), val_at=(152.2, 101.2))
wire((146, 91), (148, 91), ("U9", "3")); wire(("RU1", "2"), (148, 91)); wire((148, 91), ("RU2", "1"))
pwr(("RU1", "1"), "+12V"); pwr(("RU2", "2"), "GND")
wire((146, 91), (146, 83), ("RUF", "1")); wire(("RUF", "2"), (160, 83), (160, 92))
wire(("U9", "1"), (160, 92), (163, 92)); label((163, 92), "UVLO_OK", 0)
wire(("U9", "4"), (151, 93), (151, 98)); wire(("RV1", "2"), (151, 98)); wire((151, 98), ("RV2", "1"))
pwr(("RV1", "1"), "+3V3"); pwr(("RV2", "2"), "GND")
pwr(("U9", "5"), "+3V3"); pwr(("U9", "2"), "GND")

# =====================================================================================================
# 5  GATE DRIVE
text(178, 79, "5  Gate drive (e2)", 3)
place("U1", 195, 95, 0, ref_at=(196, 88.6), val_at=(196, 102.4))
place("RG", 202.5, 94, 90, ref_at=(202.5, 92.4), val_at=(202.5, 95.8))
place("RGS", 206, 96.5, 0, ref_at=(207.2, 96), val_at=(207.2, 97.2))
wire(("U1", "2"), (188, 94)); label((188, 94), "PWM_GATE", 180)
wire(("U1", "4"), (189, 96), (189, 98)); pwr((189, 98), "GND")
wire(("U1", "3"), (194, 101), (195, 101), (196, 101)); wire(("U1", "9"), (196, 101)); pwr((195, 101), "GND")
pwr(("U1", "6"), "+12V")
wire(("U1", "7"), ("RG", "1")); wire(("RG", "2"), (206, 94), (208, 94)); wire((206, 94), ("RGS", "1"))
label((208, 94), "G", 0); pwr(("RGS", "2"), "GND")

# =====================================================================================================
# 6  SUPPLIES
text(173, 113, "6  Supplies from the output bus (e2)", 3)
place("U2", 187, 125, 0, ref_at=(188, 120.4), val_at=(188, 129.6))
place("RA1", 198, 125.5, 0, ref_at=(199.2, 125), val_at=(199.2, 126.2))
place("RA2", 198, 131.5, 0, ref_at=(199.2, 131), val_at=(199.2, 132.2))
wire(("U2", "8"), (181, 124), (179, 124)); wire(("U2", "5"), (181, 125), (181, 124)); label((179, 124), "VIN_LDO", 90)
place("RLDO", 176, 124, 90, ref_at=(176, 122.6), val_at=(176, 125.9))
_a, _b = P("RLDO", "1"), P("RLDO", "2")
_near, _far = (_a, _b) if _a[0] > _b[0] else (_b, _a)
wire(_near, (179, 124)); wire(_far, (_far[0] - 1, 124)); label((_far[0] - 1, 124), "VO", 180)
place("#FLG03", _near[0], 124, 0)
pwr(("U2", "4"), "GND")
wire(("U2", "1"), (195, 124), ("RA1", "1")); pwr((195, 124), "+12V")
wire(("U2", "2"), (193, 125), (193, 129), (198, 129)); wire(("RA1", "2"), (198, 129), ("RA2", "1")); pwr(("RA2", "2"), "GND")
place("U3", 210, 125, 0, ref_at=(211, 121), val_at=(211, 130.8))
wire(("U3", "1"), (205, 124), (204, 124)); wire(("U3", "3"), (205, 125), (205, 124)); pwr((204, 124), "+12V")
pwr(("U3", "2"), "GND")
wire(("U3", "5"), (216, 124)); pwr((216, 124), "+3V3")

# =====================================================================================================
# 7  DECOUPLING
text(96, 108, "7  Decoupling and bulk capacitors (next to each part on the board)", 3)
x = 100
for r in ("C4", "C5", "C6", "C7", "C8", "C9", "C3O"):
    place(r, x, 118, 0, ref_at=(x + 1.2, 117.5), val_at=(x + 1.2, 118.7)); pwr((r, "1"), "+3V3"); pwr((r, "2"), "GND"); x += 6
for r in ("CD1", "CD2", "CLDO", "C3I"):
    place(r, x, 118, 0, ref_at=(x + 1.2, 117.5), val_at=(x + 1.2, 118.7)); pwr((r, "1"), "+12V"); pwr((r, "2"), "GND"); x += 6
place("CIN", x, 118, 0, ref_at=(x + 1.2, 117.5), val_at=(x + 1.2, 118.7))
wire(("CIN", "1"), (x, 115)); label((x, 115), "VIN_LDO", 90); pwr(("CIN", "2"), "GND")

# =====================================================================================================
# 8  CONNECTORS, TEST POINTS, HOLES
text(12, 50, "8  Controller connector (Nucleo), test points with ground pins, mounting holes", 3)
place("J3", 22, 62, 0, ref_at=(22, 58.6), val_at=(22, 67))
wire(("J3", "1"), (18, 60), (18, 58)); pwr((18, 58), "GND", 180)
for pin, net in (("2", "TP1"), ("3", "TP2"), ("4", "TP3")):
    wire(("J3", pin), (15, P("J3", pin)[1])); label((15, P("J3", pin)[1]), net, 180)
_y5 = P("J3", "5")[1]
place("RPWM", 16.5, _y5, 90, ref_at=(16.5, _y5 + 1.3), val_at=(16.5, _y5 + 2.4))
if P("RPWM", "1")[0] < P("RPWM", "2")[0]:      # pin 1 (PWM_J3) must face J3
    place("RPWM", 16.5, _y5, 270, ref_at=(16.5, _y5 + 1.3), val_at=(16.5, _y5 + 2.4))
_near, _far = P("RPWM", "1"), P("RPWM", "2")
wire(("J3", "5"), _near); wire(_far, (_far[0] - 1, _y5)); label((_far[0] - 1, _y5), "PWM_MCU", 180)
wire(("J3", "6"), (18, 65), (18, 67)); pwr((18, 67), "GND")
place("RPD", 30, 63.5, 0, ref_at=(31.2, 63), val_at=(31.2, 64.2))
wire(("RPD", "1"), (30, 60)); label((30, 60), "PWM_MCU", 90); pwr(("RPD", "2"), "GND")
for i, (r, net) in enumerate((("TP1", "TP1"), ("TP2", "TP2"), ("TP3", "TP3"), ("TP4", "G"), ("TP5", "SW"), ("TP6", "PWM_GATE"),
                              ("TP7", "+12V"), ("TP8", "+3V3"))):
    x, y = 46 + (i % 3) * 14, 60 + (i // 3) * 8
    place(r, x, y, 0, ref_at=(x + 1, y - 1.6), val_at=(x + 1, y + 2.8))
    if i < 3:   # series 1 k between the signal and its test loop
        rt = "RT%d" % (i + 1)
        place(rt, x - 7.5, y, 90, ref_at=(x - 7.5, y - 1.4), val_at=(x - 7.5, y + 1.9))
        pa, pb = P(rt, "1"), P(rt, "2")
        near, far = (pa, pb) if abs(pa[0] - x) < abs(pb[0] - x) else (pb, pa)
        wire((r, "1"), near); wire(far, (far[0] - 1, far[1])); label((far[0] - 1, far[1]), net, 180)
    elif net.startswith("+"):
        wire((r, "1"), (x - 5, y)); pwr((x - 5, y), net)
    else:
        wire((r, "1"), (x - 5, y)); label((x - 5, y), net, 180)
    wire((r, "2"), (x - 3, y + 1), (x - 3, y + 2)); pwr((x - 3, y + 2), "GND")
for i, r in enumerate(("H1", "H2", "H3", "H4", "H5", "H6")):
    place(r, 18 + i * 8, 85, 0, ref_at=(18 + i * 8, 83), val_at=(18 + i * 8, 87.5))
text(12, 90, "FP board of the boost PFC (ELK334E). Values as in the TP report (a1, e1-e3) and sim/e1-e3.asc.", 2)
text(12, 92, "Generated by gen/draw_sch.py from gen/parts.py; ERC and netlist checked against parts.py.", 2)

# =====================================================================================================
# write
lib_symbols, items = {}, []
for kind in ("GND", "+3V3", "+12V"):
    s = list(kisym.get("power", kind)); s[1] = f'"power:{kind}"'; lib_symbols["power:" + kind] = kisym.dump(s)
done = set()
for (ref, unit), (x, y, a, ra, va) in PLACE.items():
    grp, _, lib_id, _, value, fp, nets = PART[(ref, unit)]
    t = tree(lib_id)
    if lib_id not in lib_symbols:
        s = list(t); s[1] = f'"{lib_id}"'; lib_symbols[lib_id] = kisym.dump(s)
    pins = kisym.pins(t)
    upins = {k: v for k, v in pins.items() if v[5] in (0, unit)}
    is_pwr = ref.startswith("#")
    ra = ra or (x + 1.5, y - 2); va = va or (x + 1.5, y + 2)
    fa = a if a in (90, 270) else 0                     # keep the text horizontal on rotated symbols
    rj, hv = OPT[(ref, unit)]
    if a in (90, 270):
        js = ""
    else:                                               # KiCad mirrors the justification of 180-degree symbols
        js = " (justify right)" if (rj != (a == 180)) else " (justify left)"
    props = [f'(property "Reference" "{ref}" (at {f(ra[0])} {f(ra[1])} {fa}) (effects (font (size 1.27 1.27)){js}{" hide" if is_pwr else ""}))',
             f'(property "Value" "{value}" (at {f(va[0])} {f(va[1])} {fa}) (effects (font (size 1.27 1.27)){js}{" hide" if (is_pwr or hv) else ""}))',
             f'(property "Footprint" "{fp}" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) hide))',
             f'(property "Datasheet" "{kisym.prop(t, "Datasheet") or "~"}" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) hide))']
    items.append(f'(symbol (lib_id "{lib_id}") (at {f(x)} {f(y)} {a}) (unit {unit}) (exclude_from_sim no) '
                 f'(in_bom {"no" if (is_pwr or ref.startswith("H")) else "yes"}) (on_board {"no" if is_pwr else "yes"}) (dnp no) (uuid "{uid()}") '
                 + " ".join(props) + " " + " ".join(f'(pin "{k}" (uuid "{uid()}"))' for k in upins) +
                 f' (instances (project "{PROJ}" (path "/{ROOT}" (reference "{ref}") (unit {unit})))))')
    for k, net in nets.items():
        if net == "NC":
            px, py = P(ref, k, unit); items.append(f'(no_connect (at {f(px)} {f(py)}) (uuid "{uid()}"))')
    done.add((ref, unit))
missing = [(p[1], p[3]) for p in PARTS if (p[1], p[3]) not in PLACE]
assert not missing, missing
for i, (p, kind, a) in enumerate(POWER):
    t = kisym.get("power", kind)
    items.append(f'(symbol (lib_id "power:{kind}") (at {f(p[0])} {f(p[1])} {a}) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{uid()}") '
                 f'(property "Reference" "#PWR{i + 1:03d}" (at {f(p[0])} {f(p[1])} 0) (effects (font (size 1.27 1.27)) hide)) '
                 f'(property "Value" "{kind}" (at {f(p[0])} {f(p[1] + ((0.9 if a == 0 else -0.9) if kind == "GND" else (-0.9 if a == 0 else 0.9)))} 0) (effects (font (size 1.27 1.27)))) '
                 f'(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide)) (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide)) '
                 f'(pin "1" (uuid "{uid()}")) (instances (project "{PROJ}" (path "/{ROOT}" (reference "#PWR{i + 1:03d}") (unit 1)))))')
for a, b in WIRES:
    items.append(f'(wire (pts (xy {f(a[0])} {f(a[1])}) (xy {f(b[0])} {f(b[1])})) (stroke (width 0) (type default)) (uuid "{uid()}"))')
for p, net, a in LABELS:
    just = "right" if a in (180, 270) else "left"
    items.append(f'(label "{net}" (at {f(p[0])} {f(p[1])} {a}) (effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid "{uid()}"))')
# junctions where three or more connection points meet
cnt = Counter()
for a, b in WIRES:
    cnt[a] += 1; cnt[b] += 1
for (ref, unit) in PLACE:
    for k in kisym.pins(tree(PART[(ref, unit)][2])):
        if kisym.pins(tree(PART[(ref, unit)][2]))[k][5] in (0, unit):
            p = P(ref, k, unit)
            if cnt[p]: cnt[p] += 1
for p, _, _ in POWER:
    if cnt[p]: cnt[p] += 1
for p, c in cnt.items():
    if c >= 3:
        items.append(f'(junction (at {f(p[0])} {f(p[1])}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))')
for x, y, s, size in TEXTS:
    items.append(f'(text "{s}" (exclude_from_sim no) (at {f(x)} {f(y)} 0) (effects (font (size {size} {size}) (thickness {size / 5:.2f}) bold) (justify left bottom)) (uuid "{uid()}"))')
sch = (f'(kicad_sch (version 20231120) (generator "pfc_fp_draw") (generator_version "1.0") (uuid "{ROOT}") (paper "A2")\n'
       f'(title_block (title "Boost PFC - FP board") (company "ELK334E Term/Final Project"))\n'
       "(lib_symbols\n" + "\n".join(lib_symbols.values()) + "\n)\n" + "\n".join(items) +
       '\n(sheet_instances (path "/" (page "1")))\n)\n')
open(os.path.join(OUT, PROJ + ".kicad_sch"), "w", encoding="utf-8").write(sch)
print("placed", len(PLACE), "units,", len(WIRES), "wires,", len(LABELS), "labels,", len(POWER), "power symbols")
