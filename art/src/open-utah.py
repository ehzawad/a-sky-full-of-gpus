import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('utah')
s = Scene('open-utah', u.palette, w=1700, h=2200, title=u.name.replace('\n', ' ') + ' under its GPU sky',
          desc='Winter dusk above Salt Lake City: snowy Wasatch peaks glow pink, a copper museum banded like rock climbs the foothill, the white Park Building faces its loop of old trees, '
               'a red-tailed hawk circles over the wide valley, and Chip skis past two mule deer and a couch built of red sandstone slabs, all under a sky of stars.')
# Viewpoint: the "Living Room", a sandstone lookout on the slope above the museum. West, with the valley and the last light, is on the left;
# the mountains rise on the right. Storybook sizes: the museum and the Park Building are drawn larger than they look from up there.
# Everything below the sky uses its own dice, so the landscape stays the same when the counts change.

# ------------------------------------------------------------------ small drawing helpers
def J(p): return 'L'.join(f'{f1(x)} {f1(y)}' for x, y in p)
def P(*p): return 'M' + J(p) + 'Z'
def sm(p, close=False, start='M'):
    """smooth curve through points"""
    n = len(p); d = f'{start}{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n if close else n - 1):
        a = p[(i - 1) % n] if close or i else p[i]; b = p[i]; c = p[(i + 1) % n]; e = p[(i + 2) % n] if close or i + 2 < n else c
        d += f'C{f1(b[0]+(c[0]-a[0])/6)} {f1(b[1]+(c[1]-a[1])/6)} {f1(c[0]-(e[0]-b[0])/6)} {f1(c[1]-(e[1]-b[1])/6)} {f1(c[0])} {f1(c[1])}'
    return d + ('Z' if close else '')
def ball(x, y, r, ry=None): ry = ry or r; return f'M{f1(x-r)} {f1(y)}a{f1(r)} {f1(ry)} 0 1 0 {f1(2*r)} 0a{f1(r)} {f1(ry)} 0 1 0 {f1(-2*r)} 0Z'
def box(x, y, w, h): return f'M{f1(x)} {f1(y)}h{f1(w)}v{f1(h)}h{f1(-w)}Z'
def along(pts, v):
    """height of a line of points at x = v"""
    for (a, b), (c, e) in zip(pts, pts[1:]):
        if a <= v <= c: return b + (e - b) * (v - a) / ((c - a) or 1)
    return pts[0][1] if v < pts[0][0] else pts[-1][1]
def ugrad(y0, y1, *cols, x0=0, x1=0):
    """gradient in page coordinates, so that many shapes share one light"""
    i = s._id(); st = ''.join(f'<stop offset="{f1(100*k/(len(cols)-1))}%" stop-color="{c}"/>' for k, c in enumerate(cols))
    s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}">{st}</linearGradient>'); return f'url(#{i})'
def symbol(svg): i = s._id('s'); s.defs.append(f'<g id="{i}">{svg}</g>'); return i
def use(i, x, y, k=1, rot=0, flip=False, op=None):
    return f'<use href="#{i}" transform="translate({f1(x)} {f1(y)})' + (f' rotate({f1(rot)})' if rot else '') + (f' scale({-k if flip else k:.3g} {k:.3g})' if k != 1 or flip else '') + '"' + (f' opacity="{op}"' if op else '') + '/>'

# ------------------------------------------------------------------ sky, stars, title
HZ = 1300                                # the valley horizon, far to the west
KEY = [(0, '#110a3c'), (260, '#1c1156'), (540, '#2c1a70'), (800, '#452382'), (960, '#5d2888'), (1080, '#7b2f88'), (1170, '#a03a83'), (1226, '#cb4d78'), (1266, '#f06c66'), (HZ, '#ffa361'), (1340, '#ffce7a'), (2210, '#ffce7a')]
def at_y(y):
    for (a, p), (b, q) in zip(KEY, KEY[1:]):
        if y <= b: return mix(p, q, max(0, (y - a) / (b - a)))
    return KEY[-1][1]
# ridge line of the Wasatch: P = a peak, from which a spur runs down towards us; S = a shoulder; C = a gap
RIDGE = [(430, 1326, 'C'), (486, 1300, 'S'), (520, 1296, 'S'), (566, 1262, 'P'), (598, 1276, 'S'), (624, 1284, 'C'), (668, 1236, 'S'), (690, 1230, 'S'), (724, 1192, 'P'), (752, 1206, 'S'), (792, 1232, 'C'),
         (836, 1160, 'S'), (858, 1152, 'S'), (896, 1106, 'P'), (922, 1118, 'S'), (944, 1142, 'S'), (974, 1154, 'C'), (1020, 1086, 'S'), (1048, 1070, 'S'), (1094, 1012, 'P'), (1112, 1020, 'S'), (1130, 1042, 'S'), (1154, 1050, 'C'),
         (1190, 1006, 'S'), (1214, 996, 'S'), (1250, 956, 'P'), (1272, 976, 'S'), (1290, 1008, 'S'), (1318, 1024, 'S'), (1352, 1070, 'C'), (1386, 1036, 'S'), (1404, 1032, 'S'), (1430, 1004, 'P'), (1456, 1030, 'S'), (1474, 1066, 'S'), (1508, 1092, 'C'),
         (1548, 1052, 'S'), (1572, 1046, 'S'), (1606, 1016, 'P'), (1630, 1030, 'S'), (1648, 1060, 'S'), (1676, 1078, 'C'), (1722, 1024, 'S'), (1764, 996, 'P')]
BACK = [(300, 1334, 'C'), (372, 1306, 'S'), (452, 1276, 'P'), (500, 1290, 'C'), (560, 1238, 'S'), (606, 1212, 'P'), (640, 1226, 'S'), (676, 1232, 'C'), (740, 1160, 'S'), (790, 1122, 'P'), (816, 1140, 'S'), (850, 1150, 'C'), (930, 1072, 'S'), (968, 1056, 'P'), (1004, 1086, 'C'),
        (1100, 1030, 'S'), (1160, 996, 'P'), (1210, 1040, 'C'), (1300, 1000, 'S'), (1342, 978, 'P'), (1366, 992, 'S'), (1400, 1024, 'C'), (1470, 1000, 'S'), (1516, 968, 'P'), (1548, 990, 'S'), (1590, 1016, 'C'), (1640, 984, 'S'), (1690, 958, 'P'), (1730, 984, 'C')]
RID, BCK = [[(a, b) for a, b, _ in q] for q in (RIDGE, BACK)]
HX, HY, HK, HR = 318, 1090, .92, 28       # the hawk: place, size, tilt
sk = [(x, min(1188, along(RID, x) - 14 if x >= 430 else 9999, along(BCK, x) - 12 if x >= 300 else 9999)) for x in range(0, 1701, 10)]
s.opener(u.rank, u.name, u.counts, skyline=sk, sky=[at_y(k * 2204 / 64 - 2) for k in range(65)], avoid=[(HX - 246, HY - 172, 226, 196), (HX - 138, HY - 112, 248, 270), (HX + 60, HY - 72, 190, 200)])
# faint layers in the sky, like bands in canyon rock; they lie behind the stars and flow up towards the peaks
def flow(v, x): t = x / 1700; return v - (96 + (v - 520) * .13) * t + 27 * math.sin(t * 5 + v / 170) + 9 * math.sin(t * 11 + v / 90)
lay = ''; LV = [548, 610, 676, 716, 772, 846, 884, 940, 1002, 1032, 1086, 1130, 1166, 1200, 1226]
for i in range(0, len(LV) - 1, 2):
    a, b = [[(x, flow(v, x)) for x in range(-20, 1741, 110)] for v in LV[i:i+2]]
    lay += f'<path d="{sm(a)}{sm(b[::-1], start="L")}Z" fill="#ff6d9c" opacity="{.05+.0125*i:.3f}"/>'
s.out.insert(1, lay)

# ------------------------------------------------------------------ far west: Oquirrh Mountains, Great Salt Lake with Antelope Island, city lights
s.path('M-5 1312V1236L34 1222L70 1234L104 1226L146 1248L186 1254L228 1276L268 1286L300 1300V1312Z', '#b9548f'); s.path('M34 1222L70 1234L104 1226L146 1248L186 1254L228 1276L268 1286L300 1300L250 1300L214 1288L176 1284L140 1264L112 1262L92 1246L60 1254Z', '#8a3f90')
s.path('M330 1300L372 1284L404 1286L436 1272L470 1280L506 1276L548 1290L600 1300Z', '#a34c92'); s.path('M436 1272L470 1280L506 1276L548 1290L600 1300H486L462 1290Z', '#7d3b8d')
s.path('M-5 1298H820V1322H-5Z', '#ffe2a0'); s.path('M-5 1308Q160 1300 300 1306T820 1310V1326H-5Z', '#ffc987'); s.path(''.join(box(x, y, w, 2.6) for x, y, w in ((60, 1302, 90), (210, 1304, 130), (384, 1302, 120), (150, 1310, 70), (330, 1311, 110))), '#fff3c9')

# ------------------------------------------------------------------ the Wasatch at last light
# A little terrain model: every ridge line is a tent with a side that faces the light (left) and a side that does not.
# Each point of the mountain belongs to the tallest tent above it; the borders between bright and dark sides become the shapes.
import numpy as np
def trace(F, x0, y0, st, tol=1.6, small=60):
    """outlines of F > 0 on a grid (marching squares), made simple; returns one path"""
    F = np.pad(F, 1, constant_values=-1e3); S = F > 0; E = {}
    def cut(a, b):                                       # crossing between two neighbouring grid points
        (i, j), (k, l) = a, b; p, q = F[i, j], F[k, l]; t = min(.98, max(.02, p / (p - q))); return ((j + (l - j) * t - 1) * st + x0, (i + (k - i) * t - 1) * st + y0)
    idx = np.argwhere((S[:-1, :-1].astype(int) + S[1:, :-1] + S[:-1, 1:] + S[1:, 1:]) % 4 != 0)
    for i, j in idx:
        c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; v = [bool(S[a]) for a in c]; e = [(c[k], c[(k + 1) % 4]) for k in range(4) if v[k] != v[(k + 1) % 4]]
        ins = [e[k] for k in range(len(e)) if v[c.index(e[k][0])]]; outs = [q for q in e if q not in ins]       # walk with the inside on one hand
        if len(ins) == 2 and c.index(ins[0][0]) == 0: outs = outs[::-1]
        for a, b in zip(ins, outs): E.setdefault(tuple(sorted(b)), []).append(tuple(sorted(a)))
    pos = {}
    def xy(e):
        if e not in pos: a, b = e; pos[e] = cut(a, b) if S[a] else cut(b, a)
        return pos[e]
    out = ''
    while E:
        k0 = next(iter(E)); loop = [k0]; k = k0
        while True:
            nx = E[k].pop()
            if not E[k]: del E[k]
            if nx == k0 or nx not in E: break
            loop.append(nx); k = nx
        q = [xy(e) for e in loop]
        ar = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1]))) / 2
        if ar < small: continue
        def dp(p):
            if len(p) < 3: return p
            (ax, ay), (bx, by) = p[0], p[-1]; L = math.hypot(bx - ax, by - ay) or 1e-6
            d = [abs((x - ax) * (by - ay) - (y - ay) * (bx - ax)) / L if (ax, ay) != (bx, by) else math.hypot(x - ax, y - ay) for x, y in p]; m = max(range(len(p)), key=lambda t: d[t])
            return dp(p[:m + 1])[:-1] + dp(p[m:]) if d[m] > tol else [p[0], p[-1]]
        h = len(q) // 2; q = dp(q[:h + 1])[:-1] + dp(q[h:] + q[:1])[:-1]
        if len(q) > 2: out += P(*q)
    return out
