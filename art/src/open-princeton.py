import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('princeton')
s = Scene('open-princeton', u.palette, w=1700, h=2200, title=f"{u.name} under its GPU sky".replace('\n', ' '),
          desc='Sunset over Princeton. Golden light pours through the great arch of Blair Hall, a gray stone gatehouse with four battlemented turrets and a clock. On its steps Chip, in a straw hat and a red bow tie, sings with a choir of six black squirrels, while a seventh runs in late. The white cupola of Nassau Hall, red ivy, a tall elm and banks of marigolds frame them.')

# ------------------------------------------------------------------ sky: embers above, marigold light at the horizon
def ramp(keys, y):
    for (a, p), (b, q_) in zip(keys, keys[1:]):
        if a <= y <= b: return mix(p, q_, (y - a) / (b - a))
    return keys[-1][1]
SKYK = [(0, '#260b35'), (300, '#400f30'), (600, '#601824'), (850, '#7a2412'), (980, '#8c2f0d'), (1050, '#cc5c0e'), (1120, '#f08212'), (1200, '#ffa524'), (1300, '#ffc84e'), (2200, '#ffe6a8')]
# top edge of everything drawn below, measured from the landscape, with room for the full width of a star
SKY = [(0, 1000), (221, 1000), (222, 958), (326, 958), (327, 1006), (595, 1006), (596, 900), (784, 900), (785, 1012), (1075, 1012), (1076, 900), (1264, 900), (1265, 952), (1396, 952), (1397, 1000), (1545, 1000), (1700, 988)]
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=[ramp(SKYK, y) for y in range(0, 2201, 50)])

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
def pth(d, c): return f'<path d="{d}" fill="{c}"/>'
def u3(i, x, y, k, rot=0): return f'<use href="#{i}" transform="translate({x:.0f} {y:.0f})' + (f' rotate({rot:.0f})' if rot else '') + f' scale({k:.2f})"/>'
def spline(p, n):
    """n points along a smooth curve through p"""
    out = []; m = len(p) - 1
    for j in range(n):
        t_ = j / (n - 1) * m; i = min(int(t_), m - 1); t_ -= i; a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, m)]
        out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t_ + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t_ * t_ + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t_ ** 3) for k in range(len(b))))
    return out
def symbol(svg): i = s._id('s'); s.defs.append(f'<g id="{i}">{svg}</g>'); return i
def use(i, x, y, k=1, rot=0, flip=False): return f'<use href="#{i}" transform="translate({n1(x)} {n1(y)})' + (f' rotate({n1(rot)})' if rot else '') + f' scale({-k if flip else k:.3g} {k:.3g})"/>'
class Pile:
    """collects many small shapes per colour, so that a wall of windows is a handful of paths"""
    def __init__(self): self.o = []; self.d = {}
    def add(self, col, d):
        if col not in self.d: self.o.append(col); self.d[col] = ''
        self.d[col] += d
    def flush(self):
        for c in self.o: s.path(self.d[c], c)
        self.__init__()

# ------------------------------------------------------------------ a giant marigold of light opens behind the tower (tone on tone, under the stars)
TX = 930                       # middle of the arch
def bloom(cx, cy, r, n, ph=0, lift=1.2):
    d = ''
    for k in range(n):
        a, b = 2 * math.pi * (k + ph) / n, 2 * math.pi * (k + 1 + ph) / n
        p = [(cx + math.cos(t) * q, cy + math.sin(t) * q) for t, q in ((a, r), (a + (b - a) * .1, r * lift), (b - (b - a) * .1, r * lift), (b, r))]
        d += (f'M{n1(p[0][0])} {n1(p[0][1])}' if not k else '') + f'C{n1(p[1][0])} {n1(p[1][1])} {n1(p[2][0])} {n1(p[2][1])} {n1(p[3][0])} {n1(p[3][1])}'
    return d + 'z'
s.out.insert(1, ''.join(f'<path d="{bloom(TX, 1440, r, n, ph)}" fill="{c}" opacity="{o}"/>' for r, n, ph, c, o in
    ((1190, 26, 0, '#ff7a1a', .07), (950, 24, .5, '#ff7a1a', .08), (740, 22, 0, '#ff7a1a', .09), (560, 20, .5, '#ff8a1a', .10), (400, 18, 0, '#ffa52e', .16), (300, 16, .5, '#ffd060', .30))))

# ------------------------------------------------------------------ far layers
CREAM, CREAM_S, CREAM_D = '#fff4e0', '#e3c6cf', '#a98bb0'
def bars(col, L, op=1):
    s.raw(f'<g fill="{col}" opacity="{op}">' + ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}"/>' for x, y, w, h in L) + '</g>')
bars('#ffc25a', ((-40, 1088, 170, 15), (-10, 1110, 236, 14), (392, 1070, 190, 14), (452, 1092, 230, 16), (1296, 1078, 180, 14), (1330, 1100, 240, 15)), .75)
def ridge(y, col, seed, amp=26, r0=16, r1=34, x0=-30, x1=1740, step=26):
    r = random.Random(seed); d = f'M{x0} {y+260}V{y}'; x = x0
    while x < x1:
        w = r.uniform(r0, r1) * 1.5; yy = y + math.sin(x * .006 + seed) * amp + r.uniform(-7, 7); d += f'L{n1(x)} {n1(yy)}a{n1(w*.56)} {n1(w*.52)} 0 0 1 {n1(w)} 0'; x += w
    s.path(d + f'V{y+260}z', col)
ridge(1196, '#f0792a', 3); ridge(1226, '#dc5434', 7, amp=20, r0=18, r1=38)

# --- Nassau Hall: long roof, pediment, white cupola with a clock
def nassau(cx, y):
    """cx = middle of the cupola, y = ridge of the roof"""
    W = '#d8a679'; WS = '#a3727c'; RF, RL, RD = '#8a6496', '#a583b0', '#5c3f74'
    s.path(rc(cx - 262, y + 46, 524, 150), W); s.path(rc(cx + 210, y + 46, 52, 150), WS)
    s.path(pg((cx - 282, y + 48), (cx - 226, y), (cx + 226, y), (cx + 282, y + 48)), RF); s.path(pg((cx + 180, y), (cx + 226, y), (cx + 282, y + 48), (cx + 214, y + 48)), RD)
    s.path(rc(cx - 226, y - 2, 452, 6), RL)
    for x in (-196, -122, 122, 190):                       # chimneys
        s.path(rc(cx + x - 13, y - 34, 26, 52), '#c2563f'); s.path(rc(cx + x + 4, y - 34, 9, 52), '#8d3444'); s.path(rc(cx + x - 17, y - 40, 34, 9), CREAM)
    s.path(rc(cx - 288, y + 44, 576, 9), CREAM); s.path(rc(cx - 284, y + 53, 568, 5), WS)
    P = Pile()
    for k in range(-5, 6):
        if abs(k) < 2: continue
        x = cx + k * 47; P.add(CREAM, rc(x - 13, y + 70, 26, 44)); P.add('#ffd866' if k % 3 else '#4d2c62', rc(x - 9, y + 74, 8, 36) + rc(x + 1, y + 74, 8, 36))
    P.flush()
    # pediment
    s.path(rc(cx - 74, y + 46, 148, 150), lighten(W, .16)); s.path(pg((cx - 90, y + 52), (cx, y - 6), (cx + 90, y + 52)), CREAM); s.path(pg((cx - 66, y + 44), (cx, y + 4), (cx + 66, y + 44)), W); s.path(pg((cx + 2, y + 5), (cx + 66, y + 44), (cx + 12, y + 44)), WS)
    s.circle(cx, y + 30, 10, CREAM); s.circle(cx, y + 30, 6.5, '#4d2c62')
    for x in (-48, 0, 48): s.path(rc(cx + x - 13, y + 70, 26, 44), CREAM); s.path(rc(cx + x - 9, y + 74, 8, 36) + rc(cx + x + 1, y + 74, 8, 36), '#ffd866')
    # cupola: clock box, arcade, bell shaped copper roof, vane
    def tri(x, w, y0, h, a=CREAM, b=CREAM_S, c=CREAM_D):   # three visible sides of an octagon
        s.path(rc(x - w / 2, y0, w, h), a); s.path(rc(x + w * .2, y0, w * .3, h), b); s.path(rc(x + w * .4, y0, w * .1, h), c)
    tri(cx, 96, y - 74, 86); s.path(rc(cx - 56, y - 82, 112, 9), CREAM); s.path(rc(cx - 52, y - 73, 104, 5), CREAM_D); s.path(rc(cx - 54, y + 4, 108, 8), CREAM_S)
    s.circle(cx - 4, y - 36, 27, '#c98f3a'); s.circle(cx - 4, y - 36, 23, '#2f1a4a');
    s.path(''.join(f'M{n1(cx-4+math.cos(math.radians(a))*15)} {n1(y-36+math.sin(math.radians(a))*15)}L{n1(cx-4+math.cos(math.radians(a))*20)} {n1(y-36+math.sin(math.radians(a))*20)}' for a in range(0, 360, 30)), stroke='#ffd866', sw=3)
    s.path(f'M{cx-4} {y-36}v-16M{cx-4} {y-36}l-6 10.4', stroke='#ffd866', sw=3.6)
    tri(cx, 72, y - 150, 70); s.path(rc(cx - 42, y - 158, 84, 9), CREAM); s.path(rc(cx - 39, y - 149, 78, 4), CREAM_D); s.path(rc(cx - 40, y - 88, 80, 9), CREAM)
    for x, w, c in ((-26, 9, '#ffd866'), (-6, 18, '#ffe9a0'), (21, 9, '#f0a63c')): s.path(f'M{cx+x-w/2} {y-90}V{y-126}a{w/2} {w*.7} 0 0 1 {w} 0V{y-90}z', c)
    s.path(f'M{cx-38} {y-158}C{cx-38} {y-184} {cx-12} {y-184} {cx-8} {y-208}h16C{cx+12} {y-184} {cx+38} {y-184} {cx+38} {y-158}z', '#2fb59a'); s.path(f'M{cx+2} {y-208}h6C{cx+12} {y-184} {cx+38} {y-184} {cx+38} {y-158}h-24C{cx+16} {y-180} {cx+2} {y-184} {cx+2} {y-208}z', '#147a7c')
    s.path(f'M{cx-28} {y-164}c2 -12 12 -16 17 -26', stroke='#9af0cf', sw=4)
    s.path(rc(cx - 2, y - 226, 4, 18), '#4a1c3c'); s.circle(cx, y - 211, 6.5, '#ffc83d'); s.path(pg((cx - 17, y - 228.5), (cx + 9, y - 228.5), (cx + 9, y - 236), (cx + 28, y - 226), (cx + 9, y - 216), (cx + 9, y - 223.5), (cx - 17, y - 223.5), (cx - 27, y - 216), (cx - 27, y - 236)), '#4a1c3c')
