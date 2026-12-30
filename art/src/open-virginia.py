import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('virginia')
s = Scene('open-virginia', u.palette, w=1700, h=2200, title='University of Virginia under its GPU sky',
          desc='Halloween dusk at the University of Virginia, when children come to trick or treat on the Lawn. Below the white dome of the Rotunda, a golden ginkgo tree and the Blue Ridge Mountains, Chip, '
               'in a wizard hat and cape, drops candy into the bucket of a child in a dinosaur suit. A ghost, a bunch of grapes and an astronaut wait their turn beside a wavy brick garden wall. ' + f'The dark blue sky holds {sum(u.counts.values()):,} stars, one for each GPU.')
# top edge of the landscape and of the bright halo behind the dome, measured from a render without stars
SKY = [(0,1095), (63,1095), (64,1082), (228,1082), (229,1109), (277,1109), (278,1136), (346,1136), (347,1146), (430,1146), (431,1123), (466,1123), (467,1084), (484,1084),
       (485,1055), (521,1055), (522,1027), (557,1027), (558,1024), (620,1024), (621,1053), (642,1053), (643,1076), (673,1076), (674,1106), (687,1106), (688,1112), (713,1112),
       (714,1084), (732,1084), (733,1057), (755,1057), (756,1030), (784,1030), (785,1003), (822,1003), (823,976), (875,976), (876,952), (1046,952), (1047,955), (1137,955),
       (1138,982), (1186,982), (1187,1009), (1221,1009), (1222,1036), (1248,1036), (1249,1063), (1270,1063), (1271,1090), (1288,1090), (1289,1117), (1303,1117), (1304,1131),
       (1344,1131), (1345,1002), (1499,1002), (1500,956), (1670,956), (1671,956), (1700,956)]
edge = [(0, 0, 1700, 14), (0, 0, 14, 1300), (1686, 0, 14, 1300)]          # no star cut by the edge of the page
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=['#060d36', '#0a2360', '#0b3f78'], avoid=edge)

# ================================================================== colours
W0, W1, W2, W3 = '#fffaf0', '#f1e8fb', '#d3c8ef', '#ab9fda'            # white paint, from lit to deep shade
B0, B1, B2, B3, B4 = '#f2805c', '#dc5f49', '#bd4742', '#933448', '#652748'            # brick
GOLD, GOLD_L, GOLD_H, GOLD_D, GOLD_X = '#ffc629', '#ffe056', '#fff2a1', '#f29a1d', '#cf6f1f'   # ginkgo
LAWN, LAWN_L, LAWN_H, LAWN_X = '#2fa866', '#4fc676', '#86e08b', '#12605a'
GLOW, GLOW_L, GLOW_D = '#ffd257', '#fff0a6', '#ff9d3c'                                 # lamplight
SHUT, SHUT_D = '#1c6b5c', '#0f4a4c'                                                    # Charleston green shutters
VIO, VIO_L, VIO_D = '#6d42f5', '#a184ff', '#4522b0'
MINT, MINT_L = '#45e0c0', '#a8f7e2'
PINK, PINK_D = '#ff6ec7', '#d93f9c'
PUMP, PUMP_L, PUMP_D, PUMP_X = '#ff8a1f', '#ffb347', '#e0601a', '#a83c1c'

# ================================================================== small drawing helpers
R = random.Random(1819)
def num(v):
    q = f'{v:.1f}'.rstrip('0').rstrip('.'); q = '0' if q in ('-0', '') else q
    return q.replace('0.', '.', 1) if q.startswith('0.') else q.replace('-0.', '-.', 1) if q.startswith('-0.') else q
def rel(P, close=True):
    """polygon through P as a short relative path"""
    r = lambda v: round(v, 1); x, y = r(P[0][0]), r(P[0][1]); o = f'M{num(x)} {num(y)}l'; first = True
    for a, b in P[1:]:
        a, b = r(a), r(b); dx, dy = num(a - x), num(b - y); o += ('' if first or dx[0] == '-' else ' ') + dx + ('' if dy[0] == '-' else ' ') + dy; x, y = a, b; first = False
    return o + ('z' if close else '')
def sm(P, close=True, k=.1667, move=True):
    """smooth curve through the points P"""
    n = len(P); d = f'M{num(P[0][0])} {num(P[0][1])}' if move else ''
    g = (lambda j: P[j % n]) if close else (lambda j: P[max(0, min(n - 1, j))])
    for i in range(n if close else n - 1):
        (ax, ay), (bx, by), (cx, cy), (ex, ey) = g(i - 1), g(i), g(i + 1), g(i + 2)
        d += 'C' + ' '.join(num(v) for v in (bx + (cx - ax) * k, by + (cy - ay) * k, cx - (ex - bx) * k, cy - (ey - by) * k, cx, cy))
    return d + ('Z' if close else '')
def box(x, y, w, h): return f'M{num(x)} {num(y)}h{num(w)}v{num(h)}h{num(-w)}z'
def ball(x, y, r, ry=None): ry = ry or r; return f'M{num(x-r)} {num(y)}a{num(r)} {num(ry)} 0 1 0 {num(2*r)} 0a{num(r)} {num(ry)} 0 1 0 {num(-2*r)} 0z'
def lerp(a, b, t): return a + (b - a) * t
@contextlib.contextmanager
def symbol(name):
    """collect what is drawn inside into a reusable group"""
    n = len(s.out); yield; svg = ''.join(s.out[n:]); del s.out[n:]; s.defs.append(f'<g id="ova-{name}">{svg}</g>')
@contextlib.contextmanager
def under_stars():
    n = len(s.out); yield; q = s.out[n:]; del s.out[n:]; s.out[under_stars.at:under_stars.at] = q; under_stars.at += len(q)
under_stars.at = 1
def use(name, x, y, k=1, rot=0, flip=False, fill=None, ky=None):
    t = f'translate({num(x)} {num(y)})' + (f' rotate({num(rot)})' if rot else '') + (f' scale({"-" if flip else ""}{k:.3g} {ky if ky else k:.3g})' if (k != 1 or flip or ky) else '')
    s.raw(f'<use href="#ova-{name}" transform="{t}"' + (f' fill="{fill}"' if fill else '') + '/>')

# ================================================================== the sky: rings of light that grow out of the dome (Jefferson wanted a painted sky inside it)
RX, RB, RK = 1000, 1600, .60                 # Rotunda: centre, foot of the steps, scale of the measured drawing
CY = 1290                                    # centre of the rings
with under_stars():
    for r, c in ((1560, '#071040'), (1400, '#08154a'), (1240, '#091b54'), (1090, '#0a235f'), (950, '#0a2c69'), (820, '#0b3672'), (700, '#0b417a'), (590, '#0c4c81'), (490, '#0c5784'), (402, '#0e678a'),
                 (336, '#138391'), (312, '#23a596'), (290, '#5acb9b')): s.circle(RX, CY, r, c)

# ================================================================== the Blue Ridge
def ridge(P, top, low, y0, y1):
    """a long soft mountain back, paler towards the mist at its foot"""
    g = s._id(); s.defs.append(f'<linearGradient id="{g}" gradientUnits="userSpaceOnUse" x1="0" y1="{y0}" x2="0" y2="{y1}"><stop stop-color="{top}"/><stop offset="1" stop-color="{low}"/></linearGradient>')
    s.path(sm(P, False) + 'V1640H-80Z', f'url(#{g})'); s.path(sm(P, False), stroke=mix(top, '#d6e8ff', .42), sw=3.5)
ridge([(-80,1168),(30,1112),(120,1086),(205,1102),(300,1150),(400,1176),(520,1158),(640,1196),(800,1222),(1000,1210),(1180,1200),(1300,1158),(1400,1120),(1490,1108),(1590,1138),(1680,1172),(1790,1190)], '#6b92e6', '#a9cdf7', 1090, 1330)
ridge([(-80,1204),(20,1218),(130,1196),(250,1168),(345,1186),(450,1226),(570,1236),(700,1262),(900,1270),(1150,1250),(1290,1216),(1420,1186),(1530,1202),(1630,1186),(1790,1150)], '#4f73d6', '#86aeee', 1170, 1400)
ridge([(-80,1262),(60,1246),(180,1262),(300,1246),(420,1268),(560,1298),(720,1316),(900,1320),(1150,1304),(1300,1272),(1400,1258),(1520,1272),(1640,1244),(1790,1258)], '#3b59bf', '#6a90dd', 1240, 1460)
ridge([(-80,1322),(80,1306),(220,1326),(380,1318),(520,1346),(700,1366),(900,1370),(1150,1352),(1290,1326),(1420,1334),(1560,1312),(1680,1326),(1790,1316)], '#2c449e', '#4b6cc6', 1300, 1520)

# ================================================================== the camera: one small world for the Lawn and its colonnades (metres; X east, d away, Z up)
VX, HY, CZ, DR, K0 = RX, 1481, 5.0, 95.0, 22.6
F = K0 * DR
def K(d): return F / d
def P(X, d, Z): q = F / d; return VX + q * X, HY - q * (Z - CZ)
def quad(X, d0, d1, z0, z1): return [P(X, d0, z0), P(X, d1, z0), P(X, d1, z1), P(X, d0, z1)]             # on a wall that runs away from us
def flat(X0, X1, d, z0, z1): return [P(X0, d, z0), P(X1, d, z0), P(X1, d, z1), P(X0, d, z1)]              # on a wall that faces us
def floor(X0, X1, d0, d1, z): return [P(X0, d0, z), P(X1, d0, z), P(X1, d1, z), P(X0, d1, z)]
def poly(pts, fill, **k): return s.path(rel(pts), fill, **k)

# ------------------------------------------------------------------ the terraced Lawn
STEPS = [(84, 81.5, .9), (66, 63.5, .9), (49, 46.5, .9)]                                 # (far edge, near edge, drop) of each grass bank
def ground(d):
    z = 0
    for a, b, h in STEPS:
        z -= h * max(0, min(1, (a - d) / (a - b)))
    return z
def gy(d): return P(0, d, ground(d))[1]
def lawn():
    s.rect(-2, RB - 40, 1704, 420, LAWN)
    prev = 96
    for i, (a, b, h) in enumerate(STEPS + [(30, 28, .9)]):
        y0, y1, y2 = gy(prev), gy(a), gy(b)
        s.rect(-2, y0 - 2, 1704, y1 - y0 + 4, [LAWN_L, '#48bd70', '#40b46b', '#39ac67'][i])
        s.path(f'M-2 {num(y1)}Q{RX} {num(y1-5)} 1702 {num(y1)}V{num(y2)}Q{RX} {num(y2+6)} -2 {num(y2)}Z', ['#2a9b63', '#279561', '#24905f', '#218a5d'][i])
        s.path(f'M-2 {num(y1)}Q{RX} {num(y1-5)} 1702 {num(y1)}', stroke=LAWN_H, sw=3.5)
        prev = b
lawn()

# ================================================================== one side of the Lawn: temple fronted pavilions tied together by a low white colonnade
XR, XW = 20.0, 22.8                          # line of the columns, line of the brick wall behind them
def col_symbol(name, h, w, sg):
    """a round white column, h high and w thick, foot at 0,0; the west side stands in softer light"""
    lit, sh, cap = (W1, W3, W1) if sg < 0 else (W0, W2, '#ffffff'); c = 16
    with symbol(name):
        s.path(box(-w * .5, -h, w, h), lit); s.path(box(w * .12, -h, w * .38, h), sh)
        s.path(box(-w * .72, -h - c * .2, w * 1.44, c * 1.5) + box(-w * .68, -c * 1.3, w * 1.36, c * 1.3), cap); s.path(box(w * .2, -h - c * .2, w * .52, c * 1.5) + box(w * .2, -c * 1.3, w * .48, c * 1.3), sh)
for sg in (-1, 1): col_symbol(f'cs{sg}', 290, 46, sg); col_symbol(f'cb{sg}', 690, 92, sg)
def col(X, d, z0, big, sg): x, y = P(X, d, z0); use(('cb' if big else 'cs') + str(sg), x, y, K(d) / 100)
def lattice(X, d0, d1, z0, z1, n, c):
    """Chinese railing: two rails with crossed bars"""
    a = ''
    for i in range(n):
        e0, e1 = lerp(d0, d1, i / n), lerp(d0, d1, (i + 1) / n); A, B, C, D = P(X, e0, z0), P(X, e1, z0), P(X, e1, z1), P(X, e0, z1)
        a += f'M{num(A[0])} {num(A[1])}L{num(C[0])} {num(C[1])}M{num(B[0])} {num(B[1])}L{num(D[0])} {num(D[1])}M{num(A[0])} {num(A[1])}V{num(D[1])}'
    w = max(1.6, K((d0 + d1) / 2) * .055); s.path(a, stroke=c, sw=num(w), cap='butt')
    poly(quad(X, d0, d1, z1 - .06, z1 + .10), c); poly(quad(X, d0, d1, z0 - .05, z0 + .08), c)
def rooms(sg, d0, d1, zg, dn=0):
    """student rooms behind the low colonnade, from d0 (near) to d1 (far)"""
    X, Xw = sg * XR, sg * XW
    poly(quad(Xw, d0, d1, zg, zg + 3.3), B3 if sg < 0 else B2)                                              # brick wall in the shade of the walk
    n = max(1, round((d1 - d0) / 4.2))
    for i in range(n):                                                                                      # open doors with lamplight, green shutters
        m = lerp(d0, d1, (i + .5) / n); poly(quad(Xw, m - 1.15, m + 1.15, zg + .2, zg + 2.6), SHUT_D); poly(quad(Xw, m - .62, m + .62, zg + .2, zg + 2.7), GLOW); poly(quad(Xw, m - .62, m + .05, zg + .2, zg + 2.7), GLOW_L)
    poly(floor(X * 1.02, Xw, d0, d1, zg + .15), '#e08a68' if sg < 0 else '#f0a27c')                          # brick walk
    for i in range(n): m = lerp(d0, d1, (i + .5) / n); poly([P(Xw, m - .62, zg + .15), P(Xw, m + .62, zg + .15), P(X * 1.02, m + .95, zg + .15), P(X * 1.02, m - .95, zg + .15)], '#ffd98a')
    if dn: poly(flat(X * 1.02, Xw, d0, zg - dn + .15, zg + .15), B2)
    poly(quad(X * 1.02, d0, d1, zg - .1, zg + .18), W2)
    k = max(2, round((d1 - d0) / 2.9))
    for i in range(k, -1, -1): col(X, lerp(d0, d1, (i + .1) / (k + .2)), zg + .15, False, sg)
    poly(floor(X, sg * (XW + 9), d0, d1, zg + 4.0), '#7a74c8')                                               # flat roof walk
    poly(quad(X * 1.01, d0, d1, zg + 3.05, zg + 3.95), W1 if sg < 0 else W0); poly(quad(X * 1.01, d0, d1, zg + 3.05, zg + 3.32), W3 if sg < 0 else W2)
    lattice(X * 1.01, d0, d1, zg + 4.0, zg + 4.95, max(3, round((d1 - d0) / 1.5)), W0)
