"""Plays one round of the real game and films it.   pip install playwright && python3 figures/film_game.py"""
import io

from playwright.sync_api import sync_playwright

from animate import ROOT, Image, write_gif

SETUP = """(() => { let s = 11; Math.random = () => (s = s * 16807 % 2147483647) / 2147483647;
  window.requestAnimationFrame = f => { window.__f = f; return 0; }; })()"""
CLICKS = {12: "#shake", 24: "#shake", 36: "#shake", 48: "#shake", 66: "#sweep", 118: "#sweep", 172: "#shake", 190: "#zip"}

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1072, "height": 760})
    pg.add_init_script(SETUP); pg.goto((ROOT / "docs/index.html").as_uri())
    pg.add_style_tag(content="html,body{background:transparent!important}.sign{box-shadow:none!important}*{animation:none!important}#say{min-height:0!important}canvas{aspect-ratio:auto!important;height:330px!important}h1,.count b{font-size:54px!important}header{padding-top:16px!important}.end .floor{padding:16px 58px 18px!important}")
    pg.evaluate("document.fonts.ready"); box = pg.locator(".sign").bounding_box(); frames, clock = [], 0
    for n in range(228):
        if n in CLICKS:
            pg.click(CLICKS[n])
        if n == 191:
            pg.wait_for_timeout(400)
        clock += 33.3; pg.evaluate("t => window.__f(t)", clock)
        if n % 2 == 0:
            frames.append(Image.open(io.BytesIO(pg.screenshot(clip=box, omit_background=True))).convert("RGBA"))
    b.close()
write_gif(frames, ROOT / "media/game.gif", 66)
print(len(frames), "frames")
