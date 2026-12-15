"""Shared timing/typing library for the animated profile SVGs.

Every animation in one SVG shares one animation-duration (the full cycle T).
All keyframe percentages are generated from absolute event times in seconds.
"""
import html, json

NAVY, SAND, CREAM, SLATE = '#0E1B2E', '#D9C3A0', '#F3ECE0', '#8E9BB0'
FONT = 'ui-monospace,SFMono-Regular,Menlo,Consolas,monospace'
CW = 0.6            # advance width in em (forced with textLength)
TYPE_CPS, ERASE_CPS = 35.0, 70.0
EPS = 0.001         # 1 ms: width of a "hard" switch
HOLD, PAUSE = 5.0, 0.5


def esc(s):
    return html.escape(s, quote=False)


def n(x):
    s = ('%.3f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


class Track:
    """One CSS keyframe animation. State is a dict of CSS props."""

    def __init__(self, doc, init, name):
        self.doc, self.init, self.cur, self.name = doc, dict(init), dict(init), name
        self.kf = {}
        self.cls = 'm k%d' % name

    def _add(self, t, state, ease=None):
        self.kf[round(t, 4)] = (dict(state), ease)

    def at(self, t, **p):                      # plain keyframe (state change over interval to next kf)
        self.cur.update(p); self._add(t, self.cur)

    def set(self, t, **p):                     # hard switch at t
        if t > EPS:
            self._add(t - EPS, self.cur)
        self.cur = {**self.cur, **p}
        self._add(t, self.cur)

    def ramp(self, t0, t1, ease=None, **p):    # animate from current state to new over [t0,t1]
        self._add(t0, self.cur, ease)
        self.cur = {**self.cur, **p}
        self._add(t1, self.cur)

    def finish(self, t):                       # hard reset to the t=0 state
        self.set(t, **self.init)

    def css(self, T):
        assert self.cur == self.init, ('track %s does not end in its init state' % self.name, self.cur, self.init)
        kf = dict(self.kf)
        kf.setdefault(0.0, (dict(self.init), None))
        kf[round(T, 4)] = (dict(self.init), None)
        out = []
        for t in sorted(kf):
            st, ease = kf[t]
            body = ''.join('%s:%s;' % (k, v) for k, v in st.items())
            if ease:
                body += 'animation-timing-function:%s;' % ease
            out.append('%.4f%%{%s}' % (min(100.0, t / T * 100.0), body))
        return '@keyframes a%d{%s}' % (self.name, ''.join(out))


def tx(v):
    return 'translateX(%spx)' % n(v)


class Doc:
    def __init__(self, name, w, h, label):
        self.name, self.w, self.h, self.label = name, w, h, label
        self.tracks, self.body, self.base, self.events, self.lines, self.marks = [], [], [], [], [], {}

    def track(self, **init):
        t = Track(self, init, len(self.tracks)); self.tracks.append(t); return t

    def add(self, s): self.body.append(s)
    def css(self, s): self.base.append(s)
    def mark(self, k, t): self.marks[k] = t

    # ---- cursor plan: one block cursor, follows the most recent typing/erasing line
    def plan_cursors(self, T):
        ev = sorted(self.events, key=lambda e: e[0])
        for L in self.lines:
            L.C.init = L.C.cur = {'opacity': 1 if (ev[0][2] is L and ev[0][0] == 0) else 0}
        cur_line = None
        for i, (t0, t1, L) in enumerate(ev):
            if cur_line is not None and L is not cur_line:
                cur_line.C.set(t0, opacity=0)
            if t0 > 0:
                L.C.set(t0, opacity=1)
            cur_line = L
            nxt = ev[i + 1][0] if i + 1 < len(ev) else T
            k, on = 1, True
            while t1 + 0.5 * k < nxt - 1e-6:
                on = not on
                L.C.set(t1 + 0.5 * k, opacity=1 if on else 0)
                k += 1
        # last gap ends solid (equal to init of the first line)
        for L in self.lines:
            if L.C.cur != L.C.init:
                L.C.set(T - 0.25, **L.C.init)

    def render(self, T, aria):
        self.plan_cursors(T)
        css = ['text{font-family:%s}' % FONT] + self.base
        anim = ['.m{animation-duration:%ss;animation-iteration-count:infinite;animation-timing-function:linear}' % n(T)]
        for t in self.tracks:
            anim.append('.k%d{animation-name:a%d}' % (t.name, t.name))
        anim += [t.css(T) for t in self.tracks]
        style = '<style>%s@media (prefers-reduced-motion:no-preference){%s}</style>' % (
            ''.join(css), ''.join(anim))
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
                'role="img" aria-label="%s"><title>%s</title>%s<rect width="%d" height="%d" rx="10" fill="%s"/>%s</svg>\n'
                % (self.w, self.h, self.w, self.h, html.escape(aria), html.escape(aria), style,
                   self.w, self.h, NAVY, ''.join(self.body)))


