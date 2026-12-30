"""
kit.py - the drawing kit for "A Sky Full of GPUs".

Everything is plain vector SVG: no filters, no blur, no bitmaps, so pictures stay lossless at any size.
Look: paper-cut picture book. Flat shapes, light from the TOP LEFT, every object has a base, a darker
plane on its right/bottom and a small highlight. Shadows are flat shapes, never blurred.

    from kit import *
    s = Scene('my-key', 'lagoon')            # 1600 x 1000 canvas, a palette by name
    s.sky(); s.hills(760, s.c.land2)
    s.chip(400, 640, 240, pose='point', mood='happy')
    s.label(900, 200, 'Short label', size=40)
    s.save('/path/out.svg')

Coordinates: x grows right, y grows down. (0,0) is the top left corner.
"""
import math, random, json, os, html, contextlib
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
PROPS = json.load(open(os.path.join(HERE, 'props.json')))
DISPLAY = "Gabarito"
BODY = "Atkinson Hyperlegible Next"

# ---------------------------------------------------------------- colour
def _rgb(h):
    h = h.lstrip('#')
    if len(h) == 3: h = ''.join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mix(a, b, t):
    """Blend colour a towards colour b by t (0..1)."""
    A, B = _rgb(a), _rgb(b)
    return '#%02x%02x%02x' % tuple(round(x + (y - x) * t) for x, y in zip(A, B))
def lighten(c, t=.25): return mix(c, '#ffffff', t)
def darken(c, t=.22): return mix(c, '#1b0f3b', t)          # shadows lean to indigo, so colours stay rich
def lum(c):
    f = lambda v: v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    r, g, b = [f(v / 255) for v in _rgb(c)]
    return .2126 * r + .7152 * g + .0722 * b
def contrast(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)
def ink_on(bg, dark='#1d1238', light='#ffffff'):
    """The readable text colour (dark or white) on a background colour."""
    return dark if contrast(dark, bg) >= contrast(light, bg) else light

# ---------------------------------------------------------------- palettes
# sky: three stops top to bottom. land1 (far) .. land3 (near). a,b,d: accents. ink: darkest text. paper: lightest ground.
def _p(sky, land, a, b, d, ink, paper): return dict(sky=sky, land1=land[0], land2=land[1], land3=land[2], a=a, b=b, d=d, ink=ink, paper=paper)
PALETTES = {
    'coral-dusk':   _p(['#3b1d6e', '#e0457b', '#ffb36b'], ['#a8326e', '#6f2468', '#41175a'], '#ff6b5a', '#ffd23f', '#2ec4b6', '#2a0f45', '#fff3ea'),
    'lagoon':       _p(['#0a4d8c', '#12a5b8', '#b8f2d8'], ['#3fbfa8', '#148f8a', '#0b5f6b'], '#ff7a59', '#ffcf33', '#7a4ff0', '#06304a', '#ecfbf6'),
    'marigold':     _p(['#ff8a00', '#ffc22e', '#fff0a8'], ['#f2693c', '#d13d4b', '#8c1f4f'], '#dc3158', '#1e74d6', '#17b890', '#4a1033', '#fff8e1'),
    'raspberry':    _p(['#6a0f5b', '#d81e6b', '#ff9ec4'], ['#b0225f', '#7c1656', '#4c0d47'], '#ffb02e', '#38d6c4', '#5b7bff', '#3a0838', '#fff0f6'),
    'cobalt':       _p(['#1130a6', '#2f6bff', '#a9d4ff'], ['#4b8cf5', '#2657c9', '#163885'], '#ff5d5d', '#ffd83d', '#23d3a3', '#0b1b57', '#eef5ff'),
    'mint-morning': _p(['#0fb5a2', '#7be3c0', '#fdf6c9'], ['#4fc98f', '#219b74', '#12695a'], '#ff6f91', '#ff9f1c', '#3a6ff7', '#083d3a', '#f1fdf6'),
    'tangerine':    _p(['#c8275a', '#ff6a3d', '#ffd08a'], ['#e2512f', '#aa2f45', '#6b1c44'], '#24b6d9', '#ffe14d', '#8f4bea', '#421030', '#fff4ea'),
    'plum-night':   _p(['#1f0f4d', '#5a2ca0', '#e48bd0'], ['#7b3fb5', '#4d2486', '#2c1459'], '#ff8b4a', '#4fe0d2', '#ffd447', '#1f0f3f', '#f8f0ff'),
    'lime-pop':     _p(['#0c8f5a', '#7ed348', '#f4fba0'], ['#4bb543', '#1f8a4c', '#0f5b43'], '#ff4f79', '#2b7fff', '#ffb000', '#0a3b2b', '#f8ffe8'),
    'peach-sky':    _p(['#ff7e79', '#ffb18f', '#ffeccb'], ['#f08a78', '#cf5b72', '#8d3a68'], '#2a9df4', '#ffd23f', '#1fbf9c', '#4b1c42', '#fff6ef'),
    'aurora':       _p(['#0b1f5c', '#0f8f8c', '#9cf0a8'], ['#1c9c86', '#136a78', '#0d3f5f'], '#ff6ec7', '#ffe14d', '#8a6bff', '#081a44', '#effdf6'),
    'desert':       _p(['#2d7dd2', '#8fd0f0', '#ffe2b0'], ['#f0975a', '#d2643f', '#8f3a3a'], '#d7263d', '#ffc42e', '#1b998b', '#3f1720', '#fff5e6'),
    'berry-ice':    _p(['#5b3df0', '#a58bff', '#ffd9f3'], ['#8f6bf2', '#6340cc', '#3a2389'], '#ff5c8a', '#ffc93c', '#19c9b5', '#24145c', '#f7f2ff'),
    'sunflower':    _p(['#1c86d1', '#7cd0ff', '#fff3b8'], ['#ffc933', '#ee9b1f', '#b8621b'], '#e8446a', '#1fa67a', '#7a53e0', '#43230c', '#fffbe6'),
    'crimson':      _p(['#7a0f2e', '#e23a45', '#ffb58a'], ['#c22d3e', '#8b1b3a', '#561030'], '#ffcb3d', '#3ec9d6', '#ff8fb8', '#3d0a22', '#fff2ed'),
    'ocean-deep':   _p(['#06245c', '#0f62ac', '#66d3ee'], ['#1f86c4', '#0f5796', '#0a3566'], '#ff8552', '#ffe066', '#3ae0b0', '#051b44', '#eaf8ff'),
    'orchid':       _p(['#8a1fa8', '#e05cd0', '#ffd0e8'], ['#c044b8', '#8f2b95', '#5a1a6b'], '#ffb52e', '#27c7e8', '#6be08a', '#3d0f4d', '#fff1fb'),
    'spring':       _p(['#38a3f1', '#a6e3ff', '#f5ffd9'], ['#8fd95a', '#4fb84a', '#27804a'], '#ff6392', '#ffc51f', '#7b5cf5', '#113f2f', '#f6ffee'),
    'copper':       _p(['#16505f', '#e0803f', '#ffd79a'], ['#c8662e', '#8f4326', '#56291f'], '#17a3a3', '#ffd34f', '#e8486b', '#33170f', '#fff4e4'),
    'bubblegum':    _p(['#ff4f9a', '#ff9ccb', '#fff0b8'], ['#ff7fae', '#d94a8c', '#8f2f74'], '#3a66f2', '#ffcc2e', '#18bfa0', '#4a1040', '#fff3f9'),
    'evergreen':    _p(['#0d5c75', '#4bb6a8', '#ffe7b3'], ['#3d9c74', '#1d7458', '#104a43'], '#ff7043', '#ffd23f', '#a36bff', '#08312f', '#f3fbf2'),
    'royal':        _p(['#2a0f8a', '#6a3df2', '#ffb3d1'], ['#5a35cf', '#3c2198', '#241260'], '#ffc22e', '#2fd6b5', '#ff6b6b', '#1a0b4f', '#f4f0ff'),
    'canyon':       _p(['#3b2a8c', '#e8566b', '#ffc36b'], ['#e06a45', '#a93c48', '#64264f'], '#2ec4d6', '#ffe14d', '#7ddc6b', '#2d1244', '#fff3e6'),
    'glacier':      _p(['#1d5fd1', '#79c4ff', '#f3fbff'], ['#9ec9f0', '#5c93d6', '#2f5fa8'], '#ff6a3d', '#ffc83d', '#7a5cf0', '#0d2a5c', '#f2f9ff'),
    'firefly':      _p(['#0e3b43', '#2b7a5e', '#f2e26b'], ['#3a8f5a', '#1f6250', '#123f41'], '#ff8a3d', '#ff5c8a', '#7fd8ff', '#072a2f', '#fbfde8'),
    'candy':        _p(['#5b2be0', '#ff5fa8', '#ffd36b'], ['#e0468f', '#9a2f8a', '#54206f'], '#22c7d6', '#fff04d', '#5fe08a', '#2c0f52', '#fff4fa'),
    'harbor':       _p(['#0f3f7a', '#4a93d9', '#ffd2b0'], ['#4f7fb8', '#2f5890', '#1b3763'], '#ff5a4d', '#ffcf4a', '#2fc2a0', '#0b2347', '#f1f7ff'),
    'papaya':       _p(['#ff5b3a', '#ff9b54', '#ffe9a6'], ['#ff7f50', '#d8503f', '#8f2c40'], '#0fa3b1', '#ffd000', '#7d4be0', '#4a1426', '#fff6ea'),
    'teal-pink':    _p(['#007c89', '#33c3b5', '#ffc6d9'], ['#ff8fb0', '#d9567f', '#8a2f5f'], '#ffb71f', '#4b5cf0', '#ff5577', '#10363f', '#f0fcfb'),
    'violet-gold':  _p(['#41127a', '#8f3fd1', '#ffcf70'], ['#a94fcf', '#6e2f9f', '#401a68'], '#ffb000', '#2ad4c0', '#ff5f8f', '#2a0b4d', '#fbf4ff'),
    'maple-falls':  _p(['#123a5a', '#3e8fa3', '#ffdcb0'], ['#e9743f', '#2f6f73', '#173f4c'], '#ff5a4e', '#ffc93c', '#8f7bff', '#0b2a38', '#f1faf9'),
}
SKIN = ['#8d5a3b', '#f1c19b', '#c68642', '#5c3a26', '#e0a47c']
NIGHT = '#1d1238'

# star colours by GPU family (used in sky charts; constant through the book)
GPU_COL = {'H100': '#ffffff', 'H200': '#ffd23f', 'GH200': '#5ff0d0', 'B200': '#ff7ab8', 'B300': '#ff5a36'}

