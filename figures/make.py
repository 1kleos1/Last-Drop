"""Draws every still picture in the README from data/*.csv.   python3 figures/make.py [name ...]"""
import subprocess
import sys

from matplotlib.colors import LinearSegmentedColormap

from style import *

ROOT = HERE.parent
DROP = 50                                              # uL


def puddle():
    """What is left in the reference man after three seconds of waiting."""
    out = "/tmp/lastdrop-trace.csv"
    subprocess.run([str(ROOT / "lastdrop"), "--quiet", "--trace", out], check=True, stdout=subprocess.DEVNULL)
    return np.genfromtxt(out, delimiter=",", skip_header=1)[-1, 5:]


def drops(s, x, y, n, r=9, gap=26):
    for i in range(int(round(n))):
        s.drop(x + i * gap, y, r)


def hero(path=None, w=1600, h=700, big=128):
    s = Sign(w, h)
    t = Tube()
    k = (7.5 if w > 1400 else 6.6) * h / 700
    xs, ys, R = t.draw(s, w - (890 if w > 1400 else 760) * h / 700, 372 * h / 700, k, puddle(), wall=10, stub=28)
    s.text(62, 168, "The Last", big, 900); s.text(62, 168 + big * .98, "Drop", big, 900)
    s.text(66, h - 142, "Postmortem of a buffer", 30, 600)
    s.text(66, h - 102, "that never got flushed.", 30, 600)
    s.text(66, h - 56, "1,000 virtual men. One bend.", 23, 400, PALE)
    # the warning sign
    X, Y, b = (w - 196, 70, 2.05) if w > 1400 else (w - 156, 58, 1.6)
    q = lambda a, c: (X + a * b, Y + c * b)
    s.poly([q(-54, 0), q(54, 0), q(72, 150), q(-72, 150)], YELLOW, 7)
    s.bg = YELLOW
    s.boxers(X, Y + 44 * b, 66 * b, True, INK, YELLOW, 8); s.bg = BLUE
    s.text(X, Y + 107 * b, "Caution", 16 * b, 900, INK, "center", zorder=9)
    s.text(X, Y + 125 * b, "wet boxers", 16 * b, 900, INK, "center", zorder=9)
    s.save(path or ROOT / "media/hero.png")


