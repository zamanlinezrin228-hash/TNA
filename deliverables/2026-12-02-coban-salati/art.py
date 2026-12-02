"""Flat 2D illustrations for the Çoban salatı deck, as inline SVG strings.

Every function returns a complete <svg> whose width/height equal its viewBox
(a rule of the Slides format). No <text>, no URLs, no scripts.
"""
import math
import random

# ---- palette -------------------------------------------------------------
INK = '#4A3428'      # outline, warm dark brown
TEXT = '#3B2A20'
CREAM = '#FBF3E4'
PAPER = '#FFFCF5'
RED = '#E2412F'      # tomato
RED_D = '#B93222'
RED_L = '#F3866F'
GREEN = '#4E9A3A'    # cucumber
GREEN_D = '#357A2A'
GREEN_L = '#9ACD6E'
FLESH = '#D3EBA6'
LIME = '#7DBB3C'     # long green pepper
LIME_L = '#B7DE77'
OLIVE = '#7D7A2E'
OLIVE_L = '#A9A64B'
OLIVE_D = '#5E5A1E'
PURPLE = '#93386A'   # red onion
PURPLE_L = '#C774A0'
WOOD = '#C98A4B'
WOOD_D = '#A86A33'
WOOD_L = '#E3B27A'
SKIN = '#F3C39E'
SKIN_D = '#E0A27C'
HAIR = '#5A3523'
GOLD = '#F2B33D'
OIL = '#C9B13D'
LEMON = '#F4D24E'
OK_GREEN = '#2F8A43'

ST = f'stroke="{INK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"'
ST3 = f'stroke="{INK}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"'


def f(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.')


def svg(w, h, body, label, scale=1.0):
    W, H = round(w * scale), round(h * scale)
    inner = body if scale == 1 else f'<g transform="scale({scale})">{body}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}" aria-label="{label}">{inner}</svg>')


def limb(pts, color, width):
    d = 'M' + ' L'.join(f'{f(x)} {f(y)}' for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{width + 8}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


# ---- vegetables ------------------------------------------------------------
def calyx(cx, cy, s):
    out = ''
    for ang in (160, 205, 335, 20, 250, 290):
        a = math.radians(ang)
        lx, ly = cx + s * 0.55 * math.cos(a), cy + s * 0.32 * math.sin(a)
        out += (f'<ellipse cx="{f(lx)}" cy="{f(ly)}" rx="{f(s * 0.55)}" ry="{f(s * 0.17)}" '
                f'fill="{GREEN}" {ST3} transform="rotate({ang} {f(lx)} {f(ly)})"/>')
    out += (f'<path d="M{f(cx)} {f(cy)} Q{f(cx + 2)} {f(cy - s * 0.6)} {f(cx + s * 0.25)} {f(cy - s * 0.75)}" '
            f'fill="none" stroke="{INK}" stroke-width="{f(s * 0.22 + 6)}" stroke-linecap="round"/>'
            f'<path d="M{f(cx)} {f(cy)} Q{f(cx + 2)} {f(cy - s * 0.6)} {f(cx + s * 0.25)} {f(cy - s * 0.75)}" '
            f'fill="none" stroke="{GREEN_D}" stroke-width="{f(s * 0.22)}" stroke-linecap="round"/>')
    return out


def tomato_g(cx, cy, r):
    hx, hy = cx - r * 0.42, cy - r * 0.28
    return (f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(r)}" ry="{f(r * 0.88)}" fill="{RED}" {ST}/>'
            f'<path d="M{f(cx - r * 0.35)} {f(cy - r * 0.8)} Q{f(cx - r * 0.2)} {f(cy)} {f(cx - r * 0.3)} {f(cy + r * 0.78)}" '
            f'fill="none" stroke="{RED_D}" stroke-width="3" opacity=".45"/>'
            f'<path d="M{f(cx + r * 0.35)} {f(cy - r * 0.8)} Q{f(cx + r * 0.2)} {f(cy)} {f(cx + r * 0.3)} {f(cy + r * 0.78)}" '
            f'fill="none" stroke="{RED_D}" stroke-width="3" opacity=".45"/>'
            f'<ellipse cx="{f(hx)}" cy="{f(hy)}" rx="{f(r * 0.22)}" ry="{f(r * 0.12)}" fill="{RED_L}" '
            f'transform="rotate(-35 {f(hx)} {f(hy)})"/>'
            + calyx(cx, cy - r * 0.8, r * 0.55))


def tomato(w=150, h=140):
    r = min(w, h * 1.1) * 0.43
    return svg(w, h, tomato_g(w / 2, h - r * 0.88 - 4, r), 'Pomidor')


def tomatoes(scale=1.0):
    body = tomato_g(62, 108, 52) + tomato_g(150, 108, 52) + tomato_g(106, 62, 46)
    return svg(212, 160, body, 'Üç pomidor', scale)


def cucumber_g(x, y, length, thick, rot):
    r = thick / 2
    body = (f'<rect x="{f(x)}" y="{f(y)}" width="{f(length)}" height="{f(thick)}" rx="{f(r)}" fill="{GREEN}" {ST}/>'
            f'<rect x="{f(x + r * 0.6)}" y="{f(y + thick * 0.2)}" width="{f(length - r * 1.2)}" height="{f(thick * 0.18)}" '
            f'rx="{f(thick * 0.09)}" fill="{GREEN_L}" opacity=".8"/>')
    rnd = random.Random(int(x * 7 + length))
    for i in range(int(length / 26)):
        dx = x + r + i * 26 + rnd.uniform(-4, 4)
        dy = y + thick * rnd.uniform(0.45, 0.8)
        body += f'<circle cx="{f(dx)}" cy="{f(dy)}" r="2.6" fill="{GREEN_D}"/>'
    body += (f'<ellipse cx="{f(x + 7)}" cy="{f(y + r)}" rx="5" ry="{f(r * 0.45)}" fill="{GREEN_D}"/>'
             f'<path d="M{f(x + length - 2)} {f(y + r)} l10 -4" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>')
    cx, cy = x + length / 2, y + r
    return f'<g transform="rotate({rot} {f(cx)} {f(cy)})">{body}</g>'