# ---------------------------------------------------------------- text metrics (for fitting and wrapping)
_fonts = {}
def _font(fam, wght):
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    k = (fam, wght)
    if k not in _fonts:
        p = os.path.join(HERE, '..', 'fonts', 'Gabarito.ttf' if fam == DISPLAY else 'AtkinsonNext.ttf')
        f = instantiateVariableFont(TTFont(p), {'wght': wght})
        _fonts[k] = (f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm)
    return _fonts[k]
def text_w(t, size, weight=700, fam=DISPLAY):
    """Width of a line of text in canvas units."""
    cm, hm, em = _font(fam, weight)
    return sum(hm[cm[ord(c)]][0] if ord(c) in cm else em * .6 for c in t) * size / em
def wrap(t, size, maxw, weight=700, fam=DISPLAY):
    out = []
    for para in str(t).split('\n'):
        cur = ''
        for w in para.split():
            n = (cur + ' ' + w).strip()
            if cur and text_w(n, size, weight, fam) > maxw: out.append(cur); cur = w
            else: cur = n
        out.append(cur)
    return out

def f1(v): return ('%.1f' % v).rstrip('0').rstrip('.')
def esc(t): return html.escape(str(t), quote=True)

def uni(slug):
    """Chapter data for an opener: rank, name (lines joined by \\n), counts by GPU family, palette. Always use this, never type counts by hand."""
    for u in json.load(open(os.path.join(HERE, '..', 'data', 'unis.json'), encoding='utf8')):
        if u['slug'] == slug: return SimpleNamespace(**{**u, 'name': u.get('name_lines') or u['name']})
    raise KeyError(slug)