def range_(ridge, base, seed, fan=.3, cx=1230, st=3, k=.0075, spread=1.0, sub=5, tol=3.4, small=150):
    """ridge: (x, y, kind). Returns the paths of tones 1..3 (soft light, shade, deep shade); tone 0 is the whole mountain"""
    r = random.Random(seed); SEG = []                    # x0, y0, z0, x1, y1, z1, tone of its left side, tone of its right side
    def tone(dx, dy, side):
        L = math.hypot(dx, dy) or 1; nx, ny = (-dy / L * side, dx / L * side); v = -.86 * nx - .32 * ny      # which way this side leans
        return 0 if v > .72 else 1 if v > 0 else 2 if v > -.905 else 3
    def add(a, b, za, zb):
        dx, dy = b[0] - a[0], b[1] - a[1]; SEG.append((*a, za, *b, zb, tone(dx, dy, 1), tone(dx, dy, -1)))
    def spur(p, q, n, amp, z0, z1, lev):
        pts = [p]; s0 = r.choice((-1, 1))
        for i in range(1, n + 1):
            t = i / n; w = amp * (s0 if i % 2 else -s0) * r.uniform(.4, 1) * (0 if i == n else 1); pts.append((p[0] + (q[0] - p[0]) * t + w, p[1] + (q[1] - p[1]) * t + r.uniform(-.2, .2) * abs(amp)))
        for i, (a, b) in enumerate(zip(pts, pts[1:])): add(a, b, z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n)
        if lev:
            H = q[1] - p[1]
            for i in range(1, n):
                for sd in ((-1, 1) if lev == 2 else (r.choice((-1, 1)),)):
                    if r.random() < .16: continue
                    t = i / n; ang = math.radians(r.uniform(24, 46)) * spread; ln = H * (1 - t * .55) * r.uniform(.30, .52) * (1 if lev == 2 else .8); a = pts[i]
                    lean = math.atan2(q[0] - p[0], H) * .5; b = (a[0] + math.sin(sd * ang + lean) * ln, a[1] + math.cos(sd * ang + lean) * ln)
                    zz = z0 + (z1 - z0) * t; spur(a, b, 3 if lev == 2 else 2, amp * .5, zz - .02, zz * .18 - .06, lev - 1)
    for (a, b, ka), (c, d, kc) in zip(ridge, ridge[1:]):
        z = {'P': 1, 'S': .86, 'C': .72}; SEG.append((a, b, z[ka], c, d, z[kc]) + ((0 if d < b else 2,) * 2))
    for x, y, q in ridge:
        if q == 'P': spur((x, y), (x + (x - cx) * fan + r.uniform(-10, 50), base + 20), sub + 1, 15, 1.0, .5, 2)
    x0, x1 = ridge[0][0] - 60, min(1716, ridge[-1][0] + 10); y0 = min(y for _, y, _ in ridge) - 6
    X, Y = np.meshgrid(np.arange(x0, x1, st, float), np.arange(y0, base, st, float)); H = np.full((4,) + X.shape, -1e3)
    for ax, ay, za, bx, by, zb, tl, tr in SEG:
        dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy or 1e-6; t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L2, 0, 1); px, py = X - ax - t * dx, Y - ay - t * dy
        dist = np.hypot(px, py); sg = (dx * (Y - ay) - dy * (X - ax)) / math.sqrt(L2); z = za + (zb - za) * t - k * dist
        if tl == tr: H[tl] = np.maximum(H[tl], z)
        else:
            H[tl] = np.maximum(H[tl], z - 2 * k * np.maximum(0, -sg)); H[tr] = np.maximum(H[tr], z - 2 * k * np.maximum(0, sg))
    RL = [(x, y) for x, y, _ in ridge]; top = np.array([along(RL, x) for x in X[0]]); inside = Y - top[None, :]
    F = [(H[c:].max(0) - H[:c].max(0)) * 100 for c in (1, 2, 3)]; near = inside + 9      # a little past the outline, which clips the rest
    for c in (1, 2): F[c - 1] = np.minimum(F[c - 1], (H[c] - H[c + 1:].max(0)) * 100 + 3)        # a tone reaches only a little way under the next one, so that no hairline of it shows
    return P(*RL, (x1 + 40, base), (x0, base)), [trace(np.minimum(f, near), x0, y0, st, tol, small) for f in F]
def mountains(rng, base_col, cols):
    full, tones = rng; cp = s.clip(f'<path d="{full}"/>'); s.path(full, base_col); s.raw(f'<g clip-path="{cp}">')
    for d, c in zip(tones, cols): s.path(d, c)
    s.raw('</g>')
T0 = ugrad(960, 1400, '#fff3dc', '#ffd9b4', '#ffaf94', '#f2808a', '#c95c92'); T1 = ugrad(960, 1400, '#ffd2b8', '#ffab9c', '#f27f92', '#cf5f96', '#a44a94')
T2 = ugrad(960, 1400, '#a591ee', '#8a6fd8', '#7352bd', '#5e3da0', '#4d2f8a'); T3 = ugrad(960, 1400, '#7d62cb', '#694bb6', '#56399c', '#472c86', '#3d2476')
B0 = ugrad(960, 1320, '#ffc9bd', '#f796a4', '#d06ba2', '#a9549c'); B1 = ugrad(960, 1320, '#f4a3ae', '#dd7ca6', '#b95fa2', '#964c98'); B2 = ugrad(960, 1320, '#7f61c6', '#6d4db2', '#5d3f9e', '#50348c')
mountains(range_(BACK, 1420, 21, sub=3), B0, (B1, B2, B2)); mountains(range_(RIDGE, 1470, 4), T0, (T1, T2, T3))

# ------------------------------------------------------------------ the valley floor and Salt Lake City
s.path('M-5 1318Q120 1312 250 1317T520 1318T900 1322V1700H-5Z', ugrad(1316, 1640, '#ffa878', '#f0807e', '#c95b8c', '#9a4793', '#7a3a8c'))
g = random.Random(4); h1 = h2 = h3 = ''
for k in range(46):                                      # long flat bands of haze, trees and roofs
    t = g.random() ** 1.3; y = 1324 + 190 * t; w = (60 + 240 * t) * g.uniform(.5, 1.2); x = g.uniform(-60, 860); hh = 2.5 + 6 * t; d = f'M{f1(x)} {f1(y)}q{f1(w/2)} {f1(-hh)} {f1(w)} 0q{f1(-w/2)} {f1(hh)} {f1(-w)} 0Z'
    if k % 3 == 0: h1 += d
    elif k % 3 == 1: h2 += d
    else: h3 += d
s.path(h1, '#ffbf8e', opacity=.55); s.path(h2, '#a14a92', opacity=.5); s.path(h3, '#e0708a', opacity=.6)
# street grid: rows of lamps running west to the horizon, and cross streets
lm = lm2 = ''
VPX, VPY = 214, 1300
for i in range(-9, 17):
    X = 300 + i * 74 + (22 if i % 2 else 0)
    for j in range(26):
        t = (j + .5) / 26; y = VPY + 20 + 175 * t ** 1.7; f = (y - VPY) / 190; x = VPX + (X - VPX) * f
        if not -10 < x < 900 or g.random() < .3: continue
        w = 1.8 + 3.6 * f; d = f'M{f1(x)} {f1(y)}h{f1(w)}v{f1(w*.62)}h{f1(-w)}Z'
        if g.random() < .7: lm += d
        else: lm2 += d
s.path(lm, '#ffeaa0'); s.path(lm2, '#ff8f5e')
def tower(x, y, w, h, c='#8a3f92', top=None, seed=0):
    """city tower at dusk: bright side left, shaded side right, a few lit windows"""
    r = random.Random(f'{x}{seed}'); L = x - w / 2; s.rect(L, y - h, w, h, c); s.rect(L, y - h, w * .34, h, mix(c, '#ff9a86', .62))
    if top == 'point': s.path(P((L, y - h + .5), (x - w * .1, y - h - w * .5), (L + w, y - h + .5)), mix(c, '#ffb59a', .3))
    if top == 'step': s.rect(L + w * .22, y - h - w * .28, w * .56, w * .3, c); s.rect(L + w * .22, y - h - w * .28, w * .2, w * .3, mix(c, '#ff9a86', .62))
    if top == 'slant': s.path(P((L, y - h + .5), (L, y - h - w * .34), (L + w, y - h + .5)), mix(c, '#ff9a86', .5))
    n = max(2, int(w / 6.5)); m = max(3, int(h / 8.4)); d = ''
    for i in range(n):
        for j in range(m):
            if r.random() < .46: d += box(L + w * (i + .28) / n, y - h + 4 + (h - 5) * j / m, w / n * .5, 3.8)
    s.path(d, '#ffe58f')
for a in ((92, 1382, 22, 34), (118, 1384, 18, 50, '#7a3a90'), (140, 1386, 24, 64, '#8a3f92', 'step'), (164, 1388, 20, 46, '#6f368a'), (187, 1390, 26, 86, '#7a3a90', 'point'), (214, 1389, 22, 58, '#8a3f92', 'slant'), (238, 1392, 28, 78, '#6f368a'), (264, 1390, 20, 50, '#8a3f92'),
          (286, 1391, 26, 66, '#7a3a90', 'step'), (312, 1389, 20, 36, '#6f368a'), (334, 1387, 24, 28, '#8a3f92'), (62, 1381, 18, 22, '#7a3a90'), (360, 1386, 18, 20, '#7a3a90')): tower(*a)
def belt(y, x1, col, seed, lo, hi, tail):
    """a strip of trees and low roofs across the valley, fading out to the right, with a few lamps"""
    r = random.Random(seed); x = -20; d = f'M-20 {y+tail}V{y}'; up = ''
    while x < x1:
        w = r.uniform(8, 22); f = 1 if x < x1 * .7 else max(.1, (x1 - x) / (x1 * .3)); hh = r.uniform(lo, hi) * f
        d += f'V{f1(y-hh)}h{f1(w)}' if r.random() < .45 else f'V{f1(y-hh*.6)}a{f1(w/2)} {f1(hh*.7+3)} 0 0 1 {f1(w)} 0'; x += w
        if r.random() < .5: up += box(x - w * r.uniform(.3, .8), y + r.uniform(1, tail * .5), 3.4, 2.6)
    s.path(d + f'V{y}Q{f1(x1*.6)} {y+tail} -20 {y+tail}Z', col); s.path(up, '#ffe58f')
belt(1392, 760, '#8d4796', 7, 3, 12, 18); belt(1436, 640, '#7d3f92', 8, 4, 14, 22); belt(1484, 560, '#6c3790', 9, 5, 17, 34)
def capitol(x, y, k):
    """the Utah State Capitol on its hill: long colonnade, tall drum, copper dome"""
    with s.at(x, y, k):
        s.path('M-120 6Q-70 -14 0 -17T124 6Z', '#7d3f92'); s.rect(-60, -44, 120, 30, '#ffe3c6'); s.rect(28, -44, 32, 30, '#dba4bd'); s.path(''.join(box(-55 + i * 9.2, -39, 4, 21) for i in range(12)), '#a35a8c'); s.rect(-64, -48, 128, 5, '#fff3e0'); s.rect(-64, -16, 128, 5, '#fff3e0')
        s.rect(-23, -58, 46, 11, '#ffe3c6'); s.rect(-19, -78, 38, 20, '#ffe3c6'); s.rect(7, -78, 12, 20, '#dba4bd'); s.path(''.join(box(-15 + i * 7.2, -75, 3.4, 15) for i in range(5)), '#a35a8c'); s.rect(-22, -81, 44, 4, '#fff3e0')
        s.path('M-19 -81C-19 -104 -8 -110 0 -111C8 -110 19 -104 19 -81Z', '#ef8a52'); s.path('M4 -110C10 -108 19 -103 19 -81H9Q12 -98 4 -110Z', '#b84c48'); s.path('M-12 -86Q-12 -99 -4 -104', stroke='#ffd08e', sw=3.4); s.rect(-3.4, -121, 6.8, 12, '#fff3e0')
capitol(494, 1402, .82)

