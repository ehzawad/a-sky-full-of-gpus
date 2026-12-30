import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('wyoming')
s = Scene('open-wyoming', u.palette, w=1700, h=2200, title=f"{u.name} under its GPU sky".replace('\n', ' '),
          desc='Evening over Laramie: stars above, bones below. Wind-torn clouds race over the snowy mountains and the golden plains. On campus stand Old Main, a long sandstone hall with pointed gables, a dark museum shaped like a cone, and a copper Tyrannosaurus; a student tosses a spruce cone at its open mouth for luck. A climber works up a tower of pink granite with a wind-bent pine on top. A pronghorn listens to a meadowlark. In the red rock below them lies the skeleton of a big dinosaur. Chip, one hand on a field hat, brushes its teeth, a student cleans its foot, and a tiny horned lizard looks up.')

# ------------------------------------------------------------------ small drawing helpers
def n1(v): return ('%.1f' % v).rstrip('0').rstrip('.') or '0'
def P(*v): return ' '.join(n1(a) for a in v)
def pg(p): return 'M' + 'L'.join(P(x, y) for x, y in p) + 'Z'
def rc(x, y, w, h): return f'M{P(x, y)}h{n1(w)}v{n1(h)}h{n1(-w)}Z'
def ball(x, y, r, ry=None): ry = ry or r; return f'M{P(x-r, y)}a{P(r, ry)} 0 1 0 {n1(2*r)} 0a{P(r, ry)} 0 1 0 {n1(-2*r)} 0Z'
def sm(p, close=False, k=6):
    """smooth curve through points"""
    n = len(p); d = f'M{P(*p[0])}'
    for i in range(n if close else n - 1):
        a = p[(i - 1) % n] if close or i else p[i]; b = p[i]; c = p[(i + 1) % n]; e = p[(i + 2) % n] if close or i + 2 < n else c
        d += f'C{P(b[0]+(c[0]-a[0])/k, b[1]+(c[1]-a[1])/k, c[0]-(e[0]-b[0])/k, c[1]-(e[1]-b[1])/k, c[0], c[1])}'
    return d + ('Z' if close else '')
def spline(p, n):
    """n points along a smooth curve through p"""
    out = []; m = len(p) - 1
    for j in range(n):
        t = j / (n - 1) * m; i = min(int(t), m - 1); t -= i; a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, m)]
        out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in range(len(b))))
    return out
