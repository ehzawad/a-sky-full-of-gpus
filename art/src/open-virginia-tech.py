import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('virginia-tech')
s = Scene('open-virginia-tech', u.palette, w=1700, h=2200, title=' '.join(u.name.split()) + ' under its GPU sky',
          desc='Sunrise in the mountains of southwest Virginia: Chip, a yellow computer chip with a huge purple backpack, hikes along a rock ledge high above a green valley, holding hands with a bear cub, while a red owl rides on the pack. Down in the valley stand the two notched towers of Burruss Hall, the big oval Drillfield and the Duck Pond, with blue Appalachian ridges behind them.')
SKYC = ['#04302f', '#0a7a64', '#2fae7c']                  # jade, dark enough for white, yellow and pink stars
TX, TTOP, TBASE = 1166, 1012, 1476                       # Burruss Hall: middle, tower top, foot
SX, SY = 268, 1092                                       # the rising sun
SKY = [(x, round(966 - 16 * math.exp(-((x - SX) / 190) ** 2), 1)) for x in range(0, 1701, 10)]      # stars end above the glow; towers, sun and ridges all stay below this line
edge = [(0, 0, 1700, 18), (0, 0, 18, 1400), (1682, 0, 18, 1400), (50, 24, text_w(str(u.rank), 330, 900) + 78, 410)]      # no star cut by the page edge or inside the big numeral
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=SKYC, avoid=edge)
stars_and_title = s.out[1:]; del s.out[1:]               # laid aside for a moment, so that the branch and the glow can go between the sky and the stars
R = random.Random(27)

# ---------------------------------------------------------------- drawing helpers
def n1(v, nd=1):
    q = f'{v:.{nd}f}'
    if '.' in q: q = q.rstrip('0').rstrip('.')
    return '0' if q in ('-0', '') else q
def rel(S, nd=1):
    """Path data from absolute segments [('M',x,y),('C',...),('Q',...),('L',x,y),'Z'], written relative and rounded so that the file stays small."""
    X = Y = 0; o = ''
    for g in S:
        if g == 'Z': o += 'z'; continue
        V = [round(v, nd) for v in g[1:]]; W = V if g[0] == 'M' else [v - (Y if i % 2 else X) for i, v in enumerate(V)]
        o += 'M' if g[0] == 'M' else g[0].lower()
        for i, w in enumerate(W): t = n1(w, nd); o += t if (i == 0 or t[0] == '-') else ' ' + t
        X, Y = V[-2], V[-1]
    return o
