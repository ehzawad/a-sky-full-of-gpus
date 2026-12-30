import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('indiana')
s = Scene('open-indiana', u.palette, w=1700, h=2200, title=f"{u.name} under its GPU sky".replace('\n', ' '),
          desc='A spring evening on campus. On a wooden trestle Chip, in a hard hat and candy-striped trousers, carves a giant chipmunk with bulging cheeks out of pale limestone, while a small real chipmunk poses on a stump. Behind them stand the arched Sample Gates, the clock tower with its red tile roof, a little domed observatory and a stone bridge with cyclists over a turquoise stream, and a full moon rises over wooded hills.')
SKY = [(0, 1066), (118, 1066), (122, 1050), (214, 1050), (218, 1062), (258, 1062), (262, 888), (404, 888), (408, 1062), (466, 1062), (470, 1050), (560, 1050), (564, 1066), (1700, 1066)]
SKYC = ['#3f1442', '#571a4a', '#702251', '#8b2b56', '#a63858', '#c2485a', '#dc5c5b', '#f98f6c', '#ffc492', '#ffe6bd', '#ffe6bd', '#ffe6bd', '#ffe6bd', '#ffe6bd', '#ffe6bd']
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=SKYC)

# ------------------------------------------------------------------ small drawing helpers
def n1(v): return ('%.1f' % v).rstrip('0').rstrip('.') or '0'
def rc(x, y, w, h): return f'M{n1(x)} {n1(y)}h{n1(w)}v{n1(h)}h{n1(-w)}z'
def pg(*p): return 'M' + 'L'.join(f'{n1(x)} {n1(y)}' for x, y in p) + 'z'
def ball(x, y, r, ry=None): ry = ry or r; return f'M{n1(x-r)} {n1(y)}a{n1(r)} {n1(ry)} 0 1 0 {n1(2*r)} 0a{n1(r)} {n1(ry)} 0 1 0 {n1(-2*r)} 0z'
def sm(p, close=False):
    """smooth curve through points"""
    n = len(p); d = f'M{n1(p[0][0])} {n1(p[0][1])}'
    for i in range(n if close else n - 1):
        a = p[(i - 1) % n] if close or i else p[i]; b = p[i]; c = p[(i + 1) % n]; e = p[(i + 2) % n] if close or i + 2 < n else c
        d += f'C{n1(b[0]+(c[0]-a[0])/6)} {n1(b[1]+(c[1]-a[1])/6)} {n1(c[0]-(e[0]-b[0])/6)} {n1(c[1]-(e[1]-b[1])/6)} {n1(c[0])} {n1(c[1])}'
    return d + ('z' if close else '')
def spline(p, n):
    """n points along a smooth curve through p"""
    out = []; m = len(p) - 1
    for j in range(n):
        t = j / (n - 1) * m; i = min(int(t), m - 1); t -= i; a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, m)]
        out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in range(len(b))))
    return out
def symbol(svg): i = s._id('s'); s.defs.append(f'<g id="{i}">{svg}</g>'); return i
def use(i, x, y, k=1, rot=0, flip=False): s.raw(f'<use href="#{i}" transform="translate({n1(x)} {n1(y)})' + (f' rotate({n1(rot)})' if rot else '') + f' scale({-k if flip else k:.3g} {k:.3g})"/>')
def pth(d, c): return f'<path d="{d}" fill="{c}"/>'
def within(d): return s.clip(f'<path d="{d}"/>')
class Pile:
    """collects many small shapes per colour, so that hundreds of them become a handful of paths"""
    def __init__(self): self.d = {}
    def add(self, col, d): self.d[col] = self.d.get(col, '') + d
    def flush(self):
        for c, d in self.d.items(): s.path(d, c)
        self.d = {}

# ------------------------------------------------------------------ colours
SL, SM, SS, SD = '#fff4e0', '#f3dbc0', '#d3aaa6', '#9f748c'          # limestone: lit, front, shade, joints
G1, G2, G3, G4 = '#c3e06a', '#7cc25c', '#38a06c', '#17706a'          # spring greens, light to dark
PK, PKL, PKD = '#ef4f9f', '#ff9cc8', '#b32a80'                       # redbud
TILE, TILE_L, TILE_D = '#f0703f', '#ffab6b', '#a5324a'
LIT, DARK = '#ffd766', '#4b2458'
BLUE = '#2a9df4'; CRIM, CRIM_D, CREAM = '#c4183c', '#8c1238', '#fff4df'
RV, RVL, RVD = '#2cc3bd', '#a6f2e2', '#12909c'
R = random.Random(14)

# ------------------------------------------------------------------ sky: long bands of paper, laid like beds of limestone (under the stars)
def band(y, amp, ph, col, rim):
    p = [(x, y + math.sin(x * .0042 + ph) * amp + math.sin(x * .0105 + ph * 2.3) * amp * .36) for x in range(-40, 1781, 70)]; d = sm(p)
    return pth(d + 'V2210H-40z', col) + f'<path d="{d}" fill="none" stroke="{rim}" stroke-width="4"/>'
BANDS = [(150, 34, .4, '#4d1747'), (318, 38, 2.1, '#631e4e'), (486, 34, 3.7, '#7b2653'), (640, 38, 5.2, '#943157'), (782, 32, .9, '#ad3d59'), (906, 30, 2.6, '#c24859'), (1006, 24, 4.4, '#d45459')]
MOON = (1176, 1146, 76)
s.out.insert(1, ''.join(band(y, a, p, c, lighten(c, .10)) for y, a, p, c in BANDS) + ''.join(f'<circle cx="{MOON[0]}" cy="{MOON[1]}" r="{r}" fill="#ffb27f" opacity="{o}"/>' for r, o in ((250, .08), (180, .10), (122, .15))))
# the glow below the lowest star
def low(y, amp, ph, col):
    p = [(x, y + math.sin(x * .005 + ph) * amp + math.sin(x * .013 + ph * 2) * amp * .4) for x in range(-40, 1781, 70)]; s.path(sm(p) + 'V1700H-40z', col)
low(1092, 13, 1.2, '#f07a62'); low(1134, 11, 3.0, '#ff9d74')
x, y, r = MOON; s.circle(x, y, r + 13, '#ffd9a0', opacity=.45); s.circle(x, y, r, '#fff5d6'); s.path(f'M{x+18} {y-r+2}A{r} {r} 0 0 1 {x+18} {y+r-2}A{r*1.25} {r*1.25} 0 0 0 {x+18} {y-r+2}Z', '#ffe3ae'); s.path(ball(x - 30, y - 26, 13) + ball(x + 8, y - 44, 8) + ball(x - 4, y + 2, 10) + ball(x + 34, y - 16, 12) + ball(x - 50, y + 6, 6), '#ffd99c')
low(1172, 10, 4.6, '#ffbd8c'); low(1212, 9, .3, '#ffd9ab'); low(1256, 7, 2.2, '#ffebc8')

# ------------------------------------------------------------------ rolling woods in bloom
def ridge(f, col, seed, r0, r1, bottom, x0=-30, x1=1740):
    r = random.Random(seed); x = x0; d = f'M{x0} {bottom}V{n1(f(x0))}'
    while x < x1: w = r.uniform(r0, r1) * 1.5; d += f'L{n1(x)} {n1(f(x)+r.uniform(-.2,.2)*r0)}a{n1(w*.56)} {n1(w*.54)} 0 0 1 {n1(w)} 0'; x += w
    s.path(d + f'V{bottom}z', col)
def crowns(f, rows, step, cols, seed, r0, r1, x0=-30, x1=1730):
    """treetops on a hillside, planted in rows from back to front: cols = (body, lit side) pairs"""
    r = random.Random(seed)
    for j in range(rows):
        A, B = Pile(), Pile(); x = x0 + r.random() * r0; g = 1 + j * .10
        while x < x1:
            q = r.uniform(r0, r1) * g; y = f(x) + 6 + j * step * g + q * .55 + r.uniform(-.2, .2) * r0; a, b = r.choice(cols)
            A.add(a, f'M{n1(x-q)} {n1(y+q)}v{n1(-q)}a{n1(q)} {n1(q)} 0 0 1 {n1(2*q)} 0v{n1(q)}z'); B.add(b, f'M{n1(x-q*.74)} {n1(y-q*.1)}a{n1(q*.7)} {n1(q*.7)} 0 0 1 {n1(q*1.1)} {n1(-q*.5)}a{n1(q*1.3)} {n1(q*1.3)} 0 0 0 {n1(-q*1.1)} {n1(q*.5)}z'); x += q * 1.45
        A.flush(); B.flush()
F1 = lambda x: 1222 + math.sin(x * .0044 + 2.2) * 15 + math.sin(x * .011) * 5
F2 = lambda x: 1258 + math.sin(x * .0052 + .3) * 15 + math.sin(x * .013 + 1) * 5
F3 = lambda x: 1296 + math.sin(x * .0047 + 4.0) * 16 + math.sin(x * .012 + 2) * 5
F4 = lambda x: 1340 + math.sin(x * .0060 + 5.2) * 15 + math.sin(x * .014 + 3) * 6
ridge(F1, '#ea8b7e', 1, 8, 15, 1420); ridge(F2, '#c9657f', 2, 10, 18, 1440); crowns(F2, 3, 14, [('#bd5a7b', '#d87a8c'), ('#c9657f', '#e48c95'), ('#b35079', '#cc6c87')], 21, 9, 14, 560)
ridge(F3, '#8d4b88', 3, 12, 21, 1460); crowns(F3, 3, 16, [('#7f4283', '#a05c98'), ('#8d4b88', '#b26da2'), ('#a94a8c', '#e07fb0'), ('#6f4589', '#9674b2')], 22, 11, 17, 700)
ridge(F4, '#2c7583', 4, 14, 24, 1500); crowns(F4, 6, 21, [('#2b8a80', '#55b792'), ('#23706f', '#3b9a83'), ('#2b8a80', '#6cc18a'), ('#4fa56c', '#a3d678'), ('#23706f', '#4aa88a'), (PKD, PK), ('#c9529a', '#ffa9cc')], 23, 13, 20, 1330)

# ------------------------------------------------------------------ trees
def scal(x, y, rx, ry, n, r, j=.10):
    """a scalloped round shape, like a paper cloud"""
    p = []; ph = r.random() * 6.28
    for i in range(n): a = ph + 2 * math.pi * (i + r.uniform(-.2, .2)) / n; q = 1 + r.uniform(-j, j); p.append((x + math.cos(a) * rx * q, y + math.sin(a) * ry * q))
    d = f'M{n1(p[0][0])} {n1(p[0][1])}'
    for a, b in zip(p, p[1:] + p[:1]): c = math.hypot(b[0] - a[0], b[1] - a[1]) * .60; d += f'a{n1(c)} {n1(c)} 0 0 1 {n1(b[0]-a[0])} {n1(b[1]-a[1])}'
    return d + 'z'
