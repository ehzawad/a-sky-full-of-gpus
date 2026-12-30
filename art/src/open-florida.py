"""Chapter opener: University of Florida, Gainesville. Dusk at Lake Alice, when the bats leave the bat houses.

From back to front: star sky (one star per GPU, drawn by the kit from the data file) / sunset thunderclouds with the ribbon of bats /
far woods and golden Paynes Prairie with bison and horses / Century Tower, the University Auditorium and the white bat houses on poles /
the lakeside pavilion, live oaks with Spanish moss, cabbage palms / the lake, egret, boardwalk / turtles, cypress, water lilies /
Chip with binoculars and an umbrella (regular bat watchers really bring one) / saw palmetto and pickerelweed.
Rank, name and counts are never typed here. Nothing above skyline() except stars and title."""
import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('florida')
s = Scene('open-florida', u.palette, w=1700, h=2200, title=u.name.replace('\n', ' ') + ' under its GPU sky',
          desc='Dusk at a campus lake. A ribbon of bats pours from white bat houses on tall poles and swirls across glowing storm clouds, beside a tall '
               'brick bell tower. On a boardwalk, Chip watches them with binoculars and a yellow umbrella. Turtles sit on a log and bison graze far away.')
R = random.Random(29)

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
def spline(pts, t):
    """Point and direction at t (0..1) on a Catmull-Rom curve."""
    n = len(pts) - 1; i = min(n - 1, int(t * n)); f = t * n - i; g = lambda j: pts[max(0, min(n, j))]; a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
    v = [.5 * (2 * b[k] + (c[k] - a[k]) * f + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * f * f + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * f ** 3) for k in range(len(b))]
    w = [.5 * ((c[k] - a[k]) + 2 * (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * f + 3 * (3 * b[k] - a[k] - 3 * c[k] + e[k]) * f * f) for k in range(len(b))]
    return v, w
def strip(pts, col, n=16):
    """A bending, tapering band through (x, y, width) points: branches, necks."""
    a, b = [], []
    for k in range(n + 1):
        (x, y, w), (dx, dy, _) = spline(pts, k / n); L = math.hypot(dx, dy) or 1; a.append((x - dy / L * w / 2, y + dx / L * w / 2)); b.append((x + dy / L * w / 2, y - dx / L * w / 2))
    a[0], a[-1], b[0], b[-1] = [(*v, 0) for v in (a[0], a[-1], b[0], b[-1])]; s.path(sm(a + b[::-1]), col)
def vgrad(y0, y1, *st):
    """Top to bottom gradient in page units, shared by many shapes without a seam. st: colours or (0..1, colour)."""
    i = s._id(); n = len(st) - 1; st = [c if isinstance(c, tuple) else (k / n, c) for k, c in enumerate(st)]
    s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="0" y1="{f1(y0)}" x2="0" y2="{f1(y1)}">' + ''.join(f'<stop offset="{f1(100*o)}%" stop-color="{c}"/>' for o, c in st) + '</linearGradient>')
    return f'url(#{i})'
def moonlet(x, y, r, a=222, h=58, t=.15):
    """Thin crescent on the edge of a round puff; a = side that it sits on (222 = upper left)."""
    a, h = math.radians(a), math.radians(h); p = lambda q: (x + r * math.cos(q), y + r * math.sin(q)); (x0, y0), (x1, y1) = p(a - h), p(a + h)
    c = r * math.sin(h); z = max(.5, r * (1 - math.cos(h)) - t * r); r2 = (c * c + z * z) / (2 * z)
    return f'M{f1(x0)} {f1(y0)}A{f1(r)} {f1(r)} 0 0 1 {f1(x1)} {f1(y1)}A{f1(r2)} {f1(r2)} 0 0 0 {f1(x0)} {f1(y0)}Z'
def puffs(cs, fill, hi, t=.15, op=None, h=58):
    """Round puffs, high (back) to low (front), each with a lit upper left edge."""
    for x, y, r in sorted(cs, key=lambda c: c[1]): s.circle(x, y, r, fill); s.path(moonlet(x, y, r, t=t, h=h), hi(x, y) if callable(hi) else hi, opacity=op)
def blob(cs, col):
    """Many circles as one flat paper-cut shape."""
    n = lambda v: str(round(v)); s.path(''.join(f'M{n(x-r)} {n(y)}a{n(r)} {n(r)} 0 1 1 {n(2*round(r))} 0a{n(r)} {n(r)} 0 1 1 {n(-2*round(r))} 0Z' for x, y, r in cs), col)
def crown(x, y, rx, ry, r, r_, n=18):
    """Circles that fill a flat oval with a bumpy, leafy edge."""
    cs = [(x + math.cos(a) * rx * r_.uniform(.88, 1.06), y + math.sin(a) * ry * r_.uniform(.85, 1.08), r * r_.uniform(.78, 1.25)) for a in (2 * math.pi * (k + r_.uniform(-.25, .25)) / n for k in range(n))]
    return cs + [(x + rx * f, y + ry * g, min(ry * 1.02, rx * .5)) for f, g in ((-.5, 0), (0, -.05), (.5, 0), (-.25, 0), (.25, 0))]
def lens(x, y, w, h, fill, op=None):
    """One flat ripple of light on water."""
    s.path(f'M{f1(x-w/2)} {f1(y)}Q{f1(x)} {f1(y-h)} {f1(x+w/2)} {f1(y)}Q{f1(x)} {f1(y+h)} {f1(x-w/2)} {f1(y)}Z', fill, opacity=op)
def waterline(x, y, w, col='#b9f3e6'):
    for k, (dx, dy, f) in enumerate(((0, 0, 1), (-.16, 9, .62), (.2, 13, .5))): lens(x + dx * w, y + dy, w * f, 5.5 - k, col, .85 - .15 * k)
MOSS = ['#7fb9aa', '#9ccdb6', '#bfe2c6']
def moss(x, y, L, w, col, r_):
    """A soft, wavy strand of Spanish moss with a thin side strand."""
    f = r_.choice((-1, 1)); g = lambda k: f1(w * k * f)
    s.path(f'M{f1(x)} {f1(y)}q{g(-1.1)} {f1(L*.28)} {g(-.25)} {f1(L*.52)}t{g(.35)} {f1(L*.48)}q{g(.75)} {f1(-L*.26)} {g(.3)} {f1(-L*.5)}t{g(.75)} {f1(-L*.5)}ZM{f1(x+w*f)} {f1(y)}q{g(-.5)} {f1(L*.3)} {g(.35)} {f1(L*.62)}q{g(.45)} {f1(-L*.34)} {g(.3)} {f1(-L*.62)}Z', col)

# ================================================================== sky, stars, title
CL = [(300,1082,88),(385,1064,86),(458,1108,80),(225,1138,84),(532,1162,82),(350,1185,130),(150,1192,80),(604,1210,76),(250,1265,130),(455,1270,130),
      (790,1148,82),(868,1140,76),(722,1192,78),(940,1200,76),(990,1268,70),(830,1255,130),(662,1246,78),(60,1182,80),(-8,1164,78),(112,1255,100),(20,1295,120),
      (120,1365,130),(330,1375,140),(560,1360,130),(760,1375,140),(950,1365,100),(1030,1354,68),(1010,1420,80)]                                       # left thundercloud: x, y, r
CR = [(1520,1180,88),(1602,1194,88),(1452,1230,78),(1682,1174,92),(1396,1292,68),(1560,1295,130),(1665,1295,120),(1455,1350,100),(1392,1392,62)]      # right thundercloud
FB = [(30,1408,80),(130,1388,88),(250,1412,78),(345,1428,68),(450,1408,84),(560,1428,72),(655,1404,88),(765,1424,78),(860,1410,82),(960,1430,72),(1048,1446,56),(1110,1468,44),
      (1172,1484,42),(1240,1490,44),(1300,1490,42),(1348,1482,46),(1400,1452,62),(1484,1430,78),(1592,1420,84),(1690,1440,78)]                         # low bank in front
TX, TB, TH = 1250, 1600, 692                                          # Century Tower: near corner, foot, height
top_of = lambda cs, x: min([y - math.sqrt(r * r - (x - a) ** 2) for a, y, r in cs if abs(x - a) < r] + [1420])
def skyline():
    out = []
    for x in range(0, 1701, 5):
        y = top_of(CL + CR + FB, x) - 7
        if TX - 104 <= x <= TX + 84: y = min(y, TB - TH - 6)          # tower
        if 1440 <= x <= 1500: y = min(y, 1158)                        # spire
        if x >= 1520: y = min(y, 1100)                                # cypress
        out.append((x, y))
    return out
# The text box of the big numeral is taller than its ink: keep all of it free of stars, whatever the rank is.
s.opener(u.rank, u.name, u.counts, skyline=skyline(), sky=['#0a1d54', '#0a5789', '#23b3ae'], avoid=[(50, 0, text_w(str(u.rank), 330, 900) + 78, 450)])

# ================================================================== sunset thunderclouds
g1 = vgrad(960, 1500, '#ffdcae', '#ffa184', '#f0708a', '#a85bb8', '#8a55b5'); rim = lambda y0, h: lambda x, y: mix('#fff3d8', '#ff9d92', max(0, min(1, (y - y0) / h)))
s.rect(-10, 1370, 1060, 240, g1); puffs(CL, g1, rim(1060, 330), op=.8)
s.rect(1400, 1360, 310, 240, g1); puffs(CR, g1, rim(1130, 260), op=.8)
g2 = vgrad(1290, 1520, '#ffd9a6', '#ff9f83', '#ff8a86'); s.rect(-10, 1484, 1720, 130, g2); puffs(FB, g2, '#fff0cf', op=.75)

# ================================================================== far woods, golden prairie, bison and horses
puffs([(x, 1490 + 7 * math.sin(x / 47) + R.uniform(-5, 5), R.uniform(17, 30)) for x in range(-10, 1720, 27)], '#2a8791', '#5cb9ae', t=.13, op=.8); s.rect(-10, 1490, 1720, 140, '#2a8791')
s.path(sm([(-20,1506,0),(120,1500),(300,1507),(520,1501),(760,1507),(1000,1502),(1200,1508,0),(1200,1650,0),(-20,1650,0)]), vgrad(1500, 1625, '#ffe08a', '#ffc04a', '#f08f3e'))
s.path('M-20 1506' + ''.join(f'q30 {R.choice([-5,-3,-6])} 61 {(-1)**k}' for k in range(20)), stroke='#fff2b8', sw=5, opacity=.8)
tufts = {'#d9772f': '', '#e58b34': '', '#fff0b0': ''}
for _ in range(72):
    x, y = R.uniform(0, 1000), R.uniform(1522, 1600); h = 7 + (y - 1510) * .12
    tufts[R.choice(list(tufts))] += f'M{f1(x-h*.5)} {f1(y)}q1 {f1(-h*.7)} {f1(-h*.2)} {f1(-h)}M{f1(x)} {f1(y)}v{f1(-h*1.25)}M{f1(x+h*.5)} {f1(y)}q-1 {f1(-h*.7)} {f1(h*.2)} {f1(-h)}'
for c, d in tufts.items(): s.path(d, stroke=c, sw=2.6)
def bison(x, y, k, flip=False):
    with s.at(x, y, k, 0, flip):
        s.ellipse(2, 0, 58, 5, '#a8512c', opacity=.45); d = '#3e1f2b'
        for lx, w in ((-24, 9), (-13, 8), (27, 9), (39, 8)): s.path(f'M{lx} -26h{w}l-1 26h{2-w}Z', d if lx in (-13, 27) else '#54292e')
        s.path('M49 -40q10 10 5 24', stroke=d, sw=3)
        s.path(sm([(50,-34),(47,-51),(30,-60),(8,-66),(-10,-78),(-26,-76),(-38,-60),(-36,-30),(-22,-18),(8,-21),(34,-18)]), '#8a4a35')
        s.path(sm([(-8,-79),(-27,-77),(-40,-62),(-54,-52),(-62,-34),(-58,-20),(-50,-10,0),(-42,-20),(-30,-13),(-14,-18),(-6,-44)]), d)
        s.path('M-50 -50q-9 -6 -5 -16q5 9 13 9Z', '#ffe9c4'); s.circle(-53, -36, 2.4, '#ffffff'); s.path('M10 -63q20 2 34 13', stroke='#c0744d', sw=4)
def horse(x, y, k, col, mane, flip=False, up=False):
    """up=True looks around, otherwise it grazes."""
    with s.at(x, y, k, 0, flip):
        s.ellipse(0, 0, 46, 4.5, '#a8512c', opacity=.45); d = darken(col, .3)
        for a, b in ((-30, -33), (-22, -19), (18, 15), (25, 28)): s.path(f'M{a-4} -30L{b-2.5} 0h6L{a+5} -30Z', d if a in (-22, 18) else col)
        s.path('M-39 -47q-12 8 -8 30q7 -10 13 -22Z', mane)
        if up: s.path(sm([(-40,-44),(-30,-53),(-4,-49),(14,-54),(27,-70),(36,-84),(41,-90,0),(45,-82),(58,-68),(56,-61),(44,-65),(38,-56),(32,-36),(18,-26),(-10,-25),(-34,-28)]), col); s.path('M12 -54Q26 -70 37 -88L40 -84Q34 -64 24 -52Z', mane); s.circle(47, -75, 2, NIGHT)
        else: s.path(sm([(-40,-44),(-30,-53),(-4,-49),(14,-54),(30,-44),(42,-22),(47,-6),(43,0),(35,-6),(26,-22),(20,-28),(-10,-25),(-34,-28)]), col); s.path('M10 -55Q32 -48 42 -24L36 -26Q26 -42 10 -48Z', mane); s.circle(41, -13, 2, NIGHT)
horse(650, 1530, .74, '#fff0d8', '#c9a27a', False, True); horse(718, 1521, .54, '#c8713f', '#5a2a32'); bison(800, 1541, .84); bison(872, 1526, .54)

# ================================================================== Century Tower, seen from its corner, and the University Auditorium
STONE, STONE2 = '#fff3df', '#d9b6c6'
def tower():
    lit, shd = '#ea7550', '#a23a49'; L, Q = -90, 72
    q = lambda x, h: (TX + x, TB - h + abs(x) * .16 * h / TH)          # lines above eye level fall away from the near corner
    face = lambda x0, x1, h0, h1, c: s.poly([q(x0, h0), q(x1, h0), q(x1, h1), q(x0, h1)], c)
    # plain brick shaft with flat corner buttresses
    face(L, 0, 0, 505, lit); face(0, Q, 0, 505, shd); face(L + 18, -19, 0, 498, darken(lit, .1)); face(14, Q - 13, 0, 498, darken(shd, .16))
    for x0, x1, c in ((L, 0, darken(lit, .3)), (0, Q, darken(shd, .34))):
        s.path(''.join(f'M{f1(q(x0,h)[0])} {f1(q(x0,h)[1])}L{f1(q(x1,h)[0])} {f1(q(x1,h)[1])}' for h in range(16, 500, 13)), stroke=c, sw=1.7, dash='11 4', cap='butt', opacity=.5)
    for x, c in ((L + 18, darken(lit, .28)), (-19, lighten(lit, .35)), (14, darken(shd, .35)), (Q - 13, lighten(shd, .2))): s.line(*q(x, 0), *q(x, 498), c, 2.6)
    s.line(*q(0, 0), *q(0, 505), lighten(lit, .45), 3); s.line(*q(Q - 2, 0), *q(Q - 2, 502), '#ee8f80', 4)      # near corner; glow of the right cloud on the shaded edge
    # bell stage: small louvres below, two tall pointed openings above, a bell in each
    face(L + 3, 0, 520, 640, lit); face(0, Q - 3, 520, 640, shd)
    for x0, x1, st, dk in ((-70, -18, STONE, '#b0718a'), (13, Q - 15, STONE2, '#6b3357')):
        face(x0, x1, 518, 650, st); w = (x1 - x0) / 4
        for i in range(2):
            for j in range(4): face(x0 + w * (j + .25), x0 + w * (j + .78), 526 + i * 16, 536 + i * 16, dk)
        for j in range(2):
            a, b = x0 + (x1 - x0) * (.06 + j * .48), x0 + (x1 - x0) * (.46 + j * .48); m = (a + b) / 2
            s.path('M' + 'L'.join(f'{f1(v[0])} {f1(v[1])}' for v in (q(a, 562), q(b, 562), q(b, 618))) + 'Q{} {} {} {}Q{} {} {} {}Z'.format(*[f1(v) for v in (*q(b, 630), *q(m, 640), *q(a, 630), *q(a, 618))]), '#ffcf4a' if x0 < 0 else '#f29a3a')
            bx, by = q(m, 604); z = (b - a) * .34; s.path(f'M{f1(bx-z)} {f1(by+15)}q{f1(z*.4)} -4 {f1(z*.45)} -12a{f1(z*.55)} 6 0 0 1 {f1(z*1.1)} 0q0 8 {f1(z*.45)} 12Z', '#7a3145')
    face(L - 6, 0, 502, 520, STONE); face(0, Q + 6, 502, 520, STONE2); face(L - 6, 0, 502, 507, '#e2c3c4'); face(0, Q + 6, 502, 507, '#a97f9c')
    # white stone crown with corner turrets
    face(L + 2, 0, 640, 668, STONE); face(0, Q - 2, 640, 668, STONE2)
    for x0, x1, c, n in ((L + 12, -14, '#e0c3c8', 8), (14, Q - 12, '#a97f9c', 6)):
        for j in range(n): x = x0 + (x1 - x0) * (j + .5) / n; s.line(*q(x, 643), *q(x, 662), c, 2.4)
        m = (x0 + x1) / 2; s.poly([q(m - 6, 666), q(m, 684), q(m + 6, 666)], STONE if x0 < 0 else STONE2)
    for cx, w, top, a, b in ((L + 3, 9, 682, STONE, STONE2), (Q - 3, 8, 682, '#eed6d6', '#b98da8'), (0, 13, 692, STONE, STONE2)):
        X, Y = q(cx, 0)[0], lambda h: q(cx, h)[1]; half = [(X, Y(top)), (X + w * .4, Y(672)), (X + w * .66, Y(top - 6)), (X + w, Y(670)), (X + w, Y(606)), (X + w * .66, Y(592)), (X + w * .33, Y(606)), (X, Y(588))]
        s.poly(half + [(2 * X - x, y) for x, y in half[-2:0:-1]], a); s.poly(half, b)
def auditorium():
    lit, mid = '#ea7550', '#c4504d'
    s.rect(1454, 1378, 44, 60, STONE); s.rect(1478, 1378, 20, 60, STONE2)                                                                              # lantern of the spire; the ridge hides its foot
    s.poly([(1408,1510),(1710,1520),(1710,1640),(1408,1640)], mid); s.poly([(1374,1424),(1650,1433),(1716,1522),(1408,1512)], vgrad(1424, 1522, '#f8674a', '#c93a48'))
    for k in range(1, 14): a = k / 14; s.line(1374 + 276 * a, 1424 + 9 * a, 1408 + 308 * a, 1512 + 10 * a, '#a82f45', 2, opacity=.45)
    for k in range(1, 6): f = k / 6; s.line(1374 + 34 * f, 1424 + 88 * f, 1650 + 66 * f, 1433 + 89 * f, '#ff9a72', 2, opacity=.4)
    s.path('M1374 1424L1652 1433', stroke=STONE, sw=6); s.path('M1408 1514L1716 1524', stroke=STONE2, sw=7)
    win = lambda x, y, w, b: f'M{x-w} {b}V{f1(y+w)}Q{f1(x-w*.86)} {f1(y+w*.2)} {x} {f1(y-w*.45)}Q{f1(x+w*.86)} {f1(y+w*.2)} {x+w} {f1(y+w)}V{b}Z'
    for x in range(1434, 1700, 46): y = 1532 + (x - 1408) * .033; s.path(win(x, y, 14, 1640), STONE2); s.path(win(x, y + 7, 9, 1640), '#ffd75e'); s.line(x, y + 4, x, 1640, '#b9574c', 2.6)
    s.poly([(1338,1640),(1338,1514),(1374,1418),(1410,1514),(1410,1640)], lit); s.path('M1334 1518L1374 1414L1414 1518', stroke=STONE, sw=8); s.path('M1374 1416v-16', stroke=STONE, sw=7); s.circle(1374, 1396, 5, STONE)
    s.path(win(1374, 1516, 18, 1640), STONE); s.path(win(1374, 1524, 13, 1640), '#ffd75e'); s.path('M1374 1518V1640M1361 1550H1387', stroke='#b9574c', sw=2.6)
    for x in (1457, 1471, 1485): s.path(f'M{x} 1424V1394q1 -8 5 -11q4 3 5 11V1424Z', '#7a2f52' if x > 1470 else '#8f3a58')
    s.poly([(1459,1378),(1476,1200),(1493,1378)], '#c65f68'); s.poly([(1476,1200),(1493,1378),(1479,1378)], '#7f2f52'); s.poly([(1474.2,1216),(1476,1166),(1477.8,1216)], '#7f2f52'); s.path('M1459.5 1377L1474 1226', stroke='#ffd9b8', sw=2.4)
    for x in (1454, 1465, 1487, 1498): s.poly([(x - 4, 1382), (x, 1356), (x + 4, 1382)], STONE if x < 1476 else STONE2)
tower(); auditorium()

# ================================================================== bats: one shape in three wing positions, half a wingspan = 50 units
WING = [[(3,-9),(7.5,-17),(9,-8.5),'q',(15,-9),(23,-18),'q',(40,-17),(50,0),'q',(42,-4),(37,6),'q',(31,0),(24,9),'q',(18,4),(11,11),'q',(7,13),(0,21)],
        [(3,-9),(7.5,-17),(9,-8.5),'q',(13,-11),(19,-25),'q',(33,-35),(47,-32),'q',(39,-26),(37,-14),'q',(31,-18),(25,-4),'q',(18,-7),(11,6),'q',(7,11),(0,20)],
        [(3,-9),(7.5,-17),(9,-8.5),'q',(16,-12),(26,-13),'q',(41,-4),(45,21),'q',(37,11),(31,18),'q',(27,8),(20,14),'q',(15,7),(10,11),'q',(7,14),(0,20)]]
def bat_path(w):
    seg = []; i = 0
    while i < len(w):
        if w[i] == 'q': seg.append((w[i + 1], w[i + 2])); i += 3
        else: seg.append((w[i],)); i += 1
    pts = [(0, -8)] + [g[-1] for g in seg]; d = 'M0 -8' + ''.join(('Q' if len(g) > 1 else 'L') + ' '.join(f'{f1(a)} {f1(b)}' for a, b in g) for g in seg)
    for j in range(len(seg) - 1, -1, -1): d += (f'Q{f1(-seg[j][0][0])} {f1(seg[j][0][1])} ' if len(seg[j]) > 1 else 'L') + f'{f1(-pts[j][0])} {f1(pts[j][1])}'
    return d + 'Z'
BAT = [s._id('b') for _ in WING]; s.defs += [f'<path id="{i}" d="{bat_path(w)}"/>' for i, w in zip(BAT, WING)]
def barn(x, y, k, louvres=False):
    """Bat house: a white barn with a bent barn roof on tall poles, seen from its front corner; x, y = foot of the middle front pole."""
    dx, dy = 60, -12
    with s.at(x, y, k):
        s.path('M-104 2Q20 -22 160 -14Q60 20 -104 2Z', '#c96f33', opacity=.6)
        for px in (-80, 0, 80): s.rect(px + dx - 5, -124 + dy, 10, 126, '#7a5555')
        for px in (-82, 0, 82): s.rect(px - 6, -122, 12, 130, '#b98a63'); s.rect(px + 1, -122, 5, 130, '#8f6455')
        s.poly([(84,-164),(84 + dx,-164 + dy),(84 + dx,-116 + dy),(84,-116)], '#a9b3dc'); s.poly([(84,-140),(84 + dx,-140 + dy),(84 + dx,-116 + dy),(84,-116)], '#4f2f45')
        s.poly([(0,-264),(dx,-264 + dy),(48 + dx,-240 + dy),(48,-240)], '#f3f6ff'); s.poly([(48,-240),(48 + dx,-240 + dy),(94 + dx,-160 + dy),(94,-160)], '#bcc8ea')
        for f in (.2, .4, .6, .8): s.path(f'M{f1(dx*f)} {f1(-264+dy*f)}l48 24l46 80', stroke='#93a3d2', sw=2.6)
        s.poly([(-84,-140),(-84,-164),(-92,-162),(-48,-240),(0,-264),(48,-240),(92,-162),(84,-164),(84,-140)], '#fffaf2'); s.poly([(0,-264),(48,-240),(92,-162),(84,-164),(84,-140),(30,-140)], '#ebe4f5')
        s.path(''.join(f'M{v} -142V{f1(-262+abs(v)*.5 if abs(v)<48 else -238+(abs(v)-48)*1.75)}' for v in range(-72, 80, 12)), stroke='#d5cbe6', sw=2)
        s.path('M-84 -164H84', stroke='#b9aed6', sw=3); s.rect(-86, -142, 172, 26, '#8a4f3f'); s.rect(-86, -142, 172, 7, '#b0694c'); s.rect(-86, -118, 172, 6, '#2a1636')
        s.path('M-93 -160L-48 -240L0 -265L48 -240L93 -160', stroke='#8fa0cf', sw=8, cap='butt')
        if louvres:
            for v in (-34, 2): s.rect(v, -196, 30, 30, '#3a2a5c', r=2); s.path(''.join(f'M{v+5} {-190+j*6}h20' for j in range(4)), stroke='#cfd6ef', sw=2.6)
        s.raw(f'<use href="#{BAT[0]}" transform="translate(0 -218) scale(.62)" fill="#2a1650"/>')
def palm(x, y, h, lean=0, r=64, c1='#1c9478', c2='#6bdc97', c3='#0f6064'):
    """Cabbage palm (the state tree) with fan leaves."""
    tx, ty = x + lean, y - h; w = max(6, h * .042); side = lambda a, b: f'{f1(x+a*w+lean*.2)} {f1(y-h*.5)} {f1(tx+b*w)} {f1(ty)}'
    s.path(f'M{f1(x-w)} {f1(y)}Q{side(-.6, -.6)}H{f1(tx+w*.6)}Q{f1(x+w*.6+lean*.2)} {f1(y-h*.5)} {f1(x+w)} {f1(y)}Z', '#b57e62'); s.path(f'M{f1(x+w*.1)} {f1(y)}Q{side(.1, 0)}H{f1(tx+w*.6)}Q{f1(x+w*.6+lean*.2)} {f1(y-h*.5)} {f1(x+w)} {f1(y)}Z', '#7a4a4f')
    def leaf(deg, k, col):
        a = math.radians(deg); d = ''; bx, by = tx + math.cos(a) * r * .07, ty + math.sin(a) * r * .07
        for j in range(-4, 5):
            q = a + j * .17; L = r * k * (1 - .03 * j * j); ex, ey = bx + math.cos(q) * L, by + math.sin(q) * L + L * .15 * (1 + abs(math.cos(q))); nx, ny = -math.sin(q) * r * .06, math.cos(q) * r * .06
            mx, my = bx + math.cos(q) * L * .55, by + math.sin(q) * L * .55; d += f'M{f1(bx)} {f1(by)}Q{f1(mx+nx)} {f1(my+ny)} {f1(ex)} {f1(ey)}Q{f1(mx-nx)} {f1(my-ny)} {f1(bx)} {f1(by)}Z'
        s.path(d, col)
    for a in (62, 118, 30, 150, 90): leaf(a, .96, c3)
    for a in (2, 178, -28, 208, 40, 140): leaf(a, 1.02, c1)
    s.circle(tx, ty, r * .17, c1)
    for a in (-58, 238, -90, -14, 194): leaf(a, .9, c2 if a in (-58, 238, -90) else '#36b987')
palm(520, 1610, 206, 14, 50); barn(398, 1592, .84, True); barn(138, 1600, 1.0)

# the ribbon: many tiny bats at the houses, fewer and bigger ones near us; none may leave the clouds, because the sky belongs to the stars
STREAM = [(150,1510),(290,1497),(455,1484),(650,1458),(820,1405),(922,1318),(905,1222),(780,1178),(610,1176),(420,1206),(230,1240),(70,1222),(-70,1168)]
NEAR = [(286,1238,158,-9,0),(96,1158,112,12,1),(556,1208,104,8,2)]      # three close ones with faces: x, y, wingspan, turn, wings
def stream():
    done = [(x, y, z * 1.0) for x, y, z, _, _ in NEAR] + [(682, 1472, 84)]; o = ''      # keep clear of the close bats and of the white horse's face
    for want, small, gap in ((235, 1, .43), (125, .56, .40)):           # second pass: smaller, farther bats fill the gaps
        n = tries = 0
        while tries < 7000 and n < want:
            tries += 1; t = R.random() ** (1.02 if small == 1 else .8); (x, y), (vx, vy) = spline(STREAM, t); L = math.hypot(vx, vy) or 1; off = max(-1.9, min(1.9, R.gauss(0, .9))); wd = 8 + 27 * t ** 1.1
            x += -vy / L * off * wd; y += vx / L * off * wd; z = max(11, (13 + 58 * t ** 1.8) * R.uniform(.82, 1.2) * small)
            if any(math.hypot(x - a, (y - b) * 1.35) < (z + c) * gap for a, b, c in done) or not (z * .3 < x < 1700): continue
            if y - z * .42 < max(top_of(CL + FB, x + e * z * .45) for e in (-1, 0, 1)) + 5: continue
            done.append((x, y, z)); n += 1; a = math.degrees(math.atan2(vy, vx)); a = (a + 90) % 180 - 90
            o += f'<use href="#{R.choice(BAT)}" transform="translate({round(x)} {round(y)}) rotate({round(a*.45+R.uniform(-16,16))}) scale({z/100*R.uniform(.74,1):.2f} {z/100:.2f})"/>'
    s.raw(f'<g fill="#2a1450">{o}</g>')
def near_bat(x, y, w, turn, pose):
    with s.at(x, y, w / 100, turn):
        s.raw(f'<use href="#{BAT[pose]}" fill="#371a80"/>'); wrist, tips = (((23,-17),((49,-1),(37,5),(24,8))), ((19,-24),((46,-31),(36,-14),(25,-5))), ((26,-12),((44.5,20),(31,17),(20,13))))[pose]
        s.path(''.join(f'M{f*wrist[0]} {wrist[1]}L{f*a} {b}' for f in (-1, 1) for a, b in tips), stroke='#7d59dd', sw=1.3)
        for f in (-1, 1): s.poly([(f*8.6,-12),(f*11,-27),(f*1.4,-18)], '#6238b8'); s.poly([(f*7.6,-15),(f*9.4,-23),(f*4,-18)], '#ff9fb8')
        s.path(sm([(0,-10),(9,-5),(10,6),(5,17),(0,21),(-5,17),(-10,6),(-9,-5)]), '#6238b8'); s.ellipse(0, 8, 5.6, 8.5, '#9a78ea'); s.circle(0, -10.5, 9.4, '#6238b8')
        for f in (-1, 1): s.circle(f * 3.9, -11.5, 3.3, '#ffffff'); s.circle(f * 3.9 + .4, -11.1, 1.8, NIGHT); s.circle(f * 7, -7.2, 1.5, '#ff8fb0')
        s.path('M-3 -6.2q3 3.2 6 0', stroke='#ffffff', sw=1.3)
stream()
for b in NEAR: near_bat(*b)

# ================================================================== Lake Alice: the glowing sky upside down
SHORE = 1620
LAKE = vgrad(1616, 2200, (0, '#ffbd93'), (.09, '#ff9c93'), (.19, '#c98fb4'), (.32, '#54b9bd'), (.55, '#1596a5'), (1, '#0a5077'))
s.rect(-10, SHORE, 1720, 600, LAKE)
s.path(f'M-20 {SHORE-6}V{SHORE+4}' + ''.join(f'q{f1(w*.5)} {f1(h)} {f1(w)} 0' for w, h in [(R.uniform(46, 120), R.uniform(18, 44)) for _ in range(24)]) + f'V{SHORE-6}Z', '#17898a', opacity=.8)
def reflect(x, w, y0, y1, col, n, op=.75, seed=0):
    """Broken mirror image: strips of colour, wider apart as they come nearer."""
    r_ = random.Random(f'r{x}{seed}')
    for k in range(n): f = k / n; lens(x + r_.uniform(-.14, .14) * w, y0 + (y1 - y0) * f ** 1.25, w * r_.uniform(.55, 1.1) * (1 - .35 * f), 3 + 5 * f, col, round(op * (1 - .55 * f), 2))
reflect(140, 170, 1644, 1800, '#fff8ee', 11, .85); reflect(400, 140, 1644, 1760, '#fff8ee', 9, .8); reflect(1246, 150, 1646, 1950, '#d9553f', 22, .8); reflect(1215, 60, 1646, 1900, '#ff9a6c', 14, .7, 3); reflect(1026, 70, 1640, 1740, '#ffe27a', 8, .95)
for k in range(95):
    f = R.random() ** .8; lens(R.uniform(-40, 1740), 1652 + 540 * f, R.uniform(40, 90) * (1 + 2.1 * f), 2.4 + 4.5 * f, '#ffe3bd' if f < .22 else ('#a9ece0' if R.random() < .6 else '#5fd3cf'), round(R.uniform(.4, .75), 2))

# ================================================================== far shore: live oaks with Spanish moss, bushes, the lakeside pavilion
def oak(x, y, w, h, dark='#0d5f68', mid='#198c78', lite='#5fcf95', drape=.36, n=13, seed=0):
    """Live oak: short trunk, wide low crown in three tones, long drapes of moss."""
    r_ = random.Random(f'oak{x}{seed}'); cy = y - h * .68; P = lambda *v: ' '.join(f'{f1(x+a*w)} {f1(y-b*h)}' for a, b in v)
    s.path(f'M{P((-.045,0))}Q{P((-.03,.22),(-.27,.5))}L{P((-.17,.54))}Q{P((-.03,.36),(-.01,.58))}H{f1(x+w*.05)}Q{P((.05,.35),(.23,.54))}L{P((.3,.48))}Q{P((.06,.24),(.06,0))}Z', '#5a3548'); blob(crown(x, cy + h * .04, w * .43, h * .16, h * .11, r_), dark)
    for k in range(n):
        vx = x + w * (-.38 + .72 * (k + r_.uniform(.2, .8)) / n); e = math.sqrt(max(0, 1 - ((vx - x) / (w * .5)) ** 2)); y0 = cy + e * h * .13
        for j in range(2): moss(vx + j * h * .05, y0 - h * .04, h * drape * r_.uniform(.4, 1.05), h * .05, MOSS[(k + j) % 3], r_)
    blob(crown(x - w * .015, cy - h * .015, w * .39, h * .125, h * .095, r_), mid); blob(crown(x - w * .07, cy - h * .085, w * .26, h * .06, h * .06, r_, 14), lite)
def bush(x, y, rx, ry, r_): blob(crown(x, y - ry * .3, rx, ry, 8, r_, 13), '#0d6a68'); blob(crown(x - 4, y - ry * .75, rx * .8, ry * .72, 6, r_, 11), '#1a9a7d'); blob(crown(x - rx * .22, y - ry * 1.15, rx * .42, ry * .3, 4, r_, 8), '#7fdc9c')
def bushes(x0, x1, y, seed=1):
    r_ = random.Random(f'b{x0}{seed}'); s.rect(x0 - 20, y - 2, x1 - x0 + 40, 14, '#0d6a68'); x = x0
    while x < x1:
        rx = r_.uniform(26, 62); X = x + rx * .7
        if r_.random() < .55: s.path(''.join(f'M{f1(X+rx*.9+q)} {f1(y+4)}q{f1(g*.2)} {f1(-h*.6)} {f1(g)} {f1(-h)}q{f1(-g*.1+3)} {f1(h*.5)} {f1(-g+5)} {f1(h)}Z' for q, g, h in [(r_.uniform(-16, 16), r_.uniform(-9, 9), r_.uniform(26, 52)) for _ in range(7)]), '#3fb486')
        bush(X, y, rx, r_.uniform(9, 17), r_); x += rx * r_.uniform(1.3, 1.9)
def pavilion(x, y, k):
    """The steep cypress-wood pavilion on the lake: diamond window, and a pointed arch lined with golden lattice around a glowing door."""
    w1, w2, edge, gold = '#c08c94', '#95627b', '#6b3f63', '#ffdc7a'
    og = lambda w, h, sp: f'M{-w} 0V{-sp}Q{f1(-w*.92)} {f1(-sp-(h-sp)*.62)} 0 {-h}Q{f1(w*.92)} {f1(-sp-(h-sp)*.62)} {w} {-sp}V0Z'
    with s.at(x, y, k):
        for f in (-1, 1):                                             # low side aisles
            s.poly([(f*58,0),(f*58,-150),(f*104,-104),(f*96,-84),(f*92,0)], '#8f6379' if f < 0 else '#6f4668'); s.poly([(f*56,-168),(f*118,-104),(f*108,-88),(f*56,-146)], '#7a4a6c' if f < 0 else '#552f58'); s.path(f'M{f*92} -6V-70M{f*92} -44L{f*106} -84M{f*78} -6V-74', stroke=gold if f < 0 else '#d9a25c', sw=4)
        s.poly([(-68,-182),(-78,-216),(0,-278),(78,-216),(68,-182)], '#4d2a52'); s.poly([(-62,0),(-62,-214),(0,-262),(62,-214),(62,0)], w1); s.poly([(8,-256),(62,-214),(62,0),(30,0)], w2)
        s.path(''.join(f'M{v} -4V{f1(-256+abs(v)*.72)}' for v in range(-54, 60, 9)), stroke='#7a4f6c', sw=1.6, opacity=.5)
        s.poly([(0,-284),(-80,-218),(-70,-176),(-62,-180),(-68,-212),(0,-264),(68,-212),(62,-180),(70,-176),(80,-218)], edge); s.path('M-78 -218L0 -282', stroke='#d9a9ba', sw=4)
        s.poly([(0,-240),(25,-216),(0,-192),(-25,-216)], '#fff2c4'); s.poly([(0,-235),(19.5,-216),(0,-197),(-19.5,-216)], '#59c6dc'); s.path('M0 -235V-197M-19 -216H19M-10 -226L10 -206M10 -226L-10 -206', stroke='#fff2c4', sw=2.6)
        s.path(og(54, 182, 84), edge); s.path(og(46, 168, 80), '#4a2a55')
        for w, h, sp in ((42, 158, 78), (34, 142, 72)): s.path(og(w, h, sp), 'none', gold, 4)
        s.path('M-44 -86L-30 -128M-44 -104L-22 -140M44 -86L30 -128M44 -104L22 -140M-40 -70L-14 -146M40 -70L14 -146', stroke=gold, sw=2.4)
        s.path(og(27, 122, 62), '#c9652f'); s.path(og(23, 114, 60), vgrad(-114, 0, '#ffe58a', '#ffb53d')); s.path('M0 -112V0M-22 -60H22M-20 -78L6 -106M20 -78L-6 -106M-21 -66L13 -98M21 -66L-13 -98', stroke='#d9782f', sw=2.2)
palm(588, 1616, 250, 8, 60); oak(1192, 1624, 236, 178, seed=2); oak(1424, 1626, 230, 120, seed=5)
s.path(f'M890 {SHORE+3}Q1010 {SHORE-22} 1180 {SHORE+3}Z', '#3fb486'); bushes(-20, 880, 1614); bushes(1150, 1720, 1616, 3); pavilion(1026, 1619, 1.04); bush(926, 1616, 36, 15, R); bush(1118, 1616, 32, 14, R)

# ================================================================== a great egret in the shallows
def egret(x, y, k):
    W, W2 = '#ffffff', '#cdd3f3'
    with s.at(x, y, k):
        s.path('M-4 -92L-12 -50L-6 0M14 -92L10 -48L18 0', stroke='#2b2150', sw=5)
        s.path(sm([(-92,-86,0),(-60,-128),(-18,-158),(24,-158),(44,-134),(30,-104),(-6,-88),(-50,-92)]), W); s.path(sm([(-92,-86,0),(-52,-104),(-8,-112),(36,-122),(30,-104),(-6,-88),(-50,-92)]), W2); s.path('M-70 -106Q-40 -130 -4 -138M-52 -100Q-26 -116 6 -122', stroke=W2, sw=4)
        strip([(24,-138,34),(48,-156,24),(48,-186,18),(28,-208,15),(30,-236,14),(50,-248,15)], W, 18); s.path('M46 -140Q62 -160 54 -186', stroke=W2, sw=5)
        s.path(sm([(34,-250),(46,-260),(62,-257),(74,-247,0),(60,-240),(42,-240)]), W); s.path('M66 -254L122 -244L68 -242Z', '#ffc21f'); s.path('M70 -246L122 -244L68 -242Z', '#e08a1c'); s.circle(59, -250, 3.4, NIGHT); s.path('M-40 -140Q-70 -120 -104 -72M-30 -144Q-64 -128 -92 -62', stroke=W, sw=3)
egret(172, 1812, .82); lens(168, 1814, 96, 5, '#ffffff', .8); lens(192, 1823, 60, 4, '#ffffff', .6)

# ================================================================== the boardwalk, plank by plank in true perspective
CX, HY, F = 850, 1460, 740                                             # vanishing point and zoom; one unit = height of the eye above the water
P3 = lambda X, Z, Y=0: (CX + F * X / Z, HY + F * (1 - Y) / Z)
WALK = [((x - CX) * z / F, z, w) for x, z, w in ((345,.78,.78),(462,.92,.78),(572,1.06,.75),(705,1.25,.69),(915,1.6,.58),(1080,2.0,.50),(1188,2.6,.43),(1190,3.35,.36),(1150,4.15,.32))]    # centre on the page, distance, width
DECK, RAIL = .10, .36
def walkway():
    N = 420; pts = [spline(WALK, k / N)[0] for k in range(N + 1)]; acc = [0]; r_ = random.Random(5)
    for a, b in zip(pts, pts[1:]): acc.append(acc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    def at(d):                                                         # place, half width and right-hand normal after d units of walking
        k = max(1, min(N, next((i for i, v in enumerate(acc) if v >= d), N))); f = (d - acc[k - 1]) / ((acc[k] - acc[k - 1]) or 1); a, b = pts[k - 1], pts[k]; L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        x, z, w = (a[i] + (b[i] - a[i]) * f for i in range(3)); return x, z, w / 2, (b[1] - a[1]) / L, -(b[0] - a[0]) / L
    edge = lambda d, side, Y: (lambda q: P3(q[0] + side * q[3] * q[2], q[1] + side * q[4] * q[2], Y))(at(d))
    cuts = [0]
    while cuts[-1] < acc[-1]: cuts.append(min(acc[-1], cuts[-1] + .052 * (1 + .30 * at(cuts[-1])[1])))
    posts = [k * .36 for k in range(int(acc[-1] / .36) + 1)]
    for d in reversed(posts):                                          # legs in the water
        w = 26 / at(d)[1]
        for side in (1, -1): (x0, y0), (_, y1) = edge(d, side, DECK - .04), edge(d, side, -.03); s.rect(x0 - w / 2, y0, w, y1 - y0, '#6b3d45'); s.rect(x0 - w / 2, y0, w * .4, y1 - y0, '#8a5350')
    vis = [d for d in cuts if (lambda q: q[3] * -q[0] + q[4] * -q[1] > 0)(at(d))]; s.poly([edge(d, 1, DECK) for d in vis] + [edge(d, 1, DECK - .045) for d in reversed(vis)], '#9a5a4c')      # board along the near edge
    wood = ['#f2c594', '#eabb88', '#f7cfa2', '#e3b080', '#efc08c']
    s.poly([edge(d, -1, DECK) for d in cuts] + [edge(d, 1, DECK) for d in reversed(cuts)], '#8f5a4c')
    for a, b in reversed(list(zip(cuts, cuts[1:]))):
        z = at(a)[1]; e = b - (b - a) * .10; c = mix(r_.choice(wood), '#d98f86', max(0, min(1, (z - 1.2) / 3.2)) * .5); s.poly([edge(a, -1, DECK), edge(e, -1, DECK), edge(e, 1, DECK), edge(a, 1, DECK)], c)
        if z < 1.9:
            for side in (-.86, .86): X, Y = edge((a + b) / 2, side, DECK); s.ellipse(X, Y, 4.6 / z, 2.6 / z, '#8f5a4c')
            if z < 1.5 and r_.random() < .8: q = r_.uniform(-.7, .2); s.line(*edge((a + b) / 2, q, DECK), *edge((a + b) / 2, q + r_.uniform(.25, .55), DECK), darken(c, .16), round(2.6 / z, 1))
    for d in reversed(posts[:-2]):                                     # railing on the far side; it stops before the shore
        z = at(d)[1]; w = 26 / z; n = d + .36; (x0, y0), (x1, y1) = edge(d, -1, DECK), edge(d, -1, DECK + RAIL)
        for h, th in ((RAIL * .52, 13), (RAIL * .93, 17)) if d < posts[-3] else ():
            run = [edge(d + (n - d) * i / 4, -1, DECK + h) for i in range(5)]
            for off, sw, col in ((0, th, '#a8664f'), (-.3 * th, th * .4, '#f0bd8d')): s.path('M' + 'L'.join(f'{f1(a)} {f1(b+off/z)}' for a, b in run), stroke=col, sw=round(sw / z, 1), cap='butt')
        s.rect(x1 - w / 2, y1 - 6 / z, w, y0 - y1 + 8 / z, '#a8664f', r=3 / z); s.rect(x1 - w / 2, y1 - 6 / z, w * .38, y0 - y1 + 8 / z, '#efbb8b', r=3 / z)
walkway()

# ================================================================== swamp life on the right: cypress, log with turtles, water lilies
def drapes(x0, x1, y, L, n):
    r_ = random.Random(f'd{x0}{y}')
    for k in range(n):
        x = x0 + (x1 - x0) * (k + r_.uniform(.15, .85)) / n; e = math.sqrt(max(.05, 1 - ((x - (x0 + x1) / 2) / ((x1 - x0) * .55)) ** 2)); q = L * r_.uniform(.4, 1) * (.5 + .5 * e)
        moss(x, y + 8 * e, q, 11, MOSS[k % 2], r_); moss(x + 7, y + 6 * e, q * .66, 8, MOSS[2], r_)
def cypress():
    """Bald cypress standing in the water at the right edge, hung with Spanish moss."""
    B1, B2, B3 = '#a8728c', '#774869', '#e0adb4'; r_ = random.Random(12)
    for pts in ([(1690,1520,34),(1640,1452,20),(1575,1436,8)], [(1690,1390,32),(1640,1318,20),(1560,1296,7)], [(1700,1270,26),(1664,1206,15),(1604,1180,6)]): strip(pts, B2, 10)
    s.path('M1724 1168H1690C1676 1300 1658 1450 1648 1620C1642 1744 1616 1838 1536 1908Q1630 1932 1724 1924Z', B1); s.path('M1724 1168H1708C1698 1320 1692 1500 1690 1640C1688 1770 1694 1850 1682 1928L1724 1924Z', B2)
    s.path('M1566 1900C1626 1846 1652 1770 1660 1640C1664 1560 1668 1500 1674 1420', stroke=B3, sw=7); s.path('M1604 1912C1652 1860 1668 1790 1672 1690M1646 1918C1672 1868 1682 1800 1684 1720M1672 1560v44M1680 1370v52M1668 1640v30', stroke=B2, sw=5)
    for x, y, rx, ry, L in ((1640,1430,84,24,120),(1610,1290,100,28,140),(1660,1172,100,32,130)):
        drapes(x - rx * .84, x + rx * .78, y + ry * .25, L, int(rx / 9)); blob(crown(x, y, rx, ry, 13, r_, 17), '#0c5a66'); blob(crown(x - 5, y - ry * .35, rx * .86, ry * .72, 10, r_, 15), '#178674'); blob(crown(x - rx * .22, y - ry * .85, rx * .5, ry * .3, 7, r_, 11), '#5fcf95')
def pad(x, y, r, a=20, col='#2fb27a'):
    """Lily pad with its notch; a = direction of the notch."""
    q = .34; a0, a1 = math.radians(a - 13), math.radians(a + 13); X = lambda t, k=1: x + math.cos(t) * r * k; Y = lambda t, k=1: y + math.sin(t) * r * q * k; D = math.radians
    d = f'M{f1(x)} {f1(y)}L{f1(X(a1))} {f1(Y(a1))}A{f1(r)} {f1(r*q)} 0 1 1 {f1(X(a0))} {f1(Y(a0))}Z'
    s.ellipse(x + r * .03, y + r * .10, r * 1.02, r * q * 1.02, '#083f5f', opacity=.5); s.path(d, darken(col, .25)); s.raw(f'<g transform="translate({f1(-r*.02)} {f1(-r*.035)})">'); s.path(d, col)
    s.path(''.join(f'M{f1(x)} {f1(y)}L{f1(X(D(a+w), .84))} {f1(Y(D(a+w), .84))}' for w in range(40, 340, 40)), stroke=lighten(col, .32), sw=round(max(1.6, r * .022), 1), opacity=.8); s.path(f'M{f1(X(D(165)))} {f1(Y(D(165)))}A{f1(r)} {f1(r*q)} 0 0 1 {f1(X(D(292)))} {f1(Y(D(292)))}', stroke='#b6f2ae', sw=round(max(2, r * .035), 1)); s.raw('</g>')
def lily(x, y, r, c1='#ffffff', c2='#ffd9ea', c3='#ff9cc7'):
    """Water lily, seen a little from above, with its yellow heart showing."""
    def pet(a, L, w, col, y0=0, flat=1):
        a = math.radians(a); ca, sa = math.cos(a), math.sin(a) * flat; Y = y + y0; s.path(f'M{f1(x)} {f1(Y)}Q{f1(x+ca*L*.55-sa*w)} {f1(Y+sa*L*.55+ca*w)} {f1(x+ca*L)} {f1(Y+sa*L)}Q{f1(x+ca*L*.55+sa*w)} {f1(Y+sa*L*.55-ca*w)} {f1(x)} {f1(Y)}Z', col)
    for a in range(-172, 0, 27): pet(a, r * (1 - .16 * (1 - abs(a + 90) / 90)), r * .25, c3)
    for a in range(-160, -10, 28): pet(a, r * .84, r * .24, c2)
    for a in (168, 12, 146, 34, 118, 62, 90): pet(a, r * (.96 if a in (168, 12) else .8), r * .24, c1 if a not in (118, 62) else '#fff0f6', -r * .06, .52)
    s.ellipse(x, y - r * .17, r * .27, r * .15, '#f5a41f'); s.ellipse(x, y - r * .21, r * .25, r * .13, '#ffd84a'); s.path(''.join(f'M{f1(x+j*r*.055)} {f1(y-r*.2)}v{f1(-r*.13)}' for j in (-3, -1, 1, 3)), stroke='#fff3a8', sw=round(r * .045, 1))
def turtle(x, y, k, skin='#63a94e', shell='#2c7358', lines='#93d879'):
    """Pond cooter with a striped neck, looking up at the show."""
    with s.at(x, y, k):
        s.ellipse(0, 0, 62, 6, '#2a1636', opacity=.35); d = darken(skin, .28)
        for a, b in ((-24, -30), (26, 34)): s.path(f'M{a} -16Q{a-2} 0 {b-12} 1H{b+10}Q{a+18} -4 {a+18} -16Z', d)
        s.path('M56 -14l20 9l-22 0Z', skin); s.path('M-54 -8Q0 8 58 -8L52 -18H-50Z', '#ffd968')
        strip([(-38,-22,24),(-58,-34,21),(-70,-52,18),(-76,-64,16)], skin, 8); s.path(sm([(-70,-56),(-66,-70),(-78,-82),(-94,-82),(-105,-74),(-104,-66),(-92,-60),(-80,-55)]), skin)
        s.path('M-44 -28Q-62 -38 -72 -60M-50 -20Q-68 -34 -80 -62M-76 -80Q-90 -78 -102 -74', stroke='#fff06a', sw=3); s.circle(-90, -73, 5, NIGHT); s.circle(-91.6, -74.8, 1.8, '#ffffff'); s.path('M-104 -67Q-96 -62 -88 -63', stroke=d, sw=2.4)
        s.path(sm([(-60,-16,0),(-54,-38),(-32,-56),(0,-64),(32,-56),(54,-36),(64,-14,0),(30,-9),(-30,-9)]), shell); s.path(sm([(12,-63),(34,-55),(54,-36),(64,-14,0),(30,-9),(22,-30)]), darken(shell, .22))
        s.path('M-52 -26Q0 -42 56 -26M-26 -53L-32 -31M4 -63L4 -36M33 -54L38 -31M-40 -25L-42 -13M-14 -32L-15 -11M18 -33L20 -10M44 -27L48 -12', stroke=lines, sw=3); s.path('M-46 -40Q-36 -53 -20 -58', stroke='#d6f7ac', sw=4.5)
        for a, b in ((-38, -46), (34, 42)): s.path(f'M{a-6} -15Q{a-10} -2 {b-12} 1H{b+10}Q{a+14} -5 {a+13} -15Z', skin); s.path(f'M{a} -11Q{a-2} -4 {b} -2', stroke='#fff06a', sw=2.4)
def frog(x, y, k):
    """Green tree frog."""
    G, G2 = '#a5e84c', '#63b83a'
    with s.at(x, y, k):
        s.ellipse(2, 0, 44, 8, '#083f5f', opacity=.4)
        for f in (-1, 1): s.ellipse(f * 28, -12, 17, 13, G2 if f > 0 else G); s.path(f'M{f*20} -4q{f*14} 6 {f*30} 2', stroke=G2, sw=7)
        s.path(sm([(-24,-6),(-27,-28),(-18,-46),(18,-46),(27,-28),(24,-6),(0,-1)]), G); s.path(sm([(-14,-5),(-16,-22),(0,-32),(16,-22),(14,-5),(0,-2)]), '#f0ffc9')
        s.path('M-15 -8q-4 8 -12 9M15 -8q4 8 12 9', stroke=G, sw=7); s.path(sm([(-31,-46),(-24,-60),(0,-65),(24,-60),(31,-46),(18,-34),(-18,-34)]), G)
        for f in (-1, 1): s.circle(f * 17, -64, 11, G if f < 0 else G2); s.circle(f * 17, -65, 8, '#fffbe6'); s.circle(f * 17 - 2, -67, 4.6, NIGHT)
        s.path('M-22 -48Q0 -35 22 -48', stroke='#2f6b2c', sw=3.4)
def log(x0, y0, x1, y1, w):
    a = math.degrees(math.atan2(y1 - y0, x1 - x0)); L = math.hypot(x1 - x0, y1 - y0)
    with s.at(x0, y0, 1, a):
        s.path(sm([(0,-w/2,0),(L*.3,-w*.56),(L*.62,-w*.46),(L,-w*.34),(L+22,w*.05),(L,w*.4),(L*.6,w*.5),(L*.3,w*.44),(0,w/2,0)]), '#96604f'); s.path(sm([(0,w*.12,0),(L*.4,w*.16),(L*.8,w*.08),(L+22,w*.05),(L,w*.4),(L*.6,w*.5),(L*.3,w*.44),(0,w/2,0)]), '#5f3a49')
        s.path(f'M30 {f1(-w*.38)}Q{f1(L*.4)} {f1(-w*.46)} {f1(L*.68)} {f1(-w*.32)}', stroke='#d99a76', sw=6); s.path(f'M60 {f1(-w*.12)}h70M190 {f1(-w*.06)}h90M{f1(L*.7)} {f1(-w*.08)}h60', stroke='#74464a', sw=4)
        s.ellipse(0, 0, w * .27, w * .5, '#f3c999'); s.ellipse(0, 0, w * .18, w * .34, '#d99a6c'); s.ellipse(0, 0, w * .1, w * .19, '#f3c999')
cypress(); waterline(1622, 1920, 250)
for x, y, h in ((1556,1934,78),(1604,1972,58)):                        # cypress knees
    s.path(sm([(x-h*.36,y,0),(x-h*.2,y-h*.6),(x,y-h),(x+h*.18,y-h*.62),(x+h*.38,y,0)]), '#a8728c'); s.path(sm([(x+h*.02,y-h*.98,0),(x+h*.18,y-h*.62),(x+h*.38,y,0),(x+h*.06,y,0)]), '#774869'); waterline(x, y, h * 1.5)
for x, y, r, c in ((1352,1764,17,0),(1394,1782,22,1),(1450,1762,16,0),(1494,1788,24,1),(1546,1772,18,0),(1418,1822,29,0),(1528,1836,30,1)):        # small pads far out
    s.ellipse(x + 2, y + r * .16, r * 1.03, r * .33, '#0a5077', opacity=.4); s.ellipse(x, y, r, r * .31, '#2fb27a' if c else '#1f9580'); s.path(f'M{f1(x-r*.9)} {f1(y-r*.1)}Q{f1(x-r*.5)} {f1(y-r*.31)} {f1(x+r*.35)} {f1(y-r*.28)}', stroke='#b6f2ae', sw=2)
lily(1396, 1778, 15); lily(1530, 1831, 21); pad(1478, 1876, 40, 20, '#27a083'); wet = s.clip('<path d="M1080 1900H1580V2008Q1440 2028 1330 2029T1080 2037Z"/>')          # the log is cut off at the waterline
s.raw(f'<g clip-path="{wet}">'); log(1150, 2010, 1506, 1994, 62); s.raw('</g>'); waterline(1326, 2031, 440); lens(1150, 2042, 110, 5, '#b9f3e6', .8)
turtle(1264, 1984, 1.08); turtle(1393, 1975, .86); turtle(1476, 1970, .6)
for x, y, r, a, c in ((1062,2068,62,205,'#46bf6f'),(1590,2050,74,150,'#2fb27a'),(1304,2116,98,335,'#46bf6f'),(1092,2164,106,165,'#27a083')): pad(x, y, r, a, c)
lily(1064, 2060, 38); lily(1322, 2106, 58); frog(1112, 2164, .92)

# ================================================================== Chip watches the bats under an umbrella, as the regulars there do
CHX, CHY, CS = 520, 1893, 288
CORAL, UC, HAND, BINO = '#ff6f59', (668, 1728), (724, 1964), (338, 1806)
def umbrella(cx, cy, r, turn=16):
    """Seen from inside: eight panels, ribs and stretchers. The shaft comes later, in front of Chip."""
    V = [(cx + r * math.cos(math.radians(turn + 45 * k)), cy + r * .95 * math.sin(math.radians(turn + 45 * k))) for k in range(8)]; T = lambda p, f: (cx + (p[0] - cx) * f, cy + (p[1] - cy) * f); P = lambda p: f'{f1(p[0])} {f1(p[1])}'
    for k in range(8):
        a, b = V[k], V[(k + 1) % 8]; m = T(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), .93); sh = max(0, math.cos(math.radians(turn + 45 * k + 22.5 - 50))) * .30; y_ = k % 2
        s.path(f'M{P(UC)}L{P(a)}Q{P(m)} {P(b)}Z', mix('#ffcf33' if y_ else '#fff6df', '#e8743b' if y_ else '#c58fc4', sh)); s.path(f'M{P(UC)}L{P(T(a, .5))}Q{P(T(m, .52))} {P(T(b, .5))}Z', '#d9642f' if y_ else '#b57fc0', opacity=.20)
    run = (cx + (HAND[0] - cx) * .30, cy + (HAND[1] - cy) * .30)
    for v in V: s.line(cx, cy, *v, '#7a4ff0', 5); s.line(*run, *T(v, .55), '#5b36c4', 3.4)
    for x, y in V: s.circle(x, y, 7.5, '#7a4ff0'); s.circle(x - 2, y - 2, 2.6, '#c9b5ff')
def boot(x, y, d, k):
    """Rain boot; x, y = end of the leg, d = way it points."""
    with s.at(x, y, k, 0, d < 0): s.path('M-15 -34H14V-10Q35 -8 37 12H-23Q-24 -4 -15 -12Z', '#ffcf33'); s.path('M5 -34H14V-10Q35 -8 37 12H21Q19 -2 5 -4Z', '#f0a625'); s.rect(-25, 8, 64, 10, '#a8641f', r=5); s.rect(-17, -40, 33, 10, '#fff0b0', r=5)
def binoculars(x, y, k, turn):
    with s.at(x, y, k, turn):
        for f in (-1, 1):
            s.path(f'M{f*23-15} -44H{f*23+15}L{f*23+17} -10L{f*21+10} 40H{f*21-10}L{f*23-17} -10Z', '#33277a'); s.path(f'M{f*23+3} -44H{f*23+15}L{f*23+17} -10L{f*21+10} 40H{f*21+2}Z', '#1f1550'); s.rect(f * 23 - 18, -52, 36, 13, '#ffcf33', r=4); s.rect(f * 21 - 12, 38, 24, 11, '#5a49b0', r=4)
            s.ellipse(f * 23, -52, 17, 7, '#8fe6f2'); s.ellipse(f * 23 - 5, -53.5, 6, 2.6, '#ffffff'); s.path(f'M{f*23-10} -34L{f*22-7} 26', stroke='#7c6be0', sw=4)
        s.rect(-10, -22, 20, 34, '#4a3a9c', r=5); s.rect(-7, -14, 14, 6, '#ffcf33', r=3)
k = CS / 200; umbrella(*UC, 212)
s.ellipse(CHX + 6, CHY + 164 * k, 128 * k, 17 * k, NIGHT, opacity=.24)
s.arm(CHX - .46 * CS, CHY + .10 * CS, CHX - .90 * CS, CHY + .16 * CS, BINO[0] + 6, BINO[1] + 34, CS, CORAL); s.arm(CHX + .46 * CS, CHY + .06 * CS, CHX + .66 * CS, CHY + .46 * CS, *HAND, CS, CORAL)
s.chip(CHX, CHY, CS, pose='stand', mood='joy', color=CORAL, shoes='#ffcf33', arms=False, shadow=False, look=(-6, -9))
for d in (-1, 1): boot(CHX + d * 42 * k, CHY + 151 * k, d, k)
binoculars(*BINO, 1.18, -34); s.glove(BINO[0] + 6, BINO[1] + 32, CS)
ex, ey = [h + (h - c) * .30 for h, c in zip(HAND, UC)]
s.line(*UC, ex, ey, '#4a2f9a', 13); s.line(UC[0] - 2, UC[1], ex - 2, ey, '#9b7bff', 5); s.path(f'M{f1(ex)} {f1(ey-4)}q5 34 -15 37q-18 1 -18 -17', stroke='#ff9f1c', sw=14); s.circle(*UC, 11, '#4a2f9a'); s.glove(*HAND, CS)

# ================================================================== front plants: saw palmetto on the left, pickerelweed on the right
def stem(x0, y0, x1, y1, w=11, col='#0f7a68'): s.path(f'M{f1(x0)} {f1(y0)}Q{f1(x0+(x1-x0)*.2)} {f1(y0+(y1-y0)*.6)} {f1(x1)} {f1(y1)}', stroke=col, sw=w)
def fan(x, y, r, a0, c1, c2, rib='#a6f0b0', spread=205, n=21):
    """One saw palmetto leaf: a fan of pointed blades."""
    d = ['', '', '']
    for j in range(n):
        f = j / (n - 1) - .5; a = math.radians(a0 + spread * f); ca, sa = math.cos(a), math.sin(a); L = r * (1 - .7 * f * f) * (1 if j % 2 else .94); bx, by = x + ca * r * .05, y + sa * r * .05; ex, ey = x + ca * L, y + sa * L + L * .10 * abs(ca); nx, ny = -sa * r * .062, ca * r * .062; mx, my = x + ca * L * .55, y + sa * L * .55
        d[j % 2] += f'M{f1(bx)} {f1(by)}Q{f1(mx+nx)} {f1(my+ny)} {f1(ex)} {f1(ey)}Q{f1(mx-nx)} {f1(my-ny)} {f1(bx)} {f1(by)}Z'; d[2] += f'M{f1(x+ca*r*.18)} {f1(y+sa*r*.18)}L{f1(x+ca*L*.72)} {f1(y+sa*L*.72+L*.05*abs(ca))}'
    s.path(d[0], c1); s.path(d[1], c2); s.path(d[2], stroke=rib, sw=round(r * .011, 1), opacity=.65); s.circle(x, y, r * .06, rib)
for x0, y0, x1, y1, r, a, c1, c2 in ((40,2230,20,2010,150,-100,'#0c5f66','#127a72'),(120,2240,206,2120,120,-52,'#0c5f66','#127a72'),(60,2240,76,2118,168,-78,'#148a74','#29b784')): stem(x0, y0, x1, y1); fan(x1, y1, r, a, c1, c2)
def pickerel(x, y, h, lean, bloom):
    if bloom:
        stem(x, y, x + lean, y - h * .62, 8, '#1a9a7d')
        for j in range(26): f = j / 25; w = h * .075 * (1 - .75 * f); s.ellipse(x + lean * (1 + .3 * f) + math.sin(j * 2.4) * w, y - h * (.58 + .42 * f), h * .036 * (1.15 - .5 * f), h * .028 * (1.15 - .5 * f), ('#8d63ff', '#b79aff', '#7446e8')[j % 3])
    else:
        X, Y = x + lean, y - h * .5; stem(x, y, X, Y, 9, '#148a74')
        with s.at(X, Y, round(h / 200, 3), math.degrees(math.atan2(lean, h * .5))): s.path('M0 12C-30 34 -50 6 -42 -28C-34 -66 -10 -92 0 -108C10 -92 34 -66 42 -28C50 6 30 34 0 12Z', '#27a97f'); s.path('M0 12C30 34 50 6 42 -28C34 -66 10 -92 0 -108Z', '#148a74'); s.path('M0 10V-98M-8 8Q-32 -24 -12 -74M8 8Q32 -24 12 -74', stroke='#8fe8a8', sw=3)
for x, y, h, lean, bloom in ((1520,2215,190,-46,0),(1600,2215,236,-20,1),(1690,2215,250,8,0),(1560,2220,200,-18,0),(1650,2215,262,14,1),(1486,2215,170,-40,1),(1625,2230,190,20,0),(1700,2225,226,-10,1),(1455,2225,130,-56,0)): pickerel(x, y, h, lean, bloom)

s.save('/home/user/sky-book/art/open-florida.svg')
