import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('uc-san-diego')
s = Scene('open-uc-san-diego', u.palette, w=1700, h=2200, title=f"{u.name} under its GPU sky".replace('\n', ' '),
          desc='Dusk on the San Diego coast: Chip surfs a big lime-green wave while leopard sharks glide below, an osprey carries a fish toward its nest on the research pier, and above the golden cliffs the library glows like a lantern among eucalyptus trees. ' + f'The deep green sky holds {sum(u.counts.values()):,} stars, one for each GPU.')
# top edge of everything drawn below, measured from a render of the landscape, a little generous
SKY = [(0, 1076), (290, 1076), (318, 1036), (338, 998), (356, 987), (412, 987), (440, 1008), (462, 1043), (500, 1047), (540, 1066), (556, 1047), (612, 1040), (624, 998), (664, 991), (676, 949),
       (760, 932), (820, 919), (960, 919), (1040, 935), (1106, 948), (1114, 991), (1166, 998), (1174, 1041), (1226, 1047), (1240, 1076), (1262, 1076), (1290, 1064), (1330, 1043), (1384, 1040),
       (1410, 1002), (1436, 975), (1456, 967), (1504, 967), (1546, 982), (1562, 1026), (1580, 1041), (1640, 1041), (1664, 1060), (1700, 1076)]
GLIDERS = [(1440, 716, 1.14, 7), (250, 866, .80, -9), (1128, 792, .72, -7)]      # x, y, size, tilt
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=['#032b38', '#03714a', '#35b84a'], avoid=[(0, 0, 1700, 14), (0, 0, 14, 1100), (1686, 0, 14, 1100), (1296, 636, 290, 296), (148, 802, 204, 204), (1022, 756, 214, 104)])
# ------------------------------------------------------------------ small drawing helpers
def rel(segs, nd=1):
    """Path data from absolute segments, written relative and rounded, so the file stays small."""
    X = Y = 0; o = ''
    def num(v): q = f'{v:.{nd}f}'; q = q.rstrip('0').rstrip('.') if nd else q; return '0' if q in ('-0', '') else q
    for g in segs:
        if g == 'Z': o += 'z'; continue
        V = [round(v, nd) for v in g[1:]]
        W = [num(v) for v in V] if g[0] == 'M' else [num(v - (Y if i % 2 else X)) for i, v in enumerate(V)]
        o += (g[0] if g[0] == 'M' else g[0].lower()) + ''.join(('' if i == 0 or w[0] == '-' else ' ') + w for i, w in enumerate(W)); X, Y = V[-2], V[-1]
    return o
def sm(P, close=False, k=1 / 6, nd=1, start=True):
    """Smooth curve through points."""
    n = len(P); S = [('M', *P[0])] if start else [('L', *P[0])]
    g = (lambda j: P[j % n]) if close else (lambda j: P[max(0, min(n - 1, j))])
    for i in range(n if close else n - 1):
        (ax, ay), (bx, by), (cx, cy), (ex, ey) = g(i - 1), g(i), g(i + 1), g(i + 2)
        S.append(('C', bx + (cx - ax) * k, by + (cy - ay) * k, cx - (ex - bx) * k, cy - (ey - by) * k, cx, cy))
    return rel(S + (['Z'] if close else []), nd) if start else S
def quad(P, nd=1): return rel([('M', *P[0])] + [('L', *p) for p in P[1:]] + ['Z'], nd)
def spline(P, n=8):
    """Sampled Catmull-Rom points through P (open)."""
    out = []; g = lambda j: P[max(0, min(len(P) - 1, j))]
    for i in range(len(P) - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        for q in range(n):
            t = q / n; f = lambda u: .5 * (2 * b[u] + (c[u] - a[u]) * t + (2 * a[u] - 5 * b[u] + 4 * c[u] - e[u]) * t * t + (3 * b[u] - a[u] - 3 * c[u] + e[u]) * t ** 3)
            out.append((f(0), f(1)))
    return out + [P[-1]]
def limb(P, W, n=6):
    """Outline of a tapering limb through points P with widths W."""
    Q = spline(P, n); m = len(Q) - 1; A = []; B = []
    for i, (x, y) in enumerate(Q):
        (x0, y0), (x1, y1) = Q[max(0, i - 1)], Q[min(m, i + 1)]; h = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / h, (x1 - x0) / h
        t = i / m * (len(W) - 1); j = min(len(W) - 2, int(t)); w = (W[j] + (W[j + 1] - W[j]) * (t - j)) / 2
        A.append((x + nx * w, y + ny * w)); B.append((x - nx * w, y - ny * w))
    return A + B[::-1]
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def ball(x, y, r): return f'M{f1(x-r)} {f1(y)}a{f1(r)} {f1(r)} 0 1 0 {f1(2*r)} 0a{f1(r)} {f1(r)} 0 1 0 {f1(-2*r)} 0z'
def oval(x, y, a, b): return f'M{f1(x-a)} {f1(y)}a{f1(a)} {f1(b)} 0 1 0 {f1(2*a)} 0a{f1(a)} {f1(b)} 0 1 0 {f1(-2*a)} 0z'
def box(x, y, w, h): return f'M{f1(x)} {f1(y)}h{f1(w)}v{f1(h)}h{f1(-w)}z'
def cap(f, *a, **k):
    """Draw with f, but return the svg instead of adding it to the page."""
    n = len(s.out); f(*a, **k); v = ''.join(s.out[n:]); del s.out[n:]; return v
def sym(svg): i = s._id('s'); s.defs.append(f'<g id="{i}">{svg}</g>'); return i
def use(i, x, y, k=1, rot=0, kx=None, fill=None):
    s.raw(f'<use href="#{i}" transform="translate({f1(x)} {f1(y)})' + (f' rotate({f1(rot)})' if rot else '') + (f' scale({(kx if kx is not None else k):.3g} {k:.3g})' if (k != 1 or kx is not None) else '') + '"' + (f' fill="{fill}"' if fill else '') + '/>')
def fade(c, o1, c2=None, o2=0, angle=90):
    """Gradient between two opacities (kit gradients are opaque)."""
    i = s._id(); a = math.radians(angle); dx, dy = math.cos(a) / 2, math.sin(a) / 2
    s.defs.append(f'<linearGradient id="{i}" x1="{.5-dx:.3f}" y1="{.5-dy:.3f}" x2="{.5+dx:.3f}" y2="{.5+dy:.3f}"><stop offset="0" stop-color="{c}" stop-opacity="{o1}"/><stop offset="1" stop-color="{c2 or c}" stop-opacity="{o2}"/></linearGradient>'); return f'url(#{i})'
def fades(stops, angle=90, box_=None):
    """Gradient through (offset, color, opacity) stops; box_ = (y0, y1) fixes it to the page instead of the shape"""
    i = s._id(); a = math.radians(angle); dx, dy = math.cos(a) / 2, math.sin(a) / 2; st = ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{q}"/>' for o, c, q in stops)
    s.defs.append((f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="0" y1="{box_[0]}" x2="0" y2="{box_[1]}">' if box_ else f'<linearGradient id="{i}" x1="{.5-dx:.3f}" y1="{.5-dy:.3f}" x2="{.5+dx:.3f}" y2="{.5+dy:.3f}">') + st + '</linearGradient>'); return f'url(#{i})'
# ------------------------------------------------------------------ the library: eight stories, corner view from below, built as a small 3-D model
def geisel(ox, oy, k, ZS=1.36, D=250, hc=-7):
    q = math.sqrt(.5); r = random.Random(4)
    LIT, MID, SHA, UND, DRK = '#fff3da', '#f7cfae', '#dd9a93', '#7d3f68', '#54264f'
    def pr(x, y, z):                                                      # x, y = plan (the near corner is -,-), z = up
        X, Y = (x - y) * q, (x + y) * q; t = D / (D + Y); return ox + k * X * t, oy - k * t * (z * ZS - hc) - k * hc
    def ring(w, nf=.40, n=.15): a, b = w * (1 - nf), w * (1 - n); return [(-w, a), (-w, -a), (-b, -a), (-a, -b), (-a, -w), (a, -w)]
    def wall(w, z0, z1, cols):
        P = ring(w)
        for (a, b), c in zip(zip(P, P[1:]), cols): s.path(quad([pr(*a, z1), pr(*b, z1), pr(*b, z0), pr(*a, z0)]), c)
    def glass(w, z0, z1, seed):
        """lit rooms behind the panes, with rows of colored books"""
        rr = random.Random(seed); P = ring(w); wall(w, z0, z1, ['#a34a4f', '#7a2f58', '#93414f', '#a34a4f', '#7a2f58'])
        pan = {}; spine = {}; people = []
        for e, (a, b) in enumerate(zip(P, P[1:])):
            n = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 2.05)); dark = e in (1, 4)
            f = lambda u, v: pr(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, z0 + (z1 - z0) * v)
            for i in range(n):
                u0, u1 = (i + .09) / n, (i + .91) / n; c = rr.choice(['#ffdc62', '#ffe58a', '#ffd04a', '#fff0b0', '#ffdc62'] if not dark else ['#ffc64a', '#ffb63e', '#ffd766', '#ffc64a'])
                pan.setdefault(c, []).append(quad([f(u0, .95), f(u1, .95), f(u1, .06), f(u0, .06)]))
                if (seed, e, i) in ((61, 0, 3), (61, 0, 12), (61, 2, 1), (61, 4, 6), (61, 4, 13), (51, 2, 2), (71, 0, 9), (71, 4, 4), (81, 2, 1)):      # somebody reading at the window
                    (hx, hy), (_, sy) = f((u0 + u1) / 2, .60), f((u0 + u1) / 2, .06); w_ = min(9.4, abs(f(u1, 0)[0] - f(u0, 0)[0]) * .47); h_ = w_ * .43; ty = hy + h_ * 1.15
                    people.append((oval(hx, hy, h_ * .92, h_ * 1.08) + rel([('M', hx - w_, sy), ('L', hx - w_, ty + w_ * .62), ('Q', hx - w_, ty + w_ * .06, hx - w_ * .36, ty), ('L', hx + w_ * .36, ty), ('Q', hx + w_, ty + w_ * .06, hx + w_, ty + w_ * .62), ('L', hx + w_, sy), 'Z']), rel([('M', hx - w_ * .62, ty + w_ * .86), ('Q', hx - w_ * .3, ty + w_ * .62, hx, ty + w_ * .92), ('Q', hx + w_ * .3, ty + w_ * .62, hx + w_ * .62, ty + w_ * .86), ('L', hx + w_ * .62, ty + w_ * 1.42), ('Q', hx + w_ * .3, ty + w_ * 1.2, hx, ty + w_ * 1.5), ('Q', hx - w_ * .3, ty + w_ * 1.2, hx - w_ * .62, ty + w_ * 1.42), 'Z']))); continue
                if rr.random() < .74:                                      # a bookcase in the window
                    m = 4 if n > 1 else 2
                    for j in range(m):
                        if rr.random() < .12: continue
                        g0, g1 = u0 + (u1 - u0) * (j + .08) / m, u0 + (u1 - u0) * (j + .92) / m; h = rr.uniform(.34, .50)
                        spine.setdefault(rr.choice(['#ff4f79', '#1f9e8f', '#2b7fff', '#ff7a35', '#8a3fd0', '#0f7a5a', '#e23a5e']), []).append(quad([f(g0, h), f(g1, h), f(g1, .06), f(g0, .06)]))
        for c, L in pan.items(): s.path(''.join(L), c)
        for c, L in spine.items(): s.path(''.join(L), c)
        if people: s.path(''.join(a for a, _ in people), '#6b2a5c'); s.path(''.join(b for _, b in people), '#ffffff')
    def slab(w, z0, z1, under=None):
        P = ring(w + .8)
        if under: s.path(quad([pr(*p, z0) for p in P + [(w * .86, w * .86)]]), under)
        wall(w + .8, z0, z1, [LIT, SHA, MID, LIT, SHA])
        for (a, b), c in zip(zip(P, P[1:]), ('#ffffff', MID, LIT, '#ffffff', '#f2bda6')): s.path(quad([pr(*a, z1), pr(*b, z1), pr(*b, z1 - .22), pr(*a, z1 - .22)]), c)
    F, H = 6.4, 4.5; B = [F + H * i for i in range(6)]; W = [16.5, 23.5, 31, 25, 19]; T = 1.15
    # roof hut, then floors 8, 7, 6 from the top down
    wall(7, B[5], B[5] + 2.2, [LIT, SHA, MID, LIT, SHA])
    slab(W[4], B[5] - .1, B[5] + 1.1, UND); glass(W[4], B[4] + 1, B[5] - .1, 81); slab(W[3], B[4] - .1, B[4] + 1.2, UND); glass(W[3], B[3] + 1, B[4] - .1, 71)
    slab(W[2], B[3] - .1, B[3] + 1.35, UND); glass(W[2], B[2] + 1.1, B[3] - .1, 61); slab(W[2], B[2] - .35, B[2] + 1.25, UND)
    # piers: straight foot, then 45 degrees outward to the edge of the widest floor
    foot, top, hw = 2.6, B[2] - .3, .9; prof = [(12.6, -.5), (12.6, foot + 1.6), (27.9, top), (31.4, top), (16.0, foot - .1), (16.0, -.5)]
    def pier(side, v, lit, dim):
        g = (lambda d, o, z: pr(-d, v + o, z)) if side == 'L' else (lambda d, o, z: pr(v + o, -d, z)) if side == 'R' else (lambda d, o, z: pr(d, v + o, z)) if side == 'l' else (lambda d, o, z: pr(v + o, d, z))
        for i, j in ((5, 4), (4, 3)): (d0, z0), (d1, z1) = prof[i], prof[j]; s.path(quad([g(d0, -hw, z0), g(d1, -hw, z1), g(d1, hw, z1), g(d0, hw, z0)]), lit if side in 'Ll' else dim)
        s.path(quad([g(d, -hw, z) for d, z in prof]), dim if side in 'Ll' else lit)
    for v in (15.6, 5.2, -5.2, -15.6): pier('l', v, '#6a3260', DRK); pier('r', v, DRK, '#6a3260')
    # floors 5 and 4 hang inside the hands
    glass(W[1], B[1] + 1, B[2] - .35, 51); slab(W[1], B[1] - .3, B[1] + 1.1, UND); glass(W[0], B[0] + 1, B[1] - .3, 41); slab(W[0], B[0] - .3, B[0] + 1.1, UND)
    wall(9.5, -.5, B[0] - .3, ['#ffb94a', '#a34a5f', '#ff9d45', '#ffb94a', '#c9604f']); P = ring(9.5)
    for (a, b) in zip(P, P[1:]):
        n = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 2.6))
        for i in range(n + 1): u = i / n; p = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u); s.line(*pr(*p, 0), *pr(*p, B[0] - .3), '#7a2f58', 2.6)
    for v in (15.6, 5.2, -5.2, -15.6): pier('L', v, LIT, SHA); pier('R', v, LIT, '#c98490')
    # the wide concrete base that steps down into the canyon
    for w, z0, z1 in ((22, -6.4, .5),):
        P = [(-w, w), (-w, -w), (w, -w)]
        for (a, b), c, e in zip(zip(P, P[1:]), ('#ffe3bf', '#d58f92'), ('#fff8e8', '#eeb8a4')):
            f = lambda u, z: pr(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, z)
            s.path(quad([f(0, z1), f(1, z1), f(1, z0), f(0, z0)]), c); s.path(quad([f(0, z1), f(1, z1), f(1, z1 - .5), f(0, z1 - .5)]), e)
            s.path(''.join(quad([f(u, -1.6), f(u + .055, -1.6), f(u + .055, -2.7), f(u, -2.7)]) for u in (.05, .15, .25, .35, .45, .55, .65, .75, .85)), '#ffcf52')
            s.path(quad([f(0, -3.5), f(1, -3.5), f(1, -3.85), f(0, -3.85)]), darken(c, .12))