def taper(p, w, n=10):
    """a stroke whose width changes along the way: p = points, w = widths at those points; returns a closed path"""
    q = spline([(x, y, w[i]) for i, (x, y) in enumerate(p)], n); L, R = [], []
    for i, (x, y, z) in enumerate(q):
        a, b = q[max(i - 1, 0)], q[min(i + 1, n - 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1; z = max(z, 0) / 2
        L.append((x - dy / l * z, y + dx / l * z)); R.append((x + dy / l * z, y - dx / l * z))
    return sm(L) + 'L' + sm(R[::-1])[1:] + 'Z'
def ramp(keys, y):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if a <= y <= b: return mix(p, q, (y - a) / (b - a))
    return keys[-1][1] if y > keys[0][0] else keys[0][1]
def ugrad(x1, y1, x2, y2, *stops):
    """gradient in canvas units; stops = (offset, colour) or (offset, colour, opacity)"""
    i = s._id(); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{n1(x1)}" y1="{n1(y1)}" x2="{n1(x2)}" y2="{n1(y2)}">' + ''.join(f'<stop offset="{o[0]}" stop-color="{o[1]}"' + (f' stop-opacity="{o[2]}"' if len(o) > 2 else '') + '/>' for o in stops) + '</linearGradient>'); return f'url(#{i})'
def sym(svg): i = s._id('s'); s.defs.append(f'<g id="{i}">{svg}</g>'); return i
def use(i, x, y, k=1, rot=0, flip=False, ky=None): return f'<use href="#{i}" transform="translate({P(x, y)})' + (f' rotate({n1(rot)})' if rot else '') + f' scale({-k if flip else k:.3g} {(ky or k):.3g})"/>'
def pth(d, c, op=None): return f'<path d="{d}" fill="{c}"' + (f' opacity="{op}"' if op else '') + '/>'
def stk(d, c, w): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{n1(w)}" stroke-linecap="round" stroke-linejoin="round"/>'
class Pile:
    """collects many small shapes per colour, so that a wall of windows is a handful of paths"""
    def __init__(self): self.o = []; self.d = {}
    def add(self, col, d):
        if col not in self.d: self.o.append(col); self.d[col] = ''
        self.d[col] += d
    def flush(self):
        for c in self.o: s.path(self.d[c], c)
        self.__init__()

# ------------------------------------------------------------------ sky: turquoise evening over the plains
SKYK = [(0, '#06153f'), (240, '#09245f'), (560, '#0b3f86'), (860, '#10579d'), (960, '#1668ad'), (1050, '#2f8fc6'), (1130, '#7ccbd6'), (1200, '#ffe3ae'), (1275, '#ffc46c'), (1350, '#ff9a58'), (2200, '#ff9a58')]
# top edge of everything drawn below (clouds, pine, tower), measured from the drawing with room for the full width of a star
SKY = [(0, 1005), (260, 992), (276, 966), (348, 948), (470, 972), (480, 992), (740, 1005), (916, 978), (1044, 970), (1080, 996), (1340, 1005), (1482, 984), (1556, 962), (1602, 982), (1700, 988)]
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=[ramp(SKYK, y) for y in range(0, 2201, 50)])

# the wind of Laramie: high thin clouds, torn into streaks that fan out from the mountains (tone on tone, behind the stars)
def streaks(curve, L):
    """lens-shaped wisps along one curve: L = (from, to, width, sideways shift, opacity)"""
    o = ''; q = spline(curve, 81)
    for a, b, w, dy, op in L:
        i, j = round(a * 80), round(b * 80); m = [q[round(i + (j - i) * k / 5)] for k in range(6)]; o += pth(taper([(x, y + dy * (.6 + .4 * k / 5)) for k, (x, y) in enumerate(m)], [0, w * .55, w, w * .92, w * .5, 0], 14), '#62b8ea', op)
    return o
FAN = [((-120, 1165), (40, 830), (250, 420), (470, -60)), ((-120, 1175), (170, 850), (580, 370), (1080, -60)), ((-120, 1185), (330, 920), (900, 520), (1800, 170)), ((-120, 1192), (430, 980), (1040, 680), (1800, 420)), ((-120, 1198), (520, 1035), (1120, 830), (1800, 650)), ((-120, 1204), (620, 1085), (1220, 945), (1800, 850))]
WISP = [((.20, .62, 40, 0, .11), (.46, .86, 34, 70, .08), (.66, 1.0, 30, -40, .10)),
        ((.10, .44, 26, 10, .13), (.30, .72, 46, -34, .10), (.52, .98, 40, 46, .11), (.70, 1.0, 22, 120, .09)),
        ((.08, .40, 22, 0, .15), (.26, .66, 46, 34, .12), (.44, .90, 58, -52, .11), (.62, 1.0, 34, 40, .14), (.76, 1.0, 26, -130, .12)),
        ((.12, .46, 24, -8, .16), (.34, .78, 50, 22, .13), (.52, .96, 26, -46, .16), (.72, 1.0, 44, 54, .12)),
        ((.14, .50, 20, 6, .16), (.36, .74, 34, -24, .14), (.56, 1.0, 46, 26, .13), (.80, 1.0, 20, -42, .16)),
        ((.30, .64, 16, -4, .16), (.50, .92, 28, -30, .14), (.70, 1.0, 26, 14, .14))]
s.out.insert(1, ''.join(streaks(c, w) for c, w in zip(FAN, WISP)))

# ------------------------------------------------------------------ fast clouds over the mountains
def cloud(x, y, k, top, front, wisps=(), cols=('#fff6de', '#ffd6a0', '#ff9d7c', '#dd6c8c')):
    """a flat-bottomed plains cloud blown to the right. top = outline points from the left tip to the right tip, front = (x, y, r) of the round heads in front"""
    a, b, c, e = cols; d = f'M{P(*top[0])}'; back = []
    for (x0, y0), (x1, y1) in zip(top, top[1:]):
        l = math.hypot(x1 - x0, y1 - y0); r = l * .56; h = math.sqrt(r * r - l * l / 4); back.append(((x0 + x1) / 2 - (y1 - y0) / l * h, (y0 + y1) / 2 + (x1 - x0) / l * h, r)); d += f'A{P(r, r)} 0 0 1 {P(x1, y1)}'
    x0, x1 = top[0][0], top[-1][0]; hi = min(v[1] - v[2] for v in back); d += f'C{P(x1-60, 13, x1-(x1-x0)*.40, 9, x0+(x1-x0)*.45, 12)}S{P(x0+40, 9, x0, top[0][1])}Z'
    body = [(hi, mix(a, b, .35)), (hi * .56, b), (hi * .18, c), (14, e)]; back.sort(key=lambda v: -v[1] + v[2] * .2)
    with s.at(x, y, k):
        for p, w in wisps: s.path(taper(p, w, 9), mix(b, c, .25))
        s.path(d, ugrad(0, hi, 0, 14, (0, body[0][1]), (.44, b), (.82, c), (1, e))); cp = s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">')
        for cx, cy, r in back + list(front):
            lo = cy + r * .86; s.circle(cx, cy, r, ugrad(cx - r * .25, cy - r, cx + r * .1, lo, (0, mix(a, ramp(body, cy - r), .12)), (.45, mix(a, ramp(body, cy), .70)), (1, ramp(body, lo))))
            q = lambda g, z=1: P(cx + math.cos(math.radians(g)) * r * z, cy + math.sin(math.radians(g)) * r * z); s.path(f'M{q(196)}A{P(r, r)} 0 0 1 {q(292)}A{P(r*1.16, r*1.16)} 0 0 0 {q(196)}Z', '#fffcf0')
        s.raw('</g>')
cloud(60, 1168, 1.0, [(-40, 0), (18, -30), (92, -56), (140, -106), (214, -168), (318, -196), (408, -164), (452, -104), (520, -78), (556, -34), (640, 0)],
      [(312, -40, 86), (196, 4, 70), (430, 0, 68), (92, 22, 48), (536, 22, 46), (316, 30, 62)], [([(-190, 6), (-90, 0), (30, 4)], [0, 9, 14]), ([(560, 4), (690, 6), (800, -6)], [14, 8, 0]), ([(-130, 26), (40, 22), (210, 26)], [0, 9, 0])])
cloud(790, 1122, 1.0, [(-50, 0), (6, -24), (62, -50), (112, -98), (198, -132), (280, -110), (326, -62), (384, -48), (420, -18), (490, 0)],
      [(196, -20, 64), (112, 10, 46), (296, 8, 50), (28, 20, 34), (386, 18, 34), (204, 26, 40)], [([(-170, 4), (-80, 0), (20, 4)], [0, 7, 12]), ([(430, 4), (540, 4), (650, -8)], [12, 7, 0]), ([(130, 26), (280, 22), (420, 27)], [0, 8, 0])])

# ------------------------------------------------------------------ the Snowy Range: rock ribs, long snowfields
def peak(x, y, wl, wr, B, seed, haze=0):
    """one summit: lit left face, shaded right face, snow that runs down into the gullies"""
    r = random.Random(seed); H = B - y; m = lambda c: mix(c, '#ffd9a8', haze); j = lambda v: r.uniform(-v, v)
    LR, DR, LS, DS, FS, RK = m('#8f92df'), m('#4f56a6'), m('#fff8ec'), m('#b3bff1'), m('#dcd9f8'), m('#6a70c4')
    left = [(x, y)] + [(x - wl * t + j(wl * .02), y + H * f) for t, f in ((.16, .13), (.26, .18), (.42, .37), (.52, .42), (.68, .62), (.78, .68), (1, 1))]
    right = [(x, y)] + [(x + wr * t + j(wr * .02), y + H * f) for t, f in ((.13, .14), (.24, .17), (.40, .38), (.50, .42), (.70, .65), (.80, .69), (1, 1))]
    rib = [(x, y), (x - wr * .03, y + H * .14), (x + wr * .09, y + H * .30), (x + wr * .03, y + H * .47), (x + wr * .16, y + H * .66), (x + wr * .10, y + H * .82), (x + wr * .20, B)]
    s.path(pg(left + rib[::-1][:-1]), LR); s.path(pg(right + rib[::-1][:-1]), DR)
    def field(edge, col, cut, n, lo):
        e = edge[:cut + 1]; (xa, yb) = e[-1]; q = [p for p in rib if p[1] < yb + H * .05]; xb = q[-1][0]; z = []; w = [r.uniform(.6, 1.7) for _ in range(n * 2)]; T = sum(w); c = 0
        for i in range(n * 2 - 1): c += w[i]; t_ = c / T; z.append((xa + (xb - xa) * t_, yb + (H * r.uniform(*lo) if i % 2 == 0 else -H * r.uniform(-.02, .13))))
        s.path(pg(e + z + q[::-1][:-1]), col)
    field(right, DS, 4, 3, (.10, .26)); field(left, LS, 5, 4, (.10, .30))
    d = ''                                             # long folds in the snow, running downhill
    for i in range(4):
        t_ = .05 + .13 * i + r.uniform(0, .08); a, b = x - wl * t_, y + H * (t_ * .92 + r.uniform(.08, .16)); l = H * r.uniform(.16, .34); w = wl * r.uniform(.05, .09); d += pg([(a, b), (a + w * .5, b + l * .45), (a - w * .2, b + l), (a - w * .7, b + l * .72), (a - w * .5, b + l * .36)])
    s.path(d, FS); d = ''
    for i in range(3): t_ = .12 + .15 * i + r.uniform(0, .07); a, b = x - wl * t_, y + H * (t_ * .95 + r.uniform(.12, .24)); l = H * r.uniform(.05, .10); w = wl * r.uniform(.03, .06); d += pg([(a, b), (a + w * .9, b + l * .7), (a + w * .2, b + l), (a - w * .8, b + l * .85)])
    s.path(d, RK); d = ''
    for i in range(2): t_ = .13 + .17 * i + r.uniform(0, .08); a, b = x + wr * t_, y + H * (t_ * .95 + r.uniform(.10, .20)); l = H * r.uniform(.06, .11); w = wr * r.uniform(.03, .05); d += pg([(a, b), (a + w, b + l * .8), (a - w * .2, b + l), (a - w * .8, b + l * .6)])
    s.path(d, DR)
r = random.Random(12); crest = [(-20, 1262), (90, 1238), (200, 1226), (330, 1236), (430, 1248), (560, 1232), (660, 1240), (800, 1222), (930, 1240), (1060, 1246), (1180, 1238), (1300, 1262), (1430, 1306), (1470, 1352)]
s.path(pg(crest + [(-20, 1352)]), '#f2ecf8')
for i in range(23):                                 # its rock ribs, lit from the left
    x = -10 + i * 55 + r.uniform(-14, 14); y = 1262 + r.uniform(-6, 22); h = 1352 - y; w = r.uniform(26, 44); s.path(pg([(x, y), (x + w, y + h * .5), (x + w * 1.5, 1352), (x + w * .3, 1352), (x + w * .16, y + h * .5)]), '#7c83cf')
for a in ((-10, 1214, 200, 200, 1352, 5), (258, 1140, 230, 240, 1352, 6), (780, 1158, 250, 250, 1352, 7), (1180, 1194, 210, 230, 1352, 8), (470, 1198, 170, 180, 1352, 9), (985, 1230, 150, 150, 1352, 10)): peak(*a)

# ------------------------------------------------------------------ dark timber on the foothills, with a small white observatory dome
def timber(top, col, seed, z=(13, 24), y1=1420):
    r = random.Random(seed); q = spline(top, 220); x = q[0][0]; d = f'M{P(x, y1)}'
    i = 0
    while i < len(q) - 1:
        a, b = q[i]; h = r.uniform(*z); w = h * .62; d += f'L{P(a, b)}L{P(a+w*.5, b-h)}L{P(a+w, b)}'
        while i < len(q) - 1 and q[i][0] < a + w: i += 1
    s.path(d + f'V{y1}Z', col)
timber([(-20, 1322), (160, 1306), (330, 1330), (520, 1318), (700, 1332), (900, 1322), (1060, 1300), (1200, 1284), (1330, 1300), (1480, 1318), (1720, 1310)], '#3a6fa6', 1, (14, 26))
def dome(x, y, k):
    with s.at(x, y, k):
        s.rect(-17, -30, 34, 18, '#fff3dc'); s.rect(5, -30, 12, 18, '#d3b6cd'); s.path('M-19 -29A19 21 0 0 1 19 -29Z', '#ffffff'); s.path('M3 -50C12 -48 19 -40 19 -29H9C9 -38 7 -45 3 -50Z', '#d3b6cd'); s.path('M-5 -50Q0 -52 4 -50L3 -29H-4Z', '#5257a8')
timber([(-20, 1346), (120, 1338), (300, 1352), (560, 1342), (820, 1354), (1040, 1340), (1200, 1318), (1340, 1330), (1480, 1346), (1720, 1336)], '#1f5a80', 2, (16, 28))
dome(1106, 1338, 1.2)
timber([(1040, 1350), (1076, 1334), (1106, 1329), (1136, 1332), (1176, 1344)], '#1f5a80', 7, (9, 14), 1372)      # a few trees in front hide the foot of the dome

# ------------------------------------------------------------------ the plains, in bands of gold
def band(pts, col, y1=1760): s.path(sm(pts) + f'V{y1}H{n1(pts[0][0])}Z', col)
band([(-10, 1372), (300, 1366), (700, 1376), (1100, 1364), (1480, 1372), (1720, 1370)], ugrad(0, 1366, 0, 1470, (0, '#ffe48c'), (1, '#ffc84a')))
band([(-10, 1420), (260, 1428), (640, 1412), (1040, 1426), (1420, 1414), (1720, 1420)], '#ffbe45')
band([(-10, 1476), (320, 1464), (760, 1482), (1180, 1466), (1720, 1480)], '#fba63f')

# ------------------------------------------------------------------ blue spruces, the trees of the campus
def spruce(seed, h=300, w=130, tiers=8):
    """a blue spruce, foot at 0,0; drooping tiers, lit from the left"""
    r = random.Random(seed); o = pth(pg([(-5, 3), (-4, -h * .2), (4, -h * .2), (6, 3)]), '#5b2f4d')
    for i in range(tiers):
        t = i / (tiers - 1); yb = -h * (.045 + .82 * t ** .92); yt = -h * min(1, .30 + .80 * t ** .95) if i < tiers - 1 else -h; hw = w / 2 * (1 - t * .86) * r.uniform(.94, 1.06); n = max(3, int(7 - 4 * t)); lo = []
        for j in range(2 * n + 1):
            q = j / (2 * n); x = -hw + 2 * hw * q; d = math.sin(q * math.pi) * h * .018; lo.append((x, yb + d + (h * .030 * (1 - t * .5) if j % 2 == 0 else -h * .016) + r.uniform(-2, 2)))
        L = f'M{P(0, yt)}C{P(-hw*.16, yt+(yb-yt)*.5, -hw*.62, yb-h*.045, *lo[0])}' + ''.join(f'L{P(*p)}' for p in lo[1:]) + f'C{P(hw*.62, yb-h*.045, hw*.16, yt+(yb-yt)*.5, 0, yt)}Z'
        m = next(k for k, p in enumerate(lo) if p[0] >= hw * .02)
        R = f'M{P(0, yt)}L{P(*lo[m])}' + ''.join(f'L{P(*p)}' for p in lo[m + 1:]) + f'C{P(hw*.62, yb-h*.045, hw*.16, yt+(yb-yt)*.5, 0, yt)}Z'
        a, b = mix('#2f9a94', '#43b3a4', t), mix('#1a6673', '#237a80', t); o += pth(L, a) + pth(R, b)
        o += stk(''.join(f'M{P(-hw*g, yb-h*.040+abs(g)*h*.032)}l{P(-hw*.13, h*.022)}' for g in (.22, .40, .58, .76, .90)), '#7fd8c2', h * .0085) + stk(''.join(f'M{P(hw*g, yb-h*.036+abs(g)*h*.030)}l{P(hw*.12, h*.022)}' for g in (.28, .48, .70)), '#3fa09c', h * .0085)
    return o
SP = [sym(spruce(1)), sym(spruce(2, 300, 118, 9)), sym(spruce(5, 300, 146, 8))]
def grove(L):
    s.path(''.join(ball(x + 12 * k, y + 1, 64 * k, 9 * k) for i, x, y, k in L), '#1f6f6a', opacity=.45)
    for i, x, y, k in L: s.raw(use(SP[i], x, y, k))

# ------------------------------------------------------------------ lawns of the campus
band([(-10, 1540), (240, 1528), (520, 1534), (900, 1524), (1240, 1532), (1720, 1526)], '#ffd15a')
band([(-10, 1566), (180, 1556), (420, 1552), (760, 1546), (1100, 1550), (1400, 1546), (1720, 1556)], ugrad(0, 1548, 0, 1690, (0, '#2fa37c'), (1, '#5fca7c')))

# ------------------------------------------------------------------ the Centennial Complex: a dark cone like a little mountain
def cone(x, y, k):
    M, L, D, LN = '#44507f', '#6374ad', '#2c3361', '#8291c9'; TAN, TAN2, TAN3 = '#eab08a', '#c17a72', '#7d4660'
    lf = lambda t: -262 + 212 * t ** 1.32; rt = lambda t: 268 - 208 * t ** .90          # outline, t = 0 at the foot, 1 at the rim
    Y = lambda t: -34 - 200 * t; T = [i / 14 for i in range(15)]
    Lp = [(lf(t), Y(t)) for t in T]; Rp = [(rt(t), Y(t)) for t in T]
    with s.at(x, y, k):
        s.ellipse(16, 0, 268, 15, '#1f6f6a', opacity=.5)
        d = pg(Lp + Rp[::-1]); s.path(d, M); cp = s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">')
        s.path(pg([(-300, 0), (-300, -240), (-26, -240), (-112, 0)]), L); s.path(pg([(26, -240), (70, -240), (260, 0), (120, 0)]), D)
        s.path(''.join(f'M{P(lf(t), Y(t))}Q{P((lf(t)+rt(t))/2, Y(t)+17-6*t, rt(t), Y(t))}' for t in [i / 13 for i in range(1, 13)]), stroke=LN, sw=2.6, opacity=.42)
        s.path(''.join(f'M{P(a, Y(t))}L{P(a-3, Y(t)+16)}' for t in [i / 13 for i in range(1, 13)] for a in [lf(t) + (rt(t) - lf(t)) * (g + (.045 if int(t * 13.2) % 2 else 0)) for g in (.10, .22, .34, .46, .58, .70, .82, .94)]), stroke=LN, sw=2.2, opacity=.30)
        s.raw('</g>')
        s.path(pg([(-46, -230), (-40, -258), (18, -262), (62, -230)]), TAN); s.path(pg([(18, -262), (62, -232), (6, -232)]), TAN2); s.path(pg([(-44, -262), (22, -268), (72, -230), (62, -230), (18, -260), (-42, -255)]), D); s.rect(-30, -292, 7, 32, D)
        for a, b, w in ((-84, -184, 30), (-26, -188, 30), (-140, -132, 24), (-64, -116, 18), (62, -150, 22)):       # small windows cut into the slope
            s.path(pg([(a, b), (a + w, b), (a + w * 1.18, b + 15), (a - w * .3, b + 15)]), TAN2); s.path(pg([(a + w * .16, b + 3), (a + w * .84, b + 3), (a + w * .98, b + 15), (a, b + 15)]), '#ffe28a')
        s.path(pg([(-96, -30), (8, -112), (50, -30)]), D); s.path(pg([(-80, -30), (4, -97), (4, -30)]), TAN); s.path(pg([(4, -97), (38, -30), (4, -30)]), TAN3)
        s.path(pg([(-330, 2), (-330, -40), (44, -40), (44, 2)]), '#f3dcc7'); s.path(pg([(-330, -40), (44, -40), (44, -33), (-330, -33)]), '#fff3e2'); s.path('M-256 -33V2M-182 -33V2M-108 -33V2M-34 -33V2', stroke='#d9b6b2', sw=3)
        s.path(pg([(34, 2), (34, -4), (170, -64), (170, 2)]), '#dcb9b4'); s.path(pg([(34, -4), (170, -64), (170, -56), (34, 3)]), '#fff3e2'); s.path(pg([(170, 2), (170, -58), (256, -46), (256, 2)]), TAN2); s.path(pg([(170, -58), (256, -46), (256, -40), (170, -51)]), TAN); s.rect(204, -30, 32, 32, '#ffe28a'); s.path('M220 -30V2', stroke=TAN3, sw=3)
grove([(1, 30, 1578, .62), (0, 78, 1572, .50), (2, 470, 1574, .70), (1, 530, 1570, .56)])
cone(236, 1590, .96)

# ------------------------------------------------------------------ Old Main, the first building of the university (1887): long, tan, gabled
def old_main(cx, y, k):
    W1, W2, W3, TR, WH, WS = '#f8d6a0', '#eebd84', '#cf9670', '#ffe9c2', '#fff8ea', '#d8aeb0'
    R1, R2, R3 = '#d4735c', '#b5534f', '#823848'; FR, LIT, LIT2, DK = '#a5503f', '#ffe27a', '#ffc64d', '#4d2c62'
    r = random.Random(8); B = Pile()
    def win(x, yb, w, h, lit, arch=False):
        f = 3; top = lambda a, b, ww, hh: f'M{P(a, b)}V{P(b-hh+ww/2)}A{P(ww/2, ww/2)} 0 0 1 {P(a+ww, b-hh+ww/2)}V{P(b)}Z' if arch else rc(a, b - hh, ww, hh)
        B.add(FR, top(x - w / 2 - f, yb + f, w + 2 * f, h + 2 * f)); B.add({1: LIT, 2: LIT2, 0: DK}[lit], top(x - w / 2, yb, w, h)); B.add(FR, rc(x - w / 2, yb - h * .62, w, 2.6))
    def stones(x0, x1, y0, y1, n, cols):
        for _ in range(n): a = r.uniform(x0, x1 - 16); w = r.uniform(9, 19); s_ = rc(a, y0 + round(r.uniform(0, (y1 - y0) / 9)) * 9, min(w, x1 - a), 6); B.add(r.choice(cols), s_)
    def cornice(x0, x1, yy):
        B.add(WS, rc(x0, yy + 9, x1 - x0, 5)); B.add(WH, rc(x0 - 3, yy, x1 - x0 + 6, 9)); B.add(WS, ''.join(rc(x0 + 4 + i * 9, yy + 9, 4, 10) for i in range(int((x1 - x0 - 6) / 9))))
    def gable(xm, hw, y0, yt, fill, edge=8):
        B.flush(); s.path(pg([(xm - hw - 4, y0 + 2), (xm, yt - 10), (xm + hw + 4, y0 + 2)]), fill); s.path(pg([(xm - hw - 5, y0 + 3), (xm, yt - 9), (xm + hw + 5, y0 + 3), (xm + hw + 5, y0 - 6 + 0), (xm, yt - 18), (xm - hw - 5, y0 - 6)]), WH); s.path(pg([(xm, yt - 9), (xm + hw + 5, y0 + 3), (xm + hw + 5, y0 - 6), (xm, yt - 18)]), WS)
    def finial(x, yy, z=1): s.path(pg([(x - 6 * z, yy), (x - 5 * z, yy - 12 * z), (x - 7 * z, yy - 13 * z), (x - 7 * z, yy - 17 * z), (x - 4 * z, yy - 18 * z), (x, yy - 30 * z), (x + 4 * z, yy - 18 * z), (x + 7 * z, yy - 17 * z), (x + 7 * z, yy - 13 * z), (x + 5 * z, yy - 12 * z), (x + 6 * z, yy)]), WH); s.path(pg([(x, yy - 30 * z), (x + 4 * z, yy - 18 * z), (x + 7 * z, yy - 17 * z), (x + 7 * z, yy - 13 * z), (x + 5 * z, yy - 12 * z), (x + 6 * z, yy), (x, yy)]), WS)
    with s.at(cx, y, k):
        s.ellipse(14, 1, 392, 17, '#1f6f6a', opacity=.5)
        # roofs behind everything
        s.path(pg([(-356, -204), (-330, -250), (-236, -250), (-220, -204)]) + pg([(220, -204), (236, -250), (330, -250), (356, -204)]), R2); s.path(pg([(300, -250), (330, -250), (356, -204), (318, -204)]), R3)
        s.path(pg([(-226, -200), (-206, -236), (206, -236), (226, -200)]), R2); s.path(pg([(-226, -200), (-206, -236), (206, -236), (208, -231), (-208, -231)]), R1)
        for sg in (-1, 1):
            a, b = sorted((sg * 54, sg * 144)); m = (a + b) / 2; s.path(pg([(a - 5, -210), (m - 20, -262), (m + 20, -262), (b + 5, -210)]), R1); s.path(pg([(m + 8, -262), (m + 20, -262), (b + 5, -210), (b - 22, -210)]), R3); s.path(rc(m - 22, -266, 44, 6), WH)
        # walls, from the back to the front
        B.add(W2, rc(-352, -200, 704, 200)); B.flush()
        for sg in (-1, 1):
            X = lambda v: sg * v
            for a, b, c in ((322, 356, W1 if sg < 0 else W2), (142, 222, W2 if sg < 0 else mix(W2, W3, .35))): B.add(c, rc(min(X(a), X(b)), -200, b - a, 200))
            stones(min(X(142), X(222)), max(X(142), X(222)), -188, -8, 26, (mix(W2, W3, .45), mix(W2, W1, .7))); B.add(TR, rc(min(X(322), X(356)), -127, 34, 6) + rc(min(X(322), X(356)), -64, 34, 6) + rc(min(X(142), X(222)), -64, 80, 6))
            cornice(min(X(142), X(222)), max(X(142), X(222)), -210); cornice(min(X(322), X(358)), max(X(322), X(358)), -210)
            for yb, h in ((-134, 48), (-72, 44), (-14, 38)): win(X(340), yb, 12, h, r.choice((1, 1, 2, 0)))
            for v, yb in ((160, -118), (184, -96), (206, -118)): win(X(v), yb, 13, 44, (1, 2, 1)[int(v / 24) % 3], True)
            B.flush(); s.path(f'M{P(X(184)-15, 0)}V-52A15 15 0 0 1 {P(X(184)+15, -52)}V0Z', TR); s.path(f'M{P(X(184)-10, 0)}V-50A10 10 0 0 1 {P(X(184)+10, -50)}V0Z', W3)
            # little dormer with its own white finial
            finial(X(182), -258, .72); s.path(rc(X(182) - 17, -240, 34, 32), W1); gable(X(182), 19, -238, -252, W1); s.path(rc(X(182) - 10, -232, 8, 18) + rc(X(182) + 2, -232, 8, 18), LIT)
            # bay with the hip roof
            q = min(X(56), X(144)); B.add(W1 if sg < 0 else mix(W1, W2, .5), rc(q, -206, 88, 206)); stones(q, q + 88, -188, -8, 26, (W2, TR)); B.add(TR, rc(q, -196, 9, 196) + rc(q + 79, -196, 9, 196) + rc(q, -127, 88, 6) + rc(q, -64, 88, 6)); cornice(q, q + 88, -216)
            for v in (89, 111): win(X(v), -136, 14, 52, 1 if v == 89 else 2, True); win(X(v), -74, 14, 42, 0 if (v + sg) % 3 == 0 else 1); win(X(v), -14, 14, 38, 2 if v > 100 else 1)
            # end pavilion with the tall gable
            q = min(X(222), X(322)); B.add(W1 if sg < 0 else mix(W1, W2, .35), rc(q - 2, -206, 104, 206)); stones(q, q + 100, -178, -8, 34, (W2, TR)); B.add(TR, rc(q - 2, -127, 104, 6) + rc(q - 2, -64, 104, 6)); B.flush(); xm = X(272)
            s.path(f'M{xm-40} -178V-184A40 32 0 0 1 {xm+40} -184V-178Z', TR); s.path(f'M{xm-32} -180A32 25 0 0 1 {xm+32} -180Z', W2); s.path(''.join(ball(xm + i * 9 + (4.5 if j % 2 else 0), -184 - j * 7, 1.9) for j in range(3) for i in range(-3 + j, 4 - j)), W3)
            for v in (-26, 0, 26):
                win(xm + v, -128, 17, 46, 1 if v < 20 else 2); win(xm + v, -70, 17, 44, (2 if v == 0 else 1) if v + sg * 26 else 0); win(xm + v, -14, 17, 38, 0 if v == sg * 26 else 1)
            gable(xm, 56, -206, -276, W1 if sg < 0 else mix(W1, W2, .35)); s.path(rc(xm - 11, -250, 8, 20) + rc(xm + 3, -250, 8, 20), DK); finial(xm, -290, 1.05); finial(xm - 58, -208, .6); finial(xm + 58, -208, .6)
        B.flush()
        # the middle: tall window between two pilasters, the arch, a gable where the tower once stood
        s.path(rc(-60, -206, 120, 206), TR); s.path(rc(28, -206, 32, 206), W2); s.path(rc(-44, -198, 88, 92), W2)
        for x0, w0, c in ((-38, 20, LIT), (-14, 28, '#fff0a8'), (18, 20, LIT2)): s.path(rc(x0 - 3, -197, w0 + 6, 88), FR); s.path(rc(x0, -194, w0, 26) + rc(x0, -164, w0, 52), c); s.path(rc(x0 + w0 / 2 - 1.2, -194, 2.4, 82), FR)
        for x0 in (-60, 44): s.path(rc(x0, -190, 16, 190), WH if x0 < 0 else TR); s.path(rc(x0 + 11, -190, 5, 190), WS); s.path(pg([(x0 - 4, -206), (x0 + 20, -206), (x0 + 16, -190), (x0, -190)]), WH)
        s.path(rc(-60, -104, 120, 12), WH); s.path(rc(-60, -92, 120, 4), WS); s.path(ball(-28, -98, 4) + ball(28, -98, 4), W3)
        s.path('M-34 0V-46A34 34 0 0 1 34 -46V0Z', WH); s.path('M-26 0V-46A26 26 0 0 1 26 -46V0Z', FR); s.path('M-21 -40V-46A21 21 0 0 1 21 -46V-40Z', LIT); s.path('M0 -67V-40M-15 -61L-6 -42M15 -61L6 -42', stroke=FR, sw=2.6); s.path(rc(-20, -35, 18, 35) + rc(2, -35, 18, 35), LIT2)
        gable(0, 70, -206, -268, TR); s.path(pg([(0, -268), (70, -206), (14, -206)]), mix(TR, W2, .6))
        s.path(rc(-356, -8, 296, 9) + rc(60, -8, 296, 9), TR); s.path(rc(-74, -12, 30, 12) + rc(44, -12, 30, 12), WH); s.path(rc(-52, -5, 104, 5) + rc(-60, 0, 120, 6) + rc(-68, 6, 136, 6), WH); s.path(rc(-52, -1, 104, 2) + rc(-60, 5, 120, 2) + rc(-68, 11, 136, 3), WS)
grove([(2, 1140, 1572, .92), (0, 1196, 1580, .80), (1, 1262, 1574, 1.02), (2, 1330, 1582, .90), (0, 1400, 1580, 1.0), (1, 392, 1602, .66)])
old_main(772, 1604, .94)

# ------------------------------------------------------------------ the copper Tyrannosaurus that greets visitors of the Geological Museum
def rex(x, y, k):
    C, L, D, DD = '#d2703c', '#f5a765', '#95433a', '#5e2838'
    with s.at(x, y, k):
        s.ellipse(56, 3, 236, 15, '#1f6f6a', opacity=.55)
        s.path(pg([(-92, 8), (-80, -7), (108, -7), (124, 8)]), '#f3dcc7'); s.path(pg([(-92, 8), (124, 8), (124, 15), (-92, 15)]), '#c99f9f')
        # far leg and far arm
        s.path('M34 -112C70 -104 96 -84 92 -62C88 -46 74 -38 72 -24C74 -16 86 -12 90 -7H28C24 -14 32 -20 42 -22C48 -34 40 -44 26 -56Z', D); s.path('M34 -7l-9 -6M48 -7l-7 -7', stroke=DD, sw=3)
        s.path('M-46 -150Q-62 -134 -84 -140', stroke=D, sw=9); s.path('M-82 -143l-12 -4M-82 -139l-12 4', stroke=D, sw=4)
        body = 'M-108 -240C-104 -250 -92 -252 -78 -257C-68 -266 -48 -268 -34 -259C-20 -252 -10 -244 -3 -230C8 -210 22 -194 36 -174C56 -144 78 -116 98 -86C116 -58 150 -38 190 -23C222 -12 254 -6 282 -5L283 1C240 5 190 4 150 -4C122 -10 100 -20 86 -34C64 -46 30 -50 6 -62C-20 -76 -38 -98 -46 -124C-51 -144 -48 -162 -40 -180C-38 -190 -42 -198 -52 -203C-54 -212 -62 -219 -78 -221C-92 -222 -104 -226 -108 -240Z'
        s.path('M-98 -227C-84 -226 -62 -224 -50 -216L-46 -200C-62 -201 -84 -203 -98 -211C-102 -214 -103 -222 -98 -227Z', D)
        s.path('M-100 -229L-50 -226L-52 -211L-97 -216Z', '#3b1530')
        s.path(''.join(f'M{x_} {y0}l3 8l4 -8Z' for x_, y0 in ((-101, -230), (-93, -229), (-85, -228), (-77, -227), (-69, -226))) + ''.join(f'M{x_} {y0}l3 -7l4 7Z' for x_, y0 in ((-94, -213), (-85, -212), (-76, -211), (-67, -210))), '#fff3dc')
        s.path(body, C); cp = s.clip(f'<path d="{body}"/>'); s.raw(f'<g clip-path="{cp}">')
        s.path('M-108 -236C-88 -238 -62 -232 -46 -222C-30 -212 -16 -190 4 -160C28 -122 58 -84 98 -54C140 -26 210 -10 290 -4L290 20H-60L-120 -120Z', D)
        s.path('M-60 -262C-36 -262 -20 -250 -8 -230C8 -204 28 -182 44 -156C66 -122 88 -92 108 -68C132 -44 180 -26 224 -14', stroke=L, sw=11)
        s.path('M-30 -262C-34 -244 -34 -226 -44 -204M4 -222C-4 -200 -22 -184 -44 -176M30 -186C16 -160 -14 -142 -50 -138M56 -148C40 -118 12 -98 -26 -90M80 -114C70 -90 52 -70 24 -56M104 -80C102 -62 94 -44 84 -34M134 -52C134 -38 130 -20 124 -10M168 -34C168 -24 166 -12 162 -2M204 -20C204 -14 203 -4 201 4', stroke=DD, sw=2.8, opacity=.75)
        s.raw('</g>')
        s.path(''.join(ball(a, b, 2.1) for a, b in ((-22, -238), (-10, -212), (4, -196), (22, -176), (34, -160), (50, -136), (64, -118), (80, -98), (96, -78), (118, -60), (146, -42))), DD, opacity=.6)
        # near leg
        s.path('M-22 -118C-8 -142 38 -146 60 -118C76 -94 68 -66 46 -50C30 -40 20 -34 18 -22C20 -14 30 -10 34 -7H-34C-38 -12 -32 -18 -22 -20C-12 -22 -8 -28 -10 -36C-16 -50 -32 -60 -34 -80C-34 -96 -30 -108 -22 -118Z', C)
        s.path('M34 -138C58 -134 74 -108 66 -80C60 -62 44 -52 32 -42C22 -36 18 -30 18 -22C20 -14 30 -10 34 -7H8C2 -20 4 -34 16 -46C36 -62 48 -92 34 -138Z', D); s.path('M-16 -112C-6 -128 14 -134 32 -130', stroke=L, sw=8); s.path('M-26 -76C-10 -84 14 -84 34 -74M-10 -38C0 -42 10 -42 20 -36', stroke=DD, sw=2.8, opacity=.75)
        s.path('M-30 -7l-9 -6M-16 -7l-7 -7', stroke=DD, sw=3)
        # near arm, eye, nostril
        s.path('M-26 -164Q-46 -128 -74 -145', stroke=C, sw=14); s.path('M-30 -166Q-50 -137 -71 -149', stroke=L, sw=4.6); s.path('M-73 -147l-13 -5M-73 -143l-13 4', stroke=C, sw=4.6)
        s.path('M-62 -253C-56 -260 -46 -260 -40 -253Z', DD); s.circle(-52, -247, 5.6, '#ffe28a'); s.circle(-53, -247, 2.6, '#3b1530'); s.ellipse(-99, -241, 3.4, 2.2, DD)
        s.path('M-102 -231C-88 -227 -66 -227 -50 -222', stroke=DD, sw=2.6)
rex(1244, 1644, .97)

# ------------------------------------------------------------------ Vedauwoo: pillows of pink granite, stacked like a giant's toys
def slab(p, r=34, bulge=6):
    """closed outline of a weathered block: polygon p with worn corners (r) and slightly swollen sides"""
    n = len(p); o = []
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = p[i - 1], p[i], p[(i + 1) % n]; la, lc = math.hypot(ax - bx, ay - by), math.hypot(cx - bx, cy - by); e, f = min(r, la * .40) / la, min(r, lc * .40) / lc
        A, C = (bx + (ax - bx) * e, by + (ay - by) * e), (bx + (cx - bx) * f, by + (cy - by) * f); o += [A, ((A[0] + 1.6 * bx + C[0]) / 3.6, (A[1] + 1.6 * by + C[1]) / 3.6), C]
        if lc > 3 * r: o.append(((bx + cx) / 2 + (cy - by) / lc * bulge, (by + cy) / 2 - (cx - bx) / lc * bulge))
    return sm(o, True)
GL, GM, GD, GDD = '#ffd0b0', '#f2a08a', '#c0697c', '#70375f'                # sunlit granite, its face, its shade, the gaps
def rock(p, seed, r=34, li=(.62, .86), sh=(.22, .30), cracks=(), lichen=(), tone=0, cols=None):
    """a block of granite. li: how far the light reaches down the left side and along the top; sh: where the shade starts on the right side and along the foot"""
    q = random.Random(seed); xs, ys = [v[0] for v in p], [v[1] for v in p]; x0, y0 = min(xs), min(ys); w, h = max(xs) - x0, max(ys) - y0; L, M, D, DD = [mix(c, '#8a5a92', tone) for c in (cols or (GL, GM, GD, GDD))]
    d = slab(p, r); s.path(d, M); cp = s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); X, Y = lambda v: x0 + w * v, lambda v: y0 + h * v
    j = lambda v: q.uniform(-v, v)
    s.path(f'M{P(X(-.1), Y(-.1))}V{n1(Y(li[0]))}C{P(X(.16), Y(li[0]+.02+j(.03)), X(.30), Y(li[0]*.80), X(.44+j(.04)), Y(li[0]*.66))}S{P(X(li[1]*.92), Y(li[0]*.42), X(li[1]), Y(-.1))}Z', L)
    s.path(f'M{P(X(1.1), Y(sh[0]))}C{P(X(.90), Y(sh[0]+.18), X(.93+j(.02)), Y(.56), X(.80+j(.03)), Y(.72))}S{P(X(sh[1]+.24), Y(.90), X(sh[1]), Y(1.1))}H{n1(X(1.1))}Z', D)
    s.path(''.join(f'M{P(a, b)}l{P(q.uniform(5, 10), q.uniform(-2, 2))}' for a, b in ((q.uniform(X(.06), X(.94)), q.uniform(Y(.08), Y(.92))) for _ in range(int(w * h / 1300)))), stroke=mix(M, D, .55), sw=3.4)
    s.path(''.join(f'M{P(a, b)}l{P(q.uniform(4, 8), q.uniform(-2, 2))}' for a, b in ((q.uniform(X(.45), X(.94)), q.uniform(Y(.45), Y(.94))) for _ in range(int(w * h / 3400)))), stroke=mix(L, M, .4), sw=3)
    for a, b, z in lichen:
        for c, k in (('#d9c84e', 1), ('#8fc98a', .62)): s.path(sm([(a + math.cos(v * .7) * z * k * q.uniform(.6, 1.15), b + math.sin(v * .7) * z * .62 * k * q.uniform(.6, 1.15)) for v in range(9)], True), c)
    for c in cracks: s.path(taper(c, [3] + [q.uniform(7, 11)] * (len(c) - 2) + [2], 9), DD); s.path(sm([(x + 7, y + 3) for x, y in c]), stroke=L, sw=3, opacity=.75)
    s.raw('</g>')
