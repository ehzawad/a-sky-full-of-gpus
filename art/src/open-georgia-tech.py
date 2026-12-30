import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('georgia-tech')
s = Scene('open-georgia-tech', u.palette, w=1700, h=2200, title=f"{u.name} under its GPU sky".replace('\n', ' '),
          desc='An October dawn in Atlanta: Chip whooshes down a bright yellow slide between granite boulders on the campus meadow, below the red brick Tech Tower and the glass Coda tower with its spiral staircase, while a red fox, a barred owl and a red tailed hawk look on.')
# top edge of everything drawn below (spire, city towers, glass tower, oak)
SKYLINE = [(0, 1090), (318, 1090), (326, 1000), (352, 935), (400, 925), (448, 935), (474, 1000), (482, 1090), (815, 1090), (822, 1010), (880, 1000), (938, 1010), (945, 1090), (985, 1090), (990, 890), (1326, 890), (1332, 1010), (1700, 1000)]
HAWK = (640, 985)
def dawn(*stops):
    """night teal down to a peach horizon: colors at given heights, resampled to even steps for the sky gradient"""
    out = []
    for k in range(45):
        y = k * 50
        for (y0, a), (y1, b) in zip(stops, stops[1:]):
            if y0 <= y <= y1: out.append((y, mix(a, b, (y - y0) / (y1 - y0)))); break
    return out
DAWN = dawn((0, '#031a33'), (300, '#033346'), (600, '#034e5b'), (850, '#046167'), (1030, '#07706f'), (1080, '#10857c'), (1120, '#3dab91'), (1160, '#93dbad'), (1205, '#ecf2b8'), (1250, '#ffe09c'), (1310, '#ffc088'), (1380, '#ffab80'), (2200, '#ffa27c'))
s.opener(u.rank, u.name, u.counts, skyline=SKYLINE, avoid=[(HAWK[0] - 150, HAWK[1] - 96, 300, 192)],
         sky=[c for y, c in DAWN])     # rank, name and counts come from the data file, never typed here

# ------------------------------------------------------------------ faint cloud streaks in the night sky, slipped in behind the stars
def streak(x, y, w, h): return f'M{x-w/2} {y}Q{x-w*.3} {y-h*.5} {x-w*.22} {y-h*.62}Q{x-w*.1} {y-h*1.5} {x+w*.04} {y-h*.9}Q{x+w*.2} {y-h*1.25} {x+w*.27} {y-h*.45}Q{x+w*.4} {y-h*.4} {x+w/2} {y}Q{x+w*.2} {y+h*.42} {x-w*.05} {y+h*.3}Q{x-w*.3} {y+h*.36} {x-w/2} {y}Z'
s.out.insert(1, ''.join(f'<path d="{streak(x, y, w, h)}" fill="{c}"/>' for x, y, w, h, c in ((1420, 640, 760, 34, '#0a5c67'), (240, 700, 700, 32, '#0a606a'), (900, 800, 900, 34, '#0b686f'), (1560, 850, 620, 34, '#0c6c71'), (150, 900, 640, 34, '#0e7073'), (760, 1000, 560, 28, '#127a78'))))

BRICK, BRICK_L, BRICK_D, BRICK_DD = '#d2513f', '#e66f51', '#8f3147', '#6b2440'
SLATE, SLATE_L, SLATE_D, TRIM, TRIM_D = '#7d9fb2', '#b3cdd3', '#4c6e8c', '#fff3dc', '#e3bfb2'
LIT, UNLIT = '#ffd75e', '#54213f'
LEAF, LEAF_D, LEAF_DD = '#2fae7f', '#14806b', '#0c5f58'
GOLD, SUN, AMBER = '#ffc81f', '#ffe273', '#f09a12'
ROCK, ROCK_L, ROCK_D, ROCK_DD = '#d6c8dc', '#f7eeea', '#a896c0', '#7a67a0'

# ------------------------------------------------------------------ small drawing helpers
def sm(p, close=False):
    """smooth curve through points"""
    n = len(p); d = f'M{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n if close else n - 1):
        a = p[(i - 1) % n] if close or i else p[i]; b = p[i]; c = p[(i + 1) % n]; e = p[(i + 2) % n] if close or i + 2 < n else c
        d += f'C{f1(b[0]+(c[0]-a[0])/6)} {f1(b[1]+(c[1]-a[1])/6)} {f1(c[0]-(e[0]-b[0])/6)} {f1(c[1]-(e[1]-b[1])/6)} {f1(c[0])} {f1(c[1])}'
    return d + ('Z' if close else '')
def off(p, dx, dy): return [(x + dx, y + dy) for x, y in p]
def strip(a, b): return sm(a) + 'L' + sm(b[::-1])[1:] + 'Z'
def ball(x, y, r): return f'M{f1(x-r)} {f1(y)}a{f1(r)} {f1(r)} 0 1 0 {f1(2*r)} 0a{f1(r)} {f1(r)} 0 1 0 {f1(-2*r)} 0Z'
def box(x, y, w, h): return f'M{f1(x)} {f1(y)}h{f1(w)}v{f1(h)}h{f1(-w)}Z'
def quad(*p): return 'M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in p) + 'Z'
def arch(x, y, w, h): return f'M{f1(x-w/2)} {f1(y)}v{f1(-(h-w/2))}a{f1(w/2)} {f1(w/2)} 0 0 1 {f1(w)} 0v{f1(h-w/2)}Z'
@contextlib.contextmanager
def symbol(name):
    """what is drawn inside becomes a reusable shape"""
    n = len(s.out); yield; svg = ''.join(s.out[n:]); del s.out[n:]; s.defs.append(f'<g id="opengt-{name}">{svg}</g>')
def use(name, x, y, k=1, rot=0, flip=False, fill=None):
    s.raw(f'<use href="#opengt-{name}" transform="translate({f1(x)} {f1(y)})' + (f' rotate({f1(rot)})' if rot else '') + f' scale({"-" if flip else ""}{k:.3g} {k:.3g})"' + (f' fill="{fill}"' if fill else '') + '/>')

# ------------------------------------------------------------------ the sun comes up behind the city, below every star
for q, c in ((168, '#f7efb2'), (136, '#ffe9a0'), (104, '#ffd27a')): s.circle(748, 1262, q, c, opacity=.55 if q > 110 else 1)
# ------------------------------------------------------------------ long dawn clouds, low behind the city
for x, y, w, h, c in ((40, 1196, 250, 20, '#fff3bd'), (585, 1206, 270, 22, '#fff6cf'), (760, 1238, 190, 16, '#ffd1a0'), (965, 1188, 170, 18, '#fbf6c4'), (560, 1246, 170, 13, '#ffd1a0'), (1560, 1190, 300, 20, '#fbf6c4'), (965, 1232, 130, 13, '#ffcf9c')):
    s.path(f'M{x-w/2} {y}Q{x-w*.3} {y-h*.5} {x-w*.22} {y-h*.62}Q{x-w*.1} {y-h*1.5} {x+w*.04} {y-h*.9}Q{x+w*.2} {y-h*1.25} {x+w*.27} {y-h*.45}Q{x+w*.4} {y-h*.4} {x+w/2} {y}Z', c)

# ------------------------------------------------------------------ Midtown Atlanta, hazy and far away
def slab(x, w, top, col, seed=1, cols=0, side=.3, share=.35, base=1580):
    """plain far tower with a lit left face, a darker right face and rows of windows"""
    h = base - top; dk = darken(col, .2); s.rect(x, top, w, h, col); s.rect(x + w * (1 - side), top, w * side, h, dk)
    r = random.Random(seed); n = cols or max(2, int(w * (1 - side) / 13)); a = b = ''; u_ = w * (1 - side) / (n + .4)
    for j in range(int((1500 - top - 12) // 17)):
        for i in range(n):
            q = box(x + u_ * (.45 + i), top + 12 + j * 17, u_ * .55, 9)
            if r.random() < share: a += q
            else: b += q
    s.path(b, darken(col, .13)); s.path(a, '#fff6c9')
def plaza(x, base, top, col):
    """the tallest tower in town: stepped shoulders, golden lattice point and spire"""
    dk = darken(col, .25); lt = lighten(col, .25); h = base - top; y = lambda v: base - h * v
    s.poly([(x - 46, y(0)), (x - 46, y(.5)), (x - 40, y(.53)), (x - 40, y(.70)), (x - 32, y(.73)), (x + 32, y(.73)), (x + 40, y(.70)), (x + 40, y(.53)), (x + 46, y(.5)), (x + 46, y(0))], col)
    s.poly([(x + 12, y(0)), (x + 12, y(.73)), (x + 32, y(.73)), (x + 40, y(.70)), (x + 40, y(.53)), (x + 46, y(.5)), (x + 46, y(0))], dk)
    s.path(''.join(f'M{f1(x+q)} {f1(y(.02))}V{f1(y(.69))}' for q in (-34, -25, -16, -7, 2)), stroke=lt, sw=3, cap='butt'); s.path(''.join(f'M{f1(x+q)} {f1(y(.02))}V{f1(y(.69))}' for q in (20, 29)), stroke=darken(col, .38), sw=3, cap='butt')
    s.poly([(x - 30, y(.735)), (x, y(.94)), (x + 30, y(.735))], '#c97a1c'); s.poly([(x - 30, y(.735)), (x, y(.94)), (x + 8, y(.735))], GOLD)
    s.path(f'M{x-30} {f1(y(.735))}L{x+13} {f1(y(.85))}M{x+30} {f1(y(.735))}L{x-13} {f1(y(.85))}M{x-21} {f1(y(.795))}H{x+21}M{x-12} {f1(y(.855))}H{x+12}', stroke='#8f4a24', sw=3.4)
    s.path(f'M{x-3.5} {f1(y(.90))}L{x} {f1(y(1))}L{x+3.5} {f1(y(.90))}Z', SUN); s.rect(x - 35, y(.742), 70, 7, SUN, r=2)
H1, H2 = '#8fd6b5', '#5cb8a4'
for a in ((-10, 74, 1262, H1, 3), (150, 90, 1240, H1, 5), (560, 80, 1216, H1, 7), (930, 78, 1236, H1, 9), (1312, 84, 1296, H1, 11), (1480, 110, 1250, H1, 13)): slab(*a)
for a in ((60, 96, 1212, H2, 4), (226, 80, 1250, H2, 6), (650, 92, 1184, H2, 8), (770, 60, 1262, H2, 10), (1390, 80, 1240, H2, 12)): slab(*a)
plaza(880, 1580, 1012, '#a8708f')

# ------------------------------------------------------------------ foliage: leafy blobs with scalloped edges
def scal(cx, cy, rx, ry, n, r, puff=.58):
    """blob made of n small outward arcs around an ellipse"""
    a0 = r.uniform(0, 6.28); p = []
    for i in range(n): a = a0 + 2 * math.pi * (i + r.uniform(-.24, .24)) / n; p.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    d = f'M{f1(p[0][0])} {f1(p[0][1])}'
    for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]): q = math.hypot(x1 - x0, y1 - y0) * puff; d += f'a{f1(q)} {f1(q)} 0 0 1 {f1(x1-x0)} {f1(y1-y0)}'
    return d + 'Z'
