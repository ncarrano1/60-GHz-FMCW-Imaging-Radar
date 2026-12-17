"""How many optical mouse sensors does the scanner need?

A mouse sensor reports motion in the board's own frame, so any twist of the hand bends the
estimated path. Two sensors a few centimeters apart also measure the twist. Runs in about a minute.
"""
import numpy as np
from scipy.ndimage import gaussian_filter1d

import radarsim as rs

SPACING = 0.05                                         # between the two sensors, radar midway, m
TWIST = np.deg2rad(5)                                  # largest hand twist
WALK = 0.05e-3                                         # sensor random walk, m per sqrt(10 cm). Assumed.

rng = np.random.default_rng(7)
scene = rs.Scene(rs.wrench(), rng)
path = rs.zigzag(rng)
n = len(path)
twist = gaussian_filter1d(rng.normal(size=n), 60)
twist *= TWIST / np.abs(twist).max()
A, B = np.array([SPACING / 2, 0]), np.array([-SPACING / 2, 0])


def rot(a, v):
    c, s = np.cos(a), np.sin(a)
    return np.stack([c * v[..., 0] - s * v[..., 1], s * v[..., 0] + c * v[..., 1]], -1)


def mouse(offset, scale):
    """Motion reported by a sensor mounted at `offset` from the radar."""
    p = path + rot(twist, np.tile(offset, (n, 1)))
    d = np.diff(p, axis=0)
    body = rot(-(twist[1:] + twist[:-1]) / 2, d)
    return body * (1 + scale) + rng.normal(size=body.shape) * WALK * np.sqrt(np.hypot(*d.T) / 0.1)[:, None]


def dead_reckon(b, heading, offset):
    """Radar path from one sensor's counts and a heading estimate. The start pose is known."""
    p0 = path[0] + rot(heading[0], offset)
    p = np.vstack([p0, p0 + np.cumsum(rot((heading[1:] + heading[:-1]) / 2, b), 0)])
    return p - rot(heading, np.tile(offset, (n, 1)))


def two_sensors(a, b):
    heading = np.r_[twist[0], twist[0] + np.cumsum((a - b)[:, 1] / SPACING)]
    return (dead_reckon(a, heading, A) + dead_reckon(b, heading, B)) / 2


ref = scene.image(path, path)


def report(name, est):
    img = scene.image(path, est)
    print("%-44s worst position error %5.1f mm   match %.2f"
          % (name, np.hypot(*(est - path).T).max() * 1e3, rs.match(img, ref)), flush=True)
    return img


a, b = mouse(A, 0.01), mouse(B, 0.01)
one = report("One sensor, twist not measured", dead_reckon(a, np.zeros(n), A))
est = two_sensors(a, b)
two = report("Two sensors, both reading 1 % high", est)
report("Two sensors, 2 % and 0 %", two_sensors(mouse(A, 0.02), mouse(B, 0.0)))
off = report("Two sensors, 3 % high and 3 % low", two_sensors(mouse(A, 0.03), mouse(B, -0.03)))

rs.panels([(one, "One mouse sensor", "cannot see the board twisting"),
           (two, "Two mouse sensors", "%.0f cm apart, both reading 1%% high" % (SPACING * 100)),
           (off, "Two badly matched sensors", "one reads 3% high, the other 3% low"),
           (ref, "Perfect tracking", "for comparison")],
          rs.IMAGES / "tracking.png", "Why the board has two mouse sensors",
          "Simulated hand scan with the board twisting up to 5 degrees. Not measured data.")

# What the display would show partway through, using only the tracking available at that moment
fig = rs.plt.figure(figsize=(15, 4.9), facecolor=rs.BG)
for i, f in enumerate((0.25, 0.5, 0.75, 1)):
    m = int(n * f)
    img = scene.image(path[:m], est[:m])
    ax = fig.add_axes([.015 + i * .247, .03, .23, .23 * 15 / 4.9])
    ax.imshow(20 * np.log10(img / img.max() + 1e-9), extent=(-9, 9, -9, 9), origin="lower",
              cmap=rs.CMAP, vmin=-20, vmax=0, interpolation="bicubic")
    if f < 1: ax.axhline(path[m - 1, 1] * 100, color="#7ee787", lw=1.6)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title("%d%% scanned" % (f * 100), loc="left", fontsize=12)
fig.text(.015, .925, "What the display would show during a scan", fontsize=16, weight="bold")
fig.text(.985, .93, "Simulated, two mouse sensors", color=rs.DIM, ha="right")
fig.savefig(rs.IMAGES / "live_display.png", dpi=110, facecolor=rs.BG)
