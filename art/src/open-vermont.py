import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('vermont')
s = Scene('open-vermont', u.palette, w=1700, h=2200, title=f'{u.name} under its GPU sky'.replace('\n', ' '),
          desc='Maple sugaring on a snowy March evening in Vermont: Chip, in a red plaid hat with ear flaps and on snowshoes, carries two pails of maple sap past a big tapped maple tree while a brown Morgan horse pulls a sap sled to a steaming sugarhouse, and behind them the gold domed bell tower of Ira Allen Chapel and the long brick hall of Old Mill stand above Lake Champlain, with the blue Adirondack Mountains in the sunset and northern lights in a dark green sky where every star is one GPU.')

# ------------------------------------------------------------------ colours
W0, W1, W2, W3, W4, W5 = '#fbfff9', '#e2f8f1', '#c3ebe9', '#98d3da', '#69b0c4', '#3f86a6'            # snow, from lit to deep shade
B0, B1, B2, B3, B4 = '#f2754a', '#db5536', '#bb4034', '#93313a', '#64243a'                          # brick
C0, C1, C2, C3 = '#fffaf0', '#ffeccd', '#cfdcec', '#9fb3d3'                                          # white trim: light, warm, shade, deep shade
G0, G1, G2, G3 = '#fff0b0', '#ffd23f', '#f5a623', '#c8741c'                                          # gold and lamp light
E0, E1, E2, E3, E4 = '#3fc58d', '#1f9a6d', '#13775a', '#0d5a4c', '#0a4343'                           # evergreen needles
D0, D1, D2, D3, D4 = '#c58a62', '#9a6048', '#744437', '#532f33', '#38202f'                           # bark and dark wood
O0, O1, O2, O3 = '#ffcf8a', '#e39a4f', '#bd7238', '#8a4c2d'                                          # new wood
S0, S1, S2, S3 = '#8d7bb0', '#6b5790', '#4f3f72', '#382c57'                                          # slate
M0, M1, M2, M3 = '#f2f8ff', '#c4d4e6', '#8fa4c0', '#5e7294'                                          # tin buckets
INK = '#0b2430'

# ------------------------------------------------------------------ small helpers
def sm(p, close=False, t=6):
    """smooth curve through points"""
    n = len(p); d = f'M{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n if close else n - 1):
        a = p[(i - 1) % n] if close or i else p[i]; b = p[i]; c = p[(i + 1) % n]; e = p[(i + 2) % n] if close or i + 2 < n else c
        d += f'C{f1(b[0]+(c[0]-a[0])/t)} {f1(b[1]+(c[1]-a[1])/t)} {f1(c[0]-(e[0]-b[0])/t)} {f1(c[1]-(e[1]-b[1])/t)} {f1(c[0])} {f1(c[1])}'
    return d + ('Z' if close else '')
def cont(p, t=6): return 'L' + sm(p, t=t)[1:]                       # the same curve, joined to an open path
def pg(*p): return 'M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in p) + 'Z'
def bx(x, y, w, h): return f'M{f1(x)} {f1(y)}h{f1(w)}v{f1(h)}h{f1(-w)}Z'
def ball(x, y, r, q=None): q = q or r; return f'M{f1(x-r)} {f1(y)}a{f1(r)} {f1(q)} 0 1 0 {f1(2*r)} 0a{f1(r)} {f1(q)} 0 1 0 {f1(-2*r)} 0Z'
def arch(x, top, bot, r, q=None): q = q or r; return f'M{f1(x-r)} {f1(bot)}V{f1(top+q)}A{f1(r)} {f1(q)} 0 0 1 {f1(x+r)} {f1(top+q)}V{f1(bot)}Z'
def lens(x, y, w, h): return f'M{f1(x-w/2)} {f1(y)}Q{f1(x)} {f1(y-h)} {f1(x+w/2)} {f1(y)}Q{f1(x)} {f1(y+h)} {f1(x-w/2)} {f1(y)}Z'
def symbol(svg): i = s._id('s'); s.defs.append(f'<g id="{i}">{svg}</g>'); return i
def grab(fn, *a, **k):
    """run drawing calls and hand back their svg instead of drawing it"""
    keep, s.out = s.out, []; fn(*a, **k); r = ''.join(s.out); s.out = keep; return r
def use(i, x, y, k=1, rot=0, kx=None, fill=None, op=None):
    s.raw(f'<use href="#{i}" transform="translate({f1(x)} {f1(y)})' + (f' rotate({f1(rot)})' if rot else '') + f' scale({kx if kx is not None else k:.3g} {k:.3g})"' + (f' fill="{fill}"' if fill else '') + (f' opacity="{op}"' if op else '') + '/>')
def lg(x1, y1, x2, y2, stops):
    """linear gradient in user units; stops = (0..1, colour[, opacity])"""
    i = s._id(); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}">' + ''.join(f'<stop offset="{q[0]:.3f}" stop-color="{q[1]}"' + (f' stop-opacity="{q[2]}"' if len(q) > 2 else '') + '/>' for q in stops) + '</linearGradient>'); return f'url(#{i})'
def vg(y0, y1, stops): return lg(0, y0, 0, y1, [((q[0] - y0) / (y1 - y0),) + tuple(q[1:]) for q in stops])
def rg(x, y, r, stops, sy=1):
    i = s._id(); s.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{f1(r)}" gradientTransform="translate({f1(x)} {f1(y)}) scale(1 {sy})">' + ''.join(f'<stop offset="{q[0]}" stop-color="{q[1]}" stop-opacity="{q[2]}"/>' for q in stops) + '</radialGradient>'); return f'url(#{i})'
def glow(x, y, r, col='#ffd97a', op=.55, sy=1): s.ellipse(x, y, r, r * sy, rg(x, y, r, [(0, col, op), (.45, col, op * .42), (1, col, 0)], sy))

# ------------------------------------------------------------------ sky, northern lights, stars
HOR = 1300                                                                                            # far shore of the lake
TX, TY, TK = 440, 1678, .934                                                                          # chapel tower: foot and scale
SKY = [(0, 1034), (TX - 58, 1034), (TX - 57, 982), (TX - 33, 982), (TX - 32, 898), (TX + 40, 898), (TX + 41, 982), (TX + 66, 982), (TX + 67, 1034), (1250, 1034), (1251, 1000), (1700, 1000)]
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=['#03202a', '#0e6b6a', '#ffcf8a'], avoid=[(0, 0, 26, 2200), (1674, 0, 26, 2200), (0, 0, 1700, 26)])      # no star so close to the edge that a trimmed page could lose it
R = random.Random(11)
def behind():
    s.rect(-2, -2, 1704, HOR + 8, vg(0, HOR, [(0, '#021c26'), (240, '#04323d'), (560, '#074b54'), (820, '#095d60'), (980, '#0f6e69'), (1040, '#268877'), (1086, '#79b78c'), (1128, '#e3d596'), (1168, '#ffd58a'), (1220, '#ffb066'), (HOR, '#ff8258')]))
    def curtain(pts, lo, hi, col, op, seed, step=19, lean=16, fade=0):
        """one hanging sheet of northern light: upright rays on a wavy hem, each fading out upwards"""
        r = random.Random(seed); g1 = s._id(); x0, xe = pts[0][0], pts[-1][0]
        s.defs.append(f'<linearGradient id="{g1}" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset=".3" stop-color="{col}" stop-opacity="{op*.62:.3f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>')
        def yat(x):
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                if xa <= x <= xb: t = (x - xa) / (xb - xa); t = t * t * (3 - 2 * t); return ya + (yb - ya) * t
            return pts[-1][1]
        x = x0; h = (lo + hi) / 2
        while x < xe:
            w = r.uniform(.6, 1.6) * step; h = max(lo, min(hi, h + r.uniform(-.30, .30) * (hi - lo))); q = h * r.uniform(.80, 1.12); f = min(1, (x - x0) / fade + .03) if fade else 1
            s.path(pg((x, yat(x)), (x + w + .5, yat(x + w)), (x + w + lean, yat(x + w) - q), (x + lean, yat(x) - q)), f'url(#{g1})', opacity=f'{f:.2f}' if f < 1 else None); x += w
        hem = 'M' + 'L'.join(f'{f1(x)} {f1(yat(x))}' for x in range(int(x0), int(xe) + 1, 14)); col2 = lg(x0, 0, xe, 0, [(0, col, 0 if fade else 1), (min(.99, fade / (xe - x0) + .02) if fade else .01, col, 1), (1, col, 1)])
        for w, o in ((74, .040), (50, .045), (28, .055), (9, .075)): s.path(hem, stroke=col2, sw=w, opacity=f'{o * op / .30:.3f}')
    curtain([(640, 690), (820, 640), (1010, 560), (1190, 560), (1370, 640), (1540, 610), (1720, 500)], 170, 330, '#8f7bff', .20, 5, 24, 26, 330)
    curtain([(-30, 880), (170, 800), (330, 780), (560, 860), (780, 900), (960, 840), (1120, 740), (1290, 730), (1460, 810), (1600, 790), (1730, 690)], 180, 430, '#25d694', .235, 8, 19, 20)
s.out[1:1] = [grab(behind)]

# thin clouds in the last light, all below the lowest stars
def streak(x, y, w, h, col, op=None): s.path(lens(x, y, w, h), col, opacity=op)
for x, y, w, h, c, o in ((250, 1112, 520, 11, '#fff2c4', .6), (830, 1098, 640, 12, '#fff2c4', .55), (1330, 1122, 560, 12, '#fff6d8', .6), (1020, 1142, 420, 9, '#ff9d6e', .55), (610, 1150, 520, 9, '#ffb27a', .5), (1560, 1158, 380, 9, '#ff9468', .5), (150, 1170, 380, 9, '#ff8a62', .5)): streak(x, y, w, h, c, o)

# ------------------------------------------------------------------ the Adirondacks, across the lake
def ridge(pts, fill, rim=None, sw=4):
    s.path(sm(pts) + f'L1704 {HOR+6}L-4 {HOR+6}Z', fill)
    if rim: s.path(sm(pts), stroke=rim, sw=sw)
FAR = [(-10, 1206), (60, 1186), (130, 1196), (215, 1158), (300, 1180), (360, 1168), (470, 1186), (560, 1166), (628, 1138), (690, 1150), (742, 1126), (800, 1148), (872, 1170), (940, 1158), (1012, 1180), (1100, 1192), (1180, 1172), (1236, 1140), (1284, 1112), (1326, 1138), (1384, 1166), (1470, 1180), (1560, 1160), (1640, 1182), (1712, 1172)]
ridge(FAR, vg(1108, HOR, [(1108, '#ffffff'), (1136, '#e6f3f9'), (1166, '#aacbe2'), (1198, '#80abd2'), (1240, '#8db0cb'), (HOR, '#c9b9b4')]), '#ffeec6', 5)
def onridge(pts, x):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1: q = (x - x0) / (x1 - x0); q = q * q * (3 - 2 * q); return y0 + (y1 - y0) * q
def spurs(pts, xs, reach, n, seed, col, op):
    """shadowed valleys that fan out below a summit"""
    r = random.Random(seed); d = ''
    for i in range(n):
        f = -1 + 2 * (i + .5) / n; x = xs + f * reach * .62 + r.uniform(-4, 4); y = onridge(pts, x) + 5 + r.uniform(0, 5); L = r.uniform(34, 62) * (1.1 - abs(f) * .45); dx = f * L * .75 + 7; w = r.uniform(5, 9)
        d += f'M{f1(x)} {f1(y)}Q{f1(x+dx*.2+w)} {f1(y+L*.5)} {f1(x+dx+w*.6)} {f1(y+L)}Q{f1(x+dx*.35-w*.4)} {f1(y+L*.62)} {f1(x)} {f1(y)}Z'
    s.path(d, col, opacity=op)
for xs, rc, n, sd in ((1284, 100, 7, 2), (742, 78, 5, 3), (628, 70, 5, 4), (215, 84, 6, 5), (1560, 78, 5, 6), (940, 74, 5, 7), (62, 58, 4, 8), (1180, 40, 3, 9)): spurs(FAR, xs, rc, n, sd, '#5f92c4', .55)
ridge([(-10, 1232), (90, 1222), (180, 1236), (280, 1214), (380, 1230), (480, 1218), (590, 1232), (700, 1206), (800, 1222), (900, 1236), (1010, 1216), (1110, 1230), (1210, 1204), (1330, 1222), (1430, 1236), (1540, 1212), (1640, 1228), (1712, 1216)], vg(1200, HOR, [(1200, '#4579b3'), (HOR, '#7a93b8')]))
ridge([(-10, 1262), (120, 1252), (240, 1268), (380, 1250), (520, 1264), (650, 1254), (780, 1244), (900, 1262), (1040, 1248), (1160, 1262), (1300, 1246), (1440, 1260), (1580, 1248), (1712, 1262)], vg(1244, HOR, [(1244, '#2a5a98'), (HOR, '#3f6fa5')]))
ridge([(-10, 1288), (160, 1282), (320, 1290), (500, 1281), (700, 1289), (860, 1283), (1040, 1290), (1220, 1282), (1420, 1289), (1712, 1281)], '#1c4478')

# ------------------------------------------------------------------ Lake Champlain
s.rect(-2, HOR, 1704, 262, vg(HOR, HOR + 260, [(HOR, '#f58a5f'), (HOR + 40, '#ffb768'), (HOR + 88, '#ffd98d'), (HOR + 130, '#ffb483'), (HOR + 172, '#e58594'), (HOR + 215, '#8d86b6'), (HOR + 260, '#4a86a8')]))
s.rect(-2, HOR - 1, 1704, 9, '#2c5a92')
for k in range(46): x = R.uniform(-60, 1760); y = HOR + 6 + R.random() ** 1.6 * 20; s.path(lens(x, y, R.uniform(120, 300), R.uniform(2.4, 5)), '#2c5a92' if y < HOR + 14 else '#4a6ea0')
for k in range(64):
    y = HOR + 24 + (k / 64) ** 1.25 * 168; w = R.uniform(60, 190) * (.7 + k / 90); x = R.uniform(-20, 1720); q = R.random()
    s.path(lens(x, y, w, 2.2 + k * .045), '#fff3c6' if q < .5 else '#e9736b' if q < .74 else '#6a86b4', opacity=.75 if q < .5 else .5)
# Juniper Island with its little light, and a ferry with its windows lit
s.path(sm([(842, HOR + 20), (866, HOR + 4), (900, HOR - 4), (940, HOR - 8), (984, HOR), (1016, HOR + 12), (1030, HOR + 20)]) + 'Z', '#173a63'); s.path(''.join(pg((x - 7, HOR + 6), (x, HOR - h), (x + 7, HOR + 6)) for x, h in ((872, 8), (884, 16), (897, 12), (926, 20), (938, 15), (951, 22), (966, 14), (980, 10))), '#173a63'); s.path(lens(936, HOR + 23, 220, 6), '#2c5a92')
s.path(pg((906, HOR + 2), (908, HOR - 22), (916, HOR - 22), (918, HOR + 2)), '#fff3dc'); s.rect(907, HOR - 30, 10, 8, G1); s.path(pg((905, HOR - 29), (912, HOR - 37), (919, HOR - 29)), '#d8342f')
def ferry(x, y, k):
    with s.at(x, y, k):
        s.path(lens(0, 8, 190, 10), '#c9666f', opacity=.7); s.path('M-78 -12H80L68 8H-66Z', '#1f4d86'); s.path('M-78 -12H80L78 -8H-76Z', '#ffffff'); s.rect(-56, -30, 104, 18, '#fff8ea'); s.rect(20, -30, 28, 18, '#d3dcec'); s.path(''.join(bx(-50 + i * 13, -26, 8, 8) for i in range(7)), G1)
        s.rect(-40, -46, 62, 16, '#fff8ea'); s.rect(6, -46, 16, 16, '#d3dcec'); s.path(''.join(bx(-35 + i * 13, -42, 8, 7) for i in range(4)), G1); s.rect(-44, -49, 72, 4, '#1f4d86'); s.rect(-8, -66, 16, 18, '#e23b36'); s.rect(-8, -62, 16, 5, '#ffffff'); s.path('M34 -30V-54', stroke='#1f4d86', sw=2.4)
