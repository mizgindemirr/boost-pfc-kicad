"""Placement and net classes of the FP board (used by make_pcb.py). Coordinates in mm from the top-left
corner of the board, y downwards; (x, y) is the courtyard centre unless the 5th field is "origin".
Board 100 x 95 mm. Power stage in the upper half, left to right in the order of the current path
(AC sockets -> fuse -> NTC -> bridge -> L1 -> Q1/DB -> CO -> load); control, protections and supplies in the
lower half; test points and the Nucleo header along the bottom edge.
"""

PLACE = {
    # ---- power stage ----
    "J1": (13.5, 9.0, 0, "F", "origin"),   # socket fronts at the left board edge, shrouds overhang the edge
    "F1": (27.0, 9.0, 0, "F"),
    "NTC1": (41.0, 9.0, 270, "F"),
    "L1": (76.5, 12.0, 0, "F"),
    "D1": (27.0, 20.0, 180, "F"),
    "D2": (39.0, 20.0, 0, "F"),
    "D3": (27.0, 26.0, 0, "F"),
    "D4": (39.0, 26.0, 0, "F"),
    "CHF": (48.0, 23.0, 0, "F"),
    "RSH": (53.0, 37.5, 0, "F"),
    "DPC": (96.5, 12.0, 90, "F"),
    "Q1": (72.0, 29.0, 0, "F"),
    "DB": (72.0, 36.7, 90, "F"),
    "CO": (87.5, 43.0, 270, "F"),
    "J2": (94.0, 60.0, 90, "F"),
    # ---- gate drive (next to Q1) ----
    "U1": (60.9, 35.0, 0, "F"),
    "RG": (66.0, 34.2, 90, "F"),
    "RGS": (68.4, 35.6, 270, "F"),
    "CD1": (64.2, 40.3, 270, "F"),
    "CD2": (61.2, 40.3, 270, "F"),
    # ---- supplies from the bus ----
    "U2": (78.0, 60.0, 0, "F"),
    "RA1": (70.5, 58.5, 0, "F"),
    "RA2": (70.5, 62.0, 0, "F"),
    "CIN": (82.5, 60.9, 270, "F"),
    "CLDO": (78.5, 56.7, 0, "F"),
    "U3": (78.0, 69.5, 0, "F"),
    "C3I": (73.6, 69.5, 270, "F"),
    "C3O": (82.6, 69.5, 270, "F"),
    # ---- sensing (near the shunt) ----
    "U4": (47.0, 44.0, 0, "F"),
    "RIN": (46.5, 39.5, 0, "F"),
    "RF": (41.5, 39.0, 0, "F"),
    "DCL": (41.0, 44.0, 0, "F"),
    "RC": (41.0, 48.5, 0, "F"),
    "RFLT": (47.0, 49.0, 0, "F"),
    "CFLT": (47.0, 52.5, 0, "F"),
    "C4": (51.0, 43.5, 90, "F"),
    "R2A": (49.0, 12.5, 0, "F"),
    "R2B": (55.0, 12.5, 0, "F"),
    "C2": (55.0, 15.0, 0, "F"),
    "R3A": (68.5, 53.0, 90, "F"),
    "R3B": (72.0, 53.0, 90, "F"),
    "C3": (75.5, 53.0, 90, "F"),
    # ---- over-current protection ----
    "ROCP": (23.0, 55.0, 0, "F"),
    "COCP": (23.0, 58.5, 0, "F"),
    "RR1": (23.0, 62.0, 0, "F"),
    "RR2": (23.0, 65.5, 0, "F"),
    "U5": (31.0, 58.0, 0, "F"),
    "C5": (29.5, 54.2, 0, "F"),
    "U7": (42.0, 62.0, 0, "F"),
    "C7": (44.5, 55.5, 0, "F"),
    "U8": (54.0, 62.0, 0, "F"),
    "C8": (56.5, 55.5, 0, "F"),
    # ---- OVP / UVLO ----
    "U6": (64.0, 74.0, 0, "F"),
    "RH1": (58.0, 77.0, 0, "F"),
    "RH2": (58.0, 80.5, 0, "F"),
    "RHF": (64.0, 79.0, 0, "F"),
    "C6": (70.0, 74.0, 0, "F"),
    "U9": (78.0, 76.0, 0, "F"),
    "RU1": (84.5, 74.0, 0, "F"),
    "RU2": (84.5, 77.5, 0, "F"),
    "RUF": (84.5, 81.0, 0, "F"),
    "RV1": (72.0, 79.0, 0, "F"),
    "RV2": (72.0, 82.5, 0, "F"),
    "C9": (78.0, 72.6, 180, "F"),
    # ---- connectors and test points (bottom edge) ----
    "J3": (12.0, 74.0, 0, "F"),
    "RPD": (18.0, 81.0, 90, "F"),
    "TP1": (24.0, 91.0, 0, "F"),
    "TP2": (39.0, 91.0, 0, "F"),
    "TP3": (54.0, 91.0, 0, "F"),
    "TP4": (59.5, 45.3, 180, "F"),
    "TP5": (59.5, 24.5, 180, "F"),
    "TP6": (69.0, 91.0, 0, "F"),
    "H1": (4.0, 40.0, 0, "F"),
    "H2": (4.0, 91.0, 0, "F"),
    "H3": (96.0, 91.0, 0, "F"),
    "H4": (96.0, 72.0, 0, "F"),
    "CSN": (76.5, 34.3, 90, "F"),
    "RT1": (24.0, 86.5, 0, "F"),
    "RT2": (39.0, 86.5, 0, "F"),
    "RT3": (54.0, 86.5, 0, "F"),
    "H5": (51.0, 6.0, 0, "F"),
    "RLDO": (88.2, 68.3, 180, "F"),
    "RPWM": (17.5, 76.5, 0, "F"),
    "TP7": (84.0, 91.0, 0, "F"),
    "TP8": (3.5, 52.0, 90, "F"),
    "H6": (10.0, 18.5, 0, "F"),
}

