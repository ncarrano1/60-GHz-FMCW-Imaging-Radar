# Fabrication files

Made from [../kicad/fmcw_radar.kicad_pcb](../kicad/fmcw_radar.kicad_pcb), rev A. **This is a draft for review.
Close the open items in [CLAUDE.md](../../CLAUDE.md) before ordering.**

| File | What it is |
|---|---|
| `fmcw_radar_gerbers_jlcpcb.zip` | Upload this for the bare board: 4 copper layers, mask, paste, silkscreen, outline and drill files (plated and unplated in separate files) |
| `fmcw_radar_bom_jlcpcb.csv` | Assembly BOM: 44 lines, each with a JLCPCB part number |
| `fmcw_radar_cpl_jlcpcb.csv` | Placement file: 113 parts on both sides |
| `gerbers/` | The same files unzipped, plus drill maps and the Gerber job file |
| `jlcpcb_bom_cpl.py` | Rebuilds the two CSV files from the board (instructions inside) |

Every file uses the same origin, the board's lower-left corner.

## Order settings

| Setting | Value |
|---|---|
| Layers | 4 |
| Size | 108 x 60.88 mm |
| Thickness | 1.6 mm. The PMW3360 needs exactly 1.60 mm (datasheet Fig 4, p.6) |
| Stackup | JLCPCB's standard 4-layer stackup. No impedance control is needed: USB runs at full speed (12 Mbit/s) |
| Narrowest track | 0.125 mm, only where traces enter fine-pitch pins. Everything else is 0.15 mm or wider |
| Narrowest gap | 0.12 mm, between U7's own pads (1 x 1 mm X2SON). At least 0.127 mm elsewhere, 0.15 mm around power |
| Vias | 0.3 mm drill, the smallest drill at JLCPCB's standard price. 0.45 mm pad on signals, 0.6 mm on power and ground. Tented |
| Surface finish | ENIG. The 0.5 mm pitch BGA and LQFP need flat pads |
| Assembly | Both sides. Top: 14 SMD parts and 1 through-hole part (J4 display socket). Bottom: 98 SMD parts. U11 and U12 (PMW3360) are left off and soldered by hand |

## Check before paying

- Check every part's position and rotation in JLCPCB's placement preview, on both sides. The file uses KiCad's
  angles, and KiCad and JLCPCB disagree on the zero angle of some packages (SOT-23, TSSOP, LQFP, the USB-C receptacle).
- U6 (BGT60UTR11AIP) is a 0.5 mm pitch BGA and needs X-ray inspection.
- SW1's actuator sticks out 0.3 mm past the board edge, and J1, J4, SW1, U5, C16, C59 and R19 sit within 3 mm of an
  edge. JLCPCB may ask to add edge rails.
- The radar chip is a JLCPCB pre-order part.

## Soldering the PMW3360 sensors by hand

U11 and U12 are marked "exclude from position files" on the board, so they are not in the BOM or placement file.
Solder them last, after the board comes back from JLCPCB. Page numbers refer to the PMW3360 datasheet v1.50.

1. Keep the kapton tape on the optical apertures until final assembly. A sensor taken off a breakout board has no tape:
   cover the apertures with kapton before you heat it.
2. Insert the sensor from the top (display side) and solder from the bottom. The nearest bottom-side part is 6 mm from
   any sensor pin.
3. Set the height before soldering. Fig 4 (p.6) puts the top of the package 2.41 mm above the top of the board
   (9.81 - 7.40 mm), and the lens's guide posts expect it there. On a breakout, measure this before desoldering.
4. Tack two opposite corner pins, check the height and that the sensor sits square, then solder the rest. Each lead
   takes 260 C for 7 s at most, 1.6 mm below the seating plane (p.14).
5. Keep flux off the body: it can seep into the package (p.11). Use a little no-clean flux on the leads only, and don't
   wash the board afterwards.
6. Remove the kapton with the board held vertical (p.11), drop the lenses into the housing floor and lower the board
   onto them. The guide posts align each sensor to its lens.
