"""Draws the charts from data/*.csv.   python3 figures/make.py [name ...]"""
from animate import *

DROP, GREY, SOFT = 50, "#D5D5D5", "#5A5A5A"


def page(h, title, sub, w=1400, size=70, paper=True):
    """Lime page, bubble title, white paper for the numbers."""
    s = Sheet(w, h); size = min(size, size * (w - 110) / width(title, size, "fat", -.02 * size)); s.fat(46, 44 + size * .9, title, size, seed=len(title), jig=.7); s.text(50, 92 + size * .9, sub, 27, "bold")
    if paper: s.box(40, 118 + size * .9, w - 80, h - 156 - size * .9, WHITE, 6, 26)
    return s


def every_man():
    s = page(740, "EVERY MAN? DEPENDS WHO ASKS", "100 pairs each. Yellow ones report a dribble after they have finished.")
    for j, (who, pct, a, b) in enumerate((("Finland, 2012", 58.1, "ages 30 to 80", "4,384 men, by post"), ("Taiwan, 2023", 22.4, "ages 31 to 86", "1,037 men, health survey"), ("Poland, 2020", 6.8, "age 40 and up", "2,612 men, national sample"))):
        x = 82 + j * 428
        for i in range(100): s.boxers(x + 14 + i % 10 * 38, 226 + i // 10 * 31, 27, PEE if i >= 100 - round(pct) else WHITE, 2.4, band=None)
        s.fat(x - 2, 626, f"{pct}%", 82, PEE, jig=.4, seed=j); s.text(x + 226, 572, who, 24, "bold"); s.text(x + 226, 600, b.split(", ")[0], 21); s.text(x + 226, 626, a, 21)
        s.text(x, 672, b.split(", ")[1][0].upper() + b.split(", ")[1][1:], 21, color=SOFT)
    s.save(HERE / "1-every-man.png")


def hundred_shakes():
    ks, med, _ = medians("shakes.csv", "shakes"); by = dict(zip(ks, med)); sw = dict(zip(*medians("start.csv", "fingers_behind")[:2]))[3.0]; bow = dict(zip(*medians("bow.csv", "lean_deg")[:2]))[40]
    s = page(836, "ONE HUNDRED SHAKES", "What the median man still has in the pipe. One drop is one real drop, 0.05 mL.")
    rows = [(f"{int(n)} shakes" if n else "Do nothing", by[n]) for n in (0, 3, 8, 20, 100)] + [("2 sweeps", sw), ("1 deep bow", bow)]
    for i, (name, v) in enumerate(rows):
        y = 244 + i * 70 + (26 if i > 4 else 0); n = round(v / DROP)
        if i == 5: s.box(56, y - 48, 1288, 150, LIME, 6, 20)
        s.text(82, y + 12, name, 33, "bold")
        for d in range(n): s.drop(326 + d * 41, y + 6, 14, lw=4.5)
        s.text(330 + n * 41, y + 16, str(n), 44, "bold")
    s.save(HERE / "2-one-hundred-shakes.png")


def where_to_start():
    ks, med, _ = medians("start.csv", "fingers_behind"); by = dict(zip(ks, med)); s = page(800, "START THREE FINGERS BACK", "Where the sweep begins, and the drops the median man keeps after two of them."); t = Tube(free=22); k = 8
    xs, ys, R = t.draw(s, 216, 330, k, trace("rest")[-1, 5:][:t.n], stub=8, lw=6)
    for f in (3, 2, 1, 0):
        sp = t.scrotum - f * 17; X = xs[0] - 66 if sp < 0 else xs[int(sp)]; finger(s, X, 508, 5, 0, 5, SKY if f >= 2 else PEE)
        s.fat(X, 706, f"{by[f] / DROP:.0f}", 58, WHITE if f >= 2 else PEE, "center", jig=.3, seed=f); s.text(X, 742, f"{f} back", 23, "bold", ha="center")
    X0, X1, Y0, Y1 = 1000, 1310, 640, 330; px = lambda f: X1 - (X1 - X0) * f / 4; py = lambda v: Y0 - (Y0 - Y1) * v / 1200
    s.line([(908, 206), (908, 742)], 4, GREY); s.text(948, 250, "DROPS LEFT", 26, "bold"); s.text(948, 280, "every quarter-finger, 200 men", 20)
    for v in (0, 500, 1000): s.line([(X0, py(v)), (X1, py(v))], 3, GREY); s.text(X0 - 14, py(v) + 8, f"{v / DROP:.0f}", 23, ha="right")
    s.line(np.c_[px(ks), py(med)], 8)
    for f in range(5): s.text(px(f), Y0 + 36, str(f), 23, ha="center")
    s.dot(px(3), py(by[3]), 13, LIME, 6); s.text((X0 + X1) / 2, Y0 + 72, "fingers behind", 23, "bold", ha="center"); s.save(HERE / "3-where-to-start.png")


def resonance():
    t = table("resonance.csv"); c, f = np.unique(t["coupling"]), np.unique(t["freq_hz"]); z = t["left_ul"].reshape(len(c), len(f)) / DROP; s = page(800, "WHAT SHAKING WOULD NEED", "Drops left in the reference man after 8 shakes, if the bend moved with the tip.")
    lo, hi = np.array(rgb(WHITE)), np.array(rgb(PEE)); X0, X1, Y0, Y1 = 176, 1150, 656, 216; big = cv2.resize(z[::-1].astype(np.float32), (X1 - X0, Y0 - Y1), interpolation=cv2.INTER_CUBIC); q = np.floor(np.clip(big / 40, 0, .999) * 8)[..., None] / 7
    a = np.ones((Y0 - Y1, X1 - X0, 4), np.uint8) * 255; a[..., :3] = ((lo + (hi - lo) * q) * 255)[..., ::-1]
    s.c.set_source_surface(cairo.ImageSurface.create_for_data(bytearray(a.tobytes()), cairo.FORMAT_ARGB32, X1 - X0, Y0 - Y1), X0, Y1); s.c.paint(); s.box(X0, Y1, X1 - X0, Y0 - Y1, None, 6, 3)
    y = lambda v: Y0 - (Y0 - Y1) * v; x = lambda v: X0 + (X1 - X0) * (v - 1) / 7
    for v in (0, .25, .5, .75, 1): s.text(X0 - 16, y(v) + 8, f"{v:.0%}", 23, ha="right")
    for v in range(1, 9): s.text(x(v), Y0 + 36, str(v), 23, ha="center")
    s.text((X0 + X1) / 2, Y0 + 72, "Shakes per second", 25, "bold", ha="center"); s.text(82, (Y0 + Y1) / 2, "How much of it reaches the bend", 25, "bold", ha="center", turn=-math.pi / 2)
    for d in np.arange(X0 + 8, X1 - 10, 34): s.line([(d, y(.2)), (d + 16, y(.2))], 6)
    s.text(X1 - 24, y(.2) + 44, "The 1,000 men live below this line", 27, "bold", ha="right"); i, j = np.unravel_index(z.argmin(), z.shape); s.dot(x(f[j]), y(c[i]) + (16 if c[i] > .97 else 0), 12, LIME, 6); s.text(x(f[j]) + 26, y(c[i]) + 40, f"Best case: still {z.min():.0f} drops", 27, "bold")
    for n in range(8): s.box(1204, Y1 + n * 55, 40, 55, "#%02X%02X%02X" % tuple(int(v * 255) for v in lo + (hi - lo) * (7 - n) / 7), 4, 1)
    for v in (40, 20, 0): s.text(1258, Y1 + (40 - v) * 11 + 9, str(v), 26, "bold")
    s.save(HERE / "4-what-shaking-would-need.png"); return z.min(), f[j], c[i]


def the_bow():
    ks, med, wet = medians("bow.csv", "lean_deg"); by, w = dict(zip(ks, med)), dict(zip(ks, wet)); s = page(860, "THE BOW", "Tip the pelvis forward and the bend runs downhill.", paper=False)
    for i, a in enumerate((0, 10, 20, 30, 40)):
        x0 = 34 + i * 268; best = a == 40
        with s.panel(x0, 178, 258, 646, [WHITE, WHITE, WHITE, WHITE, SKY][i] if not best else PEE, 16, 6):
            x, hip, q = x0 + 88, 472, math.radians(a); up = np.array([math.sin(q), -math.cos(q)]); h = np.array([x, hip]); sh = h + up * 82
            s.limb([(x - 6, hip + 6), (x - 6, 596)], 30, INK if 0 else NAVY); s.limb([(x - 4, 598), (x + 26, 598)], 16, WHITE); s.limb([h, sh], 50); s.limb([sh, sh + np.array([26 * math.cos(q), 44]), h + up * 6 + np.array([44, -4])], 14, curve=True)
            man(s, *(sh + up * 6), .27, ("worried", "worried", "flat", "happy", "happy")[i], 0 if w[a] < .3 else 1.3, turn=q, shoulders=False, lw=5)
            s.fat(x0 + 20, 676, f"{a}°", 60, LIME, jig=.3); n = round(by[a] / DROP); s.text(x0 + 238, 672, f"{w[a]:.0%} wet", 27, "bold", ha="right"); s.text(x0 + 20, 716, f"{n} drops left", 24, "bold")
            for d in range(n): s.drop(x0 + 30 + d % 11 * 19.6, 756 + d // 11 * 34, 7.5, WHITE if best else PEE, 3)
    s.save(HERE / "5-the-bow.png")


def release():
    t = table("release.csv"); order = np.argsort(-t["nothing"]); s = page(1230, "THE RELEASE TEST", "The same 1,000 men, four times. A man keeps his place. Yellow: more than 10 drops left.", paper=False)
    for p, (c, name) in enumerate((("nothing", "DO NOTHING"), ("shake_8", "8 SHAKES"), ("sweep_2", "2 SWEEPS"), ("bow_30", "30° BOW"))):
        x, y = 40 + p % 2 * 668, 176 + p // 2 * 520; v = t[c][order]; s.box(x, y, 652, 500, NAVY, 6, 22); s.text(x + 24, y + 56, name, 38, "bold", WHITE); s.text(x + 628, y + 56, f"{(v > 500).sum()} wet", 38, "bold", PEE, "right")
        for i in range(1000): s.boxers(x + 28 + i // 25 * 15.3, y + 92 + i % 25 * 15.9, 14, PEE if v[i] > 500 else WHITE, 0, band=None)
    s.save(HERE / "6-the-release-test.png")


def firmness():
    ks, _, wet = medians("seal.csv", "seal"); shake = dict(zip(*[medians("shakes.csv", "shakes")[i] for i in (0, 2)]))[8]; s = page(740, "PRESS LIKE YOU MEAN IT", "Men with wet boxers after two sweeps, by how far the fingers close the tube.")
    X0, X1, Y0, Y1 = 160, 1130, 600, 224; x = lambda q: X0 + (X1 - X0) * (np.asarray(q) - .5) / .5; y = lambda q: Y0 - (Y0 - Y1) * np.asarray(q); s.box(x(.8), Y1, x(.98) - x(.8), Y0 - Y1, LIME, 0, 1); s.text((x(.8) + x(.98)) / 2, Y1 + 36, "our 1,000 men", 24, "bold", ha="center")
    for q in (0, .25, .5, .75, 1): s.line([(X0, y(q)), (X1, y(q))], 3, GREY); s.text(X0 - 16, y(q) + 8, f"{q:.0%}", 23, ha="right")
    for q in (.5, .6, .7, .8, .9, 1): s.text(x(q), Y0 + 36, f"{q:.0%}", 23, ha="center")
    s.text((X0 + X1) / 2, Y0 + 72, "How much of the tube is closed", 25, "bold", ha="center"); s.line([(X0, y(shake)), (X1, y(shake))], 14); s.line([(X0, y(shake)), (X1, y(shake))], 6, PEE); s.text(X1 + 22, y(shake) + 9, "8 shakes", 29, "bold")
    s.line(np.c_[x(ks), y(wet)], 8); [s.dot(x(a), y(b), 11, SKY, 5) for a, b in zip(ks, wet)]; s.text(X1 + 22, y(wet[-1]) + 9, "2 sweeps", 29, "bold"); s.save(HERE / "7-how-firmly.png")


def patch():
    """The instructions, as they should hang above every urinal."""
    d = trace("patch", "--sweep", "1", "--shake", "3", "--seal", ".93"); t = Tube(); on = d[:, 2] > -1e6; pick = [np.searchsorted(d[:, 0], 2.9), np.where(on)[0][4], np.where(on & (d[:, 2] > 36))[0][0], len(d) - 1]; s = Sheet(1600, 660, WHITE, scale=1.5, edge=0)
    for p, (i, (name, sub, bg)) in enumerate(zip(pick, (("WAIT", "three seconds", LIME), ("PRESS", "three fingers back", PEE), ("SLIDE", "forward, then again", LIME), ("SHAKE", "gently, then zip", PEE)))):
        x = 20 + p * 393
        with s.panel(x, 20, 381, 620, bg, 12, 7):
            s.fat(x + 24, 104, f"{p + 1}", 84, SKY, seed=p, jig=.3); s.fat(x + 92, 104, name, 78, seed=p + 3)
            if p == 3:
                for q in (0, 1):
                    for e in (0, 18): s.line(smooth([(x + (232 + e, 336 + e)[q], (420, 300)[q] - e * .2), (x + (246 + e, 356 + e)[q], (452, 330)[q]), (x + (248 + e, 358 + e)[q], (484, 366)[q])]), 6)
            grip(s, t, 2.6, x + 84, 262, d[i], lw=6)
            if p == 0: s.dot(x + 100, 480, 54, WHITE, 7); s.line([(x + 100, 446), (x + 100, 480), (x + 124, 494)], 8)
            if p == 2: s.line([(x + 60, 500), (x + 190, 500)], 11); s.line([(x + 162, 472), (x + 190, 500), (x + 162, 528)], 11)
            if p == 3: man(s, x + 96, 556, .27, "happy", 0, shoulders=False, lw=5)
            s.box(x - 10, 574, 401, 80, WHITE, 6, 1); s.text(x + 190, 618, sub, 33, "bold", ha="center")
    s.save(ROOT / "media/how-to.png")


ALL = {f.__name__: f for f in (every_man, hundred_shakes, where_to_start, resonance, the_bow, release, firmness, patch)}
if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        print(n, ALL[n]() or "")
