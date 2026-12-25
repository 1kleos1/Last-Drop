"""1,000 men, straight from data/release.csv, drying one sweep at a time.   python3 figures/dry_boxers.py"""
from comic import *

W, H, COLS, ROWS, X0, Y0, DX, DY = 1400, 740, 50, 20, 63, 208, 26, 25
stages = [(n, table("release.csv")[c] > 500) for n, c in (("8 SHAKES", "shake_8"), ("1 SWEEP", "sweep_1"), ("2 SWEEPS", "sweep_2"))]; frames = []


def wall(v):
    s = Sheet(W, H, NAVY, scale=1)
    for i in range(1000):
        s.boxers(X0 + i // ROWS * DX, Y0 + i % ROWS * DY, 21, PEE if v[i] else WHITE, 0, band=None)
    return s


walls = [wall(v) for _, v in stages]; per = [np.add.reduceat(v.astype(int), np.arange(0, 1000, ROWS)) for _, v in stages]


def shot(a, b, col, x=None):
    """Columns left of col show stage b, the rest still show stage a."""
    s = Sheet(W, H, NAVY, scale=1); c = s.c; cut = X0 - DX / 2 + col * DX
    for w, x0, x1 in ((walls[a], cut, W), (walls[b], 0, cut)):
        c.save(); c.rectangle(x0, 0, x1 - x0, H); c.clip(); c.set_source_surface(w.im, 0, 0); c.paint(); c.restore()
    s.box(-10, -10, W + 20, 176, LIME, 7, 1); wet = per[b][:col].sum() + per[a][col:].sum()
    s.fat(46, 116, stages[b if col else a][0], 92, seed=b if col else a, jig=.6); s.fat(1226, 122, str(wet), 104, PEE, "right", jig=.2, seed=4); s.text(1246, 116, "WET", 46, "bold"); s.text(780, 80, "One pair, one man.", 28, "bold", ha="center"); s.text(780, 118, "Yellow is wet.", 28, "bold", ha="center")
    if x is not None: finger(s, x, 420, 13, 0, 8)
    frames.append(s.pixels(0))                              # a thousand pairs is enough movement


for _ in range(20): shot(0, 0, 0)
for a in (0, 1):
    for q in np.linspace(0, 1, 40):
        x = -60 + (W + 140) * q; shot(a, a + 1, int(np.clip((x - X0 + DX / 2) / DX, 0, COLS)), x)
    for _ in range(10 + 30 * a): shot(a, a + 1, COLS)
write_gif(frames, ROOT / "media/dry-boxers.gif", 60, 12, NAVY); print([int(v.sum()) for _, v in stages])
