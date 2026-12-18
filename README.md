# 60 GHz FMCW Imaging Radar

A handheld radar that takes pictures of what's inside a closed box. You slide it over the lid like a
computer mouse, and the image builds up live on its screen. There are no motors and no scanning stage.

![Concept drawing](docs/images/concept.png)

> **Status: quoted, not yet ordered.** The schematic, a routed 4-layer PCB with JLCPCB fab files and a 3D-printable
> housing are drafted. JLCPCB has quoted the board, and its parts placement has been checked in their preview. A few
> checks remain before ordering, such as measuring a real display. Nothing has been built or measured yet, and every
> radar image in this repo is simulated.

![Simulated live display](docs/images/live_display.png)

## How it works

A single small radar can't form an image on its own. This one takes thousands of readings while it moves,
then combines them as if they came from one large antenna. This is called synthetic aperture radar (SAR).

- **The radar** sweeps from 58 to 63.5 GHz and records the echo at each position.
- **Two optical mouse sensors** track where the board is and how it's turned.
- **The microcontroller** adds each reading to the image and updates the screen as you scan.

The detail comes from how far you slide it, not from the size of the radar. Scanning a width $L$ at
distance $R$ resolves about

$$\Delta x \approx \frac{\lambda R}{2L} = \frac{(5\text{ mm})(20\text{ cm})}{2(21\text{ cm})} \approx 2.4\text{ mm}$$

## Why it works without motors

The hard part is knowing where the radar was for each reading. A height error $\Delta z$ shifts the phase of
the echo by $4\pi \Delta z / \lambda$, so 1 mm of wobble is about 144° and ruins the image. Sideways errors matter
far less.

Sliding on a flat lid fixes the height, which leaves only the part a mouse sensor can measure. This table
shows how closely each simulated image matches a motorized scan, where 1.00 is identical.

| Position error | Waved in the air | Slid on a flat sheet |
|---|---|---|
| 0.3 mm | 0.98 | 1.00 |
| 0.5 mm | 0.88 | 1.00 |
| 1 mm | 0.10 | 0.99 |
| 2 mm | 0.07 | 0.98 |

![Hand-held scanning comparison](docs/images/handheld_scan.png)

**Why two mouse sensors?** One sensor can't tell when your hand twists the board. In simulation, 5° of twist
threw off its position by 30 mm. Two sensors measure the twist as well, and the image survives even when
they disagree by 6%.

![Tracking comparison](docs/images/tracking.png)

## Hardware

![Rendered handheld unit](docs/images/system_render.png)

*Rendered from the KiCad board, the housing model and simple models of the display, sensor breakouts and battery: not
a photo. The screen shows the simulated scan image.*

![Block diagram](docs/images/block_diagram.png)

| Part | Job |
|---|---|
| Infineon BGT60TR13C | 60 GHz radar with built-in antennas (1 TX, 3 RX), 5.5 GHz bandwidth |
| STM32H743VIT6 | Reads the sensors, forms the image, drives the display |
| 2x PixArt PMW3360 breakout boards | Optical mouse sensors for position and rotation, in the housing floor |
| 4.0" ST7796S touch display | Live image, plugs in on top |
| USB-C, charger and 3.7 V LiPo | Portable power |

The board is meant to be assembled by JLCPCB, apart from the plug-in display and the two mouse-sensor breakout
boards, which are wired in by hand. Part numbers are in [hardware/parts.csv](hardware/parts.csv), and the display's
pinout and dimensions are in [docs/display.md](docs/display.md).

Cost so far (quoted 17 December 2026, before shipping): $292.02 from JLCPCB for 5 boards with 2 assembled, plus $50
for the two sensor breakouts. The display, battery and housing are extra. Breakdown in
[hardware/fab/README.md](hardware/fab/README.md#quote).

Exploded view, bottom to top: base with the radar window and sensor pockets, lenses, sensor breakouts, main board,
battery, spacers, display and bezel. Below it, both sides of the board. All rendered, not photographed.

![Exploded view, rendered](docs/images/system_exploded.png)

![Board, chip side, rendered](docs/images/board_render_bottom.png)

![Board, display side, rendered](docs/images/board_render_top.png)

## What's in this repo

| Folder | Contents |
|---|---|
| [hardware/kicad](hardware/kicad) | KiCad 10 schematic (five sheets), board, project library with 3D models, schematic and layout PDFs |
| [hardware/fab](hardware/fab) | Gerbers, drill files, JLCPCB BOM and placement files, order settings and the quote |
| [hardware/parts.csv](hardware/parts.csv) | Main parts with their sources and stock when checked |
| [mechanical/housing](mechanical/housing) | Housing script and printable 3MF files: base, bezel, spacers |
| [sim](sim) | Imaging and tracking simulations |
| [docs](docs) | Display notes, diagrams and the figures and renders used here |

## Run the simulations

The simulations model the radar the board first used, the BGT60UTR11AIP: 57.4 to 63 GHz, one receive channel.
The BGT60TR13C sweeps 58 to 63.5 GHz, so range resolution is about 2% coarser; the simulations have not been rerun.

You need Python 3, gcc with OpenMP, and Linux. They should also run on a Mac with gcc from Homebrew, but that
hasn't been tested.

```bash
pip install -r requirements.txt
python sim/handheld_scan.py    # can you skip the motors? about 2 minutes
python sim/tracking.py         # one mouse sensor or two? about 1 minute
```

Both scripts print their results and save their figures to `docs/images`.

**What the simulation leaves out:** the box lid, background reflections, signal leaking from transmitter to
receiver, and the real antenna pattern. The target is an ideal flat metal wrench facing the radar, and the mouse
sensor drift is an assumed value. Expect real images to be rougher.

## Roadmap

- [x] Simulate the imaging and the hand tracking
- [x] Choose parts
- [x] Schematic (draft, in review): [hardware/kicad](hardware/kicad)
- [x] PCB layout (draft, in review): 4 layers, same outline as the display. Fab files in [hardware/fab](hardware/fab)
- [x] 3D board render, with a model for every fitted part: [chip side](docs/images/board_render_bottom.png),
  [display side](docs/images/board_render_top.png)
- [x] Housing, first pass: [mechanical/housing](mechanical/housing)
- [x] System render with the housing, display, sensor breakouts and battery: [assembled](docs/images/system_render.png),
  [exploded](docs/images/system_exploded.png)
- [x] JLCPCB quote and placement check: $292.02 for 5 boards with 2 assembled ([breakdown](hardware/fab/README.md#quote))
- [ ] Order and assemble (the sensor breakouts come from eBay)
- [ ] Firmware: radar readout, tracking, live image
- [ ] First real image
