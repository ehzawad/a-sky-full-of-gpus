import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('cornell')
s = Scene('open-cornell', u.palette, w=1700, h=2200, title=u.name.replace('\n', ' ') + ' under its GPU sky',
          desc='An autumn evening above Cayuga Lake: the stone clock tower rings its chimes from the top of the grassy slope, a slim footbridge crosses a deep gorge above a white waterfall, '
               'and Chip, in headphones, holds a big yellow sound dish toward four birds singing on a maple branch.')
# ------------------------------------------------------------------ sky, stars, title
TX, TY = 404, 1468                       # foot of the clock tower
KEY = [(0, '#04142a'), (230, '#06253f'), (520, '#093a59'), (800, '#0d526f'), (1010, '#12657f'), (1170, '#1b7a90'), (1240, '#3593a0'), (1300, '#6fb6ab'), (1350, '#b5d3ad'), (1420, '#e2dfae'), (2210, '#e2dfae')]
def at_y(y):
    for (a, p), (b, q) in zip(KEY, KEY[1:]):
        if y <= b: return mix(p, q, max(0, (y - a) / (b - a)))
    return KEY[-1][1]
SKYLINE = [(0, 1072), (TX - 66, 1072), (TX - 62, 1044), (TX - 48, 1030), (TX - 28, 986), (TX - 11, 944), (TX - 7, 899), (TX + 16, 899), (TX + 19, 942), (TX + 36, 980), (TX + 60, 1032), (TX + 75, 1045),
           (TX + 77, 1104), (560, 1122), (620, 1150), (690, 1188), (760, 1214), (1302, 1214), (1304, 1196), (1446, 1180), (1448, 1136), (1586, 1128), (1588, 1070), (1700, 1062)]      # measured from a render: glow, tower, glow, hills, trees
HAWK = (980, 916, 326, 276)               # kept free for the hawk
s.opener(u.rank, u.name, u.counts, skyline=SKYLINE, sky=[at_y(k * 2204 / 64 - 2) for k in range(65)], avoid=[(50, 0, text_w(str(u.rank), 330, 900) + 72, 452), (0, 0, 1700, 14), (0, 0, 14, 1200), (1686, 0, 14, 1200), (TX - 46, 860, 106, 100), HAWK])
# ------------------------------------------------------------------ small tools
def N(v, nd=1):
    t = f'{v:.{nd}f}'
    if '.' in t: t = t.rstrip('0').rstrip('.')
    return '0' if t in ('-0', '') else t
def rel(S, nd=1):
    """path data from absolute steps, written relative and rounded, so that the file stays small"""
    X = Y = 0; o = ''
    for g in S:
        if g == 'Z': o += 'z'; continue
        V = [round(v, nd) for v in g[1:]]; W = [N(v, nd) for v in V] if g[0] == 'M' else [N(v - (Y if i % 2 else X), nd) for i, v in enumerate(V)]
        o += ('M' if g[0] == 'M' else g[0].lower()) + ''.join(('' if i == 0 or w[0] == '-' else ' ') + w for i, w in enumerate(W)); X, Y = V[-2], V[-1]
    return o
def poly(P, nd=1): return rel([('M', *P[0])] + [('L', *p) for p in P[1:]] + ['Z'], nd)
def curve(P, close=True, k=.1667, nd=1):
    """a smooth line through points"""
    n = len(P); S = [('M', *P[0])]; g = (lambda j: P[j % n]) if close else (lambda j: P[max(0, min(n - 1, j))])
    for i in range(n if close else n - 1):
        (ax, ay), (bx, by), (cx, cy), (ex, ey) = g(i - 1), g(i), g(i + 1), g(i + 2); S.append(('C', bx + (cx - ax) * k, by + (cy - ay) * k, cx - (ex - bx) * k, cy - (ey - by) * k, cx, cy))
    return rel(S + (['Z'] if close else []), nd)
def through(P, x):
    """height of a broken line at x"""
    for (a, b), (c, e) in zip(P, P[1:]):
        if a <= x <= c: return b + (e - b) * (x - a) / ((c - a) or 1)
    return P[0][1] if x < P[0][0] else P[-1][1]
def limb(P, W, n=6):
    """outline of a branch, neck or tail: centre line P, widths W"""
    Q = []; m = len(P)
    for i in range(m - 1):
        a, b, c, e = P[max(0, i - 1)], P[i], P[i + 1], P[min(m - 1, i + 2)]
        for q in range(n):
            t = q / n; Q.append(tuple(.5 * (2 * b[v] + (c[v] - a[v]) * t + (2 * a[v] - 5 * b[v] + 4 * c[v] - e[v]) * t * t + (3 * b[v] - a[v] - 3 * c[v] + e[v]) * t ** 3) for v in (0, 1)))
    Q.append(P[-1]); m = len(Q) - 1; L, R_ = [], []
    for i, (x, y) in enumerate(Q):
        (x0, y0), (x1, y1) = Q[max(0, i - 1)], Q[min(m, i + 1)]; h = math.hypot(x1 - x0, y1 - y0) or 1; t = i / m * (len(W) - 1); j = min(len(W) - 2, int(t)); w = (W[j] + (W[j + 1] - W[j]) * (t - j)) / 2
        L.append((x - (y1 - y0) / h * w, y + (x1 - x0) / h * w)); R_.append((x + (y1 - y0) / h * w, y - (x1 - x0) / h * w))
    return L + R_[::-1]
def use(i, x, y, k=1, rot=0, flip=False, ky=None):
    """place a copy of a shape kept in <defs>"""
    a = N(k, 3); t = f'translate({N(x)} {N(y)})' + (f'rotate({N(rot)})' if rot else '') + (f'scale({"-" if flip else ""}{a}' + (f' {N(ky if ky else k, 3)}' if flip or ky else '') + ')' if k != 1 or flip or ky else '')
    return f'<use href="#oc-{i}" transform="{t}"/>'
def lens(x, y, w, h):
    """a flat ripple, pointed at both ends"""
    return f'M{N(x-w/2)} {N(y)}q{N(w/2)} {N(-h)} {N(w)} 0q{N(-w/2)} {N(h)} {N(-w)} 0z'
def balls(P): return ''.join(f'M{N(x-r)} {N(y)}a{N(r)} {N(r)} 0 1 1 {N(2*r)} 0a{N(r)} {N(r)} 0 1 1 {N(-2*r)} 0z' for x, y, r in P)

# ------------------------------------------------------------------ autumn trees: leafy clumps kept once in <defs>, then planted many times
FALL = dict(gold=('#ffd34e', '#f8ab2c', '#dd7a2c', '#fff0a0'), amber=('#ffb23c', '#f58528', '#cc5832', '#ffdb7c'), orange=('#ff8b3d', '#ee6034', '#bb3b45', '#ffc470'), coral=('#ff6b4b', '#e1443f', '#a42b50', '#ffab7c'),
            scarlet=('#f0483f', '#c62b49', '#82204f', '#ff916c'), crimson=('#cf3452', '#962254', '#5e1a4f', '#f4757e'), lime=('#cfd952', '#97b94b', '#5a8c54', '#f2f293'))
def clump(g, r, n, cx=0, cy=0, sq=.88, tip=.17):
    """outline of a clump of leaves: n leaf tips around an ellipse"""
    st = 2 * math.pi / n; a0 = g.uniform(0, st); A = [a0 + st * (k + g.uniform(-.2, .2)) for k in range(n)]; A.append(A[0] + 2 * math.pi)
    P = lambda a, f: (cx + r * f * math.cos(a), cy + r * sq * f * math.sin(a)); S = [('M', *P(A[0], .9))]
    for a, b in zip(A, A[1:]): f = 1 + tip * g.uniform(.4, 1.1); S += [('Q', *P(a + (b - a) * .16, f), *P(a + (b - a) * .64, f + .03)), ('Q', *P(a + (b - a) * .9, f * .98), *P(b, .9))]
    return rel(S + ['Z'], 0)
def fleck(x, y, q, v): dx, dy = q * math.cos(v), q * math.sin(v); return f'M{N(x-dx, 0)} {N(y-dy, 0)}q{N(dx+dy*.8, 0)} {N(dy-dx*.8, 0)} {N(2*dx, 0)} {N(2*dy, 0)}q{N(-dx-dy*.8, 0)} {N(-dy+dx*.8, 0)} {N(-2*dx, 0)} {N(-2*dy, 0)}z'
FAR = dict(mauve=('#b283b8', '#9068a8', '#6c5296', '#d6a6c2'), rose=('#cf8aa0', '#ab6c98', '#7f548e', '#edb0b2'), iris=('#8f84c8', '#7069b0', '#57559b', '#b3a8de'), dusk=('#de9a8c', '#bb7590', '#875a8c', '#f8c2a2'))
MID = dict(ember=('#ee9466', '#cd6a69', '#8f4872', '#ffc08c'), berry=('#db7077', '#b04e73', '#77386d', '#f79f93'), honey=('#f0b968', '#d48f60', '#9b636e', '#ffdc96'), plum=('#a95c8a', '#814380', '#5a3272', '#d58aa0'))
def make_clumps(pals, shapes=3):
    for nm, (a, b, c, d) in pals.items():
        for v in range(shapes):
            g = random.Random(f'clump{v}'); o = f'<path fill="{a}" d="{clump(g, 100, 12 + v)}"/><path fill="{b}" d="{clump(g, 80, 11 + v, 19, 20, .86, .2)}"/><path fill="{c}" d="{clump(g, 50, 8 + v, 42, 42, .74, .24)}"/>'
            hi = ''.join(fleck(100 * f * math.cos(w), 88 * f * math.sin(w), g.uniform(8, 12), g.uniform(-.8, .8)) for f, w in [(g.uniform(.25, .72), math.radians(g.uniform(165, 300))) for _ in range(8)])
            lo = ''.join(fleck(36 + 58 * f * math.cos(w), 36 + 44 * f * math.sin(w), g.uniform(7, 11), g.uniform(-.8, .8)) for f, w in [(g.uniform(.3, 1), math.radians(g.uniform(0, 360))) for _ in range(6)])
            s.defs.append(f'<g id="oc-{nm}{v}">{o}<path fill="{d}" d="{hi}"/><path fill="{a}" d="{lo}"/></g>')
CROWN = {'round': [(0, -.82, .17), (-.16, -.70, .17), (.17, -.69, .16), (0, -.62, .19), (-.27, -.53, .16), (.28, -.52, .15), (-.11, -.45, .18), (.13, -.43, .17)],
         'tall': [(0, -.88, .13), (-.09, -.75, .15), (.10, -.73, .14), (-.14, -.58, .16), (.14, -.56, .15), (0, -.49, .17), (-.15, -.40, .14), (.15, -.39, .14)],
         'wide': [(-.05, -.80, .17), (.20, -.74, .16), (-.24, -.68, .17), (.02, -.62, .19), (.36, -.57, .15), (-.38, -.52, .16), (.18, -.48, .18), (-.14, -.47, .19), (.38, -.40, .12), (-.33, -.38, .13)],
         'bush': [(-.30, -.42, .30), (.28, -.44, .30), (0, -.60, .34), (-.42, -.18, .26), (.42, -.18, .26), (0, -.24, .34)]}
def tree(x, y, h, pals, kind='round', seed=0, trunk='#5b3352', shapes=3, lean=0):
    """an autumn tree; x,y = foot of the trunk; pals = colours from the sunny top to the shady bottom"""
    g = random.Random(f'{x:.0f}{y:.0f}{seed}')
    if kind != 'bush':
        w = h * .038; s.path(rel([('M', x - w, y + h * .02), ('Q', x - w * .5, y - h * .2, x - w * .55 + lean * h, y - h * .5), ('L', x + w * .55 + lean * h, y - h * .5), ('Q', x + w * .6, y - h * .2, x + w * 1.2, y + h * .02), 'Z']), trunk)
        s.path(rel([('M', x, y - h * .28), ('L', x - h * .15, y - h * .46), ('M', x, y - h * .24), ('L', x + h * .15, y - h * .44)]), stroke=trunk, sw=round(h * .024, 1))
    o = ''; C = CROWN[kind]
    for i, (a, b, r) in enumerate(C):
        p = pals[min(len(pals) - 1, int(len(pals) * (i + g.uniform(-.8, .8)) / len(C)))] if i else pals[0]; q = h * r * g.uniform(.95, 1.12) / 100
        o += use(f'{p}{g.randrange(shapes)}', x + (a + lean * -b) * h + g.uniform(-.012, .012) * h, y + b * h + g.uniform(-.012, .012) * h, q)
    s.raw(o)
def hemlock(x, y, h, c=('#2b8079', '#1c5f66', '#124450')):
    """a dark evergreen with drooping tiers"""
    s.path(f'M{N(x-h*.025)} {N(y)}V{N(y-h*.4)}h{N(h*.05)}V{N(y)}z', '#4a2b48'); L, M_, D = '', '', ''; g = random.Random(f'{x}{y}{h}'); T = 6
    for k in range(T):
        w = h * (.27 - .036 * k) * g.uniform(.94, 1.06); yb = y - h * (.10 + .142 * k); yt = min(yb - h * .24, y - h * (.32 + .136 * k)); 
        if k == T - 1: yt = y - h
        n = 4; bot = [(x - w + 2 * w * i / n, yb + (h * .028 if i % 2 else 0) + (0 if 0 < i < n else h * .012)) for i in range(n + 1)]
        M_ += rel([('M', x, yt), ('Q', x - w * .28, yb - h * .06, *bot[0])] + [('Q', (a[0] + b[0]) / 2, max(a[1], b[1]) + h * .012, *b) for a, b in zip(bot, bot[1:])] + [('Q', x + w * .28, yb - h * .06, x, yt), 'Z'])
        D += rel([('M', x, yt), ('Q', x + w * .28, yb - h * .06, *bot[-1]), ('Q', x + w * .55, yb + h * .03, x + w * .12, yb - h * .01), ('Q', x + w * .16, yb - h * .08, x, yt), 'Z'])
        L += rel([('M', x - w * .82, yb - h * .008), ('Q', x - w * .32, yb - h * .055, x - w * .06, yt + h * .06), ('Q', x - w * .22, yb - h * .03, x - w * .42, yb - h * .004), 'Z'])
    s.path(M_, c[1]); s.path(D, c[2]); s.path(L, c[0])
def grove(P, r0, r1, step, pals, seed, shapes=2, drop=.35):
    """a row of treetops along a line, back to front"""
    g = random.Random(seed); L = []; x = P[0][0]
    while x < P[-1][0]: r = g.uniform(r0, r1); L.append((through(P, x) + g.uniform(-.2, drop) * r, x, r)); x += r * step * g.uniform(.8, 1.2)
    s.raw(''.join(use(f'{g.choice(pals)}{g.randrange(shapes)}', x, y, r / 100) for y, x, r in sorted(L)))
# sugar maple leaf, the state tree; tip up, stem at 0,0, about 140 high
MAPLE = [(0, 0), (9, -9), (25, -3), (47, -8), (39, -23), (58, -27), (66, -38), (98, -52), (80, -60), (79, -76), (58, -66), (31, -55), (36, -80), (52, -93), (33, -98), (24, -114), (0, -140)]
def leaf_path():
    H = MAPLE; P = H + [(-x, y) for x, y in H[-2:0:-1]]; n = len(P); S = [('M', *P[0])]
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; S.append(('Q', mx * .93, -62 + (my + 62) * .93, *b))
    return rel(S + ['Z'], 0)
