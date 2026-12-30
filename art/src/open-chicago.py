import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('chicago')
s = Scene('open-chicago', u.palette, w=1700, h=2200, title=u.name.replace('\n', ' ') + ' under its GPU sky',
          desc='A winter dawn in Hyde Park, cut open like a cake. Above the snow stand gray Gothic towers with red roofs, a massive, blocky library and a glowing glass dome like a soap bubble, while bright green wild parakeets sit in a bare tree. '
               'Under the snow, turtles and a chipmunk sleep, and Chip, in a hard hat and a striped scarf, rides a robot crane through the deep book vault below the dome and holds up the book that a reader upstairs has asked for.')
# View: from Ellis Avenue to the southeast, over the Mansueto Library. The skyline follows the compass, from left to right: Regenstein Library (east), Mitchell Tower,
# the tower of Rockefeller Chapel behind the red roofs of Hull Court, the two towers of Harper Library (south). In late December the sun comes up between the first two towers.
# Botany Pond has been moved to the front. The ground is cut open at CUT: the book vault with its robot cranes really lies under the dome. Sizes are storybook sizes.
# Everything below the sky uses its own dice, so the landscape stays the same when the rank or the counts change.
CUT = 1545

# ------------------------------------------------------------------ small helpers
def sm(p, close=False):
    """smooth curve through points"""
    n = len(p); d = f'M{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n if close else n - 1):
        a = p[(i - 1) % n] if close or i else p[i]; b = p[i]; c = p[(i + 1) % n]; e = p[(i + 2) % n] if close or i + 2 < n else c
        d += f'C{f1(b[0]+(c[0]-a[0])/6)} {f1(b[1]+(c[1]-a[1])/6)} {f1(c[0]-(e[0]-b[0])/6)} {f1(c[1]-(e[1]-b[1])/6)} {f1(c[0])} {f1(c[1])}'
    return d + ('Z' if close else '')
def rel(a, b): t = f1(b); return f1(a) + ('' if t[0] == '-' else ' ') + t
def P(*pts):
    """closed polygon, written in short relative steps"""
    x, y = round(pts[0][0], 1), round(pts[0][1], 1); q = []
    for a, b in pts[1:]: a, b = round(a, 1), round(b, 1); q.append(rel(a - x, b - y)); x, y = a, b
    return f'M{rel(round(pts[0][0], 1), round(pts[0][1], 1))}l' + ' '.join(q).replace(' -', '-') + 'Z'
def B(x, y, w, h): return f'M{rel(x, y)}h{f1(w)}v{f1(h)}h{f1(-w)}Z'
def ball(x, y, r): return f'M{rel(x-r, y)}a{f1(r)} {f1(r)} 0 1 0 {f1(2*r)} 0a{f1(r)} {f1(r)} 0 1 0 {f1(-2*r)} 0Z'
def L(*pts): return 'M' + 'L'.join(rel(x, y) for x, y in pts)
def lan(x, top, bot, r):
    """pointed Gothic window: half width r"""
    sy = top + 1.6 * r; return f'M{rel(x-r, bot)}V{f1(sy)}A{f1(1.9*r)} {f1(1.9*r)} 0 0 1 {rel(x, top)}A{f1(1.9*r)} {f1(1.9*r)} 0 0 1 {rel(x+r, sy)}V{f1(bot)}Z'
def alpha(y0, y1, stops, x0=0, x1=0):
    """gradient in page units with free stops [(share, colour, opacity)]"""
    i = s._id(); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x0)}" y1="{f1(y0)}" x2="{f1(x1)}" y2="{f1(y1)}">' + ''.join(f'<stop offset="{f1(t*100)}%" stop-color="{c}"' + (f' stop-opacity="{o}"' if o < 1 else '') + '/>' for t, c, o in stops) + '</linearGradient>'); return f'url(#{i})'
@contextlib.contextmanager
def clipped(d):
    s.raw(f'<g clip-path="{s.clip(chr(60)+"path d="+chr(34)+d+chr(34)+"/>")}">'); yield; s.raw('</g>')

def leaf(x, y, k, rot, col, rib):
    """a ginkgo leaf, like those of the old trees on campus"""
    with s.at(x, y, k, rot): s.path('M0 22Q-3 6 -24 -4Q-30 -22 -16 -30Q-8 -34 -1.6 -26L0 -14L1.6 -26Q8 -34 16 -30Q30 -22 24 -4Q3 6 0 22Z', col); s.path('M0 40Q-2 28 0 18M0 16Q-6 -4 -16 -16M0 16Q-4 -6 -7 -20M0 16Q4 -6 7 -20M0 16Q6 -4 16 -16', stroke=rib, sw=2.6)

# ------------------------------------------------------------------ colours
ST0, ST1, ST2, ST3, ST4, ST5 = '#fff4fb', '#e9d9f6', '#c9b3e6', '#9d82cb', '#7259a6', '#4d3480'      # gray limestone in the violet light before sunrise
RF0, RF1, RF2, RF3, RF4 = '#ffa184', '#f7685f', '#d23f62', '#982a62', '#6a1d56'                        # red clay tiles
GL, GO, AM, OR = '#fff3bf', '#ffd65c', '#ffb02e', '#ff8438'                                              # lamp light
SN0, SN1, SN2, SN3, SN4 = '#ffffff', '#fdeaf8', '#efcfef', '#cfa4e3', '#a27dd0'                          # snow
PL0, PL1, PL2, PL3 = '#240a34', '#3a1250', '#5a2170', '#7d3a94'                                          # bare trees, iron

# ------------------------------------------------------------------ sky, stars, title
KEY = [(0, '#1c0736'), (300, '#320c58'), (640, '#57157e'), (880, '#7c1c98'), (1020, '#9c29a6'), (1110, '#bd3aac'), (1180, '#df57ab'), (1245, '#fb7f9f'), (1310, '#ffa58a'), (1380, '#ffc97e'), (1450, '#ffe39a'), (2210, '#ffe39a')]
def at_y(y):
    for (a, p), (b, q) in zip(KEY, KEY[1:]):
        if y <= b: return mix(p, q, max(0, (y - a) / (b - a)))
    return KEY[-1][1]
MX, MT = 622, 912                       # Mitchell Tower: centre and top
SKY = [(0, 1085), (536, 1085), (538, 890), (706, 890), (708, 1036), (842, 1036), (844, 938), (968, 938), (970, 1064), (1100, 1064), (1102, 1010), (1246, 1010), (1248, 970), (1700, 970)]
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=[at_y(k * 2204 / 64 - 2) for k in range(65)])

# the wind off Lake Michigan: big paper curls, slipped in behind the stars. No dots, so nothing here can be taken for a star
behind = []
def sample(pts, m=14):
    out = []
    for i in range(len(pts) - 1):
        a = pts[i - 1] if i else pts[i]; b = pts[i]; c = pts[i + 1]; e = pts[i + 2] if i + 2 < len(pts) else c
        for k in range(m):
            t = k / m; out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * t ** 3) for j in (0, 1)))
    return out + [pts[-1]]
def curl(pts, R, turns, side, w, col, op):
    """a gust: runs through pts, then rolls up into a spiral of radius R. side 1 rolls down, -1 rolls up"""
    line = sample(pts, 4); (x0, y0), (x, y) = line[-2], line[-1]; a = math.atan2(y - y0, x - x0); full = 2 * math.pi * turns; th = 0; q = 0
    while th < full:
        ds = R * (.30 - .20 * th / full); q += ds; m = min(1, q / (1.5 * R)); bend = m * m * (3 - 2 * m) / R * (1 + 2.9 * (th / full) ** 1.4); th += bend * ds; a += side * bend * ds; x += ds * math.cos(a); y += ds * math.sin(a); line.append((x, y))
    up, dn = [], []; N = len(line) - 1
    for i, (x, y) in enumerate(line):
        a, b = line[max(0, i - 1)], line[min(N, i + 1)]; q = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; nx, ny = (b[1] - a[1]) / q, -(b[0] - a[0]) / q; t = i / N; h = w * min(1, (t / .30) ** .8) * (1 - .86 * max(0, (t - .42) / .58) ** 1.1)
        up.append((x + nx * h, y + ny * h)); dn.append((x - nx * h, y - ny * h))
    behind.append(f'<path d="{sm(up + dn[::-1], True)}" fill="{col}" opacity="{op}"/>')
curl([(-60, 700), (180, 640), (470, 690), (800, 760), (1090, 706), (1240, 660)], 112, 1.5, 1, 34, '#d45be0', .22)
curl([(-60, 800), (230, 745), (560, 800), (840, 850), (1010, 822)], 72, 1.4, 1, 22, '#ff7ad0', .17)
curl([(-60, 912), (120, 906), (260, 886), (330, 866)], 56, 1.35, -1, 18, '#ff8fd6', .20)
curl([(560, 610), (800, 560), (1050, 590), (1250, 540), (1360, 502)], 82, 1.4, -1, 22, '#a548e8', .24)
curl([(900, 905), (1160, 945), (1400, 920), (1520, 884)], 60, 1.35, -1, 20, '#ff86cf', .20)
curl([(-60, 590), (40, 566), (130, 566), (200, 580)], 50, 1.35, 1, 16, '#a548e8', .26)
# the glow before sunrise, between Mitchell Tower and Rockefeller Chapel
for r, c, o in ((590, '#ff5fa8', .09), (460, '#ff6d9c', .12), (345, '#ff8a86', .16), (240, '#ffae74', .52), (176, '#ffd98a', .72)): behind.append(f'<circle cx="772" cy="1330" r="{r}" fill="{c}" opacity="{o}"/>')
s.out[1:1] = behind
# long flat clouds near the horizon, below the lowest star
def streak(x, y, w, h, col, op=1):
    s.path(f'M{f1(x-w/2)} {f1(y)}Q{f1(x-w*.30)} {f1(y-h)} {f1(x-w*.08)} {f1(y-h*.8)}T{f1(x+w*.26)} {f1(y-h*.7)}T{f1(x+w/2)} {f1(y)}Q{f1(x+w*.2)} {f1(y+h*.42)} {f1(x)} {f1(y+h*.3)}T{f1(x-w/2)} {f1(y)}Z', col, opacity=op if op < 1 else None)
for a in ((170, 1128, 420, 20, '#e566b4'), (440, 1160, 330, 16, '#ff8fae'), (1090, 1090, 300, 15, '#c848ac'), (1420, 1140, 420, 18, '#e566b4'), (1040, 1158, 360, 16, '#ff8bab'), (1560, 1216, 380, 17, '#ffb3a0'), (70, 1212, 300, 15, '#ffb5a2')): streak(*a)

# ------------------------------------------------------------------ Gothic details used by all towers
def crenel(x0, x1, y, h, t, col, snow=True, gap=.55):
    """battlement on top of a wall whose top edge is y"""
    n = max(2, round((x1 - x0) / t)); w = (x1 - x0) / (n - 1 + 1 / (1 + gap)) ; m = w / (1 + gap)
    s.path(''.join(B(x0 + i * w, y - h, m, h + .6) for i in range(n)), col)
    if snow: s.path(''.join(f'M{rel(x0+i*w-.8, y-h+1.4)}q{f1(m*.1)} {f1(-h*.34-1.6)} {f1(m*.5+.8)} {f1(-h*.34-1.6)}t{f1(m*.5+.8)} {f1(h*.34+1.6)}Z' for i in range(n)), SN1)
def pinnacle(x, y, h, w, lit, dark, snow=True):
    """slim crocketed spire; y = foot"""
    s.path(P((x - w, y), (x - w, y - h * .34), (x + w, y - h * .34), (x + w, y)), lit); s.path(P((x + w * .15, y), (x + w * .15, y - h * .34), (x + w, y - h * .34), (x + w, y)), dark)
    s.path(P((x - w * 1.25, y - h * .34), (x, y - h), (x + w * 1.25, y - h * .34)), lit); s.path(P((x + w * .1, y - h * .34), (x, y - h), (x + w * 1.25, y - h * .34)), dark)
    d = ''
    for t in (.2, .42, .64): q = w * 1.25 * (1 - t); d += ball(x - q, y - h * (.34 + .66 * t), w * .34) + ball(x + q, y - h * (.34 + .66 * t), w * .34)
    s.path(d + ball(x, y - h, w * .42), mix(lit, dark, .35))
    if snow: s.path(P((x - w * .5, y - h * .74), (x, y - h - 1.5), (x + w * .28, y - h * .84), (x, y - h * .8)), SN0)

# ------------------------------------------------------------------ far away: the tower of Rockefeller Chapel, 72 bells inside
def rockefeller(X, top, k):
    a, b, c, d = '#cfa0d6', '#a975c2', '#8455ac', '#653c94'
    with s.at(X, top, k):
        s.path(P((-60, 300), (-60, 116), (-53, 108), (-53, 62), (-45, 54), (-45, 8), (45, 8), (45, 54), (53, 62), (53, 108), (60, 116), (60, 300)), b)
        s.path(P((-60, 300), (-60, 116), (-53, 108), (-53, 62), (-45, 54), (-45, 8), (-27, 8), (-27, 58), (-33, 66), (-33, 112), (-38, 120), (-38, 300)), a)
        s.path(P((60, 300), (60, 116), (53, 108), (53, 62), (45, 54), (45, 8), (27, 8), (27, 58), (31, 66), (31, 112), (36, 120), (36, 300)), c)
        s.path(B(-27, 8, 54, 6) + B(-28, 45, 56, 4) + B(-34, 125, 68, 4), a)
        for x in (-12, 12):
            s.path(lan(x, 19, 44, 8.4), d); s.path(lan(x, 21, 43, 6.2), GO); s.path(lan(x, 56, 124, 9.4), d); s.path(lan(x, 59, 122, 7), s.grad(GL, GO, OR))
            s.path(''.join(B(x - 7, y, 14, 2.6) for y in range(74, 122, 8)) + B(x - 1, 60, 2, 62) + B(x - .9, 22, 1.8, 21), d)
        s.path(lan(0, 142, 176, 10), d); s.path(lan(0, 145, 176, 7.4), GO); s.path(B(-1, 146, 2, 30), d)
        for x, q, q2 in ((-36, a, b), (36, b, c)):          # eight-sided corner turrets
            s.path(B(x - 11, -8, 22, 22), q); s.path(B(x + 1, -8, 10, 22), q2); s.path(P((x - 13, -7), (x, -23), (x + 13, -7)), q); s.path(P((x, -23), (x + 13, -7), (x + 2, -7)), q2); s.path(P((x - 13, -7), (x, -23), (x + 4, -17), (x - 6, -12)), SN1); s.path(lan(x, -4, 9, 2.6), d)
        crenel(-24, 24, 8, 6, 9, a); s.path('M-53 62l8 -8v5l-6 6ZM-60 116l7 -8v5l-5 6ZM53 62l-8 -8v5l6 6ZM60 116l-7 -8v5l5 6Z', SN1)
rockefeller(906, 968, .92)

