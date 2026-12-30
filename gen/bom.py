"""Bill of materials of the FP board from parts.py: grouped by value and footprint, with the manufacturer part
numbers of the selected parts. Prices are left to fill in from one distributor on one date (FP item a3).
Run: python gen/bom.py  -> fabrication/pfc_fp_bom.csv
"""
import csv
import os
import sys
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from parts import PARTS  # noqa: E402

# (ref or value key) -> (manufacturer, MPN, note)
MPN = {
    "J1": ("Cliff Electronic", "FCR7350R + FCR7350B", "4 mm shrouded safety sockets, PCB mount (2 pcs: red L, black N)"),
    "F1": ("Schurter", "3101.0045", "FPG4 fuse holder, fingergrip cap; fuse: Littelfuse 0215001.6 T1.6A 5x20 (as TP report)"),
    "NTC1": ("Vishay / Ametherm", "SL105R004", "inrush NTC 5 ohm, 4 A, D 10 mm"),
    "MBRS1100": ("onsemi", "MBRS1100T3G", "Schottky 100 V 1 A, SMB"),
    "CHF": ("WIMA", "MKP2D034701M00KSSD", "0.47 uF 100 V MKP, 5 mm pitch"),
    "RSH": ("Vishay Dale", "WSL2512R1000FEA", "0.1 ohm 1 % 1 W"),
    "L1": ("Bourns", "2300LL-102-V-RC", "1 mH 3.5 A toroid, vertical"),
    "Q1": ("Infineon", "IPP180N10N3 G", "100 V 18 mOhm, TO-220"),
    "DPC": ("onsemi", "MUR460RLG", "600 V 4 A ultrafast, DO-201AD"),
    "CO": ("Nichicon", "UHE2A681MHD", "680 uF 100 V, 18 x 35.5 mm"),
    "CSN": ("TDK", "C3225X7R2A105K200AA", "1 uF 100 V X7R 1210"),
    "J2": ("Phoenix Contact", "1715734", "MKDS 1,5/2-5,08 terminal block (load)"),
    "U4": ("Analog Devices", "ADA4807-1ARJZ-R7", "op-amp, SOT-23-6"),
    "DCL": ("onsemi", "BAT54LT1G", "Schottky clamp, SOT-23 (single)"),
    "U5": ("Analog Devices", "LT1711CMS8#PBF", "comparator, MSOP-8"),
    "U7": ("Texas Instruments", "SN74HC74DR", "dual D flip-flop, SOIC-14"),
    "U8": ("Texas Instruments", "SN74HC11DR", "triple 3-input AND, SOIC-14"),
    "LT1716": ("Analog Devices", "LT1716CS5#TRMPBF", "comparator, SOT-23-5"),
    "U1": ("Analog Devices", "ADP3654ARDZ", "gate driver, SOIC-8 EP"),
    "U2": ("Analog Devices", "LT3010EMS8E#PBF", "80 V LDO, MSOP-8 EP"),
    "U3": ("Analog Devices", "LT1761ES5-3.3#TRMPBF", "3.3 V LDO 100 mA, TSOT-23-5"),
    "J3": ("generic", "1x06 pin header 2.54 mm", "to the NUCLEO-G474RE"),
    "TP": ("Keystone", "5005 + 5006", "compact test loops: red signal + black GND (2 per test point)"),
    "H": ("generic", "M3 screw, nylon spacer", "mounting on the insulating base"),
}
GENERIC = {
    "Resistor_SMD:R_1206": "thick film 1206, 1 %, 0.25 W (0.1 % parts: thin film 1206)",
    "Resistor_SMD:R_2512": "thick film 2512, 1 W, 1 % (e.g. Vishay CRCW2512 or Yageo RC2512)",
    "Capacitor_SMD:C_1206": "MLCC 1206, X7R (X5R for 10 uF), rated voltage as in the value",
}


def key(ref, value, fp):
    for k in (ref, value):
        if k in MPN:
            return k
    if ref.startswith("TP"):
        return "TP"
    if ref.startswith("H"):
        return "H"
    if value.startswith("MBRS1100"):
        return "MBRS1100"
    if value == "LT1716":
        return "LT1716"
    return None


rows = OrderedDict()
seen = set()
for grp, ref, lib, unit, value, fp, pins in PARTS:
    if not fp or ref in seen or ref.startswith("#"):
        continue
    seen.add(ref)
    k = key(ref, value, fp)
    g = (value, fp) if k is None else (k, fp)
    rows.setdefault(g, {"refs": [], "value": value, "fp": fp, "k": k})["refs"].append(ref)

out = os.path.join(os.path.dirname(HERE), "fabrication", "pfc_fp_bom.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as fh:   # ';' and BOM: opens directly in Excel (TR locale)
    w = csv.writer(fh, delimiter=";")
    w.writerow(["References", "Qty", "Value", "Footprint", "Manufacturer", "MPN", "Note"])
    n = 0
    for (_, fp), r in rows.items():
        refs = r["refs"]
        if r["k"]:
            man, mpn, note = MPN[r["k"]]
        else:
            man, mpn = "generic", ""
            note = next((v for p, v in GENERIC.items() if fp.startswith(p)), "")
        qty = len(refs)
        if r["k"] == "TP":
            note += "; order 2 x %d loops" % qty
        if r["k"] == "J1":
            note += "; order 1 red + 1 black"
        val = "test point pair" if r["k"] == "TP" else r["value"]
        w.writerow([" ".join(refs), qty, val, fp.split(":")[1], man, mpn, note])
        n += 1
    w.writerow(["(off board)", 1, "180 ohm >= 40 W", "aluminium housed", "", "", "load resistor, decision pending (Note-4)"])
    w.writerow(["(off board)", 1, "T1.6A 5x20", "fuse", "Littelfuse", "0215001.6", "fuse for F1 (spare recommended)"])
print("BOM lines", n, "->", out)
