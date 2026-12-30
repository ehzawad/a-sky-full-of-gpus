import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('texas-am')
s = Scene('open-texas-am', u.palette, w=1700, h=2200, title=f"{u.name} under its GPU sky".replace('\n', ' '),
          desc='Summer dusk in the Brazos Valley: a giant live oak rests its long branches on the grass between a slim bell tower and the copper dome of the Academic Building, and in the sunflower field in front Chip waters a young oak and scratches the chin of a red and white calf that licks the sunflower on Chip\'s hat.')
# top edge of everything drawn below, measured from a render of the landscape: bell tower, oak, thunderhead
SKY = [(0,1096), (60,1096), (61,920), (189,920), (190,935), (206,935), (207,1083), (331,1083), (332,1062), (346,1062), (347,1046), (363,1046), (364,1031), (379,1031), (380,1018),
       (457,1018), (458,1016), (459,1016), (460,985), (488,985), (489,971), (529,971), (530,955), (660,955), (661,971), (694,971), (695,987), (844,987), (845,994), (888,994),
       (889,1009), (936,1009), (937,1026), (956,1026), (957,1059), (973,1059), (974,1074), (1010,1074), (1011,1089), (1132,1089), (1133,1066), (1139,1066), (1140,1051), (1180,1051),
       (1181,1035), (1185,1035), (1186,1019), (1230,1019), (1231,1004), (1238,1004), (1239,989), (1297,989), (1298,973), (1313,973), (1314,963), (1411,963), (1412,975), (1488,975),
       (1489,990), (1496,990), (1497,1005), (1546,1005), (1547,1020), (1553,1020), (1554,1035), (1578,1035), (1579,1050), (1592,1050), (1593,1065), (1603,1065), (1604,1080),
       (1639,1080), (1640,1069), (1700,1069)]
edge = [(0, 0, 1700, 14), (0, 0, 14, 1200), (1686, 0, 14, 1200), (50, 24, text_w(str(u.rank), 330, 900) + 78, 410)]      # no star cut by the page edge or inside the big rank number
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=['#160c4a', '#2a5fd6', '#7cc4ff'], avoid=edge)

# ------------------------------------------------------------------ helpers: compact paths, smooth curves, limbs, symbols
def nn(v, d=1):
    q = f'{v:.{d}f}'
    if '.' in q: q = q.rstrip('0').rstrip('.')
    return '0' if q in ('-0', '') else q
def pen(segs, d=1):
    """path data from absolute segments ('M',x,y) ('L',..) ('Q',..) ('C',..) 'Z', written relative and rounded to stay small"""
    X = Y = 0.; o = ''
    for g in segs:
        if g == 'Z': o += 'z'; continue
        V = [round(v, d) for v in g[1:]]
        W = [nn(v, d) for v in V] if g[0] == 'M' else [nn(v - (Y if i % 2 else X), d) for i, v in enumerate(V)]
        o += g[0] if g[0] == 'M' else g[0].lower()
        o += ''.join(('' if i == 0 or w[0] == '-' else ' ') + w for i, w in enumerate(W)); X, Y = V[-2], V[-1]
    return o
def sm(p, close=True, k=1/6, d=1):
    """smooth curve through points"""
    n = len(p); g = (lambda i: p[i % n]) if close else (lambda i: p[max(0, min(n - 1, i))]); S = [('M', *p[0])]
    for i in range(n if close else n - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        S.append(('C', b[0] + (c[0] - a[0]) * k, b[1] + (c[1] - a[1]) * k, c[0] - (e[0] - b[0]) * k, c[1] - (e[1] - b[1]) * k, c[0], c[1]))
    return pen(S + (['Z'] if close else []), d)
def quad(*p, d=1): return pen([('M', *p[0])] + [('L', *q) for q in p[1:]] + ['Z'], d)
def dense(p, n=8):
    """sampled smooth curve through points (open)"""
    o = []
    for i in range(len(p) - 1):
        a, b, c, e = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
        for q in range(n):
            t = q / n; f = lambda u: .5 * (2 * b[u] + (c[u] - a[u]) * t + (2 * a[u] - 5 * b[u] + 4 * c[u] - e[u]) * t * t + (3 * b[u] - a[u] - 3 * c[u] + e[u]) * t ** 3); o.append((f(0), f(1)))
    return o + [p[-1]]
def limb(p, w, n=3, off=0., thin=1., t0=0., t1=1., d=0):
    """outline of a tapering branch along points p with widths w; off shifts it sideways (share of the width), thin scales the width, t0..t1 = the part drawn"""
    q = dense(p, n); m = len(q) - 1; L = []; Rr = []
    for i in range(round(m * t0), round(m * t1) + 1):
        (x, y), (x0, y0), (x1, y1) = q[i], q[max(0, i - 1)], q[min(m, i + 1)]; h = math.hypot(x1 - x0, y1 - y0) or 1; a, b = -(y1 - y0) / h, (x1 - x0) / h
        t = i / m * (len(w) - 1); j = min(len(w) - 2, int(t)); W = w[j] + (w[j + 1] - w[j]) * (t - j); e = 1.
        if thin < 1: e = min(1, (i - m * t0) / 3 + .1, (m * t1 - i) / 3 + .1)
        cx, cy = x + a * W * off, y + b * W * off; r = W * thin * e / 2; L.append((cx + a * r, cy + b * r)); Rr.append((cx - a * r, cy - b * r))
    return sm(L + Rr[::-1], d=d)
@contextlib.contextmanager
def symbol(name):
    """everything drawn inside becomes a reusable shape"""
    n = len(s.out); yield; v = ''.join(s.out[n:]); del s.out[n:]; s.defs.append(f'<g id="ta-{name}">{v}</g>')
def use(name, x, y, k=1., rot=0, kx=None, fill=None):
    kx = k if kx is None else kx
    s.raw(f'<use href="#ta-{name}" transform="translate({nn(x,0)} {nn(y,0)})' + (f'rotate({nn(rot,0)})' if round(rot) else '') + ('' if k == kx == 1 else f'scale({nn(kx, 2)})' if kx == k else f'scale({nn(kx, 2)} {nn(k, 2)})') + '"' + (f' fill="{fill}"' if fill else '') + '/>')

# ------------------------------------------------------------------ foliage: tufts of small pointed oak leaves
def leafy(cx, cy, rx, ry, leaf, r, a0=0., a1=360., wob=.07, h=.62, closed=True):
    """edge of a leafy tuft: an ellipse whose rim is made of small pointed leaves"""
    f1_, f2_ = r.uniform(0, 6.28), r.uniform(0, 6.28); pts = []; a = a0
    while a < a1 - 1:
        A = math.radians(a); w = 1 + wob * math.sin(3 * A + f1_) + wob * .6 * math.sin(5 * A + f2_); pts.append((cx + rx * w * math.cos(A), cy + ry * w * math.sin(A)))
        a += math.degrees(leaf * r.uniform(.78, 1.25) / math.hypot(rx * math.sin(A), ry * math.cos(A)))
    if not closed: A = math.radians(a1); pts.append((cx + rx * math.cos(A), cy + ry * math.sin(A)))
    S = [('M', *pts[0])]; m = len(pts)
    for i in range(m if closed else m - 1):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % m]; tx, ty = x1 - x0, y1 - y0; c = math.hypot(tx, ty) or 1; tx /= c; ty /= c; nx, ny = ty, -tx
        H = c * h * r.uniform(.8, 1.3); sk = c * .16 * (1 if nx > 0 else -1) * r.uniform(.4, 1.5); X, Y = (x0 + x1) / 2 + nx * H + tx * sk, (y0 + y1) / 2 + ny * H + ty * sk
        S += [('Q', x0 + nx * H * .78 - tx * c * .10, y0 + ny * H * .78 - ty * c * .10, X, Y), ('Q', x1 + nx * H * .62 + tx * c * .10, y1 + ny * H * .62 + ty * c * .10, x1, y1)]
    return S + (['Z'] if closed else [])
def leaf(x, y, l, w, a):
    """one small leaf as path segments"""
    c, q = math.cos(a), math.sin(a); f = lambda u, v: (x + u * c - v * q, y + u * q + v * c)
    return [('M', *f(-l / 2, 0)), ('Q', *f(-l * .05, -w), *f(l / 2, 0)), ('Q', *f(-l * .05, w), *f(-l / 2, 0)), 'Z']
def tuft(name, cols, seed, rx=104, ry=66, lf=17):
    """a flat clump of leaves lit along its top; cols: shade, base, light, glint"""
    r = random.Random(seed); sh, ba, li, gl = cols
    with symbol(name):
        s.path(pen(leafy(0, 0, rx, ry, lf, r), 0), sh)
        s.path(pen(leafy(-rx * .03, -ry * .15, rx * .95, ry * .82, lf, r, wob=.08), 0), ba)
        s.path(pen(leafy(-rx * .10, -ry * .43, rx * .78, ry * .52, lf * .95, r, wob=.13), 0), li)
        g = []; d = []; e = []
        for _ in range(8): a = r.uniform(0, 6.28); q = r.uniform(.1, .95); g += leaf(-rx * .20 + rx * .52 * q * math.cos(a), -ry * .56 + ry * .30 * q * math.sin(a), lf * .95, lf * .33, r.uniform(-.9, .5))
        for _ in range(9): x = r.uniform(-.8, .8); d += leaf(rx * x, ry * r.uniform(.62, .80) * math.sqrt(1 - x * x), lf * .95, lf * .33, r.uniform(-.7, .9))
        for _ in range(9): x = r.uniform(-.75, .85); e += leaf(rx * x, ry * r.uniform(.12, .42) * math.sqrt(1 - x * x), lf * .95, lf * .33, r.uniform(-.7, .9))
        s.path(pen(e, 0), li); s.path(pen(d, 0), ba); s.path(pen(g, 0), gl)

# ------------------------------------------------------------------ rays of evening light behind the stars
def rays(cx, cy, n=22):
    d = ''; r = random.Random(8); a = 182.
    while a < 358:
        w = r.uniform(3.4, 6.2); t = [math.radians(a), math.radians(a + w)]; d += quad((cx, cy), *[(cx + 2100 * math.cos(q), cy + 2100 * math.sin(q)) for q in t], d=0); a += w + r.uniform(3.4, 6.5)
    return f'<path d="{d}" fill="url(#ta-ray)"/>'
RAYDEF = '<radialGradient id="ta-ray" gradientUnits="userSpaceOnUse" cx="1372" cy="1330" r="1500"><stop offset=".15" stop-color="#7fc0ff" stop-opacity=".30"/><stop offset=".6" stop-color="#6f8cff" stop-opacity=".12"/><stop offset="1" stop-color="#6f7bff" stop-opacity="0"/></radialGradient>'
GLOW = '<linearGradient id="ta-glow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a6cf0" stop-opacity="0"/><stop offset=".34" stop-color="#b57af0" stop-opacity=".85"/><stop offset=".60" stop-color="#ff8fb0"/><stop offset=".82" stop-color="#ffb97a"/><stop offset="1" stop-color="#ffe884"/></linearGradient>'
# ------------------------------------------------------------------ thunderhead: sheets of paper with scalloped edges, white at the top left, lilac in the shade
def scallop(p, lo, hi, seed, bulge=.56):
    """a bumpy cloud edge along the points p (left to right)"""
    r = random.Random(seed); q = dense(p, 14); d = f'M{nn(q[0][0],0)} {nn(q[0][1],0)}'; cx, cy = map(round, q[0]); L = r.uniform(lo, hi)
    for i, (x, y) in enumerate(q[1:]):
        h = math.hypot(x - cx, y - cy)
        if h >= L or i == len(q) - 2: d += f'a{nn(h*bulge,0)} {nn(h*bulge*r.uniform(.94,1),0)} 0 0 1 {round(x)-cx} {round(y)-cy}'; cx, cy = round(x), round(y); L = r.uniform(lo, hi)
    return d