# ------------------------------------------------------------------ far away: the two towers of Harper Library and its long reading room
def harper_tower(X, top, k, a, b, c, d):
    with s.at(X, top, k):
        s.rect(-50, 34, 100, 190, b); s.rect(24, 34, 26, 190, c); s.rect(-50, 34, 12, 190, a)
        s.path(B(-54, 32, 108, 6) + B(-52, 48, 104, 3), a)
        crenel(-36, 36, 33, 9, 12, a)
        for x in (-16, 16): pinnacle(x, 33, 34, 3, a, c)
        for x in (-20, 20): s.path(lan(x, 62, 118, 12.5), d); s.path(lan(x, 66, 117, 9.4), s.grad(GL, GO, AM)); s.path(B(x - 1, 68, 2, 50) + B(x - 10, 92, 20, 3.4), d)
        for x, q, q2 in ((-44, a, b), (44, b, c)):
            s.path(B(x - 11, -4, 22, 42), q); s.path(B(x + 1, -4, 10, 42), q2); s.path(P((x - 13, -3), (x - 9, -14), (x, -25), (x + 9, -14), (x + 13, -3)), q); s.path(P((x, -25), (x + 9, -14), (x + 13, -3), (x + 2, -3)), q2)
            s.path(P((x - 12, -6), (x - 9, -14), (x, -27), (x + 6, -18), (x, -15), (x - 5, -9)), SN1); s.path(lan(x - 4, 4, 22, 2.8) + lan(x + 5, 4, 22, 2.8), GO)
HA = ('#d9a4d2', '#b57ac2', '#9059ae', '#6c3f98')
s.path(B(1190, 1118, 200, 150), HA[1]); s.path(B(1190, 1116, 200, 5), HA[0]); crenel(1206, 1380, 1118, 8, 15, HA[0])
harper_tower(1172, 1036, .92, *HA); harper_tower(1398, 1036, .92, *HA)

# ------------------------------------------------------------------ red roofs of Hull Court and its neighbours
def snowline(x0, x1, y, h, seed, col=SN1):
    """snow lying along a ridge, with a scalloped lower edge"""
    r = random.Random(seed); d = f'M{rel(x0, y-3)}'; x = x1; d += f'H{f1(x1)}'; pts = []
    d += f'v{f1(3+h*.4)}'
    while x > x0 + 6: w = min(x - x0, r.uniform(9, 24)); d += f'q{f1(-w*.2)} {f1(h*r.uniform(.3, 1.2))} {f1(-w)} 0'; x -= w
    s.path(d + 'Z', col)
def roof(p, dark=False, step=11, seed=1, snow=9):
    """sloping tiled roof: p = eaves left, ridge left, ridge right, eaves right"""
    (a, y1), (b, y0), (c, _), (e, _) = p; s.path(P(*p), s.grad(RF1, RF2) if not dark else s.grad(RF2, RF3)); n = int((e - a) / step); d = ''
    for i in range(1, n): q = i / n; d += f'M{rel(b+(c-b)*q, y0)}L{rel(a+(e-a)*q, y1)}'
    s.path(d, stroke=RF2 if not dark else RF3, sw=1.5); d = ''
    for j in (.36, .68): d += f'M{rel(b+(a-b)*j, y0+(y1-y0)*j)}H{f1(c+(e-c)*j)}'
    s.path(d, stroke=RF0 if not dark else RF1, sw=1.6, opacity=.75)
    if snow: snowline(b - 2, c + 2, y0, snow, seed); snowline(a, e, y1 - 3, snow * .5, seed + 7)
def chimney(x, y, w, h, n=3):
    s.rect(x - w / 2, y - h, w, h, ST2); s.rect(x + w * .1, y - h, w * .4, h, ST3); s.rect(x - w / 2 - 2, y - h, w + 4, 4, ST1); s.rect(x - w / 2 - 2, y - h - 2.6, w + 4, 3.6, SN1)
    for i in range(n): q = x - w / 2 + (i + .5) * w / n; s.rect(q - 2.4, y - h - 11, 4.8, 9, RF3); s.rect(q - 2.4, y - h - 12.5, 4.8, 2.6, SN1)
def gable(x, top, half, eave, base, win=1, k=1, seed=1):
    """stone gable front with coping, finial and a group of pointed lights"""
    s.path(P((x - half, base), (x - half, eave), (x, top), (x + half, eave), (x + half, base)), ST1); s.path(P((x + half * .34, base), (x + half * .34, top + (eave - top) * .34), (x + half, eave), (x + half, base)), ST2)
    r = random.Random(seed); s.path(''.join(B(x + r.uniform(-.75, .6) * half, r.uniform(eave - 20, base - 8), r.uniform(5, 11), 2.6) for _ in range(int(half * .55))), ST2)
    s.path(P((x - half - 5, eave + 5), (x - half - 5, eave - 5), (x, top - 8), (x + half + 5, eave - 5), (x + half + 5, eave + 5), (x + half - 1, eave + 5), (x, top + 4), (x - half + 1, eave + 5)), ST0); s.path(P((x, top - 8), (x + half + 5, eave - 5), (x + half + 5, eave + 5), (x + half - 1, eave + 5), (x, top + 4)), ST3)
    s.path(P((x - half - 6, eave - 6), (x, top - 13), (x + half + 6, eave - 6), (x + half + 5, eave - 2), (x, top - 5), (x - half - 5, eave - 2)), SN0); pinnacle(x, top - 4, 22 * k, 2.6 * k, ST1, ST3)
    if win:
        w = half * .19
        for i, dx in enumerate((-1, 0, 1)): q = x + dx * w * 2.5; y = eave - (6 if dx else 18) * k; s.path(lan(q, y - 4, y + 52 * k, w + 2.6), ST4); s.path(lan(q, y, y + 51 * k, w), s.grad(GL, GO, AM)); s.path(B(q - w, y + 24 * k, w * 2, 2.4), ST4)
        s.path(ball(x, top + (eave - top) * .47, half * .11), ST4); s.path(ball(x, top + (eave - top) * .47, half * .07), GO); s.rect(x - half * .72, eave + 53 * k, half * 1.44, 3.4, SN1)
def dormer(x, y, w=26, h=34, lit=True):
    """small gabled roof window; y = foot"""
    s.path(P((x - w / 2, y), (x - w / 2, y - h * .52), (x, y - h), (x + w / 2, y - h * .52), (x + w / 2, y)), ST1); s.path(P((x + w * .16, y), (x + w * .16, y - h * .85), (x + w / 2, y - h * .52), (x + w / 2, y)), ST3)
    s.path(P((x - w * .66, y - h * .46), (x, y - h * 1.14), (x + w * .66, y - h * .46), (x + w * .5, y - h * .44), (x, y - h * .92), (x - w * .5, y - h * .44)), SN0); s.path(P((x, y - h * 1.14), (x + w * .66, y - h * .46), (x + w * .5, y - h * .44), (x, y - h * .92)), SN2)
    s.path(B(x - w * .30, y - h * .48, w * .24, h * .42) + B(x + w * .02, y - h * .48, w * .24, h * .42), GO if lit else ST5)
# group C, in front of Harper Library
roof(((1072, 1222), (1098, 1160), (1566, 1160), (1600, 1222)), seed=3); s.path('M1104 1154H1336' + ''.join(f'M{x} 1155Q{x-4.5} 1149 {x} 1142Q{x+4.5} 1149 {x} 1155Z' for x in range(1110, 1336, 13)), PL2, PL2, 1.6)
for x, l in ((1136, 1), (1204, 0), (1272, 1), (1344, 1), (1420, 0), (1492, 1)): dormer(x, 1213, 28, 36, l)
s.rect(1078, 1222, 520, 216, ST2); s.rect(1078, 1222, 520, 4, ST0); s.rect(1078, 1226, 520, 5, ST3)
s.path(''.join(B(x, 1240, 9, 34) + B(x + 12, 1240, 9, 34) for x in range(1096, 1580, 46)), ST4); s.path(''.join(B(x + 1.4, 1242, 6.2, 30) + B(x + 13.4, 1242, 6.2, 30) for i, x in enumerate(range(1096, 1580, 46)) if i % 4 != 2), GO)
chimney(1238, 1172, 22, 46); chimney(1385, 1172, 22, 42); gable(1542, 1106, 48, 1196, 1438, k=.9, seed=9); s.rect(1492, 1286, 100, 4, ST0); s.rect(1492, 1290, 100, 4, ST3); s.path(lan(1523, 1304, 1364, 11) + lan(1557, 1304, 1364, 11), ST4); s.path(lan(1523, 1308, 1363, 8), s.grad(GL, GO, AM)); s.path(lan(1557, 1308, 1363, 8), ST5); s.path(B(1522, 1310, 2, 54) + B(1556, 1310, 2, 54) + B(1515, 1332, 16, 2.2) + B(1549, 1332, 16, 2.2), ST4)
# group B: a tall gable with roofs on both sides
roof(((866, 1206), (884, 1130), (1000, 1130), (1000, 1206)), seed=5); s.rect(862, 1206, 100, 140, ST2); s.rect(862, 1206, 100, 4, ST0); s.rect(862, 1210, 100, 5, ST3)
s.path(''.join(B(x, 1224, 9, 34) + B(x + 12, 1224, 9, 34) for x in (872, 908)), ST4); s.path(''.join(B(x + 1.4, 1226, 6.2, 30) + B(x + 13.4, 1226, 6.2, 30) for x in (872, 908)), GO)
roof(((1040, 1206), (1026, 1130), (1068, 1130), (1090, 1206)), dark=True, seed=6); s.rect(1040, 1206, 50, 120, ST3); s.rect(1040, 1206, 50, 4, ST1)
dormer(912, 1198, 28, 38); chimney(976, 1142, 20, 40, 2); chimney(1066, 1146, 20, 44, 2); gable(1006, 1092, 62, 1204, 1330, seed=4)
# group A: Hutchinson Commons, the dining hall beside the tower
roof(((690, 1226), (704, 1170), (846, 1170), (866, 1226)), seed=8); s.rect(684, 1228, 186, 130, ST1); s.rect(828, 1228, 42, 130, ST2); crenel(686, 868, 1229, 9, 17, ST0); s.rect(684, 1240, 186, 3.4, ST3)
for x in (716, 762, 808, 852): s.path(lan(x, 1250, 1350, 14.5), ST4); s.path(lan(x, 1254, 1350, 11.4), s.grad(GL, GO, AM)); s.path(B(x - 4.6, 1262, 1.8, 90) + B(x + 2.8, 1262, 1.8, 90) + B(x - 11, 1290, 22, 2.4), ST4)
for x in (739, 785, 831): s.rect(x - 4.5, 1236, 9, 120, ST0); s.rect(x + 1.5, 1236, 3, 120, ST3); s.path(P((x - 5.5, 1238), (x, 1226), (x + 5.5, 1238)), SN0)

# ------------------------------------------------------------------ Mitchell Tower, where ten bells hang for change ringing
def mitchell(X, top, k):
    a, b, c, d, e, f = ST0, ST1, ST2, ST3, ST4, ST5; r = random.Random(12)
    with s.at(X, top, k):
        for x, h in ((-25, 62), (27, 58)): pinnacle(x, 76, h, 4.2, c, d)                           # the far side of the crown
        s.rect(-62, 100, 124, 480, b); s.rect(22, 100, 40, 480, c)
        for n, col in ((60, c), (26, d), (24, a)): s.path(''.join(B(x, y, r.uniform(6, 11), 3) for x, y in [(r.uniform(-44, 34), 268 + 6.4 * int(r.uniform(0, 46))) for _ in range(n)] if abs(x) > 14 or not 292 < y < 352), col)
        # pierced parapet with the middle pinnacle
        s.rect(-46, 82, 92, 20, b); s.path(''.join(lan(x, 85, 99, 2.7) for x in (-37, -29.6, -22.2, -14.8, 14.8, 22.2, 29.6, 37)), e); s.path(B(-46, 78, 92, 5) + B(-40, 66, 13, 13) + B(-24, 66, 13, 13) + B(11, 66, 13, 13) + B(27, 66, 13, 13), b); s.path(''.join(ball(x, 72.5, 2.7) for x in (-33.5, -17.5, 17.5, 33.5)), e)
        s.path(''.join(B(x, 62.6, 14, 4.4) for x in (-40.5, -24.5, 10.5, 26.5)), SN0); pinnacle(0, 104, 110, 6.6, b, d)
        # frieze between two string courses
        s.rect(-62, 103, 124, 30, b); s.rect(22, 103, 40, 30, c); s.path(''.join(ball(x, 118, 4.6) for x in range(-36, 40, 12)), d); s.path(''.join(ball(x, 118, 2) for x in range(-36, 40, 12)), a)
        for y in (102, 132, 262, 358, 470): s.rect(-66, y, 132, 5, a); s.rect(22, y, 44, 5, c); s.rect(-66, y + 5, 132, 3, d); s.rect(-60, y - 2.6, 70, 3, SN0)
        # belfry windows, a bell in each
        for x in (-25, 25):
            s.path(lan(x, 147, 252, 17.5), a if x < 0 else b); s.path(lan(x, 151, 252, 14.6), e); s.path(lan(x, 155, 250, 11.6), s.grad(GL, GO, AM, OR))
            s.path(f'M{x-10.6} 220Q{x-7.6} 216 {x-7} 206Q{x-6.4} 194 {x} 193.4Q{x+6.4} 194 {x+7} 206Q{x+7.6} 216 {x+10.6} 220Z' + ball(x, 221.6, 3) + B(x - 11, 184, 22, 3.6) + B(x - 2, 187, 4, 7), PL2); s.path(f'M{x-5} 213Q{x-4.4} 198 {x-1} 196.6', stroke=OR, sw=1.8)
            s.path(B(x - 1, 158, 2, 26) + B(x - 11.6, 231, 23.2, 2.4) + B(x - 11.6, 240, 23.2, 2.2) + B(x - 4.6, 231, 1.9, 20) + B(x + 2.7, 231, 1.9, 20) + f'M{x-11.6} 184L{x} 170L{x+11.6} 184L{x+9.6} 184L{x} 173L{x-9.6} 184Z', e); s.path(P((x - 16, 252), (x + 16, 252), (x + 18.5, 260), (x - 18.5, 260)), SN1)
        s.rect(-4.5, 134, 9, 128, a); s.rect(1, 134, 3.5, 128, d); s.path(P((-5.5, 186), (0, 176), (5.5, 186)), SN0)
        s.path(lan(0, 292, 350, 13.5), a); s.path(lan(0, 296, 350, 11), e); s.path(lan(0, 300, 349, 8), s.grad(GO, AM)); s.path(B(-1, 304, 2, 46) + B(-8, 326, 16, 2.2), e); s.path(lan(0, 388, 452, 12), e); s.path(lan(0, 392, 451, 9), s.grad(GO, AM)); s.path(B(-1, 396, 2, 56), e)
        # the four great corner turrets run all the way up
        for x, q in ((-57, (a, b, c)), (57, (b, c, d))):
            s.rect(x - 13, 8, 26, 560, q[1]); s.rect(x - 13, 8, 8, 560, q[0]); s.rect(x + 5, 8, 8, 560, q[2]); s.path(B(x - 14.5, 40, 29, 4) + B(x - 14.5, 101, 29, 6) + B(x - 14.5, 131, 29, 6) + B(x - 14.5, 199, 29, 4.4) + B(x - 14.5, 261, 29, 6) + B(x - 14.5, 357, 29, 6), q[0]); s.path(''.join(B(x - 13, y, 26, 2.4) for y in (44, 107, 137, 203.4, 267, 363)), q[2] if x < 0 else e)
            s.path(lan(x, 15, 34, 3.4), e); s.path(lan(x, 60, 88, 3.4), e); crenel(x - 14.5, x + 14.5, 9, 8, 9.6, q[0]); s.rect(x - 14.5, 6, 29, 5, q[0])