def pine(x, y, k):
    """the tree in the rock: a limber pine bent by the wind"""
    with s.at(x, y, k):
        s.path('M-18 14C-10 6 0 6 12 8C26 10 44 26 66 26C46 36 20 34 2 28C-8 26 -16 22 -18 14Z', GDD); s.path(taper([(2, -8), (18, 12), (46, 24)], [15, 9, 2], 7), '#6b3650')
        s.path(taper([(-6, 14), (-14, -30), (4, -66), (2, -100), (34, -138)], [22, 17, 14, 11, 5], 14), '#6b3650'); s.path(taper([(-10, 6), (-17, -30), (0, -66), (-2, -98), (28, -136)], [7, 6, 5, 4, 2], 12), '#b26a62')
        for p, w in (([(-8, -46), (-34, -62), (-52, -58)], [9, 6, 3]), ([(4, -72), (40, -84), (70, -82)], [9, 6, 3]), ([(4, -104), (-22, -124), (-34, -122)], [7, 5, 2]), ([(14, -118), (52, -126), (84, -120)], [7, 5, 2])): s.path(taper(p, w, 7), '#6b3650')
        r = random.Random(4)
        for cx, cy, z, q in ((-44, -62, .8, 0), (70, -78, 1.1, 0), (44, -90, .9, 1), (-26, -126, .8, 0), (86, -118, 1.0, 0), (56, -132, 1.0, 1), (36, -148, .95, 1), (14, -140, .7, 0)):       # cushions of needles that stream downwind
            for dx, dy, c in ((4, 6, '#175a63'), (0, 0, '#2b9080')): s.path(''.join(f'M{P(cx+dx-18*z, cy+dy+2)}L{P(cx+dx+r.uniform(-14, 12)*z, cy+dy-r.uniform(2, 17)*z)}L{P(cx+dx+r.uniform(18, 40)*z, cy+dy+r.uniform(-15, 7)*z)}L{P(cx+dx+r.uniform(-2, 14)*z, cy+dy+r.uniform(5, 11)*z)}Z' for _ in range(9)), c)
            s.path(''.join(f'M{P(cx+a*z, cy+b*z)}l{P(13*z, -5*z)}' for a, b in ((-10, -3), (0, -8), (8, 0), (17, -7))), stroke='#8fe0b8', sw=3.4)