def leaf(x, y, l, a, w=.36): c, q = math.cos(a) * l, math.sin(a) * l; return f'M{n1(x)} {n1(y)}q{n1(c*.5-q*w)} {n1(q*.5+c*w)} {n1(c)} {n1(q)}q{n1(-c*.5+q*w)} {n1(-q*.5-c*w)} {n1(-c)} {n1(-q)}z'
def crown(puffs, D, M, L, H, seed, trunk=None, ticks=6):
    """a treetop of overlapping puffs, each with a shadow, a body, a lit side and a few leaves"""
    r = random.Random(seed); o = trunk or ''
    for x, y, q in puffs:
        n = max(9, int(q / 5.5)); o += pth(scal(x + q * .09, y + q * .13, q * 1.03, q * .98, n, r), D) + pth(scal(x, y, q * .97, q * .92, n, r), M) + pth(scal(x - q * .2, y - q * .26, q * .58, q * .46, max(7, int(q / 8)), r, .16), L)
        h = g = ''
        for i in range(ticks):
            a = r.uniform(0, 6.28); z = r.uniform(.15, .8) * q; h += leaf(x - q * .1 + math.cos(a) * z, y - q * .12 + math.sin(a) * z * .8, r.uniform(7, 12), r.uniform(-1, .5)); a = r.uniform(-.6, 2.2); z = r.uniform(.6, .88) * q; g += leaf(x + math.cos(a) * z, y + math.sin(a) * z, r.uniform(7, 12), r.uniform(-.6, .8))
        o += pth(h, H) + pth(g, D)
    return symbol(o)
OAK = [(-62, -92, 50), (2, -120, 54), (62, -88, 50), (-86, -42, 44), (88, -38, 44), (-34, -34, 52), (36, -30, 52)]
TRUNK = pth('M-13 6L-9 -50H10L16 6z', '#6a3350') + pth('M3 6L4 -50H10L16 6z', '#4a2144')
T_green = crown(OAK, '#1c7a68', '#37a06a', '#6cc25e', '#c3e06a', 1, TRUNK); T_teal = crown(OAK, '#125c62', '#1f8274', '#3ba67f', '#7fd197', 2, TRUNK); T_lime = crown(OAK, '#3d9a58', '#79c257', '#b2dc66', '#ecf59a', 3, TRUNK)
def redbud(seed):
    """a redbud: dark forked branches with blossom sitting right on them"""
    r = random.Random(seed); w = '#5b2347'; o = ''
    for d, q in (('M0 6C-2 -30 -22 -58 -52 -96', 13), ('M0 -8C6 -50 14 -80 8 -132', 11), ('M2 -20C26 -50 48 -66 74 -88', 10), ('M-26 -62C-54 -74 -74 -74 -98 -66', 7), ('M44 -62C66 -62 84 -56 100 -44', 6), ('M8 -92C-8 -112 -22 -124 -34 -146', 6)): o += f'<path d="{d}" fill="none" stroke="{w}" stroke-width="{q}" stroke-linecap="round"/>'
    for x, y, q in ((-98, -72, 24), (-66, -104, 32), (-30, -146, 28), (10, -146, 32), (46, -122, 28), (80, -96, 30), (104, -52, 22), (-44, -72, 24), (26, -88, 26), (62, -66, 20), (-6, -108, 22)):
        o += pth(scal(x + 3, y + 5, q, q * .9, 9, r), PKD) + pth(scal(x, y, q * .94, q * .84, 9, r), PK) + pth(scal(x - q * .2, y - q * .24, q * .5, q * .42, 7, r, .16), PKL)
        o += pth(''.join(ball(x + r.uniform(-.8, .8) * q, y + r.uniform(-.8, .8) * q, r.uniform(2.4, 4)) for _ in range(5)), '#ffd3e4') + pth(''.join(ball(x + r.uniform(-1, 1) * q, y + r.uniform(-1, 1) * q, r.uniform(2.4, 3.6)) for _ in range(4)), '#8f1f6b')
    return symbol(o)
T_pink = redbud(5)

# ------------------------------------------------------------------ the Student Building: clock tower and red tile roofs
def lancet(x, y, w, h): return f'M{n1(x-w/2)} {n1(y+h)}V{n1(y+w*.7)}C{n1(x-w/2)} {n1(y+w*.3)} {n1(x-w*.2)} {n1(y+w*.1)} {n1(x)} {n1(y)}C{n1(x+w*.2)} {n1(y+w*.1)} {n1(x+w/2)} {n1(y+w*.3)} {n1(x+w/2)} {n1(y+w*.7)}V{n1(y+h)}z'
def arch(x, y, w, h): return f'M{n1(x-w/2)} {n1(y+h)}V{n1(y+w/2)}a{n1(w/2)} {n1(w/2)} 0 0 1 {n1(w)} 0V{n1(y+h)}z'
def tower(x, y, k):
    with s.at(x, y, k):
        for x0, x1, a in ((-300, -58, 0), (64, 330, 1)):                     # the two wings
            s.path(rc(x0, -232, x1 - x0, 232), SM if not a else '#e6c4b3'); s.path(pg((x0, -300), (x1, -300), (x1, -226), (x0 - 12, -226)) if not a else pg((x0, -300), (x1 - 26, -300), (x1, -226), (x0, -226)), TILE if not a else '#e05f3d')
            s.path(''.join(f'M{x0+(2 if a else 2-j*2.4):.0f} {-286+j*15}H{x1-(24-j*5 if a else 0)}' for j in range(4)), stroke=TILE_D if a else '#cf5338', sw=3, cap='butt'); s.path(f'M{x0} -300H{x1-(26 if a else 0)}', stroke=TILE_L, sw=6); s.path(rc(x0 - 8, -228, x1 - x0 + 14, 11), SL); s.path(rc(x0, -217, x1 - x0, 6), SS)
            for i in range(3):
                X = x0 + (x1 - x0) * (i + .5) / 3; s.path(ball(X, -262, 13), SL); s.path(ball(X + 1, -261, 8), DARK); s.path(arch(X, -198, 50, 84), SL); s.path(arch(X, -190, 38, 74), LIT); s.path(rc(X - 1.5, -190, 3, 74) + rc(X - 19, -152, 38, 3), '#e79a4a')
        s.path(rc(-60, -530, 92, 530), SL); s.path(rc(-16, -530, 48, 530), '#fae7cf'); s.path(rc(32, -530, 34, 530), SS)
        s.path(pg((-70, 0), (-70, -236), (-60, -262), (-60, 0)), SL); s.path(pg((32, 0), (32, -262), (42, -236), (42, 0)), '#e3c2b4')
        s.path(''.join(f'M-58 {-508+j*26}H31' for j in range(19)), stroke='#ecd0b8', sw=2.4, cap='butt'); s.path(''.join(f'M33 {-508+j*26}H65' for j in range(19)), stroke='#be9099', sw=2.4, cap='butt')
        # roof
        s.path(pg((-72, -534), (2, -622), (38, -534)), TILE); s.path(pg((2, -622), (76, -541), (38, -534)), TILE_D); s.path('M-58 -548L35 -549M-44 -565L30 -566M-30 -582L22 -583M-15 -600L13 -601', stroke='#ffb27a', sw=3); s.path('M36 -550L62 -555M29 -567L47 -571M21 -584L33 -587', stroke='#7f2246', sw=3); s.path('M2 -622L-72 -534', stroke=TILE_L, sw=5); s.path(ball(2, -624, 6), '#ffd766')
        s.path(pg((-76, -538), (39, -536), (39, -522), (-72, -523)), SL); s.path(pg((39, -536), (80, -545), (76, -529), (39, -522)), '#c29aa2'); s.path(pg((-68, -523), (36, -522), (34, -514), (-62, -514)), SS)
        # clock under its stone hood
        s.path('M-54 -478V-488A40 40 0 0 1 26 -488V-478H16V-488A30 30 0 0 0 -44 -488V-478Z', '#e2bfae'); s.path('M-54 -484V-490A40 40 0 0 1 26 -490V-484H20V-490A34 34 0 0 0 -48 -490V-484Z', '#ffffff')
        s.circle(-14, -488, 30, '#8c5a78'); s.circle(-14, -488, 26, '#ffffff'); s.path(''.join(f'M{n1(-14+math.sin(a*.5236)*18)} {n1(-488-math.cos(a*.5236)*18)}L{n1(-14+math.sin(a*.5236)*23)} {n1(-488-math.cos(a*.5236)*23)}' for a in range(12)), stroke=DARK, sw=3); s.path('M-14 -488L-27 -482.5M-14 -488L4 -486', stroke=DARK, sw=4.5); s.circle(-14, -488, 3.5, CRIM)
        s.ellipse(50, -492, 11, 27, '#7d5273'); s.ellipse(50, -492, 8.5, 23, '#f0dce6'); s.path('M50 -492L45 -486M50 -492L56 -491', stroke=DARK, sw=3)
        s.path(rc(-66, -456, 102, 9), '#ffffff'); s.path(rc(36, -456, 34, 9), '#c29aa2'); s.path(rc(-60, -447, 92, 5), SS)
        # belfry, slots
        s.path(rc(-38, -434, 48, 72), '#e2bfae'); s.path(rc(-34, -430, 40, 66), DARK); s.path(''.join(rc(-34, -426 + j * 9, 40, 4) for j in range(7)), '#a87f9a'); s.path(rc(-42, -364, 56, 7), '#ffffff'); s.path(rc(42, -430, 15, 66), '#6b3a62'); s.path(''.join(rc(42, -426 + j * 9, 15, 4) for j in range(7)), '#9a6f8d')
        s.path(rc(-24, -330, 20, 58), '#e2bfae'); s.path(rc(-21, -326, 14, 52), LIT); s.path(rc(-28, -336, 28, 7), '#ffffff'); s.path(rc(46, -326, 8, 52), '#e79a4a')
        s.path(rc(-40, -222, 14, 70) + rc(-4, -222, 14, 70), LIT); s.path(rc(-44, -152, 58, 6), '#ffffff')
use(T_green, 38, 1440, 1.42); use(T_teal, 122, 1470, 1.0, flip=True)
tower(333, 1463, .9)
use(T_teal, 706, 1452, 1.05)
s.path(sm([(-20, 1452), (300, 1456), (700, 1458), (1000, 1462), (1400, 1470), (1720, 1470)]) + 'V1880H-20z', G2)
s.path(''.join(ball(x, y, 84 * k, 9) for x, y, k in ((660, 1470, 1), (775, 1488, 1), (872, 1490, 1.1), (1000, 1499, 1.1), (1240, 1498, 1.2))), '#4f9f55')
use(T_green, 640, 1468, .98, flip=True); use(T_pink, 762, 1486, 1.12); use(T_teal, 860, 1488, 1.1); use(T_green, 985, 1498, 1.15); use(T_lime, 1110, 1500, 1.1, flip=True); use(T_teal, 1230, 1498, 1.18)

