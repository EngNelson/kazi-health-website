"""Original vector illustrations for the Kazi Health site.

All art is drawn from the brand shapes (plus and K) and simple geometry. People are shown as abstract
figures so no skin tone, age, dress or place is implied. Colours come from CSS variables, so the art
follows the Night and Day themes. No text is baked into any image (guide section 6).
"""
import math

def _svg(vb, body, label, cls="illus"):
    w, h = vb
    role = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return f'<svg class="{cls}" viewBox="0 0 {w} {h}" {role} focusable="false">{body}</svg>'


def person(cx, cy, r, c1="i-s1", c2="i-s5"):
    return (f'<circle cx="{cx}" cy="{cy - r * .55:.1f}" r="{r * .38:.1f}" class="{c1}"/>'
            f'<path d="M{cx - r * .8:.1f} {cy + r * .85:.1f}a{r * .8:.1f} {r * .62:.1f} 0 0 1 {r * 1.6:.1f} 0z" class="{c1}"/>')


def plus(cx, cy, s, cls="i-s1"):
    a = s / 3
    return (f'<path d="M{cx - a / 2:.1f} {cy - s / 2:.1f}h{a:.1f}v{a:.1f}h{a:.1f}v{a:.1f}h{-a:.1f}v{a:.1f}h{-a:.1f}v{-a:.1f}'
            f'h{-a:.1f}v{-a:.1f}h{a:.1f}z" class="{cls}" transform="translate({-a / 2:.1f} 0)"/>')


def connect(label=""):
    b = '<rect width="640" height="400" rx="26" class="i-bg"/>'
    b += '<circle cx="320" cy="200" r="150" class="i-l5" stroke-width="2" stroke-dasharray="3 9"/>'
    for x, y in ((130, 110), (510, 110), (320, 330)):
        b += f'<line x1="320" y1="200" x2="{x}" y2="{y}" class="i-l1" stroke-width="3" stroke-linecap="round"/>'
    b += '<circle cx="320" cy="200" r="58" class="i-s4"/>' + plus(320, 200, 54, "i-s1")
    b += '<circle cx="130" cy="110" r="52" class="i-s4"/>' + person(130, 110, 40, "i-s1")
    b += '<circle cx="510" cy="110" r="52" class="i-s4"/>' + person(510, 110, 40, "i-s2") + plus(540, 78, 20, "i-s3")
    b += '<circle cx="320" cy="330" r="52" class="i-s4"/>'
    b += '<rect x="294" y="306" width="52" height="48" rx="4" class="i-s3"/>'
    for i in range(3):
        for j in range(3):
            b += f'<rect x="{301 + i * 15}" y="{313 + j * 14}" width="8" height="8" rx="1.5" class="i-s4"/>'
    return _svg((640, 400), b, label)


def phones(label=""):
    b = '<rect width="640" height="400" rx="26" class="i-bg"/>'
    # basic phone
    b += '<rect x="110" y="70" width="150" height="260" rx="26" class="i-s3"/><rect x="128" y="92" width="114" height="70" rx="8" class="i-s4"/>'
    b += '<rect x="144" y="108" width="82" height="12" rx="6" class="i-s1"/><rect x="144" y="132" width="52" height="10" rx="5" class="i-s5"/>'
    for r in range(4):
        for c in range(3):
            b += f'<circle cx="{145 + c * 40}" cy="{196 + r * 31}" r="10" class="i-s5"/>'
    # smartphone
    b += '<rect x="390" y="50" width="150" height="300" rx="32" class="i-s3"/><rect x="402" y="70" width="126" height="260" rx="22" class="i-s4"/>'
    b += '<rect x="418" y="92" width="94" height="14" rx="7" class="i-s1"/><rect x="418" y="118" width="62" height="10" rx="5" class="i-s5"/>'
    b += '<rect x="418" y="146" width="94" height="54" rx="12" class="i-s5"/>' + plus(465, 173, 30, "i-s1")
    b += '<rect x="418" y="214" width="94" height="40" rx="12" class="i-s5"/><rect x="418" y="268" width="94" height="40" rx="20" class="i-s2"/>'
    # signal arcs between them
    for i, rr in enumerate((24, 44, 64)):
        b += f'<path d="M{320 - rr * .7:.1f} {200 + rr * .7:.1f}A{rr} {rr} 0 0 1 {320 + rr * .7:.1f} {200 + rr * .7:.1f}" class="i-l2" stroke-width="5" stroke-linecap="round" transform="translate(0 -40)"/>'
    b += '<circle cx="320" cy="190" r="7" class="i-s2"/>'
    return _svg((640, 400), b, label)


