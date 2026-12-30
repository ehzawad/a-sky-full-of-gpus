"""Back cover: THE FLIGHT (it began as concept C for the front cover).
Chip leans out of a patchwork balloon over a little round America at dusk. One star in the river overhead = one GPU counted in the book.
Counts come from data/totals.json; nothing here depends on their size (tested from 12,000 to 20,000)."""
import sys, json; sys.path.insert(0, '/home/user/sky-book/kit')
from kit import *
import numpy as np
COUNTS = json.load(open('/home/user/sky-book/data/totals.json')); TOTAL = sum(COUNTS.values())
s = Scene('back-cover', 'plum-night', w=1700, h=2200, title='Back cover',
          desc=f'At dusk Chip, a small computer chip with a smiling face, leans out of a patchwork hot-air balloon with a brass telescope. A child sends off paper planes and a ginger cat watches, high over a little round America of campuses, rivers, mountains, a stadium and a lighthouse coast. A river of {TOTAL:,} stars, one for each GPU counted in the book, whirls around the balloon and pours into a river on the ground.')
W, H = 1700, 2200

# =====================================================================================  helpers
def sm(p, close=False, start='M'):
    """smooth curve through points"""
    n = len(p); d = f'{start}{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n if close else n - 1):
        a = p[(i - 1) % n] if close or i else p[i]; b = p[i]; c = p[(i + 1) % n]; e = p[(i + 2) % n] if close or i + 2 < n else c
        d += f'C{f1(b[0]+(c[0]-a[0])/6)} {f1(b[1]+(c[1]-a[1])/6)} {f1(c[0]-(e[0]-b[0])/6)} {f1(c[1]-(e[1]-b[1])/6)} {f1(c[0])} {f1(c[1])}'
    return d + ('Z' if close else '')
def flat(p, n=8, close=False):
    """the same smooth curve as a list of points"""
    N = len(p); out = []
    for i in range(N if close else N - 1):
        a = p[(i - 1) % N] if close or i else p[i]; b = p[i]; c = p[(i + 1) % N]; e = p[(i + 2) % N] if close or i + 2 < N else c
        for k in range(n):
            t = k / n; q = [.5 * (2*b[j] + (c[j]-a[j])*t + (2*a[j]-5*b[j]+4*c[j]-e[j])*t*t + (3*b[j]-a[j]-3*c[j]+e[j])*t**3) for j in range(len(b))]; out.append(tuple(q))
    return out if close else out + [tuple(p[-1])]
def pg(p, close=True): return 'M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in p) + ('Z' if close else '')
def off(p, dx, dy): return [(x + dx, y + dy) for x, y in p]
def ball(x, y, r, ry=None): ry = ry or r; return f'M{f1(x-r)} {f1(y)}a{f1(r)} {f1(ry)} 0 1 0 {f1(2*r)} 0a{f1(r)} {f1(ry)} 0 1 0 {f1(-2*r)} 0Z'
def clamp(v, a=0., b=1.): return max(a, min(b, v))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def pal(stops, t):
    """colour at t on a list of (position, colour)"""
    for (a, c), (b, d) in zip(stops, stops[1:]):
        if t <= b: return mix(c, d, clamp((t - a) / ((b - a) or 1)))
    return stops[-1][1]
def soft(kind, stops, **k):
    """gradient in page units with fading stops: [(offset, colour, opacity)]"""
    i = s._id(); st = ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a != 1 else '') + '/>' for o, c, a in stops)
    at = ''.join(f' {q}="{v if isinstance(v, str) else f1(v)}"' for q, v in k.items() if q != 'gt') + (f' gradientTransform="{k["gt"]}"' if 'gt' in k else '')
    s.defs.append(f'<{kind}Gradient id="{i}" gradientUnits="userSpaceOnUse"{at}>{st}</{kind}Gradient>'); return f'url(#{i})'
def glow(x, y, rx, ry, stops):
    """soft light: an ellipse that fades to nothing"""
    g = soft('radial', stops, cx=0, cy=0, r=1, gt=f'translate({f1(x)} {f1(y)}) scale({f1(rx)} {f1(ry)})'); s.ellipse(x, y, rx, ry, g)
@contextlib.contextmanager
def symbol(name):
    """what is drawn inside becomes a reusable shape"""
    n = len(s.out); yield; svg = ''.join(s.out[n:]); del s.out[n:]; s.defs.append(f'<g id="cvc-{name}">{svg}</g>')
def use(name, x, y, k=1, rot=0, flip=False, fill=None):
    s.raw(f'<use href="#cvc-{name}" transform="translate({f1(x)} {f1(y)})' + (f' rotate({f1(rot)})' if rot else '') + f' scale({"-" if flip else ""}{k:.3g} {k:.3g})"' + (f' fill="{fill}"' if fill else '') + '/>')
def hull(P):
    P = sorted(set((round(x, 2), round(y, 2)) for x, y in P)); out = []
    for seq in (P, P[::-1]):
        h = []
        for p in seq:
            while len(h) > 1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1]) - (h[-1][1]-h[-2][1])*(p[0]-h[-2][0]) <= 0: h.pop()
            h.append(p)
        out += h[:-1]
    return out
def fluff(cx, cy, rx, ry, n, seed, puff=.60):
    """curly outline: small outward arcs around an ellipse"""
    r = random.Random(seed); a0 = r.uniform(0, 6.28); p = [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in [a0 + 2 * math.pi * (i + r.uniform(-.2, .2)) / n for i in range(n)]]; d = f'M{f1(p[0][0])} {f1(p[0][1])}'
    for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]): q = math.hypot(x1 - x0, y1 - y0) * puff; d += f'a{f1(q)} {f1(q)} 0 0 1 {f1(x1-x0)} {f1(y1-y0)}'
    return d + 'Z'
BLOCK = []            # everything that stars must not hide behind: ('poly', points) or ('line', points, width)

# =====================================================================================  sky
GLOW = (1130, 1545)    # the last of the sunset, behind the basket
def sky():
    s.rect(-2, -2, W + 4, H + 4, soft('linear', [(0, '#0b0730', 1), (.16, '#150c4b', 1), (.34, '#1f1064', 1), (.52, '#2d147a', 1), (.67, '#46198a', 1), (.80, '#762a98', 1), (.91, '#b04296', 1), (1, '#e0608c', 1)], x1=0, y1=0, x2=0, y2=1600))
    glow(GLOW[0], GLOW[1], 1010, 560, [(0, '#fff3b4', 1), (.16, '#ffdf8d', 1), (.32, '#ffb766', .96), (.5, '#ff8562', .82), (.68, '#f0588a', .52), (.85, '#c23f9c', .2), (1, '#8a2fa0', 0)])

def rays():
    """faint rays from the sunset; they fade before they reach the stars"""
    x, y = GLOW; d = ''
    for k, (a, w) in enumerate(((186, 5), (198, 6.5), (211, 5), (223, 7), (237, 5.5), (250, 7), (290, 6), (303, 7), (317, 5), (329, 7), (343, 5.5), (354, 5))): p, q = math.radians(a - w / 2), math.radians(a + w / 2); d += f'M{x} {y}L{f1(x+900*math.cos(p))} {f1(y+900*math.sin(p))}L{f1(x+900*math.cos(q))} {f1(y+900*math.sin(q))}Z'
    s.path(d, soft('radial', [(0, '#fffbe0', .55), (.35, '#ffeaa8', .34), (.68, '#ffbf8a', .15), (1, '#ff9a90', 0)], cx=x, cy=y, r=760))
# =====================================================================================  a small round world
CX, EY, F, R2 = 770, 1232, 1000., 54.8
def G(X, Z, Y=0): m = X / Z; return CX + F * m, EY + F * ((1 - Y) / Z + Z * (1 + m * m) / R2)
def horizon(x): m = (x - CX) / F; return EY + 2 * F * math.sqrt((1 + m * m) / R2)
def inv(x, y):
    """page point -> place on the ground"""
    m = (x - CX) / F; c = (y - EY) / F; a = (1 + m * m) / R2; q = max(0, c * c - 4 * a); Z = (c - math.sqrt(q)) / (2 * a); return m * Z, Z
def size(Z): return F / Z
def fog(col, x, Z, k=1, lamp=False):
    """air between us and the ground: warm near the sunset, violet far from it; the nearest ground is a little darker"""
    t = ease((Z - 1.75) / 5.4) * .74 * k; near = ease((1.75 - Z) / .8) * .16
    if not lamp: col = mix(col, '#4a1fb4', .12 * (1 - ease((x - 260) / 560)))          # dusk deepens the west; lamps and lit windows stay bright
    return mix(mix(col, '#1f1566', 0 if lamp else near), mix('#a05fd0', '#ffb48a', ease((x - 60) / 760)), t)
def gfog(col, X, Z, k=1): return fog(col, G(X, Z)[0], Z, k)

FIELD = {'plain': ['#ffc93f', '#f5a72e', '#57bf6a', '#2ba57e', '#a4d44f', '#138f86', '#ff8a5c', '#f2649b', '#9d74ea', '#ffdf86', '#35b48c', '#e9527e', '#7fc95a', '#ffb347'],
         'west': ['#ff9d56', '#ef6b4a', '#ffc377', '#dd4f66', '#f7864f', '#c5447c', '#ffb061'],
         'pine': ['#1f8f86', '#177a7d', '#2ba57e', '#3d6fc2', '#2f8fb0', '#5a62c9'],
         'east': ['#f0523f', '#ff9a34', '#e23f6b', '#ffc93f', '#2ba57e', '#138f86', '#f97b3d', '#b04fc4']}
def biome(x, y):
    if x < 330 - (y - 1690) * .35 and 1655 < y < 1905: return 'west'
    if x < 420 and y <= 1655: return 'pine'
    if x > 1290: return 'east'
    return 'plain'
def fields():
    s.path(pg([(x, horizon(x)) for x in range(-10, 1720, 34)], False) + f'V{H+4}H-10Z', soft('linear', [(0, '#f79a86', 1), (.12, '#a5559b', 1), (.35, '#1f6d7d', 1), (1, '#0b4f60', 1)], x1=0, y1=1500, x2=0, y2=2200))
    g0, A, q = 1.62, math.radians(-15), .138; cells = []; node = {}; last = {}
    def nd(i, j):           # a jittered lattice, bent by a complex power so that fields grow with distance
        if (i, j) not in node:
            r = random.Random(i * 7919 + j * 104729 + 5); w = complex((i + r.uniform(-.15, .15)) * q, (j + r.uniform(-.14, .14)) * q * .9) * complex(math.cos(A), math.sin(A))
            z = 1j * (w / 1j) ** g0 if w.imag > .02 or abs(w.real) > .02 else 0j; node[i, j] = (z.real, z.imag)
        return node[i, j]
    for i in range(-40, 41):
        for j in range(-12, 40):
            c = [nd(i, j), nd(i + 1, j), nd(i + 1, j + 1), nd(i, j + 1)]; X, Z = sum(p[0] for p in c) / 4, sum(p[1] for p in c) / 4
            if min(p[1] for p in c) < .7: continue
            Zh = min(math.sqrt(R2 / (1 + (p[0] / p[1]) ** 2)) for p in c); x, y = G(X, Z)
            if max(p[1] for p in c) > Zh * .95 or not -120 < x < 1820 or y > 2290: continue
            cells.append((Z, i, j, c, X, x, y))
    for Z, i, j, c, X, x, y in sorted(cells, reverse=True):
        r = random.Random(i * 131 + j * 977 + 3); kind = biome(x, y); near = [last.get(k) for k in ((i - 1, j), (i, j + 1), (i + 1, j), (i, j - 1), (i + 1, j + 1), (i - 1, j + 1))]
        cols = [k for k in FIELD[kind] if k not in near] or FIELD[kind]; col = r.choice(cols); last[i, j] = col
        c = [(X + (a - X) * .925, Z + (b - Z) * .925) for a, b in c]
        def B(u, v): return tuple((c[0][k] * (1 - u) + c[1][k] * u) * (1 - v) + (c[3][k] * (1 - u) + c[2][k] * u) * v for k in (0, 1))
        def quad(u0, v0, u1, v1): return pg([G(*B(u0, v0)), G(*B(u1, v0)), G(*B(u1, v1)), G(*B(u0, v1))])
        s.path(quad(0, 0, 1, 1), gfog(col, X, Z))
        if Z > 4.6: continue
        t = r.random(); lt, dk = gfog(lighten(col, .2), X, Z), gfog(darken(col, .14), X, Z)
        if t < .42:      # ploughed rows
            n = r.choice((5, 6, 7)) if Z > 2.2 else r.choice((6, 7, 8)); f = r.random() < .5; d = ''
            for k in range(n): a, b = (k + .2) / n, (k + .62) / n; d += quad(a, .03, b, .97) if f else quad(.03, a, .97, b)
            s.path(d, r.choice((lt, dk)))
        elif t < .56 and kind != 'west':    # round watered fields, as over the Great Plains
            s.path(sm([G(*B(.5 + .45 * math.cos(k * math.pi / 6), .5 + .45 * math.sin(k * math.pi / 6))) for k in range(12)], True), lt)
            a0 = r.uniform(0, 6.28); s.path(pg([G(*B(.5, .5))] + [G(*B(.5 + .44 * math.cos(a0 + k * .3), .5 + .44 * math.sin(a0 + k * .3))) for k in range(8)]), dk)
        elif t < .74:    # curved strips
            n = 4; d = ''
            for k in range(n):
                a, b = (k + .12) / n, (k + .55) / n; w = .06 * r.uniform(.6, 1.2)
                up = [G(*B(u, clamp(a + w * math.sin(u * 6.3)))) for u in (0, .17, .33, .5, .67, .83, 1)]; dn = [G(*B(u, clamp(b + w * math.sin(u * 6.3)))) for u in (1, .83, .67, .5, .33, .17, 0)]
                d += sm(up) + sm(dn, start='L') + 'Z'
            s.path(d, lt)
        elif t < .88: s.path(quad(0, 0, r.uniform(.35, .6), 1) if r.random() < .5 else quad(0, 0, 1, r.uniform(.35, .6)), dk)
        elif Z < 2.6:    # dots of a crop
            d = ''; w = size(Z) * .0075
            for a in range(5):
                for b in range(5): px, py = G(*B((a + .5) / 5, (b + .5) / 5)); d += ball(px, py, w, w * .62)
            s.path(d, lt)
    return [q for q in node.values() if q[1] > .7]

# ------------------------------------------------------------------ water, roads, rails: ribbons that lie on the ground
def ribbon(pts, w, n=9, taper=None):
    """pts on the page -> left and right edge of a band of constant width on the ground"""
    P = [inv(*p) for p in flat(pts, n)]; L, R_ = [], []
    for i, (X, Z) in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; dx, dz = b[0] - a[0], b[1] - a[1]; k = math.hypot(dx, dz) or 1; q = w / 2 * (taper(i / (len(P) - 1)) if taper else 1)
        L.append(G(X - dz / k * q, Z + dx / k * q)); R_.append(G(X + dz / k * q, Z - dx / k * q))
    return L, R_
def band(pts, w, fill, n=9, taper=None): a, b = ribbon(pts, w, n, taper); s.path(pg(a + b[::-1]), fill)
RIVER = [(425, 1513), (474, 1534), (430, 1562), (346, 1592), (362, 1628), (478, 1660), (536, 1704), (470, 1756), (372, 1806), (372, 1876), (472, 1938), (500, 2006), (446, 2080), (408, 2154), (412, 2262)]
COAST = [(1432, 1532), (1470, 1556), (1420, 1590), (1452, 1640), (1404, 1690), (1440, 1760), (1392, 1830), (1380, 1900), (1420, 1985), (1330, 2060), (1210, 2110), (1230, 2210)]
def water():
    g = soft('linear', [(0, '#ffe0a0', 1), (.09, '#ffa98a', 1), (.2, '#e585c4', 1), (.38, '#7f7bea', 1), (.62, '#2f8fe6', 1), (1, '#1673c4', 1)], x1=0, y1=1500, x2=0, y2=2200)
    # the sea on the right
    c = flat(COAST, 8); sea = c + [(1720, 2210), (1720, horizon(1720))] + [(x, horizon(x)) for x in range(1700, 1432, -40)]
    s.path(pg(sea), g)
    P = [inv(*p) for p in c if p[1] > 1560]
    for dx, col in ((.05, '#ffe2a8'), (-.02, '#ffffff'), (-.05, '#8fd8f5')): s.path(pg([G(X + dx * -1, Z) for X, Z in P] + [G(X + .012, Z) for X, Z in P[::-1]]), col, opacity=1 if dx > 0 else .8)
    # the river
    band(RIVER, .185, '#0c6a6b'); band(RIVER, .150, '#ffdca0'); band(RIVER, .126, g)
    R = random.Random(9); L, Q = ribbon(RIVER, .126, 14); D = {}; n = len(L)
    for k in range(250):          # where the river of stars ends, the water carries its colors on
        i = int(n * (.02 + .72 * R.random() ** 1.7)); q = .5 + .40 * R.uniform(-1, 1); x, y = lerp(L[i][0], Q[i][0], q), lerp(L[i][1], Q[i][1], q); w = size(inv(x, y)[1]) * R.uniform(.007, .020); c = pal([(0, '#ff9fd0'), (.32, '#ffffff'), (.62, '#ffe27a'), (1, '#7ff5dc')], clamp(q + R.gauss(0, .12))); D.setdefault((min(('#ff9fd0', '#ffffff', '#ffe27a', '#7ff5dc'), key=lambda h: sum(abs(int(h[j:j+2], 16) - int(c[j:j+2], 16)) for j in (1, 3, 5))), 1.6 if y < 1590 else 2.4 if y < 1720 else 3.2), []).append(f'M{f1(x-w)} {f1(y)}h{f1(2*w)}')
    for (c, w), v in D.items(): s.path(''.join(v), stroke=c, sw=w, opacity=.92)
