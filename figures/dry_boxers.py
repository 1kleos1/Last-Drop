"""1,000 men, straight from data/release.csv, drying one sweep at a time.   python3 figures/dry_boxers.py"""
from PIL import ImageDraw, ImageFont

from animate import ROOT, Image, write_gif
from style import *

W, H, COLS, ROWS = 1400, 700, 50, 20
X0, Y0, DX, DY = 62, 176, 26, 23


def wall(col):
    v = table("release.csv")[col] > 500
    s = Sign(W, H, scale=1)
    for i in range(1000):
        s.boxers(X0 + i // ROWS * DX, Y0 + i % ROWS * DY, 20, False, YELLOW if v[i] else STEEL, seam=False)
    s.clip(); s.fig.savefig("/tmp/wall.png", dpi=100, transparent=True); plt.close(s.fig)
    return Image.open("/tmp/wall.png").convert("RGBA").copy(), np.add.reduceat(v.astype(int), np.arange(0, 1000, ROWS))


def finger():
    k = 4; im = Image.new("RGBA", (96 * k, 250 * k)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6 * k, 6 * k, 90 * k, 300 * k], 42 * k, BLUE, WHITE, 6 * k)
    d.rounded_rectangle([24 * k, 20 * k, 72 * k, 76 * k], 22 * k, BLUE, WHITE, 5 * k)
    return im.resize((96, 250), Image.LANCZOS)


f = lambda w, s: ImageFont.truetype(str(HERE / "fonts" / f"Overpass-{w}.ttf"), s)
big, mid, small = f(900, 78), f(900, 46), f(400, 22)
stages = [("8 shakes", *wall("shake_8")), ("1 sweep", *wall("sweep_1")), ("2 sweeps", *wall("sweep_2"))]
tip, frames = finger(), []


def shot(a, b, col, x=None):
    """Columns left of col show stage b, the rest still show stage a."""
    im = stages[a][1].copy()
    if col:
        cut = int(X0 - DX / 2 + col * DX); im.paste(stages[b][1].crop((0, 0, cut, H)), (0, 0))
    wet = stages[b][2][:col].sum() + stages[a][2][col:].sum()
    d = ImageDraw.Draw(im)
    d.text((50, 52), stages[b if col else a][0], WHITE, mid)
    d.text((50, 110), "Every pair is one man. Yellow is wet.", PALE, small)
    d.text((W - 146, 112), str(wet), YELLOW, big, anchor="rs"); d.text((W - 50, 112), "wet", WHITE, mid, anchor="rs")
    if x is not None:
        clip = Image.new("RGBA", im.size); clip.paste(tip, (int(x) - 48, H - 236))
        edge = Image.new("L", im.size, 0); ImageDraw.Draw(edge).rounded_rectangle([17, 17, W - 18, H - 18], 24, fill=255)
        im = Image.composite(Image.alpha_composite(im, clip), im, edge)
    frames.append(im)


for _ in range(22):
    shot(0, 0, 0)
for a in (0, 1):
    for q in np.linspace(0, 1, 46):
        x = 20 + (W + 30) * q; shot(a, a + 1, int(np.clip((x - X0 + DX / 2) / DX, 0, COLS)), x)
    for _ in range(10 + 34 * a):
        shot(a, a + 1, COLS)
write_gif(frames, ROOT / "media/dry-boxers.gif", 55, colors=24)
print([int(s[2].sum()) for s in stages], len(frames), "frames")