def crown(B, col, seed=0, n=11, front=None, hi=.42, lo=.34, glow='#dcffb0', marks=2):
    """leafy crown from blobs (x, y, rx, ry): a back group in shade, a front group in the light, bright tufts at the upper left"""
    r = random.Random(f'crown{seed}'); front = len(B) * 3 // 5 if front is None else front; back, fore = B[:len(B) - front], B[len(B) - front:]
    for grp, dk, c in ((back, darken(col, lo + .1), darken(col, .15)), (fore, darken(col, lo), col)):
        if not grp: continue
        s.path(''.join(scal(x, y, a, b, n, r) for x, y, a, b in grp), dk); s.path(''.join(scal(x - a * .10, y - b * .13, a * .86, b * .83, n, r) for x, y, a, b in grp), c)
    d = ''
    for x, y, a, b in fore:
        for _ in range(marks): g = r.uniform(-.4, 1.9); z = r.uniform(.25, .62); w = a * r.uniform(.12, .18); d += f'M{f1(x+a*z*math.cos(g)-w)} {f1(y+b*z*math.sin(g))}q{f1(w*.5)} {f1(w*.8)} {f1(w)} 0q{f1(w*.5)} {f1(w*.8)} {f1(w)} 0'
    s.path(d, stroke=darken(col, .22), sw=f1(max(2.4, sum(b[2] for b in fore) / len(fore) * .055))); s.path(''.join(scal(x - a * .34, y - b * .40, a * .40, b * .30, 7, r) for x, y, a, b in fore), mix(col, glow, hi))
def belt(x0, x1, y, col, seed, lo=34, hi=62, sway=16, n=9):
    """a row of far crowns that closes to the ground"""
    r = random.Random(seed); B = []; x = x0
    while x < x1: q = r.uniform(lo, hi); B.append((x, y + r.uniform(-sway, sway), q, q * .92)); x += q * 1.2
    r.shuffle(B); crown(B, col, seed, n=n)
belt(-20, 1720, 1482, '#58c394', 21); s.rect(-2, 1490, 1704, 170, '#1f7566'); belt(-20, 330, 1506, '#2f9f80', 22, 40, 70)

# ------------------------------------------------------------------ Coda: two glass slabs around a round glass core with a spiral staircase
def coda(x, base):
    """x = left edge. Three parts: left slab 100 wide, round core 96, right slab 124 with a pale band."""
    G1, G2, G3, G4 = '#8fc3ff', '#4c8cf2', '#2f63cf', '#25428f'
    # right slab, behind the core
    t = 958; s.rect(x + 176, t, 104, base - t, s.grad(G2, G3)); s.rect(x + 280, t + 14, 40, base - t, s.grad(G3, G4)); s.rect(x + 176, t + 96, 104, 74, '#a8f0dc'); s.rect(x + 280, t + 100, 40, 70, '#5cc0bf'); s.rect(x + 176, t, 104, 7, '#d8ecff'); s.rect(x + 280, t + 14, 40, 6, '#7ea6ec')
    d = ''.join(f'M{x+188+i*13} {t+7}V{base}' for i in range(8)); s.path(d, stroke='#cfe4ff', sw=2.6, cap='butt', opacity=.75); s.path(''.join(f'M{x+290+i*10} {t+20}V{base}' for i in range(3)), stroke='#6f97e6', sw=2.4, cap='butt')
    # left slab
    t = 944; s.rect(x, t, 104, base - t, s.grad(G1, G2, G3, angle=70)); s.rect(x, t, 104, 7, '#eaf5ff'); s.path(''.join(f'M{x+10+i*13} {t+7}V{base}' for i in range(8)), stroke='#e2f0ff', sw=2.6, cap='butt', opacity=.8)
    s.poly([(x, t + 150), (x + 104, t + 60), (x + 104, t + 100), (x, t + 190)], '#ffffff', opacity=.28); s.poly([(x, t + 216), (x + 104, t + 126), (x + 104, t + 140), (x, t + 230)], '#ffffff', opacity=.28)
    r = random.Random(4); a = ''
    for j in range(24):
        for i in range(8):
            if r.random() < .16: a += box(x + 12 + i * 13 - 1, t + 22 + j * 22, 10.4, 11)
        for i in range(7):
            if r.random() < .15 and not 3 < j < 8: a += box(x + 190 + i * 13 - 1, t + 36 + j * 22, 10.4, 11)
    s.path(a, '#ffe58a')
    # the round core, lit from inside
    L, Q = x + 92, 96; cx = L + Q / 2; t = 912
    s.path(f'M{L} {base}V{t+16}Q{L} {t-2} {cx} {t-2}Q{L+Q} {t-2} {L+Q} {t+16}V{base}Z', s.grad('#ffb45a', '#ffe9b0', '#fff6d8', '#ffd48a', '#e88a4a', angle=0))
    s.rect(cx - 6, t + 20, 12, base - t, '#fffaf0'); s.rect(cx + 1, t + 20, 5, base - t, '#e9b98a')
    p, w = 62, 33            # height of one full turn, half width
    ramp = lambda y, up=0: f'M{cx-w} {f1(y-up)}C{cx-w} {f1(y+p*.24-up)} {cx+w} {f1(y+p*.2-up)} {cx+w} {f1(y+p*.5-up)}'
    for k in range(10):      # far half turns first, in shade
        y = t + 54 + k * p; s.path(f'M{cx+w} {f1(y-p*.5)}C{cx+w} {f1(y-p*.26)} {cx-w} {f1(y-p*.3)} {cx-w} {f1(y)}', stroke='#c56a35', sw=9)
    for k in range(10):      # near half turns: dark underside, orange steps, white wall with a rail
        y = t + 54 + k * p; s.path(ramp(y, -6), stroke='#8c3340', sw=8, cap='butt'); s.path(ramp(y), stroke='#ff7a45', sw=11); s.path(ramp(y, 12), stroke='#fffaf0', sw=12, cap='butt'); s.path(ramp(y, 19), stroke='#7c3a4a', sw=3)
        s.path(''.join(f'M{f1(cx-w+q*2*w)} {f1(y-19+p*(.72*q*(1-q)*(1-q)+.6*q*q*(1-q)+.5*q*q*q))}v14' for q in (.12, .25, .38, .5, .62, .75, .88)), stroke='#e0a37c', sw=2.2, cap='butt')
    s.path(''.join(f'M{L+q} {t+16}V{base}' for q in (2, 16, 80, 94)), stroke='#5b8fe8', sw=3, cap='butt'); s.path(f'M{L+8} {t+34}V{base}', stroke='#ffffff', sw=5, opacity=.75)
    s.rect(L - 4, t + 4, Q + 8, 15, '#eaf5ff', r=5); s.path(f'M{cx+16} {t+4}H{L+Q-1}a5 5 0 0 1 5 5V{t+14}a5 5 0 0 1 -5 5H{cx+16}Z', '#9dbdf0'); s.path(f'M{L+6} {t+4}Q{L+8} {t-7} {cx} {t-8}Q{L+Q-8} {t-7} {L+Q-6} {t+4}Z', '#c4dcff'); s.path(f'M{cx+10} {t-7.6}Q{L+Q-8} {t-6} {L+Q-6} {t+4}H{cx+16}Z', '#7ea6ec')
coda(998, 1600); s.rect(960, 1556, 744, 110, '#1f7566')
belt(980, 1720, 1530, '#2fae82', 25, 40, 72); belt(740, 1010, 1536, '#3fbb8b', 26, 32, 54)

