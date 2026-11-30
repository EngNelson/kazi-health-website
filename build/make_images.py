"""One-off: render the raster brand images with Chromium. Output is committed to build/src/img.
Naming standard: <type>-<subject>-<width>x<height>.<ext>, lowercase, hyphens, ASCII only."""
import asyncio, os
from playwright.async_api import async_playwright

B = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(B)
LOGO = os.path.join(S, "logo")
OUT = os.path.join(B, "src", "img")
FONTS = os.path.join(B, "src", "fonts")
os.makedirs(OUT, exist_ok=True)


def read(n):
    return open(os.path.join(LOGO, n), encoding="utf-8").read()


def strip_dims(svg):
    import re
    return re.sub(r'(<svg[^>]*?) width="\d+" height="\d+"', r'\1', svg, count=1)


OG = f'''<html><head><style>
@font-face{{font-family:P;font-weight:500;src:url(file://{FONTS}/poppins-500.woff)}}
@font-face{{font-family:P;font-weight:700;src:url(file://{FONTS}/poppins-700.woff)}}
body{{margin:0;width:1200px;height:630px;background:#0B1620;position:relative;overflow:hidden;font-family:P,Arial,sans-serif}}
.glow{{position:absolute;width:760px;height:760px;border-radius:50%;right:-180px;top:-200px;background:radial-gradient(circle,rgba(31,181,200,.38),rgba(31,181,200,0) 68%)}}
.glow2{{position:absolute;width:520px;height:520px;border-radius:50%;left:-160px;bottom:-260px;background:radial-gradient(circle,rgba(140,198,63,.22),rgba(140,198,63,0) 70%)}}
.logo{{position:absolute;left:88px;top:150px;width:700px}}
.logo svg{{width:100%;height:auto;display:block}}
.tag{{position:absolute;left:88px;top:372px;font-weight:500;font-size:38px;color:#8CC63F}}
.dom{{position:absolute;left:88px;bottom:70px;font-size:28px;color:#A9BBC7;letter-spacing:.02em}}
.bar{{position:absolute;left:0;right:0;bottom:0;height:10px;background:linear-gradient(90deg,#1FB5C8,#8CC63F)}}
</style></head><body><div class="glow"></div><div class="glow2"></div>
<div class="logo">{strip_dims(read("kazi-health-horizontal-dark.svg"))}</div>
<div class="tag">Technology for Better Health</div>
<div class="dom">kazihealthtechnologies.com</div><div class="bar"></div></body></html>'''


def box(svg, size, bg, pad):
    inner = size - 2 * pad
    return (f'<html><body style="margin:0;width:{size}px;height:{size}px;background:{bg};display:grid;place-items:center">'
            f'<div style="width:{inner}px">{strip_dims(svg)}</div></body></html>')



SOCIAL = lambda w, h, logo_w: f'''<html><head><style>
@font-face{{font-family:P;font-weight:500;src:url(file://{FONTS}/poppins-500.woff)}}
body{{margin:0;width:{w}px;height:{h}px;background:#0B1620;position:relative;overflow:hidden;font-family:P,Arial,sans-serif}}
.glow{{position:absolute;width:{h*1.6:.0f}px;height:{h*1.6:.0f}px;border-radius:50%;right:-{h*.4:.0f}px;top:-{h*.5:.0f}px;background:radial-gradient(circle,rgba(31,181,200,.35),rgba(31,181,200,0) 68%)}}
.logo{{position:absolute;left:{w*.07:.0f}px;top:50%;transform:translateY(-62%);width:{logo_w}px}}
.logo svg{{width:100%;height:auto;display:block}}
.tag{{position:absolute;left:{w*.07:.0f}px;top:50%;margin-top:{logo_w*.12:.0f}px;font-weight:500;font-size:{logo_w*.065:.0f}px;color:#8CC63F}}
.bar{{position:absolute;left:0;right:0;bottom:0;height:{max(6,h//60)}px;background:linear-gradient(90deg,#1FB5C8,#8CC63F)}}
</style></head><body><div class="glow"></div><div class="logo">{strip_dims(read("kazi-health-horizontal-dark.svg"))}</div>
<div class="tag">Technology for Better Health</div><div class="bar"></div></body></html>'''


def maskable(svg, size=512):
    # full-bleed Night background, mark inside the 80 percent safe zone
    inner = int(size * 0.5)
    return (f'<html><body style="margin:0;width:{size}px;height:{size}px;background:#0B1620;display:grid;place-items:center">'
            f'<div style="width:{inner}px">{strip_dims(svg)}</div></body></html>')


def export_illustrations():
    sys_path = os.path.join(B)
    import sys
    sys.path.insert(0, sys_path)
    import images
    names = {"remote": "remote-team", "devices": "any-phone", "finder": "emergency-finder"}
    out = []
    for key, nm in names.items():
        title = images.ILL[key][1]
        svg = images.standalone(key, title)
        fn = f"illustration-{nm}-960x720.svg"
        open(os.path.join(OUT, fn), "w", encoding="utf-8").write(svg)
        out.append((fn, svg))
    return out


async def shot(browser, html, w, h, name, omit_bg=False):
    pg = await browser.new_page(viewport={"width": w, "height": h})
    await pg.set_content(html)
    await pg.wait_for_timeout(300)
    await pg.screenshot(path=os.path.join(OUT, name), omit_background=omit_bg)
    await pg.close()
    print(name, os.path.getsize(os.path.join(OUT, name)) // 1024, "KB")


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        await shot(b, OG, 1200, 630, "og-kazi-health-1200x630.png")
        app = read("app-icon-512.svg")
        for s in (512, 192):
            await shot(b, f'<html><body style="margin:0;width:{s}px;height:{s}px">{strip_dims(app).replace("<svg", f"<svg width=\"{s}\" height=\"{s}\"", 1)}</body></html>', s, s, f"icon-{s}x{s}.png")
        await shot(b, f'<html><body style="margin:0;width:180px;height:180px">{strip_dims(app).replace("<svg", "<svg width=\"180\" height=\"180\"", 1)}</body></html>', 180, 180, "apple-touch-icon-180x180.png")
        await shot(b, box(read("kazi-health-stacked-light.svg"), 512, "#ffffff", 40), 512, 512, "logo-kazi-health-512x512.png")
        await shot(b, maskable(app), 512, 512, "icon-maskable-512x512.png")
        await shot(b, SOCIAL(1584, 396, 640), 1584, 396, "social-linkedin-banner-1584x396.png")
        await shot(b, SOCIAL(1500, 500, 640), 1500, 500, "social-x-header-1500x500.png")
        await shot(b, box(read("kazi-health-mark-light.svg"), 400, "#ffffff", 70), 400, 400, "social-profile-400x400.png")
        for fn, svg in export_illustrations():
            await shot(b, '<html><body style="margin:0;background:#E3F4F1">' + svg + "</body></html>", 960, 720, fn.replace(".svg", ".png"))
        await b.close()

asyncio.run(main())