# ------------------------------------------------------------------ a small building kit: solids on the round ground, lit from the glow
class Site:
    """a spot on the ground with its own axes: a = right, b = away from us, h = up, in hundredths of our flying height"""
    def __init__(o, x, y, rot=0, k=1.):
        o.X, o.Z = inv(x, y); r = math.radians(rot); o.c, o.d = math.cos(r), math.sin(r); o.k = k * .01; o.x, o.y = x, y
        o.light()
    @classmethod
    def on(cls, X, Z, dx, dz, k=1.):
        """the same, given a ground position and a heading"""
        o = cls.__new__(cls); q = math.hypot(dx, dz); o.X, o.Z, o.c, o.d, o.k = X, Z, dx / q, dz / q, k * .01; o.x, o.y = G(X, Z); o.light(); return o
    def light(o):
        lx = clamp((1130 - o.x) / 420, -1, 1) * .8; n = math.sqrt(lx * lx + .42 ** 2 + .45 ** 2); o.L = (lx / n, .42 / n, .45 / n); o.u = size(o.Z) * o.k
    def w(o, a, b): a *= o.k; b *= o.k; return o.X + a * o.c - b * o.d, o.Z + a * o.d + b * o.c
    def p(o, a, b, h=0): X, Z = o.w(a, b); return G(X, Z, h * o.k)
    def air(o, c): return fog(c, o.x, o.Z, .85)
    def tone(o, col, n):
        N = (n[0] * o.c - n[2] * o.d, n[1], n[0] * o.d + n[2] * o.c); i = max(0, N[0] * o.L[0] + N[1] * o.L[1] + N[2] * o.L[2]); up = max(0, N[1])
        return o.air(mix(mix(col, '#7c2cc8', getattr(o, 'dusk', .37) * (1 - i) * (1 - .8 * up)), '#ffd58c', .46 * i))
    def seen(o, P): q = [o.p(*v) for v in P]; return q if sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))) > 0 else None
    def face(o, P, col):
        """one flat side, corners clockwise as seen from outside; drawn only when it faces us"""
        q = o.seen(P)
        if q:
            e, f = [P[1][k] - P[0][k] for k in (0, 2, 1)], [P[2][k] - P[1][k] for k in (0, 2, 1)]; n = (e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]); z = math.sqrt(sum(v * v for v in n)) or 1
            s.path(pg(q), o.tone(col, [v / z for v in n]))
        return q
    def prism(o, base, h0, h1, col, top=None, cap=None):
        top = top or base; n = len(base); P = sorted(range(n), key=lambda i: -(o.w(*base[i])[1] + o.w(*base[(i + 1) % n])[1]))
        for i in P: j = (i + 1) % n; o.face([(*top[i], h1), (*top[j], h1), (*base[j], h0), (*base[i], h0)], col)
        o.face([(*v, h1) for v in top[::-1]], cap or col)
    def box(o, a0, a1, b0, b1, h0, h1, col, cap=None): o.prism([(a0, b0), (a1, b0), (a1, b1), (a0, b1)], h0, h1, col, None, cap)
    def gable(o, a0, a1, b0, b1, h0, h1, roof, wall, axis='a', v=.5):
        """pitched roof; the ridge runs along a or b"""
        if axis == 'a':
            m = (b0 + b1) / 2; o.face([(a1, m, h1), (a0, m, h1), (a0 - v, b1 + v, h0), (a1 + v, b1 + v, h0)], roof); o.face([(a1, m, h1), (a1, b1, h0), (a1, b0, h0)], wall); o.face([(a0, m, h1), (a0, b0, h0), (a0, b1, h0)], wall); o.face([(a0 - v, m, h1), (a1 + v, m, h1), (a1 + v, b0 - v, h0), (a0 - v, b0 - v, h0)], roof)
        else:
            m = (a0 + a1) / 2; o.face([(m, b1, h1), (a0, b1, h0), (a1, b1, h0)], wall)
            for q in sorted((0, 1), key=lambda z: (z == 0) == (o.x > CX)): o.face([(m, b0 - v, h1), (m, b1 + v, h1), (a1 + v, b1 + v, h0), (a1 + v, b0 - v, h0)] if q else [(m, b1 + v, h1), (m, b0 - v, h1), (a0 - v, b0 - v, h0), (a0 - v, b1 + v, h0)], roof)
            o.face([(m, b0, h1), (a1, b0, h0), (a0, b0, h0)], wall)
    def hip(o, a0, a1, b0, b1, h0, h1, roof, run=0, v=.5):
        a0 -= v; a1 += v; b0 -= v; b1 += v; m = (b0 + b1) / 2; l, r = a0 + run, a1 - run
        if not run: l = r = (a0 + a1) / 2
        o.face([(r, m, h1), (l, m, h1), (a0, b1, h0), (a1, b1, h0)], roof); o.face([(r, m, h1), (a1, b1, h0), (a1, b0, h0)], roof); o.face([(l, m, h1), (a0, b0, h0), (a0, b1, h0)], roof); o.face([(l, m, h1), (r, m, h1), (a1, b0, h0), (a0, b0, h0)] if r > l else [(l, m, h1), (a1, b0, h0), (a0, b0, h0)], roof)
    def wins(o, A, B, h0, h1, nx, ny, seed=1, p=.62, fw=.5, fh=.6, arch=False, lit='#ffe06a', dark=None):
        """windows on the wall from A to B (left to right as seen from outside)"""
        if not o.seen([(*A, h1), (*B, h1), (*B, h0), (*A, h0)]): return
        R = random.Random(seed); L = D = ''
        def W(u, v): return o.p(lerp(A[0], B[0], u), lerp(A[1], B[1], u), lerp(h0, h1, v))
        for i in range(nx):
            for j in range(ny):
                u0, u1, v0, v1 = (i + .5 - fw / 2) / nx, (i + .5 + fw / 2) / nx, (j + .5 - fh / 2) / ny, (j + .5 + fh / 2) / ny
                q = pg([W(u0, v0), W(u1, v0), W(u1, v1 - (.16 / ny if arch else 0)), *([W((u0 + u1) / 2, v1)] if arch else []), W(u0, v1 - (.16 / ny if arch else 0))])
                if R.random() < p: L += q
                else: D += q
        if D: s.path(D, o.air(dark or '#43246f'))
        if L: s.path(L, fog(lit, o.x, o.Z, .40, True))
    def disc(o, a, b, h, r): x, y = o.p(a, b, h); y0, y1 = o.p(a, b + r, h)[1], o.p(a, b - r, h)[1]; return x, (y0 + y1) / 2, r * o.u, (y1 - y0) / 2
    def cyl(o, a, b, r, h0, h1, col, r1=None, cap=None):
        r1 = r if r1 is None else r1; x0, y0, X0, Y0 = o.disc(a, b, h0, r); x1, y1, X1, Y1 = o.disc(a, b, h1, r1); lit, sh = o.tone(col, (.8 if o.x < 1130 else -.8, 0, -.3)), o.tone(col, (-.5 if o.x < 1130 else .5, 0, -.8)); k = 1 if o.x < 1130 else -1
        s.path(f'M{f1(x1-X1)} {f1(y1)}L{f1(x0-X0)} {f1(y0)}A{f1(X0)} {f1(Y0)} 0 0 0 {f1(x0+X0)} {f1(y0)}L{f1(x1+X1)} {f1(y1)}Z', sh)
        s.path(f'M{f1(x1+k*X1*.25)} {f1(y1+Y1*.97)}L{f1(x0+k*X0*.25)} {f1(y0+Y0*.97)}Q{f1(x0+k*X0*.85)} {f1(y0+Y0*.8)} {f1(x0+k*X0)} {f1(y0)}L{f1(x1+k*X1)} {f1(y1)}Q{f1(x1+k*X1*.85)} {f1(y1+Y1*.8)} {f1(x1+k*X1*.25)} {f1(y1+Y1*.97)}Z', lit)
        s.ellipse(x1, y1, X1, Y1, o.tone(cap or col, (0, 1, 0)))
    def dome(o, a, b, r, h, col, tall=1., ribs=3):
        x, y, X, Y = o.disc(a, b, h, r); H_ = r * tall * o.u; k = 1 if o.x < 1130 else -1; q = .56
        s.path(f'M{f1(x-X)} {f1(y)}C{f1(x-X)} {f1(y-H_*q)} {f1(x-X*q)} {f1(y-H_)} {f1(x)} {f1(y-H_)}S{f1(x+X)} {f1(y-H_*q)} {f1(x+X)} {f1(y)}A{f1(X)} {f1(Y)} 0 0 1 {f1(x-X)} {f1(y)}Z', o.tone(col, (-.4 * k, .2, -.8)))
        s.path(f'M{f1(x)} {f1(y-H_)}C{f1(x+k*X*q)} {f1(y-H_)} {f1(x+k*X)} {f1(y-H_*q)} {f1(x+k*X)} {f1(y)}Q{f1(x+k*X*.8)} {f1(y+Y*.75)} {f1(x+k*X*.30)} {f1(y+Y*.95)}C{f1(x+k*X*.42)} {f1(y-H_*.4)} {f1(x+k*X*.26)} {f1(y-H_*.85)} {f1(x)} {f1(y-H_)}Z', o.tone(col, (.8 * k, .45, .2)))
        if ribs: s.path(''.join(f'M{f1(x)} {f1(y-H_)}Q{f1(x+X*v*1.25)} {f1(y-H_*.72)} {f1(x+X*v)} {f1(y+Y*math.sqrt(1-v*v))}' for v in (-.62, -.1, .5)[:ribs]), stroke=o.tone(darken(col, .22), (0, .4, -.5)), sw=max(1.2, r * o.u * .035))
    def ground(o, P, col): s.path(sm([o.p(*v) for v in P], True), o.air(col))
    def oval(o, a, b, ra, rb, col, n=14): o.ground([(a + ra * math.cos(2 * math.pi * k / n), b + rb * math.sin(2 * math.pi * k / n)) for k in range(n)], col)
    def walk(o, P, w, col='#ffe3b0'):
        """a path in local units"""
        P = flat(P, 5) if len(P) > 2 else P; L, R_ = [], []
        for i, (a, b) in enumerate(P): (x0, y0), (x1, y1) = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; q = math.hypot(x1 - x0, y1 - y0) or 1; dx, dy = (x1 - x0) / q * w / 2, (y1 - y0) / q * w / 2; L.append(o.p(a - dy, b + dx)); R_.append(o.p(a + dy, b - dx))
        s.path(pg(L + R_[::-1]), o.air(col))
    def shadow(o, a0, a1, b0, b1, h, op=.30):
        dx, dz = -o.L[0] / o.L[1] * h * .8, -o.L[2] / o.L[1] * h * .5; da, db = dx * o.c + dz * o.d, -dx * o.d + dz * o.c; P = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]; s.path(pg(hull([o.p(*v) for v in P] + [o.p(a + da, b + db) for a, b in P])), '#1b1250', opacity=op)
    def tree(o, kind, a, b, h): x, y = o.p(a, b); use(kind, x, y, h * o.u / 100, flip=o.x > 1130)
    def lamp(o, a, b, h=2.6): (x, y), (X, Y) = o.p(a, b), o.p(a, b, h); s.line(x, y, X, Y, '#3a1f5c', max(1.4, .22 * o.u)); glow(X, Y, 2.4 * o.u, 2.4 * o.u, [(0, '#fff2b0', .8), (.3, '#ffd868', .35), (1, '#ffb84a', 0)]); s.circle(X, Y, .5 * o.u, '#fffbe0')
    def folk(o, a, b, c, skin='#c68642', h=2.1): x, y = o.p(a, b); u = o.u * h / 10; s.ellipse(x - 1.5 * u, y, 3.6 * u, 1.3 * u, '#1b1250', opacity=.3); s.path(f'M{f1(x-1.9*u)} {f1(y)}L{f1(x-2.5*u)} {f1(y-5.5*u)}Q{f1(x)} {f1(y-8*u)} {f1(x+2.5*u)} {f1(y-5.5*u)}L{f1(x+1.9*u)} {f1(y)}Z', c); s.circle(x, y - 8.2 * u, 1.9 * u, skin)

# ------------------------------------------------------------------ trees, drawn once: light from the right, soft shadow to the left
TREES = {'green': ('#12756c', '#2fae72', '#a4e07a'), 'teal': ('#0c5f73', '#1a9a93', '#7fe3c4'), 'gold': ('#c9662a', '#ffab2e', '#ffe487'), 'red': ('#9c2450', '#ef4a4a', '#ffa066'), 'pink': ('#b0407f', '#ff86b4', '#ffd3df'), 'lime': ('#3a8f4e', '#86cf4a', '#e4f58a'), 'plum': ('#4a2a8a', '#8a55d6', '#d3a6ff')}
def tree_symbols():
    for k, (n, (d, m, l)) in enumerate(TREES.items()):
        with symbol(n): s.ellipse(-12, 1, 40, 9, '#1b1250', opacity=.30); s.rect(-5, -34, 10, 34, '#5a2f4f', r=3); s.path(fluff(0, -60, 37, 35, 10, k + 2), d); s.path(fluff(5, -64, 30, 28, 9, k + 20), m); s.path(fluff(14, -76, 14, 11, 7, k + 40), l)
    with symbol('fruit'):
        s.ellipse(-12, 1, 42, 9, '#1b1250', opacity=.30); s.rect(-5, -30, 10, 30, '#6b3550', r=3); s.path(fluff(0, -56, 39, 35, 10, 5), '#137a5c'); s.path(fluff(5, -60, 32, 28, 9, 8), '#38b45c'); s.path(fluff(15, -73, 14, 10, 7, 9), '#a4e07a'); s.path(''.join(ball(a, b, 5) for a, b in ((-22, -56), (-6, -70), (4, -48), (22, -56), (-12, -40), (12, -78), (27, -42), (-28, -68))), '#ff4b3e'); s.path(''.join(ball(a + 1.6, b - 1.8, 1.7) for a, b in ((-6, -70), (4, -48), (22, -56), (12, -78))), '#ffd7a8')
    for n, (d, m, l) in {'pine': ('#0d5468', '#1d8a86', '#6fd6b4'), 'fir': ('#2b2f8a', '#4b63c9', '#9fb4ff')}.items():
        with symbol(n):
            s.ellipse(-14, 1, 30, 7, '#1b1250', opacity=.30); s.rect(-4, -16, 8, 16, '#4a2548')
            for a, b, w in ((-12, -52, 27), (-36, -76, 21), (-60, -100, 15)): s.poly([(-w, a), (0, b), (w, a)], d); s.poly([(0, b), (w, a), (w * .10, a)], m); s.poly([(0, b), (w, a), (w * .55, a)], l)
    with symbol('palm'):
        s.ellipse(-14, 1, 26, 6, '#1b1250', opacity=.30); s.path('M-4 0Q4 -40 -1 -72H6Q12 -40 6 0Z', '#a8653f'); s.path('M2 0Q9 -40 4 -72H6Q12 -40 6 0Z', '#e8a45c')
        for a, b, q in ((-43, -56, 0), (-40, -80, 1), (-20, -99, 0), (43, -54, 1), (42, -79, 0), (24, -98, 1), (3, -88, 0)): s.path(f'M2 -73Q{a*.52:.0f} {b-15} {a} {b}Q{a*.45:.0f} {b+5} 2 -70Z', ('#14816c', '#4cc47a')[q])
    with symbol('cactus'): s.ellipse(-12, 1, 22, 5, '#1b1250', opacity=.30); s.path('M0 0V-88M0 -34H-22V-60M0 -46H20V-72', stroke='#137a62', sw=15); s.path('M4 -2V-88M22 -50V-72M-19 -37V-60', stroke='#54c87a', sw=4.5)
# ------------------------------------------------------------------ campuses: general types, none a portrait
CREAM, STONE, BRICK, SLATE, COPPER, GOLDEN = '#fff0d2', '#f3d3c0', '#e8604a', '#5b78d8', '#22b8a2', '#ffcf3f'
def order(o, *parts):
    """parts from left to right: the far end is drawn first"""
    for f in (parts if o.x < CX else parts[::-1]): f()
def campus_dome(x, y, rot=10, k=1.):
    o = Site(x, y, rot, k); o.oval(0, -6, 38, 25, '#1f9f78'); o.oval(0, -6, 35.5, 22.8, '#46c983'); o.oval(-6, -8, 24, 13, '#5fdb8f')
    o.walk([(0, -9), (0, -29)], 4.2); o.walk([(-33, -12), (-14, -20), (0, -20), (14, -20), (33, -12)], 2.8); o.walk([(-20, -27), (0, -13), (20, -27)], 2.4); o.oval(0, -20, 5.4, 3.9, '#ffe3b0'); o.oval(0, -20, 3.9, 2.8, '#2f8fe6'); o.oval(0, -20, 2.7, 1.9, '#a8ecff')
    for q in ((-27, -12, -5, 6, 6.5), (12, 27, -5, 6, 6.5), (-12, 12, -10, 7, 12)): o.shadow(*q)
    for a, b, h in ((-31, 6, 9), (-24, 10, 10), (31, 7, 9), (22, 11, 10), (0, 12, 9), (-10, 12, 8), (11, 12, 9)): o.tree(('red', 'gold', 'green', 'pink', 'green', 'teal', 'gold')[int(abs(a) + h) % 7], a, b, h)
    def wing(a0, a1, sd):
        o.box(a0, a1, -5, 6, 0, 6.4, CREAM); o.wins((a0, -5), (a1, -5), .8, 6, 5, 2, sd, .6, .46, .62); o.wins((a1, -5), (a1, 6), .8, 6, 4, 2, sd + 1, .5, .46, .62); o.wins((a0, 6), (a0, -5), .8, 6, 4, 2, sd + 1, .5, .46, .62); o.hip(a0, a1, -5, 6, 6.4, 10.2, '#e8604a', 4, .7)
    def centre():
        o.box(-12, 12, -7, 7, 0, 8.6, CREAM); o.wins((-12, -7), (12, -7), .8, 8, 9, 2, 4, .66, .46, .62); o.wins((12, -7), (12, 7), .8, 8, 5, 2, 5, .55, .46, .62); o.wins((-12, 7), (-12, -7), .8, 8, 5, 2, 5, .55, .46, .62)
        o.box(-12.7, 12.7, -7.7, 7.7, 8.6, 9.5, '#fffaf0', '#ffe9cf'); o.cyl(0, 0, 7.4, 9.5, 10.8, '#fffaf0'); o.cyl(0, 0, 6.5, 10.8, 14.6, CREAM)
        for g in (-64, -38, -12, 14, 40, 66): g = math.radians(g); (x0, y0), (x1, y1) = o.p(6.55 * math.sin(g), -6.55 * math.cos(g), 11.5), o.p(6.55 * math.sin(g), -6.55 * math.cos(g), 13.8); s.line(x0, y0, x1, y1, fog('#ffe06a', o.x, o.Z, .4, True), max(1.4, .85 * o.u * math.cos(g)))
        o.cyl(0, 0, 7.1, 14.6, 15.3, '#fffaf0'); o.dome(0, 0, 6.7, 15.3, COPPER, .98); o.cyl(0, 0, 1.3, 21.6, 24, '#fffaf0'); o.dome(0, 0, 1.6, 24, GOLDEN, 1.5, 0)
    def porch():
        for j in range(3): o.box(-8 + j * .4, 8 - j * .4, -13.2 + j * .8, -7, j * .4, j * .4 + .4, '#fffaf0')
        o.face([(-6.5, -7.1, 7), (6.5, -7.1, 7), (6.5, -7.1, 1.2), (-6.5, -7.1, 1.2)], '#c98a6a'); o.wins((-6.5, -7.15), (6.5, -7.15), 1.2, 6.6, 5, 1, 2, 1, .5, .9, True)
        for q in (-6.4, -3.9, -1.3, 1.3, 3.9, 6.4): (x0, y0), (x1, y1) = o.p(q, -10.6, 1.2), o.p(q, -10.6, 7); s.line(x0, y0, x1, y1, o.air('#fffaf0'), max(1.6, .95 * o.u)); s.line(x0 + .32 * o.u, y0, x1 + .32 * o.u, y1, o.air('#d9a9b8'), max(.8, .3 * o.u))
        o.box(-7.6, 7.6, -11.4, -7, 7, 8, '#fffaf0'); o.gable(-7.6, 7.6, -11.4, -7.6, 8, 10.4, '#fff3da', '#ffe2bd', 'b', .4)
    order(o, lambda: wing(-27, -12, 1), centre, lambda: wing(12, 27, 8)); porch()
    for a, b, h, n in ((-25, -11, 7, 'pink'), (-17, -10.500, 6.500, 'lime'), (24, -11, 7, 'gold'), (17, -11, 6.500, 'red'), (-30, -4, 8, 'gold'), (32, -5, 8, 'green'), (-28, -20, 7, 'red'), (27, -21, 7, 'pink')): o.tree(n, a, b, h)
    for a, b in ((-4, -15), (4.500, -15), (-9, -21.500), (9, -21.500)): o.lamp(a, b)
    for a, b, c, z in ((-1.500, -24, '#ff4f79', 0), (1.500, -25.500, '#ffd23f', 1), (-11, -18.500, '#3aa8f5', 3), (8, -17.500, '#ff8a2e', 2), (13, -23.500, '#8a5cf6', 1), (-14, -24.500, '#ff7ab8', 0)): o.folk(a, b, c, SKIN[z])
def campus_brick(x, y, rot=8, k=1., green=True):
    o = Site(x, y, rot, k)
    if green: o.oval(0, -8, 30, 20, '#1f9f78'); o.oval(0, -8, 27.5, 18, '#46c983'); o.walk([(0, -5), (0, -26)], 3.4); o.walk([(-24, -19), (0, -17), (24, -19)], 2.4)
    for q in ((-17, 17, -5, 5, 9), (-17, -9, -15, -5, 7), (9, 17, -15, -5, 7), (-3, 3, -4, 3, 20)): o.shadow(*q)
    for a, h, n in ((-22, 9, 'gold'), (-13, 8, 'red'), (13, 8, 'gold'), (23, 9, 'green')): o.tree(n, a, 8, h)
    o.box(-17, 17, -5, 5, 0, 8.4, BRICK); o.wins((-17, -5), (17, -5), .6, 8, 13, 2, 3, .62, .46, .6); o.wins((17, -5), (17, 5), .6, 8, 4, 2, 4, .5, .46, .6); o.wins((-17, 5), (-17, -5), .6, 8, 4, 2, 4, .5, .46, .6)
    for q in (-13, 12): o.box(q - .9, q + .9, .4, 2.2, 8, 15, '#c2434a')
    o.box(-17.5, 17.5, -5.5, 5.5, 8.4, 9, '#fffaf0'); o.gable(-17.5, 17.5, -5.5, 5.5, 9, 13.6, SLATE, BRICK)
    for q in (-12, -7, 7, 12): o.box(q - 1.1, q + 1.1, -4.6, -2, 9.4, 11.4, '#fffaf0'); o.wins((q - 1.1, -4.65), (q + 1.1, -4.65), 9.5, 11.4, 1, 1, 1, 1, .6, .8); o.gable(q - 1.1, q + 1.1, -4.6, -1.500, 11.4, 12.8, SLATE, '#fffaf0', 'b', .2)
    o.box(-3.4, 3.4, -4.4, 2.4, 8.4, 17.6, '#fff3dc'); x0, y0 = o.p(0, -4.45, 14.6); s.ellipse(x0, y0, 2.1 * o.u, 2.1 * o.u, o.air('#8a4a5a')); s.ellipse(x0, y0, 1.7 * o.u, 1.7 * o.u, '#fffbe6'); s.path(f'M{f1(x0)} {f1(y0-1.2*o.u)}V{f1(y0)}L{f1(x0+.9*o.u)} {f1(y0+.4*o.u)}', stroke='#2a1450', sw=max(1, .3 * o.u))
    o.box(-4, 4, -5, 3, 17.6, 18.4, '#ffffff'); o.box(-2.5, 2.5, -3.5, 1.5, 18.4, 22, '#fff3dc'); o.wins((-2.5, -3.55), (2.5, -3.55), 18.6, 21.8, 2, 1, 1, 1, .56, .9, True); o.wins((2.5, -3.5), (2.5, 1.5), 18.6, 21.8, 2, 1, 1, 1, .56, .9, True); o.box(-3, 3, -4, 2, 22, 22.7, '#ffffff'); o.hip(-2.8, 2.8, -3.8, 1.8, 22.7, 30, COPPER, 0, .2); x0, y0 = o.p(0, -1, 30); s.circle(x0, y0, .7 * o.u, GOLDEN)
    o.box(-3.6, 3.6, -7, -5, 0, 7, '#fff3dc'); o.wins((-3.6, -7.05), (3.6, -7.05), .3, 6.4, 3, 1, 2, 1, .5, .9, True); o.gable(-3.6, 3.6, -7, -4, 7, 9.6, '#fffaf0', '#fff3dc', 'b', .3)
    def wing(a0, a1, sd): o.box(a0, a1, -15, -5, 0, 7, BRICK); o.wins((a0, -15), (a1, -15), .5, 6.6, 3, 2, sd, .62, .46, .6); o.wins((a1, -15), (a1, -5), .5, 6.6, 4, 2, sd + 1, .62, .46, .6); o.wins((a0, -5), (a0, -15), .5, 6.6, 4, 2, sd + 1, .62, .46, .6); o.box(a0 - .4, a1 + .4, -15.4, -5, 7, 7.5, '#fffaf0'); o.gable(a0 - .4, a1 + .4, -15.4, -5, 7.5, 11.2, SLATE, BRICK, 'b')
    order(o, lambda: wing(-17, -9, 5), lambda: wing(9, 17, 7))
    if green:
        for a, b, h, n in ((-22, -12, 7, 'red'), (22, -12, 7, 'gold'), (-20, -21, 6, 'lime'), (20, -21, 6, 'pink')): o.tree(n, a, b, h)
        for a, b in ((-3, -15), (3.500, -21)): o.lamp(a, b)
        for a, b, c, z in ((-1, -19, '#ff7ab8', 3), (1.800, -20, '#3aa8f5', 1), (9, -18.500, '#ffd23f', 0)): o.folk(a, b, c, SKIN[z])