mitchell(MX, MT, 1)

# ------------------------------------------------------------------ 56th Street runs east to the lake
s.rect(-2, 1322, 330, 120, s.grad('#ffdf9d', '#f7a0b8', '#b57fd8')); s.path(''.join(B(x, y, w, 2.6) for x, y, w in ((6, 1330, 60), (40, 1338, 50), (2, 1346, 34), (62, 1350, 44), (14, 1358, 66))), '#fff2cf')
s.path('M-2 1384Q30 1372 60 1378T120 1372V1450H-2Z', '#8f5fbe')
for x, y, w, h, q in ((84, 1442, 34, 44, 1), (16, 1444, 38, 52, 0), (52, 1448, 34, 40, 1)):
    s.rect(x - w / 2, y - h, w, h, '#d9566a' if q else '#c2476f'); s.rect(x + w * .16, y - h, w * .34, h, '#9c3468'); s.path(P((x - w * .60, y - h + 2), (x, y - h * 1.52), (x + w * .60, y - h + 2)), SN1); s.path(P((x, y - h * 1.52), (x + w * .60, y - h + 2), (x + w * .16, y - h + 2)), SN2)
    s.path(B(x - w * .34, y - h * .80, w * .2, h * .24) + B(x - w * .34, y - h * .40, w * .2, h * .24) + B(x + w * .24, y - h * .80, w * .18, h * .24), GO)

# ------------------------------------------------------------------ Regenstein Library, a stack of blank limestone slabs with slit windows between them
def slabs(x0, x1, top, base, cols, fl, seed, side=16):
    """one block: every slab sits a little higher or lower than its neighbour"""
    r = random.Random(seed); w = (x1 - side - x0) / cols; gap = w * .24; rows = int((base - top) / fl) + 1; s.path(P((x0, top - 3), (x1 - side, top - 3), (x1, top + 8), (x1, base), (x0, base)), '#6b52a6'); lit, dim, face, lo, hi, gr = '', '', '', '', '', ''
    s.path(P((x1 - side, top + 2), (x1, top + 10), (x1, base), (x1 - side, base)), '#8467bb'); s.path(''.join(B(x1 - side, top + 12 + fl * j + fl * .92, side, 4) for j in range(1, rows)), ST4)
    for i in range(cols):
        X = x0 + i * w; o = (5 if i % 2 else -4)
        for j in range(rows):
            y = top + j * fl + (o if j else 0) + (fl * .30 if j else 0); h = fl * (1.30 if j == 0 else 1) + (o if j == 0 else 0) - 3.6
            if y > base: break
            face += B(X, y, w - gap, min(h, base - y)); lo += B(X, y + h, w - gap, 3.8); hi += B(X, y, w - gap, 2.4) + B(X, y, 2.2, h); gr += ''.join(B(X + (w - gap) * t, y + 4, 1.5, h - 8) for t in (.24, .42, .60, .78)); wy = top + (j + 1) * fl - fl * .52; q = B(X + w - gap + 1, wy, gap - 2, fl * .74)
            if r.random() < .34: lit += q
            else: dim += q
    s.path(dim, '#4b3488'); s.path(lit, s.grad(GL, GO, AM)); s.path(face, s.grad('#d3b9ee', '#b298de')); s.path(gr, '#b89ee0'); s.path(hi, '#eadbfa'); s.path(lo, '#5f479c')
    s.path(f'M{rel(x0-3, top+3)}V{f1(top-4)}Q{f1(x0+4)} {f1(top-10)} {f1(x0+30)} {f1(top-9)}T{f1(x0+(x1-x0)*.5)} {f1(top-10)}T{f1(x1-12)} {f1(top-8)}Q{f1(x1+2)} {f1(top-4)} {f1(x1+3)} {f1(top+11)}L{f1(x1-side)} {f1(top+4)}Q{f1(x0+(x1-x0)*.6)} {f1(top+9)} {f1(x0+(x1-x0)*.4)} {f1(top+3)}T{f1(x0-3)} {f1(top+3)}Z', SN1)
slabs(112, 262, 1172, 1446, 4, 50, 3); slabs(244, 420, 1128, 1446, 5, 54, 5); slabs(402, 544, 1192, 1452, 4, 52, 8)

# ------------------------------------------------------------------ snow on the quadrangle
s.path('M-2 1446Q200 1436 420 1444T760 1424T1700 1430V1560H-2Z', s.grad('#ffd9d6', SN1, '#f6d9f3'))
s.path('M-2 1476Q160 1462 330 1470T560 1478Q600 1490 640 1520L560 1560H-2Z', SN1)

def pine(x, y, h, seed=1):
    """evergreen with snow on its left side"""
    w = h * .27; s.rect(x - h * .03, y - h * .12, h * .06, h * .12, PL1)
    for a, b, q in ((.08, .50, 1), (.32, .74, .78), (.56, 1, .54)):
        s.path(P((x - w * q, y - h * a), (x, y - h * b), (x + w * q, y - h * a), (x + w * q * .3, y - h * (a - .035)), (x - w * q * .4, y - h * (a - .03))), '#23a08c'); s.path(P((x, y - h * b), (x + w * q, y - h * a), (x + w * q * .3, y - h * (a - .035)), (x + w * .06, y - h * a)), '#14706f')
        s.path(P((x - w * q, y - h * a), (x, y - h * b), (x + w * q * .22, y - h * (b - .10)), (x - w * q * .10, y - h * (b - .17)), (x - w * q * .30, y - h * (a + .13)), (x - w * q * .52, y - h * (a + .10)), (x - w * q * .62, y - h * (a + .03))), SN1)
def twigs(x, y, a, l, w, d, r, out, top=984, spread=.52, keep=.76):
    """a branch that forks into finer ones; collects strokes by width"""
    b = a + r.uniform(-.22, .22); x1, y1 = x + l * math.cos(b), y + l * math.sin(b)
    if y1 < top: return
    q = r.uniform(-.13, .13) * l; mx, my = (x + x1) / 2 - q * math.sin(b), (y + y1) / 2 + q * math.cos(b); k = max(1.3, round(w * 2) / 2); out[k] = out.get(k, '') + f'M{f1(x)} {f1(y)}Q{f1(mx)} {f1(my)} {f1(x1)} {f1(y1)}'
    if d <= 0: return
    for s_ in ((-1, 1) if r.random() < .78 else (-1, .1, 1)): twigs(x1, y1, a + s_ * spread * r.uniform(.6, 1.15), l * keep * r.uniform(.82, 1.12), w * .64, d - 1, r, out, top, spread, keep)
def bare(x, y, h, seed, col, d=5, w=None, lean=0):
    """a leafless tree; x, y = foot"""
    o = {}; twigs(x, y, -math.pi / 2 + lean, h * .27, w or h * .055, d, random.Random(seed), o)
    for k in sorted(o, reverse=True): s.path(o[k], stroke=col, sw=k)
for a in ((128, 1452, 70), (156, 1454, 52), (560, 1450, 96), (596, 1446, 72), (1612, 1436, 84), (1580, 1430, 62), (1688, 1442, 96)): pine(*a)
bare(44, 1446, 250, 5, '#5a2170', 6, 10, .06); bare(1668, 1440, 150, 9, '#8a4a9e', 5)
s.path('M-4 1456Q14 1434 46 1436T100 1456ZM108 1455Q140 1446 176 1455ZM530 1452Q570 1440 624 1450Z', SN0)
# the shoveled path from Regenstein to the Egg, and long soft shadows
s.path('M196 1450Q300 1470 402 1472T560 1462L566 1470Q470 1486 388 1484T170 1452Z', '#d9b8ea'); s.path('M196 1450Q300 1470 402 1472T560 1462L561 1465Q470 1478 388 1477T190 1451Z', '#c39bdd')
def lamp(x, y, h=104):
    s.circle(x, y - h - 9, 34, '#fff0b0', opacity=.32); s.circle(x, y - h - 9, 23, '#fff0b0', opacity=.45); s.ellipse(x + 3, y, 13, 3.4, SN3); s.path(P((x - 3.4, y), (x - 2.4, y - h), (x + 2.4, y - h), (x + 3.4, y)), '#4d3480'); s.rect(x - 6, y - 9, 12, 9, '#4d3480', r=2); s.rect(x - 6, y - h - 1, 12, 5, '#4d3480', r=2); s.circle(x, y - h - 11, 12, '#fff8dc'); s.path(f'M{x} {y-h-23}a12 12 0 0 1 0 24q7 -12 0 -24Z', '#ffd98a'); s.path(f'M{x-10} {y-h-19}Q{x} {y-h-30} {x+10} {y-h-19}Q{x} {y-h-23} {x-10} {y-h-19}Z', SN0)
lamp(296, 1458, 104)

# ------------------------------------------------------------------ the Mansueto Library, nicknamed "the Egg": a true projection of its shallow glass shell and its grid of ribs
DX, DY, DA, DB, DH, PHI, EL, BETA = 1095, 1450, 518, 305, 216, math.radians(13), math.asin(.16), math.radians(70)
_a, _b, _c = DA / math.sin(BETA), DB / math.sin(BETA), DH / (1 - math.cos(BETA)); _z0 = _c * math.cos(BETA)
def shell(X, Y, z=None):
    """point of the shell over the ground point X, Y: screen x, y, height, and how far it faces us"""
    q = math.hypot(X / DA, Y / DB)
    if q > 1: X, Y = X / q, Y / q
    Z = max(0, _c * math.sqrt(max(0, 1 - (X / _a) ** 2 - (Y / _b) ** 2)) - _z0) if z is None else z
    x1, y1 = X * math.cos(PHI) - Y * math.sin(PHI), X * math.sin(PHI) + Y * math.cos(PHI)
    face = X / _a ** 2 * math.cos(EL) * math.sin(PHI) + Y / _b ** 2 * math.cos(EL) * math.cos(PHI) + (Z + _z0) / _c ** 2 * math.sin(EL)
    return DX + x1, DY + y1 * math.sin(EL) - Z * math.cos(EL), Z, face
def hull(pts):
    pts = sorted(set((round(x, 1), round(y, 1)) for x, y in pts)); lo, up = [], []
    for q in pts:
        while len(lo) > 1 and (lo[-1][0] - lo[-2][0]) * (q[1] - lo[-2][1]) - (lo[-1][1] - lo[-2][1]) * (q[0] - lo[-2][0]) <= 0: lo.pop()
        lo.append(q)
    for q in pts[::-1]:
        while len(up) > 1 and (up[-1][0] - up[-2][0]) * (q[1] - up[-2][1]) - (up[-1][1] - up[-2][1]) * (q[0] - up[-2][0]) <= 0: up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]
def even(pts, n):
    """n points at even steps along a closed outline"""
    q = pts + [pts[0]]; D = [0]
    for a, b in zip(q, q[1:]): D.append(D[-1] + math.dist(a, b))
    out = []; j = 0
    for i in range(n):
        d = D[-1] * i / n
        while D[j + 1] < d: j += 1
        f = (d - D[j]) / ((D[j + 1] - D[j]) or 1); out.append((q[j][0] + (q[j+1][0] - q[j][0]) * f, q[j][1] + (q[j+1][1] - q[j][1]) * f))
    return out
EGG = sm(even(hull([shell(DA * r_ * math.cos(math.radians(a)), DB * r_ * math.sin(math.radians(a)))[:2] for a in range(0, 360, 3) for r_ in [k / 24 for k in range(1, 25)]]), 64), True)
EGGCLIP = s.clip(f'<path d="{EGG}"/>')
@contextlib.contextmanager
def inside(): s.raw(f'<g clip-path="{EGGCLIP}">'); yield; s.raw('</g>')
def foot(extra, z, a0, a1, n=40):
    """points on the oval foot of the shell, widened by extra; angles in screen terms: 0 right, 90 front, 180 left"""
    out = []
    for k in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * k / n); vx, vy = math.cos(t), math.sin(t); gx, gy = vx * math.cos(PHI) + vy * math.sin(PHI), -vx * math.sin(PHI) + vy * math.cos(PHI)
        q = 1 / math.sqrt((gx / (DA + extra)) ** 2 + (gy / (DB + extra)) ** 2); out.append((DX + vx * q, DY + vy * q * math.sin(EL) - z * math.cos(EL)))
    return out
# foot: a wide sloping skirt of pale stone with snow on it
s.path(sm(foot(70, -18, 0, 360, 60)[:-1], True), SN3); s.path(sm(foot(58, -14, 0, 360, 60)[:-1], True), ST0); s.path('M' + 'L'.join(rel(*q) for q in foot(58, -14, -8, 74) + foot(8, 0, 74, -8)) + 'Z', ST2); s.path('M' + 'L'.join(rel(*q) for q in foot(58, -14, 74, 104) + foot(8, 0, 104, 74)) + 'Z', ST1)
s.path(sm(foot(5, 2, 0, 360, 60)[:-1], True), ST4)
def warm(y): return mix('#ff8f7e', '#ffc861', max(0, min(1, (y - 1300) / 90))) if y < 1390 else mix('#ffc861', '#ffe9a6', min(1, (y - 1390) / 60))
FLOOR = 'M' + 'L'.join(rel(*q) for q in foot(-6, 0, 0, 360, 60)) + 'Z'
def dome_back():
    s.path(EGG, alpha(1236, 1512, [(k / 12, warm(1236 + 23 * k), 1) for k in range(13)]))
    with inside():
        s.path('M' + 'L'.join(rel(*q) for q in foot(0, 26, 180, 360, 40) + foot(0, 0, 360, 180, 40)) + 'Z', '#ffb45c')
        d = ''                                                        # ribs on the far side, seen through the glass
        for i in range(1, 20): X = -DA + 2 * DA * i / 20; q = [shell(X, -DB + 2 * DB * k / 60) for k in range(61) if abs(X / DA) < 1 and math.hypot(X / DA, (-DB + 2 * DB * k / 60) / DB) <= 1]; q = [a for a in q if a[3] < 0]; d += L(*[(a[0], a[1]) for a in q[::3]]) if len(q) > 6 else ''
        for j in range(1, 11): Y = -DB + 2 * DB * j / 11; q = [shell(-DA + 2 * DA * k / 80, Y) for k in range(81) if math.hypot((-DA + 2 * DA * k / 80) / DA, Y / DB) <= 1]; q = [a for a in q if a[3] < 0]; d += L(*[(a[0], a[1]) for a in q[::3]]) if len(q) > 6 else ''
        s.path(d, stroke='#f2955a', sw=2.2)
        s.path(FLOOR, s.grad('#ffe08a', '#fff3c9', '#ffe7a8'))
