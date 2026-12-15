import json, os, sys, random
from lib import *

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
os.makedirs(OUT, exist_ok=True)
IC = json.load(open('icons.json'))
LU, BR = IC['lucide'], IC['brand']
GRID = json.load(open('grid.json'))       # contribution levels read from the user's screenshot: GRID[col][row], -1 = no cell
TIMES = {}
BASE = '.h{opacity:0}.fb{transform-box:fill-box;transform-origin:center}.fl{transform-box:fill-box;transform-origin:0 50%}'
CHIP = 'fill="%s" fill-opacity="0.10" stroke="%s" stroke-opacity="0.45"' % (SAND, SLATE)
V = 'v10'
NAME_FONT = "'Arial Black','Helvetica Neue',Arial,sans-serif"   # name only; everything else is the old monospace stack


def cl(*tr, extra=''):
    c = ' '.join(t.cls for t in tr)
    return ' class="%s"' % (c + (' ' + extra if extra else ''))


def finish(d, T, aria, marks):
    svg = d.render(T, aria)
    open('%s/%s.svg' % (OUT, d.name), 'w').write(svg)
    TIMES[d.name] = dict(T=T, **marks)
    print('%-14s T=%.3fs  %6.1f KB  tracks=%d  feathers=%d' % (d.name, T, len(svg) / 1024, len(d.tracks), len(d.feathers)))


def font_attr(fam): return fam.replace('"', "'")


# ---------------------------------------------------------------- header
def header():
    ARIA = ("Abdullah Alata. Full-stack and mobile developer, SE student at Taylor's University, based in Dubai "
            "and Kuala Lumpur. Open to freelance and graduate roles.")
    d = Doc('header-' + V, 860, 232, ARIA); d.css(BASE)
    rng = random.Random(11)
    make_feathers(d, rng, 8, x_range=(30, 830), scale=(1.3, 2.0), alpha=(0.16, 0.30), amp=(30, 60), drift=(-60, 60),
                  cyc=[1, 1.5], rot=(15, 30), spin=(-40, 40), m_choices=[1, 1, 2], span=110)
    L1 = Line(d, 40, 38, 13, [('abdullah@alata-9:~$ ', SLATE), ('whoami', CREAM)], 'mono')
    L2 = Line(d, 40, 172, 16, [("Full-stack & mobile developer · SE student @ Taylor's University", CREAM)], 'mono')
    L3a = Line(d, 64, 208, 13, [('Dubai · Kuala Lumpur', SLATE)], 'mono')
    bagx = 300
    LC = Line(d, bagx + 24, 208, 13, [('<<<<<<< ', SLATE), ('freelance', SAND), (' ======= ', SLATE),
                                      ('graduate roles', SAND), (' >>>>>>>', SLATE)], 'mono')
    L3b = Line(d, bagx + 24, 208, 13, [('open to freelance & graduate roles', SLATE)], 'mono')

    # name: Times New Roman bold, letters placed with measured advances, revealed under a scan line
    # cells are sized from DejaVu Sans Bold (as wide as Arial Black / Verdana Bold) and each glyph is centred in its cell,
    # so any heavy sans that the viewer's device substitutes sits evenly spaced without overlap
    from PIL import ImageFont
    DJ = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 1000)
    name, track_em = 'ABDULLAH ALATA', 0.12
    em = [0.6 for ch in name]                     # monospace: every glyph is 0.6 em wide
    total_em = sum(em) + track_em * (len(name) - 1)
    FS = min(84.0, 770 / total_em)
    X0, BASE_Y = 40, 126
    xs, c = [], 0.0
    for e in em:
        xs.append(X0 + (c + e / 2) * FS); c += e + track_em        # glyph centre
    width = total_em * FS
    xend = X0 + width

    t = L1.type(0)
    ts, D = t + 0.25, 1.3
    d.mark('x_boot_scan', ts + D * 0.45)
    letters = []
    NL = sum(1 for ch in name if ch != ' ')
    SLOT = D / NL                                      # letters appear strictly one after another, no overlap
    for ch, x in zip(name, xs):
        if ch == ' ': continue
        tr = d.track(opacity=0, transform='translateY(12px)')
        g = ts + SLOT * len(letters)
        tr.ramp(g, g + SLOT, ease='ease-out', opacity=1, transform='translateY(0px)')
        letters.append((ch, x, tr))
    t = ts + D + 0.4
    t2 = L2.type(t); d.mark('mid_typing', (t + t2) / 2); t = t2
    pin = d.track(opacity=0); pin.ramp(t, t + 0.15, opacity=1); t += 0.15
    t = L3a.type(t)
    bag = d.track(opacity=0); bag.ramp(t, t + 0.15, opacity=1); t += 0.15
    conf = d.track(opacity=0); conf.set(t, opacity=1)
    t = LC.type(t); d.mark('x_merge_conflict', t + 0.3); t += 0.7
    t = LC.erase(t); conf.set(t, opacity=0)
    t = L3b.type(t + 0.1)
    d.mark('typed_end', t); d.mark('hold_start', t)
    t += HOLD; d.mark('erase_start', t)
    t = L3b.erase(t); bag.ramp(t, t + 0.15, opacity=0); t += 0.15
    t = L3a.erase(t); pin.ramp(t, t + 0.15, opacity=0); t += 0.15
    t = L2.erase(t)
    ne0 = t
    ES = 0.05                                          # letters leave one at a time, right to left
    for k, (ch, x, tr) in enumerate(reversed(letters)):
        e = ne0 + ES * k
        tr.ramp(e, e + ES, opacity=0, transform='translateY(-6px)'); tr.finish(e + ES + 0.01)
    t = ne0 + ES * NL + 0.05
    t = L1.erase(t); d.mark('erase_end', t)
    T = t + PAUSE

    d.add(L1.svg())
    for ch, x, tr in letters:
        d.add(T_(x, BASE_Y, FS, SAND, ch, MONO, weight='bold', anchor='middle', extra=cl(tr)))
    d.add(L2.svg())
    d.add(lucide(40, 194, 0.6667, LU['map-pin'], cls=pin.cls))
    d.add(L3a.svg())
    d.add(lucide(bagx, 194, 0.6667, LU['briefcase'], cls=bag.cls))
    d.add(L3b.svg())
    d.add('<g%s>%s</g>' % (cl(conf, extra='h'), LC.svg()))
    finish(d, T, ARIA, d.marks)