# ------------------------------------------------------------------ plants of the mesa
def leaf(x, y, l, a, w=.17, bend=.16):
    """one sickle-shaped leaf from x,y, length l, direction a (radians)"""
    c, q = math.cos(a), math.sin(a); mx, my = x + c * l * .5, y + q * l * .5
    return rel([('M', x, y), ('Q', mx - q * l * (bend + w), my + c * l * (bend + w), x + c * l, y + q * l), ('Q', mx - q * l * (bend - w), my + c * l * (bend - w), x, y), 'Z'])
GUM = ('#1b7f6b', '#4fc08d', '#aef0b4')                                   # eucalyptus: shade, body, light
def gum_clump(seed, cols=GUM):
    """a tuft of hanging eucalyptus leaves, about 60 wide"""
    r = random.Random(seed); dk, md, lt = cols
    C = [(-15, -2, 15), (14, 0, 15), (0, -12, 17), (-3, 6, 15)]; C = [(a + r.uniform(-3, 3), b + r.uniform(-2, 2), c * r.uniform(.92, 1.08)) for a, b, c in C]
    d = ''.join(ball(*c) for c in C); hang = ''
    for i in range(13): t = i / 12; x = -28 + 56 * t + r.uniform(-2, 2); hang += leaf(x * .86, 4 + 7 * math.sin(math.pi * t), r.uniform(15, 25), math.radians(90 + (.5 - t) * 74 + r.uniform(-10, 10)), .15, r.choice((-.14, .14)))
    for i in range(7): a = math.radians(200 + i * 23 + r.uniform(-7, 7)); hang += leaf(math.cos(a) * 24, -4 + math.sin(a) * 19, r.uniform(9, 14), a + r.uniform(-.4, .4), .2, .1)
    s.path(d + hang, dk)
    m = ''.join(ball(a - 2.6, b - 3.6, c * .84) for a, b, c in C)
    for i in range(8): t = i / 7; m += leaf(-22 + 38 * t, 3 + 5 * math.sin(math.pi * t), r.uniform(10, 17), math.radians(96 + (.5 - t) * 60 + r.uniform(-9, 9)), .16, r.choice((-.12, .12)))
    s.path(m, md)
    s.path(''.join(leaf(r.uniform(-24, 6), r.uniform(-24, -4), r.uniform(8, 13), math.radians(r.uniform(35, 95)), .2, .12) for _ in range(11)), lt)
    s.path(''.join(leaf(r.uniform(-4, 22), r.uniform(-8, 10), r.uniform(8, 12), math.radians(r.uniform(60, 110)), .2, .12) for _ in range(6)), dk)
def trunk(P, W, lit='#ffe0c2', sha='#c97f8c'):
    s.path(quad(limb(P, W)), sha); s.path(quad(limb([(x - w * .16, y) for (x, y), w in zip(P, [W[min(len(W) - 1, round(i * (len(W) - 1) / (len(P) - 1)))] for i in range(len(P))])], [w * .62 for w in W])), lit)
def gum_tree(kind, CL):
    """eucalyptus about 300 tall, foot at 0,0"""
    T = {0: ([[(0, 0), (4, -62), (-5, -128), (4, -190), (9, -262)], [(-3, -112), (-24, -150), (-46, -178)], [(1, -156), (28, -186), (44, -214)], [(4, -196), (-14, -226), (-24, -254)]],
             [(-50, -182, 1.02), (46, -222, 1.08), (-28, -262, 1.0), (10, -272, 1.12), (-18, -214, .8), (24, -178, .72), (38, -258, .84), (-62, -146, .66)]),
         1: ([[(0, 0), (-6, -54), (-20, -120), (-24, -180), (-19, -236)], [(-6, -46), (14, -108), (26, -172), (41, -230)], [(-21, -130), (-46, -164), (-58, -188)], [(24, -160), (54, -186), (66, -200)]],
             [(-20, -240, 1.12), (42, -232, 1.12), (-62, -196, .94), (70, -198, .88), (-44, -226, .8), (12, -262, .92), (8, -196, .74), (-32, -168, .62)]),
         2: ([[(0, 0), (-3, -70), (6, -140), (0, -210), (3, -282)], [(4, -120), (26, -146), (36, -164)], [(2, -168), (-20, -194), (-34, -206)], [(1, -210), (22, -236), (30, -248)]],
             [(40, -170, .84), (-38, -212, .96), (32, -254, .98), (2, -290, 1.12), (-24, -258, .92), (20, -210, .66), (-12, -170, .56)])}[kind]
    for i, P in list(enumerate(T[0]))[::-1]: trunk(P, [18, 12, 10, 8, 5] if i == 0 else [8, 6, 4] if kind != 1 or i > 1 else [13, 10, 8, 5])
    s.path('M-1 -34q5 7 1 16q-5 -7 -1 -16zM2 -84q5 8 1 18q-5 -8 -1 -18z' if kind != 1 else 'M-4 -30q5 7 1 14q-5 -7 -1 -14zM-15 -92q5 8 1 16q-5 -8 -1 -16z', '#b06a86')
    for i, (x, y, k) in enumerate(T[1]): use(CL[(i + kind) % len(CL)], x, y, k)
PINE = ('#0a5344', '#1f8f4c', '#8fdc4a')
def needles(seed, n=17):
    """a round tuft of long pine needles, radius about 20, colored by use()"""
    r = random.Random(seed); d = []
    for i in range(n):
        a = 2 * math.pi * i / n + r.uniform(-.1, .1); L = r.uniform(16, 22); b = a + math.pi / n
        d += [(math.cos(a) * L, math.sin(a) * L), (math.cos(b) * 8.5, math.sin(b) * 8.5)]
    s.raw(f'<path d="{quad(d, 1)}"/>')
def fan(seed, n=9):
    """upper half of a needle tuft, for the lit side"""
    r = random.Random(seed); d = [(9, 3)]
    for i in range(n):
        a = math.radians(352 - 164 * i / (n - 1) + r.uniform(-5, 5)); L = r.uniform(15, 21); d.append((math.cos(a) * L, math.sin(a) * L))
        if i < n - 1: b = math.radians(352 - 164 * (i + .5) / (n - 1)); d.append((math.cos(b) * 7, math.sin(b) * 7))
    s.raw(f'<path d="{quad(d + [(-9, 3)], 1)}"/>')
def pine_pad(w, h, seed, NT, cols=PINE):
    """flat-topped cushion of needle tufts, centre at 0,0"""
    r = random.Random(seed); dk, md, lt = cols; n = round(w / 13)
    for i in range(n): t = i / (n - 1); x = -w / 2 + w * t; use(NT[i % 2], x, h * .20 * math.cos((t - .5) * 5) + r.uniform(-3, 3), r.uniform(.95, 1.15), r.uniform(0, 60), fill=dk)
    for i in range(n - 1): t = i / (n - 2); x = -w * .46 + w * .9 * t; use(NT[i % 2], x, -h * .34 * math.sin(math.pi * (t * .8 + .1)) + r.uniform(-3, 3), r.uniform(.95, 1.15), r.uniform(0, 60), fill=dk)
    for i in range(n - 1): t = i / (n - 2); x = -w * .47 + w * .84 * t; use(NT[i % 2], x, -h * .10 - h * .32 * math.sin(math.pi * (t * .8 + .1)) + r.uniform(-3, 3), r.uniform(.78, .95), r.uniform(0, 60), fill=md)
    for i in range(n - 2): t = i / (n - 3); x = -w * .46 + w * .74 * t; use(NT[2], x, -h * .06 - h * .40 * math.sin(math.pi * (t * .8 + .1)) + r.uniform(-3, 3), r.uniform(.62, .82), r.uniform(-14, 14), fill=lt)
def torrey(PP):
    """Torrey pine, bent by the sea wind; foot at 0,0, about 230 tall"""
    L, D = '#e79a6c', '#8f3f55'
    for P, W in (([(18, -92), (52, -112), (92, -112)], [9, 6, 4]), ([(-6, -58), (-34, -92), (-58, -112)], [10, 7, 4]), ([(26, -112), (6, -146), (-8, -166)], [9, 6, 4]), ([(48, -134), (90, -158), (112, -160)], [8, 6, 4]), ([(0, 0), (-10, -36), (4, -78), (36, -122), (58, -170), (64, -190)], [24, 18, 15, 11, 7, 4])): trunk(P, W, L, D)
    for i, (x, y, k) in enumerate(((100, -112, .8), (-62, -120, .86), (112, -164, .78), (-6, -172, .92), (62, -198, 1.0))): use(PP[i % len(PP)], x, y, k)
def bumps(x, y, w, h, n, seed=0):
    """flat-based mound with round bumps on top"""
    r = random.Random(f'{x:.0f}{y:.0f}{w:.0f}{seed}'); P = [(x - math.cos(math.pi * i / n) * w / 2, y - math.sin(math.pi * i / n) ** .8 * h * (r.uniform(.84, 1.06) if 0 < i < n else 0)) for i in range(n + 1)]
    d = f'M{f1(P[0][0])} {f1(P[0][1])}'
    for a, b in zip(P, P[1:]): c = math.hypot(b[0] - a[0], b[1] - a[1]); d += f'a{f1(c*.58)} {f1(c*.58)} 0 0 1 {f1(b[0]-a[0])} {f1(b[1]-a[1])}'
    return d + 'z'
def bush(x, y, w, cols, seed=0, dabs=6, hh=.50):
    """rounded coastal shrub, foot at x,y"""
    r = random.Random(f'{x:.0f}{y:.0f}{seed}'); dk, md, lt = cols; h = w * hh
    s.path(bumps(x, y, w, h, 6, seed), dk); s.path(bumps(x - w * .05, y - h * .06, w * .80, h * .84, 5, seed), md)
    D = []
    while len(D) < dabs:                                                    # leaf highlights, never crossing each other
        q = (r.uniform(-.38, .14), r.uniform(.30, .86))
        if ((q[0] + .05) / .40) ** 2 + (q[1] / .93) ** 2 < .80 and all(math.hypot((q[0] - a) * w, (q[1] - b) * h) > w * .10 for a, b in D): D.append(q)
    s.path(''.join(leaf(x + a * w, y - b * h, w * r.uniform(.06, .09), math.radians(-62 + 60 * (a + .38) / .52 + r.uniform(-8, 8)), .26, .05) for a, b in D), lt)
# ------------------------------------------------------------------ land
def ridge(P, base, lit, sha, seed=0):
    """mountain ridge through peaks and saddles P, with folded slopes"""
    r = random.Random(seed); s.path(quad(P + [(P[-1][0], base), (P[0][0], base)], 0), lit); d = ''
    for i in range(1, len(P) - 1):
        (x0, y0), (x1, y1), (x2, y2) = P[i - 1], P[i], P[i + 1]
        if y1 < y0 and y1 < y2: h = base - y1; d += quad([(x1, y1), (x2, y2), (x2 + r.uniform(0, 20), y2 + h * .3), (x1 + (x2 - x1) * .55, y1 + h * .62), (x1 + (x2 - x1) * .30, y1 + h * .50), (x1 + (x2 - x1) * .16, y1 + h * .78), (x1 - 4, y1 + h * .42), (x1 + 8, y1 + h * .24)], 0)
    s.path(d, sha)
