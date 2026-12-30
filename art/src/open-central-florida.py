"""Chapter opener: University of Central Florida, Orlando. Splash night at the Reflecting Pond while a rocket climbs from the Space Coast.

Once a year, at Homecoming, students may run into the Reflecting Pond and catch rubber ducks. Rockets from the coast, 35 miles east, are seen from
campus. The two meet here: the rocket goes up, the fountain lifts ducks up, Chip lifts an astronaut duck up.
From back to front: star sky (one star per GPU, drawn by the kit from the data file) with four glow rings, like the four ring roads of the campus /
launch glow, smoke column, rocket / cypress dome, sabal palms, longleaf pines / Hitt Library with its round brick towers / lawn, watchers, black bears /
the round pond with the fountain and the splashing crowd / big float duck / Chip in a duck ring / gopher tortoise and palmetto on the dry bank.
Rank, name and counts are never typed here. Nothing above SKY except stars, title and the soft glow behind them."""
import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('central-florida')
s = Scene('open-central-florida', u.palette, w=1700, h=2200, title=u.name.replace('\n', ' ') + ' under its GPU sky',
          desc='Night at a round campus pond in front of a long red brick library with round towers. A rocket climbs on a glowing column of smoke. '
               'Students splash in the water among yellow rubber ducks, fountain jets toss ducks into the air, and Chip, in a duck swim ring, holds up a duck in a space helmet. '
               'A tortoise and a family of black bears look on.')

# ================================================================== drawing tools
def sm(pts, closed=True, k=.36):
    """Smooth path through points. A point with a third value is a sharp corner."""
    n = len(pts); at = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n - 1, i))])
    def d(i):
        a, b = at(i - 1), at(i + 1); L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; return (b[0] - a[0]) / L, (b[1] - a[1]) / L
    o = f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if closed else n - 1):
        p, q = at(i), at(i + 1); L = math.hypot(q[0] - p[0], q[1] - p[1]); st = ((q[0] - p[0]) / (L or 1), (q[1] - p[1]) / (L or 1))
        a = st if len(p) > 2 else d(i); b = st if len(q) > 2 else d(i + 1)
        o += f'C{f1(p[0]+a[0]*L*k)} {f1(p[1]+a[1]*L*k)} {f1(q[0]-b[0]*L*k)} {f1(q[1]-b[1]*L*k)} {f1(q[0])} {f1(q[1])}'
    return o + ('Z' if closed else '')
def bez(b, t):
    """Point and unit direction on a cubic curve."""
    q = 1 - t; p = [q**3*b[0][i] + 3*q*q*t*b[1][i] + 3*q*t*t*b[2][i] + t**3*b[3][i] for i in (0, 1)]
    v = [3*q*q*(b[1][i]-b[0][i]) + 6*q*t*(b[2][i]-b[1][i]) + 3*t*t*(b[3][i]-b[2][i]) for i in (0, 1)]; L = math.hypot(*v) or 1
    return p, (v[0] / L, v[1] / L)
def band(b, w0, w1, n=12, w=None):
    """A tapering band along a cubic curve, as path data. w(t) may give the width instead."""
    A, B = [], []
    for k in range(n + 1):
        (x, y), (dx, dy) = bez(b, k / n); h = (w(k / n) if w else w0 + (w1 - w0) * k / n) / 2; A.append((x - dy * h, y + dx * h)); B.append((x + dy * h, y - dx * h))
    A[0], A[-1], B[0], B[-1] = [(*v, 0) for v in (A[0], A[-1], B[0], B[-1])]
    return sm(A + B[::-1])
def lg(x0, y0, x1, y1, *st):
    """Linear gradient in page units, shared by many shapes without a seam. stops: colour, (offset, colour) or (offset, colour, opacity)."""
    i = s._id(); n = max(1, len(st) - 1); st = [c if isinstance(c, tuple) else (k / n, c) for k, c in enumerate(st)]
    s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x0)}" y1="{f1(y0)}" x2="{f1(x1)}" y2="{f1(y1)}">' + ''.join(f'<stop offset="{c[0]:.3g}" stop-color="{c[1]}"' + (f' stop-opacity="{c[2]}"' if len(c) > 2 else '') + '/>' for c in st) + '</linearGradient>')
    return f'url(#{i})'
def rg(cx, cy, r, *st, sy=1):
    """Radial gradient in page units; sy squashes it to an ellipse."""
    i = s._id(); n = max(1, len(st) - 1); st = [c if isinstance(c, tuple) else (k / n, c) for k, c in enumerate(st)]
    s.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{f1(r)}" gradientTransform="translate({f1(cx)} {f1(cy)}) scale(1 {sy})">' + ''.join(f'<stop offset="{c[0]:.3g}" stop-color="{c[1]}"' + (f' stop-opacity="{c[2]}"' if len(c) > 2 else '') + '/>' for c in st) + '</radialGradient>')
    return f'url(#{i})'
def dots_(cs):
    """Many circles as one path."""
    return ''.join(f'M{f1(x-r)} {f1(y)}a{f1(r)} {f1(r)} 0 1 1 {f1(2*r)} 0a{f1(r)} {f1(r)} 0 1 1 {f1(-2*r)} 0Z' for x, y, r in cs)
def cres(x, y, r, a=222, h=58, t=.15):
    """Thin crescent on the edge of a round puff; a = the side it sits on (222 = upper left)."""
    a, h = math.radians(a), math.radians(h); p = lambda q: (x + r * math.cos(q), y + r * math.sin(q)); (x0, y0), (x1, y1) = p(a - h), p(a + h)
    c = r * math.sin(h); z = max(.5, r * (1 - math.cos(h)) - t * r); r2 = (c * c + z * z) / (2 * z)
    return f'M{f1(x0)} {f1(y0)}A{f1(r)} {f1(r)} 0 0 1 {f1(x1)} {f1(y1)}A{f1(r2)} {f1(r2)} 0 0 0 {f1(x0)} {f1(y0)}Z'
def lens(x, y, w, h):
    """One flat ripple, as path data."""
    return f'M{f1(x-w/2)} {f1(y)}Q{f1(x)} {f1(y-h)} {f1(x+w/2)} {f1(y)}Q{f1(x)} {f1(y+h)} {f1(x-w/2)} {f1(y)}Z'
def arc(x, y, rx, ry, a0, a1, t, n=14):
    """A ripple: a piece of an ellipse, thick in the middle, pointed at both ends. Angles in degrees, 90 = towards the reader."""
    A, B = [], []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n); w = t * math.sin(math.pi * k / n) / 2; c, z = math.cos(a), math.sin(a)
        A.append((x + (rx + w) * c, y + (ry + w * .8) * z)); B.append((x + (rx - w) * c, y + (ry - w * .8) * z))
    A[0], A[-1] = (*A[0], 0), (*A[-1], 0); return sm(A + B[-2:0:-1], k=.33)
def scal(cx, cy, rx, ry, n, seed, j=.12):
    """A puffy, scalloped blob, as path data."""
    q = random.Random(seed); pts = []
    for i in range(n): a = 2 * math.pi * (i + q.uniform(-.18, .18)) / n; m = 1 + q.uniform(-j, j); pts.append((cx + rx * m * math.cos(a), cy + ry * m * math.sin(a)))
    d = f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n): (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]; r = math.hypot(x1 - x0, y1 - y0) * .58; d += f'A{f1(r)} {f1(r)} 0 0 1 {f1(x1)} {f1(y1)}'
    return d + 'Z'
@contextlib.contextmanager
def sym(name):
    """Draw once into the defs, then place with use()."""
    keep, s.out = s.out, []; yield; body = ''.join(s.out); s.out = keep; s.defs.append(f'<g id="opencf-{name}">{body}</g>')
def use(name, x, y, k=1, rot=0, flip=False, op=None):
    s.raw(f'<use href="#opencf-{name}" transform="translate({f1(x)} {f1(y)})' + (f' rotate({f1(rot)})' if rot else '') + (f' scale({-k if flip else k:.3g} {k:.3g})' if k != 1 or flip else '') + '"' + (f' opacity="{op}"' if op else '') + '/>')
def ramp(st, y):
    for (a, c), (b, d) in zip(st, st[1:]):
        if y <= b: return mix(c, d, max(0, (y - a) / (b - a)))
    return st[-1][1]

# ================================================================== sky, stars, title
FX, FY = 1384, 1190                                                    # heart of the launch light
SKYK = [(0, '#04182a'), (330, '#062b3c'), (700, '#084a50'), (1000, '#0f6656'), (1180, '#23835a'), (1330, '#8cc552'), (1480, '#ffe173'), (2200, '#ffe173')]
SKY = [(0, 952), (236, 952), (258, 1040), (300, 1098), (700, 1112), (722, 1086), (900, 1086), (930, 1120), (1120, 1130), (1196, 1010), (1250, 905), (1352, 905), (1420, 985), (1560, 1050), (1700, 1090)]
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=[ramp(SKYK, y) for y in range(0, 2201, 40)], avoid=[(50, 0, text_w(str(u.rank), 330, 900) + 78, 450)])
n0 = len(s.out)
for r, o in ((1210, .065), (930, .075), (690, .09), (480, .12)):       # Gemini, Apollo, Mercury and Pegasus: the four ring roads of the campus, as light
    s.circle(FX, FY, r, '#56e8a0', opacity=o)
s.circle(FX + 20, 1360, 560, rg(FX + 20, 1360, 560, (0, '#fffad0'), (.2, '#fff08f', .98), (.42, '#ffd95a', .85), (.66, '#b9d354', .5), (1, '#49a85c', 0)))
glow, s.out[n0:] = s.out[n0:], []; s.out[1:1] = glow                  # behind the stars

# thin evening clouds, lit from below by the rocket
def cloud_bar(x, y, w, h, top, low, seed):
    """An evening cloud: a few long streaks that overlap, dark on top, lit from below."""
    q = random.Random(seed); up = dn = ''
    for i in range(4): o = q.uniform(-.24, .24); z = q.uniform(.42, .74); up += lens(x + o * w, y - h * (.12 + i * .2), w * z * (1 - i * .13), h * .62)
    for i in range(3): o = q.uniform(-.2, .2); dn += lens(x + o * w, y + h * (.12 + i * .1), w * q.uniform(.5, .86) * (1 - i * .2), h * .36)
    s.path(up + lens(x, y, w, h * .5), top); s.path(dn, low)
for i, (x, y, w, h, a, b) in enumerate(((1090, 1232, 340, 40, '#2f9269', '#ffb27a'), (1010, 1322, 300, 32, '#6cb75d', '#ff9d7d'), (1168, 1386, 260, 30, '#a5c95c', '#ff8f78'), (1610, 1176, 320, 40, '#2f9269', '#ffb27a'), (1690, 1258, 280, 32, '#7dbd5a', '#ff9d7d'), (30, 1330, 330, 34, '#7dbd5a', '#ffb98a'), (120, 1420, 260, 26, '#c4d268', '#ffa98a'))): cloud_bar(x, y, w, h, a, b, 30 + i)

# ================================================================== the launch
PL = [(1452, 1500), (1456, 1370), (1428, 1250), (1362, 1100)]          # smoke column, foot to flame
def column(f, dx, dy, seed, n, top=.8):
    """Puffs that crowd along the column; f = how much of its width they fill."""
    q = random.Random(seed); cs = []
    for i in range(n):
        t = top * i / (n - 1); (x, y), (vx, vy) = bez(PL, t); w = (16 + 74 * (1 - t) ** 1.2) * f; sg = 1 if i % 2 else -1; o = q.uniform(.34, .62) * sg
        cs.append((x + dx - vy * w * o, y + dy + vx * w * o, w * q.uniform(.5, .74)))
    return cs
