import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('harvard')
s = Scene('open-harvard', u.palette, w=1700, h=2200, title=f"{u.name} under its GPU sky".replace('\n', ' '),
          desc='A harvest moon rises behind the tall brick tower of Memorial Hall. On the Charles River below, Chip rows a narrow wooden racing shell toward the glowing arches of the Weeks Footbridge, both oars spread wide, while a great blue heron, geese, a cormorant and a turtle look on among autumn leaves.')
# top edge of everything drawn below, measured from a render of the landscape alone; measure again if anything up there moves
SKY = [(0, 1210), (20, 1210), (40, 1205), (60, 1200), (100, 1200), (120, 1205), (140, 1225), (160, 1215), (180, 1170), (200, 1170), (220, 1180), (240, 1215), (260, 1180), (280, 1170), (300, 1170), (320, 1215),
       (340, 1165), (360, 1090), (380, 1030), (400, 1020), (420, 1060), (440, 1100), (460, 1215), (480, 1215), (500, 1170), (520, 1170), (540, 1215), (560, 1215), (580, 1180), (600, 1170), (620, 1170), (640, 1215),
       (660, 1220), (680, 1220), (700, 1210), (740, 1210), (760, 1115), (780, 1075), (800, 1045), (820, 1020), (840, 1005), (860, 990), (880, 980), (900, 970), (920, 965), (940, 960), (960, 955), (1040, 955), (1060, 960),
       (1080, 900), (1160, 900), (1180, 980), (1200, 1000), (1220, 1050), (1240, 1095), (1260, 1150), (1280, 1230), (1300, 1190), (1320, 1180), (1340, 1180), (1360, 1225), (1380, 1225), (1400, 1085), (1420, 1030),
       (1440, 965), (1460, 965), (1480, 1025), (1500, 1085), (1520, 1185), (1540, 1165), (1560, 1155), (1600, 1155), (1620, 1145), (1640, 1140), (1700, 1140)]
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=['#300631', '#7f0d37', '#dc3350'])

CREAM, CREAM_L, CREAM_S, CREAM_D = '#ffe9c9', '#fff8e8', '#edbf9c', '#b9717c'
GOLD, AMBER, ORANGE, RED, WINE, PLUM = '#ffd257', '#ffb02b', '#ff7f2a', '#e5343f', '#6d1236', '#3d0a2a'
BRICK, BRICK_L, BRICK_S = '#cf4f3e', '#ec7d5c', '#8f2b3f'

# ------------------------------------------------------------------ small drawing helpers
def sm(p, close=False):
    """smooth curve through points"""
    n = len(p); d = f'M{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n if close else n - 1):
        a = p[(i - 1) % n] if close or i else p[i]; b = p[i]; c = p[(i + 1) % n]; e = p[(i + 2) % n] if close or i + 2 < n else c
        d += f'C{f1(b[0]+(c[0]-a[0])/6)} {f1(b[1]+(c[1]-a[1])/6)} {f1(c[0]-(e[0]-b[0])/6)} {f1(c[1]-(e[1]-b[1])/6)} {f1(c[0])} {f1(c[1])}'
    return d + ('Z' if close else '')
def ball(x, y, r, ry=None): ry = ry or r; return f'M{f1(x-r)} {f1(y)}a{f1(r)} {f1(ry)} 0 1 0 {f1(2*r)} 0a{f1(r)} {f1(ry)} 0 1 0 {f1(-2*r)} 0Z'
def box(x, y, w, h): return f'M{f1(x)} {f1(y)}h{f1(w)}v{f1(h)}h{f1(-w)}Z'
def quad(*p): return 'M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in p) + 'Z'
def lancet(x, y, w, h, tip=None):
    """pointed window: x = centre, y = sill, h = total height"""
    t = tip or w * .95; return f'M{f1(x-w/2)} {f1(y)}V{f1(y-h+t)}Q{f1(x-w/2)} {f1(y-h+t*.45)} {f1(x)} {f1(y-h)}Q{f1(x+w/2)} {f1(y-h+t*.45)} {f1(x+w/2)} {f1(y-h+t)}V{f1(y)}Z'
def roundwin(x, y, w, h): return f'M{f1(x-w/2)} {f1(y)}V{f1(y-h+w/2)}a{f1(w/2)} {f1(w/2)} 0 0 1 {f1(w)} 0V{f1(y)}Z'
def symbol(svg):
    i = s._id('s'); s.defs.append(f'<g id="{i}">{svg}</g>'); return i
def use(i, x, y, k=1, rot=0, fill=None, flip=False, op=None):
    return f'<use href="#{i}" transform="translate({f1(x)} {f1(y)})' + (f' rotate({f1(rot)})' if rot else '') + f' scale({-k if flip else k:.3g} {k:.3g})"' + (f' fill="{fill}"' if fill else '') + (f' opacity="{op}"' if op else '') + '/>'

# ------------------------------------------------------------------ harvest moon with flat rings of light behind the stars
MX, MY, MR = 1002, 1198, 240
s.out.insert(1, ''.join(f'<circle cx="{MX}" cy="{MY}" r="{r}" fill="#ff3a58" opacity="{o}"/>' for r, o in ((1080, .04), (860, .05), (660, .06), (490, .07), (350, .09))))
s.circle(MX, MY, MR, '#ffe6a0')
s.path(f'M{MX+138} {MY-196}A{MR} {MR} 0 0 1 {MX-150} {MY+187}A{MR*1.28:.0f} {MR*1.28:.0f} 0 0 0 {MX+138} {MY-196}Z', '#ffd078')
s.path(''.join(ball(MX + a, MY + b, r) for a, b, r in ((-120, -70, 34), (-62, -138, 19), (-20, -40, 26), (-150, 20, 17), (-66, 40, 40), (40, -130, 30), (-186, -36, 11), (12, -196, 14))), '#f8cd7c')
s.path(''.join(ball(MX + a, MY + b, r) for a, b, r in ((-126, -76, 27), (-72, 32, 32), (34, -136, 24), (-24, -45, 20))), '#fbd88c')
# geese in a V across the moon
def fly(x, y, k, up=True, col=PLUM):
    w = 'M-10 -4C-6 -30 8 -52 36 -64C32 -40 30 -20 22 -2Z' if up else 'M22 -4C30 12 38 28 48 46C18 42 -2 24 -12 -3Z'
    s.raw(f'<path transform="translate({x} {y}) rotate(12) scale({k})" d="M-64 -8C-60 -15 -50 -15 -44 -10C-34 -9 -24 -10 -14 -9C0 -12 20 -10 32 -3L50 -2L34 6C18 12 -4 10 -16 2C-28 -2 -38 -3 -46 -3C-50 -1 -56 -2 -64 -8Z{w}" fill="{col}"/>')
for a, b, k, up in ((822, 1120, .54, 1), (862, 1080, .52, 0), (874, 1146, .5, 1), (904, 1046, .5, 1), (930, 1166, .47, 0), (948, 1014, .46, 0)): fly(a, b, k, up)

# ------------------------------------------------------------------ autumn trees
def tree(x, y, w, h, col, seed=0, arcs=9, dk=None, lt=None):
    """round canopy, centre x,y: dark base, colour, light leaf scallops on the upper left"""
    r = random.Random(f'{x}{y}{seed}'); dk = dk or darken(col, .3); lt = lt or lighten(col, .38); B = [(0, 0, .34, .34)]; n = 9; z = min(w, h)
    for i in range(n):
        a = 2 * math.pi * (i + r.uniform(-.2, .2)) / n; B.append((math.cos(a) * .305, math.sin(a) * .3, r.uniform(.17, .215), 0))
    s.path(''.join(ball(x + a * w + z * .012, y + b * h + z * .02, (c + .012) * z if not d else c * w, None if not d else d * h) for a, b, c, d in B), dk)
    s.path(''.join(ball(x + a * w * .97 - z * .02, y + b * h * .97 - z * .03, c * z * .9 if not d else c * w * .94, None if not d else d * h * .94) for a, b, c, d in B), col)
    L = D = ''; used = []
    for i in range(arcs * 9):
        light = i % 5 < 3; a, b = (r.uniform(-.37, .2), r.uniform(-.4, .14)) if light else (r.uniform(-.06, .36), r.uniform(.0, .36)); q = z * r.uniform(.055, .098); X, Y = x + a * w, y + b * h
        if len(used) >= arcs * 1.7: break
        if any(math.hypot(X - u_, Y - v) < (q + g) * 1.12 for u_, v, g in used): continue
        used.append((X, Y, q))
        if light: L += f'M{f1(X-q*.7)} {f1(Y+q*.4)}a{f1(q)} {f1(q)} 0 0 1 {f1(q*1.25)} {f1(-q*.98)}'
        else: D += f'M{f1(X+q*.7)} {f1(Y-q*.4)}a{f1(q)} {f1(q)} 0 0 1 {f1(-q*1.25)} {f1(q*.98)}'
    s.path(D, stroke=mix(col, dk, .6), sw=f1(z * .022)); s.path(L, stroke=lt, sw=f1(z * .026))

def ridge(y, col, seed, lo, hi, amp):
    """far line of treetops"""
    r = random.Random(seed); x = -60; yy = y; d = f'M-60 1500V{y}'
    while x < 1740: w = r.uniform(lo, hi); ny = y + r.uniform(-amp, amp); d += f'a{f1(w*.54)} {f1(w*.56)} 0 0 1 {f1(w)} {f1(ny-yy)}'; x += w; yy = ny
    s.path(d + 'V1500Z', col)
ridge(1292, '#a3243a', 4, 60, 120, 16); ridge(1326, '#7d1637', 9, 46, 96, 12)