def cucumber(w=290, h=100, label='Xiyar'):
    return svg(w, h, cucumber_g(14, h / 2 - 26, w - 30, 52, -6), label)


def cucumbers(scale=1.0):
    body = cucumber_g(14, 30, 200, 48, -10) + cucumber_g(26, 52, 200, 48, 4)
    return svg(244, 120, body, 'İki xiyar', scale)


def pepper_g():
    body = (f'<path d="M40 52 Q 70 22 150 26 Q 232 30 276 74 Q 262 70 236 66 Q 160 66 84 70 Q 50 70 40 52 Z" '
            f'fill="{LIME}" {ST}/>'
            f'<path d="M70 44 Q 140 34 220 46" fill="none" stroke="{LIME_L}" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M42 50 Q 22 44 20 28 Q 18 14 30 10" fill="none" stroke="{INK}" stroke-width="13" stroke-linecap="round"/>'
            f'<path d="M42 50 Q 22 44 20 28 Q 18 14 30 10" fill="none" stroke="{GREEN_D}" stroke-width="7" stroke-linecap="round"/>'
            f'<ellipse cx="46" cy="52" rx="9" ry="14" fill="{GREEN_D}" {ST3}/>')
    return body


def pepper(w=290, h=100, label='Yaşıl bibər'):
    s = min(w / 290, h / 100)
    return svg(290, 100, pepper_g(), label, s)


def onion_g(cx, cy, s):
    """Red onion centred at (cx, cy), s = half width."""
    p = lambda x, y: f'{f(cx + x * s)} {f(cy + y * s)}'
    body = (f'<path d="M{p(0, -1.05)} C{p(0.75, -0.75)} {p(1.05, 0.05)} {p(0.82, 0.55)} '
            f'C{p(0.6, 0.95)} {p(-0.6, 0.95)} {p(-0.82, 0.55)} C{p(-1.05, 0.05)} {p(-0.75, -0.75)} {p(0, -1.05)} Z" '
            f'fill="{PURPLE}" {ST}/>'
            f'<path d="M{p(-0.05, -0.95)} C{p(-0.55, -0.5)} {p(-0.62, 0.35)} {p(-0.35, 0.82)}" fill="none" '
            f'stroke="{PURPLE_L}" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M{p(0.08, -0.95)} C{p(0.45, -0.5)} {p(0.55, 0.35)} {p(0.32, 0.82)}" fill="none" '
            f'stroke="{PURPLE_L}" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M{p(0, -1.05)} L{p(0.05, -1.4)}" stroke="{INK}" stroke-width="{f(s * 0.16 + 6)}" stroke-linecap="round"/>'
            f'<path d="M{p(0, -1.05)} L{p(0.05, -1.4)}" stroke="{PURPLE_L}" stroke-width="{f(s * 0.16)}" stroke-linecap="round"/>'
            f'<path d="M{p(-0.12, 0.88)} l-4 10 M{p(0, 0.9)} l0 12 M{p(0.12, 0.88)} l4 10" stroke="{INK}" '
            f'stroke-width="3" stroke-linecap="round"/>')
    return body


def onion(w=140, h=150, label='Qırmızı soğan'):
    s = min(w, h) * 0.42
    return svg(w, h, onion_g(w / 2, h * 0.56, s), label)


def herbs_g(ox=0, oy=0, k=1.0):
    def P(x, y):
        return f'{f(ox + x * k)} {f(oy + y * k)}'
    out = ''
    # stems
    for x2, y2 in ((40, 30), (70, 18), (100, 14), (130, 22), (156, 38)):
        out += f'<path d="M{P(96, 128)} Q{P((96 + x2) / 2, 80)} {P(x2, y2)}" fill="none" stroke="{GREEN_D}" stroke-width="{f(4 * k)}"/>'
    # dill (feathery)
    for x0, y0 in ((40, 30), (30, 52), (52, 44)):
        for a in range(0, 360, 40):
            r = math.radians(a)
            out += (f'<path d="M{P(x0, y0)} L{P(x0 + 16 * math.cos(r), y0 + 16 * math.sin(r))}" '
                    f'stroke="#6DAF3F" stroke-width="{f(3 * k)}" stroke-linecap="round"/>')
    # parsley clusters
    for x0, y0 in ((76, 22), (100, 30), (64, 48), (90, 56)):
        for dx, dy in ((-10, -4), (9, -7), (0, 9), (12, 7), (-11, 9)):
            out += f'<circle cx="{f(ox + (x0 + dx) * k)}" cy="{f(oy + (y0 + dy) * k)}" r="{f(11 * k)}" fill="#3E9440" {ST3}/>'
    # basil (purple reyhan + green)
    for x0, y0, rot, col in ((128, 22, -20, '#7A3B78'), (152, 42, 25, '#7A3B78'), (134, 62, -10, '#7A3B78'),
                             (120, 46, -50, '#5DA543'), (146, 14, 10, '#5DA543'), (160, 26, 40, '#5DA543')):
        out += (f'<ellipse cx="{f(ox + x0 * k)}" cy="{f(oy + y0 * k)}" rx="{f(18 * k)}" ry="{f(11 * k)}" fill="{col}" {ST3} '
                f'transform="rotate({rot} {f(ox + x0 * k)} {f(oy + y0 * k)})"/>')
    # tie
    out += (f'<rect x="{f(ox + 84 * k)}" y="{f(oy + 96 * k)}" width="{f(24 * k)}" height="{f(14 * k)}" rx="{f(5 * k)}" '
            f'fill="{CREAM}" {ST3}/>'
            f'<path d="M{P(90, 128)} L{P(102, 128)}" stroke="{GREEN_D}" stroke-width="{f(10 * k)}" stroke-linecap="round"/>')
    return out


def herbs(w=180, h=135, label='Göyərti'):
    k = min(w / 180, h / 135)
    return svg(180 * k, 135 * k, herbs_g(0, 0, k), label)


