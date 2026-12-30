"""FP board: build pfc_fp.kicad_pcb from gen/parts.py (footprints, nets), place the parts, draw the outline,
set the net classes and export the Specctra DSN for Freerouting.
Run with KiCad's python:  "%LOCALAPPDATA%\\Programs\\KiCad\\10.0\\bin\\python.exe" gen\\make_pcb.py
Placement coordinates (mm, origin top-left of the board, y downwards) are in PLACE below.
"""
import os
import sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from parts import PARTS  # noqa: E402

KFP = os.path.expandvars(r"%LOCALAPPDATA%\Programs\KiCad\10.0\share\kicad\footprints")
PFP = os.path.join(PROJ, "pfc_fp.pretty")
OUT = os.path.join(PROJ, "pfc_fp.kicad_pcb")

W, H = 100.0, 95.0          # board size (mm)
OX, OY = 50.0, 50.0         # board origin on the KiCad sheet

# ref: (x, y, angle_deg, side)  side 'F' or 'B'
PLACE = {}


def load(fp):
    lib, name = fp.split(":")
    path = PFP if lib == "pfc_fp" else os.path.join(KFP, lib + ".pretty")
    f = pcbnew.FootprintLoad(path, name)
    if f is None:
        raise RuntimeError("footprint not found: " + fp)
    return f


def mm(x, y):
    return pcbnew.VECTOR2I_MM(OX + x, OY + y)


def sch_nets():
    """(ref, pin) -> net name from the netlist exported from the schematic (pfc_fp.net)."""
    import re
    t = open(os.path.join(PROJ, "pfc_fp.net"), encoding="utf-8").read()
    pad = {}
    for blk in t.split("(net")[1:]:
        m = re.search(r'\(name "([^"]*)"\)', blk)
        if not m or "(code" not in blk[:40]:
            continue
        for ref, pin in re.findall(r'\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)', blk):
            pad[(ref, pin)] = m.group(1)
    return pad


def sch_datasheets():
    import re
    t = open(os.path.join(PROJ, "pfc_fp.net"), encoding="utf-8").read()
    out = {}
    for blk in t.split("(comp")[1:]:
        r = re.search(r'\(ref "([^"]+)"\)', blk)
        d = re.search(r'\(datasheet "([^"]*)"\)', blk.split("(comp")[0])
        if r and d:
            out[r.group(1)] = d.group(1)
    return out