def campus_gothic(x, y, rot=14, k=1.):
    o = Site(x, y, rot, k); o.oval(3, -7, 32, 20, '#16878a'); o.oval(3, -7, 29.5, 17.8, '#2fb588'); o.walk([(0, -4), (1, -14), (-6, -24)], 3); o.walk([(1, -14), (22, -17), (31, -12)], 2.4)
    ST, RF = '#ffdcb4', '#7a5cf0'
    for q in ((4, 27, -4.5, 4.5, 11), (-22, -4, -3.5, 3.5, 8), (-4, 4, -4, 4, 26)): o.shadow(*q)
    for a, h, n in ((-20, 9, 'teal'), (-11, 10, 'pine'), (12, 10, 'pine'), (22, 9, 'teal'), (30, 8, 'red')): o.tree(n, a, 8, h)
    def low(): o.box(-22, -4, -3.5, 3.5, 0, 6.4, ST); o.wins((-22, -3.5), (-4, -3.5), .5, 6, 8, 1, 3, .7, .56, .84, True); o.wins((-22, 3.5), (-22, -3.5), .5, 6, 3, 1, 3, .7, .56, .84, True); o.gable(-22, -4, -3.5, 3.5, 6.4, 11, RF, ST)
    def nave():
        o.box(4, 27, -4.5, 4.5, 0, 9.4, ST); o.wins((4, -4.5), (27, -4.5), .8, 9, 7, 1, 6, .8, .5, .9, True); o.wins((27, -4.5), (27, 4.5), 1, 9.4, 1, 1, 6, 1, .5, .9, True); o.gable(4, 27, -4.5, 4.5, 9.4, 16.6, RF, ST)
        for i in range(8): a = 4.6 + i * 3.14; o.box(a - .35, a + .35, -5.8, -4.5, 0, 7.4, '#fff0d8'); o.hip(a - .35, a + .35, -5.8, -4.5, 7.4, 9.4, '#fff0d8', 0, 0)
    def tower():
        for a, b in ((-3.7, 3.7), (3.7, 3.7)): o.box(a - .9, a + .9, b - .9, b + .9, 0, 26, ST); o.hip(a - .9, a + .9, b - .9, b + .9, 26, 31, '#fff0d8', 0, .1)
        o.box(-3.8, 3.8, -3.8, 3.8, 0, 25, ST); o.wins((-3.8, -3.8), (3.8, -3.8), 15.5, 24, 2, 1, 2, 1, .52, .9, True); o.wins((3.8, -3.8), (3.8, 3.8), 15.5, 24, 2, 1, 2, 1, .52, .9, True); o.wins((-3.8, 3.8), (-3.8, -3.8), 15.5, 24, 2, 1, 2, 1, .52, .9, True); o.wins((-3.8, -3.8), (3.8, -3.8), 7.5, 14.5, 2, 1, 2, .5, .4, .9, True); o.wins((3.8, -3.8), (3.8, 3.8), 7.5, 14.5, 2, 1, 2, .5, .4, .9, True); o.wins((-3.8, -3.8), (3.8, -3.8), 0, 6.4, 1, 1, 2, 1, .5, .95, True)
        for a, b in ((-3.7, -3.7), (3.7, -3.7)): o.box(a - .9, a + .9, b - .9, b + .9, 0, 26, '#ffe8c8'); o.hip(a - .9, a + .9, b - .9, b + .9, 26, 31, '#fff0d8', 0, .1)
    order(o, low, tower, nave)
    for a, b, h, n in ((-24, -9, 8, 'red'), (-15, -9, 7, 'gold'), (12, -11, 7, 'pink'), (30, -6, 7, 'gold'), (22, -20, 6.500, 'lime'), (-14, -19, 6.500, 'pine')): o.tree(n, a, b, h)
    for a, b in ((-2.800, -11), (8, -15.500)): o.lamp(a, b)
    for a, b, c, z in ((-1, -16, '#ffd23f', 0), (4, -15.200, '#ff4f79', 3), (15, -16.300, '#3aa8f5', 2)): o.folk(a, b, c, SKIN[z])
def campus_mission(x, y, rot=12, k=1.):
    o = Site(x, y, rot, k); W_, RD = '#fff1cf', '#f2583e'; o.oval(0, -7, 31, 19, '#f6a860'); o.oval(0, -8, 27, 15, '#ffcf8a'); o.oval(-4, -13, 5.2, 3.7, '#fff1cf'); o.oval(-4, -13, 4, 2.7, '#2f9fe6'); o.walk([(17, -4), (10, -13), (-14, -20)], 2.6, '#fff1cf')
    for q in ((-22, 13, -4, 4, 7), (13, 20, -3.5, 3.5, 17)): o.shadow(*q)
    for a, h in ((-24, 13), (-15, 15), (-6, 14), (8, 15), (24, 14)): o.tree('palm', a, 7, h)
    o.box(-22, 13, -4, 4, 0, 6, W_); o.wins((-22, -4), (13, -4), .1, 5.4, 11, 1, 4, .5, .62, .92, True, dark='#8f3a4a'); o.wins((-22, 4), (-22, -4), .1, 5.4, 3, 1, 4, .5, .6, .9, True); o.hip(-22, 13, -4, 4, 6, 9.6, RD, 4, .9)
    for i in range(12): (x0, y0), (x1, y1) = o.p(-19 + i * 2.65, 0, 9.6), o.p(-21.500 + i * 3.1, -4.9, 6); s.line(x0, y0, x1, y1, o.air('#ffa07a'), max(.8, .22 * o.u))
    o.box(13, 20, -3.5, 3.5, 0, 13, W_); o.wins((13, -3.5), (20, -3.5), 8.6, 12.6, 2, 1, 1, 1, .5, .9, True); o.wins((20, -3.5), (20, 3.5), 8.6, 12.6, 2, 1, 1, 1, .5, .9, True); o.wins((13, -3.5), (20, -3.5), 0, 5.6, 1, 1, 1, 1, .42, .95, True); o.box(12.6, 20.4, -3.9, 3.9, 13, 13.8, '#ffffff'); o.cyl(16.5, 0, 2.7, 13.8, 16.2, W_); o.dome(16.5, 0, 3.1, 16.2, '#2f8fe6', 1.05, 2); x0, y0 = o.p(16.5, 0, 19.6); s.circle(x0, y0, .7 * o.u, GOLDEN)
    for a, b, h in ((-21, -9, 12), (22, -9, 12), (4, -19, 11)): o.tree('palm', a, b, h)
    for a, b, h in ((-13, -9, 4), (-8, -8.500, 3.600), (9, -9, 4)): o.tree('pink', a, b, h)
    for a, b, c, z in ((-1, -17, '#8a5cf6', 1), (2, -16, '#ffffff', 0)): o.folk(a, b, c, SKIN[z])
def campus_lab(x, y, rot=-10, k=1.):
    """a glass laboratory, a hall of glowing computers, an observatory"""
    o = Site(x, y, rot, k); GL, FR = '#4fb8f2', '#fff3da'; o.oval(2, -4, 42, 24, '#1f9f78'); o.oval(2, -4, 39.500, 22, '#46c983'); o.oval(-6, -9, 22, 11, '#5fdb8f'); o.walk([(-34, -16), (-8, -14), (16, -13), (36, -8)], 3.2); o.walk([(-2, -14), (-2, -6)], 5); o.walk([(23, -12), (23, -5)], 3)
    for q in ((-30, -16, -4, 6, 14), (-13, 13, -5, 6, 9), (17, 30, -5, 7, 12)): o.shadow(*q)
    for a, h, n in ((-34, 9, 'teal'), (-14, 10, 'gold'), (0, 9, 'green'), (15, 10, 'pink'), (34, 9, 'red')): o.tree(n, a, 11, h)
    def tall():
        o.box(-30, -16, -4, 6, 0, 9, GL, '#e6f4ff'); o.box(-28, -20, -2, 5, 9, 13, GL, '#e6f4ff')
        for A, B, h0, h1, n, m in (((-30, -4), (-16, -4), .3, 8.7, 7, 4), ((-16, -4), (-16, 6), .3, 8.7, 5, 4), ((-30, 6), (-30, -4), .3, 8.7, 5, 4), ((-28, -2), (-20, -2), 9.2, 12.8, 4, 2), ((-28, 5), (-28, -2), 9.2, 12.8, 4, 2), ((-20, -2), (-20, 5), 9.2, 12.8, 4, 2)): o.wins(A, B, h0, h1, n, m, n + m, .52, .74, .70, dark='#2f62c9', lit='#fff0a0')
    def hall():
        o.box(-13, 13, -5, 6, 0, 8.4, '#e6dcff', '#fff3da'); o.box(-13.6, 13.6, -5.8, 6.4, 8.4, 9.2, '#ffffff', '#5fd6a0'); o.face([(-12.4, -5.1, 7.8), (12.4, -5.1, 7.8), (12.4, -5.1, .4), (-12.4, -5.1, .4)], '#24125c'); cs = ['#ffffff', '#ffd23f', '#5ff0d0', '#ff7ab8', '#ff5a36', '#6fd0ff']
        for i in range(12):
            a = -11.8 + i * 1.98; o.face([(a, -5.15, 7.2), (a + 1.6, -5.15, 7.2), (a + 1.6, -5.15, .9), (a, -5.15, .9)], '#5a3fc0'); d = ''
            for j in range(7): (x0, y0), (x1, y1) = o.p(a + .3, -5.2, 1.5 + j * .8), o.p(a + 1.3, -5.2, 1.5 + j * .8); d += f'M{f1(x0)} {f1(y0)}L{f1(x1)} {f1(y1)}'
            s.path(d, stroke=cs[i % 6], sw=max(1.3, .32 * o.u), cap='butt')
        for i in range(5): a = -11 + i * 4.6; o.face([(a, 4.4, 11), (a + 3.6, 4.4, 11), (a + 3.6, .8, 9.3), (a, .8, 9.3)], '#3a6bff')
    def eye():
        o.cyl(23.500, 1, 6.4, 0, 5.4, '#ff9a6a'); o.cyl(23.500, 1, 7, 5.4, 6.3, '#fff3da'); x, y, X, Y = o.disc(23.500, 1, 6.3, 6.4); u = o.u; H_ = 6.6 * u
        s.path(f'M{f1(x-X)} {f1(y)}C{f1(x-X)} {f1(y-H_*.62)} {f1(x-X*.58)} {f1(y-H_)} {f1(x)} {f1(y-H_)}S{f1(x+X)} {f1(y-H_*.62)} {f1(x+X)} {f1(y)}A{f1(X)} {f1(Y)} 0 0 1 {f1(x-X)} {f1(y)}Z', s.grad('#fffaf0', '#d8ccff', '#9a86e8', angle=35)); s.path(f'M{f1(x-X*.80)} {f1(y-H_*.36)}Q{f1(x-X*.62)} {f1(y-H_*.78)} {f1(x-X*.28)} {f1(y-H_*.90)}', stroke='#ffffff', sw=.8 * u)
        s.path(f'M{f1(x+X*.02)} {f1(y+Y*.94)}C{f1(x-X*.02)} {f1(y-H_*.5)} {f1(x-X*.02)} {f1(y-H_*.82)} {f1(x+X*.02)} {f1(y-H_)}L{f1(x+X*.30)} {f1(y-H_*.95)}C{f1(x+X*.46)} {f1(y-H_*.72)} {f1(x+X*.50)} {f1(y-H_*.3)} {f1(x+X*.48)} {f1(y+Y*.82)}Z', '#2a1766')
        a, b = x + X * .24, y - H_ * .38; s.line(a, b, a + 4.2 * u, b - 7 * u, '#c9801f', 3 * u); s.line(a - .3 * u, b - .2 * u, a + 3.9 * u, b - 7.2 * u, '#ffcf3f', 2 * u); s.line(a + 3.4 * u, b - 5.700 * u, a + 4.4 * u, b - 7.400 * u, '#fff0b0', 3.6 * u)
        (x1, y1), (x2, y2) = o.p(23.500, -5.500, .2), o.p(23.500, -5.500, 3.4); s.line(x1, y1, x2, y2, '#ffe06a', 2.2 * u)
    order(o, tall, hall, eye)
    for a, b, h, n in ((-33, -8, 7.500, 'gold'), (-22, -9, 6.500, 'pink'), (14, -9, 6.500, 'lime'), (32, -4, 7.500, 'teal'), (-26, -19, 7, 'red'), (-9, -20, 6.500, 'lime'), (30, -15, 7, 'gold')): o.tree(n, a, b, h)
    for a, b in ((-8, -11), (5, -10.500), (18, -14)): o.lamp(a, b)
    for a, b, c, z in ((1, -12.500, '#ff4f79', 1), (3.500, -13.500, '#ffd23f', 3), (-14, -13.500, '#ffffff', 0), (12, -14, '#ff7ab8', 2), (-1, -17, '#3aa8f5', 0)): o.folk(a, b, c, SKIN[z])
def stadium(x, y, rot=-14, k=1.):
    o = Site(x, y, rot, k); A, B = 23, 16
    def ov(a, b, h, n=30): return [o.p(a * math.cos(2 * math.pi * i / n), b * math.sin(2 * math.pi * i / n), h) for i in range(n)]
    o.oval(0, 0, A + 8.500, B + 7, '#7a5cc0'); o.oval(0, 0, A + 7, B + 5.800, '#9a86e0')
    R = random.Random(5)
    for i in range(46):      # parked cars
        g = 2 * math.pi * i / 46; q = R.uniform(3, 4.700)
        if .15 < (g % (math.pi / 2)) < 1.4: X, Y = o.p((A + q) * math.cos(g), (B + q * .84) * math.sin(g)); s.ellipse(X, Y, .75 * o.u, .5 * o.u, R.choice(['#ffd23f', '#ff4f79', '#ffffff', '#3aa8f5', '#2fe0c4', '#ff8a2e']))
    s.path(pg(hull(ov(A, B, 0) + [(a - 4 * o.u, b + 1.4 * o.u) for a, b in ov(A, B, 0)])), '#1b1250', opacity=.35)
    lo, hi = ov(A, B, 0), ov(A + 1.4, B + 1.2, 8); s.path(pg(hull(lo + hi)), o.tone('#ff8f5a', (0, 0, -1)))
    d = ''
    for i in range(30):
        g = 2 * math.pi * i / 30
        if math.sin(g) < .15: (x0, y0), (x1, y1) = o.p(A * math.cos(g), B * math.sin(g), .8), o.p((A + 1) * math.cos(g), (B + .9) * math.sin(g), 6); d += f'M{f1(x0)} {f1(y0)}L{f1(x1)} {f1(y1)}'
    s.path(d, stroke=fog('#ffe06a', o.x, o.Z, .4, True), sw=1.5 * o.u, cap='butt'); s.path(pg(ov(A + 1.4, B + 1.2, 8)), '#fff3da'); s.path(pg(ov(A + .3, B + .2, 8)), o.tone('#c9356f', (0, .6, -.4)))
    R = random.Random(8); rows = [(A - 1.2, B - 1.1, 6.6), (A - 3.1, B - 2.7, 5.1), (A - 5, B - 4.3, 3.6), (A - 6.9, B - 5.900, 2.1)]; dots = {}
    for j, (a, b, h) in enumerate(rows):
        s.path(pg(ov(a + .8, b + .7, h + .7)), o.air(('#ff6f91', '#e04a80')[j % 2])); n = 74 - j * 9
        for i in range(n): g = 2 * math.pi * (i + R.random() * .5) / n; X, Y = o.p(a * math.cos(g), b * math.sin(g), h + .7); c = R.choice(['#ffffff', '#ffd23f', '#5ff0d0', '#8a5cf6', '#ffb06a', '#3aa8f5']); dots[c] = dots.get(c, '') + ball(X, Y, .42 * o.u)
    for c, d in dots.items(): s.path(d, c)
    s.path(pg(ov(A - 7.5, B - 6.4, 1.2)), '#0f7f63'); f = lambda a, b: o.p(a, b, 1.2); s.path(pg([f(-11.500, -5.200), f(11.500, -5.200), f(11.500, 5.200), f(-11.500, 5.200)]), '#35c56b')
    s.path(''.join(pg([f(q, -5.200), f(q + 1.9, -5.200), f(q + 1.9, 5.200), f(q, 5.200)]) for q in (-9.500, -5.700, -1.900, 1.900, 5.700)), '#53dc82')
    for q, c in ((-11.500, '#ff5a6e'), (9.500, '#3a7bff')): s.path(pg([f(q, -5.200), f(q + 2, -5.200), f(q + 2, 5.200), f(q, 5.200)]), c)
    s.path(''.join(pg([f(q, -5.200), f(q, 5.200)], False) for q in (-9.500, -5.700, -1.900, 0, 1.900, 5.700, 9.500)) + pg([f(-11.500, -5.200), f(11.500, -5.200), f(11.500, 5.200), f(-11.500, 5.200)]), stroke='#ffffff', sw=max(1.2, .26 * o.u))
    for a, c in ((-4, '#ffd23f'), (-2, '#ffffff'), (1.500, '#ffd23f'), (3, '#ffffff'), (6, '#ffd23f'), (-6.500, '#ffffff')): X, Y = f(a, 2.400 * math.sin(a * 2)); s.circle(X, Y, .5 * o.u, c)
    for g in (35, 145, 215, 325):   # four masts of light
        g = math.radians(g); a, b = (A + 3) * math.cos(g), (B + 3) * math.sin(g); (x0, y0), (x1, y1) = o.p(a, b), o.p(a, b, 21); X, Y = o.p(a * .25, b * .25, 1.2); u = o.u
        s.path(pg([(x1 - 2 * u, y1), (x1 + 2 * u, y1), (X + 8 * u, Y), (X - 8 * u, Y)]), '#fff6c0', opacity=.13); s.line(x0, y0, x1, y1, '#e6e2ff', max(1.6, .5 * u)); s.rect(x1 - 2.4 * u, y1 - 1.5 * u, 4.8 * u, 3 * u, '#fffbe0', r=.6 * u); glow(x1, y1, 7 * u, 6 * u, [(0, '#fffbe0', .85), (.35, '#fff0a0', .35), (1, '#ffd36a', 0)])
def farm(x, y, rot=10, k=1.):
    o = Site(x, y, rot, k); o.oval(0, -3, 17, 10, '#8fd05a')
    for q in ((-7, 5, -4, 4, 8), (7, 11, -2, 2, 12)): o.shadow(*q)
    o.box(-7, 5, -4, 4, 0, 5, '#e23a45'); o.gable(-7, 5, -4, 4, 5, 9.4, '#fff0dc', '#e23a45', 'a', .7); o.wins((-7, -4), (5, -4), 0, 4.4, 1, 1, 1, 1, .26, .95, lit='#ffe06a'); o.wins((-7, -4), (5, -4), 1.6, 4, 5, 1, 1, 0, .24, .6, dark='#fff0dc')
    o.cyl(9, 0, 2, 0, 9.6, '#dfe6ff'); o.dome(9, 0, 2.2, 9.6, '#7fa8f0', .9, 0)
    for a, b, h, n in ((-12, 2, 7, 'green'), (13, 3, 7, 'gold'), (-11, -7, 5, 'red')): o.tree(n, a, b, h)
def house(x, y, k, rot, q, rf):
    o = Site(x, y, rot, k); o.shadow(-3, 3, -2.3, 2.3, 6); o.box(-3, 3, -2.3, 2.3, 0, 3.8, q); o.wins((-3, -2.3), (3, -2.3), .9, 3.4, 3, 1, 1, 1, .46, .7); o.wins((3, -2.3), (3, 2.3), .9, 3.4, 2, 1, 1, 1, .46, .7); o.wins((-3, 2.3), (-3, -2.3), .9, 3.4, 2, 1, 1, 1, .46, .7); o.box(1.1, 2.1, .3, 1.3, 4.5, 7.8, '#d9705a'); o.gable(-3, 3, -2.3, 2.3, 3.8, 7, rf, q, 'a', .6)
def village(P):
    R = random.Random(6); W_, RF = ['#fff0d2', '#ffc2a8', '#b8ecff', '#ffe08a', '#e0ceff'], ['#e8504a', '#7a5cf0', '#1a9a93', '#ff8a2e', '#2f7fe0']
    for i, (x, y, k) in enumerate(sorted(P, key=lambda v: v[1])): house(x, y, k, R.choice((-38, -26, 30, 42)), W_[i % 5], RF[(i * 2) % 5])

# =====================================================================================  the balloon
RB, RV, BC, LEAN, UP = 384, 372, (1214, 1040), math.radians(9), math.radians(9)     # half width, top height, centre, lean to the right, seen from a little below
def prof(t):
    """outline of the envelope, turned around its axis: 0 = crown, 1 = mouth -> (radius, height)"""
    if t < .8: f = math.radians(128) * t / .8; return RB * math.sin(f), RV * math.cos(f)
    q = (t - .8) / .2; f = math.radians(128); r0, h0 = RB * math.sin(f), RV * math.cos(f); r1, h1 = 150, -402; m0 = (RB * math.cos(f) * .62, -RV * math.sin(f) * .62); m1 = (-70, -165)
    a, b, c, d = 2*q**3 - 3*q*q + 1, q**3 - 2*q*q + q, -2*q**3 + 3*q*q, q**3 - q*q
    return a * r0 + b * m0[0] + c * r1 + d * m1[0], a * h0 + b * m0[1] + c * h1 + d * m1[1]