POWER = ["AC_L", "AC_N", "F_OUT", "AC1", "VBR", "SW", "VO", "ISH", "VIN_LDO"]
# name: (track width, clearance, via diameter, via drill, nets)
NETCLASSES = {
    "Power": (0.4, 0.6, 1.2, 0.6, POWER),   # main paths are drawn in POWER_WIRING; 0.4 mm for taps
    "Drive": (0.6, 0.3, 0.8, 0.4, ["G", "GDRV"]),
    # routed on the top layer only, so they do not cut the bottom GND plane under the analog section and U2
    "TopSig": (0.3, 0.2, 0.8, 0.4, ["TP2", "PWM_GATE", "VDD12"]),
}

# ---- fixed wiring (locked; points are (x, y) in mm or pad references "REF.pad", see padref.py) ----
W = 1.5
POWER_WIRING = [
    ("AC_L", W, ["J1.2", (20.65, 9.0), "F1.1"]),                                             # J1 red -> fuse
    ("F_OUT", W, ["F1.2", (42.05, 6.46), "NTC1.1"]),                                         # fuse -> NTC
    ("AC1", W, ["NTC1.2", (37.3, 14.4), (26.3, 14.4), (24.3, 16.4), "D1.2"]),                # NTC -> D1 (under the fuse)
    ("AC1", W, ["D1.2", "D3.1"]),
    ("AC_N", W, ["J1.1", (16.05, 30.6), (34.0, 30.6), (36.3, 28.3), "D4.1"]),                # J1 black -> D4
    ("AC_N", W, ["D4.1", "D2.2"]),
    ("VBR", W, ["D1.1", "D2.1"]),
    ("VBR", W, ["D2.1", (36.3, 17.3), (61.5, 17.3), (64.5, 14.3), (64.5, 5.66), "L1.1",
                (93.0, 5.66), (94.28, 4.38), "DPC.2"]),                                      # bridge -> L1 -> DPC
    ("VBR", W, [(45.5, 17.3), "CHF.1"]),
    ("ISH", W, ["D3.2", (31.8, 28.35)]),
    ("ISH", W, [(30.3, 28.35), (31.8, 28.35)]),
    ("ISH", W, [(30.3, 28.35), (43.8, 28.35)], "B"),                                           # bottom jumper under AC_N
    ("ISH", W, ["D4.2", (43.8, 28.35), (47.6, 28.35), (50.5, 25.45), "CHF.2"]),
    ("ISH", W, [(43.8, 28.35), (42.3, 28.35)]),
    ("AC_L", W, ["F1.1", "F1.1#1"]),                                                         # both pins of each fuse pole
    ("F_OUT", W, ["F1.2", "F1.2#1"]),
    ("ISH", W, [(47.6, 28.35), (47.6, 35.15), "RSH.1"]),                                      # -> shunt (from the top)
    # hot loop Q1 drain -> DB -> CSN (1 uF X7R) -> Q1 source, all on the top layer
    ("SW", W, ["L1.2", (76.5, 22.0), (72.0, 26.5), "Q1.2", "DB.2"]),
    ("VO", W, ["DB.1", (74.5, 39.4), (76.5, 37.4), "CSN.1"]),
    ("GND", W, ["CSN.2", (74.54, 30.78), "Q1.3"]),
    ("GND", W, ["CSN.2", (78.6, 32.74)]),
    # bulk capacitor, DPC and load
    ("VO", W, ["CSN.1", (84.1, 35.86), "CO.1"]),
    ("VO", W, ["DPC.1", (96.5, 30.25), "CO.1"]),
    ("VO", W, ["CO.1", (91.2, 42.95), (91.2, 59.44), "J2.1"]),
    ("VO", 0.8, [(91.2, 59.44), (91.2, 66.5), "RLDO.1"]),                                    # to the LT3010 series resistor
    # shunt GND side to the plane
    ("GND", W, ["RSH.2", (56.05, 40.1), (55.25, 40.9)]),
    ("GND", W, [(56.05, 40.1), (56.85, 40.9)]),
]
POWER_VIAS = [("ISH", 31.8, 28.35, 1.5, 0.8), ("ISH", 43.8, 28.35, 1.5, 0.8), ("ISH", 30.3, 28.35, 1.5, 0.8),
              ("ISH", 42.3, 28.35, 1.5, 0.8), ("GND", 78.6, 32.74, 1.2, 0.6),
              ("GND", 55.25, 40.9, 1.2, 0.6), ("GND", 56.85, 40.9, 1.2, 0.6)]