nassau(265, 1204)

# --- woods in fall color between the two halls
def clump(x0, x1, y, col, seed, r0=20, r1=34, hi=.32, fill=160):
    """a bank of round treetops with light scallops on the upper left"""
    r = random.Random(seed); d = f'M{x0} {y+fill}V{y}'; x = x0; L = ''; D = ''
    while x < x1:
        w = r.uniform(r0, r1) * 1.6; yy = y + r.uniform(-.35, .35) * r0; d += f'L{n1(x)} {n1(yy)}a{n1(w*.56)} {n1(w*.6)} 0 0 1 {n1(w)} 0'
        L += f'M{n1(x+w*.16)} {n1(yy-w*.18)}a{n1(w*.40)} {n1(w*.42)} 0 0 1 {n1(w*.34)} {n1(-w*.24)}'
        for _ in range(2): a, b = x + r.uniform(0, w), yy + r.uniform(6, fill * .5); q = r.uniform(7, 13); L += f'M{n1(a)} {n1(b)}a{n1(q)} {n1(q)} 0 0 1 {n1(q*1.3)} {n1(-q*.7)}'
        a, b = x + r.uniform(0, w), yy + r.uniform(12, fill * .55); q = r.uniform(8, 14); D += f'M{n1(a)} {n1(b)}a{n1(q)} {n1(q)} 0 0 1 {n1(-q*1.3)} {n1(q*.7)}'
        x += w * .92
    s.path(d + f'L{n1(x)} {y+fill}z', col); s.path(D, stroke=darken(col, .24), sw=5); s.path(L, stroke=lighten(col, hi), sw=5)
clump(-30, 100, 1300, '#e8492f', 21); clump(436, 660, 1262, '#c4303f', 4, 24, 40); clump(-40, 330, 1330, '#ff9a2b', 5, 18, 30); clump(300, 640, 1318, '#f2662e', 6, 20, 32)
clump(1300, 1740, 1240, '#c4303f', 14, 24, 40); clump(1290, 1720, 1300, '#ff9a2b', 9, 20, 32)

# ------------------------------------------------------------------ Blair Hall
B = 1660                                                    # floor of the arch
FL, FM, FD = '#f6e0cd', '#c3aebc', '#7f6599'                # stone: lit side, front, shaded side
QL, QM, QD = '#fff7e8', '#efe0da', '#a58db6'                # pale trim on the same three sides
ROOF, ROOF_L, ROOF_D = '#4468b4', '#86a8e2', '#30498c'
LIT, LIT2, LIT3, DARK = '#ffd45c', '#ffb834', '#ffeaa0', '#46306c'
SH = '#8d759f'                                              # shadow on front stone
wins = {k: '' for k in ('trim', 'lit', 'lit2', 'lit3', 'dark', 'bar')}
def light(x, y, w, h): return f'M{n1(x)} {n1(y+h)}V{n1(y+w*.62)}Q{n1(x)} {n1(y+w*.12)} {n1(x+w/2)} {n1(y)}Q{n1(x+w)} {n1(y+w*.12)} {n1(x+w)} {n1(y+w*.62)}V{n1(y+h)}z'
def window(cx, y, n, w, h, lit='1', hood=True):
    """n tall lights side by side in a pale stone frame; lit = pattern such as '120' (0 dark, 1..3 warm)"""
    g = 5; W = n * w + (n - 1) * g; x0 = cx - W / 2
    wins['trim'] += rc(x0 - 7, y - 7, W + 14, h + 13) + ''.join(rc(x0 - 14, y + 2 + k * h * .36, W + 28, h * .16) for k in range(3)) + rc(x0 - 11, y + h + 4, W + 22, 7)
    if hood: wins['trim'] += rc(x0 - 14, y - 15, W + 28, 6) + rc(x0 - 14, y - 15, 6, 15) + rc(x0 + W + 8, y - 15, 6, 15)
    for k in range(n):
        q = lit[k % len(lit)]; wins[{'0': 'dark', '1': 'lit', '2': 'lit2', '3': 'lit3'}[q]] += light(x0 + k * (w + g), y, w, h)
    wins['bar'] += rc(x0, y + h * .44, W, 3.6)
def flush_windows():
    for k, c in (('trim', QM), ('dark', DARK), ('lit', LIT), ('lit2', LIT2), ('lit3', LIT3), ('bar', '#d9c2c4')): s.path(wins[k], c); wins[k] = ''
def stones(x, y, w, h, n, seed, cols=('#d3c1cb', '#b29bb0', '#cdb6bd'), z=(16, 34)):
    r = random.Random(seed); d = {c: '' for c in cols}
    for _ in range(n): a = r.uniform(*z); X, Y = r.uniform(x, x + w - a), y + int(r.uniform(0, h - 10) / 11) * 11; d[r.choice(cols)] += rc(X, Y, a, 9)
    for c in cols: s.path(d[c], c)
def slates(x0, y0, x1, y1, seed, inset=0):
    """rows of slates on a roof"""
    r = random.Random(seed); L = D = ''; y = y0 + 14; k = 0
    while y < y1 - 6:
        f = (y - y0) / (y1 - y0); a, b = x0 + inset * (1 - f), x1 - inset * (1 - f); L += rc(a, y, b - a, 2)
        for _ in range(int((b - a) / 60)): X = r.uniform(a, b - 30); (Lz := rc(X, y - 12, r.uniform(14, 28), 12)); L, D = (L + Lz, D) if r.random() < .4 else (L, D + Lz)
        y += 14; k += 1
    s.path(D, mix(ROOF, ROOF_D, .55)); s.path(L, mix(ROOF, ROOF_L, .42))
def chimney(cx, y, base, n=3, w=19):
    """cluster of red brick flues"""
    x0 = cx - n * w / 2; R, RL, RD = '#cf5540', '#f08a62', '#8f2f49'
    for k in range(n):
        x = x0 + k * w; s.path(rc(x, y, w, base - y), R); s.path(rc(x + w * .62, y, w * .38, base - y), RD); s.path(rc(x + 2, y, 3.5, base - y), RL)
        s.path(''.join(f'M{n1(x)} {n1(y+24+j*15)}l{w} -9v5l{-w} 9z' for j in range(int((base - y - 40) / 15))), mix(R, RD, .5)); s.path(rc(x - 3, y - 7, w + 6, 8), RL if k == 0 else R); s.path(rc(x - 1, y - 14, w + 2, 8), '#f6b48a' if k < n - 1 else '#c97a68')
    s.path(rc(x0 - 6, base - 26, n * w + 12, 30), R); s.path(rc(x0 + n * w * .7, base - 26, n * w * .3 + 6, 30), RD); s.path(rc(x0 - 9, base - 30, n * w + 18, 7), QM)
def wing(x0, x1, eave, ridge_, seed, hipl=0, hipr=0):
    """three storey range: wall, stepped parapet, slate roof"""
    s.path(pg((x0, eave + 6), (x0 + hipl, ridge_), (x1 - hipr, ridge_), (x1, eave + 6)), ROOF); slates(x0, ridge_, x1, eave, seed); s.path(rc(x0 + hipl, ridge_ - 5, x1 - x0 - hipl - hipr, 8), ROOF_L)
    s.path(rc(x0, eave, x1 - x0, B + 30 - eave), FM); stones(x0, eave + 16, x1 - x0, B - eave - 20, int((x1 - x0) * .22), seed)
def parapet(x0, x1, y, up=13, step=44, gap=20):
    d = rc(x0, y, x1 - x0, 15); x = x0
    while x < x1: d += rc(x, y - up, min(step - gap, x1 - x), up + 1); x += step
    s.path(d, QM); s.path(rc(x0, y + 15, x1 - x0, 6), SH)
def gable(cx, w, apex, eave, seed):
    """small gable in the wall plane"""
    s.path(pg((cx - w / 2, eave + 22), (cx - w / 2, eave - 6), (cx, apex + 8), (cx + w / 2, eave - 6), (cx + w / 2, eave + 22)), FM); stones(cx - w * .3, apex + (eave - apex) * .5, w * .6, (eave - apex) * .5 + 16, 9, seed)
    s.path(f'M{cx-w/2-12} {eave-2}L{cx} {apex}L{cx+w/2+12} {eave-2}V{eave+12}H{cx+w/2-2}L{cx} {apex+22}L{cx-w/2+2} {eave+12}H{cx-w/2-12}z', QL); s.path(f'M{cx} {apex}L{cx+w/2+12} {eave-2}V{eave+12}H{cx+w/2-2}L{cx} {apex+22}z', QD); s.path(ball(cx, apex - 4, 7), QL)
EAVE, RIDGE = 1428, 1338
chimney(196, 1258, 1384); chimney(566, 1246, 1384)
wing(-20, 640, EAVE, RIDGE, 31)
s.path(pg((420 + 78, EAVE), (420 + 8, 1330), (420 + 40, RIDGE), (420 + 128, EAVE)), ROOF_D); parapet(-20, 640, EAVE - 8)
gable(420, 172, 1318, EAVE, 5)
window(420, 1372, 2, 13, 34, '12')
for x, n, l in ((52, 3, '110'), (164, 2, '02'), (272, 2, '11'), (560, 2, '13')): window(x, 1466, n, 19, 46, l)
for x, n, l in ((62, 2, '20'), (178, 3, '101'), (296, 2, '12'), (556, 2, '01')): window(x, 1560, n, 19, 50, l)
# oriel
def oriel(cx, y, h=62):
    s.path(f'M{cx-52} {y+h+16}L{cx-20} {y+h+48}H{cx+20}L{cx+52} {y+h+16}z', QM); s.path(f'M{cx+14} {y+h+16}L{cx+6} {y+h+48}H{cx+20}L{cx+52} {y+h+16}z', QD); s.path(rc(cx - 52, y - 16, 104, h + 32), QM); s.path(rc(cx - 52, y - 16, 24, h + 32), QL); s.path(rc(cx + 30, y - 16, 22, h + 32), QD)
    s.path(''.join(rc(cx - 56 + k * 23.5, y - 30, 14, 15) for k in range(5)), QL); s.path(rc(cx - 56, y - 18, 112, 8), QL); s.path(rc(cx - 56, y + h + 10, 112, 8), QL)
    s.path(light(cx - 47, y, 15, h) + light(cx - 23, y, 21, h) + light(cx + 3, y, 21, h), LIT); s.path(light(cx + 34, y, 14, h), LIT2); s.path(rc(cx - 48, y + h * .44, 98, 3.6), '#d9c2c4')
