"""Records ./lastdrop in a small terminal window.   python3 figures/film_terminal.py"""
import re
import subprocess

from PIL import ImageDraw, ImageFont

from animate import ROOT, Image, write_gif
from style import HERE

ARGS = ["--wait", "1", "--sweep", "2", "--shake", "3", "--seal", ".93"]
CW, CH, COLS, ROWS, PAD, BAR = 13, 26, 72, 24, 26, 50
INK, PAPER = "#E6EDF3", "#0B1222"
COLOR = {"93": "#FFC800", "34": "#2F62D0", "97": "#FFFFFF", "0": INK}
font = ImageFont.truetype(str(HERE / "fonts/OverpassMono-400.ttf"), 21)
W, H = COLS * CW + 2 * PAD, BAR + (ROWS + 4) * CH + PAD
frames = []


def window(lines):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W - 1, H - 1], 18, PAPER); d.line([0, BAR, W, BAR], "#1C2A4A", 2)
    for i, c in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        d.ellipse([24 + i * 28, 17, 40 + i * 28, 33], c)
    for y, line in enumerate(lines):
        x, color = 0, INK
        for tok in re.findall(r"\033\[\??\d*[a-zA-Z]|.", line):
            m = re.fullmatch(r"\033\[(\d+)m", tok)
            if m:
                color = COLOR.get(m[1], INK); continue
            if tok.startswith("\033"):
                continue
            X, Y = PAD + x * CW, BAR + 12 + y * CH
            if tok in "█▒":
                d.rectangle([X, Y, X + CW - (tok == "▒") * 3, Y + CH - (tok == "▒") * 3], color)
            elif tok != " ":
                d.text((X, Y), tok, color, font)
            x += 1
    frames.append(im)


cmd = "$ ./lastdrop --sweep 2 --shake 3"
for n in range(2, len(cmd) + 1, 2):
    window([cmd[:n] + "_"])
raw = subprocess.run([str(ROOT / "lastdrop"), *ARGS], capture_output=True, text=True, check=True).stdout
parts = raw.split("\033[H")[1:]
for p in parts[::2]:
    window([cmd] + p.split("\n")[:ROWS + 1])
last = parts[-1].split("\n")
for _ in range(26):
    window([cmd] + last[:ROWS + 1] + [last[-2].replace("\033[?25h", "").strip()])
write_gif(frames, ROOT / "media/terminal.gif", 66, colors=32, back=PAPER)
print(len(frames), "frames")