def climbers():
    # rope: anchor, climber, belayer
    R_ = 'M1560 1352C1554 1396 1552 1412 1552 1436C1558 1500 1590 1548 1626 1562'; s.path(R_, stroke='#7a2f5c', sw=7); s.path(R_, stroke='#ffe14d', sw=4)
    s.circle(1560, 1350, 6, 'none', '#dfe6fb', 3.6)
    with s.at(1548, 1436, 1.08, -6):                       # one jams a fist into the wide crack
        s.path('M4 -10C10 -26 12 -36 10 -50', stroke='#8d5a3b', sw=7); s.path('M-4 20C-14 32 -12 40 -20 50M4 20C14 28 8 42 14 54', stroke='#3a3f8f', sw=9); s.path('M-23 50h-8M12 55h10', stroke='#ff5c4a', sw=7)
        s.path('M-10 -12C-10 -18 10 -18 10 -12L8 22H-8Z', '#22b8c9'); s.path('M3 -16C8 -16 10 -14 10 -12L8 22H2Z', '#1489a6'); s.path('M-7 -8C-18 -14 -22 -24 -20 -36', stroke='#8d5a3b', sw=7); s.circle(-1, -25, 9, '#8d5a3b'); s.path('M-11 -26A10.5 10.5 0 0 1 10 -26Z', '#ffcf33'); s.path('M-8 12H8', stroke='#7a2f5c', sw=5)
    with s.at(1634, 1600, 1.0, flip=True):                 # the other pays out the rope
        s.path('M-5 -26C-6 -14 -8 -10 -8 -2M5 -26C8 -14 8 -8 8 -2', stroke='#5a2f6b', sw=9); s.path('M-13 0h9M4 0h10', stroke='#3b1530', sw=6); s.path('M-10 -56C-10 -62 10 -62 10 -56L8 -24H-8Z', '#ff5c8a'); s.path('M3 -60C8 -60 10 -58 10 -56L8 -24H2Z', '#d13a72')
        s.path('M7 -52C16 -46 18 -42 10 -36M-7 -52C-14 -44 -12 -36 0 -34', stroke='#f1c19b', sw=6.4); s.circle(2, -70, 9.4, '#f1c19b'); s.path('M-8 -72A10.6 10.6 0 0 1 13 -72Z', '#2fd0a8'); s.path('M-7 -66q-5 8 -2 14', stroke='#6b3426', sw=5)
def tower():
    s.path(pg([(1470, 1180), (1720, 1150), (1720, 1760), (1420, 1760), (1420, 1400), (1452, 1240)]), GDD)
    rock([(1586, 1180), (1716, 1168), (1770, 1200), (1770, 1330), (1590, 1336)], 2, 26, (.7, .9), (.2, .3), [[(1664, 1160), (1658, 1226), (1672, 1280), (1664, 1340)]], [(1622, 1224, 13)], .10)
    rock([(1444, 1206), (1560, 1196), (1588, 1236), (1584, 1352), (1436, 1356), (1424, 1290)], 3, 36, (.66, .9), (.3, .28), [[(1418, 1296), (1470, 1306), (1530, 1296), (1592, 1306)]], [(1474, 1250, 12)])
    rock([(1566, 1346), (1700, 1330), (1776, 1356), (1776, 1600), (1562, 1604), (1554, 1440)], 4, 34, (.60, .74), (.16, .36), [[(1672, 1330), (1664, 1420), (1678, 1510), (1668, 1610)], [(1556, 1478), (1600, 1470), (1640, 1482), (1670, 1476)]], [(1604, 1400, 15), (1640, 1546, 11)], .05)
    rock([(1410, 1376), (1470, 1356), (1534, 1364), (1546, 1450), (1538, 1606), (1404, 1610), (1394, 1470)], 5, 30, (.66, .84), (.16, .40), [[(1464, 1350), (1458, 1430), (1472, 1510), (1464, 1612)]], [(1498, 1420, 12), (1424, 1530, 10)])
    rock([(1452, 1152), (1506, 1110), (1640, 1098), (1732, 1108), (1772, 1140), (1768, 1204), (1600, 1214), (1464, 1204)], 6, 30, (.72, .80), (.36, .34), [[(1590, 1096), (1580, 1140), (1594, 1176), (1586, 1216)]], [(1664, 1134, 14)])
    pine(1494, 1130, 1.0)
    rock([(1598, 1026), (1646, 994), (1720, 992), (1766, 1020), (1764, 1094), (1690, 1110), (1604, 1104), (1582, 1066)], 7, 34, (.70, .82), (.34, .36), (), [(1676, 1040, 12)])
    rock([(1520, 1620), (1600, 1594), (1712, 1590), (1776, 1626), (1776, 1780), (1508, 1780)], 8, 36, (.60, .76), (.16, .36), [[(1622, 1588), (1610, 1650), (1626, 1700), (1618, 1770)]], [(1680, 1660, 13)], .04)
    rock([(1392, 1634), (1450, 1604), (1516, 1608), (1548, 1652), (1548, 1780), (1372, 1780)], 9, 36, (.62, .84), (.2, .4), (), [(1430, 1668, 11)])
    climbers()
tower()

# ------------------------------------------------------------------ the near prairie and the edge of the dig
band([(-10, 1656), (200, 1650), (480, 1660), (800, 1650), (1100, 1658), (1340, 1668), (1720, 1700)], ugrad(0, 1650, 0, 1740, (0, '#ffd766'), (1, '#f9a93d')), 2204)
RIM = [(-20, 1700), (170, 1708), (380, 1694), (620, 1708), (860, 1698), (1090, 1710), (1290, 1726), (1470, 1746), (1720, 1738)]
FLR = [(-20, 2092), (240, 2084), (520, 2096), (820, 2088), (1130, 2098), (1400, 2106), (1720, 2094)]
def along(p):
    q = spline(p, 120)
    def f(x):
        for (a, b), (c, e) in zip(q, q[1:]):
            if a <= x <= c: return b + (e - b) * (x - a) / ((c - a) or 1)
        return q[-1][1] if x > q[-1][0] else q[0][1]
    return f
rim, flr = along(RIM), along(FLR)
XS = list(range(-20, 1741, 80))
def seam(t, amp=6, ph=0): return [(x, rim(x) + (flr(x) - rim(x)) * t + amp * math.sin(x * .0062 + ph) + amp * .5 * math.sin(x * .017 + ph * 2)) for x in XS]
def layer(t, col, amp=6, ph=0): s.path(sm(seam(t, amp, ph)) + 'V2204H-20Z', col)
RED, ROCK = '#c8453f', '#ea7147'                                        # the rock that holds the bones
layer(0, '#6d2946', 0); layer(.050, '#a83a45', 4, 1); layer(.125, '#ffd08a', 5, 2); layer(.158, '#d9543f', 5, 2.1); layer(.235, '#f6955a', 6, .4); layer(.262, ROCK, 6, .5)
layer(.800, '#8ecbab', 7, 3.1); layer(.838, '#5fa596', 7, 3.1); layer(.852, '#a2416a', 7, 3.2); layer(.930, '#7d2f52', 6, 4)
r = random.Random(31)                                                      # texture of the rock: short strokes along the beds
for lo, hi, n, c, w in ((.27, .79, 74, '#d85c3c', 5), (.27, .79, 46, '#ff9763', 4), (.16, .23, 26, '#b63f3a', 4.6), (.055, .12, 26, '#8a2c40', 4.6), (.855, .925, 28, '#85305a', 5), (.935, .99, 22, '#66254a', 5)):
    d = ''
    for _ in range(n): x = r.uniform(0, 1690); t = r.uniform(lo, hi); y = rim(x) + (flr(x) - rim(x)) * t; l = r.uniform(14, 52); d += f'M{P(x, y)}q{P(l*.5, r.uniform(-3, 3), l, r.uniform(-2, 3))}'
    s.path(d, stroke=c, sw=w)

# Knightia, the small herring that is the state fossil, named after a professor of this university. It is far younger than the dinosaur, so it lies in the beds above
def herring(x, y, k, rot=0, flip=False):
    b = 'M-38 1C-30 -13 4 -16 25 -4L44 -15L39 0L44 15L25 4C6 15 -28 14 -38 1Z'
    with s.at(x, y, k, rot, flip):
        s.raw(f'<path d="{b}" fill="#ffb27c" stroke="#ffb27c" stroke-width="9" stroke-linejoin="round" transform="translate(3 4)"/><path d="{b}" fill="#a0373f" stroke="#a0373f" stroke-width="9" stroke-linejoin="round"/>')
        s.path('M-37 1C-32 -9 -24 -11 -15 -11L-12 0L-16 11C-26 10 -33 8 -37 1Z', '#ffe9c4'); s.circle(-27, -2, 3, '#a0373f')
        s.path('M-14 0H27M-7 -9L-3 9M1 -9.5L5 9M9 -8L12 7M17 -5.5L19 5M27 0L40 -11M27 0L40 11M28 0L36 0', stroke='#ffe9c4', sw=3.4)
for a in ((268, 1781, .84, 4, True), (590, 1785, .76, -6, True), (1244, 1790, .80, 10, True)): herring(*a)

# ------------------------------------------------------------------ the bones: an Allosaurus asleep in the rock, as they are found in Wyoming
BN, BS, BD = '#fff1d2', '#edc497', '#a9654f'
SX, SY = 46, 1668                                                          # the skeleton is drawn in its own coordinates and shifted here
SP_ = [(836, 176), (806, 124), (756, 96), (706, 106), (672, 148), (634, 184), (580, 202), (515, 200), (450, 182), (392, 168), (325, 172), (255, 190), (185, 188), (122, 160), (76, 114), (50, 72)]
CV = spline(SP_, 400)
def at_len(a, b, n, z0, z1):
    """n places along the back between spline indices a and b, spacing shrinking from z0 to z1; returns (x, y, angle, size)"""
    q = CV[a:b]; L = [0]
    for (x0, y0), (x1, y1) in zip(q, q[1:]): L.append(L[-1] + math.hypot(x1 - x0, y1 - y0))
    w = [z0 + (z1 - z0) * i / max(1, n - 1) for i in range(n)]; T = sum(w); o = []; c = 0
    for v in w:
        m = (c + v / 2) / T * L[-1]; c += v; i = next(k for k, l in enumerate(L) if l >= m); p0, p1 = q[max(i - 3, 0)], q[min(i + 3, len(q) - 1)]
        o.append((q[i][0], q[i][1], math.degrees(math.atan2(p0[1] - p1[1], p0[0] - p1[0])), v / T * L[-1]))
    return o
