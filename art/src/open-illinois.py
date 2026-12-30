import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('illinois')
s = Scene('open-illinois', u.palette, w=1700, h=2200, title=u.name.replace('\n', ' ') + ' under its sky of GPU stars',
          desc='A starry summer dusk over a university in corn country: a stone bell tower with a red roof, a computing hall that glows mint green, '
               'peach thunderclouds, and Chip in a straw hat measuring a giant corn plant while a squirrel runs off with an ear of corn.')
R = random.Random(41)

# ------------------------------------------------------------------ geometry that the star field must respect
HZ, VX = 1590, 872                       # horizon and vanishing point of the field rows
TX, TY = 1268, 1605                      # Altgeld tower: centre and ground line
# thunderheads: (x, y, radius, tone)  drawn back to front; tone 0 = sunlit top ... 3 = shaded foot
FAR = [(-30, 1395, 120), (150, 1372, 130), (296, 1366, 125), (1010, 1400, 120), (1110, 1370, 105), (1215, 1400, 120), (1330, 1380, 115), (1700, 1400, 130)]
MAIN = [(640, 1118, 92, 0), (712, 1132, 74, 0), (566, 1160, 78, 0), (780, 1186, 74, 0), (508, 1222, 68, 0), (446, 1262, 82, 0), (846, 1258, 80, 0), (600, 1226, 98, 1), (708, 1238, 100, 1),
        (908, 1318, 68, 0), (384, 1344, 84, 1), (936, 1366, 78, 1), (330, 1398, 66, 1), (500, 1330, 104, 1), (640, 1344, 112, 2), (790, 1340, 108, 2),
        (312, 1450, 84, 2), (1000, 1436, 76, 2), (424, 1440, 108, 2), (570, 1452, 118, 3), (720, 1456, 122, 3), (872, 1450, 112, 3)]
RIGHT = [(1536, 1190, 84, 0), (1606, 1202, 72, 0), (1470, 1240, 72, 0), (1668, 1258, 76, 0), (1722, 1300, 80, 0), (1556, 1290, 98, 1), (1406, 1316, 70, 0), (1476, 1350, 96, 1), (1656, 1372, 106, 2),
         (1346, 1400, 72, 1), (1310, 1462, 80, 2), (1424, 1450, 104, 2), (1556, 1450, 116, 3), (1690, 1462, 112, 3)]
LEFT = [(20, 1246, 84, 0), (98, 1264, 70, 0), (-52, 1330, 96, 1), (168, 1308, 68, 0), (74, 1350, 98, 1), (232, 1372, 74, 1), (10, 1436, 104, 2), (150, 1440, 104, 2), (262, 1456, 82, 2), (80, 1510, 90, 3), (236, 1520, 80, 3)]

def top(x):
    """highest thing at this x: clouds, or the bell tower"""
    y = 1330
    for q in FAR + MAIN + RIGHT + LEFT:
        d = x - q[0]
        if abs(d) < q[2]: y = min(y, q[1] - math.sqrt(q[2] ** 2 - d * d))
    d = x - TX + 4
    if abs(d) < 112: y = min(y, TY - 702 + abs(d) * 1.8 - 8)          # red pyramid roof
    if abs(abs(x - TX) - 88) < 30: y = min(y, TY - 596)               # stone caps on its corners
    if abs(d) < 14: y = min(y, TY - 706)
    return y - 6
s.opener(u.rank, u.name, u.counts, skyline=[(x, min(top(x - 8), top(x), top(x + 8))) for x in range(0, 1701, 10)], sky=['#0a1242', '#1a4496', '#3558b4'])

# soft ribbons of paler air, slipped in behind the stars
band = ''
for y, a, ph in ((610, 46, .4), (780, 40, 2.2), (930, 34, 4.0), (1070, 28, 5.6)):
    P = [(x, y + a * math.sin(x / 270 + ph) + a * .4 * math.sin(x / 121 + ph * 2)) for x in range(-20, 1741, 80)]
    band += '<path d="M' + ' '.join(f'{f1(x)} {f1(q)}' + ('L' if i < len(P) - 1 else '') for i, (x, q) in enumerate(P)) + 'V1700H-20Z" fill="#8fb4ff" opacity=".055"/>'
s.out.insert(1, band)

# ------------------------------------------------------------------ helpers
def smooth(pts, close=False):
    """soft curve through the midpoints of a point list"""
    m = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    if close:
        a = m(pts[-1], pts[0]); d = f'M{f1(a[0])} {f1(a[1])}'
        for i, p in enumerate(pts): q = m(p, pts[(i + 1) % len(pts)]); d += f'Q{f1(p[0])} {f1(p[1])} {f1(q[0])} {f1(q[1])}'
        return d + 'Z'
    d = f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(1, len(pts) - 1): q = m(pts[i], pts[i + 1]) if i < len(pts) - 2 else pts[-1]; d += f'Q{f1(pts[i][0])} {f1(pts[i][1])} {f1(q[0])} {f1(q[1])}'
    return d
def bez(p, t):
    a, b, c, d = p; v = 1 - t
    return tuple(v ** 3 * a[i] + 3 * v * v * t * b[i] + 3 * v * t * t * c[i] + t ** 3 * d[i] for i in (0, 1))
def blade(p, W, n=9, base=.5, peak=.32):
    """outline of a leaf along a cubic curve: centre line, upper edge, lower edge"""
    C, A, B = [], [], []
    for i in range(n + 1):
        t = i / n; x, y = bez(p, t); x2, y2 = bez(p, min(1, t + .02)); x1, y1 = bez(p, max(0, t - .02)); dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1
        w = W / 2 * (base + (1 - base) * math.sin(math.pi / 2 * min(1, t / peak))) * (1 - t ** 2.4)
        C.append((x, y)); A.append((x - dy / L * w, y + dx / L * w)); B.append((x + dy / L * w, y - dx / L * w))
    return C, A, B
def leaf(p, W, c1, c2, rib=None, n=9, base=.5):
    """a two-tone leaf with a light rib; the darker half is the lower one"""
    C, A, B = blade(p, W, n, base)
    if sum(q[1] for q in A) < sum(q[1] for q in B): A, B = B, A          # A = lower edge
    out = lambda E, F: smooth(E) + 'L' + smooth(F[::-1])[1:] + 'Z'
    s.path(out(B, A), c1); s.path(out(C, A), c2)
    if rib: s.path(smooth(C[:-1]), stroke=rib, sw=max(2.5, W * .085))
def use(i, x, y, k=1, flip=False, rot=0, ky=None):
    s.raw(f'<use href="#{i}" transform="translate({f1(x)} {f1(y)})' + (f' rotate({f1(rot)})' if rot else '') + f' scale({"-" if flip else ""}{k:.3f} {(ky or k):.3f})"/>')
@contextlib.contextmanager
def symbol(i):
    """draw once into <defs>, place with use()"""
    keep, s.out = s.out, []
    yield
    s.defs.append(f'<g id="{i}">{"".join(s.out)}</g>'); s.out = keep
