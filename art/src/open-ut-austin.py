import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import re
u = uni('ut-austin')
s = Scene('open-ut-austin', u.palette, w=1700, h=2200, title=' '.join(u.name.split()) + ' under its GPU sky',
          desc='Dusk in Austin: the limestone clock tower glows orange above red tile roofs, a ribbon of bats streams out from under a low bridge on the lake, and Chip, in a straw hat and boots, plays guitar for the turtles at the edge of a pond under a bald cypress.')
R = random.Random(11)
PL = '#2a0f45'                                    # the darkest plum of the palette

# ---------------------------------------------------------------- small drawing helpers
def P(*a): return ' '.join(f1(v) for v in a)
def sm(pts, closed=False, k=1.0, start='M'):
    """Smooth path (Catmull-Rom as cubic curves) through the points."""
    n = len(pts); g = lambda i: pts[i % n] if closed else pts[max(0, min(n - 1, i))]
    d = start + P(*pts[0])
    for i in range(n if closed else n - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        d += 'C' + P(b[0] + (c[0] - a[0]) * k / 6, b[1] + (c[1] - a[1]) * k / 6, c[0] - (e[0] - b[0]) * k / 6, c[1] - (e[1] - b[1]) * k / 6, c[0], c[1])
    return d + ('Z' if closed else '')
def use(i, x, y, sx=1, sy=None, rot=0, fill=None):
    sy = sx if sy is None else sy
    s.raw(f'<use href="#{i}" transform="translate({f1(x)} {f1(y)})' + (f' rotate({f1(rot)})' if rot else '') + (f' scale({sx:.3g} {sy:.3g})' if (sx, sy) != (1, 1) else '') + '"' + (f' fill="{fill}"' if fill else '') + '/>')
def sym(name, body): i = f'{s._uid}-{name}'; s.defs.append(f'<g id="{i}">{body}</g>'); return i      # ids stay unique in the whole book
def ugrad(x1, y1, x2, y2, *stops):
    """Gradient fixed to the page, so that neighbouring shapes share it. stops: (offset, colour)"""
    i = s._id('u'); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + '</linearGradient>'); return f'url(#{i})'
def scal(cx, cy, rx, ry, n=11, bump=.62, ph=0.0, jit=.10, rr=None):
    """Scalloped blob: the outline of a leafy crown."""
    q = rr or R; pts = []
    for i in range(n):
        a = 2 * math.pi * (i + ph) / n; m = 1 + q.uniform(-jit, jit); pts.append((cx + rx * m * math.cos(a), cy + ry * m * math.sin(a)))
    d = 'M' + P(*pts[0])
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]; r = math.hypot(b[0] - a[0], b[1] - a[1]) * bump; d += f'A{f1(r)} {f1(r)} 0 0 1 {P(*b)}'
    return d + 'Z'

# ---------------------------------------------------------------- the glow of the evening: a dome of haze round the low sun
SX, SY = 1010, 1440                               # the sun sets here, on the horizon line
HZ = [(1190, 392, '#6b1f7e'), (1010, 336, '#96297f'), (850, 283, '#c83c78'), (700, 232, '#f0596a'), (560, 184, '#ff8357'), (430, 140, '#ffab50'), (300, 100, '#ffd067')]
def haze_y(i, x):
    rx, ry, _ = HZ[i]; q = 1 - ((x - SX) / rx) ** 2
    if q <= 0: return SY + 30
    return SY - ry * math.sqrt(q) + 9 * math.sin(x / 74 + i * 1.9) + 6 * math.sin(x / 41 + i * 2.7)

# ---------------------------------------------------------------- everything that can cover a star
TX = 430                                          # axis of the tower
CANOPY = [(1408, 1073), (1418, 1052), (1428, 1038), (1438, 1029), (1448, 1022), (1458, 1017), (1468, 1017), (1478, 1014), (1488, 1011), (1498, 1005), (1508, 998), (1518, 998), (1528, 1000), (1538, 1004), (1548, 976), (1558, 964), (1568, 960), (1578, 960), (1588, 961), (1598, 965), (1608, 968), (1618, 967), (1628, 967), (1638, 968), (1648, 973), (1658, 974), (1668, 1010), (1678, 1012), (1688, 1015), (1698, 1021), (1700, 1012)]   # measured top edge of the cypress
def lerp(pts, x):
    for (a, b), (c, d) in zip(pts, pts[1:]):
        if a <= x <= c: return b + (d - b) * (x - a) / (c - a)
    return 9999
def top_y(x):
    y = haze_y(0, x); d = abs(x - TX)
    y = min(y, 1236 + 10 * math.sin(x / 60))      # the lowest that stars go at the far left
    for hw, ty in ((40, 899), (54, 919), (56, 996), (78, 1032), (98, 1078)):
        if d <= hw: y = min(y, ty); break
    if x >= CANOPY[0][0]: y = min(y, lerp(CANOPY, x))
    return y
sky_pts = [(x, round(top_y(x), 1)) for x in range(0, 1701, 6)]
FALCON = (668, 1026, .76, 52)                     # x, y, scale, heading
def falcon_boxes():
    """Narrow boxes that hug the falcon, so that no star sits on it or crowds it."""
    x0, y0, k, r = FALCON; c, d = math.cos(math.radians(r)), math.sin(math.radians(r)); o = [(0, -80), (17, -60), (9, -38), (36, -57), (62, -58), (100, -30), (138, 32), (74, 8), (14, 26), (20, 82), (-20, 82), (-14, 26), (-74, 8), (-138, 32), (-100, -30), (-62, -58), (-36, -57), (-9, -38), (-17, -60)]
    q = [(x0 + k * (x * c - y * d), y0 + k * (x * d + y * c)) for x, y in o]; e = [(a[0] + (b[0] - a[0]) * i / 30, a[1] + (b[1] - a[1]) * i / 30) for a, b in zip(q, q[1:] + q[:1]) for i in range(30)]; out = []
    for x in range(int(min(v[0] for v in e)) - 12, int(max(v[0] for v in e)) + 12, 12):
        ys = [v[1] for v in e if x - 12 <= v[0] <= x + 24]
        if ys: out.append((x, min(ys) - 13, 12, max(ys) - min(ys) + 26))
    return out