def smoke():
    g0, g1, g2, g3 = lg(0, 1130, 0, 1500, '#ff9a4a', '#f2607a', '#a4418f'), lg(0, 1130, 0, 1500, '#ffc452', '#ff8258', '#e05a86'), lg(0, 1130, 0, 1500, '#ffe58a', '#ffb052', '#ff8f6a'), lg(0, 1130, 0, 1480, '#fffbe0', '#fff0a6', '#ffcf72')
    # low billows that roll out behind the trees
    B = [(1168,1500,38),(1212,1484,48),(1272,1466,56),(1336,1440,64),(1548,1434,68),(1610,1452,60),(1664,1470,56),(1708,1484,50)]
    s.path(dots_(B), g0); s.path(''.join(cres(*b, t=.13) for b in B), '#ffb38c')
    C = [(1296,1494,46),(1356,1476,58),(1420,1456,66),(1500,1456,68),(1566,1482,54)]
    s.path(dots_(column(1.36, 6, 2, 1, 22, .84)), g0); s.path(dots_(C), g1); s.path(''.join(cres(*b, t=.13) for b in C), '#ffd39a')
    s.path(dots_(column(1.08, -2, 0, 12, 26, .82)), g1); s.path(dots_(column(.78, -8, -2, 5, 30, .78)), g2)
    core = [(x - 12, y - 4) for x, y in PL]; s.path(band(core, 0, 0, 10, lambda f: 10 + 42 * max(0, 1 - f / .74) ** 1.2 if f < .74 else 1), g3); s.path(dots_(column(.42, -12, -4, 9, 44, .74)), g3)
    s.path(''.join(cres(x, y, r, a=a, h=78, t=.2) for x, y, r, a in ((1500,1398,30,35),(1488,1322,24,30),(1456,1264,18,28))), '#d8568a')
    s.path(''.join(cres(x, y, r, a=a, h=70, t=.2) for x, y, r, a in ((1400,1430,29,212),(1404,1364,24,214),(1398,1300,19,216))), '#ffd694')
smoke()
def rocket(x, y, k, rot):
    """A made-up rocket: white core, two boosters, coral nose. x, y = middle of the body."""
    with s.at(x, y, k, rot):
        s.path('M-25 66C-40 120 -26 176 2 262C28 176 40 120 25 66Z', '#ffb12e'); s.path('M-17 66C-27 116 -17 160 1 226C18 160 27 116 17 66Z', '#ffe66b'); s.path('M-9 66C-14 104 -8 140 0 184C8 140 14 104 9 66Z', '#ffffff')
        s.poly([(-24,36),(-44,74),(-24,64)], '#ff5c6e'); s.poly([(24,36),(44,74),(24,64)], '#b92f63')
        for a in (-19, 0, 19): s.poly([(a-6,60),(a+6,60),(a+8.5,71),(a-8.5,71)], '#4b3a78')
        for a, c, d in ((-19, '#eef6ff', '#a9c1ea'), (19, '#cfdff6', '#8aa3d8')):
            s.path(f'M{a-8} 62V-6Q{a-7} -20 {a} -29Q{a+7} -20 {a+8} -6V62Z', c); s.path(f'M{a+1} 62V-28Q{a+7} -20 {a+8} -6V62Z', d); s.path(f'M{a-8} -6Q{a-7} -20 {a} -29Q{a+7} -20 {a+8} -6Z', '#ff9a3d' if a < 0 else '#e06a34'); s.rect(a - 8, 40, 16, 5, '#5b6fc0')
        s.path('M-14 62V-46Q-13 -70 0 -92Q13 -70 14 -46V62Z', '#ffffff'); s.path('M2 62V-88Q13 -70 14 -46V62Z', '#b7cbf0'); s.path('M-14 -46Q-13 -70 0 -92Q13 -70 14 -46Z', '#ff5c6e'); s.path('M2 -46V-88Q13 -70 14 -46Z', '#c9355f')
        s.rect(-14, -40, 28, 5, '#5b6fc0'); s.rect(-14, 26, 28, 5, '#5b6fc0'); s.circle(-2, -20, 6.4, '#5b6fc0'); s.circle(-2, -20, 4.2, '#9ff0ff'); s.rect(-9, -2, 3.4, 24, '#ffffff', r=1.7)
rocket(1326, 1002, 1, -23)

# ================================================================== trees: symbols
def spikes(n, r0, r1, seed, a0=0, a1=360, j=.16, cx=0, cy=0):
    """A burst of long needles, as path data."""
    q = random.Random(seed); d = ''; m = n * 2
    for i in range(m + (0 if a1 - a0 >= 360 else 1)):
        a = math.radians(a0 + (a1 - a0) * i / m); r = (r1 if i % 2 else r0) * q.uniform(1 - j, 1 + j); d += ('L' if d else 'M') + f'{f1(cx+r*math.cos(a))} {f1(cy+r*math.sin(a))}'
    return d + 'Z'
with sym('tuft'):                                                      # needle tuft of the longleaf pine
    s.path(spikes(27, 29, 52, 3, j=.13), '#0e5650'); s.path(spikes(22, 22, 43, 5, j=.14, cx=-4, cy=-5), '#1b8064'); s.path(spikes(11, 12, 37, 8, 168, 338, cx=-5, cy=-3)[:-1] + 'L-5 -3Z', '#4fb568'); s.path(spikes(5, 9, 30, 9, 205, 275, cx=-7, cy=-5)[:-1] + 'L-7 -5Z', '#a4dc6c')
def pine(x, y, h, tufts, lean=0, w=17):
    """Longleaf pine: a tall straight trunk with tufts of long needles at the ends of a few bent branches. tufts: (dx, height 0..1, size)."""
    c = ('#9a5a4c', '#6d3d49', '#cf8460')
    tx = lambda f: x + lean * f * f
    s.path(f'M{f1(x-w*.62)} {f1(y)}Q{f1(tx(.5)-w*.42)} {f1(y-h*.5)} {f1(tx(.97)-w*.18)} {f1(y-h*.97)}L{f1(tx(.97)+w*.18)} {f1(y-h*.97)}Q{f1(tx(.5)+w*.42)} {f1(y-h*.5)} {f1(x+w*.62)} {f1(y)}Z', c[0])
    s.path(f'M{f1(x+w*.12)} {f1(y)}Q{f1(tx(.5)+w*.06)} {f1(y-h*.5)} {f1(tx(.97)+w*.04)} {f1(y-h*.97)}L{f1(tx(.97)+w*.18)} {f1(y-h*.97)}Q{f1(tx(.5)+w*.42)} {f1(y-h*.5)} {f1(x+w*.62)} {f1(y)}Z', c[1])
    q = random.Random(h); s.path(''.join(f'M{f1(tx(f)+o*w*(1-f*.5))} {f1(y-h*f)}l{f1(w*.2)} -3v-{q.randint(7,13)}l-{f1(w*.2)} 3Z' for f, o in ((q.uniform(.02, .7), q.uniform(-.46, .1)) for _ in range(int(h / 22)))), c[2])                 # bark plates
    for dx, f, k in tufts:
        if abs(dx) > 4: x0, y0, x1, y1 = tx(f - .1), y - h * (f - .1), tx(f) + dx, y - h * f; s.path(band([(x0, y0), (x0 + (x1 - x0) * .45, y0 - (y0 - y1) * .15), (x1 - (x1 - x0) * .2, y0 - (y0 - y1) * .5), (x1, y1)], w * .36, w * .12, 6), c[0] if dx < 0 else mix(c[0], c[1], .55))
    for i, (dx, f, k) in enumerate(sorted(tufts, key=lambda t: t[1])): use('tuft', tx(f) + dx, y - h * f, k, rot=(i * 47) % 60 - 30)
# fan leaves of the sabal palm, pointing right and drooping a little: in the shade, at the side, in the light
def blades(n, spread, L, w, droop=.16, j0=0):
    d = ''
    for i in range(n):
        q = (i - (n - 1) / 2); a = math.radians(q * spread / (n - 1)); l = L * (1 - .022 * q * q); ex, ey = 8 + l * math.cos(a), l * math.sin(a) + l * droop; mx, my = 8 + l * .5 * math.cos(a), l * .5 * math.sin(a) + l * droop * .3; nx, ny = -math.sin(a) * w, math.cos(a) * w
        d += f'M0 0Q{f1(mx+nx)} {f1(my+ny)} {f1(ex)} {f1(ey)}Q{f1(mx-nx)} {f1(my-ny)} 0 0Z'
    return d
for nm, c, l in (('fan1', '#0d5653', '#14706a'), ('fan2', '#17805f', '#2ba772'), ('fan3', '#2fae6c', '#8fe07a')):
    with sym(nm): s.path(blades(9, 104, 66, 6), c); s.path(blades(5, 44, 60, 4.2, .1), l)
def palm(x, y, h, k=1, lean=0, seed=1):
    """Sabal palm: a straight trunk crossed by old leaf boots, a round head of fan leaves."""
    q = random.Random(seed); w = 17 * k; X, Y = x + lean, y - h
    s.path(f'M{f1(x-w*.62)} {f1(y)}Q{f1(x+lean*.2-w*.4)} {f1(y-h*.5)} {f1(X-w*.5)} {f1(Y)}H{f1(X+w*.5)}Q{f1(x+lean*.2+w*.5)} {f1(y-h*.5)} {f1(x+w*.62)} {f1(y)}Z', '#a06a62')
    s.path(f'M{f1(x+w*.1)} {f1(y)}Q{f1(x+lean*.2+w*.1)} {f1(y-h*.5)} {f1(X+w*.1)} {f1(Y)}H{f1(X+w*.5)}Q{f1(x+lean*.2+w*.5)} {f1(y-h*.5)} {f1(x+w*.62)} {f1(y)}Z', '#64424f')
    s.path(''.join(f'M{f1(X-w*.6)} {f1(Y+(24+i*11)*k)}l{f1(w*.6)} {f1(8*k)}l{f1(w*.6)} {f1(-8*k)}' for i in range(5)), stroke='#c98f78', sw=f1(3.4 * k))
    for nm, z, an in (('fan1', 1, (74, 52, 32)), ('fan2', 1.04, (12, -10, 30)), ('fan3', .96, (-34, -58)), ('fan2', .8, (-16, 14)), ('fan3', .74, (-82, -48))):
        for a in an:
            for fl in (False, True): e = a + q.uniform(-5, 5); use(nm, X, Y, k * z * q.uniform(.95, 1.06), rot=-e if fl else e, flip=fl)

# ================================================================== flatwoods and a cypress dome on the horizon
def woods(x0, x1, y, r0, r1, seed, c, l, step=.86):
    """A low line of round treetops, lit from above."""
    q = random.Random(seed); cs = []; x = x0
    while x < x1: r = q.uniform(r0, r1); cs.append((x, y + q.uniform(-4, 4), r)); x += r * step * 1.25
    s.path(dots_(cs) + f'M{x0} {y}H{x1}V1600H{x0}Z', c); s.path(''.join(cres(X, Y, r, a=250, h=62, t=.16) for X, Y, r in cs), l)
woods(880, 1720, 1482, 15, 26, 4, '#3f9e62', '#b9dc62'); woods(900, 1500, 1504, 17, 30, 7, '#17705f', '#4fb56a')
def dome(cx, y, rx, h):
    """Pond cypresses grow tallest in the middle of their hollow, so the stand looks like a green dome on bare trunks, standing in water."""
    q = random.Random(8); T = []
    for row, (n, z) in enumerate(((11, .98), (10, .82), (9, .64))):
        for i in range(n): v = -1 + 2 * (i + .5) / n; T.append((cx + v * rx * (1 - row * .03) + q.uniform(-5, 5), h * (.34 + .66 * math.sqrt(max(0, 1 - v * v))) * z * q.uniform(.95, 1.04), row))
    s.path(f'M{cx-rx-40} {y+4}Q{cx} {y-20} {cx+rx+40} {y+4}Q{cx} {y+26} {cx-rx-40} {y+4}Z', '#d9ec84')
    for tone, c in ((0, '#6d5f78'), (1, '#c9b2ae')):                 # trunks, broad at the waterline
        s.path(''.join(f'M{f1(x-7+tone*1)} {y+2}Q{f1(x-2.6)} {y-14} {f1(x-2.2)} {f1(y-hh*.6)}h{4.6-tone*2.4}Q{f1(x+3-tone*2.6)} {y-14} {f1(x+7-tone*7)} {y+2}Z' for x, hh, r in T), c)
    for x, hh, r in T:
        w = 19 - r; cy = y - hh * .72; ry = hh * .29; c, l = (('#0f5a55', '#1f7a5f'), ('#157062', '#2f9666'), ('#1f8765', '#4fb568'))[r]; sd = int(x)
        s.path(scal(x, cy, w, ry, 11, sd, .1), c); s.path(scal(x - w * .3, cy - ry * .2, w * .6, ry * .7, 9, sd + 3, .16), l); s.path(arc(x + w * .06, cy, w * .96, ry * .97, 186, 256, 3.4, 6), '#bfe570')
