"""Shared timing/typing/feather library for the animated profile SVGs (v4).

Every animation in one SVG shares one animation-duration (the full cycle T).
All keyframe percentages come from absolute event times in seconds.

Typing works for proportional fonts: each glyph is placed at an explicit x (metrics measured from
metric-compatible fonts: Liberation Serif/Sans/Mono = Times New Roman/Arial/Courier New), and the
navy cover steps by each character's real width, one keyframe per character (step-end).
"""
import html, math, random
from functools import lru_cache
from PIL import ImageFont

NAVY, SAND, CREAM, SLATE = '#172840', '#D9C3A0', '#F3ECE0', '#8E9BB0'
HOLD, PAUSE, EPS = 5.0, 0.5, 0.001
TYPE_CPS, ERASE_CPS = 35.0, 70.0

# CSS stacks (system fonts only: nothing is loaded from outside the file)
SERIF = "'Times New Roman',Times,'Liberation Serif',serif"
SANS = "Arial,Helvetica,'Liberation Sans',sans-serif"
COUR = "'Courier New',Courier,'Liberation Mono',monospace"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
GEO = "Georgia,'Times New Roman',serif"
VERD = "Verdana,Geneva,'DejaVu Sans',sans-serif"
TREB = "'Trebuchet MS','Segoe UI',Helvetica,Arial,sans-serif"
PALA = "'Palatino Linotype',Palatino,'Book Antiqua',Georgia,serif"
CSS = {'serif': SERIF, 'sans': SANS, 'cour': COUR, 'mono': MONO}
_LIB = '/usr/share/fonts/truetype/liberation/'
_FILES = {}
for fam, base in (('serif', 'LiberationSerif'), ('sans', 'LiberationSans'), ('cour', 'LiberationMono'), ('mono', 'LiberationMono')):
    for w in ('normal', 'bold'):
        for s in ('normal', 'italic'):
            suffix = {('normal', 'normal'): 'Regular', ('bold', 'normal'): 'Bold',
                      ('normal', 'italic'): 'Italic', ('bold', 'italic'): 'BoldItalic'}[(w, s)]
            _FILES[(fam, w, s)] = '%s%s-%s.ttf' % (_LIB, base, suffix)


@lru_cache(None)
def _font(fam, w, s):
    return ImageFont.truetype(_FILES[(fam, w, s)], 1000)


@lru_cache(None)
def adv(fam, w, s, ch):
    """advance in em, no kerning (each glyph is positioned explicitly)"""
    return _font(fam, w, s).getlength(ch) / 1000.0


def esc(s): return html.escape(s, quote=False)