OTHER_WIRING = [
    ("ISH", 0.3, ["RIN.2", (49.35, 39.5), (49.95, 38.9)]),                                   # Kelvin sense at the shunt pad
    ("VIN_LDO", 0.4, ["U2.8", (81.9, 59.03), "CIN.1"]),                                      # LT3010 input pins to CIN
    ("VIN_LDO", 0.4, ["U2.5", (81.4, 60.97), (81.4, 59.03)]),
    ("VIN_LDO", 0.8, ["RLDO.2", (85.1, 61.2), (83.0, 59.6)]),                                # RLDO to CIN / U2 input
    # short GND connections of the analog parts and the driver supply caps to their own vias
    ("GND", 0.4, ["U4.2", (44.2, 44.0)]),
    ("GND", 0.4, ["C4.2", (51.0, 40.6)]),
    ("GND", 0.4, ["RC.2", (42.55, 50.4)]),
    ("GND", 0.6, ["CD1.2", (65.8, 41.86)]),
    ("GND", 0.6, ["CD2.2", (59.8, 41.86)]),
]
PREWIRE_TRACKS = POWER_WIRING + OTHER_WIRING
PREWIRE_VIAS = POWER_VIAS + [("GND", 44.2, 44.0, 0.8, 0.4), ("GND", 51.0, 40.6, 0.8, 0.4), ("GND", 42.55, 50.4, 0.8, 0.4),
                             ("GND", 65.8, 41.86, 0.8, 0.4), ("GND", 59.8, 41.86, 0.8, 0.4)]
TOP_ONLY = ["Power", "Drive", "TopSig"]
