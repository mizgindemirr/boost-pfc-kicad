# Boost PFC converter board (KiCad)

A two-layer board for a digitally controlled boost power factor correction (PFC) converter: 30 V AC in, 60 V DC out, 20 W.
The control loops run on an external NUCLEO-G474RE; the board holds the power stage, the sensing, the gate drive, the supplies
and hardware protections that work without the software.

![Top side of the board](docs/board_top.png)

**Status:** design complete, ERC and DRC clean. The board has not been built or measured yet.

## Main data

| | |
|---|---|
| Input / output | 30 V AC, 50 Hz / 60 V DC, 20 W |
| Switching frequency | 50 kHz |
| Boost inductor | 1 mH, 3.5 A toroid |
| Output capacitor | 680 µF, 100 V |
| Switch / diodes | IPP180N10N3 G, MBRS1100 Schottky |
| Board | 100 × 95 mm, 2 layers, 1.6 mm FR-4 |
| Smallest track / clearance / drill | 0.3 mm / 0.2 mm / 0.3 mm |
| Tool | KiCad 10 |

## Circuit

- **Power stage:** fuse, inrush NTC, Schottky bridge, boost cell, pre-charge diode and output capacitor.
- **Sensing:** inductor current from a 0.1 Ω shunt (1.1 V/A), rectified line voltage (1/17) and output voltage (1/23),
  each scaled to a 0–3.3 V ADC range.
- **Protection in hardware:** cycle-by-cycle over-current at 2.0 A, over-voltage at 68 V (release at 63.7 V), and
  under-voltage lockout of the gate supply (on at 10.7 V, off at 10.1 V).
- **Supplies:** 12 V and 3.3 V, both derived from the output bus.

### Controller connector J3

| Pin | Signal | Proposed NUCLEO-G474RE pin |
|---|---|---|
| 1, 6 | GND | GND |
| 2 | Inductor current (TP1) | A0 (PA0) |
| 3 | Rectified line voltage (TP2) | A1 (PA1) |
| 4 | Output voltage (TP3) | A4 (PC1) |
| 5 | PWM | D7 (PA8, TIM1_CH1) |

## Files

| Path | Content |
|---|---|
| `pfc_fp.kicad_pro`, `.kicad_sch`, `.kicad_pcb` | KiCad project, schematic and board |
| `pfc_fp.kicad_sym`, `pfc_fp.pretty/` | Project symbols and footprints |
| `pfc_fp.kicad_dru` | Custom design rules for the fine-pitch parts |
| `fabrication/` | Gerber and drill files (zip), bill of materials |
| `docs/` | Schematic and copper layers as PDF, 3D renders |
| `gen/` | Python scripts that generate the schematic and the board |

Open `pfc_fp.kicad_pro` in KiCad 10. The project libraries are referenced relative to the project folder, so no setup is needed.

## Regenerating the design

The committed KiCad files are complete; this is only needed after changing the scripts. The scripts expect KiCad 10 in its
default per-user location on Windows. `kpy` stands for `%LOCALAPPDATA%\Programs\KiCad\10.0\bin\python.exe`.

```text
kpy gen/make_fp.py                                          project footprints
kpy gen/draw_sch.py                                         schematic from gen/parts.py
kicad-cli sch erc pfc_fp.kicad_sch
kicad-cli sch export netlist -o pfc_fp.net pfc_fp.kicad_sch
kpy gen/make_pcb.py                                         placement, power paths, net classes, Specctra DSN
freerouting-cli -de pfc_fp.dsn -do pfc_fp.ses -mp 60        signal routing (Freerouting 2.6.0)
kpy gen/route.py                                            import the routes, ground pours, stitching vias
kpy gen/silk.py                                             reference designators and labels
kicad-cli pcb drc --schematic-parity pfc_fp.kicad_pcb
python gen/bom.py                                           bill of materials
```

Component values and connections are in `gen/parts.py`, placement and power wiring in `gen/layout.py`.

## Safety

The output bus is at 60 V DC and the output capacitor stays charged after the input is removed. Keep the load connected so
that it discharges, and use an isolated 30 V AC source with the board on an insulating base.