# ------------------------------------------------------------------ a wild red-tailed hawk circling over the valley, seen from below
def hawk(X, Y, k, rot):
    """head points up at rot = 0; about 480 units from wing tip to wing tip at k = 1"""
    CR1, CR2, BR, BR2, INK, RUST = '#fff0d8', '#f3c9b2', '#8a4a3f', '#5b2c48', '#3a1c44', '#ff6a36'
    with s.at(X, Y, k, rot):
        # tail: seven broad feathers, a dark band, pale tips
        fan = [(math.radians(a)) for a in (-37, -25, -12.500, 0, 12.500, 25, 37)]; tx, ty = 0, 52
        for i in (0, 6, 1, 5, 2, 4, 3):
            a = fan[i]; L = 112 - abs(i - 3) * 3; q = lambda l, w: (tx + math.sin(a) * l + math.cos(a) * w, ty + math.cos(a) * l - math.sin(a) * w); c = [RUST, '#f0562e', '#ff7d42'][i % 3] if i < 4 else ['#e0492c', '#d63f2c', '#c9382e'][i % 3]
            s.path(P(q(0, -5), q(L * .9, -15), q(L, -11), q(L + 4, 0), q(L, 11), q(L * .9, 15), q(0, 5)), c)
            s.path(P(q(L * .80, -14), q(L * .88, -15), q(L * .88, 15), q(L * .80, 14)), '#7a2338'); s.path(P(q(L * .95, -13), q(L, -11), q(L + 4, 0), q(L, 11), q(L * .95, 13)), '#ffe6cc')
            s.path(f'M{f1(q(10,0)[0])} {f1(q(10,0)[1])}L{f1(q(L*.78,0)[0])} {f1(q(L*.78,0)[1])}', stroke='#b8332c', sw=2.4)
        for sg in (-1, 1):
            m = lambda pts: [(sg * x, y) for x, y in pts]; near = sg < 0          # the left wing takes the last light
            A, B, Cc = (CR1, '#ffd9b4', '#ffb98a') if near else ('#dcb6da', '#c698cf', '#a878bd')
            # five long finger feathers
            for tipx, tipy, bx, by, w in ((262, -46, 168, -50, 13), (274, -14, 170, -34, 13), (264, 16, 168, -16, 13), (242, 42, 162, 0, 13), (214, 60, 152, 12, 13)):
                L = math.hypot(tipx - bx, tipy - by); ux, uy = (tipx - bx) / L, (tipy - by) / L; pt = lambda l, v: (bx + ux * l - uy * v, by + uy * l + ux * v)
                s.path('M' + J(m([pt(0, -w * .7), pt(L * .55, -w * .62)])) + 'Q' + J(m([pt(L * .95, -w * .5)])) + ' ' + J(m([pt(L, 0)])) + 'Q' + J(m([pt(L * .9, w * .55)])) + ' ' + J(m([pt(L * .5, w * .62)])) + 'L' + J(m([pt(0, w * .7)])) + 'Z', A)
                s.path('M' + J(m([pt(L * .56, -w * .62)])) + 'Q' + J(m([pt(L * .95, -w * .5)])) + ' ' + J(m([pt(L, 0)])) + 'Q' + J(m([pt(L * .9, w * .55)])) + ' ' + J(m([pt(L * .5, w * .62)])) + 'Z', INK)
            # flight feathers with a dark hem
            hem = m([(16, 40), (34, 62), (56, 72), (80, 76), (104, 75), (128, 69), (150, 57), (172, 40)])
            d = f'M{J(m([(14, -40)]))}L{J(m([(176, -44)]))}L{J([hem[-1]])}'
            for a, b in zip(hem[::-1], hem[::-1][1:]): d += f'Q{f1((a[0]+b[0])/2)} {f1((a[1]+b[1])/2+13)} {f1(b[0])} {f1(b[1])}'
            s.path(d + 'Z', A)
            d = f'M{J([hem[-1]])}'
            for a, b in zip(hem[::-1], hem[::-1][1:]): d += f'Q{f1((a[0]+b[0])/2)} {f1((a[1]+b[1])/2+13)} {f1(b[0])} {f1(b[1])}'
            s.path(d + 'L' + J([(x * .985, y - 11) for x, y in hem]) + 'Z', BR2)
            s.path(''.join(f'M{J(m([(24+i*18, 8-i*1.500)]))}L{J([(hem[min(7,i)][0]*.99, hem[min(7,i)][1]-12)])}' for i in range(7)), stroke=Cc, sw=3)
            s.path('M' + J(m([(30, 38), (60, 48), (92, 52), (122, 49)])), stroke=Cc, sw=5, dash='9 7', cap='butt')
            # wing lining, warm and speckled, with the dark bar along the front edge that marks this hawk
            s.path('M' + J(m([(10, -44)])) + 'Q' + J(m([(60, -66)])) + ' ' + J(m([(106, -92)])) + 'Q' + J(m([(150, -84)])) + ' ' + J(m([(178, -58)])) + 'Q' + J(m([(150, -22)])) + ' ' + J(m([(110, -4)])) + 'Q' + J(m([(60, 14)])) + ' ' + J(m([(12, 18)])) + 'Z', B)
            s.path('M' + J(m([(10, -46)])) + 'Q' + J(m([(60, -68)])) + ' ' + J(m([(106, -94)])) + 'Q' + J(m([(116, -92)])) + ' ' + J(m([(114, -80)])) + 'Q' + J(m([(72, -46)])) + ' ' + J(m([(18, -26)])) + 'Z', BR if near else BR2)
            s.path('M' + J(m([(106, -94)])) + 'Q' + J(m([(152, -86)])) + ' ' + J(m([(182, -58)])) + 'L' + J(m([(172, -50)])) + 'Q' + J(m([(146, -74)])) + ' ' + J(m([(108, -82)])) + 'Z', '#ffe9cf' if near else '#b98cc6')
            s.path('M' + J(m([(140, -46)])) + 'q' + J([(sg * 14, 6)]) + ' ' + J([(sg * 8, 22)]) + 'q' + J([(sg * -14, -4)]) + ' ' + J([(sg * -8, -22)]) + 'Z', BR2)
            s.path(''.join(f'M{J(m([(x, y)]))}l{f1(sg*3)} 7' for x, y in ((40, -20), (58, -28), (76, -36), (94, -48), (50, -4), (70, -14), (90, -24), (110, -36), (34, 4), (126, -30))), stroke=Cc, sw=5)
        # body, belly band, hood
        s.path('M-24 -44C-34 -10 -26 40 -9 74H9C26 40 34 -10 24 -44C16 -62 -16 -62 -24 -44Z', CR1); s.path('M4 -54C18 -54 24 -48 25 -42C34 -10 26 40 9 74H0C16 30 18 -20 4 -54Z', CR2)
        s.path('M-19 6l4 16M-10 2l3 18M0 4l0 18M10 2l-3 18M19 6l-4 16M-14 28l4 14M-3 28l1 14M8 28l-3 14', stroke=BR, sw=6)
        s.path('M-8 74L-13 92M8 74L13 92', stroke='#ffc14d', sw=5)
        s.path('M-24 -46C-26 -74 -18 -96 2 -102C22 -104 30 -88 28 -72C27 -58 25 -52 23 -46C10 -36 -12 -36 -24 -46Z', BR); s.path('M8 -101C24 -101 30 -88 28 -72C27 -58 25 -52 23 -46Q16 -40 8 -39Q20 -70 8 -101Z', BR2)
        s.path('M18 -98C30 -106 42 -102 45 -86C40 -88 35 -86 31 -82Z', '#3b2f52'); s.path('M14 -99C22 -106 32 -104 34 -95L27 -83Z', '#ffc14d'); s.circle(14, -86, 5.4, '#ffe14d'); s.circle(15, -86.5, 3.2, INK); s.path('M5 -94L20 -92', stroke=INK, sw=3.4)
        s.path('M-8 -44Q2 -34 14 -42L10 -52Q2 -48 -4 -53Z', CR1)

hawk(HX, HY, HK, HR)

# ------------------------------------------------------------------ the museum: copper bands like layers of rock, stepping up the hill
SNOW, SNOW3 = '#fff4ee', '#c9b0ea'               # snow in light and in shade
COP = [('#d4603a', ['#f89650', '#f28746', '#ffa95c', '#ee7c41', '#f28746'], ['#ffca78', '#ffdd94', '#ffbb68'], ['#c9553a', '#b84b40', '#d4633c']),      # facets from bright to dark: base, bands, bright bands, dark bands
       ('#b0463c', ['#e67a41', '#dc6c3d', '#ee8c4b', '#e2743f'], ['#ffb964', '#ffcb7c'], ['#a83f42', '#943848', '#b84c3e']),
       ('#8c3346', ['#c8593e', '#ba4d41', '#d36a45', '#c25440'], ['#ee9a57', '#f2ab62'], ['#87314c', '#742a50', '#98394a']),
       ('#672550', ['#9c3d4b', '#8c354d', '#ac4c49', '#94394c'], ['#cf7a50'], ['#5e2453', '#511f51', '#6f2a52'])]
def copper(ridge, seams, edge, ground, seed, first=0, slots=()):
    """one copper mass. ridge: top line; seams: (x at the top, x at the ground) between facets; edge: outline of the visible part; slots: long windows (from x, to x, band, panes)"""
    r = random.Random(seed); top = lambda x: along(ridge, x); x0, x1 = ridge[0][0], ridge[-1][0]; cp = s.clip(f'<path d="{P(*edge)}"/>')
    row = lambda x, v: top(x) * (1 - v) + ground * v; V = [0]; H = ground - min(y for _, y in ridge)
    while V[-1] < 1: V.append(V[-1] + r.choice((7, 10, 10, 13, 13, 17, 20)) / H)
    s.raw(f'<g clip-path="{cp}">'); out = {}; cuts = [(x0 - 60, x0 - 60)] + list(seams) + [(x1 + 60, x1 + 60)]
    for f, ((a0, a1), (b0, b1)) in enumerate(zip(cuts, cuts[1:])):
        base, tones, hi, low = COP[min(3, f + first)]; X = lambda a, b, v: a + (b - a) * v
        ys = sorted({ridge[i][0] for i in range(len(ridge)) if a0 < ridge[i][0] < b0} | {a0, b0}); s.path(P(*[(x, top(x)) for x in ys], (b1, ground), (a1, ground)), base)
        for v0, v2 in zip(V, V[1:]):
            v1 = v2 - 2.2 / H; L, R_ = X(a0, a1, v0), X(b0, b1, v0); x = L; last = None
            while x < R_ - 1:
                e = min(R_, x + r.choice((60, 90, 140, 200, 280)) * r.uniform(.8, 1.25)); e = R_ if R_ - e < 30 else e; q = r.random(); c = r.choice(hi if q < .16 else low if q < .36 else tones)
                if c == last: c = r.choice(tones)
                last = c; q0 = (a1 - a0) * (v1 - v0) if x == L else 0; q1 = (b1 - b0) * (v1 - v0) if e == R_ else 0; mm = [m for m, _ in ridge if x + 6 < m < e - 6]
                out.setdefault(c, []).append(P((x, row(x, v0)), *[(m, row(m, v0)) for m in mm], (e, row(e, v0)), (e + q1, row(e, v1)), *[(m, row(m, v1)) for m in mm[::-1]], (x + q0, row(x, v1)))); x = e
    for c, d in out.items(): s.path(''.join(d), c)
    for a, b, i, n in slots:
        v, w = V[i], V[i + 1] - 2.2 / H; s.path(P((a, row(a, v)), (b, row(b, v)), (b, row(b, w)), (a, row(a, w))), '#ffe58a')
        s.path(''.join(f'M{f1(a+(b-a)*j/n)} {f1(row(a+(b-a)*j/n, v))}V{f1(row(a+(b-a)*j/n, w))}' for j in range(1, n)), stroke='#d9843c', sw=2.2)
    s.path(''.join(f'M{f1(a)} {f1(top(a))}L{f1(b)} {f1(ground)}' for a, b in seams), stroke='#5e2145', sw=3.4); s.path(''.join(f'M{f1(a+3)} {f1(top(a))}L{f1(b+3)} {f1(ground)}' for a, b in seams), stroke='#ffb870', sw=1.8, opacity=.7)
    s.raw('</g>')
def snowcap(pts, h, seed, col=SNOW, under=SNOW3, drip=4):
    """a pillow of snow along a roof line (left to right)"""
    r = random.Random(seed); n = max(4, int((pts[-1][0] - pts[0][0]) / 26)); xs = [pts[0][0] + (pts[-1][0] - pts[0][0]) * k / n for k in range(n + 1)]; Y = lambda x: along(pts, x)
    up = [(xs[0] - 3, Y(xs[0]) + 2)] + [(x, Y(x) - h * r.uniform(.75, 1.15)) for x in xs[1:-1]] + [(xs[-1] + 3, Y(xs[-1]) + 2)]
    lo = [(x, Y(x) + drip * r.uniform(.2, 1.4)) for x in xs[::-1]]
    s.path(sm(up) + sm([(a, b + 3) for a, b in lo], start='L') + 'Z', under); s.path(sm(up) + sm([(a, b - 2) for a, b in lo], start='L') + 'Z', col)
def person(x, y, h, coat, skin, legs='#3b2468', hat=None, flip=False, step=True):
    """a small walker; x,y = ground"""
    k = h / 40; f = -1 if flip else 1
    d = f'M{f1(x-3*k*f)} {f1(y-17*k)}L{f1(x-6*k*f)} {f1(y)}M{f1(x+1*k*f)} {f1(y-17*k)}L{f1(x+6*k*f)} {f1(y)}' if step else f'M{f1(x-3*k)} {f1(y-17*k)}V{f1(y)}M{f1(x+3*k)} {f1(y-17*k)}V{f1(y)}'
    s.path(d, stroke=legs, sw=f1(4.6 * k)); s.path(f'M{f1(x-6*k)} {f1(y-14*k)}V{f1(y-26*k)}a{f1(6*k)} {f1(6*k)} 0 0 1 {f1(12*k)} 0V{f1(y-14*k)}Z', coat); s.circle(x + .6 * k * f, y - 35 * k, 5 * k, skin)
    if hat: s.path(f'M{f1(x-5.4*k)} {f1(y-35.6*k)}a{f1(5.6*k)} {f1(6*k)} 0 0 1 {f1(11.6*k)} 0Z', hat)