def make_leaves():
    d = leaf_path(); vein = 'M0 4V-124M0 -14L38 -10M0 -14L-38 -10M0 -22Q34 -30 84 -52M0 -22Q-34 -30 -84 -52M0 -62L36 -90M0 -62L-36 -90M40 -36L70 -66M-40 -36L-70 -66'
    s.defs.append(f'<path id="oc-leaf-shade" d="{d}" fill="#2a2466" opacity=".34"/>')
    for nm, (a, b, c, d_) in FALL.items():
        s.defs.append(f'<g id="oc-leaf-{nm}"><path d="M0 0Q-3 20 8 38" fill="none" stroke="{c}" stroke-width="7" stroke-linecap="round"/><path fill="{a}" d="{d}"/><path fill="{b}" d="M0 0L9 -9L25 -3L47 -8L39 -23L58 -27L66 -38L98 -52L80 -60L79 -76L58 -66L31 -55L36 -80L52 -93L33 -98L24 -114L0 -140Z"/><path d="{vein}" fill="none" stroke="{d_}" stroke-width="4" stroke-linecap="round"/></g>')
def leaf(x, y, size, nm, rot=0): return use(f'leaf-{nm}', x, y, size / 140, rot)
def flat_leaf(x, y, size, nm, rot=0):
    """a fallen leaf lying on the rock, with its shadow"""
    k = size / 140; return ''.join(f'<use href="#oc-leaf-{i}" transform="translate({N(x + o)} {N(y + o)})scale({N(k, 3)} {N(k * .5, 3)})rotate({N(rot)})"/>' for i, o in (('shade', 5), (nm, 0)))
# ------------------------------------------------------------------ behind the stars, and the evening clouds
# behind the stars: the sound of the chimes, rolling out from the bell tower in wide rings, and the last light over the lake
def ring(r0, r1, op): x, y = TX + 4, TY - 372; return f'<path d="M{x-r1} {y}a{r1} {r1} 0 0 1 {2*r1} 0a{r1} {r1} 0 0 1 {-2*r1} 0zM{x-r0} {y}a{r0} {r0} 0 0 0 {2*r0} 0a{r0} {r0} 0 0 0 {-2*r0} 0z" fill="#8ff0ec" opacity="{op}"/>'
RINGS = ''.join(ring(*a) for a in ((92, 142, .16), (204, 268, .125), (342, 420, .10), (506, 598, .08), (696, 802, .066), (912, 1032, .055), (1154, 1288, .046), (1422, 1570, .04)))
s.defs.append('<radialGradient id="oc-glow" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" gradientTransform="translate(214 1306) scale(640 262)"><stop offset="0" stop-color="#fff6c8"/><stop offset=".16" stop-color="#ffe08f"/><stop offset=".34" stop-color="#ffb163"/><stop offset=".52" stop-color="#ff8268" stop-opacity=".95"/><stop offset=".70" stop-color="#d9628a" stop-opacity=".72"/><stop offset=".86" stop-color="#7d5aa6" stop-opacity=".36"/><stop offset="1" stop-color="#3a5a9a" stop-opacity="0"/></radialGradient>')
s.out.insert(1, f'<g>{RINGS}</g><rect x="-2" y="1040" width="900" height="560" fill="url(#oc-glow)"/>')
def streak(x, y, w, h, col, seed):
    r = random.Random(seed); n = max(3, int(w / 80)); T = [(x - w / 2 + w * k / n, y - h * (.35 + .65 * math.sin(math.pi * k / n)) * r.uniform(.7, 1)) for k in range(1, n)] + [(x + w / 2, y)]; S = [('M', x - w / 2, y)]; px, py = x - w / 2, y
    for a, b in T: S.append(('Q', (px + a) / 2, min(py, b) - h * .22, a, b)); px, py = a, b
    s.path(rel(S + [('Q', x, y + h * .55, x - w / 2, y), 'Z']), col)
for a in ((86, 1176, 300, 16, '#a4578f', 1), (300, 1206, 330, 18, '#d76a86', 2), (40, 1220, 240, 14, '#ee7f7a', 3), (560, 1236, 300, 14, '#8a6aa8', 4), (150, 1250, 420, 16, '#ff9d78', 5), (420, 1266, 300, 12, '#ffb98a', 6), (20, 1280, 260, 10, '#ffd49a', 7), (720, 1262, 260, 10, '#6f86ae', 8)): streak(*a)
# ------------------------------------------------------------------ far away: long flat hills, Cayuga Lake, the town at its south end
def ridge(P, col, base=1700): s.path(curve(P, False) + f'V{base}H{N(P[0][0])}z', col)
ridge([(-20, 1292), (90, 1286), (240, 1292), (400, 1280), (560, 1262), (760, 1270), (980, 1246), (1200, 1258), (1460, 1238), (1720, 1246)], '#5f7fae')
ridge([(300, 1316), (420, 1300), (560, 1284), (720, 1292), (900, 1272), (1100, 1284), (1330, 1262), (1720, 1270)], '#416e97')
def lake():
    s.path('M196 1299H372V1366Q420 1400 470 1470H-5V1352Q90 1344 146 1326T196 1299Z', s.grad('#fff3bd', '#ffcf86', '#f79a76', '#b9739f', '#6b63ad'))
    s.path('M-5 1238Q58 1240 108 1264T206 1298Q160 1328 60 1344L-5 1352Z', '#7b4888'); s.path('M-5 1238Q58 1240 108 1264T206 1298Q140 1284 92 1278T-5 1256Z', '#c96a86'); s.path('M-5 1300Q50 1300 98 1310T146 1326Q100 1338 60 1344L-5 1352Z', '#5b3b7e')
    s.path('M306 1326Q318 1312 338 1309L380 1304V1334Q340 1330 306 1326z', '#54488f'); s.path('M306 1326Q340 1330 380 1334V1338Q336 1335 306 1326z', '#8a5f9c')
    g = random.Random(5); A = B = C = ''
    for k in range(64):
        t = (k / 64) ** 1.2; y = 1306 + 122 * t; m = 262 - 60 * t; w = g.uniform(16, 44) * (.5 + 1.5 * t); q = lens(m + g.uniform(-1, 1) * (26 + 60 * t), y, w, 2 + 4 * t); C += q if k % 3 else ''; x = g.uniform(-10, 330 + 90 * t)
        if abs(x - m) > 60 + 60 * t and x > 200 - 330 * t:
            if k % 2: A += lens(x, y, w, 2 + 3 * t)
            else: B += lens(x, y, w, 2 + 3 * t)
    s.path(A, '#ffd9a8'); s.path(B, '#9a6fae'); s.path(C, '#fff3c4')
def boat(x, y, h, jib, stripe):
    s.path(f'M{N(x-h*.3)} {N(y+h*.12)}h{N(h*.6)}M{N(x-h*.15)} {N(y+h*.2)}h{N(h*.4)}', stroke='#fff6dc', sw=1.8)
    with s.at(x, y, h / 100, -4): s.path('M4 -16V-104Q44 -60 50 -16Z', '#ffffff'); s.path('M27 -16Q34 -54 4 -104Q44 -60 50 -16Z', '#dcd6f6'); s.path('M-3 -18V-92Q-18 -48 -38 -18Z', jib); s.path('M-42 -12H48Q40 8 22 8H-24Q-38 8 -42 -12Z', '#ffffff'); s.path('M-41 -5H45L42 2H-37Z', stripe)
def house(x, y, w, wall, roof):
    s.rect(x - w / 2, y - w * .6, w, w * .66, wall); s.rect(x + w * .2, y - w * .6, w * .3, w * .66, darken(wall, .3)); s.path(poly([(x - w * .62, y - w * .56), (x - w * .32, y - w * 1.04), (x + w * .32, y - w * 1.04), (x + w * .62, y - w * .56)]), roof); s.path(f'M{N(x-w*.34)} {N(y-w*.4)}h{N(w*.18)}v{N(w*.24)}h{N(-w*.18)}zM{N(x-w*.05)} {N(y-w*.4)}h{N(w*.18)}v{N(w*.24)}h{N(-w*.18)}z', '#ffe27a')
def town():
    s.path('M-5 1424Q80 1414 170 1420T330 1428T420 1470V1600H-5Z', '#5a4590')
    grove([(-10, 1430), (120, 1424), (260, 1430), (372, 1442)], 9, 14, 1.3, ['mauve', 'rose', 'iris', 'plum'], 61)
    for a in ((22, 1452, 26, '#ffe6c4', '#c8455f'), (64, 1446, 22, '#ffd0b0', '#4f5fc0'), (150, 1448, 24, '#fff0d8', '#8a4a9a'), (206, 1450, 26, '#ffe0b8', '#c8455f'), (268, 1452, 22, '#ffd0b0', '#4f5fc0')): house(*a)
    s.rect(104, 1430, 15, 26, '#fff4e2'); s.rect(112, 1430, 7, 26, '#cbb0cf'); s.path('M101 1431L111.5 1392L122 1431z', '#6a7fd6'); s.path('M111.5 1392L122 1431H113z', '#43509e'); s.rect(107, 1438, 5, 9, '#ffe27a')
    grove([(-10, 1472), (90, 1466), (180, 1470), (300, 1462)], 11, 17, 1.35, ['dusk', 'plum', 'ember', 'rose'], 62)
    for a in ((52, 1490, 32, '#fff0d8', '#4f5fc0'), (128, 1484, 28, '#ffd9b4', '#c8455f'), (222, 1478, 28, '#fff0d8', '#8a4a9a')): house(*a)
    grove([(-10, 1520), (60, 1512), (150, 1498), (260, 1480)], 14, 20, 1.3, ['ember', 'berry', 'honey', 'plum'], 63)
# ------------------------------------------------------------------ the campus on the hill: clock tower and library in golden sandstone
S0, S1, S2, S3, S4, S5, DARK, LIT = '#fff0c9', '#fbd9a0', '#eab878', '#b87a66', '#94596a', '#6c3f63', '#2a1d5c', '#ffd35c'
R1, R2, R3, R4 = '#a9caf2', '#7ea6e0', '#5a7fc8', '#3d57a0'      # slate roofs
def arch(x, yb, w, h): return f'M{N(x-w/2)} {N(yb)}v{N(-(h-w/2))}a{N(w/2)} {N(w/2)} 0 0 1 {N(w)} 0v{N(h-w/2)}z'
def stones(x0, y0, x1, y1, cols, p, seed, row=8, w0=9, w1=20):
    """odd-coloured blocks in the courses of a stone wall; p = how many of them"""
    r = random.Random(seed); D = ['' for _ in cols]; y = y0
    while y + row <= y1 + 1:
        x = x0 - r.uniform(0, w1)
        while x < x1:
            w = r.uniform(w0, w1); a, b = max(x, x0), min(x + w, x1)
            if r.random() < p and b - a > 4: D[r.randrange(len(cols))] += f'M{N(a)} {N(y+.8)}H{N(b-1)}v{N(row-1.6)}H{N(a)}z'
            x += w
        y += row
    for c, d in zip(cols, D): s.path(d, c)
def chevrons(cid, shape, x0, x1, y0, y1, row, cols, skew=0):
    """the zigzag slates of the tower roof, kept inside a shape"""
    s.defs.append(f'<clipPath id="oc-{cid}"><path d="{shape}"/></clipPath>'); s.path(shape, cols[0]); A = B = ''; k = 0; y = y0; st = 11.5; m = int((x1 - x0) / st) + 2
    z = lambda y: [(x0 + st * i, y + (row * .62 if i % 2 else 0) + skew * i) for i in range(m)]
    while y < y1:
        P = z(y); Q = z(y + row * .5); A += poly(P + Q[::-1]); B += poly(P, 1)[:-1]; y += row; k += 1
    s.raw(f'<g clip-path="url(#oc-{cid})"><path d="{A}" fill="{cols[1]}"/><path d="{B}" fill="none" stroke="{cols[2]}" stroke-width="1.7"/></g>')
def bell(x, y, q): s.path(f'M{N(x-q)} {N(y)}Q{N(x-q*.62)} {N(y-q*.4)} {N(x-q*.56)} {N(y-q*1.2)}Q{N(x)} {N(y-q*2.3)} {N(x+q*.56)} {N(y-q*1.2)}Q{N(x+q*.62)} {N(y-q*.4)} {N(x+q)} {N(y)}z', '#ffc53d'); s.path(f'M{N(x+q*.1)} {N(y-q*1.72)}Q{N(x+q*.5)} {N(y-q*1.6)} {N(x+q*.56)} {N(y-q*1.2)}Q{N(x+q*.62)} {N(y-q*.4)} {N(x+q)} {N(y)}h{N(-q*.7)}z', '#d98629'); s.circle(x + q * .1, y + q * .15, q * .2, '#a85c24')
def clocktower(x, y):
    with s.at(x, y):
        t = lambda v: -v / 412
        L, C, E = (lambda v: -50 + 5 * t(v)), (lambda v: 31 - 3 * t(v)), (lambda v: 67 - 6 * t(v)); T = -412; m = -8.5
        s.path(poly([(L(0), 4), (L(T), T), (E(T), T), (E(0), 4)]), S3); s.path(poly([(L(0), 4), (L(T), T), (C(T), T), (C(0), 4)]), S1)
        s.path(poly([(L(0) + 47, 4), (L(T) + 43, T), (C(T), T), (C(0), 4)]), mix(S1, S2, .42))                       # softer light toward the corner
        stones(-44, -264, 25, 0, [S0, S2, '#dda06a', '#f6c98b'], .34, 3); stones(-43, -328, 25, -264, [S0, S2, '#dda06a'], .22, 5); stones(33, -330, 60, 0, ['#cf9576', S4, '#a86a66'], .36, 7, 8, 6, 13); stones(31, -408, 59, -340, ['#cf9576', S4], .3, 8, 8, 5, 12)
        s.path(poly([(L(0), 4), (L(T), T), (L(T) + 4.5, T), (L(0) + 4.5, 4)]), '#fff7dc'); s.path(poly([(C(0) - 1, 4), (C(T) - 1, T), (C(T) + 2.2, T), (C(0) + 2.2, 4)]), '#d9a27e')
        # slit windows up the stairs, three together half way
        s.rect(m - 17, -152, 34, 30, S1)
        for v in (-252, -216, -180, -104, -68): s.rect(m - 2.5, v, 5, 18, DARK)
        for a in (-10.5, 0, 10.5): s.rect(m + a - 2.4, -148, 4.8, 21, DARK)
        s.rect(m - 16, -125, 32, 3.4, S0)
        for v in (-250, -214, -178, -142, -106): s.rect(46, v, 3.8, 18, '#3a2358')
        # belfry: three tall round arches on each side, slim columns, golden bells
        O = (m - 22, m, m + 22); s.path(''.join(arch(a, -338, 25, 71) for a in O), S0); s.path(''.join(arch(a, -338, 17.6, 66) for a in O), DARK); s.path(''.join(f'M{a-8.8} -338v-14h17.6v14z' for a in O), '#59357c')
        for a, b, q in zip(O * 2, (-356, -352, -356, -379, -377, -379), (7, 8, 7, 4.8, 5.2, 4.8)): bell(a, b, q); s.path(f'M{a} {N(b-q*1.7)}V-399', stroke='#7c5a9a', sw=1.6)
        for a in (m - 11, m + 11): s.rect(a - 2.1, -382, 4.2, 44, S0); s.rect(a + .5, -382, 1.7, 44, S2); s.rect(a - 4, -385, 8, 4, S0); s.rect(a - 4, -341, 8, 4, S0)
        Q = (36.5, 45.4, 54.3); s.path(''.join(arch(a, -338, 9.4, 69) for a in Q), '#d9a27e'); s.path(''.join(arch(a, -338, 6.2, 65) for a in Q), '#22154c')
        for a in Q: bell(a, -355, 3)
        s.rect(-47, -339, 75.4, 6, S0); s.rect(-47, -333, 75.4, 3, S3); s.path(''.join(f'M{a} -330h4.6v5h-4.6z' for a in range(-43, 25, 9)), S2); s.rect(28.4, -339, 34, 6, '#d9a27e'); s.rect(28.4, -333, 34, 3, S5)
        # the clock says ten past six: time for the evening concert
        cx, cy, q = m, -296, 23
        s.circle(cx + 1.5, cy + 2.5, q + 3.4, S3); s.circle(cx, cy, q + 3.4, S0); s.circle(cx, cy, q, '#3a2f7d'); s.circle(cx, cy, q - 2.6, '#fffef4'); s.path(f'M{N(cx+q-2.6)} {cy}a{q-2.6} {q-2.6} 0 0 1 {-2*(q-2.6)} 0a{q+4} {q+4} 0 0 0 {2*(q-2.6)} 0z', '#dfe6fb')
        s.path(''.join(f'M{N(cx+math.sin(a)*q*.68)} {N(cy-math.cos(a)*q*.68)}L{N(cx+math.sin(a)*q*.86)} {N(cy-math.cos(a)*q*.86)}' for a in [math.pi * k / 6 for k in range(12)]), stroke='#3a2f7d', sw=2.6, cap='butt')
        s.circle(cx, cy, q * .5, 'none', stroke='#a9b6e6', sw=1.6); s.path(f'M{cx} {cy}L{cx+1.2} {cy+11.5}', stroke='#2a1d5c', sw=4.2); s.path(f'M{cx} {cy}L{cx+15} {cy-9}', stroke='#2a1d5c', sw=3); s.circle(cx, cy, 2.6, '#ff5a4e')
        s.ellipse(45.4, cy, 9.4, q + 2.4, '#d9a27e'); s.ellipse(45.4, cy, 7.6, q - 1, '#3a2f7d'); s.ellipse(45.4, cy, 6, q - 3.6, '#d7daf6'); s.path(f'M45.4 {cy}v10.5M45.4 {cy}l4.4 -7.4', stroke='#2a1d5c', sw=2.4)
        # cornice with dentils
        s.rect(-48, -421, 77, 10, S0); s.rect(28.4, -421, 36, 10, '#d9a27e'); s.path(''.join(f'M{a} -411h4.4v5h-4.4z' for a in range(-44, 26, 8)), S0); s.path(''.join(f'M{a} -411h3.6v5h-3.6z' for a in range(32, 60, 7)), '#d9a27e')
        # steep roof of zigzag slates
        F = 'M-55 -419Q-41 -432 -33 -452L3 -543L7 -543L33 -419z'; G = 'M33 -419L7 -543L10.5 -543L51 -452Q58 -432 70 -419z'
        chevrons('roof1', F, -58, 40, -560, -414, 12, (R2, '#92b8ea', '#c3dcf8')); chevrons('roof2', G, 0, 80, -560, -414, 12, (R4, '#4a66b2', '#7390d6'), .4)
        s.path('M-57 -417H33', stroke='#dcebff', sw=5); s.path('M34 -417H72', stroke='#6b87cc', sw=5); s.path('M33 -419L7 -543', stroke='#c3dcf8', sw=2.6); s.path('M-55 -419Q-41 -432 -33 -452L3 -543', stroke='#dcebff', sw=2.6); s.path('M2.4 -541L5.4 -553H7.8L11 -541z', '#dcebff')
        # the pumpkin that once turned up on the very tip
        s.ellipse(6.6, -554.5, 13, 10.5, '#ff8b2b'); s.path('M6.6 -565Q19.6 -565 19.6 -554.5T6.6 -544Q14.6 -548 14.6 -555T6.6 -565z', '#d95a1f'); s.path('M-.4 -562.6Q-5 -555 -.4 -546.4M6.6 -564.5V-544.6', stroke='#d95a1f', sw=1.7); s.path('M-3.8 -560Q-5.8 -556 -4.8 -552', stroke='#ffc878', sw=2.4); s.path('M6.6 -564Q6.6 -567 10.1 -567.6', stroke='#4d9a4a', sw=3.4)
