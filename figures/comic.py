"""The banner, the comic, the headings and the buttons.   python3 figures/comic.py [name ...]"""
import sys

from PIL import Image

from style import *


def write_gif(frames, path, ms, colors=32, back=LIME):
    """A small GIF with clear corners. Pixels that did not change are left out of each frame."""
    frames = [f if isinstance(f, Image.Image) else Image.fromarray(f, "RGBA") for f in frames]
    rgbs = [Image.new("RGB", f.size, back) for f in frames]
    for a, f in zip(rgbs, frames):
        a.paste(f, (0, 0), f)
    sheet = Image.new("RGB", (rgbs[0].width, rgbs[0].height * 6)); base = [int(c[i:i + 2], 16) for c in (LIME, INK, WHITE, SKY, NAVY, PEE) for i in (1, 3, 5)]
    for i in range(6):
        sheet.paste(rgbs[i * (len(rgbs) - 1) // 5], (0, i * rgbs[0].height))
    clear = colors - 1; rest = sheet.quantize(colors - 7, dither=Image.Dither.NONE).getpalette()[:3 * (colors - 7)]; ink = base + rest; ink += ink[:3] * (256 - len(ink) // 3)
    pal = Image.new("P", (1, 1)); pal.putpalette(ink); out, last = [], None      # our six inks exactly, then whatever else the frames need
    for a, f in zip(rgbs, frames):
        q = np.array(a.quantize(palette=pal, dither=Image.Dither.NONE)); q[q >= clear] = 0; now = q.copy()
        if last is None:
            q[np.array(f)[..., 3] < 128] = clear
        else:
            q[now == last] = clear
        im = Image.fromarray(q); im.putpalette(ink[:3 * clear] + [0, 0, 0]); out.append(im); last = now
    out[0].save(path, save_all=True, append_images=out[1:], duration=ms, loop=0, transparency=clear, disposal=1, optimize=False)
    print(Path(path).name, len(frames), "frames", Path(path).stat().st_size // 1024, "KB")


def lines(s, x, y, r0, r1, angles, lw=7, ink=INK):
    """Little shout lines around a point."""
    for a in angles:
        q = math.radians(a); s.line([(x + r0 * math.cos(q), y + r0 * math.sin(q)), (x + r1 * math.cos(q), y + r1 * math.sin(q))], lw, ink)


# ---- banner: he shakes eight times, and then ----
def banner_frame(t, seed=0, scale=1, sticker=True):
    """t in seconds. Before 0 it is over, and it is as you see it in the first drawing."""
    s = Sheet(1280, 426, scale=scale); shaking, flight = 0 <= t < 3.2, 3.9 <= t < 4.6; over = t < 0 or t >= 4.6
    n = 8 if t < 0 or t >= 3.2 else int(t / .4) + 1
    s.text(56, 112, "THE", 68, "bold", turn=-.22); s.line([(92, 122), (196, 94)], 9)
    s.fat(34, 290, "LAST DROP", 170, seed=3)
    if sticker:
        s.burst(500, 68, 58, 13, PEE, 6, .78, 4, 1.35); s.fat(500, 87, "2.0", 46, ha="center", lw=5, deep=(.05, .07))
    if t < 3.9 or over:                                        # the drop that waits beside the P
        sag = 0 if t < 3.2 or over else (t - 3.2) * 14; s.drop(874, 250 + sag, 26, lw=6); lines(s, 874, 226, 40, 66, (-93, -62, -32), 6)
    a = math.sin(t * 2 * math.pi / .4) if shaking else 0
    mood = "happy" if 0 <= t < 3.9 else "scared" if flight else "worried"
    q = np.clip((t - 3.9) / .7, 0, 1)
    X, Y = 874 + (1146 - 874) * q, 262 + (120 - 262) * q - 4 * 190 * q * (1 - q)
    splat = 1 if t < 0 else 0 if t < 4.6 else 1.35 - .35 * min(1, (t - 4.6) / .25)
    man(s, 1085 + 16 * a, 385, .72, mood, splat, (.25 * a, 0) if not flight else ((X - 1085) / 260, -.8), turn=.07 * a, blink=(t < 0 and -1.1 < t < -.95) or 3.4 < t < 3.52, hat=(-10 * a, 0, -.05 * a), talk=.8 if over and int(t * 6) % 3 == 0 and t > 4.6 else 0)
    if shaking:
        for d in (-1, 1):
            s.line(smooth([(1085 + d * 214, 200), (1085 + d * 226, 250), (1085 + d * 214, 300)]), 6)
    if flight:
        s.drop(X, Y, 24, lw=6, turn=.9 + 1.4 * q)
    if 4.6 <= t < 5.0:
        lines(s, 1146, 120, 40, 70, range(0, 360, 45), 6)
    s.bubble(286, 318, 640, 92, (1064 + 14 * a, 352), at=.42); word = "TIME" if n == 1 else "TIMES"
    s.text(328, 378, "I SHOOK IT", 48, "bold"); s.text(664, 386, str(n), 78 if not shaking or (t % .4) > .16 else 92, "bold", ha="center"); s.text(704, 378, word, 48, "bold"); return s.pixels(seed)


def banner(fps=15):
    ts = np.arange(-2.4, 6.2, 1 / fps); write_gif([banner_frame(t, i // 3 % 3) for i, t in enumerate(ts)], ROOT / "media/last-drop.gif", round(1000 / fps), 24)


def social():
    s = Sheet(1280, 640, edge=0, scale=2)
    s.text(70, 124, "THE", 78, "bold", turn=-.18); s.line([(100, 140), (222, 114)], 10); s.fat(50, 340, "LAST", 196, seed=3); s.fat(50, 568, "DROP", 196, seed=5)
    s.drop(606, 520, 34, lw=7); lines(s, 606, 486, 50, 84, (-93, -62, -32), 7); man(s, 950, 590, 1.05, lw=8); s.bubble(560, 44, 250, 96, (770, 340), ["8 TIMES."], 44, at=.7); s.save(ROOT / "media/social-preview.png"); cv2.imwrite(str(ROOT / "docs/card.png"), cv2.resize(cv2.imread(str(ROOT / "media/social-preview.png")), (1280, 640), interpolation=cv2.INTER_AREA))


# ---- the comic ----
def comic():
    s = Sheet(1600, 1106, WHITE, scale=1.5, edge=0); g, H1, H2 = 22, 500, 540
    with s.panel(g, g, 500, H1, SKY):                           # 1. relief
        for i in range(6):
            s.line([(0, 40 + i * 92), (560, 40 + i * 92)], 4, "#1477BE")
            for j in range(6):
                s.line([(40 + j * 110 + i % 2 * 55, 40 + i * 92), (40 + j * 110 + i % 2 * 55, 132 + i * 92)], 4, "#1477BE")
        man(s, 262, 484, .74, "relief", 0, skin="#8FD8FF"); s.bubble(50, 48, 212, 84, (118, 418), ["AHHH."], 42, at=.32)
    with s.panel(g + 522, g, 500, H1, LIME):                    # 2. shaking
        man(s, 730, 500, .74, "happy", 0, turn=-.13); man(s, 850, 500, .74, "yell", 0, turn=.1)
        s.fat(794, 130, "SHAKE ×8".replace("×", "x"), 92, PEE, "center", seed=2)
    with s.panel(g + 1044, g, 512, H1, PEE):                    # 3. zip
        s.burst(1322, 270, 238, 15, WHITE, 8, .74, 3); s.fat(1322, 326, "ZIP!", 190, LIME, "center", seed=4, turn=-.1)
        s.box(1066, 14, 246, 66, WHITE, 6, 6); s.text(1189, 62, "ALL DONE.", 38, "bold", ha="center")
    y = g * 2 + H1
    with s.panel(g, y, 500, H2, NAVY):                          # 4. the drop
        for x in (120, 190, 350, 425):
            s.line([(x, y + 30), (x, y + 150 + x % 90)], 7, "#4A4CA8")
        s.drop(272, y + 330, 92, lw=10); s.line([(272, y + 36), (272, y + 96)], 8, WHITE); s.line([(240, y + 60), (240, y + 108)], 8, WHITE); s.line([(304, y + 60), (304, y + 108)], 8, WHITE)
        s.text(272, y + 492, "meanwhile, in the bend", 34, "bold", WHITE, "center")
    with s.panel(g + 522, y, 1034, H2, LIME):                   # 5. oh
        s.burst(1190, y + 150, 300, 20, WHITE, 8, .8, 6, 1.35)
        man(s, 1110, y + 524, .98, "worried", 1.35, (0, -.5), lw=7); lines(s, 1238, y + 185, 62, 104, range(-100, 100, 33), 8)
        s.fat(1420, y + 470, "SPLAT", 100, PEE, "center", seed=7, turn=.1); s.bubble(574, y + 280, 330, 158, (1082, y + 474), ["I SHOOK IT", "8 TIMES"], 46, at=.72)
    s.save(ROOT / "media/hero.png")


# ---- headings and buttons ----
HEADS = {"pick": ("Which one are you?", "smug", 0), "patch-notes": ("Patch notes 2.0", "happy", 0), "leaderboard": ("The leaderboard", "flat", 1), "meeting": ("The meeting", "scared", 1), "play": ("Play it", "yell", 0),
         "incident": ("The original incident", "worried", 1), "film": ("The film", "happy", 1), "root-cause": ("Root cause", "sad", 1.6), "patch": ("The patch", "smug", 0), "release-test": ("The release test", "flat", .6),
         "issues": ("Known issues", "worried", 1.6), "upstream": ("Already fixed upstream", "relief", 0), "run": ("Run it", "yell", 0), "credits": ("Credits", "happy", 0)}


def heads():
    out = ROOT / "media/heads"; out.mkdir(exist_ok=True)
    for i, (name, (say, look, wet)) in enumerate(HEADS.items()):
        say = say.upper(); w = width(say, 82, "fat", -1.64) + 180; s = Sheet(math.ceil(w), 132, None, edge=0)
        man(s, 62, 122, .245, look, wet, shoulders=False, lw=4.6); s.fat(136, 106, say, 82, PEE if name == "incident" else LIME if i < 5 else WHITE, seed=i, lw=6.5); s.save(out / f"{name}.png", i % 3, .8)


def buttons():
    for i, (name, say, fill) in enumerate((("play", "PLAY THE GAME", PEE), ("daily", "MAN OF THE DAY", SKY), ("film", "WATCH THE FILM", WHITE), ("notes", "PATCH NOTES", LIME))):
        w = math.ceil(width(say, 34, "bold") + 64); s = Sheet(w, 92, None, edge=0)
        s.box(10, 14, w - 18, 70, INK, 6, 24); s.box(6, 6, w - 18, 68, fill, 6, 24); s.text(w / 2 - 3, 52, say, 34, "bold", ha="center"); s.save(ROOT / f"media/button-{name}.png", i % 3, .8)


ALL = {f.__name__: f for f in (banner, social, comic, heads, buttons)}
if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