def dome_glass():
    """soap bubble colours high up, clear glass low down where the readers sit"""
    bub = ['#ffd27e', '#ffb59a', '#ff9cc6', '#d79cf4', '#93a6ff', '#55cdf7', '#6fe9e0', '#b4f7dc', '#e4fff4']
    def soap(v): v = max(0, min(.999, v)) * (len(bub) - 1); i = int(v); return mix(bub[i], bub[i + 1], v - i)
    r = random.Random(5); cells = []
    NX, NY = 20, 11
    for i in range(NX):
        for j in range(NY):
            x0, x1, y0, y1 = -DA + 2 * DA * i / NX, -DA + 2 * DA * (i + 1) / NX, -DB + 2 * DB * j / NY, -DB + 2 * DB * (j + 1) / NY; m = 3
            if min(abs(x0), abs(x1)) / DA >= 1 or math.hypot(min(abs(x0), abs(x1)) / DA, min(abs(y0), abs(y1)) / DB) >= 1: continue
            ring_ = [(x0 + (x1 - x0) * k / m, y0) for k in range(m)] + [(x1, y0 + (y1 - y0) * k / m) for k in range(m)] + [(x1 - (x1 - x0) * k / m, y1) for k in range(m)] + [(x0, y1 - (y1 - y0) * k / m) for k in range(m)]
            q = [shell(*a) for a in ring_]; q = [a for a in q if a[3] > -1e-5]
            if len(q) < 4: continue
            cx, cy = sum(a[0] for a in q) / len(q), sum(a[1] for a in q) / len(q); k = max(0, min(1, (1398 - cy) / 84)); k = k * k * (3 - 2 * k)
            if k < .06: continue
            u_ = (cx - DX) / 502; v = (1408 - cy) / 172 * .80 - u_ * .16 + .05 * math.sin(u_ * 7) + r.uniform(-.05, .05); col = mix(soap(v), '#8a3fd6', max(0, u_ - .1) * .34); cells.append((q, mix(warm(cy), col, k)))
    with inside():
        s.raw('<g stroke-width="1.6" stroke-linejoin="round">' + ''.join(f'<path d="{P(*[a[:2] for a in q])}" fill="{c}" stroke="{c}"/>' for q, c in cells) + '</g>')
        d = ''                                                        # ribs on our side
        for i in range(1, NX):
            X = -DA + 2 * DA * i / NX; q = [shell(X, DB * math.sqrt(max(0, 1 - (X / DA) ** 2)) * (-1 + k / 24)) for k in range(49)]; q = [a for a in q if a[3] > -2e-5]; q = q[::4] + ([q[-1]] if q and (len(q) - 1) % 4 else []); d += sm([(a[0], a[1]) for a in q]) if len(q) > 1 else ''
        for j in range(1, NY):
            Y = -DB + 2 * DB * j / NY; q = [shell(DA * math.sqrt(max(0, 1 - (Y / DB) ** 2)) * (-1 + k / 32), Y) for k in range(65)]; q = [a for a in q if a[3] > -2e-5]; q = q[::4] + ([q[-1]] if q and (len(q) - 1) % 4 else []); d += sm([(a[0], a[1]) for a in q]) if len(q) > 1 else ''
        i = s._id('r'); s.defs.append(f'<path id="{i}" d="{d}" fill="none" stroke-linecap="round"/>'); s.raw(f'<use href="#{i}" x="1.5" y="2.2" stroke="#8a4fc0" stroke-width="4.2" opacity=".55"/><use href="#{i}" stroke="#fffaf2" stroke-width="3.2"/>')
        # big soft reflections, as on a soap bubble
        s.path('M632 1410Q700 1312 846 1270Q936 1246 1030 1247Q922 1260 836 1296Q712 1346 632 1410Z', '#ffffff', opacity=.44); s.path('M676 1396Q742 1342 836 1308Q756 1352 690 1404Q680 1406 676 1396Z', '#ffffff', opacity=.34); s.path('M1424 1306Q1510 1344 1552 1404Q1492 1350 1404 1318Z', '#ffffff', opacity=.34)
    s.path(EGG, stroke='#fff6ff', sw=5)
    q = foot(3, 0, 0, 360, 180)[:-1]; i, j = max(range(180), key=lambda n: q[n][0]), min(range(180), key=lambda n: q[n][0]); s.path(sm((q + q)[i:(j if j > i else j + 180) + 1][::6]), stroke='#ffffff', sw=6)
SK = ['#f3c6a0', '#8a5638', '#d99c6b', '#5e3826', '#eab68c', '#a86b45']; HR_ = ['#2b1430', '#5a2b1c', '#e0a13a', '#1d1238', '#b5462a', '#7a4a2a']
def head(x, y, r, sk, hr, style, look=0, face=True):
    """small head with hair; y = middle of the head"""
    if style == 'long': s.path(f'M{f1(x-r*1.18)} {f1(y+r*1.5)}V{f1(y-r*.1)}a{f1(r*1.18)} {f1(r*1.2)} 0 0 1 {f1(r*2.36)} 0V{f1(y+r*1.5)}Z', hr)
    if style == 'afro': s.circle(x, y - r * .34, r * 1.42, hr)
    if style == 'bun': s.circle(x + r * .1, y - r * 1.28, r * .52, hr)
    if style == 'tail': s.path(f'M{f1(x+r*.6)} {f1(y-r*.6)}q{f1(r*1.3)} {f1(r*.1)} {f1(r*.9)} {f1(r*1.9)}q{f1(-r*.9)} {f1(-r*.2)} {f1(-r*1.1)} {f1(-r*1.1)}Z', hr)
    s.circle(x, y, r, sk)
    if style != 'afro': s.path(f'M{f1(x-r*1.04)} {f1(y-r*.02)}a{f1(r*1.04)} {f1(r*1.06)} 0 0 1 {f1(r*2.08)} 0q{f1(-r*.5)} {f1(-r*.62)} {f1(-r*1.1)} {f1(-r*.56)}q{f1(-r*.6)} 0 {f1(-r*.98)} {f1(r*.56)}Z', hr)
    if face: s.path(f'M{f1(x-r*.46+look)} {f1(y+r*.2)}q{f1(r*.16)} {f1(r*.18)} {f1(r*.32)} 0M{f1(x+r*.16+look)} {f1(y+r*.2)}q{f1(r*.16)} {f1(r*.18)} {f1(r*.32)} 0', stroke=NIGHT, sw=round(r * .15, 1)); s.path(f'M{f1(x-r*.2+look)} {f1(y+r*.54)}q{f1(r*.22)} {f1(r*.2)} {f1(r*.44)} 0', stroke='#8a2f3a', sw=round(r * .14, 1))
def reader(x, y, k, i, top, thing, style):
    """somebody reading behind a table; y = table top"""
    sk, hr = SK[i % 6], HR_[(i * 5 + 1) % 6]
    with s.at(x, y, k):
        s.path('M-13 0V-12Q-13 -21 -5 -22H5Q13 -21 13 -12V0Z', top); s.path('M4 -22H5Q13 -21 13 -12V0H7Z', darken(top, .22)); s.rect(-2.6, -26, 5.2, 6, darken(sk, .14)); head(0, -31, 8.4, sk, hr, style)
        if thing == 'book': s.path('M-13 -1L-12 -11Q-6 -14 0 -10Q6 -14 12 -11L13 -1Z', '#fffaf0'); s.path('M0 -10Q6 -14 12 -11L13 -1H0Z', '#f0dcc0'); s.path('M-14 1L-13 -2H13L14 1Z', ['#f7685f', '#3d7bf0', '#8a3aa8', '#2fb98d'][i % 4]); s.path('M-10 -4L-15 -10M10 -4L15 -10', stroke=sk, sw=4)
        elif thing == 'laptop': s.rect(-11, -13, 22, 14, '#d9cff2', r=2); s.rect(-11, -2, 22, 3, '#a893d6', r=1); s.circle(0, -6, 1.8, '#ffffff')
        else: s.path('M-9 -2Q-15 -8 -10 -20M9 -2Q14 -8 9 -21', stroke=darken(top, .12), sw=5); s.circle(-9, -22, 2.8, sk); s.circle(9, -23, 2.8, sk)
def desk(x, y, w, k, lamp, people):
    for a in people: reader(x + a[0] * k, y, k, *a[1:])
    s.path(P((x - w / 2 * k, y + 22 * k), (x - w / 2 * k, y + 2), (x + w / 2 * k, y + 2), (x + w / 2 * k, y + 22 * k)), '#e08a4e'); s.path(P((x + w * .22 * k, y + 22 * k), (x + w * .22 * k, y + 2), (x + w / 2 * k, y + 2), (x + w / 2 * k, y + 22 * k)), '#b9603f'); s.rect(x - (w / 2 + 4) * k, y - .5, (w + 8) * k, 5 * k, '#fff0d0', r=2)
    for lx, c in lamp:
        X = x + lx * k; s.circle(X, y - 15 * k, 15 * k, '#fffbe0', opacity=.6); s.path(B(X - 1.2 * k, y - 16 * k, 2.4 * k, 16 * k) + B(X - 5 * k, y - 2 * k, 10 * k, 2.4 * k), PL2); s.path(f'M{f1(X-10*k)} {f1(y-13*k)}Q{f1(X-7*k)} {f1(y-24*k)} {f1(X)} {f1(y-24*k)}T{f1(X+10*k)} {f1(y-13*k)}Z', c)
def booklift(x, y):
    """here the bins arrive from below; a librarian takes the books out"""
    s.ellipse(x, y + 1, 40, 5, '#d98a4e', opacity=.5); s.path(B(x - 27, y - 74, 6, 74) + B(x + 21, y - 74, 6, 74) + B(x - 31, y - 79, 62, 8), '#fff7fd'); s.path(B(x - 23, y - 71, 2, 71) + B(x + 25, y - 71, 2, 71) + B(x - 31, y - 73, 62, 2), ST3); s.path(B(x - .8, y - 71, 1.6, 22), PL2)
    r = random.Random(3); X = x - 18
    for i in range(6): h = r.uniform(12, 18); s.rect(X, y - 30 - h, 5.4, h, ['#f2559a', '#8a3aa8', '#3d7bf0', '#ff7a5c', '#2fb98d', '#e0336f'][i]); X += 6.1
    s.path(P((x - 21, y - 32), (x + 21, y - 32), (x + 18, y - 12), (x - 18, y - 12)), '#ff7d4c'); s.rect(x - 22, y - 34, 44, 4, '#ffc79f'); s.rect(x - 8, y - 26, 16, 7, '#fff6e0', r=1.5); s.rect(x - 25, y - 12, 50, 12, ST2)
    with s.at(x + 46, y + 4):
        s.path('M-5 -22V-1M5 -22V-1', stroke='#3a2a7a', sw=7); s.path('M-9 1h9M2 1h9', stroke=PL1, sw=4); s.path('M-12 -20L-10 -45Q-9 -52 -2 -52H3Q10 -52 11 -45L13 -20Z', '#22a6b8'); s.path('M4 -52Q10 -52 11 -45L13 -20H6Z', '#14788f'); s.path('M-8 -46Q-20 -42 -27 -49', stroke='#22a6b8', sw=6); s.circle(-28, -50, 3.4, SK[1]); s.path('M9 -45Q16 -36 9 -29', stroke='#14788f', sw=6); s.rect(-3, -34, 15, 11, '#f2559a', r=1.5); head(0, -61, 9, SK[1], '#1d1238', 'bun')
dome_back(); s.raw(f'<g clip-path="{EGGCLIP}">')
CR, CY_, MI, VI, PK, WH, BL = '#f7685f', '#22b8d8', '#34b98a', '#8a4fd6', '#f2559a', '#fff4ec', '#3d6fe8'
desk(822, 1433, 62, .72, [(16, MI)], [(-16, 0, VI, 'book', 'short')])
desk(991, 1432, 104, .70, [(0, PK)], [(-32, 2, BL, 'laptop', 'long'), (34, 3, WH, 'book', 'short')])
desk(1140, 1433, 62, .72, [(20, MI)], [(-10, 4, PK, 'book', 'bun')])
desk(1328, 1436, 62, .72, [(-20, PK)], [(10, 0, BL, 'book', 'tail')])
booklift(1228, 1462)
desk(752, 1456, 118, .96, [(0, PK)], [(-36, 3, MI, 'book', 'short'), (36, 4, CR, 'book', 'long')])
desk(908, 1470, 122, 1, [(0, MI)], [(-36, 1, WH, 'laptop', 'bun'), (36, 0, CY_, 'think', 'short')])
desk(1074, 1473, 122, 1, [(0, PK)], [(-36, 2, VI, 'book', 'tail'), (36, 5, '#ffb02e', 'book', 'afro')])
desk(1398, 1470, 120, .97, [(0, MI)], [(-36, 3, PK, 'laptop', 'long'), (36, 2, BL, 'book', 'short')])
s.raw('</g>')
dome_glass()

# ------------------------------------------------------------------ people in the snow
def walker(x, y, k, coat, trouser, i, cap, bag=None, flip=False, hold=None, scarf_=None):
    """somebody walking to the right; y = soles"""
    sk = SK[i % 6]; dk = darken(coat, .22)
    with s.at(x, y, k, 0, flip):
        s.ellipse(6, 1, 24, 4, SN3, opacity=.8); s.path('M-3 -32L-12 -5', stroke=darken(trouser, .25), sw=9); s.path('M5 -32L14 -5', stroke=trouser, sw=9); s.path('M-16 0q1 -8 9 -7l3 7ZM10 0q1 -8 9 -7q5 3 5 7Z', PL1)
        if bag: s.rect(-23, -62, 15, 27, bag, r=6); s.rect(-23, -48, 9, 11, darken(bag, .25), r=3)
        s.path('M-12 -58Q-12 -66 -4 -66H6Q15 -66 15 -57L18 -26H-15Z', coat); s.path('M8 -66Q15 -66 15 -57L18 -26H7Q12 -46 8 -66Z', dk); s.path('M-15 -30L18 -30L18 -26H-15Z', dk)
        if hold == 'book': s.path('M19 -53L31 -60L43 -53L31 -46Z', '#fffaf0'); s.path('M19 -53L31 -46L43 -53L43 -50L31 -43L19 -50Z', '#e0336f'); s.path('M4 -56Q10 -42 24 -48', stroke=coat, sw=8); s.circle(26, -48, 4, sk)
        elif hold == 'cup': s.rect(23, -61, 9, 13, '#fffaf0', r=2); s.rect(22, -63, 11, 4, '#8a4a4a', r=1.5); s.path('M4 -56Q10 -40 24 -51', stroke=coat, sw=8); s.circle(25, -52, 4, sk)
        else: s.path('M2 -57Q4 -42 12 -34', stroke=dk, sw=8); s.circle(13, -33, 4, sk)
        if scarf_: s.rect(-8, -69, 18, 8, scarf_, r=4); s.path('M-6 -66Q-20 -64 -28 -56L-24 -49Q-14 -58 -4 -60Z', scarf_)
        s.circle(3, -78, 11, sk); s.circle(8, -78, 1.5, NIGHT); s.path('M7 -73q3 1.6 5 -.6', stroke='#8a2f3a', sw=1.5)
        s.path('M-9 -80Q-9 -92 3 -92Q15 -92 14 -81Q3 -86 -9 -80Z', cap); s.path('M-9.6 -78Q3 -86 14.6 -80L14 -84.5Q3 -90 -9.6 -83Z', lighten(cap, .4)); s.circle(2, -94, 4, '#ffffff')