def every_man():
    s = Sign(1400, 660)
    s.title("Every man? It depends on who is asking, and how.", "Each block is 100 men. Yellow ones report a dribble after they have finished.")
    data = [("Finland, 2012", 58.1, "ages 30 to 80", "4,384 men, by post"), ("Taiwan, 2023", 22.4, "ages 31 to 86", "1,037 men, health survey"),
            ("Poland, 2020", 6.8, "age 40 and up", "2,612 men, national sample")]
    for j, (who, pct, a, b) in enumerate(data):
        x0 = 66 + j * 434
        for i in range(100):
            wet = i >= 100 - round(pct)
            s.boxers(x0 + 14 + i % 10 * 39, 160 + i // 10 * 27, 24, False, YELLOW if wet else STEEL, seam=False)
        s.text(x0, 500, f"{pct}%", 76, 900)
        s.text(x0, 544, who, 24, 600); s.text(x0, 575, b, 19, 400, PALE); s.text(x0, 601, a, 19, 400, PALE)
    s.save(HERE / "1-every-man.png")


def hundred_shakes():
    ks, med, _ = medians("shakes.csv", "shakes"); by = dict(zip(ks, med))
    sw = dict(zip(*medians("start.csv", "fingers_behind")[:2]))[3.0]
    bow = dict(zip(*medians("bow.csv", "lean_deg")[:2]))[40]
    s = Sign(1400, 700)
    s.title("One hundred shakes", "Drops left behind in the median man. Every yellow drop is one real drop, 0.05 mL.")
    rows = [(f"{int(n)} shakes" if n else "Do nothing", by[n]) for n in (0, 3, 8, 20, 100)] + [("2 sweeps", sw), ("One deep bow", bow)]
    for i, (name, v) in enumerate(rows):
        y = 180 + i * 66 + (26 if i > 4 else 0)
        s.text(48, y + 10, name, 27, 900 if i > 4 else 600)
        drops(s, 300, y + 2, v / DROP, 12, 43)
        s.text(300 + round(v / DROP) * 43 + 4, y + 11, f"{v / DROP:.0f}", 30, 900)
    s.line([48, 1352], [484, 484], STEEL, 2)
    s.save(HERE / "2-one-hundred-shakes.png")


def where_to_start():
    ks, med, wet = medians("start.csv", "fingers_behind"); by = dict(zip(ks, med))
    s = Sign(1400, 720); t = Tube(free=22)
    s.title("Start three fingers back", "Where the sweep begins, and how many drops the median man keeps after two of them.")
    k = 9.6; x0, y0 = 214, 268
    xs, ys, R = t.draw(s, x0, y0, k, puddle()[:t.n], wall=8, stub=10)
    for f, dy in ((3, 0), (2, 0), (1, 0), (0, 0)):
        sp = t.scrotum - f * 17
        X = xs[0] - 62 if sp < 0 else xs[int(sp)]
        good = f >= 2
        c = WHITE if good else YELLOW
        fingertip(s, X, 432, 5.2, 0, c, 5, 7)
        s.text(X, 612, f"{by[f] / DROP:.0f}", 50, 900, c, "center", zorder=9)
        s.text(X, 646, "right behind it" if f == 0 else f"{f} finger{'s' if f > 1 else ''}", 20, 600, WHITE, "center", zorder=9)
    s.text(48, 678, "Drops left, by distance behind the scrotum", 19, 400, PALE, zorder=9)
    # the whole curve
    X0, X1, Y0, Y1 = 985, 1330, 560, 262
    px = lambda f: X1 - (X1 - X0) * f / 4; py = lambda v: Y0 - (Y0 - Y1) * v / 1200
    s.box(X0 - 92, Y1 - 78, 475, 455, BLUE, STEEL, 2, 12, 6)
    s.text(X0 - 66, Y1 - 40, "Every quarter-finger, 200 men", 20, 600, zorder=9)
    for v in (0, 500, 1000):
        s.line([X0, X1], [py(v)] * 2, STEEL, 1.5, 7); s.text(X0 - 14, py(v) + 6, f"{v / DROP:.0f}", 18, 400, PALE, "right", zorder=9)
    s.line(px(ks), py(med), WHITE, 5, 8)
    for f in range(5):
        s.text(px(f), Y0 + 32, f"{f}", 18, 400, PALE, "center", zorder=9)
    s.dot(px(3), py(by[3]), 9, WHITE, BLUE, 3, 9)
    s.text((X0 + X1) / 2, Y0 + 62, "fingers behind", 18, 400, PALE, "center", zorder=9)
    s.save(HERE / "3-where-to-start.png")


def resonance():
    t = table("resonance.csv"); c, f = np.unique(t["coupling"]), np.unique(t["freq_hz"])
    z = t["left_ul"].reshape(len(c), len(f)) / DROP
    s = Sign(1400, 720)
    s.title("What shaking would need", "Drops left in the reference man after 8 shakes, if the bend moved with the tip.")
    cm = LinearSegmentedColormap.from_list("pee", [DEEP, "#5B6FA0", "#B79C4A", YELLOW])
    X0, X1, Y0, Y1 = 150, 1130, 600, 150
    s.ax.imshow(z, origin="lower", extent=[X0, X1, Y0, Y1], cmap=cm, vmin=0, vmax=40, aspect="auto", interpolation="bicubic", zorder=2)
    s.ax.set_xlim(0, s.w); s.ax.set_ylim(s.h, 0)
    y = lambda q: Y0 - (Y0 - Y1) * q; x = lambda q: X0 + (X1 - X0) * (q - 1) / 7
    for q in (0, .25, .5, .75, 1):
        s.text(X0 - 16, y(q) + 6, f"{q:.0%}", 19, 400, PALE, "right")
    for q in range(1, 9):
        s.text(x(q), Y0 + 32, str(q), 19, 400, PALE, "center")
    s.text((X0 + X1) / 2, Y0 + 66, "Shakes per second", 20, 600, ha="center")
    s.text(56, (Y0 + Y1) / 2, "Share of the shake that reaches the bend", 20, 600, ha="center", va="center", rotation=90)
    s.line([X0, X1], [y(.2)] * 2, INK, 4, 4, dashes=(3, 2))
    s.text(X1 - 18, y(.2) + 32, "The 1,000 men live below this line", 21, 600, INK, "right", zorder=5)
    i, j = np.unravel_index(z.argmin(), z.shape)
    s.dot(x(f[j]), y(c[i]) + (10 if c[i] > .97 else 0), 9, "none", WHITE, 4, 5)
    s.text(x(f[j]) + 20, y(c[i]) + (32 if c[i] > .9 else 6), f"Best case: {z.min():.0f} drops, at {f[j]:g} per second", 21, 600, zorder=5)
    for n, v in enumerate(np.linspace(40, 0, 90)):
        s.box(1190, Y1 + n * 5, 34, 5.6, cm(v / 40), r=.01, z=3)
    for v in (40, 20, 0):
        s.text(1238, Y1 + (40 - v) / 40 * 450 + 7, f"{v} drops", 19, 400, PALE)
    s.save(HERE / "4-what-shaking-would-need.png")
    return z.min(), f[j], c[i]


def the_bow():
    ks, med, wet = medians("bow.csv", "lean_deg"); by, w = dict(zip(ks, med)), dict(zip(ks, wet))
    s = Sign(1400, 760)
    s.title("The bow", "Tip the pelvis forward and the bend runs downhill. Drops left, and men with wet boxers.")
    for i, a in enumerate((0, 10, 20, 30, 40)):
        x, hip, q = 160 + i * 262, 372, math.radians(a)
        s.line([x, x], [hip, 508], WHITE, 34, 3)
        up = np.array([math.sin(q), -math.cos(q)])
        sh = np.array([x, hip]) + up * 104; s.line([x, sh[0]], [hip, sh[1]], WHITE, 44, 3)
        hd = np.array([x, hip]) + up * 164; s.dot(*hd, 25)
        el = sh + np.array([math.sin(q * .2) * 8 + 5, 66]); s.line([sh[0], el[0]], [sh[1], el[1]], BLUE, 24, 4); s.line([sh[0], el[0]], [sh[1], el[1]], WHITE, 14, 5)
        s.text(x - 26, 562, f"{a}°", 34, 900)
        n = by[a] / DROP
        for d in range(round(n)):
            s.drop(x - 16 + d % 8 * 24, 656 + d // 8 * 31, 7.5)
        s.text(x - 26, 594, f"{n:.0f} drops left", 22, 600); s.text(x - 26, 622, f"{w[a]:.0%} of men wet", 20, 400, PALE)
    s.save(HERE / "5-the-bow.png")


def release():
    t = table("release.csv"); order = np.argsort(-t["nothing"])
    s = Sign(1400, 1090)
    s.title("The release test", "The same 1,000 men, four times. Yellow: more than 10 drops left. A man keeps his place in every panel.")
    for p, (c, name) in enumerate((("nothing", "Do nothing"), ("shake_8", "8 shakes"), ("sweep_2", "2 sweeps, 3 shakes"), ("bow_30", "30° bow, 3 shakes"))):
        x0, y0 = 52 + p % 2 * 664, 214 + p // 2 * 440
        v = t[c][order]
        s.text(x0, y0 - 24, name, 26, 900)
        s.text(x0 + 632, y0 - 24, f"{(v > 500).sum()} wet", 26, 900, YELLOW, "right")
        for i in range(1000):
            s.boxers(x0 + 8 + i // 20 * 12.65, y0 + 8 + i % 20 * 17.6, 10.6, False, YELLOW if v[i] > 500 else STEEL, seam=False)
    s.text(52, 1050, "Men run from most left behind (far left) to least (far right).", 19, 400, PALE)
    s.save(HERE / "6-the-release-test.png")


def firmness():
    ks, med, wet = medians("seal.csv", "seal"); shake = dict(zip(*[medians("shakes.csv", "shakes")[i] for i in (0, 2)]))[8]
    s = Sign(1400, 620)
    s.title("A half-hearted finger is just a hand down there", "Men with wet boxers after two sweeps, by how far the fingers close the tube.")
    X0, X1, Y0, Y1 = 150, 1150, 510, 160
    x = lambda q: X0 + (X1 - X0) * (np.asarray(q) - .5) / .5; y = lambda q: Y0 - (Y0 - Y1) * np.asarray(q)
    s.box(x(.8), Y1, x(.98) - x(.8), Y0 - Y1, DEEP, r=.01)
    s.text((x(.8) + x(.98)) / 2, Y1 + 30, "assumed range", 19, 400, PALE, "center")
    for q in (0, .25, .5, .75, 1):
        s.line([X0, X1], [y(q)] * 2, STEEL, 1.5, 1.5); s.text(X0 - 16, y(q) + 6, f"{q:.0%}", 19, 400, PALE, "right")
    for q in (.5, .6, .7, .8, .9, 1):
        s.text(x(q), Y0 + 32, f"{q:.0%}", 19, 400, PALE, "center")
    s.text((X0 + X1) / 2, Y0 + 66, "How much of the tube the fingers close", 20, 600, ha="center")
    s.line([X0, X1], [y(shake)] * 2, YELLOW, 4, 3); s.text(X1 + 16, y(shake) + 7, "8 shakes", 21, 600)
    s.line(x(ks), y(wet), WHITE, 5, 4)
    for a, b in zip(ks, wet):
        s.dot(x(a), y(b), 7, WHITE, BLUE, 2.5, 5)
    s.text(X1 + 16, y(wet[-1]) + 7, "2 sweeps", 21, 600)
    s.save(HERE / "7-how-firmly.png")


def patch():
    """The instructions, as they should hang above every urinal."""
    out = "/tmp/lastdrop-patch.csv"
    subprocess.run([str(ROOT / "lastdrop"), "--quiet", "--sweep", "1", "--shake", "3", "--seal", ".93", "--trace", out], check=True, stdout=subprocess.DEVNULL)
    d = np.genfromtxt(out, delimiter=",", skip_header=1); t = Tube()
    s = Sign(1400, 560)
    grip = d[:, 2] > -1e6
    pick = [np.searchsorted(d[:, 0], 2.9), np.where(grip)[0][4], np.where(grip & (d[:, 2] > 36))[0][0], len(d) - 1]
    says = [("Wait", "three seconds"), ("Press", "three fingers back"), ("Slide", "forward, then repeat"), ("Shake", "gently, then zip")]
    for p, (i, (name, sub)) in enumerate(zip(pick, says)):
        x0 = 40 + p * 334; row = d[i]; finger, area, k = row[2], row[5:], 2.35
        s.dot(x0 + 36, 72, 25, YELLOW); s.text(x0 + 36, 82, str(p + 1), 28, 900, INK, "center", zorder=5)
        s.text(x0 + 74, 86, name, 38, 900); s.text(x0 + 12, 512, sub, 23, 600)
        if p:
            s.line([x0 - 8, x0 - 8], [50, 510], STEEL, 2)
        press = finger > -1e6
        sq = pinch(t, finger, .93 * press)
        if p == 3:
            for g in (-.3, .22):
                xs, ys, _ = t.xy(g); s.line(x0 + 76 + xs[60:] * k, 226 - ys[60:] * k, STEEL, 12, 2.5)
        xs, ys, R = t.draw(s, x0 + 76, 226, k, area, 0, 0, wall=5, stub=22, squeeze=sq)
        if press:
            c = int(np.clip(finger, 0, t.n - 1)); X, Y, a = under(t, xs, ys, c, R[c] * 1.35 * sq[c], k)
            fingertip(s, X + min(0, finger) * k * .3, Y - min(0, finger) * k, 3.0, a, WHITE, 5, 8)
        if p == 0:
            s.dot(x0 + 92, 400, 44, "none", WHITE, 6); s.line([x0 + 92, x0 + 92, x0 + 114], [372, 400, 412], WHITE, 6)
        if p == 2:
            s.line([x0 + 60, x0 + 160], [440, 440], YELLOW, 7); s.line([x0 + 142, x0 + 160, x0 + 142], [422, 440, 458], YELLOW, 7)
    s.save(ROOT / "media/how-to.png")


def buttons():
    for name, label, bg, fg in (("play", "Play the game", YELLOW, INK), ("film", "Watch the film", BLUE, WHITE), ("model", "Read the model", BLUE, WHITE), ("data", "Get the data", BLUE, WHITE)):
        s = Sign(300, 84, bg, border=False); s.box(7, 7, 286, 70, None, fg, 3, 28)
        s.text(150, 53, label, 29, 900, fg, "center"); s.save(ROOT / f"media/button-{name}.png")


ALL = {f.__name__: f for f in (hero, every_man, hundred_shakes, where_to_start, resonance, the_bow, release, firmness, patch, buttons)}
if __name__ == "__main__":
    for n in sys.argv[1:] or list(ALL) + ["social"]:
        if n == "social":
            hero(ROOT / "media/social-preview.png", 1280, 640, 96)
        else:
            print(n, ALL[n]() or "")