# ---------------------------------------------------------------- about
def about():
    ARIA = ('About: git log style timeline. Open to freelance work and graduate software engineering roles; '
            "built a bilingual EN/AR site for Taylor's Arab Society; built an estimation and finance app for a UAE HVAC business; "
            'GigConnect capstone, a student gig marketplace with held payments; joined the iHackerdorm AI track hackathon; '
            "Software Engineering student at Taylor's University.")
    d = Doc('about-' + V, 860, 332, ARIA); d.css(BASE); d.css('.br{stroke-dasharray:210}')
    rng = random.Random(23)
    make_feathers(d, rng, 7, x_range=(-60, 700), scale=(0.9, 1.3), alpha=(0.16, 0.30), amp=(15, 30), drift=(120, 220),
                  cyc=[1, 2], rot=(20, 40), spin=(30, 70), m_choices=[2, 3], span=60)
    rows = [
     ('rocket', [('(HEAD -> main) ', SAND, 'bold'), ('open to freelance work and graduate software engineering roles', CREAM)]),
     ('globe', [('feat: ', SAND, 'bold'), ("shipped bilingual EN/AR site for Taylor's Arab Society (Vite, Firebase)", CREAM)]),
     ('wind', [('feat: ', SAND, 'bold'), ('built an estimation and finance app for a UAE HVAC business', CREAM)]),
     ('briefcase', [('feat: ', SAND, 'bold'), ('GigConnect capstone: student gig marketplace with held payments', CREAM)]),
     ('terminal', [('hack: ', SAND, 'bold'), ('joined the iHackerdorm AI track hackathon', CREAM)]),
     ('graduation-cap', [('init: ', SAND, 'bold'), ("Software Engineering student, Taylor's University", CREAM)]),
    ]
    CMD = Line(d, 127, 36, 13, [('git log --graph', SLATE)], 'mono')
    lines = [Line(d, 86, 89 + 42 * k, 13, segs, 'mono') for k, (_, segs) in enumerate(rows)]
    for L_ in [CMD] + lines: L_.T.init = L_.T.cur = {'transform': tx(L_.VW)}   # no typing here: covers stay parked, text fully shown
    tag = d.track(opacity=1)
    # 8 steps, strictly one after another: heading, branch rule, six rows (no overlap between steps)
    NB = 7
    blk = [d.track(opacity=0, transform='translateY(8px)') for _ in range(NB)]
    brl = d.track(opacity=0)                             # the vertical branch rule
    steps = [('b', 0), ('r', 0)] + [('b', k) for k in range(1, NB)]      # top to bottom
    IN_D = 3.0 / len(steps)                              # whole intro = 3.0 s
    EASE = 'cubic-bezier(.4,0,.2,1)'
    for n_, (kind, k) in enumerate(steps):
        a = n_ * IN_D
        if kind == 'b': blk[k].ramp(a, a + IN_D, ease=EASE, opacity=1, transform='translateY(0px)')
        else: brl.ramp(a, a + IN_D, ease=EASE, opacity=1)
    t = 3.0
    d.events.append((t, t, CMD))                         # idle blinking cursor after the command
    d.mark('mid_typing', t / 2); d.mark('typed_end', t); d.mark('hold_start', t)
    he = t + HOLD; d.mark('erase_start', he)
    a, low = t, True
    while a + 1 <= he + 1e-6:
        tag.ramp(a, a + 1, opacity=0.55 if low else 1); low = not low; a += 1
    tag.ramp(a, min(a + 0.3, he), opacity=1)
    # outro: bottom to top, one step after another; whole process = exactly 1.0 s
    OUT_D = 1.0 / len(steps)
    for n_, (kind, k) in enumerate(reversed(steps)):
        a = he + n_ * OUT_D
        if kind == 'b': blk[k].ramp(a, a + OUT_D, ease='ease-in', opacity=0)
        else: brl.ramp(a, a + OUT_D, ease='ease-in', opacity=0)
    FADE = 1.0
    for b_ in blk: b_.set(he + FADE + 0.05, transform='translateY(8px)')   # re-arm while invisible
    d.events.append((he + FADE, he + FADE, CMD))
    d.mark('erase_end', he + FADE)
    d.mark('x_fade_25pct', he + 0.25); d.mark('x_fade_50pct', he + 0.5); d.mark('x_fade_75pct', he + 0.75)
    d.mark('x_intro_50pct', 0.5)
    T = he + FADE + PAUSE

    d.add('<g%s>' % cl(blk[0], extra='h'))
    d.add(lucide(40, 21, 0.75, LU['user']))
    d.add(T_(68, 36, 15, SAND, 'about', MONO, weight='bold'))
    d.add(CMD.svg())
    d.add('</g>')
    d.add('<line%s x1="56" y1="84" x2="56" y2="294" stroke="%s" stroke-width="3" stroke-opacity="0.55"/>' % (cl(brl, extra='h'), SAND))
    for k, (ic, segs) in enumerate(rows):
        y = 70 + 42 * k
        d.add('<g%s><rect x="42" y="%d" width="28" height="28" rx="6" fill="%s"/>%s' % (
            cl(blk[k + 1], extra='h'), y, SAND, lucide(49, y + 7, 0.5833, LU[ic], color=NAVY)))
        d.add(lines[k].svg(tag_tracks={0: tag} if k == 0 else None))
        d.add('</g>')
    finish(d, T, ARIA, d.marks)


