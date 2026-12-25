"""One fat marker for every picture in this repo: acid lime, black outline, one worried blue man.

Shapes are drawn clean with cairo, then the whole sheet is pushed about by a little noise, so every
edge looks drawn by hand. Three different pushes in turn make the lines boil in the films."""
import csv
import math
from functools import lru_cache
from pathlib import Path

import cairocffi as cairo
import cv2
import numpy as np
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ROOT, DATA = HERE.parent, HERE.parent / "data"

LIME, INK, WHITE, SKY, NAVY, PEE = "#C0F904", "#000000", "#FFFFFF", "#26ACFE", "#1E1F55", "#F2BE0A"
TALL = 1.22                                                    # the lettering is stretched, like the first drawing


def rgb(c):
    return tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))


# ---- letters ----
class Outline(BasePen):
    """Keeps a glyph as plain moves, lines and curves."""
    def __init__(self, glyphs): super().__init__(glyphs); self.ops = []
    def _moveTo(self, p): self.ops.append(("m", *p))
    def _lineTo(self, p): self.ops.append(("l", *p))
    def _curveToOne(self, a, b, c): self.ops.append(("c", *a, *b, *c))
    def _closePath(self): self.ops.append(("z",))


class Font:
    def __init__(self, name):
        self.wide = name == "Fat.ttf"                          # words need air once they have outlines
        f = TTFont(HERE / "fonts" / name); self.set, self.map = f.getGlyphSet(), f.getBestCmap(); self.em = f["head"].unitsPerEm; self.got = {}

    def glyph(self, ch):
        if ch not in self.got:
            g = self.set[self.map.get(ord(ch), ".notdef")]; pen = Outline(self.set); g.draw(pen); self.got[ch] = pen.ops, g.width * (1.55 if self.wide and ch == " " else 1)
        return self.got[ch]


@lru_cache(None)
def font(name):
    return Font({"fat": "Fat.ttf", "hand": "Hand-600.ttf", "bold": "Hand-800.ttf", "mono": "Mono-400.ttf"}[name])


def width(s, size, face="hand", track=0):
    f = font(face); return sum(f.glyph(c)[1] for c in s) / f.em * size + track * max(0, len(s) - 1)


# ---- the shake in the hand ----
@lru_cache(12)
def push(h, w, seed, scale, rough):
    rng = np.random.default_rng(seed); dx, dy = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for cell, amp in ((64, 1.7), (11, 1.05), (5, .45)):
        cell *= scale; amp *= scale * rough
        for d in (dx, dy):
            small = rng.uniform(-1, 1, (int(h / cell) + 4, int(w / cell) + 4)).astype(np.float32)
            big = cv2.resize(small, (int(small.shape[1] * cell), int(small.shape[0] * cell)), interpolation=cv2.INTER_CUBIC); d += big[:h, :w] * amp
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); return x + dx, y + dy


def smooth(pts, close=False, n=10):
    """A curve through every point."""
    p = np.asarray(pts, float); m = len(p)
    q = lambda i: p[i % m] if close else p[min(max(i, 0), m - 1)]
    t = np.linspace(0, 1, n, endpoint=False)[:, None]; out = []
    for i in range(m if close else m - 1):
        a, b, c, d = q(i - 1), q(i), q(i + 1), q(i + 2)
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    if not close:
        out.append(p[-1:])
    return np.vstack(out)


def ring(x, y, rx, ry=None, turn=0, n=60):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); ry = rx if ry is None else ry; c, s = math.cos(turn), math.sin(turn)
    u, v = rx * np.cos(a), ry * np.sin(a); return np.c_[x + u * c - v * s, y + u * s + v * c]