ferry(1052, HOR + 88, .66)
s.path(lens(1036, HOR + 99, 180, 5), '#fff3c6', opacity=.8); s.path(lens(1080, HOR + 107, 130, 4), '#ffb052', opacity=.8)

# ------------------------------------------------------------------ windows and bricks shared by the buildings
def bricks(x, y, w, h, n, seed, col, z=8):
    r = random.Random(seed); s.path(''.join(bx(x + r.uniform(0, w - z), y + 4 * int(r.uniform(0, h / 4)), r.uniform(z * .6, z), 2) for _ in range(n)), col)
def pane(w, h, lit, trim=C1):
    """small sash window, foot centre at 0,0"""
    g = G1 if lit else '#3b3f72'
    return f'<path d="{bx(-w/2-2.2, -h-2.6, w+4.4, h+4.6)}" fill="{trim}"/><path d="{bx(-w/2, -h, w, h)}" fill="{g}"/><path d="{bx(-w/2, -h, w, h*.42)}" fill="{G0 if lit else "#56609a"}"/><path d="M0 {f1(-h)}V0M{f1(-w/2)} {f1(-h*.5)}H{f1(w/2)}" stroke="{G3 if lit else "#1f2550"}" stroke-width="1.5"/><path d="{bx(-w/2-3.4, 0, w+6.8, 2.6)}" fill="{trim}"/>'
def lancet(x, top, bot, r, lit=True, trim=C0, f=2.6, bars=3):
    """round headed window with glazing bars"""
    s.path(arch(x, top - f, bot + f * .7, r + f), trim); s.path(arch(x, top, bot, r), G1 if lit else '#34407a'); h = top + r
    s.path(f'M{f1(x-r)} {f1(h)}A{f1(r)} {f1(r)} 0 0 1 {f1(x+r)} {f1(h)}V{f1(h+(bot-h)*.3)}H{f1(x-r)}Z', G0 if lit else '#56609a')
    s.path(f'M{f1(x)} {f1(top)}V{f1(bot)}' + ''.join(f'M{f1(x-r)} {f1(h+(bot-h)*i/bars)}H{f1(x+r)}' for i in range(bars)), stroke=G3 if lit else '#1f2550', sw=1.5)

# ------------------------------------------------------------------ trees
def spruce(h, w, n, seed, snow=True, cool=0):
    """a spruce under snow, foot at 0,0; returns svg. Every tier: dark right half, lit left fringe, a pillow of snow on each shoulder"""
    r = random.Random(seed); o = []; q = lambda c: mix(c, '#2f6f96', cool)
    def add(d, c): o.append(f'<path d="{d}" fill="{c}"/>')
    add(bx(-h * .022, -h * .1, h * .044, h * .1), q(D3)); add(bx(h * .004, -h * .1, h * .018, h * .1), q(D4))
    for i in range(n):
        t = i / n; W = w * (1 - t) ** .92 * r.uniform(.95, 1.04) + w * .05; yb = -h * (.075 + .79 * t ** .97); th = h * (.33 - .13 * t); top = yb - th; m = max(2, round(5 - 3.2 * t))
        def lobes(sx):
            """drooping fringe from the middle to the tip"""
            p = []; 
            for j in range(m + 1):
                x = W * (j / m); lift = -h * .030 * (x / W) ** 1.7; p.append((sx * x, yb + lift + h * .018 * (1 - x / W)))
            d = ''
            for (x0, y0), (x1, y1) in zip(p, p[1:]): d += f'Q{f1(x0+(x1-x0)*.42)} {f1(max(y0,y1)+h*.030)} {f1(x0+(x1-x0)*.62)} {f1(max(y0,y1)+h*.026)}Q{f1(x0+(x1-x0)*.74)} {f1(y1-h*.004)} {f1(x1)} {f1(y1)}'
            return p, d
        slope = lambda sx: f'Q{f1(sx*W*.34)} {f1(yb-th*.24)} 0 {f1(top)}Z'
        if i:
            for sx, c in ((1, q(E4)), (-1, q(E3))): p, d = lobes(sx); o.append(f'<path transform="translate(0 {f1(h*.026)})" d="M0 {f1(top)}L{f1(p[0][0])} {f1(p[0][1])}{d}{slope(sx)}" fill="{c}"/>')
        for sx, base, hi in ((1, q(E3), None), (-1, q(E2), q(E1))):
            p, d = lobes(sx); add(f'M0 {f1(top)}L{f1(p[0][0])} {f1(p[0][1])}' + d + slope(sx), base)
            if hi: add(f'M{f1(-W*.12)} {f1(yb-th*.42)}L{f1(-W*.18)} {f1(yb+h*.020)}' + f'Q{f1(-W*.46)} {f1(yb+h*.026)} {f1(-W*.60)} {f1(yb+h*.012)}L{f1(-W*.99)} {f1(p[-1][1])}Q{f1(-W*.5)} {f1(yb-th*.12)} {f1(-W*.12)} {f1(yb-th*.42)}Z', hi)
        if snow:
            for sx, c, c2 in ((1, q(W3), None), (-1, q(W1), q(W0))):
                f0 = lambda u: (sx * W * u, (1 - u) ** 2 * top + 2 * u * (1 - u) * (yb - th * .24) + u * u * (yb - h * .030))     # the shoulder line of the tier
                up = [(x, y - h * .004) for x, y in (f0(.16), f0(.36), f0(.56), f0(.76), f0(.93))]; z = h * (.050 - .018 * t); lo = [(sx * W * .97, up[-1][1] + z * .42), (sx * W * .84, f0(.80)[1] + z * .92), (sx * W * .72, f0(.70)[1] + z * .62), (sx * W * .56, f0(.56)[1] + z * 1.18), (sx * W * .42, f0(.42)[1] + z * .78), (sx * W * .26, f0(.28)[1] + z * 1.22), (sx * W * .10, f0(.16)[1] + z * .9)]
                add(sm(up + lo, True), c)
                if c2: add(sm([f0(.24), f0(.45), f0(.66), f0(.86)] + [(-W * .70, f0(.68)[1] + z * .36), (-W * .46, f0(.45)[1] + z * .40), (-W * .24, f0(.24)[1] + z * .42)], True), c2)
    if snow: add(f'M0 {f1(-h*1.0)}Q{f1(-w*.05)} {f1(-h*.955)} {f1(-w*.115)} {f1(-h*.915)}Q{f1(-w*.06)} {f1(-h*.90)} {f1(-w*.03)} {f1(-h*.925)}Q{f1(w*.02)} {f1(-h*.895)} {f1(w*.05)} {f1(-h*.920)}Q{f1(w*.09)} {f1(-h*.90)} {f1(w*.115)} {f1(-h*.912)}Q{f1(w*.05)} {f1(-h*.955)} 0 {f1(-h*1.0)}Z', q(W0))
    return ''.join(o)
SP = [symbol(spruce(300, 86, 6, 3)), symbol(spruce(300, 96, 6, 8)), symbol(spruce(300, 80, 7, 21))]
SPF = [symbol(spruce(300, 90, 5, 4, cool=.40)), symbol(spruce(300, 80, 6, 5, cool=.40))]                # farther away, bluer
def baretree(h, seed, dark, light, spread=.55, snow=True):
    """a winter maple; returns svg with its foot at 0,0"""
    r = random.Random(seed); seg = {}
    def grow(x, y, a, L, w, d):
        b = a + r.uniform(-.16, .16); x1, y1 = x + math.cos(b) * L, y + math.sin(b) * L; mx, my = (x + x1) / 2 + math.cos(b + 1.57) * L * r.uniform(-.08, .08), (y + y1) / 2 + math.sin(b + 1.57) * L * r.uniform(-.08, .08)
        seg.setdefault(d, []).append((x, y, mx, my, x1, y1, w))
        if d >= 5: return
        for j in range(3 if d < 3 else 2):
            q = (j - (1 if d < 3 else .5)) * spread * r.uniform(.75, 1.25); grow(x1, y1, b + q + (-1.57 - b) * .10, L * r.uniform(.64, .82), w * .62, d + 1)
    grow(0, 0, -1.57, h * .27, h * .052, 0); o = ''
    for d in sorted(seg, reverse=True):
        w = seg[d][0][6]; o += f'<path d="' + ''.join(f'M{f1(a)} {f1(b)}Q{f1(c)} {f1(e)} {f1(f)} {f1(g)}' for a, b, c, e, f, g, _ in seg[d]) + f'" fill="none" stroke="{light if d > 3 else dark}" stroke-width="{max(1.5, w):.1f}" stroke-linecap="round"/>'
    if snow:
        o = f'<path d="M{f1(-h*.026)} 0Q{f1(-h*.02)} {f1(-h*.08)} {f1(-h*.022)} {f1(-h*.16)}H{f1(h*.022)}Q{f1(h*.02)} {f1(-h*.08)} {f1(h*.03)} 0Z" fill="{dark}"/>' + o + f''
        o += '<path d="' + ''.join(f'M{f1(a-w*.2)} {f1(b-w*.32)}Q{f1(c)} {f1(e-w*.36)} {f1(f)} {f1(g-w*.3)}' for d in (1, 2) for a, b, c, e, f, g, w in seg[d] if abs(f - a) > abs(g - b) * .5) + f'" fill="none" stroke="{W0}" stroke-width="{h*.012:.1f}" stroke-linecap="round"/>'
        o += f'<path d="M{f1(-h*.15)} {f1(h*.040)}Q{f1(-h*.08)} {f1(-h*.034)} {f1(-h*.01)} {f1(-h*.026)}Q{f1(h*.08)} {f1(-h*.040)} {f1(h*.16)} {f1(h*.040)}Z" fill="{W0}"/>'
    return o
BT = [symbol(baretree(230, 4, '#5a3450', '#8a5a72')), symbol(baretree(230, 9, '#5a3450', '#8a5a72', .62)), symbol(baretree(230, 15, '#5a3450', '#8a5a72', .5))]

# ------------------------------------------------------------------ near shore, then the top of the campus hill
s.path('M-4 1500' + ''.join(f'L{x} {1484 + (x * 37 % 13) - (10 if x // 22 % 2 else 0)}' for x in range(0, 1706, 22)) + 'V1560H-4Z', '#2a5f7e')
s.path('M-4 1510' + ''.join(f'L{x} {1500 + (x * 53 % 11) - (9 if x // 26 % 2 else 0)}' for x in range(0, 1706, 26)) + 'V1570H-4Z', '#1d4f6a')
s.path(sm([(-10, 1552), (200, 1540), (470, 1552), (760, 1530), (1060, 1546), (1380, 1532), (1712, 1548)]) + 'V1800H-10Z', vg(1530, 1700, [(1530, W3), (1700, W1)]))

