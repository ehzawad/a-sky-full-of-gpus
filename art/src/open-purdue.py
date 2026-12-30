import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('purdue')
s = Scene('open-purdue', u.palette, w=1700, h=2200, title=u.name.replace('\n',' ')+' under its GPU sky',
          desc='A cold copper-coloured evening in Indiana: the brick bell tower and old University Hall stand above the brown Wabash River while Chip stirs a kettle of popcorn over a wood fire in a cut cornfield and two sandhill cranes come to look.')

# ------------------------------------------------------------------ sky
SKY = ['#05212e', '#08323f', '#0d4854', '#1f4666', '#5b2c5c', '#a03350', '#c8662e', '#8f4326', '#56291f']
def skyat(y):
    t = max(0, min(.9999, (y + 2) / 2204)) * (len(SKY) - 1); i = int(t); return mix(SKY[i], SKY[i + 1], t - i)
# top edge of everything drawn below: the flying cranes, the bell tower and the afterglow
SKYLINE = [(0, 972), (372, 972), (373, 1040), (800, 1040), (801, 1100), (1232, 1100), (1233, 902), (1372, 902), (1373, 1104), (1700, 1104)]
s.opener(u.rank, u.name, u.counts, skyline=SKYLINE, sky=SKY)     # draws sky, stars, title and legend from the data file

# ------------------------------------------------------------------ helpers
R = random.Random(1869)
P0 = 'opurdue-'                                                    # prefix for every reusable shape
I = lambda v: str(int(round(v)))
def clipd(d, extra=''): return s.clip(f'<path d="{d}"{extra}/>')
def sym(name, fn):
    keep, s.out = s.out, []; fn(); body = ''.join(s.out); s.out = keep; s.defs.append(f'<g id="{P0}{name}">{body}</g>')
def use(name, x, y, k=1, rot=0, flip=False, ky=None):
    t = f'translate({f1(x)} {f1(y)})' + (f'rotate({I(rot)})' if rot else '')
    if k != 1 or flip or ky: t += f'scale({-k if flip else k:.2f} {ky or k:.2f})'
    s.raw(f'<use href="#{P0}{name}" transform="{t}"/>')
def pth(pts): return 'M' + 'L'.join(f'{f1(a)} {f1(b)}' for a, b in pts)
def smooth(pts, close=False):
    """Catmull-Rom curve through points."""
    p = ([pts[-1]] + pts + pts[:2]) if close else ([pts[0]] + pts + [pts[-1]]); d = f'M{f1(p[1][0])} {f1(p[1][1])}'
    for i in range(1, len(p) - 2):
        a, b, c, e = p[i - 1], p[i], p[i + 1], p[i + 2]
        d += f'C{f1(b[0]+(c[0]-a[0])/6)} {f1(b[1]+(c[1]-a[1])/6)} {f1(c[0]-(e[0]-b[0])/6)} {f1(c[1]-(e[1]-b[1])/6)} {f1(c[0])} {f1(c[1])}'
    return d + ('Z' if close else '')