# ---------------------------------------------------------------- stack
LABELS = ['JavaScript', 'TypeScript', 'Python', 'Dart', 'React', 'Next.js', 'Flutter', 'Node.js', 'PostgreSQL',
          'Firebase', 'Docker', 'Actions', 'Vercel', 'Netlify', 'Render', 'AWS', 'Azure', 'Sentry']


def stack():
    ARIA = ('Tech stack, 18 tools: JavaScript, TypeScript, Python, Dart, React, Next.js, Flutter, Node.js, PostgreSQL, '
            'Firebase, Docker, GitHub Actions, Vercel, Netlify, Render, AWS, Azure, Sentry.')
    d = Doc('stack-' + V, 860, 270, ARIA); d.css(BASE)
    rng = random.Random(37)
    make_feathers(d, rng, 12, x_range=(20, 840), scale=(0.45, 0.7), alpha=(0.20, 0.34), amp=(6, 14), drift=(-20, 20),
                  cyc=[3, 4, 5], rot=(20, 40), spin=(0, 30), m_choices=[2, 3], span=40)
    NT = len(LABELS)
    CMD = Line(d, 127, 36, 13, [('ls ~/stack | wc -l', SLATE)], 'mono')
    ctr_x = 127 + CMD.W + 3 * 0.6 * 13
    t = CMD.type(0)
    L0 = t + 0.15
    SL = 0.36                                            # one tile per 0.36 s: pop 0.12, bar 0.18, tick 0.06, never overlapping
    tiles = []
    for i, lab in enumerate(LABELS):
        x, y = 44 + 88 * (i % 9), 62 if i < 9 else 162
        tiles.append((x, y, lab, L0 + SL * i))
    ticks = [ts + SL for *_, ts in tiles]
    wave0 = ticks[-1] + 0.2
    GS = 0.12                                            # glow wave: one tile at a time
    wave_end = wave0 + GS * NT
    d.mark('mid_typing', (L0 + ticks[-1]) / 2); d.mark('typed_end', wave_end); d.mark('hold_start', wave_end)
    he = wave_end + HOLD; d.mark('erase_start', he)
    d.mark('x_npm_wave', L0 + SL * 8 + 0.2); d.mark('x_glow_wave', wave0 + GS * 4 + 0.05)
    OD = 0.1                                             # outro: tiles leave one at a time, last to first
    out_end = he + OD * NT
    ctr = []
    for k in range(NT + 1):
        tr = d.track(opacity=0); ctr.append(tr)
        tr.set(t if k == 0 else ticks[k - 1], opacity=1)
        if k < NT: tr.set(ticks[k], opacity=0)
        else: tr.ramp(out_end, out_end + 0.1, opacity=0)
    parts = [CMD.svg()]
    for k, tr in enumerate(ctr):
        parts.append(T_(ctr_x, 36, 13, SAND, str(k), MONO, weight='bold', extra=cl(tr, extra='' if k == NT else 'h')))
    tile_svg = []
    for i, (x, y, lab, ts) in enumerate(tiles):
        tt = d.track(opacity=0, transform='translateY(8px)')
        tt.ramp(ts, ts + 0.12, ease='ease-out', opacity=1, transform='translateY(0px)')
        o0 = he + OD * (NT - 1 - i)
        tt.ramp(o0, o0 + OD, opacity=0, transform='translateY(0px)'); tt.finish(out_end + 0.05)
        bar = d.track(opacity=0, transform='scaleX(0)')
        bar.set(ts + 0.12, opacity=1); bar.ramp(ts + 0.12, ts + 0.30, transform='scaleX(1)')
        bar.ramp(ts + 0.30, ts + 0.36, opacity=0); bar.finish(ts + 0.38)
        tk = d.track(opacity=0); tk.ramp(ts + 0.30, ts + 0.36, opacity=1); tk.set(o0 + OD, opacity=0)
        gw = d.track(opacity=0); g0 = wave0 + GS * i
        gw.ramp(g0, g0 + GS / 2, opacity=1); gw.ramp(g0 + GS / 2, g0 + GS, opacity=0)
        icon = brand(x + 12, y + 12, 28 / 128 if lab in ('AWS', 'Azure') else 28 / 24, BR[lab])
        tile_svg.append(
            '<g%s><rect x="%d" y="%d" width="52" height="52" rx="8" fill="%s" fill-opacity="0.07" stroke="%s" stroke-opacity="0.45" stroke-width="1.5"/>%s%s'
            '<rect%s x="%d" y="%d" width="40" height="2" rx="1" fill="%s"/>'
            '<path%s d="M%s %sl2.4 2.4 4.6-5" fill="none" stroke="%s" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>'
            '<rect%s x="%d" y="%d" width="52" height="52" rx="8" fill="%s" fill-opacity="0.16" stroke="%s" stroke-width="1.5"/>' % (
                cl(tt), x, y, SAND, SLATE, icon, T_(x + 26, y + 72, 11, SLATE, lab, MONO, anchor='middle'),
                cl(bar, extra='h fl'), x + 6, y + 44, SAND, cl(tk), n(x + 37), n(y + 9), SAND,
                cl(gw, extra='h'), x, y, SAND, SAND))
    d.add(lucide(40, 21, 0.75, LU['layers']))
    d.add(T_(68, 36, 15, SAND, 'stack', MONO, weight='bold'))
    d.add(''.join(parts)); d.add(''.join(tile_svg))
    t = CMD.erase(out_end + 0.1)
    d.mark('erase_end', t)
    finish(d, t + PAUSE, ARIA, d.marks)


