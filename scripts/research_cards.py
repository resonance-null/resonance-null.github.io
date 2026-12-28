"""Render 1200x630 preview cards from a local preview of docs/."""
import shutil
import sys
from playwright.sync_api import sync_playwright
from build_research import DOC, ARTICLE, route

BASE = "http://127.0.0.1:" + str(int(sys.argv[1]) if len(sys.argv)>1 else 8000)
CSS = """
body {width:1200px;height:630px;background:#171b2a}
header, .by, .action, .headline p, .experiment output, .experiment [role=group], .phase input, .notesfoot, .list, .paper, aside {display:none!important}
.spread.wrap {width:1060px;gap:4%;height:630px;position:relative;padding:80px 0 42px;grid-template-columns:1.26fr 1fr}
.spread:before {content:'Ø   Resonance Null';font:600 28px var(--sans);position:absolute;top:44px;width:100%;padding-bottom:20px;border-bottom:1px solid #695d52}
.spread:after {content:'28 . 12 . 2026';position:absolute;top:54px;right:0;font:17px monospace;letter-spacing:.07em;color:#e3b78a}
.headline h1 {font-size:62px;line-height:1.09;max-width:99%;overflow-wrap:normal}
.kicker {font-size:18px;margin-bottom:26px}
.plate {font-size:21px}
.experiment svg {overflow:visible}
.phase p {margin-top:24px}
"""
if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("google-chrome"))
        tab = browser.new_page(viewport={"width":1200,"height":630}, reduced_motion='reduce')
        out = DOC/'research/cards'
        out.mkdir(exist_ok=True)
        for lang in ['en','uk']:
            for key in ['',*ARTICLE]:
                res = tab.goto(BASE+route(key,lang))
                assert res.status == 200 and tab.locator('h1').count() == 1
                tab.add_style_tag(content=CSS)
                tab.evaluate("document.fonts.ready")
                box=tab.locator('h1').bounding_box()
                assert box['y']+box['height'] < 595 and tab.locator('h1').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
                tab.screenshot(path=str(out/f'{key or "index"}-{lang}.jpg'),quality=92)
        browser.close()
