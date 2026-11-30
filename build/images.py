"""Original vector illustrations for Kazi Health.

Flat style, built on the logo geometry. Inline versions use CSS classes so they follow the Night and Day themes;
`standalone()` returns a self-contained SVG with fixed colours for designers (Figma import) and social cards.
No stock photography is used: every picture is original artwork, so there is no licence to track.
"""

_n = [0]


def uid(p="c"):
    _n[0] += 1
    return f"{p}{_n[0]}"


SKIN = ["#F2C9A5", "#D9A066", "#A8703F", "#7A4B2A"]
HAIR = ["#2B2B33", "#5A3825", "#1F1A17", "#8A5A2B"]


def plus(cx, cy, s, cls):
    a = s / 3
    r = a * 0.28
    return (f'<rect class="{cls}" x="{cx - s / 2:.1f}" y="{cy - a / 2:.1f}" width="{s:.1f}" height="{a:.1f}" rx="{r:.1f}"/>'
            f'<rect class="{cls}" x="{cx - a / 2:.1f}" y="{cy - s / 2:.1f}" width="{a:.1f}" height="{s:.1f}" rx="{r:.1f}"/>')


def avatar(cx, cy, r, i, shirt="i-t"):
    sk, hr = SKIN[i % 4], HAIR[(i * 3 + 1) % 4]
    hr_r = r * 0.34
    hy = cy - r * 0.12
    sw = r * 0.78
    st = cy + r * 0.32
    return (f'<path class="{shirt}" d="M{cx - sw:.1f} {cy + r:.1f}C{cx - sw:.1f} {st + r * .1:.1f} {cx - sw * .5:.1f} {st:.1f} {cx:.1f} {st:.1f}'
            f'C{cx + sw * .5:.1f} {st:.1f} {cx + sw:.1f} {st + r * .1:.1f} {cx + sw:.1f} {cy + r:.1f}Z"/>'
            f'<circle cx="{cx:.1f}" cy="{hy:.1f}" r="{hr_r:.1f}" fill="{sk}"/>'
            f'<path d="M{cx - hr_r:.1f} {hy:.1f}A{hr_r:.1f} {hr_r:.1f} 0 0 1 {cx + hr_r:.1f} {hy:.1f}Q{cx:.1f} {hy - hr_r * .55:.1f} {cx - hr_r:.1f} {hy:.1f}Z" fill="{hr}"/>')


def round_avatar(cx, cy, R, i, shirt="i-t"):
    c = uid("av")
    return (f'<clipPath id="{c}"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath><circle class="i-tint" cx="{cx}" cy="{cy}" r="{R}"/>'
            f'<g clip-path="url(#{c})">{avatar(cx, cy + R * .12, R * .95, i, shirt)}</g>')


def remote_team():
    p = ['<rect class="i-bg" width="480" height="360"/>']
    pos = [(50, 50), (250, 50), (50, 190), (250, 190)]
    shirts = ["i-t", "i-g", "i-dev", "i-t"]
    for i, (x, y) in enumerate(pos):
        p.append(f'<rect class="i-srf i-line" x="{x}" y="{y}" width="180" height="120" rx="16"/>')
        p.append(f'<rect class="i-tint" x="{x + 8}" y="{y + 8}" width="164" height="104" rx="11"/>')
        p.append(round_avatar(x + 90, y + 56, 40, i, shirts[i]))
        p.append(f'<rect class="i-mut" opacity=".35" x="{x + 16}" y="{y + 96}" width="52" height="9" rx="4.5"/>')
        p.append(f'<circle class="i-g" cx="{x + 160}" cy="{y + 22}" r="4"/>' if i != 2 else f'<circle class="i-mut" opacity=".5" cx="{x + 160}" cy="{y + 22}" r="4"/>')
    p.append('<rect class="i-st" x="50" y="50" width="180" height="120" rx="16"/>')
    p.append('<rect class="i-t" x="205" y="167" width="70" height="26" rx="13"/><text class="i-wt" x="240" y="185" font-size="13" text-anchor="middle">UTC</text>')
    p.append('<circle class="i-g" cx="428" cy="304" r="26"/>' + plus(428, 304, 22, "i-wh"))
    return "".join(p)


