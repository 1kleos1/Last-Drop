"""Shake against sweep, the same man twice.   python3 figures/animate.py"""
import subprocess

from comic import *


def trace(name, *flags):
    out = f"/tmp/lastdrop-{name}.csv"; subprocess.run([str(ROOT / "lastdrop"), "--quiet", "--trace", out, *flags], check=True, stdout=subprocess.DEVNULL)
    return np.genfromtxt(out, delimiter=",", skip_header=1)


def at(d, t):
    return d[min(len(d) - 1, np.searchsorted(d[:, 0], t))]


def grip(s, t, k, x0, y0, row, **o):
    """The pipe, and a finger if there is one."""
    f = row[2]; on = f > -1e6; sq = pinch(t, f, .93 * on); xs, ys, R = t.draw(s, x0, y0, k, row[5:], row[1], row[3], squeeze=sq, **o)
    if on:
        i = int(np.clip(f, 0, t.n - 1)); X, Y, a = under(t, xs, ys, i, R[i], k); finger(s, X + min(0, f) * k * .5, Y - min(0, f) * k, k * .9, a, 5)
    return xs, ys


def film(frames, name, ms, colors=24):
    write_gif(frames, ROOT / f"media/{name}.gif", ms, colors); h, w = frames[0].shape[:2]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-framerate", f"{1000 / ms}", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-movflags", "+faststart", ROOT / f"media/{name}.mp4"], stdin=subprocess.PIPE)
    for f in frames:
        a = f[..., 3:].astype(np.uint16); p.stdin.write((f[..., :3] * a // 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()


def duel(fps=16):
    jobs = (("SHAKE", ["--shake", "8"]), ("SWEEP", ["--sweep", "2", "--shake", "3"])); T = [trace(n, "--wait", "1.2", "--seal", ".93", *a) for n, a in jobs]; tube = Tube(); out = []
    for n in range(int((max(d[-1, 0] for d in T) + 2.4) * fps)):
        sec = n / fps; s = Sheet(1240, 640, scale=1); s.line([(620, 44), (620, 596)], 6)
        for p, ((name, _), d) in enumerate(zip(jobs, T)):
            row = at(d, sec); x0 = 24 + p * 604; done = sec > d[-1, 0]; wet = row[4] > 500; left = round(row[4] / 50)
            s.fat(x0 + 26, 112, name, 84, seed=p + 1); s.fat(x0 + 560, 118, str(left), 100, PEE if wet else WHITE, "right", seed=3, jig=.3); s.text(x0 + 560, 160, "drops left", 24, "bold", ha="right")
            grip(s, tube, 3.7, x0 + 140, 272, row)
            look = ("worried" if wet else "happy") if done else "flat" if row[2] > -1e6 else "yell" if abs(row[1]) > .03 else "relief"
            man(s, x0 + 128, 598, .4, look, 1.4 if done and wet else 0, turn=row[1] * .35, lw=5, blink=int(sec * 10) % 37 == 0)
            if done: s.bubble(x0 + 216, 520, 124, 66, (x0 + 158, 574), ["WET." if wet else "DRY!"], 34, at=.6)
        out.append(s.pixels(n // 3 % 3))
    film(out, "shake-vs-sweep", round(1000 / fps))


if __name__ == "__main__":
    duel()