# ------------------------------------------------------------------ Old Mill: a long brick hall with a slate steeple
OW = [symbol(pane(11, 18, True)), symbol(pane(11, 18, False))]
def oldmill(X, Y, k):
    tr = '#ffe3c2'; st = '#c98f8d'
    with s.at(X, Y, k):
        # steeple, behind the middle gable
        s.path(pg((-50, -262), (-37, -338), (37, -338), (50, -262)), S1); s.path(pg((14, -262), (12, -338), (37, -338), (50, -262)), S2)
        s.rect(-36, -390, 72, 54, B1); s.rect(17, -390, 19, 54, B2); s.rect(-40, -341, 80, 5, tr); bricks(-34, -388, 66, 48, 16, 2, B2, 7)
        for x in (-19, 0, 19): s.path(arch(x, -383, -350, 7.6), tr); s.path(arch(x, -380, -350, 5.2), G1); s.path(arch(x, -380, -366, 5.2), G0)
        s.path(''.join(arch(-36 + i * 8, -396, -389, 2.7) for i in range(10)), B3); s.path(pg((-50, -400), (-42, -392), (42, -392), (50, -400)), '#7d3b4b'); s.rect(-52, -404, 104, 5, '#a2546a')
        s.path('M-52 -404Q-30 -413 -23 -438L0 -548L23 -438Q30 -413 52 -404Z', S1); s.path('M7 -404L0 -548L23 -438Q30 -413 52 -404Z', S2); s.path('M-52 -404Q-30 -413 -23 -438L0 -548L-13 -438Q-18 -413 -30 -404Z', S0)
        s.path(''.join(f'M{f1(-23*(1-t)-1)} {f1(-438-110*t)}L{f1(23*(1-t)+1)} {f1(-438-110*t)}' for t in (.02, .17, .32, .47, .62)), stroke=S3, sw=1.8)
        s.path(pg((-15, -404), (0, -432), (15, -404)), S2); s.path(pg((-10, -404), (0, -424), (10, -404)), B1); s.path('M-17 -403L0 -434L17 -403', stroke=W0, sw=3.4)
        s.path('M-50 -406Q-32 -415 -25 -436', stroke=W0, sw=4.4); s.path('M0 -546V-572', stroke=INK, sw=2.6); s.circle(0, -556, 3.6, G1)
        for sx in (-1, 1):
            far = sx > 0; b = mix(B1, B2, .45) if far else B1; L = min(sx * 80, sx * 346)
            # chimneys and long slate roof with snow on it
            for c in (128, 158, 286): s.rect(sx * c - 7, -222, 14, 44, B2); s.rect(sx * c + 1, -222, 6, 44, B3); s.path(f'M{sx*c-9} -220V-225Q{sx*c} -232 {sx*c+9} -225V-220Z', W0)
            s.path(pg((L, -130), (L, -186), (L + 266, -186), (L + 266, -130)), S1); s.path(''.join(f'M{L} {y}H{L+266}' for y in (-174, -162, -150, -139)), stroke=S2, sw=1.8)
            r = random.Random(40 + sx); p = [(L + 266 * i / 13, -172 + (9 if i % 2 else -5) * r.uniform(.5, 1.2)) for i in range(14)]; s.path(f'M{L} -190H{L+266}' + cont(p[::-1]) + 'Z', W0 if not far else W1)
            # wall, windows in three rows
            s.rect(L, -130, 266, 130, b); bricks(L + 2, -124, 262, 116, 46, 60 + sx, B2 if not far else B3, 8); s.rect(L, -132, 266, 5, tr); s.rect(L, -9, 266, 9, st)
            for i in range(7):
                for j in range(3):
                    if i == 3 and j == 2: continue
                    use(OW[0 if (i * 5 + j * 3 + (2 if far else 0)) % 4 else 1], sx * (102 + i * 36), -93 + j * 37)
            # dormers
            for c in (120, 178, 238, 304):
                x = sx * c; s.rect(x - 9, -160, 18, 24, B2); s.rect(x - 5.5, -156, 11, 17, G1); s.path(f'M{x} -156V-139', stroke=G3, sw=1.4); s.path(pg((x - 14, -158), (x, -174), (x + 14, -158)), S3); s.path(f'M{x-15} -158L{x} -175L{x+15} -158', stroke=W0, sw=4.6)
            # small gable over the side door
            x = sx * 210; s.path(pg((x - 26, 0), (x - 26, -132), (x, -168), (x + 26, -132), (x + 26, 0)), mix(b, B0, .35)); s.path(f'M{x-29} -130L{x} -170L{x+29} -130', stroke=S3, sw=6); s.path(f'M{x-30} -133L{x} -174L{x+30} -133', stroke=W0, sw=4.6)
            for y in (-93, -56): use(OW[0], x - 9, y); use(OW[0], x + 9, y)
            s.circle(x, -140, 5, tr); s.circle(x, -140, 3, G1); s.path(pg((x - 19, 0), (x - 19, -30), (x, -48), (x + 19, -30), (x + 19, 0)), tr); s.path(arch(x, -34, 0, 10), '#17664f'); s.path(f'M{x} -34V0', stroke='#0b3f35', sw=1.6); s.path(f'M{x-22} -30L{x} -51L{x+22} -30', stroke=W0, sw=4.6)
            # end pavilion with its big gable
            a, z = (346, 478) if far else (-478, -346); m = (a + z) / 2
            s.path(pg((a, 0), (a, -132), (m, -222), (z, -132), (z, 0)), b); s.path(arch(m, -186, -120, 46), B2 if not far else B3); bricks(a + 3, -126, 126, 112, 20, 70 + sx, B2, 8)
            lancet(m, -170, -134, 6.5, True, tr, 2.2, 2); s.rect(a, -118, 132, 4, tr); s.rect(a, -9, 132, 9, st)
            for i in (-1, 0, 1):
                for j in range(3): use(OW[0 if (i + j * 2) % 3 else 1], m + i * 34, -84 + j * 34 - (4 if j < 2 else 0))
            s.path(f'M{a-5} -130L{m} -226L{z+5} -130', stroke=S3, sw=7); s.path(f'M{a-6} -134L{m} -231L{z+6} -134', stroke=W0, sw=6)
        # middle pavilion
        s.path(pg((-86, 0), (-86, -198), (0, -318), (86, -198), (86, 0)), B1); s.path(pg((62, 0), (62, -231), (86, -198), (86, 0)), B2); bricks(-82, -192, 140, 180, 52, 5, B2, 9); bricks(-26, -300, 46, 60, 10, 6, B2, 7)
        s.path(arch(0, -262, -178, 60), B2); s.path(f'M-60 -202A60 60 0 0 1 60 -202', stroke=tr, sw=4.5)
        s.rect(-11, -250, 22, 64, tr); s.rect(-8, -247, 16, 58, G1); s.rect(-8, -247, 16, 20, G0); s.path('M0 -247V-189M-8 -228H8M-8 -208H8', stroke=G3, sw=1.6)
        for q in (-1, 1): s.path(f'M{q*17} -189V-236Q{q*46} -224 {q*49} -189Z', tr); s.path(f'M{q*20} -192V-230Q{q*42} -220 {q*45} -192Z', G1); s.path(f'M{q*31} -192V-224M{q*20} -208H{q*42}', stroke=G3, sw=1.6)
        s.rect(-86, -176, 172, 5, tr)
        for x in (-34, 0, 34): lancet(x, -164, -82, 11, True, tr, 3, 5)
        s.rect(-86, -72, 172, 5, tr)
        for x in (-36, 36): s.rect(x - 11, -57, 22, 37, tr); s.rect(x - 8, -54, 16, 31, G1); s.rect(x - 8, -54, 16, 12, G0); s.path(f'M{x} -54V-23M{x-8} -39H{x+8}', stroke=G3, sw=1.6)
        s.path(arch(0, -58, -18, 11), tr); s.path(arch(0, -54, -21, 7.5), B3); s.rect(-86, -11, 172, 11, st)
        for x in (-13, 0, 13): lancet(x, -286 if x else -291, -264, 4.4, True, tr, 1.8, 1)
        s.path('M-93 -194L0 -323L93 -194', stroke=S3, sw=9); s.path('M-95 -199L0 -331L95 -199', stroke=W0, sw=7.5); s.path('M4 -329L95 -199', stroke=W2, sw=3)

# ------------------------------------------------------------------ Ira Allen Chapel: six white columns and the gold domed bell tower
def urn(x, y, k=1, c=C0): s.path(f'M{f1(x-3.4*k)} {f1(y)}h{f1(6.8*k)}l{f1(-1.6*k)} {f1(-4*k)}q{f1(4.4*k)} {f1(-3*k)} {f1(3.8*k)} {f1(-10*k)}h{f1(-2.6*k)}l{f1(-3*k)} {f1(-7*k)}l{f1(-3*k)} {f1(7*k)}h{f1(-2.6*k)}q{f1(-.6*k)} {f1(7*k)} {f1(3.8*k)} {f1(10*k)}Z', c)
def slots(x, y, w, h, n, c): s.path(''.join(bx(x + w * (i + .25) / n, y, w / n * .5, h) for i in range(n)), c)
def clock(x, y, r, sq=1):
    rx = r * sq; lf = ''
    for side in (-1, 1):
        for i in range(9):
            a = math.radians(100) + side * (.16 + i * .235); cx, cy = x + math.cos(a) * rx * 1.17, y + math.sin(a) * r * 1.17; b = math.degrees(a) + side * 62
            lf += f'<ellipse rx="{f1(r*.17)}" ry="{f1(r*.085)}" transform="translate({f1(cx)} {f1(cy)}) scale({sq} 1) rotate({f1(b)})"/>'
    s.raw(f'<g fill="{C0 if sq == 1 else C2}">{lf}</g>'); s.path(f'M{f1(x-rx*.62)} {f1(y+r*1.52)}Q{f1(x-rx*.2)} {f1(y+r*1.12)} {f1(x)} {f1(y+r*1.24)}Q{f1(x+rx*.2)} {f1(y+r*1.12)} {f1(x+rx*.62)} {f1(y+r*1.52)}', stroke=C0 if sq == 1 else C2, sw=3.2)
    s.path(f'M{f1(x-rx*.3)} {f1(y-r*.98)}Q{f1(x-rx*.22)} {f1(y-r*1.36)} {f1(x)} {f1(y-r*1.42)}Q{f1(x+rx*.22)} {f1(y-r*1.36)} {f1(x+rx*.3)} {f1(y-r*.98)}Z', C0 if sq == 1 else C2)
    s.ellipse(x, y, rx, r, C0 if sq == 1 else C2); s.ellipse(x, y, rx * .86, r * .86, '#fff3d6' if sq == 1 else '#dfe5ee')
    s.path(''.join(f'M{f1(x+math.sin(a)*rx*.64)} {f1(y-math.cos(a)*r*.64)}L{f1(x+math.sin(a)*rx*.80)} {f1(y-math.cos(a)*r*.80)}' for a in [i * math.pi / 6 for i in range(12)]), stroke=INK, sw=2 if sq == 1 else 1.2)
    s.path(f'M{f1(x)} {f1(y)}L{f1(x-rx*.26)} {f1(y+r*.37)}M{f1(x)} {f1(y)}L{f1(x+rx*.54)} {f1(y-r*.31)}', stroke=INK, sw=3 if sq == 1 else 1.6); s.circle(x, y, 2.6 if sq == 1 else 1.4, INK)
def chapel(X, Y, k):
    with s.at(X, Y, k):
        # eight sided hall behind, with a small gold cupola
        s.rect(196, -268, 210, 80, B2); s.path(pg((350, -268), (406, -268), (406, -188), (350, -188)), B3); bricks(200, -262, 146, 60, 18, 31, B3, 8)
        s.ellipse(262, -238, 13, 9, C0); s.ellipse(262, -238, 10, 6, G1); s.ellipse(378, -238, 8, 9, C2); s.ellipse(378, -238, 5.6, 6, G2)
        s.rect(188, -278, 226, 11, C0); s.rect(352, -278, 62, 11, C2); s.path('M190 -276Q220 -300 262 -306H340Q382 -300 412 -276Z', W1); s.path('M340 -306Q382 -300 412 -276H352Z', W3)
        s.rect(282, -322, 38, 18, C0); s.rect(306, -322, 14, 18, C2); s.rect(286, -344, 30, 23, G1); s.path(bx(285, -344, 5, 23) + bx(294, -344, 5, 23) + bx(303, -344, 5, 23), C0); s.rect(312, -344, 5, 23, C2); s.rect(281, -349, 40, 6, C0)
        s.path('M285 -349C285 -372 317 -372 317 -349Z', G1); s.path('M303 -366C312 -364 317 -358 317 -349H306Z', G2); s.path('M301 -366V-378', stroke=G1, sw=3)
        # side wing
        s.rect(384, -150, 78, 150, B2); s.path(pg((384, -158), (384, -186), (440, -186), (468, -158)), W2); s.rect(384, -160, 82, 10, C1); s.rect(384, -152, 82, 3, C3); bricks(388, -140, 70, 124, 22, 33, B3, 8); lancet(424, -122, -44, 15, True, C0, 3.6, 4); s.rect(384, -10, 78, 10, '#c98f8d')
        # brick shaft
        s.rect(-56, -434, 112, 434, lg(-56, 0, 56, 0, [(0, mix(B0, B1, .45)), (.5, B1), (1, mix(B1, B2, .4))])); s.rect(56, -434, 28, 434, B3); bricks(-53, -340, 106, 330, 92, 7, B2, 9); bricks(-53, -430, 106, 420, 40, 17, B0, 9); bricks(58, -420, 24, 260, 18, 8, B4, 7)
        s.rect(-59, -14, 118, 14, '#d7a7a0'); s.rect(59, -14, 28, 14, '#8f5c69')
        for y in (-318, -250, -182): s.rect(-10, y - 13, 20, 27, C0); s.rect(-7, y - 10, 14, 21, G1 if y != -250 else '#3b3f72'); s.rect(-7, y - 10, 14, 8, G0 if y != -250 else '#56609a'); s.path(f'M0 {y-10}V{y+11}M-7 {y}H7', stroke=G3 if y != -250 else '#1f2550', sw=1.5); s.rect(-12, y + 13, 24, 3.4, C0)
        for y in (-290, -222): s.rect(66, y - 12, 9, 25, C2); s.rect(68, y - 9, 5, 19, G2)
        s.path(arch(0, -140, -34, 29), B2); lancet(0, -130, -40, 19, True, C0, 4, 5)
        clock(0, -384, 31); clock(70, -384, 30, .27)
        # white belfry with open arches
        s.rect(-56, -434, 112, 5, B3); s.rect(-61, -443, 122, 10, C0); s.rect(61, -443, 28, 10, C2); s.rect(-66, -451, 132, 8, C0); s.rect(66, -451, 28, 8, C3); s.rect(-61, -444, 122, 2.4, C2)
        s.rect(-58, -470, 116, 19, C0); s.rect(58, -470, 28, 19, C2); slots(-36, -465, 72, 11, 10, C3); slots(63, -465, 18, 11, 3, C3); s.rect(-60, -473, 120, 4, C0); s.rect(60, -473, 28, 4, C2)
        s.rect(-54, -580, 108, 108, C0); s.rect(54, -580, 27, 108, C2); s.rect(-54, -580, 5, 108, W0); s.rect(38, -575, 3, 100, C2); s.rect(-41, -575, 3, 100, C2)
        lamp = vg(-566, -473, [(-566, '#c8662e'), (-540, G2), (-500, G1), (-473, G0)])
        s.path(f'M-34 -473V-526H-25V-541A25 25 0 0 1 25 -541V-526H34V-473Z', lamp); s.path('M0 -566V-546', stroke=D3, sw=3); s.path('M-14 -519Q-10 -524 -9 -534Q-8 -546 0 -546Q8 -546 9 -534Q10 -524 14 -519Z', D3); s.path('M-9 -534Q-8 -546 0 -546L-3 -521H-13Q-10 -526 -9 -534Z', D1); s.circle(0, -516, 3.4, D3)
        s.path('M-25 -541A25 25 0 0 1 25 -541', stroke=C2, sw=2.4)
        for x in (-28, 28): s.rect(x - 4.6, -522, 9.2, 49, C0); s.rect(x + 1.4, -522, 3.2, 49, C2); s.rect(x - 7.5, -527, 15, 5, C0)
        s.path('M60 -473V-532A7.5 26 0 0 1 75 -532V-473Z', G3); s.path('M64.5 -473V-526', stroke=C0, sw=3); s.path('M71.5 -473V-526', stroke=C3, sw=3)
        s.rect(-58, -590, 116, 11, C0); s.rect(58, -590, 28, 11, C2); s.path(''.join(bx(-55 + i * 6.6, -583, 3.2, 4) for i in range(17)), C2); s.rect(-65, -599, 130, 9, C0); s.rect(65, -599, 28, 9, C3); s.rect(-61, -591, 122, 2.2, C2)
        # railing with urns, then the eight sided stage
        s.rect(-55, -613, 110, 14, C0); s.rect(55, -613, 27, 14, C2); slots(-40, -609, 80, 8, 11, C3); s.rect(-57, -616, 114, 3.6, C0); s.rect(57, -616, 28, 3.6, C2)
        s.path(pg((-27, -612), (-27, -688), (-6, -688), (-6, -612)), C1); s.path(pg((-6, -612), (-6, -688), (36, -688), (36, -612)), C0); s.path(pg((36, -612), (36, -688), (59, -688), (59, -612)), C2)
        s.path(arch(15, -676, -624, 13), G1); s.path(arch(15, -676, -652, 13), G0); s.path('M15 -676V-624M2 -662H28M2 -644H28', stroke=G3, sw=1.7); s.path(arch(-16.5, -674, -624, 6, 11), G1); s.path(arch(47.5, -674, -624, 6.6, 11), G2)
        s.rect(-33, -697, 98, 9, C0); s.rect(38, -697, 27, 9, C3); s.rect(-29, -689, 90, 2.4, C2)
        for x, y, z, c in ((-50, -616, 1.15, C0), (50, -616, 1.15, C0), (80, -616, 1.05, C2), (-28, -697, .85, C0), (59, -697, .85, C2)): urn(x, y, z, c)
        # round lantern and the gold dome
        s.rect(-13, -706, 57, 9, C0); s.rect(26, -706, 18, 9, C2); s.rect(-9, -742, 49, 37, G1); s.rect(-9, -742, 49, 13, G2)
        for dx, w, c in ((-22, 6, C0), (-11, 7.4, C0), (3, 8, C0), (16, 7.4, C0), (24, 6, C2)): s.rect(15 + dx - w / 2, -742, w, 36, c)
        s.rect(-15, -751, 61, 9, C0); s.rect(27, -751, 19, 9, C2); s.rect(-11, -743, 53, 2.4, C2)
        s.path('M-12 -751C-13 -778 2 -793 15.5 -795C29 -793 44 -778 43 -751Z', G1); s.path('M15.5 -795C29 -793 44 -778 43 -751H26C29 -772 24 -786 15.5 -795Z', G2); s.path('M34 -783C41 -775 44 -764 43 -751H36C38 -764 38 -774 34 -783Z', G3); s.path('M-4 -757C-4 -772 1 -781 8 -787', stroke='#fffbe0', sw=4.4)
        s.path('M12 -795H19L17 -806H14Z', G2); s.circle(15.5, -808, 3.6, G1); s.path('M14 -810L15.5 -830L17 -810Z', G1)
        # porch: shaded brick wall, green doors, six columns, gable
        s.rect(90, -166, 292, 154, B3); bricks(94, -160, 284, 140, 60, 12, B4, 9)
        for x, w, h in ((180.8, 28, 66), (236, 38, 84), (291.2, 28, 66)):
            s.rect(x - w / 2 - 5, -12 - h - 5, w + 10, h + 5, C1); s.rect(x - w / 2, -12 - h, w, h, G1); s.rect(x - w / 2, -12 - h + 15, w, h - 15, '#17805f'); s.rect(x, -12 - h + 15, w / 2, h - 15, '#0f6450')
            s.path(''.join(bx(x + q * w * .25 - w * .16, -12 - h + 21 + j * (h - 18) * .5, w * .32, (h - 30) * .42) for q in (-1, 1) for j in (0, 1)), '#0b4c40'); s.path(f'M{x} {-12-h+15}V-12', stroke='#083a33', sw=2); s.circle(x - 3.4, -40, 1.9, G1); s.circle(x + 3.4, -40, 1.9, G1); s.path(f'M{x-w/2} {-12-h+14}H{x+w/2}M{x} {-12-h}V{-12-h+14}M{x-w*.25} {-12-h}V{-12-h+14}M{x+w*.25} {-12-h}V{-12-h+14}', stroke=C0, sw=1.7)
        for x, a, b in ((180.8, 9.5, 13.5), (236, 12.5, 12.5), (291.2, 9.5, 13.5)): s.ellipse(x, -125, a + 3.4, b + 3.4, C1); s.ellipse(x, -125, a, b, G1); s.path(f'M{x} {-125-b}V{-125+b}M{x-a} -125H{x+a}', stroke=G3, sw=1.6)
        for i in range(6):
            x = 98 + i * 55.2; s.path(pg((x - 9.6, -14), (x - 8, -152), (x + 8, -152), (x + 9.6, -14)), C0); s.path(pg((x + 2.6, -14), (x + 2.4, -152), (x + 8, -152), (x + 9.6, -14)), C2); s.path(f'M{f1(x-4)} -18L{f1(x-3.4)} -148', stroke=C1, sw=2); s.rect(x - 13, -18, 26, 6, C0); s.rect(x + 3, -18, 10, 6, C2)
            s.rect(x - 12, -160, 24, 6, C0); s.circle(x - 10.5, -153.5, 4.6, C0); s.circle(x + 10.5, -153.5, 4.6, C2); s.circle(x - 10.5, -153.5, 1.7, C3); s.circle(x + 10.5, -153.5, 1.7, C3)
        s.rect(82, -176, 308, 17, C0); s.rect(82, -168, 308, 2.2, C2); s.rect(82, -161, 308, 2.6, C3); s.rect(82, -184, 308, 9, C3); s.path(''.join(bx(84 + i * 8, -181, 4, 5) for i in range(38)), C0)
        s.path(pg((70, -181), (236, -256), (402, -181)), C0); s.path(pg((106, -185), (236, -243), (366, -185)), '#f6dfc6'); s.path(pg((106, -185), (236, -243), (366, -185), (352, -185), (236, -236), (120, -185)), '#dcc3b4')
        s.ellipse(236, -205, 24, 12.5, C0); s.ellipse(236, -205, 20, 9.4, '#2d5f86'); s.path('M216 -205H256M236 -214.4V-195.6M224 -212L248 -198M248 -212L224 -198', stroke=C0, sw=1.6); s.path('M206 -200Q190 -186 172 -194M266 -200Q282 -186 300 -194', stroke=C0, sw=3)
        s.path('M66 -181L236 -258L406 -181', stroke=S3, sw=5.5); s.path('M64 -185L236 -264L408 -185', stroke=W0, sw=6.5); s.path('M240 -262L408 -185', stroke=W2, sw=2.6)
        # broad steps
        for j, (y, h) in enumerate(((-12, 7), (-5, 8), (3, 9))): s.rect(80 - j * 7, y, 312 + j * 14, h, [C1, '#f0dccb', '#e2cfd0'][j]); s.rect(80 - j * 7, y + h - 2.6, 312 + j * 14, 2.6, C3)
