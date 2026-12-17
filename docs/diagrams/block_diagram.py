"""System block diagram."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
BG, FG, DIM = "#0d1117", "#e6edf3", "#9aa7b5"
CY, OR, GR, RD, PU = "#35d6ff", "#ffb061", "#7ee787", "#ff7b7b", "#c4a7ff"
plt.rcParams["font.family"] = "DejaVu Sans"
fig, ax = plt.subplots(figsize=(15.5, 10.4), facecolor=BG); fig.subplots_adjust(0.01, 0.01, 0.99, 0.99)
ax.set_xlim(0, 155); ax.set_ylim(0, 104); ax.axis("off")
def panel(x, y, w, h, t, s, c, tx=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=2", fc="#10161f", ec=c, lw=1.6, ls=(0, (5, 3)), zorder=1))
    ax.text(x + tx, y + h - 2.2, t, color=FG, fontsize=13, weight="bold", va="top", zorder=3); ax.text(x + tx, y + h - 5.6, s, color=DIM, fontsize=10, va="top", zorder=3)
def box(x, y, w, h, t, part, note, c):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.1", fc="#1a212c", ec=c, lw=2, zorder=4)); n = note.count("\n")
    cy = y + h / 2 + (2.6 + .9 * n if note else 1.4)
    ax.text(x + w / 2, cy, t, color=FG, fontsize=12, weight="bold", ha="center", va="center", zorder=5)
    ax.text(x + w / 2, cy - 2.9, part, color=c, fontsize=10, ha="center", va="center", zorder=5)
    if note: ax.text(x + w / 2, cy - 5 , note, color=DIM, fontsize=9.3, ha="center", va="top", zorder=5, linespacing=1.3)
def arrow(pts, c, style="-|>", lw=2):
    ax.plot(*zip(*pts[:-1]), color=c, lw=lw, zorder=3, solid_capstyle="butt") if len(pts) > 2 else None
    ax.annotate("", pts[-1], pts[-2], arrowprops=dict(arrowstyle=style, color=c, lw=lw, shrinkA=0, shrinkB=0), zorder=3)
def tag(x, y, s, c=FG, ha="center"): ax.text(x, y, s, color=c, fontsize=9.6, ha=ha, va="center", zorder=6, bbox=dict(fc=BG, ec="none", pad=1.6), linespacing=1.25)


ax.text(3, 100.5, "Hand-slid 60 GHz imaging radar: block diagram", color=FG, fontsize=19, weight="bold", va="center")
panel(3, 81.5, 149, 14.5, "", "", PU)
box(46, 83.3, 46, 10.9, '4.0" touch display', "Hosyond ST7796S, 480 x 320", "plugs in on top, 14-pin header", PU)
ax.text(96, 90.5, "Plugs in by hand", color=FG, fontsize=11, weight="bold", va="center"); ax.text(96, 87, "No second processor", color=DIM, fontsize=10, va="center")
panel(3, 5, 149, 68, "", "", CY)
ax.text(150, 70.3, "Main board, everything soldered by JLCPCB", color=FG, fontsize=13, weight="bold", va="center", ha="right")
box(8, 57.5, 30, 11.5, "USB-C + battery plug", "TYPE-C-31-M-12", "3.7 V LiPo", GR)
box(8, 43, 30, 11, "Charger", "BQ25185DLHR", "charges and powers at once", GR)
box(8, 29, 30, 10.5, "3.3 V buck-boost", "TPS63802DLAR", "", GR)
box(8, 10.5, 13.8, 13.5, "1.8 V", "TPS7A2018", "radar, clock", GR); box(24.2, 10.5, 13.8, 13.5, "1.9 V", "TLV70019", "mouse\nsensors", GR)
box(46, 56.5, 20, 11.5, "5 V boost", "TPS61023", "switched on by STM32", GR)
box(56, 33, 36, 20, "STM32H743VIT6", "480 MHz, 1 MB RAM", "reads radar and sensors,\nbuilds the image,\ndrives the display", CY)
box(103.5, 43, 20.5, 11, "Level shift", "2x SN74AXC4T774", "3.3 V to 1.8 V", FG)
box(130.5, 40, 18.5, 16, "60 GHz radar", "BGT60TR13C", "58 to 63.5 GHz,\nantennas inside", CY)
box(130.5, 25.5, 18.5, 9.5, "80 MHz clock", "TXC 7X80000600", "", FG)
box(103.5, 25.5, 20.5, 9.5, "ST-LINK header", "2x5, 1.27 mm", "", FG)
box(46, 10, 27, 13, "Mouse sensor 1", "PMW3360DM-T2QU", "lens drops in, no solder", OR); box(77, 10, 27, 13, "Mouse sensor 2", "PMW3360DM-T2QU", "lens drops in, no solder", OR)
ax.text(108, 16.5, "one each side of the\nradar, facing down", color=DIM, fontsize=10, va="center")
arrow([(23, 57.5), (23, 54)], GR); arrow([(23, 43), (23, 39.5)], GR)
arrow([(14.9, 29), (14.9, 24)], GR); arrow([(31.1, 29), (31.1, 24)], GR)
arrow([(38, 48.5), (42, 48.5), (42, 62.2), (46, 62.2)], GR)
arrow([(55, 68), (55, 83.3)], GR); tag(55, 77.2, "5 V", GR)
arrow([(38, 36.5), (56, 36.5)], GR); tag(47, 36.5, "3.3 V", GR)
arrow([(80, 53), (80, 83.3)], PU, "<|-|>"); tag(83, 77.2, "SPI image, I2C touch (5 V pull-ups)", PU)
arrow([(92, 48.5), (103.5, 48.5)], CY, "<|-|>"); arrow([(124, 48.5), (130.5, 48.5)], CY, "<|-|>"); tag(113.75, 57.5, "SPI, up to 50 MHz", CY)
arrow([(139.75, 35), (139.75, 40)], FG); arrow([(103.5, 34.2), (92, 34.2)], FG)
arrow([(64, 23), (64, 33)], OR, "<|-|>"); arrow([(85, 23), (85, 33)], OR, "<|-|>"); tag(74.5, 27.6, "SPI", OR)
fig.savefig(Path(__file__).resolve().parents[1] / "images" / "block_diagram.png", dpi=120, facecolor=BG)