# ------------------------------------------------------------------ the rise with its lawn
s.path(sm([(-20, 1548), (180, 1540), (420, 1538), (700, 1546), (960, 1586), (1240, 1626), (1720, 1640)]) + 'V2204H-20Z', '#5fd29b')
s.path(sm([(-20, 1548), (180, 1540), (420, 1538), (700, 1546), (960, 1586), (1240, 1626), (1720, 1640)]), stroke='#a5efc0', sw=8)

# ------------------------------------------------------------------ the old brick hall with its pointed tower
def hall(x, y, k=1):
    def window(cx, b, w, h, lit, round_=False, trim=5):
        o = arch(cx, b + trim * .6, w + trim * 2, h + trim * 1.6) if round_ else box(cx - w / 2 - trim, b - h - trim, w + 2 * trim, h + trim * 1.8)
        i = arch(cx, b, w, h) if round_ else box(cx - w / 2, b - h, w, h); s.path(o, TRIM); s.path(i, LIT if lit else UNLIT); s.path(f'M{f1(cx)} {f1(b)}v{f1(-h)}M{f1(cx-w/2)} {f1(b-h*.5)}h{f1(w)}', stroke='#c9782a' if lit else '#8a5a7a', sw=2, cap='butt')
    def courses(p, y0, y1, step, col, sw=2.4):
        """thin slate lines clipped to a roof shape"""
        q = s.clip(f'<path d="{p}"/>'); s.raw(f'<g clip-path="{q}">'); s.path(''.join(f'M-360 {f1(v)}H380' for v in [y0 + i * step for i in range(int((y1 - y0) / step))]), stroke=col, sw=sw, cap='butt'); s.raw('</g>')
    def gable(cx, w, base, peak, col=BRICK_L, dark=.72):
        h = w / 2; s.rect(cx - h, base, w, -base, col); s.rect(cx + h * (2 * dark - 1), base, w * (1 - dark), -base, mix(col, BRICK_D, .55)); s.poly([(cx - h, base + 1), (cx, peak), (cx + h, base + 1)], col); s.poly([(cx, peak), (cx + h, base + 1), (cx + h * (2 * dark - 1), base + 1)], mix(col, BRICK_D, .55))
        s.path(f'M{f1(cx-h-10)} {f1(base+7)}L{f1(cx)} {f1(peak-7)}L{f1(cx+h+10)} {f1(base+7)}', stroke=TRIM, sw=9); s.path(f'M{f1(cx)} {f1(peak-3)}L{f1(cx+h+10)} {f1(base+11)}', stroke=TRIM_D, sw=3.4)
    with s.at(x, y, k):
        # chimneys, then roofs
        for cx in (-196, 168): s.rect(cx - 14, -352, 28, 70, BRICK); s.rect(cx + 4, -352, 10, 70, BRICK_D); s.rect(cx - 18, -360, 36, 11, TRIM); s.rect(cx + 4, -360, 14, 11, TRIM_D)
        a, b = quad((-352, -190), (-280, -300), (-40, -300), (-40, -190)), quad((40, -190), (40, -300), (298, -300), (378, -190))
        s.path(a + b, SLATE); courses(a + b, -292, -190, 14, '#6c8fa6'); s.poly([(298, -300), (378, -190), (318, -190)], SLATE_D); s.path('M-280 -300H-40M40 -300H298', stroke=SLATE_L, sw=7, cap='butt')
        # walls
        s.rect(-338, -192, 300, 192, BRICK); s.rect(40, -192, 262, 192, BRICK); s.rect(302, -192, 62, 192, BRICK_D)
        s.path('M-338 -134h300M40 -134h324M-338 -78h300M40 -78h324', stroke='#f3b9a0', sw=3.2, cap='butt'); s.rect(-346, -198, 308, 9, TRIM); s.rect(40, -198, 332, 9, TRIM); s.rect(302, -198, 70, 9, TRIM_D)
        r = random.Random(12)
        for cx in (-318, -166, -134, -102, 92, 124, 156):
            for j, b_ in enumerate((-146, -90, -36)): window(cx, b_, 13, 34 if j else 32, r.random() < .62, j == 0, 3.6)
        for cx in (322, 346):
            for j, b_ in enumerate((-146, -90, -36)): window(cx, b_, 9, 32, r.random() < .35, j == 0, 2.6)
        # small roof windows
        for cx in (-134, 108): s.rect(cx - 15, -240, 30, 42, BRICK_L); s.poly([(cx - 23, -236), (cx, -264), (cx + 23, -236)], SLATE_L); s.poly([(cx, -264), (cx + 23, -236), (cx + 6, -236)], SLATE_D); window(cx, -206, 13, 24, True, False, 3)
        # two gabled bays
        for cx, w, sd in ((-246, 112, 3), (238, 112, 5)):
            gable(cx, w, -198, -290); s.path(f'M{cx-w/2} -134h{w}M{cx-w/2} -78h{w}', stroke='#ffcdb0', sw=3.2, cap='butt'); s.path(ball(cx, -222, 15), TRIM); s.path(ball(cx, -222, 10), LIT); s.path(f'M{cx} -232v20M{cx-10} -222h20', stroke='#c9782a', sw=2)
            for dx in (-26, 6):
                for j, b_ in enumerate((-146, -90, -36)): window(cx + dx, b_, 15, 34, (j + (dx > 0) + sd) % 3 > 0, j == 0, 3.6)
        # granite foot
        s.rect(-342, -22, 306, 24, ROCK); s.rect(38, -22, 264, 24, ROCK); s.rect(302, -22, 66, 24, ROCK_D); s.path('M-342 -10h306M38 -10h330', stroke=ROCK_D, sw=2.4, cap='butt')
        # ---- the tower
        s.rect(-68, -386, 136, 388, BRICK); s.rect(28, -386, 40, 388, BRICK_D); s.rect(-68, -386, 15, 388, BRICK_L); s.rect(56, -386, 12, 388, BRICK_DD)
        for v in (-312, -246, -152): s.rect(-68, v, 136, 5, '#ffd9bd'); s.rect(28, v, 40, 5, '#d99a96')
        s.rect(-34, -298, 62, 34, BRICK_D); s.path('M-34 -290h62M-34 -281h62M-34 -272h62', stroke=BRICK, sw=2.6, cap='butt')
        s.rect(-40, -372, 74, 54, TRIM); s.path(box(-34, -366, 17, 43) + box(-12, -366, 17, 43) + box(10, -366, 17, 43), LIT); s.path('M-34 -345h17M-12 -345h17M10 -345h17', stroke='#c9782a', sw=2.4, cap='butt')
        for cx in (-22, 14): window(cx, -162, 19, 72, True, True, 4.5)
        for cx in (-22, 14): window(cx, -98, 17, 42, cx > 0, False, 4)
        # entrance arch and steps
        s.path(arch(-4, 0, 86, 84), ROCK_L); s.path(arch(-4, 0, 58, 68), '#3f1a3a'); s.path(arch(-4, 0, 44, 58), '#ffbf4f'); s.path('M-4 0V-58M-26 -36H18', stroke='#8f3a2a', sw=4, cap='butt'); s.path('M-39 -42l-8 -3M-32 -62l-7 -6M-17 -76l-3 -8M9 -76l3 -8M24 -62l7 -6M31 -42l8 -3', stroke=ROCK_D, sw=3)
        for j, w in enumerate((60, 70, 80)): s.rect(-4 - w, -2 + j * 7, 2 * w, 7.4, ROCK_L); s.rect(-4 - w, 1.6 + j * 7, 2 * w, 3.8, ROCK_D)
        # cornice, parapet, pyramid roof
        s.rect(-68, -404, 136, 14, BRICK); s.rect(28, -404, 40, 14, BRICK_D); s.rect(-78, -392, 156, 13, TRIM); s.rect(28, -392, 50, 13, TRIM_D); s.path(''.join(box(-72 + i * 12.4, -379, 6, 5) for i in range(12)), TRIM_D)
        p = quad((-63, -404), (0, -596), (63, -404)); s.path(p, SLATE_L); s.poly([(0, -596), (63, -404), (22, -404)], SLATE_D); courses(p, -590, -404, 11, '#8fb0bf'); q = quad((0, -596), (63, -404), (22, -404)); courses(q, -590, -404, 11, '#5f83a0')
        s.poly([(-8, -586), (0, -628), (8, -586)], TRIM); s.poly([(0, -628), (8, -586), (2, -586)], TRIM_D); s.rect(-11, -589, 22, 6, TRIM, r=3)
        # gable with a round window, and little turrets with white points
        for cx in (-65, 65): s.rect(cx - 8, -446, 16, 53, BRICK if cx < 0 else BRICK_D); s.poly([(cx - 11, -445), (cx, -472), (cx + 11, -445)], TRIM); s.poly([(cx, -472), (cx + 11, -445), (cx + 3, -445)], TRIM_D)
        s.poly([(-31, -396), (-31, -432), (0, -466), (31, -432), (31, -396)], BRICK_L); s.poly([(0, -466), (31, -432), (31, -396), (14, -396)], BRICK_D); s.path('M-36 -429L0 -468L36 -429', stroke=TRIM, sw=7); s.path(arch(0, -400, 36, 40), TRIM); s.path(arch(0, -400, 26, 34), LIT); s.path('M0 -400V-434M-13 -414H13', stroke='#c9782a', sw=2.4, cap='butt')
        for cx in (-41, 41): s.rect(cx - 8, -446, 16, 53, BRICK_L if cx < 0 else BRICK); s.rect(cx + 2, -446, 6, 53, BRICK_D); s.poly([(cx - 11, -445), (cx, -472), (cx + 11, -445)], TRIM); s.poly([(cx, -472), (cx + 11, -445), (cx + 3, -445)], TRIM_D)