dome(1622, 1500, 148, 208)
palm(1306, 1530, 236, 1.0, -10, 1); palm(1362, 1528, 128, .8, 6, 2)
palm(772, 1300, 150, .6, 5, 4); palm(842, 1300, 128, .5, -4, 7)                      # these three stand behind the library
pine(284, 1400, 262, ((0, 1, .7), (-34, .92, .62), (34, .9, .66), (-58, .8, .6), (58, .79, .58), (6, .8, .6)), w=13)

# ================================================================== the Hitt Library: red brick, a long pale top floor that juts out, two round brick towers
BR, BRL, BRD, CRM, CRS, CRD, GLOW = '#d9573d', '#f07f52', '#a2383f', '#ffe9c4', '#eec39c', '#c98f86', '#ffd45c'
def library(x, y, k=1):
    """x, y = left end on the ground. 900 wide, tower 356 high."""
    with s.at(x, y, k):
        brk = lambda x0, x1, y0, y1, c, n, q: s.path(''.join(f'M{f1(a)} {f1(b)}h{q.randint(7,12)}' for a, b in ((q.uniform(x0, x1 - 12), y0 + 9 * q.randint(1, int((y1 - y0) / 9) - 1)) for _ in range(n))), stroke=c, sw=2.6, cap='butt')
        q = random.Random(12)
        # roof house, body, left wing
        s.rect(300, -310, 330, 40, '#b8483f'); s.rect(556, -310, 74, 40, '#8f3140'); s.rect(294, -314, 342, 10, CRM); s.rect(556, -314, 80, 10, CRS)
        s.rect(34, -186, 800, 186, s.grad(BRL, BR, '#c24a3c', angle=20))
        brk(40, 122, -160, -4, '#b8443b', 26, q); brk(236, 826, -150, -4, '#b8443b', 90, q); brk(40, 826, -150, -4, '#f79a68', 50, q)
        s.rect(34, -186, 800, 20, '#8f3140')                                                                 # shadow of the floor above
        # deep bays between brick piers
        for i in range(4):
            X = 366 + i * 108
            s.rect(X, -168, 84, 168, '#b4443c'); s.poly([(X, -168), (X + 14, -168), (X + 14, 0), (X, 0)], '#7f2c3d')
            for yy, hh in ((-150, 58), (-56, 46)):
                s.rect(X + 14, yy - 5, 70, hh + 11, CRM); s.rect(X + 18, yy, 62, hh, lg(0, yy, 0, yy + hh, '#ffb93f', '#ffe27a'))
                if yy < -100:                                                                                  # reading rooms: shelves of books behind the glass
                    for j in range(2):
                        yb = yy + 24 + j * 25; s.rect(X + 18, yb, 62, 3, '#b96a3a'); xx = X + 21
                        while xx < X + 74: w = q.choice((4, 5, 6)); hb = q.randint(11, 17); s.rect(xx, yb - hb, w, hb, q.choice(('#d8483f', '#2f8f8a', '#7a4fc0', '#e87a2e', '#3f6fd0', '#c94f86'))); xx += w + q.choice((1, 1, 1, 6))
                s.rect(X + 47.5, yy, 3.4, hh, '#a85a4a'); s.rect(X + 14, yy + hh + 1, 70, 5, CRS)
        # entrance: arched window over a pale canopy
        s.rect(238, -168, 104, 168, '#b4443c'); s.poly([(238,-168),(250,-168),(250,0),(238,0)], '#7f2c3d')
        s.path('M254 -66V-116Q296 -146 338 -116V-66Z', CRM); s.path('M262 -66V-110Q296 -134 330 -110V-66Z', lg(0, -134, 0, -66, '#ffb93f', '#ffe27a')); s.path('M279 -66V-121M296 -66V-127M313 -66V-121M262 -92H330', stroke='#a85a4a', sw=3.4)
        s.rect(250, -44, 92, 44, '#ffe27a'); s.path('M273 -44V0M296 -44V0M319 -44V0', stroke='#a85a4a', sw=3.4)
        for X in (206, 368): s.rect(X, -44, 12, 44, CRS); s.rect(X + 7, -44, 5, 44, CRD)
        s.rect(192, -68, 208, 27, CRM); s.rect(192, -47, 208, 7, CRD); s.rect(192, -68, 208, 5, '#fff8e6')
        # the pale top floor
        def top(x0, x1, n):
            s.poly([(x0 + 8, -172), (x1 - 8, -172), (x1, -192), (x0, -192)], CRD); s.rect(x0, -272, x1 - x0, 82, CRM); s.rect(x0, -272, x1 - x0, 7, '#fff8e6'); s.rect(x0, -250, x1 - x0, 5, CRS); s.rect(x0, -200, x1 - x0, 10, CRS)
            s.rect(x0 + 6, -243, x1 - x0 - 12, 40, '#8a4a5c'); u_ = (x1 - x0 - 12) / n
            for i in range(n): X = x0 + 6 + i * u_; s.rect(X + u_ * .2, -240, u_ * .66, 35, GLOW if q.random() < .8 else '#ffab3d'); s.rect(X - u_ * .12, -246, u_ * .24, 48, '#fff4d8'); s.rect(X + u_ * .02, -246, u_ * .1, 48, CRS)
            s.rect(x1 - 7, -246, 7, 48, CRS)
        top(4, 136, 5); top(212, 846, 24)
        # round towers
        def tower(X, w, h, a):
            s.rect(X, -h, w, h, s.grad(*a, angle=0)); s.path(f'M{X} 0a{w/2} 5 0 0 0 {w} 0Z', a[-1])
            s.path(''.join(f'M{f1(X+w*.04)} {yy}Q{f1(X+w*.5)} {yy+7} {f1(X+w*.96)} {yy}' for yy in range(int(-h) + 34, -12, 22)), stroke='#8f3140', sw=1.8, opacity=.4)
            for _ in range(int(h / 9)): f = q.uniform(.1, .82); yy = -h + 26 + 11 * q.randint(1, int(h / 11) - 5); s.path(f'M{f1(X+w*f)} {yy}h{q.randint(6,11)}', stroke='#ff9d6b' if f < .5 else '#7f2c3d', sw=2.8, cap='butt')
            s.rect(X - 3, -h - 4, w + 6, 15, CRM, r=3); s.rect(X + w * .56, -h - 4, w * .44 + 3, 15, CRS, r=3); s.rect(X - 3, -h + 8, w + 6, 4, '#8f3140')
            s.path(f'M{f1(X+w-5)} {-h+14}V-4', stroke='#ffc56a', sw=5)                                        # rim of rocket light
        tower(832, 84, 300, ('#a93c40', '#d9573d', '#c24a3c', '#8f3140')); tower(120, 112, 356, ('#c94a3a', '#f58a5a', '#e2643f', '#9c3540'))

# ================================================================== lawn and the round pond with its stone steps
PX, PY, PRX, PRY, WALL = 1040, 1942, 1072, 326, 15                    # the water: middle, radii; height of the stone rim above it
ell = lambda x, y, rx, ry: f'M{f1(x-rx)} {f1(y)}A{f1(rx)} {f1(ry)} 0 1 1 {f1(x+rx)} {f1(y)}A{f1(rx)} {f1(ry)} 0 1 1 {f1(x-rx)} {f1(y)}Z'
edge = lambda x: PY - PRY * math.sqrt(max(0, 1 - ((x - PX) / PRX) ** 2))         # the far waterline at x
s.rect(-4, 1508, 1708, 700, lg(0, 1500, 1700, 1760, '#2f9e58', '#48b75c', '#8fd45e'))
lawn = s.clip('<rect x="-4" y="1508" width="1708" height="500"/>'); s.raw(f'<g clip-path="{lawn}">')
for f, o in ((1.66, .10), (1.47, .12), (1.29, .15)): s.path(ell(PX, PY - 20, PRX * f, PRY * f), '#d8f07a', opacity=o)      # mown in rings, like the plan of the campus
s.raw('</g>')
library(-14, 1510, 1.11)
with sym('myrtle'):                                                    # crape myrtle in bloom
    s.path('M-5 0C-3 -30 -16 -44 -26 -62L-21 -65C-10 -48 -2 -40 0 -26C2 -44 10 -54 20 -68L25 -65C14 -48 6 -30 7 0Z', '#8a5a5c'); s.path('M2 0C2 -30 12 -48 23 -66L25 -65C14 -48 6 -30 7 0Z', '#623c4c')
    s.path(scal(0, -88, 50, 34, 13, 4), '#c2387c'); s.path(scal(-9, -95, 38, 25, 11, 6), '#f25f9c'); s.path(scal(-17, -102, 23, 14, 9, 7), '#ff9cc4'); s.path(dots_([(18,-84,3.4),(30,-94,3),(8,-74,3.2),(-34,-84,3.4),(24,-72,2.6),(-8,-80,3)]), '#ffd0e4')
def hedge(x0, x1, y, r, seed, bloom=None):
    q = random.Random(seed); cs = []; x = x0 + r * .6
    while x < x1 - r * .4: cs.append((x, y - r * .75 + q.uniform(-2, 2), r * q.uniform(.86, 1.12))); x += r * 1.15
    s.path(dots_(cs) + f'M{f1(cs[0][0])} {f1(y-r*.8)}H{f1(cs[-1][0])}V{f1(y+r*.24)}H{f1(cs[0][0])}Z', '#176b50'); s.path(''.join(cres(X, Y, R_, a=246, h=66, t=.2) for X, Y, R_ in cs), '#54b85f')
    if bloom: s.path(dots_([(q.uniform(x0 + 4, x1 - 4), y - r * q.uniform(.1, 1.3), q.uniform(2.6, 4)) for _ in range(int((x1 - x0) / 11))]), bloom)
