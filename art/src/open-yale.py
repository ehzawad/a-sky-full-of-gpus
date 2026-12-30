import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('yale')
s = Scene('open-yale', u.palette, w=1700, h=2200, title=u.name.replace('\n', ' ') + ' under its GPU sky',
          desc='Autumn dusk seen from the top of East Rock: a tall Gothic stone tower with a double crown and a mint green clock, a library like a floating box of pale marble panels, '
               'red and gold trees, the long cliffs of West Rock Ridge, sailboats on Long Island Sound, and Chip in a striped scarf sharing a pizza with a peregrine falcon under a sky of stars.')
# Viewpoint: the summit of East Rock, with the harbor to the south (left), West Rock Ridge to the west (right) and the campus in between.
# The order is true to the map; the sizes are storybook sizes (tower, library and lighthouse are drawn much larger than they look from up there).
# Everything below the sky uses its own dice, so the landscape stays the same when the counts change.
def rel(dx, dy): b = f1(dy); return f1(dx) + ('' if b[0] == '-' else ' ') + b          # a short way to write a step
def P(pts):
    """polygon path in short relative steps"""
    x, y = round(pts[0][0], 1), round(pts[0][1], 1); d = f'M{f1(x)} {f1(y)}l'; q = []
    for a, b in pts[1:]: a, b = round(a, 1), round(b, 1); q.append(rel(a - x, b - y)); x, y = a, b
    return d + ' '.join(q).replace(' -', '-') + 'Z'
def along(pts, v):
    """height of a line of points at x = v"""
    for (a, b), (c, e) in zip(pts, pts[1:]):
        if a <= v <= c: return b + (e - b) * (v - a) / ((c - a) or 1)
    return pts[0][1] if v < pts[0][0] else pts[-1][1]
def dots_(items): return ''.join(f'M{f1(x-r)} {f1(y)}a{f1(r)} {f1(r)} 0 1 1 {f1(2*r)} 0a{f1(r)} {f1(r)} 0 1 1 {f1(-2*r)} 0Z' for x, y, r in items)

# ------------------------------------------------------------------ sky, stars, title
HZ = 1402                                # horizon of the Sound
KEY = [(0, '#060a38'), (360, '#0b1a70'), (780, '#1130aa'), (1120, '#1a42c8'), (1236, '#2a50d6'), (1286, '#6a6be0'), (1330, '#c981cf'), (1368, '#ff9fae'), (1402, '#ffc79a'), (1450, '#ffe0a0'), (2210, '#ffe0a0')]
def at_y(y):
    for (a, p), (b, q) in zip(KEY, KEY[1:]):
        if y <= b: return mix(p, q, max(0, (y - a) / (b - a)))
    return KEY[-1][1]
TX, TY = 1180, 1772                      # foot of Harkness Tower
sk = [(0, 1240), (TX - 122, 1240), (TX - 120, 1056), (TX - 100, 1050), (TX - 98, 966), (TX - 74, 962), (TX - 72, 906), (TX + 66, 906), (TX + 68, 962), (TX + 92, 966), (TX + 94, 1056), (TX + 112, 1060), (TX + 114, 1240), (1700, 1240)]
s.opener(u.rank, u.name, u.counts, skyline=sk, sky=[at_y(k * 2204 / 64 - 2) for k in range(65)], avoid=[(50, 0, text_w(str(u.rank), 330, 900) + 72, 452)])   # keep the full text box of the big number clear

# ------------------------------------------------------------------ last light: flat evening clouds, all below the lowest star
def streak(x, y, w, h, col, seed):
    r = random.Random(seed); n = max(3, int(w / 90)); top = [(x - w / 2 + w * k / n, y - h * (.35 + .65 * math.sin(math.pi * k / n)) * r.uniform(.7, 1)) for k in range(1, n)]
    d = f'M{f1(x-w/2)} {f1(y)}'; px, py = x - w / 2, y
    for a, b in top + [(x + w / 2, y)]: d += f'Q{f1((px+a)/2)} {f1(min(py,b)-h*.22)} {f1(a)} {f1(b)}'; px, py = a, b
    s.path(d + f'Q{f1(x)} {f1(y+h*.5)} {f1(x-w/2)} {f1(y)}Z', col)
for a in ((250, 1292, 470, 22, '#8c7bea', 1), (820, 1304, 420, 18, '#9a7ee6', 2), (1530, 1286, 420, 20, '#8c7bea', 3), (560, 1338, 640, 24, '#ff9ebd', 4), (1010, 1352, 420, 18, '#ffa9b4', 9), (120, 1352, 360, 16, '#ffb1ae', 5), (1360, 1330, 380, 18, '#f796c0', 6), (690, 1380, 560, 14, '#ffd0a6', 7), (230, 1385, 380, 10, '#ffd6ab', 8)): streak(*a)

# ------------------------------------------------------------------ Long Island Sound, seen to the south
R = random.Random(41)
s.path(f'M-5 {HZ+2}V1394Q60 1386 140 1391T330 1388T520 1393T700 1396L760 {HZ+2}Z', '#b184d2')                # Long Island, low on the horizon
s.path(f'M640 {HZ+2}Q700 1380 780 1384T900 1368T1010 1374V{HZ+2}Z', '#8f6fd0')
s.rect(-2, HZ, 1180, 260, s.grad('#ffd0a2', '#c79be0', '#5f7fea', '#2f5fdc', '#1f49c0'))
w1, w2 = '', ''
for k in range(70):
    yy = HZ + 7 + 190 * (k / 70) ** 1.25; ww = R.uniform(18, 46) + (yy - HZ) * .42; xx = R.uniform(-20, 1010); h = 2.4 + (yy - HZ) * .018
    d = f'M{f1(xx)} {f1(yy)}h{f1(ww)}a{f1(h/2)} {f1(h/2)} 0 0 1 0 {f1(h)}h{f1(-ww)}a{f1(h/2)} {f1(h/2)} 0 0 1 0 {f1(-h)}Z'
    if abs(xx + ww / 2 - 610) < 90 + (yy - HZ) * .7: w1 += d
    else: w2 += d
s.path(w1, '#ffe3b4', opacity=.85); s.path(w2, '#a9c4ff', opacity=.6)
def boat(x, y, h, jib='#ffb3a0', stripe='#ff5d5d', lean=-5):
    """small sloop: reflection, mainsail, jib, hull. x,y = waterline"""
    s.path(''.join(f'M{f1(x+h*a)} {f1(y+h*b)}h{f1(h*c)}' for a, b, c in ((-.30, .13, .56), (-.16, .20, .42), (-.10, .27, .22), (.0, .34, .16))), stroke='#ffffff', sw=max(1.6, round(h * .035, 1)), opacity=.55)
    with s.at(x, y, round(h / 100, 3), lean):
        s.path('M3 -16V-104Q44 -60 50 -16Z', '#ffffff'); s.path('M27 -16Q34 -54 3 -104Q44 -60 50 -16Z', '#cfd3fa'); s.path('M-4 -18V-92Q-18 -48 -38 -18Z', jib); s.line(0, -6, 0, -106, '#4a2f3a', 4)
        s.path('M-42 -12H46Q39 8 22 8H-24Q-38 8 -42 -12Z', '#ffffff'); s.path('M-41 -6H44L41 1H-38Z', stripe)
for a in ((392, 1424, 34, '#ffd3c2'), (598, 1431, 30, '#c9d6ff', '#3a5bd8'), (766, 1440, 40), (318, 1462, 58), (512, 1486, 76, '#ffcf4a', '#1fb79a'), (690, 1494, 56, '#ffb3a0', '#3a5bd8')): boat(*a)
s.path(f'M150 {HZ}Q420 {HZ-11} 700 {HZ-1}Q420 {HZ+9} 150 {HZ}ZM-40 {HZ+15}Q180 {HZ+5} 420 {HZ+14}Q180 {HZ+23} -40 {HZ+15}ZM560 {HZ+17}Q760 {HZ+8} 960 {HZ+13}Q760 {HZ+24} 560 {HZ+17}Z', '#ffe9d6', opacity=.42)   # soft sea haze
# Five Mile Point Light at the mouth of the harbor
s.path('M-5 1480V1446Q30 1432 74 1438T150 1444T214 1456Q250 1464 268 1474Q200 1488 120 1484Z', '#7a3f73'); s.path('M-5 1450Q40 1436 80 1440T160 1448T226 1460Q180 1462 120 1456T-5 1462Z', '#e8794a')
s.path('M196 1468l14 -9l20 2l12 9l16 1l8 6q-34 8 -70 5Z', '#5b2f66'); s.path('M196 1468l14 -9l20 2l-10 8l-16 6Z', '#b9606a')
for a, b, r_, q in ((22, 1430, 20, '#c8394f'), (52, 1436, 15, '#f08a3e'), (176, 1443, 11, '#e2543f')): s.circle(a, b, r_, q); s.path(f'M{a} {b-r_}a{r_} {r_} 0 0 1 0 {2*r_}a{r_*1.5} {r_*1.5} 0 0 0 0 {-2*r_}Z', darken(q, .3))
s.path('M128 1448V1428L143 1418L158 1428V1448Z', '#fff0cc'); s.path('M143 1418L158 1428V1448H147Z', '#c98a7a'); s.path('M124 1430L143 1416L162 1430L158 1433L143 1422L128 1433Z', '#3b2f7a')
s.path('M88 1448L95 1350H115L122 1448Z', '#ffffff'); s.path('M108 1350H115L122 1448H109Z', '#b9a4dc'); s.path('M90 1350H120V1344H90Z', '#2b2150'); s.rect(97, 1329, 16, 16, '#ffe27a'); s.rect(103.5, 1329, 3, 16, '#2b2150'); s.path('M94 1330Q97 1318 105 1315Q113 1318 116 1330Z', '#2b2150'); s.circle(105, 1314, 2.6, '#2b2150'); s.rect(101, 1432, 8, 16, '#4a3a86', r=3)
def gull(x, y, w, flip=False, tilt=0):
    """herring gull in flight; w = wingspan"""
    with s.at(x, y, round(w / 120, 3), tilt, flip):
        s.path('M2 -2Q14 -34 52 -44Q46 -24 16 6Z', '#a9b8ee'); s.path('M52 -44Q42 -42 34 -36L39 -26Q47 -34 52 -44Z', '#2b2150')
        s.path('M-30 4Q-20 -6 -6 -5Q14 -4 30 2L44 0L36 10Q14 18 -8 13Q-22 11 -30 4Z', '#ffffff'); s.path('M-8 13Q14 18 36 10L30 6Q10 12 -8 13Z', '#c4cdf5')
        s.path('M-4 0Q-20 -32 -66 -34Q-46 -12 -8 9Q4 10 8 2Z', '#e4e9ff'); s.path('M-66 -34Q-50 -34 -40 -29L-44 -18Q-58 -26 -66 -34Z', '#2b2150'); s.path('M-31 3L-42 7L-30 9Z', '#ffab2e'); s.circle(-24, 2, 2.1, NIGHT)
