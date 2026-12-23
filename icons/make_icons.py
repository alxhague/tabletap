# Home-screen icons: a player's disc on the table with the Glove pointing down at it, drawn from the game's own hand
# art and its default colours (index.html), then rendered to PNG.
#
#     python3 icons/make_icons.py        (needs Playwright; set CHROME to a Chrome or Chromium binary if it has none of its own)
#
# icon-512, icon-192 and apple-touch-icon fill the square with the disc. icon-maskable-512 is the same picture with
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
    hand_h = disc_r * 2 * 104 / 150                      # the hand is as tall in its disc as it is in the game
    w = hand_h * 100 / 150
    x = 256 - w / 2 - w * 0.035                          # the thumb sticks out to the right: sit the hand a touch left so it looks centred
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
<rect width="512" height="512" fill="{TABLE}"/>
<circle cx="256" cy="256" r="{disc_r}" fill="{DISC}"/>
<svg x="{x:.2f}" y="{256 - hand_h / 2:.2f}" width="{w:.2f}" height="{hand_h:.2f}" viewBox="0 0 100 150" overflow="visible" fill="{TABLE}">{glove}</svg>
</svg>'''
FULL, PADDED = icon(206), icon(172)                     # 172: well inside the 205 px circle that every launcher shape keeps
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
