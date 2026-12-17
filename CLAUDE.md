# Project notes for Claude

Hand-slid 60 GHz FMCW imaging radar. Read README.md for the concept. This file holds the design decisions and
rules to follow when working on the hardware or firmware.

## Requirements

- Fully assembled by JLCPCB. The only exceptions are the plug-in display and the two drop-in LM19-LSI lenses.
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
- **Fast chirps for close targets:** at 400 MHz/us, a target at 5 cm gives a 133 kHz beat and the lid at 1.5 cm gives
  40 kHz. The chip's high-pass filter options are 20, 40, 80, 140 and 160 kHz. Plan on 80 kHz.
- **Mouse sensors:** one each side of the radar, 5 cm apart in the simulation. Farther apart measures twist better, so
  use the space the 108 mm board gives. Through-hole parts, body on top, looking down through a board cutout.
- **No gyro:** simulation showed it only helps when the two mouse sensors disagree by several percent.
- **Display touch lines are pulled up to 5 V** on the display module. Put CTP_SDA and CTP_SCL on 5 V-tolerant STM32 pins,
  and let the STM32 enable the 5 V boost so those lines are never at 5 V while the STM32 is unpowered.
- **Display backlight pin (LED):** drive it from an STM32 PWM pin. Do not leave it floating.
- **Display orientation:** the panel looks best from the short edge opposite its header, so that edge faces the user and
  the image is flipped in software.
- **Radar and all other chips on the underside**, display header on top.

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

- [ ] Clock jitter of the RO80000120 is not confirmed against Infineon's 1 ps requirement.
- [ ] Infineon lists a 0.2 m minimum range for the radar. Closer targets may not work.
- [ ] Which side of the radar package radiates, and its board keepout.
- [ ] PMW3360 lens height, board cutout and I/O voltage.
- [ ] Battery connector: the first choice (C295747) had only 3 in stock.
- [ ] Radar chip and PMW3360 are both JLCPCB pre-order parts. Their price and lead time are not final.
- [ ] Compare a real display with docs/display.md before ordering the board.

## Rules

- Label simulated results as simulated, in figures and in text. Nothing has been measured yet.
- Keep the README status and roadmap current.
- Check JLCPCB stock live before relying on hardware/parts.csv.