# ------------------------------------------------------------------ the Kirkwood Observatory on its knoll
use(T_teal, 1676, 1478, 1.16); use(T_pink, 1392, 1492, 1.06, flip=True)
s.path(sm([(1330, 1520), (1400, 1476), (1480, 1460), (1570, 1458), (1660, 1466), (1740, 1474)]) + 'V1600H1330z', G2); s.path(sm([(1360, 1500), (1400, 1476), (1480, 1460), (1570, 1458), (1660, 1466), (1740, 1474)]), stroke=G1, sw=7)
def observatory(x, y, k):
    with s.at(x, y, k):
        # flat roofed wing
        s.path(rc(30, -92, 84, 92), SM); s.path(rc(114, -92, 26, 92), SS); s.path(rc(24, -101, 94, 12), '#ffffff'); s.path(rc(118, -101, 28, 12), '#c29aa2'); s.path(rc(30, -89, 84, 5), SS); s.path('M40 -101v-15M66 -101v-15M92 -101v-15M116 -101v-15M138 -101v-15M36 -116H140', stroke='#8c5a78', sw=3)
        for X in (50, 84): s.path(rc(X, -70, 18, 30), '#ffffff'); s.path(rc(X + 3, -67, 12, 24), LIT)
        # drum, three sides of an octagon
        s.path(rc(-86, -124, 26, 124), SL); s.path(rc(-60, -124, 72, 124), '#fae7cf'); s.path(rc(12, -124, 26, 124), SS); s.path(''.join(f'M-85 {-106+i*18}H11' for i in range(6)), stroke='#e6c8b2', sw=2.4, cap='butt')
        for X, w, c in ((-79, 11, LIT), (-34, 20, LIT), (19, 11, '#e79a4a')): s.path(rc(X - 3, -104, w + 6, 38), '#ffffff' if X < 10 else '#e2bfae'); s.path(rc(X, -101, w, 32), c)
        s.path(rc(-92, -133, 136, 12), '#ffffff'); s.path(rc(12, -133, 32, 12), '#c29aa2'); s.path(rc(-86, -121, 98, 4), SS)
        # dome with an open slit and the telescope looking out
        D = 'M-84 -133C-84 -214 36 -214 36 -133Z'; s.path(D, '#fff6ec'); s.raw(f'<g clip-path="{within(D)}">')
        s.path('M10 -200C36 -180 30 -150 22 -130H60V-210Z', '#c9a4b8'); s.path('M-24 -194C-2 -180 8 -160 8 -133M-24 -194C16 -186 26 -160 26 -133M-24 -194C-66 -184 -74 -160 -76 -133', stroke='#dcbcc6', sw=3)
        s.path('M-62 -133C-60 -166 -50 -186 -34 -196L-12 -196C-28 -184 -36 -164 -36 -133Z', DARK); s.path('M-36 -133C-36 -164 -28 -184 -12 -196L-5 -196C-22 -182 -29 -162 -29 -133Z', '#ffffff'); s.path('M-58 -133C-58 -146 -56 -156 -52 -166L-37 -156C-39 -148 -40 -140 -40 -133Z', '#ff9a5a'); s.raw('</g>')
        with s.at(-47, -152, 1, -32): s.path(rc(-9, -58, 18, 62), '#ffc93c'); s.path(rc(2, -58, 7, 62), '#d98f2a'); s.path(rc(-12, -66, 24, 12), '#8a4a86'); s.path(rc(-9, -36, 18, 6), '#a5602f')
        # rough stone basement
        s.path(rc(-122, -42, 118, 42), '#f0d6bb'); s.path(rc(-122, -48, 122, 9), '#ffffff'); s.path(''.join(rc(-120 + i * 24 + (j % 2) * 11, -38 + j * 13, 17, 8) for j in range(3) for i in range(5) if -120 + i * 24 + (j % 2) * 11 < -22), '#dcb8a8'); s.path(rc(-102, -34, 18, 20) + rc(-58, -34, 18, 20), DARK)
observatory(1545, 1466, 1.02)
use(T_green, 1690, 1486, .40)

# ------------------------------------------------------------------ meadow, brick plaza and path
s.path(sm([(-20, 1660), (300, 1640), (640, 1622), (900, 1624), (1200, 1612), (1720, 1590)]) + 'V1880H-20z', '#6cb657')
for y0, x0, w in ((1612, 40, 200), (1636, 610, 150), (1664, 560, 170), (1690, 20, 230), (1702, 610, 160), (1622, 1400, 110)): s.path(f'M{x0} {y0}q{w/2} -9 {w} -3', stroke='#94d06a', sw=7)
PLAZA = sm([(-20, 1470), (300, 1470), (720, 1470), (800, 1502), (960, 1526), (1180, 1536), (1400, 1538), (1720, 1530)]) + sm([(1720, 1574), (1400, 1580), (1180, 1582), (960, 1578), (800, 1580), (600, 1596), (380, 1606), (150, 1604), (-20, 1596)]).replace('M', 'L', 1) + 'z'
s.path(PLAZA, '#cc6250'); s.raw(f'<g clip-path="{within(PLAZA)}">'); s.path('M-20 1470H712L738 1484H-20Z', '#a5475a')
y = 1488; d = e = ''; j = 0
while y < 1606:
    q = 7 + (y - 1488) * .055; d += f'M-20 {n1(y)}H1720'; e += ''.join(f'M{n1(x)} {n1(y)}v{n1(q)}' for x in [i * q * 2.6 + (j % 2) * q * 1.3 - 20 for i in range(int((1740 if y < 1582 else 760) / (q * 2.6)))]); y += q; j += 1
s.path(d, stroke='#e08b6c', sw=2.2); s.path(e, stroke='#e08b6c', sw=2.2, cap='butt'); s.raw('</g>')

# ------------------------------------------------------------------ the Sample Gates
def lantern(x, y, k=1, glow=True):
    if glow: s.circle(x, y + 2, 30 * k, '#ffd766', opacity=.28)
    with s.at(x, y, k): s.path('M-13 -14H13L8 18H-8Z', '#2b1b3f'); s.path('M-9 -11H9L5.5 14H-5.5Z', '#ffe38a'); s.path('M-1.5 -11H1.5V14H-1.5Z', '#2b1b3f'); s.path('M-16 -14L0 -28L16 -14Z', '#2b1b3f'); s.path('M-2 -34h4v8h-4zM-8 18h16l-5 7h-6z', '#2b1b3f')
def oct3(x, y, w, h, c=(SL, '#f8e3ca', SS)): s.path(rc(x - w / 2, y, w * .27, h), c[0]); s.path(rc(x - w * .23, y, w * .46, h), c[1]); s.path(rc(x + w * .23, y, w * .27, h), c[2])
def cap3(x, y0, w0, y1, w1, c=(SL, '#f3dbc0', '#c69ba3')):
    for a, b, q in ((-.5, -.23, c[0]), (-.23, .23, c[1]), (.23, .5, c[2])): s.path(pg((x + a * w0, y0), (x + b * w0, y0), (x + b * w1, y1), (x + a * w1, y1)), q)
def pier(x, y, k):
    with s.at(x, y, k):
        oct3(0, -240, 84, 240); s.path(''.join(f'M-41 {-222+i*23}H19' for i in range(10)), stroke='#ecd0b8', sw=2.4, cap='butt'); s.path(''.join(f'M20 {-222+i*23}H41' for i in range(10)), stroke='#be9099', sw=2.4, cap='butt'); s.path(''.join(f'M{-19+((i*17)%34)} {-222+i*23}v23' for i in range(9)), stroke='#ecd0b8', sw=2.4)
        cap3(0, 0, 100, -16, 86); oct3(0, -350, 71, 100)
        for X, w, c, e in ((-26, 10, '#e2bfae', '#ffffff'), (0, 23, '#d3aaa6', '#ffffff'), (26, 10, '#9f748c', '#e2bfae')): s.path(lancet(X, -336, w, 80), c); s.path(lancet(X + w * .16, -328, w * .62, 72), '#b98a98' if X == 0 else c)
        cap3(0, -238, 86, -248, 98, ('#ffffff', '#ffffff', '#d3aaa6')); cap3(0, -248, 98, -256, 74, (SL, '#f3dbc0', '#c69ba3'))
        cap3(0, -350, 72, -358, 86, ('#ffffff', '#ffffff', '#d3aaa6')); cap3(0, -358, 86, -378, 58); cap3(0, -378, 62, -382, 62, ('#ffffff', '#ffffff', '#d3aaa6')); cap3(0, -382, 56, -404, 26); cap3(0, -404, 30, -408, 30, ('#ffffff', '#ffffff', '#d3aaa6'))
        s.path('M-9 -408C-20 -412 -21 -424 -12 -430C-10 -422 -7 -418 0 -417C7 -418 10 -422 12 -430C21 -424 20 -412 9 -408Z', SL); s.path('M2 -417C8 -418 10 -422 12 -430C21 -424 20 -412 9 -408H2Z', '#d3aaa6'); s.path('M-9 -418C-13 -432 -8 -444 0 -452C8 -444 13 -432 9 -418Z', '#ffffff'); s.path('M1 -451C9 -443 13 -432 9 -418H2C6 -430 5 -441 1 -451Z', '#d3aaa6')
def side(x, y, k, sg):
    """garden wall with a pointed arch, to the left (sg=-1) or right (sg=1) of a pier"""
    X = lambda v: x + sg * v * k; Y = lambda v: y + v * k; P = lambda *p: pg(*[(X(a), Y(b)) for a, b in p])
    s.path(P((196, 0), (224, 0), (224, -146), (196, -172)), SL if sg < 0 else SS); s.path(P((40, 0), (200, 0), (200, -206), (40, -206)), '#f8e3ca')
    s.path(''.join(f'M{n1(X(42))} {n1(Y(-186+i*23))}H{n1(X(199))}' for i in range(8)), stroke='#ecd0b8', sw=2.3, cap='butt'); s.path(''.join(f'M{n1(X(58+((i*37)%30)))} {n1(Y(-186+i*23))}v{n1(23*k)}' + f'M{n1(X(186-((i*23)%18)))} {n1(Y(-186+i*23))}v{n1(23*k)}' for i in range(8)), stroke='#ecd0b8', sw=2.3)
    A = lambda w, h: f'M{n1(X(120-w))} {n1(Y(0))}V{n1(Y(-92))}C{n1(X(120-w))} {n1(Y(-92-(h-92)*.55))} {n1(X(120-w*.45))} {n1(Y(-h+9))} {n1(X(120))} {n1(Y(-h))}C{n1(X(120+w*.45))} {n1(Y(-h+9))} {n1(X(120+w))} {n1(Y(-92-(h-92)*.55))} {n1(X(120+w))} {n1(Y(-92))}V{n1(Y(0))}z'
    s.path(A(64, 182), SS); s.path(A(60, 176), '#ffffff'); s.path(A(53, 167), '#d3aaa6'); s.path(A(48, 161), '#b98a98'); O = A(46, 158); s.path(O, '#f3dbc0')
    s.raw(f'<g clip-path="{within(O)}"><g transform="translate({n1(10*k)} {n1(5*k)})"><g clip-path="{within(O)}">'); s.path(O, '#176062'); q = random.Random(int(x)); LX = X(74) if sg > 0 else X(166)
    for a, b, r_, c in ((14, -118, 34, '#23807a'), (64, -128, 30, '#2f9a78'), (86, -84, 28, '#23807a'), (4, -72, 26, '#2f9a78'), (44, -80, 30, '#4fb06a'), (74, -56, 20, '#6cc25e')): s.path(scal(LX + a * k, Y(b), r_ * k, r_ * .86 * k, 9, q), c)
    s.path(rc(LX - 20 * k, Y(-44), 140 * k, 60 * k), G2); s.path(rc(LX - 20 * k, Y(-46), 140 * k, 6 * k), G1); s.path(pg((LX + 18 * k, Y(4)), (LX + 74 * k, Y(4)), (LX + 52 * k, Y(-44)), (LX + 42 * k, Y(-44))), '#cc6250'); s.raw('</g></g></g>')
    s.path(P((36, -204), (206, -200), (206, -210), (36, -216)), SS); s.path(P((36, -214), (208, -208), (200, -224), (36, -232)), '#ffffff'); s.path(P((36, -214), (208, -208), (207, -213), (36, -219)), '#e6c8b2'); s.path(''.join(rc(X(54 + i * 24) - 4 * k, Y(-206), 8 * k, 9 * k) for i in range(6)), '#d3aaa6'); s.path(P((40, 0), (200, 0), (200, -12), (40, -12)), SL)