def build(place, netclasses, out=OUT):
    import json
    global DATASHEET
    DATASHEET = {k: v for k, v in sch_datasheets().items() if v and v != "~"}
    b = pcbnew.BOARD()
    # nets: internal names of parts.py, named on the board as in the schematic netlist
    pad2sch = sch_nets()
    netmap = {}
    for _, ref, _, _, _, fp, pins in PARTS:
        for num, net in pins.items():
            if net != "NC" and (ref, num) in pad2sch:
                netmap.setdefault(net, pad2sch[(ref, num)])
    nets = {}
    for internal, name in netmap.items():
        n = pcbnew.NETINFO_ITEM(b, name)
        b.Add(n)
        nets[internal] = n
    extra = {}
    for (ref, num), name in pad2sch.items():
        if name not in netmap.values() and name not in extra:
            n = pcbnew.NETINFO_ITEM(b, name)
            b.Add(n)
            extra[name] = n
    json.dump(netmap, open(os.path.join(HERE, "netmap.json"), "w"), indent=1)
    # footprints (one per reference; symbol units share the footprint)
    fps = {}
    for _, ref, lib_id, unit, value, fp, pins in PARTS:
        if not fp:
            continue
        if ref not in fps:
            f = load(fp)
            f.SetFPID(pcbnew.LIB_ID(*fp.split(":")))
            if ref in DATASHEET:
                f.SetField("Datasheet", DATASHEET[ref])
            f.SetReference(ref)
            f.SetValue(value)
            fps[ref] = f
            b.Add(f)
        f = fps[ref]
        for pad in f.Pads():
            if pad.GetDrillSize().x and pad.GetDrillSize().x < pcbnew.FromMM(0.3):
                pad.SetDrillSize(pcbnew.VECTOR2I_MM(0.3, 0.3))   # thermal vias: 0.3 mm minimum drill
                pad.SetSize(pcbnew.VECTOR2I_MM(0.6, 0.6))
            num = pad.GetNumber()
            if "1EP" in fp and num == "9":   # exposed pad and its vias: solid to the GND pours
                pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
            if (ref.startswith("TP") and num == "2") or (ref == "J3" and num in ("1", "6")):
                pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)   # GND loops / pins: solid to the pours
            if num in pins and pins[num] != "NC":
                pad.SetNet(nets[pins[num]])
            elif (ref, num) in pad2sch and pad2sch[(ref, num)] in extra:
                pad.SetNet(extra[pad2sch[(ref, num)]])
    # placement: (x, y) is the centre of the courtyard after rotation
    for ref, f in fps.items():
        if ref not in place:
            print("not placed:", ref)
            continue
        x, y, a, side = place[ref][:4]
        by_origin = len(place[ref]) > 4 and place[ref][4] == "origin"
        if side == "B":
            f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        f.SetOrientationDegrees(a)
        f.SetPosition(mm(x, y))
        if by_origin:
            continue
        cy = f.GetCourtyard(pcbnew.F_CrtYd if side == "F" else pcbnew.B_CrtYd)
        bb = cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False)
        c = bb.GetCenter()
        t = mm(x, y)
        f.Move(pcbnew.VECTOR2I(t.x - c.x, t.y - c.y))
    # outline
    r = pcbnew.PCB_SHAPE(b)
    r.SetShape(pcbnew.SHAPE_T_RECT)
    r.SetStart(mm(0, 0))
    r.SetEnd(mm(W, H))
    r.SetLayer(pcbnew.Edge_Cuts)
    r.SetWidth(pcbnew.FromMM(0.1))
    b.Add(r)
    # fixed fan-out tracks and vias
    import layout
    import padref
    ptab = padref.pad_table(b)
    for item in getattr(layout, "PREWIRE_TRACKS", []):
        net, width, pts = item[:3]
        pts = padref.resolve_path(pts, ptab)
        lay = pcbnew.B_Cu if len(item) > 3 and item[3] == "B" else pcbnew.F_Cu
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(mm(x1, y1)); t.SetEnd(mm(x2, y2)); t.SetWidth(pcbnew.FromMM(width))
            t.SetLayer(lay); t.SetNet(nets[net]); t.SetLocked(True); b.Add(t)
    for net, x, y, dia, drill in getattr(layout, "PREWIRE_VIAS", []):
        x, y = padref.resolve((x, y) if not isinstance(x, str) else x, ptab) if isinstance(x, str) else (x, y)
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(mm(x, y)); v.SetWidth(pcbnew.FromMM(dia)); v.SetDrill(pcbnew.FromMM(drill))
        v.SetNet(nets[net]); v.SetLocked(True); b.Add(v)
    # GND plane on the bottom layer (whole board, 0.5 mm from the edge)
    z = pcbnew.ZONE(b)
    z.SetLayer(pcbnew.B_Cu)
    z.SetNet(nets["GND"])
    z.SetLocalClearance(pcbnew.FromMM(0.5))
    z.SetMinThickness(pcbnew.FromMM(0.3))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
    z.SetThermalReliefGap(pcbnew.FromMM(0.5))
    z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.6))
    ol = z.Outline()
    ol.NewOutline()
    for px, py in ((0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)):
        ol.Append(pcbnew.VECTOR2I_MM(OX + px, OY + py))
    b.Add(z)
    # design rules and net classes
    ds = b.GetDesignSettings()
    ds.m_TrackMinWidth = pcbnew.FromMM(0.2)
    ds.m_MinClearance = pcbnew.FromMM(0.2)
    ds.m_ViasMinSize = pcbnew.FromMM(0.8)
    ds.m_MinThroughDrill = pcbnew.FromMM(0.4)
    ns = ds.m_NetSettings
    dflt = ns.GetDefaultNetclass()
    dflt.SetTrackWidth(pcbnew.FromMM(0.3))
    dflt.SetClearance(pcbnew.FromMM(0.2))
    dflt.SetViaDiameter(pcbnew.FromMM(0.8))
    dflt.SetViaDrill(pcbnew.FromMM(0.4))
    for name, (width, clear, via, drill, members) in netclasses.items():
        nc = pcbnew.NETCLASS(name)
        nc.SetTrackWidth(pcbnew.FromMM(width))
        nc.SetClearance(pcbnew.FromMM(clear))
        nc.SetViaDiameter(pcbnew.FromMM(via))
        nc.SetViaDrill(pcbnew.FromMM(drill))
        ns.SetNetclass(name, nc)
        for m in members:
            ns.SetNetclassPatternAssignment(netmap.get(m, m), name)
    ns.RecomputeEffectiveNetclasses()
    tb = b.GetTitleBlock()
    tb.SetTitle("ELK334E FP - boost PFC 30 Vac / 60 V, 20 W")
    tb.SetRevision("1")
    tb.SetDate("2026-12-09")
    tb.SetCompany("ITU - M. Demir, F. Sahin")
    b.SetTitleBlock(tb)
    b.Save(out)
    return b, fps


def write_project_netclasses(netclasses, netmap):
    """Store the net classes and their net patterns in pfc_fp.kicad_pro, so that KiCad's DRC and the editor
    use them (a BOARD built from python does not write the project file)."""
    import json
    pro = os.path.join(PROJ, "pfc_fp.kicad_pro")
    d = json.load(open(pro, encoding="utf-8"))
    ns = d.setdefault("net_settings", {})
    base = dict(ns["classes"][0])
    base.update(track_width=0.3, clearance=0.2, via_diameter=0.8, via_drill=0.4)
    classes = [base]
    patterns = []
    for i, (name, (width, clear, via, drill, members)) in enumerate(netclasses.items()):
        c = dict(base)
        c.update(name=name, track_width=width, clearance=clear, via_diameter=via, via_drill=drill, priority=i)
        classes.append(c)
        patterns += [{"netclass": name, "pattern": netmap.get(m, m)} for m in members]
    ns["classes"] = classes
    ns["netclass_patterns"] = patterns
    json.dump(d, open(pro, "w", encoding="utf-8"), indent=2)


if __name__ == "__main__":
    from layout import PLACE as P, NETCLASSES as NC
    b, _ = build(P, NC)
    import json
    write_project_netclasses(NC, json.load(open(os.path.join(HERE, "netmap.json"))))
    print("saved", OUT)
    dsn = OUT.replace(".kicad_pcb", ".dsn")
    print("dsn", pcbnew.ExportSpecctraDSN(b, dsn))
    import layout
    t = open(dsn, encoding="utf-8").read()
    # no vias inside SMD pads (hand soldering: solder would wick into them)
    i = t.index("(structure") + len("(structure")
    t = t[:i] + " (control (via_at_smd off))" + t[i:]
    for cls in getattr(layout, "TOP_ONLY", []):
        key = "    (class " + cls + " "
        i = t.index(key)
        j = t.index("(circuit", i) + len("(circuit")
        t = t[:j] + " (use_layer F.Cu)" + t[j:]
    open(dsn, "w", encoding="utf-8").write(t)