def pavilion(sg, d0, d1, zg, dn=0, ncol=4, roof='#6c66c6'):
    X, Xw, Xe = sg * XR, sg * XW, sg * (XW + 11.5); m = (d0 + d1) / 2; L = d1 - d0; ea, ap = zg + 8.5, zg + 11.7
    xo = X * .985; top = ap + .3
    # the end wall that faces us, with its chimney
    s.path(rel(flat(sg * (XW + 5.0), sg * (XW + 6.8), m, ap - 1.2, ap + 1.9)), B2); s.path(rel(flat(sg * (XW + 6.2), sg * (XW + 6.8), m, ap - 1.2, ap + 1.9)), B3); s.path(rel(flat(sg * (XW + 4.8), sg * (XW + 7.0), m, ap + 1.6, ap + 2.1)), W2)
    poly(flat(X * 1.02, Xe, d0, zg - dn + .15, zg + .15), B2); poly(flat(X * 1.02, Xe, d0, zg - .12, zg + .15), W2)
    poly(flat(Xw, Xe, d0, zg, ea), B1 if sg < 0 else B2)
    for a in (2.4, 6.2, 9.6):
        for z in (1.3, 5.2):
            x0, x1 = sg * (XW + a - .62), sg * (XW + a + .62); poly(flat(x0 - .8, x1 + .8, d0, zg + z, zg + z + 2.2) if sg > 0 else flat(x0 + .8, x1 - .8, d0, zg + z, zg + z + 2.2), SHUT); poly(flat(x0 - sg * .14, x1 + sg * .14, d0, zg + z - .15, zg + z + 2.35), W1); poly(flat(x0, x1, d0, zg + z, zg + z + 2.2), GLOW if (a + z) % 3 < 1.9 else '#ffb347')
    poly([P(xo, d0 - .9, ea), P(xo, m, top), P(Xe + sg * .8, m, top), P(Xe + sg * .8, d0 - .9, ea)], roof); poly([P(xo, m + .1, top - .55), P(xo, m, top), P(Xe + sg * .8, m, top), P(Xe + sg * .8, m + .1, top - .55)], lighten(roof, .3))
    e = ''
    for i in range(1, 11): a, b = P(xo + sg * i * 1.28, d0 - .9, ea), P(xo + sg * i * 1.28, m + .1, top - .55); e += f'M{num(a[0])} {num(a[1])}L{num(b[0])} {num(b[1])}'
    s.path(e, stroke=lighten(roof, .16), sw=num(K(m) * .055), cap='butt')
    poly(flat(xo, Xe + sg * .8, d0 - .9, ea - .4, ea + .12), W1); poly(flat(xo, Xe + sg * .8, d0 - .9, ea - .4, ea - .22), W3)
    # the temple front
    poly(quad(Xw, d0, d1, zg, zg + 8.4), B2 if sg < 0 else B1); poly(quad(Xw, d0, d1, zg + 7.0, zg + 8.4), B3 if sg < 0 else B2)
    for i, f in enumerate((.11, .30, .5, .70, .89)):
        c = lerp(d0, d1, f); hw = L * .042
        for z, h in ((.35, 2.9), (4.5, 2.2)):
            if i == 2: poly(quad(Xw, c - hw * 1.5, c + hw * 1.5, zg + .2 if z < 1 else zg + 4.1, zg + z + h + .1), W1); poly(quad(Xw, c - hw * 1.1, c + hw * 1.1, zg + .2 if z < 1 else zg + 4.1, zg + z + h - .15), GLOW_L)
            else:
                z += .6 if z < 1 else 0; h -= .5 if h > 2.5 else 0
                poly(quad(Xw, c - hw * 2.1, c + hw * 2.1, zg + z, zg + z + h), SHUT); poly(quad(Xw, c - hw * 1.2, c + hw * 1.2, zg + z - .12, zg + z + h + .12), W1); poly(quad(Xw, c - hw * .95, c + hw * .95, zg + z, zg + z + h), GLOW)
    poly(floor(X * 1.02, Xw, d0, d1, zg + .15), '#e08a68' if sg < 0 else '#f0a27c'); poly(quad(X * 1.02, d0, d1, zg - .1, zg + .18), W2)
    xb = sg * (XR + 1.0); poly(quad(xb, d0 + .1, d1 - .1, zg + 3.75, zg + 4.05), W2); lattice(xb, d0 + .1, d1 - .1, zg + 4.1, zg + 5.0, 9, W0)
    for i in range(ncol - 1, -1, -1): col(X, lerp(d0 + .8, d1 - .8, i / (ncol - 1)), zg + .15, True, sg)
    A, C, T = (W1, W3, W0) if sg < 0 else (W0, W2, '#ffffff')
    poly(flat(xo * .996, Xw * 1.02, d0 - .1, zg + 7.0, zg + 8.5), W1); poly(flat(xo * .996, Xw * 1.02, d0 - .1, zg + 7.0, zg + 7.42), W3)
    poly(quad(xo, d0 - .1, d1 + .1, zg + 7.0, zg + 8.5), A); poly(quad(xo, d0 - .1, d1 + .1, zg + 7.0, zg + 7.42), C)
    n = 11
    for i in range(n): e = lerp(d0 + .5, d1 - .5, i / (n - 1)); poly(quad(xo, e - .24, e + .24, zg + 7.55, zg + 8.2), C)
    poly([P(xo, d0 - .9, ea), P(xo, d1 + .9, ea), P(xo, m, top)], T); poly([P(xo, d0 + 1.5, ea + .32), P(xo, d1 - 1.5, ea + .32), P(xo, m, top - .78)], C)
    c0, c1 = P(xo, m - 1.3, ea + .5), P(xo, m + 1.3, ea + .5); t = P(xo, m, ea + 1.75); s.path(f'M{num(c0[0])} {num(c0[1])}Q{num(c0[0])} {num(t[1])} {num(t[0])} {num(t[1])}T{num(c1[0])} {num(c1[1])}Z', GLOW)
    poly(quad(xo, d0 - .9, d1 + .9, ea - .24, ea + .2), T)

# ================================================================== the Rotunda, after the measured drawing and photographs of its south front (1 unit = .6)
def rotunda():
    I = lambda x, y, w, h, c, **k: s.rect(x, y, w, h, c, **k)
    # wings: low brick arcades with fan windows under a white balustrade
    def wing(a, b):
        I(a, -108, b - a, 108, B2); I(a, -108, b - a, 10, B3)
        I(a, -30, b - a, 30, W1); I(a, -30, b - a, 7, W0)
        for x in range(int(a) + 62, int(b) - 30, 122): s.path(f'M{x-46} -30a46 46 0 0 1 92 0z', W0); s.path(f'M{x-37} -30a37 37 0 0 1 74 0z', GLOW); s.path(f'M{x} -30v-37M{x} -30l-27 -26M{x} -30l27 -26', stroke=W0, sw=5, cap='butt'); I(x - 7, -92, 14, 20, W0)
        I(a, -122, b - a, 16, W0); I(a, -110, b - a, 5, W3)
        d = ''.join(box(x, -150, 7, 30) for x in range(int(a) + 8, int(b) - 6, 17)); s.path(d, W1); I(a, -160, b - a, 12, W0)
        for x in range(int(a), int(b), 119): I(x, -164, 18, 44, W0); I(x + 12, -160, 6, 40, W2)
    I(-392, -122, 784, 122, B3); wing(-760, -372); wing(372, 760)
    # dome first, then the drum in front of it
    def band(a, b, y, h, c):
        """one moulding around the drum, with square ends where it turns out of sight"""
        if a > 451:
            for sg in (-1, 1): s.path(rel([(sg * x, y - b * math.sqrt(1 - (x / a) ** 2) + 2) for x in (a - .5, a - 4, a - 10, 448)] + [(sg * 448, y + 1), (sg * (a - .5), y + 1)]), W3 if sg < 0 else '#9184c9')
        s.path(f'M{-a} {y}A{a} {b} 0 0 1 {a} {y}V{y+h}A{a} {b} 0 0 0 {-a} {y+h}Z', c); L, Q = (W0, '#b0a4dd') if c == shade else (c, darken(c, .12))
        if a > 451: I(-a, y, a - 448, h, L); I(448, y, a - 448, h, Q)
    shade = s.grad(W0, W0, W1, W2, W3, angle=0)
    dome = 'M-448 -640V-668A448 268 0 0 1 448 -668V-640Z'; cp = s.clip(f'<path d="{dome}"/>')
    s.path(dome, '#f3ebfd')
    s.raw(f'<g clip-path="{cp}">'); s.path('M-460 -640C-452 -800 -330 -925 -60 -945C-230 -900 -330 -800 -345 -640Z', '#ffffff')
    s.path('M150 -960C262 -880 318 -780 322 -640H470V-960Z', '#d2c5f1'); s.path('M262 -930C372 -850 408 -760 410 -640H470V-930Z', '#ab9ddd')
    for a, sag, c, w in ((444, 60, W3, 7), (434, 56, W3, 7), (418, 50, W2, 6), (392, 42, W2, 5), (330, 28, W2, 4), (236, 16, '#e2d8f6', 4)): y = -668 - 268 * math.sqrt(1 - (a / 448) ** 2); s.path(f'M{-a} {num(y)}Q0 {num(y-2*sag)} {a} {num(y)}', stroke=c, sw=w)
    s.raw('</g>')
    # the round skylight on top, lit from inside
    I(-98, -950, 196, 28, W1); I(34, -950, 64, 28, W3); I(-98, -934, 196, 5, W2)
    s.path('M-92 -954Q-60 -980 0 -988Q60 -980 92 -954Z', '#ffe78a'); s.path('M0 -988Q60 -980 92 -954H34Q24 -976 0 -988Z', '#ffc84d'); s.path('M-92 -954Q-60 -980 0 -988Q-46 -974 -58 -954Z', '#fff6cf'); s.path('M-58 -954Q-46 -974 0 -988Q-16 -974 -20 -954M20 -954Q16 -974 0 -988Q46 -974 58 -954', stroke='#c98a3a', sw=4); I(-108, -958, 216, 10, W0); I(40, -958, 68, 10, W2); s.circle(0, -990, 6, W0)
    # drum
    bd = s.grad(B1, B1, B2, B3, angle=0)
    s.path('M-450 -110V-466A450 74 0 0 1 450 -466V-110Z', bd)
    s.path(''.join(f'M{R.choice((-1, 1)) * R.randint(360, 420)} {R.randint(-440, -170)}h{R.randint(12, 24)}' for _ in range(26)), stroke=B3, sw=4, cap='butt', opacity=.6)
    for sx in (-1, 1):                                                                                       # windows on the round wall, squeezed by the curve
        for x, w in ((393, 42), (437, 13)):
            for y, h in ((-446, 112), (-284, 124)):
                a = sx * x - w / 2; I(a - 6, y - 6, w + 12, h + 12, W0 if sx < 0 else W1); I(a, y, w, h, GLOW if (x < 420) == (y < -300) else GLOW_D)
                s.path(f'M{num(a+w/2)} {y}v{h}M{num(a)} {num(y+h/3)}h{w}M{num(a)} {num(y+h*.67)}h{w}', stroke=W1, sw=4, cap='butt')
                if y > -300: g = 13 if x < 420 else 6; s.path(f'M{num(a-g)} -296L{num(sx*x)} -322L{num(a+w+g)} -296Z', W0); I(a - g, -299, w + 2 * g, 9, W2)
    band(449, 80, -520, 68, W3); band(452, 74, -478, 26, shade); band(456, 76, -482, 7, W3); band(464, 78, -500, 20, shade); band(474, 80, -514, 14, shade); band(474, 80, -502, 5, W3)
    s.path('M-454 -512A454 80 0 0 1 454 -512V-652A454 94 0 0 0 -454 -652Z', bd)
    band(449, 97, -690, 40, W3); band(456, 94, -664, 16, shade); band(462, 96, -668, 6, W3); band(472, 98, -682, 17, shade)
    # square block behind the temple front
    I(-330, -716, 660, 120, B2); I(-344, -758, 688, 44, W1); I(-344, -758, 688, 12, W0); I(-338, -724, 676, 8, W3)
    # porch: warm wall in lamplight
    I(-352, -532, 704, 416, B4); I(-284, -484, 568, 368, s.grad('#a93d45', '#c9503f', '#e6764a')); I(-352, -532, 704, 50, '#cdb6d8')
    for x in (-322, 322): I(x - 17, -500, 34, 384, W2 if x < 0 else W3)
    def win(x, y, w, h):
        I(x - w / 2 - 8, y - 8, w + 16, h + 16, W0); I(x - w / 2, y, w, h, GLOW); I(x - w / 2, y, w / 2, h, GLOW_L)
        s.path(f'M{x} {y}v{h}' + ''.join(f'M{num(x-w/2)} {num(y+h*k/4)}h{w}' for k in (1, 2, 3)), stroke=W1, sw=4, cap='butt')
    for x in (-130, 0, 130): win(x, -468, 62, 112)
    for x in (-130, 130): win(x, -290, 62, 134); s.path(f'M{x-50} -302L{x} -334L{x+50} -302Z', W0); I(x - 50, -304, 100, 8, W2)
    I(-50, -296, 100, 180, W0); I(-37, -282, 74, 166, '#fff6c4'); s.path('M-37 -282l20 14v152h-20zM37 -282l-20 14v152h20z', W2); s.path('M-32 -258l10 6v50l-10 -2zM-32 -188l10 2v54h-10zM32 -258l-10 6v50l10 -2zM32 -188l-10 2v54h10z', W1); s.path('M-62 -300L0 -340L62 -300Z', W0); I(-62, -302, 124, 9, W2)
    # steps
    for k in range(13):
        y = -118 + k * 9.1; w = lerp(359, 384, k / 12); I(-w, y, 2 * w, 9.6, W0 if k % 2 == 0 else '#cdbfe6'); I(w * .55, y, w * .45, 9.6, W2 if k % 2 == 0 else W3)
    # columns with leafy capitals
    for x in (-325, -195, -65, 65, 195, 325):
        s.path(f'M{x-21} -486L{x-24} -126H{x+24}L{x+21} -486Z', '#ffffff'); s.path(f'M{x+5} -486L{x+6} -126H{x+24}L{x+21} -486Z', W2); s.path(f'M{x+15} -486L{x+17} -126H{x+24}L{x+21} -486Z', W3)
        I(x - 31, -130, 62, 13, W0); I(x + 6, -130, 25, 13, W2); I(x - 27, -139, 54, 10, W1)
        s.path(f'M{x-22} -486q-2 -22 -15 -34q14 2 19 10q0 -14 18 -20q18 6 18 20q5 -8 19 -10q-13 12 -15 34z', '#fff3cf'); s.path(f'M{x+2} -486q0 -30 -2 -44q18 6 18 20q5 -8 19 -10q-13 12 -15 34z', '#e3cfae'); I(x - 36, -540, 72, 12, W0); I(x + 6, -540, 30, 12, W2)
    # entablature, dentils, pediment with its clock
    I(-354, -612, 708, 74, W1); I(-354, -560, 708, 6, W3); I(-354, -584, 708, 5, W2); I(-354, -612, 708, 14, W2)
    s.path(''.join(box(x, -612, 10, 11) for x in range(-350, 348, 20)), W0)
    I(-384, -632, 768, 21, W0); I(-384, -614, 768, 5, W3)
    s.path('M-384 -630L0 -790L384 -630Z', W0); s.path('M-318 -632L0 -764L318 -632Z', W2); s.path('M-318 -632L0 -764L20 -756L-268 -632Z', W3)
    s.path(''.join(f'M{num(x)} {num(-771+abs(x)*.4166)}l{"-" if x<0 else ""}13 5.4v11l{"" if x<0 else "-"}13 -5.4z' for x in [k * 27 + (13 if k >= 0 else -13) for k in range(-12, 13)] if abs(x) > 24), W0)
    s.circle(0, -682, 45, W0); s.circle(0, -682, 37, NIGHT)
    s.path(''.join(f'M{num(29*math.cos(a))} {num(-682+29*math.sin(a))}L{num(35*math.cos(a))} {num(-682+35*math.sin(a))}' for a in [math.pi * k / 6 for k in range(12)]), stroke='#ffe9a8', sw=5, cap='butt'); s.path('M0 -682L-15 -667M0 -682L4 -708', stroke='#ffe9a8', sw=6)