def allosaurus(x, y, k, col):
    """skeleton in a museum pose, facing right; x,y = ground under the hips; about 170 units long at k = 1"""
    with s.at(x, y, k):
        s.path('M-88 -58Q-64 -40 -34 -52Q-6 -62 22 -66Q34 -70 42 -84', stroke=col, sw=6)                                                   # tail, back, neck
        s.path('M-70 -49l3 -8M-58 -47l2 -9M-46 -49l1 -9M-34 -53l0 -9M-21 -58l-1 -9M-8 -62l-2 -9M5 -64l-1 -9M17 -66l0 -9', stroke=col, sw=3)       # spines
        s.path('M-2 -61Q-6 -44 2 -36M8 -64Q5 -44 13 -36M18 -66Q17 -48 25 -42M27 -68Q28 -56 34 -52', stroke=col, sw=3.4)                          # ribs
        s.path('M-22 -58L-30 -40L-14 -42Z', col); s.path('M-22 -48L-6 -30L-20 -12L-10 -2H4M-26 -46L-32 -26L-44 -12L-38 -2H-26', stroke=col, sw=5.4)     # hips, legs
        s.path('M30 -56L40 -50L36 -42M36 -42l6 2M36 -42l3 6', stroke=col, sw=3.2)
        s.path('M36 -86Q38 -100 54 -100L84 -92Q92 -88 88 -82L58 -80L52 -76L40 -78Z', col); s.path('M50 -75L84 -76L82 -70Q64 -66 48 -70Z', col); s.circle(52, -91, 3.4, '#ffd257'); s.path('M64 -92l8 2l-2 5h-7Z', '#ffd257')
def museum(X, Y, k):
    with s.at(X, Y, k):
        # ---- top gallery
        r3 = [(500, -34), (606, -48), (730, -34), (826, -2), (930, 40)]
        s.path(P((512, 14), (650, 58), (650, 90), (512, 90)), '#d99a74'); s.path(''.join(box(522 + i * 16, 36, 11, 50) for i in range(8)), '#ffe58a'); s.path(P((512, 14), (650, 58), (650, 66), (512, 24)), '#8a3f52')
        copper(r3, [(618, 634), (742, 752)], [(500, -34), (606, -48), (730, -34), (826, -2), (930, 40), (930, 150), (640, 150), (640, 55), (514, 12)], 120, 31, slots=((640, 724, 3, 7),))
        snowcap(r3, 11, 5); s.path(sm([(690, 142), (760, 122), (840, 108), (950, 60)]) + 'V240H690Z', '#cf9fd6')
        # ---- middle gallery
        r2 = [(246, 58), (374, 36), (530, 44), (662, 74), (790, 114), (900, 154)]
        s.path(P((260, 102), (440, 156), (440, 200), (260, 200)), '#e3a67c'); s.path(''.join(box(271 + i * 18, 128, 13, 60) for i in range(9)), '#ffe58a'); s.path(P((260, 102), (440, 156), (440, 165), (260, 113)), '#8a3f52')
        copper(r2, [(384, 404), (546, 558), (676, 676)], [(246, 58), (374, 36), (530, 44), (662, 74), (790, 114), (900, 154), (900, 280), (430, 280), (430, 153), (262, 100)], 240, 32, slots=((566, 664, 5, 8), (424, 522, 7, 8)))
        snowcap(r2, 12, 6); s.path(sm([(640, 262), (704, 236), (770, 220), (850, 208), (960, 170)]) + 'V420H640Z', '#d3a6da'); s.path(sm([(640, 262), (704, 236), (770, 220), (850, 208), (960, 170)]) + sm([(960, 176), (850, 216), (770, 228), (704, 245), (640, 272)], start='L') + 'Z', '#f1d6ea')
        # ---- rooms under the great prow
        s.path(P((14, 226), (206, 310), (206, 376), (14, 376)), '#eeb285'); s.path(''.join(f'M{14+i*12} {f1(228+i*12*.4375)}V375' for i in range(1, 16)), stroke='#cf8c66', sw=2.4, cap='butt')
        s.path(P((14, 226), (206, 310), (206, 323), (14, 240)), '#8f4557'); s.path(P((14, 226), (26, 231), (26, 376), (14, 376)), '#ffd9ab')
        for a, b, n in ((36, 88, 3), (102, 196, 5)): s.rect(a - 4, 326, b - a + 8, 50, '#7a3050'); s.rect(a, 330, b - a, 46, '#ffdf7a'); s.path(''.join(f'M{f1(a+(b-a)*i/n)} 330V376' for i in range(1, n)), stroke='#d9843c', sw=2.4, cap='butt')
        # ---- concrete wall in long boards, terrace windows, great glass wall
        s.path(P((318, 286), (330, 262), (520, 250), (704, 262), (704, 392), (318, 392)), '#f4c39a'); s.path('M332 288H512M328 302H512M324 316H374M322 330H374M320 344H374M319 358H374', stroke='#de9f76', sw=2.6)
        s.rect(374, 322, 138, 66, '#7a3050'); s.rect(378, 326, 130, 62, '#ffd868'); s.path(''.join(f'M{f1(378+i*18.6)} 326V388' for i in range(1, 7)), stroke='#d9843c', sw=2.4)
        G = s._id(); s.defs.append(f'<linearGradient id="{G}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff2b0"/><stop offset=".5" stop-color="#ffda62"/><stop offset="1" stop-color="#ffa84a"/></linearGradient>')
        s.path(P((512, 246), (704, 258), (704, 392), (512, 392)), '#7a3050'); s.path(P((519, 253), (697, 264), (697, 386), (519, 386)), f'url(#{G})')
        allosaurus(603, 387, .98, '#a4483f')
        s.path('M563.500 256V386M608 259V386M652.500 261V386M519 296L697 302M519 341L697 344', stroke='#fff8e0', sw=2.4, opacity=.8)
        # ---- the great prow
        r1 = [(0, 164), (150, 138), (330, 144), (486, 172), (616, 212), (736, 256)]
        copper(r1, [(196, 214), (368, 312), (520, 540)], [(0, 164), (150, 138), (330, 144), (486, 172), (616, 212), (736, 256), (712, 286), (520, 256), (328, 266), (313, 376), (206, 376), (206, 314), (18, 230)], 376, 33, slots=((228, 330, 4, 9), (392, 502, 3, 9), (250, 316, 13, 6)))
        s.path('M0 164L18 230L206 314V376', stroke='#ffe0a8', sw=4.4)
        snowcap(r1, 13, 7)
        s.path('M352 322L536 303', stroke='#5e2145', sw=4); s.path(''.join(f'M{362+i*21} {f1(320.500-i*2.15)}l-9 12h15l7 -13Z' for i in range(8)), '#fff4e2')          # slatted awning

# ------------------------------------------------------------------ trees, each drawn once and planted many times
TEAL, TEAL_D = '#1f8c90', '#125a6c'
def spruce(h, tiers, seed):
    """snow laden spruce, foot at 0,0"""
    r = random.Random(seed); o = f'<rect x="{f1(-h*.022)}" y="{f1(-h*.09)}" width="{f1(h*.044)}" height="{f1(h*.09)}" fill="#5b2a4e"/>'
    def skirt(y, w, hh, n, wob, sag=.0):
        """one tier: point on top, scalloped hem with drooping tips"""
        pts = [(-w + 2 * w * i / n, y - sag * h * (1 - abs(2 * i / n - 1)) + r.uniform(-1, 1) * wob) for i in range(n + 1)]; d = f'M0 {f1(y-hh)}Q{f1(-w*.34)} {f1(y-hh*.34)} {f1(pts[0][0])} {f1(pts[0][1])}'
        for a, b in zip(pts, pts[1:]): d += f'Q{f1((a[0]+b[0])/2)} {f1((a[1]+b[1])/2-h*.034)} {f1(b[0])} {f1(b[1])}'
        return d + f'Q{f1(w*.34)} {f1(y-hh*.34)} 0 {f1(y-hh)}Z', pts
    for i in range(tiers):
        t = i / (tiers - 1); y = -h * (.075 + .70 * t); w = h * (.245 - .175 * t); hh = h * (.36 - .12 * t); n = max(4, 8 - i)
        d, p = skirt(y, w, hh, n, h * .008); o += f'<path d="{d}" fill="{TEAL}"/>'
        o += f'<path d="M0 {f1(y-hh)}Q{f1(w*.34)} {f1(y-hh*.34)} {f1(w)} {f1(p[-1][1])}' + ''.join(f'Q{f1((a[0]+b[0])/2)} {f1((a[1]+b[1])/2-h*.034)} {f1(b[0])} {f1(b[1])}' for a, b in zip(p[::-1], p[::-1][1:]) if b[0] > -w * .12) + f'Z" fill="{TEAL_D}"/>'
        y2, w2 = y - hh * .30, w * .70; m = max(3, n - 2)
        for sg, c in ((-1, SNOW), (1, SNOW3)):               # snow on the boughs
            q = [(sg * w2 * (1 - j / m), y2 + r.uniform(-.012, .012) * h + (0 if j % 2 == 0 else h * .012)) for j in range(m + 1)]
            o += f'<path d="M0 {f1(y-hh)}Q{f1(sg*w2*.3)} {f1(y2-hh*.3)} {f1(q[0][0])} {f1(q[0][1])}' + ''.join(f'Q{f1((a[0]+b[0])/2)} {f1((a[1]+b[1])/2+h*.03)} {f1(b[0])} {f1(b[1])}' for a, b in zip(q, q[1:])) + f'Z" fill="{c}"/>'
    return o
def crown(w, h, cols, seed, wood='#6a3568', arcs=8):
    """old campus tree in winter, foot at 0,0: frosted crown, branches showing through it, snow on the upper left"""
    r = random.Random(seed); dk, md, lt = cols; cy = -h * .62; n = 13; B = [(0, 0, .30)] + [(math.cos(a) * r.uniform(.28, .35), math.sin(a) * r.uniform(.26, .32), r.uniform(.13, .19)) for a in [2 * math.pi * (i + r.uniform(-.25, .25)) / n for i in range(n)]]
    o = f'<path d="' + ''.join(ball(a * w + w * .012, cy + b * h * .86 + w * .02, (c + .008) * w) for a, b, c in B) + f'" fill="{dk}"/><path d="' + ''.join(ball(a * w * .95 - w * .03, cy + b * h * .82 - w * .035, c * w * .86) for a, b, c in B) + f'" fill="{md}"/>'
    lv = ['', '', '', '']
    def br(x, y, a, L, k):
        x2, y2 = x + math.sin(a) * L, y - math.cos(a) * L; lv[k] += f'M{f1(x)} {f1(y)}L{f1(x2)} {f1(y2)}'
        if k < 3:
            for q in ((-.52, .5) if k else (-.62, .02, .6)): br(x2, y2, a + q + r.uniform(-.16, .16), L * r.uniform(.60, .74), k + 1)
    br(0, 0, r.uniform(-.05, .05), h * .33, 0)
    for k, d in enumerate(lv): o += f'<path d="{d}" stroke="{wood}" stroke-width="{f1(w*(.062, .04, .026, .017)[k])}" stroke-linecap="round" fill="none"/>'
    L = ''; U = []
    for _ in range(120):
        if len(U) >= arcs: break
        X, Y, q = r.uniform(-.38, .24) * w, cy + r.uniform(-.33, .12) * h, w * r.uniform(.055, .095)
        if ((X + .06 * w) / (.36 * w)) ** 2 + ((Y - cy + .02 * h) / (.33 * h)) ** 2 > 1 or any(math.hypot(X - a, Y - b) < (q + c) * 1.05 for a, b, c in U): continue
        U.append((X, Y, q)); L += f'M{f1(X-q)} {f1(Y+q*.4)}a{f1(q)} {f1(q)} 0 0 1 {f1(q*1.9)} {f1(-q*.5)}q{f1(-q*.9)} {f1(-q*.1)} {f1(-q*1.9)} {f1(q*.5)}Z'
    return o + f'<path d="{L}" fill="{lt}"/>'
SPR = [symbol(spruce(200, 6, q)) for q in (1, 2, 3)]; SPS = [symbol(spruce(100, 4, q)) for q in (4, 5)]
FRO = [symbol(crown(96, 106, c, q)) for q, c in ((1, ('#a472c6', '#dcb2e2', '#fff2f4')), (2, ('#b377c0', '#efbdd4', '#fff4ee')), (3, ('#9a72cc', '#cfaeea', '#fbeefb')))]; OAK = [symbol(crown(80, 84, ('#8a2f52', '#cf5a44', '#ffa562'), q, '#5a2348')) for q in (4, 5)]