for a in ((408, 1298, 78, False, -6), (268, 1338, 50, True, 4), (640, 1322, 58, False, 8), (842, 1392, 46, True, -4)): gull(*a)

# ------------------------------------------------------------------ West Rock Ridge, a long wall of traprock, to the west
RT = [(690, 1496), (770, 1472), (840, 1446), (900, 1424), (946, 1408), (978, 1392), (996, 1358), (1016, 1342), (1060, 1334), (1120, 1322), (1200, 1326), (1290, 1312), (1372, 1318), (1450, 1300), (1530, 1306), (1620, 1290), (1712, 1296)]
def rt(x):
    for (a, b), (c, d) in zip(RT, RT[1:]):
        if a <= x <= c: t = (x - a) / (c - a); t = t * t * (3 - 2 * t); return b + (d - b) * t
    return RT[-1][1]
s.path('M600 1546L' + 'L'.join(f'{x} {f1(rt(x))}' for x in range(692, 1713, 13)) + 'V1700H600Z', '#8d3157')
g = random.Random(21); X = 986; TONE = ['#ec8c66', '#d9705a', '#bd5659', '#953f5e', '#6f2f5b']; rock = {c: '' for c in TONE}; joint = ''
while X < 1720:                                        # each rock mass: a few squared columns, bright on the left, dark on the right
    far = (X - 986) / 720; seq = g.choice([(1, 0, 0, 2, 4), (0, 1, 0, 2, 3, 4), (1, 0, 2, 3), (0, 0, 1, 2, 4), (2, 0, 1, 3, 4)]); lift = g.uniform(0, 9)
    for q in seq:
        w = g.uniform(8, 15) + 11 * far; top = rt(min(1712, X + w / 2)) + 8 + lift + g.choice([0, 0, 4, 9, 15]); H = 74 + 70 * far; sl = g.uniform(-5, 6)
        rock[TONE[q]] += P([(X, top + max(0, sl)), (X + w * .45, top + g.uniform(-3, 2)), (X + w + .6, top + max(0, -sl)), (X + w + .6, top + H), (X, top + H)])
        if w > 15: joint += f'M{f1(X+w*.5)} {f1(top+g.uniform(6, 18))}h1.8V{f1(top+H*g.uniform(.5, .8))}h-1.2Z'
        for _ in range(g.choice([0, 1, 1, 2])): y0 = top + H * g.uniform(.16, .72); joint += f'M{f1(X)} {f1(y0)}l{f1(w*g.uniform(.45, 1))} {f1(g.uniform(-3, 1))}v2.6L{f1(X)} {f1(y0+2.6)}Z'
        X += w
for c in TONE: s.path(rock[c], c)
s.path(joint, '#6d2a56')
def slope(k, amp, n, seed):
    """a rubble slope along the foot of the cliff"""
    r = random.Random(seed); q = [(960, 1424)] + [(990 + 740 * j / n, rt(min(1712, 990 + 740 * j / n)) + (34 + 74 * j / n) * k + r.uniform(-amp, amp) * (.5 + j / n)) for j in range(n + 1)]; d = f'M960 1700L960 1424'
    for (a, b), (c, e) in zip(q, q[1:]): d += f'C{f1((a+c)/2)} {f1(b)} {f1((a+c)/2)} {f1(e)} {f1(c)} {f1(e)}'
    return d + 'V1700Z'
s.path(slope(1.0, 13, 11, 3), '#b9505c'); s.path(slope(1.22, 11, 9, 5), '#93375a')
g = random.Random(8); A, B_, C = [], [], []
for k in range(118):
    x = 984 + 6.3 * k + g.uniform(-3, 3); q = (x, rt(min(1712, x)) + g.uniform(-1, 9), g.uniform(5, 10) + 4 * (x - 984) / 720); (A if k % 3 == 0 else B_ if k % 3 == 1 else C).append(q)
s.path(dots_(A), '#6a2560'); s.path(dots_(B_), '#a63257'); s.path(dots_([(a - 1.5, b - 1, r_ * .8) for a, b, r_ in C]), '#d9584f')
for x, h in ((1022, 24), (1318, 30), (1336, 22), (1492, 34), (1512, 26), (1668, 32)): s.path(P([(x - h * .3, rt(x) + 8), (x, rt(x) - h), (x + h * .3, rt(x) + 8)]), '#3f2a70')

# ------------------------------------------------------------------ autumn trees: planned first, so that leaves nobody can see are left out
GOLD, AMBER, ORANGE, CORAL, SCARLET, CRIMSON, PLUM, OLIVE = ('#ffc638', '#ee8f2c', '#ffe688'), ('#ffa032', '#df6a2d', '#ffcb62'), ('#ff7d3d', '#d64a3e', '#ffad60'), ('#fb5b50', '#c32e53', '#ff9670'), ('#e43b4b', '#a31c50', '#ff775c'), ('#b92a54', '#7a1a50', '#e6555d'), ('#8a2a64', '#541a56', '#ba4a70'), ('#c3bb40', '#7f8d3a', '#e8e06a')
T = random.Random(77); TOPS, COVER = [], []
def cols(x):
    """gold by the water, orange in the middle, scarlet under the cliffs"""
    v = x / 1700 + T.uniform(-.24, .24); return T.choice([GOLD, AMBER, OLIVE] if v < .16 else [GOLD, AMBER, ORANGE] if v < .36 else [AMBER, ORANGE, CORAL] if v < .58 else [ORANGE, CORAL, SCARLET] if v < .8 else [CORAL, SCARLET, CRIMSON])
def plant(pts, r0, r1, step, haze=0, pal=None):
    """plan a row of treetops along a line, back to front; returns their numbers"""
    L = []; x = pts[0][0]; row = []
    while x < pts[-1][0]: r = T.uniform(r0, r1); L.append((along(pts, x) + T.uniform(-.25, .35) * r, x, r)); x += r * step * T.uniform(.8, 1.2)
    for y, x, r in sorted(L): row.append(len(TOPS)); TOPS.append((x, y, r, (pal or cols)(x), haze))
    return row
def one(*a): TOPS.append((*a, 0)); return [len(TOPS) - 1]
def screen(f): COVER.append((len(TOPS), f))            # something drawn after the trees planned so far, in front of them
def unseen(px, py, i): return py > 2204 or any(((px - x) / (r * .87)) ** 2 + ((py - y) / (r * .73)) ** 2 < 1 for x, y, r, _, _ in TOPS[i+1:]) or any(i < o and f(px, py) for o, f in COVER)
def grow(row):
    """draw planned treetops: scalloped shape, shaded lower right, lit upper left, loose leaves"""
    for i in row:
        x, y, r, c, haze = TOPS[i]; sq = .84; ring = [(x + r * f * math.cos(a), y + r * sq * f * math.sin(a)) for f in (.35, .72, 1) for a in [math.pi * k / 8 for k in range(16)]]
        if all(unseen(px, py, i) for px, py in ring): continue
        g = random.Random(1000 + i); base, dark, light = [mix(q, '#ffb0ab', haze) for q in c] if haze else c; n = 7 if r < 27 else 9 if r < 42 else 11 if r < 80 else 14; a0 = g.uniform(0, 360 / n); u_ = 1 if r > 40 else 2
        Q = lambda v: round(v * u_) / u_
        pt = []
        for k in range(n): a = a0 + 360 * k / n + g.uniform(-8, 8); f = g.uniform(.91, 1.05); pt.append((Q(x + r * f * math.cos(math.radians(a))), Q(y + r * sq * f * math.sin(math.radians(a))), a % 360))
        def arcs(pts, sw):
            o = ''
            for a, b in zip(pts, pts[1:]): q = math.hypot(b[0] - a[0], b[1] - a[1]) * .57; q = f'{q:.0f}' if q > 5 else f1(q); o += f'a{q} {q} 0 0 {sw} {rel(b[0]-a[0], b[1]-a[1])}'
            return o
        def inner(a1, a2, m, f): return [(Q(x + r * f * w * math.cos(b)), Q(y + r * sq * f * w * math.sin(b))) for w, b in [(g.uniform(.92, 1.08), math.radians(a1 + (a2 - a1) * k / (m - 1))) for k in range(m)]]
        s.path(f'M{f1(pt[0][0])} {f1(pt[0][1])}' + arcs(pt + [pt[0]], 1) + 'Z', base)
        lo = sorted([p for p in pt if (p[2] + 38) % 360 < 205], key=lambda p: (p[2] + 38) % 360); inn = inner(lo[-1][2] - 6, lo[0][2] + 6 - (360 if lo[0][2] > 200 else 0), max(4, len(lo)), .56)
        if not all(unseen(p[0], p[1], i) for p in lo + inn): s.path(f'M{f1(lo[0][0])} {f1(lo[0][1])}' + arcs(lo, 1) + arcs([lo[-1]] + inn + [lo[0]], 0) + 'Z', dark)
        if r > 21:
            hi = inner(186, 294, 4 if r < 60 else 5, .81); back = inner(262, 214, 2 if r < 60 else 3, .52) if r > 40 else []
            if not all(unseen(a, b, i) for a, b in hi): s.path(f'M{f1(hi[0][0])} {f1(hi[0][1])}' + arcs(hi, 1) + (arcs([hi[-1]] + back + [hi[0]], 1) if back else f'Q{f1(x-r*.32)} {f1(y-r*sq*.60)} {f1(hi[0][0])} {f1(hi[0][1])}') + 'Z', light)
        if r > 34:
            for col, k0, a1, a2, f0, f2 in ((light, int(r / 8), 120, 345, .08, .56), (mix(dark, '#2a0f4a', .35), int(r / 10), -30, 140, .62, .92), (base, int(r / 13), -20, 130, .66, .9)):
                d = ''
                for _ in range(k0):
                    a, f, q, v = math.radians(g.uniform(a1, a2)), g.uniform(f0, f2), r * g.uniform(.050, .085) + 1.5, g.uniform(-.7, .7); px, py = x + r * f * math.cos(a), y + r * sq * f * math.sin(a); dx, dy = q * math.cos(v), q * math.sin(v)
                    if not unseen(px, py, i): d += f'M{px-dx:.0f} {py-dy:.0f}q{rel(dx+dy*.8, dy-dx*.8)} {rel(2*dx, 2*dy)}q{rel(-dx-dy*.8, -dy+dx*.8)} {rel(-2*dx, -2*dy)}Z'
                if d: s.path(d, col)