def remote(label="", vb=(640, 400)):
    w, h = vb
    cx, cy = w / 2, h / 2
    R = min(w, h) * .36
    b = f'<rect width="{w}" height="{h}" rx="26" class="i-bg"/>'
    b += f'<circle cx="{cx}" cy="{cy}" r="{R}" class="i-l5" stroke-width="2"/>'
    b += f'<circle cx="{cx}" cy="{cy}" r="{R * .62}" class="i-l5" stroke-width="2" stroke-dasharray="2 8"/>'
    for i in range(24):
        a = i / 24 * 2 * math.pi - math.pi / 2
        x1, y1 = cx + math.cos(a) * (R - 8), cy + math.sin(a) * (R - 8)
        x2, y2 = cx + math.cos(a) * (R + 8 if i % 6 == 0 else R), cy + math.sin(a) * (R + 8 if i % 6 == 0 else R)
        b += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="i-l5" stroke-width="{3 if i % 6 == 0 else 2}" stroke-linecap="round"/>'
    cls = ["i-s1", "i-s2", "i-s3", "i-s1", "i-s2", "i-s3", "i-s1", "i-s2"]
    for i in range(8):
        a = i / 8 * 2 * math.pi - math.pi / 2 + .26
        x, y = cx + math.cos(a) * R, cy + math.sin(a) * R
        b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{R * .13:.1f}" class="i-s4"/>' + person(round(x, 1), round(y, 1), R * .1, cls[i])
        b += f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{cx:.1f}" y2="{cy:.1f}" class="i-l5" stroke-width="1.5" opacity=".55"/>'
    b += f'<circle cx="{cx}" cy="{cy}" r="{R * .3:.1f}" class="i-s4"/>' + plus(cx, cy, R * .34, "i-s1")
    b += f'<circle cx="{cx - R - 38}" cy="{cy - R * .55}" r="16" class="i-moon"/><circle cx="{cx - R - 31}" cy="{cy - R * .55 - 4}" r="14" class="i-bg"/>'
    b += f'<circle cx="{cx + R + 38}" cy="{cy - R * .55}" r="13" class="i-moon"/>'
    return _svg(vb, b, label)