def library(x, y):
    """Uris Library: big slate roofs, a pointed gable, the flat stack wing with its slit windows"""
    with s.at(x, y):
        for a, h in ((112, 206), (146, 200)): s.rect(a - 9, -h, 18, 60, S3); s.rect(a + 1, -h, 8, 60, S4); s.rect(a - 11, -h, 22, 6, S2)
        # long hall
        s.path('M60 -106L78 -168H246L262 -106z', R2); s.path(''.join(f'M{N(60+18*(1-k/6)+0)} {N(-168+62*k/6)}H{N(262-16*(1-k/6))}' for k in range(1, 6)), stroke=R3, sw=1.8); s.path('M78 -168H246', stroke='#dcebff', sw=4)
        r = random.Random(4); s.path(''.join(f'M{N(r.uniform(74, 176))} {N(-166+62*r.randrange(6)/6)}h{N(r.uniform(8, 16))}v7h-10z' for _ in range(13)), R1)
        s.rect(64, -106, 118, 106, S2); stones(66, -104, 180, 0, [S1, '#dda06a', S0], .34, 11); s.rect(62, -110, 122, 6, S0); s.rect(62, -104, 122, 3, S3)
        s.path(''.join(arch(a, -46, 24, 50) for a in (94, 125, 156)), S0); s.path(''.join(arch(a, -46, 18, 46) for a in (94, 125, 156)), LIT); s.path(''.join(f'M{a} -46v-46M{a-9} -66h18' for a in (94, 125, 156)), stroke=S3, sw=2); s.path(''.join(f'M{a-7} -34h14v18h-14z' for a in (94, 125, 156)), DARK); s.rect(64, -44, 118, 3.5, S0)
        # gable
        s.path('M290 -112L304 -120V0H290z', S4); s.path('M234 -196L250 -192L310 -119L294 -112z', R4)
        s.path('M176 0V-118L234 -192L292 -118V0z', S1); s.path('M234 -192L292 -118V0H262V-120z', mix(S1, S2, .7)); stones(180, -104, 290, 0, [S0, S2, '#dda06a', '#f6c98b'], .34, 13)
        s.path('M171 -113L234 -194L297 -113', stroke=S0, sw=6.5); s.rect(228, -203, 12, 10, S0)
        s.path(''.join(arch(a, -120, 13, 27) for a in (214, 234, 254)), S0); s.path(''.join(arch(a, -120, 8.6, 24) for a in (214, 234, 254)), '#ffb53f'); s.rect(178, -112, 114, 5, S0); s.rect(178, -107, 114, 3, S3); s.path(''.join(f'M{a} -104h4.4v5h-4.4z' for a in range(182, 288, 9)), S2)
        s.path(arch(234, -34, 40, 62), S0); s.path(arch(234, -34, 32, 57), LIT); s.path('M234 -34v-57M218 -58h32M226 -34v-40M242 -34v-40', stroke=S3, sw=2.2); s.path(arch(198, -36, 13, 46) + arch(270, -36, 13, 46), S0); s.path(arch(198, -36, 8.6, 43), DARK); s.path(arch(270, -36, 8.6, 43), LIT); s.rect(180, -33, 108, 4, S0); s.path('M190 -24h12v14h-12zM266 -24h12v14h-12z', LIT); s.path('M224 0v-18a10 10 0 0 1 20 0v18z', DARK)
# ==== PLACE
PEOPLE = [('#ff5a4e', SKIN[0], '#2a1420', '#ffc93c'), ('#ffd23f', SKIN[1], '#8a3b22', '#8f7bff'), ('#ffffff', SKIN[2], '#1d1238', '#ff5a4e'), ('#8f7bff', SKIN[3], '#120b28', '#5ff0d0'), ('#35c9b0', SKIN[4], '#4a2415', '#ff8b3d'), ('#ff8bb5', SKIN[1], '#d08a35', '#3a66d8')]
for i, (coat, skin, hair, pack) in enumerate(PEOPLE):      # tiny walkers, 100 units high, going right
    s.defs.append(f'<g id="oc-p{i}"><path d="M-9 -46L-19 -3H-6L2 -32L11 -3H24L13 -46z" fill="#2b2459"/><path d="M-16 -44Q-18 -73 1 -75Q18 -73 16 -44Q0 -38 -16 -44z" fill="{coat}"/><path d="M-12 -72h-9q-9 2 -9 12v12q0 6 7 6h11z" fill="{pack}"/><path d="M6 -66Q14 -52 26 -50" stroke="{darken(coat, .2)}" stroke-width="8" stroke-linecap="round" fill="none"/><circle cx="3" cy="-88" r="13" fill="{skin}"/><path d="M-10 -84Q-13 -104 4 -103Q17 -101 16 -92Q6 -97 0 -90Q-3 -80 -10 -84z" fill="{hair}"/></g>')
def folk(L): s.raw(''.join(use(f'p{i}', x, y, h / 100, 0, fl) for x, y, h, i, fl in L))
make_clumps(FALL); make_clumps(FAR, 2); make_clumps(MID, 2); make_leaves()
# ------------------------------------------------------------------ the wooded valley behind the bridge
def valley():
    grove([(330, 1314), (366, 1308), (470, 1306), (620, 1296), (800, 1304), (960, 1318), (1120, 1300), (1300, 1284), (1720, 1276)], 13, 19, 1.15, ['mauve', 'iris', 'iris', 'rose'], 1)
    s.path('M364 1326L620 1306L960 1330L1140 1312L1400 1290L1720 1286V1600H364z', '#5d559a')
    grove([(430, 1352), (640, 1328), (800, 1340), (920, 1364), (985, 1384), (1060, 1362), (1180, 1334), (1720, 1300)], 18, 26, 1.1, ['rose', 'dusk', 'mauve', 'dusk'], 2)
    s.path('M480 1380L880 1398L985 1430L1090 1398L1330 1370L1720 1350V1640H480z', '#4b3f80')
    grove([(470, 1400), (640, 1388), (780, 1392), (890, 1412), (944, 1444)], 24, 33, 1.0, ['ember', 'berry', 'honey', 'plum'], 3); grove([(1030, 1444), (1080, 1412), (1180, 1386), (1340, 1366)], 24, 33, 1.0, ['ember', 'berry', 'honey', 'plum'], 4)
def upper_creek():
    """the creek above the falls, coming out of the woods over a small far-off fall"""
    s.path('M764 1440H1240V1560H764z', '#3f3676'); s.path('M962 1476Q985 1470 1010 1476L1014 1506H958z', '#dff6fb'); s.path('M970 1476v28M980 1474v31M991 1474v31M1001 1475v30', stroke='#8fd4e6', sw=3)
    s.path('M956 1504H1016Q1070 1522 1130 1556H854Q910 1524 956 1504z', '#79c9de'); s.path(lens(986, 1507, 78, 9), '#ffffff'); s.path(lens(960, 1524, 60, 5) + lens(1030, 1530, 70, 6) + lens(990, 1541, 110, 6) + lens(930, 1547, 60, 5), '#d5f3f9'); s.path(lens(1000, 1518, 40, 4) + lens(1070, 1546, 60, 5), '#4fa9c9')
    s.path('M764 1448Q870 1460 960 1476L956 1506Q900 1524 858 1556H764z', '#4a3f82'); s.path('M1240 1446Q1120 1458 1012 1476L1016 1504Q1070 1520 1126 1556H1240z', '#4a3f82')
    grove([(772, 1466), (860, 1474), (948, 1490)], 15, 21, 1.0, ['ember', 'honey', 'berry'], 5); grove([(1026, 1490), (1100, 1476), (1230, 1462)], 15, 21, 1.0, ['honey', 'ember', 'berry'], 6)
    grove([(768, 1504), (830, 1512), (884, 1530)], 17, 24, .95, ['berry', 'ember', 'plum'], 7); grove([(1088, 1526), (1140, 1512), (1230, 1500)], 17, 24, .95, ['ember', 'berry', 'honey'], 8)
# the hill: a wide grassy slope below the tower
TOP = [(-10, 1552), (70, 1530), (180, 1500), (290, 1476), (372, 1467), (620, 1467), (790, 1470)]; RIM = [(-10, 1632), (150, 1610), (320, 1586), (520, 1556), (690, 1528), (790, 1510)]
def between(t): return [(x, through(TOP, x) + (through(RIM, x) - through(TOP, x)) * t) for x in range(-10, 791, 80)]
def turf():
    # lawn, mown in long curves
    s.path(curve(between(0), False) + f'L790 {N(through(RIM, 790))}' + 'L' + curve(between(1)[::-1], False)[1:] + 'z', '#a6cf52')
    for a, b, c in ((0, .13, '#d9e063'), (.30, .47, '#8fc24f'), (.64, .80, '#7db54e'), (.92, 1, '#5b9a50')): s.path(poly(between(a) + between(b)[::-1]), c)
# ------------------------------------------------------------------ the gorge: walls of flat stone layers, stepped by the creek
def cliff(xF, xN, top, base, tones, seed, benches=(.15, .27), rows=(.028, .055), step=0, folds=(.05, .15), caps=None, joint=None, bias=.5, rough=9):
    """a rock wall from the falls (xF) to the page edge (xN); top and base give its height along the way (0..1). It is built of a few benches, each with its own slanting folds and a broken top edge"""
    g = random.Random(seed); D = {}; sg = 1 if xN > xF else -1; cap = crack = dark = ''
    Y = lambda t, q: through(top, q) + (through(base, q) - through(top, q)) * t; B = [0]
    while B[-1] < .90: B.append(B[-1] + g.uniform(*benches))
    B[-1] = 1
    def put(c, P): D.setdefault(c, []).append(poly(P))
    for b, (t0, t1) in enumerate(zip(B, B[1:])):
        back = lambda q: xF + (xN - xF) * q - sg * step * b * (1 - q) ** 2
        F = [(0, 0, g.choice('MD'))]                                       # folds: each part of the wall faces the light (L), us (M) or away (D)
        while F[-1][0] < 1: k = F[-1][2]; q = F[-1][0] + g.uniform(*folds) * (.5 if k == 'D' else 1); F.append((q, q + g.uniform(-.028, .028), {'L': 'D' if g.random() < .7 else 'M', 'M': 'L' if g.random() < bias else 'D', 'D': 'L' if g.random() < bias + .15 else 'M'}[k]))
        T = [t0]
        while T[-1] < t1 - .012: T.append(min(t1, T[-1] + g.uniform(*rows)))
        T[-1] = t1; n = len(T) - 1; pt = {}
        for j, ((q0, r0, k), (q1, r1, _)) in enumerate(zip(F, F[1:])):
            q1, r1 = min(q1, 1), (1 if q1 >= 1 else r1); lift = g.uniform(-rough, rough * .4) if b else 0
            for i, (a, c) in enumerate(zip(T, T[1:])):
                w = i / max(1, n - 1); u0, u1 = q0 + (r0 - q0) * w, q1 + (r1 - q1) * w; e0 = pt.setdefault((i, j), g.uniform(-4, 4) if j else g.uniform(-8, 6)); e1 = pt.setdefault((i, j + 1), g.uniform(-4, 4) if u1 < 1 else 0)
                x0, x1 = back(u0) + sg * e0, back(u1) + sg * e1; up = lift if i == 0 else 0; c_ = tones[k][min(2, int(abs(g.gauss(0, 1.0))))]
                put(c_, [(x0, Y(a, u0) - .5 + up), (x1, Y(a, u1) - .5 + up), (x1, Y(c, u1) + .5), (x0, Y(c, u0) + .5)])
                if i == 0: h = g.uniform(4, 7.5); cap += poly([(x0 - sg * 2, Y(a, u0) + up - 1), (x1 + sg, Y(a, u1) + up - 1), (x1 + sg, Y(a, u1) + up + h), (x0 - sg * 2, Y(a, u0) + up + h * g.uniform(.7, 1.2))])
                if i == n - 1 and b < len(B) - 2: dark += poly([(x0, Y(c, u0) - 9), (x1, Y(c, u1) - 7), (x1, Y(c, u1) + 8), (x0, Y(c, u0) + 8)])
                if i and g.random() < .42 and k != 'D': qa = g.uniform(u0, max(u0, u1 - .03)); qb = min(u1, qa + g.uniform(.02, .06)); crack += f'M{N(back(qa))} {N(Y(a, qa))}L{N(back(qb))} {N(Y(a, qb))}' + (f'V{N(Y(a, qb)+(Y(c, qb)-Y(a, qb))*.8)}' if g.random() < .5 else '')
        if b < len(B) - 2:                                                # shadow under the ledge, drawn before the next bench
            for c, d in D.items(): s.path(''.join(d), c)
            s.path(dark, joint); s.path(crack, stroke=joint, sw=1.9, cap='butt'); s.path(cap, caps); D = {}; dark = crack = cap = ''
    for c, d in D.items(): s.path(''.join(d), c)
    s.path(crack, stroke=joint, sw=1.9, cap='butt'); s.path(cap, caps)