def cloud(edge, tones, steps, lo, hi, seed, foot):
    """edge: top outline left to right. tones/steps: colour of each sheet and how far it is moved into the shade"""
    for i, (c, (dx, dy)) in enumerate(zip(tones, steps)):
        p = [(x + dx, y + dy) for x, y in edge]; s.path(scallop(p, lo * (1 - .06 * i), hi * (1 - .06 * i), f'{seed}{i}') + f'V{foot}H{nn(p[0][0],0)}z', c)
CT = ('#ffffff', '#fff3cf', '#ffe0b0', '#f8c3c0', '#d6aee6', '#ab9df0')
def thunderhead():
    cloud([(1440,1500),(1470,1380),(1500,1290),(1530,1210),(1580,1140),(1640,1100),(1730,1080)], CT[1:5], ((0,0),(26,30),(58,70),(96,128)), 50, 92, 'r', 1600)
    cloud([(1036,1590),(1010,1500),(1022,1420),(1064,1350),(1060,1270),(1092,1190),(1130,1118),(1200,1050),(1290,1004),(1390,988),(1480,1006),(1546,1056),(1580,1126),(1592,1210),(1620,1300),(1640,1420)], CT, ((0,0),(20,20),(48,52),(84,100),(122,168),(164,244)), 50, 108, 'm', 1600)
    cloud([(960,1600),(972,1520),(1012,1470),(1070,1448),(1126,1470),(1160,1530),(1180,1600)], CT[1:5], ((0,0),(16,16),(34,38),(56,70)), 36, 66, 'l', 1640)

# ------------------------------------------------------------------ the Academic Building: arched ground floor, four giant columns, block, drum and green copper dome
BF = dict(lit='#ffd08a', trim='#fff0cc', mid='#f3b56e', sh='#d98f58', dp='#a85f55', gl='#5a3f8c', gd='#3d2a6b', on='#fff3a6')
def bx(x, y, w, h): return f'M{nn(x)} {nn(y)}h{nn(w)}v{nn(h)}h{nn(-w)}z'
def arch(x, y, w, h):
    """arched opening, x = centre, y = foot"""
    r = w / 2; return f'M{nn(x-r)} {nn(y)}v{nn(-(h-r))}a{nn(r)} {nn(r)} 0 0 1 {nn(w)} 0v{nn(h-r)}z'
def windows(pts, w, h, lit, kind='box'):
    """a set of windows standing on the points (x = centre, y = foot): frames, glass, lit glass, bars"""
    f = arch if kind == 'arch' else (lambda x, y, w, h: bx(x - w / 2, y - h, w, h)); c = BF
    s.path(''.join(f(x, y + 1.6, w + 5, h + 4.6) for x, y in pts), c['trim'])
    s.path(''.join(f(x, y, w, h) for i, (x, y) in enumerate(pts) if i not in lit), c['gl']); s.path(''.join(f(x, y, w, h) for i, (x, y) in enumerate(pts) if i in lit), c['on'])
    s.path(''.join(bx(x + w * .14, y - h + (w * .5 if kind == 'arch' else 0), w * .36, h - (w * .5 if kind == 'arch' else 0)) for i, (x, y) in enumerate(pts) if i not in lit), c['gd'])
    s.path(''.join(bx(x - .9, y - h, 1.8, h) + bx(x - w / 2, y - h * .52, w, 1.8) for x, y in pts), c['trim'])
def academic(x, y, k):
    c = BF
    with s.at(x, y, k):
        # wings with end pavilions
        def wing(m):
            a, b = (112, 236) if m > 0 else (-236, -112); L = min(a, b)
            s.path(bx(L, -218, 124, 218), c['lit']); s.path(bx(L, -58, 124, 58), c['mid'])
            s.path(''.join(bx(L, -y_, 124, 1.8) for y_ in (12, 24, 36, 48)), c['sh'])
            X = [m * (128 + i * 30) for i in range(4)]; X = sorted(X)
            windows([(v, -8) for v in X], 15, 36, (1,) if m > 0 else (2,), 'arch')
            windows([(v, -72) for v in X] + [(v, -118) for v in X], 14, 31, (0, 3, 5, 6) if m > 0 else (1, 2, 4, 7)); windows([(v, -186) for v in X], 13, 15, (1, 2) if m > 0 else (0, 3))
            s.rect(L, -64, 124, 6, c['trim']); s.rect(L, -58, 124, 2.4, c['sh'])
            s.rect(L - 3, -176, 130, 8, c['trim']); s.rect(L, -168, 124, 4, c['sh']); s.rect(L, -218, 124, 7, c['trim']); s.rect(L, -211, 124, 2.6, c['sh'])
            # end pavilion
            p = 232 if m > 0 else -294
            s.rect(p, -226, 62, 226, c['lit']); s.rect(p, -60, 62, 60, c['mid']); s.path(''.join(bx(p, -y_, 62, 1.8) for y_ in (12, 24, 36, 48)), c['sh'])
            for q in (6, 48): s.rect(p + q, -164, 8, 100, c['trim']); s.rect(p + q + 5, -164, 3, 100, c['sh'])
            windows([(p + 31, -8)], 17, 38, (), 'arch'); windows([(p + 31, -74), (p + 31, -120)], 16, 32, (1,) if m > 0 else (0,)); windows([(p + 31, -186)], 14, 15, ())
            s.rect(p - 2, -66, 66, 7, c['trim']); s.rect(p - 5, -177, 72, 10, c['trim']); s.rect(p, -167, 62, 4, c['sh']); s.rect(p - 3, -228, 68, 8, c['trim']); s.rect(p, -220, 62, 2.6, c['sh'])
            if m > 0: s.path(bx(p + 54, -219, 8, 219), c['sh'], opacity=.55)
        wing(-1); wing(1)
        # block, drum and dome
        s.rect(-92, -300, 184, 84, c['lit']); s.rect(56, -300, 36, 84, c['sh']); s.rect(-100, -304, 200, 9, c['trim']); s.rect(62, -304, 38, 9, c['mid']); s.rect(-92, -295, 184, 3, c['sh'])
        s.rect(-94, -318, 188, 15, c['lit']); s.path(''.join(bx(v, -314, 9, 8) for v in range(-84, 80, 14)), c['sh']); s.rect(-98, -322, 196, 6, c['trim']); s.path('M52 -316h42v12h-42z', '#e2a066'); s.path(''.join(bx(v, -314, 9, 8) for v in (56, 70)), '#c17d52')
        windows([(-52, -252), (0, -252), (52, -252)], 15, 25, (1,))
        s.path('M-72 -322V-374H72V-322Z', c['lit']); s.path('M34 -322V-374H72V-322Z', c['sh']); s.path('M-72 -322V-374H-60V-322Z', c['trim'])
        for q, sc in ((-46, .72), (0, 1), (46, .72)):
            w3 = [(q + d * sc, -331) for d in (-13, 0, 13)]; s.path(''.join(arch(a, b + 1.5, 9.5 * sc + 3, 33) for a, b in w3), c['trim'] if q < 30 else c['mid']); s.path(''.join(arch(a, b, 8.5 * sc, 30) for a, b in w3), c['on'] if q == 0 else c['gl'])
        s.path('M-80 -372Q0 -362 80 -372V-383Q0 -373 -80 -383Z', c['trim']); s.path('M36 -368.6Q60 -369.6 80 -372V-383Q60 -380.6 36 -379.6Z', c['mid'])
        D = 'M-76 -382C-76 -432 -44 -470 0 -472C44 -470 76 -432 76 -382Q0 -372 -76 -382Z'; dm = ('#1f8f86', '#46c29f', '#9aeccb', '#dcffe9', '#176a74')
        s.path(D, dm[1]); s.path('M0 -472C44 -470 76 -432 76 -382Q60 -379.6 36 -378.4C40 -420 28 -456 0 -472Z', dm[0]); s.path('M0 -472C44 -470 76 -432 76 -382Q68 -380.6 60 -379.8C62 -420 42 -456 0 -472Z', dm[4])
        s.path('M-76 -382C-76 -432 -44 -470 0 -472C-34 -458 -50 -424 -50 -379Q-64 -380 -76 -382Z', dm[2]); s.path('M-67 -396C-64 -428 -46 -452 -24 -463C-42 -446 -54 -424 -57 -393Z', dm[3])
        for q in (-74, -50, -25, 0, 25, 50, 74): s.path(f'M0 -471C{nn(q*.62)} -462 {nn(q*1.02)} -426 {nn(q*1.02)} {nn(-386+4.6*(1-(q/76)**2))}', stroke=dm[0] if q < 30 else '#0f5662', sw=2.6)
        s.path('M-77 -381Q0 -371 77 -381V-388Q0 -378 -77 -388Z', '#c9814e'); s.path('M-13 -470Q0 -484 13 -470Q0 -464 -13 -470Z', dm[0]); s.path('M-4.5 -475C-7 -484 -5 -490 0 -494C5 -490 7 -484 4.5 -475Z', dm[2]); s.path('M0 -494C5 -490 7 -484 4.5 -475H.5C3 -482 2 -488 0 -494Z', dm[4])
        # centre pavilion with portico
        s.rect(-114, -230, 228, 230, c['lit']); s.rect(-114, -60, 228, 60, c['mid']); s.path(''.join(bx(-114, -y_, 228, 1.8) for y_ in (12, 24, 36, 48)), c['sh'])
        windows([(-103, -8), (103, -8)], 12, 37, (1,), 'arch'); windows([(-103, -74), (103, -74), (-103, -120), (103, -120)], 12, 32, (0, 3)); windows([(-103, -187), (103, -187)], 11, 14, (0,))
        s.rect(-118, -178, 236, 10, c['trim']); s.rect(-114, -168, 228, 4, c['sh']); s.rect(-118, -234, 236, 8, c['trim']); s.rect(-114, -226, 228, 3, c['sh'])
        s.path(bx(-78, -166, 156, 106), c['dp']); s.path(bx(-78, -166, 156, 12), '#7e4458')
        windows([(-45, -78), (45, -78), (-45, -124), (0, -124), (45, -124)], 15, 28, (2, 3, 4)); windows([(0, -74)], 20, 42, (0,))
        s.rect(-88, -62, 176, 62, c['lit']); s.path(''.join(bx(-88, -y_, 176, 1.8) for y_ in (12, 24, 36, 48)), c['mid']); s.rect(76, -62, 12, 62, c['sh'])
        s.path(''.join(arch(v, 0, 41, 51) for v in (-50, 0, 50)), c['trim']); s.path(''.join(arch(v, 0, 32, 46) for v in (-50, 0, 50)), '#6d3a5c'); s.path(''.join(arch(v, 0, 24, 40) for v in (-50, 0, 50)), '#ffcf5c'); s.path(''.join(bx(v - 1.2, -40, 2.4, 40) + bx(v - 12, -24, 24, 2.4) for v in (-50, 0, 50)), '#a85f55')
        s.rect(-93, -70, 186, 9, c['trim']); s.rect(-88, -61, 176, 3, c['sh'])
        s.path(''.join(bx(v, -82, 4, 12) for v in range(-86, 86, 8)), c['trim']); s.rect(-90, -86, 180, 5, c['trim'])
        for v in (-68, -23, 23, 68):
            s.rect(v - 7.5, -160, 15, 78, c['trim']); s.rect(v + 2, -160, 5.5, 78, c['mid']); s.path(f'M{v-11} -166h22l-3 7h-16z', c['trim']); s.rect(v - 10, -86, 20, 5, c['trim'])
        s.rect(-90, -180, 180, 15, c['trim']); s.rect(-90, -170, 180, 2.4, c['mid']); s.poly([(-98, -180), (0, -222), (98, -180)], c['trim']); s.poly([(-74, -183), (0, -214), (74, -183)], c['mid']); s.poly([(0, -222), (98, -180), (74, -183), (0, -214)], c['sh']); s.circle(0, -193, 6, c['trim'])
        # steps
        s.rect(-100, -4, 200, 7, c['trim']); s.rect(-110, 3, 220, 7, c['mid']); s.rect(-120, 10, 240, 7, c['trim'])