def lean(x, y, c=None): c = c or BC; return c[0] + x * math.cos(LEAN) - y * math.sin(LEAN), c[1] + x * math.sin(LEAN) + y * math.cos(LEAN)
def edge(t):
    """how far round (degrees) the envelope can be seen at height t"""
    (r0, h0), (r1, h1) = prof(max(0, t - .004)), prof(min(1, t + .004)); nr, nh = h0 - h1, r1 - r0; q = math.tan(UP) * nh / (nr or 1e-6)
    return 0 if q >= 1 else 180 if q <= -1 else math.degrees(math.acos(q))
SEAM = [-84, -54, -24, 6, 36, 66, 96]                    # six gores in sight, five rows: 30 patches, one for each chapter
ROWS = [0, .33, .485, .63, .77, .905]
def env(t, lam, puff=True, out=1.):
    e = edge(t); lam = max(-e, min(e, lam)); r, h = prof(t)
    if puff: r *= 1 + .024 * abs(math.sin(math.pi * ((lam + 84) / 30))) * min(1, t * 3)
    l = math.radians(lam); r *= out; return lean(r * math.sin(l), -(h * math.cos(UP) + r * math.cos(l) * math.sin(UP)))
def outline(t1=1.):
    T = [t1 * k / 70 for k in range(71)]; T = [t for t in T if edge(t) > 1]; e = edge(t1)
    return [env(t, edge(t), out=1.0) for t in T[::-1]] + [env(t, -edge(t)) for t in T] + [env(t1, -e + 2 * e * (.5 - .5 * math.cos(math.pi * k / 24))) for k in range(25)]
MOUTH = lean(0, 402 * math.cos(UP))                      # centre of the opening
PATCH = {'coral-dusk': ('#ff6250', '#ffd23f'), 'raspberry': ('#e01f70', '#ff9ec4'), 'crimson': ('#e0303e', '#ffcb3d'), 'sunflower': ('#ffc52b', '#f08a1c'), 'marigold': ('#ff9410', '#ffe98f'), 'tangerine': ('#ff6a2e', '#ffd34d'),
         'harbor': ('#4a93d9', '#d6ecff'), 'ocean-deep': ('#1779d4', '#66d3ee'), 'violet-gold': ('#9440d6', '#eec4ff'), 'mint-morning': ('#17c2a4', '#d9fbe0'), 'lagoon': ('#10a9bd', '#b8f2d8'), 'canyon': ('#f0566c', '#ffc36b'),
         'cobalt': ('#2f6bff', '#a9d4ff'), 'peach-sky': ('#ff9d80', '#fff0dc'), 'copper': ('#e0803f', '#ffd79a'), 'royal': ('#6f45f5', '#ffb3d1'), 'candy': ('#ff55a3', '#ffe27a'), 'orchid': ('#e052cf', '#ffd0e8'),
         'lime-pop': ('#86d649', '#f4fba0'), 'papaya': ('#ff8740', '#ffe9a6'), 'aurora': ('#0fa38f', '#9cf0a8'), 'teal-pink': ('#22c2b0', '#dcfff4'), 'berry-ice': ('#a184ff', '#ffd9f3'), 'evergreen': ('#249b70', '#ffe7b3'),
         'plum-night': ('#7a3fd0', '#ff9fe0'), 'desert': ('#86d0f5', '#ffffff'), 'spring': ('#74d052', '#f5ffd9'), 'firefly': ('#ffe14a', '#ff8a3d'), 'glacier': ('#6fc0ff', '#ffffff'), 'maple-falls': ('#ef5a38', '#ffdcb0'), 'bubblegum': ('#ff8fc4', '#fff0b8')}
QUILT = [['cobalt', 'orchid', 'lagoon', 'violet-gold', 'harbor', 'evergreen'], ['mint-morning', 'royal', 'candy', 'ocean-deep', 'crimson', 'peach-sky'], ['raspberry', 'aurora', 'sunflower', 'berry-ice', 'spring', 'maple-falls'],
         ['glacier', 'canyon', 'desert', 'coral-dusk', 'teal-pink', 'plum-night'], ['copper', 'lime-pop', 'papaya', 'firefly', 'tangerine', 'marigold']]          # cool near the stars, warm near the flame
STUFF = [['stripe', 'dots', 'wave', 'scale', 'stripe', 'plain'], ['check', 'zig', 'geese', 'dots', 'leaf', 'stripe'], ['dots', 'scale', 'nest', 'stripe', 'zig', 'check'], ['wave', 'diamond', 'dots', 'geese', 'hoop', 'stripe'], ['stripe', 'zig', 'check', 'leaf', 'dots', 'wave']]
def cloth(kind, M, col):
    """a printed pattern in patch coordinates (0..1, 0..1), bent onto the balloon by M"""
    def L(p0, q0, p1, q1, n=5): return [M(p0 + (p1 - p0) * k / n, q0 + (q1 - q0) * k / n) for k in range(n + 1)]
    def Q(p0, q0, p1, q1, n=5): return pg(L(p0, q0, p0, q1, n) + L(p1, q1, p1, q0, n)) if q1 - q0 > p1 - p0 else pg(L(p0, q0, p1, q0, n) + L(p1, q1, p0, q1, n))
    d = ''
    if kind == 'stripe': d = ''.join(Q((k + .28) / 5, 0, (k + .72) / 5, 1) for k in range(5))
    if kind == 'check': d = ''.join(Q(i / 5, j / 5, (i + 1) / 5, (j + 1) / 5, 1) for i in range(5) for j in range(5) if (i + j) % 2 == 0)
    if kind == 'dots':
        for j in range(5):
            for i in range(5 - j % 2): x, y = (i + (.5 if j % 2 == 0 else 1)) / 5, (j + .5) / 5; d += sm([M(x + .056 * math.cos(a), y + .062 * math.sin(a)) for a in (0, 1.257, 2.513, 3.77, 5.027)], True)
    if kind == 'zig':
        for j in range(4): y = (j + .22) / 4; d += pg([M(k / 8, y + (.11 if k % 2 else 0)) for k in range(9)] + [M(k / 8, y + .105 + (.11 if k % 2 else 0)) for k in range(8, -1, -1)])
    if kind == 'wave':
        for j in range(4): y = (j + .3) / 4; d += sm([M(k / 8, y + .034 * math.sin(k * math.pi / 2)) for k in range(9)]) + sm([M(k / 8, y + .1 + .034 * math.sin(k * math.pi / 2)) for k in range(8, -1, -1)], start='L') + 'Z'
    if kind == 'scale':
        for j in range(5):
            for i in range(4 + j % 2): x, y = (i + (0 if j % 2 else .5)) / 4, j / 5; P = [(x + .108 * math.cos(a), y + .025 + .145 * math.sin(a)) for a in (0, .63, 1.26, 1.57, 1.88, 2.51, 3.14)]; d += pg([M(clamp(u), clamp(v)) for u, v in P])
    if kind == 'geese':
        for j in range(4):
            for i in range(4): x, y = i / 4, j / 4; d += pg([M(x + .02, y + .225), M(x + .125, y + .03), M(x + .23, y + .225)])
    if kind == 'diamond':
        for j in range(4):
            for i in range(4 - j % 2): x, y = (i + (.5 if j % 2 == 0 else 1)) / 4, (j + .5) / 4; d += pg([M(x - .1, y), M(x, y - .115), M(x + .1, y), M(x, y + .115)])
    if kind == 'leaf':
        for j in range(4):
            for i in range(4 - j % 2):
                x, y = (i + (.5 if j % 2 == 0 else 1)) / 4, (j + .5) / 4; k = 1 if (i + j) % 2 else -1; A, B, C, D = M(x - .08 * k, y + .08), M(x + .08 * k, y - .08), M(x - .09 * k, y - .07), M(x + .09 * k, y + .07); d += f'M{f1(A[0])} {f1(A[1])}Q{f1(C[0])} {f1(C[1])} {f1(B[0])} {f1(B[1])}Q{f1(D[0])} {f1(D[1])} {f1(A[0])} {f1(A[1])}Z'
    if kind == 'nest':
        for m in (.04, .19, .34): w = .075; d += Q(m, m, 1 - m, m + w) + Q(m, 1 - m - w, 1 - m, 1 - m) + Q(m, m + w, m + w, 1 - m - w) + Q(1 - m - w, m + w, 1 - m, 1 - m - w)
    if kind == 'hoop':
        for j in range(3):
            for i in range(3): x, y = (i + .5) / 3, (j + .5) / 3; d += ''.join(sm([M(x + r * math.cos(a), y + r * 1.05 * math.sin(a)) for a in A], True) for r, A in ((.125, [k * .785 for k in range(8)]), (.072, [-k * .785 for k in range(8)])))
    return d
def envelope():
    out = outline(); BLOCK.append(('poly', out)); shape = pg(out); mx, my = MOUTH
    # the opening, bright from the flame
    ring = [lean(150 * math.sin(math.radians(l)), 402 * math.cos(UP) - 150 * math.cos(math.radians(l)) * math.sin(UP)) for l in range(0, 360, 10)]; BLOCK.append(('poly', ring))
    s.path(pg(ring), soft('radial', [(0, '#fffbe0', 1), (.55, '#ffd76a', 1), (1, '#f08a3a', 1)], cx=mx, cy=my + 6, r=150))
    s.path(pg(ring), stroke='#d9762a', sw=5); flame()
    cut = s.clip(f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cut}">'); s.path(shape, '#7a3fd0')
    chapters = [u['palette'] for u in sorted(json.load(open('/home/user/sky-book/data/unis.json', encoding='utf8')), key=lambda u: u['rank'])][:30]      # one patch in the color of each chapter
    flat_q = [c for r in QUILT for c in r]; spare = [c for c in chapters if c not in flat_q]; quilt = [c if c in chapters or not spare else spare.pop(0) for c in flat_q]
    for j in range(5):
        for i in range(6):
            t0, t1, a, b = ROWS[j], ROWS[j + 1], SEAM[i] - (12 if i == 0 else 0), SEAM[i + 1]; name = quilt[j * 6 + i]; col, two = PATCH.get(name) or (PALETTES[name]['a'], PALETTES[name]['b'])
            def M(p, q): return env(t0 + (t1 - t0) * q, a + (b - a) * p)
            E = [.5 - .5 * math.cos(math.pi * k / 12) for k in range(13)]; V = [k / 9 for k in range(10)]
            s.path(pg([M(p, 0) for p in E] + [M(1, q) for q in V] + [M(p, 1) for p in E[::-1]] + [M(0, q) for q in V[::-1]]), col)
            d = cloth(STUFF[j][i], M, col)
            if d: s.path(d, mix(col, two, .50))
    # each gore bulges: a light flank and a shaded one along the seams
    for i in range(6):
        T = [k / 40 for k in range(41) if edge(k / 40) > 1 and k / 40 <= .905]
        for a, b, c, o in ((SEAM[i] + 22.5, SEAM[i + 1], '#2a0f66', .12), (SEAM[i] + 26.5, SEAM[i + 1], '#2a0f66', .14), (SEAM[i] + .1, SEAM[i] + 6, '#ffffff', .15)):
            s.path(pg([env(t, a) for t in T] + [env(t, b) for t in T[::-1]]), c, opacity=o)
    # stitches and tapes
    st = ''
    for t in ROWS[1:5]:
        e = edge(t); st += ''.join(pg([env(t + dt, -e + 2 * e * (.5 - .5 * math.cos(math.pi * k / 26))) for k in range(27)], False) for dt in (-.0075, .0075))
    s.path(''.join(pg([env(t, -edge(t) + 2 * edge(t) * (.5 - .5 * math.cos(math.pi * k / 26))) for k in range(27)], False) for t in ROWS[1:5]), stroke='#3b1470', sw=2.6, opacity=.55)
    T = [k / 44 for k in range(45) if edge(k / 44) > 1 and k / 44 <= .905]
    for lam in SEAM[1:6]: st += ''.join(pg([env(t, lam + q) for t in T if abs(lam) < edge(t)], False) for q in (-1.7, 1.7))
    s.path(st, stroke='#fff6df', sw=2.2, dash='9 7', opacity=.7, cap='butt')
    for lam in SEAM[1:6]: P = pg([env(t, lam) for t in T if abs(lam) < edge(t)], False); s.path(P, stroke='#5a1f7d', sw=6.5); s.path(P, stroke='#ffcf6a', sw=3.2)
    # light: the flame shines through the cloth from below, the edges sink into the evening, cool starlight on the left, sunset on the lower right
    s.path(shape, soft('radial', [(0, '#1a0a52', 0), (.66, '#1a0a52', 0), (.86, '#1a0a52', .24), (1, '#12063f', .58)], cx=BC[0] + 4, cy=BC[1] + 62, r=440))
    s.path(shape, soft('radial', [(0, '#fffbdc', .97), (.14, '#fff0a0', .80), (.30, '#ffd257', .42), (.48, '#ffae3a', .15), (.75, '#ff8a3a', .04), (1, '#ff6a3a', 0)], cx=mx + 8, cy=my - 24, r=600))
    e = [(env(t, -edge(t)), env(t, -edge(t) + w)) for t, w in [(k / 50, 10 * math.sin(math.pi * clamp((k / 50 - .06) / .62)) + .1) for k in range(4, 35)] if edge(t) > 1]; s.path(pg([a for a, b in e] + [b for a, b in e[::-1]]), '#d9c6ff', opacity=.6)
    e = [(env(t, edge(t)), env(t, edge(t) - w)) for t, w in [(k / 50, 10 * math.sin(math.pi * clamp((k / 50 - .40) / .50)) + .1) for k in range(20, 46)] if edge(t) > 1]; s.path(pg([a for a, b in e] + [b for a, b in e[::-1]]), '#ffc27a', opacity=.75)
    s.raw('</g>'); s.path(sm([env(.285 + .034 * k, -60 - .9 * k) for k in range(6)]), stroke='#ffffff', sw=11, opacity=.36); s.path(ball(*env(.505, -65), 6), '#ffffff', opacity=.36)
    # skirt: a golden hem and a ring of little flags
    e0, e1 = edge(.905), 90
    def hem(t0, t1, c, o=None): s.path(pg([env(t0, -92 + 184 * k / 24, False, 1.012) for k in range(25)] + [env(t1, 92 - 184 * k / 24, False, 1.012) for k in range(25)]), c, opacity=o)
    hem(.905, 1, '#ffb02e'); hem(.905, .918, '#fff0b8'); cols = ['#ff4f79', '#17c2a4', '#7a4ff0', '#ff6a2e', '#1c9be0', '#ff55a3']
    for k in range(12): a = -90 + 15 * k; s.path(pg([env(.925, a + 1, False, 1.012), env(.925, a + 14, False, 1.012), env(.99, a + 7.5, False, 1.012)]), cols[k % 6])
    s.path(pg([env(1, -90 + 7.5 * k, False, 1.012) for k in range(25)], False), stroke='#ffe08a', sw=8)
# =====================================================================================  burner, ropes, basket
BK, SW = (1100, 1760), 3.5                               # middle of the basket rim, and how far the basket swings
def bk(x, y): a = math.radians(SW); return BK[0] + x * math.cos(a) - y * math.sin(a), BK[1] + x * math.sin(a) + y * math.cos(a)
def cord(pts, w, c='#f2c787', d='#8a4a3a', twist=True):
    """a rope: dark edge, light body, twisted strands"""
    p = pg(pts, False) if len(pts) < 3 else sm(pts); s.path(p, stroke=d, sw=w + 2.4); s.path(p, stroke=c, sw=w)
    if twist: s.path(p, stroke=darken(c, .28), sw=w * .8, dash=f'{f1(w*.45)} {f1(w*1.25)}', cap='butt')
def ropes(front):
    """from the hem of the envelope to the rim of the basket"""
    if not front:
        for lam, x, y in ((-50, -190, -44), (-18, -66, -52), (18, 66, -52), (50, 190, -44)): cord([lean(150 * math.sin(math.radians(lam)), 402 * math.cos(UP) + 150 * math.cos(math.radians(lam)) * math.sin(UP)), bk(x, y)], 4.4, '#d99a66', '#6e3a44', False)
    else:
        for lam, x in ((-90, -292), (90, 292)): a = env(.93, lam, False, 1.012); b = bk(x, 0); cord([a, b], 7); BLOCK.append(('line', [a, b], 14))
BURN = lean(-2, 402 * math.cos(UP) + 62)
def flame():
    mx, my = MOUTH; x, y = BURN
    glow(mx + 2, my + 30, 340, 260, [(0, '#fffbe0', .95), (.25, '#fff0a0', .72), (.55, '#ffd36a', .28), (1, '#ffb04a', 0)])
    with s.at(x, y, 1, 9):
        s.path('M0 8C-46 -10 -52 -56 -28 -98C-22 -78 -16 -76 -12 -88C-10 -118 4 -146 18 -170C20 -136 46 -110 47 -62C48 -22 26 -2 0 8Z', '#ff8a1f')
        s.path('M0 6C-32 -8 -36 -44 -17 -72C-10 -60 -4 -64 0 -78C4 -100 12 -114 18 -128C20 -98 33 -80 32 -50C31 -18 18 0 0 6Z', '#ffd23f'); s.path('M2 5C-16 -4 -18 -26 -6 -46C2 -38 8 -48 12 -62C18 -46 20 -32 18 -20C16 -4 12 3 2 5Z', '#fffbe6')
        for q in (-17, 17): s.rect(q - 14, 2, 28, 25, '#d3dcf8', r=6); s.rect(q + 4, 2, 10, 25, '#7f86c9', r=5); s.path(f'M{q-12} 10H{q+12}M{q-12} 18H{q+12}', stroke='#7f86c9', sw=2.6); s.path(f'M{q-9} 2Q{q} -11 {q+9} 2Z', '#ffe9a0')
        s.path('M-46 31H46', stroke='#4a2458', sw=12); s.path('M-46 29H46', stroke='#b98ad0', sw=5)
WH, WB, DEEP = 292, 250, 236                             # basket: half width at the rim and at the foot, depth
def wv(u, v):
    """point on the front of the basket: u = -1..1 across, v = 0 rim .. 1 foot"""
    q = math.sin(u * 1.22) / math.sin(1.22); w = WH + (WB - WH) * v; return q * w, 30 * (1 - q * q) + (DEEP + 6 * (1 - q * q)) * v
def basket_back():
    with s.at(*BK, 1, SW):
        s.path(f'M{-WH} 0C{-WH+30} -40 -160 -58 0 -58S{WH-30} -40 {WH} 0C{WH-30} 30 160 44 0 44S{-WH+30} 30 {-WH} 0Z', s.grad('#4a1c3f', '#8a3f35', angle=90))
        s.path(f'M{-WH+6} 0C{-WH+34} -38 -160 -56 0 -56S{WH-34} -38 {WH-6} 0', stroke='#5c2438', sw=24); s.path(f'M{-WH+6} -2C{-WH+34} -40 -160 -58 0 -58S{WH-34} -40 {WH-6} -2', stroke='#b5623c', sw=17); s.path(f'M{-WH+30} -20C{-WH+60} -46 -150 -62 0 -62S{WH-60} -46 {WH-30} -20', stroke='#f2a866', sw=5)
def basket_front():
    foot = [(1, .90), (.985, .955), (.95, .99), (.89, 1.0)]; front = [wv(-1 + k / 14, 0) for k in range(29)] + [wv(1, v / 8) for v in range(1, 8)] + [wv(u, v) for u, v in foot] + [wv(.8 - 1.6 * k / 16, 1) for k in range(17)] + [wv(-u, v) for u, v in foot[::-1]] + [wv(-1, v / 8) for v in range(7, 0, -1)]
    BLOCK.append(('poly', [bk(*p) for p in front]))
    with s.at(*BK, 1, SW):
        d = pg(front); s.path(d, '#6b2c33')
        cut = s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cut}">'); A, B, C, D, n, m = '', '', '', '', 12, 13
        for k in range(2 * n + 1): D += pg([wv(clamp(-1 + k / n, -1, 1), v / 6) for v in range(7)], False)
        s.path(D, stroke='#9a4a37', sw=7, cap='butt')
        for j in range(m):
            for i in range(-1, n + 1):
                u0 = -1 + 2 * (i + (.5 if j % 2 else 0)) / n; u1 = u0 + 2 / n; v0, v1 = (j - .16) / m, (j + 1.16) / m
                if u1 < -.98 or u0 > .98: continue
                u0, u1 = max(-1.02, u0 + .002), min(1.02, u1 - .002); um = (u0 + u1) / 2; w = (u1 - u0) * .27; vm = (v0 + v1) / 2
                P = [wv(u0, vm), wv(u0 + w, v0), wv(u1 - w, v0), wv(u1, vm), wv(u1 - w, v1), wv(u0 + w, v1)]; q = 'M' + 'C'.join(' '.join(f'{f1(x)} {f1(y)}' for x, y in g) for g in ((P[0],), (P[1], P[2], P[3]), (P[4], P[5], P[0]))) + 'Z'
                if j % 2: A += q
                else: B += q
                (x0, y0), (x1, y1), (x2, y2) = wv(u0 + w * .9, v0 * .62 + v1 * .38), wv(um, v0 * .72 + v1 * .28), wv(u1 - w * .9, v0 * .62 + v1 * .38); C += f'M{f1(x0)} {f1(y0)}Q{f1(x1)} {f1(y1)} {f1(x2)} {f1(y2)}'
        s.path(A, '#e0914a', stroke='#8a3f35', sw=1.6); s.path(B, '#cf7a40', stroke='#8a3f35', sw=1.6); s.path(C, stroke='#ffcb8c', sw=2.8)
        s.path(d, soft('linear', [(0, '#ffd98a', .34), (.3, '#ffb060', 0), (.55, '#3a1050', 0), (1, '#2a0c4a', .62)], x1=0, y1=10, x2=0, y2=DEEP + 20)); s.path(d, soft('linear', [(0, '#2a0f5c', .55), (.22, '#2a0f5c', 0), (.8, '#ff9a5a', 0), (1, '#ffb46a', .45)], x1=-WH, y1=0, x2=WH, y2=0)); s.raw('</g>')
        # two leather straps
        for u in (-.62, .62):
            L = [wv(u - .052, v / 8) for v in range(9)]; R_ = [wv(u + .052, v / 8) for v in range(9)]; s.path(pg(L + R_[::-1]), '#8f2f6b'); M_ = [wv(u + .02, v / 8) for v in range(9)]; s.path(pg(M_ + R_[::-1]), '#6b2058'); s.path(pg([wv(u - .038, v / 8) for v in range(9)], False), stroke='#ff9ec4', sw=2, dash='7 6', cap='butt')
            x, y = wv(u, .30); s.rect(x - 17, y - 14, 34, 28, '#ffcf4a', r=6); s.rect(x - 9, y - 7, 18, 14, '#8f2f6b', r=3); s.rect(x - 3, y - 12, 6, 22, '#fff0b0', r=3)
        # the padded rim
        P = [wv(-1 + k / 14, 0) for k in range(29)]; r = sm(P); s.path(r, stroke='#5c1f45', sw=38); s.path(r, stroke='#c93a5f', sw=31); s.path(sm(off(P, 0, 7)), stroke='#93264f', sw=13); s.path(sm(off(P, 0, -8)), stroke='#ff8f8a', sw=7); s.path(sm(off(P[4:24], 0, -10)), stroke='#ffe0a8', sw=3.4)
        st = ''.join(f'M{f1(x-4)} {f1(y-14)}Q{f1(x+5)} {f1(y)} {f1(x-2)} {f1(y+15)}' for x, y in [wv(-1 + (k + .5) / 9, 0) for k in range(18)]); s.path(st, stroke='#ffc46a', sw=4)