oldmill(1262, 1646, .925)


# ------------------------------------------------------------------ the snowy Green: shrubs, trees, paths, lamps, students
def shrub(x, y, w, h):
    s.path(f'M{f1(x-w/2)} {f1(y)}C{f1(x-w*.56)} {f1(y-h*.8)} {f1(x-w*.3)} {f1(y-h*1.05)} {f1(x)} {f1(y-h)}C{f1(x+w*.3)} {f1(y-h*1.05)} {f1(x+w*.56)} {f1(y-h*.8)} {f1(x+w/2)} {f1(y)}Z', E2)
    s.path(f'M{f1(x+w*.1)} {f1(y)}C{f1(x+w*.34)} {f1(y-h*.3)} {f1(x+w*.3)} {f1(y-h*.8)} {f1(x+w*.2)} {f1(y-h*.98)}C{f1(x+w*.5)} {f1(y-h*.9)} {f1(x+w*.54)} {f1(y-h*.4)} {f1(x+w/2)} {f1(y)}Z', E3)
    s.path(f'M{f1(x-w*.5)} {f1(y-h*.52)}C{f1(x-w*.44)} {f1(y-h*1.04)} {f1(x-w*.2)} {f1(y-h*1.16)} {f1(x)} {f1(y-h*1.12)}C{f1(x+w*.24)} {f1(y-h*1.16)} {f1(x+w*.44)} {f1(y-h*1.0)} {f1(x+w*.5)} {f1(y-h*.55)}Q{f1(x+w*.38)} {f1(y-h*.76)} {f1(x+w*.26)} {f1(y-h*.6)}Q{f1(x+w*.14)} {f1(y-h*.84)} {f1(x)} {f1(y-h*.62)}Q{f1(x-w*.14)} {f1(y-h*.86)} {f1(x-w*.28)} {f1(y-h*.6)}Q{f1(x-w*.4)} {f1(y-h*.78)} {f1(x-w*.5)} {f1(y-h*.52)}Z', W0)
def lamp(x, y, h):
    glow(x, y - h * .90, h * .62, '#ffe08a', .6); s.ellipse(x, y + 1, h * .16, h * .03, W3); s.rect(x - h * .018, y - h * .78, h * .036, h * .78, '#0f4a45'); s.rect(x - h * .045, y - h * .07, h * .09, h * .07, '#0f4a45')
    s.path(pg((x - h * .05, y - h * .78), (x - h * .085, y - h * .95), (x + h * .085, y - h * .95), (x + h * .05, y - h * .78)), G1); s.path(pg((x - h * .02, y - h * .79), (x - h * .035, y - h * .94), (x + h * .02, y - h * .94), (x + h * .012, y - h * .79)), G0)
    s.path(pg((x - h * .11, y - h * .945), (x, y - h * 1.02), (x + h * .11, y - h * .945)), '#0f4a45'); s.path(f'M{f1(x-h*.10)} {f1(y-h*.96)}Q{f1(x)} {f1(y-h*1.10)} {f1(x+h*.10)} {f1(y-h*.96)}Q{f1(x)} {f1(y-h*1.0)} {f1(x-h*.10)} {f1(y-h*.96)}Z', W0)
# trees behind and between the buildings
s.path(sm([(-10, 1596), (180, 1586), (420, 1604), (700, 1640), (980, 1634), (1300, 1644), (1712, 1636)]) + 'V1860H-10Z', vg(1590, 1800, [(1590, W2), (1690, W1), (1800, W1)]))
for i, x, y, k in ((0, 24, 1640, 1.16), (1, 252, 1640, 1.02), (0, 330, 1622, .74), (1, 118, 1650, .92)): use(SPF[i], x, y, k)
use(SP[1], 872, 1664, .92); use(BT[1], 936, 1668, .80, kx=-.80)
chapel(TX - 14 * TK, TY, TK)
# cleared paths that cross on the Green
def edges(pts, w0, w1):
    """both sides of a path in perspective: pts run away from us, width shrinks from w0 to w1"""
    n = len(pts); L, Q = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]; dx, dy = b[0] - a[0], (b[1] - a[1]) * 2.6; q = math.hypot(dx, dy); w = w0 + (w1 - w0) * i / (n - 1); L.append((x - dy / q * w / 2, y + dx / q * w / 2 * .38)); Q.append((x + dy / q * w / 2, y - dx / q * w / 2 * .38))
    return L, Q
PC, PE = '#bcbfe0', '#8f94c4'
WAYS = [edges(*w) for w in (([(478, 1846), (548, 1768), (626, 1728), (652, 1706), (650, 1692)], 74, 36), ([(560, 1786), (700, 1738), (930, 1706), (1060, 1682), (1086, 1654)], 34, 16), ([(700, 1856), (890, 1762), (1080, 1720), (1160, 1700), (1200, 1684)], 62, 24))]
for L, Q in WAYS: s.path(sm(L), stroke=W0, sw=11, cap='butt'); s.path(sm(Q), stroke=W0, sw=10, cap='butt')
for L, Q in WAYS: s.path(sm(L), stroke=PE, sw=5, cap='butt')
for L, Q in WAYS: s.path(sm(L) + cont(Q[::-1]) + 'Z', PC)
s.rect(560, 1690.5, 190, 2.5, C3)
for x, y, w, h in ((388, 1690, 70, 30), (470, 1692, 58, 26), (522, 1696, 46, 22), (836, 1690, 62, 30), (1000, 1660, 54, 24), (1140, 1656, 44, 20), (1190, 1657, 40, 18), (1330, 1657, 44, 20), (1384, 1659, 56, 25), (1500, 1660, 60, 26)): shrub(x, y, w, h)
use(SP[2], 1420, 1676, .80)
for x, y, h in ((560, 1716, 92), (796, 1734, 100), (966, 1722, 92), (1182, 1700, 80), (1350, 1700, 80)): lamp(x, y, h)

def walker(x, y, h, coat, legs, skin, hat, act='walk', flip=False, pack=None):
    """a small student, facing right"""
    with s.at(x, y, h / 100, 0, flip):
        s.ellipse(0, 1, 30 if act != 'ski' else 56, 5, W3); dk = darken(coat, .2)
        if act == 'ski': s.path('M-52 1H50Q58 1 61 -6', stroke='#e8446a', sw=5); s.path('M-46 -6H56Q64 -6 67 -13', stroke='#ff8a5c', sw=5); s.path('M-14 -4L-6 -46M18 -8L4 -46', stroke=legs, sw=13); s.path('M36 -50L16 -2M-30 -56L-54 -4', stroke=INK, sw=3)
        else: s.path('M-14 -5L-4 -46M15 -5L4 -46', stroke=legs, sw=13); s.path('M-17 -3h12M12 -3h12', stroke='#4a2a3a', sw=8)
        if pack: s.path('M-14 -80C-30 -80 -30 -48 -14 -48Z', pack)
        s.path('M-15 -78Q-19 -60 -17 -38H18Q19 -62 13 -80Q0 -88 -15 -78Z', coat); s.path('M6 -82Q19 -62 18 -38H10Q12 -62 2 -84Z', dk)
        if act == 'ski': s.path('M6 -72Q22 -70 36 -50', stroke=dk, sw=10); s.path('M-8 -72Q-20 -66 -30 -56', stroke=coat, sw=10); s.circle(36, -50, 5.5, '#ffffff'); s.circle(-30, -56, 5.5, '#ffffff')
        else: s.path('M-2 -72Q4 -58 16 -52', stroke=dk, sw=10); s.circle(17, -51, 5.5, '#ffffff')
        s.circle(3, -95, 13, skin); s.path('M-11 -97Q-10 -114 4 -113Q17 -112 17 -98Q4 -103 -11 -97Z', hat); s.circle(3, -114, 5, '#ffffff'); s.path('M-9 -82Q3 -76 14 -83', stroke=lighten(hat, .3), sw=7)
        s.circle(10, -94, 1.9, INK)
walker(604, 1752, 58, '#ffd23f', '#3b3f72', SKIN[0], '#e8446a', pack='#a36bff'); walker(640, 1756, 56, '#ff7ab8', '#2c4a86', SKIN[1], '#17a58f')
walker(692, 1782, 56, '#2f8fe0', '#3b2b46', SKIN[2], '#ffb52e', 'ski', True)

# ------------------------------------------------------------------ steam: one rolling plume, white on the left, warm where it meets the sunset
def plume(cs, body, shade, lite):
    d = lambda k, ox, oy: ''.join(ball(x + r * ox, y + r * oy, r * k) for x, y, r in cs)
    s.raw('<g transform="translate(9 8)">'); s.path(d(1, 0, 0), shade); s.raw('</g>'); s.path(d(1, 0, 0), body); s.path(d(.80, -.17, -.16), lite)