# ------------------------------------------------------------------ Albritton Tower: tan brick shaft on a stepped stone foot, clocks and a finned belfry
def bell_tower(x, y, k):
    a, b, st, sd, sm_ = '#f0a56c', '#b9664f', '#ffedcb', '#c98f78', '#ffd9a4'
    with s.at(x, y, k):
        # stone foot: front face and right side
        s.poly([(-80, 0), (-74, -176), (44, -176), (48, 0)], st); s.poly([(48, 0), (44, -176), (78, -170), (86, -4)], sd)
        s.path(''.join(bx(-78, -q, 125, 2) for q in (30, 60, 90, 120, 150)), sm_)
        s.path(arch(-16, 0, 42, 112), sm_); s.path(arch(-16, 0, 30, 104), '#5b2f5f'); s.path(arch(-16, 0, 20, 92), '#ffcf5c'); s.path(''.join(bx(v - 4, -72, 8, 26) for v in (-58, 26)), '#5b2f5f'); s.path(arch(66, -2, 14, 98), '#5b2f5f')
        for i in range(3): s.poly([(-72 + i * 5, -176 - i * 9), (-72 + i * 5, -186 - i * 9), (43 - i * 3, -186 - i * 9), (43 - i * 3, -176 - i * 9)], st if i % 2 == 0 else sm_); s.poly([(43 - i * 3, -176 - i * 9), (43 - i * 3, -186 - i * 9), (77 - i * 4, -180 - i * 9), (77 - i * 4, -170 - i * 9)], sd)
        # brick shaft
        s.poly([(-58, -200), (-52, -632), (32, -632), (35, -200)], a); s.poly([(35, -200), (32, -632), (60, -628), (66, -196)], b)
        s.path(''.join(bx(-57.5 + q * .0139 * 1, -200 - q, 91.5 - q * .021, 2.2) for q in range(36, 430, 36)), '#ffcf9a'); s.path(''.join(quad((34.5 - q * .007, -200 - q), (65 - q * .0139, -196 - q), (65 - q * .0139, -193.8 - q), (34.5 - q * .007, -197.8 - q)) for q in range(36, 430, 36)), '#d9876a')
        s.path(''.join(bx(-53 + (q * 37) % 70, -212 - q * 13, 11, 3) for q in range(31)), '#dd8a58')
        s.path(quad((-58, -200), (-52, -632), (-44, -632), (-49, -200)), '#ffc48c')
        s.path(''.join(bx(-15, -250 - q * 62, 8, 26) for q in range(5)), '#5b2f5f'); s.path(''.join(bx(-17, -222.5 - q * 62, 12, 4) for q in range(5)), st); s.path(''.join(bx(47, -248 - q * 62, 5, 26) for q in range(5)), '#5b2f5f')
        # clocks
        s.circle(-10, -586, 27, '#8a4350'); s.circle(-10, -586, 23, '#fff6cf'); s.path('M-10 -586V-602M-10 -586L1 -580', stroke='#4a2350', sw=4.5); s.path(''.join(f'M{nn(-10+18*math.sin(math.radians(t)))} {nn(-586-18*math.cos(math.radians(t)))}l{nn(2*math.sin(math.radians(t)))} {nn(-2*math.cos(math.radians(t)))}' for t in range(0, 360, 30)), stroke='#a85f55', sw=3)
        s.ellipse(46, -584, 9.5, 27, '#6d3350'); s.ellipse(46, -584, 7.5, 23, '#ffe09a'); s.path('M46 -584V-600M46 -584L50 -579', stroke='#4a2350', sw=3)
        # belfry with stone fins
        s.poly([(-56, -630), (-56, -642), (34, -642), (34, -630)], st); s.poly([(34, -630), (34, -642), (64, -638), (64, -626)], sd)
        s.poly([(-51, -642), (-51, -722), (32, -722), (32, -642)], '#4a2b66'); s.poly([(32, -642), (32, -722), (59, -718), (59, -638)], '#331d4d')
        for q in range(3): s.path(f'M{-34+q*26} -664c-9 0 -8 -22 0 -26c8 4 9 26 0 26z', '#ffbf3f')
        s.path(''.join(bx(-51 + q * 13, -722, 5.6, 80) for q in range(7)), st); s.path(''.join(quad((34 + q * 6.6, -721.6 + q), (37 + q * 6.6, -721.2 + q), (37 + q * 6.6, -641.2 + q), (34 + q * 6.6, -641.6 + q)) for q in range(4)), sd)
        s.poly([(-57, -720), (-57, -738), (34, -738), (34, -720)], st); s.poly([(34, -720), (34, -738), (65, -733), (65, -716)], sd); s.rect(-57, -724, 91, 3, sm_)
        s.poly([(-52, -738), (0, -752), (60, -733), (34, -738)], sm_)

# ------------------------------------------------------------------ the Century Tree: craggy limbs that arch out and rest on the grass, foliage in flat pads
GR = {'a': ('#0b3a4c', '#0f5557', '#17705f', '#25885f'), 'b': ('#0f4f55', '#167259', '#2f9a57', '#63b84f'), 'c': ('#13664f', '#2a9150', '#6fc048', '#b9dd4f'), 'd': ('#1b7a4e', '#52ad48', '#aad84a', '#f0f27a')}
SHAPES = ((112, 60), (98, 66), (84, 52), (120, 56), (70, 50))
def make_tufts():
    for g, c in GR.items():
        for i, (a, b) in enumerate(SHAPES[:3 if g in 'ab' else 5]): tuft(f'{g}{i}', c, f'{g}{i}q', a, b)
WOOD = ('#3f2450', '#74455d', '#a86a62', '#e0a06a')
BACK = [  # limbs at the back, darker
 ([(640,1650),(618,1560),(560,1470),(520,1400),(505,1300)], [60,46,36,28,12]),
 ([(660,1650),(690,1550),(760,1470),(850,1400),(900,1320)], [60,46,36,26,12]),
 ([(650,1640),(648,1500),(672,1400),(650,1290)], [56,44,34,14]),
 ([(620,1660),(540,1560),(440,1500),(340,1490),(270,1450)], [58,44,34,24,10]),
 ([(690,1660),(780,1560),(890,1500),(1000,1490),(1080,1440)], [58,46,34,24,10])]
FRONT = [  # points, widths
 ([(628,1740),(606,1660),(548,1592),(470,1548),(392,1546),(326,1590),(284,1664),(262,1738),(214,1772),(158,1762)], [70,84,72,60,52,44,36,29,20,6]),
 ([(640,1720),(622,1630),(566,1540),(500,1470),(446,1404),(380,1360)], [64,72,56,42,30,10]),
 ([(660,1720),(664,1620),(642,1520),(610,1430),(604,1330)], [64,72,54,38,14]),
 ([(676,1720),(700,1622),(766,1530),(818,1440),(870,1370)], [64,72,56,40,12]),
 ([(684,1744),(716,1664),(786,1598),(872,1560),(958,1566),(1030,1620),(1082,1700),(1140,1760),(1206,1768),(1262,1738)], [74,88,76,63,54,46,38,30,20,6])]
TWIGS = [([(470,1548),(430,1500),(360,1476)],[36,24,6]), ([(872,1560),(930,1506),(1010,1500)],[38,26,6]), ([(1030,1620),(1090,1600),(1150,1622)],[26,18,5]),
 ([(326,1590),(270,1590),(214,1624)],[24,16,5]), ([(284,1664),(236,1684),(190,1700)],[18,12,4]), ([(1140,1760),(1180,1730),(1230,1720)],[18,12,4])]
def tu(g, r): return f'{g}{r.randrange(3 if g in "ab" else 5)}'
def side(p): return -1 if p[-1][0] > p[0][0] else 1
def oak_back():
    for p, w in BACK: s.path(limb(p, w), '#2f1d49')
    for p, w in BACK: s.path(limb(p, w, off=.2 * side(p), thin=.42, t0=.12), '#54345a')
def oak_wood():
    dk, md, li, gl = WOOD
    trunk = [(448,1850),(510,1826),(560,1790),(584,1736),(590,1676),(574,1620),(612,1590),(664,1586),(716,1600),(736,1640),(722,1690),(724,1742),(746,1792),(800,1830),(866,1852),(660,1862)]
    s.path(''.join(limb(p, w) for p, w in TWIGS), dk)
    for p, w in FRONT: s.path(limb(p, w), dk)
    s.path(sm(trunk), dk)
    for p, w in TWIGS: s.path(limb(p, w, off=.18 * side(p), thin=.5), md)
    for p, w in FRONT: s.path(limb(p, w, off=.13 * side(p), thin=.66, t0=.03), md)
    s.path(sm([(486,1838),(536,1812),(580,1778),(602,1730),(606,1668),(600,1620),(640,1600),(676,1610),(690,1660),(680,1720),(676,1780),(690,1846),(600,1852)]), md)
    for p, w in FRONT: s.path(limb(p, w, off=.29 * side(p), thin=.30, t0=.08, t1=.93), li)
    s.path(sm([(500,1836),(556,1808),(592,1770),(612,1716),(613,1650),(628,1640),(642,1700),(630,1770),(612,1846)]), li)
    for p, w in FRONT: s.path(limb(p, w, off=.40 * side(p), thin=.10, t0=.16, t1=.84), gl)
    s.path(limb([(514,1832),(566,1800),(600,1748),(612,1690),(608,1640)], [10,12,11,10,6]), gl)
    # bark: ridges and a knot
    for p, w in (([(596,1800),(626,1752),(636,1690),(626,1640)],[3,9,8,2]), ([(566,1826),(612,1796),(634,1770)],[3,7,3]), ([(660,1838),(656,1770),(660,1700),(656,1640)],[3,9,9,2]), ([(694,1836),(682,1776),(684,1716),(690,1660)],[3,8,8,2]), ([(640,1846),(642,1808)],[2,7]), ([(676,1690),(672,1650),(664,1616)],[2,7,2])): s.path(limb(p, w), dk)
    for p, w in (([(708,1826),(700,1770),(706,1700)],[3,8,3]), ([(748,1834),(724,1794),(714,1750)],[3,8,3]), ([(790,1842),(760,1818),(740,1790)],[2,7,3]), ([(722,1668),(724,1640),(716,1618)],[2,6,2])): s.path(limb(p, w), md)
    s.path('M640 1716c-15 5 -21 26 -10 38c11 10 28 3 29 -17c0 -16 -8 -25 -19 -21z', dk); s.path('M643 1725c-9 4 -12 16 -6 23c6 5 15 0 15 -10c0 -9 -3 -15 -9 -13z', '#1f1238')
    r = random.Random(4)
    # short cracks along the big limbs
    c = ''
    for p, w in FRONT:
        q = dense(p, 6)
        for i in range(8, len(q) - 8, 5): (x, y), (x1, y1) = q[i], q[i + 2]; c += f'M{nn(x+r.uniform(-6,6),0)} {nn(y+r.uniform(-4,8),0)}q{nn((x1-x)*.6,0)} {nn((y1-y)*.6+3,0)} {nn(x1-x,0)} {nn(y1-y,0)}'
    s.path(c, stroke=dk, sw=3.6)
