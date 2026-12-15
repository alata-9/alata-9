import json, os, sys
from lib import *

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
os.makedirs(OUT, exist_ok=True)
IC = json.load(open('icons.json'))
LU, BR = IC['lucide'], IC['brand']
TIMES = {}
BASE = '.h{opacity:0}.fb{transform-box:fill-box;transform-origin:center}.fl{transform-box:fill-box;transform-origin:0 50%}'
FP = {'chip_fill': 'fill="%s" fill-opacity="0.10" stroke="%s" stroke-opacity="0.45"' % (SAND, SLATE)}


def cl(*tr, extra=''):
    c = ' '.join(t.cls for t in tr)
    return ' class="%s"' % (c + (' ' + extra if extra else ''))


def finish(d, T, aria, marks):
    svg = d.render(T, aria)
    open('%s/%s.svg' % (OUT, d.name), 'w').write(svg)
    TIMES[d.name] = dict(T=T, **marks)
    print('%-12s T=%.3fs  %6.1f KB  tracks=%d' % (d.name, T, len(svg) / 1024, len(d.tracks)))


# ---------------------------------------------------------------- header
GL = {
 'A': ['01110', '10001', '10001', '11111', '10001', '10001', '10001'],
 'B': ['11110', '10001', '10001', '11110', '10001', '10001', '11110'],
 'D': ['11110', '10001', '10001', '10001', '10001', '10001', '11110'],
 'U': ['10001'] * 6 + ['01110'],
 'L': ['10000'] * 6 + ['11111'],
 'H': ['10001'] * 3 + ['11111'] + ['10001'] * 3,
 'T': ['11111'] + ['00100'] * 6,
}


def header():
    ARIA = ("Abdullah Alata. Full-stack and mobile developer, SE student at Taylor's University, based in Dubai "
            "and Kuala Lumpur. Open to freelance and graduate roles.")
    d = Doc('header-v3', 860, 224, ARIA); d.css(BASE)
    L1 = Line(d, 40, 38, 13, [('abdullah@alata-9:~$ ', SLATE), ('whoami', CREAM)])
    L2 = Line(d, 40, 158, 16, [("Full-stack & mobile developer · SE student @ Taylor's University", CREAM)])
    L3a = Line(d, 64, 196, 13, [('Dubai · Kuala Lumpur', SLATE)])
    LC = Line(d, 324, 196, 13, [('<<<<<<< ', SLATE), ('freelance', SAND), (' ======= ', SLATE),
                                ('graduate roles', SAND), (' >>>>>>>', SLATE)])
    L3b = Line(d, 324, 196, 13, [('open to freelance & graduate roles', SLATE)])

    # pixel name: 5x7 LED matrix, column groups
    name = 'ABDULLAH ALATA'
    cols, c = {}, 0
    for ch in name:
        if ch == ' ':
            c += 2; continue          # word gap = 1 normal gap + 2
        for x in range(5):
            for r in range(7):
                if GL[ch][r][x] == '1':
                    cols.setdefault(c + x, []).append(r)
        c += 6
    ncols = c - 1
    P, X0, Y0, CELL = 9.75, 40, 60, 8.5
    xend = X0 + ncols * P

    t = L1.type(0)
    ts, D = t + 0.25, 1.3
    d.mark('x_boot_scan', ts + D * 0.45)
    # flicker group + columns
    flk = d.track(opacity=1)
    colparts, coltracks = [], {}
    for cx in sorted(cols):
        tr = d.track(opacity=0); coltracks[cx] = tr
        g = ts + D * cx / ncols
        tr.ramp(g, g + 0.12, opacity=1)
        rects = ''.join('<rect x="%s" y="%s" width="%s" height="%s" rx="1.5" fill="%s" fill-opacity="%s"/>' % (
            n(X0 + cx * P), n(Y0 + r * P), CELL, CELL, SAND, n(1 - 0.07 * r)) for r in cols[cx])
        colparts.append('<g%s>%s</g>' % (cl(tr), rects))
    scan = d.track(opacity=0, transform=tx(X0))
    scan.set(ts, opacity=1); scan.ramp(ts, ts + D, transform=tx(xend))
    scan.set(ts + D + 0.05, opacity=0); scan.finish(ts + D + 0.1)
    tf = ts + D + 0.1
    for a in (tf, tf + 0.5):
        flk.ramp(a, a + 0.1, opacity=0.5); flk.ramp(a + 0.1, a + 0.2, opacity=1)
    t = tf + 0.7 + 0.15
    t2 = L2.type(t); d.mark('mid_typing', (t + t2) / 2); t = t2
    pin = d.track(opacity=0); pin.set(t, opacity=1)
    t = L3a.type(t)
    bag = d.track(opacity=0); bag.set(t, opacity=1)
    conf = d.track(opacity=0); conf.set(t, opacity=1)
    t = LC.type(t); d.mark('x_merge_conflict', t + 0.3); t += 0.7
    t = LC.erase(t); conf.set(t, opacity=0)
    t = L3b.type(t + 0.1)
    d.mark('typed_end', t); d.mark('hold_start', t)
    t += HOLD; d.mark('erase_start', t)
    t = L3b.erase(t); bag.set(t, opacity=0)
    t = L3a.erase(t); pin.set(t, opacity=0)
    t = L2.erase(t)
    ne0 = t
    for cx, tr in coltracks.items():
        e = ne0 + 0.6 * (1 - cx / ncols); tr.ramp(e, e + 0.1, opacity=0)
    t = ne0 + 0.7 + 0.05
    t = L1.erase(t)
    d.mark('erase_end', t)
    T = t + PAUSE

    d.add(L1.svg())
    d.add('<g%s>%s</g>' % (cl(flk), ''.join(colparts)))
    d.add('<g%s><rect x="-14" y="%s" width="14" height="%s" fill="%s" fill-opacity="0.10"/>'
          '<rect x="0" y="%s" width="1.5" height="%s" fill="%s" fill-opacity="0.85"/></g>' % (
              cl(scan, extra='h'), Y0 - 6, 7 * P + 6, SAND, Y0 - 6, 7 * P + 6, SAND))
    d.add(L2.svg())
    d.add(lucide(40, 183, 0.6667, LU['map-pin'], cls=pin.cls))
    d.add(L3a.svg())
    d.add(lucide(300, 183, 0.6667, LU['briefcase'], cls=bag.cls))
    d.add(L3b.svg())
    d.add('<g%s>%s</g>' % (cl(conf, extra='h'), LC.svg()))
    finish(d, T, ARIA, d.marks)