oriel(420, 1470)
# right range, its far end lost behind the elm
chimney(1430, 1252, 1384)
wing(1290, 1730, EAVE, RIDGE, 33); parapet(1290, 1730, EAVE - 8)
for x, n, l in ((1366, 2, '11'), (1476, 3, '101'), (1590, 2, '12')): window(x, 1466, n, 19, 46, l)
for x, n, l in ((1370, 2, '10'), (1482, 2, '31'), (1590, 3, '110')): window(x, 1560, n, 19, 50, l)
flush_windows()
s.path(pg((1290, EAVE - 8), (1352, EAVE - 8), (1420, B + 30), (1290, B + 30)), '#5b4584', opacity=.42)          # shadow of the tower

# the tower
def facets(cx, W): L = cx - W / 2; return (L, L + W * .293, L + W * .707, cx + W / 2)
def slope(y): return (1580 - y) / 660 * 9          # side faces bend down a little with height, seen from below
def tri(cx, W, y, h, cols):
    a, b, c, d = facets(cx, W); k, m = slope(y), slope(y + h)
    s.path(pg((a, y + k), (b, y), (b, y + h), (a, y + h + m)), cols[0]); s.path(pg((b, y), (c, y), (c, y + h), (b, y + h)), cols[1]); s.path(pg((c, y), (d, y + k), (d, y + h + m), (c, y + h)), cols[2])
def merlons(xa, ya, xb, yb, h, base, pat):
    f = lambda t: (xa + (xb - xa) * t, ya + (yb - ya) * t); d = f'M{n1(xa)} {n1(base+ya)}'; d += f'L{n1(xa)} {n1(ya+h)}'
    for p, q_ in pat:
        (X, Y), (X2, Y2) = f(p), f(q_); d += f'L{n1(X)} {n1(Y+h)}L{n1(X)} {n1(Y)}L{n1(X2)} {n1(Y2)}L{n1(X2)} {n1(Y2+h)}'
    return d + f'L{n1(xb)} {n1(yb+h)}L{n1(xb)} {n1(base+yb)}z'
def turret(cx, W, top, base, slits=(), bands=(), dim=0):
    C = [mix(c, FD, dim) for c in (FL, FM, FD)]; Q = [mix(c, QD, dim) for c in (QL, QM, QD)]; C[2] = mix(C[2], '#5a427f', dim * .7); Q[2] = mix(Q[2], '#6f5792', dim)
    a, b, c, d = facets(cx, W); tri(cx, W, top + 60, base - top - 60, C)
    r = random.Random(cx); st = {q: '' for q in (0, 1, 2)}                # rubble stones
    for _ in range(int((base - top) / 13)):
        k = r.choice((0, 1, 1, 2)); lo, hi = ((a, b), (b, c), (c, d))[k]; w = r.uniform(12, 22); X = r.uniform(lo + 2, max(lo + 3, hi - w - 2)); st[k] += rc(X, top + 90 + r.uniform(0, base - top - 110), min(w, hi - X - 1), 8)
    for k in st: s.path(st[k], mix(C[k], (FM, '#d9c9d0', '#947bab')[k], .55))
    qd = ['', '', '']; y = top + 74; k = 0                                 # long and short corner stones
    while y < base - 16:
        w1, w2 = (15, 9) if k % 2 else (9, 15); qd[0] += rc(b - w1, y, w1, 13) + rc(a, y + 2, w2, 13); qd[1] += rc(b, y, w2, 13) + rc(c - w1, y, w1, 13); qd[2] += rc(c, y, w2, 13) + rc(d - w1, y + 2, w1, 13); y += 15; k += 1
    for k in range(3): s.path(qd[k], Q[k])
    for y in bands: tri(cx, W + 10, y, 11, Q); tri(cx, W, y + 11, 5, [mix(q, '#5a427f', .5) for q in C])
    for y in slits: s.path(rc(cx - 14, y - 8, 28, 56) + rc(cx - 18, y + 2, 36, 9) + rc(cx - 18, y + 26, 36, 9), Q[1]); s.path(light(cx - 7, y, 14, 42), LIT if not dim else LIT2)
    W2 = W + 20; a, b, c, d = facets(cx, W2); k = slope(top); tri(cx, W2 - 8, top + 58, 12, [mix(q, '#5a427f', .55) for q in C])
    side, mid = ((0, .2), (.42, .68), (.88, 1)), ((0, .17), (.37, .63), (.83, 1))
    s.path(merlons(a, top + k, b, top, 24, 60, side), Q[0]); s.path(merlons(b, top, c, top, 24, 60, mid), Q[1]); s.path(merlons(c, top, d, top + k, 24, 60, tuple((1 - q, 1 - p) for p, q in side[::-1])), Q[2])
    s.path(''.join(rc(b + (c - b) * p, top, (c - b) * (q - p), 4) for p, q in mid), '#ffffff' if not dim else Q[0]); s.path(''.join(rc(b + 8 + j * 14, top + 34, 8, 15) for j in range(int((c - b - 8) / 14))), mix(C[1], '#5a427f', .35))

turret(1322, 96, 966, 1440, slits=(1086,), bands=(1060, 1180, 1300), dim=.62)
s.path(pg((1228, 1052), (1300, 1062), (1300, B), (1228, B)), '#6b5189'); s.path(merlons(1232, 1034, 1296, 1046, 18, 46, ((0, .22), (.42, .66), (.86, 1))), '#8a719f')
s.path(''.join(rc(1246, y, 34, 44) for y in (1110, 1216, 1330)), '#8a719f'); s.path(''.join(light(1251, y + 4, 11, 36) + light(1265, y + 4, 11, 36) for y in (1110, 1216, 1330)), LIT2)
# front wall
s.path(rc(TX - 180, 1048, 360, B - 1048), FM); stones(TX - 176, 1090, 352, 540, 120, 77)
s.path(pg((TX - 180, 1060), (TX - 142, 1060), (TX - 142, B), (TX - 180, B)), '#8a719f', opacity=.55)
s.path(merlons(TX - 180, 1026, TX + 180, 1026, 22, 60, tuple((k / 9 + .012, (k + 1) / 9 - .012) for k in range(0, 9, 2))), QM); s.path(''.join(rc(TX - 180 + 360 * (k / 9 + .012), 1026, 360 * (1 / 9 - .024), 4) for k in range(0, 9, 2)), '#ffffff')
s.path(''.join(ball(TX - 150 + k * 25, 1067, 5.5) for k in range(13)), SH); s.path(rc(TX - 180, 1084, 360, 9), QL); s.path(rc(TX - 180, 1093, 360, 6), SH)
def string(y): s.path(rc(TX - 180, y, 360, 10), QL); s.path(rc(TX - 180, y + 10, 360, 6), SH)
for y in (1186, 1300): string(y)
window(TX - 108, 1116, 3, 19, 54, '121'); window(TX + 108, 1116, 3, 19, 54, '311'); window(TX - 104, 1224, 2, 23, 56, '12'); window(TX + 104, 1224, 2, 23, 56, '21'); flush_windows()
# clock, seven in the evening
s.circle(TX + 3, 1146, 47, SH); s.circle(TX, 1142, 47, QL); s.circle(TX, 1142, 40, '#e0a63c'); s.circle(TX, 1142, 36, '#fff9e6')
s.path(''.join(f'M{n1(TX+math.cos(math.radians(a))*(25 if a%90 else 22))} {n1(1142+math.sin(math.radians(a))*(25 if a%90 else 22))}L{n1(TX+math.cos(math.radians(a))*31)} {n1(1142+math.sin(math.radians(a))*31)}' for a in range(0, 360, 30)), stroke='#4a2668', sw=4.5)
s.path(f'M{TX} 1142V1118M{TX} 1142l-8.5 14.7', stroke='#c42a48', sw=5.5); s.circle(TX, 1142, 4.5, '#4a2668')
# carved panel: an open flower in a pointed frame
s.path(rc(TX - 42, 1212, 84, 78), QM); s.path(rc(TX + 34, 1212, 8, 78), QD); s.path(f'M{TX-30} 1282V1244Q{TX-28} 1222 {TX} 1216Q{TX+28} 1222 {TX+30} 1244V1282z', SH)
s.path(bloom(TX, 1254, 15, 8, 0, 1.45), QL); s.path(bloom(TX, 1254, 8, 7, .3, 1.5), '#ffcf5a'); s.path(f'M{TX-12} 1282q12 -14 24 0z', QL)
s.path(''.join(rc(TX + x - 17, 1322, 34, 34) for x in (-138, 138)), QM); s.path(''.join(bloom(TX + x, 1339, 7, 4, .5, 1.6) for x in (-138, 138)), SH)