def potato(w=150, h=120):
    body = (f'<path d="M20 64 C18 30 60 16 92 22 C128 28 138 52 132 76 C126 102 86 108 56 102 C30 98 22 86 20 64 Z" '
            f'fill="#C9965A" {ST}/>'
            f'<path d="M40 44 Q70 30 102 36" fill="none" stroke="#DDB27A" stroke-width="7" stroke-linecap="round"/>')
    for x, y in ((48, 70), (78, 58), (104, 80), (72, 88), (116, 56)):
        body += f'<ellipse cx="{x}" cy="{y}" rx="5" ry="3.5" fill="#9A6A38"/>'
    return svg(w, h, body, 'Kartof', min(w / 150, h / 120))


def onion_rings_icon(w=150, h=120):
    body = ''
    for i, r in enumerate((52, 40, 28)):
        body += (f'<path d="M{75 - r} 92 A{r} {r} 0 0 1 {75 + r} 92" fill="none" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>'
                 f'<path d="M{75 - r} 92 A{r} {r} 0 0 1 {75 + r} 92" fill="none" stroke="{PURPLE_L if i % 2 == 0 else "#F3E1EC"}" '
                 f'stroke-width="7" stroke-linecap="round"/>')
    return svg(150, 120, body, 'Yarım halqa soğan', min(w / 150, h / 120))


def puree_icon(w=150, h=120):
    body = (f'<path d="M30 70 Q40 34 75 36 Q112 34 120 70 Z" fill="#D9A9C4" {ST}/>'
            f'<path d="M56 56 Q75 44 92 56 Q78 62 70 54" fill="none" stroke="#B9789E" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M14 68 L136 68 Q130 110 75 110 Q20 110 14 68 Z" fill="{PAPER}" {ST}/>'
            f'<path d="M30 84 Q75 96 120 84" fill="none" stroke="{OLIVE_L}" stroke-width="5" stroke-linecap="round"/>')
    return svg(150, 120, body, 'Püre', min(w / 150, h / 120))


# ---- chopped pieces --------------------------------------------------------
def piece(kind, x, y, rot, rnd):
    t = f'transform="rotate({rot} {f(x)} {f(y)})"'
    if kind == 'tomato':
        return (f'<g {t}><rect x="{f(x - 12)}" y="{f(y - 11)}" width="24" height="22" rx="6" fill="{RED}" {ST3}/>'
                f'<rect x="{f(x - 5)}" y="{f(y - 4)}" width="10" height="8" rx="3" fill="{RED_L}"/></g>')
    if kind == 'cucumber':
        return (f'<g {t}><rect x="{f(x - 11)}" y="{f(y - 11)}" width="22" height="22" rx="5" fill="{FLESH}" {ST3}/>'
                f'<path d="M{f(x - 11)} {f(y - 8)} L{f(x - 11)} {f(y + 8)}" stroke="{GREEN}" stroke-width="6"/>'
                f'<circle cx="{f(x + 2)}" cy="{f(y)}" r="2.4" fill="{GREEN_L}"/></g>')
    if kind == 'pepper':
        return (f'<g {t}><path d="M{f(x - 20)} {f(y)} Q{f(x)} {f(y - 10)} {f(x + 20)} {f(y)}" fill="none" stroke="{INK}" '
                f'stroke-width="11" stroke-linecap="round"/>'
                f'<path d="M{f(x - 20)} {f(y)} Q{f(x)} {f(y - 10)} {f(x + 20)} {f(y)}" fill="none" stroke="{LIME}" '
                f'stroke-width="6" stroke-linecap="round"/></g>')
    if kind == 'onion':
        return (f'<g {t}><path d="M{f(x - 15)} {f(y + 4)} A15 15 0 0 1 {f(x + 15)} {f(y + 4)}" fill="none" stroke="{INK}" '
                f'stroke-width="10" stroke-linecap="round"/>'
                f'<path d="M{f(x - 15)} {f(y + 4)} A15 15 0 0 1 {f(x + 15)} {f(y + 4)}" fill="none" stroke="{PURPLE_L}" '
                f'stroke-width="5" stroke-linecap="round"/></g>')
    if kind == 'herb':
        col = rnd.choice(('#3E9440', '#5DA543', '#6DAF3F', '#7A3B78'))
        return (f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="7" ry="4" fill="{col}" stroke="{INK}" stroke-width="2" {t}/>')
    if kind == 'gloss':
        return ''
    raise ValueError(kind)


KINDS = ['tomato', 'cucumber', 'pepper', 'onion', 'herb']


def bowl_layer(i, w=400, h=150):
    """Pieces of vegetable i, laid on a mound that grows with i."""
    rnd = random.Random(100 + i)
    kind = KINDS[i]
    H = 22 + 16 * i
    n = (16, 16, 12, 12, 30)[i]
    out = ''
    for _ in range(n):
        u = rnd.uniform(-0.92, 0.92)
        x = w / 2 + u * 175
        top = 118 - H * (1 - u * u)
        y = rnd.uniform(top, min(top + 26, 126))
        out += piece(kind, x, y, rnd.uniform(-40, 40), rnd)
    return svg(w, h, out, f'Kasada {("pomidor", "xiyar", "bibər", "soğan", "göyərti")[i]}')


def bowl_gloss(w=400, h=150):
    rnd = random.Random(7)
    out = ''
    for x0, y0, x1, y1, x2, y2 in ((110, 96, 170, 56, 230, 74), (190, 52, 240, 40, 300, 86), (140, 110, 200, 88, 280, 104)):
        out += (f'<path d="M{x0} {y0} Q{x1} {y1} {x2} {y2}" fill="none" stroke="{OIL}" stroke-width="7" '
                f'stroke-linecap="round" opacity=".9"/>'
                f'<path d="M{x0} {y0} Q{x1} {y1} {x2} {y2}" fill="none" stroke="#F4E6A0" stroke-width="2.5" '
                f'stroke-linecap="round"/>')
    for _ in range(26):
        u = rnd.uniform(-0.8, 0.8)
        x = w / 2 + u * 170
        y = rnd.uniform(118 - 86 * (1 - u * u), 120)
        col = rnd.choice(('#8B2635', '#8B2635', '#2E211A'))
        out += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rnd.uniform(2.2, 3.4))}" fill="{col}"/>'
    return svg(w, h, out, 'Sous salatın üstündə')


