# Project notes for Claude

Hand-slid 60 GHz FMCW imaging radar. Read README.md for the concept. This file holds the design decisions and
rules to follow when working on the hardware or firmware.

## Requirements

- Assembled by JLCPCB, except the plug-in display and the two PMW3360 sensor breakout boards, which are wired in by
  hand (steps in hardware/fab/README.md).
- No motors, gantry or external tracking.
- The optical sensors are randware.us PMW3360 breakout boards, bought on eBay (sensor, regulator and LM19-LSI lens fitted) in the housing
  floor under the main board, wired to it. Decided 2026-12-17, after JLCPCB cancelled a pre-order of the bare
  PMW3360DM-T2QU (C20612443) because it could not source the part.
- One processor: the STM32 drives everything, including the display.
- Programmed over the 2x5 1.27 mm ST-LINK header (pinout below).

## Design decisions

- **Radar:** BGT60TR13C (BGT60TR13CE6327XUMA1, JLCPCB C3606641): 1 TX, 3 RX, antennas in the package. Chosen on
  2026-12-17 because JLCPCB stocks it (234 that day); the BGT60UTR11AIP it replaces was JLCPCB pre-order only.
  Infineon's product page marks the BGT60TR13C end of life, so buy enough for the builds you plan. Page numbers
  below are from datasheet V2.4.9 (2023-11-21); "UG091722" is Infineon's BGT60TR13C shield user guide, rev 2.50.
  - I/O follows VDDD at 1.8 V, and every supply and I/O pin has an absolute maximum of 2.0 V (Table 4, p.11), so every
    signal goes through a level shifter.
  - Needs a 75 to 85 MHz (not 78 MHz) 1.8 V CMOS clock, 45 to 55 % duty, 1 ps phase jitter (12 kHz to 20 MHz)
    (Table 5, p.12). The datasheet gives two rise/fall limits: 6 ns (Table 5, p.12) and 2 ns (Table 54, p.82).
  - Clock: TXC 7X80000600 (C5203597), 80 MHz, 1.8 V, 1.0 ps max jitter, 45 to 55 % duty, 5 ns max rise/fall at
    15 pF. It meets 6 ns, not 2 ns; no in-stock 1.8 V part met both 2 ns and 1 ps. It drives OSC_CLK through
    150 ohm, as on Infineon's shield (UG091722 Fig 7, p.10), which slows the edge further. The guide says to tune that
    resistor on the real board: higher if a ghost target shows at short range, lower if phase noise is poor.
  - Decoupling copies the shield's pi filters (UG091722 Fig 6, p.9): 10 uF, ferrite, then 1 to 10 uF at the ball, one
    filter per domain plus one for the oscillator. Ferrites must carry 200 mA below 0.25 ohm (p.9): TDK
    MPZ1608S601A (C107335), 1 A. VAREF 470 nF is Cb2 in the datasheet (Fig 69, p.90).
  - Infineon's product page gives a 0.2 to 15 m detection range and 90 degree field of view. The 0.2 m minimum is not
    in the datasheet; the lid sits closer than that, so the fast-chirp plan below matters.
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
  - The display covers the whole top side, so the title sits in the battery bay there. There is no JLCPCB
    order-number marker (removed 2026-12-17): ask JLCPCB to leave the order number off when ordering.
  - Every fitted part has a 3D model. KiCad 10 ships none for U6, U7, X1, J1, J2 and SW1, so
    hardware/kicad/lib/make_3d_models.py builds simple ones (radar.3dshapes) from each footprint's outline and the
    datasheet heights, and those footprints are copies in the project library that point to them. U2 and U3 use
    KiCad's Texas DLH0010A and 2 x 3 mm WSON-10 models. J5/J6 have none: nothing is fitted there.
  - The schematic is generated by a script (wired, no global labels, sheet pins between pages); after any change,
    run ERC and compare the netlist with the board before ordering.
- **Housing:** mechanical/housing. The floor doubles as PixArt's base plate (datasheet p.10) for the breakouts'
  lenses. Its script works in a right-handed frame with z up, so board y is flipped (y = 60.88 - y_board). The
  breakouts' hole positions and lens position are not published, so each pocket fits the 33 x 23.5 mm outline from the
  seller's listing with 0.5 mm of play, the lens opening is 2 mm larger all round, and two M2 screws with washers
  clamp the board edge (one at the short edge facing the radar, one at the outer end of the free long edge).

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

- [x] Clock jitter: the TXC 7X80000600 gives 1.0 ps max from 12 kHz to 20 MHz, which meets Infineon's 1 ps
  (BGT60TR13C datasheet V2.4.9, Table 5, p.12).
- [x] Clock supply: the 7X80000600 is a 1.8 V part, fed from the 1.8 V rail through its own filter (UG091722 Fig 7,
  p.10), so it can't drive OSC_CLK past the 2.0 V limit (Table 4, p.11).
- [ ] Clock rise/fall: 5 ns max meets Table 5's 6 ns but not Table 54's 2 ns (p.82). Infineon's own shield slows the
  edge with 150 ohm. On the first board, measure phase noise and check the range-Doppler map for a ghost target,
  and tune R21 as UG091722 p.10 says.
- [x] Minimum range: Infineon's product page gives 0.2 m (not in the datasheet). Closer targets may not work.
- [x] The radar radiates from the top of the package (Fig 80, p.108). The datasheet gives no board keepout.
- [x] Radar chip in stock: BGT60TR13C, 234 at JLCPCB on 2026-12-17. Infineon marks it end of life.
- [x] Radar decoupling: copied from Infineon's shield, UG091722 Fig 6 (p.9) and Fig 7 (p.10).
- [x] PMW3360 sensor: JLCPCB cancelled the pre-order (could not source it), so the breakouts stay.
- [ ] Check a real breakout: its header row should lie under J5/J6, and its lens should sit within 2 mm of the board
  centre (the housing's margin). If it is farther off, set LENS_DX/LENS_DY in mechanical/housing/housing.py and
  reprint the base.
- [x] Battery connector: XYECONN XY-S2B-PH-SM4 (C51940124, 685 in stock on 2026-12-17), a JST S2B-PH-SM4-TB
  equivalent. Its datasheet gives the same 2.00 mm pitch and 5.75 mm pin-to-tab spacing as the JST footprint, with
  the tabs 0.05 mm closer in, well inside the pads. JST's C295747 had none. Check the LiPo lead's
  polarity with a meter before plugging it in: pin 1 is +BATT.
- [x] JLCPCB placement preview: the placement file corrects for JLCPCB's footprint orientations and centres
  (hardware/fab/jlcpcb_bom_cpl.py); checked part by part in the preview on 2026-12-17. Only J2 can't be checked
  there (no model in JLCPCB's library), so JLCPCB places it by hand.
- [ ] Compare a real display with docs/display.md before ordering the board. The board and housing assume header pin 1
  at the top edge (y = 13.93 mm on the board) and a visible area centred on the module.
- [ ] The simulations model one RX channel, as on the BGT60UTR11AIP. The BGT60TR13C has three; one is enough to
  reproduce them, and the other two are unused so far.

## Rules

- Label simulated results as simulated, in figures and in text. Nothing has been measured yet.
- Keep the README status and roadmap current.
- Check JLCPCB stock live before relying on hardware/parts.csv.