# =====================================================================================  the crew
def scallop(P, r, c, dk=None):
    """fleece: a row of small puffs along points"""
    if dk: s.path(''.join(ball(x + 1.2, y + 2.4, r) for x, y in P), dk)
    s.path(''.join(ball(x, y, r) for x, y in P), c)
def telescope(L=196):
    """lies along +x from the eyepiece; light from above"""
    def part(x0, x1, h0, h1, c, lt, dk): s.poly([(x0, -h0), (x1, -h1), (x1, h1), (x0, h0)], c); s.poly([(x0, h0 * .28), (x1, h1 * .28), (x1, h1), (x0, h0)], dk); s.poly([(x0, -h0 * .72), (x1, -h1 * .72), (x1, -h1 * .40), (x0, -h0 * .40)], lt)
    k = L / 196
    part(8 * k, 66 * k, 10, 11.5, '#ffbe2e', '#fff0a8', '#d98324'); part(70 * k, 128 * k, 14, 15.5, '#8a4bf0', '#c8a2ff', '#5a27b5'); s.path(f'M{f1(76*k)} 9.5L{f1(122*k)} 10.8M{f1(76*k)} -10.5L{f1(122*k)} -11.8', stroke='#ffd9f3', sw=1.5, dash='4 3.4', cap='butt')
    part(134 * k, 180 * k, 18, 19.5, '#ffbe2e', '#fff0a8', '#d98324')
    for x, h, w in ((2, 12.5, 11), (64, 15.5, 9), (126, 19.5, 10), (178, 24, 12)): s.rect(x * k, -h, w * k, 2 * h, '#ffd95e', r=3); s.rect(x * k, h * .25, w * k, h * .75, '#c26a1c', r=3); s.rect(x * k, -h * .78, w * k, h * .3, '#fff7c9', r=2)
    s.rect(-4, -11, 8, 22, '#3a1f5c', r=3); s.ellipse(190 * k, 0, 7.5, 22.5, '#7a3a12'); s.ellipse(191.5 * k, 0, 6.2, 19.5, '#8fefff'); s.ellipse(193 * k, 3, 4, 14, '#3fa9f0'); s.path(f'M{f1(189*k)} -11q3 -5 5 -5', stroke='#ffffff', sw=2.6)
def mitt(x, y, r=17, a=0):
    """white glove with a thumb"""
    with s.at(x, y, r / 17, a): s.circle(0, 0, 17, '#ffffff'); s.path('M-12 12a17 17 0 0 0 29 -10', stroke='#cdbff0', sw=5); s.path('M-6 -6q6 5 13 2', stroke='#cdbff0', sw=2.6)
def mirror(x, y, r=16):
    """the river of stars, small, in the glass of the goggles"""
    R = random.Random(3); D = {}
    for k in range(64):
        q = R.random(); v = R.gauss(0, 1); a, b = -17 + 34 * q + .30 * v * 2.6, 10 - 13 * q + 2.6 * math.sin(6.3 * q) + v * 2.6
        if math.hypot(a, b) < r - .6: D.setdefault('#ff8fca' if v < -.35 else '#ffffff' if v < .30 else '#ffe06a' if v < 1.1 else '#7ff5dc', []).append(ball(x + a, y + b, R.choice((.55, .7, .95))))
    for c, d in D.items(): s.path(''.join(d), c)
PILOT = (938, 1640, 328, -8)                              # Chip: centre, size, lean
def pl(x, y): q = PILOT[2] / 200; a = math.radians(PILOT[3]); return PILOT[0] + q * (x * math.cos(a) - y * math.sin(a)), PILOT[1] + q * (x * math.sin(a) + y * math.cos(a))
def chip_pilot():
    C, LT, DK, ARM = '#12a8e0', '#8ff0ff', '#0a63b8', '#0f8fcc'; x, y, z, rot = PILOT; E, TA, TL = (-80, -26), 41, 184
    a = math.radians(TA); tip = (E[0] - TL * 1.02 * math.cos(a), E[1] - TL * 1.02 * math.sin(a)); BLOCK.append(('line', [pl(*E), pl(*tip)], 84)); BLOCK.append(('poly', [pl(u, v) for u, v in ((-122, 40), (-122, -120), (-70, -168), (70, -168), (122, -120), (122, 40))]))
    with s.at(x, y, z / 200, rot):
        # scarf ends in the wind
        s.raw('<g transform="translate(-14 4) scale(.85 .94)">')
        s.path('M-92 66C-128 44 -150 92 -190 78C-222 66 -238 44 -276 58L-284 96C-250 84 -236 108 -204 114C-158 122 -136 84 -92 104Z', '#c4224f'); s.path('M-92 62C-122 22 -154 52 -186 36C-212 22 -226 2 -262 6L-276 42C-244 40 -228 62 -198 72C-154 86 -132 62 -92 98Z', '#ff4263')
        s.path('M-92 70C-124 36 -152 66 -188 50C-214 38 -230 18 -264 20', stroke='#ff93a0', sw=5); s.path('M-96 82C-138 74 -160 106 -204 98C-226 93 -236 74 -262 70', stroke='#ea4a70', sw=5); s.path('M-240 8l-12 34M-226 14l-11 34', stroke='#fff0d6', sw=6, cap='butt'); s.path('M-255 58l-8 37M-241 56l-5 35', stroke='#ffd9b0', sw=6, cap='butt'); s.path('M-262 8l-16 -2M-266 18l-17 0M-270 29l-17 2M-275 40l-16 5M-277 60l-17 -1M-280 72l-17 2M-283 85l-16 5M-284 95l-15 8', stroke='#ff4263', sw=4); s.raw('</g>')
        a = math.radians(TA); gx, gy = E[0] - 62 * math.cos(a), E[1] - 62 * math.sin(a)
        s.path(f'M-88 40C-116 66 -160 50 {f1(gx-2)} {f1(gy+16)}', stroke='#0a63b8', sw=19); s.path(f'M-88 36C-116 60 -157 46 {f1(gx-4)} {f1(gy+14)}', stroke=C, sw=14)
        s.path('M88 42C140 62 160 26 131 -6', stroke='#0a63b8', sw=19); s.path('M88 38C137 58 156 24 129 -6', stroke=C, sw=14)
        # pins, board
        for v in (-58, -20, 20, 58): s.rect(v - 9, -160 + abs(v) * .16, 18, 40, '#ffd76a', r=5); s.rect(v + 2, -160 + abs(v) * .16, 7, 40, '#d9912f', r=3)
        for v in (-52, 52): s.rect(-117, v - 9, 24, 18, '#f7d774', r=5); s.rect(-117, v + 2, 24, 7, '#c98a3a', r=3); s.rect(93, v - 9, 24, 18, '#ffe08a', r=5); s.rect(93, v + 2, 24, 7, '#e09a3a', r=3)
        s.rect(-100, -100, 200, 200, s.grad('#36cdf2', C, '#0d86d1', angle=80), r=42); s.path('M100 -20V58a42 42 0 0 1 -42 42H-58a42 42 0 0 1 -38 -24C-40 92 70 84 100 -20Z', DK, opacity=.72)
        s.path('M95 -52V56a37 37 0 0 1 -30 36', stroke='#ffd98f', sw=5.5); s.path('M-93 -40V54a34 34 0 0 0 8 22', stroke=LT, sw=6, opacity=.9)
        for sx in (-1, 1):
            for j in range(3): X, Y = (-88 if sx < 0 else 62), -56 + j * 39; s.rect(X, Y, 26, 32, '#241a52', r=6); s.rect(X + 4, Y + 5, 18, 5, '#9a86f2', r=2.5); s.rect(X + 4, Y + 14, 18, 4, '#5a4ca8', r=2); s.circle(X + 7, Y + 25, 2.6, ('#ffd23f', '#5ff0d0', '#ff7ab8')[(j + (sx > 0)) % 3])
        # the die is the face
        s.rect(-56, -68, 112, 136, s.grad('#fffaf0', '#f1eaff', '#dccffb', angle=70), r=22); s.path('M56 -20V46a22 22 0 0 1 -22 22H-34a22 22 0 0 1 -20 -13C-10 66 44 40 56 -20Z', '#c9b8f5', opacity=.8); s.path('M-46 -40a16 16 0 0 1 16 -17', stroke='#ffffff', sw=7)
        for cx in (-25, 23):
            s.ellipse(cx, -13, 14, 19.5, '#1d1238'); s.path(f'M{cx-9} -2a11 15 0 0 0 18 0a12 17 0 0 1 -18 0Z', '#5a3fb0'); s.circle(cx - 5.5, -22, 5.6, '#ffffff'); s.circle(cx + 4.4, -8.5, 2.8, '#ffffff')
        s.path('M-39 -41q12 -9 24 -4M11 -45q13 -5 24 4', stroke='#1d1238', sw=5); s.ellipse(-42, 13, 10, 6.6, '#ff8fae', opacity=.85); s.ellipse(41, 13, 10, 6.6, '#ff8fae', opacity=.85)
        s.path('M-24 15Q-1 22 23 15C22 40 11 50 -1 50S-23 40 -24 15Z', '#7a1540'); s.path('M-14 41Q-1 29 13 41Q7 50 -1 50T-14 41Z', '#ff7d95'); s.path('M-20 17.5Q-1 23 19 17.5L18 23Q-1 28 -19 23Z', '#ffffff')
        # scarf round the middle
        s.path('M-104 66C-60 84 60 84 104 66C110 78 108 92 104 100C60 120 -60 120 -104 100C-108 92 -110 78 -104 66Z', '#ff4263'); s.path('M-104 88C-60 106 60 106 104 88V100C60 120 -60 120 -104 100Z', '#c4224f'); s.path('M-84 74C-40 86 50 86 92 72', stroke='#ff9aa6', sw=5); s.path('M-104 62q-14 10 -4 42q18 6 26 -6q4 -20 -6 -32Z', '#ff5a74'); s.path('M-100 70q-4 14 2 28M-90 72q-2 12 0 22', stroke='#c4224f', sw=3)
        # flying cap: leather, fleece, goggles
        cap = 'M-112 -8C-122 -100 -84 -142 0 -142S122 -100 112 -8C104 -2 96 -4 90 -10C92 -56 78 -79 46 -79H-46C-78 -79 -92 -56 -90 -10C-96 -4 -104 -2 -112 -8Z'
        s.path(cap, s.grad('#d9793f', '#a9502f', '#7a3230', angle=65)); s.path('M30 -139C92 -132 121 -92 112 -8C104 -2 96 -4 90 -10C92 -40 88 -60 74 -71C84 -100 66 -126 30 -139Z', '#6b2a35', opacity=.6); s.path('M-105 -60C-97 -108 -68 -130 -30 -135', stroke='#f0b8ff', sw=5.5); s.path('M34 -137C84 -130 110 -98 109 -22', stroke='#ffd98a', sw=7)
        s.path('M-14 -141C-17 -120 -17 -100 -14 -82M14 -141C17 -120 17 -100 14 -82', stroke='#7a3230', sw=3); s.path('M-19 -138C-22 -118 -22 -100 -19 -84M19 -138C22 -118 22 -100 19 -84', stroke='#ffc48f', sw=1.8, dash='4 4', cap='butt')
        inner = flat([(-91, -12), (-89, -42), (-78, -66), (-52, -78), (-18, -80), (18, -80), (52, -78), (78, -66), (89, -42), (91, -12)], 3); scallop(inner[::1], 8.2, '#fff4de', '#d9b8b0')
        for sx in (-1, 1): s.path(f'M{sx*104} -8q{sx*4} 14 {-sx*2 - 6} 26', stroke='#7a3230', sw=8); s.rect(sx * 103 - 9, 10, 14, 11, '#ffd23f', r=3)
        cut = s.clip(f'<path d="{cap}"/>'); s.raw(f'<g clip-path="{cut}">'); s.path('M-130 -66C-96 -104 -72 -111 -56 -112M130 -66C96 -104 72 -111 56 -112', stroke='#3a1f5c', sw=15); s.path('M-126 -74C-94 -108 -72 -114 -56 -115', stroke='#8a62c9', sw=4); s.raw('</g>'); s.path('M-12 -112H12', stroke='#3a1f5c', sw=11)
        for cx in (-35, 35):
            s.circle(cx + 1.5, -108, 28, '#7a3230', opacity=.55); s.circle(cx, -112, 27, '#e8952a'); s.circle(cx - 1.4, -113.6, 24.5, '#ffd95e'); s.circle(cx, -112, 19.5, '#1f3f9c'); s.circle(cx, -112, 18, s.grad('#5a35d6', '#2f8bf0', '#8ff5f0', angle=60)); mirror(cx, -112); s.path(f'M{cx-14} -112L{cx} -128M{cx-9} -106L{cx+10} -126', stroke='#ffffff', sw=4.4, opacity=.72); s.path(f'M{cx-21} -125a25 25 0 0 1 12 -10', stroke='#fffbe0', sw=4)
        # telescope and the hand that holds it
        with s.at(E[0], E[1], 1, 180 + TA): s.raw('<g transform="scale(1 -1)">'); telescope(TL); s.raw('</g>')
        mitt(gx - 4, gy + 9, 18, -20)
        s.path(f'M{f1(gx-15)} {f1(gy-5)}q6 -9 14 -7M{f1(gx-4)} {f1(gy-10)}q8 -6 14 -1', stroke='#ffffff', sw=9)
def plane(x, y, k, rot, flip=False):
    """a folded paper page; its nose points right"""
    BLOCK.append(('disc', (x, y), 66 * k))
    with s.at(x, y, k, rot, flip):
        s.poly([(-52, -30), (66, 0), (-34, 6)], '#ffffff'); s.poly([(-34, 6), (66, 0), (-44, 34)], '#d6c9ff'); s.poly([(-34, 6), (66, 0), (-26, 17)], '#8f7bd8'); s.poly([(-52, -30), (66, 0), (-46, -20)], '#fff3d8')
        s.path('M-38 -17L10 -5M-35 -9L-4 -3', stroke='#b9aee6', sw=3)
def lantern(x, y, r, c, drop=26, key=None):
    """paper lantern on a short cord, with its own small light"""
    dk, lt = darken(c, .30), lighten(c, .55); glow(x, y, r * 3.1, r * 3.1, [(0, lighten(c, .5), .62), (.35, lighten(c, .25), .30), (1, c, 0)]); s.line(x, y - r * 1.05, x, y - r * 1.05 - drop, '#6b2c4f', 3)
    w = r * .98; s.path(f'M{f1(x-r*.42)} {f1(y-r)}C{f1(x-w*1.32)} {f1(y-r*.72)} {f1(x-w*1.32)} {f1(y+r*.72)} {f1(x-r*.42)} {f1(y+r)}H{f1(x+r*.42)}C{f1(x+w*1.32)} {f1(y+r*.72)} {f1(x+w*1.32)} {f1(y-r*.72)} {f1(x+r*.42)} {f1(y-r)}Z', s.rgrad('#fffbe0', lt, c, dk, cx=.46, cy=.52, r=.62))
    s.path(''.join(f'M{f1(x-r*q)} {f1(y+r*v)}Q{f1(x)} {f1(y+r*(v+.13))} {f1(x+r*q)} {f1(y+r*v)}' for v, q in ((-.52, .84), (-.08, .98), (.36, .91))), stroke=dk, sw=max(1.6, r * .06), opacity=.55)
    s.rect(x - r * .44, y - r * 1.12, r * .88, r * .22, '#ffd35a', r=2); s.rect(x - r * .40, y + r * .92, r * .80, r * .2, '#d98a2a', r=2); s.path(f'M{f1(x-r*.16)} {f1(y+r*1.1)}v{f1(r*.42)}M{f1(x)} {f1(y+r*1.1)}v{f1(r*.55)}M{f1(x+r*.16)} {f1(y+r*1.1)}v{f1(r*.42)}', stroke=c, sw=max(1.8, r * .08))
KID = (1246, 1612)
def kid():
    x, y = KID; SK, SKD, SKL = '#a8623c', '#7c3f35', '#d98f5c'; HA, HD, HL = '#43203c', '#2a1230', '#8a3f55'; JA, JD, JL = '#ffc42e', '#e2861f', '#ffee9c'
    with s.at(x, y, 1.0, 3):
        # hair behind the head
        s.path(fluff(-1, -30, 74, 72, 18, 3), HD); s.path(fluff(-7, -35, 69, 67, 18, 5), HA); s.path(''.join(f'M{a} {b}q7 -10 16 -4' for a, b in ((-56, -62), (-38, -82), (-14, -92), (12, -88), (-66, -34), (-68, -8), (34, -74))), stroke=HL, sw=4.6)
        # raincoat
        s.path('M-52 82C-46 60 -26 54 2 54S52 60 58 84L70 190H-66Z', JA); s.path('M22 55C44 58 54 66 58 84L70 190H30C38 140 38 92 22 55Z', JD); s.path('M-46 84C-40 68 -28 62 -14 60', stroke=JL, sw=6); s.path('M4 66V190', stroke=JD, sw=4); s.circle(-6, 98, 5, '#2b7fd6'); s.circle(-6, 126, 5, '#2b7fd6')
        # throwing arm, high over the cat
        s.path('M38 88C62 78 82 50 86 -2', stroke=JD, sw=38); s.path('M36 84C59 74 78 47 82 -3', stroke=JA, sw=30); s.path('M46 64C62 54 70 34 73 4', stroke=JL, sw=5); s.path('M69 -11L103 -8', stroke='#fff4de', sw=13); s.path('M72 -4L103 -2', stroke='#e0bfae', sw=4)
        with s.at(-19, -38, 1, 0): s.path('M94 24C92 6 98 -8 108 -11C122 -13 126 6 118 27Z', SK); s.path('M106 -3C110 -20 116 -29 122 -28C129 -26 124 -12 119 1M116 3C124 -9 133 -15 137 -12C141 -7 132 3 124 13', SK); s.path('M100 8C94 -1 88 -8 84 -6C80 -2 88 11 98 18Z', SK); s.path('M118 1Q116 7 119 13', stroke=SKD, sw=2.6)
        # the other sleeve, resting on the rim
        s.path('M-46 86C-62 104 -68 126 -60 152', stroke=JD, sw=34); s.path('M-46 84C-62 102 -67 124 -60 150', stroke=JA, sw=27); s.path('M-58 96C-68 110 -72 124 -70 138', stroke=JL, sw=5)
        # neck, collar
        s.path('M-14 40H18V66Q2 76 -14 66Z', SKD); scallop([(-32 + k * 9.4, 63 + 8 * math.sin(math.pi * k / 7)) for k in range(8)], 9.5, '#fff4de', '#e0bfae')
        # head
        s.circle(-50, 8, 11, SK); s.circle(-50, 9, 5.5, SKD)
        s.path('M-48 -6C-50 -44 -26 -58 4 -58S54 -42 53 -4C53 26 32 50 4 50S-47 26 -48 -6Z', SK); s.path('M30 -52C48 -40 54 -22 53 -4C53 26 32 50 4 50C-6 50 -14 47 -21 43C16 42 42 14 30 -52Z', SKD, opacity=.55); s.path('M-41 -4C-42 -22 -34 -34 -26 -40', stroke=SKL, sw=6)
        # curls over the forehead, headband
        s.path('M-52 -14C-54 -56 -26 -72 4 -72S58 -56 57 -12C52 -24 46 -32 36 -34C30 -26 20 -30 16 -35C8 -27 -4 -28 -8 -35C-14 -27 -28 -27 -32 -30C-42 -28 -48 -22 -52 -14Z', HA); s.path(''.join(ball(a, b, 9) for a, b in ((-44, -26), (-30, -30), (-14, -33), (4, -33), (22, -33), (38, -30), (49, -22))), HA)
        s.path('M-54 -34C-40 -62 -20 -70 2 -70S46 -62 59 -32', stroke='#0f9f94', sw=17); s.path('M-54 -37C-40 -65 -20 -73 2 -73S46 -65 58 -36', stroke='#2fe0c4', sw=11); s.path(''.join(ball(a, b, 3) for a, b in ((-44, -52), (-26, -66), (-4, -73), (20, -71), (42, -58))), '#fff6df')
        s.path('M-36 -64C-58 -92 -72 -84 -66 -66C-62 -54 -48 -54 -36 -64ZM-36 -64C-44 -96 -30 -104 -18 -92C-10 -82 -20 -68 -36 -64Z', '#2fe0c4'); s.path('M-36 -64C-50 -76 -58 -76 -62 -70M-36 -64C-36 -80 -30 -88 -24 -86', stroke='#0f9f94', sw=3.4); s.circle(-36, -64, 7.5, '#0f9f94')
        # face
        for cx in (-15, 25): s.ellipse(cx, -5, 9, 12.4, '#1d1238'); s.circle(cx + 3.2, -10, 3.7, '#ffffff'); s.circle(cx - 2.6, 0, 1.9, '#ffffff')
        s.path('M-28 -24Q-18 -32 -6 -26M16 -28Q27 -34 37 -26', stroke=HD, sw=4.6); s.path('M7 6q5 5 10 0', stroke=SKD, sw=3.6); s.ellipse(-30, 13, 8.5, 5.6, '#ff7a6a', opacity=.55); s.ellipse(40, 11, 7.5, 5.6, '#ff7a6a', opacity=.55)
        s.path('M-10 17Q7 23 26 15C26 32 18 40 8 40S-10 33 -10 17Z', '#6d1433'); s.path('M-7 18.6Q7 24 23 17L22 22.5Q7 28 -6 24Z', '#ffffff'); s.path('M-3 34Q8 26 18 33Q14 40 8 40T-3 34Z', '#ff7d95')