# ---------------------------------------------------------------- projects
def projects():
    ARIA = ('Featured projects: GigConnect, a team capstone marketplace for university students in Malaysia; an HVAC '
            "estimation app for a UAE company; tas-website, the bilingual site for Taylor's Arab Society. "
            'The build: passing dots are decorative.')
    d = Doc('projects-' + V, 860, 304, ARIA); d.css(BASE)
    rng = random.Random(53)
    make_feathers(d, rng, 4, x_range=(40, 820), scale=(1.7, 2.2), alpha=(0.14, 0.24), amp=(50, 90), drift=(-80, 80),
                  cyc=[1, 1.5], rot=(20, 35), spin=(-20, 20), m_choices=[1], span=120)
    CMD = Line(d, 154, 36, 13, [('gh repo list --featured', SLATE)], 'mono')
    cards = [
     ('handshake', 'GigConnect', ['Marketplace where university', 'students in Malaysia take', 'short-term and semester-long',
                                  'jobs. Payment is held by a', 'licensed gateway until the work', 'is approved.'],
      ['Capstone', 'Team', 'Marketplace']),
     ('wind', 'HVAC estimation app', ['Free internal estimation and', 'finance app for a UAE HVAC', 'company owner, for phone and',
                                      'desktop.'], ['Client work', 'Phone/desktop']),
     ('globe', 'tas-website', ['Official bilingual (EN/AR)', "website for Taylor's Arab", "Society, Taylor's University.",
                               'Prerendered, hosted on', 'Firebase.'], ['Vite', 'Firebase', 'EN/AR']),
    ]
    t = CMD.type(0)
    ins = [t + 0.15 + 0.6 * i for i in range(3)]
    last_in = ins[-1] + 0.45
    d.mark('mid_typing', (ins[0] + last_in) / 2); d.mark('typed_end', last_in); d.mark('hold_start', last_in)
    he = last_in + HOLD; d.mark('erase_start', he); d.mark('x_card_slide', ins[1] + 0.2)
    d.add(lucide(40, 21, 0.75, LU['git-branch']))
    d.add(T_(68, 36, 15, SAND, 'projects', MONO, weight='bold'))
    d.add(CMD.svg())
    for i, (ic, title, desc, chips) in enumerate(cards):
        X = 40 + 270 * i
        ct = d.track(opacity=0, transform='translateX(-36px)')
        ct.ramp(ins[i], ins[i] + 0.45, ease='cubic-bezier(.2,.8,.2,1)', opacity=1, transform='translateX(0px)')
        o0 = he + 0.35 * (2 - i)                         # cards leave one at a time, last to first
        ct.ramp(o0, o0 + 0.3, opacity=0, transform='translateX(36px)'); ct.finish(he + 1.05 + 0.05)
        ring = d.track(opacity=0, transform='scale(1)')
        p = last_in + 0.1 + 1.4 * i                      # idle pulses take turns: card 1, card 2, card 3, one at a time
        while p + 1.4 <= he + 1e-6:
            ring.set(p, opacity=0.6, transform='scale(1)'); ring.ramp(p, p + 1.4, opacity=0, transform='scale(2.8)'); p += 4.2
        ring.finish(he)
        s = '<g%s><rect x="%d" y="60" width="250" height="220" rx="8" fill="%s" fill-opacity="0.06" stroke="%s" stroke-opacity="0.45" stroke-width="1.5"/>' % (cl(ct), X, SAND, SLATE)
        s += '<rect x="%d" y="74" width="26" height="26" rx="6" fill="%s"/>%s' % (X + 14, SAND, lucide(X + 19, 79, 0.6667, LU[ic], color=NAVY))
        s += T_(X + 50, 92, 14, CREAM, title, MONO, weight='bold')
        for j, ln in enumerate(desc):
            s += T_(X + 16, 124 + 17 * j, 11, SLATE, ln, MONO)
        cx = X + 16
        for c in chips:
            w = 7 * len(c) + 14
            s += '<rect x="%d" y="220" width="%d" height="20" rx="3" %s/>%s' % (cx, w, CHIP, T_(cx + w / 2, 234, 10.5, SAND, c, MONO, anchor='middle')); cx += w + 8
        s += '<circle cx="%d" cy="261" r="3.5" fill="%s"/>' % (X + 20, SAND)
        s += '<circle%s cx="%d" cy="261" r="3.5" fill="none" stroke="%s" stroke-width="1.2"/>' % (cl(ring, extra='h fb'), X + 20, SAND)
        s += T_(X + 32, 265, 10.5, SLATE, 'build: passing', MONO) + '</g>'
        d.add(s)
    t = CMD.erase(he + 1.05 + 0.05)
    d.mark('erase_end', t)
    finish(d, t + PAUSE, ARIA, d.marks)