# ------------------------------------------------------------------ windows collected per building, so that each colour is one path
class Win:
    def __init__(q, seed, share=.72): q.f = q.l = q.d = q.b = ''; q.r = random.Random(seed); q.s = share
    def sash(q, x, y, w, h, e=2.6, lit=None):
        """Georgian sash window: x = centre, y = top"""
        q.f += box(x - w / 2 - e, y - e, w + 2 * e, h + 2 * e) + box(x - w / 2 - e * 2, y + h + e, w + 4 * e, e * 1.3); g = box(x - w / 2, y, w, h)
        if (q.r.random() < q.s) if lit is None else lit: q.l += g
        else: q.d += g
        q.b += f'M{f1(x)} {f1(y)}v{f1(h)}M{f1(x-w/2)} {f1(y+h*.5)}h{f1(w)}'
    def arch(q, x, y, w, h, e=2.8):
        q.f += roundwin(x, y + e, w + 2 * e, h + 2 * e); q.l += roundwin(x, y, w, h); q.b += f'M{f1(x)} {f1(y)}v{f1(-h)}M{f1(x-w/2)} {f1(y-h*.45)}h{f1(w)}'
    def draw(q, frame=CREAM_L, lit='#ffd65e', dim='#5b1c48', bar='#d9843c', sw=2): s.path(q.f, frame); s.path(q.l, lit); s.path(q.d, dim); s.path(q.b, stroke=bar, sw=sw, cap='butt')
def chimney(x, y, h, w=22):
    s.rect(x - w / 2, y - h, w, h, BRICK); s.rect(x + w * .1, y - h, w * .4, h, BRICK_S); s.rect(x - w / 2 - 3, y - h - 6, w + 6, 8, CREAM); s.rect(x - w * .34, y - h - 13, w * .26, 8, BRICK_S); s.rect(x + w * .08, y - h - 13, w * .26, 8, BRICK_S)

# ------------------------------------------------------------------ Memorial Hall
SL = ['#7fa0a8', '#a9c9b8', '#d9665e', '#f3dca4', '#5d7f95']
def slates(top, bot, y0, y1, bands, dark=.62, zig=None):
    """steep roof between two half widths, painted in bands of coloured slate; right part in shade. bands: (from, to, colour)"""
    hw = lambda y: top + (bot - top) * (y - y0) / (y1 - y0)
    for a, b, c in bands:
        ya, yb = y0 + (y1 - y0) * a, y0 + (y1 - y0) * b; s.path(quad((-hw(ya), ya), (hw(ya), ya), (hw(yb) , yb + .6), (-hw(yb), yb + .6)), c)
        s.path(quad((hw(ya) * dark, ya), (hw(ya), ya), (hw(yb), yb + .6), (hw(yb) * dark, yb + .6)), darken(c, .3))
    if zig:
        a, c, n, z = zig; y = y0 + (y1 - y0) * a; W = hw(y); d = f'M{f1(-W)} {f1(y)}'
        for i in range(n): d += f'L{f1(-W+2*W*(i+.5)/n)} {f1(y-z)}L{f1(-W+2*W*(i+1)/n)} {f1(y)}'
        s.path(d, stroke=c, sw=4)
def memorial(x, y, k=1):
    b, bs, bl = '#c5453a', '#852538', '#e2684e'
    with s.at(x, y, k):
        # great hall with its long banded roof, left; theatre, right
        for sx, L in ((-1, 300), (1, 210)):
            x0, x1 = (-170 - L, -150) if sx < 0 else (150, 170 + L); c = b if sx < 0 else bs
            s.rect(x0, -100, x1 - x0, 110, c); s.rect(x0, -104, x1 - x0, 8, CREAM if sx < 0 else CREAM_S)
            for j, q in enumerate((SL[4], SL[2], SL[1], SL[0], SL[3], SL[0])): ya, yb = -182 + j * 13, -182 + (j + 1) * 13; s.path(quad((x0 + (12 - j * 3 if sx < 0 else 0), ya), (x1 - (0 if sx < 0 else 12 - j * 3), ya), (x1 - (0 if sx < 0 else 9 - j * 3), yb + .6), (x0 + (9 - j * 3 if sx < 0 else 0), yb + .6)), q if sx < 0 else darken(q, .3))
            if sx < 0: s.path(''.join(f'M{f1(x0+16+i*15)} -183v-9' for i in range(int((x1 - x0) / 15) - 1)) + f'M{x0+12} -184H{x1-8}', stroke=PLUM, sw=3)
            for i in range(int(L / 62)):
                X = x0 + 40 + i * 62 if sx < 0 else x0 + 58 + i * 62; s.path(lancet(X, -8, 34, 80), CREAM if sx < 0 else CREAM_S); s.path(lancet(X, -10, 26, 70), '#ffcf5a')
                s.rect(X - 36, -118, 10, 120, CREAM_S if sx < 0 else CREAM_D); s.path(quad((X - 37, -118), (X - 31, -146), (X - 25, -118)), CREAM if sx < 0 else CREAM_S)
        # two wings with steep pyramid roofs
        for sx in (-1, 1):
            with s.at(sx * 124, 0):
                s.rect(-54, -112, 108, 122, b); s.rect(16, -112, 38, 122, bs); s.rect(-58, -118, 116, 9, CREAM); s.rect(16, -118, 42, 9, CREAM_S); s.rect(-54, -60, 108, 4, CREAM_S)
                s.path(''.join(lancet(-32 + i * 21, -68, 14, 34) for i in range(4)), CREAM_S); s.path(''.join(lancet(-32 + i * 21, -69, 9, 28) for i in range(4)), '#5b1c48')
                s.path(''.join(lancet(-26 + i * 26, 0, 20, 50) for i in range(3)), CREAM); s.path(''.join(lancet(-26 + i * 26, 0, 14, 44) for i in range(3)), GOLD)
                slates(4, 54, -262, -118, ((0, .2, SL[0]), (.2, .34, SL[3]), (.34, .46, SL[2]), (.46, .62, SL[1]), (.62, .76, SL[2]), (.76, .88, SL[3]), (.88, 1, SL[0])), .3)
                s.path('M-54 -118L-4 -262M54 -118L4 -262', stroke='#58b59a', sw=4); s.rect(-7, -270, 14, 10, PLUM); s.path('M0 -268V-290', stroke=PLUM, sw=4); s.circle(0, -281, 5, PLUM); s.path('M-4.5 -289L0 -304L4.5 -289Z', PLUM)
                s.path(quad((-15, -118), (-15, -150), (0, -176), (15, -150), (15, -118)), b); s.path(quad((3, -118), (3, -171), (15, -150), (15, -118)), bs); s.path('M-19 -148L0 -179L19 -148', stroke=CREAM, sw=5); s.path(lancet(0, -122, 11, 34), GOLD)
        # tower shaft
        s.rect(-78, -345, 156, 355, b); s.rect(34, -345, 44, 355, bs); s.path(box(-78, -300, 112, 5) + box(-78, -262, 112, 4), bl); s.path(box(34, -300, 44, 5) + box(34, -262, 44, 4), darken(bl, .4))
        # belfry with five pointed openings under little gables
        s.rect(-80, -246, 160, 9, CREAM); s.rect(34, -246, 46, 9, CREAM_S)
        s.path(''.join(lancet(-46 + i * 23, -247, 19, 58, 15) for i in range(5)), CREAM); s.path(''.join(lancet(-46 + i * 23, -247, 12.5, 48, 11) for i in range(5)), '#4a0f38'); s.path(''.join(lancet(-46 + i * 23, -247, 12.5, 24, 1) for i in range(5)), '#ff9a3d')
        s.path(''.join(f'M{-57+i*23} -300L{-46+i*23} -322L{-35+i*23} -300' for i in range(5)), stroke=CREAM, sw=4)
        # cornice, corner turrets
        s.rect(-84, -345, 168, 9, CREAM); s.rect(34, -345, 50, 9, CREAM_S); s.path(''.join(box(-78 + i * 13, -336, 7, 7) for i in range(12)), CREAM_S)
        # the famous cut-off roof in bands of coloured slate
        s.rect(-62, -362, 124, 18, '#55203f')
        slates(35, 60, -482, -358, ((0, .13, SL[4]), (.13, .21, SL[1]), (.21, .42, SL[2]), (.42, .5, SL[1]), (.5, .56, SL[4]), (.56, .78, SL[0]), (.78, .85, SL[2]), (.85, .92, SL[1]), (.92, 1, SL[4])), .52, (.345, SL[3], 6, 8))
        s.path('M-60 -358L-35 -482M60 -358L35 -482', stroke='#55203f', sw=7); s.path(''.join(f'M{f1(-57+i*6.2)} {-372-i*27}l-9 -5M{f1(57-i*6.2)} {-372-i*27}l9 -5' for i in range(4)), stroke='#55203f', sw=5)
        s.rect(-9, -430, 18, 40, '#55203f'); s.path(quad((-13, -428), (0, -452), (13, -428)), '#55203f'); s.path(lancet(0, -394, 9, 30), '#ffe08a')
        # iron cresting and two tall finials
        s.rect(-41, -489, 82, 9, '#55203f'); s.path('M-36 -512H36M' + 'M'.join(f'{-24+i*12} -512V-489' for i in range(5)), stroke='#55203f', sw=4); s.path(''.join(ball(-30 + i * 12, -500, 3) for i in range(6)), '#55203f')
        for q in (-36, 36): s.path(f'M{q} -486V-526', stroke='#55203f', sw=5); s.circle(q, -517, 5.6, '#55203f'); s.path(f'M{q-5} -525L{q} -541L{q+5} -525Z', '#55203f')
        for q in (-1, 1):
            c1, c2 = (CREAM, CREAM_S) if q < 0 else (CREAM_S, CREAM_D); X = q * 74
            s.rect(X - 11, -386, 22, 48, b if q < 0 else bs); s.path(quad((X - 14, -386), (X, -436), (X + 14, -386)), c1); s.path(quad((X + 2, -429), (X, -436), (X + 14, -386), (X + 3, -386)), c2); s.path(quad((X - 11.5, -396), (X + 11.5, -396), (X + 8.6, -407), (X - 8.6, -407)), '#c9564a'); s.circle(X, -438, 4, c1); s.rect(X - 15, -346, 30, 8, c1); s.rect(X - 14, -388, 28, 6, c1)
            s.path(f'M{X+q*13} -344q{q*18} -6 {q*26} 4q{-q*10} 8 {-q*26} 6Z', '#58b59a')     # copper gargoyle
        # front gable with the great rose window
        s.path(quad((-92, -134), (0, -266), (92, -134)), b); s.path(quad((44, -203), (92, -134), (44, -134)), bs); s.path('M-96 -132L0 -268L96 -132', stroke=CREAM, sw=9); s.path('M-96 -132L0 -268', stroke=CREAM_L, sw=3); s.circle(0, -270, 5, CREAM_L)
        s.rect(-88, -134, 176, 144, b); s.rect(44, -134, 44, 144, bs); s.path(lancet(0, -184, 17, 44), CREAM); s.path(lancet(0, -186, 10.5, 35), GOLD)
        RY = -98
        s.path('M-62 10V-92C-62 -132 -32 -158 0 -172C32 -158 62 -132 62 -92V10Z', CREAM); s.path('M-54 10V-92C-54 -128 -28 -150 0 -162C28 -150 54 -128 54 -92V10Z', '#4a0f38'); s.path('M54 10V-92C54 -128 28 -150 0 -162C24 -146 46 -126 46 -92V10Z', '#2f0a2b')
        s.circle(0, RY, 47, CREAM); s.circle(0, RY, 41, '#3a0b3a'); G = ('#ffd257', '#3ec9d6', '#ff8fb8', '#ff8a3d')
        for i in range(8):
            a = math.pi * (i + .5) / 4; s.raw(f'<path transform="translate(0 {RY}) rotate({i*45+22.5:.1f}) scale(.93)" d="M0 -11C-13 -19 -14 -34 0 -41C14 -34 13 -19 0 -11Z" fill="{G[i % 4]}"/>'); s.circle(math.sin(a + math.pi / 8) * 35, RY - math.cos(a + math.pi / 8) * 35, 4.2, '#fff0b8')
        s.circle(0, RY, 11, CREAM); s.circle(0, RY, 7.4, '#e5343f'); s.circle(0, RY, 44, 'none', stroke=CREAM_S, sw=2.6)
        s.path(''.join(lancet(-38 + i * 19, 10, 14, 52) for i in range(5)), GOLD)