hedge(14, 118, 1517, 14, 1, '#ff7fb0'); hedge(434, 906, 1518, 14, 3, '#ff7fb0'); use('myrtle', 498, 1515, .98, flip=True)
s.path('M268 1510H362L421 1670H209Z', '#ffdcb4'); s.path('M346 1510H362L421 1670H391Z', '#e6b295'); s.path('M261.5 1528H368.5M252.5 1552H377.5M242.2 1580H387.8M230 1613H400', stroke='#e6b295', sw=2.4, cap='butt')      # runs on under the stone ring
def pond():
    up = s.clip(f'<rect x="-4" y="1400" width="1708" height="{PY-1400}"/>')
    s.raw(f'<g clip-path="{up}">'); s.path(ell(PX, PY - 28, PRX + 134, PRY + 50), '#1f7f52'); s.path(ell(PX, PY - 36, PRX + 128, PRY + 48), '#ffeccb'); s.path(ell(PX, PY - 24, PRX + 78, PRY + 30), '#c98f8d'); s.raw('</g>')
    s.path(ell(PX, PY - WALL + 20, PRX + 84, PRY + 44), '#d9a08e'); s.path(ell(PX, PY - WALL + 8, PRX + 78, PRY + 34), '#fff0d2')
    d = ''                                                              # joints between the stones
    for a in [*range(122, 360, 4)]: c, z = math.cos(math.radians(a)), math.sin(math.radians(a)); d += f'M{f1(PX+PRX*c)} {f1(PY-WALL+PRY*z)}L{f1(PX+(PRX+78)*c)} {f1(PY-WALL+8+(PRY+34)*z)}'
    for a in range(184, 358, 4): c, z = math.cos(math.radians(a + 2)), math.sin(math.radians(a + 2)); d += f'M{f1(PX+(PRX+78)*c)} {f1(PY-24+(PRY+30)*z)}L{f1(PX+(PRX+128)*c)} {f1(PY-36+(PRY+48)*z)}'
    s.path(d, stroke='#e6bb9f', sw=2.4)
    s.path(ell(PX, PY - WALL, PRX, PRY), lg(0, 1590, 0, 1900, '#b5707f', '#8f5a80')); s.path(ell(PX, PY - WALL + 5, PRX - 1, PRY - 1), lg(0, 1590, 0, 1900, '#7f4a70', '#6b4478'))
    inside = s.clip(f'<path d="{ell(PX, PY - WALL, PRX, PRY)}"/>'); s.raw(f'<g clip-path="{inside}">')
    s.path(ell(PX, PY, PRX, PRY), rg(1136, 1806, 1130, (0, '#d8fff2'), (.10, '#8ff6e6'), (.26, '#3fdcd6'), (.5, '#17b4cd'), (.76, '#0e86bb'), (1, '#0d64a4'), sy=.62))
    for rx_, o in ((900, .07), (640, .08), (430, .10)): s.path(ell(1136, 1812, rx_, rx_ * .305), '#d8fff2', opacity=o)
    q = random.Random(4)
    # red brick and warm windows, then the rocket, mirrored in broken strips
    bands = {'#ff9d74': '', '#ffd98a': '', '#ffe88f': '', '#ffb347': '', '#fff8cf': ''}
    for i in range(34): x = q.uniform(130, 930); y = edge(x) + 13 + abs(q.gauss(0, 30)); bands['#ff9d74' if i % 3 else '#ffd98a'] += lens(x, y, q.uniform(46, 130) * (1 - (y - edge(x)) / 260), 3.4)
    for i in range(54): f = i / 53; y = edge(1420) + 12 + 250 * f; w = q.uniform(70, 170) * (1 - f * .62); x = 1420 - 40 * f + q.uniform(-26, 26) * (1 + f); bands[('#ffb347', '#ffe88f', '#ffe88f', '#fff8cf')[i % 4]] += lens(x, y, w * (.55 if i % 4 == 3 else 1), 4.6)
    for c, dd in bands.items(): s.path(dd, '#ff9f8f' if c == '#ff9d74' else c, opacity=.9)
    lt, dk, wh = '', '', ''                                              # quiet ripples, bigger towards the reader
    for i in range(150):
        y = PY - PRY + 14 + (2200 - PY + PRY) * (i / 150) ** 1.15; z = .35 + (y - 1600) / 520; x = q.uniform(-20, 1720); o = lens(x, y, q.uniform(50, 130) * z, (2.2 + 2.4 * z))
        if i % 3 == 0: dk += o
        elif i % 7 == 1: wh += o
        else: lt += o
    s.path(dk, '#0a6aa6', opacity=.38); s.path(lt, '#7ff0e6', opacity=.5); s.path(wh, '#e9fffa', opacity=.65)
    s.path(ell(PX, PY, PRX - 5, PRY - 4), stroke='#d2fff4', sw=5, opacity=.55); s.raw('</g>')
POND_AT = len(s.out); pond(); s.poly([(1560, 2204), (1704, 2150), (1704, 2204)], '#0f92bf')

# ================================================================== rubber ducks
YL, YM, YD, YDD = '#fff3a0', '#ffd62b', '#f7ab1a', '#dd7f14'
HEAD, BODY = (-22, -30, 25), [(-40,2),(-46,16),(-38,35),(-12,45),(18,44),(42,30),(54,6),(62,-24,0),(48,-15),(34,-7),(18,-6),(4,-12),(-10,-16)]
def duck_side():
    """A bath duck seen from the side, looking left; about 125 wide."""
    s.path(sm(BODY), YM); s.path(sm([(62,-24,0),(54,6),(42,30),(18,44),(-12,45),(-38,35),(-46,14),(-34,24),(-8,32),(18,27),(38,12),(48,-14)]), YD)
    s.circle(*HEAD, YM); s.path(cres(*HEAD, a=62, h=74, t=.2), YD); s.path(sm([(-40,2),(-30,-12),(-12,-14),(4,-12),(-4,2),(-24,8)]), YM)
    s.path(sm([(-2,8,0),(14,-1),(34,1),(47,-7,0),(43,12),(28,24),(8,23)]), YD); s.path(sm([(-2,6,0),(14,-4),(33,-3),(46,-11,0),(41,7),(27,18),(9,17)]), '#ffe361')
    s.path('M-36 -44A25 25 0 0 1 -18 -51.5', stroke=YL, sw=6); s.path('M-38 14Q-37 25 -28 30', stroke=YL, sw=5)
    s.path('M-42 -36C-50 -41 -63 -37 -70 -30C-62 -24 -51 -22 -42 -23Z', '#ff8a2b'); s.path('M-68 -30C-60 -25 -51 -23 -41 -24C-41 -18 -46 -15 -52 -16C-60 -17 -65 -23 -68 -30Z', '#e2561c'); s.path('M-61 -33.5Q-55 -37 -49 -36', stroke='#ffc07a', sw=2.6)
    s.ellipse(-31, -35, 4.6, 6.2, NIGHT); s.circle(-32.6, -37.6, 1.9, '#ffffff'); s.ellipse(-24, -23, 5, 3.4, '#ff9a4a')
with sym('duck'): duck_side()
def duck_front():
    """The same duck looking at the reader."""
    s.path(sm([(-50,14),(-46,-4),(-28,-13),(0,-15),(28,-13),(46,-4),(50,14),(40,35),(18,45),(-18,45),(-40,35)]), YM); s.path(sm([(46,-4),(50,14),(40,35),(18,45),(-18,45),(-42,33),(-20,37),(12,34),(34,20)]), YD)
    s.path(sm([(-38,-4),(-52,-6),(-62,-16,0),(-60,8),(-46,24),(-34,18)]), '#ffe361'); s.path(sm([(38,-4),(52,-6),(62,-16,0),(60,8),(46,24),(34,18)]), YD); s.path(sm([(40,2),(50,2),(57,-4,0),(54,10),(45,18),(38,14)]), YDD, opacity=.5)
    s.circle(0, -30, 27, YM); s.path(cres(0, -30, 27, a=58, h=74, t=.2), YD); s.path('M-17 -46A27 27 0 0 1 2 -53.5', stroke=YL, sw=6)
    s.path('M-17 -26C-10 -34 10 -34 17 -26C12 -18 -12 -18 -17 -26Z', '#ff8a2b'); s.path('M-16 -25C-8 -21 8 -21 16 -25C13 -14 -13 -14 -16 -25Z', '#e2561c'); s.path('M-7 -29.5Q0 -32 7 -29.5', stroke='#ffc07a', sw=2.6)
    for x in (-13, 13): s.ellipse(x, -38, 4.6, 6.2, NIGHT); s.circle(x - 1.6, -40.6, 1.9, '#ffffff')
    s.ellipse(-20, -25, 4.6, 3.2, '#ff9a4a'); s.ellipse(20, -25, 4.6, 3.2, '#ff9a4a')
with sym('duckf'): duck_front()
# costumes, drawn over the side view
def shades(): s.path('M-49 -45C-42 -47 -33 -47 -25 -45L-6 -42V-38L-24 -39C-24 -31 -29 -27 -35 -27C-42 -27 -48 -32 -49 -45Z', '#2a1750'); s.path('M-45 -42Q-43 -34 -38 -31M-37 -43Q-35 -36 -31 -33', stroke='#8fd8ff', sw=3)
def cowboy(): s.path('M-58 -50Q-24 -38 12 -56Q8 -42 -22 -42Q-50 -41 -58 -50Z', '#8a4b2a'); s.path('M-44 -48C-47 -74 -34 -76 -24 -68C-14 -78 0 -74 0 -53Q-20 -44 -44 -48Z', '#b9713e'); s.path('M-16 -72C-6 -78 0 -72 0 -53L-14 -49Z', '#8a4b2a'); s.path('M-44 -53Q-20 -48 0 -58V-53Q-20 -44 -44 -48Z', '#5a2d1a'); s.path('M-43 -9Q-20 5 5 -9L0 2Q-8 7 -13 7L-21 22L-29 6Q-36 4 -40 1Z', '#e2384a'); s.path('M-21 22L-13 7Q-8 7 0 2L5 -9Q-2 -5 -8 -4Z', '#b3243f')
def party(): s.poly([(-40,-50),(-20,-94),(-4,-52)], '#7a4ff0'); s.poly([(-20,-94),(-4,-52),(-16,-50)], '#5a33c0'); s.path('M-36 -60L-13 -76M-39 -52L-7 -64', stroke='#7fe8ff', sw=4); s.circle(-20, -95, 6, '#ff5c8a')
def grad(): s.path('M-42 -60Q-22 -50 0 -61L1 -48Q-22 -39 -45 -48Z', '#3a2490'); s.poly([(-66,-69),(-24,-83),(20,-71),(-20,-56)], '#6a4be0'); s.poly([(-66,-69),(-20,-56),(-20,-52),(-66,-65)], '#2f1d78'); s.poly([(20,-71),(-20,-56),(-20,-52),(20,-67)], '#24155f'); s.path('M-22 -70Q2 -72 14 -66V-46', stroke='#ff5c8a', sw=3); s.path('M11 -48h6l2 13h-10Z', '#ff5c8a'); s.ellipse(-22, -70.5, 4, 2.4, '#ff5c8a')
def helmet():
    s.path('M20 -12h20v32h-20Z', '#d9e6fb'); s.rect(18, -16, 13, 36, '#ffffff', r=6); s.rect(32, -16, 13, 36, '#b9cdf0', r=6); s.path('M19 20h11l-3 11h-5ZM33 20h11l-3 11h-5Z', '#ff8a3d'); s.rect(18, -4, 27, 6, '#ff5c6e')
    s.circle(-28, -31, 48, '#d8fbff', opacity=.13); s.path(cres(-28, -31, 48, a=60, h=70, t=.1), '#ffffff', opacity=.5); s.circle(-28, -31, 48, 'none', stroke='#f6feff', sw=5); s.path('M-64 -46A39 39 0 0 1 -42 -67M-67 -35A39 39 0 0 1 -66.6 -37', stroke='#ffffff', sw=6)
    s.path('M-54 8Q-26 23 3 5L4 14Q-26 33 -55 18Z', '#ffffff'); s.path('M-14 18Q-4 13 3 5L4 14Q-4 22 -12 26Z', '#b9cdf0'); s.path('M7 -66l12 -16', stroke='#f6feff', sw=4); s.circle(20, -84, 5.4, '#ff5c6e')
for nm, f in (('dshades', shades), ('dcowboy', cowboy), ('dparty', party), ('dgrad', grad), ('dastro', helmet)):
    with sym(nm): s.raw('<use href="#opencf-duck"/>'); f()