hall(400, 1562)
# ------------------------------------------------------------------ small plants and leaves, drawn once and reused
with symbol('tuft'):      # grass blades; takes the color of its use
    r = random.Random(2); s.raw('<path d="' + ''.join(f'M{q-4} 0Q{f1(q-2+b*.35)} {f1(-h*.55)} {f1(q+b)} {-h}Q{f1(q+4+b*.3)} {f1(-h*.5)} {q+4} 0Z' for q, b, h in ((-22, -34, 58), (-15, -22, 84), (-8, -8, 104), (0, 6, 96), (7, 20, 112), (14, 30, 82), (22, 42, 60))) + '"/>')
with symbol('plume'):     # feathery head of muhly grass, 100 high
    s.raw('<path d="' + ''.join(f'M0 0Q{f1(b*.25-w)} {f1(-h*.55)} {b} {-h}Q{f1(b*.5+w)} {f1(-h*.6)} 0 0Z' for b, h, w in ((-34, 74, 9), (-17, 92, 9), (2, 104, 10), (22, 94, 9), (40, 74, 9))) + '"/>')
with symbol('petals'): s.raw('<path d="' + ''.join(f'M0 0Q{f1(16*math.cos(a-.5))} {f1(16*math.sin(a-.5))} {f1(27*math.cos(a-.12))} {f1(27*math.sin(a-.12))}Q{f1(30*math.cos(a))} {f1(30*math.sin(a))} {f1(27*math.cos(a+.12))} {f1(27*math.sin(a+.12))}Q{f1(16*math.cos(a+.5))} {f1(16*math.sin(a+.5))} 0 0Z' for a in [i * math.pi / 4 + .2 for i in range(8)]) + '"/>')
with symbol('sun'):       # Porter's sunflower, it grows on Georgia granite in October
    use('petals', 2, 3, 1.03, 0, fill='#e8940f'); use('petals', 0, 0, 1, 0, fill='#ffd62e'); s.circle(1, 1.5, 9.5, '#b0560f'); s.circle(-.6, -.4, 8, '#e07f16'); s.path(ball(-3, -3, 1.7) + ball(2, -3, 1.7) + ball(-1, 2, 1.7) + ball(4, 2, 1.7), '#8a3a12')
with symbol('fern'):
    d = 'M-2.5 0Q-8 -56 16 -108Q-1 -56 2.5 0Z'
    for i in range(9):
        v = .10 + i * .095; x = 16 * v * v * 1.0 - 5 * math.sin(v * 3.1); y = -108 * v; z = 34 * (1 - v) ** .72 + 5
        for q in (-1, 1): d += f'M{f1(x)} {f1(y+4)}Q{f1(x+q*z*.5)} {f1(y-z*.52)} {f1(x+q*z)} {f1(y-z*.30)}Q{f1(x+q*z*.55)} {f1(y+z*.12)} {f1(x)} {f1(y+4)}Z'
    s.raw(f'<path d="{d}"/>')
with symbol('sprig'): s.raw('<path d="' + ''.join(f'M0 0Q{f1(h*math.sin(a-.55)*.6)} {f1(-h*math.cos(a-.55)*.6)} {f1(h*math.sin(a))} {f1(-h*math.cos(a))}Q{f1(h*math.sin(a+.55)*.6)} {f1(-h*math.cos(a+.55)*.6)} 0 0Z' for a, h in ((-1.25, 34), (-.75, 48), (-.25, 58), (.25, 54), (.75, 48), (1.25, 32))) + '"/>')
with symbol('oakleaf'): s.raw('<path d="M0 6C-3 -8 -6 -12 -14 -14C-24 -16 -26 -28 -14 -32C-28 -32 -34 -48 -18 -52C-30 -56 -30 -74 -14 -74C-16 -88 -8 -98 0 -100C8 -98 16 -88 14 -74C30 -74 30 -56 18 -52C34 -48 28 -32 14 -32C26 -28 24 -16 14 -14C6 -12 3 -8 0 6Z"/>')
with symbol('leaf'): s.raw('<path d="M0 0Q-13 -14 -9 -28Q-6 -38 0 -42Q6 -38 9 -28Q13 -14 0 0Z"/>')

# ------------------------------------------------------------------ light on the lawn
s.path(sm([(-20, 1576), (120, 1572), (300, 1590), (250, 1612), (60, 1606), (-20, 1614)], True), '#7fe0ae'); s.path(sm([(980, 1626), (1240, 1650), (1560, 1656), (1500, 1676), (1180, 1668)], True), '#7fe0ae')

# ------------------------------------------------------------------ tupelo trees in October red, with a hammock
CRIM, CORAL, FLAME = '#ea3350', '#ff6f5e', '#ff9a2e'
def tupelo(x, y, h, col, seed, trunk='#6d4350', drop=8):
    r = random.Random(f'tup{seed}'); w = h * .05; s.ellipse(x + h * .06, y - 1, h * .15, h * .02, '#3fa87d')
    s.path(f'M{f1(x-w*.8)} {f1(y)}Q{f1(x-w*.35)} {f1(y-h*.2)} {f1(x-w*.3)} {f1(y-h*.9)}H{f1(x+w*.3)}Q{f1(x+w*.35)} {f1(y-h*.2)} {f1(x+w*.8)} {f1(y)}Z', trunk); s.path(f'M{f1(x)} {f1(y)}Q{f1(x+w*.1)} {f1(y-h*.2)} {f1(x+w*.05)} {f1(y-h*.9)}H{f1(x+w*.3)}Q{f1(x+w*.35)} {f1(y-h*.2)} {f1(x+w*.8)} {f1(y)}Z', darken(trunk, .35))
    s.path(f'M{f1(x)} {f1(y-h*.30)}L{f1(x-h*.13)} {f1(y-h*.42)}M{f1(x)} {f1(y-h*.35)}L{f1(x+h*.13)} {f1(y-h*.46)}', stroke=trunk, sw=f1(w * .42))
    T = [(-.10, -.50, .13, .085), (.10, -.52, .13, .085), (0, -.70, .12, .085), (-.17, -.415, .095, .062), (.18, -.43, .09, .062), (0, -.90, .062, .062), (-.045, -.80, .085, .07), (.055, -.78, .08, .07), (-.10, -.655, .105, .075), (.10, -.65, .105, .075), (.015, -.555, .12, .085), (-.09, -.445, .105, .07), (.085, -.435, .11, .07)]
    crown([(x + (a + r.uniform(-.012, .012)) * h, y + (b + r.uniform(-.01, .01)) * h, c * h, d * h) for a, b, c, d in T], col, f't{seed}', n=9, front=8, hi=.4, glow='#ffd2a0')
    for _ in range(drop): use('leaf', x + r.uniform(-.27, .27) * h, y - h * r.uniform(.05, .38), h / 1000, r.uniform(0, 360), fill=r.choice([col, lighten(col, .2)]))
tupelo(22, 1622, 268, FLAME, 9, drop=0); tupelo(812, 1606, 236, CORAL, 2, drop=0); tupelo(1480, 1690, 206, FLAME, 3, drop=0)

# ------------------------------------------------------------------ path, wooden bridge, lamps and walkers
def ribbon(p, w, col): s.path(strip([(x, y - q / 2) for (x, y), q in zip(p, w)], [(x, y + q / 2) for (x, y), q in zip(p, w)]), col)
way = [(440, 1592), (520, 1602), (600, 1614), (720, 1634), (860, 1656), (1040, 1678), (1280, 1694), (1500, 1700), (1740, 1706)]; ww = [8, 19, 23, 26, 29, 32, 35, 38, 41]
s.ellipse(398, 1592, 132, 15, '#3fa87d'); ribbon(off(way, 0, 6), ww, '#3fa87d'); s.ellipse(396, 1588, 130, 14, '#ffeccb'); ribbon(way, ww, '#ffeccb')
s.path('M628 1636C660 1672 760 1712 872 1706C930 1704 950 1690 946 1672L900 1650L640 1616Z', '#178a8c'); s.path('M690 1668H760M742 1684H846M800 1668H880M850 1692H910', stroke='#8ff0d8', sw=5)
for x, y in ((664, 1640), (760, 1656), (872, 1674)): s.rect(x - 6, y, 12, 32, '#5a2f3a')
s.path('M620 1606L922 1654V1672L620 1623Z', '#d39463'); s.path('M620 1606L922 1654V1660L620 1611Z', '#ffd3a0'); s.path('M620 1623L922 1672V1684L620 1633Z', '#6b3a3f'); s.path(''.join(f'M{x} {f1(1609+(x-620)*.159)}l4 18' for x in range(636, 920, 19)), stroke='#a5684a', sw=2.6)
def lamp(x, y, h):
    s.rect(x - 2.6, y - h, 5.2, h, '#0c3f4a'); s.rect(x - 6, y - 12, 12, 12, '#0c3f4a', r=2); s.poly([(x - 8, y - h), (x + 8, y - h), (x + 11, y - h - 20), (x - 11, y - h - 20)], '#ffe58a'); s.path(f'M{x-8} {y-h}L{x-11} {y-h-20}M{x+8} {y-h}L{x+11} {y-h-20}M{x} {y-h}V{y-h-20}', stroke='#0c3f4a', sw=2.4); s.poly([(x - 14, y - h - 19), (x, y - h - 32), (x + 14, y - h - 19)], '#0c3f4a')
