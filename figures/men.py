"""Eight kinds of men, the leaderboard, and the meeting.   python3 figures/men.py [cards|leaderboard|meeting]"""
import json

from comic import *

SRC = (ROOT / "docs/men.js").read_text(encoding="utf-8"); TYPES = json.loads(SRC[SRC.index("const TYPES = ") + 14:SRC.rindex("];") + 1])
SUIT, CARDS = "#B7BCC9", ROOT / "docs/cards"
LOOKS = {"rusher": "scared", "shaker": "worried", "helicopter": "yell", "scroller": "flat", "skimmer": "smug", "plumber": "happy", "perfectionist": "flat", "gentleman": "relief"}


class On:
    """Draw in the man's own coordinates, so things stay on him however he leans."""
    def __init__(self, s, x, y, k, turn=0): self.s, self.a = s, (x, y, k, turn)
    def __enter__(self):
        x, y, k, turn = self.a; c = self.s.c; c.save(); c.translate(x, y); c.rotate(turn); c.scale(k, k); c.translate(-235, -480); return 6 / k ** .75
    def __exit__(self, *e): self.s.c.restore()


def fist(s, x, y, lw, r=44):
    s.dot(x, y, r, SKY, lw, r * .9)
    for i in (-1, 0, 1): s.line([(x + r * .15, y + i * r * .42), (x + r * .72, y + i * r * .42)], lw * .7)


def dress(s, n, x, y, k, wet=0, small=False, seed=0):
    """Him, with what he brought. small keeps only what fits next to a name."""
    turn = {"rusher": .1, "gentleman": .26}.get(n, 0); gaze = {"scroller": (-.35, .95), "skimmer": (-.5, .3), "rusher": (.9, 0), "helicopter": (0, -.8), "perfectionist": (.45, .4)}.get(n, (0, 0)); On_ = lambda: On(s, x, y, k, turn)
    if n == "helicopter":
        with On_() as lw: s.line([(262, 96), (262, -22)], lw * 2.4)
    o = dict(shirt=WHITE, tie="#D9281C") if n == "rusher" else dict(shirt=NAVY) if n == "gentleman" else {}
    man(s, x, y, k, LOOKS[n], wet, gaze, turn=turn, sweat=n == "rusher", lw=6 if k > .4 else 4.6, **o)
    with On_() as lw:
        if n == "helicopter":
            s.dot(150, -24, 116, WHITE, lw, 17, -.05); s.dot(374, -24, 116, WHITE, lw, 17, .05); s.dot(262, -26, 17, PEE, lw)
            if not small:
                for d in (-1, 1): s.line(smooth([(262 + d * 160, -74), (262 + d * 250, -58), (262 + d * 292, -30)]), lw * 1.2, WHITE)
        if n == "scroller":
            for a, b in ((-30, 330), (30, 300), (100, 305)): s.line([(56 + a * .55, 338), (a - 14, b - 40)], lw * 1.1, "#8FD8FF") if not small else None
            s.c.save(); s.c.translate(70, 436); s.c.rotate(-.12); s.box(-56, -84, 112, 176, INK, lw, 18); s.box(-43, -68, 86, 138, "#8FD8FF", 0, 6); s.dot(0, 0, 26, WHITE, lw * .8); s.shape([(-8, -13), (-8, 13), (14, 0)], INK, 0); s.c.restore(); fist(s, 18, 474, lw)
        if n == "skimmer":
            s.c.save(); s.c.translate(424, 420); s.c.rotate(.14); s.box(-86, -92, 172, 200, WHITE, lw, 6); s.text(-68, -48, "HOW TO", 36, "bold")
            for i in range(6): s.line([(-66, -24 + i * 21), (62 - i % 2 * 30, -24 + i * 21)], lw * .8, INK if i < 2 else "#CFCFCF")
            s.c.restore(); fist(s, 500, 452, lw)
        if n == "plumber":
            s.c.save(); s.c.translate(420, 404); s.c.rotate(.42); s.box(-19, -30, 38, 170, "#D9281C", lw, 14); s.shape([(-46, -40), (-52, -96), (-30, -126), (-16, -122), (-16, -84), (20, -84), (20, -122), (36, -124), (54, -92), (46, -40), (20, -22), (-20, -22)], "#D6DAE4", lw); s.c.restore(); fist(s, 402, 462, lw)
        if n == "perfectionist":
            for X, Y in ((167, 342), (298, 346)): s.dot(X, Y, 56, None, lw * 1.5)
            s.line(smooth([(222, 336), (232, 328), (243, 337)]), lw * 1.5); s.line([(112, 334), (84, 318)], lw * 1.5); s.line([(354, 340), (384, 328)], lw * 1.5)
            for X, Y, r in ((40, 180, 26), (476, 170, 20), (450, 236, 14)) if not small else (): s.shape([(X, Y - r), (X + r * .25, Y - r * .25), (X + r, Y), (X + r * .25, Y + r * .25), (X, Y + r), (X - r * .25, Y + r * .25), (X - r, Y), (X - r * .25, Y - r * .25)], PEE, lw * .7)
        if n == "gentleman":
            s.shape(smooth([(231, 398), (258, 392), (290, 404), (318, 388), (330, 368), (326, 402), (296, 424), (256, 418), (231, 408), (206, 418), (166, 424), (136, 402), (132, 368), (144, 388), (172, 404), (204, 392)], True), INK, 0)
            s.dot(298, 346, 52, None, lw * 1.3, ink="#FFE27A"); s.line(smooth([(348, 356), (376, 400), (384, 470)]), lw * .8, "#FFE27A")
            s.shape([(232, 510), (164, 476), (164, 544)], "#D9281C", lw); s.shape([(238, 510), (306, 476), (306, 544)], "#D9281C", lw); s.dot(235, 510, 18, "#D9281C", lw)
            s.c.save(); s.c.translate(262, 88); s.c.rotate(-.16); s.box(-62, -112, 124, 116, INK, lw, 8); s.box(-62, -36, 124, 26, "#D9281C", 0, 1); s.box(-104, -8, 208, 24, INK, lw, 12); s.c.restore()