# ================================================================== the fountain: jets lit in the colours of Newton's prism toss ducks up like small rockets
FO, FB = 1136, 1800
JETS = [(-150, 0, 226, 40, '#ff5f7e', -24), (-78, -20, 330, 46, '#ff9d3c', 16), (0, -26, 446, 58, '#ffe24a', -8), (78, -20, 330, 46, '#4fdc8c', -14), (150, 0, 226, 40, '#7c7dff', 22)]    # x, foot, height, width, light, turn of the duck
def jet(x, y, h, w, c, seed):
    """A column of rising water: frothy edges, long smooth streams inside, coloured from below."""
    q = random.Random(seed); wide = lambda f: w * (.17 + .33 * f ** .85); L, Rr = [], []; yy = y - h; sL = sR = yy
    while sL < y: st = q.uniform(13, 26) * (w / 50) ** .5; L.append((x - wide((sL - yy) / h) * q.uniform(.9, 1.12), sL)); sL += st
    while sR < y: st = q.uniform(13, 26) * (w / 50) ** .5; Rr.append((x + wide((sR - yy) / h) * q.uniform(.9, 1.12), sR)); sR += st
    L.append((x - wide(1), y)); Rr.append((x + wide(1), y)); d = f'M{f1(L[0][0])} {f1(L[0][1])}'
    for (x0, y0), (x1, y1) in zip(L, L[1:]): r = math.hypot(x1 - x0, y1 - y0) * .62; d += f'A{f1(r)} {f1(r)} 0 0 0 {f1(x1)} {f1(y1)}'
    d += f'L{f1(Rr[-1][0])} {f1(Rr[-1][1])}'; Rr = Rr[::-1]
    for (x0, y0), (x1, y1) in zip(Rr, Rr[1:]): r = math.hypot(x1 - x0, y1 - y0) * .62; d += f'A{f1(r)} {f1(r)} 0 0 0 {f1(x1)} {f1(y1)}'
    s.path(d + 'Z', lg(0, y - h, 0, y, '#c4f3f8', (.42, '#b4eef4'), (.72, mix('#d6fbfa', c, .55)), (1, c)))
    s.path(''.join(stream(x + o * w, y + 2, h * e, w * z) for o, e, z in ((-.23, .9, .25), (.03, .99, .27), (.24, .8, .16))), lg(0, y - h, 0, y, '#ffffff', (.58, '#ffffff'), (1, mix('#ffffff', c, .38))))
    s.path(''.join(stream(x + o * w, y - h * lo, h * e, w * z) for o, lo, e, z in ((-.1, .1, .62, .05), (.14, .22, .5, .05), (-.3, .05, .5, .04))), lg(0, y - h, 0, y, '#a9e9f2', (.5, mix('#b9eff5', c, .3)), (1, mix('#ffffff', c, .8))))
def stream(x, y, h, w): return f'M{f1(x-w/2)} {f1(y)}C{f1(x-w*.6)} {f1(y-h*.4)} {f1(x-w*.2)} {f1(y-h*.8)} {f1(x)} {f1(y-h)}C{f1(x+w*.2)} {f1(y-h*.8)} {f1(x+w*.6)} {f1(y-h*.4)} {f1(x+w/2)} {f1(y)}Z'
def fountain():
    q = random.Random(2)
    s.path(ell(FO, FB + 12, 330, 58), '#c9fff3', opacity=.35); s.path(ell(FO, FB + 10, 246, 40), '#e8fffa', opacity=.55)
    for i, (dx, fy, h, w, c, _) in enumerate(JETS):                    # coloured light on the water
        s.path(''.join(lens(FO + dx * (1.1 + .075 * j) + q.uniform(-22, 22), FB + 32 + j * 10.5 + q.uniform(-3, 3), (104 - j * 6) * q.uniform(.35, 1.15), q.uniform(3.4, 5.4)) for j in range(12)), c, opacity=.8)
    s.path(arc(FO, FB + 14, 300, 54, 12, 168, 7) + arc(FO, FB + 18, 372, 76, 22, 80, 7) + arc(FO, FB + 18, 372, 76, 104, 160, 7) + arc(FO, FB + 4, 300, 50, 184, 226, 5, 6) + arc(FO, FB + 4, 300, 50, 314, 356, 5, 6), '#f2fffc')
    for sg in (-1, 1):                                                  # low side jets that arch outwards
        for i, (dx, h) in enumerate(((84, 74), (128, 100), (176, 122))):
            x0, y0, x1, y1 = FO + sg * (168 - i * 8), FB - 4 - i * 5, FO + sg * (168 + dx), FB + 10 + i * 3; b = [(x0, y0), (x0 + sg * dx * .2, y0 - h), (x0 + sg * dx * .72, y0 - h * 1.05), (x1, y1)]
            s.path(band(b, 10, 5), '#bdf3f6'); s.path(band([(x_ - 1.5, y_ - 2) for x_, y_ in b], 4.6, 2), '#ffffff'); s.path(ell(x1, y1 + 2, 17, 4.6) + ell(x1 + sg * 3, y1 + 2, 8, 2), '#ffffff')
    for i in (2, 1, 3, 0, 4):
        dx, fy, h, w, c, a = JETS[i]; x, y = FO + dx, FB + fy; top = y - h; k = (.62, .7, .86, .7, .62)[i]
        jet(x, y, h, w, c, 20 + i)
        s.path(dots_([(x - 20 * k, top + 9, 13 * k), (x + 20 * k, top + 10, 12 * k), (x, top + 13, 17 * k), (x - 36 * k, top + 20, 7 * k), (x + 37 * k, top + 22, 7 * k)]), '#ffffff')                 # crown of spray that carries the duck
        s.path(''.join(f'M{f1(x+u*k)} {f1(top+v*k)}q{f1(5*k)} {f1(9*k)} 0 {f1(12*k)}q{f1(-5*k)} {f1(-3*k)} 0 {f1(-12*k)}Z' for u, v in ((-52, 2), (50, -4), (-60, 34), (62, 32), (-44, 60), (46, 66), (-30, 92), (34, 104))), '#eafffd')
        use(('duckf', 'duck', 'dshades', 'dparty', 'duck')[i], x, top - 30 * k, k, rot=a, flip=i in (0, 4))
    s.path(scal(FO, FB + 6, 206, 19, 25, 6, .1), '#c8f6f6'); s.path(scal(FO - 4, FB + 1, 192, 14, 25, 7, .1), '#ffffff'); s.path(''.join(arc(FO - 168 + i * 42, FB + 3 + (i % 2) * 5, 19, 12, 20, 130, 5, 6) for i in range(9)), '#cdf2f6')

pine(34, 1680, 654, ((0, 1, 1.15), (-52, .95, 1.05), (50, .955, 1.0), (82, .895, .82), (-18, .89, 1.0), (34, .875, .84), (-58, .82, .95), (54, .825, .74), (12, .80, .8), (-26, .765, .7)), lean=4, w=30)

for c, sd in (('#1f7f52', 1), ('#3fae5a', 2), ('#7fd268', 3)):
    q = random.Random(sd); s.path(''.join(f'M{f1(x-4)} {f1(1686+q.uniform(-3,3))}Q{f1(x+ln*.3)} {f1(1680-h*.5)} {f1(x+ln)} {f1(1684-h)}Q{f1(x+ln*.4+4)} {f1(1680-h*.45)} {f1(x+4)} {f1(1686+q.uniform(-3,3))}Z' for x, h, ln in ((q.uniform(6, 76), q.uniform(16, 36), q.uniform(-13, 13)) for _ in range(9))), c)

# ================================================================== students
SK = {'a': ('#f6c9a0', '#dc9f79'), 'b': ('#e0a474', '#bb7a52'), 'c': ('#b9764a', '#935634'), 'd': ('#8a5333', '#693a24'), 'e': ('#5f3826', '#44261b'), 'f': ('#fbdcc4', '#e6b196')}
def hair_back(h, c, d):
    if h == 'afro': s.path(scal(0, -88, 31, 29, 14, 3, .06), c); s.path(arc(1, -88, 28, 26, -70, 60, 9, 8), d)
    if h == 'long': s.path(sm([(-18,-92),(-23,-70),(-25,-44),(-12,-38),(12,-38),(25,-44),(23,-70),(18,-92),(0,-104)]), c)
    if h == 'pony': s.path(sm([(6,-96),(26,-102),(40,-88),(41,-66),(33,-56,0),(30,-72),(22,-84),(12,-88)]), c)
    if h == 'braids':
        for sg in (-1, 1): s.path(''.join(f'M{sg*(18+i*1.5)-5.5} {-74+i*9}a5.5 6 0 1 1 11 0a5.5 6 0 1 1 -11 0Z' for i in range(4)), c); s.circle(sg * 23.5, -37, 4, '#ff5c8a')
    if h == 'buns':
        for sg in (-1, 1): s.circle(sg * 17, -103, 10, c)
    if h == 'scarf': s.path(sm([(-21,-90),(-23,-66),(-27,-48),(0,-38),(27,-48),(23,-66),(21,-90),(0,-106)]), c)
def hair_front(h, c, d):
    if h in ('long', 'pony', 'braids', 'buns'): s.path(sm([(-18.5,-80,0),(-20,-94),(-9,-104),(7,-104),(19.5,-94),(18.5,-80,0),(14,-91),(3,-95),(-8,-92),(-15,-86)]), c); s.path(sm([(3,-95,0),(8,-104),(19.5,-94),(18.5,-80,0),(14,-91)]), d)
    if h == 'short': s.path(sm([(-18.5,-82,0),(-21,-95),(-13,-107),(4,-109),(18,-103),(20.5,-90),(18.5,-81,0),(14,-92),(4,-95),(-10,-93)]), c); s.path(sm([(5,-95,0),(8,-108),(20,-98),(18.5,-81,0),(14,-92)]), d)
    if h == 'curly': s.path(dots_([(-16,-92,8),(-10,-101,9),(1,-105,9.5),(12,-101,9),(17,-91,8),(-19,-83,5.5),(19.5,-82,5.5)]), c); s.path(dots_([(12,-101,7),(17,-91,6)]), d)
    if h == 'afro': s.path(sm([(-17,-84,0),(-14,-97),(0,-101),(14,-97),(17,-84,0),(9,-93),(-9,-93)]), c)
    if h == 'cap': s.path('M-19.5 -88C-20 -112 20 -112 19.5 -88Z', c); s.path('M5 -106C16 -104 19 -97 19.5 -88H9Z', d); s.path('M-8 -90Q-26 -91 -33 -84Q-22 -82 -6 -85Z', d)
    if h == 'scarf': s.raw(f'<path fill-rule="evenodd" fill="{c}" d="M0 -107C18 -107 24 -92 24 -76C24 -62 20 -52 0 -50C-20 -52 -24 -62 -24 -76C-24 -92 -18 -107 0 -107ZM0 -97C-11 -97 -14.5 -88 -14.5 -79C-14.5 -68 -8 -62 0 -62C8 -62 14.5 -68 14.5 -79C14.5 -88 11 -97 0 -97Z"/>'); s.path('M8 -106C19 -103 24 -90 24 -76C24 -62 20 -52 0 -50Q17 -60 18 -78Q18 -94 8 -106Z', d)
    if h == 'beard': s.path(sm([(-18.5,-82,0),(-20,-94),(-10,-105),(6,-106),(19,-96),(18.5,-82,0),(14,-91),(0,-94),(-13,-91)]), c); s.path('M-17.5 -80Q-17 -62 0 -61Q17 -62 17.5 -80Q12 -72 7 -73Q0 -76 -7 -73Q-12 -72 -17.5 -80Z', c)