# ------------------------------------------------------------------ the sugarhouse, where sap is boiled down to syrup
def sugarhouse(X, Y, k):
    with s.at(X, Y, k):
        s.path(sm([(-230, 10), (-120, 2), (60, -6), (168, -4), (222, 8), (176, 20), (60, 24), (-120, 26)], True), W3)
        # long side wall, boards in shade
        s.path(pg((-196, -14), (0, 0), (0, -112), (-196, -122)), '#a35a35'); s.path(''.join(f'M{x} {f1(-14+(x+196)*.071)}V{f1(-122+(x+196)*.051)}' for x in range(-184, 0, 14)), stroke='#7f4229', sw=2.4); s.path(pg((-196, -112), (0, -100), (0, -112), (-196, -122)), '#6e3a2c')
        for x in (-150, -78):                                                    # windows with bottles of syrup, pale to dark
            y = -84 + (x + 196) * .06; s.path(pg((x - 4, y - 5), (x + 48, y - 2), (x + 48, y + 48), (x - 4, y + 45)), O0); s.path(pg((x, y), (x + 44, y + 2.6), (x + 44, y + 43), (x, y + 40.5)), G0)
            for i, c in enumerate(('#ffc94a', '#f59a23', '#d9661c', '#a63d1a')): bxx = x + 4 + i * 10; s.path(f'M{bxx} {f1(y+40)}V{f1(y+22)}q0 -4 2.4 -5v-6h3.6v6q2.4 1 2.4 5v{f1(18)}Z', c)
            s.path(f'M{x+22} {f1(y+1)}V{f1(y+42)}M{x} {f1(y+10)}L{x+44} {f1(y+12.6)}', stroke='#7f4229', sw=2.4)
        # firewood under the eaves
        r = random.Random(4)
        for j in range(2):
            for i in range(10):
                x = -190 + i * 11 + (5 if j % 2 else 0); y = -16 + (x + 196) * .071 - 5 - j * 10; s.circle(x, y, 5.8, D2); s.circle(x - .6, y - .6, 4, '#e8b27a'); s.circle(x - .6, y - .6, 1.7, O2)
        s.path(sm([(-198, -34), (-184, -44), (-150, -40), (-120, -41), (-88, -33), (-90, -28), (-130, -31), (-170, -32), (-196, -30)], True), W1)
        # gable front, boards in the light
        s.path(pg((0, 0), (0, -112), (76, -192), (152, -112), (152, 0)), '#d98246'); s.path(''.join(f'M{x} 0V{f1(-112-(76-abs(x-76))*1.05)}' for x in range(12, 152, 13)), stroke='#b9632f', sw=2.4)
        s.path(pg((0, -112), (76, -192), (152, -112), (152, -98), (76, -176), (0, -98)), '#8a4429')
        # wide open door: the fire, the long pan and the steam over it
        s.rect(26, -92, 100, 92, '#7f4229'); s.rect(32, -86, 88, 86, vg(-86, 0, [(-86, '#ffdf7e'), (-40, '#ffb63e'), (0, '#ff8a3a')]))
        s.path(ball(52, -66, 15) + ball(72, -74, 18) + ball(94, -66, 15) + ball(62, -58, 14) + ball(84, -58, 14), '#fff6d8'); s.path(bx(40, -47, 72, 15), M1); s.path(bx(40, -47, 72, 4), W0); s.path(bx(40, -36, 72, 4), M2); s.rect(43, -32, 66, 32, '#3b2b46'); s.rect(52, -26, 22, 17, '#ff6b2d'); s.path('M56 -9q-2 -8 4 -13q1 5 5 4q4 4 2 9Z', '#ffe27a'); s.rect(82, -26, 20, 17, '#58406a'); s.rect(43, -3, 66, 3, D4)
        s.path(pg((26, -92), (4, -84), (4, 5), (26, 0)), '#b9632f'); s.path(pg((126, -92), (147, -84), (147, 5), (126, 0)), '#a35a35'); s.path('M6 -20L24 -72M129 -72L145 -20', stroke='#e8a465', sw=4)
        s.circle(76, -124, 13, O0); s.circle(76, -124, 9.5, G0); s.path('M76 -133.5V-114.5M66.5 -124H85.5', stroke='#7f4229', sw=2.4)
        s.path(sm([(-200, -2), (-170, -14), (-130, -6), (-96, -12), (-52, 0), (-12, -8), (6, 6), (24, 4), (26, 12), (-20, 16), (-120, 10), (-200, 8)], True), W0); s.path(sm([(128, 4), (140, -8), (156, -10), (176, 2), (170, 10), (134, 12)], True), W0)
        # warm light falls out of the door
        s.path(pg((32, 2), (120, 2), (176, 46), (22, 46)), lg(0, 0, 0, 46, [(0, '#ffc85e', .85), (1, '#ffe7a6', 0)]))
        # roof: thick snow on the near slope, tin edge below it
        s.path(pg((-14, -96), (76, -190), (-116, -206), (-208, -112)), '#5f7fa6'); s.path(sm([(-20, -103), (28, -156), (76, -206), (-20, -214), (-118, -222), (-168, -170), (-216, -118), (-196, -108), (-170, -116), (-140, -104), (-112, -113), (-82, -101), (-56, -110), (-38, -98)], True, 7), W1)
        s.path(sm([(-30, -118), (22, -168), (66, -203), (-20, -210), (-112, -218), (-150, -180), (-120, -190), (-60, -196), (0, -190), (10, -172)], True, 7), W0); s.path(sm([(-216, -118), (-196, -108), (-170, -116), (-140, -104), (-112, -113), (-82, -101), (-56, -110), (-38, -98), (-20, -103)]) + 'L-22 -110' + cont([(-38, -106), (-56, -118), (-82, -109), (-112, -121), (-140, -112), (-170, -124), (-196, -116), (-212, -124)]) + 'Z', W2)
        s.path('M-14 -100L76 -194L168 -98', stroke='#7a4a34', sw=9); s.path('M-16 -108L76 -204L172 -104', stroke=W0, sw=12); s.path('M82 -196L172 -103', stroke=W2, sw=4)
        s.path(''.join(f'M{f1(x)} {f1(y)}l2.6 {L}l2.6 {-L}Z' for x, y, L in ((-204, -111, 13), (-186, -111, 19), (-160, -110, 12), (-134, -104, 21), (-104, -109, 14), (-74, -102, 18), (-46, -104, 12))), '#d6f3fb')
        # vent on the ridge
        s.path(pg((-68, -208), (-4, -203), (-4, -240), (-68, -245)), '#8a4429'); s.path(pg((-62, -214), (-10, -210), (-10, -236), (-62, -240)), '#ffd98a'); s.path(pg((-4, -203), (22, -210), (22, -246), (-4, -240)), '#b9632f')
        s.path(pg((-80, -240), (-2, -234), (30, -244), (14, -262), (-62, -268)), '#5f7fa6'); s.path(sm([(-84, -243), (-66, -270), (-20, -274), (16, -268), (34, -247), (18, -245), (-2, -239), (-28, -246), (-56, -240)], True, 7), W0); s.path(sm([(34, -247), (18, -245), (-2, -239), (4, -252), (16, -264)], True, 7), W2)

# hill with the sled road
s.path(sm([(-10, 1790), (150, 1782), (340, 1794), (560, 1812), (820, 1800), (1080, 1782), (1360, 1770), (1712, 1756)]) + 'V2210H-10Z', vg(1770, 2040, [(1770, W1), (1860, W2), (2040, W3)])); s.path(sm([(-10, 1790), (150, 1782), (340, 1794), (560, 1812), (820, 1800), (1080, 1782), (1360, 1770), (1712, 1756)]), stroke=W0, sw=7)
use(SP[1], 40, 1840, 1.62); use(SP[0], 214, 1812, 1.34); use(SP[2], 330, 1806, .92)
# steam from the vent, up past the spruces
plume([(92, 1650, 15), (112, 1632, 19), (90, 1606, 24), (118, 1584, 27), (90, 1552, 31), (124, 1528, 34), (94, 1494, 37), (134, 1468, 39), (100, 1430, 43), (148, 1404, 43), (116, 1364, 47), (166, 1340, 45), (136, 1298, 47), (186, 1276, 42), (160, 1234, 42), (206, 1216, 35), (184, 1180, 35), (222, 1162, 27), (208, 1132, 24), (232, 1116, 15), (228, 1096, 9)],
      vg(1090, 1660, [(1090, '#ffe2bd'), (1330, '#ffecd6'), (1500, '#e6f4f3'), (1660, '#cfe9ec')]), vg(1090, 1660, [(1090, '#ffb98a'), (1340, '#f3ad97'), (1500, '#8fb9cf'), (1660, '#5f9bb5')]), vg(1090, 1660, [(1090, '#fff6e2'), (1500, '#ffffff'), (1660, '#ffffff')]))
sugarhouse(136, 1884, 1.02)

# ------------------------------------------------------------------ a Morgan horse and the sap sled
HB, HL, HD, HK, HK2 = '#a24a2b', '#c9673a', '#793226', '#2b1a30', '#5a4060'                          # bay coat, lit, shade; black points
def horse():
    def limb(p, col): s.path(sm(p, True, 6.5), col)
    def hoof(*p): s.path(pg(*p), '#1e1424')
    # far legs
    limb([(-58, -140), (-84, -122), (-106, -108), (-114, -98), (-109, -88), (-103, -72), (-104, -62), (-92, -60), (-92, -72), (-94, -88), (-78, -98), (-50, -114)], HD); limb([(-113, -100), (-109, -88), (-103, -70), (-105, -60), (-91, -57), (-91, -72), (-94, -89), (-102, -98)], HK); hoof((-107, -61), (-91, -58), (-93, -43), (-114, -47))
    limb([(78, -148), (86, -112), (100, -88), (108, -70), (113, -44), (112, -26), (108, -14), (121, -14), (125, -28), (127, -48), (127, -74), (122, -94), (118, -126)], HD); limb([(103, -82), (108, -68), (113, -44), (112, -26), (107, -13), (122, -13), (125, -28), (127, -48), (127, -74), (120, -88)], HK); hoof((106, -14), (122, -14), (125, 0), (100, 0))
    # tail
    s.path('M100 -186C128 -190 150 -160 154 -118C156 -88 150 -58 158 -30C140 -36 132 -48 130 -62C128 -44 122 -38 114 -34C120 -60 118 -92 114 -118C112 -140 108 -156 98 -168Z', HK); s.path('M106 -180C126 -178 142 -152 144 -116C145 -94 141 -74 143 -56M112 -168C124 -152 130 -128 130 -100C130 -86 128 -76 129 -70', stroke=HK2, sw=4)
    # barrel, neck and hindquarters
    s.path(sm([(-112, -290), (-92, -287), (-68, -264), (-48, -224), (-26, -205), (10, -196), (40, -199), (72, -206), (98, -192), (112, -164), (113, -138), (100, -112), (74, -108), (50, -108), (20, -98), (-22, -100), (-50, -108), (-74, -118), (-90, -142), (-90, -170), (-90, -204), (-102, -232), (-116, -248), (-124, -270)], True, 6.3), HB)
    s.path(sm([(-60, -112), (-30, -104), (10, -104), (46, -112), (74, -112), (98, -114), (108, -132), (90, -128), (60, -130), (20, -122), (-24, -122), (-58, -128)], True, 6), HD, opacity=.75)
    s.path(sm([(-20, -198), (12, -190), (44, -193), (72, -199), (92, -188), (78, -184), (46, -183), (12, -180), (-16, -186)], True, 6), HL); s.path(sm([(-96, -236), (-84, -206), (-80, -172), (-72, -150), (-84, -146), (-88, -170), (-90, -204), (-100, -230)], True, 6), HL)
    # near hind leg
    limb([(48, -176), (46, -140), (50, -114), (62, -92), (78, -70), (79, -48), (75, -26), (68, -13), (82, -13), (88, -28), (92, -48), (98, -68), (100, -88), (108, -114), (116, -144), (108, -172), (80, -196)], HB); s.path(sm([(98, -120), (108, -114), (116, -144), (108, -172), (104, -150)], True), HD, opacity=.6)
    limb([(72, -80), (78, -70), (79, -48), (75, -26), (67, -12), (83, -12), (88, -28), (92, -48), (98, -68), (99, -84), (86, -84)], HK); hoof((66, -13), (83, -13), (86, 0), (58, 0)); s.path('M75.5 -28Q81 -25 88 -28L83.5 -12.5H66.5Q74 -18 75.5 -28Z', '#fff4e6'); s.path('M56 -128Q64 -104 80 -92', stroke=HD, sw=4)
    # near foreleg
    limb([(-70, -150), (-66, -112), (-61, -84), (-62, -66), (-57, -44), (-57, -26), (-61, -13), (-47, -13), (-45, -28), (-45, -46), (-45, -66), (-44, -84), (-36, -110), (-30, -146), (-48, -162)], HB); limb([(-61, -82), (-62, -66), (-57, -44), (-57, -26), (-62, -12), (-46, -12), (-45, -28), (-45, -46), (-45, -66), (-46, -80)], HK); hoof((-62, -13), (-46, -13), (-44, 0), (-70, 0)); s.path('M-36 -148Q-40 -122 -46 -106', stroke=HD, sw=4)
    # head
    s.path(sm([(-126, -270), (-112, -262), (-108, -248), (-116, -236), (-130, -230), (-148, -222), (-160, -212), (-172, -212), (-179, -222), (-177, -234), (-166, -248), (-152, -268), (-139, -288), (-126, -296), (-114, -290)], True, 6.2), HB)
    s.path(sm([(-112, -262), (-108, -248), (-116, -236), (-130, -230), (-148, -222), (-160, -212), (-170, -213), (-156, -224), (-136, -238), (-122, -250)], True, 6), HD, opacity=.8)
    s.path(sm([(-172, -212), (-179, -222), (-177, -234), (-170, -242), (-162, -234), (-158, -222), (-162, -213)], True, 6), '#5b3140'); s.ellipse(-172.5, -228, 3, 4.2, HK); s.path('M-176 -217Q-168 -217 -161 -221', stroke=HK, sw=2.4)
    s.path('M-141 -289C-134 -284 -140 -276 -148 -264C-156 -250 -164 -242 -174 -238C-168 -246 -158 -260 -152 -269C-147 -278 -144 -286 -141 -289Z', '#fff4e6')
    s.ellipse(-134, -262, 6, 7, HK); s.circle(-136, -264.5, 2.2, '#ffffff'); s.path('M-143 -268Q-135 -276 -126 -268', stroke=HD, sw=3.4)
    # ears, forelock, mane
    s.path('M-128 -292C-134 -304 -132 -318 -126 -324C-118 -316 -114 -304 -116 -292Z', HD); s.path('M-114 -290C-118 -304 -114 -318 -107 -324C-100 -314 -99 -302 -102 -288Z', HB); s.path('M-111 -294C-113 -304 -111 -312 -107 -317C-103 -309 -103 -302 -105 -294Z', '#e6a184')
    s.path(pg((-130, -290), (-104, -292), (-100, -262), (-124, -256)), HB)
    s.path('M-122 -298C-112 -304 -98 -298 -88 -286C-70 -268 -54 -240 -38 -214C-34 -206 -40 -198 -46 -194C-46 -206 -52 -214 -56 -218C-54 -206 -58 -196 -66 -190C-64 -206 -70 -220 -74 -226C-74 -216 -78 -210 -84 -206C-82 -222 -88 -236 -92 -242C-94 -236 -98 -234 -102 -232C-98 -248 -102 -262 -106 -270C-112 -266 -116 -262 -120 -254C-120 -270 -124 -284 -132 -280C-134 -288 -130 -294 -122 -298Z', HK)
    s.path('M-112 -292C-96 -288 -82 -268 -72 -246M-96 -290C-78 -274 -62 -250 -52 -226M-112 -280C-104 -274 -98 -262 -96 -252', stroke=HK2, sw=3.6)
    # harness: bridle, collar, pad with bells, straps
    LE = '#d8342f'
    s.path('M-108 -270L-160 -221M-150 -270Q-140 -250 -146 -226M-112 -284L-106 -262', stroke=INK, sw=4.4); s.circle(-158, -221, 4.6, G1); s.circle(-158, -221, 2, HK); s.circle(-118, -272, 3, G1)
    s.path('M-40 -222C-34 -196 -50 -154 -86 -134', stroke=INK, sw=17); s.path('M-45 -219C-39 -194 -55 -158 -88 -139', stroke=G1, sw=5); s.circle(-40, -226, 5.6, G1)
    s.path('M-8 -207C-2 -180 -4 -132 -14 -102', stroke=LE, sw=11); s.path('M70 -204C82 -186 90 -166 92 -150', stroke=LE, sw=7); s.path('M-4 -150Q40 -138 78 -146Q100 -150 115 -146', stroke=LE, sw=8); s.path('M-62 -156Q20 -146 70 -128Q110 -112 160 -92', stroke=INK, sw=5)
    for t in (.06, .22, .38, .54, .70, .86): x = (1-t)**3*-8 + 3*(1-t)**2*t*-2 + 3*(1-t)*t*t*-4 + t**3*-14; y = (1-t)**3*-207 + 3*(1-t)**2*t*-180 + 3*(1-t)*t*t*-132 + t**3*-102; s.circle(x, y, 4.4, G1); s.circle(x - 1.2, y - 1.4, 1.5, G0)
    s.circle(-8, -210, 5, G1); s.circle(-4, -150, 4.6, G1)