def shield(label="", vb=(640, 400)):
    w, h = vb
    cx, cy = w / 2, h / 2
    s = h * .0035
    b = f'<rect width="{w}" height="{h}" rx="26" class="i-bg"/>'
    for i, rr in enumerate((190, 150, 112)):
        b += f'<circle cx="{cx}" cy="{cy}" r="{rr * h / 400:.1f}" class="i-l5" stroke-width="2" stroke-dasharray="{2 + i} {8 + i * 3}"/>'
    p = f'M{cx} {cy - 130 * h / 400:.1f}L{cx + 96 * h / 400:.1f} {cy - 96 * h / 400:.1f}V{cy + 10 * h / 400:.1f}C{cx + 96 * h / 400:.1f} {cy + 78 * h / 400:.1f} {cx + 44 * h / 400:.1f} {cy + 118 * h / 400:.1f} {cx} {cy + 136 * h / 400:.1f}C{cx - 44 * h / 400:.1f} {cy + 118 * h / 400:.1f} {cx - 96 * h / 400:.1f} {cy + 78 * h / 400:.1f} {cx - 96 * h / 400:.1f} {cy + 10 * h / 400:.1f}V{cy - 96 * h / 400:.1f}Z'
    b += f'<path d="{p}" class="i-s4"/><path d="{p}" class="i-l1" stroke-width="4" stroke-linejoin="round"/>'
    k = h / 400
    b += f'<rect x="{cx - 34 * k:.1f}" y="{cy - 6 * k:.1f}" width="{68 * k:.1f}" height="{54 * k:.1f}" rx="{9 * k:.1f}" class="i-s1"/>'
    b += f'<path d="M{cx - 20 * k:.1f} {cy - 6 * k:.1f}v{-18 * k:.1f}a{20 * k:.1f} {20 * k:.1f} 0 0 1 {40 * k:.1f} 0v{18 * k:.1f}" class="i-l2" stroke-width="{7 * k:.1f}" stroke-linecap="round"/>'
    b += f'<circle cx="{cx}" cy="{cy + 20 * k:.1f}" r="{7 * k:.1f}" class="i-s4"/>'
    return _svg(vb, b, label)


def finder(label="", vb=(640, 400)):
    w, h = vb
    b = f'<rect width="{w}" height="{h}" rx="26" class="i-bg"/>'
    b += '<rect x="60" y="48" width="520" height="56" rx="28" class="i-s4"/><circle cx="96" cy="76" r="12" class="i-l1" stroke-width="4"/><line x1="105" y1="85" x2="116" y2="96" class="i-l1" stroke-width="4" stroke-linecap="round"/>'
    b += '<rect x="136" y="68" width="150" height="16" rx="8" class="i-s5"/>'
    for i in range(4):
        y = 128 + i * 58
        cur = i == 1
        b += f'<rect x="60" y="{y}" width="520" height="46" rx="14" class="{"i-s4" if not cur else "i-s5"}"/>'
        b += f'<circle cx="92" cy="{y + 23}" r="9" class="{["i-s1", "i-s2", "i-s1", "i-s3"][i]}"/>'
        b += f'<rect x="116" y="{y + 15}" width="{[150, 190, 120, 160][i]}" height="14" rx="7" class="i-s3" opacity=".75"/>'
        b += f'<rect x="{500 if not cur else 470}" y="{y + 9}" width="{60 if not cur else 90}" height="28" rx="14" class="{"i-s5" if not cur else "i-s2"}"/>'
    return _svg(vb, b, label)


def mark(label="", vb=(640, 360)):
    w, h = vb
    b = f'<rect width="{w}" height="{h}" rx="26" class="i-bg"/>'
    b += f'<circle cx="{w * .82}" cy="{h * .2}" r="{h * .5}" class="i-s4"/><circle cx="{w * .12}" cy="{h * .95}" r="{h * .42}" class="i-s4"/>'
    s = h / 360
    b += plus(w / 2 - 38 * s, h / 2, 150 * s, "i-s1")
    b += f'<path d="M{w / 2 + 30 * s:.1f} {h / 2 - 72 * s:.1f}h{54 * s:.1f}l{-34 * s:.1f} {72 * s:.1f}l{34 * s:.1f} {72 * s:.1f}h{-54 * s:.1f}l{-22 * s:.1f} {-36 * s:.1f}h{36 * s:.1f}v{-72 * s:.1f}h{-36 * s:.1f}z" class="i-s2"/>'
    return _svg(vb, b, label)


COVERS = {"remote": remote, "product": connect, "safety": shield, "finder": finder}


def cover(kind, label=""):
    fn = COVERS[kind]
    if kind in ("remote", "safety", "finder"):
        svg = fn(label, (640, 360))
    else:
        svg = fn(label).replace('viewBox="0 0 640 400"', 'viewBox="0 20 640 360" preserveAspectRatio="xMidYMid slice"')
    return f'<div class="cover">{svg}</div>'