def kid_hand():
    s.ellipse(KID[0] - 66, KID[1] + 163, 24, 6, '#3a0c34', opacity=.4)
    with s.at(KID[0] - 66, KID[1] + 151, 1, 2): s.path('M-17 -14C-20 -2 -19 9 -14 13C-10 15 -8 12 -7 8C-6 16 1 17 3 9C5 16 11 15 12 7C16 11 20 6 19 -2C18 -9 17 -12 15 -16Z', '#a8623c'); s.path('M-7 8L-6 0M3 9L3 1M12 7L11 0', stroke='#7c3f35', sw=2.4); s.path('M-20 -17L18 -19', stroke='#fff4de', sw=13); s.path('M-19 -11L18 -13', stroke='#e0bfae', sw=4)
def cat():
    x, y = bk(279, -7); OR, OD, OL, CR = '#ff9a3a', '#d9602c', '#ffc77a', '#fff2dc'
    s.ellipse(x - 2, y + 5, 44, 9, '#3a0c34', opacity=.45)
    with s.at(x, y, .82, 6):
        # tail over the edge
        tail = 'M-34 -14C-74 -18 -86 22 -70 56C-60 78 -36 82 -32 64'; s.path(tail, stroke='#a8432a', sw=21); s.path(tail, stroke=OR, sw=17); s.path('M-70 56C-60 78 -36 82 -32 64', stroke=CR, sw=17); s.path('M-55 -19L-60 -4M-79 2L-65 9M-86 27L-70 29M-81 50L-65 47', stroke=OD, sw=7)
        # body
        s.path('M-46 6C-66 -34 -46 -84 -16 -100H24C44 -72 48 -30 42 6Z', OR); s.path('M8 -98C36 -78 44 -34 38 6H10C16 -34 8 -70 8 -98Z', CR); s.path('M24 -98C46 -72 50 -30 44 6H36C42 -34 38 -70 24 -98Z', '#f0b48e'); s.path('M-40 -62q12 2 20 -4M-48 -40q14 4 24 -3', stroke=OD, sw=6.5)
        s.path('M-52 6C-62 -34 -8 -44 0 -4L0 8H-46Z', OR); s.path('M-42 -20C-26 -36 -4 -26 0 -2', stroke=OD, sw=4.5); s.path('M-52 6C-56 -10 -50 -22 -42 -28', stroke=OL, sw=4)
        s.path('M-30 8a13 9 0 0 1 32 0Z', CR); s.path('M14 -48C10 -26 12 -10 12 4H34C36 -14 34 -34 32 -50Z', OR); s.path('M8 9a14 10 0 0 1 30 0Z', CR); s.path('M18 6v-5M27 6v-5', stroke='#c98a6a', sw=2.2)
        # paw reaching for the plane
        s.path('M30 -70C52 -70 66 -84 74 -108', stroke='#a8432a', sw=22); s.path('M30 -70C52 -70 66 -84 74 -108', stroke=OR, sw=18); s.path('M70 -97L75 -110', stroke=CR, sw=19); s.path('M70 -118l-2 6M78 -119l0 6', stroke='#c98a6a', sw=2.2)
        # collar and bell
        s.path('M-20 -98Q6 -84 30 -98', stroke='#0f9f94', sw=13); s.path('M-20 -100Q6 -86 30 -100', stroke='#2fe0c4', sw=7); s.circle(10, -84, 8.5, '#ffd23f'); s.circle(7.5, -87, 3, '#fff6c4'); s.path('M10 -82v6', stroke='#a8661a', sw=2.6)
        # head
        s.poly([(-32, -146), (-38, -190), (-2, -168)], OR); s.poly([(-27, -152), (-31, -178), (-8, -164)], '#ff8fa8'); s.poly([(20, -168), (50, -192), (50, -144)], OD); s.poly([(28, -165), (44, -179), (44, -152)], '#e8607f')
        s.path('M-40 -130C-42 -160 -20 -174 8 -174S56 -160 54 -130C52 -104 32 -94 8 -94S-38 -104 -40 -130Z', OR); s.path('M32 -168C48 -160 55 -146 54 -130C52 -104 32 -94 8 -94C0 -94 -8 -95 -14 -97C24 -100 44 -126 32 -168Z', OD, opacity=.6); s.path('M-33 -134C-32 -150 -24 -160 -14 -165', stroke=OL, sw=5)
        s.path('M8 -172v18M-6 -170l3 14M22 -170l-3 14', stroke=OD, sw=6); s.path('M-39 -122l13 2M-36 -110l12 -2M53 -122l-11 2M50 -110l-11 -2', stroke=OD, sw=4.5)
        s.path(ball(1, -110, 12, 10) + ball(19, -110, 12, 10), CR); s.path('M4 -122h13q-1 9 -6.500 9T4 -122Z', '#ff6f91'); s.path('M10.500 -113v4M10.500 -109q-5 8 -11 3M10.500 -109q5 8 11 3', stroke='#8a3a34', sw=2.6)
        for cx in (-12, 32): s.ellipse(cx, -134, 9, 11.5, '#1d1238'); s.circle(cx + 3, -138.500, 3.6, '#ffffff'); s.circle(cx - 2.6, -130, 1.8, '#ffffff')
        s.path('M-16 -112L-48 -118M-16 -107L-46 -104M36 -112L68 -120M36 -107L67 -106', stroke='#fff6e8', sw=2)
BUNT = ['#ffd23f', '#ff4f79', '#2fe0c4', '#8a5cf6', '#ff8a2e', '#3aa8f5', '#ff7ab8', '#9be04a']
def trim():
    """bunting and lanterns on the front of the basket"""
    with s.at(*BK, 1, SW):
        A, B = (-286, 26), (286, 26); n = 15; P = [(lerp(A[0], B[0], k / n), 26 + 24 * (1 - (2 * k / n - 1) ** 2) + 46 * (1 - (2 * k / n - 1) ** 2)) for k in range(n + 1)]
        for k in range(n):
            (x0, y0), (x1, y1) = P[k], P[k + 1]; c = BUNT[(k * 3) % 8]; mx, my = (x0 + x1) / 2 - 3, (y0 + y1) / 2 + 47; s.poly([(x0 + 3, y0 + 8), (x1 - 1, y1 + 8), (mx + 3, my + 8)], '#2a0c3a', opacity=.35); s.poly([(x0 + 2, y0), (x1 - 2, y1), (mx, my)], c); s.poly([(lerp(x0, x1, .56), lerp(y0, y1, .56)), (x1 - 2, y1), (mx, my)], darken(c, .22))
        s.path(sm(P), stroke='#fff0c8', sw=5)
        for u, y, r, c in ((-.80, 150, 25, '#ff5fa8'), (-.36, 176, 29, '#ffc22e'), (.12, 160, 26, '#23cfae'), (.50, 182, 28, '#ff7a35')): x, y0 = wv(u, 0); lantern(x, y, r, c, y - r - y0 - 12)
def lights():
    """small round lamps on the two front ropes"""
    for lam, x, n0, n1 in ((-90, -292, 0, 2), (90, 292, 1, 5)):
        a = env(.93, lam, False, 1.012); b = bk(x, 0)
        for k in range(n0, n1 + 1): q = (k + .5) / 9.5; X, Y = lerp(a[0], b[0], q), lerp(a[1], b[1], q) + 8; c = ('#ffe27a', '#ff9ec4', '#8ff5e0')[k % 3]; glow(X, Y, 30, 30, [(0, c, .75), (.4, c, .3), (1, c, 0)]); s.circle(X, Y, 8.5, c); s.circle(X - 2, Y - 2, 4, '#ffffff'); s.rect(X - 4, Y - 14, 8, 7, '#7a3a5a', r=2)
def crew():
    kid(); chip_pilot()
    x, y = lean(-4, 402 * math.cos(UP) + 94); hx, hy = pl(129, -4); s.line(x, y, hx, hy - 8, '#7a3a5a', 5)
    with s.at(hx, hy, 1, 6): s.path('M-34 -4H34', stroke='#a3163f', sw=15); s.path('M-34 -6H34', stroke='#ff4263', sw=9)
    mitt(hx, hy, 27, -8); s.path(f'M{f1(hx-17)} {f1(hy-15)}q8 -10 17 -5M{f1(hx)} {f1(hy-19)}q10 -7 18 2', stroke='#ffffff', sw=12)
    s.path('M1352 1566C1392 1556 1420 1520 1452 1494M1518 1450C1552 1432 1572 1412 1586 1394M1622 1346C1636 1326 1644 1310 1649 1294', stroke='#fff6dc', sw=4, dash='3 13', opacity=.95)
    plane(1484, 1470, 1.0, -30); plane(1606, 1372, .58, -46); plane(1657, 1268, .36, -66)
# =====================================================================================  title
TITLE = [(80, 150, 'One star', 150, 900), (80, 296, 'for every GPU', 150, 900)] + [(85, 436 + 58 * i, t, 45, 700) for i, t in enumerate([
    f'We counted {TOTAL:,} modern AI chips at 30', 'American universities. Meet 60 professors and', '120 of their papers, each read from the first', 'page to the last and turned into one picture', 'and one page of plain words.'])]
def title():
    for x, y, t, z, w in TITLE: s.label(x, y, t, size=z, anchor='start', color='#ffffff' if w == 900 else '#ffe68c', weight=w)
# ------------------------------------------------------------------ relief: the snowy west, red mesas
def mountains():
    far = [(-20, 1572), (40, 1520), (96, 1548), (190, 1500), (262, 1534), (318, 1492), (392, 1530), (440, 1508), (520, 1512)]; s.path(pg(far + [(520, 1560), (-20, 1620)]), '#a657b4'); BLOCK.append(('poly', far + [(520, 1560), (-20, 1620)]))
    def peak(L, R_, ridge, snowL, snowR, cs=('#5b3fb4', '#cf6a9e', '#a79cf4', '#ffe8d6')):
        BLOCK.append(('poly', L[::-1] + R_[1:])); s.path(pg(L + ridge[::-1]), cs[0]); s.path(pg(R_ + ridge[::-1]), cs[1])
        for (a, b, c) in ((R_[2], R_[3], ridge[-2]), (R_[-2], R_[-1], ridge[-1])): s.path(pg([a, b, (lerp(b[0], c[0], .5), c[1] + 20), (lerp(a[0], c[0], .4), lerp(a[1], c[1], .5))]), mix(cs[1], '#ffb07a', .30))
        for (a, b, c) in ((L[2], L[3], ridge[-2]), (L[-2], L[-1], ridge[-1])): s.path(pg([a, b, (lerp(b[0], c[0], .5), c[1] + 16), (lerp(a[0], c[0], .4), lerp(a[1], c[1], .5))]), mix(cs[0], '#3a2a96', .45))
        s.path(pg(snowL), cs[2]); s.path(pg(snowR), cs[3])
    peak([(296, 1448), (270, 1480), (244, 1492), (214, 1530), (160, 1600)], [(296, 1448), (318, 1478), (344, 1490), (372, 1530), (430, 1590)], [(296, 1448), (304, 1484), (290, 1516), (302, 1600)], [(296, 1448), (270, 1480), (256, 1486), (266, 1502), (278, 1490), (288, 1512), (298, 1496), (304, 1484)], [(296, 1448), (318, 1478), (334, 1486), (322, 1504), (314, 1494), (304, 1512), (298, 1500), (304, 1484)])
    peak([(6, 1426), (-20, 1470), (-60, 1490), (-90, 1540), (-120, 1620)], [(6, 1426), (34, 1466), (62, 1480), (90, 1530), (150, 1600)], [(6, 1426), (16, 1470), (0, 1510), (14, 1610)], [(6, 1426), (-20, 1470), (-20, 1496), (-8, 1486), (2, 1506), (10, 1488), (16, 1470)], [(6, 1426), (34, 1466), (52, 1475), (40, 1496), (30, 1484), (18, 1508), (10, 1490), (16, 1470)])
    peak([(148, 1356), (112, 1400), (88, 1410), (40, 1478), (10, 1494), (-60, 1600)], [(148, 1356), (184, 1404), (212, 1418), (250, 1474), (284, 1494), (350, 1600)], [(148, 1356), (164, 1410), (138, 1454), (170, 1510), (150, 1610)],
         [(148, 1356), (112, 1400), (88, 1410), (62, 1447), (78, 1456), (92, 1444), (102, 1486), (116, 1456), (130, 1476), (138, 1454), (164, 1410)], [(148, 1356), (184, 1404), (212, 1418), (232, 1448), (214, 1452), (204, 1484), (188, 1452), (172, 1494), (158, 1462), (146, 1470), (138, 1454), (164, 1410)])
def mesa(x, y, a, b, h, k=1., seed=1, rot=6):
    o = Site(x, y, rot, k); R = random.Random(seed); n = 11; P = [(a * math.cos(2 * math.pi * i / n) * R.uniform(.82, 1.06), b * math.sin(2 * math.pi * i / n) * R.uniform(.82, 1.06)) for i in range(n)]; S = lambda q: [(u * q, v * q) for u, v in P]
    o.shadow(-a, a, -b, b, h * 1.2); o.prism(S(1.42), 0, h * .34, '#f0703f', S(1.04)); o.prism(S(1.0), h * .34, h * .60, '#e2503f', S(.97)); o.prism(S(.99), h * .60, h * .70, '#ffc27d', S(.98)); o.prism(S(.97), h * .70, h, '#f0643f', S(.94), '#ffb45f')
    d = ''
    for i in range(n):
        for q in (.2, .5, .8):
            j = (i + 1) % n; u, v = lerp(P[i][0], P[j][0], q) * .975, lerp(P[i][1], P[j][1], q) * .975
            if v < .15 * b: (x0, y0), (x1, y1) = o.p(u, v, h * R.uniform(.74, .8)), o.p(u, v, h * R.uniform(.90, .98)); d += f'M{f1(x0)} {f1(y0)}L{f1(x1)} {f1(y1)}'
    s.path(d, stroke=o.air('#b8344a'), sw=max(1.4, .5 * o.u))
# ------------------------------------------------------------------ train on a viaduct
TRACK = [(-60, 1868), (60, 1866), (200, 1850), (330, 1836), (455, 1840), (600, 1880), (760, 1908), (900, 1912)]
def track_at():
    P = [inv(*q) for q in flat(TRACK, 26)]; L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return P, L
def rise(X, Z): x, y = G(X, Z); return .050 * ease((x - 150) / 110) * ease((625 - x) / 120)
def viaduct():
    P, L = track_at(); w = .021; up, dn, back = [], [], []
    for i, (X, Z) in enumerate(P): a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; dx, dz = b[0] - a[0], b[1] - a[1]; q = math.hypot(dx, dz); nx, nz = dz / q * w, -dx / q * w; h = rise(X, Z); up.append(G(X + nx, Z + nz, h)); dn.append(G(X + nx, Z + nz)); back.append(G(X - nx, Z - nz, h))
    s.path(pg([(x - 16, y + 9) for x, y in dn] + dn[::-1]), '#1b1250', opacity=.28)
    s.path(pg(up + dn[::-1]), '#f0b9a0'); s.path(pg(up + back[::-1]), '#ffe9c9')
    # arches
    A = L[next(i for i, q in enumerate(P) if G(*q)[0] > 206)]; B = L[next(i for i, q in enumerate(P) if G(*q)[0] > 588)]; n = 9; d = ''; e = ''
    def at(l):
        i = next(k for k in range(1, len(L)) if L[k] >= l); q = (l - L[i - 1]) / (L[i] - L[i - 1]); X, Z = lerp(P[i - 1][0], P[i][0], q), lerp(P[i - 1][1], P[i][1], q); dx, dz = P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]; m = math.hypot(dx, dz); return X, Z, dx / m, dz / m
    for k in range(n):
        l0, l1 = lerp(A, B, (k + .14) / n), lerp(A, B, (k + .86) / n); q = []
        for z in range(9): g = math.pi * z / 8; l = lerp(l0, l1, .5 - .5 * math.cos(g)); X, Z, dx, dz = at(l); q.append(G(X + dz * w * 1.02, Z - dx * w * 1.02, rise(X, Z) * (.30 + .52 * math.sin(g))))
        X0, Z0, dx, dz = at(l0); X1, Z1, ex, ez = at(l1); q = [G(X0 + dz * w * 1.02, Z0 - dx * w * 1.02, .001)] + q + [G(X1 + ez * w * 1.02, Z1 - ex * w * 1.02, .001)]; d += pg(q); e += pg(q[1:-1], False)
    s.path(d, '#6a4fc4'); s.path(e, stroke='#fff3da', sw=2.4); s.path(pg(up, False), stroke='#fffaf0', sw=2.6)
    mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(up, back)]; s.path(pg(off(mid, 0, 2.4), False), stroke='#8a5a86', sw=1.8); s.path(pg(off(mid, 0, -2.4), False), stroke='#8a5a86', sw=1.8)
    return at, L
def train():
    at, L = viaduct(); head = L[next(i for i, q in enumerate(track_at()[0]) if G(*q)[0] > 500)]; cs = ['#ff3b5c', '#ffb92e', '#17b8a6', '#8a5cf6', '#ff7a35', '#2f8fe6', '#ff5fa8']; cars = []
    for k in range(8): X, Z, dx, dz = at(head - .098 * k); cars.append((Z, k, X, Z, dx, dz))
    for _, k, X, Z, dx, dz in sorted(cars, key=lambda c: c[1], reverse=True):
        o = Site.on(X, Z, dx, dz); h = rise(X, Z) * 100; c = cs[k - 1] if k else '#c92a4f'
        o.box(-4.3, 4.3, -1.5, 1.5, h + .5, h + 1.3, '#4a2a78')
        if k: o.box(-4.4, 4.4, -1.6, 1.6, h + 1.2, h + 4.6, c, lighten(c, .35)); o.wins((-4.4, -1.6), (4.4, -1.6), h + 2.1, h + 4.2, 6, 1, k, 1, .68, .82, lit='#fff0a0')
        else:
            o.box(-4.4, -.8, -1.6, 1.6, h + 1.2, h + 5.4, c, '#ffb92e'); o.wins((-4.4, -1.6), (-.8, -1.6), h + 3, h + 5, 2, 1, 1, 1, .66, .8, lit='#fff0a0'); o.box(-.8, 4.2, -1.15, 1.15, h + 1.2, h + 4, '#2f3fae', '#5b78e8'); (x0, y0), (x1, y1) = o.p(2.8, 0, h + 4), o.p(2.8, 0, h + 6.2); s.line(x0, y0, x1, y1, '#2a1a6e', 1.4 * o.u); s.line(x1 - o.u, y1, x1 + o.u, y1, '#ffcf3f', .8 * o.u)
            for q, (dx_, dy_, r) in enumerate(((-6, -11, 8), (-20, -22, 11), (-40, -29, 14), (-64, -32, 12))): s.circle(x1 + dx_, y1 + dy_, r, mix('#fff0f4', '#e6b8ee', q / 4), opacity=.92)
            xh, yh = o.p(4.4, 0, h + 2.7); glow(xh, yh, 26, 18, [(0, '#fffbe0', 1), (.3, '#fff0a0', .5), (1, '#ffd36a', 0)]); s.circle(xh, yh, 3.6, '#fffbe0')
