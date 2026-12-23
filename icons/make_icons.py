# Home-screen icons: a player's disc on the table with the Glove pointing across it, the way a printer's manicule
# points, drawn from the game's own hand art and its default colours (index.html), then rendered to PNG.
#
#     python3 icons/make_icons.py        (needs Playwright; set CHROME to a Chrome or Chromium binary if it has none of its own)
#
# icon-512, icon-192 and apple-touch-icon show the disc large. icon-maskable-512 is the same picture with more
# room around it: launchers cut that one to their own shape, and only the middle 80% is sure to survive.
import asyncio, base64, os, pathlib, re
from playwright.async_api import async_playwright
OUT = pathlib.Path(__file__).resolve().parent
page_src = (OUT.parent / 'index.html').read_text()
TABLE, DISC = re.search(r"id:'moss'.*?table:\['(#[0-9a-f]{6})','(#[0-9a-f]{6})'\]", page_src, re.S).groups()   # the table and its ink
glove = re.search(r"\{name:'Glove',svg:`(.*?)`\}", page_src, re.S).group(1)
# the page's own rules for a hand: solid in the disc's ink, its details cut back to the disc's colour
glove = glove.replace('class="c"', 'fill="%s"' % DISC).replace('class="l"', 'fill="none" stroke="%s" stroke-width="4" stroke-linecap="round"' % DISC)

def icon(disc_r):
    # The art points down. Upright like that it shrinks to a T at home-screen size, so it is turned on its side:
    # 278 degrees points it to the right and a little down, thumb on top, and it still reads as a hand when tiny.
    s = disc_r * 2 * 0.72 / 150                          # it reaches 72% of the way across its disc, a touch longer than in the game
    cx, cy = 256 + disc_r * 0.0366, 256 + disc_r * 0.0868  # turned, the hand's outline sits up and left of the point it turns about: this puts it back in the middle
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
<rect width="512" height="512" fill="{TABLE}"/>
<circle cx="256" cy="256" r="{disc_r}" fill="{DISC}"/>
<g fill="{TABLE}" transform="translate({cx:.1f} {cy:.1f}) rotate(278) scale({s:.4f}) translate(-50 -75)">{glove}</g>
</svg>'''
FULL, PADDED = icon(194), icon(170)                     # 170: well inside the 205 px circle that every launcher shape keeps
(OUT / 'icon.svg').write_text(FULL)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None, headless=True, args=['--no-sandbox'])
        for name, px, svg in [('icon-512.png', 512, FULL), ('icon-192.png', 192, FULL), ('apple-touch-icon.png', 180, FULL), ('icon-maskable-512.png', 512, PADDED)]:
            page = await b.new_page(viewport={'width': px, 'height': px}, device_scale_factor=1)
            await page.set_content(f'<body style="margin:0;background:{TABLE}"><img src="data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}" style="display:block;width:{px}px;height:{px}px"></body>')
            await page.wait_for_timeout(250)
            await page.screenshot(path=str(OUT / name), clip={'x': 0, 'y': 0, 'width': px, 'height': px})
            await page.close()
        await b.close()
asyncio.run(main())