def left_wall():
    return cliff(772, -12, [(0, 1502), (.12, 1520), (.4, 1556), (.6, 1584), (.8, 1609), (1, 1632)], [(0, 1852), (1, 1900)],
          dict(L=['#3f7f97', '#3a7891', '#46889e'], M=['#2f6582', '#2c5f7c', '#336b87'], D=['#1f4565', '#1c405f', '#23496a']), 5, caps='#74bcc0', joint='#1b4260', bias=.45)
def right_wall():
    return cliff(1222, 1712, [(0, 1462), (.12, 1450), (.35, 1420), (.7, 1384), (1, 1352)], [(0, 1852), (1, 1936)],
          dict(L=['#a097de', '#9990d9', '#a89fe4'], M=['#7773c0', '#706cb9', '#7e7ac6'], D=['#4a4994', '#45448d', '#504f9b']), 27, caps='#d9d0fb', joint='#53509f', bias=.55)
def back_wall():
    return cliff(1240, 758, [(0, 1524), (.2, 1550), (.8, 1550), (1, 1524)], [(0, 1850), (1, 1850)],
          dict(L=['#575aa2', '#52559c', '#5d61a8'], M=['#44478b', '#404386', '#494d92'], D=['#30336f', '#2d306b', '#353976']), 31, rows=(.05, .09), caps='#8286ca', joint='#292c62', rough=5)
# the falls: three broad drops, each a curtain of strands with foam at its foot
def foam(x0, x1, y, r0, r1, col, seed, lift=.5, low=.35):
    """a bank of foam along a line: bumps above, smaller bumps below"""
    g = random.Random(seed); S = []; x = x0; top = [(x0, y)]
    while x < x1 - 2: w = min(g.uniform(r0, r1) * (1.1 - .55 * abs(2 * (x - x0) / (x1 - x0) - 1)), x1 - x); x += w; top.append((x, y - g.uniform(-.1, lift) * w if x < x1 - 2 else y))
    d = f'M{N(x0)} {N(y)}'; px, py = top[0]
    for a, b in top[1:]: q = math.hypot(a - px, b - py) * .56; d += f'a{N(q)} {N(q)} 0 0 1 {N(a-px)} {N(b-py)}'; px, py = a, b
    while px > x0 + 2: w = min(g.uniform(r0, r1) * .9, px - x0); nx = px - w; ny = y + (g.uniform(0, low) * w if nx > x0 + 2 else 0); q = w * .62; d += f'a{N(q)} {N(q)} 0 0 1 {N(nx-px)} {N(ny-py)}'; px, py = nx, ny
    return s.path(d + 'z', col)
def curtain(yt, yb, a0, a1, b0, b1, seed, warm=0, bow=6):
    """one drop of the falls, from the lip (a0..a1 at yt) to its foot (b0..b1 at yb)"""
    g = random.Random(seed); n = int((b1 - b0) / 13); H = yb - yt
    X = lambda u, v: a0 + (a1 - a0) * u + ((b0 - a0) + ((b1 - a1) - (b0 - a0)) * u) * v ** .8; Yy = lambda u, v: yt - bow * math.sin(math.pi * u) * .5 + H * v
    s.path(rel([('M', X(0, 0), Yy(0, 0))] + [('L', X(0, v), Yy(0, v)) for v in (.25, .5, .75, 1)] + [('L', X(1, v), Yy(1, v)) for v in (1, .75, .5, .25, 0)] + [('Q', (a0 + a1) / 2, yt - bow, a0, yt), 'Z']), '#9adcea')
    def strand(u, w, v0, v1):
        l, r_ = (lambda v: X(u, v) - w * (.42 + .16 * v)), (lambda v: X(u, v) + w * (.42 + .16 * v)); m = (v0 + v1) / 2; e = min(w * .7 / H, .16)
        return rel([('M', l(v0), Yy(u, v0) + (w * .3 if v0 > .03 else 0))] + ([('Q', X(u, v0), Yy(u, v0) - w * .5, r_(v0), Yy(u, v0) + w * .3)] if v0 > .03 else [('L', r_(v0), Yy(u, v0))]) + [('Q', r_(m) + 1, Yy(u, m), r_(v1), Yy(u, v1 - e)), ('Q', X(u, v1), Yy(u, v1 + e), l(v1), Yy(u, v1 - e)), ('Q', l(m) - 1, Yy(u, m), l(v0), Yy(u, v0) + (w * .3 if v0 > .03 else 0)), 'Z'])
    U = lambda k, m: (k + g.uniform(.12, .88)) / m
    rows = lambda m, w0, w1, top, c0, c1, e0, e1: ''.join(strand(U(k, m), g.uniform(w0, w1), 0 if g.random() < top else g.uniform(c0, c1), g.uniform(e0, e1)) for k in range(m))
    s.path(rows(n, 4, 9, 0, .05, .35, .6, .98), '#5fbcd6'); s.path(rows(n, 9, 21, .7, .1, .4, .6, 1), '#cdf0f7'); s.path(rows(int(n * 1.1), 7, 21, .78, .15, .5, .45, 1), '#ffffff'); s.path(rows(int(n * .7), 2, 3.6, 0, .1, .5, .6, .95), '#7fcde1')
    x = a0; d = ''                                                       # the bright bend where the water tips over the edge, in a few rounded pieces
    while x < a1 - 8:
        w = min(g.uniform(34, 92), a1 - x); y0, y1 = (yt - bow * math.sin(math.pi * (v - a0) / (a1 - a0)) * .5 for v in (x, x + w)); d += rel([('M', x, y0 + 1), ('Q', x + w / 2, min(y0, y1) - 7, x + w, y1 + 1), ('Q', x + w - 2, y1 + 8, x + w - 9, y1 + 8), ('Q', x + w / 2, max(y0, y1) + 3, x + 7, y0 + 8), ('Q', x + 1, y0 + 8, x, y0 + 1), 'Z']); x += w
    s.path(d, '#fff3e2' if warm else '#ffffff')
def trickle(x, y, w, h):
    """one thin thread of water, round at the foot"""
    return f'M{N(x-w/2)} {N(y)}q{N(w/2)} {N(-w*.4)} {N(w)} 0l{N(w*.12)} {N(h)}q{N(-w*.62)} {N(w*.95)} {N(-w*1.24)} 0z'
def ledge(x0, x1, y, h, seed=1):
    """a shelf of rock that parts two drops, with some water running over it"""
    g = random.Random(seed); m = int((x1 - x0) / 13) + 2; low = [(x1 + (x0 - x1) * i / m, y + h * g.uniform(.35, 1.2)) for i in range(m + 1)]; st = [(low[0][0] + 3, y)]
    for (a, b), (c, d) in zip(low, low[1:]): st += [(a, b), (c, b)]
    s.path(poly([(x0 - 2, y)] + st), '#3c3f84'); s.path(poly([(x0 - 2, y), (x1 + 3, y), (x1 + 1, y + h * .4), (x0 + 2, y + h * .4)]), '#5a5da6'); s.path(poly([(x0 - 4, y - 4), (x0 + (x1 - x0) * .6, y - 6), (x1 + 5, y - 3), (x1 + 4, y + 2), (x0 - 3, y + 2)]), '#9a9cd8')
    s.path(''.join(trickle(g.uniform(x0 + 3, x1 - 3), y - 6, g.uniform(4, 9), h + g.uniform(4, 18)) for _ in range(max(1, int((x1 - x0) / 20)))), '#f4fdff')
def outcrop():
    """the dark rock that splits the falls: a rough pile of thick shale blocks"""
    g = random.Random(14)
    for x, y, w, h in ((872, 1622, 74, 22), (884, 1642, 54, 30), (858, 1670, 90, 20), (872, 1688, 66, 36), (842, 1722, 78, 26), (916, 1720, 34, 44), (852, 1746, 70, 38), (826, 1782, 74, 24), (896, 1764, 52, 40), (838, 1804, 104, 50)):
        m = x + w * g.uniform(.38, .64); d = g.uniform(-3, 4)
        s.path(poly([(x, y), (m + 1, y), (m + 1, y + h + 2), (x + d, y + h + 2)]), g.choice(['#5659a7', '#4d509c', '#5c5fae'])); s.path(poly([(m, y), (x + w, y), (x + w - d, y + h + 2), (m, y + h + 2)]), g.choice(['#35387e', '#2f3273', '#3c3f88']))
        s.path(poly([(x - 4, y - 3), (x + w * g.uniform(.5, .8), y - 4), (x + w + 3, y - 1.5), (x + w + 2, y + 2.6), (x - 3, y + 2.6)]), '#9598da')
        if h > 28: c = x + w * g.uniform(.12, .3); s.path(f'M{N(c)} {N(y+h*.5)}h{N(w*.26)}v{N(h*.3)}', stroke='#30336f', sw=1.9, cap='butt')
def falls():
    """like Ithaca Falls: a wide veil over staggered steps, parted by a dark outcrop"""
    outcrop()
    # lowest steps, spreading out into the pool
    curtain(1756, 1850, 798, 872, 764, 854, 5); curtain(1744, 1850, 1046, 1172, 1056, 1214, 51); curtain(1728, 1850, 928, 1066, 918, 1074, 52)
    for a in ((770, 820, 1766, 18, 1), (1150, 1206, 1760, 20, 2), (966, 1030, 1786, 13, 3), (1096, 1130, 1800, 12, 5)): ledge(*a)
    # middle steps
    curtain(1608, 1758, 832, 904, 800, 878, 7); curtain(1614, 1748, 1040, 1150, 1046, 1172, 71); curtain(1638, 1732, 924, 1060, 922, 1066, 72)
    foam(790, 884, 1765, 12, 26, '#cdeff7', 1); foam(1040, 1184, 1754, 14, 30, '#cdeff7', 2); foam(912, 1064, 1738, 13, 27, '#cdeff7', 21); foam(796, 880, 1760, 10, 22, '#ffffff', 3); foam(1048, 1176, 1748, 12, 26, '#ffffff', 4); foam(918, 1056, 1733, 11, 23, '#ffffff', 41)
    for a in ((796, 842, 1622, 18, 6), (1112, 1184, 1622, 20, 7), (968, 1034, 1686, 13, 8), (1070, 1100, 1688, 10, 10)): ledge(*a)
    # threads of water over the outcrop
    s.path(''.join(trickle(*a) for a in ((902, 1640, 5, 46), (916, 1668, 7, 50), (890, 1686, 4, 32), (900, 1720, 6, 58), (874, 1744, 5, 36), (912, 1762, 5, 66), (884, 1780, 7, 58), (862, 1802, 5, 40), (900, 1806, 4, 36))), '#f4fdff'); s.path(''.join(trickle(*a) for a in ((909, 1690, 3.4, 26), (893, 1746, 3.4, 30), (872, 1786, 3.6, 30), (906, 1800, 3.4, 40))), '#9fdcea')
    # top step, in the last warm light
    curtain(1550, 1642, 966, 1128, 922, 1144, 91, 1, 6); curtain(1552, 1614, 858, 982, 842, 950, 9, 1, 6)
    foam(836, 930, 1618, 10, 22, '#cdeff7', 5); foam(918, 1060, 1644, 11, 24, '#cdeff7', 6); foam(1056, 1150, 1626, 10, 22, '#cdeff7', 61); foam(842, 926, 1613, 9, 19, '#ffffff', 7); foam(924, 1052, 1639, 10, 20, '#ffffff', 8); foam(1062, 1144, 1621, 9, 19, '#ffffff', 81)
def bridge():
    """the slim suspension footbridge, high above the creek"""
    x0, x1, y0, y1 = 750, 1300, 1473, 1452; deck = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0) - 10 * math.sin(math.pi * (x - x0) / (x1 - x0)); a, b = 784, 1264; ta, tb = deck(a) - 98, deck(b) - 98
    cable = lambda x: (lambda v: (ta * (1 - v) + tb * v) + (deck(x) - 22 - (ta * (1 - v) + tb * v)) * (1 - (2 * v - 1) ** 2))((x - a) / (b - a))
    P = [(x, deck(x)) for x in range(x0, x1 + 1, 14)]; C = [(x, cable(x)) for x in [a + (b - a) * i / 20 for i in range(21)]]; up = '#ffe6bd'; lo = '#d98f78'
    s.path(''.join(f'M{N(x)} {N(cable(x))}V{N(deck(x))}' for x in [a + (b - a) * i / 30 for i in range(1, 30)]), stroke='#f4c9a0', sw=1.7)
    for x, y in ((a, ta), (b, tb)):
        for dx in (-9, 7): s.path(poly([(x + dx - 2, y), (x + dx + 3, y), (x + dx * 1.7 + 5, deck(x) + 26), (x + dx * 1.7 - 3, deck(x) + 26)]), up if dx < 0 else lo)
        s.rect(x - 13, y - 3, 25, 7, up); s.rect(x - 11, y + 34, 22, 4, lo); s.rect(x - 13, y + 64, 26, 4, lo)
    s.path(curve(C, False), stroke=up, sw=4); s.path(f'M{a} {N(ta)}L{x0-34} {y0+4}M{b} {N(tb)}L{x1+40} {y1-8}', stroke=up, sw=3.4)
    s.path(curve([(x, y + 3.5) for x, y in P], False), stroke=lo, sw=8); s.path(curve(P, False), stroke=up, sw=5); s.path(curve([(x, y - 15) for x, y in P], False), stroke=up, sw=2.4); s.path(''.join(f'M{N(x)} {N(y)}v-15' for x, y in P), stroke=up, sw=1.6)
    folk([(x, deck(x) + 1, h, i, fl) for x, h, i, fl in ((862, 26, 0, False), (886, 24, 1, False), (962, 26, 4, True), (1052, 25, 2, False), (1070, 24, 5, False), (1168, 26, 3, True))])
def pool():
    """the plunge pool, a low stone step across the creek, and the stream below it"""
    s.rect(-2, 1836, 1704, 366, s.grad('#3fb3c6', '#2597b4', '#1c7d9f', '#17658a', '#175a82'))
    g = random.Random(4); A = B = C = D = ''
    for k in range(120):
        y = 1862 + 128 * g.random() ** 1.1; x = g.uniform(-40, 1300); w = g.uniform(40, 150) * (.5 + (y - 1850) / 180); h = 2.2 + (y - 1850) * .03; q = lens(x, y, w, h * 2); v = g.random()
        if 780 < x < 1230 and v < .5: A += q
        elif x < 520 and v < .4: C += q
        elif v < .6: B += q
        else: D += q
    for k in range(16): q = lens(g.uniform(1560, 1720), 1866 + k * 5.4, g.uniform(40, 120), g.uniform(5, 9)); B, D = (B + q, D) if k % 2 else (B, D + q)
    s.path(D, '#156287'); s.path(B, '#5cc4d4'); s.path(C, '#ffb27d'); s.path(A, '#c9f1f7')
