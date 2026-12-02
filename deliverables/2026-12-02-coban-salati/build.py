#!/usr/bin/env python3
"""Builds the Çoban salatı animated deck.

Outputs
  project/deck.json, project/deck.css, project/slides/*.html  -> the Slides deck
  render/player.html                                         -> local page used to render the video
  TIMING.md                                                  -> storyboard and timing notes

Every on-screen time below is in seconds from the moment the slide arrives.
"""
import datetime
import html
import json
import os

from art import *  # noqa: F401,F403

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HERE, 'project')

DUR = {'giris': 20, 'inqrediyentler': 25, 'dograma': 30, 'sous': 25, 'final': 22}
ORDER = list(DUR)
TRANSITION = 0.8   # seconds of soft wipe between slides in the video

KF = []           # generated @keyframes
NOTES = {}        # slide id -> list of (time, cue)


# ---------------------------------------------------------------- helpers
def n(v):
    s = f'{v:.3f}'.rstrip('0').rstrip('.')
    return s if s else '0'


def kf(name, frames):
    body = ' '.join(f'{n(p)}% {{ {d} }}' for p, d in frames)
    KF.append(f'@keyframes {name} {{ {body} }}')


def A(name, dur, delay=0.0, ease='ease-out', it=1, dirn='normal', fill='both'):
    return f'{name} {n(dur)}s {ease} {n(delay)}s {it} {dirn} {fill}'


def anim(*parts):
    parts = [p for p in parts if p]
    return f'animation:{", ".join(parts)};' if parts else ''


def pin(left, top, w=None, h=None):
    s = f'position:absolute;left:{n(left)}px;top:{n(top)}px;'
    if w is not None:
        s += f'width:{n(w)}px;'
    if h is not None:
        s += f'height:{n(h)}px;'
    return s