def vert(sp, sw, lean, chev=0, rib=0):
    """one vertebra about 20 wide, centre at 0,0, head to the right: spool, neural spine above, chevron below"""
    o = ''
    if chev: o += f'<path d="M-2 7C-4 {n1(8+chev*.5)} -9 {n1(8+chev*.8)} -14 {n1(8+chev)}L-7 {n1(9+chev)}C-1 {n1(9+chev*.7)} 4 {n1(8+chev*.4)} 5 7Z" fill="{BS}"/>'
    o += f'<path d="M-6 -7C{P(-6-lean*.4, -8-sp*.5, -sw*.5-lean, -8-sp*.7, -sw*.55-lean, -8-sp)}Q{P(-lean, -11-sp, sw*.55-lean, -7-sp)}C{P(sw*.4-lean*.6, -8-sp*.6, 5, -8-sp*.4, 6, -7)}Z" fill="{BN}"/><path d="M{P(sw*.15-lean, -9-sp)}L{P(sw*.55-lean, -7-sp)}C{P(sw*.4-lean*.6, -8-sp*.6, 5, -8-sp*.4, 6, -7)}H1C1 {n1(-8-sp*.4)} {P(-lean*.4, -8-sp*.6, sw*.15-lean, -9-sp)}Z" fill="{BS}"/>'
    o += f'<path d="M-9 -9C-5 -6 5 -6 9 -9L10 8C5 5 -5 5 -10 8Z" fill="{BN}"/><path d="M-9.7 3C-4 1 4 1 9.8 3L10 8C5 5 -5 5 -10 8Z" fill="{BS}"/>'
    if rib: o += f'<path d="M-4 5C-10 12 -18 {n1(8+rib)} -26 {n1(8+rib)}L-24 {n1(13+rib)}C-12 {n1(13+rib)} 2 14 4 5Z" fill="{BS}"/>'
    return o
def bone(x0, y0, x1, y1, w, e=1.75, col=None, sh=None):
    """a limb bone with knobbed ends"""
    a = math.degrees(math.atan2(y1 - y0, x1 - x0)); L = math.hypot(x1 - x0, y1 - y0); k = w * e / 2; h = w / 2; col, sh = col or BN, sh or BS
    d = f'M{P(-k*.3, -k)}C{P(k*.9, -k*1.05, k*1.3, -h, L*.38, -h*.92)}C{P(L*.62, -h*.92, L-k*1.4, -h, L-k*.9, -k*1.02)}C{P(L+k*.5, -k*1.2, L+k*.75, -k*.2, L+k*.30, 0)}C{P(L+k*.75, k*.3, L+k*.4, k*1.2, L-k*.8, k)}C{P(L-k*1.4, h, L*.62, h*.92, L*.38, h*.92)}C{P(k*1.3, h, k*.9, k*1.05, -k*.3, k)}C{P(-k*1.05, k*.8, -k*1.0, k*.1, -k*.62, 0)}C{P(-k*1.0, -k*.2, -k*1.05, -k*.9, -k*.3, -k)}Z'
    lo = f'M{P(-k*.8, k*.2)}C{P(k*.6, k*.35, k*1.3, h*.2, L*.4, h*.18)}S{P(L-k*1.2, h*.25, L+k*.35, k*.15)}C{P(L+k*.6, k*.6, L+k*.2, k*1.15, L-k*.8, k)}C{P(L-k*1.4, h, L*.62, h*.92, L*.38, h*.92)}C{P(k*1.3, h, k*.9, k*1.05, -k*.3, k)}C{P(-k*.8, k*.85, -k*.95, k*.5, -k*.8, k*.2)}Z'
    if math.cos(math.radians(a)) < 0: lo = lo.replace('Z', 'Z'); flip = True
    else: flip = False
    s.raw(f'<g transform="translate({P(x0, y0)}) rotate({n1(a)})' + (' scale(1 -1)' if flip else '') + f'">{pth(d, col)}{pth(lo, sh)}</g>')
def claw(x, y, a, l, w, col='#5a2a4a'):
    """a curved claw growing from x,y in direction a"""
    c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); m = lambda u, v: P(x + u * c - v * q, y + u * q + v * c)
    s.path(f'M{m(0, -w*.5)}C{m(l*.45, -w*.75)} {m(l*.9, -w*.1)} {m(l, w*.75)}C{m(l*.65, w*.25)} {m(l*.3, w*.35)} {m(0, w*.5)}Z', col)

# the dark hollow left by the body, with a lit lower lip
def limb(p, w): return taper(p, w, 12) + ball(*p[0], w[0] / 2 - 1) + ball(*p[-1], w[-1] / 2 - 1)
HOL = sym(''.join(f'<path d="{d}"/>' for d in (
    limb([(850, 190), (806, 130), (754, 102), (704, 118), (664, 170)], [96, 92, 88, 96, 130]), limb([(676, 212), (600, 252), (500, 254), (420, 214), (372, 190)], [150, 226, 224, 172, 130]),
    limb([(400, 186), (320, 190), (250, 202), (182, 198), (116, 164), (68, 114), (46, 72)], [130, 110, 92, 76, 60, 44, 24]), limb([(402, 200), (420, 318), (306, 366), (380, 396), (440, 402)], [90, 88, 66, 56, 52]),
    limb([(420, 200), (536, 276), (510, 366), (566, 390), (622, 396)], [90, 84, 66, 54, 48]), limb([(660, 270), (710, 346), (776, 336), (842, 350)], [90, 68, 62, 74]), limb([(440, 210), (486, 316), (516, 324)], [60, 60, 40]), limb([(392, 200), (330, 312)], [60, 46]),
    ball(700, 232, 46), ball(360, 250, 40), ball(640, 330, 40))))
s.raw(f'<g fill="#ffa569">{use(HOL, SX + 5, SY + 7)}</g><g fill="#8c2d45">{use(HOL, SX, SY)}</g>')
with s.at(SX, SY):
    fb, fs = '#d9a384', '#b97b70'                                      # bones of the far side, a shade darker
    bone(404, 204, 532, 270, 24, 1.8, fb, fs); bone(532, 280, 508, 360, 18, 1.8, fb, fs); bone(512, 368, 562, 386, 15, 1.6, fb, fs)
    for a, b, c, e in ((568, 388, 604, 380), (570, 392, 612, 394), (566, 396, 598, 404)): bone(a, b, c, e, 9, 1.6, fb, fs); claw(c + 5, e, 12, 20, 11, '#4a2140')
    T = at_len(238, 400, 26, 25, 11)                                    # tail
    for i, (x, y, a, z) in enumerate(T):
        k = z / 21.5; s.raw(f'<g transform="translate({P(x, y)}) rotate({n1(a)}) scale({k:.2f})">' + (vert(26 - i * .9, 12, 9, max(0, 30 - i * 1.5)) if i < 15 else vert(max(4, 9 - (i - 15)), 8, 5, max(0, 7 - (i - 15)))) + '</g>')
    r = random.Random(5); B = at_len(126, 238, 13, 25, 26)
    LN = [66, 104, 134, 152, 162, 164, 158, 146, 128, 104, 76, 50]
    for i, (x, y, a, z) in enumerate(B[:12]):                             # ribs of the far side, then of the near side
        l = LN[i] * .92; s.path(taper([(x + 10, y + 6), (x + 22, y + l * .36), (x + 8, y + l * .74), (x - 14, y + l)], [5, 8, 7, 3], 8), '#c58a78')
    for i, (x, y, a, z) in enumerate(B): s.raw(f'<g transform="translate({P(x, y)}) rotate({n1(a)}) scale({z/21.5:.2f})">{vert(27, 14, 5)}</g>')
    for i, (x, y, a, z) in enumerate(B[:12]):
        l = LN[i]; p = [(x - 2, y - 2), (x + 14, y + l * .34), (x - 2, y + l * .74), (x - 28, y + l)]; s.path(taper(p, [8, 12, 11, 5], 9), BN); s.path(taper([(a_ + 3.2, b_ + 1) for a_, b_ in p], [2, 4.4, 4, 2], 9), BS)
    for i in range(7): x = 648 - i * 26; y = 356 - i * 2 - (i ** 2) * .5; s.path(taper([(x, y), (x - 20, y + 8), (x - 44, y + 4)], [4, 7, 3], 6), BS)     # belly ribs
    N = at_len(0, 126, 9, 26, 27)                                         # neck
    for i, (x, y, a, z) in enumerate(N[::-1]): s.raw(f'<g transform="translate({P(x, y)}) rotate({n1(a)}) scale({z/20.5:.2f})">{vert(13 + (8 - i) * -.4 + 3, 12, 3, 0, 5)}</g>')
    # hips
    bone(396, 204, 330, 312, 15, 1.7); s.path('M428 196C440 236 456 276 470 304C484 302 506 304 522 316C530 324 522 334 508 334C486 334 462 336 450 328C444 322 450 314 452 308C440 280 420 246 410 208Z', BN); s.path('M440 230C448 262 462 288 470 304C484 302 506 304 522 316C530 324 522 334 508 334C486 334 462 336 450 328C460 326 466 318 462 308C450 284 438 256 430 226Z', BS)
    s.path('M334 172C334 138 366 118 404 118C440 118 466 136 468 164C468 184 456 190 444 188C434 186 428 196 418 208C406 216 392 210 388 196C380 188 366 196 350 192C340 188 334 182 334 172Z', BN); s.path('M334 176C356 172 380 176 396 186C420 176 446 172 468 168C466 186 456 190 444 188C434 186 428 196 418 208C406 216 392 210 388 196C380 188 366 196 350 192C340 188 335 184 334 176Z', BS); s.path('M356 150C368 136 386 130 404 130', stroke='#ffffff', sw=6)
    # near leg, folded
    bone(306, 366, 374, 392, 17, 1.6)
    for a, b, c, e in ((380, 392, 420, 384), (380, 397, 432, 400), (374, 402, 410, 410)): bone(a, b, c, e, 10, 1.6); claw(c + 6, e, 10, 24, 13)
    bone(414, 316, 306, 360, 20, 1.8); bone(410, 312, 316, 344, 8, 1.6, BS, BS); bone(404, 204, 414, 308, 28, 1.75); s.circle(404, 200, 15, BN); s.path(ball(404, 200, 15) , '#fff8e6')
    # shoulder and arm
    s.path('M578 214C590 204 608 212 622 224C640 240 660 254 680 258C704 262 710 282 698 296C684 310 660 304 650 288C640 270 612 250 588 240C574 234 570 222 578 214Z', BN); s.path('M584 236C612 246 642 262 656 280C668 294 690 292 704 282C702 300 684 310 668 304C656 300 652 292 648 284C638 268 612 250 588 240Z', BS); s.path('M592 218C606 222 622 234 636 246', stroke='#ffffff', sw=5)
    bone(716, 352, 776, 338, 8, 1.6, BS, BS); bone(714, 344, 774, 328, 10, 1.6); bone(678, 284, 712, 340, 19, 1.75)
    for a, b, c, e, g, l in ((782, 326, 818, 318, 28, 26), (784, 334, 830, 338, 40, 30), (780, 342, 812, 354, 44, 26)): bone(a, b, c, e, 9, 1.7); claw(c + 5, e + 1, g, l, 14)

def skull(x, y, k, rot=0):
    """an Allosaurus skull, facing right; brow horn, big windows in the bone, sharp teeth"""
    HO = '#7a2741'
    def tooth(a, b, l, w, up): d = -1 if up else 1; return f'M{P(a-w/2, b)}C{P(a-w*.45, b+d*l*.5, a-w*.45, b+d*l*.8, a-w*.55, b+d*l)}C{P(a+w*.1, b+d*l*.75, a+w*.45, b+d*l*.4, a+w/2, b)}Z'
    with s.at(x, y, k, rot):
        jaw = 'M2 122C14 116 30 122 36 134C70 146 120 156 170 166C206 172 244 180 272 192C286 198 288 212 276 220C258 230 226 226 192 218C140 208 84 200 46 184C20 172 0 148 2 122Z'
        cran = 'M-10 62C-14 40 -6 22 8 20C22 16 40 12 58 6C72 -2 80 -18 100 -26C112 -28 118 -18 118 -6C126 4 142 6 160 8C196 14 232 26 262 42C284 50 300 64 304 82C306 98 300 112 286 116C262 122 232 124 200 124C168 124 140 116 112 118C90 122 62 128 40 134C20 138 4 136 0 124C-2 108 -8 88 -10 62Z'
        for d, dx, dy, c in ((jaw, 5, 7, '#ffa569'), (cran, 5, 7, '#ffa569'), (jaw, 0, 0, '#8c2d45'), (cran, 0, 0, '#8c2d45')): s.raw(f'<path d="{d}" fill="{c}" stroke="{c}" stroke-width="30" stroke-linejoin="round" transform="translate({dx} {dy})"/>')
        s.path('M30 128L280 112L268 196L60 176Z', '#5f1f3a')
        # lower jaw and its teeth
        s.path(''.join(tooth(a, b, l, 13, True) for a, b, l in ((268, 194, 22), (250, 187, 27), (231, 181, 24), (211, 176, 28), (191, 172, 24), (171, 168, 26), (151, 165, 21), (132, 161, 20), (114, 158, 15))), '#fffaf0')
        s.path(jaw, BN); s.path('M10 150C50 172 110 182 170 192C214 200 252 208 284 206C282 214 280 218 276 220C258 230 226 226 192 218C140 208 84 200 46 184C28 176 16 164 10 150Z', BS); s.path('M58 160C70 156 88 160 96 168C86 174 68 172 58 160Z', HO); s.path('M20 130C28 138 44 146 62 150M120 164C160 172 200 178 250 190', stroke='#ffffff', sw=4)
        # upper jaw: teeth, bone, windows
        s.path(''.join(tooth(a, b, l, 15, False) for a, b, l in ((288, 112, 24), (270, 116, 33), (250, 119, 28), (229, 121, 36), (208, 121, 29), (187, 121, 34), (166, 119, 27), (146, 117, 28), (127, 116, 20))), '#fffaf0')
        s.path(cran, BN); s.path('M-10 70C10 92 24 108 60 112C110 104 160 106 214 110C250 112 284 104 304 88C305 100 299 112 286 116C262 122 232 124 200 124C168 124 140 116 112 118C90 122 62 128 40 134C20 138 4 136 0 124C-2 108 -8 90 -10 70Z', BS)
        s.path('M58 6C72 -2 80 -18 100 -26C112 -28 118 -18 118 -6C108 -10 96 -8 88 0C80 8 70 10 58 6Z', '#f5a35c'); s.path('M66 3C78 -4 86 -16 101 -20', stroke='#ffd9a0', sw=5)
        s.path('M136 88C132 76 146 38 156 32C168 28 200 60 214 82C218 92 210 96 196 96H146C140 96 138 94 136 88Z', HO); s.path('M226 78C232 72 244 76 246 84C244 92 230 92 226 86Z', HO); s.path('M256 64C262 58 278 66 282 74C280 80 264 78 258 72Z', HO)
        s.path('M80 34C90 24 110 26 114 38C116 52 108 62 104 74C102 86 96 92 90 90C84 86 86 74 84 64C80 54 74 44 80 34Z', HO); s.path('M34 36C46 28 58 32 62 44C66 62 66 84 58 96C50 102 38 98 34 86C28 70 26 48 34 36Z', HO)
        s.path('M124 14C160 16 208 26 252 46M2 34C8 28 22 26 34 22', stroke='#ffffff', sw=5); s.path('M104 28C110 32 112 38 111 46', stroke='#b44c5c', sw=4)