# the great arch, full of evening light
def tud(a, sp, ap, base): h = sp - ap; return f'M{n1(TX-a)} {n1(base)}V{n1(sp)}C{n1(TX-a)} {n1(sp-h*.66)} {n1(TX-a*.5)} {n1(ap+h*.09)} {TX} {n1(ap)}C{n1(TX+a*.5)} {n1(ap+h*.09)} {n1(TX+a)} {n1(sp-h*.66)} {n1(TX+a)} {n1(sp)}V{n1(base)}z'
AP, SPR, AW = 1384, 1520, 140
for o, c in ((40, QL), (31, SH), (27, QM), (17, '#a98fae'), (13, '#ffe3b0'), (4, '#e89a3c')): s.path(tud(AW + o, SPR, AP - o * 1.05, B), c)
s.path(tud(AW, SPR, AP, B), s.grad('#a63a1c', '#e8781c', '#ffb02e', '#ffd766'))
for k, (f, c) in enumerate(((.90, '#ffc64a'), (.86, '#e07a1e'), (.76, '#ffd268'), (.72, '#f0932a'), (.62, '#ffdf86'), (.58, '#ffac3a'), (.47, '#fff0b4'), (.43, '#fffbe2'))): s.path(tud(AW * f, SPR + (1 - f) * 40, AP + (1 - f) * 150, B), c)
s.path(f'M{TX-60} {B}V1592q10 -26 34 -22q4 -26 28 -22q14 -20 34 -2q22 -6 24 24V{B}z', '#ffe79a'); s.path(pg((TX - 14, 1600), (TX + 14, 1600), (TX + 44, B), (TX - 44, B)), '#fffbe2')
s.path(f'M{TX} {AP+4}V{AP+34}', stroke='#5a2440', sw=5); s.circle(TX, 1446, 54, '#fff6c8', opacity=.35); s.circle(TX, 1446, 36, '#fff6c8', opacity=.55)
s.path(pg((TX - 17, 1428), (TX + 17, 1428), (TX + 12, 1468), (TX - 12, 1468)), '#fffdf0'); s.path(pg((TX - 23, 1428), (TX, 1410), (TX + 23, 1428)), '#5a2440'); s.path(rc(TX - 15, 1466, 30, 6) + rc(TX - 1.8, 1428, 3.6, 40) + pg((TX - 18, 1428), (TX - 14.5, 1428), (TX - 9.5, 1468), (TX - 13, 1468)) + pg((TX + 18, 1428), (TX + 14.5, 1428), (TX + 9.5, 1468), (TX + 13, 1468)), '#5a2440')
turret(TX - 240, 134, 909, B + 40, slits=(1010, 1132, 1262, 1420, 1540), bands=(1092, 1226, 1360, 1500))
turret(TX + 240, 134, 909, B + 40, slits=(1010, 1132, 1262, 1420, 1540), bands=(1092, 1226, 1360, 1500))

# ------------------------------------------------------------------ the great steps
Y0, HW0, HW1 = B, 180, 530
ST = [Y0]
for i in range(9): ST.append(ST[-1] + 21.4 * 1.16 ** i)
Y1 = ST[-1]
def hw(y): return HW0 + (y - Y0) / (Y1 - Y0) * (HW1 - HW0)
# clipped hedge along the walls
s.path(rc(-4, 1692, 1708, 520), '#0b5f5a')
def hedge(x0, x1, y, seed, col, r0=24, deep=70):
    r = random.Random(seed); d = f'M{x0} {y+deep}V{y}'; L = ''; D = ''; x = x0
    while x < x1:
        w = r.uniform(1.7, 2.7) * r0; yy = y + r.uniform(-8, 6); d += f'L{x:.0f} {yy:.0f}a{n1(w*.56)} {n1(w*.5)} 0 0 1 {w:.0f} 0'; L += f'M{n1(x+w*.16)} {n1(yy-w*.08)}a{n1(w*.42)} {n1(w*.38)} 0 0 1 {n1(w*.36)} {n1(-w*.2)}'
        for k in range(4): a, b = x + r.uniform(0, w), yy + r.uniform(6, deep - 8); q = f'M{a:.0f} {b:.0f}q4 -8 12 -9'; L, D = (L + q, D) if k < 2 else (L, D + q)
        x += w * .86
    s.path(d + f'V{y+deep}z', col); s.path(D, stroke=darken(col, .3), sw=4.5); s.path(L, stroke=lighten(col, .32), sw=4.5)
IVY = [symbol(f'<path d="M0 11C-3 6 -11 8 -13 1C-9 -2 -10 -7 -7 -10C-3 -9 -2 -13 0 -16C2 -13 3 -9 7 -10C10 -7 9 -2 13 1C11 8 3 6 0 11z" fill="{c}" stroke="{darken(c, .5)}" stroke-width="1.6"/><path d="M0 8V-9M0 3l-7 -3M0 3l7 -3" fill="none" stroke="{lighten(c, .42)}" stroke-width="1.8" stroke-linecap="round"/>') for c in ('#d9304f', '#f0602c', '#ff9a2e', '#17997d', '#a5234a')]
def ivy(p, seed, spread=15, step=9, k=.92):
    """a climbing stem with leaves to both sides, green at the foot, red and gold at the tips; p = points from the ground up"""
    r = random.Random(seed); L = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(p, p[1:])); n = int(L / step); P = spline(p, n + 1); s.path(sm(P[::4]), stroke='#6d3f5c', sw=4); o = ''
    for i, (x, y) in enumerate(P):
        f = i / n; w = spread * (1.1 - f * .5) * r.uniform(.35, 1.1); q = 1 if i % 2 else -1; c = r.choice((3, 3, 0)) if f < .2 else r.choice((0, 0, 1, 4)) if f < .7 else r.choice((0, 1, 2)); o += u3(IVY[c], x + q * w, y + r.uniform(-4, 4), k * r.uniform(.85, 1.15), q * r.uniform(15, 60))
    s.raw(o)
ivy([(336, 1700), (330, 1600), (340, 1530), (334, 1470), (342, 1424)], 3); ivy([(338, 1532), (352, 1512), (356, 1470)], 4, 10); ivy([(334, 1474), (316, 1440), (268, 1436), (226, 1440)], 9, 9)
ivy([(612, 1700), (604, 1600), (614, 1510), (600, 1440), (616, 1380), (608, 1330)], 6, 14, 8); ivy([(604, 1452), (570, 1438), (520, 1440)], 12, 9)
ivy([(2, 1700), (8, 1600), (2, 1500), (10, 1436)], 8, 14); ivy([(8, 1440), (50, 1434), (112, 1440)], 15, 9)
SKN = ['#8d5a3b', '#f1c19b', '#c68642', '#5c3a26']
def person(x, y, k, skin, hair, top, style, up=0):
    """a listener behind the hedge, seen from the waist up"""
    with s.at(x, y, k):
        if style == 1: s.path('M-19 -58C-24 -30 -20 -16 -14 -10H14C20 -16 24 -30 19 -58z', hair)
        if up: s.path('M-18 -4C-32 -6 -40 -18 -40 -30M18 -4C32 -6 40 -18 40 -30', stroke=darken(top, .14), sw=12); s.path('M-40 -34C-40 -46 -38 -54 -34 -62M40 -34C40 -46 38 -54 34 -62', stroke=darken(skin, .1), sw=9); s.path(ball(-33, -66, 7) + ball(33, -66, 7), skin)
        s.path('M-25 44C-26 4 -24 -14 -10 -18H10C24 -14 26 4 25 44z', top); s.path('M6 -18H10C24 -14 26 4 25 44H12C14 14 14 -6 6 -18z', darken(top, .22)); s.path(rc(-5, -28, 10, 14), darken(skin, .14)); s.path(ball(0, -44, 17, 18.5), skin); s.path('M8 -60A17 18.5 0 0 1 4 -26C12 -34 13 -50 8 -60z', darken(skin, .16))
        s.path({0: 'M-18 -42C-22 -66 -8 -70 2 -69C16 -70 22 -56 18 -42C14 -52 4 -56 -4 -55C-10 -54 -16 -50 -18 -42z', 1: 'M-19 -36C-24 -66 -8 -71 0 -70C14 -72 24 -60 19 -36C16 -50 6 -56 -4 -56C-12 -54 -17 -46 -19 -36z', 2: ball(0, -62, 20, 12) + ball(-14, -52, 9) + ball(14, -52, 9)}[style], hair)
        s.path(ball(3, -43, 2.2, 3) + ball(12, -43, 2.2, 3), '#241034'); s.path('M4 -34q4 4 8 0', stroke='#7d1236', sw=3)
person(136, 1624, .92, SKN[2], '#2b1a2e', '#ffb52e', 1); person(402, 1628, .92, SKN[0], '#2b1626', '#17b890', 2, 1); person(470, 1632, .92, SKN[1], '#b5522a', '#1e74d6', 0)
hedge(-20, 650, 1652, 41, '#158a74'); hedge(1236, 1730, 1652, 43, '#158a74')

# --- marigolds: domed, ruffled heads lit from the upper left, four kinds, each drawn once
def ruffle(cx, cy, r, n, seed, lift=1.26):
    """a frilly ring: lobes of uneven size"""
    q = random.Random(seed); A = [2 * math.pi * (k + q.uniform(-.14, .14)) / n for k in range(n)]; A.append(A[0] + 2 * math.pi); d = ''
    for a, b in zip(A, A[1:]):
        z = lift * q.uniform(.95, 1.07); p = [(cx + math.cos(t_) * m, cy + math.sin(t_) * m) for t_, m in ((a, r), (a + (b - a) * .06, r * z), (b - (b - a) * .06, r * z), (b, r))]
        d += (f'M{n1(p[0][0])} {n1(p[0][1])}' if not d else '') + f'C{n1(p[1][0])} {n1(p[1][1])} {n1(p[2][0])} {n1(p[2][1])} {n1(p[3][0])} {n1(p[3][1])}'
    return d + 'z'
KIND = [('#c93a10', '#f2620f', '#ff8a1f', '#ffb347'), ('#d97400', '#ff9a12', '#ffbb2b', '#ffdc6e'), ('#e09a00', '#ffc51a', '#ffdc45', '#fff09a'), ('#8f1734', '#ffb02e', '#c42a3c', '#ffc244')]
def head(k, full):
    a, b, c, d = KIND[k]
    if not full: return pth(ruffle(0, 0, 40, 10, k), a) + pth(ruffle(-4, -6, 33, 9, k + 9), b) + pth(ruffle(-8, -12, 20, 7, k + 5), c) + (pth(ruffle(-10, -15, 9, 5, k), d) if k != 3 else pth(ruffle(-9, -13, 11, 6, 2), d))
    if k == 3: return pth(ruffle(0, 0, 40, 13, 3), '#e08a12') + pth(ruffle(-2, -3, 37, 13, 4), b) + pth(ruffle(-2, -3, 31, 13, 4), '#a81d38') + pth(ruffle(-5, -8, 27, 11, 5), b) + pth(ruffle(-5, -8, 22, 11, 5), c) + pth(ruffle(-8, -12, 17, 8, 6), d) + pth(ruffle(-8, -12, 12, 8, 6), '#d8402e') + pth(ruffle(-10, -15, 7, 6, 7), '#ffe08a')
    e = random.Random(k); tick = ''.join(f'M{n1(-4+math.cos(q)*24)} {n1(-6+math.sin(q)*24)}L{n1(-3+math.cos(q)*34)} {n1(-5+math.sin(q)*34)}' for q in [2 * math.pi * (j + e.uniform(-.2, .2)) / 15 for j in range(15)])
    return pth(ruffle(0, 0, 40, 15, k), a) + pth(ruffle(-3, -4, 36, 14, k + 3), b) + f'<path d="{tick}" stroke="{a}" stroke-width="2.4" stroke-linecap="round" opacity=".6"/>' + pth(ruffle(-6, -9, 26, 11, k + 6), c) + pth(ruffle(-8, -13, 18, 9, k + 7), b) + pth(ruffle(-9, -14, 15, 8, k + 8), c) + pth(ruffle(-10, -16, 8.5, 6, k), d)
