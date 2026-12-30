"""FP board: components, values, footprints and pin -> net connections.
Same circuit and values as the TP report (items a1, e1-e3) and the LTspice models e1.asc, e2.asc, e3.asc;
added for the real board: decoupling capacitors, PWM pull-down, test points with ground pins, connectors, holes.
Each entry: (group, ref, lib_id, unit, value, footprint, {pin: net}); 'NC' = no-connect flag.
"""
R0805 = "Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder"  # hand soldering: 1206 for all small R
C0805 = "Capacitor_SMD:C_1206_3216Metric_Pad1.33x1.80mm_HandSolder"  # hand soldering: 1206 for all small C
C1206 = "Capacitor_SMD:C_1206_3216Metric_Pad1.33x1.80mm_HandSolder"


def R(g, ref, val, a, b, fp=R0805):
    return (g, ref, "Device:R", 1, val, fp, {"1": a, "2": b})


def C(g, ref, val, a, b, fp=C0805):
    return (g, ref, "Device:C", 1, val, fp, {"1": a, "2": b})


TPV = {"TP1": "i_L (TP1)", "TP2": "v_br (TP2)", "TP3": "v_o (TP3)", "TP4": "v_GS (TP4)", "TP5": "v_DS (TP5)", "TP6": "PWM (TP6)",
       "TP7": "VDD 12V (TP7)", "TP8": "3V3 (TP8)"}


def TP(ref, net):
    # two separate wire loops (signal, GND) 10.16 mm apart, so a clip cannot bridge them
    return ("Test points", ref, "Connector_Generic:Conn_01x02", 1, TPV[ref],
            "pfc_fp:TestPoint_2x_Keystone_5005_5006_P10.16mm", {"1": net, "2": "GND"})


P = "Power stage"
S = "Sensing (e1)"
O = "Over-current protection (e3)"
V = "Over-voltage and under-voltage protection (e3)"
G = "Gate drive (e2)"
U = "Supplies from the output bus (e2)"
K = "Connectors"