def odds():
    t = table("types.csv"); return {w["id"]: (int(np.sum(t[w["id"]] > 500)), float(np.median(t[w["id"]])) / 50) for w in TYPES}


def card(w, wet):
    """A trading card. The stain is as big as the odds."""
    n = w["id"]; s = Sheet(600, 860, w["sky"], edge=9, r=30); st = wet / 480 if wet > 60 else 0; X, Y, k = 300, 700, .84; tip, by = (300, 392), 172
    if n == "rusher":
        for y in (330, 400, 470, 540, 610): s.line([(-10, y), (70 + y * 37 % 60, y)], 9, WHITE)
        s.dot(508, 262, 58, WHITE, 7); s.line([(508, 226), (508, 262), (532, 276)], 7); X = 320; tip = (330, 386)
    if n == "shaker":
        for d in (-1, 1):
            for r in (0, 26): s.line(smooth([(X + d * (214 + r), 450), (X + d * (230 + r), 520), (X + d * (214 + r), 590)]), 8)
    if n == "helicopter": k, by, tip = .74, 166, (300, 296)
    if n == "scroller":
        for a, b, r in ((90, 220, 3), (520, 240, 4), (500, 420, 3), (70, 400, 4), (548, 560, 3)): s.dot(a, b, r, WHITE, 0)
        X = 330; tip = (330, 392)
    if n == "skimmer": X, tip = 270, (270, 392)
    if n == "plumber": X, tip = 270, (270, 392)
    if n == "gentleman": k, X, Y, tip, by = .74, 250, 704, (322, 330), 170
    dress(s, n, X, Y, k, st); size = 38; say = w["line"]; bw = max(width(l, size, "bold") for l in say) + 58; bh = 36 + 42 * len(say)
    bx = {"gentleman": 40, "rusher": 60}.get(n, min(max(tip[0] - bw / 2, 24), 576 - bw)); s.bubble(bx, by, bw, bh, tip, say, size, at=min(.86, max(.14, (tip[0] - bx) / bw)) if n not in ("gentleman",) else .8)
    s.box(-10, 700, 620, 200, INK, 0, 1); name = w["name"].upper().replace("THE ", "")
    s.fat(300, 128, name, min(112, 112 * 510 / width(name, 112, "fat", -2.2)), PEE if w["sky"] in (WHITE, LIME) else LIME if w["sky"] != "#C0F904" else PEE, "center", seed=len(n) + 3)
    s.text(40, 752, "HIS MOVE", 24, "bold", "#B9B9B9"); s.text(40, 806, w["move"], 41, "bold", LIME); s.text(560, 752, "STILL WET", 24, "bold", "#B9B9B9", "right"); s.text(560, 806, f"{wet / 10:.0f}%", 48, "bold", PEE if wet > 60 else WHITE, "right")
    s.save(CARDS / f"{n}.png", len(n) % 3)