def splash():
    """foam and drifting mist where the falls meet the pool"""
    foam(736, 1250, 1870, 26, 54, '#8fd9e8', 11, .5, .5); foam(752, 1232, 1860, 22, 48, '#cdf0f8', 12, .55, .3); foam(774, 1212, 1851, 18, 38, '#ffffff', 13, .6, .3)
    g = random.Random(12); s.path(''.join(lens(980 + g.uniform(-1, 1) * (250 + k * 9), 1890 + k * 3.1, g.uniform(70, 230) * (1 - k / 40), g.uniform(7, 13)) for k in range(17)), '#d9f6fa')
# ------------------------------------------------------------------ life on both rims
RR = [(1222, 1462), (1281, 1450), (1393, 1420), (1565, 1384), (1712, 1352)]
def rim_back():
    for x, h in ((1300, 176), (1342, 236), (1476, 268), (1624, 300)): hemlock(x, through(RR, x) + 8, h)
    for x, h, p, k in ((1408, 214, ['amber', 'orange', 'coral'], 'tall'), (1548, 250, ['coral', 'scarlet', 'crimson'], 'round'), (1694, 290, ['gold', 'amber', 'orange'], 'round')): tree(x, through(RR, x) + 6, h, p, k)
def rim_front():
    for x, h, p, k in ((1288, 118, ['gold', 'amber'], 'round'), (1358, 160, ['scarlet', 'crimson'], 'round'), (1446, 178, ['gold', 'gold', 'amber'], 'tall'), (1520, 150, ['orange', 'coral'], 'round'), (1604, 204, ['amber', 'orange', 'orange'], 'wide'), (1690, 178, ['coral', 'scarlet', 'crimson'], 'round')): tree(x, through(RR, x) + 12, h, p, k)
    for x, h, p in ((1244, 62, ['orange', 'coral']), (1322, 52, ['amber', 'orange']), (1402, 62, ['coral', 'scarlet']), (1484, 56, ['lime', 'gold']), (1560, 60, ['scarlet', 'crimson']), (1648, 66, ['gold', 'amber'])): tree(x, through(RR, x) + 17, h, p, 'bush')
def sitter(x, y, k, i, flip=False):
    coat, skin, hair, pack = PEOPLE[i]
    with s.at(x, y, k, 0, flip): s.path('M-12 -6Q10 -22 30 -8L44 -2L42 4L20 2L-10 4z', '#2b2459'); s.path('M-16 0Q-20 -34 -4 -40Q12 -40 10 -8L6 2z', coat); s.path('M2 -30Q12 -18 24 -16', stroke=darken(coat, .2), sw=7); s.circle(-1, -52, 12, skin); s.path('M-13 -48Q-16 -67 0 -66Q12 -64 11 -56Q2 -60 -4 -54Q-6 -46 -13 -48z', hair)
def slope_life():
    P = [(650, 1474), (590, 1490), (500, 1497), (400, 1508), (290, 1532), (180, 1566), (60, 1612), (-20, 1644)]; W = [7, 8, 10, 11, 13, 16, 20, 24]
    s.path(curve(limb([(a, b + 2.5) for a, b in P], [w + 3 for w in W], 5), nd=0), '#6fa545'); s.path(curve(limb(P, W, 5), nd=0), '#ffe9bd')
    s.path(curve([(650, 1474), (700, 1478), (744, 1480), (788, 1482)], False), stroke='#ffe9bd', sw=8)
    for x, y, w in ((306, 1532, 60), (728, 1492, 36)): s.ellipse(x + w * .5, y, w, w * .12, '#4f8f4c', opacity=.55)
    tree(300, 1530, 116, ['gold', 'amber'], 'round'); tree(728, 1490, 100, ['scarlet', 'crimson'], 'round')
    g = random.Random(9)                                                  # ivy climbs the foot of the tower and turns red in fall
    for x, y, r, c in [(-48, -8, 17, 'scarlet'), (-30, -14, 18, 'crimson'), (-8, -10, 17, 'scarlet'), (14, -16, 18, 'coral'), (38, -12, 17, 'crimson'), (60, -8, 16, 'scarlet'), (-44, -34, 13, 'coral'), (-24, -40, 12, 'scarlet'), (18, -42, 13, 'scarlet'), (36, -36, 12, 'crimson'), (-42, -56, 9, 'orange'), (24, -62, 9, 'coral'), (28, -80, 6.5, 'orange'), (-38, -72, 6, 'coral')]: s.raw(use(f'{c}{g.randrange(3)}', TX + x, TY + y + 6, r / 100))
    for x, r, c in ((TX + 84, 13, 'amber'), (TX + 110, 11, 'lime'), (TX + 134, 12, 'orange'), (TX + 160, 11, 'lime'), (TX + 262, 12, 'amber'), (TX + 284, 14, 'orange')): s.raw(use(f'{c}{g.randrange(3)}', x, TY - 2, r / 100))
    s.path('M530 1517L566 1507L602 1514L568 1526z', '#ff6b5a'); s.path('M548 1512L584 1520M539 1514.5L575 1523M557 1509.5L593 1517', stroke='#fff3df', sw=2.4); sitter(554, 1514, .28, 1); sitter(580, 1516, .28, 3, True); sitter(420, 1540, .28, 2)
    folk([(470, 1499, 25, 0, True), (450, 1503, 24, 5, True), (236, 1552, 28, 4, True), (690, 1481, 24, 3, False), (156, 1584, 30, 2, False)])
    D = {}                                                               # fallen leaves on the grass
    for _ in range(80):
        x = g.uniform(0, 780); y = through(TOP, x) + (through(RIM, x) - through(TOP, x)) * g.uniform(.12, .96); D.setdefault(g.choice(['#ff8a3d', '#ffd34e', '#e1443f']), []).append(lens(x, y, g.uniform(4, 8), g.uniform(4, 6)))
    for c, q in D.items(): s.path(''.join(q), c)
def rim_shrubs():
    """bushes and young trees along the edge of the drop, kept low and cool behind the singers"""
    for x, h, p, k in ((-4, 60, ['coral', 'scarlet'], 'bush'), (52, 40, ['gold', 'amber'], 'bush'), (196, 36, ['lime', 'gold'], 'bush'), (232, 30, ['crimson', 'crimson'], 'bush'), (330, 34, ['lime', 'gold'], 'bush'), (372, 44, ['scarlet', 'crimson'], 'bush'), (420, 36, ['orange', 'coral'], 'bush'), (560, 50, ['coral', 'scarlet'], 'bush'), (606, 62, ['gold', 'amber'], 'bush'), (654, 50, ['orange', 'coral'], 'bush'), (694, 74, ['amber', 'orange'], 'bush'), (746, 62, ['scarlet', 'crimson'], 'bush'), (788, 66, ['gold', 'orange'], 'bush')): tree(x, through(RIM, x) + h * .32, h, p, k)
    hemlock(520, 1562, 84); hemlock(632, 1546, 66)
def trail():
    """the gorge trail: stone steps from the pool to a lookout beside the falls"""
    A, B, C = '#b9d5dc', '#7fa9b9', '#2a5570'
    s.path('M690 1784L772 1780V1812L748 1810L742 1820H712L704 1808L690 1806z', C); s.path('M686 1776L773 1771V1783L690 1789z', B); s.path('M684 1772L776 1766V1773L686 1779z', A)
    n = 9; x0, y0, x1, y1 = 596, 1840, 688, 1776; st = low = ''
    for i in range(n): a, b = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * (i + 1) / n; st += f'M{N(a)} {N(b)}h{N((x1-x0)/n+4)}v3.4h{N(-(x1-x0)/n-4)}z'; low += f'M{N(a)} {N(b+2)}h{N((x1-x0)/n+4)}v14h{N(-(x1-x0)/n-4)}z'
    s.path(low, B); s.path(st, A)
    s.path(f'M{x0+2} {y0-26}L{x1} {y1-22}L772 1748M{x0+2} {y0-26}v24M{x0+32} {y0-46}v24M{x0+62} {y0-67}v24M{x1} {y1-22}v22M716 1752v20M744 1750v19M771 1748v19', stroke='#e4f3f2', sw=2.6)
    folk([(626, 1819, 27, 1, False), (714, 1773, 27, 4, False), (742, 1771, 26, 0, False)])
def shore():
    """flat stones along the water's edge"""
    g = random.Random(17); T = F = W_ = ''
    for x0, x1, y, r in ((-10, 640, 1846, 1), (1214, 1300, 1848, 1), (1556, 1716, 1850, 1.1), (600, 766, 1846, .8)):
        x = x0
        while x < x1: w = g.uniform(28, 74) * r; h = g.uniform(8, 17) * r; yy = y + g.uniform(-3, 5); T += poly([(x + 3, yy - h * .4), (x + w * .3, yy - h), (x + w * .8, yy - h * .9), (x + w, yy - h * .3), (x + w * .6, yy - h * .1)]); F += poly([(x + 3, yy - h * .4), (x + w * .6, yy - h * .1), (x + w, yy - h * .3), (x + w * .97, yy + h * .4), (x + w * .1, yy + h * .45)]); W_ += f'M{N(x-4)} {N(yy+h*.5)}h{N(w+8)}'; x += w * g.uniform(.75, 1.25)
    s.path(F, '#254f6c'); s.path(T, '#6f9fb4'); s.path(W_, stroke='#a8e2ea', sw=3)
# ------------------------------------------------------------------ foreground: stone step in the creek, Chip's ledge, ferns, leaves
def make_ferns():
    for nm, (a, b, c) in dict(fern=('#43c08c', '#229078', '#14605f'), fernlit=('#b7de60', '#6cbd62', '#317d5a'), ferndark=('#1f8a80', '#156a6c', '#0f5059')).items():
        A = B = ''; n = 12
        for i in range(n):
            t = .10 + .90 * i / n; x, y = 24 * t * t, -100 * t; L = 34 * math.sin(math.pi * min(1, .34 + .60 * t)) * (1 if t < .55 else .52 + .48 * (1 - t) / .45) + 6; dx, dy = 48 * t, -100; h = math.hypot(dx, dy); ux, uy = dx / h, dy / h
            for m in (-1, 1):
                ex, ey = x + (ux * .46 - uy * .88 * m) * L, y + (uy * .46 + ux * .88 * m) * L; w = 2.7 * (1 - t) + 1.5; mx, my = (x + ex) / 2, (y + ey) / 2
                d = rel([('M', x - ux * w * .8, y - uy * w * .8), ('Q', mx - ux * w * 1.4, my - uy * w * 1.4, ex, ey), ('Q', mx + ux * w * 1.4, my + uy * w * 1.4, x + ux * w * .8, y + uy * w * .8), 'Z'])
                if m < 0: A += d
                else: B += d
        tipleaf = 'M21 -92Q20 -106 29 -116Q31 -103 25 -93z'
        s.defs.append(f'<g id="oc-{nm}"><path d="{A}" fill="{a}"/><path d="{B}" fill="{b}"/><path d="{tipleaf}" fill="{b}"/><path d="M-1.6 4Q1 -54 24 -101Q4 -52 1.8 4z" fill="{c}"/></g>')
make_ferns()
def fern(x, y, h, n=6, spread=70, seed=1, kinds=('ferndark', 'fern', 'fernlit')):
    """a clump of fronds: the long upright ones in front"""
    g = random.Random(seed); L = []
    for i in range(n): a = -spread + 2 * spread * i / (n - 1) + g.uniform(-5, 5); L.append((abs(a) + g.uniform(0, 14), a, h * (1 - .30 * abs(a) / 90) * g.uniform(.86, 1.1)))
    L.sort(reverse=True); s.raw(''.join(use(kinds[0] if i < n * .3 else kinds[1 + i % (len(kinds) - 1)], x + a * .16, y, q / 100, a - (8 if a >= 0 else -8), a < 0) for i, (_, a, q) in enumerate(L)))
def ledge_ferns():
    """small ferns and moss rooted in the cracks of the cliffs"""
    for x, y, h, sd in ((1252, 1543, 34, 1), (1466, 1516, 40, 2), (1652, 1493, 46, 3), (1296, 1643, 36, 4), (1640, 1626, 50, 5), (1696, 1775, 60, 6), (1612, 1771, 44, 7), (694, 1587, 34, 8), (612, 1679, 38, 9), (742, 1671, 30, 10)): fern(x, y + 4, h, 5, 66, sd, ('fern', 'fernlit', 'fern'))
def last_light():
    """sunset on the high rock, dusk in the corner by the falls"""
    s.defs.append('<linearGradient id="oc-sun" gradientUnits="userSpaceOnUse" x1="1440" y1="1398" x2="1478" y2="1556"><stop offset="0" stop-color="#ff9d8c" stop-opacity=".62"/><stop offset=".5" stop-color="#f58fa6" stop-opacity=".24"/><stop offset="1" stop-color="#d98ad0" stop-opacity="0"/></linearGradient><linearGradient id="oc-dusk" gradientUnits="userSpaceOnUse" x1="500" y1="0" x2="780" y2="0"><stop offset="0" stop-color="#373a86" stop-opacity="0"/><stop offset="1" stop-color="#373a86" stop-opacity=".5"/></linearGradient>')
    s.path('M1222 1461L1281 1449L1393 1419L1565 1383L1712 1351V1520L1222 1620z', 'url(#oc-sun)'); s.path('M500 1560L690 1528L784 1509V1742L776 1796L764 1850H500z', 'url(#oc-dusk)')
def shelf():
    """a low step of flat stone across the creek: dark rock, bright water slipping over it here and there"""
    g = random.Random(6); SL = ((-10, 330, 2002, 46), (330, 690, 2016, 42), (690, 1090, 2001, 50))
    s.path('M-10 2046H1090V2070H-10z', '#2b6f96')
    for i, (x0, x1, y, h) in enumerate(SL):
        T = [(x0, y)]; B = [(x1, y + h)]
        while T[-1][0] < x1 - 30: x = min(x1, T[-1][0] + g.uniform(50, 120)); T += [(x, T[-1][1]), (x, y + g.uniform(-4, 6))]
        while B[-1][0] > x0 + 30: x = max(x0, B[-1][0] - g.uniform(40, 100)); B += [(x, B[-1][1]), (x, y + h + g.uniform(-6, 7))]
        T[-1] = (x1, T[-1][1]); s.path(poly(T + B), '#34387f'); s.path(poly(T + [(x1, y + h * .42), (x0, y + h * .46)]), '#5053a2'); s.path(''.join(f'M{N(a)} {N(y+h*f)}h{N(g.uniform(30, 80))}' for f in (.3, .62, .8) for a in [g.uniform(x0, x1 - 60) for _ in range(3)]), stroke='#262a66', sw=2.6); s.path('M' + 'L'.join(f'{N(a)} {N(b)}' for a, b in T), stroke='#a2a5e6', sw=5, cap='butt')
    FALL_ = ((-20, 126, 2001, 2050, 1), (172, 312, 2002, 2050, 2), (346, 376, 2015, 2060, 3), (418, 566, 2014, 2060, 4), (600, 672, 2016, 2060, 5), (706, 726, 2001, 2053, 6), (768, 914, 2000, 2053, 7), (950, 976, 2002, 2053, 8), (1000, 1064, 2001, 2053, 9))
    s.defs.append('<linearGradient id="oc-sheet" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".34" stop-color="#eefbfd"/><stop offset="1" stop-color="#9fdcea"/></linearGradient>')
    M = L = H = ''
    for a, b, y, e, k in FALL_:                                          # smooth sheets of water sliding over the edge
        M += rel([('M', a - 3, y - 4), ('Q', (a + b) / 2, y - 7, b + 3, y - 4), ('Q', b + 5, y + 8, b + 6, e + 4), ('L', a - 6, e + 4), ('Q', a - 5, y + 8, a - 3, y - 4), 'Z'])
        for _ in range(int((b - a) / 11)): x = g.uniform(a + 4, b - 4); q = g.uniform(3, 14); L += f'M{N(x)} {N(y+q)}V{N(min(e-2, y+q+g.uniform(14, 34)))}'
        for _ in range(int((b - a) / 24)): x = g.uniform(a + 5, b - 5); H += f'M{N(x)} {N(y+g.uniform(2, 6))}V{N(e-g.uniform(4, 16))}'
    s.raw(''.join(f'<path d="{d}z" fill="url(#oc-sheet)"/>' for d in M.split('z') if d)); s.path(L, stroke='#7ecbe0', sw=2.6); s.path(H, stroke='#ffffff', sw=5)
    s.path(''.join(lens((a + b) / 2, e + 15, (b - a) * 1.2 + 40, 10) for a, b, y, e, k in FALL_), '#bfeaf3')
    for a, b, y, e, k in FALL_: q = min(21, 8 + (b - a) * .11); foam(a - 12, b + 12, e + 6, q * .55, q, '#ffffff', 40 + k, .55, .4)
    C = D = ''
    for _ in range(46):
        y = g.uniform(2086, 2196); w = g.uniform(60, 190); q = lens(g.uniform(-60, 1080), y, w, g.uniform(8, 15))
        if g.random() < .5: C += q
        else: D += q
    s.path(D, '#124a72')
    for x, y, k, r in ((640, 2136, .86, -7), (838, 2162, 1.02, -9)):           # more salmon wait their turn below the step
        with s.at(x, y, opacity=.42): salmon(0, 0, k, r)
    s.path(C, '#4fb6cc')