def steamer(x, y, u, rot=-9):
    """a small paddle steamer with lit cabins"""
    with s.at(x, y, u, rot):
        s.path('M-40 13h34M-22 19h42M8 14h30M-8 25h26', stroke='#ffe59a', sw=3, opacity=.9); s.path('M-46 -6Q-30 -2 -20 -4H34Q46 -5 56 -15Q52 6 38 9H-38Q-46 6 -46 -6Z', '#ffffff'); s.path('M-45 0Q0 4 52 -4Q47 7 38 9H-38Q-44 7 -45 0Z', '#e8304f'); s.path('M-45 -1Q0 3 53 -6', stroke='#c9b2ee', sw=2.4)
        s.rect(-28, -20, 60, 17, '#fff0d2'); s.rect(-31, -22, 67, 4, '#ff7a4a', r=1.5); s.rect(-22, -34, 44, 13, '#ffffff'); s.rect(-25, -37, 51, 4, '#2fb5c4', r=1.5); s.rect(4, -46, 15, 10, '#fff0d2'); s.rect(1, -49, 21, 4, '#e8304f', r=1.5)
        s.path(''.join(f'M{a} -15h6v8h-6Z' for a in range(-24, 30, 10)) + ''.join(f'M{a} -31h5v7h-5Z' for a in range(-18, 18, 9)) + 'M8 -43h7v5h-7Z', '#ffcf3f')
        for a in (-14, -4): s.rect(a, -62, 6, 26, '#3a1f6e'); s.path(f'M{a-2} -62l-2 -6h10l-2 6Z', '#ffcf3f')
        s.circle(-46, -8, 16, '#b81f45'); s.circle(-46, -8, 12.500, '#ff6f7f'); s.path('M-46 -24V8M-62 -8H-30M-57 -19L-35 3M-57 3L-35 -19', stroke='#b81f45', sw=2.6); s.circle(-46, -8, 3.500, '#ffe08a')
        for q, (a, b, r) in enumerate(((-17, -74, 6), (-27, -83, 8), (-41, -88, 10), (-58, -88, 7))): s.circle(a, b, r, mix('#fff0f4', '#e6b8ee', q / 4), opacity=.92)
def wheels(road, spots):
    """a school bus and small cars, lamps on, driving along a road"""
    P = [inv(*q) for q in flat(road, 14)]
    for x, kind, sg in spots:
        i = min(range(1, len(P) - 1), key=lambda k: abs(G(*P[k])[0] - x)); dx, dz = (P[i + 1][0] - P[i - 1][0]) * sg, (P[i + 1][1] - P[i - 1][1]) * sg; o = Site.on(*P[i], dx, dz, 1.); o.dusk = .07; L, B, H_, c, r = (3.1, 1.15, 3.3, '#ffc21f', '#ffe27a') if kind == 'bus' else (1.7, .95, 1.5, kind, lighten(kind, .4))
        o.shadow(-L, L, -B, B, H_); o.box(-L, L, -B, B, .35, H_, c, r)
        for q in (-B, B): A, Z = ((-L * .84, q), (L * .70, q)); o.wins(*((A, Z) if q < 0 else (Z, A)), H_ * .52, H_ * .92, 5 if kind == 'bus' else 2, 1, 1, 1, .74, .8, lit='#fff3b0')
        hx, hy = o.p(L, 0, H_ * .32); glow(hx, hy, 2.6 * o.u, 1.7 * o.u, [(0, '#fffbe0', .9), (.35, '#ffe27a', .4), (1, '#ffd36a', 0)])
# ------------------------------------------------------------------ the east: lighthouse, boats, bridge
def lighthouse(x, y, u):
    """x, y = foot of the tower on its rock; u = size"""
    s.path(sm([(x - 98 * u, y + 40 * u), (x - 72 * u, y + 8 * u), (x - 30 * u, y - 6 * u), (x + 24 * u, y - 6 * u), (x + 62 * u, y + 12 * u), (x + 92 * u, y + 44 * u), (x + 40 * u, y + 66 * u), (x - 40 * u, y + 66 * u)], True), '#7a3f9c'); s.path(sm([(x - 88 * u, y + 28 * u), (x - 66 * u, y + 2 * u), (x - 28 * u, y - 10 * u), (x + 24 * u, y - 10 * u), (x + 56 * u, y + 6 * u), (x + 76 * u, y + 28 * u), (x + 20 * u, y + 36 * u), (x - 44 * u, y + 38 * u)], True), '#2fae72')
    s.path(sm([(x - 80 * u, y + 20 * u), (x - 60 * u, y + 1 * u), (x - 28 * u, y - 9 * u), (x + 6 * u, y - 10 * u), (x - 10 * u, y + 14 * u), (x - 50 * u, y + 26 * u)], True), '#7fd86a')
    for a, b, w, h in ((-82, 40, 26, 26), (-52, 52, 30, 22), (-14, 58, 28, 24), (22, 54, 30, 24), (58, 42, 26, 26)): s.path(f'M{f1(x+(a-w)*u)} {f1(y+(b+h*.6)*u)}L{f1(x+(a-w*.6)*u)} {f1(y+(b-h*.5)*u)}L{f1(x+(a+w*.2)*u)} {f1(y+(b-h*.7)*u)}L{f1(x+(a+w)*u)} {f1(y+(b+h*.6)*u)}Z', '#5b2f8a'); s.path(f'M{f1(x+(a-w)*u)} {f1(y+(b+h*.6)*u)}L{f1(x+(a-w*.6)*u)} {f1(y+(b-h*.5)*u)}L{f1(x+(a+w*.2)*u)} {f1(y+(b-h*.7)*u)}L{f1(x+(a-w*.1)*u)} {f1(y+(b+h*.6)*u)}Z', '#c56aa8')
    s.path(''.join(f'M{f1(x+a*u)} {f1(y+b*u)}q{f1(12*u)} {f1(-9*u)} {f1(24*u)} 0q{f1(12*u)} {f1(-9*u)} {f1(24*u)} 0' for a, b in ((-112, 60), (-66, 74), (-14, 78), (36, 72), (62, 58))), stroke='#ffffff', sw=4 * u)
    # keeper's house
    s.poly([(x + 20 * u, y + 14 * u), (x + 20 * u, y - 16 * u), (x + 58 * u, y - 16 * u), (x + 58 * u, y + 14 * u)], '#fff0d2'); s.poly([(x + 46 * u, y + 14 * u), (x + 46 * u, y - 16 * u), (x + 58 * u, y - 16 * u), (x + 58 * u, y + 14 * u)], '#d9a0c8'); s.poly([(x + 15 * u, y - 14 * u), (x + 27 * u, y - 36 * u), (x + 52 * u, y - 36 * u), (x + 63 * u, y - 14 * u)], '#ff5a4e'); s.path(f'M{f1(x+26*u)} {f1(y-6*u)}h{f1(8*u)}v{f1(9*u)}h{f1(-8*u)}ZM{f1(x+49*u)} {f1(y-6*u)}h{f1(6*u)}v{f1(9*u)}h{f1(-6*u)}Z', '#ffe06a')
    # tower
    T, B, H_ = 17, 27, 196; tw = lambda v: lerp(B, T, v); X = lambda v, q: x + q * tw(v) * u; Y = lambda v: y + 6 * u - H_ * v * u
    for k in range(6):
        v0, v1 = k / 6, (k + 1) / 6; c, d = ('#ff4a4e', '#b82a5e') if k % 2 == 0 else ('#fff8ec', '#d9b2dc')
        s.path(f'M{f1(X(v0,-1))} {f1(Y(v0))}Q{f1(x)} {f1(Y(v0)+7*u)} {f1(X(v0,1))} {f1(Y(v0))}L{f1(X(v1,1))} {f1(Y(v1))}Q{f1(x)} {f1(Y(v1)+7*u)} {f1(X(v1,-1))} {f1(Y(v1))}Z', c); s.path(f'M{f1(X(v0,.25))} {f1(Y(v0)+3.3*u)}Q{f1(X(v0,.7))} {f1(Y(v0)+2.4*u)} {f1(X(v0,1))} {f1(Y(v0))}L{f1(X(v1,1))} {f1(Y(v1))}Q{f1(X(v1,.7))} {f1(Y(v1)+2.4*u)} {f1(X(v1,.25))} {f1(Y(v1)+3.3*u)}Z', d)
    for v in (.25, .58): s.rect(x - 5 * u, Y(v) - 8 * u, 9 * u, 14 * u, '#ffe06a', r=4 * u)
    yt = Y(1); s.rect(x - 25 * u, yt - 5 * u, 50 * u, 9 * u, '#3a1f7c', r=3 * u); s.path(f'M{f1(x-24*u)} {f1(yt-5*u)}v{f1(-12*u)}h{f1(48*u)}v{f1(12*u)}M{f1(x-12*u)} {f1(yt-5*u)}v{f1(-12*u)}M{f1(x)} {f1(yt-5*u)}v{f1(-12*u)}M{f1(x+12*u)} {f1(yt-5*u)}v{f1(-12*u)}', stroke='#ffffff', sw=2.2 * u)
    s.rect(x - 14 * u, yt - 34 * u, 28 * u, 30 * u, '#fff3a8'); s.path(f'M{f1(x-5*u)} {f1(yt-34*u)}v{f1(29*u)}M{f1(x+5*u)} {f1(yt-34*u)}v{f1(29*u)}', stroke='#3a1f7c', sw=2.4 * u); s.path(f'M{f1(x-19*u)} {f1(yt-33*u)}Q{f1(x-14*u)} {f1(yt-56*u)} {f1(x)} {f1(yt-58*u)}Q{f1(x+14*u)} {f1(yt-56*u)} {f1(x+19*u)} {f1(yt-33*u)}Z', '#ff4a4e'); s.path(f'M{f1(x+3*u)} {f1(yt-57*u)}Q{f1(x+15*u)} {f1(yt-54*u)} {f1(x+19*u)} {f1(yt-33*u)}H{f1(x+6*u)}Z', '#b82a5e'); s.circle(x, yt - 61 * u, 4.5 * u, '#ffcf3f')
    return x, yt - 20 * u
def sail(x, y, u, c1, c2, hull='#8f2f4f', flip=1):
    """a small sailing boat with a lamp and its light on the water"""
    f = flip; s.path(''.join(f'M{f1(x+a*u)} {f1(y+b*u)}h{f1(w*u)}' for a, b, w in ((-22, 9, 40), (-14, 16, 34), (-8, 23, 20))), stroke='#ffe7a0', sw=max(1.6, 3 * u), opacity=.85)
    s.path(f'M{f1(x-f*2*u)} {f1(y-6*u)}L{f1(x-f*2*u)} {f1(y-66*u)}Q{f1(x+f*30*u)} {f1(y-40*u)} {f1(x+f*28*u)} {f1(y-9*u)}Z', c1); s.path(f'M{f1(x-f*2*u)} {f1(y-46*u)}Q{f1(x+f*16*u)} {f1(y-40*u)} {f1(x+f*24*u)} {f1(y-34*u)}L{f1(x+f*28*u)} {f1(y-20*u)}Q{f1(x+f*12*u)} {f1(y-26*u)} {f1(x-f*2*u)} {f1(y-28*u)}Z', c2); s.path(f'M{f1(x-f*6*u)} {f1(y-60*u)}Q{f1(x-f*24*u)} {f1(y-30*u)} {f1(x-f*28*u)} {f1(y-9*u)}L{f1(x-f*6*u)} {f1(y-8*u)}Z', lighten(c1, .45)); s.line(x - f * 4 * u, y - 2 * u, x - f * 4 * u, y - 70 * u, '#6b2c4f', max(1.4, 2.6 * u))
    s.path(f'M{f1(x-32*u)} {f1(y-6*u)}H{f1(x+34*u)}Q{f1(x+26*u)} {f1(y+9*u)} {f1(x+14*u)} {f1(y+9*u)}H{f1(x-18*u)}Q{f1(x-28*u)} {f1(y+8*u)} {f1(x-32*u)} {f1(y-6*u)}Z', hull); s.path(f'M{f1(x-32*u)} {f1(y-6*u)}H{f1(x+34*u)}L{f1(x+31*u)} {f1(y-1*u)}H{f1(x-31*u)}Z', '#fff0d2'); glow(x + f * 26 * u, y - 13 * u, 15 * u, 15 * u, [(0, '#fff6c4', .95), (.3, '#ffe07a', .45), (1, '#ffb84a', 0)]); s.circle(x + f * 26 * u, y - 13 * u, 3 * u, '#fffbe0')
def sea():
    # a long bridge on the horizon
    d = lambda x: horizon(x) + 7; P = [(1446, d(1446) - 5), (1540, d(1540) - 7), (1640, d(1640) - 7), (1720, d(1720) - 5)]; c = '#a83f86'
    for x in (1528, 1642): y = d(x); s.path(f'M{x-6} {f1(y+4)}V{f1(y-52)}M{x+6} {f1(y+4)}V{f1(y-52)}M{x-6} {f1(y-46)}H{x+6}M{x-6} {f1(y-28)}H{x+6}', stroke=c, sw=4.4); BLOCK.append(('line', [(x, y), (x, y - 54)], 18))
    y0, y1 = d(1528) - 50, d(1642) - 50; s.path(f'M1440 {f1(d(1440)-8)}Q1500 {f1(y0+34)} 1528 {f1(y0)}Q1585 {f1((y0+y1)/2+72)} 1642 {f1(y1)}Q1675 {f1(y1+36)} 1722 {f1(d(1722)-14)}', stroke=c, sw=3)
    h = ''
    for x in range(1452, 1712, 12):
        q = lerp(d(1440) - 8, y0, ((x - 1440) / 88) ** 1.5) if x < 1528 else (y0 + y1) / 2 + 36 - 36 * ((x - 1585) / 57) ** 2 if x < 1642 else lerp(y1, d(1722) - 14, ((x - 1642) / 80) ** .6); h += f'M{x} {f1(q)}V{f1(d(x)-7)}'
    s.path(h, stroke=c, sw=1.5); s.path(sm([(1430, d(1430) - 6), (1530, d(1530) - 7), (1640, d(1640) - 7), (1722, d(1722) - 6)]), stroke='#8f2f7c', sw=6); s.path(''.join(ball(x, d(x) - 11, 2.3) for x in range(1456, 1700, 20)), '#fff0a0')
    # light on the water: strokes of sunset, starlight colors further down
    R = random.Random(4); W_, seen = {}, []
    for _ in range(170):
        y = 1606 + 590 * R.random() ** 1.1; x0 = max(q[0] + 34 for q in flat(COAST, 6) if abs(q[1] - y) < 40) if y < 2205 else 1300; x = R.uniform(x0, 1710); k = (y - 1560) / 640; w = R.uniform(22, 62) * (.45 + k)
        if any(abs(a - x) < 46 + 40 * k and abs(b - y) < 13 + 18 * k for a, b in seen): continue
        seen.append((x, y)); c = R.choice(('#ffe0a0', '#ffc0b0', '#ffffff') if y < 1760 else ('#9fd4ff', '#ffffff', '#ffb3dc', '#7fe8f0', '#ffe08a')); W_.setdefault((c, round(2 + 3 * k)), []).append(f'M{f1(x)} {f1(y)}q{f1(w/4)} {f1(-3-4*k)} {f1(w/2)} 0t{f1(w/2)} 0')
    for (c, sw), d_ in W_.items(): s.path(''.join(d_), stroke=c, sw=sw, opacity=.5)
def whale(x, y, u):
    X, Y = lambda a: f1(x + a * u), lambda b: f1(y + b * u); s.ellipse(x + 4 * u, y + 21 * u, 58 * u, 9 * u, '#125fa8')
    s.path(f'M{X(-7)} {Y(22)}C{X(-7)} {Y(0)} {X(-12)} {Y(-16)} {X(-46)} {Y(-30)}C{X(-26)} {Y(-43)} {X(-7)} {Y(-40)} {X(2)} {Y(-24)}C{X(10)} {Y(-41)} {X(28)} {Y(-46)} {X(50)} {Y(-36)}C{X(18)} {Y(-18)} {X(15)} {Y(0)} {X(17)} {Y(22)}Z', '#5a6cf0'); s.path(f'M{X(2)} {Y(-24)}C{X(10)} {Y(-41)} {X(28)} {Y(-46)} {X(50)} {Y(-36)}C{X(18)} {Y(-18)} {X(15)} {Y(0)} {X(17)} {Y(22)}H{X(7)}C{X(9)} {Y(2)} {X(9)} {Y(-14)} {X(2)} {Y(-24)}Z', '#3a43c4'); s.path(f'M{X(-38)} {Y(-31)}C{X(-24)} {Y(-38)} {X(-10)} {Y(-34)} {X(-2)} {Y(-22)}', stroke='#b9c6ff', sw=3 * u)
    s.path(f'M{X(-50)} {Y(22)}q{f1(12*u)} {f1(-11*u)} {f1(25*u)} 0q{f1(12*u)} {f1(-11*u)} {f1(25*u)} 0q{f1(12*u)} {f1(-11*u)} {f1(25*u)} 0q{f1(12*u)} {f1(-11*u)} {f1(25*u)} 0', stroke='#e6fbff', sw=5 * u); s.path(''.join(ball(x + a * u, y + b * u, r * u) for a, b, r in ((-24, 4, 3.4), (-30, -6, 2.2), (27, 2, 3.2), (34, -9, 2.4), (24, -14, 1.8))), '#e6fbff')
# ------------------------------------------------------------------ small trees along the hedges, a forest in the north-west, an orchard close by
KEEP = [(524, 1602, .15), (600, 1662, .30), (345, 1700, .30), (150, 1806, .37), (214, 1978, .42), (640, 2100, .30), (1000, 2130, .36), (650, 1955, .16), (60, 1722, .24), (178, 1708, .16)]
def free(X, Z):
    x, y = G(X, Z)
    if any(math.hypot(X - inv(a, b)[0], Z - inv(a, b)[1]) < r for a, b, r in KEEP) or x > 1330 or min(math.hypot(X - a, Z - b) for a, b in RIV) < .125: return False
    return min(abs(y - q[1]) + abs(x - q[0]) * .25 for q in RAIL) > 9
def greenery():
    R = random.Random(21); T = []
    for (X, Z) in NODES:
        x, y = G(X, Z)
        if not (0 < x < 1330 and 1530 < y < 2230) or Z > 5: continue
        for _ in range(R.choice((0, 1, 1, 2, 3))):
            a, b = X + R.uniform(-.05, .05), Z + R.uniform(-.05, .05)
            if free(a, b): k = biome(x, y); T.append((b, a, R.choice({'west': ('cactus', 'cactus', 'gold'), 'pine': ('fir', 'pine'), 'plain': ('green', 'teal', 'gold', 'lime', 'red', 'pink', 'green'), 'east': ('red', 'gold', 'pink', 'red')}[k]), R.uniform(.030, .050) * (.8 if k == 'west' else 1)))
    for _ in range(230):          # forest at the foot of the mountains
        x = R.uniform(-10, 340); y = R.uniform(horizon(x) + 22, 1672 - x * .05); X, Z = inv(x, y)
        if free(X, Z): T.append((Z, X, R.choice(('fir', 'fir', 'pine')), R.uniform(.050, .074)))
    return T
def land():
    global NODES, RIV, RAIL
    tree_symbols(); mountains(); NODES = fields(); water(); RIV = [inv(*p) for p in flat(RIVER, 6)]; RAIL = flat(TRACK, 10)
    R1, R2_ = [(-20, 2130), (110, 2130), (236, 2116), (340, 2080), (418, 2028), (500, 1992), (590, 1984), (700, 2000), (860, 1986)], [(600, 1692), (520, 1722), (420, 1748), (300, 1770)]
    for P, w in ((R1, .028), (R2_, .022)): band(P, w * 1.5, '#0f6a6b'); band(P, w, '#ffe3b0')
    # orchard
    q = [(-20, 2128), (180, 2120), (340, 2116), (376, 2170), (372, 2220), (-20, 2220)]; s.path(pg(q), '#2f9f68'); s.path(''.join(pg([(-20, y), (396 - (y - 2100) * .05, y - 10), (396, y + 6), (-20, y + 16)]) for y in (2150, 2196)), '#48bd74')
    sea(); T = [(z, (lambda n=n, x=x, z=z, h=h: use(n, *G(x, z), size(z) * h / 100, flip=G(x, z)[0] > 1130))) for z, x, n, h in greenery()]
    for y, z in ((2152, 58), (2196, 66)):
        for i in range(7): x = 6 + i * 56 + (28 if y == 2196 else 0); T.append((inv(x, y)[1], (lambda x=x, y=y, z=z: use('fruit', x, y, z / 100)))) if x < 372 else None
    A = lambda x, y, f: T.append((inv(x, y)[1], f))
    A(300, 2062, lambda: wheels(R1, [(400, 'bus', 1), (352, '#ff4f79', 1), (560, '#3aa8f5', -1), (612, '#ffffff', -1)])); A(500, 1730, lambda: wheels(R2_, [(470, '#ffd23f', -1), (545, '#ff5a6e', 1)]))
    A(60, 1722, lambda: mesa(60, 1722, 13, 8, 15, 1.1, 3)); A(178, 1708, lambda: mesa(178, 1708, 8, 5.5, 11, 1., 8)); A(345, 1700, lambda: campus_gothic(338, 1694, 10, .90)); A(600, 1662, lambda: campus_brick(604, 1662, 10, .92)); A(524, 1602, lambda: farm(524, 1602, 10, .92)); A(150, 1806, lambda: campus_mission(140, 1806, 14, .90)); A(300, 1846, train); A(214, 1978, lambda: campus_dome(206, 1972, 12, .94))
    A(440, 2098, lambda: steamer(430, 2121, .70)); A(650, 1950, lambda: village([(560, 1922, 1.0), (618, 1950, 1.05), (690, 1938, 1.05), (752, 1962, 1.1), (650, 1908, .95), (724, 1906, .95)])); A(640, 2100, lambda: stadium(654, 2104, -12, .66)); A(1000, 2130, lambda: campus_lab(1008, 2122, -8, .78))
    for _, f in sorted(T, key=lambda q: -q[0]): f()
    lx, ly = lighthouse(1572, 1866, 1.04)
    s.poly([(lx - 10, ly - 4), (lx - 10, ly + 4), (1180, ly + 78), (1180, ly - 40)], '#fff3b0', opacity=.22); s.poly([(lx + 10, ly - 4), (lx + 10, ly + 4), (1702, ly + 22), (1702, ly - 40)], '#fff3b0', opacity=.30); glow(lx, ly, 74, 60, [(0, '#fffbe0', 1), (.25, '#fff3a8', .6), (1, '#ffd36a', 0)])
    sail(1478, 1752, .62, '#ffffff', '#ff7ab8', '#7a3fa0', -1); sail(1640, 1716, .5, '#ffd23f', '#ff8a2e', '#8f2f4f', 1); sail(1512, 2030, 1.05, '#ff5a6e', '#ffd9a0', '#6a2f8f', 1); whale(1612, 2124, 1.0)