# the ice of Botany Pond, the stone footbridge and stalks of last summer's lotus
s.path('M-10 1540V1488Q70 1476 180 1478T402 1500Q424 1522 414 1540Z', alpha(1478, 1540, [(0, '#a9e4f6', 1), (1, '#e9fcff', 1)])); s.path('M-10 1492Q70 1480 180 1482T398 1503Q412 1512 415 1524Q424 1512 404 1498Q290 1474 180 1474T-10 1484Z', SN0)
s.path('M20 1512Q90 1500 168 1508M120 1524Q230 1512 330 1524M212 1500Q280 1498 336 1510M250 1531q30 -6 58 -1M30 1530q36 -8 70 -2', stroke='#ffffff', sw=3.4); s.path('M150 1516Q250 1500 372 1518M60 1521q30 -5 52 -2', stroke='#86d3ea', sw=2.4)
walker(236, 1470, .92, '#ffc21f', '#3d3a9e', 0, '#e0336f', '#2fb98d', hold='book', scarf_='#f7685f')
s.path('M96 1516Q210 1548 322 1516L300 1520Q210 1538 118 1520Z', '#8fcfe6', opacity=.7)
s.path('M34 1510Q210 1398 386 1510L386 1522L330 1522Q210 1442 90 1522L34 1522Z', ST1); s.path('M210 1454Q300 1456 386 1510L386 1522L330 1522Q270 1480 210 1482Z', ST2); s.path('M90 1522Q210 1442 330 1522L320 1522Q210 1454 100 1522Z', ST4)
s.path(''.join(f'M{f1(x)} {f1(1522-80*((x-90)/240)*(1-(x-90)/240)*2)}L{f1(210+(x-210)*1.12)} {f1(1510-112*((210+(x-210)*1.12-34)/352)*(1-(210+(x-210)*1.12-34)/352)*2)}' for x in range(112, 320, 16)), stroke=ST3, sw=2); s.path('M46 1512L92 1514M328 1514L376 1512M60 1504l0 10M356 1504l0 10', stroke=ST3, sw=2)
s.path('M34 1510Q210 1398 386 1510', stroke=ST3, sw=9); s.path('M33 1506Q210 1394 387 1506', stroke=ST0, sw=7); s.path('M31 1503Q90 1465 128 1455T210 1447T300 1458T389 1503Q300 1452 210 1451T31 1503Z', SN0, SN0, 5)
for x in (42, 378): s.rect(x - 13, 1490, 26, 36, ST1); s.rect(x + 3, 1490, 10, 36, ST3); s.rect(x - 16, 1487, 32, 6, ST0); s.path(f'M{x-17} 1488Q{x-14} 1477 {x} 1477T{x+17} 1488Z', SN0)
# dry reeds, gold against the ice
r = random.Random(23); D = {}
for x0, x1, n in ((-6, 30, 13), (392, 424, 9)):
    for _ in range(n):
        x = r.uniform(x0, x1); h = r.uniform(44, 104); b = r.uniform(-16, 20); c = r.choice(['#ffb93d', '#f09a3a', '#ffd77a', '#c9743a']); D[c] = D.get(c, '') + f'M{f1(x-2.4)} 1540Q{f1(x)} {f1(1540-h*.6)} {f1(x+b)} {f1(1540-h)}Q{f1(x+4)} {f1(1540-h*.5)} {f1(x+2.4)} 1540Z'
        if r.random() < .5: D['#a5533a'] = D.get('#a5533a', '') + f'M{f1(x+b)} {f1(1540-h-15)}q4.6 6 1 19q-6 -4 -1 -19Z'
for c, d in D.items(): s.path(d, c)
def duck(x, y, k, flip=False, drake=True):
    """mallard standing on the ice"""
    a, b, c = ('#1f9e6a', '#8a5a4a', '#e9e2f2') if drake else ('#b98a62', '#b98a62', '#dcb98c')
    with s.at(x, y, k, 0, flip):
        s.ellipse(2, 1, 26, 3.4, '#8fcfe6'); s.path('M-3 -12V-1M8 -12V-1', stroke='#ff8a2e', sw=3.4); s.path('M-10 0h9M1 0h9', stroke='#ff8a2e', sw=3.4); s.path('M-22 -26Q-20 -38 -6 -38Q14 -40 26 -32L42 -37L36 -22Q28 -9 6 -9Q-20 -9 -22 -26Z', c); s.path('M-22 -26Q-21 -36 -10 -38Q-8 -20 -12 -12Q-21 -16 -22 -26Z', b); s.path('M-4 -30Q14 -38 30 -28Q22 -16 6 -17Q-2 -20 -4 -30Z', '#a893c6' if drake else '#9a6f4e'); s.path('M8 -19l14 -3l3 -5l-15 3Z', '#3d6fe8'); s.path('M30 -32L42 -37L36 -24Z', NIGHT if drake else '#8a5f40')
        s.path('M-22 -30Q-22 -42 -16 -48L-6 -44Q-10 -36 -8 -30Z', a); s.circle(-15, -51, 9.4, a); s.path('M-23 -53Q-34 -52 -38 -47Q-30 -45 -22 -47Z', '#ffc21f' if drake else '#ff9a3d'); s.circle(-17, -53, 1.9, NIGHT)
        if drake: s.path('M-22 -36Q-16 -32 -7 -35L-7.6 -32Q-16 -28 -22 -32Z', '#ffffff')
duck(268, 1530.5, .98); duck(348, 1531, .82, True, False)      # feet stay above y = 1534, where the cut edge of the ice begins
walker(322, 1474, .84, '#f2559a', '#4d3480', 3, '#22b8d8', '#8a4fd6', hold='cup'); walker(370, 1476, .82, '#2fb98d', '#2a3f9e', 2, '#ffc21f', '#f7685f')
def snowman(x, y, k):
    """even the snowman reads"""
    with s.at(x, y, k):
        s.ellipse(8, 0, 50, 6, SN3, opacity=.8)
        for cy, r_ in ((-28, 33), (-72, 24), (-108, 18)): s.circle(0, cy, r_, '#ffffff'); s.path(f'M{r_*.2:.1f} {cy-r_*.98:.1f}A{r_} {r_} 0 0 1 {r_*.2:.1f} {cy+r_*.98:.1f}A{r_*1.3:.1f} {r_*1.3:.1f} 0 0 0 {r_*.2:.1f} {cy-r_*.98:.1f}Z', SN2)
        s.path('M-20 -76Q-38 -80 -42 -66M20 -76Q36 -80 34 -66', stroke='#5a2a3a', sw=4); s.path('M-44 -66L-4 -56L-4 -82L-44 -90Z', '#fffdf5'); s.path('M36 -66L-4 -56L-4 -82L36 -90Z', '#f3dfc6'); s.path('M-46 -64L-4 -53L38 -64L38 -68L-4 -57L-46 -68Z', '#8a4fd6'); s.path('M-38 -80l28 7M-38 -73l28 7M2 -73l28 -7M2 -66l28 -7', stroke='#c9b3a0', sw=2)
        s.path('M-17 -95Q0 -86 17 -95L18 -87Q0 -78 -18 -87Z', '#22b8d8'); s.path('M10 -88Q24 -84 26 -66L17 -64Q16 -78 6 -84Z', '#1593b4'); s.circle(-7, -111, 2.4, NIGHT); s.circle(6, -111, 2.4, NIGHT); s.path('M-1 -106L-20 -101L-1 -101Z', '#ff8a2e'); s.path('M-9 -98q8 5 15 0', stroke=NIGHT, sw=2)
        s.path('M-22 -121H22V-116H-22Z', '#4a1a60'); s.path('M-14 -121L-12 -143H12L14 -121Z', '#5a2170'); s.path('M4 -143H12L14 -121H5Z', '#3a1250'); s.rect(-14, -127, 28, 6, '#e0336f')
snowman(478, 1542, .84)
def rabbit(x, y, k, flip=False):
    with s.at(x, y, k, 0, flip):
        s.ellipse(2, 0, 34, 4.5, SN3, opacity=.8); s.circle(-31, -14, 9.4, '#e3b9dd'); s.circle(-31.6, -15.6, 8, '#ffffff'); s.path('M-28 -8C-32 -34 -10 -44 8 -34C22 -26 24 -10 18 -1H-22Q-29 -2 -30 -8Z', '#b9764f'); s.path('M-22 -1Q-26 -18 -10 -22Q4 -20 2 -4L-4 -1Z', '#9a5a42'); s.path('M8 -1Q22 -8 17 -26Q28 -14 22 -1Z', '#fff0dc'); s.path('M-16 0q2 -7 14 -6q7 2 6 6ZM10 0q1 -6 9 -6q7 2 7 6Z', '#c98a60')
        s.path('M12 -44Q0 -62 4 -78Q14 -70 18 -46Z', '#9a5a42'); s.path('M18 -46Q14 -66 22 -80Q31 -68 25 -44Z', '#b9764f'); s.path('M20 -50Q18 -64 22 -72Q27 -64 24 -48Z', '#ffb9a8'); s.path('M4 -34Q4 -50 20 -50Q36 -47 36 -35Q34 -23 18 -24Q5 -25 4 -34Z', '#b9764f'); s.path('M26 -26Q35 -27 36 -35Q30 -36 27 -32Z', '#fff0dc'); s.circle(25, -39, 3, NIGHT); s.circle(24.2, -40, 1, '#ffffff'); s.circle(35.6, -36, 1.8, '#5a2440')
rabbit(652, 1537, .84)
def oval(x, y, a, b): return f'M{f1(x-a)} {f1(y)}a{a} {b} 0 1 0 {2*a} 0a{a} {b} 0 1 0 {-2*a} 0Z'
r = random.Random(3); x = 716; d = ''
while x < 1090: y = 1531 + r.uniform(-2, 2) - (x - 716) * .006; d += oval(x, y - 2.6, 5.6, 2) + oval(x + 2, y + 3.4, 5.6, 2) + oval(x - 13, y - .6, 2.6, 1.7) + oval(x - 20, y + 2.2, 2.6, 1.7); x += r.uniform(48, 66)      # hop, hop
s.path(d, '#d3a2dc')

# ------------------------------------------------------------------ under the snow: soil, old beach sand, blue clay and, far down, reef rock 425 million years old
SOIL = ['#5a1a55', '#7a2a66', '#5d2f8c', '#a98bd0']
s.rect(-2, CUT, 1704, 700, SOIL[0])
def layer(y, col, edge, seed, amp=7):
    r = random.Random(seed); q = [(-20 + 60 * i, y + r.uniform(-amp, amp)) for i in range(30)]; d = sm(q); s.path(d + 'V2210H-20Z', col); s.path(d, stroke=edge, sw=4)
layer(1700, SOIL[1], '#a2467f', 1); layer(1848, SOIL[2], '#7f52b4', 2, 9); layer(2076, SOIL[3], '#d3bdee', 3, 9)

# Botany Pond under the ice: turtles sleep on the bottom all winter, goldfish hang still
POND = 'M-10 1540H412Q410 1586 384 1640Q352 1712 292 1738Q230 1764 160 1758Q80 1752 40 1726Q10 1706 -10 1700Z'
s.path('M-20 1540H440Q436 1602 404 1660Q366 1738 300 1762Q232 1786 158 1780Q74 1776 30 1748Q4 1732 -20 1728Z', '#3c1250'); s.path(POND, alpha(1540, 1762, [(0, '#8df1f0', 1), (.30, '#33c3dc', 1), (.70, '#1f86c4', 1), (1, '#234fa3', 1)]))
def fish(x, y, k, rot=0, flip=False, a='#ff8a3a', b='#ffd2a0'):
    with s.at(x, y, k, rot, flip):
        s.path('M22 0Q38 -20 56 -18Q48 -6 50 2Q50 12 58 24Q38 20 22 4Z', darken(a, .1)); s.path('M-6 -14Q6 -30 22 -24Q18 -14 22 -8Z', darken(a, .12)); s.path('M-34 2Q-22 -18 4 -17Q24 -14 30 0Q22 15 2 16Q-22 17 -34 2Z', a); s.path('M-32 5Q-10 12 28 3Q20 15 2 16Q-20 17 -32 5Z', b); s.path('M-2 6Q8 22 20 20Q16 10 12 5Z', darken(a, .1)); s.circle(-20, -4, 4.4, '#ffffff'); s.circle(-20.6, -4, 2.5, NIGHT); s.path('M-10 -10Q-4 0 -10 9', stroke=darken(a, .16), sw=2.2)
def turtle(x, y, k, flip=False, rot=0):
    """red-eared slider, asleep"""
    with s.at(x, y, k, rot, flip):
        s.ellipse(4, 24, 62, 8, '#16357c', opacity=.5); s.path('M44 12Q66 10 72 20Q62 26 46 22Z', '#4c8f3e')
        s.path('M-40 10Q-62 -4 -78 0Q-92 6 -88 18Q-80 28 -62 24Q-48 24 -40 20Z', '#6fbf4f'); s.path('M-86 14Q-70 30 -46 20L-42 14Q-66 20 -86 14Z', '#4c8f3e'); s.path('M-72 5Q-60 1 -46 11L-48 16Q-60 9 -71 10Z', '#ff4f4a'); s.path('M-82 11q5 4 10 0', stroke=NIGHT, sw=2.6); s.path('M-84 19Q-76 23 -68 21', stroke='#2f5c33', sw=2)
        s.path('M-34 14Q-44 30 -30 32Q-16 32 -12 18ZM26 16Q22 32 38 32Q52 30 46 14Z', '#6fbf4f'); s.path('M-46 16Q-44 -32 2 -36Q48 -34 54 14Q30 24 2 24T-46 16Z', '#2f8f63'); s.path('M8 -36Q48 -32 54 14Q40 20 22 23Q38 -8 8 -36Z', '#1f6d58'); s.path('M-48 14Q-20 24 4 23T56 12Q56 22 44 25Q4 33 -38 27Q-48 24 -48 14Z', '#ffc24f'); s.path('M14 24Q40 20 56 12Q56 22 44 25Q30 28 16 29Z', '#dc9430')
        s.path('M-18 -30L-10 -10L14 -10L24 -28M-10 -10L-18 16M14 -10L24 18M-42 -4L-10 -10M46 -8L14 -10', stroke='#8fdc8a', sw=3)