SMALL = [symbol(head(k, 0)) for k in range(4)]; BIG = [symbol(head(k, 1)) for k in range(4)]
def feather(col, seed):
    """one fern like marigold leaf pointing up, 100 long"""
    r = random.Random(seed); d = 'M-1.5 0L0 -70L1.5 0z'
    for j in range(6):
        y = -12 - j * 12.5; w = 25 - abs(j - 2) * 3.2
        for q in (-1, 1): d += f'M0 {n1(y)}Q{n1(q*w*.4)} {n1(y-12)} {n1(q*w)} {n1(y-15)}Q{n1(q*w*.62)} {n1(y+1)} 0 {n1(y+5)}z'
    return symbol(pth(d + 'M-5 -72Q-6 -90 0 -102Q6 -90 5 -72z', col))
FERN = [feather('#17997d', 1), feather('#0f7d6d', 2), feather('#3fc393', 3)]
def bank(sx, rows, seed):
    """ribbons of flowers that run down beside the steps, small and dense at the top, large at the bottom"""
    r = random.Random(seed); wall = lambda y: TX + sx * (HW0 + 34 + (y - 1640) / (Y1 - 66 - 1640) * (HW1 + 74 - HW0 - 28)); out = []; fern = []
    for t_, kind in rows:
        R = 10 + 27 * t_; ya = 1700 + 392 * t_ ** 1.12; yb = 1706 + 300 * t_ ** 1.05; edge = wall(yb) + sx * R * .8; x = edge; end = 1730 if sx > 0 else -30; L = abs(edge - end)
        while (x - end) * sx < 0:
            f = abs(x - edge) / L; y = yb + (ya - yb) * f + math.sin(f * math.pi) * (18 - 40 * t_) + r.uniform(-.38, .38) * R
            if r.random() > .07: out.append((y, x, R * r.uniform(.8, 1.16), kind if r.random() < .9 else r.choice((0, 1, 2))))
            if R > 13: fern.append(u3(r.choice(FERN), x + r.uniform(-.8, .8) * R, y + R * .7, R / 46, r.uniform(-65, 65)))
            x += sx * R * r.uniform(1.8, 2.45)
    s.raw(''.join(fern)); out.sort(); s.raw(''.join(u3((BIG if R > 23 else SMALL)[k], x, y, R / 47) for y, x, R, k in out))
RIB = [(0, 2), (.06, 2), (.13, 2), (.21, 1), (.30, 1), (.39, 0), (.49, 0), (.60, 3), (.72, 3), (.85, 1), (.99, 2)]
bank(-1, RIB, 5); bank(1, RIB, 8)

# --- the elm: vase shaped trunk, clouds of leaves with the first gold in them
BK, BKL, BKD = '#7a5470', '#b98a94', '#4f3560'
GR, GR_L, GR_D = '#178f7c', '#3cbf97', '#0b6265'
def leafball(k, base, main, light, mark, shade, gold):
    """a cloud of leaves about 100 in radius: ragged edge, sunlit upper left, loose leaves"""
    q = random.Random(k); edge = ''.join(leafmark(math.cos(a_) * 88, math.sin(a_) * 88, a_ + q.uniform(-.6, .6), 24) for a_ in [2 * math.pi * (j + q.uniform(-.3, .3)) / 15 for j in range(15)])
    return pth(ruffle(7, 12, 82, 13, k, 1.2), base) + pth(ruffle(0, 0, 80, 13, k, 1.2) + edge, main) + pth(''.join(ruffle(x_, y_, z_, 7, k + j, 1.24) for j, (x_, y_, z_) in enumerate(((-50, 2, 17), (-46, -28, 23), (-24, -46, 25), (8, -52, 20), (34, -46, 13), (-18, -18, 15)))) + ''.join(leafmark(x_, y_, a_, 21) for x_, y_, a_ in ((-34, -8, .9), (-6, -24, .7), (20, -34, .5), (44, -36, .5), (-46, 14, 1.3), (6, -4, .8), (28, -14, .3))), light) + pth(leafmarks(k, 12, -66, 6, -72, -6, 15), mark) + pth(leafmarks(k + 40, 11, -24, 60, 6, 64, 15), shade) + (pth(leafmarks(k + 80, 5, -66, 56, -66, 50, 17), gold) if gold else '')
def leafmark(x, y, a, z): c, q = math.cos(a) * z, math.sin(a) * z; return f'M{n1(x)} {n1(y)}q{n1(c*.5+q*.36)} {n1(q*.5-c*.36)} {n1(c)} {n1(q)}q{n1(-c*.5-q*.36)} {n1(-q*.5+c*.36)} {n1(-c)} {n1(-q)}z'
def leafmarks(seed, n, x0, x1, y0, y1, z=11): r = random.Random(seed); return ''.join(leafmark(r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(-1.1, .3), z) for _ in range(n))
TUFTS = {'d': [symbol(leafball(k, '#0a4f58', '#0d6e6b', '#128073', '#1d9a83', '#084a55', '')) for k in (1, 2)], 'm': [symbol(leafball(k, GR_D, GR, '#22a386', GR_L, GR_D, g)) for k, g in ((3, '#ffc844'), (4, '#ffa62e'))],
         'l': [symbol(leafball(k, '#0d7470', '#27a98a', '#4cc79c', '#8fe5b8', '#148573', g)) for k, g in ((5, '#ffd25a'), (6, '#ffb436'))]}
def elm():
    r = random.Random(4)
    def clouds(L):
        for x, y, k, c in L: s.raw(u3(r.choice(TUFTS[c]), x, y, k, r.uniform(-9, 9)))
    clouds(((1690, 1240, 1.0, 'd'), (1580, 1290, 1.0, 'd'), (1660, 1390, .9, 'd'), (1500, 1370, .82, 'd'), (1440, 1290, .8, 'd')))
    # one trunk that opens like a vase
    T = [(1560, 1996), (1598, 1960), (1612, 1850), (1610, 1720), (1596, 1640), (1554, 1566), (1496, 1498), (1456, 1420)]; T2 = [(1476, 1412), (1524, 1476), (1578, 1528), (1612, 1566)]; T3 = [(1600, 1490), (1560, 1400), (1524, 1330)]; T4 = [(1544, 1326), (1590, 1396), (1634, 1480), (1652, 1536)]; T5 = [(1664, 1460), (1660, 1360), (1650, 1290)]; T6 = [(1676, 1290), (1694, 1370), (1706, 1450)]
    body = sm(T) + ''.join('L' + sm(q)[1:] for q in (T2, T3, T4, T5, T6)) + 'V1998z'
    s.path(body, BK); s.path(sm([(1700, 1500), (1672, 1600), (1664, 1720), (1668, 1850), (1690, 1996)]) + 'H1706V1500z', BKD); s.path(sm(T4[1:]) + 'L' + sm([(1650, 1560), (1628, 1500), (1590, 1420)])[1:] + 'z', BKD)
    s.path(sm(T) + 'L' + sm([(1464, 1418), (1504, 1494), (1562, 1562), (1604, 1642), (1622, 1730), (1626, 1850), (1616, 1960), (1590, 1996)])[1:] + 'z', BKL); s.path(sm(T3) + 'L' + sm([(1532, 1336), (1572, 1404), (1612, 1496), (1626, 1562)])[1:] + 'z', BKL)
    s.path('M1640 1640q-10 46 0 92t-2 96M1652 1760q8 50 0 96t8 92M1636 1880q6 40 -2 84M1684 1640q-8 60 0 110t2 120M1600 1596q14 22 20 46M1628 1600l8 34', stroke=BKD, sw=6)
    clouds(((1700, 1120, 1.02, 'm'), (1610, 1200, 1.0, 'm'), (1704, 1250, .8, 'm'), (1500, 1250, .96, 'm'), (1412, 1300, .74, 'm'), (1392, 1392, .5, 'm'), (1470, 1410, .6, 'm'), (1586, 1330, .66, 'm'), (1694, 1370, .7, 'm'), (1560, 1430, .42, 'm')))
    clouds(((1640, 1086, .84, 'l'), (1536, 1122, .86, 'l'), (1446, 1206, .74, 'l'), (1560, 1218, .6, 'l'), (1676, 1190, .56, 'l'), (1398, 1276, .46, 'l'), (1480, 1318, .5, 'l')))
elm()
# the elm stands in the flower bed: leaves and marigolds grow in front of its foot
s.raw(''.join(u3(FERN[c], x, y, k, a_) for x, y, k, a_, c in ((1546, 2024, .74, -34, 0), (1580, 2030, .8, -8, 1), (1612, 2034, .78, 14, 2), (1650, 2030, .84, -12, 0), (1688, 2032, .8, 16, 1), (1700, 2022, .7, 30, 2))))
s.raw(''.join(u3(BIG[k], x, y, z) for x, y, z, k in ((1700, 1996, .66, 2), (1662, 1992, .62, 1), (1624, 1996, .60, 0), (1588, 1994, .62, 2), (1552, 2002, .64, 1), (1682, 2018, .74, 0), (1642, 2020, .72, 3), (1604, 2020, .72, 1), (1576, 2012, .60, 0))))