def tube(c, fill):
    """A smooth body through (x, y, width) stations: necks, bills, legs."""
    L_, Q_ = [], []
    for i, (x, y, w) in enumerate(c):
        a, b = c[max(0, i - 1)], c[min(len(c) - 1, i + 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; nx, ny = -(b[1] - a[1]) / l * w / 2, (b[0] - a[0]) / l * w / 2; L_.append((x + nx, y + ny)); Q_.append((x - nx, y - ny))
    s.path(smooth(L_ + Q_[::-1], True), fill)
def blade(x0, y0, x1, y1, x2, y2, w, c, hi=None):
    """A long leaf or plume from x0,y0 through a bend to its tip."""
    a = math.atan2(y2 - y0, x2 - x0); nx, ny = -math.sin(a) * w, math.cos(a) * w
    s.path(f'M{f1(x0)} {f1(y0)}Q{f1(x1-nx)} {f1(y1-ny)} {f1(x2)} {f1(y2)}Q{f1(x1+nx)} {f1(y1+ny)} {f1(x0+nx*.5)} {f1(y0+ny*.5)}Z', c)
    if hi: s.path(f'M{f1(x0)} {f1(y0)}Q{f1(x1)} {f1(y1)} {f1(x2)} {f1(y2)}', stroke=hi, sw=f1(max(1.8, w * .16)))

# colours of the evening
BRICK, BRICKs, BRICKl, BRICKm = '#c04a35', '#843032', '#de6d4b', '#a03f39'
LIME, LIMEs = '#ffeedb', '#d9a8ab'
SLATE, SLATEs, SLATEl = '#2b6474', '#183c4c', '#4d929e'
LIT, DIM = '#ffd873', '#28495c'
SNOW = '#fff6ea'
PLUM = '#3a1f38'

# ------------------------------------------------------------------ afterglow and evening clouds
G0 = 1108
s.rect(-2, G0, 1704, 1500 - G0, s.grad(skyat(G0), '#8a2f55', '#bd3e58', '#e85d5c', '#ff8560', '#ffb06a', '#ffdb95'))
def cloud(x, y, parts, col, lit, dy=9):
    """A long evening cloud: stacked rounded bars, lit from below."""
    for c, d in ((lit, dy), (col, 0)):
        s.raw(f'<g fill="{c}">' + ''.join(f'<rect x="{f1(x+a)}" y="{f1(y+b+d)}" width="{f1(w)}" height="{h}" rx="{f1(h/2)}"/>' for a, b, w, h in parts) + '</g>')
T = (('#55285a', '#a83c5c'), ('#8f3357', '#ee6a5e'), ('#cc4a58', '#ffa166'), ('#f3735c', '#ffd58c'))
cloud(-60, 1182, [(0,0,300,26),(100,-20,190,26),(40,20,400,24),(330,38,180,18)], *T[0])
cloud(930, 1156, [(0,0,330,26),(120,-20,200,26),(220,20,420,26),(470,2,300,24),(620,-18,200,24)], *T[0])
cloud(430, 1244, [(0,0,340,24),(-120,20,330,24),(110,-18,170,22)], *T[1])
cloud(1050, 1254, [(0,0,430,26),(-140,22,300,22),(330,20,380,24),(150,-19,220,24)], *T[1])
cloud(-60, 1276, [(0,0,270,24),(60,-18,130,22)], *T[1])
cloud(90, 1338, [(0,0,460,24),(-150,20,360,20),(200,-17,190,20)], *T[2])
cloud(740, 1330, [(0,0,330,22),(-90,18,280,20),(120,-16,140,20)], *T[2])
cloud(1420, 1340, [(0,0,330,24),(-120,20,260,20)], *T[2])
cloud(300, 1404, [(0,0,390,16),(-220,14,360,14)], *T[3], 6)
cloud(1000, 1404, [(0,0,520,16),(300,14,420,14)], *T[3], 6)

# ------------------------------------------------------------------ a loose line of sandhill cranes, flying right
CB, CW, CD, CF = '#f9e6de', '#d2bac9', '#3a1f45', '#a98aa4'
def flyer(name, near, far, nd, fd_):
    def f():
        s.path(far, CF); s.path(fd_, CD)
        s.path('M-58 10Q-110 17 -148 27M-56 14Q-104 25 -138 38', stroke=CD, sw=4.4); s.path('M-148 27l-16 0M-138 38l-15 3', stroke=CD, sw=5.5)
        tube([(-84, 15, 5), (-62, 11, 20), (-26, 5, 34), (12, -3, 35), (42, -11, 21), (76, -19, 12), (106, -25, 11), (116, -26, 12)], CB)
        s.path('M-70 17Q-20 26 26 9Q50 0 76 -13Q40 -6 10 2Q-30 14 -70 17Z', '#ffb98f')
        s.ellipse(119, -26, 16, 8.6, CB); s.path('M131 -29L163 -23L131 -20Q135 -24 131 -29Z', CD); s.path('M108 -32.5C114 -37 129 -36 135 -26Q126 -30 117 -29.5Q111 -29.5 108 -32.5Z', '#e23a45'); s.circle(122, -25, 2.1, CD)
        s.path(near, CW); s.path(nd, CD)
    sym(name, f)
flyer('fly1', 'M34 -10C34 -52 8 -88 -26 -114L-52 -104L-74 -76C-60 -46 -46 -22 -36 1C-16 9 14 6 34 -10Z', 'M38 -14C46 -48 62 -74 88 -94L94 -76C82 -57 54 -34 18 -11Z',
      'M-26 -114C-48 -130 -76 -142 -114 -152L-98 -138L-122 -136L-100 -124L-122 -118L-98 -110L-114 -101L-91 -96L-102 -84L-84 -82C-72 -52 -56 -24 -40 2L-26 0C-40 -26 -52 -50 -60 -72C-52 -88 -40 -102 -26 -114Z', 'M88 -94C104 -106 122 -113 146 -118L132 -106L144 -101L128 -95L138 -87L120 -84L126 -76L110 -73C92 -54 60 -32 22 -10L16 -14C54 -34 82 -58 92 -74Z')
flyer('fly2', 'M34 -10C22 -40 -6 -60 -42 -72L-66 -66L-86 -44C-66 -27 -50 -13 -36 2C-14 10 14 6 34 -10Z', 'M38 -14C54 -38 76 -54 104 -64L107 -49C92 -35 58 -20 20 -8Z',
      'M-42 -72C-68 -80 -100 -84 -142 -83L-120 -74L-142 -66L-117 -62L-134 -52L-108 -50L-120 -40L-96 -40C-80 -22 -60 -8 -40 4L-28 0C-46 -14 -62 -28 -74 -42C-66 -54 -56 -64 -42 -72Z', 'M104 -64C122 -70 140 -72 166 -73L148 -64L160 -57L142 -53L150 -44L130 -44C108 -28 66 -14 24 -6L18 -11C58 -20 92 -36 106 -48Z')
flyer('fly3', 'M34 -8C30 22 8 46 -24 62L-48 60L-70 38C-56 23 -44 11 -36 -2C-18 -11 16 -14 34 -8Z', 'M40 -14C48 6 62 24 84 38L74 52C52 40 32 22 18 0Z',
      'M-24 62C-48 74 -76 80 -118 81L-98 72L-120 66L-96 60L-112 50L-90 48L-100 38L-80 36C-68 22 -56 10 -44 -2L-30 -2C-42 12 -52 24 -58 36C-50 48 -38 56 -24 62Z', 'M84 38C98 48 114 54 136 58L120 62L132 70L114 70L122 80L102 75L106 85L88 74C62 60 36 36 20 8L30 -2C44 20 58 36 74 48Z')
for x, y, k, v, r_ in ((190,1136,1.05,1,-6),(440,1236,.82,2,-3),(682,1124,.66,3,-7),(966,1202,.52,1,-4),(1130,1150,.43,2,-5),(1442,1214,.36,1,-5),(1566,1160,.32,3,-4),(1650,1218,.28,2,-4)): use(f'fly{v}', x, y, k, r_)

# ------------------------------------------------------------------ windows (origin: bottom centre)
def wsym(name, glass, bar, arched, w=14, h=34):
    def f():
        a = w // 2
        if arched:
            s.path(f'M{-a-5} {-h+a+6}V{-h+a}a{a+5} {a+5} 0 0 1 {w+10} 0V{-h+a+6}h-4V{-h+a}H{-a-1}V{-h+a+6}Z', LIME); s.path(f'M{-a} 0V{-h+a}a{a} {a} 0 0 1 {w} 0V0Z', glass)
        else: s.rect(-a - 4, -h - 5, w + 8, 6, LIME); s.rect(-a, -h, w, h, glass)
        s.path(f'M0 0V{-h+1}M{-a} {-h*.52:.1f}H{a}', stroke=bar, sw=1.8, cap='butt'); s.rect(-a - 4, -1, w + 8, 4, LIME)
    sym(name, f)
wsym('wa1', LIT, '#a8552f', True); wsym('wa0', DIM, '#7fb0b8', True); wsym('wf1', LIT, '#a8552f', False); wsym('wf0', DIM, '#7fb0b8', False)
def win(kind, x, y, seed, k=1, p=.72): use(f'w{kind}{1 if random.Random(f"{seed}{x:.0f}{y:.0f}").random() < p else 0}', x, y, k)

# ------------------------------------------------------------------ the Bell Tower: brick shaft, pale clock stage, open belfry, glass pyramid roof
def tower(x, base, k):
    cx = 6
    def P(a, h): return (a, -h + abs(a - cx) * .15 * h / 740)
    def band(a, b, h0, h1, cl, cr): s.poly([P(a, h0), P(cx, h0), P(cx, h1), P(a, h1)], cl); s.poly([P(cx, h0), P(b, h0), P(b, h1), P(cx, h1)], cr)
    with s.at(x, base, k):
        band(-57, 57, -8, 364, BRICK, BRICKs)
        r = random.Random(5); l = d = ''
        for h in range(8, 360, 9):                                  # courses of brick catch the light
            for _ in range(3): a = r.uniform(-54, -10); q = P(a, h); l += f'M{f1(q[0])} {f1(q[1])}h{I(r.uniform(6,12))}'
            a = r.uniform(10, 46); q = P(a, h); d += f'M{f1(q[0])} {f1(q[1])}h{I(r.uniform(5,9))}'
        s.path(l, stroke=BRICKl, sw=2.4, cap='butt'); s.path(d, stroke=BRICKm, sw=2.4, cap='butt')
        for a, c, c2 in ((-37, BRICKs, BRICKl), (38, '#5c2030', BRICKm)):
            s.poly([P(a - 2, 0), P(a + 2, 0), P(a + 2, 356), P(a - 2, 356)], c); s.poly([P(a + 2, 0), P(a + 3.5, 0), P(a + 3.5, 356), P(a + 2, 356)], c2)
        for h in (118, 241, 364): band(-46, 47, h - 9, h, LIMEs, '#b98591'); band(-63, 63, h, h + 9, LIME, LIMEs); band(-66, 66, h + 7, h + 11, '#ffffff', '#efc9c0')
        band(-62, 62, -8, 12, LIME, LIMEs); band(-60, 60, 12, 16, '#ffffff', '#efc9c0')
        # clock stage
        band(-53, 54, 374, 460, LIME, LIMEs); band(-46, 47, 460, 471, '#ffffff', '#efc9c0')
        for a, c in ((-45, '#e6bfae'), (46, '#b98591')): s.poly([P(a - 1, 380), P(a + 1, 380), P(a + 1, 454), P(a - 1, 454)], c)
        for a, rx, c, c2 in ((-22, 16, '#fffdf2', '#8a4a45'), (30, 12.5, '#ffe9bd', '#6b3040')):
            q = P(a, 426); s.ellipse(q[0], q[1], rx + 3, 20, c2); s.ellipse(q[0], q[1], rx, 17, c); d = ''
            for i in range(12): t = math.pi * i / 6; d += f'M{f1(q[0]+rx*.74*math.cos(t))} {f1(q[1]+17*.74*math.sin(t))}L{f1(q[0]+rx*.94*math.cos(t))} {f1(q[1]+17*.94*math.sin(t))}'
            s.path(d, stroke=PLUM, sw=2, cap='butt'); s.path(f'M{f1(q[0]-rx*.62)} {f1(q[1]-6)}L{f1(q[0])} {f1(q[1])}L{f1(q[0]+rx*.05)} {f1(q[1]+8.5)}', stroke=PLUM, sw=2.8)
        for a, b, c, c2 in ((-37, -7, '#ffffff', '#c79a92'), (17, 43, '#f3cfc2', '#8f5f70')):
            p0, p1 = P(a, 392), P(b, 392); s.poly([p0, p1, (p1[0] + 3, p1[1] + 8), (p0[0] - 3, p0[1] + 8)], c); s.poly([(p0[0] - 3, p0[1] + 8), (p1[0] + 3, p1[1] + 8), (p1[0], p1[1] + 13), (p0[0], p0[1] + 13)], c2)
        # belfry, lit from inside
        s.poly([P(-43, 470), P(cx, 470), P(44, 470), P(44, 586), P(cx, 586), P(-43, 586)], '#ffcf6b'); s.poly([P(cx + 2, 470), P(44, 470), P(44, 586), P(cx + 2, 586)], '#f5a043')
        for a, c in ((-28, '#e09a48'), (-14, '#e09a48'), (22, '#c9712f'), (31, '#c9712f')): s.poly([P(a - 2.5, 470), P(a + 2.5, 470), P(a + 2.5, 586), P(a - 2.5, 586)], c)
        for bx, by, q in ((-20, -521, 1.05), (28, -520, .8)):
            with s.at(bx, by, q): s.path('M0 -16V-6', stroke=PLUM, sw=4); s.path('M-13 21C-9 14 -10 2 -7 -4Q0 -12 7 -4C10 2 9 14 13 21Z', '#5a2c3c'); s.path('M-7 14C-6 8 -6 2 -3 -3', stroke='#c97a4a', sw=2.6); s.rect(-14, 19, 28, 4, '#3a1a2c', r=2); s.circle(0, 25, 3.4, '#3a1a2c')
        band(-51, 52, 523, 531, LIME, LIMEs)
        for a, b, c in ((-46, -36, LIME), (-6, 3, LIME), (9, 17, LIMEs), (37, 47, LIMEs)):
            s.poly([P(a, 470), P(b, 470), P(b, 562), P(a, 562)], c); s.poly([P(a - 2, 470), P(b + 2, 470), P(b + 2, 475), P(a - 2, 475)], lighten(c, .4)); s.poly([P(a - 2, 556), P(b + 2, 556), P(b + 2, 562), P(a - 2, 562)], lighten(c, .4)); s.poly([P(b - 3, 475), P(b, 475), P(b, 556), P(b - 3, 556)], mix(c, '#b06a72', .4))
        for a, b, ax, r_, c in ((-49, cx, -21, 14, LIME), (cx, 50, 27, 10, LIMEs)):
            q = P(ax, 562); p0, p1, p2, p3 = P(a, 562), P(b, 562), P(b, 594), P(a, 594); s.path(f'{pth([p3, p0, (ax - r_, q[1])])}a{r_} {r_*1.15:.1f} 0 0 1 {2*r_} 0{pth([p1, p2]).replace("M", "L")}Z', c)
        band(-49, 50, 588, 592, '#d9b3a8', '#a57585'); band(-57, 58, 592, 602, '#ffffff', '#efc9c0'); band(-63, 64, 602, 610, LIME, LIMEs)
        # glass pyramid, glowing copper
        ap = (4, -697); lf = [P(-63, 610), P(cx, 610), ap]; rt = [P(cx, 610), P(64, 610), ap]
        s.poly(lf, s.grad('#ffd36b', '#ee8a3a', '#c24f33', angle=80)); s.poly(rt, s.grad('#e5803c', '#a83c35', '#7a2735', angle=80)); d = ''
        for a, b in ((-63, cx), (cx, 64)):
            for i in range(1, 5): q = P(a + (b - a) * i / 5, 610); d += f'M{f1(q[0])} {f1(q[1])}L{ap[0]} {ap[1]+4}'
        s.path(d, stroke='#ffe9cf', sw=2, cap='butt'); q0, q1, q2 = lf[0], lf[1], rt[1]; s.path(f'M{f1(q0[0])} {f1(q0[1])}L{ap[0]} {ap[1]}L{f1(q1[0])} {f1(q1[1])}M{ap[0]} {ap[1]}L{f1(q2[0])} {f1(q2[1])}', stroke='#ffffff', sw=3.4)
        s.path('M-5 -676Q2 -692 1.6 -716H6.4Q6 -692 13 -676L4 -668Z', '#fff7ec'); s.path('M4 -668L13 -676Q6 -692 6.4 -716H4Z', LIMEs); s.rect(1, -738, 6, 24, '#fff7ec', r=2); s.rect(-.5, -727, 9, 3.5, LIMEs); s.rect(-.5, -719, 9, 3.5, LIMEs); s.path('M4 -738V-752', stroke='#fff7ec', sw=2.4)

# ------------------------------------------------------------------ University Hall: old red brick, stone trim, slate mansard roofs and one off-centre spire
def cornice(x0, x1, h, n=0, c=LIME, c2=LIMEs, over=7):
    s.rect(x0 - over + 2, -h - 7, x1 - x0 + 2 * over - 4, 7, c2); s.rect(x0 - over, -h - 13, x1 - x0 + 2 * over, 7, c); s.rect(x0 - over, -h - 15, x1 - x0 + 2 * over, 3.4, '#ffffff')
    if n: s.path(''.join(f'M{f1(x0+3+(x1-x0-12)*i/max(1,n-1))} {-h}h6v3q-1 4 -4 6h-2Z' for i in range(n)), c)
def bricks(x0, x1, h0, h1, col, seed, n):
    r = random.Random(seed); s.path(''.join(f'M{I(r.uniform(x0+3,x1-12))} {-h0-7*int(r.uniform(0,(h1-h0)/7))}h{I(r.uniform(5,10))}' for _ in range(n)), stroke=col, sw=2, cap='butt')
def snowcap(x0, x1, y, seed=1, t=5):
    """A thin, uneven line of snow on a ledge or ridge."""
    r = random.Random(f'{seed}{x0:.0f}{y:.0f}'); n = max(3, int((x1 - x0) / 16)); s.path(smooth([(x0 + (x1 - x0) * i / n, y - (t * r.uniform(.55, 1.1) if 0 < i < n else 0)) for i in range(n + 1)]) + 'Z', SNOW)
def dormer(x, y, k=1, lit=True):
    with s.at(x, y, k):
        s.path('M-13 0V-25a13 13 0 0 1 26 0V0Z', LIME); s.path('M4 -37.4a13 13 0 0 1 9 12.4V0H6V-26Z', LIMEs); s.path('M-7 0V-24a7 7 0 0 1 14 0V0Z', LIT if lit else DIM); s.path('M0 0V-31M-7 -14H7', stroke='#a8552f' if lit else '#7fb0b8', sw=1.7, cap='butt'); s.path('M-16 -26a16 16 0 0 1 32 0h-4a12 12 0 0 0 -24 0Z', '#ffffff')
def university_hall(x, base, k):
    with s.at(x, base, k):
        def wall(a, b, h, seed=1):
            s.rect(a, -h, b - a, h, BRICK); bricks(a, b, 26, h - 4, BRICKl, seed, int((b - a) * h / 520)); s.rect(a, -24, b - a, 24, LIME)
            s.path(''.join(f'M{v} -24v12M{v+8} -12v12' for v in range(int(a) + 8, int(b) - 6, 17)) + f'M{a} -12H{b}', stroke='#e2bfae', sw=1.5, cap='butt')
            for hh in (82, 146): s.rect(a, -hh - 3, b - a, 3.4, LIME)
        # end wall in shade
        s.poly([(462, 0), (536, 0), (536, -204), (462, -208)], BRICKs); bricks(464, 536, 26, 196, BRICKm, 7, 26)
        for hh, w in ((24, 24), (85, 3.4), (149, 3.4)): s.rect(462, -hh, 74, w, LIMEs)
        for wx in (482, 516):
            for hh, q in ((32, 'f'), (94, 'f'), (158, 'a')): win(q, wx, -hh, 9, .92, .45)
        cornice(464, 536, 204, 5, LIMEs, '#a57585'); s.poly([(462, -221), (478, -236), (524, -236), (540, -219)], SLATEs)
        # connecting bays
        wall(118, 232, 206, 2); wall(300, 384, 206, 3)
        for wx, seed in ((137, 3), (174, 3), (211, 3), (325, 4), (358, 4)):
            for hh, q in ((32, 'f'), (94, 'a'), (158, 'a')): win(q, wx, -hh, seed)
        cornice(118, 232, 206, 6); cornice(300, 384, 206, 4); s.poly([(112, -221), (122, -274), (236, -274), (236, -221)], SLATE); s.poly([(300, -221), (300, -246), (372, -246), (388, -221)], SLATE)
        s.path(''.join(f'M{v} {-226-12*(i%4)}h9' for i, v in enumerate(range(120, 228, 7))), stroke=SLATEl, sw=2.4, cap='butt'); s.rect(118, -279, 118, 6, LIME); snowcap(118, 236, -278, 3, 7); snowcap(306, 374, -245, 4, 7); dormer(150, -222, .92); dormer(204, -222, .92, False)
        # left and right wings
        wall(0, 60, 202, 4); wall(378, 464, 208, 6)
        for wx, seed, z in ((17, 5, .9), (43, 5, .9), (400, 6, 1), (442, 6, 1)):
            for hh, q in ((32, 'f'), (94, 'f'), (158, 'a')): win(q, wx, -hh, seed, z)
        cornice(0, 60, 202, 4); s.poly([(-4, -217), (12, -238), (62, -238), (62, -217)], SLATE); snowcap(12, 60, -237, 5, 7); cornice(378, 464, 208, 5); s.poly([(374, -223), (394, -243), (478, -243), (466, -223)], SLATE); snowcap(394, 478, -242, 6, 7)
        # centre pavilion with its tall mansard
        wall(226, 308, 214, 8); s.rect(302, -214, 6, 190, BRICKs)
        for wx in (250, 284): win('a', wx, -94, 2)
        s.path('M249 -158V-186a18 18 0 0 1 36 0V-158h-5V-186a13 13 0 0 0 -26 0V-158Z', LIME); s.path('M254 -158V-186a13 13 0 0 1 26 0V-158Z', LIT); s.path('M267 -158V-198M254 -178H280', stroke='#a8552f', sw=2, cap='butt'); s.rect(248, -160, 38, 4, LIME)
        cornice(226, 308, 214, 5); s.path('M221 -229Q237 -262 242 -316H292Q297 -262 313 -229Z', SLATE); s.path('M292 -316Q297 -262 313 -229H288Q280 -262 279 -316Z', SLATEs)
        s.path(''.join(f'M{a} {-b}l4 -4l4 4l-4 4Z' for a, b in ((236, 244), (247, 258), (252, 290), (250, 306), (268, 302), (240, 274))), SLATEl); s.rect(236, -325, 62, 9, LIME); s.rect(233, -329, 68, 5, '#ffffff'); snowcap(234, 300, -328, 2, 8); dormer(265, -231, 1.2)
        # spire tower
        wall(56, 122, 214, 9); s.rect(116, -214, 6, 190, BRICKs); s.path('M76 0V-50a13 13 0 0 1 26 0V0Z', LIME); s.path('M80 0V-50a9 9 0 0 1 18 0V0Z', '#5a2430'); s.rect(84, -44, 10, 22, LIT, r=5)
        for hh in (94, 158): win('a', 89, -hh, 1, 1.05)
        cornice(56, 122, 214, 5); s.rect(62, -278, 54, 52, BRICK); s.rect(110, -278, 6, 52, BRICKs); bricks(62, 110, 228, 270, BRICKl, 11, 10)
        for wx in (81, 97): win('a', wx, -232, 1, .92, 1)
        s.path('M50 -276Q63 -290 68 -314L87.6 -448H90.4L110 -314Q115 -290 128 -276Z', SLATE); s.path('M89.2 -448H90.4L110 -314Q115 -290 128 -276H89.2Z', SLATEs); s.path('M79 -352h8M83 -380h6M77 -332h9M84 -404h5M70 -308h9M77 -318h10', stroke=SLATEl, sw=2.8, cap='butt')
        for dx, c in ((72, LIME), (107, LIMEs)): s.path(f'M{dx-8} -296V-322a8 8 0 0 1 16 0V-296Z', c); s.path(f'M{dx-4.6} -297V-321a4.6 4.6 0 0 1 9.2 0V-297Z', '#6b4a55'); s.path(f'M{dx-4.6} -303h9.2M{dx-4.6} -309h9.2M{dx-4.6} -315h9.2', stroke=c, sw=1.6, cap='butt')
        s.poly([(56, -262), (89, -293), (122, -262)], BRICK); s.circle(89, -272, 5.5, LIME); s.circle(89, -272, 3, '#6b4a55'); s.path('M52 -260L89 -295L126 -260', stroke=LIME, sw=6, cap='butt'); s.path('M52 -263L89 -298L126 -263', stroke='#ffffff', sw=3, cap='butt')
        s.path('M89 -446V-474', stroke='#ffd873', sw=2.6); s.circle(89, -453, 4.4, '#ffd873'); s.circle(89, -464, 2.8, '#ffd873')
        # front steps
        for i in range(5): s.rect(236 - i * 5, -4 - (4 - i) * 5, 62 + i * 10, 5.4, LIME if i % 2 else '#f3d2c2')
        s.path('M247 -22V-62a20 14 0 0 1 40 0V-22Z', LIME); s.path('M251 -22V-60a16 11 0 0 1 32 0V-22Z', '#5a2430'); s.rect(254, -56, 12, 34, LIT); s.rect(268, -56, 12, 34, LIT)

# ------------------------------------------------------------------ Hovde Hall: six stone columns and a red tile roof
def hovde(x, base, k, left=250, right=250):
    TILE, TILEs = '#c9503a', '#97343a'
    with s.at(x, base, k):
        for a, b, seed in ((-left, -80, 21), (80, right, 22)):
            s.rect(a, -150, b - a, 150, BRICK); bricks(a, b, 6, 146, BRICKl, seed, int((b - a) * .26)); s.rect(a, -58, b - a, 5, LIME); s.rect(a, -8, b - a, 8, LIMEs)
            for i in range(int((b - a) / 34)):
                for hh in (14, 66, 110): win('f', (a + 18 + i * 34) if a < 0 else (b - 18 - i * 34), -hh, seed, .82)
            s.rect(a - 3, -158, b - a + 6, 9, LIME); s.rect(a - 6, -161, b - a + 12, 4, '#ffffff'); s.poly([(a - 8, -160), (a + 22, -192), (b, -192), (b, -160)] if a < 0 else [(a, -160), (a, -192), (b - 22, -192), (b + 8, -160)], TILE)
            s.path(''.join(f'M{v} -161L{v+(4 if a<0 else -4)} -190' for v in range(int(a) + 14, int(b) - 8, 9)), stroke=TILEs, sw=2.4, cap='butt'); snowcap(a + 20 if a < 0 else a, b if a < 0 else b - 20, -191, seed, 8)
        s.rect(-80, -162, 160, 140, '#e9bfa0'); s.rect(-80, -162, 160, 22, '#c48d86')
        for wx in (-56, -28, 0, 28, 56):
            for hh in (28, 72, 114): win('f', wx, -hh, 33, .86, .86)
        for wx in (-76, -46, -15, 15, 46, 76): s.rect(wx - 6, -150, 12, 126, LIME); s.rect(wx + 2, -150, 4, 126, LIMEs); s.rect(wx - 8, -156, 16, 8, '#ffffff'); s.rect(wx - 8, -28, 16, 6, '#ffffff')
        s.rect(-88, -176, 176, 20, LIME); s.rect(-88, -161, 176, 5, LIMEs); s.path(''.join(f'M{v} -177v5' for v in range(-84, 86, 7)), stroke=LIMEs, sw=3.4, cap='butt')
        s.poly([(-96, -178), (0, -222), (96, -178)], '#ffffff'); s.poly([(-74, -181), (0, -213), (74, -181)], '#f0cdb9'); s.poly([(0, -222), (96, -178), (78, -178), (0, -214)], LIMEs); s.path('M-8 -220Q-6 -234 0 -238Q6 -234 8 -220Z', LIME)
        for i in range(6): s.rect(-82 - i * 4, -24 + i * 4, 164 + i * 8, 4.4, LIME if i % 2 else '#eec8b6')

# ------------------------------------------------------------------ trees
def leafy(cx, cy, r, n, rnd, col):
    """A clump of leaves with a pointed, uneven edge."""
    st = rnd.uniform(0, 6.28); d = ''
    for i in range(n + 1):
        a = st + 2 * math.pi * i / n; q = r * rnd.uniform(.84, .92); v = (cx + q * math.cos(a), cy + q * math.sin(a))
        if i: m = a - math.pi / n; e = r * rnd.uniform(1.0, 1.12); d += f'Q{I(cx+r*1.02*math.cos(m-.4*math.pi/n))} {I(cy+r*1.02*math.sin(m-.4*math.pi/n))} {I(cx+e*math.cos(m+.3*math.pi/n))} {I(cy+e*math.sin(m+.3*math.pi/n))}L{I(v[0])} {I(v[1])}'
        else: d = f'M{I(v[0])} {I(v[1])}'
    s.path(d + 'Z', col)
def dabs(cx, cy, r, n, rnd, col, z=6):
    d = ''
    for _ in range(n):
        a, q = rnd.uniform(0, 6.28), r * math.sqrt(rnd.random()) * .82; x, y = cx + q * math.cos(a), cy + q * math.sin(a); t_ = rnd.uniform(-.7, .5); k = z * rnd.uniform(.7, 1.3); dx, dy = k * math.cos(t_), k * math.sin(t_); d += f'M{I(x-dx)} {I(y-dy)}q{f1(dx+dy*.8)} {f1(dy-dx*.8)} {f1(2*dx)} {f1(2*dy)}q{f1(-dx-dy*.8)} {f1(-dy+dx*.8)} {f1(-2*dx)} {f1(-2*dy)}Z'
    s.path(d, col)
def crown_tree(name, cols, seed, sx=1, sy=1, trunk=('#5b3038', '#3c1f30')):
    """Round shade tree about 200 tall, foot at 0,0."""
    dk, md, lt, hi = cols
    def f():
        r = random.Random(seed); s.path('M-9 0Q-6 -40 -8 -74L-30 -104L-25 -108L-2 -84L2 -112H8L8 -82L32 -106L36 -101L11 -70Q8 -36 12 0Z', trunk[0]); s.path('M4 0Q4 -40 5 -78L8 -82L32 -106L36 -101L11 -70Q8 -36 12 0Z', trunk[1])
        W = lambda L_: [(x * sx + r.uniform(-5, 5), -100 + (y + 100) * sy + r.uniform(-4, 4), q * r.uniform(.92, 1.1)) for x, y, q in L_]
        bl = W([(-46, -106, 34), (46, -104, 34), (0, -112, 40), (-58, -138, 32), (56, -138, 33), (-30, -158, 36), (30, -160, 36), (0, -178, 32), (0, -140, 40)])
        for x, y, q in bl[:8]: leafy(x + 5, y + 7, q, 10, r, dk)
        for x, y, q in bl[:3] + bl[4:]: leafy(x - 3, y - 2, q * .90, 10, r, md)
        for x, y, q in W([(-62, -142, 24), (-34, -166, 26), (-2, -188, 20), (24, -164, 20), (-14, -132, 24), (42, -124, 17), (-46, -108, 17)]): leafy(x - 3, y - 2, q, 8, r, lt)
        dabs(-24 * sx, -100 - 50 * sy, 60, 20, r, hi, 5); dabs(20 * sx, -100 - 28 * sy, 60, 16, r, dk, 5)
    sym(name, f)
crown_tree('oak', ('#8f3a2a', '#cf6430', '#ee8f41', '#ffc266'), 3, 1.25, .92); crown_tree('gold', ('#b9662a', '#eda037', '#ffc64f', '#fff0a6'), 7, .92, 1.18); crown_tree('rust', ('#7a2536', '#b83a3c', '#dd5e47', '#ff9c6a'), 11, 1.05, 1.0)
def bare(name, col, hi, seed, depth=6, L=46, w=11, spread=.46):
    """A leafless tree about 200 tall, drawn as tapering limbs; hi = the lit (or snowy) upper edge."""
    def f():
        r = random.Random(seed); g = {}; hl = []
        def grow(x, y, a, l, w, k):
            x2, y2 = x + l * math.cos(a), y + l * math.sin(a); bend = r.uniform(-.12, .12) * l; mx, my = (x + x2) / 2 - math.sin(a) * bend, (y + y2) / 2 + math.cos(a) * bend
            g.setdefault(round(max(w, 1.5), 1), []).append(f'M{I(x)} {I(y)}Q{I(mx)} {I(my)} {I(x2)} {I(y2)}')
            if k > depth - 3 and w > 2.4: hl.append((f'M{f1(x-w*.2)} {f1(y-w*.1)}Q{f1(mx-w*.2)} {f1(my-w*.22)} {f1(x2-w*.1)} {f1(y2-w*.2)}', w * .34))
            if k == 0: return
            for q in ((-1, 1) if k < depth or r.random() < .6 else (-1, 0, 1)):
                na = a + q * spread * r.uniform(.6, 1.35) + r.uniform(-.1, .1); na = na * .93 + (-math.pi / 2) * .07; grow(x2, y2, na, l * r.uniform(.68, .86), w * .66, k - 1)
        grow(0, 0, -math.pi / 2 + .03, L, w, depth)
        for w_, ds in sorted(g.items(), reverse=True): s.path(''.join(ds), stroke=col, sw=w_)
        for d, w_ in hl: s.path(d, stroke=hi, sw=f1(w_))
        s.path('M-14 1Q-6 -4 -5 -16H6Q7 -4 15 1Z', col)
    sym(name, f)
bare('bareA', '#4a2540', '#ffd9c9', 5, 5, 50, 11, .5); bare('syc', '#fff0df', '#ffffff', 23, 5, 52, 12, .42)

# ------------------------------------------------------------------ far shore: flat farmland
HZ = 1462
def treeline(y, x0, x1, hmin, hmax, step, col, seed=1, base=30):
    r = random.Random(seed); d = f'M{x0} {y+base}V{f1(y-hmin)}'; x = x0
    while x < x1: w = r.uniform(.7, 1.5) * step; h = r.uniform(hmin, hmax); nx = min(x1, x + w); d += f'Q{I((x+nx)/2)} {I(y-h*1.5)} {I(nx)} {I(y-r.uniform(hmin*.6,hmin))}'; x = nx
    s.path(d + f'V{y+base}Z', col)
treeline(HZ, -4, 1704, 5, 17, 34, '#c05058', 3)
FARs, FARl = '#b84f58', '#e07f70'
def silo(x, y, w, h, c, cs, cap):
    s.rect(x - w / 2, y - h, w, h, c); s.rect(x + w * .12, y - h, w * .38, h, cs); s.path(f'M{f1(x-w/2)} {f1(y-h)}a{f1(w/2)} {f1(w*.42)} 0 0 1 {w} 0Z', cap); s.path(''.join(f'M{f1(x-w/2)} {f1(y-h*q)}h{w}' for q in (.2, .4, .6, .8)), stroke=cs, sw=2, cap='butt')
for x in (420, 434, 448): silo(x, HZ + 5, 13, 40, FARl, FARs, '#f39c80')
s.path('M458 1467V1406h13V1467Z', FARl); s.path('M465 1406l24 30v31h-18Z', FARs); s.path('M426 1420L462 1404', stroke=FARs, sw=3)
s.path('M594 1466V1422M608 1466V1422M588 1466L601 1422L614 1466', stroke='#a8445a', sw=2.8); s.path('M585 1408a16 16 0 0 1 32 0q0 13 -16 15q-16 -2 -16 -15Z', '#f39c80'); s.path('M604 1392.3a16 16 0 0 1 13 15.7q0 13 -14 15Z', FARs)
for x, w in ((512, 26), (650, 28)): s.path(f'M{x} 1466v-12l{w/2} -11l{w/2} 11v12Z', '#a83c50'); s.path(f'M{x-3} 1455l{w/2+3} -13l{w/2+3} 13', stroke=SNOW, sw=3)
s.rect(-2, HZ + 2, 1704, 46, s.grad('#d9685a', '#9c3f4d'))
for x, y, w, c in ((-10, 1470, 260, '#ffb27a'), (320, 1474, 330, '#ee8a5f'), (110, 1481, 240, '#ffd3a6'), (430, 1486, 260, '#ffb27a')): s.path(f'M{x} {y}h{w}l24 5h{-w-30}Z', c)

# ------------------------------------------------------------------ the brown Wabash, bright where it meets the glow
s.rect(-2, 1494, 1704, 300, s.grad('#ffb466', '#f08a4c', '#c9602f', '#9a4229', '#7c3329', angle=4))
def ripples(x0, x1, y0, y1, n, col, seed, wmin=30, wmax=130, h=5):
    r = random.Random(seed); d = ''
    for _ in range(n): y = y0 + (y1 - y0) * r.random() ** .85; w = r.uniform(wmin, wmax) * (.45 + .75 * (y - y0) / (y1 - y0)); x = r.uniform(x0, x1); hh = h * (.6 + .7 * (y - y0) / (y1 - y0)); d += f'M{I(x)} {I(y)}q{I(w/2)} {f1(-hh)} {I(w)} 0q{I(-w/2)} {f1(hh*.7)} {I(-w)} 0Z'
    s.path(d, col)
def mirror(x, y, w, n, col, seed):
    """A reflection: a stack of flat dashes that narrows downwards."""
    r = random.Random(seed); d = ''
    for j in range(n): ww = w * (1 - j * .75 / n) * r.uniform(.75, 1.05); xx = x + r.uniform(-.06, .06) * w - ww / 2; d += f'M{I(xx)} {I(y+j*10)}q{I(ww/2)} -5 {I(ww)} 0q{I(-ww/2)} 5 {I(-ww)} 0Z'
    s.path(d, col)
s.path(smooth([(560, 1600), (700, 1652), (840, 1676), (980, 1692), (1120, 1700), (1260, 1708), (1400, 1706), (1540, 1712), (1720, 1706)]) + 'V1640H560Z', '#5e2730')
ripples(-60, 600, 1500, 1780, 50, '#ffd08a', 2); ripples(300, 1650, 1612, 1780, 44, '#e58848', 3); ripples(760, 1250, 1690, 1768, 22, '#ffc873', 8, 20, 70, 4)
for x, y, w, n, c in ((708, 1668, 84, 6, '#8a3a2a'), (908, 1694, 104, 6, '#c2433e'), (1244, 1712, 74, 5, '#c2433e'), (1392, 1712, 66, 5, '#f0a744'), (1668, 1714, 96, 5, '#e07f3c'), (1304, 1710, 96, 6, '#ffdcb4'), (1562, 1714, 120, 5, '#f7c6a0')): mirror(x, y, w, n, c, x)
ripples(1380, 1660, 1692, 1764, 12, '#ffc873', 10, 20, 70, 4)

# ------------------------------------------------------------------ the point of land: farm on the left, campus on the right
LAND = [(1710, 1500), (900, 1504), (620, 1507), (420, 1514), (270, 1524), (178, 1536), (150, 1551), (196, 1566), (330, 1582), (490, 1597), (640, 1617), (800, 1640), (980, 1657), (1240, 1668), (1480, 1672), (1710, 1671)]
def land(dy, col): s.path(smooth([(x + (12 if dy and i in (4, 5) else 0), y + (dy if i > 5 else (7 if dy and i > 2 else 0))) for i, (x, y) in enumerate(LAND)]) + 'Z', col)
land(26, '#4f2230'); land(17, '#7a3a33'); land(7, '#b7643f'); land(0, s.grad('#2f8780', '#236d70', angle=90))
s.raw(f'<g clip-path="{clipd(smooth(LAND)+"Z")}">')
for pts, c in (([(120,1490),(700,1490),(760,1524),(140,1540)], '#f0b457'), ([(120,1534),(760,1520),(800,1538),(120,1551)], '#ffe6cd'), ([(120,1547),(800,1534),(850,1556),(140,1568)], '#d98c3c'), ([(120,1563),(850,1552),(900,1576),(300,1588)], '#3f9c90'), ([(220,1579),(900,1573),(960,1602),(420,1602)], '#ffe6cd'), ([(400,1598),(950,1598),(1000,1623),(600,1623)], '#c4702f')): s.poly(pts, c)
for x, y, w, h in ((800,1604,130,9),(980,1622,170,10),(1190,1640,150,9),(1400,1622,120,9),(1610,1640,140,10),(900,1642,120,7),(1500,1654,150,7),(1330,1604,70,6)): s.path(f'M{x} {y}q{w*.2:.0f} {-h} {w*.5:.0f} {-h*.7:.0f}q{w*.35:.0f} {h*.1:.0f} {w*.5:.0f} {h*.7:.0f}q{-w*.2:.0f} {h*.8:.0f} {-w*.55:.0f} {h*.6:.0f}q{-w*.3:.0f} {h*.1:.0f} {-w*.45:.0f} {-h*.6:.0f}Z', '#d9f0e6')
def walk(pts, w0, w1, c='#efb796', e='#fff0df'):
    n = len(pts); L_ = [(x, y - (w0 + (w1 - w0) * i / (n - 1)) / 2) for i, (x, y) in enumerate(pts)]; Q_ = [(x, y + (w0 + (w1 - w0) * i / (n - 1)) / 2) for i, (x, y) in enumerate(pts)]; s.path(smooth(L_) + smooth(Q_[::-1]).replace('M', 'L') + 'Z', c, e, 3)
walk([(955, 1587), (1090, 1609), (1230, 1624), (1420, 1640), (1710, 1662)], 9, 20); walk([(1602, 1588), (1440, 1613), (1300, 1630), (1130, 1646), (960, 1656)], 10, 20)
s.raw('</g>')
# red barn and silo on the point
silo(262, 1556, 24, 88, '#ffe0c4', '#d99a86', '#5fa7a3')
s.poly([(318, 1562), (318, 1514), (330, 1488), (408, 1484), (420, 1510), (420, 1556)], '#8e2a35'); s.poly([(306, 1480), (386, 1476), (408, 1484), (420, 1510), (334, 1516), (324, 1496)], '#fff1e2'); s.poly([(324, 1496), (408, 1489), (420, 1510), (334, 1516)], '#ffd9c4')
s.poly([(280, 1564), (280, 1516), (289, 1496), (306, 1482), (323, 1496), (332, 1516), (332, 1564)], '#d8453f'); s.path('M278 1518L288 1496L306 1480L324 1496L334 1518', stroke='#ffffff', sw=4); s.rect(294, 1532, 25, 32, '#a52f38'); s.path('M294 1532h25v32h-25ZM294 1532l25 32M319 1532l-25 32', stroke='#ffffff', sw=2.6); s.rect(301, 1504, 10, 12, '#ffd873'); s.path('M352 1560V1524M372 1559V1523M392 1558V1522', stroke='#6f1f30', sw=3)

# ------------------------------------------------------------------ campus
def hedge(x0, x1, y, seed):
    r = random.Random(seed); x = x0
    while x < x1: w = r.uniform(24, 36); h = r.uniform(13, 18); s.path(f'M{I(x)} {y}q{I(-w*.06)} {I(-h)} {I(w*.5)} {I(-h)}q{I(w*.56)} 0 {I(w*.5)} {I(h)}Z', '#1b5a5e'); s.path(f'M{I(x+w*.1)} {I(y-h*.62)}q{I(w*.12)} {I(-h*.5)} {I(w*.42)} {I(-h*.46)}q{I(w*.3)} 0 {I(w*.36)} {I(h*.46)}q{I(-w*.2)} {I(-h*.22)} {I(-w*.38)} {I(-h*.1)}q{I(-w*.2)} {I(h*.16)} {I(-w*.4)} {I(h*.1)}Z', SNOW); x += w * .92
university_hall(735, 1594, .93); hedge(744, 798, 1597, 1); hedge(846, 930, 1597, 2); hedge(1036, 1206, 1597, 3)
hovde(1562, 1594, 1.0, 190, 190); hedge(1376, 1452, 1597, 4)
use('gold', 1392, 1606, .58); tower(1300, 1606, .925)
def lamp(x, y, k):
    with s.at(x, y, k): s.circle(0, -52, 24, '#ffe79a', opacity=.30); s.rect(-1.8, -42, 3.6, 42, '#241b38'); s.rect(-5, -4, 10, 4, '#241b38', r=1); s.path('M-6 -43L-7.5 -59H7.5L6 -43Z', '#fff0a8'); s.path('M-9 -58L0 -67L9 -58Z', '#241b38'); s.rect(-6.5, -44, 13, 3.4, '#241b38')
def person(x, y, k, coat, legs, skin, hat, bag=None, flip=False):
    """A tiny walker about 38 tall."""
    with s.at(x, y, k, 0, flip):
        s.ellipse(1, 0, 11, 2.4, '#123f46', opacity=.6); s.path('M-1 -14L-6 -1M1 -14L6 -1', stroke=legs, sw=4.6); s.path('M-7 -12L-5.5 -25Q0 -29 5.5 -25L7 -12Z', coat)
        if bag: s.rect(-10, -25, 6, 11, bag, r=2.5)
        s.path('M3 -23L9 -15', stroke=darken(coat, .2), sw=3.6); s.circle(.5, -30, 5, skin); s.path('M-5 -30.5a5.5 5.5 0 0 1 11 0Z', hat); s.circle(.5, -36, 1.8, hat)
for x, y, k in ((1012, 1626, .9), (1392, 1656, 1.0), (1622, 1648, .95)): lamp(x, y, k)
use('oak', 700, 1606, .74); use('rust', 1244, 1610, .56); use('oak', 1688, 1610, .82)
use('bareA', 1132, 1640, .56); use('rust', 908, 1652, .62); use('syc', 1662, 1668, .78)
for a in ((1052, 1621, .92, '#ffcf4a', '#3a2a58', '#8d5a3b', '#e8486b', '#17a3a3'), (1078, 1624, .92, '#e8486b', '#25405c', '#f1c19b', '#fff0df'), (1210, 1648, 1.0, '#fff0df', '#5a2c44', '#c68642', '#17a3a3', '#e2703a', True), (1346, 1640, .96, '#7a4fc0', '#2a2348', '#5c3a26', '#ffcf4a', '#e8486b', True), (1442, 1636, .98, '#ff8a4a', '#2a4a5c', '#e0a47c', '#3a1f38', '#ffd34f')): person(*a)
# thickets along the wooded bank
def shrub(name, cols, seed):
    def f():
        r = random.Random(seed); dk, md, hi = cols
        for x, y, q in ((-26, -10, 15), (0, -15, 20), (26, -11, 16)): leafy(x + 2, y + 2, q, 8, r, dk)
        for x, y, q in ((-28, -13, 11), (-3, -20, 15), (24, -15, 12)): leafy(x, y, q, 8, r, md)
        dabs(-6, -19, 22, 12, r, hi, 3.6); s.path('M-38 1Q-20 -7 0 -3Q22 -8 40 1Q20 7 0 5Q-20 7 -38 1Z', '#e9f4ea')
    sym(name, f)
shrub('sh1', ('#7a2536', '#c2433e', '#ff9c6a'), 5); shrub('sh2', ('#4c2246', '#8a3558', '#d9688a'), 6); shrub('sh3', ('#1b4f55', '#2f8076', '#7cc4a8'), 9)
for x, c, z in ((742, 3, .8), (706, 1, 1.0), (812, 2, .95), (846, 3, .7), (980, 1, .8), (1016, 2, .7), (1206, 3, .8), (1240, 1, .75), (1276, 2, .7), (1700, 1, 1.0), (1612, 2, .72)):
    i = max(j for j in range(7, 15) if LAND[j][0] <= x); (x0, y0), (x1, y1) = LAND[i], LAND[i + 1]; use(f'sh{c}', x, y0 + (y1 - y0) * (x - x0) / (x1 - x0) + 5, z)

# ================================================================== FOREGROUND: the cut cornfield on the near bank
def popsym(name, seed):
    def f():
        r = random.Random(seed); lob = [(r.uniform(-3, 3), r.uniform(-3, 3), 9)]
        for i in range(5): a = 6.283 * i / 5 + r.uniform(-.35, .35); lob.append((10 * math.cos(a), 9 * math.sin(a), r.uniform(6.4, 9)))
        for c, d in (('#e59a45', 2.6), ('#fff3d2', 0)): s.raw(f'<g fill="{c}">' + ''.join(f'<circle cx="{f1(x+d*.6)}" cy="{f1(y+d)}" r="{f1(q)}"/>' for x, y, q in lob) + '</g>')
        s.path(''.join(f'M{f1(x-q*.55)} {f1(y+q*.35)}q{f1(q*.6)} {f1(q*.5)} {f1(q*1.05)} {f1(-q*.25)}' for x, y, q in lob[1:]), stroke='#f6c778', sw=2.2); s.ellipse(r.uniform(-3, 3), r.uniform(-1, 4), 3.4, 2.4, '#c96f2b')
        s.path(''.join(f'M{f1(x-q*.5)} {f1(y-q*.35)}q{f1(q*.2)} {f1(-q*.35)} {f1(q*.6)} {f1(-q*.3)}' for x, y, q in lob[1:4]), stroke='#ffffff', sw=2.4)
    sym(name, f)
popsym('p1', 1); popsym('p2', 4); popsym('p3', 9)
def pop(x, y, k=1, r=R): use('p' + str(r.randint(1, 3)), x, y, k, r.randint(0, 359))

FX, FY = 935, 2108                                                  # the fire
VX, VY = 650, 1462                                                  # rows run to the horizon
ROW = 172
fd = smooth([(-10, 1775), (170, 1764), (400, 1758), (640, 1766), (900, 1760), (1180, 1750), (1450, 1745), (1710, 1738)]) + 'V2210H-10Z'
def glow(name, *stops):
    """Colours that are warm at the fire and cool with distance."""
    s.defs.append(f'<radialGradient id="{P0}{name}" gradientUnits="userSpaceOnUse" cx="{FX}" cy="{FY}" r="1000" gradientTransform="translate(0 {FY*.42:.0f}) scale(1 .58)">' + ''.join(f'<stop offset="{o}%" stop-color="{c}"/>' for o, c in stops) + '</radialGradient>'); return f'url(#{P0}{name})'
SN = glow('snow', (0, '#fff0c4'), (26, '#ffdcb2'), (48, '#f0aa99'), (74, '#c98094'), (100, '#9c6189')); SO = glow('soil', (0, '#c9672f'), (28, '#a24a30'), (56, '#6f2f33'), (100, '#45213a')); MI = glow('mid', (0, '#ffc878'), (28, '#f2a070'), (54, '#bd6a70'), (100, '#754374'))
s.path(fd, '#6b2f33')
with s.at(0, 7): s.path(fd, '#fff3e0')
with s.at(0, 11): s.path(fd, SN)
s.raw(f'<g clip-path="{clipd(fd, " transform=" + chr(34) + "translate(0 11)" + chr(34))}">')
def rowband(half, wob, fill, dx=0, n=17, seed=0):
    q = random.Random(seed); D = ''
    for k in range(-13, 18):
        a, b = [], []
        for i in range(n):
            f = i / (n - 1); y = 1735 + 480 * f ** 1.3; z = (y - VY) / (2210 - VY); cx = VX + (k * ROW + 40 + dx) * z
            a.append((cx - (half + q.uniform(-wob, wob)) * z, y)); b.append((cx + (half + q.uniform(-wob, wob)) * z, y + q.uniform(-3, 3)))
        vis = [i for i in range(n) if b[i][0] > -20 and a[i][0] < 1720]
        if vis: lo, hi = max(0, vis[0] - 1), vis[-1] + 2; a, b = a[lo:hi], b[lo:hi]; D += 'M' + 'L'.join(f'{I(x)} {I(y)}' for x, y in a + b[::-1]) + 'Z'
    s.path(D, fill)
rowband(58, 9, MI, 8, seed=1); rowband(42, 8, SO, 0, seed=2)
rr = random.Random(77); d = d2 = ''
for _ in range(230):                                                  # crumbs of soil and snow
    y = 1760 + 440 * rr.random(); z = (y - VY) / 748; x = VX + (rr.randint(-13, 17) * ROW + 40 + rr.uniform(-34, 34)) * z; w = rr.uniform(8, 24) * z
    if not -20 < x < 1710: continue
    p = f'M{I(x)} {I(y)}q{f1(w/2)} {f1(-5*z)} {f1(w)} 0q{f1(-w/2)} {f1(4*z)} {f1(-w)} 0Z'
    if rr.random() < .6: d += p
    else: d2 += p
s.path(d, '#ffdcc0'); s.path(d2, '#c9683c'); s.raw('</g>')

# clumps of short cut corn stalks, foot at 0,0
def clump(name, stalks, leaves):
    def f():
        s.path('M-30 2Q-16 -7 2 -5Q22 -8 34 1Q18 8 0 7Q-20 8 -30 2Z', '#ffe9d2')
        for x0, y0, x1, y1, x2, y2, c in leaves[:len(leaves) // 2]: s.path(f'M{x0} {y0}Q{x1} {y1} {x2} {y2}Q{x1+3} {y1+8} {x0+3} {y0+7}Z', c)
        for x, h, lean, w, snow in stalks:
            tx = x + lean; s.path(f'M{x-w} 1L{f1(tx-w*.8)} {-h}L{f1(tx+w*.8)} {-h-6}L{x+w} 2Z', '#efb14e'); s.path(f'M{f1(x+w*.15)} 2L{f1(tx+w*.15)} {-h-3.5}L{f1(tx+w*.8)} {-h-6}L{x+w} 2Z', '#b9692c'); s.path(f'M{f1(x-w+lean*.45)} {f1(-h*.45)}L{f1(x+w+lean*.45)} {f1(-h*.45-2)}', stroke='#8f4a26', sw=2.4, cap='butt')
            s.path(f'M{f1(tx-w*.8)} {-h}L{f1(tx+w*.8)} {-h-6}L{f1(tx+w*.7)} {-h-2}L{f1(tx-w*.6)} {-h+3}Z', '#ffe7a8')
            if snow: s.path(f'M{f1(tx-w)} {-h+1}Q{f1(tx-w*.4)} {-h-7} {f1(tx+w*1.1)} {-h-7}Q{f1(tx+w*.6)} {-h-1} {f1(tx-w)} {-h+1}Z', '#fffaf0')
        for x0, y0, x1, y1, x2, y2, c in leaves[len(leaves) // 2:]: s.path(f'M{x0} {y0}Q{x1} {y1} {x2} {y2}Q{x1+3} {y1+8} {x0+3} {y0+7}Z', c)
    sym(name, f)
clump('st1', [(-10, 34, -3, 5, 1), (4, 46, 4, 5.5, 0), (17, 27, 5, 4.6, 1)], [(-10, -10, -26, -26, -40, -5, '#d98f3a'), (14, -8, 30, -24, 46, -3, '#ffd27c'), (2, -6, -10, -2, -30, 6, '#ffd27c')])
clump('st2', [(-6, 44, 3, 5.4, 1), (10, 30, -2, 5, 0)], [(-4, -22, -20, -36, -30, -12, '#ffd27c'), (8, -8, 22, -22, 40, 2, '#d98f3a'), (-6, -4, -20, -8, -36, 4, '#c97a30')])
clump('st3', [(-13, 26, -5, 4.8, 0), (0, 38, 1, 5.4, 1), (12, 48, 6, 5.2, 1)], [(12, -28, 26, -40, 36, -18, '#d98f3a'), (-12, -8, -28, -20, -42, 0, '#ffd27c'), (6, -5, 18, -6, 34, 5, '#c97a30')])
clump('st4', [(0, 30, 6, 5.4, 1), (-12, 20, -4, 4.6, 1)], [(2, -12, 18, -26, 34, -4, '#ffd27c'), (-10, -6, -24, -14, -38, 3, '#d98f3a')])
def stubble(y0, y1, keep=lambda x, y: True, seed=5, k0=1.0):
    q = random.Random(seed); L_ = []
    for k in range(-13, 18):
        y = 1766 + q.uniform(0, 14)
        while y < 2235:
            z = (y - VY) / 748; x = VX + (k * ROW + 40 + q.uniform(-9, 9)) * z
            if y0 <= y < y1 and -40 < x < 1740 and keep(x, y): L_.append((y, x, z, q.randint(1, 4), q.random() < .5))
            y += 46 * z * q.uniform(.75, 1.25)
    for y, x, z, v, fl in sorted(L_): use(f'st{v}', x, y, z * k0, 0, fl)
stubble(1760, 2092, lambda x, y: not (380 < x < 720 and y > 1990) and not (690 < x < 1190 and y > 1900) and not (x < 170 and y > 1850))
for rx, ry, c, o in ((430, 78, '#ffd98c', .50), (330, 58, '#ffc45e', .60), (240, 42, '#ff9d3f', .75)): s.ellipse(FX, FY + 16, rx, ry, c, opacity=o)      # firelight on the snow

# ------------------------------------------------------------------ corn shock on the left edge
def shock(x, base, k, seed=2):
    q = random.Random(seed)
    with s.at(x, base, k):
        s.ellipse(30, 4, 200, 28, '#7a3440', opacity=.55)
        def stem(b, tp, h, c, c2, w=11):
            mx = (b + tp) * .165; y0 = q.uniform(-6, 12); s.path(f'M{I(b-w/2)} {I(y0)}Q{I(mx-w/2+b*.25)} -209 {I(mx-w/2)} -380Q{I(tp*.45-w/2)} {I(-h*.8)} {I(tp-w*.3)} {I(-h)}H{I(tp+w*.3)}Q{I(tp*.45+w/2)} {I(-h*.8)} {I(mx+w/2)} -380Q{I(mx+w/2+b*.25)} -209 {I(b+w/2)} {I(y0+4)}Z', c)
            s.path(f'M{I(b+w*.1)} {I(y0)}Q{I(mx+w*.1+b*.25)} -209 {I(mx+w*.1)} -380Q{I(tp*.45+w*.1)} {I(-h*.8)} {I(tp)} {I(-h)}', stroke=c2, sw=3)
        def tassel(tx, h, c): s.path(''.join(f'M{I(tx)} {I(-h+4)}Q{I(tx+30*math.sin(a))} {I(-h-26)} {I(tx+62*math.sin(a))} {I(-h-52*math.cos(a))}' for a in (-.55, -.28, 0, .3, .58)), stroke=c, sw=4)
        for i, (tp, h) in enumerate([(-170,560),(-130,610),(-95,640),(-60,668),(-20,676),(22,684),(62,664),(100,640),(136,606),(172,556)]): tassel(tp, h, '#a85a2c' if i % 2 else '#c98132'); stem(tp, tp, h, '#8f4d28', '#6e3524')
        for i in range(12): tp = q.uniform(-160, 160); h = 560 + q.uniform(-40, 90) - abs(tp) * .3; stem(q.uniform(-150, 150), tp, h, '#c47a30', '#94502a')
        for i in range(12): sg = -1 if i % 2 else 1; y0 = -q.uniform(420, 600); x0 = sg * q.uniform(10, 90); L_ = q.uniform(90, 160); blade(x0, y0, x0 + sg * L_ * .7, y0 - 50, x0 + sg * L_, y0 + q.uniform(40, 120), 11, q.choice(['#b8692b', '#d18a38']), '#8f4d28')
        for i in range(11): tp = -140 + i * 28 + q.uniform(-8, 8); h = 540 + q.uniform(-30, 70) - abs(tp) * .35; stem(tp * 1.08, tp * .8, h, '#ecb04f', '#c98132', 12)
        for i in range(10): sg = -1 if i % 2 else 1; y0 = -q.uniform(400, 560); x0 = sg * q.uniform(0, 70); L_ = q.uniform(90, 170); blade(x0, y0, x0 + sg * L_ * .65, y0 - 60, x0 + sg * L_, y0 + q.uniform(30, 130), 12, q.choice(['#f3c163', '#e09c40']), '#fbe09a')
        for i in range(12): sg = -1 if i % 2 else 1; y0 = -q.uniform(90, 330); x0 = sg * q.uniform(0, 60); L_ = q.uniform(60, 120); blade(x0, y0, x0 + sg * L_ * .6, y0 - 34, x0 + sg * L_, y0 + q.uniform(50, 120), 11, q.choice(['#f3c163', '#d18a38']), '#fbe09a' if i % 3 else '#94502a')
        for y in (-398, -376): s.path(f'M-52 {y}Q0 {y+20} 56 {y-2}L55 {y+11}Q0 {y+33} -51 {y+13}Z', '#7a3a2a'); s.path(f'M-52 {y+2}Q0 {y+22} 56 {y}', stroke='#c97a4a', sw=3)
        blade(20, -372, 50, -350, 66, -290, 7, '#7a3a2a'); blade(12, -370, 6, -340, 14, -300, 7, '#94502a')
        s.path('M-70 10Q-40 -14 0 -8Q40 -22 86 -6Q130 -16 176 2Q190 14 150 20Q60 30 -70 24Z', '#d9979d')
shock(52, 2122, .97)

# ------------------------------------------------------------------ bushel basket of popcorn ears in jewel colours
def ear(name, cols, seed):
    """A small ear of popcorn, base at 0,0, tip at 0,-104, husk pulled back."""
    def f():
        r = random.Random(seed); s.path('M-16 0C-21 -40 -15 -86 0 -104C15 -86 21 -40 16 0Z', darken(cols[0], .35)); g = {}
        for j in range(11):
            y = -5 - j * 9; hw = 16.5 * math.sin(math.acos(min(.999, max(-.999, (abs(y) - 34) / 72)))); n = 4 if hw > 12 else (3 if hw > 8 else 2)
            for i in range(n): g.setdefault(r.choice(cols), []).append(f'<ellipse cx="{f1((i+.5)/n*2*hw-hw)}" cy="{f1(y+(i%2)*2)}" rx="{f1(hw/n*.92)}" ry="4.4"/>')
        for c, e in g.items(): s.raw(f'<g fill="{c}">{"".join(e)}</g>')
        s.path('M-9 -20C-12 -48 -8 -74 -2 -88', stroke='#ffffff', sw=3, opacity=.55)
        for x1, y1, x2, y2, c in ((-34, -8, -40, 26, '#e9c27a'), (34, -10, 42, 22, '#c99550'), (-14, 10, -18, 40, '#fbe3a8'), (14, 12, 20, 38, '#e9c27a')): s.path(f'M-13 -6Q{x1} {y1-10} {x2} {y2}Q{x1*.5:.0f} {y1+16} 13 2Z', c)
    sym(name, f)
ear('ea', ['#ffb52e', '#ffc94f', '#ffa21f'], 1); ear('eb', ['#c3203f', '#e23a4e', '#9a1737'], 2); ear('ec', ['#6a3fa0', '#8a55c4', '#d9446a', '#ffb52e', '#3f2a78'], 3)
def basket(x, y, k):
    with s.at(x, y, k):
        s.ellipse(14, 6, 142, 20, '#5a2a3a', opacity=.5)
        for v, ex, ey, a, z in (('eb',-74,-96,-34,.92),('ea',-40,-104,-14,1.0),('ec',2,-108,4,1.06),('eb',42,-104,20,1.0),('ea',78,-94,38,.9),('ec',-60,-86,-52,.9),('ea',18,-88,-22,1.0),('eb',-18,-84,14,1.0),('ec',62,-84,58,.9)): use(v, ex, ey, z, a)
        s.path('M-112 -104C-108 -60 -98 -20 -86 0H86C98 -20 108 -60 112 -104Q0 -84 -112 -104Z', '#d99a52')
        for i in range(-5, 6): s.path(f'M{i*20-1.5} -92L{i*15.5-1.2:.1f} 0', stroke='#8f5228', sw=3.4, cap='butt')
        for i in range(-5, 5): s.path(f'M{i*20+6} -91L{i*15.5+5:.1f} 0', stroke='#f3c27c', sw=4, cap='butt')
        s.path('M54 -95L42 0H86C98 -20 108 -60 112 -104Q84 -97 54 -95Z', '#7a3a2a', opacity=.34)
        for yy, w in ((-98, 114), (-50, 104), (-10, 92)): s.path(f'M{-w} {yy-6}Q0 {yy+15} {w} {yy-6}V{yy+8}Q0 {yy+29} {-w} {yy+8}Z', '#b06a33'); s.path(f'M{-w} {yy-5}Q0 {yy+16} {w} {yy-5}', stroke='#f3c27c', sw=3)
        s.path('M-112 -96C-140 -92 -140 -62 -108 -60M112 -96C140 -92 140 -62 108 -60', stroke='#4a2a3a', sw=6)
basket(246, 2136, .96)

# ------------------------------------------------------------------ Chip's stump
CX, CS = 545, 300; SY = 2060; CY = SY - .825 * CS
s.ellipse(CX + 26, SY + 74, 188, 24, '#8a3f38', opacity=.55)
s.path(f'M{CX-140} {SY}Q{CX-142} {SY+40} {CX-160} {SY+70}Q{CX-126} {SY+66} {CX-104} {SY+78}Q{CX-64} {SY+70} {CX-30} {SY+84}Q{CX+20} {SY+72} {CX+62} {SY+82}Q{CX+110} {SY+68} {CX+166} {SY+72}Q{CX+142} {SY+40} {CX+140} {SY}Z', '#8a4c34')
s.path(f'M{CX+46} {SY+10}Q{CX+50} {SY+50} {CX+62} {SY+82}Q{CX+110} {SY+68} {CX+166} {SY+72}Q{CX+142} {SY+40} {CX+140} {SY}Z', '#65302c')
s.path(''.join(f'M{CX+dx} {SY+a}Q{CX+dx-3} {SY+b-14} {CX+dx*1.08:.0f} {SY+b}' for dx, a, b in ((-122, 14, 48), (-98, 22, 64), (-66, 26, 60), (-36, 30, 74), (-6, 30, 62), (22, 30, 72), (52, 28, 58), (82, 24, 66), (110, 18, 52))), stroke='#52252a', sw=4)
s.path(''.join(f'M{CX+dx} {SY+a}Q{CX+dx-3} {SY+b-10} {CX+dx*1.06:.0f} {SY+b}' for dx, a, b in ((-110, 20, 44), (-82, 26, 54), (-50, 30, 60))), stroke='#c07a4c', sw=4)
s.ellipse(CX, SY, 142, 31, '#d99a5a'); s.ellipse(CX, SY - 3, 135, 27, '#f7cf94')
for q in (.86, .70, .54, .38, .2): s.raw(f'<ellipse cx="{CX-4}" cy="{SY-3}" rx="{135*q:.0f}" ry="{27*q:.1f}" fill="none" stroke="#d99a5a" stroke-width="3"/>')

# ------------------------------------------------------------------ Chip, dressed for a cold field
TEAL = '#17a3a3'; FL, FLs = '#f7dcb8', '#d3a680'
def fleece(pts, r, c=FL, cs=FLs): s.raw(f'<g fill="{cs}">' + ''.join(f'<circle cx="{f1(x+1.5)}" cy="{f1(y+3.5)}" r="{r}"/>' for x, y in pts) + '</g>'); s.raw(f'<g fill="{c}">' + ''.join(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{r}"/>' for x, y in pts) + '</g>')
for sx in (-1, 1): s.ellipse(CX + sx * 74 + 8, SY + 2, 58, 9, '#b9763f')
# the paper bag of popcorn in one hand
def bag(x, y, k, rot):
    with s.at(x, y, k, rot):
        for px, py, pk in ((-38, -78, 1.0), (-12, -94, 1.1), (18, -92, 1.0), (42, -76, 1.0), (2, -76, 1.2), (-24, -66, 1.1), (28, -64, 1.1), (-48, -62, .8), (50, -60, .8)): pop(px, py, pk)
        s.raw(f'<g clip-path="{clipd("M-58 -58L-40 72H40L58 -58L44 -50L30 -60L15 -50L0 -60L-15 -50L-30 -60L-44 -50Z")}">'); s.rect(-60, -62, 120, 140, '#fff3df')
        for i in (-3, -1, 1, 3): s.poly([(i * 17 - 8.5, -64), (i * 17 + 8.5, -64), (i * 11.6 + 5.8, 74), (i * 11.6 - 5.8, 74)], '#e8486b')
        s.path('M26 -64H62V74H18Q30 0 26 -64Z', '#7a2247', opacity=.24); s.raw('</g>'); s.path('M-58 -58L-44 -50L-30 -60L-15 -50L0 -60L15 -50L30 -60L44 -50L58 -58', stroke='#ffffff', sw=4)
BGX, BGY = 286, 1742
bag(BGX, BGY, 1.0, -9)
s.arm(CX - .44 * CS, CY + .10 * CS, CX - .82 * CS, CY + .38 * CS, BGX + 16, BGY + 46, CS, TEAL)
s.chip(CX, CY, CS, pose='stand', mood='joy', color=TEAL, shoes='#8a4a2c', arms=False, shadow=False, look=(6, 3))
with s.at(CX, CY, CS / 200):                                          # winter boots
    s.path('M96.5 -30V56a38.5 38.5 0 0 1 -36 40.5', stroke='#ffc27a', sw=5)
    for sx in (-1, 1):
        s.path(f'M{sx*20} 116H{sx*60}L{sx*59} 138C{sx*74} 141 {sx*82} 150 {sx*82} 163H{sx*17}L{sx*20} 140Z', '#b5622f'); s.path(f'M46 116H60L59 138C74 141 82 150 82 163H56Q46 142 46 116Z' if sx > 0 else 'M-32 116H-20L-20 140L-17 163H-34Q-28 140 -32 116Z', '#8a4327')
        s.rect(-84 if sx < 0 else 15, 159, 69, 8, '#3a1f30', r=4); s.path(f'M{sx*34} 126h{sx*16}M{sx*35} 134h{sx*16}M{sx*37} 142h{sx*17}', stroke='#ffe2b4', sw=3); fleece([(sx * a, 114) for a in (20, 29, 38, 47, 56, 62)], 8)
def plaid(x0, x1, y0, y1, step=30):
    n, m = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1; s.rect(x0, y0, x1 - x0, y1 - y0, '#e2474d')
    s.path(''.join(f'M{f1(x0+i*step+12)} {y0}V{y1}' for i in range(n)) + ''.join(f'M{x0} {f1(y0+j*step+12)}H{x1}' for j in range(m)), stroke='#a52a45', sw=13, cap='butt')
    s.path(''.join(f'M{f1(x0+i*step+5.5)} {f1(y0+j*step+5.5)}h13v13h-13Z' for i in range(n) for j in range(m)), '#661a35'); s.path(''.join(f'M{f1(x0+i*step+27)} {y0}V{y1}' for i in range(n)) + ''.join(f'M{x0} {f1(y0+j*step+27)}H{x1}' for j in range(m)), stroke='#ffc65a', sw=2.2, cap='butt')
def hat(x, y, k):
    """A plaid cap with fleece-lined ear flaps for a cold Indiana evening."""
    with s.at(x, y, k):
        for sx in (-1, 1):
            flap = f'M{sx*76} -112C{sx*104} -112 {sx*122} -96 {sx*124} -70C{sx*126} -40 {sx*121} -16 {sx*107} -14C{sx*92} -14 {sx*84} -32 {sx*80} -62Z'
            fleece([(sx * a, b) for a, b in ((122, -88), (126, -73), (126, -57), (124, -41), (120, -27), (112, -15), (100, -13), (90, -23), (84, -38))], 8)
            s.raw(f'<g clip-path="{clipd(flap)}">'); plaid(sx * 104 - 34, sx * 104 + 34, -116, -8, 26); s.path('M106 -116V-8H140V-116Z' if sx > 0 else 'M-92 -116V-8H-70V-116Z', '#4a1230', opacity=.28); s.raw('</g>')
        s.raw(f'<g clip-path="{clipd("M-95 -92C-108 -152 -70 -204 0 -204C70 -204 108 -152 95 -92Z")}">'); plaid(-111, 111, -212, -84, 30); s.path('M34 -210C72 -186 80 -136 68 -84H112V-210Z', '#4a1230', opacity=.34); s.path('M-84 -132C-82 -160 -64 -180 -42 -188', stroke='#ff9c86', sw=6); s.raw('</g>')
        s.ellipse(0, -204, 13, 7, '#a52a45')
        fleece([(-86 + i * 172 / 14, -88 + 6 * math.sin(math.pi * i / 14)) for i in range(15)], 9)
        s.path('M-52 -90L-60 -122Q-58 -140 -42 -142H42Q58 -140 60 -122L52 -90Q0 -82 -52 -90Z', FL); fleece([(-57, -128), (-50, -139), (-36, -143), (-21, -144), (-6, -145), (9, -145), (24, -144), (38, -143), (51, -139), (57, -128)], 7, FL, FL)
        s.path('M52 -90L60 -122Q60 -132 55 -138Q50 -108 20 -97Q-10 -90 -45 -91Q0 -82 52 -90Z', FLs); s.path('M-42 -126q6 -8 15 -6M-18 -112q6 -8 15 -6M8 -128q6 -8 15 -6M-46 -106q5 -7 13 -5M22 -110q6 -8 14 -6', stroke=FLs, sw=3.6)
hat(CX, CY, CS / 200); s.glove(BGX + 14, BGY + 44, CS)

# ------------------------------------------------------------------ fire, kettle and popcorn
def flame(x, y, w, h, lean, c): s.path(f'M{f1(x-w/2)} {f1(y)}C{f1(x-w*.72)} {f1(y-h*.34)} {f1(x-w*.12+lean*.2)} {f1(y-h*.46)} {f1(x+lean)} {f1(y-h)}C{f1(x+w*.10+lean*.7)} {f1(y-h*.62)} {f1(x+w*.74)} {f1(y-h*.42)} {f1(x+w/2)} {f1(y)}Q{f1(x)} {f1(y+h*.10)} {f1(x-w/2)} {f1(y)}Z', c)
KY = 1846; KR = 168                                                 # rim of the kettle
s.ellipse(FX, FY + 26, 250, 36, '#6b2a2a')
for c, L_ in (('#e2453a', ((-172,92,190,-26),(-112,104,236,-10),(-40,110,200,6),(48,112,214,-8),(122,104,244,14),(178,84,176,28))), ('#ff8a2e', ((-160,66,136,-18),(-104,76,178,-6),(-30,84,150,4),(56,86,160,-4),(116,76,186,10),(168,58,124,20))), ('#ffd34f', ((-150,40,84,-10),(-98,48,118,-2),(112,48,122,6),(160,34,78,12)))):
    for x, w, h, ln in L_: flame(FX + x, FY + 22, w, h, ln, c)
K, Ks, Kl = '#3b3550', '#241d38', '#6d6488'
for lx in (-120, 118):                                               # the legs stand on the ground, behind the logs
    e = 1 if lx > 0 else -1; s.path(f'M{FX+lx-15} {KY+150}L{FX+lx+e*15-11} {KY+266}Q{FX+lx+e*15-15} {KY+276} {FX+lx+e*15-13} {KY+278}h27Q{FX+lx+e*15+16} {KY+276} {FX+lx+e*15+11} {KY+266}L{FX+lx+18} {KY+140}Z', Ks)
s.path(f'M{FX-KR} {KY}C{FX-KR-40} {KY+70} {FX-KR-10} {KY+186} {FX-60} {KY+206}Q{FX} {KY+216} {FX+60} {KY+206}C{FX+KR+10} {KY+186} {FX+KR+40} {KY+70} {FX+KR} {KY}Z', K)
s.path(f'M{FX+KR} {KY}C{FX+KR+40} {KY+70} {FX+KR+10} {KY+186} {FX+60} {KY+206}Q{FX+10} {KY+214} {FX-40} {KY+209}C{FX+90} {KY+180} {FX+130} {KY+80} {FX+118} {KY}Z', Ks)
s.path(f'M{FX-168} {KY+48}C{FX-176} {KY+98} {FX-160} {KY+140} {FX-132} {KY+164}', stroke=Kl, sw=13)
s.path(f'M{FX-126} {KY+180}Q{FX-98} {KY+203} {FX-61} {KY+208.5}Q{FX} {KY+219} {FX+61} {KY+208.5}Q{FX+98} {KY+203} {FX+126} {KY+180}Q{FX+60} {KY+198} {FX} {KY+198}Q{FX-60} {KY+198} {FX-126} {KY+180}Z', '#f0752e')
for sx in (-1, 1): s.raw(f'<ellipse cx="{FX+sx*(KR+20)}" cy="{KY+42}" rx="15" ry="22" fill="none" stroke="{Kl if sx<0 else K}" stroke-width="9"/>')
s.raw(f'<ellipse cx="{FX}" cy="{KY}" rx="{KR+10}" ry="38" fill="{Kl}"/><ellipse cx="{FX+3}" cy="{KY+5}" rx="{KR}" ry="32" fill="#1b1430"/>')
q = random.Random(6)
for i in range(44): a = q.uniform(-1, 1); pop(FX + a * 142, KY + 6 - (1 - a * a) * q.uniform(10, 92), q.uniform(1.15, 1.6), q)      # the heap
PX0, PY0, PX1, PY1 = 780, 1622, 898, 1838                            # paddle
a = math.degrees(math.atan2(PY1 - PY0, PX1 - PX0)) - 90; L_ = math.hypot(PX1 - PX0, PY1 - PY0)
with s.at(PX0, PY0, 1, a): s.rect(-9, 0, 18, L_ + 10, '#d08a4a', r=8); s.rect(2, 4, 7, L_, '#955028', r=3); s.rect(-6, 8, 4, L_ - 40, '#f7c48a', r=2); s.path(f'M-10 {L_-26:.0f}Q-26 {L_:.0f} -24 {L_+40:.0f}H24Q26 {L_:.0f} 10 {L_-26:.0f}Z', '#d08a4a')
for i in range(30): a = -1 + 2 * i / 29; pop(FX + a * 146, KY + 15 + (1 - a * a) * 18 - q.uniform(0, 26), q.uniform(1.2, 1.6), q)
hx, hy = PX0 + (PX1 - PX0) * .40, PY0 + (PY1 - PY0) * .40
s.raw(f'<g clip-path="{clipd(f"M{CX+.5*CS:.0f} 1500h600v500h-600Z")}">'); s.arm(CX + .44 * CS, CY + .10 * CS, CX + .86 * CS, CY + .14 * CS, hx, hy + 8, CS, TEAL); s.raw('</g>'); s.glove(hx, hy, CS)
def log(x0, y0, x1, y1, w):
    s.line(x0, y0, x1, y1, '#4a2028', w + 6); s.line(x0, y0, x1, y1, '#8a4630', w); a = math.atan2(y1 - y0, x1 - x0); nx, ny = math.sin(a) * w * .28, -math.cos(a) * w * .28; s.line(x0 + nx, y0 + ny, x1 + nx, y1 + ny, '#ffb052', f1(w * .18)); s.circle(x0, y0, w * .56, '#f2b87c'); s.raw(f'<circle cx="{f1(x0)}" cy="{f1(y0)}" r="{f1(w*.30)}" fill="none" stroke="#c07a4a" stroke-width="3"/>')
log(FX + 196, FY + 26, FX - 60, FY + 6, 30); log(FX - 200, FY + 30, FX + 70, FY + 8, 32)
for x, w, h, ln, c in ((-86,66,104,-8,'#ff8a2e'),(6,86,128,8,'#ff8a2e'),(92,64,98,6,'#ff8a2e'),(-84,40,66,-4,'#ffd34f'),(4,54,88,6,'#ffd34f'),(90,38,62,4,'#ffd34f'),(4,26,48,2,'#fff6cf')): flame(FX + x, FY + 34, w, h, ln, c)
log(FX - 90, FY + 52, FX + 110, FY + 36, 30)
def stone(x, y, w, h, c='#8b7890'):
    s.path(f'M{x-w/2} {y}C{x-w*.56} {y-h*.7} {x-w*.3} {y-h} {x} {y-h}C{x+w*.34} {y-h} {x+w*.56} {y-h*.6} {x+w/2} {y}Q{x} {y+h*.24} {x-w/2} {y}Z', c); s.path(f'M{x+w*.10} {y-h*.98}C{x+w*.38} {y-h*.94} {x+w*.56} {y-h*.6} {x+w/2} {y}Q{x+w*.2} {y+h*.2} {x-w*.1} {y+h*.12}Q{x+w*.28} {y-h*.4} {x+w*.10} {y-h*.98}Z', darken(c, .32)); s.path(f'M{x-w*.40} {y-h*.52}Q{x-w*.30} {y-h*.88} {x-w*.02} {y-h*.9}', stroke='#ffd9a8', sw=5)
for x, y, w, h, c in ((-258,34,66,40,'#8b7890'),(-212,56,74,46,'#a08a96'),(-146,72,78,44,'#7f6c88'),(150,74,80,46,'#a08a96'),(222,56,74,44,'#8b7890'),(264,30,64,38,'#7f6c88')): stone(FX + x, FY + y, w, h, c)

# ------------------------------------------------------------------ sandhill cranes, curious about the popcorn
G1, G2, G3, G4, GL, RUST = '#b9bfd2', '#8c93ae', '#666c8c', '#43476a', '#e6e9f1', '#cf8a58'
def crane(x, base, k, pose='up', flip=False, seed=1, dusk=0):
    """A sandhill crane, about 520 tall, facing left; feet at x,base. pose: up | reach"""
    q = random.Random(seed); g1, g2, g3, g4, gl, ru = [mix(v, '#4d3a70', dusk) for v in (G1, G2, G3, G4, '#d3d8e6', RUST)]
    with s.at(x, base, k, 0, flip):
        s.ellipse(40, 4, 150, 15, '#5a2a3a', opacity=.45)
        for (x0, x1, x2, c, c2) in ((52, 66, 46, '#2f2a48', '#5a5478'), (6, 2, -8, '#3d3759', '#746d94')):       # far leg, near leg
            tube([(x0, -214, 34), (x0 + (x1 - x0) * .4, -184, 20), (x0 + (x1 - x0) * .7, -160, 11)], g2 if x0 > 20 else g1)
            s.path(f'M{f1(x0+(x1-x0)*.6)} -168L{x1} -98L{x2} -4', stroke=c, sw=10); s.path(f'M{f1(x0+(x1-x0)*.6-2)} -166L{x1-2} -98L{x2-2} -10', stroke=c2, sw=3); s.ellipse(x1, -98, 7, 9, c); s.path(f'M{x2} -5L{x2-44} 3M{x2} -5L{x2-26} 11M{x2} -5L{x2+16} 9M{x2} -6L{x2+26} -2', stroke=c, sw=7)
        s.raw(f'<g transform="rotate({-6 if pose == "reach" else 0} 20 -240)">')
        for i in range(8): a = i / 7; blade(92 + 18 * a, -286 + 70 * a, 170 - 6 * a, -262 + 76 * a, 214 - 46 * a, -178 + 44 * a, 17, (g4, g3, g2)[i % 3], g1 if i % 2 else None)       # drooping plumes over the tail
        body = smooth([(-74, -302), (-86, -266), (-64, -228), (-20, -204), (44, -194), (104, -196), (150, -186), (160, -214), (140, -258), (100, -296), (46, -324), (-6, -338), (-48, -336)], True); s.path(body, g1)
        s.path(smooth([(-84, -262), (-64, -228), (-20, -204), (44, -194), (104, -196), (150, -186), (110, -214), (40, -222), (-30, -234)], True), g2); s.raw(f'<g clip-path="{clipd(body)}">')
        for j in range(6):                                             # rows of feathers on the folded wing
            for i in range(9):
                fx, fy = -52 + i * 25 + (12 if j % 2 else 0) + j * 7, -326 + j * 21 + i * i * .85 + i * 2
                if fx < -46 + j * 10: continue
                c = ru if q.random() < .20 else (g2 if (i + j) % 3 else mix(g2, g1, .5)); s.path(f'M{I(fx-14)} {I(fy)}Q{I(fx-6)} {I(fy+21)} {I(fx+13)} {I(fy+17)}Q{I(fx+17)} {I(fy+3)} {I(fx+9)} {I(fy-7)}Z', c); s.path(f'M{I(fx-14)} {I(fy)}Q{I(fx-6)} {I(fy+21)} {I(fx+13)} {I(fy+17)}', stroke=gl if c != ru else mix('#ffc692', '#4d3a70', dusk), sw=2.4)
        s.raw('</g>')
        tube([(-44, -334, 1), (4, -334, 5), (48, -320, 7), (96, -291, 6), (134, -257, 1)], mix('#eef1f8', '#4d3a70', dusk))
        for i in range(6): a = i / 5; blade(30 + 26 * a, -236 + 6 * a, 100 + 14 * a, -222 + 4 * a, 178 + 14 * a, -158 - 9 * a, 13, (g3, g4)[i % 2], g2)
        s.raw('</g>')
        up = pose == 'up'; T_ = lambda i, n: math.sin(math.pi * (i + .6) / (n + .2))
        neck = [(-34, -314, 66), (-62, -340, 50), (-84, -378, 36), (-88, -418, 29), (-76, -456, 26), (-70, -486, 27)] if up else [(6, -296, 44), (-40, -303, 56), (-86, -311, 47), (-128, -325, 36), (-164, -346, 29), (-192, -370, 27), (-212, -390, 27)]
        tube(neck, g1); n = len(neck) - 1; tube([(a + (w * .24 if up else w * .05), b + (0 if up else w * .24), w * .42 * T_(i, n)) for i, (a, b, w) in enumerate(neck[1:])], g2)
        tube([(a - w * (.40 if up else .06), b + (4 if up else w * .40), max(1, 7 * T_(i, n))) for i, (a, b, w) in enumerate(neck[:-1]) if up or i > 1], '#ffe1c2' if up else '#ffc08a')          # light from the glow, or from the fire
        hx, hy, hr = (-70, -488, 0) if up else (-214, -392, 6)
        with s.at(hx, hy, 1.06, hr):
            s.path('M16 -2C18 -26 -2 -38 -24 -30C-36 -26 -44 -17 -50 -11V2C-38 10 -22 16 -8 16C8 16 15 8 16 -2Z', g1); s.path('M12 6C2 18 -20 18 -44 6C-34 1 -18 0 -4 1C6 2 12 3 12 6Z', '#ffffff')
            if up: s.path('M-44 -13L-132 6L-46 5Z', '#5b5279'); s.path('M-44 -13L-132 6L-60 -5Z', '#a79fc4'); s.path('M-48 -2L-128 6', stroke='#2f2a48', sw=2)
            else: s.path('M-46 0L-122 15L-44 7Z', '#5b5279'); s.path('M-44 -14L-134 -10L-46 -1Z', '#7a7099'); s.path('M-44 -14L-134 -10L-60 -8Z', '#d6d0ea')
            s.path('M6 -23C-6 -38 -29 -35 -48 -14L-44 -11C-35 -18 -18 -21 -4 -18C5 -17 9 -19 6 -23Z', '#e23a45'); s.path('M0 -27C-10 -35 -23 -33 -34 -25', stroke='#ff8a7a', sw=3.4); s.circle(-19, -6.5, 8, '#ffb02e'); s.circle(-20.5, -6.5, 5.2, NIGHT); s.circle(-22.5, -9, 2, '#ffffff')
crane(1612, 2044, .80, 'up', seed=4, dusk=.20)
crane(1464, 2120, 1.0, 'reach', seed=2)

# popcorn on the fly
q = random.Random(12)
for x, y, k in ((868,1718,.95),(926,1694,1.05),(986,1712,1.1),(1040,1734,1.1),(1100,1722,1.1),(1112,1784,1.0),(1160,1766,.8),(1156,1836,.9),(848,1782,.8)): pop(x, y, k * 1.15, q)

# ------------------------------------------------------------------ front edge: stubble, fallen ears, spilled popcorn
stubble(2092, 2240, lambda x, y: x > 1262 and not (1400 < x < 1540 and y < 2150) or (330 < x < 640 and y > 2185) or (x < 130), k0=1.08)
s.ellipse(1330, 2182, 62, 9, '#5a2a3a', opacity=.45); s.ellipse(1556, 2180, 60, 9, '#5a2a3a', opacity=.45); use('ea', 1286, 2174, .84, 80); use('ec', 1606, 2176, .84, -80)
for x, y, k in ((690,2184,.95),(742,2190,.8),(1236,2166,.9),(612,2164,.8),(1204,2190,1.0),(420,2170,.9),(1370,2186,.9),(388,2150,.7)): s.ellipse(x + 3, y + 9 * k, 15 * k, 5 * k, '#7a3a35', opacity=.5); pop(x, y, k, q)
s.save('/home/user/sky-book/art/open-purdue.svg')