# foliage pads: centre, half width, half height, brightness
PADS_B = [(500,1392,140,46,-.34),(840,1398,150,46,-.42),(660,1290,230,84,-.36),(372,1392,70,40,-.28),(1000,1404,70,40,-.5),(440,1230,110,50,-.30),(900,1240,130,60,-.38),(660,1180,160,50,-.30)]
PADS = [(640,1084,140,28,.40),(476,1130,92,30,.42),(826,1124,112,34,.14),(374,1220,58,32,.36),(566,1202,62,30,.24),(762,1210,78,30,.10),(966,1222,66,36,-.10),(346,1330,46,30,.24),(498,1330,70,30,.16),(676,1318,64,28,.02),(838,1340,70,30,-.12),(1008,1346,56,34,-.28)]
RIM = [(566,1036,.36),(716,1038,.2),(420,1098,.36),(902,1092,-.05),(330,1168,.3),(1030,1184,-.2),(282,1296,.24),(1092,1302,-.4),(270,1386,.06),(1106,1400,-.45),(772,1060,.16),(512,1060,.4),(984,1132,-.12),(362,1134,.36)]
SKIRT = [(306,1446,40,20,.04),(238,1508,34,22,.08),(182,1590,34,24,.04),(128,1684,26,18,.0),(1076,1462,36,22,-.38),(1124,1540,32,24,-.40),(1156,1624,28,22,-.44),(1190,1694,20,12,-.36)]
TIPS = [(196,1752,'c',.34),(158,1744,'b',.40),(118,1756,'c',.30),(226,1772,'b',.26),(1222,1734,'b',.36),(1180,1752,'a',.32)]
def pad(cx, cy, rx, ry, br, r, gap=74, ks=(.95, 1.25), lim=99):
    """fill one pad with tufts, dark below and bright on top"""
    P = []
    for _ in range(700):
        a, q = r.uniform(0, 6.283), math.sqrt(r.random()); x, y = cx + rx * q * math.cos(a), cy + ry * q * math.sin(a)
        if all(math.hypot((x - m) / 1.5, y - n) > gap * .62 for m, n in P) and len(P) < lim: P.append((x, y))
    for x, y in P[::2]: use(tu('a' if br < .1 else 'b', r), x + r.uniform(-14, 14), cy + ry * .5 + r.uniform(16, 30), r.uniform(*ks), r.uniform(-6, 6))
    for x, y in sorted(P, key=lambda p: p[1]):
        v = .56 + br - (y - cy) / ry * .20 - (x - cx) / rx * .13 + r.uniform(-.06, .06); g = 'd' if v > .84 else 'c' if v > .56 else 'b' if v > .28 else 'a'
        use(tu(g, r), x, y, r.uniform(*ks), r.uniform(-8, 8))
def oak():
    r = random.Random(11)
    for p in PADS_B: pad(*p, r, 90, (1.1, 1.35))
    for x, y, k in ((880, 1500, .8), (940, 1512, .7), (430, 1500, .7), (760, 1490, .6)): use(tu('a', r), x, y, k)
    oak_back()
    for p in PADS_B[:2] + PADS_B[3:5]: pad(p[0], p[1] - 46, p[2], p[3] * .6, p[4], r, 100, (1, 1.2))
    oak_wood()
    for x, y, br in RIM: g = 'd' if br > .3 else 'c' if br > .1 else 'b' if br > -.15 else 'a'; use(tu(g, r), x, y, r.uniform(.5, .72), r.uniform(-14, 14))
    Q = sorted(PADS, key=lambda p: p[1])
    for p in Q: pad(*p, r)
    for p in SKIRT: pad(*p, r, 58, (.60, .82))
    for x, y, g, k in TIPS: use(tu(g, r), x, y, k, r.uniform(-10, 10))

# ------------------------------------------------------------------ sunflowers and other summer flowers
def petals(n, r0, r1, w, r, twist=0., jl=.07, jr=.05, tip=.16):
    """a ring of pointed petals as one path"""
    S = []
    for i in range(n):
        a = 2 * math.pi * (i + twist) / n + r.uniform(-jr, jr); R1 = r1 * r.uniform(1 - jl, 1 + jl); c, q = math.cos(a), math.sin(a); f = lambda u, v: (u * c - v * q, u * q + v * c); W = w * r.uniform(.9, 1.1); b = r.uniform(-.12, .12) * W
        S += [('M', *f(r0, -W * .32)), ('C', *f(r0 + (R1 - r0) * .30, -W * .62), *f(r0 + (R1 - r0) * .72, -W * .56), *f(R1, b)), ('C', *f(r0 + (R1 - r0) * .72, W * .56), *f(r0 + (R1 - r0) * .30, W * .62), *f(r0, W * .32)), 'Z']
    return pen(S, 0)
def dots_ring(R_, n, z, tw=0.):
    return ''.join(f'M{nn(R_*math.cos(2*math.pi*(i+tw)/n)-z)} {nn(R_*math.sin(2*math.pi*(i+tw)/n))}a{z} {z} 0 1 0 {2*z} 0a{z} {z} 0 1 0 {-2*z} 0z' for i in range(n))
def make_flowers():
    r = random.Random(12)
    for v in range(1):                    # large head, radius 100
        with symbol(f'sun{v}'):
            s.path(petals(19, 30, 99, 27, r, .5), '#e98a12'); s.path(petals(19, 30, 97, 25, r), '#ffc21f'); s.path(petals(19, 36, 80, 9, r, 0, .16, .05), '#ffe25a')
            d = pen(leafy(0, 0, 43, 43, 11, r, wob=0, h=.42), 1); s.path(d, '#a2541c'); s.circle(0, 0, 40, '#6b301c'); s.path('M40 0A40 40 0 0 1 -28.300 28.300A48 48 0 0 0 40 0Z'.replace('.300', '.3'), '#4a1f1c')
            s.path(dots_ring(35, 26, 2.6) + dots_ring(28.5, 21, 2.4, .5), '#d98a2b'); s.circle(0, 0, 21, '#4a2118'); s.path(dots_ring(16, 12, 2.2) + dots_ring(9.5, 7, 2, .3), '#8f5a25'); s.circle(-2, -3, 6, '#7c8a34')
            s.path('M-31 -17A36 36 0 0 1 -10 -34', stroke='#b56a2c', sw=4)
    with symbol('sun2'):                  # middle size, radius 100, fewer points
        s.path(petals(15, 26, 100, 34, r, .5, .05), '#ee9414'); s.path(petals(15, 26, 97, 31, r, 0, .05), '#ffc928'); s.circle(0, 0, 42, '#7a381c'); s.circle(-2, -3, 32, '#512318'); s.path(dots_ring(36, 13, 3.4), '#d98a2b'); s.circle(-3, -4, 11, '#87602a')
    with symbol('sun3'):                  # far away
        s.path(petals(11, 20, 102, 50, r, 0, .04), '#ffc51f'); s.circle(0, 0, 44, '#6b301c'); s.circle(-6, -7, 20, '#a2602a')
    with symbol('leafS'):                 # heart shaped leaf, stalk at 0,0, pointing right, 100 long
        s.path('M0 0C6 -30 34 -44 58 -36C78 -28 92 -12 102 4C82 14 62 30 40 32C18 32 4 20 0 0Z', '#2e8f4c'); s.path('M0 0C6 -30 34 -44 58 -36C78 -28 92 -12 102 4C70 -4 34 -6 0 0Z', '#5cb84e'); s.path('M4 0Q50 -8 96 4M26 -3L42 -26M48 -4L66 -24M30 0L42 20M54 0L66 14', stroke='#1d6f4a', sw=3)
    with symbol('leafD'): s.path('M0 0C6 -30 34 -44 58 -36C78 -28 92 -12 102 4C82 14 62 30 40 32C18 32 4 20 0 0Z', '#1a6b50'); s.path('M0 0C6 -30 34 -44 58 -36C78 -28 92 -12 102 4C70 -4 34 -6 0 0Z', '#257f52')
    with symbol('fire'):                  # Indian blanket: red with yellow tips, radius 50
        s.path(petals(13, 10, 50, 24, r, 0, .05, .03), '#ffc52e'); s.path(petals(13, 8, 36, 21, r, 0, .05, .03), '#e8352f'); s.circle(0, 0, 14, '#8f1f3a'); s.path(dots_ring(9.5, 8, 2.2), '#ffb03a'); s.circle(-1, -1, 4.5, '#5a1636')
    with symbol('bell'):                  # Texas bluebell: violet cup, radius 50
        s.path(petals(5, 0, 50, 48, r, .15, .03, .03), '#7a4fe0'); s.path(petals(5, 0, 42, 26, r, .15, .03, .03), '#a07ff5'); s.path(petals(5, 0, 20, 12, r, .15), '#4a2aa0'); s.circle(0, 0, 7, '#ffe45a')
def stem(x0, y0, x1, y1, w, bend=0., col='#2f8a4a', lt='#6cc253'):
    m = ((x0 + x1) / 2 + bend, (y0 + y1) / 2); d = f'M{nn(x0,0)} {nn(y0,0)}Q{nn(m[0],0)} {nn(m[1],0)} {nn(x1,0)} {nn(y1,0)}'; s.path(d, stroke=col, sw=nn(w)); s.path(f'M{nn(x0-w*.22,0)} {nn(y0,0)}Q{nn(m[0]-w*.22,0)} {nn(m[1],0)} {nn(x1-w*.22,0)} {nn(y1,0)}', stroke=lt, sw=nn(w * .3))
def blades(pts, h, w, cols, seed, lean=.35):
    """grass: thin curved blades standing on the points, a few colours"""
    r = random.Random(seed); D = {c: [] for c in cols}
    for x, y in pts:
        for _ in range(r.randint(3, 5)):
            H = h * r.uniform(.6, 1.2); l = r.uniform(-lean, lean) * H; X = x + r.uniform(-w, w) * 2.2; W = w * r.uniform(.7, 1.1)
            D[r.choice(cols)] += [('M', X - W / 2, y), ('Q', X - W * .3 + l * .2, y - H * .6, X + l, y - H), ('Q', X + W * .6 + l * .2, y - H * .5, X + W / 2, y), 'Z']
    for c, v in D.items(): s.path(pen(v, 0), c)
def head(x, y, r, kx=1., rot=None, v=None, R=random.Random(31)):
    n = v or ('sun3' if r < 19 else 'sun2' if r < 40 else 'sun0'); use(n, x, y, r / 100, R.uniform(-30, 30) if rot is None else rot, kx=r / 100 * kx)
def field(x0, x1, rows, seed, edge=lambda y: 1e9, lo=lambda y: -1e9):
    """rows of sunflowers, small far away and big close by"""
    r = random.Random(seed)
    for y, z in rows:
        x = x0 + r.uniform(0, z); L = []; 
        while x < min(x1, edge(y)):
            if x > lo(y): L.append((x + r.uniform(-.3, .3) * z, y + r.uniform(-.42, .42) * z, z * r.uniform(.84, 1.12)))
            x += z * 1.86
        for a, b, q in L:
            if q > 15:
                for m in (-1, 1): use('leafS' if r.random() < .5 else 'leafD', a + m * q * .2, b + q * r.uniform(1.0, 1.5), q / 62, r.uniform(14, 44) if m > 0 else r.uniform(136, 166))
            else: s.path(f'M{nn(a,0)} {nn(b,0)}v{nn(q*2.4,0)}M{nn(a-q,0)} {nn(b+q*1.5,0)}l{nn(q,0)} {nn(q*.8,0)}l{nn(q,0)} {nn(-q,0)}', stroke='#2e8f4c', sw=nn(q * .42))
        for a, b, q in L: head(a, b, q, r.uniform(.82, 1), R=r)