def tin(x, y, w, h, full=True, tilt=0, bail=True):
    """a tin sap bucket; x,y = middle of the rim"""
    with s.at(x, y, 1, tilt):
        b = w * .40
        if bail: s.path(f'M{f1(-w/2)} 0C{f1(-w*.46)} {f1(-w*.62)} {f1(w*.46)} {f1(-w*.62)} {f1(w/2)} 0', stroke=M3, sw=max(2, w * .035))
        s.path(f'M{f1(-w/2)} 0L{f1(-b)} {f1(h)}A{f1(b)} {f1(w*.10)} 0 0 0 {f1(b)} {f1(h)}L{f1(w/2)} 0Z', lg(-w / 2, 0, w / 2, 0, [(0, M1), (.22, M0), (.42, M1), (.72, M2), (1, M3)]))
        for q in (.30, .72): z = w / 2 + (b - w / 2) * q; s.path(f'M{f1(-z)} {f1(h*q)}A{f1(z)} {f1(w*.10)} 0 0 0 {f1(z)} {f1(h*q)}', stroke=M3, sw=max(1.6, w * .026))
        s.ellipse(0, 0, w / 2, w * .125, M3); s.ellipse(0, 0, w * .455, w * .096, '#a8ecf5' if full else '#54678a')
        if full: s.path(f'M{f1(-w*.30)} {f1(w*.02)}Q{f1(-w*.1)} {f1(-w*.05)} {f1(w*.12)} {f1(-w*.01)}', stroke='#ffffff', sw=max(1.6, w * .035))
def sled():
    s.ellipse(300, 6, 170, 9, W4, opacity=.55)
    # far runner, then the bed
    s.path('M186 -70Q160 -66 164 -40Q170 -14 204 -13H436v7H200Q158 -8 154 -40Q152 -78 188 -79Z', O3); s.path('M160 -92L190 -52', stroke=INK, sw=5); s.path('M150 -98L172 -84', stroke=O1, sw=8)
    for x in (216, 306, 396): s.rect(x, -48, 13, 44, O3)
    s.rect(184, -56, 256, 12, O2); s.rect(184, -56, 256, 4.5, O0)
    # near runner with its curled nose
    s.path('M180 -62Q148 -60 150 -30Q154 4 194 5H444v-10H200Q164 -8 162 -32Q162 -50 182 -51Z', O1); s.path('M150 -30Q154 4 194 5H444v-3.6H196Q160 0 156 -30Z', '#5b6f93')
    # wooden gathering tub with tin hoops
    s.path('M212 -56L220 -166H330L338 -56Z', O1); s.path('M300 -56L304 -166H330L338 -56Z', O2); s.path('M218 -56L225 -166H240L236 -56Z', O0); s.path(''.join(f'M{f1(212+i*18)} -56L{f1(220+i*15.7)} -166' for i in range(1, 7)), stroke=O3, sw=2)
    for y0, a in ((-74, 0), (-112, 1), (-148, 2)): q = (-56 - y0) / 110 * 8; s.path(f'M{f1(212+q)} {y0}Q275 {y0+9} {f1(338-q)} {y0}', stroke=M2, sw=6.4); s.path(f'M{f1(213+q)} {y0-1}Q240 {y0+4} 262 {y0+5}', stroke=M0, sw=2.4)
    s.ellipse(275, -166, 55, 11, O3); s.ellipse(275, -165, 48, 8, '#a8ecf5'); s.path('M240 -164Q262 -170 282 -165', stroke='#ffffff', sw=3)
    tin(196, -92, 30, 36, False)
def driver():
    CO, CD = '#ffb52e', '#e08a17'; SK = '#8d5a3b'
    s.path('M372 -100L366 -58H382L388 -96M396 -100L398 -58H414L408 -104', '#2c4a86'); s.path('M362 -58q-10 0 -10 8h32v-9ZM396 -58q-8 0 -9 8h32v-9Z', '#4a2a3a')
    s.path(sm([(368, -196), (360, -160), (358, -104), (384, -94), (418, -100), (416, -160), (404, -198), (386, -204)], True, 6.4), CO); s.path(sm([(396, -204), (408, -160), (404, -98), (418, -100), (416, -160), (404, -198)], True, 6.4), CD); s.path('M361 -120Q388 -112 417 -118', stroke='#7a3b52', sw=6)
    s.circle(382, -222, 21, SK); s.path('M362 -222q-5 3 -2 7l5 1Z', SK); s.path('M368 -210Q374 -204 381 -207', stroke='#5c2f22', sw=2.6); s.circle(369, -223, 2.7, INK); s.ellipse(377, -214, 4, 3, '#c8705a')
    s.path('M360 -230C358 -256 408 -258 404 -222C396 -232 380 -234 360 -230Z', '#17a58f'); s.path('M390 -249C402 -244 406 -234 404 -222C400 -227 395 -230 390 -231Z', '#0f7f78'); s.path('M359 -228Q382 -238 405 -221', stroke='#8ff0d8', sw=8); s.circle(386, -252, 8, '#8ff0d8')
    s.path('M368 -202Q384 -192 402 -202', stroke='#e8446a', sw=11); s.path('M398 -198Q414 -190 424 -176', stroke='#e8446a', sw=9)
def horse_sled(X, Y, k):
    with s.at(X, Y, k):
        s.ellipse(8, 3, 138, 11, W4, opacity=.55); sled(); driver()
        horse()
        # reins, in the driver's mittens
        s.path('M-158 -221Q-90 -196 -8 -210Q160 -190 334 -160', stroke=INK, sw=3.4); s.path('M380 -188Q360 -166 336 -160', stroke='#e08a17', sw=15); s.circle(334, -160, 8.5, '#17a58f')

# the sled on its way to the sugarhouse, with the track it leaves
TRK = [(792, 1928), (900, 1926), (1160, 1914), (1420, 1880), (1712, 1846)]
for dy in (0, 15): s.path(sm([(x, y + dy) for x, y in TRK]), stroke=W4, sw=5)
for x in range(812, 1700, 34):
    y = next(ya + (yb - ya) * (x - xa) / (xb - xa) for (xa, ya), (xb, yb) in zip(TRK, TRK[1:]) if xa <= x <= xb) + (5 if x // 34 % 2 else 10); s.ellipse(x, y, 6.5, 2.8, W4)
horse_sled(465, 1932, .745)

# ------------------------------------------------------------------ foreground hill
FG = [(-10, 2046), (140, 2010), (330, 2012), (560, 2052), (800, 2062), (1020, 2030), (1260, 2010), (1480, 1996), (1712, 1960)]
s.path(sm(FG) + 'V2210H-10Z', vg(1960, 2200, [(1960, W0), (2060, W1), (2200, W3)])); s.path(sm(FG), stroke='#ffffff', sw=7)

# ------------------------------------------------------------------ the big sugar maple
def taper(p, w0, w1, col, lite=None, snow=0):
    """a limb that gets thinner: smooth centre line p, widths w0 to w1"""
    fine = []
    for i in range(len(p) - 1):
        a, b, c, e = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
        for j in range(5):
            t = j / 5; fine.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in (0, 1)))
    fine.append(p[-1]); n = len(fine); L, Q, H, S = [], [], [], []
    for i, (x, y) in enumerate(fine):
        a, b = fine[max(0, i - 1)], fine[min(n - 1, i + 1)]; q = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; nx, ny = (b[1] - a[1]) / q, -(b[0] - a[0]) / q; w = (w0 + (w1 - w0) * (i / (n - 1)) ** .8) / 2
        L.append((x + nx * w, y + ny * w)); Q.append((x - nx * w, y - ny * w)); up = 1 if ny < 0 else -1; H.append((x + nx * w * up * .62, y + ny * w * up * .62)); S.append((x + nx * w * up * .96, y + ny * w * up * .96))
    P = lambda z: 'L'.join(f'{f1(a)} {f1(b)}' for a, b in z)
    s.path('M' + P(L) + 'L' + P(Q[::-1]) + 'Z', col)
    if lite: s.path('M' + P(H[1:-1]), stroke=lite, sw=max(2, w1 * .5 + w0 * .10))
    if snow: s.path('M' + P(S[1:int(n * .92)]), stroke=W0, sw=snow)
    return fine
def crown(starts, seed, bark, left=1300):
    """let branches fork and thin out like a real maple, inside a rounded crown; tiny red March buds at the tips. starts = (x, y, angle, length, width)"""
    r = random.Random(seed); lines = {}; buds = []; thick = []; joints = []
    env = lambda x: 1006 + max(0, (1480 - x) / 180) ** 2 * 34 + max(0, (x - 1640) / 80) ** 2 * 10
    def grow(x, y, a, L, w, d, sg):
        a += (-1.57 - a) * .08; x1, y1 = x + math.cos(a) * L, y + math.sin(a) * L; top = env(x1) + r.uniform(0, 34); end = d >= 4
        if y1 < top: L *= max(.3, (y - top) / max(1, y - y1)); x1, y1 = x + math.cos(a) * L, y + math.sin(a) * L; end = end or d >= 2
        if x1 < left: a = -1.57 - abs(a + 1.57) * .25; x1, y1 = x + math.cos(a) * L, y + math.sin(a) * L
        b = r.uniform(-.13, .13) * L; cx, cy = (x + x1) / 2 - math.sin(a) * b, (y + y1) / 2 + math.cos(a) * b
        if w > 7: thick.append(([(x, y), (.25 * x + .5 * cx + .25 * x1, .25 * y + .5 * cy + .25 * y1), (x1, y1)], w)); joints.append((x1, y1, w * .37))
        else: lines.setdefault(max(2, round(w)), []).append(f'M{f1(x)} {f1(y)}Q{f1(cx)} {f1(cy)} {f1(x1)} {f1(y1)}')
        if end: buds.append((x1, y1, a)); return
        grow(x1, y1, a + r.uniform(-.17, .17), L * r.uniform(.70, .82), w * .70, d + 1, -sg)
        q = r.uniform(.45, .8); grow((1 - q) ** 2 * x + 2 * q * (1 - q) * cx + q * q * x1, (1 - q) ** 2 * y + 2 * q * (1 - q) * cy + q * q * y1, a + sg * r.uniform(.50, .80), L * r.uniform(.60, .74), w * .50, d + 1, sg)
    for i, q in enumerate(starts): grow(*q, 0, 1 if i % 2 or not i else -1)
    for w in sorted(lines): s.path(''.join(lines[w]), stroke='#84504a' if w < 4 else bark, sw=w)
    for q, w in thick: taper(q, w, w * .72, bark)
    s.path(''.join(ball(*q) for q in joints), bark)
    s.raw('<g fill="#ea4a55">' + ''.join(f'<path transform="translate({f1(x)} {f1(y)}) rotate({f1(math.degrees(a)+90)})" d="M-2 2.4C-2.9 -1 -1.3 -4.4 0 -6.6C1.3 -4.4 2.9 -1 2 2.4Z"/>' for x, y, a in buds) + '</g>')
def maple():
    lt = '#b06a4e'; base = lg(1480, 0, 1670, 0, [(0, '#8a5140'), (.35, D2), (1, '#5f3638')])
    crown([(1404, 1264, -2.013, 120, 24), (1390, 1236, -1.28, 58, 15), (1450, 1302, -1.16, 66, 13), (1540, 1216, -1.72, 104, 24), (1547, 1264, -2.12, 88, 13), (1553, 1258, -1.03, 80, 14), (1650, 1290, -1.80, 74, 14), (1697, 1200, -1.66, 60, 14), (1606, 1350, -1.36, 70, 10)], 34, base)
    # trunk and three great limbs, cut from one piece
    left = [(1404, 2108), (1440, 2068), (1476, 2006), (1491, 1900), (1495, 1760), (1488, 1620), (1476, 1500), (1452, 1400), (1419, 1318), (1389, 1258), (1375, 1218), (1370, 1194)]
    top = [(1379, 1192), (1396, 1218), (1424, 1254), (1468, 1304), (1508, 1352), (1536, 1396)]; m1 = [(1546, 1330), (1534, 1240), (1528, 1190), (1529, 1170)]; m2 = [(1534, 1170), (1543, 1194), (1564, 1240), (1592, 1314), (1604, 1366)]; rt = [(1626, 1312), (1656, 1246), (1694, 1180), (1716, 1140)]
    right = [(1780, 1150), (1742, 1230), (1700, 1310), (1676, 1390), (1662, 1480), (1656, 1600), (1658, 1780), (1668, 1910), (1694, 2000), (1770, 2060), (1770, 2130), (1640, 2096), (1580, 2116), (1500, 2096), (1440, 2116)]
    s.path(sm(left) + cont(top) + cont(m1) + cont(m2) + cont(rt) + cont(right) + 'Z', base)
    s.path(sm([(1780, 1150), (1742, 1230), (1700, 1310), (1676, 1390), (1662, 1480), (1656, 1600), (1658, 1780), (1668, 1910), (1694, 2000), (1770, 2060), (1770, 2130), (1662, 2094), (1640, 2000), (1628, 1880), (1624, 1740), (1624, 1600), (1628, 1480), (1642, 1390), (1668, 1300), (1712, 1210)], True), D3)
    s.path(sm([(1604, 1366), (1592, 1314), (1564, 1240), (1542, 1180), (1552, 1240), (1570, 1320), (1582, 1400), (1594, 1470), (1606, 1420)], True), D3)
    s.path(sm(left[:-2]) + cont([(1389, 1258), (1404, 1280), (1438, 1334), (1470, 1404), (1494, 1500), (1508, 1620), (1514, 1760), (1510, 1900), (1494, 2016), (1444, 2084)]) + 'Z', lt); s.path(sm([(1522, 1190), (1535, 1240), (1547, 1330), (1552, 1400), (1560, 1330), (1545, 1250)], True), lt)
    r = random.Random(12)
    for i in range(50):                                                       # long plates of bark
        x = r.uniform(1520, 1642); y = r.uniform(1430, 2030); L = r.uniform(50, 130); f = 1 + max(0, (y - 1880) / 190) ** 2 * .9; b = (x - 1570) * f + 1570; w = r.uniform(4, 9); d = (x - 1570) * .10 * max(0, (y - 1850) / 160)
        s.path(f'M{f1(b)} {f1(y)}Q{f1(b-w)} {f1(y+L*.5)} {f1(b+d)} {f1(y+L)}Q{f1(b+w+d*.4)} {f1(y+L*.5)} {f1(b)} {f1(y)}Z', (D3 if i % 3 else D1) if x < 1618 else (D4 if i % 3 else D2))
    # snow caught in the forks and along the sloping limb
    s.path(sm([(1386, 1196), (1420, 1240), (1466, 1290), (1510, 1340), (1536, 1368), (1548, 1342), (1551, 1378), (1537, 1406), (1502, 1362), (1458, 1306), (1414, 1254), (1387, 1216)], True), W0); s.path(sm([(1592, 1334), (1604, 1348), (1622, 1310), (1652, 1244), (1632, 1318), (1606, 1382)], True), W1)