skull(SX + 826, SY + 92, 1.0, 5)

# ------------------------------------------------------------------ life on the lawn: a path, a flower bed, students
s.path('M734 1620C736 1644 790 1660 850 1706H1014C944 1672 844 1650 812 1620Z', '#ffe9bf'); s.path('M734 1620C736 1644 790 1660 850 1706H866C806 1660 750 1644 748 1620Z', '#fff8e2'); s.path('M1014 1706C944 1672 844 1650 812 1620H802C832 1652 930 1676 994 1706Z', '#e7b886')
r = random.Random(41); s.path(ball(584, 1645, 94, 15), '#1d7d6d'); FB = Pile()
for i in range(120):
    a = r.uniform(0, 6.283); q = math.sqrt(r.random()); x, y = 584 + math.cos(a) * 88 * q, 1637 + math.sin(a) * 12 * q; FB.add(('#ff5a45', '#ff8a3d', '#ff5a45', '#ffd23f', '#ff7ab0', '#fff3dc')[int(q * 5.9)], ball(x, y, 5.2, 4.4))
FB.flush()
s.path(''.join(f'M{P(584+math.cos(a)*91, 1645+math.sin(a)*14)}q{P(-5, -9, -9, -8)}M{P(584+math.cos(a)*91, 1645+math.sin(a)*14)}q{P(4, -10, 9, -9)}' for a in [k * .16 for k in range(0, 20)]), stroke='#a6e3c4', sw=4)
def folk(x, y, k, skin, top, legs, hair, pack=None, flip=False, stride=1, arm=None):
    """a small student, feet at x,y, about 100 units tall, walking to the right"""
    ts = darken(top, .2)
    s.ellipse(x + 4, y + 1, 26 * k, 5 * k, '#1f6f6a', opacity=.45)
    with s.at(x, y, k, 0, flip):
        s.path(f'M-2 -44Q{P(-8*stride, -24, -15*stride, -5)}', stroke=darken(legs, .25), sw=11); s.path(f'M{P(-19*stride, -2)}h11', stroke='#fff3dc', sw=7)
        s.path(f'M2 -44Q{P(10*stride, -24, 12*stride, -5)}', stroke=legs, sw=11); s.path(f'M{P(9*stride, -2)}h12', stroke='#ffffff', sw=7)
        if pack: s.rect(-23, -78, 17, 32, pack, r=7); s.rect(-23, -60, 10, 13, darken(pack, .2), r=4)
        s.path('M-11 -74C-11 -82 11 -82 11 -74L10 -40H-10Z', top); s.path('M3 -80C9 -80 11 -78 11 -74L10 -40H3Z', ts)
        if arm: s.path(arm, stroke=skin, sw=7.4)
        else: s.path('M0 -72Q-4 -58 10 -48', stroke=ts, sw=8); s.circle(11, -47, 4.2, skin)
        s.rect(-3.5, -86, 7, 9, darken(skin, .16)); s.circle(1, -94, 12, skin)
        if hair[1] == 'bun': s.path('M-12 -92C-14 -110 10 -114 13 -99C4 -100 -2 -98 -4 -88Z', hair[0]); s.circle(-10, -108, 6.6, hair[0])
        elif hair[1] == 'long': s.path('M-11 -76C-18 -96 -10 -110 2 -109C12 -109 15 -102 13 -98C4 -100 -1 -96 0 -74Z', hair[0])
        elif hair[1] == 'cap': s.path('M-12 -95C-13 -110 14 -111 13 -97L24 -94H-6Z', hair[0])
        else: s.path('M-12 -91C-15 -108 -4 -112 4 -109C13 -108 15 -102 13 -98C5 -101 -3 -99 -5 -89Z', hair[0])
folk(900, 1668, .66, SKIN[3], '#ffcf33', '#3a4a9a', ('#2a1430', 'short'), '#ff5a4d'); folk(946, 1674, .64, SKIN[1], '#ff6f91', '#2f6f8f', ('#b5532e', 'bun'), '#7a4ff0', stride=-1)
folk(712, 1650, .60, SKIN[4], '#39b7e8', '#5a2f6b', ('#3b1d2a', 'long'), '#ffb02e', flip=True)
# campus legend: land a spruce cone in the mouth of the T. rex and you will pass your exams
folk(1072, 1646, .84, SKIN[0], '#8f6bf2', '#2b3f86', ('#2a1430', 'long'), None, stride=1.15, arm='M4 -72Q22 -86 30 -108'); s.path('M1070 1586Q1058 1596 1050 1590', stroke=SKIN[0], sw=6.4)
s.path('M1108 1544Q1110 1490 1122 1452', stroke='#fff8e2', sw=5, dash='10 10')
with s.at(1130, 1430, 1.0, 30): s.path('M0 -15C9 -11 10 6 0 15C-10 6 -9 -11 0 -15Z', '#a8582f'); s.path('M0 -15C9 -11 10 6 0 15C4 4 4 -6 0 -15Z', '#70302f'); s.path('M-7 -4Q0 1 7 -4M-7 4Q0 9 7 4', stroke='#e79a5a', sw=2.6)

# ------------------------------------------------------------------ prairie plants
def sage(seed):
    """a clump of silver sagebrush, foot at 0,0, about 120 wide"""
    q = random.Random(seed); o = pth(ball(4, 0, 56, 8), '#a4602f', .5); o += stk(''.join(f'M{P(q.uniform(-9, 9), 0)}Q{P(math.sin(a)*18, -22, math.sin(a)*46, -math.cos(a)*46-6)}' for a in [-1.15 + i * .29 for i in range(9)]), '#5c3b52', 4)
    for c, n, z, lo, hi in (('#2f7f84', 26, 11, .28, .92), ('#59ae9e', 30, 9.4, .42, 1), ('#9adcc0', 26, 7, .56, 1.06), ('#d4f3d8', 14, 4.6, .74, 1.1)):
        d = ''
        for _ in range(n): a = q.uniform(-1.32, 1.32); l = q.uniform(lo, hi) * 58 * (1 - abs(a) * .12); x, y = math.sin(a) * l * 1.12, -math.cos(a) * l * 1.05 - 4; w = z * q.uniform(.7, 1.1); d += f'M{P(x-w*.6, y+w*.5)}Q{P(x-w*.7, y-w, x+w*.25, y-w*1.25)}Q{P(x+w*.9, y-w*.1, x+w*.3, y+w*.6)}Z'
        o += pth(d, c)
    return o
def brushflower(seed, h=120):
    """Indian paintbrush, the state flower"""
    q = random.Random(seed); o = stk(f'M0 2C-4 {n1(-h*.3)} 4 {n1(-h*.55)} 0 {n1(-h*.86)}', '#7a2f4a', 5)
    o += pth(''.join(f'M0 {n1(-h*t)}C{P(d*9, -h*t-4, d*20, -h*t-12, d*26, -h*t-26)}C{P(d*14, -h*t-20, d*6, -h*t-14, 0, -h*t-10)}Z' for t, d in ((.06, 1), (.14, -1), (.24, 1), (.34, -1), (.42, 1))), '#2f9a78')
    for i in range(5):
        y = -h * (.48 + i * .095); n = 5 if i < 4 else 3; z = 1 - i * .10
        for j in range(n):
            a = math.radians((-66 + 132 * j / (n - 1)) * (1 - i * .08) + q.uniform(-5, 5) - 90); c, g = math.cos(a), math.sin(a); L = 33 * z; w = 7.4 * z; m = lambda f, v: P(L * f * c - w * v * g, y + L * f * g + w * v * c)
            o += pth(f'M{P(0, y)}C{m(.25, .9)} {m(.75, 1.3)} {m(1, 0)}C{m(.75, -1.3)} {m(.25, -.9)} {P(0, y)}Z', ('#d3213c', '#f0402f', '#ff6a35')[(i + j) % 3]) + pth(f'M{m(.70, .72)}Q{m(1.0, .5)} {m(1.04, 0)}Q{m(1.0, -.5)} {m(.70, -.72)}Q{m(.84, 0)} {m(.70, .72)}Z', '#ffb15a')
    return o
SG = [sym(sage(3)), sym(sage(8))]; BF = [sym(brushflower(1)), sym(brushflower(2, 104)), sym(brushflower(6, 134))]
def grass(L, seed, cols, h=(34, 70), lean=.45):
    """tufts of prairie grass that all bend with the wind; L = (x, y, number of blades)"""
    q = random.Random(seed); G = Pile()
    for x, y, n in L:
        for i in range(n): a = x + q.uniform(-1, 1) * n * 2.4; l = q.uniform(*h); b = q.uniform(2.4, 3.6); t = lean * q.uniform(.6, 1.4) * l; G.add(q.choice(cols), f'M{P(a-b, y+4)}Q{P(a-b+t*.12, y-l*.62, a+t, y-l)}Q{P(a+b+t*.35, y-l*.55, a+b, y+4)}Z')
    G.flush()
WHEAT = ('#ffe48c', '#ffc93f', '#f29a35', '#fff0b4', '#e87f33')
# roots in the topsoil
r = random.Random(9); s.path(''.join(f'M{P(x, rim(x)+10)}q{P(r.uniform(-10, 10), 12, r.uniform(-12, 12), r.uniform(18, 34))}' for x in [r.uniform(10, 1240) for _ in range(22)]), stroke='#c9695a', sw=3.4)
grass([(x + r.uniform(-14, 14), rim(x) + r.uniform(-4, 2), 7) for x in range(0, 1300, 46)], 12, WHEAT, (26, 54))
for i, x, k in ((0, 372, .78), (1, 676, .72), (0, 1050, .80), (1, 1196, .62)): s.raw(use(SG[i], x, rim(x) + 6, k))
for i, x, k in ((0, 336, .58), (1, 470, .52), (2, 716, .56), (1, 742, .48), (0, 1012, .50), (2, 1092, .54), (1, 566, .46)): s.raw(use(BF[i], x, rim(x) + 6, k))
grass([(x, rim(x) + 2, 6) for x in (352, 392, 476, 660, 700, 730, 1030, 1078, 1190, 540, 580)], 13, WHEAT, (18, 36))

# ------------------------------------------------------------------ pronghorn, the fastest runner of the prairie
def pronghorn(x, y, k, flip=True, buck=True, tone=0):
    T, TS, WHT, WS, DK = [mix(c, '#f9a93d', tone) for c in ('#e4934c', '#b4603f', '#fff6e2', '#e9c9a8', '#40203c')]
    with s.at(x, y, k, 0, flip):                              # drawn facing left, hooves on y = 0
        with s.at(-520, -532):
            s.path(taper([(424, 330), (372, 416), (360, 452), (374, 528)], [56, 27, 17, 13], 10), TS); s.path(taper([(684, 300), (736, 366), (756, 402), (736, 452), (722, 502)], [84, 44, 26, 17, 13], 10), TS)
            for a, b in ((375, 526), (720, 502)): s.path(pg([(a - 9, b - 4), (a + 9, b - 4), (a + 10, b + 14), (a - 13, b + 14)]), DK)
            body = 'M292 142C322 184 356 200 400 196C470 180 560 166 660 162C712 162 754 184 772 222C782 254 778 286 762 316C736 336 700 330 668 320C620 346 556 364 490 366C440 372 404 366 378 348C344 320 310 282 288 238C276 228 266 220 260 210L262 156Z'
            s.path(body, T); cp = s.clip(f'<path d="{body}"/>'); s.raw(f'<g clip-path="{cp}">')
            s.path('M462 262C510 238 590 232 642 240C664 262 660 300 640 326L600 380H480C490 340 480 296 462 262Z', WHT); s.path('M480 336C540 346 610 330 660 300L660 400H470Z', WS)
            s.path('M700 150C742 168 776 206 780 262C780 290 772 306 766 320L800 320V140Z', WHT); s.path('M280 226C300 224 314 210 322 192L336 222C324 246 312 258 300 264ZM306 270C326 266 340 250 348 230L356 272C346 292 334 304 326 308ZM330 306C356 304 376 290 390 276C398 316 414 346 442 362L400 384L330 330Z', WHT)
            s.path('M640 160C700 160 754 180 772 222C756 208 700 190 640 186C560 184 470 196 400 214C370 214 330 204 300 170L292 142C322 184 356 200 400 196C470 180 560 166 640 160Z', lighten(T, .28)); s.path('M300 270C330 310 372 350 440 366C420 340 400 312 384 276C366 288 330 290 300 270Z', TS, opacity=.35)
            s.raw('</g>'); s.path('M758 196C778 200 790 220 786 246C776 240 766 224 758 196Z', WHT)
            s.path(taper([(722, 262), (776, 336), (836, 368), (850, 420), (872, 484)], [130, 74, 32, 18, 14], 12), T); s.path(taper([(742, 262), (800, 340), (846, 373), (858, 420), (878, 484)], [0, 26, 14, 8, 6], 12), TS); s.path(taper([(458, 318), (464, 396), (447, 456), (446, 522)], [62, 34, 19, 15], 10), T); s.path(taper([(482, 306), (475, 396), (453, 456), (452, 522)], [0, 15, 8, 6], 10), TS)
            for a, b in ((447, 520), (876, 482)): s.path(pg([(a - 10, b - 4), (a + 9, b - 4), (a + 11, b + 14), (a - 15, b + 14)]), DK)
            # head
            if buck: s.path('M262 128C256 110 246 86 246 62C246 50 252 42 262 44C268 34 258 24 246 28C232 40 226 62 226 84C216 92 204 92 192 86C194 98 204 106 214 110C226 116 232 124 238 134Z', darken(DK, .1), None); s.path('M284 124C280 104 272 82 274 60C276 50 282 46 288 48C290 38 282 30 272 34C258 44 254 66 256 88C254 104 260 120 266 130Z', '#6b4660')
            s.path('M296 138C300 112 308 90 322 80C330 98 326 124 314 146Z', TS); s.path('M276 134C274 108 280 84 294 70C306 88 308 114 298 140Z', T); s.path('M283 128C283 110 286 96 293 86C299 98 299 114 294 130Z', '#ffd9c0')
            s.path('M268 126C246 134 226 154 204 182C188 200 172 210 170 222C172 238 188 246 206 242C228 238 248 228 264 224C290 222 306 204 308 182C308 156 296 134 284 126Z', T); s.path('M186 240C212 232 240 216 256 194C268 206 268 218 260 225C236 232 212 244 196 243Z', WHT); s.path('M232 160C214 172 192 198 172 216C172 226 180 230 188 226C206 212 226 198 240 182C246 170 240 158 232 160Z', DK); s.path('M270 180C284 168 300 172 300 188C296 206 284 222 272 226C262 212 262 192 270 180Z', DK)
            s.ellipse(251, 163, 11, 12, DK); s.circle(247, 158, 4, '#ffffff'); s.path('M186 238q14 2 26 -5', stroke=DK, sw=4)