GK, GY = .94, 1474
for px, sg in ((168, -1), (512, 1)): side(px, GY, GK, sg)
for px in (168, 512): pier(px, GY, GK); lantern(px, GY - 142, .92)

# ------------------------------------------------------------------ a flower bed in cream and crimson
def bed(x, y, w, h):
    s.path(f'M{x+6} {y+h}h{w+10}l-10 9h-{w+4}z', '#1d1238', opacity=.18); q = random.Random(int(x + y)); s.path(f'M{x} {y+6}C{x+w*.1} {y-26} {x+w*.9} {y-26} {x+w} {y+6}z', '#1c7a68')
    A = {'#ffffff': '', '#e0264d': '', '#ff7a8a': '', '#8fd36a': ''}
    for i in range(int(w * .75)):
        a = q.uniform(.03, .97); b = q.uniform(0, 1); c = '#8fd36a' if i % 9 == 0 else ('#e0264d' if abs(a - .5) < .27 - b * .05 else '#ffffff'); c = '#ff7a8a' if c == '#e0264d' and i % 4 == 0 else c; A[c] += ball(x + a * w, y + 4 - b * 25 * math.sin(a * 3.14) ** .6, q.uniform(3.4, 5.2))
    for c, d in A.items(): s.path(d, c)
    s.path(rc(x - 4, y + 4, w + 8, 9), '#ffffff'); s.path(rc(x, y + 13, w, h - 13), '#f3dbc0'); s.path(rc(x, y + 13, w, 5), SS); s.path(''.join(rc(x + (i + 1) * w / 4, y + 14, 2.5, h - 14) for i in range(3)), '#e2bfae')
bed(604, 1532, 146, 34)

# ------------------------------------------------------------------ the river, the bridge and the riders
RIVER = sm([(-20, 1752), (160, 1744), (420, 1736), (640, 1726), (820, 1712), (1040, 1694), (1240, 1676), (1400, 1664), (1720, 1654)]) + sm([(1720, 1842), (1500, 1850), (1300, 1856), (1000, 1862), (700, 1860), (420, 1856), (200, 1850), (-20, 1840)]).replace('M', 'L', 1) + 'z'
s.path(RIVER, RV); s.raw(f'<g clip-path="{within(RIVER)}">')
s.path(sm([(-20, 1772), (300, 1760), (640, 1748), (1040, 1716), (1400, 1684), (1720, 1674)]) + 'V1640H-20z', RVD)
s.path(sm([(-20, 1852), (300, 1838), (700, 1846), (1100, 1838), (1500, 1826), (1720, 1806)]) + 'V1880H-20z', '#1fb0b4')
q = random.Random(4); d = e = f_ = ''; i = 0
for j in range(6):
    x = -60 + q.uniform(0, 120)
    while x < 1700:
        b = 1762 - max(0, x - 420) * .080; y = b + 12 + (1846 - b) * (j + .5 + q.uniform(-.25, .25)) / 6; w = q.uniform(34, 100) * (.7 + j * .08); L = f'M{n1(x)} {n1(y)}q{n1(w/2)} {n1(q.uniform(-5,5))} {n1(w)} 0'; i += 1
        if i % 6 == 0: f_ += L
        elif i % 4 == 0: e += L
        else: d += L
        x += w + q.uniform(70, 210)
s.path(d, stroke=RVL, sw=5); s.path(e, stroke='#ffffff', sw=4); s.path(f_, stroke='#ffc592', sw=6); s.raw('</g>')

def slabs(p, h, seed, cols=(SL, SM, SS), w=(34, 78)):
    """a low ledge of limestone slabs along the line p"""
    q = random.Random(seed); x = p[0][0]; T, F, D = '', '', ''
    def Y(x):
        for (a, b), (c, d) in zip(p, p[1:]):
            if a <= x <= c: return b + (d - b) * (x - a) / (c - a)
        return p[-1][1]
    while x < p[-1][0]:
        z = q.uniform(*w); a, b = Y(x), Y(x + z); g = h * q.uniform(.7, 1.25); l = q.uniform(-3, 3)
        F += pg((x, a + l), (x + z - 3, b + l), (x + z - 5, b + g), (x + 3, a + g)); T += pg((x - 1, a + l - 7), (x + z - 6, b + l - 7), (x + z - 2, b + l + 2), (x, a + l + 2)); D += pg((x + z * .62, a + l + 2), (x + z - 3, b + l + 2), (x + z - 5, b + g), (x + z * .55, a + g)); x += z
    s.path(F, cols[1]); s.path(D, cols[2]); s.path(T, cols[0])
slabs([(-10, 1746), (420, 1732), (640, 1722), (820, 1708), (1040, 1690), (1240, 1672), (1400, 1660), (1710, 1650)], 15, 3)

# a stone bridge
BR = sm([(1376, 1572), (1460, 1556), (1560, 1549), (1650, 1553), (1720, 1562)])
def rider(x, y, k, shirt, helmet, skin, bike, ph=0):
    with s.at(x, y, k, 0, True):
        for a in (-30, 30): s.path(ball(a, -21, 20), 'none', '#2b1b3f', 4.5); s.path(''.join(f'M{a} -21L{n1(a+math.cos(ph+i*1.047)*18)} {n1(-21+math.sin(ph+i*1.047)*18)}' for i in range(6)), stroke='#fff0dc', sw=1.8); s.circle(a, -21, 3.5, '#2b1b3f')
        s.path('M-12 -60L10 -44L2 -17L10 -15', stroke=darken(skin, .3), sw=7.5)
        s.path('M-30 -21L-10 -50L21 -49L-2 -18ZM-12 -56L-2 -18M-30 -21L-2 -18M30 -21L20 -56h9', stroke=bike, sw=4.6); s.path('M-20 -57h15', stroke='#2b1b3f', sw=6)
        s.path('M-12 -61L13 -52L-1 -30L-5 -8L4 -6', stroke=skin, sw=8); s.path('M-13 -62L6 -55', stroke='#2b1b3f', sw=12); s.path('M-7 -6H7', stroke='#ffffff', sw=6)
        s.path('M-13 -64L12 -87', stroke=shirt, sw=18); s.path('M-7 -60L14 -78', stroke=darken(shirt, .25), sw=6); s.path('M13 -87L22 -74', stroke=shirt, sw=9); s.path('M22 -74L28 -59', stroke=skin, sw=6)
        s.circle(22, -101, 9.5, skin); s.path('M9 -103C8 -120 32 -122 35 -106L34 -101H20Z', helmet); s.path('M13 -108C18 -116 26 -117 31 -112', stroke='#ffffff', sw=3); s.circle(27, -100, 1.8, NIGHT)
for x, a in ((1440, ('#e0264d', '#ffffff', SKIN[1], '#ffc93c', 0)), (1540, ('#ffc93c', '#2a9df4', SKIN[3], '#e0264d', .4)), (1638, ('#7a5cf0', '#ffd23f', SKIN[2], '#1fbf9c', .8))): rider(x, 1562 - 9 * math.sin((x - 1376) / 344 * 3.14), .92, *a)
s.path(BR + 'V1676H1376z', SM); s.path('M1376 1596H1720V1604H1376z', '#e2bfae')
s.path(''.join(f'M1376 {y}H1720' for y in (1620, 1640, 1660)) + ''.join(f'M{x} {y}v20' for x, y in ((1396, 1600), (1412, 1620), (1398, 1640), (1420, 1640), (1684, 1620), (1700, 1600), (1698, 1640), (1450, 1604), (1500, 1604), (1590, 1604), (1640, 1604))), stroke='#e2bfae', sw=2.6)
AR = lambda o: f'M{1436-o} 1680V{1664}C{1452-o*.8} {1616-o} {1500} {1596-o} 1546 {1596-o}S{1640+o*.8} {1616-o} {1656+o} 1664V1680z'
s.path(AR(15), '#ffffff'); s.path(''.join(f'M{n1(1546+math.cos(a)*112)} {n1(1672-math.sin(a)*76)}L{n1(1546+math.cos(a)*128)} {n1(1672-math.sin(a)*94)}' for a in [.12 + i * .29 for i in range(11)]), stroke='#d3aaa6', sw=3); s.path(AR(0), '#0d6b80'); s.path('M1452 1680C1456 1650 1500 1624 1546 1624S1636 1650 1640 1680z', '#1aa3aa'); s.path('M1470 1668H1560M1540 1656H1610', stroke=RVL, sw=4)
s.path(BR, stroke='#ffffff', sw=11); s.path(sm([(1376, 1581), (1460, 1565), (1560, 1558), (1650, 1562), (1720, 1571)]), stroke=SS, sw=4)

# ------------------------------------------------------------------ the near bank and the stone floor
s.path(sm([(-20, 1846), (200, 1856), (420, 1862), (700, 1866), (1000, 1868), (1300, 1862), (1500, 1856), (1720, 1848)]) + 'V2210H-20z', s.grad('#5fb35a', '#2f8d62', '#176a62'))

s.path(pg((1380, 1890), (1428, 1926), (1456, 2060), (1380, 2060)), '#1f7a62')
def blades(cols, seed, n=6, h=46, w=30):
    q = random.Random(seed); o = ['', '']
    for i in range(n): x = (i / (n - 1) - .5) * w; l = h * q.uniform(.55, 1); b = x * q.uniform(.7, 1.5) + q.uniform(-7, 7); o[i % 2] += f'M{n1(x*.45-3.4)} 0Q{n1(x*.7-1)} {n1(-l*.6)} {n1(x*.6+b)} {n1(-l)}Q{n1(x*.8+3)} {n1(-l*.5)} {n1(x*.45+3.4)} 0z'
    return symbol(pth(o[0], cols[0]) + pth(o[1], cols[1]))
TUFT = blades(('#8fd05f', '#4fae5c'), 1); TUFT2 = blades(('#1d7a66', '#2f9a6a'), 2, 7, 52, 38); TUFT3 = blades(('#c3e06a', '#7cc25c'), 3, 5, 38, 26)
q = random.Random(9)
for i in range(34): x = -10 + i * 52 + q.uniform(-18, 18); use((TUFT, TUFT2, TUFT3)[i % 3], x, 1862 + q.uniform(0, 10) - abs(x - 850) * .008, q.uniform(.8, 1.15), 0, i % 2)
for i in range(40): x = q.uniform(-10, 1710); y = q.uniform(1892, 2040); use((TUFT, TUFT2, TUFT)[i % 3], x, y, .55 + (y - 1880) / 420, 0, i % 2)