def walker(x, y, h, shirt, pants, skin, hair, bag, d=1, long_=False):
    """small student with a backpack, walking"""
    with s.at(x, y, h / 100, 0, d < 0):
        s.path('M-4 -40L-14 -20L-20 -2', stroke=darken(pants, .25), sw=11); s.path('M3 -40L12 -22L14 -2', stroke=pants, sw=11); s.path('M-24 0h12M10 0h13', stroke='#ffffff', sw=6)
        s.path('M-27 -72q-4 18 2 32h16v-34Z', bag); s.path('M-13 -44C-17 -62 -15 -78 0 -79C14 -78 15 -62 12 -40Q0 -36 -13 -44Z', shirt); s.path('M2 -70L12 -54L23 -50', stroke=darken(shirt, .16), sw=8); s.circle(25, -49, 4.4, skin)
        s.rect(-3.5, -84, 8, 9, darken(skin, .15)); s.circle(1.5, -92, 11.5, skin); s.path('M-11 -88C-15 -108 8 -112 14 -98C6 -99 0 -98 -3 -90Q-7 -84 -11 -88Z', hair)
        if long_: s.path('M-11 -96C-20 -86 -16 -72 -20 -66C-8 -66 -4 -76 -4 -90Z', hair)
lamp(604, 1610, 78)
walker(700, 1628, 74, '#ff9f1c', '#2c4a9a', SKIN[0], '#2a1420', '#7a3fb8', 1)
walker(800, 1644, 78, '#ffffff', '#b23a70', SKIN[1], '#8a3a22', '#2ec4b6', -1, True); walker(838, 1650, 82, '#ffd62e', '#1c4f86', SKIN[3], '#1d1238', '#e8364f', -1)

# hammock between two big tupelos
hx0, hx1, hy = 1012, 1300, 1700
for x, y, w in ((hx0, 1806, 90), (hx1, 1814, 90)): s.ellipse(x + 26, y - 14, w, 13, '#3fae83')
tupelo(hx0, 1806, 440, CRIM, 4); tupelo(hx1, 1814, 392, CRIM, 5)
# hammock: ropes, spreader bars, striped cloth, and a student with a book
H0 = f'M{hx0+58} {hy+8}C{hx0+96} {hy+78} {hx1-96} {hy+80} {hx1-58} {hy+10}L{hx1-56} {hy+38}C{hx1-96} {hy+126} {hx0+96} {hy+124} {hx0+56} {hy+36}Z'
s.path(''.join(f'M{hx0+6} {hy-14}L{hx0+58} {hy+q}M{hx1-6} {hy-12}L{hx1-58} {hy+q+2}' for q in (8, 15, 22, 29, 36)), stroke='#fff3dc', sw=2.6)
hc = s.clip(f'<path d="{H0}"/>')
def reader(x, y, k=1):
    with s.at(x, y, k):
        s.path('M-6 2Q30 6 52 -28Q70 -2 98 2', stroke='#2f63cf', sw=21); s.path('M97 -10q20 -4 21 9q0 9 -10 9h-14Z', '#ffffff'); s.path('M97 8h14q7 0 7 -8', stroke='#ff6f91', sw=5)
        s.path('M-64 -36C-40 -44 -6 -28 8 -8L0 16C-30 20 -60 8 -72 -10Z', '#ff9f1c')
        s.path('M-70 -40C-92 -34 -108 -44 -104 -64C-100 -84 -72 -88 -62 -70C-56 -56 -58 -46 -70 -40Z', '#3a1c2a'); s.circle(-74, -58, 18, SKIN[4]); s.path('M-93 -60C-94 -82 -64 -88 -56 -68C-66 -72 -80 -70 -82 -54Q-88 -48 -93 -60Z', '#3a1c2a'); s.ellipse(-68, -58, 2.6, 4, '#3a1c2a'); s.path('M-72 -49q5 4 9 0', stroke='#8a3a4a', sw=3)
        s.path('M-46 -26Q-26 -16 -16 -44', stroke='#e07f16', sw=11); s.circle(-16, -48, 6.5, SKIN[4]); s.poly([(-28, -88), (-9, -84), (-5, -50), (-24, -54)], '#1fae9c'); s.poly([(-28, -88), (-35, -82), (-31, -50), (-24, -54)], '#fffaf0')
s.path(f'M{hx0+57} {hy+4}V{hy+42}', stroke='#8a4b3a', sw=7); reader((hx0 + hx1) / 2 + 2, hy + 64, 1.02)
s.path(H0, '#fff3dc'); s.raw(f'<g clip-path="{hc}">'); s.path(''.join(f'M{hx0+66+i*27} {hy-10}q{(3-i)*2.4:.1f} 70 0 150' for i in range(7)), stroke='#2ec4b6', sw=10, cap='butt'); s.path(f'M{hx0+50} {hy+40}C{hx0+96} {hy+102} {hx1-96} {hy+104} {hx1-50} {hy+40}V{hy+140}H{hx0+50}Z', '#b23a70', opacity=.32); s.raw('</g>')
s.path(f'M{hx1-57} {hy+6}V{hy+44}', stroke='#8a4b3a', sw=7)

# ------------------------------------------------------------------ the pink meadow: muhly grass in bloom
def meadow(edge, fill, n, k, cols, seed, x0=880, x1=1740, depth=60):
    """a band of grass: feathery along its top edge, with more plumes scattered over it"""
    r = random.Random(seed); at = lambda x: next(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(edge, edge[1:]) if a[0] <= x <= b[0])
    q = (x1 - x0) / n
    for i in range(n): x = x0 + q * (i + r.uniform(.1, .9)); use('plume', x, at(x) + 14 * k * 2, k * r.uniform(.8, 1.15), r.uniform(-8, 18), fill=fill)
    s.path(sm(edge) + 'V2204H560Z', fill); P = [(x0 + r.random() * (x1 - x0), r.random()) for _ in range(int(n * 1.3))]
    for x, v in sorted(P, key=lambda p: p[1]): use('plume', x, at(x) + (26 + depth * v) * (k / .5), k * r.uniform(.7, 1.0), r.uniform(-10, 20), fill=r.choice(cols))
meadow([(560, 1700), (860, 1722), (1010, 1782), (1160, 1800), (1380, 1804), (1580, 1790), (1741, 1784)], '#ffb3c3', 54, .46, ['#ffd0d9', '#ff9db4', '#ffc6d1'], 41, 760, depth=38)
meadow([(560, 1800), (900, 1822), (1160, 1842), (1420, 1846), (1600, 1836), (1741, 1830)], '#ff8fab', 38, .56, ['#ffb0c2', '#f2688f', '#ffc3cf'], 42, 1000, depth=40)
meadow([(560, 1880), (1000, 1886), (1240, 1900), (1500, 1900), (1741, 1890)], '#f0648d', 30, .68, ['#ff9db4', '#d64c7d', '#ffb0c2'], 43, 1120, depth=46)


# ------------------------------------------------------------------ near lawn, darker in the shade of the oak
s.path(sm([(1000, 1812), (1120, 1800), (1210, 1820), (1262, 1880), (1330, 1950), (1520, 1990), (1741, 1996)]) + 'V2204H900V1812Z', '#46bd89'); s.path(sm([(1120, 1800), (1210, 1820), (1262, 1880), (1330, 1950), (1520, 1990), (1741, 1996)]), stroke='#a5efc0', sw=7)
s.path(sm([(1290, 2050), (1400, 1998), (1560, 1986), (1741, 1994), (1741, 2204), (1380, 2204)], True), '#2a9673')

# ------------------------------------------------------------------ big oak on the right: trunk, limb and crown, with a barred owl
OAK, OAK_L, OAK_D = '#7a4a44', '#b0725a', '#472a3f'
s.path('M1478 2064C1540 2036 1590 1960 1583 1800C1577 1690 1590 1560 1566 1470C1540 1444 1452 1448 1404 1440C1376 1436 1354 1426 1336 1408C1360 1416 1382 1420 1404 1417C1450 1413 1500 1404 1556 1398C1560 1340 1540 1280 1500 1230L1530 1220C1570 1270 1600 1310 1612 1350C1630 1300 1660 1260 1720 1220V2090C1690 2084 1676 2056 1658 2050C1640 2058 1640 2092 1612 2096C1604 2070 1590 2052 1566 2054C1540 2058 1510 2072 1478 2064Z', OAK)
s.path('M1650 2052C1668 1900 1650 1780 1656 1660C1660 1560 1650 1460 1640 1400C1660 1340 1690 1300 1720 1270V2090C1690 2084 1672 2062 1650 2052Z', OAK_D)
s.path('M1404 1440C1452 1448 1540 1444 1566 1470C1572 1500 1574 1530 1575 1560C1560 1500 1520 1470 1470 1462C1440 1456 1420 1449 1404 1440Z', OAK_D)
s.path('M1600 1990C1618 1900 1602 1800 1602 1700M1622 1960C1640 1860 1620 1740 1626 1600M1592 1640C1602 1560 1594 1500 1598 1450M1420 1428C1462 1430 1510 1420 1552 1415', stroke=OAK_L, sw=7); s.path('M1492 2060C1556 2030 1592 1950 1585 1800C1579 1690 1592 1560 1568 1470', stroke=OAK_L, sw=7)
s.path('M1690 1720q-14 40 4 84M1684 1560q-8 40 6 70M1630 1520q10 26 2 58', stroke='#2f1a30', sw=7)
oakB = [(1640, 1080, 96, 78), (1560, 1080, 84, 66), (1690, 1180, 110, 96), (1460, 1160, 78, 66), (1650, 1330, 96, 74), (1400, 1230, 66, 52), (1720, 1300, 90, 90), (1352, 1286, 46, 36), (1545, 1170, 104, 84), (1450, 1262, 76, 52), (1655, 1235, 100, 84), (1555, 1290, 88, 58), (1384, 1290, 54, 38), (1500, 1120, 62, 50), (1610, 1130, 70, 56)]
r = random.Random(77)
for x, y, a in ((1320, 1304, 205), (1344, 1318, 185), (1376, 1326, 172), (1500, 1330, 190), (1530, 1346, 170), (1566, 1350, 192), (1326, 1262, 255), (1352, 1236, 285), (1386, 1196, 300)):
    use('oakleaf', x, y, r.uniform(.40, .52), a + r.uniform(-12, 12), fill=r.choice(['#14745f', '#1a8a6c', '#2fae7f']))
