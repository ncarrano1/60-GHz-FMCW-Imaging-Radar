# Project notes for Claude

Hand-slid 60 GHz FMCW imaging radar. Read README.md for the concept. This file holds the design decisions and
rules to follow when working on the hardware or firmware.

## Requirements

- Assembled by JLCPCB, except the plug-in display and the two PMW3360 sensor breakout boards, which are wired in by
  hand (decided 2026-12-17; steps in hardware/fab/README.md).
- No motors, gantry or external tracking.
- The optical sensors are randware.us PMW3360 breakout boards (sensor, regulator and LM19-LSI lens fitted) in the
  housing floor under the main board, wired to it (decided 2026-12-17; replaces sensors soldered to the board).
- One processor: the STM32 drives everything, including the display.
- Programmed over the 2x5 1.27 mm ST-LINK header (pinout below).

## Design decisions

- **Radar:** BGT60TR13C (BGT60TR13CE6327XUMA1, JLCPCB C3606641): 1 TX, 3 RX, antennas in the package. Chosen on
  2026-12-17 because JLCPCB stocks it (234 that day); the BGT60UTR11AIP it replaces was JLCPCB pre-order only. Future
  Electronics lists this orderable part as active; DigiKey lists the BGT60TR13CSWXUMA1 variant as obsolete, so buy
  enough for the builds you plan. Page numbers below are from datasheet V2.4.9 (2023-11-21).
  - I/O follows VDDD at 1.8 V, and every supply and I/O pin has an absolute maximum of 2.0 V (Table 4, p.11), so every
    signal goes through a level shifter.
  - Needs a 75 to 85 MHz (not 78 MHz) 1.8 V CMOS clock with 1 ps phase jitter (12 kHz to 20 MHz) and rise/fall of
    2 ns or less (p.12, Table 54 p.82). The board uses 80 MHz.
  - 1.8 V supplies draw up to 230 mA (Table 6, p.12). VDDLF needs 3.3 V for the full 5.5 GHz chirp (Table 54, p.82).
  - SPI runs up to 50 MHz at VDDD 1.71 to 1.89 V (Table 47, p.69). FIFO is 8192 words of 24 bits (p.6).
  - Package PG-VF2BGA-40-1: 6.5 x 5.0 mm, 40 balls, 0.5 mm pitch, all on the perimeter (Fig 82, p.109). JLCPCB
    requires X-ray inspection for it. The datasheet gives no land pattern: the footprint uses 0.275 mm NSMD pads, as in
    Infineon's land pattern for the same VF2BGA family.
  - The antennas sit in the top side of the package (Fig 80, p.108), so on the underside it looks straight down at the
    lid. The housing has an open window under it.
  - Every supply needs less than 20 uVpp of noise from 20 to 700 kHz (Table 5, p.11). The 3.3 V buck-boost runs in
    forced PWM for that reason.
- **Fast chirps for close targets:** at 400 MHz/us, a target at 5 cm gives a 133 kHz beat and the lid at 1.5 cm gives
  40 kHz. The BGT60TR13C's high-pass filter options are 20, 40, 70 and 80 kHz (Table 56, p.88) and its anti-alias
  filter sits at 500 kHz (Table 58). Plan on 80 kHz. 400 MHz/us is the chip's maximum chirp slope (Table 54, p.82).
- **Mouse sensors:** one each side of the radar, 5 cm apart in the simulation. Farther apart measures twist better, so
  use the space the 108 mm board gives. They are randware.us PMW3360 breakout boards (23.5 x 33 mm, 1.6 mm thick,
  8 pins at 2.54 mm: GND, VIN, nCS, MISO, MOSI, SCLK, MOTION, nRESET).
  - They sit 68 mm apart in pockets in the housing floor, under the main board. The lens flange sits 2.4 mm above the
    surface (2.2 to 2.6 mm works), so each breakout's PCB bottom is 5.80 mm above it and its top 7.40 mm (PMW3360
    datasheet v1.50 Fig 4, p.6, and Table 3, p.14). The main board sits 11.4 mm above the surface, over them.
  - JP1 on each breakout bridged 1-2 for 3.3 V logic; VIN from +3V3 (3.6 V max), so no level shifter. SPI is limited
    to 2 MHz. The sensor draws 16 to 37 mA running and 10 uA in shutdown (p.16), so VIN is not switched.
  - J5 and J6 on the main board are 8 plated holes each, over the breakout headers, for wires. No part is fitted there.
- **No gyro:** simulation showed it only helps when the two mouse sensors disagree by several percent.
- **Display touch lines are pulled up to 5 V** on the display module. Put CTP_SDA and CTP_SCL on 5 V-tolerant STM32 pins,
  and let the STM32 enable the 5 V boost so those lines are never at 5 V while the STM32 is unpowered.