def bloom(c, l, m): return symbol('<path d="M0 0V13" stroke="#8fd05f" stroke-width="2.6" fill="none"/>' + pth(''.join(ball(math.sin(i * 1.2566) * 5.4, -math.cos(i * 1.2566) * 5.4, 4.1) for i in range(5)), c) + pth(''.join(ball(math.sin(i * 1.2566) * 5.4 - .9, -math.cos(i * 1.2566) * 5.4 - 1, 2) for i in range(5)), l) + pth(ball(0, 0, 3), m))
VIOLET, BEAUTY, DANDY = bloom('#8f6bf2', '#c9b5ff', '#ffd23f'), bloom('#ff9cc8', '#ffe1ee', '#ffd23f'), bloom('#ffc32e', '#fff0a0', '#f08a2a')
for i, (x, y) in enumerate(((176, 1902), (198, 1912), (22, 1898), (120, 1956), (366, 1950), (384, 1962), (402, 1948), (520, 1968), (742, 1896), (738, 1962), (764, 1926), (746, 2004), (766, 2016), (1412, 1904), (1430, 1918), (1406, 1990), (1424, 2002), (1444, 1992), (1688, 1962), (1668, 2016))): use((VIOLET, VIOLET, BEAUTY, DANDY, BEAUTY)[i % 5], x, y, .95 + (y - 1890) / 330)

# ------------------------------------------------------------------ the stone floor: a bed of limestone, with sea creatures in the cut edge
TOPE = [(-20, 2050), (90, 2044), (170, 2054), (300, 2046), (430, 2052), (560, 2040), (700, 2048), (850, 2042), (1000, 2050), (1180, 2040), (1330, 2050), (1450, 2042), (1580, 2052), (1720, 2044)]
EDGE = [(-20, 2136), (70, 2130), (84, 2138), (250, 2134), (330, 2141), (470, 2133), (610, 2139), (626, 2131), (800, 2137), (980, 2132), (1100, 2140), (1260, 2134), (1274, 2141), (1420, 2134), (1560, 2140), (1720, 2133)]
s.path('M' + 'L'.join(f'{x} {y-7}' for x, y in TOPE) + 'V2210H-20z', '#1b6c5f', opacity=.55); s.path('M' + 'L'.join(f'{x} {y}' for x, y in TOPE) + 'V2210H-20z', '#f0d2b4')
s.path('M-20 2070L200 2062L420 2074L760 2060L1100 2072L1500 2060L1720 2068V2090L1400 2082L1000 2096L600 2084L200 2094L-20 2086Z', '#f8e4ca')
s.path('M170 2054L196 2084L160 2110L176 2134M560 2040L590 2066L572 2098L600 2138M850 2042L842 2070L880 2092M1330 2050L1318 2082L1352 2106L1340 2136M1450 2042L1474 2070L1460 2092', stroke='#c99c9c', sw=5)
s.path('M' + 'L'.join(f'{x} {y}' for x, y in EDGE) + 'V2210H-20z', '#d8ab9f')
L2 = [(x + 30, y + 24 + (i % 3) * 3) for i, (x, y) in enumerate(EDGE[::2])]; L3 = [(x - 20, y + 47 - (i % 2) * 4) for i, (x, y) in enumerate(EDGE[1::2])]
s.path('M-20 2162L' + 'L'.join(f'{x} {y}' for x, y in L2) + 'L1720 2160V2210H-20z', '#c18c98'); s.path('M-20 2184L' + 'L'.join(f'{x} {y}' for x, y in L3) + 'L1720 2182V2210H-20z', '#a46d8a')
s.path('M' + 'L'.join(f'{x} {y}' for x, y in EDGE), stroke='#fff6e6', sw=7)
s.path('M112 2140v22M388 2140v20M560 2140v20M742 2140v22M924 2138v24M1186 2142v18M1356 2140v22M1520 2142v18M250 2164v20M480 2166v18M660 2164v20M850 2166v16M1060 2164v18M1290 2166v18M1440 2164v18', stroke='#a87888', sw=4)
FO = '#ffeed6'
for x, y, d in ((300, 2152, 'c20 8 46 -6 74 4'), (690, 2174, 'c-16 -10 -44 2 -66 -4'), (1012, 2154, 'c22 -10 50 6 80 -2'), (1234, 2176, 'c18 8 40 -6 62 2'), (520, 2190, 'c20 -6 40 6 62 0')): s.path(f'M{x} {y}{d}', stroke=FO, sw=12, cap='butt', dash='5 2.6')
def shell(x, y, k, rot=0):
    with s.at(x, y, k, rot): s.path('M-15 8C-20 -8 -8 -17 0 -17C8 -17 20 -8 15 8C8 13 -8 13 -15 8Z', FO); s.path('M0 9V-13M-3 9L-9 -11M3 9L9 -11M-7 9L-15 -2M7 9L15 -2', stroke='#c18c98', sw=2.6)
shell(440, 2158, .95, -14); shell(792, 2160, 1.0, 12); shell(884, 2184, .85, -30); shell(1140, 2162, .9, 24); shell(1392, 2158, 1, -10); shell(336, 2184, .8, 18)
for x, y, f in ((588, 2164, 1), (964, 2182, -1), (1330, 2184, 1)): s.path(f'M{x} {y}c{4*f} -14 {24*f} -16 {28*f} -2c{2*f} 12 {-16*f} 18 {-22*f} 8c{-4*f} -8 {6*f} -14 {12*f} -8', stroke=FO, sw=5)