def vgrad(y0, y1, *cols):
    i = s._id(); n = len(cols) - 1
    s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="0" y1="{y0}" x2="0" y2="{y1}">' + ''.join(f'<stop offset="{k/n:.2f}" stop-color="{c}"/>' for k, c in enumerate(cols)) + '</linearGradient>'); return f'url(#{i})'
def arch(x, y, w, h):
    """round-headed opening; x = centre, y = sill, h = full height"""
    r = w / 2; return f'M{f1(x-r)} {f1(y)}V{f1(y-h+r)}A{f1(r)} {f1(r)} 0 0 1 {f1(x+r)} {f1(y-h+r)}V{f1(y)}Z'

# ------------------------------------------------------------------ 1  thunderclouds, lit by the last sun from the left
def rim(x, y, r, col, w=.085, a0=172, a1=292):
    """crescent of light on the upper left edge of a round thing"""
    A, B = math.radians(a0), math.radians(a1); p = (x + r * math.cos(A), y + r * math.sin(A)); q = (x + r * math.cos(B), y + r * math.sin(B)); r2 = r * (1 + w * 2.2)
    return f'M{f1(p[0])} {f1(p[1])}A{f1(r)} {f1(r)} 0 0 1 {f1(q[0])} {f1(q[1])}A{f1(r2)} {f1(r2)} 0 0 0 {f1(p[0])} {f1(p[1])}Z'
def puffs(cl, tones, rims):
    for x, y, r, k in cl: s.circle(x, y, r, tones[k]); s.path(rim(x, y, r, 0), rims[k])
for x, y, r in FAR: s.circle(x, y, r, '#5a77d4')
s.rect(-2, 1400, 1704, 260, '#5a77d4')
for x, y, r in FAR: s.path(rim(x, y, r, 0), '#8aa0ee')
G = lambda *c: s.grad(*c, angle=62)
warm = [G('#fff0dc', '#ffd3b4', '#ffab95'), G('#ffe0c4', '#ffb89c', '#f58c8b'), G('#ffcda9', '#ff9c89', '#d6719a'), G('#ffb393', '#ef7f8f', '#a25fa6')]
lite = ['#fffbf2', '#fff2df', '#ffe4c8', '#ffd2b0']
puffs(LEFT, warm, lite); puffs(RIGHT, warm, lite); puffs(MAIN, warm, lite)
for i, (x, y) in enumerate(((548, 1246), (592, 1227), (594, 1263), (637, 1209), (642, 1279), (683, 1192), (691, 1296))):       # geese heading south, the leader and every neck to the left
    k = 1.06 + (i % 3) * .06; w = 9 if i % 2 else 13
    with s.at(x, y, k, 4):
        s.path(f'M-13 {-w-1}Q-5 {-w-2} 1 -1Q8 {-w-4} 20 {-w-3}Q11 {-w+4} 7 4Q1 7 -4 4Q-7 {-w+6} -13 {-w-1}Z', '#7a3f70')          # wings
        s.path('M-10 3.6Q-4 -.4 4 .8L14 1.8L12.4 6Q6 8.4 0 7.6Q-6 7 -10 5.6Z', '#7a3f70')                                            # body and tail
        s.path('M-3 4.4Q-10 5 -17.5 2', stroke='#7a3f70', sw=3.2); s.circle(-18.3, 1.5, 2.5, '#7a3f70'); s.poly([(-19.4, -.6), (-24.6, 2), (-19.2, 3.6)], '#7a3f70')   # stretched neck, head and beak
s.rect(-2, 1506, 1704, 130, vgrad(1506, 1625, '#b9679f', '#ff9682', '#ffdc90'))
for x, y, w in ((90, 1530, 190), (330, 1548, 150), (690, 1532, 170), (1090, 1540, 160)):      # scraps of cloud under the storm base
    s.path(f'M{x-w/2} {y}q{w*.12:.0f} -20 {w*.3:.0f} -10q{w*.2:.0f} -18 {w*.38:.0f} 0q{w*.18:.0f} -6 {w*.32:.0f} 10Z', '#d9789d')

# ------------------------------------------------------------------ 2  campus on the horizon
def billow(cx, cy, w, h, cols, seed=0, n=8):
    """tree crown in the same round language as the clouds: cols = (shade, body, lit)"""
    r = random.Random(f'b{cx}{cy}{seed}'); L = []
    for i in range(n):
        a = 2 * math.pi * i / n + r.uniform(-.2, .2); q = r.uniform(.22, .30) * min(w, h) * (1.12 if math.sin(a) < 0 else .95)
        L.append((cx + math.cos(a) * (w / 2 - q), cy + math.sin(a) * (h / 2 - q), q))
    L.sort(key=lambda p: p[1])
    s.raw(f'<g fill="{cols[0]}">' + ''.join(f'<circle cx="{f1(x+w*.03)}" cy="{f1(y+h*.045)}" r="{f1(q)}"/>' for x, y, q in L) + '</g>')
    s.raw(f'<g fill="{cols[1]}"><ellipse cx="{f1(cx)}" cy="{f1(cy)}" rx="{f1(w*.36)}" ry="{f1(h*.36)}"/>' + ''.join(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(q)}"/>' for x, y, q in L) + '</g>')
    s.path(''.join(rim(x, y, q, 0, .11, 165, 300) for x, y, q in L if x < cx + w * .26 and y < cy + h * .2) + ''.join(rim(cx + dx * w, cy + dy * h, min(w, h) * .15, 0, .16, 165, 300) for dx, dy in ((-.14, -.04), (.12, -.13), (.05, .17), (-.24, .15))), cols[2])
    s.path(''.join(rim(x, y, q, 0, .05, 200, 285) for x, y, q in L if y < cy - h * .12 and x < cx + w * .3), '#ffb79a', opacity=.62)
def bigtree(x, y, h, w, cols, seed=0, trunk='#4a2745'):
    s.path(f'M{f1(x-h*.045)} {f1(y)}Q{f1(x-h*.02)} {f1(y-h*.2)} {f1(x-h*.03)} {f1(y-h*.45)}H{f1(x+h*.035)}Q{f1(x+h*.02)} {f1(y-h*.2)} {f1(x+h*.055)} {f1(y)}Z', trunk)
    s.path(f'M{f1(x)} {f1(y-h*.28)}L{f1(x-w*.17)} {f1(y-h*.46)}M{f1(x)} {f1(y-h*.24)}L{f1(x+w*.16)} {f1(y-h*.44)}', stroke=trunk, sw=h * .032)
    billow(x, y - h * .63, w, h * .74, cols, seed)
T0 = ('#163f60', '#1b5a70', '#33878a'); T1, T2, T3, T4 = ('#154a63', '#1d6470', '#2f8a86'), ('#125a5a', '#1c7a6b', '#45b08a'), ('#126049', '#22916a', '#72cf8e'), ('#1a6a4a', '#33a566', '#9be08c')

# auditorium dome behind the trees
def dome(x, y, k):
    with s.at(x, y, k):
        s.rect(-104, -8, 208, 70, '#b8453f'); s.rect(52, -8, 52, 70, '#8d3143')
        s.path('M-92 -14C-84 -62 -46 -98 0 -100C46 -98 84 -62 92 -14Z', G('#7ff0d2', '#2fb89c', '#1b8583')); s.path('M20 -99C58 -90 86 -58 92 -14H48C50 -52 42 -80 20 -99Z', '#17736f', opacity=.75)
        s.path('M-62 -14C-56 -56 -36 -86 -12 -98M-30 -14C-27 -54 -18 -84 -5 -99M4 -14V-99M36 -14C34 -54 24 -84 11 -99M66 -14C60 -56 40 -86 18 -98', stroke='#176f6f', sw=3.5)
        s.rect(-34, -112, 68, 15, '#1b5b68', r=4); s.path('M-28 -112v-8M-14 -112v-8M0 -112v-8M14 -112v-8M28 -112v-8', stroke='#1b5b68', sw=4); s.rect(-37, -122, 74, 5, '#53d3b5', r=2); s.circle(0, -128, 7, '#ffcf4a'); s.rect(-1.5, -144, 3, 14, '#ffcf4a')
        s.rect(-112, -18, 224, 13, '#53d3b5', r=2); s.rect(40, -18, 72, 13, '#2a9d8d', r=2); s.rect(-104, 4, 208, 10, '#ffe3c0'); s.rect(52, 4, 52, 10, '#d9a99a')
dome(842, 1462, .94)
# woods behind the halls
for x, y, w, h, q in ((345, 1560, 130, 130, 0), (440, 1532, 180, 180, 1), (575, 1522, 180, 196, 0), (690, 1518, 150, 170, 1), (756, 1504, 140, 150, 0), (822, 1514, 150, 142, 1), (916, 1510, 160, 156, 0), (1010, 1520, 150, 160, 1), (1100, 1512, 150, 190, 1), (1170, 1546, 130, 140, 0), (1660, 1500, 220, 230, 0)):
    billow(x, y, w, h, T1 if q else T0, 3)

# brick hall with a white cupola, on the left
def union(x, y, k=1):
    b, d, c = '#d65645', '#a83a44', '#fff0dc'
    with s.at(x, y, k):
        s.poly([(-190, -118), (-150, -178), (150, -178), (190, -118)], '#50639f'); s.poly([(70, -178), (150, -178), (190, -118), (96, -118)], '#38487f')
        for q in (-128, 82): s.rect(q - 11, -204, 24, 46, b); s.rect(q + 5, -204, 8, 46, d); s.rect(q - 14, -208, 30, 8, c)
        s.rect(-184, -120, 368, 120, b); s.rect(96, -120, 88, 120, d); s.rect(-192, -124, 384, 10, c); s.rect(-184, -46, 368, 5, '#f3c9ae'); s.rect(-184, -12, 368, 12, '#f3c9ae')
        for q in (-104, -52, 52, 104): s.poly([(q - 13, -142), (q, -158), (q + 13, -142)], c); s.rect(q - 11, -143, 22, 21, c); s.rect(q - 6, -139, 12, 15, '#ffd66b')
        s.rect(-26, -196, 52, 24, c); s.rect(8, -196, 18, 24, '#d8c3cf'); s.rect(-19, -232, 38, 38, c); s.rect(6, -232, 13, 38, '#d8c3cf'); s.path(arch(-7, -198, 11, 27), '#38487f'); s.path(arch(9, -198, 8, 27), '#38487f'); s.rect(-24, -237, 48, 7, c)
        s.path('M-21 -237C-19 -258 -8 -264 0 -266C8 -264 19 -258 21 -237Z', '#2fc2a0'); s.path('M4 -265C12 -262 19 -256 21 -237H9Z', '#1c8f80'); s.line(0, -266, 0, -288, '#ffcf4a', 4); s.circle(0, -289, 4, '#ffcf4a'); s.circle(0, -184, 9, '#ffffff', '#50639f', 2.5)
        for i in range(11):
            q = -165 + i * 33; lit = i not in (2, 6, 9)
            s.rect(q - 8, -104, 16, 24, c); s.rect(q - 6, -102, 12, 20, '#ffd66b' if lit else '#5b2348'); s.rect(q - 8, -74, 16, 24, c); s.rect(q - 6, -72, 12, 20, '#ffd66b' if (i * 5) % 4 else '#5b2348'); s.path(arch(q, -13, 17, 29), c); s.path(arch(q, -13, 12, 26), '#ffd66b' if i % 4 != 1 else '#5b2348')
union(52, 1604, .94)

# the computing hall: a long glass front full of racks, and three cooling towers
def computehall(x, y):
    with s.at(x, y):
        s.ellipse(150, 4, 250, 24, '#8df5dc', opacity=.35)
        # cooling towers on its right, with steam
        for i, q in enumerate((312, 358, 404)):
            pl = [(1, -106, 11), (-3, -121, 14), (9, -130, 15), (6, -150, 18), (24, -152, 16), (20, -172, 17), (37, -178, 13)]; e = (i % 2) * 6
            s.raw('<g fill="#e3d3e6">' + ''.join(f'<circle cx="{q+22+a}" cy="{b-e+3}" r="{c}"/>' for a, b, c in pl) + '</g><g fill="#fff6ee">' + ''.join(f'<circle cx="{q+19+a}" cy="{b-e}" r="{c}"/>' for a, b, c in pl) + '</g>')
            s.poly([(q + 4, -80), (q + 9, -98), (q + 31, -98), (q + 36, -80)], '#ffffff'); s.poly([(q + 23, -98), (q + 31, -98), (q + 36, -80), (q + 25, -80)], '#b7c4ee'); s.ellipse(q + 20, -98, 11, 3.4, '#3a3f86')
            s.rect(q, -80, 40, 80, '#eef2ff'); s.rect(q + 27, -80, 13, 80, '#aebcec'); s.rect(q - 2, -84, 44, 8, '#ff7a66'); s.rect(q + 27, -84, 15, 8, '#c94a58')
            s.path(''.join(f'M{q+5} {-66+j*9}h17' for j in range(5)), stroke='#8ea1dd', sw=3.5)
        # hall
        s.rect(0, -104, 300, 104, '#e4ebff'); s.rect(212, -104, 88, 104, '#e2604c'); s.rect(270, -104, 30, 104, '#ab3b49'); s.path(''.join(f'M212 {-92+j*13}h88' for j in range(7)), stroke='#c94a47', sw=2)
        s.rect(6, -96, 206, 88, s.grad('#d8fff2', '#7df2d6', '#2fc7b2'))
        for i in range(11):
            q = 12 + i * 18.2
            if i not in (7, 8, 9): s.rect(q, -72, 13, 60, '#164a72', r=1.5); s.path(''.join(f'M{f1(q+3)} {-66+j*8}h7' for j in range(6)), stroke='#5ff0d0' if i % 3 else '#ffd23f', sw=2.6, cap='butt')
        s.rect(6, -84, 206, 4, '#ffffff'); s.path(''.join(f'M{f1(6+j*18.72)} -96V-8' for j in range(12)), stroke='#ffffff', sw=2.6, cap='butt')
        s.rect(144, -60, 46, 60, '#ffffff'); s.rect(148, -56, 18, 56, '#ffe9a0'); s.rect(168, -56, 18, 56, '#ffe9a0'); s.rect(136, -66, 62, 8, '#ff7a66', r=2)
        s.rect(0, -8, 300, 8, '#b7c4ee'); s.rect(-14, -114, 328, 13, '#ffffff', r=2); s.rect(212, -114, 102, 13, '#c3cff3', r=2); s.rect(-4, -101, 308, 5, '#5a77c0', opacity=.55)
bigtree(668, 1606, 128, 104, T2, 1)
i = s._id('g'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="#9dffe6" stop-opacity=".85"/><stop offset=".45" stop-color="#5ff0d0" stop-opacity=".38"/><stop offset="1" stop-color="#5ff0d0" stop-opacity="0"/></radialGradient>')
s.ellipse(812, 1556, 300, 150, f'url(#{i})')
computehall(706, 1605)

# the bell tower and its hall
def altgeld(x, y):
    L, M, D, X, H = '#dc957a', '#bd6f64', '#8c485b', '#4d2446', '#f8c8a4'      # lit stone, half tone, shaded stone, dark openings, bright edges
    glow = s.grad('#fff0a8', '#ffcf4a', '#ff9a3f'); r = random.Random(5)
    def blocks(x0, x1, y0, y1, n, c):
        d = ''
        for _ in range(n): w = r.choice((11, 15, 19)); d += f'M{f1(r.uniform(x0, x1-w))} {f1(y0+13*r.randrange(int((y1-y0)/13)))}h{w}v8h-{w}z'
        s.path(d, c)
    def course(x0, xm, x1, yy, h=8): s.rect(x0, yy, xm - x0, h, H); s.rect(xm, yy, x1 - xm, h, M)
    def turret(cx, rr, h, dark=False):
        c = s.grad('#b8685f', '#8c485b', '#5e2f4e', angle=0) if dark else s.grad('#f3b592', '#cd806c', '#8c485b', angle=0)
        s.rect(cx - rr, -h, rr * 2, h, c); s.path(''.join(f'M{f1(cx-rr)} {-h+16+j*17}h{f1(rr*2)}' for j in range(int(h / 17) - 1)), stroke=D, sw=1.8, opacity=.55, cap='butt')
        s.rect(cx - rr - 4, -h - 7, rr * 2 + 8, 11, D if dark else H, r=2)
        for j in range(5):
            a, b = rr * (1.12 - j * .22), rr * (.98 - j * .22); yy = -h - 7 - j * rr * .82
            s.poly([(cx - a, yy), (cx - b, yy - rr * .82), (cx + b, yy - rr * .82), (cx + a, yy)], M if dark else L); s.poly([(cx + a * .15, yy), (cx + b * .1, yy - rr * .82), (cx + b, yy - rr * .82), (cx + a, yy)], D); s.rect(cx - a, yy - 2.5, a * 2, 3, D if j else H)
        s.circle(cx, -h - 11 - 5 * rr * .82, rr * .26, H)
    with s.at(x, y):
        # tiled roofs behind
        s.poly([(230, -330), (560, -330), (600, -226), (300, -226)], '#e8503f'); s.path('M250 -308H568M268 -286H578M284 -264H586M300 -244H594', stroke='#c23a40', sw=3.5)
        # hall with its gable
        s.poly([(80, 0), (80, -236), (238, -362), (396, -236), (396, 0)], L); blocks(96, 392, -224, -8, 46, '#cc806c'); blocks(96, 392, -224, -8, 26, '#ecab8c'); blocks(190, 292, -308, -238, 9, '#cc806c')
        s.path('M74 -230L238 -361L402 -230', stroke='#b2604f', sw=17, cap='butt'); s.path('M74 -236L238 -367L402 -236', stroke='#eba98a', sw=10, cap='butt'); s.circle(238, -373, 9, '#eba98a')
        s.circle(238, -318, 11, H); s.circle(238, -318, 7, X)
        for q in (202, 226, 250, 274): s.path(arch(q, -242, 17, 48), H); s.path(arch(q, -244, 11, 43), glow if q != 250 else X)
        for q in (148, 238, 328):
            s.path(arch(q, -128, 74, 92), H); s.path(arch(q, -128, 60, 84), M); s.path(arch(q - 13.5, -128, 21, 58), X); s.path(arch(q + 13.5, -128, 21, 58), X); s.path(arch(q - 13.5, -129, 16, 54), glow); s.path(arch(q + 13.5, -129, 16, 54), glow if q != 328 else '#7a3a56'); s.circle(q, -192, 7, H)
        s.rect(80, -126, 316, 9, H); s.rect(80, -117, 316, 5, '#b2604f')
        # round Romanesque doorway
        for j in range(13):
            a, b = math.pi * (1 + j / 13), math.pi * (1 + (j + 1) / 13); p = [(238 + rr * math.cos(t), -52 + rr * math.sin(t)) for rr, t in ((44, a), (71, a), (71, b), (44, b))]; s.poly(p, H if j % 2 else '#e7a486')
        s.rect(167, -52, 27, 52, '#e7a486'); s.rect(282, -52, 27, 52, '#cc806c'); s.path(arch(238, 0, 88, 96), X); s.path(arch(238, 0, 74, 88), '#7a3a56'); s.path('M203 -53A35 35 0 0 1 273 -53Z', glow); s.path('M238 -53V-88M238 -53L212 -76M238 -53L264 -76', stroke=X, sw=3)
        s.rect(207, -48, 29, 48, '#a8542f'); s.rect(240, -48, 29, 48, '#8c4030'); s.rect(212, -42, 19, 22, glow); s.rect(245, -42, 19, 22, glow)
        s.path(arch(350, -34, 44, 62), H); s.path(arch(350, -34, 30, 54), X); s.path(arch(350, -34, 22, 48), glow); s.path(arch(120, -34, 34, 56), H); s.path(arch(120, -34, 21, 48), X)
        for j in range(4): s.rect(180 - j * 9, -14 + j * 6, 116 + j * 18, 6, H if j % 2 == 0 else '#c98a78')
        # eight-sided turret on the right
        s.rect(396, -246, 34, 246, L); s.rect(430, -246, 46, 246, M); s.rect(476, -246, 30, 246, D); blocks(398, 478, -236, -10, 12, '#d58a72')
        for q, w in ((413, 14), (453, 20), (491, 12)): s.path(arch(q, -150, w, 62), X); s.path(arch(q, -151, w - 5, 56), glow); s.path(arch(q, -40, w, 52), X)
        s.poly([(386, -246), (450, -362), (516, -246)], '#c98a78'); s.poly([(450, -362), (516, -246), (470, -246)], D); s.path('M398 -266H505M411 -288H493M424 -310H480M436 -332H468', stroke='#7a3f55', sw=3.5); s.rect(384, -252, 134, 11, H); s.rect(470, -252, 48, 11, M)
        # tower: lit face, shaded face
        s.rect(-88, -506, 110, 506, L); s.rect(20, -506, 66, 506, D); blocks(-78, 12, -500, -10, 60, '#c97b69'); blocks(-78, 12, -500, -10, 30, '#efb193'); blocks(36, 84, -500, -10, 24, '#7a3c52')
        s.rect(-88, -14, 174, 14, M); course(-88, 20, 86, -214); course(-88, 20, 86, -404); course(-88, 20, 86, -462, 7); course(-88, 20, 86, -92, 7)
        for i, q in enumerate((-62.5, -37, -11.5)):          # three tall belfry arches
            s.path(arch(q, -214, 23.5, 184), H); s.path(arch(q, -214, 18, 180), X); s.path(arch(q, -215, 14, 177), glow)
            for yb in (-340, -262):
                s.path(f'M{q-7} {yb+15}c3 -4 2 -14 7 -16c5 2 4 12 7 16Z', '#8a3f3c'); s.circle(q, yb + 17, 2.4, '#8a3f3c')
            s.path(f'M{q-8} -362h16M{q-8} -310h16M{q-8} -284h16M{q-8} -232h16', stroke=X, sw=4, cap='butt')
        for q in (41, 54.5, 68): s.path(arch(q, -214, 11.5, 180), X); s.path(arch(q, -215, 7.5, 176), '#ff9a3f'); s.path(f'M{q-4} -362h8M{q-4} -310h8M{q-4} -258h8', stroke=X, sw=4, cap='butt')
        for q in (-66, -47.5, -29, -10.5): s.path(arch(q, -413, 14, 38), H); s.path(arch(q, -413, 9.5, 35), X)
        for q in (40, 54, 68): s.path(arch(q, -413, 9, 36), X)
        for q in (-52, -18): s.path(arch(q, -112, 27, 66), H); s.path(arch(q, -112, 18, 60), glow)
        s.path(arch(53, -112, 17, 58), X); s.path(arch(53, -112, 11, 54), '#ff9a3f'); s.path(arch(-35, -22, 17, 44), X); s.path(arch(53, -22, 11, 42), X)
        s.path(''.join(f'M{f1(-78+j*9.6)} -478v11' for j in range(10)), stroke=H, sw=5, cap='butt'); s.path(''.join(f'M{f1(40+j*7.6)} -478v11' for j in range(6)), stroke=M, sw=4, cap='butt')
        # red pyramid roof
        s.poly([(-104, -506), (24, -506), (-4, -684)], '#ff6b4c'); s.poly([(24, -506), (98, -506), (-4, -684)], '#c0353f')
        for j in range(1, 12):
            f = j / 12.2; yy = -506 - 178 * f; s.line(-104 + 100 * f, yy, 24 - 28 * f, yy, '#e04d3e', 3.4); s.line(24 - 28 * f, yy, 98 - 102 * f, yy, '#98273a', 3.2)
        s.path('M24 -506L-4 -684', stroke='#ffa184', sw=6); s.rect(-6.5, -692, 5, 10, H); s.circle(-4, -693, 5.5, H); s.poly([(-7, -697), (-4, -704), (-1, -697)], H); s.rect(-10, -686, 12, 5, H, r=2)
        s.rect(-104, -512, 128, 12, H); s.rect(24, -512, 76, 12, M)
        turret(87, 13, 508, True); turret(-90, 15, 508); turret(20, 17, 512)
altgeld(TX, TY)
for x, y, h, w, q in ((1690, 1612, 236, 170, T2),): bigtree(x, y, h, w, q, 2)

# ------------------------------------------------------------------ 3  lawn, and the corn of the Morrow Plots
px = lambda X, y: VX + (X - VX) * (y - HZ) / (2200 - HZ)          # a field line that meets the bottom edge at X, seen at height y
LL, LR = 655, 1190                                               # the grass lane at the bottom edge
s.rect(-2, 1602, 1704, 240, vgrad(1602, 1660, '#74dd97', '#2f9f72')); s.rect(-2, 1602, 1704, 4, '#b9f5b4')
s.path('M1424 1605h162l22 8H1406Z', '#ffe7c4'); s.path('M1452 1612h104q8 14 60 22t120 8v20q-120 -2 -190 -14t-130 -36Z', '#ffd9a8')
for x, y, w in ((312, 1612, 60), (366, 1616, 74), (560, 1612, 50), (1156, 1616, 58), (1640, 1622, 70), (634, 1612, 44)): s.path(f'M{x-w/2} {y}a{w*.25:.0f} {w*.3:.0f} 0 0 1 {w*.3:.0f} {-w*.28:.0f}a{w*.28:.0f} {w*.26:.0f} 0 0 1 {w*.42:.0f} {w*.02:.0f}a{w*.24:.0f} {w*.25:.0f} 0 0 1 {w*.28:.0f} {w*.26:.0f}Z', '#1d8a66')

def student(x, y, shirt, legs, skin, hair, bag, d=1, k=1):
    with s.at(x, y, k, 0, d < 0):
        s.path('M-1 -20L-8 0M1 -20L8 -1', stroke=legs, sw=5.5); s.rect(-12, -38, 8, 15, bag, r=3); s.rect(-6, -39, 13, 21, shirt, r=5); s.path('M2 -35L10 -25', stroke=skin, sw=4); s.circle(1, -46, 6.6, skin); s.path('M-6 -45C-8 -56 8 -57 8 -48C3 -50 -1 -49 -2 -43Z', hair)
student(1398, 1615, '#ffcf4a', '#1d2f63', SKIN[3], '#2b1430', '#ff5a4d'); student(1428, 1616, '#ff7ab0', '#4d2446', SKIN[1], '#8a4b2a', '#2fc2a0')
with s.at(1246, 1616, 1.08):                                          # and one on a bicycle
    for q in (-15, 15): s.circle(q, -9, 9, 'none', '#1d2f63', 3)
    s.path('M-15 -9L-5 -22H9L15 -9M-5 -22L2 -9H-15M2 -9L9 -22L11 -27', stroke='#ff5a4d', sw=3); s.path('M-7 -25L3 -18L1 -7', stroke='#5a3a7a', sw=5); s.path('M-7 -26L3 -42', stroke='#ffffff', sw=10); s.path('M3 -39L12 -29', stroke=SKIN[2], sw=4); s.circle(6, -50, 6.4, SKIN[2]); s.path('M-1 -50C-2 -60 13 -60 13 -51Z', '#2fc2a0')

def small_corn(i, c, tan, gold, ear=True):
    with symbol(i):
        s.path('M-2 0L-1.3 -88H1.3L2 0Z', c[1])
        for y, d, L, col in ((-14, 1, 33, tan), (-24, -1, 36, tan), (-34, 1, 40, c), (-44, -1, 40, c), (-54, 1, 38, c), (-64, -1, 34, c), (-73, 1, 28, c)):
            leaf(((0, y), (d * L * .26, y - 17), (d * L * .74, y - 20), (d * L, y + 5)), 7.5, col[0], col[1], None, 5)
        if ear: s.path('M2 -38C10 -44 13 -56 10 -64C4 -60 0 -50 2 -38Z', '#d8f08a'); s.path('M9 -58C12 -62 12 -66 10 -70C7 -67 7 -62 9 -58Z', '#ffb03a')
        s.path('M0 -86V-112M0 -88Q-3 -99 -9 -105M0 -88Q3 -99 9 -105M0 -86Q-7 -93 -14 -95M0 -86Q7 -93 14 -95', stroke=gold[0], sw=3.4); s.path('M1 -90V-109M1 -88Q8 -95 13 -96', stroke=gold[1], sw=1.8)
small_corn('opilc1', ('#5fd08a', '#1f9468'), ('#f0bf62', '#c98b45'), ('#ffdc6b', '#fff3b0'))
small_corn('opilc2', ('#3fb67c', '#157a60'), ('#e0a552', '#b0713c'), ('#ffcf4a', '#ffe99a'))
small_corn('opilc3', ('#2a9a74', '#11685a'), ('#2a9a74', '#11685a'), ('#f7b53a', '#ffd873'), False)

FRONT = 1822                                                    # ground line of the front row
s.rect(-2, 1704, 1704, FRONT - 1704, '#0f5c55')
lane = vgrad(1602, 2200, '#d8fbb0', '#93e487', '#5ccb7c', '#3fb574')
s.poly([(px(LL, 1602), 1602), (px(LR, 1602), 1602), (LR, 2202), (LL, 2202)], lane)
def plant(x, y, k=1.0):
    f = (y - HZ) / (FRONT - HZ); use(R.choice(('opilc1', 'opilc1', 'opilc2')) if f > .9 else ('opilc2' if f > .5 else 'opilc3'), x, y, 1.5 * f * k * R.uniform(.94, 1.07), R.random() < .5)
rows = []
for y in (1702, 1718, 1738, 1764, 1794, FRONT):
    f = (y - HZ) / (FRONT - HZ); step = 30 * f if y > 1700 else 30 * f * 1.15; a, b = px(LL, y) - 9 * f, px(LR, y) + 9 * f
    x = a
    while x > -30: rows.append((y, x)); x -= step
    x = b
    while x < 1735: rows.append((y, x)); x += step
for y, x in rows:
    plant(x + R.uniform(-3, 3), y)

# ------------------------------------------------------------------ 4  bare black soil on the left, soybean rows on the right
def ray(X1, X2, y1, y2, col): s.poly([(px(X1, y1), y1), (px(X2, y1), y1), (px(X2, y2), y2), (px(X1, y2), y2)], col)
TOP = FRONT + 20
s.poly([(-2, FRONT - 2), (px(LL, FRONT - 2), FRONT - 2), (px(LL, TOP), TOP), (-2, TOP)], '#6fdc8b'); s.poly([(px(LR, FRONT - 2), FRONT - 2), (1702, FRONT - 2), (1702, TOP), (px(LR, TOP), TOP)], '#6fdc8b')
s.poly([(-2, TOP - 4), (px(LL - 26, TOP), TOP - 4), (LL - 26, 2202), (-2, 2202)], '#44233f'); s.poly([(px(LR + 26, TOP), TOP - 4), (1702, TOP - 4), (1702, 2202), (LR + 26, 2202)], '#44233f')
for k in range(24):
    X = LL - 44 - k * 98
    ray(X, X - 34, TOP - 4, 2202, '#6a3a55'); ray(X - 34, X - 52, TOP - 4, 2202, '#935468')
for k in range(24):                                                  # stubble of last year's stalks on the ridges
    for j in range(9):
        tt = 1 / (1.02 + j * .165 + (k % 2) * .08); y = HZ + 610 * tt; x = px(LL - 70 - k * 98, y)
        if -10 < x < 700 and y > TOP + 8: h = 26 * tt * R.uniform(.7, 1.15); a = R.uniform(-7, 7) * tt; s.path(f'M{f1(x)} {f1(y)}l{f1(a)} {f1(-h)}', stroke='#e9b45c', sw=round(7 * tt, 1), cap='butt'); s.path(f'M{f1(x+7*tt)} {f1(y+2)}l{f1(a+3*tt)} {f1(-h*.6)}', stroke='#b9763f', sw=round(6 * tt, 1), cap='butt')
def soy(i, seed):
    r = random.Random(seed)
    with symbol(i):
        s.ellipse(4, 0, 62, 11, '#2a1533', opacity=.55)
        for n, y, sp, c in ((8, -16, 50, '#0f6158'), (8, -30, 46, '#1b8a69'), (7, -44, 36, '#2fae78'), (5, -54, 24, '#6fdb8c')):
            s.raw(f'<g fill="{c}">' + ''.join(f'<ellipse cx="{f1(-sp+2*sp*q/(n-1)+r.uniform(-4,4)-(6 if c[1]=="6" else 0))}" cy="{f1(y+r.uniform(-6,6))}" rx="{f1(r.uniform(13,17))}" ry="{f1(r.uniform(8.5,11))}" transform="rotate({r.randint(-28,28)} {f1(-sp+2*sp*q/(n-1))} {y})"/>' for q in range(n)) + '</g>')
soy('opils1', 3); soy('opils2', 8)
beans = []
for k in range(16):
    X = LR + 112 + k * 172
    for j in range(13):
        tt = 1 / (.93 + j * .122 + (k % 2) * .05); y = HZ + 610 * tt; x = px(X, y)
        if x < 1780 and y > TOP + 14 and ((x - 1322) / 205) ** 2 + ((y - 2092) / 62) ** 2 > 1: beans.append((y, x, tt))      # bare spot for the basket
for y, x, tt in sorted(beans): use(R.choice(('opils1', 'opils2')), x, y, 1.24 * tt, R.random() < .5)
# lane: mown stripes, tufts, clover
ray(LL - 34, LL + 4, TOP - 4, 2202, '#2a9a68'); ray(LR - 4, LR + 34, TOP - 4, 2202, '#2a9a68')
for X in (770, 975): ray(X, X + 92, 1603, 2202, '#aef09e')
for _ in range(46):
    tt = R.uniform(.45, 1.0); y = HZ + 610 * tt; x = px(R.uniform(LL + 20, LR - 20), y); q = 15 * tt
    s.path(f'M{f1(x-q*.6)} {f1(y)}l{f1(-q*.35)} {f1(-q)}M{f1(x)} {f1(y)}v{f1(-q*1.3)}M{f1(x+q*.6)} {f1(y)}l{f1(q*.35)} {f1(-q)}', stroke=R.choice(('#2f9f6a', '#38ab70', '#d5fbae')), sw=round(3.6 * tt + .6, 1))

# ------------------------------------------------------------------ 5  the giant corn plant, a measuring stick, Chip on a straw bale
EDGE = '#0b4650'
def bigleaf(x, y, d, L, lift, droop, W, c=('#6fe08f', '#22a06c', '#d2f9b4')):
    q = ((x, y), (x + d * L * .20, y - lift), (x + d * L * .70, y - lift * 1.08), (x + d * L, y + droop))
    C, A, B = blade(q, W + 8, 10, .55); s.path(smooth(A) + 'L' + smooth(B[::-1])[1:] + 'Z', EDGE)
    leaf(q, W, c[0], c[1], c[2], 10, .55)
def ear(i, husk=('#a9e37c', '#5cb85c')):
    """a ripe ear, husk pulled open; foot at 0,0, tip at 0,-128"""
    with symbol(i):
        s.path('M-21 -4C-27 -54 -17 -112 0 -128C17 -112 27 -54 21 -4Z', '#e8982c')
        for c in range(-2, 3):
            for j in range(13):
                y = -10 - j * 8.7; w = 21.5 * math.cos((y + 45) / 92) ** .8 if abs(y + 45) < 90 else 0
                if y < -100: w *= .82
                x = c * w * .40 * (1 - abs(c) * .03)
                if w > 7: s.rect(x - w * .19, y - 7.4, w * .38, 7.6, ('#ffe27a', '#ffd64f', '#ffcb3a', '#f9b62f', '#ee9f2b')[c + 2], r=2.8)
        s.path('M-18 -70C-16 -92 -10 -106 -3 -116', stroke='#fff4bd', sw=4)
        s.path('M4 8C-30 10 -52 -26 -46 -86C-34 -58 -20 -34 -2 -14Z', husk[0]); s.path('M4 8C-22 0 -40 -30 -46 -86C-46 -26 -26 6 4 8Z', husk[1])
        s.path('M-4 8C30 12 54 -20 52 -78C38 -52 22 -34 2 -14Z', husk[1]); s.path('M-6 10C-20 -10 -16 -44 -4 -64C10 -44 18 -8 6 10Z', husk[0]); s.path('M0 8C2 -16 0 -40 -4 -58', stroke='#e6fbb8', sw=3)
ear('opile')
with symbol('opile2'):
    s.path('M-20 -4C-26 -54 -17 -112 0 -128C17 -112 26 -54 20 -4Z', '#e8982c')
    for c in range(-2, 3):
        for j in range(12):
            y = -14 - j * 9.2; w = 21 * math.cos((y + 45) / 92) ** .8
            if y < -100: w *= .82
            if w > 7: s.rect(c * w * .39 - w * .19, y - 7.8, w * .38, 8, ('#ffe27a', '#ffd64f', '#ffcb3a', '#f9b62f', '#ee9f2b')[c + 2], r=2.8)
    s.path('M-22 -44C-26 -20 -20 4 -4 14H6C20 4 26 -20 22 -44C14 -34 8 -30 0 -48C-8 -30 -14 -34 -22 -44Z', '#8fd873'); s.path('M22 -44C26 -20 20 4 6 14H0C8 -4 8 -22 0 -48C8 -30 14 -34 22 -44Z', '#4fb364')
def giantcorn(x, y0, y1):
    s.ellipse(x + 26, y0 + 4, 150, 18, '#1c0f2a', opacity=.5); s.path(f'M{x-96} {y0+8}C{x-78} {y0-18} {x-40} {y0-34} {x} {y0-34}S{x+88} {y0-14} {x+106} {y0+8}Q{x} {y0+26} {x-96} {y0+8}Z', '#8a5165'); s.path(f'M{x+6} {y0-34}C{x+44} {y0-32} {x+90} {y0-14} {x+106} {y0+8}Q{x+70} {y0+17} {x+24} {y0+17}C{x+44} {y0} {x+36} {y0-22} {x+6} {y0-34}Z', '#5a324f')
    for d, a, b in ((-1, 46, 34), (-1, 26, 52), (1, 44, 34), (1, 24, 50)): s.path(f'M{x} {y0-b-12}Q{x+d*a*.8:.0f} {y0-b} {x+d*a} {y0+6}', stroke='#3c8f55' if d < 0 else '#1f6f4d', sw=9)
    P = [(2006, -1, 235, 84, 70, 50), (1936, 1, 170, 84, 66, 46), (1868, -1, 250, 110, 56, 52), (1786, 1, 176, 112, 40, 48), (1704, -1, 250, 128, 36, 52), (1626, 1, 196, 132, 10, 48), (1556, -1, 220, 136, 0, 46), (1490, 1, 190, 130, -8, 42), (1430, -1, 96, 84, -28, 30)]
    for q in P[1::2]: bigleaf(x, *q)
    s.poly([(x - 21, y0), (x - 10, y1), (x + 10, y1), (x + 21, y0)], EDGE); s.poly([(x - 16, y0), (x - 6, y1), (x + 6, y1), (x + 16, y0)], '#8be08a'); s.poly([(x + 3, y0), (x + 1, y1), (x + 6, y1), (x + 16, y0)], '#2f9f62')
    for q in P: w = 6 + 10 * (q[0] - y1) / (y0 - y1); s.rect(x - w - 2, q[0] - 5, w * 2 + 4, 9, '#c6f5a4', r=4); s.rect(x + 2, q[0] - 5, w, 9, '#55b96c', r=4)
    # tassel
    for dx, dy, c in ((-58, 14, 1), (58, 18, 1), (-44, -26, 0), (46, -22, 1), (-24, -58, 0), (28, -54, 0), (2, -86, 0)):
        q = ((x, y1 + 16), (x + dx * .25, y1 - 10), (x + dx * .7, y1 + dy - 26), (x + dx, y1 + dy)); s.path(f'M{x} {y1+16}C{q[1][0]:.0f} {q[1][1]:.0f} {q[2][0]:.0f} {q[2][1]:.0f} {q[3][0]} {q[3][1]}', stroke='#c97f2c', sw=9)
        s.path(f'M{x} {y1+16}C{q[1][0]:.0f} {q[1][1]:.0f} {q[2][0]:.0f} {q[2][1]:.0f} {q[3][0]} {q[3][1]}', stroke=('#ffe07a', '#ffc845')[c], sw=5.5)
        for k in range(3, 11): a, b = bez(q, k / 10); s.ellipse(a, b, 5.2, 3.4, ('#fff0ae', '#ffd968')[c])
    return P
def silkear(x, y, rot, k=1.0, flip=False):
    """a green ear still on the plant, silk at the tip"""
    with s.at(x, y, k, rot, flip):
        s.path('M-31 0C-38 -70 -20 -132 2 -152C26 -128 40 -66 31 0C20 12 -20 12 -31 0Z', EDGE)
        s.path('M0 -142C-26 -160 -14 -176 -26 -190M2 -144C-4 -164 10 -176 0 -198M4 -142C18 -160 22 -168 32 -184', stroke='#d9632f', sw=7); s.path('M0 -142C-26 -160 -14 -176 -26 -190M2 -144C-4 -164 10 -176 0 -198', stroke='#ff9a55', sw=3.5)
        s.path('M-25 0C-32 -68 -14 -126 2 -146C22 -124 34 -64 25 0C16 8 -16 8 -25 0Z', '#9be27a'); s.path('M25 0C34 -64 22 -124 2 -146C10 -100 12 -40 4 6C14 6 20 4 25 0Z', '#4fb364'); s.path('M-14 -4C-18 -60 -8 -108 0 -132M8 0C12 -56 10 -100 4 -134', stroke='#d9f9b0', sw=3.5)

CX, CY, CS = 500, 1716, 280                                        # Chip
BT = CY + .825 * CS                                                # top of the bale
giantcorn(172, 2150, 1372)
# measuring stick
s.rect(247, 1417, 54, 734, EDGE, r=7); s.rect(250, 1420, 48, 728, '#ffd95c', r=5); s.rect(284, 1420, 14, 728, '#e9a52f', r=5); s.rect(250, 1420, 48, 22, '#ff5a4d', r=5); s.rect(284, 1420, 14, 22, '#c93a45', r=4)
s.path(''.join(f'M250 {1460+j*17}h{30 if j % 5 == 0 else 15}' for j in range(40)), stroke='#1d2f63', sw=4.5, cap='butt')
for q in ((1430, -1, 96, 84, -28, 30), (1556, -1, 200, 120, 0, 44), (1704, -1, 240, 118, 36, 50)): bigleaf(172, *q)
for q in ((1868, -1, 250, 110, 56, 52), (2006, -1, 235, 84, 70, 50)): bigleaf(172, *q)
with s.at(158, 1872, 1.2, -27):                                       # its best ear, silk at the tip
    for q, c in (((-30, -150, -22, -176), 1), ((-16, -158, -30, -186), 0), ((-6, -160, -8, -194), 1), ((10, -156, 2, -190), 0), ((22, -150, 26, -180), 1), ((26, -142, 38, -164), 0)): s.path(f'M{q[0]*.12:.0f} -120Q{q[0]} {q[1]} {q[2]} {q[3]}', stroke=('#ffb473', '#d8612f')[c], sw=4)
    s.raw('<use href="#opile"/>')

# straw bale
r = random.Random(12); bl, br = 334, 690
s.path(f'M{bl-14} 2136Q{bl+100} 2152 {br} 2150Q{br+58} 2146 {br+66} 2134L{br-6} 2110Z', '#1c0f2a', opacity=.45)
s.poly([(bl, BT + 16), (bl + 26, BT - 20), (br - 22, BT - 20), (br, BT + 16)], '#ffe48c'); s.rect(bl, BT + 14, br - bl, 2128 - BT, '#f4b840'); s.rect(br - 64, BT + 14, 64, 2128 - BT, '#d98f2d')
for _ in range(120):
    x, y = r.uniform(bl + 4, br - 40), r.uniform(BT + 24, 2126); L = r.uniform(18, 52); dk = x > br - 90
    s.path(f'M{f1(x)} {f1(y)}l{f1(min(L, br-4-x))} {f1(r.uniform(-9, 9))}', stroke=r.choice(('#ffd873', '#ffe79a', '#d98f2d', '#c97a28') if not dk else ('#f0ac42', '#b96a25')), sw=r.choice((3, 4, 5)))
for _ in range(26): x = r.uniform(bl + 20, br - 50); y = r.uniform(BT - 16, BT + 10); s.path(f'M{f1(x)} {f1(y)}l{f1(r.uniform(16, 38))} {f1(r.uniform(-4, 4))}', stroke=r.choice(('#fff3bd', '#f4b840')), sw=3.5)
for x, dx, dy in ((bl, -20, -10), (bl, -26, 8), (bl, -16, 14), (br, 18, -12), (br, 26, 4), (br, 16, 12)): y = r.uniform(BT + 40, 2100); s.path(f'M{x} {f1(y)}l{dx} {dy}', stroke='#ffd873' if dx < 0 else '#d98f2d', sw=5)
for x in (bl + 86, br - 104): s.path(f'M{x+8} {f1(BT-20)}L{x} {f1(BT+15)}V2142', stroke='#b8354a', sw=8, cap='butt'); s.path(f'M{x+5} {f1(BT-20)}L{x-3} {f1(BT+15)}V2142', stroke='#ff6b5c', sw=4, cap='butt')

# Chip, up on the bale, reading the height
s.ellipse(CX + 14, BT + 1, 118, 13, '#b5702a', opacity=.6)
RED = '#ff5a4d'
hx, hy, bx, by = 300, 1672, 742, 1716
s.arm(CX - .44 * CS, CY + .07 * CS, 326, 1800, hx - 2, hy, CS, RED); s.arm(CX + .44 * CS, CY + .09 * CS, 686, 1826, bx - 26, by + 74, CS, RED)
s.chip(CX, CY, CS, mood='joy', color=RED, arms=False, shadow=False, look=(-6, -7), shoes='#1f8f86')
with s.at(CX, CY, CS / 200):
    for d in (-1, 1):                                                # rubber boots
        s.path(f'M{d*57} 114H{d*27}V166H{d*74}C{d*78} 150 {d*66} 145 {d*57} 141Z', '#2fc2a0'); s.path(f'M{(27 if d > 0 else -57)+18} 114h12V141{"C66 145 78 150 74 166H40Q48 140 45 114Z" if d > 0 else "V166H-39Z"}', '#1c8f80') if d > 0 else s.path('M-39 114h12V166h-12Z', '#1c8f80')
        s.rect(28 if d > 0 else -59, 110, 31, 10, '#ffcf4a', r=4); s.rect(27 if d > 0 else -76, 161, 49, 7, '#12605f', r=3)
def strawhat(x, y, k, rot):
    with s.at(x, y, k, rot):
        s.path('M-142 -90C-130 -122 -70 -128 0 -128S130 -122 142 -90C132 -66 66 -72 0 -72S-132 -66 -142 -90Z', '#b8702a')
        s.path('M-144 -96C-130 -126 -70 -132 0 -132S130 -126 144 -96C122 -80 66 -82 0 -82S-122 -80 -144 -96Z', '#ffdf86'); s.path('M144 -96C130 -126 96 -130 62 -131C92 -112 90 -92 52 -82C98 -80 128 -84 144 -96Z', '#eeb04a')
        s.path('M-76 -108C-80 -168 -56 -188 -6 -186C10 -178 26 -188 44 -182C70 -174 78 -150 76 -108C44 -96 -44 -96 -76 -108Z', '#ffe79c'); s.path('M44 -182C70 -174 78 -150 76 -108C64 -103 48 -100 32 -99C44 -130 46 -160 26 -184Q36 -185 44 -182Z', '#efb552')
        s.path('M-68 -150Q0 -138 70 -150M-60 -168Q0 -158 62 -168', stroke='#d99a3c', sw=3.5); s.path('M-126 -98Q-70 -114 -52 -112M126 -98Q70 -114 56 -112M-104 -88Q0 -96 104 -88', stroke='#d99a3c', sw=3.5)
        s.path('M-78 -130C-40 -118 40 -118 78 -130L76 -107C44 -95 -44 -95 -76 -107Z', '#2a62c4'); s.path('M78 -130C66 -126 56 -124 44 -122L42 -99C56 -101 66 -103 76 -107Z', '#1b3f8f')
        with s.at(56, -128, 1, 24): s.rect(-6, -62, 12, 66, '#2fc2a0', r=2); s.rect(1, -62, 5, 66, '#1c8f80', r=2); s.poly([(-6, -62), (0, -78), (6, -62)], '#ffe3bd'); s.poly([(-2, -72), (0, -78), (2, -72)], '#1d2f63')
strawhat(CX, CY, CS / 200, -5)
# left hand on the stick, right hand with the field notebook
s.glove(hx - 4, hy, CS)
with s.at(bx, by, 1, 9):
    s.rect(-52, -66, 116, 150, '#1c0f2a', r=10, opacity=.3); s.rect(-58, -74, 116, 150, '#2a62c4', r=10); s.rect(-49, -60, 98, 127, '#fffaf0', r=4); s.rect(-24, -84, 48, 22, '#c3cff3', r=6); s.rect(-24, -72, 48, 10, '#8ea1dd', r=4)
    s.path('M-6 54V-30', stroke='#2fa86f', sw=6)                          # a field sketch of the plant and its height
    s.path('M-6 34Q-26 14 -38 34M-6 22Q14 2 26 22M-6 6Q-26 -14 -36 4M-6 -8Q12 -26 22 -8', stroke='#2fa86f', sw=6); s.path('M-6 -28V-50M-6 -30L-16 -44M-6 -30L4 -44', stroke='#f2a93b', sw=5)
    s.path('M38 54V-48M31 54H45M31 -48H45', stroke='#ff5a4d', sw=4.5); s.path('M-42 56H26', stroke='#8a5165', sw=5)
s.glove(bx - 24, by + 72, CS)

# ------------------------------------------------------------------ 6  wildlife and harvest
def cardinal(x, y, k=1, flip=False, rot=0):
    """red cardinal; its feet are at x, y; looks right"""
    with s.at(x, y, k, rot, flip):
        s.path('M-20 -40L-2 -26L-34 44C-38 52 -52 50 -56 42Z', '#a81f35'); s.path('M-14 -34L-4 -28L-36 42Q-42 48 -47 44Z', '#d92f3d')
        s.path('M4 -8V4M16 -9V3', stroke='#7a3a2a', sw=4.5); s.path('M-4 5H12M8 4H25', stroke='#7a3a2a', sw=4.5)
        s.path('M8 -106C-2 -122 -10 -132 -24 -140C2 -142 28 -134 38 -112Z', '#d92f3d'); s.path('M8 -106C0 -120 -10 -132 -24 -140C-4 -136 10 -126 18 -110Z', '#ff6a5c')
        s.path('M-24 -44C-32 -80 -8 -114 18 -116C40 -118 52 -100 46 -84C54 -58 46 -22 18 -10C-4 -2 -20 -16 -24 -44Z', '#ee3a42')
        s.path('M46 -84C54 -58 46 -22 18 -10C6 -6 -4 -8 -12 -16C18 -20 38 -46 40 -80Z', '#b8233a'); s.path('M-22 -62C-20 -84 -6 -104 12 -110', stroke='#ff8a78', sw=6)
        s.path('M-26 -58C-8 -72 14 -62 14 -40C8 -16 -16 -8 -40 8C-38 -14 -36 -38 -26 -58Z', '#c22439'); s.path('M-28 -36C-14 -38 -2 -36 8 -30M-32 -20C-20 -24 -10 -24 -2 -20', stroke='#8f1a31', sw=4)
        s.path('M30 -112C44 -114 54 -100 48 -84C38 -80 30 -88 28 -98Z', '#2b1430'); s.path('M42 -106C56 -108 68 -100 74 -92C64 -86 52 -84 42 -86Z', '#ffa02e'); s.path('M42 -95L74 -92C64 -86 52 -84 42 -86Z', '#d9741f')
        s.circle(27, -103, 6, '#1d1238'); s.circle(25, -105.5, 2.2, '#ffffff')
with symbol('opilb'):                                                       # monarch, wings open, about 150 wide
    for f in (1, -1):
        g = '' if f > 0 else ' transform="scale(-1 1)"'; s.raw(f'<g{g}>')
        s.path('M3 -10C16 -50 54 -68 74 -56C84 -44 66 -10 38 4C24 10 8 6 3 0Z', '#2b1430'); s.path('M3 0C20 -2 46 6 52 26C56 44 38 58 22 48C10 40 4 18 3 6Z', '#2b1430')
        s.path('M8 -11C18 -38 38 -52 50 -54C44 -40 30 -22 9 -8Z', '#ff9a2e'); s.path('M56 -54C64 -54 70 -52 70 -46C68 -36 58 -24 48 -18C44 -30 48 -44 56 -54Z', '#ff8420' if f > 0 else '#ffad42'); s.path('M14 -8C28 -20 38 -28 43 -30C41 -22 42 -16 43 -12C36 -4 24 2 14 0Z', '#ff8420' if f > 0 else '#ffad42')
        s.path('M9 5C18 4 26 6 32 10C26 16 20 24 18 32C12 24 9 14 9 5Z', '#ff9a2e'); s.path('M37 12C44 18 46 26 45 32C38 32 30 34 23 38C24 28 30 18 37 12Z', '#ff8420' if f > 0 else '#ffad42'); s.path('M42 37C38 46 30 48 25 44C30 40 36 38 42 37Z', '#ff9a2e')
        for a, b in ((76, -50), (74, -40), (68, -28), (59, -16), (50, -8), (50, 20), (52, 30), (48, 42), (40, 50), (30, 53)): s.circle(a - 1.5, b, 2.5, '#ffffff')
        s.path('M2 -24Q8 -40 18 -44', stroke='#2b1430', sw=3); s.circle(18, -44, 3, '#2b1430'); s.raw('</g>')
    s.ellipse(0, 4, 5.5, 26, '#2b1430'); s.circle(0, -22, 7, '#2b1430')
def monarch(x, y, k, rot): use('opilb', x, y, k, False, rot)

def basket(x, y, k=1):
    """bushel basket heaped with sweet corn; x, y = middle of its foot"""
    with s.at(x, y, k):
        s.path('M-104 6Q0 26 170 10Q196 0 150 -14L90 -20Z', '#1c0f2a', opacity=.5)
        s.path('M-138 -146C-176 -140 -176 -92 -128 -92', stroke='#8a4b2a', sw=9); s.path('M138 -146C176 -140 176 -92 128 -92', stroke='#8a4b2a', sw=9)
        s.ellipse(0, -150, 134, 26, '#5a2d2a')
        for a, b, q, kk, f in ((-84, -124, -46, .92, 0), (88, -122, 48, .92, 1), (-48, -130, -26, 1.02, 0), (52, -128, 28, 1.0, 1), (4, -138, 2, 1.1, 0), (-108, -112, -70, .82, 0), (110, -112, 72, .82, 1), (-26, -112, -14, .95, 1), (28, -110, 16, .92, 0), (-68, -104, -38, .84, 1), (72, -104, 38, .84, 0)): use('opile', a, b, kk, bool(f), q)
        W = lambda v: 104 + (138 - 104) * v; C = lambda a, v, o=0: ((W(v) + o) * math.sin(a), 2 - 148 * v + (13 + 17 * v) * math.cos(a))      # v: 0 foot .. 1 rim
        n = 13; A = [-math.pi / 2 + math.pi * i / n for i in range(n + 1)]; tone = lambda i: mix(mix('#f7c47c', '#e0a052', min(1, i / 6)), '#a8642f', max(0, (i - 5) / 9))
        for i in range(n):
            q = [C(A[i], 1), C((A[i] + A[i + 1]) / 2, 1), C(A[i + 1], 1), C(A[i + 1], 0), C((A[i] + A[i + 1]) / 2, 0), C(A[i], 0)]; s.poly(q, mix(tone(i), '#b0601f', .38) if i % 2 else tone(i))
        for v, h, o in ((.90, .13, 5), (.46, .11, 4), (0, .11, 4)):
            for i in range(n):
                m = (A[i] + A[i + 1]) / 2; s.poly([C(A[i], v + h, o), C(m, v + h, o), C(A[i + 1] + .02, v + h, o), C(A[i + 1] + .02, v, o), C(m, v, o), C(A[i], v, o)], mix(tone(i), '#ffe9b8', .45))
            s.path('M' + 'L'.join(f'{f1(C(a, v, o)[0])} {f1(C(a, v, o)[1])}' for a in A), stroke='#8a4b2a', sw=3, opacity=.6)

def squirrel(x, y, k=1, flip=False, rot=0):
    """fox squirrel on the run, facing left, an ear of corn in its teeth"""
    a, b, c, d = '#f08a45', '#c9602c', '#ffd5a4', '#8f3f22'
    with s.at(x, y, k, rot, flip):
        s.ellipse(16, 10, 150, 13, '#175c4a', opacity=.55)
        s.path('M44 -66C78 -72 96 -96 104 -126C114 -166 146 -196 186 -190C224 -182 238 -146 222 -122C212 -108 194 -110 188 -122C196 -92 178 -56 146 -40C112 -24 74 -26 50 -36Z', b)
        s.path('M56 -64C92 -72 112 -100 120 -132C130 -164 154 -182 184 -178C208 -172 220 -150 212 -134C202 -152 178 -150 168 -128C154 -92 120 -52 56 -50Z', a); s.path('M92 -72C120 -92 130 -120 140 -142C150 -160 166 -170 184 -168', stroke='#ffb57a', sw=7)
        s.path('M-34 -40C-52 -26 -70 -10 -98 2L-94 12L-66 8C-46 -4 -28 -20 -14 -30Z', d); s.path('M52 -34C76 -24 96 -8 124 0L122 11H96C76 2 54 -8 38 -20Z', d)
        s.path('M66 -40C74 -74 48 -100 6 -96C-26 -94 -48 -90 -66 -98C-86 -82 -84 -54 -62 -40C-34 -24 36 -14 66 -40Z', a); s.path('M-70 -60C-50 -36 -4 -30 34 -30C16 -18 -36 -20 -62 -40Z', c); s.path('M-40 -90C-10 -92 30 -96 54 -72', stroke='#ffb57a', sw=7)
        s.path('M18 -56C22 -80 56 -84 68 -60C76 -40 60 -18 36 -20C20 -24 14 -38 18 -56Z', b); s.path('M30 -28C46 -16 60 -4 82 4L78 14H52C36 6 22 -8 18 -20Z', b)
        s.path('M-46 -56C-66 -42 -84 -22 -112 -14L-128 -6L-122 6H-98C-76 -4 -52 -20 -30 -34Z', a); s.path('M-128 -6L-122 6H-98', stroke=b, sw=4)
        s.path('M-76 -124C-78 -146 -68 -160 -56 -162C-48 -148 -50 -130 -58 -116Z', b); s.path('M-90 -124C-94 -148 -84 -164 -72 -168C-62 -152 -64 -132 -72 -116Z', a); s.path('M-85 -126C-86 -142 -80 -152 -74 -156C-70 -146 -72 -134 -76 -124Z', '#ffb4a0')
        s.path('M-52 -92C-50 -122 -80 -138 -104 -128C-126 -120 -146 -104 -152 -94C-152 -80 -130 -72 -108 -70C-82 -68 -56 -72 -52 -92Z', a); s.path('M-152 -94C-152 -80 -130 -72 -108 -70C-92 -69 -76 -70 -66 -76C-86 -84 -110 -96 -126 -96C-138 -98 -146 -98 -152 -94Z', c)
        s.circle(-104, -106, 8, '#1d1238'); s.circle(-107, -109, 3, '#ffffff'); s.ellipse(-150, -95, 6, 5, '#3a1d2a')
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot)); f = -1 if flip else 1; mx, my = -138 * k * f, -74 * k
    use('opile2', x + mx * ca - my * sa + 26 * k * f, y + mx * sa + my * ca + 4 * k, .88 * k, flip, rot - 82 * f)
    with s.at(x, y, k, rot, flip): s.path('M-148 -90C-142 -82 -128 -78 -112 -80C-120 -88 -134 -92 -148 -90Z', '#ffe6c6')

def coneflower(x, y, h, k=1, lean=0, c=('#ff86b8', '#e0518f', '#b8336f')):
    """purple coneflower, foot at x, y"""
    X, Y = x + lean, y - h; s.path(f'M{x} {y}Q{f1(x+lean*.2)} {f1(y-h*.6)} {f1(X)} {f1(Y)}', stroke='#1b7a55', sw=8 * k); s.path(f'M{x-2} {y}Q{f1(x+lean*.2-2)} {f1(y-h*.6)} {f1(X-2)} {f1(Y)}', stroke='#4fc07a', sw=3 * k)
    for d, q in ((-1, .38), (1, .55)): ax, ay = x + lean * q * .55, y - h * q; leaf(((ax, ay), (ax + d * 18 * k, ay - 22 * k), (ax + d * 48 * k, ay - 26 * k), (ax + d * 66 * k, ay - 4 * k)), 21 * k, '#4fc07a', '#1b8a5e', None, 6)
    with s.at(X, Y, k):
        for i in (-3, 3, -2, 2, -1, 1, 0): s.path(f'M{i*9-9} -6C{i*17-13} 18 {i*20-9} 44 {i*21} {58-abs(i)*7}C{i*20+10} 44 {i*17+13} 18 {i*9+9} -6Z', c[0] if i < 0 else c[1] if i < 3 else c[2]); s.path(f'M{i*10} 6L{i*18} {42-abs(i)*6}', stroke=c[1] if i < 0 else c[2], sw=3)
        s.path('M-32 0C-32 -34 -14 -44 0 -44S32 -34 32 0C14 12 -14 12 -32 0Z', '#a8432c'); s.path('M8 -43C22 -40 32 -28 32 0C24 6 16 8 8 9C16 -8 18 -28 8 -43Z', '#7a2a2a')
        for a, b in ((-20, -8), (-8, -4), (6, -4), (18, -8), (-22, -20), (-12, -17), (1, -16), (13, -19), (-14, -29), (-2, -30), (9, -31), (-5, -39)): s.poly([(a - 3.6, b + 4), (a, b - 6), (a + 3.6, b + 4)], '#ffb03a')
def susan(x, y, h, k=1, lean=0):
    """black-eyed Susan"""
    X, Y = x + lean, y - h; s.path(f'M{x} {y}Q{f1(x+lean*.2)} {f1(y-h*.6)} {f1(X)} {f1(Y)}', stroke='#1b7a55', sw=7 * k)
    for d, q in ((1, .32), (-1, .52)): ax, ay = x + lean * q * .55, y - h * q; leaf(((ax, ay), (ax + d * 16 * k, ay - 20 * k), (ax + d * 40 * k, ay - 24 * k), (ax + d * 56 * k, ay - 4 * k)), 18 * k, '#6fdc8b', '#22a06c', None, 6)
    with s.at(X, Y, k):
        for i in range(13): a = i * 360 / 13; s.raw(f'<path d="M-7 -8C-13 -28 -9 -44 0 -50C9 -44 13 -28 7 -8Z" fill="{"#ffd23f" if 150 < a < 330 or a < 20 else "#ffb52e"}" transform="rotate({a:.0f}) scale(1 .98)"/>')
        s.circle(0, 0, 16, '#4a1f2f'); s.circle(-4, -5, 9, '#7a3a3a'); s.path('M-9 -9a10 10 0 0 1 8 -4', stroke='#c97a5a', sw=3)
def bluestem(x, y, h, lean, c='#8a4a8f'):
    """big bluestem, the turkey-foot prairie grass"""
    q = ((x, y), (x + lean * .1, y - h * .5), (x + lean * .5, y - h * .85), (x + lean, y - h)); s.path(f'M{x} {y}C{f1(q[1][0])} {f1(q[1][1])} {f1(q[2][0])} {f1(q[2][1])} {f1(q[3][0])} {f1(q[3][1])}', stroke='#c9704f', sw=5)
    for a in (-34, -4, 28):
        t0 = math.radians(a + lean * .25 - 90); ex, ey = q[3][0] + math.cos(t0) * 62, q[3][1] + math.sin(t0) * 62; s.path(f'M{f1(q[3][0])} {f1(q[3][1])}L{f1(ex)} {f1(ey)}', stroke=c, sw=8); s.path(f'M{f1(q[3][0])} {f1(q[3][1])}L{f1(ex)} {f1(ey)}', stroke='#e58fb0', sw=3.5, dash='5 7')
def blades(x, y, n, h, spread, cols, r):
    for _ in range(n): X = x + r.uniform(-spread, spread); H = h * r.uniform(.55, 1.1); d = r.uniform(-.5, .5) + (X - x) / spread * .4; leaf(((X, y), (X + d * H * .1, y - H * .5), (X + d * H * .4, y - H * .85), (X + d * H * .9, y - H)), r.uniform(10, 17), *r.choice(cols), None, 5, .8)

cardinal(272, 1417, .96)
basket(1322, 2092, .98)
squirrel(930, 2076, .92)
r = random.Random(9); GR = (('#5fd58a', '#1f9468'), ('#3fb67c', '#157a60'), ('#9ceb8e', '#38a868'))
blades(1610, 2206, 26, 190, 130, GR, r); 
for a in ((1690, 2210, 404, -24), (1712, 2210, 316, -14)): bluestem(*a)
coneflower(1590, 2210, 236, 1.05, -14); coneflower(1672, 2210, 172, .95, 10); susan(1508, 2210, 168, 1.05, -22); susan(1636, 2210, 88, 1.0, -8); coneflower(1452, 2210, 96, .82, -16); susan(1700, 2210, 262, .9, -20)
blades(1560, 2214, 16, 84, 150, GR, r)
monarch(1560, 1868, .9, -20); monarch(1104, 1846, .66, 28); monarch(676, 1368, .5, 20)
# a trail of dropped kernels, clover in the lane, violets by the soil
for x, y in ((1176, 2098), (1148, 2104), (1118, 2092), (1090, 2108), (1064, 2100), (1036, 2112), (1006, 2104)): s.path(f'M{x-6} {y+4}Q{x-6} {y-8} {x} {y-8}T{x+6} {y+4}Q{x} {y+8} {x-6} {y+4}Z', '#ffd23f'); s.path(f'M{x} {y-8}Q{x+6} {y-8} {x+6} {y+4}L{x+1} {y+6}Z', '#e9962c')
for x, y, k in ((742, 2140, 1), (786, 2168, 1.15), (1010, 2160, 1.1), (1052, 2182, 1.2), (884, 2176, 1), (1128, 2160, .9), (700, 2178, 1.1)):
    with s.at(x, y, k):
        s.path('M0 0V-22', stroke='#23875c', sw=3.5)
        for a, b in ((-9, -4), (9, -4), (0, -11)): s.ellipse(a, b, 8, 5.5, '#1d8a5e')
        s.raw(''.join(f'<ellipse cx="0" cy="-7" rx="3.6" ry="8" fill="{c}" transform="translate(0 -25) rotate({a})"/>' for a, c in ((-100, '#f56fa8'), (100, '#d9588f'), (-66, '#ff8dbb'), (66, '#e8669b'), (-33, '#ffa9cc'), (33, '#ff8dbb'), (0, '#ffc6dd'))) + '<circle cx="0" cy="-24" r="4.5" fill="#ff8dbb"/>')
blades(40, 2212, 12, 96, 78, GR, r)
for x, y, k in ((26, 2150, 1.1), (74, 2172, 1.2), (118, 2184, 1)):
    with s.at(x, y, k):
        s.path('M0 0Q4 20 0 50', stroke='#1b7a55', sw=4)
        for a in (-118, -62, 178, 2, 90): s.raw(f'<ellipse cx="13" cy="0" rx="13" ry="8.5" fill="{"#8a6bff" if a < 0 else "#6b46d9"}" transform="rotate({a})"/>')
        s.circle(0, 1, 5, '#ffcf4a')
s.save('/home/user/sky-book/art/open-illinois.svg')