# ================================================================== trees
def scal(cx, cy, rx, ry, n, bulge=.60, rot=0, jit=.05, r=R):
    """a clump of leaves: an ellipse with a scalloped rim"""
    P = [(cx + rx * math.cos(a + rot) * j, cy + ry * math.sin(a + rot) * j) for a, j in ((2 * math.pi * i / n, 1 + r.uniform(-jit, jit)) for i in range(n))]
    d = f'M{num(P[0][0])} {num(P[0][1])}'
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]): q = math.hypot(x1 - x0, y1 - y0) * bulge; d += f'a{num(q)} {num(q)} 0 0 1 {num(x1-x0)} {num(y1-y0)}'
    return d + 'z'
def fan(x, y, k, rot=0, sq=1.0, stem=False):
    """a ginkgo leaf, a little fan with a notch; x, y = where the stem begins, k = its width, sq squashes it when it lies on the ground"""
    c, q = math.cos(math.radians(rot)), math.sin(math.radians(rot)); f = lambda a, b: (x + (a * c - b * q) * k, y + (a * q + b * c) * k * sq)
    g = lambda P, o: ' '.join(num(P[i] - o[i]) for i in (0, 1)); O = f(0, 0); L, l1, l2, N, r2, r1, Q = (f(*v) for v in ((-.5, -.44), (-.36, -.80), (-.05, -.76), (0, -.50), (.05, -.76), (.36, -.80), (.5, -.44)))
    d = f'M{num(O[0])} {num(O[1])}q{g(f(-.16,-.3),O)} {g(L,O)}q{g(l1,L)} {g(l2,L)}l{g(N,l2)}l{g(r2,N)}q{g(r1,r2)} {g(Q,r2)}q{g(f(.16,-.3),Q)} {g(O,Q)}'
    if stem: A, B, C = f(.10, .26), f(.17, .47), f(.05, .28); e = f(-.045, .02); d += f'q{g(A,O)} {g(B,O)}q{g(C,B)} {g(e,B)}'
    return d.replace(' -', '-') + 'z'
def gclump(name, w, h, seed, tones):
    """one cushion of ginkgo leaves, light on top, dark below"""
    r = random.Random(seed); dk, md, lt, hi = tones
    def rim(rx, ry, n, k, cy, a0=0, a1=360, jit=.05): return ''.join(fan(rx * math.cos(a) * j, cy + ry * math.sin(a) * j, k * r.uniform(.88, 1.12), math.degrees(a) + 90 + r.uniform(-16, 16)) for a, j in ((math.radians(lerp(a0, a1, (i + .5) / n)), r.uniform(1 - jit, 1 + jit)) for i in range(n)))
    def inner(n, rx, ry, cx, cy, k): return ''.join(fan(cx + rx * q * math.cos(a), cy + ry * q * math.sin(a), k * r.uniform(.8, 1.15), r.uniform(-75, 75)) for a, q in ((r.uniform(0, 6.28), r.random() ** .6) for _ in range(n)))
    with symbol(name):
        s.path(rim(w * .40, h * .36, 17, w * .20, h * .07) + ball(0, h * .07, w * .42, h * .38), dk)
        s.path(rim(w * .37, h * .33, 15, w * .19, -h * .03, 150, 390) + ball(0, -h * .02, w * .39, h * .33), md)
        s.path(rim(w * .25, h * .18, 13, w * .20, -h * .11, 0, 360, .12) + ball(-w * .02, -h * .11, w * .27, h * .20) + inner(5, w * .30, h * .14, w * .06, h * .10, w * .15), lt)
        s.path(rim(w * .11, h * .07, 9, w * .15, -h * .20, 0, 360, .2) + ball(-w * .03, -h * .20, w * .12, h * .07) + inner(4, w * .24, h * .13, w * .05, -h * .05, w * .13), hi)
        s.path(inner(4, w * .30, h * .12, w * .06, h * .26, w * .14), md)
for i, tn in enumerate((('#d9821d', GOLD, GOLD_L, GOLD_H), ('#cf741c', '#fbb222', GOLD, GOLD_L), ('#b95c1e', '#ec951f', '#fbb222', GOLD))): gclump(f'g{i}', 100, 86, 40 + i, tn); gclump(f'h{i}', 100, 78, 60 + i, tn)
def ginkgo(x, y):
    """the big ginkgo beside the Rotunda, one golden flame of a tree; x, y = foot of the trunk"""
    bark, bl = '#5d3448', '#94605c'
    with s.at(x, y):
        for a, b, w in ((-120,-262,150), (120,-262,150), (0,-330,170), (-60,-200,170), (64,-200,170), (0,-420,120), (-150,-190,120), (150,-190,110)): use('g2', a, b, w / 100)
        s.path('M-24 30C-16 -60 -18 -120 -11 -210L-3 -420H4L11 -210C18 -120 16 -60 26 30Z', bark); s.path('M-24 30C-16 -60 -18 -120 -11 -210L-3 -420L-1 -210C-4 -120 -4 -60 -6 30Z', bl)
        for d_, w in (('M-6 -150C-30 -200 -80 -216 -118 -262', 12), ('M6 -160C34 -210 84 -222 122 -268', 12), ('M-4 -236C-24 -286 -50 -306 -66 -350', 9), ('M4 -250C24 -298 46 -318 62 -356', 9), ('M-9 -104C-50 -136 -104 -140 -150 -176', 12), ('M10 -112C50 -140 104 -142 148 -172', 12)): s.path(d_, stroke=bark, sw=w)
        for a, b, w, tn in ((2,-470,92,0), (-40,-428,104,0), (48,-420,100,0), (-84,-374,106,0), (6,-382,118,0), (92,-366,104,1), (-128,-314,104,0), (-44,-324,122,0), (52,-318,126,1), (136,-306,100,1), (-164,-244,100,0), (-84,-262,122,0), (12,-262,128,1),
                            (104,-250,124,1), (170,-236,92,2), (-140,-182,110,1), (-52,-198,126,1), (58,-190,128,1), (148,-172,108,2), (-92,-130,112,2), (100,-122,112,2), (8,-136,104,2)): use(('g' if (a + b) % 4 < 2 else 'h') + str(tn), a, b, w / 86, R.uniform(-9, 9))
def magnolia(x, y, h):
    """dark glossy evergreen beside the Rotunda"""
    round_tree(x, y, h, '#1b7a5e', seed=4, k=.95, lt='#2c9a6b', dk='#0f4f4c'); r = random.Random(8); w = h * .285; a = b = ''
    for i in range(64):
        u, v = r.uniform(-1.05, 1.05), r.uniform(-.90, -.36)
        if (u / 1.15) ** 2 + ((v + .60) / .34) ** 2 > 1: continue
        q = r.uniform(-60, 60); e = f'M{num(x+u*w)} {num(y+v*h)}q{num(7*math.cos(math.radians(q-32)))} {num(7*math.sin(math.radians(q-32)))} {num(13*math.cos(math.radians(q)))} {num(13*math.sin(math.radians(q)))}q{num(-7*math.cos(math.radians(q-32)))} {num(-7*math.sin(math.radians(q-32))+4)} {num(-13*math.cos(math.radians(q)))} {num(-13*math.sin(math.radians(q)))}z'
        if u + (v + .6) * 2 < r.uniform(-.5, .9): a += e
        else: b += e
    s.path(b, '#0f4f4c'); s.path(a, '#62cf8f')
def bush(x, y, w, h, c, dkmix=.3, n=5, seed=1):
    """a mound of leaves for woods and hedges; x, y = middle of the foot"""
    r = random.Random(seed); dk, lt = darken(c, dkmix), lighten(c, .22)
    P = [(x + w * (i / (n - 1) - .5) * .8, y - h * (.42 + .25 * math.sin(math.pi * i / (n - 1)) + r.uniform(-.05, .08)), w * r.uniform(.22, .29), h * r.uniform(.34, .42)) for i in range(n)]
    for a, b, rx, ry in P: s.path(scal(a + rx * .12, b + ry * .14, rx, ry, max(9, int((rx + ry) / 7)), r=r), dk)
    s.path(box(x - w * .42, y - h * .42, w * .84, h * .42), dk)
    for a, b, rx, ry in P: s.path(scal(a, b, rx * .97, ry * .96, max(9, int((rx + ry) / 7)), r=r), c); s.path(scal(a - rx * .2, b - ry * .24, rx * .6, ry * .5, max(7, int((rx + ry) / 10)), r=r), lt)
def round_tree(x, y, h, c, trunk='#5b3352', seed=2, k=1.0, lt=None, dk=None):
    r = random.Random(seed); dk, lt = dk or darken(c, .3), lt or lighten(c, .24); w = h * .30 * k
    s.path(f'M{num(x-h*.035)} {num(y)}L{num(x-h*.02)} {num(y-h*.5)}H{num(x+h*.02)}L{num(x+h*.035)} {num(y)}Z', trunk)
    P = [(0, -.80, .62, .17), (-.62, -.62, .60, .17), (.62, -.60, .60, .17), (0, -.56, .78, .20), (-.40, -.42, .60, .14), (.42, -.41, .60, .14)]
    for a, b, rx, ry in P: s.path(scal(x + a * w + w * .08, y + b * h + h * .02, rx * w, ry * h, 13, r=r), dk)
    for a, b, rx, ry in P: s.path(scal(x + a * w, y + b * h, rx * w * .95, ry * h * .93, 13, r=r), c); s.path(scal(x + a * w - rx * w * .2, y + b * h - ry * h * .24, rx * w * .58, ry * h * .52, 9, r=r), lt)

# Observatory Hill with the white dome of McCormick Observatory, west of the Lawn
def observatory():
    r = random.Random(21); H = [(-30,1262), (30,1236), (90,1218), (140,1216), (200,1236), (262,1272), (330,1312)]
    s.path(sm(H, False) + 'V1420H-30Z', '#236577')
    f = lambda x: next(lerp(b, d, (x - a) / (c - a)) for (a, b), (c, d) in zip(H, H[1:]) if a <= x <= c); cols = ['#2c7f8c', '#26707f', '#378c92', '#2c7f8c', '#26707f', '#378c92', '#c9657f', '#d98c5a', '#dcae55']
    x, y = 112, 1222; s.rect(x - 27, y - 22, 54, 34, W1); s.rect(x + 6, y - 22, 21, 34, W3); s.path(f'M{x-29} {y-22}A29 28 0 0 1 {x+29} {y-22}Z', W0); s.path(f'M{x+4} {y-50}A29 28 0 0 1 {x+29} {y-22}H{x+10}Q{x+14} {y-40} {x+4} {y-50}Z', W2); s.path(f'M{x-13} {y-22}Q{x-14} {y-40} {x-7} {y-49}L{x+2} {y-50}Q{x-3} {y-40} {x-2} {y-22}Z', '#27306e'); s.path(f'M{x-11} {y-22}L{x-9} {y-36}L{x-3} {y-35}L{x-4} {y-22}Z', GLOW); s.rect(x - 32, y - 25, 64, 6, W0); s.rect(x + 6, y - 25, 26, 6, W2)
    for row, n in ((0, 30), (1, 26), (2, 24)):
        for i in range(n):
            q = lerp(-26, 326, (i + r.uniform(.1, .9)) / n); yy = f(q) + 5 + row * 19 + r.uniform(-3, 4); k = r.uniform(9, 14); c = r.choice(cols)
            if row == 0 and abs(q - x) < 34: continue
            s.path(scal(q, yy, k, k * .95, 7, r=r), darken(c, .22)); s.path(scal(q - 1.5, yy - 2, k * .86, k * .8, 7, r=r), c)
observatory()