# ------------------------------------------------------------------ the river houses: brick, white trim, coloured domes
def urn(x, y, c=CREAM): s.path(f'M{f1(x-4)} {f1(y)}h8l-2 -5q5 -6 0 -11h-4q-5 5 0 11Z', c)
def green_cupola(x, y):
    """Eliot House: white lantern with a green dome"""
    with s.at(x, y):
        s.rect(-38, -36, 76, 40, CREAM_L); s.rect(16, -36, 22, 40, CREAM_S); s.rect(-43, -43, 86, 8, CREAM_L); s.rect(16, -43, 27, 8, CREAM_S); s.path(ball(0, -17, 10), GOLD); s.circle(0, -17, 11, 'none', stroke=CREAM_D, sw=2.5)
        for q in (-38, 38): urn(q, -43, CREAM_L if q < 0 else CREAM_S)
        s.rect(-29, -100, 58, 58, CREAM_L); s.rect(12, -100, 17, 58, CREAM_S); s.path(roundwin(-19, -46, 9, 40) + roundwin(-1, -46, 16, 44) + roundwin(19, -46, 9, 40), '#ffcf4a'); s.path('M-1 -46v-44M-19 -46v-38M19 -46v-38', stroke='#e08a35', sw=2)
        s.rect(-35, -108, 70, 9, CREAM_L); s.rect(12, -108, 23, 9, CREAM_S)
        s.path('M-29 -108C-29 -134 -14 -146 0 -146C14 -146 29 -134 29 -108Z', '#36b88f'); s.path('M6 -145.4C18 -142 29 -130 29 -108H12C14 -124 12 -136 6 -145.4Z', '#1c7f73'); s.path('M-21 -113C-20 -126 -13 -135 -6 -138', stroke='#a5ecc9', sw=4)
        s.rect(-6, -160, 12, 16, CREAM_L); s.rect(1, -160, 5, 16, CREAM_S); s.path('M-8 -159Q0 -174 8 -159Z', '#36b88f'); s.path('M0 -168V-186', stroke=GOLD, sw=4); s.circle(0, -178, 5.5, GOLD); s.path('M-3.6 -185L0 -200L3.6 -185Z', GOLD)
def blue_belltower(x, y):
    """Lowell House: white bell tower with a blue dome"""
    with s.at(x, y):
        s.rect(-43, -50, 86, 54, CREAM_L); s.rect(18, -50, 25, 54, CREAM_S); s.path(''.join(box(-30 + i * 23, -38, 13, 24) for i in range(3)), '#ffcf4a'); s.path(''.join(f'M{-23.5+i*23} -38v24M{-30+i*23} -26h13' for i in range(3)), stroke='#e08a35', sw=2); s.rect(-48, -58, 96, 9, CREAM_L); s.rect(18, -58, 30, 9, CREAM_S)
        for q in (-42, 42): urn(q, -58, CREAM_L if q < 0 else CREAM_S)
        s.rect(-34, -124, 68, 67, CREAM_L); s.rect(14, -124, 20, 67, CREAM_S); s.path(roundwin(0, -60, 34, 54), '#4a1246'); s.path('M-12 -70C-8 -76 -9 -92 0 -94C9 -92 8 -76 12 -70Z', GOLD); s.path('M3 -93C9 -90 8 -76 12 -70H4C5 -78 6 -86 3 -93Z', '#d98a24'); s.circle(0, -67, 4, '#d98a24'); s.path('M0 -94V-112', stroke='#ffe9c9', sw=3)
        s.path(box(-31, -120, 5, 58) + box(-24, -120, 4, 58), CREAM_S); s.rect(-39, -132, 78, 9, CREAM_L); s.rect(14, -132, 25, 9, CREAM_S)
        for q in (-33, 33): urn(q, -132, CREAM_L if q < 0 else CREAM_S)
        s.rect(-24, -170, 48, 39, CREAM_L); s.rect(9, -170, 15, 39, CREAM_S); s.path(roundwin(-14, -134, 8, 28) + roundwin(0, -134, 11, 30) + roundwin(14.5, -134, 8, 28), '#ffcf4a'); s.rect(-29, -177, 58, 8, CREAM_L); s.rect(9, -177, 20, 8, CREAM_S)
        s.path('M-26 -177C-26 -196 -15 -200 -10 -214C-6 -224 6 -224 10 -214C15 -200 26 -196 26 -177Z', '#3f7fe0'); s.path('M4 -221C8 -220 9 -217 10 -214C15 -200 26 -196 26 -177H10C10 -196 8 -210 4 -221Z', '#2850a8'); s.path('M-18 -183C-16 -193 -9 -198 -6 -207', stroke='#a9d0ff', sw=4)
        s.path('M0 -222V-250', stroke=GOLD, sw=4); s.circle(0, -231, 6.5, GOLD); s.path('M-4 -248L0 -266L4 -248Z', GOLD)