def chopped_pile(i, w=280, h=100):
    rnd = random.Random(300 + i)
    kind = KINDS[i]
    n = (14, 14, 10, 10, 26)[i]
    out = ''
    for _ in range(n):
        u = rnd.uniform(-0.9, 0.9)
        x = w / 2 + u * 120
        top = 82 - 40 * (1 - u * u)
        y = rnd.uniform(top, 84)
        out += piece(kind, x, y, rnd.uniform(-35, 35), rnd)
    return svg(w, h, out, f'Doğranmış {("pomidor", "xiyar", "bibər", "soğan", "göyərti")[i]}')


# ---- bowls -----------------------------------------------------------------
def big_bowl_back(w=400, h=280):
    body = (f'<ellipse cx="200" cy="112" rx="194" ry="36" fill="{WOOD_D}" {ST}/>'
            f'<ellipse cx="200" cy="118" rx="176" ry="26" fill="#8E5628"/>')
    return svg(w, h, body, 'Taxta kasa')


def big_bowl_front(w=400, h=280):
    body = (f'<ellipse cx="200" cy="266" rx="78" ry="11" fill="{WOOD_D}" {ST}/>'
            f'<path d="M6 112 Q 12 258 200 262 Q 388 258 394 112 Q 200 160 6 112 Z" fill="{WOOD}" {ST}/>'
            f'<path d="M10 116 Q 200 162 390 116" fill="none" stroke="{WOOD_L}" stroke-width="9" stroke-linecap="round"/>'
            f'<path d="M40 160 Q 200 200 360 160" fill="none" stroke="{WOOD_D}" stroke-width="4" opacity=".55"/>'
            f'<path d="M70 205 Q 200 236 330 205" fill="none" stroke="{WOOD_D}" stroke-width="4" opacity=".55"/>'
            f'<path d="M48 140 Q 70 200 120 236" fill="none" stroke="{WOOD_L}" stroke-width="8" stroke-linecap="round" opacity=".7"/>')
    return svg(w, h, body, 'Taxta kasanın önü')


def dressing_bowl_back(w=240, h=140):
    body = (f'<ellipse cx="120" cy="28" rx="114" ry="22" fill="{OLIVE_D}" {ST}/>'
            f'<ellipse cx="120" cy="32" rx="100" ry="15" fill="#EFE3C9"/>')
    return svg(w, h, body, 'Kiçik kasa')


def dressing_bowl_front(w=240, h=140):
    body = (f'<ellipse cx="120" cy="128" rx="48" ry="8" fill="{OLIVE_D}" {ST}/>'
            f'<path d="M6 28 Q 10 124 120 126 Q 230 124 234 28 Q 120 60 6 28 Z" fill="{OLIVE}" {ST}/>'
            f'<path d="M10 32 Q 120 62 230 32" fill="none" stroke="{OLIVE_L}" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M34 72 Q 120 96 206 72" fill="none" stroke="{CREAM}" stroke-width="6" stroke-dasharray="2 16" stroke-linecap="round"/>')
    return svg(w, h, body, 'Kiçik kasanın önü')


def dressing_liquid(w=240, h=60):
    rnd = random.Random(11)
    body = (f'<ellipse cx="120" cy="30" rx="108" ry="19" fill="{OIL}" stroke="{INK}" stroke-width="3"/>'
            f'<ellipse cx="96" cy="25" rx="40" ry="6" fill="#E9D77A"/>')
    for _ in range(18):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0, 0.85)
        x, y = 120 + 100 * r * math.cos(a), 30 + 16 * r * math.sin(a)
        body += f'<circle cx="{f(x)}" cy="{f(y)}" r="2.6" fill="{rnd.choice(("#8B2635", "#2E211A"))}"/>'
    return svg(w, h, body, 'Sous')


def swirl(w=150, h=40):
    body = (f'<path d="M75 20 m-50 0 a50 14 0 1 0 100 0 a40 11 0 1 0 -80 0 a28 8 0 1 0 56 0" fill="none" '
            f'stroke="#F4E6A0" stroke-width="4" stroke-linecap="round"/>')
    return svg(w, h, body, 'Qarışdırılan sous')


