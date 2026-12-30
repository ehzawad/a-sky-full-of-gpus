import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('rit')
s = Scene('open-rit', u.palette, w=1700, h=2200, title=u.name.replace('\n', ' ') + ' under its GPU sky',
          desc='A fall evening on a brick campus near Rochester, New York: students paint a tall sculpture of curling steel with flashlight beams while Chip, half under the violet cloth of a big wooden camera, squeezes the shutter bulb for one long photograph and signs I love you.')
# top edge of everything drawn below the stars, light beams included, measured from a render (steps, so steep towers cost no sky)
SKY = [(0,1179),(441,1179),(442,1116),(496,1116),(497,1141),(521,1141),(522,1070),(524,1070),(525,914),(574,914),(575,945),(583,945),(584,977),(598,977),(599,1019),
       (618,1019),(619,997),(660,997),(661,982),(685,982),(686,967),(727,967),(728,1069),(745,1069),(746,1095),(755,1095),(756,1122),(769,1122),(770,1179),(970,1179),
       (971,1126),(1031,1126),(1032,1116),(1068,1116),(1069,1060),(1116,1060),(1117,1067),(1193,1067),(1194,1091),(1228,1091),(1229,1074),(1278,1074),(1279,1123),
       (1298,1123),(1299,1132),(1335,1132),(1336,1179),(1700,1179)]
edge = [(0,0,1700,15),(0,0,15,1300),(1685,0,15,1300)]          # no star cut by the page edge
s.opener(u.rank, u.name, u.counts, skyline=SKY, avoid=edge, sky=['#560d2c','#80172f','#aa2430','#c9342e','#db442c','#fb7a38','#ffb45a','#ffd487','#ffe9a6'])

# ---------------------------------------------------------------- helpers
import re
def sm(p, close=False, k=.1667):
    """Smooth curve through points (Catmull-Rom)."""
    n = len(p); g = (lambda i: p[i % n]) if close else (lambda i: p[max(0, min(n - 1, i))]); d = f'M{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n if close else n - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        d += f'C{f1(b[0]+(c[0]-a[0])*k)} {f1(b[1]+(c[1]-a[1])*k)} {f1(c[0]-(e[0]-b[0])*k)} {f1(c[1]-(e[1]-b[1])*k)} {f1(c[0])} {f1(c[1])}'
    return d + ('Z' if close else '')
def box(x, y, w, h): return f'M{f1(x)} {f1(y)}h{f1(w)}v{f1(h)}h{f1(-w)}Z'
def quad(*p): return 'M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in p) + 'Z'
def ball(x, y, r, ry=None): ry = ry or r; return f'M{f1(x-r)} {f1(y)}a{f1(r)} {f1(ry)} 0 1 1 {f1(2*r)} 0a{f1(r)} {f1(ry)} 0 1 1 {f1(-2*r)} 0Z'
def leaflet(x, y, L, w, a):
    c, q = math.cos(a), math.sin(a); return f'M{f1(x)} {f1(y)}q{f1(L*.5*c+w*q)} {f1(L*.5*q-w*c)} {f1(L*c)} {f1(L*q)}q{f1(-L*.5*c-w*q)} {f1(-L*.5*q+w*c)} {f1(-L*c)} {f1(-L*q)}Z'