pronghorn(200, 1700, .40)
grass([(x, rim(x) + 2, 5) for x in (54, 80, 132, 160, 244, 272, 296)], 21, WHEAT, (20, 40))

# ------------------------------------------------------------------ a western meadowlark sings from an old fence post
def lark(x, y, k, flip=False):
    with s.at(x, y, k, 0, flip):                                        # feet at 0,0, facing right
        s.path('M-6 -10L-8 2M8 -10L10 2M-14 3H0M4 3H18', stroke='#a8643f', sw=4.4)
        s.path('M-28 -44L-66 6L-50 12L-14 -20Z', '#8a5a46'); s.path('M-60 6l10 5L-22 -26Z', '#fff3dc')
        s.path('M-34 -52C-40 -26 -20 -6 6 -8C32 -12 40 -36 34 -60C30 -80 18 -92 6 -96L-14 -84Z', '#ffd42e'); s.path('M34 -60C40 -36 32 -12 6 -8C-4 -8 -14 -10 -22 -16C6 -18 24 -34 30 -72Z', '#f0a51f')
        s.path('M-6 -92C-30 -84 -42 -62 -38 -40C-32 -20 -18 -12 -8 -14C-12 -36 -8 -66 4 -84Z', '#a97555'); s.path('M-32 -56l12 10M-34 -42l14 10M-28 -28l12 8M-22 -70l12 8', stroke='#5b3444', sw=4.4); s.path('M-26 -62l12 9M-32 -48l13 9M-30 -34l12 9', stroke='#f7dcae', sw=3)
        s.path('M2 -74C10 -62 18 -58 24 -56C30 -60 32 -66 34 -74C38 -58 32 -44 24 -40C12 -44 2 -58 2 -74Z', '#3b1b38')
        s.path('M-10 -88C-14 -106 0 -118 16 -114C28 -110 34 -98 30 -84C26 -74 12 -70 2 -76C-4 -78 -8 -82 -10 -88Z', '#f3dcae'); s.path('M-10 -88C-14 -106 0 -118 16 -114C10 -106 0 -100 -10 -88ZM-6 -84C4 -92 14 -94 22 -94L18 -88C10 -88 2 -84 -2 -80Z', '#5b3444'); s.path('M12 -80C20 -74 26 -76 30 -84L32 -72C28 -64 18 -64 12 -70Z', '#ffd42e'); s.circle(18, -99, 4.6, '#2a1430'); s.circle(17, -101, 1.6, '#ffffff')
        s.path('M27 -104L52 -114L31 -94Z', '#5b4a5e'); s.path('M30 -92L48 -88L29 -84Z', '#8a7486')
s.path(pg([(414, 1706), (418, 1614), (426, 1608), (442, 1610), (446, 1618), (444, 1708)]), '#a9674a'); s.path(pg([(434, 1609), (442, 1610), (446, 1618), (444, 1708), (432, 1708)]), '#6f3a43'); s.path('M422 1630V1690M428 1622V1660', stroke='#d99a68', sw=3.4); s.path('M414 1642l32 5M414 1650l32 3', stroke='#5b3b52', sw=3.4)
lark(436, 1610, .82, True)

# the sod: a torn edge of turf along the rim that hides the foot of every plant
r = random.Random(23); X_ = []; x = -20
while x < 1720: X_.append(x); x += r.uniform(7, 15)
s.path(sm([(x, rim(x) - 1) for x in range(-20, 1741, 40)]) + ''.join(f'L{P(x, rim(x) + (r.uniform(9, 13) if i % 2 else r.uniform(14, 25)))}' for i, x in enumerate(X_[::-1])) + 'Z', '#c96a33')
s.path(sm([(x, rim(x) - 1) for x in range(-20, 1741, 40)]) + ''.join(f'L{P(x, rim(x) + (r.uniform(3, 5) if i % 2 else r.uniform(6, 12)))}' for i, x in enumerate(X_[::-1])) + 'Z', '#f2a33f')

# ------------------------------------------------------------------ the floor of the dig, swept clean
s.path(sm(FLR) + 'V2204H-20Z', ugrad(0, 2084, 0, 2204, (0, '#ffdca2'), (.5, '#ffc47e'), (1, '#f59a5c')))
s.path(sm([(x, y + 5) for x, y in FLR]), stroke='#d9764f', sw=11); s.path(sm([(x, y + 14) for x, y in FLR]), stroke='#ffeec2', sw=5)
r = random.Random(77); d, e_ = '', ''
for _ in range(46): x, y = r.uniform(0, 1690), r.uniform(2116, 2196); l = r.uniform(20, 70); d += f'M{P(x, y)}q{P(l*.5, r.uniform(-4, 4), l, r.uniform(-2, 3))}'
for _ in range(34): x, y = r.uniform(0, 1690), r.uniform(2112, 2196); l = r.uniform(16, 50); e_ += f'M{P(x, y)}q{P(l*.5, r.uniform(-4, 4), l, r.uniform(-2, 3))}'
s.path(d, stroke='#e58a55', sw=4.6, opacity=.8); s.path(e_, stroke='#fff0c8', sw=4.2, opacity=.9)
def stone(x, y, w, h, c=('#ffb27a', '#e2774f', '#a34150')):
    s.ellipse(x + w * .05, y, w * .56, h * .24, '#b9583f', opacity=.55); s.path(sm([(x - w * .5, y - h * .1), (x - w * .4, y - h * .66), (x - w * .06, y - h), (x + w * .34, y - h * .76), (x + w * .5, y - h * .2), (x + w * .3, y + h * .08), (x - w * .3, y + h * .08)], True), c[1])
    s.path(sm([(x - w * .47, y - h * .2), (x - w * .4, y - h * .68), (x - w * .06, y - h), (x + w * .32, y - h * .78), (x + w * .1, y - h * .56), (x - w * .2, y - h * .44)], True), c[0]); s.path(pg([(x + w * .20, y - h * .62), (x + w * .40, y - h * .66), (x + w * .5, y - h * .18), (x + w * .3, y + h * .06), (x + w * .16, y + h * .02)]), c[2])
for a in ((40, 2098, 60, 34), (92, 2106, 40, 22), (520, 2106, 46, 24), (706, 2100, 34, 18), (1196, 2110, 44, 24), (1246, 2114, 30, 16), (1690, 2112, 70, 40)): stone(*a)

# ------------------------------------------------------------------ Chip the fossil hunter
CX, CY, CS = 1446, 1886, 290
def chip_digs(x, y, size):
    k = size / 200; col = '#18b7b4'; dk = darken(col, .14)
    s.ellipse(x + 10, y + 191 * k, 136 * k, 13 * k, '#b9583f', opacity=.6)
    with s.at(x, y, k):                                  # ribbons of the hat band, blown downwind behind the head
        s.path(taper([(62, -120), (104, -140), (134, -126), (168, -146)], [12, 24, 22, 5], 12), '#a51d3c'); s.path(taper([(62, -114), (100, -122), (130, -104), (160, -112)], [12, 22, 20, 5], 12), '#d7263d')
    s.chip(x, y, size, mood='joy', color=col, arms=False, shadow=False, look=(-10, 4), shoes='#8a4b2a')
    with s.at(x, y, k):
        for sg in (-1, 1):                               # boots
            with s.at(0, 0, 1, 0, flip=sg < 0):
                s.path('M17 122H67V158C78 162 92 168 96 176V184H17Z', '#c97a34'); s.path('M50 122H67V158C78 162 92 168 96 176V184H62C64 168 52 160 50 146Z', '#94502c'); s.rect(12, 114, 60, 15, '#ffe2a3', r=7); s.rect(48, 114, 24, 15, '#e2ae6a', r=7)
                s.path('M14 180H98V190A5 5 0 0 1 93 195H60V190H46V195H19A5 5 0 0 1 14 190Z', '#4a2140'); s.path('M36 136L54 142M36 148L54 154M54 136L36 142', stroke='#ff5a4d', sw=5)
        # tool belt with pouch, brushes and rock hammer
        s.path('M-99 50Q0 74 99 50L96 74Q0 98 -96 74Z', '#7a3b2a'); s.path('M-99 50Q0 74 99 50L98.4 55Q0 79 -98.4 55Z', '#b9683f'); s.rect(-15, 60, 30, 26, '#ffc42e', r=5); s.rect(-8, 66, 16, 14, '#7a3b2a', r=3)
        s.path('M-90 54H-48L-51 92C-58 100 -80 100 -87 92Z', '#a3563a'); s.path('M-90 54H-48L-49 72C-60 82 -78 82 -89 72Z', '#d08450'); s.circle(-69, 76, 4.4, '#ffc42e')
        with s.at(70, 70, 1, 8): s.path('M-5 -14H5L7 74A6 6 0 0 1 -7 74Z', '#2f6fd6'); s.path('M1 -14H5L7 74A6 6 0 0 1 0 80Z', '#1f4a9e'); s.path('M-28 -22C-14 -34 0 -32 10 -30H26V-12H8L6 -8H-6L-8 -14C-14 -18 -22 -20 -28 -22Z', '#dfe6fb'); s.path('M-28 -22C-14 -18 0 -20 26 -20V-12H8L6 -8H-6L-8 -14C-14 -18 -22 -20 -28 -22Z', '#9aa6d8'); s.rect(-13, -3, 26, 15, '#d08450', r=3)
        # hat
        s.path('M-152 -138C-150 -112 -112 -92 -60 -82C0 -72 70 -74 112 -86C138 -94 150 -106 152 -120C120 -112 60 -106 0 -106C-60 -108 -120 -118 -152 -138Z', '#c98444'); s.path('M-152 -138C-140 -124 -108 -108 -60 -98C0 -88 70 -90 112 -100C134 -106 146 -112 152 -120C126 -122 60 -118 0 -118C-60 -118 -122 -124 -152 -138Z', '#ffe7b0')
        s.path('M-70 -104C-80 -156 -66 -204 -36 -206C-18 -207 -8 -194 4 -194C16 -194 28 -204 44 -200C72 -192 82 -150 76 -102C40 -90 -34 -90 -70 -104Z', '#fff0c6'); s.path('M34 -201C72 -198 82 -150 76 -102C64 -98 50 -95 36 -94C52 -130 52 -170 34 -201Z', '#e5b06a'); s.path('M-8 -196C-6 -180 -2 -170 4 -162C10 -170 14 -180 15 -194', stroke='#d99a52', sw=5); s.path('M-58 -190C-66 -176 -68 -160 -68 -146', stroke='#ffffff', sw=6)
        s.path('M-73 -128C-34 -114 40 -114 78 -127L76 -102C40 -90 -34 -90 -70 -104Z', '#e8304a'); s.path('M48 -118C58 -120 68 -123 78 -127L76 -102C66 -99 56 -97 44 -96Z', '#b01f40')
        s.path(''.join(ball(a, b, 3.4) for a, b in ((-56, -112), (-38, -103), (-30, -114), (-14, -101), (-4, -111), (12, -100), (24, -111), (38, -102), (54, -112), (64, -104))), '#fff3dc')
        # right hand holds the hat in the wind
        s.path('M96 18C166 10 176 -50 134 -98', stroke=dk, sw=17); s.path('M101 15C158 4 168 -46 136 -88', stroke=lighten(col, .25), sw=4)
        s.circle(130, -104, 17, '#ffffff'); s.path('M124 -87.5a17 17 0 0 0 22.5 -14', stroke='#d9d3ee', sw=5); s.path('M118 -114q8 -4 14 0M116 -105q8 -3 13 0', stroke='#d9d3ee', sw=3.6)
    # left hand: the brush on the teeth
    hx, hy = 1242, 1922
    s.path(f'M{P(x-96*k, y+18*k)}C{P(x-120*k, y+84*k, hx-10, hy+66, hx+4, hy+6)}', stroke=dk, sw=17 * k); s.path(f'M{P(x-100*k, y+24*k)}C{P(x-120*k, y+76*k, hx+2, hy+54, hx+8, hy+14)}', stroke=lighten(col, .25), sw=4 * k)
    with s.at(1172, 1894, 1.0, 21):
        s.path('M52 -13C84 -16 116 -11 148 -9C160 -8 160 9 148 10C116 12 84 16 52 13Z', '#f2542d'); s.path('M52 4C84 6 116 4 157 2C156 7 153 10 148 10C116 12 84 16 52 13Z', '#b5323a'); s.circle(144, .5, 4, '#7a1f3a')
        s.rect(34, -23, 24, 46, '#dfe6fb', r=3); s.rect(34, 6, 24, 17, '#9aa6d8', r=3); s.path('M42 -23V23M50 -23V23', stroke='#7a86bd', sw=2.6)
        s.path('M36 -22L-4 -27L-12 -20L-6 -14L-15 -8L-8 -2L-16 4L-8 10L-13 16L-5 20L-6 26L36 22Z', '#5b2f4d'); s.path('M36 -22L-4 -27L-12 -20L-6 -14L-15 -8L-8 -2L36 -2Z', '#8a5068'); s.path('M32 -12L4 -15M32 -3L-2 -4M32 8L2 9M32 16L6 18', stroke='#3f1c3a', sw=3)
    s.circle(hx, hy, 17 * k, '#ffffff'); s.path(f'M{P(hx-6*k, hy+16.5*k)}a{P(17*k, 17*k)} 0 0 0 {P(22.5*k, -14*k)}', stroke='#d9d3ee', sw=5 * k); s.path(f'M{P(hx-14, hy-14)}q{P(8, -5, 16, -1)}M{P(hx-17, hy-2)}q{P(8, -5, 16, -1)}', stroke='#d9d3ee', sw=5)
    # dust that the brush sets free
    for a, b, c, o in ((1124, 1936, 9, 1), (1106, 1950, 6, 1), (1138, 1954, 5, 1), (1090, 1934, 4.6, 1), (1118, 1968, 4, 1), (1150, 1972, 4, 1)): s.circle(a, b, c, '#ffd9a0')