# ------------------------------------------------------------------ middle ground: cattle, bales, post oaks, deer, people, bench, pond, cypress
def cow(x, y, k, col='#b9482c', flip=False, graze=True, face='#fff4e6'):
    """a far-off cow, feet at y, facing left; about 100 long"""
    d = darken(col, .3)
    with s.at(x, y, k, 0, flip):
        s.path(bx(-30, -30, 9, 30) + bx(30, -30, 9, 30), d); s.path(bx(-40, -30, 10, 30) + bx(40, -32, 10, 32), col); s.path(bx(-40, -9, 10, 9) + bx(40, -9, 10, 9), face)
        s.path(sm([(-46,-58),(-20,-64),(20,-62),(48,-62),(54,-44),(46,-26),(0,-20),(-36,-24),(-50,-40)]), col); s.path(sm([(50,-40),(46,-26),(0,-20),(-36,-24),(-20,-32),(20,-30)]), d); s.path('M53 -56q8 14 4 34', stroke=d, sw=4)
        if graze: s.path(limb([(-38,-46),(-58,-32),(-66,-14)], [26,18,13], 4, d=1), col); s.ellipse(-68, -11, 9, 12, face); s.path('M-60 -24l12 -4l-6 9z', d)
        else: s.path(limb([(-36,-50),(-54,-66),(-64,-72)], [28,20,15], 4, d=1), col); s.ellipse(-68, -72, 13, 10, face); s.path('M-58 -80l13 -4l-6 10z', d); s.circle(-68, -74, 2.2, NIGHT)
def bale(x, y, k):
    """round hay bale"""
    with s.at(x, y, k): s.ellipse(8, 0, 48, 7, '#c9851f'); s.path('M-14 -56H22A28 28 0 0 1 22 0H-14Z', '#e79a2a'); s.path('M10 -56H22A28 28 0 0 1 22 0H10C24 -10 24 -46 10 -56Z', '#c47520'); s.ellipse(-14, -28, 22, 28, '#ffdf7a'); s.path('M-14 -28a5 7 0 1 1 5 7a12 15 0 1 1 9 -14a16 20 0 1 1 -14 -16', stroke='#d9922a', sw=3)
def deer(x, y, k, flip=False, fawn=False):
    c, d, w = '#c98a55', '#8f5640', '#fff0dc'
    with s.at(x, y, k, 0, flip):
        s.path('M-20 -34L-22 0M-12 -34L-10 0M22 -36L20 0M30 -36L32 0', stroke=d, sw=4.5); s.path(sm([(-32,-52),(-10,-54),(18,-54),(38,-50),(36,-34),(8,-30),(-22,-32)]), c); s.path('M36 -50q10 2 7 14q-8 0 -10 -8z', w)
        s.path(limb([(-24,-44),(-36,-64),(-40,-78)], [19,12,9], 4, d=1), c); s.path(sm([(-36,-88),(-46,-82),(-58,-74),(-54,-69),(-40,-72),(-33,-80)]), c); s.path('M-36 -86l5 -13l4 13zM-42 -86l-4 -12l9 8z', d); s.circle(-45, -80, 2, NIGHT)
        if fawn: s.path(''.join(f'M{a} {b}h.1' for a, b in ((-14,-46),(-2,-48),(10,-47),(22,-46),(-6,-40),(6,-41),(18,-40))), stroke=w, sw=4)
def postoak(x, y, k):
    with s.at(x, y, k): s.path('M0 0L0 -40M0 -28L-20 -52M0 -30L20 -54', stroke='#5a3350', sw=9); s.path(pen(leafy(0, -66, 46, 30, 17, random.Random(int(x)), wob=.1), 0), '#1c6b52'); s.path(pen(leafy(-6, -74, 36, 20, 16, random.Random(int(x) + 1), wob=.1), 0), '#3f9f52')
def bench(x, y, k):
    with s.at(x, y, k): s.ellipse(2, 1, 58, 6, '#1f6b40'); s.path('M-44 -26C-34 -20 -34 -8 -42 0H-18C-26 -8 -26 -20 -16 -26ZM16 -26C26 -20 26 -8 18 0H42C34 -8 34 -20 44 -26Z', '#cdb9c9'); s.rect(-56, -36, 112, 12, '#f6e7dc', r=3); s.rect(-56, -28, 112, 4, '#cdb9c9')
def couple(x, y, k):
    """under the Century Tree one asks and one says yes"""
    with s.at(x, y, k):
        s.ellipse(0, 1, 62, 6, '#2c7a45')
        # standing, hands to the cheeks
        s.path('M-36 -58L-40 -2M-26 -58L-24 -2', stroke='#8d5a3b', sw=7); s.path('M-46 -2h12v4h-14zM-30 -2h12q3 4 0 4h-12z', '#fff4e6'); s.rect(-35, -104, 8, 12, '#7a4a30'); s.path('M-42 -96H-20L-8 -40H-50Z', '#ffd23f'); s.path('M-28 -96H-20L-8 -40H-20Z', '#e8a321')
        s.path('M-40 -92Q-54 -84 -42 -104M-22 -92Q-6 -86 -19 -104', stroke='#8d5a3b', sw=6); s.circle(-31, -111, 12.5, '#8d5a3b'); s.path('M-45 -104C-50 -130 -14 -132 -17 -106C-20 -100 -18 -98 -20 -118C-30 -112 -40 -118 -42 -114C-44 -108 -42 -100 -45 -104Z', '#33204f')
        # kneeling with the ring
        s.path('M34 -34L14 -30L14 -2M36 -30L44 -4L60 -4', stroke='#3a5bd0', sw=11); s.path('M6 -4h16q2 5 0 6h-18q-1 -4 2 -6zM56 -10l12 2q2 6 -2 9l-12 -4z', '#5a2d1a'); s.path('M24 -74Q36 -82 46 -72L46 -32H26Z', '#fff4e6'); s.path('M38 -78Q44 -78 46 -72L46 -32H38Z', '#d8c4d6')
        s.path('M28 -64L6 -60', stroke='#f1c19b', sw=6.5); s.circle(1, -61, 5, 'none', stroke='#ffc21f', sw=3); s.circle(35, -88, 12, '#f1c19b'); s.path('M22 -92C22 -108 50 -108 48 -86C46 -80 44 -92 38 -94C32 -92 26 -92 22 -92Z', '#7a3b22')
def walker(x, y, k, skin, top, legs, hair, bag=None, flip=False, long=False):
    with s.at(x, y, k, 0, flip):
        s.ellipse(0, 1, 26, 5, '#3f9a48'); s.path('M-2 -42L-14 -2M2 -42L14 -4', stroke=legs, sw=10); s.path('M-22 -4h12v5h-14zM8 -5h13q3 5 0 5h-13z', '#ffffff')
        if bag: s.rect(6, -80, 17, 34, bag, r=7)
        s.rect(-12, -82, 24, 44, top, r=9); s.path('M0 -74Q-10 -58 -20 -56', stroke=skin, sw=6.5); s.circle(-1, -94, 11.5, skin); s.path('M-13 -96C-12 -112 14 -112 12 -90C10 -82 8 -96 2 -100C-4 -98 -10 -98 -13 -96Z' if not long else 'M-13 -96C-12 -114 16 -112 14 -86C14 -72 4 -74 6 -84C8 -94 4 -98 0 -100C-6 -98 -10 -98 -13 -96Z', hair)
def lamp(x, y, k):
    with s.at(x, y, k): s.circle(0, -96, 26, '#fff0a0', opacity=.28); s.rect(-3, -84, 6, 84, '#33204f'); s.rect(-7, -6, 14, 6, '#33204f', r=2); s.path('M-9 -84L-12 -104H12L9 -84Z', '#ffe98a'); s.path('M-14 -104L0 -116L14 -104ZM-10 -86h20v5h-20z', '#33204f')
def myrtle(x, y, k, i):
    """crape myrtle in summer bloom"""
    with s.at(x, y, k): s.path('M-3 0L-8 -46L-22 -70M2 0L6 -50L22 -76M0 0L0 -60', stroke='#a8685a', sw=6)
    use(f'm{i%3}', x, y - 92 * k, .62 * k); 
def feather_tufts():
    """plump, feathery cypress sprays"""
    for v, c in enumerate((('#3d9a54', '#7cc44a', '#c3e256', '#f3f79a'), ('#23805a', '#4eaa50', '#93ce4c', '#cfe964'))):
        for i in range(2):
            r = random.Random(f'cy{v}{i}')
            with symbol(f'f{v}{i}'):
                for (cx, cy, rx, ry), col in zip(((0, 0, 100, 50), (-4, -10, 91, 38), (-14, -25, 64, 20)), c): s.path(pen(leafy(cx, cy, rx, ry, 10, r, wob=.12, h=1.05), 0), col)
                g = []
                for _ in range(9): g += leaf(100 * r.uniform(-.62, .5), r.uniform(-40, -14), 19, 5, r.uniform(-.9, .2))
                s.path(pen(g, 0), c[3])
def cypress(x, y, h, seed=1):
    """bald cypress: bare red-brown trunk on a flared foot with knees, light feathery crown"""
    r = random.Random(seed); w = h * .26; tr, td, tl = '#b86c50', '#7f4150', '#e39a6a'; k = h / 470
    s.path(f'M{nn(x-w*.44)} {y}C{nn(x-w*.17)} {nn(y-h*.05)} {nn(x-w*.13)} {nn(y-h*.16)} {nn(x-w*.04)} {nn(y-h*.9)}H{nn(x+w*.04)}C{nn(x+w*.13)} {nn(y-h*.16)} {nn(x+w*.17)} {nn(y-h*.05)} {nn(x+w*.44)} {y}Z', tr); s.path(f'M{nn(x+w*.08)} {y}C{nn(x+w*.03)} {nn(y-h*.08)} {nn(x+w*.03)} {nn(y-h*.3)} {x} {nn(y-h*.9)}H{nn(x+w*.04)}C{nn(x+w*.13)} {nn(y-h*.16)} {nn(x+w*.17)} {nn(y-h*.05)} {nn(x+w*.44)} {y}Z', td)
    s.path(f'M{nn(x-w*.28)} {nn(y-2)}Q{nn(x-w*.10)} {nn(y-h*.06)} {nn(x-w*.07)} {nn(y-h*.2)}M{nn(x-w*.10)} {nn(y-2)}Q{nn(x-w*.02)} {nn(y-h*.05)} {nn(x-w*.01)} {nn(y-h*.14)}', stroke=tl, sw=nn(5 * k)); s.path(f'M{nn(x+w*.24)} {nn(y-2)}Q{nn(x+w*.10)} {nn(y-h*.05)} {nn(x+w*.08)} {nn(y-h*.16)}', stroke='#5c2c42', sw=nn(4 * k))
    for q, z in ((-.84, .055), (-.64, .038), (.62, .045)): X = x + q * w; z *= h; s.path(f'M{nn(X-z*.42)} {y}q{nn(z*.1)} {nn(-z)} {nn(z*.42)} {nn(-z)}q{nn(z*.3)} 0 {nn(z*.42)} {nn(z)}z', tr if q < 0 else td); s.path(f'M{nn(X-z*.12)} {nn(y-3)}q0 {nn(-z*.5)} {nn(z*.1)} {nn(-z*.66)}', stroke=tl if q < 0 else tr, sw=nn(3 * k))
    for m, t, d in ((-1,.36,.13),(1,.40,.12),(-1,.52,.10),(1,.56,.09)): s.line(x, y - t * h + 24 * k, x + m * d * h, y - t * h, td, nn(5 * k))
    # small sprays from the top down, darker away from the light
    N = 11
    for i in range(N):
        t = i / (N - 1); Y = y - h * (.945 - .605 * t ** 1.3); W = h * (.008 + .154 * t ** .8) * (.84 if i == N - 1 else 1); n = 1 + round(4.3 * t)
        for j in range(n)[::-1]:
            v = (j + .5) / n * 2 - 1 + r.uniform(-.10, .10); q = (.20 + .18 * t ** .7) * k * r.uniform(.9, 1.15); use(f'f{0 if v < .22 else 1}{r.randrange(2)}', x + v * W, Y + abs(v) * 9 * k + r.uniform(-5, 5) * k, q, v * 13 + r.uniform(-6, 6))