def n(x):
    s = ('%.3f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def tx(v): return 'translateX(%spx)' % n(v)


class Track:
    def __init__(self, doc, init, name, step=False):
        self.doc, self.init, self.cur, self.name, self.step = doc, dict(init), dict(init), name, step
        self.kf = {}
        self.cls = 'm k%d%s' % (name, ' st' if step else '')

    def _add(self, t, state, ease=None):
        self.kf[round(t, 4)] = (dict(state), ease)

    def raw(self, t, **p):                      # plain keyframe
        self.cur = {**self.cur, **p}; self._add(t, self.cur)

    def set(self, t, **p):                      # hard switch at t
        if t > EPS: self._add(t - EPS, self.cur)
        self.cur = {**self.cur, **p}; self._add(t, self.cur)

    def ramp(self, t0, t1, ease=None, **p):
        self._add(t0, self.cur, ease)
        self.cur = {**self.cur, **p}; self._add(t1, self.cur)

    def finish(self, t): self.set(t, **self.init)

    def css(self, T):
        assert self.cur == self.init, ('track %s does not end in its init state' % self.name, self.cur, self.init)
        kf = dict(self.kf)
        kf.setdefault(0.0, (dict(self.init), None))
        kf[round(T, 4)] = (dict(self.init), None)
        out = []
        for t in sorted(kf):
            st, ease = kf[t]
            body = ''.join('%s:%s;' % (k, v) for k, v in st.items())
            if ease and not self.step: body += 'animation-timing-function:%s;' % ease
            out.append('%.4f%%{%s}' % (min(100.0, t / T * 100.0), body))
        return '@keyframes a%d{%s}' % (self.name, ''.join(out))


class Doc:
    def __init__(self, name, w, h, label):
        self.name, self.w, self.h, self.label = name, w, h, label
        self.tracks, self.body, self.base, self.events, self.lines, self.marks = [], [], [], [], [], {}
        self.feathers = []

    def track(self, step=False, **init):
        t = Track(self, init, len(self.tracks), step); self.tracks.append(t); return t

    def add(self, s): self.body.append(s)
    def css(self, s): self.base.append(s)
    def mark(self, k, t): self.marks[k] = t

    def plan_cursors(self, T):
        ev = sorted(self.events, key=lambda e: e[0])
        for L in self.lines:
            L.C.init = L.C.cur = {'opacity': 1 if (ev[0][2] is L and ev[0][0] == 0) else 0}
        cur_line = None
        for i, (t0, t1, L) in enumerate(ev):
            if cur_line is not None and L is not cur_line: cur_line.C.set(t0, opacity=0)
            if t0 > 0: L.C.set(t0, opacity=1)
            cur_line = L
            nxt = ev[i + 1][0] if i + 1 < len(ev) else T
            k, on = 1, True
            while t1 + 0.5 * k < nxt - 1e-6:
                on = not on; L.C.set(t1 + 0.5 * k, opacity=1 if on else 0); k += 1
        for L in self.lines:
            if L.C.cur != L.C.init: L.C.set(T - 0.25, **L.C.init)

    def border(self):
        """bold-but-thin frame: 1.5 px sand rule + a 0.6 px hairline echo inset 5 px (double-rule, like a terminal window)"""
        w, h = self.w, self.h
        # the box (background rect, full size) extends past the frame: 1.5 px sand frame inset 4 px + 0.6 px hairline inset 9 px
        return ('<rect x="4.75" y="4.75" width="%s" height="%s" rx="7" fill="none" stroke="%s" stroke-width="1.5" stroke-opacity="0.9"/>'
                '<rect x="9.3" y="9.3" width="%s" height="%s" rx="3" fill="none" stroke="%s" stroke-width="0.6" stroke-opacity="0.35"/>'
                % (n(w - 9.5), n(h - 9.5), SAND, n(w - 18.6), n(h - 18.6), SAND))

    def feather_layer(self, T):
        out = []
        S = 14
        for sp in self.feathers:
            P = T / sp['m']
            def state(u):
                a = sp['alpha'] * max(0.0, min(1.0, u / 0.08, (1 - u) / 0.12))
                x = sp['x0'] + sp['drift'] * u + sp['amp'] * math.sin(2 * math.pi * (sp['cyc'] * u + sp['ph']))
                y = -sp['span'] + (self.h + 2 * sp['span']) * u
                r = sp['rot'] * math.sin(2 * math.pi * (sp['cyc'] * u + sp['ph'] + 0.25)) + sp['spin'] * u
                return {'opacity': n(a), 'transform': 'translate(%spx,%spx) rotate(%sdeg) scale(%s)' % (n(x), n(y), n(r), n(sp['s']))}
            phi = sp['phase'] * P
            tr = self.track(opacity=0, transform='translate(0px,0px) rotate(0deg) scale(1)')
            times = {0.0, round(T, 4)}
            j = -1
            while True:
                t = phi + j * P / S
                if t > T + 1e-9: break
                if t >= 0: times.add(round(t, 4))
                j += 1
            wraps = [phi + j * P for j in range(-1, sp['m'] + 2) if 0 < phi + j * P <= T + 1e-9]
            for tw in wraps:
                times.add(round(tw - 0.01, 4)); times.add(round(tw, 4))
            kfs = {}
            for t in sorted(times):
                u = ((t - phi) % P) / P
                if any(abs(t - (tw - 0.01)) < 2e-4 for tw in wraps): u = 0.9999
                kfs[t] = state(u)
            tr.init = dict(kfs[0.0]); tr.cur = dict(kfs[0.0])
            for t, st in kfs.items(): tr._add(t, st)
            kfs_end = dict(tr.init); tr._add(round(T, 4), kfs_end)
            out.append('<use href="#fe" class="h %s"/>' % tr.cls)
        return ''.join(out)

    def render(self, T, aria, defs=''):
        self.plan_cursors(T)
        fe = self.feather_layer(T) if self.feathers else ''
        css = self.base
        anim = ['.m{animation-duration:%ss;animation-iteration-count:infinite;animation-timing-function:linear}.st{animation-timing-function:step-end}' % n(T)]
        for t in self.tracks: anim.append('.k%d{animation-name:a%d}' % (t.name, t.name))
        anim += [t.css(T) for t in self.tracks]
        style = '<style>%s@media (prefers-reduced-motion:no-preference){%s}</style>' % (''.join(css), ''.join(anim))
        if fe: defs = defs + FEATHER_DEF
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="%s">'
                '<title>%s</title>%s<defs>%s</defs><rect width="%d" height="%d" rx="10" fill="%s"/>%s%s</svg>\n'
                % (self.w, self.h, self.w, self.h, html.escape(aria), html.escape(aria), style, defs,
                   self.w, self.h, NAVY, ''.join(self.body), fe + self.border()))   # feathers above text (opaque typing covers would clip them), frame on top of everything