ARMS = {'point': ((-27,-24,-23,4), (40,-58,72,-82)), 'up': ((-34,-66,-31,-114), (34,-66,31,-114)), 'vee': ((-40,-60,-50,-104), (40,-60,50,-104)), 'one': ((-38,-34,-32,-6), (36,-68,34,-118)), 'catch': ((-4,-78,34,-112), (42,-62,54,-104)), 'splash': ((-44,-34,-58,-16), (44,-34,58,-16)), 'hug': ((-34,-28,-10,-24), (34,-28,10,-24)), 'throw': ((-38,-66,-52,-92), (38,-38,30,-10))}
def person(x, y, k, skin, h, hc, top, pose='up', flip=False, mood='joy', tilt=0, extra=None, shades_=False, ring=True):
    """Someone waist-deep in the pond; x, y = the waterline."""
    c, d = SK[skin]; td = darken(top, .24); hd = darken(hc, .3)
    with s.at(x, y, k, 0, flip):
        if ring: s.path(ell(0, 2, 44, 9), '#0b5f9c', opacity=.38)
        with s.at(0, 0, 1, tilt):
            hair_back(h, hc, hd)
            for i, (ex, ey, hx, hy) in enumerate(ARMS[pose]):
                sg = -1 if i == 0 else 1; col = c if sg < 0 else mix(c, d, .45); s.path(f'M{sg*17} -47Q{ex} {ey} {hx} {hy}', stroke=col, sw=10); s.circle(hx, hy, 6.4, col)
                s.path(f'M{sg*16} -47Q{f1(sg*16*.62+ex*.38)} {f1(-47*.6+ey*.4)} {f1((sg*17)*.36+ex*.48+hx*.16)} {f1(-47*.36+ey*.48+hy*.16)}', stroke=top if sg < 0 else td, sw=14.5)
            s.path(sm([(-17,2,0),(-17,-14),(-22,-44),(-13,-55),(13,-55),(22,-44),(17,-14),(17,2,0),(9,6),(0,7.6),(-9,6)]), top); s.path(sm([(5,-56,0),(13,-55),(22,-44),(17,-14),(17,2,0),(7,7,0),(10,-24)]), td)
            s.path('M-6 -70H6V-55Q0 -48 -6 -55Z', d); s.path('M-9 -56Q0 -46 9 -56L7 -59H-7Z', c)
            s.ellipse(0, -82, 17.5, 19.5, c); s.path('M9 -98.5A17.5 19.5 0 0 1 4 -63Q14 -76 9 -98.5Z', d, opacity=.55)
            if mood:
                if shades_: s.path('M-16 -88H16V-85Q15 -77 8.5 -77Q2 -77 1.2 -84H-1.2Q-2 -77 -8.5 -77Q-15 -77 -16 -85Z', '#2a1750'); s.path('M-13 -85l5 5M4 -85l5 5', stroke='#8fd8ff', sw=2)
                else:
                    if mood == 'glee': s.path('M-11 -83q4 -5 8 0M3 -83q4 -5 8 0', stroke=NIGHT, sw=2.6)
                    else:
                        for e in (-7, 7): s.ellipse(e, -84, 2.5, 3.5, NIGHT)
                s.path('M-7.5 -75.5H7.5Q6.5 -66 0 -66T-7.5 -75.5Z', '#7a1f3f'); s.path('M-6.6 -75.5H6.6L6 -73H-6Z', '#ffffff')
                s.ellipse(-11.5, -76.5, 3, 2.1, '#ff7f7f', opacity=.6); s.ellipse(11.5, -76.5, 3, 2.1, '#ff7f7f', opacity=.6)
            hair_front(h, hc, hd)
            if extra: extra()
        if ring: s.path(arc(0, 3, 31, 7, 0, 180, 5, 8) + arc(0, 5, 52, 12, 14, 166, 4, 8), '#e6fffa')

def wcol(x, y):
    """The colour of the water at a point, so that things can be cut off cleanly at the waterline."""
    return ramp([(0, '#d8fff2'), (.10, '#8ff6e6'), (.26, '#3fdcd6'), (.5, '#17b4cd'), (.76, '#0e86bb'), (1, '#0d64a4')], math.hypot(x - 1136, (y - 1806) / .62) / 1130)
def bob(x, y, k, nm='duck', flip=False, rot=0):
    """A duck that floats; x, y = its waterline. Its shadow on the water also cuts it off at the waterline."""
    w = mix(wcol(x, y + 9 * k), '#0b5f9c', .34); rx, ry = 72 * k, 14 * k; X, Y = x + 2 * k, y + 5 * k
    s.path(ell(X, Y, rx, ry), w); use(nm, x, y - 31 * k, k, rot=rot, flip=flip)
    s.path(f'M{f1(X-rx)} {f1(Y)}Q{f1(X-rx*.8)} {f1(Y-ry*.55)} {f1(x-52*k)} {f1(y-1*k)}Q{f1(x)} {f1(y+14*k)} {f1(x+56*k)} {f1(y-2*k)}Q{f1(X+rx*.86)} {f1(Y-ry*.5)} {f1(X+rx)} {f1(Y)}A{f1(rx)} {f1(ry)} 0 0 1 {f1(X-rx)} {f1(Y)}Z', w)
    s.path(arc(x + 1 * k, y - 1 * k, 55 * k, 9 * k, 6, 174, 4.4 * k, 8) + arc(x + 2 * k, y + 6 * k, 84 * k, 19 * k, 24, 156, 4 * k, 8), '#eafffb')
# the far crowd: eleven different people, some of them used twice
CROWD = [('c','afro','#2a1a22','#ff8a3d','up'), ('a','long','#c9542e','#7a4ff0','vee'), ('e','braids','#241420','#ffe04a','one'), ('b','short','#3a2430','#ff5c8a','catch'), ('d','scarf','#ff6f91','#2f6bff','vee'), ('f','pony','#f0b13c','#1fb48c','one'), ('e','short','#1d1220','#ff5a4d','up'), ('b','cap','#7a4ff0','#ffffff','up'),
         ('c','buns','#2a1722','#ffb02e','vee'), ('b','curly','#5a2a22','#3fd07a','up'), ('f','long','#f3c14b','#ff5c8a','up')]
for i, c in enumerate(CROWD):
    with sym(f'p{i}'): person(0, 0, 1, *c, mood='glee' if i % 3 == 1 else 'joy', tilt=(-5, 4, 0, 6, -3, 3, 0, 5, 3, -4, 5)[i])
with sym('spl'):                                                       # a crown of splashed water
    s.path(''.join(f'M{f1(x)} {f1(y)}Q{f1(x+lx*.2-w)} {f1(y-h*.55)} {f1(x+lx)} {f1(y-h)}Q{f1(x+lx*.45+w)} {f1(y-h*.5)} {f1(x+w*1.3)} {f1(y)}Z' for x, y, lx, h, w in ((-24,4,-22,34,5), (-13,3,-9,50,5), (1,3,3,62,5), (13,3,12,46,5), (23,4,24,32,5))), '#eafffd')
    s.path(ell(0, 4, 38, 8), '#eafffd'); s.path(ell(0, 3, 25, 4), '#8fe9ea'); s.path(dots_([(-46,-42,4), (-24,-60,3.4), (6,-74,4.4), (30,-56,3.4), (50,-40,4), (-36,-22,2.6), (40,-20,2.6)]), '#eafffd')
def ball(x, y, r, rot):
    with s.at(x, y, r / 20, rot):
        s.circle(0, 0, 20, '#ffffff')
        for a_, c in ((-1, '#ff5a6e'), (1, '#4d7dff')): s.path(f'M0 -20Q{a_*15} 0 0 20Q{a_*30} 0 0 -20Z' if a_ > 0 else 'M0 -20Q-15 0 0 20Q-5 0 0 -20Z', c)
        s.path('M0 -20C-27 -20 -27 20 0 20C-16 14 -16 -14 0 -20Z', '#ffb02e'); s.path(cres(0, 0, 20, a=50, h=74, t=.2), '#1b0f3b', opacity=.18); s.circle(0, -19, 3, '#ffffff')
def crowd():
    q = random.Random(17); L = []
    for x in (64, 112, 700, 758, 1324, 1380, 1474, 1532, 1590, 1652): L.append((x, edge(x) + 24 + q.uniform(0, 5), .5))
    for x in (726, 1350, 1500, 1566, 1628): L.append((x, edge(x) + 58 + q.uniform(0, 7), .58))
    ids = [6, 8, 10, 5, 9, 7, 1, 0, 3, 6, 7, 4, 2, 5, 8]
    for (x, y, k), i in zip(L, ids): use(f'p{i}', x, y, k, flip=q.random() < .5)
    for x, y, k in ((88, edge(88) + 52, .5), (782, edge(782) + 62, .44), (1400, edge(1400) + 62, .5), (1606, edge(1606) + 78, .55), (1684, edge(1684) + 66, .5)): use('spl', x, y, k)
    for x, y, k, n, f in ((880, edge(880) + 30, .3, 'duck', 0), (1428, edge(1428) + 44, .32, 'duckf', 0), (1444, edge(1444) + 78, .34, 'duck', 1), (214, edge(214) + 30, .3, 'duckf', 0), (1686, edge(1686) + 40, .34, 'duck', 0), (846, edge(846) + 84, .36, 'dcowboy', 1), (664, edge(664) + 60, .34, 'duck', 1)): bob(x, y, k, n, bool(f))
    ball(1430, 1586, 17, 24)
crowd(); fountain()                                                    # the jets rise nearer to us than the far crowd
# watchers on the lawn, dry so far
for i, (c, lg_) in enumerate(((('d','short','#241420','#ffd23f','point'), '#2f55b8'), (('a','pony','#8a4a2c','#ff7a4d','vee'), '#7a4ff0'), (('b','scarf','#7a4ff0','#59d6c4','up'), '#5a3a8f'), (('f','beard','#c9662e','#5f8cff','point'), '#7a4a3a'), (('e','afro','#1d1220','#ff5c8a','point'), '#fff0d2'), (('c','curly','#3a2020','#f4f0ff','point'), '#e8566b'))):
    with sym(f'w{i}'):
        s.path(ell(4, 47, 34, 6), '#1c6b4a', opacity=.45)
        for sg in (-1, 1): s.path(f'M{sg*8} 2L{sg*9} 42', stroke=SK[c[0]][sg > 0], sw=9.5); s.path(f'M{sg*8.5} 0L{sg*9} 22', stroke=lg_ if sg < 0 else darken(lg_, .22), sw=15); s.path(f'M{sg*9-7} 47a8.5 6.5 0 0 1 17 0Z', '#ffffff' if sg < 0 else '#d9d3ee')
        person(0, 0, 1, *c, ring=False)
def on_wheels(x, y, k):
    """A watcher in a wheelchair, turned towards the rocket."""
    c, d = SK['f']; m, m2 = '#3f4a66', '#7f8cb0'
    with s.at(x, y - 47 * k, k):
        s.path(ell(6, 47, 40, 6), '#b9785e', opacity=.5); s.path('M-20 -44H-30M-19 -44L-15 14', stroke=m, sw=5); s.circle(24, 40, 7, m); s.circle(24, 40, 3, m2); s.path('M-14 12H20L24 40', stroke=m, sw=5)
        s.path('M4 2Q24 0 30 6Q34 16 33 34', stroke='#3a5fd0', sw=14); s.path('M33 26V38', stroke=d, sw=9); s.path('M27 45a9 7 0 0 1 20 0Z', '#ffffff'); s.path('M22 47H46', stroke=m, sw=4)
        person(-2, 4, 1, 'f', 'long', '#e8a233', '#8f5cf0', 'point', ring=False)
        s.path('M-6 2Q18 0 24 8Q27 18 26 34', stroke='#4d78f0', sw=14); s.path('M26 28V40', stroke=c, sw=9); s.path('M19 46a9 7 0 0 1 20 0Z', '#ffffff')
        s.circle(-6, 25, 21, 'none', stroke=m, sw=5); s.path(''.join(f'M-6 25L{f1(-6+19*math.cos(a_))} {f1(25+19*math.sin(a_))}' for a_ in [math.radians(20 + 45 * j) for j in range(8)]), stroke=m2, sw=1.8); s.circle(-6, 25, 14.5, 'none', stroke='#c9d3ee', sw=2); s.circle(-6, 25, 4, m)
def bear(x, y, k, flip=False, cub=False):
    """A Florida black bear that sits and looks up at the rocket (to the left)."""
    b, l, r, m = '#2a2142', '#453a66', '#ffc861', '#d39a68'; h = 1.22 if cub else 1
    with s.at(x, y, k, 0, flip):
        s.path(ell(4, 0, 56, 7), '#2c8a4e', opacity=.6)
        s.path(sm([(-14,-88),(-30,-64),(-34,-34),(-30,-6),(-10,1),(28,1),(44,-12),(46,-40),(34,-68),(12,-86)]), b); s.path(sm([(20,-52),(40,-44),(45,-20),(36,0),(8,1),(6,-20)]), l); s.path(sm([(-24,-58),(-12,-54),(-14,-22),(-18,2,0),(-38,2,0),(-34,-10),(-30,-34)]), l)
        with s.at(-14, -98, h, 22):
            s.circle(-13, -22, 10, b); s.circle(18, -20, 10, b); s.circle(-13, -21, 5, m); s.circle(18, -19, 5, '#8a5a5c')
            s.circle(2, 0, 27, b); s.path(sm([(-16,-4),(-38,2),(-44,12),(-34,21),(-14,18),(-6,8)]), m); s.path(sm([(-36,1),(-46,4),(-45,12),(-36,12)]), '#1b0f2e'); s.circle(-13, -7, 3.6, '#ffffff'); s.circle(-14, -7.6, 2.4, '#1b0f2e'); s.path('M-32 16Q-22 21 -15 15', stroke='#8a5a3c', sw=2.6)
            s.path(arc(2, 0, 26, 26, 172, 262, 4.4, 8), r)
        s.path(arc(4, -36, 38, 52, 150, 206, 5, 8), r)
