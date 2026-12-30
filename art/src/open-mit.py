import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('mit')
s = Scene('open-mit', u.palette, w=1700, h=2200, title=f"{u.name} under its GPU sky".replace('\n', ' '),
          desc='Dusk on the Charles River: Chip sails a small boat with a big gold sail past the Great Dome, the Green Building, the tilting Stata Center and the Longfellow Bridge, while Canada geese watch from a leafy bank. ' + f'The dark raspberry sky holds {sum(u.counts.values()):,} stars, one for each GPU.')
# top edge of everything drawn below (measured from the landscape, a little generous)
SKY = [(0, 1350), (67, 1372), (106, 1353), (180, 1347), (230, 1369), (255, 1353), (296, 1331), (328, 1310), (342, 1289), (357, 1267), (372, 1245), (387, 1223), (402, 1201), (417, 1179), (432, 1157), (447, 1135), (461, 1114), (475, 1092), (485, 1076), (486, 1033), (536, 1028), (539, 1031), (540, 1097), (542, 1114), (544, 1132), (546, 1150), (548, 1168), (550, 1185), (552, 1203), (554, 1221), (556, 1239), (558, 1257), (560, 1274), (562, 1292), (564, 1310), (566, 1328), (615, 1346), (616, 1299), (661, 1299), (662, 1244), (681, 1238), (692, 1217), (703, 1204), (713, 1190), (723, 1168), (729, 1146), (741, 1124), (763, 1102), (813, 1081), (884, 1073), (927, 1095), (954, 1117), (967, 1138), (974, 1157), (985, 1177), (995, 1191), (1006, 1204), (1017, 1217), (1022, 1239), (1037, 1244), (1038, 1299), (1083, 1299), (1084, 1325), (1201, 1314), (1235, 1305), (1236, 995), (1245, 995), (1246, 967), (1300, 950), (1344, 963), (1348, 985), (1355, 995), (1356, 1305), (1385, 1283), (1443, 1261), (1493, 1256), (1501, 1269), (1502, 1292), (1560, 1314), (1631, 1310), (1697, 1332), (1700, 1333)]
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=[s.c.ink, '#aa1866', '#cc3a78'],
         avoid=[(72, 22, text_w(str(u.rank), 330, 900) + 16, 414)])          # the whole character box of the big rank number

R = random.Random(5)
CREAM, CREAM_L, CREAM_S, CREAM_D = '#ffe9c6', '#fff8e4', '#f0b795', '#c9748a'
GOLD, WINE, PLUM = '#ffcb45', '#7c1656', '#3a0838'
RED, ORANGE, AMBER, LEAF = '#e8324f', '#ff7a35', '#ffb02e', '#2fae8f'

# ------------------------------------------------------------------ small drawing helpers
def sm(p, close=False):
    """smooth curve through points"""
    n = len(p); d = f'M{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n if close else n - 1):
        a = p[(i - 1) % n] if close or i else p[i]; b = p[i]; c = p[(i + 1) % n]; e = p[(i + 2) % n] if close or i + 2 < n else c
        d += f'C{f1(b[0]+(c[0]-a[0])/6)} {f1(b[1]+(c[1]-a[1])/6)} {f1(c[0]-(e[0]-b[0])/6)} {f1(c[1]-(e[1]-b[1])/6)} {f1(c[0])} {f1(c[1])}'
    return d + ('Z' if close else '')
def ball(x, y, r): return f'M{f1(x-r)} {f1(y)}a{f1(r)} {f1(r)} 0 1 0 {f1(2*r)} 0a{f1(r)} {f1(r)} 0 1 0 {f1(-2*r)} 0Z'
def box(x, y, w, h): return f'M{f1(x)} {f1(y)}h{f1(w)}v{f1(h)}h{f1(-w)}Z'
def quad(*p): return 'M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in p) + 'Z'
def symbol(svg):
    i = s._id('s'); s.defs.append(f'<g id="{i}">{svg}</g>'); return i
def use(i, x, y, k=1, rot=0, fill=None, kx=None):
    s.raw(f'<use href="#{i}" transform="translate({f1(x)} {f1(y)})' + (f' rotate({f1(rot)})' if rot else '') + f' scale({kx if kx is not None else k:.3g} {k:.3g})"' + (f' fill="{fill}"' if fill else '') + '/>')

# ------------------------------------------------------------------ glow around the dome: sheets of dark paper with round holes, behind the stars
glow = ''.join(f'<path d="M-10 -10H1710V1720H-10ZM{850-r} 1480a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0Z" fill="{s.c.ink}" fill-rule="evenodd" opacity="{o}"/>' for r, o in ((1010, .19), (820, .17), (640, .15), (480, .13)))
s.out.insert(1, glow)

# ------------------------------------------------------------------ evening clouds, low over Cambridge
def clouds(y, col, seed, lo, hi, sway=22):
    r = random.Random(seed); x = -80; yy = y; d = f'M-80 1720V{y}'
    while x < 1760:
        w = r.uniform(lo, hi); ny = y + r.uniform(-sway, sway); d += f'a{f1(w*.56)} {f1(w*.52)} 0 0 1 {f1(w)} {f1(ny-yy)}'; x += w; yy = ny
    s.path(d + 'V1720Z', col)
clouds(1392, '#c42d6d', 3, 120, 250); clouds(1452, '#de4a74', 8, 90, 210); clouds(1508, '#f2657a', 4, 80, 180); clouds(1560, '#ff9a7a', 6, 70, 150, 12)