# ---------------------------------------------------------------- about
def about():
    ARIA = ('About: git log style timeline. Open to freelance work and graduate software engineering roles; '
            "built a bilingual EN/AR site for Taylor's Arab Society; built an estimation and finance app for a UAE HVAC business; "
            'GigConnect capstone, a student gig marketplace with held payments; joined the iHackerdorm AI track hackathon; '
            "Software Engineering student at Taylor's University.")
    d = Doc('about-v3', 860, 332, ARIA); d.css(BASE)
    d.css('.br{stroke-dasharray:210}')
    rows = [
     ('rocket', [('(HEAD -> main) ', SAND, 'bold'), ('open to freelance work and graduate software engineering roles', CREAM)]),
     ('globe', [('feat: ', SAND, 'bold'), ("shipped bilingual EN/AR site for Taylor's Arab Society (Vite, Firebase)", CREAM)]),
     ('wind', [('feat: ', SAND, 'bold'), ('built an estimation and finance app for a UAE HVAC business', CREAM)]),
     ('briefcase', [('feat: ', SAND, 'bold'), ('GigConnect capstone: student gig marketplace with held payments', CREAM)]),
     ('terminal', [('hack: ', SAND, 'bold'), ('joined the iHackerdorm AI track hackathon', CREAM)]),
     ('graduation-cap', [('init: ', SAND, 'bold'), ("Software Engineering student, Taylor's University", CREAM)]),
    ]
    CMD = Line(d, 127, 36, 13, [('git log --graph', SLATE)])
    lines = [Line(d, 86, 89 + 42 * k, 13, segs) for k, (_, segs) in enumerate(rows)]
    tag = d.track(opacity=1)
    lt = d.track(**{'stroke-dashoffset': '210'})
    nodes = [d.track(opacity=0, transform='scale(0.3)') for _ in rows]

    t = CMD.type(0) + 0.2
    tag_from = None
    for k, L in enumerate(lines):
        if k > 0:
            lt.ramp(t, t + 0.2, **{'stroke-dashoffset': str(210 - 42 * k)}); t += 0.2
        if k == 3: d.mark('x_branch_draw', t - 0.1)
        nodes[k].ramp(t, t + 0.12, ease='ease-out', opacity=1, transform='scale(1.15)')
        nodes[k].ramp(t + 0.12, t + 0.22, transform='scale(1)'); t += 0.22
        t = L.type(t)
        if k == 0: tag_from = t
        t += 0.1
    t -= 0.1
    d.mark('mid_typing', t / 2); d.mark('typed_end', t); d.mark('hold_start', t)
    he = t + HOLD; d.mark('erase_start', he)
    a = tag_from                                   # soft pulse on the HEAD tag while it is on screen
    low = True
    while a + 1 <= he + 1e-6:
        tag.ramp(a, a + 1, opacity=0.55 if low else 1); low = not low; a += 1
    tag.ramp(a, a + 0.3, opacity=1)
    t = he
    for k in range(5, -1, -1):
        t = lines[k].erase(t)
        nodes[k].ramp(t, t + 0.15, opacity=0, transform='scale(0.3)')
        if k > 0: lt.ramp(t, t + 0.15, **{'stroke-dashoffset': str(210 - 42 * (k - 1))})
        else: lt.ramp(t, t + 0.15, **{'stroke-dashoffset': '210'})
        t += 0.15
    t = CMD.erase(t); d.mark('erase_end', t)
    T = t + PAUSE

    d.add(lucide(40, 21, 0.75, LU['user']))
    d.add('<text x="68" y="36" font-size="15" font-weight="700" fill="%s">about</text>' % SAND)
    d.add(CMD.svg())
    d.add('<line class="br%s" x1="56" y1="84" x2="56" y2="294" stroke="%s" stroke-width="3" stroke-opacity="0.55" style="stroke-dasharray:210"/>'
          % (' ' + lt.cls, SAND))
    for k, (ic, segs) in enumerate(rows):
        y = 70 + 42 * k
        d.add('<g%s><rect x="42" y="%d" width="28" height="28" rx="6" fill="%s"/>%s</g>' % (
            cl(nodes[k], extra='fb'), y, SAND, lucide(49, y + 7, 0.5833, LU[ic], color=NAVY)))
        d.add(lines[k].svg(tag_tracks={0: tag} if k == 0 else None))
    finish(d, T, ARIA, d.marks)