# --- landing of big flagstones
VX, VY = TX, 1500                                           # joints run to one far point
def ray(x, y): return VX + (x - VX) * (y - VY) / (Y1 - VY)  # x given at the height of the lowest step
s.path(pg((TX - HW1 - 78, Y1 - 6), (TX + HW1 + 78, Y1 - 6), (ray(TX + HW1 + 118, 2204), 2204), (ray(TX - HW1 - 118, 2204), 2204)), s.grad('#bda6c2', '#dcc6cb', '#ffe2a6', '#ffe2a6', '#dcc6cb', '#bda6c2', angle=0))
rr = random.Random(12); LY = [Y1 - 6, 2070, 2122, 2204]; XA, XB = TX - HW1 - 98, TX + HW1 + 98
for j in range(3):
    xs = [XA] + [x for x in (TX + (k + .5 * (j % 2) - 4) * 150 for k in range(9)) if XA + 40 < x < XB - 40] + [XB]
    for a, b in zip(xs, xs[1:]):
        if rr.random() < .5: s.path(pg((ray(a, LY[j]), LY[j]), (ray(b, LY[j]), LY[j]), (ray(b, LY[j + 1]), LY[j + 1]), (ray(a, LY[j + 1]), LY[j + 1])), rr.choice(('#ffffff', '#7f5f98')), opacity=.15)
    s.path(''.join(f'M{n1(ray(a,LY[j]))} {n1(LY[j])}L{n1(ray(a,LY[j+1]))} {LY[j+1]}' for a in xs[1:-1]) + (f'M{n1(ray(XA,LY[j+1]))} {LY[j+1]}H{n1(ray(XB,LY[j+1]))}' if j < 2 else ''), stroke='#a489ae', sw=3.5 + j)
s.path(pg((TX, Y0 + 2), (TX - HW0 - 2, Y0 + 2), (TX - HW1 - 2, Y1 - 30), (TX - HW1 - 2, Y1 + 2), (TX, Y1 + 2)), '#8f769f'); s.path(pg((TX, Y0 + 2), (TX + HW0 + 2, Y0 + 2), (TX + HW1 + 2, Y1 - 30), (TX + HW1 + 2, Y1 + 2), (TX, Y1 + 2)), QM)
for i in range(9):
    y, y2 = ST[i], ST[i + 1]; d = y2 - y; g = .9 - i * .085; a, b = hw(y), hw(y2); r = y + d * .55
    t1, t2 = mix('#c9b3cb', '#fff0bd', g * .35), mix('#f1e2e2', '#ffedb0', g); r1, r2 = mix('#9a80a8', '#e2a878', g * .3), mix('#c3aac0', '#f3b368', g)
    s.path(pg((TX - a, y), (TX + a, y), (TX + a, r), (TX - a, r)), s.grad(r1, r2, r2, r1, angle=0)); s.path(pg((TX - a, r), (TX + a, r), (TX + b, y2), (TX - b, y2)), s.grad(t1, t2, t2, t1, angle=0))
    s.path(rc(TX - a, y, 2 * a, 3 + i * .35), mix('#fffaf0', '#ffe9a8', g)); s.path(rc(TX - a, r - 1.5 - i * .25, 2 * a, 2 + i * .3), mix('#7f669a', '#c98a5c', g * .7))
    rr = random.Random(90 + i); s.path(''.join(rc(TX - a + 2 * a * ((k + rr.uniform(.2, .8)) / 6), y + 4, 2 + i * .25, r - y - 5) for k in range(6)), mix('#8a7099', '#d99a68', g * .7))
# side walls with piers
for sx in (-1, 1):
    q = lambda x, y: (TX + sx * x, y); lit = sx > 0
    i0, o0, i1, o1 = HW0 + 2, HW0 + 28, HW1 + 2, HW1 + 74
    s.path(pg(q(o0 - 2, 1640), q(o1 - 4, Y1 - 62), q(o1 - 4, Y1 + 34), q(o0 - 2, 1700)), QD if lit else FM)
    s.path(pg(q(i0, 1642), q(i1, Y1 - 60), q(i1, Y1 + 2), q(i0 - 4, 1664)), QM if lit else '#8f769f'); s.path(pg(q(i0, 1636), q(o0, 1636), q(o1, Y1 - 66), q(i1, Y1 - 66)), QL if lit else '#f4e8e2')
    s.path(''.join(f'M{n1(TX+sx*(i0+(i1-i0)*f))} {n1(1637+(Y1-66-1636)*f)}L{n1(TX+sx*(o0+(o1-o0)*f))} {n1(1637+(Y1-66-1636)*f)}' for f in (.2, .42, .66)), stroke='#cbb4c6', sw=3)
def pier(cx, y, w, h):
    s.ellipse(cx + 10, y + 2, w * .72, 13, NIGHT, opacity=.25)
    s.path(rc(cx - w / 2, y - h, w, h), FM); s.path(rc(cx - w / 2, y - h, w * .2, h), FL); s.path(rc(cx + w * .26, y - h, w * .24, h), FD); stones(cx - w * .28, y - h + 24, w * .52, h - 40, 10, cx)
    s.path(rc(cx - w * .62, y - h - 14, w * 1.24, 18), QL); s.path(rc(cx + w * .24, y - h - 14, w * .38, 18), QD); s.path(rc(cx - w * .56, y - h + 4, w * 1.12, 6), '#7f669a'); s.path(rc(cx - w * .58, y - 14, w * 1.16, 16), QM); s.path(rc(cx + w * .24, y - 14, w * .34, 16), QD)
# ------------------------------------------------------------------ the choir: black squirrels in straw hats
FUR, FUR_L, FUR_D, RIM = '#35223f', '#5d4469', '#231430', '#ffb947'
STRAW, STRAW_L, STRAW_D = '#ffd685', '#fff0c2', '#e3a24d'
def boater(cx, cy, w, band, rot=0):
    """straw hat seen a little from below; cx,cy = middle of the brim"""
    k = w / 100
    with s.at(cx, cy, k, rot):
        s.path(ball(0, 3, 54, 11), STRAW_D); s.path(ball(0, 0, 54, 10.5), STRAW); s.path('M-31 -1V-32a31 7 0 0 1 62 0V-1a31 6 0 0 1 -62 0z', STRAW); s.path('M12 4.5V-37.5q17 1.5 19 5.5V-1q-4 4 -19 5.5z', STRAW_D)
        s.path('M-31 -4V-18a31 6.5 0 0 0 62 0V-4a31 6 0 0 1 -62 0z', band); s.path('M12 1.8V-12.2q15 -1.3 19 -5.8V-4q-4 4.3 -19 5.8z', darken(band, .3))
        s.path(ball(0, -32, 31, 7), STRAW_L); s.path('M-46 -3a50 8 0 0 1 14 -4', stroke=STRAW_L, sw=3.4)
def fluff(line, n, bump, push=.5):
    """a furry shape: line = [(x, y, half width)], tufts sweep towards the tip"""
    P = spline(line, n); L, R = [], []
    for i, (x, y, w) in enumerate(P):
        a, b = P[max(i - 1, 0)], P[min(i + 1, n - 1)]; q = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; tx, ty = (b[0] - a[0]) / q, (b[1] - a[1]) / q
        L.append((x + ty * w, y - tx * w, ty, -tx, tx, ty)); R.append((x - ty * w, y + tx * w, -ty, tx, tx, ty))
    d = f'M{n1(L[0][0])} {n1(L[0][1])}'
    def run(S, sg):
        o = ''
        for p, q in zip(S, S[1:]):
            g = math.hypot(q[0] - p[0], q[1] - p[1]); f = push if sg > 0 else 1 - push; mx, my = p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f; z = min(bump, g * .8)
            o += f'Q{n1(mx+q[2]*z)} {n1(my+q[3]*z)} {n1(q[0])} {n1(q[1])}'
        return o
    return d + run(L, 1) + f'L{n1(R[-1][0])} {n1(R[-1][1])}' + run(R[::-1], -1) + 'z'
TL = [(0, -16, 6), (-44, -14, 20), (-80, -40, 28), (-84, -80, 30), (-66, -120, 26), (-58, -160, 27), (-72, -194, 30), (-104, -204, 27), (-126, -186, 15), (-122, -172, 6)]
TAIL = fluff(TL, 21, 11, .72); TAIL_IN = fluff([(x - 4, y - 3, w * .56) for x, y, w in TL[:-1]], 17, 6, .72)
TAIL_FUR = ''.join(f'M{n1(x+dx)} {n1(y+dy)}q{n1(a)} {n1(b)} {n1(c)} {n1(d)}' for x, y, dx, dy, a, b, c, d in ((-62, -30, 0, 0, -12, -8, -16, -20), (-92, -56, 0, 0, -3, -10, 0, -22), (-76, -72, 0, 0, 0, -10, 6, -20), (-82, -100, 0, 0, 3, -10, 10, -18), (-62, -114, 0, 0, 4, -10, 6, -20), (-68, -142, 0, 0, 2, -10, 0, -20), (-52, -156, 0, 0, 0, -12, -5, -20), (-72, -182, 0, 0, -5, -9, -14, -13), (-64, -200, 0, 0, -8, -9, -18, -11), (-98, -200, 0, 0, -10, -1, -17, 5)))
def squirrel_head(face, mouth):
    # head: round ears, full cheeks, pale muzzle
    s.path('M-46 -158C-62 -170 -66 -194 -54 -206C-38 -212 -20 -196 -18 -176zM30 -176C32 -196 50 -212 66 -206C78 -194 74 -170 58 -158z', FUR); s.path('M-44 -170C-54 -178 -56 -192 -50 -198C-40 -198 -30 -188 -28 -178zM40 -178C42 -188 52 -198 62 -198C68 -192 66 -178 56 -170z', '#b0607e')
    s.path('M-46 -148C-46 -178 -24 -190 6 -190C36 -190 56 -178 57 -148C66 -138 66 -120 54 -110C42 -100 24 -96 6 -96C-14 -96 -32 -100 -43 -110C-55 -120 -55 -138 -46 -148z', FUR)
    s.path('M-49 -128C-46 -108 -22 -96 6 -96C34 -96 57 -108 60 -128C50 -112 38 -122 30 -132C20 -140 -4 -140 -14 -132C-26 -120 -40 -112 -49 -128z', FUR_L)
    if face in (0, 2): s.path(ball(-15, -152, 11.5, 14), '#fff6ea'); s.path(ball(-12, -152, 7.5, 10.5), '#160a1e'); s.path(ball(-14.5, -156, 3, 3.6), '#ffffff')
    if face == 0: s.path(ball(28, -152, 11.5, 14), '#fff6ea'); s.path(ball(31, -152, 7.5, 10.5), '#160a1e'); s.path(ball(28.5, -156, 3, 3.6), '#ffffff')
    if face == 1: s.path('M-27 -148q12 -14 24 0', stroke='#fff0d8', sw=5.5)
    if face in (1, 2): s.path('M17 -148q12 -14 24 0', stroke='#fff0d8', sw=5.5)
    s.path(ball(8, -139, 7, 4.8), '#ff9db0'); s.path(ball(-33, -126, 9, 6) + ball(47, -126, 9, 6), '#d85f86', opacity=.8)
    T = 'M1 -130h14V-120.5q0 2.5 -3.4 2.5t-3.6 -2q-.2 2 -3.6 2t-3.4 -2.5z'
    if mouth == 1: s.path('M-13 -129Q8 -134 29 -129Q31 -99 8 -98Q-15 -99 -13 -129z', '#8c1640'); s.path('M-6 -104Q8 -117 22 -104Q15 -98 8 -98Q1 -98 -6 -104z', '#ff8097'); s.path(T, '#ffffff')
    else: s.path(ball(8, -114, 12.5, 16), '#8c1640'); s.path('M-2 -105Q8 -114 18 -105Q14 -98.5 8 -98.5Q2 -98.5 -2 -105z', '#ff8097'); s.path(T, '#ffffff')
    s.path('M59 -146C65 -138 65 -122 55 -113M67 -200C74 -192 72 -176 63 -164', stroke=RIM, sw=4)