# ------------------------------------------------------------------ foothills in shade, with triangular facets, scrub oak and the old shorelines of Lake Bonneville
H1 = [(388, 1520), (450, 1470), (520, 1430), (610, 1398), (700, 1372), (790, 1334), (880, 1310), (980, 1296), (1080, 1278), (1180, 1246), (1270, 1222), (1370, 1208), (1470, 1186), (1570, 1168), (1660, 1164), (1730, 1172)]
FOOT = []
g = random.Random(31); x = 400; up = False
while x < 1740: FOOT.append((x, along(H1, x) + (g.uniform(-9, -2) if up else g.uniform(5, 13)), 'P' if up else 'C')); x += g.uniform(34, 58); up = not up
F0 = ugrad(1170, 1560, '#c9709f', '#ad5a9f', '#92499b', '#7d3f94'); F1 = ugrad(1170, 1560, '#ae5fa0', '#974f9d', '#804296', '#6f3a8e'); F2 = ugrad(1170, 1560, '#7a4a9f', '#6c4096', '#5e358b', '#532d80'); F3 = ugrad(1170, 1560, '#6a3f93', '#5e3589', '#522c7d', '#482672')
mountains(range_(FOOT, 1720, 23, fan=.28, cx=1100, k=.011, spread=1.15, sub=5, tol=3), F0, (F1, F2, F3))
RF = [(x, y) for x, y, _ in FOOT]; q = [(x, along(H1, x) + 50 + .7 * (along(RF, x) - along(H1, x))) for x in range(430, 1741, 26)]
s.path(sm(q) + sm([(x, y + 3.5 + 2.5 * math.sin(x / 37)) for x, y in q[::-1]], start='L') + 'Z', '#c07db6')          # the shoreline bench, where a trail runs today
def firs(n, seed, x0, x1, d0, d1, col, h0, h1, line=H1):
    """groups of tiny far away firs on a slope, between two depths under its top line"""
    r = random.Random(seed); d = ''
    for _ in range(n):
        x = r.uniform(x0, x1); y = along(line, x) + d0 + (d1 - d0) * r.random() ** .8; m = r.randint(3, 8)
        for k in range(m): h = r.uniform(h0, h1); X = x + (k - m / 2) * h * r.uniform(.30, .62); Y = y + r.uniform(-7, 7); d += f'M{f1(X-h*.3)} {f1(Y)}l{f1(h*.3)} {f1(-h)}l{f1(h*.3)} {f1(h)}Z'
    s.path(d, col)
firs(34, 3, 450, 1700, 40, 170, '#5a317f', 11, 18); firs(40, 5, 440, 1700, 60, 190, '#44246c', 12, 21)

# ------------------------------------------------------------------ the John R. Park Building: white stone, six columns, a stepped attic behind the pediment
W0, W1, W2, W3, W4 = '#fff6e6', '#ffe6cc', '#f3c6b4', '#cf98b4', '#8d5a96'       # stone in last light, from bright to shaded
LAMP, PANE = '#ffd766', '#5a2f73'
def park(X, Y, k):
    with s.at(X, Y, k):
        r = random.Random(3); lit = dim = pil = bars = ''
        def win(x, y, w, h, p=.7):
            nonlocal lit, dim, bars
            if r.random() < p: lit += box(x - w / 2, y, w, h); bars += f'M{f1(x)} {f1(y)}v{f1(h)}M{f1(x-w/2)} {f1(y+h*.36)}h{f1(w)}' if h > 20 else ''
            else: dim += box(x - w / 2, y, w, h)
        # wings, end pavilions
        s.rect(-262, -140, 524, 140, W1); s.rect(-262, -166, 524, 30, W0); s.rect(-262, -166, 524, 4, W2); s.rect(-268, -139, 536, 9, W0); s.rect(-262, -130, 524, 6, W3); s.rect(-262, -28, 524, 28, W2); s.rect(-262, -30, 524, 4, W0)
        for sx in (-1, 1):
            for i in range(7): x = sx * (78 + i * 20); win(x, -118, 12, 40); win(x, -58, 10, 20, .6); (win(x, -18, 8, 9, .4) if i > 1 else None); pil += box(x - 11.6, -124, 3.4, 50) + (box(x + 8.4, -124, 3.4, 50) if i == 6 else '')
        s.path(pil, W0); s.path(box(60, -72, 154, 4) + box(-214, -72, 154, 4), W2)
        for sx in (-1, 1):
            a = 214 if sx > 0 else -268; s.rect(a, -172, 54, 172, W1 if sx < 0 else W2); s.rect(a, -172, 54, 6, W0); s.rect(a - 3, -141, 60, 11, W0); s.rect(a, -130, 54, 5, W3); s.rect(a, -30, 54, 30, W2 if sx < 0 else W3)
            for i in range(3): win(a + 12 + i * 15, -162, 7, 13, .5)
            s.rect(a + 5, -124, 44, 94, W4); win(a + 27, -120, 13, 42, 1); win(a + 27, -62, 13, 28, 1)
            for i in (0, 11, 32, 43): s.rect(a + 2 + i, -126, 7.4, 96, W0); s.rect(a + 6.6 + i, -126, 2.8, 96, W3); s.rect(a + .6 + i, -128, 10.4, 5, W0)
        # stepped attic behind the pediment
        s.rect(-66, -192, 132, 60, W1); s.rect(34, -192, 32, 60, W2); s.rect(-70, -196, 140, 7, W0); s.rect(-58, -212, 116, 18, W1); s.rect(30, -212, 28, 18, W2); s.rect(-62, -217, 124, 7, W0)
        s.path(''.join(ball(-56 + i * 14, -219, 4.4) for i in range(9)), W1); s.rect(-14, -228, 28, 11, '#6d4a86'); s.rect(-18, -231, 36, 5, '#8a63a2')
        # deep porch with lamps, columns two, one, one, two
        s.rect(-66, -130, 132, 92, W4); s.rect(-66, -130, 132, 14, darken(W4, .25))
        for x in (-28, 0, 28): s.rect(x - 8, -118, 16, 36, LAMP); s.path(f'M{x} -118v36M{x-8} -104h16', stroke='#d9843c', sw=2)
        s.path('M-9 -38V-66a9 9 0 0 1 18 0V-38Z', '#ffb84a'); s.path('M0 -75V-38', stroke='#a8553a', sw=2); s.path('M-36 -38V-58a7 7 0 0 1 14 0V-38ZM22 -38V-58a7 7 0 0 1 14 0V-38Z', W3)
        for x in (-59, -44, -15, 15, 44, 59):
            s.rect(x - 5, -128, 10, 92, W0); s.rect(x + 1.6, -128, 3.4, 92, W2); s.rect(x - 8, -131, 16, 6, W0); s.circle(x - 6.4, -126, 2.8, W2); s.circle(x + 6.4, -126, 2.8, W2); s.rect(x - 7, -40, 14, 5, W0)
        s.rect(-74, -143, 148, 13, W0); s.rect(-74, -133, 148, 4, W3); s.path('M-80 -142L0 -178L80 -142Z', W0); s.path('M-60 -145L0 -171L60 -145Z', W2); s.path('M-60 -145L0 -171L0 -145Z', W1)
        # broad stairs between two stone blocks
        s.path('M-72 -36H72L104 0H-104Z', W1); s.path(''.join(f'M{f1(-76-i*6.2)} {f1(-31+i*6.2)}H{f1(76+i*6.2)}' for i in range(5)), stroke=W3, sw=2.4); s.path('M-10 -36L-14 0M10 -36L14 0M-42 -36L-56 0M42 -36L56 0', stroke='#6d4a86', sw=2.4)
        for sx in (-1, 1): s.rect(sx * 88 - 14, -34, 28, 34, W2 if sx < 0 else W3); s.rect(sx * 88 - 17, -38, 34, 7, W0)
        s.path(lit, LAMP); s.path(dim, PANE); s.path(bars, stroke='#d9843c', sw=1.8)
        # snow on every ledge
        snowcap([(-270, -173), (-212, -173)], 6, 1, drip=2); snowcap([(212, -173), (270, -173)], 6, 2, drip=2); snowcap([(-214, -167), (-70, -167)], 6, 3, drip=2); snowcap([(70, -167), (214, -167)], 6, 4, drip=2); snowcap([(-62, -223), (62, -223)], 6, 8, drip=1)
        s.path('M-86 -141L0 -181L86 -141L78 -139L0 -174L-78 -139Z', SNOW)

# ------------------------------------------------------------------ campus on its bench: Presidents Circle, a loop drive around an open lawn
g = random.Random(15)
def treeline(y, x0, x1, lo, hi, col, seed, base):
    r = random.Random(seed); x = x0; yy = y; d = f'M{x0} {base}V{y}'
    while x < x1: w = r.uniform(lo, hi); ny = y + r.uniform(-7, 7); d += f'a{f1(w*.54)} {f1(w*.60)} 0 0 1 {f1(w)} {f1(ny-yy)}'; x += w; yy = ny
    s.path(d + f'V{base}Z', col)
treeline(1520, -20, 820, 26, 50, '#8f4597', 2, 1620); treeline(1540, -20, 860, 24, 44, '#6c3790', 6, 1640)
BENCH = [(-20, 1590), (120, 1584), (300, 1580), (480, 1582), (640, 1572), (780, 1548), (900, 1520)]
s.path(sm(BENCH) + 'V1860H-20Z', ugrad(1580, 1790, '#e8c3e6', '#d3aae2', '#bb90d8'))
SPOT = []                                                # trees and halls, drawn from back to front
def plant(sym, x, y, k, flip=False): SPOT.append((y, use(sym, x, y, k, flip=flip)))
for x, y, k, q in ((18, 1604, .92, 0), (66, 1598, .7, 1), (606, 1596, .84, 2), (654, 1604, .96, 0), (704, 1592, .8, 1), (752, 1580, .9, 2)): plant(FRO[q], x, y, k)
for x, y, k, q in ((42, 1612, 1.05, 0), (632, 1612, 1.2, 1), (728, 1604, 1.35, 0), (786, 1590, 1.15, 1)): plant(SPS[q], x, y, k)
for _, t in sorted(SPOT): s.raw(t)
SPOT = []
park(330, 1640, .84)
def oval(cx, cy, rx, ry): return f'M{f1(cx-rx)} {f1(cy)}a{f1(rx)} {f1(ry)} 0 1 0 {f1(2*rx)} 0a{f1(rx)} {f1(ry)} 0 1 0 {f1(-2*rx)} 0Z'
LX, LY = 330, 1704
s.path(oval(LX, LY + 3, 338, 63), '#fff0f0'); s.path(oval(LX, LY, 336, 60), '#8d6cc4'); s.path(oval(LX, LY - 1, 292, 44), '#fff0f0'); s.path(oval(LX, LY + 1, 288, 41), '#ecd0ec')
s.path(f'M{LX-17} 1644H{LX+17}L{LX+34} 1746H{LX-34}Z', '#a987d4'); s.path(f'M{LX-17} 1644H{LX-12}L{LX-26} 1746H{LX-34}Z', '#c9abe4')
s.path(f'M{LX-270} 1716Q{LX-120} 1690 {LX-20} 1700L{LX-22} 1707Q{LX-120} 1698 {LX-262} 1722ZM{LX+270} 1716Q{LX+120} 1690 {LX+20} 1700L{LX+22} 1707Q{LX+120} 1698 {LX+262} 1722Z', '#b999de')
def hall(x, y, w, h, c, flip=False):
    """a smaller hall on the loop: hipped snowy roof, two rows of windows, a columned door"""
    lt, sh = c, mix(c, '#7a3f8f', .42)
    with s.at(x, y, 1, 0, flip):
        s.rect(-w / 2, -h, w, h, lt); s.rect(w * .22, -h, w * .28, h, sh); s.rect(-w / 2 - 3, -h - 5, w + 6, 7, '#fff0dc'); s.path(P((-w / 2 - 6, -h - 4), (-w * .34, -h - h * .42), (w * .34, -h - h * .42), (w / 2 + 6, -h - 4)), SNOW); s.path(P((w * .12, -h - h * .42), (w * .34, -h - h * .42), (w / 2 + 6, -h - 4), (w * .24, -h - 4)), SNOW3)
        n = max(4, int(w / 17)); a = b = ''
        for i in range(n):
            X = -w / 2 + w * (i + .5) / n
            for v in (.22, .60):
                if (i * 3 + int(v * 10)) % 4: a += box(X - 3.6, -h + h * v, 7.2, h * .24)
                else: b += box(X - 3.6, -h + h * v, 7.2, h * .24)
        s.path(a, LAMP); s.path(b, PANE); s.rect(-13, -h * .72, 26, h * .72, '#fff0dc'); s.rect(-9, -h * .6, 18, h * .6, '#7a3a70'); s.rect(-4.5, -h * .42, 9, h * .42, '#ffb84a'); s.path(''.join(box(q, -h * .66, 3, h * .66) for q in (-11, -5, 2.5, 8.500)), '#fff6e6')