# ------------------------------------------------------------------ a Hereford calf (feet at x,y, facing left), an egret on its back, ducks
def calf(x, y, k, lick=None):
    c, d, l, w, ws, pk = '#cf5a2c', '#9c3a2c', '#ee8b4e', '#fff7ea', '#e9cfd6', '#ffb4ae'; hoof = '#4a2a48'
    def leg(p, wd, col, sock, _):
        X, Y = p[-1]; p = p[:-1] + [(X, Y - 9)]; s.path(limb(p, wd, 5, d=1), col); s.path(limb(p, [v + 1.6 for v in wd], 5, t0=.52, d=1), sock)
        s.path(f'M{X-15} {Y-13}q15 -7 30 0l5 13h-41z', hoof); s.path(f'M{X-15} {Y-13}q8 -4 13 -4l-3 17h-16z', '#6d4766')
    with s.at(x, y, k):
        # far legs
        leg([(-136,-206),(-156,-140),(-164,-80),(-160,-42),(-168,-4)], [66,46,31,24,26], d, ws, 0); leg([(150,-210),(142,-150),(170,-94),(160,-46),(156,-4)], [86,56,30,24,26], d, ws, 0)
        # body
        body = [(-92,-306),(-30,-299),(50,-294),(130,-301),(192,-300),(234,-278),(254,-232),(248,-186),(222,-156),(170,-143),(90,-132),(0,-128),(-70,-134),(-132,-152),(-172,-186),(-186,-230),(-160,-278)]
        s.path(sm(body), c); s.path(sm([(240,-236),(248,-190),(222,-156),(170,-143),(90,-132),(0,-128),(-70,-134),(-132,-152),(-150,-172),(-80,-160),(10,-156),(100,-160),(170,-172),(214,-200)]), d)
        s.path(sm([(-60,-297),(0,-294),(50,-289),(130,-296),(190,-294),(230,-268),(190,-282),(120,-283),(50,-276),(-4,-282)]), l)
        s.path(sm([(-100,-146),(-60,-133),(0,-126),(84,-129),(130,-137),(84,-146),(10,-146),(-60,-152)]), w); s.path(sm([(-88,-141),(-60,-133),(0,-126),(84,-129),(130,-137),(84,-137),(10,-136),(-50,-140)]), ws)
        # neck: red with a white crest and a white dewlap
        s.path(sm([(-64,-300),(-118,-344),(-172,-398),(-226,-424),(-262,-384),(-250,-322),(-222,-272),(-196,-222),(-160,-170),(-110,-190),(-76,-240)]), c)
        s.path(sm([(-262,-388),(-262,-344),(-240,-292),(-214,-244),(-196,-206),(-172,-166),(-130,-142),(-96,-136),(-108,-160),(-140,-182),(-160,-218),(-180,-260),(-212,-314),(-232,-360)]), w); s.path(sm([(-196,-206),(-172,-166),(-130,-142),(-96,-136),(-126,-158),(-158,-180),(-176,-212),(-190,-244)]), ws)
        s.path(sm([(-238,-352),(-206,-338),(-176,-300),(-158,-250),(-150,-210),(-168,-240),(-190,-282),(-216,-322)]), d)
        # near legs
        leg([(188,-226),(194,-158),(226,-100),(214,-48),(208,-4)], [92,68,33,26,28], c, w, 0); s.path('M142 -240C128 -204 140 -170 164 -148', stroke=d, sw=6)
        leg([(-100,-220),(-102,-150),(-94,-84),(-98,-44),(-102,-4)], [90,56,34,26,28], c, w, 0); s.path('M-54 -250C-42 -216 -50 -180 -70 -158', stroke=d, sw=6)
        s.path(sm([(-52,-301),(-104,-342),(-160,-398),(-214,-436),(-206,-400),(-160,-362),(-112,-318),(-76,-298)]), w)
        s.path('M-112 -326q-6 12 -18 10', stroke=ws, sw=5)
        s.path('M70 -254q8 8 18 2M20 -240q8 8 18 2M104 -222q8 8 18 2M46 -206q8 8 18 2M-8 -200q8 8 18 2M96 -186q8 8 18 2', stroke=d, sw=4)
        # head, tilted to reach up
        with s.at(-240, -404, 1.06, 40):
            for m in (-1, 1):
                g = (lambda *q: q) if m > 0 else (lambda *q: [(-a, b) for a, b in q])
                s.path(sm(list(g((40,-40),(66,-66),(104,-80),(140,-66),(146,-44),(120,-28),(80,-22),(48,-18)))), d if m < 0 else c); s.path(sm(list(g((64,-44),(92,-62),(124,-58),(130,-46),(104,-36),(76,-32)))), '#f59a8c')
            face = [(-34,-66),(0,-76),(34,-66),(55,-36),(56,0),(47,34),(42,64),(42,90),(26,110),(0,116),(-28,110),(-44,90),(-44,62),(-48,34),(-55,0),(-54,-36)]
            s.path(sm(face), w); s.path(sm([(40,-62),(56,-34),(57,0),(48,36),(42,64),(34,50),(34,20),(40,-10)]), c); s.path(sm([(-40,-62),(-56,-34),(-56,0),(-49,34),(-44,60),(-40,36),(-42,6),(-46,-20)]), d)
            s.path(sm([(22,-22),(44,-20),(48,4),(36,20),(20,14),(14,-6)]), l)
            # open mouth, tongue, and the muzzle over them
            s.path('M-46 80C-46 104 -24 122 0 118C22 116 38 102 42 86Z', '#7a1f4a')
            if lick: tongue(lick, [18, 29, 31, 26, 6])
            s.path(sm([(-40,64),(-20,54),(4,52),(28,56),(42,68),(45,86),(32,100),(6,105),(-22,103),(-46,90)]), pk); s.path(sm([(-46,90),(-22,103),(6,105),(32,100),(45,86),(32,92),(4,97),(-24,95)]), '#f08f96')
            s.path('M-26 70c-9 -1 -13 8 -8 14c7 2 14 -4 12 -10zM18 70c9 -2 14 6 9 13c-7 3 -15 -3 -13 -9z', '#9c3a55')
            # eyes
            for ex in (-31, 33):
                s.ellipse(ex, -2, 13, 17.5, NIGHT); s.circle(ex - 4, -9, 5.4, '#ffffff'); s.circle(ex + 4.5, 5, 2.4, '#ffffff'); m = 1 if ex > 0 else -1; s.path(f'M{ex-13*m} -15Q{ex} -27 {ex+15*m} -14M{ex+13*m} -12l{8*m} -7M{ex+9*m} -18l{6*m} -9', stroke=NIGHT, sw=4.2)
            # curly forelock
            s.path('M-34 -62C-44 -92 -18 -100 -8 -88C0 -104 28 -102 28 -84C44 -84 46 -62 32 -56C34 -40 14 -36 8 -46C2 -32 -18 -34 -18 -46C-30 -42 -40 -50 -34 -62Z', '#ffffff'); s.path('M-22 -70q8 -12 16 -2M4 -78q12 -6 16 6M-8 -52q8 6 14 -4M18 -58q8 2 10 -8', stroke=ws, sw=5)
        s.path('M-151 -346l24 -5q5 0 6 5l5 34q-14 9 -30 6l-9 -34q-1 -5 4 -6z', '#f2a81d'); s.path('M-155 -347l23 -5q5 0 6 5l5 33q-14 8 -28 5l-9 -33q-1 -4 3 -5z', '#ffd83d'); s.circle(-141, -340, 3.6, '#9c5a1a')
def tongue(p, w):
    s.path(limb(p, w, 6, d=1), '#d8436c'); s.path(limb(p, w, 6, off=-.10, thin=.70, d=1), '#ff7f9c'); s.path(limb(p, w, 6, off=.02, thin=.12, t0=.15, t1=.8, d=1), '#d8436c')
def egret(x, y, k):
    with s.at(x, y, k):
        s.path('M-2 -58L-6 -30L-4 0M16 -56L18 -30L18 0', stroke='#c96a2e', sw=6); s.path('M-16 1h16M8 1h16', stroke='#c96a2e', sw=6)
        s.path(sm([(92,-58),(48,-96),(8,-112),(-24,-104),(-34,-82),(-18,-58),(18,-46),(56,-50)]), '#ffffff'); s.path(sm([(92,-58),(60,-72),(20,-66),(-18,-62),(10,-48),(56,-50)]), '#cfdcff'); s.path(sm([(70,-68),(34,-98),(4,-104),(14,-88),(40,-74)]), '#ffc98a')
        s.path(limb([(-12,-86),(-40,-112),(-26,-140),(-36,-164)], [44,28,20,20], 5, d=1), '#ffffff'); s.path(limb([(-16,-78),(-42,-104),(-32,-128)], [22,14,4], 5, d=1), '#ffb466')
        s.ellipse(-38, -166, 17, 12.5, '#ffffff'); s.path('M-50 -174C-40 -186 -20 -182 -12 -164C-22 -172 -36 -176 -50 -174Z', '#ffa94f'); s.path('M-52 -170L-90 -158L-50 -160Z', '#ffb52e'); s.path('M-52 -164L-90 -158L-50 -160Z', '#e8862a'); s.circle(-42, -168, 3.2, NIGHT)
def duck(x, y, k, flip=False):
    """black-bellied whistling duck, waterline at y, facing left"""
    with s.at(x, y, k, 0, flip):
        s.path(sm([(-46,-4),(-50,-24),(-34,-38),(-4,-36),(30,-36),(58,-46),(66,-40),(52,-16),(34,-2),(0,2)]), '#c25c34'); s.path(sm([(-30,-2),(-10,-14),(26,-14),(52,-18),(34,-2),(0,2)]), '#33204f'); s.path(sm([(-14,-34),(12,-40),(40,-36),(56,-40),(40,-22),(8,-18),(-12,-24)]), '#8a3d33'); s.path('M-8 -23Q18 -12 46 -26', stroke='#fff0d8', sw=5)
        s.path(limb([(-34,-18),(-44,-40),(-38,-58),(-42,-70)], [34,24,17,18], 5, d=1), '#e09a6a'); s.ellipse(-44, -72, 15, 12, '#e6dbe2'); s.path('M-56 -78C-48 -90 -30 -86 -28 -70C-36 -78 -46 -80 -56 -78Z', '#7a4238'); s.path('M-56 -76Q-74 -74 -78 -66Q-68 -62 -56 -66Z', '#ff5d63'); s.circle(-47, -74, 3.4, NIGHT)