class Sheet:
    """A sheet of paper in pixels, y down. bg=None leaves it see-through."""

    def __init__(self, w, h, bg=LIME, scale=2, edge=7, r=26):
        self.w, self.h, self.scale, self.bg = w, h, scale, bg
        self.im = cairo.ImageSurface(cairo.FORMAT_ARGB32, round(w * scale), round(h * scale))
        c = self.c = cairo.Context(self.im); c.scale(scale, scale); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        self.edge, self.r = edge, r
        if bg:
            self.round(edge, edge, w - 2 * edge, h - 2 * edge, r); c.set_source_rgb(*rgb(bg)); c.fill_preserve(); c.clip()

    def panel(self, x, y, w, h, bg, r=10, lw=7):
        """A comic panel: with s.panel(...): what is drawn stays inside it."""
        s = self
        class Panel:
            def __enter__(p): s.c.save(); s.round(x, y, w, h, r); s.c.set_source_rgb(*rgb(bg)); s.c.fill_preserve(); s.c.clip()
            def __exit__(p, *e): s.c.restore(); s.round(x, y, w, h, r); s.paint(None, lw)
        return Panel()

    # paths
    def round(self, x, y, w, h, r):
        c, r = self.c, min(r, w / 2, h / 2); c.new_path()
        for X, Y, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
            c.arc(X, Y, r, math.radians(a), math.radians(a + 90))
        c.close_path()

    def paint(self, fill, lw=0, ink=INK):
        c = self.c
        if fill:
            c.set_source_rgb(*rgb(fill)); c.fill_preserve() if lw else c.fill()
        if lw:
            c.set_source_rgb(*rgb(ink)); c.set_line_width(lw); c.stroke()
        c.new_path()

    def trace(self, pts, close=True):
        self.c.new_path()
        for x, y in pts:
            self.c.line_to(x, y)
        if close:
            self.c.close_path()

    def shape(self, pts, fill, lw=5, ink=INK, curve=False):
        self.trace(smooth(pts, True) if curve else pts); self.paint(fill, lw, ink)

    def line(self, pts, lw=5, ink=INK, curve=False):
        self.trace(smooth(pts) if curve else pts, False); self.paint(None, lw, ink)

    def dot(self, x, y, r, fill=WHITE, lw=5, ry=None, turn=0, ink=INK):
        self.trace(ring(x, y, r, ry, turn)); self.paint(fill, lw, ink)

    def box(self, x, y, w, h, fill=WHITE, lw=5, r=14, ink=INK):
        self.round(x, y, w, h, r); self.paint(fill, lw, ink)

    def limb(self, pts, fat, fill=SKY, lw=5, curve=False):
        """A thick line with an outline: arms, legs, worms."""
        self.line(pts, fat + 2 * lw, INK, curve); self.line(pts, fat, fill, curve)

    # words
    def text(self, x, y, s, size=24, face="hand", color=INK, ha="left", track=0, turn=0):
        f, c = font(face), self.c; c.save(); c.translate(x, y); c.rotate(turn)
        X = {"left": 0, "center": -.5, "right": -1}[ha] * width(s, size, face, track); c.new_path()
        for ch in s:
            ops, adv = f.glyph(ch); self.glyph(ops, X, 0, size / f.em); X += adv / f.em * size + track
        c.set_source_rgb(*rgb(color)); c.set_fill_rule(cairo.FILL_RULE_WINDING); c.fill(); c.restore(); return X

    def glyph(self, ops, x, y, k, tall=1):
        c = self.c
        for o in ops:
            p = [(x if i % 2 == 0 else y) + v * (k if i % 2 == 0 else -k * tall) for i, v in enumerate(o[1:])]
            {"m": c.move_to, "l": c.line_to, "c": c.curve_to, "z": c.close_path}[o[0]](*p)

    def fat(self, x, y, s, size=90, fill=WHITE, ha="left", lw=None, deep=(.055, .095), jig=1, tight=-.02, seed=1, turn=0, ink=INK):
        """Bubble letters with a black block behind them. Every letter sits a little wrong."""
        f, c = font("fat"), self.c; lw = lw or max(4, size * .075); rng = np.random.default_rng(seed + len(s)); W = 0; row = []
        for i, ch in enumerate(s):
            ops, adv = f.glyph(ch); row.append((ops, W, adv / f.em * size, (-1) ** i * rng.uniform(.01, .045) * jig, rng.uniform(-.028, .028) * size * jig)); W += adv / f.em * size + tight * size
        X = x + {"left": 0, "center": -.5, "right": -1}[ha] * W; c.save(); c.translate(X, y); c.rotate(turn)
        def put(ops, X, adv, a, dy, ox=0, oy=0):
            c.save(); c.translate(X + adv / 2 + ox, dy + oy); c.rotate(a); c.new_path(); self.glyph(ops, -adv / 2, 0, size / f.em, TALL); c.restore()
        c.set_source_rgb(*rgb(ink)); c.set_line_width(2 * lw)
        for q in np.linspace(1, 0, 7):
            for g in row:
                put(*g, deep[0] * size * q, deep[1] * size * q); c.fill_preserve(); c.stroke()
        for g in row:
            put(*g); c.set_source_rgb(*rgb(ink)); c.set_line_width(2 * lw); c.stroke_preserve(); c.set_source_rgb(*rgb(fill)); c.fill()
        c.restore(); return W

    def bubble(self, x, y, w, h, tip, says=(), size=30, fill=WHITE, lw=5, at=None, face="bold"):
        """A speech bubble. tip is where the words come from."""
        r = h / 2 if h < 110 else 46; cx, cy = x + w / 2, y + h / 2; tx, ty = tip; g = at if at is not None else .5
        if abs(tx - cx) / w > abs(ty - cy) / h:
            X = x + w - 5 if tx > cx else x + 5; a, b = (X, y + h * g - 13), (X, y + h * g + 13)
        else:
            Y = y + h - 5 if ty > cy else y + 5; a, b = (x + w * g - 16, Y), (x + w * g + 16, Y)
        self.shape([a, tip, b], fill, lw); self.box(x, y, w, h, fill, lw, r)
        q = lambda p, d: (p[0] + d[0], p[1] + d[1])
        self.trace([q(a, ((b[0] - a[0]) * .12, (b[1] - a[1]) * .12)), (tx * .45 + (a[0] + b[0]) * .275, ty * .45 + (a[1] + b[1]) * .275), q(b, ((a[0] - b[0]) * .12, (a[1] - b[1]) * .12)), (cx, cy)]); self.paint(fill)
        for i, l in enumerate(says):
            self.text(cx, cy + size * .35 + (i - (len(says) - 1) / 2) * size * 1.12, l, size, face, ha="center")

    # things
    def drop(self, x, y, r, fill=PEE, lw=4, turn=0):
        p = smooth([(0, -2.05), (.55, -1.0), (1, .05), (.72, .75), (0, 1.02), (-.72, .75), (-1, .05), (-.55, -1.0)], True, 8); p[:3] = [(0, -2.1), (.13, -1.8), (.3, -1.45)]
        c, s = math.cos(turn), math.sin(turn); self.shape(np.c_[x + (p[:, 0] * c - p[:, 1] * s) * r, y + (p[:, 0] * s + p[:, 1] * c) * r], fill, lw)
        if r > 9:
            self.line([(x - .5 * r, y + .15 * r), (x - .3 * r, y + .5 * r)], r * .17, WHITE)

    def boxers(self, x, y, s, fill=WHITE, lw=2.4, wet=0, band=NAVY):
        """A pair the right way up, s wide, centred."""
        q = lambda a, b: (x + a * s, y + b * s)
        self.shape([q(-.42, -.36), q(.42, -.36), q(.5, .36), q(.07, .40), q(0, .12), q(-.07, .40), q(-.5, .36)], fill, lw)
        if band:
            self.shape([q(-.42, -.40), q(.42, -.40), q(.44, -.22), q(-.44, -.22)], band, lw)
        if wet:
            self.stain(*q(.2, .06), s * .13 * wet)

    def stain(self, x, y, r, lw=0):
        for a, b, q in ((.45, -.75, .85), (-.75, .25, .8), (.5, 1.05, .6), (0, 0, .95)):
            self.dot(x + a * r, y + b * r, q * r, PEE, lw)

    def burst(self, x, y, r, n=14, fill=WHITE, lw=6, inner=.72, seed=2, sx=1.0):
        rng = np.random.default_rng(seed); a = np.linspace(0, 2 * math.pi, 2 * n, endpoint=False)
        R = np.where(np.arange(2 * n) % 2, inner, 1) * r * rng.uniform(.9, 1.1, 2 * n); self.shape(np.c_[x + R * np.cos(a) * sx, y + R * np.sin(a)], fill, lw)

    # out
    def pixels(self, seed=0, rough=1):
        """RGBA, after the hand has shaken."""
        c = self.c
        if self.bg and self.edge:
            c.reset_clip(); self.round(self.edge, self.edge, self.w - 2 * self.edge, self.h - 2 * self.edge, self.r); self.paint(None, self.edge)
        self.im.flush(); a = np.frombuffer(self.im.get_data(), np.uint8).reshape(self.im.get_height(), self.im.get_stride() // 4, 4)[:, :self.im.get_width()].copy()
        if rough:
            a = cv2.remap(a, *push(*a.shape[:2], seed, self.scale, rough), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        al = a[..., 3:].astype(np.uint16); a[..., :3] = np.where(al > 0, np.minimum(255, (a[..., :3].astype(np.uint16) * 255 + al // 2) // np.maximum(al, 1)), 0)
        return cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA)

    def save(self, path, seed=0, rough=1):
        cv2.imwrite(str(path), cv2.cvtColor(self.pixels(seed, rough), cv2.COLOR_RGBA2BGRA)); print(Path(path).name)


# ---- the man ----
LOOK = {                                                       # brows: left inner/outer lift, mouth, eyes
    "worried": dict(brow=(1, 1), mouth="o"), "happy": dict(brow=(-.2, -.2), mouth="smile"), "smug": dict(brow=(-1.1, .5), mouth="smirk"), "scared": dict(brow=(1.5, 1.5), mouth="wave", big=1.12),
    "flat": dict(brow=(0, 0), mouth="flat"), "sad": dict(brow=(1.4, 1.4), mouth="frown"), "yell": dict(brow=(-1.2, -1.2), mouth="yell"), "relief": dict(brow=(.4, .4), mouth="smile", shut=True)}


def man(s, x, y, k=1, look="worried", wet=1, gaze=(0, 0), squash=1, turn=0, shoulders=True, hat=(0, 0, 0), skin=SKY, lw=6, blink=False, sweat=False, talk=0, shirt=None, tie=None):
    """Head and shoulders, 500 units wide, chin near (0, 0). squash < 1 is what gravity does to a face."""
    f = LOOK[look]; c = s.c; c.save(); c.translate(x, y); c.rotate(turn); c.scale(k / math.sqrt(squash), k * squash); c.translate(-235, -480); lw = lw / k
    if shoulders:
        s.shape(np.vstack([smooth([(-60, 640), (-30, 530), (45, 468), (110, 446), (170, 436)]), smooth([(310, 436), (370, 446), (440, 470), (520, 530), (550, 640)])]), shirt or skin, lw)
        if tie:
            s.shape([(168, 452), (235, 520), (300, 452), (330, 470), (290, 556), (235, 524), (180, 556), (140, 470)], WHITE, lw); s.shape([(218, 520), (252, 520), (262, 640), (208, 640)], tie, lw); s.shape([(214, 508), (256, 508), (248, 536), (222, 536)], tie, lw)
    for e in ((66, 311), (400, 320)):
        s.dot(*e, 24, skin, lw, 33)
    s.shape(np.vstack([smooth([(74, 190), (75, 262), (82, 330), (104, 390), (150, 450), (232, 482), (312, 456), (358, 392), (382, 335), (402, 278), (406, 190)]), [(300, 205), (180, 200)]]), skin, lw)
    # face
    gx, gy = gaze; L, R = f["brow"]; up = 0
    s.line([(125, 268 + 9 * L), (211, 266 - 9 * L)], 11); s.line([(260, 280 - 12 * R), (350, 280 + 13 * R)], 11)
    for X, Y in ((167, 342), (298, 346)):
        b = f.get("big", 1)
        if blink or f.get("shut"):
            s.line(smooth([(X - 22, Y + 4), (X, Y + 14), (X + 22, Y + 4)]), 9)
        else:
            s.dot(X + gx * 9, Y + gy * 9, 21 * b, INK, 0, 37 * b); s.dot(X + gx * 17 + 1, Y - 16 + gy * 17, 5.5, WHITE, 0)
    s.dot(230 + gx * 7, 380 + gy * 5, 22, skin, lw * .95, 18)
    m, X, Y = f["mouth"], 231 + gx * 6, 426 + gy * 4
    if m == "o": s.dot(X, Y, 16 + 3 * talk, INK, 0, 14 + 7 * talk)
    if m == "smile": s.line(smooth([(X - 34, Y - 10), (X - 14, Y + 6), (X + 14, Y + 6), (X + 34, Y - 10)]), 9)
    if m == "smirk": s.line(smooth([(X - 22, Y + 5), (X + 6, Y + 5), (X + 34, Y - 12)]), 9)
    if m == "flat": s.line([(X - 24, Y), (X + 24, Y)], 9)
    if m == "frown": s.line(smooth([(X - 28, Y + 10), (X - 10, Y - 4), (X + 10, Y - 4), (X + 28, Y + 10)]), 9)
    if m == "wave": s.line(smooth([(X - 34, Y + 4), (X - 20, Y - 6), (X - 6, Y + 6), (X + 8, Y - 6), (X + 22, Y + 6), (X + 34, Y - 4)]), 8)
    if m == "yell": s.shape(smooth([(X - 34, Y - 12), (X, Y - 20), (X + 34, Y - 12), (X + 24, Y + 20), (X - 24, Y + 20)], True), INK, 0)
    if sweat:
        s.drop(92, 300, 13, WHITE, 5); s.drop(388, 372, 11, WHITE, 5)
    # the boxers, upside down, where they have been since
    hx, hy, ha = hat; c.translate(235 + hx, 230 + hy); c.rotate(ha); c.translate(-235, -230)
    top = np.vstack([smooth([(62, 232), (60, 190), (73, 145), (64, 98), (45, 72)]), smooth([(45, 72), (75, 44), (145, 24), (207, 15)]), smooth([(207, 15), (214, 52), (236, 90), (258, 96), (284, 88), (308, 54), (335, 25)]),
                     smooth([(335, 25), (392, 34), (440, 58), (458, 82)]), smooth([(458, 82), (448, 128), (430, 166), (420, 208), (412, 250)]), [(335, 225), (195, 198), (110, 215)]])
    s.shape(top, WHITE, lw)
    s.line(smooth([(45, 72), (90, 75), (150, 57), (190, 38), (207, 15)]), lw * .8); s.line(smooth([(335, 25), (346, 48), (392, 72), (425, 82), (458, 82)]), lw * .8)
    for w in ([(255, 97), (253, 130), (236, 160), (229, 192)], [(85, 152), (108, 128), (160, 104)], [(92, 169), (146, 141)], [(274, 112), (261, 143)], [(358, 104), (378, 104), (396, 128), (415, 152)], [(402, 104), (415, 114), (424, 129)]):
        s.line(smooth(w), lw * .72)
    if wet:
        s.stain(332, 152, 16.5 * wet)
    s.shape(np.vstack([smooth([(60, 226), (110, 205), (195, 187), (258, 194), (335, 217), (412, 247)]), smooth([(406, 284), (340, 259), (270, 232), (228, 223), (172, 224), (112, 238), (70, 264), (58, 252)])]), NAVY, lw)
    c.restore()


def helmet(s, x, y, k=1, lw=6):
    """A glass bowl over the head of man(s, x, y, k)."""
    cx, cy, r = x + 2 * k, y - 232 * k, 292 * k
    s.dot(cx, cy, r, None, lw); s.line(ring(cx, cy, r * .86)[34:41], lw * 2.2, WHITE); s.line(ring(cx, cy, r * .86)[43:44].repeat(2, 0), lw * 2.2, WHITE)


# ---- the pipe ----
def ramp(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def runs_of(mask):
    m = np.r_[0, np.asarray(mask).astype(int), 0]; d = np.diff(m); return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


class Tube:
    """The same centreline as sim/drop.hpp, for drawing."""

    def __init__(self, rise=22, climb=27, hang=55, free=65, r_bulb=4.5, r_pen=2.6, ds=1.0):
        turn, over = 22, 24; self.ds, self.turn, self.climb = ds, turn, climb
        self.n = round((turn + climb + over + free) / ds); s = self.s = (np.arange(self.n) + .5) * ds
        self.a = np.radians(-80 + (rise + 80) * ramp(s / turn) - (rise + hang) * ramp((s - turn - climb) / over))
        self.R = r_pen + (r_bulb - r_pen) * ramp(s / 8) * (1 - ramp((s - turn - 6) / 26))
        self.w = ramp((s - (turn + climb + over / 2) + 10) / 20); self.scrotum = turn + .75 * climb; self.cap = math.pi * self.R ** 2

    def xy(self, phi=0, tip=0):
        a = self.a + phi * self.w - tip; return np.cumsum(np.cos(a)) * self.ds, np.cumsum(np.sin(a)) * self.ds, a

    def draw(self, s, x0, y0, k, area=None, phi=0, tip=0, fat=1.35, skin=2.3, lw=5, stub=18, squeeze=None, flesh=SKY, hole=WHITE):
        """k px per mm. A blue hose with a white inside; fat widens it so the liquid can be seen."""
        x, y, a = self.xy(phi, tip); sq = 1 if squeeze is None else squeeze; R = self.R * fat * sq; T = R + skin
        nx, ny = -np.sin(a), np.cos(a); up = np.array([-math.cos(a[0]), math.sin(a[0])]) * stub * k
        side = lambda r: np.c_[x0 + (x + nx * r) * k, y0 - (y + ny * r) * k]
        def hose(r, r0):
            lo, hi = side(-r), side(r); q = 1 if squeeze is None else r0 / r[0]; mid, h = (lo[0] + hi[0]) / 2, (hi[0] - lo[0]) / 2 * q
            return np.vstack([[mid - h + up], [mid - h], lo[1:], hi[:0:-1], [mid + h], [mid + h + up]]) if stub else np.vstack([lo, hi[::-1]])
        r0 = self.R[0] * fat; s.shape(hose(T, r0 + skin), flesh, lw); s.trace(hose(R, r0)); s.paint(hole, lw * .8)
        if area is not None:
            f = np.clip(area / self.cap, 0, 1); f = np.convolve(np.pad(f, 2, "edge"), np.ones(5) / 5, "valid"); f = np.where(f < .045, 0, f)   # films are counted, not drawn
            down = np.where((ny >= 0) | (self.s < 30), 1, -1); surf, base = side(R * (-1 + 2 * f) * down), side(-R * down)
            for i, j in runs_of(f > 0):
                if j - i > 2:
                    s.trace(np.vstack([base[i:j], surf[i:j][::-1]])); s.paint(PEE, lw * .55)
        lo, hi = side(-R), side(R); g = lw * .8
        s.line(lo, g); s.line(hi, g); s.line([lo[0], hi[0]], lw)     # the closed valve
        return x0 + x * k, y0 - y * k, T * k


def pinch(tube, finger, press):
    return 1 - .72 * press * (1 - ramp(np.abs(tube.s - finger) / 8 - .5))


def finger(s, x, y, k, angle=0, lw=5, fill=SKY):
    """A finger pointing up at (x, y), k px per mm, turned clockwise by angle."""
    c = s.c; c.save(); c.translate(x, y); c.rotate(angle); s.box(-5 * k, 0, 10 * k, 25 * k, fill, lw, 5 * k); s.box(-2.6 * k, 1.8 * k, 5.2 * k, 5.6 * k, WHITE, lw * .7, 2.4 * k)
    s.line([(-2 * k, 14 * k), (2 * k, 14 * k)], lw * .6); c.restore()


def under(tube, xs, ys, i, r, k, gap=.8):
    a = tube.a[i]; up = 1 if math.cos(a) >= 0 else -1; d = r + gap * k; return xs[i] + math.sin(a) * d * up, ys[i] + math.cos(a) * d * up, -a * .8


# ---- numbers ----
def table(name):
    with open(DATA / name) as f:
        rows = list(csv.DictReader(f))
    return {c: np.array([float(r[c]) if r[c].replace(".", "").replace("-", "").isdigit() else r[c] for r in rows]) for c in rows[0]}


def medians(name, key):
    t = table(name); ks = np.unique(t[key]); return ks, np.array([np.median(t["left_ul"][t[key] == q]) for q in ks]), np.array([np.mean(t["left_ul"][t[key] == q] > 500) for q in ks])