# ------------------------------------------------------------------ Green Building: the slim tower with a white weather-radar ball on its roof
def green_building(x, y, h, w=88):
    c, d = '#e3a29d', '#a65079'; t = y - h
    s.line(x + 26, t, x + 26, t - 20, '#ffe3cf', 5); s.path(f'M{x+12} {t-34}Q{x+16} {t-12} {x+40} {t-14}Z', '#fff6ea'); s.line(x + 26, t - 24, x + 34, t - 36, '#fff6ea', 3)
    s.rect(x - 34, t - 12, 40, 14, d); s.circle(x - 14, t - 27, 23, '#fff6ea'); s.path(f'M{x-14} {t-50}a23 23 0 0 1 0 46a30 30 0 0 0 0 -46Z', '#e9b9c4')
    s.rect(x - w / 2, t, w, h, c); s.rect(x + w / 2 - 18, t, 18, h, d); s.rect(x - w / 2 - 3, t - 5, w + 6, 9, lighten(c, .5))
    # MIT hackers turned its windows into a giant playable game of falling blocks (April 2012, rebuilt in 2026)
    CY, YE, VI, CO, LI = '#4fe0ea', '#ffd84f', '#b79bff', '#ff7a5c', '#a8ee5e'
    PIECES = {VI: [(2, 3), (1, 4), (2, 4), (3, 4)], CY: [(4, 9), (4, 10), (4, 11), (4, 12)], YE: [(0, 11), (1, 11), (0, 12), (1, 12)], CO: [(0, 13), (0, 14), (1, 14), (2, 14)], LI: [(2, 12), (3, 12), (1, 13), (2, 13)], '#ff8fc4': [(3, 13), (4, 13), (3, 14), (4, 14)]}
    P = {q: c for c, L in PIECES.items() for q in L}; D = {}
    for j in range(int((h - 14) // 17)):
        for i in range(5): c = P.get((i, j)) or (('#ffe08a' if (i * 3 + j) % 4 else '#6d1c4c') if j > 14 else '#7a2a5e'); D[c] = D.get(c, '') + box(x - w / 2 + 6 + i * 13, t + 14 + j * 17, 9, 11.5)
    for c, d_ in D.items(): s.path(d_, c)

# ------------------------------------------------------------------ Stata Center: leaning brick towers and shiny metal
def lean(p, col, dark=None, side=.72):
    """tilted slab p = tl,tr,br,bl with a darker right plane"""
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = p; s.poly(p, col)
    s.poly([(ax + (bx - ax) * side, ay + (by - ay) * side), (bx, by), (cx, cy), (dx + (cx - dx) * side, dy + (cy - dy) * side)], dark or darken(col, .25))
def panes(p, nx, ny, w=.46, h=.5, m=.10, lit='#ffdf80', dim='#6d1c4c', seed=1, share=.55):
    """window grid that follows a tilted slab"""
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = p; r = random.Random(seed); L = D = ''
    f = lambda a, b: (ax + (bx - ax) * a + ((dx + (cx - dx) * a) - (ax + (bx - ax) * a)) * b, ay + (by - ay) * a + ((dy + (cy - dy) * a) - (ay + (by - ay) * a)) * b)
    for i in range(nx):
        for j in range(ny):
            a0 = m + (1 - 2 * m) * (i + .5 - w / 2) / nx; a1 = m + (1 - 2 * m) * (i + .5 + w / 2) / nx; b0 = m * .7 + (1 - m) * (j + .5 - h / 2) / ny; b1 = m * .7 + (1 - m) * (j + .5 + h / 2) / ny
            q = quad(f(a0, b0), f(a1, b0), f(a1, b1), f(a0, b1))
            if r.random() < share: L += q
            else: D += q
    s.path(D, dim); s.path(L, lit)
def stata(x, y):
    with s.at(x, y):
        a = [(20, -352), (112, -372), (128, 0), (8, 0)]; lean(a, '#d9653f', '#8f3247'); panes(a, 4, 9, seed=3)
        s.poly([(20, -352), (112, -372), (104, -384), (30, -368)], '#f0a06a')
        b = [(232, -318), (322, -290), (344, 0), (240, 0)]; lean(b, '#cf5a3c', '#8a2d45'); panes(b, 4, 8, seed=8)
        s.poly([(232, -318), (322, -290), (318, -304), (240, -330)], '#f0a06a')
        # shiny metal wave between the towers
        s.path('M112 0C104 -110 120 -230 104 -300C140 -352 176 -338 190 -296C206 -330 236 -318 246 -282C236 -190 262 -90 256 0Z', s.grad('#fdf7ff', '#c9bdf2', '#8f86d8', angle=20))
        s.path('M190 -296C206 -330 236 -318 246 -282C236 -190 262 -90 256 0H196C204 -100 184 -210 190 -296Z', '#8f7fd0', opacity=.75)
        s.path('M107 -250Q150 -276 189 -246M112 -196Q152 -216 191 -192M112 -140Q152 -156 194 -136M111 -84Q152 -96 197 -80M147 -334Q138 -170 150 0', stroke='#a394e0', sw=3)
        s.path('M190 -240Q220 -262 241 -236M192 -180Q222 -196 243 -174M196 -120Q226 -132 249 -112', stroke='#6a5bb8', sw=3)
        # yellow box, white drum, blue mirror
        q = [(150, -214), (226, -236), (240, -132), (166, -112)]; lean(q, '#ffc531', '#e08a1e', .66); panes(q, 2, 2, .5, .5, .14, '#fff3c4', '#8a3a2a', 2, .5)
        s.path('M-14 0V-150Q22 -186 62 -164V0Z', '#fff1e2'); s.path('M34 -172Q50 -172 62 -164V0H34Z', '#d9a0b4'); s.path(box(-4, -124, 10, 26) + box(14, -124, 10, 26) + box(-4, -80, 10, 26) + box(14, -80, 10, 26), '#6d1c4c')
        q = [(270, -170), (372, -196), (372, 0), (280, 0)]; lean(q, '#4fd3dc', '#2492b4', .6); panes(q, 3, 4, .74, .72, .06, '#b6f4ee', '#2fa8c6', 5, .4)

# ------------------------------------------------------------------ autumn trees
FALL = {RED: ('#a11a4c', '#ff8088'), ORANGE: ('#d1433f', '#ffb170'), AMBER: ('#ee7b2b', '#ffe07a'), LEAF: ('#147a80', '#86e0b0')}
def dab(x, y, l, a):
    """one small leaf-shaped dab"""
    c, q = math.cos(a) * l, math.sin(a) * l; m, n = -q * .42, c * .42
    return f'M{f1(x-c)} {f1(y-q)}Q{f1(x+m)} {f1(y+n)} {f1(x+c)} {f1(y+q)}Q{f1(x-m)} {f1(y-n)} {f1(x-c)} {f1(y-q)}Z'
def tree(x, y, h, col, seed=0):
    r = random.Random(f'{x:.0f}{y:.0f}{seed}'); dk, lt = FALL[col]
    s.path(f'M{f1(x-h*.045)} {f1(y)}Q{f1(x-h*.015)} {f1(y-h*.2)} {f1(x-h*.02)} {f1(y-h*.5)}H{f1(x+h*.02)}Q{f1(x+h*.015)} {f1(y-h*.2)} {f1(x+h*.05)} {f1(y)}Z', '#4c1238')
    B = [(0, -.62, .27), (-.21, -.5, .185), (.21, -.49, .19), (-.12, -.78, .18), (.13, -.77, .175), (.02, -.42, .17)]
    B = [(a + r.uniform(-.025, .025), b + r.uniform(-.02, .02), c * r.uniform(.94, 1.06)) for a, b, c in B]
    s.path(''.join(ball(x + a * h, y + b * h, c * h) for a, b, c in B), dk)
    s.path(''.join(ball(x + (a - .03) * h, y + (b - .035) * h, c * h * .86) for a, b, c in B), col)
    up = lo = ''; l = max(3.4, h * .034)
    for a, b, c in B:
        for _ in range(3): up += dab(x + (a - .04 + r.uniform(-.62, .15) * c) * h, y + (b - .05 + r.uniform(-.62, .12) * c) * h, l * r.uniform(.8, 1.25), r.uniform(-1.1, .2))
        for _ in range(2): lo += dab(x + (a - .02 + r.uniform(.0, .62) * c) * h, y + (b - .02 + r.uniform(.05, .62) * c) * h, l * r.uniform(.8, 1.2), r.uniform(-1.1, .2))
    s.path(lo, dk); s.path(up, lt)

# ------------------------------------------------------------------ the Great Dome and Killian Court
CX, GY = 850, 1602
def great_dome(k=1.12):
    with s.at(CX, GY, k):
        # back wings
        for q in (-1, 1):
            x0 = 186 if q > 0 else -244
            s.rect(x0, -222, 58, 222, CREAM if q < 0 else mix(CREAM, CREAM_S, .45)); s.rect(x0 - 3, -228, 64, 9, CREAM_L)
            s.path(box(x0 + 12, -180, 14, 60) + box(x0 + 34, -180, 14, 60) + box(x0 + 12, -100, 14, 70) + box(x0 + 34, -100, 14, 70), GOLD)
        # block under the dome, with cut corners
        s.poly([(-150, -262), (-150, -312), (-116, -322), (116, -322), (150, -312), (150, -262)], CREAM); s.poly([(112, -262), (112, -322), (150, -312), (150, -262)], CREAM_S); s.poly([(-150, -262), (-150, -312), (-116, -322), (-116, -262)], CREAM_L)
        s.poly([(-156, -310), (-118, -321), (118, -321), (156, -310), (156, -319), (119, -331), (-119, -331), (-156, -319)], CREAM_L); s.poly([(119, -331), (156, -319), (156, -310), (118, -321)], CREAM_S)
        # stepped rings
        for j, w in enumerate((138, 128, 118, 109)):
            y = -331 - j * 12; s.rect(-w, y - 12, 2 * w, 12.6, CREAM); s.rect(w * .45, y - 12, w * .55, 12.6, CREAM_S); s.rect(-w, y - 12, 2 * w, 3.4, CREAM_L)
        # dome
        DOME = 'M-102 -379C-98 -432 -56 -466 0 -466C56 -466 98 -432 102 -379Z'; cp = s.clip(f'<path d="{DOME}"/>')
        s.path(DOME, s.grad('#fffaf0', '#ffe3bd', angle=35)); s.raw(f'<g clip-path="{cp}">')
        s.path('M20 -470C46 -446 56 -416 52 -376H110V-470Z', CREAM_S); s.path('M66 -470C78 -430 84 -404 84 -376H110V-470Z', '#dc9488'); s.raw('</g>')
        s.path('M-84 -392C-78 -424 -52 -446 -24 -452', stroke='#ffffff', sw=6); s.rect(-20, -472, 40, 8, CREAM_L); s.rect(8, -472, 12, 8, CREAM_S)
        # attic, a plain frieze
        s.rect(-190, -262, 380, 44, CREAM); s.rect(120, -262, 70, 44, mix(CREAM, CREAM_S, .55)); s.rect(-172, -251, 344, 21, mix(CREAM, CREAM_S, .5)); s.rect(-172, -251, 344, 4, CREAM_S); s.rect(-197, -270, 394, 10, CREAM_L); s.rect(-197, -261, 394, 3.4, CREAM_S)
        # recess, tall lit windows, ten columns
        s.rect(-186, -194, 372, 170, s.grad('#5c1048', '#8f2352'))
        win = ''.join(box(-156.6 + i * 39.1 - 8.5, -178, 17, 40) + box(-156.6 + i * 39.1 - 8.5, -126, 17, 98 if 3 <= i <= 5 else 76) for i in range(9))
        s.path(win, GOLD); s.path(''.join(f'M{f1(-156.6+i*39.1)} -178v40M{f1(-156.6+i*39.1)} -126v76M{f1(-165+i*39.1)} -90h17' for i in range(9)), stroke='#c9671f', sw=2.2, cap='butt')
        for i in range(10):
            x = -176 + i * 39.1
            s.path(f'M{f1(x-8.5)} -30L{f1(x-7.2)} -184H{f1(x+7.2)}L{f1(x+8.5)} -30Z', CREAM_L); s.path(f'M{f1(x+2)} -30L{f1(x+1.8)} -184H{f1(x+7.2)}L{f1(x+8.5)} -30Z', CREAM_S)
            s.path(box(x - 12, -36, 24, 8) + box(x - 12, -196, 24, 6) + box(x - 9, -191, 18, 8), CREAM_L); s.path(ball(x - 9.5, -185, 5.2), CREAM_L); s.path(ball(x + 9.5, -185, 5.2), CREAM_S); s.circle(x - 9.5, -185, 1.8, '#c98a86'); s.circle(x + 9.5, -185, 1.8, '#b0647c')
        for i in (3, 4, 5): x = -156.6 + i * 39.1; s.rect(x - 9.5, -84, 19, 56, '#b8502f'); s.path(box(x - 7, -80, 6, 26) + box(x + 1, -80, 6, 26), '#ffdf8a'); s.path(box(x - 7, -50, 6, 18) + box(x + 1, -50, 6, 18), '#8f3247')
        s.rect(-194, -222, 388, 30, CREAM); s.rect(110, -222, 84, 30, mix(CREAM, CREAM_S, .6)); s.rect(-194, -196, 388, 4, CREAM_S); s.rect(-202, -228, 404, 9, CREAM_L); s.rect(-202, -220, 404, 3, CREAM_S)
        # steps
        for j, w in enumerate((198, 206, 214, 222)): s.rect(-w, -28 + j * 7, 2 * w, 7.4, CREAM_L); s.rect(-w, -24.4 + j * 7, 2 * w, 3.6, CREAM_S)

def wall(near, far, bays, base, lit=GOLD, seed=1):
    """long side of the court, running away from us: near and far = (x, top, bottom)"""
    (xn, tn, bn), (xf, tf, bf) = near, far; hn, hf = bn - tn, bf - tf
    def at(t):
        h = 1 / (1 / hn + (1 / hf - 1 / hn) * t); g = (hn - h) / (hn - hf); return xn + (xf - xn) * g, tn + (tf - tn) * g, h
    def q(t0, t1, a, b):
        x0, y0, h0 = at(t0); x1, y1, h1 = at(t1); return quad((x0, y0 + h0 * a), (x1, y1 + h1 * a), (x1, y1 + h1 * b), (x0, y0 + h0 * b))
    s.path(q(0, 1, 0, 1), base); s.path(q(0, 1, 0, .035), lighten(base, .5)); s.path(q(0, 1, .15, .175), darken(base, .16)); s.path(q(0, 1, .93, 1), darken(base, .14))
    L = D = P = ''
    for i in range(bays):
        a, b = (i + .26) / bays, (i + .74) / bays; w = q(a, b, .24, .52) + q(a, b, .58, .88); P += q((i - .07) / bays if i else 0, (i + .07) / bays, .175, .93)
        if (i * 5 + seed) % 7 != 3: L += w
        else: D += w
        D += q(a, b, .06, .12)
    s.path(P, lighten(base, .35)); s.path(D, WINE); s.path(L, lit)
def front(x0, x1, top, bot, col):
    """river front of a side block"""
    w = x1 - x0; h = bot - top; s.rect(x0, top, w, h, col); s.rect(x0 - 5, top - 7, w + 10, 11, CREAM_L); s.rect(x0, top + h * .15, w, 7, CREAM_L); s.rect(x0, top + h * .15 + 7, w, 3, CREAM_S); s.rect(x0 - 3, bot - h * .07, w + 6, h * .07, CREAM_L); n = 4; u_ = w / n
    s.path(''.join(box(x0 + (i + .27) * u_, top + h * .06, u_ * .46, h * .06) for i in range(n)), WINE)
    s.path(''.join(box(x0 + (i + .24) * u_, top + h * .23, u_ * .52, h * .29) + box(x0 + (i + .24) * u_, top + h * .58, u_ * .52, h * .31) for i in range(n)), GOLD)
    s.path(''.join(f'M{f1(x0+(i+.5)*u_)} {f1(top+h*.23)}v{f1(h*.29)}M{f1(x0+(i+.5)*u_)} {f1(top+h*.58)}v{f1(h*.31)}M{f1(x0+(i+.24)*u_)} {f1(top+h*.37)}h{f1(u_*.52)}' for i in range(n)), stroke='#c9671f', sw=2.4, cap='butt')
    for i in range(n + 1): X = x0 + i * u_; X = min(max(X, x0 + 5), x1 - 5); s.rect(X - 5, top + h * .2, 10, h * .72, CREAM_L); s.rect(X + 1, top + h * .2, 4, h * .72, CREAM_S)

# ------------------------------------------------------------------ draw the far bank
green_building(1296, 1640, 640)
stata(1376, 1640)
great_dome()
s.poly([(586, 1601), (1114, 1601), (1236, 1648), (464, 1648)], '#3fb98a'); s.poly([(690, 1601), (1010, 1601), (1062, 1648), (638, 1648)], '#7fe0a0')
wall((480, 1312, 1640), (582, 1352, 1604), 5, mix(CREAM, CREAM_S, .75), seed=2)
wall((1220, 1312, 1640), (1118, 1352, 1604), 5, CREAM, seed=5)
front(356, 480, 1312, 1640, CREAM); front(1220, 1364, 1312, 1640, mix(CREAM, CREAM_S, .3))
for x, y, h, c in ((588, 1606, 84, AMBER), (1112, 1606, 84, ORANGE), (562, 1614, 108, ORANGE), (1138, 1614, 108, AMBER), (530, 1626, 134, RED), (1170, 1626, 134, RED)): tree(x, y, h, c)
for x, y, h, c in ((22, 1640, 210, ORANGE), (120, 1646, 180, AMBER), (212, 1642, 196, RED), (300, 1648, 160, ORANGE), (1236, 1648, 120, ORANGE), (1330, 1648, 132, AMBER), (1398, 1650, 104, LEAF), (1470, 1648, 126, RED), (1560, 1650, 110, AMBER), (1660, 1650, 130, ORANGE)): tree(x, y, h, c)
for x, y, h, c, k in ((716, 1628, 21, '#7c1656', 0), (729, 1629, 19, '#5b7bff', 1), (806, 1618, 16, '#e8324f', 2), (905, 1624, 19, '#7c1656', 3), (917, 1625, 20, '#ff7a35', 4), (1004, 1632, 22, '#2b57b8', 0), (1052, 1634, 21, '#e8324f', 1)):
    s.path(f'M{f1(x-h*.09)} {f1(y-h*.3)}V{y}M{f1(x+h*.09)} {f1(y-h*.3)}V{y}', stroke=PLUM, sw=2.6); s.path(f'M{f1(x-h*.19)} {f1(y-h*.24)}L{f1(x-h*.16)} {f1(y-h*.62)}Q{x} {f1(y-h*.84)} {f1(x+h*.16)} {f1(y-h*.62)}L{f1(x+h*.19)} {f1(y-h*.24)}Z', c); s.circle(x, y - h * .87, h * .15, SKIN[k])
s.rect(-2, 1640, 1704, 18, '#e79a93'); s.rect(-2, 1640, 1704, 5, '#ffd0ae'); s.rect(-2, 1652, 1704, 8, '#a83c6c')

# ------------------------------------------------------------------ the Charles River: paper waves
WY = 1658
s.rect(-2, WY, 1704, 546, s.grad('#62ead2', '#2fc3c6', '#1f8fc4', '#2c5bb8', '#2b3a9c'))
def wave(y, col, amp, lam, ph, crest, dash):
    n = int(1900 / lam) + 2; x0 = -lam * ph - 40; d = f'M{f1(x0)} {y}q{f1(lam/4)} {f1(-amp*2)} {f1(lam/2)} 0' + f't{f1(lam/2)} 0' * (2 * n)
    s.path(d + 'V2204H-90Z', col); s.path(d, stroke=crest, sw=max(3, amp * .5), dash=dash)
def ripples(rows, col, op=1, seed=1):
    """flat light on the water: rows of (y, centre, half width)"""
    r = random.Random(seed); d = ''
    for y, c, w in rows:
        x = c - w * r.uniform(.8, 1.05)
        while x < c + w * .9:
            l = r.uniform(.28, .75) * w + 8; l = min(l, c + w * 1.05 - x)
            if l > 7: d += f'M{f1(x)} {f1(y)}h{f1(l)}'
            x += l + r.uniform(8, 20) + w * .06
    s.path(d, stroke=col, sw=6, opacity=op)
wave(1700, '#43cfca', 3, 110, .2, '#b8fff0', '46 30 14 60'); wave(1752, '#2cb3c6', 4.5, 150, .6, '#9df5ea', '60 44 22 80')
wave(1818, '#2193c2', 6.5, 200, .1, '#7fe6ea', '80 60 26 110'); wave(1896, '#2676bd', 9, 260, .5, '#6cd0f0', '100 80 34 150')
wave(1984, '#2c58b0', 12, 340, .15, '#69b4f5', '130 100 40 190')

# light of the Great Dome on the water, upside down
def dome_w(h): return 232 if h < 60 else 214 if h < 300 else 168 if h < 372 else 140 if h < 425 else max(0, 112 * math.sqrt(max(0, 1 - ((h - 425) / 105) ** 2)))
rows = [(y, 850, dome_w((y - WY) * 1.9)) for y in range(WY + 10, WY + 285, 13)]
ripples([q for i, q in enumerate(rows) if i % 3 == 0], '#ffe9b0', .95, 2); ripples([q for i, q in enumerate(rows) if i % 3 == 1], '#ffcb45', .9, 5); ripples([q for i, q in enumerate(rows) if i % 3 == 2], '#ff9e5c', .85, 7)
ripples([(WY + 9 + 14 * i, 1290 + 6 * (i % 3), 62 - i * 3) for i in range(7)], '#ffd9b8', .7, 4)
for x, c in ((530, RED), (1150, RED), (1100, AMBER), (600, AMBER)): ripples([(WY + 9 + 13 * i, x, 38 - 6 * i) for i in range(4)], lighten(c, .15), .75, x)

# ------------------------------------------------------------------ Longfellow Bridge, a real perspective: eye 1 unit above the water, deck at .85
XV, YH = 850, 1592
def pt(X, Y, S): return XV + X * S, YH + (1 - Y) * S          # S = pixels per unit at that distance
ZN, ZF, XN, XF, SP = 1 / 215, 1 / 66, 4.01, 5.91, 7; DK, WD = .85, 1.55
def along(t): return 1 / (ZN + (ZF - ZN) * t), XN + (XF - XN) * t  # t = 0 near end (right edge) .. 1 far bank
def bp(t, Y, dX=0): S, X = along(t); return pt(X + dX, Y, S)
def bridge():
    st, stl, std = '#f3c1a8', '#ffe6cf', '#b0607e'
    T = [i / 56 for i in range(-4, 57)]
    s.path(quad(*[bp(t, DK) for t in T], *[bp(t, -.02) for t in reversed(T)]), s.grad('#3a1560', '#143d7c', '#1a6a9e'))      # shade under the bridge
    for i in range(SP, 0, -1):                                                                                                 # end walls of the piers, seen through the next arch
        S = along(i / SP)[0]; x0, y0 = bp(i / SP, .84); x1, y1 = bp(i / SP, 0, WD); s.rect(x0, y0, x1 - x0, y1 - y0, mix('#6b2f72', '#8d4478', i / SP)); s.rect(x0, y1 - S * .05, x1 - x0, S * .05, '#4a1f63')
    s.path(quad(*[bp(t, DK) for t in T], *[bp(t, DK, WD) for t in reversed(T)]), '#8d6f9c')                                     # roadway
    # red train
    def tb(t, Y, dX): return bp(t, DK + Y, dX)
    for a, b in ((.30, .47), (.49, .74)):
        s.path(quad(tb(a, .34, .62), tb(b, .34, .62), tb(b, .34, 1.0), tb(a, .34, 1.0)), '#ff8c8c'); s.path(quad(tb(a, 0, .62), tb(b, 0, .62), tb(b, .34, .62), tb(a, .34, .62)), '#e8324f'); s.path(quad(tb(a, 0, .62), tb(a, 0, 1.0), tb(a, .34, 1.0), tb(a, .34, .62)), '#b31f45')
        s.path(quad(tb(a, .14, .7), tb(a, .14, .92), tb(a, .28, .92), tb(a, .28, .7)), '#ffe6a0'); m = 5
        s.path(''.join(quad(tb(a + (b - a) * (j + .2) / m, .15, .62), tb(a + (b - a) * (j + .8) / m, .15, .62), tb(a + (b - a) * (j + .8) / m, .27, .62), tb(a + (b - a) * (j + .2) / m, .27, .62)) for j in range(m)), '#ffe6a0')
    # spandrel wall with low arches
    for i in range(SP, -1, -1):
        a, b = (i - 1) / SP, i / SP; n = 14; arch = [(a + (b - a) * j / n, .20 + .50 * math.sqrt(max(0, 1 - (2 * j / n - 1) ** 2))) for j in range(n + 1)]
        s.path(quad(bp(a, DK), *[bp(t, y) for t, y in arch], bp(b, DK)), st); s.path('M' + 'L'.join(f'{f1(p)} {f1(q)}' for p, q in (bp(t, y) for t, y in arch)), stroke=std, sw=max(2.5, along((a + b) / 2)[0] * .035))
    s.path(quad(bp(-.07, DK + .03), bp(1, DK + .03), bp(1, DK - .06), bp(-.07, DK - .06)), stl); s.path(quad(bp(-.07, DK - .06), bp(1, DK - .06), bp(1, DK - .09), bp(-.07, DK - .09)), std)
    # piers and salt-and-pepper towers, far to near
    def tower(t, dX):
        S, X = along(t); x, y = pt(X + dX, DK + .02, S); w = .30 * S; h = .60 * S
        s.path(quad((x - w * .60, y + S * .07), (x - w * .52, y - h * .12), (x + w * .52, y - h * .12), (x + w * .60, y + S * .07)), stl)
        s.rect(x - w / 2, y - h, w, h, st); s.rect(x + w * .12, y - h, w * .38, h, std); s.rect(x - w / 2, y - h, w * .16, h, stl)
        s.path(f'M{f1(x-w*.16)} {f1(y-h*.28)}v{f1(-h*.34)}a{f1(w*.12)} {f1(w*.14)} 0 0 1 {f1(w*.24)} 0v{f1(h*.34)}Z', '#ffd25a')
        s.rect(x - w * .62, y - h - S * .035, w * 1.24, S * .06, stl); s.path(f'M{f1(x-w*.52)} {f1(y-h-S*.03)}C{f1(x-w*.52)} {f1(y-h-S*.22)} {f1(x-w*.2)} {f1(y-h-S*.30)} {f1(x)} {f1(y-h-S*.33)}C{f1(x+w*.2)} {f1(y-h-S*.30)} {f1(x+w*.52)} {f1(y-h-S*.22)} {f1(x+w*.52)} {f1(y-h-S*.03)}Z', '#2fb8a6')
        s.path(f'M{f1(x)} {f1(y-h-S*.33)}C{f1(x+w*.2)} {f1(y-h-S*.30)} {f1(x+w*.52)} {f1(y-h-S*.22)} {f1(x+w*.52)} {f1(y-h-S*.03)}H{f1(x+w*.14)}C{f1(x+w*.2)} {f1(y-h-S*.16)} {f1(x+w*.12)} {f1(y-h-S*.27)} {f1(x)} {f1(y-h-S*.33)}Z', '#1b7f86'); s.circle(x, y - h - S * .35, S * .028, stl)
    tower(2 / SP, WD)
    for i in range(SP - 1, -1, -1):
        t = i / SP; big = i in (1, 2); e = .021 if big else .013; o = -.16 if big else -.07
        s.path(quad(bp(t - e, .60 if not big else DK, o), bp(t + e, .60 if not big else DK, o), bp(t + e, -.01, o), bp(t - e, -.01, o)), stl); s.path(quad(bp(t - e, .60 if not big else DK, o), bp(t - e, .60 if not big else DK, .1), bp(t - e, -.01, .1), bp(t - e, -.01, o)), std)
        if big: tower(t, .02)
bridge()
for i, w in ((1, 74), (2, 52), (3, 30)): X, Y = bp(i / SP, 0, -.16); s.path(f'M{f1(X-w*.5)} {f1(Y+7)}h{f1(w*1.25)}M{f1(X-w*.2)} {f1(Y+17)}h{f1(w*.8)}', stroke='#b8fff0', sw=max(3, w * .08), opacity=.8)

# ------------------------------------------------------------------ the student fleet
def sloop(x, y, k, sail, hull, lean=0, flip=False, who=0):
    with s.at(x, y, k, lean, flip):
        s.path('M-44 12h74M-26 24h60M-10 36h34', stroke='#ffffff', sw=6, opacity=.55)
        s.line(8, -10, 8, -158, '#fff3dc', 5); s.path('M2 -152C-16 -112 -48 -70 -58 -28Q-28 -20 2 -24Z', sail); s.path('M2 -152C-8 -110 -8 -70 -22 -23Q-8 -22 2 -24Z', darken(sail, .16)); s.path('M14 -136Q40 -80 54 -22L14 -28Z', lighten(sail, .35))
        s.path('M-38 -8Q-36 -24 -26 -24T-14 -8Z', (GOLD, '#ff6a5a', '#38d6c4', '#5b7bff')[who]); s.circle(-26, -31, 8.5, SKIN[(1, 0, 4, 3)[who]]); s.path('M-35 -32a9 9 0 0 1 18 -1Q-24 -40 -35 -32Z', ('#6b3324', PLUM, '#c9571f', PLUM)[who], ('#6b3324', PLUM, '#c9571f', PLUM)[who], 2)
        s.path('M-54 -12Q0 -4 64 -18Q54 4 38 8H-40Q-52 4 -54 -12Z', hull); s.path('M-52 -4Q0 4 58 -6Q50 6 38 8H-40Q-49 5 -52 -4Z', darken(hull, .25)); s.path('M-55 -13Q0 -5 65 -19', stroke='#fff3dc', sw=5)
sloop(702, 1712, .55, '#fff1e2', '#ffb02e', 3, True, 1); sloop(1092, 1712, .56, '#ffffff', '#5b7bff', -4, False, 2); sloop(1206, 1752, .78, '#ffffff', '#ff6a5a', -5, False, 3); sloop(984, 1800, 1.0, '#ffd4e6', '#ff6a5a', 4, True, 0)

# ------------------------------------------------------------------ Chip sails a dinghy, one hand on the tiller, one on the rope
BLUE = '#5b7bff'
VEST = ('#c9f04d', '#7fbf3a', '#f4ffc8')          # padding, shade, light
def life_vest(x, y, size, rot=0):
    """padded vest over Chip's board; the six memory blocks sit on it like pockets. Also the knitted rim and bobble of the hat."""
    k = size / 200; v, vd, vl = VEST
    SH = 'M-59 -72C-90 -76 -108 -64 -108 -36V-6Q-95 16 -108 44V70Q-107 109 -68 109H1V76H-46Q-59 75 -59 60Z'
    with s.at(x, y, k, rot):
        s.path(''.join(f'M{q} -101V-85' for q in range(-78, 79, 13)), stroke='#2fb3a8', sw=4)
        yarn = [(math.cos(a) * 15, -166 + math.sin(a) * 15) for a in [math.pi * i / 5 for i in range(10)]]                     # woolly bobble
        s.path(''.join(ball(a, b, 9) for a, b in yarn), '#d13a78'); s.path(ball(-3, -169, 17) + ''.join(ball(a - 2, b - 2.5, 7.4) for a, b in yarn if a < 12), '#ff6a9c'); s.path('M-14 -174l5 -6M-4 -181l6 -3M-15 -163l6 -5M-4 -170l6 -5M4 -160l6 -5', stroke='#ffc0d8', sw=3.4)
        for f in (False, True):
            with s.at(0, 0, 1, 0, f):
                c, d = (v, mix(v, vd, .6)) if not f else (mix(v, vd, .35), vd)
                s.path(SH, c); s.path('M-108 62V70Q-107 109 -68 109H1V97H-62Q-98 94 -108 62Z', d)
                if not f: s.path('M-99 -34Q-97 -60 -74 -63', stroke=vl, sw=7)
                s.rect(-103, 62, 38, 8, '#eef2ff' if not f else '#c9cdee', r=2)
        s.line(0, 77, 0, 107, vd, 4); s.path('M-105 84Q0 98 105 84', stroke='#2b2a7a', sw=9, cap='butt')
        s.rect(-19, 82, 38, 20, '#2b2a7a', r=6); s.rect(-13, 86, 26, 12, '#5ff0d0', r=4); s.path('M-5 86v12M5 86v12', stroke='#2b2a7a', sw=3, cap='butt')
        for sx in (-1, 1):
            for j in range(3):
                X, Y = (-88 if sx < 0 else 62), -56 + j * 39; s.rect(X - 2.5, Y - 2.5, 31, 37, mix(vd, PLUM, .35 if sx < 0 else .5), r=8); s.rect(X, Y, 26, 32, '#2b2150', r=6); s.rect(X + 4, Y + 5, 18, 5, '#8d80d4', r=2.5); s.rect(X + 4, Y + 14, 18, 4, '#51458c', r=2)
def rope(p0, p1, p2, w=8):
    """rope along a quadratic curve, with slanted strands"""
    d = f'M{p0[0]} {p0[1]}Q{p1[0]} {p1[1]} {p2[0]} {p2[1]}'; s.path(d, stroke='#7a2450', sw=w + 5); s.path(d, stroke='#fff1d2', sw=w); f = ''; n = int(math.dist(p0, p2) / 9)
    for i in range(1, n):
        q = i / n; X, Y = ((1 - q) ** 2 * p0[j] + 2 * q * (1 - q) * p1[j] + q * q * p2[j] for j in (0, 1)); dx, dy = (2 * (1 - q) * (p1[j] - p0[j]) + 2 * q * (p2[j] - p1[j]) for j in (0, 1)); m = math.hypot(dx, dy); dx, dy = dx / m, dy / m
        f += f'M{f1(X-dy*w*.42-dx*3)} {f1(Y+dx*w*.42-dy*3)}L{f1(X+dy*w*.42+dx*3)} {f1(Y-dx*w*.42+dy*3)}'
    s.path(f, stroke='#d08a62', sw=2.4)
def dinghy(X, Y, rot):
    with s.at(X, Y, 1, rot):
        # rudder on the transom
        s.path('M-380 -126H-406L-418 46H-360Z', '#ffcf87'); s.path('M-388 -126H-380L-360 46H-382Z', '#d98a5a'); s.path(box(-411, -84, 34, 9) + box(-415, -26, 44, 9), PLUM)
        # inside of the boat, far side first
        s.path('M-370 -112C-200 -112 120 -122 398 -154L398 -140C160 -60 -160 -50 -372 -90Z', '#7a2450'); s.path('M-364 -101C-200 -100 60 -108 176 -117', stroke='#b56a55', sw=6); s.path('M-370 -112C-200 -112 120 -122 398 -154', stroke='#ffd79a', sw=11)
        s.path('M176 -128C260 -134 340 -145 398 -154L398 -140C330 -110 250 -92 190 -82Z', '#ffcf87'); s.path('M190 -82C250 -92 330 -110 398 -140L396 -146C330 -122 260 -106 186 -98Z', '#dd9a62')
        # sail
        SAIL = 'M146 -918C38 -770 -226 -520 -352 -208Q-110 -178 146 -202Z'; cp = s.clip(f'<path d="{SAIL}"/>')
        s.raw(f'<g clip-path="{cp}">'); s.rect(-360, -930, 520, 760, '#ffeb95')
        for y0, c in ((-742, '#ffd84f'), (-600, '#ffc233'), (-456, '#ffa628'), (-318, '#ff8b2c')): s.poly([(-380, y0 - 46), (170, y0 + 40), (170, -150), (-380, -150)], c)
        s.path('M150 -925C112 -660 118 -420 70 -170H170V-925Z', '#c93a3a', opacity=.2); s.path('M150 -925C136 -660 142 -420 118 -170H170V-925Z', '#c93a3a', opacity=.2)
        for y0 in (-742, -600, -456, -318): s.line(-380, y0 - 46, 170, y0 + 40, '#fff6d0', 4, opacity=.75)
        for a, b in (((30, -790), (98, -779)), ((-106, -646), (-18, -632))): s.line(*a, *b, '#d9642c', 7)
        s.path('M146 -918C38 -770 -226 -520 -352 -208', stroke='#fff8dc', sw=17); s.raw('</g>')
        # boom, mast
        s.path('M146 -205L-372 -213', stroke='#b8664c', sw=17); s.path('M146 -208L-372 -216', stroke='#ffdba2', sw=10); s.circle(-372, -214, 10, '#e8324f')
        s.path('M139 -118L144 -936H157L163 -118Z', '#fff1d8'); s.path('M152 -118L151 -936H157L163 -118Z', '#d79d92'); s.rect(136, -944, 28, 11, '#e8324f', r=5); s.rect(136, -216, 30, 16, PLUM, r=5)
        # rope from the boom to a block on the floor
        cx, cy, z = -134, -266, 270; HL, HR = (-316, -182), (72, -338)
        s.circle(112, -196, 9, PLUM); rope((114, -194), (92, -146), (62, -102), 7); s.circle(62, -100, 14, PLUM); s.circle(62, -100, 5, GOLD)
        # tiller, from the rudder to the hand
        s.path('M-394 -124L-284 -205', stroke='#7a2450', sw=20); s.path('M-396 -127L-286 -208', stroke='#ffc77a', sw=11)
        # arms go behind the vest
        s.arm(cx - 122, cy + 26, -366, -276, *HL, z, BLUE); s.arm(cx + 122, cy + 26, 66, -230, *HR, z, BLUE)
        keep = s.c.d; s.c.d = '#2fd0bd'; s.chip(cx, cy, z, pose='stand', mood='joy', color=BLUE, shoes='#ffb02e', hat='beanie', shadow=False, arms=False, look=(5, -4), rotate=-3); s.c.d = keep
        life_vest(cx, cy, z, -3)
        rope((62, -100), (90, -214), HR)
        s.glove(*HL, z); s.glove(*HR, z)
        # near side of the hull
        s.path('M-374 -96C-200 -62 120 -66 400 -148C394 -92 366 -14 306 40C200 66 -160 66 -352 38Z', s.grad('#ff5b67', '#d42a55', '#8f1a4c'))
        s.path('M-366 -40C-190 -8 140 -12 382 -76L370 -48C140 14 -190 18 -362 -12Z', '#fff1dc'); s.path('M-363 -20C-190 8 140 4 374 -58L370 -48C140 14 -190 18 -362 -12Z', '#e8b9b0')
        s.path('M-374 -92C-200 -58 120 -62 400 -144', stroke='#a8325a', sw=17); s.path('M-374 -98C-200 -64 120 -68 400 -150', stroke='#ffd79a', sw=12)
        s.path('M250 -80Q310 -94 356 -112', stroke='#ff9aa0', sw=7)
dinghy(462, 1984, -6)

# ------------------------------------------------------------------ near water, wake and spray
WAVE = [(-30, 2050), (60, 2034), (170, 2044), (300, 2062), (430, 2054), (560, 2040), (680, 2022), (790, 2020), (900, 2040), (1010, 2036), (1160, 2050), (1330, 2034), (1520, 2048), (1730, 2034)]
s.path(sm(WAVE) + 'V2210H-30Z', '#2a47a3')
def ribbon(p, th, col):
    """a foam line that thins out towards its end"""
    n = len(p) - 1; low = [(x, y + th * (1 - (i / n) ** 1.6)) for i, (x, y) in enumerate(p)]
    s.path(sm(p) + 'L' + sm(low[::-1])[1:] + 'Z', col)
ribbon([(x, y - 7) for x, y in WAVE[:11]], 19, '#e6fdff'); ribbon([(-30, 2080), (90, 2068), (240, 2092), (420, 2094), (600, 2076), (740, 2060), (900, 2072)], 9, '#6fb9ee')
def curl(x, y, k, flip=False, col='#ffffff', sh='#a9e2f5'):
    with s.at(x, y, k, 0, flip): s.path('M-40 6C-10 -6 6 -66 72 -78C104 -82 124 -62 120 -42C116 -26 94 -24 90 -40C70 -40 66 -14 96 4C80 14 -10 18 -40 6Z', col); s.path('M-14 5C16 -4 30 -44 66 -56C50 -34 56 -10 96 4C80 12 20 14 -14 5Z', sh)
curl(790, 1996, .9); curl(738, 2036, 1.25); curl(680, 2050, .8); curl(868, 2040, .72)
s.path(''.join(f'M{x} {y}C{x+z*.9} {y+z*1.3} {x+z*.6} {y+z*2.1} {x} {y+z*2.1}C{x-z*.6} {y+z*2.1} {x-z*.9} {y+z*1.3} {x} {y}Z' for x, y, z in ((914, 1956, 7), (934, 1984, 6), (900, 1926, 5.5), (930, 1922, 4.5))), '#ffffff')

# ------------------------------------------------------------------ swimming geese
def swimmer(x, y, k):
    with s.at(x, y, k):
        s.path('M-96 12h230M-60 28h150', stroke='#9fe6f2', sw=9); s.path('M118 -40L176 -58L150 -22Z', '#2b1238'); s.path('M-84 4C-108 -40 -70 -66 -20 -66C50 -68 110 -50 156 -44C140 -10 110 6 70 8H-60Z', '#a8785a'); s.path('M-84 4C-100 -30 -84 -56 -56 -62C-56 -30 -20 -6 70 8H-60Z', '#f3dcc0')
        s.path('M-30 -52C10 -72 70 -56 140 -42C110 -20 60 -12 20 -18C-14 -22 -40 -34 -30 -52Z', '#7c4f45'); s.path('M0 -34Q40 -24 90 -36', stroke='#d9ab86', sw=6)
        s.path('M-86 -36C-102 -76 -84 -104 -98 -146L-62 -158C-50 -116 -58 -90 -34 -64C-52 -44 -70 -34 -86 -36Z', '#2b1238'); s.ellipse(-86, -160, 28, 21, '#2b1238'); s.path('M-108 -170L-146 -158Q-144 -150 -132 -150L-104 -150Z', '#4a2a55'); s.path('M-78 -140C-94 -144 -94 -164 -78 -174C-62 -166 -60 -148 -66 -138Z', '#ffffff'); s.circle(-95, -166, 5.5, '#ffffff'); s.circle(-96, -166, 3, NIGHT)
swimmer(1424, 1868, .5); swimmer(1586, 1912, .62)

# ------------------------------------------------------------------ the Boston bank
BANK = [(-30, 2134), (150, 2140), (340, 2152), (560, 2148), (760, 2128), (930, 2094), (1090, 2052), (1260, 2022), (1440, 2010), (1730, 1998)]
def bank_y(x):
    for (a, b), (c, d) in zip(BANK, BANK[1:]):
        if a <= x <= c: q = (x - a) / (c - a); q = q * q * (3 - 2 * q); return b + (d - b) * q
    return BANK[-1][1]
s.path(sm([(x, y + 9) for x, y in BANK]) + 'V2210H-30Z', '#1b3a86', opacity=.55)
def blades(n, y0, y1, h0, h1, cols, seed, x0=-10, x1=1710, w=4.5):
    """grass, bent by the wind to the right; y0, y1 = distance below the edge of the bank"""
    r = random.Random(seed); D = ['' for _ in cols]
    for i in range(n):
        x = x0 + (x1 - x0) * (i + r.random()) / n; y = bank_y(min(1700, max(0, x))) + r.uniform(y0, y1); h = r.uniform(h0, h1); l = h * r.uniform(.12, .62); k = r.randrange(len(cols))
        D[k] += f'M{f1(x-w)} {f1(y)}Q{f1(x+l*.15)} {f1(y-h*.7)} {f1(x+l)} {f1(y-h)}Q{f1(x+l*.45+w)} {f1(y-h*.45)} {f1(x+w)} {f1(y)}Z'
    for c, d in zip(cols, D): s.path(d, c)
blades(190, 6, 14, 20, 50, ['#8fe08a', '#c9f08c', '#57c07a', '#2f9c6b'], 3)
s.path(sm(BANK) + 'V2210H-30Z', s.grad('#6bd07c', '#2a9a6c', '#125a55'))

# maple leaves: a symbol for the blade, one for its veins
LP = [(0, -1), (.17, -.65), (.34, -.74), (.26, -.31), (.52, -.55), (.59, -.40), (.90, -.44), (.79, -.20), (.93, -.06), (.47, .22), (.51, .38), (.07, .31)]
MAPLE = symbol(f'<path d="{quad(*[(x*24, y*24) for x, y in LP], *[(-x*24, y*24) for x, y in LP[:0:-1]])}" stroke-width="2.4" stroke-linejoin="round"/><path d="M-1.6 5L-.4 21H2.4L1.6 5Z"/>')
VEINS = symbol('<path d="M0 7V-17M0 5L15 -7M0 5L-15 -7" stroke-width="1.7" stroke-linecap="round" fill="none"/>')
def leaf(x, y, k, rot, col, squash=1, shadow=True):
    """squash flattens a leaf that lies on the ground"""
    m = f'scale(1 {squash}) rotate({f1(rot)}) scale({k:.3g})'
    if shadow: s.raw(f'<use href="#{MAPLE}" transform="translate({f1(x+3)} {f1(y+6)}) {m}" fill="#0d3f4c" stroke="#0d3f4c" opacity=".6"/>')
    s.raw(f'<use href="#{MAPLE}" transform="translate({f1(x)} {f1(y)}) {m}" fill="{col}" stroke="{col}"/><use href="#{VEINS}" transform="translate({f1(x)} {f1(y)}) {m}" stroke="{FALL[col][1]}"/>')
def tuft(x, y, h, c, n=6):
    """a fan of blades from one root"""
    d = ''
    for i in range(n):
        q = (i / (n - 1) - .42) * 1.5; X, Y = x + q * h * .8, y - h * (1 - abs(q) * .42); a, b = x - 5 + i * 1.4, x - .5 + i * 1.4; yb = y + 4 - abs(i - (n - 1) / 2) * 1.9
        d += f'M{f1(a)} {f1(yb)}Q{f1(a+q*h*.12)} {f1(y-h*.55)} {f1(X)} {f1(Y)}Q{f1(b+q*h*.3)} {f1(y-h*.4)} {f1(b)} {f1(yb)}Q{f1((a+b)/2)} {f1(yb+3)} {f1(a)} {f1(yb)}Z'
    s.path(d, c)
r = random.Random(21)
for x, y, h, c in ((1100, 2142, 34, '#7fdc8a'), (1190, 2186, 38, '#3fb07a'), (1336, 2064, 26, '#a6ea8c'), (1376, 2198, 36, '#3fb07a'), (1452, 2100, 30, '#7fdc8a'), (1600, 2168, 40, '#5cc77f'), (1668, 2072, 28, '#a6ea8c'), (1290, 2146, 32, '#5cc77f'), (1520, 2196, 36, '#3fb07a'), (1040, 2098, 28, '#a6ea8c'), (1676, 2196, 38, '#3fb07a')): tuft(x, y, h, c)
for x, y, k, q, c in ((1142, 2166, 1.35, -35, RED), (1240, 2186, 1.2, 60, AMBER), (1424, 2168, 1.3, 150, ORANGE), (1636, 2118, 1.15, 30, RED), (1660, 2178, 1.4, -70, AMBER), (1334, 2174, 1.1, 100, RED), (1546, 2184, 1.25, 10, RED), (806, 2172, 1.2, 40, RED), (900, 2186, 1.0, -60, AMBER)): leaf(x, y, k, q, c, .72)

# ------------------------------------------------------------------ Canada geese
def goose(x, y, k, graze=False, flip=False, up=0):
    b, bd, br, blk = '#a8785a', '#7c4f45', '#f3dcc0', '#2b1238'
    with s.at(x, y, k, 0, flip):
        s.ellipse(10, 2, 118, 13, NIGHT, opacity=.25)
        for lx, o in ((-6, 0), (34, 3)):
            s.path(f'M{lx+6} -62L{lx} -4', stroke=blk, sw=10); s.path(f'M{lx-4} {-12+o}L{lx-31} {2+o}Q{lx-24} {3+o} {lx-23} {10+o}Q{lx-14} {6+o} {lx-5} {12+o}Q{lx-1} {5+o} {lx+8} {3+o}L{lx+5} {-12+o}Z', blk)
        s.path('M112 -122L186 -132L150 -104Z', blk); s.path('M62 -56C104 -66 136 -88 162 -118L118 -120Z', '#ffffff')
        s.path('M-72 -152C-112 -138 -112 -92 -82 -66C-54 -42 10 -40 52 -52C92 -64 118 -90 140 -118C110 -140 60 -168 10 -172C-24 -174 -50 -166 -72 -152Z', b)
        s.path('M-72 -152C-112 -138 -112 -92 -82 -66C-54 -42 10 -40 52 -52C20 -62 -30 -70 -52 -98C-64 -116 -66 -136 -58 -160Z', br)
        s.path('M-40 -150C-8 -176 50 -166 88 -142C116 -126 146 -118 178 -120C146 -96 104 -80 60 -78C4 -76 -52 -104 -40 -150Z', bd); s.path('M-30 -142C0 -160 44 -152 80 -132C62 -108 20 -100 -8 -112C-24 -120 -32 -130 -30 -142Z', b)
        s.path('M-14 -118Q14 -104 50 -112M18 -98Q56 -92 92 -106M52 -86Q92 -88 130 -106', stroke='#d9ab86', sw=5)
        if graze:
            s.path('M-46 -164C-96 -178 -146 -150 -160 -96C-168 -66 -176 -50 -178 -34L-146 -22C-136 -46 -134 -74 -118 -96C-106 -112 -96 -108 -84 -98C-58 -100 -34 -128 -46 -166Z', blk)
            with s.at(-166, -26, 1, -52): s.ellipse(0, 0, 28, 21, blk); s.path('M-22 -10L-58 2Q-56 10 -46 10L-18 9Z', '#4a2a55'); s.path('M6 19C-8 14 -8 -6 8 -14C22 -6 24 12 18 20Z', '#ffffff'); s.circle(-9, -6, 5.5, '#ffffff'); s.circle(-10, -5.5, 3.2, NIGHT)
        else:
            s.path('M-94 -128C-108 -164 -86 -196 -104 -250L-66 -262C-52 -222 -58 -186 -34 -160C-52 -136 -72 -126 -94 -128Z', blk)
            with s.at(-90, -262, 1, up): s.ellipse(0, 0, 29, 22, blk); s.path('M-22 -11L-62 1Q-60 10 -48 10L-18 10Z', '#4a2a55'); s.path('M8 21C-8 16 -8 -5 8 -14C24 -6 26 12 20 22Z', '#ffffff'); s.circle(-9, -6, 6, '#ffffff'); s.circle(-10.5, -6.5, 3.5, NIGHT)
goose(1244, 2098, 1.04, up=14); goose(1522, 2132, .93, graze=True)

# ------------------------------------------------------------------ wild asters, goldenrod and cattails in front
AST = symbol('<path d="' + ''.join(f'M0 0C{f1(math.cos(a-.24)*13)} {f1(math.sin(a-.24)*13)} {f1(math.cos(a-.16)*21)} {f1(math.sin(a-.16)*21)} {f1(math.cos(a)*22)} {f1(math.sin(a)*22)}C{f1(math.cos(a+.16)*21)} {f1(math.sin(a+.16)*21)} {f1(math.cos(a+.24)*13)} {f1(math.sin(a+.24)*13)} 0 0Z' for a in [2 * math.pi * i / 13 for i in range(13)]) + '"/>')
def aster(x, y, k, col, foot):
    s.path(f'M{f1(foot)} 2206Q{f1(foot+(x-foot)*.3)} {f1(y+60*k)} {f1(x)} {f1(y)}', stroke='#1d7a5e', sw=5.5 * k)
    use(AST, x, y, k, r.uniform(0, 28), col, kx=k); s.circle(x, y, 7.4 * k, GOLD); s.circle(x + 1.6 * k, y + 1.8 * k, 4.4 * k, '#f08a2c')
def goldenrod(x, y, h, lean):
    """a feathery plume: short arching sprays along a bent stem"""
    f = lambda a: (x + lean * a ** 1.8, y - h * a); s.path(f'M{x} {y}Q{f1(x+lean*.1)} {f1(y-h*.6)} {f1(x+lean)} {f1(y-h)}', stroke='#1d7a5e', sw=5); lo = hi = st = ''
    for j in range(9):
        a = .50 + .058 * j; bx, by = f(a); L = h * (.30 - .026 * j); sd = 1 if j % 2 else -1; st += f'M{f1(bx)} {f1(by)}Q{f1(bx+sd*L*.55)} {f1(by-L*.55)} {f1(bx+sd*L)} {f1(by-L*.1)}'
        for i in range(7):
            q = i / 6; X, Y, z = bx + sd * L * q, by - L * (.95 * q - .85 * q * q), h * .036 * (1 - .55 * q); lo += ball(X + 1.5, Y + 3, z); hi += ball(X, Y, z)
    for i in range(4): X, Y = f(1 + .022 * i); hi += ball(X + i * 1.5, Y, h * .03 * (1 - .16 * i))
    s.path(st, stroke='#ee8a1c', sw=h * .04); s.path(lo, '#ee8a1c'); s.path(hi, '#ffd23f')
def cattail(x, y, h, lean, z=1):
    s.path(f'M{x} {y}Q{f1(x+lean*.2)} {f1(y-h*.6)} {f1(x+lean)} {f1(y-h)}', stroke='#2f9c6b', sw=6 * z)
    with s.at(x + lean * .93, y - h * .93, z, math.degrees(math.atan2(lean * .9, h * .9))): s.rect(-9, -10, 18, 62, '#8a4632', r=9); s.rect(1, -10, 8, 62, '#5f2a35', r=4); s.path('M0 -10V-34', stroke='#e9b56a', sw=5); s.path('M-4 0V34', stroke='#b56a4a', sw=3.5)
def reed(x, y, h, lean, col, w=9): s.path(f'M{f1(x-w)} {y}Q{f1(x+lean*.1)} {f1(y-h*.7)} {f1(x+lean)} {f1(y-h)}Q{f1(x+lean*.42+w)} {f1(y-h*.5)} {f1(x+w)} {y}Z', col)
for a in ((968, 2206, 160, -58, '#1d7a5e'), (1002, 2206, 226, -36, '#2f9c6b'), (1028, 2206, 236, 74, '#5cc777'), (1060, 2206, 160, 84, '#1d7a5e'), (942, 2206, 128, -46, '#5cc777')): reed(*a)
cattail(1016, 2206, 268, 16); cattail(1042, 2206, 214, 52, .9); cattail(990, 2206, 200, -22, .85)
for a in ((14, 2206, 130, -30, '#1d7a5e'), (60, 2206, 116, 52, '#2f9c6b'), (150, 2206, 92, 48, '#1d7a5e'), (250, 2206, 86, 40, '#2f9c6b'), (352, 2206, 80, 46, '#1d7a5e'), (520, 2206, 78, 40, '#2f9c6b'), (640, 2206, 70, 40, '#1d7a5e')): reed(*a, 7)
goldenrod(44, 2206, 150, 34); goldenrod(462, 2206, 128, 36); goldenrod(618, 2206, 112, 30); goldenrod(856, 2206, 124, 28)
PURP, PINK = '#a98bff', '#ff8fc4'
for x, y, k, c, f in ((112, 2116, 1.1, PURP, 130), (176, 2150, 1.35, PINK, 170), (238, 2122, .95, PURP, 226), (296, 2166, 1.3, PURP, 290), (364, 2146, .95, PINK, 356), (404, 2182, 1.15, '#ffffff', 400), (540, 2172, 1.2, PURP, 536), (690, 2164, 1.1, PINK, 690), (742, 2190, .95, PURP, 742), (20, 2164, 1.2, PINK, 24), (72, 2186, 1.05, '#ffffff', 70), (478, 2190, .9, PINK, 478), (596, 2188, .95, '#ffffff', 596), (648, 2146, .85, PURP, 652), (206, 2188, .9, '#ffffff', 206)): aster(x, y, k, c, f)

# ------------------------------------------------------------------ leaves on the wind, all below the skyline
for x, y, k, q, c in ((902, 1884, .9, 24, RED), (1066, 1884, .8, -40, AMBER), (1088, 1948, 1.0, 70, ORANGE), (1330, 1858, .78, 15, RED), (1392, 1932, .95, -35, AMBER), (1262, 1884, .7, 50, ORANGE), (1662, 1836, .7, -15, RED)): leaf(x, y, k, q, c, 1, False)

s.save('/home/user/sky-book/art/open-mit.svg')
