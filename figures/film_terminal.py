"""Records ./lastdrop in a small terminal window.   python3 figures/film_terminal.py"""
import re
import subprocess

from PIL import ImageDraw, ImageFont

from comic import *

ARGS = ["--wait", "1", "--sweep", "2", "--shake", "3", "--seal", ".93"]
CW, CH, COLS, ROWS, PAD, BAR = 13, 26, 72, 24, 26, 50
TEXT, PAPER = "#FFFFFF", "#111118"
COLOR = {"93": PEE, "34": SKY, "97": WHITE, "0": TEXT}
face = ImageFont.truetype(str(HERE / "fonts/Mono-400.ttf"), 22)
W, H = COLS * CW + 2 * PAD, BAR + (ROWS + 4) * CH + PAD
frames = []


def window(lines):
    s = Sheet(W, H, PAPER, scale=1); s.box(-10, -10, W + 20, BAR + 8, LIME, 6, 1); s.text(W / 2, 34, "last drop", 26, "bold", ha="center")
    for i, c in enumerate((PEE, WHITE, SKY)): s.dot(36 + i * 34, 25, 10, c, 4)
    im = Image.fromarray(s.pixels(0)); d = ImageDraw.Draw(im)
    for y, line in enumerate(lines):
        x, color = 0, TEXT
        for tok in re.findall(r"\033\[\??\d*[a-zA-Z]|.", line):
            m = re.fullmatch(r"\033\[(\d+)m", tok)
            if m:
                color = COLOR.get(m[1], TEXT); continue
            if tok.startswith("\033"):
                continue
            X, Y = PAD + x * CW, BAR + 12 + y * CH
            if tok in "█▒":
                d.rectangle([X, Y, X + CW - (tok == "▒") * 3, Y + CH - (tok == "▒") * 3], color)
            elif tok != " ":
                d.text((X, Y), tok, color, face)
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
write_gif(frames, ROOT / "media/terminal.gif", 66, 32, PAPER)
