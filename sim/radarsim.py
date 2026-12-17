"""Shared pieces of the imaging simulation: target, radar model, image formation, plot style.

Model: one transmitter and one receiver at the same point, a flat metal target, added noise.
Not modeled: the box lid, background reflections, transmitter leakage, real antenna patterns.
"""
import ctypes as ct
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from scipy.spatial import cKDTree
from shapely import affinity, contains_xy
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
IMAGES = HERE.parent / "docs" / "images"

# Radar: Infineon BGT60UTR11AIP
C0 = 299792458.0
F0, BW, NF = 57.4e9, 5.6e9, 32      # sweep start, bandwidth, frequency steps used
DF = BW / NF
NFFT = 512

# Scan
Z0 = 0.20                            # target distance, m
HALF = 0.105                         # half width of the scanned square, m
STEP = 1.5e-3                        # spacing of readings along a pass, m
SNR_DB = 5                           # per sample, before image formation

# Image
W, X0, PX = 181, -0.09, 1e-3


def _load():
    src, lib = HERE / "radar_core.c", HERE / "radar_core.so"
    if not lib.exists() or lib.stat().st_mtime < src.stat().st_mtime:
        subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fopenmp", "-shared", "-fPIC",
                        str(src), "-o", str(lib), "-lm"], check=True)
    return ct.CDLL(str(lib))


_lib = _load()
_f = lambda a: a.ctypes.data_as(ct.POINTER(ct.c_float))
_d = lambda a: a.ctypes.data_as(ct.POINTER(ct.c_double))


def wrench():
    """14 cm open-end wrench outline, in meters."""
    jaw = affinity.rotate(box(-0.10, -0.0075, -0.056, 0.0075), 15, origin=(-0.058, 0))
    head = Point(-0.058, 0).buffer(0.018, 48).difference(jaw)
    body = unary_union([head, box(-0.045, -0.0065, 0.05, 0.0065), Point(0.058, 0).buffer(0.014, 48)])
    ring = Point(0.058, 0).buffer(0.007, 32)
    return affinity.rotate(Polygon(body.exterior).difference(ring), 28, origin=(0, 0))


class Scene:
    """A flat target facing the radar, tilted 2 degrees, with 0.08 mm surface roughness."""

    def __init__(self, shape, rng, tilt_deg=2, grid=0.8e-3):
        self.rng = rng
        g = np.arange(-0.08, 0.08, grid)
        X, Y = np.meshgrid(g, g)
        m = contains_xy(shape, X, Y)
        x, y, t = X[m], Y[m], np.deg2rad(tilt_deg)
        z = Z0 + np.tan(t) * x + rng.normal(0, 8e-5, len(x))
        self.pts = np.column_stack([x, y, z]).astype(np.float32)
        self.normal = np.array([np.sin(t), 0, -np.cos(t)], np.float32)

    def image(self, true, assumed):
        """Measure from the `true` positions, then focus as if taken from the `assumed` ones."""
        true, assumed = _xyz(true), _xyz(assumed)
        n = len(true)
        o = np.zeros((n, NF, 2), np.float32)
        _lib.echo(len(self.pts), _f(self.pts), _f(self.normal), n, _d(true), NF,
                  ct.c_double(F0), ct.c_double(DF), _f(o))
        raw = o[..., 0] + 1j * o[..., 1]
        s = np.sqrt(np.mean(np.abs(raw) ** 2)) * 10 ** (-SNR_DB / 20) / np.sqrt(2)
        raw = raw + s * (self.rng.normal(size=raw.shape) + 1j * self.rng.normal(size=raw.shape))
        rc = np.fft.ifft(raw * np.hamming(NF), NFFT, axis=1)
        rc = np.ascontiguousarray(np.stack([rc.real, rc.imag], -1).astype(np.float32))
        img = np.zeros((W, W, 2), np.float32)
        _lib.backproject(n, _d(assumed), _f(_coverage_weights(assumed)), NFFT,
                         ct.c_double(C0 / (2 * DF * NFFT)), _f(rc), ct.c_double(F0), W,
                         ct.c_double(X0), ct.c_double(PX), ct.c_double(Z0), _f(img))
        return np.hypot(img[..., 0], img[..., 1])