def div(style, inner='', cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<div{c} style="{style}">{inner}</div>'


def p(text, cls, style=''):
    st = f' style="{style}"' if style else ''
    return f'<p class="{cls}"{st}>{text}</p>'


def vis(name, T, windows, fade=0.2, pop=False):
    """One long animation that shows the element only inside `windows`.
    Returns (animation string, final opacity)."""
    pts = [(0.0, windows[0][0] <= 0)]
    for a, b in windows:
        if a > 0:
            pts += [(a, False), (min(a + fade, T), True)]
        if b is not None and b < T:
            pts += [(max(b - fade, a + fade), True), (b, False)]
    pts.append((T, pts[-1][1]))

    def decl(on):
        d = f'opacity:{1 if on else 0};'
        if pop:
            d += f'transform:scale({1 if on else 0.8});'
        return d

    kf(name, [(100 * t / T, decl(on)) for t, on in pts])
    return A(name, T, 0, 'linear'), (1 if pts[-1][1] else 0)


def cue(slide, t, text):
    NOTES.setdefault(slide, []).append((t, text))


# ---------------------------------------------------------------- shared pieces
def background_wall():
    return div(pin(0, 0, 1920, 1080), wall())


def background_counter():
    return div(pin(0, 720, 1920, 360), counter())


def heading(slide, text, t, w=1180):
    cue(slide, t, f'Heading “{text}” slides down from the top (0.6 s).')
    return (f'<h2 class="h" style="{pin(640, 40, w) + anim(A("slideDown", .6, t))}">{text}</h2>' +
            div(pin(644, 142, 150, 12) + 'background:#E2412F;border-radius:6px;' + anim(A('growX', .5, t + .3)), cls='hbar'))


LEYLA_X, LEYLA_Y = 60, 150


def leyla(slide, T, arms, talk, walk=False, hop=None):
    """arms: {pose: [(start, end|None), ...]}; talk: [(start, end), ...]"""
    inner = leyla_body()
    for x, y in ((190, 214), (250, 214)):
        inner += div(pin(x - 8, y - 12, 16, 24) + f'background:{INK};border-radius:8px;' +
                     anim(A('blink', 4, 1.1, 'linear', it=int(T / 4) + 1, fill='none')))
    tv, tfinal = vis(f'{slide}-talk', T, talk, fade=.06)
    inner += div(pin(203, 250, 34, 26) + f'background:#9E2A24;border:3px solid {INK};border-radius:17px;'
                 f'opacity:{tfinal};' + anim(tv, A('talk', .19, 0, 'ease-in-out', it=int(T / .19) + 1,
                                                   dirn='alternate', fill='none')))
    for pose, wins in arms.items():
        v, final = vis(f'{slide}-arm-{pose}', T, wins, fade=.12)
        art_svg = leyla_arm(pose)
        if pose == 'wave':
            art_svg = art_svg.replace('<svg ', f'<svg style="{anim(A("wave", .42, 0, "ease-in-out", it=int(T / .42), dirn="alternate", fill="none"))}" ', 1)
        if pose == 'whisk':
            art_svg = art_svg.replace('<svg ', f'<svg style="{anim(A("whiskWob", .2, 0, "ease-in-out", it=int(T / .2), dirn="alternate", fill="none"))}" ', 1)
        inner += div(pin(312 - ARM_C, 350 - ARM_C, 2 * ARM_C, 2 * ARM_C) + f'opacity:{final};' + anim(v), inner=art_svg)
    bob_anims = []
    if walk:
        bob_anims.append(A('walkBob', .32, .2, 'ease-in-out', it=6, dirn='alternate', fill='none'))
    if hop is not None:
        bob_anims.append(A('hop', .9, hop, 'ease-out', fill='none'))
    bob = div('position:relative;width:440px;height:600px;' + anim(*bob_anims), inner, cls='bob')
    outer = anim(A('walkIn', 1.9, .2, 'ease-out')) if walk else ''
    return div(pin(LEYLA_X, LEYLA_Y, 440, 600) + outer, bob, cls='leyla')


def bubble(slide, text, t_in, t_out=None, w=640, h=190, left=470, top=170, pill=None, size=42):
    anims = [A('bubbleIn', .5, t_in)]
    st = pin(left, top, w, h)
    if t_out is not None:
        anims.append(A('fadeOut', .35, t_out, 'ease-in', fill='forwards'))
        st += 'opacity:0;'
    inner = div(pin(-76, h - 118, 96, 80), bubble_tail())
    if pill:
        inner += p(pill, 'pill')
    inner += p(text, 'say', f'font-size:{size}px;')
    plain = html.unescape(text.replace('<span class="hot">', '').replace('</span>', ''))
    cue(slide, t_in, f'Speech bubble pops in: “{plain}”' + (f' (fades out at {n(t_out)} s)' if t_out else ''))
    return div(st + anim(*anims), inner, cls='bubble')


def sparkle_el(x, y, t, d=60, T=30, col=GOLD):
    return div(pin(x - d / 2, y - d / 2, d, d) + anim(A('popIn', .5, t),
                                                    A('twinkle', .9, t + .5, 'ease-in-out', it=int((T - t) / .9), dirn='alternate', fill='none')),
               sparkle(d, col))


def timer(slide, t_in, t_count, left=1600, top=150):
    """Tomato kitchen-timer countdown: 3 → 2 → 1, twelve dots run out."""
    inner = timer_body()
    inner += div(pin(38, 54, 124, 124) + f'background:{PAPER};border:4px solid {INK};border-radius:62px;box-sizing:border-box;' +
                 anim(A('tick', 1, t_count, 'ease-out', it=3, fill='none')))
    for k in range(12):
        a = math.radians(-90 + 30 * k)
        x, y = 100 + 79 * math.cos(a), 116 + 79 * math.sin(a)
        inner += div(pin(x - 7, y - 7, 14, 14) + 'background:#8E2419;border-radius:7px;' +
                     anim(A('dotOff', .2, t_count + 0.25 * (k + 1), 'linear')))
    for i, d in enumerate('321'):
        t = t_count + i
        inner += p(d, 'digit', pin(38, 54, 124, 124) + 'opacity:0;' +
                   anim(A('digitIn', .3, t), A('digitOut', .25, t + .75, 'ease-in', fill='forwards')))
    cue(slide, t_in, 'Tomato kitchen-timer pops in (top right).')
    cue(slide, t_count, f'Countdown 3 → 2 → 1, one digit per second ({n(t_count)}–{n(t_count + 3)} s); the 12 dots run out. SFX: tick each second.')
    return div(pin(left, top, 200, 212) + 'opacity:0;' + anim(A('popIn', .5, t_in), A('fadeAway', .4, t_count + 3.15, 'ease-in', fill='forwards')),
               inner, cls='timer')


def quiz_tiles(slide, opts, correct, t_first, stagger, reveal, left, top, tile_w, gap):
    """opts: [(letter, label, icon_svg)]"""
    items = ''
    for i, (letter, label, icon) in enumerate(opts):
        t = t_first + i * stagger
        ok = i == correct
        wrap_anims = [A('popIn', .5, t)]
        wrap_style = f'width:{tile_w}px;'
        if ok:
            wrap_anims.append(A('pulse', .7, reveal + .45, 'ease-in-out', fill='none'))
        else:
            wrap_anims.append(A('fadeAway', .45, reveal + .25 + .12 * i, 'ease-in', fill='forwards'))
            wrap_style += 'opacity:0;'
        tile_inner = (div('display:flex;align-items:center;justify-content:center;height:116px;width:100%;', icon) +
                      p(label, 'optlabel', anim(A('toCream', .4, reveal)) if ok else ''))
        tile_inner += p(letter, 'letter', pin(-20, -20, 62, 62))
        if ok:
            tile_inner += div(pin(tile_w - 50, -30, 72, 72) + anim(A('popIn', .5, reveal + .15)), check_badge())
            tile_inner += p('Doğru!', 'dogru', pin((tile_w - 180) / 2, -44, 180) + anim(A('popIn', .5, reveal + .35)))
        tile = div('position:relative;width:100%;box-sizing:border-box;height:100%;' + (anim(A('toGreen', .4, reveal)) if ok else ''),
                   tile_inner, cls='opt ok' if ok else 'opt')
        items += div(wrap_style + anim(*wrap_anims), tile)
    letters = ', '.join(f'{o[0]}) {o[1]}' for o in opts)
    cue(slide, t_first, f'Answer tiles pop in one by one, {stagger} s apart: {letters}. SFX: soft pop each.')
    cue(slide, reveal, f'REVEAL: {opts[correct][0]}) {opts[correct][1]} turns green with a check mark and “Doğru!”; '
                       'the wrong answers fade out. SFX: correct-answer ding.')
    return div(pin(left, top) + f'display:flex;gap:{gap}px;align-items:stretch;', items, cls='tiles')


def bowl_group(slide, layers_in=None, gloss_t=None, extra_inner='', outer_anim='', wob_anim='', mound_anim='',
               outer_extra=''):
    """Big wooden salad bowl. layers_in: list of 5 appear-times (None = already there)."""
    mound = ''
    for i in range(5):
        t = None if layers_in is None else layers_in[i]
        a = anim(A('layerIn', .4, t)) if t is not None else ''
        st = ('' if i == 0 else pin(0, 0, 400, 150)) + a
        mound += f'<div style="{st}">{bowl_layer(i)}</div>' if st else bowl_layer(i)
    if gloss_t is not None:
        mound += div(pin(0, 0, 400, 150) + anim(A('fadeIn', 1.0, gloss_t)), bowl_gloss())
    inner = big_bowl_back()
    inner += div(pin(0, 0, 400, 150) + mound_anim, mound, cls='mound')
    inner += div(pin(0, 0, 400, 280), big_bowl_front())
    inner += extra_inner
    wob = div('position:relative;width:400px;height:280px;' + wob_anim, inner)
    return div(pin(1370, 600, 400, 280) + outer_extra + outer_anim, wob, cls='bowl')


DB_X, DB_Y = 425, 636   # small dressing bowl


def dressing_bowl(inner_extra='', style_extra='', liquid_anim=None, show_liquid=True):
    inner = dressing_bowl_back()
    if show_liquid:
        inner += div(pin(0, 2, 240, 60) + (liquid_anim or ''), dressing_liquid())
    inner += inner_extra
    inner += div(pin(0, 0, 240, 140), dressing_bowl_front())
    return div(pin(DB_X, DB_Y, 240, 140) + style_extra, div('position:relative;width:240px;height:140px;', inner), cls='dbowl')


def section(sid, title, inner, notes, transition='push'):
    return (f'<section id="{sid}" class="slide" data-transition="{transition}">\n{inner}\n'
            f'<aside>{html.escape(notes)}</aside>\n</section>')


def notes_text(sid, intro):
    lines = [intro, f'Length: {DUR[sid]} s. Times are seconds from slide start.']
    for t, c in sorted(NOTES.get(sid, []), key=lambda x: x[0]):
        lines.append(f'{n(t)} s: {c}')
    return '\n'.join(lines)


# ---------------------------------------------------------------- slide 1
def slide_giris():
    sid, T = 'giris', DUR['giris']
    out = background_wall()
    out += leyla(sid, T, arms={'wave': [(0, 6.2)], 'idle': [(6.2, 9.2), (15.6, None)], 'point': [(9.2, 15.6)]},
                 talk=[(2.6, 6.0)], walk=True)
    cue(sid, 0.2, 'Leyla walks in from the left with a bouncy step, waving (0.2–2.1 s). SFX: footsteps.')
    out += background_counter()
    vegs = [tomatoes(.9), cucumbers(.92), pepper(200, 70), onion(118, 132), herbs(160, 120)]
    names = ['3 pomidor', '2 xiyar', 'yaşıl bibər', 'qırmızı soğan', 'göyərti']
    row = ''
    for i, v in enumerate(vegs):
        t = 7.0 + .6 * i
        row += div('transform-origin:50% 100%;' + anim(A('dropIn', .6, t), A('vegHop', .5, 13.2 + .18 * i, 'ease-out', fill='none')), v)
    cue(sid, 7.0, 'Vegetables drop onto the board one by one, 0.6 s apart: ' + ', '.join(names) + '. SFX: pop / wooden thud each.')
    cue(sid, 9.2, 'Leyla points at the vegetables.')
    cue(sid, 13.2, 'Each vegetable does a small “hello” hop, left to right.')
    out += div(pin(724, 686, 980, 176) + 'display:flex;align-items:flex-end;justify-content:space-between;', row, cls='vegrow')
    out += bubble(sid, 'Salam! Bu gün birlikdə çoban salatı hazırlayırıq!', 2.3, h=190, top=120)
    out += f'<h1 class="title" style="{pin(640, 356, 1180) + anim(A("dropBounce", 1.2, 5.2))}">Çoban salatı</h1>'
    cue(sid, 5.2, 'Title “Çoban salatı” drops in and bounces (1.2 s). SFX: boing.')
    out += div(pin(640, 552, 1180) + 'display:flex;justify-content:center;' + anim(A('fadeUp', .6, 6.3)),
               p('Azərbaycan mətbəxi', 'eyebrow'))
    cue(sid, 6.3, 'Olive tag “Azərbaycan mətbəxi” fades up under the title.')
    for k, (x, y) in enumerate(((676, 380), (1776, 392), (1752, 540))):
        out += sparkle_el(x, y, 6.6 + .3 * k, 56, T)
    cue(sid, 6.6, 'Three gold sparkles twinkle around the title until the end.')
    cue(sid, 15.6, 'Leyla returns to her hands-on-hips pose; hold the full scene to 20 s.')
    notes = notes_text(sid, 'SLIDE 1 — Giriş (intro).')
    return section(sid, 'Giriş', out, notes)


# ---------------------------------------------------------------- slide 2
def slide_inqrediyentler():
    sid, T = 'inqrediyentler', DUR['inqrediyentler']
    out = background_wall()
    out += leyla(sid, T, arms={'idle': [(0, 0.9), (9.6, 10.3)], 'point': [(0.9, 9.6), (10.3, 16.9)], 'thumb': [(16.9, None)]},
                 talk=[(1.0, 2.4), (10.6, 12.6), (17.9, 19.6)], hop=17.0)
    out += background_counter()
    out += heading(sid, 'İnqrediyentlər', .3)
    out += bubble(sid, 'Bizə lazım olanlar:', .8, 9.4, w=560, h=120)
    cards = [(tomatoes(.68), 'Pomidor', '×3', ''), (cucumbers(.62), 'Xiyar', '×2', ''),
             (pepper(160, 56), 'Yaşıl bibər', '×1', ''), (onion(100, 112), 'Qırmızı soğan', '×1', ''),
             (herbs(146, 110), 'Göyərti', '', 'cəfəri, şüyüd, reyhan')]
    row = ''
    for i, (icon, name, qty, sub) in enumerate(cards):
        t = 1.6 + .8 * i
        inner = div('display:flex;align-items:center;justify-content:center;height:116px;width:100%;', icon)
        inner += p(name, 'cardname')
        if sub:
            inner += p(sub, 'cardsub')
        if qty:
            inner += p(qty, 'qty', pin(146, -24, 70, 70) + anim(A('popIn', .45, t + .45)))
        card = div('position:relative;width:100%;height:100%;box-sizing:border-box;', inner, cls='card')
        row += div('width:204px;opacity:0;' + anim(A('flipIn', .6, t), A('cardOut', .45, 9.3 + .07 * i, 'ease-in', fill='forwards')), card)
    cue(sid, 1.6, 'Ingredient cards flip in one by one, 0.8 s apart: Pomidor ×3, Xiyar ×2, Yaşıl bibər ×1, '
                  'Qırmızı soğan ×1, Göyərti (cəfəri, şüyüd, reyhan). Quantity badges pop 0.45 s after each card. SFX: card flip.')
    cue(sid, 9.3, 'Cards drop away and fade (scene change to the quiz).')
    out += div(pin(640, 392) + 'display:flex;gap:23px;align-items:stretch;', row, cls='cards')
    # quiz
    out += bubble(sid, 'Hansı çoban salatına aid <span class="hot">DEYİL</span>?', 10.3, 17.6, h=200, pill='SUAL')
    opts = [('A', 'Pomidor', tomato(128, 112)), ('B', 'Kartof', potato(140, 112)),
            ('C', 'Xiyar', cucumber(170, 64)), ('D', 'Soğan', onion(104, 112))]
    out += quiz_tiles(sid, opts, 1, 11.3, .4, 16.8, 640, 432, 255, 28)
    out += timer(sid, 12.9, 13.4)
    out += sparkle_el(912, 420, 17.2, 54, T) + sparkle_el(1196, 650, 17.4, 46, T)
    out += bubble(sid, 'Bəli! Kartof lazım deyil.', 17.8, h=170)
    cue(sid, 17.0, 'Leyla hops and gives a thumbs-up.')
    notes = notes_text(sid, 'SLIDE 2 — İnqrediyentlər + quiz.')
    return section(sid, 'İnqrediyentlər', out, notes)


# ---------------------------------------------------------------- slide 3
CHOP = [('Pomidor', 'kiçik kublar', tomato(150, 140)),
        ('Xiyar', 'kublar', cucumber(290, 100)),
        ('Bibər', 'nazik zolaqlar', pepper(290, 100)),
        ('Soğan', 'yarım halqalar', onion(140, 150)),
        ('Göyərti', 'xırda doğranır', herbs(180, 135))]
CHOP_SIZE = [(150, 140), (290, 100), (290, 100), (140, 150), (180, 135)]


def slide_dograma():
    sid, T = 'dograma', DUR['dograma']
    ts = [1.4 + 2.4 * i for i in range(5)]
    out = background_wall()
    out += leyla(sid, T, arms={'idle': [(0, 1.2)], 'point': [(1.2, 13.6), (19.6, 25.6)], 'up': [(13.6, 19.6)], 'thumb': [(25.6, None)]},
                 talk=[(14.0, 17.4), (20.0, 21.6), (26.6, 28.0)], hop=25.8)
    out += background_counter()
    out += heading(sid, 'Doğrama', .3)
    out += bowl_group(sid, layers_in=[t + 2.3 for t in ts], outer_anim=anim(A('popIn', .5, .5)))
    cue(sid, .5, 'Big empty wooden bowl pops in on the right of the board.')
    # chopping station: one container (motion lines in flow, the rest pinned) keeps the slide under 24 pinned boxes
    SX, SY = 700, 560
    v, final = vis(f'{sid}-lines', T, [(t + .5, t + 2.1) for t in ts], fade=.15)
    station = div(f'margin-left:{740 - SX}px;margin-top:{590 - SY}px;width:440px;height:170px;opacity:{final};' + anim(v), motion_lines())
    labels = ''
    for i, ((name, how, vsvg), (w, h), t) in enumerate(zip(CHOP, CHOP_SIZE, ts)):
        station += div(pin(960 - w / 2 - SX, 862 - h - SY, w, h) + 'opacity:0;transform-origin:50% 100%;' +
                       anim(A('dropIn', .5, t), A('shrinkOut', .35, t + 1.0, 'ease-in', fill='forwards')), vsvg)
        station += div(pin(820 - SX, 762 - SY, 280, 100) + 'opacity:0;' +
                       anim(A('popIn', .4, t + .95), A('toBowl', .6, t + 1.85, 'ease-in-out', fill='forwards')), chopped_pile(i))
        lab = p(name, 'tagname') + div('width:80px;height:44px;', arrow_svg()) + p(how, 'tagres')
        place = 'position:relative;' if i == 0 else pin(0, 0, 1100, 100)
        labels += div(place + 'display:flex;align-items:center;gap:22px;height:100px;opacity:0;' +
                      anim(A('fadeUp', .35, t + .1), A('fadeOut', .3, t + 2.1, 'ease-in', fill='forwards')), lab)
        cue(sid, t, f'{name}: lands on the board; label “{name} → {how}”; knife chops 5 times ({n(t + .5)}–{n(t + 2.1)} s); '
                    f'pieces appear at {n(t + .95)} s and slide into the bowl at {n(t + 1.85)} s. SFX: 5 × chop, then a soft swoosh.')
    # knife with five chop windows (nested so each window has its own element)
    knife_el = knife()
    for t in reversed(ts):
        knife_el = div('width:380px;height:120px;' + anim(A('chop', .16, t + .5, 'ease-in-out', it=10, dirn='alternate', fill='none')), knife_el)
    station += div(pin(790 - SX, 600 - SY, 380, 120) + 'opacity:0;' + anim(A('knifeIn', .6, .8), A('knifeOut', .5, 13.2, 'ease-in', fill='forwards')),
                   knife_el, cls='knife')
    cue(sid, .8, 'Chef’s knife slides in from the right and hovers over the board.')
    out += div(pin(SX, SY, 560, 320), station, cls='station')
    out += div(pin(640, 250, 1100, 100), labels, cls='choplabels')
    cue(sid, 13.2, 'Knife slides out to the right.')
    # tip
    cue(sid, 13.6, 'Leyla raises one finger (advice pose).')
    out += bubble(sid, 'Barmaqlarını içəri bük, bıçaq təhlükəsizliyi vacibdir!', 13.8, 19.3, w=700, h=210, pill='MƏSLƏHƏT', top=160)
    # quiz
    out += bubble(sid, 'Soğanı necə doğrayırıq?', 19.6, 26.2, h=180, pill='SUAL')
    opts = [('A', 'Bütöv', onion(100, 112)), ('B', 'Yarım halqa', onion_rings_icon(140, 112)), ('C', 'Püre', puree_icon(140, 112))]
    out += quiz_tiles(sid, opts, 1, 20.6, .4, 25.5, 640, 418, 222, 26)
    out += timer(sid, 21.9, 22.4)
    out += sparkle_el(882, 400, 25.9, 50, T) + sparkle_el(1120, 640, 26.1, 44, T)
    out += bubble(sid, 'Bəli, yarım halqa!', 26.4, w=520, h=120)
    cue(sid, 25.8, 'Leyla hops and gives a thumbs-up.')
    notes = notes_text(sid, 'SLIDE 3 — Doğrama (chopping) + safety tip + quiz.')
    return section(sid, 'Doğrama', out, notes)


# ---------------------------------------------------------------- slide 4
ITEMS = [('yag', 'Zeytun yağı', True), ('limon', 'Limon suyu', True), ('duz', 'Duz', True),
         ('istiot', 'Qara istiot', True), ('sumaq', 'Sumaq', True), ('ketcup', 'Ketçup', False), ('mayonez', 'Mayonez', False)]


def slide_sous():
    sid, T = 'sous', DUR['sous']
    reveal = 9.5
    out = background_wall()
    out += leyla(sid, T, arms={'idle': [(0, .6), (10.4, 15.0)], 'think': [(.6, 10.4)], 'whisk': [(15.0, 20.4)], 'thumb': [(20.4, None)]},
                 talk=[(1.2, 3.0), (20.8, 22.0)], hop=20.6)
    out += background_counter()
    out += heading(sid, 'Sous', .3)
    out += bowl_group(sid)
    # thought bubble
    tb = cloud(660, 250)
    tb_inner = tb + p('SUAL', 'pill', pin(96, 50)) + p('Sousun inqrediyentləri hansılardır?', 'say', pin(96, 94, 500) + 'font-size:40px;')
    for (x, y, r) in ((-6, 214, 17), (-38, 240, 12), (-62, 258, 8)):
        tb_inner += div(pin(x - r, y - r, 2 * r, 2 * r) + f'background:{PAPER};border:4px solid {INK};border-radius:{r}px;box-sizing:border-box;')
    out += div(pin(472, 150, 660, 250) + 'opacity:0;' + anim(A('bubbleIn', .5, 1.0), A('fadeOut', .35, 10.4, 'ease-in', fill='forwards')),
               tb_inner, cls='thought')
    cue(sid, .6, 'Leyla puts her hand to her chin (thinking pose).')
    cue(sid, 1.0, 'Thought bubble appears: “Sousun inqrediyentləri hansılardır?” with a SUAL tag; three “?” marks bob over Leyla’s head.')
    for k, (x, y) in enumerate(((98, 150), (392, 112), (26, 300))):
        q = p('?', 'qmark', anim(A('floatY', .7, 0, 'ease-in-out', it=int(T / .7), dirn='alternate', fill='none')))
        out += div(pin(x, y, 60, 80) + 'opacity:0;' + anim(A('popIn', .4, 1.4 + .3 * k), A('fadeOut', .3, 9.9, 'ease-in', fill='forwards')), q)
    # floating bottles and jars
    row = ''
    xs = []
    for i, (kind, label, ok) in enumerate(ITEMS):
        t = 2.0 + .35 * i
        cx = 606 + 83 + i * 172
        xs.append(cx)
        badge = div(pin(106, -10, 60, 60) + anim(A('popIn', .45, reveal + .1 + .1 * i if ok else reveal + .3)),
                    check_badge(60) if ok else x_badge(60))
        float_anims = [A('floatY', 1.3, -0.3 * i, 'ease-in-out', it=6, dirn='alternate', fill='none')]
        if not ok:
            float_anims.append(A('shakeNo', .9, reveal + .1, 'ease-in-out', fill='none'))
        lab_anim = anim(A('labelGreen', .4, reveal + .1 * i)) if ok else ''
        floater = div('position:relative;display:flex;flex-direction:column;align-items:center;gap:6px;' + anim(*float_anims),
                      item_svg(kind, 140, 140) + p(label, 'itemlabel ok' if ok else 'itemlabel', lab_anim) + badge)
        if ok:
            j = i
            tf = 11.6 + .6 * j
            dx, dy = (DB_X + 120) - cx, 190
            kf(f'fly{j}', [(0, 'opacity:1;transform:translate(0px,0px) rotate(0deg) scale(1);'),
                           (45, f'transform:translate({n(dx * .45)}px,-110px) rotate(-10deg) scale(.85);'),
                           (85, f'opacity:1;transform:translate({n(dx * .92)}px,{n(dy * .8)}px) rotate(-20deg) scale(.45);'),
                           (100, f'opacity:0;transform:translate({n(dx)}px,{n(dy)}px) rotate(-25deg) scale(.3);')])
            second = A(f'fly{j}', .7, tf, 'ease-in-out', fill='forwards')
        else:
            second = A('vanish', .5, 10.9, 'ease-in', fill='forwards')
        row += div('width:166px;opacity:0;' + anim(A('popIn', .55, t), second), floater)
    out += div(pin(606, 404, 1210) + 'display:flex;gap:6px;align-items:flex-start;', row, cls='items')
    cue(sid, 2.0, 'Seven bottles and jars float up one by one, 0.35 s apart, and bob gently: '
                  'Zeytun yağı, Limon suyu, Duz, Qara istiot, Sumaq, Ketçup, Mayonez.')
    out += timer(sid, 6.0, 6.4)
    cue(sid, reveal, 'REVEAL: the five correct labels turn green with check marks; Ketçup and Mayonez shake “no”, get a red X '
                     'and vanish at 10.9 s. SFX: ding, then two “nope” buzzes.')
    # dressing bowl and what lands in it
    liquid = anim(A('fadeIn', .5, 12.25))
    sw_v, sw_final = vis(f'{sid}-swirl', T, [(15.2, 20.4)], fade=.2)
    swirl_el = div(pin(45, 12, 150, 40) + f'opacity:{sw_final};' +
                   anim(sw_v, A('churn', .35, 0, 'ease-in-out', it=int(T / .35), dirn='alternate', fill='none')), swirl())
    out += dressing_bowl(inner_extra=swirl_el, style_extra='opacity:1;' + anim(A('popIn', .5, 10.9)), liquid_anim=liquid)
    cue(sid, 10.9, 'Small olive dressing bowl pops in beside Leyla.')
    cue(sid, 11.6, 'The five correct items fly into the small bowl in an arc, 0.6 s apart (11.6, 12.2, 12.8, 13.4, 14.0 s); '
                   'a splash at each landing; the golden dressing fills the bowl. SFX: plop × 5.')
    sp_v, sp_final = vis(f'{sid}-splash', T, [(12.2 + .6 * j, 12.6 + .6 * j) for j in range(5)], fade=.1, pop=True)
    out += div(pin(DB_X + 50, DB_Y - 40, 140, 70) + f'opacity:{sp_final};' + anim(sp_v), splash())
    cue(sid, 15.0, 'Leyla whisks: arm and whisk wobble fast, the dressing swirls (15.0–20.4 s). SFX: whisking.')
    out += bubble(sid, 'Sous hazırdır!', 20.6, w=460, h=120)
    for k, (x, y) in enumerate(((412, 604), (690, 618), (640, 560))):
        out += sparkle_el(x, y, 20.8 + .2 * k, 46, T)
    cue(sid, 20.4, 'Leyla hops with a thumbs-up; sparkles around the dressing bowl.')
    notes = notes_text(sid, 'SLIDE 4 — Sous (dressing): quiz first, then mixing.')
    return section(sid, 'Sous', out, notes)


# ---------------------------------------------------------------- slide 5
def slide_final():
    sid, T = 'final', DUR['final']
    out = background_wall()
    out += leyla(sid, T, arms={'idle': [(0, .6), (5.0, 9.2)], 'point': [(.6, 5.0)], 'thumb': [(9.2, None)]},
                 talk=[(9.6, 10.8)], hop=9.2)
    out += background_counter()
    # dressing bowl lifts, tilts and pours
    t0, d = .5, 4.9
    def pc(t):
        return 100 * (t - t0) / d
    kf('pour5', [(0, 'opacity:1;transform:translate(0px,0px) rotate(0deg);'),
                 (pc(1.2), 'transform:translate(450px,-330px) rotate(0deg);'),
                 (pc(2.0), 'transform:translate(905px,-236px) rotate(0deg);'),
                 (pc(2.4), 'transform:translate(905px,-236px) rotate(38deg);'),
                 (pc(4.1), 'transform:translate(905px,-236px) rotate(38deg);'),
                 (pc(4.6), 'opacity:1;transform:translate(905px,-236px) rotate(0deg);'),
                 (100, 'opacity:0;transform:translate(905px,-300px) rotate(0deg);')])
    out += dressing_bowl(style_extra='opacity:0;' + anim(A('pour5', d, t0, 'ease-in-out')))
    cue(sid, .5, 'The small dressing bowl lifts off the counter and glides over the salad bowl (0.5–2.0 s).')
    cue(sid, 2.0, 'It tilts and pours: a golden stream and drops fall on the salad (2.4–4.2 s); the bowl floats away by 5.4 s. SFX: pouring.')
    kf('stream5', [(0, 'opacity:1;transform:scaleY(0);'), (100 * 2.45 / T, 'opacity:1;transform:scaleY(0);'),
                   (100 * 2.75 / T, 'opacity:1;transform:scaleY(1);'), (100 * 4.0 / T, 'opacity:1;transform:scaleY(1);'),
                   (100 * 4.3 / T, 'opacity:0;transform:scaleY(1);'), (100, 'opacity:0;transform:scaleY(1);')])
    out += div(pin(1557, 502, 22, 140) + f'opacity:0;background:{OIL};border:3px solid {INK};border-radius:11px;box-sizing:border-box;'
               'transform-origin:50% 0%;' + anim(A('stream5', T, 0, 'linear')))
    dv, dfinal = vis(f'{sid}-drops', T, [(2.6, 4.2)], fade=.1)
    for k, x in enumerate((1530, 1590, 1560)):
        out += div(pin(x, 560, 22, 26) + f'opacity:{dfinal};' +
                   anim(dv, A('dropFall', .5, 2.6 + .17 * k, 'ease-in', it=4, fill='none')), drop())
    # bowl: gloss, toss, servers, zoom
    sv, sfinal = vis(f'{sid}-servers', T, [(5.0, 7.6)], fade=.2)
    servers_el = div(pin(110, -96, 180, 200) + f'opacity:{sfinal};' +
                     anim(sv, A('tossServers', .45, 5.2, 'ease-in-out', it=5, dirn='alternate', fill='none')), servers())
    out += bowl_group(sid, gloss_t=3.0, extra_inner=servers_el,
                      outer_anim=anim(A('zoom5', 1.2, 7.8, 'ease-in-out')),
                      outer_extra='transform:translate(-390px,-195px) scale(1.5);',
                      wob_anim=anim(A('wobble', 1.8, 5.3, 'ease-in-out', fill='none')),
                      mound_anim=anim(A('toss', 1.8, 5.3, 'ease-in-out', fill='none')))
    cue(sid, 3.0, 'Dressing gloss, sumac and pepper flecks appear on the salad.')
    cue(sid, 5.0, 'Wooden salad servers dip in; the salad tosses three times and the bowl wobbles (5.3–7.1 s). SFX: tossing.')
    cue(sid, 7.8, 'The finished salad zooms to the centre (×1.5, 1.2 s); eight sparkles twinkle around it.')
    for k, (x, y) in enumerate(((862, 372), (1494, 356), (1532, 566), (838, 610), (1186, 296), (1008, 754), (1420, 744), (1310, 326))):
        out += sparkle_el(x, y, 8.8 + .15 * k, 58 if k % 2 == 0 else 42, T)
    out += f'<h2 class="h" style="{pin(640, 40, 1180) + "text-align:center;color:#E2412F;" + anim(A("dropBounce", 1.1, 8.6))}">Çoban salatı hazırdır!</h2>'
    cue(sid, 8.6, 'Heading “Çoban salatı hazırdır!” drops in and bounces.')
    out += bubble(sid, 'Nuş olsun!', 9.4, w=420, h=120, size=48)
    cue(sid, 9.2, 'Leyla hops and gives a big thumbs-up.')
    # recap strip
    labels = ['İnqrediyentlər', 'Doğra', 'Sous', 'Qarışdır', 'Süfrəyə ver']
    strip = ''
    for i, lab in enumerate(labels):
        t = 11.9 + .5 * i
        badge = div('width:84px;height:84px;border-radius:42px;background:#FFFCF5;border:4px solid #7D7A2E;box-sizing:border-box;'
                    'display:flex;align-items:center;justify-content:center;', recap_icon(i, 58))
        strip += div('width:196px;display:flex;flex-direction:column;align-items:center;gap:4px;' + anim(A('popIn', .45, t)),
                     badge + p(lab, 'recap'))
        if i < 4:
            strip += div('width:40px;height:84px;display:flex;align-items:center;' + anim(A('fadeIn', .3, t + .25)), chevron(40))
    out += div(pin(560, 900, 1200, 128) + 'display:flex;align-items:flex-start;justify-content:center;gap:2px;padding-top:10px;'
               'box-sizing:border-box;background:#FFF6E6;border:4px solid #E9D5B3;border-radius:36px;' + anim(A('stripUp', .6, 11.4)),
               strip, cls='recapstrip')
    cue(sid, 11.4, 'Recap strip slides up at the bottom; icons pop in 0.5 s apart: İnqrediyentlər → Doğra → Sous → Qarışdır → '
                   'Süfrəyə ver (11.9–13.9 s). SFX: soft clicks.')
    cue(sid, 14.0, 'Hold the final scene with twinkling sparkles until 22 s; fade to cream at the very end of the video.')
    notes = notes_text(sid, 'SLIDE 5 — Final: pour, toss, serve, recap.')
    return section(sid, 'Final', out, notes, transition='fade')


# ---------------------------------------------------------------- css
BASE_CSS = """
section.slide { background:#FBF3E4; color:#3B2A20; font-family:'Nunito', 'Trebuchet MS', sans-serif; padding:0; overflow:hidden; }
.h { font-family:'Baloo 2', 'Trebuchet MS', sans-serif; font-weight:800; font-size:84px; line-height:1.05; color:#3B2A20; }
.title { font-family:'Baloo 2', 'Trebuchet MS', sans-serif; font-weight:800; font-size:160px; line-height:1.05; color:#E2412F;
  text-align:center; text-shadow:0 8px 0 #F2CDB0; }
.eyebrow { font-family:'Nunito', 'Trebuchet MS', sans-serif; font-weight:800; font-size:36px; line-height:1.1; color:#FFFCF5;
  background:#7D7A2E; padding:10px 32px 12px; border-radius:40px; }
.bubble { background:#FFFCF5; border:5px solid #4A3428; border-radius:44px; box-sizing:border-box; padding:20px 34px;
  display:flex; flex-direction:column; justify-content:center; align-items:flex-start; gap:8px; }
.say { font-family:'Nunito', 'Trebuchet MS', sans-serif; font-weight:800; font-size:42px; line-height:1.18; color:#3B2A20; }
.hot { color:#E2412F; }
.pill { font-family:'Nunito', 'Trebuchet MS', sans-serif; font-weight:900; font-size:24px; line-height:1.2; letter-spacing:2px;
  color:#FFFCF5; background:#7D7A2E; padding:4px 18px; border-radius:20px; }
.card { background:#FFFCF5; border:4px solid #E9D5B3; border-radius:30px; box-shadow:0 10px 0 #E9D5B3;
  padding:18px 12px 20px; display:flex; flex-direction:column; align-items:center; gap:8px; }
.cardname { font-family:'Nunito', 'Trebuchet MS', sans-serif; font-weight:900; font-size:32px; line-height:1.08; text-align:center; color:#3B2A20; }
.cardsub { font-family:'Nunito', 'Trebuchet MS', sans-serif; font-weight:700; font-size:25px; line-height:1.15; text-align:center; color:#5E5A1E; }
.qty { font-family:'Baloo 2', 'Trebuchet MS', sans-serif; font-weight:800; font-size:32px; line-height:1; color:#FFFCF5;
  background:#E2412F; border:4px solid #4A3428; border-radius:35px; box-sizing:border-box;
  display:flex; align-items:center; justify-content:center; }
.opt { background:#FFFCF5; border:5px solid #E9D5B3; border-radius:32px; box-shadow:0 10px 0 #E9D5B3;
  padding:28px 14px 22px; display:flex; flex-direction:column; align-items:center; gap:10px; }
.opt.ok { background:#2F8A43; border-color:#1F6B31; box-shadow:0 10px 0 #1F6B31; }
.optlabel { font-family:'Nunito', 'Trebuchet MS', sans-serif; font-weight:900; font-size:40px; line-height:1.08; text-align:center; color:#3B2A20; }
.opt.ok .optlabel { color:#FFFCF5; }
.letter { font-family:'Baloo 2', 'Trebuchet MS', sans-serif; font-weight:800; font-size:34px; line-height:1; color:#FFFCF5;
  background:#7D7A2E; border:4px solid #4A3428; border-radius:31px; box-sizing:border-box;
  display:flex; align-items:center; justify-content:center; }
.dogru { font-family:'Baloo 2', 'Trebuchet MS', sans-serif; font-weight:800; font-size:34px; line-height:1.2; color:#FFFCF5;
  background:#E2412F; border:4px solid #4A3428; border-radius:28px; box-sizing:border-box; text-align:center; padding:2px 0; }
.digit { font-family:'Baloo 2', 'Trebuchet MS', sans-serif; font-weight:800; font-size:88px; line-height:1; color:#3B2A20;
  display:flex; align-items:center; justify-content:center; }
.tagname { font-family:'Baloo 2', 'Trebuchet MS', sans-serif; font-weight:800; font-size:52px; line-height:1.15; color:#FFFCF5;
  background:#E2412F; padding:4px 30px 2px; border-radius:40px; }
.tagres { font-family:'Nunito', 'Trebuchet MS', sans-serif; font-weight:900; font-size:54px; line-height:1.1; color:#3B2A20; }
.qmark { font-family:'Baloo 2', 'Trebuchet MS', sans-serif; font-weight:800; font-size:76px; line-height:1; color:#7D7A2E; text-align:center; }
.itemlabel { font-family:'Nunito', 'Trebuchet MS', sans-serif; font-weight:900; font-size:25px; line-height:1.1; text-align:center;
  color:#3B2A20; background:#FFFCF5; border:3px solid #E9D5B3; border-radius:18px; padding:4px 10px; max-width:150px; }
.itemlabel.ok { color:#FFFCF5; background:#2F8A43; border-color:#1F6B31; }
.recap { font-family:'Nunito', 'Trebuchet MS', sans-serif; font-weight:900; font-size:25px; line-height:1.1; text-align:center; color:#3B2A20; }
"""

KEYFRAMES = """
@keyframes walkIn { from { transform:translateX(-640px); } to { transform:translateX(0px); } }
@keyframes walkBob { from { transform:translateY(0px); } to { transform:translateY(-16px); } }
@keyframes hop { 0% { transform:translateY(0px); } 30% { transform:translateY(-46px); } 55% { transform:translateY(0px); } 72% { transform:translateY(-14px); } 100% { transform:translateY(0px); } }
@keyframes blink { 0% { transform:scaleY(1); } 93% { transform:scaleY(1); } 96.5% { transform:scaleY(0.1); } 100% { transform:scaleY(1); } }
@keyframes talk { from { transform:scaleY(0.35); } to { transform:scaleY(1); } }
@keyframes wave { from { transform:rotate(-10deg); } to { transform:rotate(12deg); } }
@keyframes whiskWob { from { transform:rotate(-4deg); } to { transform:rotate(4deg); } }
@keyframes bubbleIn { 0% { opacity:0; transform:translate(-30px,24px) scale(0.5); } 65% { opacity:1; transform:translate(0px,0px) scale(1.05); } 100% { opacity:1; transform:translate(0px,0px) scale(1); } }
@keyframes popIn { 0% { opacity:0; transform:scale(0.4); } 60% { opacity:1; transform:scale(1.12); } 80% { opacity:1; transform:scale(0.96); } 100% { opacity:1; transform:scale(1); } }
@keyframes fadeIn { from { opacity:0; } to { opacity:1; } }
@keyframes fadeOut { from { opacity:1; } to { opacity:0; } }
@keyframes fadeUp { from { opacity:0; transform:translateY(30px); } to { opacity:1; transform:translateY(0px); } }
@keyframes slideDown { from { opacity:0; transform:translateY(-60px); } to { opacity:1; transform:translateY(0px); } }
@keyframes growX { from { transform:scaleX(0); } to { transform:scaleX(1); } }
@keyframes dropBounce { 0% { opacity:0; transform:translateY(-420px); } 15% { opacity:1; } 55% { opacity:1; transform:translateY(24px); } 70% { transform:translateY(-16px); } 85% { transform:translateY(6px); } 100% { opacity:1; transform:translateY(0px); } }
@keyframes dropIn { 0% { opacity:0; transform:translateY(-220px) scale(1,1); } 20% { opacity:1; } 60% { opacity:1; transform:translateY(0px) scale(1.12,0.86); } 80% { transform:translateY(-14px) scale(0.96,1.04); } 100% { opacity:1; transform:translateY(0px) scale(1,1); } }
@keyframes vegHop { 0% { transform:translateY(0px); } 40% { transform:translateY(-26px); } 70% { transform:translateY(0px); } 85% { transform:translateY(-6px); } 100% { transform:translateY(0px); } }
@keyframes flipIn { 0% { opacity:0; transform:scaleX(0); } 15% { opacity:1; } 70% { opacity:1; transform:scaleX(1.08); } 100% { opacity:1; transform:scaleX(1); } }
@keyframes cardOut { from { opacity:1; transform:translateY(0px) scale(1); } to { opacity:0; transform:translateY(40px) scale(0.8); } }
@keyframes fadeAway { from { opacity:1; transform:scale(1); } to { opacity:0; transform:scale(0.85); } }
@keyframes pulse { 0% { transform:scale(1); } 40% { transform:scale(1.1); } 100% { transform:scale(1); } }
@keyframes toGreen { from { background-color:#FFFCF5; border-color:#E9D5B3; box-shadow:0 10px 0 #E9D5B3; } to { background-color:#2F8A43; border-color:#1F6B31; box-shadow:0 10px 0 #1F6B31; } }
@keyframes toCream { from { color:#3B2A20; } to { color:#FFFCF5; } }
@keyframes labelGreen { from { background-color:#FFFCF5; color:#3B2A20; border-color:#E9D5B3; } to { background-color:#2F8A43; color:#FFFCF5; border-color:#1F6B31; } }
@keyframes dotOff { from { background-color:#FFFCF5; } to { background-color:#8E2419; } }
@keyframes tick { 0% { transform:scale(1); } 20% { transform:scale(1.1); } 100% { transform:scale(1); } }
@keyframes digitIn { from { opacity:0; transform:scale(1.8); } to { opacity:1; transform:scale(1); } }
@keyframes digitOut { from { opacity:1; transform:scale(1); } to { opacity:0; transform:scale(0.5); } }
@keyframes twinkle { from { transform:rotate(0deg) scale(0.7); } to { transform:rotate(20deg) scale(1.1); } }
@keyframes floatY { from { transform:translateY(0px); } to { transform:translateY(-12px); } }
@keyframes shakeNo { 0% { transform:rotate(0deg); } 20% { transform:rotate(-14deg); } 40% { transform:rotate(12deg); } 60% { transform:rotate(-10deg); } 80% { transform:rotate(8deg); } 100% { transform:rotate(0deg); } }
@keyframes vanish { from { opacity:1; transform:rotate(0deg) scale(1); } to { opacity:0; transform:rotate(25deg) scale(0.2); } }
@keyframes churn { from { transform:scaleX(1); } to { transform:scaleX(-1); } }
@keyframes knifeIn { from { opacity:0; transform:translateX(500px) rotate(20deg); } to { opacity:1; transform:translateX(0px) rotate(0deg); } }
@keyframes knifeOut { from { opacity:1; transform:translateX(0px) rotate(0deg); } to { opacity:0; transform:translateX(600px) rotate(-15deg); } }
@keyframes chop { from { transform:translateY(0px) rotate(0deg); } to { transform:translateY(62px) rotate(-4deg); } }
@keyframes shrinkOut { from { opacity:1; transform:scale(1); } to { opacity:0; transform:scale(0.6); } }
@keyframes toBowl { 0% { opacity:1; transform:translate(0px,0px) scale(1); } 50% { opacity:1; transform:translate(305px,-170px) scale(0.85); } 85% { opacity:1; transform:translate(560px,-140px) scale(0.6); } 100% { opacity:0; transform:translate(610px,-120px) scale(0.5); } }
@keyframes layerIn { from { opacity:0; transform:translateY(-30px); } to { opacity:1; transform:translateY(0px); } }
@keyframes dropFall { from { transform:translateY(0px); } to { transform:translateY(70px); } }
@keyframes tossServers { from { transform:rotate(-12deg); } to { transform:rotate(12deg); } }
@keyframes toss { 0% { transform:translateY(0px) rotate(0deg); } 15% { transform:translateY(-34px) rotate(-3deg); } 30% { transform:translateY(0px) rotate(0deg); } 47% { transform:translateY(-40px) rotate(3deg); } 64% { transform:translateY(0px) rotate(0deg); } 80% { transform:translateY(-26px) rotate(-2deg); } 100% { transform:translateY(0px) rotate(0deg); } }
@keyframes wobble { 0% { transform:rotate(0deg); } 20% { transform:rotate(-2.5deg); } 45% { transform:rotate(2.5deg); } 70% { transform:rotate(-1.5deg); } 100% { transform:rotate(0deg); } }
@keyframes zoom5 { from { transform:translate(0px,0px) scale(1); } to { transform:translate(-390px,-195px) scale(1.5); } }
@keyframes stripUp { from { opacity:0; transform:translateY(160px); } to { opacity:1; transform:translateY(0px); } }
"""


def build():
    slides = {
        'giris': slide_giris(),
        'inqrediyentler': slide_inqrediyentler(),
        'dograma': slide_dograma(),
        'sous': slide_sous(),
        'final': slide_final(),
    }
    os.makedirs(os.path.join(PROJ, 'slides'), exist_ok=True)
    for sid, s in slides.items():
        with open(os.path.join(PROJ, 'slides', f'{sid}.html'), 'w') as fh:
            fh.write(s)
    css = BASE_CSS + KEYFRAMES + '\n'.join(KF) + '\n'
    with open(os.path.join(PROJ, 'deck.css'), 'w') as fh:
        fh.write(css)
    deck_path = os.path.join(PROJ, 'deck.json')
    created = None
    if os.path.exists(deck_path):
        created = json.load(open(deck_path)).get('createdOnFiles')
    deck = {
        'v': 5,
        'createdOnFiles': created or {'v': 1, 'at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')},
        'lists': 'css',
        'format': {'v': 1, 'shared': ['project/deck.css']},
        'title': 'Çoban salatı — Aşpaz Leyla ilə',
        'order': ORDER,
        'cover': 'giris',
        'sections': {
            's1': {'description': 'Leyla introduces the dish and the vegetables.', 'start': 'giris'},
            's2': {'description': 'The five ingredients, then a quiz on the odd one out.', 'start': 'inqrediyentler'},
            's3': {'description': 'Chopping each vegetable, a knife-safety tip, and a quiz.', 'start': 'dograma'},
            's4': {'description': 'Dressing quiz, then whisking the dressing.', 'start': 'sous'},
            's5': {'description': 'Pour, toss, serve and recap.', 'start': 'final'},
        },
        'faces': {
            'baloo-2': {'family': 'Baloo 2', 'href': 'https://fonts.googleapis.com/css2?family=Baloo+2:wght@500..800&display=swap'},
            'nunito': {'family': 'Nunito', 'href': 'https://fonts.googleapis.com/css2?family=Nunito:wght@600..900&display=swap'},
        },
        'designSystems': [],
    }
    with open(deck_path, 'w') as fh:
        json.dump(deck, fh, ensure_ascii=False, indent=1)

    # local player used to render the video
    fonts = """
@font-face { font-family:'Baloo 2'; font-weight:400 800; src:url(fonts/baloo2-latin.woff2) format('woff2');
  unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD; }
@font-face { font-family:'Baloo 2'; font-weight:400 800; src:url(fonts/baloo2-ext.woff2) format('woff2');
  unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF; }
@font-face { font-family:'Nunito'; font-weight:200 1000; src:url(fonts/nunito-latin.woff2) format('woff2');
  unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD; }
@font-face { font-family:'Nunito'; font-weight:200 1000; src:url(fonts/nunito-ext.woff2) format('woff2');
  unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF; }
"""
    viewer = """
* { margin:0 }
body { font:32px/1.2 sans-serif; background:#222; }
body > section { width:1920px !important; height:1080px !important; overflow:hidden !important; box-sizing:border-box !important; position:relative; isolation:isolate; display:none; }
body > section.show { display:block; }
aside { display:none !important }
"""
    page = ('<!DOCTYPE html><html lang="az"><head><meta charset="utf-8"><title>render</title>'
            f'<style>{fonts}{viewer}</style><link rel="stylesheet" href="../project/deck.css"></head><body>'
            + ''.join(slides[s] for s in ORDER) +
            '<script>const id=new URLSearchParams(location.search).get("slide")||"giris";'
            'document.getElementById(id).classList.add("show");</script></body></html>')
    with open(os.path.join(HERE, 'render', 'player.html'), 'w') as fh:
        fh.write(page)

    # storyboard
    md = ['# Çoban salatı — storyboard and timing notes', '',
          'Five 16:9 slides (1920×1080), all on-screen text in Azerbaijani. Each slide plays its animation on arrival; '
          f'in the video, slides are joined with a {TRANSITION} s soft wipe to the left.', '']
    titles = {'giris': '1 — Giriş', 'inqrediyentler': '2 — İnqrediyentlər', 'dograma': '3 — Doğrama', 'sous': '4 — Sous', 'final': '5 — Final'}
    start = 0.0
    md.append('| # | Slide | Length | Starts in video at |')
    md.append('|---|---|---|---|')
    for i, sid in enumerate(ORDER):
        md.append(f'| {i + 1} | {titles[sid][4:]} | {DUR[sid]} s | {int(start // 60)}:{start % 60:04.1f} |')
        start += DUR[sid] - TRANSITION
    total = sum(DUR.values()) - TRANSITION * (len(ORDER) - 1)
    md += ['', f'Total video length: {int(total // 60)}:{total % 60:04.1f}.', '']
    for sid in ORDER:
        md += [f'## Slide {titles[sid]} ({DUR[sid]} s)', '', '| Time | What happens |', '|---|---|']
        for t, c in sorted(NOTES[sid], key=lambda x: x[0]):
            md.append(f'| {n(t)} s | {c} |')
        md.append('')
    with open(os.path.join(HERE, 'TIMING.md'), 'w') as fh:
        fh.write('\n'.join(md))
    print('built', {s: len(v) for s, v in slides.items()}, 'css', len(css))


if __name__ == '__main__':
    build()