LT = [(1010, 2034), (1050, 1998), (1112, 1978), (1210, 1962), (1330, 1958), (1480, 1948), (1610, 1950), (1712, 1942)]; LF = [(1712, 2108), (1604, 2122), (1484, 2106), (1360, 2118), (1246, 2098), (1130, 2094), (1040, 2066)]
def chips_ledge():
    """the flat rock Chip stands on: three beds of shale, each stepping out below the one above"""
    g = random.Random(3); base = LF + [(1010, 2034)]
    for off, dx, c, e in ((78, 30, '#4d4b98', '#7a76c4'), (40, 15, '#5f5cab', '#928dd6'), (0, 0, '#7470bf', '#b7b0ee')):
        F = [(x - dx * max(0, (1712 - x) / 700), y + off) for x, y in base]; Q = []
        for (a, b), (c_, d) in zip(F, F[1:]): m = g.uniform(.35, .65); Q += [(a, b), (a + (c_ - a) * m, b + g.uniform(-3, 3)), (a + (c_ - a) * m + 2, d + g.uniform(-3, 3))]
        Q.append(F[-1]); EDGE = Q; s.path(poly([(x, y - 14) for x, y in Q[:1]] + Q + [(F[-1][0] + 4, F[-1][1] + 60), (F[-1][0] + 60, 2240), (1712, 2240)]), c); s.path('M' + 'L'.join(f'{N(x)} {N(y)}' for x, y in Q), stroke=e, sw=6)
    s.path(poly(LT + EDGE), '#a79fe2'); s.path(poly([(1210, 1962), (1330, 1958), (1290, 2030), (1246, 2098), (1130, 2094), (1150, 2030)]), '#b7b0ec'); s.path(poly([(1480, 1948), (1610, 1950), (1640, 2030), (1604, 2122), (1484, 2106), (1500, 2030)]), '#9a91da'); s.path(poly([(1010, 2034), (1050, 1998), (1090, 2030), (1040, 2066)]), '#978ed8')
    s.path('M1210 1962L1150 2030L1130 2094M1330 1958L1290 2030L1246 2098M1290 2030L1392 2052L1360 2118M1480 1948L1500 2030L1484 2106M1392 2052L1500 2030L1640 2030L1712 2018M1640 2030L1604 2122M1610 1950L1640 2030M1050 1998L1090 2030L1040 2066M1090 2030H1150', stroke='#7d76c6', sw=4.4)
    s.path('M' + 'L'.join(f'{x} {y}' for x, y in LT), stroke='#ece7ff', sw=6)
def moss(P, c='#9bd25c', d='#5fa65a'):
    """flat cushions of moss with a few blades of grass"""
    for x, y, w in P:
        g = random.Random(int(x)); M = [(x + w * .5 * math.cos(a) * g.uniform(.82, 1.1), y + w * .11 * math.sin(a) * g.uniform(.8, 1.2)) for a in [math.pi * k / 7 for k in range(14)]]; s.path(curve([(a + 2, b + 4) for a, b in M]), d); s.path(curve(M), c)
        s.path(balls([(x + g.uniform(-.38, .38) * w, y + g.uniform(-.05, .05) * w, g.uniform(1.6, 3)) for _ in range(int(w / 9))]), '#d3f08a')
        for k in range(int(w / 26)): q = x + g.uniform(-.42, .42) * w; h = g.uniform(14, 26); s.path(f'M{N(q-3)} {N(y)}Q{N(q-6)} {N(y-h*.6)} {N(q-9)} {N(y-h*.8)}Q{N(q-3)} {N(y-h*.4)} {N(q)} {N(y)}zM{N(q)} {N(y)}Q{N(q-1)} {N(y-h*.7)} {N(q+3)} {N(y-h)}Q{N(q+4)} {N(y-h*.5)} {N(q+4)} {N(y)}zM{N(q+4)} {N(y)}Q{N(q+6)} {N(y-h*.5)} {N(q+12)} {N(y-h*.65)}Q{N(q+8)} {N(y-h*.3)} {N(q+7)} {N(y)}z', '#4f9f5c')
def fossils():
    """shells, a trilobite and a coiled cephalopod: this shale was sea floor 380 million years ago"""
    a, b, c = '#efe9ff', '#8f88d6', '#3d3a84'
    def shell(x, y, q, r):
        with s.at(x, y, q / 40, r): s.path('M0 18C-26 16 -44 -4 -36 -22Q-20 -36 0 -36T36 -22C44 -4 26 16 0 18z', b); s.path('M0 16C-22 13 -38 -5 -31 -21Q-17 -33 0 -33T31 -21C38 -5 22 13 0 16z', a); s.path('M0 14L-26 -24M0 14L-14 -30M0 14V-32M0 14L14 -30M0 14L26 -24', stroke=b, sw=4)
    def coil(x, y, q):
        with s.at(x, y, q / 40):
            s.circle(1, 2, 39, b); s.circle(0, 0, 36, a); s.path('M34 6A34 34 0 1 0 6 33M22 14A22 22 0 1 0 -8 20A16 16 0 0 0 12 6A10 10 0 0 0 -4 -6', stroke=b, sw=5); s.path(''.join(f'M{N(24*math.cos(t))} {N(24*math.sin(t))}L{N(34*math.cos(t))} {N(34*math.sin(t))}' for t in [math.radians(v) for v in range(110, 400, 26)]), stroke=b, sw=4)
    def trilobite(x, y, q, r):
        with s.at(x, y, q / 50, r):
            s.path('M-30 -20C-34 -52 34 -52 30 -20C32 20 18 48 0 52C-18 48 -32 20 -30 -20z', b); s.path('M-27 -21C-30 -48 30 -48 27 -21C29 18 16 44 0 48C-16 44 -29 18 -27 -21z', a); s.path('M-9 -22V40M9 -22V40M-27 -20Q0 -8 27 -20' + ''.join(f'M{N(-26+k*1.6)} {N(-9+k*9)}Q0 {N(1+k*9)} {N(26-k*1.6)} {N(-9+k*9)}' for k in range(6)), stroke=b, sw=3.6); s.ellipse(-15, -30, 5, 7, c); s.ellipse(15, -30, 5, 7, c)
    trilobite(1432, 2163, 36, 24); shell(1318, 2160, 25, -16); shell(1530, 2176, 22, 14); coil(1206, 2160, 27)
def eft(x, y, k, rot=0):
    """a red eft, the bright young newt of these woods"""
    with s.at(x, y, k, rot):
        P = [(-88, 10), (-62, -4), (-34, 6), (-6, 2), (24, -8), (48, -6)]; s.path(curve([(a, b + 9) for a, b in limb(P, [3, 12, 22, 27, 24, 20], 5)]), '#2a2466', opacity=.32)
        for a, b, c, d in ((-26, 10, -40, 30), (-22, -6, -30, -26), (22, 4, 14, 26), (26, -16, 36, -34)): s.path(f'M{a} {b}Q{(a+c)/2-4} {(b+d)/2+3} {c} {d}', stroke='#e2521f', sw=8); s.path(f'M{c} {d}l-6 {4 if d>0 else -4}M{c} {d}l2 {6 if d>0 else -6}M{c} {d}l8 {2 if d>0 else -2}', stroke='#e2521f', sw=3.4)
        s.path(curve(limb(P, [3, 12, 22, 27, 24, 20], 5)), '#ff6a2b'); s.path(curve(limb([(a, b - 4) for a, b in P[1:]], [2, 7, 9, 8, 6], 5)), '#ff9a55'); s.path(curve([(38, -18), (56, -20), (72, -10), (72, 2), (56, 9), (38, 6)]), '#ff6a2b'); s.path('M44 -14Q56 -17 66 -9', stroke='#ff9a55', sw=5)
        s.path(balls([(-48, -4, 3.4), (-30, 3, 3.6), (-12, 1, 3.8), (8, -4, 3.6), (28, -10, 3.4)]), '#8f1f3a'); s.path(balls([(-48, -4, 1.7), (-30, 3, 1.9), (-12, 1, 2), (8, -4, 1.9), (28, -10, 1.7)]), '#ff4436'); s.circle(60, -13, 4.4, '#ffd23f'); s.circle(60.6, -13, 2.6, '#140b2e'); s.path('M54 3Q64 4 72 -3', stroke='#a8321c', sw=3); s.circle(69, -8, 1.3, '#a8321c')
def notebook(x, y, k, rot=0):
    """field notes: the five singers, ticked off"""
    with s.at(x, y, k, rot):
        s.path('M-92 -34L-2 -42L88 -36L98 44L4 40L-98 48z', '#2a2466', opacity=.35); s.path('M-90 -42L0 -48L88 -44L98 34L4 32L-98 40z', '#d63a4a'); s.path('M-84 -46Q-40 -58 -1 -47L3 28Q-44 20 -92 33z', '#fffaf0'); s.path('M-1 -47Q42 -58 82 -48L92 28Q46 18 3 28z', '#f1e6d6'); s.path('M-1 -47L3 28', stroke='#c9b8ae', sw=3)
        for a, b, c, e in ((-62, -28, '#3f86ec', '#eef1ff'), (-64, 6, '#ffd62e', '#1f1a4c'), (24, -28, '#e3a672', '#1c1746'), (26, 6, '#3f82f0', '#f4793a')):
            s.path(f'M{a-10} {b+4}Q{a-8} {b-8} {a+4} {b-8}L{a+13} {b-6}L{a+7} {b-1}Q{a+5} {b+7} {a-4} {b+7}L{a-17} {b+12}z', c); s.path(f'M{a+5} {b+1}Q{a+2} {b+7} {a-5} {b+7}Q{a-3} {b+1} {a+5} {b+1}z', e); s.circle(a + 4, b - 4, 1.5, '#140b2e'); s.path(f'M{a+24} {b-1}l5 6l11 -13', stroke='#17a88c', sw=4)
        s.path('M58 40L116 16L120 23L64 48L54 50z', '#ffc93c'); s.path('M116 16L122 13.5L126 20.5L120 23z', '#ff7a8a'); s.path('M58 40L64 48L54 50z', '#ffe9cf'); s.path('M56.4 45.6L59.4 48.8L54 50z', '#2a1d5c')
def salmon(x, y, k, rot=0):
    """a salmon on its autumn run from the lake"""
    with s.at(x, y, k, rot):
        s.path('M-78 14C-96 4 -112 -18 -118 -30C-104 -28 -92 -22 -84 -12C-88 -26 -86 -40 -80 -52C-72 -36 -64 -18 -58 -2z', '#c9405a'); s.path('M-78 14C-96 4 -112 -18 -118 -30C-100 -20 -84 -8 -66 4z', '#8f2a56')
        s.path('M-72 8C-50 -20 -10 -42 34 -42C66 -42 90 -30 104 -16C98 0 78 14 44 20C4 26 -40 26 -72 8z', '#f0637a'); s.path('M-72 8C-40 14 20 8 60 0C80 -4 96 -10 104 -16C98 0 78 14 44 20C4 26 -40 26 -72 8z', '#ffe3d6'); s.path('M-70 4C-48 -22 -10 -42 34 -42C58 -42 78 -36 92 -26C60 -34 10 -30 -24 -14C-44 -6 -58 2 -70 4z', '#b23a68')
        s.path('M14 -41C20 -58 38 -62 50 -58C46 -52 44 -46 44 -41z', '#8f2a56'); s.path('M-40 -24C-40 -32 -34 -38 -26 -38C-28 -32 -28 -28 -26 -27z', '#8f2a56'); s.path('M22 20C14 30 4 34 -8 34C-4 28 0 24 4 22z', '#c9405a'); s.path('M58 8C50 20 38 26 28 26C30 18 38 10 46 6z', '#c9405a'); s.path('M-34 18C-40 26 -48 30 -56 30C-54 24 -50 18 -46 16z', '#c9405a')
        s.path('M74 -36Q64 -20 72 8', stroke='#c9405a', sw=4); s.circle(86, -20, 6, '#fff3c4'); s.circle(87, -20, 3.6, '#140b2e'); s.path('M103 -15Q96 -8 86 -6', stroke='#8f2a56', sw=3.4)
        s.path(balls([(40, -30, 2.6), (22, -28, 2.4), (6, -30, 2.6), (-10, -24, 2.2), (-26, -16, 2.2), (30, -20, 2), (12, -18, 2), (52, -24, 2.2), (-42, -8, 1.8)]), '#5a2352')
def leap():
    """spray around the salmon"""
    foam(560, 690, 2016, 14, 30, '#cdf0f8', 71, .8, .3); foam(576, 676, 2012, 12, 24, '#ffffff', 72, .8, .3)
    s.raw(''.join(f'<path d="M{N(x)} {N(y)}q{N(-r*.9)} {N(r*1.5)} 0 {N(r*2.1)}q{N(r*.9)} {N(-r*.6)} 0 {N(-r*2.1)}z" fill="{c}" transform="rotate({a} {N(x)} {N(y)})"/>' for x, y, r, a, c in ((566, 1968, 8, -30, '#ffffff'), (590, 1942, 6, -14, '#cdf0f8'), (616, 1978, 7, 8, '#ffffff'), (548, 1994, 6, -50, '#cdf0f8'), (668, 1986, 7, 30, '#ffffff'), (690, 1998, 6, 48, '#cdf0f8'), (640, 1958, 5, 16, '#cdf0f8'))))