def _xyz(p):
    p = np.asarray(p, float)
    if p.shape[1] == 2:
        p = np.column_stack([p, np.zeros(len(p))])
    return np.ascontiguousarray(p)


def _coverage_weights(pos):
    """Even out places that were scanned more densely than others."""
    k = min(9, len(pos) - 1)
    w = cKDTree(pos[:, :2]).query(pos[:, :2], k=k)[0][:, -1] ** 2
    w = np.minimum(w, np.percentile(w, 95))
    return (w / w.mean()).astype(np.float32)


def square_grid(n):
    q = np.linspace(-HALF, HALF, n)
    a, b = np.meshgrid(q, q)
    return np.column_stack([a.ravel(), b.ravel(), np.zeros(a.size)])


def zigzag(rng, passes=110):
    """Back-and-forth path made by hand: uneven pass spacing plus a slow wobble."""
    x = np.arange(-HALF, HALF + 1e-6, STEP)
    out = []
    for i, y in enumerate(np.linspace(-HALF, HALF, passes)):
        xx = x if i % 2 else x[::-1]
        a, b = rng.uniform(0, 2 * np.pi, 2)
        wob = rng.normal(0, 4e-4) + 6e-4 * np.sin(35 * xx + a) + 3e-4 * np.sin(90 * xx + b)
        out.append(np.column_stack([xx, y + wob]))
    return np.vstack(out)


def match(a, b):
    """Correlation between two images. 1.00 means identical."""
    return np.corrcoef(a.ravel(), b.ravel())[0, 1]


# ---------------------------------------------------------------- plot style
BG, FG, DIM = "#0d1117", "#e6edf3", "#9aa7b5"
CMAP = LinearSegmentedColormap.from_list("radar", ["#05080c", "#0b2a45", "#14619c", "#49a5ea", "#e8f6ff"])
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": FG, "axes.labelcolor": DIM,
                     "xtick.color": DIM, "ytick.color": DIM, "axes.edgecolor": "#38424f", "font.size": 11})


def show(ax, img, title, sub=""):
    db = 20 * np.log10(img / img.max() + 1e-9)
    im = ax.imshow(db, extent=(-9, 9, -9, 9), origin="lower", cmap=CMAP, vmin=-25, vmax=0, interpolation="bilinear")
    ax.set_title(title + "\n", loc="left", fontsize=13, weight="bold")
    ax.text(0, 1.02, sub, transform=ax.transAxes, color=DIM, fontsize=10)
    ax.set_xticks([-8, -4, 0, 4, 8]); ax.set_yticks([-8, -4, 0, 4, 8]); ax.tick_params(length=3)
    return im


def panels(items, path, title, sub):
    """2 x 2 grid of radar images with one shared color scale."""
    fig = plt.figure(figsize=(12, 13), facecolor=BG)
    w, h = .385, .385 * 12 / 13
    for i, (img, t, s) in enumerate(items):
        ax = fig.add_axes([.06 + (i % 2) * .435, .50 - (i // 2) * .445, w, h])
        im = show(ax, img, t, s)
        if i % 2 == 0: ax.set_ylabel("cm")
        if i > 1: ax.set_xlabel("cm")
    cb = fig.colorbar(im, cax=fig.add_axes([.905, .28, .016, .4]))
    cb.outline.set_edgecolor("#38424f"); cb.set_label("echo strength (dB below brightest)")
    fig.text(.06, .955, title, fontsize=20, weight="bold")
    fig.text(.06, .928, sub, color=DIM)
    IMAGES.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=110, facecolor=BG)