fbox = falcon_boxes()
STAR = re.compile(r'M([\d.]+) ([\d.-]+)L[\d.-]+ [\d.-]+L[\d.-]+ ([\d.-]+)')
def covered():
    """How many stars have their middle under a neighbour of another colour."""
    st = [(X, Y, Y - T, k) for k, o in enumerate(o_ for o_ in s.out if 'data-stars' in o_) for X, T, Y in (map(float, m.groups()) for m in STAR.finditer(o))]; g = {}; n = 0
    for p_ in st: g.setdefault((int(p_[0] // 16), int(p_[1] // 16)), []).append(p_)
    for x, y, z, k in st:
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for X, Y, Z, K in g.get((int(x // 16) + a, int(y // 16) + b), ()):
                    if K > k: m, l = max(abs(x - X), abs(y - Y)), min(abs(x - X), abs(y - Y)); n += m < Z and l <= .3 * (Z - m) / .7 + .35
    return n
def sky_full_of_gpus():
    """The sky is very full, so take the first layout in which no star covers the middle of another."""
    for r in (5.8, 5.4, 5.0, 4.6):
        for off in (2, 32, 12, 31, 36, 28, *range(60)):
            n_out, n_def = len(s.out), len(s.defs)
            s.opener(u.rank, u.name, u.counts, skyline=[(x, y - off * .21) for x, y in sky_pts], sky=['#160a3c', '#4a1a72', '#a02a78'], r=r, avoid=fbox)
            if not covered(): return
            del s.out[n_out:], s.defs[n_def:]
    s.opener(u.rank, u.name, u.counts, skyline=sky_pts, sky=['#160a3c', '#4a1a72', '#a02a78'], r=4.6, avoid=fbox)
sky_full_of_gpus()

# ---------------------------------------------------------------- 1. haze, sun, Hill Country
for i, (rx, ry, col) in enumerate(HZ):
    xs = [x for x in range(-10, 1721, 24) if haze_y(i, x) < SY + 20]
    lo, hi = max(-10, SX - rx + 2), min(1712, SX + rx - 2)
    pts = [(lo, SY + 24)] * (lo > -10) + [(x, haze_y(i, x)) for x in xs] + [(hi, SY + 24)] * (hi < 1712)
    s.path(sm(pts) + f'V{SY+40}H{f1(pts[0][0])}Z', col)
s.circle(SX, SY - 22, 112, '#ffe28c'); s.circle(SX, SY - 22, 92, '#fff3bf')
def ridge(y, amp, col, seed, x0=-10, x1=1712, step=92, edge=None):
    q = random.Random(seed); pts = [(x, y + q.uniform(-amp, amp) - amp * .5 * math.sin(x / 210 + seed)) for x in range(x0, x1 + step, step)]
    d = sm(pts); s.path(d + f'V{SY+60}H{x0}Z', col)
    if edge: s.path(d, stroke=edge, sw=5)
ridge(1376, 20, '#d9487a', 3, edge='#ff7d86'); ridge(1398, 14, '#a83380', 8, edge='#d3507f'); ridge(1420, 9, '#752a79', 5)

# ---------------------------------------------------------------- 2. the lake
s.rect(-2, SY, 1704, 210, ugrad(0, SY, 0, SY + 190, (0, '#ffc065'), (.22, '#ff8c62'), (.5, '#d6507f'), (.8, '#7d3f97'), (1, '#5a4aa8')))
for k in range(30):                               # the sun's road on the water
    y = SY + 6 + k * 5.6; w = R.uniform(.35, 1) * (54 + k * 4.2); s.rect(SX + R.uniform(-16, 16) - w / 2, y, w, 3.6, '#fff0b0' if k % 3 else '#ffd873', r=1.8)
for k in range(46):
    x, y = R.uniform(690, 1700), SY + 10 + 160 * R.random(); w = R.uniform(24, 90); s.rect(x, y, w, 3.4, R.choice(['#ffd27a', '#ff9d8a', '#ff7f94', '#b06bd0']), r=1.7)

# ---------------------------------------------------------------- 3. the low bridge where the bats live
VX = 500
deck = lambda x: SY - .046 * (x - VX)
watr = lambda x: SY + .100 * (x - VX)
thick = lambda x: .024 * (x - VX)
piers = [VX + 1290 / (1 + .30 * i) for i in range(12)]; pw = lambda x: .030 * (x - VX)
q2 = lambda t, a, b, c: (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c
def far_bank():
    d = 'M690 1444V1438'; x = 690; q = random.Random(4)
    while x < 905: w = q.uniform(16, 30); d += f'a{f1(w*.55)} {f1(w*.62)} 0 0 1 {f1(w)} {f1(q.uniform(-3,3))}'; x += w
    s.path(d + 'V1444H690Z', '#4a1d63'); s.rect(690, 1442, 240, 3.5, '#ffb98c', r=1.5)
def bridge():
    xa, xb = piers[-1] - 8, 1712
    d = f'M{P(xa, deck(xa))}L{P(xb, deck(xb))}V{f1(watr(xb))}'; sof = ''; shine = ''; foot = ''
    for i in range(len(piers) - 1):
        r, l = piers[i] - pw(piers[i]) / 2, piers[i + 1] + pw(piers[i + 1]) / 2; m = (l + r) / 2
        spr = lambda x: deck(x) + (watr(x) - deck(x)) * .56
        cr = deck(m) + thick(m) * 1.5; h1, h2 = (spr(l) - cr) * 1.0, (spr(r) - cr) * 1.0
        if r < xb: d += f'L{P(r, watr(r))}V{f1(spr(r))}C{P(r, spr(r) - h2 * .62, m + (r - m) * .52, cr, m, cr)}'
        else: d += f'M{P(xb, cr + 20)}'            # the nearest arch runs off the page
        if r >= xb: d = d.rsplit('V', 1)[0] + f'V{f1(cr + 14)}Q{P((m + xb) / 2, cr, m, cr)}'
        d += f'C{P(m - (m - l) * .52, cr, l, spr(l) - h1 * .62, l, spr(l))}V{f1(watr(l))}'
        g = pw(m) * 1.05                           # the thickness of the arch, seen on the far side of every opening
        c3 = lambda t: tuple((1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * b + 3 * t * t * (1 - t) * c + t ** 3 * e for a, b, c, e in ((l, l, m - (m - l) * .52, m), (spr(l), spr(l) - h1 * .62, cr, cr)))
        A = [(x_ - 1.1 * (1 - t / 8), y_ - .9) for t in range(9) for x_, y_ in [c3(t / 8)]]; B = [(x + g * (1 - (k / 8) ** 2.4), y) for k, (x, y) in enumerate(A)][::-1]
        sof += 'M' + P(l - 1.1, watr(l)) + ''.join('L' + P(*p_) for p_ in [(l - 1.1, spr(l))] + A + B) + 'L' + P(l + g, watr(l) - g * .16) + 'Z'
        k = pw(piers[i + 1]); shine += f'M{P(l - k, watr(l - k))}V{f1(spr(l) - 2)}h{f1(k * .34)}V{f1(watr(l - k * .66))}Z'
        foot += f'M{P(l - k * 1.5, watr(l - k) + 2)}h{f1(k * 3.2)}'
    s.path(d + f'L{P(xa, watr(xa))}Z', s.grad('#93458c', '#57286f'))
    s.path(sof, '#33124f'); s.path(shine, '#d06a90')
    s.path(foot, stroke='#ffb98c', sw=3, opacity=.8)
    s.poly([(xa, deck(xa)), (xb, deck(xb)), (xb, deck(xb) + thick(xb) * .34), (xa, deck(xa) + thick(xa) * .34)], '#ffb981')
    s.poly([(xa, deck(xa) + thick(xa) * .34), (xb, deck(xb) + thick(xb) * .34), (xb, deck(xb) + thick(xb) * .66), (xa, deck(xa) + thick(xa) * .66)], '#c4557f')
    q = random.Random(23)                          # a row of people on the bridge, come to see the bats
    for x in (962, 975, 986, 1008, 1016, 1036, 1049, 1058, 1083, 1094, 1112, 1128, 1137, 1160, 1172, 1193, 1204, 1226, 1240):
        h = 30 * (x - VX) / 1200; y = deck(x) - 1; c = q.choice(('#ffd23f', '#ff8a5a', '#34cfc0', '#fff0d6', '#9aa3f2', '#ff86b4')); s.rect(x - h * .17, y - h * .74, h * .34, h * .74, c, r=h * .13); s.circle(x, y - h * .86, h * .15, q.choice(SKIN)); s.path(f'M{P(x-h*.16, y-h*.86)}A{f1(h*.16)} {f1(h*.16)} 0 0 1 {P(x+h*.16, y-h*.86)}Z', q.choice(('#2a1b34', '#5a2a2a', '#2a1b34', '#8a4b2a')))
    x = 1690                                       # rail posts
    while x > 830:
        k = (x - VX) / 1200; s.rect(x - 2 * k, deck(x) - 13 * k, 4 * k, 14 * k, '#6d2f74'); x -= 34 * k
    s.poly([(xa, deck(xa) - 13 * (xa - VX) / 1200), (xb, deck(xb) - 13), (xb, deck(xb) - 8.6), (xa, deck(xa) - 8.6 * (xa - VX) / 1200)], '#6d2f74')
far_bank(); bridge()

# ---------------------------------------------------------------- 4. the Tower, the Main Building and the halls
CR, CRL, CRM, CRS, CRD = '#ffe9c9', '#fff7e6', '#fbd6ac', '#e0a78e', '#aa647c'
RF, RFD, RFL = '#e8553d', '#ab2f42', '#ff9068'
WIN, LIT = '#5a2456', '#ffe486'

def roof(x0, x1, yt, ye, il, ir, over=14, step=13):
    """A hipped roof of red barrel tiles: ridge from x0+il to x1-ir, eaves from x0-over to x1+over."""
    a, b, c, e = x0 - over, x0 + il, x1 - ir, x1 + over
    s.poly([(a, ye), (b, yt), (c, yt), (e, ye)], RF)
    if ir > 8: s.poly([(c, yt), (e, ye), (c + (e - c) * .10, ye)], RFD)
    d = ''; n = int((e - a) / step)
    for i in range(1, n):
        x = a + (e - a) * i / n; t = (x - a) / (e - a); top = b + (c - b) * t; d += f'M{P(top, yt + 2)}L{P(x, ye - 1)}'
    s.path(d, stroke=mix(RF, RFD, .55), sw=2.6, cap='butt')
    s.rect(b - 2, yt - 3, c - b + 4, 6, RFL, r=3)
    d = f'M{P(a, ye)}'
    for i in range(n): d += f'q{f1((e-a)/n/2)} {f1(6)} {f1((e-a)/n)} 0'
    s.path(d + f'V{f1(ye-4)}H{f1(a)}Z', RFL)

def tower(X):
    T, B, L = 1116, 1444, X - 80
    s.rect(L, T, 160, B - T, ugrad(0, T, 0, B, (0, '#ff9436'), (.25, '#ffb25c'), (.62, '#ffd59e'), (1, CR)))
    s.rect(X + 54, T, 26, B - T, ugrad(0, T, 0, B, (0, '#c94a20'), (.3, '#d8743f'), (1, '#cf917c')))
    s.rect(L, T, 6, B - T, ugrad(0, T, 0, B, (0, '#ffd17c'), (1, CRL)))
    q = random.Random(2); d = ''
    for _ in range(34):
        x = q.choice([L + q.uniform(10, 26), X + q.uniform(-22, -15), X + q.uniform(10, 16)]); y = T + 14 + q.randrange(26) * 12; d += f'M{P(x, y)}h{f1(q.uniform(5, 11))}'
    s.path(d, stroke='#e08a4a', sw=2.4, opacity=.7)
    for cx in (-32, 0, 32):                        # three long strips of windows
        s.rect(X + cx - 9.5, T + 12, 19, B - T - 12, ugrad(0, T, 0, B, (0, '#c9531f'), (.5, '#d9864c'), (1, '#dca184')))
        for j in range(13):
            y = T + 18 + j * 24; lit = (j * 5 + (cx + 32) // 32 * 4 + j // 3) % 7 in (0, 2, 3)
            s.rect(X + cx - 7, y, 14, 15, '#fff0a0' if lit else WIN); s.rect(X + cx - 1, y, 2, 15, '#c9531f' if lit else '#8a4a6a'); s.rect(X + cx - 7, y + 17, 14, 4.5, '#ffcf5a')
    # observation deck: a parapet in shadow, with the light shining up behind it
    s.rect(X - 80, T, 160, 7, '#b4431f'); s.rect(X - 86, T - 10, 172, 11, '#ffdc92'); s.rect(X + 52, T - 10, 34, 11, '#f0a04e')
    s.rect(X - 79, T - 34, 158, 24, '#b9472b')
    for k in range(5): s.rect(X - 74 + k * 30, T - 29, 27, 14, '#d0592f'); s.rect(X - 74 + k * 30, T - 29, 27, 3, '#ec7d3f')
    s.rect(X - 81, T - 38, 162, 5, '#ffb65a')
    def tier(hw, y0, y1, c0, c1, d0, d1, f=.62):
        s.rect(X - hw, y0, 2 * hw, y1 - y0, ugrad(0, y0, 0, y1, (0, c0), (1, c1))); s.rect(X + hw * f, y0, hw * (1 - f), y1 - y0, ugrad(0, y0, 0, y1, (0, d0), (1, d1)))
    tier(64, 1046, 1079, '#ff8b33', '#ffe98e', '#cf4f1f', '#f59a3c')
    s.rect(X - 67, 1042, 134, 5, '#ffcf78'); s.rect(X + 40, 1042, 27, 5, '#e88a3c')
    for dx in (-60, 60): s.path(f'M{P(X+dx-5, 1042)}q-3 -7 2 -9q-2 -5 3 -8q5 3 3 8q5 2 2 9Z', '#ffc163')
    tier(43, 1004, 1042, '#ff8d38', '#ffd984', '#cc4d20', '#e98236')
    # the broken pediment and the gold rimmed clock
    s.poly([(X - 37, 1042), (X - 37, 1027), (X - 14, 1010), (X + 14, 1010), (X + 37, 1027), (X + 37, 1042)], '#c4481f')
    s.path(f'M{P(X-38, 1026)}L{P(X-13, 1008)}', stroke='#ffdc92', sw=5); s.path(f'M{P(X+38, 1026)}L{P(X+13, 1008)}', stroke='#ff9d4a', sw=5)
    s.path(f'M{P(X-8, 1016)}q-4 -8 1 -13q7 -6 14 0q5 5 1 13Z', '#ffdc92')
    s.circle(X, 1044, 29, '#8f2f1c'); s.circle(X, 1044, 27, '#ffc933'); s.circle(X, 1044, 21, '#fffbe6')
    s.path(f'M{P(X+4, 1024)}A21 21 0 0 1 {P(X+10, 1062)}A30 30 0 0 0 {P(X+4, 1024)}Z', '#ffe9b0')
    d = ''.join(f'M{P(X+math.sin(a)*16.5, 1044-math.cos(a)*16.5)}L{P(X+math.sin(a)*19.5, 1044-math.cos(a)*19.5)}' for a in [k * math.pi / 6 for k in range(12)]); s.path(d, stroke='#8f2f1c', sw=2.6)
    a, b = math.radians(246), math.radians(60); s.line(X, 1044, X + math.sin(a) * 9.5, 1044 - math.cos(a) * 9.5, PL, 4); s.line(X, 1044, X + math.sin(b) * 14.5, 1044 - math.cos(b) * 14.5, PL, 3); s.circle(X, 1044, 2.6, PL)
    # belfry: open between the corner columns, bells inside
    s.rect(X - 42, 994, 84, 10, '#ffdc92'); s.rect(X + 26, 994, 16, 10, '#ea8c3c')
    s.rect(X - 24, 934, 48, 60, '#4d1a3a')
    for bx, by, k in ((-13.2, 952, 1), (0, 962, 1.15), (13.2, 952, 1)):
        s.path(f'M{P(X+bx-8*k, by+13*k)}q2.6 -3 3 -8q.8 -7 5 -7t5 7q.4 5 3 8Z', '#ffc94a')
    for cx, w in ((-37, 9), (-20.5, 6.6), (-6.7, 5.6), (6.7, 5.6), (20.5, 6.6), (37, 9)):
        s.rect(X + cx - w / 2, 936, w, 58, ugrad(0, 936, 0, 994, (0, '#ffa246'), (1, '#ffe79c'))); s.rect(X + cx + w * .16, 936, w * .34, 58, '#d9602a')
        s.rect(X + cx - w / 2 - 1.5, 934, w + 3, 4, '#ffd284'); s.rect(X + cx - w / 2 - 1.5, 990, w + 3, 4, '#ffd284')
    s.rect(X - 45, 921, 90, 13, '#ffb24f'); s.rect(X + 26, 921, 19, 13, '#d9602a'); s.rect(X - 47, 918, 94, 4.5, '#ffe3a0'); s.rect(X - 45, 931, 90, 3, '#c4481f')
    s.poly([(X - 34, 918), (X - 34, 910), (X - 22, 903), (X + 22, 903), (X + 34, 910), (X + 34, 918)], '#ff9a3c'); s.poly([(X + 20, 918), (X + 12, 903), (X + 22, 903), (X + 34, 910), (X + 34, 918)], '#cc4d20'); s.rect(X - 22, 901, 44, 3.5, '#ffd27a')

def mainb(X):
    L, Q, G = X - 256, X + 256, 1738
    # attic storey with terra cotta panels, behind a balustrade
    s.rect(L + 4, 1468, 504, 44, CRM); s.rect(L + 10, 1476, 492, 30, '#de6f4b')
    for i in range(7):
        x = X + (i - 3) * 68; s.rect(x - 15, 1470, 30, 40, CRM); s.rect(x - 9, 1477, 18, 27, LIT if i in (1, 2, 5) else WIN); s.rect(x - 1.2, 1477, 2.4, 27, CRM)
        if i < 6: s.rect(x + 19, 1481, 30, 20, 'none', r=8, stroke='#f59a72', sw=2.4)
    s.rect(L + 2, 1466, 508, 7, '#8f3a4c')
    roof(L, Q, 1436, 1467, 84, 84, 16)
    # main storey
    s.rect(L, 1530, 512, 132, ugrad(0, 1530, 0, 1662, (0, CRM), (.35, CR), (1, CR)))
    s.rect(L - 2, 1506, 516, 24, '#c9867e'); d = ''.join(f'M{f1(L+4+k*8.07)} 1511V1527' for k in range(63)); s.path(d, stroke=CR, sw=4.4, cap='butt')
    for i in range(8): x = X + (i - 3.5) * 68; s.rect(x - 7, 1505, 14, 25, CRL); s.rect(x + 3, 1505, 4, 25, CRS)
    s.rect(L - 3, 1503, 518, 5, CRL)
    s.rect(L - 10, 1528, 532, 10, CRL); s.rect(L - 6, 1538, 524, 5, CRS); s.rect(L, 1553, 512, 3, CRS)
    for i in range(8):
        x = X + (i - 3.5) * 68; x = min(max(x, L + 9), Q - 9); s.rect(x - 7, 1556, 14, 104, CRL); s.rect(x + 3.5, 1556, 3.5, 104, CRS); s.rect(x - 9.5, 1553, 19, 6, CRL)
    for i in range(7):
        x = X + (i - 3) * 68; s.rect(x - 16, 1590, 32, 66, CRL); s.rect(x + 16, 1593, 3.2, 63, CRS); lit = i in (0, 2, 3, 5, 6)
        s.rect(x - 11, 1595, 22, 60, s.grad('#ffd35f', '#fff0a6') if lit else WIN); c = '#c4703f' if lit else '#8a5a86'; s.rect(x - 1.4, 1595, 2.8, 60, c)
        for y in (1609, 1624, 1639): s.rect(x - 11, y, 22, 2.6, c)
        if i in (1, 2, 4, 5): s.ellipse(x, 1574, 10, 8, CRS); s.ellipse(x - 1, 1573, 8.5, 6.6, CRL); s.ellipse(x, 1574, 4.4, 3.4, '#f0b48a')
    s.path(f'M{P(X-22, 1589)}L{P(X, 1578)}L{P(X+22, 1589)}Z', CRL); s.path(f'M{P(X-10, 1578)}q-7 -14 0 -21q10 -7 20 0q7 7 0 21q-10 6 -20 0Z', '#e9a773'); s.path(f'M{P(X-7, 1575)}q-5 -10 0 -15q7 -5 14 0q5 5 0 15q-7 4 -14 0Z', CRL)
    # balcony, ground storey of rough stone and seven glowing arches
    s.rect(L, 1662, 512, G - 1662, ugrad(0, 1662, 0, G, (0, '#f8cfa4'), (1, '#f0bb92')))
    s.path(''.join(f'M{L} {y}H{Q}' for y in (1676, 1689, 1702, 1715, 1727)), stroke='#dda07f', sw=2.4, cap='butt')
    q = random.Random(5); s.path(''.join(f'M{f1(L+8+q.random()*494)} {y}v13' for y in (1676, 1689, 1702, 1715) for _ in range(13)), stroke='#dda07f', sw=2.2, cap='butt')
    for i in range(7):
        x = X + (i - 3) * 68; arch = lambda w, t: f'M{P(x-w, G)}V{f1(t+w)}A{w} {w} 0 0 1 {P(x+w, t+w)}V{G}Z'
        s.path(arch(27, 1667), CRL); s.path(f'M{P(x+21, G)}V{f1(1694)}A21 21 0 0 0 {P(x+4, 1673.4)}L{P(x+6, 1667.6)}A27 27 0 0 1 {P(x+27, 1694)}V{G}Z', CRS)
        s.path(arch(21, 1673), s.grad('#ffcf52', '#ff9f40')); s.path(f'M{P(x-21, G)}V1694A21 21 0 0 1 {P(x-10, 1675.5)}Q{P(x-14, 1700, x-13, G)}Z', '#e2672f')
        s.rect(x - 7, 1708, 15, G - 1708, '#7a2f3e'); s.rect(x - 5, 1711, 5, 20, '#ffe08a')
        if i % 2: s.circle(x + 1, 1690, 8, '#ffe9a0', opacity=.55); s.circle(x + 1, 1690, 4.6, '#fffbe0')
    s.rect(L - 4, 1657, 520, 7, CRL); s.rect(L, 1664, 512, 3.5, CRS)
    s.rect(X - 106, 1660, 212, 5, '#54264f'); s.rect(X - 104, 1642, 208, 3.4, '#54264f'); s.path(''.join(f'M{f1(X-103+k*8.95)} 1643V1661' for k in range(24)), stroke='#54264f', sw=2.6, cap='butt')
    s.poly([(Q - 24, 1540), (Q, 1540), (Q, G), (Q - 24, G)], '#b9687c', opacity=.30)
    for k in range(4): s.rect(X - 168 - 9 * k, G + 6.5 * k, 336 + 18 * k, 7, CRL if k % 2 == 0 else '#e6b795')

def wing(x0, x1, yt, G, n, over=10, il=8, ir=60, shade=0.0):
    c = mix(CR, '#d99a92', shade); m = mix(CRM, '#c98590', shade); s.rect(x0, yt, x1 - x0, G - yt, c); s.rect(x0, G - 66, x1 - x0, 66, m)
    s.rect(x0, yt, x1 - x0, 6, '#9a4456'); s.rect(x0, G - 70, x1 - x0, 5, mix(CRL, '#d99a92', shade)); w = (x1 - x0) / n
    for i in range(n):
        x = x0 + w * (i + .5); lit = (i * 3 + n) % 4 != 1
        s.rect(x - 12, yt + 22, 24, G - yt - 108, mix(CRL, '#d99a92', shade)); s.rect(x - 8.5, yt + 26, 17, G - yt - 116, '#ffd96f' if lit else WIN); s.rect(x - 1.2, yt + 26, 2.4, G - yt - 116, '#c4703f'); s.rect(x - 8.5, yt + 26 + (G - yt - 116) * .45, 17, 2.4, '#c4703f')
        s.path(f'M{P(x-12, G)}V{f1(G-34)}a12 12 0 0 1 24 0V{G}Z', '#ffb84c' if lit else WIN)
    roof(x0, x1, yt - 34, yt + 1, il, ir, over)

def battle_hall():
    """The old library at the left: huge round windows under a wide painted eave."""
    x1, G = 150, 1790
    s.rect(-10, 1602, x1 + 10, G - 1602, CR); s.rect(-10, 1724, x1 + 10, G - 1724, '#f3c39b'); s.rect(-10, 1718, x1 + 14, 7, CRL); s.rect(x1 - 20, 1602, 20, G - 1602, '#dba08c')
    s.path(''.join(f'M-10 {y}H{x1}' for y in (1738, 1752, 1766)), stroke='#dda07f', sw=2.4, cap='butt')
    for x in (22, 94):
        s.path(f'M{P(x-32, 1716)}V1650A32 32 0 0 1 {P(x+32, 1650)}V1716Z', '#dd6b47'); s.path(f'M{P(x-26, 1716)}V1650A26 26 0 0 1 {P(x+26, 1650)}V1716Z', CRL)
        s.path(f'M{P(x-21, 1716)}V1650A21 21 0 0 1 {P(x+21, 1650)}V1716Z', s.grad('#ffc84f', '#fff0a6')); s.path(f'M{P(x-7, 1716)}V1631M{P(x+7, 1716)}V1631M{P(x-21, 1650)}H{x+21}M{P(x-21, 1682)}H{x+21}', stroke='#c4703f', sw=2.8, cap='butt')
        s.rect(x - 13, 1742, 26, 30, WIN); s.rect(x - 13, 1742, 26, 4, CRL); s.rect(x - 1.4, 1744, 2.8, 28, CRM)
    s.rect(-10, 1592, x1 + 34, 12, '#7a2f4c')
    for k in range(12): s.rect(-6 + k * 15.5, 1592, 8, 11, ['#2ec4b6', '#ffd23f', '#ff7a5a'][k % 3])
    roof(-60, x1, 1536, 1593, 10, 70, 32, 15)

def shore(x): return lerp([(-10, 1722), (860, 1650), (960, 1624), (1080, 1612), (1200, 1618), (1330, 1610), (1450, 1598), (1580, 1604), (1720, 1594)], x)
LAWN = ugrad(0, 1600, 0, 1990, (0, '#a5da62'), (.30, '#5cbf65'), (.62, '#2fa06b'), (1, '#1f7f66'))
xs = list(range(860, 1721, 43)); s.path('M-10 1722L860 1650' + sm([(x, shore(x)) for x in xs], start='L') + 'V2204H-10Z', LAWN)
s.path(sm([(x, shore(x) + 2) for x in xs]), stroke='#ffe07a', sw=5)
s.path('M880 1690C1010 1642 1180 1660 1330 1652S1610 1630 1712 1640V1716C1560 1690 1420 1730 1250 1716S980 1716 880 1746Z', '#8bd163', opacity=.75)
s.path('M860 1800C1020 1748 1200 1772 1380 1752S1620 1726 1712 1742V1846C1560 1822 1420 1868 1240 1852S1000 1822 860 1850Z', '#48b169')
wing(676, 884, 1546, 1752, 4, shade=.35)
wing(60, 180, 1540, 1746, 2, shade=.35, ir=4)
tower(TX); mainb(TX); battle_hall()

# ---------------------------------------------------------------- 5. the lawns, the live oaks, people going home
s.path('M-10 1790C60 1786 120 1790 172 1786C230 1774 250 1766 262 1764H600C660 1764 720 1764 890 1752L900 1840L-10 1870Z', LAWN)
PATHC = '#ffe2bb'
s.path('M250 1764H610C690 1770 780 1776 860 1796C970 1822 1060 1872 1130 2010L980 2030C940 1920 880 1868 800 1846C720 1826 610 1822 520 1822C380 1822 240 1828 90 1812C60 1808 0 1806 -10 1806V1790C80 1788 200 1782 250 1764Z', PATHC)
s.path('M-10 1806C60 1808 90 1812 90 1812C240 1828 380 1822 520 1822C610 1822 720 1826 800 1846C880 1868 940 1920 980 2030L964 2034C926 1928 868 1878 794 1856C716 1836 610 1831 520 1831C380 1831 240 1837 88 1821C50 1816 20 1815 -10 1815Z', '#d79a86')
q = random.Random(8); s.path(''.join(f'M{P(x, y)}l{f1(q.uniform(10,26))} {f1((x-560)*.012)}' for x, y in [(q.uniform(60, 860), q.uniform(1774, 1816)) for _ in range(60)] if (y > 1786 or 270 < x < 640) and y < 1812 and y > 1770 + max(0, x - 640) * .11), stroke='#e9bd97', sw=2.4)

def oak(x, y, w, h, seed, dark='#1b5a4c', mid='#2a8858', lite='#58b459', hi='#b3dc62'):
    """A live oak: a short trunk, long bent limbs and a wide, low crown."""
    q = random.Random(seed); cy = y - h * .64; rx, ry = w / 2, h * .34; tk = '#6a2f46'
    s.ellipse(x + w * .04, y + 3, w * .42, h * .045, '#176050', opacity=.55)
    for a, b, c, e, sw in ((-.30, -.52, -.36, -.62, .055), (-.12, -.5, -.14, -.74, .06), (.10, -.48, .12, -.72, .06), (.26, -.44, .37, -.60, .055)):
        s.path(f'M{P(x+a*w*.12, y-h*.10)}C{P(x+a*w*.3, y-h*.30, x+a*w*.8, y+h*b*.72, x+c*w, y+h*e)}', stroke=tk, sw=w * sw)
    s.path(f'M{P(x-w*.075, y+4)}C{P(x-w*.05, y-h*.10, x-w*.055, y-h*.18, x-w*.07, y-h*.30)}L{P(x+w*.07, y-h*.30)}C{P(x+w*.055, y-h*.18, x+w*.05, y-h*.10, x+w*.09, y+4)}Z', tk)
    s.path(f'M{P(x-w*.055, y+2)}C{P(x-w*.03, y-h*.10, x-w*.035, y-h*.18, x-w*.05, y-h*.29)}', stroke='#a95f5c', sw=w * .02)
    s.path(scal(x, cy, rx, ry, 17, jit=.07, rr=q), dark)
    cl = [(-.30, .04, .23, .50), (.02, -.22, .30, .58), (.31, .06, .21, .48), (-.05, .32, .25, .42), (.20, -.10, .22, .46)]
    for a, b, c, e in cl: s.path(scal(x + a * w, cy + b * ry, c * w, e * ry, 11, jit=.09, rr=q, ph=q.random()), mid)
    for a, b, c, e in cl[:3] + cl[4:]: s.path(scal(x + a * w - w * .025, cy + b * ry - ry * .16, c * w * .66, e * ry * .60, 9, jit=.09, rr=q, ph=q.random()), lite)
    put = []
    for col, grp, dy, n in ((mix(mid, dark, .55), cl, .30, int(w / 11)), (mix(lite, hi, .62), cl[:3] + cl[4:], -.22, int(w / 9))):
        d = ''
        for _ in range(n * 3):
            a, b, c, e = q.choice(grp); r = q.random() ** .5; g = q.uniform(0, 6.28); z = w * q.uniform(.018, .030); X, Y = x + a * w + math.cos(g) * r * c * w * .62, cy + b * ry + math.sin(g) * r * e * ry * .50 + ry * dy * e * 1.6
            if all(abs(X - m) > w * .062 or abs(Y - v) > w * .034 for m, v in put): put.append((X, Y)); d += f'M{P(X-z, Y)}a{f1(z)} {f1(z)} 0 0 1 {f1(z*1.9)} 0'
        s.path(d, stroke=col, sw=3)

def lamp(x, y, h):
    s.rect(x - h * .018, y - h, h * .036, h, PL); s.rect(x - h * .05, y - h * .04, h * .10, h * .04, PL, r=2); s.rect(x - h * .045, y - h * .94, h * .09, h * .03, PL)
    s.circle(x, y - h - h * .04, h * .18, '#ffe28a', opacity=.30); s.circle(x, y - h - h * .04, h * .082, '#fff3b8')

def person(x, y, h, shirt, skin, hair, pants='#3a2a6b', bag=None, face=1, walk=.16, longhair=False):
    """A small walker, h units tall, feet at x,y."""
    hd = h * .105
    s.ellipse(x + h * .06, y, h * .24, h * .035, '#6b3a4a', opacity=.35)
    s.path(f'M{P(x, y-h*.46)}L{P(x-h*walk, y-h*.02)}M{P(x, y-h*.46)}L{P(x+h*walk, y-h*.02)}', stroke=pants, sw=h * .10)
    if bag: s.rect(x - face * h * .20 - h * .075, y - h * .79, h * .15, h * .27, bag, r=h * .05)
    s.rect(x - h * .115, y - h * .82, h * .23, h * .40, shirt, r=h * .09); s.path(f'M{P(x+h*.02, y-h*.74)}L{P(x+face*h*.13, y-h*.56)}L{P(x+face*h*.20, y-h*.48)}', stroke=darken(shirt, .18), sw=h * .062)
    if longhair: s.rect(x - face * h * .055 - h * .075, y - h * .97, h * .15, h * .23, hair, r=h * .06)
    s.circle(x, y - h * .90, hd, skin); s.path(f'M{P(x-hd*1.02, y-h*.89)}A{f1(hd*1.03)} {f1(hd*1.03)} 0 0 1 {P(x+hd*1.02, y-h*.89)}Q{P(x+face*hd*.2, y-h*.955, x-face*hd*.35, y-h*.93)}Q{P(x-face*hd*.7, y-h*.90, x-hd*1.02 if face > 0 else x+hd*1.02, y-h*.86)}Z', hair)

def drift(cx, cy, rx, ry, n, seed):
    """A patch of bluebonnets in the grass."""
    q = random.Random(seed); lay = [[], [], []]
    for _ in range(n): a, r = q.uniform(0, 6.28), q.random() ** .5; lay[q.choice((0, 0, 1, 1, 2))].append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    s.ellipse(cx, cy + 1, rx * 1.02, ry * 1.05, '#2f9a5c', opacity=.55)
    for pts, c, w, h in zip(lay, ('#4256e6', '#6f86ff', '#f2f4ff'), (6, 6, 3.4), (7, 7, 2)): s.path(''.join(f'M{P(x, y)}v{f1(-h)}' for x, y in sorted(pts, key=lambda v: v[1])), stroke=c, sw=w)
for d_ in ((958, 1742, 74, 13, 90, 1), (1062, 1690, 60, 8, 50, 2), (1372, 1676, 46, 8, 46, 3), (1540, 1660, 40, 7, 40, 5), (1530, 1770, 34, 9, 40, 6)): drift(*d_)
# two friends on a blanket, watching the bats
s.poly([(908, 1682), (992, 1676), (1006, 1692), (916, 1700)], '#d7365e'); s.path('M926 1681L934 1698M948 1679.6L958 1696M970 1678L982 1694', stroke='#ffb0a0', sw=3)
for x, c, sk, hr, sg in ((938, '#ffd23f', SKIN[1], '#5a2a2a', 1), (972, '#2ec4b6', SKIN[3], '#241433', -1)):
    s.path(f'M{P(x-12, 1688)}C{P(x-13, 1672, x-9, 1662, x, 1662)}C{P(x+9, 1662, x+13, 1672, x+12, 1688)}Z', c); s.circle(x, 1653, 7.6, sk); s.path(f'M{P(x-8, 1655)}A8 8 0 0 1 {P(x+8, 1655)}Q{P(x+6, 1660, x, 1660)}Q{P(x-6, 1660, x-8, 1655)}Z', hr)
s.path('M978 1669L987 1660', stroke='#22a69a', sw=6.4); s.path('M987 1660L995 1649', stroke=SKIN[3], sw=4); s.circle(996.4, 1647, 3, SKIN[3])
oak(764, 1766, 246, 196, 21); oak(212, 1776, 128, 122, 5)
for k in range(9): s.path(scal(270 + k * 14 if k < 4 else 516 + (k - 4) * 14, 1750, 11, 9, 7, rr=random.Random(k)), '#2a8858' if k % 2 else '#3fa35c')
lamp(300, 1796, 84); lamp(566, 1796, 84)
person(392, 1800, 46, '#ff6b5a', SKIN[0], '#2a1b34', bag='#2ec4b6'); person(420, 1803, 45, '#5b7bff', SKIN[1], '#7a3b2a', bag=None, face=-1, longhair=True)
person(628, 1808, 50, '#ffd23f', SKIN[2], '#2a1b34', bag='#d7365e', face=-1); person(110, 1812, 52, '#2ec4b6', SKIN[4], '#c56a2f', pants='#5a2456', bag='#ff8a3d')

def bicycle(x, y, k, col, shirt, skin, hair):
    with s.at(x, y, k):
        for cx in (-19, 19): s.circle(cx, -13, 12, 'none', stroke=PL, sw=3); s.circle(cx, -13, 2.4, PL)
        s.path('M-19 -13L-6 -32L14 -32L-1 -13ZM-19 -13H-1M14 -32L19 -13M12 -39L14 -32M12 -39L18 -41', stroke=col, sw=3.2); s.path('M-10 -36H-1', stroke=PL, sw=4)
        s.path('M-5 -38L5 -26L0 -11', stroke='#3a2a6b', sw=6); s.path('M-6 -40L4 -62', stroke=shirt, sw=11); s.path('M3 -58L15 -41', stroke=darken(shirt, .18), sw=4.4); s.circle(8, -71, 7, skin); s.path('M1 -71a7.4 7.4 0 0 1 14.6 -1Q9 -76 1 -71Z', hair)
bicycle(700, 1830, .84, '#ff5a4f', '#a36bff', SKIN[3], '#241433')

# paddlers on the lake, out to watch the bats
def kayak(x, y, k, col, shirt, skin, hat='#ffe3a3', flip=False):
    with s.at(x, y, k, 0, flip):
        s.ellipse(0, 9, 58, 5, '#5a2f86', opacity=.45); s.path('M-13 -4q0 -22 13 -22t13 22Z', shirt); s.circle(0, -35, 9, skin); s.path('M-13 -39Q0 -36 13 -39Q8 -42 7 -48Q0 -52 -7 -48Q-8 -42 -13 -39Z', hat)
        s.path('M-34 -34L30 -6', stroke='#5a2a3c', sw=3.4); s.ellipse(-37, -35.5, 8, 4.4, '#ffd23f'); s.ellipse(33, -4.6, 8, 4.4, '#ffd23f')
        s.path('M-60 -7Q0 3 60 -7Q40 13 0 13T-60 -7Z', col); s.path('M-60 -7Q0 3 60 -7Q50 -1 0 1T-60 -7Z', lighten(col, .45)); s.path('M-52 17H-20M4 19H46', stroke='#ffd27a', sw=2.6)
kayak(946, 1560, .74, '#2ec4b6', '#ff5a4f', SKIN[1]); kayak(1392, 1578, .92, '#ffcf33', '#5b7bff', SKIN[0], '#ff8a60', flip=True)

# ---------------------------------------------------------------- 6. the turtle pond and the creek
WATER = ugrad(0, 1840, 0, 2200, (0, '#4fd8c0'), (.18, '#1fb1ad'), (.45, '#1287a0'), (.75, '#115f8a'), (1, '#173f78'))
CREEK = [(1440, 1597, 26), (1478, 1636, 32), (1482, 1680, 44), (1446, 1730, 50), (1408, 1784, 66), (1412, 1848, 74), (1446, 1914, 104), (1478, 1990, 150), (1490, 2090, 260)]
def creek(grow, fill):
    q = random.Random(9); L_, R_ = [(x - w * .5 - grow * q.uniform(.5, 1.4), y) for x, y, w in CREEK], [(x + w * .5 + grow * q.uniform(.5, 1.4), y) for x, y, w in CREEK]
    s.path(sm(L_) + sm(R_[::-1], start='L') + 'Z', fill)
def rock(x, y, w, ry, d, seed, top='#ffe8cc', front='#d79f92', dark='#9a6480', n=16, wet=None, moss=False):
    """A block of layered limestone: pale top, rough front, a darker right side."""
    q = random.Random(seed); pts = []; half = n // 2
    for i in range(n):
        a = 2 * math.pi * (i + (q.uniform(-.24, .24) if i % half else 0)) / n; m = 1 + (q.uniform(-.10, .06) if i % half else 0); pts.append((x + w / 2 * m * math.cos(a), y + ry * m * math.sin(a)))
    low = pts[:half + 1]; base = [(x + (a - x) * q.uniform(.95, 1.0), b + d * q.uniform(.84, 1.10)) for a, b in low]; ln = mix(front, dark, .75)
    at_ = lambda i, f: (low[i][0] + (base[i][0] - low[i][0]) * f, low[i][1] + (base[i][1] - low[i][1]) * f)
    if wet: s.path(sm([(x + (a - x) * 1.05, b + 6) for a, b in base]), stroke=wet, sw=5, opacity=.75)
    s.poly(low + base[::-1], front); k = max(2, n // 5); s.poly(low[:k + 1] + base[:k + 1][::-1], dark)
    for f in ((.34, .68) if d > 34 else (.5,)):
        d1_ = d2_ = ''; pen = False
        for i in range(half + 1):
            a, b = at_(i, f + q.uniform(-.06, .06)); on = q.random() < .80
            d1_ += ('L' if pen else 'M') + P(a, b); d2_ += (('L' if pen else 'M') + P(a, b + 4.5)) if i >= k else ''; pen = on
        s.path(d2_, stroke=lighten(front, .30), sw=3) if d2_.startswith('M') else None; s.path(d1_, stroke=ln, sw=3.6)
    for _ in range(max(1, int(w / 150))): i = q.randrange(k + 1, half); a, b = at_(i, q.choice((.02, .36))); s.path(f'M{P(a, b)}l{f1(q.uniform(-7, 7))} {f1(d*.17)}l{f1(q.uniform(-6, 6))} {f1(d*.13)}', stroke=ln, sw=3)
    s.poly(pts, top); s.path('M' + 'L'.join(P(a, b - 1.4) for a, b in low[::-1]), stroke='#fff8ea', sw=3.6, cap='butt')
    d_ = ''
    for _ in range(int(w / 70)):
        a, r = q.uniform(0, 6.28), q.uniform(.15, .72); d_ += f'M{P(x+w/2*r*math.cos(a), y+ry*r*math.sin(a))}l{f1(q.uniform(12, 30))} {f1(q.uniform(-3, 3))}'
    s.path(d_, stroke=mix(top, front, .55), sw=3)
    if moss:
        for _ in range(3): a = q.uniform(3.5, 5.9); s.ellipse(x + w * .40 * math.cos(a), y + ry * .72 * math.sin(a), q.uniform(16, 30), ry * .13, '#8cc963')
TUFT = sym('tuft', '<path d="M-1 4Q-9 -11 -21 -19Q-6 -14 3 3ZM-2 4Q-7 -16 -10 -31Q0 -18 3 4ZM-2 4Q1 -20 5 -36Q8 -18 3 4ZM-2 4Q5 -15 17 -27Q12 -10 2 4ZM-2 3Q9 -10 25 -14Q13 -4 1 4Z"/>')
def tufts(pts, k=1, cols=('#2b9560', '#58b95c', '#1f7f5c')):
    q = random.Random(len(pts) + int(pts[0][0]))
    for x, y in pts: use(TUFT, x, y, k * q.uniform(.75, 1.2) * q.choice((-1, 1)), k * q.uniform(.75, 1.2), 0, q.choice(cols))

creek(8, '#23926a')
creek(0, ugrad(0, 1600, 0, 2200, (0, '#ffa27a'), (.09, '#ff8f9c'), (.21, '#7fd3cd'), (.40, '#4fd8c0'), (.51, '#1fb1ad'), (.67, '#1287a0'), (.85, '#115f8a'), (1, '#173f78')))
q = random.Random(77); d = ''
for i in range(26):
    f = q.random() ** .8 * (len(CREEK) - 2.3); j = int(f); x = CREEK[j][0] + (CREEK[j+1][0] - CREEK[j][0]) * (f - j); y = CREEK[j][1] + (CREEK[j+1][1] - CREEK[j][1]) * (f - j); w = CREEK[j][2] + (CREEK[j+1][2] - CREEK[j][2]) * (f - j); a = w * q.uniform(.14, .34); d += f'M{P(x + q.uniform(-.40, .38) * w - a * .5, y)}q{f1(a*.5)} {f1(-w*.05)} {f1(a)} 0'
s.path(d, stroke='#d8fff2', sw=3.2, opacity=.85)
for x, y, w, sd in ((1452, 1650, 26, 1), (1507, 1668, 30, 2), (1424, 1722, 32, 3), (1376, 1782, 40, 4), (1452, 1800, 36, 5), (1372, 1852, 46, 6), (1470, 1872, 52, 7), (1392, 1906, 58, 8), (1516, 1950, 66, 9)): rock(x, y, w, w * .17, w * .28, sd, n=10)
tufts([(1430, 1646), (1500, 1640), (1520, 1700), (1410, 1746), (1356, 1812), (1476, 1790), (1356, 1880), (1494, 1862), (1500, 1908)], .9)
BANK = [(-10, 1862), (110, 1846), (280, 1842), (450, 1850), (620, 1862), (760, 1884), (872, 1922), (944, 1978), (985, 2040)]
s.path(sm([(x + 4, y - 9) for x, y in BANK]) + 'L985 2210H-10Z', '#1f8a62')
s.path(sm(BANK) + 'L1360 2082L1620 2082L1712 2070V2204H-10Z', WATER)
# the tower and the evening sky, broken up on the water
q = random.Random(12); d1 = d2 = d3 = d4 = ''
for k in range(26):
    y = 1862 + k * 10.6; f = 1 - k / 30
    for _ in range(2): d1 += f'M{P(TX+q.uniform(-70, 40), y)}h{f1(q.uniform(26, 78))}'
    if k < 9:
        for _ in range(5): d2 += f'M{P(q.uniform(190, 640), y+4)}h{f1(q.uniform(18, 60)*f)}'
wet_ = lambda x, y, w: (y > lerp(BANK, x) + 14 if x < 980 else y > 2110)
for _ in range(60): x = q.uniform(560, 960); y = q.uniform(1900, 2150); w = q.uniform(20, 70); d3 += f'M{P(x, y)}h{f1(w)}' if wet_(x + w, y, w) else ''
for _ in range(60): x = q.uniform(-10, 1640); y = q.uniform(1905, 2170); w = q.uniform(24, 90); d4 += f'M{P(x, y)}h{f1(w)}' if wet_(x + w, y, w) else ''
s.path(d2, stroke='#ffe3b8', sw=4, opacity=.75); s.path(d1, stroke='#ffb14f', sw=5, opacity=.9); s.path(d3, stroke='#ff86a8', sw=4.4, opacity=.85); s.path(d4, stroke='#8ff0dc', sw=3.6, opacity=.7)
for x, y, w, r_, d_, sd in ((60, 1856, 96, 11, 12, 1), (164, 1849, 84, 10, 11, 2), (262, 1845, 92, 10, 11, 3), (548, 1859, 88, 10, 12, 4), (640, 1866, 80, 10, 12, 5), (736, 1882, 92, 12, 14, 6), (836, 1908, 96, 13, 16, 7), (912, 1948, 86, 13, 18, 8)): rock(x, y, w, r_, d_, sd, n=10)

def sword(x, y, h, lean, w, col):
    """One long iris leaf from its foot at x,y."""
    tx, ty = x + lean, y - h; cx, cy = x + lean * .12, y - h * .62
    s.path(f'M{P(x-w/2, y)}Q{P(cx-w*.55, cy, tx, ty)}Q{P(cx+w*.55, cy, x+w/2, y)}Z', col); s.path(f'M{P(x+w*.05, y)}Q{P(cx+w*.05, cy, tx, ty)}Q{P(cx+w*.55, cy, x+w/2, y)}Z', darken(col, .22))
def swords(x, y, h, n, spread, seed, cols=('#2f9a5c', '#4fba62', '#8ed35f', '#1f7f66'), wd=.10):
    q = random.Random(seed)
    for i in range(n): f = (i + .5) / n * 2 - 1; sword(x + f * spread * .28 + q.uniform(-4, 4), y + q.uniform(-3, 3), h * q.uniform(.68, 1) * (1 - .22 * abs(f)), f * spread + q.uniform(-14, 14), h * wd, q.choice(cols))
def lily(x, y, r, flower=None, rot=20):
    a = math.radians(rot); ry = r * .40; p1, p2 = (x + r * math.cos(a), y + ry * math.sin(a)), (x + r * math.cos(a + .55), y + ry * math.sin(a + .55))
    s.ellipse(x + 2, y + 6, r * 1.02, ry * 1.02, '#0f5b7e', opacity=.55); s.path(f'M{P(x, y)}L{P(*p2)}A{f1(r)} {f1(ry)} 0 1 1 {P(*p1)}Z', '#57bd62'); s.path(f'M{P(x+r*.98, y+ry*.2)}A{f1(r)} {f1(ry)} 0 0 1 {P(x-r*.9, y+ry*.42)}Q{P(x+r*.1, y+ry*.75, x+r*.98, y+ry*.2)}Z' if not 0 < rot < 120 else f'M{P(x-r*.3, y+ry*.95)}A{f1(r)} {f1(ry)} 0 0 1 {P(x-r, y)}Q{P(x-r*.75, y+ry*.7, x-r*.3, y+ry*.95)}Z', '#2f9560')
    s.path(''.join(f'M{P(x, y)}L{P(x+r*.72*math.cos(b), y+ry*.72*math.sin(b))}' for b in (2.2, 3.1, 4.0, 4.9, 5.8)), stroke='#a9e07a', sw=2.4)
    if flower:
        fx_, fy_, z = x - r * .12, y - r * .06, r * .5
        for g, m, c in ((0, 1, '#ff86b4'), (1, .74, '#ffc0d6')):
            for b in (-1.15, -.7, 0, .7, 1.15) if g == 0 else (-.55, 0, .55): s.path(f'M{P(fx_, fy_)}Q{P(fx_+z*m*math.sin(b-.34)*.8, fy_-z*m*math.cos(b-.34)*.74, fx_+z*m*math.sin(b), fy_-z*m*math.cos(b))}Q{P(fx_+z*m*math.sin(b+.34)*.8, fy_-z*m*math.cos(b+.34)*.74, fx_, fy_)}Z', c)
        s.ellipse(fx_, fy_ - z * .12, z * .16, z * .13, '#ffd23f')
swords(352, 1853, 74, 9, 62, 3); swords(690, 1872, 66, 8, 54, 9)
lily(196, 1906, 44, True, 200); lily(120, 1936, 36, None, 160); lily(752, 1968, 46, True, 210); lily(826, 2004, 38, None, 30); lily(690, 2012, 30, None, 100)

# ---------------------------------------------------------------- 7. red-eared sliders, the audience
SK, SKD, SKL, YL = '#2c7552', '#1b4f42', '#58a55f', '#ffdf4a'
def head(rot=0, mouth='M213 -70C203 -61 190 -60 178 -65'):
    with s.at(100, -14, 1, rot):
        with s.at(-100, 14):
            s.path('M86 -46C112 -50 128 -62 140 -84L172 -54C160 -30 140 -2 104 10Z', SK); s.path('M104 10C140 -2 160 -30 172 -54L160 -64C148 -38 128 -14 98 -6Z', SKD)
            for d in ('M92 -34C116 -40 134 -54 146 -72', 'M98 -20C124 -28 144 -44 156 -62'): s.path(d, stroke=YL, sw=4.4)
            s.path('M132 -80C134 -102 158 -113 182 -107C202 -102 216 -88 217 -76C216 -61 198 -53 178 -50C156 -47 130 -56 132 -80Z', SK); s.path('M132 -80C134 -102 158 -113 182 -107C196 -103 206 -96 212 -88C190 -100 152 -100 132 -80Z', SKL)
            s.path('M217 -76C216 -61 198 -53 178 -50C160 -48 140 -53 134 -66C156 -56 190 -58 217 -76Z', '#ffe58c'); s.path('M150 -62C160 -58 176 -58 192 -63', stroke=SK, sw=3.6)
            s.path('M172 -82C160 -88 148 -84 138 -72', stroke='#ff3b30', sw=12); s.path('M168 -85C160 -88 152 -86 146 -81', stroke='#ff8a6b', sw=4)
            s.path('M196 -96C204 -92 210 -86 213 -80', stroke=YL, sw=3.4)
            s.circle(187, -84, 10.5, '#ffe86b'); s.circle(188.5, -84, 7, NIGHT); s.circle(186, -87, 2.6, '#ffffff'); s.path(mouth, stroke=NIGHT, sw=3.6); s.circle(209, -80, 1.8, SKD)
def turtle(x, y, k, rot=0, neck=0, flip=False, feet=True, shadow=True):
    """Basking turtle, facing right; x,y is where it lies."""
    with s.at(x, y, k, rot, flip):
        if shadow: s.ellipse(2, 44, 150, 11, '#8a5575', opacity=.45)
        if feet:
            s.path('M-60 8C-86 10 -106 20 -120 33L-148 38C-156 43 -152 50 -145 50L-110 51C-90 47 -72 38 -54 30Z', SK); s.path('M-110 51C-90 47 -72 38 -54 30L-56 22C-76 32 -96 40 -116 42Z', SKD); s.path('M-72 16C-88 20 -102 28 -114 37', stroke=YL, sw=4); s.path('M-150 42l-8 3M-148 47l-8 4M-141 50l-6 5', stroke='#ffe9b0', sw=3.4)
        head(neck)
        s.path('M-96 10L108 6C106 24 90 33 62 35L-58 38C-80 38 -94 28 -96 10Z', '#ffd257'); s.path('M108 6C106 24 90 33 62 35L-58 38C-66 38 -74 36 -80 33C-30 34 60 30 104 8Z', '#e79a3a')
        for a, b in ((-62, 25), (-26, 26), (12, 25), (50, 22)): s.ellipse(a, b, 10, 5.4, '#5b3a4a')
        s.path('M-120 8C-124 -34 -86 -80 -20 -90C46 -98 104 -66 124 -14C129 2 121 13 106 15L-98 20C-112 20 -119 16 -120 8Z', '#5d9440')
        s.path('M124 -14C129 2 121 13 106 15L-98 20C-112 20 -119 16 -120 8C-60 6 60 0 92 -24C104 -34 107 -42 102.3 -48.9C111.6 -38.8 119 -27 124 -14Z', '#356b40')
        s.path('M-92 -40C-70 -66 -44 -78 -16 -82', stroke='#cfe67c', sw=6)
        s.path('M-104 -30C-60 -58 40 -70 112 -36M-66 -48L-80 -2M-20 -60L-24 -4M30 -60L36 -8M76 -50L88 -10M-44 -56L-52 -72M6 -62L4 -88M56 -58L60 -76', stroke='#2a5638', sw=4.6)
        s.path('M-46 -48C-50 -34 -52 -20 -52 -10M5 -53C6 -38 7 -24 8 -12M54 -50C58 -38 62 -26 64 -16M-88 -34C-92 -24 -94 -14 -95 -6', stroke='#efdc52', sw=5)
        s.path('M-120 8C-119 2 -118 -2 -116 -6C-50 2 60 -4 122 -20C129 2 121 13 106 15L-98 20C-112 20 -119 16 -120 8Z', '#3f7a40')
        s.path(''.join(f'M{a} {f1(b)}l-3 13' for a, b in ((-92, -3), (-64, -1.5), (-36, -1.6), (-8, -2.4), (20, -4), (48, -7), (76, -10), (102, -15))), stroke='#234a36', sw=3.6)
        s.path(''.join(f'M{a} {f1(b)}l-2 7' for a, b in ((-78, 4), (-50, 5), (-22, 5), (6, 4), (34, 2), (62, -1), (89, -5))), stroke='#efdc52', sw=5)
        if feet:
            s.path('M58 4C84 4 98 16 106 30L130 35C138 40 135 48 127 48L94 49C78 44 64 34 54 24Z', SK); s.path('M94 49C78 44 64 34 54 24L56 17C68 28 84 37 104 42L130 46L127 48Z', SKD); s.path('M70 12C84 16 92 25 98 35', stroke=YL, sw=4.4); s.path('M132 38l9 2M133 43l9 3M128 48l7 4', stroke='#ffe9b0', sw=3.6)

rock(470, 2030, 560, 42, 52, 31, wet='#9ff5e2', moss=True)
turtle(330, 1946, .70, -27, 6, shadow=False)
turtle(462, 1986, 1.06, 0, -4)
rock(790, 2100, 210, 22, 30, 17, wet='#9ff5e2'); turtle(786, 2080, .56, 0, -8)

# ---------------------------------------------------------------- 8. the bats
def batsym(lead, trail):
    w = 'M3 -7' + lead + trail + 'Z'; m = ''.join(w)
    body = '<path d="M-4.6 -9L-7 -19L-1.4 -14.4H1.4L7 -19L4.6 -9C6.4 -5 6 4 2.6 11L0 20L-2.6 11C-6 4 -6.4 -5 -4.6 -9Z"/>'
    return f'<path d="{m}"/><path d="{m}" transform="scale(-1 1)"/>' + body
BATS = [sym('bat0', batsym('L25 -23L33 -20L60 -11', 'C51 -8 46 -2 45 7C38 0 31 1 27 10C21 4 13 5 7 13L3 9')),
        sym('bat1', batsym('L20 -33L28 -33L52 -40', 'C45 -31 42 -23 43 -14C35 -19 29 -15 27 -5C20 -9 12 -4 7 9L3 9')),
        sym('bat2', batsym('L24 -16L31 -11L52 14', 'C44 11 38 13 36 21C30 13 23 13 18 21C15 13 11 10 6 13L3 9'))]
PATHB = [(1330, 1470), (1262, 1496), (1150, 1514), (1010, 1506), (905, 1470), (850, 1400), (892, 1322), (1010, 1268), (1130, 1226), (1172, 1166), (1108, 1118), (985, 1112), (870, 1142), (770, 1172), (700, 1168)]
def along(t_):
    n = len(PATHB) - 1; f = min(max(t_, 0), .9999) * n; i = int(f); u_ = f - i; g = lambda j: PATHB[max(0, min(n, j))]
    a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
    return tuple(.5 * ((2 * b[k]) + (-a[k] + c[k]) * u_ + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * u_ ** 2 + (-a[k] + 3 * b[k] - 3 * c[k] + e[k]) * u_ ** 3) for k in (0, 1))
def bats():
    q = random.Random(5); put = [(x, y, k) for x, y, k in ((1236, 1462, .13), (1252, 1470, .15), (1330, 1452, .17), (1352, 1468, .18), (1376, 1456, .17), (1316, 1480, .16), (1182, 1470, .12), (1130, 1468, .11), (1222, 1478, .13))]
    size = lambda t_: .11 + .60 * t_ ** 2.1
    for i in range(1500):
        t_ = q.random() ** .8; k = size(t_) * q.uniform(.84, 1.14); wid = 9 + 40 * t_ ** 1.1
        x, y = along(t_); ax, ay = along(min(1, t_ + .012)); a = math.atan2(ay - y, ax - x); o = max(-1.35, min(1.35, q.gauss(0, .62))) * wid
        x, y = x - math.sin(a) * o, y + math.cos(a) * o
        if not (x < 800 and y < 1156): put.append((x, y, k))          # leave the falcon its air
    keep = []
    for x, y, k in put:
        if all(((x - a) / 1.25) ** 2 + ((y - b) * 1.25) ** 2 > (46 * (k + c)) ** 2 for a, b, c in keep): keep.append((x, y, k))
    s.raw('<g fill="#2a0d45">')
    for x, y, k in sorted(keep, key=lambda v: v[2]): use(BATS[q.choice((0, 0, 1, 2))], x, y, k, k, q.uniform(-24, 24))
    s.raw('</g>')
bats()

# ---------------------------------------------------------------- 9. the bald cypress on the creek bank
BK, BKD, BKL, BKDD = '#a9563f', '#7a324a', '#e09760', '#4f2148'
TL = [(1400, 2094), (1456, 2062), (1504, 2002), (1534, 1918), (1550, 1808), (1559, 1690), (1565, 1550), (1571, 1420), (1579, 1290), (1588, 1160), (1597, 1040)]
TR = [(1609, 1040), (1617, 1160), (1628, 1290), (1640, 1420), (1652, 1550), (1666, 1690), (1688, 1808), (1722, 1918), (1780, 2002), (1840, 2062), (1880, 2094)]
def side(f): return [(a + (c - a) * f, b + (d - b) * f + 22 * math.sin(f * math.pi) * max(0, (b - 1950) / 120)) for (a, b), (c, d) in zip(TL, TR[::-1])]
def trunk():
    s.path(sm(TL) + sm(TR, start='L') + f'Q1660 2150 {P(*TL[0])}Z', BK)
    def strip(f0, f1_, col, m=11, taper=False):
        a = side(f0)[:m]; b = [((1 - i / (m - 1)) * x + i / (m - 1) * u_, y) if taper else (x, y) for i, ((x, y), (u_, v)) in enumerate(zip(side(f1_)[:m], a))]; s.path(sm(a) + sm(b[::-1], start='L') + 'Z', col)
    strip(.64, 1, BKD); strip(.86, 1, BKDD); strip(0, .11, BKL)
    for f, w, c, m in ((.20, .06, BKD, 7), (.34, .08, BKL, 8), (.46, .06, BKD, 6), (.56, .05, BKL, 5), (.72, .06, BKDD, 7)): strip(f, f + w, c, m, True)
    q = random.Random(6); d = ''
    for _ in range(40): f, i = q.uniform(.14, .60), q.uniform(3.2, 9); j = int(i); r = side(f); x = r[j][0] + (r[min(10, j + 1)][0] - r[j][0]) * (i - j); y = r[j][1] + (r[min(10, j + 1)][1] - r[j][1]) * (i - j); d += f'M{P(x, y)}q{f1(q.uniform(-2, 2))} {f1(q.uniform(8, 16))} {f1(q.uniform(-1, 2))} {f1(q.uniform(18, 34))}'
    s.path(d, stroke=BKD, sw=2.8)
def knee(x, y, h, w):
    s.path(f'M{P(x-w/2, y)}C{P(x-w*.30, y-h*.22, x-w*.30, y-h*.94, x-w*.04, y-h)}C{P(x+w*.20, y-h*1.02, x+w*.26, y-h*.30, x+w/2, y)}Q{P(x, y+w*.16, x-w/2, y)}Z', BK)
    s.path(f'M{P(x-w*.04, y-h)}C{P(x+w*.20, y-h*1.02, x+w*.26, y-h*.30, x+w/2, y)}Q{P(x+w*.3, y+w*.08, x+w*.10, y+w*.08)}C{P(x+w*.10, y-h*.34, x+w*.10, y-h*.76, x-w*.04, y-h)}Z', BKD)
    s.path(f'M{P(x-w*.30, y-h*.14)}C{P(x-w*.22, y-h*.40, x-w*.20, y-h*.70, x-w*.10, y-h*.86)}', stroke=BKL, sw=max(3, w * .08))
# one feathery twig, pointing right and drooping; many small copies make the crown
def spray():
    d = ''
    for i in range(1, 10):
        t_ = i / 10; x, y = 104 * t_, 16 * t_ * t_; L = 33 * math.sin(math.pi * (.18 + .76 * t_)); g = math.atan2(32 * t_, 104)
        for sd in (-1, 1):
            a = g + sd * .92; ex, ey = x + L * math.cos(a), y + L * math.sin(a); nx, ny = -math.sin(a) * 6, math.cos(a) * 6; mx, my = x + L * .5 * math.cos(a), y + L * .5 * math.sin(a)
            d += f'M{P(x, y)}Q{P(mx+nx, my+ny, ex, ey)}Q{P(mx-nx, my-ny, x, y)}Z'
    return f'<path d="M-12 -1Q54 -4 118 19Q54 9 -12 -1Z"/><path d="{d}"/>'
SP = sym('spray', spray())
G4 = ['#0f5a4b', '#1c7f57', '#41a95a', '#a3db5e']
#      from the trunk     bend          tip        depth
BL = [((1566, 1440), (1440, 1372), (1290, 1430), 74), ((1572, 1344), (1420, 1268), (1262, 1318), 78), ((1579, 1250), (1452, 1178), (1322, 1208), 70), ((1586, 1160), (1490, 1096), (1392, 1108), 58), ((1592, 1082), (1530, 1032), (1470, 1034), 44)]
BRR = [((1646, 1450), (1700, 1396), (1790, 1430), 74), ((1636, 1350), (1700, 1280), (1800, 1310), 76), ((1626, 1256), (1690, 1186), (1790, 1206), 68), ((1618, 1166), (1670, 1104), (1760, 1112), 56), ((1612, 1088), (1650, 1040), (1706, 1046), 42)]
def bough(b, seed, tones=(0, 1, 2, 3), dens=1.0, wood=True):
    (x0, y0), (x1, y1), (x2, y2), dp = b; q = random.Random(seed); L = math.hypot(x2 - x0, y2 - y0); left = x2 < x0; sg = -1 if left else 1
    c = lambda t_: (q2(t_, x0, x1, x2), q2(t_, y0, y1, y2))
    if 0 in tones:                                 # the solid heart of the bough with a ragged lower edge
        top = [c(k / 8) for k in range(9)]; n = max(6, int(L / 24)); low = []
        for k in range(n, -1, -1):
            x, y = c(k / n); h = dp * (.35 + .65 * math.sin(math.pi * (.12 + .80 * k / n))); low += [(x + sg * 7, y + h * q.uniform(.95, 1.25)), (x - sg * L / n * .5, y + h * .55)]
        s.path(sm(top) + 'L' + 'L'.join(P(*p_) for p_ in low[:-1]) + 'Z', G4[0])
        if wood: s.path(f'M{P(x0, y0)}Q{P(x1, y1, x2, y2)}', stroke=BKD, sw=9)
    for l_, (step, a0, a1, off0, off1, k0) in enumerate(((13, 36, 96, .20, .62, .60), (13, 14, 74, .04, .40, .57), (15, -10, 50, -.10, .16, .54), (25, -30, 20, -.24, -.06, .46))):
        if l_ not in tones: continue
        n = int(L / step * dens) + 1; out = ''
        for i in range(n):
            t_ = min(1, .04 + (i + q.random()) / n * .98); x, y = c(t_); a = q.uniform(a0, a1); k = k0 * q.uniform(.82, 1.14); y += dp * q.uniform(off0, off1); r = -a if left else a
            out += f'<use href="#{SP}" transform="translate({f1(x)} {f1(y)}) rotate({f1(r)}) scale({"-" if left else ""}{k:.2f} {k:.2f})"/>'
        s.raw(f'<g fill="{G4[l_]}">{out}</g>')
def crown_top():
    q = random.Random(3); s.path('M1603 1068L1600 975', stroke=BKD, sw=9)
    for l_, (n, y0, y1, k0, sp) in enumerate(((16, 1000, 1090, .56, 74), (16, 990, 1078, .52, 66), (13, 984, 1062, .48, 56), (7, 982, 1040, .40, 44))):
        out = ''
        for i in range(n):
            y = y0 + (y1 - y0) * (i + q.random()) / n; sg = 1 if i % 2 else -1; a = -sp + (y - 984) * 1.15 + q.uniform(-14, 14); k = k0 * q.uniform(.8, 1.1) * (.72 + .28 * (y - 980) / 110)
            out += f'<use href="#{SP}" transform="translate({f1(1601 + sg * 3)} {f1(y)}) rotate({f1(a * sg)}) scale({"-" if sg < 0 else ""}{k:.2f} {k:.2f})"/>'
        s.raw(f'<g fill="{G4[l_]}">{out}</g>')
for i, b in enumerate(BL + BRR): bough(((b[0][0], b[0][1] - 40), (b[1][0], b[1][1] - 30), (b[2][0] + (40 if i < 5 else -40), b[2][1] - 34), b[3] * .9), 60 + i, (0, 1), .8, False)
trunk(); crown_top()
for i in (4, 3, 2, 1, 0): bough(BRR[i], 80 + i); bough(BL[i], 90 + i)
for i, b in enumerate((((1628, 1392), (1590, 1366), (1540, 1398), 46), ((1586, 1206), (1624, 1180), (1664, 1204), 40), ((1590, 1300), (1620, 1282), (1650, 1300), 36))): bough(b, 120 + i, (0, 1, 2, 3))

# ---------------------------------------------------------------- 10. the falcon
def falcon(x, y, k, rot):
    """A peregrine soaring, seen from below."""
    with s.at(x, y, k, rot):
        s.path('M-11 22L-19 74Q0 84 19 74L11 22Z', '#a9b0f5'); s.path('M2 22L4 80Q12 79 19 74L11 22Z', '#8188d8'); s.path('M-14 40H14M-15.6 51H15.6M-17.2 62H17.2', stroke='#4d55a6', sw=4.4, cap='butt')
        for sg in (1, -1):
            with s.at(0, 0, 1, 0, flip=sg < 0):
                a, b, c = ('#8f97ea', '#ffdcb8', '#5058a8') if sg > 0 else ('#a9b0f5', '#fff0d8', '#5f68ba')
                s.path('M7 -38C24 -52 44 -60 63 -56C88 -46 116 -12 138 32C114 18 94 11 75 9C53 7 34 12 10 28Z', a)
                s.path('M129 21L112 6M116 13L99 -3M103 9L87 -8M89 6L76 -10M74 5L64 -11M59 6L51 -10M44 9L38 -7M30 14L26 -2', stroke=c, sw=3.6)
                s.path('M7 -34C24 -47 43 -53 60 -49C74 -42 86 -27 96 -10C74 -16 40 -12 10 6Z', b)
                s.path('M26 -38l4 5M40 -43l4 6M54 -42l5 7M66 -33l5 6M32 -27l4 6M46 -30l5 7M60 -26l5 6M20 -22l3 6M38 -18l4 5', stroke='#c98f8f', sw=3.4)
        s.path('M0 -60C15 -60 18 -40 17 -20C16 8 11 28 0 42C-11 28 -16 8 -17 -20C-18 -40 -15 -60 0 -60Z', '#fff3dc'); s.path('M5 -58C15 -56 18 -40 17 -20C16 8 11 28 0 42C6 20 9 -14 5 -58Z', '#f3c9a6')
        s.path('M-10 -14H-4M4 -14H10M-10 -4H-5M2 -4H9M-8 6H-3M3 6H8M-6 16H-1', stroke='#b87f88', sw=3.2); s.path('M-5 30l-2 9M5 30l2 9', stroke='#ffd23f', sw=4)
        s.path('M0 -76C13 -76 19 -64 18 -50C18 -42 15 -36 12 -34C10 -40 9 -44 5 -47C2 -49 -2 -49 -5 -47C-9 -44 -10 -40 -12 -34C-15 -36 -18 -42 -18 -50C-19 -64 -13 -76 0 -76Z', '#5b64bd'); s.path('M-13 -62C-11 -69 -6 -72 0 -72', stroke='#aab2f7', sw=4); s.path('M-4.6 -74Q0 -86 4.6 -74Q0 -71 -4.6 -74Z', '#ffd23f')
falcon(*FALCON)

# ---------------------------------------------------------------- 11. Chip on the ledge
rock(1186, 2062, 560, 56, 62, 44, wet='#9ff5e2')
def note(x, y, k, col, pair=False, rot=0):
    with s.at(x, y, k, rot):
        if pair: s.path('M-13 0V-44L25 -52V-8', stroke=col, sw=5.4); s.path('M-13 -44L25 -52V-41L-13 -33Z', col); s.ellipse(-21, 1, 10.5, 8, col); s.ellipse(17, -7, 10.5, 8, col)
        else: s.path('M8 0V-46C12 -34 28 -32 24 -12C22 -22 14 -26 8 -26', col, col, 4.6); s.ellipse(-1, 1, 11, 8.4, col)

def guitar():
    """Drawn lying along +x, the sound hole at 0,0."""
    body = 'M-98 0C-98 -40 -66 -57 -36 -53C-14 -50 -6 -39 10 -40C34 -44 56 -32 56 0C56 32 34 44 10 40C-6 39 -14 50 -36 53C-66 57 -98 40 -98 0Z'
    s.path(body, '#5b2030', '#5b2030', 10); s.path(body, '#ffc65c'); s.path('M-98 0C-98 40 -66 57 -36 53C-14 50 -6 39 10 40C34 44 56 32 56 0C50 20 30 26 8 26C-10 26 -20 36 -40 38C-68 40 -90 26 -98 0Z', '#ef9a3c')
    s.path('M-86 -14C-80 -34 -60 -44 -38 -42', stroke='#ffeeb0', sw=6)
    s.path('M-2 17C10 34 32 34 42 22C36 14 22 14 16 6Z', '#8a2f3c'); s.circle(0, 0, 20, '#8a2f3c'); s.circle(0, 0, 16, '#ffe9a8'); s.circle(0, 0, 13.4, '#3b1530')
    s.rect(-62, -19, 11, 38, '#5b2030', r=3)
    s.rect(50, -9, 124, 18, '#8a4030', r=3); s.rect(16, -8, 158, 16, '#43182f', r=2); s.path(''.join(f'M{f1(x)} -8V8' for x in [174 - 15 * j + .32 * j * j for j in range(1, 11)]), stroke='#e9b66a', sw=2.2, cap='butt')
    for x in (150, 122, 96): s.circle(x, 0, 2.6, '#ffe9a8')
    s.poly([(172, -10), (182, -15), (220, -17), (225, 0), (220, 17), (182, 15), (172, 10)], '#8a4030'); s.poly([(172, 10), (182, 15), (220, 17), (225, 0), (200, 4)], '#5b2030')
    for x in (188, 201, 214): s.ellipse(x, -20, 4.4, 5.6, '#ffe9a8'); s.ellipse(x, 20, 4.4, 5.6, '#e0b36a')
    s.rect(171, -9, 4, 18, '#fff3d0'); s.path(''.join(f'M-56 {f1(v)}L173 {f1(v*.8)}' for v in (-7.5, -2.5, 2.5, 7.5)), stroke='#fff6dc', sw=1.7)

def boots():
    for sg in (-1, 1):
        with s.at(0, 0, 1, 0, flip=sg < 0):
            s.path('M14 137C24 146 34 150 45 150C56 150 66 146 76 137L73 184H18Z', '#16a096'); s.path('M56 149C64 147 70 143 76 137L73 184H52Z', '#0f7a7a')
            s.path('M18 176H72C80 190 102 192 114 204C117 208 115 213 110 213H20C16 202 16 188 18 176Z', '#16a096'); s.path('M72 176C80 190 102 192 114 204C117 208 115 213 110 213H70C78 204 74 190 62 176Z', '#0f7a7a')
            s.path('M92 193C102 196 109 199 114 204C117 208 115 213 110 213H86C84 204 86 198 92 193Z', '#ffd23f'); s.path('M18 210H113Q115 218 106 218H60L52 215H44V224H18Z', '#3b1530')
            s.path('M27 150C27 170 42 178 45 166C48 178 63 170 63 150M33 190C44 182 54 184 62 192', stroke='#ffe58c', sw=3.6); s.path('M20 141.5C28 147 36 149.5 45 149.5C54 149.5 62 147 70 141.5', stroke='#7eeadb', sw=5)

def straw_hat():
    s.path('M-142 -128C-112 -98 -62 -88 0 -88C62 -88 112 -98 142 -128C134 -86 72 -66 0 -66C-72 -66 -134 -86 -142 -128Z', '#d08a45')
    s.path('M-142 -128C-112 -100 -62 -92 0 -92C62 -92 112 -100 142 -128C138 -98 74 -74 0 -74C-74 -74 -138 -98 -142 -128Z', '#ffdf96')
    s.path('M-68 -88C-72 -150 -56 -194 -28 -192C-13 -191 -9 -181 0 -181C9 -181 13 -191 28 -192C56 -194 72 -150 68 -88C40 -80 -40 -80 -68 -88Z', '#ffe9ae'); s.path('M20 -190C52 -196 72 -152 68 -88C58 -85 46 -83 34 -82C46 -120 42 -160 20 -190Z', '#eab968')
    s.path('M-9 -181C-8 -168 -5 -160 0 -154C5 -160 8 -168 9 -181', stroke='#c98a45', sw=5)
    s.path('M-60 -150C-40 -144 -20 -142 0 -142M-64 -132C-44 -126 -24 -124 -6 -124M34 -140C44 -142 52 -145 60 -150M-122 -104C-100 -92 -70 -86 -44 -84M52 -84C80 -87 104 -94 122 -104', stroke='#e3b061', sw=3.4)
    s.path('M-69 -112C-40 -102 40 -102 69 -112L68 -88C40 -80 -40 -80 -68 -88Z', '#1fb8aa'); s.path('M44 -105C54 -107 62 -109 69 -112L68 -88C60 -85 50 -83 40 -82Z', '#0f7f80')

def chip_player(x, y, size):
    k = size / 200; col = '#f0397c'
    s.ellipse(x + 6, y + 219 * k, 150 * k, 15 * k, '#c98790', opacity=.75)
    s.chip(x, y, size, mood='joy', color=col, shoes='#0f7a7a', arms=False, shadow=False, look=(-5, 4))
    with s.at(x, y, k):
        boots()
        s.path('M94 20C160 22 186 112 126 64', stroke=darken(col, .24), sw=17)
        with s.at(-16, 100, 1, -17): guitar()
        s.path('M-94 20C-170 44 -160 118 -30 98', stroke=darken(col, .12), sw=17); s.path('M-98 22C-160 44 -152 96 -84 102', stroke=lighten(col, .22), sw=4, opacity=.8)
        for hx, hy in ((-20, 95), (122, 57)): s.circle(hx, hy, 17, '#ffffff'); s.path(f'M{hx-6} {hy+16.5}a17 17 0 0 0 22.5 -14', stroke='#d9d3ee', sw=5)
        s.path('M114 47q5 4 4 9M124 43q5 5 4 10', stroke='#d9d3ee', sw=3.4)
        with s.at(0, 0, 1, -5): straw_hat()
def ammonite(x, y, r):
    s.circle(x, y, r * 1.12, '#b5788a'); s.circle(x - r * .06, y - r * .08, r, '#f3cdb4'); pt = lambda a: (x + r * .86 * math.exp(-.17 * a) * math.cos(a), y + r * .86 * math.exp(-.17 * a) * math.sin(a))
    s.path(sm([pt(k * .7) for k in range(18)]), stroke='#96587a', sw=r * .15); s.path(''.join(f'M{P(x+r*.94*math.cos(a), y+r*.94*math.sin(a))}L{P(x+r*.70*math.cos(a+.16), y+r*.70*math.sin(a+.16))}' for a in [k * .48 + .5 for k in range(12)]), stroke='#96587a', sw=r * .10)
ammonite(1070, 2143, 15); ammonite(604, 2080, 10)
tufts([(930, 2030), (964, 2020), (1394, 2016), (1426, 2028), (1448, 2040)], 1.15)
chip_player(1184, 1800, 232)
with s.at(1184, 1800, 1.16, -5):                   # a bluebonnet in the hat band
    s.path('M-58 -96L-78 -140', stroke='#2f8a55', sw=4.5); s.path('M-64 -108q-16 0 -22 -9q14 -3 22 9ZM-66 -114q2 -14 12 -18q2 12 -12 18Z', '#3fae62')
    for i in range(5):
        x, y, r = -72 - i * 3.6, -128 - i * 9, 8.4 - i * 1.1
        for dx in (-.8, .8): s.circle(x + dx * r, y + 2, r * .86, '#3546d8'); s.circle(x + dx * r, y - 1.4, r * .60, '#6b82ff'); s.circle(x + dx * r, y - 1.4, r * .24, '#ffffff')
    s.ellipse(-88.6, -170, 4, 5, '#eef1ff')

def grackle(x, y, k):
    """The noisy, glossy bird of every Austin evening, facing left; feet at x,y."""
    with s.at(x, y, k):
        s.path('M-2 -16L-4 0M12 -16L12 0M-12 0H2M4 0H18', stroke='#1b1440', sw=4)
        s.path('M24 -50L112 -22C118 -14 110 -4 100 -6L22 -26Z', '#221a5e'); s.path('M30 -46L108 -21L104 -15L28 -36Z', '#3d3aa0')
        s.path('M-32 -56C-38 -30 -18 -10 12 -12C36 -14 50 -30 44 -48C36 -64 12 -74 -8 -72C-22 -70 -30 -66 -32 -56Z', '#3a2f98'); s.path('M-32 -56C-38 -30 -18 -10 12 -12C36 -14 50 -30 44 -48C40 -30 20 -22 0 -26C-16 -30 -26 -40 -32 -56Z', '#241b66')
        s.path('M-14 -60C10 -68 38 -60 66 -38C44 -28 12 -26 -4 -38Z', '#2a2278'); s.path('M4 -56C24 -58 40 -52 56 -42M6 -47C22 -48 34 -44 46 -38', stroke='#5a6be0', sw=3.4)
        s.path('M-50 -92C-46 -106 -22 -108 -14 -94C-8 -84 -6 -72 -8 -60L-32 -52C-40 -62 -52 -76 -50 -92Z', '#3a2f98'); s.path('M-46 -96C-40 -104 -26 -104 -18 -94C-22 -90 -36 -90 -46 -96Z', '#3fb7c6'); s.path('M-34 -62C-30 -54 -22 -50 -14 -50', stroke='#7a4fe0', sw=6)
        s.path('M-46 -96L-82 -108L-48 -86Z', '#150e33'); s.path('M-48 -84L-74 -82L-44 -76Z', '#150e33'); s.path('M-47 -88L-66 -90L-47 -83Z', '#ff8a7a'); s.circle(-34, -91, 6, '#ffe14d'); s.circle(-35, -91, 2.8, '#150e33')
grackle(1388, 1826, .74)

def squirrel(x, y, k):
    """The white squirrel of campus, said to bring luck before an exam; faces left."""
    with s.at(x, y, k):
        s.path('M16 -4C56 0 72 -34 56 -62C46 -80 58 -98 74 -88C70 -112 34 -118 24 -92C14 -68 34 -52 14 -30Z', '#fff4ec'); s.path('M16 -4C56 0 72 -34 56 -62C50 -72 50 -82 56 -88C42 -86 36 -74 42 -60C52 -38 40 -16 12 -14Z', '#dcc3dc')
        s.path('M-18 0C-28 -24 -22 -52 -4 -62C18 -62 32 -32 28 0Z', '#ffffff'); s.path('M8 0C-2 -16 6 -32 20 -30C28 -22 30 -10 28 0Z', '#eadbee'); s.ellipse(-12, 0, 14, 5, '#ffffff'); s.ellipse(14, 0, 15, 5, '#eadbee')
        s.path('M-32 -70C-32 -82 -18 -90 -4 -86C8 -82 12 -70 6 -62C-2 -54 -18 -54 -26 -60C-30 -62 -32 -66 -32 -70Z', '#ffffff'); s.path('M-6 -84C-8 -96 0 -102 4 -100C8 -94 6 -86 2 -82Z', '#ffffff'); s.path('M-3 -86C-3 -92 0 -96 3 -96C5 -92 4 -88 1 -84Z', '#ffb0c4')
        s.circle(-14, -74, 4.6, '#8a1f4a'); s.circle(-15.4, -75.6, 1.6, '#ffffff'); s.ellipse(-31, -69, 3, 2.4, '#ff8fae'); s.ellipse(-12, -64, 5, 3, '#ffc2d2')
        s.path('M-4 -44C-12 -40 -20 -40 -26 -44M-2 -36C-10 -30 -20 -32 -26 -38', stroke='#e3d0e6', sw=6); s.ellipse(-29, -41, 7, 9.4, '#9a5230'); s.ellipse(-31, -43, 3, 5, '#cf8a50')
for a in ((1484, 2126, 40, 32), (1520, 2134, 78, 46), (1586, 2142, 48, 40), (1650, 2148, 66, 46)): knee(*a)
s.path('M1466 2130q18 6 36 1M1488 2139q36 9 70 2M1556 2147q32 8 62 1M1618 2153q34 8 68 1', stroke='#9ff5e2', sw=4.4, opacity=.8)
squirrel(1478, 2046, .92)

for a in ((1012, 1806, .92, '#ffd23f', True, -8), (946, 1772, .86, '#ffffff', False, 10), (886, 1826, .82, '#ff86b4', True, 6), (834, 1786, .68, '#ffd23f', False, -12)):
    note(a[0] + 3, a[1] + 4, a[2], '#5a2450', a[4], a[5]); note(*a)

# ---------------------------------------------------------------- 12. Texas wildflowers along the near bank
def bluebonnet(seed, rows=9):
    q = random.Random(seed); e = lambda x, y, a, b, c: f'<ellipse cx="{f1(x)}" cy="{f1(y)}" rx="{f1(a)}" ry="{f1(b)}" fill="{c}"/>'
    o = '<path d="M0 2C3 -40 -3 -80 0 -132" fill="none" stroke="#2c8a55" stroke-width="5.4" stroke-linecap="round"/>'
    for cx, cy, z, c in ((-15, -20, 1.0, '#2c8a55'), (16, -30, .95, '#46ad5c'), (-11, -44, .72, '#46ad5c')):
        o += f'<path fill="{c}" d="' + ''.join(f'M{P(cx, cy)}Q{P(cx+11*z*math.cos(a)-5*z*math.sin(a), cy+11*z*math.sin(a)+5*z*math.cos(a), cx+25*z*math.cos(a), cy+25*z*math.sin(a))}Q{P(cx+11*z*math.cos(a)+5*z*math.sin(a), cy+11*z*math.sin(a)-5*z*math.cos(a), cx, cy)}Z' for a in (math.radians(v) for v in (-150, -105, -60, -20, 25, 165))) + f'"/><path d="M{P(cx, cy)}L{P(0, cy+14)}" stroke="{c}" stroke-width="3.4"/>'
    for i in range(rows):
        y = -52 - i * 9.6; w = 19 - i * 1.55; r = 9.4 - i * .66
        for dx in ((-1, 1, 0) if i % 2 == 0 else (-.55, .55)):
            x = dx * w + q.uniform(-1, 1); o += e(x, y + r * .42, r, r * .78, '#2f40cf') + e(x, y - r * .22, r * .84, r * .70, '#5f78ff'); o += e(x, y - r * .18, r * .30, r * .32, '#ff9ccb' if i < 2 else '#ffffff')
    y = -52 - rows * 9.6
    for dx, dy, r in ((-4, 2, 4), (4, 2, 4), (0, -5, 4), (0, -12, 3)): o += e(dx, y + dy, r, r * 1.15, '#eef1ff' if dy < 0 else '#c3cfff')
    return o
def paintbrush(seed):
    q = random.Random(seed); o = '<path d="M0 2C-3 -34 3 -60 0 -96" fill="none" stroke="#7a3b4a" stroke-width="4.6" stroke-linecap="round"/><path d="M-1 -16Q-16 -26 -20 -44Q-6 -36 0 -22ZM1 -30Q14 -40 16 -58Q4 -50 -1 -36ZM0 -8Q12 -14 20 -28Q6 -26 -1 -14Z" fill="#3a9f5a"/>'
    for i in range(6):
        y = -46 - i * 11.5; n = 4 if i < 5 else 2; z = 1 - i * .07
        for j in range(n):
            a = (-62 + 124 * j / (n - 1)) * (1 - i * .06) + q.uniform(-6, 6); g = math.radians(a - 90); c, d_ = math.cos(g), math.sin(g); L = 25 * z; w = 7.6 * z; m = lambda f, v: P(L * f * c - w * v * d_, y + L * f * d_ + w * v * c)
            o += f'<path d="M{P(0, y)}C{m(.3, 1)} {m(.8, 1.2)} {m(1, 0)}C{m(.8, -1.2)} {m(.3, -1)} {P(0, y)}Z" fill="{("#e8332f", "#ff5a36", "#ff7a3c")[(i + j) % 3]}"/><path d="M{m(.62, .55)}Q{m(1.06, .5)} {m(1, 0)}Q{m(1.06, -.5)} {m(.62, -.55)}Z" fill="#ffc05a"/>'
    return o
def primrose(col, vein, eye, n=4):
    o = ''
    for i in range(n):
        g = 2 * math.pi * (i + .5) / n; m = lambda r, v: P(r * math.cos(g + v), r * .80 * math.sin(g + v)); b = 1.05 * 4 / n * .74
        o += f'<path d="M0 0L{m(15, -b)}Q{m(25, -b*.6)} {m(20, 0)}Q{m(25, b*.6)} {m(15, b)}Z" fill="{col}"/><path d="M{m(5, 0)}L{m(14, 0)}M{m(6, -.3)}L{m(13, -.34)}M{m(6, .3)}L{m(13, .34)}" stroke="{vein}" stroke-width="1.6" stroke-linecap="round"/>'
    return o + f'<ellipse rx="5" ry="4.2" fill="{eye}"/>'
F = {'b1': sym('bb1', bluebonnet(1)), 'b2': sym('bb2', bluebonnet(2, 8)), 'p': sym('ptb', paintbrush(3)), 'r': sym('prm', primrose('#ffa3cc', '#f0629f', '#ffe36b')), 'y': sym('crp', primrose('#ffd23f', '#ef9a2c', '#a5303a', 7))}
EDGE = [(-10, 2070), (70, 2086), (180, 2112), (320, 2138), (480, 2156), (660, 2168), (860, 2176), (1060, 2181), (1260, 2178), (1420, 2168), (1540, 2154), (1640, 2138), (1712, 2122)]
s.path(sm(EDGE) + 'V2204H-10Z', ugrad(0, 2080, 0, 2200, (0, '#2f9f63'), (1, '#146553'))); s.path(sm(EDGE), stroke='#8ed35f', sw=5)
swords(26, 2216, 410, 13, 116, 14, wd=.058)
q = random.Random(19); bed = []
for x0, x1, n, k0, k1, kinds in ((-6, 250, 13, .94, 1.24, 'b1 b2 b1 p b2 b1 p'), (250, 470, 8, .66, .92, 'b1 p b2 b1'), (470, 900, 9, .42, .58, 'b2 p b1'), (1290, 1500, 7, .52, .74, 'p b1 b2'), (1500, 1710, 11, .80, 1.10, 'b1 p b2 b1 b2')):
    kk = kinds.split()
    for i in range(n): x = x0 + (x1 - x0) * (i + q.uniform(.2, .8)) / n; k = q.uniform(k0, k1); bed.append((lerp(EDGE, max(-9, x)) + q.uniform(20, 58) * (.5 + k * .5), x, k, kk[i % len(kk)]))
for y, x, k, f in sorted(bed):
    y = min(y, 2212); use(F[f], x, y, k * q.choice((-1, 1)), k, q.uniform(-7, 7)); use(TUFT, x + q.uniform(-5, 5), y + 7, 1.25 * k * q.choice((-1, 1)), 1.05 * k, 0, q.choice(('#2f9a5c', '#46ad5c', '#1f7f5c')))
tufts([(x, lerp(EDGE, x) + q.uniform(14, 40)) for x in range(20, 1700, 42)], 1.0, ('#3fae62', '#8ed35f', '#1f7f5c', '#58b95c'))
for x in [24, 66, 112, 150, 196, 236, 276] + list(range(300, 1420, 58)) + [1452, 1500, 1548, 1600, 1652]:
    k = q.uniform(.62, .92); use(F[q.choice('rry')], x + q.uniform(-18, 18), min(2186, lerp(EDGE, x) + q.uniform(14, 34)), k)

s.save('/home/user/sky-book/art/open-ut-austin.svg')