def fade(x1, y1, x2, y2, *stops):
    """Linear gradient with transparency, in page units. stops: (offset, colour, opacity)."""
    i = s._id('f'); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}">' + ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{p}"/>' for o, c, p in stops) + '</linearGradient>'); return f'url(#{i})'
def glow(*stops):
    i = s._id('r'); s.defs.append(f'<radialGradient id="{i}">' + ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{p}"/>' for o, c, p in stops) + '</radialGradient>'); return f'url(#{i})'
def symbol(name, fn):
    n = len(s.out); fn(); body = ''.join(s.out[n:]); del s.out[n:]; s.defs.append(f'<g id="orit{name}">{body}</g>')
def use(name, tr, extra=''): s.raw(f'<use href="#orit{name}" transform="{tr}"{extra}/>')
@contextlib.contextmanager
def clip(shape): s.raw(f'<g clip-path="{s.clip(shape)}">'); yield; s.raw('</g>')
@contextlib.contextmanager
def under_stars():
    n = len(s.out); yield; q = s.out[n:]; del s.out[n:]; s.out[1:1] = q

def clump(x, y, rx, ry, c, seed, n=10, leaves=16):
    """One rounded cluster of leaves. c = shade, body, light, glint."""
    r = random.Random(seed); A = sorted((i + r.uniform(-.28, .28)) * 2 * math.pi / n for i in range(n)); q = [r.uniform(.90, 1.08) for _ in A]
    def shape(k, dx, dy):
        P = [(x + dx + rx * k * g * math.cos(a), y + dy + ry * k * g * math.sin(a)) for a, g in zip(A, q)]; d = f'M{f1(P[0][0])} {f1(P[0][1])}'
        for (a, b), (e, f) in zip(P, P[1:] + P[:1]): z = math.hypot(e - a, f - b) * .56; d += f'A{f1(z)} {f1(z)} 0 0 1 {f1(e)} {f1(f)}'
        return d + 'Z'
    rim = ''
    for i in range(int(n * 1.7)):
        a = r.uniform(0, 2 * math.pi); rim += leaflet(x + rx * 1.02 * math.cos(a), y + ry * 1.02 * math.sin(a), r.uniform(10, 17), 6, a + r.uniform(-.7, .7))
    s.path(shape(1, 0, ry * .07) + rim, c[0]); s.path(shape(.93, -rx * .05, -ry * .08), c[1]); s.path(shape(.52, -rx * .24, -ry * .32), c[2])
    L = D = ''
    for i in range(leaves):
        a, g = r.uniform(0, 2 * math.pi), r.uniform(.1, .86); lx, ly = x + rx * g * math.cos(a), y + ry * g * math.sin(a); z = leaflet(lx, ly, r.uniform(10, 17), r.uniform(4.5, 7), r.uniform(-.8, .9))
        if (lx - x) / rx + (ly - y) / ry < .15: L += z
        else: D += z
    s.path(L, c[3]); s.path(D, c[0])
GOLD = ('#e0752a', '#f9ae25', '#ffd045', '#fff0a0'); AMBER = ('#b23f3c', '#e8702e', '#ff9a3e', '#ffcf72'); RUST = ('#8f2a48', '#cf4a3a', '#ee7038', '#ffa95c')
TEAL = ('#073f4d', '#0b5a66', '#117a7c', '#2fae9f'); LAGOON = ('#0a5560', '#148078', '#2aa892', '#8fe3b4'); PINK = ('#8c1f78', '#e0408f', '#ff78b4', '#ffd3e4'); SUN = ('#c9701c', '#ffbe2b', '#ffdf72', '#fff7cf')
# ---------------------------------------------------------------- the ground: a true perspective plane
HZ, KY, FX, CX = 1490, 265, 1058, 650
def gp(X, Z): return CX + FX * X / Z, HZ + KY / Z
def ring(R):
    """Ellipse of a circle of radius R around the sculpture: cx, cy, rx, ry."""
    a, b = HZ + KY / (1 - R), HZ + KY / (1 + R); return CX, (a + b) / 2, FX * R / math.sqrt(1 - R * R), (a - b) / 2
# ---------------------------------------------------------------- sky: evening cirrus, brushed on in tones of papaya, under the stars
R = random.Random(20)
def wisp(x, y, L, w, a, bend, col, op):
    """One long brush stroke of high cloud, thin at both ends."""
    up, dn = [], []; a = math.radians(a); px, py = x, y; n = 9
    for i in range(n + 1):
        t = i / n; h = w * (math.sin(math.pi * t ** .62) ** 1.15) / 2; b = a + math.radians(bend) * t
        up.append((px + math.sin(b) * h, py - math.cos(b) * h * 1.1)); dn.append((px - math.sin(b) * h, py + math.cos(b) * h * .8)); px += math.cos(b) * L / n; py += math.sin(b) * L / n
    s.path(sm(up) + 'L' + sm(dn[::-1])[1:] + 'Z', col, opacity=op)
with under_stars():
    for x, y, L, w, a, b, c, o in ((-160,1150,1300,120,-14,-14,'#ff8a45',.20),(-180,1000,860,64,-16,-12,'#ff8a45',.15),(300,1130,1360,92,-15,-11,'#ff9a50',.15),(-160,850,1420,120,-14,-13,'#ff7a40',.13),
                               (640,1000,1320,110,-15,-13,'#ff8a45',.15),(-120,600,1080,84,-12,-14,'#ff6a3c',.12),(620,720,1300,92,-14,-13,'#ff6a3c',.13),(1010,1110,900,70,-17,-10,'#ff9a50',.16),(820,470,1100,76,-12,-14,'#ff5a3a',.11),(-160,370,900,58,-10,-12,'#ff5a3a',.09)):
        wisp(x, y, L, w, a, b, c, o)
        for q in (.22, -.16): wisp(x + L * R.uniform(.06, .24), y - L * R.uniform(.02, .07) + w * q, L * R.uniform(.45, .7), w * R.uniform(.10, .18), a - 2, b, '#ffb27a', round(o * .8, 2))
# ---------------------------------------------------------------- afterglow and cloud banks
s.rect(-2, 1180, 1704, 400, fade(0,1180,0,1490,(0,'#ff8a45',0),(.30,'#ff8f48',.70),(.72,'#ffc05a',1),(1,'#ffe795',1)))
def bank(x, y, w, h, cols, n=7, seed=0):
    """Flat-bottomed cloud with a bright upper rim: the same bumps twice, the second set a little lower."""
    r = random.Random(f'{seed}{x}{y}'); W = [r.uniform(.55, 1.5) for _ in range(n)]; W = [q / sum(W) for q in W]; t = 0; top = [(x, y)]
    for q in W: t += q; top.append((x + w * t, y - (h * (math.sin(math.pi * min(.97, max(.05, t))) ** .65) * r.uniform(.62, 1) if t < .999 else 0)))
    for col, dy in zip(cols, (0, 7)):
        d = f'M{f1(x+dy*.4)} {f1(y)}'
        for (a, b), (c, e) in zip(top, top[1:]): q = max(6, (c - a) * .54 - dy * .5); d += f'A{f1(q)} {f1(q*.66)} 0 0 1 {f1(c - (dy*.4 if c == top[-1][0] else 0))} {f1(e + (dy if e != y else 0))}'
        s.path(d + f'Q{f1(x+w*.55)} {f1(y+h*.16)} {f1(x+dy*.4)} {f1(y)}Z', col)
    s.path(f'M{f1(x+w*.10)} {f1(y-h*.10)}Q{f1(x+w*.5)} {f1(y-h*.34)} {f1(x+w*.90)} {f1(y-h*.12)}Q{f1(x+w*.5)} {f1(y-h*.05)} {f1(x+w*.10)} {f1(y-h*.10)}Z', cols[2])
A1, A2, A3 = ('#ff9a5a','#e85f34','#f57f47'), ('#ffbf80','#fb7f45','#ff9d5d'), ('#ffdf9c','#ffa458','#ffc078')
for x, y, w, h, c in ((-120,1268,500,70,A1),(870,1246,300,44,A1),(1250,1262,520,66,A1),(-60,1340,430,56,A2),(1290,1338,480,56,A2),(780,1330,300,44,A2),(210,1398,330,36,A3),(690,1404,360,34,A3),(1300,1398,440,30,A3)): bank(x, y, w, h, c)
# ---------------------------------------------------------------- downtown Rochester on the horizon
def city(x, y, k=1):
    A, B, L = '#8d43b0', '#612a8a', '#ffe07a'
    with s.at(x, y, k):
        for bx, w, h in ((-30,34,30),(10,30,58),(150,46,40),(190,30,54),(226,44,30)): s.rect(bx, -h, w, h, B)
        # stepped office tower with a steep roof and a lantern
        s.path('M96 0V-100H100V-108H132V-100H136V0Z', A); s.path('M124 -108H132V-100H136V0H124Z', B); s.poly([(100,-108),(112,-128),(121,-128),(132,-108)], '#c46ad0'); s.path('M112 -128v-14h9v14Z', A); s.poly([(110,-142),(116.5,-158),(123,-142)],'#c46ad0'); s.line(116.5,-158,116.5,-170,A,2.5)
        s.rect(160,-122,34,122,B); s.path(''.join(f'M{165+i*6} -117V0' for i in range(5)), stroke=A, sw=2)      # dark slab with ribs
        s.rect(52,-80,30,80,A); s.rect(74,-80,8,80,B); s.path('M66 -80V-120C56 -112 52 -96 55 -80ZM70 -80V-120C80 -112 84 -96 81 -80Z', '#ffe9cf'); s.path('M66 -80V-96C61 -94 59 -88 59 -80ZM70 -80V-96C75 -94 77 -88 77 -80Z', '#c9a0e0')      # tower crowned by upright wings
        s.path(''.join(box(bx, by, 4, 5) for bx, by in ((101,-92),(109,-92),(117,-80),(101,-68),(113,-56),(101,-44),(117,-32),(57,-66),(66,-54),(57,-42),(66,-30),(18,-46),(28,-30),(198,-42),(208,-30),(236,-20))), L)
city(250, 1462, 1.12)
def woods(x0, x1, y0, y1, r0, r1, seed, col, lt, base=1720):
    """A row of round tree tops, each with a light upper left side."""
    r = random.Random(seed); x = x0; d = l = ''
    while x < x1:
        q = r.uniform(r0, r1); y = y0 + (y1 - y0) * (x - x0) / (x1 - x0) + r.uniform(-.35, .35) * r0; d += ball(x, y, q, q * 1.06) + box(x - q, y, 2 * q, base - y); l += f'M{f1(x-q*.78)} {f1(y-q*.12)}a{f1(q*.86)} {f1(q*.86)} 0 0 1 {f1(q*.86)} {f1(-q*.70)}q{f1(-q*.10)} {f1(q*.42)} {f1(-q*.86)} {f1(q*.70)}Z'; x += q * r.uniform(.95, 1.35)
    s.path(d, col); s.path(l, lt)
woods(-20, 1720, 1462, 1466, 13, 22, 4, '#a63a86', '#d0589a')
woods(-20, 1720, 1484, 1490, 17, 28, 5, '#6f2a86', '#9a3f9c')
# ---------------------------------------------------------------- brick buildings in two-point perspective
class Wall:
    """A flat brick wall between a near edge (x0, top0, bot0) and a far edge (x1, top1, bot1); at(u, v): u 0..1 along the wall, v 0..1 from the ground up."""
    def __init__(q, x0, t0, b0, x1, t1, b1): q.x0, q.t0, q.b0, q.x1, q.t1, q.b1 = x0, t0, b0, x1, t1, b1; q.k = (b1 - t1) / (b0 - t0)
    def at(q, u, v):
        w = u * q.k / (1 - u + u * q.k)          # equal steps look shorter far away
        t, b = q.t0 + (q.t1 - q.t0) * w, q.b0 + (q.b1 - q.b0) * w; return q.x0 + (q.x1 - q.x0) * w, b + (t - b) * v
    def cell(q, u0, u1, v0, v1): return quad(q.at(u0, v0), q.at(u1, v0), q.at(u1, v1), q.at(u0, v1))
    def line(q, u0, u1, v): a, b = q.at(u0, v), q.at(u1, v); return f'M{f1(a[0])} {f1(a[1])}L{f1(b[0])} {f1(b[1])}'
    def bricks(q, n, seed, col, op, lu=.035, rows=60, sw=3, skip=None):
        r = random.Random(seed); d = ''
        for _ in range(n):
            v = (r.randrange(1, rows) + .5) / rows; a = r.uniform(.01, .99 - lu); b = a + lu * r.uniform(.6, 1.5)
            if skip and skip(a, b, v): continue
            d += q.line(a, min(.99, b), v)
        s.path(d, stroke=col, sw=sw, cap='butt', opacity=op)
LIT, DIM, TEALW = '#ffe27a', '#3f1c66', '#2fa3bd'
def panes(q, cells, frame=None, r=None, share=.7):
    r = r or random.Random(4); L = D = T = F = ''
    for u0, u1, v0, v1 in cells:
        if frame: e = (u1 - u0) * .12; F += q.cell(u0 - e, u1 + e, v0 - .006, v1 + .006)
        z = r.random()
        if z < share: L += q.cell(u0, u1, v0, v1)
        elif z < share + (1 - share) * .6: D += q.cell(u0, u1, v0, v1)
        else: T += q.cell(u0, u1, v0, v1)
    if F: s.path(F, frame)
    s.path(L, LIT); s.path(D, DIM); s.path(T, TEALW)

# ---- long low hall behind the sculpture, almost without windows
H = Wall(-30, 1393, 1712, 985, 1496, 1642)
s.path(H.cell(0, 1, 0, 1), '#75308f'); s.path(H.cell(0, 1, .955, 1), '#c456a8'); low = lambda a, b, v: v > .94; H.bricks(230, 3, '#a84cae', .60, .02, 40, 3.2, low); H.bricks(110, 5, '#51206f', .60, .02, 40, 3.2, low)
# ---- Eastman Hall: a square brick tower of seven floors, corner to the reader
EL = Wall(1186, 1092, 1664, 985, 1142, 1642); ER = Wall(1186, 1092, 1664, 1322, 1148, 1640)
s.path('M1086 1126v-44M1100 1126v-62M1246 1130v-52M1262 1130v-38', stroke='#4a1f66', sw=5); s.path(quad((1130,1114),(1130,1074),(1180,1068),(1180,1114)), '#6a2a86'); s.path(quad((1130,1080),(1130,1074),(1180,1068),(1180,1074)), '#a050b8')
s.path(EL.cell(0, 1, 0, 1), '#ee7a5c'); s.path(ER.cell(0, 1, 0, 1), '#7a2f92')
with clip(f'<path d="{EL.cell(0, 1, 0, 1)}"/>'):                                              # where the flashlights have already painted
    for X, Y, q in ((1096, 1250, 128), (1040, 1430, 104), (1140, 1440, 84)): s.circle(X, Y, q + 20, '#f78f68'); 
    for X, Y, q in ((1096, 1250, 128), (1040, 1430, 104), (1140, 1440, 84)): s.circle(X, Y, q, '#ffab80')
    for X, Y, q in ((1090, 1240, 82), (1036, 1424, 62)): s.circle(X, Y, q, '#ffc69c')
EL.bricks(230, 7, '#ffb48c', .8, .045, 78, 3.6); EL.bricks(150, 8, '#d9604f', .7, .045, 78, 3.6); ER.bricks(130, 9, '#a44cb4', .7, .06, 78, 3.6); ER.bricks(70, 10, '#58227a', .8, .06, 78, 3.6)
fl = [.17 + i * .108 for i in range(7)]; c1 = []; c2 = []; big = []; big2 = []
for i, v in enumerate(fl[1:] ):
    for j in range(6): c1.append((.27 + j * .118, .27 + j * .118 + .058, v, v + .058))
    big.append((.02, .165, v - .004, v + .066))
    for j in range(9): c2.append((.31 + j * .071, .31 + j * .071 + .038, v, v + .055))
    big2.append((.03, .20, v - .004, v + .066))
panes(EL, big + c1, '#ffc9a0', random.Random(11), .72); panes(ER, big2 + c2, None, random.Random(12), .62)
s.path(EL.cell(0, 1, .975, 1), '#ffd2a8'); s.path(ER.cell(0, 1, .975, 1), '#c860b4')
# door glass at the foot
panes(EL, [(.10,.32,0,.105),(.36,.44,0,.105)], '#ffc9a0', random.Random(2), 1); panes(ER, [(.08,.30,0,.105)], None, random.Random(2), 1)
# ---- the long brick wing to the right
W = Wall(1720, 1356, 1684, 1322, 1408, 1640)
s.path(W.cell(0, 1, 0, 1), '#e8705a'); W.bricks(260, 13, '#ff9f7e', .7, .018, 50, 3.6); W.bricks(140, 14, '#c04a55', .7, .018, 50, 3.6)
cw = [(.02 + j * .0655, .02 + j * .0655 + .026, v, v + .15) for v in (.38, .66) for j in range(15)]
panes(W, cw, '#ffb893', random.Random(21), .66); panes(W, [(.02 + j * .098, .02 + j * .098 + .078, .05, .24) for j in range(10)], '#ffb893', random.Random(23), .8)
s.path(W.cell(0, 1, .962, 1), '#ffc49c')
# ---------------------------------------------------------------- lawn, hedges and the round brick plaza
s.path(sm([(-20,1690),(200,1688),(600,1662),(985,1644),(1200,1664),(1330,1644),(1500,1660),(1720,1690)]) + 'V2210H-20Z', '#0d6f6d')
s.path(sm([(-20,1712),(250,1706),(640,1680),(1000,1668),(1330,1676),(1720,1728)]) + 'V2210H-20Z', '#138a7c')
s.path(sm([(-20,1744),(200,1728),(420,1716),(640,1702)]) + 'V2210H-20Z', '#1aa08a')
s.path(sm([(1080,1690),(1330,1712),(1560,1752),(1720,1790)]) + 'V2210H1080Z', '#1aa08a')
def disc(R, col): cx, cy, rx, ry = ring(R); s.ellipse(cx, cy, rx, ry, col)
RAD = [.035 + .0205 * i for i in range(33)]; PALE = (6, 12, 22, 31)      # pale rings are rows of cream brick
cx, cy, rx, ry = ring(RAD[32] + .016); r = random.Random(6); x = 70; rim = lambda x: cy - ry * math.sqrt(1 - ((x - cx) / rx) ** 2)
while x < 985: q = r.uniform(18, 26); clump(x, rim(x) - q * .55, q * 1.3, q, r.choice((TEAL, LAGOON, LAGOON)), int(x), 8, 3); x += q * 1.75
mums = {'#ff5f9e': '', '#ffc22e': '', '#ffffff': ''}; lite = ''; k = 0; x = 96                    # fall mums in mounds along the rim
while x < 985:
    c = ('#ff5f9e', '#ffc22e', '#ff5f9e', '#ffffff')[k % 4]; g = r.uniform(.85, 1.2)
    for dx, dy, q in ((-13,-2,5.6), (-5,-7,6.4), (5,-6,6.2), (13,-2,5.4), (-8,1,5.4), (1,0,6), (9,2,5.4)): mums[c] += ball(x + dx * g, rim(x) - 5 + dy * g, q * g); lite += ball(x + (dx - 1.6) * g, rim(x) - 5 + (dy - 1.8) * g, q * g * .42)
    x += r.uniform(30, 52); k += 1
for c, d in mums.items(): s.path(d, c if c != '#ffffff' else '#ffe6f2')
s.path(lite, '#fff2c4')
disc(RAD[32] + .016, '#7a2a80'); disc(RAD[32], '#ffcb9c'); disc(RAD[31], '#bb3570')
for R1, c1 in ((RAD[23], '#ffcb9c'), (RAD[22], '#e24d63'), (RAD[13], '#ffd2a0'), (RAD[12], '#f5705a'), (RAD[7], '#ffdcae'), (RAD[6], '#ff9a62')): disc(R1, c1)
# bricks laid in rings: small ones, with joints that get finer with distance
def groups(z): return 0 if z < .42 else 1 if z < .6 else 2 if z < .85 else 3 if z < 1.12 else 4
def rings_of_brick():
    r = random.Random(77); J = [''] * 5; Lt = Dk = Rd = ''
    for i, (a, b) in enumerate(zip(RAD, RAD[1:])):
        n = round(2 * math.pi * a / .052)
        for j in range(n):
            t0, t1 = 2 * math.pi * (j + .5 * (i % 2)) / n, 2 * math.pi * (j + 1 + .5 * (i % 2)) / n
            q = [gp(a * math.cos(t0), 1 - a * math.sin(t0)), gp(b * math.cos(t0), 1 - b * math.sin(t0)), gp(b * math.cos(t1), 1 - b * math.sin(t1)), gp(a * math.cos(t1), 1 - a * math.sin(t1))]
            if max(p[1] for p in q) < 1668 or min(p[1] for p in q) > 2206 or max(p[0] for p in q) < -6 or min(p[0] for p in q) > 1706: continue
            g = groups(1 - a * math.sin(t0)); z = r.random()
            if g < 4: J[g] += f'M{f1(q[0][0])} {f1(q[0][1])}L{f1(q[1][0])} {f1(q[1][1])}'
            if (g == 4 and z > .2) or i in PALE: continue
            if z < .13: Lt += quad(*q)
            elif z < .27: Dk += quad(*q)
            elif z < .36: Rd += quad(*q)
    s.path(Lt, '#ff9e6a', opacity=.45); s.path(Dk, '#5a1a80', opacity=.30); s.path(Rd, '#ff5f5a', opacity=.42)
    for g, w in enumerate((3.4, 2.6, 1.9, 1.3)): s.path(J[g], stroke='#7c1f62', sw=w, cap='butt', opacity=.6)
    Q = [''] * 5
    for a in RAD[1:-1]:                                            # ring joints, cut where the line weight changes
        cx, cy, rx, ry = ring(a); cuts = [0, math.pi / 2, math.pi, 1.5 * math.pi, 2 * math.pi]
        for z in (.42, .6, .85, 1.12):
            if abs(1 - z) < a: k = math.asin((1 - z) / a); cuts += [k % (2 * math.pi), (math.pi - k) % (2 * math.pi)]
        cuts = sorted(cuts)
        for t0, t1 in zip(cuts, cuts[1:]):
            if t1 - t0 < 1e-4: continue
            p, q = gp(a * math.cos(t0), 1 - a * math.sin(t0)), gp(a * math.cos(t1), 1 - a * math.sin(t1)); m = gp(a * math.cos((t0 + t1) / 2), 1 - a * math.sin((t0 + t1) / 2))
            if m[1] > 2230 or (max(p[0], q[0], m[0]) < 0) or min(p[0], q[0], m[0]) > 1700: continue
            Q[groups(1 - a * math.sin((t0 + t1) / 2))] += f'M{f1(p[0])} {f1(p[1])}A{f1(rx)} {f1(ry)} 0 0 1 {f1(q[0])} {f1(q[1])}'
    for g, w in enumerate((3.4, 2.6, 1.9, 1.2, .8)): s.path(Q[g], stroke='#7c1f62', sw=w, cap='butt', opacity=.6 if g < 4 else .4)
rings_of_brick()
s.ellipse(CX, 1790, 720, 205, glow((0,'#ffe28a',.85),(.35,'#ffab5e',.50),(1,'#ff7a45',0)))
s.rect(-2, 1880, 1704, 324, fade(0, 1880, 0, 2200, (0, '#7a1478', 0), (1, '#6a1478', .44)))      # dusk settles on the near bricks
# ---------------------------------------------------------------- The Sentinel: a small 3-D model, lit by coloured flashlights
YAW, PITCH = 0, math.radians(9)
def norm(v): h = math.sqrt(sum(a*a for a in v)) or 1; return tuple(a/h for a in v)
def sub(a,b): return tuple(p-q for p,q in zip(a,b))
def add(a,b): return tuple(p+q for p,q in zip(a,b))
def mul(a,k): return tuple(p*k for p in a)
def cross(a,b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def view(p):
    x,y,z = p; return (x, y*math.cos(PITCH)-z*math.sin(PITCH), z*math.cos(PITCH)+y*math.sin(PITCH))
# colour of each metal by the direction it faces: from hard left (-90) over the reader (0) to hard right (90), then tinted when it faces up or down
STEEL  = ([(-90,'#c93b86'),(-62,'#ff8dbb'),(-34,'#ffe3e6'),(-8,'#ffffff'),(12,'#e6fff6'),(34,'#8debe2'),(58,'#28b3c8'),(78,'#2a63b8'),(90,'#3b2f8c')],'#fff6d8','#6a48d8','#6a4fc4')
BRONZE = ([(-90,'#b5382f'),(-58,'#ff9436'),(-24,'#ffcb3d'),(0,'#ffe06a'),(22,'#ffd042'),(50,'#f19a2c'),(74,'#c2542f'),(90,'#7a2440')],'#fff3b0','#d65a35','#b8402f')
CORTEN = ([(-90,'#7a1640'),(-60,'#d8432f'),(-26,'#ff7a35'),(0,'#ff9347'),(24,'#f4702f'),(50,'#c43d33'),(74,'#86203f'),(90,'#561238')],'#ffc27a','#7d1b40','#7a1238')
def shade(n, mat, k=1):
    if n[2] < 0: n = mul(n,-1)
    R,up,down,dk = mat; a = math.degrees(math.atan2(n[0],max(.001,n[2])))
    for (x0,c0),(x1,c1) in zip(R,R[1:]):
        if x0 <= a <= x1: c = mix(c0,c1,(a-x0)/(x1-x0)); break
    c = mix(c,up,min(1,max(0,n[1]))**1.1*.72) if n[1] > 0 else mix(c,down,min(1,-n[1])**1.05*.86)
    return c if k >= 1 else mix(c,dk,min(.9,(1-k)*1.5))
def spl(P,n=5):
    out=[]
    for i in range(len(P)-1):
        g=lambda j: P[max(0,min(len(P)-1,j))]; a,b,c,e=g(i-1),g(i),g(i+1),g(i+2)
        for q in range(n):
            t=q/n; out.append(tuple(.5*(2*b[u]+(c[u]-a[u])*t+(2*a[u]-5*b[u]+4*c[u]-e[u])*t*t+(3*b[u]-a[u]-3*c[u]+e[u])*t**3) for u in range(3)))
    return out+[tuple(map(float,P[-1]))]
def P2(p): return p[0], -p[1]
def face(pts3, alb, k=1, n=None):
    """One flat facet as (depth, svg)."""
    V=[view(p) for p in pts3]; n = n or norm(cross(sub(V[1],V[0]),sub(V[2],V[0]))); col=shade(n,alb,k)
    d='M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in map(P2,V))+'Z'
    return sum(v[2] for v in V)/len(V), f'<path d="{d}" fill="{col}" stroke="{col}"/>', col
def seg(a,b,col,sw):
    a,b=P2(view(a)),P2(view(b)); return f'<path d="M{f1(a[0])} {f1(a[1])}L{f1(b[0])} {f1(b[1])}" stroke="{col}" stroke-width="{sw}"/>'
def flush(items):
    for q in sorted(items,key=lambda t:t[0]): s.raw(q[1])
def sheet(prof, E, alb, n=5, k=1, edge=.55, sw=4, E2=None, wash=None):
    """A curled metal sheet: a 3-D profile swept along the vector E (E2 = sweep at the far end, for sheets that taper or twist)."""
    Q=spl(prof,n); m=len(Q)-1; Es=[tuple(E[i]+((E2 or E)[i]-E[i])*j/m for i in range(3)) for j in range(m+1)]; it=[]
    for j in range(m):
        a,b=Q[j],Q[j+1]; q=[a,b,add(b,Es[j+1]),add(a,Es[j])]; z,svg,col=face(q,alb,k)
        if wash:
            u=(j+.5)/m
            for (x0,c0,p0),(x1,c1,p1) in zip(wash,wash[1:]):
                if x0<=u<=x1: w=(u-x0)/(x1-x0); new=mix(col,mix(c0,c1,w),p0+(p1-p0)*w); svg=svg.replace(col,new); col=new; break
        it.append((z,svg)); lt=lighten(col,edge)
        it.append((z+.6,seg(a,b,lt,sw))); it.append((z+.6,seg(q[3],q[2],lt,sw)))
    for j in (0,m):
        a=Q[j]; z=view(add(a,mul(Es[j],.5)))[2]; it.append((z+.7,seg(a,add(a,Es[j]),lighten(shade((0,0,1),alb,k),edge),sw)))
    flush(it)
def slab(pts, alb, k=1, thick=(7,-5), n=None):
    """A flat plate with a visible thickness on its lower right and a slanting sheen."""
    V=[P2(view(p)) for p in pts]; z,svg,col=face(pts,alb,k,n); dk={'#6a4fc4':'#7466b8','#b8402f':'#a8482c'}.get(alb[3],alb[3])
    side=''.join('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in ((a,b),(c_,d),(c_+thick[0],d-thick[1]),(a+thick[0],b-thick[1])))+'Z' for (a,b),(c_,d) in zip(V,V[1:]+V[:1]))
    s.raw(f'<path d="{side}" fill="{dk}" stroke="{dk}"/>'); s.raw(svg)
    m=lambda p,q,t:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
    s.poly([m(V[0],V[1],.10),m(V[0],V[1],.44),m(V[3],V[2],.24),m(V[3],V[2],.02)],lighten(col,.38)); s.poly([m(V[0],V[1],.52),m(V[0],V[1],.60),m(V[3],V[2],.40),m(V[3],V[2],.32)],lighten(col,.38))
    s.path(f'M{f1(V[0][0])} {f1(V[0][1])}L{f1(V[1][0])} {f1(V[1][1])}',stroke=lighten(col,.6),sw=4)
def shell(cx,cz,r,a0,a1,y0,y1,alb,n=9,k=1,top=True):
    """Part of an upright cylinder; angles in degrees, 90 faces the reader."""
    A=[math.radians(a0+(a1-a0)*i/n) for i in range(n+1)]; pt=lambda a,y,q=r:(cx+q*math.cos(a),y,cz+q*math.sin(a)); it=[]
    for a,b in zip(A,A[1:]):
        it.append(face([pt(a,y0),pt(b,y0),pt(b,y1),pt(a,y1)],alb,k,view(norm((math.cos((a+b)/2),0,math.sin((a+b)/2)))))[:2])
    flush(it)
    if top:
        d=[pt(a,y1) for a in A]+[pt(a,y1,r-12) for a in A[::-1]]; V=[P2(view(p)) for p in d]; s.poly(V,lighten(shade((0,.6,.8),alb,k),.35))
def pipe3(a,b,r,alb,k=1,n=7):
    """A straight tube from a to b."""
    ax=norm(sub(view(b),view(a))); side=norm(cross(ax,(0,0,1))); A,B=view(a),view(b)
    for i in range(n):
        t0,t1=[-1+2*j/n for j in (i,i+1)]; q=[]
        for P,t in ((A,t0),(A,t1),(B,t1),(B,t0)): q.append((P[0]+side[0]*r*t,-(P[1]+side[1]*r*t)))
        t=(t0+t1)/2; nn=add(mul(side,t),(0,0,math.sqrt(1-t*t))); col=shade(nn,alb,k); s.poly(q,col,col,1)

def sentinel(X,Y,K):
    with s.at(X,Y,K):
        s.raw('<g stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">')
        # ---- back legs and the far side of the drum
        shell(-112,-46,92,-28,40,0,262,CORTEN,6,.50)
        shell(-112,-30,100,140,228,0,352,CORTEN,8,.80)
        # ---- quarter arch, the right leg
        N=14; T=[math.pi/2*(1-i/N) for i in range(N+1)]; o=lambda t,z,q=0:(-22+(248-q)*math.cos(t),(284-q*1.05)*math.sin(t)**.86,z)
        it=[]
        for a,b in zip(T,T[1:]):
            it.append((0,face([o(a,-44),o(b,-44),o(b,40),o(a,40)],CORTEN,1.0)[1]))
        for a,b in zip(T,T[1:]):
            it.append((1,face([o(a,40),o(b,40),o(b,40,50),o(a,40,50)],CORTEN,.80,norm((math.cos((a+b)/2)*.55,math.sin((a+b)/2)*.35,.75)))[1]))
        flush(it)
        for i,(a,b) in enumerate(zip(T,T[1:])): s.raw(seg(o(a,40),o(b,40),mix('#ffd08a','#c24733',min(1,max(0,(i-5)/5))),5))      # the lit edge fades out before the student's hand, or it reads as a stick
        # ---- ring of steel high on the back, seen as a hoop
        def hoop(cx,cy,cz,r,w,dz,alb,k,n=34,part=(0,360)):
            A=[math.radians(part[0]+(part[1]-part[0])*i/n) for i in range(n+1)]; it=[]
            p=lambda a,q,z:(cx+q*math.cos(a),cy+q*math.sin(a),cz+z)
            for a,b in zip(A,A[1:]):
                m=(a+b)/2
                it.append((0,face([p(a,r-w,-dz),p(b,r-w,-dz),p(b,r-w,0),p(a,r-w,0)],alb,k*.55,norm((-math.cos(m),-math.sin(m),.35)))[1]))
                it.append((1,face([p(a,r,0),p(b,r,0),p(b,r-w,0),p(a,r-w,0)],alb,k,norm((math.cos(m)*.5,math.sin(m)*.5,.8)))[1]))
            flush(it)
        # plates behind the hoop
        slab([(-122,792,-40),(-30,812,-40),(-14,706,-30),(-92,690,-30)],BRONZE,.92)
        slab([(-150,744,-34),(-66,742,-34),(-50,664,-28),(-112,650,-28)],BRONZE,.72)
        slab([(96,636,-30),(186,622,-30),(184,566,-20),(108,572,-20)],BRONZE,.70)
        hoop(6,610,-20,124,30,26,CORTEN,.62)
        # ---- the bundle of tubes
        axis=lambda t,dx,dz:(120-42*t+dx,284+366*t,dz)
        for dx,dz in ((-30,-34),(6,-42),(38,-28)): pipe3(axis(0,dx,dz),axis(1.0,dx*.92,dz),13,STEEL,.62)
        for t in (.06,.36,.66,.93):
            a=axis(t,0,0); V=P2(view(a)); s.ellipse(V[0],V[1],64,17,'#5a1c3a'); s.ellipse(V[0],V[1]-5,64,17,'#b0483a')
        for dx,dz,top in ((-50,2,1.0),(-20,30,1.05),(17,33,1.02),(49,6,.98)): pipe3(axis(-.02,dx,dz),axis(top,dx*.92,dz),15,STEEL,1.0)
        # ---- mast, thin and tall
        for q,kk in ((0,1),):
            a,b=(1,554,-8),(-128,1052,-8)
            s.poly([P2(view((a[0]-15,a[1],0))),P2(view((b[0]-9,b[1],0))),P2(view((b[0]+2,b[1]+4,0))),P2(view((a[0]+4,a[1],0)))],'#fff3cf'); s.poly([P2(view((a[0]+4,a[1],0))),P2(view((b[0]+2,b[1]+4,0))),P2(view((b[0]+9,b[1],0))),P2(view((a[0]+18,a[1],0)))],'#e9a15a')
        # ---- the long rust red spike
        a,b=(4,371,40),(-232,800,20)
        s.poly([P2(view((a[0]-24,a[1]-4,40))),P2(view((b[0]-7,b[1]+3,20))),P2(view((b[0]+4,b[1]+7,20))),P2(view((a[0]+6,a[1]+8,40)))],'#ff9a4a'); s.poly([P2(view((a[0]+6,a[1]+8,40))),P2(view((b[0]+4,b[1]+7,20))),P2(view((b[0]+11,b[1]+1,20))),P2(view((a[0]+28,a[1]+20,40)))],'#8f2a34')
        # ---- plates in front of the hoop
        slab([(-160,684,30),(-192,620,30),(24,556,46),(46,606,46)],STEEL,1.0,n=norm((-.35,-.1,.9)))
        slab([(-176,598,14),(-72,590,14),(-66,540,20),(-176,534,20)],STEEL,.72,n=norm((-.7,-.3,.6)))
        sheet([(4,800,30),(22,770,52),(20,700,58),(8,628,44)],(62,-12,6),STEEL,4,1.02,E2=(38,-4,6))
        sheet([(30,806,10),(66,790,34),(92,806,30),(98,836,10),(88,858,-14)],(54,-96,10),STEEL,4,.96,E2=(18,-60,4))
        slab([(58,664,40),(154,692,40),(166,624,46),(66,612,46)],BRONZE,1.0,n=norm((.1,.1,1)))
        # ---- bronze ribbon that flies like a flag from the mast
        sheet([(-112,828,-34),(-138,850,-8),(-126,872,26),(-86,896,44),(-30,924,34),(24,948,6),(62,966,-22),(76,984,-20)],(42,-92,0),BRONZE,5,1.06,E2=(-2,-46,0))
        # ---- fan of plates: rust on the left, steel on the right
        cx,cy,cz=-142,398,60
        def fan(a0,a1,alb,k,tilt,r1=120,r0=27):
            A=[math.radians(a0+(a1-a0)*i/5) for i in range(6)]; tl=math.radians(-22)
            p=lambda a,r:(cx+r*math.cos(a)*math.cos(tl),cy+r*math.sin(a),cz+r*math.cos(a)*math.sin(tl))
            pts=[p(a,r1) for a in A]+[p(a,r0) for a in A[::-1]]; V=[P2(view(q)) for q in pts]
            s.poly([(x+6,y+8) for x,y in V],'#3d1033'); m=math.radians((a0+a1)/2); z,svg,col=face(pts,alb,k,norm((math.cos(m)*tilt-.30,math.sin(m)*tilt,.86))); s.raw(svg)
            s.path('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in V[:6]),stroke=lighten(col,.5),sw=4)
        s.circle(*P2(view((cx,cy,cz-10))),34,'#3d1033')
        for i,(a0,a1) in enumerate(((228,254),(200,226),(172,198),(144,170),(116,142),(88,114),(60,86))): fan(a0,a1,CORTEN,(.92,.78)[i%2],.42)
        for i,(a0,a1) in enumerate(((256,283),(285,312),(314,341),(343,370),(12,40))): fan(a0,a1,STEEL,(1.0,.86)[i%2],-.45)
        s.circle(*P2(view((cx,cy,cz))),29,'#ffd27a'); s.circle(*P2(view((cx,cy,cz))),20,'#3d1033')
        # ---- front plates of the drum
        shell(-120,-22,96,52,138,0,306,CORTEN,9,1.0)
        shell(-120,-14,100,64,126,0,214,CORTEN,8,1.10)
        slab([(-226,232,10),(-176,232,30),(-176,120,30),(-226,120,10)],CORTEN,.95)
        # ---- the great curl of steel in the middle, and a small one that catches the light below it
        sheet([(-34,276,70),(-14,246,92),(16,230,100),(48,232,92),(76,256,72)],(26,-36,14),STEEL,4,1.0,E2=(24,-30,6),wash=[(0,'#8f5fe0',.5),(.4,'#ffb0d4',.35),(1,'#ffffff',.2)])
        sheet([(98,462,-34),(94,516,-4),(68,544,34),(28,520,62),(-12,462,76),(-46,404,88),(-86,362,108),(-114,330,114),(-106,296,98),(-78,284,72)],(92,-40,14),STEEL,4,1.0,E2=(74,-44,10),sw=4.5,
              wash=[(0,'#4fd0d6',.0),(.22,'#4fd0d6',.0),(.34,'#7fe4e0',.55),(.50,'#ffffff',.10),(.66,'#ffe0ea',.45),(.80,'#ff9ac4',.45),(1,'#7a4fd8',.2)])
        s.raw('</g>')
# ---------------------------------------------------------------- golden honeylocusts: flat pads of leaves on forking limbs
def limb(P, W, col):
    """A tapering branch through points P with widths W."""
    L, Q = [], []; m = len(P) - 1
    for i, (x, y) in enumerate(P):
        (a, b), (c, e) = P[max(0, i - 1)], P[min(m, i + 1)]; h = math.hypot(c - a, e - b) or 1; nx, ny = -(e - b) / h, (c - a) / h; L.append((x + nx * W[i] / 2, y + ny * W[i] / 2)); Q.append((x - nx * W[i] / 2, y - ny * W[i] / 2))
    s.path(sm(L) + 'L' + sm(Q[::-1])[1:] + 'Z', col)
def locust(x, y, h, w, seed, trunk='#4f1f62'):
    """A small lawn tree; x, y = foot."""
    limb([(x, y), (x + h * .012, y - h * .25), (x - h * .01, y - h * .5)], [h * .07, h * .05, h * .04], trunk)
    for a, b in ((-.26, .66), (.24, .70), (.02, .86)): limb([(x, y - h * .36), (x + w * a * .5, y - h * (b - .14)), (x + w * a, y - h * b)], [h * .036, h * .024, h * .012], trunk)
    for i, (dx, dy, rx, ry, c) in enumerate(((-.26,.58,.24,.12,RUST),(.27,.60,.23,.12,RUST),(-.02,.66,.24,.13,AMBER),(-.30,.72,.20,.11,AMBER),(.30,.75,.19,.11,AMBER),(-.10,.84,.23,.13,GOLD),(.14,.90,.19,.11,GOLD))): clump(x + w * dx, y - h * dy, w * rx, h * ry, c, seed + i, 8, 7)
r = random.Random(5); x = 1322                                    # clipped hedge along the wing
while x < 1560: q = r.uniform(18, 27); clump(x, 1652 + (x - 1322) * .10, q * 1.25, q, r.choice((TEAL, LAGOON, LAGOON)), int(x), 8, 3); x += q * 1.7
locust(905, 1666, 216, 176, 31)
# blue-green spruce beside the wing
def spruce(x, y, h, w, c=('#0c5a66', '#15818a', '#3cb9ad')):
    s.rect(x - h * .018, y - h * .08, h * .036, h * .09, '#4a1f62')
    for i in range(7):
        t = i / 7; y1 = y - h * (.05 + .82 * t); ww = w * (1 - t) ** .85 * .5 + 8; hh = h * .22; q = []
        for j in range(7): q.append((x + ww * (1 - 2 * j / 6), y1 + (h * .030 if j % 2 == 0 else 0) + abs(j - 3) * 2))
        s.path(f'M{f1(x)} {f1(y1-hh)}Q{f1(x+ww*.35)} {f1(y1-hh*.35)} {f1(q[0][0])} {f1(q[0][1])}' + ''.join(f'L{f1(a)} {f1(b)}' for a, b in q[1:]) + f'Q{f1(x-ww*.35)} {f1(y1-hh*.35)} {f1(x)} {f1(y1-hh)}Z', c[1])
        s.path(f'M{f1(x)} {f1(y1-hh)}Q{f1(x+ww*.35)} {f1(y1-hh*.35)} {f1(q[0][0])} {f1(q[0][1])}L{f1(q[1][0])} {f1(q[1][1])}L{f1(q[2][0])} {f1(q[2][1])}Q{f1(x+ww*.12)} {f1(y1-hh*.5)} {f1(x)} {f1(y1-hh)}Z', c[0])
        s.path(f'M{f1(x-ww*.10)} {f1(y1-hh*.62)}Q{f1(x-ww*.40)} {f1(y1-hh*.24)} {f1(x-ww*.80)} {f1(y1-hh*.02)}', stroke=c[2], sw=4)
spruce(1470, 1700, 392, 186)
# ---- the big tree on the left, its trunk cropped by the page
limb([(26,1790),(22,1660),(34,1540),(20,1420)], [64,46,40,26], '#4f1f62'); limb([(12,1790),(8,1660),(20,1545)], [18,12,8], '#87409a')
for q, w in (([(30,1580),(96,1492),(172,1440)], [28,17,8]), ([(26,1530),(-20,1450),(-60,1400)], [24,16,8]), ([(24,1470),(80,1384),(110,1316)], [18,12,6]), ([(26,1500),(20,1400),(24,1300)], [18,12,6]), ([(62,1540),(140,1520),(206,1500)], [13,9,5])): limb(q, w, '#4f1f62')
for i, (x, y, rx, ry, c) in enumerate(((200,1494,52,34,RUST),(-24,1470,76,48,RUST),(92,1446,66,44,RUST),(176,1430,64,42,AMBER),(6,1404,76,50,AMBER),(112,1382,70,46,AMBER),(206,1366,50,34,AMBER),(-10,1322,72,48,GOLD),(76,1306,74,50,GOLD),(160,1310,54,38,GOLD),(28,1256,64,42,GOLD),(104,1246,48,32,GOLD))): clump(x, y, rx, ry, c, 100 + i, 11, 15)
# ---- and one that leans in from the right
for q, w in (([(1730,1640),(1690,1520),(1640,1440)], [30,20,9]), ([(1720,1560),(1690,1440),(1650,1360)], [24,16,8])): limb(q, w, '#4f1f62')
for i, (x, y, rx, ry, c) in enumerate(((1690,1506,62,40,RUST),(1606,1480,50,34,RUST),(1644,1436,64,42,AMBER),(1716,1430,60,42,AMBER),(1600,1410,50,34,AMBER),(1662,1366,62,42,GOLD),(1720,1330,56,44,GOLD),(1614,1348,42,30,GOLD),(1674,1300,48,34,GOLD))): clump(x, y, rx, ry, c, 200 + i, 10, 13)
# ---- dark shrubs that set off Chip's signing hand
for i, (x, y, rx, ry) in enumerate(((1716,1650,56,50),(1584,1722,62,42),(1700,1742,66,50),(1640,1684,74,68))): clump(x, y, rx, ry, TEAL, 300 + i, 12, 14)
# ---------------------------------------------------------------- students, seen from behind, with their flashlights
TORCH = '#23306b'
def torch(x, y, a, k, lens='#fff6c8', col=TORCH):
    """Flashlight held at x, y and pointing along a degrees; returns the middle of its lens."""
    with s.at(x, y, k, a):
        s.rect(-14, -5, 34, 10, col, r=3); s.rect(-14, -5, 34, 3.4, lighten(col, .35), r=1.7); s.poly([(18,-5),(32,-9.5),(32,9.5),(18,5)], darken(col, .1)); s.rect(16, -6, 4, 12, '#ffd000', r=1.5); s.ellipse(32.5, 0, 3.6, 9.5, lens)
    t = math.radians(a); return x + math.cos(t) * 33 * k, y + math.sin(t) * 33 * k
def student(x, y, h, coat, pants, skin, hair, d=1, a=-70, style='short', hat=None, bag=None, shoe='#ffb35c', reach=(26,-84)):
    """Figure from behind; x, y = ground, d = side of the raised arm, a = direction of the light. Returns the flashlight's lens."""
    k = h / 100; dk = darken(coat, .26); s.ellipse(x + 6 * k, y, 22 * k, 3.6 * k, '#4a1450', opacity=.42)
    with s.at(x, y, k):
        s.path('M-10 -47L-13 -4h9L0 -42L5 -4h9L11 -47Z', pants); s.path('M3 -47L7 -4h7L11 -47Z', darken(pants, .28)); s.path('M-15 0q0 -6 6 -6h5v6ZM4 0v-6h5q7 0 7 6Z', shoe); s.path('M-15 -1.4h11v1.6h-11ZM4 -1.4h12v1.6h-12Z', '#fff3dc')
        s.path(f'M{-11*d} -75Q{-18*d} -62 {-13*d} -50', stroke=dk, sw=7.4); s.circle(-12.6 * d, -48, 3.5, skin)
        s.path(f'M{10*d} -75Q{20*d} -68 {reach[0]*d} {reach[1]+4}', stroke=dk, sw=7.4); s.path('M-4 -88h8v9h-8Z', darken(skin, .18))
        s.path('M-7 -82C-15 -80 -16 -74 -15 -62L-14.5 -42Q0 -38 14 -42L15 -62C16 -74 15 -80 7 -82Q0 -78 -7 -82Z', coat); s.path('M5 -81Q0 -78 3 -79.5C8 -66 8 -52 6 -40.2Q11 -40.6 14 -42L15 -62C16 -74 15 -80 7 -82Z', dk); s.path('M-14.5 -45Q0 -41 14 -45L14 -42Q0 -38 -14.5 -42Z', lighten(coat, .3))
        if bag: s.rect(-9, -76, 18, 25, bag, r=6); s.rect(1, -76, 8, 25, darken(bag, .22), r=5); s.rect(-6.5, -62, 13, 8, lighten(bag, .28), r=2.5)
        s.circle(0, -92, 8.6, skin)
        if style == 'short': s.path('M-8.8 -91C-10 -104 10 -104 8.8 -91Q7 -85.5 3 -85Q0 -88 -3 -85Q-7 -85.5 -8.8 -91Z', hair)
        if style == 'long': s.path('M-9.4 -92C-10 -105 10 -105 9.4 -92C10.5 -84 11 -76 8 -68Q0 -64.5 -8 -68C-11 -76 -10.5 -84 -9.4 -92Z', hair); s.path('M-5 -99Q-6 -82 -4.5 -69M2 -100Q3.5 -82 2 -67.5', stroke=lighten(hair, .22), sw=1.5)
        if style == 'bun': s.circle(0, -104, 4.6, hair); s.path('M-8.8 -91C-10 -104 10 -104 8.8 -91Q6 -85 0 -86Q-6 -85 -8.8 -91Z', hair)
        if style == 'curly': s.path(''.join(ball(a_, b_, 4.7) for a_, b_ in ((-6,-90),(6,-90),(-8,-95),(8,-95),(-5,-100),(5,-100),(0,-102),(0,-93),(0,-88))), hair)
        if hat: s.path('M-9.4 -93C-10 -107 10 -107 9.4 -93Z', hat); s.rect(-10.2, -95.5, 20.4, 5, lighten(hat, .4), r=2.5); s.circle(0, -105.5, 3.4, '#fff3dc')
    hx, hy = x + reach[0] * d * k, y + reach[1] * k; tip = torch(hx, hy, a, k * .52); s.circle(hx, hy, 4 * k, skin); return tip
def roller(x, y, h, coat, pants, skin, hair, a=-115, flip=False):
    """A student in a wheelchair, side view, facing left (flip = right); a = direction of the light."""
    k = h / 100; m = -1 if flip else 1; dk = darken(coat, .26); s.ellipse(x - 4 * k * m, y, 34 * k, 4 * k, '#4a1450', opacity=.42)
    with s.at(x, y, k, 0, flip):
        s.path('M17 -62V-24M17 -62h7', stroke='#2b2457', sw=3.2); s.path('M-14 -30H16', stroke='#2b2457', sw=4); s.path('M-13 -30L-26 -7h-9', stroke='#2b2457', sw=3)
        s.path('M8 -36H-14Q-20 -36 -21 -30L-26 -10', stroke=darken(pants, .1), sw=9.5); s.path('M-35 -5.5q0 -6 6 -6h7v6Z', '#ffb35c'); s.circle(-21, -4.6, 4.6, 'none', '#2b2457', 2.4)
        s.path('M-3 -72C-10 -70 -9 -56 -7 -34H14C16 -52 16 -68 9 -72Z', coat); s.path('M5 -72C9 -62 9 -48 7 -34H14C16 -52 16 -68 9 -72Z', dk); s.path('M0 -78h7v8h-7Z', darken(skin, .15))
        s.circle(2, -83, 8.6, skin); s.circle(-6.4, -81.8, 1.9, skin); s.path('M-5 -88C-4 -97 12 -96 11 -84C11 -78 9 -75 6 -74.6Q7 -80 3 -83Q-1 -86 -5 -88Z', hair); s.path('M8 -90q11 0 9 13q-1 6 -5 8q2 -9 -3 -12Z', hair); s.circle(-4.6, -83.4, 1.2, NIGHT); s.path('M-5 -78.6q2 1.6 4 .6', stroke='#8f3a3a', sw=1.2)
        s.circle(6, -17.5, 17.5, 'none', '#2b2457', 3.6); s.circle(6, -17.5, 13.4, 'none', '#ff9b54', 1.7); s.path(''.join(f'M6 -17.5L{f1(6+16*math.cos(q*math.pi/5))} {f1(-17.5+16*math.sin(q*math.pi/5))}' for q in range(10)), stroke='#c9d6ff', sw=.8); s.circle(6, -17.5, 3, '#ffd000')
        s.path('M2 -65Q-8 -58 -18 -66', stroke=lighten(coat, .12), sw=7.4)
    hx, hy = x - 20 * k * m, y - 68 * k; tip = torch(hx, hy, a, k * .52, '#ffe0f0'); s.circle(hx, hy, 4 * k, skin); return tip
def bigstudent(x, y, k):
    """The near student in a yellow puffer jacket, flashlight raised; a cochlear implant sits behind the ear. Returns the lens."""
    Y, YD, YL, V, VD = '#ffca1f', '#f0912a', '#ffe88c', '#6a3fd0', '#4a2799'; sk, skd, hr = '#8d5a3b', '#6f4230', '#2a1838'
    s.ellipse(x + 26, y - 4, 150 * k, 17 * k, '#3a0f45', opacity=.5)
    with s.at(x, y, k):
        # legs and boots
        s.path('M-50 -216L-62 -120L-58 -30H-14L-6 -118L0 -214Z', '#2f3a9c'); s.path('M-22 -214L-26 -118L-32 -30H-14L-6 -118L0 -214Z', '#232a7c'); s.path('M-4 -214L16 -118L24 -30H68L62 -120L52 -216Z', '#2f3a9c'); s.path('M28 -214L42 -118L50 -30H68L62 -120L52 -216Z', '#232a7c')
        for bx in (-62, 20):
            s.path(f'M{bx} -40h52v26q4 8 2 14h-56q-3 -8 2 -14Z', '#e8743a'); s.path(f'M{bx+32} -40h20v26q4 8 2 14h-20Z', '#b9492f'); s.rect(bx - 4, -6, 60, 9, '#4a1f45', r=4); s.rect(bx - 2, -48, 56, 13, '#ffe0b0', r=6)
        # raised arm in quilted puffs
        for col, w, dx, dy in ((YD, 54, 2, 3), (Y, 48, -1, -2)): s.path(f'M{44+dx} {-326+dy}Q{98+dx} {-300+dy} {138+dx} {-356+dy}', stroke=col, sw=w, dash='.1 25')
        s.path('M72 -334q10 16 4 34M97 -340q14 12 14 30M118 -358q17 6 24 20', stroke='#d9762a', sw=4); s.path('M60 -340q14 6 26 0M90 -346q12 0 20 -10', stroke=YL, sw=5)
        s.path('M137 -390l26 20l-14 17l-26 -20Z', V)
        # jacket
        W = ((-366,96),(-335,116),(-302,124),(-268,126),(-234,122))
        for yy, w in W: s.rect(-w / 2, yy, w, 38, Y, r=18); s.path(f'M{w*.14:.0f} {yy}h{w*.36-18:.0f}a18 18 0 0 1 18 18v2a18 18 0 0 1 -18 18h{-w*.36+18:.0f}q9 -19 0 -38Z', YD); s.path(f'M{-w/2+15:.0f} {yy+9}q{w*.18:.0f} -5 {w*.34:.0f} -1', stroke=YL, sw=5)
        for yy, w in W[1:]: s.path(f'M{-w/2+10:.0f} {yy+2}Q0 {yy+8} {w/2-10:.0f} {yy+2}', stroke='#d9762a', sw=4)
        s.rect(-60, -204, 120, 18, V, r=8); s.path(''.join(f'M{i} -202v14' for i in range(-50, 56, 11)), stroke=VD, sw=3)
        # other arm, resting on the hip
        for col, w, dx in ((YD, 50, -2), (Y, 44, 1)): s.path(f'M{-50+dx} -332Q{-104+dx} -284 {-70+dx} -236', stroke=col, sw=w, dash='.1 25')
        s.path('M-84 -308q-10 16 -6 32M-96 -280q4 14 20 20', stroke='#d9762a', sw=4); s.circle(-62, -214, 13, sk); s.rect(-84, -232, 34, 15, V, r=6)
        # backpack
        s.path('M-36 -346q-8 30 0 60M36 -346q8 30 0 60', stroke=VD, sw=9); s.rect(-42, -338, 84, 112, '#12a08f', r=24); s.path('M12 -338h6a24 24 0 0 1 24 24v64a24 24 0 0 1 -24 24h-6q16 -56 0 -112Z', '#0c7377'); s.rect(-30, -280, 60, 40, '#2fc4ab', r=11); s.path('M6 -280h13a11 11 0 0 1 11 11v18a11 11 0 0 1 -11 11h-13Z', '#12a08f'); s.path('M-28 -300Q0 -290 28 -300', stroke='#ffd000', sw=5); s.path('M-9 -340a10 10 0 0 1 18 0', stroke='#0c7377', sw=6); s.path('M16 -262v12', stroke='#ffd000', sw=5)
        # scarf, neck, head turned a little to the right
        s.path('M-14 -396h30v30h-30Z', skd); s.path('M-40 -380L-62 -300L-34 -296L-14 -372Z', '#ff5c6c'); s.path('M-56 -322l28 5M-59 -310l28 5', stroke='#ffd0c0', sw=5); s.path('M-60 -300l-3 14M-52 -298l-2 14M-44 -297l-2 14M-37 -296v13', stroke='#ff5c6c', sw=4); s.path('M-46 -372Q2 -352 50 -374Q56 -396 40 -396Q2 -380 -38 -394Q-54 -390 -46 -372Z', '#ff5c6c'); s.path('M8 -363Q32 -366 50 -374Q56 -396 40 -396Q28 -390 14 -388Z', '#cf3658')
        s.path('M-36 -424C-38 -464 44 -468 46 -424C48 -404 38 -384 8 -382C-22 -382 -35 -400 -36 -424Z', sk); s.path('M40 -430q9 -2 9 7q-1 7 -8 9Z', sk)
        s.path('M-36 -424C-37 -402 -24 -384 -2 -382C-12 -396 -10 -410 -4 -420Z', skd, opacity=.65)
        s.path(''.join(ball(a, b, r) for a, b, r in ((-32,-434,13),(-28,-452,15),(-10,-466,17),(12,-468,17),(32,-458,15),(42,-442,11),(4,-448,24),(-14,-438,20),(24,-442,17),(-26,-420,10),(-12,-416,11))), hr)
        s.path('M-26 -458q7 -11 18 -11M2 -478q10 -5 18 0M26 -468q9 2 12 10M-10 -446q8 -8 18 -4', stroke='#5d3f73', sw=4)
        s.ellipse(20, -414, 9, 13, '#a56b48'); s.path('M17 -420q6 -2 7 5q0 5 -5 8', stroke=skd, sw=3)
        s.path('M12 -424C4 -426 2 -412 7 -402', stroke='#2fe0cf', sw=8); s.path('M8 -424Q-4 -432 -2 -438', stroke='#e9fffb', sw=3); s.circle(-3, -441, 9.5, '#2fe0cf'); s.circle(-3, -441, 4.4, '#e9fffb')
    hx, hy = x + 152 * k, y - 392 * k; tip = torch(hx, hy, -56, 2.05 * k, '#fff9d6', '#3a2c86')
    s.circle(hx - 2, hy + 1, 17 * k, sk); s.path(f'M{f1(hx-10*k)} {f1(hy-13*k)}q{f1(15*k)} {f1(-6*k)} {f1(24*k)} {f1(6*k)}M{f1(hx-14*k)} {f1(hy-2*k)}q{f1(15*k)} {f1(-6*k)} {f1(26*k)} {f1(6*k)}', stroke=skd, sw=f1(3.4 * k)); return tip
# ---------------------------------------------------------------- fallen leaves, a rain puddle that mirrors the sculpture, two mallards
def leafshape():
    P = ((0,46),(-4,20),(-28,30),(-25,17),(-50,5),(-42,-3),(-47,-23),(-30,-17),(-25,-26),(-12,-9),(-19,-40),(-8,-35),(0,-56)); Q = [(-a, b) for a, b in P[::-1][1:-1]]
    s.raw('<path d="' + quad(*(P + tuple(Q))) + '"/>'); s.path(quad((0,20),*Q[::-1][:0],*[(-a, b) for a, b in P[1:]]), '#8f2438', opacity=.22)
    s.path('M0 58V-40M0 18L-34 -12M0 18L34 -12M0 20L-24 24M0 20L24 24', stroke='#fff0b8', sw=4, opacity=.75)
symbol('leaf', leafshape)
def leaf(x, y, k, rot, c):
    """A maple leaf lying on the ground."""
    s.ellipse(x + 5 * k, y + 9 * k, 48 * k, 26 * k, '#3a0f45', opacity=.35); s.raw(f'<use href="#oritleaf" transform="translate({f1(x)} {f1(y)}) scale(1 .62) rotate({rot}) scale({k})" fill="{c}"/>')
def ripple(x, y, rx, ry, c='#ffe3b0', op=.8):
    for q, o, w in ((1, op, 4), (1.42, op * .55, 3)): s.raw(f'<ellipse cx="{f1(x)}" cy="{f1(y)}" rx="{f1(rx*q)}" ry="{f1(ry*q)}" fill="none" stroke="{c}" stroke-width="{w}" opacity="{o:.2f}"/>')
def puddle():
    """Rain water on the bricks: the evening sky and the sculpture upside down, cut into slices that slide left and right like ripples."""
    P = [(398,2088),(430,2052),(520,2034),(640,2042),(742,2022),(858,2034),(940,2064),(958,2096),(888,2126),(790,2128),(700,2152),(560,2146),(450,2122)]
    s.path(sm([(x + (x - 680) * .035, y + (y - 2088) * .14) for x, y in P], True), '#5a1470', opacity=.5)
    with clip(f'<path d="{sm(P, True)}"/>'):
        s.rect(380, 2010, 600, 150, fade(0, 2022, 0, 2150, (0, '#7a2a8a', 1), (.26, '#c23a72', 1), (.52, '#fb6f45', 1), (.78, '#ffb058', 1), (1, '#ffe08f', 1)))
        y = 2018; i = 0
        while y < 2154:
            h = 7 + i * .55; dx = (9 if i % 2 else -7) + 4 * math.sin(i * 1.7)
            with clip(f'<rect x="380" y="{f1(y)}" width="600" height="{f1(h * (.86 if i % 3 else .66))}"/>'): use('sent', f'matrix(1 0 0 -1 {f1(dx)} 3516)', ' opacity=".9"')
            y += h; i += 1
        s.rect(380, 2010, 600, 150, '#e0406a', opacity=.12)
        for x, y, w, c in ((470,2060,90,'#8f3a96'),(640,2060,130,'#d9565a'),(556,2128,140,'#ffcf7a'),(700,2120,150,'#ffc06a'),(812,2060,100,'#8f3a96'),(610,2092,90,'#ff9b54'),(786,2094,130,'#ff9b54')): s.path(f'M{x} {y}q{w/2} -6 {w} 0q{-w/2} 6 {-w} 0Z', c, opacity=.8)
    for q in ([(440,2116),(500,2136),(568,2147),(640,2151),(708,2151)], [(800,2128),(850,2129),(900,2122),(948,2100)], [(420,2062),(450,2045),(500,2036),(560,2036)]): limb(q, [.6] + [5.5] * (len(q) - 2) + [.6], '#ffe9bd')
def duck(x, y, k, hen=False, flip=False, wade=False):
    """Mallard; x, y = ground under the feet, facing right."""
    G, GD, GL = ('#c58f62', '#8a5237', '#e8bf92') if hen else ('#0fa37c', '#0a6b66', '#52dfa4'); BO, BOD = ('#c98a5c', '#96583c') if hen else ('#e4e6f5', '#b4b6da')
    if not wade: s.ellipse(x + (4 if not flip else -4) * k, y, 86 * k, 10 * k, '#3a0f45', opacity=.45)
    body = s.clip('<rect x="-200" y="-260" width="400" height="224"/>') if wade else None
    with s.at(x, y, k, 0, flip, clip=body):
        if not wade:
            for lx, d in ((4, 0), (34, 0)): s.path(f'M{lx} -26L{lx+1} -5', stroke='#ff8a2a', sw=7); s.path(f'M{lx-2} -8L{lx+26} 1Q{lx+10} 6 {lx-8} 2Z', '#ff9d3a')
        s.path('M44 -104C66 -96 80 -76 76 -54C72 -34 50 -22 24 -20C-6 -18 -34 -22 -60 -36L-104 -58L-112 -70C-92 -74 -78 -80 -62 -88C-40 -102 -14 -108 10 -108C22 -108 30 -112 34 -118Z', BO)
        s.path('M76 -54C72 -34 50 -22 24 -20C-6 -18 -34 -22 -60 -36L-104 -58C-60 -46 20 -34 76 -54Z', BOD)
        if hen:
            s.path('M-60 -36L-104 -58L-112 -70C-96 -73 -84 -77 -72 -83C-74 -64 -70 -48 -56 -34Z', '#96583c'); s.path('M52 -84q8 6 6 14M62 -66q6 7 2 14M44 -66q8 6 5 14M50 -46q8 5 4 11M30 -46q8 5 4 11M10 -36q8 4 4 9M-14 -34q8 3 5 8', stroke='#7a4230', sw=4.5)
        else:
            s.path('M44 -104C66 -96 80 -76 76 -54C73 -40 60 -30 42 -24C50 -48 42 -82 12 -103Z', '#9c4a30'); s.path('M76 -54C73 -40 60 -30 42 -24C46 -36 46 -48 43 -60C54 -52 66 -50 76 -54Z', '#732c33')
            s.path('M-60 -36L-104 -58L-112 -70C-96 -73 -84 -77 -72 -83C-74 -64 -70 -48 -56 -34Z', '#2a1f45'); s.path('M-104 -58L-112 -70L-92 -73L-84 -50Z', '#ffffff'); s.path('M-74 -86C-86 -102 -102 -96 -96 -85', stroke='#2a1f45', sw=6)
        s.path('M22 -100C-10 -106 -52 -94 -86 -68C-60 -48 -20 -40 10 -50C30 -58 38 -86 22 -100Z', '#a5683f' if hen else '#8f86b8'); s.path('M22 -100C30 -92 30 -70 14 -60C-10 -48 -50 -54 -86 -68C-60 -48 -20 -40 10 -50C30 -58 38 -86 22 -100Z', '#7e4632' if hen else '#6a5f9c')
        s.path('M-54 -69L-14 -58L-19 -47L-62 -61Z', '#ffffff'); s.path('M-50 -66L-17 -57L-20 -50L-56 -62Z', '#3a6ff7'); s.path('M10 -92q-8 10 -2 22M-12 -94q-8 10 -3 21M-34 -90q-6 8 -2 16', stroke='#e8bf92' if hen else '#c4bce4', sw=4)
        s.path('M14 -104C26 -116 28 -128 28 -140C26 -168 48 -182 66 -178C84 -174 92 -160 88 -146C86 -136 78 -130 70 -126C62 -120 62 -108 66 -98C52 -90 28 -92 14 -104Z', G); s.path('M88 -146C86 -136 78 -130 70 -126C62 -120 62 -108 66 -98C52 -90 28 -92 14 -104C40 -100 52 -110 54 -124C56 -138 76 -136 88 -146Z', GD); s.path('M38 -150C38 -162 48 -171 60 -171', stroke=GL, sw=6)
        if hen: s.path('M30 -152C32 -172 50 -181 66 -178C76 -176 84 -170 87 -160C70 -168 48 -166 30 -152Z', '#7a4230'); s.path('M44 -152L86 -155', stroke='#7a4230', sw=5)
        else: s.path('M17 -107C32 -96 52 -95 64.5 -103L66 -96C52 -87 28 -89 13 -102Z', '#ffffff')
        s.path('M86 -157C100 -156 112 -151 126 -146C133 -143 131 -136 122 -135C108 -133 94 -134 83 -138Z', '#ff9d3a' if hen else '#ffd21f'); s.path('M85 -143C100 -141 114 -140 127 -141C126 -137 124 -135 122 -135C108 -133 94 -134 83 -138Z', '#d96a2a' if hen else '#e79a1c')
        s.circle(68, -156, 5.6, NIGHT); s.circle(66.2, -158, 2, '#ffffff')
# ---------------------------------------------------------------- beams of flashlight
def beam(p, a, L, w0, w1, col, op=.7, core=.55):
    """Light cone from p in direction a (degrees, 0 = right, -90 = up), with a brighter core."""
    (x, y), t = p, math.radians(a); c, q = math.cos(t), math.sin(t); X, Y = x + c * L, y + q * L
    for k, o in ((1, op * .6), (core, op * .6)):
        s.path(quad((x - q * w0 / 2, y + c * w0 / 2), (X - q * w1 * k / 2, Y + c * w1 * k / 2), (X + q * w1 * k / 2, Y - c * w1 * k / 2), (x + q * w0 / 2, y - c * w0 / 2)), fade(x, y, X, Y, (0, col, o), (.6, col, round(o * .7, 3)), (1, col, 0)))
def hidden(fn, *a, **k):
    """Run a figure only to learn where its flashlight ends."""
    n = len(s.out); r = fn(*a, **k); del s.out[n:]; return r
P1 = (bigstudent, 200, 2176, 1.0); P3 = (student, 872, 1846, 164, '#7d4be0', '#23306b', '#e0a47c', '#5a2438', -1, -106, 'long')
P4 = (student, 930, 1696, 92, '#3a66e0', '#3a2358', '#e0a47c', '#4a2438', 1, -58, 'bun'); P5 = (student, 988, 1690, 88, '#ffd23f', '#5a2a7a', '#5c3a26', '#241433', 1, -72, 'short')
P6 = (student, 336, 1718, 90, '#ff8a3d', '#2f3a9c', '#c68642', '#2a1838', 1, -58, 'curly'); P7 = (student, 268, 1728, 86, '#19b5a5', '#4a2358', '#f1c19b', '#c2502f', 1, -44, 'long')
t1, t3, t4, t5, t6, t7 = (hidden(q[0], *q[1:]) for q in (P1, P3, P4, P5, P6, P7))
beam(t4, -62, 390, 9, 180, '#fff3c0', .7); beam(t5, -76, 360, 9, 160, '#fff3c0', .65); beam(t6, -52, 330, 9, 150, '#e2d0ff', .8); beam(t7, -44, 300, 9, 140, '#ffe9a8', .7)
beam(t1, -62, 640, 30, 270, '#fff0a0', .95)
R = random.Random(8)
for x, y, c in ((420,1830,1),(352,1900,2),(690,1842,0),(752,1908,3),(712,1956,1),(420,1990,0),(938,1928,2),(1010,1990,0),(330,2030,3),(958,2010,1),(1180,1990,2),(78,1962,1),(40,2084,2),(1236,2128,3),(372,2112,1),(1546,1978,2),(1660,1884,1),(1500,2016,3)):
    leaf(x, y, .10 + (y - 1490) / 710 * .46, R.randrange(-180, 180), ('#ffcf2e','#ff9a3d','#ff6f45','#ffe07a')[c])
# ---------------------------------------------------------------- the sculpture in its ring of light
s.ellipse(CX - 92, 1764, 104, 15, '#8a2348', opacity=.6); s.ellipse(CX + 176, 1764, 46, 8, '#8a2348', opacity=.6); s.ellipse(CX + 20, 1758, 190, 16, '#8a2348', opacity=.32)
symbol('sent', lambda: sentinel(CX, 1760, .81))
use('sent', 'translate(0 0)')
for q in (P7, P6, P4, P5): q[0](*q[1:])
P3[0](*P3[1:]); beam(t3, -106, 400, 15, 170, '#7ff5ea', .8)
t2 = roller(520, 1902, 192, '#ff4f79', '#2f3a9c', '#f1c19b', '#7a3b2a', -66, True)
beam(t2, -66, 330, 16, 150, '#ffa8d6', .8)
bigstudent(*P1[1:])
puddle()
s.path('M484 2078q70 30 176 2q-20 52 -80 56q-74 -6 -96 -58Z', '#8a4a3a', opacity=.55); ripple(566, 2080, 100, 17)
duck(572, 2116, .92, hen=True, wade=True); s.path('M470 2083Q566 2106 648 2081', stroke='#ffeec4', sw=4.5)
leaf(724, 2088, .30, 40, '#ffcf2e'); ripple(722, 2091, 34, 8, op=.6)
duck(852, 2160, .98, flip=True)
# ---------------------------------------------------------------- the big wooden camera on its tripod
W1, W2, W3, BR, BRD = '#f2a548', '#c56a2c', '#7e3626', '#ffd45e', '#c98a26'
def tripod(x, y, feet):
    for fx, fy, front in feet:
        c = (W1, W2) if front else (W2, W3); mx, my = x + (fx - x) * .56, y + (fy - y) * .56; dx = 12
        ex, ey = x + (mx - x) * (my - 20 - y) / (my - y), my - 20
        for o in (-dx, dx): s.poly([(x + o - 5, y), (x + o + 5, y), (ex + o * .5 + 5, ey), (ex + o * .5 - 5, ey)], c[0]); s.poly([(x + o + 1, y), (x + o + 5, y), (ex + o * .5 + 5, ey), (ex + o * .5 + 1, ey)], c[1])
        s.poly([(ex - 9, my - 26), (ex + 9, my - 26), (fx + 5, fy - 10), (fx - 5, fy - 10)], c[0]); s.poly([(ex + 2, my - 26), (ex + 9, my - 26), (fx + 5, fy - 10), (fx, fy - 10)], c[1])
        s.rect(ex - 13, my - 30, 26, 13, BR, r=4); s.rect(ex + 3, my - 30, 10, 13, BRD, r=4); s.poly([(fx - 7, fy - 16), (fx + 7, fy - 16), (fx, fy + 4)], BRD)
def camera(x, y, k, rot):
    with s.at(x, y, k, rot):
        s.rect(-130, -15, 236, 15, W2, r=4); s.rect(-130, -15, 236, 5, '#ffc979', r=2.5); s.rect(-46, 0, 92, 13, '#4a2449', r=5)
        # bellows
        n = 9; X = [-72 + 118 * i / n for i in range(n + 1)]; top = lambda t: -130 - 28 * t; bot = lambda t: -34 + 13 * t
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; xm = (X[i] + X[i + 1]) / 2; tm = (t0 + t1) / 2
            s.poly([(X[i], top(t0) + 6), (xm, top(tm) - 5), (xm, bot(tm) + 4), (X[i], bot(t0) - 5)], '#6b4be0'); s.poly([(xm, top(tm) - 5), (X[i + 1], top(t1) + 6), (X[i + 1], bot(t1) - 5), (xm, bot(tm) + 4)], '#35268a')
        s.path(sm([(X[0], -120), (0, -140), (X[-1], -149)]), stroke='#a48cff', sw=4)
        # back of the camera
        s.rect(44, -168, 52, 154, W1, r=5); s.rect(74, -168, 22, 154, W2, r=5); s.path('M52 -158V-24M66 -158V-24', stroke=W3, sw=3); s.path('M44 -168h52v12h-52ZM44 -30h52v14h-52Z', '#ffbf6b'); s.path('M74 -168h22v12h-22ZM74 -30h22v14h-22Z', '#d98238')
        for cx_, cy_ in ((50,-162),(90,-162),(50,-23),(90,-23)): s.circle(cx_, cy_, 3.4, BR)
        # front board, turned a little to the reader
        s.poly([(-88,-150),(-70,-146),(-70,-14),(-88,-14)], W2); s.poly([(-88,-150),(-116,-142),(-116,-24),(-88,-14)], W1); s.poly([(-92,-138),(-112,-132),(-112,-34),(-92,-26)], '#ffc070'); s.path('M-88 -150L-116 -142V-24', stroke='#ffe0a6', sw=4)
        # brass lens
        def barrel(x0, x1, a, b, c, d): s.poly([(x0, -82 - a), (x1, -82 - b), (x1, -82 + b), (x0, -82 + a)], c); s.poly([(x0, -82 + a * .25), (x1, -82 + b * .25), (x1, -82 + b), (x0, -82 + a)], d); s.poly([(x0, -82 - a * .72), (x1, -82 - b * .72), (x1, -82 - b * .46), (x0, -82 - a * .46)], '#fff3bd')
        s.ellipse(-100, -82, 13, 38, '#a86a22'); barrel(-100, -120, 36, 36, BR, BRD); barrel(-120, -150, 27, 27, '#f5b83a', '#b5761f'); barrel(-150, -176, 29, 38, BR, BRD)
        s.path('M-134 -110v56M-141 -110v56', stroke='#a86a22', sw=3); s.ellipse(-176, -82, 12, 38, '#ffe69a'); s.ellipse(-176, -82, 9, 31, '#1b1a55'); s.ellipse(-175.4, -82, 6.8, 24, '#1f86b8'); s.path('M-179 -98q-5 10 -2 24', stroke='#b9fff2', sw=5); s.ellipse(-173.4, -72, 2.6, 7, '#ff9bd0')
        s.path('M-112 -46v13', stroke=BR, sw=9)
        for kx, r_ in ((70, 11), (-52, 8)): s.circle(kx, -8, r_, BR); s.circle(kx + 2, -6, r_ * .62, BRD)
CHX, CHY, CHS = 1386, 1826, 312
def cloth_back(): s.path('M1118 1668Q1190 1650 1260 1668L1262 1930Q1216 1890 1180 1836Q1130 1780 1118 1668Z', '#2c1a6b')
def ily(x, y, k, rot=0):
    """White glove, palm to the reader: thumb, index and little finger up, the two middle fingers folded."""
    w, d, l = '#ffffff', '#cfc6ec', '#a99bd8'
    with s.at(x, y, k, rot):
        for p, sw in (('M-14 8L-44 -9', 20), ('M-17 -8L-24 -62', 19), ('M20 -6L29 -54', 17)): s.path(p, stroke=d, sw=sw)
        for p, sw in (('M-15 6L-44 -11', 17), ('M-19 -8L-26 -62', 15), ('M18 -6L27 -55', 13)): s.path(p, stroke=w, sw=sw)
        s.path('M-29 -10C-32 14 -24 32 -14 36H14C26 32 34 12 31 -10C24 -22 -20 -24 -29 -10Z', w); s.path('M31 -10C34 12 26 32 14 36H-8C10 28 18 10 18 -14C24 -16 29 -14 31 -10Z', d)
        s.rect(-10, -25, 15, 33, w, r=7.5); s.rect(6, -23, 14.5, 31, w, r=7.2); s.path('M-10 -14v14a7.5 7.5 0 0 0 15 0M6 -12v12a7.2 7.2 0 0 0 14.5 0', stroke=l, sw=3.2); s.path('M5.4 -20V0', stroke=l, sw=2.6)
def cloth_front():
    V, D, L, G = '#7d4be0', '#5a2fb8', '#a884ff', '#ffd000'
    out = 'M1104 1646C1130 1628 1176 1650 1226 1650C1272 1648 1318 1620 1386 1618C1462 1616 1532 1640 1566 1700C1596 1752 1606 1828 1622 1912C1612 1930 1600 1908 1590 1926C1580 1942 1566 1916 1554 1934C1546 1944 1536 1930 1532 1918'
    inn = 'C1540 1850 1542 1790 1524 1752C1506 1712 1450 1702 1386 1700C1316 1698 1262 1712 1236 1750C1222 1772 1214 1800 1206 1832C1196 1846 1186 1826 1172 1838C1160 1846 1150 1826 1136 1830C1116 1790 1104 1716 1104 1646Z'
    s.path(out + inn, V)
    s.path('M1566 1700C1596 1752 1606 1828 1622 1912C1612 1930 1600 1908 1590 1926C1580 1942 1566 1916 1554 1934C1572 1850 1572 1760 1520 1690Z', D); s.path('M1170 1838C1164 1770 1178 1700 1226 1662C1206 1720 1206 1790 1206 1832C1196 1846 1186 1826 1172 1838Z', D)
    s.path('M1386 1700C1450 1702 1506 1712 1524 1752C1530 1765 1534 1782 1535 1800C1520 1752 1470 1724 1386 1722C1310 1722 1262 1738 1240 1782L1236 1750C1262 1712 1316 1698 1386 1700Z', '#40219a', opacity=.55)
    for d, c, w in (('M1240 1662C1290 1640 1330 1634 1380 1632', L, 6), ('M1420 1634C1476 1640 1520 1662 1546 1704', L, 6), ('M1300 1650C1290 1664 1284 1680 1282 1694', D, 5), ('M1476 1652C1490 1666 1498 1680 1502 1698', D, 5), ('M1388 1640C1386 1656 1386 1670 1388 1686', D, 5), ('M1126 1664C1122 1712 1130 1766 1146 1810', L, 6), ('M1580 1760C1592 1808 1598 1850 1604 1892', '#7d4be0', 6)): s.path(d, stroke=c, sw=w)
    s.path('M1532 1918' + 'C1540 1850 1542 1790 1524 1752C1506 1712 1450 1702 1386 1700C1316 1698 1262 1712 1236 1750C1222 1772 1214 1800 1206 1832', stroke=G, sw=8); s.path('M1206 1832C1196 1846 1186 1826 1172 1838C1160 1846 1150 1826 1136 1830M1622 1912C1612 1930 1600 1908 1590 1926C1580 1942 1566 1916 1554 1934C1546 1944 1536 1930 1532 1918', stroke=G, sw=8)
TX, TY = 1086, 1822
s.path(quad((1010, 2096), (1096, 2130), (1250, 2112), (1168, 2074)), '#3a0f45', opacity=.32); s.ellipse(CHX + 10, CHY + 160 * CHS / 200 + 6, 170, 22, '#3a0f45', opacity=.5)
tripod(TX, TY + 10, ((1168, 2076, False), (1000, 2098, True), (1096, 2124, True)))
cloth_back()
camera(TX, TY, 1.0, 9)
s.chip(CHX, CHY, CHS, pose='stand', mood='joy', color=s.c.a, shoes='#ffd000', arms=False, look=(-5, -4), shadow=False)
cloth_front()
# left hand squeezes the shutter bulb, right hand signs
lens = (TX - 112 * math.cos(math.radians(9)) + 33 * math.sin(math.radians(9)), TY - 33 * math.cos(math.radians(9)) - 112 * math.sin(math.radians(9)))
s.path(f'M{f1(lens[0])} {f1(lens[1])}C{f1(lens[0]-14)} {f1(lens[1]+90)} 1010 1946 1090 1940C1130 1938 1142 1926 1150 1912', stroke='#2b1440', sw=6)
s.arm(CHX - .48 * CHS, CHY + .09 * CHS, 1192, 1940, 1160, 1896, CHS); s.ellipse(1150, 1862, 22, 30, '#ff4766'); s.path('M1150 1832a22 30 0 0 1 0 60a30 36 0 0 0 0 -60Z', '#c9284f'); s.ellipse(1142, 1850, 6, 10, '#ffc2cc'); s.glove(1162, 1896, CHS)
s.arm(CHX + .48 * CHS, CHY + .09 * CHS, 1640, 1850, 1628, 1738, CHS); ily(1628, 1702, 1.08, 5)
# ---------------------------------------------------------------- foreground on top of everything: cocoa trunk, leaves at the bottom edge
def mug(x, y, k):
    with s.at(x, y, k):
        s.path('M18 -30q20 0 18 14q-2 14 -20 12', stroke='#e8443f', sw=7); s.path('M-22 -40H22L18 0H-18Z', '#ff5c4d'); s.path('M8 -40H22L18 0H6Z', '#c9333f'); s.ellipse(0, -40, 22, 6.5, '#ffd9b0'); s.ellipse(0, -39, 17, 4.6, '#6b2f2a')
        s.path('M-8 -54q-9 -12 0 -22t2 -22M9 -54q9 -11 1 -20t-1 -18', stroke='#fff3dc', sw=5, opacity=.75)
def thermos(x, y, k):
    with s.at(x, y, k):
        s.rect(-24, -112, 48, 112, '#ffd000', r=8); s.path('M8 -112h8a8 8 0 0 1 8 8v96a8 8 0 0 1 -8 8h-8Z', '#e79a1c'); s.rect(-24, -84, 48, 9, '#7d4be0'); s.rect(-24, -26, 48, 9, '#7d4be0'); s.rect(-19, -140, 38, 30, '#fff3dc', r=7); s.path('M6 -140h6a7 7 0 0 1 7 7v16a7 7 0 0 1 -7 7h-6Z', '#d9c2e8'); s.path('M-15 -100v66', stroke='#fff0a0', sw=6)
def trunk():
    C, D, L = '#b9582f', '#7e3034', '#e68a4a'
    s.path(quad((1512, 2196), (1740, 2196), (1740, 2216), (1500, 2216)), '#3a0f45', opacity=.5)
    s.poly([(1522,2092),(1552,2054),(1740,2054),(1740,2092)], L); s.path('M1522 2092L1552 2054H1740', stroke='#ffc07a', sw=5)
    s.rect(1522, 2092, 220, 112, C, r=6); s.rect(1522, 2092, 220, 12, '#d97a42'); s.rect(1522, 2136, 220, 8, D)
    for bx in (1562, 1664): s.rect(bx, 2092, 24, 112, D); s.poly([(bx, 2092), (bx + 24, 2092), (bx + 50, 2054), (bx + 28, 2054)], '#96423a'); s.rect(bx - 4, 2118, 32, 26, '#ffd45e', r=4); s.rect(bx + 4, 2126, 16, 10, D, r=2)
    for px, py in ((1522, 2092), (1522, 2186)): s.path(f'M{px} {py}h22l-22 20Z' if py < 2100 else f'M{px} {py-4}v22h22Z', '#ffd45e')
    s.ellipse(1596, 2074, 32, 8, '#7e3034', opacity=.6); s.ellipse(1660, 2076, 30, 7, '#7e3034', opacity=.6)
    thermos(1592, 2076, .84); mug(1652, 2078, .92)
with s.at(4, 12): trunk()
for x, y, k, rot, c in ((60,2182,.62,-28,'#ffcf2e'),(316,2190,.58,40,'#ff8a3d'),(470,2176,.50,-64,'#ffb02e'),(1010,2184,.60,18,'#ffcf2e'),(1160,2172,.52,-40,'#ff7a3d'),(1326,2182,.62,62,'#ffb02e'),(1478,2150,.5,-14,'#ffcf2e')): leaf(x, y, k, rot, c)
# ---------------------------------------------------------------- smaller file: the same paths, written with relative numbers (the stars stay as they are)
def tight(d):
    n = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'C': 6, 'Q': 4, 'A': 7, 'S': 4, 'T': 2, 'Z': 0}; r1 = lambda v: round(v, 1); X = Y = mx = my = 0.0; o = ''; last = ''
    def num(v): v = f'{v:.1f}'.rstrip('0').rstrip('.'); v = '0' if v in ('-0', '') else v; return v.replace('0.', '.', 1) if v[:2] == '0.' or v[:3] == '-0.' else v
    for c, args in re.findall(r'([MLHVCQASTZmlhvcqastz])([^MLHVCQASTZmlhvcqastz]*)', d):
        C = c.upper(); rel = c != C; k = n[C]
        if C == 'Z': o += 'z'; last = 'z'; X, Y = mx, my; continue
        a = [float(v) for v in re.findall(r'-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?', args)]
        for i in range(0, len(a), k):
            q = a[i:i + k]; bx, by = (X, Y) if rel else (0, 0); w = []
            if C == 'H': x, y = r1(q[0] + bx), Y; w = [x - X]
            elif C == 'V': x, y = X, r1(q[0] + by); w = [y - Y]
            elif C == 'A': x, y = r1(q[5] + bx), r1(q[6] + by); w = q[:3] + [int(q[3]), int(q[4]), x - X, y - Y]
            else: P = [r1(v + (by if j % 2 else bx)) for j, v in enumerate(q)]; w = [v - (Y if j % 2 else X) for j, v in enumerate(P)]; x, y = P[-2], P[-1]
            l = 'M' if C == 'M' and i == 0 and not o else ('m' if C == 'M' and i == 0 else 'l' if C == 'M' else C.lower()); s_ = ''
            for v in w: v = num(v); s_ += ('' if not s_ or v[0] == '-' else ' ') + v
            o += (l if l != last or l in 'mM' else ('' if s_[0] == '-' else ' ')) + s_; last = l; X, Y = x, y
            if C == 'M' and i == 0: mx, my = x, y
    return o
slim = lambda e: e if 'data-stars' in e else re.sub(r' d="([^"]*)"', lambda m: f' d="{tight(m.group(1))}"', e)
s.out = [slim(e) for e in s.out]; s.defs = [slim(e) for e in s.defs]
s.save('/home/user/sky-book/art/open-rit.svg')