def duckling(x, y, k):
    with s.at(x, y, k): s.path(sm([(-20,-2),(-22,-14),(-6,-20),(16,-18),(26,-20),(20,-4),(4,2)]), '#ffd54a'); s.path('M-8 -19Q8 -16 24 -19L16 -9Q0 -10 -8 -19Z', '#6b3a34'); s.circle(-22, -26, 12, '#ffd54a'); s.path('M-33 -30Q-22 -42 -11 -30Q-22 -34 -33 -30Z', '#6b3a34'); s.path('M-32 -25l-10 4l10 3z', '#ff8a3c'); s.circle(-25, -27, 2.5, NIGHT)

# ------------------------------------------------------------------ Chip's things
CAN = ('#c9305a', '#8a1a4a', '#ff8ba0', '#ffe3c4')
def watering_can(x, y, k, rot):
    c, d, l, w = CAN
    with s.at(x, y, k, rot):
        s.path('M52 -34C96 -46 104 26 54 30', stroke=d, sw=13); s.path('M52 -36C92 -46 100 22 54 26', stroke=c, sw=8)
        s.path('M-40 34L-58 6L-136 -66L-122 -76L-40 -20Z', d); s.path('M-46 20L-60 0L-134 -66L-122 -76L-42 -14Z', c); s.path('M-52 -2L-124 -68', stroke=l, sw=5)
        s.path('M-112 -84C-128 -92 -150 -70 -148 -54Z', d); s.path(limb([(-108,-86),(-128,-72),(-146,-50)], [10,20,10], 4, d=1), w); s.path('M-122 -80h.1M-130 -74h.1M-137 -66h.1M-142 -57h.1M-129 -65h.1M-120 -71h.1', stroke='#c98f78', sw=4)
        s.path('M-56 -48H56L64 50Q0 68 -64 50Z', c); s.path('M20 -48H56L64 50Q46 58 26 60Z', d); s.path('M-44 -40L-50 44', stroke=l, sw=9)
        s.path('M-59.500 -8Q0 8 59.500 -8L61 10Q0 28 -61 10Z'.replace('.500', '.5'), w); s.path('M21 -1Q42 -3 59.5 -8L61 10Q44 16 24 18.500Z'.replace('.500', '.5'), '#e8b58f')
        s.ellipse(0, -48, 56, 13, d); s.path('M-56 -48A56 13 0 0 0 56 -48A60 9 0 0 1 -56 -48Z', l)
        s.path('M-46 -50C-50 -112 34 -116 44 -50', stroke=d, sw=15); s.path('M-46 -52C-48 -110 32 -114 42 -52', stroke=c, sw=9)
def hat():
    """cream felt hat with a sunflower in the band, drawn in Chip's own units"""
    c, d, k, l = '#ffeccb', '#ecc48e', '#c78f5e', '#fffaf0'
    s.path('M-146 -128C-120 -150 -108 -122 -70 -112H70C108 -122 120 -150 146 -128C126 -84 70 -66 0 -66S-126 -84 -146 -128Z', k)
    s.path('M-66 -98C-70 -142 -64 -178 -36 -186C-20 -190 -10 -172 0 -172C10 -172 20 -190 36 -186C64 -178 70 -142 66 -98Q0 -84 -66 -98Z', c); s.path('M22 -182Q30 -188 36 -186C64 -178 70 -142 66 -98Q48 -94 26 -92C34 -124 34 -156 22 -182Z', d)
    s.path('M0 -172C10 -172 14 -180 22 -184C20 -160 12 -144 0 -136C-12 -144 -20 -160 -22 -184C-14 -180 -10 -172 0 -172Z', d); s.path('M-52 -114C-54 -146 -50 -166 -38 -175', stroke=l, sw=7)
    s.path('M-67 -118Q0 -102 67 -118L66 -96Q0 -80 -66 -96Z', '#a51d4d'); s.path('M28 -111Q50 -114 67 -118L66 -96Q48 -92 28 -89Z', '#741440')
    s.path('M-146 -128C-122 -104 -70 -92 0 -90S122 -104 146 -128C130 -92 72 -72 0 -72S-130 -92 -146 -128Z', c); s.path('M40 -92C86 -96 126 -108 146 -128C130 -92 86 -76 34 -72.500Z'.replace('.500', '.5'), d); s.path('M-134 -118C-112 -100 -70 -88 -20 -86', stroke=l, sw=5)
def boots():
    c, d, l = '#b3295a', '#74143f', '#ffb45a'
    for m in (-1, 1):
        with s.at(m * 42, 0, 1, 0, m < 0):
            s.path('M-19 104H19L17 142C24 146 44 148 48 158Q48 166 40 166H-18Q-22 150 -19 104Z', c); s.path('M4 104H19L17 142C24 146 44 148 48 158Q48 166 40 166H18C4 150 2 128 4 104Z', d); s.rect(-20, 162, 66, 7, '#3d1a35', r=3); s.rect(-20, 160, 18, 14, '#3d1a35', r=2)
            s.path('M-19 104Q0 114 19 104V110Q0 121 -19 110Z', l); s.path('M-8 122q6 10 0 20M2 122q6 10 0 20', stroke=l, sw=3.4)
def seedling(x, y, k, seed=5, n=13):
    """a young live oak, foot at x,y"""
    r = random.Random(seed)
    with s.at(x, y, k):
        P = [(0,0),(-3,-40),(5,-84),(-2,-128),(4,-158)]; s.path(limb(P, [9,8,6.5,5,3], 5, d=1), '#8a5238'); A = []; B = []
        for i in range(n):
            t = i / (n - 1); q = dense(P, 6); X, Y = q[int(4 + t * (len(q) - 5))]; m = 1 if i % 2 else -1; a = -math.pi / 2 + m * (1.25 - t * .85) + r.uniform(-.15, .15); L = 52 - 16 * abs(t - .4) * 1.6
            (A if m < 0 else B).extend(leaf(X + math.cos(a) * L * .55, Y + math.sin(a) * L * .55, L, 18, a))
        A += leaf(4, -174, 36, 14, -math.pi / 2)
        s.path(pen(B, 1), '#1a7a4e'); s.path(pen(A, 1), '#3aa84f'); s.path(pen([z for g in range(0, len(A), 4) for z in [('M', *A[g][1:]), ('L', *A[g + 1][3:])]], 1), stroke='#a9e05a', sw=2.6); s.path(pen([z for g in range(0, len(B), 4) for z in [('M', *B[g][1:]), ('L', *B[g + 1][3:])]], 1), stroke='#5cc05a', sw=2.6)
def acorn(x, y, k, rot=0, col='#8fbf3f'):
    with s.at(x, y, k, rot): s.path('M-13 -4C-13 14 -5 22 0 28C5 22 13 14 13 -4Z', col); s.path('M3 -4H13C13 14 5 22 0 28C6 16 6 6 3 -4Z', darken(col, .28)); s.path('M-7 2Q-7 10 -4 15', stroke=lighten(col, .55), sw=3); s.path('M-17 -3Q-15 -19 0 -20Q15 -19 17 -3Q0 4 -17 -3Z', '#9a5a34'); s.path('M4 -19.500Q15 -18 17 -3Q10 0 4 .500Z'.replace('.500','.5'), '#6e3a30'); s.path('M0 -19q-1 -7 4 -10', stroke='#6e3a30', sw=4)
def pot(x, y, k, seed):
    with s.at(x, y, k): s.path('M-30 -46H30L22 0H-22Z', '#e2703a'); s.path('M8 -46H30L22 0H4Z', '#b34a35'); s.rect(-34, -56, 68, 13, '#f59152', r=3); s.rect(10, -56, 24, 13, '#cc5d3a', r=3)
    seedling(x, y - 54 * k, k * .62, seed, 9)
def crate(x, y, k):
    """slatted wooden box"""
    with s.at(x, y, k):
        s.rect(-72, -46, 144, 46, '#8a4a34')
        for q in (-46, -22): s.rect(-76, q, 152, 18, '#e0a05c', r=2); s.rect(-76, q, 152, 4, '#f9c988', r=2); s.rect(40, q, 36, 18, '#bb7444', r=2)
        for q in (-76, 64): s.rect(q, -52, 12, 54, '#c98148', r=2)
        s.path(''.join(f'M{a} {b}h.1' for a in (-70, 70) for b in (-37, -13)), stroke='#6b3a2c', sw=5)
def pour(x, y, tx, ty, front=False):
    """water from the rose at x,y falling to tx,ty: strands behind the plant, a few drops in front"""
    r = random.Random(6); d = ''; e = []
    for i in range(6):
        X, Y = x - 6 + i * 2, y - 20 + i * 8.4; ex, ey = tx - 44 + i * 17, ty + (4, 10, 14, 14, 9, 3)[i]; mx, my = X - 22 + i * 3, Y + 22; d += f'M{nn(X)} {nn(Y)}Q{nn(mx)} {nn(my)} {nn(ex)} {nn(ey)}'
        for t in ((.42, .74) if i % 2 else (.58, .90)): e.append(((1 - t) ** 2 * X + 2 * t * (1 - t) * mx + t * t * ex, (1 - t) ** 2 * Y + 2 * t * (1 - t) * my + t * t * ey, r.uniform(.8, 1.15)))
    if not front: s.path(d, stroke='#c9f1ff', sw=5, dash='34 9 18 9')
    else: s.path(''.join(f'M{nn(a)} {nn(b_-11*q)}q{nn(8*q)} {nn(11*q)} 0 {nn(16*q)}q{nn(-8*q)} {nn(-5*q)} 0 {nn(-16*q)}z' for a, b_, q in e), '#ffffff'); s.path(''.join(f'M{nn(tx-44+i*17-9)} {ty-2+(4,10,14,14,9,3)[i]}q-4 -9 -10 -10M{nn(tx-44+i*17+9)} {ty-2+(4,10,14,14,9,3)[i]}q4 -9 10 -10' for i in (0, 2, 5)), stroke='#c9f1ff', sw=4)
def armadillo(x, y, k, flip=False):
    """nine-banded armadillo, feet at y, facing left"""
    c, d, l, p, h = '#c79ab4', '#8f5f8a', '#efd0da', '#f0b7ac', '#5a3260'
    with s.at(x, y, k, 0, flip):
        s.path(limb([(70,-26),(104,-20),(132,-8),(158,-12)], [24,16,10,4], 5, d=1), d); s.path('M88 -30q-6 10 -2 18M102 -26q-6 8 -2 14M116 -20q-5 7 -2 11M130 -15q-4 4 -2 8', stroke=l, sw=3.4)
        s.path('M-40 -18L-44 0M40 -18L46 0', stroke=h, sw=13); s.path('M-22 -16L-24 0M58 -18L62 0', stroke=d, sw=13); s.path('M-54 1h18M-34 1h16M36 1h18M52 1h16', stroke=h, sw=7)
        s.path(sm([(-70,-34),(-92,-36),(-118,-22),(-134,-10),(-128,-3),(-104,-8),(-78,-10),(-60,-16)]), p); s.path(sm([(-134,-10),(-128,-3),(-104,-8),(-78,-10),(-90,-16),(-112,-14)]), '#d98f95'); s.circle(-133, -8, 4.6, h)
        s.path('M-78 -36C-92 -52 -92 -68 -84 -74C-74 -66 -68 -50 -68 -36ZM-66 -36C-74 -54 -70 -70 -62 -74C-54 -64 -52 -48 -56 -34Z', p); s.path('M-76 -40C-84 -52 -86 -62 -82 -67C-76 -60 -72 -50 -71 -40Z', '#d98f95'); s.circle(-96, -25, 4.8, NIGHT); s.circle(-97.5, -27, 1.7, '#ffffff')
        s.path('M-76 -10C-80 -50 -52 -82 -4 -84C50 -86 84 -56 86 -14Q4 4 -76 -10Z', c); s.path('M86 -14C84 -56 60 -80 22 -83C52 -62 60 -36 56 -7Q74 -9 86 -14Z', d); s.path('M-68 -34C-62 -58 -40 -74 -10 -76', stroke=l, sw=7)
        s.path(''.join(f'M{-30+i*11} {-79+abs(i-2.6)*1.6:.1f}C{-20+i*11} -56 {-20+i*11} -30 {-28+i*11} -5' for i in range(7)), stroke=d, sw=4); s.path(''.join(f'M{-25+i*11} {-76+abs(i-2.6)*1.6:.1f}C{-15+i*11} -56 {-15+i*11} -30 {-23+i*11} -8' for i in range(6)), stroke=l, sw=2.6)
        s.path('M-76 -10Q4 4 86 -14L85 -22Q4 -6 -77 -19Z', d)