hall(-2, 1692, 118, 62, '#f0a878'); hall(688, 1686, 128, 66, '#f0a878')
for x, y, k, q in ((96, 1672, .62, 1), (586, 1672, .62, 0), (70, 1742, .9, 2), (176, 1762, .82, 0), (505, 1764, .84, 1), (610, 1748, .92, 2)): plant(FRO[q], x, y, k)
for x, y, k, q in ((130, 1748, 1.02, 0), (556, 1752, 1.1, 1), (650, 1760, 1.2, 0), (26, 1756, 1.1, 1), (748, 1712, 1.3, 0), (800, 1700, 1.25, 1), (846, 1690, 1.05, 0)): plant(SPS[q], x, y, k)
for x, y, k, q in ((222, 1768, .66, 0), (462, 1768, .7, 1)): plant(OAK[q], x, y, k)
for _, t in sorted(SPOT): s.raw(t)
for x, y in ((214, 1690), (446, 1690), (120, 1712), (540, 1712), (268, 1740), (392, 1740)): s.line(x, y, x, y - 24, '#4a2a72', 3); s.circle(x, y - 27, 9, '#ffe58a', opacity=.35); s.circle(x, y - 27, 4.6, '#fff0b0')
for a in ((318, 1716, 21, '#e8446a', SKIN[1], '#3b2468', '#ffd23f'), (344, 1732, 23, '#1f9ea8', SKIN[0], '#2b2150', None, True), (358, 1731, 22, '#ffb02e', SKIN[3], '#3b2468', '#e8446a', True), (236, 1712, 19, '#5b3fd0', SKIN[4], '#2b2150', '#ff7a3d'), (430, 1708, 19, '#2f8f6a', SKIN[2], '#2b2150', None, True), (300, 1664, 16, '#ff7a3d', SKIN[0])): person(*a)

# ------------------------------------------------------------------ the museum on its hillside
MX, MY, MK = 830, 1292, .86
HS = [(420, 1812), (520, 1782), (610, 1730), (700, 1672), (790, 1626), (900, 1590), (1040, 1540), (1200, 1470), (1340, 1400), (1470, 1340), (1590, 1296), (1720, 1262)]
s.path(sm(HS) + 'V1812H420Z', ugrad(1280, 1720, '#c582be', '#cf9ad2', '#d9b2e4')); s.path(sm(HS[:8]) + sm([(x + 8, y + 10) for x, y in HS[:8][::-1]], start='L') + 'Z', '#f6dcee')
def gabion(x0, y0, x1, y1, h, seed):
    """low wall: red stones in a wire basket, snow on top"""
    r = random.Random(seed); at = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0); s.path(P((x0, y0 - h), (x1, y1 - h), (x1, y1), (x0, y0)), '#6a2443'); out = {}
    for j in range(int(h / 8)):
        x = x0 + r.uniform(1, 6)
        while x < x1 - 8: w = r.uniform(7, 14); y = at(x) - h + 2 + j * 8; out.setdefault(r.choice(('#c9503f', '#a83f45', '#e06f48', '#b8473f')), []).append(f'M{f1(x)} {f1(y+1)}l{f1(w*.3)} -1.500h{f1(w*.5)}l{f1(w*.2)} 3l-1 3.500h{f1(-w*.8)}Z'); x += w + 1.6
    for c, d in out.items(): s.path(''.join(d), c)
    snowcap([(x0 - 2, y0 - h), (x1 + 2, y1 - h)], 7, seed, drip=3)
museum(MX, MY, MK)
# snowy shoulder of the hill, closing in on the right
SH = [(1444, 1660), (1486, 1590), (1520, 1520), (1556, 1440), (1594, 1376), (1632, 1318), (1676, 1286), (1720, 1270)]
s.path(sm(SH) + 'V1800H1444Z', ugrad(1280, 1680, '#d79ccb', '#d2a5da', '#c79fdd')); s.path(sm(SH) + sm([(x + 5, y + 7) for x, y in SH[::-1]], start='L') + 'Z', '#f3d2e6')
# plaza, stairs and low walls of red stone in front
s.path('M770 1650L812 1624H1452L1500 1664L1520 1760H700Z', '#e2c0e8'); s.path('M812 1624H1452L1462 1633H800Z', '#a87fcc')
gabion(1016, 1668, 1120, 1672, 25, 1); gabion(1196, 1674, 1500, 1668, 25, 2); s.path(P((1120, 1650), (1196, 1650), (1204, 1684), (1112, 1684)), '#f3dcf0'); s.path('M1118 1657H1198M1116 1664H1200M1114 1671H1202', stroke='#b893d8', sw=3)
for a in ((1046, 1645, 27, '#ffb02e', SKIN[2], '#3b2468', '#e8446a'), (1064, 1645, 25, '#5b3fd0', SKIN[1], '#2b2150', None, True), (1156, 1668, 29, '#e8446a', SKIN[0], '#2b2150', '#ffd23f'), (1268, 1645, 26, '#1f9ea8', SKIN[4], '#3b2468'), (1284, 1645, 20, '#ff7a3d', SKIN[4], '#3b2468', '#1f9ea8'), (1396, 1645, 27, '#2f8f6a', SKIN[3], '#2b2150', '#ffffff', True)): person(*a)
for x, y, k, q in ((1702, 1404, .82, 1), (1656, 1420, .70, 0), (1614, 1470, .66, 2), (1690, 1520, 1.1, 0), (1576, 1540, .72, 0), (1632, 1560, .84, 1), (1540, 1610, .78, 1), (1604, 1640, 1.0, 2), (1496, 1672, .72, 0), (1668, 1676, 1.3, 1), (1560, 1694, .98, 0), (1712, 1730, 1.5, 2)): s.raw(use(SPR[q], x, y, k))

# ------------------------------------------------------------------ the slope in front: fresh snow in last light, blue shade in the hollows
CREST = [(-20, 1800), (110, 1806), (240, 1790), (380, 1776), (520, 1780), (660, 1762), (800, 1728), (950, 1700), (1110, 1702), (1270, 1686), (1430, 1668), (1580, 1674), (1720, 1654)]
SLOPE = ugrad(1700, 2120, '#fff1e8', '#fde3e4', '#f0cde8', '#d9b4ea', '#c39ee4', x0=120, x1=1500)
s.path(sm(CREST) + 'V2204H-20Z', SLOPE); lip = lambda: s.path(sm(CREST) + sm([(x, y + 13 + 5 * math.sin(x / 90)) for x, y in CREST[::-1]], start='L') + 'Z', '#fff6ee')
def drift(pts, w, dark, light, lw=7):
    """a wave in the snow: a bright lip and the shade below it. pts from left to right, w = depth of the shade along the line"""
    n = len(pts); lo = [(x + (8 if 0 < i < n - 1 else 0), y + w * max(0, math.sin(math.pi * i / (n - 1))) ** .8) for i, (x, y) in enumerate(pts)]
    s.path(sm(pts) + sm(lo[::-1], start='L') + 'Z', dark); up = [(x, y - lw * math.sin(math.pi * i / (n - 1))) for i, (x, y) in enumerate(pts)]; s.path(sm(up) + sm(pts[::-1], start='L') + 'Z', light)
for pts, w, dk, lt in (([(-20, 1862), (120, 1846), (260, 1856), (420, 1830), (560, 1822), (690, 1836)], 34, '#ecc9e4', '#fffaf4'),
                       ([(860, 1802), (980, 1782), (1120, 1788), (1270, 1800), (1420, 1790), (1570, 1758), (1760, 1744)], 44, '#cba7e6', '#ffe6de'),
                       ([(150, 1988), (260, 1972), (380, 1980), (500, 1966), (600, 1984), (690, 2004)], 34, '#e2bde8', '#fff8f2'),
                       ([(930, 1890), (1060, 1868), (1190, 1872), (1330, 1886), (1470, 1868), (1600, 1842), (1760, 1836)], 48, '#bd97e0', '#ffdcd8'),
                       ([(420, 2160), (560, 2150), (700, 2166), (860, 2156), (1000, 2150), (1130, 2128)], 36, '#cda8e8', '#fdeaf2')): drift(pts, w, dk, lt)