def river_house(x, y, half, pav, seed, eaves=168, ridge_h=58, col=BRICK, chim=(), ncol=6):
    """long brick front with dormers and a middle pavilion under a white gable"""
    dk = darken(col, .3); lt = lighten(col, .16)
    with s.at(x, y):
        for cx in chim: chimney(cx, -eaves - ridge_h + 14, 48)
        roof, rs = '#5b4b86', '#3f3268'
        s.path(quad((-half - 10, -eaves), (-half + 30, -eaves - ridge_h), (half - 30, -eaves - ridge_h), (half + 10, -eaves)), roof); s.path(quad((half - 30, -eaves - ridge_h), (half + 10, -eaves), (half - 64, -eaves)), rs); s.path(''.join(f'M{f1(-half+4+j*11)} {f1(-eaves-10-j*14)}H{f1(half-20-j*11)}' for j in range(3)), stroke='#6f5f9e', sw=2.5); s.rect(-half + 26, -eaves - ridge_h - 4, 2 * half - 52, 7, '#8a7ab8')
        s.rect(-half, -eaves, 2 * half, eaves + 10, col); s.rect(half - 50, -eaves, 50, eaves + 10, dk)
        rr = random.Random(seed); s.path(''.join(box(rr.uniform(-half + 4, half - 24), -rr.randint(3, eaves // 7) * 7, rr.uniform(8, 16), 3) for _ in range(90)), lt, opacity=.7)
        s.rect(-half - 12, -eaves - 4, 2 * half + 24, 10, CREAM_L); s.rect(-half - 12, -eaves + 6, 2 * half + 24, 4, CREAM_D); s.rect(-half, -eaves + 58, 2 * half, 5, CREAM)
        w = Win(seed); step = (half - pav - 8) / ncol
        for sx in (-1, 1):
            for i in range(ncol):
                X = sx * (pav + 8 + step * (i + .5))
                w.sash(X, -eaves + 20, step * .46, 28); w.sash(X, -eaves + 74, step * .5, 36); w.sash(X, -eaves + 126, step * .5, 36)
        for i in range(ncol):
            if i % 2 == 0:
                for sx in (-1, 1): X = sx * (pav + 8 + step * (i + 1)); s.path(quad((X - 14, -eaves - 2), (X - 14, -eaves - 30), (X, -eaves - 43), (X + 14, -eaves - 30), (X + 14, -eaves - 2)), CREAM_L); s.path(quad((X + 5, -eaves - 2), (X + 5, -eaves - 38), (X + 14, -eaves - 30), (X + 14, -eaves - 2)), CREAM_S); w.sash(X, -eaves - 28, 14, 22, 0, lit=True)
        w.draw()
        # pavilion
        s.rect(-pav, -eaves - 8, 2 * pav, eaves + 18, lighten(col, .10)); s.rect(pav - 22, -eaves - 8, 22, eaves + 18, dk)
        s.path(quad((-pav - 12, -eaves - 6), (0, -eaves - 58), (pav + 12, -eaves - 6)), CREAM_L); s.path(quad((-pav + 14, -eaves - 13), (0, -eaves - 45), (pav - 14, -eaves - 13)), lighten(col, .10)); s.path(quad((0, -eaves - 58), (pav + 12, -eaves - 6), (pav - 8, -eaves - 6), (0, -eaves - 45)), CREAM_S); s.circle(0, -eaves - 25, 8.5, CREAM_L); s.circle(0, -eaves - 25, 5.4, GOLD); s.rect(-pav - 12, -eaves - 9, 2 * pav + 24, 10, CREAM_L); s.rect(-pav - 12, -eaves + 1, 2 * pav + 24, 4, CREAM_D)
        n = 4
        for i in range(n): X = -pav + 9 + i * (2 * pav - 18) / (n - 1); s.rect(X - 6.5, -eaves + 5, 13, eaves + 6, CREAM_L); s.rect(X + 1.5, -eaves + 5, 5, eaves + 6, CREAM_S); s.rect(X - 9, -eaves + 5, 18, 6, CREAM_L)
        w = Win(seed + 1)
        for i in range(n - 1): X = -pav + 9 + (i + .5) * (2 * pav - 18) / (n - 1); w.sash(X, -eaves + 22, 17, 28, lit=True); w.arch(X, -eaves + 128, 20, 58)
        w.draw()

ridge_trees = [(712, 1318, 190, 230, AMBER), (62, 1322, 230, 260, ORANGE), (846, 1372, 150, 150, RED), (1296, 1350, 170, 180, ORANGE), (1640, 1300, 300, 330, AMBER)]
for q in ridge_trees[:2]: tree(*q, arcs=12)
river_house(398, 1446, 268, 76, 11, chim=(-206, -112, 112, 206)); green_cupola(398, 1446 - 222)
memorial(1118, 1444)
tree(*ridge_trees[4], arcs=16)
river_house(1452, 1446, 176, 60, 23, eaves=158, col='#d85f43', chim=(-128, 128), ncol=4); blue_belltower(1452, 1446 - 212)
tree(1690, 1382, 190, 200, RED, arcs=10)
# bright row of trees along the bank
for q in ((-6, 1432, 150, 160, AMBER), (104, 1450, 130, 124, RED), (222, 1450, 112, 100, AMBER), (596, 1444, 128, 118, ORANGE), (690, 1420, 126, 130, RED), (772, 1410, 130, 140, '#ffc43a'), (884, 1424, 128, 120, ORANGE), (972, 1430, 96, 92, '#ffc43a'), (1262, 1424, 104, 104, AMBER), (1336, 1436, 90, 84, RED), (1580, 1436, 112, 104, ORANGE), (1660, 1450, 104, 96, '#ffc43a')): tree(*q)

# ------------------------------------------------------------------ Weeks Footbridge, seen from the river
WL, XE, YE = 1640, 850, 1545                                   # water line at the bridge, eye point
yt = lambda x: 1398 + 62 * ((x - 925) / 880) ** 2              # top of the balustrade
def rail(dy): return f'M-10 {f1(yt(-10)+dy)}Q850 {f1(yt(-10)+124*(-935)/774400*860+dy)} 1710 {f1(yt(1710)+dy)}'
ARCH = [(343, 225, 122, 46), (925, 285, 154, 52), (1507, 225, 122, 46)]      # centre, half span, rise, how far the oval's centre lies under water
def arc(cx, a, h, d, off=0):
    """left foot, right foot and radii of an arch, or of its outer ring"""
    B = h + d; A = a / math.sqrt(1 - (d / B) ** 2) + off; B += off; w = A * math.sqrt(1 - (d / B) ** 2); return cx - w, cx + w, A, B
def arch_shape(cx, a, h, d, off=0, k=1):
    """closed arch; k < 1 moves it away from us towards the eye point"""
    l, r, A, B = arc(cx, a, h, d, off); f = lambda v: XE + (v - XE) * k; y = YE + (WL - YE) * k; return f'M{f1(f(l))} {f1(y)}A{f1(A*k)} {f1(B*k)} 0 0 1 {f1(f(r))} {f1(y)}Z'
# view through the arches: the river upstream, all gold
for i, q in enumerate(ARCH):
    cp = s.clip(f'<path d="{arch_shape(*q)}"/>'); s.raw(f'<g clip-path="{cp}">'); x0, x1 = q[0] - q[1] - 20, q[0] + q[1] + 20
    s.rect(x0, 1470, x1 - x0, 180, s.grad('#ff9a3c', '#ffc648', '#fff0ae')); r = random.Random(i + 3)
    for j, c in enumerate(('#f0703a', '#d9433c')):
        X = x0; d = f'M{f1(X)} 1580V{1548+j*8}'
        while X < x1: w = r.uniform(26, 58); d += f'a{f1(w*.52)} {f1(w*.5)} 0 0 1 {f1(w)} 0'; X += w
        s.path(d + 'V1580Z', c)
    s.rect(x0, 1571, x1 - x0, 6, '#8f2b3f'); s.rect(x0, 1577, x1 - x0, 70, s.grad('#fff3b8', '#ffd257'))
    s.path(''.join(f'M{f1(r.uniform(x0,x1-60))} {1584+j*8}h{f1(r.uniform(26,90))}' for j in range(7)), stroke='#ff9f3f', sw=3.4)
    if i == 2:
        with s.at(1410, 1603):
            s.path('M-112 0H108L96 6H-98Z', PLUM); s.path(''.join(f'M{-84+k*22} 1l7 -15h7l-5 15Z' + ball(-73.500 + k * 22, -18, 4) for k in range(8)) + 'M94 1l-3 -10h9l2 10Z' + ball(96, -13, 3.6), PLUM); s.path(''.join(f'M{-76+k*44} -5l-13 17' for k in range(4)), stroke=PLUM, sw=2.6); s.path(''.join(f'M{-91+k*44} 11h-7' for k in range(4)), stroke='#e5343f', sw=5); s.path('M-104 15h70M-20 17h60M52 14h44', stroke='#ff9f3f', sw=3)
    l, r_, A, B = arc(*q); kk = .9; fx = lambda v: XE + (v - XE) * kk; fy = YE + (WL - YE) * kk
    s.raw(f'<path fill-rule="evenodd" d="{box(x0-30, 1400, x1-x0+60, 260)}M{f1(fx(l))} {f1(fy)}A{f1(A*kk)} {f1(B*kk)} 0 0 1 {f1(fx(r_))} {f1(fy)}L{f1(r_)} {WL}V1660H{f1(l)}V{WL}Z" fill="#5a1238"/>'); s.raw('</g>')
# brick walls
wall = f'{rail(56)}V{WL}H-10Z' + ''.join(arch_shape(*q) for q in ARCH)
i = s._id('c'); s.defs.append(f'<clipPath id="{i}"><path clip-rule="evenodd" d="{wall}"/></clipPath>')
s.raw(f'<path fill-rule="evenodd" d="{wall}" fill="#b23a3e"/>'); r = random.Random(2); hi = lo = ''
for j in range(16):
    y = 1462 + j * 11.4
    for k in range(48):
        X = -10 + k * 36 + (18 if j % 2 else 0); t_ = r.random()
        if t_ < .26: hi += box(X, y, 27, 6)
        elif t_ < .5: lo += box(X, y, 27, 6)
s.raw(f'<g clip-path="url(#{i})">'); s.path(hi, '#cf5748'); s.path(lo, '#93293c'); s.raw('</g>')
# limestone rings, keystones, medallions, feet
for q in ARCH:
    l, r_, A, B = arc(*q); L, R_, A2, B2 = arc(*q, off=23); s.path(f'M{f1(L)} {WL}A{f1(A2)} {f1(B2)} 0 0 1 {f1(R_)} {WL}H{f1(r_)}A{f1(A)} {f1(B)} 0 0 0 {f1(l)} {WL}Z', CREAM)
    cx, cy = q[0], WL + q[3]; d = ''
    for j in range(-15, 16):
        a = j * .087; X, Y = cx + A * math.sin(a), cy - B * math.cos(a)
        if Y < WL - 6: d += f'M{f1(X)} {f1(Y)}L{f1(cx+A2*math.sin(a))} {f1(cy-B2*math.cos(a))}'
    s.path(d, stroke=CREAM_S, sw=3); s.path(f'M{f1(l+1)} {WL}A{f1(A+1.5)} {f1(B+1.5)} 0 0 1 {f1(r_-1)} {WL}', stroke=CREAM_D, sw=4, cap='butt')
    y = cy - B; s.path(quad((cx - 12, y + 4), (cx - 17, y - 31), (cx + 17, y - 31), (cx + 12, y + 4)), CREAM_L); s.path(quad((cx + 3, y + 4), (cx + 4, y - 31), (cx + 17, y - 31), (cx + 12, y + 4)), CREAM_S)
for x in (604, 1246):
    s.path(quad((x - 44, WL + 10), (x - 44, 1618), (x - 36, 1608), (x + 36, 1608), (x + 44, 1618), (x + 44, WL + 10)), CREAM); s.path(quad((x + 14, WL + 10), (x + 14, 1608), (x + 36, 1608), (x + 44, 1618), (x + 44, WL + 10)), CREAM_S); s.rect(x - 44, WL - 6, 88, 16, CREAM_D)
    s.ellipse(x + 3, 1549, 27, 34, '#7d2138'); s.ellipse(x, 1545, 27, 34, CREAM); s.ellipse(x, 1545, 20, 27, CREAM_S); s.ellipse(x - 1.5, 1543, 17, 24, CREAM_L)
s.ellipse(63, 1563, 22, 28, '#7d2138'); s.ellipse(60, 1560, 22, 28, CREAM); s.ellipse(60, 1560, 16, 22, CREAM_S); s.ellipse(59, 1558, 13.5, 19, CREAM_L)
# balustrade
s.path(rail(28), stroke='#7a1c3c', sw=44, cap='butt')
bal = symbol('<path d="M-4 0h8v5q5 9 1 17q-2 5 -1 9h-8q1 -4 -1 -9q-4 -8 1 -17Z"/>'); d = ''
for k in range(118):
    x = -4 + k * 14.6
    if (x - 12) % 190 > 42: d += use(bal, x, yt(x) + 11)
s.raw(f'<g fill="{CREAM}">{d}</g>')
for k in range(-1, 10):
    x = 12 + k * 190; a, b_ = yt(x), yt(x + 40); s.path(quad((x, a + 6), (x + 40, b_ + 6), (x + 40, b_ + 48), (x, a + 48)), CREAM); s.path(quad((x + 28, a + 6), (x + 40, b_ + 6), (x + 40, b_ + 48), (x + 28, a + 48)), CREAM_S)
s.path(rail(49), stroke=CREAM_D, sw=20, cap='butt'); s.path(rail(47), stroke=CREAM, sw=15, cap='butt'); s.path(rail(7), stroke=CREAM_S, sw=16, cap='butt'); s.path(rail(5), stroke=CREAM_L, sw=12, cap='butt')

# ------------------------------------------------------------------ people on the bridge
def person(x, coat, skin, hair, pose='look', k=1, hat=None):
    y = yt(x) + 3; dk = darken(coat, .25); X = lambda v: x + v * k; Y = lambda v: y + v * k
    if pose == 'wave': s.path(f'M{f1(X(12))} {f1(Y(-26))}Q{f1(X(27))} {f1(Y(-34))} {f1(X(24))} {f1(Y(-58))}', stroke=dk, sw=8 * k); s.circle(X(24), Y(-61), 4.6 * k, skin)
    s.path(f'M{f1(X(-16))} {f1(Y(2))}V{f1(Y(-20))}q0 -16 16 -16q16 0 16 16V{f1(Y(2))}Z', coat); s.path(f'M{f1(X(5))} {f1(Y(2))}V{f1(Y(-35))}q11 2 11 15V{f1(Y(2))}Z', dk)
    s.circle(x, Y(-47), 10.5 * k, hair); s.circle(X(-.5), Y(-45), 8.6 * k, skin); s.path(f'M{f1(X(-11))} {f1(Y(-47))}q1 -12 11 -12t11 12q-9 -6 -22 0Z', hat or hair)
    if hat: s.circle(x, Y(-60), 3.6 * k, CREAM_L)
    s.path(ball(X(-3.6), Y(-43.5), 1.35 * k) + ball(X(3), Y(-43.5), 1.35 * k), NIGHT); s.path(f'M{f1(X(-3))} {f1(Y(-40))}q{f1(2.7*k)} {f1(2.8*k)} {f1(5.4*k)} 0', stroke='#8a2a3a', sw=1.7 * k)
    if pose == 'lean': s.path(f'M{f1(X(-14))} {f1(Y(-18))}L{f1(X(-3))} {f1(Y(-2))}L{f1(X(12))} {f1(Y(-4))}', stroke=lighten(coat, .2), sw=7 * k)
for a in ((214, '#3ec9d6', SKIN[1], '#5a2a1a', 'lean'), (252, '#ffd257', SKIN[3], '#2a1420', 'wave'), (452, '#7a5bd0', SKIN[0], '#2a1420', 'look', .9, '#e5343f'), (486, '#36b88f', SKIN[4], '#a5562a', 'wave', .72), (742, '#ff8fb8', SKIN[2], '#2a1420', 'wave'), (786, '#3f7fe0', SKIN[1], '#c9812e', 'lean'), (1258, '#3ec9d6', SKIN[3], '#2a1420', 'wave', 1, '#ffd257'), (1300, '#fff0d6', SKIN[4], '#5a2a1a', 'look'), (1566, '#7a5bd0', SKIN[1], '#5a2a1a', 'lean')): person(*a)
s.path(rail(5), stroke=CREAM_L, sw=12, cap='butt')

# ------------------------------------------------------------------ water, with the bridge upside down in it
WATER = ('#3fcfcb', '#22a3b8', '#187fa2', '#13618a', '#163f70')
def wcol(y): v = min(3.999, max(0, (y - WL) / 560 * 4)); i = int(v); return mix(WATER[i], WATER[i + 1], v - i)
def lens(x, y, w, h): return f'M{f1(x)} {f1(y)}q{f1(w/2)} {f1(-h)} {f1(w)} 0q{f1(-w/2)} {f1(h)} {f1(-w)} 0Z'
s.rect(-2, WL + 2, 1704, 562, s.grad(*WATER))
s.raw(f'<g transform="translate(0 {2*WL}) scale(1 -1)">')
s.path(f'{rail(0)}V{WL}H-10Z', '#8f3a55'); s.path(rail(4), stroke='#e9b9a4', sw=14, cap='butt'); s.path(rail(47), stroke='#e9b9a4', sw=16, cap='butt')
for q in ARCH: s.path(arch_shape(*q, off=23), '#f0c6a4'); s.path(arch_shape(*q), s.grad('#ff9436', '#ffbf45', '#ffe796'))
for x in (604, 1246): s.path(box(x - 44, 1608, 88, 40), '#e9b9a4')
s.raw('</g>')
# ripples: thin lenses of water that cut the mirror picture, wider and closer together towards us; bits of tree colour drift further out
rr = random.Random(21); rows = {}
for j in range(30):
    y = WL + 9 + j * 8.6; c = wcol(y + 6); d = ''; X = rr.uniform(-60, 40)
    while X < 1720:
        w = rr.uniform(40, 120) + j * 5; gap = rr.uniform(60, 190) * (1.5 - j / 24); d += lens(X, y + rr.uniform(-2, 2), w, 4.6 + j * .16); X += w + max(6, gap)
    s.path(d, c)
for c, n, lo, hi in (('#ff9a4a', 26, 1850, 1960), ('#ffc84f', 22, 1850, 1985), ('#f0646a', 22, 1845, 1965), ('#c9558f', 14, 1880, 1990)):
    s.path(''.join(lens(rr.uniform(-40, 1660), rr.triangular(lo, hi, lo), rr.uniform(40, 130), 5) for _ in range(n)), c, opacity=.85)
# moon path
s.path(''.join(lens(MX - 6 + rr.uniform(-34, 34) - w / 2, 1884 + j * 9.4, w, 6.4) for j in range(25) for w in [rr.uniform(130, 330) * (1 - abs(j - 9) / 26)]), '#ffe796')
s.path(''.join(lens(MX - 6 + rr.uniform(-80, 80) - w / 2, 1888 + j * 9.4, w, 5) for j in range(24) for w in [rr.uniform(60, 170)]), '#ffbf45')
s.path(''.join(lens(rr.uniform(-20, 1640), rr.uniform(1900, 2190), rr.uniform(40, 120), 4.4) for _ in range(46)), '#7fe3e0', opacity=.8)

# ------------------------------------------------------------------ geese on the water, cormorant drying its wings
def swim(x, y, k, flip=False):
    with s.at(x, y, k, 0, flip):
        s.path(lens(-58, 7, 130, 7) + lens(-40, 15, 84, 5), '#8fe9e4'); s.path('M-46 2C-54 -20 -22 -36 10 -33C34 -31 50 -24 66 -28C56 -4 32 7 0 7C-22 7 -40 8 -46 2Z', '#b9896a'); s.path('M-46 2C-54 -20 -34 -32 -20 -34C-30 -16 -16 2 8 7H0C-22 7 -40 8 -46 2Z', '#f3dcc0'); s.path('M-8 -20Q14 -28 46 -20Q28 -8 6 -9Z', '#7f5148'); s.path('M66 -28L44 -26L38 0Q58 -8 66 -28Z', PLUM)
        s.path('M-36 -14C-50 -32 -36 -46 -44 -64', stroke=PLUM, sw=12); s.ellipse(-49, -68, 13, 9, PLUM); s.path('M-58 -72L-76 -65L-58 -62Z', PLUM); s.path('M-42 -58C-52 -60 -50 -72 -42 -74C-36 -70 -36 -62 -42 -58Z', '#ffffff')
swim(520, 1730, .92); swim(628, 1748, 1.0); swim(560, 1786, 1.1)
def cormorant(x, y, k):
    with s.at(x, y, k):
        a, b = '#2a1440', '#54408c'
        s.path(lens(-80, 88, 170, 9) + lens(-52, 99, 120, 7), '#8fe9e4'); s.rect(-21, 0, 42, 92, '#9c5a3c'); s.rect(6, 0, 15, 92, '#6b3236'); s.ellipse(0, 0, 21, 6, '#d99a68'); s.path('M-14 22V60M-5 40V80', stroke='#7a4236', sw=4); s.path(lens(-30, 91, 62, 8), '#8fe9e4')
        for q in (-1, 1):
            s.raw(f'<path transform="scale({q} 1)" d="M6 -98C22 -122 44 -132 60 -124C82 -112 100 -84 104 -44C96 -52 92 -54 88 -54C88 -44 86 -40 82 -34C76 -44 72 -46 68 -46C66 -38 62 -32 58 -28C54 -38 50 -42 46 -42C42 -34 36 -30 32 -28C28 -44 14 -60 6 -64Z" fill="{a if q > 0 else mix(a, b, .35)}"/>')
            s.raw(f'<path transform="scale({q} 1)" d="M22 -100Q46 -118 62 -108M36 -92Q60 -98 76 -84M44 -78Q66 -80 84 -62" fill="none" stroke="{b}" stroke-width="5" stroke-linecap="round"/>')
        s.path('M-17 -34C-26 -66 -20 -98 0 -108C20 -98 26 -66 17 -34L8 8L0 26L-8 8Z', a); s.path('M-12 -46C-16 -70 -12 -90 -2 -98', stroke=b, sw=5)
        s.path('M0 -100C18 -116 -14 -132 2 -152', stroke=a, sw=16); s.ellipse(4, -157, 14, 10, a); s.path('M6 -156L24 -153L10 -145Z', '#ff8a2b'); s.path('M10 -165L46 -161Q52 -157 46 -149L41 -154L12 -152Z', a); s.path('M6 -152L20 -151L9 -144Q2 -144 0 -148Z', '#ff8a2b'); s.circle(6, -159, 3.6, '#3ee0c8'); s.path('M-10 0L-18 5M10 0L18 5', stroke='#ffb02b', sw=5)
cormorant(1452, 1812, .98)

# ------------------------------------------------------------------ Chip sculls: the boat seen from behind, bow under the bridge
X0, CY, Z = 925, 1746, 270; K = Z / 200; CRIM = '#e3314c'; TEAL, TEAL_D, STEEL, IRON = '#2fc4cf', '#1b8ea3', '#e8e2fb', '#4b3a78'
C0, S0 = (X0 - 4, CY + 144), (X0 - 178, CY + 372); HWT = ((-.12, 100), (0, 114), (.2, 111), (.45, 90), (.7, 58), (.9, 24), (1, 5))
def hw(t):
    for (a, b), (c, d) in zip(HWT, HWT[1:]):
        if a <= t <= c: return b + (d - b) * (t - a) / (c - a)
def ctr(t): return C0[0] + (S0[0] - C0[0]) * t, C0[1] + (S0[1] - C0[1]) * t
def rim(t, q, f=1, dy=0): x, y = ctr(t); return x + q * hw(t) * f, y + q * hw(t) * f * .07 + dy
TT = (-.12, 0, .2, .45, .7, .9)
def hull(f=1, dy=lambda t: 0, ts=TT, tip=1.0):
    L_ = [rim(t, -1, f, dy(t)) for t in ts]; R_ = [rim(t, 1, f, dy(t)) for t in ts]; x, y = ctr(tip); return sm(L_ + [(x, y + dy(tip))] + R_[::-1], True)
HL, HR = (X0 - 78, CY + 124), (X0 + 78, CY + 124); OL, OR = (X0 - 244, CY + 147), (X0 + 254, CY + 156)
sl, sr = (OL[1] - HL[1]) / (OL[0] - HL[0]), (OR[1] - HR[1]) / (OR[0] - HR[0]); on = lambda P_, m, x: (x, P_[1] + m * (x - P_[0]))
# dark water beside the hull, Chip's colours in it, wake
s.path(hull(1.16, lambda t: 42 - 10 * t, tip=1.04), '#0f4f7c'); 
def crest(x, y, w, h, tilt, col): s.path(f'M{f1(x-w/2)} {f1(y-tilt)}Q{f1(x)} {f1(y+h*1.7)} {f1(x+w/2)} {f1(y+tilt)}Q{f1(x)} {f1(y+h*.5)} {f1(x-w/2)} {f1(y-tilt)}Z', col)
for q in (-1, 1):
    bx, by = (X0 - 176, CY + 352) if q < 0 else (X0 - 58, CY + 366)
    for j in range(3): crest(bx + q * (10 + j * 68), by + j * 21, 62 + j * 15, 15 + j * 2.4, q * (9 + j), '#c4f7f1')
    for j in range(2): crest(bx + q * (6 + j * 58), by + 38 + j * 19, 46 + j * 12, 11 + j * 2, q * (8 + j), '#5fd0d9')
# hull: dark side planks, light cedar deck, cockpit
s.path(hull(1, lambda t: 40 - 20 * t), s.grad('#c9683a', '#8f3a30', angle=0)); s.path(hull(1, lambda t: 9 - 3 * t), '#7a2a2e'); s.path(hull(), '#f6ba66')
x, y = ctr(1); s.path(f'M{f1(ctr(.4)[0]+4)} {f1(ctr(.4)[1])}L{f1(x)} {f1(y-4)}L{f1(rim(.9,1)[0]-2)} {f1(rim(.9,1)[1])}L{f1(rim(.7,1)[0]-2)} {f1(rim(.7,1)[1])}L{f1(rim(.45,1)[0]-2)} {f1(rim(.45,1)[1])}L{f1(rim(.2,1)[0]-2)} {f1(rim(.2,1)[1])}Z', '#dd9148'); s.path(f'M{f1(ctr(.5)[0]+4)} {f1(ctr(.5)[1])}L{f1(x)} {f1(y-6)}', stroke='#ffe3ad', sw=5)
ck = (-.12, 0, .2, .38); s.path(hull(.76, ts=ck, tip=.60), CREAM_L); s.path(hull(.76, lambda t: 5, ts=ck, tip=.57), CREAM_S); s.path(hull(.67, ts=ck, tip=.54), '#4a1232'); s.path(hull(.60, lambda t: 14, ts=ck, tip=.44), '#6f2545')
# riggers
for P_, q in ((OL, -1), (OR, 1)):
    a, b = rim(-.02, q, .98), rim(.26, q, .94)
    for w, c in ((17, IRON), (9, STEEL)): s.path(f'M{f1(a[0])} {f1(a[1])}L{f1(P_[0])} {f1(P_[1]+12)}L{f1(b[0])} {f1(b[1])}', stroke=c, sw=w)
# legs stretched out to the foot bar
fx_, fy_ = ctr(.33); s.path(f'M{f1(fx_-66)} {f1(fy_+13)}L{f1(fx_+70)} {f1(fy_+19)}', stroke=GOLD, sw=12)
for q in (-1, 1):
    sx_ = fx_ + 2 + q * 34; sy_ = fy_ + 5 + q * 2; s.path(f'M{f1(X0+q*42)} {CY+122}Q{f1(X0+q*58-10)} {CY+168} {f1(sx_)} {f1(sy_-18)}', stroke=darken(CRIM, .12), sw=25)
    s.path(f'M{f1(sx_-30)} {f1(sy_+10)}C{f1(sx_-33)} {f1(sy_-40)} {f1(sx_+33)} {f1(sy_-40)} {f1(sx_+30)} {f1(sy_+10)}Z', TEAL); s.path(f'M{f1(sx_+6)} {f1(sy_-27)}C{f1(sx_+27)} {f1(sy_-25)} {f1(sx_+32)} {f1(sy_-8)} {f1(sx_+30)} {f1(sy_+10)}H{f1(sx_+10)}Z', TEAL_D); s.rect(sx_ - 33, sy_ + 6, 66, 12, CREAM_L, r=5); s.path(f'M{f1(sx_-15)} {f1(sy_-10)}h27M{f1(sx_-17)} {f1(sy_-1)}h31', stroke=CREAM_L, sw=5)
n0 = len(s.out); s.chip(X0, CY, Z, pose='carry', mood='joy', color=CRIM, shadow=False, arms=False, look=(-3, 2))
assert 'a24 22' in s.out[n0 + 2] and 'a24 22' in s.out[n0 + 5]; del s.out[n0 + 1:n0 + 7]          # the standing legs of the kit; Chip sits, so its legs are drawn above
# cap with a rower's little mirror
with s.at(X0, CY, K):
    s.path('M82 -96Q108 -112 116 -118', stroke=IRON, sw=6); s.circle(122, -126, 16, IRON); s.circle(122, -126, 11.5, '#c9f7f2'); s.path('M115.500 -129Q117 -134 123 -135', stroke='#ffffff', sw=4)
    cp = s.clip('<path d="M-88 -100C-92 -182 92 -182 88 -100Q0 -72 -88 -100Z"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(-95, -185, 190, 110, CREAM_L); s.path('M22 -175C54 -148 60 -116 52 -75H100V-185Z', CREAM_S); s.raw('</g>')
    s.path('M0 -160C-26 -142 -38 -118 -39 -94M0 -160C26 -142 38 -118 39 -94', stroke=CREAM_D, sw=3.5); s.ellipse(0, -161, 12, 7, TEAL)
    s.path('M-90 -103Q0 -78 90 -103C98 -84 62 -52 0 -52C-62 -52 -98 -84 -90 -103Z', TEAL); s.path('M-91 -96C-90 -76 -56 -52 0 -52C56 -52 90 -76 91 -96C80 -76 50 -61 0 -61C-50 -61 -80 -76 -91 -96Z', TEAL_D); s.path('M-72 -88Q-40 -71 0 -71Q40 -71 72 -88', stroke='#8fe9e8', sw=2.8, dash='7 6'); s.path('M-80 -96Q-54 -88 -24 -86', stroke='#c9f9f5', sw=4.5)
for q in (-1, 1): s.arm(X0 + q * 96 * K, CY + 18 * K, X0 + q * 152 * K, CY + 66 * K, X0 + q * 58 * K, CY + 92 * K, Z, CRIM)
# oars: blades cut the water, everything under the surface is hidden
def water_line(x, y, w): return f'M{f1(x-w)} {f1(y+6)}Q{f1(x)} {f1(y-10)} {f1(x+w)} {f1(y+6)}'
for P_, O_, m, q in ((HL, OL, sl, -1), (HR, OR, sr, 1)):
    a, n_ = on(P_, m, X0 + q * 10), on(P_, m, X0 + q * (412 if q < 0 else 436)); bx, by = on(P_, m, X0 + q * (510 if q < 0 else 538)); by += 24
    cp = s.clip(f'<path d="{water_line(bx, by, 150)}V1700H{f1(bx-150)}Z"/>'); s.raw(f'<g clip-path="{cp}">')
    with s.at(*n_, 1, math.degrees(math.atan(m)), q < 0):
        ci = s.clip('<path d="M0 -8C20 -9 32 -24 56 -28L166 -31Q180 -31 180 -18V34Q180 48 166 48C124 49 82 42 54 27C34 16 20 9 0 8Z"/>')
        s.raw(f'<g clip-path="{ci}">'); s.rect(-10, -40, 200, 100, '#ff4358'); s.path('M0 5L60 3Q120 8 190 5V60H0Z', '#c21f43'); s.rect(132, -40, 60, 100, CREAM_L); s.rect(132, 6, 60, 50, CREAM_S); s.raw('</g>'); s.path('M-4 0L116 1', stroke='#ffd9c0', sw=7); s.path('M62 -21L120 -23', stroke='#ff9aa6', sw=5)
    s.raw('</g>')
    s.path(water_line(bx, by, 122), stroke='#e4fffb', sw=8); s.path(f'M{f1(bx-152)} {f1(by+16)}Q{f1(bx)} {f1(by+44)} {f1(bx+152)} {f1(by+16)}', stroke='#86e6e2', sw=7); s.path(f'M{f1(bx-86)} {f1(by+46)}Q{f1(bx)} {f1(by+62)} {f1(bx+86)} {f1(by+46)}', stroke='#5fd0d9', sw=6)
    for dx, dy, r_ in (((108, -40, 7), (128, -62, 5), (-112, -26, 6), (138, -24, 4.5)) if q > 0 else ((52, -78, 6), (74, -92, 4.5), (-108, -24, 6))): s.path(f'M{f1(bx+q*dx)} {f1(by+dy-r_*2)}q{f1(r_*1.5)} {f1(r_*2)} 0 {f1(r_*3)}q{f1(-r_*1.5)} {f1(-r_)} 0 {f1(-r_*3)}Z', '#d9fffb')
    s.path(f'M{f1(a[0])} {f1(a[1])}L{f1(n_[0]+q*8)} {f1(n_[1]+m*q*8)}', stroke='#a8606a', sw=17); s.path(f'M{f1(a[0])} {f1(a[1]-2)}L{f1(n_[0]+q*8)} {f1(n_[1]+m*q*8-2)}', stroke=CREAM_L, sw=11)
    c = on(P_, m, X0 + q * 126); s.path(f'M{f1(a[0])} {f1(a[1])}L{f1(c[0])} {f1(c[1])}', stroke=TEAL_D, sw=20); s.path(f'M{f1(a[0])} {f1(a[1]-3)}L{f1(c[0])} {f1(c[1]-3)}', stroke='#3ed6dc', sw=11)
    s.rect(O_[0] - 5, O_[1] - 24, 10, 38, IRON, r=4); s.rect(O_[0] - 14, O_[1] - 13, 28, 26, IRON, r=7); s.rect(O_[0] - 9, O_[1] - 8, 18, 5, '#8d7fd6', r=2.5)
    s.glove(*P_, Z)

# ------------------------------------------------------------------ autumn leaves
VE = '<path d="{}" fill="none" stroke="#6d1236" stroke-width="{}" stroke-linecap="round" opacity=".45"/>'
MA = [(0, -52), (7, -33), (18, -37), (14, -17), (29, -30), (32, -20), (49, -21), (41, -8), (48, 0), (24, 14), (28, 25), (5, 21)]
maple = symbol(f'<path d="{quad(*MA, *[(-x, y) for x, y in reversed(MA)])}"/>' + VE.format('M0 -38V48M0 18L33 -13M0 18L-33 -13M0 20L18 18M0 20L-18 18', 4.5))
oak = symbol('<path d="M0 -52C10 -52 14 -44 10 -36C22 -40 27 -27 15 -21C31 -23 32 -7 17 -4C31 -2 28 16 13 14C17 26 7 33 0 38C-7 33 -17 26 -13 14C-28 16 -31 -2 -17 -4C-32 -7 -31 -23 -15 -21C-27 -27 -22 -40 -10 -36C-14 -44 -10 -52 0 -52Z"/>' + VE.format('M0 -40V54M0 -18L12 -28M0 -18L-12 -28M0 0L16 -10M0 0L-16 -10M0 18L14 8M0 18L-14 8', 4))
elm = symbol('<path d="M0 -50C26 -32 29 12 0 40C-29 12 -26 -32 0 -50Z"/>' + VE.format('M0 -40V54M0 -14L13 -24M0 -14L-13 -24M0 4L15 -7M0 4L-15 -7M0 22L12 12M0 22L-12 12', 4))
LCOL = (GOLD, AMBER, ORANGE, RED, '#ff5a4a', '#c22647', '#ffe08a')

# ------------------------------------------------------------------ right bank: a carpet of leaves, a turtle
def reed(x, y, h, lean, w, col): s.path(f'M{f1(x-w/2)} {f1(y)}Q{f1(x-w/2+lean*.2)} {f1(y-h*.6)} {f1(x+lean)} {f1(y-h)}Q{f1(x+w/2+lean*.35)} {f1(y-h*.5)} {f1(x+w/2)} {f1(y)}Z', col)
BK = [(1215, 2230), (1330, 2176), (1450, 2146), (1560, 2110), (1640, 2068), (1730, 2040)]
s.path(sm([(x - 26, y + 6) for x, y in BK]) + 'V2230Z', '#0f4f7c'); s.path(sm([(x - 12, y - 2) for x, y in BK]) + 'V2230Z', '#b9f5ee'); s.path(sm(BK) + 'V2230Z', '#a8324a'); s.path(sm([(x + 16, y + 16) for x, y in BK]) + 'V2230Z', '#d9592f')
lf = random.Random(8); L_ = []
for n in range(150):
    x = lf.uniform(1230, 1715) if n < 110 else lf.uniform(1600, 1715); base = next((y0 + (y1 - y0) * (x - x0) / (x1 - x0) for (x0, y0), (x1, y1) in zip(BK, BK[1:]) if x0 <= x <= x1), 2040); y = base + 16 + lf.random() ** 1.1 * (2215 - base)
    if y < 2215 and not (x < 1300 and y < base + 20): L_.append((y, x, lf.choice((maple, oak, elm, maple)), lf.uniform(.34, .62) * (.7 + (y - 2040) / 420), lf.randint(0, 359), lf.choice(LCOL)))
s.raw(''.join(use(i, x, y, k, rot, c) for y, x, i, k, rot, c in sorted(L_)))
def turtle(x, y, k):
    with s.at(x, y, k):
        g, gd, sk, skd = '#3aa57a', '#1d6b5c', '#8fc95a', '#4f8f4a'
        s.ellipse(14, 15, 112, 12, '#6d1236'); s.path('M96 -22Q128 -16 142 -2Q116 0 92 -8Z', skd)
        s.path('M58 -16C84 -20 108 -6 116 14C104 20 78 20 66 14Z', skd); s.path('M-40 -18C-34 0 -44 12 -58 16H-104C-108 6 -92 -2 -80 -18Z', sk); s.path('M-60 16C-46 12 -36 0 -40 -18L-56 -18C-52 -4 -58 10 -76 16Z', skd); s.path('M-104 15l-9 2M-92 16l-6 4M80 17l5 4M96 16l7 3', stroke=PLUM, sw=4.5)
        s.path('M-74 -34C-92 -42 -100 -58 -112 -70L-94 -96C-78 -88 -62 -66 -52 -50Z', sk); s.path('M-78 -36C-96 -44 -104 -58 -113 -69L-107 -78C-96 -62 -82 -50 -62 -44Z', skd)
        s.path('M-92 -98C-108 -112 -142 -104 -146 -84C-148 -70 -130 -62 -112 -64C-98 -66 -84 -80 -92 -98Z', sk); s.path('M-146 -82C-148 -70 -130 -62 -112 -64C-104 -65 -96 -70 -92 -78C-108 -72 -128 -72 -146 -82Z', skd); s.path('M-104 -102Q-84 -84 -66 -58M-94 -102Q-76 -86 -58 -62', stroke='#ffe08a', sw=4.5); s.circle(-122, -91, 7.5, '#ffffff'); s.circle(-124, -90, 4.6, NIGHT); s.path('M-144 -80Q-132 -72 -118 -75', stroke=PLUM, sw=3.6)
        s.path('M-84 -24C-82 -84 -40 -112 8 -112C62 -112 102 -78 108 -24Z', g); s.path('M34 -109C80 -98 105 -66 108 -24H52C64 -56 58 -90 34 -109Z', gd)
        cp = s.clip('<path d="M-84 -24C-82 -84 -40 -112 8 -112C62 -112 102 -78 108 -24Z"/>'); s.raw(f'<g clip-path="{cp}">'); s.path('M-90 -70L-56 -78L-22 -92L4 -72L-6 -40L-46 -36L-56 -78M4 -72L40 -86M-22 -92L-14 -120M40 -86L62 -52L48 -20M40 -86L46 -120M-6 -40L-2 -20M-46 -36L-60 -20M62 -52L112 -60', stroke='#a6e07a', sw=5); s.raw('</g>')
        s.path('M-94 -30Q8 -44 118 -30Q120 -14 108 -12Q8 -22 -84 -12Q-96 -14 -94 -30Z', '#ffb02b'); s.path(''.join(f'M{-70+j*24} {f1(-30-4.5*(1-((j-3)/3.6)**2))}v10' for j in range(8)), stroke='#d9433c', sw=6); s.path('M-84 -12Q8 -22 108 -12Q100 0 80 0H-60Q-78 0 -84 -12Z', '#ffe9a8')
        s.path('M-48 -84Q-28 -100 0 -102', stroke='#a5ecc9', sw=6)
for a in ((1688, 2130, 330, 34, 20, '#ffc53d'), (1652, 2130, 270, -30, 18, '#e8a02f'), (1706, 2130, 400, -24, 20, '#ffb02b'), (1674, 2130, 210, 30, 16, '#2f9e7d')): reed(*a)
turtle(1566, 2122, .98)

# ------------------------------------------------------------------ left shallows: reeds, stones and a great blue heron
def cattail(x, y, h, lean, k=1):
    s.path(f'M{f1(x)} {f1(y)}Q{f1(x+lean*.2)} {f1(y-h*.6)} {f1(x+lean)} {f1(y-h)}', stroke='#c98a35', sw=6 * k); a = math.degrees(math.atan2(lean * .8, h * .4))
    with s.at(x + lean, y - h, k, a): s.path('M0 0V-26', stroke='#ffd257', sw=5); s.rect(-11, -2, 22, 74, '#8f4630', r=11); s.rect(2, -2, 9, 74, '#5f2a2c', r=5); s.path('M-5 8V46', stroke='#d98a55', sw=4)
def stone(x, y, w, h, c): s.path(lens(x - w * .75, y + 2, w * 1.5, h * .5), '#8fe9e4'); s.path(f'M{f1(x-w/2)} {f1(y)}C{f1(x-w*.5)} {f1(y-h*.9)} {f1(x-w*.1)} {f1(y-h*1.1)} {f1(x+w*.12)} {f1(y-h)}C{f1(x+w*.4)} {f1(y-h*.9)} {f1(x+w*.52)} {f1(y-h*.3)} {f1(x+w/2)} {f1(y)}Z', c); s.path(f'M{f1(x+w*.12)} {f1(y-h)}C{f1(x+w*.4)} {f1(y-h*.9)} {f1(x+w*.52)} {f1(y-h*.3)} {f1(x+w/2)} {f1(y)}H{f1(x+w*.05)}Q{f1(x+w*.28)} {f1(y-h*.5)} {f1(x+w*.12)} {f1(y-h)}Z', darken(c, .3)); s.path(f'M{f1(x-w*.34)} {f1(y-h*.45)}Q{f1(x-w*.24)} {f1(y-h*.82)} {f1(x-w*.04)} {f1(y-h*.86)}', stroke=lighten(c, .45), sw=5)
cattail(38, 2215, 474, 16); cattail(-4, 2215, 380, 18, .9)
for a in ((8, 2215, 520, -26, 20, '#e8a02f'), (62, 2215, 420, 40, 20, '#ffc53d'), (24, 2215, 330, 50, 18, '#2f9e7d'), (104, 2215, 250, 34, 18, '#ffb02b')): reed(*a)
def ribbon_shape(P):
    """closed smooth band along (x, y, width) points"""
    A_, B_ = [], []
    for j, (x, y, w) in enumerate(P):
        x0, y0, _ = P[max(0, j - 1)]; x1, y1, _ = P[min(len(P) - 1, j + 1)]; d = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        A_.append((x + nx * w / 2, y + ny * w / 2)); B_.append((x - nx * w / 2, y - ny * w / 2))
    return sm(A_) + 'L' + sm(B_[::-1])[1:] + 'Z'
def heron(x, y, k):
    with s.at(x, y, k):
        b, bl, w1, w2, n1, n2, ink = '#aebcf4', '#dbe2fd', '#7d90dc', '#3f4691', '#f1f3ff', '#b9c4ee', '#2a1648'
        def plume(x0, y0, x1, y1, bend, w, col):
            d = math.hypot(x1 - x0, y1 - y0); nx, ny = (y1 - y0) / d, -(x1 - x0) / d; mx, my = x0 + (x1 - x0) * .42, y0 + (y1 - y0) * .42
            s.path(f'M{f1(x0)} {f1(y0)}Q{f1(mx+nx*(bend+w))} {f1(my+ny*(bend+w))} {f1(x1)} {f1(y1)}Q{f1(mx+nx*(bend-w))} {f1(my+ny*(bend-w))} {f1(x0)} {f1(y0)}Z', col)
        for q in ((-30, 2), (18, 6)): s.path(lens(q[0] - 62, q[1], 124, 11) + lens(q[0] - 40, q[1] + 13, 80, 8), '#a8f2ec')
        s.path('M0 -200Q34 -160 30 -112Q18 -60 18 4', stroke='#4a2f63', sw=10); s.circle(30, -112, 8, '#4a2f63'); s.path('M-28 -200Q-44 -160 -38 -108Q-30 -56 -30 0', stroke='#8a5a86', sw=11); s.circle(-38, -108, 9, '#8a5a86'); s.path('M-32 -196Q-46 -160 -41 -112M-41 -102Q-34 -56 -34 -4', stroke='#b98aae', sw=3.5)
        s.path('M-52 -206Q-48 -166 -37 -154Q-18 -174 -6 -204ZM-16 -206Q10 -174 27 -156Q36 -182 28 -212Z', '#d96f4a')
        s.path('M-88 -232L-166 -160L-140 -158L-156 -146L-80 -180Z', w2)
        s.path('M56 -312C18 -332 -48 -306 -92 -256C-116 -228 -134 -204 -152 -180C-112 -180 -84 -182 -54 -186C-8 -188 44 -200 70 -238C86 -262 84 -300 56 -312Z', b); s.path('M-54 -186C-8 -188 44 -200 70 -238C77 -249 80 -262 79 -276C58 -236 4 -212 -72 -206C-98 -204 -126 -194 -152 -180C-112 -180 -84 -182 -54 -186Z', '#8193da')
        s.path('M38 -300C-4 -322 -58 -288 -96 -244C-118 -218 -136 -196 -160 -168C-112 -182 -62 -194 -22 -212C16 -230 46 -262 38 -300Z', w1); s.path('M-34 -232C-82 -212 -122 -190 -166 -160C-124 -168 -78 -182 -22 -212Z', w2); s.path('M-58 -262C-84 -236 -108 -210 -128 -186M-26 -276C-56 -246 -76 -228 -100 -208', stroke='#5c6cc0', sw=5)
        for a_ in ((44, -306, -88, -236, 14, 13, bl), (48, -300, -66, -212, 12, 13, '#c3cdf8'), (52, -292, -36, -196, 8, 13, bl)): plume(*a_)
        for a_ in ((50, -286, 42, -190, 0, 13, n2), (62, -286, 62, -180, 0, 14, n1), (74, -288, 84, -194, 0, 13, n2), (80, -292, 100, -214, 0, 11, n1)): plume(*a_)
        N = [(52, -212, 2), (57, -246, 27), (65, -286, 38), (66, -328, 29), (42, -368, 23), (26, -406, 21), (37, -444, 21), (70, -470, 24)]
        s.path(ribbon_shape(N), n1); s.path(ribbon_shape([(x_ - w_ * .3, y_ + (3 if j > 5 else 0), w_ * .42 if j > 2 else (1.5, 5, 13)[j]) for j, (x_, y_, w_) in enumerate(N)]), n2); s.path('M78 -290Q78 -322 62 -346M49 -362Q36 -380 35 -402', stroke=w2, sw=4.5, dash='9 10')
        s.path('M58 -486C72 -498 100 -494 108 -480C114 -466 102 -454 84 -454C66 -454 52 -466 58 -486Z', '#ffffff'); s.path('M108 -478C96 -496 66 -502 50 -486C34 -478 8 -470 -26 -440C2 -452 34 -458 60 -466C72 -480 92 -484 108 -478Z', ink)
        s.path('M100 -490L222 -460L100 -463Z', '#ff9320'); s.path('M101 -474L222 -460L97 -455Z', '#c4411f'); s.circle(94, -474, 6.8, '#ffd83a'); s.circle(95.500, -474, 3.8, NIGHT)
stone(284, 2170, 92, 40, '#8f7bbf'); heron(178, 2134, 1.0); stone(214, 2198, 130, 48, '#6f5f9e'); stone(350, 2198, 70, 28, '#a58fcf')
for a in ((132, 2215, 190, -26, 18, '#2f9e7d'), (30, 2215, 210, 18, 24, '#ffd257'), (74, 2215, 150, -30, 20, '#ff9a3c'), (316, 2215, 150, 26, 16, '#ffc53d'), (338, 2215, 110, -18, 16, '#2f9e7d')): reed(*a)

# ------------------------------------------------------------------ leaves adrift
for x, y, i, k, rot, c in ((452, 2092, maple, .62, 24, RED), (518, 2160, oak, .8, -62, GOLD), (640, 2058, elm, .46, 70, ORANGE), (410, 2166, elm, .48, 128, AMBER), (1112, 2144, maple, .86, -28, ORANGE), (1178, 2078, oak, .58, 96, GOLD), (1206, 2166, elm, .6, 40, RED), (1262, 2058, maple, .52, 160, '#ff5a4a'), (366, 2050, oak, .46, 20, ORANGE), (1146, 2014, elm, .4, 110, AMBER), (916, 2180, elm, .54, 84, '#ffe08a')):
    s.path(lens(x - 74 * k, y + 20 * k, 148 * k, 20 * k), '#0f4f7c', opacity=.6); s.path(f'M{f1(x-70*k)} {f1(y+26*k)}Q{f1(x)} {f1(y+58*k)} {f1(x+70*k)} {f1(y+26*k)}', stroke='#86e6e2', sw=5); s.raw(use(i, x, y, k, rot, c))

s.save('/home/user/sky-book/art/open-harvard.svg')
