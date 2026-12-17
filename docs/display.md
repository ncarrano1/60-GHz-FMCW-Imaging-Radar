# Display

Hosyond 4.0" 320x480 capacitive touch SPI module. It appears to be the same module as the MSP4031 documented on
[LCDwiki](https://www.lcdwiki.com/4.0inch_Capacitive_SPI_Module_ST7796), and the details below come from there. Check them
against a real unit before ordering the board.

| | |
|---|---|
| Panel | TN, 320x480, 300 cd/m² typical |
| Display driver | ST7796S, 4-wire SPI |
| Touch controller | FT6336U, I2C |
| Supply | 5 V recommended. 3.3 V works with a slightly dimmer backlight |
| Power | 0.5 W |

## Header

14 pins, 2.54 mm pitch, pointing out of the back.

| Pin | Name | Notes |
|---|---|---|
| 1 | VCC | 5 V |
| 2 | GND | |
| 3 | LCD_CS | Active low |
| 4 | LCD_RST | Active low |
| 5 | LCD_RS | High for data, low for commands |
| 6 | SDI (MOSI) | Shared with the SD slot |
| 7 | SCK | Shared with the SD slot |
| 8 | LED | Backlight, high is on, PWM dims it. Don't leave it floating |
| 9 | SDO (MISO) | Shared with the SD slot |
| 10 | CTP_SCL | **Pulled up to VCC (5 V) through 10k on the module** |
| 11 | CTP_RST | Active low |
| 12 | CTP_SDA | **Pulled up to VCC (5 V) through 10k on the module** |
| 13 | CTP_INT | Goes low on touch |
| 14 | SD_CS | Leave open if the SD slot isn't used |

LCD_CS, LCD_RST, LCD_RS, MOSI, SCK, CTP_RST and SD_CS go through a 74LVC245 running at 3.3 V on the module.

## Dimensions

| | mm |
|---|---|
| Module outline | 60.88 x 108.00 |
| Thickness | 14.80 with header, 6.45 without |
| Mounting holes | Four, 3.2 diameter |
| Hole spacing | 54.88 x 102.00 |
| Header row | 33.02 long, centered on one short edge, 2.00 in from the edge |
| Visible area | 55.68 x 83.52 |