def ribbon(q, w):
    """a band of changing width along a line; w(t) = width at t, 0 at the start"""
    n = len(q); L, R_ = [], []
    for i in range(n):
        a, b = q[max(0, i - 1)], q[min(n - 1, i + 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; nx, ny = -(b[1] - a[1]) / l, (b[0] - a[0]) / l; h = w(i / (n - 1)) / 2; L.append((q[i][0] + nx * h, q[i][1] + ny * h * .62)); R_.append((q[i][0] - nx * h, q[i][1] - ny * h * .62))
    return sm(L) + sm(R_[::-1], start='L') + 'Z'
def dense(p, m=5):
    """points along a smooth curve through p"""
    out = []
    for i in range(len(p) - 1):
        a, b, c_, e = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
        for k in range(m): t = k / m; out.append(tuple(.5 * (2 * b[z] + (c_[z] - a[z]) * t + (2 * a[z] - 5 * b[z] + 4 * c_[z] - e[z]) * t * t + (3 * b[z] - a[z] - 3 * c_[z] + e[z]) * t ** 3) for z in (0, 1)))
    return out + [p[-1]]
def tracks(p, far=.16):
    """two ski tracks that get thinner with distance, each with a bright lip"""
    q = dense(p); n = len(q); k = lambda t: 1 - (1 - far) * t ** .8
    for sd in (-1, 1):
        c_ = []
        for i in range(n):
            a, b = q[max(0, i - 1)], q[min(n - 1, i + 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; h = sd * 17 * k(i / (n - 1)); c_.append((q[i][0] - (b[1] - a[1]) / l * h, q[i][1] + (b[0] - a[0]) / l * h * .62))
        s.path(ribbon([(x - 2, y - 4) for x, y in c_], lambda t: 15 * k(t)), '#fffaf6'); s.path(ribbon(c_, lambda t: 12 * k(t)), '#a985da')

# ------------------------------------------------------------------ red sandstone: a couch of slabs, as hikers built them at the lookout, and a ledge of layered rock
RK = ('#ff9a5e', '#ef7045', '#d9553c', '#b63f42', '#842c4c')                   # sunlit top, front, bands, shaded side, deep joints
def slab(x, y, w, h, seed, dx=54, dy=-30, col=1, tilt=0, bands=2):
    """one flat stone in simple perspective; x,y = lower left corner of its front, dx,dy = depth"""
    r = random.Random(seed); j = lambda v: r.uniform(-v, v); t = tilt
    a, b, c, d = (x + j(3), y), (x + w + j(3), y + t), (x + w - 3 + j(5), y - h + t + j(3)), (x + 4 + j(5), y - h + j(3)); f = lambda p: (p[0] + dx, p[1] + dy)
    s.path(P(d, c, f(c), f(d)), RK[0]); s.path(P(c, b, f(b), f(c)), RK[3]); s.path(P(a, b, c, (c[0] - w * .3, c[1] + 2 - t * .3), (d[0] + w * .4, d[1] - 2), d), RK[col])
    for k in range(bands):
        v = (k + .55 + j(.12)) / bands; p = [(x + 4 + (w - 8) * q, y - h * v + t * q + j(2.2)) for q in (0, .2, .45, .7, 1)]; s.path(sm(p) + sm([(m, n + r.uniform(3, 6)) for m, n in p[::-1]], start='L') + 'Z', RK[2])
    s.path(f'M{f1(d[0])} {f1(d[1]+2)}L{f1(d[0]+w*.4)} {f1(d[1])}L{f1(c[0])} {f1(c[1]+2)}', stroke='#ffc58e', sw=3)
def pillow(x, y, w, h, seed, dx=54, dy=-30):
    """snow lying on a slab"""
    r = random.Random(seed); e = [(x - 3, y + 5), (x + w * .2, y + 11), (x + w * .42, y + 6), (x + w * .66, y + 12), (x + w * .86, y + 7), (x + w + 2, y + 6)]
    s.path(sm(e) + sm([(x + w + 4, y - h * .5), (x + w + dx * .6, y + dy * .7 - h * .4), (x + w + dx, y + dy + 3)], start='L') + sm([(x + w + dx - 6, y + dy - h * .6), (x + w * .5 + dx, y + dy - h), (x + dx + 4, y + dy - h * .6), (x + 4, y - h * .5), (x - 3, y + 5)], start='L') + 'Z', SNOW3)
    s.path(sm([(a, b - 6) for a, b in e]) + sm([(x + w - 2, y - h * .7), (x + w + dx * .55, y + dy * .7 - h * .55), (x + w + dx - 8, y + dy - 1)], start='L') + sm([(x + w + dx - 12, y + dy - h * .7), (x + w * .5 + dx, y + dy - h - 1), (x + dx + 4, y + dy - h * .7), (x + 4, y - h * .6), (x - 3, y)], start='L') + 'Z', SNOW)
def mug(x, y, k, col, flip=False):
    with s.at(x, y, k, 0, flip):
        s.path('M20 -28q18 -2 16 12q-2 12 -18 12', stroke=darken(col, .15), sw=7); s.path('M-22 -40H22L18 0Q0 6 -18 0Z', col); s.path('M8 -40H22L18 0Q10 4 4 3Z', darken(col, .22)); s.ellipse(0, -40, 22, 6.5, '#fff3e6'); s.ellipse(0, -39, 17, 4.6, '#7a3b2c'); s.path('M-13 -41h10v5h-10ZM1 -42h9v5h-9Z', '#ffffff')
        s.path('M-10 -52q-10 -12 0 -24t2 -26q10 14 1 27t2 23ZM8 -52q-8 -10 1 -19t2 -20q8 11 1 20t1 19Z', '#ffffff', opacity=.92)
def couch(X, Y, k):
    with s.at(X, Y, k):
        s.path('M-190 6Q-120 26 40 20T300 -14L380 -40L330 -66L180 -20Z', '#b18ade'); s.path('M-196 0Q-60 -26 120 -10T250 -30Q250 14 120 18T-196 0Z', '#c3a0e4')
        slab(-92, -100, 336, 124, 5, 40, -20, bands=4); s.path('M-24 -218L-14 -160L-30 -112M118 -222L108 -170L124 -104', stroke=RK[4], sw=4)      # back
        slab(-160, 0, 300, 34, 1); slab(-156, -36, 296, 32, 2, bands=1)                                                                          # seat
        pillow(-152, -68, 288, 15, 3)
        slab(-204, 0, 62, 40, 6, bands=1); slab(-200, -42, 58, 34, 7, bands=1); slab(-208, -78, 72, 28, 8, bands=1)                                # arms
        slab(136, 2, 62, 40, 9, bands=1); slab(132, -40, 64, 34, 10, bands=1); slab(128, -76, 76, 28, 11, bands=1)
        pillow(-92, -224, 332, 17, 4, 40, -20)
        # plaid blanket over the seat, warm drinks on the arms
        s.path('M8 -74L96 -76L142 -104L58 -102ZM8 -74L96 -76L92 -20Q70 -12 52 -20T10 -16Z', '#1f9ea8'); s.path('M8 -74L96 -76L142 -104L58 -102Z', '#4fd0d0')
        s.path('M28 -74V-17M48 -75V-20M68 -75V-17M84 -76V-17M9 -58H95M9 -40H94M24 -84L112 -86M40 -93L128 -95', stroke='#ffe14d', sw=3.4); s.path('M38 -74V-18M76 -75V-17M9 -49H94M9 -30H93', stroke='#0f6f80', sw=3)
        s.path(''.join(f'M{12+i*9} {-17-(i%3)}v9' for i in range(9)), stroke='#ffe14d', sw=3)
        mug(-150, -112, .92, '#ffd23f'); mug(172, -112, .92, '#ff5f7a', True)
def ledge(steps, base, seed):
    """outcrop of sandstone in uneven steps. steps: (x of the right end, y of the top, colour), from the top layer down"""
    r = random.Random(seed)
    for i in range(len(steps) - 1, -1, -1):              # lowest layer first
        x, y, c = steps[i]; yb = steps[i + 1][1] + 18 if i + 1 < len(steps) else base; px = steps[i - 1][0] if i else -30; h = yb - y
        top = [(-20, y + 4), (px * .25, y - 3), (px * .6, y + 2), (px * .9, y - 2), (x - 34, y + 3), (x - 12, y + 6)]; side = [(x + 3, y + 16), (x + 6, y + h * .34), (x - 6, y + h * .5), (x + 2, y + h * .74), (x - 2, yb)]
        und = [(x - 2 - (x + 18) * q / 7, yb + 3.5 * math.sin(q * 2.1 + i * 1.3)) for q in range(8)]; body = sm(top) + sm(side[:-1], start='L') + sm(und, start='L') + 'Z'; s.path(sm(und) + sm([(m, n + (6.5 + 2 * math.sin(m / 40)) * min(1, (x - 2 - m) / 60)) for m, n in und[::-1]], start='L') + 'Z', RK[4]) if i + 1 < len(steps) else None; cp = s.clip(f'<path d="{body}"/>'); s.path(body, c); s.raw(f'<g clip-path="{cp}">'); v = .2
        while v < 1:                                     # thin layers, some pale, some dark, drifting apart and together
            yy = y + h * v; t = r.uniform(3, 8); p = [(q, yy + 5 * math.sin(q / 70 + i * 2 + v * 5) + r.uniform(-1.5, 1.5)) for q in range(-30, int(x) + 40, 46)]; u_ = [(m, n + t * (.5 + .5 * math.sin(m / 58 + v * 9))) for m, n in p]
            s.path(sm(p) + sm(u_[::-1], start='L') + 'Z', r.choice((darken(c, .22), darken(c, .14), lighten(c, .25), '#ffb27a'))); v += r.uniform(12, 20) / h
        s.path(sm([(x - 22, y), (x - 14, y + h * .3), (x - 26, y + h * .55), (x - 14, yb + 4)]) + f'L{x+20} {f1(yb+4)}V{f1(y)}Z', darken(c, .32))
        for _ in range(1 + (x > 260)): X = r.uniform(40, x - 60); s.path(f'M{f1(X)} {f1(y)}q{f1(r.uniform(4,9))} {f1(h*.3)} {f1(r.uniform(-3,3))} {f1(h*.55)}t{f1(r.uniform(-6,6))} {f1(h*.5)}', stroke=RK[4], sw=4.6)
        s.path(sm([(a, b + 2) for a, b in top]), stroke='#ffc08a', sw=5); s.raw('</g>')
    for i in range(1, len(steps)):
        x, y, _ = steps[i]; px = steps[i - 1][0] + 2
        if x - px > 26: snowcap([(px - 4, y + 5), ((px + x) / 2, y + 4), (x - 4, y + 8)], 15, seed + i, drip=5)
def doe(x, y, k, flip=False):
    """a doe resting in the snow, looking to the right"""
    C1, C2, C3 = '#d08a58', '#a5604a', '#f6d3ac'
    with s.at(x, y, k, 0, flip):
        s.path('M-86 6Q0 22 96 4Q40 -10 -86 6Z', '#c39fe4'); s.path('M-78 0C-88 -34 -58 -56 -18 -52C6 -50 22 -56 36 -58L44 -92L68 -98L60 -66C64 -40 62 -12 44 2C10 8 -50 8 -78 0Z', C1); s.path('M-78 0C-60 -8 -36 -10 -10 -14C20 -18 48 -22 63 -40C64 -22 58 -8 44 2C10 8 -50 8 -78 0Z', C2)
        s.path('M-80 -12C-86 -30 -74 -44 -62 -46C-70 -30 -72 -16 -72 -4Z', C3); s.path('M-2 4Q24 -14 56 -4L74 4Q80 10 70 10H8Z', C1); s.path('M46 -88Q50 -76 58 -72Q54 -62 48 -56Q40 -70 46 -88Z', C3); s.path('M-46 -34l5 3M-30 -40l5 3M-34 -26l5 3M-16 -36l5 3', stroke=C3, sw=4)
        s.path('M42 -96C44 -108 60 -112 72 -104L90 -95Q96 -89 90 -85L74 -83C60 -79 44 -83 42 -96Z', C1); s.path('M76 -101L90 -95Q96 -89 90 -85L78 -84Q82 -93 76 -101Z', C3); s.path('M89 -96Q96 -92 93 -87L88 -89Z', '#3a1c34'); s.circle(68, -99, 3.6, '#2b1230'); s.circle(67, -100.500, 1.2, '#ffffff')
        s.path('M46 -104C30 -108 18 -122 18 -134C34 -132 50 -120 54 -108Z', C2); s.path('M48 -106C38 -112 28 -120 24 -129C38 -126 48 -118 52 -109Z', C3); s.path('M56 -108C54 -124 62 -136 70 -142C76 -128 72 -114 64 -106Z', C1); s.path('M59 -110C58 -122 64 -130 69 -135C72 -126 69 -116 63 -108Z', C3)
def sage(x, y, k, seed):
    """sagebrush: silver green sprigs in a loose round bush"""
    r = random.Random(seed); A = B = C = ''; st = ''
    for i in range(26):
        a = math.radians(-172 + 164 * (i + r.uniform(-.4, .4)) / 25); L = r.uniform(58, 92) * (.78 + .3 * math.sin(-a)); x1, y1 = math.cos(a) * L, math.sin(a) * L * .9; st += f'M0 -4Q{f1(x1*.35)} {f1(y1*.7)} {f1(x1)} {f1(y1)}'
        for t in (.5, .68, .84, 1):
            px, py = x1 * t, y1 * t + (1 - t) * 6; b = a + r.uniform(-.7, .7); l = r.uniform(13, 19); w = l * .34; tx, ty = px + math.cos(b) * l, py + math.sin(b) * l; nx, ny = -math.sin(b) * w, math.cos(b) * w
            d = f'M{f1(px)} {f1(py)}Q{f1((px+tx)/2+nx)} {f1((py+ty)/2+ny)} {f1(tx)} {f1(ty)}Q{f1((px+tx)/2-nx)} {f1((py+ty)/2-ny)} {f1(px)} {f1(py)}Z'
            if tx < 6 and r.random() < .72: A += d
            elif r.random() < .6: B += d
            else: C += d
    return f'<g transform="translate({f1(x)} {f1(y)}) scale({k})"><path d="{st}" stroke="#6b3a5c" stroke-width="4" fill="none" stroke-linecap="round"/><path d="{C}" fill="#3f8f94"/><path d="{B}" fill="#6fbfb0"/><path d="{A}" fill="#b5e6cc"/></g>'
def magpie(x, y, k, flip=False):
    """black-billed magpie; x,y = its feet"""
    INK, BLU, GRN = '#231640', '#2f6fe0', '#23b8a6'
    with s.at(x, y, k, 0, flip):
        s.path('M-4 -14V0M12 -14V0M-12 1H4M4 1H20', stroke='#3a2a4a', sw=4.6)
        s.path('M26 -34L148 34Q156 42 146 46L18 -10Z', INK); s.path('M34 -30L148 34L104 14L40 -18Z', GRN); s.path('M52 -18L128 22L92 10Z', BLU)
        s.path('M-34 -62C-34 -30 -14 -10 12 -10C34 -12 42 -28 36 -46C28 -68 0 -84 -20 -84Z', '#ffffff'); s.path('M12 -10C34 -12 42 -28 36 -46L28 -58Q24 -28 -2 -13Q4 -10 12 -10Z', '#d3c4f0')
        s.path('M-52 -92C-50 -112 -28 -120 -14 -110C2 -100 6 -84 0 -66C-8 -46 -26 -42 -36 -54C-44 -62 -48 -72 -52 -92Z', INK); s.path('M-50 -100L-80 -90L-50 -86Z', INK); s.circle(-35, -98, 4.4, '#ffffff'); s.circle(-36, -98, 2.4, INK)
        s.path('M-10 -78C14 -80 40 -62 52 -36C30 -34 4 -44 -10 -62Z', INK); s.path('M4 -72Q30 -64 44 -42L18 -52Z', BLU); s.path('M-10 -78Q6 -80 22 -70L6 -62Z', '#ffffff')
def deer(x, y, k, flip=False, antlers=True):
    """mule deer looking to the right; x,y = ground between its feet"""
    C1, C2, C3, C4 = '#d08a58', '#a5604a', '#f6d3ac', '#6b3a3e'
    with s.at(x, y, k, 0, flip):
        s.path('M-60 2Q-10 -10 60 -2L132 10Q60 18 -60 2Z', '#c39fe4'); s.path('M-38 -58L-44 -34L-38 -2M34 -56L30 -28L32 -2', stroke=C2, sw=8.5); s.path('M-42 -2h9M28 -2h9', stroke=C4, sw=7)
        s.path('M-62 -66C-68 -88 -50 -102 -24 -99C0 -96 20 -100 36 -102L50 -132L72 -138L62 -112C62 -92 60 -74 48 -62C34 -54 14 -56 -4 -58C-26 -50 -54 -46 -62 -66Z', C1); s.path('M-62 -66C-54 -46 -26 -50 -4 -58C14 -56 34 -54 48 -62C56 -70 59 -80 61 -92C50 -74 30 -70 6 -72C-20 -66 -46 -60 -62 -66Z', C2)
        s.path('M-64 -80C-66 -92 -58 -98 -50 -96C-54 -84 -54 -72 -58 -62C-64 -66 -64 -74 -64 -80Z', C3); s.path('M-62 -88Q-70 -80 -66 -66', stroke='#ffffff', sw=6); s.path('M-67 -70L-66 -64', stroke='#3a1c34', sw=6)
        s.path('M-52 -60Q-60 -40 -52 -28L-54 -2M48 -64L50 -32L47 -2', stroke=C1, sw=9); s.path('M-58 -2h9M43 -2h9', stroke=C4, sw=7.5)
        s.path('M52 -128Q56 -118 64 -112Q60 -100 52 -92Q46 -108 52 -128Z', C3)
        s.path('M48 -138C50 -150 66 -154 78 -146L98 -136Q104 -130 98 -126L80 -124C66 -120 50 -124 48 -138Z', C1); s.path('M82 -143L98 -136Q104 -130 98 -126L84 -125Q88 -134 82 -143Z', C3); s.path('M96 -137Q104 -133 101 -128L95 -130Z', '#3a1c34'); s.circle(74, -140, 3.6, '#2b1230'); s.circle(73, -141.500, 1.2, '#ffffff')
        s.path('M52 -146C38 -152 28 -168 28 -178C44 -174 58 -162 60 -150Z', C2); s.path('M54 -148C44 -154 36 -164 34 -172C46 -168 56 -160 58 -151Z', C3); s.path('M62 -150C60 -166 68 -178 76 -184C82 -170 78 -156 70 -148Z', C1); s.path('M65 -152C64 -164 70 -172 75 -177C78 -168 75 -158 69 -150Z', C3)
        if antlers: s.path('M56 -150C46 -168 42 -184 48 -204M46 -182C38 -188 34 -196 34 -206M49 -196L58 -210M66 -150C68 -168 78 -182 92 -192M80 -182C82 -192 82 -200 80 -208M88 -190L102 -190', stroke='#b27a4c', sw=5.4)

# ------------------------------------------------------------------ Chip on skis. Everything is drawn level and then tipped to the slope
CX, CY, CK, CR = 804, 1853, 1.34, -13
def page(x, y, a=None):
    """from Chip's own drawing units to the page"""
    a = math.radians(CR if a is None else a); return CX + CK * (x * math.cos(a) - y * math.sin(a)), CY + CK * (x * math.sin(a) + y * math.cos(a))
CYAN, CYAN_D = '#2ec4d6', darken('#2ec4d6', .14)
def ski(dx, dy):
    with s.at(dx, dy):
        s.path('M168 171H-150Q-196 171 -224 141Q-236 134 -239 147Q-216 190 -152 191H168Q176 181 168 171Z', '#5a2bb0'); s.path('M168 171H-150Q-196 171 -224 141L-229 142Q-202 178 -150 178H170Q172 173 168 171Z', '#7d4be0')
        s.path('M-150 178Q-192 177 -222 148L-233 146Q-208 184 -152 186H-128L-118 178Z', '#ffe14d'); s.path('M-104 178H-88L-98 186H-114ZM-76 178H-66L-76 186H-86ZM118 178H168Q172 178 170 186H108Z', '#ffe14d'); s.path('M168 186H-152Q-212 186 -239 147Q-216 191 -152 191H168Z', '#35186f')
def boot(x, y):
    with s.at(x, y):
        s.path('M-34 38H28Q33 38 33 32V-2Q33 -20 18 -22L-8 -24Q-10 -2 -24 6Q-39 12 -39 26V33Q-39 38 -34 38Z', '#ff7a3d'); s.path('M10 -23L18 -22Q33 -20 33 -2V32Q33 38 28 38H8Q22 20 10 -23Z', '#cf4a3f')
        s.path('M-10 -11L16 -8M-19 5L17 9M-33 20L17 23', stroke='#fff3e6', sw=5.5); s.path('M-40 32H34V38Q34 43 28 43H-34Q-40 43 -40 38Z', '#3b2468')
def pole(x0, y0, x1, y1):
    a = math.atan2(y1 - y0, x1 - x0); c, d = math.cos(a), math.sin(a)
    s.line(x0, y0, x1, y1, '#3b2468', 7); s.line(x0 + 26 * c, y0 + 26 * d, x1 - 26 * c, y1 - 26 * d, '#ffe14d', 4); s.line(x0 - 4 * c, y0 - 4 * d, x0 + 24 * c, y0 + 24 * d, '#3b2468', 12)
    bx, by = x1 - 17 * c, y1 - 17 * d; s.path(f'M{f1(bx-15*d)} {f1(by+15*c)}L{f1(bx+15*d)} {f1(by-15*c)}', stroke='#ff7a3d', sw=7)
def helmet():
    s.path('M-104 -76C-112 -190 112 -190 104 -76L96 -60Q88 -84 70 -88H-70Q-88 -84 -96 -60Z', '#ff7a3d'); s.path('M34 -157C86 -148 110 -118 104 -76L96 -60Q88 -84 70 -88H46Q62 -120 34 -157Z', '#d4503f')
    s.path('M-84 -96C-84 -130 -58 -150 -26 -156', stroke='#ffc49a', sw=9); s.path('M-22 -161Q0 -166 22 -161L18 -150Q0 -154 -18 -150ZM-52 -148L-34 -157L-30 -147L-46 -138Z', '#8f2f45')
    s.path('M-104 -92L-82 -118H82L104 -92L103 -74L80 -98H-80L-103 -74Z', '#3b2468')                                            # strap
    s.path('M-78 -132Q0 -146 78 -132Q88 -130 88 -118V-98Q88 -84 74 -84H24Q10 -84 0 -94Q-10 -84 -24 -84H-74Q-88 -84 -88 -98V-118Q-88 -130 -78 -132Z', '#fff3e6')
    i = s._id(); s.defs.append(f'<linearGradient id="{i}" x1="0" y1="0" x2="1" y2=".5"><stop offset="0" stop-color="#ffe14d"/><stop offset=".42" stop-color="#ff6f7d"/><stop offset="1" stop-color="#6a3de0"/></linearGradient>')
    s.path('M-74 -123Q0 -136 74 -123Q79 -122 79 -115V-101Q79 -93 70 -93H27Q14 -93 0 -105Q-14 -93 -27 -93H-70Q-79 -93 -79 -101V-115Q-79 -122 -74 -123Z', f'url(#{i})')
    s.path('M-64 -116L-40 -121L-52 -98H-68Q-71 -98 -71 -103V-110Q-71 -115 -64 -116ZM-28 -123L-20 -124L-33 -99H-41Z', '#fff7d6', opacity=.85)
    s.path('M-103 -76Q-110 -50 -102 -34Q-94 -26 -88 -38Q-94 -56 -88 -72ZM103 -76Q110 -50 102 -34Q94 -26 88 -38Q94 -56 88 -72Z', '#d4503f')
def chip_ski():
    with s.at(CX, CY, CK, CR):
        ski(-30, -22); s.path('M-36 88Q-70 100 -50 122', stroke=CYAN_D, sw=20); boot(-52, 126)
        ski(6, 6); s.path('M36 88Q12 112 40 146', stroke=CYAN_D, sw=20); boot(40, 154)
        with s.at(0, 0, 1, -5):
            pole(172, 38, 268, 126); s.arm(96, 18, 160, 14, 176, 50, 200, CYAN); s.glove(178, 52, 200)              # back arm, pole trailing
            cp = s.clip('<path d="M-400 -300H400V99.8H-400Z"/>')
            with s.at(clip=cp): s.chip(0, 0, 200, pose='stand', mood='joy', color=CYAN, arms=False, shadow=False, look=(-4, 3))
            helmet()
        pole(-172, -8, -219, 205); s.arm(-96, 10, -150, 66, -172, 18, 200, CYAN); s.glove(-173, 14, 200)             # front arm, pole planted
def puff(p, fat=.62):
    """outline with round lobes from point to point, closed along its flat foot"""
    d = f'M{f1(p[0][0])} {f1(p[0][1])}'
    for a, b in zip(p, p[1:]): q = math.hypot(b[0] - a[0], b[1] - a[1]) * fat; d += f'A{f1(q)} {f1(q)} 0 0 1 {f1(b[0])} {f1(b[1])}'
    return d
def powder():
    """snow thrown up behind the skis; drawn in Chip's own units"""
    s.path(puff([(26, 198), (36, 162), (72, 132), (110, 128), (136, 98), (176, 94), (202, 118), (238, 112), (262, 134), (292, 144), (304, 168), (296, 194)]) + 'Q180 220 26 198Z', '#c3a0e6')
    s.path(puff([(30, 196), (44, 168), (78, 144), (112, 141), (138, 114), (172, 111), (196, 133), (228, 129), (250, 150), (276, 160), (284, 180), (270, 196)]) + 'Q180 212 30 196Z', '#ffffff')
    s.path(puff([(96, 198), (104, 176), (130, 164), (152, 172), (174, 154), (202, 160), (216, 178), (242, 180), (254, 194)]) + 'Q190 208 96 198Z', '#e4cff4'); s.path(puff([(150, 200), (160, 185), (184, 179), (202, 190), (224, 188), (238, 198)]) + 'Q196 208 150 200Z', '#ffffff')
    for x, y, r_, a in ((198, 80, 4.4, 20), (222, 90, 6, 50), (246, 78, 4, 10), (268, 98, 7, 70), (290, 92, 3.6, 30), (300, 118, 5, 0), (322, 132, 4, 40), (318, 108, 3, 15), (236, 58, 3.4, 60)):
        with s.at(x, y, 1, a): s.ellipse(1, 2, r_ * 1.15, r_, '#b48fdd'); s.ellipse(0, 0, r_ * 1.1, r_ * .88, '#ffffff')

# ------------------------------------------------------------------ the foreground, back to front
def skier(x, y, h, coat, pants, skin, lid, flip=False):
    """a small skier in a tuck, going left; x,y = snow under the boots"""
    with s.at(x, y, round(h / 100, 3), 0, flip):
        s.path('M-66 -8Q-72 -4 -64 0L52 -12M-56 2Q-62 8 -54 10L62 -4', stroke='#3b2468', sw=6)
        s.path('M8 -42L-12 -28L2 -10M14 -42L0 -24L12 -4', stroke=pants, sw=14); s.path('M-14 -84C-4 -92 14 -88 20 -76L26 -42Q12 -32 -2 -38L-14 -62Z', coat); s.path('M10 -84Q18 -80 20 -76L26 -42Q20 -36 10 -36Q16 -60 10 -84Z', darken(coat, .22))
        s.path('M-8 -74L-34 -58L-46 -66', stroke=coat, sw=11); s.path('M-46 -72L-40 0M-44 -66L30 -40', stroke='#3b2468', sw=4); s.circle(-46, -66, 6, '#ffffff'); s.circle(-20, -96, 13, skin); s.path('M-34 -96C-36 -114 -8 -116 -6 -96Z', lid); s.path('M-34 -98H-10', stroke='#2b2150', sw=6)
cp = s.clip(f'<path d="{sm(CREST)}V2204H-20Z"/>'); s.raw(f'<g clip-path="{cp}">')
tracks([page(-60, 200), page(120, 196), page(240, 194), (1300, 1976), (1440, 1918), (1560, 1852), (1568, 1802), (1450, 1768), (1290, 1750), (1176, 1728), (1200, 1705), (1320, 1689), (1440, 1674), (1520, 1666)]); s.raw('</g>'); lip()
skier(1352, 1758, 74, '#ffd23f', '#3a3f9e', SKIN[1], '#e8446a', True); skier(1266, 1702, 48, '#e8446a', '#2b2150', SKIN[0], '#ffd23f')
doe(250, 1930, .84); deer(436, 1964, .84)
hop = dense([(1722, 1716), (1650, 1764), (1652, 1838), (1726, 1888)], 3)          # a snowshoe hare went this way
s.path(''.join(ball(x - 6, y - 3, 3.8, 2.7) + ball(x + 6, y - 4, 3.8, 2.7) + ball(x - 2, y + 4, 2.6, 1.9) + ball(x + 3, y + 9, 2.6, 1.9) for x, y in hop), '#a07ed2')
with s.at(CX, CY, CK, CR): s.path('M-190 214Q-20 190 210 206L330 236Q90 262 -190 214Z', '#ae88dc'); powder()
chip_ski()
with s.at(CX, CY, CK, CR):                               # the near ski sinks into the powder
    a = [(-196, 203), (-164, 198), (-120, 200), (-74, 194), (-26, 198), (30, 193), (84, 197), (134, 192), (186, 195), (232, 200)]
    s.path(sm(a) + sm([(232, 202), (176, 217), (110, 210), (50, 221), (-20, 212), (-84, 222), (-140, 212), (-196, 203)], start='L') + 'Z', '#c9a6ea'); s.path(sm(a) + sm([(232, 201), (176, 209), (110, 203), (50, 212), (-20, 205), (-84, 213), (-140, 206), (-196, 203)], start='L') + 'Z', '#ffffff')
couch(1486, 2164, 1.04)
s.path(sm([(1150, 2214), (1216, 2186), (1290, 2164), (1372, 2170), (1450, 2158), (1540, 2170), (1630, 2158), (1720, 2166)]) + 'V2214H1150Z', '#d6b6ec'); s.path(sm([(1150, 2214), (1216, 2186), (1290, 2164), (1372, 2170), (1450, 2158), (1540, 2170), (1630, 2158), (1720, 2166)]) + sm([(1720, 2176), (1630, 2169), (1540, 2181), (1450, 2169), (1372, 2181), (1290, 2176), (1220, 2198), (1150, 2214)], start='L') + 'Z', '#fff4f2')
ledge([(196, 2010, '#f0794a'), (268, 2046, '#d9583f'), (356, 2106, '#ee7a48'), (424, 2140, '#c24a42')], 2212, 3)
s.raw(sage(352, 2176, .95, 4) + sage(1104, 2204, .95, 5))
magpie(120, 2010, 1.02)
s.save('/home/user/sky-book/art/open-utah.svg')