# ---- dressing items (S4) ---------------------------------------------------
def item_svg(kind, w=140, h=140):
    if kind == 'yag':
        body = (f'<rect x="58" y="6" width="24" height="18" rx="4" fill="#B98A55" {ST3}/>'
                f'<path d="M60 24 L60 40 Q36 52 36 74 L36 124 Q36 134 46 134 L94 134 Q104 134 104 124 L104 74 Q104 52 80 40 L80 24 Z" '
                f'fill="#E6EDD0" {ST}/>'
                f'<path d="M40 70 L100 70 L100 124 Q100 130 94 130 L46 130 Q40 130 40 124 Z" fill="{OIL}"/>'
                f'<rect x="46" y="84" width="48" height="34" rx="8" fill="{PAPER}" {ST3}/>'
                f'<ellipse cx="64" cy="101" rx="8" ry="10" fill="{OLIVE}" {ST3}/>'
                f'<ellipse cx="80" cy="97" rx="9" ry="4" fill="{GREEN}" transform="rotate(-30 80 97)"/>')
        label = 'Zeytun yağı'
    elif kind == 'limon':
        body = (f'<path d="M30 40 L96 40 L92 122 Q92 132 82 132 L44 132 Q34 132 34 122 Z" fill="#EEF2E8" {ST}/>'
                f'<path d="M36 62 L90 62 L88 122 Q88 128 82 128 L44 128 Q38 128 38 122 Z" fill="{LEMON}"/>'
                f'<path d="M96 52 Q116 56 112 78 Q108 96 92 98" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
                f'<path d="M96 52 Q116 56 112 78 Q108 96 92 98" fill="none" stroke="#EEF2E8" stroke-width="4" stroke-linecap="round"/>'
                f'<circle cx="102" cy="112" r="26" fill="{LEMON}" {ST}/>'
                f'<circle cx="102" cy="112" r="18" fill="#FBEA9A"/>')
        for a in range(0, 360, 60):
            r = math.radians(a)
            body += f'<path d="M102 112 L{f(102 + 17 * math.cos(r))} {f(112 + 17 * math.sin(r))}" stroke="{LEMON}" stroke-width="3"/>'
        label = 'Limon suyu'
    elif kind == 'duz':
        body = (f'<path d="M44 36 Q70 26 96 36 L96 44 L44 44 Z" fill="#C3C8CC" {ST}/>'
                f'<path d="M44 44 L96 44 L104 128 Q104 134 96 134 L44 134 Q36 134 36 128 Z" fill="{PAPER}" {ST}/>'
                f'<path d="M48 60 L94 60" stroke="#E4DCCB" stroke-width="5"/>')
        for x in (58, 70, 82):
            body += f'<circle cx="{x}" cy="36" r="2.5" fill="{INK}"/>'
        for x, y in ((40, 18), (60, 12), (84, 16), (100, 22)):
            body += f'<rect x="{x}" y="{y}" width="5" height="5" fill="{PAPER}" stroke="{INK}" stroke-width="1.5"/>'
        label = 'Duz'
    elif kind == 'istiot':
        body = (f'<circle cx="70" cy="22" r="10" fill="#5B3A29" {ST3}/>'
                f'<path d="M48 32 L92 32 L88 60 L52 60 Z" fill="#7A5038" {ST}/>'
                f'<path d="M52 60 L88 60 Q100 96 92 132 L48 132 Q40 96 52 60 Z" fill="#5B3A29" {ST}/>'
                f'<path d="M58 70 Q54 98 58 124" stroke="#8A6248" stroke-width="5" fill="none" stroke-linecap="round"/>')
        for x, y in ((104, 112), (114, 124), (98, 128), (24, 120), (32, 130)):
            body += f'<circle cx="{x}" cy="{y}" r="5" fill="#2E211A"/>'
        label = 'Qara istiot'
    elif kind == 'sumaq':
        body = (f'<rect x="40" y="26" width="60" height="20" rx="6" fill="{OLIVE}" {ST}/>'
                f'<path d="M36 46 L104 46 L104 126 Q104 134 96 134 L44 134 Q36 134 36 126 Z" fill="#F1E9DD" {ST}/>'
                f'<path d="M40 70 Q70 60 100 70 L100 126 Q100 130 96 130 L44 130 Q40 130 40 126 Z" fill="#8B2635"/>'
                f'<rect x="48" y="84" width="44" height="26" rx="6" fill="{PAPER}" {ST3}/>'
                f'<circle cx="62" cy="97" r="5" fill="#8B2635"/><circle cx="78" cy="97" r="5" fill="#8B2635"/>')
        label = 'Sumaq'
    elif kind == 'ketcup':
        body = (f'<path d="M62 6 L78 6 L82 24 L58 24 Z" fill="{PAPER}" {ST3}/>'
                f'<rect x="50" y="22" width="40" height="18" rx="5" fill="{PAPER}" {ST}/>'
                f'<path d="M50 40 L90 40 Q108 52 106 82 L104 124 Q104 134 94 134 L46 134 Q36 134 36 124 L34 82 Q32 52 50 40 Z" '
                f'fill="#D9302A" {ST}/>'
                f'<rect x="44" y="78" width="52" height="30" rx="8" fill="{PAPER}" {ST3}/>'
                f'<circle cx="70" cy="93" r="9" fill="{RED}" {ST3}/>')
        label = 'Ketçup'
    elif kind == 'mayonez':
        body = (f'<rect x="32" y="40" width="76" height="22" rx="7" fill="#EBD27A" {ST}/>'
                f'<path d="M34 62 L106 62 L106 126 Q106 134 98 134 L42 134 Q34 134 34 126 Z" fill="#F6EDCF" {ST}/>'
                f'<rect x="40" y="82" width="60" height="30" rx="8" fill="#EBD27A" {ST3}/>'
                f'<ellipse cx="70" cy="97" rx="14" ry="8" fill="{PAPER}"/>')
        label = 'Mayonez'
    else:
        raise ValueError(kind)
    return svg(140, 140, body, label, w / 140)


# ---- tools ------------------------------------------------------------------
def knife():
    body = (f'<path d="M14 74 Q 56 22 140 18 L258 18 L258 98 L76 98 Q 30 98 14 74 Z" fill="#DCE3E8" {ST}/>'
            f'<path d="M34 86 Q 60 94 100 94 L254 94" fill="none" stroke="#F6F9FB" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M120 34 L240 34" stroke="#C3CCD3" stroke-width="5" stroke-linecap="round"/>'
            f'<rect x="256" y="22" width="16" height="72" rx="5" fill="#B8C1C8" {ST}/>'
            f'<rect x="270" y="30" width="104" height="56" rx="20" fill="#6B3F26" {ST}/>'
            f'<circle cx="298" cy="58" r="6" fill="#E9D8B4"/><circle cx="324" cy="58" r="6" fill="#E9D8B4"/>'
            f'<circle cx="350" cy="58" r="6" fill="#E9D8B4"/>')
    return svg(380, 120, body, 'Bıçaq')


def motion_lines(w=440, h=170):
    body = ''
    for (x0, y0, x1, y1, x2, y2) in ((20, 70, 6, 92, 18, 114), (44, 52, 26, 80, 36, 108),
                                     (420, 70, 434, 92, 422, 114), (396, 52, 414, 80, 404, 108)):
        body += (f'<path d="M{x0} {y0} Q{x1} {y1} {x2} {y2}" fill="none" stroke="{INK}" stroke-width="6" '
                 f'stroke-linecap="round" opacity=".55"/>')
    for x, y in ((120, 150), (300, 156), (210, 160)):
        body += f'<path d="M{x} {y} l-14 8 M{x + 20} {y} l14 8" stroke="{INK}" stroke-width="5" stroke-linecap="round" opacity=".5"/>'
    return svg(w, h, body, 'Doğrama xətləri')