# ---------------------------------------------------------------- activity (new: from the user's contribution-graph screenshot)
HEAT_FILL = {0: (SLATE, 0.16), 1: (SAND, 0.38), 2: (SAND, 0.58), 3: (SAND, 0.82), 4: (SAND, 1.0)}
MONTHS = [('Dec', 0), ('Jan', 3), ('Feb', 7), ('Mar', 11), ('Apr', 16), ('May', 20), ('Jun', 25), ('Jul', 29),
          ('Aug', 33), ('Sep', 38), ('Oct', 42), ('Nov', 46), ('Dec', 51)]


def activity():
    ARIA = ('Activity snapshot from the GitHub profile: 253 contributions in the last year. Contributed to '
            'alata-9/GigConnect-team, alata-9/tas-website, alata-9/GigConnect and 6 other repositories. '
            'Activity split: 72% commits, 27% pull requests, 1% issues. Static snapshot, not live.')
    d = Doc('activity-' + V, 860, 322, ARIA); d.css(BASE)
    rng = random.Random(71)
    make_feathers(d, rng, 7, x_range=(30, 830), scale=(1.0, 1.5), alpha=(0.14, 0.26), amp=(20, 45), drift=(-40, 40),
                  cyc=[1], rot=(15, 30), spin=(-30, 30), m_choices=[1, 2], span=70)
    CMD = Line(d, 154, 36, 13, [('gh contributions --last-year', SLATE)], 'mono')
    CAP = Line(d, 134, 99, 15, [('contributions in the last year', CREAM)], 'mono')
    REP = Line(d, 40, 292, 12, [('Contributed to ', SLATE), ('alata-9/GigConnect-team', SAND, 'bold'), (', ', SLATE),
                                ('alata-9/tas-website', SAND, 'bold'), (', ', SLATE), ('alata-9/GigConnect', SAND, 'bold'),
                                (' and 6 other repositories', SLATE)], 'mono')
    GX, GY, PITCH, CELL = 70, 142, 9.5, 8.2
    t = CMD.type(0)
    # every step starts after the previous one has finished:
    # counter -> caption -> axis labels -> heat-map wipe -> radar axes -> radar shape -> dots -> radar labels -> repositories line
    c0 = t + 0.15
    vals = [round(253 * i / 11) for i in range(12)]
    ctr = []
    for i, v in enumerate(vals):
        tr = d.track(opacity=0); ctr.append(tr)
        a = c0 + i * 0.12
        tr.set(a, opacity=1)
        if i < 11: tr.set(a + 0.12, opacity=0)
    t = CAP.type(c0 + 11 * 0.12 + 0.2)
    lab_t = d.track(opacity=0); lab_t.ramp(t + 0.1, t + 0.4, opacity=1)
    ts = t + 0.5                                         # heat-map wipe start
    SW = 0.045                                           # one column per 0.045 s
    sweep = SW * 53
    d.mark('x_heat_sweep', ts + sweep * 0.5)
    rs = ts + sweep + 0.1                                # radar start
    AX = 0.15
    p0 = rs + 4 * AX
    d.mark('x_radar_draw', rs + 0.3)
    t = REP.type(p0 + 0.5 + 0.2 + 0.2 + 0.1)
    d.mark('mid_typing', ts + sweep * 0.5)
    end = t
    d.mark('typed_end', end); d.mark('hold_start', end)
    he = end + HOLD; d.mark('erase_start', he)
    # outro (bottom to top / right to left, one step after another): repos line, radar labels, dots, shape, axes, heat map, axis labels, counter, caption, command
    t_rep = REP.erase(he)
    rl = d.track(opacity=0); rl.ramp(p0 + 0.7, p0 + 0.9, opacity=1); rl.ramp(t_rep, t_rep + 0.2, opacity=0)
    dots = d.track(opacity=0, transform='scale(0)')
    dots.ramp(p0 + 0.5, p0 + 0.7, ease='ease-out', opacity=1, transform='scale(1)')
    dots.ramp(t_rep + 0.2, t_rep + 0.4, opacity=0, transform='scale(0)'); dots.finish(t_rep + 0.45)
    poly_out = t_rep + 0.4
    ax_out = poly_out + 0.4
    heat_out = ax_out + 4 * 0.1
    OW = 0.02
    heat_end = heat_out + OW * 53
    lab_out = heat_end
    cnt_out = lab_out + 0.2

    cols_svg, act_svg = [], []
    for c in range(53):
        g = ts + SW * c
        go = heat_out + OW * (52 - c)
        cells = []
        for r in range(7):
            lv = GRID[c][r]
            if lv == -1: continue
            x, y = GX + c * PITCH, GY + r * PITCH
            if lv == 0:
                f, o = HEAT_FILL[0]
                cells.append('<rect x="%s" y="%s" width="%s" height="%s" rx="1.6" fill="%s" fill-opacity="%s"/>' % (n(x), n(y), CELL, CELL, f, o))
            else:
                f, o = HEAT_FILL[lv]
                pt = d.track(opacity=0, transform='scale(0.2)')
                pt.ramp(g, g + SW, ease='ease-out', opacity=1, transform='scale(1)')
                pt.ramp(go, go + OW, opacity=0); pt.finish(heat_end + 0.05)
                act_svg.append('<rect%s x="%s" y="%s" width="%s" height="%s" rx="1.6" fill="%s" fill-opacity="%s"/>' % (
                    cl(pt, extra='fb'), n(x), n(y), CELL, CELL, f, o))
        ct = d.track(opacity=0); ct.ramp(g, g + SW, opacity=1); ct.ramp(go, go + OW, opacity=0); ct.finish(heat_end + 0.05)
        cols_svg.append('<g%s>%s</g>' % (cl(ct), ''.join(cells)))
    lab_t.ramp(lab_out, lab_out + 0.2, opacity=0); lab_t.finish(lab_out + 0.25)
    months = ''.join(T_(GX + c * PITCH, 134, 9, SLATE, m, MONO) for m, c in MONTHS)
    days = ''.join(T_(40, GY + r * PITCH + 7.4, 9, SLATE, nm, MONO) for nm, r in (('Mon', 1), ('Wed', 3), ('Fri', 5)))
    legend = T_(481, 240, 9, SLATE, 'Less', MONO, anchor='end') + ''.join(
        '<rect x="%s" y="231" width="%s" height="%s" rx="1.6" fill="%s" fill-opacity="%s"/>' % (n(486 + 11.5 * i), CELL, CELL, *HEAT_FILL[i]) for i in range(5)) \
        + T_(547, 240, 9, SLATE, 'More', MONO)
    # radar (Code review top, Issues right, Pull requests bottom, Commits left; 0% / 1% / 27% / 72%)
    CX, CY, K = 716, 178, 0.78
    pts = [(CX - 72 * K, CY), (CX, CY), (CX + 1 * K, CY), (CX, CY + 27 * K)]
    ax = []
    for i, (x2, y2) in enumerate([(CX, CY - 66), (CX + 66, CY), (CX, CY + 66), (CX - 66, CY)]):
        L = 66
        tr = d.track(**{'stroke-dashoffset': str(L)})
        a = rs + AX * i
        tr.ramp(a, a + AX, **{'stroke-dashoffset': '0'})
        b = ax_out + 0.1 * (3 - i)
        tr.ramp(b, b + 0.1, **{'stroke-dashoffset': str(L)}); tr.finish(heat_out)
        ax.append('<line%s x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-opacity="0.55" stroke-width="1.2" style="stroke-dasharray:%d"/>' % (
            cl(tr, extra='ax'), CX, CY, x2, y2, SAND, L))
    poly = d.track(opacity=1, transform='scale(0)')
    poly.ramp(p0, p0 + 0.5, ease='cubic-bezier(.2,.8,.2,1)', transform='scale(1)')
    a, low = end, True                                   # idle pulse (single element), only once everything is in place
    while a + 1 <= he + 1e-6:
        poly.ramp(a, a + 1, opacity=0.55 if low else 1); low = not low; a += 1
    poly.ramp(a, min(a + 0.3, he), opacity=1)
    poly.ramp(poly_out, poly_out + 0.4, transform='scale(0)'); poly.finish(poly_out + 0.45)
    radar_labels = (
        T_(CX, CY - 78, 10, SLATE, 'Code review', MONO, anchor='middle') +
        T_(CX - 74, CY - 2, 11, SAND, '72%', MONO, anchor='end', weight='bold') + T_(CX - 74, CY + 11, 10, SLATE, 'Commits', MONO, anchor='end') +
        T_(CX + 74, CY - 2, 11, SAND, '1%', MONO, weight='bold') + T_(CX + 74, CY + 11, 10, SLATE, 'Issues', MONO) +
        T_(CX, CY + 80, 11, SAND, '27%', MONO, anchor='middle', weight='bold') + T_(CX, CY + 93, 10, SLATE, 'Pull requests', MONO, anchor='middle'))
    polysvg = '<polygon%s style="transform-origin:%spx %spx" points="%s" fill="%s" fill-opacity="0.5" stroke="%s" stroke-width="1.6" stroke-linejoin="round"/>' % (
        cl(poly), CX, CY, ' '.join('%s,%s' % (n(x), n(y)) for x, y in [pts[0], pts[1], pts[2], pts[3]]), SAND, SAND)
    dotsvg = '<g%s style="transform-origin:%spx %spx">%s</g>' % (cl(dots), CX, CY, ''.join(
        '<circle cx="%s" cy="%s" r="2.8" fill="%s"/>' % (n(x), n(y), SAND) for x, y in (pts[0], pts[2], pts[3])))
    ctr[11].ramp(cnt_out, cnt_out + 0.1, opacity=0)
    t = CAP.erase(cnt_out + 0.1)
    t = CMD.erase(t); d.mark('erase_end', t)
    T = t + PAUSE

    d.add(lucide(40, 21, 0.75, LU['activity']))
    d.add(T_(68, 36, 15, SAND, 'activity', MONO, weight='bold'))
    d.add(CMD.svg())
    for i, tr in enumerate(ctr):
        d.add(T_(40, 102, 40, SAND, str(vals[i]), MONO, weight='bold', extra=cl(tr, extra='' if i == 11 else 'h')))
    d.add(CAP.svg())
    d.add('<g>%s%s</g>' % (''.join(cols_svg), ''.join(act_svg)))
    d.add('<g%s>%s%s%s</g>' % (cl(lab_t, extra=''), months, days, legend))
    d.add('<line x1="598" y1="62" x2="598" y2="262" stroke="%s" stroke-opacity="0.3"/>' % SLATE)
    d.add(''.join(ax)); d.add(polysvg); d.add(dotsvg)
    d.add('<g%s>%s</g>' % (cl(rl), radar_labels))
    d.add(REP.svg())
    d.add(T_(820, 312, 9, SLATE, 'static snapshot of the GitHub contribution graph, not live', MONO, anchor='end', extra=' fill-opacity="0.8"'))
    finish(d, T, ARIA, d.marks)


