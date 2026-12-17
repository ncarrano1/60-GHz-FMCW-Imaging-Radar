"""Can the radar be moved by hand instead of by a motorized stage?

Compares a motorized raster with hand-placed spots, waving in the air, and sliding on a flat
sheet, then measures how much position error the image survives. Runs in a few minutes.
"""
import numpy as np

import radarsim as rs

rng = np.random.default_rng(7)
scene = rs.Scene(rs.wrench(), rng)

n = int(round(2 * rs.HALF / rs.STEP)) + 1
grid = rs.square_grid(n)
ref = scene.image(grid + rng.normal(0, 5e-5, grid.shape), grid)

print("Position error tolerance (image match to the motorized scan)")
print("  error (mm rms)   in the air   on a flat sheet")
air = None
for e in (0.1, 0.3, 0.5, 1, 2):
    err = rng.normal(0, e * 1e-3, grid.shape)
    a = scene.image(grid + err, grid)                   # height and sideways error
    f = scene.image(grid + err * [1, 1, 0], grid)       # sideways only: the sheet fixes the height
    print("  %-14.1f   %.2f         %.2f" % (e, rs.match(a, ref), rs.match(f, ref)), flush=True)
    air = a

print("Separate spots, positions known perfectly")
spots = {}
for m in (10, 20, 40):
    g = rs.square_grid(m)
    spots[m] = scene.image(g, g)
    print("  %4d spots, %.1f mm apart: match %.2f" % (m * m, 2e3 * rs.HALF / (m - 1), rs.match(spots[m], ref)))

path = rs.zigzag(rng)
step = np.r_[0, np.hypot(*np.diff(path, axis=0).T)]
drift = np.cumsum(rng.normal(size=path.shape) * 0.1e-3 * np.sqrt(step / 0.1)[:, None], axis=0)
hand = scene.image(path, path * 1.01 + drift)           # 1 % scale error plus a random walk
worst = np.hypot(*drift.T).max() * 1e3
print("Slid by hand: %.1f m path, %d readings, drift up to %.1f mm, match %.2f"
      % (step.sum(), len(path), worst, rs.match(hand, ref)))

rs.panels([(spots[10], "Held in 100 separate spots", "positions known perfectly, %.1f cm apart" % (200 * rs.HALF / 9)),
           (air, "Waved in the air", "{:,} readings, position off by about 2 mm".format(len(grid))),
           (hand, "Slid by hand on a flat sheet", "mouse-style tracking, drifts up to %.1f mm" % worst),
           (ref, "Motorized scan", "{:,} readings, for comparison".format(len(grid)))],
          rs.IMAGES / "handheld_scan.png", "Can you skip the motors?",
          "Simulated 60 GHz images of a 14 cm wrench, 20 cm away. Not measured data.")