PARTS = [
    # ---------------- power stage ----------------
    (P, "J1", "Connector:Screw_Terminal_01x02", 1, "AC in, 2x 4 mm FCR7350 R/B",
     "pfc_fp:Banana_2x_Cliff_FCR7350_S16N-PC", {"1": "AC_N", "2": "AC_L"}),
    (P, "F1", "Device:Fuse", 1, "T1.6A 0215001.6",
     "Fuse:Fuseholder_Cylinder-5x20mm_Schurter_FPG4_Vertical_Closed", {"1": "AC_L", "2": "F_OUT"}),
    (P, "NTC1", "Device:Thermistor_NTC", 1, "SL10 5R004", "pfc_fp:NTC_Disc_D10mm_T4.5mm_P5.1mm_Vishay_SL10",
     {"1": "F_OUT", "2": "AC1"}),
    (P, "D1", "Device:D_Schottky", 1, "MBRS1100", "Diode_SMD:D_SMB_Handsoldering", {"1": "VBR", "2": "AC1"}),
    (P, "D2", "Device:D_Schottky", 1, "MBRS1100", "Diode_SMD:D_SMB_Handsoldering", {"1": "VBR", "2": "AC_N"}),
    (P, "D3", "Device:D_Schottky", 1, "MBRS1100", "Diode_SMD:D_SMB_Handsoldering", {"1": "AC1", "2": "ISH"}),
    (P, "D4", "Device:D_Schottky", 1, "MBRS1100", "Diode_SMD:D_SMB_Handsoldering", {"1": "AC_N", "2": "ISH"}),
    (P, "CHF", "Device:C", 1, "0.47u 100V MKP2", "Capacitor_THT:C_Rect_L7.2mm_W8.5mm_P5.00mm_FKP2_FKP2_MKS2_MKP2",
     {"1": "VBR", "2": "ISH"}),
    (P, "RSH", "Device:R", 1, "0.1 1% WSL2512", "Resistor_SMD:R_2512_6332Metric_Pad1.40x3.35mm_HandSolder", {"1": "ISH", "2": "GND"}),
    (P, "L1", "Device:L", 1, "1m 2300LL-102-V", "pfc_fp:L_Toroid_Vertical_D32.5mm_W16.5mm_P13.2mm_Bourns_2300LL",
     {"1": "VBR", "2": "SW"}),
    (P, "Q1", "Transistor_FET:Q_NMOS_GDS", 1, "IPP180N10N3G", "Package_TO_SOT_THT:TO-220-3_Vertical",
     {"1": "G", "2": "SW", "3": "GND"}),
    (P, "DB", "Device:D_Schottky", 1, "MBRS1100", "Diode_SMD:D_SMB_Handsoldering", {"1": "VO", "2": "SW"}),
    (P, "DPC", "Device:D", 1, "MUR460", "Diode_THT:D_DO-201AD_P15.24mm_Horizontal", {"1": "VO", "2": "VBR"}),
    (P, "CO", "Device:C_Polarized", 1, "680u 100V UHE", "Capacitor_THT:CP_Radial_D18.0mm_P7.50mm",
     {"1": "VO", "2": "GND"}),
    C(P, "CSN", "1u/100V", "VO", "GND", "Capacitor_SMD:C_1210_3225Metric_Pad1.33x2.70mm_HandSolder"),  # HF bypass of the DB-Q1 loop: TDK C3225X7R2A105K200AA, X7R 1210
    (P, "J2", "Connector:Screw_Terminal_01x02", 1, "Load 180R 40W",
     "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal", {"1": "VO", "2": "GND"}),
    (P, "#FLG01", "power:PWR_FLAG", 1, "PWR_FLAG", "", {"1": "GND"}),
    (P, "#FLG02", "power:PWR_FLAG", 1, "PWR_FLAG", "", {"1": "VO"}),
    (U, "#FLG03", "power:PWR_FLAG", 1, "PWR_FLAG", "", {"1": "VIN_LDO"}),
    # ---------------- sensing (e1) ----------------
    (S, "U4", "Amplifier_Operational:ADA4807-1", 1, "ADA4807-1", "Package_TO_SOT_SMD:SOT-23-6_Handsoldering",
     {"1": "AOUT", "2": "GND", "3": "INP", "4": "INM", "5": "+3V3", "6": "+3V3"}),
    R(S, "RIN", "1k", "INM", "ISH"),
    R(S, "RF", "11k", "AOUT", "INM"),
    (S, "DCL", "pfc_fp:BAT54", 1, "BAT54", "Package_TO_SOT_SMD:SOT-23_Handsoldering", {"1": "GND", "3": "INM"}),
    R(S, "RC", "910", "INP", "GND"),
    R(S, "RFLT", "100", "AOUT", "TP1"),
    C(S, "CFLT", "10n", "TP1", "GND"),
    C(S, "C4", "100n", "+3V3", "GND"),
    R(S, "R2A", "160k", "VBR", "TP2", R0805),
    R(S, "R2B", "10k", "TP2", "GND"),
    C(S, "C2", "1n", "TP2", "GND"),
    R(S, "R3A", "220k 0.1%", "VO", "TP3", R0805),
    R(S, "R3B", "10k 0.1%", "TP3", "GND"),
    C(S, "C3", "10n", "TP3", "GND"),
    # ---------------- over-current protection (e3) ----------------
    R(O, "ROCP", "1k", "AOUT", "OCP_IN"),
    C(O, "COCP", "100p", "OCP_IN", "GND"),
    R(O, "RR1", "10k", "+3V3", "OCP_REF"),
    R(O, "RR2", "20k", "OCP_REF", "GND"),
    (O, "U5", "Comparator:LT1711xMS8", 1, "LT1711", "Package_SO:MSOP-8_3x3mm_P0.65mm",
     {"1": "+3V3", "2": "OCP_IN", "3": "OCP_REF", "4": "GND", "5": "GND", "6": "GND", "7": "NC", "8": "OCP_N"}),
    C(O, "C5", "100n", "+3V3", "GND"),
    (O, "U7", "74xx:74HC74", 1, "74HC74", "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm",
     {"1": "OCP_N", "2": "+3V3", "3": "PWM_MCU", "4": "+3V3", "5": "Q_LATCH", "6": "NC"}),
    (O, "U7", "74xx:74HC74", 2, "74HC74", "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm",
     {"13": "+3V3", "12": "GND", "11": "GND", "10": "+3V3", "9": "NC", "8": "NC"}),
    (O, "U7", "74xx:74HC74", 3, "74HC74", "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm", {"7": "GND", "14": "+3V3"}),
    C(O, "C7", "100n", "+3V3", "GND"),
    (O, "U8", "74xx:74LS11", 1, "74HC11", "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm",
     {"1": "OVP_OK", "2": "UVLO_OK", "13": "+3V3", "12": "SYS_OK"}),
    (O, "U8", "74xx:74LS11", 2, "74HC11", "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm",
     {"3": "Q_LATCH", "4": "PWM_MCU", "5": "SYS_OK", "6": "PWM_GATE"}),
    (O, "U8", "74xx:74LS11", 3, "74HC11", "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm",
     {"9": "GND", "10": "GND", "11": "GND", "8": "NC"}),
    (O, "U8", "74xx:74LS11", 4, "74HC11", "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm", {"7": "GND", "14": "+3V3"}),
    C(O, "C8", "100n", "+3V3", "GND"),
    # ---------------- OVP / UVLO (e3) ----------------
    (V, "U6", "pfc_fp:LT1716", 1, "LT1716", "Package_TO_SOT_SMD:SOT-23-5_HandSoldering",
     {"1": "OVP_OK", "2": "GND", "3": "OVP_HYS", "4": "TP3", "5": "+3V3"}),
    R(V, "RH1", "10k 0.1%", "+3V3", "OVP_HYS"),
    R(V, "RH2", "80.6k 0.1%", "OVP_HYS", "GND"),
    R(V, "RHF", "150k 0.1%", "OVP_HYS", "OVP_OK"),
    C(V, "C6", "100n", "+3V3", "GND"),
    (V, "U9", "pfc_fp:LT1716", 1, "LT1716", "Package_TO_SOT_SMD:SOT-23-5_HandSoldering",
     {"1": "UVLO_OK", "2": "GND", "3": "UV_SENSE", "4": "UV_REF", "5": "+3V3"}),
    R(V, "RU1", "39k", "VDD12", "UV_SENSE"),
    R(V, "RU2", "10k", "UV_SENSE", "GND"),
    R(V, "RUF", "220k", "UV_SENSE", "UVLO_OK"),
    R(V, "RV1", "10k", "+3V3", "UV_REF"),
    R(V, "RV2", "17.8k", "UV_REF", "GND"),
    C(V, "C9", "100n", "+3V3", "GND"),
    # ---------------- gate drive (e2) ----------------
    (G, "U1", "pfc_fp:ADP3654", 1, "ADP3654", "pfc_fp:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm_ThermalVias_Drill0.3_Feed0.8",
     {"1": "NC", "2": "PWM_GATE", "3": "GND", "4": "GND", "5": "NC", "6": "VDD12", "7": "GDRV", "8": "NC", "9": "GND"}),
    R(G, "RG", "10", "GDRV", "G"),
    R(G, "RGS", "10k", "G", "GND"),
    C(G, "CD1", "1u 25V", "VDD12", "GND", C1206),
    C(G, "CD2", "10u 25V", "VDD12", "GND", C1206),
    # ---------------- supplies (e2) ----------------
    (U, "U2", "Regulator_Linear:LT3010", 1, "LT3010", "pfc_fp:MSOP-8-1EP_3x3mm_P0.65mm_EP1.68x1.88mm_ThermalVias_Drill0.3_Feed0.8",
     {"1": "VDD12", "2": "ADJ", "4": "GND", "5": "VIN_LDO", "8": "VIN_LDO", "9": "GND"}),
    # 470 ohm / 1 W in front of the LT3010: takes 10-16 V of the 48-56 V drop (U2 1.0-2.0 W -> 0.8-1.4 W)
    R(U, "RLDO", "470 1W", "VO", "VIN_LDO", "Resistor_SMD:R_2512_6332Metric_Pad1.40x3.35mm_HandSolder"),
    R(U, "RA1", "845k", "VDD12", "ADJ"),
    R(U, "RA2", "100k", "ADJ", "GND"),
    C(U, "CIN", "1u 100V", "VIN_LDO", "GND", C1206),
    C(U, "CLDO", "1u 25V", "VDD12", "GND", C1206),
    # LT1761ES5-3.3 (100 mA, 20 V, TSOT-23-5) replaces the LT3009-3.3 (20 mA, SC-70-8): the LT1711 alone draws ~13-15 mA
    (U, "U3", "Regulator_Linear:LT1761-3.3", 1, "LT1761ES5-3.3", "Package_TO_SOT_SMD:TSOT-23-5_HandSoldering",
     {"1": "VDD12", "2": "GND", "3": "VDD12", "4": "NC", "5": "+3V3"}),
    C(U, "C3I", "1u 25V", "VDD12", "GND", C1206),
    C(U, "C3O", "2.2u 16V", "+3V3", "GND"),
    # ---------------- connectors, test points, holes ----------------
    (K, "J3", "Connector_Generic:Conn_01x06", 1, "To Nucleo (ADC, PWM)",
     "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",
     {"1": "GND", "2": "TP1", "3": "TP2", "4": "TP3", "5": "PWM_J3", "6": "GND"}),
    # 330 ohm in series with the PWM from the Nucleo: limits current into the 74HC inputs when the board is
    # unpowered and damps ringing of the jumper wire
    R(K, "RPWM", "330", "PWM_J3", "PWM_MCU"),
    R(K, "RPD", "10k", "PWM_MCU", "GND"),
    # series resistors to the test loops: a probe short or ground clip on a loop cannot pull the signal down.
    # TP2/TP3 come from ~9.6 k divider sources, so they need 100 k (a short leaves 91 % of TP3 and the OVP keeps
    # working); TP1 is driven by the amplifier through 100 ohm, 1 k is enough there.
    R(K, "RT1", "1k", "TP1", "TP1_T"), R(K, "RT2", "100k", "TP2", "TP2_T"), R(K, "RT3", "100k", "TP3", "TP3_T"),
    TP("TP1", "TP1_T"), TP("TP2", "TP2_T"), TP("TP3", "TP3_T"), TP("TP4", "G"), TP("TP5", "SW"), TP("TP6", "PWM_GATE"),
    TP("TP7", "VDD12"), TP("TP8", "+3V3"),   # supply checks of FP step b1
    (K, "H1", "Mechanical:MountingHole", 1, "M3", "MountingHole:MountingHole_3.2mm_M3", {}),
    (K, "H2", "Mechanical:MountingHole", 1, "M3", "MountingHole:MountingHole_3.2mm_M3", {}),
    (K, "H3", "Mechanical:MountingHole", 1, "M3", "MountingHole:MountingHole_3.2mm_M3", {}),
    (K, "H4", "Mechanical:MountingHole", 1, "M3", "MountingHole:MountingHole_3.2mm_M3", {}),
    (K, "H5", "Mechanical:MountingHole", 1, "M3", "MountingHole:MountingHole_3.2mm_M3", {}),
    (K, "H6", "Mechanical:MountingHole", 1, "M3", "pfc_fp:MountingHole_3.2mm_M3_Head5.5", {}),   # supports the AC sockets
]
