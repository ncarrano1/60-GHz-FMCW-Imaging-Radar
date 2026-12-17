# Housing

A 3D-printed handheld housing for the radar board and the 4.0" display. You slide it over the lid like a mouse,
with your palm on the hood behind the user end and your fingers in the side scallops, so the screen stays in view.

| File | Part | Print |
|---|---|---|
| `radar_housing_base.3mf` | Bottom shell. Its floor is the PMW3360 base plate. | Floor down, no supports |
| `radar_housing_bezel.3mf` | Display frame with the palm hood | Top face down, supports under the hood |
| `radar_housing_spacers_x4.3mf` | Four 11.04 mm spacers, PCB to display | As is |

PETG or PLA, 0.2 mm layers, 4 walls. The sliding surface is the bottom of the printed feet. A layer of PTFE tape
(0.1 mm) on the feet makes it glide; it also raises the lenses 0.1 mm above PixArt's nominal 2.4 mm, which is inside
their 2.2 to 2.6 mm range.

## Hardware

- 4x M3 x 25 flat-head (countersunk) screws, inserted from below
- 4x M3 heat-set inserts (4.0 mm hole, up to 6 mm long) in the bezel posts
- 2x LM19-LSI lenses, dropped into the floor pockets before the board goes in
- LiPo up to 8 x 40 x 55 mm (an 804050 cell fits), on foam tape on top of the board between the two sensors.
  The free area there is x 30 to 71 mm, y 3 to 58 mm, next to the battery plug J2, with 11 mm up to the display.

Stack at each corner, bottom to top: base boss, PCB, spacer, display PCB, bezel post with insert.

## Heights (z = sliding surface)

| | z (mm) | Source |
|---|---|---|
| Feet | 0 to 0.6 | |
| Floor / base plate | 0.6 to 2.9 | PMW3360 datasheet p.10: lens sits 2.40 above the surface |
| Lens seat | 2.40 | PMW3360 Table 3, p.14 |
| PCB | 5.8 to 7.4 | PMW3360 Fig 4, p.6: PCB top 7.40, PCB 1.60 thick |
| Display PCB bottom | 18.44 | 8.5 mm socket + 2.54 mm header body |
| Display glass top | 24.89 | Module 6.45 mm thick (docs/display.md) |
| Bezel top | 26.39 | |

## Assumptions to check before printing

- The display's thickness, hole positions and visible area come from LCDwiki and are not yet checked against a real
  module. The window assumes the visible area is centred on the module.
- The radar looks through an open, chamfered window in the floor. Infineon gives no keepout and says the housing
  changes the antenna behaviour (datasheet p.125), so check the image with and without anything over the window.
- The USB-C opening and the power-switch slot are in the user-end wall, under the open hood. The receptacle's front
  sits 3.0 mm inside the outer wall, so the opening takes the largest plug overmold the USB-C spec allows
  (12.35 x 6.5 mm) through the whole wall, open at the bottom; the overmold stops at the board edge. The switch
  actuator sits 1.1 mm behind the floor of a finger scoop: slide it with a fingernail.

`housing.py` rebuilds the parts (`python housing.py radar_housing 0.3`). It needs numpy and scikit-image, and writes
STL and 3MF files. It works in a right-handed frame with z up from the sliding surface, so board y is flipped
(y = 60.88 - y_board). The USB-C and switch positions at the top of the script come from the KiCad board.
