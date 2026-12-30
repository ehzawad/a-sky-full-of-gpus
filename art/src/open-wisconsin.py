import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('wisconsin')
s = Scene('open-wisconsin', u.palette, w=1700, h=2200, title=f'{u.name} under its GPU sky'.replace('\n', ' '),
          desc='A winter night on frozen Lake Mendota, with green and violet northern lights among the stars. Chip, in a woolly hat and a plaid blanket, sits on a round orange terrace chair and fishes through a hole in glass-clear ice, not noticing that a giant pike has swum under the chair and popped up behind it with a wedge of cheese from the lunch basket. Across the ice stand the white dome of the capitol, the red brick castle of Science Hall, and Bascom Hall with its tall columned porch on a snowy hill full of plastic pink flamingos. Iceboats, skaters and swans share the lake.')

# ------------------------------------------------------------------ small helpers
def lerp(a, b, t): return a + (b - a) * t
def sm(p, close=False):
    """smooth curve through points"""
    n = len(p); d = f'M{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n if close else n - 1):
        a = p[(i - 1) % n] if close or i else p[i]; b = p[i]; c = p[(i + 1) % n]; e = p[(i + 2) % n] if close or i + 2 < n else c
        d += f'C{f1(b[0]+(c[0]-a[0])/6)} {f1(b[1]+(c[1]-a[1])/6)} {f1(c[0]-(e[0]-b[0])/6)} {f1(c[1]-(e[1]-b[1])/6)} {f1(c[0])} {f1(c[1])}'
    return d + ('Z' if close else '')
def samp(p, m):
    """points along the same smooth curve; every extra number in a point is blended too"""
    o = []; n = len(p)
    for i in range(n - 1):
        a, b, c, e = p[max(0, i - 1)], p[i], p[i + 1], p[min(n - 1, i + 2)]
        for j in range(m):
            t = j / m; h = (2*t**3 - 3*t**2 + 1, t**3 - 2*t**2 + t, -2*t**3 + 3*t**2, t**3 - t**2)
            o.append(tuple(h[0]*b[q] + h[1]*(c[q]-a[q])/2 + h[2]*c[q] + h[3]*(e[q]-b[q])/2 for q in range(len(b))))
    return o + [tuple(p[-1])]
def ball(x, y, r, ry=None): ry = ry or r; return f'M{f1(x-r)} {f1(y)}a{f1(r)} {f1(ry)} 0 1 0 {f1(2*r)} 0a{f1(r)} {f1(ry)} 0 1 0 {f1(-2*r)} 0Z'
def box(x, y, w, h): return f'M{f1(x)} {f1(y)}h{f1(w)}v{f1(h)}h{f1(-w)}Z'
def quad(*p): return 'M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in p) + 'Z'
def arch(x, sill, w, h): return f'M{f1(x-w/2)} {f1(sill)}V{f1(sill-h+w/2)}a{f1(w/2)} {f1(w/2)} 0 0 1 {f1(w)} 0V{f1(sill)}Z'
def symbol(svg):
    i = s._id('s'); s.defs.append(f'<g id="{i}">{svg}</g>'); return i
def use(i, x, y, k=1, rot=0, fill=None, flip=False, op=None):
    s.raw(f'<use href="#{i}" transform="translate({f1(x)} {f1(y)})' + (f' rotate({f1(rot)})' if rot else '') + f' scale({-k if flip else k:.3g} {k:.3g})"' + (f' fill="{fill}"' if fill else '') + (f' opacity="{op}"' if op else '') + '/>')
def fade(stops, y0=0, y1=1, page=False, x0=0, x1=0):
    """linear gradient with see-through stops [(offset, colour, opacity)]; in page units if page"""
    i = s._id(); s.defs.append(f'<linearGradient id="{i}"' + (' gradientUnits="userSpaceOnUse"' if page else '') + f' x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}">' + ''.join(f'<stop offset="{o:.3g}" stop-color="{c}"' + (f' stop-opacity="{q:.3g}"' if q < 1 else '') + '/>' for o, c, q in stops) + '</linearGradient>'); return f'url(#{i})'
def glow(stops, cx=.5, cy=.5, r=.5):
    i = s._id(); s.defs.append(f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">' + ''.join(f'<stop offset="{o:.3g}" stop-color="{c}"' + (f' stop-opacity="{q:.3g}"' if q < 1 else '') + '/>' for o, c, q in stops) + '</radialGradient>'); return f'url(#{i})'
@contextlib.contextmanager
def grab():
    """collect what is drawn inside, to make a symbol of it"""
    keep, s.out = s.out, []; box_ = SimpleNamespace(svg='')
    yield box_
    box_.svg = ''.join(s.out); s.out = keep

# ------------------------------------------------------------------ colours
S0, S1, S2, S3, S4, S5 = '#ffffff', '#f0f6ff', '#d8e6ff', '#b7cffb', '#8fabf0', '#6683dd'        # snow, light to deep shade
B0, B1, B2, B3, B4 = '#f4714f', '#d9483a', '#b0303d', '#7d1f3f', '#4c1438'                       # red brick
C0, C1, C2, C3, C4 = '#fff7e6', '#ffe3b0', '#f8c884', '#d99b69', '#a4685f'                       # sandstone
GL, GO, AM = '#fff2b0', '#ffd24d', '#ffa53a'                                                     # lamp light
V1, V2, V3, V4 = '#7d73dc', '#5a4cba', '#3a2f8c', '#241c60'                                      # violet shade
INK = '#0d1a4a'

# ------------------------------------------------------------------ sky: deep glacier blue, a thin warm rim at the horizon, all below the last star
STOPS = [(0, '#070f3d'), (240, '#0a1b60'), (520, '#0f2f8e'), (800, '#1545b2'), (980, '#2859c8'), (1090, '#4964d2'), (1170, '#7871dc'), (1240, '#b583dc'), (1300, '#ee95c8'), (1360, '#ffb0a8'), (1430, '#ffd49a'), (1500, '#ffe9b0'), (2210, '#ffe9b0')]
def at_y(y):
    for (a, p), (b, q) in zip(STOPS, STOPS[1:]):
        if y <= b: return mix(p, q, (y - a) / (b - a))
    return STOPS[-1][1]
# the two hems of the northern lights: (x, y, height of the rays, strength)
HEM2 = [(-60, 650, 250, .35), (160, 700, 270, .4), (420, 640, 250, .3), (700, 560, 260, .25), (980, 590, 300, .5), (1220, 500, 330, .9), (1450, 380, 330, 1), (1760, 330, 300, 1)]
HEM1 = [(-60, 930, 270, .8), (130, 985, 300, 1), (300, 940, 330, 1), (430, 820, 340, .8), (600, 740, 300, .7), (800, 770, 270, .7), (960, 880, 300, 1), (1110, 905, 360, 1), (1240, 800, 420, 1), (1370, 660, 440, 1), (1540, 610, 420, .9), (1760, 640, 400, .8)]
# top edge of everything drawn below, measured from a render of the landscape alone, with room to spare; never lower than 1130, where the sky turns pale
SKY = [(0, 1130), (462, 1130), (480, 1034), (644, 1034), (662, 1130), (900, 1130), (916, 1094), (1080, 1094), (1098, 1030), (1130, 1006), (1190, 966), (1292, 966), (1352, 1006), (1384, 1030), (1402, 1094), (1564, 1094), (1582, 1130), (1700, 1130)]
P = samp(HEM1, 5); RIM = [(a[0] - 6, min(a[1], b[1]) - 92, b[0] - a[0] + 12, abs(b[1] - a[1]) + 100) for a, b in zip(P, P[1:])]      # no star sits on the brightest rim, so that every star colour stays easy to see
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=[at_y(max(0, k * 2204 / 88 - 2)) for k in range(89)], avoid=RIM)

# northern lights, slipped in behind the stars: every curtain is a row of tall rays that stand on one waving hem
behind = []
def curtain(pts, m, seed, grad, op, lean=0):
    """pts: (hem x, hem y, ray height, strength)"""
    r = random.Random(seed); p = samp(pts, m); a = 1; b = 1
    for (x0, y0, h0, o0), (x1, y1, h1, o1) in zip(p, p[1:]):
        a = lerp(a, r.uniform(.68, 1.26), .5); b = lerp(b, r.uniform(.4, 1.4), .55); h = (h0 + h1) / 2 * a
        behind.append(f'<path d="M{f1(x0)} {f1(y0)}L{f1(x1+.6)} {f1(y1)}L{f1(x1+lean+.6)} {f1(y1-h)}L{f1(x0+lean)} {f1(y0-h)}Z" fill="{grad}" opacity="{f1(100*op*b*(o0+o1)/2)[:4]}%"/>')
A1 = fade([(0, '#74ffdf', 0), (.035, '#74ffdf', .92), (.09, '#38ecc9', .86), (.30, '#1fb2e2', .56), (.58, '#6a5cf5', .44), (1, '#c04fe8', 0)], 1, 0)
A2 = fade([(0, '#7f93ff', 0), (.06, '#7a93ff', .62), (.38, '#7a52ee', .46), (1, '#d24fd0', 0)], 1, 0)
curtain(HEM2, 9, 5, A2, .72, 30); curtain(HEM1, 12, 8, A1, .58, 26)
s.out[1:1] = behind

# ------------------------------------------------------------------ building parts
class Win:
    """windows of one building, collected so that each colour is a single path. x = centre, y = top"""
    def __init__(q, seed, share=.7): q.f = q.l = q.d = q.b = q.h = ''; q.r = random.Random(seed); q.s = share
    def add(q, x, y, w, h, round=False, e=2.4, lit=None, hood=0):
        on = (q.r.random() < q.s) if lit is None else lit
        q.f += arch(x, y + h + e, w + 2 * e, h + 2 * e) if round else box(x - w / 2 - e, y - e, w + 2 * e, h + 2 * e)
        g = arch(x, y + h, w, h) if round else box(x - w / 2, y, w, h)
        if on: q.l += g
        else: q.d += g
        q.b += f'M{f1(x)} {f1(y)}v{f1(h)}M{f1(x-w/2)} {f1(y+h*.45)}h{f1(w)}'
        if hood: z = w / 2 + e + hood; q.h += f'M{f1(x-z)} {f1(y+w/2+3)}a{f1(z)} {f1(z)} 0 0 1 {f1(2*z)} 0'
    def draw(q, frame, lit=GO, dim='#3c2a6e', bar=None, sw=1.6, hood=None, hw=3.4):
        if q.h: s.path(q.h, stroke=hood, sw=hw, cap='butt')
        s.path(q.f, frame); s.path(q.l, lit); s.path(q.d, dim); s.path(q.b, stroke=bar or frame, sw=sw, cap='butt')
def snowcap(top, depth, seed=1, col=S0, shade=S3, lift=3, step=13, taper=False, end=.35):
    """snow lying along a roof line: top = points from left to right; the lower edge hangs in soft drips"""
    r = random.Random(seed); P = []
    for (x0, y0), (x1, y1) in zip(top, top[1:]):
        n = max(1, round_(math.hypot(x1 - x0, y1 - y0) / step)); P += [(lerp(x0, x1, i / n), lerp(y0, y1, i / n)) for i in range(n)]
    P.append(top[-1]); n = len(P) - 1; f = (lambda i: math.sin(math.pi * i / n) ** .6) if taper else (lambda i: end if i in (0, n) else .4 if not end and i in (1, n - 1) else 1)
    low = [(x, y + depth * f(i) * (1 if i in (0, n) else r.uniform(.75, 1.15) if i % 2 else r.uniform(.3, .6))) for i, (x, y) in enumerate(P)]; m = len(top) - 1
    up = [(x, y - lift * (math.sin(math.pi * i / m) ** .5 if taper else 1)) for i, (x, y) in enumerate(top)]; d = 'M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in up) if not taper else sm(up); lo = sm(low[::-1])
    if shade: s.raw(f'<path transform="translate(1 {f1(max(2, depth*.18))})" d="{d}L{lo[1:]}Z" fill="{shade}"/>')
    s.path(d + 'L' + lo[1:] + 'Z', col)
round_ = round