def devices():
    p = ['<rect class="i-bg" width="480" height="360"/>']
    p.append('<rect class="i-dev" x="70" y="50" width="160" height="260" rx="28"/>')
    p.append('<rect class="i-scr" x="80" y="64" width="140" height="232" rx="20"/>')
    p.append('<circle class="i-tint" cx="102" cy="90" r="14"/>' + plus(102, 90, 14, "i-t"))
    p.append('<rect class="i-mut" opacity=".55" x="124" y="82" width="62" height="6" rx="3"/><rect class="i-mut" opacity=".35" x="124" y="94" width="40" height="5" rx="2.5"/>')
    p.append('<rect class="i-tint" x="92" y="124" width="96" height="32" rx="12"/><rect class="i-mut" opacity=".5" x="102" y="135" width="64" height="5" rx="2.5"/><rect class="i-mut" opacity=".35" x="102" y="145" width="42" height="5" rx="2.5"/>')
    p.append('<rect class="i-t" x="118" y="168" width="90" height="30" rx="12"/><rect class="i-wh" opacity=".85" x="128" y="178" width="60" height="5" rx="2.5"/><rect class="i-wh" opacity=".6" x="128" y="188" width="36" height="5" rx="2.5"/>')
    p.append('<rect class="i-tint" x="92" y="210" width="74" height="30" rx="12"/><rect class="i-mut" opacity=".5" x="102" y="221" width="46" height="5" rx="2.5"/>')
    p.append('<rect class="i-g" x="136" y="252" width="72" height="26" rx="12"/><rect class="i-wh" opacity=".85" x="146" y="262" width="44" height="5" rx="2.5"/>')
    p.append('<rect class="i-dev" x="300" y="100" width="112" height="210" rx="22"/>')
    p.append('<rect class="i-scr" x="313" y="114" width="86" height="66" rx="7"/>')
    p.append('<text class="i-wt" x="324" y="134" font-size="11">SMS</text><rect class="i-t" x="324" y="142" width="62" height="5" rx="2.5"/><rect class="i-g" x="324" y="154" width="44" height="5" rx="2.5"/><rect class="i-kp" opacity=".6" x="324" y="166" width="54" height="5" rx="2.5"/>')
    for r in range(4):
        for c in range(3):
            p.append(f'<circle class="i-kp" opacity=".55" cx="{331 + c * 26}" cy="{205 + r * 25}" r="8"/>')
    p.append('<path class="i-ln" stroke-dasharray="3 7" d="M232 182H298"/>')
    p.append('<circle class="i-srf i-line" cx="265" cy="182" r="21"/>' + plus(265, 182, 18, "i-t"))
    return "".join(p)


def finder():
    p = ['<rect class="i-bg" width="480" height="360"/>']
    p.append('<rect class="i-srf i-line" x="60" y="55" width="360" height="250" rx="22"/>')
    p.append('<rect class="i-tint" x="84" y="77" width="312" height="34" rx="17"/><circle class="i-ln" cx="106" cy="94" r="7"/><path class="i-ln" d="M111 99l7 7"/><rect class="i-mut" opacity=".4" x="128" y="91" width="90" height="6" rx="3"/>')
    for i, (n, cls) in enumerate([("112", "i-t"), ("911", "i-g"), ("999", "i-t")]):
        y = 124 + i * 46
        p.append(f'<rect class="i-tint" x="84" y="{y}" width="312" height="38" rx="12"/>')
        p.append(f'<circle class="{cls}" cx="108" cy="{y + 19}" r="14"/><text class="i-wt" x="108" y="{y + 23.5}" font-size="11" text-anchor="middle">{n}</text>')
        p.append(f'<rect class="i-mut" opacity=".5" x="132" y="{y + 11}" width="{110 - i * 14}" height="6" rx="3"/><rect class="i-mut" opacity=".3" x="132" y="{y + 22}" width="{70 + i * 8}" height="5" rx="2.5"/>')
        p.append(f'<circle class="i-t" cx="368" cy="{y + 19}" r="14"/><path class="i-wl" d="M363 {y + 13}l7 6-7 6"/>')
    p.append('<rect class="i-mut" opacity=".3" x="84" y="270" width="150" height="6" rx="3"/>')
    p.append('<path class="i-g" d="M396 268c-14 0-24 10-24 23 0 15 18 27 24 36 6-9 24-21 24-36 0-13-10-23-24-23z"/><circle class="i-wh" cx="396" cy="291" r="8"/>')
    return "".join(p)