# ------------------------------------------------------------------ the choir on the maple branch: birds you can really meet in Ithaca in October
def eye(x, y, r=6): s.circle(x, y, r, '#140b2e'); s.circle(x - r * .3, y - r * .38, r * .38, '#ffffff')
def beak(x, y, L, h, up, gape, c1, c2, mouth='#c2375a'):
    """an open beak; x,y = its root, up = tilt in degrees"""
    a, b = math.radians(up + gape / 2), math.radians(up - gape / 2); tx, ty, ux, uy = x + L * math.cos(a), y - L * math.sin(a), x + L * .82 * math.cos(b), y - L * .82 * math.sin(b)
    s.path(poly([(x - 1, y - h * .3), (x + L * .52 * math.cos(a), y - L * .52 * math.sin(a)), (x + L * .46 * math.cos(b), y - L * .46 * math.sin(b)), (x - 1, y + h * .4)]), mouth)
    s.path(rel([('M', x - 3, y - h), ('Q', x + L * .55, y - L * .5 * math.sin(a) - h * 1.05, tx, ty), ('L', x - 1, y - h * .05), 'Z']), c1); s.path(rel([('M', x - 2, y + h * .15), ('L', ux, uy), ('Q', x + L * .35, y - L * .35 * math.sin(b) + h * .8, x - 3, y + h * .9), 'Z']), c2)
def feet(c, xs=(-7, 9)):
    for x in xs: s.path(f'M{x} -12V-1', stroke=c, sw=3.6); s.path(f'M{x-7} 2Q{x-5} -4 {x} -3Q{x+6} -4 {x+8} 2M{x} -3V4', stroke=c, sw=3.6)
def song(x, y, r, n=3, a0=-28, a1=24, col='#fff0b0', w=4.6):
    """short arcs that spread from an open beak"""
    d = ''
    for k in range(n): q = r * (1 + .62 * k); p, z = math.radians(a0), math.radians(a1); d += f'M{N(x+q*math.cos(p))} {N(y+q*math.sin(p))}A{N(q)} {N(q)} 0 0 1 {N(x+q*math.cos(z))} {N(y+q*math.sin(z))}'
    s.path(d, stroke=col, sw=w)
def bluejay(x, y, k, rot=0):
    with s.at(x, y, k, rot):
        s.path('M-30 -44L-98 34Q-96 48 -82 48L-12 -18z', '#2f6fd8'); s.path('M-30 -44L-98 34Q-97 41 -92 45L-22 -34z', '#5fa0f2'); s.path('M-52 -4l14 14M-64 10l14 13M-76 24l14 13', stroke='#1c2466', sw=4.6); s.path('M-98 34Q-96 48 -82 48L-76 42Q-90 40 -92 27z', '#ffffff')
        s.path(curve([(52, -112), (48, -122), (30, -129), (12, -122), (4, -104), (-14, -80), (-34, -50), (-42, -26), (-24, -7), (4, -4), (32, -20), (47, -50), (51, -84)]), '#eef1ff'); s.path(curve([(51, -86), (47, -50), (32, -20), (4, -4), (-24, -7), (-30, -14), (4, -18), (24, -36), (34, -64), (36, -90)]), '#c9d0f2')
        s.path('M47 -123C40 -134 28 -138 18 -140C6 -148 -8 -152 -20 -150C-14 -138 -6 -128 2 -118C-2 -98 -24 -74 -38 -48C-46 -34 -46 -22 -38 -16C-20 -30 6 -60 14 -88C18 -104 32 -118 47 -123z', '#3f86ec'); s.path('M-20 -150C-14 -138 -6 -128 2 -118L12 -120C2 -132 -8 -142 -20 -150z', '#2456b8')
        s.path('M14 -122C8 -104 14 -84 34 -78C42 -76 50 -80 52 -86', stroke='#1c1a4e', sw=6.5); s.path('M51 -112Q42 -116 34 -114', stroke='#1c1a4e', sw=5)
        s.path('M16 -84C32 -66 26 -40 2 -22C-16 -9 -42 2 -62 6C-56 -16 -42 -44 -22 -66C-10 -80 4 -90 16 -84z', '#2f6fd8'); s.path('M16 -84C24 -74 24 -62 18 -52C4 -50 -10 -56 -22 -66C-10 -80 4 -90 16 -84z', '#5fa0f2')
        s.path('M-17 -57l19 12M-25 -46l20 13M-32 -35l19 13M-39 -23l16 11M-46 -11l11 7', stroke='#1c2466', sw=4.4); s.path('M10 -50Q0 -44 -14 -52M-2 -26L-20 -36M-22 -12l-14 -8', stroke='#ffffff', sw=5)
        feet('#2b2459'); beak(51, -113, 40, 8, 20, 34, '#2b2459', '#1c1746'); eye(35, -116)
def waxwing(x, y, k, rot=0):
    with s.at(x, y, k, rot):
        s.path('M-28 -36L-78 32Q-74 42 -62 42L-12 -16z', '#6f6a8c'); s.path('M-28 -36L-78 32L-70 38L-20 -26z', '#9591b2'); s.path('M-78 32Q-74 42 -62 42L-55 34Q-66 32 -70 22z', '#ffd23f')
        s.path(curve([(47, -108), (42, -117), (28, -122), (12, -116), (3, -98), (-12, -74), (-28, -46), (-34, -24), (-18, -7), (6, -4), (30, -20), (42, -48), (46, -80)]), '#e3a672'); s.path(curve([(43, -52), (30, -20), (6, -4), (-18, -7), (-24, -14), (-6, -34), (16, -46), (32, -50)]), '#ffe27d'); s.path(curve([(45, -80), (42, -50), (30, -20), (10, -6), (22, -34), (30, -62), (33, -86)]), '#c98457', opacity=.55)
        s.path('M43 -117C34 -130 14 -134 -14 -136C-6 -124 2 -114 5 -100C16 -112 30 -118 43 -117z', '#c98457'); s.path('M43 -117C34 -130 14 -134 -14 -136C2 -130 20 -126 30 -118z', '#f2c08c')
        s.path('M48 -107C40 -114 28 -113 10 -104C2 -106 -4 -112 -8 -118C-2 -104 8 -94 24 -95C36 -96 44 -100 48 -107z', '#1c1746'); s.path('M46 -98C38 -91 26 -89 14 -94', stroke='#ffffff', sw=3.2); s.path('M44 -114Q28 -118 10 -107', stroke='#ffffff', sw=2.6)
        s.path('M12 -80C26 -62 20 -38 0 -22C-16 -10 -34 0 -50 4C-46 -16 -34 -42 -18 -62C-8 -74 2 -84 12 -80z', '#7d7aa0'); s.path('M12 -80C19 -70 18 -58 13 -48C2 -46 -8 -52 -18 -62C-8 -74 2 -84 12 -80z', '#a8a5c6'); s.path('M8 -44Q-12 -28 -34 -6M0 -52Q-18 -36 -38 -12', stroke='#5c587c', sw=3.4)
        for a, b in ((-8, -22), (-16, -17), (-24, -11)): s.path(f'M{a} {b}l9 -7', stroke='#ff4436', sw=5.2)
        feet('#2b2459'); beak(47, -107, 27, 6.5, 26, 40, '#2b2459', '#1c1746'); eye(33, -106, 5.4)
def grosbeak(x, y, k, rot=0):
    """evening grosbeak: the bright yellow bird of late fall (goldfinches have turned brown by the time the maples peak)"""
    with s.at(x, y, k, rot):
        s.path('M-24 -30L-62 18L-52 26L-44 32L-8 -12z', '#1f1a4c'); s.path('M-24 -30L-62 18L-57 22L-16 -21z', '#4a4488')
        s.path(curve([(45, -92), (41, -108), (24, -117), (6, -110), (-4, -91), (-16, -66), (-30, -42), (-34, -20), (-17, -5), (9, -3), (34, -18), (46, -44), (48, -70)]), '#ffd62e'); s.path(curve([(48, -62), (46, -42), (34, -18), (10, -4), (-10, -5), (14, -15), (29, -32), (38, -50), (40, -64)]), '#f2a91f')
        s.path('M46 -90C44 -108 28 -120 12 -115C-2 -109 -8 -90 -15 -74C-20 -64 -20 -60 -20 -58C-4 -50 26 -44 46 -52C49 -64 48 -78 46 -90z', '#b7801f'); s.path('M46 -90C44 -108 28 -120 12 -115C-2 -109 -8 -90 -14 -76C-2 -64 28 -60 47 -68C48 -76 47 -84 46 -90z', '#6d4530')
        s.path('M45 -99C39 -114 22 -118 8 -111C2 -107 -1 -102 -3 -96C10 -106 28 -108 45 -99z', '#ffe14d')
        s.path('M8 -70C24 -56 20 -32 0 -19C-14 -9 -30 -1 -46 1C-42 -19 -32 -39 -18 -55C-10 -65 0 -74 8 -70z', '#1f1a4c'); s.path('M15 -48C8 -34 -8 -22 -28 -14C-26 -26 -20 -38 -10 -47C-2 -52 10 -53 15 -48z', '#ffffff'); s.path('M9 -31Q-8 -26 -22 -28M14 -42Q-2 -38 -15 -40', stroke='#cfd3f2', sw=2.6); s.path('M8 -70C15 -65 18 -58 16 -51Q0 -54 -14 -45Q-16 -52 -18 -55Q-8 -67 8 -70z', '#f2a91f')
        feet('#2b2459'); beak(43, -92, 27, 11.5, 20, 34, '#fbf6c6', '#ded79a'); eye(26, -93, 5.4)
def bluebird(x, y, k, rot=0):
    with s.at(x, y, k, rot):
        s.path('M-26 -34L-76 24L-66 30L-60 38L-10 -14z', '#1f55c4'); s.path('M-26 -34L-76 24L-68 29L-18 -24z', '#4f93f5')
        s.path(curve([(46, -98), (42, -110), (26, -119), (8, -112), (-1, -94), (-13, -70), (-28, -44), (-33, -22), (-17, -6), (8, -4), (32, -18), (45, -44), (48, -74)]), '#f4793a'); s.path(curve([(47, -70), (44, -44), (32, -18), (12, -5), (18, -26), (28, -48), (34, -74)]), '#c94f2e'); s.path('M-17 -6Q-24 -10 -28 -18Q-4 -26 16 -14Q24 -12 30 -17Q18 -2 0 -4z', '#ffffff')
        s.path('M45 -105C40 -117 26 -122 14 -118C0 -112 -4 -96 -10 -80C-18 -62 -32 -44 -36 -24C-32 -16 -26 -14 -22 -16C-8 -34 10 -52 14 -72C18 -88 26 -96 45 -101z', '#3f82f0'); s.path('M36 -117C26 -122 14 -120 6 -112C-2 -100 -8 -84 -14 -70Q0 -92 10 -100T36 -117z', '#7fb8ff')
        s.path('M10 -76C26 -60 20 -36 0 -21C-15 -10 -32 -2 -50 2C-45 -18 -34 -42 -18 -60C-9 -70 2 -80 10 -76z', '#1f55c4'); s.path('M10 -76C18 -68 18 -56 14 -47C2 -46 -8 -50 -18 -60C-9 -70 2 -80 10 -76z', '#4f93f5'); s.path('M8 -42Q-10 -28 -34 -8M0 -50Q-16 -36 -38 -14', stroke='#7fb8ff', sw=3.2)
        feet('#2b2459'); beak(46, -100, 28, 7, 22, 40, '#2b2459', '#1c1746'); eye(31, -102, 6)
def chickadee(x, y, k, rot=0, flip=False):
    with s.at(x, y, k, rot, flip):
        s.path('M-22 -28L-74 14L-66 26L-10 -10z', '#4a4d86'); s.path('M-22 -28L-74 14L-70 20L-16 -19z', '#8a90c8')
        s.path(curve([(40, -82), (36, -98), (20, -106), (3, -98), (-6, -80), (-17, -58), (-29, -38), (-30, -18), (-14, -5), (8, -3), (30, -15), (42, -36), (43, -60)]), '#fff6ea'); s.path(curve([(43, -54), (42, -36), (30, -15), (8, -3), (-14, -5), (2, -14), (18, -26), (28, -42)]), '#eebf94')
        s.path('M-6 -82C-14 -66 -28 -46 -31 -26C-29 -18 -24 -14 -20 -14C-10 -32 0 -48 6 -66C8 -76 2 -82 -6 -82z', '#9aa0d2'); s.path('M40 -88C38 -102 24 -110 8 -104C-4 -98 -8 -86 -8 -74C2 -80 14 -90 24 -90C30 -90 36 -88 40 -88z', '#1f1a4c'); s.path('M40 -80C34 -80 28 -76 26 -68C28 -62 36 -58 43 -62z', '#1f1a4c')
        s.path('M4 -62C20 -50 16 -30 -2 -18C-14 -10 -28 -4 -42 -2C-39 -18 -30 -36 -18 -48C-10 -58 -2 -66 4 -62z', '#5c61a0'); s.path('M4 -62C12 -56 13 -46 9 -38C0 -36 -10 -40 -18 -48C-10 -58 -2 -66 4 -62z', '#b9bee6'); s.path('M4 -34Q-10 -22 -30 -8', stroke='#ffffff', sw=3.4)
        feet('#4a4d86'); beak(40, -84, 20, 6, 26, 42, '#2b2459', '#1c1746'); eye(26, -88, 5)
# the branch reaches in from the left edge
BR = [(-30, 1750), (90, 1776), (230, 1778), (370, 1756), (490, 1736), (600, 1700)]; BW = [44, 38, 31, 24, 16, 5]
def on_branch(x): j = through(BR, x); i = max(0, min(1, (x + 30) / 630)) * 5; k = min(4, int(i)); return j - (BW[k] + (BW[k + 1] - BW[k]) * (i - k)) / 2 + 3
def choir():
    o = 24; put = lambda L: s.raw(''.join(leaf(x, y + o, q, c, r) for x, y, q, c, r in L))
    put([(20, 1690, 104, 'orange', -150), (66, 1812, 118, 'amber', 170), (330, 1790, 92, 'scarlet', 150), (560, 1716, 92, 'coral', 118)])
    for P, W in (([(150, 1752), (190, 1790), (206, 1836)], [13, 9, 5]), ([(330, 1738), (372, 1772), (420, 1788)], [11, 8, 4]), ([(20, 1738), (44, 1780), (48, 1830)], [16, 11, 6]), ([(470, 1716), (520, 1738), (566, 1744)], [9, 6, 4]), ([(-10, 1720), (30, 1684), (36, 1640)], [14, 10, 5])): s.path(curve(limb([(a, b + o) for a, b in P], W, 4)), '#5b3450')
    s.path(curve(limb(BR, BW, 4)), '#6f4159'); s.path(curve(limb([(a, b + 6) for a, b in BR], [w * .5 for w in BW], 4)), '#51304c'); s.path(curve([(a, b - w * .30) for (a, b), w in zip(BR, BW)], False), stroke='#d08d78', sw=6)
    s.path('M60 1776q22 6 44 3M190 1786q26 2 48 -3M300 1772q20 0 38 -6M410 1756q14 -1 26 -6', stroke='#3d2344', sw=3.4)
    bluejay(112, on_branch(112), 1.14, -3); waxwing(258, on_branch(258), 1.04, 2); grosbeak(378, on_branch(378), .96, -4); bluebird(486, on_branch(486), 1.02, 3)
    song(210, 1628, 15, 3); song(338, 1656, 13, 2); song(440, 1664, 12, 2); song(563, 1628, 13, 3)
    put([(-6, 1838, 128, 'scarlet', 196), (98, 1858, 112, 'gold', 172), (206, 1846, 112, 'orange', 190), (262, 1806, 84, 'gold', 140), (424, 1796, 98, 'gold', 128), (376, 1842, 88, 'orange', 176), (520, 1800, 84, 'amber', 160), (606, 1682, 74, 'gold', 96), (30, 1640, 96, 'gold', 20), (-14, 1660, 92, 'coral', -30)])
