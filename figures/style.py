"""One sign shop for every picture in this repo: enamel blue, porcelain white, safety yellow."""
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch, Polygon
from matplotlib.path import Path as P

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"

BLUE, DEEP, WHITE = "#0B3FA8", "#072B78", "#FFFFFF"
YELLOW, PALE, STEEL = "#FFC800", "#A9C3F5", "#3E6BCB"
INK = "#071B46"


def font(weight=400, mono=False):
    return FontProperties(fname=str(HERE / "fonts" / f"Overpass{'Mono' if mono else ''}-{weight}.ttf"))


class Sign:
    """A sheet of enamelled steel, measured in pixels, y pointing down."""

    def __init__(self, w, h, bg=BLUE, border=True, scale=2):
        self.w, self.h, self.scale = w, h, scale
        self.fig = plt.figure(figsize=(w / 100, h / 100), dpi=100 * scale, facecolor="none")
        self.ax = self.fig.add_axes([0, 0, 1, 1]); self.ax.set_xlim(0, w); self.ax.set_ylim(h, 0); self.ax.axis("off")
        self.bg = bg
        self.plate = FancyBboxPatch((36, 36), w - 72, h - 72, boxstyle="round,pad=36,rounding_size=36", fc=bg, ec="none", zorder=0)
        self.ax.add_patch(self.plate)                          # rounded corners, clear outside
        if border:
            self.box(14, 14, w - 28, h - 28, None, WHITE, 3, 24)

    def text(self, x, y, s, size=20, weight=400, color=WHITE, ha="left", va="baseline", mono=False, **k):
        return self.ax.text(x, y, s, fontproperties=font(weight, mono), fontsize=size * .72, color=color, ha=ha, va=va, **k)

    def box(self, x, y, w, h, fill, edge=None, lw=0, r=8, z=1):
        self.ax.add_patch(FancyBboxPatch((x + r, y + r), w - 2 * r, h - 2 * r, boxstyle=f"round,pad={r},rounding_size={r}",
                                         fc=fill or "none", ec=edge or "none", lw=lw * .72, zorder=z))

    def line(self, xs, ys, color=WHITE, lw=3, z=2, cap="round", **k):
        self.ax.plot(xs, ys, color=color, lw=lw * .72, zorder=z, solid_capstyle=cap, solid_joinstyle="round", **k)

    def dot(self, x, y, r, fill=WHITE, edge=None, lw=0, z=3):
        self.ax.add_patch(Circle((x, y), r, fc=fill, ec=edge or "none", lw=lw * .72, zorder=z))

    def poly(self, pts, fill, z=2, edge=None, lw=0):
        self.ax.add_patch(Polygon(pts, closed=True, fc=fill, ec=edge or "none", lw=lw * .72, zorder=z, joinstyle="round"))

    def title(self, s, sub=None, x=48, y=74, size=36):
        self.text(x, y, s, size, 900)
        if sub:
            self.text(x, y + 34, sub, 19, 400, PALE)

    def drop(self, x, y, r, fill=YELLOW, z=4):
        """A drop, tip up, centred on its round part."""
        k = .5523
        v = [(0, -2.1), (.25, -1.35), (1, -.75), (1, 0), (1, k), (k, 1), (0, 1), (-k, 1), (-1, k), (-1, 0), (-1, -.75), (-.25, -1.35), (0, -2.1)]
        c = [P.MOVETO] + [P.CURVE4] * 12
        self.ax.add_patch(PathPatch(P([(x + a * r, y + b * r) for a, b in v], c), fc=fill, ec="none", zorder=z))

    def boxers(self, x, y, s, wet=False, fill=WHITE, stain=YELLOW, z=3, seam=True):
        """Boxers, s wide, centred on (x, y)."""
        q = lambda a, b: (x + a * s, y + b * s)
        self.poly([q(-.42, -.36), q(.42, -.36), q(.5, .36), q(.08, .40), q(0, .10), q(-.08, .40), q(-.5, .36)], fill, z)
        if seam:
            self.line([q(-.43, -.22)[0], q(.43, -.22)[0]], [q(0, -.22)[1]] * 2, self.bg, max(1, s * .035), z + .1, "butt")
        if wet:
            self.dot(*q(.13, .0), s * .135, stain, self.bg, max(.6, s * .03), z + .2)

    def clip(self):
        for a in [*self.ax.lines, *self.ax.patches]:
            if a is not self.plate:
                a.set_clip_path(self.plate)

    def save(self, path):
        self.clip(); self.fig.savefig(path, dpi=100 * self.scale, transparent=True); plt.close(self.fig); print(path)