# woods at the foot of the hills
for x, y, w, h, c, q in ((560, 1545, 210, 150, '#d9486a', 3), (420, 1545, 160, 120, '#f07a3c', 4), (1330, 1560, 190, 170, '#e2506e', 5), (1440, 1556, 180, 150, '#f58a3c', 6), (1560, 1560, 200, 190, '#d23f6c', 7), (1690, 1560, 190, 170, '#ffa93d', 8), (300, 1500, 170, 120, '#e2506e', 9)): bush(x, y, w, h, c, seed=q)
ginkgo(572, 1548)
magnolia(1352, 1590, 336)

# ------------------------------------------------------------------ the buildings, from far to near
with s.at(RX, RB, RK): rotunda()
rooms(-1, 91, 95.5, 0, .35); pavilion(-1, 78, 91, -.35, .55); rooms(-1, 62, 78, -.9, .9); pavilion(-1, 47, 62, -1.8, .9); rooms(-1, 38, 47, -2.7)
rooms(1, 91, 95.5, 0, .35); pavilion(1, 78, 91, -.35, .55); rooms(1, 55, 78, -.9)

# ================================================================== the serpentine garden wall, one brick thick and strong because it bends
WX0, WX1, WN = 455, 1730, 200
def wall_at(t):
    """x, top, foot and bend (-1 far .. 1 near) of the wall at t = 0 (left) .. 1 (right)"""
    x = WX0 + (WX1 - WX0) * t; ph = 2 * math.pi * 3.1 * (t + .16 * t * t) / 1.16 + 1.2; w = math.sin(ph)
    return x, lerp(1768, 1716, t) + w * lerp(17, 10, t), lerp(1938, 1846, t) + w * lerp(36, 21, t), w, math.cos(ph)
def garden_wall():
    T = [wall_at(i / WN) for i in range(WN + 1)]; top = [(x, a) for x, a, b, w, c in T[::8]]; foot = [(x, b) for x, a, b, w, c in T[::8]]
    s.path(sm([(x + 8, b + 16) for x, b in foot], False) + sm([(x, b - 30) for x, b in foot[::-1]], False).replace('M', 'L', 1) + 'Z', GOLD_X, opacity=.55)
    g = s._id(); st = ''
    for i in range(0, WN + 1, 5):
        c = T[i][4]; q = B1 if c > .0 else B2; col_ = mix(B1, B0, max(0, c)) if c > 0 else mix(B1, B4, min(1, -c * .95)); st += f'<stop offset="{num(100*i/WN)}%" stop-color="{col_}"/>'
    s.defs.append(f'<linearGradient id="{g}" gradientUnits="userSpaceOnUse" x1="{WX0}" y1="0" x2="{WX1}" y2="0">{st}</linearGradient>')
    s.path(sm(top, False) + sm(foot[::-1], False).replace('M', 'L', 1) + 'Z', f'url(#{g})')
    # bricks: measured along the curve, so they squeeze where the wall turns away
    L = [0]
    for (x0, a0, b0, w0, c0), (x1, a1, b1, w1, c1) in zip(T, T[1:]): L.append(L[-1] + math.hypot(x1 - x0, (b1 - b0) * 2.6))
    def at(l):
        import bisect; j = max(1, min(WN, bisect.bisect_left(L, l))); f = (l - L[j - 1]) / (L[j] - L[j - 1]); return [lerp(p, q, f) for p, q in zip(T[j - 1], T[j])]
    NC = 11; joints, light, dark = '', '', ''; BL = 46
    for j in range(1, NC): s.path(sm([(x, lerp(a, b, j / NC)) for x, a, b, w, c in T[::8]], False), stroke=B3, sw=2.2, cap='butt')
    for j in range(NC):
        l = BL * (.5 if j % 2 else 0)
        while l < L[-1]:
            x, a, b, w, c = at(l); joints += f'M{num(x)} {num(lerp(a,b,j/NC))}V{num(lerp(a,b,(j+1)/NC))}'
            if R.random() < .16 and l + BL < L[-1]:
                x1, a1, b1, w1, c1 = at(l + BL); q = rel([(x + 1.5, lerp(a, b, (j + .12) / NC)), (x1 - 1.5, lerp(a1, b1, (j + .12) / NC)), (x1 - 1.5, lerp(a1, b1, (j + .9) / NC)), (x + 1.5, lerp(a, b, (j + .9) / NC))])
                if c > -.1: light += q if R.random() < .55 else ''
                else: dark += q
            l += BL
    s.path(light, '#ff9a72', opacity=.55); s.path(dark, B3, opacity=.5); s.path(joints, stroke=B3, sw=2.2, cap='butt')
    # coping: a ribbon of bricks on edge
    up = [(x, a - lerp(20, 13, i / (len(top) - 1))) for i, (x, a) in enumerate(top)]
    s.path(sm([(x, a + 7) for x, a in top], False) + sm(top[::-1], False).replace('M', 'L', 1) + 'Z', B4, opacity=.55)
    s.path(sm(up, False) + sm(top[::-1], False).replace('M', 'L', 1) + 'Z', '#ffa883')
    s.path(''.join(f'M{num(x)} {num(a)}V{num(a-lerp(20,13,i/60))}' for i, (x, a, b, w, c) in enumerate(at(L[-1] * i / 60) for i in range(1, 60))), stroke=B1, sw=2.4, cap='butt')
    s.path(sm(up, False), stroke='#ffd0ae', sw=3.5, cap='butt')
def pier(x, y, w, h):
    """square brick post with a stone cap at the end of the wall"""
    s.ellipse(x + 8, y + 2, w * .85, 12, GOLD_X, opacity=.6)
    s.rect(x - w / 2, y - h, w, h, B1); s.rect(x + w * .18, y - h, w * .32, h, B3)
    n = int(h / 15); d = ''.join(f'M{num(x-w/2)} {num(y-h+15*j)}h{num(w)}' for j in range(1, n + 1)) + ''.join(f'M{num(x-w/2+w*(.33*k+(.17 if j%2 else 0)))} {num(y-h+15*j)}v15' for j in range(n) for k in (1, 2)); s.path(d, stroke=B2, sw=2.2, cap='butt')
    s.rect(x - w * .66, y - h - 12, w * 1.32, 16, W1); s.rect(x + w * .1, y - h - 12, w * .56, 16, W3); s.rect(x - w * .56, y - h - 22, w * 1.12, 12, W0); s.rect(x + w * .1, y - h - 22, w * .46, 12, W2)

# ------------------------------------------------------------------ foreground: a carpet of golden ginkgo leaves
def edge_y(x): return 1908 - 8 * math.sin(x / 60) - 12 * (x / 450) if x < 470 else 1800
s.path(sm([(x, edge_y(x)) for x in range(-20, 470, 40)], False) + 'L470 1800H1720V2204H-20Z', s.grad('#ffb930', '#ffcb3a', '#ffbf2e', '#f6a624'))
def scatter(n, y0, y1, x0=0, x1=1700, k=1.0, cols=None, sq=.62, seed=5, keep=None, dens=1.0):
    """leaves lying on the ground, small far away and large near the reader; one path per colour"""
    r = random.Random(seed); cols = cols or (('#ffe05a', 5), ('#fff09c', 2), ('#f7a323', 5), ('#e88a1c', 3), ('#ffd23f', 3), ('#c9d653', 1)); bag = [c for c, m in cols for _ in range(m)]; D = {}
    for _ in range(n):
        q = r.random() ** dens; y = lerp(y0, y1, q); x = r.uniform(x0, x1)
        if keep and not keep(x, y): continue
        D.setdefault(r.choice(bag), []).append(fan(x, y, k * lerp(13, 40, max(0, min(1, (y - 1880) / 320))) * r.uniform(.75, 1.2), r.uniform(0, 360), sq, y > 2000))
    for c, L in D.items(): s.path(''.join(L), c)
s.path(''.join(fan(x, edge_y(x) + R.uniform(-12, 12), R.uniform(13, 19), R.uniform(0, 360), .7) for x in range(0, 440, 7)), '#ffbb31')
COVER = ((14, 1900, 224, 2080), (346, 1900, 470, 2036), (540, 1900, 670, 2050), (730, 1900, 880, 2040), (940, 1900, 1070, 2050), (1240, 1860, 1700, 2040), (1480, 2030, 1700, 2110), (100, 2130, 250, 2210), (1560, 2110, 1700, 2210), (0, 2090, 98, 2180), (1190, 2010, 1310, 2150))
def bare(x, y):
    f = lerp(1938, 1846, (x - 455) / 1275) + 34 if x > 440 else edge_y(x) + 6
    return y > f and not any(a < x < c and b < y < d for a, b, c, d in COVER)
scatter(330, 1900, 2210, keep=bare, dens=1.15)
scatter(120, 1800, 1930, 0, 440, cols=((GOLD, 5), (GOLD_L, 4), (GOLD_D, 2)), seed=9, keep=lambda x, y: y < edge_y(x) + 10 and x > (1960 - y) * .4)          # stray leaves on the grass
scatter(60, 1640, 1780, 420, 1500, k=.8, cols=((GOLD, 5), (GOLD_L, 4), (GOLD_D, 2)), seed=11)

# ================================================================== things for trick-or-treaters
INK = NIGHT
def candy(x, y, k, c, rot=0, c2='#ffffff'):
    with s.at(x, y, k, rot):
        s.path('M-11 0L-27 -11L-23 0L-27 11ZM11 0L27 -11L23 0L27 11Z', darken(c, .16)); s.path(ball(0, 0, 14, 11.5), c); s.path('M-5 -10.6Q3 0 -5 10.6L1 11.3Q9 0 1 -11.3Z', c2); s.path('M-9 -5q3 -4 8 -4', stroke='#ffffff', sw=2.6)
def lolly(x, y, k, c, rot=0, L=52):
    with s.at(x, y, k, rot):
        s.rect(-2.6, 0, 5.2, L, '#fff6e6', r=2.6); s.circle(0, -4, 19, c); s.path('M0 -4m2 0a4 4 0 0 1 -7 3a8 8 0 0 1 9 -12a12 12 0 0 1 6 18a15 15 0 0 1 -19 3', stroke='#ffffff', sw=4)
def cut_face(w, h, kind):
    """a carved, glowing jack-o'-lantern face in a box w x h around 0,0"""
    a, b = w / 2, h / 2; g = s.grad('#ffdf54', '#fff19a', '#ffc53a')
    def cut(d): s.raw(f'<g transform="translate({num(-w*.018)} {num(-h*.035)})">'); s.path(d, '#9c3418', '#9c3418', num(w * .022)); s.raw('</g>'); s.path(d, g)
    if kind == 'smile': cut(f'M{num(-a*.72)} {num(-b*.1)}L{num(-a*.42)} {num(-b*.75)}L{num(-a*.12)} {num(-b*.1)}ZM{num(a*.12)} {num(-b*.1)}L{num(a*.42)} {num(-b*.75)}L{num(a*.72)} {num(-b*.1)}ZM{num(-a*.86)} {num(b*.22)}Q0 {num(b*.62)} {num(a*.86)} {num(b*.22)}Q{num(a*.6)} {num(b*.98)} {num(a*.2)} {num(b*.98)}V{num(b*.68)}H{num(-a*.08)}V{num(b)}Q{num(-a*.66)} {num(b*.92)} {num(-a*.86)} {num(b*.22)}Z')
    if kind == 'wow': cut(ball(-a * .42, -b * .38, a * .22, b * .30) + ball(a * .42, -b * .38, a * .22, b * .30) + ball(0, b * .52, a * .32, b * .34))
    if kind == 'gpu':          # Chip's own face: one die, six memory stacks, a row of pins
        d = f'M{num(-a*.42)} {num(-b*.62)}h{num(a*.84)}q{num(a*.1)} 0 {num(a*.1)} {num(b*.1)}v{num(b*1.04)}q0 {num(b*.1)} {num(-a*.1)} {num(b*.1)}h{num(-a*.84)}q{num(-a*.1)} 0 {num(-a*.1)} {num(-b*.1)}v{num(-b*1.04)}q0 {num(-b*.1)} {num(a*.1)} {num(-b*.1)}z'
        d += ''.join(box(sx * a * .80 - a * .14, -b * .58 + j * b * .44, a * .28, b * .30) for sx in (-1, 1) for j in range(3)) + ''.join(box(x * a - a * .07, y * b, a * .14, b * .16) for x in (-.36, 0, .36) for y in (-.98, .82)); cut(d)
        s.path(ball(-a * .20, -b * .18, a * .085, b * .15) + ball(a * .20, -b * .18, a * .085, b * .15), '#a83c1c'); s.path(f'M{num(-a*.2)} {num(b*.14)}H{num(a*.2)}Q{num(a*.17)} {num(b*.42)} 0 {num(b*.42)}T{num(-a*.2)} {num(b*.14)}Z', '#a83c1c')
def pumpkin(x, y, w, face=None, tone=None, rot=0, stem='#5d8a3a', lit=True):
    """x, y = middle of the foot, w = width"""
    c, l, d, xx = tone or (PUMP, PUMP_L, PUMP_D, PUMP_X); h = w * .78
    with s.at(x, y, 1, rot):
        s.ellipse(w * .06, -h * .02, w * .54, h * .10, '#8a3f1c', opacity=.38)
        for sx, ww, cc in ((-.34, .34, d), (.34, .34, xx), (-.22, .40, c), (.22, .40, d), (0, .44, c)): s.ellipse(sx * w, -h * .5, ww * w * .5, h * (.44 if abs(sx) > .3 else .48 if sx else .5), cc)
        s.path(f'M{num(-w*.13)} {num(-h*.90)}Q{num(-w*.24)} {num(-h*.5)} {num(-w*.13)} {num(-h*.10)}', stroke=d, sw=num(w * .022)); s.path(f'M{num(w*.13)} {num(-h*.90)}Q{num(w*.24)} {num(-h*.5)} {num(w*.13)} {num(-h*.10)}', stroke=xx, sw=num(w * .022))
        s.path(f'M{num(-w*.33)} {num(-h*.74)}Q{num(-w*.44)} {num(-h*.5)} {num(-w*.40)} {num(-h*.34)}M{num(-w*.07)} {num(-h*.88)}Q{num(-w*.12)} {num(-h*.74)} {num(-w*.11)} {num(-h*.62)}', stroke=l, sw=num(w * .04))
        s.path(f'M{num(-w*.10)} {num(-h*.93)}Q{num(-w*.03)} {num(-h*1.0)} {num(-w*.035)} {num(-h*1.11)}L{num(w*.075)} {num(-h*1.15)}Q{num(w*.05)} {num(-h*1.02)} {num(w*.12)} {num(-h*.93)}Q0 {num(-h*.86)} {num(-w*.10)} {num(-h*.93)}Z', stem); s.path(f'M{num(w*.03)} {num(-h*1.133)}L{num(w*.075)} {num(-h*1.15)}Q{num(w*.05)} {num(-h*1.02)} {num(w*.12)} {num(-h*.93)}Q{num(w*.07)} {num(-h*.89)} {num(w*.02)} {num(-h*.9)}Z', darken(stem, .3))
        if face:
            with s.at(0, -h * .46): cut_face(w * .62, h * .56, face)
