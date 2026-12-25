"""Plays one round of the real game and films it.   pip install playwright && python3 figures/film_game.py"""
import io

from playwright.sync_api import sync_playwright

from comic import *

SETUP = """(() => { let s = 11, t = 0; Math.random = () => (s = s * 16807 % 2147483647) / 2147483647; performance.now = () => t;
  window.requestAnimationFrame = f => { window.__f = n => { t = n; f(n); }; return 0; }; })()"""
CLICKS = {14: "#shake", 26: "#shake", 38: "#shake", 58: "#sweep", 118: "#sweep", 178: "#shake", 200: "#zip"}

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1072, "height": 1000}); pg.add_init_script(SETUP); pg.goto((ROOT / "docs/index.html").as_uri())
    pg.add_style_tag(content="*{animation:none!important;transition:none!important}.top{display:none!important}header{padding-top:16px!important}.under{display:none!important}")
    pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300); y1 = pg.locator(".bar").bounding_box(); clip = {"x": 0, "y": 0, "width": 1072, "height": y1["y"] + y1["height"] + 18}; frames, clock = [], 0
    for n in range(290):
        if n in CLICKS: pg.click(CLICKS[n])
        if n == 236: pg.wait_for_timeout(1200)
        clock += 33.3; pg.evaluate("t => window.__f(t)", clock)
        if n % 2 == 0:
            im = Image.open(io.BytesIO(pg.screenshot(clip=clip))).convert("RGBA").resize((900, round(900 * clip["height"] / 1072)), Image.LANCZOS); frames.append(im)
    b.close()
w, h = frames[0].size; s = Sheet(w, h, WHITE, scale=1); edge = Image.fromarray(s.pixels(0)); inside = edge.getchannel("A")
line = Sheet(w, h, WHITE, scale=1); rim = np.array(edge); rim[..., 3] = np.where(rim[..., 0] < 110, rim[..., 3], 0); rim = Image.fromarray(rim)
write_gif([Image.composite(Image.alpha_composite(f, rim), Image.new("RGBA", (w, h)), inside) for f in frames], ROOT / "media/game.gif", 66, 64)