with clipped(POND):
    for x, w, q in ((70, 40, 60), (190, 58, 92), (322, 34, 48)): s.path(P((x, 1540), (x + w, 1540), (x + w - q, 1770), (x - w - q, 1770)), '#ffffff', opacity=.16)
    s.path('M-10 1706Q60 1722 110 1738T230 1738T330 1700L420 1770H-10Z', '#2c3f94'); s.path('M-10 1722Q60 1738 120 1750T250 1748L330 1770H-10Z', '#22307c')
    for x, h, b in ((22, 96, 8), (40, 128, -10), (58, 84, 10), (338, 70, -8), (354, 92, 10)): s.path(f'M{x} {1730 if x < 200 else 1700}q{b} {-h*.5} 0 {-h}', stroke='#1fa58a', sw=6); s.path(f'M{x} {(1730 if x < 200 else 1700)-h*.4}q{b+10} -8 {b+18} -24q-16 4 -18 24ZM{x} {(1730 if x < 200 else 1700)-h*.7}q{b-14} -6 {b-20} -20q16 2 20 20Z', '#35c99a')
    turtle(244, 1708, .92, rot=-3); turtle(80, 1700, .70, True, 5)
    fish(150, 1634, .92, -4); fish(262, 1606, .80, 5, True, '#ff5f57', '#ffd9d0'); fish(304, 1660, .66, -8, False, '#ffb52e', '#fff0c0'); fish(60, 1610, .62, 6, True, '#fff2ea', '#ffc9a8')
s.path('M-10 1534H416Q418 1546 412 1553H-10Z', '#dffaff'); s.path('M-10 1549H413Q412 1556 410 1558H-10Z', '#a5e6f3'); s.path('M34 1534l10 9l-4 10M150 1534l-8 8l12 11M236 1534l6 12M318 1534l-12 8l5 11', stroke='#8fd4ec', sw=2.4)
for x, y, r_ in ((92, 1564, 5), (104, 1568, 3.4), (200, 1566, 6), (214, 1570, 3.6), (286, 1564, 4.4), (352, 1568, 5)): s.ellipse(x, y, r_ * 1.5, r_, '#ffffff', opacity=.75)

# a chipmunk in its burrow, with a winter's worth of acorns
CH0 = sm([(96, 1900), (150, 1836), (250, 1814), (356, 1830), (430, 1878), (424, 1944), (340, 1980), (220, 1988), (124, 1966)], True); CH1 = sm([(112, 1904), (162, 1850), (252, 1829), (350, 1844), (412, 1886), (406, 1934), (334, 1964), (222, 1972), (134, 1952)], True)
TUN = sm([(474, 1546), (486, 1610), (484, 1690), (462, 1766), (424, 1828), (372, 1876)])
s.path(TUN, stroke='#2f0c39', sw=40, cap='butt'); s.path(CH0, '#2f0c39'); s.path(TUN, stroke='#4b1a56', sw=18, cap='butt'); s.path(CH1, '#4b1a56')
def acorn(x, y, k, rot):
    with s.at(x, y, k, rot): s.path('M-10 0Q-10 18 0 25Q10 18 10 0Z', '#ffbe5c'); s.path('M2 0Q4 16 0 25Q10 18 10 0Z', '#e08a3c'); s.path('M-13 1Q-13 -11 0 -12Q13 -11 13 1Q0 6 -13 1Z', '#b8643f'); s.path('M4 -11Q13 -9 13 1Q8 3 4 3Z', '#8f4436'); s.path('M0 -12V-18', stroke='#b8643f', sw=3.4)
for a in ((330, 1936, 1.0, 20), (352, 1940, 1.05, -14), (376, 1932, .98, 34), (341, 1914, 1.0, -30), (364, 1912, 1.04, 8), (352, 1892, .98, 62)): acorn(*a)
r = random.Random(16)
for i in range(26):
    x = 128 + i * 8.6; leaf(x, 1962 - 8 * math.sin((x - 118) / 78) + r.uniform(-4, 3), r.uniform(.42, .56), r.uniform(-80, 80), ['#ffc83f', '#ff9d3a', '#ffdf7a', '#f0803a'][i % 4], '#c9743a')
with s.at(224, 1922, 1.14):                                                  # curled up, tail over the nose
    s.path('M-62 20C-74 -22 -36 -48 4 -46C46 -44 70 -14 60 20C52 36 -50 40 -62 20Z', '#e2813f'); s.path('M20 -44C52 -38 70 -12 60 20C54 32 20 35 -10 34C40 26 48 -14 20 -44Z', '#b9583a')
    s.path('M-36 -32C-10 -44 34 -40 50 -2', stroke='#3f1a3a', sw=6.5); s.path('M-30 -23C-6 -34 26 -30 40 0', stroke='#fff0d8', sw=5.5); s.path('M-24 -15C-4 -24 18 -22 30 2', stroke='#3f1a3a', sw=5)
    s.path('M-44 8C-52 -14 -36 -30 -16 -26C2 -22 8 -2 0 12C-10 24 -36 24 -44 8Z', '#ee9550'); s.path('M-30 -24Q-34 -38 -22 -38Q-14 -34 -16 -24Z', '#e2813f'); s.path('M-27 -27Q-28 -34 -22 -34Q-18 -31 -19 -26Z', '#ffb9a0'); s.path('M-46 2Q-30 -4 -14 6', stroke='#fff0d8', sw=5); s.path('M-31 4q6 5 13 1', stroke=NIGHT, sw=3); s.path('M-30 -4Q-22 -8 -14 -3', stroke='#8a3f2c', sw=2.6); s.circle(-46, 9, 3.6, '#5a1f3a'); s.ellipse(-22, 13, 6, 4, '#ff9c8a', opacity=.7)
    s.path('M58 14C84 22 66 48 26 46C-14 48 -50 40 -56 24C-40 32 -10 30 14 28C34 26 46 14 58 14Z', '#c9683c'); s.path('M50 24C40 40 -10 40 -46 31', stroke='#5a2440', sw=4.4); s.path('M58 14C84 22 66 48 26 46C10 47 -6 46 -20 43C20 42 56 40 58 14Z', '#9a4436', opacity=.6)

# a souvenir lost at the 1893 World's Fair, when the very first Ferris wheel turned right here on the Midway
with s.at(492, 1964, 1, -14):
    s.circle(3, 5, 36, '#3a1a66'); s.circle(0, 0, 36, '#e08a2e'); s.circle(-1.5, -1.5, 33, GO); s.circle(0, 0, 27, 'none', stroke='#c98a12', sw=2.4)
    s.circle(0, -3, 17, 'none', stroke='#a5651a', sw=3); s.path(''.join(f'M0 -3L{f1(17*math.cos(math.pi*k/4))} {f1(-3+17*math.sin(math.pi*k/4))}' for k in range(8)) + 'M0 -3L-10 22M0 -3L10 22M-15 22H15', stroke='#a5651a', sw=2.2); s.path(''.join(ball(17 * math.cos(math.pi * k / 4), -3 + 17 * math.sin(math.pi * k / 4), 3.2) for k in range(8)) + ball(0, -3, 3.6), '#7a3f1a'); s.path('M-27 -14a31 31 0 0 1 18 -16', stroke='#fff6c8', sw=3.6)
with s.at(50, 1962, .92, 62):
    s.path('M-15 40V-6Q-15 -18 -7 -24V-40H7V-24Q15 -18 15 -6V40Q0 46 -15 40Z', '#3fb8d6'); s.path('M5 -40H7V-24Q15 -18 15 -6V40Q10 43 3 43.6Q8 10 5 -40Z', '#1f86b4'); s.rect(-9, -45, 18, 8, '#8df1f0', r=3); s.path('M-9 -4V28', stroke='#d6fbff', sw=4)

# reef fossils in the bedrock
FA, FB, FC = '#efe4fb', '#8c6cc4', '#d9c5f0'
def trilobite(x, y, k, rot):
    with s.at(x, y, k, rot):
        s.path('M-36 -30Q0 -66 36 -30Q42 -14 38 -6H-38Q-42 -14 -36 -30Z', FA); s.path('M-31 -4Q-30 46 0 62Q30 46 31 -4Z', FC); s.path(''.join(f'M{-31+abs(j)*.5+j*2.2:.0f} {2+j*9}Q0 {-6+j*9} {31-j*2.2:.0f} {2+j*9}' for j in range(6)), stroke=FB, sw=3); s.path('M-10 -8V50M10 -8V50', stroke=FB, sw=3); s.path('M-13 -30Q0 -52 13 -30Q14 -14 10 -8H-10Q-14 -14 -13 -30Z', FC); s.ellipse(-23, -24, 5.5, 4, FB); s.ellipse(23, -24, 5.5, 4, FB); s.path('M-38 -6L-44 18M38 -6L44 18', stroke=FA, sw=5)
def nautiloid(x, y, k, rot):
    with s.at(x, y, k, rot): s.path('M-76 0L52 -20Q64 0 52 20Z', FA); s.path('M-76 0L52 6L52 20Z', FC); s.path(''.join(f'M{-50+i*17} {-(26+i*17)*.156:.1f}q7 {(26+i*17)*.156:.1f} 0 {(26+i*17)*.312:.1f}' for i in range(6)), stroke=FB, sw=3); s.path('M54 -14Q76 -18 86 -8M56 -5Q78 -4 88 3M56 5Q76 8 84 15', stroke=FA, sw=4)
def lily(x, y, k, rot):
    """sea lily: a stalk of beads and a feathery crown"""
    with s.at(x, y, k, rot): s.path('M0 0Q10 34 -6 74', stroke=FA, sw=9); s.path('M0 0Q10 34 -6 74', stroke=FB, sw=9.6, dash='1.8 7', cap='butt'); s.path('M-9 2Q-12 -12 0 -14Q12 -12 9 2Z', FA); s.path('M-7 -10Q-24 -26 -20 -52M-3 -12Q-11 -34 -7 -60M3 -12Q11 -34 8 -60M7 -10Q24 -26 21 -52', stroke=FA, sw=5); s.path('M-16 -26l-10 -5M-20 -38l-10 -6M-8 -34l-7 -5M8 -34l8 -5M17 -26l10 -5M20 -38l10 -6', stroke=FA, sw=3)
def shell_(x, y, k, rot):
    with s.at(x, y, k, rot): s.path('M0 14Q-28 12 -26 -8Q-14 -24 0 -22Q14 -24 26 -8Q28 12 0 14Z', FA); s.path('M0 13L-18 -14M0 13L-7 -20M0 13L7 -20M0 13L18 -14', stroke=FB, sw=2.6)
trilobite(78, 2146, .86, -16); lily(186, 2146, .74, 24); nautiloid(330, 2134, .98, -7); shell_(246, 2176, .82, 12); shell_(430, 2176, .86, -14); shell_(146, 2106, .58, -20)
for x, y in ((480, 2122), (497, 2122), (514, 2122), (488.5, 2137), (505.5, 2137), (522.5, 2137), (497, 2152), (514, 2152), (531, 2152), (505.5, 2167), (522.5, 2167)): s.path(P(*[(x + 9.6 * math.cos(math.radians(a)), y + 9.6 * math.sin(math.radians(a))) for a in range(30, 390, 60)]), FC, FB, 2.6)   # honeycomb coral
r = random.Random(44)
for _ in range(26):                                                          # pebbles in the sand
    x, y = r.uniform(4, 536), r.uniform(1716, 1840)
    if not (x < 430 and y < 1800) and not 396 < x < 520 and not (80 < x < 440 and y > 1800): s.ellipse(x, y, r.uniform(5, 10), r.uniform(3.4, 6), r.choice(['#b4588f', '#9a4180', '#d98aa8']))
for x, y in ((60, 2010), (180, 2030), (330, 2020), (404, 2006), (40, 1890), (506, 1888), (450, 2050), (250, 2052)): s.path(f'M{x-22} {y}q22 -9 44 0', stroke='#7b4eb4', sw=4)

# ------------------------------------------------------------------ the book vault, seen in section: racks of steel bins on both sides of the aisle
VX, VY, XL, XR, YT, YB, ZB = 1080, 1852, 577, 1583, 1592, 2320, 2.9
def V(X, Y, Z): return VX + (X - VX) / Z, VY + (Y - VY) / Z
s.path(P((549, CUT + 2), (1611, CUT + 2), (1611, 2206), (549, 2206)), '#bb9fdf')                              # concrete box
HAZE = '#ffe08c'
def wallquad(X, ya, yb, za, zb): return P(V(X, ya, za), V(X, ya, zb), V(X, yb, zb), V(X, yb, za))
q0, q1 = V(XL, YT, ZB), V(XR, YB, ZB)
s.path(P((XL, YT), (XR, YT), V(XR, YT, ZB), V(XL, YT, ZB)), alpha(YT, q0[1], [(0, '#7a2a72', 1), (1, '#ffb65e', 1)]))                       # ceiling
s.path(P(V(XL, YB, 1), V(XR, YB, 1), V(XR, YB, ZB), V(XL, YB, ZB)), alpha(2206, q1[1], [(0, '#8a2f7a', 1), (.5, '#e0607a', 1), (1, '#ffcf74', 1)]))   # floor
s.rect(q0[0], q0[1], q1[0] - q0[0], q1[1] - q0[1], s.rgrad('#fff6cf', '#ffe08c', '#ffb85c', r=.75))                                        # far end, bright
def racks():
    r = random.Random(77); inks = {}
    def put(c, d): inks[c] = inks.get(c, '') + d
    def hidden(X, y0, za): (a, b), (_, e) = V(X, y0, za), V(X, y0 + 96, za); return 836 < a < 1090 and b > 1772 and e < 2016      # behind Chip
    BOOK = ['#ff7a5c', '#ffb02e', '#ffd65c', '#fff3d0', '#f2559a', '#c23a8e', '#ff9d86', '#8a3aa8']; BIN = ['#ff8f3a', '#ffa83a', '#f7685f', '#ff7d4c']
    cols = [1 + .27 * i for i in range(8)]; rows = 7; pitch = 103
    for side, X in ((0, XL), (1, XR)):
        for i, (za, zb) in enumerate(zip(cols, cols[1:])):
            hz = (i / 7) ** .8 * .74; sh = .16 if side else 0; tone = lambda c: mix(darken(c, sh), HAZE, hz)
            put(tone('#3a1250'), wallquad(X, YT, YB, za, zb))
            for j in range(rows):
                y0 = YT + 10 + j * pitch; w = zb - za
                if hidden(X, y0, za): continue
                a, b = za + w * .10, zb - w * .05; z = a + w * .02
                while z < b - w * .04:                               # the backs of the books
                    t_ = w * (r.uniform(.07, .15) if i < 4 else r.uniform(.12, .22)); z2 = min(b, z + t_); h = r.uniform(30, 47); c = tone(r.choice(BOOK)); put(c, wallquad(X, y0 + 58 - h, y0 + 60, z, z2 - w * .012))
                    if i < 3 and r.random() < .6: put(tone(r.choice(['#fff3d0', '#5a2170', '#ffd65c'])), wallquad(X, y0 + 58 - h * .8, y0 + 58 - h * .62, z, z2 - w * .012))
                    z = z2
                c = BIN[(j * 3 + i * 2 + side) % 4]; put(tone(c), wallquad(X, y0 + 56, y0 + 94, a, b)); put(tone(lighten(c, .38)), wallquad(X, y0 + 56, y0 + 60, a, b)); put(tone(darken(c, .34)), wallquad(X, y0 + 88, y0 + 94, a, b))
                if i < 5: m = (a + b) / 2; put(tone('#fff6e0'), wallquad(X, y0 + 67, y0 + 80, m - w * .17, m + w * .17))
    for c, d in inks.items(): s.path(d, c)
    up = {}
    for side, X in ((0, XL), (1, XR)):                               # steel uprights and rails
        for i, z in enumerate(cols):
            c = mix(ST0 if not side else ST1, '#fff0b8', i / 7); up[c] = up.get(c, '') + wallquad(X, YT, YB, z, z + .032)
        for j in range(rows + 1): y0 = YT + 4 + j * pitch; c = '#e9c9f2' if not side else '#c9a3e2'; up[c] = up.get(c, '') + wallquad(X, y0, y0 + 6.5, 1, ZB)
    for c, d in up.items(): s.path(d, c)