def pail(x, y, k=1):
    """the orange plastic bucket every child carries; x, y = its middle"""
    with s.at(x, y, k):
        s.path('M-33 -20A35 40 0 0 1 33 -20', stroke='#2b1a4a', sw=4.5); s.ellipse(0, -24, 32, 9, '#7a2b17')
        candy(-13, -29, .62, PINK, -20); candy(12, -31, .62, '#4fc3f7', 24); candy(0, -26, .6, MINT, 4)
        s.path('M-32 -24C-46 0 -34 32 0 34C34 32 46 0 32 -24A32 9 0 0 1 -32 -24Z', PUMP); s.path('M12 -16C30 0 24 26 0 34C34 32 46 0 32 -24A32 9 0 0 1 12 -16Z', PUMP_D)
        s.path('M-20 -4L-12 -16L-5 -2ZM6 -2L14 -16L21 -4ZM-20 8Q0 18 20 7Q12 25 0 25T-20 8Z', INK); s.path('M-30 -14Q-36 0 -30 12', stroke=PUMP_L, sw=4)
SKINS = ('#f7cba6', '#e0a06a', '#9a6242', '#6b4230')
def face(x, y, r, skin, look=(0, 0), mouth='joy', brow='#2b1a2e', eye=1.0):
    """a child's face: round head, big eyes, rosy cheeks"""
    s.circle(x, y, r, skin); s.path(f'M{num(x+r*.42)} {num(y-r*.90)}A{num(r)} {num(r)} 0 0 1 {num(x+r*.1)} {num(y+r)}Q{num(x+r*.86)} {num(y+r*.3)} {num(x+r*.42)} {num(y-r*.9)}Z', mix(skin, '#8a3a5a', .22))
    for sx in (-1, 1):
        ex, ey = x + sx * r * .36 + look[0], y - r * .06 + look[1]; s.ellipse(ex, ey, r * .125 * eye, r * .185 * eye, INK); s.circle(ex - r * .035, ey - r * .07, r * .05 * eye, '#ffffff'); s.ellipse(x + sx * r * .58 + look[0] * .4, y + r * .30, r * .16, r * .10, mix(skin, '#ff5a7a', .5))
        s.path(f'M{num(ex-r*.14)} {num(ey-r*.34)}q{num(r*.14)} {num(-r*.10)} {num(r*.28)} 0', stroke=brow, sw=num(r * .07))
    mx, my = x + look[0] * .8, y + r * .30 + look[1] * .5
    if mouth == 'joy': s.path(f'M{num(mx-r*.30)} {num(my)}H{num(mx+r*.30)}Q{num(mx+r*.26)} {num(my+r*.40)} {num(mx)} {num(my+r*.40)}T{num(mx-r*.30)} {num(my)}Z', '#7a1f3a'); s.path(f'M{num(mx-r*.24)} {num(my)}H{num(mx+r*.24)}V{num(my+r*.09)}H{num(mx-r*.24)}Z', '#ffffff'); s.path(f'M{num(mx-r*.16)} {num(my+r*.33)}q{num(r*.16)} {num(-r*.14)} {num(r*.32)} 0q{num(-r*.16)} {num(r*.13)} {num(-r*.32)} 0z', '#ff8297')
    if mouth == 'wow': s.path(ball(mx, my + r * .14, r * .15, r * .2), '#7a1f3a')
    if mouth == 'smile': s.path(f'M{num(mx-r*.26)} {num(my+r*.03)}q{num(r*.26)} {num(r*.3)} {num(r*.52)} 0', stroke='#7a1f3a', sw=num(r * .10))
def limb(d, c, w, sh=None):
    s.path(d, stroke=c, sw=w)
    if sh: s.raw(f'<g transform="translate({num(w*.16)} {num(w*.16)})">'); s.path(d, stroke=sh, sw=num(w * .5)); s.raw('</g>')
def ground_shadow(x, y, w, h=None): s.ellipse(x, y, w, h or w * .16, '#c26a12', opacity=.55)

def dino():
    """child in a dinosaur suit holding up a bucket; feet at 0,0, faces right"""
    g, gl, gd, gx, sp = '#3cc76c', '#8ee68b', '#229a5e', '#14695a', '#ff7a2f'; sk = SKINS[2]
    ground_shadow(0, 0, 96)
    for a, b, c in (((-166, -100), (-186, -126), (-150, -112)), ((-176, -70), (-206, -80), (-172, -92)), ((-162, -36), (-190, -30), (-176, -60)), ((-120, -14), (-138, 8), (-148, -24))): s.poly([a, b, c], sp)
    s.path('M-36 -92C-74 -76 -108 -52 -136 -62C-154 -70 -158 -90 -150 -112C-182 -96 -188 -48 -160 -24C-120 8 -58 -6 -14 -26Z', gd); s.path('M-36 -92C-74 -76 -108 -52 -136 -62C-154 -70 -158 -90 -150 -112C-166 -100 -172 -78 -160 -58C-140 -34 -80 -50 -30 -66Z', g)
    for x in (-56, 6): s.path(f'M{x+4} -70H{x+46}V-14H{x+4}Z', g if x < 0 else gd); s.path(f'M{x-4} 0C{x-6} -24 {x+8} -34 {x+26} -34C{x+48} -34 {x+58} -20 {x+58} 0Z', g if x < 0 else '#2fb465'); s.path(''.join(ball(x + 14 + j * 17, -3, 7.5, 8) for j in range(3)), '#fff3cf')
    s.poly([(-58, -78), (-82, -92), (-60, -108)], sp); s.poly([(-60, -114), (-86, -130), (-58, -146)], sp)
    s.path('M-60 -64C-66 -116 -54 -168 -6 -172C46 -174 64 -122 60 -64C58 -38 32 -26 0 -26C-32 -26 -58 -38 -60 -64Z', g); s.path('M60 -64C64 -122 46 -174 -6 -172C40 -152 52 -88 18 -27C44 -30 58 -42 60 -64Z', gd)
    s.path('M-14 -146C14 -156 42 -130 42 -92C42 -58 26 -34 4 -34C-20 -34 -34 -60 -34 -92C-34 -118 -28 -140 -14 -146Z', '#dcf7a0'); s.path('M-31 -112H40M-34 -88H42M-31 -64H36', stroke='#a9db76', sw=5)
    # hood: a friendly dinosaur head around the face
    for a, b, c in (((-22, -284), (-44, -306), (-2, -292)), ((-54, -258), (-86, -276), (-34, -280)), ((-70, -218), (-104, -224), (-60, -252)), ((-66, -180), (-98, -172), (-72, -210))): s.poly([a, b, c], sp)
    s.path('M-60 -164C-86 -214 -66 -276 -12 -288C18 -302 74 -298 92 -270C102 -252 94 -236 80 -230C88 -198 74 -160 44 -150C6 -138 -44 -138 -60 -164Z', g); s.path('M92 -270C102 -252 94 -236 80 -230C88 -198 74 -160 44 -150C62 -176 68 -206 58 -234C76 -240 90 -252 92 -270Z', gd); s.path('M-52 -196C-62 -232 -42 -262 -14 -272', stroke=gl, sw=8)
    s.ellipse(12, -196, 51, 45, gx); face(12, -192, 40, sk, (5, -3)); s.path(''.join(ball(a, b, 9) for a, b in ((-14, -222), (-1, -229), (13, -231), (27, -229), (40, -221))), '#2b1a2e')
    for i in range(7): x = -26 + i * 13.4; y = -196 - 45 * math.sqrt(max(0, 1 - ((x - 12) / 51) ** 2)); s.poly([(x - 6.5, y - 3 + abs(i - 3) * .6), (x + 6.5, y - 3 + abs(i - 3) * .6), (x + 1, y + 12)], '#ffffff')
    for x, y in ((-24, -278), (14, -290)): s.circle(x, y, 17, gd); s.circle(x + 1, y + 1, 14, '#ffffff'); s.circle(x + 5, y, 7.5, INK); s.circle(x + 3, y - 3, 2.6, '#ffffff')
    s.ellipse(74, -274, 4, 5, gx); s.ellipse(85, -262, 4, 5, gx)
    # both hands on the bucket
    limb('M46 -138Q84 -92 128 -108', gd, 25); pail(124, -138, 1.08); s.circle(140, -106, 11, sk)
    limb('M-30 -138Q18 -96 84 -122', g, 25, None); s.path('M-30 -128Q18 -86 84 -112', stroke=gd, sw=8); s.path('M80 -136L88 -108', stroke=gl, sw=9); s.circle(95, -120, 12, sk)

def astronaut():
    """child in a space suit who points up at the sky"""
    w, sh, sh2, bl, bd, og = '#ffffff', '#d5cdf3', '#a99edc', '#3f8cff', '#2a5fcc', '#ff7a2f'; sk = SKINS[0]
    ground_shadow(4, 0, 88)
    s.rect(-72, -186, 144, 112, '#8b80cf', r=22); s.path('M40 -186h10a22 22 0 0 1 22 22v68a22 22 0 0 1 -22 22h-10z', '#665bb0')
    for x, c in ((-48, w), (6, sh)): s.rect(x, -88, 42, 74, c, r=12); s.rect(x, -56, 42, 9, og); s.path(f'M{x+5} -76q16 7 32 0M{x+5} -40q16 7 32 0', stroke=sh if x < 0 else sh2, sw=4)
    for x in (-54, 4): s.path(f'M{x} -6V-16C{x} -32 {x+12} -37 {x+26} -37C{x+44} -37 {x+54} -26 {x+54} -6Z', bl if x < 0 else '#3a7ee8'); s.rect(x - 2, -9, 58, 10, bd, r=5)
    limb('M50 -158Q98 -146 88 -98', sh, 30); s.path('M76 -112H104', stroke=og, sw=9); s.circle(88, -90, 16, bl)
    s.path('M70 -84C60 -52 50 -24 62 -10C78 2 114 2 124 -12C132 -30 116 -58 106 -84Z', PINK); s.path('M98 -84C110 -56 112 -22 100 1C112 0 120 -4 124 -12C132 -30 116 -58 106 -84Z', PINK_D); s.path(ball(78, -44, 5) + ball(94, -28, 5) + ball(74, -20, 5) + ball(94, -58, 5) + ball(112, -20, 5), '#ffffff'); s.path('M66 -86h44', stroke='#ffffff', sw=9)
    s.path('M-60 -160C-60 -184 -42 -192 0 -192C42 -192 60 -184 60 -160V-96C60 -78 44 -70 0 -70C-44 -70 -60 -78 -60 -96Z', w); s.path('M20 -191C48 -189 60 -180 60 -160V-96C60 -78 44 -70 8 -70C36 -92 40 -152 20 -191Z', sh); s.rect(-60, -100, 120, 12, bl); s.rect(26, -100, 34, 12, bd); s.rect(-9, -104, 18, 20, '#ffd257', r=4)
    s.rect(-34, -160, 62, 46, '#27306e', r=9); s.rect(-28, -154, 28, 20, '#8ff0e0', r=4); s.path('M-24 -141l6 -6l5 4l7 -8', stroke='#1b8f8a', sw=3.4)
    for (x, y), c in zip(((9, -149), (21, -149), (-22, -124), (-8, -124), (6, -124), (20, -124)), ('#ff5a6e', '#ffd257', '#ffd257', MINT, PINK, '#8fc7ff')): s.circle(x, y, 4.8, c)
    # helmet
    s.circle(0, -226, 60, w); s.path('M26 -280A60 60 0 0 1 10 -167Q70 -200 26 -280Z', sh); s.circle(-58, -224, 13, og); s.circle(58, -224, 13, darken(og, .15)); s.ellipse(0, -222, 48, 43, '#1b2a78')
    face(0, -217, 37, sk, (-4, -7), 'wow', sk, 1.08); s.path('M-37 -226C-37 -252 -16 -263 6 -259C28 -257 40 -242 37 -226C30 -240 18 -245 6 -247C-6 -240 -22 -238 -37 -226Z', '#c2502b'); s.path('M6 -247C-6 -240 -22 -238 -37 -226C-35 -240 -26 -250 -14 -255Z', '#e4713c')
    s.path('M-40 -232A46 42 0 0 1 -16 -258', stroke='#ffffff', sw=7, opacity=.9); s.path('M-44 -214v6', stroke='#ffffff', sw=7, opacity=.9); s.path('M43 -206A48 43 0 0 1 14 -181', stroke='#9fd6ff', sw=5, opacity=.8)
    s.path('M-40 -176Q0 -158 40 -176', stroke=og, sw=9)
    # the arm that points up
    limb('M-50 -156Q-104 -158 -104 -218', w, 30); s.path('M-93 -218Q-94 -164 -50 -146', stroke=sh, sw=8); s.path('M-119 -214H-89', stroke=og, sw=9); s.path('M-104 -240L-110 -272', stroke=bl, sw=11); s.circle(-103, -236, 16, bl); s.path('M-112 -228q10 8 20 0', stroke=bd, sw=4)