# ================================================================ Scene
class Scene:
    def __init__(self, key, palette='lagoon', w=1600, h=1000, title='', desc='', seed=None):
        self.key, self.w, self.h, self.title, self.desc = key, w, h, title, desc
        self.pal = palette if isinstance(palette, dict) else PALETTES[palette]
        self.c = SimpleNamespace(**self.pal)
        self.rnd = random.Random(seed if seed is not None else key)
        self.out, self.defs, self._n = [], [], 0
        import hashlib; self._uid = 'k' + hashlib.md5(key.encode()).hexdigest()[:7]

    # ---------- plumbing
    def raw(self, svg): self.out.append(svg); return self
    def _id(self, p='g'): self._n += 1; return f'{self._uid}{p}{self._n}'
    def grad(self, *cols, angle=90):
        """Linear gradient; returns a fill value. angle 90 = top to bottom, 0 = left to right."""
        i = self._id(); a = math.radians(angle); dx, dy = math.cos(a) / 2, math.sin(a) / 2
        st = ''.join(f'<stop offset="{f1(100*k/(len(cols)-1))}%" stop-color="{c}"/>' for k, c in enumerate(cols))
        self.defs.append(f'<linearGradient id="{i}" x1="{.5-dx:.3f}" y1="{.5-dy:.3f}" x2="{.5+dx:.3f}" y2="{.5+dy:.3f}">{st}</linearGradient>')
        return f'url(#{i})'
    def rgrad(self, *cols, cx=.5, cy=.5, r=.5):
        """Radial gradient, centre colour first; returns a fill value."""
        i = self._id()
        st = ''.join(f'<stop offset="{f1(100*k/(len(cols)-1))}%" stop-color="{c}"/>' for k, c in enumerate(cols))
        self.defs.append(f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">{st}</radialGradient>')
        return f'url(#{i})'
    def clip(self, shape_svg):
        """Register a clip shape; use as clip-path="{value}"."""
        i = self._id('c'); self.defs.append(f'<clipPath id="{i}">{shape_svg}</clipPath>'); return f'url(#{i})'
    @contextlib.contextmanager
    def at(self, x=0, y=0, scale=1, rotate=0, flip=False, opacity=None, clip=None):
        """Draw inside a moved / scaled / rotated / mirrored group:  with s.at(300,200,scale=.8): ..."""
        t = f'translate({f1(x)} {f1(y)})' + (f' rotate({f1(rotate)})' if rotate else '') + (f' scale({-scale if flip else scale} {scale})' if (scale != 1 or flip) else '')
        self.out.append(f'<g transform="{t}"' + (f' opacity="{opacity}"' if opacity is not None else '') + (f' clip-path="{clip}"' if clip else '') + '>')
        yield self
        self.out.append('</g>')

    # ---------- basic shapes
    def rect(self, x, y, w, h, fill, r=0, stroke=None, sw=0, opacity=None):
        return self.raw(f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{f1(h)}" rx="{f1(r)}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{sw}"' if stroke else '') + (f' opacity="{opacity}"' if opacity is not None else '') + '/>')
    def circle(self, x, y, r, fill, stroke=None, sw=0, opacity=None):
        return self.raw(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{sw}"' if stroke else '') + (f' opacity="{opacity}"' if opacity is not None else '') + '/>')
    def ellipse(self, x, y, rx, ry, fill, opacity=None):
        return self.raw(f'<ellipse cx="{f1(x)}" cy="{f1(y)}" rx="{f1(rx)}" ry="{f1(ry)}" fill="{fill}"' + (f' opacity="{opacity}"' if opacity is not None else '') + '/>')
    def path(self, d, fill='none', stroke=None, sw=0, cap='round', dash=None, opacity=None):
        return self.raw(f'<path d="{d}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="{cap}" stroke-linejoin="round"' if stroke else '') + (f' stroke-dasharray="{dash}"' if dash else '') + (f' opacity="{opacity}"' if opacity is not None else '') + '/>')
    def line(self, x1, y1, x2, y2, color, sw=6, dash=None, opacity=None):
        return self.path(f'M{f1(x1)} {f1(y1)}L{f1(x2)} {f1(y2)}', stroke=color, sw=sw, dash=dash, opacity=opacity)
    def poly(self, pts, fill, stroke=None, sw=0, opacity=None):
        return self.path('M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in pts) + 'Z', fill, stroke, sw, opacity=opacity)

    # ---------- backgrounds
    def sky(self, *cols):
        """Full background gradient; defaults to the palette sky."""
        return self.rect(-2, -2, self.w + 4, self.h + 4, self.grad(*(cols or self.c.sky)))
    def ground(self, color=None): return self.rect(-2, -2, self.w + 4, self.h + 4, color or self.c.paper)
    def rays(self, x, y, color, n=18, r=1900, opacity=.16):
        """Sunburst rays from a point: a flat, joyful background."""
        d = ''
        for k in range(n):
            a, b = 2 * math.pi * k / n, 2 * math.pi * (k + .5) / n
            d += f'M{f1(x)} {f1(y)}L{f1(x+r*math.cos(a))} {f1(y+r*math.sin(a))}L{f1(x+r*math.cos(b))} {f1(y+r*math.sin(b))}Z'
        return self.path(d, color, opacity=opacity)
    def dots(self, x, y, w, h, color, step=44, r=5, opacity=.35):
        d = ''.join(f'<circle cx="{f1(x+i*step+(step/2 if j%2 else 0))}" cy="{f1(y+j*step*.86)}" r="{r}"/>' for j in range(int(h / (step * .86)) + 1) for i in range(int(w / step) + 1))
        return self.raw(f'<g fill="{color}" opacity="{opacity}">{d}</g>')
    def hills(self, y, color, amp=60, n=4, seed=0, edge=True):
        """A rolling hill layer that fills to the bottom of the canvas."""
        r = random.Random(f'{self.key}{y}{seed}'); step = self.w / n
        pts = [(-step / 2 + k * step, y + (amp if k % 2 else -amp) * r.uniform(.35, 1)) for k in range(n + 2)]
        d = f'M{f1(pts[0][0])} {f1(pts[0][1])}'
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]): d += f'C{f1(x0+step*.5)} {f1(y0)} {f1(x1-step*.5)} {f1(y1)} {f1(x1)} {f1(y1)}'
        self.path(d + f'V{self.h+4}H{f1(pts[0][0])}Z', color)
        if edge: self.path(d, stroke=lighten(color, .22), sw=7)
        return self
    def mountains(self, y, color, peaks=((300, 260), (760, 380), (1250, 300)), snow=True, width=1.25):
        """peaks: (x, height). Lit plane on the left, shadow plane on the right."""
        for x, h in peaks:
            w = h * width
            self.poly([(x - w, y), (x, y - h), (x + w, y)], color)
            self.poly([(x, y - h), (x + w, y), (x + w * .18, y), (x + w * .10, y - h * .45), (x - w * .06, y - h * .62)], darken(color, .28))
            if snow:
                s = .30
                self.poly([(x, y - h), (x - w * s, y - h * (1 - s)), (x - w * .16, y - h * .76), (x - w * .07, y - h * .66), (x + w * .02, y - h * .77), (x + w * .13, y - h * .65), (x + w * s, y - h * (1 - s))], '#ffffff')
                self.poly([(x, y - h), (x + w * .02, y - h * .77), (x + w * .13, y - h * .65), (x + w * s, y - h * (1 - s))], '#cfe0f7')
        return self
    def sun(self, x, y, r=70, color=None, halo=True):
        color = color or self.c.b
        if halo: self.circle(x, y, r * 1.75, lighten(color, .3), opacity=.22); self.circle(x, y, r * 1.36, lighten(color, .3), opacity=.32)
        return self.circle(x, y, r, color)
    def moon(self, x, y, r=60, color='#fff6d8'):
        self.circle(x, y, r, color); self.circle(x - r * .3, y - r * .2, r * .17, darken(color, .1)); self.circle(x + r * .25, y + r * .3, r * .24, darken(color, .1)); return self.circle(x + r * .32, y - r * .36, r * .1, darken(color, .1))
    def cloud(self, x, y, w=260, color='#ffffff', opacity=1, shade=True):
        """x,y is the centre of the flat base."""
        u = w / 10
        d = f'M{f1(x-5*u)} {f1(y)}a{f1(1.5*u)} {f1(1.5*u)} 0 0 1 {f1(.5*u)} {f1(-2.6*u)}a{f1(2.2*u)} {f1(2.2*u)} 0 0 1 {f1(3.4*u)} {f1(-1.5*u)}a{f1(2.5*u)} {f1(2.5*u)} 0 0 1 {f1(4.2*u)} {f1(1.1*u)}a{f1(1.6*u)} {f1(1.6*u)} 0 0 1 {f1(1.9*u)} {f1(3*u)}Z'
        self.raw(f'<g opacity="{opacity}">'); self.path(d, color)
        if shade: self.path(f'M{f1(x-5*u)} {f1(y)}a{f1(1.5*u)} {f1(1.5*u)} 0 0 1 {f1(-.55*u)} {f1(-1.1*u)}C{f1(x-2*u)} {f1(y-.5*u)} {f1(x+2*u)} {f1(y-.5*u)} {f1(x+5.3*u)} {f1(y-1.5*u)}a{f1(1.6*u)} {f1(1.6*u)} 0 0 1 {f1(-.3*u)} {f1(1.5*u)}Z', mix(color, self.c.sky[1], .22))
        return self.raw('</g>')
    def tree(self, x, y, h=160, color=None, kind='pine'):
        """x,y = foot of the trunk. kind: pine | round"""
        color = color or self.c.land2; t = darken(self.c.land3, .15); w = h * .5
        self.rect(x - h * .045, y - h * .26, h * .09, h * .26, t)
        if kind == 'round':
            self.circle(x, y - h * .6, h * .34, color); self.path(f'M{f1(x)} {f1(y-h*.94)}a{f1(h*.34)} {f1(h*.34)} 0 0 1 0 {f1(h*.68)}a{f1(h*.5)} {f1(h*.5)} 0 0 0 0 {f1(-h*.68)}Z', darken(color, .2)); self.circle(x - h * .13, y - h * .72, h * .06, lighten(color, .3))
        else:
            for k, (a, b) in enumerate([(.18, .52), (.42, .74), (.64, 1)]):
                ww = w * (1 - k * .24)
                self.poly([(x - ww / 2, y - h * a), (x, y - h * b), (x + ww / 2, y - h * a)], color); self.poly([(x, y - h * b), (x + ww / 2, y - h * a), (x + ww * .08, y - h * a)], darken(color, .22))
        return self
    def water(self, y, color=None, h=None):
        color = color or self.c.land1; h = h or self.h - y
        self.rect(-2, y, self.w + 4, h + 4, self.grad(color, darken(color, .25)))
        for k in range(26):
            yy = y + 18 + (h - 30) * (k / 26) ** 1.1; ww = self.rnd.uniform(40, 150); xx = self.rnd.uniform(0, self.w)
            self.rect(xx, yy, ww, 6, lighten(color, .45), r=3, opacity=.55)
        return self
    def confetti(self, x, y, w, h, n=40, cols=None):
        cols = cols or [self.c.a, self.c.b, self.c.d, '#ffffff']
        for _ in range(n):
            cx, cy, z = x + self.rnd.random() * w, y + self.rnd.random() * h, self.rnd.uniform(8, 17)
            self.raw(f'<rect x="{f1(cx)}" y="{f1(cy)}" width="{f1(z)}" height="{f1(z*.55)}" rx="2" fill="{self.rnd.choice(cols)}" transform="rotate({self.rnd.randint(0,170)} {f1(cx)} {f1(cy)})"/>')
        return self

    # ---------- surfaces
    def panel(self, x, y, w, h, fill='#ffffff', r=28, shadow=14, edge=None):
        """A card or board with a flat offset shadow."""
        if shadow: self.rect(x + shadow * .6, y + shadow, w, h, NIGHT, r=r, opacity=.24)
        self.rect(x, y, w, h, fill, r=r)
        if edge: self.rect(x + 5, y + 5, w - 10, h - 10, 'none', r=max(0, r - 5), stroke=edge, sw=6)
        return self
    def table(self, y, color=None, front=None):
        """A table or stage edge across the picture."""
        color = color or self.c.land2
        self.rect(-2, y, self.w + 4, self.h - y + 4, color); self.rect(-2, y, self.w + 4, 16, lighten(color, .25)); return self.rect(-2, y + 70, self.w + 4, self.h - y, front or darken(color, .22))
    def ribbon(self, x, y, w, text, size=40, fill=None, color=None):
        """Banner with folded tails; x,y is the centre."""
        fill = fill or self.c.a; h = size * 1.7; a, b = x - w / 2, x + w / 2; t = h * .62; dk = darken(fill, .3)
        self.poly([(a - t, y - h * .32), (a + t * .4, y - h * .32), (a + t * .4, y + h * .68), (a - t, y + h * .68), (a - t * .55, y + h * .18)], dk)
        self.poly([(b + t, y - h * .32), (b - t * .4, y - h * .32), (b - t * .4, y + h * .68), (b + t, y + h * .68), (b + t * .55, y + h * .18)], dk)
        self.rect(a, y - h / 2, w, h, fill, r=6)
        return self.label(x, y, text, size=size, color=color or ink_on(fill), halo=None)

    # ---------- text
    def label(self, x, y, text, size=36, color=None, weight=700, anchor='middle', maxw=None, halo=None, lh=1.16, font=DISPLAY):
        """Text centred vertically on y. Wraps when maxw is given. halo: colour of an outline that lifts text off a busy ground."""
        size = max(size, 26); color = color or self.c.ink
        lines = wrap(text, size, maxw, weight, font) if maxw else str(text).split('\n')
        y0 = y - (len(lines) - 1) * size * lh / 2 + size * .345
        st = f' stroke="{halo}" stroke-width="{f1(size*.26)}" stroke-linejoin="round" paint-order="stroke"' if halo else ''
        for k, l in enumerate(lines):
            self.raw(f'<text x="{f1(x)}" y="{f1(y0+k*size*lh)}" font-family="{font}" font-size="{f1(size)}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}"{st}>{esc(l)}</text>')
        return self
    def tag(self, x, y, text, fill=None, size=32, color=None, pad=22, anchor='middle', shadow=6, r=None):
        """Pill label. x,y is its centre (or its left end with anchor='start'). Returns the pill width."""
        fill = fill or self.c.b; size = max(size, 26); w = text_w(text, size, 700) + pad * 2; h = size * 1.62
        x0 = x - w / 2 if anchor == 'middle' else (x if anchor == 'start' else x - w); r = h / 2 if r is None else r
        if shadow: self.rect(x0 + shadow * .5, y - h / 2 + shadow, w, h, NIGHT, r=r, opacity=.25)
        self.rect(x0, y - h / 2, w, h, fill, r=r); self.label(x0 + w / 2, y, text, size=size, color=color or ink_on(fill)); return w
    def speech(self, x, y, text, tail=(0, 120), size=34, maxw=420, fill='#ffffff', color=None, pad=30, think=False):
        """Speech bubble centred on x,y. tail = where it points, relative to the centre. think=True draws a thought bubble."""
        size = max(size, 26); lines = wrap(text, size, maxw, 700); w = max(text_w(l, size, 700) for l in lines) + pad * 2; h = len(lines) * size * 1.16 + pad * 1.5
        tx, ty = x + tail[0], y + tail[1]; r = min(h / 2, 36)
        def shape(dx, dy, col, op=None):
            self.raw(f'<g transform="translate({dx} {dy})"' + (f' opacity="{op}"' if op else '') + '>')
            if think:
                for k, q in enumerate((.62, .82, .97)): self.circle(x + tail[0] * q, y + tail[1] * q, 15 - k * 4, col)
            else:
                a = math.atan2(tail[1], tail[0]); px, py = -math.sin(a) * 24, math.cos(a) * 24; bx, by = x + tail[0] * .18, y + tail[1] * .18
                self.path(f'M{f1(bx+px)} {f1(by+py)}Q{f1((bx+tx)/2+px*.3)} {f1((by+ty)/2+py*.3)} {f1(tx)} {f1(ty)}Q{f1((bx+tx)/2-px*.6)} {f1((by+ty)/2-py*.6)} {f1(bx-px)} {f1(by-py)}Z', col)
            self.rect(x - w / 2, y - h / 2, w, h, col, r=r); self.raw('</g>')
        shape(6, 10, NIGHT, .22); shape(0, 0, fill)
        return self.label(x, y, '\n'.join(lines), size=size, color=color or ink_on(fill, dark=self.c.ink))
    def arrow(self, x1, y1, x2, y2, color=None, sw=14, curve=0, dash=None, head=None, both=False):
        """Bold arrow. curve bends it: positive bends left of travel, negative right (canvas units)."""
        color = color or self.c.a; dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1; nx, ny = dy / L, -dx / L
        cx, cy = (x1 + x2) / 2 + nx * curve, (y1 + y2) / 2 + ny * curve; hd = head or sw * 2.5
        def tip(px, py, fx, fy):
            a = math.atan2(py - fy, px - fx); return [(px, py), (px - hd * math.cos(a - .5), py - hd * math.sin(a - .5)), (px - hd * math.cos(a + .5), py - hd * math.sin(a + .5))], a
        p, a = tip(x2, y2, cx, cy); ex, ey = x2 - hd * .7 * math.cos(a), y2 - hd * .7 * math.sin(a); sx, sy = x1, y1
        if both: q, b = tip(x1, y1, cx, cy); sx, sy = x1 - hd * .7 * math.cos(b), y1 - hd * .7 * math.sin(b)
        self.path(f'M{f1(sx)} {f1(sy)}Q{f1(cx)} {f1(cy)} {f1(ex)} {f1(ey)}', stroke=color, sw=sw, dash=dash, cap='butt' if dash else 'round')
        self.poly(p, color, color, sw * .35)
        if both: self.poly(q, color, color, sw * .35)
        return self

    # ---------- props from the MIT-licensed Fluent flat set (3,168 names; see props_index.txt)
    def prop(self, name, x, y, size=160, flip=False, rotate=0, shadow=False, opacity=None):
        """x,y = centre. shadow=True adds a flat ground shadow under it."""
        if name not in PROPS:
            import difflib; raise KeyError(f'no prop "{name}". Close: {difflib.get_close_matches(name, PROPS, 6, .4)}')
        if shadow: self.ellipse(x, y + size * .47, size * .42, size * .07, NIGHT, opacity=.22)
        k = size / 32; b = PROPS[name]
        i = self._id('p'); b = b.replace('id="', f'id="{i}').replace('url(#', f'url(#{i}').replace('href="#', f'href="#{i}')
        return self.raw(f'<g transform="translate({f1(x)} {f1(y)}) rotate({f1(rotate)}) scale({"-" if flip else ""}{k:.3f} {k:.3f}) translate(-16 -16)"' + (f' opacity="{opacity}"' if opacity is not None else '') + f'>{b}</g>')

    # ---------- Chip, the guide (modelled on an H200 module: one die, six memory stacks)
    def chip(self, x, y, size=240, pose='stand', mood='happy', color=None, shoes=None, flip=False, hat=None, rotate=0, shadow=True, hold=None, arms=True, look=None):
        """x,y = centre of the body; the figure reaches about 0.95*size above/below with arms and legs.
        pose: stand point point_up wave cheer think hold carry read run sit shrug push pull
        mood: happy joy wow think sad focus wink sleep worried
        hat: detective chef hardhat grad beret headset party cowboy explorer doctor crown beanie cap
        hold: a prop name placed in the hands for 'hold', 'carry', 'read'
        arms=False leaves the arms out so that you can draw your own with arm() and glove(). look=(dx,dy), up to about 6, turns the eyes."""
        col = color or self.c.a; sh = shoes or self.c.d; k = size / 200; dk = darken(col, .25); lt = lighten(col, .3); arm = darken(col, .12)
        if shadow: self.ellipse(x, y + 160 * k, 120 * k, 17 * k, NIGHT, opacity=.22)
        A = {  # elbow, hand for left and right
            'stand': ((-140, 40, -132, 92), (140, 40, 132, 92)), 'point': ((-142, 46, -104, 74), (150, 20, 206, -10)), 'point_up': ((-142, 46, -104, 74), (150, -10, 160, -96)),
            'wave': ((-140, 40, -132, 92), (160, -6, 158, -92)), 'cheer': ((-160, -10, -152, -100), (160, -10, 152, -100)), 'think': ((-138, 66, -52, 84), (150, 74, 62, 60)),
            'hold': ((-158, -20, -92, -134), (158, -20, 92, -134)), 'carry': ((-140, 60, -58, 92), (140, 60, 58, 92)), 'read': ((-138, 70, -66, 78), (138, 70, 66, 78)),
            'run': ((-150, 10, -168, 62), (152, 40, 176, -8)), 'sit': ((-138, 56, -120, 98), (138, 56, 120, 98)), 'shrug': ((-150, 40, -186, -6), (150, 40, 186, -6)),
            'push': ((140, 56, 190, 30), (150, 16, 204, -8)), 'pull': ((-150, 30, -206, 14), (-140, 62, -196, 46))}[pose]
        L = {'run': (((-34, 96), (-84, 128), (-112, 104)), ((34, 96), (72, 118), (66, 152))), 'sit': (((-36, 96), (-56, 118), (-96, 118)), ((36, 96), (56, 118), (96, 118)))}.get(pose, (((-38, 96), (-40, 122), (-42, 148)), ((38, 96), (40, 122), (42, 148))))
        with self.at(x, y, k, rotate, flip):
            # legs and shoes
            for (p, q, r) in L:
                self.path(f'M{p[0]} {p[1]}Q{q[0]} {q[1]} {r[0]} {r[1]}', stroke=arm, sw=17)
                d = 1 if r[0] > 0 or pose == 'run' else -1
                self.path(f'M{r[0]-20*d} {r[1]+12}a24 22 0 0 {1 if d>0 else 0} {48*d} 0Z', sh); self.rect(min(r[0] - 22 * d, r[0] + 30 * d), r[1] + 9, 52, 8, darken(sh, .3), r=4)
            back = pose in ('push', 'pull', 'think')
            want_arms = arms
            def arms():
                if not want_arms: return
                for (ex, ey, hx, hy) in A:
                    sx = -96 if (hx < 0 and ex < 0) else 96
                    self.path(f'M{sx} 18Q{ex} {ey} {hx} {hy}', stroke=arm, sw=17); self.circle(hx, hy, 17, '#ffffff'); self.path(f'M{hx-6} {hy+16.5}a17 17 0 0 0 {22.5} {-14}', stroke='#d9d3ee', sw=5)
            if not back and pose not in ('carry', 'read'): arms()
            # pins
            for v in (-58, -20, 20, 58):
                self.rect(v - 9, -116, 18, 26, '#f3d27a', r=5); self.rect(v + 2, -116, 7, 26, '#d9a83c', r=3)
            for v in (-52, 52):
                self.rect(-116, v - 9, 24, 18, '#f3d27a', r=5); self.rect(92, v - 9, 24, 18, '#d9a83c', r=5)
            # board
            self.rect(-100, -100, 200, 200, col, r=42)
            self.path('M100 -20V58a42 42 0 0 1 -42 42H-58a42 42 0 0 1 -38 -24C-40 92 70 84 100 -20Z', dk, opacity=.75)
            self.path('M-84 -50a36 36 0 0 1 34 -36', stroke=lt, sw=9)
            # six memory stacks
            for sx in (-1, 1):
                for j in range(3):
                    X, Y = (-88 if sx < 0 else 62), -56 + j * 39
                    self.rect(X, Y, 26, 32, '#2b2150', r=6); self.rect(X + 4, Y + 5, 18, 5, '#7d6fc0', r=2.5); self.rect(X + 4, Y + 14, 18, 4, '#51458c', r=2)
            # die = face
            self.rect(-56, -68, 112, 136, '#efeaff', r=22); self.path('M56 -20V46a22 22 0 0 1 -22 22H-34a22 22 0 0 1 -20 -13C-10 66 44 40 56 -20Z', '#d3c8f5'); self.path('M-46 -40a16 16 0 0 1 16 -17', stroke='#ffffff', sw=7)
            # face
            e = NIGHT
            gaze = look
            def eye(cx, cy, rx=11, ry=16, look=(0, 0)):
                look = gaze or look
                self.ellipse(cx + look[0], cy + look[1], rx, ry, e); self.circle(cx + look[0] - rx * .32, cy + look[1] - ry * .4, rx * .38, '#ffffff')
            if mood in ('happy', 'joy', 'worried', 'sad'): eye(-23, -14); eye(23, -14)
            if mood == 'wow': eye(-24, -16, 14, 19); eye(24, -16, 14, 19)
            if mood == 'think': eye(-22, -18, look=(5, -5)); eye(24, -18, look=(5, -5)); self.path('M12 -46q14 -8 26 -1', stroke=e, sw=5)
            if mood == 'focus':
                eye(-23, -12, 11, 11); eye(23, -12, 11, 11); self.path('M-38 -30l26 6M38 -30l-26 6', stroke=e, sw=6)
            if mood == 'wink': eye(-23, -14); self.path('M12 -12q11 -10 22 0', stroke=e, sw=6)
            if mood == 'sleep': self.path('M-34 -12q11 9 22 0M12 -12q11 9 22 0', stroke=e, sw=6)
            if mood in ('sad', 'worried'): self.path('M-38 -38l22 -8M38 -38l-22 -8', stroke=e, sw=5)
            m = {'happy': ('M-18 18q18 20 36 0', 0), 'joy': ('M-22 14h44q-2 27 -22 27t-22 -27Z', 1), 'wow': ('M-10 28a10 13 0 1 0 20 0a10 13 0 1 0 -20 0Z', 1), 'think': ('M-12 26q12 -7 24 -2', 0), 'sad': ('M-15 32q15 -15 30 0', 0), 'focus': ('M-12 24h24', 0), 'wink': ('M-16 16q20 22 34 -2', 0), 'sleep': ('M-7 24a7 6 0 1 0 14 0a7 6 0 1 0 -14 0Z', 1), 'worried': ('M-16 28q8 -9 16 0t16 0', 0)}[mood]
            self.path(m[0], '#7a1f4a' if m[1] else 'none', e if not m[1] else None, 6)
            if mood == 'joy': self.path('M-11 36q11 -9 22 0q-4 5 -11 5t-11 -5Z', '#ff8fa8')
            self.ellipse(-40, 10, 9, 6, '#ff9fb8', opacity=.8); self.ellipse(40, 10, 9, 6, '#ff9fb8', opacity=.8)
            if hat: self._hat(hat)
            if hold and pose in ('carry', 'read'): self.prop(hold, 0, 70, 120)
            if back or pose in ('carry', 'read'): arms()
            if hold and pose == 'hold': self.prop(hold, 0, -190, 130)
        return self
    def hands(self, x, y, size=240, pose='stand', flip=False, rotate=0):
        """Where Chip's two gloves are for the same x,y,size,pose,flip: [(x,y),(x,y)] left then right. Draw the held object there, then glove() on top."""
        P = {'stand': ((-132, 92), (132, 92)), 'point': ((-104, 74), (206, -10)), 'point_up': ((-104, 74), (160, -96)), 'wave': ((-132, 92), (158, -92)), 'cheer': ((-152, -100), (152, -100)), 'think': ((-52, 84), (62, 60)), 'hold': ((-92, -134), (92, -134)), 'carry': ((-58, 92), (58, 92)), 'read': ((-66, 78), (66, 78)), 'run': ((-168, 62), (176, -8)), 'sit': ((-120, 98), (120, 98)), 'shrug': ((-186, -6), (186, -6)), 'push': ((190, 30), (204, -8)), 'pull': ((-206, 14), (-196, 46))}[pose]
        k = size / 200; a = math.radians(rotate); q = [((-hx if flip else hx) * k, hy * k) for hx, hy in P]; return sorted((x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u, v in q)
    def arm(self, x1, y1, bx, by, x2, y2, size=240, color=None):
        """One Chip arm in the right thickness from shoulder (x1,y1) through bend point (bx,by) to the hand (x2,y2). Use the same colour as Chip. Finish with glove(x2,y2,size).
        Shoulders of a chip at x,y: about x-0.48*size and x+0.48*size, at y+0.09*size."""
        return self.path(f'M{f1(x1)} {f1(y1)}Q{f1(bx)} {f1(by)} {f1(x2)} {f1(y2)}', stroke=darken(color or self.c.a, .12), sw=17 * size / 200)
    def glove(self, x, y, size=240):
        """A white glove drawn over a held object, so Chip really grips it. Use positions from hands()."""
        k = size / 200; self.circle(x, y, 17 * k, '#ffffff'); return self.path(f'M{f1(x-6*k)} {f1(y+16.5*k)}a{f1(17*k)} {f1(17*k)} 0 0 0 {f1(22.5*k)} {f1(-14*k)}', stroke='#d9d3ee', sw=5 * k)
    def _hat(self, h):
        a, b, d = self.c.a, self.c.b, self.c.d
        if h == 'detective':
            self.ellipse(0, -100, 112, 17, '#6b4a34'); self.path('M-66 -104C-64 -170 64 -170 66 -104Z', '#8a6244'); self.path('M10 -153C50 -150 64 -130 66 -104H20Z', '#6b4a34'); self.rect(-67, -118, 134, 16, '#3d2a20', r=4)
        elif h == 'chef':
            self.rect(-56, -140, 112, 46, '#ffffff', r=8); self.circle(-44, -156, 34, '#ffffff'); self.circle(44, -156, 34, '#e4def5'); self.circle(0, -172, 42, '#ffffff'); self.rect(-56, -112, 112, 14, '#d9d3ee', r=4)
        elif h == 'hardhat':
            self.path('M-82 -98C-82 -178 82 -178 82 -98Z', '#ffc21f'); self.path('M20 -156C62 -146 82 -124 82 -98H40Z', '#e39a0c'); self.rect(-104, -104, 208, 16, '#ffd95e', r=8); self.rect(-12, -166, 24, 64, '#ffe48f', r=8)
        elif h == 'grad':
            self.path('M-54 -128V-96Q0 -78 54 -96V-128Z', '#2b2150'); self.poly([(-112, -132), (0, -168), (112, -132), (0, -96)], '#3f3180'); self.path('M0 -132L78 -122V-78', stroke=b, sw=6); self.circle(78, -74, 9, b)
        elif h == 'beret':
            self.path('M-92 -104C-96 -160 30 -176 84 -130C98 -116 84 -98 60 -100Z', '#d7263d'); self.path('M30 -152C70 -142 98 -120 60 -100L10 -102Z', '#a5162f'); self.circle(2, -160, 9, '#a5162f')
        elif h == 'headset':
            self.path('M-104 -20C-116 -150 116 -150 104 -20', stroke='#2b2150', sw=14); self.rect(-124, -34, 30, 60, b, r=13); self.rect(94, -34, 30, 60, darken(b, .15), r=13); self.path('M-108 26Q-104 74 -52 64', stroke='#2b2150', sw=8); self.circle(-48, 62, 10, d)
        elif h == 'party':
            self.poly([(-46, -98), (0, -206), (46, -98)], d); self.poly([(0, -206), (46, -98), (14, -98)], darken(d, .2)); self.circle(-10, -128, 8, b); self.circle(12, -152, 7, '#ffffff'); self.circle(18, -114, 8, a); self.circle(0, -208, 14, b)
        elif h == 'cowboy':
            self.path('M-132 -112Q-70 -84 0 -90T132 -112Q104 -78 0 -76T-132 -112Z', '#8a4b2a'); self.path('M-62 -94C-66 -172 -34 -176 0 -154C34 -176 66 -172 62 -94Z', '#b06a3b'); self.path('M8 -156C38 -176 66 -170 62 -94H26Z', '#8a4b2a'); self.rect(-62, -110, 124, 14, '#5a2d1a', r=4)
        elif h == 'explorer':
            self.ellipse(0, -100, 122, 18, '#c9a066'); self.path('M-70 -102C-70 -176 70 -176 70 -102Z', '#e6c48c'); self.path('M16 -157C54 -150 70 -128 70 -102H30Z', '#c9a066'); self.rect(-70, -118, 140, 15, '#7a5230', r=4)
        elif h == 'doctor':
            self.path('M-98 -86Q0 -128 98 -86', stroke='#ffffff', sw=15); self.circle(0, -116, 26, '#cfd8f5'); self.circle(0, -116, 10, '#5f6fb5'); self.path('M-16 -130a22 22 0 0 1 14 -8', stroke='#ffffff', sw=6)
        elif h == 'crown':
            self.path('M-66 -92L-78 -164L-34 -128L0 -176L34 -128L78 -164L66 -92Z', '#ffc21f'); self.path('M34 -128L78 -164L66 -92H20Z', '#e39a0c'); self.circle(0, -112, 9, a); self.circle(-38, -110, 7, d); self.circle(38, -110, 7, d)
        elif h == 'beanie':
            self.path('M-84 -90C-88 -176 88 -176 84 -90Z', d); self.path('M20 -154C70 -140 86 -116 84 -90H44Z', darken(d, .22)); self.rect(-92, -106, 184, 26, lighten(d, .3), r=12); self.circle(0, -164, 19, '#ffffff')
        elif h == 'cap':
            self.path('M-82 -92C-84 -170 84 -170 82 -92Z', a if a != self.c.a else d); self.path('M60 -98Q150 -104 160 -82Q110 -78 60 -84Z', darken(d, .25)); self.circle(0, -152, 8, '#ffffff')

    # ---------- machines and diagrams
    def gpu(self, x, y, w=300, kind='H200', board=None):
        """A top view of a GPU module; x,y = centre. kind H100/H200: 1 die + 6 memory stacks; B200/B300: 2 dies + 8 stacks."""
        k = w / 300; col = board or self.c.land3
        with self.at(x, y, k):
            self.rect(-142, -96, 300, 210, NIGHT, r=18, opacity=.25); self.rect(-150, -105, 300, 210, col, r=18); self.path('M-140 -84a12 12 0 0 1 12 -12', stroke=lighten(col, .4), sw=6)
            for j in range(9): self.rect(-126 + j * 29, 88, 18, 12, '#f3d27a', r=3); self.rect(-126 + j * 29, -100, 18, 12, '#f3d27a', r=3)
            two = kind[0] == 'B'
            dies = [(-62, 58), (4, 58)] if two else [(-46, 92)]
            for dx, dw in dies:
                self.rect(dx, -62, dw, 124, self.grad('#f7f4ff', '#c4b8f0', angle=45), r=7); self.path(f'M{dx+8} -50L{dx+dw-20} -50', stroke='#ffffff', sw=5)
            n = 4 if two else 3; hh = 120 / n - 6
            for sx in (-1, 1):
                for j in range(n):
                    X = -124 if sx < 0 else (74 if two else 62); W = 44
                    
                    if kind == 'H100' and sx > 0 and j == n - 1: self.rect(X + 2, -60 + j * (hh + 7), W - 4, hh - 4, 'none', r=5, stroke=lighten(col, .3), sw=3); continue   # an H100 uses five of its six memory places
                    self.rect(X, -62 + j * (hh + 7), W, hh, '#2b2150', r=5); self.rect(X + 6, -56 + j * (hh + 7), W - 12, 4, '#8d7fd6', r=2)
        return self
    def rack(self, x, y, w=150, h=420, color='#2b2150', lights=None):
        """Server rack; x,y = top left."""
        lights = lights or [self.c.b, self.c.d, self.c.a]
        self.poly([(x + w, y), (x + w + w * .22, y - w * .14), (x + w + w * .22, y + h - w * .14), (x + w, y + h)], darken(color, .4)); self.poly([(x, y), (x + w * .22, y - w * .14), (x + w * 1.22, y - w * .14), (x + w, y)], lighten(color, .28))
        self.rect(x, y, w, h, color, r=6); n = max(3, int(h / 46)); u = (h - 20) / n
        for j in range(n):
            yy = y + 12 + j * u; self.rect(x + 12, yy, w - 24, u - 9, lighten(color, .13), r=5); self.rect(x + 20, yy + u * .26, w * .36, 6, lighten(color, .34), r=3)
            for q in range(3): self.circle(x + w - 26 - q * 17, yy + (u - 9) / 2, 5, lights[(j + q) % len(lights)])
        return self
    def doc(self, x, y, w=150, h=190, color='#ffffff', lines=6, accent=None, rotate=0):
        """A sheet of paper with text lines; x,y = centre."""
        accent = accent or self.c.a
        with self.at(x, y, 1, rotate):
            self.rect(-w / 2 + 7, -h / 2 + 10, w, h, NIGHT, r=10, opacity=.22); self.path(f'M{-w/2+10} {-h/2}H{w/2-w*.24}L{w/2} {-h/2+w*.24}V{h/2-10}a10 10 0 0 1 -10 10H{-w/2+10}a10 10 0 0 1 -10 -10V{-h/2+10}a10 10 0 0 1 10 -10Z', color); self.path(f'M{w/2-w*.24} {-h/2}V{-h/2+w*.24}H{w/2}Z', darken(color, .16))
            self.rect(-w * .36, -h * .36, w * .38, h * .055, accent, r=4)
            for j in range(lines): self.rect(-w * .36, -h * .22 + j * h * .6 / lines, w * (.72 if j % 3 != 2 else .48), h * .035, darken(color, .24), r=3)
        return self
    def screen(self, x, y, w=420, h=280, fill='#ffffff', bezel=NIGHT, stand=True):
        """Monitor; x,y = top left of the display area. Draw your content on top afterwards."""
        if stand: self.poly([(x + w * .42, y + h), (x + w * .58, y + h), (x + w * .62, y + h + 62), (x + w * .38, y + h + 62)], lighten(bezel, .25)); self.rect(x + w * .28, y + h + 56, w * .44, 16, lighten(bezel, .38), r=8)
        self.rect(x - 16 + 8, y - 16 + 13, w + 32, h + 32, NIGHT, r=22, opacity=.25); self.rect(x - 16, y - 16, w + 32, h + 32, bezel, r=22); return self.rect(x, y, w, h, fill, r=8)
    def tile(self, x, y, w=150, prop=None, bg=None, noise=0, border='#ffffff', n=9):
        """A small picture card (top left x,y). prop = what it shows. noise 0..1 covers it with random coloured pixels (for diffusion, masking)."""
        bg = bg or self.c.sky[2]; self.rect(x - 7 + 5, y - 7 + 9, w + 14, w + 14, NIGHT, r=14, opacity=.22); self.rect(x - 7, y - 7, w + 14, w + 14, border, r=14)
        cp = self.clip(f'<rect x="{f1(x)}" y="{f1(y)}" width="{w}" height="{w}" rx="8"/>')
        self.raw(f'<g clip-path="{cp}">'); self.rect(x, y, w, w, bg)
        if prop: self.prop(prop, x + w / 2, y + w * .54, w * .8)
        if noise:
            u = w / n; cols = [self.c.a, self.c.b, self.c.d, self.c.sky[0], self.c.sky[1], '#ffffff', self.c.land3]
            for i in range(n):
                for j in range(n):
                    if self.rnd.random() < noise: self.rect(x + i * u, y + j * u, u + .6, u + .6, self.rnd.choice(cols))
        return self.raw('</g>')
    def tokens(self, x, y, words, size=34, cols=None, gap=12, fill=None):
        """A row of word tiles starting at left x, centred on y. Returns list of (centre x, width)."""
        cols = cols or [self.c.a, self.c.b, self.c.d, lighten(self.c.sky[1], .25)]; out = []; size = max(size, 26)
        for i, t in enumerate(words):
            w = max(text_w(t, size, 700) + size * .9, size * 1.5); h = size * 1.7; f = fill or cols[i % len(cols)]
            self.rect(x + 4, y - h / 2 + 7, w, h, NIGHT, r=12, opacity=.22); self.rect(x, y - h / 2, w, h, f, r=12); self.label(x + w / 2, y, t, size=size, color=ink_on(f)); out.append((x + w / 2, w)); x += w + gap
        return out
    def net(self, x, y, w, h, layers=(4, 6, 6, 3), cols=None, r=20, link=None, lw=3, active=None):
        """Neural network in the box x,y,w,h. Returns the node positions per layer."""
        cols = cols or [self.c.b, self.c.a, self.c.d, self.c.b]; link = link or lighten(self.c.ink, .35); pos = []
        for i, n in enumerate(layers):
            X = x + (w * i / (len(layers) - 1) if len(layers) > 1 else w / 2); pos.append([(X, y + h * (j + .5) / n) for j in range(n)])
        d = ''.join(f'M{f1(a)} {f1(b)}L{f1(c)} {f1(e)}' for A, B in zip(pos, pos[1:]) for a, b in A for c, e in B); self.path(d, stroke=link, sw=lw, opacity=.45)
        for i, L in enumerate(pos):
            for (a, b) in L:
                q = cols[i % len(cols)]; self.circle(a + 3, b + 5, r, NIGHT, opacity=.22); self.circle(a, b, r, q); self.path(f'M{f1(a-r*.55)} {f1(b-r*.2)}a{f1(r*.6)} {f1(r*.6)} 0 0 1 {f1(r*.5)} {f1(-r*.42)}', stroke=lighten(q, .55), sw=r * .2)
        return pos
    def grid(self, x, y, cols, rows, cell=36, color=None, fn=None, gap=4, r=5):
        """Heat grid. fn(col,row) returns 0..1 (blend from pale to colour) or a colour string."""
        color = color or self.c.a; pale = lighten(color, .82)
        for i in range(cols):
            for j in range(rows):
                v = fn(i, j) if fn else self.rnd.random(); self.rect(x + i * cell, y + j * cell, cell - gap, cell - gap, v if isinstance(v, str) else mix(pale, color, max(0, min(1, v))), r=r)
        return self
    def bars(self, x, y, w, h, data, cols=None, size=30, unit='', maxv=None, labels=True, gap=.34, ink=None):
        """Simple bar chart standing on baseline y+h. data: [(name, value)]. Use REAL numbers from the paper only."""
        n = len(data); bw = w / n; mv = maxv or max(v for _, v in data); cols = cols or [self.c.a, self.c.b, self.c.d]; ink = ink or self.c.ink
        for i, (t, v) in enumerate(data):
            bh = h * v / mv; X = x + i * bw + bw * gap / 2; W = bw * (1 - gap); q = cols[i % len(cols)]; rr = min(14, bh / 2)
            self.path(f'M{f1(X)} {f1(y+h)}V{f1(y+h-bh+rr)}a{rr} {rr} 0 0 1 {rr} {-rr}H{f1(X+W-rr)}a{rr} {rr} 0 0 1 {rr} {rr}V{f1(y+h)}Z', q); self.rect(X + W * .78, y + h - bh + rr, W * .22, max(0, bh - rr), darken(q, .2))
            if labels: self.label(X + W / 2, y + h - bh - size * .8, f'{v:g}{unit}', size=size, color=ink)
            if t: self.label(X + W / 2, y + h + size * .95, t, size=max(26, size * .86), color=ink, maxw=bw * .98)
        return self.line(x, y + h, x + w, y + h, ink, 5)
    def magnifier(self, x, y, r=120, handle=135, glass='#ffffff', rim=None, opacity=.28):
        """Big magnifying glass centred on x,y; handle = angle in degrees (135 = lower left, 45 = lower right). Draw what it shows first."""
        rim = rim or self.c.ink; a = math.radians(handle); x1, y1, x2, y2 = x + math.cos(a) * r * 1.08, y + math.sin(a) * r * 1.08, x + math.cos(a) * r * 2.05, y + math.sin(a) * r * 2.05
        self.line(x1, y1, x2, y2, rim, r * .3); self.line(x1 + (x2 - x1) * .35, y1 + (y2 - y1) * .35, x2, y2, self.c.a, r * .2)
        self.circle(x, y, r, glass, opacity=opacity); self.circle(x, y, r, 'none', stroke=rim, sw=r * .15); return self.path(f'M{f1(x-r*.62)} {f1(y-r*.2)}A{f1(r*.66)} {f1(r*.66)} 0 0 1 {f1(x-r*.1)} {f1(y-r*.65)}', stroke='#ffffff', sw=r * .1)
    def gear(self, x, y, r=70, color=None, teeth=10, hole=None):
        color = color or self.c.b
        for q, (dx, dy) in ((darken(color, .28), (r * .07, r * .11)), (color, (0, 0))):
            d = ''
            for t in range(teeth):
                for f, m in ((-.30, .82), (-.19, 1), (.19, 1), (.30, .82)):
                    a = 2 * math.pi * (t + f) / teeth; d += ('M' if not d else 'L') + f'{f1(x+dx+r*m*math.cos(a))} {f1(y+dy+r*m*math.sin(a))}'
            self.path(d + 'Z', q)
        return self.circle(x, y, r * .34, hole or lighten(color, .6))
    def burst(self, x, y, r=90, color=None, n=14, inner=.76):
        """Starburst sticker, good behind a big number."""
        color = color or self.c.b; pts = []
        for i in range(n * 2): a = math.pi * i / n; q = r if i % 2 == 0 else r * inner; pts.append((x + q * math.cos(a), y + q * math.sin(a)))
        self.poly([(a + r * .06, b + r * .1) for a, b in pts], NIGHT, opacity=.22); return self.poly(pts, color)
    def book(self, x, y, w=300, color=None, page='#fffdf5'):
        """Open book lying flat; x,y = centre of the spine."""
        color = color or self.c.a; h = w * .56; self.path(f'M{f1(x-w/2-10)} {f1(y-h*.42)}H{f1(x+w/2+10)}V{f1(y+h*.56)}H{f1(x-w/2-10)}Z', color)
        for sx in (-1, 1):
            self.path(f'M{f1(x)} {f1(y-h*.36)}Q{f1(x+sx*w*.26)} {f1(y-h*.6)} {f1(x+sx*w/2)} {f1(y-h*.44)}V{f1(y+h*.44)}Q{f1(x+sx*w*.26)} {f1(y+h*.3)} {f1(x)} {f1(y+h*.5)}Z', page if sx < 0 else darken(page, .07))
            for j in range(5): self.path(f'M{f1(x+sx*w*.07)} {f1(y-h*.24+j*h*.13)}Q{f1(x+sx*w*.26)} {f1(y-h*.40+j*h*.13)} {f1(x+sx*w*.44)} {f1(y-h*.29+j*h*.13)}', stroke=darken(page, .3), sw=max(3, w * .012))
        return self
    def road(self, pts, color='#4a3f73', sw=90, mark='#ffffff'):
        """Road or path through points [(x,y),...] (smooth)."""
        d = f'M{f1(pts[0][0])} {f1(pts[0][1])}'
        for i in range(1, len(pts)):
            (x0, y0), (x1, y1) = pts[i - 1], pts[i]; d += f'C{f1((x0+x1)/2)} {f1(y0)} {f1((x0+x1)/2)} {f1(y1)} {f1(x1)} {f1(y1)}'
        self.path(d, stroke=darken(color, .3), sw=sw + 12); self.path(d, stroke=color, sw=sw); return self.path(d, stroke=mark, sw=max(5, sw * .07), dash=f'{f1(sw*.36)} {f1(sw*.3)}', cap='butt') if mark else self
    def stars(self, counts, x0=0, y0=0, x1=None, y1=None, floor=None, r=None, avoid=(), seed=1):
        """Exactly one star per GPU. counts: {'H200': 384, ...}. floor(x) = lowest y allowed at x. avoid: [(x,y,w,h)] boxes kept clear.
        Returns the number drawn."""
        x1 = x1 or self.w; y1 = y1 or self.h; R = random.Random(f'{self.key}{seed}'); N = sum(counts.values()); fl = floor or (lambda x: y1)
        ok = lambda x, y: y < fl(x) and not any(a <= x <= a + w and b <= y <= b + h for a, b, w, h in avoid)
        hit = sum(ok(x0 + R.random() * (x1 - x0), y0 + R.random() * (y1 - y0)) for _ in range(6000)) / 6000; area = max(1, hit * (x1 - x0) * (y1 - y0)); st = math.sqrt(area / N)
        while True:
            pts = []; j = 0; y = y0 + st * .5
            while y < y1:
                x = x0 + st * (.25 if j % 2 else .75)
                while x < x1:
                    X, Y = x + R.uniform(-.34, .34) * st, y + R.uniform(-.34, .34) * st
                    if x0 + 6 < X < x1 - 6 and Y > y0 + 6 and ok(X, Y): pts.append((X, Y))
                    x += st
                y += st * .87; j += 1
            if len(pts) >= N: break
            st *= .985
        R.shuffle(pts); pts = pts[:N]; r = r or max(2.6, min(13, st * .24)); i = 0
        for k, n in counts.items():
            q = GPU_COL[k]; d = ''
            for (X, Y) in pts[i:i + n]:
                z = r * R.uniform(.75, 1.3); e = z * .3; d += f'M{f1(X)} {f1(Y-z)}L{f1(X+e)} {f1(Y-e)}L{f1(X+z)} {f1(Y)}L{f1(X+e)} {f1(Y+e)}L{f1(X)} {f1(Y+z)}L{f1(X-e)} {f1(Y+e)}L{f1(X-z)} {f1(Y)}L{f1(X-e)} {f1(Y-e)}Z'
            self.raw(f'<path d="{d}" fill="{q}" data-stars="{k}:{n}"/>'); i += n
        return N

    # ---------- ready-made settings
    def room(self, wall=None, floor=None, y=700, skirting=True, pattern=None):
        """Indoor scene: wall, floor from y down. pattern: None | 'stripes' | 'dots' | 'panels'"""
        wall = wall or self.c.sky[2]; floor = floor or self.c.land1
        self.rect(-2, -2, self.w + 4, y + 4, wall)
        if pattern == 'stripes':
            for k in range(0, self.w, 120): self.rect(k, 0, 60, y, darken(wall, .06))
        if pattern == 'dots': self.dots(0, 20, self.w, y - 60, darken(wall, .14), step=70, r=7, opacity=.5)
        if pattern == 'panels':
            for k in range(40, self.w, 260): self.rect(k, y - 210, 200, 150, 'none', r=10, stroke=darken(wall, .12), sw=7)
        self.rect(-2, y, self.w + 4, self.h - y + 4, self.grad(floor, darken(floor, .2)))
        if skirting: self.rect(-2, y - 22, self.w + 4, 24, lighten(wall, .5)); self.rect(-2, y - 2, self.w + 4, 6, darken(floor, .3))
        return self
    def window(self, x, y, w=260, h=300, view=None):
        """Window on a wall (top left x,y) with a small landscape outside."""
        v = view or self.c.sky; self.rect(x - 14, y - 14, w + 28, h + 28, '#ffffff', r=12); cp = self.clip(f'<rect x="{x}" y="{y}" width="{w}" height="{h}"/>')
        self.raw(f'<g clip-path="{cp}">'); self.rect(x, y, w, h, self.grad(v[0], v[1], v[2])); self.circle(x + w * .72, y + h * .28, w * .11, '#fff3c4'); self.path(f'M{x} {y+h*.78}Q{x+w*.3} {y+h*.55} {x+w*.6} {y+h*.76}T{x+w} {y+h*.7}V{y+h}H{x}Z', self.c.land2); self.raw('</g>')
        self.rect(x + w / 2 - 6, y, 12, h, '#ffffff'); self.rect(x, y + h / 2 - 6, w, 12, '#ffffff'); return self.rect(x - 30, y + h + 12, w + 60, 20, '#e8e0f7', r=6)
    def stage(self, curtain=None, floor='#b06a3b', y=760, spot=True):
        """Theatre stage with curtains and a spotlight."""
        q = curtain or self.c.a; self.rect(-2, -2, self.w + 4, self.h + 4, darken(q, .62))
        if spot: self.poly([(self.w * .5 - 60, -10), (self.w * .5 + 60, -10), (self.w * .80, y + 60), (self.w * .20, y + 60)], '#fff3c4', opacity=.20)
        self.rect(-2, y, self.w + 4, self.h - y + 4, floor)
        for k in range(0, self.w, 160): self.line(k, y, k - 60, self.h, darken(floor, .22), 5)
        if spot: self.ellipse(self.w / 2, y + 96, self.w * .30, 62, '#fff3c4', opacity=.42)
        for side in (0, 1):
            for k in range(5):
                x = k * 52 if not side else self.w - 52 - k * 52; self.path(f'M{x} -5H{x+54}V{y+36}q-27 {26} -54 0Z', q if k % 2 == 0 else darken(q, .2))
        for k in range(11): x = k * self.w / 10; self.path(f'M{f1(x-84)} -5H{f1(x+84)}V56q-84 92 -168 0Z', lighten(q, .1) if k % 2 else q)
        return self.rect(-2, -2, self.w + 4, 26, self.c.b)
    def underwater(self, top=None, bottom=None, sand='#f3d59a', bubbles=26):
        top = top or self.c.sky[2]; bottom = bottom or self.c.sky[0]; self.rect(-2, -2, self.w + 4, self.h + 4, self.grad(top, self.c.sky[1], bottom))
        for k in range(6): x = 120 + k * 270; self.poly([(x, -5), (x + 90, -5), (x - 120, self.h), (x - 330, self.h)], '#ffffff', opacity=.09)
        self.hills(self.h - 110, sand, amp=20, n=4)
        for _ in range(bubbles): a, b, r = self.rnd.uniform(20, self.w - 20), self.rnd.uniform(30, self.h - 190), self.rnd.uniform(5, 18); self.circle(a, b, r, '#ffffff', opacity=.22); self.circle(a - r * .3, b - r * .3, r * .25, '#ffffff', opacity=.8)
        return self
    def space(self, *cols, n=150):
        cols = cols or (darken(self.c.sky[0], .55), self.c.sky[0], self.c.sky[1]); self.rect(-2, -2, self.w + 4, self.h + 4, self.grad(*cols))
        self.raw('<g fill="#ffffff">' + ''.join(f'<circle cx="{f1(self.rnd.uniform(0,self.w))}" cy="{f1(self.rnd.uniform(0,self.h))}" r="{f1(self.rnd.uniform(1.2,4))}" opacity="{f1(self.rnd.uniform(.4,1))}"/>' for _ in range(n)) + '</g>'); return self
    def planet(self, x, y, r=120, color=None, ring=None, bands=True):
        color = color or self.c.a; cp = self.clip(f'<circle cx="{x}" cy="{y}" r="{r}"/>')
        if ring: self.path(f'M{x-r*1.7} {y+r*.35}A{r*1.75} {r*.5} -12 0 1 {x+r*1.7} {y-r*.35}', stroke=ring, sw=r * .16)
        self.raw(f'<g clip-path="{cp}">'); self.rect(x - r, y - r, 2 * r, 2 * r, color)
        if bands:
            for k, (p, q) in enumerate(((-.62, .16), (-.2, .22), (.3, .14), (.62, .2))): self.rect(x - r, y + p * r, 2 * r, q * r, (lighten if k % 2 else darken)(color, .16))
        self.path(f'M{x} {y-r}A{r} {r} 0 0 1 {x} {y+r}A{r*1.35} {r*1.35} 0 0 0 {x} {y-r}Z', darken(color, .35), opacity=.6); self.raw('</g>')
        if ring: self.path(f'M{x-r*1.7} {y+r*.35}A{r*1.75} {r*.5} -12 0 0 {x+r*1.7} {y-r*.35}', stroke=ring, sw=r * .16)
        return self
    def split(self, left, right, slant=120, line='#ffffff'):
        """Two-sided background for before/after pictures."""
        m = self.w / 2; self.rect(-2, -2, self.w + 4, self.h + 4, left); self.poly([(m + slant / 2, -2), (self.w + 4, -2), (self.w + 4, self.h + 4), (m - slant / 2, self.h + 4)], right)
        return self.line(m + slant / 2, -10, m - slant / 2, self.h + 10, line, 12) if line else self
    def board(self, x, y, w, h, color='#1f5c4d', frame='#b06a3b'):
        """Chalkboard / whiteboard (top left x,y)."""
        self.rect(x + 8, y + 14, w, h, NIGHT, r=14, opacity=.24); self.rect(x, y, w, h, frame, r=14); self.rect(x + 16, y + 16, w - 32, h - 32, color, r=6); self.path(f'M{x+34} {y+h*.42}V{y+34}H{x+w*.3}', stroke=lighten(color, .22), sw=6); return self.rect(x + w * .3, y + h - 8, w * .4, 14, darken(frame, .2), r=5)
    def shelf(self, x, y, w, items=(), size=110, color='#b06a3b'):
        """Wall shelf; items = prop names standing on it."""
        for i, t in enumerate(items): self.prop(t, x + w * (i + .5) / len(items), y - size * .47, size)
        self.rect(x + 6, y + 8, w, 22, NIGHT, r=5, opacity=.22); self.rect(x, y, w, 22, color, r=5); return self.rect(x, y, w, 7, lighten(color, .3), r=3)
    def conveyor(self, x, y, w, h=44, color='#4a3f73'):
        """Conveyor belt; y = top surface."""
        self.rect(x, y, w, h, color, r=h / 2); self.rect(x + 10, y + 7, w - 20, 7, lighten(color, .3), r=3)
        for k in range(int(w // 80) + 1):
            cx = x + h / 2 + k * (w - h) / max(1, int(w // 80)); self.circle(cx, y + h / 2 + 3, h * .3, lighten(color, .45)); self.circle(cx, y + h / 2 + 3, h * .12, color)
        for k in (x + w * .16, x + w * .84): self.rect(k - 10, y + h, 20, 120, darken(color, .25), r=4)
        return self
    def podium(self, x, y, w=460, h=200, cols=None, labels=('1', '2', '3')):
        """Winners podium; x = centre, y = floor."""
        cols = cols or [self.c.b, self.c.d, self.c.a]; u = w / 3
        for k, (dx, hh, q, t) in enumerate(((-u * 1.5, .72, cols[1], labels[1]), (u * .5, .52, cols[2], labels[2]), (-u * .5, 1, cols[0], labels[0]))):
            self.rect(x + dx, y - h * hh, u, h * hh, q); self.rect(x + dx + u * .8, y - h * hh, u * .2, h * hh, darken(q, .2)); self.rect(x + dx, y - h * hh, u, 12, lighten(q, .4)); self.label(x + dx + u * .45, y - h * hh * .45, t, size=54, color=ink_on(q), weight=900)
        return self
    def building(self, x, y, w=220, h=300, color='#f6dfc0', kind='hall', roof=None, win=None):
        """Campus or city building; x = centre, y = ground. kind: hall | tower | dome | glass | house | clock"""
        q = color; dk = darken(q, .18); roof = roof or self.c.a; win = win or darken(self.c.land3, .1); L = x - w / 2; T = y - h
        def windows(x0, y0, ww, hh, nx, ny, r=3):
            for i in range(nx):
                for j in range(ny): self.rect(x0 + (i + .24) * ww / nx, y0 + (j + .2) * hh / ny, ww / nx * .5, hh / ny * .56, win if (i * 7 + j * 3) % 5 else '#ffe28a', r=r)
        if kind == 'hall':
            self.rect(L, T + h * .3, w, h * .7, q); self.rect(L + w * .82, T + h * .3, w * .18, h * .7, dk); self.poly([(L - w * .05, T + h * .31), (x, T), (L + w * 1.05, T + h * .31)], roof); self.poly([(x, T), (L + w * 1.05, T + h * .31), (x + w * .2, T + h * .31)], darken(roof, .22)); self.rect(L - w * .03, T + h * .3, w * 1.06, h * .05, lighten(q, .4))
            for k in range(6): cx = L + w * (.09 + k * .164); self.rect(cx - w * .03, T + h * .38, w * .06, h * .54, lighten(q, .45)); self.rect(cx + w * .008, T + h * .38, w * .022, h * .54, dk)
            self.rect(L - w * .04, y - h * .08, w * 1.08, h * .08, lighten(q, .25))
        elif kind in ('tower', 'clock'):
            self.rect(L, T + h * .16, w, h * .84, q); self.rect(L + w * .68, T + h * .16, w * .32, h * .84, dk); self.poly([(L - w * .08, T + h * .17), (x, T), (L + w * 1.08, T + h * .17)], roof); self.poly([(x, T), (L + w * 1.08, T + h * .17), (x + w * .18, T + h * .17)], darken(roof, .24)); top = .34 if kind == 'clock' else .2
            if kind == 'clock': self.circle(x, T + h * .25, w * .24, '#ffffff', stroke=darken(roof, .3), sw=w * .05); self.line(x, T + h * .25, x, T + h * .25 - w * .15, NIGHT, w * .04); self.line(x, T + h * .25, x + w * .11, T + h * .25 + w * .04, NIGHT, w * .04)
            windows(L + w * .06, T + h * top, w * .88, h * (.96 - top), 3, max(3, int(h / 48)))
        elif kind == 'dome':
            self.rect(L, y - h * .42, w, h * .42, q); self.rect(L + w * .8, y - h * .42, w * .2, h * .42, dk); self.rect(L + w * .24, y - h * .56, w * .52, h * .15, lighten(q, .25)); self.path(f'M{f1(L+w*.24)} {f1(y-h*.56)}A{f1(w*.26)} {f1(h*.32)} 0 0 1 {f1(L+w*.76)} {f1(y-h*.56)}Z', roof); self.path(f'M{f1(x+w*.05)} {f1(y-h*.88)}A{f1(w*.26)} {f1(h*.32)} 0 0 1 {f1(L+w*.76)} {f1(y-h*.56)}H{f1(x+w*.12)}Z', darken(roof, .22)); self.rect(x - w * .02, T, w * .04, h * .13, lighten(roof, .4)); windows(L + w * .05, y - h * .37, w * .9, h * .33, 6, 2)
        elif kind == 'glass':
            self.rect(L, T, w, h, self.grad(lighten(self.c.sky[1], .35), self.c.sky[1], angle=60)); self.rect(L + w * .72, T, w * .28, h, darken(self.c.sky[1], .3), opacity=.55)
            for i in range(1, 5): self.line(L + w * i / 5, T, L + w * i / 5, y, '#ffffff', 4, opacity=.7)
            for j in range(1, int(h / 44)): self.line(L, T + j * 44, L + w, T + j * 44, '#ffffff', 4, opacity=.7)
        else:
            self.rect(L, T + h * .42, w, h * .58, q); self.rect(L + w * .7, T + h * .42, w * .3, h * .58, dk); self.poly([(L - w * .1, T + h * .44), (x, T), (L + w * 1.1, T + h * .44)], roof); self.poly([(x, T), (L + w * 1.1, T + h * .44), (x + w * .2, T + h * .44)], darken(roof, .22)); self.rect(x - w * .1, y - h * .3, w * .2, h * .3, win, r=4); self.rect(L + w * .1, T + h * .56, w * .17, h * .16, '#ffe28a', r=3); self.rect(L + w * .73, T + h * .56, w * .17, h * .16, '#ffe28a', r=3)
        return self
    def lines(self, x, y, w, h, series, cols=None, xlabels=None, ylabel=None, sw=9, size=30, ink=None, ymin=None, ymax=None):
        """Line chart for REAL data only. series: [(name, [(x,y),...])]. Names are written at the line ends."""
        cols = cols or [self.c.a, self.c.b, self.c.d]; ink = ink or self.c.ink; X = [p[0] for _, s_ in series for p in s_]; Y = [p[1] for _, s_ in series for p in s_]; x0, x1 = min(X), max(X); y0 = min(Y) if ymin is None else ymin; y1 = max(Y) if ymax is None else ymax
        fx = lambda v: x + w * (v - x0) / ((x1 - x0) or 1); fy = lambda v: y + h - h * (v - y0) / ((y1 - y0) or 1); self.line(x, y + h, x + w, y + h, ink, 5); self.line(x, y, x, y + h, ink, 5)
        for i, (n, s_) in enumerate(series):
            q = cols[i % len(cols)]; self.path('M' + 'L'.join(f'{f1(fx(a))} {f1(fy(b))}' for a, b in s_), stroke=q, sw=sw); self.circle(fx(s_[-1][0]), fy(s_[-1][1]), sw * 1.25, q)
            if n: self.label(fx(s_[-1][0]) + 22, fy(s_[-1][1]), n, size=size, color=ink, anchor='start')
        for v, t in (xlabels or []): self.label(fx(v), y + h + size, t, size=max(26, size * .86), color=ink)
        if ylabel: self.label(x, y - size * .9, ylabel, size=max(26, size * .86), color=ink, anchor='start')
        return self
    def pipe(self, pts, color=None, sw=46):
        """Rounded pipe through points (right-angle bends look best)."""
        color = color or self.c.d; d = 'M' + 'L'.join(f'{f1(a)} {f1(b)}' for a, b in pts); self.path(d, stroke=darken(color, .3), sw=sw + 10); self.path(d, stroke=color, sw=sw); return self.raw(f'<g transform="translate(0 {f1(-sw*.2)})">') .path(d, stroke=lighten(color, .4), sw=sw * .14).raw('</g>')
    def funnel(self, x, y, w=240, h=240, color=None):
        """Funnel; x = centre, y = top rim."""
        color = color or self.c.b; self.path(f'M{f1(x-w/2)} {f1(y)}H{f1(x+w/2)}L{f1(x+w*.1)} {f1(y+h*.6)}V{f1(y+h)}H{f1(x-w*.1)}V{f1(y+h*.6)}Z', color); self.path(f'M{f1(x+w*.12)} {f1(y)}H{f1(x+w/2)}L{f1(x+w*.1)} {f1(y+h*.6)}V{f1(y+h)}H{f1(x)}V{f1(y+h*.6)}Z', darken(color, .2)); return self.ellipse(x, y, w / 2, h * .08, lighten(color, .4))
    def seesaw(self, x, y, w=600, tilt=8, color=None, base=None):
        """Seesaw or balance; x,y = pivot top. Positive tilt = right side down. Returns the two end points (left, right)."""
        color = color or self.c.b; base = base or self.c.d; self.poly([(x - 70, y + 130), (x, y), (x + 70, y + 130)], base); self.poly([(x, y), (x + 70, y + 130), (x + 18, y + 130)], darken(base, .22)); a = math.radians(tilt); dx, dy = math.cos(a) * w / 2, math.sin(a) * w / 2
        self.line(x - dx, y - dy + 6, x + dx, y + dy + 6, darken(color, .3), 26); self.line(x - dx, y - dy, x + dx, y + dy, color, 24); return (x - dx, y - dy), (x + dx, y + dy)

    # ---------- chapter opener (portrait page, use Scene(key, palette, w=1700, h=2200))
    def opener_sky(self):
        c = self.c; o = [darken(c.sky[0], .55), mix(darken(c.sky[0], .12), c.land3, .18), mix(c.sky[1], c.sky[0], .38)]
        for i, lim in enumerate((.05, .11, .2)):          # keep every sky dark enough for pale stars
            while lum(o[i]) > lim: o[i] = mix(o[i], c.ink, .06)
        return o
    def opener(self, rank, name, counts, skyline=((0, 1500), (1700, 1500)), sky=None, r=7.2, avoid=()):
        """Draws the sky, exactly one same-size star per GPU, and the chapter title. Call it FIRST, then draw your landscape below the skyline.
        name: up to 3 lines joined by \\n. counts: {'H200': 384, ...}. skyline: points (x, y) along the very top of everything you will draw, so no star is hidden.
        avoid: extra boxes (x, y, w, h) kept free of stars, for example behind a moon."""
        self.sky(*(sky or self.opener_sky())); pts = sorted(skyline)
        def fl(x):
            if x <= pts[0][0]: return pts[0][1] - 16
            for (a, b), (c_, d) in zip(pts, pts[1:]):
                if a <= x <= c_: return min(b, d, b + (d - b) * (x - a) / ((c_ - a) or 1)) - 16
            return pts[-1][1] - 16
        total = sum(counts.values()); lines = name.split('\n'); rs = str(rank); rw = text_w(rs, 330, 900); nx = 92 + rw + 46; ns = 104 if max(text_w(l, 104, 800) for l in lines) < 1700 - nx - 90 else 88
        y0 = 172; ny = [y0 + i * ns * 1.04 for i in range(len(lines))]; cy = max(ny[-1] + ns * .98, 372 if len(lines) < 2 else 0); big = f'{total:,} modern AI GPUs'
        fam = [(q, n) for q, n in counts.items() if n]; items = [(q, f'{n:,} {q}') for q, n in fam]; ly = cy + 86
        av = [(50, 8, rw + 78, 436)] + [(nx - 36, y - ns * .74, text_w(l, ns, 800) + 72, ns * 1.42) for y, l in zip(ny, lines)] + [(nx - 36, cy - 58, text_w(big, 70, 700) + 72, 118)]
        rows = [[]]; acc = 0
        for q, t in items:
            wd = text_w(t, 42, 600) + 84
            if acc + wd > 1700 - nx - 60: rows.append([]); acc = 0
            rows[-1].append((q, t)); acc += wd
        for j, rw_ in enumerate(rows): av.append((nx - 36, ly - 46 + j * 66, sum(text_w(t, 42, 600) + 84 for _, t in rw_) + 50, 92))
        n = self.stars(counts, y1=max(p[1] for p in pts), floor=fl, avoid=av + list(avoid), r=r, seed=rs); assert n == total
        self.label(80, 232, rs, size=330, anchor='start', color='#ffffff', weight=900)
        for y, l in zip(ny, lines): self.label(nx, y, l, size=ns, anchor='start', color='#ffffff', weight=800)
        self.label(nx, cy, big, size=70, anchor='start', color='#ffe680', weight=700)
        for j, rw_ in enumerate(rows):
            x = nx; Y = ly + j * 66
            for q, t in rw_:
                z, e = 19, 5.6; X = x + z; self.path(f'M{f1(X)} {f1(Y-z)}L{f1(X+e)} {f1(Y-e)}L{f1(X+z)} {f1(Y)}L{f1(X+e)} {f1(Y+e)}L{f1(X)} {f1(Y+z)}L{f1(X-e)} {f1(Y+e)}L{f1(X-z)} {f1(Y)}L{f1(X-e)} {f1(Y-e)}Z', GPU_COL[q])
                self.label(x + 50, Y, t, size=42, anchor='start', color='#ffffff', weight=600); x += text_w(t, 42, 600) + 84
        return self

    # ---------- output
    def svg(self):
        t = f'<title>{esc(self.title)}</title>' if self.title else ''; d = f'<desc>{esc(self.desc)}</desc>' if self.desc else ''
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" role="img">{t}{d}<defs>{"".join(self.defs)}</defs>{"".join(self.out)}</svg>'
    def save(self, path):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True); open(path, 'w', encoding='utf8').write(self.svg()); print('saved', path, f'{os.path.getsize(path)/1024:.0f} KB'); return path