# ================================================================== the page, from far to near
make_tufts(); make_flowers(); feather_tufts()
for i in range(3): tuft(f'm{i}',('#a8286a','#e0487f','#ff86a8','#ffd0dc'),f'm{i}',(84,98,76)[i],(66,60,70)[i],16)
s.defs += [RAYDEF, GLOW]; s.out.insert(1, rays(1372,1330)+'<rect x="-2" y="1090" width="1704" height="440" fill="url(#ta-glow)"/>')
thunderhead()
# ---- prairie
s.hills(1478,'#ee8a50',amp=12,n=3,seed=2); s.hills(1520,'#ffb13a',amp=14,n=4,seed=5); s.hills(1566,'#ffd04a',amp=10,n=3,seed=1)
for x,y,k in ((330,1530,.5),(560,1536,.42),(760,1528,.5),(1000,1534,.55),(20,1540,.6)): postoak(x,y,k)
R=random.Random(9)
s.path(''.join(f'M{R.randint(0,1100)} {R.randint(1585,1650)}h{R.randint(14,46)}' for _ in range(46)),stroke='#f0a92e',sw=5)
bale(372,1628,.72); cow(478,1640,.86); bale(806,1618,.62); cow(948,1624,.62,'#c9632f'); cow(566,1604,.5,'#3a2850',True)
bell_tower(130,1672,1.0)
# ---- lawn
s.path('M-4 1664C300 1650 700 1656 1710 1650V1900H-4Z','#86cf4e'); s.path('M-4 1692C300 1684 700 1700 1000 1690S1500 1700 1710 1694V1900H-4Z','#62b84c')
s.path('M-4 1722C200 1716 420 1738 640 1742C860 1742 1000 1716 1240 1692L1250 1664H1494L1510 1694C1300 1700 1060 1744 900 1756C640 1776 300 1748 -4 1746Z','#ffe3bd'); s.path('M-4 1746C300 1748 640 1776 900 1756C1060 1744 1300 1700 1510 1694V1699C1300 1706 1060 1751 900 1763C640 1783 300 1755 -4 1753Z','#e0b58c')
academic(1372,1656,1.18)
for x,y,k,i in ((1196,1690,.95,0),(1562,1690,.95,1)): myrtle(x,y,k,i)
walker(1378,1704,.52,'#8d5a3b','#7a53e0','#2f4aa8','#33204f','#ff7a4a'); walker(1442,1707,.54,'#f1c19b','#1fa67a','#5a3350','#b5502a',None,True,True)
deer(836,1686,.56,True); deer(782,1693,.42,True,True)
# ---- pond
s.path('M1010 1800C1040 1752 1200 1740 1400 1742S1650 1736 1710 1738V1900H1080C1040 1880 990 1840 1010 1800Z','#2f9a56'); s.path('M1030 1806C1060 1762 1210 1750 1400 1752S1650 1746 1710 1748V1900H1100C1060 1880 1010 1840 1030 1806Z',s.grad('#5fd3e0','#1f9cc4','#1770a8'))
s.path('M1140 1772h70M1230 1786h110M1180 1800h60M1500 1766h120M1560 1780h60M1390 1772h60M1620 1796h70',stroke='#d6fbff',sw=5); s.path('M1330 1766h84M1346 1778h52M1336 1790h72M1352 1802h40',stroke='#ffd9a0',sw=5); s.path('M1354 1772h36M1350 1784h44M1360 1796h26',stroke='#4fc7a4',sw=4)
cypress(1662,1757,460,3)
duckling(1412,1776,.62); duckling(1448,1771,.6); duckling(1486,1776,.62); duck(1466,1812,.8)
# ---- oak
s.ellipse(640,1806,430,52,'#3f9a4c'); s.ellipse(660,1818,330,34,'#2c8148')
oak()
couple(368,1802,.88); bench(468,1828,.70)
# ---- meadow
s.path('M-10 1872C200 1858 420 1870 620 1886S1100 1900 1300 1882S1600 1870 1710 1872V2210H-10Z',s.grad('#e6da4e','#b5d048','#74b744'))
R=random.Random(2)
s.path(''.join(f'M{R.randint(560,1300)} {R.randint(1890,2120)}q{R.randint(10,26)} -7 {R.randint(28,60)} 0' for _ in range(34)),stroke='#d9e36a',sw=5)
s.path('M-10 1856C200 1842 420 1852 620 1868S1100 1880 1300 1864S1560 1852 1710 1856V2210H1640C1600 2140 1500 2080 1410 2050C1310 2020 1250 1990 1160 1966C1000 1930 760 1926 640 1936C540 1950 486 2000 480 2060S500 2170 540 2210H-10Z','#1f7a4c')
field(-6,1710,[(1868,11),(1884,14),(1904,17)],4)
field(-6,560,[(1930,23),(1964,30)],6,lambda y:592-(y-1866)*.9)
edge=dense([(640,1942),(760,1934),(900,1932),(1030,1938),(1140,1962)],7); blades([(x,y+(6 if i%2 else -5)) for i,(x,y) in enumerate(edge)]+[(x+9,y+2) for x,y in edge],32,6,['#1f7a4c','#2f8f4a','#5cb84e'],8)
field(1150,1710,[(1932,23),(1964,29),(2004,36)],5,lo=lambda y:1158+(y-1930)*2.3)
edge=dense([(1140,1964),(1230,1990),(1320,2026),(1420,2056)],6); blades([(x,y+(5 if i%2 else -4)) for i,(x,y) in enumerate(edge)],36,7,['#1f7a4c','#2f8f4a','#5cb84e'],18)
edge=dense([(612,1940),(552,1962),(506,2004),(484,2054),(484,2100),(494,2150)],6); blades([(x+(8 if i%2 else -2),y+8) for i,(x,y) in enumerate(edge)],40,7,['#1f7a4c','#2f8f4a','#5cb84e'],28,.2)
# soil, seedling, water
s.path(sm([(486,2106),(526,2084),(596,2076),(666,2082),(712,2104),(678,2124),(598,2132),(516,2124)]),'#7a4a3a'); s.path(sm([(514,2102),(556,2088),(606,2084),(662,2092),(682,2104),(638,2114),(576,2116)]),'#5a2f38')
s.path('M534 2112q16 -8 30 0M626 2120q14 -7 28 0M576 2126q12 -6 24 0M502 2108q10 -6 20 0',stroke='#a86a4c',sw=5)
pour(622,1884,620,2084); seedling(578,2102,1.0); pour(622,1884,620,2084,True)
s.ellipse(1480,2116,250,22,'#2f6f45',opacity=.6); s.ellipse(980,2103,146,20,'#4d7f3a',opacity=.55)
s.rect(1124,2064,130,16,'#9a5a34',r=2); s.rect(1124,2064,130,4,'#c98a52',r=2)
for x,y,k,q in ((1148,2094,.92,3),(1192,2091,1.0,8),(1234,2095,.86,6)): pot(x,y,.62*k,q)
crate(1189,2122,.93)
cx,cy,z=985,1887,270; SX,SY=1176,1840
s.arm(cx+116,cy+24,cx+246,cy+96,SX,SY,z,'#7a53e0')
s.chip(cx,cy,z,pose='stand',mood='joy',color='#7a53e0',shoes='#74143f',shadow=False,arms=False,look=(-6,4))
with s.at(cx,cy,z/200): boots(); hat()
use('sun0',cx+62,cy-146,.42)
watering_can(cx-195,cy-20,1.06,-28)
s.arm(cx-137,cy+24,cx-217,cy+14,cx-250,cy-104,z,'#7a53e0'); s.glove(cx-250,cy-104,z)
calf(1465,2118,1.0,[(6,98),(-30,117),(-62,121),(-88,110),(-100,88)]); s.glove(SX,SY,z); egret(1566,1822,.82)
# ---- front row
FRONT_=((196,1978,46,.92,10),(352,1996,44,.9,-20),(30,1962,42,.9,0),(462,2068,46,.86,-14),(84,2036,80,.96,-8),(256,2092,86,1,12),(396,2170,72,.94,-20),(118,2186,84,1,30),(1690,1996,56,.9,14),(1640,2130,82,1,-10),(1514,2184,60,.92,20))
r=random.Random(40)
for x,y,q,_,_ in FRONT_: stem(x+4,y+240,x,y+q*.5,q*.17,6)
for x,y,q,_,_ in FRONT_:
    for a in ((22,158,58,128) if q>60 else (28,150)): use('leafS' if r.random()<.6 else 'leafD',x,y+q*r.uniform(.72,1.0),q/r.uniform(50,60),a+r.uniform(-10,10))
for x,y,k,a,n in ((-6,2130,1.1,-14,'leafS'),(176,2150,1.0,-40,'leafS'),(330,2060,1.0,14,'leafS'),(300,2200,1.2,-24,'leafS'),(464,2190,.9,-60,'leafS'),(180,2030,.8,-20,'leafD'),(20,2110,.9,20,'leafD'),(1580,2060,1.0,200,'leafS'),(1700,2064,1.0,170,'leafS'),(1580,2200,1.0,-50,'leafS'),(1690,2080,.8,150,'leafD')): use(n,x,y,k,a)
for x,y,q,kx,a in FRONT_: head(x,y,q,kx,a)
blades([(x,2214) for x in range(470,1490,16)],62,8,['#2f8a4a','#57ad4e','#d3e65a'],3)
armadillo(778,2172,.86,True); acorn(910,2164,.62,40); acorn(936,2176,.56,-70,'#b98a3a')
FL=[('fire',1010,2168,.62),('fire',1056,2184,.5),('fire',1040,2146,.42),('bell',1122,2176,.6),('bell',1160,2158,.44),('bell',560,2172,.62),('bell',596,2190,.48),('fire',528,2186,.46),('fire',1262,2178,.66),('fire',1304,2160,.46),('bell',1330,2186,.56),('fire',1412,2182,.58),('bell',1440,2160,.42),('bell',672,2192,.4)]
for n,x,y,k in FL: s.line(x,y,x+3,2210,'#2f8a4a',5)
for i,(n,x,y,k) in enumerate(FL): use(n,x,y,k,i*37%72)
blades([(x,2216) for x in range(480,1480,38)],44,8,['#3f9f4e','#8fcb4a','#d3e65a'],9)
s.save('/home/user/sky-book/art/open-texas-am.svg')