def lamp(x, y, k):
    """The pond's lamps: five white globes on one post."""
    with s.at(x, y, k):
        s.path(ell(4, 0, 22, 4), '#1c6b4a', opacity=.5); s.circle(0, -150, 62, rg(0, -150, 62, (0, '#fffbe0', .8), (.45, '#fff0a0', .38), (1, '#fff0a0', 0)))
        s.path('M-4 0L-3 -136H3L4 0Z', '#3f4a66'); s.path('M-9 0h18l-3 -9h-12Z', '#3f4a66'); s.path('M-30 -140Q-30 -122 0 -122Q30 -122 30 -140', stroke='#3f4a66', sw=5); s.path('M-15 -142Q-15 -128 0 -128Q15 -128 15 -142', stroke='#3f4a66', sw=4)
        for gx, gy in ((-30, -148), (30, -148), (-15, -152), (15, -152), (0, -166)): s.circle(gx, gy, 11.5, '#fffdf0'); s.path(cres(gx, gy, 11.5, a=48, h=70, t=.2), '#ffdf8a')
def lawn_life():
    lamp(214, 1614, 1.02); lamp(1446, 1547, .86)
    for x, y, k, i in ((92, 1642, .68, 1), (142, 1602, .62, 0), (426, 1564, .57, 3), (612, 1549, .5, 4), (661, 1544, .5, 2), (708, 1539, .47, 5)): use(f'w{i}', x, y - 47 * k, k)
    on_wheels(314, 1580, .6)
    s.path(ell(44, 1680, 52, 9), '#1c6b4a', opacity=.5)
    bear(1618, 1566, .78); bear(1560, 1562, .46, cub=True); bear(1684, 1569, .44, cub=True)
def big_float(x, y, k):
    """A giant blow-up duck with sunglasses, and its rider."""
    with s.at(x, y, k):
        w = mix(wcol(x + 60, y + 70 * k), '#0b5f9c', .36); s.path(ell(14, 60, 252, 44), w)
        s.path(sm([(-176,6),(-196,44),(-150,78),(0,88),(130,78),(196,34),(236,-104,0),(176,-58),(110,-40),(0,-36),(-100,-34)]), YD)
        s.path(sm([(-176,6),(-194,38),(-120,54),(20,56),(128,38),(188,-10),(236,-104,0),(176,-58),(110,-40),(0,-36),(-100,-34)]), YM)
        s.path('M-150 20Q0 44 112 34', stroke='#efa31a', sw=3.4)
        # rider
        s.path(sm([(-60,-35,0),(0,-46),(70,-46),(112,-38,0),(60,-26),(0,-26)]), '#ffe361'); s.path('M44 -48Q82 -36 78 30', stroke=SK['d'][1], sw=21); s.path('M34 -50Q74 -46 78 -8', stroke='#e23f6e', sw=29)
        person(26, -40, 1.42, 'd', 'curly', '#2a1722', '#5a7bff', 'vee', mood='glee', tilt=4, ring=False)
        s.ellipse(69, 34, 17, 9, SK['d'][1]); s.path('M10 -48Q44 -36 38 38', stroke=SK['d'][0], sw=22); s.ellipse(29, 44, 19, 10, SK['d'][0]); s.path('M8 -48Q40 -42 40 -2', stroke='#ff6f91', sw=31)
        # wing, seams, valve, shine
        s.path(sm([(70,8,0),(110,-22),(168,-40),(214,-80,0),(200,-10),(156,32),(100,34)]), YD); s.path(sm([(70,4,0),(110,-28),(168,-46),(214,-88,0),(196,-22),(152,20),(100,24)]), '#ffe361')
        s.path('M-172 -2Q-180 26 -160 46', stroke=YL, sw=12); s.circle(-26, 18, 9, '#ffe98a'); s.circle(-26, 18, 5, '#efa31a')
        # neck and head
        s.path(sm([(-196,-120),(-190,-40),(-184,20),(-120,34),(-64,-6),(-74,-60),(-86,-130)]), YM); s.path(sm([(-84,-130),(-78,-76),(-66,-36,0),(-84,-26),(-98,-52),(-118,-80),(-156,-94,0),(-116,-100)]), YD)
        s.circle(-144, -146, 78, YM); s.path(cres(-144, -146, 78, a=50, h=76, t=.2), YD); s.path('M-200 -182A66 66 0 0 1 -142 -212', stroke=YL, sw=14); s.path('M-150 -224Q-146 -252 -120 -252Q-134 -238 -130 -222Z', YM)
        s.path('M-206 -148C-232 -166 -274 -154 -296 -130C-270 -112 -236 -108 -204 -112Z', '#ff8a2b'); s.path('M-290 -130C-264 -114 -236 -110 -202 -114C-202 -94 -220 -84 -240 -88C-264 -92 -280 -108 -290 -130Z', '#e2561c'); s.path('M-268 -141Q-248 -153 -228 -149', stroke='#ffc07a', sw=6)
        s.path('M-222 -186C-196 -194 -166 -194 -140 -188L-68 -176V-160L-136 -168C-138 -142 -154 -128 -174 -128C-198 -128 -216 -146 -222 -186Z', '#2a1750'); s.path('M-206 -176Q-200 -152 -186 -140L-172 -140Q-190 -158 -194 -180Z', '#ff9a4a'); s.path('M-182 -181Q-178 -162 -164 -142L-157 -146Q-168 -164 -172 -181Z', '#ffe27a'); s.path('M-138 -186L-68 -174', stroke='#6a4fc0', sw=4)
        s.ellipse(-124, -108, 14, 9, '#ff9a4a')
        s.path('M-238 60Q-222 50 -196 46Q-150 78 0 80Q140 78 200 26Q250 40 266 60A252 44 0 0 1 -238 60Z', w)
        s.path(arc(4, 44, 202, 37, 6, 174, 9) + arc(10, 60, 284, 62, 16, 80, 8) + arc(10, 60, 284, 62, 102, 164, 8), '#eafffb')
n = len(s.out); lawn_life(); life = s.out[n:]; del s.out[n:]; s.out[POND_AT:POND_AT] = life                                                     # behind the stone rim
big_float(1500, 1905, .92)

# ================================================================== Chip, knee-deep in the pond, in a duck ring
CX, CY, CS, PINK = 522, 1802, 350, '#ff5c8a'
RY_ = CY + 140                                                         # the ring floats at this height
def ring_back():
    s.path(ell(CX, RY_, 268, 82), YD); s.path(ell(CX, RY_ - 14, 186, 36), '#b4600f'); s.path(ell(CX, RY_ - 8, 184, 36), '#0f7fb0')
    s.path(sm([(CX+214,RY_-34),(CX+262,RY_-62),(CX+306,RY_-128,0),(CX+302,RY_-50),(CX+262,RY_+10)]), YD); s.path(sm([(CX+214,RY_-34),(CX+258,RY_-64),(CX+306,RY_-128,0),(CX+280,RY_-58),(CX+246,RY_-8)]), YM)
def ring_front():
    x0, x1 = CX - 268, CX + 268; f = f'M{x0} {RY_}A268 82 0 0 0 {x1} {RY_}Q{x1-2} {RY_-34} {CX+186} {RY_-16}A186 36 0 0 1 {CX-186} {RY_-16}Q{x0+2} {RY_-34} {x0} {RY_}Z'
    s.path(f, YM); s.path(f'M{x0} {RY_}A268 82 0 0 0 {x1} {RY_}Q{x1} {RY_-10} {x1-8} {RY_-18}C{x1-34} {RY_+34} {CX+130} {RY_+58} {CX} {RY_+58}C{CX-130} {RY_+58} {x0+34} {RY_+34} {x0+8} {RY_-18}Q{x0} {RY_-10} {x0} {RY_}Z', YD)
    s.path(arc(CX - 14, RY_ - 2, 226, 50, 100, 158, 13), YL); s.path(arc(CX - 14, RY_ - 2, 226, 50, 90, 96, 9, 4), YL)
    for a in (28, 62, 118, 152): c, z = math.cos(math.radians(a)), math.sin(math.radians(a)); s.path(f'M{f1(CX+190*c)} {f1(RY_-14+38*z)}Q{f1(CX+240*c)} {f1(RY_+44*z)} {f1(CX+264*c)} {f1(RY_+80*z)}', stroke='#e8950f', sw=3)      # welded seams
    s.path(sm([(CX+96,RY_+34),(CX+150,RY_+2),(CX+214,RY_-10),(CX+262,RY_-38,0),(CX+246,RY_+14),(CX+190,RY_+46),(CX+126,RY_+56)]), '#ffe361'); s.path(sm([(CX+100,RY_+38),(CX+150,RY_+36),(CX+210,RY_+18),(CX+262,RY_-38,0),(CX+246,RY_+14),(CX+190,RY_+46),(CX+126,RY_+56)]), '#f9b827')      # wing
def duck_head(x, y, k):
    with s.at(x - HEAD[0] * k, y - HEAD[1] * k, k):
        s.circle(*HEAD, YM); s.path(cres(*HEAD, a=48, h=74, t=.2), YD); s.path('M-39 -42A22 22 0 0 1 -20 -51', stroke=YL, sw=4.4)
        s.path('M-42 -36C-50 -41 -63 -37 -70 -30C-62 -24 -51 -22 -42 -23Z', '#ff8a2b'); s.path('M-68 -30C-60 -25 -51 -23 -41 -24C-41 -18 -46 -15 -52 -16C-60 -17 -65 -23 -68 -30Z', '#e2561c'); s.path('M-61 -33.5Q-55 -37 -49 -36', stroke='#ffc07a', sw=2.4)
        s.ellipse(-31, -35, 4.6, 6.2, NIGHT); s.circle(-32.6, -37.6, 1.9, '#ffffff'); s.ellipse(-24, -23, 5, 3.4, '#ff9a4a')