def cards():
    CARDS.mkdir(exist_ok=True); o = odds()
    for w in TYPES: card(w, o[w["id"]][0])


def leaderboard():
    o = odds(); row = sorted(TYPES, key=lambda w: o[w["id"]][0]); s = Sheet(1500, 1290)
    s.fat(50, 128, "THE LEADERBOARD", 92, seed=2); s.text(1450, 78, "The same 1,000 men, eight times.", 28, "bold", ha="right"); s.text(1450, 114, "One pair is 50 men. Yellow is wet.", 26, ha="right"); s.box(40, 172, 1420, 1074, WHITE, 6, 26)
    for r, w in enumerate(row):
        y = 240 + r * 133; wet, med = o[w["id"]]
        if r == 0:
            with s.panel(43, 175, 1414, 128, LIME, 22, 0): pass
        if r: s.line([(66, y - 65), (1434, y - 65)], 3, "#D5D5D5" if r > 1 else INK)
        s.fat(104, y + 26, str(r + 1), 60, PEE if r == 0 else WHITE, "center", seed=r, jig=.5)
        with s.panel(158, y - 57, 128, 114, w["sky"], 12, 5): dress(s, w["id"], 222, y + 44, .2, wet / 480 if wet > 60 else 0, True)
        s.text(316, y + 2, w["name"], 38, "bold"); s.text(316, y + 36, w["move"].capitalize(), 25)
        for i in range(20): s.boxers(700 + i % 10 * 42, y - 22 + i // 10 * 44, 34, PEE if i < round(wet / 50) else WHITE, 2.6)
        s.text(1246, y + 18, f"{wet:,}", 56, "bold", ha="right"); s.text(1262, y - 4, "wet", 25, "bold"); s.text(1262, y + 24, f"{med:.0f} drops left", 23)
    s.save(HERE / "8-the-leaderboard.png"); print({k: (a, round(b, 1)) for k, (a, b) in o.items()})


# ---- the adventure in the README ----
def scene(name, look, says, wet=0, turn=0, x=870, extra=None, shake=False, **k):
    s = Sheet(1200, 480, "#DDF3FF", scale=1.5)
    for i in range(6):
        s.line([(0, 30 + i * 90), (1200, 30 + i * 90)], 4, "#A9D8F2")
        for j in range(12): s.line([(i % 2 * 55 + j * 110, 30 + i * 90), (i % 2 * 55 + j * 110, 120 + i * 90)], 4, "#A9D8F2")
    if extra: extra(s)
    man(s, x, 436, .76, look, wet, turn=turn, shirt=SUIT, tie="#D9281C", **k)
    if shake:
        for d in (-1, 1):
            for q in (0, 26): s.line(smooth([(x + d * (196 + q), 190), (x + d * (212 + q), 260), (x + d * (196 + q), 330)]), 8)
    w = max(width(l, 62, "bold") for l in says) + 90; h = 70 * len(says) + 60; s.bubble(56, 90, w, h, (max(56 + w + 60, x - 190), 300), says, 62, at=.62); s.save(ROOT / f"media/meeting-{name}.png", len(name) % 3)


def boss(s):
    man(s, 1086, 470, .56, "flat", 0, (-.9, -.1), skin="#FFB48A", shirt=NAVY, tie=PEE, lw=6)


def clock(s):
    s.dot(1112, 108, 62, WHITE, 8); s.line([(1112, 66), (1112, 108), (1098, 80)], 8)


def meeting():
    scene("start", "worried", ["MEETING IN 2", "MINUTES."], x=850, extra=clock)
    scene("shake", "yell", ["100 SHAKES.", "39 LEFT."], 1.6, .08, shake=True)
    scene("skim", "sad", ["STILL 40.", "BUT I SWEPT!"], 1.6)
    scene("sweep", "happy", ["9 LEFT.", "I'M DRY!"])
    scene("bow", "relief", ["4 LEFT. DRY.", "HELLO, BOSS."], 0, .34, 700, boss)
    scene("zip", "scared", ["ALL 40.", "HELLO, TEAM."], 2.6)


if __name__ == "__main__":
    for n in sys.argv[1:] or ("cards", "leaderboard", "meeting"):
        globals()[n]()
