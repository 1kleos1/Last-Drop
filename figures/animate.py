"""Films the same man twice: eight shakes, then two sweeps.   python3 figures/animate.py"""
import shutil
import subprocess
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from style import *

ROOT, TMP = HERE.parent, Path("/tmp/lastdrop-frames")
W, H, FPS = 1200, 600, 20
JOBS = (("Shake", ["--shake", "8"]), ("Sweep", ["--sweep", "2", "--shake", "3"]))


def write_gif(frames, path, ms, colors=48, back=BLUE):
    """A small GIF with clear corners. Pixels that did not change are left out of each frame."""
    rgb = [Image.new("RGB", f.size, back) for f in frames]
    for a, f in zip(rgb, frames):
        a.paste(f, (0, 0), f)
    sheet = Image.new("RGB", (rgb[0].width, rgb[0].height * 6))
    for i in range(6):
        sheet.paste(rgb[i * (len(rgb) - 1) // 5], (0, i * rgb[0].height))
    pal = sheet.quantize(colors - 1, dither=Image.Dither.NONE); clear = colors - 1
    out, last = [], None
    for n, a in enumerate(rgb):
        q = np.array(a.quantize(palette=pal, dither=Image.Dither.NONE)); now = q.copy()
        if last is None:
            q[np.array(frames[0])[..., 3] < 128] = clear
        else:
            q[now == last] = clear
        im = Image.fromarray(q, "P"); im.putpalette(pal.getpalette()[:3 * clear] + [0, 0, 0]); out.append(im); last = now
    out[0].save(path, save_all=True, append_images=out[1:], duration=ms, loop=0, transparency=clear, disposal=1, optimize=False)


def trace(args, name):
    out = f"/tmp/lastdrop-{name}.csv"
    subprocess.run([str(ROOT / "lastdrop"), "--quiet", "--wait", "1.2", "--seal", ".93", "--trace", out, *args], check=True, stdout=subprocess.DEVNULL)
    return np.genfromtxt(out, delimiter=",", skip_header=1)


def frame(job):
    n, sec, rows, last = job
    s = Sign(W, H, scale=1); t = Tube()
    for p, (name, _) in enumerate(JOBS):
        d = rows[p]; x0 = 28 + p * 586; tm, phi, finger, tip, left = d[:5]; area = d[5:]
        done, wet = last[p] and sec > last[p], left > 500
        s.text(x0 + 30, 82, name, 44, 900)
        s.text(x0 + 528, 82, f"{left / 50:.0f}", 60, 900, YELLOW if left > 500 else WHITE, "right")
        s.text(x0 + 528, 110, "drops left", 19, 400, PALE, "right")
        press = 1 if finger > -1e6 else 0
        sq = pinch(t, finger, .93 * press)
        k = 3.85
        xs, ys, R = t.draw(s, x0 + 130, 226, k, area, phi, tip, wall=6, stub=16, squeeze=sq)
        if press:
            i = int(np.clip(finger, 0, t.n - 1)); X, Y, a = under(t, xs, ys, i, R[i] * 1.35 * sq[i], k)
            fingertip(s, X + min(0, finger) * k * .5, Y - min(0, finger) * k, k, a, WHITE, 5, 8)
        if done:
            s.box(x0 + 26, 452, 250, 112, YELLOW if wet else WHITE, r=10, z=9)
            s.bg = YELLOW if wet else WHITE; s.boxers(x0 + 82, 508, 66, wet, INK, YELLOW, 10); s.bg = BLUE
            s.text(x0 + 130, 502, "Wet" if wet else "Dry", 34, 900, INK, zorder=11); s.text(x0 + 130, 534, "boxers", 25, 600, INK, zorder=11)
    s.line([W / 2, W / 2], [42, H - 42], STEEL, 2)
    s.clip(); s.fig.savefig(TMP / f"{n:04d}.png", dpi=100, transparent=True); plt.close(s.fig)


if __name__ == "__main__":
    shutil.rmtree(TMP, ignore_errors=True); TMP.mkdir()
    T = [trace(a, n) for n, a in JOBS]; ends = [x[-1, 0] for x in T]
    total = int((max(ends) + 2.2) * FPS)
    jobs = [(n, n / FPS, [x[min(len(x) - 1, np.searchsorted(x[:, 0], n / FPS))] for x in T], ends) for n in range(total)]
    with ProcessPoolExecutor() as ex:
        list(ex.map(frame, jobs, chunksize=8))
    src = ["-framerate", str(FPS), "-i", str(TMP / "%04d.png")]
    write_gif([Image.open(p) for p in sorted(TMP.glob("*.png"))], ROOT / "media/shake-vs-sweep.gif", 1000 // FPS)
    subprocess.run(["ffmpeg", "-v", "error", "-y", *src, "-vf", "format=rgba,premultiply=inplace=1,format=yuv420p", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-movflags", "+faststart", str(ROOT / "media/shake-vs-sweep.mp4")], check=True)
    print(total, "frames")