def chip():
    k = CS / 200; WC = '#1a9ac6'                                       # water colour that tints everything below the surface
    s.path(ell(CX + 8, CY + .84 * CS, 160, 17), '#0a5594', opacity=.6); s.path(ell(CX + 12, RY_ + 30, 306, 66), '#0a5fa4', opacity=.5)       # shadows on the floor and under the ring
    ring_back(); hx, hy = CX + 292, CY - 232
    NX, NY = CX - 250, CY - 4                                          # the ring's own duck head and its swelling chest
    s.path(sm([(NX-46,NY+30),(NX-52,NY+78),(NX-58,NY+120),(NX-34,NY+168),(NX+20,NY+190),(NX+90,NY+176),(NX+78,NY+110),(NX+58,NY+20)]), YM)
    s.path(sm([(NX+60,NY+20),(NX+78,NY+110),(NX+90,NY+176),(NX+40,NY+176),(NX+44,NY+100),(NX+10,NY+66),(NX+44,NY+52)]), YD); s.path(sm([(NX-46,NY+92),(NX-48,NY+122),(NX-30,NY+152),(NX-34,NY+122)]), YL)
    s.arm(CX + 160, CY + 32, CX + 326, CY + 4, hx, hy, CS, PINK); s.arm(CX - 160, CY + 36, CX - 206, CY + 60, CX - 228, CY + 98, CS, PINK)
    n = len(s.out); s.chip(CX, CY, CS, mood='joy', color=PINK, shoes='#fefefe', arms=False, shadow=False, look=(4, -4))
    for i in range(n + 1, n + 7): s.out[i] = s.out[i].replace(darken(PINK, .12), mix(PINK, WC, .46)).replace(darken('#fefefe', .3), mix('#8a7fb8', WC, .45)).replace('#fefefe', mix('#ffffff', WC, .3))
    s.path(lens(CX-70, 2050, 130, 5) + lens(CX+84, 2063, 140, 5) + lens(CX-88, 2090, 120, 4.4) + lens(CX+56, 2098, 100, 4) + lens(CX+4, 2078, 80, 3.6), '#8ff3ea', opacity=.85)
    # swimming goggles pushed up on the forehead
    with s.at(CX, CY, k):
        s.path('M-100 -72Q0 -92 100 -72L100 -60Q0 -80 -100 -60Z', '#2b4fd0'); s.path('M40 -83Q70 -80 100 -72L100 -60Q70 -68 40 -71Z', '#1d3798')
        for sg in (-1, 1): s.ellipse(sg * 25, -87, 25, 18.5, '#ffb02e' if sg < 0 else '#f59a1c'); s.ellipse(sg * 25, -87, 18.5, 12.5, '#38d6ee'); s.path(f'M{sg*25-13} -90q5 -7 13 -7', stroke='#e6feff', sw=4.4); s.path(f'M{sg*25+2} -78.5q8 -1 12 -7', stroke='#1b9fc4', sw=4)
        s.rect(-5, -92, 10, 8, '#f59a1c', r=3)
    ring_front(); duck_head(NX, NY, 2.55); s.glove(CX - 232, CY + 100, CS)
    use('dastro', hx + 8, hy - 72, 1.72, rot=9, flip=True); s.glove(hx, hy, CS)
    s.path(arc(CX, RY_ + 8, 296, 98, 24, 156, 9) + arc(CX, RY_ + 12, 338, 124, 6, 66, 8) + arc(CX, RY_ + 12, 338, 124, 112, 174, 8), '#e2fffa')
    use('spl', CX + 296, RY_ + 62, .92); use('spl', CX + 236, RY_ + 88, .56, flip=True)
chip()

# ================================================================== close to us: a duck collector, and ducks of every size
def collector(x, y, k):
    person(x, y, k, 'a', 'buns', '#8a3f2a', '#7a4ff0', 'hug', mood='glee')
    for dx, dy, z, r, f, n in ((-23, -20, .4, -8, 0, 'duck'), (22, -21, .4, 8, 1, 'duck'), (0, -31, .42, 0, 0, 'duckf'), (1, -119, .42, -5, 1, 'duck')): use(n, x + dx * k, y + dy * k, z * k, rot=r, flip=bool(f))
    c, d = SK['a']
    for sg in (-1, 1): s.path(f'M{f1(x+sg*24*k)} {f1(y-33*k)}Q{f1(x+sg*31*k)} {f1(y-10*k)} {f1(x+sg*9*k)} {f1(y-6*k)}', stroke=c if sg < 0 else mix(c, d, .45), sw=f1(10 * k)); s.circle(x + sg * 9 * k, y - 6 * k, 6.4 * k, c if sg < 0 else mix(c, d, .45))
for x, y, k, n, f, r in ((110, 1900, .74, 'duck', 1, 0), (936, 1948, .8, 'dcowboy', 1, 0), (846, 2142, 1.05, 'duck', 0, 0)): bob(x, y, k, n, bool(f), r)
collector(1180, 2104, 1.86)
for x, y, k, n, f, r in ((1010, 2066, .72, 'duckf', 0, 4), (1366, 2064, .86, 'duck', 1, 0), (1630, 2204, 2.1, 'dgrad', 0, 0)): bob(x, y, k, n, bool(f), r)

# ================================================================== the dry corner: blazing star, saw palmetto and a gopher tortoise
def blazing(x, y, h, lean, seed, k=1):
    """Dense blazing star: a tall spike of feathery purple flowers."""
    q = random.Random(seed); b = [(x, y), (x + lean * .1, y - h * .4), (x + lean * .5, y - h * .75), (x + lean, y - h)]
    s.path(band(b, 8 * k, 4 * k, 6), '#2c8a5a'); lf = ''
    for i in range(9): f = .04 + i * .042; (X, Y), _ = bez(b, f); sg = 1 if i % 2 else -1; L = (62 - i * 4) * k; lf += f'M{f1(X)} {f1(Y+4)}Q{f1(X+sg*L*.5)} {f1(Y-L*.5)} {f1(X+sg*L)} {f1(Y-L*.5)}Q{f1(X+sg*L*.45)} {f1(Y-L*.3)} {f1(X)} {f1(Y-4)}Z'
    s.path(lf, '#37a868'); n = int(h * .6 / (5.4 * k)); tone = {'#6a2bbd': '', '#8a45e0': '', '#a869f5': '', '#cf9dff': ''}; ks = list(tone)
    for i in range(n):                                                  # threads that curl out and up, dark at the back, pale at the tip side
        f = .38 + .6 * i / (n - 1); (X, Y), (vx, vy) = bez(b, f); r = k * 21 * (1 - .62 * (i / n) ** 1.7)
        for j in range(6):
            e = (j - 2.5) / 2.5 * q.uniform(.85, 1.1); L = r * q.uniform(.8, 1.12); ex, ey = X + e * L, Y - L * (.62 - .5 * abs(e)) ; w = 4.6 * k
            dx, dy = ex - X, ey - Y; mx, my = X + dx * .55 - dy * .16 * (1 if e < 0 else -1), Y + dy * .55 + abs(dx) * .16; z = math.hypot(dx, dy) or 1; nx, ny = -dy / z * w, dx / z * w
            tone[ks[min(3, max(0, int(1.4 - e * 1.1 + q.uniform(0, 1.5))))]] += f'M{f1(X)} {f1(Y+3)}Q{f1(mx+nx)} {f1(my+ny)} {f1(ex)} {f1(ey)}Q{f1(mx-nx)} {f1(my-ny)} {f1(X)} {f1(Y+3)}Z'
    for c, d in tone.items(): s.path(d, c)
def fan(x, y, r, a0, c1, c2, rib, spread=210, n=17):
    """A saw palmetto leaf: stiff split blades around one point."""
    lo = hi = rb = ''
    for i in range(n):
        q = i / (n - 1) - .5; a = math.radians(a0 + q * spread); L = r * (1 - .55 * q * q); w = r * .075; ex, ey = x + L * math.cos(a), y + L * math.sin(a); mx, my = x + L * .55 * math.cos(a), y + L * .55 * math.sin(a); nx, ny = -math.sin(a) * w, math.cos(a) * w
        lo += f'M{f1(x)} {f1(y)}L{f1(mx+nx)} {f1(my+ny)}L{f1(ex)} {f1(ey)}Z'; hi += f'M{f1(x)} {f1(y)}L{f1(mx-nx)} {f1(my-ny)}L{f1(ex)} {f1(ey)}Z'; rb += f'M{f1(x)} {f1(y)}L{f1(x+L*.7*math.cos(a))} {f1(y+L*.7*math.sin(a))}'
    s.path(lo, c1); s.path(hi, c2); s.path(rb, stroke=rib, sw=2.2); s.circle(x, y, r * .05, rib)
def tortoise(x, y, k):
    """Gopher tortoise: high domed shell, strong digging front legs. x, y = the ground under it."""
    S1, S2, S3 = '#a99a7c', '#7d6d63', '#cdbf9c'
    with s.at(x, y, k):
        s.path(ell(4, 0, 118, 12), '#a8735f', opacity=.55)
        s.path(sm([(34,-34),(28,-14),(26,-2,0),(56,-2,0),(58,-16),(62,-34)]), S2); s.path(sm([(-70,-34),(-78,-14),(-78,-2,0),(-48,-2,0),(-44,-18),(-40,-34)]), S2)      # far legs
        s.path(sm([(66,-36),(92,-46),(104,-66),(120,-84),(146,-86),(160,-72),(156,-56),(138,-48),(122,-36),(98,-18),(74,-16)]), S1); s.path(sm([(74,-16),(98,-18),(122,-36),(138,-48),(156,-56),(140,-58),(116,-50),(96,-34),(72,-28)]), S2)
        s.path(sm([(108,-72),(122,-84),(144,-85),(134,-78),(118,-72)]), S3); s.ellipse(141, -72, 4.8, 6, NIGHT); s.circle(142.4, -74.4, 1.9, '#ffffff'); s.path('M160 -66Q150 -58 137 -61', stroke='#5a463f', sw=3); s.ellipse(134, -62, 5, 3, '#e08a6a', opacity=.7)
        shell = sm([(-104,-26,0),(-98,-62),(-66,-100),(-14,-118),(38,-108),(76,-76),(92,-34),(94,-24,0),(40,-16),(-40,-16)]); cp = s.clip(f'<path d="{shell}"/>')
        s.path(shell, '#a86e3c'); s.raw(f'<g clip-path="{cp}">')
        for pts, cx_, cy_ in (([(-96,-40),(-74,-84),(-46,-96),(-40,-56),(-62,-36)], -62, -62), ([(-40,-100),(-6,-120),(24,-112),(20,-62),(-34,-56)], -6, -84), ([(28,-114),(70,-92),(84,-50),(54,-38),(26,-62)], 52, -74), ([(-54,-34),(-34,-52),(20,-56),(46,-34),(20,-22),(-30,-22)], -6, -38)):
            s.poly(pts, '#cf935a'); s.poly([(cx_ + (a_ - cx_) * .7, cy_ + (b_ - cy_) * .7) for a_, b_ in pts], '#e2af70'); s.poly([(cx_ + (a_ - cx_) * .38 - 2, cy_ + (b_ - cy_) * .38 - 2) for a_, b_ in pts], '#f3cf92')
        s.path(sm([(40,-116),(96,-70),(110,-10,0),(-60,-6,0),(20,-26),(66,-50)]), '#5f3530', opacity=.32); s.raw('</g>')
        s.path('M-108 -26Q-60 -12 0 -13T98 -24L94 -36Q50 -26 0 -25T-102 -38Z', '#8a5631'); s.path(''.join(f'M{x_} {y_}l{d_} 11' for x_, y_, d_ in ((-80,-32,-3),(-54,-28,-2),(-26,-26,-1),(4,-26,1),(34,-28,2),(64,-31,3))), stroke='#5f3530', sw=3); s.path('M-92 -60Q-74 -94 -40 -106', stroke='#ffe3ae', sw=6)
        s.path(sm([(52,-28),(50,-12),(62,0,0),(96,0,0),(98,-8),(84,-16),(82,-30)]), S1); s.path(sm([(74,-26),(72,-10),(80,0,0),(96,0,0),(98,-8),(84,-16),(82,-30)]), S2); s.path('M68 -1v-5M77 -1v-5M86 -1v-5', stroke='#f1e6c8', sw=3)
        s.path(sm([(-82,-28),(-90,-10),(-88,0,0),(-56,0,0),(-52,-12),(-52,-26)]), S1); s.path(sm([(-64,-24),(-66,-10),(-70,0,0),(-56,0,0),(-52,-12),(-52,-26)]), S2)
        use('duck', -10, -146, .72, flip=True, rot=-4)
def corner():
    s.path('M-4 2098Q60 2106 118 2150T236 2204H-4Z', '#f0c88a'); s.path('M-4 2122Q50 2126 96 2160T190 2204H-4Z', '#3f9a58')
    for x, y, h, l, sd, k in ((62, 2206, 262, 18, 3, 1.1), (18, 2206, 330, 4, 1, 1.25), (100, 2206, 196, 26, 5, .95)): blazing(x, y, h, l, sd, k)
    tortoise(212, 2176, 1.0)
    fan(2, 2150, 112, -64, '#0f5f57', '#167a62', '#3fa873', 190); fan(-10, 2196, 138, -40, '#157a62', '#2fae72', '#8fe07a', 200); fan(66, 2226, 96, -78, '#17805f', '#3cbc78', '#a4ec86', 180)
corner()
s.save('/home/user/sky-book/art/open-central-florida.svg')
