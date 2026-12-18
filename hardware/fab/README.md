# Fabrication files

Made from [../kicad/fmcw_radar.kicad_pcb](../kicad/fmcw_radar.kicad_pcb), rev A. **This is a draft for review.
Close the open items in [CLAUDE.md](../../CLAUDE.md) before ordering.**

| File | What it is |
|---|---|
| `fmcw_radar_gerbers_jlcpcb.zip` | Upload this for the bare board: 4 copper layers, mask, paste, silkscreen, outline and drill files (plated and unplated in separate files) |
| `fmcw_radar_bom_jlcpcb.csv` | Assembly BOM: 42 lines, each with a JLCPCB part number |
| `fmcw_radar_cpl_jlcpcb.csv` | Placement file: 103 parts on both sides |
| `gerbers/` | The same files unzipped, plus drill maps and the Gerber job file |
| `jlcpcb_bom_cpl.py` | Rebuilds the two CSV files from the board (instructions inside) |

Every file uses the same origin, the board's lower-left corner.

## Order settings

| Setting | Value |
|---|---|
| Layers | 4 |
| Size | 108 x 60.88 mm |
| Thickness | 1.6 mm |
| Stackup | JLCPCB's standard 4-layer stackup. No impedance control is needed: USB runs at full speed (12 Mbit/s) |
| Narrowest track | 0.125 mm, only where traces enter fine-pitch pins. Everything else is 0.15 mm or wider |
| Narrowest gap | 0.12 mm, between U7's own pads (1 x 1 mm X2SON). At least 0.127 mm (the default gap) elsewhere, 0.15 mm around power |
| Vias | 0.3 mm drill, the smallest drill at JLCPCB's standard price. 0.45 mm pad on signals, 0.6 mm on power and ground. Plugged (JLCPCB's only covered option on 4-layer boards) |
| Surface finish | ENIG. The 0.5 mm pitch BGA and LQFP need flat pads |
| Assembly | Both sides. Top: J2 and J3 (SMD) and J4 (through-hole display socket). Bottom: 100 SMD parts |

J5 and J6 are plated holes for the sensor-breakout wires. Nothing is fitted there, so they are not in the BOM or
placement file.

## Check before paying

- The board carries no order-number marker. In JLCPCB's order form, choose to remove the order number (this can cost
  extra); otherwise JLCPCB prints it wherever it likes, possibly in the battery bay or the test-point labels.
- The placement file already allows for how JLCPCB orients and centres its own footprints (rules and per-package
  offsets in `jlcpcb_bom_cpl.py`). Checked in JLCPCB's placement preview on 2026-12-17: every IC, connector and crystal
  sits on its pads with pin 1 on the board's pin-1 mark. Look again if a part changes. J2 (XYECONN C51940124) has no
  model in JLCPCB's library yet, so JLCPCB places it by hand: check it in the DFM review (pin 1 is +BATT).
- U6 (BGT60TR13C) is a 0.5 mm pitch BGA and needs X-ray inspection.
- SW1's actuator sticks out 0.3 mm past the board edge, and J1, J4, SW1, U5, C16, C51, R5, R10 and R19 sit within
  3 mm of an edge. JLCPCB may ask to add edge rails.

## Wiring the PMW3360 breakouts

The sensors are randware.us PMW3360 breakout boards with the LM19-LSI lens fitted. Do this after the board comes
back from JLCPCB.

1. On each breakout, bridge JP1 pads 1-2 (3.3 V logic). VIN then runs from the main board's 3.3 V.
2. Solder 8 wires (or a 2.54 mm header and jumper wires) from the breakout's pins to J5 (left sensor) or J6 (right
   sensor). The order is the same at both ends, pin 1 on the square pad: GND, VIN, nCS, MISO, MOSI, SCLK, MOTION,
   nRESET. The names are printed next to J5 and J6 on the bottom silkscreen. About 50 mm of wire is enough.
3. Lay each breakout lens side down in its pocket in the housing floor, header row under J5 or J6, and clamp it with
   two M2 x 4 screws and DIN 9021 washers: one at the short edge facing the radar, one at the outer end of the long
   edge away from the header (mechanical/housing/README.md).
4. Read register 0x00 over SPI on each sensor: a working PMW3360 answers 0x42.