racks()
def farwall():
    r = random.Random(5); x0, y0, x1, y1 = q0[0], q0[1], q1[0], q1[1]; n, m = 11, 8; w, h = (x1 - x0) / n, (y1 - y0) / m; D = {}
    for i in range(5, n):
        for j in range(m):
            X, Y = x0 + i * w, y0 + j * h; c = mix(r.choice(['#ff8f3a', '#ffa83a', '#f7685f', '#ff7d4c']), HAZE, .62); D[c] = D.get(c, '') + B(X + 2, Y + h * .58, w - 4, h * .32); x = X + 3
            while x < X + w - 5: b = r.uniform(3, 6); c = mix(r.choice(['#ff7a5c', '#ffb02e', '#fff3d0', '#f2559a', '#c23a8e']), HAZE, .58); D[c] = D.get(c, '') + B(x, Y + h * r.uniform(.18, .34), b - .8, h * .3); x += b
    for c, d in D.items(): s.path(d, c)
    s.path(''.join(B(x0 + i * w - 1, y0, 2, y1 - y0) for i in range(n + 1)), '#fff3c4')
farwall()

# ceiling: beams and rows of lamps; floor: two rails, shining
s.path(''.join(P(V(XL, YT, z), V(XR, YT, z), V(XR, YT, z + .035), V(XL, YT, z + .035)) for z in [1.13 + .27 * i for i in range(7)]), '#ffc58a', opacity=.55)
for X in (790, 1080, 1370):
    s.path(''.join(P(V(X - 34, YT, a), V(X + 34, YT, a), V(X + 34, YT, b), V(X - 34, YT, b)) for a, b in ((1.03, 1.36), (1.44, 1.80), (1.88, 2.24), (2.32, 2.70))), '#ffb04f'); s.path(''.join(P(V(X - 24, YT, a), V(X + 24, YT, a), V(X + 24, YT, b), V(X - 24, YT, b)) for a, b in ((1.045, 1.345), (1.455, 1.785), (1.895, 2.225), (2.335, 2.685))), '#fffbe6')
s.path(''.join(P(V(X, YB, a), V(X + w, YB, a), V(X + w, YB, b), V(X, YB, b)) for X, w, a, b in ((620, 60, 1.2, 1.9), (1120, 90, 1.25, 2.3), (1500, 50, 1.2, 1.7), (1240, 40, 1.6, 2.7), (800, 40, 1.7, 2.6))), '#ffffff', opacity=.22)
for X in (890, 1404):
    s.path(P(V(X - 34, YB, 1), V(X + 34, YB, 1), V(X + 34, YB, ZB), V(X - 34, YB, ZB)), '#5a1f6a'); s.path(P(V(X - 13, YB, 1), V(X + 13, YB, 1), V(X + 13, YB, ZB), V(X - 13, YB, ZB)), '#fff4e2'); s.path(P(V(X + 4, YB, 1), V(X + 13, YB, 1), V(X + 13, YB, ZB), V(X + 4, YB, ZB)), '#c98fd0')
# cut faces of the concrete box: small stones in the slab, a dark inner edge
r = random.Random(31); s.path(''.join(P((x, y), (x + a, y + b), (x + c_, y + a)) for x, y, a, b, c_ in [(r.uniform(560, 1596), r.uniform(1553, 1580), r.uniform(4, 7), r.uniform(-3, 1), r.uniform(0, 3)) for _ in range(90)] + [(r.uniform(552, 566), r.uniform(1600, 2196), r.uniform(4, 7), r.uniform(-3, 1), r.uniform(0, 3)) for _ in range(34)] + [(r.uniform(1588, 1602), r.uniform(1600, 2196), r.uniform(4, 7), r.uniform(-3, 1), r.uniform(0, 3)) for _ in range(34)]), '#9f81cc')
s.path(P((XL, YT), (XR, YT), (XR, YT + 5), (XL, YT + 5)) + P((XL, YT), (XL + 5, YT), (XL + 5, 2206), (XL, 2206)) + P((XR - 5, YT), (XR, YT), (XR, 2206), (XR - 5, 2206)), '#4a1a60'); s.path(P((549, CUT), (554, CUT), (554, 2206), (549, 2206)), '#e6d5f8'); s.path(P((1606, CUT), (1611, CUT), (1611, 2206), (1606, 2206)), '#9277c2')

# the snow itself, where the ground was cut
r = random.Random(8); d = 'M404 1541Q440 1533 500 1538T700 1540T940 1538T1200 1541T1450 1537T1704 1540V1553'; x = 1704
while x > 410: w = r.uniform(22, 52); w = min(w, x - 404); d += f'q{f1(-w/2)} {f1(r.uniform(3, 15))} {f1(-w)} 0'; x -= w
s.path(d + 'Z', '#ffffff'); s.path(d.replace('M404 1541Q440 1533 500 1538T700 1540T940 1538T1200 1541T1450 1537T1704 1540V1553', 'M404 1549Q520 1546 700 1548T1100 1547T1500 1549T1704 1547V1553') + 'Z', SN2)

# ------------------------------------------------------------------ a robot crane at work further down the aisle
def spines(x0, x1, base, h0, h1, seed, cols, k=1, gap=()):
    """a row of book backs standing on the line y = base"""
    r = random.Random(seed); x = x0; i = 0
    while x < x1 - 4 * k:
        w = min(x1 - x, r.uniform(9, 17) * k); h = r.uniform(h0, h1)
        if i not in gap: c = cols[(i * 3 + seed) % len(cols)]; s.rect(x, base - h, w - 1.2 * k, h, c, r=1.6 * k); s.rect(x + w * .62, base - h + 1.5 * k, w * .3, h - 1.5 * k, darken(c, .2)); s.path(B(x + 1 * k, base - h * .82, w - 3.2 * k, 2.6 * k) + B(x + 1 * k, base - h * .30, w - 3.2 * k, 2.6 * k), '#fff3d0' if i % 2 else GO)
        x += w; i += 1
RX, RZ = 1404, 1.92; rx, ry1 = V(RX, YB, RZ); ry0 = V(RX, YT, RZ)[1]; k = 1 / RZ
with s.at(rx, 0):
    s.ellipse(0, ry1 + 2, 62, 8, '#8a2f6a', opacity=.5)
    s.path(B(-29, ry0, 10, ry1 - ry0 - 6) + B(19, ry0, 10, ry1 - ry0 - 6), ST1); s.path(B(-23, ry0, 4, ry1 - ry0 - 6) + B(25, ry0, 4, ry1 - ry0 - 6), ST3); s.path(B(-36, ry0 - 2, 72, 12), ST2); s.path(B(-1.4, ry0 + 8, 2.8, 1890 - ry0), PL2)
    s.rect(-44, ry1 - 18, 88, 15, '#2fb98d', r=5); s.rect(-44, ry1 - 18, 88, 5, '#7ff0c4', r=2.5)
    for x in (-28, 28): s.circle(x, ry1 - 3, 8, PL1); s.circle(x, ry1 - 3, 3.2, ST2)
    y = 1902; spines(-31, 32, y + 2, 24, 36, 4, ['#f2559a', '#fff3d0', '#8a3aa8', '#ff7a5c', '#ffd65c'], .62)
    s.path(P((-37, y - 4), (37, y - 4), (34, y + 24), (-34, y + 24)), '#ff7d4c'); s.rect(-37, y - 4, 74, 5, '#ffc09a'); s.rect(-12, y + 6, 24, 9, '#fff6e0', r=2)
    s.rect(-46, y + 24, 92, 34, '#fff7fd', r=9); s.path(f'M46 {y+38}V{y+49}a9 9 0 0 1 -9 9H-37a9 9 0 0 1 -8 -5Z', ST2); s.circle(-20, y + 40, 10, PL1); s.circle(20, y + 40, 10, PL1); s.circle(-20, y + 40, 6.4, '#8cf7d0'); s.circle(20, y + 40, 6.4, '#8cf7d0'); s.circle(-22, y + 38, 2, '#ffffff'); s.circle(18, y + 38, 2, '#ffffff'); s.rect(-6, y + 44, 12, 4, '#ff5fa0', r=2)

# ------------------------------------------------------------------ the old tree, and the wild monk parakeets of Hyde Park
def limb(pts, w0, w1, col=PL1, hi=PL3, snow=5, flare=0):
    """tapering branch, lit from the upper left, snow where it lies flat"""
    c = sample(pts, 6); N = len(c) - 1; up, dn, hl, sn = [], [], [], []
    for i, (x, y) in enumerate(c):
        a, b = c[max(0, i - 1)], c[min(N, i + 1)]; q = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; tx, ty = (b[0] - a[0]) / q, (b[1] - a[1]) / q; nx, ny = ty, -tx
        if nx * .6 + ny * .8 > 0: nx, ny = -nx, -ny
        w = w0 + (w1 - w0) * (i / N) ** (.8 if not flare else .92) + flare * max(0, 1 - i / N / .2) ** 2; up.append((x + nx * w, y + ny * w)); dn.append((x - nx * w, y - ny * w)); h_ = .96 - .60 * min(1, max(0, i - (2 if flare == 0 else -9)) / 5) * min(1, (N - i) / 5); hl.append(((x + nx * w * .96, y + ny * w * .96), (x + nx * w * h_, y + ny * w * h_)))
        m = min(1, max(0, (abs(tx) - .45) / .3)) * min(1, max(0, i - 4) / 5) * min(1, (N - i) / 4 + .2); sn.append(((x + nx * w * .7, y + ny * w * .7), (x + nx * (w + snow * m), y + ny * (w + snow * m) - snow * .3 * m), m))
    s.path(sm(up + dn[::-1], True), col); s.path(sm([a for a, _ in hl] + [b for _, b in hl][::-1], True), hi)
    run = []
    for q in sn + [((0, 0), (0, 0), 0)]:
        if q[2] > .05: run.append(q)
        else:
            if len(run) > 3: s.path(sm([a for a, _, _ in run] + [b for _, b, _ in run][::-1], True), SN1)
            run = []
s.path('M1640 1640q-14 26 -10 60M1668 1690q16 22 14 54M1656 1776q-18 18 -20 50M1664 1850q18 14 22 44M1652 1910q-14 14 -14 40', stroke='#8a4f8c', sw=3.4)
for q, a, b in (([(1690, 1548), (1692, 1610), (1678, 1690), (1688, 1770), (1680, 1830)], 10, 1.6), ([(1650, 1548), (1640, 1630), (1660, 1720), (1650, 1820), (1662, 1900), (1652, 1980)], 13, 1.6)): limb(q, a, b, '#74407c', '#a96aa6', 0)
o = {}; r = random.Random(17)
for x, y, a, l, w, d in ((1292, 1168, -2.7, 40, 4, 4), (1356, 1194, -2.2, 38, 4, 4), (1424, 1210, -1.9, 34, 4, 3), (1462, 1040, -2.6, 38, 4, 4), (1510, 1078, -2.9, 40, 4, 4), (1647, 1072, -1.9, 28, 3.5, 3), (1647, 1072, -1.2, 28, 3.5, 3), (1640, 1140, -.9, 38, 4, 4), (1692, 1240, -1.2, 40, 4, 4), (1540, 1242, 2.6, 34, 4, 3), (1400, 1206, 2.7, 30, 3.5, 3)): twigs(x, y, a, l, w, d, r, o)
for k in sorted(o, reverse=True): s.path(o[k], stroke=PL1, sw=k)
limb([(1656, 1372), (1676, 1296), (1700, 1232), (1716, 1180)], 14, 7); limb([(1622, 1262), (1630, 1196), (1642, 1130), (1648, 1062)], 13, 1.8)
limb([(1666, 1541), (1655, 1470), (1649, 1390), (1636, 1306), (1596, 1196), (1554, 1120), (1508, 1076), (1456, 1036)], 33, 3, flare=20); limb([(1652, 1322), (1600, 1272), (1514, 1232), (1424, 1212), (1348, 1192), (1286, 1166)], 18, 3)
s.path('M1570 1545Q1612 1531 1654 1541T1704 1536V1552Q1650 1557 1570 1549Z', SN0)
s.path('M1660 1440q-8 26 0 52M1672 1400q8 40 4 90M1650 1350q8 30 8 60', stroke=PL0, sw=3)

# a big stick nest, home of several families
NX_, NY_ = 1578, 1118
r = random.Random(9); s.path(sm([(NX_ + (92 + r.uniform(-8, 8)) * math.cos(a), NY_ + (62 + r.uniform(-6, 6)) * math.sin(a)) for a in [math.pi * k / 9 for k in range(18)]], True), '#4a2344'); D = {}
for k in range(200):
    a = r.uniform(0, 6.283); q = (r.uniform(.25, 1.02) ** .7 if k % 5 else r.uniform(.05, .6)); x, y = NX_ + 92 * q * math.cos(a), NY_ + 62 * q * math.sin(a); b = a + math.pi / 2 + r.uniform(-.7, .7); l = r.uniform(13, 27); c = ['#6d3a52', '#8f5560', '#b57a62', '#d9a878', '#5a2b4c'][k % 5]; D[c] = D.get(c, '') + f'M{rel(x-l*math.cos(b), y-l*math.sin(b))}L{rel(x+l*math.cos(b), y+l*math.sin(b))}'
for c, d in D.items(): s.path(d, stroke=c, sw=3.2)
for x, y, a, b in ((1540, 1138, 17, 14), (1614, 1140, 19, 16), (1584, 1098, 15, 12)): s.ellipse(x, y, a + 4, b + 4, '#8f5560'); s.ellipse(x, y, a, b, '#240a2c')
s.path('M1496 1086Q1510 1052 1552 1050Q1580 1040 1612 1050Q1650 1054 1664 1090Q1652 1082 1640 1088T1612 1078T1584 1072T1552 1074T1522 1084T1496 1086Z', SN0); s.path('M1604 1049Q1650 1054 1664 1090Q1652 1082 1640 1088Q1632 1066 1604 1049Z', SN2)