# one cream feather (quill, curved shaft, swept barbs), centred on (0,0), ~76 units tall; shared by every <use>
def _feather_def():
    def sx(u): return 2.6 * math.sin(math.pi * u)          # shaft bows to the right
    rs, ls, ends_r, ends_l, barbs = [], [], [], [], []
    N = 17
    for i in range(N):
        u = 0.04 + 0.90 * i / (N - 1)
        y = -34 + 68 * u
        x = sx(u)
        L = 13.5 * (math.sin(math.pi * (0.06 + 0.88 * u)) ** 0.75) * (1.0 if u < 0.85 else (1 - (u - 0.85) * 4))
        er = (x + L * 0.80, y - L * 0.55)                  # barbs sweep toward the tip
        el = (x - L * 0.80 * 0.92, y - L * 0.55)
        ends_r.append(er); ends_l.append(el)
        barbs.append('M%.1f %.1fL%.1f %.1f' % (x, y, er[0], er[1]))
        barbs.append('M%.1f %.1fL%.1f %.1f' % (x, y, el[0], el[1]))
    vane = 'M%.1f -35' % sx(0.0) + ''.join('L%.1f %.1f' % p for p in ends_r) + ''.join('L%.1f %.1f' % p for p in reversed(ends_l)) + 'Z'
    shaft = 'M%.1f -36Q%.1f 0 %.1f 40' % (sx(0.0), 6.5, sx(1.0))
    return ('<g id="fe"><path d="%s" fill="%s" fill-opacity="0.55"/><path d="%s" fill="none" stroke="%s" stroke-width=".9" stroke-linecap="round"/>'
            '<path d="%s" fill="none" stroke="%s" stroke-width="1.5" stroke-linecap="round"/></g>' % (vane, CREAM, ''.join(barbs), CREAM, shaft, CREAM))


FEATHER_DEF = _feather_def()


def make_feathers(doc, rng, count, *, x_range, scale, alpha, amp, drift, cyc, rot, spin, m_choices, span=70):
    return                                   # feathers removed on request
    for i in range(count):
        doc.feathers.append(dict(
            x0=x_range[0] + (x_range[1] - x_range[0]) * (i + rng.uniform(0.1, 0.9)) / count,
            s=rng.uniform(*scale), alpha=min(0.5, 1.25 * rng.uniform(*alpha)), amp=rng.uniform(*amp),
            drift=rng.uniform(*drift), cyc=rng.choice(cyc), ph=rng.random(), rot=rng.uniform(*rot),
            spin=rng.uniform(*spin), m=rng.choice(m_choices), phase=rng.random(), span=span))