def spile(x, y): s.path(f'M{x-3} {y-7}h22v9h-22Z', M2); s.path(f'M{x-3} {y-7}h22v3h-22Z', M0); s.circle(x + 19, y - 2, 6, M1); s.circle(x + 19, y - 2, 2.8, M3)
def hung(x, y, w, h, tilt=0, lid=False):
    """a sap bucket on the tree: open with a drop falling in, or under its tent shaped lid"""
    if not lid: s.path(f'M{f1(x-w*.20)} {f1(y+h*.96)}Q{f1(x+w*.2)} {f1(y+h*1.16)} {f1(x+w*.62)} {f1(y+h*.9)}L{f1(x+w*.60)} {f1(y+h*.2)}Z', D4, opacity=.5)
    tin(x, y, w, h, not lid, tilt, False)
    with s.at(x, y, 1, tilt):
        if lid:
            s.path(pg((-w * .56, w * .13), (0, -w * .17), (w * .56, w * .13)), INK); s.path(pg((-w * .64, w * .14), (0, -w * .21), (w * .14, -w * .38), (-w * .48, -w * .04)), M0); s.path(pg((0, -w * .21), (w * .64, w * .14), (w * .80, -w * .03), (w * .14, -w * .38)), M2); s.path(f'M{f1(-w*.64)} {f1(w*.14)}L0 {f1(-w*.21)}L{f1(w*.64)} {f1(w*.14)}', stroke=M1, sw=w * .055); s.path(f'M{f1(-w*.52)} {f1(-w*.05)}L{f1(w*.13)} {f1(-w*.40)}L{f1(w*.36)} {f1(-w*.27)}Q{f1(w*.12)} {f1(-w*.24)} {f1(-w*.06)} {f1(-w*.13)}Q{f1(-w*.24)} {f1(-w*.10)} {f1(-w*.52)} {f1(-w*.05)}Z', W0)
        else: s.path(f'M0 {f1(-w*.31)}Q{f1(w*.075)} {f1(-w*.18)} 0 {f1(-w*.13)}Q{f1(-w*.075)} {f1(-w*.18)} 0 {f1(-w*.31)}Z', '#8fe8f6'); s.path(f'M{f1(-w*.15)} {f1(w*.02)}Q0 {f1(-w*.05)} {f1(w*.15)} {f1(w*.02)}', stroke='#ffffff', sw=2.6)
maple()
s.path(sm([(1200, 2214), (1290, 2168), (1372, 2112), (1438, 2088), (1496, 2074), (1540, 2098), (1592, 2084), (1650, 2104), (1712, 2070)]) + 'V2214Z', vg(2070, 2204, [(2070, W0), (2204, W2)]))
hung(1676, 1822, 96, 106, 3, True); spile(1512, 1704); hung(1532, 1752, 104, 112, -2)

# ------------------------------------------------------------------ Chip, on snowshoes, with a yoke and two pails of sap
CHX, CHY, CHS = 1135, 1858, 310
GR = '#17a36d'
RED, DRK, FLC = '#e23b36', '#3b1328', '#fff2da'
def snowshoe(sx):
    with s.at(sx * 66, 174, 1, sx * 6, sx < 0):
        s.ellipse(2, 9, 54, 11, W5, opacity=.40); cp = s.clip('<path d="M-44 0C-40 -15 6 -19 34 -13C52 -9 56 3 40 9C14 17 -38 13 -44 0Z"/>')
        s.path('M-44 0C-40 -15 6 -19 34 -13C52 -9 56 3 40 9C14 17 -38 13 -44 0Z', '#d9f1ef'); s.raw(f'<g clip-path="{cp}">'); s.path(''.join(f'M{x} -22L{x+34} 20M{x+34} -22L{x} 20' for x in range(-66, 60, 12)), stroke='#d8a86a', sw=2.2); s.raw('</g>')
        s.path('M-55 -1L-44 0C-40 -15 6 -19 34 -13C52 -9 56 3 40 9C14 17 -38 13 -44 0Z', stroke=O3, sw=8); s.path('M-55 -3L-44 -2C-40 -16 6 -20 34 -14C51 -10 55 1 41 7', stroke=O1, sw=5.5)
def trapper():
    """plaid winter hat with fleece ear flaps"""
    def plaid(d, x0, y0, x1, y1, vx, hy):
        cp = s.clip(f'<path d="{d}"/>'); s.path(d, RED); s.raw(f'<g clip-path="{cp}">')
        s.path(''.join(f'M{x} {y0}Q{f1(x*1.12)} {f1((y0+y1)/2)} {f1(x*1.06)} {y1}' for x in vx), stroke=DRK, sw=17, opacity=.58); s.path(''.join(f'M{x0} {y+7}Q0 {y-9} {x1} {y+7}' for y in hy), stroke=DRK, sw=16, opacity=.58)
        s.path(f'M{f1(x0+(x1-x0)*.66)} {y0}H{x1}V{y1}H{f1(x0+(x1-x0)*.74)}Q{f1(x0+(x1-x0)*.80)} {f1((y0+y1)/2)} {f1(x0+(x1-x0)*.66)} {y0}Z', '#5a1030', opacity=.28); s.raw('</g>')
    for sx in (-1, 1):
        fl = f'M{sx*70} -110C{sx*104} -118 {sx*132} -92 {sx*131} -56C{sx*131} -30 {sx*121} -10 {sx*106} -11C{sx*90} -12 {sx*85} -36 {sx*82} -62Z'
        s.path(f'M{sx*108} -14Q{sx*112} 8 {sx*104} 26', stroke=FLC, sw=5); s.circle(sx * 104, 30, 7, FLC)
        s.path(fl, FLC); s.path(''.join(ball(sx * x, y, 8.5) for x, y in ((128, -78), (131, -62), (130, -46), (126, -30), (118, -18), (106, -14), (94, -22), (88, -38))), FLC)
        inn = f'M{sx*72} -106C{sx*98} -112 {sx*121} -90 {sx*121} -58C{sx*121} -38 {sx*115} -22 {sx*107} -22C{sx*97} -22 {sx*94} -40 {sx*91} -66Z'
        cp = s.clip(f'<path d="{inn}"/>'); s.path(inn, RED if sx < 0 else '#c22f38'); s.raw(f'<g clip-path="{cp}">'); s.path(f'M{sx*106} -120V-10', stroke=DRK, sw=13, opacity=.58); s.path(f'M{sx*60} -88H{sx*135}M{sx*60} -54H{sx*135}', stroke=DRK, sw=13, opacity=.58); s.raw('</g>')
    plaid('M-88 -98C-96 -152 -62 -184 0 -184C62 -184 96 -152 88 -98Z', -100, -190, 100, -90, (-66, -30, 6, 42, 78), (-172, -140, -108))
    s.path('M-66 -160C-48 -194 50 -196 70 -156C58 -150 52 -164 40 -158C28 -152 20 -164 6 -160C-8 -156 -14 -168 -28 -161C-40 -155 -52 -166 -66 -160Z', W0); s.path('M14 -186C44 -186 62 -176 70 -156C58 -150 52 -164 40 -158C46 -168 36 -180 14 -186Z', W2)
    s.path('M-86 -90C-94 -128 -70 -138 0 -138C70 -138 94 -128 86 -90Q44 -80 0 -80Q-44 -80 -86 -90Z', FLC); s.path(''.join(ball(x, y, 10) for x, y in ((-82, -104), (-78, -118), (-66, -128), (-50, -133), (-33, -136), (-16, -137), (1, -138), (18, -137), (35, -136), (51, -133), (66, -128), (78, -118), (82, -104), (-74, -92), (-56, -87), (-37, -84), (-18, -83), (1, -82), (20, -83), (39, -84), (57, -87), (74, -92))), FLC)
    s.path('M-84 -96Q-40 -84 0 -84Q44 -84 85 -96Q84 -78 44 -76Q0 -71 -44 -76Q-84 -80 -84 -96Z', '#ecd3b0'); s.path(''.join(f'M{x} {y}a6 6 0 0 1 11 2' for x, y in ((-60, -110), (-34, -118), (-8, -108), (20, -118), (46, -108), (-46, -98), (8, -96), (58, -120))), stroke='#ecd3b0', sw=3.4)
def chip_with_yoke(x, y, size):
    k = size / 200
    with s.at(x, y, k):
        s.ellipse(0, 184, 150, 14, W4, opacity=.55)
        for sx in (-1, 1): snowshoe(sx)
        # yoke behind the shoulders
        s.path('M-196 -50Q-190 -60 -178 -58Q-100 -74 0 -70Q100 -74 178 -58Q190 -60 196 -50L190 -38Q184 -34 178 -40Q100 -54 0 -50Q-100 -54 -178 -40Q-184 -34 -190 -38Z', O2); s.path('M-192 -52Q-186 -58 -178 -56Q-100 -72 0 -68Q100 -72 178 -56', stroke=O0, sw=5)
        for sx, tl in ((-1, 5), (1, -4)): s.path(f'M{sx*181} -40L{sx*182} 24', stroke='#c79a5e', sw=5); s.path(f'M{sx*180.5} -40L{sx*181.5} 24', stroke='#f3dcab', sw=2.4); s.path(f'M{sx*175} -58v23M{sx*182} -59v24', stroke='#f3dcab', sw=5); s.path(f'M{sx*179} -36v5M{sx*186} -36v3', stroke='#c79a5e', sw=3); s.path(f'M{sx*182} 22q{sx*7} 4 {sx*2} 11', stroke=M3, sw=4); tin(sx * 183, 66, 76, 80, True, tl)
        for px, py, z in ((-204, 46, 5.5), (-164, 40, 6.5), (166, 42, 6.5), (203, 38, 5)): s.path(f'M{px} {py-z*1.7}Q{px+z*1.1} {py} {px} {py+z}Q{px-z*1.1} {py} {px} {py-z*1.7}Z', '#8fe3f2')
        for sx in (-1, 1): s.arm(sx * 92, 24, sx * 158, 36, sx * 152, -36, 200, GR)
    s.chip(x, y, size, pose='stand', mood='joy', color=GR, shoes='#e58a2e', shadow=False, arms=False)
    with s.at(x, y, k):
        for sx in (-1, 1): s.path(f'M{sx*30} 162h{sx*30}', stroke='#7a3b2a', sw=5)
        trapper()
        for sx in (-1, 1): s.glove(sx * 152, -46, 200)
        for sx in (-1, 1): s.path(sm([(sx * 26, 192), (sx * 46, 184), (sx * 70, 189), (sx * 92, 183), (sx * 116, 190), (sx * 122, 198), (sx * 70, 201), (sx * 24, 198)], True), W0)
chip_with_yoke(CHX, CHY, CHS)

# ------------------------------------------------------------------ foreground: pancakes on a stump, a hare, berries, a chickadee, a lantern
SY, SY2, SY3 = '#a8430f', '#dd7418', '#ffb84a'                                                       # maple syrup
def stump(x, y, w, h):
    """x,y = middle of the cut top"""
    r = random.Random(3); a = w / 2
    s.ellipse(x + 14, y + h + 6, a * 1.35, 17, W4, opacity=.55)
    s.path(sm([(x - a, y), (x - a * .98, y + h * .45), (x - a * 1.10, y + h * .86), (x - a * 1.34, y + h * 1.04), (x - a * .6, y + h * 1.10), (x, y + h * 1.16), (x + a * .6, y + h * 1.10), (x + a * 1.36, y + h * 1.04), (x + a * 1.10, y + h * .84), (x + a * .98, y + h * .45), (x + a, y)]) + 'Z', D2)
    s.path(sm([(x + a * .40, y + 10), (x + a * .46, y + h * .5), (x + a * .42, y + h * 1.12), (x + a * 1.36, y + h * 1.04), (x + a * 1.10, y + h * .84), (x + a * .98, y + h * .45), (x + a, y)]) + 'Z', D3); s.path(sm([(x - a, y), (x - a * .98, y + h * .45), (x - a * 1.10, y + h * .86), (x - a * 1.34, y + h * 1.04), (x - a * .92, y + h * .94), (x - a * .82, y + h * .45), (x - a * .84, y + 14)], True), '#b06a4e')
    for i in range(15):
        q = -.72 + i * .105; b = x + a * q; L = r.uniform(.35, .75) * h; y0 = y + 18 + r.uniform(0, h * .22); s.path(f'M{f1(b)} {f1(y0)}q{f1(-5)} {f1(L*.5)} {f1(q*8)} {f1(L)}q{f1(6)} {f1(-L*.5)} {f1(-q*8)} {f1(-L)}Z', D3 if q < .4 else D4)
    ry = w * .125; s.ellipse(x, y, a, ry, D3); s.ellipse(x, y - 2, a * .95, ry * .92, '#f0c08a'); s.ellipse(x, y - 2, a * .95, ry * .92, 'none')
    for q in (.78, .60, .42, .25): s.path(ball(x - a * .06, y - 2, a * q, ry * q * .96), stroke='#d49a5e', sw=2.6)
def pancakes(x, y, w):
    """x,y = middle of the plate"""
    a = w / 2; s.ellipse(x + 5, y + 7, a * 1.34, a * .29, '#b9793f', opacity=.7); s.ellipse(x, y, a * 1.32, a * .29, '#2b7fb8'); s.ellipse(x, y - 2.5, a * 1.32, a * .27, '#ffffff'); s.ellipse(x, y - 2, a * 1.05, a * .19, '#cfe3f2'); s.path(ball(x, y - 2.5, a * 1.20, a * .235), stroke='#4aa3dc', sw=2.6)
    th = w * .135; z = y - 2
    for i, (dx, q) in enumerate(((0, 1), (4, .97), (-3, .99), (2, .95))):
        A = a * q; X = x + dx; top = z - (i + 1) * th; s.path(f'M{f1(X-A)} {f1(top+th*.35)}Q{f1(X-A*1.04)} {f1(top+th*1.15)} {f1(X-A*.86)} {f1(top+th*1.28)}Q{f1(X)} {f1(top+th*2.15)} {f1(X+A*.86)} {f1(top+th*1.28)}Q{f1(X+A*1.04)} {f1(top+th*1.15)} {f1(X+A)} {f1(top+th*.35)}Z', '#ffd998'); s.path(f'M{f1(X+A*.30)} {f1(top+th*1.70)}Q{f1(X+A*.62)} {f1(top+th*1.52)} {f1(X+A*.86)} {f1(top+th*1.28)}Q{f1(X+A*1.04)} {f1(top+th*1.15)} {f1(X+A)} {f1(top+th*.35)}L{f1(X+A*.40)} {f1(top+th*.8)}Z', '#eab467')
        s.ellipse(X, top + th * .35, A, A * .205, '#c97a34'); s.ellipse(X - A * .02, top + th * .24, A * .95, A * .175, '#e2994c')
    t = z - 4 * th + th * .3; X = x + 2; s.ellipse(X - 1, t, a * .74, a * .135, SY2)
    drip = [(-.70, 2.3), (-.36, 1.5), (-.02, 3.35), (.34, 2.0), (.66, 2.85)]
    for q, L in drip:
        bx_ = X + a * q; yb = t + a * .13 * math.sqrt(max(0, 1 - (q / .8) ** 2)); b = 6.5 + L; s.path(f'M{f1(bx_-b-3)} {f1(yb-5)}Q{f1(bx_-b*.8)} {f1(yb+th*L*.4)} {f1(bx_-b*.7)} {f1(yb+th*L*.8)}A{f1(b*.78)} {f1(b*.78)} 0 0 0 {f1(bx_+b*.86)} {f1(yb+th*L*.8)}Q{f1(bx_+b*.8)} {f1(yb+th*L*.4)} {f1(bx_+b+3)} {f1(yb-5)}Z', SY2); s.path(f'M{f1(bx_-b*.25)} {f1(yb+th*L*.25)}V{f1(yb+th*L*.74)}', stroke=SY3, sw=3)
    s.path(f'M{f1(X-a*.54)} {f1(t-3)}Q{f1(X-a*.3)} {f1(t-a*.11)} {f1(X+a*.05)} {f1(t-a*.10)}', stroke=SY3, sw=4)
    b = w * .15; s.path(pg((X - b, t - b * .30), (X + b * .1, t - b * .78), (X + b * 1.1, t - b * .36), (X, t + b * .16)), '#fff6bd'); s.path(pg((X - b, t - b * .30), (X, t + b * .16), (X, t + b * .62), (X - b, t + b * .14)), '#ffe173'); s.path(pg((X, t + b * .16), (X + b * 1.1, t - b * .36), (X + b * 1.1, t + b * .10), (X, t + b * .62)), '#f3c445')