def check_badge(d=72):
    body = (f'<circle cx="36" cy="36" r="32" fill="{OK_GREEN}" {ST}/>'
            f'<path d="M20 37 L31 48 L52 24" fill="none" stroke="{PAPER}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>')
    return svg(72, 72, body, 'Doğru', d / 72)


def x_badge(d=72):
    body = (f'<circle cx="36" cy="36" r="32" fill="{RED}" {ST}/>'
            f'<path d="M24 24 L48 48 M48 24 L24 48" fill="none" stroke="{PAPER}" stroke-width="8" stroke-linecap="round"/>')
    return svg(72, 72, body, 'Səhv', d / 72)


def sparkle(d=60, col=GOLD):
    body = (f'<path d="M30 2 Q34 26 58 30 Q34 34 30 58 Q26 34 2 30 Q26 26 30 2 Z" fill="{col}" stroke="{INK}" stroke-width="3" '
            f'stroke-linejoin="round"/><circle cx="30" cy="30" r="4" fill="{PAPER}"/>')
    return svg(60, 60, body, 'Parıltı', d / 60)


def arrow_svg(w=80, h=44, col=RED):
    body = (f'<path d="M6 22 L60 22" stroke="{col}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M48 8 L70 22 L48 36" fill="none" stroke="{col}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>')
    return svg(80, 44, body, 'Ox', w / 80)


def chevron(d=40):
    body = f'<path d="M12 6 L28 20 L12 34" fill="none" stroke="{OLIVE}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
    return svg(40, 40, body, 'Sonra', d / 40)


def splash(w=140, h=70):
    body = ''
    for x, y, r in ((30, 40, 7), (52, 22, 8), (72, 14, 9), (92, 22, 8), (112, 40, 7), (70, 40, 6)):
        body += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{OIL}" stroke="{INK}" stroke-width="2.5"/>'
    return svg(w, h, body, 'Damcılar')


def drop(d=22):
    body = f'<path d="M11 2 Q20 14 18 18 Q14 24 8 22 Q2 18 4 14 Q6 10 11 2 Z" fill="{OIL}" stroke="{INK}" stroke-width="2.5"/>'
    return svg(22, 26, body, 'Damcı')


def servers():
    body = (f'<path d="M30 10 L60 150" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
            f'<path d="M30 10 L60 150" stroke="{WOOD_L}" stroke-width="9" stroke-linecap="round"/>'
            f'<ellipse cx="64" cy="168" rx="18" ry="26" fill="{WOOD_L}" {ST} transform="rotate(-12 64 168)"/>'
            f'<path d="M150 10 L120 150" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
            f'<path d="M150 10 L120 150" stroke="{WOOD_L}" stroke-width="9" stroke-linecap="round"/>'
            f'<path d="M100 150 L140 150 L136 196 L104 196 Z" fill="{WOOD_L}" {ST}/>'
            f'<path d="M113 170 L113 196 M127 170 L127 196" stroke="{INK}" stroke-width="3"/>')
    return svg(180, 200, body, 'Salat qaşıqları')


# ---- timer -----------------------------------------------------------------
def timer_body():
    body = (f'<circle cx="100" cy="116" r="92" fill="{RED}" {ST}/>'
            f'<ellipse cx="60" cy="80" rx="18" ry="10" fill="{RED_L}" transform="rotate(-35 60 80)"/>'
            + calyx(100, 26, 34))
    return svg(200, 212, body, 'Pomidor taymer')


# ---- speech/thought bubble pieces -------------------------------------------
def bubble_tail():
    body = (f'<path d="M96 8 L4 66 L96 46 Z" fill="{PAPER}"/>'
            f'<path d="M78 19.4 L4 66 L78 49.9" fill="none" stroke="{INK}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>')
    return svg(96, 80, body, 'Danışıq quyruğu')


def cloud(w=660, h=250):
    cx, cy, rx, ry, r = w / 2, h / 2, w / 2 - 62, h / 2 - 58, 50
    pts = []
    n = 22
    for k in range(n):
        a = 2 * math.pi * k / n
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    out = ''.join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r + 5}" fill="{INK}"/>' for x, y in pts)
    out += f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx + 5)}" ry="{f(ry + 5)}" fill="{INK}"/>'
    out += ''.join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{PAPER}"/>' for x, y in pts)
    out += f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx + 4)}" ry="{f(ry + 4)}" fill="{PAPER}"/>'
    return svg(w, h, out, 'Fikir buludu')


# ---- recap icons -------------------------------------------------------------
def recap_icon(i, d=64):
    if i == 0:
        body = tomato_g(26, 40, 17) + cucumber_g(26, 36, 38, 18, -30)
    elif i == 1:
        body = (f'<rect x="4" y="44" width="56" height="14" rx="6" fill="{WOOD_L}" {ST3}/>'
                f'<path d="M8 36 Q20 16 40 14 L52 14 L52 32 L18 32 Z" fill="#DCE3E8" {ST3}/>'
                f'<rect x="50" y="16" width="10" height="14" rx="3" fill="#6B3F26" {ST3}/>')
    elif i == 2:
        body = (f'<rect x="26" y="4" width="12" height="9" rx="2" fill="#B98A55" {ST3}/>'
                f'<path d="M27 13 L27 20 Q16 26 16 36 L16 56 Q16 60 20 60 L44 60 Q48 60 48 56 L48 36 Q48 26 37 20 L37 13 Z" '
                f'fill="{OIL}" {ST3}/>')
    elif i == 3:
        body = (f'<path d="M22 6 L34 34" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
                f'<path d="M22 6 L34 34" stroke="{WOOD_L}" stroke-width="4" stroke-linecap="round"/>'
                f'<path d="M44 6 L36 34" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
                f'<path d="M44 6 L36 34" stroke="{WOOD_L}" stroke-width="4" stroke-linecap="round"/>'
                f'<path d="M4 32 Q8 60 32 60 Q56 60 60 32 Z" fill="{WOOD}" {ST3}/>')
    else:
        body = (f'<ellipse cx="32" cy="38" rx="29" ry="18" fill="{PAPER}" {ST3}/>'
                f'<ellipse cx="32" cy="36" rx="19" ry="10" fill="{GREEN_L}"/>'
                f'<circle cx="24" cy="34" r="4.5" fill="{RED}"/><circle cx="36" cy="32" r="4.5" fill="{RED}"/>'
                f'<circle cx="40" cy="39" r="3.5" fill="{PURPLE_L}"/><circle cx="28" cy="40" r="3.5" fill="{FLESH}"/>')
    return svg(64, 64, body, ('İnqrediyentlər', 'Doğra', 'Sous', 'Qarışdır', 'Süfrəyə ver')[i], d / 64)