def ghost():
    """child under a bed sheet with a flowery hem, skipping along"""
    w, sh, sh2 = '#ffffff', '#ddd6f7', '#b9aee6'
    ground_shadow(4, 2, 84)
    for (x, y, r_), c in zip(((-26, -4, 0), (32, -20, -16)), ('#ff4f6e', '#e63a62')):
        with s.at(x, y, 1, r_):
            s.rect(-9, -66, 18, 56, '#fff3cf'); s.path(''.join(box(-9, -62 + 14 * j, 18, 7) for j in range(4)), '#6fd3f2'); s.path('M-14 0C-16 -16 -4 -20 6 -19C22 -18 30 -10 30 0Z', c); s.rect(-15, -3, 46, 7, '#ffffff', r=3); s.path('M6 -17l7 6M12 -18l7 6', stroke='#ffffff', sw=3)
    d = 'M-70 -52C-78 -104 -70 -160 -52 -194C-38 -224 -16 -238 6 -238C32 -238 50 -222 60 -192C66 -176 86 -170 104 -170C116 -169 122 -158 116 -148C104 -128 100 -92 98 -54Q88 -36 74 -50Q62 -34 48 -48Q34 -32 20 -47Q6 -32 -8 -47Q-22 -32 -36 -48Q-54 -34 -70 -52Z'
    cp = s.clip(f'<path d="{d}"/>'); s.path(d, w); s.raw(f'<g clip-path="{cp}">')
    s.path('M18 -240C70 -220 52 -150 60 -120C66 -90 60 -60 66 -30H130V-240Z', sh); s.path('M104 -172C92 -140 84 -96 82 -40H130V-172Z', sh2); s.path('M-40 -150Q-52 -100 -50 -46M-6 -120Q-12 -80 -8 -44M30 -128Q36 -90 34 -44', stroke=sh, sw=6)
    s.path('M-90 -76Q-30 -58 20 -66T120 -74V-66Q60 -58 20 -58T-90 -68Z', '#8fdff2')
    for x, y in ((-54, -56), (-28, -52), (0, -52), (28, -53), (56, -56), (84, -60)): s.path(ball(x - 4, y, 4) + ball(x + 4, y, 4) + ball(x, y - 4, 4) + ball(x, y + 4, 4), PINK); s.circle(x, y, 2.6, '#ffe14d')
    s.raw('</g>'); s.path('M-46 -178C-36 -206 -20 -220 0 -224', stroke='#ffffff', sw=1)
    for x in (-16, 24): s.ellipse(x, -182, 10.5, 15, INK); s.circle(x - 3.5, -188, 4, '#ffffff')
    s.ellipse(-32, -160, 9, 6, '#ffb3cb'); s.ellipse(40, -160, 9, 6, '#ffb3cb'); s.path('M-10 -160H20Q18 -138 5 -138T-10 -160Z', INK); s.path('M-3 -145q8 -7 16 0q-3 7 -8 7t-8 -7z', '#ff8297')
    pail(112, -106, .95); s.circle(110, -156, 11, SKINS[1])