def icon_person():
    return '<circle class="i-t" cx="16" cy="11" r="5.5"/><path class="i-t" d="M5 28c0-6.5 5-10 11-10s11 3.5 11 10z"/>'


def icon_clinician():
    return '<circle class="i-ln" cx="16" cy="16" r="13.5"/>' + plus(16, 16, 15, "i-t")


def icon_org():
    w = "".join(f'<rect class="i-wh" x="{x}" y="{y}" width="4" height="4" rx=".8"/>' for x in (11, 17) for y in (10, 16))
    return '<rect class="i-t" x="6" y="4" width="20" height="24" rx="2.5"/>' + w + '<rect class="i-wh" x="14" y="22" width="4" height="6"/>'


ILL = {"remote": (remote_team, "Four people on a video call across time zones, with a UTC badge",
                  "Quatre personnes en visioconférence à travers plusieurs fuseaux horaires, avec un badge UTC"),
       "devices": (devices, "A smartphone chat linked to a basic phone receiving an SMS, joined by a plus sign",
                   "Une conversation sur smartphone reliée à un téléphone basique qui reçoit un SMS, jointes par un signe plus"),
       "finder": (finder, "A search card listing emergency numbers such as 112, 911 and 999, with a location pin",
                  "Une carte de recherche listant des numéros d’urgence comme 112, 911 et 999, avec un repère de localisation")}
ICONS = {"person": icon_person, "clinician": icon_clinician, "org": icon_org}


def inline(name, lang="en", cover=False, decorative=False):
    fn, en, fr = ILL[name]
    vb = "0 45 480 270" if cover else "0 0 480 360"
    attrs = 'aria-hidden="true"' if decorative else f'role="img" aria-label="{(en if lang == "en" else fr)}"'
    return f'<svg class="il" viewBox="{vb}" preserveAspectRatio="xMidYMid slice" {attrs}>{fn()}</svg>'


def icon(name):
    return f'<svg viewBox="0 0 32 32" aria-hidden="true">{ICONS[name]()}</svg>'


STANDALONE_CSS = (
    ".i-bg{fill:#E3F4F1}.i-srf{fill:#fff}.i-tint{fill:#CDEBE6}.i-t{fill:#0993A5}.i-g{fill:#7DB92F}.i-dev{fill:#1B2F3F}.i-scr{fill:#fff}"
    ".i-mut{fill:#3F5957}.i-kp{fill:#C5D3DC}.i-wh{fill:#fff}.i-wt{font-family:Poppins,Arial,sans-serif;font-weight:700;fill:#fff}"
    ".i-line{stroke:#648580;stroke-width:1.5}.i-st{stroke:#0993A5;stroke-width:3;fill:none}"
    ".i-ln{stroke:#648580;stroke-width:2;fill:none;stroke-linecap:round}.i-wl{stroke:#fff;stroke-width:2.5;fill:none;stroke-linecap:round;stroke-linejoin:round}")


def standalone(name, title):
    fn = ILL[name][0]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 360" width="960" height="720" role="img" aria-labelledby="t">'
            f'<title id="t">{title}</title><style>{STANDALONE_CSS}</style>{fn()}</svg>\n')