- **Display backlight pin (LED):** drive it from an STM32 PWM pin. Do not leave it floating.
- **Display orientation:** the panel looks best from the short edge opposite its header, so that edge faces the user and
  the image is flipped in software.
- **Radar and all other chips on the underside**, display header on top.
- **Board:** 4 layers, 1.6 mm, the same 108 x 60.88 mm outline as the display, with M3 holes that line up with the
  display's. Stack: top (display side, routing), In1 (routing and a 3.3 V pour), In2 (solid GND), bottom (all chips).
  - Net classes (track / gap): Default 0.15 / 0.127 mm, Power 0.3 / 0.15, HighCurrent 0.4 / 0.15, USB 0.25 / 0.15.
    fmcw_radar.kicad_dru relaxes the gap only around U7 (X2SON, 0.09 mm) and between U4's own pads (0.12 mm).
  - Vias: 0.3 mm drill everywhere, JLCPCB's standard price. 0.45 mm pad on signals, 0.6 mm on power and ground.
  - The three power converters are laid out by hand after TI's layout examples. TPS63802 MODE is tied to EN, so it
    runs in forced PWM whenever it is on.
  - The display covers the whole top side, so the title and JLCPCB's order-number marker sit in the battery bay there.
  - The schematic is generated by a script (wired, no global labels, sheet pins between pages); after any change,
    run ERC and compare the netlist with the board before ordering.
- **Housing:** mechanical/housing. The floor doubles as PixArt's base plate (datasheet p.10) for the breakouts'
  lenses. Its script works in a right-handed frame with z up, so board y is flipped (y = 60.88 - y_board). The
  breakouts' hole positions and lens position are not published: each is clamped by two M2 screws at its short edges,
  and LENS_DX/LENS_DY in housing.py must be set from a real board before printing.

## Schematic and layout preferences

- KiCad. Use the zigzag (US) resistor symbol, such as `Device:R_US`.
- Every top-side GND pad gets its own via to the ground plane.
- No thermal reliefs on pours. Solid pad connections.
- Use net classes for power and signal widths, and keep each trace one width along its whole length unless it
  physically can't be.

ST-LINK header, 2x5 1.27 mm:

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | NRST | 2 | SWCLK |
| 3 | NC | 4 | SWDIO |
| 5 | GND | 6 | GND |
| 7 | 3.3 V | 8 | 3.3 V |
| 9 | NC | 10 | NC |

## Still open

Check these against the datasheets before ordering:

- [x] Clock jitter: TROQ's RO series datasheet gives 1 ps max from 12 kHz to 20 MHz, which meets Infineon's 1 ps
  (BGT60TR13C datasheet V2.4.9, p.12).
- [x] RO80000120 supply voltage: JLCPCB's listing for C19173204 gives a 1.8 to 3.3 V supply (checked 2026-12-17).
  The TROQ RO series sheet doesn't decode the part number. The board powers it from the 1.8 V radar rail, so it can't
  drive OSC_CLK past its 2.0 V limit (Table 4, p.11).
- [ ] RO80000120 rise/fall time: the BGT60TR13C wants 2 ns or less on its reference clock (Table 54, p.82). The TROQ
  series sheet doesn't give it for this part.
- [ ] Infineon's product pages quote a minimum range that is not in the datasheet. Find it for the BGT60TR13C; closer
  targets may not work.
- [x] The radar radiates from the top of the package (Fig 80, p.108). The datasheet gives no board keepout.
- [x] Radar chip in stock: BGT60TR13C, 234 at JLCPCB on 2026-12-17. End-of-life risk noted above.
- [ ] Radar decoupling: only VDDA 1 uF (Cb1) and VAREF 470 nF (Cb2) come from the datasheet (Fig 69, p.90). Infineon's
  application board, the reference for every specified value, is "available on request" (p.11). Compare against it.
- [ ] Measure a PMW3360 breakout: lens centre and header position relative to its outline. Set LENS_DX/LENS_DY in
  mechanical/housing/housing.py, and check the breakout's header lies under J5/J6.
- [ ] Battery connector: kept C295747 (JST PH 2-pin SMD). The local JLCPCB snapshot (2026-11-24) lists 36,072 in stock,
  but parts.csv recorded 3 on 2026-12-17. Check live, and check the polarity of the chosen LiPo.
- [ ] JLCPCB placement preview: check every part's rotation on both sides before paying (hardware/fab/README.md).
- [ ] Compare a real display with docs/display.md before ordering the board. The board and housing assume header pin 1
  at the top edge (y = 13.93 mm on the board) and a visible area centred on the module.
- [ ] The simulations model one RX channel, as on the BGT60UTR11AIP. The BGT60TR13C has three; one is enough to
  reproduce them, and the other two are unused so far.

## Rules

- Label simulated results as simulated, in figures and in text. Nothing has been measured yet.
- Keep the README status and roadmap current.
- Check JLCPCB stock live before relying on hardware/parts.csv.