def bluff(x0, x1, top, base, seed):
    """eroded sandstone cliff: buttresses between deep gullies, lit from the left"""
    r = random.Random(seed); V = [0, .10, .26, .44, .62, .80, 1]; LN = []; x = x0; left = 0
    while x < x1 + 60:                                                      # gully, ridge, gully, ridge ... every third or fourth gully cuts deep
        for kind in ('gully', 'ridge'):
            deep = kind == 'gully' and left <= 0
            if deep: left = r.choice((2, 3, 3, 4))
            j = [r.uniform(-7, 7) * (1 if i not in (0,) else .4) for i in range(len(V))]; push = r.uniform(-20, 20) if kind == 'ridge' else r.uniform(-7, 7)
            cut = r.uniform(26, 50) if deep else r.uniform(4, 14) if kind == 'gully' else r.uniform(-7, 3); belly = r.uniform(6, 13) if kind == 'ridge' else 0
            def P(v, x=x, j=j, push=push, cut=cut, belly=belly):
                i = min(len(V) - 2, max(0, next((q for q in range(len(V) - 1) if v <= V[q + 1]), len(V) - 2))); t = (v - V[i]) / (V[i + 1] - V[i]); X = max(x0, min(x1, x + j[i] + (j[i + 1] - j[i]) * t + push * v)); tp, bs = top(X) + cut, base(X); return X, tp + (bs - tp) * v + belly * math.sin(math.pi * min(1, v * 1.2))
            LN.append((P, deep, kind)); x += r.uniform(20, 52) if kind == 'gully' else r.uniform(16, 44)
        left -= 1
    def facets(v0, v1, odd, skip=0, sd=0):
        d = ''; q_ = random.Random(sd)
        for i, ((A, _, _), (B, _, _)) in enumerate(zip(LN, LN[1:])):
            if i % 2 != odd or q_.random() < skip: continue
            vv = [v0] + [v for v in V if v0 < v < v1] + [v1]; Q = [A(v) for v in vv] + [B(v) for v in vv[::-1]]
            if max(q[0] for q in Q) - min(q[0] for q in Q) > 2: d += quad(Q)
        return d
    s.path(facets(0, 1, 0), s.grad('#ff9a33', '#ffb83f', '#ffd877')); s.path(facets(0, 1, 1), s.grad('#cf3f45', '#e8683f', '#f79a4e'))
    s.path(facets(0, .10, 0), '#e8663a'); s.path(facets(0, .10, 1), '#a92f4c')
    for a, b, l, d, k in ((.22, .255, '#ffc861', '#ee7f49', .25), (.36, .44, '#ff9a38', '#d5523f', .12), (.52, .55, '#ffe09a', '#f59a5c', .3), (.66, .73, '#ffad40', '#e2683f', .15), (.84, .865, '#fff0bf', '#fbb873', .3)): s.path(facets(a, b, 0, k, a), l); s.path(facets(a, b, 1, k, a), d)
    d = e = ''
    for i, (A, deep, kind) in enumerate(LN[:-1]):
        if kind == 'gully':
            w = 7.5 if deep else 2.4; vv = [i / 8 for i in range(9)]; f = [0, .7, 1, .9, .8, .62, .5, .3, .1]
            Q = [A(v) for v in vv]; d += quad([(a - w * c * .4, b) for (a, b), c in zip(Q, f)] + [(a + w * c, b) for (a, b), c in list(zip(Q, f))[::-1]])
        for _ in range(2):
            v = r.uniform(.16, .86); a, b = A(v), LN[i + 1][0](v); X, Y = lerp(a, b, r.uniform(.25, .75))
            if x0 + 8 < X < x1 - 8 and abs(b[0] - a[0]) > 14: e += leaf(X, Y, r.uniform(10, 26), math.radians(90 + r.uniform(-9, 9)), .08, .02)
    s.path(d, '#8f2850'); s.path(e, '#b23a4c', opacity=.7)
    return LN
# ------------------------------------------------------------------ the wave
def bands(A, B, cols, n=7):
    """paper-cut bands between two curves A and B (same number of guide points)"""
    a, b = spline(A, n), spline(B, n); m = len(cols)
    for i, c in enumerate(cols):
        L = [lerp(p, q, i / m) for p, q in zip(a, b)]
        s.path(sm(L[::2] + ([] if len(L) % 2 else [L[-1]])) + ''.join(sm(([] if len(b) % 2 else [b[-1]]) + b[::2][::-1])).replace('M', 'L', 1) + 'z', c)
def streak(P, w, col, op=None):
    """long water line, thin at both ends"""
    s.path(quad(limb(P, [.6, w * .8, w, w * .7, .6], 5)), col, opacity=op)
def foam(P, r0, r1, n, seed, sha='#bfeee2', jit=.5, core='#ffffff', off=(5, 8)):
    """billows of white water along a line P"""
    r = random.Random(seed); Q = spline(P, 10); C = []
    for i in range(n):
        x, y = Q[min(len(Q) - 1, int(i / max(1, n - 1) * (len(Q) - 1)))]; z = r.uniform(r0, r1); C.append((x + r.uniform(-jit, jit) * z, y + r.uniform(-jit, jit) * z, z))
    s.path(''.join(ball(x + off[0] * z / 26, y + off[1] * z / 26, z) for x, y, z in C), sha); s.path(''.join(ball(x, y, z * .9) for x, y, z in C), core); return C
def curls(C, col, sw=5, every=2):
    """little swirl lines on billows"""
    s.path(''.join(f'M{f1(x-z*.42)} {f1(y+z*.18)}a{f1(z*.44)} {f1(z*.44)} 0 1 1 {f1(z*.62)} {f1(z*.24)}' for i, (x, y, z) in enumerate(C) if i % every == 0 and z > 12), stroke=col, sw=sw)
def drops(L, col='#ffffff'): s.path(''.join(ball(*d) for d in L), col)
def face_streaks(T, W, L, col, op, w=9):
    """lines of water drawn up the open face; L holds (start along the wave, start height, length, rise)"""
    a, b = spline(T, 10), spline(W, 10); N = len(a) - 1; g = lambda u, v: lerp(a[max(0, min(N, round(u * N)))], b[max(0, min(N, round(u * N)))], v)
    for u, v, l, h in L: streak([g(u - l * q, v - h * q ** 1.25) for q in (0, .2, .4, .6, .8, 1)], w, col, op)
def band_streaks(A, B, L, col, op, w=9):
    """lines that follow the curl; L holds (share between A and B, from, to)"""
    a, b = spline(A, 10), spline(B, 10); N = len(a) - 1
    for v, t0, t1 in L: streak([lerp(a[round((t0 + (t1 - t0) * q / 6) * N)], b[round((t0 + (t1 - t0) * q / 6) * N)], v) for q in range(7)], w, col, op)
def froth(P, W, seed, step=(16, 42), sha='#b9ecdf', core='#ffffff', off=(5, 8)):
    """a solid crest of white water along P with half-widths W and bumpy edges"""
    r = random.Random(seed); Q = spline(P, 14); n = len(Q) - 1
    def side(sg):
        out = []; i = 0
        while i < n:
            j = min(n, max(0, i + 1)); (x0, y0), (x1, y1) = Q[max(0, i - 2)], Q[min(n, i + 2)]; h = math.hypot(x1 - x0, y1 - y0) or 1; t = i / n * (len(W) - 1); k = min(len(W) - 2, int(t)); w = (W[k] + (W[k + 1] - W[k]) * (t - k)) * r.uniform(.72, 1.2)
            out.append((Q[i][0] - (y1 - y0) / h * w * sg, Q[i][1] + (x1 - x0) / h * w * sg)); d = r.uniform(*step) * (.45 + .55 * w / max(W))
            while i < n and d > 0: d -= math.hypot(Q[i + 1][0] - Q[i][0], Q[i + 1][1] - Q[i][1]); i += 1
        return out + [Q[n]]
    A, B = side(-1), side(1)[::-1]; d = f'M{f1(A[0][0])} {f1(A[0][1])}'
    for a, b in zip(A + B, (A + B)[1:] + [A[0]]):
        c = math.hypot(b[0] - a[0], b[1] - a[1])
        if c > .5: d += f'a{f1(c*.56)} {f1(c*.56)} 0 0 1 {f1(b[0]-a[0])} {f1(b[1]-a[1])}'
    d += 'z'
    s.raw(f'<g transform="translate({off[0]} {off[1]})">'); s.path(d, sha); s.raw('</g>'); s.path(d, core); return A
def claws(L, sha='#b9ecdf', core='#ffffff'):
    """fingers of foam that hang from the lip: x, y, direction, length, width, bend"""
    for dx, dy, c in ((5, 7, sha), (0, 0, core)):
        for x, y, a, l, w, b in L:
            q = math.radians(a); ux, uy = math.cos(q), math.sin(q); P = [(x + dx + ux * l * v - uy * b * l * math.sin(math.pi * v * .8), y + dy + uy * l * v + ux * b * l * math.sin(math.pi * v * .8)) for v in (0, .3, .62, 1)]
            s.path(quad(limb(P, [w, w * .8, w * .56, w * .5], 6)), c); s.circle(*P[-1], w * .40, c)
# ------------------------------------------------------------------ Chip on a surfboard
def board(x, y, k=1, rot=0):
    """long board seen from the side and a little from above, nose to the right"""
    deck = 'M-318 4C-300 -12 -262 -23 -180 -31C-40 -42 170 -46 344 -34C300 -10 150 16 -40 22C-170 26 -290 24 -318 4z'
    with s.at(x, y, k, rot):
        s.path('M-262 14C-274 44 -300 62 -322 70C-292 72 -250 62 -226 22zM-196 20C-204 40 -222 54 -240 60C-214 62 -182 52 -164 22z', '#0b3f8e')
        s.path('M-318 4C-290 24 -170 26 -40 22C150 16 300 -10 344 -34C322 -2 190 40 -30 44C-190 46 -300 34 -318 4z', '#e0762c'); s.path('M-318 4C-290 24 -170 26 -40 22C150 16 300 -10 344 -34C318 -12 170 24 -36 30C-180 34 -296 26 -318 4z', '#ffffff')
        s.path(deck, '#ffd23f'); c = s.clip(f'<path d="{deck}"/>')
        s.raw(f'<g clip-path="{c}">')
        for a, w, q in ((206, 40, '#ff4f79'), (254, 16, '#ffffff'), (278, 90, '#1fa8c9'), (-330, 62, '#1fa8c9'), (-262, 14, '#ffffff'), (-242, 34, '#ff4f79')): s.path(f'M{a} -60h{w}l-34 100h{-w}z', q)
        s.path(oval(-22, -8, 168, 17), '#e3a51c'); s.path('M-318 8C-200 -10 120 -18 344 -34', stroke='#c97a26', sw=4); s.path('M-300 -8C-200 -26 40 -40 220 -41', stroke='#ffffff', sw=6, opacity=.85); s.raw('</g>')