def quill(bx, by, tx, ty, w):
    """one flight feather from its root to a rounded tip"""
    L = math.hypot(tx - bx, ty - by) or 1; ux, uy = (tx - bx) / L, (ty - by) / L; nx, ny = -uy, ux; p = lambda t, v: (bx + ux * L * t + nx * w * v, by + uy * L * t + ny * w * v)
    return rel([('M', *p(0, .32)), ('Q', *p(.5, .62), *p(.86, .5)), ('Q', *p(1, .4), *p(1, 0)), ('Q', *p(.97, -.5), *p(.8, -.5)), ('Q', *p(.45, -.6), *p(0, -.32)), 'Z'])
def hawk(x, y, k, rot=0, flip=False):
    """a red-tailed hawk gliding to the left, wings raised, brick-red tail spread"""
    with s.at(x, y, k, rot, flip):
        A, B, C, D, E_ = '#8a4e36', '#6b3734', '#fff0d9', '#f2c598', '#4a2536'
        # far wing, upper side
        T = [(-92, -128), (-76, -140), (-58, -146), (-40, -144), (-24, -134), (-12, -118), (-4, -100), (2, -82), (6, -64)]; s.path(''.join(quill(-34 + i * 3.4, -44 + i * 3, a, b, 19) for i, (a, b) in enumerate(T)), B); s.path(''.join(quill(-34 + i * 3.4, -44 + i * 3, -34 + (a + 34) * .66, -44 + (b + 44) * .66, 20) for i, (a, b) in enumerate(T)), A)
        s.path(curve([(-30, -6), (-56, -44), (-66, -76), (-52, -84), (-34, -70), (-14, -40), (4, -12)]), '#a5623f')
        # tail
        s.path('M38 -6L112 -30Q121 -31 122 -23Q130 -21 129 -12Q137 -8 134 1Q140 8 134 15Q136 24 128 27Q126 36 116 35L42 14z', '#ff6f3c'); s.path('M42 14L38 4L134 8Q138 12 134 15Q136 24 128 27Q126 36 116 35z', '#dd4a2f'); s.path('M52 -6L118 -22M54 0L126 -8M54 6L128 8M54 11L122 24', stroke='#b5322c', sw=2.6); s.path('M107 -27Q124 4 110 32', stroke='#7d1f36', sw=5.5); s.path('M115 -27Q134 4 120 32', stroke='#ffd9b0', sw=4)
        # body and head
        s.path(curve([(-66, -20), (-44, -24), (-8, -22), (30, -10), (62, 0), (60, 12), (26, 22), (-16, 24), (-48, 12), (-66, -2)]), C); s.path(curve([(-60, -4), (-40, 8), (-10, 16), (28, 14), (60, 8), (28, 22), (-14, 25), (-46, 14)]), D)
        s.path('M-26 -4l5 9M-14 -2l5 10M-2 -1l5 10M10 0l5 9M-20 9l4 6M-8 12l4 5M4 12l4 5', stroke=B, sw=4)
        s.path(curve([(-62, -22), (-76, -28), (-90, -22), (-94, -10), (-86, 0), (-70, 4), (-54, 0), (-46, -12)]), A); s.path(curve([(-66, -24), (-78, -26), (-88, -18), (-76, -16), (-60, -16)]), '#b7734a'); s.path('M-92 -17Q-105 -18 -106 -3Q-100 -7 -92 -5z', '#2a2150'); s.path('M-93 -16l-6 0q-3 6 1 9l6 0z', '#ffc93c'); s.circle(-80, -13, 4.6, '#ffd97a'); s.circle(-81, -13, 2.7, '#140b2e'); s.path('M-90 -20L-73 -18', stroke=E_, sw=3)
        s.path('M8 20l8 9M20 20l8 8', stroke='#ffc93c', sw=6)
        # near wing, pale underside with dark finger tips
        T = [(28, -168), (50, -166), (70, -156), (87, -142), (100, -124), (108, -104), (110, -84), (106, -64), (98, -46), (86, -30), (72, -16)]; R_ = [(2 + i * 4.2, -84 + i * 7.4) for i in range(11)]
        s.path(''.join(quill(*r, *t, 22) for r, t in zip(R_, T)), E_); s.path(''.join(quill(*r, r[0] + (t[0] - r[0]) * (.80 if i < 6 else .9), r[1] + (t[1] - r[1]) * (.80 if i < 6 else .9), 20) for i, (r, t) in enumerate(zip(R_, T))), C)
        s.path(''.join(f'M{N(r[0]+(t[0]-r[0])*f+(t[1]-r[1])*.045)} {N(r[1]+(t[1]-r[1])*f-(t[0]-r[0])*.045)}L{N(r[0]+(t[0]-r[0])*f-(t[1]-r[1])*.045)} {N(r[1]+(t[1]-r[1])*f+(t[0]-r[0])*.045)}' for r, t in zip(R_, T) for f in (.55, .68)), stroke='#d79f7c', sw=3)
        s.path(''.join(quill(r[0] - 3, r[1] + 4, r[0] + (t[0] - r[0]) * .40, r[1] + (t[1] - r[1]) * .40, 19) for r, t in zip(R_, T)), D)
        s.path(curve([(-34, -12), (-26, -46), (-12, -82), (2, -99), (14, -92), (18, -70), (28, -44), (44, -16), (38, 2), (4, 4)]), D); s.path(''.join(quill(r[0] - 12, r[1] + 8, r[0] + (t[0] - r[0]) * .19, r[1] + (t[1] - r[1]) * .19, 17) for r, t in zip(R_, T)), '#ffdcb0'); s.path(curve([(-22, -12), (-14, -46), (-2, -78), (8, -78), (14, -50), (28, -18), (20, -3), (0, -3)]), '#ffdcb0')
        s.path(curve([(-35, -10), (-27, -46), (-13, -82), (3, -101), (10, -94), (-2, -76), (-12, -48), (-20, -12)]), B); s.path('M6 -99Q17 -97 21 -85', stroke=E_, sw=7); s.path('M-10 -32q8 5 17 2M-4 -52q7 5 14 2M-2 -14q9 5 19 1', stroke='#d79f7c', sw=3)
# ------------------------------------------------------------------ Chip collects bird sounds: headphones, a sound dish, a recorder on the belt
RED = '#ff5247'
def dish(x, y, k, rot):
    """a sound dish (parabolic microphone) that faces left; x,y = centre of its rim"""
    with s.at(x, y, k, rot, True):
        s.path('M-70 -16L-98 -10Q-106 34 -104 78Q-102 94 -88 92Q-74 91 -74 76Q-76 34 -62 14z', '#17a08f'); s.path('M-98 -10Q-106 34 -104 78Q-102 94 -92 92Q-95 40 -86 -12z', '#3fd6bd'); s.path('M-103 42h28M-104 56h30M-104 70h30', stroke='#0d6f6c', sw=4)
        s.path('M0 -114C-48 -110 -84 -60 -84 0C-84 60 -48 110 0 114z', '#e77f22'); s.path('M-83 14C-78 66 -44 110 0 114L-30 60z', '#b9501f')
        s.ellipse(0, 0, 58, 114, '#ffe37a')
        for a, b, c, q in ((-15, 47, 94, '#ffd04a'), (-28, 37, 73, '#ffbb35'), (-39, 27, 52, '#fa9f2c'), (-48, 16, 30, '#e98127')): s.ellipse(a, 0, b, c, q)
        s.path('M20 84Q40 50 43 6', stroke='#fff6c4', sw=7); s.path('M8 98Q11 95 13 92', stroke='#fff6c4', sw=7)
        s.raw('<ellipse cx="0" cy="0" rx="58" ry="114" fill="none" stroke="#fff3bd" stroke-width="7"/><path d="M-6 -113.6A58 114 0 0 0 -6 113.6" fill="none" stroke="#ffffff" stroke-width="7"/>')
        s.path('M-52 0H14', stroke='#3b2f80', sw=8); s.path('M-52 -2H10', stroke='#8f7bff', sw=2.6)
        s.rect(2, -13, 40, 26, '#8f7bff', r=13); s.path('M2 2H42Q41 13 29 13H15Q4 13 2 2z', '#6a55dd'); s.path('M12 -12V12M20 -13V13M28 -13V13', stroke='#4a38b8', sw=2.6); s.path('M9 -7Q12 -10 17 -10', stroke='#d8d0ff', sw=3)
def boots(x, y, k):
    with s.at(x, y, k):
        for m in (-1, 1):
            a = 40 * m; f = 1 if m > 0 else -1
            s.path(f'M{a-13} 113h26v16h-26z', '#fff1d8'); s.path(f'M{a-13} 119h26', stroke='#ffb347', sw=3.4)
            s.path(rel([('M', a - 15 * f, 126), ('L', a + 14 * f, 126), ('Q', a + 14 * f, 140, a + 20 * f, 145), ('Q', a + 36 * f, 149, a + 36 * f, 162), ('L', a - 17 * f, 162), ('Q', a - 19 * f, 144, a - 15 * f, 126), 'Z']), '#b8642f'); s.path(rel([('M', a + 14 * f, 126), ('Q', a + 14 * f, 140, a + 20 * f, 145), ('Q', a + 36 * f, 149, a + 36 * f, 162), ('L', a + 12 * f, 162), ('Q', a + 14 * f, 150, a + 4 * f, 142), ('L', a + 4 * f, 126), 'Z']), '#94472a')
            s.rect(a - 17, 122, 34, 7, '#e09a4e', r=3.5); s.path(f'M{a-2*f} 135l{13*f} -2M{a+1*f} 141l{14*f} -2M{a+5*f} 147l{14*f} -1', stroke='#ffd23f', sw=3.2); s.rect(min(a - 20 * f, a + 39 * f), 160, 59, 8, '#fff1d8', r=4); s.rect(min(a - 20 * f, a + 39 * f), 165, 59, 4, '#4a2a4a', r=2)
def headphones(x, y, k):
    with s.at(x, y, k):
        s.path('M-106 -14C-116 -152 116 -152 106 -14', stroke='#2f2470', sw=19); s.path('M-106 -14C-116 -152 116 -152 106 -14', stroke='#6a55dd', sw=9); s.path('M-70 -98C-36 -122 36 -122 70 -98', stroke='#ffc93c', sw=22); s.path('M-66 -101C-34 -122 20 -125 44 -115', stroke='#ffe788', sw=5)
        for m in (-1, 1):
            s.rect(-104 if m < 0 else 88, -44, 16, 74, '#2f2470', r=8); s.rect(-130 if m < 0 else 100, -52, 30, 90, '#ffc93c' if m < 0 else '#f3a52e', r=14); s.rect(-130 if m < 0 else 116, -40, 14, 66, '#ffe788' if m < 0 else '#d9822a', r=7); s.circle(-115 if m < 0 else 113, -7, 8, '#ff5a4e'); s.circle(-117 if m < 0 else 111, -9, 2.6, '#ffc2ba')
def recorder(x, y, k):
    with s.at(x, y, k):
        s.path('M-99 74Q-60 94 0 95T99 74L98 88Q60 108 0 109T-98 88z', '#7a3f2a'); s.path('M-99 74Q-60 94 0 95T99 74', stroke='#c9793f', sw=3)
        s.rect(-54, 72, 108, 46, '#5a4bb0', r=11); s.path('M-54 104V83a11 11 0 0 1 11 -11H43a11 11 0 0 1 11 11V90z', '#7a68dc'); s.rect(-46, 79, 69, 32, '#171040', r=6)
        for i, h in enumerate((6, 12, 19, 10, 24, 16, 26, 12, 20, 8)): s.rect(-42 + i * 6.2, 95 - h / 2, 4, h, ['#5ff0d0', '#ffd23f', '#ff7ab8'][(i // 2) % 3], r=2)
        s.circle(38, 87, 7.5, '#ff5a4e'); s.circle(36, 85, 2.4, '#ffd0c8'); s.rect(30, 100, 16, 4.6, '#ffd23f', r=2.3); s.rect(30, 107.5, 16, 4.6, '#5ff0d0', r=2.3)
CX, CY, CS = 1408, 1788, 262; CK = CS / 200
def chip():
    s.path(f'M{CX-39*CK:.0f} {CY+92*CK:.0f}v{26*CK:.0f}M{CX+39*CK:.0f} {CY+92*CK:.0f}v{26*CK:.0f}', stroke=darken(RED, .2), sw=17 * CK)
    s.ellipse(CX + 8, CY + 164 * CK, 128 * CK, 15 * CK, '#231a55', opacity=.38)
    s.path(f'M1222 1786C1208 1880 1266 1960 1346 1930', stroke='#2f2470', sw=7)
    s.chip(CX, CY, CS, pose='stand', mood='joy', color=RED, shoes='#b8642f', arms=False, shadow=False, look=(-5, -4))
    boots(CX, CY, CK); headphones(CX, CY, CK); recorder(CX, CY, CK)
    s.path(f'M{CX+52*CK:.0f} {CY+92*CK:.0f}C{CX+92*CK:.0f} {CY+110*CK:.0f} {CX+128*CK:.0f} {CY+84*CK:.0f} {CX+116*CK:.0f} {CY+36*CK:.0f}', stroke='#2f2470', sw=7)
    s.arm(CX - .47 * CS, CY + .10 * CS, 1222, 1868, 1220, 1758, CS, RED); dish(1134, 1682, 1.02, 13); s.glove(1220, 1754, CS)
    s.arm(CX + .47 * CS, CY + .11 * CS, 1622, 1852, 1572, 1752, CS, RED); s.glove(1569, 1748, CS)
# ------------------------------------------------------------------ the picture, from back to front
lake(); [boat(*a) for a in ((196, 1338, 15, '#ffd3c2', '#c8455f'), (300, 1356, 22, '#ffcf4a', '#1fb79a'), (118, 1384, 30, '#ff9d86', '#4f5fc0'))]; town(); valley(); upper_creek()
back_wall(); falls(); rim_back(); left_wall(); right_wall(); last_light(); ledge_ferns(); rim_front(); pool(); splash(); shore(); trail()
turf(); library(TX, TY); clocktower(TX, TY); slope_life(); rim_shrubs(); bridge(); hawk(1126, 1130, 1.02, -7)
shelf(); leap(); salmon(716, 1948, .98, -32); choir()
chips_ledge(); fossils(); moss([(1086, 1996, 92), (1652, 1964, 104), (1262, 2090, 78)]); s.raw(''.join(flat_leaf(*a) for a in ((1300, 2058, 74, 'scarlet', 64), (1452, 2094, 68, 'gold', -38), (1664, 2018, 62, 'orange', -120)))); eft(1176, 2050, .95, -8); notebook(1574, 2058, .82, 4)
chip(); chickadee(1160, 1571, .82, 4)
fern(52, 2214, 200, 7, 74, 3); fern(236, 2224, 150, 6, 70, 4); fern(1712, 2232, 172, 6, 62, 5)
s.raw(leaf(150, 2180, 96, 'gold', 30) + leaf(330, 2196, 110, 'scarlet', -24) + leaf(440, 2204, 84, 'amber', 50) + leaf(1010, 2190, 100, 'orange', -40) + leaf(1096, 2206, 88, 'gold', 24))
s.raw(''.join(leaf(*a) for a in ((690, 1612, 26, 'gold', 40), (706, 1700, 22, 'orange', -30), (1262, 1560, 26, 'gold', 24), (1318, 1512, 22, 'scarlet', -50), (1500, 1560, 24, 'amber', 70), (1604, 1640, 28, 'coral', -20), (1236, 1486, 18, 'orange', 10), (1640, 1736, 22, 'gold', 100))))
ink = ''.join(s.out); s.defs = [d for d in s.defs if not d.startswith('<g id="oc-') or f'#{d[7:d.index(chr(34), 7)]}"' in ink]      # leave out shapes that nobody uses
s.save('/home/user/sky-book/art/open-cornell.svg')