# ---------------------------------------------------------------- stack
LABELS = ['JavaScript', 'TypeScript', 'Python', 'Dart', 'React', 'Next.js', 'Flutter', 'Node.js', 'PostgreSQL',
          'Firebase', 'Docker', 'Actions', 'Vercel', 'Netlify', 'Render', 'AWS', 'Azure']


def stack():
    ARIA = ('Tech stack, 17 tools: JavaScript, TypeScript, Python, Dart, React, Next.js, Flutter, Node.js, PostgreSQL, '
            'Firebase, Docker, GitHub Actions, Vercel, Netlify, Render, AWS, Azure.')
    d = Doc('stack-v3', 860, 270, ARIA); d.css(BASE)
    CMD = Line(d, 127, 36, 13, [('ls ~/stack | wc -l', SLATE)])
    t = CMD.type(0)
    L0 = t + 0.15
    tiles = []
    for i, lab in enumerate(LABELS):
        x, y = 44 + 88 * (i % 9), 62 if i < 9 else 162
        tiles.append((x, y, lab, L0 + 0.13 * i))
    ticks = [ts + 0.5 for *_, ts in tiles]
    wave0 = ticks[-1] + 0.35
    wave_end = wave0 + 8 * 0.16 + 0.7
    d.mark('mid_typing', (L0 + ticks[-1]) / 2); d.mark('typed_end', wave_end); d.mark('hold_start', wave_end)
    he = wave_end + HOLD; d.mark('erase_start', he)
    d.mark('x_npm_wave', L0 + 0.13 * 8 + 0.3); d.mark('x_glow_wave', wave0 + 0.16 * 4 + 0.25)
    # counter 0..17
    ctr = []
    for k in range(18):
        tr = d.track(opacity=0); ctr.append(tr)
        on = t if k == 0 else ticks[k - 1]
        off = ticks[k] if k < 17 else he
        tr.set(on, opacity=1); tr.set(off, opacity=0)
    parts = [CMD.svg()]
    for k, tr in enumerate(ctr):
        extra = '' if k == 17 else 'h'
        parts.append('<text%s x="%s" y="36" font-size="13" font-weight="700" fill="%s">%d</text>' % (
            cl(tr, extra=extra), n(127 + 21 * 7.8), SAND, k))
    tile_svg = []
    for i, (x, y, lab, ts) in enumerate(tiles):
        tt = d.track(opacity=0, transform='translateY(8px)')
        tt.ramp(ts, ts + 0.22, ease='ease-out', opacity=1, transform='translateY(0px)')
        tt.ramp(he, he + 0.3, opacity=0, transform='translateY(0px)'); tt.finish(he + 0.3)
        bar = d.track(opacity=0, transform='scaleX(0)')
        bar.set(ts + 0.1, opacity=1); bar.ramp(ts + 0.1, ts + 0.5, transform='scaleX(1)')
        bar.ramp(ts + 0.5, ts + 0.6, opacity=0); bar.finish(ts + 0.7)
        tk = d.track(opacity=0); tk.ramp(ts + 0.5, ts + 0.6, opacity=1); tk.set(he + 0.3, opacity=0)
        gw = d.track(opacity=0); g0 = wave0 + 0.16 * (i % 9)
        gw.ramp(g0, g0 + 0.3, opacity=1); gw.ramp(g0 + 0.3, g0 + 0.7, opacity=0)
        icon = brand(x + 12, y + 12, 28 / 128 if lab in ('AWS', 'Azure') else 28 / 24, BR[lab])   # Devicon: 128-unit viewBox
        tile_svg.append(
            '<g%s><rect x="%d" y="%d" width="52" height="52" rx="8" fill="%s" fill-opacity="0.07" stroke="%s" stroke-opacity="0.45" stroke-width="1.5"/>'
            '%s<text x="%d" y="%d" text-anchor="middle" font-size="11" fill="%s">%s</text>'
            '<rect%s x="%d" y="%d" width="40" height="2" rx="1" fill="%s"/>'
            '<path%s d="M%s %sl2.4 2.4 4.6-5" fill="none" stroke="%s" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>'
            '<rect%s x="%d" y="%d" width="52" height="52" rx="8" fill="%s" fill-opacity="0.16" stroke="%s" stroke-width="1.5"/>' % (
                cl(tt), x, y, SAND, SLATE, icon, x + 26, y + 72, SLATE, lab,
                cl(bar, extra='h fl'), x + 6, y + 44, SAND,
                cl(tk), n(x + 37), n(y + 9), SAND,
                cl(gw, extra='h'), x, y, SAND, SAND))
    d.add(lucide(40, 21, 0.75, LU['layers']))
    d.add('<text x="68" y="36" font-size="15" font-weight="700" fill="%s">stack</text>' % SAND)
    d.add(''.join(parts)); d.add(''.join(tile_svg))
    t = CMD.erase(he); t = max(t, he + 0.3 + 0.05)
    d.mark('erase_end', t)
    T = t + PAUSE
    finish(d, T, ARIA, d.marks)