# ------------------------------------------------------------------ the city and the white granite dome of the state capitol, far left
HZ = 1480                                                                                       # the far shore line
def city():
    r = random.Random(4); d = {0: '', 1: ''}; w = ''
    for lay, (y0, lo, hi, x0, x1) in enumerate(((HZ, 60, 112, -10, 330), (HZ, 30, 66, -10, 330))):
        x = x0
        while x < x1:
            bw, bh = r.uniform(26, 50), r.uniform(lo, hi)
            if lay == 0 and 100 < x + bw / 2 < 262: bh = min(bh, 62)
            d[lay] += box(x, y0 - bh, bw + 1, bh + 14)
            if r.random() < .4: d[lay] += box(x + bw * .3, y0 - bh - 7, bw * .34, 8)
            for i in range(int(bw // 9)):
                for j in range(int(bh // 11)):
                    if r.random() < .42: w += box(x + 4 + i * 9, y0 - bh + 6 + j * 11, 4.4, 5.4)
            x += bw + r.choice((0, 0, 3))
        s.path(d[lay], ('#8f7fe0', '#6257c4')[lay]); s.path(w, '#ffe08a' if lay else '#ffd9a0'); w = ''
def capitol(x, y, k=1):
    W, Wl, Ws, Wd = '#fff6ea', '#ffffff', '#d9cdf4', '#a99be0'
    with s.at(x, y, k):
        s.ellipse(0, -128, 150, 150, glow([(0, '#fff0c0', .75), (.5, '#ffd9b0', .28), (1, '#ffc0c0', 0)]))
        # wings with their porticoes
        for sx in (-1, 1):
            q = W if sx < 0 else Ws; s.rect(-112 if sx < 0 else 34, -62, 78, 66, q); s.rect(-114 if sx < 0 else 32, -66, 82, 6, Wl if sx < 0 else W)
            s.path(''.join(box((-104 if sx < 0 else 42) + i * 11.5, -52, 5, 11) + box((-104 if sx < 0 else 42) + i * 11.5, -33, 5, 13) for i in range(6)), Wd if sx < 0 else '#8b7ccf')
            s.path(f'M{sx*66-15} -66a15 13 0 0 1 30 0Z', Wl if sx < 0 else W); s.rect(sx * 66 - 15, -72, 30, 8, Ws)
        s.rect(-38, -78, 76, 82, W); s.rect(14, -78, 24, 82, Ws); s.path(quad((-42, -76), (0, -94), (42, -76)), Wl); s.path(quad((0, -94), (42, -76), (6, -76)), Ws)
        s.path(''.join(box(-33 + i * 12.4, -70, 5.4, 62) for i in range(6)), Wd); s.rect(-46, -8, 92, 12, Wl)
        # drum with its ring of columns
        s.rect(-45, -106, 90, 32, W); s.rect(18, -106, 27, 32, Ws); s.rect(-50, -110, 100, 7, Wl); s.rect(-39, -150, 78, 42, W); s.rect(16, -150, 23, 42, Ws)
        s.path(''.join(arch(-31 + i * 10.4, -112, 5.6, 28) for i in range(7)), '#ffc96a'); s.path(''.join(box(-37.4 + i * 10.4, -146, 3, 36) for i in range(8)), Wl)
        s.rect(-44, -154, 88, 6, Wl); s.rect(-37, -166, 74, 13, W); s.rect(15, -166, 22, 13, Ws); s.path(''.join(box(-31 + i * 11, -163, 5, 7) for i in range(6)), Wd); s.rect(-40, -169, 80, 5, Wl)
        # dome with ribs, lantern, golden figure
        s.path('M-36 -168C-36 -212 -18 -236 0 -238C18 -236 36 -212 36 -168Z', W); s.path('M6 -238C22 -232 36 -210 36 -168H18C20 -200 16 -224 6 -238Z', Ws)
        s.path('M-24 -168C-24 -204 -12 -226 -3 -236M-9 -168C-9 -200 -5 -226 -1 -238M9 -168C9 -200 5 -226 1 -238M24 -168C24 -204 12 -226 3 -236', stroke=Wd, sw=1.8)
        s.rect(-9, -242, 18, 6, Wl); s.rect(-6, -258, 12, 17, W); s.path(box(-3.6, -256, 2.4, 13) + box(1.2, -256, 2.4, 13), Wd); s.path('M-8 -257L0 -271L8 -257Z', Wl); s.path('M-3 -270C-4 -280 -2 -284 0 -284C2 -284 4 -280 3 -270Z', GO); s.circle(0, -287, 2.8, GO); s.path('M1 -281L9 -285', stroke=GO, sw=2.4)

# ------------------------------------------------------------------ Science Hall, red brick with round arches and steep roofs
def science(x, y, k=1):
    SL, SM, SD = '#6f8ad6', '#4c64b4', '#36478f'; ST, SU, SV = '#8d88c6', '#6a64a6', '#4b4585'
    with s.at(x, y, k):
        w = Win(12, .74); br = ''
        # long wings between the tower and the end pavilions
        for sx in (-1, 1):
            a, b = (-160, -60) if sx < 0 else (60, 160)
            s.path(box(a + 34 if sx < 0 else a + 40, -292, 17, 50), B2); s.path(box(a + 44 if sx < 0 else a + 50, -292, 7, 50), B3); s.rect((a + 31) if sx < 0 else a + 37, -296, 23, 7, S0)
            s.path(quad((a, -194), (b, -194), (b, -254), (a, -254)), SM if sx < 0 else SD); snowcap([(a, -254), (b, -254)], 34, 3 + sx, S1, S3, 1)
            s.rect(a, -196, b - a, 200, B1 if sx < 0 else B2); s.rect(a, -198, b - a, 6, C2 if sx < 0 else C3); s.rect(a, -46, b - a, 50, ST if sx < 0 else SU)
            for i in (0, 1):
                X = sx * (92 + i * 40); w.add(X, -180, 21, 28); w.add(X, -122, 21, 28); w.add(X, -78, 22, 28, True, hood=4); w.add(X, -34, 16, 20, lit=i == 0); br += box(X - 11, -146, 22, 9)
            s.rect(a, -84, b - a, 4, B0 if sx < 0 else B1)
        # end pavilions with hipped roofs and a big dormer
        for sx in (-1, 1):
            c = sx * 218; L, R = c - 68, c + 68; m, dk, lt = (B1, B2, B0) if sx < 0 else (mix(B1, B2, .35), B3, B1)
            s.path(quad((L - 9, -230), (c - 12, -306), (c + 12, -306), (R + 9, -230)), SL if sx < 0 else SM); s.path(quad((c + 12, -306), (R + 9, -230), (c + 34, -230)), SD); snowcap([(L - 7, -232), (c - 12, -306), (c + 12, -306), (R + 7, -232)], 24, 8 + sx, S0, S3, 2, end=0)
            s.rect(L, -226, 136, 230, m); s.rect(R - 26, -226, 26, 230, dk); s.rect(L, -46, 136, 50, ST); s.rect(R - 26, -46, 26, 50, SV)
            s.path(''.join(box(L + 6 + (i % 4) * 34 + (12 if i // 4 % 2 else 0), -40 + (i // 4) * 15, 14 if i % 8 == 7 else 21, 8) for i in range(12)), SU)
            s.path(box(L, -128, 136, 4) + box(L, -84, 136, 4), lt); s.rect(L - 9, -234, 154, 10, C2); s.rect(R - 26, -234, 35, 10, C3); s.path(''.join(box(L - 5 + i * 9.4, -224, 5, 5) for i in range(16)), B2); s.rect(L - 9, -238, 154, 6, S0)
            for i in (-1, 0, 1): X = c - 6 + i * 40; w.add(X, -204, 23, 38, True, hood=5); w.add(X, -118, 21, 28); w.add(X, -78, 23, 28, True, hood=5); w.add(X, -34, 16, 20, lit=i == 1); br += box(X - 11, -154, 22, 16)
            # dormer
            s.path(quad((c - 30, -234), (c - 30, -274), (c, -314), (c + 30, -274), (c + 30, -234)), m); s.path(quad((c + 8, -234), (c + 8, -303), (c + 30, -274), (c + 30, -234)), dk); s.path(f'M{c-34} -270L{c} -316L{c+34} -270', stroke=S0, sw=7); s.path(f'M{c-34} -266L{c} -311L{c+34} -266', stroke=S3, sw=2.5); w.add(c, -280, 24, 38, True, hood=4, lit=True)
            s.path(f'M{c} -314V-326', stroke=C3, sw=4); s.circle(c, -328, 4, C2)
        # the tall middle tower
        s.path(quad((-64, -332), (-24, -386), (24, -386), (64, -332)), SM); s.path(quad((24, -386), (64, -332), (30, -332)), SD)
        s.rect(-72, -336, 144, 340, B1); s.rect(42, -336, 30, 340, B2); s.rect(-72, -52, 144, 56, ST); s.rect(42, -52, 30, 56, SV); s.path(''.join(box(-68 + (i % 4) * 37 + (10 if i // 4 % 2 else 0), -47 + (i // 4) * 16, 16 if i % 8 == 7 else 24, 9) for i in range(12)), SU)
        for yy, hh, q in ((-206, 9, B0), (-218, 4, B0), (-262, 4, B0), (-134, 4, B0)): s.rect(-72, yy, 144, hh, q); s.rect(42, yy, 30, hh, B1)
        # corner turrets with pointed slate caps
        for c in (-60, 60):
            m, dk = (B1, B2) if c < 0 else (B2, B3)
            s.rect(c - 15, -344, 30, 92, m); s.rect(c + 5, -344, 10, 92, dk); s.path(''.join(f'M{c-13} {-336+i*13}l13 13l13 -13M{c-13} {-323+i*13}l13 -13l13 13' for i in range(0, 5, 2)), stroke=B0 if c < 0 else B1, sw=2.4); s.rect(c - 18, -350, 36, 8, C2 if c < 0 else C3)
            s.path(quad((c - 20, -349), (c, -414), (c + 20, -349)), SL); s.path(quad((c, -414), (c + 20, -349), (c + 5, -349)), SD); s.path(quad((c - 1, -413), (c - 21, -349), (c - 8, -349), (c - 5, -364), (c - 9, -371), (c - 2, -388)), S0); s.path(f'M{c} -410V-428', stroke='#7fd6c4', sw=3.4); s.circle(c, -429, 3.6, '#7fd6c4')
        # stepped gable
        s.path(quad((-46, -332), (0, -406), (46, -332)), B1); s.path(quad((0, -406), (46, -332), (16, -332)), B2); s.path('M-50 -330L0 -411L50 -330', stroke=S0, sw=8); s.path('M-48 -324L0 -402L48 -324', stroke=S3, sw=2.6); s.path('M0 -410V-426', stroke=C3, sw=5); s.circle(0, -428, 5, C2)
        for X in (-9, 9): w.add(X, -356, 11, 20, lit=True)
        for X in (-28, 0, 28): w.add(X, -316, 19, 36, True, hood=4, lit=X != 28); w.add(X, -196, 21, 40, True, hood=5); w.add(X, -126, 20, 30)
        for i in range(6): w.add(-35 + i * 14 + (0 if i % 2 else 2), -252, 8.4, 22, True, e=1.8)
        br += ''.join(box(X - 10, -150, 20, 12) for X in (-28, 0, 28))
        s.path(br, B2); w.draw(C0, GO, '#46286e', '#c9793f', 1.5, B0)
        # great round stone doorway and its steps
        s.path('M-46 4V-46A46 46 0 0 1 46 -46V4Z', C3); s.path('M-46 4V-46A46 46 0 0 1 32 -79L25 -66A32 32 0 0 0 -32 -46V4Z', C2); s.path(''.join(f'M{f1(math.cos(a)*33)} {f1(-46-math.sin(a)*33)}L{f1(math.cos(a)*46)} {f1(-46-math.sin(a)*46)}' for a in [math.pi * i / 8 for i in range(1, 8)]), stroke=C4, sw=2)
        s.path('M-32 4V-46A32 32 0 0 1 32 -46V4Z', '#ffbb4a'); s.path('M-32 -44A32 32 0 0 1 32 -44Z', GL); s.path('M0 -78V4M-32 -44H32M-18 -44V4M18 -44V4M-22 -68L0 -44L22 -68', stroke=C4, sw=3); s.rect(-50, 0, 100, 5, S1)

# ------------------------------------------------------------------ Bascom Hall on top of the hill, sandstone with a white columned porch
def bascom(x, y, k=1):
    SL, SD = '#7c8fd0', '#51619f'; T, Ts = S0, '#c9d3f7'
    def rail(a, b, yy, h=14, sh=False):
        q, g = (Ts, S4) if sh else (T, S3); s.rect(a, yy, b - a, h, g); s.path(''.join(box(a + 3 + i * 6.2, yy + 3, 3.4, h - 5) for i in range(int((b - a - 4) / 6.2))), q); s.rect(a - 1, yy - 3, b - a + 2, 5, q); s.rect(a - 1, yy + h - 3, b - a + 2, 5, q)
    with s.at(x, y, k):
        w = Win(31, .72)
        for sx in (-1, 1):
            # wing
            a, b = (-262, -110) if sx < 0 else (110, 262); q = C2 if sx < 0 else mix(C2, C3, .35)
            s.rect(a, -112, b - a, 116, q); rail(a, b, -133); s.rect(a, -121, b - a, 11, T); s.rect(a, -111, b - a, 4, C3); s.rect(a, -34, b - a, 3, C3); s.rect(a, -71, b - a, 2.4, C3)
            for i in range(5):
                X = sx * (134 + i * 27); w.add(X, -101, 12, 21); w.add(X, -65, 12, 23)
                if i != 2: w.add(X, -27, 13, 24, True)
            X = sx * 188; s.rect(X - 17, -34, 34, 38, T); s.path(quad((X - 22, -32), (X, -48), (X + 22, -32)), T); s.path(quad((X - 13, -34), (X, -43), (X + 13, -34)), C2); s.rect(X - 10, -28, 20, 32, '#ffb84a'); s.path(f'M{X} -28V4M{X-10} -14H{X+10}', stroke=C4, sw=2)
            # end pavilion
            a, b = (-332, -258) if sx < 0 else (258, 332); q = C2 if sx < 0 else mix(C2, C3, .3)
            s.rect(a, -116, 74, 120, q); s.rect(b - 13, -116, 13, 120, C3); s.path(''.join(box(a + 5 + i * 21, -110, 5, 76) for i in range(4)), C1 if sx < 0 else C2); rail(a - 3, b + 3, -138); s.rect(a - 5, -125, 84, 12, T); s.rect(b - 13, -125, 18, 12, Ts); s.rect(a, -34, 74, 4, C1)
            for i in range(3): X = a + 17.5 + i * 21; w.add(X, -101, 9.5, 21); w.add(X, -65, 9.5, 23); w.add(X, -27, 10.5, 24, True)
        w.draw(T, GO, '#5a4596', '#d9914a', 1.2)
    with s.at(x, y, k * 1.26):
        # middle block with attic floor and grey hipped roof
        w = Win(35, .75)
        s.path(quad((-105, -160), (-34, -216), (34, -216), (105, -160)), SL); s.path(quad((34, -216), (105, -160), (60, -160)), SD); snowcap([(-103, -162), (-34, -216), (34, -216), (103, -162)], 22, 5, S0, S3, 2, end=0)
        s.rect(-98, -160, 196, 164, C2); s.rect(70, -160, 28, 164, C3); s.rect(-104, -164, 208, 8, T); s.rect(70, -164, 34, 8, Ts); s.rect(-102, -124, 204, 9, T); s.rect(70, -124, 32, 9, Ts); s.rect(-98, -34, 196, 3, C3)
        for sx in (-1, 1):
            for i in (0, 1): X = sx * (72 + i * 14.5) + (-2 if sx > 0 else 2); w.add(X, -150, 8.6, 15); w.add(X, -101, 8.6, 21); w.add(X, -65, 8.6, 23); w.add(X, -27, 9, 24, True)
        w.draw(T, GO, '#5a4596', '#d9914a', 1.2)
        # porch: lamplit loggia behind the columns, three round arches below
        s.rect(-62, -122, 124, 126, '#ee9a45'); s.rect(-62, -122, 124, 26, '#c05f4a'); s.path(''.join(box(X - 8, -94, 16, 40) for X in (-30, 0, 30)), GL); s.path(''.join(f'M{X} -94v40M{X-8} -76h16' for X in (-30, 0, 30)), stroke='#e08a3a', sw=2)
        s.rect(-68, -46, 136, 50, C1); s.rect(46, -46, 22, 50, C2); s.path(''.join(f'M-68 {yy}H68' for yy in (-34, -22, -10)), stroke=C3, sw=1.6); s.path(''.join(arch(X, 4, 27, 36) for X in (-39, 0, 39)), '#7a3f6a'); s.path(''.join(arch(X, 4, 21, 32) for X in (-39, 0, 39)), '#ffb54a'); s.path(''.join(box(X - 7, -18, 14, 22) for X in (-39, 0, 39)), '#a8504a')
        s.rect(-70, -51, 140, 7, T); s.path(''.join(box(-50 + i * 6.3, -61, 3, 11) for i in range(17)), T); s.rect(-58, -64, 116, 4, T)
        for X in (-59, -44, -15, 15, 44, 59): s.rect(X - 5, -121, 10, 71, T); s.rect(X + 1.5, -121, 3.5, 71, Ts); s.path(box(X - 7.4, -123, 14.8, 5) + box(X - 7.4, -54, 14.8, 4.6), T)
        s.rect(-73, -139, 146, 17, T); s.rect(-73, -126, 146, 4, Ts); s.path(quad((-80, -138), (0, -174), (80, -138)), S3); s.path(quad((-62, -141), (0, -168), (62, -141)), C1); s.path(quad((0, -168), (62, -141), (18, -141)), C2); s.ellipse(0, -150, 14, 6.4, T); s.ellipse(0, -150, 8, 3.6, C3)
        s.path('M-86 -139Q-42 -160 0 -184Q42 -160 86 -139L80 -136L0 -172L-80 -136Z', S0)
        for i in range(4): s.rect(-70 - i * 7, 4 + i * 4.4, 140 + i * 14, 5, S0 if i % 2 == 0 else S2)

# ------------------------------------------------------------------ frosted winter trees, as symbols (100 units tall, foot at 0,0)
MIST = glow([(0, '#dbe8ff', .5), (.6, '#cfe0ff', .3), (1, '#cfe0ff', 0)])
def elm(seed, limbs=5, open_=.62, depth=5):
    """vase-shaped elm, its finest twigs white with frost"""
    r = random.Random(seed); P = [''] * 7; snow = ''
    def grow(x, y, a, L, lev, out):
        nonlocal snow
        a += r.uniform(-.07, .07); c, n = math.cos(a), math.sin(a); x1, y1 = x + c * L, y + n * L; bx, by = x + math.cos(a - out * .12) * L * .55, y + math.sin(a - out * .12) * L * .55
        P[lev] += f'M{f1(x)} {f1(y)}Q{f1(bx)} {f1(by)} {f1(x1)} {f1(y1)}'
        if lev < 3 and abs(c) > .18: snow += f'M{f1(x+c*L*.12)} {f1(y+n*L*.12-1.6)}Q{f1(bx)} {f1(by-1.8)} {f1(x+c*L*.9)} {f1(y+n*L*.9-1.4)}'
        if lev >= depth: return
        for q in (-1, 1):
            b = a + q * r.uniform(.20, .40)
            if lev >= 2: b += .1 if math.cos(b) > 0 else -.1
            grow(x1, y1, b, L * r.uniform(.66, .84), lev + 1, q)
        if lev in (2, 3) and r.random() < .55: grow(x1, y1, a + r.uniform(-.1, .1), L * .7, min(depth, lev + 2), 0)
    for i in range(limbs): q = i / (limbs - 1) * 2 - 1; grow(q * 2.2, -24 + abs(q) * 3, -math.pi / 2 + q * open_ + r.uniform(-.05, .05), 24 - abs(q) * 3, 1, q)
    st = ('#4a3a94', 5), ('#4f3f9c', 4), ('#5f50b2', 2.7), ('#8377d2', 1.9), ('#c3d0fb', 1.5), ('#eef4ff', 1.35)
    return f'<ellipse cx="0" cy="-70" rx="46" ry="34" fill="{MIST}"/><path d="M-4.4 1C-2.6 -9 -3 -18 -4 -28H4C3 -18 3 -9 5.2 1Z" fill="#4a3a94"/>' + ''.join(f'<path d="{P[i]}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>' for i, (c, w) in enumerate(st) if P[i]) + f'<path d="{snow}" fill="none" stroke="#ffffff" stroke-width="1.7" stroke-linecap="round"/>'
TREES = [symbol(elm(3)), symbol(elm(29, 5, .7)), symbol(elm(11, 4, .55))]
def spruce(seed):
    r = random.Random(seed); d = e = n = ''; H = 100
    d += box(-3, -10, 6, 12)
    for i in range(5):
        w = 27 - i * 4.7; y = -8 - i * 17; t = y - 27 + i * 1.2; z = r.uniform(-1.5, 1.5)
        e += quad((-w, y), (z, t), (w, y), (w * .5, y - 3), (0, y + 2), (-w * .5, y - 3)); n += quad((z, t), (w, y), (w * .5, y - 3), (w * .12, y + 1))
    sn = ''.join(quad((-(27 - i * 4.7) * .98, -8.5 - i * 17), (0, -35 - i * 15.8), (3, -30 - i * 15.8), (-(27 - i * 4.7) * .35, -14 - i * 17), (-(27 - i * 4.7) * .5, -10 - i * 17)) for i in range(5))
    return f'<path d="{d}" fill="#3b2f7a"/><path d="{e}" fill="#1a8f97"/><path d="{n}" fill="#0f5f86"/><path d="{sn}" fill="#eef5ff"/>'
SPRUCE = symbol(spruce(2))

# plastic flamingos, the city's official bird: a flock of them was first planted on this hill in 1979
FP, FD, FL = '#ff5a9d', '#d8297f', '#ffb0d0'
FLA = symbol(f'<path d="M-3 -44V0M5 -44V0" stroke="#3a2f8c" stroke-width="2.6"/><path d="M14 -52C24 -66 6 -74 14 -88C18 -96 28 -96 30 -89" fill="none" stroke="{FP}" stroke-width="7.4" stroke-linecap="round"/><path d="M-32 -50C-18 -72 12 -72 19 -54C20 -40 -4 -34 -18 -42Z" fill="{FP}"/><path d="M-32 -50C-20 -62 -4 -62 6 -53C-6 -44 -20 -45 -32 -50Z" fill="{FD}"/><path d="M29 -93L39 -84L33 -83L27 -87Z" fill="#241c60"/>')
FLB = symbol(f'<path d="M-3 -44V0M5 -44V0" stroke="#3a2f8c" stroke-width="2.6"/><path d="M13 -54C24 -66 32 -60 30 -46C29 -38 27 -32 28 -26" fill="none" stroke="{FP}" stroke-width="7.4" stroke-linecap="round"/><path d="M-32 -50C-18 -72 12 -72 19 -54C20 -40 -4 -34 -18 -42Z" fill="{FP}"/><path d="M-32 -50C-20 -62 -4 -62 6 -53C-6 -44 -20 -45 -32 -50Z" fill="{FD}"/><path d="M24 -26L32 -26L30 -14L25 -16Z" fill="#241c60"/>')

# ------------------------------------------------------------------ Bascom Hill, a smooth hill that a glacier left behind
HILL = [(640, 1500), (752, 1470), (838, 1398), (905, 1312), (975, 1258), (1080, 1242), (1240, 1238), (1420, 1240), (1540, 1254), (1622, 1290), (1720, 1346)]
def hill():
    d = sm(HILL); cp = s.clip(f'<path d="{d}V1530H640Z"/>')
    s.path(d + 'V1530H640Z', s.grad('#ffffff', '#eaf2ff', '#cfe0ff'))
    s.raw(f'<g clip-path="{cp}">')
    s.path(sm([(1440, 1230), (1530, 1290), (1560, 1370), (1530, 1450), (1560, 1540)]) + 'H1760V1200Z', S2); s.path(sm([(1590, 1262), (1650, 1350), (1690, 1440), (1700, 1540)]) + 'H1760V1200Z', S3)
    s.path(sm([(620, 1500), (760, 1478), (900, 1452), (1060, 1470), (1240, 1492), (1420, 1470), (1580, 1484), (1760, 1470)]) + 'V1560H620Z', S2)
    for x, y, w, h, q in ((1010, 1300, 190, 9, S2), (900, 1372, 150, 10, S2), (1440, 1318, 170, 8, S3), (1486, 1398, 120, 9, S3), (840, 1430, 130, 9, S3), (1010, 1420, 90, 8, S2)): s.path(f'M{x-w/2} {y}Q{x} {y-h*2.6} {x+w/2} {y+h*.4}Q{x+w*.1} {y-h*.6} {x-w/2} {y}Z', q)
    # two walks that part below the porch
    for pts in ([(1186, 1262, 6), (1150, 1282, 8), (1070, 1330, 12), (980, 1400, 17), (905, 1500, 26)], [(1294, 1262, 6), (1332, 1282, 8), (1412, 1330, 12), (1492, 1400, 17), (1560, 1500, 26)]):
        up = [(x - w, y) for x, y, w in pts]; dn = [(x + w, y) for x, y, w in pts]; s.path(sm(up) + 'L' + sm(dn[::-1])[1:] + 'Z', '#a9b9f2'); s.path(sm([(x + w * .72, y) for x, y, w in pts]) + 'L' + sm(dn[::-1])[1:] + 'Z', '#8c9fe6'); s.path(sm(up), stroke=S0, sw=4)
    s.raw('</g>'); s.path(d, stroke='#ffffff', sw=6)
def flock():
    r = random.Random(8); B = []
    for j in range(8):
        y = 1296 + j * 25.5; hw = 34 + j * 31; n = 3 + j * 1.35; k = .24 + j * .034
        for i in range(int(n)):
            x = 1240 + (2 * (i + .5) / int(n) - 1) * hw + r.uniform(-9, 9); B.append((x, y + r.uniform(-6, 6), k))
    B.sort(key=lambda q: q[1])
    s.path(''.join(ball(x + 4 * k, y, 15 * k, 4 * k) for x, y, k in B), S3)
    for x, y, k in B: use(r.choice((FLA, FLA, FLB)), x, y, k, flip=r.random() < .38)
def lamp(x, y, h, k=1):
    s.circle(x, y - h, 26 * k, glow([(0, '#fff0b0', .85), (.45, '#ffd06a', .35), (1, '#ffb060', 0)])); s.path(f'M{f1(x)} {f1(y)}V{f1(y-h+6*k)}', stroke=V4, sw=3 * k); s.path(quad((x - 4.5 * k, y - h - 6 * k), (x + 4.5 * k, y - h - 6 * k), (x + 3 * k, y - h + 6 * k), (x - 3 * k, y - h + 6 * k)), GL); s.path(quad((x - 6 * k, y - h - 6 * k), (x, y - h - 12 * k), (x + 6 * k, y - h - 6 * k)), V4)

# ------------------------------------------------------------------ very small people, sledders on dining hall trays, terrace chairs by the lake wall
def mini(x, y, k, coat, hat_, skin, legs_='#33297f'):
    with s.at(x, y, k): s.path(box(-6, -14, 4.6, 14) + box(1.4, -14, 4.6, 14), legs_); s.path('M-9 -11C-9 -28 -6 -33 0 -33C6 -33 9 -28 9 -11Z', coat); s.path('M2 -33C7 -32 9 -27 9 -11H3Z', darken(coat, .25)); s.circle(0, -39, 6.6, skin); s.path('M-7.4 -40a7.4 7.6 0 0 1 14.8 0Z', hat_)
def sledder(x, y, k, tray, coat, hat_, skin, flip=False):
    with s.at(x, y, k, 22, flip): s.path('M-22 -2Q0 5 20 -1Q27 -4 26 -10', stroke=tray, sw=6); s.path('M-9 -5Q8 -12 19 -7', stroke='#33297f', sw=7); s.path('M-14 -5C-15 -21 -10 -28 -4 -27C2 -26 4 -14 2 -5Z', coat); s.path('M-9 -22L-18 -38M-2 -22L8 -37', stroke=coat, sw=5.4); s.circle(-4, -34, 6.8, skin); s.path('M-11.4 -35a7.4 7.6 0 0 1 14.8 0Z', hat_)
def tiny_chair(x, y, c, k=1):
    d = darken(c, .35)
    with s.at(x, y, k): s.path('M-10 -13L-14 0M10 -13L14 0M-12 -5H12', stroke=d, sw=2.8); s.circle(0, -25, 13, c); s.path(''.join(f'M{f1(math.cos(a)*5)} {f1(-25+math.sin(a)*5)}L{f1(math.cos(a)*10)} {f1(-25+math.sin(a)*10)}' for a in [math.pi * i / 6 + .26 for i in range(12)]), stroke=d, sw=2); s.ellipse(0, -12, 12.5, 3.6, c); s.path('M-10 -34Q0 -44 10 -34Q0 -38 -10 -34Z', S0); s.path('M-10 -14Q0 -18 10 -14Q0 -11 -10 -14Z', S0)

# ------------------------------------------------------------------ the campus shore, drawn once as a symbol and used twice: standing, and mirrored in the ice
ICE = 1500
with grab() as shore:
    city(); capitol(178, HZ, 1.0)
    for x, y, k, i in ((276, 1492, .96, 0), (330, 1494, .74, 1), (26, 1494, .9, 1), (92, 1496, .62, 2)): use(TREES[i], x, y, k)
    for x, y, k, i in ((846, 1452, 1.5, 1), (914, 1386, 1.42, 0)): use(TREES[i], x, y, k)
    hill(); science(566, HZ - 2, 1.0)
    for x, y, k, i, f in ((900, 1326, 1.2, 2, 0), (1590, 1296, 1.36, 1, 0), (1660, 1346, 1.6, 0, 1)): use(TREES[i], x, y, k, flip=f)
    bascom(1240, 1240, .95)
    for x, y, h in ((1128, 1292, 34), (1352, 1292, 34), (1040, 1346, 44), (1440, 1346, 44), (950, 1420, 56), (1528, 1420, 56)): lamp(x, y, h, h / 44)
    s.path('M1478 1258Q1530 1284 1552 1322M1506 1256Q1574 1300 1600 1366', stroke=S4, sw=3.4); sledder(1556, 1328, .74, '#ff8a3c', '#1fc9b4', '#ffd84a', '#8d5a3b'); sledder(1606, 1374, .9, '#ffd23f', '#ff5a6e', '#7a5cf0', '#f1c19b')
    for q in ((1066, 1366, .74, '#ffb938', '#ff5a6e', '#c68642'), (1084, 1360, .7, '#1fc9b4', '#ffd84a', '#5c3a26'), (962, 1452, .92, '#ff5a9d', '#33297f', '#f1c19b')): mini(*q)
    flock()
    use(TREES[1], 884, 1488, 1.14)
    # the lake wall in front of the campus, deep in snow
    s.path(box(-4, 1478, 860, 26), '#8d88c6'); s.path(''.join(box(-4 + i * 34 + (j % 2) * 16, 1484 + j * 9, 26, 6) for j in range(2) for i in range(25)), '#6a64a6')
    for q in ((440, 1477, .98, '#ffd23f', '#1fc9b4', '#c68642'), (462, 1477, .84, '#ff5a6e', '#ffffff', '#f1c19b'), (604, 1477, 1, '#1fc9b4', '#ff6a3d', '#5c3a26')): mini(*q)
    for x, c in ((694, '#2f9e5b'), (728, '#ffc83d'), (774, '#ff7a35'), (806, '#2f9e5b')): tiny_chair(x, 1477, c, 1)
    snowcap([(-6, 1477), (300, 1479), (520, 1476), (760, 1479), (862, 1486)], 9, 2, S0, S3, 5, 22)
    for x in (396, 520, 656, 748): lamp(x, 1480, 50, 1)
    d = sm([(796, 1507), (826, 1494), (862, 1486), (960, 1485), (1140, 1492), (1330, 1487), (1520, 1493), (1710, 1488)]); s.path(d + 'V1507Z', S0); s.path(sm([(796, 1507), (850, 1499), (1000, 1500), (1200, 1501), (1420, 1499), (1710, 1500)]) + 'V1507Z', S3)
SHORE = symbol(shore.svg); use(SHORE, 0, 0)

# ------------------------------------------------------------------ the frozen lake: a dark mirror near the campus, clear green glass near us
s.rect(-2, ICE, 1704, 2204 - ICE, '#2f6fd6')
cp = s.clip(f'<rect x="-2" y="{ICE}" width="1704" height="330"/>')
s.raw(f'<g clip-path="{cp}"><rect x="-2" y="{ICE}" width="1704" height="340" fill="{fade([(0, "#f7b0c4", 1), (.12, "#c79be4", 1), (.4, "#5f86ea", 1), (1, "#2f6fd6", 1)])}"/><use href="#{SHORE}" transform="translate(0 {ICE*1.62:.1f}) scale(1 -.62)" opacity=".5"/></g>')
s.rect(-2, ICE, 1704, 2204 - ICE, fade([(0, '#3a78e4', .12), (.10, '#3a78e4', .34), (.24, '#205fd0', .76), (.36, '#1352b8', 1), (.52, '#0d5cac', 1), (.68, '#0b74ab', 1), (.84, '#0d8db0', 1), (1, '#18a8b0', 1)]))
# the northern lights shine back from the ice as soft upright patches of green
A3 = glow([(0, '#4ff0d0', .40), (.45, '#4ff0d0', .19), (1, '#4ff0d0', 0)])
for x, y, w, h in ((96, 1766, 84, 170), (352, 1812, 60, 150), (478, 1790, 74, 190), (700, 1880, 110, 120), (1448, 1800, 96, 130), (1606, 1812, 84, 170)): s.ellipse(x, y, w, h, A3)

# ------------------------------------------------------------------ the surface of the ice: pale streaks, wind-blown snow, long curling skate marks
def surface():
    r = random.Random(21); a = b = ''
    for _ in range(66):
        z = r.random() ** 1.5; y = 1510 + z * 420; w = (26 + 190 * z) * r.uniform(.5, 1.25); x = r.uniform(-60, 1720); h = 1.4 + 3.2 * z; seg = f'M{f1(x)} {f1(y)}Q{f1(x+w*.5)} {f1(y-h)} {f1(x+w)} {f1(y)}Q{f1(x+w*.5)} {f1(y+h)} {f1(x)} {f1(y)}Z'
        if r.random() < .6: a += seg
        else: b += seg
    s.path(a, '#ffffff', opacity=.34); s.path(b, '#a8ecff', opacity=.32)
def patch(x, y, w, h, seed, q=0):
    r = random.Random(seed); n = 14; P = []
    for i in range(n): a = 2 * math.pi * i / n; m = r.uniform(.66, 1.12); P.append((x + math.cos(a) * w / 2 * m, y + math.sin(a) * h / 2 * (m * .5 + .5)))
    d = sm(P, True); s.raw(f'<path transform="translate(2 {f1(3+h*.1)})" d="{d}" fill="{(S4, S5)[q]}"/>'); s.path(d, (S1, S2)[q]); s.path(sm([(x + (a - x) * .62 - w * .05, y + (b - y) * .5 - h * .1) for a, b in P], True), (S0, S1)[q])
surface()
for pts in ([(-20, 1880), (180, 1850), (380, 1868), (510, 1922), (440, 1978), (312, 1952), (372, 1884), (570, 1852), (830, 1872)], [(-20, 1800), (240, 1816), (480, 1784), (690, 1704), (756, 1640), (700, 1612), (606, 1634)], [(1308, 1752), (1440, 1762), (1570, 1738), (1720, 1752)]): s.path(sm(pts), stroke='#dff4ff', sw=3.2, opacity=.72)
for a in ((548, 1858, 190, 22, 1, 0), (52, 1752, 150, 13, 2, 1), (420, 1580, 170, 9, 3, 1), (640, 1552, 120, 6, 4, 1), (1440, 1786, 230, 18, 5, 0), (1662, 1846, 130, 17, 6, 0), (1318, 1724, 90, 8, 7, 1), (30, 1660, 130, 10, 8, 1), (590, 1908, 84, 11, 9, 1), (1330, 1960, 100, 14, 12, 1)): patch(*a)

# ------------------------------------------------------------------ Picnic Point, the long wooded finger of land that reaches out into the lake
def point():
    top = [(1258, 1560), (1300, 1549), (1390, 1540), (1520, 1531), (1712, 1518)]; Y = 1572; r = random.Random(14); T = []
    ground = lambda x: lerp(1552, 1524, (x - 1290) / 420)
    for i in range(13): x = 1392 + i * 26 + r.uniform(-6, 6); T.append((x, ground(x) - 3, lerp(.52, 1.12, (x - 1390) / 310) * r.uniform(.88, 1.1), r.random() < .3))
    for i in range(9): x = 1366 + i * 41 + r.uniform(-8, 8); T.append((x, ground(x) + 4, lerp(.46, 1.24, (x - 1366) / 330) * r.uniform(.85, 1.08), r.random() < .16))
    with grab() as g:
        s.path('M1362 1552' + ''.join(f'a{f1(w*.55)} {f1(w*.72)} 0 0 1 {f1(w)} {f1(-w*.07)}' for w in [16 + i * 2.1 for i in range(13)]) + 'V1548Z', '#2b4aa6')
        for x, y, k, e in T: use(TREES[int(x) % 3] if e else SPRUCE, x, y, k * (1.15 if e else 1), flip=int(x) % 2 == 0)
        s.path(sm(top) + f'V{Y}C1560 {Y+2} 1380 {Y+1} 1258 1560Z', S0); s.path(f'M1258 1560C1370 1552 1560 1552 1712 1542V{Y}C1560 {Y+2} 1380 {Y+1} 1258 1560Z', S3); s.path(sm([(1380, 1553), (1450, 1547), (1530, 1549), (1610, 1541), (1712, 1541)]) + 'V1548C1600 1552 1480 1556 1380 1553Z', S1)
    i = symbol(g.svg); cp = s.clip(f'<rect x="1240" y="{Y}" width="470" height="90"/>'); s.raw(f'<g clip-path="{cp}"><use href="#{i}" transform="translate(0 {Y*1.6:.0f}) scale(1 -.6)" opacity=".42"/></g>'); use(i, 0, 0)
    # a campfire near the tip, with friends around it
    s.circle(1318, 1540, 64, glow([(0, '#fff0a0', .95), (.3, '#ffb84a', .55), (1, '#ff8a4a', 0)])); s.path(quad((1309, 1570), (1327, 1570), (1322, 1650), (1314, 1650)), '#ffb84a', opacity=.55)
    for q in ((1292, 1560, .92, '#ff5a6e', '#ffd84a', '#c68642'), (1346, 1557, .96, '#1fc9b4', '#ff6fa8', '#5c3a26'), (1366, 1556, .86, '#ffb938', '#7a5cf0', '#f1c19b')): mini(*q)
    s.path('M1307 1557C1301 1543 1312 1536 1314 1522C1326 1532 1334 1544 1329 1557Z', '#ff7a2a'); s.path('M1311 1557C1309 1548 1316 1545 1318 1535C1325 1543 1328 1550 1325 1557Z', '#fff0a0'); s.path('M1302 1560L1334 1554M1302 1554L1334 1560', stroke='#5a2d4a', sw=4.6)
# ------------------------------------------------------------------ tundra swans on the last open water of the bay
SWAN = symbol('<path d="M-46 -8C-56 -20 -50 -30 -40 -32C-20 -46 12 -42 24 -22C28 -8 16 2 -4 2C-24 3 -40 0 -46 -8Z" fill="#ffffff"/><path d="M-46 -8C-30 -2 4 -2 24 -20C27 -8 16 2 -4 2C-24 3 -40 0 -46 -8Z" fill="#b7cffb"/><path d="M-42 -28C-24 -40 0 -36 8 -24C-4 -14 -24 -14 -38 -20Z" fill="#dfeaff"/><path d="M14 -20C28 -34 20 -52 22 -66C23 -76 32 -80 38 -76" fill="none" stroke="#ffffff" stroke-width="9" stroke-linecap="round"/><path d="M20 -22C32 -36 26 -52 27 -64" fill="none" stroke="#c9d9fb" stroke-width="3" stroke-linecap="round"/><path d="M36 -81C44 -82 48 -76 60 -70C52 -67 42 -68 37 -71Z" fill="#241c60"/><circle cx="46" cy="-74.6" r="2.4" fill="#ffd23f"/><circle cx="37.6" cy="-77" r="1.9" fill="#241c60"/>')
def swans():
    lead = [(1366, 1676), (1388, 1662), (1450, 1657), (1524, 1648), (1604, 1651), (1720, 1641), (1722, 1716), (1640, 1712), (1548, 1720), (1462, 1714), (1392, 1706), (1368, 1690)]; d = sm(lead, True)
    s.path(d, S0, S0, 9); s.raw(f'<path transform="translate(0 5)" d="{d}" fill="#6fa8f0"/>'); cp = s.clip(f'<path transform="translate(0 9)" d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(1350, 1630, 360, 100, s.grad('#0b2f86', '#0f4aa8'))
    B = ((1448, 1690, .74, 0), (1540, 1678, .62, 1), (1632, 1695, .82, 1))
    for x, y, k, f in B: s.raw(f'<use href="#{SWAN}" transform="translate({x} {y+4}) scale({-k if f else k} {-k*.6:.3f})" opacity=".32"/>'); s.ellipse(x - 4, y + 3, 44 * k, 6 * k, '#7fc4f4', opacity=.7)
    s.path('M1412 1702q50 -6 96 0M1560 1671q44 -5 90 0M1500 1706q30 -4 60 0M1650 1707q30 -4 60 0', stroke='#5fb4ee', sw=3); s.raw('</g>')
    for x, y, k, f in B: use(SWAN, x, y, k, flip=f)

@contextlib.contextmanager
def mirrored(y, q=.62, op=.3):
    """draw something that stands on the ice at height y, with its reflection below it"""
    with grab() as g: yield
    i = symbol(g.svg); s.raw(f'<use href="#{i}" transform="translate(0 {f1(y*(1+q))}) scale(1 {-q})" opacity="{op}"/>'); use(i, 0, 0)

# ------------------------------------------------------------------ iceboats: long thin hulls on three steel runners, with tall sails
def iceboat(x, y, k, cols, tilt=-7, flip=False, spray=True):
    a, b, c, hull, helm = cols; g = -1 if not flip else 1
    if spray: s.path(''.join(ball(x + g * dx * k, y + dy * k, q * k) for dx, dy, q in ((150, 14, 17), (176, 6, 13), (128, 22, 13), (200, 15, 10), (222, 6, 6), (110, 24, 9))), S0); s.path(''.join(ball(x + g * dx * k, y + (dy + 7) * k, q * k) for dx, dy, q in ((156, 14, 12), (182, 9, 9), (128, 22, 8))), S3)
    s.ellipse(x, y + 27 * k, 170 * k, 8 * k, '#0f4aa8', opacity=.35)
    with s.at(x, y, k, tilt if not flip else -tilt, flip):
        s.path('M-6 -8Q-34 -34 -62 -36', stroke='#ffb14a', sw=8); s.path('M-84 -30L-46 -27', stroke='#c9d3f7', sw=6)                      # far runner, lifted off the ice
        s.path('M-92 -12C-92 -34 -66 -40 -46 -30L-34 -12Z', '#33297f'); s.path('M-60 -28L-30 -22', stroke='#33297f', sw=8); s.circle(-60, -39, 15, helm); s.path('M-57 -48C-48 -48 -44 -42 -45 -34H-57Z', '#241c60'); s.path('M-73 -44a15 15 0 0 1 12 -9', stroke='#ffffff', sw=3)
        s.path('M-168 -8C-120 -20 40 -24 176 -8C184 -4 184 0 176 2C60 14 -110 14 -168 2Z', hull); s.path('M-168 -2C-60 6 90 6 182 -4C184 0 182 2 176 2C60 14 -110 14 -168 2Z', darken(hull, .32)); s.path('M-154 -8C-100 -13 40 -15 156 -7', stroke='#ffffff', sw=4)
        s.path('M26 -14C20 -110 6 -220 -16 -304M-16 -300L150 -10', stroke='#33297f', sw=3); s.path('M26 -14C20 -110 6 -220 -16 -302', stroke='#33297f', sw=7); d = 'M20 -66C15 -150 4 -226 -17 -298C-58 -232 -112 -138 -132 -62C-84 -52 -30 -54 20 -66Z'; cp = s.clip(f'<path d="{d}"/>')
        s.raw(f'<g clip-path="{cp}">'); s.rect(-150, -310, 190, 270, a); s.path('M-150 -214L40 -202V-130L-150 -138Z', b); s.path('M-150 -138L40 -130V-20H-150Z', c); s.path('M-17 -300C-14 -210 -20 -120 -34 -40H50V-300Z', '#ffffff', opacity=.22); s.path('M-104 -146L16 -158M-122 -96L18 -108M-72 -202L6 -212', stroke='#33297f', sw=2.6, opacity=.4); s.path('M-58 -94L-14 -98L-12 -78L-62 -76Z', '#bff4ff'); s.raw('</g>')
        s.path('M22 -66C-30 -52 -86 -50 -136 -60', stroke='#33297f', sw=6); s.path('M-84 -54L-34 -14', stroke='#ffffff', sw=2.4)
        s.path('M-4 4Q18 22 40 18', stroke='#ffb14a', sw=10); s.path('M10 27L70 24', stroke='#eef5ff', sw=6); s.path('M146 4V16M122 19L174 16', stroke='#eef5ff', sw=6)

# ------------------------------------------------------------------ skaters
def skater(x, y, k, coat, trousers, skin, hat_, flip=False, pose=0):
    with s.at(x, y, k, 0, flip):
        dk = darken(coat, .25)
        if pose == 0: legs_ = 'M-2 -46Q-20 -34 -40 -22M0 -46Q12 -28 4 -6'; bl = 'M-56 -17L-34 -24M-8 0H20'; arms_ = ('M8 -76Q24 -72 34 -84', 'M-4 -78Q-22 -80 -34 -70')
        else: legs_ = 'M-2 -46Q-4 -26 -14 -6M2 -46Q14 -30 22 -8'; bl = 'M-26 0H0M12 -1H38'; arms_ = ('M8 -76Q26 -78 38 -66', 'M-4 -78Q-26 -88 -36 -100')
        s.path(arms_[1], stroke=dk, sw=9); s.path(legs_, stroke=trousers, sw=11); s.path(bl, stroke='#eef5ff', sw=4.4); s.path('M-14 -44C-12 -66 -8 -88 6 -92C18 -88 18 -66 16 -44Q0 -36 -14 -44Z', coat); s.path('M8 -91C18 -88 18 -66 16 -44Q10 -40 4 -40Z', dk); s.path(arms_[0], stroke=coat, sw=9)
        s.circle(*((34, -84) if pose == 0 else (38, -66)), 5.4, '#ffffff'); s.circle(*((-34, -70) if pose == 0 else (-36, -100)), 5.4, '#ffffff'); s.path('M-4 -92Q-24 -98 -40 -86L-37 -78Q-20 -88 0 -84Z', hat_); s.circle(8, -103, 12.5, skin); s.path('M-5.6 -104C-6.6 -123 21 -125 22 -106Q8 -112 -5.6 -104Z', hat_); s.circle(6, -121, 4.8, '#ffffff'); s.path(ball(8, -101, 1.9, 2.3) + ball(16, -101, 1.9, 2.3), NIGHT); s.path('M8 -95q4 3.4 8 0', stroke='#7a1f4a', sw=2)

point(); swans()
for y, a in ((1718, (300, 1690, .74, ('#ff5a6e', '#ffffff', '#ffd23f', '#ff7a3c', '#1fc9b4'))), (1594, (616, 1584, .33, ('#ffd23f', '#1fc9b4', '#ffffff', '#ff5a9d', '#ffffff'), -5, True, False)), (1573, (74, 1566, .24, ('#ffffff', '#7a5cf0', '#ffffff', '#ffd23f', '#ff5a6e'), -5, False, False))):
    with mirrored(y, .5, .26): iceboat(*a)
for a in ((748, 1650, .78, '#ff5a9d', '#33297f', '#8d5a3b', '#ffd23f'), (546, 1734, .92, '#ffb938', '#0f5f86', '#f1c19b', '#7a5cf0', True, 1), (648, 1738, .84, '#1fc9b4', '#4a2a7a', '#c68642', '#ff6a3d')):
    with mirrored(a[1] + 2): skater(*a)

# ------------------------------------------------------------------ bodies drawn along a bent line: points (x, y, half width)
class Tube:
    def __init__(q, pts, m=8):
        q.p = samp(pts, m); q.n = []
        for i in range(len(q.p)):
            a, b = q.p[max(0, i - 1)], q.p[min(len(q.p) - 1, i + 1)]; L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; q.n.append(((b[1] - a[1]) / L, -(b[0] - a[0]) / L))
    def at(q, u, v):
        """u = 0..1 along the line, v = -1 (one edge) .. 1 (other edge)  -> x, y, angle"""
        i = min(len(q.p) - 1, max(0, round_(u * (len(q.p) - 1)))); (x, y, w), (nx, ny) = q.p[i], q.n[i]; return x + nx * w * v, y + ny * w * v, math.degrees(math.atan2(nx, -ny))
    def band(q, a, b, u0=0, u1=1, bow=None):
        n = len(q.p) - 1; i0, i1 = round_(u0 * n), round_(u1 * n); f = bow or (lambda u: 1)
        A = [q.at(i / n, a * f((i - i0) / max(1, i1 - i0)))[:2] for i in range(i0, i1 + 1, 2)]; B = [q.at(i / n, b * f((i - i0) / max(1, i1 - i0)))[:2] for i in range(i0, i1 + 1, 2)]; return sm(A) + 'L' + sm(B[::-1])[1:] + 'Z'
    def spots(q, rows, step, l, h, u0=0, u1=1):
        n = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(q.p, q.p[1:])); d = ''; k = int(n * (u1 - u0) / step)
        for j, v in enumerate(rows):
            for i in range(k):
                u = u0 + (u1 - u0) * (i + (.5 if j % 2 else 0) + .2) / k; x, y, a = q.at(u, v); z = q.p[min(len(q.p) - 1, round_(u * (len(q.p) - 1)))][2] / 60; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); L, H = l * z / 2, h * z / 2
                d += f'M{f1(x-ca*L)} {f1(y-sa*L)}A{f1(L)} {f1(H)} {f1(a)} 1 0 {f1(x+ca*L)} {f1(y+sa*L)}A{f1(L)} {f1(H)} {f1(a)} 1 0 {f1(x-ca*L)} {f1(y-sa*L)}Z'
        return d

# ------------------------------------------------------------------ under the clear ice: water weeds, yellow perch and one very big northern pike
WET = '#14a3b8'
def wet(c, t=.3): return mix(c, WET, min(1, t + .03))
P1, P2, P3, P4, PF, PS = '#c5d64a', '#8fb53a', '#4f8a3c', '#2f6440', '#ff8a45', '#fff4b0'                 # pike: side, back, dark back, deepest, fins, spots
H1, H2 = (690, 2012), (1594, 2066)                                                                   # the fishing hole, and the hole behind the chair
r = random.Random(2)
def weeds():
    for x0, h, q, n in ((640, 60, '#0b7d9c', 5), (840, 74, '#0b7d9c', 5), (1010, 60, '#0b7d9c', 4), (1290, 84, '#0b7d9c', 5), (1660, 130, '#0b7d9c', 6), (1230, 56, '#35b08e', 4), (1616, 88, '#35b08e', 5)):
        d = l = ''
        for i in range(n):
            x = x0 + (i - n / 2) * 17 + r.uniform(-5, 5); H = h * r.uniform(.6, 1.1); b = r.uniform(-16, 16); d += f'M{f1(x)} 2206C{f1(x+b)} {f1(2206-H*.35)} {f1(x-b)} {f1(2206-H*.7)} {f1(x+b*.8)} {f1(2206-H)}'
            for j in range(3, 9): y = 2206 - H * j / 9; g = x + b * .3 * math.sin(j); l += f'M{f1(g)} {f1(y)}q{f1(-9)} -3 -13 -11M{f1(g)} {f1(y)}q9 -3 13 -11'
        s.path(d + l, stroke=q, sw=4.5)
def perch_symbol():
    b, k = wet('#ffd23f', .1), '#2f7d52'
    return symbol(f'<path d="M-50 0L-78 -22C-72 -8 -72 8 -78 22Z" fill="#ff8a3d"/><path d="M-26 -20C-16 -44 12 -44 20 -22Z" fill="#6fae4a"/><path d="M-46 -8C-40 -22 -30 -24 -24 -18Z" fill="#6fae4a"/><path d="M4 18L-6 40L-16 18ZM-24 14L-36 32L-40 10Z" fill="#ff6a3d"/>'
                  f'<path d="M-54 -5C-30 -26 14 -34 46 -12C54 -6 56 0 52 5C24 28 -22 26 -54 6Z" fill="{b}"/><path d="M-54 2C-22 14 18 16 52 5C24 28 -22 26 -54 6Z" fill="#fff0a8"/><path d="M-54 -5C-30 -26 14 -34 46 -12C20 -22 -20 -18 -54 -3Z" fill="#8fbf3f"/>'
                  f'<path d="M-40 -13L-34 8L-30 -17ZM-22 -21L-15 12L-10 -23ZM-2 -26L5 14L10 -26ZM18 -25L22 10L27 -22Z" fill="{k}"/><path d="M30 -14Q22 2 30 16" fill="none" stroke="#c98a2a" stroke-width="3"/><circle cx="39" cy="-6" r="6.4" fill="#ffffff"/><circle cx="40.4" cy="-6" r="3.8" fill="#1d1238"/><path d="M53 4Q46 8 42 6" fill="none" stroke="#a8641f" stroke-width="2.4" stroke-linecap="round"/>')
PERCH = perch_symbol()
PIKE = Tube([(1594, 2072, 40), (1550, 2110, 50), (1446, 2130, 58), (1300, 2134, 61), (1140, 2122, 61), (980, 2108, 57), (820, 2110, 47), (690, 2124, 33), (596, 2129, 21), (545, 2128, 17), (520, 2128, 11), (510, 2128, 3)], 8)
def pike_body():
    q = PIKE
    s.path(sm([(x + 10, y + 40 + w * .35) for x, y, w in q.p[::6]] + [(x + 10, y + 14 - w * .4) for x, y, w in q.p[::-6]], True), '#0c7f98', opacity=.55)
    # tail and fins
    f, fd = '#f59a63', '#d4604f'
    s.path('M556 2112C500 2100 458 2068 424 2052C434 2084 448 2106 450 2126C446 2150 434 2172 420 2198C460 2186 502 2156 556 2144Z', f); s.path('M524 2122L444 2076M516 2126L454 2110M516 2132L454 2144M522 2136L442 2178', stroke=fd, sw=5)
    s.path('M640 2098C650 2060 690 2036 742 2040C748 2062 742 2082 730 2092Z', f); s.path('M664 2088L690 2050M688 2086L712 2048M712 2084L732 2052', stroke=fd, sw=5)
    s.path('M650 2146C658 2172 690 2194 736 2194C744 2178 742 2162 732 2150Z', f); s.path('M676 2156L692 2184M700 2156L716 2186', stroke=fd, sw=5)
    s.path('M1010 2160C1004 2186 980 2202 950 2204H1010C1034 2196 1046 2180 1048 2166Z', f); s.path('M1368 2180C1350 2196 1330 2204 1312 2206H1372C1396 2200 1406 2192 1410 2184Z', f)
    s.path(q.band(-1, 1), wet(P2, .22)); s.path(q.band(.12, 1), wet(P1, .2)); s.path(q.band(.56, 1), wet('#fff3b8', .12)); s.path(q.band(-1, -.62), wet(P3, .2))
    s.path(q.spots((-.5, -.2, .1, .4), 33, 21, 10, .03, .95), wet(PS, .06)); s.path(q.band(-.98, -.86, .06, .7), wet(P1, .25), opacity=.55)
weeds()
for x, y, k, rot, f in ((560, 2050, .72, -8, 0), (470, 2036, .56, 4, 0), (612, 2088, .62, 6, 0), (800, 2068, .5, -4, 1), (1300, 2040, .6, -6, 1), (1262, 2016, .42, 4, 1)): use(PERCH, x, y, k, rot, flip=f, op=.92)
pike_body()

# ------------------------------------------------------------------ what tells us that there is ice above the fish: shine, frozen air, cracks
def sheen():
    """the sky shining on glass: slanting bands of light over everything below the ice"""
    s.path(quad((556, 1962), (640, 1962), (470, 2206), (366, 2206)) + quad((668, 1962), (688, 1962), (522, 2206), (498, 2206)), fade([(0, '#e6fdff', 0), (.4, '#e6fdff', .22), (1, '#e6fdff', .13)], 1962, 2206, True))
    s.path(quad((940, 2120), (1066, 2120), (1012, 2206), (872, 2206)) + quad((1094, 2120), (1120, 2120), (1066, 2206), (1036, 2206)), '#e6fdff', opacity=.17)
def bubbles():
    """air frozen into the ice: stacks of flat white discs, the biggest on top"""
    r = random.Random(9); d = e = ''
    for x, y, n, w in ((606, 2160, 5, 15), (640, 2176, 3, 10), (912, 2166, 4, 14), (1172, 2174, 3, 13), (1200, 2182, 2, 8), (1648, 2136, 5, 14), (1676, 2156, 4, 9), (438, 1996, 3, 12), (748, 2174, 3, 11), (1330, 2010, 2, 9)):
        for i in range(n): q = w * (1 - i * .16); Y = y + i * 9.5; X = x + r.uniform(-1.5, 1.5); d += ball(X, Y, q, q * .32); e += ball(X - q * .16, Y - q * .07, q * .62, q * .15)
    s.path(d, '#bdf3f4', opacity=.7); s.path(e, '#ffffff', opacity=.85)
def crack(pts, w=4.6, deep=22, a0=0, a1=0):
    """a crack in clear ice: a white line that thins out at its ends, and the pale wall of the crack going down below it"""
    n = len(pts) - 1; up, dn = [], []
    for i, (x, y) in enumerate(pts):
        (x0, y0), (x1, y1) = pts[max(0, i - 1)], pts[min(n, i + 1)]; L = math.hypot(x1 - x0, y1 - y0); q = w / 2 * (a0 if i == 0 else a1 if i == n else 1); nx, ny = -(y1 - y0) / L * q, (x1 - x0) / L * q; up.append((x + nx, y + ny)); dn.append((x - nx, y - ny))
    s.path('M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in pts) + 'L' + 'L'.join(f'{f1(x+deep*.55)} {f1(y+deep*(.6+.4*math.sin(i*2.1)))}' for i, (x, y) in reversed(list(enumerate(pts)))) + 'Z', '#d8fbff', opacity=.26); s.path(quad(*up, *dn[::-1]), S0)
sheen(); bubbles()
crack([(396, 1964), (470, 1984), (520, 1974), (612, 2008)], a1=1); crack([(470, 1984), (484, 2020), (472, 2048), (488, 2082)], 3.8, 16, 1); crack([(766, 2024), (870, 2068), (930, 2060), (1010, 2098), (1060, 2150), (1126, 2172)], a0=1); crack([(870, 2068), (856, 2110), (884, 2150), (868, 2210)], 3.8, 16, 1, 1); crack([(1300, 2210), (1330, 2160), (1396, 2150), (1430, 2112), (1494, 2092)], 4, 16, 1, 1)
# the patch of snow that Chip has set the chair on
s.path(sm([(846, 2110), (884, 2084), (960, 2078), (1064, 2086), (1170, 2076), (1258, 2088), (1292, 2112), (1262, 2134), (1190, 2130), (1120, 2146), (1030, 2134), (950, 2144), (880, 2132)], True), S4); s.path(sm([(846, 2104), (884, 2078), (960, 2072), (1064, 2080), (1170, 2070), (1258, 2082), (1292, 2104), (1262, 2124), (1190, 2120), (1120, 2136), (1030, 2124), (950, 2134), (880, 2122)], True), S1)

# ------------------------------------------------------------------ a hole in the ice with its ring of slush
def hole(x, y, rx, ry):
    r = random.Random(int(x)); n = 17; ring = [(x + math.cos(2 * math.pi * i / n) * (rx + r.uniform(12, 27)), y + math.sin(2 * math.pi * i / n) * (ry + r.uniform(6, 14)) + 3) for i in range(n)]
    s.raw(f'<path transform="translate(3 9)" d="{sm(ring, True)}" fill="{S4}"/>'); s.path(sm(ring, True), S0); a = b = ''
    for i in range(12):
        g = r.uniform(0, 6.28); z = r.uniform(5, 11); X, Y = x + math.cos(g) * (rx + r.uniform(14, 40)), y + math.sin(g) * (ry + r.uniform(9, 22)); a += quad((X - z, Y + 1), (X - z * .3, Y - z * .7), (X + z * .7, Y - z * .5), (X + z, Y + z * .3), (X, Y + z * .6)); b += quad((X - z, Y + 1), (X - z * .1, Y), (X + z, Y + z * .3), (X, Y + z * .6))
    s.path(a, S0); s.path(b, S3); s.path(f'M{f1(x-rx-8)} {f1(y+6)}Q{f1(x-rx*.6)} {f1(y+ry+13)} {f1(x)} {f1(y+ry+12)}', stroke=S2, sw=6)
    s.ellipse(x, y, rx, ry, '#7fd9e6'); s.ellipse(x, y + 5, rx - 3, ry - 5, '#0b3f8a'); s.ellipse(x - rx * .1, y + 8, rx * .7, ry * .5, '#1566b4'); s.path(f'M{f1(x-rx*.5)} {f1(y+ry*.35)}q{f1(rx*.3)} 5 {f1(rx*.7)} 0', stroke='#a8ecff', sw=3)

# ------------------------------------------------------------------ the lunch basket with a wheel of Wisconsin cheese (one wedge is missing)
CH, CHL, CHD, WAX = '#ffb938', '#ffdc7a', '#e88a24', '#e0344f'
def basket(x, y, k=1):
    with s.at(x, y, k):
        s.ellipse(4, 2, 104, 15, '#0b5f9a', opacity=.4)
        s.path('M-70 -70C-66 -150 66 -150 70 -70', stroke='#8a4b34', sw=13); s.path('M-70 -74C-66 -150 62 -152 68 -78', stroke='#c97d4a', sw=6)
        # cheese wheel standing in the basket, seen from above with a slice cut out
        s.path('M-62 -84A62 26 0 0 0 62 -84V-52H-62Z', WAX); s.path('M20 -60A62 26 0 0 0 62 -84V-52H20Z', '#b01f45'); s.ellipse(0, -84, 62, 26, CHL); s.path('M0 -84L-59 -92A62 26 0 0 1 -24 -108Z', CHD); s.path('M0 -84L-59 -92V-70L0 -58Z', CH); s.path('M0 -84L-24 -108L-24 -96L0 -66Z', '#d97a1f')
        s.path(ball(-38, -82, 5, 4) + ball(-20, -74, 4, 3.4) + ball(-46, -86, 3, 2.4), CHD); s.path(ball(20, -92, 7, 3) + ball(38, -80, 6, 2.6) + ball(12, -72, 6, 2.6), CH); s.path('M-24 -108A62 26 0 0 1 62 -84', stroke='#fff0b8', sw=3)
        # checked cloth over the rim
        s.path('M-88 -66L88 -66L80 -34L62 -46L44 -26L22 -46L0 -24L-24 -46L-44 -26L-64 -46L-82 -34Z', '#ffffff'); cp = s.clip('<path d="M-88 -66L88 -66L80 -34L62 -46L44 -26L22 -46L0 -24L-24 -46L-44 -26L-64 -46L-82 -34Z"/>')
        s.raw(f'<g clip-path="{cp}">'); s.path(''.join(box(-88 + i * 22, -66, 11, 44) for i in range(9)), '#ff8fa0'); s.path(box(-90, -58, 180, 9) + box(-90, -40, 180, 9), '#ff5a6e', opacity=.62); s.raw('</g>')
        body = 'M-84 -58C-84 -20 -76 0 -66 2H66C76 0 84 -20 84 -58L80 -34L62 -46L44 -26L22 -46L0 -24L-24 -46L-44 -26L-64 -46L-80 -34Z'
        s.path(body, '#c97d4a'); cp = s.clip(f'<path d="{body}"/>'); s.raw(f'<g clip-path="{cp}">'); s.path(''.join(box(-84 + i * 24 + (12 if j % 2 else 0), -48 + j * 11, 12, 9) for j in range(5) for i in range(8)), '#a65f3a'); s.path(''.join(f'M-90 {-38+j*11}H90' for j in range(4)), stroke='#e8a066', sw=2.4); s.path('M40 -60H90V6H50Z', '#5a2d4a', opacity=.34); s.raw('</g>'); s.rect(-70, -3, 140, 7, '#8a4b34', r=3)

# ------------------------------------------------------------------ the pike has come up behind the chair and helped itself
def pike_head(x, y, k=1):
    with s.at(x, y, k):
        cp = s.clip('<path d="M-300 -400H200V2C120 30 -70 34 -120 2V-400Z"/>')
        s.raw(f'<g clip-path="{cp}">')
        q = Tube([(4, 40, 50), (8, -20, 51), (6, -80, 51), (-14, -132, 50), (-60, -166, 48), (-96, -178, 46)], 6)
        s.path(q.band(-1, 1), P2); s.path(q.band(.42, 1), P1); s.path(q.band(-1, -.52), P3); s.path(q.spots((-.68, -.22, .24, .68), 30, 22, 11, .1, .78), PS)
        s.raw('</g>')
        with s.at(-84, -176, 1, 9):
            # lower jaw, pale
            s.path('M44 34C20 52 -40 52 -90 40C-124 34 -160 30 -176 18C-180 10 -172 4 -160 8C-130 16 -100 18 -70 12L30 4Z', '#fff3c0'); s.path('M44 34C20 52 -40 52 -90 40C-124 34 -160 30 -176 18C-150 24 -110 28 -76 28C-30 30 10 26 44 34Z', '#e3c98a')
            # mouth and the stolen wedge of cheese
            s.path('M-60 14C-90 8 -130 -6 -164 8L-162 -14L-66 -20Z', '#a8325a')
            s.path(quad((-214, 5), (-96, -34), (-70, -20), (-74, 24), (-211, 22)), CH); s.path(quad((-214, 5), (-96, -34), (-70, -22), (-92, -14)), CHL); s.path(ball(-124, 6, 10, 7) + ball(-160, 9, 7, 5) + ball(-98, 12, 6, 5) + ball(-186, 10, 4.5, 3.4), CHD); s.path(quad((-212, 21), (-74, 23), (-74, 32), (-211, 28)), WAX)
            # upper jaw like a duck's bill, cheek and gill cover
            s.path('M34 -50C6 -58 -30 -55 -60 -44C-90 -38 -130 -44 -160 -42C-184 -40 -190 -26 -176 -22C-150 -16 -110 -22 -84 -12C-66 -4 -56 8 -40 14C-14 26 20 30 38 40C62 20 66 -26 34 -50Z', P2)
            s.path('M34 -50C6 -58 -30 -55 -60 -44C-90 -38 -130 -44 -160 -42C-172 -41 -180 -34 -182 -30C-150 -34 -110 -32 -80 -32C-40 -34 10 -38 51 -30C48 -38 42 -44 34 -50Z', P3); s.path('M-34 -4C-10 -10 24 0 57 -4C56 12 50 28 38 40C20 30 -10 26 -40 14Z', P1)
            s.path('M-176 -22C-150 -16 -110 -22 -84 -12C-66 -4 -56 8 -40 14C-34 17 -26 16 -22 10', stroke='#5f8a34', sw=4.6); s.path('M34 -50C66 -26 62 20 38 40', stroke=P4, sw=6); s.path('M20 -38C40 -16 40 12 24 30', stroke='#6f9a34', sw=4)
            s.path('M-172 -21l7 11l7 -10M-150 -19l6 9l6 -9M-128 -20l5 7l5 -7', '#ffffff')
            s.path(ball(-14, 6, 6, 4) + ball(4, 14, 6, 4) + ball(6, -12, 6, 4) + ball(-120, -34, 3, 2.4) + ball(-140, -34, 2.6, 2), PS)
            # a very pleased eye, looking at Chip
            s.circle(-46, -34, 19, P3); s.circle(-47, -35, 15.5, '#fff7d6'); s.circle(-53, -34, 8.6, NIGHT); s.circle(-56, -38, 3, '#ffffff'); s.path('M-64 -46C-56 -56 -38 -56 -30 -46L-32 -38C-42 -46 -54 -46 -62 -40Z', P3)
        # wet ring and drops at the hole
        s.path('M-62 8C-40 26 60 26 82 6', stroke='#e8fbff', sw=5); s.path('M-80 2C-50 36 70 36 98 2', stroke='#8fe0f0', sw=3)

hole(*H2, 84, 26); hole(*H1, 64, 20)
basket(1412, 2100, .98)
pike_head(H2[0], H2[1] + 2, .93)

# ------------------------------------------------------------------ an orange metal terrace chair with a round sun-ray back: the only sun in this night
O0, O1, O2, O3, O4 = '#ffb26b', '#ff8a3c', '#f9652c', '#cf3f2e', '#8f2540'
CX, CY, CR = 1062, 1768, 238                                                                       # centre and radius of the chair back
def rays(cx, cy, R, n=22, r0=.40, r1=.86, a0=0, flat=1, w0=.034, w1=.062):
    d = ''
    for i in range(n):
        a = a0 + 2 * math.pi * i / n; P = [(R * r0, -w0), (R * r1, -w1), (R * r1, w1), (R * r0, w0)]; q = [(cx + m * math.cos(a + v), cy + m * math.sin(a + v) * flat) for m, v in P]; m1 = (cx + R * (r1 + .045) * math.cos(a), cy + R * (r1 + .045) * math.sin(a) * flat); m0 = (cx + R * (r0 - .03) * math.cos(a), cy + R * (r0 - .03) * math.sin(a) * flat)
        d += f'M{f1(q[0][0])} {f1(q[0][1])}L{f1(q[1][0])} {f1(q[1][1])}Q{f1(m1[0])} {f1(m1[1])} {f1(q[2][0])} {f1(q[2][1])}L{f1(q[3][0])} {f1(q[3][1])}Q{f1(m0[0])} {f1(m0[1])} {f1(q[0][0])} {f1(q[0][1])}Z'
    return d
def eo(d, fill, extra=''): s.raw(f'<path d="{d}" fill="{fill}" fill-rule="evenodd"{extra}/>')
def chair_back():
    sl = rays(CX, CY, CR, a0=math.pi / 22)
    for q in (-1, 1): s.path(f'M{CX+q*118} {CY+150}L{CX+q*128} {CY+232}', stroke=O4, sw=20); s.path(f'M{CX+q*118-3} {CY+150}L{CX+q*128-3} {CY+232}', stroke=O3, sw=10)
    eo(ball(CX, CY, CR) + sl, O4, ' transform="translate(9 9)"')
    eo(ball(CX, CY, CR) + sl, s.grad('#ffa552', '#ff7d38', '#ee562e', angle=62))
    s.path(f'M{f1(CX+CR*math.cos(-2.9))} {f1(CY+CR*math.sin(-2.9))}A{CR} {CR} 0 0 1 {f1(CX+CR*math.cos(-.5))} {f1(CY+CR*math.sin(-.5))}', stroke=O0, sw=9)
    s.path(f'M{f1(CX+CR*.985*math.cos(-.4))} {f1(CY+CR*.985*math.sin(-.4))}A{CR} {CR} 0 0 1 {f1(CX+CR*.985*math.cos(2.6))} {f1(CY+CR*.985*math.sin(2.6))}', stroke=O3, sw=8)
    s.circle(CX, CY, CR * .93, 'none', stroke=O3, sw=3.4, opacity=.55)
    # fresh snow on the upper rim
    arc = [(CX + (CR - 2) * math.cos(a), CY + (CR - 2) * math.sin(a)) for a in [math.radians(-148 + i * 6.2) for i in range(13)]]; snowcap(arc, 19, 9, S0, S3, 11, 15, True)
def chair_seat():
    SY = 1966
    s.ellipse(CX + 4, 2108, 200, 20, S3)
    # hoop and four splayed legs
    s.path(f'M{CX-172} 2074A172 30 0 0 1 {CX+172} 2074', stroke=O4, sw=13)
    for x0, x1 in ((-92, -122), (92, 122)): s.path(f'M{CX+x0} {SY+10}L{CX+x1} 2092', stroke=O4, sw=15)
    for x0, x1 in ((-138, -182), (138, 182)): s.path(f'M{CX+x0} {SY+8}L{CX+x1} 2112', stroke=O3, sw=19); s.path(f'M{CX+x0-3} {SY+8}L{CX+x1-3} 2110', stroke=O1, sw=9)
    s.path(f'M{CX-172} 2074A172 30 0 0 0 {CX+172} 2074', stroke=O3, sw=15); s.path(f'M{CX-168} 2072A172 30 0 0 0 {CX+120} 2094', stroke=O1, sw=6)
    # round seat
    s.ellipse(CX, SY + 13, 192, 50, O4); eo(ball(CX, SY, 192, 50) + rays(CX, SY, 192, 22, a0=.1, flat=.26), O2); s.path(f'M{CX-190} {SY}A192 50 0 0 1 {CX+60} {SY-47}', stroke=O0, sw=5)

# ------------------------------------------------------------------ Chip, wrapped up warm and watching the wrong hole
KX, KY, KS = CX, 1808, 292; kk = KS / 200; VIO = '#7a5cf0'
def legs():
    for q, b in ((-1, -8), (1, 10)):
        x = KX + q * 66; s.path(f'M{x} 1950Q{x+q*6} 1990 {x+q*4} 2034', stroke=darken(VIO, .2), sw=26)
        with s.at(x + q * 4, 2044, 1, b):
            s.path('M-27 -22C-29 0 -31 22 -33 36H42C42 20 34 10 27 2C25 -8 26 -16 27 -22Z', '#1fc9b4'); s.path('M8 -22H27C26 -16 25 -8 27 2C34 10 42 20 42 36H12C16 14 12 -6 8 -22Z', '#0f9aa0'); s.rect(-37, 34, 82, 12, '#5a3a8c', r=6)
            s.path(sm([(-34, -22), (-28, -36), (-10, -32), (4, -39), (18, -33), (32, -36), (34, -22), (24, -13), (10, -17), (-4, -11), (-18, -17), (-30, -12)], True), '#ffffff'); s.path('M-24 -16Q-10 -10 2 -15T26 -17', stroke='#cfd0f5', sw=4); s.path('M-14 6H14M-15 18H16', stroke='#ffffff', sw=4)
def hat():
    T1, T2, T3 = '#1fc9b4', '#0f9aa0', '#8ff2dd'
    with s.at(KX, KY, kk):
        # flaps with braids
        for q in (-1, 1):
            c = T1 if q < 0 else T2; s.path(f'M{q*92} -84C{q*122} -52 {q*124} -12 {q*110} 12C{q*102} 22 {q*92} 14 {q*88} -4L{q*84} -78Z', c); s.path(f'M{q*96} -70C{q*114} -46 {q*114} -14 {q*106} 4', stroke='#ffd84a', sw=5)
            s.path(f'M{q*107} 14C{q*112} 34 {q*106} 48 {q*110} 66', stroke='#ff6fa8', sw=9); s.path(f'M{q*107} 14C{q*112} 34 {q*106} 48 {q*110} 66', stroke='#ffffff', sw=3.6, dash='1 9'); s.path(f'M{q*110} 62L{q*104} 90H{q*118}Z', '#ffd84a'); s.circle(q * 110, 66, 6.5, '#ff6fa8')
        dome = 'M-101 -84C-112 -204 112 -204 101 -84Q0 -108 -101 -84Z'; s.path(dome, T1); cp = s.clip(f'<path d="{dome}"/>'); s.raw(f'<g clip-path="{cp}">')
        s.path('M30 -190C70 -170 86 -120 70 -80H130V-200Z', T2)
        s.path('M-120 -112Q0 -140 120 -112V-132Q0 -160 -120 -132Z', '#ffffff'); s.path('M-114 -118' + ''.join(f'L{f1(-114+i*12)} {f1((-134 if i % 2 else -118)-13*(1-((-114+i*12)/114)**2))}' for i in range(20)), stroke='#ff5a9d', sw=6)
        s.path('M-120 -146Q0 -174 120 -146', stroke='#ffd84a', sw=7); s.path(''.join(ball(-80 + i * 20, -156 - 11 * (1 - ((-80 + i * 20) / 100) ** 2), 4.4) for i in range(9)), '#ffffff'); s.raw('</g>')
        s.path('M-107 -82Q0 -108 107 -82C112 -92 111 -106 105 -111Q0 -136 -105 -111C-111 -106 -112 -92 -107 -82Z', T3); s.path(''.join(f'M{-94+i*17} {f1(-92-14*(1-((-94+i*17)/107)**2))}v-15' for i in range(12)), stroke=T1, sw=5); s.path('M62 -121Q86 -117 105 -111C111 -106 112 -92 107 -82Q88 -88 66 -92Z', T2, opacity=.45)
        # fluffy pompom
        def puff(cx, cy, r, n): return 'M' + f'{f1(cx+r)} {f1(cy)}' + ''.join(f'A{f1(r*.2)} {f1(r*.2)} 0 0 1 {f1(cx+r*math.cos(2*math.pi*(i+1)/n))} {f1(cy+r*math.sin(2*math.pi*(i+1)/n))}' for i in range(n)) + 'Z'
        s.path(puff(2, -196, 33, 16), '#f0a42e'); s.path(puff(-2, -199, 30, 15), '#ffd84a'); s.path(''.join(f'M{f1(-2+math.cos(a)*q)} {f1(-198+math.sin(a)*q)}q{f1(math.cos(a+.6)*5)} {f1(math.sin(a+.6)*5)} {f1(math.cos(a+.2)*9)} {f1(math.sin(a+.2)*9)}' for a, q in ((.2, 13), (.9, 18), (1.7, 14), (2.5, 19), (.5, 2), (2.1, 4))), stroke='#f7b637', sw=4.4); s.path(''.join(f'M{f1(-4+math.cos(a)*q)} {f1(-201+math.sin(a)*q)}q{f1(math.cos(a+.6)*5)} {f1(math.sin(a+.6)*5)} {f1(math.cos(a+.2)*9)} {f1(math.sin(a+.2)*9)}' for a, q in ((3.5, 14), (4.1, 17), (4.7, 14), (3.9, 3))), stroke='#fff3b8', sw=4.4)
def blanket():
    d = 'M900 1930C940 1914 1010 1922 1062 1922C1120 1922 1184 1914 1224 1930C1240 1962 1246 1990 1250 2012Q1226 2022 1204 2012Q1182 2024 1158 2014Q1134 2026 1108 2016Q1084 2028 1060 2016Q1036 2028 1012 2016Q988 2026 964 2014Q940 2024 918 2012Q894 2022 872 2012C878 1986 886 1958 900 1930Z'
    s.path(''.join(f'M{880+i*15} 2012v22' for i in range(25)), stroke='#ffc83d', sw=5.4)
    s.path(d, '#e8417f'); cp = s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">')
    s.path(''.join(quad((900 + i * 44, 1910), (922 + i * 44, 1910), (918 + i * 47, 2040), (892 + i * 47, 2040)) for i in range(-1, 9)), '#b3226b', opacity=.75); s.path('M860 1946Q1062 1934 1260 1946V1964Q1062 1952 860 1964ZM860 1984Q1062 1974 1260 1984V2002Q1062 1992 860 2002Z', '#b3226b', opacity=.75)
    s.path(''.join(f'M{911+i*44} 1910L{905+i*47} 2040' for i in range(-1, 9)) + 'M860 1955Q1062 1943 1260 1955M860 1993Q1062 1983 1260 1993', stroke='#ffd84a', sw=3.4); s.path('M1150 1900C1190 1940 1196 1990 1180 2040H1270V1900Z', '#5a1450', opacity=.3); s.raw('</g>')
def rod():
    # short ice rod: cork grip, little reel, bright tip; the line drops straight into the hole
    s.path(f'M934 1866C860 1824 760 1760 716 1752C700 1750 692 1756 {H1[0]} 1772', stroke='#ffffff', sw=9); s.path(f'M934 1866C860 1824 760 1760 716 1752', stroke='#ff5a6e', sw=9, dash='26 30', cap='butt')
    s.path('M1012 1912L932 1867', stroke='#8a5a3a', sw=21); s.path('M1010 1908L931 1864', stroke='#e0ac74', sw=13); s.path('M936 1856L926 1875', stroke='#33297f', sw=9)
    s.circle(944, 1902, 24, '#33297f'); s.circle(941, 1898, 17, '#8f7fe8'); s.circle(941, 1898, 6, '#33297f'); s.path('M941 1898L962 1912', stroke='#33297f', sw=6); s.circle(964, 1914, 6.5, '#ffd84a')
    s.path(f'M{H1[0]} 1772V2010', stroke='#ffffff', sw=3.2); s.circle(H1[0], 1772, 4.5, '#ffd84a')
def float_():
    x, y = H1; s.circle(x, y - 6, 15, '#ffffff'); s.path(f'M{x-15} {y-7}A15 15 0 0 1 {x+15} {y-7}Z', '#ff4a5e'); s.path(f'M{x+4} {y-21}A15 15 0 0 1 {x+15} {y-6}H{x+7}Z', '#c42a4a'); s.rect(x - 3, y - 27, 6, 8, '#33297f'); s.path(f'M{x-24} {y+8}Q{x} {y+16} {x+24} {y+8}', stroke='#a8ecff', sw=3.4)
def chip_sits():
    legs(); s.chip(KX, KY, KS, pose='sit', mood='joy', color=VIO, shoes=VIO, shadow=False, arms=False, look=(-6, 5)); hat(); blanket()
    s.arm(KX - .45 * KS, KY + .11 * KS, 874, 1934, 858, 1826, KS, '#a08cff'); s.arm(KX + .46 * KS, KY + .10 * KS, KX + .49 * KS, KY + .47 * KS, 1010, 1910, KS, '#a08cff')
    rod(); s.glove(860, 1823, KS); s.glove(1012, 1912, KS)

chair_back(); chair_seat(); chip_sits(); float_()

# ------------------------------------------------------------------ a lantern beside the hole
def lantern(x, y, k=1):
    with s.at(x, y, k):
        s.ellipse(0, 4, 230, 58, glow([(0, '#fff6c0', 1), (.2, '#ffd965', .85), (.5, '#ffb26a', .42), (1, '#ff9a8a', 0)])); s.circle(0, -54, 120, glow([(0, '#fff0a0', .85), (.35, '#ffd05a', .4), (1, '#ffb05a', 0)]))
        s.path('M-24 -92C-30 -140 30 -140 24 -92', stroke='#33297f', sw=5); s.rect(-31, -8, 62, 13, '#33297f', r=5); s.rect(-31, -8, 62, 4, '#5a4cba', r=2); s.path('M-25 -8L-21 -76H21L25 -8Z', '#ffe27a'); s.path('M8 -76H21L25 -8H12Z', '#ffbe3f')
        s.path('M0 -14C-15 -22 -13 -38 -3 -50C-3 -42 3 -42 4 -52C16 -40 16 -22 0 -14Z', '#ff8a2a'); s.path('M0 -15C-8 -20 -7 -29 0 -37C7 -29 8 -20 0 -15Z', '#fff6d0'); s.path('M-23 -40H23M-11 -76L-13 -8M11 -76L13 -8', stroke='#33297f', sw=4); s.path('M-29 -76H29L20 -92H-20Z', '#33297f'); s.path('M-29 -76H4L0 -92H-20Z', '#5a4cba'); s.rect(-8, -99, 16, 9, '#33297f', r=3)
lantern(800, 2062, 1.0)

# ------------------------------------------------------------------ two plastic flamingos in woolly winter clothes, planted in the snow at the lake shore
def flamingo(x, y, k=1, down=False, hat=('#ffd23f', '#7a5cf0'), scarf=('#1fc9b4', '#fff3dc')):
    P1_, P2_, P3_, P4_ = '#ffa3cb', '#ff5fa2', '#e63a86', '#a81f6e'
    with s.at(x, y, k):
        s.ellipse(8, 2, 74, 12, S3)
        for a, b in ((-16, -20), (20, 18)): s.path(f'M{a} -126L{b} 0', stroke='#4a3a94', sw=8); s.path(f'M{a-1.6} -126L{b-1.6} 0', stroke='#a9a0ee', sw=2.6)
        nk = Tube([(52, -170, 26), (92, -186, 21), (104, -222, 17), (80, -256, 15), (54, -286, 15), (62, -322, 15), (84, -334, 15)] if not down else [(50, -168, 26), (98, -176, 21), (128, -148, 17), (128, -106, 15), (112, -72, 15), (116, -44, 15), (124, -34, 15)], 8)
        s.path(nk.band(-1, 1), P2_); s.path(nk.band(-1, -.3) if not down else nk.band(.3, 1), P3_, opacity=.8); s.path(nk.band(.45, .8, .1, .9) if not down else nk.band(-.8, -.45, .1, .8), P1_)
        # body with moulded feathers
        s.path('M-124 -168C-96 -196 -60 -222 -8 -224C44 -224 84 -200 84 -168C82 -128 44 -108 0 -108C-44 -110 -76 -128 -96 -148C-108 -152 -118 -158 -124 -168Z', P2_); s.path('M-104 -152C-60 -132 20 -128 82 -176C84 -128 44 -108 0 -108C-44 -110 -76 -128 -104 -152Z', P3_)
        s.path('M-108 -174C-70 -206 -18 -214 34 -194C30 -160 -2 -142 -40 -142C-66 -144 -88 -158 -108 -174Z', P3_); s.path('M-108 -174C-70 -206 -18 -214 34 -194C10 -184 -30 -182 -60 -170C-80 -166 -96 -168 -108 -174Z', P1_)
        s.path('M-84 -166C-60 -150 -40 -148 -16 -152M-62 -172C-42 -158 -18 -156 6 -164M-38 -178C-20 -168 0 -168 20 -176', stroke=P4_, sw=5); s.path('M-70 -204C-40 -218 0 -220 34 -208', stroke='#ffd3e6', sw=6)
        # scarf, head, yellow bill with a black tip
        cx, cy, a = (94, -334, 0) if not down else (128, -26, 62)
        if not down: s.path('M34 -300C46 -290 66 -288 82 -296L86 -276C66 -266 44 -268 30 -278Z', scarf[0]); s.path('M36 -280C30 -258 30 -236 20 -214L46 -206C56 -232 54 -254 58 -272Z', scarf[0]); s.path('M33 -258L56 -250M28 -236L52 -228M50 -293L48 -270M68 -293L68 -270', stroke=scarf[1], sw=6); s.path('M22 -214l-3 14M31 -211l-3 14M40 -208l-2 14', stroke=scarf[1], sw=4)
        else: s.path('M102 -134L124 -132C122 -110 116 -92 110 -74L86 -80C94 -98 100 -114 102 -134Z', scarf[0]); s.path('M100 -118L120 -112M93 -98L114 -91', stroke=scarf[1], sw=6); s.path('M88 -80l-4 13M96 -78l-4 13M105 -76l-3 13', stroke=scarf[1], sw=4); s.path('M100 -152C114 -162 138 -160 151 -148L148 -124C134 -134 116 -134 101 -127Z', scarf[0]); s.path('M116 -158L114 -132M134 -157L133 -130', stroke=scarf[1], sw=6)
        with s.at(cx, cy, 1, a):
            s.path('M14 -14C34 -16 54 -4 58 14C54 26 46 32 42 30C40 22 32 14 14 12Z', '#ffd23f'); s.path('M36 -2C50 2 58 8 58 16C54 27 46 32 42 30C41 20 36 14 30 12Z', NIGHT); s.path('M14 0C28 0 40 4 46 12', stroke='#e39a2a', sw=3); s.ellipse(0, 0, 25, 20, P2_); s.path('M-24 6C-10 18 12 18 24 4C24 14 12 20 0 20C-12 20 -22 14 -24 6Z', P3_)
            s.circle(6, -3, 8.6, '#ffffff'); s.circle(8, -2, 5, NIGHT); s.circle(6.4, -4, 1.7, '#ffffff')
            s.path('M-27 -8C-32 -52 24 -56 23 -12C8 -20 -12 -20 -27 -8Z', hat[0]); s.path('M-28 -22C-14 -33 12 -34 23 -25V-34C12 -43 -14 -42 -27 -31Z', hat[1]); s.path('M-30 -4C-14 -18 12 -20 27 -10L26 -21C12 -30 -14 -29 -30 -15Z', hat[1]); s.circle(-4, -51, 10, '#ffffff'); s.path('M0 -42a10 10 0 0 0 5 -13a10 10 0 0 1 -5 13Z', S3)
def bank():
    P = [(-10, 1996), (60, 1984), (150, 1998), (238, 2040), (306, 2088), (362, 2132), (404, 2206)]
    s.path(sm([(x + 8, y + 14) for x, y in P]) + 'V2210H-10Z', S4); s.path(sm(P) + 'H-10Z', s.grad('#ffffff', '#e6f0ff', '#c4d8fd'))
    s.path(sm([(-10, 2096), (90, 2080), (190, 2110), (250, 2152), (284, 2206)]) + 'H-10Z', S2); s.path(sm([(-10, 2152), (70, 2146), (150, 2170), (200, 2206)]) + 'H-10Z', S3)
    s.path('M40 2032q46 -12 92 4q-44 -2 -92 -4ZM184 2064q38 2 66 26q-32 -16 -66 -26ZM300 2134q26 8 40 30q-18 -18 -40 -30Z', S3)
def cattail(x, y, h, lean, k=1):
    tx = x + lean; s.path(f'M{x} {y}Q{x+lean*.2} {y-h*.6} {tx} {y-h}', stroke='#c98a3a', sw=5.4 * k); a = math.degrees(math.atan2(lean * .9, h * .5))
    with s.at(tx, y - h, k, a): s.rect(-8, 6, 16, 58, '#8a4b2a', r=8); s.rect(1, 8, 6, 54, '#5e2c2c', r=3); s.path('M0 6V-20', stroke='#e8b45a', sw=4); s.path('M-9 14C-10 2 -4 -2 0 -2C5 -2 10 3 9 15C4 10 -4 10 -9 14Z', S0)
def reeds(x, y, n, h, seed, cols=('#f0b44a', '#d98a35', '#ffd27a')):
    r = random.Random(seed)
    for i in range(n): X = x + (i - n / 2) * 11; H = h * r.uniform(.55, 1); L = (i - n / 2) * 9 + r.uniform(-16, 16); s.path(f'M{f1(X-4)} {y}Q{f1(X+L*.25)} {f1(y-H*.6)} {f1(X+L)} {f1(y-H)}Q{f1(X+L*.25+7)} {f1(y-H*.5)} {f1(X+5)} {y}Z', cols[i % 3])
for q in ((26, 2010, 236, -10, 1.05), (66, 2006, 178, 22, .95), (6, 2020, 150, 24, .9)): cattail(*q)
reeds(48, 2024, 9, 130, 3); bank(); flamingo(150, 2100, .9); flamingo(258, 2156, .76, True, ('#7a5cf0', '#ffd23f'), ('#ffd23f', '#ff6a3d')); reeds(40, 2206, 8, 92, 5); reeds(214, 2208, 6, 58, 8)

s.save('/home/user/sky-book/art/open-wisconsin.svg')