def surf_chip(x, y, size=262, rot=-8, col='#ff4f79'):
    s.raw(f'<g transform="rotate(-4 {x} {y+200})">')
    k = size / 200; a = math.radians(rot); at = lambda u, v: (x + k * (u * math.cos(a) - v * math.sin(a)), y + k * (u * math.sin(a) + v * math.cos(a)))
    skin, SUIT, SUIT_D, SUIT_L, LIME = darken(col, .10), '#26349a', '#161f66', '#4a63d8', '#c6f24a'
    # legs: thigh in the suit, bare shin and foot, knees bent
    def leg(h, kn, an, toe):
        s.path(quad(limb([kn, lerp(kn, an, .5), an], [27, 23, 19], 4)), skin); fx, fy = an; t = toe
        s.path(rel([('M', fx - 13 * t, fy - 8), ('C', fx - 24 * t, fy + 4, fx - 22 * t, fy + 17, fx - 8 * t, fy + 17), ('L', fx + 40 * t, fy + 17), ('C', fx + 54 * t, fy + 16, fx + 52 * t, fy + 2, fx + 38 * t, fy + 2), ('C', fx + 22 * t, fy + 2, fx + 16 * t, fy - 4, fx + 11 * t, fy - 10), 'Z']), skin)
        s.path(''.join(ball(fx + (47 - 8.6 * i) * t, fy + 3.4 - i * .9, 5.4 - i * .35) for i in range(4)), lighten(col, .16)); s.path(f'M{f1(fx-12*t)} {f1(fy+16)}h{f1(54*t)}', stroke=darken(col, .3), sw=4)
        s.path(quad(limb([h, lerp(h, kn, .55), kn, lerp(kn, an, .22)], [36, 35, 33, 29], 5)), SUIT); s.circle(*kn, 16.5, SUIT)
        p, q = lerp(kn, an, .20), lerp(kn, an, .40)
        n = (-(an[1] - kn[1]), an[0] - kn[0]); L = math.hypot(*n); n = (n[0] / L * 14.5, n[1] / L * 14.5); s.poly([(p[0] + n[0], p[1] + n[1]), (q[0] + n[0] * .95, q[1] + n[1] * .95), (q[0] - n[0] * .95, q[1] - n[1] * .95), (p[0] - n[0], p[1] - n[1])], LIME)
    lh, rh = at(-40, 78), at(42, 78)
    leg(rh, (rh[0] + 82, rh[1] + 38), (rh[0] + 62, rh[1] + 94), 1)
    leg(lh, (lh[0] - 74, lh[1] + 26), (lh[0] - 40, lh[1] + 86), -1)
    ank = (lh[0] - 45, lh[1] + 70); s.path(f'M{f1(ank[0]-10)} {f1(ank[1])}C{f1(ank[0]-60)} {f1(ank[1]-26)} {f1(ank[0]-66)} {f1(ank[1]+34)} {f1(ank[0]-100)} {f1(ank[1]+30)}S{f1(ank[0]-126)} {f1(ank[1]+22)} {f1(ank[0]-134)} {f1(ank[1]+44)}', stroke='#1d1238', sw=4.5); s.path(f'M{f1(ank[0]-13)} {f1(ank[1])}h26', stroke='#1d1238', sw=9)
    # arms: one leads the way, one keeps the balance
    def arm(p, b, h, cuff=.42):
        Q = [((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * b[0] + t * t * h[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * b[1] + t * t * h[1]) for t in (i / 20 for i in range(21))]; c = int(20 * cuff)
        s.path('M' + 'L'.join(f'{f1(u)} {f1(v)}' for u, v in Q), stroke=skin, sw=17 * k); s.path('M' + 'L'.join(f'{f1(u)} {f1(v)}' for u, v in Q[:c + 1]), stroke=SUIT, sw=21 * k, cap='butt')
        s.path(f'M{f1(Q[c-1][0])} {f1(Q[c-1][1])}L{f1(Q[c+1][0])} {f1(Q[c+1][1])}', stroke=LIME, sw=21 * k, cap='butt'); s.glove(*h, size)
    L0, R0 = at(-82, 14), at(82, 14)
    arm(R0, (R0[0] + 72, R0[1] + 40), (R0[0] + 146, R0[1] - 8)); arm(L0, (L0[0] - 92, L0[1] + 44), (L0[0] - 146, L0[1] - 22))
    # the kit's own Chip, without its legs, and with a wetsuit under the memory blocks
    n = len(s.out); s.chip(x, y, size, pose='stand', mood='joy', color=col, arms=False, shadow=False, rotate=rot, look=(6, -1)); part = s.out[n:]; del s.out[n:]
    body = [part[0]] + part[7:]; i = next(j for j, e in enumerate(body) if 'M-84 -50a36 36' in e)
    m = len(s.out); neck = 'M-100 -34C-88 -8 -66 4 -46 8H46C66 4 88 -8 100 -34V58a42 42 0 0 1 -42 42H-58a42 42 0 0 1 -42 -42z'
    s.path(neck, SUIT); s.path('M100 -20V58a42 42 0 0 1 -42 42H-58a42 42 0 0 1 -38 -24C-40 92 70 84 100 -20z', SUIT_D); s.path('M-100 -34C-88 -8 -66 4 -46 8', stroke=LIME, sw=7); s.path('M100 -34C88 -8 66 4 46 8', stroke=LIME, sw=7)
    s.path('M-88 78Q-66 70 -44 78T0 78T44 78T86 74L80 88Q62 94 44 88T0 88T-44 88T-76 92z', LIME); s.path('M-95 20V52', stroke=SUIT_L, sw=6); suit = s.out[m:]; del s.out[m:]
    s.out += body[:i + 1] + suit + body[i + 1:]
    s.raw('</g>')
# ------------------------------------------------------------------ life below the waterline
def shark(x, y, k=1, flip=False, rot=0, seed=1):
    """leopard shark, 410 long, nose to the right"""
    TOP, BEL, DK, SAD, RIM = '#c79f78', '#fff0d2', '#9a7060', '#55323f', '#f2d3a0'; r = random.Random(seed)
    B = 'M204 -1C196 -12 176 -21 150 -26C126 -31 102 -34 82 -35C-6 -36 -70 -22 -126 -14C-150 -16 -182 -34 -210 -50C-206 -38 -201 -31 -196 -27L-203 -21C-186 -12 -168 -4 -152 2C-156 8 -160 14 -164 21C-150 18 -138 12 -126 6C-90 13 -30 24 40 27C96 29 140 23 172 15C188 11 202 6 204 -1z'
    with s.at(x, y, k, rot, flip):
        s.path('M58 20C40 34 20 48 4 56C18 57 60 50 92 26z', DK); s.path('M-28 18C-40 28 -54 36 -64 39C-50 41 -20 34 2 24z', DK)                      # far fins
        s.path('M84 -33C72 -52 52 -72 32 -80C36 -64 30 -48 18 -34zM-44 -26C-54 -42 -68 -54 -84 -60C-80 -46 -84 -34 -94 -19zM-70 10C-80 20 -92 28 -102 31C-98 22 -100 16 -98 8z', TOP)
        s.path('M58 -34C52 -48 44 -62 33 -78C36 -64 30 -48 18 -34zM-64 -23C-70 -36 -76 -48 -83 -58C-80 -46 -84 -34 -94 -19z', DK)
        s.path(B, TOP); c = s.clip(f'<path d="{B}"/>'); s.raw(f'<g clip-path="{c}">')
        s.path('M210 2C160 8 110 8 60 8C0 8 -70 -2 -210 -4V60H210z', BEL); s.path('M210 6C160 14 100 18 40 17C-30 15 -90 6 -160 6V60H210z', '#f3d6b4')
        for i in range(11):                                                 # saddles along the back, spots between them
            X = 138 - i * 30 + r.uniform(-3, 3); w = 10.5 - i * .32; h = 26 - i * 1.0 if i < 9 else 15; Y = -36 + abs(X - 60) * .05 + (6 if i > 7 else 0)
            s.path(sm([(X - w, Y - 6), (X + w, Y - 6), (X + w * .9, Y + h * .55), (X + w * .35, Y + h), (X - w * .5, Y + h * .92), (X - w * .95, Y + h * .5)], True), SAD); s.path(oval(X - w * .1, Y + h * .42, w * .38, h * .22), '#8d5b56')
        s.path(''.join(oval(122 - i * 30 + r.uniform(-3, 3), -4 - i * .5 + r.uniform(-2, 2), 5.6 - i * .22, 4.6 - i * .16) for i in range(9)) + ''.join(oval(150 - i * 33, 4 - i * .3 + r.uniform(-2, 2), 3, 2.6) for i in range(7)), SAD); s.raw('</g>')
        s.path('M196 -9C176 -21 150 -26 126 -30C104 -34 90 -35 82 -35M20 -34C0 -32 -22 -30 -42 -26', stroke=RIM, sw=4)
        s.path('M34 -74C44 -66 60 -50 70 -36M-82 -56C-72 -48 -60 -38 -52 -28', stroke=RIM, sw=3.5)
        s.path(''.join(f'M{118-i*8} {-13+i*.6}q-5 9 -1 19' for i in range(5)), stroke=DK, sw=3)
        s.path('M96 14C86 36 66 56 44 68C48 46 54 30 62 16z', TOP); s.path('M80 18C72 38 58 56 46 66C50 46 54 30 62 16z', DK); s.path('M96 14C88 32 74 48 60 58', stroke=RIM, sw=3)
        s.ellipse(166, -9, 6.4, 5.2, '#fff3cf'); s.ellipse(167, -9, 3.6, 4.4, NIGHT); s.circle(168.4, -10.6, 1.3, '#ffffff'); s.path('M196 5Q184 13 170 11', stroke='#7a4450', sw=3.2)
def garibaldi(x, y, k=1, flip=False, rot=0):
    """California's bright orange state fish, about 100 long, nose to the right"""
    O, D, L = '#ff7a1c', '#dc4420', '#ffc15a'
    with s.at(x, y, k, rot, flip):
        s.path('M-30 -4C-44 -26 -58 -30 -66 -24C-58 -14 -56 -6 -52 0C-56 6 -58 14 -66 24C-58 30 -44 26 -30 4z', D); s.path('M-34 -6C-44 -20 -54 -25 -61 -22C-54 -14 -52 -6 -48 0C-52 6 -53 10 -57 17', stroke=O, sw=5)
        s.path('M26 -24C12 -40 -14 -42 -40 -30C-46 -22 -44 -14 -36 -10zM0 24C-8 40 -28 42 -42 32C-44 22 -40 12 -34 8z', D); s.path('M20 -27C6 -36 -16 -38 -36 -29M-6 28C-14 36 -26 37 -36 31', stroke=O, sw=4.5)
        s.path('M50 2C42 -18 22 -29 0 -28C-22 -27 -36 -14 -38 0C-36 14 -20 27 2 27C24 27 42 18 50 2z', O); s.path('M50 2C42 18 24 27 2 27C-20 27 -36 14 -38 0C-20 12 20 16 50 2z', D, opacity=.7); s.path('M36 -13C24 -23 8 -25 -8 -22', stroke=L, sw=5.5)
        s.path('M8 2C-2 -6 -14 -6 -20 0C-14 10 -2 12 8 8z', D); s.path('M4 3C-4 -1 -10 -1 -15 1', stroke=O, sw=3); s.circle(30, -5, 6, '#fff6d8'); s.circle(31.4, -5, 3.6, NIGHT); s.path('M49 4q-5 3 -9 2', stroke='#8a2418', sw=3)
def kelp_blade(lit='#e7c12f', mid='#bf9a1c', dk='#7f7418'):
    """one blade of giant kelp with its float, growing to the right from 0,0; about 88 long"""
    E = 'M12 -1C22 -13 38 -11 48 -13C60 -15 74 -10 90 2C76 8 62 13 48 10C36 9 22 10 12 3z'
    s.path(E, mid); s.path('M12 1C30 0 60 2 90 2C76 8 62 13 48 10C36 9 22 10 12 3z', dk); s.path('M18 -3C32 -7 54 -8 72 -3', stroke=lit, sw=3.4); s.ellipse(8, 0, 9, 6.2, lit); s.path('M0 3C5 7 13 6 16 1C12 3 6 4 0 3z', mid)
def kelp(P, KB, n, k=1, seed=1, col='#8f7c1a'):
    """a strand of giant kelp along points P (root first)"""
    r = random.Random(seed); Q = spline(P, 12); s.path(sm(P), stroke=col, sw=7 * k)
    for i in range(n):
        t = (i + .6) / n; j = min(len(Q) - 2, int(t * (len(Q) - 1))); x, y = Q[j]; dx, dy = Q[j + 1][0] - x, Q[j + 1][1] - y; a = math.degrees(math.atan2(dy, dx)); sd = 1 if i % 2 else -1
        z = k * r.uniform(.82, 1.12) * (1 - .35 * t); s.raw(f'<use href="#{KB}" transform="translate({f1(x)} {f1(y)}) rotate({f1(a+sd*(48+r.uniform(-12,14)))}) scale({z:.2f} {z*sd:.2f})"/>')
def anchovy(back='#2c8fb4', side='#d9f6ff'):
    s.path('M17 0C11 -5 0 -6 -10 -2L-18 -6L-15 0L-18 6L-10 2C0 6 11 5 17 0z', side); s.path('M17 0C11 -5 0 -6 -10 -2L-18 -6L-15 0C-6 -1 6 -1 17 0z', back); s.circle(11.5, -.6, 1.5, NIGHT)
def urchin(x, y, r, c='#7a3fd0'):
    n = 26; s.poly([(x + math.cos(2 * math.pi * i / n) * r * (1 if i % 2 else .62), y + math.sin(2 * math.pi * i / n) * r * (1 if i % 2 else .62)) for i in range(n)], darken(c, .25)); s.circle(x - r * .06, y - r * .08, r * .60, c); s.path(f'M{f1(x-r*.34)} {f1(y-r*.12)}a{f1(r*.4)} {f1(r*.4)} 0 0 1 {f1(r*.32)} {f1(-r*.26)}', stroke=lighten(c, .45), sw=r * .13)
def rock(P, lit='#a07ab8', body='#75509a', sha='#4d3379'):
    """sea-floor rock from its outline (left foot, over the top, right foot)"""
    s.path(quad(P), body); n = len(P); c = (sum(p[0] for p in P) / n, sum(p[1] for p in P) / n + 12)
    s.path(''.join(quad([P[i], P[i + 1], lerp(P[i + 1], c, .5), lerp(P[i], c, .42)]) for i in range(0, max(1, n // 2 - 1))), lit); s.path(quad([P[n // 2]] + P[n // 2 + 1:] + [lerp(P[-1], c, .3), lerp(P[n // 2], c, .7)]), sha)
def anemone(x, y, r, c='#7ff0a0', d='#1fa870'):
    s.path(f'M{f1(x-r*.55)} {f1(y)}L{f1(x-r*.42)} {f1(y-r*.7)}H{f1(x+r*.42)}L{f1(x+r*.55)} {f1(y)}z', d)
    s.path(''.join(quad(limb([(x + r * .5 * math.cos(math.radians(a)), y - r * .62 + r * .12 * math.sin(math.radians(a))), (x + r * .9 * math.cos(math.radians(a)), y - r * .9 - r * .2 * abs(math.sin(math.radians(a * 1.0)))), (x + r * 1.02 * math.cos(math.radians(a)), y - r * (1.0 + .45 * math.sin(math.radians(a))))], [r * .2, r * .16, r * .1], 3)) for a in range(4, 180, 19)), c); s.path(''.join(ball(x + r * 1.02 * math.cos(math.radians(a)), y - r * (1.0 + .45 * math.sin(math.radians(a))), r * .085) for a in range(4, 180, 19)), '#ff9ad0'); s.ellipse(x, y - r * .66, r * .44, r * .13, '#d8ffd8')
def ray(x, y, k=1):
    """round stingray resting on the sand"""
    with s.at(x, y, k):
        s.path('M52 -2C84 2 112 -4 142 8C112 4 84 10 52 8z', '#a87a4a'); s.path('M92 0l10 -7l4 8z', '#7a5230'); s.path('M-70 4C-58 -14 -30 -24 0 -24C32 -24 56 -12 66 4C44 14 -44 16 -70 4z', '#c4945c'); s.path('M-70 4C-44 12 40 12 66 4C44 14 -44 16 -70 4z', '#8f6238'); s.path('M-46 -11C-24 -20 6 -22 28 -17', stroke='#eec48a', sw=4)
        s.path(''.join(oval(a, b, 5, 2.6) for a, b in ((-14, -10), (8, -13), (26, -7), (-2, -2), (18, 1), (40, 0), (-28, -2))), '#8f6238'); s.ellipse(-46, -8, 5.4, 4.6, '#8f6238'); s.ellipse(-34, -13, 5.4, 4.6, '#8f6238'); s.circle(-47, -9.4, 2.8, '#ffe9a0'); s.circle(-35, -14.4, 2.8, '#ffe9a0'); s.circle(-47.6, -9.4, 1.4, NIGHT); s.circle(-35.6, -14.4, 1.4, NIGHT)
def shell(x, y, r, c='#ff9ab0', rot=0):
    with s.at(x, y, r / 20, rot): s.path('M-6 6C-22 2 -24 -14 -12 -20C-4 -26 4 -26 12 -20C24 -14 22 2 6 6z', c); s.path('M0 5L-13 -17M0 5L-4 -22M0 5L5 -22M0 5L14 -17', stroke=darken(c, .28), sw=2.4); s.path('M-7 5h14v5h-14z', darken(c, .2))
def dollar(x, y, r): s.ellipse(x + 1.5, y + 2.5, r, r * .55, '#c98f58'); s.ellipse(x, y, r, r * .55, '#fff6e0'); s.path(''.join(f'M{f1(x)} {f1(y)}L{f1(x+math.cos(a)*r*.5)} {f1(y+math.sin(a)*r*.28)}' for a in (math.radians(-90 + 72 * i) for i in range(5))), stroke='#d9a878', sw=r * .13)
# ------------------------------------------------------------------ the research pier, drawn in real perspective (units: meters)
def pp(l, w, h, HZ=1566, HC=8.36):
    """l along the pier from the sea end, w across it (0 = near side), h above the water"""
    X, Z = .18 + .0232 * (l * .758 - w * .652), 1 + .0232 * (l * .652 + w * .758); return 872 + 1000 * X / Z, HZ - 23.2 * (h - HC) / Z
def pscale(l, w=0): return 23.2 / (1 + .0232 * (l * .652 + w * .758))
CON = ('#fff0d8', '#eebfa2', '#c27f8c', '#6d3a63')                         # concrete: lit, side, shade, underside
def pier_box(l0, l1, w0, w1, h0, h1, lit, side):
    s.path(quad([pp(l0, w1, h1), pp(l0, w0, h1), pp(l0, w0, h0), pp(l0, w1, h0)]), lit); s.path(quad([pp(l0, w0, h1), pp(l1, w0, h1), pp(l1, w0, h0), pp(l0, w0, h0)]), side)
def pier(L=118, n=13):
    G = lambda l: max(0, (l - 58) * .066)                                   # the beach rises toward the shore
    def pile(l, w, lit, sha):
        (x, y0), (_, y1), k = pp(l, w, 9.4), pp(l, w, G(l)), pscale(l, w) * .52
        s.path(box(x - k, y0, 2 * k, y1 - y0), sha); s.path(box(x - k, y0, .95 * k, y1 - y0), lit)
        if G(l) == 0:                                                      # mussels below the tide line, ripples around the foot
            q = pp(l, w, 1.75)[1]; r = random.Random(f'{l}{w}'); s.path(quad([(x - k * 1.05, q + k * .30), (x - k * .62, q), (x - k * .2, q + k * .22), (x + k * .25, q - k * .1), (x + k * .7, q + k * .2), (x + k * 1.05, q + k * .05), (x + k * 1.05, y1), (x - k * 1.05, y1)]), '#563a7c')
            s.path(''.join(leaf(x + r.uniform(-.8, .5) * k, q + (y1 - q) * r.uniform(.15, .85), k * .62, r.uniform(-.6, .9), .3, .05) for _ in range(9)), '#8069b8'); s.path(''.join(leaf(x + r.uniform(-.7, .6) * k, q + (y1 - q) * r.uniform(.15, .85), k * .5, r.uniform(-.6, .9), .3, .05) for _ in range(5)), '#a48fd6')
            s.path(oval(x, y1, k * 2.5, k * .62), '#ffffff'); s.path(oval(x, y1 + k * .1, k * 1.75, k * .36), '#7fe6d2'); s.path(box(x - k * 1.05, y1 - k * .5, 2.1 * k, k * .55), '#563a7c')
    ls = [2 + i * (L - 3) / (n - 1) for i in range(n)][::-1]
    s.path(quad([pp(0, 0, 9.3), pp(L, 0, 9.3), pp(L, 6.7, 9.3), pp(0, 6.7, 9.3)]), CON[3])
    for l in ls: pile(l, 6, '#a8697f', '#7d4a74')
    for l in ls: s.path(quad([pp(l, 0, 9.4), pp(l, 6.7, 9.4), pp(l, 6.7, 8.4), pp(l, 0, 8.4)]), '#8a5076')
    for l in ls: pile(l, .7, CON[0], CON[2])
    pier_box(0, L, 0, 6.7, 9.1, 10.2, CON[0], CON[1]); s.path(quad([pp(0, 0, 10.2), pp(L, 0, 10.2), pp(L, 0, 9.92), pp(0, 0, 9.92)]), '#ffe3c6')
    for l in ls: s.path(quad([pp(l - .3, 0, 9.9), pp(l + .3, 0, 9.9), pp(l + .3, 0, 9.1), pp(l - .3, 0, 9.1)]), '#d99a94')
def rail(L=118, side=0, col='#fff6e6', l0=0):
    d = ''.join('M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in (pp(l0, side, h), pp(L, side, h))) for h in (10.75, 11.3)); s.path(d, stroke=col, sw=2.6)
    l = l0
    while l < L: k = pscale(l, side); s.line(*pp(l, side, 10.2), *pp(l, side, 11.4), col, max(1.6, k * .15)); l += 3.2 + l * .012
def pier_end_rail(col='#ffffff'):
    s.path(''.join('M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in (pp(0, 0, h), pp(0, 6.7, h))) for h in (10.75, 11.3)), stroke=col, sw=2.8)
    for w in (0, 1.7, 3.4, 5, 6.7): s.line(*pp(0, w, 10.2), *pp(0, w, 11.4), col, 3.4)
def hut():
    """little lab at the sea end"""
    pier_box(7.4, 15, 1, 5.6, 10.2, 13.9, '#ffffff', '#f3b9a2'); pier_box(7.0, 15.4, .7, 5.9, 13.9, 14.5, '#2ec4b6', '#178a8c')
    f = lambda w0, w1, h0, h1: quad([pp(7.4, w1, h1), pp(7.4, w0, h1), pp(7.4, w0, h0), pp(7.4, w1, h0)]); g = lambda l0, l1, h0, h1: quad([pp(l0, 1, h1), pp(l1, 1, h1), pp(l1, 1, h0), pp(l0, 1, h0)])
    s.path(f(3.5, 5.1, 11.6, 13.1), '#ffd23f'); s.path(f(1.5, 2.8, 10.2, 13.0), '#ff4f79'); s.path(g(8.1, 9.8, 11.9, 13.2) + g(12.4, 14.2, 11.9, 13.2), '#ffcf52'); s.path(g(10.4, 11.8, 10.2, 13.1), '#b9506f')
    x, y = pp(8.2, 4.6, 14.5); s.line(x, y, x, y - 46, '#fff6e6', 4); s.line(x - 15, y - 44, x + 15, y - 44, '#fff6e6', 3); s.path(ball(x - 15, y - 42, 4.6) + ball(x + 15, y - 42, 4.6), '#ff4f79')
    s.path(f'M{f1(x+20)} {f1(y)}v-18q14 -14 28 0v18z', '#ffffff'); s.path(f'M{f1(x+34)} {f1(y)}v-24q10 2 14 7v17z', '#d3dcec')
def crane():
    """davit at the end of the pier lowers a sampling bucket, as scientists here have done every day since 1916"""
    x, y = pp(.8, 5.2, 10.2); s.path(f'M{f1(x)} {f1(y)}V{f1(y-66)}Q{f1(x)} {f1(y-92)} {f1(x-24)} {f1(y-92)}H{f1(x-38)}', stroke='#c8860a', sw=11); s.path(f'M{f1(x-2)} {f1(y)}V{f1(y-66)}Q{f1(x-2)} {f1(y-93)} {f1(x-24)} {f1(y-94)}H{f1(x-38)}', stroke='#ffc42e', sw=7)
    x += 20; s.line(x - 57, y - 90, x - 57, y + 58, '#fff6e6', 2.6); s.path(f'M{f1(x-70)} {f1(y+58)}h26l-4 25h-18z', '#ff4f79'); s.path(f'M{f1(x-54)} {f1(y+58)}h10l-4 25h-9z', '#c92f63'); s.path(f'M{f1(x-68)} {f1(y+58)}q11 -17 22 0', stroke='#fff6e6', sw=3)
def lamp(l, w=.35):
    k = pscale(l); (x, y), (_, t) = pp(l, w, 10.2), pp(l, w, 14.6); s.line(x, y, x, t, '#7d3f68', max(2.2, k * .2)); s.circle(x, t, k * .62, '#fff0a8', opacity=.45); s.circle(x, t, k * .36, '#fff6cf')
def nest(x, y, k=1):
    """osprey nest of sticks on a platform, with two chicks; x,y = middle of the platform"""
    r = random.Random(12)
    with s.at(x, y, k):
        for cx, m in ((-17, 1), (17, 0)):                                  # chicks with open bills
            s.path(sm([(cx - 13, -28), (cx - 13, -50), (cx, -62), (cx + 13, -50), (cx + 13, -28)], True), '#fff4e2'); s.path(sm([(cx + 1, -61), (cx + 13, -50), (cx + 13, -28), (cx + 3, -28), (cx + 7, -46)], True), '#e6c7b4')
            s.path(f'M{cx+3} -52q-12 -5 -16 3q8 4 15 4z', '#4a2a3e'); s.circle(cx - 3, -49, 3, '#ffc42e'); s.circle(cx - 3.4, -49, 1.7, NIGHT)
            s.path(f'M{cx-10} -47l-13 -7l5 9zM{cx-10} -42l-12 5l13 2z', '#3a2140'); s.path(f'M{cx-9} -46l-7 1.5l7 3z', '#ff8a7a')
        s.path('M-62 -34C-56 -2 -30 4 0 4S56 -2 62 -34C30 -22 -30 -22 -62 -34z', '#7a4636')
        for c, n in (('#5a2f35', 16), ('#a8683f', 20), ('#d9a066', 14)):
            d = ''
            for _ in range(n): t = r.uniform(-1, 1); a = r.uniform(-.5, .5) + t * .35; L = r.uniform(18, 34); X, Y = t * 50, -14 - 14 * abs(t) + r.uniform(-11, 11); d += f'M{f1(X-math.cos(a)*L)} {f1(Y+math.sin(a)*L*.8)}L{f1(X+math.cos(a)*L)} {f1(Y-math.sin(a)*L*.8)}'
            s.path(d, stroke=c, sw=4.2)
        s.rect(-56, 2, 112, 9, '#8a5076', r=2); s.rect(-56, 2, 112, 4, '#eebfa2', r=2)
def palm(x, y, h, k=1, lean=0):
    """tall fan palm, foot at x,y"""
    r = random.Random(f'{x}{h}'); P = [(x, y), (x + lean * .3, y - h * .5), (x + lean, y - h)]; s.path(quad(limb(P, [9 * k, 6.5 * k, 6 * k])), '#8a4f56'); s.path(quad(limb([(a - 1.4 * k, b) for a, b in P], [4.6 * k, 3.4 * k, 3 * k])), '#d99a7c'); X, Y = P[-1]
    s.path(sm([(X - 9 * k, Y + 2), (X - 7 * k, Y + 26 * k), (X, Y + 31 * k), (X + 7 * k, Y + 26 * k), (X + 9 * k, Y + 2)], True), '#a8743f')
    for n, L, c, o in ((13, 40, '#0f5b43', 2), (11, 34, '#2a9a4e', -2), (6, 25, '#9be04e', -5)):
        d = ''
        for i in range(n): a = math.radians((-196 if n > 6 else -182) + (212 if n > 6 else 120) * i / (n - 1) + r.uniform(-4, 4)); d += leaf(X, Y + o * k, L * k * r.uniform(.9, 1.08), a, .17, .10 if math.cos(a) > 0 else -.10)
        s.path(d, c)
def umbrella(x, y, k, c1, c2):
    s.ellipse(x + 8 * k, y + 1, 26 * k, 4.6 * k, '#c98f58', opacity=.6); s.line(x, y, x + 3 * k, y - 32 * k, '#fff6e6', 2.6 * k); O = [(x + 3 * k + 26 * k * math.cos(math.radians(a)), y - 26 * k + 17 * k * math.sin(math.radians(a))) for a in range(180, 361, 30)]; T_ = (x + 3 * k, y - 45 * k)
    for i, (a, b) in enumerate(zip(O, O[1:])): s.path(quad([(x + 3 * k, y - 26 * k), a, b]), c1 if i % 2 else c2)
    s.path(quad([(x + 3 * k, y - 26 * k)] + O[4:]), NIGHT, opacity=.14)
# ------------------------------------------------------------------ osprey bringing a fish home, flying to the left
def quill(b, t, w, blunt=.62):
    """a flight feather from b to its tip t"""
    L = math.hypot(t[0] - b[0], t[1] - b[1]) or 1; dx, dy = (t[0] - b[0]) / L, (t[1] - b[1]) / L; p = lambda a, v: (b[0] + dx * L * a - dy * w * v, b[1] + dy * L * a + dx * w * v)
    return rel([('M', *p(0, .26)), ('Q', *p(.5, .62), *p(.86, .46)), ('Q', *p(1.01, .36), *p(1, 0)), ('Q', *p(.98, -.46), *p(.8, -.5)), ('Q', *p(.4, -.56), *p(0, -.26)), 'Z'])
def osprey(x, y, k=1, flip=False, rot=0):
    BR, DK, MD, LT, WH, SH = '#6b3f4c', '#3f2240', '#946058', '#c99a7c', '#fffaf0', '#dcc9da'
    with s.at(x, y, k, rot, flip):
        # far wing, seen from above: plain brown
        W2, S2 = (-64, -132), (-26, -20)
        T2 = [(-120, -262), (-92, -276), (-62, -276), (-34, -264), (-10, -244)]; U2 = [(8, -214), (20, -182), (28, -150), (32, -118), (34, -84), (34, -52)]
        for i, t in enumerate(T2): s.path(quill((W2[0] + 5 + i * 3, W2[1] - 4 + i * 3), t, 27), DK)
        for i, t in enumerate(U2): s.path(quill((W2[0] + 12 + i * 5, W2[1] + 8 + i * 17), t, 27), BR if i % 2 else darken(BR, .12))
        s.path(sm([(-46, -14), (-72, -70), (-78, -128), (-66, -150), (-44, -140), (-28, -100), (-10, -50), (4, -16)], True), BR); s.path('M-50 -26C-70 -68 -76 -104 -73 -134', stroke=MD, sw=8)
        s.path(''.join(quill((-62 + i * 9, -128 + i * 19), (-38 + i * 9.5, -112 + i * 20), 13) for i in range(6)), MD)
        # tail: banded fan
        for i, a in enumerate((-15, -3, 9, 21, 33)):
            t = (74 + math.cos(math.radians(a)) * 96, 20 + math.sin(math.radians(a)) * 96); s.path(quill((60, 16 + i * 3), t, 25), MD if i % 2 else LT)
            for q in (.50, .68, .86): X, Y = lerp((66, 16 + i * 3), t, q); n = (-math.sin(math.radians(a)) * 9.5, math.cos(math.radians(a)) * 9.5); s.line(X - n[0], Y - n[1], X + n[0], Y + n[1], DK, 6.4)
        # body and head
        s.path(sm([(-92, -22), (-70, -36), (-30, -38), (20, -22), (74, 6), (84, 22), (58, 34), (14, 40), (-34, 30), (-72, 8)], True), WH); s.path(sm([(-66, 10), (-34, 24), (14, 30), (60, 22), (84, 22), (58, 35), (14, 41), (-34, 31)], True), SH)
        s.path(sm([(-52, -38), (-16, -36), (30, -20), (78, 6), (84, 14), (40, 8), (-10, -14), (-44, -24)], True), BR)
        s.path(''.join(leaf(-60 + i * 8, -6 + i * 4.5, 13, math.radians(66), .2, .05) for i in range(6)), LT)
        s.path(sm([(-128, -30), (-116, -46), (-92, -52), (-66, -42), (-56, -24), (-70, -6), (-96, -4), (-118, -14)], True), WH); s.path(sm([(-114, -14), (-96, -6), (-70, -8), (-58, -24), (-66, -2), (-92, 4)], True), SH)
        s.path('M-125 -32C-110 -42 -88 -40 -72 -32C-60 -26 -50 -20 -40 -22C-50 -34 -60 -40 -70 -42C-90 -50 -112 -46 -125 -32z', DK); s.path('M-104 -49C-94 -56 -82 -55 -72 -48C-84 -49 -94 -48 -104 -49z', DK)
        s.path('M-122 -36C-134 -39 -148 -32 -149 -14C-142 -20 -134 -20 -122 -20z', '#2a1836'); s.path('M-124 -33C-134 -35 -142 -30 -145 -22', stroke='#8d7aa8', sw=3.4); s.circle(-107, -34, 7.6, '#ffd23f'); s.circle(-108.4, -34, 4.2, NIGHT); s.circle(-110, -36, 1.5, '#ffffff')
        # fish, held head-first
        with s.at(-22, 92, 1, -7):
            s.path('M62 0C74 -10 88 -20 100 -20C94 -8 94 8 102 18C88 18 74 10 62 2z', '#2b7fb8'); s.path('M-84 2C-70 -20 -30 -27 10 -20C36 -16 54 -8 68 0C54 12 30 20 4 22C-34 25 -70 20 -84 2z', '#dff4ff'); s.path('M-84 2C-70 -20 -30 -27 10 -20C36 -16 54 -8 68 0C30 -2 -30 -8 -84 2z', '#2f93c4')
            s.path('M-30 -23C-18 -36 6 -36 18 -20zM-14 23C-6 32 8 32 18 20z', '#2b7fb8'); s.path(''.join(f'M{-34+i*15} -21q7 8 3 16' for i in range(6)), stroke='#1c5f94', sw=4); s.path('M-56 -16Q-46 2 -56 19', stroke='#8fc6e4', sw=4); s.circle(-68, -3, 5.4, '#ffffff'); s.circle(-69, -3, 3.2, NIGHT); s.path('M-52 9C-20 16 20 14 52 6', stroke='#ff9fb8', sw=5)
        for fx, bx in ((8, 20), (-40, -14)):
            s.path(f'M{bx-13} 30C{bx-14} 44 {bx-8} 52 {bx-3} 54C{bx+6} 50 {bx+13} 42 {bx+12} 30C{bx+5} 24 {bx-6} 24 {bx-13} 30z', WH if bx < 0 else SH); s.path(f'M{bx-2} 48L{fx+2} 72', stroke='#b9c6dc', sw=9)
            s.path(f'M{fx-15} 86C{fx-14} 70 {fx-4} 66 {fx+2} 70M{fx-1} 90C{fx-2} 78 {fx} 72 {fx+2} 70M{fx+16} 84C{fx+14} 74 {fx+8} 68 {fx+2} 70', stroke='#b9c6dc', sw=7); s.path(f'M{fx-15} 84l-3 12M{fx-1} 88l0 12M{fx+16} 82l4 11', stroke='#2a1836', sw=4.5)
        # near wing, seen from below: white with dark bars, a dark wrist and black finger tips
        S, Wr = (-24, -10), (20, -124)
        T = [(28, -286), (62, -290), (94, -280), (122, -260), (144, -232)]; U = [(152, -198), (150, -166), (142, -136), (130, -108), (116, -80), (100, -54), (82, -30)]
        def barred(b, t, w, c, bars, tip):
            q = quill(b, t, w); s.path(q, c); L = math.hypot(t[0] - b[0], t[1] - b[1]); nx, ny = -(t[1] - b[1]) / L * w * .44, (t[0] - b[0]) / L * w * .44
            for v in bars: X, Y = lerp(b, t, v); s.line(X - nx, Y - ny, X + nx, Y + ny, MD, 6)
            if tip: a0, a1 = lerp(b, t, tip), t; s.path(quill(a0, a1, w * .96), DK)
        for i, t in enumerate(U): barred((Wr[0] + 4 - i * 5, Wr[1] + 10 + i * 17), t, 29, WH if i % 2 else '#f1e3e2', (.62, .78), .88)
        for i, t in enumerate(T): barred((Wr[0] - 2 + i * 3, Wr[1] - 6 + i * 4), t, 29, WH if i % 2 else '#f1e3e2', (.40, .54), .66)
        s.path(sm([(-46, -4), (-34, -44), (-12, -88), (6, -128), (22, -146), (42, -138), (48, -108), (46, -70), (42, -34), (30, 4), (2, 18), (-32, 14)], True), WH); s.path(sm([(48, -108), (46, -70), (42, -34), (30, 4), (2, 18), (14, -8), (26, -44), (34, -84)], True), SH)
        s.path(sm([(6, -128), (20, -148), (42, -146), (56, -126), (52, -106), (32, -100), (14, -110)], True), DK); s.path(''.join(leaf(a, b, 15, math.radians(68), .22, .04) for a, b in ((-4, -76), (10, -82), (24, -76), (-14, -52), (2, -56), (18, -52), (-20, -28), (-4, -32), (14, -28))), LT)
        s.path('M-46 -4C-36 -44 -14 -88 6 -130C12 -142 18 -147 24 -148', stroke=BR, sw=9)
# ------------------------------------------------------------------ things in the air, people on the beach
def glider(x, y, k, cols, rot=0, suit='#2b3fae', helmet='#ffd23f'):
    """paraglider: a curved wing of colored cells, lines and a pilot in a seat"""
    n = 14; O = lambda t: (-112 * math.cos(math.pi * t) * (1 - .04 * math.sin(math.pi * t)), -54 * math.sin(math.pi * t) ** .9); I = lambda t: (-108 * math.cos(math.pi * t), -54 * math.sin(math.pi * t) ** .9 + 6 + 21 * math.sin(math.pi * t) ** .7); U = lambda t: (I(t)[0] * .985, I(t)[1] + 9 * math.sin(math.pi * t))
    with s.at(x, y, k, rot):
        d = ''.join(f'M{f1(I(t)[0])} {f1(I(t)[1])}L{f1(q)} 108' for t, q in zip((.08, .2, .32, .44, .56, .68, .8, .92), (-7, -7, -6, -6, 6, 6, 7, 7))); s.path(d, stroke='#d9f7e2', sw=1.7, opacity=.8)
        for i in range(n):
            t0, t1 = .02 + .96 * i / n, .02 + .96 * (i + 1) / n; tm = (t0 + t1) / 2; c = cols[(i if i < n / 2 else n - 1 - i) % len(cols)]; q = 1.6 * math.sin(math.pi * tm)
            s.path(rel([('M', *I(t0)), ('L', *O(t0)), ('Q', O(tm)[0], O(tm)[1] - q * 2, *O(t1)), ('L', *I(t1)), ('Q', I(tm)[0], I(tm)[1] - q, *I(t0)), 'Z']), c if i < n * .62 else darken(c, .16))
            s.path(rel([('M', *I(t0)), ('Q', I(tm)[0], I(tm)[1] - q, *I(t1)), ('L', *U(t1)), ('L', *U(t0)), 'Z']), darken(c, .42))
        s.path('M' + 'L'.join(f'{f1(a)} {f1(b+4)}' for a, b in (O(.10 + .4 * i / 8) for i in range(9))), stroke='#ffffff', sw=3.4, opacity=.65)
        s.path('M-7 106L-13 124M7 106L9 124', stroke='#fff2dc', sw=2.6)
        s.path('M-26 128C-30 146 -24 160 -8 162L20 160C26 158 26 152 20 150L-2 148C-10 144 -12 134 -10 124z', '#1a2358'); s.path('M-26 134C-26 148 -20 156 -6 158', stroke='#4a5fd0', sw=3)
        s.path('M-4 148L30 148L40 172', stroke=darken(suit, .28), sw=11); s.path('M-4 146L36 144L50 164', stroke=suit, sw=11); s.path('M44 162l13 -4q5 6 1 11l-10 4z', '#ff7a35'); s.path('M34 170l13 -4q5 6 1 11l-10 4z', '#d9532a')
        s.path('M-13 122C-14 116 10 116 12 122L9 150H-12z', suit); s.path('M3 117.6C9 118 12 120 12 122L9 150H2z', darken(suit, .28))
        s.path('M-10 122C-22 118 -24 106 -19 92M9 122C20 118 22 106 18 92', stroke=lighten(suit, .22), sw=7); s.circle(-19, 91, 4.4, '#f0b48c'); s.circle(18, 91, 4.4, '#f0b48c')
        s.circle(0, 106, 11, helmet); s.path('M2 103h9.6a11 11 0 0 1 -4 11.6q-6 -1 -5.6 -11.6z', '#f0b48c'); s.path('M-10.6 109a11 11 0 0 0 10.6 8q3 -3 2.4 -8z', darken(helmet, .2)); s.path('M3 103h8.6', stroke='#26305e', sw=4)
def delta(x, y, k, cols, rot=0):
    """hang glider seen from the front and below"""
    with s.at(x, y, k, rot):
        a, b, c = cols; s.path('M0 -16L-128 22L-120 30L-46 26L0 30z', a); s.path('M0 -16L128 14L122 22L48 24L0 30z', darken(a, .2)); s.path('M0 -16L-86 9.5L-66 27L-46 26z', b); s.path('M0 -16L86 4L70 23L48 24z', darken(b, .18)); s.path('M0 -16L-24 27L0 30L24 27z', c); s.path('M0 -16L-128 22M0 -16L128 14', stroke='#fff6e6', sw=3.5)
        s.path('M0 0L-22 58H24zM-24 58H26', stroke='#ffe9cf', sw=3); s.path('M-14 42C-2 34 26 34 74 40C78 43 78 47 74 49C40 54 4 54 -12 50z', '#2b3fae'); s.path('M-12 50C4 54 40 54 74 49C77 47 77 44 76 42C50 48 20 48 -12 50z', '#18246e'); s.circle(-20, 42, 9, '#ff4f79'); s.path('M-14 48L-18 58M2 50L8 58', stroke='#ff7a59', sw=5)
def person(x, y, h, skin, top, legs, board=None, face=1, step=1, hair='#2a1836', bag=None):
    """small walking figure, feet at x,y, h tall"""
    k = h / 60
    with s.at(x, y, k, 0, face < 0):
        s.ellipse(2, 1, 17, 3.6, '#7a4a3a', opacity=.28)
        if board: s.path('M-16 -46C-10 -56 24 -50 42 -34C46 -30 44 -26 38 -26C14 -26 -14 -34 -16 -46z', board[0]); s.path('M-13 -45C4 -44 26 -38 42 -30', stroke=board[1], sw=3)
        s.path(f'M-1 -26L{-7*step} -13L{-10*step} 0M1 -26L{6*step} -13L{7*step} 0', stroke=skin, sw=5.6); s.path(f'M-1 -28L{-5*step} -17M1 -28L{5*step} -17', stroke=legs, sw=8.4)
        s.path('M-7 -46C-7 -50 7 -50 7 -46L6 -25H-6z', top); s.path('M2 -48.6C6 -48 7 -47 7 -46L6 -25H2z', darken(top, .2))
        if bag: s.path('M-8 -46h-5q-4 1 -4 6v9q0 3 4 3h5z', bag)
        s.path('M-5 -44L-9 -34L-3 -29' if not board else 'M4 -44L12 -36L8 -31', stroke=skin, sw=4.4); s.circle(0, -56, 6.6, skin); s.path('M-6.8 -55C-7.5 -64 6 -65 6.8 -58C2 -60 -2 -60 -3 -54z', hair)
# ================================================================== the picture, from far to near
CX = 900                                                                  # the library and the canyon share this axis
# ---- the library glows like a lantern: soft beams behind the stars
n0 = len(s.out); g = s._id(); s.defs.append(f'<radialGradient id="{g}" gradientUnits="userSpaceOnUse" cx="{CX}" cy="1130" r="1080"><stop offset="0" stop-color="#8dffa0" stop-opacity=".26"/><stop offset=".45" stop-color="#5cf09a" stop-opacity=".14"/><stop offset="1" stop-color="#3fe0a0" stop-opacity="0"/></radialGradient>')
def swirl(a, b, tw=46):                                                   # a beam that bends like the wave below
    P = lambda q: [(CX + r_ * math.cos(math.radians(q + tw * (r_ / 1300) ** 1.15)), 1130 + r_ * math.sin(math.radians(q + tw * (r_ / 1300) ** 1.15))) for r_ in range(0, 1561, 195)]
    return sm(P(a)) + sm(P(b)[::-1]).replace('M', 'L', 1) + 'z'
s.path(''.join(swirl(130 + i * 15, 130 + i * 15 + 7.4) for i in range(16)), f'url(#{g})')
s.rect(-2, 1000, 1704, 380, fades([(0, '#0c9a52', 0), (.33, '#1fb552', .55), (.60, '#74dd4c', .9), (.83, '#d9f95e', 1), (1, '#f7ffa0', 1)]))      # last light
glow = s.out[n0:]; del s.out[n0:]; s.out[1:1] = glow
# ---- mountains and marine layer
ridge([(-20, 1290), (90, 1236), (180, 1262), (300, 1190), (400, 1236), (470, 1214), (610, 1282), (720, 1246), (840, 1290), (980, 1262), (1130, 1284), (1260, 1218), (1360, 1254), (1470, 1186), (1580, 1240), (1660, 1214), (1730, 1262)], 1420, '#1a8c74', '#0f6b68', 2)
def fog(L, y0, y1, c0, c1, lit):
    d = e = ''
    for x, y, w, h in L: d += f'M{f1(x)} {f1(y)}h{f1(w)}a{f1(h/2)} {f1(h/2)} 0 0 1 0 {f1(h)}h{f1(-w)}a{f1(h/2)} {f1(h/2)} 0 0 1 0 {f1(-h)}z'; e += f'M{f1(x+w*.05)} {f1(y+h*.17)}h{f1(w*.46)}M{f1(x+w*.58)} {f1(y+h*.17)}h{f1(w*.08)}'
    s.path(d, fades([(0, c0, 1), (1, c1, .92)], box_=(y0, y1))); s.path(e, stroke=lit, sw=4.5)
fog([(-60, 1252, 190, 24), (596, 1230, 80, 20), (1184, 1246, 160, 24), (1540, 1236, 240, 26)], 1230, 1280, '#e4fdd0', '#8fe0a4', '#ffffff')
fog([(-80, 1282, 400, 32), (330, 1296, 300, 32), (1120, 1286, 330, 32), (1400, 1274, 380, 32)], 1274, 1330, '#dcfcc4', '#7fd996', '#ffffff')
fog([(-80, 1316, 300, 70), (150, 1332, 420, 60), (520, 1322, 300, 70), (1070, 1326, 360, 70), (1370, 1312, 440, 70)], 1312, 1386, '#e6fdc0', '#7fd36a', '#ffffff')
# ---- mesa
s.path('M-10 1366Q200 1350 420 1362T860 1360T1300 1360T1710 1352V1720H-10z', '#1f7f45')
CL = [sym(cap(gum_clump, i)) for i in (1, 2, 3)]; GT = [sym(cap(gum_tree, i, CL)) for i in (0, 1, 2)]
NT = [sym(cap(needles, i)) for i in (1, 2)] + [sym(cap(fan, 3))]; PP = [sym(cap(pine_pad, 130, 52, i, NT)) for i in (3, 4)]; TP = sym(cap(torrey, PP))
geisel(CX, 1316, 8.5)
for x, y, k, i in ((470, 1366, 1.0, 0), (390, 1366, 1.12, 2), (530, 1370, .84, 1), (1370, 1362, 1.06, 1), (1490, 1360, 1.16, 2), (1610, 1362, 1.0, 0), (1286, 1368, .8, 2)): use(GT[i], x, y, k)
use(TP, 190, 1376, 1.15)
TRAILERS = ((884, 1566, 34, '#8d5a3b', '#ff4f79', '#26349a', ('#ffffff', '#1fa8c9'), 1), (905, 1500, 25, '#f1c19b', '#2b7fff', '#5a2a58', None, -1), (896, 1462, 19, '#c68642', '#ffd23f', '#26349a', None, 1))      # to the beach after class
LAMPS = (104, 80, 62, 47, 35)
# ---- canyon with its trail, then the cliffs on both sides
GRN = ('#176f45', '#3fa64a', '#a8e650'); SAGE = ('#1f7f63', '#5cc08a', '#c4f5a8'); GOLD = ('#a8791c', '#e8b92e', '#fff07a'); DEEP = ('#0f5b43', '#23874a', '#6fcf4a')
BU = {n: [sym(cap(bush, 0, 0, 100, c, i, 9)) for i in (1, 2)] for n, c in (('g', GRN), ('s', SAGE), ('y', GOLD), ('d', DEEP))}
def shrub(x, y, w, kind='g', i=0): use(BU[kind][i % 2], x, y, w / 100)
s.path(f'M{CX-190} 1384Q{CX} 1372 {CX+210} 1384L{CX+140} 1600H{CX-130}z', '#14633f')
for i in range(12): shrub(CX - 262 + i * 47 + (i * 37 % 19), 1384 + (i * 23 % 13), 70 + (i * 29 % 30), 'dgsgdygdsgdg'[i], i)
rb = random.Random(6)
TRAIL = [(CX - 6, 1596), (CX - 27, 1562), (CX - 16, 1528), (CX + 12, 1500), (CX + 8, 1470), (CX - 13, 1446), (CX - 8, 1420), (CX + 4, 1394)]
for row, (y, hw, w) in enumerate(((1396, 128, 62), (1424, 122, 66), (1452, 116, 70), (1482, 110, 74), (1514, 106, 80), (1548, 104, 86), (1586, 112, 92))):
    if row == 1: s.path(quad(limb(TRAIL, [46, 38, 30, 24, 19, 14, 10, 6], 8)), '#c98a4e'); s.path(quad(limb([(a - 3, b - 1) for a, b in TRAIL], [38, 30, 23, 18, 14, 10, 7, 4], 8)), '#ffe0a0')
    mid = min(spline(TRAIL, 8), key=lambda q: abs(q[1] - y + 14))[0] - CX; gap = 5 + row * 4.4
    for i in range(8):
        x = -hw + 2 * hw * i / 7 + rb.uniform(-7, 7); ww = w * rb.uniform(.82, 1.12)
        if row and abs(x - mid) < gap + ww * .46: x = mid + math.copysign(gap + ww * .48, x - mid)
        if abs(x) < hw + 16: shrub(CX + x, y + rb.uniform(-4, 5), ww, rb.choice('ggsdy' if row > 1 else 'gdds'), i)
for x, y, h, a, b, c, bd, f in TRAILERS: person(x, y, h, a, b, c, bd, f, 1, '#2a1836', None if bd else '#c92f63')
und = lambda x: 5 * math.sin(x / 47) + 4 * math.sin(x / 19 + 1)
topL = lambda x: 1376 + und(x) + (max(0, (x - CX + 200) / 110) ** 1.5) * 214
topR = lambda x: 1370 + und(x) + (max(0, (CX + 215 - x) / 118) ** 1.5) * 222
base = lambda x: 1590 + 5 * math.sin(x / 90)
rb = random.Random(9)
for x in range(-20, CX - 120, 32): shrub(x + rb.uniform(-9, 9), topL(x) + 16 + rb.uniform(-6, 6), rb.uniform(46, 88), rb.choice('ggdsy'), x // 32)
for x in range(CX + 128, 1730, 32): shrub(x + rb.uniform(-9, 9), topR(x) + 16 + rb.uniform(-6, 6), rb.uniform(46, 88), rb.choice('ggdsy'), x // 32)
for side, L in enumerate((bluff(-10, CX - 88, topL, base, 5), bluff(CX + 98, 1710, topR, base, 8))):
    for i, (P, deep, kind) in enumerate(L):                                 # small plants hold on in the gullies
        x, y = P((.10, .34, .60, .78, .22)[i % 5])
        busy = any(abs(x - pp(l, .35, 12)[0]) < 34 for l in LAMPS) or abs(x - pp(24, 1, 13.6)[0]) < 92 or abs(x - pp(11, 1, 12)[0]) < 60
        if (deep or i % 7 == 3) and (x < CX - 130 or x > CX + 150) and not busy: shrub(x + 2, y + 8, 26 + (i * 13 % 16), 'gsdgy'[i % 5], i)
shrub(CX + 104, 1596, 44, 'g', 1); shrub(CX - 78, 1597, 40, 'd', 0)
# ---- beach and inshore water
SHORE = [(-20, 1626), (300, 1630), (600, 1634), (820, 1638), (1000, 1646), (1200, 1662), (1390, 1690), (1550, 1728), (1720, 1782)]
off = lambda d, x0=700: [(x, y + d * (.35 + max(0, x - x0) / 1000 * 1.3)) for x, y in SHORE]
s.path('M-10 1580Q400 1566 860 1584T1710 1574V2210H-10z', s.grad('#fff0b8', '#ffdc94', '#f7c877'))
s.path(sm(off(-20)) + 'L1720 2210H-20z', '#eebf83')
s.path(sm(SHORE) + 'L1720 2210H-20z', s.grad('#a8f6d6', '#3fd3c4', '#17a8c9', '#1580c6'))
for d, w, o in ((4, 10, 1), (34, 6, .95), (74, 7, .9), (128, 8, .8)): s.path(quad(limb(off(d)[3:], [1, w * .5, w * .8, w, w * 1.1], 6)), '#ffffff', opacity=o)
# ---- last light on the shallows
ru = random.Random(31)
for i in range(26):
    v = ru.uniform(.1, 1) ** 1.2; q = off(18 + 100 * v); j = ru.uniform(4.3, 7.4); a, b = q[int(j)], q[int(j) + 1]; X, Y = lerp(a, b, j - int(j)); L = 16 + 34 * v; m = (b[1] - a[1]) / (b[0] - a[0]); s.path(quad(limb([(X - L, Y - L * m), (X, Y), (X + L, Y + L * m)], [.5, 3 + 2.4 * v, .5])), ru.choice(['#ffe08a', '#ffc46b', '#ffe9b0', '#d8fff0']), opacity=.8)
# ---- pier
umbrella(1143, 1624, .82, '#ff4f79', '#ffffff'); umbrella(1246, 1616, .62, '#2b7fff', '#fff0a8'); umbrella(1420, 1612, .5, '#ffd23f', '#ff7a35')
rail(side=6.7, col='#d99a94')
for l, h, q in ((29.5, 32, ('#f1c19b', '#2b7fff', '#5a2a58')), (40, 28, ('#5c3a26', '#ffd23f', '#5a2a58')), (54, 24, ('#e0a47c', '#ff4f79', '#26349a'))): person(pp(l, 2, 10)[0], pp(l, 0, 10.2)[1] + 5, h, *q, None, -1 if l == 40 else 1)
person(1014, pp(1, 3, 10.2)[1] + 7, 47, '#c68642', '#ffffff', '#26349a', None, -1)
pier()
for l in LAMPS: lamp(l)
hut(); rail(); pier_end_rail(); crane()
NX, NY = pp(24.8, 1, 13.6); s.line(NX, pp(24.8, 0, 10.4)[1], NX, NY + 6, '#7d3f68', 9); nest(NX, NY, .92)
# ---- lab building where the pier lands, surfers on the sand
def lab(x, y):
    with s.at(x, y):
        s.path('M0 0V-96H150V0z', '#ffe9cf'); s.path('M58 0V-138H150V-96H150V0z', '#f7cfae'); s.path('M-8 -96h66v9h-66zM50 -138h100v10h-100z', '#ffffff'); s.path('M0 -40h150v6h-150z', '#d59a86')
        s.path(''.join(box(8 + i * 17, -80, 12, 32) for i in range(3)) + ''.join(box(68 + i * 21, -118, 15, 30) + box(68 + i * 21, -78, 15, 30) for i in range(4)), '#2a5f86'); s.path(box(8, -80, 12, 32) + box(89, -118, 15, 30) + box(110, -78, 15, 30) + box(68, -78, 15, 30), '#ffd257'); s.path(box(12, -30, 20, 30), '#ff4f79'); s.path(''.join(box(46 + i * 21, -28, 14, 20) for i in range(5)), '#ffcf52')
palm(1640, 1600, 176, 1.05, -8); palm(1684, 1604, 214, 1.12, 6); lab(1600, 1634)
person(1612, 1686, 58, '#8d5a3b', '#26349a', '#26349a', ('#ff4f79', '#ffffff'), -1); person(1658, 1744, 76, '#f1c19b', '#ffffff', '#ff7a35', ('#ffd23f', '#1fa8c9'), -1, -1, '#b4552d')
# ---- the wave: open face first
T = [(100, 1470), (270, 1420), (400, 1424), (530, 1450), (680, 1508), (850, 1594), (1010, 1684), (1170, 1768), (1340, 1842), (1530, 1900), (1740, 1938)]
W_ = [(-60, 2010), (120, 2020), (300, 2020), (450, 2015), (640, 2012), (820, 2010), (980, 2008), (1130, 2006), (1300, 2004), (1500, 2002), (1740, 2002)]
bands(T, W_, ['#e4fb92', '#b4ef55', '#74dc67', '#34c98d', '#14b0a5', '#0f8fb6', '#1572be'])
face_streaks(T, W_, [(.50, .80, .17, .46), (.60, .66, .16, .40), (.66, .88, .24, .48), (.76, .60, .20, .42), (.84, .84, .26, .5), (.93, .62, .22, .4), (.99, .86, .24, .36)], '#eaffc2', .5, 8)
face_streaks(T, W_, [(.55, .92, .15, .34), (.72, .74, .18, .42), (.88, .72, .2, .4), (.97, .74, .16, .3)], '#ffffff', .55, 6)
s.path(quad(limb(T[4:], [2, 9, 10, 9, 8, 7, 5], 8)), '#ffffff')
# ---- the curl
I_ = [(690, 2010), (500, 1998), (350, 1962), (250, 1890), (200, 1790), (200, 1680), (244, 1588), (324, 1532), (404, 1526), (470, 1558), (500, 1622)]
O_ = [(700, 2070), (380, 2110), (100, 2090), (-110, 1990), (-190, 1830), (-150, 1640), (-20, 1500), (130, 1422), (290, 1388), (460, 1430), (556, 1586)]
for q, o in ((1, .30), (.62, .30), (.30, .34)):                          # shade under the lip
    J = [(560, 1640), (512, 1604), (430, 1580), (350, 1604), (296, 1690), (304, 1800), (366, 1890), (490, 1964)]; K = [I_[10], I_[9], I_[8], I_[7], I_[6], I_[4], I_[3], I_[1]]
    s.path(sm(I_[1:]) + sm([lerp(a, b, q) for a, b in zip(K, J)]).replace('M', 'L', 1) + 'z', '#00857f', opacity=o)
bands(I_, O_, ['#0b6f8f', '#12949a', '#2fbd8b', '#6fd662', '#a9e94d', '#d4f670', '#f0fdb0'])
band_streaks(I_, O_, [(.10, .28, .72), (.36, .42, .86), (.52, .26, .56), (.66, .5, .92)], '#eaffc2', .6, 9); band_streaks(I_, O_, [(.22, .52, .9), (.45, .60, .82), (.80, .52, .84)], '#ffffff', .7, 6)
s.path(sm(I_) + sm(O_[::-1]).replace('M', 'L', 1) + 'z', fade('#0f7fb0', 0, '#0f6fae', .8))
froth([(-30, 1500), (60, 1452), (160, 1412), (260, 1390), (360, 1388), (430, 1400)], [4, 7, 9, 6, 11, 16], 4, (14, 46), sha='#d5f7cc', off=(3, 6))
claws([(446, 1420, 98, 34, 24, .1), (470, 1438, 100, 60, 27, .16), (490, 1470, 102, 40, 24, .12), (502, 1490, 104, 70, 28, .16), (514, 1524, 108, 40, 24, .12), (520, 1546, 108, 66, 27, .15), (520, 1586, 112, 36, 24, .1), (528, 1596, 106, 66, 26, .13), (560, 1604, 82, 48, 25, .08)])
froth([(392, 1396), (460, 1424), (516, 1478), (552, 1546), (550, 1606), (520, 1626)], [12, 20, 25, 26, 22, 12], 9, (18, 46))
s.path('M432 1404q20 4 32 18M486 1440q18 12 26 30M530 1500q12 18 14 38M556 1560q2 18 -4 32', stroke='#a5e6d9', sw=5)
drops([(548, 1688, 7), (588, 1650, 6), (470, 1600, 5), (446, 1540, 4), (604, 1604, 5), (612, 1566, 4), (478, 1664, 6), (450, 1636, 4), (520, 1700, 4)])
drops([(40, 1420, 5), (84, 1398, 4), (128, 1388, 6), (176, 1372, 4), (222, 1378, 5), (18, 1452, 4), (270, 1366, 4)], '#e6fbe0')
# ---- Chip
for P, W in (([(640, 1950), (570, 1888), (500, 1858), (440, 1866), (404, 1896)], [30, 24, 17, 10, 3]), ([(630, 1960), (550, 1926), (470, 1916), (400, 1938)], [28, 22, 14, 4]), ([(650, 1944), (606, 1876), (560, 1832), (520, 1816), (492, 1822)], [24, 18, 12, 7, 2])):
    s.path(quad(limb([(a + 4, b + 7) for a, b in P], W, 8)), '#9fe3d8'); s.path(quad(limb(P, W, 8)), '#ffffff')
drops([(470, 1800, 7), (446, 1828, 5), (404, 1852, 8), (384, 1880, 5), (366, 1908, 7), (498, 1784, 5), (540, 1796, 4), (424, 1806, 4), (352, 1880, 4), (430, 1890, 5)])
board(812, 1932, .95, -5); surf_chip(790, 1716, 250)
# ---- white water
s.path('M-20 1960Q120 1950 260 1984L300 2010H-20z', '#d9f7ee')
foam([(-20, 1890), (60, 1880), (150, 1910), (240, 1950), (330, 1975)], 22, 44, 16, 3, '#8fdccb', .4, '#cdf3e6')
foam([(-20, 1984), (60, 1986), (150, 1990)], 24, 34, 8, 2, '#bfeee2', .3)
C = foam([(-20, 1936), (70, 1930), (170, 1954), (270, 1978), (380, 1992), (500, 1996), (570, 1992)], 24, 48, 26, 11, '#bfeee2', .35); curls(C, '#a5e6d9', 5.5, 3)
s.path(quad(limb([(520, 1996), (640, 1996), (760, 1985), (880, 1968), (960, 1950)], [34, 22, 14, 8, 2], 8)), '#bfeee2'); s.path(quad(limb([(520, 1990), (640, 1991), (760, 1980), (880, 1964), (950, 1949)], [34, 20, 12, 6, 1], 8)), '#ffffff')
drops([(118, 1846, 8), (156, 1858, 5), (60, 1838, 6), (214, 1884, 6), (250, 1912, 4), (92, 1816, 4), (300, 1926, 7), (404, 1946, 6), (452, 1944, 4)])
# ---- osprey over the shallows
osprey(1446, 1824, .68)
# ---- underwater
wl = lambda x: 1990 + 5 * math.sin(x / 70) + 3 * math.sin(x / 31)
WL = [(x, wl(x)) for x in range(-20, 1741, 44)]
KB = sym(cap(kelp_blade)); AN = sym(cap(anchovy)); uw = s.clip(f'<path d="{sm(WL)}V2210H-20z"/>')
s.path(sm(WL) + 'V2210H-20z', s.grad('#35d6c8', '#169fb8', '#0e74a4'))
s.raw(f'<g clip-path="{uw}">')
for x, w in ((60, 70), (300, 110), (640, 80), (900, 130), (1230, 90), (1500, 120)): s.poly([(x, 1980), (x + w, 1980), (x + w * 1.5 + 120, 2210), (x + 90, 2210)], '#ffffff', opacity=.13)
ru = random.Random(21)
for x in (250, 330, 820, 905, 1255, 1330): 
    P = [(x + ru.uniform(-8, 8), 2200), (x + ru.uniform(-22, 22), 2130), (x + ru.uniform(-22, 22), 2060), (x + ru.uniform(-26, 26), 1980)]; s.path(sm(P), stroke='#1690aa', sw=6); Q = spline(P, 4); s.path(''.join(leaf(*Q[i], 34, math.radians((-52 if i % 2 else 232) + ru.uniform(-14, 14)), .16, .06) for i in range(1, 12)), '#1690aa')
s.path('M-10 2160Q200 2142 480 2158T980 2160T1420 2144T1710 2120V2210H-10z', s.grad('#ffedb4', '#f3c67e')); s.path('M40 2176q60 -8 120 0t120 0M420 2182q70 -9 140 0t140 0M860 2180q60 -8 120 0t120 0M1240 2170q50 -8 100 0t100 -2M620 2196q60 -7 120 0M1060 2198q60 -7 130 0', stroke='#d99f5e', sw=4.5)
for i in range(46): t = i / 45; use(AN, 660 + 520 * t + ru.uniform(-16, 16), 2058 + 28 * math.sin(t * 7) + ru.uniform(-24, 24), ru.uniform(.8, 1.15), ru.uniform(-6, 6) + 12 * math.cos(t * 7))
kelp([(30, 2190), (24, 2120), (50, 2060), (28, 2000), (70, 1984)], KB, 9, .95, 3); kelp([(172, 2204), (186, 2140), (158, 2070), (186, 1996)], KB, 8, .85, 5)
kelp([(1536, 2200), (1556, 2130), (1528, 2060), (1562, 1996), (1512, 1984)], KB, 9, .9, 8); kelp([(1670, 2190), (1654, 2110), (1682, 2044), (1654, 1992)], KB, 8, .95, 4)
rock([(-20, 2215), (-10, 2150), (30, 2122), (74, 2128), (104, 2156), (150, 2170), (190, 2215)]); rock([(1520, 2215), (1548, 2166), (1590, 2140), (1640, 2110), (1700, 2098), (1730, 2130), (1740, 2215)])
rock([(1180, 2215), (1196, 2176), (1226, 2158), (1262, 2164), (1284, 2186), (1296, 2215)], '#b08ac8', '#8560ac', '#5a3d8a')
urchin(118, 2150, 21); urchin(158, 2172, 16, '#9a4fe0'); urchin(1566, 2150, 19); urchin(1602, 2128, 23, '#9a4fe0'); urchin(1250, 2156, 15); anemone(60, 2130, 24); anemone(1672, 2104, 26); anemone(1212, 2166, 17, '#ffd070', '#c97a2a')
ray(800, 2172, .82); dollar(330, 2180, 15); dollar(372, 2190, 11); dollar(1050, 2184, 14); shell(560, 2188, 13, '#ff9ab0', -14); shell(1390, 2180, 14, '#ffb35c', 12); shell(1120, 2192, 10, '#c79aff', 20)
shark(430, 2086, .92, seed=2, rot=-2); shark(1010, 2104, .76, seed=5, rot=3); shark(1410, 2066, .52, True, seed=9)
garibaldi(1226, 2060, .74, True, -6); garibaldi(716, 2120, .5); garibaldi(272, 2136, .44, True)
s.raw('</g>')
s.path(sm(WL), stroke='#ffffff', sw=8); s.path(sm([(x, y + 9) for x, y in WL]), stroke='#a9f5e0', sw=5, opacity=.8)
# ---- gliders over the cliffs
for (x, y, k, r), c in zip(GLIDERS[:2], (['#ff4f79', '#ffd23f', '#ff7a35', '#ff4f79', '#ffffff'], ['#2b7fff', '#5fe6ff', '#ffffff', '#2b7fff', '#ffd23f'])): glider(x, y, k, c, r, *(('#26349a', '#ffd23f') if k > 1 else ('#c92f63', '#ffffff')))
x, y, k, r = GLIDERS[2]; delta(x, y, k, ('#ffd23f', '#ff4f79', '#ffffff'), r)
s.save('/home/user/sky-book/art/open-uc-san-diego.svg')