class Line:
    """A terminal-style line revealed char by char: navy cover stepped by real glyph widths + block cursor."""

    def __init__(self, doc, x, y, fs, segs, fam='mono'):
        self.doc, self.x, self.y, self.fs, self.fam = doc, x, y, fs, fam
        self.segs = [(s[0], s[1], s[2] if len(s) > 2 else 'normal', s[3] if len(s) > 3 else 'normal') for s in segs]
        self.bounds = [0.0]
        self.chars = []
        for text, fill, w, st in self.segs:
            for ch in text:
                self.bounds.append(self.bounds[-1] + adv(fam, w, st, ch) * fs)
        self.N = len(self.bounds) - 1
        self.W = self.bounds[-1]
        self.curw = 0.55 * fs
        self.VW = self.W + self.curw + 3
        self.top, self.h = y - fs * 0.95, fs * 1.45
        self.T = doc.track(step=True, transform=tx(0))
        self.C = doc.track(opacity=0)
        doc.lines.append(self)
        self.id = len(doc.lines)
        doc.css('.cv%d{transform:%s}.cu%d{opacity:0}' % (self.id, tx(self.VW), self.id))

    def type(self, t0):
        dt = 1.0 / TYPE_CPS
        self.T.raw(t0, transform=tx(0))
        for i in range(1, self.N + 1):
            self.T.raw(t0 + i * dt, transform=tx(self.bounds[i]))
        self.doc.events.append((t0, t0 + self.N * dt, self)); return t0 + self.N * dt

    def erase(self, t0):
        dt = 1.0 / ERASE_CPS
        self.T.raw(t0, transform=tx(self.W))
        for i in range(1, self.N + 1):
            self.T.raw(t0 + i * dt, transform=tx(self.bounds[self.N - i]))
        self.doc.events.append((t0, t0 + self.N * dt, self)); return t0 + self.N * dt

    def svg(self, tag_tracks=None):
        parts, i0 = [], 0
        for text, fill, w, st in self.segs:
            core = text.strip(' ')
            lead = len(text) - len(text.lstrip(' '))
            if core:
                xs = ' '.join(n(self.bounds[i0 + lead + k]) for k in range(len(core)))
                cls = ' class="%s"' % tag_tracks[i0].cls if tag_tracks and i0 in tag_tracks else ''
                parts.append('<text%s x="%s" y="%s" font-size="%s" font-family="%s" fill="%s"%s%s>%s</text>' % (
                    cls, xs, n(self.fs * 0.95), n(self.fs), CSS[self.fam].replace('"', "'"), fill,
                    ' font-weight="bold"' if w == 'bold' else '', ' font-style="italic"' if st == 'italic' else '', esc(core)))
            i0 += len(text)
        cover = '<rect class="cv%d %s" x="0" y="0" width="%s" height="%s" fill="%s"/>' % (self.id, self.T.cls, n(self.W + 3), n(self.h), NAVY)
        cursor = '<g class="%s"><rect class="cu%d %s" x="0" y="%s" width="%s" height="%s" fill="%s"/></g>' % (
            self.T.cls, self.id, self.C.cls, n(self.fs * 0.1), n(self.curw), n(self.fs * 1.15), SAND)
        return '<svg x="%s" y="%s" width="%s" height="%s" overflow="hidden">%s%s%s</svg>' % (
            n(self.x), n(self.top), n(self.VW), n(self.h), ''.join(parts), cover, cursor)


def lucide(x, y, scale, inner, color=SAND, cls='', sw=2):
    return ('<g%s transform="translate(%s %s) scale(%s)" fill="none" stroke="%s" stroke-width="%s" '
            'stroke-linecap="round" stroke-linejoin="round">%s</g>' % (' class="%s"' % cls if cls else '', n(x), n(y), n(scale), color, sw, inner))


def brand(x, y, scale, inner, color=SAND):
    return '<g transform="translate(%s %s) scale(%s)" fill="%s">%s</g>' % (n(x), n(y), n(scale), color, inner)


def T_(x, y, fs, fill, txt, fam, weight=None, style=None, anchor=None, extra=''):
    """one static (non-typed) text element with an explicit font stack"""
    return '<text x="%s" y="%s" font-size="%s" font-family="%s" fill="%s"%s%s%s%s>%s</text>' % (
        n(x), n(y), n(fs), fam.replace('"', "'"), fill, ' font-weight="%s"' % weight if weight else '',
        ' font-style="%s"' % style if style else '', ' text-anchor="%s"' % anchor if anchor else '', extra, esc(txt))