LT = [(-10, 2050), (96, 2040), (214, 2048), (340, 2036), (478, 2044), (620, 2036), (764, 2046), (880, 2038), (950, 2060), (992, 2104), (1024, 2210)]      # far edge of the ledge, left and right
BT = [(1070, 2110), (1078, 2040), (1092, 2002), (1150, 1984), (1236, 1990), (1330, 1976), (1452, 1984), (1560, 1968), (1712, 1976)]
t1 = plant([(746, 1482), (850, 1452), (950, 1424)], 16, 22, 1.2, .22) + plant([(960, 1438), (1140, 1428), (1300, 1420), (1500, 1418), (1730, 1412)], 19, 27, 1.25, .30)
t2 = plant([(-20, 1566), (180, 1562), (400, 1548), (600, 1534), (760, 1514), (900, 1482), (1000, 1462), (1140, 1452), (1300, 1446), (1500, 1448), (1730, 1446)], 23, 33, 1.25, .24)
t3 = plant([(-20, 1604), (300, 1596), (560, 1580), (760, 1556), (900, 1528), (1080, 1506), (1300, 1492), (1730, 1488)], 29, 39, 1.18, .10)
t4 = plant([(900, 1566), (1080, 1560)], 30, 40, 1.1, .04) + plant([(1290, 1546), (1730, 1536)], 34, 46, 1.1) + plant([(1290, 1600), (1730, 1590)], 34, 44, 1.1) + one(1330, 1634, 38, SCARLET)
screen(lambda x, y: TX - 100 < x < TX + 94 and y > 920 or 880 < x < 1070 and y > 1656 or 1290 < x < 1700 and y > 1652)                                   # tower and colleges
t5 = plant([(-20, 1662), (300, 1650), (560, 1622), (900, 1600)], 36, 48, 1.05)
screen(lambda x, y: 536 < x < 912 and 1572 < y < 1700)                                                                                                    # Beinecke
t6 = plant([(-20, 1728), (260, 1722), (430, 1730)], 48, 62, 1.0) + one(562, 1706, 50, ORANGE) + one(600, 1762, 42, SCARLET)
t7 = one(1030, 1716, 31, ORANGE) + one(966, 1706, 40, CORAL) + one(1022, 1764, 36, SCARLET) + one(958, 1764, 37, GOLD) + one(1002, 1816, 42, AMBER) + one(562, 1806, 46, CRIMSON) + one(716, 1838, 40, CORAL) + one(850, 1842, 34, ORANGE) + one(962, 1838, 46, ORANGE) + one(1398, 1838, 38, AMBER) + one(1630, 1822, 46, GOLD) + one(1702, 1808, 44, ORANGE)
t8 = plant([(-20, 1826), (200, 1822), (420, 1822), (640, 1850), (860, 1866), (1010, 1880), (1180, 1884), (1420, 1886), (1720, 1870)], 56, 72, 1.08, 0, lambda x: T.choice([ORANGE, CORAL, AMBER] if x < 520 else [CORAL, SCARLET, ORANGE] if x < 1100 else [SCARLET, ORANGE, CORAL]))
t9 = plant([(-20, 1932), (260, 1922), (520, 1936), (820, 1950), (1060, 1962), (1300, 1960), (1720, 1950)], 82, 104, 1.0, 0, lambda x: T.choice([SCARLET, CRIMSON] if x < 600 else [CRIMSON, PLUM, CRIMSON] if x < 960 else [SCARLET, CRIMSON, CORAL] if x < 1240 else [CRIMSON, SCARLET, CRIMSON]))
t10 = plant([(-20, 2052), (400, 2044), (860, 2064), (1080, 2096)], 90, 110, 1.0, 0, lambda x: T.choice([CRIMSON, PLUM]))
screen(lambda x, y: x < 1016 and y > along(LT, x) + 3 or x > 1078 and y > along(BT, x) + 3)                                                                # the ledge
screen(lambda x, y: 250 < x < 520 and 1712 < y < 1990)                                                                                                    # Chip

# the far shore: small houses and hazy treetops
def house(x, y, w, wall, roof):
    s.rect(x - w / 2, y - w * .62, w, w * .7, wall); s.rect(x + w * .18, y - w * .62, w * .32, w * .7, darken(wall, .25)); s.rect(x + w * .2, y - w * 1.2, w * .12, w * .3, darken(wall, .2)); s.path(P([(x - w * .62, y - w * .58), (x - w * .34, y - w * 1.04), (x + w * .34, y - w * 1.04), (x + w * .62, y - w * .58)]), roof); s.rect(x - w * .32, y - w * .44, w * .17, w * .24, '#ffd95e'); s.rect(x - w * .04, y - w * .44, w * .17, w * .24, '#ffd95e')
s.path('M-5 1556Q200 1548 420 1536T760 1500T930 1452L1000 1440V1720H-5Z', '#7b2f68'); s.path('M-5 1556Q200 1548 420 1536T760 1500T930 1452L936 1458Q850 1492 760 1508T420 1544T-5 1564Z', '#ffcf9a')
grow(t1); grow(t2)
for a in ((62, 1586, 34, '#fff0d4', '#4a5cc4'), (164, 1580, 28, '#ffb48f', '#7b3f9a'), (262, 1578, 36, '#dfe8ff', '#c23a55'), (330, 1554, 28, '#ffe6a8', '#4a5cc4'), (490, 1556, 32, '#ffffff', '#3b4aa8'), (560, 1546, 26, '#ffc9a0', '#7b3f9a')): house(*a)
grow(t3)
for a in ((214, 1620, 40, '#ffe6bd', '#3f4fb5'), (102, 1634, 40, '#ffffff', '#c23a55')): house(*a)

# ------------------------------------------------------------------ Harkness Tower
S0, S1, S2, S3, S4, OP = '#fff1cf', '#fbd397', '#e2a669', '#b26f5e', '#81465e', '#241a62'
def lan(x, yb, w, h):
    """pointed Gothic opening, as a path"""
    a = min(w * 1.05, h * .55); ys = yb - h + a
    return f'M{f1(x-w/2)} {f1(yb)}V{f1(ys)}q0 {f1(-a*.62)} {f1(w/2)} {f1(-a)}q{f1(w/2)} {f1(a*.38)} {f1(w/2)} {f1(a)}V{f1(yb)}Z'
def pin(x, yb, w, hs, sp, c1=S1, c2=S3):
    """Gothic pinnacle: shaft, little gable, spire with crockets"""
    t = yb - hs; s.rect(x - w / 2, t, w, hs, c1); s.rect(x + w * .08, t, w * .42, hs, c2)
    s.path(P([(x - w * .72, t + w * .25), (x, t - w * 1.0), (x + w * .72, t + w * .25)]), c1); s.path(P([(x, t - w), (x + w * .72, t + w * .25), (x + w * .1, t + w * .25)]), c2)
    s.path(P([(x - w * .52, t - w * .3), (x - .8, t - sp), (x + .8, t - sp), (x + w * .52, t - w * .3)]), c1); s.path(P([(x, t - sp), (x + .8, t - sp), (x + w * .52, t - w * .3), (x + w * .06, t - w * .3)]), c2)
    d = ''
    for k in (.30, .52, .72):
        y = t - sp * k; q = w * .52 * (1 - k) + .4
        for sg in (-1, 1): d += f'M{f1(x+sg*(q-.6))} {f1(y+3)}l{f1(sg*3)} -3.4l{f1(-sg*3.4)} -1.6Z'
    s.path(d, c1); s.circle(x, t - sp - 1, 2.5, c1)
def patch(boxes, col, n, seed, wmin=7, wmax=17, h=5.5):
    """a few odd-coloured stones, as in the real seam-faced granite"""
    r = random.Random(seed); d = ''
    for _ in range(n):
        x0, y0, x1, y1 = r.choice(boxes); w = min(r.uniform(wmin, wmax), x1 - x0); a = r.uniform(x0, x1 - w); b = y0 + int(r.uniform(0, max(1, (y1 - y0) / 8))) * 8; d += f'M{f1(a)} {f1(b)}h{f1(w)}v{h}h{f1(-w)}Z'
    s.path(d, col)

