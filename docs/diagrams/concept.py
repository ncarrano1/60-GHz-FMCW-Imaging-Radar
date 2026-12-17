"""Concept drawing: side view of the scanner on a box, and the underside of the board."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon

BG, FG, DIM, CY, OR = "#0d1117", "#e6edf3", "#9aa7b5", "#35d6ff", "#ffb061"
OUT = Path(__file__).resolve().parents[1] / "images" / "concept.png"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": FG, "font.size": 11})


def box(ax, x, y, w, h, fc, ec, r=.8, lw=1.3, z=5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, zorder=z))


def label(ax, s, at, to):
    ax.plot([at[0], to[0]], [at[1], to[1]], color=DIM, lw=1, zorder=12)
    ax.plot(*at, "o", ms=3.5, color=FG, zorder=13)
    ax.text(to[0] + 1, to[1], s, va="center", zorder=12)


fig = plt.figure(figsize=(15, 5.6), facecolor=BG)
a = fig.add_axes([.01, .02, .60, .82]); a.set_xlim(-72, 112); a.set_ylim(-60, 32); a.set_aspect("equal"); a.axis("off")
a.add_patch(Polygon([(-3, 2.5), (3, 2.5), (34, -44), (-34, -44)], fc=CY, alpha=.13, zorder=1))
box(a, -54, 6, 108, 1.8, "#14532d", "#2f9e5b", .4)                                  # main board
box(a, -54, 17, 108, 1.6, "#1b1f27", "#9aa7b5", .3); box(a, -46, 18.6, 92, 4, "#49a5ea", "#9fd0ff", .5)  # display
box(a, 49, 7.8, 3, 9.2, "#39424f", "#9aa7b5", .3)                                   # header
box(a, -3, 4.6, 6, 1.4, "#1b1f27", CY, .2, 2)                                        # radar
for x in (-30, 20): box(a, x, 2.8, 10, 8.4, "#1b1f27", OR, .4, 2, 6)                # mouse sensors through the board
for x in (-53, 48): box(a, x, .6, 5, 5.4, "#39424f", "#9aa7b5", .6)                 # feet
box(a, -66, -1.4, 132, 2, "#8a6a42", "#c79a63", .3, 1.3, 6)
for x in (-66, 64): box(a, x, -55, 2, 54, "#8a6a42", "#c79a63", .3, 1.3, 2)
box(a, -66, -57, 132, 2, "#8a6a42", "#c79a63", .3, 1.3, 2)
box(a, -26, -45, 52, 4, "#8d99a8", "#dfe6ee", 1.5, 1.4, 4)
label(a, "4.0\" touch display", (46, 20.6), (71, 20.6)); label(a, "main board", (53, 6.9), (71, 12))
label(a, "mouse sensors, one each side", (30, 4.4), (71, 4)); label(a, "lid of a closed box", (62, -.4), (71, -5))
label(a, "radar beam", (14, -22), (71, -22)); label(a, "hidden object", (26, -43), (71, -43))
a.text(-20, 28.5, "slide by hand", ha="center")
for s in (1, -1): a.annotate("", (-20 + s * 34, 28.5), (-20 + s * 14, 28.5), arrowprops=dict(arrowstyle="-|>", color=FG, lw=1.6))

b = fig.add_axes([.64, .02, .35, .82]); b.set_xlim(-60, 60); b.set_ylim(-42, 40); b.set_aspect("equal"); b.axis("off")
box(b, -54, -30.5, 108, 61, "#14532d", "#2f9e5b", 4)
for x in (-48, 48):
    for y in (-24.5, 24.5): b.add_patch(Circle((x, y), 3.6, fc="#39424f", ec="#9aa7b5", zorder=6))
box(b, -2, -2, 4, 4, "#1b1f27", CY, .3, 2); b.text(0, -7.5, "radar chip", ha="center", zorder=9)
for x, s in ((-25, "mouse sensor 1"), (25, "mouse sensor 2")):
    box(b, x - 5, -8, 10, 16, "#1b1f27", OR, .8, 2); b.add_patch(Circle((x, 0), 2, fc="#ff5d5d", ec="#ffd0d0", zorder=7))
    b.text(x, -13, s, ha="center", zorder=9)
b.annotate("", (-54, -35), (54, -35), arrowprops=dict(arrowstyle="<|-|>", color=DIM)); b.text(0, -39.5, "about 108 x 61 mm, same as the display", ha="center", color=DIM)
fig.text(.03, .915, "Side view", fontsize=15, weight="bold"); fig.text(.665, .915, "Underside", fontsize=15, weight="bold")
fig.text(.985, .915, "Concept, not to scale", color=DIM, ha="right")
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=120, facecolor=BG)