# ---- backgrounds -----------------------------------------------------------
def olive_sprig(x, y, flip=False):
    s = -1 if flip else 1
    out = (f'<path d="M{x} {y} q{s * 90} 30 {s * 200} 8" fill="none" stroke="{OLIVE_D}" stroke-width="5" stroke-linecap="round"/>')
    for k, (dx, dy, rot) in enumerate(((40, 16, -30), (70, 26, 30), (100, 24, -25), (130, 26, 25), (160, 18, -20), (190, 12, 20))):
        lx, ly = x + s * dx, y + dy + (8 if k % 2 else -8)
        out += (f'<ellipse cx="{lx}" cy="{ly}" rx="20" ry="7" fill="{OLIVE_L}" stroke="{OLIVE_D}" stroke-width="2.5" '
                f'transform="rotate({s * rot} {lx} {ly})"/>')
    for dx, dy in ((84, 44), (150, 40)):
        out += f'<ellipse cx="{x + s * dx}" cy="{y + dy}" rx="9" ry="12" fill="{OLIVE_D}" stroke="{INK}" stroke-width="2.5"/>'
    return out


def wall():
    out = f'<rect width="1920" height="1080" fill="{CREAM}"/>'
    out += '<rect y="468" width="1920" height="262" fill="#F6E8CD"/>'
    rows = [468 + 66 * k for k in range(5)]
    d = ''
    for k, y in enumerate(rows[:-1]):
        d += f'M0 {y} L1920 {y} '
        off = 0 if k % 2 == 0 else 70
        for x in range(off, 1920, 140):
            d += f'M{x} {y} L{x} {y + 66} '
    out += f'<path d="{d}" stroke="#EAD6B2" stroke-width="3" fill="none"/>'
    out += '<rect y="460" width="1920" height="10" fill="#E8D2AC"/>'
    out += olive_sprig(0, 34) + olive_sprig(1920, 34, flip=True)
    return svg(1920, 1080, out, 'Mətbəx divarı')


def counter():
    out = (f'<rect width="1920" height="186" fill="{WOOD_L}"/>'
           '<rect width="1920" height="12" fill="#D49D63"/>'
           '<path d="M0 70 Q 480 54 960 76 T 1920 66 M0 128 Q 520 112 1000 134 T 1920 122" fill="none" stroke="#D9A26A" stroke-width="3"/>'
           f'<rect y="180" width="1920" height="180" fill="{WOOD}"/>'
           '<rect y="176" width="1920" height="16" fill="#D9995A"/>'
           f'<path d="M0 192 L1920 192" stroke="{INK}" stroke-width="4" opacity=".55"/>')
    for x in (0, 480, 960, 1440):
        out += (f'<rect x="{x + 18}" y="210" width="444" height="170" rx="18" fill="none" stroke="{WOOD_D}" stroke-width="5"/>'
                f'<rect x="{x + 210}" y="226" width="60" height="12" rx="6" fill="{WOOD_D}"/>')
    # cutting board
    out += (f'<rect x="700" y="44" width="1020" height="124" rx="28" fill="#B8783A" {ST}/>'
            f'<rect x="700" y="28" width="1020" height="124" rx="28" fill="#D99C57" {ST}/>'
            '<path d="M740 70 Q 1100 56 1500 74 M760 112 Q 1150 98 1560 116" fill="none" stroke="#C98A48" stroke-width="4"/>')
    return svg(1920, 360, out, 'Taxta piştaxta və doğrama taxtası')


# ---- Aşpaz Leyla -------------------------------------------------------------
def leyla_body():
    o = ''
    # hair (back)
    o += f'<path d="M128 200 C 124 116 316 116 312 200 L 320 292 Q 302 316 280 300 L 160 300 Q 138 316 120 292 Z" fill="{HAIR}"/>'
    # torso
    o += f'<path d="M150 318 Q 220 300 290 318 Q 338 332 344 392 L 352 600 L 88 600 L 96 392 Q 102 332 150 318 Z" fill="{RED}" {ST}/>'
    # apron straps + apron
    o += limb([(178, 354), (204, 306)], PAPER, 10) + limb([(262, 354), (236, 306)], PAPER, 10)
    o += f'<path d="M172 352 L 268 352 L 272 452 Q 300 470 312 600 L 128 600 Q 140 470 168 452 Z" fill="{PAPER}" {ST}/>'
    o += f'<path d="M168 452 L 272 452" stroke="#E7D9C2" stroke-width="7"/>'
    o += f'<rect x="194" y="490" width="52" height="42" rx="10" fill="none" stroke="#E2D2B8" stroke-width="5"/>'
    o += tomato_g(220, 404, 17)
    # left arm: hand on hip
    o += limb([(128, 350), (62, 446)], RED, 46) + limb([(62, 446), (108, 500)], SKIN, 34)
    o += f'<circle cx="112" cy="503" r="20" fill="{SKIN}" {ST}/>'
    # neck, kerchief
    o += f'<rect x="203" y="276" width="34" height="38" fill="{SKIN_D}"/>'
    o += f'<path d="M190 304 L 250 304 L 220 344 Z" fill="{OLIVE}" {ST3}/><circle cx="220" cy="309" r="10" fill="{OLIVE_L}" {ST3}/>'
    # ears, head
    o += f'<circle cx="140" cy="214" r="15" fill="{SKIN}" {ST}/><circle cx="300" cy="214" r="15" fill="{SKIN}" {ST}/>'
    o += f'<ellipse cx="220" cy="206" rx="82" ry="86" fill="{SKIN}" {ST}/>'
    # fringe + side locks
    o += (f'<path d="M140 182 Q 146 128 220 124 Q 294 128 300 182 Q 268 160 236 172 Q 212 150 184 174 Q 160 166 140 182 Z" '
          f'fill="{HAIR}"/>')
    o += f'<path d="M140 168 Q 128 232 144 268 L 154 254 Q 146 214 154 182 Z" fill="{HAIR}"/>'
    o += f'<path d="M300 168 Q 312 232 296 268 L 286 254 Q 294 214 286 182 Z" fill="{HAIR}"/>'
    # chef hat
    o += (f'<circle cx="176" cy="92" r="40" fill="{PAPER}" {ST}/><circle cx="264" cy="92" r="40" fill="{PAPER}" {ST}/>'
          f'<circle cx="220" cy="68" r="52" fill="{PAPER}" {ST}/>'
          f'<rect x="146" y="110" width="148" height="46" rx="14" fill="{PAPER}" {ST}/>'
          f'<path d="M186 118 L186 148 M220 118 L220 148 M254 118 L254 148" stroke="#E6DACB" stroke-width="4" stroke-linecap="round"/>')
    # face
    o += (f'<path d="M174 186 Q 190 176 206 186" fill="none" stroke="{HAIR}" stroke-width="6" stroke-linecap="round"/>'
          f'<path d="M234 186 Q 250 176 266 186" fill="none" stroke="{HAIR}" stroke-width="6" stroke-linecap="round"/>'
          f'<ellipse cx="168" cy="242" rx="17" ry="10" fill="#F59C86" opacity=".85"/>'
          f'<ellipse cx="272" cy="242" rx="17" ry="10" fill="#F59C86" opacity=".85"/>'
          f'<path d="M218 222 Q 226 232 216 238" fill="none" stroke="{SKIN_D}" stroke-width="4" stroke-linecap="round"/>'
          f'<path d="M196 254 Q 220 284 244 254 Q 220 264 196 254 Z" fill="#B8332B" {ST3}/>')
    return svg(440, 600, o, 'Aşpaz Leyla')