def squirrel(x, y, h, tie, book, face=0, flip=False, lean=0, mouth=1, hat=True):
    """a black squirrel singing from a songbook, about 236 units tall before scaling; x,y = ground under the feet; it looks to the right (flip: left)
    face 0 eyes open, 1 eyes shut in bliss, 2 one of each. mouth 1 wide, 2 round"""
    k = h / 236
    s.ellipse(x, y + 1, 60 * k, 10 * k, NIGHT, opacity=.26)
    with s.at(x, y, k, lean, flip):
        # tail: up behind the back, tip curling outward
        s.path(TAIL, FUR, '#7d6189', 3.2); s.path(TAIL_IN, '#46304f'); s.path(TAIL_FUR, stroke='#6d5179', sw=4.5)
        # body
        s.path('M-40 -8C-58 -48 -46 -96 -22 -110H28C50 -96 58 -48 42 -8Q0 6 -40 -8z', FUR); s.path('M-14 -8C-26 -44 -18 -84 6 -92C32 -84 38 -44 26 -8Q6 0 -14 -8z', FUR_L)
        s.path(ball(-32, -22, 22, 25) + ball(36, -22, 22, 25), FUR); s.path('M-52 -30a22 22 0 0 1 16 -17M54 -30a22 22 0 0 0 -16 -17', stroke=FUR_L, sw=4)
        s.path('M-50 3a22 12 0 0 1 44 0zM10 3a22 12 0 0 1 44 0z', FUR_L); s.path('M-34 2v-6M-24 2v-6M26 2v-6M36 2v-6', stroke=FUR_D, sw=3)
        squirrel_head(face, mouth)
        # bow tie
        s.path('M8 -88L-20 -102V-73zM8 -88L36 -102V-73z', tie); s.path('M8 -88L36 -73V-82zM8 -88L-20 -73V-82z', darken(tie, .3)); s.path(ball(8, -88, 7, 8), lighten(tie, .3))
        # songbook, arms and paws
        s.path('M-26 -100C-48 -92 -56 -70 -44 -50', stroke=FUR, sw=17); s.path('M40 -100C62 -92 68 -70 60 -50', stroke=FUR, sw=17); s.path('M52 -94C66 -84 72 -68 68 -54', stroke=RIM, sw=3.5)
        s.path('M8 -62Q-18 -76 -44 -66V-24Q-18 -34 8 -20Q34 -34 60 -24V-66Q34 -76 8 -62z', '#fffaf0'); s.path('M8 -56Q-16 -70 -48 -60V-18Q-16 -28 8 -12Q32 -28 64 -18V-60Q32 -70 8 -56z', book); s.path('M8 -56Q32 -70 64 -60V-18Q32 -28 8 -12z', darken(book, .2))
        s.path('M-38 -50Q-18 -54 0 -44V-26Q-18 -34 -38 -29zM16 -44Q36 -54 54 -50V-29Q36 -34 16 -26z', stroke=lighten(book, .45), sw=3.4)
        s.path(ball(-47, -40, 9.5, 11) + ball(63, -40, 9.5, 11), FUR_L); s.path('M-52 -44h9M-52 -38h9M59 -44h9M59 -38h9', stroke=FUR_D, sw=2.6)
        if hat: boater(6, -188, 76, tie, -7)


# ------------------------------------------------------------------ lamps, urns, and the cast
CRIM, BLUE, TEAL, GOLD_, ORG, VIO = '#dc3158', '#1e74d6', '#17b890', '#ffb52e', '#ff7a1a', '#7a4fd0'
IRON, IRON_L = '#2c1740', '#6d4f8a'
def lamp(x, y, h, k=1):
    """black iron post with a glowing globe"""
    g = y - h; s.ellipse(x + 6, y, 26 * k, 7 * k, NIGHT, opacity=.3); s.circle(x, g, 74 * k, '#fff0b0', opacity=.16); s.circle(x, g, 50 * k, '#fff0b0', opacity=.3)
    s.path(rc(x - 4.5 * k, g + 20 * k, 9 * k, h - 24 * k) + rc(x - 9 * k, y - 74 * k, 18 * k, 70 * k) + rc(x - 15 * k, y - 14 * k, 30 * k, 14 * k) + rc(x - 13 * k, g + 24 * k, 26 * k, 9 * k) + rc(x - 8 * k, y - 120 * k, 16 * k, 7 * k), IRON); s.path(rc(x - 3 * k, g + 34 * k, 2.6 * k, h - 60 * k), IRON_L)
    s.circle(x, g, 27 * k, '#fff3c4'); s.circle(x - 3 * k, g - 4 * k, 20 * k, '#fffdf0'); s.path(rc(x - 7 * k, g - 36 * k, 14 * k, 10 * k), IRON); s.circle(x, g - 40 * k, 5 * k, IRON)
lamp(236, 1888, 302); lamp(1516, 1880, 232)
for a in ((948, 1766, 190, GOLD_, CRIM, 1, True, 0, 2), (1086, 1766, 198, TEAL, VIO, 0, True, 0, 1), (1226, 1766, 190, BLUE, ORG, 2, True, 0, 1)): squirrel(*a)
for a in ((992, 1955, 230, CRIM, BLUE, 1, True, 0, 1), (1156, 1958, 222, ORG, TEAL, 2, True, 0, 2), (1318, 1955, 234, VIO, GOLD_, 0, True, 0, 1)): squirrel(*a)
def urn(x, y, w, seed):
    """stone bowl heaped with marigolds"""
    r = random.Random(seed); s.raw(''.join(u3(r.choice(FERN), x + dx * w, y - w * .42, w / 120, dx * 120) for dx in (-.42, -.2, .05, .28, .46)))
    s.path(f'M{n1(x-w*.2)} {y}L{n1(x-w*.12)} {n1(y-w*.16)}H{n1(x+w*.12)}L{n1(x+w*.2)} {y}z', FM); s.path(f'M{n1(x-w*.5)} {n1(y-w*.44)}Q{n1(x-w*.44)} {n1(y-w*.12)} {x} {n1(y-w*.12)}Q{n1(x+w*.44)} {n1(y-w*.12)} {n1(x+w*.5)} {n1(y-w*.44)}z', FM); s.path(f'M{n1(x+w*.16)} {n1(y-w*.44)}Q{n1(x+w*.14)} {n1(y-w*.2)} {n1(x+w*.02)} {n1(y-w*.12)}Q{n1(x+w*.44)} {n1(y-w*.12)} {n1(x+w*.5)} {n1(y-w*.44)}z', FD); s.path(f'M{n1(x-w*.44)} {n1(y-w*.4)}Q{n1(x-w*.38)} {n1(y-w*.2)} {n1(x-w*.16)} {n1(y-w*.15)}', stroke=FL, sw=6)
    s.raw(''.join(u3(BIG[k], x + dx * w, y - dy * w, z * w / 100) for dx, dy, z, k in ((-.24, .78, .40, 1), (.06, .88, .42, 0), (.32, .74, .38, 2), (-.40, .60, .36, 0), (-.12, .63, .44, 3), (.19, .62, .42, 1), (.42, .59, .34, 0)))); s.path(rc(x - w * .54, y - w * .47, w * 1.08, w * .08), QL); s.path(rc(x + w * .2, y - w * .47, w * .34, w * .08), QD)
for x in (TX - HW1 - 40, TX + HW1 + 40): pier(x, Y1 + 40, 86, 110)
urn(TX + HW1 + 40, Y1 - 84, 104, 3)

# music rises towards the arch
def note(kind, x, y, k, col, rot=0):
    D = [ball(0, 0, 15, 11), rc(10.5, -62, 6, 63)]
    if kind == 1: D.append('M10.5 -62h6c2 18 22 20 20 44c-4 -14 -12 -20 -20 -22h-6z')
    if kind == 2: D += [ball(48, -8, 15, 11), rc(58.5, -70, 6, 63), pg((10.5, -66), (64.5, -74), (64.5, -56), (10.5, -48))]
    g = ''.join(f'<path d="{d}"/>' for d in D)
    with s.at(x, y, k, rot): s.raw(f'<g transform="translate(4 5)" fill="#2c1740" opacity=".22">{g}</g><g fill="{col}">{g}</g>')

# Chip, tonight's soloist
CX, CS = 622, 300; CY = 2116 - 247; CC = BLUE
s.chip(CX, CY, CS, mood='joy', color=CC, shoes=GOLD_, arms=False, look=(5, -5)); boater(CX, CY - 153, 318, CRIM, -7)
s.path(pg((CX, CY + 128), (CX - 62, CY + 98), (CX - 62, CY + 160)) + pg((CX, CY + 128), (CX + 62, CY + 98), (CX + 62, CY + 160)), CRIM); s.path(pg((CX, CY + 128), (CX + 62, CY + 160), (CX + 62, CY + 138)) + pg((CX, CY + 128), (CX - 62, CY + 160), (CX - 62, CY + 138)), darken(CRIM, .3)); s.path(ball(CX, CY + 128, 15, 18), lighten(CRIM, .2))
s.arm(CX - 138, CY + 46, CX - 158, CY + 172, CX - 198, CY + 104, CS, CC); s.arm(CX + 144, CY + 27, CX + 256, CY + 24, CX + 232, CY - 128, CS, CC)
with s.at(CX - 204, CY + 46, 1.7, -12): s.path('M0 -22Q-26 -36 -52 -26V16Q-26 6 0 20Q26 6 52 16V-26Q26 -36 0 -22z', '#fffaf0'); s.path('M0 -16Q-24 -30 -56 -20V22Q-24 12 0 28Q24 12 56 22V-20Q24 -30 0 -16z', VIO); s.path('M0 -16Q24 -30 56 -20V22Q24 12 0 28z', darken(VIO, .25)); s.path('M-46 -10Q-26 -14 -8 -4V14Q-26 6 -46 11zM8 -4Q28 -14 46 -10V11Q28 6 8 14z', stroke=lighten(VIO, .5), sw=3)
s.glove(CX - 200, CY + 98, CS); s.glove(CX + 232, CY - 132, CS)
for a in ((1, 770, 1650, 1.12, CRIM, -8), (2, 790, 1512, 1.12, BLUE, 4), (1, 898, 1556, .95, CRIM, 8), (3, 986, 1500, .85, VIO, 10), (1, 1034, 1424, .8, TEAL, -8), (1, 1262, 1530, 1.0, '#ffd45c', 8), (2, 1256, 1418, .74, '#fff4e0', -6)): note(*a)