# ---------------------------------------------------------------- footer
def footer():
    ARIA = 'Footer: git push origin main, then a short note: open to freelance work and graduate roles. Decorative pipeline strip: build, test, deploy.'
    d = Doc('footer-' + V, 860, 140, ARIA); d.css(BASE)
    rng = random.Random(89)
    make_feathers(d, rng, 6, x_range=(30, 830), scale=(0.8, 1.2), alpha=(0.18, 0.32), amp=(20, 40), drift=(-30, 30),
                  cyc=[1, 2], rot=(30, 50), spin=(180, 360), m_choices=[2, 3], span=50)
    L1 = Line(d, 70, 40, 14, [('$ ', SLATE), ('git push', SAND, 'bold'), (' origin main', CREAM)], 'mono')
    L2 = Line(d, 40, 66, 12, [('Writing objects:', SLATE)], 'mono')
    cx = 40 + L2.W + 0.6 * 12
    L2b = Line(d, cx + 4 * 0.6 * 12, 66, 12, [(', done.', CREAM)], 'mono')
    L3 = Line(d, 40, 116, 12, [('# open to freelance work and graduate roles', SLATE)], 'mono')
    t = L1.type(0) + 0.1
    t = L2.type(t) + 0.1
    P0, P1 = t, t + 1.5
    d.mark('mid_typing', (P0 + P1) / 2)
    bar = d.track(transform='scaleX(0)'); bar.ramp(P0, P1, ease='steps(10,end)', transform='scaleX(1)')
    ctr = []
    for k in range(11):
        tr = d.track(opacity=0); ctr.append(tr)
        tr.set(P0 + 0.15 * k, opacity=1)
        if k < 10: tr.set(P0 + 0.15 * (k + 1), opacity=0)
    t = L2b.type(P1 + 0.1) + 0.2
    t = L3.type(t) + 0.3
    strip = d.track(opacity=0); strip.ramp(t, t + 0.3, opacity=1)
    st, ts = [], t + 0.35
    for i, nm in enumerate(['build', 'test', 'deploy']):
        a, b = ts + 0.8 * i, ts + 0.8 * (i + 1)
        lit = d.track(opacity=0); lit.ramp(b - 0.15, b, opacity=1)
        spin = d.track(opacity=0); spin.set(a, opacity=1); spin.set(b - 0.15, opacity=0)
        rot = d.track(transform='rotate(0deg)'); rot.ramp(a, b - 0.15, ease='steps(8,end)', transform='rotate(360deg)'); rot.finish(b - 0.14)
        st.append((nm, lit, spin, rot))
    end_ci = ts + 0.8 * 3
    d.mark('typed_end', end_ci); d.mark('hold_start', end_ci); d.mark('x_ci_spinner', ts + 0.8 + 0.4)
    he = end_ci + HOLD; d.mark('erase_start', he)
    strip.ramp(he, he + 0.3, opacity=0)
    for _, lit, spin, rot in st: lit.finish(he + 0.35)
    t = L3.erase(he + 0.35)
    t = L2b.erase(t)
    bar.ramp(t, t + 0.2, transform='scaleX(0)'); ctr[10].set(t, opacity=0); t += 0.2
    t = L2.erase(t)
    t = L1.erase(t); d.mark('erase_end', t)
    T = t + PAUSE

    d.add(lucide(40, 24, 0.8333, LU['terminal']))
    d.add(L1.svg()); d.add(L2.svg())
    for k, tr in enumerate(ctr):
        d.add(T_(cx, 66, 12, SAND, '%d%%' % (k * 10), MONO, weight='bold', extra=cl(tr, extra='' if k == 10 else 'h')))
    d.add(L2b.svg())
    d.add('<rect x="40" y="76" width="780" height="8" rx="2" fill="%s" fill-opacity="0.12"/>' % SAND)
    d.add('<rect%s x="40" y="76" width="780" height="8" rx="2" fill="%s"/>' % (cl(bar, extra='fl'), SAND))
    d.add(L3.svg())
    s = '<g%s>%s' % (cl(strip), T_(440, 97, 9.5, SLATE, 'pipeline (decorative)', MONO))
    for i, (nm, lit, spin, rot) in enumerate(st):
        x = 440 + 130 * i
        s += '<rect x="%d" y="102" width="100" height="24" rx="5" fill="%s" fill-opacity="0.06" stroke="%s" stroke-opacity="0.5"/>' % (x, SAND, SLATE)
        s += T_(x + 32, 118, 11, SLATE, nm, MONO)
        s += '<g%s><rect x="%d" y="102" width="100" height="24" rx="5" fill="%s"/>%s' % (cl(lit), x, SAND, T_(x + 32, 118, 11, NAVY, nm, MONO, weight='bold'))
        s += '<path d="M%d 114l3 3 5.5-6" fill="none" stroke="%s" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g>' % (x + 11, NAVY)
        s += '<g%s><g%s>%s</g></g>' % (cl(spin, extra='h'), cl(rot, extra='fb'),
              ''.join('<line x1="%s" y1="107.5" x2="%s" y2="110.5" stroke="%s" stroke-width="1.6" stroke-linecap="round" stroke-opacity="%s" transform="rotate(%d %d 114)"/>' % (
                  x + 16, x + 16, SAND, n(0.25 + 0.75 * j / 7), j * 45, x + 16) for j in range(8)))
        if i < 2:
            s += '<path d="M%d 114h12m-4-4 4 4-4 4" fill="none" stroke="%s" stroke-opacity="0.7" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>' % (x + 108, SLATE)
    d.add(s + '</g>')
    finish(d, T, ARIA, d.marks)


for f in (header, about, stack, projects, activity, footer):
    f()
json.dump(TIMES, open('%s/times.json' % OUT, 'w'), indent=1)