def grapes():
    """child dressed as a bunch of grapes, all purple balloons"""
    sk = SKINS[3]; V = (('#7a3cf0', '#b08bff', '#5521bd'), ('#9a58ff', '#c9a8ff', '#6d35d6'), ('#5f2bd0', '#9a78f5', '#43169c'))
    ground_shadow(0, 0, 78)
    for x, c in ((-32, '#a4d65e'), (10, '#83bd49')): s.rect(x, -62, 22, 52, c); s.path(f'M{x-5} 0C{x-7} -18 {x+4} -22 {x+13} -22C{x+26} -22 {x+32} -12 {x+32} 0Z', '#4a2a6b')
    limb('M-50 -160Q-96 -170 -104 -222', '#a4d65e', 21); s.circle(-105, -232, 12, sk); s.path('M-113 -238l-6 -9M-105 -242v-11M-97 -238l6 -9', stroke=sk, sw=6)
    limb('M50 -160Q92 -150 84 -110', '#83bd49', 21); s.circle(84, -102, 12, sk)
    s.path('M66 -98C60 -66 58 -44 66 -34C78 -26 98 -26 108 -36C114 -50 108 -72 102 -98Z', '#ffd23f'); s.path('M92 -98C98 -74 100 -46 92 -29C100 -30 105 -32 108 -36C114 -50 108 -72 102 -98Z', '#f0a01c'); s.path('M66 -98q18 8 36 0', stroke='#c9741a', sw=5); s.path('M72 -72h30M70 -54h36', stroke='#ff8a2b', sw=6)
    B = [(-54, -164), (-20, -170), (16, -170), (52, -164), (-62, -134), (-32, -140), (0, -142), (32, -140), (62, -134), (-48, -106), (-16, -110), (18, -110), (50, -106), (-34, -80), (0, -84), (34, -80), (-16, -58), (18, -58), (0, -40)]
    for i, (x, y) in enumerate(B): c, l, d = V[(i * 2 + i // 4) % 3]; s.circle(x, y, 22, d); s.circle(x - 1.5, y - 1.5, 20, c); s.path(f'M{x-12} {y-3}a13 13 0 0 1 11 -11', stroke=l, sw=5)
    for x in (-40, 40): s.circle(x, -226, 21, '#2b1a2e'); s.path(f'M{x-10} -232a12 12 0 0 1 10 -8', stroke='#6a4a63', sw=4)
    s.circle(0, -212, 40, '#2b1a2e'); face(0, -206, 38, sk, (3, 0), 'joy', '#1d1020'); s.path('M-38 -212C-36 -236 -20 -246 0 -246S36 -236 38 -212C24 -228 12 -230 0 -230S-24 -228 -38 -212Z', '#2b1a2e')
    s.path('M4 -250C2 -268 8 -276 18 -284', stroke='#7a4a2c', sw=9); s.path('M0 -240C-14 -236 -26 -240 -34 -232C-40 -244 -56 -244 -62 -238C-60 -252 -52 -262 -38 -264C-34 -276 -20 -280 -8 -272C4 -282 22 -280 28 -268C42 -270 56 -260 60 -246C50 -248 42 -244 38 -236C28 -242 14 -236 0 -240Z', '#3fb45c'); s.path('M0 -240C14 -236 28 -242 38 -236C42 -244 50 -248 60 -246C56 -260 42 -270 28 -268C24 -276 16 -280 8 -279Z', '#258a51'); s.path('M-46 -248L0 -260L46 -254', stroke='#8fdf86', sw=3.6)
    s.path('M26 -272c14 -10 22 2 14 8s-14 -6 0 -12s26 0 24 10', stroke='#3fb45c', sw=4)

def hotdog():
    """a dachshund in a hot dog bun, begging; faces up to the left"""
    b, bl, bd, bx, tn = '#a04c2a', '#c26a3a', '#7a3522', '#59261f', '#e8a765'
    ground_shadow(4, 2, 70)
    s.path('M34 -12C60 -6 74 -18 82 -34', stroke=bd, sw=9)
    s.path('M22 -10C66 -8 82 -50 78 -96C76 -128 58 -146 36 -142L20 -80Z', '#c77a35'); s.path('M22 -14C58 -14 70 -52 66 -94C64 -120 50 -134 34 -132L20 -80Z', '#f0b268')
    s.path('M-22 -10C-66 -8 -82 -50 -78 -96C-76 -128 -58 -146 -36 -142L-20 -80Z', '#e09a4c'); s.path('M-24 -16C-58 -16 -72 -52 -68 -94C-66 -120 -52 -136 -36 -134L-20 -80Z', '#ffd596'); s.path('M-60 -84C-60 -104 -52 -118 -42 -124', stroke='#fff0cf', sw=7)
    s.path('M-28 -138c-10 6 -4 14 -12 20s-2 14 -10 20s0 14 -8 20s2 14 -4 20s6 12 2 20s12 8 14 14L-10 -40ZM28 -138c10 6 4 14 12 20s2 14 10 20s0 14 8 20s-2 14 4 20s-6 12 -2 20s-12 8 -14 14L10 -40Z', '#7fd34e')
    s.path('M-34 -14C-42 -64 -38 -122 -28 -152H28C38 -122 42 -64 34 -14C24 4 -24 4 -34 -14Z', b); s.path('M10 -152H28C38 -122 42 -64 34 -14C28 -4 14 0 4 0C24 -40 24 -110 10 -152Z', bd)
    s.path('M0 -132L-15 -118L13 -102L-15 -86L13 -70L-15 -54L13 -38L-4 -24', stroke='#ffdf2e', sw=10)
    for x in (-26, 26): s.ellipse(x, -5, 23, 10, tn if x < 0 else '#d18f52'); s.path(f'M{x-9} -8v7M{x} -9v8M{x+9} -8v7', stroke=bx, sw=2.6)
    for x, q in ((-24, 1), (24, -1)): s.path(f'M{x} -132Q{x-q*16} -116 {x-q*4} -100', stroke=bl if x < 0 else b, sw=15); s.ellipse(x - q * 2, -95, 11, 9, tn)
    # head
    s.path('M-30 -140H30V-128Q0 -118 -30 -128Z', MINT); s.circle(-2, -122, 8, '#ffd257')
    s.path('M-28 -138C-38 -158 -36 -172 -46 -186C-64 -194 -82 -212 -76 -224C-70 -236 -46 -230 -28 -222C-14 -236 14 -236 26 -216C36 -196 34 -160 28 -138Z', b); s.path('M26 -216C36 -196 34 -160 28 -138H8C20 -160 22 -196 8 -226Z', bd)
    s.path('M-46 -186C-64 -194 -82 -212 -76 -224C-70 -236 -50 -230 -34 -224C-30 -210 -34 -196 -46 -186Z', tn); s.path('M-44 -188C-54 -190 -62 -196 -70 -206', stroke=bx, sw=4); s.path('M-52 -190c-8 8 -4 20 4 20s12 -10 6 -20z', '#ff8297')
    s.ellipse(-76, -226, 9, 7.5, INK); s.circle(-79, -228, 2.4, '#ffffff'); s.ellipse(-20, -204, 6.5, 8.5, INK); s.circle(-22, -207, 2.6, '#ffffff'); s.path('M-28 -219q8 -5 14 -1', stroke=tn, sw=5)
    s.path('M8 -218C34 -226 52 -196 50 -164C48 -142 28 -138 20 -154C14 -172 12 -196 8 -218Z', bx); s.path('M12 -210C28 -212 38 -194 38 -172', stroke=bd, sw=6)

# ------------------------------------------------------------------ the crowd on the grass: small figures, 100 units tall, feet at 0,0
def body(skin, hair, top, legs, shoes='#3a2350', puffs=False, arms=((-20, -38), (20, -38)), hood=None):
    s.ellipse(3, 1, 30, 5.5, 'currentColor', opacity=.45)
    for x in (-13, 3): s.rect(x, -30, 10, 26, legs); s.path(f'M{x-3} 0C{x-3} -8 {x+3} -9 {x+7} -9S{x+14} -7 {x+14} 0Z', shoes)
    for (ax, ay), sx in zip(arms, (-1, 1)): s.path(f'M{sx*12} -54Q{sx*24} -48 {ax} {ay}', stroke=top if sx < 0 else darken(top, .2), sw=9); s.circle(ax, ay, 5, skin)
    s.path('M-17 -56Q0 -66 17 -56L20 -24Q0 -18 -20 -24Z', top); s.path('M4 -61Q12 -60 17 -56L20 -24Q14 -21 5 -21Q12 -40 4 -61Z', darken(top, .2))
    if puffs: s.circle(-16, -86, 8, hair); s.circle(16, -86, 8, hair)
    if hood: s.circle(0, -78, 21, hood)
    else: s.circle(0, -80, 18.5, hair)
    s.circle(0, -76, 16.5, skin); s.circle(-6, -77, 2.5, INK); s.circle(7, -77, 2.5, INK); s.path('M-6 -70q6.500 6 13 0', stroke='#7a1f3a', sw=2.8)
def t_witch():
    s.path('M26 -4L-30 -46', stroke='#8a5a34', sw=4); s.path('M22 -8l22 6l-4 8l-20 -6z', '#e8b04a'); body(SKINS[1], '#ff8a2b', '#8a4bf0', '#ffb347', arms=((-24, -40), (22, -36))); s.path('M-20 -26L-26 -12L-14 -18L-6 -10L4 -18L14 -10L26 -14L20 -28Z', '#6d35d6'); s.ellipse(0, -90, 27, 6, '#3b1c78'); s.path('M-17 -92C-10 -112 -4 -126 12 -134C14 -122 12 -108 18 -92Q0 -86 -17 -92Z', '#5a34c8'); s.path('M-17 -92Q0 -86 18 -92L16 -99Q0 -93 -14 -99Z', '#ff8a2b')
def t_robot():
    s.ellipse(3, 1, 32, 6, 'currentColor', opacity=.45)
    for x in (-15, 4): s.rect(x, -28, 11, 24, '#8fa3c8'); s.rect(x - 3, -7, 17, 8, '#4a5d8c', r=3)
    s.path('M-22 -52Q-40 -52 -38 -34M22 -52Q42 -56 40 -74', stroke='#8fa3c8', sw=9); s.circle(-38, -31, 6, SKINS[2]); s.circle(40, -78, 6, SKINS[2])
    s.rect(-24, -64, 48, 42, '#cfe0f7', r=4); s.rect(6, -64, 18, 42, '#9db6dd', r=4); s.rect(-17, -57, 21, 14, '#27306e', r=2); s.circle(-12, -35, 4, '#ff5a6e'); s.circle(0, -35, 4, '#ffd257'); s.circle(14, -52, 5, MINT)
    s.rect(-20, -102, 40, 36, '#e3eefc', r=4); s.rect(8, -102, 12, 36, '#a9c0e4', r=4); s.rect(-14, -96, 28, 23, '#27306e', r=3); s.circle(0, -84, 11.5, SKINS[2]); s.circle(-4, -85, 2.1, INK); s.circle(5, -85, 2.1, INK); s.path('M-4 -80q4.500 4 9 0', stroke='#7a1f3a', sw=2.2); s.path('M0 -102v-9', stroke='#8fa3c8', sw=4); s.circle(0, -113, 5, '#ff5a6e')
def t_bee():
    s.ellipse(-24, -52, 15, 22, '#e8f7ff'); s.ellipse(24, -52, 15, 22, '#c4e4f7'); body(SKINS[3], '#2b1a2e', '#ffd23f', '#2b1f52', hood='#ffd23f'); s.path('M-18.500 -48H18.500L19 -40H-19ZM-19.500 -33H19.500L20 -25H-20Z', '#2b1f52'); s.path('M-7 -98q-3 -10 -11 -11M7 -98q3 -10 11 -11', stroke='#2b1f52', sw=3); s.circle(-19, -109, 4, '#2b1f52'); s.circle(19, -109, 4, '#2b1f52')
def t_ghost():
    s.ellipse(3, 1, 28, 5.5, 'currentColor', opacity=.45); s.rect(-12, -14, 8, 12, '#ff8a2b'); s.rect(5, -14, 8, 12, '#ff8a2b'); s.path('M-14 0h12v-4h-12zM4 0h12v-4h-12z', '#3a2350'); s.path('M-25 -14C-28 -50 -24 -94 0 -94S28 -50 25 -14Q19 -7 13 -14Q6 -7 0 -14Q-7 -7 -13 -14Q-19 -7 -25 -14Z', '#ffffff'); s.path('M8 -91C24 -80 28 -50 25 -14Q19 -7 13 -14Q16 -50 8 -91Z', '#d5cdf3'); s.ellipse(-8, -68, 4, 6, INK); s.ellipse(7, -68, 4, 6, INK); s.ellipse(-.5, -54, 4, 4.5, INK)
def t_pumpkin():
    s.ellipse(3, 1, 32, 6, 'currentColor', opacity=.45); s.rect(-14, -22, 9, 18, '#3fb45c'); s.rect(4, -22, 9, 18, '#258a51'); s.path('M-18 0h15v-5h-15zM2 0h15v-5h-15z', '#3a2350'); s.path('M-24 -50Q-40 -56 -42 -72M24 -50Q40 -52 42 -40', stroke='#3fb45c', sw=8); s.circle(-42, -75, 5, SKINS[0]); s.circle(42, -37, 5, SKINS[0])
    for x, r_, c in ((-15, 18, PUMP_D), (15, 18, PUMP_X), (0, 20, PUMP)): s.ellipse(x, -40, r_, 24, c)
    s.path('M-11 -42l5 -9l5 9zM3 -42l5 -9l5 9zM-12 -34q13 7 26 0q-3 11 -13 11t-13 -11z', '#4a1d3a'); s.circle(0, -80, 17.5, '#e0a24a'); s.circle(0, -77, 15.500, SKINS[0]); s.circle(-6, -78, 2.4, INK); s.circle(6, -78, 2.4, INK); s.path('M-5 -71q5 5 11 0', stroke='#7a1f3a', sw=2.6); s.path('M-18 -84C-16 -100 16 -100 18 -84Q0 -92 -18 -84Z', '#3fb45c'); s.path('M-2 -96l2 -10l6 1l-2 9z', '#7a4a2c')
def t_hero():
    s.path('M-14 -58C-34 -44 -44 -26 -46 -10Q-30 -16 -16 -8L14 -56Z', '#ff4f6e'); body(SKINS[0], '#5a2b22', '#2f7bff', '#2f7bff', '#ff4f6e', arms=((-26, -44), (28, -78))); s.rect(-19, -30, 38, 6, '#ffd257'); s.circle(0, -44, 7, '#ffd257'); s.path('M-16 -82h33v8h-33z', '#ff4f6e'); s.circle(-6, -78, 3, '#ffffff'); s.circle(7, -78, 3, '#ffffff')
def t_cat():
    s.path('M16 -30Q40 -30 36 -58', stroke='#2b1f52', sw=6); body(SKINS[1], '#2b1a2e', '#43318c', '#2b1f52', '#2b1f52', hood='#2b1f52'); s.path('M-20 -84L-18 -106L-4 -96ZM20 -84L18 -106L4 -96Z', '#2b1f52'); s.path('M-15 -89L-14 -99L-8 -95ZM15 -89L14 -99L8 -95Z', PINK)
def t_queen():
    body(SKINS[2], '#2b1a2e', PINK, PINK_D, puffs=True); s.path('M-17 -54L-30 -8Q0 2 30 -8L17 -54Z', PINK); s.path('M6 -56L17 -54L30 -8Q22 -4 10 -3Z', PINK_D); s.path('M-14 -92L-17 -108L-7 -100L0 -111L7 -100L17 -108L14 -92Z', '#ffd23f')
def t_stroller():
    s.ellipse(3, 1, 30, 5.5, 'currentColor', opacity=.45); s.path('M-20 -16L-24 -66M20 -16L24 -66', stroke='#4a5d8c', sw=5); s.circle(-18, -8, 8.5, INK); s.circle(18, -8, 8.5, INK); s.circle(-18, -8, 3.5, '#cfe0f7'); s.circle(18, -8, 3.5, '#cfe0f7')
    s.path('M-23 -44H23L18 -14H-18Z', '#ff6b74'); s.path('M8 -44H23L18 -14H8Z', '#c73f56'); s.path('M-24 -44A24 28 0 0 1 24 -44Z', '#ff9ea3'); s.path('M10 -69A24 28 0 0 1 24 -44H12Q15 -58 10 -69Z', '#ff6b74')
    s.circle(0, -45, 12.500, PUMP); s.circle(0, -43, 10, SKINS[1]); s.circle(-3.6, -44, 1.7, INK); s.circle(4, -44, 1.7, INK); s.path('M-3 -39.500q3.200 3 6.400 0', stroke='#7a1f3a', sw=1.8); s.path('M-2 -57l1 -6h4l-1 6z', '#3f7a3a'); s.path('M-23 -34Q0 -26 23 -34L18 -14H-18Z', '#fff1b8')
def adult(skin, hair, coat, legs, hairdo='short', bag=None):
    def f():
        s.ellipse(3, 1, 24, 4.5, 'currentColor', opacity=.45)
        for x in (-10, 2): s.rect(x, -42, 9, 40, legs if x < 0 else darken(legs, .2)); s.rect(x - 2, -4, 13, 5, '#2b1a2e', r=2)
        s.path('M-12 -72Q-24 -60 -20 -42', stroke=coat, sw=7); s.path('M12 -72Q25 -60 21 -42', stroke=darken(coat, .22), sw=7); s.circle(-20, -39, 4, skin); s.circle(21, -39, 4, skin)
        s.path('M-14 -74Q0 -80 14 -74L16 -34Q0 -30 -16 -34Z', coat); s.path('M3 -78Q9 -77 14 -74L16 -34Q10 -32 4 -32Q9 -56 3 -78Z', darken(coat, .22))
        if hairdo == 'long': s.path('M-11.500 -90C-15 -80 -15 -72 -13 -66L-7 -68L-8 -86ZM11.500 -90C15 -80 15 -72 13 -66L7 -68L8 -86Z', hair)
        s.circle(0, -89, 11.5, hair); s.circle(0, -86, 10, skin); s.circle(-3.6, -87, 1.7, INK); s.circle(4.200, -87, 1.7, INK); s.path('M-3.500 -82q3.800 3.500 7.500 0', stroke='#7a1f3a', sw=1.9)
        if hairdo == 'bun': s.circle(0, -102, 6, hair)
        if hairdo == 'hat': s.path('M-12 -90C-12 -106 12 -106 12 -90Z', bag or '#ffd23f'); s.rect(-13, -92, 26, 5, lighten(bag or '#ffd23f', .4), r=2)
    return f
TINY = dict(witch=t_witch, robot=t_robot, bee=t_bee, ghost=t_ghost, pumpkin=t_pumpkin, hero=t_hero, cat=t_cat, queen=t_queen, stroller=t_stroller, a1=adult(SKINS[2], '#2b1a2e', '#ff8a5c', '#3b4a8c', 'long'), a2=adult(SKINS[0], '#c2702b', '#2aa7c9', '#4a3560', 'hat', '#ff5a6e'), a3=adult(SKINS[3], '#1d1020', '#ffd257', '#3b4a8c'), a4=adult(SKINS[1], '#5a2b22', '#a184ff', '#2b4a6b', 'bun'))
for q, fn in TINY.items():
    with symbol('t-' + q): fn()
def tiny(q, x, y, h, shade=LAWN_X): use('t-' + q, x, y, h / 100); s.out[-1] = s.out[-1].replace('<use ', f'<use color="{shade}" ')

# a pumpkin beside every few columns
def mini(x, y, w):
    s.ellipse(x, y, w * .56, w * .10, LAWN_X, opacity=.5); s.ellipse(x - w * .25, y - w * .36, w * .25, w * .34, PUMP_D); s.ellipse(x + w * .25, y - w * .36, w * .25, w * .34, PUMP_X); s.ellipse(x, y - w * .37, w * .27, w * .37, PUMP); s.rect(x - w * .05, y - w * .86, w * .1, w * .16, '#3f7a3a')
    s.path(f'M{num(x-w*.24)} {num(y-w*.42)}l{num(w*.09)} {num(-w*.16)}l{num(w*.09)} {num(w*.16)}zM{num(x+w*.06)} {num(y-w*.42)}l{num(w*.09)} {num(-w*.16)}l{num(w*.09)} {num(w*.16)}zM{num(x-w*.28)} {num(y-w*.30)}q{num(w*.28)} {num(w*.13)} {num(w*.56)} 0q{num(-w*.08)} {num(w*.2)} {num(-w*.28)} {num(w*.2)}t{num(-w*.28)} {num(-w*.2)}z', GLOW_L)
for X, d, w in ((-18.9, 60.5, .95), (-18.9, 48.5, 1.05), (-18.9, 80, .9), (-18.9, 71, .85), (18.9, 81, .9), (18.9, 72, .9)): x, y = P(X, d, ground(d)); mini(x, y, K(d) * w)
for sx in (-1, 1):
    for k, (dx, y) in enumerate(((203, 1540), (209, 1556), (215, 1573), (221, 1591))): mini(RX + sx * dx, y + 4, 19 + k * 1.5)

tiny('ghost', 905, 1566, 40)
CROWD = [('a2', -16.2, 86), ('pumpkin', -15.0, 85.5), ('queen', -17.0, 78.5), ('bee', -15.8, 78), ('ghost', -14.6, 78.6), ('hero', -16.9, 71.5), ('cat', -15.8, 71), ('a4', -14.5, 71.8), ('robot', -17.9, 59.2), ('witch', -16.7, 58.7), ('a3', -12.7, 64),
         ('a1', -9.4, 74), ('ghost', -10.7, 73.6), ('bee', -8.2, 73.4), ('pumpkin', -8.6, 66.2), ('hero', -7.3, 66.8), ('a2', -3.6, 80.3), ('cat', -2.4, 80), ('queen', -1.3, 79.4), ('hero', 3.2, 86.5), ('witch', 4.4, 86), ('a4', 1.3, 71.2), ('stroller', 1.3, 70.3), ('pumpkin', 3.1, 70.5), ('ghost', 4.2, 71),
         ('robot', 7.6, 77.5), ('a3', 8.8, 77.9), ('queen', 10.0, 77.3), ('bee', -3.2, 67), ('cat', 8.2, 68.4), ('a1', 9.5, 68.8), ('cat', -16.3, 51.0)]
for q, X, d in sorted(CROWD, key=lambda v: -v[2]): x, y = P(X, d, ground(d)); tiny(q, x, y, K(d) * (2.08 if q[0] == 'a' else 1.62))
garden_wall(); pier(452, 1962, 58, 214); pumpkin(452, 1730, 62, 'wow')
tiny('hero', 250, 1846, 106); tiny('witch', 184, 1950, 160, '#b8641a'); tiny('robot', 306, 1934, 142, '#b8641a')

# ================================================================== Chip, tonight a wizard, hands out the candy
CX, CB, CS = 1398, 2100, 300; CY = CB - .825 * CS; CK = CS / 200; CC = MINT
def hay(x, y, w, h):
    """hay bale; x, y = top left of its front"""
    s.ellipse(x + w * .5, y + h, w * .58, 16, '#c26a12', opacity=.6)
    s.path(f'M{x} {y}L{x+20} {y-34}H{x+w+20}L{x+w} {y}Z', '#ffdf8a'); s.rect(x, y, w, h, '#e8a540'); s.path(f'M{x+w} {y}l20 -34v{h}l-20 34z', '#b9742a')
    r = random.Random(4); s.path(''.join(f'M{num(r.uniform(x+4,x+w-34))} {num(r.uniform(y+6,y+h-5))}l{num(r.uniform(18,34))} {num(r.uniform(-5,5))}' for _ in range(34)), stroke='#c9812c', sw=3.5); s.path(''.join(f'M{num(r.uniform(x+4,x+w-34))} {num(r.uniform(y+6,y+h-5))}l{num(r.uniform(14,30))} {num(r.uniform(-5,5))}' for _ in range(26)), stroke='#ffd27a', sw=3.5); s.path(''.join(f'M{num(r.uniform(x+14,x+w-14))} {num(r.uniform(y-29,y-6))}l{num(r.uniform(14,28))} {num(r.uniform(-4,4))}' for _ in range(16)), stroke='#e8b24f', sw=3.5)
    for q in (.27, .73): s.path(f'M{num(x+w*q)} {y+h}V{y}l20 -34', stroke='#8a4f2a', sw=5, cap='butt')
def cauldron(x, y, k):
    """black pot heaped with sweets; x, y = middle of its rim"""
    c, l, d = '#3a2b78', '#6a59b8', '#231748'
    with s.at(x, y, k):
        for a in (-52, 0, 52): s.path(f'M{a-9} 84l4 28h10l4 -28z', d)
        s.path('M-92 24a18 18 0 1 0 2 34M92 24a18 18 0 1 1 -2 34', stroke=l, sw=7); s.ellipse(0, 0, 94, 20, d)
        r = random.Random(12); cols = [PINK, '#4fc3f7', '#ffd23f', '#ff5a6e', MINT, '#b08bff', '#ff8a2b', '#8fe36b']
        for a, b, q, c_ in ((-34, -42, -14, '#ff5a6e'), (30, -50, 12, '#ffd23f'), (62, -30, 26, PINK)): lolly(a, b, 1.05, c_, q, 44)
        for i, (a, b) in enumerate(((-64, -8), (-40, -16), (-14, -24), (12, -26), (38, -20), (62, -10), (-52, 2), (-26, -6), (2, -10), (28, -6), (52, 2), (-10, 6), (18, 8), (-38, 8), (40, 9))): candy(a, b, .84, cols[(i * 3) % 8], r.uniform(-60, 60))
        s.path('M-94 0C-112 48 -92 96 0 100C92 96 112 48 94 0A94 20 0 0 1 -94 0Z', c); s.path('M46 17A94 20 0 0 0 94 0C112 48 92 96 0 100C66 84 70 50 46 17Z', d); s.path('M-84 26Q-94 58 -66 78', stroke=l, sw=8); s.path('M-94 0A94 20 0 0 0 94 0L97 13A98 21 0 0 1 -97 13Z', l); s.path('M30 19A94 20 0 0 0 94 0L97 13A98 21 0 0 1 32 32Z', '#4b3a94')
        s.path(ball(-30, 62, 9, 11) + ball(18, 62, 9, 11), GLOW); s.path('M-24 80q18 10 36 0', stroke=GLOW, sw=6)
def crescent(x, y, r, c, rot=0): s.raw(f'<path transform="translate({x} {y}) rotate({rot})" d="M{num(r*.3)} {num(-r*.95)}A{r} {r} 0 1 0 {num(r*.95)} {num(r*.3)}A{num(r*.78)} {num(r*.78)} 0 1 1 {num(r*.3)} {num(-r*.95)}Z" fill="{c}"/>')
def wizard():
    s.ellipse(CX + 6, CB + 2, 205, 26, '#c26a12', opacity=.6)
    with s.at(CX, CY, CK):                                                                                 # the cape hangs behind
        s.path('M-94 -92C-126 -50 -142 40 -156 132Q-140 120 -126 136Q-108 120 -88 138Q-64 122 -42 140Q-18 124 2 140Q24 124 46 140Q70 122 92 138Q110 120 130 136Q144 120 158 130C144 40 128 -50 94 -92Z', '#e0459f')
        s.path('M-94 -92C-126 -50 -142 40 -156 132Q-140 120 -126 136Q-108 120 -88 138L-70 -60Z', PINK); s.path('M-128 134C-122 70 -112 20 -100 -20M-90 137C-90 100 -88 70 -86 40M92 137C94 100 92 70 90 40M130 135C122 70 112 20 100 -20', stroke='#b52f86', sw=5)
        s.path('M-94 -92C-126 -50 -142 40 -156 132Q-148 126 -140 129C-130 60 -118 -10 -92 -56Z', VIO); s.path('M94 -92C128 -50 144 40 158 130Q150 123 141 128C130 60 118 -10 92 -56Z', VIO_D)
    s.chip(CX, CY, CS, mood='joy', color=CC, shoes=VIO, arms=False, shadow=False, look=(-6, 4))
    with s.at(CX, CY, CK, -4):                                                                             # the hat
        s.ellipse(0, -100, 124, 19, '#2f1580'); s.ellipse(0, -104, 124, 18, VIO); s.path('M30 -86.500A124 18 0 0 0 124 -104A124 18 0 0 0 70 -119Z', VIO_D)
        s.path('M-78 -108C-66 -150 -50 -194 -26 -228C-8 -254 20 -268 52 -262C78 -256 92 -238 94 -220C78 -232 58 -232 44 -218C42 -214 44 -206 46 -198C54 -166 66 -136 78 -108Q0 -84 -78 -108Z', VIO)
        s.path('M52 -262C78 -256 92 -238 94 -220C78 -232 58 -232 44 -218C42 -214 44 -206 46 -198C54 -166 66 -136 78 -108Q54 -100 27 -99C36 -140 32 -196 12 -246C24 -258 38 -264 52 -262Z', VIO_D); s.path('M-58 -138C-48 -168 -36 -196 -18 -220', stroke=VIO_L, sw=8)
        s.path('M-14 -204Q10 -189 40 -196M2 -226Q20 -217 37 -217.500', stroke='#371795', sw=5)
        s.path('M-78 -108Q0 -84 78 -108L70 -130Q0 -106 -70 -130Z', '#ffc629'); s.path('M78 -108L70 -130Q50 -123 28 -119.500L30 -94.500Q56 -99 78 -108Z', '#f0931f'); s.circle(94, -214, 11, '#ffc629'); s.path('M94 -225a11 11 0 0 1 4 21q-2 -10 -4 -21z', '#f0931f')
        crescent(-22, -158, 17, '#ffe56b', -8); s.circle(24, -166, 9, MINT); s.path('M10 -161Q24 -154 38 -172', stroke=MINT_L, sw=4); s.circle(6, -136, 4.5, PINK); s.circle(-46, -142, 4.500, MINT_L)
    # left hand drops a sweet into the bucket, right hand digs for the next one
wizard(); hay(1508, 2032, 250, 92); s.ellipse(1592, 2020, 66, 8, '#b98232', opacity=.55); cauldron(1584, 1920, .90)       # the bale stands in front of the cape and carries the pot
LX, LY, HX, HY2 = CX - .48 * CS, CY + .09 * CS, 1172, 1826
def fingers(x, y, rot):
    """bent fingers on a closed glove"""
    with s.at(x, y, 1, rot): s.path('M-17 -11q17 -8 33 1M-19 2q19 -8 36 1', stroke='#cfc8ea', sw=4.6)
for fn, x, y, k in ((ghost, 398, 2078, 1), (grapes, 604, 2094, 1), (astronaut, 794, 2084, 1), (dino, 1002, 2090, 1)):
    with s.at(x, y, k): fn()
s.arm(LX + 6, LY, 1202, 1922, HX, HY2, CS, color=CC); candy(HX - 28, HY2 + 36, 1.35, '#ff3f6a', -52, '#ffd9e4'); s.glove(HX, HY2, CS); fingers(HX, HY2, -38); candy(1122, 1906, 1.12, '#38b6ff', 24)
s.arm(CX + .48 * CS - 6, LY, 1584, 1912, 1580, 1866, CS, color=CC); lolly(1590, 1812, 1.25, PINK, 10, 46); s.glove(1582, 1862, CS); fingers(1582, 1862, 8)
with s.at(1254, 2168, .86): hotdog()
pumpkin(118, 2092, 214, 'gpu'); pumpkin(262, 2134, 126, 'smile')

# ================================================================== a ginkgo branch with a cardinal, the state bird of Virginia
def big_leaf(x, y, k, rot, c=GOLD, l=GOLD_L, d=GOLD_D):
    """a ginkgo leaf seen close; x, y = end of its stem at the twig, k = width"""
    with s.at(x, y, k / 100, rot):
        s.path('M-2.500 0Q3 -26 0 -52', stroke=d, sw=6)
        s.path('M0 -48C-12 -70 -30 -84 -50 -92C-54 -112 -40 -130 -14 -134L-3 -106L4 -134C32 -132 54 -112 50 -92C30 -84 12 -70 0 -48Z', c); s.path('M0 -48L-3 -106L4 -134C32 -132 54 -112 50 -92C30 -84 12 -70 0 -48Z', d); s.path('M0 -48C-12 -70 -30 -84 -50 -92C-53 -104 -48 -116 -38 -124C-34 -100 -18 -72 0 -48Z', l)
        s.path('M-2 -60C-8 -84 -14 -104 -22 -122M2 -60C10 -84 18 -104 28 -122M4 -62C16 -82 28 -92 42 -102', stroke=mix(d, '#a8501a', .35), sw=2.6)
def cardinal(x, y, k):
    """x, y = feet on the branch; looks to the left"""
    r, l, d, m = '#f2304e', '#ff6b74', '#b81d42', '#2a1233'
    with s.at(x, y, k):
        s.path('M30 -34C62 -14 92 18 116 58L100 70C76 40 46 12 14 -8Z', d); s.path('M26 -30C56 -10 84 22 108 64L100 70C76 40 46 12 14 -8Z', r)
        s.path('M-8 -4v10M8 -4v10', stroke='#c26a3a', sw=5)
        s.path('M-42 -64C-46 -30 -22 0 10 -2C40 -4 54 -28 44 -54C36 -78 20 -96 -4 -100Z', r); s.path('M10 -2C40 -4 54 -28 44 -54C40 -66 34 -76 26 -84C36 -50 24 -16 -8 -5C-2 -2 4 -1.500 10 -2Z', d)
        s.path('M8 -74C40 -74 58 -44 74 -10C44 -8 14 -18 4 -44C0 -56 2 -68 8 -74Z', d); s.path('M8 -74C28 -72 42 -58 52 -40C34 -34 14 -36 4 -44C0 -56 2 -68 8 -74Z', '#d8264a'); s.path('M18 -34L54 -18M26 -26L62 -12', stroke='#8f1638', sw=4)
        s.path('M-46 -66C-54 -88 -44 -108 -24 -112C-20 -124 -6 -138 12 -142C8 -130 12 -118 14 -106C22 -92 18 -70 6 -60C-8 -48 -36 -48 -46 -66Z', r); s.path('M-24 -112C-20 -124 -6 -138 12 -142C2 -130 -2 -118 -6 -108Z', l); s.path('M12 -142C8 -130 12 -118 14 -106C22 -92 18 -70 6 -60C2 -57 -2 -55 -6 -54C10 -76 8 -106 2 -122C4 -130 8 -138 12 -142Z', d)
        s.path('M-52 -92C-42 -104 -28 -100 -26 -88C-24 -74 -34 -62 -46 -64C-54 -72 -56 -84 -52 -92Z', m); s.path('M-46 -92L-76 -80L-44 -72C-40 -78 -40 -86 -46 -92Z', '#ff9a2e'); s.path('M-76 -80L-44 -72C-42 -76 -41 -79 -41 -82Z', '#d9661c'); s.circle(-24, -90, 7, '#ffffff'); s.circle(-25, -90, 5.2, INK); s.circle(-27, -92, 1.8, '#ffffff'); s.path('M-34 -52Q-30 -34 -18 -22', stroke=l, sw=6)
def branch():
    bk, bl = '#5a3350', '#8f6076'
    for d_ in ('M1470 1096Q1452 1072 1424 1064', 'M1640 1054Q1664 1090 1668 1130', 'M1508 1090Q1500 1120 1478 1142'): s.path(d_, stroke=bk, sw=8)
    s.path('M1712 1040C1650 1062 1600 1078 1550 1086C1490 1096 1440 1112 1392 1146L1388 1141C1432 1100 1486 1080 1546 1070C1600 1060 1650 1040 1712 1012Z', bk); s.path('M1712 1012C1650 1040 1600 1060 1546 1070C1486 1080 1432 1100 1388 1141C1440 1108 1490 1088 1548 1078C1602 1068 1652 1048 1712 1024Z', bl)
    L = [(1392,1142,66,205), (1390,1142,60,150), (1396,1140,58,258), (1426,1064,58,300), (1424,1064,62,235), (1428,1066,50,345), (1478,1142,68,200), (1476,1142,60,150), (1480,1140,54,250), (1534,1086,62,176), (1668,1130,70,190), (1670,1130,62,140), (1666,1128,58,240), (1612,1068,60,190), (1694,1030,58,160), (1690,1022,54,20), (1640,1050,50,340)]
    for i, (x, y, k, r_) in enumerate(L): c, l, d = ((GOLD, GOLD_L, GOLD_D), ('#ffb52c', GOLD, '#e08a1c'), (GOLD_L, GOLD_H, '#f7ac24'))[i % 3]; big_leaf(x, y, k, r_, c, l, d)
with s.at(0, 11): branch(); cardinal(1566, 1080, .92)

# ================================================================== the very front: mums, pale pumpkins, big leaves, sweets that missed the bucket
for q, (a, b, c) in dict(p=('#ff5fb8', '#ff9dd6', '#c42c88'), v=('#8a5cff', '#b99aff', '#5a30c8'), w=('#ffffff', '#fff3c9', '#cfc3f0')).items():
    with symbol('mum-' + q):
        for n, r1, w, cc, o in ((13, 20, 5.2, c, 0), (12, 17.500, 4.8, a, .2), (9, 11, 4.2, b, .1)): s.path(''.join(f'M0 0L{num(r1*math.cos(2*math.pi*(i+o)/n))} {num(r1*math.sin(2*math.pi*(i+o)/n))}' for i in range(n)), stroke=cc, sw=w * 1.6)
        s.circle(0, 0, 4.6, '#ffd23f')
def mums(x, y, w, h, q, n, seed):
    """a cushion of garden mums; x, y = middle of the foot"""
    r = random.Random(seed); s.path(scal(x, y - h * .42, w * .52, h * .55, 17, r=r), '#0f5a4e'); s.path(scal(x - w * .03, y - h * .47, w * .47, h * .47, 15, r=r), '#1f8a5c'); P = []
    for _ in range(4000):
        a, e = r.uniform(0, 6.283), r.random() ** .5; px, py = x + math.cos(a) * e * w * .45, y - h * .47 + math.sin(a) * e * h * .44
        if all(math.hypot(px - u, (py - v) * 1.1) > 29 for u, v in P): P.append((px, py))
        if len(P) == n: break
    for px, py in sorted(P, key=lambda v: v[1]): use('mum-' + (q if r.random() < .86 else 'w'), px, py, r.uniform(.78, 1.0), r.uniform(0, 40))
def ground_leaf(x, y, k, rot, i=0):
    c, l, d = ((GOLD_L, GOLD_H, '#ffc233'), ('#ff9a2a', '#ffb84a', '#e27a1c'), ('#ffd84a', '#ffec8a', '#f7ab22'))[i % 3]
    s.raw(f'<g transform="translate({x} {y})scale(1 .7)">'); q = math.radians(rot); s.path(fan(5 + .48 * k * math.sin(q), 8 - .48 * k * math.cos(q), k * 1.08, rot, 1, True), '#b8641a', opacity=.6); big_leaf(0, 0, k * 1.05, rot, c, l, d); s.raw('</g>')
WHITE = ('#fff6ea', '#ffffff', '#ddd2e8', '#b7a8cf')
mums(178, 2222, 150, 104, 'p', 11, 5); pumpkin(40, 2184, 128, None, WHITE, stem='#6f9a4a')
mums(1640, 2226, 190, 128, 'v', 17, 8); pumpkin(1524, 2200, 104, None, WHITE, stem='#6f9a4a'); pumpkin(1594, 2212, 70, None, stem='#5d8a3a')
for x, y, k, r_, i in ((352, 2196, 92, 38, 1), (494, 2164, 74, -70, 0), (640, 2206, 96, 24, 2), (786, 2166, 74, 112, 1), (900, 2204, 92, -34, 0), (1060, 2170, 74, 70, 2), (1404, 2200, 84, -14, 0)): ground_leaf(x, y, k, r_, i)
candy(560, 2146, 1.05, '#ff4f6e', 20); candy(974, 2146, 1.05, '#38b6ff', -16)
# a few leaves still in the air, all of them below the skyline
AIR = {}
for x, y, k, r_, c in ((1310, 1300, 24, 200, 0), (1452, 1290, 26, 140, 1), (1366, 1392, 20, 70, 0), (1590, 1268, 26, 215, 2), (1664, 1322, 22, 160, 0), (1500, 1236, 22, 20, 2), (704, 1756, 22, 20, 0), (524, 1802, 24, 150, 1), (888, 1790, 24, -30, 0), (1070, 1748, 22, 70, 1), (806, 1700, 18, -40, 0), (618, 1716, 18, 120, 2)): AIR.setdefault((GOLD, GOLD_L, GOLD_D)[c], []).append(fan(x, y, k, r_, 1, True))
for c, L in AIR.items(): s.path(''.join(L), c)

s.save('/home/user/sky-book/art/open-virginia.svg')