# ------------------------------------------------------------------ the chipmunk, twice: once alive, once in limestone
LIVE = dict(fur='#d9783a', furL='#f5ab62', furD='#a34d2c', head='#bd5c2c', cream='#fff1d8', creamS='#f1cda6', dark='#3a1f33', line='#7a3826', nose='#ef6f86', ear='#f7a58c', earD='#e58673', nut='#b5702f', nutL='#e6ad5c', nutD='#8a4a24', cap='#6b3f2a', capL='#96603c', capD='#4a2a24', tooth='#ffffff', paw='#f4bd90', pawD='#d98f62')
STONE = dict(fur='#f5dcc0', furL='#fffaf0', furD='#c99a9e', head='#e9c8ae', cream='#fff2db', creamS='#dfb8a8', dark='#a67c90', line='#a67c90', nose='#d9b0a8', ear='#cda2a2', earD='#b18694', nut='#eed0b2', nutL='#fff7e8', nutD='#c79c9f', cap='#dcb7a8', capL='#f8e2ca', capD='#b98f9a', tooth='#fffaf0', paw='#fbe8d0', pawD='#cfa3a2')
HEAD = 'M-62 -548C-30 -568 22 -568 52 -546C90 -522 108 -490 114 -452C164 -442 192 -398 178 -350C164 -306 112 -296 72 -314C40 -296 -52 -294 -92 -310C-142 -296 -196 -316 -202 -362C-208 -410 -174 -448 -130 -454C-124 -494 -102 -528 -62 -548Z'
BODY = 'M-96 -330C-152 -270 -176 -170 -156 -90C-146 -46 -124 -10 -96 2H150C210 -26 222 -110 202 -184C186 -250 146 -306 92 -334Z'
BELLY = 'M-84 -330C-126 -262 -146 -172 -126 -90C-112 -40 -72 -6 -30 -4C24 -10 44 -70 48 -130C52 -212 36 -284 24 -330Z'
THIGH = 'M58 -160C122 -186 200 -140 206 -64C210 -18 178 8 126 8H40C10 -4 24 -40 30 -70C34 -104 34 -142 58 -160Z'
FOOTR = 'M-30 9C-54 4 -54 -26 -18 -34C22 -42 66 -36 92 -20C108 -8 100 9 78 9Z'
FOOTL = 'M-100 9C-150 10 -162 -20 -128 -31C-96 -40 -58 -32 -46 -12C-40 2 -58 9 -100 9Z'
EARL = 'M-126 -500C-158 -556 -152 -620 -118 -636C-82 -624 -56 -584 -48 -534Z'
EARLI = 'M-112 -524C-136 -562 -132 -602 -114 -614C-92 -602 -76 -574 -68 -542Z'
EARR = 'M40 -536C48 -588 74 -628 112 -634C144 -614 146 -556 112 -498Z'
EARRI = 'M62 -544C68 -578 88 -606 108 -612C126 -596 126 -558 104 -520Z'
ARMR = 'M60 -314C112 -300 134 -236 112 -190C96 -164 58 -164 36 -182L-4 -212C-20 -226 -8 -254 14 -248L46 -232C54 -252 40 -284 60 -314Z'
ARML = 'M-104 -314C-146 -298 -168 -240 -152 -198C-138 -174 -114 -180 -98 -198L-72 -224C-60 -240 -74 -260 -92 -250L-108 -240C-108 -264 -96 -290 -104 -314Z'
NUT = 'M-86 -258C-88 -206 -62 -176 -41 -160C-20 -176 6 -206 4 -258Z'
CAPN = 'M-98 -250C-108 -296 -74 -316 -42 -318C-8 -316 24 -296 14 -250C-10 -238 -72 -238 -98 -250Z'
def chipmunk(P, x, y, k, stone=False):
    """x, y = middle of the seat. In stone the tail is missing: that part of the block is not carved yet."""
    def part(d, base, *over):
        s.path(d, base)
        if over:
            s.raw(f'<g clip-path="{within(d)}">')
            for o in over:
                if len(o) == 2: s.path(o[0], o[1])
                else: s.path(o[0], stroke=o[1], sw=o[2])
            s.raw('</g>')
    with s.at(x, y, k):
        if not stone:
            s.path('M116 -4C190 10 262 -8 300 -62C332 -112 340 -176 328 -238C318 -290 304 -330 310 -372C315 -404 332 -430 356 -458C330 -468 304 -474 288 -470C240 -462 202 -430 193 -380C184 -326 206 -276 221 -228C232 -172 204 -128 148 -106Z' + leaf(296, -66, 44, -.95, .30) + leaf(322, -150, 46, -1.25, .28) + leaf(318, -238, 44, -1.35, .28) + leaf(306, -330, 42, -1.2, .28) + leaf(300, -462, 58, -.22, .22) + leaf(222, -236, 42, -2.15, .28) + leaf(196, -350, 42, -1.95, .28) + leaf(236, -446, 40, -1.55, .30), P['dark'])
            s.path('M122 -24C190 -12 250 -32 284 -88C311 -134 315 -190 303 -240C291 -288 283 -320 289 -360C295 -396 310 -424 334 -450C288 -456 232 -428 215 -376C205 -330 223 -280 237 -236C247 -180 216 -122 150 -92Z', P['fur'])
            s.path('M198 -44C240 -56 266 -72 284 -104C311 -146 313 -194 303 -240C291 -288 283 -320 289 -360C295 -396 310 -424 334 -450C322 -452 308 -450 296 -446C272 -416 262 -380 262 -344C262 -300 284 -250 280 -196C276 -138 246 -84 198 -44Z', P['furD'])
            s.path('M300 -440C268 -436 242 -414 232 -380C246 -400 270 -420 300 -440ZM228 -352C224 -316 234 -286 246 -256C246 -290 236 -320 228 -352ZM254 -232C262 -192 252 -154 226 -124C240 -156 252 -190 254 -232ZM208 -108C186 -84 164 -74 140 -66C168 -62 192 -78 208 -108Z', P['furL'])
        part(EARL, P['fur'], (EARLI, P['ear']), ('M-134 -520C-150 -560 -146 -606 -122 -624', P['furL'], 7)); part(EARR, P['furD'], (EARRI, P['earD']))
        part(BODY, P['fur'], ('M118 -336C176 -290 214 -200 206 -90L240 -90V-340Z', P['furD']),
             ('M92 -334C150 -280 180 -196 176 -96', P['dark'], 18), ('M72 -334C128 -274 156 -196 154 -96', P['cream'], 18), ('M52 -334C108 -270 134 -196 132 -96', P['dark'], 18),
             (BELLY, P['cream']), ('M-10 -330C30 -260 26 -120 -30 -4H60V-330Z', P['creamS']), ('M-136 -260C-158 -190 -152 -100 -128 -50', P['furL'], 12))
        s.path('M-92 -120q8 16 2 34M-64 -96q8 16 2 34M-84 -62q8 14 2 28M-40 -128q6 16 0 32', stroke=P['creamS'], sw=6)
        part(FOOTL, P['paw'], ('M-170 -6C-120 4 -80 2 -30 -8V24H-170Z', P['pawD']))
        part(THIGH, P['fur'], ('M96 -176C190 -156 196 -36 116 -10C90 0 40 0 20 0V30H236V-190Z', P['furD']), ('M70 -138C46 -112 52 -80 42 -50', P['furL'], 12))
        part(FOOTR, P['paw'], ('M-60 -4C-10 6 50 6 110 -10V24H-60Z', P['pawD'])); s.path('M-132 -8v14M-108 -10v15M-28 -8v14M-4 -10v15', stroke=P['line'], sw=6)
        part(NUT, P['nut'], ('M-26 -270C-6 -230 -18 -190 -42 -160H24V-270Z', P['nutD']), ('M-70 -238C-68 -216 -60 -200 -52 -192', P['nutL'], 11))
        part(CAPN, P['cap'], ('M-20 -322C10 -300 8 -260 -6 -236H30V-322Z', P['capD']), ('M-86 -262C-88 -290 -70 -304 -50 -308', P['capL'], 10)); s.path('M-70 -272l8 -8M-46 -262l8 -8M-24 -272l8 -8M-46 -288l8 -8', stroke=P['capD'], sw=5)
        part(ARML, P['fur'], ('M-116 -302C-142 -270 -148 -230 -136 -196', P['furL'], 12), ('M-98 -314C-92 -270 -104 -250 -96 -240L-80 -300Z', P['furD']))
        part(ARMR, P['fur'], ('M96 -304C124 -250 122 -196 70 -176L40 -170H150V-314Z', P['furD']), ('M66 -290C62 -262 70 -240 56 -222', P['furL'], 9))
        s.path('M-76 -258l-14 8M-67 -245l-15 8M-66 -230l-13 6M4 -254l16 6M-5 -242l17 7M-6 -227l14 6', stroke=P['paw'], sw=12)
        s.path('M-92 -308C-50 -290 30 -290 72 -312C44 -268 -62 -266 -92 -308Z', P['furD'], opacity=.75)
        part(HEAD, P['fur'],
             ('M-70 -566C-46 -500 -50 -450 -44 -406H-10C-2 -450 0 -500 34 -566Z', P['head']), ('M66 -566C112 -500 98 -460 112 -444C150 -420 164 -360 60 -300H220V-566Z', P['furD']),
             ('M-212 -346C-198 -392 -146 -418 -98 -398C-60 -380 -40 -402 -26 -402C-10 -402 10 -384 44 -398C104 -420 152 -398 168 -344C150 -288 -190 -278 -212 -346Z', P['cream']),
             ('M92 -406C156 -404 184 -350 60 -302H200V-420Z', P['creamS']), ('M-100 -302C-60 -316 30 -314 76 -306V-280H-100Z', P['creamS']),
             ('M-50 -458C-62 -500 -112 -516 -146 -494L-142 -470C-116 -482 -86 -478 -66 -446Z', P['cream']), ('M0 -458C14 -504 66 -520 106 -496L112 -468C82 -484 38 -480 16 -446Z', P['cream']),
             ('M-60 -414C-92 -396 -140 -414 -168 -446L-150 -458C-122 -430 -84 -426 -56 -430Z', P['cream']), ('M10 -414C44 -396 100 -412 136 -446L114 -460C84 -430 38 -426 6 -430Z', P['cream']),
             ('M-108 -462C-122 -470 -136 -476 -152 -480V-452C-136 -450 -120 -446 -108 -438Z', P['dark']), ('M60 -462C76 -472 96 -480 118 -484L122 -454C100 -452 80 -446 62 -438Z', P['dark']),
             ('M-70 -432C-60 -428 -52 -422 -46 -414L-58 -412Z', P['dark']), ('M20 -432C10 -428 0 -422 -6 -414L6 -412Z', P['dark']))
        for cx, r in ((-88, 25), (40, 26)):
            s.ellipse(cx, -449, r + 5, r + 9, P['cream'])
            if stone: s.ellipse(cx, -449, r, r + 5, '#8a617c'); s.path(f'M{cx-r+3} -452a{r-3} {r+2} 0 0 1 {2*r-6} 0a{r} {n1(r*.9)} 0 0 0 {-2*r+6} 0z', '#6f4a6a'); s.path(f'M{cx-15} -462l14 -8l5 12l-12 7z', P['furL'])
            else: s.ellipse(cx, -449, r, r + 5, NIGHT); s.circle(cx - 8, -460, 8.5, '#ffffff'); s.circle(cx + 8, -438, 4.5, '#ffffff', opacity=.8)
        s.path('M-46 -414C-36 -423 -18 -423 -8 -414C-6 -400 -18 -391 -27 -389C-36 -391 -48 -400 -46 -414Z', P['nose']); s.path('M-37 -412q6 -4 12 -3', stroke=lighten(P['nose'], .6), sw=5)
        s.path('M-39 -368h24v18a8 8 0 0 1 -8 8h-8a8 8 0 0 1 -8 -8z', P['tooth']); s.path('M-27 -366v22', stroke=P['line'], sw=3)
        s.path('M-27 -390V-376M-72 -380Q-48 -354 -27 -370Q-6 -354 18 -380', stroke=P['line'], sw=6.5); s.path('M-188 -376C-180 -408 -154 -424 -134 -426', stroke=P['furL'], sw=10)
        if stone:                                                               # marks of the toothed chisel, and the cheek that is still rough
            d = ''
            for X, Y, nx, ny in ((-24, -536, 3, 3), (96, -128, 4, 3), (110, -66, 3, 2), (-148, -190, 1, 5), (86, -262, 1, 3), (-118, -60, 1, 2)):
                for i in range(nx):
                    for j in range(ny): d += f'M{X+i*21+(j%2)*7} {Y+j*19}l12 -9'
            s.path(d, stroke='#dcb7a4', sw=4)
            s.path('M-39 -368h24v18a8 8 0 0 1 -8 8h-8a8 8 0 0 1 -8 -8z', stroke=P['line'], sw=3.5)
            s.path(''.join(ball(a, b, 3.4) for a, b in ((-104, -376), (-122, -358), (-100, -350), (50, -376), (68, -358), (46, -350))), '#cfa59c')
            s.path('M-204 -384L-220 -362L-214 -334L-196 -314L-170 -308L-160 -330L-176 -352L-178 -376Z', '#f3d8ba'); s.path('M-204 -384L-220 -362L-198 -356L-178 -376Z', '#fff7e8'); s.path('M-214 -334L-196 -314L-170 -308L-184 -330Z', '#c79c9f'); s.path('M-198 -356L-184 -330L-160 -330L-176 -352Z', '#e2bfae')
def block(x, y, k, seed=5):
    """the quarry block behind and under the stone chipmunk; the tail is only drawn on it in red chalk"""
    q = random.Random(seed); F, L, S, D = '#e5bfa3', '#fff1d8', '#ad8093', '#cc9c96'
    with s.at(x, y, k):
        s.path(pg((84, -606), (128, -601), (142, -613), (306, -608), (324, -590), (358, -612), (344, -634), (120, -632)), L); s.path(pg((324, -590), (358, -612), (358, -30), (324, -6)), S); s.path(pg((312, 4), (358, -26), (358, 46), (312, 76)), S)
        s.path(pg((-204, 0), (-172, -20), (358, -26), (312, 6)), '#fdeed6'); s.path(pg((84, -606), (128, -601), (142, -613), (306, -608), (324, -590), (324, -8), (84, -8)), F); s.path(pg((84, -14), (324, -14), (324, -8), (84, -8)), D)
        s.path(pg((-204, 0), (312, 4), (312, 76), (-196, 78), (-210, 50), (-198, 28)), F); s.path(pg((-204, 0), (312, 4), (312, 13), (-202, 10)), L); s.path(pg((-198, 58), (312, 56), (312, 76), (-196, 78)), D)
        a = b = ''
        for i in range(5): X = 194 + i * 26; a += f'M{X} -606v{150-i*13}'; b += f'M{X-4.5} -604v{144-i*13}'
        for i in range(12): X = -176 + i * 42; a += f'M{X} 12v{q.randint(26,42)}'; b += f'M{X-4} 12v{q.randint(24,38)}'
        s.path(a, stroke=D, sw=12, cap='butt'); s.path(b, stroke=L, sw=3.5, cap='butt')
        s.path('M336 -590v132M348 -598v116', stroke='#a3788c', sw=6, cap='butt'); s.path('M330 -350l20 -13M332 -308l18 -12M329 -268l21 -14M332 -226l18 -12M330 -186l20 -13M332 -120l18 -12M330 -80l20 -13', stroke='#cba6b0', sw=5)
        s.path(''.join(f'M{n1(X)} {n1(Y)}l13 -9' for Y in range(-430, -10, 26) for X in [214 + q.random() * 8 + z * 24 for z in range(4)] if q.random() < .72), stroke=D, sw=5)
        s.path('M100 -560C150 -540 134 -470 150 -440C200 -430 220 -380 206 -330C196 -300 170 -290 150 -286C210 -240 236 -120 226 -40C222 -10 200 4 170 4H84V-560Z', '#c99da0')
        s.path('M214 -44C262 -62 288 -120 282 -190C276 -256 244 -300 250 -360C254 -398 280 -418 292 -440C262 -446 226 -424 214 -384C206 -352 214 -318 226 -286', stroke='#cf2f4a', sw=7); s.path('M236 -84C258 -116 262 -160 256 -204C248 -262 224 -308 232 -364', stroke='#cf2f4a', sw=5, dash='2 15')