# ---------------------------------------------------------------- projects
def projects():
    ARIA = ('Featured projects: GigConnect, a team capstone marketplace for university students in Malaysia; an HVAC '
            "estimation app for a UAE company; tas-website, the bilingual site for Taylor's Arab Society. "
            'The build: passing dots are decorative.')
    d = Doc('projects-v3', 860, 304, ARIA); d.css(BASE)
    CMD = Line(d, 154, 36, 13, [('gh repo list --featured', SLATE)])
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
    d.add('<text x="68" y="36" font-size="15" font-weight="700" fill="%s">projects</text>' % SAND)
    d.add(CMD.svg())
    for i, (ic, title, desc, chips) in enumerate(cards):
        X = 40 + 270 * i
        ct = d.track(opacity=0, transform='translateX(-36px)')
        ct.ramp(ins[i], ins[i] + 0.45, ease='cubic-bezier(.2,.8,.2,1)', opacity=1, transform='translateX(0px)')
        ct.ramp(he, he + 0.3, opacity=0, transform='translateX(36px)'); ct.finish(he + 0.35)
        ring = d.track(opacity=0, transform='scale(1)')
        p = ins[i] + 0.5
        while p + 2 <= he:
            ring.set(p, opacity=0.6, transform='scale(1)'); ring.ramp(p, p + 1.4, opacity=0, transform='scale(2.8)'); p += 2
        ring.finish(he)
        s = '<g%s><rect x="%d" y="60" width="250" height="220" rx="8" fill="%s" fill-opacity="0.06" stroke="%s" stroke-opacity="0.45" stroke-width="1.5"/>' % (cl(ct), X, SAND, SLATE)
        s += '<rect x="%d" y="74" width="26" height="26" rx="6" fill="%s"/>%s' % (X + 14, SAND, lucide(X + 19, 79, 0.6667, LU[ic], color=NAVY))
        s += '<text x="%d" y="92" font-size="14" font-weight="700" fill="%s">%s</text>' % (X + 50, CREAM, esc(title))
        for j, ln in enumerate(desc):
            s += '<text x="%d" y="%d" font-size="11" fill="%s">%s</text>' % (X + 16, 124 + 17 * j, SLATE, esc(ln))
        cx = X + 16
        for c in chips:
            w = 7 * len(c) + 14
            s += '<rect x="%d" y="220" width="%d" height="20" rx="3" %s/><text x="%s" y="234" text-anchor="middle" font-size="10.5" fill="%s">%s</text>' % (
                cx, w, FP['chip_fill'], n(cx + w / 2), SAND, esc(c)); cx += w + 8
        s += '<circle cx="%d" cy="261" r="3.5" fill="%s"/>' % (X + 20, SAND)
        s += '<circle%s cx="%d" cy="261" r="3.5" fill="none" stroke="%s" stroke-width="1.2"/>' % (cl(ring, extra='h fb'), X + 20, SAND)
        s += '<text x="%d" y="265" font-size="10.5" fill="%s">build: passing</text></g>' % (X + 32, SLATE)
        d.add(s)
    t = CMD.erase(he); t = max(t, he + 0.35)
    d.mark('erase_end', t)
    finish(d, t + PAUSE, ARIA, d.marks)


