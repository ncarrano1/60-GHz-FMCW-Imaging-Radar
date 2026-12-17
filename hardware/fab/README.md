# Fabrication files

Made from [../kicad/fmcw_radar.kicad_pcb](../kicad/fmcw_radar.kicad_pcb), rev A. **This is a draft for review.
Close the open items in [CLAUDE.md](../../CLAUDE.md) before ordering.**

| File | What it is |
|---|---|
| `fmcw_radar_gerbers_jlcpcb.zip` | Upload this for the bare board: 4 copper layers, mask, paste, silkscreen, outline and drill files (plated and unplated in separate files) |
| `fmcw_radar_bom_jlcpcb.csv` | Assembly BOM: 45 lines, each with a JLCPCB part number |
| `fmcw_radar_cpl_jlcpcb.csv` | Placement file: 117 parts on both sides |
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
| Vias | 0.3 mm drill, the smallest drill at JLCPCB's standard price. 0.45 mm pad on signals, 0.6 mm on power and ground. Tented |
| Surface finish | ENIG. The 0.5 mm pitch BGA and LQFP need flat pads |
| Assembly | Both sides. Top: 14 SMD parts and 3 through-hole parts (J4 display socket, U11 and U12 PMW3360). Bottom: 100 SMD parts |

## Check before paying

- Check every part's position and rotation in JLCPCB's placement preview, on both sides. The file uses KiCad's
  angles, and KiCad and JLCPCB disagree on the zero angle of some packages (SOT-23, TSSOP, LQFP, the USB-C receptacle,
  the radar BGA).
- U6 (BGT60TR13C) is a 0.5 mm pitch BGA and needs X-ray inspection.
- SW1's actuator sticks out 0.3 mm past the board edge, and J1, J4, SW1, U5, C16, C59, R5, R10 and R19 sit within
  3 mm of an edge. JLCPCB may ask to add edge rails.
- U11 and U12 (PMW3360): PixArt asks for wave soldering in a fixture that shields the sensor body, with kapton tape over
  the optics (datasheet p.11). Ask JLCPCB how they will solder them.
- The PMW3360 (C20612443) is a JLCPCB pre-order part (4 pre-ordered on 2026-12-17). Order the board once they are in
  your parts library.

## After assembly

Page numbers refer to the PMW3360 datasheet v1.50.

1. Leave the kapton tape on the sensors' optical apertures until final assembly, and peel it with the board held
   vertical (p.11).
2. Drop the two LM19-LSI lenses into the housing floor and lower the board onto them. The lens guide posts align each
   sensor to its lens (mechanical/housing/README.md).
3. Read register 0x00 over SPI on each sensor: a working PMW3360 answers 0x42.