SX, SY, SK = 1003, 2010, 1.08
s.path(ball(SX + 130, 2112, 300, 20), '#a86f86', opacity=.45)
for x in (SX - 190, SX - 20, SX + 200): s.path(rc(x, 2086, 82, 30), '#a5602f'); s.path(rc(x, 2086, 82, 8), '#7a4326'); s.path(rc(x + 66, 2086, 16, 30), '#7a4326')
block(SX, SY, SK); chipmunk(STONE, SX, SY, SK, stone=True)

# ------------------------------------------------------------------ the model on her stump
MX = 1546
s.path(ball(MX + 26, 2104, 128, 15), '#a86f86', opacity=.45)
s.path(f'M{MX-88} 2012C{MX-86} 2060 {MX-94} 2086 {MX-122} 2104C{MX-84} 2100 {MX-70} 2100 {MX-52} 2110C{MX-20} 2098 {MX+10} 2100 {MX+34} 2112C{MX+58} 2098 {MX+90} 2100 {MX+122} 2104C{MX+96} 2088 {MX+86} 2060 {MX+88} 2012z', '#8a5236')
s.path(f'M{MX+30} 2016C{MX+34} 2060 {MX+26} 2090 {MX+34} 2112C{MX+58} 2098 {MX+90} 2100 {MX+122} 2104C{MX+96} 2088 {MX+86} 2060 {MX+88} 2012z', '#5f3230'); s.path(f'M{MX-66} 2030q4 28 -6 56M{MX-38} 2034q6 26 0 60M{MX-6} 2036q4 24 -2 54M{MX+52} 2034q-2 26 6 54', stroke='#4d2630', sw=6)
s.ellipse(MX, 2012, 88, 17, '#eebf86'); s.path(ball(MX, 2012, 66, 12), 'none', '#c98a4e', 3.5); s.path(ball(MX, 2012, 40, 7), 'none', '#c98a4e', 3.5); s.path(f'M{MX-88} 2014C{MX-84} 2034 {MX-60} 2030 {MX-54} 2042C{MX-44} 2030 {MX-30} 2036 {MX-22} 2030C{MX-50} 2030 {MX-74} 2024 {MX-88} 2010z', '#7cc25c')
s.path(ball(MX + 14, 2013, 62, 9), '#a5602f', opacity=.5)
chipmunk(LIVE, MX - 6, 2014, .385)

# ------------------------------------------------------------------ Chip, the stone carver, on a wooden trestle
CZ = 290; CX = 446; CK = CZ / 200; PY = 1902; CY = PY - 165 * CK      # PY = top of the plank
HL, HR = (CX - 1.03 * CZ, CY - .30 * CZ), (CX + .90 * CZ, CY - .04 * CZ); TIP = (SX - 214 * SK, SY - 350 * SK)
s.path(ball(470, 2098, 262, 16), '#a86f86', opacity=.45)
WL, WM, WD = '#f2bd74', '#cf8a48', '#8f4f33'
def sawhorse(cx):
    for o, c, e in ((16, WD, '#6f3a2e'), (0, WM, WD)):
        for sg in (-1, 1): s.path(pg((cx + o + sg * 6, PY + 24), (cx + o + sg * 24, PY + 24), (cx + o + sg * 62, 2098 - o * .6), (cx + o + sg * 42, 2098 - o * .6)), c); s.path(pg((cx + o + sg * 18, PY + 24), (cx + o + sg * 24, PY + 24), (cx + o + sg * 62, 2098 - o * .6), (cx + o + sg * 55, 2098 - o * .6)), e)
    s.path(pg((cx - 42, 2022), (cx + 42, 2022), (cx + 46, 2038), (cx - 46, 2038)), WL); s.path(pg((cx - 45, 2034), (cx + 45, 2034), (cx + 46, 2040), (cx - 46, 2040)), WD); s.circle(cx - 32, 2030, 3, WD); s.circle(cx + 32, 2030, 3, WD)
# a tool box under the plank
with s.at(462, 2100):
    for x, w, h, c, e in ((-44, 11, 74, '#c7d2f0', '#8593c6'), (-26, 13, 92, WL, WD), (-6, 9, 66, '#c7d2f0', '#8593c6'), (12, 13, 84, '#e0264d', '#8c1238'), (32, 10, 72, '#c7d2f0', '#8593c6')): s.path(rc(x, -34 - h * .86, w, h), c); s.path(rc(x + w * .6, -34 - h * .86, w * .4, h), e)
    s.path(pg((-74, -60), (-60, -106), (-46, -60)) + pg((46, -60), (60, -106), (74, -60)), '#14806f'); s.path('M-60 -96H60', stroke=WM, sw=11); s.path('M-60 -99H60', stroke=WL, sw=3.5)
    s.path(pg((-78, -62), (78, -62), (70, 0), (-70, 0)), '#1fbf9c'); s.path(pg((-78, -62), (78, -62), (77, -54), (-77, -54)), '#7fe6c8'); s.path(pg((44, -62), (78, -62), (70, 0), (40, 0)), '#14806f'); s.circle(-60, -42, 4, '#fff4df'); s.circle(62, -42, 4, '#fff4df'); s.path('M-50 -24H34', stroke='#14806f', sw=4)
sawhorse(292); sawhorse(640)
s.path(rc(222, PY, 500, 25), WM); s.path(rc(222, PY, 500, 7), WL); s.path(rc(222, PY + 19, 500, 6), WD); s.path(rc(706, PY, 16, 25), WD); s.path(f'M250 {PY+13}h90M372 {PY+12}q40 5 84 0M500 {PY+14}h70M600 {PY+12}h80', stroke='#a8653a', sw=3)
s.path(ball(CX + 12, PY + 3, 118, 7), '#5a2a3a', opacity=.35)
def carver(X, Y, Z):
    k = Z / 200; s.chip(X, Y, Z, mood='joy', color=BLUE, shoes='#8a4a2c', hat='hardhat', arms=False, shadow=False, look=(6, -2))
    with s.at(X, Y, k):
        for sx in (-1, 1):                                                       # boots
            with s.at(sx * 43, 0, 1, 0, sx < 0): s.path('M-22 128H18C22 140 44 140 46 158V160H-24V136Z', '#f2a63a'); s.path('M4 128H18C22 140 44 140 46 158V160H10C16 146 8 136 4 128Z', '#cf7a26'); s.path(rc(-25, 157, 73, 9), '#5d2f2b')
        T = 'M-103 80H103C106 96 98 112 90 146H8L0 118L-8 146H-90C-98 112 -106 96 -103 80Z'   # candy striped trousers
        s.path(T, CREAM); s.raw(f'<g clip-path="{within(T)}">'); d = ''
        for i in range(-9, 10, 2):
            f = lambda v: v * .90 + (4 if v > 0 else -4); a, b = (i - .5) * 11.6, (i + .5) * 11.6; d += pg((a, 66), (b, 66), (f(b), 150), (f(a), 150))
        s.path(d, CRIM); s.path('M62 66H110V150H66C76 120 74 92 62 66ZM-30 150C-20 132 -12 122 0 116L-8 150Z', '#5a1440', opacity=.22); s.raw('</g>'); s.path('M0 106V118', stroke='#dcc3bb', sw=2.4)
        s.path('M-104 66C-60 76 60 76 104 66V82C60 92 -60 92 -104 82Z', CRIM); s.path('M58 73C74 72 90 70 104 66V82C90 86 78 88 64 89C68 84 66 78 58 73Z', CRIM_D); s.path('M-4 84C-16 96 -20 102 -18 114M4 84C16 96 18 100 15 110', stroke='#ffffff', sw=5); s.path('M0 82C-10 72 -22 76 -20 84S-6 90 0 82C10 72 22 76 20 84S6 90 0 82', stroke='#ffffff', sw=4.5)
        for q, c, e in ((-112, '#dfe6f7', -20), (-98, '#f2bd74', -30), (-84, '#dfe6f7', -16), (-71, '#ff8a9a', -24)): s.path(rc(q, 86 + e, 9, 34), c); s.path(rc(q + 5.5, 86 + e, 3.5, 34), darken(c, .28))
        s.path('M-118 82H-58V120C-58 130 -64 134 -72 134H-104C-112 134 -118 130 -118 120Z', '#8f4f2c'); s.path('M-118 92H-58V120C-58 130 -64 134 -72 134H-104C-112 134 -118 130 -118 120Z', '#c67a3e'); s.path('M-72 92H-58V120C-58 130 -64 134 -72 134H-80C-73 124 -71 108 -72 92Z', '#9c5a2e'); s.path('M-89 94V132', stroke='#8f4f2c', sw=4); s.path('M-112 98H-64', stroke='#ffe0a8', sw=3, dash='5 4', cap='butt'); s.path('M-112 104V120C-112 126 -108 128 -103 128H-95', stroke='#ffe0a8', sw=2.6, dash='5 4', cap='butt')
        s.path('M-73 -119C-54 -128 54 -128 73 -119', stroke='#4a2a3a', sw=11)          # goggles pushed up on the hard hat
        for cx in (-27, 27): s.circle(cx, -126, 25, '#7a4326'); s.circle(cx, -126, 20, '#fff0c4'); s.circle(cx, -126, 16, '#3bd0c4'); s.path(f'M{cx-12} -130a13 13 0 0 1 11 -9l-6 24a13 13 0 0 1 -5 -15z', '#d6fff6')
        s.path('M-4 -130q4 -4 8 0', stroke='#7a4326', sw=7); s.path(ball(-30, 40, 6, 4) + ball(-20, 46, 4, 3) + ball(34, -52, 5, 3.5), '#fff4df')                       # stone dust
def mallet(x, y, rot, k=1):
    with s.at(x, y, k, rot):
        s.path(rc(-8, -96, 16, 150), WM); s.path(rc(2, -96, 6, 150), WD); s.path(rc(-8, 46, 16, 9), '#6f3a2e')
        s.path('M-66 -168C-60 -174 60 -174 66 -168V-92C60 -86 -60 -86 -66 -92Z', '#e9ab5f'); s.path('M-66 -114C-20 -104 40 -106 66 -122V-92C60 -86 -60 -86 -66 -92Z', '#b9713a'); s.path('M-54 -160H40', stroke='#ffd699', sw=7)
        s.path('M-30 -172V-88M34 -172V-88', stroke='#8f8bb8', sw=11, cap='butt'); s.path('M-33 -172V-88M31 -172V-88', stroke='#cfd0ee', sw=4, cap='butt'); s.path(ball(-66, -130, 9, 38), '#ffd699'); s.path(ball(66, -130, 9, 38), WM)
def chisel(x, y, rot, L):
    """x, y = the cutting edge; the butt lies at distance L in direction rot"""
    with s.at(x, y, 1, rot): s.path(f'M0 -4L36 -11H{L-14}V11H36L0 4Z', '#d6def7'); s.path(f'M0 0L36 1H{L-14}V11H36L0 4Z', '#7f8ec4'); s.path(rc(L - 16, -16, 18, 32), '#eef2ff'); s.path(rc(L - 16, 2, 18, 14), '#98a5d6'); s.path(f'M42 -6H{L-26}', stroke='#ffffff', sw=4)