# ---------------------------------------------------------------- footer
def footer():
    ARIA = 'Footer: git push origin main, then a short note: open to freelance work and graduate roles. Decorative pipeline strip: build, test, deploy.'
    d = Doc('footer-v3', 860, 140, ARIA); d.css(BASE)
    L1 = Line(d, 70, 40, 14, [('$ ', SLATE), ('git push', SAND, 'bold'), (' origin main', CREAM)])
    L2 = Line(d, 40, 66, 12, [('Writing objects:', SLATE)])
    L2b = Line(d, 40 + 17 * 7.2 + 4 * 7.2, 66, 12, [(', done.', CREAM)])  # starts right after "100%"
    L3 = Line(d, 40, 116, 12, [('# open to freelance work and graduate roles', SLATE)])
    # counter 0%..100% in 10 steps, bar in 10 steps
    t = L1.type(0) + 0.1
    t = L2.type(t) + 0.1
    P0, P1 = t, t + 1.5
    d.mark('mid_typing', (P0 + P1) / 2)
    bar = d.track(transform='scaleX(0)'); bar.ramp(P0, P1, ease='steps(10,end)', transform='scaleX(1)')
    ctr = []
    for k in range(11):
        tr = d.track(opacity=0); ctr.append(tr)
        off = P0 + 0.15 * (k + 1) if k < 10 else None
        tr.set(P0 + 0.15 * k, opacity=1)
        if off: tr.set(off, opacity=0)
    t = L2b.type(P1 + 0.1) + 0.2
    t = L3.type(t) + 0.3
    strip = d.track(opacity=0); strip.set(t, opacity=1)
    stages = ['build', 'test', 'deploy']
    st = []
    ts = t + 0.15
    for i, nm in enumerate(stages):
        a, b = ts + 0.8 * i, ts + 0.8 * (i + 1)
        lit = d.track(opacity=0); lit.ramp(b, b + 0.15, opacity=1)
        spin = d.track(opacity=0); spin.set(a, opacity=1); spin.set(b, opacity=0)
        rot = d.track(transform='rotate(0deg)'); rot.ramp(a, b, ease='steps(8,end)', transform='rotate(360deg)')
        rot.finish(b + 0.01)
        st.append((nm, lit, spin, rot))
    end_ci = ts + 0.8 * 3 + 0.15
    d.mark('x_ci_spinner', ts + 0.8 + 0.4)
    d.mark('typed_end', end_ci); d.mark('hold_start', end_ci)
    he = end_ci + HOLD; d.mark('erase_start', he)
    strip.ramp(he, he + 0.3, opacity=0)
    for _, lit, spin, rot in st:
        lit.finish(he + 0.35)
    t = he + 0.3
    t = L3.erase(he)  # strip fades at the same time as the note erases
    t = max(t, he + 0.35)
    # objects block: clear bar + counter, erase 'done' then label
    t = L2b.erase(t)
    bar.ramp(t, t + 0.2, transform='scaleX(0)'); ctr[10].set(t, opacity=0)
    t = L2.erase(t)
    t = L1.erase(t)
    d.mark('erase_end', t)
    T = t + PAUSE

    d.add(lucide(40, 24, 0.8333, LU['terminal']))
    d.add(L1.svg()); d.add(L2.svg())
    for k, tr in enumerate(ctr):
        d.add('<text%s x="%s" y="66" font-size="12" font-weight="700" fill="%s">%d%%</text>' % (
            cl(tr, extra='' if k == 10 else 'h'), n(40 + 17 * 7.2), SAND, k * 10))
    d.add(L2b.svg())
    d.add('<rect x="40" y="76" width="780" height="8" rx="2" fill="%s" fill-opacity="0.12"/>' % SAND)
    d.add('<rect%s x="40" y="76" width="780" height="8" rx="2" fill="%s"/>' % (cl(bar, extra='fl'), SAND))
    d.add(L3.svg())
    s = '<g%s><text x="440" y="97" font-size="9.5" fill="%s">pipeline (decorative)</text>' % (cl(strip), SLATE)
    for i, (nm, lit, spin, rot) in enumerate(st):
        x = 440 + 130 * i
        s += '<rect x="%d" y="102" width="100" height="24" rx="5" fill="%s" fill-opacity="0.06" stroke="%s" stroke-opacity="0.5"/>' % (x, SAND, SLATE)
        s += '<text x="%d" y="118" font-size="11" fill="%s">%s</text>' % (x + 32, SLATE, nm)
        s += '<g%s><rect x="%d" y="102" width="100" height="24" rx="5" fill="%s"/><text x="%d" y="118" font-size="11" font-weight="700" fill="%s">%s</text>' % (
            cl(lit), x, SAND, x + 32, NAVY, nm)
        s += '<path d="M%d %sl3 3 5.5-6" fill="none" stroke="%s" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g>' % (x + 11, 114, NAVY)
        s += '<g%s><g%s>%s</g></g>' % (cl(spin, extra='h'), cl(rot, extra='fb'),
              ''.join('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="1.6" stroke-linecap="round" stroke-opacity="%s" transform="rotate(%d %d 114)"/>' % (
                  x + 16, 107.5, x + 16, 110.5, SAND, n(0.25 + 0.75 * j / 7), j * 45, x + 16) for j in range(8)))
        if i < 2:
            s += '<path d="M%d 114h12m-4-4 4 4-4 4" fill="none" stroke="%s" stroke-opacity="0.7" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>' % (x + 108, SLATE)
    s += '</g>'
    d.add(s)
    finish(d, T, ARIA, d.marks)


for f in (header, about, stack, projects, footer):
    f()
json.dump(TIMES, open('%s/times.json' % OUT, 'w'), indent=1)
