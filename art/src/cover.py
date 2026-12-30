"""Front cover A, "The pop-up book": a giant picture book opens on a hilltop, campus landmarks fold up from its pages, and the
night sky itself pours out of the fold, one star for every GPU counted in data/totals.json.

python3 cover.py           writes art/cover.svg, exact for any counts
python3 cover.py refresh   only after moving something that stands in front of the sky: looks at the picture and rewrites FREE below"""
import sys; sys.path.insert(0, '/home/user/sky-book/kit')
from kit import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1700, 2200
COUNTS = {k: int(n) for k, n in json.load(open('/home/user/sky-book/data/totals.json')).items()}; N = sum(COUNTS.values())
MASK = 'refresh' in sys.argv[1:]
s = Scene('cover', 'coral-dusk', w=W, h=H, title='A Sky Full of GPUs',
          desc=f'A giant picture book lies open on a hilltop at night. Campus landmarks of cut paper pop up from its pages, and out of its fold pours a glowing river of {N:,} stars, one for each GPU counted in the book, that swirls up and fills the sky. Chip, a small coral GPU character, has just sent a paper boat with a little teal Chip up the river, while a child and a cat look on.')

# ================================================================ small helpers
def pg(*p): return 'M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in p) + 'Z'
def bx(x, y, w, h): return f'M{f1(x)} {f1(y)}h{f1(w)}v{f1(h)}h{f1(-w)}Z'
def ell(x, y, a, b=None): b = b or a; return f'M{f1(x-a)} {f1(y)}a{f1(a)} {f1(b)} 0 1 0 {f1(2*a)} 0a{f1(a)} {f1(b)} 0 1 0 {f1(-2*a)} 0Z'
def sm(p, close=False, k=1/6):
    """smooth curve through points"""
    n = len(p); d = f'M{f1(p[0][0])} {f1(p[0][1])}'; g = (lambda i: p[i % n]) if close else (lambda i: p[max(0, min(n - 1, i))])
    for i in range(n if close else n - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        d += f'C{f1(b[0]+(c[0]-a[0])*k)} {f1(b[1]+(c[1]-a[1])*k)} {f1(c[0]-(e[0]-b[0])*k)} {f1(c[1]-(e[1]-b[1])*k)} {f1(c[0])} {f1(c[1])}'
    return d + ('Z' if close else '')
def smu(p):
    """closed smooth curve through unevenly spaced points: handles never longer than a third of their own span"""
    n = len(p); d = f'M{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n):
        a, b, c, e = p[i - 1], p[i], p[(i + 1) % n], p[(i + 2) % n]; L = math.hypot(c[0]-b[0], c[1]-b[1]) / 3; u = math.hypot(c[0]-a[0], c[1]-a[1]) or 1; v = math.hypot(e[0]-b[0], e[1]-b[1]) or 1
        d += f'C{f1(b[0]+(c[0]-a[0])/u*L)} {f1(b[1]+(c[1]-a[1])/u*L)} {f1(c[0]-(e[0]-b[0])/v*L)} {f1(c[1]-(e[1]-b[1])/v*L)} {f1(c[0])} {f1(c[1])}'
    return d + 'Z'
def stops(cs): return ''.join(f'<stop offset="{o:.3g}" stop-color="{c[:7]}"' + (f' stop-opacity="{op:.2g}"' if op < 1 else '') + '/>' for o, c, op in cs)
def lin(x1, y1, x2, y2, *cs):
    """gradient in page (or group) units; cs = (offset, colour[, opacity])"""
    i = s._id(); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}">{stops([(*c, 1)[:3] for c in cs])}</linearGradient>'); return f'url(#{i})'
def rad(x, y, r, *cs, sy=1):
    i = s._id(); t = f' gradientTransform="translate(0 {f1(y*(1-sy))}) scale(1 {sy})"' if sy != 1 else ''
    s.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}"{t}>{stops([(*c, 1)[:3] for c in cs])}</radialGradient>'); return f'url(#{i})'