crown(oakB, '#1f9e79', 'oak', n=13, front=7, hi=.36, marks=1)
for x, y, a in ((1640, 1300, 170), (1500, 1206, 205), (1690, 1250, 200)): use('oakleaf', x, y, r.uniform(.42, .5), a + r.uniform(-14, 14), fill='#58cc9b')
def owl(x, y, k=1):
    B1, B2, C1, C2 = '#9a6a4f', '#6b4240', '#fff0d8', '#e6c9a8'
    with s.at(x, y, k):
        s.path('M-20 -6L-15 46Q0 54 15 46L20 -6Z', B2); s.path('M-17 14h34M-16 28h32M-14 40h28', stroke=C2, sw=5, cap='butt')
        s.path('M-54 -112C-66 -52 -46 -2 0 0C46 -2 66 -52 54 -112Z', C1); s.path('M16 -2C52 -10 62 -58 54 -112H34C44 -62 38 -22 16 -2Z', C2); s.path('M-26 -62v16M-9 -58v18M9 -58v18M26 -62v16M-18 -36v14M0 -34v16M18 -36v14', stroke=B1, sw=6.5)
        s.path('M-52 -116C-80 -78 -76 -28 -40 -4C-34 -34 -36 -74 -42 -104Z', B1); s.path('M52 -116C80 -78 76 -28 40 -4C34 -34 36 -74 42 -104Z', B2); s.path('M-62 -78l12 -4M-62 -60l14 -3M-58 -42l14 -2M-52 -26l10 -1', stroke=C2, sw=5); s.path('M62 -78l-12 -4M62 -60l-14 -3M58 -42l-14 -2', stroke=B1, sw=5)
        s.path('M-46 -102Q0 -76 46 -102Q46 -90 40 -84Q0 -58 -40 -84Q-46 -90 -46 -102Z', B1); s.path('M-40 -88Q0 -64 40 -88', stroke=C1, sw=4.5)
        s.path('M-60 -138C-64 -186 -32 -204 0 -204C32 -204 64 -186 60 -138C58 -106 30 -90 0 -90C-30 -90 -58 -106 -60 -138Z', B1); s.path('M8 -204C40 -202 64 -184 60 -138C58 -108 32 -92 6 -90C40 -108 50 -160 8 -204Z', B2); s.path('M-34 -186l8 6M-12 -196l3 9M12 -196l-3 9M34 -186l-8 6', stroke=C1, sw=5)
        for q in (-1, 1): s.ellipse(q * 26, -138, 29, 33, C1); s.path(f'M{q*26-20} -138a20 24 0 1 0 40 0a20 24 0 1 0 -40 0Z', stroke='#d3a783', sw=3.6); s.ellipse(q * 24 - 3, -136, 12.5, 14, '#2a1420'); s.circle(q * 24 - 7, -141, 4.2, '#ffffff')
        s.path('M-9 -130Q0 -138 9 -130Q8 -116 0 -108Q-8 -116 -9 -130Z', '#ffb52e'); s.path('M0 -134Q8 -134 9 -130Q8 -116 0 -108Z', '#e08a1a')
        for q in (-22, 14): s.path(f'M{q} -4v12M{q+6} -4v14M{q+12} -4v12', stroke='#ffb52e', sw=6)
owl(1440, 1426, .9)

# ------------------------------------------------------------------ granite outcrop
def rock(x, y, w, h, seed=0, flip=False, crack=True):
    """faceted boulder; x,y = its bottom left corner. Pale top, light left, mid front, dark right."""
    r = random.Random(f'rock{seed}'); q = lambda a, b, m=.035: (x + w * ((1 - a if flip else a) + r.uniform(-m, m)), y - h * (b + r.uniform(-m, m)))
    a, b, c, d, e, f, g = q(0, 0, 0), q(.03, .52), q(.2, .87), q(.5, 1), q(.8, .87), q(.98, .46), q(1, 0, 0); r1, r2, m1, m2 = q(.27, .60), q(.68, .63), q(.36, 0, .01), q(.72, 0, .01)
    lt, dk = '#e9dfeb', ROCK_D
    F = [((a, b, r1, m1), dk if flip else lt), ((m1, r1, r2, m2), ROCK), ((m2, r2, e, f, g), lt if flip else dk), ((b, c, d, e, r2, r1), ROCK_L)]
    s.path(quad(a, b, c, d, e, f, g), ROCK, ROCK, 7)
    for p, col in F: s.path(quad(*p), col, col, 2.5)
    s.path(quad(b, r1, r2, e)[:-1], stroke='#fffaf4', sw=4)
    if crack: s.path(f'M{f1((r1[0]+r2[0])/2)} {f1((r1[1]+r2[1])/2+4)}l{f1(w*r.uniform(-.05,.05))} {f1(h*.15)}l{f1(w*r.uniform(-.06,.06))} {f1(h*r.uniform(.08,.14))}l{f1(w*r.uniform(-.04,.04))} {f1(h*r.uniform(.05,.14))}', stroke=ROCK_D, sw=4); s.path(''.join(ball(x + w * r.uniform(.12, .68), y - h * r.uniform(.05, .5), r.uniform(1.8, 3.4)) for _ in range(6)), '#f7eeea'); s.path(''.join(ball(x + w * r.uniform(.12, .68), y - h * r.uniform(.05, .5), r.uniform(1.6, 3)) for _ in range(6)), ROCK_D)
top = [(-20, 1724), (60, 1700), (150, 1678), (250, 1664), (360, 1656), (470, 1646), (560, 1656), (640, 1680), (720, 1716), (830, 1758), (960, 1790), (1080, 1798), (1160, 1806), (1172, 1850), (1130, 1930), (1080, 2010), (1020, 2090), (980, 2204), (-20, 2204)]
s.path(quad(*top), ROCK_D, ROCK_D, 8)
for a in ((-30, 1880, 200, 196, 1), (120, 1800, 180, 146, 2, True), (262, 1790, 170, 140, 3), (400, 1740, 150, 100, 4), (500, 1790, 190, 128, 5, True), (30, 2010, 260, 180, 6)): rock(*a, crack=False)
for a in ((560, 1900, 220, 150, 7), (700, 1930, 210, 130, 8, True), (860, 1950, 200, 116, 9), (640, 2080, 220, 130, 11), (820, 2100, 200, 130, 12, True), (1024, 1994, 200, 186, 10, True), (964, 2130, 180, 150, 13)): rock(*a, crack=False)

# ------------------------------------------------------------------ three yellow slides
A = [(-20, 1858), (100, 1860), (212, 1898), (390, 1990), (560, 2076), (700, 2128), (830, 2148), (936, 2148)]
B = [(236, 1742), (314, 1744), (410, 1776), (562, 1852), (716, 1924), (852, 1966), (970, 1980), (1050, 1980)]
C = [(446, 1694), (518, 1696), (606, 1722), (742, 1778), (880, 1820), (990, 1838), (1080, 1842), (1140, 1842)]
TAPER = (1, 1, 1, 1, 1, .92, .74, .46)
def lip(N, dx, dy): (x, y) = N[-1]; return f'Q{f1(x+dx+30)} {f1(y+dy*.30)} {f1(x)} {f1(y)}'
def slide_back(N, dx, dy, wall):
    """far wall and bed; N = near edge, (dx, dy) = step to the far edge"""
    F = off(N, dx, dy); low = [(x, y - dy * .36 * q) for (x, y), q in zip(F, TAPER)]; x, y = N[-1]
    E = (x + dx * 1.5, y + dy * .1); s.path(strip([(a, b + wall * .7 * q) for (a, b), q in zip(N, TAPER)] + [E], [(a - 8, b + wall * q + 22) for (a, b), q in zip(N, TAPER)] + [E]), ROCK_DD, opacity=.6)
    s.path(sm(F) + lip(N, dx, dy) + 'L' + sm(N[::-1])[1:] + 'Z', '#ffcb24'); s.path(strip(F, low), '#f59b0f')
    g0, g1 = off(N[2:6], dx * .46, dy * .46), off(N[2:6], dx * .22, dy * .22); g1[0] = g0[0]; g1[-1] = g0[-1]; s.path(strip(g0, g1), '#ffe680')
    s.path(sm(F), stroke='#ffe98a', sw=10)