GA, GB, GC, GD, FE, FF = '#4fdc63', '#27b257', '#178a52', '#c9f060', '#ece7f8', '#beb3dc'
def parakeet(x, y, k, flip=False, rot=0, peek=False):
    """monk parakeet, perched; x, y = feet"""
    with s.at(x, y, k, rot, flip):
        if not peek:
            s.path('M6 -8L36 50L30 62L22 56L-4 0Z', GC); s.path('M10 -6L36 50L30 62L27 58Z', '#2f86e8')
            s.path('M-4 0C-28 -6 -34 -34 -23 -58C-14 -74 10 -74 20 -54C32 -32 26 -6 8 3Z', GA); s.path('M-8 -4C-28 -10 -32 -34 -23 -58C-12 -64 2 -56 2 -42C4 -26 2 -12 -8 -4Z', FE); s.path('M-25 -42q7 5 14 0M-26 -30q8 6 16 0M-22 -18q8 5 15 0', stroke=FF, sw=2.6); s.path('M-14 -8C-6 -18 4 -14 8 -3Q2 4 -5 1Z', GD)
            s.path('M0 -52C16 -60 28 -44 28 -24C28 -6 25 8 20 22C10 12 -2 -4 -6 -24C-8 -36 -7 -46 0 -52Z', GB); s.path('M28 -24C28 -6 25 8 20 22C14 16 9 9 5 3C14 -2 23 -12 28 -24Z', '#2f86e8'); s.path('M2 -34Q12 -28 24 -36M2 -20Q12 -14 26 -24', stroke='#8df08a', sw=3)
            s.path('M-10 2q4 6 8 0M2 3q4 6 8 0', stroke='#7a62a8', sw=4.4)
        s.circle(-9, -74, 18.5, GA); s.path('M-27 -80Q-20 -93 -7 -91Q-3 -78 -8 -63Q-19 -56 -26 -62Z', FE); s.path('M-24 -80Q-42 -82 -43 -64Q-39 -56 -34 -59Q-35 -66 -24 -65Z', '#ffb765'); s.path('M-25 -66Q-34 -66 -33 -59Q-28 -56 -23 -60Z', '#e08a48'); s.circle(-13, -78, 4, NIGHT); s.circle(-14.4, -79.4, 1.5, '#ffffff')
def flying(x, y, k, rot=0, flip=False):
    with s.at(x, y, k, rot, flip):
        s.path('M22 -2L84 8L90 15L80 17L22 9Z', GC); s.path('M24 5L84 11L80 17L22 9Z', '#2f86e8'); s.path('M-6 -6Q0 -46 40 -70Q36 -34 20 0Z', GC); s.path('M40 -70Q36 -34 20 0L12 -2Q30 -38 40 -70Z', '#1f62c4')
        s.path('M-36 0Q-32 -17 -10 -15Q18 -13 34 3Q16 16 -8 15Q-32 14 -36 0Z', GA); s.path('M-36 0Q-34 -8 -26 -12Q-14 -2 -14 14Q-32 13 -36 0Z', FE); s.path('M-14 14Q4 8 20 8Q8 16 -8 15Z', GD)
        s.path('M-10 -4Q-22 -48 6 -84Q24 -48 20 4Z', GB); s.path('M6 -84Q24 -48 20 4L10 2Q12 -42 6 -84Z', '#2f86e8'); s.path('M-8 -26Q2 -20 12 -26M-10 -44Q-2 -38 10 -44', stroke='#8df08a', sw=3)
        s.circle(-36, -8, 14.5, GA); s.path('M-49 -13Q-44 -22 -34 -21Q-31 -10 -35 1Q-44 4 -48 -1Z', FE); s.path('M-46 -14Q-61 -14 -61 -1Q-58 5 -54 2Q-55 -3 -46 -3Z', '#ffb765'); s.circle(-39, -11, 3.2, NIGHT); s.circle(-40, -12, 1.2, '#ffffff')
parakeet(1452, 1206, .98); parakeet(1369, 1189, .92, True); parakeet(1500, 1064, .74); parakeet(1628, 1196, .72, False, 0, True)
flying(1330, 1072, .82, 6, True); flying(1206, 1078, .50, -4, True)
# young cicadas wait beside the roots for years before they climb out, each in its own little cell
def nymph(x, y, k, flip=False):
    with s.at(x, y, k, 0, flip):
        s.path('M-40 4C-44 -22 -20 -34 4 -32C32 -32 44 -14 40 8C36 28 10 34 -10 32C-30 30 -38 20 -40 4Z', '#2f0c39'); s.path('M-33 5C-36 -17 -16 -27 4 -26C27 -25 37 -11 33 7C30 23 9 28 -9 26C-26 24 -32 17 -33 5Z', '#4b1a56')
        s.path('M8 18l8 7M-2 20l4 7M-16 14q-10 2 -9 11l7 0', stroke='#e08a3c', sw=4); s.path('M-24 2C-26 -14 -10 -21 6 -18C24 -14 30 0 29 14C16 22 -4 22 -14 17C-21 14 -24 9 -24 2Z', '#ffc06a'); s.path('M6 -18C24 -14 30 0 29 14C22 19 12 21 3 21C16 8 14 -8 6 -18Z', '#e8954a'); s.path('M13 -13Q19 2 14 20M21 -7Q26 5 22 17', stroke='#b9643a', sw=2.4); s.path('M-6 -16Q8 -14 10 4Q0 4 -6 -4Z', '#fff0c8'); s.path('M-19 -1q4 4 8 0', stroke=NIGHT, sw=2.6)
nymph(1662, 1778, .92); nymph(1656, 1934, .92, True); shell_(1656, 2136, .92, 10)

# ------------------------------------------------------------------ the lift of the front crane: Chip stands on its platform
CX, CS = 966, 296; FY = 2134; CY = FY - .825 * CS; K_ = CS / 200; CC = '#22c3ea'
PX0, PX1 = 742, 1306
def post(x, w=24):
    s.rect(x - w / 2, 1628, w, 500, '#fff7fd'); s.rect(x + w * .14, 1628, w * .36, 500, ST2); s.path(''.join(B(x - w * .30, y, w * .34, 12) for y in range(1668, 2110, 30)), ST3)
s.rect(PX0 - 34, 1619, PX1 - PX0 + 68, 22, '#fff7fd', r=6); s.rect(PX0 - 34, 1632, PX1 - PX0 + 68, 9, ST2, r=4)
for x in (PX0, PX1): post(x); s.rect(x - 21, 1612, 42, 40, '#2fb98d', r=8); s.rect(x - 21, 1612, 42, 11, '#7ff0c4', r=5); s.circle(x, 1637, 7, '#fff3bf')
# platform: top face, then a front edge with warning stripes
s.path(P((PX0 - 22, 2106), (PX1 + 22, 2106), (PX1 + 52, 2156), (PX0 - 52, 2156)), s.grad('#d9b8ea', '#fbeefb')); s.path(''.join(f'M{rel(PX0+20+i*66, 2108)}L{rel(PX0-6+i*70.4, 2154)}' for i in range(1, 9)), stroke='#c39bdd', sw=2.4)
EDGE = B(PX0 - 52, 2155, PX1 - PX0 + 104, 34); s.path(EDGE, '#ffc21f')
with clipped(EDGE): s.path(''.join(P((x, 2192), (x + 22, 2192), (x + 48, 2152), (x + 26, 2152)) for x in range(660, 1400, 48)), '#4a1a60')
s.rect(PX0 - 52, 2153, PX1 - PX0 + 104, 5, '#ffffff'); s.rect(PX0 - 52, 2185, PX1 - PX0 + 104, 6, '#8a5a1a')
# the bin on the platform, with one gap where the book was
s.ellipse(1210, 2137, 108, 10, '#7a3fa0', opacity=.45)
spines(1126, 1294, 2064, 44, 66, 9, ['#f2559a', '#ffd65c', '#8a3aa8', '#ff7a5c', '#fff3d0', '#e0336f', '#ffb02e'], 1.12, gap=(3, 4))
s.path(P((1112, 2052), (1306, 2052), (1296, 2138), (1122, 2138)), s.grad('#ff9350', '#f2603f')); s.path(P((1268, 2052), (1306, 2052), (1296, 2138), (1262, 2138)), '#d44a4a'); s.rect(1106, 2046, 206, 13, '#ffc79f', r=5); s.rect(1268, 2046, 44, 13, '#f09a78', r=5); s.rect(1170, 2078, 66, 28, '#fff6e0', r=5); s.path(B(1179, 2086, 32, 3.6) + B(1179, 2094, 44, 3.6), '#d9a98a'); s.path(''.join(ball(x, 2126, 2.6) for x in (1134, 1160, 1186, 1212, 1238, 1284)), '#b53a45')

# ------------------------------------------------------------------ Chip
def tome(x, y, w, h, rot):
    """the wanted book: violet cover, gold frame, thick block of pages, a ribbon to mark the place"""
    with s.at(x, y, 1, rot):
        a, b = -w / 2, -h / 2
        s.path(f'M{f1(a+w*.74)} {b+h-6}q-3 20 4 42l8 -9l9 7q-7 -20 -4 -40Z', '#6be08a'); s.path(f'M{f1(a+w*.74+9)} {b+h-6}q1 22 3 33l9 7q-7 -20 -4 -40Z', '#36b56c')
        s.rect(a + 10, b + 9, w, h, '#24107a', r=9); s.path(P((a + 8, b + 4), (a + w + 4, b + 6), (a + w + 4, b + h + 2), (a + 12, b + h + 2)), '#fff3d6'); s.path(''.join(f'M{f1(a+w-6+i*3.2)} {f1(b+8)}V{f1(b+h-1)}' for i in range(4)), stroke='#e3c4a0', sw=1.1); s.path(f'M{a+14} {b+h-3.4}H{a+w+3}M{a+14} {b+h}H{a+w+3}', stroke='#e3c4a0', sw=1.1)
        s.rect(a, b, w - 6, h - 6, s.grad('#6b4bff', '#4527c9', angle=60), r=9); s.path(f'M{a+9} {b}H{a+24}V{b+h-6}H{a+9}a9 9 0 0 1 -9 -9V{b+9}a9 9 0 0 1 9 -9Z', '#3319a3'); s.path(B(a, b + 16, 24, 6) + B(a, b + h - 30, 24, 6), GO); s.rect(a + 34, b + 11, w - 52, h - 28, 'none', r=5, stroke=GO, sw=3.4)
        for q in ((a + 34, b + 11), (a + w - 18, b + 11), (a + 34, b + h - 17), (a + w - 18, b + h - 17)): s.circle(*q, 5.4, GO)
        leaf(a + 34 + (w - 52) / 2, b + h * .47, w * .0098, 0, GO, '#c98a12'); s.path(f'M{a+3} {b+13}a10 10 0 0 1 10 -10H{a+w*.5}', stroke='#b7a4ff', sw=3)
HL, HR = (PX0 + 3, CY + .015 * CS), (1184, 1800)
s.ellipse(CX, FY + 3, 132, 12, '#7a3fa0', opacity=.45)
s.arm(CX - .46 * CS, CY + .10 * CS, CX - .80 * CS, CY + .44 * CS, *HL, size=CS, color=CC); s.arm(CX + .46 * CS, CY + .09 * CS, CX + .84 * CS, CY + .08 * CS, *HR, size=CS, color=CC)
s.chip(CX, CY, CS, mood='joy', color=CC, shoes='#ffc63a', arms=False, look=(5, -5), shadow=False)
MA, MD, MW = '#b3123f', '#7c0b33', '#fff4ec'                                   # maroon wool with white stripes
def scarf():
    with s.at(CX, CY, K_):
        TL = 'M-78 88C-96 104 -118 96 -146 104L-140 131C-114 122 -88 132 -64 108Z'; TS = 'M-82 98C-88 116 -108 124 -116 148L-92 160C-82 138 -64 132 -56 106Z'
        s.path(TL, MD)
        with clipped(TL): s.path('M-98 90L-90 134L-101 134L-109 90ZM-122 90L-116 134L-126 136L-132 90Z', '#e6c8d6')
        s.path(''.join(f'M{-146+i*1.1:.1f} {106+i*4.7:.1f}l-9 2.4' for i in range(6)), stroke=MD, sw=2.8)
        s.path(TS, MA)
        with clipped(TS): s.path('M-110 114L-56 132L-60 142L-114 124ZM-122 134L-70 152L-74 161L-126 144Z', MW); s.path('M-66 100C-70 130 -92 138 -100 160L-84 168L-44 100Z', MD, opacity=.35)
        s.path(''.join(f'M{-115+i*4.4:.1f} {149+i*2.2:.1f}l-4 8.6' for i in range(6)), stroke=MA, sw=2.9)
        BD = 'M-107 54C-64 82 64 82 107 54C112 66 111 82 105 92C62 121 -62 121 -105 92C-111 82 -112 66 -107 54Z'; s.path(BD, MA)
        with clipped(BD): s.path(''.join(P((x - w, 40), (x + w, 40), (x + w + sk, 130), (x - w + sk, 130)) for x, w, sk in ((-88, 5, 6), (-58, 6, 4), (-22, 6.5, 2), (16, 6.5, -1), (54, 6, -4), (87, 5, -6))), MW); s.path('M-110 92C-62 124 62 124 110 92V130H-110ZM60 40H120V130H84Z', MD, opacity=.38)
        s.path('M-101 60C-62 85 62 85 101 60', stroke='#e2577e', sw=3, opacity=.9)
        s.path('M-96 76Q-78 68 -56 80Q-50 96 -58 110Q-78 116 -92 104Q-100 90 -96 76Z', MA); s.path('M-76 73L-66 76L-70 111L-80 110Z', MW); s.path('M-60 78Q-52 96 -58 110Q-70 114 -80 111Q-64 102 -60 78Z', MD, opacity=.45)
def hat():
    """white hard hat with a lamp, as worn by the crew of the robot cranes"""
    with s.at(CX, CY, K_, -3):
        s.path('M-84 -99C-86 -166 86 -166 84 -99Z', '#fffaff'); s.path('M22 -147C62 -140 85 -126 84 -99H40C44 -120 38 -136 22 -147Z', '#cdb5e8'); s.path('M-15 -99V-147Q0 -155 15 -147V-99Z', '#f0e2fa'); s.path('M7 -99V-151Q12 -149 15 -147V-99Z', '#cdb5e8')
        s.path('M-84 -108H84L84 -96H-84Z', '#ff4f8e'); s.path('M34 -108H84V-96H38Z', '#c42b6c'); s.path('M-108 -92Q-104 -103 -84 -102H84Q104 -103 108 -92Q0 -80 -108 -92Z', '#fffaff'); s.path('M24 -102H84Q104 -103 108 -92Q66 -86 22 -85Z', '#cdb5e8')
        s.path('M-62 -116C-60 -130 -48 -138 -34 -141', stroke='#ffffff', sw=6)
        s.circle(0, -119, 29, '#fff3bf', opacity=.45); s.circle(0, -119, 19, PL1); s.circle(0, -119, 14, '#ffe27a'); s.circle(-3, -122, 8, '#fffbe6')
scarf(); hat()
s.glove(*HL, CS); tome(1212, 1716, 116, 144, 13); s.glove(*HR, CS)
ENDS = ' stroke-linecap="round" stroke-linejoin="round"'                    # said once for the whole picture, which keeps the file small
s.out = [f'<g{ENDS}>'] + [q.replace(ENDS, '') for q in s.out] + ['</g>']
s.save('/home/user/sky-book/art/open-chicago.svg')