def jug(x, y, h):
    """a round glass syrup jug with a little loop handle; foot at y"""
    k = h / 100
    with s.at(x, y, k):
        s.ellipse(4, 1, 36, 6, '#8a5a34', opacity=.6)
        s.path('M12 -78C30 -84 36 -64 18 -56', stroke='#ffe0a8', sw=6); s.path('M12 -78C30 -84 36 -64 18 -56', stroke='#fff7e4', sw=2)
        s.path('M-10 -84H10V-66C30 -60 38 -42 36 -26C35 -10 26 0 0 0C-26 0 -35 -10 -36 -26C-38 -42 -30 -60 -10 -66Z', lg(-36, 0, 36, 0, [(0, '#ffc35c'), (.35, SY2), (1, SY)])); s.path('M-9 -76H9V-65C28 -59 34 -44 33 -30Q0 -38 -33 -30C-34 -44 -28 -59 -9 -65Z', '#ffd98a', opacity=.65)
        s.path('M-26 -40C-28 -24 -24 -14 -16 -9', stroke='#fff4d2', sw=5.5); s.path('M22 -12C27 -17 29 -24 29 -31', stroke=SY3, sw=3.5); s.path('M-12 -96Q0 -101 12 -96V-82H-12Z', '#7a4a34'); s.path('M4 -98Q9 -97.5 12 -96V-82H4Z', '#56302b'); s.rect(-13, -84, 26, 5, '#e9d2a4', r=2)
def hare(x, y, k, flip=False):
    """a snowshoe hare half way between its white winter coat and its brown summer coat; sits up, faces left"""
    WH, SH, BR, BL, BD = '#fdfefb', '#c3dcea', '#b9814f', '#dba873', '#8a5636'
    with s.at(x, y, k, 0, flip):
        s.ellipse(16, 3, 84, 11, W4, opacity=.6)
        s.circle(86, -28, 17, SH); s.circle(83, -31, 14, WH)                  # tail
        s.path(sm([(-6, -150), (28, -144), (60, -112), (82, -70), (88, -32), (74, -4), (34, 0), (-14, -2), (-32, -18), (-40, -60), (-42, -100), (-30, -136)], True), BR)   # back
        s.path(sm([(-24, -138), (-6, -112), (4, -72), (6, -34), (12, 0), (-16, 0), (-34, -16), (-42, -60), (-43, -100)], True), WH); s.path(sm([(2, -84), (6, -34), (12, 0), (-4, 0), (-2, -40)], True), SH)
        s.path(sm([(28, -146), (62, -112), (84, -70), (89, -34), (76, -44), (60, -86), (40, -118)], True), BL)
        s.path(sm([(30, -84), (62, -78), (80, -48), (74, -14), (42, -2), (14, -14), (8, -46)], True), BR); s.path(sm([(30, -84), (58, -80), (72, -58), (50, -66), (28, -66), (12, -48), (14, -66)], True), BL); s.path('M14 -40C22 -24 40 -14 60 -16', stroke=BD, sw=4)
        s.path('M-30 2C-34 -14 -14 -20 12 -19L58 -18C78 -17 80 1 62 2Z', WH); s.path('M-30 2C-32 -4 -30 -8 -26 -11C-8 -4 40 -4 74 -10C76 -4 72 2 62 2Z', SH); s.path('M-22 -8l-5 9M-12 -9l-4 10', stroke='#8fb4cc', sw=2.6)
        # fore paws tucked up
        s.path('M-22 -104C-40 -98 -60 -92 -66 -84C-72 -74 -58 -70 -50 -74C-36 -80 -24 -84 -14 -88Z', SH); s.path('M-14 -98C-34 -90 -54 -82 -58 -73C-62 -63 -48 -60 -40 -64C-26 -71 -14 -74 -4 -80Z', WH); s.path('M-52 -66l-5 -5M-46 -64l-4 -6', stroke='#8fb4cc', sw=2.4)
        # ears with dark tips
        s.path('M-30 -190C-46 -216 -50 -252 -36 -268C-22 -252 -16 -214 -14 -186Z', BD); s.path('M-36 -268C-42 -261 -44 -250 -43 -240Q-34 -246 -25 -242C-27 -254 -31 -262 -36 -268Z', '#2b1a24')
        s.path('M-14 -188C-22 -220 -12 -254 6 -266C16 -248 12 -212 4 -184Z', BR); s.path('M-7 -192C-12 -218 -6 -242 4 -252C8 -238 5 -212 0 -190Z', '#f2b9a0'); s.path('M6 -266C-1 -261 -7 -253 -10 -244Q0 -246 12 -238C13 -250 11 -258 6 -266Z', '#2b1a24')
        # head
        s.path(sm([(-56, -146), (-68, -156), (-66, -170), (-50, -186), (-28, -198), (-4, -194), (12, -176), (10, -152), (-8, -136), (-34, -134)], True), BR); s.path(sm([(-56, -146), (-68, -156), (-66, -166), (-52, -166), (-40, -158), (-20, -150), (-4, -140), (-34, -134)], True), WH); s.path(sm([(-50, -186), (-28, -198), (-4, -194), (4, -186), (-20, -188), (-40, -178), (-58, -174)], True), BL)
        s.ellipse(-31, -170, 11.5, 12.5, WH); s.ellipse(-32, -170, 8.6, 9.8, INK); s.circle(-35, -174, 3.2, '#ffffff'); s.path('M-70 -161q3 -7 10 -5q-2 7 -8 8Z', '#ff7f8f'); s.path('M-62 -153Q-56 -146 -48 -148', stroke=BD, sw=2.6); s.ellipse(-24, -152, 7, 4.5, '#ffb3b0', opacity=.8)
        s.path('M-58 -156L-86 -150M-58 -152L-82 -140M-54 -158Q-40 -156 -30 -148', stroke='#ffffff', sw=1.8)
def berries(x, y, h, seed, lean=0, n=5):
    """winterberry: bare twigs full of red berries, some with snow on top"""
    r = random.Random(seed); st = bb = hi = sn = ''
    for i in range(n):
        a = -1.57 + (i - (n - 1) / 2) * .30 + lean + r.uniform(-.06, .06); L = h * r.uniform(.72, 1.04); x1, y1 = x + math.cos(a) * L, y + math.sin(a) * L; cx, cy = x + math.cos(a - .12) * L * .5, y + math.sin(a - .12) * L * .5; st += f'M{f1(x+(i-n/2)*5)} {f1(y)}Q{f1(cx)} {f1(cy)} {f1(x1)} {f1(y1)}'
        for t in (.36, .52, .68, .83, 1):
            px, py = (1 - t) ** 2 * x + 2 * t * (1 - t) * cx + t * t * x1, (1 - t) ** 2 * y + 2 * t * (1 - t) * cy + t * t * y1
            for sg in ((-1, 1) if t < 1 else (0,)):
                q = a + sg * r.uniform(.6, 1.0); z = h * r.uniform(.05, .11) if sg else 0; X, Y = px + math.cos(q) * z, py + math.sin(q) * z; st += f'M{f1(px)} {f1(py)}L{f1(X)} {f1(Y)}' if z else ''; rr = h * r.uniform(.034, .046); bb += ball(X, Y, rr); hi += ball(X - rr * .3, Y - rr * .34, rr * .28)
                if r.random() < .34: sn += f'M{f1(X-rr)} {f1(Y-rr*.35)}Q{f1(X)} {f1(Y-rr*2)} {f1(X+rr)} {f1(Y-rr*.35)}Q{f1(X)} {f1(Y-rr*.1)} {f1(X-rr)} {f1(Y-rr*.35)}Z'
    s.path(st, stroke='#6b3550', sw=max(3, h * .018)); s.path(bb, '#ee3340'); s.path(hi, '#ffc2b8'); s.path(sn, '#ffffff')
def fern(x, y, L, a, col, bend=.5):
    """an evergreen Christmas fern frond"""
    d = ''; px, py = x, y; n = 13; stem = f'M{f1(x)} {f1(y)}'
    for i in range(n):
        t = i / n; b = a + bend * t * t; px += math.cos(b) * L / n; py += math.sin(b) * L / n; stem += f'L{f1(px)} {f1(py)}'; z = L * .20 * math.sin(math.pi * min(1, .16 + t * .92)) + 3
        for sg in (-1, 1): q = b + sg * 1.15; ex, ey = px + math.cos(q) * z, py + math.sin(q) * z; d += f'M{f1(px)} {f1(py)}Q{f1((px+ex)/2+math.cos(b)*z*.34)} {f1((py+ey)/2+math.sin(b)*z*.34)} {f1(ex)} {f1(ey)}Q{f1((px+ex)/2-math.cos(b)*z*.10)} {f1((py+ey)/2-math.sin(b)*z*.10)} {f1(px)} {f1(py)}Z'
    s.path(stem, stroke=darken(col, .25), sw=3); s.path(d, col)
def chickadee(x, y, k, flip=False):
    """black capped chickadee, faces left; feet at 0,0"""
    with s.at(x, y, k, 0, flip):
        s.path('M30 -26L66 -14L64 -6L26 -14Z', '#5d6f8c'); s.path('M-6 -4v8M8 -4v8', stroke=INK, sw=3.4)
        s.path(sm([(-22, -56), (-2, -62), (20, -48), (34, -26), (22, -8), (2, -3), (-18, -8), (-30, -26)], True), '#fff1dc'); s.path(sm([(10, -18), (26, -22), (24, -8), (6, -3), (-4, -6)], True), '#e8ad78')
        s.path(sm([(-4, -66), (12, -58), (28, -42), (40, -24), (20, -30), (2, -42)], True), '#a3b2c8'); s.path(sm([(2, -50), (22, -44), (36, -26), (48, -16), (30, -14), (10, -24)], True), '#7d90ad'); s.path('M14 -34L42 -19M10 -26L34 -16', stroke='#e9f1fa', sw=2.6)
        s.circle(-16, -54, 21, '#ffffff'); s.path('M-36 -58C-34 -80 2 -82 5 -58C6 -50 6 -44 4 -40C0 -50 -8 -56 -18 -56Z', '#1c1730'); s.path('M-34 -46C-28 -38 -20 -34 -10 -36C-14 -26 -28 -28 -34 -46Z', '#1c1730'); s.path('M-36 -56L-49 -50L-35 -47Z', '#4a4460'); s.circle(-25, -58, 3.4, '#ffffff'); s.circle(-25, -58, 2.2, '#0b0820')
def lantern(x, y, h, stands=True):
    """a tin barn lantern standing at y"""
    k = h / 130; F, F2, F3 = '#2f6f9a', '#1f4d76', '#7db4d6'
    glow(x, y - h * .42, h * 1.4, '#ffc95c', .60)
    if stands: s.ellipse(x, y + 4, h * 1.05, h * .15, '#ffe7a0', opacity=.75)
    with s.at(x, y, k):
        s.path('M-32 -86C-44 -150 44 -150 32 -86', stroke=F2, sw=4.5)
        s.path('M-34 0L-30 -20H30L34 0Z', F); s.path('M10 -20H30L34 0H12Z', F2); s.path('M-31 -16H8', stroke=F3, sw=4); s.path('M-24 -20C-34 -44 -28 -70 -16 -80H16C28 -70 34 -44 24 -20Z', '#ffe9a8'); s.path('M-14 -22C-22 -44 -16 -64 -8 -72H8C16 -64 22 -44 14 -22Z', '#fff7d6')
        s.path('M0 -66C14 -48 13 -34 0 -27C-13 -34 -14 -48 0 -66Z', '#ff9a2e'); s.path('M0 -52C7 -42 6 -34 0 -29C-6 -34 -7 -42 0 -52Z', '#fff0a0')
        s.path('M-31 -20V-86M31 -20V-86M-29 -50H29', stroke=F, sw=4.5); s.path('M-20 -80H20L26 -92H-26Z', F); s.path('M-18 -92C-18 -108 18 -108 18 -92Z', F2); s.path('M-26 -92H4', stroke=F3, sw=4); s.rect(-9, -112, 18, 9, F, r=3)

# ------------------------------------------------------------------ compose the foreground, left to right
s.path(sm([(-10, 2120), (70, 2096), (180, 2108), (300, 2130), (430, 2126), (560, 2140), (720, 2164), (880, 2200), (930, 2212)]) + 'L-10 2212Z', vg(2090, 2204, [(2090, W0), (2204, W2)]))
berries(34, 2196, 262, 5, .04)
stump(232, 2056, 286, 122); pancakes(196, 2046, 146); jug(316, 2050, 112)
s.path(sm([(26, 2214), (48, 2182), (92, 2172), (150, 2190), (214, 2184), (290, 2196), (352, 2178), (410, 2180), (452, 2214)]) + 'Z', W0)
hare(578, 2168, .74)
for x, y, L, a, c, b in ((750, 2212, 118, -2.3, E1, .5), (764, 2212, 142, -1.72, E2, .3), (782, 2212, 122, -1.05, E1, -.5), (758, 2216, 84, -2.85, E0, .6), (794, 2216, 92, -.55, E0, -.4)): fern(x, y, L, a, c, b)
s.path(sm([(700, 2214), (724, 2196), (760, 2188), (802, 2196), (840, 2190), (868, 2214)]) + 'Z', W0)
s.path('M1592 1528L1608 1518', stroke=M3, sw=7); lantern(1608, 1644, 118, False)
for x, y, L, a, c, b in ((1500, 2214, 112, -2.2, E1, .4), (1520, 2214, 134, -1.6, E2, .3), (1540, 2214, 108, -.95, E1, -.5), (1508, 2216, 80, -2.8, E0, .5)): fern(x, y, L, a, c, b)
berries(1664, 2212, 214, 9, -.10, 5)
s.path(sm([(1468, 2214), (1496, 2194), (1540, 2186), (1590, 2196), (1640, 2184), (1712, 2190)]) + 'V2214Z', W0)
chickadee(1417, 1773, .78); chickadee(1580, 1750, .74)
s.save('/home/user/sky-book/art/open-vermont.svg')