chip_digs(CX, CY, CS)

# ------------------------------------------------------------------ a student frees the foot with a small brush
def digger(x, y, k):
    J, JD, SH, SD, SKN, SKD, HR = '#34479f', '#25306f', '#ffc83a', '#e8952a', '#a8693f', '#84492f', '#2c1531'
    with s.at(x, y, k):
        s.ellipse(8, 0, 112, 12, '#b9583f', opacity=.55)
        s.path('M34 -126Q82 -112 104 -62', stroke=SKD, sw=13); s.circle(105, -58, 8.6, SKD)                 # far arm leans on the rock
        s.path('M-92 -22C-98 -6 -92 0 -80 0H-34L-30 -20L-62 -32Z', '#8a4b2a'); s.path('M-92 -6C-90 0 -86 0 -80 0H-34L-33 -8H-90Z', '#4a2140')   # boot, shin, thigh
        s.path('M-52 -34C-30 -38 20 -40 58 -36C76 -32 78 -4 58 0H-44C-52 -8 -56 -24 -52 -34Z', JD); s.path('M-50 -70C-56 -46 -40 -30 -20 -28C10 -24 40 -20 62 -14C78 -16 80 -40 62 -48C40 -58 14 -66 0 -84Z', J); s.path('M-34 -60C-20 -44 20 -40 56 -34', stroke='#5a70d0', sw=5)
        s.path('M-52 -66C-54 -96 -40 -126 -14 -146C4 -156 34 -152 42 -132C44 -112 30 -86 10 -62C-10 -54 -36 -56 -52 -66Z', SH); s.path('M42 -132C44 -112 30 -86 10 -62C-10 -54 -36 -56 -52 -66C-20 -66 6 -84 18 -112C24 -126 24 -142 18 -152C32 -152 40 -146 42 -132Z', SD); s.path('M-50 -70C-34 -60 -10 -60 6 -68L10 -60C-8 -50 -38 -50 -52 -62Z', '#7a3b2a')
        s.rect(16, -166, 18, 22, SKD, r=6)
        s.path('M4 -190C-14 -178 -22 -158 -20 -140C-20 -126 -30 -116 -26 -104C-14 -106 -6 -118 -6 -132C-6 -150 4 -164 16 -172Z', HR); s.path('M-22 -146L-6 -140M-21 -130L-8 -126', stroke='#5a2f5a', sw=4); s.path('M-24 -112L-12 -108', stroke='#ff5a4d', sw=7)
        s.path('M8 -188C10 -208 44 -212 56 -194C60 -186 60 -178 66 -170C66 -166 62 -165 60 -164C60 -154 54 -146 42 -146C24 -146 8 -160 8 -188Z', SKN); s.path('M8 -188C6 -204 26 -212 40 -208C28 -200 22 -186 22 -168C14 -172 8 -180 8 -188Z', HR); s.ellipse(48, -180, 3.8, 5.2, NIGHT); s.path('M43 -191q6 -4 11 0', stroke=HR, sw=3.4); s.path('M45 -160q6 4 11 0', stroke='#5b1f33', sw=3.4); s.ellipse(38, -168, 6, 4, '#e08a6a', opacity=.8)
        s.path('M-26 -186C-10 -200 60 -214 92 -200C96 -196 90 -190 82 -190C50 -192 10 -186 -16 -176C-28 -174 -34 -180 -26 -186Z', '#d9965a'); s.path('M-26 -190C-10 -204 60 -216 92 -202C70 -200 10 -194 -16 -182C-28 -178 -34 -184 -26 -190Z', '#fff0c6')
        s.path('M0 -196C0 -226 14 -238 32 -238C52 -240 64 -226 66 -205C46 -206 18 -202 0 -196Z', '#fff0c6'); s.path('M42 -239C56 -236 64 -224 66 -205L48 -205C52 -218 50 -230 42 -239Z', '#e5b06a'); s.path('M0 -204C18 -211 46 -214 65 -213L66 -204C46 -206 18 -202 0 -195Z', '#2fb59a')
        s.path('M112 -82L134 -92', stroke='#ff5a4d', sw=8); s.path('M132 -98L152 -104L148 -86L136 -84Z', '#5b2f4d')
        s.path('M4 -136C0 -120 20 -98 42 -86L58 -98C44 -110 38 -124 34 -136C28 -148 8 -148 4 -136Z', '#ffdb70'); s.path('M46 -92Q70 -74 110 -82', stroke=SKN, sw=13); s.circle(112, -82, 9.4, SKN); s.path('M107 -89q7 -2 12 2', stroke=SKD, sw=3)
digger(204, 2146, .98)

# ------------------------------------------------------------------ gear on the floor: plaster jacket, scale bar, bucket
def jacket(x, y, k):
    """a bone packed in plaster and cloth for the trip to the museum"""
    with s.at(x, y, k):
        s.ellipse(6, 2, 124, 13, '#b9583f', opacity=.55); s.path(rc(-104, -10, 200, 10) + rc(-84, -4, 22, 10) + rc(54, -4, 22, 10), '#8f4c33'); s.path(rc(-104, -10, 200, 4), '#d08a55')
        d = 'M-98 -14C-108 -40 -88 -62 -62 -60C-48 -72 -22 -66 -8 -62C16 -72 44 -72 62 -58C88 -58 102 -36 92 -12C60 -6 -60 -6 -98 -14Z'; s.path(d, '#fff8ec'); cp = s.clip(f'<path d="{d}"/>')
        s.raw(f'<g clip-path="{cp}">'); s.path('M-110 -20C-60 -26 20 -18 58 -34C80 -42 88 -50 90 -66L120 -60V0H-110Z', '#dcc6dc'); s.path('M-60 -80L-42 0M-30 -80L-14 0M52 -80L36 0', stroke='#cbb1cf', sw=5); s.path('M-10 -80L10 0L30 0L8 -80Z', '#efd3a8'); s.path('M2 -80L22 0L30 0L10 -80Z', '#d3a878'); s.raw('</g>'); s.path('M-82 -46C-76 -52 -68 -54 -60 -53', stroke='#ffffff', sw=6)
jacket(664, 2152, .92)
with s.at(934, 2066, 1, 1.2):
    s.rect(0, 0, 176, 15, '#fff8ec', r=2); s.path(''.join(rc(i * 44, 0, 22, 7.5) + rc(22 + i * 44, 7.5, 22, 7.5) for i in range(4)), NIGHT)
def bucket(x, y, k):
    with s.at(x, y, k):
        s.ellipse(8, 0, 46, 8, '#b9583f', opacity=.55); s.path('M-18 -58L-26 -98M-2 -58L0 -104M14 -58L24 -94', stroke='#ffd98e', sw=8); s.path('M-28 -92l-4 -22M0 -98v-24M26 -88l7 -20', stroke='#5b2f4d', sw=13)
        s.path('M-36 -60H36L28 0Q0 6 -28 0Z', '#e8304a'); s.path('M12 -60H36L28 0Q20 3 10 4Z', '#a51d3c'); s.path('M-37 -62A37 8 0 0 0 37 -62L36 -54A36 8 0 0 1 -36 -54Z', '#ff8a7a'); s.path('M-34 -50C-40 -20 40 -20 34 -50', stroke='#ffd3c4', sw=4); s.path('M-26 -40L-22 -10', stroke='#ff7a78', sw=6)
bucket(396, 2186, .80)

# ------------------------------------------------------------------ the short-horned lizard, a tiny cousin in looks, meets the big one
def lizard(x, y, k):
    A, AS, AL, BR, CR = '#efb45f', '#c9793f', '#ffdf9a', '#a8492f', '#fff0cf'
    with s.at(x, y, k):
        s.path(taper([(-44, -20), (-84, -16), (-116, -4), (-140, -8)], [34, 20, 11, 3], 12), AS); s.path('M-70 -28l-4 -9l10 5M-90 -20l-5 -8l10 4M-108 -12l-6 -6l10 2', AS, AS, 2)
        for p, w in (([(26, -14), (44, -6), (52, 4)], [15, 12, 8]), ([(-30, -14), (-14, -4), (-22, 4)], [22, 15, 9])): s.path(taper(p, w, 7), AS)
        body = 'M-66 -20C-64 -52 -28 -70 8 -66C38 -64 58 -48 62 -34C64 -16 46 0 10 3C-28 6 -62 2 -66 -20Z'
        s.path(''.join(f'M{P(a-8, b+4)}L{P(a-5, b-10)}L{P(a+6, b+2)}Z' for a, b in ((-60, -36), (-50, -48), (-36, -57), (-20, -63), (-4, -66), (12, -66), (28, -62), (42, -55))), BR)
        s.path(body, A); cp = s.clip(f'<path d="{body}"/>'); s.raw(f'<g clip-path="{cp}">'); s.path('M-70 -14C-40 -2 30 -6 66 -30V10H-70Z', CR); s.path('M-70 -20C-40 -8 30 -12 66 -36V-28C30 -4 -40 0 -70 -12Z', AS)
        s.path('M-44 -66L-34 -40L-46 -24L-56 -40ZM-14 -72L-4 -44L-16 -24L-28 -46ZM16 -70L26 -46L16 -26L4 -46Z', BR); s.path('M-44 -54L-38 -40L-46 -31L-51 -40ZM-14 -58L-9 -44L-16 -33L-22 -45ZM16 -58L21 -46L16 -35L10 -46Z', '#ffe9ae'); s.raw('</g>'); s.path('M-52 -44C-38 -58 -14 -62 8 -61', stroke=AL, sw=5)
        s.path(''.join(f'M{P(a-6, b)}L{P(a-3, b+9)}L{P(a+6, b-1)}Z' for a, b in ((-52, -8), (-36, -4), (-18, -2), (0, -2), (18, -4), (36, -10))), AS)
        s.path(taper([(40, -18), (58, -6), (74, 3)], [16, 13, 9], 7), A); s.path('M70 3l12 3M70 5l9 6M-26 5l-11 4M-26 5l-6 6M48 5l10 5', stroke=AS, sw=4.6)
        s.path('M52 -56L34 -72L46 -46ZM60 -64L50 -84L70 -66ZM46 -44L26 -52L44 -32Z', BR); s.path('M42 -40C44 -62 66 -74 86 -66C104 -60 114 -48 112 -38C108 -28 88 -20 66 -20C50 -20 42 -28 42 -40Z', A); s.path('M44 -30C60 -28 90 -30 112 -40C110 -28 88 -20 66 -20C54 -20 46 -24 44 -30Z', CR); s.path('M58 -30C76 -28 96 -31 110 -39', stroke=BR, sw=3.8); s.path('M66 -62C74 -68 86 -66 94 -60', stroke=AL, sw=5)
        s.circle(80, -48, 9.6, '#ffffff'); s.circle(82, -50, 6.8, NIGHT); s.circle(80, -53, 2.4, '#ffffff'); s.path('M68 -56C74 -62 86 -62 92 -56', stroke=BR, sw=4.6); s.circle(106, -46, 2, BR)
s.ellipse(1010, 2186, 150, 13, '#b9583f', opacity=.5)
s.path(slab([(872, 2176), (900, 2160), (1100, 2158), (1142, 2172), (1132, 2212), (884, 2212)], 14, 2), '#e2774f'); s.path(slab([(872, 2176), (900, 2160), (1100, 2158), (1142, 2172), (1100, 2184), (900, 2184)], 10, 1), '#ffc48a'); s.path('M960 2186l8 16M1070 2185l-6 18', stroke='#a34150', sw=4)
lizard(986, 2170, 1.0)

# ------------------------------------------------------------------ plants along the bottom edge
def cactus(x, y, k):
    """plains prickly pear in bloom"""
    with s.at(x, y, k):
        q = random.Random(5)
        for a, b, w, h, t in ((-56, -34, 30, 38, -24), (58, -32, 30, 38, 26), (-24, -82, 26, 33, -14), (32, -78, 25, 32, 16), (0, -34, 36, 44, 0)):
            with s.at(a, b, 1, t):
                s.ellipse(0, 0, w, h, '#1f8a72'); s.path(f'M{P(-w, 0)}A{P(w, h)} 0 0 1 {P(w*.5, -h*.86)}A{P(w*1.25, h*1.2)} 0 0 0 {P(-w*.56, h*.82)}A{P(w, h)} 0 0 1 {P(-w, 0)}Z', '#45b98a')
                s.path(''.join(f'M{P(u*w, v*h)}l{P(-5, -8)}M{P(u*w, v*h)}l{P(5, -8)}M{P(u*w, v*h)}v-10' for u, v in ((-.5, -.2), (0, -.55), (.45, -.15), (-.1, .1), (-.4, .5), (.35, .5))), stroke='#fff3c8', sw=2.6)
        for a, b, t, c in ((-34, -118, -14, '#ffd23f'), (40, -112, 16, '#ff7ab0'), (78, -70, 40, '#ffd23f')):
            with s.at(a, b, 1, t): s.path('M-14 -2C-22 -18 -14 -24 -8 -20C-6 -30 6 -30 8 -20C14 -24 22 -18 14 -2C8 6 -8 6 -14 -2Z', c); s.path('M4 -26C8 -26 8 -22 8 -20C14 -24 22 -18 14 -2C10 3 4 4 0 4C6 -4 8 -14 4 -26Z', mix(c, '#e8304a', .3)); s.path('M-4 -6v-8M0 -6v-10M4 -6v-8', stroke='#fff8e2', sw=3)
s.raw(use(SG[1], 44, 2206, 1.55)); s.raw(use(BF[2], 104, 2210, .95) + use(BF[0], 20, 2214, .86)); cactus(530, 2212, .84)
s.raw(use(SG[0], 1668, 2208, 1.45, flip=True)); s.raw(use(BF[0], 1622, 2212, .92) + use(BF[2], 1690, 2214, .98) + use(BF[1], 782, 2216, .74) + use(BF[0], 1218, 2214, .74))
grass([(6, 2206, 9), (86, 2208, 8), (150, 2210, 7), (270, 2210, 5), (440, 2210, 6), (600, 2210, 6), (800, 2210, 7), (850, 2212, 5), (1160, 2210, 6), (1240, 2212, 6), (1600, 2210, 7), (1640, 2210, 8), (1700, 2208, 8)], 33, WHEAT, (34, 74))
s.save('/home/user/sky-book/art/open-wyoming.svg')