# =====================================================================================  the river of stars: one star = one GPU
EYE = (1436, 322)                                         # centre of the whirl
STREAM = [(1392, 96, 26), (1300, 150, 48), (1238, 244, 68), (1218, 356, 88), (1184, 470, 108), (1104, 598, 126), (972, 744, 150), (780, 868, 172), (566, 936, 180), (366, 1000, 166), (222, 1092, 140), (166, 1208, 112), (204, 1318, 84), (306, 1398, 58), (394, 1450, 34), (424, 1500, 14)]
ARM = [(1618, 1262, 10), (1648, 1150, 26), (1664, 1010, 38), (1664, 850, 46), (1652, 670, 58), (1632, 490, 72), (1606, 330, 78)]
FLOOR = 1600
def cells(shape_list, pad=0):
    """page shapes -> yes/no grid with cells of 2 units"""
    from PIL import Image, ImageDraw
    im = Image.new('L', (W, FLOOR)); d = ImageDraw.Draw(im)
    for kind, *q in shape_list:
        if kind == 'poly': d.polygon([tuple(v) for v in q[0]], fill=255); d.line([tuple(v) for v in q[0]] + [tuple(q[0][0])], fill=255, width=3)
        elif kind == 'line': d.line([tuple(v) for v in q[0]], fill=255, width=int(q[1]) + 1); [d.ellipse((x - q[1] / 2, y - q[1] / 2, x + q[1] / 2, y + q[1] / 2), fill=255) for x, y in q[0]]
        elif kind == 'disc': (x, y), r = q; d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        elif kind == 'text':
            from PIL import ImageFont
            x, y, tx, z, w = q; d.text((x, y + z * .345), tx, font=ImageFont.truetype(f'/home/user/sky-book/fonts/static-gab-{w}.ttf', z), fill=255, anchor='ls')
    a = np.asarray(im) > 60; return a.reshape(FLOOR // 2, 2, W // 2, 2).any(axis=(1, 3))
def away(mask, R):
    """distance (in page units) from every cell to the nearest marked cell, up to R"""
    n = R // 2; f = np.full(mask.shape, n + 1.); run = np.full(mask.shape[1], n + 1.)
    for j in range(mask.shape[0]): run = np.where(mask[j], 0, run + 1); f[j] = np.minimum(f[j], run)
    run[:] = n + 1
    for j in range(mask.shape[0] - 1, -1, -1): run = np.where(mask[j], 0, run + 1); f[j] = np.minimum(f[j], run)
    f = f * f; best = f.copy()
    for k in range(1, n + 1): best[:, k:] = np.minimum(best[:, k:], f[:, :-k] + k * k); best[:, :-k] = np.minimum(best[:, :-k], f[:, k:] + k * k)
    return 2 * np.sqrt(np.minimum(best, (n + 1) ** 2))
def nz(a): return (a - a.mean()) / a.std()
def es(a): a = np.clip(a, 0, 1); return a * a * (3 - 2 * a)
class Flow:
    """where the river runs, on a grid with cells of 4 units"""
    def __init__(o):
        o.X, o.Y = np.meshgrid(np.arange(2, W, 4.), np.arange(2, FLOOR, 4.)); X, Y = o.X, o.Y; o.near, o.v, tx, ty = [], [], [], []
        for line in (STREAM, ARM):
            A = np.array(flat(line, 16)); T = np.gradient(A[:, :2], axis=0); T /= np.hypot(T[:, 0], T[:, 1])[:, None]; q = np.empty(X.shape); v = q.copy(); a = q.copy(); b = q.copy()
            for j in range(X.shape[0]):
                dx, dy = X[j][:, None] - A[:, 0], Y[j][:, None] - A[:, 1]; D = (dx * dx + dy * dy) / A[:, 2] ** 2; i = D.argmin(1); r = np.arange(len(i)); q[j] = np.sqrt(D[r, i]); a[j], b[j] = T[i, 0], T[i, 1]; v[j] = (dx[r, i] * b[j] - dy[r, i] * a[j]) / A[i, 2]
            o.near.append(q); o.v.append(v); tx.append(a); ty.append(b)
        dx, dy = X - EYE[0], Y - EYE[1]; o.r = np.hypot(dx, dy) + 1e-6; o.th = np.arctan2(dy, dx); w = 2.2 * np.exp(-(o.r / 215) ** 2.2); f0, f1_ = np.exp(-.55 * o.near[0] ** 2), np.exp(-.55 * o.near[1] ** 2)
        U = f0 * tx[0] + f1_ * tx[1] + w * (dy / o.r - .22 * dx / o.r) - .06; V = f0 * ty[0] + f1_ * ty[1] + w * (-dx / o.r - .22 * dy / o.r) + .03; m = np.hypot(U, V) + 1e-9; o.U, o.V = U / m, V / m
    def at(o, x, y): i, j = np.clip((x / 4).astype(int), 0, o.X.shape[1] - 1), np.clip((y / 4).astype(int), 0, o.X.shape[0] - 1); return j, i
    def smear(o, noise, n):
        """noise pulled out along the current"""
        acc = noise.copy()
        for sg in (1, -1):
            x, y = o.X.copy(), o.Y.copy()
            for _ in range(n): j, i = o.at(x, y); x += sg * 4 * o.U[j, i]; y += sg * 4 * o.V[j, i]; j, i = o.at(x, y); acc += noise[j, i]
        return nz(acc)
    def line(o, x, y, n, step=10, sg=1):
        P = [(x, y)]
        for _ in range(n): j, i = o.at(np.array(x), np.array(y)); x += sg * step * float(o.U[j, i]); y += sg * step * float(o.V[j, i]); P.append((x, y))
        return P
def ribbon_at(line, v, half, n=5):
    """a band that follows a river at the offset v (in half widths), with pointed ends"""
    A = flat(line, n); L, R_ = [], []; m = len(A)
    for i, (x, y, w) in enumerate(A):
        a, b = A[max(0, i - 1)], A[min(m - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; k = math.hypot(dx, dy); q = w * half * min(1, math.sin(math.pi * clamp((i + .3) / (m - .4))) ** .55 * 1.05); c = w * v; nx, ny = -dy / k, dx / k     # v > 0: the side towards the balloon
        L.append((x + nx * (-c + q), y + ny * (-c + q))); R_.append((x + nx * (-c - q), y + ny * (-c - q)))
    return sm(L[::2]) + sm(R_[::-2], start='L') + 'Z'
def sky_light(fl):
    global LETTERS
    LETTERS = away(cells([('text', *q) for q in TITLE]), 220)
    """behind the stars: a soft glow along the river in the colors of its currents, and long strokes like a brush"""
    out = len(s.out); R = random.Random(12)
    for k in range(9): s.path(ribbon_at(STREAM, 0, 1.55 - k * .13), '#6a45e8', opacity=.060)
    for v, c, h in ((-.62, '#f04fb0', .62), (-.12, '#a98bff', .56), (.34, '#ffab6a', .44), (.74, '#35d6d0', .40)):
        for k in range(5): s.path(ribbon_at(STREAM, v, h * (1 - k * .17)), c, opacity=.052)
    for k in range(6): s.path(ribbon_at(ARM, 0, 1.4 - k * .17), '#8a63f5', opacity=.055)
    glow(*EYE, 340, 320, [(0, '#e0b0ff', .5), (.16, '#a56af2', .36), (.5, '#6f48e8', .2), (1, '#5a35d0', 0)])
    for arm in (0, 1):            # the two arms of the whirl
        for k in range(6):
            L, R_ = [], []
            for i in range(44): r = 16 * math.exp(2.70 * i / 43); g = math.log(r) / .22 - .3 + math.pi * arm; w = (.30 - .042 * k) * min(1, i / 9) ** .7 * min(1, (43 - i) / 15) ** 1.1; L.append((EYE[0] + r * (1 - w) * math.cos(g), EYE[1] + r * (1 - w) * math.sin(g))); R_.append((EYE[0] + r * (1 + w) * math.cos(g), EYE[1] + r * (1 + w) * math.sin(g)))
            s.path(sm(L) + sm(R_[::-1], start='L') + 'Z', ('#c25af0', '#ff86c8')[k > 2], opacity=.07)
    for k in range(96):
        if k < 30: g, r = R.uniform(0, 6.28), R.uniform(30, 215); x, y, n = EYE[0] + r * math.cos(g), EYE[1] + r * math.sin(g), int(R.uniform(8, 20))
        elif k < 84: a = R.choice(flat(STREAM, 6)); q = R.gauss(0, .5); x, y, n = a[0] + q * a[2], a[1] + q * a[2], int(R.uniform(16, 36))
        else: a = R.choice(flat(ARM, 6)); q = R.gauss(0, .4); x, y, n = a[0] + q * a[2], a[1] + q * a[2], int(R.uniform(10, 24))
        P = [v for v in fl.line(x, y, n // 2, 12, -1)[::-1] + fl.line(x, y, n // 2, 12)[1:] if 0 < v[0] < W and 0 < v[1] < (1500 if k < 84 else 1120)]; w = R.uniform(2.2, 8.5); L, R_ = [], []
        if len(P) < 6: continue
        for i, (x, y) in enumerate(P): a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; m = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; z = w / 2 * math.sin(math.pi * (i + .15) / (len(P) - .7)); L.append((x + (b[1] - a[1]) / m * z, y - (b[0] - a[0]) / m * z)); R_.append((x - (b[1] - a[1]) / m * z, y + (b[0] - a[0]) / m * z))
        if min(LETTERS[int(clamp(y, 0, FLOOR - 1)) // 2, int(clamp(x, 0, W - 1)) // 2] for x, y in P) < 60: continue
        s.path(sm(L[::2]) + sm(R_[::-2], start='L') + 'Z', R.choice(['#8a63f5', '#b57af0', '#6f5cf0', '#e08ae0', '#7fa0ff']), opacity=round(R.uniform(.18, .38), 2))
    svg = s.out[out:]; del s.out[out:]; return svg
# star shapes (point, waist): short numbers keep the file small. Fine dust, small, middle, bright
SIZES = {'dust': [(2.7, .7)], 'small': [(3, 1), (4, 1)], 'mid': [(5, 1.5), (6, 2)], 'bright': [(8, 2), (9, 2.5), (11, 3)]}
def stars(fl):
    R = np.random.default_rng(2026); up = lambda a: np.repeat(np.repeat(a, 2, 0), 2, 1); N = TOTAL
    letters = LETTERS; hz = [(x, horizon(x) - 6) for x in range(-20, 1741, 20)]; wall = away(cells(BLOCK + [('poly', hz + [(1740, FLOOR + 40), (-20, FLOOR + 40)])]), 40)
    X, Y = np.meshgrid(np.arange(1, W, 2.), np.arange(1, FLOOR, 2.)); coarse = lambda n: np.kron(R.random((fl.X.shape[0] // n + 1, fl.X.shape[1] // n + 1)), np.ones((n, n)))[:fl.X.shape[0], :fl.X.shape[1]]
    streak, broad = fl.smear(coarse(2), 30), fl.smear(coarse(9), 36)
    arms = .5 + .5 * np.cos(2 * (fl.th - np.log(fl.r) / .22) + .6); whirl = (.02 + .98 * arms ** 2.2) * np.exp(-(fl.r / 218) ** 3) + 1.1 * np.exp(-(fl.r / 40) ** 2)
    core = lambda q: .80 * np.exp(-(q / .62) ** 2) + .34 * np.exp(-(q / 1.12) ** 2)
    river = 1.05 * core(fl.near[0]) * (1 - .75 * np.exp(-(fl.r / 190) ** 4)) + .62 * core(fl.near[1]) * (1 - .75 * np.exp(-(fl.r / 190) ** 4)) + 1.05 * whirl; river = river * np.clip(1 + .30 * streak + .30 * broad, .15, 2.2)
    rho = np.hypot((X - GLOW[0]) / 1010, (Y - GLOW[1]) / 560); dusk = es((rho - .62) / .30) * (1 - .45 * es((Y - 1380) / 140)); dusk[dusk < .07] = 0      # none where the evening sky is still bright
    veil = es((letters - 15) / 80) * (letters > 17) * (.13 + .87 * es((letters - 70) / 150)) * (wall > 12) * (X > 6) * (X < W - 6) * (Y > 6); D0 = up(river) * dusk * veil; wet = np.clip(up(river) * dusk, 0, 1)
    back = (.25 + .75 * es((1100 - Y) / 700)) * dusk * veil * up(np.clip(1 + .3 * broad, .4, 1.8) * (1 - .72 * np.exp(-(fl.r / 285) ** 4))); D0 *= .90 * N / D0.sum(); D0 += back * (.10 * N / back.sum())
    G_, cs, P = {}, 14, []; order_ = ['bright', 'mid', 'small', 'dust']; share = {'bright': .034 * wet ** .8 + .004 * (letters > 90), 'mid': .04 + .11 * wet, 'small': .30 + .12 * wet}; share['dust'] = 1 - sum(share.values()); plan = {}
    def cap(D, top):
        for _ in range(12): over = D > top; D[over] = top; D[~over] *= max(1, (N - D[over].sum()) / max(1, D[~over].sum()))
        return D
    D = cap(D0.copy(), 4 * .0225 * max(1, N / 16500))
    for name in order_:
        Q = D * share[name]; want_n = N - len(P) if name == 'dust' else int(round(Q.sum())); cdf = np.cumsum(Q.ravel()); cdf /= cdf[-1]; gap = {'bright': .80, 'mid': .74, 'small': .60, 'dust': .50}[name] / np.sqrt(np.maximum(Q, 1e-9) / 4); gap = np.clip(gap, 4.6, 90); got, rounds, slack = 0, 0, 1.
        while got < want_n:
            q = np.searchsorted(cdf, R.random(16000)); jj, ii = np.divmod(q, D.shape[1]); xs, ys = ii * 2 + R.random(16000) * 2, jj * 2 + R.random(16000) * 2; gs = gap[jj, ii] * slack; pick = R.integers(0, len(SIZES[name]), 16000); rm = wall[jj, ii]
            for x, y, r, m, room in zip(xs.tolist(), ys.tolist(), gs.tolist(), pick.tolist(), rm.tolist()):
                z, e = SIZES[name][m]
                if room < z + 6 or x < z + 3 or x > W - z - 3 or y < z + 3: continue
                a, b = int(x // cs), int(y // cs); k = int(max(min(r, 60), z + 11.5) // cs) + 1; ok = True
                for u in range(a - k, a + k + 1):
                    for v in range(b - k, b + k + 1):
                        for px, py, pz, pe, pn in G_.get((u, v), ()):
                            dx, dy = abs(px - x), abs(py - y)
                            if pn == name and dx * dx + dy * dy < r * r: ok = False; break
                            hi, lo = (dx, dy) if dx > dy else (dy, dx); free_ = z + pz - hi
                            if free_ > -.4 and (hi < max(z + .25 * pz, pz + .25 * z) + .4 or lo < .45 * free_ + .5): ok = False; break
                        if not ok: break
                    if not ok: break
                if ok:
                    G_.setdefault((a, b), []).append((x, y, z, e, name)); P.append((x, y, z, e, name)); got += 1
                    if got == want_n: break
            rounds += 1
            if rounds % 3 == 0: slack *= .93; Q = Q ** .93; cdf = np.cumsum(Q.ravel()); cdf /= cdf[-1]          # more stars than room: spread out a little, never overlap
        plan[name] = got
    xy = np.array([(q[0], q[1]) for q in P]); jj, ii = (xy[:, 1] / 4).astype(int), (xy[:, 0] / 4).astype(int); wt = wet[(xy[:, 1] / 2).astype(int), (xy[:, 0] / 2).astype(int)]
    # colors run in currents: along the river each family keeps to its own stream, outside they mix
    near = np.exp(-.25 * fl.near[0] ** 2); q = 1.25 * np.clip(fl.v[0], -1.4, 1.4) * near + .55 * broad + .15 * streak; val = q[jj, ii] + R.normal(0, .30, N); loose = wt < .16; val[loose] = q[jj, ii][R.permutation(N)][loose]
    fam = [f for f in ('B200', 'H100', 'H200', 'GH200') if COUNTS.get(f)]; rare = [f for f in COUNTS if f not in fam and COUNTS[f]]; who = np.empty(N, dtype=object); left = np.ones(N, bool); zz = np.array([q[2] for q in P])
    for f in rare: pool = np.flatnonzero(left & (zz >= 4) & (wt > .2)); pool = pool if len(pool) >= COUNTS[f] else np.flatnonzero(left); pick = R.choice(pool, COUNTS[f], replace=False); who[pick] = f; left[pick] = False
    idx = np.flatnonzero(left); idx = idx[np.argsort(val[idx], kind='stable')]; i = 0
    for f in fam: who[idx[i:i + COUNTS[f]]] = f; i += COUNTS[f]
    g = lambda v: f1(v).replace('0.', '.') if abs(v) < 1 else f1(v)
    def rel(*v): r = ''; [r := r + (g(a) if (a < 0 or not r) else ' ' + g(a)) for a in v]; return r
    form = {(z, e): f'l{rel(e, z-e, z-e, e, e-z, e, -e, z-e, -e, e-z, e-z, -e, z-e, -e)}z' for v in SIZES.values() for z, e in v}; out = {f: [] for f in COUNTS}
    for k in np.argsort(xy[:, 1], kind='stable').tolist(): x, y, z, e, _ = P[k]; out[who[k]].append(f'M{f1(x)} {f1(y-z)}{form[z, e]}')
    assert all(len(v) == COUNTS[f] for f, v in out.items()); print('stars', sum(map(len, out.values())), {f: len(v) for f, v in out.items()}, plan)
    return [f'<path d="{"".join(v)}" fill="{GPU_COL[f]}" data-stars="{f}:{len(v)}"/>' for f, v in out.items()]
def puff(x, y, w, seed, cols=('#fff1de', '#ffc0c4', '#d79af0'), n=6, h=.42):
    """a cloud: crisp lit top, foot that melts away"""
    r = random.Random(seed); P = []
    for i in range(n): q = (i + .5) / n; P.append((x + (q - .5) * w * .86, y - w * h * .34 * math.sin(math.pi * q) ** .8 * r.uniform(.7, 1.15), w / n * r.uniform(.78, 1.12)))
    g = lambda c, o, k: soft('linear', [(0, c, o), (.42, c, o), (1, c, 0)], x1=0, y1=y - w * h * .8, x2=0, y2=y + w * .12 * k); base = f'M{f1(x-w*.33)} {f1(y-w*.02)}V{f1(y+w*.10)}H{f1(x+w*.33)}V{f1(y-w*.02)}Z'
    for c, k, dy in ((cols[0], 1., 0), (cols[1], .90, .16), (cols[2], .74, .42)): s.path(''.join(ball(a, b + q * dy, q * k) for a, b, q in P) + (base if k < 1 else ''), g(c, 1, 1))
def streaks():
    """thin evening clouds, low over the horizon"""
    for x, y, w, h, c in ((610, 1478, 330, 15, '#ffb07c'), (520, 1448, 230, 12, '#ff94a0'), (742, 1408, 190, 11, '#ffb98a'), (1604, 1462, 240, 14, '#ff9f86'), (1650, 1428, 150, 10, '#ff86a0'), (1500, 1536, 210, 11, '#ffc58c')):
        s.path(f'M{x-w/2} {y}Q{x-w*.3} {y-h*.5} {x-w*.22} {y-h*.62}Q{x-w*.1} {y-h*1.5} {x+w*.04} {y-h*.9}Q{x+w*.2} {y-h*1.25} {x+w*.27} {y-h*.45}Q{x+w*.4} {y-h*.4} {x+w/2} {y}Q{x} {y+h*.7} {x-w/2} {y}Z', c, opacity=.75); BLOCK.append(('poly', [(x - w / 2, y), (x, y - h * 1.3), (x + w / 2, y), (x, y + h * .4)]))
def birds():
    """a small flock on its way home"""
    for x, y, u, a in ((640, 1262, 1.0, -6), (598, 1282, .86, 4), (690, 1284, .90, -12), (560, 1306, .78, -8), (742, 1300, .80, 6), (526, 1334, .68, 3), (792, 1322, .70, -5)):
        with s.at(x, y, u, a): s.path('M0 0C-7 -13 -17 -20 -31 -19C-23 -14 -16 -8 -12 0C-8 4 -3 6 1 6L14 9L9 3C15 -5 24 -9 34 -8C26 -16 12 -14 0 0Z', '#4a2080'); s.path('M0 0C-7 -13 -17 -20 -31 -19C-22 -17 -12 -10 -7 1Z', '#8f5fd0')
        BLOCK.append(('disc', (x, y), 38 * u))
def main():
    sky(); rays(); mark = len(s.out)
    streaks(); birds(); land(); glow(1110, 1600, 470, 230, [(0, '#ffeab0', .92), (.35, '#ffdd98', .72), (.7, '#ffc07a', .3), (1, '#ffb070', 0)])
    s.rect(-2, 2060, W + 4, 144, soft('linear', [(0, '#1a0f66', 0), (1, '#1a0f66', .10)], x1=0, y1=2060, x2=0, y2=2200))
    puff(842, 2012, 250, 3); puff(1345, 2006, 230, 5)
    ropes(False); envelope(); basket_back(); ropes(True); lights(); crew(); basket_front(); kid_hand(); trim(); cat(); title()
    fl = Flow(); s.out[mark:mark] = sky_light(fl) + stars(fl)          # the stars come last because they keep clear of everything drawn above, but they lie behind it
main()
s.save('/home/user/sky-book/art/back-cover.svg')