carver(CX, CY, CZ)
CA = math.degrees(math.atan2(HR[1] - TIP[1], HR[0] - TIP[0])); chisel(*TIP, CA, 184)
s.arm(CX - .46 * CZ, CY + .07 * CZ, CX - .74 * CZ, CY + .22 * CZ, *HL, CZ, BLUE); s.arm(CX + .46 * CZ, CY + .12 * CZ, CX + .70 * CZ, CY + .24 * CZ, *HR, CZ, BLUE)
mallet(*HL, -34, .95); s.glove(*HL, CZ); s.glove(*HR, CZ)

# ------------------------------------------------------------------ stone chips and dust
def chips(pts, seed):
    q = random.Random(seed); A = B = ''
    for x, y, z in pts:
        a0 = q.uniform(0, 6.28); P = [(x + math.cos(a0 + i * 1.38) * z * q.uniform(.7, 1.15), y + math.sin(a0 + i * 1.38) * z * q.uniform(.6, 1)) for i in range(5)]; A += pg(*P); B += pg(P[0], P[1], (x + z * .1, y + z * .1), P[4]) if math.sin(a0) > 0 else pg(P[2], P[3], (x + z * .1, y + z * .1), P[1])
    s.path(A, '#fff6e6'); s.path(B, '#c99aa0')
TX_, TY_ = TIP
def spike(a, r1, r2, w): a = math.radians(a); c, q = math.cos(a), math.sin(a); return pg((TX_ + c * r1 - q * w, TY_ + q * r1 + c * w), (TX_ + c * r2, TY_ + q * r2), (TX_ + c * r1 + q * w, TY_ + q * r1 - c * w))
s.path(''.join(spike(*v) for v in ((-104, 36, 76, 5.5), (-128, 34, 66, 5), (-150, 36, 62, 4.5), (128, 44, 78, 5), (106, 50, 88, 5.5))), '#ffffff')
chips([(TX_ + a, TY_ + b, z) for a, b, z in ((-66, -62, 9), (-34, -86, 7), (-92, -44, 6), (-34, 98, 12), (-70, 78, 8), (-6, 122, 9), (-58, 126, 7), (-88, 108, 6), (-24, 160, 8), (-50, 190, 10), (6, 182, 6), (-78, 160, 6))], 7)
q = random.Random(12)
s.path(ball(742, 2108, 74, 11), '#fff6e6', opacity=.8); chips([(q.gauss(744, 34), 2106 - abs(q.gauss(0, 9)), q.uniform(6, 15)) for _ in range(30)] + [(q.uniform(180, 1420), q.uniform(2076, 2122), q.uniform(4, 9)) for _ in range(22)] + [(q.uniform(1400, 1450), q.uniform(2084, 2116), q.uniform(5, 11)) for _ in range(6)], 8)

# ------------------------------------------------------------------ a red bat wakes up under the plank
with s.at(568, PY + 25, .86, 180):
    s.path('M-7 2v-12M7 2v-12', stroke='#4a2030', sw=5); s.path('M-24 -18C-32 -48 -22 -76 0 -80C22 -76 32 -48 24 -18C16 -2 -16 -2 -24 -18Z', '#d5602f'); s.path('M-10 -26C-4 -44 4 -44 10 -26C6 -12 -6 -12 -10 -26Z', '#f7a765')
    s.path('M-20 -76C-42 -62 -40 -26 -18 -4C-14 -20 -4 -40 -2 -64Z', '#6b2a3c'); s.path('M20 -76C42 -62 40 -26 18 -4C14 -20 4 -40 2 -64Z', '#4d1d34'); s.path('M-20 -74C-32 -52 -30 -28 -19 -8M-13 -70C-20 -50 -20 -34 -15 -18', stroke='#9c4a52', sw=2.8)
    s.path('M-19 -92C-30 -112 -24 -122 -14 -122C-6 -120 -4 -110 -4 -102Z', '#b8482a'); s.path('M19 -92C30 -112 24 -122 14 -122C6 -120 4 -110 4 -102Z', '#8f3426'); s.circle(0, -90, 20, '#d5602f'); s.path('M4 -110A20 20 0 0 1 6 -71C16 -84 14 -100 4 -110Z', '#b04a28'); s.ellipse(0, -83, 11, 8, '#f7a765')
    for x in (-8, 8): s.circle(x, -93, 5.6, '#ffffff'); s.circle(x, -92, 3.8, NIGHT)
    s.path(ball(0, -86, 3, 2.2), '#4a2030'); s.path('M-6 -80Q0 -75 6 -80', stroke='#4a2030', sw=2.6); s.path(ball(-17, -72, 5) + ball(17, -72, 5), '#fff1d8')

# ------------------------------------------------------------------ people at the gates
def walker(x, y, k, top, legs, skin, hair, step=1, bag=None):
    with s.at(x, y, k, 0, step < 0):
        s.ellipse(3, 0, 15, 3.5, NIGHT, opacity=.22); s.path('M-2 -26L-9 -3M2 -26L9 -4', stroke=legs, sw=7.5); s.path('M-10 -1h-4M9 -2h5', stroke='#2b1b3f', sw=5)
        if bag: s.rect(-14, -48, 9, 19, bag, r=4)
        s.rect(-8, -51, 16, 27, top, r=7); s.path('M4 -46L12 -34L15 -30M-5 -46L-9 -34', stroke=darken(top, .16), sw=5); s.circle(15.5, -29, 2.6, skin); s.circle(0, -59, 7.6, skin); s.path('M-8 -58C-10 -70 8 -72 8.5 -61C4 -64 -2 -64 -3.5 -60L-4 -55Z', hair)
walker(228, 1490, .92, '#ffd23f', '#3a4fc0', SKIN[1], '#8a3b2a', 1, '#e0264d'); walker(252, 1493, .92, '#1fbf9c', '#4b2458', SKIN[3], '#241433', 1); walker(626, 1484, .86, '#e0264d', '#4b2458', SKIN[4], '#241433', -1, '#2a9df4'); walker(712, 1500, .96, '#7a5cf0', '#f3dbc0', SKIN[0], '#241433', -1)

# ------------------------------------------------------------------ woodland flowers in the corners
BELL = symbol(pth('M-4 0C-6 10 -6 14 -6 17C-10 20 -13 24 -14 30Q-7 25 0 31Q7 25 14 30C13 24 10 20 6 17C6 14 6 10 4 0Z', '#5b7ff7') + pth('M-4 0C-6 10 -6 14 -6 17C-10 20 -13 24 -14 30Q-9 26 -4 28C-3 18 -2 8 0 0Z', '#b4c8ff') + pth('M-5 -3h10l-1 6h-8z', '#2f9a6a'))
BUD = symbol(pth('M-4 0C-8 8 -7 17 0 21C7 17 8 8 4 0Z', '#ff86bb') + pth('M-4 0C-8 8 -7 17 0 21C-3 14 -3 6 0 0Z', '#ffc4de') + pth('M-5 -3h10l-1 6h-8z', '#2f9a6a'))
def broad(x, y, l, a, w, c, d):
    """a broad leaf with a darker half"""
    X, Y = x + math.cos(a) * l, y + math.sin(a) * l; nx, ny = -math.sin(a) * w, math.cos(a) * w; p = lambda t, sg: (x + (X - x) * t + nx * sg, y + (Y - y) * t + ny * sg); A, B, C, D = p(.28, 1), p(.72, .9), p(.72, -.9), p(.28, -1)
    f = lambda q: ' '.join(n1(v) for v in q); return pth(f'M{n1(x)} {n1(y)}C{f(A)} {f(B)} {n1(X)} {n1(Y)}C{f(C)} {f(D)} {n1(x)} {n1(y)}z', c) + pth(f'M{n1(x)} {n1(y)}C{f(A)} {f(B)} {n1(X)} {n1(Y)}z', d) + f'<path d="M{n1(x)} {n1(y)}L{n1(x+(X-x)*.86)} {n1(y+(Y-y)*.86)}" stroke="{lighten(c, .3)}" stroke-width="3" stroke-linecap="round"/>'
def u_(i, x, y, k, rot): return f'<use href="#{i}" transform="translate({x} {y}) rotate({rot}) scale({k})"/>'
BLUEB = symbol(broad(0, 0, 96, -2.55, 30, '#37a36a', '#1f8060') + broad(2, -6, 92, -.62, 30, '#4fb869', '#2c9063') + '<path d="M0 0C2 -50 4 -100 26 -140C36 -158 54 -166 74 -160" fill="none" stroke="#2c9063" stroke-width="6" stroke-linecap="round"/>' + broad(5, -70, 60, -2.3, 20, '#4fb869', '#2c9063') +
    u_(BELL, 22, -130, 1.25, 26) + u_(BELL, 34, -146, 1.3, 8) + u_(BUD, 78, -160, 1.1, -30) + u_(BELL, 50, -156, 1.35, -4) + u_(BUD, 88, -154, .9, -48) + u_(BELL, 66, -158, 1.2, -20) + u_(BUD, 16, -116, 1.0, 40))
def fern(seed=1):
    a, b = '', ''; P = spline([(0, 0), (4, -60), (26, -120), (70, -166), (118, -176)], 20)
    for i, (x, y) in enumerate(P[1:-1], 1):
        dx, dy = P[i + 1][0] - P[i - 1][0], P[i + 1][1] - P[i - 1][1]; g = math.atan2(dy, dx); l = 54 * math.sin(min(1, i / 6) * 1.57) * (1 - i / 21) ** .8 + 5; a += leaf(x, y, l, g - 1.05, .26); b += leaf(x, y, l, g + 1.05, .26)
    return symbol(pth(b, '#1d7a66') + pth(a, '#5cc06c') + f'<path d="{sm(P[::3])}" fill="none" stroke="#1d7a66" stroke-width="5" stroke-linecap="round"/>')
FERN = fern()
TRIL = symbol('<path d="M0 0C2 -20 0 -40 0 -58" fill="none" stroke="#2c9063" stroke-width="6" stroke-linecap="round"/>' + broad(0, -56, 66, 2.75, 28, '#37a36a', '#1f8060') + broad(0, -56, 66, .40, 28, '#4fb869', '#2c9063') + broad(0, -56, 52, -1.6, 24, '#37a36a', '#1f8060') +
    ''.join(broad(0, -72, 44, a, 21, '#ffffff', '#ffd6e4').replace('stroke="#ffffff"', 'stroke="#ffc2d8"') for a in (-2.62, -.52, 1.57)) + pth(ball(0, -72, 7), '#ffc93c') + pth(ball(2, -70, 4), '#e8902a'))
for x, y, k, r_, f in ((40, 2086, 1.15, -14, False), (196, 2110, .82, 12, False), (-8, 2130, 1.1, 18, False)): use(FERN, x, y, k, r_, f)
for x, y, k, r_, f in ((74, 2150, 1.18, -6, False), (18, 2196, 1.2, -10, False), (150, 2204, 1.12, 8, False), (232, 2212, .86, 12, False)): use(BLUEB, x, y, k, r_, f)
for x, y, k, r_, f in ((1652, 2176, .92, -4, False), (1700, 2200, .9, -30, False), (1420, 2212, .62, -24, False)): use(FERN, x, y, k, r_, f)
for x, y, k in ((1668, 2196, 1.12), (1580, 2208, .98), (1494, 2214, .84)): use(TRIL, x, y, k)
s.save('/home/user/sky-book/art/open-indiana.svg')