ARM_C = 230   # arm svgs are 2*ARM_C square, shoulder at the centre


def _hand(x, y, r=20):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{SKIN}" {ST}/>'


def _fist(x, y):
    return (f'<rect x="{f(x - 21)}" y="{f(y - 19)}" width="42" height="38" rx="15" fill="{SKIN}" {ST}/>'
            f'<path d="M{f(x - 12)} {f(y - 6)} L{f(x + 12)} {f(y - 6)} M{f(x - 12)} {f(y + 5)} L{f(x + 12)} {f(y + 5)}" '
            f'stroke="{SKIN_D}" stroke-width="3" stroke-linecap="round"/>')


def leyla_arm(pose, c=ARM_C):
    S = (c, c)

    def P(dx, dy):
        return (c + dx, c + dy)

    o = ''
    if pose == 'idle':
        o += limb([S, P(68, 98)], RED, 46) + limb([P(68, 98), P(22, 152)], SKIN, 34) + _hand(*P(20, 154))
    elif pose == 'wave':
        o += limb([S, P(62, -52)], RED, 46) + limb([P(62, -52), P(58, -142)], SKIN, 34)
        hx, hy = P(58, -158)
        for ang in (-120, -100, -80, -60):
            a = math.radians(ang)
            o += limb([(hx, hy), (hx + 34 * math.cos(a), hy + 34 * math.sin(a))], SKIN, 11)
        o += limb([(hx - 6, hy + 6), (hx - 30, hy - 6)], SKIN, 12)
        o += f'<ellipse cx="{f(hx)}" cy="{f(hy + 4)}" rx="20" ry="22" fill="{SKIN}" {ST}/>'
    elif pose == 'point':
        o += limb([S, P(98, -4)], RED, 46) + limb([P(98, -4), P(176, -30)], SKIN, 34)
        hx, hy = P(184, -32)
        o += limb([(hx, hy - 6), (hx + 34, hy - 16)], SKIN, 12) + _fist(hx, hy)
    elif pose == 'up':
        o += limb([S, P(70, 94)], RED, 46) + limb([P(70, 94), P(88, -4)], SKIN, 34)
        hx, hy = P(88, -8)
        o += limb([(hx - 4, hy - 10), (hx - 4, hy - 50)], SKIN, 12) + _fist(hx, hy)
    elif pose == 'thumb':
        o += limb([S, P(70, 94)], RED, 46) + limb([P(70, 94), P(88, -4)], SKIN, 34)
        hx, hy = P(88, -6)
        o += limb([(hx - 12, hy - 12), (hx - 14, hy - 46)], SKIN, 14) + _fist(hx, hy)
    elif pose == 'think':
        o += limb([S, P(20, 100)], RED, 46) + limb([P(20, 100), P(-56, -2)], SKIN, 34)
        hx, hy = P(-62, -16)
        o += _fist(hx, hy) + limb([(hx - 8, hy - 14), (hx - 20, hy - 38)], SKIN, 11)
    elif pose == 'whisk':
        o += limb([S, P(58, 112)], RED, 46) + limb([P(58, 112), P(150, 64)], SKIN, 34)
        hx, hy = P(156, 60)
        # whisk: handle through the fist, wires below
        o += (f'<path d="M{f(hx - 2)} {f(hy - 40)} L{f(hx + 4)} {f(hy + 40)}" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
              f'<path d="M{f(hx - 2)} {f(hy - 40)} L{f(hx + 4)} {f(hy + 40)}" stroke="{WOOD_L}" stroke-width="9" stroke-linecap="round"/>')
        for k in (-22, -11, 0, 11, 22):
            o += (f'<path d="M{f(hx + 4)} {f(hy + 38)} Q{f(hx + 4 + k * 1.5)} {f(hy + 100)} {f(hx + 8)} {f(hy + 128)}" '
                  f'fill="none" stroke="#8E979E" stroke-width="4"/>')
        o += _fist(hx, hy)
    else:
        raise ValueError(pose)
    return svg(2 * c, 2 * c, o, f'Leylanın qolu ({pose})')