def tower(x, y):
    with s.at(x, y):
        ST = [(0, -240, -114, 46, 106), (-240, -392, -107, 42, 100), (-392, -604, -99, 38, 93)]
        for yb, yt, L, M, E in ST:
            s.rect(L + 1, yt - 1, E - L - 2, yb - yt + 1, S3); s.rect(L, yt, M - L, yb - yt, S1); s.rect(M, yt, E - M, yb - yt, S3)          # solid backing, so no hairline gaps in print
            s.rect(-74, yt, 82, yb - yt, S2); s.rect(-74, yt, 7, yb - yt, mix(S2, S3, .7)); s.rect(8, yt, 4, yb - yt, S0); s.rect(M + 14, yt, E - M - 27, yb - yt, S4)
            s.rect(M + 1.5, yt, 5, yb - yt, mix(S3, S1, .35)); s.rect(L, yt, 4, yb - yt, S0)
        patch([(-108, -390, -76, 0), (14, -390, 40, 0), (-97, -600, -76, -396), (13, -600, 36, -396)], S0, 62, 2); patch([(-108, -390, -76, 0), (14, -390, 40, 0), (-97, -600, -76, -396)], S2, 54, 3); patch([(-66, -238, 6, 0), (-66, -258, 6, -240), (-66, -606, 6, -590)], S1, 44, 4); patch([(56, -600, 80, 0), (46, -600, 54, 0), (82, -600, 92, 0)], '#c4826a', 40, 5, 5, 11); patch([(-66, -238, 6, 0)], '#cf8c58', 22, 6)
        # set-offs where the buttresses step in
        for yy, L, l2, M, m2, E, e2 in ((-240, -114, -107, 46, 42, 106, 100), (-392, -107, -99, 42, 38, 100, 93)):
            s.path(P([(L - 2, yy + 6), (l2, yy - 8), (-74, yy - 8), (-72, yy + 6)]), S0); s.path(P([(6, yy + 6), (8, yy - 8), (m2, yy - 8), (M + 2, yy + 6)]), S0); s.path(P([(M + 2, yy + 6), (m2, yy - 8), (e2, yy - 8), (E + 2, yy + 6)]), '#d09a7e')
        # lower shaft: string course, twin lancets, gabled buttress caps
        s.rect(-74, -142, 82, 5, S0); s.rect(-74, -137, 82, 3, S3)
        s.path(lan(-43, -160, 14, 58) + lan(-23, -160, 14, 58), S1); s.path(lan(-43, -162, 9, 50) + lan(-23, -162, 9, 50), OP)
        for a, b in ((-92, S0), (26, S0)): s.path(P([(a - 19, -118), (a, -166), (a + 19, -118)]), b); s.path(P([(a, -166), (a + 19, -118), (a + 4, -118)]), S2); s.path(P([(a - 12, -120), (a, -150), (a + 12, -120)]), S1)
        s.path(lan(-33, 0, 62, 122), S0); s.path(lan(-33, 0, 52, 114), '#ffcf5a'); s.path('M-46 0V-84M-33 0V-108M-20 0V-84M-58 -40H-8', stroke=S2, sw=3.4)
        s.path(lan(67, -162, 12, 50), OP)
        # louvred windows and their two small stone balconies
        for a in (-54, -12):
            s.path(lan(a, -298, 30, 82), S0); s.path(lan(a, -298, 23, 75), OP); s.path(''.join(f'M{f1(a-11)} {f1(-305-k*8.6)}h22l-2 3.4h-18Z' for k in range(6)), '#d59a6a')
            s.path(lan(a, -270, 17, 24), OP); s.path(P([(a - 15, -278), (a + 15, -278), (a + 15, -262), (a + 7, -250), (a - 7, -250), (a - 15, -262)]), S0); s.path(P([(a + 5, -278), (a + 15, -278), (a + 15, -262), (a + 7, -250), (a + 3, -250)]), S2); s.path(f'M{a-15} -272H{a+15}', stroke=S3, sw=1.6)
        for a in (61, 77): s.path(lan(a, -298, 11, 74), OP); s.path(''.join(f'M{f1(a-5)} {f1(-305-k*8.6)}h10v3h-10Z' for k in range(6)), '#9a5c62')
        # belfry: two tall openings, golden bells, tracery
        for a, w in ((-54.5, 35), (-11.5, 35)):
            s.path(lan(a, -412, w + 6, 184), S0); s.path(lan(a, -412, w, 178), OP)
        for a, b, q in ((-63, -424, 9), (-47, -424, 9), (-20, -424, 9), (-3, -424, 9), (-55, -447, 7), (-11, -447, 7)): s.path(f'M{a-q} {b}Q{a-q*.62} {b-q*.4} {a-q*.56} {b-q*1.2}Q{a} {b-q*2.3} {a+q*.56} {b-q*1.2}Q{a+q*.62} {b-q*.4} {a+q} {b}Z', '#ffc93f'); s.path(f'M{a+1} {f1(b-q*1.75)}Q{a+q*.5} {f1(b-q*1.5)} {a+q*.56} {f1(b-q*1.2)}Q{a+q*.62} {f1(b-q*.4)} {a+q} {b}H{a+q*.3}Z', '#d98a2b')
        s.path('M-54.5 -412V-556M-11.5 -412V-556', stroke=S2, sw=3.6); s.path('M-72 -462H-37M-29 -462H6', stroke=S2, sw=4)
        for a in (-54.5, -11.5): s.path(f'M{a-17} -545Q{a-9} -572 {a} -556Q{a+9} -572 {a+17} -545', stroke=S1, sw=3.6); s.circle(a, -571, 5.4, 'none', stroke=S1, sw=3)
        for a in (-54.5, -11.5): s.path(f'M{a-21} -560Q{a-14} -590 {a} -612Q{a+14} -590 {a+21} -560L{a+17} -560Q{a+10} -584 {a} -598Q{a-10} -584 {a-17} -560Z', S0)
        s.rect(-37, -604, 8, 192, S1); s.rect(-31, -604, 3, 192, S2)
        for a, w in ((57, 13), (76, 11)): s.path(lan(a, -412, w, 174), '#3a2160'); s.path(f'M{a} -412V-560M{a-w/2} -462H{a+w/2}', stroke='#94545e', sw=2.4)
        # figures under little canopies on the buttresses
        for a, c in ((-86.5, S0), (24, S0)):
            s.path(lan(a, -470, 15, 66), S3); s.path(f'M{a-5} -470Q{a-6} -500 {a} -508Q{a+6} -500 {a+5} -470Z', c); s.circle(a, -512, 4.4, c); s.rect(a - 9, -470, 18, 5, S0); s.path(P([(a - 9, -532), (a, -556), (a + 9, -532)]), S0)
        # balustrade
        s.rect(-76, -414, 86, 20, S1); s.path(''.join(f'M{f1(-71+k*6.6)} -397v-10a1.9 1.9 0 0 1 3.8 0v10Z' for k in range(12)), OP); s.rect(-78, -416, 90, 4, S0); s.rect(-76, -396, 86, 4, S2); s.rect(52, -414, 30, 18, '#a2625f')
        # the clock: an open copper ring, gone green, hung in front of both openings
        cx, cy, q = -33, -500, 39
        s.circle(cx + 3.5, cy + 5, q, 'none', stroke='#140d3e', sw=6, opacity=.45)
        s.circle(cx, cy, q, 'none', stroke='#63f0cf', sw=5); s.circle(cx, cy, q * .60, 'none', stroke='#63f0cf', sw=3); d = ''
        for k in range(12):
            a = math.radians(30 * k); d += f'M{f1(cx+math.sin(a)*q*.64)} {f1(cy-math.cos(a)*q*.64)}L{f1(cx+math.sin(a)*q*.95)} {f1(cy-math.cos(a)*q*.95)}'
        s.path(d, stroke='#a8ffe9', sw=4.4, cap='butt'); s.path(f'M{cx} {cy-q*.6}V{cy+q*.6}M{cx-q*.6} {cy}H{cx+q*.6}', stroke='#2fbfa2', sw=1.8)
        s.line(cx, cy, cx - 11, cy + 13, '#ffffff', 4.6); s.line(cx, cy, cx + 21, cy - 15, '#ffffff', 3.4); s.circle(cx, cy, 4, '#ffffff')
        s.raw('<ellipse cx="67" cy="-500" rx="17" ry="36" fill="none" stroke="#3fbfa8" stroke-width="4"/><ellipse cx="67" cy="-500" rx="9.5" ry="21" fill="none" stroke="#3fbfa8" stroke-width="2.2"/>')
        # cornice under the crown
        s.rect(-102, -612, 143, 9, S0); s.rect(41, -612, 55, 9, '#c4826a')
        # lower crown: eight-sided lantern with corner pinnacles and flying buttresses
        F = [(-79, -50, S0), (-50, 6, S1), (6, 57, S3), (57, 73, S4)]; s.rect(-78, -741, 150, 131, S3)
        for a, b, c in F: s.rect(a, -742, b - a, 132, c)
        for a, w, c in ((-64, 13, '#ffcf5a'), (-22, 34, '#ffcf5a'), (31, 26, '#f0a23f'), (65, 7, '#c9713e')): s.path(lan(a, -628, w, 102), c)
        s.path('M-64 -628V-710M-22 -628V-716M-31 -628V-704M-13 -628V-704M31 -628V-712M-39 -668H-5M18 -668H44', stroke=S3, sw=2.8); s.path('M-37 -702Q-29 -718 -22 -704Q-15 -718 -7 -702', stroke=S1, sw=3); s.path('M20 -702Q26 -714 31 -704Q36 -714 42 -702', stroke='#c4826a', sw=2.6)
        for a, w, c in ((-22, 42, S0), (31, 32, '#c4826a')): s.path(f'M{a-w/2} -700Q{a-w*.3} -728 {a} -742Q{a+w*.3} -728 {a+w/2} -700', stroke=c, sw=3.6)
        s.path('M-96 -640Q-82 -668 -74 -690L-70 -684Q-76 -660 -88 -634Z', S0); s.path('M90 -640Q80 -664 70 -688L66 -682Q74 -658 84 -634Z', S4)
        s.rect(-94, -628, 134, 18, S1); s.path(''.join(f'M{f1(-88+k*8.2)} -612v-9a2.4 2.4 0 0 1 4.8 0v9Z' for k in range(16)), S4); s.rect(-96, -630, 138, 4, S0); s.rect(40, -628, 50, 18, S3); s.rect(40, -630, 52, 4, '#c4826a')
        for a, sp in ((-79, 44), (72, 42)): pin(a, -628, 11, 126, sp, S0 if a < 0 else '#c4826a', S3 if a < 0 else S4)
        # upper crown
        s.rect(-84, -749, 160, 8, S0); s.rect(8, -749, 68, 8, '#c4826a')
        F = [(-54, -34, S0), (-34, 4, S1), (4, 37, S3), (37, 48, S4)]; s.rect(-53, -811, 100, 63, S3)
        for a, b, c in F: s.rect(a, -812, b - a, 64, c)
        for a, w, c in ((-44, 9, '#ffd86a'), (-24, 10, '#ffd86a'), (-8, 10, '#ffd86a'), (13, 8, '#f0a23f'), (27, 8, '#f0a23f')): s.path(lan(a, -754, w, 50), c)
        s.path(''.join(f'M{f1(a)} -811l4 -10l4 10Z' for a in (-52, -44, -30, -22, -14, -6)), S0); s.path(''.join(f'M{f1(a)} -811l3.6 -9l3.6 9Z' for a in (9, 17, 25, 38)), S3); s.rect(-55, -814, 59, 4, S0); s.rect(4, -814, 45, 4, '#c4826a')
        for a, hs, sp, c, e in ((48, 74, 26, S3, S4), (-54, 76, 32, S0, S3), (37, 78, 36, '#c98a6c', S4), (4, 80, 41, S1, S3), (-34, 80, 41, S0, S3)): pin(a, -744, 8.6, hs, sp, c, e)
        for a, sp in ((-50, 44), (6, 44), (57, 40)): pin(a, -628, 10, 128, sp, S0 if a < 0 else (S1 if a < 40 else '#c98a6c'), S3 if a < 40 else S4)
        # corner pinnacles of the square belfry
        pin(88, -604, 13, 58, 46, '#c98a6c', S4); pin(-93, -604, 14, 60, 50, S0, S3); pin(39, -604, 14, 62, 52, S0, S3)

# ------------------------------------------------------------------ Gothic colleges around the tower
def bays(x0, x1, y, w, h, gap, lit=.7, seed=1):
    r = random.Random(seed); a = b = ''; x = x0
    while x + w <= x1 + .1:
        q = ''.join(lan(x + w * (k + .5) / 2, y, w / 2 - 2, h) for k in range(2))
        if r.random() < lit: a += q
        else: b += q
        x += w + gap
    s.path(a, '#ffd257'); s.path(b, OP)
def chimney(x, y, h, w=15):
    s.rect(x - w / 2, y - h, w, h, S2); s.rect(x + w * .1, y - h, w * .4, h, S3); s.rect(x - w / 2 - 2, y - h, w + 4, 5, S0); s.rect(x - w / 2 + 1, y - h - 7, w * .32, 8, '#c4604c'); s.rect(x + w * .08, y - h - 7, w * .32, 8, '#9c4450')
def roof(x0, x1, ye, yr, a=16, b=16, c='#5268d2'):
    s.path(P([(x0, ye), (x0 + a, yr), (x1 - b, yr), (x1, ye)]), c); d = ''
    for k in range(1, 5): yy = yr + (ye - yr) * k / 5; d += f'M{f1(x0+a*(1-k/5))} {f1(yy)}H{f1(x1-b*(1-k/5))}'
    s.path(d, stroke=darken(c, .22), sw=2.2); s.path(f'M{x0+a} {yr}H{x1-b}', stroke=lighten(c, .4), sw=4); r = random.Random(int(x0)); d = ''
    for _ in range(int((x1 - x0) / 9)): q = r.uniform(x0 + 14, x1 - 26); k = r.randint(0, 4); d += f'M{f1(q)} {f1(yr+(ye-yr)*k/5+2)}h{f1(r.uniform(7, 14))}v{f1((ye-yr)/5-3)}h{f1(-9)}Z'
    s.path(d, lighten(c, .14))
