# Project notes for Claude

Hand-slid 60 GHz FMCW imaging radar. Read README.md for the concept. This file holds the design decisions and
rules to follow when working on the hardware or firmware.

## Requirements

- Assembled by JLCPCB, except the plug-in display, the two drop-in LM19-LSI lenses and the two PMW3360 sensors,
  which are soldered by hand after the board arrives (decided 2026-12-17; steps in hardware/fab/README.md).
- No motors, gantry or external tracking.
- The optical sensors sit directly on the board, not on breakouts.
- One processor: the STM32 drives everything, including the display.
- Programmed over the 2x5 1.27 mm ST-LINK header (pinout below).

## Design decisions

- **Radar:** BGT60UTR11AIP, 1 TX and 1 RX. Do not switch to the BGT60TR13C, which is end of life.
  - I/O is 1.8 V with an absolute maximum of 2.0 V on VDDIO, so every signal goes through a level shifter.
  - Needs an 80 MHz 1.8 V CMOS clock with about 1 ps phase jitter (12 kHz to 20 MHz).
  - 1.8 V supplies draw up to about 220 mA. VDDLF needs 3.3 V.
  - SPI runs up to 50 MHz. FIFO is 2048 words of 24 bits.
  - Package is 4.05 x 4.05 mm, 28 balls, 0.5 mm pitch. JLCPCB requires X-ray inspection for it.
  - The antennas radiate from the top (mold) side of the package (datasheet V1.4 Fig 54, p.121), so on the underside
    it looks straight down at the lid. The housing has an open window under it.
  - SPI timing is only specified at VDDIO 1.08 to 1.32 V (Table 26, p.87). We run VDDIO at 1.8 V, which the chip allows.
  - Every supply needs less than 20 uVpp of noise from 20 kHz to 1 MHz (Table 6, p.12). The 3.3 V buck-boost runs in
    forced PWM for that reason.
- **Fast chirps for close targets:** at 400 MHz/us, a target at 5 cm gives a 133 kHz beat and the lid at 1.5 cm gives
  40 kHz. The chip's high-pass filter options are 20, 40, 80, 140 and 160 kHz. Plan on 80 kHz.
- **Mouse sensors:** one each side of the radar, 5 cm apart in the simulation. Farther apart measures twist better, so
  use the space the 108 mm board gives. Through-hole parts, body on top, looking down through a board cutout.
  - The board places them 68 mm apart. The lens flange sits 2.4 mm above the surface, the PCB must be 1.60 mm thick and
    its top sits 7.40 mm above the surface (PMW3360 datasheet v1.50 Fig 4, p.6, and Table 3, p.14).
  - VDDIO accepts 1.8 to 3.6 V (Table 3, p.14), so the sensors talk to the STM32 at 3.3 V with no level shifter.
    SPI is limited to 2 MHz.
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
- **Housing:** mechanical/housing. The floor doubles as PixArt's base plate (datasheet p.10). Its script works in a
  right-handed frame with z up, so board y is flipped (y = 60.88 - y_board).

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
  (BGT60UTR11AIP datasheet V1.4, Table 6, p.13).
- [x] RO80000120 supply voltage: JLCPCB's listing for C19173204 gives a 1.8 to 3.3 V supply (checked 2026-12-17).
  The TROQ RO series sheet doesn't decode the part number. The board powers it from the 1.8 V radar rail, so it can't
  drive OSC_CLK past its 2.0 V limit (Table 5, p.12).
- [ ] Infineon lists a 0.2 m minimum range for the radar. It is not in datasheet V1.4, so it must come from another
  document. Closer targets may not work.
- [x] The radar radiates from the top of the package (Fig 54, p.121). The datasheet gives no board keepout; it says the
  housing changes the antenna behaviour and asks for an end-of-line test (p.125).
- [x] PMW3360: lens flange 2.4 mm above the surface (Table 3, p.14), PCB 1.60 mm (Fig 4, p.6), board cutout per Fig 3
  (p.5, built into the footprint), VDDIO 1.8 to 3.6 V (Table 3, p.14).
- [x] PMW3360 assembly: soldered by hand instead of PixArt's shielded wave soldering (p.11). Both footprints are marked
  "exclude from position files", so they are not in the JLCPCB BOM or placement file. Leads take 260 C for 7 s at most
  (p.14), and Fig 4 (p.6) puts the top of the package 2.41 mm above the top of the board.
- [ ] Radar decoupling: only VDDAD 1 uF and VAREF 470 nF come from the datasheet (Fig 46, p.108). Infineon's application
  board schematic is "available on request". Compare against it before ordering.
- [ ] Battery connector: kept C295747 (JST PH 2-pin SMD). The local JLCPCB snapshot (2026-11-24) lists 36,072 in stock,
  but parts.csv recorded 3 on 2026-12-17. Check live, and check the polarity of the chosen LiPo.
- [ ] The radar chip is a JLCPCB pre-order part. Its price and lead time are not final.
- [ ] JLCPCB placement preview: check every part's rotation on both sides before paying (hardware/fab/README.md).
- [ ] Compare a real display with docs/display.md before ordering the board. The board and housing assume header pin 1
  at the top edge (y = 13.93 mm on the board) and a visible area centred on the module.

## Rules

- Label simulated results as simulated, in figures and in text. Nothing has been measured yet.
- Keep the README status and roadmap current.
- Check JLCPCB stock live before relying on hardware/parts.csv.