def ramp(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


class Tube:
    """The same centreline as sim/drop.hpp, for drawing."""

    def __init__(self, rise=22, climb=27, hang=55, free=65, r_bulb=4.5, r_pen=2.6, ds=1.0):
        turn, over = 22, 24
        self.ds, self.turn, self.climb = ds, turn, climb
        self.n = round((turn + climb + over + free) / ds)
        s = self.s = (np.arange(self.n) + .5) * ds
        self.a = np.radians(-80 + (rise + 80) * ramp(s / turn) - (rise + hang) * ramp((s - turn - climb) / over))
        self.R = r_pen + (r_bulb - r_pen) * ramp(s / 8) * (1 - ramp((s - turn - 6) / 26))
        self.w = ramp((s - (turn + climb + over / 2) + 10) / 20)
        self.scrotum = turn + .75 * climb
        self.cap = math.pi * self.R ** 2

    def xy(self, phi=0, tip=0):
        a = self.a + phi * self.w - tip
        x, y = np.cumsum(np.cos(a)) * self.ds, np.cumsum(np.sin(a)) * self.ds
        return x, y, a

    def draw(self, sign, x0, y0, k, area=None, phi=0, tip=0, fat=1.35, wall=5, stub=20, lumen=None, skin=WHITE, liquid=YELLOW, squeeze=None):
        """k px per mm. fat widens the tube so the liquid can be seen."""
        x, y, a = self.xy(phi, tip)
        R = self.R * fat * (1 if squeeze is None else squeeze)
        nx, ny = -np.sin(a), np.cos(a)
        side = lambda f: np.c_[x0 + (x + nx * R * f) * k, y0 - (y + ny * R * f) * k]
        lo, hi = side(-1), side(1)
        sign.poly(np.r_[lo, hi[::-1]], lumen or DEEP, 3)
        if area is not None:
            f = np.clip(area / self.cap, 0, 1); f = np.convolve(np.pad(f, 2, "edge"), np.ones(5) / 5, "valid")
            f = np.where(f < .045, 0, f)                       # films are counted, not drawn
            down = np.where(ny >= 0, 1, -1)
            surf = np.c_[x0 + (x + nx * R * (-1 + 2 * f) * down) * k, y0 - (y + ny * R * (-1 + 2 * f) * down) * k]
            base = side(-1 * down)
            for i0, i1 in runs_of(f > 0):
                if i1 - i0 > 2:
                    sign.poly(np.r_[base[i0:i1], surf[i0:i1][::-1]], liquid, 4)
        for e in (lo, hi):
            sign.line(e[:, 0], e[:, 1], skin, wall, 5)
        sign.line([lo[0, 0], hi[0, 0]], [lo[0, 1], hi[0, 1]], skin, wall, 5)
        if stub:                                               # the pipe above, behind a closed valve
            up = np.array([-math.cos(a[0]), math.sin(a[0])]) * stub * k
            q = 1 if squeeze is None else squeeze[0]           # fingers do not reach this far up
            mid, half = (lo[0] + hi[0]) / 2, (hi[0] - lo[0]) / 2 / q
            lo[0], hi[0] = mid - half, mid + half
            sign.poly([lo[0], lo[0] + up, hi[0] + up, hi[0]], lumen or DEEP, 2.9)
            for e in (lo, hi):
                sign.line([e[0, 0], e[0, 0] + up[0]], [e[0, 1], e[0, 1] + up[1]], skin, wall, 5)
        return x0 + x * k, y0 - y * k, R * k


def runs_of(mask):
    m = np.r_[0, np.asarray(mask).astype(int), 0]; d = np.diff(m)
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def pinch(tube, finger, press):
    """How far the fingers squeeze the drawn tube."""
    return 1 - .72 * press * (1 - ramp(np.abs(tube.s - finger) / 8 - .5))


def fingertip(sign, x, y, k, angle=0, color=WHITE, lw=5, z=6):
    """A finger pointing up at (x, y), k px per mm, turned by angle (radians, clockwise)."""
    c, q = math.cos(angle), math.sin(angle)
    def pill(w, y0, y1, fill):
        r, t = w / 2, np.linspace(0, math.pi, 24)
        pts = np.r_[np.c_[-r * np.cos(t), y0 + r - r * np.sin(t)], np.c_[r * np.cos(t), y1 - r + r * np.sin(t)]] * k
        sign.poly(np.c_[x + pts[:, 0] * c - pts[:, 1] * q, y + pts[:, 0] * q + pts[:, 1] * c], fill, z, color, lw)
    pill(9.2, 0, 23, sign.bg); pill(4.8, 2, 7.6, sign.bg)


def under(tube, xs, ys, i, r, k, gap=1.2):
    """The point just below the wall of the tube at cell i, and the way the finger should face."""
    a = tube.a[i]; up = 1 if math.cos(a) >= 0 else -1
    d = r + gap * k
    return xs[i] + math.sin(a) * d * up, ys[i] + math.cos(a) * d * up, -a * .8


def table(name):
    import csv
    with open(DATA / name) as f:
        rows = list(csv.DictReader(f))
    return {c: np.array([float(r[c]) if r[c].replace(".", "").replace("-", "").isdigit() else r[c] for r in rows]) for c in rows[0]}


def medians(name, key):
    t = table(name); ks = np.unique(t[key])
    return ks, np.array([np.median(t["left_ul"][t[key] == q]) for q in ks]), np.array([np.mean(t["left_ul"][t[key] == q] > 500) for q in ks])