def gable(x, yb, w, ye, yp, seed=1, side=True):
    """a pointed stone front with coping, tall window and finial"""
    if side: s.path(P([(x + w / 2, ye), (x + w / 2 + 16, ye - 6), (x + w / 2 + 16, yb), (x + w / 2, yb)]), S3)
    s.path(P([(x - w / 2, yb), (x - w / 2, ye), (x, yp), (x + w / 2, ye), (x + w / 2, yb)]), S1); s.path(P([(x, yp), (x + w / 2, ye), (x + w / 2, yb), (x + w * .30, yb), (x + w * .30, ye - 4)]), S2)
    s.path(f'M{f1(x-w/2-4)} {f1(ye+3)}L{f1(x)} {f1(yp-4)}L{f1(x+w/2+4)} {f1(ye+3)}', stroke=S0, sw=6); s.circle(x, yp - 9, 4.5, S0)
    y = ye + (yb - ye) * .26; s.path(lan(x - 2, y + 4, w * .60, (ye - yp) * .98), S0); s.path(''.join(lan(x - 2 + (k - 1) * w * .17, y, w * .135, (ye - yp) * (.80 if k == 1 else .62)) for k in range(3)), '#ffd257'); s.rect(x - w * .34, y + 3, w * .64, 5, S0)
G = TY                                    # ground line of the campus
def colleges_back():
    # long hall left of the tower
    for a in (906, 978, 1042): chimney(a, G - 196, 40)
    roof(868, 1078, G - 118, G - 204); s.rect(872, G - 118, 200, 118, S1); s.rect(872, G - 122, 204, 7, S0); s.rect(872, G - 115, 204, 5, S3)
    s.path(''.join(f'M{a} {G-122}v-9h10v9Z' for a in range(874, 1070, 20)), S0)
    bays(884, 1066, G - 52, 26, 50, 16, .8, 3)
    for a in (912 - 1, 954 - 1, 996 - 1, 1038 - 1): s.path(P([(a - 1, G), (a - 1, G - 98), (a + 4, G - 108), (a + 9, G - 98), (a + 9, G)]), S0); s.rect(a + 5, G - 98, 4, 98, S2)
    for a in (930, 1012): s.path(P([(a - 17, G - 128), (a - 17, G - 150), (a, G - 172), (a + 17, G - 150), (a + 17, G - 128)]), S1); s.path(P([(a, G - 172), (a + 17, G - 150), (a + 17, G - 128), (a + 7, G - 128), (a + 7, G - 162)]), S3); s.path(f'M{a-19} {G-148}L{a} {G-174}L{a+19} {G-148}', stroke=S0, sw=4); s.path(lan(a - 6, G - 132, 9, 22) + lan(a + 5, G - 132, 9, 22), '#ffd257')