class Line:
    """A terminal line revealed char by char by a navy cover (translateX, steps(N)) + block cursor."""

    def __init__(self, doc, x, y, fs, segs, name=''):
        self.doc, self.x, self.y, self.fs, self.name = doc, x, y, fs, name
        self.cw = CW * fs
        self.segs = segs
        self.N = sum(len(s) for s, *_ in segs)
        self.W = self.N * self.cw
        self.VW = self.W + self.cw + 2
        self.top, self.h = y - fs * 0.95, fs * 1.4
        self.T = doc.track(transform=tx(0))      # shared by cover + cursor group
        self.C = doc.track(opacity=0)
        self.cur_x = 0
        doc.lines.append(self)
        self.id = len(doc.lines)
        doc.css('.cv%d{transform:%s}' % (self.id, tx(self.VW)))
        doc.css('.cu%d{opacity:0}' % self.id)

    def type(self, t0):
        d = self.N / TYPE_CPS
        self.T.ramp(t0, t0 + d, ease='steps(%d,end)' % self.N, transform=tx(self.W))
        self.doc.events.append((t0, t0 + d, self))
        return t0 + d

    def erase(self, t0):
        d = self.N / ERASE_CPS
        self.T.ramp(t0, t0 + d, ease='steps(%d,end)' % self.N, transform=tx(0))
        self.doc.events.append((t0, t0 + d, self))
        return t0 + d

    def seg_xs(self):
        """yield (text, fill, weight, x_rel, length) with spaces handled by offsets"""
        off = 0
        for s, fill, *w in self.segs:
            weight = w[0] if w else 'normal'
            core = s.strip(' ')
            lead = len(s) - len(s.lstrip(' '))
            if core:
                yield core, fill, weight, (off + lead) * self.cw, len(core) * self.cw, off
            off += len(s)

    def svg(self, tag_tracks=None):
        parts = []
        for i, (core, fill, weight, xr, ln, off) in enumerate(self.seg_xs()):
            cls = ''
            if tag_tracks and off in tag_tracks:
                cls = ' class="%s"' % tag_tracks[off].cls
            parts.append('<text%s x="%s" y="%s" font-size="%s" fill="%s" font-weight="%s" textLength="%s" lengthAdjust="spacing">%s</text>'
                         % (cls, n(xr), n(self.fs * 0.95), n(self.fs), fill, weight, n(ln), esc(core)))
        cover = '<rect class="cv%d %s" x="0" y="0" width="%s" height="%s" fill="%s"/>' % (
            self.id, self.T.cls, n(self.W), n(self.h), NAVY)
        cursor = '<g class="%s"><rect class="cu%d %s" x="0" y="%s" width="%s" height="%s" fill="%s"/></g>' % (
            self.T.cls, self.id, self.C.cls, n(self.fs * 0.1), n(self.cw * 0.95), n(self.fs * 1.15), SAND)
        return '<svg x="%s" y="%s" width="%s" height="%s" overflow="hidden">%s%s%s</svg>' % (
            n(self.x), n(self.top), n(self.VW), n(self.h), ''.join(parts), cover, cursor)


def lucide(x, y, scale, inner, color=SAND, cls='', sw=2):
    return ('<g%s transform="translate(%s %s) scale(%s)" fill="none" stroke="%s" stroke-width="%s" '
            'stroke-linecap="round" stroke-linejoin="round">%s</g>' % (
                ' class="%s"' % cls if cls else '', n(x), n(y), n(scale), color, sw, inner))


def brand(x, y, scale, inner, color=SAND):
    return '<g transform="translate(%s %s) scale(%s)" fill="%s">%s</g>' % (n(x), n(y), n(scale), color, inner)