def spline(P, n=24):
    """points of a smooth curve through P (any number of coordinates)"""
    out = []
    for i in range(len(P) - 1):
        q = lambda j: P[max(0, min(len(P) - 1, j))]
        a, b, c, e = q(i - 1), q(i), q(i + 1), q(i + 2)
        for m in range(n):
            t = m / n; out.append(tuple(.5 * (2*b[k] + (c[k]-a[k])*t + (2*a[k]-5*b[k]+4*c[k]-e[k])*t*t + (3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in range(len(b))))
    return out + [tuple(P[-1])]

# ================================================================ the river of stars, as fields on a grid of 4 units with a rim of 48 around the page
CRX, CRY = 885, 1768                                              # the opening in the fold of the book
g, PAD = 4, 48; nx, ny = (W + 2*PAD) // g + 1, (H + 2*PAD) // g + 1
X, Y = np.meshgrid(np.arange(nx, dtype=np.float32) * g - PAD, np.arange(ny, dtype=np.float32) * g - PAD)
MAIN = [(885, 1768, 250), (890, 1700, 214), (914, 1600, 182), (944, 1490, 184), (950, 1380, 206), (926, 1262, 250), (908, 1150, 306), (950, 1036, 364), (1076, 930, 414), (1238, 824, 440),
        (1384, 694, 446), (1474, 538, 436), (1508, 362, 428), (1494, 190, 432), (1430, 30, 446), (1330, -140, 460)]       # x, y, width
SPX, SPY = 262, 868
def spiral(r0, r1, turns, w0, w1, n=64):
    return [(SPX + r*math.cos(a), SPY + r*math.sin(a)*.9, w0 + (w1-w0)*t) for t in [i/n for i in range(n+1)] for r, a in [(r0 + (r1-r0)*t**.85, math.pi*.5 + turns*2*math.pi*t)]]
ARM = [(1040, 985, 300), (870, 996, 250), (720, 976, 190), (570, 966, 140), (415, 988, 104)] + spiral(145, 10, 1.72, 76, 34)
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def along(P, n):
    """for every grid point: signed distance to the stroke P, position along it, its width there, its length"""
    Q = np.array(spline(P, n), np.float32); T = np.gradient(Q[:, :2], axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    U = np.concatenate([[0], np.cumsum(np.hypot(np.diff(Q[:, 0]), np.diff(Q[:, 1])))]).astype(np.float32); best = np.full(X.shape, 1e9, np.float32); idx = np.zeros(X.shape, np.int32)
    for i in range(len(Q)): d = (X - Q[i, 0])**2 + (Y - Q[i, 1])**2; m = d < best; best[m] = d[m]; idx[m] = i
    v = (X - Q[idx, 0]) * -T[idx, 1] + (Y - Q[idx, 1]) * T[idx, 0]; return np.sqrt(best) * np.where(v < 0, -1, 1), U[idx], Q[idx, 2], float(U[-1])
def noise(a, b, seed):
    G = np.random.default_rng(seed).random((256, 256), dtype=np.float32); i, j = np.floor(a).astype(int), np.floor(b).astype(int); p, q = a - i, b - j; p = p*p*(3-2*p); q = q*q*(3-2*q); h = lambda m, n: G[(i+m) % 256, (j+n) % 256]
    return (h(0, 0)*(1-p) + h(1, 0)*p)*(1-q) + (h(0, 1)*(1-p) + h(1, 1)*p)*q
def blur(F, n):
    for _ in range(n):
        F = F.copy(); F[1:-1] = (F[:-2] + 2*F[1:-1] + F[2:]) / 4; F[:, 1:-1] = (F[:, :-2] + 2*F[:, 1:-1] + F[:, 2:]) / 4
    return F
D1, U1, W1, _ = along(MAIN, 24); D2, U2, W2, L2 = along(ARM, 8); T1, T2 = D1 / (W1 / 2), D2 / (W2 / 2)

def contour(F, level, tol=.9):
    """closed smooth outlines of the region F < level (marching squares, then thinned)"""
    A = F - level; S = A < 0; G_ = g * STEP; nxt, xy = {}, {}
    def cut(i, j, k):                                              # crossing on edge k of a cell: 0 top, 1 right, 2 bottom, 3 left
        (i0, j0), (i1, j1) = [((i, j), (i, j+1)), ((i, j+1), (i+1, j+1)), ((i+1, j), (i+1, j+1)), ((i, j), (i+1, j))][k]; key = (i0, j0, i1)
        if key not in xy: u, v = float(A[i0, j0]), float(A[i1, j1]); t = u / (u - v); xy[key] = ((j0 + (j1-j0)*t)*G_ - PAD, (i0 + (i1-i0)*t)*G_ - PAD)
        return key
    turn = {1: ((3, 2),), 2: ((2, 1),), 3: ((3, 1),), 4: ((1, 0),), 5: ((3, 0), (1, 2)), 6: ((2, 0),), 7: ((3, 0),), 8: ((0, 3),), 9: ((0, 2),), 10: ((0, 1), (2, 3)), 11: ((0, 1),), 12: ((1, 3),), 13: ((1, 2),), 14: ((2, 3),)}
    code = S[:-1, :-1]*8 + S[:-1, 1:]*4 + S[1:, 1:]*2 + S[1:, :-1]*1
    for i, j in np.argwhere((code > 0) & (code < 15)).tolist():
        for a, b in turn[int(code[i, j])]: nxt[cut(i, j, a)] = cut(i, j, b)
    def thin(P):                                                   # Douglas-Peucker, no gap wider than 90
        keep = {0, len(P)-1}; st = [(0, len(P)-1)]
        while st:
            a, b = st.pop(); (x0, y0), (x1, y1) = P[a], P[b]; L = math.hypot(x1-x0, y1-y0); m, mi = 0, None
            for i in range(a+1, b):
                d = abs((P[i][0]-x0)*(y1-y0) - (P[i][1]-y0)*(x1-x0)) / L if L > 1 else math.hypot(P[i][0]-x0, P[i][1]-y0)
                if d > m: m, mi = d, i
            if b - a > 1 and (m > tol or (b - a)*G_ > 90): mi = mi if m > tol else (a + b)//2; keep.add(mi); st += [(a, mi), (mi, b)]
        return [P[i] for i in sorted(keep)]
    out = []
    while nxt:
        k0, k = nxt.popitem(); L = [k0]
        while k != k0: L.append(k); k = nxt.pop(k)
        if len(L) > 8: P = [xy[q] for q in L]; out.append(P + [P[0]])
    return ''.join(smu(thin(L)[:-1]) for L in sorted(out, key=len, reverse=True))
STEP = 3

# layers of cut paper around the current: level 0 is the edge of the bed, the next ones lie about SG units further out each
SG = 9.5 + 50 * ss(-Y, -1190, -760); F1 = (np.abs(D1) - W1/2) / SG + 40 * ss(Y, CRY - 40, CRY + 10)
EL = np.sqrt(((X - CRX) / 176)**2 + ((Y - CRY) / 60)**2); F0 = (EL - 1) / .125
F2 = (np.abs(D2) - W2/2) / (9.5 + 22 * ss(-Y, -1030, -930)) + .4
def smin(a, b, k): h = np.clip(.5 + .5*(b - a)/k, 0, 1); return b + (a - b)*h - k*h*(1 - h)
FB = blur(smin(smin(F1, F0, 1.6), F2, 1.4), 14); FL = FB[::STEP, ::STEP].copy(); m_ = (ss(-Y, -900, -620) * ss(X, 420, 640))[::STEP, ::STEP]; FL = FL*(1-m_) + blur(FL, 60)*m_; FL[[0, -1]] = 99; FL[:, [0, -1]] = 99
WARM = ['#fff3c4', '#ffd45f', '#ffa04e', '#ff6c70', '#d83f97', '#7e2db8', '#24127e']        # the rings of the opening, from the page inwards
NIGHTS = ['#190f58', '#1f126c', '#271682', '#301b96', '#3a21a8', '#4427b6', '#4d2dc0']        # the same layers high up in the sky
def river_layers():
    dark = lin(0, 1080, 0, 880, (0, '#0c0636', 0), (1, '#0c0636', .30))
    for k, lv in enumerate((5.6, 4.6, 3.7, 2.8, 1.9, 1, 0)):
        ch = WARM[k:-1] if k < 6 else WARM[6:]; n = len(ch); st = [(0, ch[0])] + [(.16 + .62*i/n, c) for i, c in enumerate(ch[1:], 1)] + [(1, NIGHTS[k])]
        i = s._id('r'); s.defs.append(f'<path id="{i}" d="{contour(FL, lv + .0137)}"/>'); s.raw(f'<use href="#{i}" x="-5" y="-7" fill="{dark}"/><use href="#{i}" fill="{lin(0, 1300, 0, 905, *st)}"/>')
    for lv, a, b in ((-1.3, '#2b178c', '#5a35cc'), (-2.5, '#321b9a', '#6d42da')): s.path(contour(FL, lv + .0137), lin(0, 1300, 0, 905, (0, a), (1, b)))
    # a strip of coloured paper under every strand of stars, so that gold shines warm and mint shines cool
    bed = s.clip(f'<path d="{contour(FL - 4*ss(-Y[::STEP, ::STEP], -1030, -760), -.3)}"/>'); s.raw(f'<g clip-path="{bed}">')
    P = spline([(690, 976, 60)] + ARM[3:], 5); n = len(P)
    for k, c in enumerate(('#3a46d4', '#2f68e0', '#3590e6')): s.path(ribbon([(x, y, W_*(1.06 - k*.30)*min(1, .2 + i/16)) for i, (x, y, W_) in enumerate(P)]), c, opacity=.42)
    for m, w, cs in ((.74, .20, ('#3b3fd0', '#2f5fdc', '#2f86e6')), (-.06, .36, ('#8a3cc8', '#b13fb4', '#d24a9c')), (.36, .21, ('#6a48e2', '#7d5cf0', '#9a7cff')), (-.47, .13, ('#6a48e2', '#7d5cf0', '#8f70fa'))):
        for k, c in enumerate(cs): s.path(strand(m, w*(1 - k*.30)), lin(0, 1760, 0, 760, (0, c, .34), (.45, c, .5), (1, c, .62)))
    s.raw('</g>')

def ribbon(Q):
    """outline of a band through dense points (x, y, width)"""
    A, B = [], []
    for i, (x, y, W_) in enumerate(Q): a, b = Q[max(0, i-1)], Q[min(len(Q)-1, i+1)]; h = math.hypot(b[0]-a[0], b[1]-a[1]) or 1; nx_, ny_ = -(b[1]-a[1])/h, (b[0]-a[0])/h; A.append((x + nx_*W_/2, y + ny_*W_/2)); B.append((x - nx_*W_/2, y - ny_*W_/2))
    return sm(A[::2]) + 'L' + sm(B[::2][::-1])[1:] + 'Z'
def wob(u): return .22*np.sin(u/210 + .8) + .10*np.sin(u/83)
def strand(m, w):
    """outline of the strip of the current whose middle lies at m, half width w (both in half widths of the current)"""
    Q = spline(MAIN, 6); u = 0; A, B = [], []
    for i, (x, y, W_) in enumerate(Q):
        a, b = Q[max(0, i-1)], Q[min(len(Q)-1, i+1)]; h = math.hypot(b[0]-a[0], b[1]-a[1]) or 1; nx_, ny_ = -(b[1]-a[1])/h, (b[0]-a[0])/h
        if i: u += math.hypot(x - Q[i-1][0], y - Q[i-1][1])
        c = m - float(wob(u)); e = w * min(1, .25 + u/160); A.append((x + nx_*W_/2*(c - e), y + ny_*W_/2*(c - e))); B.append((x + nx_*W_/2*(c + e), y + ny_*W_/2*(c + e)))
    return sm(A[1:]) + 'L' + sm(B[1:][::-1])[1:] + 'Z'

# ================================================================ the words, and how far every point of the page is from them
FS, TX, B1, B2, FS2, B3, B4 = 240, 96, 300, 520, 46, 632, 690                # sizes, left edge, base lines
WORDS = [(TX, B1, 'A Sky Full', FS, 900), (TX, B2, 'of GPUs', FS, 900), (TX + 4, B3, '30 American universities, 60 professors and', FS2, 700), (TX + 4, B4, '120 AI papers, in plain words and full color', FS2, 700)]
def letters():
    """distance to the nearest letter"""
    im = Image.new('L', (W + 2*PAD, H + 2*PAD), 0); d = ImageDraw.Draw(im)
    for x, y, t, fs, wg in WORDS: d.text((x + PAD, y + PAD), t, font=ImageFont.truetype(f'/home/user/sky-book/fonts/static-gab-{wg}.ttf', fs), fill=255, anchor='ls')
    return dist(np.array(im.resize((nx, ny), Image.BOX)) > 24)

# ================================================================ the stars: how dense, where, how big, which family
# FREE: for every 8 units of height the stretches of open sky, read from the picture itself by refresh()
#FREE<
FREE = ('1008:0-90,210-1344,1611-1700;1016:0-101,226-1331,1597-1700;1024:0-114,268-482,577-1318,1576-1700;1032:0-126,616-1304,1556-1700;1040:0-138,647-1290,1535-1700;1048:0-149,675-1275,1514-1700;1056:0-162,70'
        '2-1260,1493-1700;1064:0-178,724-1245,1471-1492,1501-1700;1072:0-196,740-1229,1449-1484,1509-1700;1080:0-217,749-1213,1429-1476,1518-1700;1088:0-217,259-320,480-523,568-587,754-1197,1433-1469,1526-1632'
        ',1638-1700;1096:0-213,267-327,385-435,485-527,572-610,756-1182,1439-1461,1527-1626,1637-1700;1104:0-210,275-334,392-440,490-532,576-614,756-1168,1519-1575,1582-1619,1634-1700;1112:0-207,283-341,398-44'
        '6,495-536,580-617,757-1153,1511-1576,1589-1613,1631-1700;1120:0-203,291-348,405-451,500-541,584-620,659-677,757-1138,1314-1332,1503-1578,1595-1607,1629-1700;1128:0-201,299-355,443-457,506-545,588-624,'
        '662-684,757-1121,1290-1326,1495-1557,1563-1580,1626-1700;1136:0-64,75-122,129-198,307-337,511-550,592-627,665-688,758-1092,1277-1320,1487-1547,1629-1700;1144:0-68,85-119,129-195,516-554,596-631,668-69'
        '2,758-1068,1272-1314,1479-1542,1650-1700;1152:0-73,96-115,129-186,521-559,600-624,671-695,759-1059,1267-1308,1482-1533,1658-1700;1160:0-78,166-179,526-563,604-618,674-698,760-934,945-1052,1203-1217,12'
        '61-1302,1489-1524,1625-1700;1168:0-83,160-173,531-568,677-700,761-914,954-1048,1177-1212,1256-1296,1487-1515,1587-1700;1176:0-87,146-166,554-572,681-702,763-875,965-1046,1173-1207,1251-1290,1340-1360,'
        '1483-1505,1578-1700;1184:0-76,141-161,565-577,684-704,764-875,978-1045,1171-1203,1246-1284,1334-1366,1477-1496,1568-1700;1192:0-65,129-163,687-706,766-823,843-868,978-1045,1171-1198,1240-1278,1327-136'
        '6,1558-1627,1632-1667,1673-1700;1200:0-59,104-173,693-708,769-820,973-1045,1171-1193,1235-1272,1321-1365,1552-1627,1636-1656,1672-1700;1208:0-180,771-820,975-1045,1171-1188,1230-1266,1314-1358,1557-16'
        '03,1667-1700;1216:0-54,60-180,774-828,997-1045,1171-1184,1225-1260,1308-1350,1568-1599,1662-1700;1224:0-55,66-96,100-180,777-836,1002-1045,1219-1254,1301-1343,1518-1588,1661-1700;1232:0-58,73-90,100-1'
        '27,140-180,781-840,856-870,1003-1045,1214-1248,1294-1335,1508-1576,1672-1700;1240:0-61,98-121,153-171,785-842,859-872,1216-1242,1288-1328,1499-1565,1677-1700;1248:0-63,789-845,1033-1045,1281-1321,1489'
        '-1553,1637-1700;1256:0-44,793-850,1030-1046,1479-1542,1625-1700;1264:0-40,797-849,1026-1046,1491-1531,1613-1700;1272:0-114,801-822,1023-1038,1489-1519,1600-1700;1280:0-127,805-822,1020-1033,1486-1508,'
        '1635-1700;1288:0-140,809-831,1482-1497,1645-1658,1676-1700;1296:0-153,812-839,1034-1047;1304:0-157,815-846,1032-1048;1312:0-29,60-80,92-137,835-854,1034-1048;1320:0-20,108-131,1032-1049;1328:1021-1049'
        ';1336:1003-1050;1344:975-1050;1352:961-1050;1360:913-1050;1368:909-1050;1376:902-1050;1384:896-1049;1392:924-1049;1400:927-1048;1408:927-1047;1416:926-1046;1424:919-1045;1432:886-1044;1440:874-1043;14'
        '48:869-1042;1456:868-1040;1464:867-1039;1472:867-1038;1480:866-1036;1488:866-1034;1496:865-1033;1504:864-1031;1512:864-1029;1520:863-1027;1528:862-1024;1536:861-1022;1544:860-1020;1552:859-1018;1560:8'
        '58-1015;1568:857-1013;1576:855-1010;1584:853-1008;1592:851-1006;1600:849-1004;1608:846-1002;1616:842-1000;1624:837-998;1632:830-997;1640:817-996;1648:799-995;1656:796-994;1664:793-994;1672:790-993;168'
        '0:787-993;1688:784-993;1696:781-993;1704:778-994;1712:774-997;1720:767-1002;1728:755-1014;1736:740-1030;1744:727-1042;1752:719-1050;1760:714-1055;1768:714-1055;1776:719-1050;1784:727-1042;1792:739-103'
        '0;1800:757-1011;1808:781-986;1816:824-945')
#FREE>
def dist(M, R=60):
    """distance of every grid point to the nearest True point, exact up to R cells"""
    idx = np.arange(nx); L = np.maximum.accumulate(np.where(M, idx, -10**6), 1); Q = np.minimum.accumulate(np.where(M, idx, 10**6)[:, ::-1], 1)[:, ::-1]
    h2 = np.minimum(np.minimum(idx - L, Q - idx), 1000).astype(np.float32)**2; out = np.full(M.shape, 1e6, np.float32)
    for k in range(-R, R + 1): a = h2[max(0, k):ny + min(0, k)]; b = out[max(0, -k):ny - max(0, k)]; np.minimum(b, a + k*k, out=b)
    return np.sqrt(out) * g
def room():
    """how far every point is from paper, people and plants in front of the sky"""
    M = np.ones(X.shape, bool)
    if not FREE: return np.where(Y < 1000, 60., 0)
    rows = {int(q.split(':')[0]): [tuple(map(int, v.split('-'))) for v in q.split(':')[1].split(',') if v] for q in FREE.split(';')}; top = min(rows)
    for j in range(ny):
        y = j*g - PAD
        if y < top: M[j] = False; continue
        for x0, x1 in rows.get(y // 8 * 8, ()): M[j, (X[j] >= x0) & (X[j] <= x1)] = False
    return dist(M, 12)
def density():
    prof = lambda t, p, k: 1 / (1 + k * np.abs(t)**p); sharp = ss(U2, 520, 700)
    streak = .62*noise(U1/210, T1*7 + 40, 11) + .38*noise(U1/90, T1*15 + 60, 12); clump = noise(U1/330 + 9, T1*1.7 + 30, 13)
    rift = np.exp(-((T1 - .20*np.sin(U1/250 + .6) - .05) / .13)**2) * ss(U1, 820, 1150) * (1 - ss(U1, 2150, 2500)) * (.55 + .45*noise(U1/120, T1*3 + 8, 14))
    a = prof(T1, 3.4, 3.8) * (.24 + 1.28*streak) * (.72 + .5*clump) * (1 - .6*rift)
    b = (prof(T2, 3.2, 3)*(1 - sharp) + prof(T2, 4.2, 5)*sharp*1.12) * (.45 + .9*(.6*noise(U2/160, T2*5 + 20, 21) + .4*noise(U2/70, T2*9 + 50, 22))) * (.86 - .25*ss(U2, 250, 620) + .2*ss(U2, 620, 900))
    D = np.maximum(a, b); D = D + (.03 + .05*noise(X/170 + 5, Y/120 + 5, 31)) * (1 - np.clip(D, 0, 1))
    glow = np.hypot((X - 900) / 1.05, Y - 1700); inbed = FB < -.62
    D = np.where(inbed, D, D * ss(glow, 560, 800) * (1 - .9*ss(Y, 1060, 1330)) * np.where(FB < 5.7, 1 - ss(Y + 13*np.maximum(FB, 0), 985, 1072), 1))                                          # stars drown in the glow of the book, except on the dark bed
    D = np.where(LD < 17, 0, np.maximum(D * ss(LD, 14, 150), .016 * (Y < 960)))               # thin out softly around the letters
    edge = np.minimum(np.minimum(X, W - X), Y); return np.where((edge < 9) | (RM < 8.500) | (Y > CRY + 64), 0, D), a, b
def place(D, n):
    """n stars: a few big ones first, then dust, each at a distance that follows the local density"""
    rn = random.Random(4); w = D**.75; big = []
    for c in np.random.default_rng(3).choice(D.size, 60000, p=(w / w.sum()).ravel()).tolist():
        k = len(big); j, i = divmod(c, nx); x, y = i*g - PAD + rn.uniform(-2, 2), j*g - PAD + rn.uniform(-2, 2)
        if k >= int(n * .026): break
        z, gap = (13, 120) if k < n * .002 else (9, 56) if k < n * .008 else (6.4, 24)
        z *= rn.uniform(.92, 1.08)
        if RM[j, i] > z + 6 and LD[j, i] > z + 16 and 16 < x < W - 16 and y > 16 and all(abs(a - x) + abs(b - y) > max(gap, z + q + 5) for a, b, q in big): big.append((x, y, z))
    near = {}
    for x, y, z in big:
        for a in range(int((x - 44) // 80), int((x + 44) // 80) + 1):
            for b in range(int((y - 44) // 80), int((y + 44) // 80) + 1): near.setdefault((a, b), []).append((x, y, z))
    w = D**.85; w = (w / w.sum()).ravel(); m = math.sqrt(.7 * D.sum() * g * g / n) * .94; lo, hi, best = 0, 99, None
    for turn in range(14):
        rg = np.random.default_rng(1); c = rg.choice(D.size, 300000, p=w); px = (c % nx) * g - PAD + rg.uniform(-g/2, g/2, c.size); py = (c // nx) * g - PAD + rg.uniform(-g/2, g/2, c.size)
        q_ = np.clip(m / np.sqrt(np.maximum(D, 1e-5)), m, 64).ravel()[c]; cell = {}; out = []
        for x, y, q in zip(px.tolist(), py.tolist(), q_.tolist()):
            if any(abs(a - x) + abs(b - y) < z + 3 + q*.35 for a, b, z in near.get((int(x // 80), int(y // 80)), ())): continue
            i, j, k, q2, ok = int(x // m), int(y // m), int(q / m) + 1, q*q, True
            for a in range(i - k, i + k + 1):
                for b in range(j - k, j + k + 1):
                    for ox, oy in cell.get((a, b), ()):
                        if (ox - x)**2 + (oy - y)**2 < q2: ok = False; break
                    if not ok: break
                if not ok: break
            if ok: cell.setdefault((i, j), []).append((x, y)); out.append((x, y, 0))
        have = len(out) + len(big)
        if have >= n: best, lo = out, max(lo, m)
        else: hi = min(hi, m)
        if best is not None and len(best) + len(big) < n * 1.025: break
        m = min(hi * .998, max(lo * 1.002, m * math.sqrt(have / (n * 1.01))))
    rn.shuffle(best); return big + best[:n - len(big)]
def sizes(P):
    """a star is never larger than the room it has"""
    rn = random.Random(6); cell = {}; Z = []
    for p in P: cell.setdefault((int(p[0] // 24), int(p[1] // 24)), []).append(p)
    for x, y, z in P:
        if not z:
            i, j, b = int(x // 24), int(y // 24), 30
            for a in range(i - 1, i + 2):
                for c in range(j - 1, j + 2):
                    for q in cell.get((a, c), ()):
                        if q[0] != x or q[1] != y: d = abs(q[0] - x) + abs(q[1] - y); b = min(b, (d - q[2] - .6) * 2 if q[2] else d)
            z = max(1.6, min(.465 * b, rn.choice([3.6, 4, 4.4, 4.8, 5.4])))
        Z.append(z)
    return Z
def families(P, a, b):
    """every family has its own strand in the current, with speckled borders; the numbers are exact whatever they are"""
    ii = np.array([int(round((p[1] + PAD) / g)) * nx + int(round((p[0] + PAD) / g)) for p in P]); t, u, t2, u2 = (v.ravel()[ii] for v in (T1, U1, T2, U2)); A, B = a.ravel()[ii], b.ravel()[ii]; arm = B > A
    t = t + wob(u); G = lambda x, m, w: np.exp(-((x - m) / w)**2); far = 1 - ss(np.maximum(A, B), .05, .24)
    main = {'H200': 1.25*G(t, -.06, .26) + .35*(1 - ss(u, 150, 700)), 'H100': 1.15*G(t, .36, .22) + .62*G(t, -.46, .16) + .1, 'B200': .95*ss(np.abs(t), .55, .95) + .25, 'GH200': 1.2*G(t, .72, .13) + .1, 'B300': .2 + .35*(1 - ss(u, 100, 900))}
    side = {'H200': .35 + 0*t2, 'H100': .95*G(t2, 0, .5) + .2, 'B200': .35 + .75*(1 - ss(u2, 200, 640)), 'GH200': .95*ss(u2, 420, 760) + .1, 'B300': .2 + 0*t2}
    wide = {'H200': .55, 'H100': .62, 'B200': .6, 'GH200': .5, 'B300': .3}; fam = [f for f in COUNTS if COUNTS[f] > 0]; K = len(fam); need = np.array([COUNTS[f] for f in fam]); rg = np.random.default_rng(8)
    S = np.stack([np.where(arm, side.get(f, .3 + 0*t), main.get(f, .3 + 0*t)) * (1 - far) + wide.get(f, .5) * far for f in fam], 1) + rg.gumbel(size=(len(P), K)) * (.16 + .16*far)[:, None]; lam = np.zeros(K)
    for it in range(3000):
        err = need - np.bincount((S + lam).argmax(1), minlength=K)
        if not err.any(): break
        lam += np.clip(err / need, -1, 1) * .12 * .997**it
    f = (S + lam).argmax(1)
    while True:                                                    # settle the last few by moving the least attached stars
        err = need - np.bincount(f, minlength=K)
        if not err.any(): return fam, f.tolist()
        p, q = int(err.argmin()), int(err.argmax()); m = np.where(f == p)[0]; loss = S[m, p] + lam[p] - S[m, q] - lam[q]; f[m[loss.argsort()[:min(-err[p], err[q])]]] = q
def num(v):
    q = ('%.1f' % v).rstrip('0').rstrip('.'); q = q.replace('0.', '.') if q.startswith(('0.', '-0.')) else q; return '0' if q in ('-0', '', '-') else q
def rel(*v):
    o = last = ''
    for w in v: q = num(w); o += q if not o or q[0] == '-' or (q[0] == '.' and '.' in last) else ' ' + q; last = q
    return o
def draw_stars():
    global LD, RM, STARS; LD, RM = letters(), room(); D, a, b = density(); P = place(D, N); Z = sizes(P); fam, F = families(P, a, b); d = [''] * len(fam); STARS = [(x, y, z, fam[f]) for (x, y, _), z, f in zip(P, Z, F)]
    for x, y, z, f in sorted(zip([p[0] for p in P], [p[1] for p in P], Z, F), key=lambda q: (q[1] // 40, q[0])):
        e = round(z * max(.30, min(.41, .41 - .035*(z - 2.8))), 1); q = round(z - e, 1); d[f] += f'M{num(x)} {num(y-e-q)}l' + rel(e, q, q, e, -q, e, -e, q, -e, -q, -q, -e, q, -e) + 'Z'
    for f, t in zip(fam, d): assert t.count('M') == COUNTS[f]; s.raw(f'<path d="{t}" fill="{GPU_COL.get(f, "#ffffff")}" data-stars="{f}:{COUNTS[f]}"/>')
def letter_paths():
    from fontTools.ttLib import TTFont; from fontTools.pens.svgPathPen import SVGPathPen; from fontTools.pens.transformPen import TransformPen
    F = TTFont('/home/user/sky-book/fonts/static-gab-900.ttf'); G = F.getGlyphSet(); cm = F.getBestCmap(); d = ''
    for x, y, t, fs, wg in WORDS[:2]:
        f = ImageFont.truetype('/home/user/sky-book/fonts/static-gab-900.ttf', fs); k = fs / F['head'].unitsPerEm
        for i, ch in enumerate(t):
            if ch != ' ': pen = SVGPathPen(G, ntos=lambda v: f1(v)); G[cm[ord(ch)]].draw(TransformPen(pen, (k, 0, 0, -k, x + f.getlength(t[:i+1]) - f.getlength(ch), y))); d += pen.getCommands()
    return d
def word_shadow():
    i = s._id('w'); s.defs.append(f'<path id="{i}" d="{letter_paths()}"/>'); s.raw(f'<use href="#{i}" x="0" y="15" fill="#080430" opacity=".5"/><use href="#{i}" x="0" y="6" fill="#ff8fa6"/><use href="#{i}" fill="#1a0d58"/>')
def draw_words():
    for (x, y, t, fs, wg), c in zip(WORDS, ('#ffffff', '#ffffff', '#ffe680', '#ffe680')): s.label(x, y - fs*.345, t, size=fs, anchor='start', color=c, weight=wg)

# ================================================================ pop-ups: folded card, the half towards the fold of the book is lit (drawn with the light on the right; flip for the right page)
PAPER = '#fff6e2'
def warm(c, t=.3): return mix(c, '#ffd98a', t)
def cool(c, t=.4): return mix(c, '#4a1f8c', t)
def both(L, Rr, cl, cr):
    """left half in shade, right half in the light of the fold"""
    s.path(L, cl); s.path(Rr, cr)
def halves(y0, y1, w0, w1=None):
    """the two halves of a (tapered) storey: y0 bottom, y1 top, half widths"""
    w1 = w0 if w1 is None else w1; return pg((-w0, y0), (0, y0), (0, y1), (-w1, y1)), pg((0, y0), (w0, y0), (w1, y1), (0, y1))
def archd(x, y, w, h):
    """round-headed opening, x = centre, y = sill"""
    r = w / 2; return f'M{f1(x-r)} {f1(y)}V{f1(y-h+r)}a{f1(r)} {f1(r)} 0 0 1 {f1(w)} 0V{f1(y)}Z'
def pointed(x, y, w, h): r = w / 2; k = min(h * .5, w * .95); return f'M{f1(x-r)} {f1(y)}V{f1(y-h+k)}Q{f1(x-r)} {f1(y-h+k*.4)} {f1(x)} {f1(y-h)}Q{f1(x+r)} {f1(y-h+k*.4)} {f1(x+r)} {f1(y-h+k)}V{f1(y)}Z'
def tab(w, d, c=PAPER):
    """the glued paper foot of a pop-up"""
    s.path(pg((-w, 0), (w, 0), (w + d*.5, d), (-w - d*.5, d)), mix(c, '#e8a56a', .28)); s.path(pg((-w, 0), (w, 0), (w + 1.5, 4), (-w - 1.5, 4)), '#b9717c', opacity=.55)

def clock_tower():
    A, B = lin(-90, 0, 0, 0, (0, '#8f6bb6'), (1, '#c79bc8')), lin(0, -600, 60, 0, (0, '#fff0cc'), (.6, '#ffe0a0'), (1, '#ffc171'))
    A2, B2 = '#a27cc0', '#fff6de'; ink, gl = '#4a2c86', '#ffd95e'
    tab(84, 20)
    # card thickness on the shade side
    s.path(pg((-88, 0), (-88, -22), (-80, -22), (-80, -170), (-66, -182), (-66, -398), (-76, -412), (-62, -418), (-62, -520), (-46, -532), (-46, -600), (-20, -668), (0, -700), (0, 0)), '#5b3a94')
    with s.at(4, 0):
        both(*halves(0, -24, 90), '#b58cc4', '#fff3d2'); both(*halves(-24, -170, 80), A, B)
        # door in the fold
        s.path(archd(0, -24, 62, 104), '#fff6de'); s.path(archd(0, -24, 48, 94), '#7a2f4c'); s.path(pg((0, -24), (24, -24), (24, -94), (0, -118)), '#a8463f'); s.path('M-24 -94a24 24 0 0 1 48 0Z', '#ffcf4d'); s.path('M0 -118V-24M-24 -94H24M-12 -115L0 -94L12 -115', stroke='#5a2146', sw=3.4); s.circle(6, -58, 2.6, '#ffe08a')
        for x in (-62, 62): s.path(archd(x, -56, 19, 58), '#fff6de' if x > 0 else '#c9a4d2'); s.path(archd(x, -58, 12, 52), gl); s.path(f'M{x} -110V-58M{x-6} -84H{x+6}', stroke=ink, sw=2.2)
        s.path(''.join(bx(x, -164, 6, 132) for x in (-79, -42)), '#d4aed6'); s.path(''.join(bx(x, -164, 6, 132) for x in (36, 73)), '#fffbe8')
        both(*halves(-168, -182, 88, 90), '#d9b4da', '#fffbea'); both(*halves(-182, -186, 90), '#7f5caa', '#e59a62')
        # shaft
        both(*halves(-186, -400, 66), A, B)
        s.path(''.join(bx(-66, -196 - i*30, 13 if i % 2 else 9, 13) for i in range(7)), '#d8b4dc'); s.path(''.join(bx(66 - (13 if i % 2 else 9), -196 - i*30, 13 if i % 2 else 9, 13) for i in range(7)), '#fffbe8')
        for y in (-200, -300):
            for x in (-34, 34): s.path(archd(x, y, 32, 88), '#d9b6de' if x < 0 else '#fffbea'); s.path(archd(x, y - 3, 23, 79), gl if (x < 0) == (y == -200) else '#ffb43c'); s.path(f'M{x} {y-82}V{y-3}M{x-11} {y-28}H{x+11}M{x-11} {y-54}H{x+11}', stroke=ink, sw=2.6); s.rect(x - 19, y - 3, 38, 7, '#c79ccd' if x < 0 else '#fff6de', r=1)
        both(*halves(-294, -300, 68), '#d8b4dc', '#fffbea')
        # clock stage
        s.path(pg((-66, -400), (66, -400), (66, -390), (-66, -386)), '#7a4f9e', opacity=.5); both(*halves(-398, -414, 72, 80), '#d9b4da', '#fffbea'); s.path(''.join(bx(-76 + i*13.4, -398, 6.4, 7) for i in range(12)), '#a56f9e')
        both(*halves(-414, -524, 62), A, B); s.path(''.join(bx(x, -520, 9, 104) for x in (-61, )), '#cfa7d4'); s.path(bx(52, -520, 9, 104), '#fffbea')
        s.circle(-3, -466, 46, '#5a3590', opacity=.5); s.circle(0, -469, 46, '#ffc63a'); s.path('M0 -515a46 46 0 0 0 0 92Z', '#c98a2c'); s.circle(0, -469, 38, '#fffdf4'); s.path('M0 -507a38 38 0 0 0 0 76Z', '#e6d6f2')
        s.path(''.join(f'M{f1(33*math.sin(a))} {f1(-469-33*math.cos(a))}L{f1((26 if k % 3 == 0 else 29)*math.sin(a))} {f1(-469-(26 if k % 3 == 0 else 29)*math.cos(a))}' for k in range(12) for a in [k*math.pi/6]), stroke=ink, sw=4); s.path('M0 -469L-15 -486M0 -469L17 -492', stroke='#3a1c70', sw=6); s.circle(0, -469, 4.6, '#ff6b5a')
        both(*halves(-522, -536, 68, 76), '#d9b4da', '#fffbea')
        for x in (-70, 70): s.path(f'M{x-6} -536h12l-3 -12h-6Z' + ell(x, -553, 6.5), '#cda3d2' if x < 0 else '#ffe9b4')
        # belfry: light and a bell inside
        s.path(pg((-46, -536), (46, -536), (46, -606), (-46, -606)), '#ffb937'); s.path('M-13 -556q3 -5 3 -14q0 -12 10 -12t10 12q0 9 3 14Z', '#8a3d2a'); s.circle(0, -553, 4, '#8a3d2a')
        for x0, x1, c in ((-46, -38, '#a27cc0'), (-22, -14, '#bb92cb'), (14, 22, '#fff0cc'), (38, 46, '#fffbea')): s.path(bx(x0, -606, x1 - x0, 70), c)
        s.path('M-46 -606V-584Q-46 -596 -38 -596Q-30 -604 -22 -596V-606ZM-22 -606V-590Q-14 -600 0 -601V-606Z', '#a27cc0'); s.path('M46 -606V-584Q46 -596 38 -596Q30 -604 22 -596V-606ZM22 -606V-590Q14 -600 0 -601V-606Z', '#fff0cc')
        s.path(''.join(bx(-44 + i*8, -546, 3, 10) for i in range(12)) + bx(-46, -549, 92, 4), '#fff6de')
        both(*halves(-604, -616, 50, 57), '#d9b4da', '#fffbea')
        # roof
        both('M-52 -616Q-40 -640 -30 -668Q-18 -706 0 -724V-616Z', 'M52 -616Q40 -640 30 -668Q18 -706 0 -724V-616Z', lin(-50, 0, 0, 0, (0, '#2c2a9a'), (1, '#4146c4')), lin(0, 0, 50, 0, (0, '#6d8dff'), (1, '#8fd0ff')))
        s.path('M-26 -616Q-22 -650 -14 -684M26 -616Q22 -650 14 -684M-44 -630H44M-37 -650H37M-29 -672H29', stroke='#ffffff', sw=2, opacity=.35)
        s.line(0, -722, 0, -756, '#ffd23f', 4.5); s.circle(0, -730, 7.5, '#ffd23f'); s.path('M0 -737.5a7.5 7.5 0 0 0 0 15Z', '#d08a2a'); s.circle(0, -757, 4, '#ffe98f')

def peak():
    """a folded paper mountain"""
    O = [(-250, 0), (-214, -62), (-176, -92), (-140, -168), (-104, -204), (-78, -286), (-46, -330), (-12, -430), (0, -446), (26, -404), (62, -360), (88, -286), (132, -226), (158, -150), (206, -84), (250, 0)]
    tab(236, 16, '#cfd4ff'); s.path(pg(*[(x - 6, y) for x, y in O]), '#3a2a94')
    s.path(pg(*O), lin(-200, 0, 40, 0, (0, '#4b3fb6'), (1, '#6a68dc')))
    s.path(pg((0, -446), (26, -404), (62, -360), (88, -286), (132, -226), (158, -150), (206, -84), (250, 0), (30, 0), (52, -90), (14, -170), (40, -262), (8, -330)), lin(0, -400, 200, 0, (0, '#a9b6ff'), (.5, '#c3a9f4'), (1, '#ff9fa8')))
    s.path(pg((-78, -286), (-46, -330), (-30, -240), (-64, -150), (-40, -60), (-70, 0), (-160, 0), (-120, -90), (-104, -204)), '#5c55cc'); s.path(pg((-176, -92), (-140, -168), (-128, -90), (-170, 0), (-250, 0), (-214, -62)), '#5549c0')
    s.path(pg((88, -286), (132, -226), (120, -140), (160, -60), (140, 0), (90, 0), (104, -80), (74, -180)), '#ffc0a6'); s.path(pg((158, -150), (206, -84), (250, 0), (190, 0), (176, -70)), '#ffb58c')
    # snow
    s.path(pg((-12, -430), (0, -446), (8, -330), (-8, -288), (-20, -312), (-34, -262), (-48, -296), (-66, -232), (-86, -262), (-78, -286), (-46, -330)), '#c9cffc')
    s.path(pg((0, -446), (26, -404), (62, -360), (88, -286), (74, -262), (60, -300), (44, -238), (26, -292), (12, -252), (8, -330)), lin(0, 0, 90, 0, (0, '#ffffff'), (1, '#ffe7b8')))
    s.path(pg((26, -404), (62, -360), (88, -286), (74, -262), (60, -300), (52, -346)), '#fff0cc'); s.path(pg((-46, -330), (-34, -262), (-48, -296), (-66, -232), (-86, -262), (-78, -286)), '#aab2f4')
    s.path('M0 -446L8 -330L40 -262L14 -170L52 -90L30 0', stroke='#ffffff', sw=2.4, opacity=.55)
    for x, h in ((-206, 58), (-178, 76), (-148, 62), (196, 60), (168, 78), (140, 58), (-120, 50), (112, 48)):
        s.path(pg((x - h*.27, 0), (x, -h), (x, 0)), '#1c5f7a'); s.path(pg((x, -h), (x + h*.27, 0), (x, 0)), '#35b39a')

def scal(x, y, a, b, n, r, flat=0.):
    """bumpy cut-paper outline"""
    p = []
    for i in range(n): t = 2*math.pi*(i + r.uniform(-.2, .2))/n; k = 1 + r.uniform(-.08, .08); v = math.sin(t)*k; p.append((x + a*math.cos(t)*k, y + b*(v*(1 - flat) if v > 0 else v)))
    d = f'M{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n): q, o = p[(i + 1) % n], p[i]; c = math.hypot(q[0]-o[0], q[1]-o[1]) * r.uniform(.54, .62); d += f'A{f1(c)} {f1(c)} 0 0 1 {f1(q[0])} {f1(q[1])}'
    return d + 'Z'
def flecks(x, y, a, b, n, r, z=9):
    d = ''
    for _ in range(n): t = r.uniform(0, 2*math.pi); q = math.sqrt(r.random()); X_, Y_ = x + a*q*math.cos(t), y + b*q*math.sin(t); w = z*r.uniform(.7, 1.2); g_ = r.uniform(-.9, .5); ex, ey = w*math.cos(g_), w*math.sin(g_); d += f'M{f1(X_-ex)} {f1(Y_-ey)}Q{f1(X_-ey*.6)} {f1(Y_+ex*.6)} {f1(X_+ex)} {f1(Y_+ey)}Q{f1(X_+ey*.6)} {f1(Y_-ex*.6)} {f1(X_-ex)} {f1(Y_-ey)}Z'
    return d
def leafcloud(x, y, a, b, c, seed, n=13, z=9, dx=1):
    """one cloud of leaves; dx = side the light comes from. c = (under, body, light, glow, sparkle)"""
    r = random.Random(f'{seed}{x}{y}')
    s.path(scal(x - dx*a*.06, y + b*.12, a, b*.97, n, r, .1), c[0]); s.path(scal(x, y, a, b, n, r, .12), c[1]); s.path(scal(x + dx*a*.16, y - b*.16, a*.74, b*.70, n - 2, r, .3), c[2]); s.path(scal(x + dx*a*.32, y - b*.30, a*.47, b*.43, n - 4, r, .35), c[3])
    s.path(flecks(x - dx*a*.36, y + b*.2, a*.45, b*.45, 7, r, z), c[2]); s.path(flecks(x + dx*a*.02, y - b*.04, a*.5, b*.4, 6, r, z), c[3]); s.path(flecks(x + dx*a*.34, y - b*.34, a*.32, b*.28, 6, r, z), c[4]); s.path(flecks(x + dx*a*.16, y - b*.1, a*.5, b*.45, 5, r, z), c[1])
G0 = ('#0b3f5a', '#0f5a62', '#177a66', '#2b9a62', '#7ccf62'); G1 = ('#0d4d60', '#14735f', '#2a9a5e', '#6cc552', '#d6ee6a'); G2 = ('#125f5c', '#23905c', '#62bd4e', '#b9e055', '#fff59a')
def oak():
    """the huge old oak: x = trunk, y = ground"""
    tab(74, 18, '#e8d0ff')
    s.path('M-70 6C-46 -20 -40 -60 -42 -120C-44 -190 -96 -230 -150 -262L-140 -282C-90 -262 -52 -244 -34 -214C-34 -260 -58 -300 -78 -340L-58 -350C-34 -314 -14 -280 -4 -246C10 -290 34 -318 66 -350L84 -338C56 -300 36 -262 32 -216C54 -246 92 -262 140 -276L146 -254C90 -236 48 -204 44 -150C40 -90 44 -30 76 6Q40 -6 24 8Q4 -8 -16 8Q-40 -4 -70 6Z', '#5a2c5e')
    s.path('M32 -216C54 -246 92 -262 140 -276L146 -254C90 -236 48 -204 44 -150C40 -90 44 -30 76 6Q40 -6 24 8C22 -60 16 -150 12 -230Q20 -262 66 -350L84 -338C56 -300 36 -262 32 -216Z', '#a05a5a'); s.path('M44 -150C40 -90 44 -30 76 6Q58 0 46 0C34 -50 30 -100 36 -160Q60 -220 146 -254C90 -236 48 -204 44 -150Z', '#f0a060')
    s.path('M-24 -20C-18 -70 -20 -120 -24 -160M-4 -30C2 -90 -2 -150 -10 -200M18 -40C20 -90 18 -130 14 -170', stroke='#40204e', sw=5)
    for a in ((-150, -330, 120, 84, G0, 12), (128, -330, 118, 84, G1, 12), (0, -300, 104, 60, G0, 11), (-196, -262, 84, 58, G0, 10), (196, -268, 84, 58, G1, 10), (-86, -420, 124, 88, G0, 13), (88, -424, 126, 90, G1, 13), (-6, -486, 112, 76, G1, 12), (-10, -384, 108, 72, G1, 12), (156, -352, 82, 58, G2, 11), (70, -330, 88, 56, G2, 11), (-120, -300, 80, 48, G1, 10)): leafcloud(*a[:5], 'oak', a[5], 9)

def dome_hall():
    A, B = lin(-210, 0, 0, 0, (0, '#9a78c4'), (1, '#d3aace')), lin(0, -200, 200, 0, (0, '#fff4da'), (.6, '#ffe6b4'), (1, '#ffc985')); ink, gl = '#4a2c86', '#ffd95e'; hi, lo = '#fffcee', '#dcbce0'
    tab(206, 20); s.path(pg((-216, 0), (-216, -26), (-210, -26), (-210, -150), (-218, -164), (0, -164), (0, 0)), '#5b3a94'); s.path('M-104 -168V-240C-104 -306 -58 -348 -4 -352V-168Z', '#3b2f94')
    # drum and dome behind the portico
    both('M-98 -168H0V-232H-98Z', 'M0 -168H98V-232H0Z', '#b78fca', '#fff1cf')
    s.path(''.join(archd(x, -176, 17, 46) for x in (-82, -55, -28)), '#ffcf4d'); s.path(''.join(archd(x, -176, 17, 46) for x in (0, 28, 55, 82)), '#ffab3a'); s.path(''.join(bx(x - 2.5, -230, 5, 60) for x in (-68, -41)), lo); s.path(''.join(bx(x - 2.5, -230, 5, 60) for x in (-14, 14, 41, 68)), hi)
    both(*halves(-228, -242, 104, 108), lo, hi)
    both('M-98 -242C-98 -306 -54 -346 0 -350V-242Z', 'M98 -242C98 -306 54 -346 0 -350V-242Z', lin(-98, 0, 0, 0, (0, '#0f5f86'), (1, '#1c93a0')), lin(0, -300, 100, -240, (0, '#3fe0c4'), (.6, '#8ff2d0'), (1, '#e4ffd8')))
    s.path('M-66 -242C-66 -300 -36 -340 -4 -350M-34 -242C-33 -300 -18 -340 0 -350', stroke='#0b4a74', sw=3.4, opacity=.6); s.path('M34 -242C33 -300 18 -340 0 -350M66 -242C66 -300 36 -340 4 -350', stroke='#0f9d96', sw=3.4, opacity=.7); s.path('M0 -350V-242', stroke='#ffffff', sw=2.4, opacity=.5)
    both(*halves(-346, -354, 24), lo, hi); both(*halves(-354, -384, 15), '#b78fca', '#fff1cf'); s.path(archd(-7, -356, 8, 22) + archd(7, -356, 8, 22), '#ffb52e'); both(*halves(-382, -388, 20), lo, hi); both('M-17 -388Q-14 -406 0 -410V-388Z', 'M17 -388Q14 -406 0 -410V-388Z', '#c98a2c', '#ffd95e'); s.line(0, -408, 0, -432, '#ffd23f', 4); s.circle(0, -416, 5, '#ffe98f')
    # wings
    both('M-206 -20H0V-150H-206Z', 'M0 -20H206V-150H0Z', A, B)
    for x in (-186, -160, -134, 134, 160, 186):
        s.path(archd(x, -88, 18, 46) + bx(x - 9, -70, 18, 34), lo if x < 0 else hi); s.path(archd(x, -90, 12, 40) + bx(x - 6, -67, 12, 28), gl if x < 0 or x == 160 else '#ffb23c'); s.path(f'M{x} -128V-90M{x-6} -106H{x+6}M{x} -67V-39', stroke=ink, sw=1.8)
    s.path(''.join(bx(x - 3, -150, 6, 130) for x in (-203, -173, -147, -121)), lo); s.path(''.join(bx(x - 3, -150, 6, 130) for x in (121, 147, 173, 203)), hi)
    both(*halves(-148, -164, 212, 216), lo, hi); s.path(''.join(bx(x, -178, 4, 14) for x in range(-212, -100, 10)) + bx(-214, -180, 112, 4), lo); s.path(''.join(bx(x, -178, 4, 14) for x in range(108, 214, 10)) + bx(102, -180, 112, 4), hi)
    # portico
    s.path(bx(-104, -128, 208, 108), '#6b3f86'); s.path(archd(0, -20, 34, 78), '#ffc13d'); s.path(archd(0, -20, 24, 70), '#7a2f4c'); s.path('M0 -90V-20', stroke='#ffc13d', sw=2.6)
    s.path(archd(-46, -52, 16, 46) + archd(46, -52, 16, 46), gl)
    for x in (-92, -58, -24): s.path(bx(x - 9, -132, 18, 112), '#caa2d2'); s.path(bx(x - 9, -132, 5, 112), '#a884c4'); s.path(bx(x - 12, -138, 24, 8) + bx(x - 12, -26, 24, 7), lo)
    for x in (24, 58, 92): s.path(bx(x - 9, -132, 18, 112), '#fff3d4'); s.path(bx(x - 9, -132, 5, 112), '#e9b27c'); s.path(bx(x - 12, -138, 24, 8) + bx(x - 12, -26, 24, 7), hi)
    both(*halves(-136, -156, 110), '#c59cd0', '#fff6de'); both('M-122 -156H0V-206Z', 'M122 -156H0V-206Z', lo, hi); both('M-92 -161H0V-195Z', 'M92 -161H0V-195Z', '#8f6bb6', '#ffd795'); s.circle(0, -174, 9, '#ffcf4d')
    for k, w in enumerate((118, 128, 138)): both(*halves(k*7 - 21, k*7 - 28, w), mix('#c39dd2', '#8f6bb6', k*.2), mix('#fffbea', '#ffdca0', k*.3))

def brick(L, Rr, y0, y1, w, r, c, n=26):
    """a scatter of single bricks"""
    s.path(''.join(bx(x, y, 9, 3.4) for x, y in [(r.uniform(L, Rr - 9), y1 + 7*int(r.uniform(0, (y0 - y1)/7)) + 2) for _ in range(n)]), c)
def bell_tower():
    r = random.Random(3); A, B = lin(-60, 0, 0, 0, (0, '#6e2358'), (1, '#a53a55')), lin(0, -500, 60, 0, (0, '#f2674a'), (.6, '#ff8650'), (1, '#ffab5e')); lo, hi = '#cfa5cf', '#fff6dc'; gl = '#ffd95e'
    tab(74, 18); s.path(pg((-78, 0), (-78, -20), (-68, -20), (-66, -470), (-74, -486), (-60, -490), (-60, -590), (0, -700), (0, 0)), '#451a5c')
    both(*halves(0, -20, 78), '#b48cc6', '#fff0ca'); both(*halves(-20, -480, 64, 60), A, B); brick(-58, -4, -40, -470, 9, r, '#c2506a', 34); brick(4, 56, -40, -470, 9, r, '#d9563e', 34)
    s.path(pg((-64, -20), (-52, -20), (-49, -480), (-60, -480)), '#8f3054'); s.path(pg((64, -20), (52, -20), (49, -480), (60, -480)), '#ffc678')
    s.path(archd(0, -20, 46, 84), hi); s.path(archd(0, -20, 35, 76), '#3a7a8c'); s.path('M0 -96V-20', stroke='#1c4a66', sw=3); s.path('M-17.500 -78a17.500 17.500 0 0 1 35 0Z', gl); s.circle(6, -46, 2.4, '#ffe08a')
    for y in (-130, -400):
        both(*halves(y, y - 9, 66 if y > -200 else 62), lo, hi)
    for y in (-160, -236, -312):
        for x in (-26, 26): s.path(archd(x, y, 21, 56), lo if x < 0 else hi); s.path(archd(x, y - 2, 13, 49), gl if (x < 0) != (y == -236) else '#7a2a52'); s.path(f'M{x} {y-50}V{y-2}M{x-6} {y-22}H{x+6}', stroke='#5a1f52', sw=2)
    s.circle(0, -368, 13, hi); s.circle(0, -368, 8.500, gl); s.path('M0 -376V-360M-8 -368H8', stroke='#5a1f52', sw=2)
    for k in range(7): x = -51 + k*17; s.path(archd(x, -462, 11, 22), '#7a2750' if x < 0 else '#d9563e')
    both(*halves(-478, -496, 66, 76), lo, hi); s.path(''.join(bx(-70 + i*13, -484, 7, 7) for i in range(11)), '#a56f9e', opacity=.7)
    # open belfry with a golden bell
    s.path(bx(-58, -596, 116, 100), '#ff9d3c'); s.path(ell(0, -540, 56, 52), '#ffd45a', opacity=.7)
    s.path('M-28 -512q8 -10 8 -34q0 -26 20 -28q20 2 20 28q0 24 8 34Z', '#ffcf3f'); s.path('M0 -574q20 2 20 28q0 24 8 34H4Q8 -540 0 -574Z', '#fff0a0'); s.path('M-28 -512q8 -10 8 -34q0 -26 20 -28Q-10 -560 -10 -540Q-10 -522 -16 -512Z', '#b9702a'); s.circle(0, -508, 6.5, '#8a3d2a'); s.path(bx(-30, -515, 60, 5), '#c98a2c'); s.rect(-44, -582, 88, 6, '#5a2146')
    for x0, w_, c in ((-60, 14, '#8a2f58'), (-60, 5, '#6e2358'), (46, 14, '#ff9a5a'), (54, 6, '#ffd08a')): s.path(bx(x0, -596, w_, 100), c)
    s.path('M-46 -596V-568Q-40 -592 0 -594V-596Z', '#8a2f58'); s.path('M46 -596V-568Q40 -592 0 -594V-596Z', '#ff8650'); s.path(''.join(bx(-46 + i*9.4, -508, 3.4, 12) for i in range(10)) + bx(-48, -511, 96, 4), hi)
    both(*halves(-594, -608, 66, 74), lo, hi); both('M-70 -608L0 -700V-608Z', 'M70 -608L0 -700V-608Z', lin(-70, 0, 0, 0, (0, '#124a78'), (1, '#1d7f95')), lin(0, 0, 70, 0, (0, '#37d0b8'), (1, '#b4f5d0')))
    s.path('M-52 -608L0 -676L52 -608M-34 -608L0 -652L34 -608', stroke='#ffffff', sw=2, opacity=.3); s.line(0, -698, 0, -728, '#ffd23f', 4); s.circle(0, -706, 6.5, '#ffd23f')

def glass_tower():
    lo, hi = '#2a3fa8', '#46b6ff'; r = random.Random(12)
    tab(100, 18, '#cfe8ff'); s.path(pg((-104, 0), (-104, -430), (-30, -470), (-30, -560), (0, -560), (0, 0)), '#1d1a6e')
    # back slab
    both(pg((-26, 0), (30, 0), (30, -580), (-26, -548)), pg((30, 0), (96, 0), (96, -540), (30, -580)), lin(0, -560, 0, 0, (0, '#3a5fe0'), (1, '#2b3aa8')), lin(30, -560, 96, 0, (0, '#a9f0ff'), (.5, '#5cc6ff'), (1, '#ffcf9a')))
    # front slab
    both(pg((-100, 0), (-34, 0), (-34, -470), (-100, -428)), pg((-34, 0), (40, 0), (40, -420), (-34, -470)), lin(0, -460, 0, 0, (0, '#3350d0'), (1, '#28309a')), lin(-34, -460, 40, 0, (0, '#8fe6ff'), (.5, '#3fb0ff'), (1, '#ffb98a')))
    grid = ''.join(f'M-100 {-24-i*27}L-34 {-24-i*27-i*.9}' for i in range(15)) + ''.join(f'M{x} 0V{y}' for x, y in ((-83.5, -438), (-67, -448), (-50.500, -459))); s.path(grid, stroke='#6d8cf5', sw=2.6)
    s.path(''.join(f'M-34 {-24-i*28}L40 {-24-i*25.4}' for i in range(16)) + ''.join(f'M{x} 0V{y}' for x, y in ((-15.500, -457), (3, -445), (21.500, -432))), stroke='#e8fbff', sw=2.6)
    s.path(''.join(f'M40 {-24-i*28}L96 {-24-i*27}' for i in range(19)) + 'M58.700 0V-562M77.300 0V-551', stroke='#eafcff', sw=2.6); s.path(''.join(f'M-26 {-488-i*22}L30 {-490-i*24}' for i in range(4)) + 'M2 -480V-562', stroke='#7d9af8', sw=2.4)
    # lit rooms
    d = e = ''
    for _ in range(17): i, j = r.randrange(4), r.randrange(14); x = -98 + i*16.5; y = -24 - j*27 - j*.45 - 23; d += bx(x, y, 13.4, 21)
    for _ in range(13): i, j = r.randrange(4), r.randrange(14); x = -32 + i*18.500; y = -24 - j*26.800 - 24 + i*j*.4; e += bx(x, y, 15.400, 22)
    for _ in range(9): i, j = r.randrange(3), r.randrange(17); x = 42 + i*18.700; y = -24 - j*27.600 - 24; e += bx(x, y, 15, 22)
    s.path(d, '#ffd95e'); s.path(e, '#fff0a6')
    s.path(pg((-34, -470), (40, -420), (40, -412), (-34, -462)), '#ffffff'); s.path(pg((-100, -428), (-34, -470), (-34, -462), (-100, -420)), '#8fa6ff'); s.path(pg((30, -580), (96, -540), (96, -532), (30, -572)), '#ffffff'); s.path(pg((-26, -548), (30, -580), (30, -572), (-26, -540)), '#8fa6ff')
    s.path(pg((-34, -150), (40, -330), (40, -270), (-34, -90)), '#ffffff', opacity=.22); s.path('M40 -420V0', stroke='#1f56c0', sw=5, opacity=.5)
    s.line(62, -560, 62, -622, '#dfeaff', 4); s.circle(62, -624, 6, '#ff5d6c')

def lighthouse():
    lo, hi = '#c7a7dc', '#fff8e6'
    s.path(pg((-52, -40), (-36, -400), (-46, -412), (-26, -420), (-26, -470), (0, -510), (0, -40)), '#5b3a94')
    # rock and waves
    s.path('M-96 0L-84 -34L-58 -46L-40 -66L0 -60L38 -68L66 -44L88 -36L100 0Z', '#6a4fb0'); s.path('M0 -60L38 -68L66 -44L88 -36L100 0H18L30 -30Z', '#c98fc4'); s.path('M66 -44L88 -36L100 0H70Z', '#ffc39a')
    both(pg((-48, -52), (0, -52), (0, -404), (-33, -404)), pg((0, -52), (48, -52), (33, -404), (0, -404)), lin(-48, 0, 0, 0, (0, '#a98ad0'), (1, '#dcc4e8')), lin(0, 0, 48, 0, (0, '#fff8e6'), (1, '#ffe2ae')))
    f = lambda y: 48 - (y + 52) / -352 * 15
    for y0, y1 in ((-86, -142), (-198, -254), (-310, -366)): both(pg((-f(y0), y0), (0, y0 + 6), (0, y1 + 6), (-f(y1), y1)), pg((0, y0 + 6), (f(y0), y0), (f(y1), y1), (0, y1 + 6)), lin(-48, 0, 0, 0, (0, '#8a1f5c'), (1, '#c52f5c')), lin(0, 0, 48, 0, (0, '#ff4d5a'), (1, '#ff9a5e')))
    for x, y in ((-16, -176), (14, -280), (-14, -388)): s.path(archd(x, y, 15, 32), '#5a2470' if x < 0 else '#b5364e'); s.path(archd(x, y - 2, 9, 26), '#ffd95e')
    s.path(archd(12, -54, 24, 46), '#5a2146'); s.path(archd(12, -54, 17, 41), '#2a8f9c')
    both(*halves(-402, -416, 46, 50), lo, hi); s.path(''.join(bx(-46 + i*8.300, -434, 2.600, 18) for i in range(12)) + bx(-48, -437, 96, 4), '#fff6de')
    s.path(bx(-24, -472, 48, 56), '#fff3a8'); s.circle(0, -444, 17, '#ffffff'); s.path(bx(-26, -472, 5, 56) + bx(-11, -472, 3, 56) , '#7a55a8'); s.path(bx(9, -472, 3, 56) + bx(21, -472, 5, 56), '#e58a5a')
    both(*halves(-470, -478, 32), lo, hi); both('M-30 -478Q-22 -508 0 -514V-478Z', 'M30 -478Q22 -508 0 -514V-478Z', '#8a1f5c', '#ff6a5a'); s.circle(0, -518, 6.500, '#ffd23f'); s.line(0, -520, 0, -540, '#ffd23f', 3.6)
    for dy, c, x0, n in ((0, '#1d6fc4', -100, 4), (11, '#2fb2e0', -114, 5), (22, '#8fe8ee', -100, 4)):
        s.path(f'M{x0} {dy+12}' + 'q9 -24 21 -24q-8 11 5 15q8 2 12 9' * n + f'q-10 10 -30 10H{x0+22}q-16 -2 -22 -10Z', c)

def palm(h=300, lean=30, seed=1, n=9, z=112):
    """one palm: foot at 0,0"""
    r = random.Random(seed); X0, Y0 = lean, -h
    P = [(0, 0), (-lean*.18, -h*.33), (lean*.18, -h*.68), (X0, Y0)]; Q = spline(P, 8); m = len(Q) - 1; L = []; Rr = []
    for i, (x, y) in enumerate(Q): w = 13 - 6*i/m; L.append((x - w, y)); Rr.append((x + w, y))
    s.path(pg(*L, *Rr[::-1]), '#7a3f66'); s.path(pg(*[(x + 1, y) for x, y in Q], *Rr[::-1]), '#f2a566'); s.path(''.join(f'M{f1(x-12+6*i/m)} {f1(y)}q{f1(12-6*i/m)} 5 {f1(24-12*i/m)} -1' for i, (x, y) in enumerate(Q[1:-1], 1)), stroke='#5a2c5e', sw=2.600)
    def frond(a, L_, c1, c2, droop):
        ex, ey = X0 + math.cos(a)*L_, Y0 - math.sin(a)*L_ + droop; mx, my = X0 + math.cos(a)*L_*.55, Y0 - math.sin(a)*L_*.95 - 14; up, dn = [], []; k = 9
        pt = lambda t: ((1-t)**2*X0 + 2*t*(1-t)*mx + t*t*ex, (1-t)**2*Y0 + 2*t*(1-t)*my + t*t*ey)
        for i in range(k + 1):
            t = i / k; x, y = pt(t); x2, y2 = pt(min(1, t + .02)); x1, y1 = pt(max(0, t - .02)); q = math.hypot(x2-x1, y2-y1) or 1; nx_, ny_ = -(y2-y1)/q, (x2-x1)/q; w = math.sin(math.pi*min(1, t*.86 + .14))**.7 * L_*.17
            fx, fy = (x2-x1)/q*6, (y2-y1)/q*6; up += [(x + nx_*w + fx, y + ny_*w + fy), (x + nx_*w*.45, y + ny_*w*.45)]; dn += [(x - nx_*w + fx, y - ny_*w + fy), (x - nx_*w*.45, y - ny_*w*.45)]
        mid = [pt(i / k) for i in range(k + 1)]; s.path(pg((X0, Y0), *up, (ex, ey), *mid[::-1]), c1); s.path(pg((X0, Y0), *dn, (ex, ey), *mid[::-1]), c2); s.path('M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in mid), stroke=mix(c1, '#ffffff', .25), sw=2.200)
    A = [(-.34, .92, 46), (3.48, .92, 46), (.02, 1, 30), (3.12, 1, 30), (.42, 1.02, 14), (2.72, 1.02, 14), (.86, .96, 0), (2.28, .96, 0), (1.57, .86, 0)][:n]
    for a, k, dr in A:
        lit = math.cos(a) > -.1; c = (mix('#2fae66', '#c8ea5c', .5 + .4*math.cos(a)), mix('#1d8a5e', '#6cc552', .5 + .4*math.cos(a))) if lit else ('#1c7a64', '#0f5a62'); frond(a + r.uniform(-.06, .06), z*k*r.uniform(.94, 1.06), *c, dr)
    for dx, dy in ((-9, 6), (6, 9), (13, 1)): s.circle(X0 + dx, Y0 + dy, 7.500, '#b9543f' if dx < 0 else '#ff9a4d')

def stone_arch():
    lo, hi = '#d9b8e4', '#fffbe8'; A, B = lin(-110, 0, 0, 0, (0, '#8a68bc'), (1, '#c79bd0')), lin(0, -260, 110, 0, (0, '#ffeec6'), (1, '#ffbe7c'))
    tab(118, 18); s.path(pg((-116, 0), (-116, -206), (-124, -222), (-102, -224), (-102, -254), (-110, -262), (-60, -262), (-60, -112), (-58, 0)), '#4f3290')
    s.path(f'M0 -250H-108V0H-54V-112A54 54 0 0 1 0 -166Z', A); s.path(f'M0 -250H108V0H54V-112A54 54 0 0 0 0 -166Z', B)
    # a painted view through the gate
    s.path('M-54 0V-112A54 54 0 0 1 54 -112V0Z', lin(0, -160, 0, 0, (0, '#7a3ab8'), (.45, '#ee5f8a'), (.8, '#ffb35e'), (1, '#ffe08a'))); s.circle(6, -62, 19, '#fff0b0'); s.path('M-54 -34Q-24 -56 4 -40T54 -44V0H-54Z', '#b0489a'); s.path('M-54 -16Q-10 -34 54 -20V0H-54Z', '#6a2f96'); s.path('M-6 0Q8 -14 2 -24L8 -24Q22 -12 22 0Z', '#ffd98a')
    # reveal
    s.path('M54 0V-112A54 54 0 0 0 0 -166V-156A44 44 0 0 1 40 -112V0Z', '#c77a6a'); s.path('M-54 0V-112A54 54 0 0 1 0 -166V-156A44 44 0 0 0 -40 -112V0Z', '#ffe0a0')
    # voussoirs, blocks
    s.path(''.join(f'M{f1(56*math.cos(a))} {f1(-112-56*math.sin(a))}L{f1(78*math.cos(a))} {f1(-112-78*math.sin(a))}' for a in [math.pi*k/10 for k in range(1, 10)]) + 'M-78 -112A78 78 0 0 1 78 -112', stroke='#a06a9c', sw=2.400, opacity=.75)
    s.path(''.join(f'M-108 {-24-i*22}H-54' for i in range(4)) + 'M-81 -24V-46M-92 -46V-68M-70 -46V-68M-81 -68V-90', stroke='#6f4fa6', sw=2.200); s.path(''.join(f'M108 {-24-i*22}H54' for i in range(4)) + 'M81 -24V-46M92 -46V-68M70 -46V-68M81 -68V-90', stroke='#e09a5e', sw=2.200)
    s.path(pg((-13, -160), (13, -160), (18, -196), (-18, -196)), lo); s.path(pg((0, -160), (13, -160), (18, -196), (0, -196)), hi)
    for sx, c, c2 in ((-1, lo, '#8a68bc'), (1, hi, '#e9a86c')):
        s.path(bx(sx*97 - 8, -200, 16, 200), c); s.path(bx(sx*97 - 8 if sx < 0 else sx*97 - 8, -200, 5, 200), c2); s.path(bx(sx*97 - 13, -206, 26, 10) + bx(sx*97 - 13, -12, 26, 12), c); s.path(bx(min(sx*58, sx*40), -116, 18, 8), c); s.circle(sx*66, -186, 11, c2); s.circle(sx*66, -186, 6.500, c)
    both(*halves(-204, -222, 112, 120), lo, hi); s.path(''.join(bx(-108 + i*14.600, -204, 7, 6) for i in range(15)), '#a56f9e', opacity=.7); both(*halves(-222, -256, 96), A, B); both(*halves(-254, -264, 102, 106), lo, hi)
    s.path(bx(-62, -246, 62, 15), '#a27cc0'); s.path(bx(0, -246, 62, 15), '#ffd38c')
    # ivy on the cool side
    r = random.Random(9)
    for x, y, a, b in ((-104, -150, 16, 34), (-98, -196, 24, 15), (-110, -96, 11, 26), (-74, -210, 18, 11)): s.path(scal(x, y, a, b, 9, r), '#1c7a64'); s.path(scal(x + 4, y - 5, a*.6, b*.6, 7, r), '#3fb56a')

PK0 = ('#8a2a86', '#c2459c', '#e96bb0', '#ff97c6', '#ffd0e4'); PK1 = ('#a83490', '#e562ac', '#ff93c4', '#ffc3dc', '#fff2f4')
def cherry():
    tab(30, 12, '#ffe0f0'); s.path('M-13 4C-8 -30 -8 -60 -22 -90L-12 -94C-4 -80 0 -72 2 -60C6 -78 14 -90 26 -100L32 -92C18 -78 12 -60 12 -40C12 -20 14 -8 18 4Z', '#6a2f66'); s.path('M2 -60C6 -78 14 -90 26 -100L32 -92C18 -78 12 -60 12 -40C12 -20 14 -8 18 4H8C4 -20 2 -40 2 -60Z', '#e58a7a')
    for a in ((-34, -118, 48, 38, PK0, 10), (36, -122, 48, 38, PK1, 10), (0, -154, 52, 40, PK1, 11), (4, -108, 44, 28, PK0, 9)): leafcloud(*a[:5], 'ch', a[5], 6)

# ================================================================ the book: one projection for the pages and everything that stands on them
VX, HY, GY, KP, W0 = 885, 527, 2008, .2987, 776                         # fold x, horizon, table line, depth, page width
def PP(u, v, z=0): q = 1 / (1 + v*KP); return VX + u*q, HY + (GY - HY)*q - z*q
def bulge(u): t = abs(u) / W0; return 10 + 70*math.sin(min(1, t/.27)*math.pi/2) - 26*max(0, (t - .27)/.73)**1.3
def on(u, v): return PP(u, v, bulge(u))
def ucoord(x, v): return (x - VX) * (1 + v*KP)
def lineu(v, u0, u1, n=16, dz=0): return [PP(u0 + (u1-u0)*i/n, v, bulge(u0 + (u1-u0)*i/n) + dz) for i in range(n + 1)]
def poly_d(p): return 'M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in p)
PAGE = s.clip(f'<path d="{pg(*lineu(0, -W0, W0, 40), *lineu(1, -W0, W0, 20)[::-1])}"/>')
def book():
    # shadow in the grass, cover boards
    s.path(pg(PP(-W0 - 60, -.09, -30), PP(W0 + 60, -.09, -30), PP(W0 + 70, .9, -30), PP(-W0 - 70, .9, -30)), '#0a1f45', opacity=.55)
    a, b, c, d = PP(-W0 - 32, -.035, -10), PP(W0 + 32, -.035, -10), PP(W0 + 32, 1.04, -10), PP(-W0 - 32, 1.04, -10)
    s.path(pg(a, b, (b[0], b[1] + 18), (a[0], a[1] + 18)), lin(100, 0, 1700, 0, (0, '#6d1050'), (.42, '#c2255e'), (.58, '#c2255e'), (1, '#6d1050'))); s.path(pg(a, b, c, d), lin(100, 0, 1700, 0, (0, '#a81c60'), (.4, '#ff4d6d'), (.6, '#ff4d6d'), (1, '#a81c60')))
    s.path(poly_d([a, b]), stroke='#ffb27a', sw=3, opacity=.8)
    for sx in (-1, 1):
        # block of pages seen from the front
        top = lineu(0, 0, sx*W0); s.path(pg(*top, PP(sx*W0, 0, -9), PP(0, 0, -9)), lin(VX, 0, VX + sx*W0, 0, (0, '#ffb45e'), (.12, '#ffe3a4'), (.5, '#f7c9a0'), (1, '#b987b8')))
        for i in range(1, 9):
            f = i / 9; p = [PP(sx*W0*t/14, 0, -9 + (bulge(W0*t/14) + 9)*f) for t in range(15)]; s.path(sm(p), stroke='#c9836f' if i % 3 else '#a8607a', sw=2 if i % 3 else 2.600, opacity=.75)
        # the page
        far = lineu(1, 0, sx*W0); s.path(pg(*top, *far[::-1]), rad(CRX, CRY, 820, (0, '#fff8d6'), (.36, '#ffefc0'), (.55, '#ffe2b4'), (.75, '#f6c9ba'), (1, '#cf9cc6'), sy=.8))
        s.path(sm(top), stroke='#fffdf0', sw=5); s.path(poly_d([on(sx*W0, 0), on(sx*W0, 1)]), stroke='#fff6e6', sw=3, opacity=.8)
        # lines of print, too small to read
        r = random.Random(5 + sx); d1 = ''
        for u0, u1, v0, v1 in (((-720, -560, .05, .62), (-215, -120, .02, .16)) if sx < 0 else ((120, 330, .02, .2), (600, 715, .04, .3))):
            v = v0
            while v < v1: e = u1 - (u1-u0)*r.choice([0, .04, .1, .35]); d1 += poly_d(lineu(v, u0, e, 5)); v += .042
        s.path(d1, stroke='#dc9d86', sw=5.500, opacity=.62)
def fold():
    """the fold in front of the opening, glowing from within"""
    for sx in (-1, 1): s.path(pg(*[on(sx*u, v) for u, v in ((0, 0), (24, 0), (66, 0), (58, .3), (52, .42), (0, .42))]), lin(VX, 0, VX + sx*66, 0, (0, '#ff8f3e', .9), (.4, '#ffbf66', .5), (1, '#ffe0a0', 0)))
    s.path(poly_d([on(0, 0), PP(0, .40, 10)]), stroke='#d0633f', sw=5)
def shade_from(x, y, w, L, o=.42):
    """shadow of a standing sheet, thrown away from the light in the fold"""
    dx, dy = x - CRX, (y - CRY) * 1.6; h = math.hypot(dx, dy) or 1; ex, ey = dx/h*L, dy/h*L*.42
    s.raw(f'<path clip-path="{PAGE}" d="{pg((x - w, y), (x + w, y), (x + w*1.05 + ex, y + ey + 5), (x - w*1.05 + ex, y + ey + 5))}" fill="{lin(x, y, x + ex, y + ey, (0, "#6a2a86", o), (1, "#6a2a86", 0))}"/>')
def spot(x, y, a, b, o): s.raw(f'<ellipse clip-path="{PAGE}" cx="{f1(x)}" cy="{f1(y)}" rx="{a}" ry="{b}" fill="#6a2a86" opacity="{o}"/>')
def stand(fn, x, y, k, flip=False, w=60, L=0, *a):
    if L: shade_from(x, y, w, L)
    with s.at(x, y, k, flip=flip): fn(*a)

# ================================================================ clouds, hills and the meadow on the hilltop
def cloud(x, y, w, seed, cols, dx=1, n=9):
    """a flat-bottomed paper cloud in three sheets, lit from the side dx"""
    r = random.Random(seed); P = []
    for i in range(n): t = i/(n-1); P.append((x - w/2 + w*t, y - w*.30*math.sin(math.pi*(.08 + .84*t))**.8*r.uniform(.72, 1.12)))
    def sheet(ox, oy, q, c):
        d = f'M{f1(x-w/2*q+ox)} {f1(y+6)}'; last = (x - w/2*q + ox, y + 6)
        for px, py in P: X_, Y_ = x + (px - x)*q + ox, y + (py - y)*q + oy; a = math.hypot(X_-last[0], Y_-last[1])*.56; d += f'A{f1(a)} {f1(a)} 0 0 1 {f1(X_)} {f1(Y_)}'; last = (X_, Y_)
        a = math.hypot(x + w/2*q + ox - last[0], y + 6 - last[1])*.6; s.path(d + f'A{f1(a)} {f1(a)} 0 0 1 {f1(x+w/2*q+ox)} {f1(y+6)}V{f1(y+200)}H{f1(x-w/2*q+ox)}Z', c)
    sheet(0, 0, 1, cols[0]); sheet(dx*w*.045, w*.045, .90, cols[1]); sheet(dx*w*.10, w*.095, .74, cols[2])
def pine(x, y, h, a, b): s.path(''.join(pg((x - h*.26*(1 - k*.24), y - h*p), (x, y - h*q), (x + h*.26*(1 - k*.24), y - h*p)) for k, (p, q) in enumerate(((0, .5), (.24, .74), (.48, 1)))), a); s.path(''.join(pg((x, y - h*p), (x, y - h*q), (x + (h if b[1] else -h)*.26*(1 - k*.24), y - h*p)) for k, (p, q) in enumerate(((0, .5), (.24, .74), (.48, 1)))), b[0])
def bird(x, y, k, c, flip=False, rot=0):
    """a folded paper bird"""
    with s.at(x, y, k, rot, flip): s.path(pg((2, -2), (30, -46), (24, -4)), mix(c, '#3a1a78', .36)); s.path(pg((-44, 10), (-6, -10), (26, -6), (12, 12)), c); s.path(pg((26, -6), (50, -20), (38, 0), (12, 12)), mix(c, '#ffffff', .5)); s.path(pg((50, -20), (62, -14), (45, -8)), '#ff9f2e'); s.path(pg((-8, -6), (-30, -54), (18, -4)), mix(c, '#ffffff', .72)); s.path(pg((-8, -6), (-30, -54), (4, -5)), mix(c, '#ffffff', .25))
def backdrop():
    d = ''
    for i in range(30):
        a, b = math.pi*(i + .12)/30, math.pi*(i + .56)/30; d += pg((885, 1730), (885 - 1000*math.cos(a), 1730 - 1000*math.sin(a)), (885 - 1000*math.cos(b), 1730 - 1000*math.sin(b)))
    s.path(d, rad(885, 1730, 940, (0, '#fff0b0', .55), (.4, '#ffb27a', .30), (.72, '#ff7ab0', .15), (1, '#b060ff', 0)))
    C1, C2 = ('#5d2a9e', '#8b3cae', '#cf5aa8'), ('#6a2ea4', '#a944a8', '#f0769a')
    cloud(70, 1452, 420, 3, C1, 1, 9); cloud(1650, 1400, 380, 8, C1, -1, 9); cloud(1300, 1420, 460, 5, C2, -1, 10); cloud(420, 1520, 520, 6, C2, 1, 10)
    s.path('M-10 1560C120 1500 260 1500 420 1560S760 1600 900 1580S1240 1500 1420 1530S1620 1500 1710 1480V2210H-10Z', lin(0, 0, 1700, 0, (0, '#4a2496'), (.5, '#c0508e'), (1, '#4a2496'))); s.path('M-10 1560C120 1500 260 1500 420 1560S760 1600 900 1580S1240 1500 1420 1530S1620 1500 1710 1480', stroke='#ff9fb0', sw=5, opacity=.55)
    for x, y, h in ((18, 1556, 62), (52, 1540, 84), (92, 1530, 66), (128, 1522, 90), (166, 1520, 60), (1690, 1494, 70), (1655, 1504, 92), (1618, 1512, 64)): pine(x, y + 8, h, '#33208a' if x < 800 else '#4e3aa8', ('#5a3cb4', x < 800) if x < 800 else ('#33208a', True))
    s.path('M-10 1668C160 1620 300 1640 470 1660S1200 1650 1420 1640S1640 1620 1710 1640V2210H-10Z', lin(0, 0, 1700, 0, (0, '#232a86'), (.5, '#7a5a9e'), (1, '#232a86')))
    for x, y, h in ((30, 1664, 92), (84, 1650, 120), (1688, 1650, 110), (1640, 1642, 130)): pine(x, y + 10, h, '#1c4f86', ('#2f8a9c' if x < 800 else '#173a72', True))
    # the hilltop
    s.path('M-10 1772C160 1718 420 1700 860 1704S1540 1716 1710 1768V2210H-10Z', rad(900, 1860, 1050, (0, '#6cc56a'), (.5, '#2f9a74'), (.78, '#17626c'), (1, '#0f3f5c'))); s.path('M-10 1772C160 1718 420 1700 860 1704S1540 1716 1710 1768', stroke='#9be08a', sw=5, opacity=.55)
def bushes():
    for a in ((-6, 1822, 74, 58, G0, 1), (72, 1836, 56, 40, G0, 1), (118, 1858, 40, 28, G1, 1), (1708, 1812, 72, 60, G0, -1), (1648, 1846, 46, 36, G0, -1)): leafcloud(*a[:5], 'bush', 11, 8, a[5])
def blades(x0, x1, y, h, n, c, seed, base=None, lean=0, curve=None):
    """a strip of grass, one path"""
    r = random.Random(seed); d = ''
    for i in range(n):
        x = x0 + (x1 - x0)*(i + r.uniform(-.4, .4))/n; yy = y + (curve(x) if curve else 0); a = h*r.uniform(.55, 1.1); w = a*r.uniform(.055, .085) + 2; l = (r.uniform(-.42, .42) + lean)*a; d += f'M{f1(x-w)} {f1(yy+8)}Q{f1(x-w*.3+l*.25)} {f1(yy-a*.55)} {f1(x+l)} {f1(yy-a)}Q{f1(x+w*.9+l*.30)} {f1(yy-a*.5)} {f1(x+w)} {f1(yy+8)}Z'
    s.path(d, c)
def leaf(x, y, l, w, a, c, c2):
    with s.at(x, y, 1, a): s.path(f'M0 0Q{f1(-w)} {f1(-l*.45)} 0 {f1(-l)}Z', c); s.path(f'M0 0Q{f1(w)} {f1(-l*.45)} 0 {f1(-l)}Z', c2)
def fern(x, y, l, a, c, c2, n=9):
    with s.at(x, y, 1, a):
        d = e = ''
        for i in range(n): t = i/n; yy = -l*(.10 + .9*t); q = l*.34*(1 - t)**.8 + 4; b = l*.075*(1.15 - t*.6); d += f'M0 {f1(yy)}Q{f1(-q*.5)} {f1(yy-b*1.5)} {f1(-q)} {f1(yy-q*.5)}Q{f1(-q*.4)} {f1(yy+b*.2)} 0 {f1(yy+b)}Z'; e += f'M0 {f1(yy)}Q{f1(q*.5)} {f1(yy-b*1.5)} {f1(q)} {f1(yy-q*.5)}Q{f1(q*.4)} {f1(yy+b*.2)} 0 {f1(yy+b)}Z'
        s.path(d, c); s.path(e, c2); s.path(f'M0 0V{f1(-l)}', stroke=c2, sw=4)
def tulip(x, y, h, c, lean=0, k=1):
    q = x + lean; s.path(f'M{f1(x)} {f1(y)}Q{f1(x)} {f1(y-h*.5)} {f1(q)} {f1(y-h)}', stroke='#1d7a66', sw=7*k); leaf(x, y, h*.8, 13*k, -16, '#2a9a6e', '#156a62'); leaf(x, y, h*.6, 12*k, 20, '#1d7f68', '#0f5558')
    with s.at(q, y - h, k): s.path('M-26 -8C-30 -34 -26 -52 -20 -62Q-12 -52 -9 -46Q-4 -60 0 -68Q4 -60 9 -46Q12 -52 20 -62C26 -52 30 -34 26 -8Q16 10 0 10T-26 -8Z', c); s.path('M0 -68Q14 -44 12 -10Q8 8 0 10Q18 10 26 -8C30 -34 26 -52 20 -62Q12 -52 9 -46Q4 -60 0 -68Z', darken(c, .28)); s.path('M-20 -62Q-26 -40 -22 -12M0 -66Q-9 -44 -8 -14', stroke=lighten(c, .55), sw=3.600)
def poppy(x, y, h, c, lean=0, k=1):
    q = x + lean; s.path(f'M{f1(x)} {f1(y)}Q{f1(x-lean*.3)} {f1(y-h*.55)} {f1(q)} {f1(y-h)}', stroke='#1d7a66', sw=6*k)
    with s.at(q, y - h, k): s.path('M0 6C-20 16 -44 4 -42 -16C-42 -32 -24 -40 -8 -34C-2 -46 26 -46 34 -32C48 -26 48 -4 32 4C22 14 8 14 0 6Z', c); s.path('M0 6C10 -8 12 -24 8 -36C20 -44 30 -40 34 -32C48 -26 48 -4 32 4C22 14 8 14 0 6Z', darken(c, .22)); s.path('M-40 -18C-38 -32 -22 -38 -8 -32', stroke=lighten(c, .5), sw=4.500); s.circle(1, -12, 9, '#3a1a4e'); s.path('M-9 -14l-6 -3M-4 -22l-2 -6M6 -22l3 -6M11 -14l6 -3M-6 -4l-4 5M8 -4l4 5', stroke='#ffd23f', sw=3)
def bell(x, y, h, c, lean, k=1):
    """a stalk of bluebells"""
    q = x + lean; s.path(f'M{f1(x)} {f1(y)}Q{f1(x)} {f1(y-h*.7)} {f1(q)} {f1(y-h)}', stroke='#1d7a66', sw=6*k)
    for i in range(6):
        t = .42 + i*.115; bx_, by_ = x*(1-t)**2 + 2*t*(1-t)*x + q*t*t, y - h*(2*t*(1-t)*.7 + t*t); d = 1 if i % 2 else -1
        with s.at(bx_ + d*13*k, by_ + 5*k, k*(1.05 - i*.09), -d*16): s.path('M-8 -9Q0 -17 8 -9Q9 4 14 12Q7 9 4 14Q0 9 -4 14Q-7 9 -14 12Q-9 4 -8 -9Z', c); s.path('M0 -13Q5 -13 8 -9Q9 4 14 12Q7 9 4 14Q3 4 0 -13Z', darken(c, .26))
def shroom(x, y, k, c='#ff4f5e'):
    with s.at(x, y, k): s.path('M-13 0Q-8 -30 -12 -48H12Q8 -30 15 0Q0 6 -13 0Z', '#ffe9d0'); s.path('M2 -48H12Q8 -30 15 0Q8 3 2 3Z', '#d3a5c4'); s.path('M-46 -44C-44 -86 44 -86 46 -44Q0 -30 -46 -44Z', c); s.path('M12 -75C34 -70 46 -58 46 -44Q30 -39 14 -38Q28 -56 12 -75Z', darken(c, .3)); s.path('M-40 -50C-36 -68 -20 -74 -6 -74', stroke=lighten(c, .55), sw=4.500); s.path(ell(-20, -56, 7, 5.500) + ell(8, -62, 8, 6) + ell(28, -50, 5.500, 4.500) + ell(-4, -46, 5, 4), '#fff3e4')
def daisy(x, y, h, c, lean=0, k=1, tip=.8):
    q = x + lean; s.path(f'M{f1(x)} {f1(y)}Q{f1(x-lean*.4)} {f1(y-h*.55)} {f1(q)} {f1(y-h)}', stroke='#1d7a66', sw=6*k)
    with s.at(q, y - h, k): s.raw(f'<g transform="scale(1 {tip})">'); s.path(''.join(f'M0 0Q{f1(24*math.cos(a-.42))} {f1(24*math.sin(a-.42))} {f1(31*math.cos(a))} {f1(31*math.sin(a))}Q{f1(24*math.cos(a+.42))} {f1(24*math.sin(a+.42))} 0 0Z' for a in [2*math.pi*i/10 for i in range(10)]), c); s.path(''.join(f'M0 0Q{f1(24*math.cos(a-.42))} {f1(24*math.sin(a-.42))} {f1(31*math.cos(a))} {f1(31*math.sin(a))}L0 0Z' for a in [2*math.pi*i/10 for i in range(10)]), mix(c, '#7a4fb0', .3)); s.circle(0, 0, 10, '#ffc62e'); s.path('M-7 7a10 10 0 0 0 15 -13q-2 12 -15 13Z', '#e88a1f'); s.raw('</g>')
def bookmark():
    """the ribbon of the book, hanging over the edge into the grass"""
    s.path('M868 1990C864 2022 884 2050 876 2084S866 2116 874 2142L892 2128L914 2140C904 2114 914 2096 916 2074S902 2020 906 1986Z', '#ffc62e'); s.path('M890 1988C890 2022 902 2050 898 2084S892 2112 892 2128L914 2140C904 2114 914 2096 916 2074S902 2020 906 1986Z', '#f0942a'); s.path('M873 1994C870 2022 889 2050 881 2084', stroke='#fff0a8', sw=4)
def meadow():
    """near grass and flowers over the lower edge of the book"""
    up = lambda x: 26 - 50*(abs(x - 850)/850)**2
    blades(-20, 1720, 2070, 58, 190, '#1f7f6c', 13, curve=up); blades(-20, 1720, 2084, 66, 190, '#2f9a6e', 3, curve=up); blades(240, 1480, 2084, 54, 74, '#9fdc66', 4, curve=up); blades(480, 1300, 2086, 46, 34, '#e6f08a', 5, curve=up)
    s.path('M-10 2062C200 2092 500 2116 850 2116S1500 2092 1710 2058V2210H-10Z', lin(0, 2060, 0, 2200, (0, '#1c7a6c'), (1, '#0d3a56'))); blades(-20, 1720, 2126, 72, 150, '#1c7a6c', 6, curve=up)
    blades(-20, 1720, 2188, 74, 165, '#0f5262', 9)
    # left bank
    for a in ((36, 2214, 262, -24), (122, 2218, 286, -3), (214, 2216, 232, 20)): fern(*a, '#1f8a78', '#10575f')
    bell(20, 2205, 240, '#8f7bff', 22, 1.35)
    for a in ((74, 2205, 196, '#ff5c93', -14, 1.2), (160, 2210, 246, '#ffc62e', 4, 1.28), (246, 2210, 172, '#ff6b5a', 14, 1.16)): tulip(*a)
    bell(322, 2205, 178, '#8f7bff', 24, 1.3)
    # right bank
    for a in ((1668, 2214, 268, 22), (1590, 2218, 214, 0), (1500, 2216, 176, -24)): fern(*a, '#1f8a78', '#10575f')
    bell(1590, 2205, 176, '#8f7bff', -20, 1.3)
    for a in ((1662, 2208, 218, '#ff5c93', 8, 1.2), (1626, 2210, 128, '#ffc62e', -10, 1.1)): tulip(*a)
    for a in ((1476, 2205, 104, '#ff6b5a', -16, 1.15), (1540, 2208, 58, '#ff7fb6', -4, .86), (1700, 2205, 84, '#ff6b5a', -10, 1.05)): poppy(*a)
    # two loose groups nearer the middle, and a gap between them
    shroom(402, 2184, 1.16); shroom(470, 2196, .8, '#ffa52e')
    for a in ((636, 2210, 104, '#ff7fb6', -12, 1.0), (704, 2212, 58, '#ff9fc8', 12, .76)): poppy(*a)
    for a in ((574, 2210, 62, '#fff3e4', -8, .88, .8), (1206, 2210, 104, '#fff3e4', 8, 1.02, .82), (1140, 2212, 60, '#ffd98a', -8, .82, .78), (1372, 2210, 76, '#fff3e4', -4, .92, .8)): daisy(*a)
    poppy(1278, 2212, 66, '#ff7fb6', 10, .86)
    blades(-20, 1720, 2204, 34, 120, '#0a3f55', 21)

# ================================================================ Chip in the light of the fold (same build as the kit's Chip: one die for a face, six memory stacks, gold pins)
def limb(P, w, c, hi=None, side=1):
    """a round arm or leg through points, with a lit edge on one side"""
    s.path(sm(P), stroke=c, sw=w)
    if hi:
        Q = spline(P, 6); o = []
        for i, (x, y) in enumerate(Q): a, b = Q[max(0, i-1)], Q[min(len(Q)-1, i+1)]; h = math.hypot(b[0]-a[0], b[1]-a[1]) or 1; o.append((x - side*(b[1]-a[1])/h*w*.355, y + side*(b[0]-a[0])/h*w*.355))
        s.path(sm(o[1:-1:2]), stroke=hi, sw=round(w*.29, 1))
def hand(x, y, rot, k=1, flip=False, shade='#cbbdf0', fingers=(-34, -8, 18), thumb=74, L=(17, 19, 16)):
    """an open white glove, fingers up"""
    with s.at(x, y, k, rot, flip):
        d = ''
        for a, l in zip(fingers, L): r = math.radians(a - 90); d += f'M{f1(6*math.cos(r))} {f1(6*math.sin(r))}L{f1((9+l)*math.cos(r))} {f1((9+l)*math.sin(r))}'
        r = math.radians(thumb - 90); t = f'M{f1(4*math.cos(r))} {f1(6+4*math.sin(r))}L{f1(23*math.cos(r))} {f1(2+23*math.sin(r))}'
        s.path(d + t, stroke=shade, sw=15.5); s.circle(0, 2, 17.5, shade)
        s.path(d + t, stroke='#ffffff', sw=11.5); s.circle(0, 1, 15.5, '#ffffff'); s.path('M-12 9a15.500 15.500 0 0 0 23 1.500Q1 13 -12 9Z', shade); s.path('M-9 19Q0 23.500 9 19', stroke='#ffffff', sw=6)
def shoe(x, y, rot, k, c, flip=False):
    with s.at(x, y, k, rot, flip):
        s.path('M-17 -20Q-19 4 -17 12H34Q38 -4 20 -7Q12 -9 11 -20Z', c); s.path('M-17 -20Q-19 4 -17 12H2Q-6 -2 -5 -20Z', darken(c, .3)); s.path('M20 -7Q38 -4 34 12H21Q24 -1 14 -8Z', '#fff6e2'); s.path('M4 -15L12 -17M7 -8L15 -12', stroke='#ffffff', sw=3.400); s.rect(-20, 9, 57, 9, '#ffffff', r=4.500); s.rect(-20, 13.500, 57, 4.500, '#e0a35c', r=2.200); s.path('M-14 -20H9', stroke='#ffffff', sw=6)
def cap(tilt=0, lit=1):
    """graduation cap with a gold tassel in the updraft; origin = middle of the head's top edge"""
    with s.at(0, 0, 1, tilt):
        s.path('M-50 -34V-2Q0 16 50 -2V-34Z', '#241a66'); s.path('M8 -30H50V-2Q30 8 8 9Z' if lit > 0 else 'M-8 -30H-50V-2Q-30 8 -8 9Z', '#4636a8'); s.path('M50 -2Q0 16 -50 -2', stroke='#ffc93c', sw=5)
        s.path(pg((-88, -36), (2, -64), (88, -34), (0, -8)), '#332686'); s.path(pg((2, -64), (88, -34), (0, -8)) if lit > 0 else pg((2, -64), (-88, -36), (0, -8)), '#5746c8'); s.path(pg((-88, -36), (0, -8), (88, -34), (88, -29), (0, -2), (-88, -31)), '#1c1450'); s.path('M88 -34L2 -64' if lit > 0 else 'M-88 -36L2 -64', stroke='#ffd98a', sw=3.400)
        s.path('M0 -37C-26 -34 -50 -34 -64 -26C-74 -20 -74 -6 -73 8', stroke='#ffc93c', sw=5); s.circle(0, -37, 6, '#ffe08a')
        with s.at(-73, 10, 1, 9): s.path('M-7 -3H7L11 30H-11Z', '#ffc93c'); s.path('M0 -3H7L11 30H3Z', '#ffe89a'); s.path('M-5 10L-7 29M1 8V29', stroke='#d98a1f', sw=2.200); s.circle(0, -3, 7.500, '#ff9f2e')
def chip_body(c='#ff6350', lit=1, look=(6, -6), mouth='joy', pins=True):
    """Chip without limbs, 200 x 200 round the origin. lit = side of the warm light"""
    f = lit; L, Dk = lighten(c, .3), mix(c, '#7a1a7a', .5); X_ = lambda v: v*f
    s.raw(f'<g transform="scale({f} 1)">')
    for v in (-58, -20, 20, 58): s.rect(v - 9, -117, 18, 28, '#e9b04a', r=5); s.rect(v + 1, -117, 8, 28, '#fff0a8', r=3)
    for v in (-52, 52): s.rect(-117, v - 9, 26, 18, '#d08a3e', r=5); s.rect(-117, v + 1, 26, 8, '#a85f3c', r=4); s.rect(91, v - 9, 26, 18, '#ffd86a', r=5); s.rect(93, v - 9, 24, 6, '#fff3b8', r=3)
    s.rect(-100, -100, 200, 200, lin(-100, 40, 100, -30, (0, mix(c, '#9a2a86', .42)), (.42, c), (.8, mix(c, '#ffa24d', .42)), (1, mix(c, '#ffc45e', .7))), r=42)
    s.path('M-100 -30V58a42 42 0 0 0 42 42H58a42 42 0 0 0 36 -20C40 92 -78 78 -100 -30Z', Dk, opacity=.5)
    s.path('M46 -88a36 36 0 0 1 34 28', stroke='#fff0c4', sw=7); s.path('M64 -99.500A42 42 0 0 1 100 -58V58A42 42 0 0 1 58 100H16C62 96 86 76 90 42C93.500 8 93.500 -34 88 -62C84 -80 76 -92 64 -99.500Z', '#ffd76e'); s.path('M-62 -99.800A42 42 0 0 0 -100 -58V30C-97 0 -96 -36 -93 -58C-90 -78 -80 -92 -62 -99.800Z', '#c77af5', opacity=.8)
    for sx in (-1, 1):
        for j in range(3):
            x, y = (-88 if sx < 0 else 61), -56 + j*39; s.rect(x, y, 27, 33, '#231a4c' if sx < 0 else '#2f2468', r=6); s.rect(x + 4, y + 5, 19, 5, '#7566c4' if sx < 0 else '#b9a4ff', r=2.500); s.rect(x + 4, y + 14, 19, 4, '#4c3f8c' if sx < 0 else '#7a62cc', r=2)
            if sx > 0: s.path(f'M{x+25} {y+5}v23', stroke='#ffc86a', sw=3)
    s.rect(-57, -69, 114, 138, lin(-57, 30, 57, -20, (0, '#cabcf4'), (.4, '#efeaff'), (.75, '#ffffff'), (1, '#fff1c9')), r=23); s.path('M-57 -10V46a23 23 0 0 0 23 23H34a23 23 0 0 0 20 -12C10 66 -46 40 -57 -10Z', '#b7a5ee', opacity=.55); s.path('M40 -61a14 14 0 0 1 10 11', stroke='#ffffff', sw=6); s.raw('</g>')
    e = NIGHT; a, b = look
    for x in (-24, 24):
        s.ellipse(x + a, -15 + b, 14, 19.500, e); s.path(f'M{f1(x+a-10)} {f1(-15+b+7)}a11 12 0 0 0 20 0a12 9 0 0 1 -20 0Z', '#5a48d8'); s.circle(x + a + 4.500*f, -15 + b - 7, 6, '#ffffff'); s.circle(x + a - 5*f, -15 + b + 6, 2.800, '#ffe08a')
        s.path(f'M{x+a*.7-10} {-45+b*1.1}q10 -9 20 -1', stroke=e, sw=4.600)
    for x in (-43, 43): s.ellipse(x + a*.3, 13, 9.500, 6.500, '#ff93b0', opacity=.9)
    if mouth == 'joy': s.path('M-23 14Q0 20 23 14Q22 43 0 43T-23 14Z', '#6e1746'); s.path('M-14 35Q0 24 14 35Q9 43 0 43T-14 35Z', '#ff7f9c'); s.path('M-19 16Q0 21 19 16L17 22Q0 26 -17 22Z', '#ffffff')
    if mouth == 'wow': s.ellipse(0, 28, 11, 14, '#6e1746'); s.path('M-7 35a8 6 0 0 1 14 0a9 9 0 0 1 -14 0Z', '#ff7f9c')
def big_chip(x, y, k):
    """x, y = the standing foot. Chip stretches after the boat it has just let go."""
    c, arm, hi = '#ff6350', '#dc4560', '#ffb15e'
    with s.at(x, y, k):
        limb([(-34, -66), (-56, -36), (-92, -40)], 18, '#b93766'); shoe(-108, -44, 58, .98, '#1fb8ae', True)
        limb([(30, -66), (28, -50), (15, -32)], 18, arm, hi, -1); shoe(14, -18, 0, 1.02, '#1fc4b4')
        with s.at(4, -162, 1, 8):
            limb([(-94, 14), (-136, 32), (-168, -14)], 18, '#c43c68', '#f0708a', 1); hand(-174, -28, -30, 1.05)
            limb([(94, 8), (150, 2), (152, -84)], 18, arm, hi, -1); hand(154, -99, 14, 1.05, shade='#e9c6d8')
            chip_body(c); s.raw('<g transform="translate(-6 -96) scale(.93)">'); cap(-7); s.raw('</g>')
def boat_chip(x, y, k, rot):
    """the little paper boat on its way up the river, with a small Chip aboard"""
    with s.at(x, y, k, rot):
        s.ellipse(6, 36, 88, 20, '#160a52', opacity=.4)
        s.path('M-92 22Q-60 48 -8 46T86 20M-70 44Q-30 62 16 58M-112 4Q-104 14 -92 18M112 0Q106 12 94 16', stroke='#a58bff', sw=5); s.path('M-92 22Q-60 48 -8 46M94 16Q106 12 112 0', stroke='#e6dcff', sw=3)
        s.path(pg((-104, -34), (0, -58), (104, -34), (0, -4)), '#8f86dc'); s.path(pg((-104, -34), (0, -58), (0, -4)), '#b5aef0')
        with s.at(0, -66, .52, -4):
            limb([(-94, 14), (-140, 10), (-150, -64)], 18, '#14908f', '#5ff0d0', 1); hand(-153, -78, -16, 1.1)
            limb([(94, 14), (134, 26), (128, 74)], 18, '#17a59c', '#8ff5d8', -1); chip_body('#21c4b4', -1, (-4, 3)); hand(129, 84, 180, 1.0)
        s.path(pg((-108, -36), (0, -6), (108, -36), (62, 34), (-62, 34)), '#ffffff'); s.path(pg((0, -6), (108, -36), (62, 34), (0, 34)), '#d8dcff'); s.path(pg((-108, -36), (0, -6), (-62, 34)), '#f3f0ff'); s.path(pg((0, -6), (62, 34), (-62, 34)), '#eceaff'); s.path(pg((0, -6), (62, 34), (0, 34)), '#c5c8fa'); s.path('M-108 -36L0 -6L108 -36', stroke='#ffffff', sw=3)
def child(x, y, k):
    """a girl on the edge of the page, legs dangling, pointing after the boat; x, y = where she sits; the light comes from the left"""
    sk, sl, sd = '#a4633f', '#d98f58', '#7a3f35'; hr, hl = '#2c1540', '#6a3c78'; bl, bh, bd = '#3f63ee', '#6fa0ff', '#2a3fb4'; ye, yh, yd = '#ffc62e', '#ffe98c', '#ef8f2f'
    with s.at(x, y, k):
        s.path('M-6 6C0 22 -18 44 -30 72L-4 84C2 50 14 24 30 8ZM58 4C80 16 72 46 74 74H52C54 44 62 26 46 10Z', '#6a2a86', opacity=.26)
        # far arm on the cat's back
        limb([(34, -92), (70, -66), (112, -74)], 24, yd); limb([(84, -68), (112, -74)], 24, yd); s.circle(121, -78, 12, sd)
        # body
        s.path('M-38 -104C-44 -70 -48 -30 -46 -4Q-8 14 42 -2C46 -34 44 -74 34 -104Q0 -118 -38 -104Z', ye); s.path('M8 -112Q26 -108 34 -104C44 -74 46 -34 42 -2Q26 4 12 6C22 -30 20 -76 8 -112Z', yd, opacity=.8)
        for yy in (-88, -72): s.path(f'M{-41-(yy+88)*-.1} {yy}Q-4 {yy+9} 38 {yy}', stroke='#fffdf0', sw=6)
        s.path('M-30 -66Q0 -58 28 -66L44 -30Q46 -10 42 0Q-6 16 -47 0Q-48 -26 -40 -40Z', bl); s.path('M10 -62L28 -66L44 -30Q46 -10 42 0Q28 5 12 7Q22 -28 10 -62Z', bd); s.path('M-30 -66L-40 -40Q-46 -24 -46 -8L-36 -4Q-36 -40 -22 -64Z', bh); s.path('M-41 -40Q-47 -24 -47 -6', stroke='#ffd9a0', sw=3.4)
        s.path('M-26 -64L-32 -106M24 -65L28 -106', stroke=bl, sw=11); s.circle(-26, -60, 5.500, '#ffd95e'); s.circle(23, -61, 5.500, '#ffd95e'); s.rect(-14, -46, 30, 22, bh, r=5, opacity=.55)
        # legs: thighs come towards us, knees over the edge, one foot swings
        for K, S, F_, rot, c, h, side in (((36, 8), (47, 60), (50, 80), -7, bd, bl, 1), ((-22, 10), (-47, 56), (-57, 75), 20, bl, bh, -1)):
            kx, ky = K; sx, sy = S; fx, fy = F_; dx, dy = sx - kx, sy - ky; L = math.hypot(dx, dy); px, py = -dy/L*15, dx/L*15
            s.path(f'M{f1(kx)} {f1(ky)}L{f1(sx)} {f1(sy)}', stroke=mix(c, '#1d1c6e', .28), sw=30, cap='butt'); s.path(f'M{f1(sx+px)} {f1(sy+py)}L{f1(sx-px)} {f1(sy-py)}', stroke='#ffffff', sw=8); s.path(f'M{f1(sx)} {f1(sy)}L{f1(sx+(fx-sx)*.7)} {f1(sy+(fy-sy)*.7)}', stroke=sk if side < 0 else sd, sw=14)
            with s.at(fx, fy, 1.0, rot): s.path('M-17 -12Q-21 -16 -14 -18H12Q22 -14 24 0Q26 14 14 18H-14Q-26 16 -24 2Z', '#ff4f5e'); s.path('M4 -18H12Q22 -14 24 0Q26 14 14 18H2Q12 0 4 -18Z', '#c62f5a'); s.path('M-24 4Q-26 18 -13 20H14Q26 18 25 4Q12 14 0 14T-24 4Z', '#ffffff'); s.path('M-9 -10H9M-10 -3H10', stroke='#ffffff', sw=3.600)
            d = f'M{kx-24} {ky-30}Q{kx} {ky-40} {kx+22} {ky-29}Q{kx+27} {ky-6} {kx+21} {ky+12}Q{kx} {ky+25} {kx-21} {ky+13}Q{kx-28} {ky-8} {kx-24} {ky-30}Z'
            s.path(d, c); s.path(f'M{kx-24} {ky-30}Q{kx} {ky-40} {kx+22} {ky-29}Q{kx+26} {ky-15} {kx+24} {ky-6}Q{kx} {ky+9} {kx-26} {ky-6}Q{kx-27} {ky-16} {kx-24} {ky-30}Z', mix(c, h, .62)); s.path(f'M{kx-19} {ky+9}Q{kx-27} {ky-6} {kx-23} {ky-24}', stroke='#ffd9a0' if side < 0 else '#8fb4ff', sw=3.4)
        # head
        s.rect(-13, -124, 24, 24, sd, r=8)
        with s.at(-2, -160, 1, -11):
            r = random.Random(4)
            for hx, hy, a in ((50, -48, 34), (-34, -58, 31)): d = scal(hx + 3, hy + 3, a, a*.96, 11, r); s.raw(f'<path d="{d}" fill="#ffc873" transform="translate(-3.6 -1.6)"/>'); s.path(d, hr); s.path(scal(hx - 7, hy - 7, a*.66, a*.6, 9, r), hl); s.path(scal(hx - 12, hy - 12, a*.34, a*.3, 7, r), '#b0688c')
            s.path(scal(8, -8, 58, 56, 15, r), hr); s.path('M58 2C58 34 34 52 4 52C-30 52 -52 32 -53 0C-54 -34 -30 -52 4 -52C36 -52 58 -30 58 2Z', sk)
            s.path('M58 2C58 34 34 52 4 52C22 44 38 20 36 -14C35 -34 24 -46 10 -52C38 -50 58 -30 58 2Z', sd, opacity=.75); s.path('M-53 0C-54 -34 -30 -52 4 -52C-20 -44 -38 -26 -40 2C-41 22 -34 38 -20 47C-40 40 -52 22 -53 0Z', sl); s.path('M-52 6C-52 -30 -34 -46 -10 -51', stroke='#ffd08a', sw=3.600)
            # curls over the forehead
            for hx, hy, a in ((-30, -42, 17), (-8, -50, 19), (18, -49, 20), (42, -36, 19), (55, -14, 14)): s.path(scal(hx, hy, a, a*.86, 9, r), hr); s.path(scal(hx - 4, hy - 5, a*.55, a*.42, 7, r), hl)
            s.ellipse(47, 8, 9, 12, sk); s.path('M44 3q8 3 3 11', stroke=sd, sw=3); s.circle(48, 21, 3.600, '#ffd95e')
            for ex, rx in ((-32, 9.500), (6, 10.500)): s.ellipse(ex, -6, rx + 2.500, 15.500, '#ffffff'); s.ellipse(ex - 2.500, -8, rx - .5, 12.500, '#2a1230'); s.circle(ex - 5, -13, 4.200, '#ffffff'); s.circle(ex + 1, -3, 2, '#ffcf7a')
            s.path('M-43 -27q9 -9 19 -3M-4 -30q10 -8 21 0', stroke=hr, sw=4.600); s.path('M-22 4q-7 6 1 9', stroke=sd, sw=4); s.path('M-32 19Q-13 26 10 17Q8 41 -11 41T-32 19Z', '#6e1746'); s.path('M-24 35Q-10 26 3 34Q-2 41 -11 41T-24 35Z', '#ff7f9c'); s.path('M-28 21Q-12 27 6 19.500L4 25Q-12 31 -26 26Z', '#ffffff')
            s.ellipse(-42, 14, 8, 6, '#ff8f6a', opacity=.75); s.ellipse(22, 14, 10, 7, '#e0605e', opacity=.7)
        # pointing arm
        limb([(-30, -90), (-64, -86), (-88, -122)], 25, ye, yh, 1); s.path('M-94 -117L-79 -127', stroke='#fffdf0', sw=7); limb([(-88, -124), (-108, -160)], 17, sk, sl, 1)
        s.circle(-113, -168, 11.500, sk); s.path('M-116 -174L-131 -196', stroke=sk, sw=8.500); s.path('M-119 -175L-133 -196', stroke=sl, sw=3.400); s.path('M-104 -174L-101 -184', stroke=sk, sw=8); s.path('M-107 -160q-7 1 -11 -4', stroke=sd, sw=3.200)
def cat(x, y, k):
    """a tuxedo cat, sitting, looking up; light from the left"""
    c, l, h, w, ws = '#332a72', '#5f50b8', '#ffc873', '#fff6ea', '#cdb9ea'
    with s.at(x, y, k):
        s.path('M52 -8C96 2 104 34 84 66C72 86 82 104 98 98', stroke='#241c58', sw=21); s.path('M52 -8C96 2 104 34 84 66C72 86 82 104 98 98', stroke=c, sw=14); s.path('M91 100q8 2 13 -4', stroke=w, sw=12)
        s.path('M-46 4C-62 -30 -50 -84 -26 -112H28C56 -84 68 -34 56 4Q4 16 -46 4Z', c); s.path('M28 -112C56 -84 68 -34 56 4Q36 9 18 10C40 -26 40 -78 14 -112Z', '#241c58'); s.path('M-46 4C-62 -30 -50 -84 -26 -112H-14C-38 -80 -46 -34 -32 7Q-40 6 -46 4Z', l); s.path('M-48 0C-62 -32 -50 -84 -27 -111', stroke=h, sw=4)
        s.path('M-22 -104C-32 -76 -26 -44 -4 -34C20 -44 26 -76 16 -104Z', w); s.path('M16 -104C26 -76 20 -44 -4 -34C8 -56 10 -82 4 -104Z', ws)
        s.path('M-24 -2Q-26 -40 -14 -44M20 -2Q24 -40 12 -44', stroke='#1d1650', sw=4)
        for px in (-25, 19): s.path(f'M{px-18} 6Q{px-19} -12 {px} -12T{px+18} 6Q{px} 12 {px-18} 6Z', w); s.path(f'M{px-5} 7v-7M{px+5} 7v-7', stroke=ws, sw=3.200)
        with s.at(-4, -132, 1, -10):
            s.path('M-48 -14L-56 -68Q-34 -62 -16 -44ZM20 -44Q38 -64 58 -68L54 -12Z', c); s.path('M-46 -26L-50 -58Q-36 -54 -25 -43Z', '#ff9a8a'); s.path('M29 -42Q42 -56 52 -58L49 -28Z', '#b0508a'); s.path('M-55 -67L-48 -18', stroke=h, sw=3.600)
            s.path('M-56 -6C-58 -40 -34 -52 2 -52C38 -52 60 -38 58 -4C56 28 30 40 0 40S-54 28 -56 -6Z', c); s.path('M58 -4C56 28 30 40 0 40C28 32 40 6 36 -20C34 -38 24 -48 10 -52C40 -52 60 -38 58 -4Z', '#241c58'); s.path('M-56 -6C-58 -40 -34 -52 2 -52C-24 -44 -40 -28 -42 -4C-43 14 -36 28 -22 36C-44 30 -55 16 -56 -6Z', l); s.path('M-55 -2C-57 -34 -38 -48 -12 -51', stroke=h, sw=4)
            s.path('M-14 -51Q-10 -26 -26 -4C-46 10 -36 38 -8 39C22 40 34 16 14 -2Q0 -24 4 -52Z', w); s.path('M4 -52Q0 -24 14 -2C34 16 22 40 -8 39C10 34 14 16 2 2Q-8 -20 -4 -52Z', ws)
            for ex in (-32, 18): s.ellipse(ex, -10, 14, 16, '#ffd23f'); s.ellipse(ex - 3, -13, 9, 12, '#1d1238'); s.circle(ex - 6, -18, 4, '#ffffff'); s.path(f'M{ex-13} -4a14 16 0 0 0 26 0a16 10 0 0 1 -26 0Z', '#ff9f2e')
            s.path('M-14 6h12l-6 7Z', '#ff7f9c'); s.path('M-8 13v5M-8 18q-6 8 -14 3M-8 18q6 8 14 3', stroke='#5a2c5e', sw=3.400); s.path('M-44 12L-74 6M-43 19L-72 22M28 12L58 4M28 19L58 20', stroke='#e9ddff', sw=2.400)

# ================================================================ the picture
def refresh():
    """the picture has just been drawn with the open sky in flat green: render it, read the stretches of sky, write them into this file"""
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as d:
        s.save(d + '/m.svg'); subprocess.run(['node', '/home/user/sky-book/kit/render.cjs', d + '/m.svg', d + '/m.png', '1'], check=True); A = np.array(Image.open(d + '/m.png').convert('RGB')).astype(int)
    G = (A[:, :, 0] < 6) & (A[:, :, 1] > 249) & (A[:, :, 2] < 6); rows = []
    for y in range(0, H, 8):
        e = np.flatnonzero(np.diff(np.concatenate([[0], G[y:y+8].all(0).astype(int), [0]]))); rows.append((y, ','.join(f'{0 if a < 2 else a + 1}-{W if b > W - 3 else b - 2}' for a, b in zip(e[::2].tolist(), e[1::2].tolist()) if b - a > 14)))
    while rows[0][1] == f'0-{W}': rows.pop(0)
    while not rows[-1][1]: rows.pop()
    t = ';'.join(f'{y}:{v}' for y, v in rows); L = [repr(t[i:i+200]) for i in range(0, len(t), 200)]; me = open(__file__).read(); a, b = me.index('#FREE' + '<'), me.index('#FREE' + '>')
    open(__file__, 'w').write(me[:a] + '#FREE' + '<\nFREE = (' + '\n        '.join(L) + ')\n' + me[b:]); print('open sky:', len(rows), 'rows')
if MASK: s.rect(-2, -2, W + 4, H + 4, '#00ff00')
else:
    s.rect(-2, -2, W + 4, H + 4, lin(0, 0, 0, 1560, (0, '#0f0a3e'), (.42, '#22107a'), (.66, '#421a98'), (1, '#7a2aa4')))
    s.circle(885, 1700, 1120, rad(885, 1700, 1120, (0, '#fff0b8'), (.10, '#ffd276'), (.22, '#ff9a62'), (.36, '#f0607a'), (.52, '#bd3d98', .92), (.70, '#6a2aa6', .5), (.88, '#351a85', .15), (1, '#1a0f57', 0)))
backdrop()
for a in ((104, 1188, 1.02, '#ff8fb4', False, -8), (74, 1262, .72, '#ffd23f', False, 6), (1612, 1150, 1.0, '#ffb35e', True, -6), (1646, 1232, .7, '#ff8fb4', True, 8), (1540, 1216, .62, '#8fe8ee', True, 0)): bird(*a)
bushes(); book()
with s.at(646, 1690): s.raw('<g transform="scale(1.36 1.22)">'); peak(); s.raw('</g>')
stand(glass_tower, 1140, 1694, 1.0, True, 90, 260)
if MASK: s.path(contour(FL, 5.62), lin(0, 0, 0, 2000, (0, '#00ff00'), (.505, '#00ff00'), (.505, '#ff0000'), (1, '#ff0000'))); s.path(contour(FL, .0137), '#00ff00')
else:
    for lv, o in ((13.5, .05), (10.6, .08), (8.1, .15)): s.path(contour(FL, lv), lin(0, 1010, 0, 1780, (0, '#ff9ac0', 0), (.2, '#ff9aa8', o), (.6, '#ffdc96', o*1.3), (.86, '#ffe9ae', o*1.5), (1, '#fff6cf', o*3)))
    s.path(contour(FL, 6.7), lin(0, 1660, 0, 1790, (0, '#f09a48', 0), (1, '#ee8f44', .6))); fold(); river_layers()
stand(bell_tower, 1422, 1706, .89, True, 60, 220)
stand(oak, 404, 1748, 1.08, False, 60, 200)
stand(clock_tower, 233, 1868, 1.10, False, 80, 240)
stand(dome_hall, 1330, 1744, .88, True, 190, 150)
stand(stone_arch, 1160, 1728, .74, True, 90, 120)
stand(palm, 1566, 1796, 1.0, True, 0, 0, 322, -36, 2)
stand(lighthouse, 1508, 1820, .95, True, 60, 120)
if not MASK: word_shadow(); draw_stars()
spot(470, 1913, 150, 17, .45); spot(380, 1908, 260, 24, .25)
boat_chip(936, 1296, .98, -10)
big_chip(492, 1913, 2.15)
spot(1316, 1938, 90, 13, .42); spot(1490, 1936, 90, 14, .42)
child(1290, 1944, 1.02); cat(1456, 1940, .95)
bookmark(); meadow()
if not MASK: draw_words(); s.save('/home/user/sky-book/art/cover.svg')
else: refresh()