def slide_front(N, wall, dx, dy):
    x, y = N[-1]; e = wall * TAPER[-1]; s.path(strip(N, [(a, b + wall * q) for (a, b), q in zip(N, TAPER)]), '#d9790b')
    s.path(f'M{f1(x+dx)} {f1(y+dy)}{lip(N, dx, dy)}V{f1(y+e)}Q{f1(x+dx+34)} {f1(y+dy*.30+e)} {f1(x+dx)} {f1(y+dy+4)}Z', '#b85f0c'); s.path(sm(N), stroke='#fff0a8', sw=12); s.path(f'M{f1(x+dx)} {f1(y+dy)}{lip(N, dx, dy)}', stroke='#fff0a8', sw=9)
slide_back(C, 38, -54, 26); slide_front(C, 26, 38, -54)
for x, y, k, a, c in ((690, 1826, .85, -8, LEAF_D), (716, 1832, .7, 12, LEAF)): use('sprig', x, y, k, a, fill=c)
slide_back(B, 46, -70, 34)
def slider(x, y, k, rot, skin, shirt, pants, hair):
    """a friend on the next slide, arms up"""
    dk = darken(skin, .18)
    with s.at(x, y, k, rot):
        s.path('M-52 -128C-78 -120 -88 -96 -112 -92C-100 -84 -88 -86 -80 -90C-88 -78 -100 -76 -106 -70C-84 -62 -56 -76 -42 -98Z', hair)
        s.path('M-22 -72Q-56 -96 -58 -150', stroke=darken(shirt, .16), sw=19); s.path('M-57 -128L-58 -154', stroke=skin, sw=13); s.circle(-58, -160, 10.5, skin)
        s.path('M10 -14Q58 -44 104 4', stroke=darken(pants, .22), sw=25); s.path('M94 16Q90 -6 104 -18Q120 -24 124 -8L122 18Q108 26 94 16Z', '#ffffff')
        s.path('M-34 -4C-40 -44 -38 -78 -8 -84C26 -86 38 -58 34 0Z', shirt); s.path('M14 -82C34 -72 38 -44 34 0H12C20 -28 22 -56 14 -82Z', darken(shirt, .16))
        s.path('M-36 -18C-20 -8 14 -8 33 -18L62 -4C38 0 28 14 2 14C-16 14 -30 10 -38 6Z', pants); s.path('M-4 -3Q56 -30 96 20', stroke=pants, sw=27); s.path('M84 32Q82 10 96 -2Q112 -8 116 8L114 34Q100 42 84 32Z', '#ffffff'); s.path('M112 -6Q122 8 114 34', stroke='#ff6f91', sw=6)
        s.rect(-8, -98, 18, 20, dk); s.circle(2, -122, 33, skin); s.path('M-32 -116C-42 -160 -6 -168 14 -160C34 -154 38 -136 34 -122C22 -128 12 -136 4 -146C-4 -132 -18 -126 -24 -108Z', hair)
        s.ellipse(8, -124, 3.8, 5.6, NIGHT); s.ellipse(25, -122, 3.6, 5.4, NIGHT); s.path('M2 -136q6 -5 12 -1M21 -135q6 -3 10 1', stroke=hair, sw=3.4); s.path('M4 -109q12 3 23 0q-2 13 -12 13t-11 -13Z', '#7a1f4a'); s.path('M9 -99q6 -4 12 0q-6 4 -12 0Z', '#ff8fa8'); s.ellipse(-3, -110, 5.5, 3.6, '#ff8f8f', opacity=.75)
        s.path('M24 -72Q58 -92 62 -150', stroke=shirt, sw=19); s.path('M61 -128L62 -154', stroke=skin, sw=13); s.circle(62, -160, 10.5, skin)
slider(846, 1938, .98, 8, SKIN[2], '#ffffff', '#7a3fb8', '#3a1c2a')
slide_front(B, 34, 46, -70)
for x, y, k, a, c in ((606, 1966, 1.0, -6, LEAF_D), (640, 1974, .8, 10, LEAF), (806, 2046, .9, -4, LEAF_D), (836, 2050, .75, 12, LEAF)): use('sprig', x, y, k, a, fill=c)
slide_back(A, 62, -98, 48)

# ------------------------------------------------------------------ Chip whooshes down in a gold and white cap
CX, CY, CS, CR = 440, 1888, 264, 6
BLUE = s.c.d; K = CS / 200
s.path('M236 1850l-86 -40M224 1890l-70 -34M250 1812l-60 -26', stroke='#fff6c9', sw=9)
def sneaker(x, y, rot):
    with s.at(x, y, K, rot):
        s.path('M-22 22C-28 2 -26 -22 -16 -32C-8 -40 4 -44 14 -44C26 -44 30 -32 30 -20C32 0 30 18 24 26C10 34 -10 32 -22 22Z', '#ffffff'); s.path('M12 -44C30 -46 36 -34 37 -18C38 2 36 20 28 28L18 28C28 10 26 -26 12 -44Z', '#ff6f91'); s.path('M-16 -30Q-6 -18 -22 0', stroke='#d9d3ee', sw=5); s.path('M-10 -20l14 6M-14 -8l16 5M-16 4l16 3', stroke='#ff6f91', sw=4.5)
for x0, y0, x1, y1, x2, y2 in ((520, 1986, 610, 1964, 682, 2018), (500, 2010, 576, 1996, 640, 2052)): s.path(f'M{x0} {y0}Q{x1} {y1} {x2} {y2}', stroke=darken(BLUE, .12), sw=17 * K); sneaker(x2 + 14, y2 + 6, 27)
n0 = len(s.out); s.chip(CX, CY, CS, pose='cheer', mood='joy', color=BLUE, shadow=False, rotate=CR, look=(3, 1))
if 'M-38 96' in s.out[n0 + 1] and 'M38 96' in s.out[n0 + 4]: del s.out[n0 + 1:n0 + 7]      # Chip sits, so the kit's standing legs go
with s.at(CX, CY, K, CR):
    s.path('M-82 -98C-86 -158 -42 -180 2 -180C46 -180 86 -158 82 -98Q0 -84 -82 -98Z', '#fffdf6'); s.path('M14 -180C54 -176 86 -152 82 -98Q66 -94 48 -92C54 -126 44 -158 14 -180Z', '#d9d3ee'); s.path('M-28 -177C-48 -152 -54 -124 -52 -92M30 -177C44 -152 50 -126 48 -92', stroke='#c9c0e6', sw=4); s.circle(1, -181, 9, GOLD); s.path('M4 -190a9 9 0 0 1 0 18a14 14 0 0 0 0 -18Z', AMBER)
    s.path('M-85 -112Q0 -94 85 -112L83 -92Q0 -76 -83 -92Z', GOLD)
    s.path('M-4 -85C34 -86 66 -96 85 -112C112 -121 146 -114 157 -97C160 -86 150 -80 138 -81C96 -86 46 -74 -4 -85Z', GOLD); s.path('M-4 -85C44 -80 94 -96 142 -91C150 -90 156 -92 157 -97C162 -84 152 -74 138 -74C96 -78 40 -64 -4 -85Z', AMBER); s.path('M66 -99C88 -108 116 -110 138 -102', stroke='#ffe98a', sw=5)
s.glove(*s.hands(CX, CY, CS, 'cheer', rotate=CR)[1], CS)
slide_front(A, 48, 62, -98)

# ------------------------------------------------------------------ boulders in front, ferns and Porter's sunflowers
s.path(quad((-20, 1905), (100, 1907), (212, 1945), (390, 2037), (560, 2123), (680, 2170), (760, 2204), (-20, 2204)), ROCK_D)
for a in ((-60, 2120, 230, 206, 21), (110, 2150, 210, 176, 22, True), (270, 2190, 230, 128, 23), (-40, 2216, 240, 140, 24), (460, 2216, 210, 96, 25, True)): rock(*a)

def daisies(x0, x1, y0, y1, base, n, k0, k1, seed, stem='#1c7a5c'):
    """a clump of Porter's sunflowers: stems, small leaves, flower heads (the far ones first)"""
    r = random.Random(seed); H = []; gap = 41 * k1
    while len(H) < n:           # keep every flower heart clear of its neighbours' petals
        p = (r.uniform(x0, x1), r.uniform(y0, y1)); gap *= .998
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > gap for q in H): H.append(p)
    H.sort(key=lambda p: p[1]); d = ''
    for x, y in H: g = x + (x0 + x1 - 2 * x) * .12; d += f'M{f1(g)} {base}Q{f1(g)} {f1((y+base)/2)} {f1(x)} {f1(y)}'
    s.path(d, stroke=stem, sw=6)
    for x, y in H:
        for q in (-1, 1): use('leaf', x + (x0 + x1 - 2 * x) * .06, y + (base - y) * r.uniform(.35, .75), .8 * k0, q * r.uniform(50, 85), fill=LEAF if q < 0 else LEAF_D)
    for x, y in H: use('sun', x, y, k0 + (k1 - k0) * (y - y0) / max(1, y1 - y0), r.uniform(-20, 20))