def sm(P, close=False, k=1.0, nd=1):
    """Smooth curve through points; a third value 1 on a point, (x, y, 1), makes it a sharp corner."""
    n = len(P); at = lambda i: P[i % n] if close else P[max(0, min(n - 1, i))]; S = [('M', P[0][0], P[0][1])]
    for i in range(n if close else n - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        L1 = (b[0] + (c[0] - a[0]) * k / 6, b[1] + (c[1] - a[1]) * k / 6) if len(b) < 3 else (b[0] + (c[0] - b[0]) * .28, b[1] + (c[1] - b[1]) * .28)
        L2 = (c[0] - (d[0] - b[0]) * k / 6, c[1] - (d[1] - b[1]) * k / 6) if len(c) < 3 else (c[0] - (c[0] - b[0]) * .28, c[1] - (c[1] - b[1]) * .28)
        S.append(('C', *L1, *L2, c[0], c[1]))
    return rel(S + (['Z'] if close else []), nd)
def pl(P, close=True, nd=1): return rel([('M', *P[0][:2])] + [('L', *p[:2]) for p in P[1:]] + (['Z'] if close else []), nd)
def along(P, n=8):
    """Points along a smooth curve through P."""
    out = []; g = lambda j: P[max(0, min(len(P) - 1, j))]
    for i in range(len(P) - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        for q in range(n):
            t = q / n; f = lambda w: .5 * (2 * b[w] + (c[w] - a[w]) * t + (2 * a[w] - 5 * b[w] + 4 * c[w] - e[w]) * t * t + (3 * b[w] - a[w] - 3 * c[w] + e[w]) * t ** 3)
            out.append((f(0), f(1)))
    return out + [tuple(P[-1][:2])]
def limb(P, W, n=6, nd=1):
    """Closed outline of a branch or limb through points P with widths W."""
    Q = along(P, n); m = len(Q) - 1; A = []; B = []
    for i, (x, y) in enumerate(Q):
        (x0, y0), (x1, y1) = Q[max(0, i - 1)], Q[min(m, i + 1)]; h = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / h, (x1 - x0) / h
        t = i / m * (len(W) - 1); j = min(len(W) - 2, int(t)); w = (W[j] + (W[j + 1] - W[j]) * (t - j)) / 2
        A.append((x + nx * w, y + ny * w)); B.append((x - nx * w, y - ny * w))
    return pl(A + B[::-1], nd=nd)
def ug(x1, y1, x2, y2, *stops):
    """Gradient fixed to the page. stops: (offset, colour) or (offset, colour, opacity)."""
    i = s._id('u'); st = ''.join(f'<stop offset="{o[0]}" stop-color="{o[1]}"' + (f' stop-opacity="{o[2]}"' if len(o) > 2 else '') + '/>' for o in stops)
    s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{n1(x1)}" y1="{n1(y1)}" x2="{n1(x2)}" y2="{n1(y2)}">{st}</linearGradient>'); return f'url(#{i})'
def rg(cx, cy, r, *stops, sy=1):
    """Round glow fixed to the page, squashed by sy."""
    i = s._id('r'); st = ''.join(f'<stop offset="{o[0]}" stop-color="{o[1]}"' + (f' stop-opacity="{o[2]}"' if len(o) > 2 else '') + '/>' for o in stops)
    s.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{r}" gradientTransform="translate({cx} {cy}) scale(1 {sy})">{st}</radialGradient>'); return f'url(#{i})'
@contextlib.contextmanager
def symbol(name):
    """Whatever is drawn inside becomes a reusable shape: use(name, x, y, scale)."""
    n = len(s.out); yield; v = ''.join(s.out[n:]); del s.out[n:]; s.defs.append(f'<g id="{s._uid}-{name}">{v}</g>')
def use(name, x, y, k=1, rot=0, flip=False, ky=None, op=None):
    ky = k if ky is None else ky
    s.raw(f'<use href="#{s._uid}-{name}" transform="translate({n1(x)} {n1(y)})' + (f' rotate({n1(rot)})' if rot else '') + (f' scale({"-" if flip else ""}{k:.3g} {ky:.3g})' if (k, ky) != (1, 1) or flip else '') + '"' + (f' opacity="{op}"' if op else '') + '/>')
def blob(cx, cy, rx, ry, n, rnd, bump=.60, jit=.08, ph=None):
    """Scalloped cloud-like outline, the edge of a leafy crown."""
    ph = rnd.random() if ph is None else ph; P = []
    for i in range(n): a = 2 * math.pi * (i + ph) / n; m = 1 + rnd.uniform(-jit, jit); P.append((cx + rx * m * math.cos(a), cy + ry * m * math.sin(a)))
    d = f'M{n1(P[0][0])} {n1(P[0][1])}'; X, Y = [round(v, 1) for v in P[0]]
    for i in range(n):
        b = [round(v, 1) for v in P[(i + 1) % n]]; r = math.hypot(b[0] - X, b[1] - Y) * bump; d += f'a{n1(r)} {n1(r)} 0 0 1 {n1(b[0]-X)} {n1(b[1]-Y)}'; X, Y = b
    return d + 'z'
def fur(P, lobe=16, bump=.62, close=False, n=10, sweep=1):
    """Curly edge: arcs along a smooth line through P, each about one lobe long."""
    Q = along(P + [P[0]] if close else P, n); L = [0]
    for a, b in zip(Q, Q[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    m = max(2, round(L[-1] / lobe)); pts = []; j = 0
    for i in range(m + 1):
        t = L[-1] * i / m
        while j < len(L) - 2 and L[j + 1] < t: j += 1
        f = (t - L[j]) / ((L[j + 1] - L[j]) or 1); pts.append((round(Q[j][0] + (Q[j + 1][0] - Q[j][0]) * f, 1), round(Q[j][1] + (Q[j + 1][1] - Q[j][1]) * f, 1)))
    d = f'M{n1(pts[0][0])} {n1(pts[0][1])}'
    for a, b in zip(pts, pts[1:]): r = math.hypot(b[0] - a[0], b[1] - a[1]) * bump; d += f'a{n1(r)} {n1(r)} 0 0 {sweep} {n1(b[0]-a[0])} {n1(b[1]-a[1])}'
    return d
def at_x(P, x):
    """Height of the line P at x."""
    for (a, b), (c, d) in zip(P, P[1:]):
        if a <= x <= c: return b + (d - b) * (x - a) / ((c - a) or 1)
    return P[-1][1]

# ---------------------------------------------------------------- the sky behind the stars
# a giant dogwood branch, the state flower of Virginia, faint as a watermark behind the stars
BR = 'M0 2C-9 -8 -25 -20 -27 -36C-28 -47 -18 -55 -7 -53C-4 -52 -2 -50 0 -46C2 -50 4 -52 7 -53C18 -55 28 -47 27 -36C25 -20 9 -8 0 2Z'      # one petal, 53 long, notched at the tip
def ghost(x, y, z, rot):
    k = z / 53; o = f'<g transform="translate({n1(x)} {n1(y)}) rotate({n1(rot)}) scale({k:.3g})">'
    for a in (0, 180, 90, 270): o += f'<path d="{BR}" transform="rotate({a})" stroke="{SKYC[1]}" stroke-width="2.4"/><path d="M0 -14V-38M-6 -13Q-13 -24 -15 -37M6 -13Q13 -24 15 -37" transform="rotate({a})" fill="none" stroke="{SKYC[1]}" stroke-width="1.7" stroke-linecap="round"/>'
    return o + f'<circle r="8.5" stroke="{SKYC[1]}" stroke-width="3"/></g>'
def gleaf(x, y, z, rot):
    t = f'transform="translate({n1(x)} {n1(y)}) rotate({n1(rot)}) scale({z/60:.3g})"'
    return f'<path d="M0 0C-17 -12 -19 -40 0 -60C19 -40 17 -12 0 0Z" {t} stroke="{SKYC[1]}" stroke-width="2.4"/><path d="M0 -4V-52M0 -18Q-9 -24 -10 -36M0 -18Q9 -24 10 -36" {t} fill="none" stroke="{SKYC[1]}" stroke-width="2"/>'
twigs = [([(1790, 930), (1640, 836), (1470, 748), (1290, 706), (1110, 700), (930, 726), (760, 704), (590, 716), (430, 768), (300, 850)], [52, 44, 38, 32, 26, 20, 15, 11, 8, 5]),
         ([(1500, 760), (1530, 640), (1500, 520), (1548, 392), (1540, 262), (1590, 150)], [30, 24, 20, 15, 11, 6]), ([(1504, 520), (1410, 440), (1370, 330), (1290, 250)], [16, 12, 9, 5]), ([(1640, 836), (1690, 700), (1660, 590)], [20, 13, 6]),
         ([(1110, 700), (1040, 610), (930, 570)], [18, 11, 5]), ([(930, 726), (880, 820), (770, 890)], [17, 11, 5]), ([(590, 716), (500, 640), (380, 612), (270, 560)], [12, 9, 7, 4]), ([(1290, 706), (1260, 820), (1160, 896)], [18, 11, 5])]
g = ''.join(f'<path d="{limb(P, W, 5, 0)}"/>' for P, W in twigs)
g += ''.join(gleaf(*q) for q in ((1440, 742, 96, -150), (1560, 640, 92, 60), (1350, 334, 84, -60), (1210, 704, 100, 160), (1010, 712, 88, 20), (690, 706, 90, 150), (840, 716, 86, -20), (470, 748, 80, -30), (460, 624, 78, 170), (1530, 440, 84, -40), (1572, 200, 74, 70), (1690, 690, 86, -20), (1230, 850, 80, -130)))
g += ''.join(ghost(*q) for q in ((1600, 118, 128, 20), (1262, 228, 108, 52), (1652, 560, 120, 8), (1390, 610, 92, 34), (912, 556, 112, 24), (1100, 916, 120, 40), (724, 902, 116, 12), (1470, 880, 106, 60), (226, 540, 102, 30), (262, 872, 124, 56), (560, 740, 84, 18), (1700, 330, 96, 44)))
s.raw(f'<g fill="#dcffe9" opacity=".085">{g}</g>')

# first light over the ridges: jade turns to lime, lemon and, around the sun, peach and coral
s.rect(-2, 930, 1704, 330, ug(0, 938, 0, 1112, (0, '#0f8a6c', 0), (.28, '#38b98a', .8), (.58, '#98e288', 1), (.84, '#eaf694', 1), (1, '#fff09a', 1)))
s.rect(-2, 900, 1500, 380, rg(SX, 1186, 900, (0, '#ff7f8e', 1), (.40, '#ff9a7e', 1), (.54, '#ffc06e', 1), (.68, '#ffe27a', .95), (.84, '#f1f28c', .5), (1, '#c9f08c', 0), sy=.262))
for r_, o in ((150, .30), (112, .45)): s.circle(SX, SY, r_, '#fff9d2', opacity=o)
s.circle(SX, SY, 75, '#fffce6')
s.out += stars_and_title

# ---------------------------------------------------------------- the long blue ridges of the Appalachians: crest, folded flanks with a lit and a shaded side, mist at the foot
s.defs.append(''.join(f'<linearGradient id="{s._uid}f{i}" x1=".70" y1=".52" x2=".06" y2=".98"><stop offset=".06" stop-color="{c}" stop-opacity="0"/><stop offset="1" stop-color="{c}" stop-opacity="{a}"/></linearGradient>' for i, (c, a) in enumerate((('#5160c0', .62), ('#2f49b8', .74), ('#1b3196', .84), ('#14247c', .84)))))      # strongest along the spur, gone at the far side
def ridge(P, c, mist, d, f, seed, step=(70, 140), fuzz=1.6, warm=None):
    """One ridge. c, mist: colours at crest and foot, d: how far down it can be seen, f: shade of its folds."""
    r = random.Random(seed); L = along(P, 6); y0 = min(y for _, y in L); H = lambda x: at_x(L, x)
    T = [(x, H(x) + r.uniform(-fuzz, fuzz)) for x in range(-20, 1721, 11)]; B = y0 + d + 190
    s.path(pl(T, False) + f'V{B:.0f}H-20z', ug(0, y0, 0, y0 + d, (0, c), (1, mist)))
    if warm: s.path(pl(T, False) + f'V{B:.0f}H-20z', ug(SX - 60, 0, 1050, 0, (0, warm, .85), (1, warm, 0)))
    for x0, dx in ((-90, 1.0), (-40, 1.7)):                               # two sets of spurs, the second larger and starting lower
        x = x0
        while x < 1720:
            w = r.uniform(*step) * dx * r.choice((.75, 1, 1.3)); y = H(x) + r.uniform(3, 12) * dx; q = B - y; e = q / (d * 1.15); b = -r.uniform(.10, .55) * w * e; m = r.uniform(.15, .4)
            s.path(rel([('M', x, y), ('C', x + w * .10, y + d * .22, x + w * .34, y + d * .40, x + w * .58, y + d * .95), ('L', x + w * .8 * e, B - 60), ('L', x + b, B - 60), ('C', x + b * .6, y + d * .9, x + b * m, y + d * .4, x, y), 'Z'], 0), f'url(#{s._uid}f{f})'); x += w * .82
RD1 = [(-20, 1090), (120, 1078), (260, 1084), (420, 1070), (560, 1082), (720, 1068), (880, 1078), (1020, 1062), (1180, 1074), (1340, 1060), (1500, 1070), (1720, 1054)]
RD2 = [(-20, 1118), (150, 1104), (330, 1118), (500, 1108), (680, 1122), (860, 1126), (1000, 1116), (1140, 1096), (1270, 1070), (1370, 1046), (1450, 1038), (1530, 1046), (1610, 1072), (1720, 1090)]
RD3 = [(-20, 1112), (110, 1128), (260, 1122), (400, 1144), (560, 1140), (720, 1164), (880, 1180), (1040, 1188), (1200, 1202), (1400, 1208), (1720, 1202)]
RD4 = [(-20, 1240), (400, 1232), (700, 1222), (900, 1212), (1060, 1196), (1220, 1170), (1380, 1150), (1520, 1124), (1640, 1118), (1720, 1104)]
ridge(RD1, '#7f9fe8', '#b9ccf4', 54, 0, 1, (40, 84), 1.0, '#c9a0e2'); ridge(RD2, '#5f84e0', '#9ab4f0', 90, 1, 2, (50, 104), 1.4, '#9a86dc'); ridge(RD3, '#4166cf', '#7597e8', 110, 2, 3, (62, 128), 1.8); ridge(RD4, '#3150b6', '#5a86da', 130, 3, 4, (74, 150), 2.2)
def mist(cx, cy, w, h, c='#ffffff', o=.42):
    """A thin lens of morning mist."""
    a, b = cx - w / 2, cx + w / 2; s.path(rel([('M', a, cy), ('C', a + w * .22, cy - h * .3, cx - w * .2, cy - h, cx, cy - h * .9), ('S' if 0 else 'C', cx + w * .22, cy - h * .8, b - w * .2, cy - h * .2, b, cy), ('C', b - w * .25, cy + h * .5, cx + w * .1, cy + h * .7, cx - w * .06, cy + h * .6), ('C', a + w * .3, cy + h * .5, a + w * .16, cy + h * .2, a, cy), 'Z']), c, opacity=o)
for q in ((520, 1128, 620, 7, '#fff0f4', .5), (130, 1118, 330, 5, '#fff0f4', .45), (900, 1160, 460, 8, '#eef4ff', .5), (610, 1186, 520, 9, '#dfeaff', .42), (1560, 1116, 300, 6, '#eef4ff', .4), (330, 1178, 300, 6, '#dfeaff', .3)): mist(*q)

# ---------------------------------------------------------------- trees: leafy crowns and spring blossom, drawn once and used many times
def crownsym(name, cols, seed, n=13, marks=(9, 6), rx=50, ry=46, dots=None):
    """A round tree crown about 100 wide, middle at 0,0, light from the top left. cols = dark, middle, light, high light."""
    r = random.Random(seed); dk, md, lt, hi = cols
    with symbol(name):
        s.path(blob(3, 5, rx, ry, n, r), dk); s.path(blob(-2, -2, rx * .93, ry * .91, n, r), md); s.path(blob(-10, -13, rx * .62, ry * .55, max(7, n - 5), r), lt); a = b = ''
        for _ in range(marks[0]): t, v = r.uniform(2.5, 5.1), r.uniform(.15, .78); a += f'M{n1(rx*v*math.cos(t)-6)} {n1(ry*v*math.sin(t)-5)}q4.500 -6.500 10 0'
        for _ in range(marks[1]): t, v = r.uniform(-.7, 2.1), r.uniform(.42, .84); b += f'M{n1(rx*v*math.cos(t)-5)} {n1(ry*v*math.sin(t))}q5 6.500 10 0'
        s.path(a, stroke=hi, sw=3.6); s.path(b, stroke=dk, sw=3.6)
        if dots: s.path(''.join(f'M{n1(rx*v*math.cos(t))} {n1(ry*v*math.sin(t))}h.1' for t, v in [(r.uniform(0, 6.28), r.uniform(.1, .86)) for _ in range(12)]), stroke=dots, sw=6)
for q in (1, 2):
    crownsym(f'dusk{q}', ('#052f33', '#0a4547', '#0f5856', '#1f7f73'), q + 70, marks=(6, 3))
    crownsym(f'deep{q}', ('#07403f', '#0e5c50', '#167561', '#33a57c'), q + 10)
    crownsym(f'mid{q}', ('#0d5f4c', '#1b8a5c', '#37ad64', '#8bdc74'), q + 20)
    crownsym(f'lime{q}', ('#2c8c4c', '#5fc552', '#96e05a', '#dcf98c'), q + 30)
    crownsym(f'white{q}', ('#a9a5dc', '#e6def6', '#ffffff', '#ffffff'), q + 40, dots='#ffc3d8')
    crownsym(f'pink{q}', ('#c9478f', '#ff8fbb', '#ffc0d8', '#fff0f6'), q + 50, dots='#e8559a')
    crownsym(f'bud{q}', ('#8d1f7c', '#d63d9c', '#f47cc0', '#ffc2e4'), q + 60, dots='#a2288a')
def tree(kind, x, y, h, trunk='#5a3560', sh=True):
    """A single tree; x, y = foot, h = height."""
    k = h / 100 * .62
    if sh: s.ellipse(x + h * .16, y + h * .01, h * .34, h * .055, '#1c6b4a', opacity=.45)
    s.path(f'M{n1(x-h*.035)} {n1(y+h*.02)}L{n1(x-h*.02)} {n1(y-h*.46)}H{n1(x+h*.03)}L{n1(x+h*.045)} {n1(y+h*.02)}Z', trunk); use(kind, x, y - h * .66, k, ky=k * 1.12)
def firsym(name, cols):
    """Conifer 100 high, foot at 0,0."""
    d, m, l = cols
    with symbol(name):
        if name == 'spruce': s.rect(-2.5, -9, 5, 10, '#4a2f5a')
        for i in range(5):
            yt, yb = -100 + i * 16.5, -72 + i * 16.8; w = 11 + i * 4.8; z = w / 3.2; sk = lambda n: ''.join(f'q{n1(-z*.5)} {n1(z*.55)} {n1(-z*1.07)} 0' for _ in range(n))
            s.path(f'M0 {n1(yt)}L{n1(w)} {n1(yb)}' + sk(6) + 'Z', m if i % 2 else mix(m, d, .28)); s.path(f'M0 {n1(yt)}L{n1(w)} {n1(yb)}' + sk(3) + 'Z', d); s.path(f'M{n1(-w*.18)} {n1(yt+12)}L{n1(-w*.60)} {n1(yb-2)}', stroke=l, sw=2)
firsym('fir', ('#0a4a50', '#12676a', '#3aa08c')); firsym('fir2', ('#0c5a50', '#1a8064', '#5fc584')); firsym('spruce', ('#1c5a78', '#2c7f92', '#5cb4b2'))
def fir(name, x, y, h, sh=True):
    if sh: s.ellipse(x + h * .08, y, h * .24, h * .04, '#1c6b4a', opacity=.45)
    use(name, x, y, h / 100)
def woods(P, base, col, lobe=14, hi=None):
    """A wood seen from afar: curly tree tops along P, straight down to base."""
    d = fur(P, lobe); s.path(d + f'V{base}H{n1(P[0][0])}z', col)
    if hi: s.path(d, stroke=hi, sw=3)

# ---------------------------------------------------------------- the valley: far woods, a dairy farm on the hill, green fields
woods([(-20, 1262), (300, 1262), (640, 1246), (820, 1234), (980, 1238), (1140, 1230), (1300, 1206), (1460, 1178), (1590, 1160), (1720, 1140)], 1420, '#1f5a9a', 11, '#3f86c4')
s.path(sm([(1240, 1290), (1330, 1242), (1430, 1210), (1540, 1190), (1630, 1180), (1720, 1176)]) + 'V1420H1240z', ug(1240, 0, 1720, 0, (0, '#4fb978'), (1, '#8fdd66')))
s.path(sm([(1420, 1250), (1520, 1222), (1620, 1214), (1720, 1216)]) + 'V1420H1420z', '#b5ea62'); s.path(sm([(1500, 1290), (1590, 1256), (1720, 1250)]) + 'V1420H1500z', '#6fcf58')
def cow(x, y, k, flip=False):
    """Black and white dairy cow; x, y = ground."""
    with s.at(x, y, k, 0, flip):
        s.path('M-22 -14V0M-15 -14V0M14 -14V0M21 -14V0', stroke='#e6def6', sw=5.5, cap='butt'); s.path('M-27 -32Q-28 -36 -22 -36H20Q28 -38 32 -44L42 -40L48 -30Q46 -25 38 -27L29 -20Q27 -12 20 -12H-20Q-27 -13 -27 -32Z', '#ffffff'); s.path('M-20 -36Q-22 -22 -10 -22Q0 -24 -2 -36ZM8 -12Q6 -24 16 -25Q26 -22 24 -13ZM32 -44L42 -40L43 -34L34 -33Z', '#2f2556'); s.path('M-27 -32Q-33 -24 -30 -14', stroke='#2f2556', sw=2.6); s.path('M43 -28L48 -30Q46 -25 40 -26Z', '#ff9cc3')
s.path('M1290 1240Q1360 1210 1440 1222T1560 1206T1720 1200M1330 1262Q1420 1236 1500 1246', stroke='#e8f9a8', sw=4)
s.path(pl([(1398, 1222), (1398, 1192), (1412, 1176), (1428, 1170), (1444, 1176), (1458, 1192), (1458, 1222)]), '#e8505f'); s.path(pl([(1444, 1176), (1458, 1192), (1478, 1188), (1478, 1218), (1458, 1222)]), '#b5364f'); s.path(pl([(1428, 1166), (1445, 1172), (1462, 1191), (1482, 1187), (1464, 1168), (1446, 1163)]), '#5a6fd0'); s.path('M1394 1194L1410 1175L1428 1168L1446 1175L1462 1194', stroke='#ffffff', sw=4)
s.path('M1417 1222V1199H1439V1222M1417 1199L1439 1222M1439 1199L1417 1222', stroke='#ffffff', sw=2.6); s.rect(1488, 1166, 17, 54, '#e9e4fa'); s.rect(1499, 1166, 6, 54, '#b9b0e0'); s.path('M1487 1167a9.500 9 0 0 1 19 0Z', '#5a6fd0')
for q in ((1530, 1210, .44, True), (1634, 1224, .52), (1682, 1238, .56, True), (1652, 1196, .42)): cow(*q)
woods([(-20, 1290), (400, 1300), (700, 1290), (860, 1280), (1040, 1290), (1240, 1270), (1400, 1262), (1520, 1268), (1620, 1290), (1720, 1296)], 1520, '#17756e', 14, '#3aa588')

# ---------------------------------------------------------------- Burruss Hall, measured from photographs: two notched towers with a carved panel between them, a pale stone doorway, slate roofed wings, gabled ends
HS, HSh, HSm, HSt, HSr, HSd = '#cdc4d8', '#ebe2d6', '#b4a9c8', '#e2c09a', '#cf9d88', '#a093be'       # Hokie Stone in the light: grey, pale, violet grey, tan, rust, dark
HX, HXl, HXd, HXr = '#8279ad', '#968dbd', '#6d6499', '#9c7f96'                                          # the same stone turned away from the sun
LM, LMs, LMd = '#fff1d6', '#e6cbb0', '#b9979f'                                                        # limestone trim: light, shaded, dark
SLA, SLAl, SLAd = '#4a63bd', '#7f9ae4', '#36489a'                                                     # slate
GW, GWh, GD, GDh = '#ffd35c', '#fff0ac', '#2b3479', '#5a70c4'                                         # window glass: lamplight and dark
def stones(x0, y0, x1, y1, n, seed, cols=((HSh, 5), (HSm, 5), (HSt, 3), (HSd, 3), (HSr, 1)), ch=8.2, wd=(8, 19)):
    """Loose blocks of stone in straight courses, one path per colour."""
    r = random.Random(seed); used = set(); D = {c: '' for c, _ in cols}; bag = [c for c, k in cols for _ in range(k)]; rows = max(1, int((y1 - y0) / ch))
    for _ in range(n * 2):
        j = r.randrange(rows); w = r.uniform(*wd); x = r.uniform(x0 + 1, max(x0 + 1.5, x1 - w - 1)); key = [(j, q) for q in range(int(x // 6), int((x + w) // 6) + 1)]
        if any(q in used for q in key): continue
        used.update(key); D[r.choice(bag)] += f'M{n1(x)} {n1(y0+j*ch+.8)}h{n1(min(w, x1-x-.5))}v{n1(ch-1.7)}h{n1(-min(w, x1-x-.5))}z'; n -= 1
        if n <= 0: break
    for c, d in D.items():
        if d: s.path(d, c)
def notches(x0, x1, y, h=9, n=3, col=HS, cap=LM, side=None, gap=.42):
    """Battlements on a wall top at y: n teeth, each with a pale coping."""
    u = (x1 - x0) / (n + (n - 1) * gap); d = e = ''
    for i in range(n): a = x0 + i * u * (1 + gap); d += f'M{n1(a)} {n1(y+.5)}v{n1(-h)}h{n1(u)}v{n1(h)}z'; e += f'M{n1(a-1)} {n1(y-h+.4)}v-3.4h{n1(u+2)}v3.4z'
    s.path(d, col); s.path(e, cap)
def win(cx, y0, y1, w, n=2, lit='g', arch=0, fr=LM, sill=LMs, bar=None):
    """Mullioned window with n lights. lit: g glowing, d dark, m mixed. arch: rise of a curved head."""
    z = 3.2; x0 = cx - w / 2
    top = lambda e: f'M{n1(x0-e)} {n1(y1+e*.4)}V{n1(y0-e+arch)}' + (f'Q{n1(cx)} {n1(y0-e-arch)} {n1(x0+w+e)} {n1(y0-e+arch)}' if arch else f'H{n1(x0+w+e)}') + f'V{n1(y1+e*.4)}Z'
    s.path(top(z), fr); u = w / n; a = b = ''
    s.path(top(0), GD if lit != 'g' else GW)
    if lit == 'm': s.path(''.join(f'M{n1(x0+i*u)} {n1(y0+arch)}h{n1(u)}V{n1(y1)}h{n1(-u)}z' for i in range(n) if i % 2 == 0), GW)
    if lit == 'g': s.path(f'M{n1(x0)} {n1(y0+arch+(y1-y0)*.30)}V{n1(y0+arch)}' + (f'Q{n1(cx)} {n1(y0-arch)} {n1(x0+w)} {n1(y0+arch)}' if arch else f'H{n1(x0+w)}') + f'V{n1(y0+arch+(y1-y0)*.30)}Z', GWh)
    s.path(''.join(f'M{n1(x0+i*u)} {n1(y0-(arch*.45 if arch else 0))}V{n1(y1)}' for i in range(1, n)) + f'M{n1(x0)} {n1(bar or y0+(y1-y0)*.42+arch*.4)}h{n1(w)}', stroke=fr, sw=2.3, cap='butt')
    s.rect(x0 - z - 1.5, y1 + z * .4, w + 2 * z + 3, 3.2, sill)
def lancet(cx, y0, y1, w, col): s.path(f'M{n1(cx-w/2)} {n1(y1)}V{n1(y0+w*.7)}Q{n1(cx-w/2)} {n1(y0+w*.2)} {n1(cx)} {n1(y0)}Q{n1(cx+w/2)} {n1(y0+w*.2)} {n1(cx+w/2)} {n1(y0+w*.7)}V{n1(y1)}Z', col)

def burruss(x, y, k=1):
    """x, y = middle of the foot; the towers stand 464 high."""
    with s.at(x, y, k):
        for f in (-1, 1):                                                 # wings
            a, b = (184, 334) if f > 0 else (-334, -184)
            l0, r0 = (0, 14) if f > 0 else (14, 0); LX = lambda yy: a - 6 + (l0 + 6) * (-190 - yy) / 50; RX = lambda yy: b + 6 - (r0 + 6) * (-190 - yy) / 50
            s.path(pl([(a - 6, -190), (a + l0, -240), (b - r0, -240), (b + 6, -190)]), SLA); r = random.Random(f)
            s.path(''.join(f'M{n1(q)} {yy+1.2}h{n1(r.uniform(9, 18))}v9h-12z' for yy in (-229, -218, -207) for q in [r.uniform(a + 18, b - 36) for _ in range(5)]), SLAl, opacity=.55)
            s.path(''.join(f'M{n1(LX(yy))} {yy}H{n1(RX(yy))}' for yy in (-229, -218, -207, -197)), stroke=SLAd, sw=1.8, cap='butt'); s.path(f'M{a+l0} -240H{b-r0}', stroke=SLAl, sw=4)
            s.rect(a, -189, 150, 189, HS); stones(a, -186, b, 0, 105, f * 5 + 40); s.rect(a, -190, 150, 4.5, LM); notches(a + 2, b - 2, -189, 7, 6)
            s.rect(a, -8, 150, 8, HSd); s.path(f'M{a} -66H{b}M{a} -122H{b}', stroke=LMs, sw=3, cap='butt')
            for i in range(3):
                cx = a + 27 + i * 48; win(cx, -170, -136, 30, 3, 'gmd'[(i + (f > 0)) % 3]); win(cx, -112, -78, 30, 3, 'mgg'[(i + (f > 0)) % 3]); win(cx, -50, -18, 30, 3, 'gdm'[(i * 2 + (f > 0)) % 3], arch=5)
            for i in range(2): cx = a + 51 + i * 48; s.rect(cx - 3.5, -182, 7, 182, HSm); s.rect(cx - 5, -128, 10, 5, LM); s.rect(cx + 1, -182, 2.5, 182, HSd)
        for f in (-1, 1):                                                 # gabled ends
            a, b = (332, 452) if f > 0 else (-452, -332); c = (a + b) / 2
            s.path(pl([(b, 0), (b + 20, -7), (b + 20, -196), (c + 20, -262), (c, -264), (b, -198)]), HX); s.path(pl([(c, -266), (c + 22, -262), (b + 26, -196), (b + 2, -199)]), SLA)
            s.path(pl([(a, 0), (a, -198), (c, -264), (b, -198), (b, 0)]), HS); stones(a, -196, b, 0, 92, f * 7 + 60); stones(c - 26, -236, c + 26, -200, 11, f * 7 + 61); s.path(pl([(a - 5, -194), (c, -272), (b + 5, -194), (b + 5, -203), (c, -283), (a - 5, -203)]), LM); s.path(pl([(c, -272), (b + 5, -194), (b + 5, -203), (c, -283)]), LMs)
            s.path(f'M{c-4} -280L{c} -298L{c+4} -280Z', LM); s.circle(c, -297, 4, LM); lancet(c, -232, -206, 10, LM); lancet(c, -228, -208, 5.500, GD)
            s.path(f'M{a} -66H{b}M{a} -126H{b}', stroke=LMs, sw=3, cap='butt'); win(c, -178, -140, 52, 5, 'g' if f < 0 else 'm'); win(c, -114, -78, 52, 5, 'm' if f < 0 else 'g'); win(c, -50, -18, 52, 5, 'g', arch=5); s.rect(a, -8, 120, 8, HSd)
            s.rect(b - 7, -192, 7, 192, HSd, opacity=.55)
        for f in (-1, 1):                                                 # lower blocks beside the towers
            a, b = (100, 186) if f > 0 else (-186, -100)
            s.path(pl([(b, 0), (b + 13, -5), (b + 13, -250), (b, -250)]), HX); s.rect(a, -250, 86, 250, HS); stones(a, -246, b, 0, 100, f * 9 + 80); s.rect(a - 2, -253, 90, 5, LM); notches(a, b, -252, 9, 4)
            for yy in (-222, -160, -104, -46): win((b - 26 if f > 0 else a + 26), yy, yy + 26, 14, 2, 'g' if (yy // 3 + f) % 2 else 'd')
            s.path(f'M{a} -66H{b}M{a} -190H{b}', stroke=LMs, sw=3, cap='butt'); s.rect(a, -8, 86, 8, HSd)
        s.path(pl([(106, 0), (106, -250), (150, -250), (168, -206), (168, 0)]), '#3f3278', opacity=.34); s.path(pl([(-332, 0), (-332, -190), (-318, -190), (-306, -160), (-306, 0)]), '#3f3278', opacity=.30)      # cast shadows
        # the tower: its shaded side first, then the front in three stages
        s.path(pl([(106, 0), (138, -9), (138, -196), (134, -206), (134, -296), (128, -306), (128, -346), (123, -352), (123, -463), (94, -464), (94, -340)]), HX)
        stones(108, -192, 137, -12, 26, 11, ((HXl, 3), (HXd, 3), (HXr, 1)), wd=(7, 13)); stones(103, -296, 133, -200, 14, 12, ((HXl, 3), (HXd, 3), (HXr, 1)), wd=(7, 13)); stones(97, -456, 122, -312, 20, 13, ((HXl, 3), (HXd, 3), (HXr, 1)), wd=(6, 11))
        for q in range(2): lancet(106 + q * 10, -404, -352, 5.5, HXd)
        s.path('M96 -470v7h7v-7zM108 -469v7h6v-7zM117.500 -468v6h5.500v-6z', HX); s.path('M106 -196L138 -200v4L106 -190ZM102 -300L134 -303v4L102 -294ZM97 -346L128 -348v4L97 -341Z', LMd)
        s.rect(-29, -420, 58, 240, HSd); stones(-29, -334, 29, -186, 34, 14, ((HSm, 4), (HS, 4), (HXl, 2))); s.path(pl([(-29, -420), (-14, -420), (-8, -330), (-8, -184), (-29, -184)]), '#4d3f86', opacity=.36)
        s.rect(-29, -424, 58, 6, LM); s.rect(-29, -416, 58, 84, LMs); s.path(pl([(-29, -416), (-12, -416), (-6, -332), (-29, -332)]), LMd)
        for i in range(3): lancet(-17 + i * 17, -410, -372, 11, LMd if i else '#a27f92'); lancet(-17 + i * 17, -404, -374, 5.500, '#8c6c8a')
        s.path('M-24 -350l8 -11l8 11l-8 11zM-8 -350l8 -11l8 11l-8 11zM8 -350l8 -11l8 11l-8 11z', stroke='#a27f92', sw=2.6); s.path('M-29 -368H29M-29 -332H29', stroke=LM, sw=3.2, cap='butt')
        for f in (-1, 1):                                                 # the two towers
            a, b = (29, 94) if f > 0 else (-94, -29)
            s.rect(a, -458, 65, 122, HS); stones(a, -456, b, -340, 50, f * 3 + 20); notches(a, b, -457, 10, 3); s.path(f'M{a-1} -424H{b+1}', stroke=LM, sw=3.6, cap='butt')
            for i in range(3): cx = a + 14 + i * 18.5; lancet(cx, -416, -352, 11.5, LM); lancet(cx + .8, -409, -354, 6.200, LMd)
            s.path(pl([(a - (3 if f < 0 else 0), -340), (a, -350), (b, -350), (b + (3 if f > 0 else 0), -340)]), LM)
            s.rect(b - 6, -455, 6, 104, HSd, opacity=.5)
        for a, b in ((-101, -29), (29, 101)): s.rect(a, -340, 72, 146, HS); stones(a, -336, b, -200, 58, a + 300); s.path(f'M{a} -296H{b}', stroke=LMs, sw=3.4, cap='butt'); lancet((a + b) / 2, -334, -304, 9, LM); lancet((a + b) / 2 + .6, -329, -306, 4.600, GD); s.rect(b - 5, -338, 5, 140, HSd, opacity=.45)
        s.path(pl([(-106, 0), (-106, -194), (-101, -204), (101, -204), (106, -194), (106, 0)]), HS); stones(-106, -200, -76, 0, 40, 30); stones(76, -200, 106, 0, 40, 31); s.path('M-106 -194L-101 -203H-76V-194ZM106 -194L101 -203H76V-194Z', LM)
        win(0, -322, -296, 26, 2, 'd'); s.rect(-26, -262, 52, 48, LMs); win(0, -256, -218, 36, 3, 'g')
        # pale limestone front with buttresses, the great arched window and the doorway
        s.rect(-78, -186, 156, 186, LM); s.rect(60, -186, 18, 186, LMs); s.path('M-78 -118H78', stroke=LMs, sw=5, cap='butt'); s.rect(-78, -8, 156, 8, LMs)
        for f in (-1, 1):
            for q, w in ((69, 11), (43, 11)): cx = f * q; s.path(f'M{cx-w/2} -118V-190L{cx} -204L{cx+w/2} -190V-118Z', '#fff9ea' if f < 0 else LM); s.path(f'M{cx+.5} -118V-203L{cx+w/2} -190V-118Z', LMs)
            s.rect(f * 56 - 6.5, -180, 13, 58, LMs); lancet(f * 56, -172, -126, 8, LMd); s.rect(f * 56 - 4, -114, 8, 16, LMd); s.path(f'M{f*56-7} -114h14l-4 8h-6z', LMs)
            s.rect(f * 48 - 5, -72, 10, 4, '#3b2a5e'); s.path(f'M{f*48-5.5} -68h11l-2 19h-7z', '#ffcf57'); s.path(f'M{f*48-2} -68h5l-1 19h-3z', '#fff3b4'); s.path(f'M{f*48-6} -68h12M{f*48-4} -49h8', stroke='#3b2a5e', sw=2.4)
        s.path('M-32 -122V-156Q0 -182 32 -156V-122Z', LMd); s.path('M-28 -122V-153Q0 -176 28 -153V-122Z', GW); s.path('M-28 -140V-153Q0 -176 28 -153V-140Z', GWh); s.path('M-17 -159V-122M-6 -164V-122M6 -164V-122M17 -159V-122M-28 -141H28', stroke=LM, sw=2.8, cap='butt'); s.path('M-22 -148q5 -7 10 0M-11 -152q5 -7 10 0M1 -152q5 -7 10 0M12 -148q5 -7 10 0', stroke=LM, sw=2.2)
        s.path('M-28 -182h56M-24 -178l6 6l6 -6l6 6l6 -6l6 6l6 -6l6 6l6 -6', stroke=LMd, sw=2.4)
        s.path('M-42 0V-56Q0 -92 42 -56V0Z', LMs); s.path('M-37 0V-53Q0 -84 37 -53V0Z', LMd); s.path('M-32 0V-50Q0 -76 32 -50V0Z', '#5c2546'); s.path('M-29 -46Q0 -70 29 -46V-40H-29Z', GW); s.path('M-18 -53V-40M-6 -57V-40M6 -57V-40M18 -53V-40', stroke='#5c2546', sw=2.6, cap='butt')
        for a in (-27, -13, 1, 15): s.rect(a, -36, 12, 36, '#b5494f' if a < 1 else '#9c3a4a'); s.rect(a + 2.5, -32, 7, 13, '#ffbf5a')
        s.path('M-46 -58Q0 -97 46 -58', stroke='#fff9ea', sw=3.6)

# ---------------------------------------------------------------- campus ground, trees behind the hall, Burruss Hall, its terrace
s.rect(560, 1440, 1142, 480, ug(0, 1440, 0, 1900, (0, '#7ad455'), (.5, '#5cc355'), (1, '#2f9f58')))
for i, (x, y, q) in enumerate(((716, 1330, 42), (760, 1300, 36), (900, 1268, 34), (940, 1252, 30), (974, 1262, 28), (1356, 1262, 30), (1400, 1250, 34), (1440, 1266, 28), (1612, 1300, 44), (1660, 1330, 52), (1700, 1290, 46), (1690, 1400, 58), (1640, 1420, 50))): use(('mid', 'deep', 'lime', 'mid')[i % 4] + str(1 + i % 2), x, y, q / 50)
for i, (x, y, q) in enumerate(((590, 1330, 38), (640, 1326, 40), (690, 1330, 38), (610, 1366, 42), (668, 1372, 44), (716, 1378, 40), (640, 1410, 46), (700, 1424, 46), (560, 1350, 38))): use(('deep', 'mid', 'deep')[i % 3] + str(1 + i % 2), x, y, q / 50)
burruss(TX, TBASE)
def person(x, y, h, shirt, pants, skin, hair, flip=False, pose='walk', bag=None):
    """Small figure; x, y = ground, h = height. pose: walk, stand, throw, sit, cheer."""
    P = s.path
    with s.at(x, y, h / 100, 0, flip):
        s.ellipse(4, 1, 26, 5, '#2b7a45', opacity=.5); up = 0
        if pose == 'sit': P('M-4 -14Q16 -22 20 -4M2 -12Q22 -14 30 -2', stroke=pants, sw=11); up = 32
        else: P('M-3 -44L-12 -22L-17 -2' if pose != 'stand' else 'M-5 -44L-7 -2', stroke=darken(pants, .22), sw=10); P('M3 -44L13 -24L15 -2' if pose != 'stand' else 'M5 -44L7 -2', stroke=pants, sw=10)
        with s.at(0, up):
            arm = {'walk': 'M4 -66Q15 -56 14 -46M-4 -68Q-14 -58 -8 -46', 'stand': 'M6 -66Q15 -54 10 -42M-6 -66Q-15 -54 -10 -42', 'sit': 'M6 -66Q18 -58 20 -46M-6 -66Q-14 -56 -10 -44', 'throw': 'M6 -68Q22 -72 32 -84M-6 -66Q-16 -58 -18 -46', 'cheer': 'M7 -68Q20 -80 18 -98M-7 -68Q-20 -80 -18 -98'}[pose]
            P(arm, stroke=darken(shirt, .16), sw=7.5)
            if bag: s.rect(-19, -74, 14, 26, bag, r=5)
            P('M-10 -74Q0 -79 10 -74L11 -40H-11Z', shirt); P('M3 -77Q8 -76 10 -74L11 -40H4Z', darken(shirt, .18)); s.rect(-3, -82, 7, 9, darken(skin, .18), r=3); s.circle(1, -88, 10.5, skin); P('M-10 -86C-13 -103 11 -106 12 -92Q3 -95 -2 -93Q-4 -86 -10 -86Z', hair)
            for a, b in {'walk': ((14, -44), (-8, -44)), 'stand': ((10, -40), (-10, -40)), 'sit': ((21, -44), (-10, -42)), 'throw': ((34, -86), (-18, -44)), 'cheer': ((18, -101), (-18, -101))}[pose]: s.circle(a, b, 4.4, skin)
def lamp(x, y, h):
    """Campus lamp post with a glass globe, still lit."""
    with s.at(x, y, h / 100): s.circle(0, -92, 24, '#fff2a0', opacity=.35); P = s.path; P('M-7 0L-4 -8H4L7 0Z', '#2f2a66'); s.rect(-2.600, -82, 5.2, 78, '#2f2a66'); P('M-6 -80H6L8 -87H-8Z', '#2f2a66'); P('M-8 -87C-11 -98 -5 -105 0 -109C5 -105 11 -98 8 -87Z', '#fff8cf'); P('M2 -107C6 -102 10 -97 8 -87H3Z', '#ffd766')

# ---------------------------------------------------------------- the Drillfield, a huge oval lawn with crossing paths
OX, OY, ORX, ORY = 1190, 1604, 640, 110
s.ellipse(OX, OY + 4, ORX + 15, ORY + 13, '#cf9f8c'); s.ellipse(OX, OY, ORX + 14, ORY + 11, '#ffe5bf'); ov = s.clip(f'<ellipse cx="{OX}" cy="{OY}" rx="{ORX-4}" ry="{ORY-3}"/>')
s.raw(f'<g clip-path="{ov}">'); s.rect(540, 1480, 1160, 250, ug(0, 1490, 0, 1714, (0, '#8fe052'), (1, '#c2f25e')))
for i in range(-9, 11): x0 = OX + i * 62; x1 = OX + i * 104; s.path(pl([(x0, 1486), (x0 + 31, 1486), (x1 + 52, 1716), (x1, 1716)]), '#a6e84f')
WALKS = [([(520, 1560), (800, 1590), (1090, 1612), (1400, 1656), (1640, 1716)], 11), ([(1166, 1480), (1180, 1540), (1150, 1610), (1040, 1670), (900, 1716)], 12), ([(1840, 1560), (1560, 1580), (1300, 1604), (1132, 1622)], 10)]
for P_, w_ in WALKS: s.path(sm(P_), stroke='#d9a98c', sw=w_ + 4)
for P_, w_ in WALKS: s.path(sm(P_), stroke='#ffe5bf', sw=w_)
s.raw('</g>')
# terrace, steps, hedge and flower beds in front of the hall
s.path(pl([(TX - 150, 1476), (TX + 156, 1476), (TX + 176, 1502), (TX - 170, 1502)]), '#f3dcc4'); s.rect(TX - 170, 1500, 346, 17, HSm); stones(TX - 170, 1500, TX + 176, 1517, 46, 77); s.rect(TX - 174, 1497, 354, 5, LM)
for i in range(4): s.rect(TX - 34 - i * 5, 1481 + i * 9, 68 + i * 10, 9, ('#fff4e0', '#efd3bb')[i % 2])
for i in range(17):
    for sx in (-1, 1): x = TX + sx * (62 + i * 24); s.path(blob(x, 1516 + abs(i - 4) * .35, 15, 9, 8, R), '#1f7f55' if i % 2 else '#2f9a5a')
s.path(''.join(f'M{n1(TX+sx*(58+i*8.7))} {n1(1519+R.uniform(-3,4))}h.1' for i in range(44) for sx in (-1, 1)), stroke='#ffd23f', sw=7); s.path(''.join(f'M{n1(TX+sx*(62+i*11.3))} {n1(1524+R.uniform(-3,3))}h.1' for i in range(34) for sx in (-1, 1)), stroke='#ff6fa8', sw=7); s.path(''.join(f'M{n1(TX+sx*(60+i*17))} {n1(1512+R.uniform(-2,2))}h.1' for i in range(22) for sx in (-1, 1)), stroke='#ffffff', sw=6)
for x, y, h in ((TX - 250, 1512, 196), (TX + 262, 1514, 204)): fir('spruce', x, y, h)
for k_, x, y, h in (('bud1', TX - 112, 1506, 92), ('bud2', TX + 118, 1506, 96), ('white1', TX - 330, 1522, 112), ('white2', TX + 346, 1524, 116), ('white1', TX - 420, 1534, 124), ('pink1', TX + 440, 1534, 120), ('white2', TX + 190, 1512, 84), ('white1', TX - 186, 1512, 86), ('lime1', TX + 520, 1548, 132)): tree(k_, x, y, h)
for x in (TX - 66, TX + 72): lamp(x, 1522, 62)
# morning on the lawn: cadets at drill, a disc in the air, a picnic, a dog
SK_ = ('#8d5a3b', '#f1c19b', '#c68642', '#5c3a26', '#e0a47c')
for j in range(3):
    for i in range(6): person(1218 + i * 27 + j * 13, 1572 + j * 19, 38 + j * 1.5, '#37539c', '#ffffff', SK_[(i * 2 + j) % 5], '#24356e')
person(1408, 1600, 41, '#37539c', '#ffffff', '#8d5a3b', '#24356e', pose='throw')
PX, PY = 1494, 1640; s.path(pl([(PX - 38, PY - 8), (PX + 32, PY - 13), (PX + 48, PY + 3), (PX - 26, PY + 9)]), '#ffffff'); s.path(pl([(PX - 38, PY - 8), (PX - 3, PY - 10.5), (PX + 11, PY + 6), (PX - 26, PY + 9)]), '#ff6392'); s.path(pl([(PX - 32, PY), (PX + 40, PY - 5), (PX + 48, PY + 3), (PX - 26, PY + 9)]), '#ffd447', opacity=.75)
for a in ((1008, 1580, 42, '#ff6392', '#3a2f86', '#f1c19b', '#a5562a', False, 'throw'), (1092, 1566, 40, '#ffc51f', '#2f6fd0', '#8d5a3b', '#2a1630', True, 'cheer'), (1112, 1628, 45, '#ff7f3a', '#3a2f86', '#c68642', '#2a1630', False, 'walk', '#5a3cd0'), (1144, 1626, 44, '#22b8a6', '#4a3a8a', '#5c3a26', '#20122e', False, 'walk', '#ff6392'), (1590, 1604, 42, '#a066ff', '#26407a', '#e0a47c', '#d98a3a', True, 'walk', '#ffc51f'),
          (1012, 1650, 48, '#5b8cff', '#3a2f86', '#f1c19b', '#6a3a26', True, 'walk', '#ff7f3a'), (PX - 44, PY + 4, 50, '#ff5f7e', '#2f6fd0', '#5c3a26', '#20122e', False, 'sit'), (PX + 52, PY + 2, 50, '#a066ff', '#22907f', '#f1c19b', '#b8622a', True, 'sit')): person(*a)
s.ellipse(1050, 1536, 11, 4, '#ffffff'); s.ellipse(1050, 1535, 7, 2.3, '#ff6392')

# ---------------------------------------------------------------- the Duck Pond, with Solitude, the gazebo, the footbridge and weeping willows
def solitude(x, y, k):
    """The old white house by the pond; x, y = middle of its foot, 180 wide."""
    W, Ws, G, Gd, B, Bd = '#fffaf0', '#d5cdee', '#3f8f86', '#2a6a72', '#d9604a', '#a63f4c'
    with s.at(x, y, k):
        P = s.path; s.ellipse(8, 1, 104, 8, '#1f7a4e', opacity=.5)
        for a, h in ((-90, 100), (78, 104)): s.rect(a, -h, 15, h, B); s.rect(a + 9, -h, 6, h, Bd); s.rect(a - 2, -h - 4, 19, 6, Bd); P(''.join(f'M{a} {-h+8+i*9}h9' for i in range(int(h / 9))), stroke='#ef8a6c', sw=2)
        s.rect(-76, -72, 154, 72, W); s.rect(54, -72, 24, 72, Ws); P(''.join(f'M-76 {-66+i*8}H78' for i in range(8)), stroke='#e2dbf2', sw=1.8, cap='butt'); P(pl([(-84, -70), (-64, -98), (66, -98), (86, -70)]), G); P(pl([(40, -98), (66, -98), (86, -70), (58, -70)]), Gd); P(''.join(f'M{-54+i*18} -97L{-66+i*21} -71' for i in range(7)), stroke=Gd, sw=2)
        for a in (-60, -22, 16): s.rect(a - 1.5, -62, 17, 21, '#ffffff'); s.rect(a, -60, 14, 18, GD); s.rect(a, -60, 14, 8, GDh); P(f'M{a+7} -60v18M{a} -51h14', stroke='#ffffff', sw=2)
        P(pl([(-56, -30), (-46, -40), (40, -40), (50, -30)]), G); s.rect(-52, -31, 98, 5, W); s.rect(-48, -26, 90, 26, '#b9a9dd')      # porch
        for a in (-50, -28, -6, 16, 40): s.rect(a, -28, 5, 28, '#ffffff')
        s.rect(-20, -24, 11, 24, B); s.rect(-42, -22, 12, 14, GW); s.rect(24, -22, 12, 14, GW)
def gazebo(x, y, k):
    with s.at(x, y, k):
        P = s.path; s.ellipse(5, 0, 58, 9, '#1f7a4e', opacity=.5); P('M-48 -8L-40 -14H40L48 -8L46 2Q0 10 -46 2Z', '#c98a5c'); P('M-46 -2Q0 6 46 -2V2Q0 10 -46 2Z', '#8f5748')
        for a in (-14, 14): s.rect(a - 2, -66, 4, 54, '#cfc0ea')
        P('M-40 -34Q0 -28 40 -34M-40 -22Q0 -16 40 -22', stroke='#ffffff', sw=3.4); P(''.join(f'M{a} {-33+.0025*(1600-a*a)*.9:.1f}V-16' for a in range(-36, 40, 9)), stroke='#ffffff', sw=2.2)
        for a in (-40, 40, -22, 22): s.rect(a - 3, -68, 6, 58, '#ffffff' if a < 0 else '#e6def6')
        P('M-50 -66Q-26 -78 -10 -104H10Q26 -78 50 -66Q0 -56 -50 -66Z', PK_ := '#e8505f'); P('M10 -104Q26 -78 50 -66Q30 -61 12 -60.500Q14 -84 2 -104Z', '#b5364f'); P('M-30 -72Q-14 -84 -4 -103M-6 -61Q-4 -84 0 -103', stroke='#ff8a86', sw=2.6); P('M-6 -104L0 -122L6 -104Z', '#ffd98a'); s.circle(0, -122, 4, '#ffd98a')
def willow(x, y, h, seed, cols=('#3f9d55', '#7cc94c', '#c6ee68')):
    """Weeping willow in fresh yellow green; x, y = foot."""
    r = random.Random(seed)
    with s.at(x, y, h / 100):
        s.ellipse(8, 0, 44, 6, '#1f7a4e', opacity=.5); s.path('M-7 1C-4 -20 -7 -40 -14 -66L-8 -70L0 -52L10 -72L16 -68C7 -44 5 -20 9 1Z', '#7a4a4e'); s.path(sm([(-46, -30), (-50, -62), (-32, -94), (0, -104), (34, -94), (52, -60), (47, -28), (30, -52), (0, -60), (-30, -52)], True), cols[0]); D = {c: '' for c in cols}
        for i in range(21):
            u = -1 + 2 * ((i * 8) % 21) / 20; X = u * 50 + r.uniform(-2, 2); yb = -10 - 24 * (1 - abs(u)) ** 1.6 - r.uniform(0, 9); y0 = -101 + 14 * u * u
            D[cols[(0, 1, 2, 1)[i % 4]]] += limb([(u * 20, y0 + 3), (X * .86, y0 + 9 + 10 * abs(u)), (X * 1.04, -58), (X + r.uniform(-2, 2), yb)], [5, 9.5, 9, 2.4], 4)
        for c in cols: s.path(D[c], c)
        s.path(sm([(-34, -88), (-14, -99), (8, -101)]), stroke='#e6fb9a', sw=4)
def tuft(x, y, h, cols, seed, n=6, sp=.24):
    """A tuft of grass or reeds, x, y = foot."""
    r = random.Random(seed); D = {}
    for i in range(n): a = (i - (n - 1) / 2) * sp + r.uniform(-.08, .08); L = h * r.uniform(.66, 1.05); D[cols[i % len(cols)]] = D.get(cols[i % len(cols)], '') + rel([('M', x - 3 + i, y), ('Q', x + math.sin(a) * L * .35 - 3, y - L * .7, x + math.sin(a) * L, y - math.cos(a) * L), ('Q', x + math.sin(a) * L * .35 + 4, y - L * .6, x + 3 + i, y), 'Z'])
    for c, d in D.items(): s.path(d, c)
def duck(x, y, k, kind='white', flip=False):
    """A swimming duck facing right; x, y = waterline."""
    B, D, H, L = {'white': ('#ffffff', '#cfd2f4', '#ffffff', '#ff9a2e'), 'drake': ('#d9d2ea', '#8c6a5a', '#1f9a6a', '#ffc83a'), 'hen': ('#c08a5a', '#8a5a44', '#a8714a', '#ff9a2e'), 'chick': ('#ffdf4d', '#e8a92a', '#ffe97a', '#ff8a2e')}[kind]
    with s.at(x, y, k, 0, flip):
        s.path('M-34 4H36M-24 9H22', stroke='#e9fbff', sw=3.4); s.path('M-30 -14Q-40 -20 -38 -26Q-20 -20 -4 -20C2 -20 8 -22 10 -30L24 -26C30 -8 22 4 6 4H-14C-26 4 -32 -4 -30 -14Z', B); s.path('M-22 -14Q-6 -20 8 -8Q-2 0 -14 -2Q-22 -6 -22 -14Z', D); s.path('M6 -26C4 -46 32 -46 30 -28C29 -20 22 -14 14 -16C8 -18 7 -22 6 -26Z', H); s.path('M28 -34L43 -29Q42 -24 28 -26Z', L); s.circle(21, -33, 2.9, NIGHT)
        if kind == 'drake': s.path('M8 -21Q16 -14 25 -21', stroke='#ffffff', sw=3.4)
POND = [(1010, 1826), (1080, 1790), (1190, 1772), (1320, 1766), (1450, 1774), (1580, 1764), (1730, 1770), (1730, 1900), (1600, 1908), (1450, 1914), (1290, 1904), (1150, 1898), (1050, 1870)]
s.path(sm([(x, y - 7) for x, y in POND], True), '#c9ef7a'); s.path(sm([(x, y + 9) for x, y in POND], True), '#1f7f5c'); s.path(sm(POND, True), ug(0, 1766, 0, 1902, (0, '#b8f5e4'), (.32, '#57cfe0'), (1, '#1d8fc8'))); pc = s.clip(f'<path d="{sm(POND, True)}"/>')
s.raw(f'<g clip-path="{pc}">'); s.path(blob(1132, 1786, 74, 22, 12, R), '#3aa98f', opacity=.55); s.path(blob(1520, 1782, 90, 22, 12, R), '#3aa98f', opacity=.55); s.path('M1290 1764h132l-14 38h-104z', '#f4f0ff', opacity=.5)
for _ in range(30): x, y = R.uniform(1040, 1690), R.uniform(1790, 1896); s.rect(x, y, R.uniform(26, 84), 3.4, R.choice(('#dffbff', '#ffe9b0', '#9fe9f2', '#ffc6d8')), r=1.7, opacity=.75)
s.raw('</g>')
def footbridge(x, y, k):
    """Small wooden bridge over the creek that feeds the pond; x, y = middle of the deck line at the banks."""
    A, Al, Ad = '#c9804e', '#f0b27c', '#8a4f48'; f = lambda t, h=0: (-80 + 160 * t, -22 * 4 * t * (1 - t) - h)
    with s.at(x, y, k):
        s.path(sm([f(i / 8, -9) for i in range(9)], False), stroke=Ad, sw=9, cap='butt'); s.path(sm([f(i / 8) for i in range(9)], False), stroke=A, sw=9, cap='butt'); s.path(sm([f(i / 8, 3.5) for i in range(9)], False), stroke=Al, sw=3.4, cap='butt')
        for i in range(7): a, b = f(.04 + i * .1533); s.rect(a - 2.8, b - 27, 5.6, 27, Ad if i % 6 else A); s.rect(a - 2.8, b - 27, 2.4, 27, Al)
        s.path(sm([f(i / 8, 25) for i in range(9)], False), stroke=A, sw=6, cap='butt'); s.path(sm([f(i / 8, 27) for i in range(9)], False), stroke=Al, sw=2.4, cap='butt'); s.path(sm([f(i / 8, 13) for i in range(9)], False), stroke=A, sw=4, cap='butt')
s.path(sm([(1476, 1742), (1520, 1736), (1566, 1742), (1580, 1764), (1610, 1786), (1450, 1790), (1468, 1764)], True), '#57cfe0'); s.path(sm([(1476, 1742), (1520, 1736), (1566, 1742), (1574, 1754), (1520, 1750), (1470, 1754)], True), '#9fe9ea')
for x, y, h, q in ((1216, 1782, 128, 3), (1664, 1790, 176, 5)): willow(x, y, h, q)
for k_, x, y, h in (('mid1', 1056, 1782, 74), ('lime2', 1440, 1762, 88), ('pink2', 1268, 1772, 84), ('white2', 1600, 1776, 78)): tree(k_, x, y, h)
solitude(1346, 1770, .90); footbridge(1520, 1776, .98); gazebo(1130, 1806, .98)
person(1500, 1758, 44, '#ff6392', '#3a2f86', '#c68642', '#2a1630', pose='stand'); person(1529, 1756, 31, '#ffd447', '#2f6fd0', '#8d5a3b', '#2a1630', pose='cheer')
for q in ((1206, 1830, .66, 'white'), (1258, 1838, .66, 'white'), (1322, 1852, .70, 'drake'), (1420, 1846, .70, 'hen'), (1384, 1856, .42, 'chick'), (1360, 1863, .42, 'chick'), (1402, 1868, .42, 'chick'), (1338, 1874, .42, 'chick'), (1490, 1820, .60, 'drake', True), (1548, 1846, .70, 'white', True), (1604, 1834, .66, 'white', True), (1636, 1858, .70, 'hen', True), (1284, 1874, .70, 'drake'), (1500, 1872, .72, 'white', True)): duck(*q)
for i, (x, y, h) in enumerate(((1176, 1884, 40), (1196, 1890, 32), (1046, 1858, 38), (1066, 1870, 46), (1090, 1878, 34))): tuft(x, y, h, ('#2f9a5a', '#7ed957', '#1f8058'), i)

# ---------------------------------------------------------------- treetops far below the ledge
def treetops():
    r = random.Random(12); C = []
    for y, q in ((1938, 40), (1980, 48), (2028, 56), (2082, 64), (2140, 72), (2200, 78)):
        x = 640 + r.uniform(0, 40)
        while x < 1760: C.append((x + r.uniform(-12, 12), y + r.uniform(-10, 10) - (18 if x > 1300 else 0), q * r.uniform(.94, 1.15))); x += q * 1.42
    for i, (x, y, q) in enumerate(C):
        t = r.random() if x > 1130 or y < 1950 else r.uniform(.2, 1); k = ('white' if t < .08 else 'pink' if t < .13 else 'bud' if t < .18 else 'mid' if t < .46 else 'deep'); k = 'dusk' if k == 'deep' and (x < 960 or t > .84) else k; use(f'{k}{1 + i % 2}', x, y, q / 50, flip=i % 3 == 1)
    for n_, x, y, h in (('fir', 800, 2120, 150), ('fir2', 880, 2190, 170), ('fir', 1100, 2070, 130), ('fir', 1010, 2214, 150), ('fir2', 740, 2210, 150)): fir(n_, x, y, h, False)

# ---------------------------------------------------------------- the mountainside on the left, woods in new leaf with dogwood and redbud in flower
SL = [(-20, 1164), (90, 1172), (200, 1186), (320, 1216), (430, 1256), (540, 1316), (640, 1388), (716, 1462), (784, 1548), (846, 1644), (900, 1748), (960, 1880), (1010, 2010)]
s.path(sm(SL) + 'V2204H-20z', '#0c5650')
def slope(seed):
    r = random.Random(seed); C = []; y = 1150
    while y < 1900:
        q = 21 + (y - 1150) * .050; x = -30 + r.uniform(0, q)
        while x < 1000:
            X, Y = x + r.uniform(-.3, .3) * q, y + r.uniform(-.35, .35) * q
            if Y > at_x(SL, X) + q * .35: C.append((X, Y, q * r.uniform(.92, 1.2)))
            x += q * 1.45
        y += q * .92
    return sorted(C, key=lambda c: c[1])
for i, (x, y, q) in enumerate(slope(5)):
    t = random.Random(i * 7 + 3).random(); dp = y - at_x(SL, x)
    if dp < q * 1.7: k_ = 'lime' if t < .40 else 'mid'
    elif x < 350 and y > 1600: k_ = 'mid' if t < .62 else 'deep'
    elif x > 330 and y > 1390: k_ = 'dusk' if t < .42 else 'deep' if t < .92 else 'mid'
    else: k_ = 'mid' if t < .42 - dp / 900 else 'deep' if t < .92 else 'dusk'
    use(f'{k_}{1 + i % 2}', x, y, q / 50, flip=i % 3 == 0)
for i, (k_, x, y, q) in enumerate((('white', 36, 1196, 26), ('bud', 132, 1206, 25), ('white', 196, 1200, 24), ('pink', 78, 1262, 29), ('white', 186, 1282, 31), ('bud', 262, 1246, 27), ('white', 344, 1268, 29), ('pink', 14, 1334, 32), ('bud', 128, 1350, 32), ('pink', 268, 1330, 31), ('white', 60, 1420, 37), ('white', 218, 1412, 35), ('pink', 150, 1470, 38), ('bud', 22, 1520, 40), ('white', 96, 1580, 43), ('pink', 40, 1660, 46), ('white', 560, 1360, 26), ('bud', 622, 1420, 27))):
    use(f'{k_}{1 + i % 2}', x, y, q / 50, flip=i % 3 == 1); use(f"{('deep', 'mid')[i % 2]}{1 + i % 2}", x - q * .75, y + q * .95, q * .8 / 50); use(f"{('mid', 'deep')[i % 2]}{2 - i % 2}", x + q * .62, y + q * 1.05, q * .8 / 50)
for n_, x, y, h in (('fir', 304, 1456, 104), ('fir2', 676, 1502, 96), ('fir', 728, 1560, 112), ('fir2', 604, 1348, 78)): fir(n_, x, y, h, False)
for k_, x, y, q in (('lime2', 168, 1640, 40), ('lime1', 262, 1642, 42), ('pink1', 112, 1690, 44), ('lime2', 326, 1700, 46), ('white2', 214, 1700, 46), ('lime1', 78, 1752, 46), ('lime2', 30, 1716, 40), ('white1', 344, 1786, 42), ('lime1', 284, 1806, 46), ('pink2', 108, 1812, 44), ('lime2', 24, 1802, 42), ('lime1', 194, 1816, 44), ('mid1', 400, 1822, 44)): use(k_, x, y, q / 50)      # sunlit bushes and blossom behind the cub, so that its dark coat stands out

# ---------------------------------------------------------------- the ledge, a flat slab of sandstone that juts out over the valley, like McAfee Knob and Tinker Cliffs on the Appalachian Trail
def jag(P, amp, step, seed):
    """Breaks the line P into short straight pieces with small jumps, the edge of split rock."""
    r = random.Random(seed); o = [P[0]]
    for (a, b), (c, d) in zip(P, P[1:]):
        n = max(1, round(math.hypot(c - a, d - b) / step))
        for i in range(1, n + 1): t = i / n; o.append((a + (c - a) * t + (r.uniform(-.25, .25) * step if i < n else 0), b + (d - b) * t + (r.uniform(-amp, amp) if i < n else 0)))
    return o
def bed(top, bot, c, low, seed, joints=(), seams=5, cast=0, lit=.30):
    """One bed of rock between two lines that run left to right. low: colour of its underside, joints: x of upright cracks, cast: depth of the shadow thrown by the bed above."""
    r = random.Random(seed); T, B = lambda x: at_x(top, x), lambda x: at_x(bot, x); x0, x1 = top[0][0], min(top[-1][0], bot[-1][0]); H = lambda x: B(x) - T(x)
    s.path(pl(list(top) + list(bot)[::-1]), c); mid = [(x, T(x) + H(x) * r.uniform(.50, .74)) for x in [x0 + (x1 - x0) * i / 22 for i in range(23)]]
    s.path(pl(mid + list(bot)[::-1]), low); d = ''
    for _ in range(seams): a = r.uniform(x0 + 20, x1 - 210); L = r.uniform(90, 230); f = r.uniform(.24, .86); b = a + L; d += pl([(a, T(a) + H(a) * f), (a + L * .3, T(a + L * .3) + H(a + L * .3) * f - 3), (a + L * .62, T(a + L * .62) + H(a + L * .62) * f + 2), (b, T(b) + H(b) * f), (a + L * .55, T(a + L * .55) + H(a + L * .55) * f + 7)])
    s.path(d, darken(low, .26))
    for x in joints:
        k = r.uniform(-10, 10); h = H(x); s.path(pl([(x - 2, T(x)), (x + 3, T(x)), (x + 1 + k * .7, T(x) + h * .42), (x + 5 + k * .2, T(x) + h * .6), (x + 4 + k, B(x) + 1), (x - 4 + k, B(x) + 1), (x - 1 + k * .1, T(x) + h * .62), (x - 3 + k * .6, T(x) + h * .4)]), darken(low, .46))
    if cast: s.path(pl(list(top) + [(x, T(x) + min(H(x) * .55, cast * r.uniform(.6, 1.3))) for x in [x1 - (x1 - x0) * i / 24 for i in range(25)]]), darken(c, .46))
    else: s.path(pl([(x, y + 3.5) for x, y in top], False), stroke=lighten(c, lit), sw=7)
RT, RTd, PIT, CRK = '#fff0d4', '#ffd5a4', '#f2b287', '#d98c78'          # the flat top in the first sun
BACK = [(-20, 1840), (140, 1833), (330, 1843), (520, 1835), (700, 1843), (850, 1839), (950, 1851), (1002, 1866), (1024, 1884)]
LIP = [(-20, 1968), (60, 1962), (120, 1953), (250, 1966), (330, 1958), (380, 1951), (500, 1960), (620, 1943), (740, 1948), (850, 1932), (930, 1919), (988, 1903), (1024, 1884)]
treetops()
s.path(pl([(-20, 2204), (-20, 1990), (930, 1950), (872, 2010), (806, 2050), (752, 2104), (704, 2150), (676, 2204)]), '#321747')                       # all that lies in shadow under the overhang
wall = jag([(-20, 2098), (180, 2106), (380, 2098), (560, 2104), (726, 2092)], 5, 60, 3)
s.path(pl(wall + jag([(726, 2092), (712, 2120), (690, 2148), (672, 2204)], 6, 30, 4)[1:] + [(-20, 2204)]), '#6a3774')
for P, c in (([(60, 2100), (172, 2104), (150, 2150), (164, 2204), (38, 2204), (52, 2160)], '#7a4583'), ([(306, 2100), (398, 2098), (420, 2142), (404, 2204), (318, 2204), (330, 2150)], '#7a4583'), ([(560, 2104), (640, 2098), (628, 2160), (640, 2204), (552, 2204), (572, 2150)], '#7a4583'),
             ([(172, 2104), (200, 2106), (184, 2156), (196, 2204), (164, 2204), (150, 2150)], '#4c2460'), ([(398, 2098), (424, 2099), (444, 2140), (430, 2204), (404, 2204), (420, 2142)], '#4c2460'), ([(640, 2098), (726, 2092), (712, 2120), (690, 2148), (672, 2204), (640, 2204), (628, 2160)], '#54296a')): s.path(pl(jag(P + [P[0]], 3, 34, 5)[:-1]), c)
s.path('M246 2108l-8 34l12 26l-6 36M486 2104l10 30l-12 34l6 36', stroke='#3f1c55', sw=5)
bed(wall[:-1] and jag([(-20, 2050), (160, 2060), (330, 2050), (560, 2056), (700, 2044), (812, 2028)], 3, 70, 6), jag([(-20, 2116), (150, 2122), (260, 2112), (420, 2126), (560, 2112), (690, 2116), (760, 2092), (806, 2056)], 6, 44, 7), '#985184', '#7a3f77', 8, (300, 612), 5, 16)
bed(jag([(-20, 2010), (240, 2016), (500, 2004), (740, 1992), (912, 1954)], 2, 80, 9), jag([(-20, 2060), (120, 2074), (260, 2060), (400, 2074), (540, 2064), (660, 2070), (780, 2046), (860, 2016), (908, 1974)], 6, 42, 10), '#cb6f86', '#aa5279', 11, (150, 470, 742), 5, 17)
bed(LIP, jag([(-20, 2020), (90, 2012), (210, 2022), (330, 2006), (450, 2018), (560, 2006), (690, 1998), (800, 1982), (890, 1958), (956, 1932), (1004, 1906), (1020, 1890)], 6, 40, 12), '#f6a787', '#e0807c', 13, (226, 598, 846), 6)
s.path(pl(BACK + LIP[::-1][1:]), ug(0, 1836, 0, 1962, (0, RTd), (1, RT)))
# weathering on the flat top: shallow steps, cracks, pits and lichen
s.path(sm([(-20, 1872), (90, 1862), (230, 1868), (330, 1858), (300, 1880), (160, 1888), (-20, 1894)], True), '#ffe3bb'); s.path(sm([(640, 1862), (760, 1852), (900, 1860), (960, 1872), (860, 1884), (740, 1880)], True), '#ffe3bb'); s.path(sm([(380, 1922), (470, 1912), (590, 1918), (560, 1936), (440, 1942)], True), '#fff6e2')
s.path('M-20 1896C60 1886 120 1892 190 1884S300 1888 352 1874M640 1890C700 1882 760 1890 820 1882S910 1886 966 1874M270 1934C330 1922 380 1930 430 1920M676 1922C730 1912 770 1920 806 1910M30 1932q40 -10 74 -2', stroke=PIT, sw=5); s.path('M352 1874l22 12M820 1882l16 12l30 0M190 1884l14 13M730 1912l-14 -10', stroke=PIT, sw=4)
for a, b, c, d in ((886, 1902, 25, 6), (700, 1904, 17, 4.5), (352, 1902, 20, 5), (30, 1914, 18, 4.5)): s.ellipse(a, b, c, d, PIT); s.ellipse(a + 2, b + 1.5, c * .8, d * .62, CRK)
r = random.Random(9)
for a, b, c in ((742, 1866, '#cfeeb4'), (770, 1874, '#cfeeb4'), (716, 1872, '#a5dd9a'), (934, 1884, '#ffb866'), (912, 1890, '#ffb866'), (300, 1868, '#cfeeb4'), (322, 1860, '#a5dd9a'), (610, 1928, '#ffb866'), (640, 1922, '#ffc98a'), (160, 1936, '#cfeeb4'), (186, 1944, '#a5dd9a')): s.path(blob(a, b, r.uniform(9, 16), r.uniform(4, 6.5), 7, r, .7, .2), c)

# moss, bluets and red columbine in the cracks of the cliff
def columbine(x, y, k, rot=0, flip=False):
    """Hanging flower of wild columbine; x, y = where the stem holds it."""
    A, Al, Ad, Y, Yd = '#ff4b55', '#ff8a7a', '#c92a4e', '#ffd63f', '#f0a52a'
    with s.at(x, y, k, rot, flip):
        P = s.path; P('M4 22C14 12 18 -2 15 -17M0 20V-20', stroke=Ad, sw=9); P('M-4 22C-14 12 -18 -2 -15 -17', stroke=A, sw=9); s.circle(-15, -18, 5.5, Al); s.circle(0, -21, 5, Ad); s.circle(15, -18, 5.5, Ad)
        P('M-6 14C-20 14 -30 24 -34 38C-20 38 -8 32 -2 24Z', Al); P('M6 14C20 14 30 24 34 38C20 38 8 32 2 24Z', Ad); P('M-7 48L-9 64M-2 50L-3 68M4 50L4 67M9 47L11 62', stroke='#ffef9a', sw=3); P('M-9 65h.1M-3 69h.1M4 68h.1M11 63h.1', stroke=Yd, sw=6)
        P('M-17 22C-20 36 -16 48 -9 51L-3 44L3 51L9 44L13 50C19 44 20 34 17 22C10 14 -10 14 -17 22Z', Y); P('M4 17C10 17 14 19 17 22C20 34 19 44 13 50L9 44L5 49C10 38 9 26 4 17Z', Yd); P('M-10 24C-12 32 -11 38 -8 42', stroke='#fff3b0', sw=3)
def cleaf(x, y, k, rot, c):
    """Three-part columbine leaf."""
    with s.at(x, y, k, rot):
        for a, z in ((-58, .86), (58, .86), (0, 1)):
            with s.at(0, 0, z, a): s.path('M0 0C-8 -10 -22 -18 -20 -32C-14 -36 -10 -34 -8 -30C-8 -40 8 -40 8 -30C10 -34 14 -36 20 -32C22 -18 8 -10 0 0Z', c if a <= 0 else darken(c, .18)); s.path('M0 -3V-28', stroke=lighten(c, .4), sw=2.4)
def moss(P_, h, seed):
    """Cushions of moss with bluets along a line of rock."""
    r = random.Random(seed)
    for i, (x, y) in enumerate(along(P_, 3)): q = h * r.uniform(.8, 1.25); s.path(blob(x, y, q * 1.5, q * .72, 9, r, .62, .12), ('#2f9a5a', '#4fb84a', '#2f9a5a')[i % 3]); s.path(blob(x - q * .2, y - q * .22, q * 1.1, q * .4, 7, r, .62, .12), ('#7ed957', '#9be65f')[i % 2])
def bluet(x, y, k):
    with s.at(x, y, k, 12): s.path('M0 0C-7 -5 -7 -13 0 -15C7 -13 7 -5 0 0C5 -7 13 -7 15 0C13 7 5 7 0 0C7 5 7 13 0 15C-7 13 -7 5 0 0C-5 7 -13 7 -15 0C-13 -7 -5 -7 0 0Z', '#cfe0ff'); s.circle(0, 0, 3.8, '#ffd447')
moss([(-14, 1996), (24, 1990), (64, 1992)], 17, 3); moss([(286, 2058), (322, 2052), (352, 2056)], 13, 4); moss([(560, 1992), (590, 1988)], 11, 5); moss([(676, 2042), (706, 2036), (730, 2030)], 12, 8); moss([(-10, 2120), (30, 2116)], 15, 6)
for q in ((-2, 1978, .92), (26, 1974, 1.05), (50, 1980, .86), (300, 2040, .86), (326, 2036, .98), (578, 1974, .8), (694, 2024, .8), (716, 2018, .9)): bluet(*q)
CL = ('#2fa37a', '#2f9a5a', '#5fc552', '#3db868', '#1d9468')
for x, y, lv, fl in ((150, 2114, ((-34, 8, .95, -70), (30, 10, .95, 66), (-14, -2, 1.05, -24), (16, -2, 1.0, 28), (0, 14, .9, 176)), ((96, 2084, 60, 2112, .92, 6), (154, 2064, 132, 2094, 1.02, -4), (218, 2080, 212, 2118, .9, -8))),
                     (560, 2096, ((-26, 2, .9, -52), (22, 4, 1.0, 40), (0, -6, 1.1, -6), (34, 16, .86, 96)), ((476, 2050, 452, 2100, 1.08, 10), (520, 2090, 512, 2142, .84, 4), (616, 2060, 622, 2116, .96, -10)))):
    for a, b, c, d, z, q in fl: s.path(f'M{x} {y}Q{a} {b-34} {c} {d-20*z:.0f}', stroke='#7fbf4a', sw=4.6)
    for i, (a, b, z, q) in enumerate(lv): cleaf(x + a, y + b, z, q, CL[i])
    for a, b, c, d, z, q in fl: columbine(c, d, z, q)
s.path('M560 2096Q590 2030 640 2046', stroke='#7fbf4a', sw=4); s.path('M640 2040C652 2042 656 2056 650 2066C640 2064 634 2050 640 2040Z', '#ff4b55')
tuft(262, 1964, 34, ('#4fb84a', '#9be65f', '#2f9a5a'), 21); tuft(640, 1944, 30, ('#4fb84a', '#9be65f', '#2f9a5a'), 22, 5); tuft(868, 1846, 28, ('#4fb84a', '#9be65f', '#2f9a5a'), 23, 5); tuft(8, 1848, 34, ('#4fb84a', '#9be65f', '#2f9a5a'), 24)

# ---------------------------------------------------------------- the hikers: Chip with a huge pack, a bear cub, a screech owl and a box turtle
CY, CYd, VI, VIl, VId, VIx = '#ffc51f', '#dfa01e', '#7b5cf5', '#a58cff', '#5a3cd0', '#40289c'      # Chip's yellow, purple gear
PK, PKl, PKd, TE, TEl, TEd = '#ff6392', '#ffa3c0', '#d63a78', '#15a595', '#5fe0c8', '#0d7672'      # pink cloth, teal leather
def boot(x, y, k, ang=0):
    """Hiking boot with a thick sock; x, y = ankle, toe to the right, sole 46 below the ankle."""
    P = s.path
    with s.at(x, y, k, ang):
        s.rect(-20, -58, 38, 30, '#ffffff', r=7); P('M-20 -50H18M-20 -40H18', stroke=PK, sw=5, cap='butt'); s.rect(9, -58, 9, 30, '#cfc6ee', r=4)
        P('M-28 32V-22Q-28 -32 -18 -32H14Q24 -32 23 -21C23 -9 32 -3 45 2C59 8 67 17 66 32Z', TE); P('M-28 32V10C-8 22 34 18 66 24V32Z', TEd); P('M40 0C56 5 68 15 66 32H42C49 22 48 10 40 0Z', '#ffd98a'); P('M58 11C64 16 67 23 66 32H52C58 26 60 18 58 11Z', '#e0a850')
        P('M-20 -16C-18 -24 -10 -26 -2 -25', stroke=TEl, sw=5); s.rect(-32, -39, 60, 13, PK, r=6.5); s.rect(10, -39, 18, 13, PKd, r=6.5)
        P('M20 -17L0 -11M24 -7L4 1M33 1L14 11', stroke='#fff4d8', sw=5.5); P('M-28 -26q-9 4 -4 13', stroke=PKd, sw=5)
        P('M-33 28H68Q72 28 72 33V38H-36V32Q-36 28 -33 28Z', '#fff0d0'); P('M-36 36H72V41Q72 46 66 46H60l-4 -4h-10l-4 4h-12l-4 -4h-10l-4 4h-12l-4 -4h-10l-4 4H-29Q-36 46 -36 40Z', '#3a2470')
def owl(x, y, k, rot=0, flip=False):
    """Eastern screech owl in its red coat; x, y = feet, about 100 high."""
    A, Al, Ad, Ax, W = '#c9552b', '#ee8a4a', '#963a2a', '#5e2330', '#fff0dc'; P = s.path
    with s.at(x, y, k, rot, flip):
        P(sm([(-20, -6, 1), (-26, 16), (-16, 24, 1), (-6, 6, 1)], True), Ad); P('M-22 4l-3 14M-14 6l-3 16', stroke=Ax, sw=3)
        P(sm([(-36, -92, 1), (-26, -84), (0, -88), (26, -84), (36, -92, 1), (37, -66), (35, -46), (30, -18), (14, -1), (-14, -1), (-30, -18), (-35, -46), (-37, -66)], True), A)
        P(sm([(-20, -44), (0, -36), (20, -44), (22, -22), (10, -3), (-10, -3), (-22, -22)], True), W); P('M-9 -34v7M1 -31v8M11 -34v7M-14 -22v6M-4 -19v7M6 -19v7M15 -22v6M-8 -10v4M2 -9v4', stroke=A, sw=3.4)
        P(sm([(-35, -48, 1), (-20, -40), (-15, -22), (-22, -4, 1), (-34, -20)], True), Ad); P(sm([(35, -48, 1), (20, -40), (15, -22), (22, -4, 1), (34, -20)], True), Ax); P('M-30 -36l8 5M-31 -27l8 5M-29 -18l7 4', stroke=Al, sw=3.4); P('M30 -36l-8 5M31 -27l-8 5M29 -18l-7 4', stroke=A, sw=3.4)
        P(sm([(-36, -92, 1), (-32, -78), (-34, -62), (-26, -46), (-9, -44), (0, -56), (9, -44), (26, -46), (34, -62), (32, -78), (36, -92, 1), (20, -82), (0, -70, 1), (-20, -82)], True), Al); P(sm([(-34, -88, 1), (-28, -80), (-31, -63), (-25, -49), (-10, -47), (-2, -60), (-6, -72), (-20, -79)], True), W); P(sm([(34, -88, 1), (28, -80), (31, -63), (25, -49), (10, -47), (2, -60), (6, -72), (20, -79)], True), '#f3d4bd')
        for q in (-16, 16): s.circle(q, -62, 11.5, Ax); s.circle(q, -62, 9.6, '#ffd21f'); s.circle(q + 1.5, -61, 5.6, NIGHT); s.circle(q - .6, -64, 2.3, '#ffffff')
        P('M-4.500 -55Q0 -58 4.500 -55L0 -44Z', '#7a6a8a'); P('M0 -86v9M-8 -84l2 7M8 -84l-2 7', stroke=Ad, sw=3.2)
        P('M-13 -2v5M-7 -2v5M7 -2v5M13 -2v5', stroke='#ffb84a', sw=5.5)
def cub(x, y, k, paw):
    """Black bear cub walking upright, one paw held up; x, y = ground. paw = where Chip's hand is, in the cub's own units."""
    F, Fl, Fd, Fr, T = '#4b3a6b', '#6d5796', '#33264f', '#ffc08a', '#e8b27e'; P = s.path; px, py = paw
    with s.at(x, y, k):
        P(sm([(-46, -70), (-8, -64), (-14, -36), (-22, -10), (-56, -10), (-56, -40)], True), Fd); P(sm([(-58, -14), (-40, -22), (-20, -10), (-14, 0), (-60, 0)], True), Fd)
        P(sm([(44, -134), (80, -126), (px, py)]), stroke=Fd, sw=33)
        P(sm([(-46, -150), (0, -166), (44, -150), (58, -104), (54, -62), (28, -40), (-22, -38), (-54, -62), (-60, -104)], True), F); P(sm([(20, -160), (44, -150), (58, -104), (54, -62), (28, -40), (4, -39), (34, -66), (40, -110)], True), Fd)
        P(sm([(-26, -112), (0, -126), (24, -112), (30, -80), (10, -56), (-14, -58), (-30, -82)], True), Fl)
        P(sm([(4, -70), (28, -86), (54, -70), (64, -40), (62, -14), (28, -12), (22, -36), (2, -48)], True), F); P(sm([(24, -12), (44, -24), (66, -14), (74, 0), (22, 0)], True), F); P('M56 -10q3 4 2 8M66 -8q2 4 1 7', stroke=Fd, sw=3.6)
        # head
        for a, b, c in ((-46, -238, F), (52, -240, Fd)): s.circle(a, b, 21, c); s.circle(a + 1, b + 2, 11.5, '#c98a94')
        P(sm([(-62, -196), (-48, -236), (4, -252), (56, -236), (70, -194), (54, -156), (8, -144), (-42, -154)], True), F); P(sm([(30, -249), (58, -234), (70, -194), (54, -156), (8, -144), (-14, -147), (40, -172), (52, -212)], True), Fd)
        P(sm([(-10, -178), (4, -200), (34, -204), (54, -188), (52, -164), (28, -152), (2, -158)], True), T); P(sm([(38, -202), (54, -188), (52, -164), (28, -152), (8, -156), (40, -170)], True), '#c98a68')
        P(sm([(14, -196), (28, -202), (42, -196), (36, -184), (26, -181), (18, -186)], True), NIGHT); P('M20 -196q5 -3 10 -2', stroke='#8d7fc0', sw=3.4); P('M27 -181v6M8 -174Q26 -158 44 -174', stroke=NIGHT, sw=4.4); P('M17 -167Q27 -158 37 -167Q27 -163 17 -167Z', '#e8557e', '#e8557e', 3)
        for q in (-12, 48): s.ellipse(q, -212, 8.4, 10.4, NIGHT); s.circle(q + 2.6, -216, 3.4, '#ffffff'); s.circle(q - 2, -207, 1.8, '#ffffff')
        P('M-24 -230q8 -6 16 -2M42 -232q8 -4 14 2', stroke=Fl, sw=5); s.ellipse(-28, -190, 9, 6, '#d9618f', opacity=.75)
        # neckerchief, near arm with a walking stick
        P(sm([(-46, -154, 1), (0, -140), (46, -152, 1), (44, -138), (12, -122), (2, -100, 1), (-14, -124), (-46, -140)], True), PK); P(sm([(46, -152, 1), (44, -138), (12, -122), (2, -100, 1), (0, -128)], True), PKd); P('M-26 -139h.1M-10 -132h.1M4 -118h.1', stroke='#ffffff', sw=6)
        P(limb([(-98, -186), (-92, -110), (-86, 0)], [7, 8, 7]), '#8a5436'); P('M-98 -184l-10 -12', stroke='#8a5436', sw=5); P('M-99 -184C-118 -190 -120 -210 -108 -220C-96 -212 -92 -196 -99 -184Z', '#8fdc5c'); P('M-98 -186C-90 -200 -78 -204 -70 -200C-74 -188 -86 -182 -98 -186Z', '#4fb84a')
        P(limb([(-42, -136), (-76, -112), (-92, -112)], [40, 34, 30]), F); s.circle(-93, -112, 15, F); P('M-104 -118q6 -3 13 -1M-105 -110q6 -2 13 0', stroke=Fd, sw=3.6)
        P(sm([(-59, -204), (-46, -236), (-4, -250)]), stroke=Fr, sw=5.5); P(sm([(-66, -240), (-56, -256), (-42, -258)]), stroke=Fr, sw=5); P(sm([(-44, -148), (-66, -126), (-88, -126)]), stroke=Fr, sw=4.6); P(sm([(-57, -92), (-52, -66)]), stroke=Fr, sw=4.6)
def turtle(x, y, k, flip=False):
    """Eastern box turtle walking to the right with its own little bedroll; x, y = ground."""
    S, Sd, O, Y, L, Ld = '#6b4034', '#43253a', '#ff9a2e', '#ffd34a', '#c9713a', '#8a4636'; P = s.path
    with s.at(x, y, k, 0, flip):
        s.ellipse(4, 0, 78, 8, '#8a4a6a', opacity=.4); P(sm([(-66, -18, 1), (-84, -10), (-88, -4, 1), (-64, -10, 1)], True), L)
        P('M-36 -20l-3 14M32 -20l-3 14', stroke=Ld, sw=17)
        P(sm([(48, -26), (62, -44), (78, -56), (98, -56), (108, -42), (100, -30), (84, -26), (66, -12)], True), O); P(sm([(66, -12), (84, -26), (100, -30), (108, -42), (106, -34), (98, -22), (76, -8), (56, -8)], True), L); P('M92 -34Q100 -30 107 -36', stroke=Sd, sw=3.4); s.circle(92, -45, 6.4, '#fff3d0'); s.circle(93.5, -45, 4.4, '#d8322e'); s.circle(94, -45, 2.4, NIGHT); P('M70 -40h.1M76 -30h.1M80 -48h.1', stroke=Y, sw=5)
        P(sm([(-70, -16, 1), (-66, -50), (-34, -80), (6, -84), (44, -66), (62, -30), (62, -16, 1)], True), S); P(sm([(62, -16, 1), (62, -30), (44, -66), (20, -80), (40, -48), (36, -22), (-70, -16, 1)], True), Sd)
        P('M-30 -66L-44 -30M-30 -66L-28 -30M-30 -66L-12 -36M10 -74L-6 -42M10 -74L10 -38M10 -74L26 -42M42 -56L30 -30M42 -56L44 -28M42 -56L54 -32M-56 -40L-62 -24M-56 -40L-50 -22', stroke=O, sw=5); P('M-33 -69h7M6 -77h9M40 -59h5', stroke=Y, sw=6); P(sm([(-64, -46), (-36, -76), (0, -82)]), stroke='#ffc08a', sw=4.6)
        P('M-74 -14Q-6 -4 66 -14Q68 -24 60 -26Q-6 -16 -70 -26Q-78 -22 -74 -14Z', '#8a5436'); P('M-60 -17l6 -5M-36 -14l5 -6M-10 -13l3 -6M16 -13l1 -6M40 -15v-6', stroke=Y, sw=4.6)
        P('M-52 -18Q-50 -8 -44 -6M46 -18Q48 -8 54 -6', stroke=L, sw=19); P('M-49 2h.1M-42 3h.1M-35 1h.1M49 2h.1M56 3h.1M63 1h.1', stroke='#fff0d0', sw=4.4)
        s.rect(-34, -106, 58, 26, TE, r=12); s.rect(-34, -92, 58, 12, TEd, r=6); P('M-20 -106v26M10 -106v26', stroke='#ffd98a', sw=5, cap='butt'); s.circle(24, -93, 13, TEl); P('M24 -93q6 -5 6 2q-3 8 -11 4q-6 -8 2 -13', stroke=TEd, sw=3)

def turned(cx, cy, size, rot):
    """Turns a point given in Chip's own units (body 200 wide) into a place on the page."""
    k = size / 200; a = math.radians(rot); return lambda p, q: (cx + k * (p * math.cos(a) - q * math.sin(a)), cy + k * (p * math.sin(a) + q * math.cos(a)))
def pack(cx, cy, size, rot=3):
    """The huge backpack, seen past Chip's back, with a bedroll on top and an owl on the bedroll."""
    k = size / 200; w = turned(cx, cy, size, rot); P = s.path
    with s.at(cx, cy, k, rot):
        P(sm([(-66, 78), (-150, 86), (-190, 66), (-200, 6), (-192, -66), (-170, -106), (-120, -122), (-50, -120)], True), VI); P(sm([(-66, 78), (-150, 86), (-190, 66), (-198, 26), (-150, 50), (-60, 40)], True), VId); P(sm([(-192, 22), (-187, -62), (-170, -94)]), stroke=VIl, sw=7)
        P(sm([(-172, -90), (-178, -120), (-152, -140), (-60, -146), (-40, -120), (-52, -96), (-110, -82)], True), VId); P(sm([(-168, -108), (-152, -130), (-100, -134)]), stroke=VI, sw=7)
        s.rect(-196, -52, 34, 74, TE, r=9); s.rect(-180, -52, 18, 74, TEd, r=8); s.rect(-191, -68, 24, 20, '#fff0d0', r=5); P('M-189 -28v24', stroke=TEl, sw=5)      # water bottle in its pocket
        P(sm([(-210, -10, 1), (-150, -16, 1), (-142, 32), (-152, 64), (-196, 62), (-212, 32)], True), VIl); P(sm([(-210, -10, 1), (-150, -16, 1), (-149, -4, 1), (-210, 2, 1)], True), VIx); P(sm([(-150, -4, 1), (-142, 32), (-152, 64), (-176, 64), (-162, 32)], True), VI)
        P(sm([(-160, -194), (-40, -202), (-24, -172), (-40, -140), (-160, -134)], True), PK); P(sm([(-160, -151, 1), (-28, -160, 1), (-31, -147), (-42, -140), (-160, -134, 1)], True), PKd)      # bedroll
        P('M-104 -198C-94 -179 -94 -157 -104 -138M-62 -201C-52 -182 -52 -160 -62 -142', stroke='#ffe2ec', sw=9, cap='butt'); s.ellipse(-160, -164, 24, 31, PKl); P('M-160 -164c4 -8 13 -1 8 8c-7 11 -21 2 -18 -12c4 -18 26 -14 28 6', stroke=PKd, sw=5)
        P('M-128 -193C-116 -178 -116 -154 -128 -134V-108', stroke=VIx, sw=9, cap='butt'); s.rect(-137, -122, 18, 15, '#ffd98a', r=4); s.rect(-132, -118, 8, 7, VIx)
    owl(*w(-88, -194), k * .92, rot + 2)
def hiker(cx, cy, size, rot=3):
    """Chip striding to the right, soles .95 * size below the middle of the body. Returns the place of the left hand."""
    k = size / 200; w = turned(cx, cy, size, rot); P = s.path; gy = cy + .95 * size; arm = darken(CY, .12)
    h1, h2 = w(-40, 90), w(40, 90); b1, b2 = (cx - .31 * size, gy - .213 * size), (cx + .325 * size, gy - .184 * size)      # a long step, the back foot rolling off its toes
    P(f'M{n1(h1[0])} {n1(h1[1])}Q{n1(h1[0]-.01*size)} {n1(h1[1]+.10*size)} {n1(b1[0]+.05*size)} {n1(b1[1]-.13*size)}', stroke=darken(CY, .24), sw=20 * k); boot(b1[0], b1[1], k * .80, 17)
    P(f'M{n1(h2[0])} {n1(h2[1])}Q{n1(h2[0]+.09*size)} {n1(h2[1]+.05*size)} {n1(b2[0]-.005*size)} {n1(b2[1]-.13*size)}', stroke=arm, sw=20 * k); boot(b2[0], b2[1], k * .80)
    L, Rr = w(-164, 60), w(192, 10); s.arm(*w(-94, 24), *w(-150, 94), *L, size, color=CY)      # the left arm reaches back for the cub's paw
    tip = (cx + 1.10 * size, gy + 1); ux, uy = Rr[0] - tip[0], Rr[1] - tip[1]; q = lambda t: (tip[0] + ux * t, tip[1] + uy * t); ang = math.degrees(math.atan2(uy, ux)) + 90
    s.arm(*w(94, 24), *w(156, 74), *Rr, size, color=CY)                   # the right hand on a trekking pole
    s.line(*q(0), *q(.5), '#cfc6ee', 7 * k); s.line(*q(.42), *q(1.06), PK, 10 * k); s.line(*q(.45), *q(.55), '#ffffff', 10 * k); s.line(*q(.965), *q(1.19), '#d98f52', 15 * k); s.line(*q(1.17), *q(1.21), '#6b3f4e', 17 * k)
    with s.at(*q(.09), k, ang): s.ellipse(0, 0, 14, 5.5, VIx)
    P(f'M{n1(q(1.17)[0])} {n1(q(1.17)[1])}q{n1(34*k)} {n1(4*k)} {n1(13*k)} {n1(46*k)}', stroke=VIx, sw=5 * k)
    n0 = len(s.out); s.chip(cx, cy, size, pose='stand', mood='joy', color=CY, rotate=rot, shadow=False, arms=False, look=(6, -3))
    assert 'a24 22' in s.out[n0 + 2] and 'a24 22' in s.out[n0 + 5]; del s.out[n0 + 1:n0 + 7]      # the kit's standing legs go: this Chip strides
    with s.at(cx, cy, k, rot):
        for f in (1, -1): P(f'M{f*97} -62Q{f*108} 0 {f*96} 74', stroke=VId if f < 0 else VIx, sw=12.5, cap='butt'); P(f'M{f*97} -60Q{f*108} 0 {f*96} 70', stroke=VIl, sw=2.6, dash='6 5', cap='butt'); s.rect(f * 101.5 - 10, 10, 20, 13, '#ffd98a', r=4); s.rect(f * 101.5 - 5.5, 13.5, 11, 6, VIx)
        P('M-99.500 69Q0 82 99.500 69C97 79 91 88 83 93.500Q0 101 -83 93.500C-91 88 -97 79 -99.500 69Z', VId); P('M70 74.500Q86 72 99.500 69C97 79 91 88 83 93.500Q74 95 64 96Q71 87 70 74.500Z', VIx); P('M-93 75.500Q0 87 93 75.500', stroke=VIl, sw=2.6, dash='7 6', cap='butt'); s.rect(-17, 75, 34, 22, '#fff0d0', r=6); s.rect(-10, 80, 20, 12, VIx, r=3); s.rect(-2.300, 77, 4.6, 18, '#e0a850', r=2)
        # bandana with flying ends, and a headlamp for the climb before sunrise
        P(sm([(-94, -84, 1), (-122, -100), (-146, -92), (-168, -106, 1), (-154, -80), (-126, -76), (-96, -72, 1)], True), PKd); P(sm([(-94, -82, 1), (-120, -70), (-136, -52), (-158, -50, 1), (-132, -34), (-108, -46), (-92, -70, 1)], True), PK)
        P('M-101 -60C-101 -80 -93 -92 -82 -99Q0 -112 82 -99C93 -92 101 -80 101 -60Q0 -83 -101 -60Z', PK); P('M64 -102Q74 -100.500 82 -99C93 -92 101 -80 101 -60Q90 -64 78 -66.500C82 -80 76 -94 64 -102Z', PKd); P('M-84 -82h.1M-64 -94h.1M-46 -81h.1M44 -92h.1M60 -79h.1M88 -80h.1M-30 -97h.1M34 -79h.1', stroke='#ffffff', sw=8); s.circle(-97, -77, 10, PKd)
        s.circle(0, -90, 35, '#fff3a8', opacity=.30); s.rect(-24, -109, 48, 37, VIx, r=11); s.rect(-24, -109, 48, 11, VId, r=5); s.circle(0, -89, 14.5, '#ffd98a'); s.circle(0, -89, 11, '#fffbe0'); s.circle(-3.500, -93, 3.6, '#ffffff')
    s.glove(*Rr, size)
    with s.at(*Rr, k, ang): P('M-15 -5.500H4M-16 1.500H4M-14 8.500H3', stroke='#cbbdf0', sw=2.8)
    return L
def parade(cx, cy, size, gx, gy2, kc, rot=3):
    """The whole party, back to front. gx, gy2, kc: ground point and scale of the cub."""
    g = cy + .95 * size; s.path(sm([(gx - 80, gy2 + 2), (cx - .2 * size, g - 14), (cx + .62 * size, g - 8), (cx + .80 * size, g + 6), (cx + .1 * size, g + 22), (gx, gy2 + 14)], True), '#8f3f6c', opacity=.40)
    pack(cx, cy, size, rot); L = turned(cx, cy, size, rot)(-164, 60); cub(gx, gy2, kc, ((L[0] - gx) / kc, (L[1] - gy2) / kc)); hiker(cx, cy, size, rot)
    s.glove(*L, size)
    with s.at(*L, size / 200, 24): s.path('M-15 -6.500H2M-16.500 .5H3M-15 7.500H2', stroke='#cbbdf0', sw=2.8)

parade(556, 1622, 282, 196, 1900, .98); turtle(110, 1947, .95)

# ---------------------------------------------------------------- in front: a flowering dogwood branch and a luna moth
def dogwood(name, base, sh, vein, tip, edge=None):
    """An open dogwood flower about 106 wide: four notched petals round a green button."""
    with symbol(name):
        for a in (90, 270, 0, 180):
            with s.at(0, 0, 1.06 if a in (0, 180) else 1, a):
                s.path(BR, edge or sh); s.path('M0 0C-9 -9 -23 -21 -24.500 -36C-25 -45 -17 -51 -8 -50C-4 -49 -2 -47 0 -43C2 -47 4 -49 8 -50C17 -51 25 -45 24.500 -36C23 -21 9 -9 0 0Z', base)
                s.path('M4 -4C12 -14 14 -30 10 -49C18 -50 25 -45 24.500 -36C23 -21 11 -10 4 -4Z', sh, opacity=.7); s.path('M0 -14V-37M-6 -14Q-13 -25 -15 -39M6 -14Q13 -25 15 -39', stroke=vein, sw=2.4); s.path('M-6 -52Q-3 -48 0 -43Q3 -48 6 -52', stroke=tip, sw=5)
        s.circle(1, 2, 12, '#4f9a3c'); s.circle(0, 0, 11, '#8ccf45'); s.path('M-6 -4h.1M0 -7h.1M6 -3h.1M-7 3h.1M0 0h.1M6 4h.1M-2 7h.1', stroke='#f4f59a', sw=5)
dogwood('dw', '#ffffff', '#d5dbfa', '#bcc6f0', '#e0708f', '#c3c9f2'); dogwood('dp', '#ff9cc3', '#ff6fa6', '#ffe0ec', '#b52f70', '#e8558f')
def dleaf(name, c):
    with symbol(name):
        s.path('M0 0C-20 -14 -24 -44 -2 -74C22 -46 20 -14 0 0Z', c); s.path('M0 0C4 -20 2 -50 -2 -74C22 -46 20 -14 0 0Z', darken(c, .20)); s.path('M0 -3Q2 -36 -2 -66M1 -20Q-10 -28 -13 -44M1 -20Q12 -26 14 -42M1 -34Q-6 -42 -7 -56M1 -34Q8 -40 8 -54', stroke=lighten(c, .42), sw=2.6)
dleaf('la', '#7ed957'); dleaf('lb', '#3db868'); dleaf('lc', '#1d9468')
def branch(P_, W_):
    s.path(limb(P_, W_, 6), '#5b3355'); s.path(sm([(x - 1, y - w * .22) for (x, y), w in zip(P_, W_)]), stroke='#94597a', sw=max(3, W_[len(W_) // 2] * .24))
def luna(x, y, k, rot=0):
    """Luna moth, seen from above, head up."""
    A, Ad, B, Bd, M, V = '#d6f9a6', '#a9e08c', '#bdf09a', '#8fd08a', '#b23f80', '#f0ffd0'; P = s.path
    with s.at(x, y, k, rot):
        for f in (-1, 1):
            s.raw(f'<g transform="scale({f} 1)">'); a, b = (A, B) if f < 0 else (mix(A, Ad, .55), mix(B, Bd, .55))
            P(sm([(6, 6, 1), (44, 6), (70, 24), (70, 50), (62, 76), (66, 104), (80, 130), (96, 152), (92, 166), (74, 160), (54, 132), (44, 104), (30, 82), (10, 58)], True), Bd); P(sm([(6, 6, 1), (42, 8), (64, 26), (64, 50), (55, 76), (58, 104), (70, 130), (86, 152), (74, 152), (58, 128), (49, 102), (34, 78), (12, 54)], True), b)
            P(sm([(4, -20, 1), (40, -48), (88, -66), (124, -62), (134, -50), (116, -30), (104, -4), (86, 16), (50, 18), (8, 10)], True), Ad); P(sm([(6, -16, 1), (42, -42), (88, -58), (120, -54), (108, -34), (96, -8), (80, 10), (48, 12), (10, 6)], True), a)
            P(sm([(2, -22), (40, -50), (88, -67), (126, -62)]), stroke=M, sw=8); P(sm([(134, -50), (116, -30), (104, -4), (86, 16)]), stroke='#ff9cc3', sw=4)
            P('M14 -8L92 -44M14 -4L98 -18M14 0L84 6M12 14L56 34M12 22L46 60', stroke=V, sw=2.8); s.ellipse(66, -34, 11, 8, '#ffd447'); s.ellipse(66, -34, 7, 5, M); s.ellipse(64.5, -35, 3, 2.4, '#ffffff'); s.ellipse(40, 32, 9, 7, '#ffd447'); s.ellipse(40, 32, 5.5, 4.2, M)
            P(sm([(3, -34, 1), (14, -56), (30, -66), (34, -56), (20, -42)], True), '#e0a545'); P('M6 -38L28 -60', stroke='#fff0c0', sw=2.4)
            s.raw('</g>')
        P(sm([(0, -38), (12, -28), (13, -6), (10, 24), (0, 46), (-10, 24), (-13, -6), (-12, -28)], True), '#fffdf0'); P(sm([(0, -38), (12, -28), (13, -6), (10, 24), (0, 46), (4, 20), (5, -10)], True), '#e6dcc8'); P('M-9 6Q0 11 9 6M-8 18Q0 23 8 18M-6 30Q0 34 6 30', stroke='#d9c7a8', sw=3); s.circle(-5, -36, 3, NIGHT); s.circle(5, -36, 3, NIGHT)
luna(1027, 2046, .78, 8)
branch([(1500, 2096), (1460, 2030), (1392, 1992)], [17, 12, 7]); branch([(1370, 2120), (1310, 2168), (1240, 2190)], [14, 10, 7]); branch([(1240, 2098), (1230, 2050), (1212, 2018)], [12, 9, 6]); branch([(1640, 2108), (1684, 2020), (1670, 1930)], [22, 15, 8]); branch([(1780, 2150), (1640, 2108), (1500, 2096), (1370, 2120), (1240, 2098), (1150, 2132)], [42, 33, 26, 20, 14, 8])
for n_, x, y, k_, a in (('lb', 1650, 1940, 1.1, -64), ('lc', 1690, 1950, 1.0, 50), ('la', 1620, 1996, 1.2, 58), ('lb', 1540, 2010, 1.2, -58), ('lc', 1560, 2050, 1.3, -150), ('la', 1700, 2090, 1.2, 100), ('la', 1370, 1990, 1.1, -62), ('lb', 1424, 1980, 1.1, 38), ('lc', 1420, 2040, 1.2, -96), ('la', 1530, 2060, 1.2, 60), ('lb', 1300, 2076, 1.1, -70), ('lc', 1390, 2080, 1.2, 74), ('lb', 1244, 1994, 1.0, 30), ('lc', 1200, 2110, 1.2, -120), ('la', 1280, 2110, 1.1, 78), ('la', 1134, 2140, 1.0, -84), ('lb', 1170, 2160, 1.1, 160),
                    ('la', 1540, 2130, 1.3, -40), ('lb', 1640, 2150, 1.3, 110), ('lc', 1450, 2176, 1.3, -70), ('la', 1350, 2176, 1.2, 150), ('lb', 1560, 2196, 1.2, 60), ('lc', 1220, 2200, 1.1, -60), ('la', 1310, 2204, 1.0, 40), ('lb', 1700, 2204, 1.2, -30)): use(n_, x, y, k_, rot=a)
for n_, x, y, k_, a, z in (('dw', 1664, 1928, 1.0, 10, .9), ('dw', 1580, 1994, 1.16, -16, 1.04), ('dp', 1694, 2036, 1.08, 28, 1.0), ('dw', 1396, 1984, 1.02, 24, .84), ('dw', 1476, 2044, 1.2, -8, 1.1), ('dp', 1340, 2060, .98, 12, .88), ('dw', 1212, 2010, .92, -14, .78), ('dw', 1236, 2084, 1.12, 18, .98), ('dw', 1596, 2116, 1.26, 30, 1.2), ('dw', 1402, 2142, 1.2, -24, 1.1), ('dp', 1500, 2178, 1.14, 6, 1.04), ('dw', 1268, 2188, 1.08, -10, 1.0), ('dw', 1690, 2164, 1.24, -18, 1.18), ('dw', 1150, 2138, .94, 22, .82)): use(n_, x, y, k_, rot=a, ky=z)

s.save('/home/user/sky-book/art/open-virginia-tech.svg')