def colleges_front():
    # gateway and gabled block right of the tower
    s.rect(1284, G - 116, 80, 116, S1); s.rect(1284, G - 116, 12, 116, S3); s.path(''.join(f'M{a} {G-116}v-12h9v12Z' for a in range(1287, 1350, 17)), S0); s.rect(1284, G - 118, 70, 6, S0); s.path(lan(1322, G, 48, 80), S0); s.path(lan(1322, G, 38, 72), '#ffcf5a'); s.path(''.join(f'M{a} {G}v-52' for a in (1310, 1322, 1334)), stroke=S3, sw=3)
    chimney(1372, G - 226, 66, 17); roof(1346, 1500, G - 160, G - 250, 6, 20); gable(1398, G, 84, G - 164, G - 262, 2)
    s.rect(1456, G - 160, 44, 160, S2); bays(1460, 1500, G - 104, 24, 40, 14, 1, 5); s.path(lan(1368, G - 62, 13, 38) + lan(1389, G - 62, 13, 38) + lan(1410, G - 62, 13, 38), '#ffd257'); s.rect(1359, G - 60, 60, 4, S0)
    # red brick college with a white bell turret
    roof(1494, 1716, G - 124, G - 188, 12, 0, '#5a5fc0'); s.rect(1500, G - 124, 216, 124, '#c9484c'); s.rect(1500, G - 128, 216, 8, '#ffffff'); s.rect(1500, G - 120, 216, 6, '#8f2f4d'); W = [(a, G - 72 + 48 * j, (a // 32 + j * 2) % 3) for j in range(2) for a in range(1514, 1710, 32)]; pane = lambda a, b: f'M{a} {b}v-32h17v32Z'
    s.path(''.join(pane(a, b) for a, b, k in W), '#fff3df', stroke='#fff3df', sw=5); s.path(''.join(pane(a, b) for a, b, k in W if k), '#ffd257'); s.path(''.join(pane(a, b) for a, b, k in W if not k), '#3a3a92'); s.path(''.join(f'M{a} {b-16}h17M{a+8.5} {b}v-32' for a, b, k in W), stroke='#fff3df', sw=2.6); s.rect(1500, G - 60, 216, 4, '#e2706a')
    x = 1596; s.rect(x - 25, G - 226, 50, 50, '#fff6e6'); s.rect(x + 8, G - 226, 17, 50, '#c9b7ea'); s.rect(x - 30, G - 230, 60, 7, '#ffffff'); s.rect(x - 18, G - 282, 36, 54, '#fff6e6'); s.rect(x + 6, G - 282, 12, 54, '#c9b7ea'); s.path(lan(x - 5, G - 232, 14, 40), '#ffd257'); s.path(lan(x + 12, G - 232, 6, 40), '#e8a04a'); s.rect(x - 22, G - 286, 44, 6, '#ffffff'); s.path(f'M{x-18} {G-286}Q{x-16} {G-312} {x} {G-318}Q{x+16} {G-312} {x+18} {G-286}Z', '#2fc3a5'); s.path(f'M{x+2} {G-318}Q{x+16} {G-312} {x+18} {G-286}H{x+6}Z', '#1b8c86'); s.line(x, G - 318, x, G - 338, '#ffd257', 3.4); s.circle(x, G - 340, 4, '#ffd257')
grow(t4)
colleges_back()
tower(TX, TY)
colleges_front()

# ------------------------------------------------------------------ the quad: lawn, a path from the gate, people out for a walk
s.path('M-5 1700H862V1772H1705V2210H-5Z', '#5f1c52'); s.path('M560 1760H900V1870H560Z', '#93ad45')
s.path(f'M860 {G}H1720V1960H820Z', '#a9bf4a'); s.path(f'M860 {G}H1720V{G+10}H862Z', '#7f9a3e')
s.path(f'M1128 {G}H1166Q1190 {G+34} 1130 {G+70}T1010 {G+190}H880Q990 {G+100} 1080 {G+56}T1128 {G}Z', '#ffe9bd'); s.path(f'M1304 {G}H1340Q1346 {G+28} 1284 {G+42}T1090 {G+92}L1140 {G+34}Q1240 {G+30} 1276 {G+20}T1304 {G}Z', '#ffe9bd')
d1 = d2 = ''
for _ in range(60):
    x, y = R.uniform(930, 1690), R.uniform(G + 14, G + 80); w = R.uniform(6, 11); q = f'M{x:.0f} {y:.0f}q{rel(w/2, -w*.5)} {f1(w)} 0q{rel(-w/2, w*.5)} {f1(-w)} 0Z'
    if R.random() < .5: d1 += q
    else: d2 += q
s.path(d1, '#ff8a3d'); s.path(d2, '#e2434b')
def person(x, y, h, coat, skin, hair, legs='#2b2150', flip=False):
    """a tiny walker: x,y = feet"""
    s.ellipse(x + 3, y + 1, h * .26, h * .05, NIGHT, opacity=.28)
    with s.at(x, y, h / 100, 0, flip):
        s.path('M-10 -46L-20 -2H-8L0 -34L10 -2H22L12 -46Z', legs); s.path('M-17 -42Q-20 -74 0 -76Q20 -74 17 -42Q0 -36 -17 -42Z', coat); s.path('M4 -76Q20 -74 17 -42Q10 -38 4 -38Z', darken(coat, .25)); s.circle(0, -88, 13, skin); s.path('M-13 -88Q-13 -104 2 -103Q16 -101 13 -85Q8 -96 -4 -95Q-10 -94 -13 -88Z', hair)
for a in ((1098, G + 44, 40, '#3a7bff', SKIN[0], '#2a1420'), (1122, G + 40, 37, '#ffd23f', SKIN[1], '#8a3b22'), (1206, G + 28, 31, '#ff5d8a', SKIN[4], '#3a2016', '#3b4aa8', True), (1184, G + 26, 33, '#23c3a0', SKIN[3], '#1d1238'), (1512, G + 27, 33, '#ffffff', SKIN[2], '#4a2a18', '#8f2f4d'), (1534, G + 29, 31, '#7a5cf0', SKIN[0], '#1d1238', '#2b2150', True), (1592, G + 32, 34, '#ff8a3d', SKIN[1], '#c9853a', '#2b2150', True)): person(*a)
def lamp(x, y, h): s.line(x, y, x, y - h, '#2b2150', 4); s.path(P([(x - 7, y - h - 14), (x + 7, y - h - 14), (x + 5, y - h), (x - 5, y - h)]), '#ffe27a'); s.path(P([(x - 9, y - h - 14), (x, y - h - 23), (x + 9, y - h - 14)]), '#2b2150')
for a in ((1066, G + 40, 58), (1262, G + 34, 54), (1486, G + 32, 52)): lamp(*a)

# ------------------------------------------------------------------ Beinecke Library: a floating box of thin marble panels, 15 across and 5 high
def beinecke(cx, yt, yb):
    f = 1 / .78; q = 1 / .80; TLx, TRx = cx - 292, cx + 118; H0 = HZ
    lt, lb, rt_, rb = H0 + (yt - H0) * .78, H0 + (yb - H0) * .78, H0 + (yt - H0) * .80, H0 + (yb - H0) * .80
    def pt(side, t_, v):
        z = f if side == 'L' else q; w = z * t_ / (1 + (z - 1) * t_); x = cx + ((TLx if side == 'L' else TRx) - cx) * w; a = yt + ((lt if side == 'L' else rt_) - yt) * w; b = yb + ((lb if side == 'L' else rb) - yb) * w; return x, a + (b - a) * v
    # plaza
    s.path(P([(cx - 400, lb + 26), (cx - 300, lb + 2), (cx + 150, rb + 2), (cx + 206, rb + 52), (cx + 60, yb + 92), (cx - 190, yb + 74)]), '#d6dbff'); s.path(P([(cx - 292, lb + 20), (cx, yb + 27), (cx + 118, rb + 20), (cx + 178, rb + 40), (cx + 30, yb + 62)]), '#8f97dd')
    rim = [(cx - 400, lb + 26), (cx - 190, yb + 74), (cx + 60, yb + 92)]; joints = [((cx - 292 + 322 * v, lb + 20 + (yb + 62 - lb - 20) * v), (cx - 400 + 460 * v, along(rim, cx - 400 + 460 * v))) for v in (.12, .26, .40, .54, .68, .82)]          # paving
    s.path(''.join(f'M{f1(a)} {f1(b)}L{f1(c)} {f1(d)}' for (a, b), (c, d) in joints) + 'M' + 'L'.join(f'{f1((a+c)/2)} {f1((b+d)/2)}' for (a, b), (c, d) in joints), stroke='#c0c8f8', sw=2.4)
    # lit lobby, set back under the box
    s.path(P([pt('L', .97, 1), pt('L', .03, 1), (cx - 8, yb + 24), (cx - 280, lb + 19)]), s.grad('#ff9f3d', '#ffe07a')); s.path(P([pt('R', .03, 1), pt('R', .96, 1), (cx + 112, rb + 19), (cx + 5, yb + 24)]), '#e0833a')
    d = ''.join('M%s %sV%s' % (f1(pt('L', k / 16, 1)[0]), f1(pt('L', k / 16, 1)[1]), f1(pt('L', k / 16, 1)[1] + 22)) for k in range(1, 16)); s.path(d, stroke='#8a4358', sw=2)
    for a, b, k in ((cx - 288, lb, .8), (cx + 114, rb, .8), (cx, yb, 1)): s.path(P([(a - 4 * k, b), (a + 4 * k, b), (a + 12 * k, b + 28 * k), (a - 12 * k, b + 28 * k)]), '#ffffff'); s.path(P([(a, b), (a + 4 * k, b), (a + 12 * k, b + 28 * k), (a + 2 * k, b + 28 * k)]), '#aab1ea')
    # the box
    bx = cx - 292 + 118 + 26; s.path(P([(TLx, lt), (bx, lt - 24), (TRx, rt_), (cx, yt)]), '#eef1ff'); s.path(P([(TLx + 22, lt - .5), (bx, lt - 19), (TRx - 12, rt_ - 1), (cx, yt - 5)]), '#b9c3f5')
    s.path(P([pt('L', 1, 0), pt('L', 0, 0), pt('L', 0, 1), pt('L', 1, 1)]), '#c3cbf6'); s.path(P([pt('R', 0, 0), pt('R', 1, 0), pt('R', 1, 1), pt('R', 0, 1)]), '#7f88d0')
    for side, n, tones, sh in (('L', 15, ('#fff8ea', '#ffedc4', '#ffdf9c'), '#8b95dc'), ('R', 10, ('#f3cfae', '#e8b48e', '#f7dcb8'), '#565fae')):
        D = {c: '' for c in tones}; S_ = ''; V = ''; g = random.Random(4)
        for i in range(n):
            for j in range(5):
                v0, v1 = .075 + .167 * j, .075 + .167 * (j + 1); t0, t1 = i / n, (i + 1) / n
                def box(a, b, c, e, k=.22):
                    T, V_ = lambda z: t0 + (t1 - t0) * z, lambda z: v0 + (v1 - v0) * z; return P([pt(side, T(a + (c - a) * k), V_(b)), pt(side, T(c - (c - a) * k), V_(b)), pt(side, T(c), V_(b + (e - b) * k)), pt(side, T(c), V_(e - (e - b) * k)), pt(side, T(c - (c - a) * k), V_(e)), pt(side, T(a + (c - a) * k), V_(e)), pt(side, T(a), V_(e - (e - b) * k)), pt(side, T(a), V_(b + (e - b) * k))])
                S_ += P([pt(side, t0 + (t1 - t0) * a, v0 + (v1 - v0) * b) for a, b in ((.05, .05), (.95, .05), (.95, .95), (.05, .95))]); D[g.choice(tones[:2] + tones)] += box(.13, .15, .87, .93)
                if g.random() < .30: (x0, y0), (x1, y1) = pt(side, t0 + (t1 - t0) * .74, v0 + (v1 - v0) * .3), pt(side, t0 + (t1 - t0) * .3, v0 + (v1 - v0) * .8); V += f'M{f1(x0)} {f1(y0)}Q{f1((x0+x1)/2+2)} {f1((y0+y1)/2-3)} {f1(x1)} {f1(y1)}'
        s.path(S_, sh)
        for c in tones: s.path(D[c], c)
        s.path(V, stroke='#f0b45e' if side == 'L' else '#c98a72', sw=1.8)
    s.path('M%s %sL%s %sL%s %s' % tuple(f1(v) for v in (*pt('L', 1, 0), *pt('L', 0, 0), *pt('R', 1, 0))), stroke='#ffffff', sw=4); s.path('M%s %sL%s %s' % tuple(f1(v) for v in (*pt('L', 0, 0), *pt('L', 0, 1))), stroke='#ffffff', sw=3)
grow(t5)
beinecke(800, 1586, 1716)
for a in ((790, 1804, 32, '#ff5d5d', SKIN[3], '#1d1238'), (812, 1806, 31, '#1f7fd1', SKIN[1], '#5a2d1a', '#2b2150', True), (898, 1786, 30, '#ffb52e', SKIN[2], '#2a1420')): person(*a)

# ------------------------------------------------------------------ nearer treetops, step by step down the hillside
def pine(x, y, h, c=('#1f8a86', '#14566e')):
    for a, b, w in ((.0, .50, .46), (.26, .76, .36), (.52, 1, .25)): s.path(P([(x - h * w / 1.1, y - h * a), (x, y - h * b), (x + h * w / 1.1, y - h * a)]), c[0]); s.path(P([(x, y - h * b), (x + h * w / 1.1, y - h * a), (x + h * w * .12, y - h * a)]), c[1])
grow(t6); grow(t7); grow(t8)
for x, y, h in ((930, 1930, 170), (1236, 1950, 150)): pine(x, y, h)
grow(t9); grow(t10)

# ------------------------------------------------------------------ the summit ledge of East Rock: traprock, which breaks into many-sided columns
K0, K1, K2, K3, K4, K5 = '#ffc79a', '#f2996e', '#dc775d', '#b44c5c', '#7f2f59', '#4b1c4c'
def columns(edge, yb, w0, w1, seed, drop=26):
    """broken columns under a rock edge: three faces each, some snapped off lower"""
    g = random.Random(seed); D = {c: '' for c in (K1, K2, K3, K4)}; x = edge[0][0]; s.path(P(edge + [(edge[-1][0], yb), (edge[0][0], yb)]), K5)
    while x < edge[-1][0] - 4:
        w = min(edge[-1][0] - x, g.uniform(w0, w1)); o = g.choice([0, 0, 0, .35, .7, 1]) * drop; a, b, c, e = [along(edge, v) + o for v in (x, x + w * .30, x + w * .70, x + w)]; z = 7 if o else 0
        D[K2] += P([(x, a), (x + w * .30, b + z), (x + w * .30, yb), (x, yb)]); D[K3] += P([(x + w * .30, b + z), (x + w * .70, c + z), (x + w * .70, yb), (x + w * .30, yb)]); D[K4] += P([(x + w * .70, c + z), (x + w - 1.5, e), (x + w - 1.5, yb), (x + w * .70, yb)])
        if o: D[K1] += P([(x, a), (x + w * .30, b - z), (x + w * .70, c - z), (x + w - 1.5, e), (x + w * .70, c + z), (x + w * .30, b + z)])
        x += w
    for c in (K2, K3, K4, K1): s.path(D[c], c)
# right block, one step higher
s.path(P([(1070, 2210), (1056, 2110), (1078, 2040), (1092, 2002), (1140, 2100), (1160, 2210)]), K3); s.path(P([(1070, 2210), (1056, 2110), (1078, 2040), (1092, 2002), (1104, 2028), (1092, 2070), (1096, 2130), (1112, 2210)]), K2); s.path(P([(1070, 2210), (1056, 2110), (1078, 2040), (1084, 2060), (1074, 2116), (1086, 2210)]), K1)
E1 = [(1140, 2100), (1262, 2118), (1420, 2098), (1576, 2112), (1712, 2096)]; columns(E1, 2210, 44, 70, 5, 30)
s.path(P(BT[2:] + E1[::-1]), K2)
s.path(P([(1092, 2002), (1150, 1984), (1236, 1990), (1262, 2036), (1190, 2060), (1140, 2100)]), K1); s.path(P([(1330, 1976), (1452, 1984), (1476, 2030), (1380, 2052), (1300, 2030)]), K1); s.path(P([(1560, 1968), (1712, 1976), (1712, 2030), (1600, 2046), (1530, 2018)]), K1); s.path(P([(1262, 2036), (1300, 2030), (1380, 2052), (1420, 2098), (1262, 2118)]), '#e6866a')
s.path('M1190 2060L1262 2036V2084M1380 2052L1420 2098M1476 2030L1448 2064M1600 2046L1588 2086M1236 1990L1262 2036', stroke=K4, sw=3)
s.path('M' + 'L'.join(f'{a} {b}' for a, b in BT[2:]), stroke=K0, sw=6); s.path('M' + 'L'.join(f'{a} {b+1}' for a, b in E1), stroke=K0, sw=5)
# left block, where Chip stands
E2 = [(-10, 2160), (180, 2172), (420, 2162), (700, 2174), (860, 2168), (1012, 2152)]
s.path(P([(950, 2060), (992, 2104), (1012, 2152), (1026, 2210), (940, 2210)]), K4); columns(E2, 2210, 44, 70, 9, 14)
s.path(P(LT[:-1] + E2[::-1]), K2)
s.path(P([(-10, 2050), (96, 2040), (214, 2048), (236, 2096), (120, 2120), (-10, 2106)]), K1); s.path(P([(340, 2036), (478, 2044), (560, 2094), (430, 2116), (300, 2090)]), K1); s.path(P([(620, 2036), (764, 2046), (800, 2084), (690, 2104), (590, 2078)]), K1); s.path(P([(880, 2038), (950, 2060), (992, 2104), (1012, 2152), (900, 2122), (850, 2080)]), K1); s.path(P([(236, 2096), (300, 2090), (430, 2116), (420, 2162), (180, 2172), (120, 2120)]), '#e6866a')
s.path('M236 2096L120 2120L138 2150M430 2116L424 2146M560 2094L590 2078M690 2104L696 2150M850 2080L900 2122L892 2150M214 2048L236 2096', stroke=K4, sw=3)
s.path('M' + 'L'.join(f'{a} {b}' for a, b in LT[:-1]), stroke=K0, sw=6); s.path('M' + 'L'.join(f'{a} {b+1}' for a, b in E2), stroke=K0, sw=5)

# ------------------------------------------------------------------ leaves, grass and lichen
MAPLE = [(0, -1), (.07, -.84), (.15, -.85), (.14, -.72), (.23, -.69), (.18, -.53), (.34, -.62), (.37, -.71), (.47, -.64), (.67, -.71), (.60, -.56), (.65, -.47), (.50, -.42), (.52, -.32), (.37, -.28), (.47, -.16), (.34, -.12), (.20, -.02), (.05, -.06), (0, 0)]
OAK = [(0, -1), (.06, -.90), (.17, -.93), (.10, -.76), (.26, -.74), (.35, -.81), (.34, -.66), (.13, -.56), (.30, -.50), (.43, -.55), (.38, -.40), (.14, -.34), (.24, -.25), (.33, -.26), (.22, -.13), (.06, -.07), (0, 0)]
RED, FIRE, SUN, BRONZE = ('#f0414b', '#b81f4a', '#ff9080'), ('#ff7a35', '#d1482f', '#ffb877'), ('#ffc531', '#ee9422', '#fff0a0'), ('#c65a34', '#8a3340', '#f09a62')
def leaf(x, y, z, rot, c, kind=MAPLE, flat=1, stem=True):
    """one autumn leaf; x,y = where the stem meets it, z = length. flat < 1 lays it down on the rock"""
    s.raw(f'<g transform="translate({f1(x)} {f1(y)}){f" scale(1 {flat})" if flat != 1 else ""} rotate({f1(rot)})">')
    if flat != 1: s.path(P([(a * z + 3, b * z + 5) for a, b in kind + [(-a, b) for a, b in kind[-2:0:-1]]]), NIGHT, opacity=.28)
    elif z > 60: s.path(P([(a * z + 5, b * z + 7) for a, b in kind + [(-a, b) for a, b in kind[-2:0:-1]]]), NIGHT, opacity=.30)
    if stem: s.path(f'M0 {f1(-z*.1)}Q{f1(z*.02)} {f1(z*.16)} {f1(z*.10)} {f1(z*.32)}', stroke=c[1], sw=max(2.4, round(z * .035, 1)))
    s.path(P([(a * z, b * z) for a, b in kind + [(-a, b) for a, b in kind[-2:0:-1]]]), c[0]); s.path(P([(a * z, b * z) for a, b in kind]), c[1])
    if z > 40:
        tips = ((.50, -.60), (.33, -.20)) if kind is MAPLE else ((.26, -.71), (.33, -.48), (.24, -.22)); d = f'M0 0V{f1(-z*.88)}'
        for a, b in tips: b0 = b * .35 if kind is MAPLE else b + .17; d += f'M0 {f1(b0*z)}L{f1(a*z)} {f1(b*z)}M0 {f1(b0*z)}L{f1(-a*z)} {f1(b*z)}'
        s.path(d, stroke=c[2], sw=max(1.8, round(z * .022, 1)))
    s.raw('</g>')
g = random.Random(17)
def tuft(x, y, h, n, cs=('#ffd45e', '#e8a23a', '#a9b545')):
    """a clump of dry summit grass"""
    D = {c: '' for c in cs}
    for k in range(n): v = (k + .5) / n * 2 - 1 + g.uniform(-.12, .12); hh = h * g.uniform(.6, 1) * (1 - abs(v) * .3); c = g.choice(cs); D[c] += f'M{f1(x+v*h*.16-2.4)} {f1(y)}q{rel(v*h*.10, -hh*.6)} {rel(v*h*.52+2, -hh)}q{rel(-v*h*.30+1, hh*.45)} {rel(-v*h*.52+3, hh)}Z'
    for c in cs:
        if D[c]: s.path(D[c], c)
def lichen(x, y, w, c):
    d = ''
    for k in range(5): a = g.uniform(0, 6.28); q = w * g.uniform(.2, .42); d += f'M{f1(x+math.cos(a)*w*.5-q)} {f1(y+math.sin(a)*w*.16)}a{f1(q)} {f1(q*.42)} 0 1 1 {f1(2*q)} 0a{f1(q)} {f1(q*.42)} 0 1 1 {f1(-2*q)} 0Z'
    s.path(d, c)
for a in ((66, 2076, 26, '#ffd9a0'), (548, 2132, 22, '#a9dfae'), (936, 2112, 24, '#ffd9a0'), (1206, 2020, 24, '#a9dfae'), (1512, 2058, 28, '#ffd9a0'), (252, 2146, 20, '#a9dfae')): lichen(*a)
for a in ((930, 2054, 58, 9), (600, 2048, 40, 6), (1150, 1994, 46, 7), (1262, 1994, 34, 5), (200, 2050, 44, 7), (1108, 2014, 30, 5)): tuft(*a)

# ------------------------------------------------------------------ Chip, dressed for a windy October evening, with a New Haven pizza
BLUE, NAVY = '#2f93ff', '#1d3bab'
CX, CY, CS = 385, 1852, 318; HR, HL = (664, 1788), (146, 1724)
s.arm(CX + .47 * CS, CY + .09 * CS, 652, 1912, *HR, CS, BLUE); s.arm(CX - .47 * CS, CY + .09 * CS, 126, 1866, *HL, CS, BLUE)
s.chip(CX, CY, CS, mood='joy', color=BLUE, shoes='#ffc93c', arms=False, look=(5, -3))
with s.at(CX, CY, CS / 200):
    dome = s.clip('<path d="M-87 -90C-94 -184 94 -184 87 -90Z"/>'); s.path('M-87 -90C-94 -184 94 -184 87 -90Z', NAVY)
    s.raw(f'<g clip-path="{dome}">'); s.path('M-70 -112Q-62 -146 -30 -158', stroke='#5f86ee', sw=9); s.path('M-100 -112Q0 -144 100 -112L100 -128Q0 -162 -100 -128Z', '#ffffff'); s.path('M44 -190C78 -160 72 -118 60 -88H110V-190Z', '#0d1f6e', opacity=.26); s.raw('</g>')
    s.rect(-96, -112, 192, 33, '#ffffff', r=15); s.path('M46 -112H81a15 15 0 0 1 15 15v3a15 15 0 0 1 -15 15H36Q48 -94 46 -112Z', '#c9d3fb'); s.path(''.join(f'M{a} -105v19' for a in range(-80, 90, 16)), stroke='#aab9f2', sw=3.4)
    pom = [(21 * math.cos(a), -172 + 20 * math.sin(a)) for a in [math.pi * k / 5.5 for k in range(12)]]; s.path(f'M{f1(pom[0][0])} {f1(pom[0][1])}' + ''.join(f'A7.6 7.6 0 0 1 {f1(a)} {f1(b)}' for a, b in pom[1:]) + 'Z', '#ffffff')
    s.path('M24 -176A7.6 7.6 0 0 1 19 -163A7.6 7.6 0 0 1 9 -153.5A7.6 7.6 0 0 1 -3 -151.5A7.6 7.6 0 0 1 -14 -156Q2 -156 9 -164T14 -190A7.6 7.6 0 0 1 24 -176Z', '#c9d3fb')
    # striped scarf, one end flying in the west wind
    def scarf(d, stripes, shade=None):
        cp = s.clip(f'<path d="{d}"/>'); s.path(d, '#ffffff'); s.raw(f'<g clip-path="{cp}">'); s.path(stripes, NAVY)
        if shade: s.path(shade, '#0d1f6e', opacity=.28)
        s.raw('</g>')
    s.path('M-96 92L-66 88L-62 152L-100 156Z', NIGHT, opacity=.22)
    scarf('M-78 78Q-110 71 -138 87T-198 82L-203 116Q-172 131 -141 117T-76 112Z', 'M-191 66h19l-4 68h-19ZM-154 70h19l-4 66h-19ZM-117 66h19l-4 66h-19Z', 'M-205 110Q-172 125 -141 111T-70 104V140H-205Z')
    s.path('M-199 84l-15 -5M-200 92l-16 -1M-201 100l-16 3M-202 108l-15 7M-202 115l-12 10', stroke='#ffffff', sw=4.6)
    scarf('M-108 60Q-60 80 0 82T108 60L110 91Q60 112 0 114T-110 91Z', 'M-92 50h22l-10 70h-22ZM-46 60h22l-8 66h-22ZM0 62h22l-4 66h-22ZM46 62h22l0 60h-22ZM88 50h22l4 60h-22Z', 'M-110 84Q-60 104 0 104T112 82V124H-110Z')
    scarf('M-86 88L-58 92L-54 148L-88 146Z', 'M-90 104l40 2v16l-40 -2Z', 'M-66 88H-50V150H-64Z'); s.path('M-85 148l-1 12M-77 148l0 13M-69 149l0 13M-60 149l1 12', stroke='#ffffff', sw=4.6)
    s.path('M-94 74Q-74 66 -56 78Q-50 94 -60 104Q-80 110 -94 100Q-100 86 -94 74Z', '#ffffff'); s.path('M-90 80Q-74 74 -60 84L-57 96Q-74 90 -92 94Z', NAVY)
s.glove(*HL, CS)

# the box, open, with one slice gone
s.path('M600 2168L640 2184H880L920 2150L892 2140Z', NIGHT, opacity=.25)
s.path(P([(634, 2068), (864, 2068), (896, 1960), (604, 1960)]), '#fff4df'); s.path(P([(780, 2068), (864, 2068), (896, 1960), (812, 1960)]), '#f1d5cd'); s.path('M634 2068L604 1960H896L864 2068', stroke='#d9a878', sw=6); s.path('M604 1960H896', stroke='#ffffff', sw=6)
s.path(P([(604, 2142), (892, 2142), (864, 2068), (634, 2068)]), '#ffe3bd'); s.path(P([(618, 2136), (878, 2136), (854, 2072), (644, 2072)]), '#fffaf0')
px, py = 749, 2104
s.ellipse(px + 3, py + 5, 118, 32, '#d8b08c'); s.path(f'M{px-116} {py}C{px-120} {py-26} {px-50} {py-35} {px} {py-33}C{px+62} {py-35} {px+118} {py-22} {px+115} {py+3}C{px+112} {py+26} {px+52} {py+33} {px-4} {py+32}C{px-64} {py+33} {px-112} {py+24} {px-116} {py}Z', '#de9447'); s.path(f'M{px+115} {py+3}C{px+112} {py+26} {px+52} {py+33} {px-4} {py+32}C{px-64} {py+33} {px-112} {py+24} {px-116} {py}C{px-96} {py+16} {px-60} {py+23} {px} {py+23}S{px+100} {py+14} {px+115} {py+3}Z', '#b5633a')
s.ellipse(px, py - 1, 100, 25, '#d93f33'); s.path(f'M{px-93} {py}C{px-92} {py-18} {px-46} {py-23} {px} {py-23}S{px+92} {py-17} {px+93} {py}S{px+44} {py+20} {px} {py+20}S{px-94} {py+14} {px-93} {py}Z', '#ffd05a'); s.path(f'M{px-20} {py+8}q30 -12 66 -2q-26 12 -66 2ZM{px+24} {py-14}q24 -6 44 2q-22 6 -44 -2Z', '#ffeaa0')
s.path(P([(px + 6, py - 1), (px - 118, py - 14), (px - 60, py - 40)]), '#fffaf0'); s.path(P([(px + 6, py - 1), (px - 108, py - 13), (px - 102, py - 9), (px + 4, py + 5)]), '#c98a4a')
for a, b in ((-34, 11), (22, 10), (64, 1), (26, -11), (-6, -15), (-66, 5)): s.ellipse(px + a, py + b, 12.5, 4.6, '#c4303a'); s.path(f'M{px+a-9} {py+b-1.6}q9 -3.4 18 0', stroke='#f0706a', sw=1.8)
s.path(f'M{px-104} {py+9}q8 6 18 8M{px+70} {py+20}q14 -3 22 -8M{px+92} {py-17}q8 4 12 9M{px+6} {py-30}q14 0 24 1', stroke='#6b3324', sw=5)
s.path(P([(604, 2142), (892, 2142), (884, 2170), (612, 2170)]), '#ffffff'); s.path(''.join(f'M{604+k*18+(0 if j else 9)} {2142+j*14}h9v14h-9Z' for j in range(2) for k in range(16)), '#ea4350'); s.path('M892 2142L884 2170H612L604 2142', stroke='#d9a878', sw=4); s.path('M604 2142H892', stroke='#fff4df', sw=5)
# cheese strings and the slice in Chip's hand
s.path('M694 1896C690 1962 672 2020 664 2084Q654 2098 676 2099T690 2084C690 2024 704 1966 706 1896Z', '#ffc23a'); s.path('M704 1912C710 1990 700 2036 694 2086Q678 2104 706 2105T722 2088C718 2036 724 1990 720 1912Z', '#ffd05a'); s.path('M716 1920C726 2000 726 2046 728 2090Q716 2106 742 2106T756 2092C742 2046 738 1996 730 1916Z', '#ffdf7c'); s.path('M711 1930C716 1992 708 2036 703 2082M727 1950Q732 2010 736 2070', stroke='#fff3c4', sw=3)
with s.at(*HR, 1.12, -19):
    s.path('M-60 4C-30 16 30 16 60 4L12 146Q1 164 -10 146Z', '#d93f33'); s.path('M-52 9C-26 18 26 18 52 9L11 136Q1 152 -9 136Z', '#ffd05a'); s.path('M22 15Q40 14 52 9L11 136Q6 146 1 147Q20 90 22 15Z', '#f0a83a'); s.path('M-40 22Q-20 16 -10 30Q-22 42 -32 40ZM-8 92Q4 84 10 96Q4 112 -2 112Z', '#ffeaa0')
    for a, b, r_ in ((-16, 54, 13), (22, 40, 12), (6, 88, 10.5)): s.circle(a, b, r_, '#a82036'); s.circle(a - 1.2, b - 1.2, r_ - 2.4, '#d23b3f'); s.path(f'M{a-r_*.5} {f1(b-r_*.3)}q{f1(r_*.3)} {f1(-r_*.4)} {f1(r_*.8)} {f1(-r_*.3)}', stroke='#ff8d80', sw=2.4)
    s.path('M-68 6C-80 -8 -70 -28 -50 -29C-20 -34 22 -34 52 -29C72 -27 80 -8 68 6C40 18 -40 18 -68 6Z', '#de9447'); s.path('M-68 6C-40 18 40 18 68 6C74 -2 74 -10 72 -14C40 4 -40 4 -72 -12C-74 -6 -72 0 -68 6Z', '#b5633a'); s.path('M-54 -20Q-46 -26 -34 -26M40 -26Q54 -26 60 -18', stroke='#ffd08a', sw=5); s.path('M-50 -8q8 5 16 4M44 -9q8 1 15 -5M30 6q8 0 14 -2', stroke='#6b3324', sw=5.5)
s.glove(*HR, CS)

# ------------------------------------------------------------------ a peregrine falcon, who nests on these cliffs and has noticed the cheese
def falcon(x, y, k):
    F0, F1, F2, F3 = '#9db4f7', '#5673d6', '#364da8', '#1f2a6b'
    with s.at(x, y, k):
        s.ellipse(26, 3, 104, 13, NIGHT, opacity=.3)
        s.path('M22 -96L70 -96L128 2Q112 14 92 8L62 0Z', F2); s.path('M128 2Q112 14 92 8L88 -2Q108 4 122 -8Z', '#ffe9cf')
        s.path('M-30 -42Q-38 -24 -30 -12H-16Q-10 -26 -10 -38ZM2 -40Q-2 -22 6 -12H20Q28 -26 30 -40Z', '#fff2dc'); s.path('M20 -12Q28 -26 30 -44L18 -44Q18 -24 12 -12Z', '#e2bfae')
        s.path('M-6 -222C-44 -206 -76 -166 -76 -118C-76 -82 -58 -46 -30 -32C-6 -22 24 -28 40 -46C62 -70 70 -112 62 -152C56 -188 32 -218 -6 -222Z', '#fff2dc'); s.path('M4 -26C22 -28 32 -36 40 -46C62 -70 70 -112 62 -152L30 -140C32 -96 26 -56 4 -26Z', '#e2bfae')
        s.path('M-58 -136q7 5 14 0M-34 -140q7 5 14 0M-10 -138q6 5 12 0M-66 -116q7 5 14 0M-44 -118q8 6 16 0M-20 -118q7 5 14 0M-60 -96q8 6 16 0M-36 -98q8 6 16 0M-12 -98q7 5 13 0M-52 -76q8 6 16 0M-28 -78q8 6 16 0M-4 -78q6 5 12 0M-42 -57q8 6 15 0M-19 -59q7 6 15 0M-30 -41q8 5 15 0', stroke='#6a4a72', sw=5)
        s.path('M-24 -14L-44 2M-23 -14L-27 5M-22 -14L-8 3M13 -14L-6 3M14 -14L12 6M15 -14L31 3', stroke='#ffc531', sw=9); s.path('M-44 2l-6 5M-27 5l-2 6M-8 3l4 6M-6 3l-5 6M12 6v6M31 3l5 5', stroke='#2b2150', sw=4.6)
        s.path('M4 -222C38 -218 66 -186 78 -146C90 -104 96 -56 122 -8C98 -6 70 -20 50 -40C22 -68 4 -104 0 -142C-3 -174 -8 -204 4 -222Z', F1); s.path('M78 -146C90 -104 96 -56 122 -8C98 -6 70 -20 50 -40C66 -58 80 -100 78 -146Z', F2)
        s.path('M12 -176q9 9 18 0q9 9 18 -1M6 -154q9 9 19 0q9 9 19 0q8 8 16 -1M6 -132q9 9 19 0q9 9 19 0q9 8 17 -1M12 -110q9 9 19 0q9 9 19 0q8 8 15 -1M22 -88q9 9 18 0q9 8 18 -1', stroke=F0, sw=4); s.path('M64 -84L88 -30M56 -66L74 -32M74 -102L98 -34', stroke=F0, sw=3.4)
    with s.at(x - 20 * k, y - 236 * k, k, -7):
        s.path('M-44 6C-52 -30 -24 -58 8 -54C40 -50 54 -20 44 14C38 34 6 42 -18 36C-36 32 -42 20 -44 6Z', '#fff2dc')
        s.path('M-45 -2C-48 -34 -22 -60 10 -56C46 -51 60 -14 44 24C38 36 26 40 16 40C22 26 22 8 12 -2C2 -8 -10 -10 -20 -10C-30 -10 -38 -8 -45 -2Z', F3); s.path('M-22 -12C-10 -12 -2 -6 -2 6C-2 22 -10 34 -20 40C-30 32 -34 16 -31 2Q-28 -8 -22 -12Z', F3); s.path('M-28 -38Q-10 -52 12 -46', stroke=F1, sw=6)
        s.path('M-42 -8C-60 -12 -76 0 -77 24C-68 14 -56 13 -42 16Z', '#8fa2dc'); s.path('M-58 -8C-70 -2 -76 10 -77 24C-72 18 -66 15 -60 14Q-64 2 -58 -8Z', F3); s.path('M-44 -10Q-56 -12 -60 -6L-56 4Q-50 2 -42 4Z', '#ffc531')
        s.circle(-22, -9, 13, '#ffc531'); s.circle(-23, -8, 10, NIGHT); s.circle(-26.5, -12, 3.6, '#ffffff')
falcon(1396, 2004, .86)
for a, b, r_ in ((1282, 2060, 38), (1316, 2050, -40), (520, 2152, 100)):
    with s.at(a, b, 1, r_): s.ellipse(3, 6, 13, 7, NIGHT, opacity=.25); s.path('M-8 -2C-9 10 -4 17 0 21C4 17 9 10 8 -2Z', '#e59a45'); s.path('M2 -2H8C9 10 4 17 0 21Q5 10 2 -2Z', '#b5633a'); s.path('M-11 0Q-11 -11 0 -11T11 0Q0 5 -11 0Z', '#7a4632'); s.line(0, -11, 1, -16, '#7a4632', 3.4)

# ------------------------------------------------------------------ red maple and oak leaves, close enough to touch
for a in ((70, 2140, 46, 70, SUN, MAPLE, .6), (196, 2132, 40, 200, FIRE, OAK, .6), (560, 2150, 42, 120, RED, MAPLE, .6), (958, 2140, 46, -40, SUN, OAK, .6), (1212, 2070, 44, 100, FIRE, MAPLE, .6), (1330, 2084, 36, 240, SUN, MAPLE, .6), (1160, 2030, 32, 20, RED, OAK, .6), (1540, 2086, 46, -70, RED, MAPLE, .6)): leaf(*a)
s.path('M1712 2150Q1660 2080 1652 2000T1612 1880M1652 2000Q1636 1968 1606 1962M1668 2060Q1690 2010 1708 1990M1640 1950Q1664 1916 1690 1900', stroke='#5a2a3c', sw=9)
for a in ((1612, 1884, 92, -14, FIRE), (1608, 1962, 84, -74, SUN), (1690, 1902, 98, 34, RED), (1654, 2002, 84, 48, SUN), (1666, 2064, 100, -58, RED), (1706, 1996, 104, 62, FIRE), (1690, 2110, 112, -30, SUN), (1640, 1948, 78, 4, RED), (1712, 2180, 120, -72, RED)): leaf(*a)
for a in ((-6, 2196, 120, 30, RED), (62, 2214, 104, 12, SUN, OAK), (128, 2220, 92, 46, FIRE)): leaf(*a)

s.save('/home/user/sky-book/art/open-yale.svg')