# ------------------------------------------------------------------ red fox resting in the shade of the oak
for x, y, k, a, c in ((1300, 1990, 1.05, -34, LEAF_D), (1530, 1992, 1.15, 30, LEAF_D), (1350, 1984, 1.25, -14, LEAF_DD), (1490, 1980, 1.35, 12, LEAF_DD), (1420, 1976, 1.4, -2, LEAF_D), (1386, 1984, 1.05, -26, LEAF), (1460, 1984, 1.05, 24, LEAF)): use('fern', x, y, k, a, fill=c)
for x, y, k, a, c in ((1118, 2002, 1.0, -10, LEAF_D), (1160, 2008, 1.15, 4, LEAF), (1206, 2006, 1.0, 12, LEAF_D), (1236, 2012, .8, 0, LEAF)): use('sprig', x, y, k, a, fill=c)
rock(1560, 2110, 110, 76, 33); rock(1216, 2100, 400, 150, 31); s.path(quad((1232, 2010), (1300, 1966), (1420, 1950), (1540, 1962), (1606, 2006), (1500, 2024), (1330, 2026)), ROCK_L, ROCK_L, 4)
def fox(x, y, k=1):
    F1, F2, F3, W, DK = '#f57c33', '#d9582a', '#ff9d50', '#fff2de', '#4a2230'
    with s.at(x, y, k):
        s.ellipse(8, 2, 158, 12, ROCK_D, opacity=.8)
        s.path('M-50 -26C-70 -16 -92 -14 -112 -14C-126 -14 -128 0 -114 1H-40Z', F2); s.path('M-100 -14h-12C-126 -14 -128 0 -114 1H-98Z', '#36182a')
        s.path('M-66 -76C-36 -104 30 -114 80 -100C128 -84 150 -44 140 -10C132 6 40 4 -40 3C-74 3 -88 -20 -84 -46Z', F1); s.path('M30 -108C48 -108 64 -105 80 -100C128 -84 150 -44 140 -10C134 2 90 4 40 4C100 -8 112 -70 30 -108Z', F2)
        s.path('M52 0C34 -40 56 -78 94 -72C128 -64 138 -30 128 0Z', F1); s.path('M52 0C34 -40 56 -78 94 -72', stroke=F2, sw=6); s.path('M66 -58Q80 -70 98 -66', stroke=F3, sw=7); s.path('M-40 -92Q0 -106 40 -102', stroke=F3, sw=8)
        s.path('M-40 -34C-60 -16 -92 -10 -126 -10C-142 -10 -144 6 -128 7H-34C-20 0 -26 -24 -40 -34Z', F1); s.path('M-104 -11C-112 -10 -120 -10 -126 -10C-142 -10 -144 6 -128 7H-100Z', DK)
        s.path('M-88 -74C-104 -46 -92 -20 -64 -14C-48 -32 -46 -58 -54 -80Z', W); s.path('M-84 -44l8 16M-72 -50l5 18M-60 -52l1 16', stroke='#ecc9ab', sw=4)
        # tail wrapped to the front
        s.path('M126 -30C168 -34 176 10 126 12C84 16 40 14 -2 -8C22 -30 62 -30 88 -20C104 -14 116 -24 126 -30Z', F3); s.path('M126 -30C168 -34 176 10 126 12C84 16 40 14 -2 -8C40 4 100 4 122 -8Q136 -18 126 -30Z', F1); s.path('M-2 -8C8 -18 20 -24 34 -27C24 -16 30 -2 44 10C28 8 12 0 -2 -8Z', W)
        with s.at(-92, -112, 1.06, -7):
            s.path('M-44 -16L-56 -74L-10 -44Z', F1); s.path('M-41 -28L-49 -60L-22 -44Z', DK); s.path('M44 -16L56 -74L10 -44Z', F2); s.path('M41 -28L49 -60L22 -44Z', DK)
            s.path('M-50 -10C-48 -40 -24 -52 0 -52C24 -52 48 -40 50 -10C46 12 20 24 9 40C4 46 -4 46 -9 40C-20 24 -46 12 -50 -10Z', F1); s.path('M8 -52C30 -49 48 -38 50 -10C46 12 20 24 9 40C20 8 24 -22 8 -52Z', F2)
            s.path('M-50 -10C-36 -14 -20 0 -8 18L0 22L8 18C20 0 36 -14 50 -10C46 12 20 24 9 40C4 46 -4 46 -9 40C-20 24 -46 12 -50 -10Z', W); s.path('M8 18C20 0 36 -14 50 -10C46 12 20 24 9 40Q6 44 2 44Z', '#ecc9ab')
            s.ellipse(0, 37, 8.5, 6.5, '#2a1420'); s.circle(-3, 35, 2.2, '#ffffff'); s.path('M0 44q-5 7 -12 4', stroke='#8a3f3a', sw=3.4)
            for q in (-1, 1): s.ellipse(q * 20 - 2, -8, 6.2, 8, '#2a1420'); s.circle(q * 20 - 4.4, -11, 2.4, '#ffffff')
fox(1414, 2002, .98)

# ------------------------------------------------------------------ red tailed hawk, circling
def hawk(x, y, k=1, rot=0):
    C1, C2, B1, B2 = '#ffe9cc', '#e9c7a0', '#9a5540', '#6b3440'
    with s.at(x, y, k, rot):
        s.path('M-10 32L-28 74Q0 86 28 74L10 32Z', '#ef5a35'); s.path('M2 34L10 32L28 74Q16 80 2 82Z', '#c23a34'); s.path('M-25 66Q0 77 25 66', stroke='#6b2434', sw=4); s.path('M-12 38L-15 64M0 40V68M12 38L15 64', stroke='#b03030', sw=2.6)
        for q in (-1, 1):
            P = lambda d: re_flip(d, q)
            s.path(P('M8 -18C34 -44 70 -50 100 -42L138 -26L121 -22L141 -8L122 -7L138 9L118 6L126 23L104 15C78 24 44 22 10 16Z'), C1 if q < 0 else C2)
            s.path(P('M8 -18C34 -44 70 -50 100 -42L118 -34C86 -34 50 -24 10 -2Z'), B1 if q < 0 else B2); s.path(P('M104 -40L138 -26L121 -22L141 -8L122 -7L138 9L118 6L126 23L104 15C112 -4 112 -22 104 -40Z'), B2 if q > 0 else darken(B1, .3))
            s.path(P('M92 14Q58 8 22 10M94 2Q60 -4 26 0'), stroke='#cf9f7a', sw=4)
        s.path('M0 -36C14 -32 19 -8 15 14C11 32 5 40 0 42C-5 40 -11 32 -15 14C-19 -8 -14 -32 0 -36Z', '#fff4e0'); s.path('M4 -35C15 -30 19 -8 15 14C11 32 5 40 0 42C10 20 12 -14 4 -35Z', C2); s.path('M-9 6v8M-3 10v8M4 9v8M10 5v8', stroke=B1, sw=3.6)
        s.path('M-12 -34C-14 -50 -6 -58 2 -57C12 -56 14 -46 12 -34Q0 -26 -12 -34Z', B1); s.path('M-10 -50Q-20 -52 -20 -42Q-14 -44 -9 -43Z', '#ffc83a'); s.circle(-4, -47, 2.6, '#2a1420')
def re_flip(d, q):
    """mirror a small absolute path left to right"""
    if q > 0: return d
    import re; n = [0]
    def f(m): n[0] += 1; return f1(-float(m.group())) if n[0] % 2 else m.group()
    return re.sub(r'-?\d+(?:\.\d+)?', f, d)
hawk(*HAWK, 1.02, -13)

# ------------------------------------------------------------------ foreground: ferns, sunflowers, grasses
for x, y, k, a, c in ((36, 1716, .8, -10, LEAF_D), (64, 1712, .95, 8, LEAF), (226, 1674, .8, -6, LEAF_D), (250, 1676, .65, 12, LEAF)): use('sprig', x, y, k, a, fill=c)
for x, y, k in ((40, 1680, .62), (70, 1664, .72), (232, 1634, .6)): use('sun', x, y, k, x)
for x, y, k, a, c in ((8, 2150, .95, -16, LEAF_D), (40, 2160, 1.05, 14, LEAF), (228, 2206, 1.0, -20, LEAF_D), (262, 2210, 1.15, 6, LEAF), (430, 2212, .8, 20, LEAF_D)): use('fern', x, y, k, a, fill=c)
daisies(14, 216, 2042, 2140, 2240, 6, 1.05, 1.35, 51); daisies(300, 474, 2122, 2172, 2240, 4, .95, 1.15, 52)
for x, y, k, a, c in ((960, 2220, 1.3, -12, LEAF_D), (1010, 2214, 1.5, 4, LEAF), (1060, 2222, 1.4, 16, LEAF_D), (1130, 2216, 1.5, -6, LEAF), (1190, 2222, 1.35, 12, LEAF_DD), (1240, 2216, 1.2, -4, LEAF), (900, 2222, 1.0, -18, LEAF)): use('tuft', x, y, k, a, fill=c)
for x, y, k, a, c in ((884, 2240, 1.45, -20, LEAF_DD), (930, 2244, 1.95, -9, LEAF_D), (984, 2240, 1.7, 7, LEAF_DD), (1036, 2244, 1.8, 14, LEAF_D)): use('fern', x, y, k, a, fill=c)
daisies(922, 1234, 2010, 2150, 2240, 11, 1.1, 1.55, 53)
r = random.Random(61)
for y, k, n, cols in ((2150, .82, 13, ('#d64c7d', '#c2407a')), (2186, .95, 13, ('#f0648d', '#e2568a')), (2222, 1.05, 14, ('#ff8fab', '#ffb0c2', '#ff9db4'))):
    for i in range(n): use('plume', 1262 + (i + r.uniform(.1, .9)) * 460 / n, y + r.uniform(-8, 8), k * r.uniform(.85, 1.12), r.uniform(-10, 16), fill=r.choice(cols))
daisies(1588, 1682, 2046, 2140, 2240, 4, 1.05, 1.3, 54)

s.save('/home/user/sky-book/art/open-georgia-tech.svg')