def runner(x, y, k):
    """the seventh and smallest singer, late, one paw on the hat, songbook under the arm"""
    s.ellipse(x, y + 3, 66 * k, 9 * k, NIGHT, opacity=.26)
    s.path(ball(x + 132 * k, y - 12 * k, 17 * k) + ball(x + 154 * k, y - 8 * k, 12 * k) + ball(x + 116 * k, y - 6 * k, 11 * k), '#fff6ea'); s.path(f'M{n1(x+150*k)} {n1(y-120*k)}h{n1(52*k)}M{n1(x+170*k)} {n1(y-92*k)}h{n1(40*k)}', stroke='#fff6ea', sw=6 * k)
    with s.at(x, y, k, 0, True):
        s.path('M-14 -44C-34 -26 -52 -26 -72 -40', stroke=FUR, sw=23); s.path('M-66 -46C-62 -34 -74 -20 -92 -24C-102 -34 -92 -58 -80 -64C-70 -66 -66 -56 -66 -46z', FUR_L); s.path('M-94 -38h9M-90 -47h9', stroke=FUR_D, sw=3)
        s.path(fluff([(-18, -52, 8), (-58, -64, 21), (-100, -92, 29), (-144, -96, 27), (-176, -70, 17), (-188, -44, 4)], 18, 11, .72), FUR, '#7d6189', 3.4); s.path(fluff([(-34, -60, 5), (-64, -70, 12), (-102, -96, 17), (-142, -99, 15), (-168, -80, 6)], 14, 6, .72), '#46304f'); s.path('M-72 -82q-10 -4 -16 -12M-106 -104q-10 -4 -20 -2M-134 -92q-10 2 -18 8', stroke='#6d5179', sw=4.5)
        s.path('M20 -46C44 -44 54 -30 52 -10', stroke=FUR, sw=23); s.path('M36 -14C44 -20 62 -20 74 -14Q86 -8 84 2H38Q32 -6 36 -14z', FUR_L); s.path('M66 1v-7M76 1v-6', stroke=FUR_D, sw=3)
        with s.at(0, 0, 1, 7):
            s.path('M-36 -34C-54 -64 -42 -100 -20 -112H28C50 -100 56 -60 42 -34Q4 -14 -36 -34z', FUR); s.path('M-12 -30C-22 -56 -14 -86 8 -92C32 -86 36 -54 26 -30Q8 -20 -12 -30z', FUR_L)
            with s.at(16, -62, 1, -12): s.path('M-30 -24h62v46h-62z', darken(ORG, .28)); s.path('M-28 -20h58v38h-58z', '#fffaf0'); s.path('M-33 -26h62v44h-62z', ORG); s.path('M-24 -17h44v26h-44z', stroke='#ffd9a0', sw=3.6)
            s.path('M-24 -98C-44 -84 -34 -58 -4 -54', stroke=FUR, sw=17); s.path(ball(0, -53, 10.5, 10.5), FUR_L)
            squirrel_head(0, 2); s.path('M8 -88L-18 -101V-74zM8 -88L34 -101V-74z', TEAL); s.path(ball(8, -88, 7, 8), lighten(TEAL, .3)); boater(8, -190, 80, TEAL, -10)
            s.path('M36 -100C78 -104 92 -150 62 -192', stroke=FUR, sw=17); s.path('M44 -96C80 -104 94 -140 76 -178', stroke=RIM, sw=3.5); s.path(ball(57, -197, 11, 11), FUR_L); s.path('M50 -202h9M49 -196h9', stroke=FUR_D, sw=2.8)
runner(1226, 2122, .60)

# a straw hat for tips: acorns, of course
def acorn(x, y, k, rot=0):
    with s.at(x, y, k, rot): s.path('M-13 -2C-14 14 -6 22 0 27C6 22 14 14 13 -2z', '#e59a3a'); s.path('M3 -2h10C14 14 6 22 0 27C6 16 6 8 3 -2z', '#b9682a'); s.path('M-8 2q-1 8 3 13', stroke='#ffd08a', sw=3); s.path('M-17 0C-17 -13 -8 -17 0 -17C8 -17 17 -13 17 0Q0 6 -17 0z', '#7b4433'); s.path('M-13 -5q13 5 26 0M-9 -11q9 4 18 0', stroke='#a9684a', sw=2.6); s.path(rc(-2, -23, 4, 7), '#5a2f2a')
TX_, TY_ = 1010, 2150
s.ellipse(TX_ + 8, TY_ + 1, 84, 13, NIGHT, opacity=.26); s.path(f'M{TX_-46} {TY_-44}L{TX_-42} {TY_-6}a42 9 0 0 0 84 0L{TX_+46} {TY_-44}z', STRAW); s.path(f'M{TX_+18} {TY_-44}L{TX_+18} {TY_+1.5}a42 9 0 0 0 24 -7.5L{TX_+46} {TY_-44}z', STRAW_D); s.path(f'M{TX_-45.5} {TY_-38}L{TX_-43.5} {TY_-18}Q{TX_} {TY_-6} {TX_+43.5} {TY_-18}L{TX_+45.5} {TY_-38}z', CRIM)
s.path(ball(TX_, TY_ - 44, 78, 17), STRAW_D); s.path(ball(TX_, TY_ - 47, 78, 16.5), STRAW); s.path(ball(TX_, TY_ - 47, 48, 10), '#9a5a2e')
for a in ((-28, -56, 1.0, -30), (26, -56, 1.0, 24), (-2, -58, 1.1, 6), (-14, -72, 1.0, 40), (13, -74, 1.0, -16), (0, -88, .95, 12)): acorn(TX_ + a[0], TY_ + a[1], a[2], a[3])
s.path(f'M{TX_-46} {TY_-44}a48 10 0 0 0 92 0q30 -1 32 -5a78 16.5 0 0 1 -156 0q2 4 32 5z', STRAW); s.path(f'M{TX_-66} {TY_-41}a78 16 0 0 0 44 9', stroke=STRAW_L, sw=4)
acorn(1096, 2140, .95, 72); acorn(912, 2158, .9, -60)

# fallen elm leaves
def fallen(x, y, z, rot, c):
    q = [('#ffb52e', '#e08414', '#fff0b0'), ('#f2572b', '#b52b3a', '#ffb08a'), ('#ffd75a', '#e0a21e', '#fff6cf'), ('#d9304f', '#8f1f45', '#ff9aa8')][c]; e = 'M-34 0C-24 -20 -4 -24 16 -14L20 -17L22 -11L28 -11L28 -6L40 0C24 18 -8 22 -34 0z'
    with s.at(x + 3, y + 6, z / 40, rot): s.path(e, NIGHT, opacity=.2)
    with s.at(x, y, z / 40, rot): s.path(e, q[0]); s.path('M-34 0C-8 22 24 18 40 0z', q[1]); s.path('M-48 3Q-30 -1 34 0', stroke=q[2], sw=3.4); s.path('M-14 -1l10 -11M4 -1l11 -9M-12 1l10 9M6 1l10 7', stroke=q[2], sw=2.4)
for a in ((772, 2164, 32, -22, 0), (846, 2086, 22, 20, 1), (1118, 2056, 20, -36, 2), (1150, 2176, 32, 16, 3), (470, 2152, 32, 14, 1), (574, 2184, 28, -48, 2), (936, 2042, 18, 12, 3), (716, 2052, 19, -24, 0), (886, 2188, 24, 40, 2), (404, 2092, 22, -30, 0)): fallen(*a)

# ------------------------------------------------------------------ foreground: marigolds so close you could smell them
def clump(F, leaves, seed):
    r = random.Random(seed); s.raw(''.join(u3(FERN[c], x, y, k, a_) for x, y, k, a_, c in leaves)); s.raw(''.join(u3(BIG[k], x, y, z, a_) for x, y, z, k, a_ in F))
clump(((40, 2050, 1.1, 1, 8), (150, 2070, 1.0, 3, -10), (258, 2126, .86, 0, 12), (-6, 2140, 1.3, 0, 0), (96, 2150, 1.42, 1, -14), (206, 2196, 1.2, 2, 20), (20, 2222, 1.35, 3, 0), (318, 2204, .84, 1, 0)),
      ((60, 2100, 1.7, -38, 0), (130, 2060, 1.5, 12, 0), (200, 2090, 1.6, 38, 2), (270, 2150, 1.5, 48, 0), (0, 2060, 1.6, -12, 1), (330, 2210, 1.5, 58, 0), (300, 2190, 1.3, 20, 2), (170, 2150, 1.7, 26, 1), (60, 2190, 1.8, -30, 2), (350, 2214, 1.0, 82, 1)), 1)
clump(((1668, 2050, 1.05, 0, 8), (1572, 2090, .92, 3, -10), (1490, 2150, .8, 2, 12), (1700, 2140, 1.28, 1, 0), (1610, 2166, 1.36, 0, -14), (1520, 2212, 1.1, 1, 20), (1690, 2224, 1.3, 2, 0), (1428, 2212, .74, 0, 0)),
      ((1650, 2100, 1.7, 38, 0), (1580, 2060, 1.5, -12, 0), (1530, 2100, 1.5, -40, 2), (1460, 2160, 1.4, -48, 0), (1690, 2060, 1.6, 12, 1), (1400, 2212, 1.4, -58, 0), (1440, 2190, 1.2, -20, 2), (1540, 2160, 1.7, -26, 1), (1640, 2190, 1.8, 30, 2)), 2)
s.save('/home/user/sky-book/art/open-princeton.svg')
