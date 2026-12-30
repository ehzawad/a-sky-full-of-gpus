import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('clemson')
s = Scene('open-clemson', u.palette, w=1700, h=2200, title=' '.join(u.name.split()) + ' under its GPU sky',
          desc='A spring evening in the South Carolina foothills: bells ring out across the stars from the red brick clock tower of Old Main, the Blue Ridge Mountains fade into pink haze behind Lake Hartwell, and on the wide lawn of Bowman Field Chip throws a flying disc to a leaping brown spaniel among pink and orange azaleas.')
R = random.Random(24)
TX, TY, K = 905, 900, .60                         # tip of the clock tower, scale of the hall
# the far ridge line, with Table Rock left of the middle; stars stay above it, the tower and the trees
RIDGE = [(-20, 1152), (40, 1139), (96, 1133), (150, 1117), (196, 1112), (240, 1121), (300, 1141), (352, 1147), (392, 1144), (414, 1122), (430, 1101), (470, 1094), (520, 1090), (562, 1093), (592, 1106), (622, 1126), (668, 1139), (730, 1143), (800, 1131), (858, 1118), (930, 1121), (996, 1107), (1050, 1098), (1104, 1104), (1170, 1124), (1238, 1133), (1300, 1121), (1352, 1100), (1396, 1086), (1436, 1083), (1486, 1096), (1550, 1118), (1620, 1127), (1720, 1110)]
def ridge_y(x):
    for (a, b), (c, d) in zip(RIDGE, RIDGE[1:]):
        if a <= x <= c: return min(b, d) if abs(d - b) < 12 else b + (d - b) * (x - a) / (c - a)
    return 1100
def skyline(x):
    y = min(1052, ridge_y(x) - 8); d = x - TX              # no stars in the bright haze just above the ridges
    for lo, hi, top in ((-14, 14, 898), (-24, 26, 928), (-52, 58, 966), (-72, 78, 1030), (-88, 92, 1062)):
        if lo <= d <= hi: return min(y, top)
    return y
SKY = [(x, round(skyline(x), 1)) for x in range(0, 1701, 5)]
edge = [(0, 0, 1700, 16), (0, 0, 16, 1400), (1684, 0, 16, 1400), (50, 24, text_w(str(u.rank), 330, 900) + 78, 410)]      # no star cut by the page edge or inside the big numeral
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=['#170a3e', '#5f2ba6', '#5f2ba6'], avoid=edge)

# ---------------------------------------------------------------- small drawing helpers
def n1(v, nd=1):
    q = f'{v:.{nd}f}'
    if '.' in q: q = q.rstrip('0').rstrip('.')
    return '0' if q in ('-0', '') else q
def rel(S, nd=1):
    """Path data from absolute segments [('M',x,y),('C',...),('Q',...),('L',x,y),'Z'], written relative and rounded so the file stays small."""
    X = Y = 0; o = ''
    for g in S:
        if g == 'Z': o += 'z'; continue
        V = [round(v, nd) for v in g[1:]]
        W = V if g[0] == 'M' else [v - (Y if i % 2 else X) for i, v in enumerate(V)]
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
def pl(P, close=True, nd=1): return rel([('M', *P[0])] + [('L', *p) for p in P[1:]] + (['Z'] if close else []), nd)
def along(P, n=8):
    """Sampled smooth points through P."""
    out = []; g = lambda j: P[max(0, min(len(P) - 1, j))]
    for i in range(len(P) - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        for q in range(n):
            t = q / n; f = lambda w: .5 * (2 * b[w] + (c[w] - a[w]) * t + (2 * a[w] - 5 * b[w] + 4 * c[w] - e[w]) * t * t + (3 * b[w] - a[w] - 3 * c[w] + e[w]) * t ** 3)
            out.append((f(0), f(1)))
    return out + [tuple(P[-1][:2])]
def limb(P, W, n=6, nd=1, tip=False):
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
    s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>'); return f'url(#{i})'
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

# ---------------------------------------------------------------- Old Main (Tillman Hall) with its clock tower, and the gabled porch of Memorial Hall, seen from Bowman Field
# measured from photographs: units of about 1/64 of the tower height; two sets of walls, one lit by the evening glow (L), one turned away from it (F)
BL, BLl, BLd = '#ff8f52', '#ffb478', '#ee6a38'            # brick in the light
BF, BFl, BFd, BFx = '#cf4742', '#e4664f', '#a83046', '#7d2145'      # brick in the shade
WL, WF, WFd, WFx = '#fff6e6', '#dfdcfb', '#b3b2ea', '#8584cf'      # white trim: in the light, in the shade
SL, SF, SFd, SFx = '#7f8fdc', '#454aa3', '#353884', '#282a68'       # slate roofs
TL, TF, TFd = '#c3def0', '#7fa9d6', '#5c82bd'             # metal roof of the tower
CR, CRd = '#ffe2b4', '#e2b1a0'                               # sandstone
GO, GOl, TE, TEl, DK = '#ffcf5c', '#fff0a8', '#2fb3ac', '#9be8df', '#2a2560'      # glass: lamp light, sea green blinds, dark

def hall(x, y, k):
    """x, y = tip of the tower."""
    aL = lambda Y: .36 * (1300 - Y) / 980
    aF = lambda Y: .072 * (1300 - Y) / 980
    r = random.Random(7)
    def L(c, *P): return [(X, Y + aL(Y) * (c - X)) for X, Y in P]              # points on a lit wall whose near corner is at c
    def F(c, *P): return [(X, Y + aF(Y) * (X - c)) for X, Y in P]              # points on a shaded wall
    def q(W, c, x0, x1, y0, y1, col): s.path(pl(W(c, (x0, y0), (x1, y0), (x1, y1), (x0, y1))), col)      # a rectangle on a wall
    def arch(W, c, cx, y0, y1, w, col, sq=1):
        """Round-headed opening: springing line y0, foot y1, half width w."""
        A = [(cx + w * math.cos(t), y0 - w * sq * math.sin(t)) for t in [math.pi * i / 18 for i in range(19)]]
        s.path(pl(W(c, *([(cx + w, y1)] + A + [(cx - w, y1)]))), col)
    def ring(W, c, cx, y0, w, sw, col, sq=1):
        A = W(c, *[(cx + w * math.cos(t), y0 - w * sq * math.sin(t)) for t in [math.pi * i / 18 for i in range(19)]]); s.path(pl(A, False), stroke=col, sw=sw, cap='butt')
    def bricks(W, c, x0, x1, y0, y1, n, col, wd=(9, 20)):
        d = ''
        for _ in range(n):
            X, Y = r.uniform(x0 + 3, x1 - 22), y0 + 8 * round(r.uniform(.6, (y1 - y0) / 8 - .6)); (a, b), (e, f) = W(c, (X, Y), (X + r.uniform(*wd) * (.6 if W is L else 1), Y)); d += f'M{n1(a)} {n1(b)}L{n1(e)} {n1(f)}'
        s.path(d, stroke=col, sw=3, cap='butt')
    def win(W, c, cx, y0, y1, w, lit, two=False, top='flat', fr=None):
        """Sash window: white frame, glass in two sashes. w = half width."""
        fr = fr or (WL if W is L else WF); g = {'g': GO, 't': TE if W is F else TEl, 'd': DK}[lit]; hi = {'g': GOl, 't': TEl, 'd': '#4a4790'}[lit]; z = 3.6 if W is L else 5
        if top == 'round': arch(W, c, cx, y0 + w, y1 + 5, w + z, fr); arch(W, c, cx, y0 + w, y1, w, g)
        else: q(W, c, cx - w - z, cx + w + z, y0 - 5, y1 + 5, fr); q(W, c, cx - w, cx + w, y0, y1, g)
        ym = y0 + (y1 - y0) * (.42 if top == 'flat' else .5)
        if top == 'round': arch(W, c, cx, y0 + w, ym - (y1 - y0) * .16, w, hi)
        else: q(W, c, cx - w, cx + w, y0, y0 + (y1 - y0) * .16, hi)
        q(W, c, cx - w, cx + w, ym - 2.4, ym + 2.4, fr)
        if two: q(W, c, cx - 2.6, cx + 2.6, y0, y1, fr)
        q(W, c, cx - w - z - 2, cx + w + z + 2, y1 + 4, y1 + 9, WFd if W is F else CR)
    with s.at(x, y, k):
        s.raw('<g transform="translate(-307 -30)">')
        # ---- far parts of the main roof
        s.path(pl([(985, 650), (1100, 660), (1192, 726), (1240, 800), (1060, 800)]), SFd)
        s.path(pl([(1160, 792), (1211, 722), (1268, 794)]), WF); s.path(pl([(1176, 792), (1211, 742), (1252, 794)]), BFd); s.path(f'M1178 794a31 31 0 0 1 62 2Z', WF); s.path('M1185 794a24 24 0 0 1 48 2Z', TE); s.path('M1209 768v28', stroke=WF, sw=5, cap='butt')
        # ---- lit east front between the tower and the corner
        s.path(pl(L(500, (300, 765), (500, 765), (500, 1250), (300, 1250))), BL)
        bricks(L, 500, 335, 500, 790, 1240, 34, BLl); bricks(L, 500, 335, 500, 790, 1240, 16, BLd)
        q(L, 500, 446, 453, 780, 1250, BLd); q(L, 500, 392, 398, 780, 1250, BLd)
        for a, b, m in ((806, 918, 'round'), (974, 1060, 'flat'), (1128, 1216, 'flat')):
            win(L, 500, 474, a, b, 8, 't' if a != 974 else 'g', top=m); win(L, 500, 424, a, b, 15, 'g' if a != 1128 else 't', two=True); win(L, 500, 376, a, b, 7, 't' if a != 806 else 'g', top=m)
        q(L, 500, 330, 500, 940, 947, CR); q(L, 500, 330, 500, 1090, 1097, CR)
        s.path(pl([(420, 742), (520, 690), (520, 800), (420, 800)]), SF)
        # its white pediment and little hipped roof
        s.path(pl([(410, 664), (512, 667), (492, 750), (446, 742)]), SF)
        s.path(pl([(410, 664), (330, 762), (380, 760)]), SL)
        s.path(pl([(410, 660), (374, 762), (452, 744)]), WL); s.path(pl([(410, 684), (388, 748), (437, 738)]), WF); s.path('M403 742a11 13 0 0 1 21 -5Z', TE)
        s.path(pl(L(500, (322, 752), (456, 752), (456, 768), (322, 768))), WL)
        # ---- main hipped roof
        s.path(pl([(565, 618), (512, 666), (452, 742), (490, 764), (520, 762)]), SL)
        s.path(pl([(565, 618), (850, 638), (945, 628), (1000, 700), (1085, 790), (490, 766)]), SF)
        s.path(''.join(f'M{n1(565-q*15)} {n1(618+q*29)}L{n1(850+q*9)} {n1(638+q*28)}' for q in range(1, 5)), stroke=SFd, sw=3)
        s.path('M565 618L850 638', stroke=SL, sw=7)
        # dormer
        s.path(pl([(618, 698), (664, 646), (690, 646), (738, 694)]), SFd); s.path(pl([(618, 698), (664, 646), (672, 690)]), SL); s.path(pl([(612, 694), (742, 691), (742, 702), (612, 705)]), WF)
        s.rect(652, 700, 76, 66, WF); s.rect(652, 700, 8, 66, WL)
        for a in (665, 694): s.rect(a, 706, 23, 54, GO); s.rect(a, 706, 23, 14, GOl); s.rect(a, 731, 23, 4, WF)
        # silver ventilator spire
        s.path(pl([(846, 700), (888, 652), (886, 636), (848, 636)]), WFd); s.rect(850, 590, 34, 52, WFd); s.rect(850, 590, 15, 52, WL); s.path(pl([(843, 592), (867, 512), (891, 592)]), WFd); s.path(pl([(843, 592), (867, 512), (867, 592)]), WL); s.path('M867 516V486', stroke=WF, sw=4)
        # ---- north front in the shade
        s.path(pl(F(500, (500, 765), (1010, 765), (1010, 1250), (500, 1250))), BF)
        s.path(pl(F(500, (500, 785), (1010, 785), (1010, 806), (500, 806))), BFd)
        bricks(F, 500, 500, 860, 800, 1240, 60, BFl); bricks(F, 500, 500, 860, 800, 1240, 34, BFd)
        q(F, 500, 500, 860, 1092, 1099, BFd); q(F, 500, 500, 860, 942, 949, BFd)
        for i, cx in enumerate((564, 649, 735)):
            for j, (a, b, m) in enumerate(((806, 916, 'round'), (972, 1056, 'flat'), (1128, 1216, 'flat'))): win(F, 500, cx, a, b, 13, 'gtg'[(i + j) % 3] if (i, j) != (2, 1) else 'd', top=m)
        # big gable with its half-moon window
        s.path(pl([(943, 624), (868, 640), (786, 774), (802, 780)]), SL)
        s.path(pl([(943, 640), (806, 782), (1080, 794)]), BF); bricks(F, 500, 860, 1010, 690, 770, 9, BFl)
        s.path(pl([(943, 622), (788, 776), (806, 780), (943, 646), (1074, 792), (1094, 790)]), WF); s.path(pl([(943, 622), (788, 776), (797, 778), (943, 634)]), WL)
        s.path('M880 786a57 57 0 0 1 114 4Z', WF); s.path('M889 786a48 48 0 0 1 96 4Z', GO); s.path('M905 752a48 48 0 0 1 64 1l-10 12h-44Z', GOl); s.path('M919 736V788M955 736V790', stroke=WF, sw=8, cap='butt')
        # cornice, corner board and downpipe
        q(F, 500, 496, 900, 757, 775, WF); q(F, 500, 498, 900, 775, 784, WFd); s.path(pl(L(500, (452, 757), (502, 757), (500, 784), (452, 784))), WL)
        q(F, 500, 500, 508, 784, 1250, WF); q(F, 500, 766, 774, 784, 1250, WF)
        # ---- clock tower
        s.path(pl(L(260, (187, 440), (260, 440), (260, 1260), (187, 1260))), BL); s.path(pl(F(260, (260, 440), (425, 440), (425, 1260), (260, 1260))), BF)
        bricks(L, 260, 187, 268, 452, 484, 5, BLl); bricks(L, 260, 187, 268, 650, 900, 16, BLl); bricks(F, 260, 262, 425, 452, 484, 9, BFl); bricks(F, 260, 262, 425, 650, 780, 16, BFl); bricks(F, 260, 262, 425, 650, 780, 8, BFd)
        # tall window group below the clock on the lit side, small one on the other
        q(L, 260, 197, 250, 658, 776, WL)
        for i in range(3):
            for a, b in ((664, 682), (690, 708), (716, 770)): q(L, 260, 201 + i * 16.4, 212.5 + i * 16.4, a, b, GO if (i + a) % 3 else TEl)
        win(F, 260, 312, 668, 704, 9, 'g')
        q(L, 260, 178, 262, 806, 818, WL); s.path(pl(L(260, (187, 788), (260, 788), (264, 806), (176, 806))), SL); q(F, 260, 258, 434, 806, 818, WF); s.path(pl(F(260, (260, 788), (425, 788), (436, 806), (258, 806))), SF)
        arch(L, 260, 224, 912, 916, 22, WL); arch(L, 260, 224, 912, 914, 18, GO); q(L, 260, 222.4, 225.6, 890, 914, WL); q(L, 260, 200, 248, 914, 921, CR)
        win(L, 260, 224, 966, 1052, 17, 't', two=True); q(L, 260, 187, 260, 1078, 1094, CR); ring(L, 260, 224, 1150, 25, 9, CR); arch(L, 260, 224, 1150, 1250, 20, '#7a2446'); arch(L, 260, 226, 1154, 1250, 13, '#ffc85a')
        q(F, 260, 260, 425, 1078, 1094, CRd); q(F, 260, 260, 425, 940, 947, BFd); bricks(F, 260, 262, 425, 830, 1240, 24, BFl); bricks(F, 260, 262, 425, 830, 1240, 14, BFd)
        for a, b, m, o in ((846, 918, 'round', 'g'), (974, 1052, 'flat', 't'), (1130, 1210, 'flat', 'g')): win(F, 260, 306, a, b, 12, o, top=m); win(F, 260, 378, a, b, 12, 'gtg'[(a // 7) % 3], top=m)
        # string courses in sandstone
        for a, b in ((488, 500), (630, 646)): q(L, 260, 184, 260, a, b, CR); q(F, 260, 260, 428, a, b, CRd); q(F, 260, 260, 428, a, a + 4, CR)
        # recessed panels and clocks
        q(L, 260, 196, 249, 508, 628, BLd); q(L, 260, 196, 249, 508, 515, '#c94a35')
        q(F, 260, 281, 401, 505, 629, BFx); q(F, 260, 281, 401, 505, 513, '#5f1840')
        s.path(''.join('M%s %sv7' % tuple(n1(v) for v in F(260, (284 + 9.6 * i, 506))[0]) for i in range(13)), stroke=BF, sw=4.6, cap='butt')
        s.ellipse(223, 577, 17.5, 39, WL); s.ellipse(223, 577, 13.5, 33, '#fff9d6'); s.path('M223 577L228.6 598M223 577L216.5 585', stroke=NIGHT, sw=4.5); s.path('M223 548v6M223 601v6M212 581h3M231 573h3', stroke=NIGHT, sw=3)
        s.circle(343, 575, 42, '#5f1840'); s.circle(340, 571, 42, WF); s.circle(340, 571, 42, 'none', stroke=WL, sw=4); s.circle(340, 571, 34, '#fff3c0')
        s.path(''.join(f'M{n1(340+(24 if i%3 else 21)*math.sin(t))} {n1(571-(24 if i%3 else 21)*math.cos(t))}L{n1(340+30*math.sin(t))} {n1(571-30*math.cos(t))}' for i, t in enumerate([math.pi * i / 6 for i in range(12)])), stroke=NIGHT, sw=4, cap='butt')
        s.path('M340 571L354 594M340 571L324 578', stroke=NIGHT, sw=5.5); s.circle(340, 571, 4.6, NIGHT)
        # white frieze with dentils
        s.path(pl([(178, 418), (260, 386), (260, 448), (187, 472)]), WL); s.path(pl([(260, 386), (434, 401), (426, 461), (260, 448)]), WF)
        s.path(pl([(174, 414), (260, 382), (438, 397), (434, 410), (260, 395), (178, 426)]), '#ffffff'); s.path(pl([(260, 382), (438, 397), (434, 410), (260, 395)]), WL)
        s.path(''.join(f'M{n1(268+i*11.2)} {n1(401.5+i*.95)}v7' for i in range(15)), stroke=WFx, sw=5.4, cap='butt'); s.path(''.join(f'M{n1(186+i*10)} {n1(423-i*3.75)}v6' for i in range(8)), stroke=WFd, sw=4.4, cap='butt')
        s.path(''.join(f'M{n1(271+i*22)} {n1(432+i*1.6)}q6 -11 11 0t11 0' for i in range(7)), stroke=WFx, sw=3.6); s.path(pl([(260, 443), (428, 456), (426, 462), (260, 449)]), WFd)
        # belfry: three round arches a side, one bell in sight
        s.path(pl([(187, 346), (260, 320), (260, 386), (187, 412)]), BL); s.path(pl([(260, 320), (425, 333), (425, 400), (260, 386)]), BF)
        for i, cx in enumerate((296, 341, 386)):
            yy = 363 + (cx - 260) * .075; s.path(f'M{cx-13.5} {n1(yy+27)}V{n1(yy)}a13.5 13.5 0 0 1 27 0v{n1(28)}Z', '#4a1238')
            s.path(f'M{cx-8} {n1(yy+19)}q3 -4 3 -11q0 -9 6 -9q6 0 6 9q0 7 3 11Z', '#ffc14d'); s.path(f'M{cx-22} {n1(yy+3)}a22 22 0 0 1 44 0', stroke=CRd, sw=5, cap='butt')
        for cx, yy in ((202, 384), (223, 377), (243, 370)): s.path(f'M{cx-6} {yy+20}V{yy}a6 11 0 0 1 12 0v16Z', '#8c2a3a'); s.path(f'M{cx-10} {yy+3}a10 17 0 0 1 20 -5', stroke=CR, sw=4, cap='butt')
        # deep white cornice under the roof
        s.path(pl([(172, 308), (254, 276), (260, 322), (187, 348)]), WL); s.path(pl([(254, 276), (440, 294), (426, 336), (260, 322)]), WF); s.path(pl([(258, 306), (431, 321), (426, 336), (260, 322)]), WFd); s.path(pl([(182, 334), (258, 306), (260, 322), (187, 348)]), WF)
        s.path(pl([(254, 276), (440, 294), (438, 300), (255, 283)]), '#ffffff')
        # flared metal roof
        s.path('M303 84C292 112 262 176 232 232C218 258 204 284 166 309L252 279C270 218 292 150 307 92Z', TL)
        s.path('M303 84L252 279L444 296C414 280 400 256 388 230C362 174 330 120 311 84Z', TF); s.path('M311 84C330 120 362 174 388 230C400 256 414 280 444 296L402 292C378 220 338 140 309 92Z', TFd)
        s.path('M304 104L280 280M307 104L311 283M309 104L343 286M310 104L374 289', stroke=TFd, sw=3); s.path('M301 108Q264 200 226 285M299 104Q254 190 200 293', stroke=TF, sw=3)
        s.path('M303 90C292 122 270 210 252 279', stroke='#eaf7ff', sw=5)
        s.path('M307 90V32', stroke=TFd, sw=6); s.circle(307, 68, 7, TF); s.circle(307, 50, 9, TFd); s.circle(304.5, 47.5, 3.2, '#9cc3e4'); s.path('M300 92h14l-3 -14h-8Z', TF)
        # ---- Memorial Hall: long dark roof, gabled porch with two arches
        s.path(pl([(1000, 772), (1500, 800), (1544, 1010), (1440, 1050), (1118, 1030), (1060, 1000), (1060, 905)]), SFd)
        s.path(''.join(f'M{n1(1066+q*18)} {n1(800+q*36)}L{n1(1506+q*7)} {n1(828+q*33)}' for q in range(6)), stroke=SFx, sw=3.4)
        s.path('M1010 773L1500 800', stroke=SF, sw=7)
        s.path(pl([(1036, 896), (1100, 896), (1100, 1034), (1036, 1034)]), SFx); s.path(pl([(1136, 922), (1122, 1012), (1052, 1024)]), SL); s.path(pl([(1062, 912), (1136, 922), (1056, 1016)]), SFx)
        s.path(pl([(912, 766), (1040, 774), (1160, 908), (980, 896)]), SF); s.path(''.join(f'M{n1(928+q*17)} {n1(796+q*32)}L{n1(1066+q*29)} {n1(805+q*32)}' for q in range(3)), stroke=SFd, sw=3); s.path('M912 768L1040 775', stroke=SL, sw=7)
        # low wall under the long eave
        q(F, 1045, 1045, 1440, 1040, 1250, BF); bricks(F, 1045, 1050, 1430, 1050, 1240, 40, BFl)
        for cx in (1098, 1176, 1254, 1332, 1402): arch(F, 1045, cx, 1108, 1216, 25, WF); arch(F, 1045, cx, 1108, 1212, 18, GO); arch(F, 1045, cx, 1108, 1126, 18, GOl); s.path(f'M{cx} {1100}V1212M{cx-18} 1150h36', stroke=WF, sw=5, cap='butt')
        q(F, 1045, 1040, 1440, 1012, 1030, WF); q(F, 1045, 1044, 1440, 1030, 1040, WFd)
        q(L, 1562, 1430, 1562, 1022, 1250, BL); q(L, 1562, 1424, 1568, 1000, 1024, WL); q(L, 1562, 1430, 1562, 978, 1002, BLd); q(L, 1562, 1424, 1568, 972, 980, CR); bricks(L, 1562, 1436, 1560, 1036, 1240, 14, BLl)
        win(L, 1562, 1496, 1070, 1150, 17, 'g', two=True, top='round')
        # porch: shaded side, then the lit gable front
        q(F, 1000, 1000, 1048, 900, 1250, BF); q(F, 1000, 1000, 1048, 938, 954, CRd); q(F, 1000, 1000, 1048, 1010, 1017, CRd); q(F, 1000, 1000, 1048, 1148, 1156, CRd); q(F, 1000, 1000, 1052, 890, 900, WF); bricks(F, 1000, 1000, 1060, 960, 1240, 10, BFl); s.rect(1041, 900, 7, 120, WF)
        s.path(pl([(912, 778), (850, 926), (853, 1262), (1000, 1246), (1000, 900), (978, 896)]), BL); bricks(L, 1000, 860, 1000, 860, 1240, 34, BLl); bricks(L, 1000, 860, 1000, 860, 1240, 12, BLd)
        s.path(pl([(912, 762), (836, 922), (842, 932), (862, 930), (912, 794), (972, 898), (986, 898)]), WL); s.path(pl([(912, 778), (862, 916), (862, 930), (912, 794), (970, 896), (978, 897)]), WFd)
        ring(L, 1000, 922, 928, 32, 6, CR); arch(L, 1000, 922, 928, 944, 24, '#ffd58e')
        q(L, 1000, 851, 1002, 938, 954, CR); q(L, 1000, 852, 1002, 1012, 1019, CR); q(L, 1000, 852, 1002, 1148, 1156, CR)
        q(L, 1000, 882, 978, 956, 1010, WL); [q(L, 1000, 887 + i * 23, 903 + i * 23, 960, 1006, GO if i != 1 else TEl) for i in range(4)]
        q(L, 1000, 874, 984, 1036, 1062, CR); q(L, 1000, 880, 978, 1041, 1057, '#f3c996')
        for cx in (893, 957):
            arch(L, 1000, cx, 1124, 1246, 23, '#7a2446'); arch(L, 1000, cx, 1124, 1246, 18, '#ffb84a'); arch(L, 1000, cx + 2, 1130, 1246, 11, '#ffe58c'); ring(L, 1000, cx, 1124, 28, 7, CR)
        s.path(pl(L(1000, (921, 1124), (929, 1124), (929, 1246), (921, 1246))), WL)
        s.raw('</g>')

# ---------------------------------------------------------------- Boykin spaniel, the state dog of South Carolina, leaping to the left
def fur(P, lobe=16, bump=.62, close=False, n=10, sweep=1):
    """Curly edge: arcs along a smooth line through P, each about one lobe long. With close=True the line runs back to its start."""
    Q = along(P + [P[0]] if close else P, n); L = [0]
    for a, b in zip(Q, Q[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    m = max(2, round(L[-1] / lobe)); pts = []; j = 0
    for i in range(m + 1):
        t = L[-1] * i / m
        while j < len(L) - 2 and L[j + 1] < t: j += 1
        f = (t - L[j]) / ((L[j + 1] - L[j]) or 1); pts.append((round(Q[j][0] + (Q[j + 1][0] - Q[j][0]) * f, 1), round(Q[j][1] + (Q[j + 1][1] - Q[j][1]) * f, 1)))
    d = f'M{n1(pts[0][0])} {n1(pts[0][1])}'
    for a, b in zip(pts, pts[1:]): r = math.hypot(b[0] - a[0], b[1] - a[1]) * bump; d += f'a{n1(r)} {n1(r)} 0 0 {sweep} {n1(b[0]-a[0])} {n1(b[1]-a[1])}'
    return d + 'z'
DG, DGl, DGh, DGd, DGx = '#9a5030', '#c47443', '#ffb267', '#713530', '#4b232f'
def dog(x, y, k, rot=0, flip=False):
    """x, y = middle of the body."""
    P = s.path
    def curls(L, col, sw=4.5):          # little c-shaped curls in the coat
        P(''.join(f'M{n1(a)} {n1(b)}q{n1(9*z)} {n1(-9*z)} {n1(17*z)} {n1(2*z)}' for a, b, z in L), stroke=col, sw=sw)
    def paw(a, b, ang, col, z=1):
        with s.at(a, b, z, ang): P('M-14 -13C2 -19 20 -14 22 0C24 13 8 17 -8 16C-24 16 -36 12 -35 1C-34 -8 -25 -8 -14 -13Z', col); P('M-25 4q-4 4 -3 7M-13 5q-3 4 -2 8', stroke=darken(col, .38), sw=3.6)
    with s.at(x, y, k, rot, flip):
        # far legs, tail
        P(limb([(92, 18), (124, 70), (172, 92), (200, 122), (212, 146)], [66, 46, 25, 21, 20], 8), DGx); paw(214, 150, -122, DGx)
        P(limb([(-96, 30), (-104, 78), (-156, 78), (-184, 92)], [54, 36, 24, 20], 8), DGx); paw(-194, 98, -22, DGx)
        P(fur([(126, -20), (142, -52), (166, -82), (196, -96), (212, -80), (204, -56), (182, -38), (150, -8)], 17, close=True), DGd); P(fur([(130, -28), (146, -56), (168, -80), (190, -88), (194, -74), (176, -56), (150, -32)], 15, close=True), DG); P('M146 -46Q160 -68 180 -78', stroke=DGl, sw=6)
        # belly fringe behind the body
        P(fur([(118, 40), (84, 66), (40, 86), (-10, 96), (-60, 96), (-104, 80), (-128, 40), (-60, 20), (60, 10)], 21, close=True), DGx); P(fur([(112, 36), (80, 56), (36, 74), (-12, 84), (-62, 84), (-104, 66), (-124, 30), (-60, 10), (60, 0)], 20, close=True), DGd)
        # body
        P(sm([(-150, -30), (-104, -62), (-40, -66), (24, -54), (84, -58), (132, -44), (158, -8), (150, 34), (112, 50), (60, 46), (0, 60), (-66, 66), (-116, 48), (-146, 10)], True), DG)
        P(sm([(-104, -60), (-40, -64), (24, -52), (84, -56), (132, -42), (150, -14), (118, -30), (78, -36), (22, -30), (-44, -42)], True), DGl)
        P(sm([(-84, -64), (-40, -65), (24, -53), (84, -57), (128, -45)]), stroke=DGh, sw=6.5)
        curls([(-52, -20, 1), (-22, -12, 1), (10, -14, 1), (-38, 6, 1), (-4, 14, 1), (30, 8, 1), (48, -8, 1), (18, 34, 1), (-22, 36, 1), (54, 26, .9)], DGl)
        # near hind leg
        P(fur([(146, 44), (196, 74), (206, 98), (174, 106), (136, 92), (108, 62)], 19, close=True), DGd)
        P(sm([(70, 10), (92, -22), (128, -28), (156, -4), (160, 30), (172, 52), (198, 72), (216, 90), (206, 104), (176, 92), (136, 74), (96, 56)], True), DG)
        P(limb([(168, 66), (192, 78), (216, 94), (238, 116), (252, 138)], [18, 30, 27, 23, 21], 8), DG); paw(254, 138, -122, DGl)
        P(sm([(84, 2), (102, -16), (128, -18), (146, 0)]), stroke=DGl, sw=7); curls([(98, 16, 1), (122, 8, 1), (112, 36, 1), (138, 32, 1)], DGl)
        # near fore leg, folded under the chest
        P(fur([(-60, 40), (-56, 82), (-76, 112), (-104, 114), (-100, 76)], 17, close=True), DGd)
        P(sm([(-122, 18), (-86, 0), (-54, 18), (-54, 56), (-72, 92), (-98, 108), (-112, 88), (-116, 54)], True), DG)
        P(limb([(-86, 92), (-120, 102), (-146, 118)], [36, 27, 23], 7), DG); paw(-156, 126, -30, DGl)
        P(sm([(-114, 22), (-86, 8), (-64, 22)]), stroke=DGl, sw=7); curls([(-98, 40, 1), (-84, 60, 1)], DGl)
        # far ear, neck and chest curls
        P(fur([(-172, -124), (-150, -150), (-118, -170), (-92, -164), (-92, -142), (-118, -122), (-150, -100)], 17, close=True), DGx)
        P(sm([(-206, -84), (-170, -112), (-126, -96), (-88, -62), (-80, -20), (-108, 20), (-148, 26), (-170, -4), (-196, -34)], True), DG)
        P(fur([(-168, -24), (-160, 14), (-136, 42), (-108, 34), (-100, 0)], 18, close=True), DGl)
        # bandana with flying ends
        P(sm([(-88, -62, 1), (-58, -88), (-26, -92, 1), (-38, -74), (-20, -58, 1), (-52, -52), (-82, -44, 1)], True), '#d9571f'); P(sm([(-88, -60, 1), (-62, -80), (-34, -86, 1), (-48, -70), (-80, -50, 1)], True), '#ff8b3d')
        P(sm([(-184, -26, 1), (-140, -34), (-96, -70, 1), (-78, -44, 1), (-100, -8), (-124, 44, 1), (-158, 16)], True), '#ff8b3d'); P(sm([(-78, -44, 1), (-100, -8), (-124, 44, 1), (-158, 16), (-184, -26, 1), (-136, -8), (-102, -28)], True), '#e2611f')
        for a, b in ((-150, -18), (-124, -32), (-104, -50), (-134, 6), (-112, -10)): s.circle(a, b, 5.4, '#fff3d6')
        P(sm([(-182, -28), (-140, -36), (-96, -72)]), stroke='#ffc98a', sw=6)
        # head
        with s.at(-222, -92, 1.16, 6):
            P(sm([(-30, 18, 1), (-52, 42), (-74, 50), (-80, 60), (-64, 70), (-38, 66), (-8, 46), (4, 24, 1)], True), DGd)
            P(sm([(-24, 12, 1), (-58, 22), (-84, 30), (-72, 52), (-44, 54), (-12, 34)], True), '#6e1c3c')
            P(sm([(-24, 38), (-48, 36), (-72, 40), (-96, 52), (-100, 68), (-84, 74), (-66, 62), (-42, 54)], True), '#ff7f9c'); P(sm([(-34, 44), (-58, 46), (-82, 58)]), stroke='#e0567e', sw=4)
            P(sm([(-46, -40), (-10, -58), (30, -48), (52, -12), (42, 28), (12, 46), (-16, 36), (-30, 20), (-52, 28), (-78, 26), (-94, 12), (-94, -10), (-74, -22), (-56, -26)], True), DG)
            P(sm([(-30, 20, 1), (-52, 28), (-78, 26), (-94, 12), (-93, -2), (-70, 4), (-44, 2), (-26, 8), (-14, 28), (-18, 36)], True), DGl)
            P(sm([(-86, -17), (-72, -22), (-56, -26), (-45, -41), (-10, -57), (26, -48)]), stroke=DGh, sw=6)
            P(sm([(-88, 6), (-104, 0), (-108, -12), (-96, -22), (-82, -18), (-78, -6)], True), DGx); P('M-101 -12q5 -5 12 -3', stroke='#c99aa4', sw=4.5)
            P('M-74 14h.1M-62 11h.1M-66 20h.1', stroke=DGx, sw=4.6); P(sm([(-30, 20), (-22, 28), (-22, 36)]), stroke=DGd, sw=4)
            s.ellipse(-31, -14, 14, 15.5, DGl); s.ellipse(-32, -13, 11.6, 13, NIGHT); P('M-41.5 -7a11 11 0 0 0 19 0a13 11 0 0 1 -19 0Z', '#ffa53a'); s.circle(-36, -18, 4.6, '#ffffff'); s.circle(-28, -9, 2, '#ffffff'); P('M-46 -33Q-34 -42 -20 -35', stroke=DGl, sw=6)
            P(fur([(0, -42), (26, -58), (58, -72), (94, -84), (124, -76), (130, -52), (112, -34), (82, -20), (52, 0), (24, 4), (4, -14)], 19, close=True), DGd)
            P(fur([(4, -40), (30, -55), (60, -68), (92, -78), (114, -70), (112, -56), (84, -46), (54, -36), (24, -24)], 17, close=True), DGl)
            P(sm([(8, -46), (32, -58), (60, -70)]), stroke=DGh, sw=6); curls([(34, -14, 1), (60, -28, 1), (88, -42, 1)], DGx); curls([(34, -40, .9), (58, -52, .9), (82, -60, .9)], DGd)

# ---------------------------------------------------------------- Chip, just after letting go of the disc
CO, PU, PUl, PUd = '#ff8a2e', '#7a3ff0', '#a77bff', '#4f1fb0'          # orange body, purple gear
def sneaker(x, y, k, ang=0, flip=False):
    """x, y = ankle; toe to the right."""
    with s.at(x, y, k, ang, flip):
        s.path('M-29 26V-12Q-29 -24 -17 -24H9Q19 -24 19 -13C21 2 34 5 46 11C56 16 58 22 57 30H-29Z', PU); s.path('M-29 26V6C-10 18 30 16 57 26V32H-29Z', PUd)
        s.path('M34 5C46 9 58 15 57 28H36C40 18 39 11 34 5Z', '#ffffff'); s.path('M-29 -8H18', stroke=PUl, sw=5); s.path('M20 -2L6 5M27 4L13 12', stroke='#ffffff', sw=5)
        s.rect(-34, 25, 94, 13, '#ffffff', r=6.5); s.rect(-34, 32, 94, 6, '#cfc4f2', r=3); s.path('M-24 29H48', stroke=CO, sw=3.4)
        s.rect(-24, -39, 38, 18, '#ffffff', r=6); s.path('M-24 -30H14', stroke=CO, sw=5, cap='butt')
def chip_throw(cx, cy, size, rot=7):
    k = size / 200; a = math.radians(rot); w = lambda u, v: (cx + k * (u * math.cos(a) - v * math.sin(a)), cy + k * (u * math.sin(a) + v * math.cos(a)))
    limbc = darken(CO, .12); gy = cy + .86 * size
    s.path(f'M{n1(cx-size*.86)} {n1(gy+6)}Q{n1(cx-size*.1)} {n1(gy-22)} {n1(cx+size*.86)} {n1(gy+4)}Q{n1(cx+size*.1)} {n1(gy+34)} {n1(cx-size*.86)} {n1(gy+6)}Z', '#0c5a5a', opacity=.42)
    # legs: the back foot pushes off its toes, the front one takes the weight
    h1, h2 = w(-42, 76), w(44, 76); b1, b2 = (cx - .66 * size, gy - .235 * size), (cx + .47 * size, gy - .125 * size)
    s.path(f'M{n1(h1[0])} {n1(h1[1])}Q{n1(cx-.36*size)} {n1(cy+.50*size)} {n1(b1[0]+.10*size)} {n1(b1[1]-.13*size)}', stroke=darken(CO, .24), sw=18 * k); sneaker(b1[0], b1[1], k * .84, 38)
    s.path(f'M{n1(h2[0])} {n1(h2[1])}Q{n1(cx+.50*size)} {n1(cy+.46*size)} {n1(b2[0])} {n1(b2[1]-8)}', stroke=limbc, sw=18 * k); sneaker(b2[0], b2[1], k * .84)
    # arms behind the body
    L, Rr = (cx - .84 * size, cy - .30 * size), (cx + 1.06 * size, cy - .13 * size)
    for (p, m, q) in ((w(-94, 20), (cx - .86 * size, cy + .16 * size), L), (w(94, 18), (cx + .78 * size, cy + .20 * size), Rr)):
        s.arm(*p, *m, *q, size, color=CO)
        t = .80; X = lambda i, t=t: (1 - t) ** 2 * p[i] + 2 * t * (1 - t) * m[i] + t * t * q[i]; dx, dy = 2 * (1 - t) * (m[0] - p[0]) + 2 * t * (q[0] - m[0]), 2 * (1 - t) * (m[1] - p[1]) + 2 * t * (q[1] - m[1]); g = math.degrees(math.atan2(dy, dx))
        with s.at(X(0), X(1), k, g): s.rect(-10, -12, 21, 24, PU, r=5); s.rect(-3, -12, 7, 24, '#ffffff')
    # hands: the throwing hand open, fingers after the disc
    s.glove(*L, size)
    with s.at(*L, k, 8): s.path('M-6.500 -12.500V-3M.3 -13.500V-3M7 -12V-3', stroke='#cbbdf0', sw=2.8)      # a closed hand: three folds between the fingers
    with s.at(*Rr, k, -14):
        for g in (-34, -8, 18): s.path(f'M0 0L{n1(27*math.cos(math.radians(g)))} {n1(27*math.sin(math.radians(g)))}', stroke='#ffffff', sw=12)
        s.path('M-4 -4L-2 -24', stroke='#ffffff', sw=11)
    s.glove(*Rr, size)
    n0 = len(s.out); s.chip(cx, cy, size, pose='stand', mood='joy', color=CO, rotate=rot, shadow=False, arms=False, look=(6, -3))
    assert 'a24 22' in s.out[n0 + 2] and 'a24 22' in s.out[n0 + 5]; del s.out[n0 + 1:n0 + 7]      # the kit's standing legs go: this Chip lunges
    # sun visor, open at the top so that the gold pins stand up like hair
    with s.at(cx, cy, k, rot):
        s.path('M-101 -62C-101 -78 -97 -90 -88 -99C-40 -112 40 -112 88 -99C97 -90 101 -78 101 -64C50 -84 -50 -84 -101 -62Z', '#ffffff'); s.path('M58 -106C70 -104 80 -102 88 -99C97 -90 101 -78 101 -64C86 -70 72 -74 56 -77Z', '#d6caf6')
        s.path('M-100 -72C-50 -93 50 -93 100 -74', stroke=CO, sw=6, cap='butt')
        s.path('M-72 -77C-30 -95 52 -98 101 -84C126 -77 143 -67 149 -53C150 -46 144 -45 137 -48C98 -63 20 -77 -64 -63C-78 -61 -84 -72 -72 -77Z', PU); s.path('M-76 -66C-10 -88 90 -82 149 -51C149 -45 143 -45 137 -48C98 -63 20 -77 -64 -63C-70 -62 -74 -63 -76 -66Z', PUd); s.path('M-44 -80C0 -92 54 -93 94 -82', stroke=PUl, sw=7)
def disc(x, y, z, rot=-12):
    """Flying disc, z = width."""
    with s.at(x, y, z / 200, rot):
        s.path('M-100 -6C-100 -34 -56 -47 0 -47S100 -34 100 -6C100 24 56 37 0 37S-100 24 -100 -6Z', '#c9b8fb'); s.path('M-96 12C-74 30 -34 35 0 35S74 30 96 12', stroke='#9b7cf0', sw=7)
        s.ellipse(0, -11, 100, 36, '#ffffff'); s.ellipse(0, -11, 86, 30, PU); s.path('M-86 -11a86 30 0 0 1 172 0a86 25 0 0 0 -172 0Z', PUd)
        s.path('M-70 -9a70 22 0 0 0 140 0M-56 -9a56 17 0 0 0 112 0', stroke=PUl, sw=4); s.ellipse(0, -10, 34, 11, CO); s.path('M-22 -13Q-8 -20 10 -18', stroke='#ffd0a0', sw=4.5)

# ---------------------------------------------------------------- plants and small animals of the Clemson spring
def leafp(L, w, bend=0):
    """Leaf outline from (0,0) up to (bend,-L)."""
    return rel([('M', 0, 0), ('C', -w * .75, -L * .22, -w * .62 + bend * .5, -L * .68, bend, -L), ('C', w * .62 + bend * .5, -L * .68, w * .75, -L * .22, 0, 0), 'Z'])
def leafsym(name, L, w, col, bend=0):
    with symbol(name):
        s.path(leafp(L, w, bend), col); s.path(rel([('M', 0, 0), ('C', w * .3, -L * .3, w * .24 + bend * .4, -L * .66, bend, -L), ('C', w * .62 + bend * .5, -L * .68, w * .75, -L * .22, 0, 0), 'Z']), darken(col, .24)); s.path(f'M0 -4Q{n1(bend*.2+w*.1)} {n1(-L*.5)} {n1(bend*.86)} {n1(-L*.86)}', stroke=lighten(col, .38), sw=max(2.4, w * .1))
def azalea(name, c):
    """Two reusable blossoms, open and from the side. c = deep, base, light, edge, throat."""
    dp, bs, lt, ed, th = c
    pet = lambda z, col: rel([('M', 0, 4), ('C', -15 * z, -8 * z, -27 * z, -26 * z, -24 * z, -40 * z), ('C', -21 * z, -50 * z, -10 * z, -50 * z, -5 * z, -56 * z), ('C', 0, -60 * z, 6 * z, -56 * z, 9 * z, -51 * z), ('C', 20 * z, -50 * z, 27 * z, -40 * z, 24 * z, -28 * z), ('C', 21 * z, -14 * z, 11 * z, -6 * z, 0, 4), 'Z'])
    with symbol(name):
        for a in (180 - 38, 180 + 38, -72, 72, 0):
            with s.at(0, 0, 1, a):
                s.path(pet(1.05, 0), ed); s.path(pet(.93, 0), bs if a else lt); s.path('M2 0C8 -14 18 -20 20 -36C14 -46 6 -30 4 -16Z', dp, opacity=.55); s.path('M0 -6Q-3 -26 0 -44', stroke=ed, sw=3)
        s.path('M0 6C-8 0 -12 -12 -14 -24C-10 -34 -4 -40 0 -42C4 -40 10 -34 14 -24C12 -12 8 0 0 6Z', th); s.path('M-8 -26h.1M-1 -33h.1M7 -27h.1M-4 -20h.1M4 -19h.1M0 -26h.1', stroke=dp, sw=4.6); s.circle(0, 0, 7, dp)
        s.path('M0 0Q-15 12 -31 8M0 0Q-9 20 -22 29M0 0Q2 22 -2 40M0 0Q14 19 22 26M0 0Q18 10 33 5', stroke=ed, sw=3.4); s.path('M-32 8h.1M-23 30h.1M-2 41h.1M23 27h.1M34 5h.1', stroke='#6b1d4a', sw=6.6)
    with symbol(name + '-side'):
        s.path('M0 34C-5 22 -9 6 -14 -4L14 -4C9 6 5 22 0 34Z', dp)
        for a, q in ((-62, bs), (62, bs), (-30, lt), (30, bs), (0, lt)):
            with s.at(0, 4, 1, a): s.path(pet(.86, 0), ed); s.path(pet(.74, 0), q); s.path('M0 -6Q-2 -20 0 -34', stroke=ed, sw=2.6)
        s.path('M-14 -2C-6 -12 6 -12 14 -2C8 6 4 14 0 26C-4 14 -8 6 -14 -2Z', bs); s.path('M4 -8C10 -6 13 -4 14 -2C8 6 4 14 0 26C2 12 5 2 4 -8Z', dp)
        s.path('M0 -8Q-14 -44 -30 -62M0 -8Q-3 -50 -6 -76M0 -8Q12 -46 24 -66', stroke=ed, sw=3.2); s.path('M-31 -63h.1M-6 -78h.1M25 -67h.1', stroke='#6b1d4a', sw=7.4)
def pansy(name, up, side, low, face, line):
    """Pansy with a velvet face."""
    with symbol(name):
        s.path('M-4 -8C-46 -14 -52 -56 -24 -62C-4 -65 6 -44 0 -12Z', darken(up, .16)); s.path('M4 -8C46 -14 52 -56 24 -62C4 -65 -6 -44 0 -12Z', up); s.path('M22 -56C36 -52 42 -36 34 -22', stroke=lighten(up, .35), sw=3.4)
        s.path('M0 -4C-18 -28 -52 -28 -56 -4C-58 16 -28 26 0 4Z', side); s.path('M0 -4C18 -28 52 -28 56 -4C58 16 28 26 0 4Z', side); s.path('M-50 -10C-46 -20 -36 -22 -26 -20', stroke=lighten(side, .5), sw=3.4)
        s.path('M0 -4C-20 6 -40 26 -30 44C-20 56 20 56 30 44C40 26 20 6 0 -4Z', low); s.path('M24 46C38 28 22 8 0 -4C10 14 20 30 8 52C16 52 22 49 24 46Z', darken(low, .14))
        s.path('M0 -2C-8 -18 -28 -18 -34 -6C-28 6 -12 6 -4 2C-16 12 -22 26 -14 32C-6 30 6 30 14 32C22 26 16 12 4 2C12 6 28 6 34 -6C28 -18 8 -18 0 -2Z', face)
        s.path('M-34 -6L-44 -8M-32 2L-42 8M34 -6L44 -8M32 2L42 8M-10 31L-14 42M0 31V44M10 31L14 42', stroke=face, sw=3.6)
        s.path('M-9 -3Q0 -12 9 -3Q6 9 0 12Q-6 9 -9 -3Z', '#ffd93b'); s.path('M-9 -3Q-3 -7 0 -1Q3 -7 9 -3', stroke='#ffffff', sw=3.6)

def swallowtail(x, y, k, rot=0):
    """Eastern tiger swallowtail, the state butterfly; wings open, head up."""
    Y, Yd, B = '#ffd935', '#f5a81c', '#2a1745'
    with s.at(x, y, k, rot):
        for f in (1, -1):
            s.raw(f'<g transform="scale({f} 1)">')
            s.path(sm([(6, 6, 1), (40, 2), (72, 22), (78, 52), (66, 72), (70, 100, 1), (60, 112), (52, 98, 1), (50, 80), (30, 78), (12, 50)], True), B)
            s.path(sm([(8, 10, 1), (38, 8), (62, 26), (64, 46), (48, 60), (28, 62), (14, 42)], True), Y if f < 0 else Yd); s.path('M26 14L22 58', stroke=B, sw=6, cap='butt')
            for a, b in ((68, 40), (66, 54), (57, 66)): s.path(f'M{a-5} {b}a5.5 5 0 0 0 11 -2Z', Y)
            for a, b in ((56, 56), (46, 66), (34, 70)): s.ellipse(a, b, 5.4, 3.8, '#57b7ff')
            s.circle(20, 66, 6, '#ff6a2e')
            s.path(sm([(4, 6, 1), (18, -30), (56, -72), (104, -92), (118, -84), (112, -52), (92, -16), (56, 6), (20, 14)], True), B)
            s.path(sm([(8, 4, 1), (24, -28), (58, -62), (96, -80), (102, -68), (92, -40), (74, -14), (46, 2), (20, 9)], True), Y if f < 0 else Yd)
            s.path('M28 -34L22 10M48 -54L42 6M68 -68L64 -4', stroke=B, sw=8, cap='butt'); s.path('M86 -78L84 -26', stroke=B, sw=5, cap='butt'); s.path(sm([(6, 4), (24, -30), (58, -66), (100, -86)]), stroke=B, sw=7)
            for a, b in ((108, -70), (105, -54), (98, -38), (88, -24), (75, -11)): s.ellipse(a, b, 4.6, 3.8, Y)
            s.raw('</g>')
        s.path('M0 -34C8 -26 8 6 5 34C4 52 2 60 0 64C-2 60 -4 52 -5 34C-8 6 -8 -26 0 -34Z', B); s.circle(0, -34, 8.5, B); s.path('M-3 -40Q-12 -62 -26 -72M3 -40Q12 -62 26 -72', stroke=B, sw=3.6); s.circle(-27, -73, 4, B); s.circle(27, -73, 4, B); s.path('M-3 -20V30', stroke='#ffd935', sw=2.6)

def warbler(x, y, k, flip=False, sing=False):
    """Yellow warbler facing right; x, y = its feet."""
    Y, Yl, Yd, O, Od = '#ffd92e', '#fff08a', '#f2ae1a', '#a9a63a', '#6d7a35'
    with s.at(x, y, k, 0, flip):
        s.path('M-2 -12V3M12 -13V2', stroke='#7a4a5a', sw=5)
        s.path(sm([(-34, -34, 1), (-78, 2), (-84, 16, 1), (-70, 16), (-26, -8, 1)], True), Od); s.path('M-38 -28L-78 12', stroke=Y, sw=5)
        s.path(sm([(-40, -30), (-26, -62), (0, -80), (18, -104), (44, -110), (60, -92), (54, -70), (46, -40), (22, -12), (-8, -6), (-32, -14)], True), Y)
        s.path(sm([(46, -44), (22, -12), (-8, -6), (-32, -14), (-38, -26), (-6, -20), (24, -36), (40, -62)], True), Yd)
        s.path(sm([(-48, -20, 1), (-36, -56), (-6, -72), (12, -56), (2, -34), (-22, -20), (-60, -2, 1)], True), O); s.path('M-32 -48Q-12 -50 4 -42M-38 -34Q-18 -34 -4 -30', stroke=Yl, sw=4.6); s.path(sm([(-48, -20, 1), (-22, -26), (2, -34), (-22, -20), (-60, -2, 1)], True), Od)
        s.path('M22 -56l-3 12M33 -52l-4 12M14 -40l-3 11M26 -34l-4 10M38 -66l-2 9', stroke='#d9632a', sw=4.6)
        s.path(sm([(8, -92), (24, -108), (44, -109)]), stroke=Yl, sw=6)
        if sing: s.path('M56 -98L86 -108L60 -90Z', '#5a4a6a'); s.path('M58 -90L80 -82L55 -82Z', '#443556')
        else: s.path('M56 -98L84 -90L55 -84Z', '#5a4a6a')
        s.circle(43, -94, 6.4, NIGHT); s.circle(41, -96.4, 2.4, '#ffffff')

def deer(x, y, k, flip=False, graze=False, fawn=False):
    """White-tailed doe facing right; x, y = ground under the body."""
    c, d, l, w, h = '#d98a55', '#a45c48', '#f7bd84', '#fff3df', '#3a2140'
    with s.at(x, y, k, 0, flip):
        for P in ([(-52, -96), (-44, -56), (-54, -34), (-48, 0)], [(46, -92), (50, -46), (46, 0)]): s.path(limb(P, [22, 12, 9, 8], 6), d)
        s.path(sm([(-80, -124, 1), (-98, -118), (-104, -92), (-92, -78), (-80, -98, 1)], True), w); s.path(sm([(-80, -124, 1), (-94, -114), (-97, -92), (-84, -104, 1)], True), c)
        neck = [(30, -108), (70, -108), (98, -86), (113, -62)] if graze else [(44, -122), (62, -152), (72, -184), (78, -204)]
        s.path(sm([(-86, -108), (-66, -136), (-20, -134), (28, -136), (62, -128), (72, -104), (58, -84), (10, -76), (-36, -76), (-72, -82)], True), c); s.path(sm([(-70, -84), (-36, -77), (10, -77), (56, -86), (62, -96), (6, -90), (-50, -92)], True), w)
        s.path(limb(neck, [46, 40, 27, 24] if graze else [50, 34, 26, 26], 7), c)
        for P in ([(-66, -96), (-58, -60), (-70, -38), (-66, 0)], [(58, -100), (62, -52), (60, 0)]): s.path(limb(P, [30, 15, 11, 10], 6), c)
        for a in (-66, 60, -48, 46): s.path(f'M{a-6} -8h12l3 9h-17Z', h)
        s.path(sm([(-74, -122), (-20, -131), (28, -133)]), stroke=l, sw=6)
        with s.at(*((114, -62) if graze else (82, -210)), 1, 64 if graze else 8):
            s.path('M-12 -12C-34 -26 -46 -24 -50 -16C-42 -4 -26 0 -14 -2Z', d); s.path('M-8 -14C-26 -36 -38 -38 -44 -32C-40 -18 -24 -8 -12 -6Z', c); s.path('M-14 -14C-26 -28 -34 -31 -39 -29C-35 -20 -24 -12 -16 -10Z', '#ffc2b0')
            s.path(sm([(-18, -8), (-2, -20), (18, -14), (40, 2), (52, 10), (46, 20), (24, 18), (-6, 18), (-18, 8)], True), c); s.path(sm([(12, 17), (24, 10), (46, 12), (50, 14), (44, 20), (24, 19)], True), w); s.path('M46 4q9 3 7 10q-7 3 -11 -3Z', h); s.ellipse(8, -4, 5, 5.6, NIGHT); s.circle(6.4, -6, 1.9, '#ffffff')
        if fawn: s.path('M-50 -118h.1M-34 -124h.1M-16 -120h.1M2 -124h.1M20 -120h.1M-58 -104h.1M-40 -108h.1M-22 -106h.1M-4 -108h.1M14 -106h.1', stroke=w, sw=8)

def person(x, y, h, shirt, pants, skin, hair, flip=False, bag=None, long=False, over=None):
    """Small walking figure, x, y = ground; h = height. over = colour of dungarees."""
    with s.at(x, y, h / 100, 0, flip):
        s.ellipse(2, 2, 27, 4.6, '#7a4256', opacity=.35); s.path('M-3 -44L-10 -22L-16 -3', stroke=darken(pants, .22), sw=9.5); s.path('M3 -44L12 -24L14 -3', stroke=pants, sw=9.5); s.path('M-18 -1h9M12 -1h10', stroke='#ffffff', sw=6)
        s.path('M4 -66Q14 -56 13 -46', stroke=darken(shirt, .22), sw=7); s.circle(13, -44, 3.8, skin)
        if bag: s.rect(-17, -73, 13, 25, darken(bag, .14), r=5); s.rect(-17, -73, 13, 9, bag, r=4)
        s.path('M-9 -74Q0 -78 9 -74L10 -42H-10Z', shirt); s.path('M3 -76Q8 -75 9 -74L10 -42H3Z', darken(shirt, .18))
        if over: s.path('M-10 -58H10V-40H-10Z', over); s.path('M-6 -58V-75M6 -58V-75', stroke=over, sw=4)
        s.path('M-4 -68Q-13 -58 -7 -46', stroke=shirt, sw=7); s.circle(-6, -44, 3.8, skin)
        if long: s.path('M-9 -92Q-14 -78 -11 -66H4L8 -90Z', hair)
        s.rect(-3, -82, 7, 9, darken(skin, .18), r=3); s.circle(1, -88, 9.6, skin); s.path('M-9 -86C-12 -102 10 -104 11 -91Q3 -94 -2 -92Q-4 -86 -9 -86Z', hair)

def lamp(x, y, h):
    """Campus lamp post with a glowing glass."""
    k = h / 100; s.circle(x, y - 90 * k, 25 * k, '#ffe58c', opacity=.28)
    with s.at(x, y, k): s.path('M-7 0L-4 -8H4L7 0Z', '#2b2466'); s.rect(-2.2, -82, 4.4, 78, '#2b2466'); s.path('M-5 -82H5L7 -88H-7Z', '#2b2466'); s.path('M-7 -88C-10 -98 -5 -104 0 -109C5 -104 10 -98 7 -88Z', '#fff6c9'); s.path('M2 -106C6 -101 9 -96 7 -88H2Z', '#ffd25e')

def crown(C, cols, seed=1, z=13, marks=5, flat=.9):
    """Leafy tree crown from clumps C = [(x, y, r)], back to front, light from the top left. cols = dark, middle, light, high light."""
    r = random.Random(seed); dk, md, lt, hi = cols
    for x, y, q in C:
        n = max(8, int(2 * math.pi * q / (z * 1.9)))
        s.path(blob(x + q * .06, y + q * .10, q, q * flat, n, r), dk); s.path(blob(x - q * .02, y - q * .02, q * .95, q * flat * .93, n, r), md); s.path(blob(x - q * .17, y - q * .24, q * .66, q * flat * .56, max(7, int(n * .66)), r), lt)
        a = b = ''
        for _ in range(marks):
            t, v = r.uniform(2.6, 5.0), r.uniform(.2, .72); a += f'M{n1(x+q*(v*math.cos(t)-.08))} {n1(y+q*(flat*v*math.sin(t)-.10))}q{n1(z*.36)} {n1(-z*.5)} {n1(z*.8)} 0'
            t, v = r.uniform(-.6, 1.9), r.uniform(.45, .84); b += f'M{n1(x+q*v*math.cos(t)-z*.4)} {n1(y+q*flat*v*math.sin(t))}q{n1(z*.36)} {n1(z*.5)} {n1(z*.8)} 0'
        s.path(a, stroke=hi, sw=max(3, z * .27)); s.path(b, stroke=dk, sw=max(3, z * .27))
def tops(P, base, col, lobe=20, seed=0):
    """A wood seen from afar: curly tree tops along P, straight down to base."""
    d = fur(P, lobe); s.path(d[:-1] + f'V{n1(base)}H{n1(P[0][0])}z', col)

# ---------------------------------------------------------------- blossoms used many times, and things for the lawn
azalea('azp', ('#d62f86', '#ff5fa9', '#ff8cc6', '#ffc6e2', '#e8408f')); azalea('azm', ('#a8176c', '#e83593', '#ff62ab', '#ffa6d2', '#b81f74')); azalea('azo', ('#dd4f1c', '#ff8a30', '#ffa645', '#ffd48a', '#ffd23f')); azalea('azy', ('#e06a14', '#ffac33', '#ffc651', '#ffe7a6', '#ffe14d'))
pansy('pao', '#ff7a1f', '#ffa23c', '#ffb94d', '#5a1e4a', ''); pansy('pav', '#5b2bd0', '#8d5cf5', '#b08cff', '#2a1050', ''); pansy('pay', '#ffb21f', '#ffd447', '#ffe37a', '#6a2a1a', '')
leafsym('lf1', 70, 26, '#15807a', 6); leafsym('lf2', 70, 26, '#2fae74', -6); leafsym('lf3', 70, 26, '#6fd07a', 5)
def bloom5(name, c, e):
    with symbol(name): s.path(''.join(f'M0 0m{n1(4.4*math.sin(a)-4)} {n1(-4.4*math.cos(a))}a4 4 0 1 0 8 0a4 4 0 1 0 -8 0' for a in [2 * math.pi * i / 5 for i in range(5)]), c); s.circle(0, 0, 2.5, e)
bloom5('mp', '#ffa9d6', '#e0418f'); bloom5('mm', '#ff62ab', '#a8176c'); bloom5('mw', '#ffe3f2', '#ff7ab8'); bloom5('mo', '#ffb04a', '#dd4f1c')
def mound(x, y, w, h, cols, kinds, n, seed, z=1, lobe=15):
    """Azalea bush in full bloom some way off; x, y = middle of its foot."""
    r = random.Random(seed); dk, md, lt = cols; dome = lambda f, dy=0: [(x + w / 2 * f * math.cos(t), y - dy - h * f * math.sin(t)) for t in [math.pi * (1 - i / 8) for i in range(9)]]
    s.path(fur(dome(1.0, -4), lobe), '#0f6a63'); s.path(fur(dome(.98, h * .03), lobe), dk); s.path(fur([(a - w * .02, b - h * .06) for a, b in dome(.87, h * .08)], lobe), md)
    s.path(''.join(blob(x + w * .38 * r.uniform(-1, .7), y - h * r.uniform(.45, .85), w * .09 + 4, h * .11 + 3, 7, r) for _ in range(max(2, int(w / 34)))), lt)
    for _ in range(n):
        t, q = r.uniform(.12, 3.02), r.uniform(.15, .97) ** .6; use(r.choice(kinds), x + w * .47 * q * math.cos(t), y - h * .08 - h * .86 * q * math.sin(t), z * r.uniform(.75, 1.2), rot=r.choice((0, 24, 48)))
PINK = ('#c4246f', '#f2489a', '#ff8cc6'); MAG = ('#9c1766', '#d42a86', '#ff62ab'); WHI = ('#e07ab4', '#ffbfe0', '#fff0f8')
OAK = ('#0f5f5d', '#1a8a6c', '#46bd74', '#b6ee8c'); OAK2 = ('#0d5560', '#157a70', '#33a878', '#8fe08c')

def peach(x, y, z):
    with s.at(x, y, z / 50):
        s.path('M-3 -21C-24 -27 -31 0 -22 14C-15 24 -6 24 0 21C8 25 20 21 24 8C29 -10 19 -27 -3 -21Z', '#ffbd66'); s.path('M4 -22C22 -24 29 -8 24 8C20 21 8 25 0 21C-6 24 -13 23 -18 18C-2 16 12 2 4 -22Z', '#ff7f68'); s.path('M-3 -20C-15 -12 -17 6 -8 18', stroke='#f08a4e', sw=3.2); s.circle(-17, -5, 3.4, '#fff3cf')
        s.path('M-2 -20Q4 -38 24 -35Q20 -19 -2 -20Z', '#2fae74'); s.path('M0 -21Q11 -27 22 -34', stroke='#8fe08c', sw=2.6)
def cone(x, y, z, a, b, rot=0):
    """Waffle cone with two scoops; x, y = rim of the cone."""
    with s.at(x, y, z / 100, rot):
        s.path('M-26 0H26L3 66Q0 72 -3 66Z', '#f2a950'); s.path('M8 0H26L3 66Q1 70 0 70Q10 34 8 0Z', '#d9813a'); s.path('M-20 14L4 0M-15 30L22 8M-9 46L17 28M20 14L-4 0M15 30L-22 8M9 46L-17 28', stroke='#c26a30', sw=3)
        s.circle(0, -44, 25, b); s.path('M6 -68C28 -62 32 -30 10 -22C20 -36 18 -56 6 -68Z', darken(b, .16)); s.path('M-15 -50Q-13 -60 -4 -62', stroke='#ffffff', sw=5)
        s.path('M-31 -4C-34 -36 34 -36 31 -4C28 6 22 4 20 -2C18 14 8 14 6 0C4 10 -6 10 -8 -1C-11 12 -22 10 -22 -1C-26 4 -30 2 -31 -4Z', a); s.path('M12 -27C28 -22 32 -12 31 -4C28 6 22 4 20 -2C19 5 16 9 12 9C20 -4 20 -16 12 -27Z', darken(a, .16)); s.path('M-20 -12Q-18 -20 -9 -22', stroke='#ffffff', sw=4.6)
def picnic(x, y, k):
    """Blanket with the campus dairy's ice cream and blue cheese, and Carolina peaches."""
    A, B, C, D = (-170, -22), (118, -44), (186, 34), (-132, 62); f = lambda u, v: ((A[0] * (1 - u) + B[0] * u) * (1 - v) + (D[0] * (1 - u) + C[0] * u) * v, (A[1] * (1 - u) + B[1] * u) * (1 - v) + (D[1] * (1 - u) + C[1] * u) * v)
    with s.at(x, y, k):
        s.path(pl([(a + 8, b + 14) for a, b in (A, B, C, D)]), '#0f6f5c'); s.path(pl([A, B, C, D]), '#fff1dc'); d = e = ''
        for i in range(9):
            for j in range(4):
                q = pl([f(i / 9, j / 4), f((i + 1) / 9, j / 4), f((i + 1) / 9, (j + 1) / 4), f(i / 9, (j + 1) / 4)])
                if i % 2 and j % 2: d += q
                elif i % 2 or j % 2: e += q
        s.path(e, '#c3a2fb'); s.path(d, '#7a3ff0'); s.path(pl([D, C], False), stroke='#d9bfe8', sw=6); s.path(pl([D, A], False), stroke='#ffffff', sw=5)
        # board with a wedge of blue cheese
        s.path(pl([(-124, 6), (0, -6), (14, 26), (-112, 40)]), '#d98a4a'); s.path(pl([(-112, 40), (14, 26), (15, 33), (-111, 48)]), '#a85c38')
        s.path(pl([(-112, 26), (-18, 12), (-18, -28), (-112, 0)]), '#fff0c8'); s.path(pl([(-18, 12), (2, 0), (2, -42), (-18, -28)]), '#e2b56e'); s.path(pl([(-112, 0), (-18, -28), (2, -42), (-34, -46)]), '#fffbe8')
        s.path('M-92 6q8 4 6 12M-70 2q-2 8 6 12q4 -2 8 0M-50 -8q8 2 6 10M-36 6q2 -10 10 -10M-42 -36q8 0 10 6M-66 -22q8 -4 16 0M-24 -36q6 -2 12 1M-80 18q6 -2 10 1M-28 -18q4 2 5 6', stroke='#4a8fc0', sw=5); s.path('M-58 14h.1M-98 14h.1M-30 -30h.1M-46 8h.1M-82 -6h.1', stroke='#2f6da0', sw=7)
        # ice cream cones in a stand
        s.path(pl([(28, 22), (130, 12), (134, 24), (32, 35)]), '#a85c38'); cone(58, -28, 82, '#ff9ecb', '#fff3cf', -3); cone(106, -34, 82, '#9be8c8', '#ffb45a', 4); s.path(pl([(24, -4), (126, -13), (130, -3), (28, 7)]), '#e79a55'); s.path(pl([(24, -4), (126, -13), (127, -10), (25, -1)]), '#ffc78a')
        s.path('M32 7L36 30M122 -2L126 21', stroke='#c97a44', sw=8)
        for a, b, z in ((-84, 48, 34), (-52, 44, 38), (-20, 50, 32)): peach(a, b, z)
def tuft(x, y, h, cols, seed, n=6):
    r = random.Random(seed)
    for i in range(n): a = (i - (n - 1) / 2) * .22 + r.uniform(-.1, .1); L = h * r.uniform(.65, 1.05); s.path(rel([('M', x - 4 + i * 2, y), ('Q', x + math.sin(a) * L * .35 - 3, y - L * .7, x + math.sin(a) * L, y - math.cos(a) * L), ('Q', x + math.sin(a) * L * .35 + 5, y - L * .6, x + 5 + i * 2, y), 'Z']), cols[i % len(cols)])
def boat(x, y, k):
    """Bass boat with two people fishing."""
    with s.at(x, y, k):
        s.path('M-70 10H80', stroke='#1c86bd', sw=7); s.path('M-58 14H60', stroke='#1c86bd', sw=5)
        s.path('M-14 -34L62 -79', stroke='#5a3a5a', sw=3); s.path('M62 -79Q104 -58 113 13', stroke='#eafaff', sw=2); s.path('M100 15a13 4 0 0 0 26 0M94 14a19 7 0 0 0 38 0', stroke='#eafaff', sw=1.8)      # the line drops into the water beyond the bow
        for a, c, h, sk in ((-26, '#ff8b3d', '#7a3ff0', '#8d5a3b'), (22, '#ffd447', '#ffffff', '#f1c19b')): s.path(f'M{a-9} -6V-26Q{a} -34 {a+9} -26V-6Z', c); s.path(f'M{a+3} -30Q{a+8} -28 {a+9} -26V-6H{a+3}Z', darken(c, .2)); s.circle(a + 1, -36, 7.4, sk); s.path(f'M{a-7} -37a8 8 0 0 1 16 -2l7 2z', h)
        s.path('M-24 -22L-11 -28L0 -41', stroke='#d9701f', sw=5); s.circle(1, -42.5, 3.4, '#8d5a3b')
        s.path('M-70 -8H64C74 -8 84 -12 92 -16C86 2 74 10 58 10H-58C-66 10 -70 2 -70 -8Z', '#ff5f7a'); s.path('M-70 -8H64C74 -8 84 -12 92 -16L90 -10C80 -4 72 -2 62 -2H-70Z', '#fff3e6'); s.rect(-80, -14, 12, 22, '#3b3a8a', r=3)

# ================================================================ the page
P = s.path
# ---------------------------------------------------------------- behind the stars: evening glow, and the sound of the bells spreading in rings from the belfry
i0 = len(s.out)
s.rect(-2, 960, 1704, 500, ug(0, 960, 0, 1360, (0, '#7c35b8', 0), (.20, '#a548c4', .7), (.33, '#d06fca', 1), (.52, '#ff9ccf', 1), (.8, '#ffc6c4', 1), (1, '#ffd9bd', 1)))
BX, BY = TX, TY + 335 * K
for i, r in enumerate((190, 330, 480, 640, 810, 990, 1180)): s.circle(BX, BY, r, 'none', stroke='#b77bff', sw=62 - i * 2, opacity=round(.20 - i * .022, 3))
under = s.out[i0:]; del s.out[i0:]; s.out[1:1] = under

# ---------------------------------------------------------------- the Blue Ridge, layer behind layer in the haze
def ridge(T, top, haze, base, rim=None):
    y0 = min(p[1] for p in T); d = sm(T); P(d + f'V{base}H{T[0][0]}z', ug(0, y0, 0, base, (0, top), (1, haze)))
    if rim: P(d, stroke=rim, sw=4)
def treeline(T, base, col, seed, w=(9, 20), pine=.22, haze=None):
    """Distant forest edge: round crowns of all sizes with a few pines."""
    r = random.Random(seed); Q = along(T, 10); L = Q[0][0]; x = L; at = lambda x: next((b + (e - b) * (x - a) / ((c - a) or 1) for (a, b), (c, e) in zip(Q, Q[1:]) if a <= x <= c), Q[-1][1])
    S = [('M', L, base), ('L', L, at(L))]
    while x < Q[-1][0]:
        q = r.uniform(*w); y = at(x); y1 = at(x + q)
        if r.random() < pine: h = q * r.uniform(1.0, 1.7); S += [('L', x + q * .16, y - h * .22), ('L', x + q * .10, y - h * .24), ('L', x + q * .38, y - h * .92), ('L', x + q * .66, y - h * .24), ('L', x + q * .60, y - h * .22), ('L', x + q * .76, y1)]; x += q * .76
        else: h = q * r.uniform(.55, .95); S.append(('C', x - q * .10, y - h, x + q * 1.10, y1 - h, x + q, y1)); x += q
    P(rel(S + [('L', x, base), 'Z']), ug(0, min(p[1] for p in T) - 10, 0, base, (0, col), (1, haze)) if haze else col)
ridge(RIDGE, '#b98fe9', '#ffc3dd', 1300, '#dcbcf6')
s.defs.append(f'<radialGradient id="{s._uid}rock" gradientUnits="userSpaceOnUse" cx="462" cy="1092" r="92"><stop offset="0" stop-color="#fbe3f8" stop-opacity=".85"/><stop offset=".45" stop-color="#f3d3f5" stop-opacity=".5"/><stop offset="1" stop-color="#e9c2f1" stop-opacity="0"/></radialGradient>')
P('M390 1145C405 1138 416 1112 430 1101L470 1094L520 1090L600 1096V1190H380Z', f'url(#{s._uid}rock)'); P('M437 1104L434 1128M455 1100L453 1134M476 1096L476 1126M498 1094L500 1130', stroke='#c79be6', sw=3.4, opacity=.7)
ridge([(-20, 1176), (50, 1189), (110, 1196), (170, 1184), (228, 1163), (280, 1152), (332, 1160), (390, 1178), (452, 1183), (520, 1196), (600, 1198), (660, 1181), (712, 1163), (764, 1156), (820, 1166), (900, 1188), (980, 1194), (1050, 1181), (1120, 1161), (1180, 1152), (1240, 1160), (1310, 1180), (1400, 1192), (1470, 1184), (1540, 1163), (1610, 1156), (1720, 1168)], '#9d7ae2', '#efaee2', 1350, '#c3a4f3')
ridge([(-20, 1212), (40, 1204), (92, 1207), (160, 1226), (230, 1240), (320, 1246), (400, 1236), (462, 1217), (508, 1206), (556, 1210), (620, 1230), (700, 1246), (800, 1250), (880, 1238), (950, 1220), (1020, 1212), (1090, 1226), (1200, 1246), (1300, 1240), (1380, 1222), (1450, 1212), (1530, 1224), (1720, 1246)], '#8068da', '#cf9aec', 1390, '#a98ef1')
ridge([(-20, 1262), (70, 1274), (150, 1270), (220, 1254), (276, 1250), (340, 1264), (420, 1286), (520, 1294), (590, 1282), (650, 1264), (700, 1260), (770, 1274), (860, 1296), (980, 1288), (1100, 1268), (1240, 1286), (1380, 1296), (1520, 1274), (1720, 1292)], '#6157c8', '#a98ae6', 1420, '#8f7eee')
for x, y, w, h, o in ((560, 1262, 420, 13, .42), (210, 1296, 380, 12, .34), (1390, 1262, 420, 12, .40), (640, 1306, 300, 10, .34)): P(f'M{x-w/2} {y}Q{x-w*.2} {y-h} {x} {y-h*.7}T{x+w/2} {y}Q{x+w*.2} {y+h} {x} {y+h*.6}T{x-w/2} {y}Z', '#ffd9ee', opacity=o)
treeline([(-20, 1300), (90, 1310), (190, 1328), (290, 1326), (380, 1306), (450, 1302), (540, 1320), (640, 1336), (740, 1324), (840, 1306), (960, 1322), (1720, 1322)], 1440, '#4a48ab', 1, (9, 17), .30, '#7d74da')
treeline([(-20, 1362), (70, 1346), (150, 1338), (230, 1350), (330, 1368), (440, 1364), (540, 1346), (620, 1340), (720, 1356), (860, 1366), (1100, 1356), (1720, 1360)], 1450, '#2f4596', 2, (11, 22), .30, '#4f68c4')

# ---------------------------------------------------------------- Lake Hartwell: pink light far off, blue water near, coves between wooded points
s.rect(-2, 1431, 1100, 290, ug(0, 1424, 0, 1700, (0, '#ffdccb'), (.14, '#ffbfdb'), (.34, '#b9b8f6'), (.58, '#5fcbea'), (1, '#1f9acb')))
def bars(n, x0, x1, y0, y1, cols, w0, w1, h, seed):
    r = random.Random(seed); D = {}
    for _ in range(n):
        t = r.random(); y = y0 + (y1 - y0) * t; w = (w0 + (w1 - w0) * t) * r.uniform(.6, 1.4); x = r.uniform(x0, x1); hh = h * (.55 + .6 * t); c = r.choice(cols)
        D[c] = D.get(c, '') + f'M{n1(x-w/2)} {n1(y)}q{n1(w*.25)} {n1(-hh)} {n1(w*.5)} {n1(-hh*.4)}t{n1(w*.5)} {n1(hh*.4)}q{n1(-w*.25)} {n1(hh)} {n1(-w*.5)} {n1(hh*.5)}t{n1(-w*.5)} {n1(-hh*.5)}z'
    for c, d in D.items(): P(d, c)
bars(26, 0, 860, 1440, 1520, ['#fff0e2', '#ffe0ea', '#e6c9ff'], 40, 90, 4, 3); bars(46, 0, 900, 1520, 1690, ['#d5f4ff', '#a9e8fb', '#8fdcf6', '#ffd3ea'], 60, 130, 6, 5); bars(24, 0, 900, 1530, 1700, ['#2f9fd4', '#3a86cf'], 60, 120, 6, 8)
def point(T, base, cols, seed, z=17, refl=40):
    """Wooded point of land: reflection in the water, red clay bank, trees in two rows."""
    x0, x1 = T[0][0], T[-1][0]; r = random.Random(seed); dk, md, lt = cols; Q = along(T, 12); at = lambda x: next((b + (e - b) * (x - a) / ((c - a) or 1) for (a, b), (c, e) in zip(Q, Q[1:]) if a <= x <= c), Q[-1][1])
    for i in range(6): q = i / 6; P(f'M{n1(x0+(x1-x0)*q*.10)} {n1(base+4+refl*q)}H{n1(x1-(x1-x0)*q*r.uniform(.04,.20))}', stroke=mix(dk, '#4a7fd0', .22 + q * .5), sw=round(refl / 6 + .8, 1), opacity=round(.85 - q * .5, 2))
    P(f'M{n1(x0)} {base}H{n1(x1-4)}', stroke='#f0825a', sw=8, cap='butt')
    treeline(T, base - 3, dk, seed, (z * .8, z * 1.5), .25); a = b = c = ''; x = x0 + z * .5
    while x < x1 - z * .6:
        y = at(x); h = base - 4 - y; q = min(z * r.uniform(.62, .95), h * .46); yy = base - 4 - q * .8 - max(0, h - q * 2.1) * r.random()
        a += f'M{n1(x-q)} {n1(yy)}a{n1(q)} {n1(q)} 0 0 1 {n1(2*q)} 0v{n1(base-4-yy)}h{n1(-2*q)}z'; b += f'M{n1(x-q*.84)} {n1(yy+q*.1)}a{n1(q*.86)} {n1(q*.86)} 0 0 1 {n1(q*1.3)} {n1(-q*.62)}q{n1(-q*.9)} {n1(q*.1)} {n1(-q*1.3)} {n1(q*.62)}z'; x += q * r.uniform(1.0, 1.5)
    P(a, md); P(b, lt)
FAR = ('#264f8e', '#2f6da0', '#5aa7c4'); MID = ('#154f74', '#1c7488', '#4fbcaa'); NEAR = ('#0e4f64', '#15766f', '#56c98f')
point([(-20, 1400), (60, 1392), (150, 1402), (240, 1412), (290, 1427)], 1432, FAR, 1, 11, 14)
# peach orchard in bloom on a red clay slope
P('M286 1432C330 1410 420 1394 500 1398C560 1400 600 1416 640 1432Z', '#f28d64'); P('M296 1428C340 1410 420 1396 500 1400', stroke='#ffc09a', sw=4)
r = random.Random(9); d = [''] * 4
for yy, a, b, n, z in ((1404, 418, 546, 8, 6.0), (1413, 372, 584, 11, 7.2), (1424, 330, 616, 13, 8.6)):
    for i in range(n): x = a + (b - a) * (i + .5) / n; d[0] += f'M{n1(x)} {n1(yy+z+3)}v{n1(-z)}'; d[1] += blob(x + .8, yy + 1.4, z * 1.12, z * .92, 7, r); d[2] += blob(x - .3, yy, z * 1.0, z * .8, 7, r); d[3] += blob(x - z * .3, yy - z * .28, z * .5, z * .36, 5, r)
P(d[0], stroke='#8a3b52', sw=2.6); P(d[1], '#d84a8a'); P(d[2], '#ff8fc6'); P(d[3], '#ffcfe6')
point([(612, 1428), (680, 1404), (760, 1394), (860, 1390), (1000, 1396)], 1434, FAR, 2, 11, 14)
point([(-20, 1448), (60, 1440), (150, 1448), (230, 1462), (288, 1484)], 1490, MID, 3, 13, 26)
point([(452, 1497), (510, 1480), (590, 1458), (680, 1446), (780, 1436), (900, 1432)], 1502, MID, 4, 16, 30)


# near point on the left with a meadow, a doe and her fawn at the edge of the forest
point([(-20, 1416), (50, 1424), (110, 1444), (160, 1474), (214, 1512), (262, 1540)], 1546, NEAR, 6, 18, 30)
P('M-20 1530C70 1522 170 1526 268 1545L262 1550H-20Z', '#8be87c'); P('M-20 1547H266', stroke='#f0825a', sw=7)
deer(176, 1542, .41, graze=True); deer(74, 1541, .32, fawn=True)
boat(392, 1556, .66)

# ---------------------------------------------------------------- the low hill and Bowman Field
GR, GRl, GRd = '#46c46f', '#7be07a', '#1f9a68'
LAWN = [(-20, 1668), (60, 1652), (160, 1650), (270, 1660), (390, 1668), (520, 1660), (640, 1640), (760, 1620), (880, 1612), (1020, 1616), (1200, 1624), (1400, 1628), (1720, 1636)]
P(sm([(a, b - 13) for a, b in LAWN[:9]]) + 'V1700H-20z', '#f0825a'); P(sm([(a, b - 13) for a, b in LAWN[:9]]), stroke='#ffb48c', sw=4)
ld = sm(LAWN) + 'V2210H-20z'; P(ld, ug(0, 1610, 0, 2200, (0, '#90ec7e'), (.25, '#62d878'), (.7, '#3bbf72'), (1, '#219a6a')))
s.raw(f'<g clip-path="{s.clip(f"""<path d="{ld}"/>""")}">')
VX, VY = 1010, 1380
d = ''
for q in range(-11, 12, 2):
    a, b = (q - .5) * .30, (q + .5) * .30; f = lambda t, y: VX + t * (y - VY); d += pl([(f(a, 1600), 1600), (f(b, 1600), 1600), (f(b, 2210), 2210), (f(a, 2210), 2210)])
P(d, '#a4f58c', opacity=.30)
r = random.Random(77); d = e = ''
for _ in range(210):
    y = 1700 + 440 * r.random() ** .8; x = r.uniform(0, 1700); z = 5 + 9 * (y - 1690) / 440; d1 = f'M{n1(x-z*.6)} {n1(y-z*.7)}L{n1(x)} {n1(y)}L{n1(x+z*.2)} {n1(y-z)}M{n1(x)} {n1(y)}L{n1(x+z*.8)} {n1(y-z*.55)}'
    if r.random() < .5: d += d1
    else: e += d1
P(d, stroke='#2aa766', sw=3); P(e, stroke='#a9f58f', sw=3)
for x, y in ((674, 1866), (712, 1846), (884, 1836), (908, 1848), (960, 2098), (986, 2088), (636, 2116), (1500, 1990), (1478, 2002), (1420, 1768), (1444, 1778), (226, 1702), (1120, 2034), (1146, 2044)): use('mw', x, y, .62 + (y - 1690) / 1100)
s.raw('</g>')

# ---------------------------------------------------------------- woods behind the hall, the hall, its hedges, steps, path and trees
crown([(1560, 1480, 60), (1640, 1440, 74), (1710, 1470, 80), (1600, 1540, 66), (1690, 1560, 70)], OAK2, 21, 15, 3)
hall(TX, TY, K)
def shadow(P0, col='#12806a', op=.45): P(sm(P0, True), col, opacity=op)
# path along the top of the lawn, steps and brick pillars at the porch
P('M1720 1684C1600 1676 1480 1678 1392 1680C1300 1682 1200 1676 1100 1675C980 1675 900 1682 812 1702C740 1718 660 1728 600 1726L560 1718C640 1712 720 1692 790 1668C880 1640 980 1632 1100 1632H1720Z', '#ffdcae'); P('M1720 1684C1600 1676 1480 1678 1392 1680C1300 1682 1200 1676 1100 1675C980 1675 900 1682 812 1702C740 1718 660 1728 600 1726', stroke='#dda08a', sw=6)
P('M850 1682l26 -6M960 1666h30M1030 1661h22M1140 1668h34M1216 1664h20M1402 1670h30M1496 1665h26M1580 1672h34M1650 1668h22', stroke='#f0bf94', sw=5)
for i in range(4): P(pl([(1244 - i * 5, 1626 + i * 9), (1338 + i * 5, 1626 + i * 9), (1342 + i * 5, 1635 + i * 9), (1240 - i * 5, 1635 + i * 9)]), '#fff0d8' if i % 2 == 0 else '#e6c3b4')
for a, w, h, c, kk, n in ((842, 92, 46, PINK, ('mp', 'mw', 'mm'), 22), (936, 112, 40, MAG, ('mm', 'mp'), 22), (1040, 122, 48, PINK, ('mp', 'mw'), 28), (1144, 112, 41, WHI, ('mw', 'mp'), 24), (1204, 60, 34, MAG, ('mm', 'mp'), 12), (1396, 80, 38, PINK, ('mp', 'mw'), 18), (1484, 120, 47, MAG, ('mm', 'mp'), 28), (1586, 112, 42, PINK, ('mp', 'mw'), 25), (1676, 104, 46, WHI, ('mw', 'mp'), 20)): mound(a, 1648, w, h, c, kk, n, a, .74, 13)
P('M1262 1626H1322L1352 1680H1232Z', '#ffe48a', opacity=.55)
for a, b in ((790, 1214), (1368, 1722)): r = random.Random(a); P(fur([(a, 1644), ((a + b) / 2, 1643), (b, 1644)], 12)[:-1] + f'Q{b} 1654 {b-6} 1654H{a+6}Q{a} 1654 {a} 1648z', '#17806b'); P(''.join(f'M{n1(x+r.uniform(-3,3))} {n1(1646+r.uniform(-3,2))}q3 -4 7 0' for x in range(a + 6, b - 8, 13)), stroke='#45bd78', sw=3)
for a in (1226, 1356): s.rect(a - 14, 1604, 28, 62, BF); s.rect(a - 14, 1604, 12, 62, BL); s.rect(a - 18, 1597, 36, 10, WL); s.path(f'M{a-14} 1626h28M{a-14} 1644h28', stroke=BFd, sw=2.6)
for a, h in ((1002, 92), (1178, 88), (1440, 90), (1610, 94)): lamp(a, 1674, h)
person(1078, 1676, 66, '#ff8b3d', '#3b3a8a', '#8d5a3b', '#2a1430', bag='#4fe0d2'); person(1112, 1677, 63, '#8d5cf5', '#2b3570', '#f1c19b', '#7a3b1f', long=True, bag='#ff5fa0'); person(1540, 1678, 66, '#ffffff', '#ff7a1f', '#c68642', '#2a1430', flip=True, over='#ff7a1f'); person(1300, 1660, 58, '#4fe0d2', '#3b3a8a', '#5c3a26', '#1d1238', flip=True, bag='#ffd447')
# shade trees
def trunk(x, y, h, w, lean=0):
    """Trunk with spreading roots; x, y = middle of its foot."""
    X = lambda f, v: n1(x + w * f + lean * v)
    P(f'M{X(-1.25,0)} {n1(y+3)}Q{X(-.56,0)} {n1(y-5)} {X(-.50,.2)} {n1(y-w*1.1)}L{X(-.36,1)} {n1(y-h)}H{X(.36,1)}L{X(.50,.2)} {n1(y-w*1.1)}Q{X(.56,0)} {n1(y-5)} {X(1.25,0)} {n1(y+3)}Q{X(.6,0)} {n1(y)} {X(.32,0)} {n1(y+7)}Q{X(0,0)} {n1(y)} {X(-.36,0)} {n1(y+7)}Q{X(-.6,0)} {n1(y)} {X(-1.25,0)} {n1(y+3)}Z', '#7a4256')
    P(f'M{X(.02,1)} {n1(y-h)}H{X(.36,1)}L{X(.50,.2)} {n1(y-w*1.1)}Q{X(.56,0)} {n1(y-5)} {X(1.25,0)} {n1(y+3)}Q{X(.6,0)} {n1(y)} {X(.32,0)} {n1(y+7)}Q{X(.14,0)} {n1(y+1)} {X(.10,.1)} {n1(y-w*.7)}Z', '#4a2446'); P(f'M{X(-.26,.3)} {n1(y-w*1.2)}V{n1(y-h*.62)}M{X(-.12,.1)} {n1(y-w*.5)}V{n1(y-w*1.5)}', stroke='#9a5f6c', sw=max(3, w * .07))
shadow([(706, 1674), (780, 1664), (880, 1668), (900, 1678), (850, 1688), (760, 1688)])
trunk(772, 1674, 180, 27)
P(limb([(766, 1590), (730, 1550), (700, 1520)], [14, 10, 6], 5), '#6b3a4e'); P(limb([(770, 1580), (806, 1546), (826, 1520)], [13, 9, 6], 5), '#4a2446')
[tuft(a, 1682, b, ('#1f9a68', '#5fd377', '#12806a'), a, 5) for a, b in ((748, 17), (800, 19), (776, 12))]
crown([(700, 1500, 54), (832, 1500, 50), (668, 1548, 40), (764, 1452, 62), (806, 1546, 44), (728, 1540, 52), (770, 1502, 52)], OAK, 5, 14, 5)
shadow([(1500, 1720), (1620, 1700), (1720, 1704), (1720, 1764), (1600, 1764), (1520, 1750)])
trunk(1668, 1726, 270, 38)
[tuft(a, 1734, b, ('#1f9a68', '#5fd377', '#12806a'), a, 6) for a, b in ((1630, 24), (1652, 17), (1692, 26))]
crown([(1610, 1440, 66), (1716, 1430, 80), (1584, 1510, 50), (1660, 1376, 78), (1700, 1510, 62), (1640, 1500, 58)], OAK, 8, 16, 6)
# ---------------------------------------------------------------- Chip, the disc, the dog
P('M704 1702Q750 1688 802 1682M768 1734L790 1729M768 1776Q808 1764 852 1760', stroke='#ffffff', sw=6)
shadow([(1040, 2106), (1200, 2090), (1380, 2094), (1440, 2106), (1350, 2122), (1130, 2122)], '#0c6a5e', .5)
picnic(800, 2010, .98)
chip_throw(352, 1816, 330)
disc(866, 1724, 128, -14)
dog(1250, 1884, .92, 12)
# ---------------------------------------------------------------- warblers in the branches
P(limb([(-20, 1196), (70, 1214), (160, 1236), (250, 1246), (330, 1232)], [26, 18, 13, 9, 5], 8), '#6b3a4e'); P(limb([(120, 1228), (170, 1270), (230, 1290)], [11, 8, 4], 6), '#6b3a4e'); P(limb([(190, 1240), (232, 1214), (262, 1186)], [9, 6, 3], 6), '#6b3a4e')
r = random.Random(12)
for x, y, a in ((20, 1200, -30), (52, 1212, 160), (88, 1214, -14), (300, 1238, 60), (330, 1232, 84), (322, 1236, 130), (262, 1186, 20), (258, 1192, 70), (250, 1198, -30), (230, 1290, 100), (222, 1288, 150), (214, 1288, 60), (176, 1272, 190), (140, 1244, 200), (108, 1226, 170), (284, 1242, 170), (4, 1200, 190)): use(r.choice(('lf2', 'lf3', 'lf3')), x, y, r.uniform(.62, .86), rot=a)
warbler(150, 1232, .72, sing=True); warbler(232, 1246, .62, True)
# ---------------------------------------------------------------- flowers along the front
def bank(T, kinds, seed, z, step, leaves=2):
    """Blossoms massed below the line T, front ones largest."""
    r = random.Random(seed); Q = along(T, 10); at = lambda x: next((b + (e - b) * (x - a) / ((c - a) or 1) for (a, b), (c, e) in zip(Q, Q[1:]) if a <= x <= c), Q[-1][1]); y = 0; x0, x1 = Q[0][0], Q[-1][0]; L = []
    y = min(p[1] for p in Q); row = 0
    while y < 2230:
        x = x0 + (step * .5 if row % 2 else 0)
        while x <= x1:
            X, Y = x + r.uniform(-.2, .2) * step, y + r.uniform(-.2, .2) * step
            if Y > at(min(max(X, x0), x1)): L.append((X, Y))
            x += step
        y += step * .72; row += 1
    for X, Y in L:
        for _ in range(leaves): use(r.choice(('lf1', 'lf2', 'lf1', 'lf3')), X + r.uniform(-.3, .3) * step, Y + r.uniform(-.2, .3) * step, z * r.uniform(.8, 1.15), rot=r.uniform(-100, 100))
    for X, Y in L: use(r.choice(kinds), X, Y, z * r.uniform(.86, 1.1), rot=r.uniform(-26, 26))
RB = [(1190, 2230), (1262, 2176), (1350, 2146), (1440, 2118), (1520, 2050), (1600, 1984), (1660, 1950), (1720, 1934)]
def leaves(T, seed, a0, step=15, z=.62):
    """Leaves standing out along the edge of a bush; a0 = the way they lean."""
    r = random.Random(seed); Q = along(T, 10); d = 0
    for (a, b), (c, e) in zip(Q, Q[1:]):
        d += math.hypot(c - a, e - b)
        if d > step: d = 0; use(r.choice(('lf1', 'lf2', 'lf1', 'lf2', 'lf3')), c, e + 16, z * r.uniform(.8, 1.2), rot=a0 + r.uniform(-46, 46))
MB = [(150, 2150), (260, 2146), (400, 2140), (540, 2146), (680, 2136), (820, 2144), (960, 2134), (1100, 2142), (1230, 2134), (1330, 2146), (1420, 2190)]
LB = [(-20, 1896), (28, 1940), (62, 2020), (92, 2100), (160, 2146), (230, 2190), (280, 2230)]
leaves(MB, 51, 0, 24, .50); P(fur([(a, b) for a, b in MB], 30)[:-1] + 'V2230H150z', '#0d5f5e'); bank([(a, b + 16) for a, b in MB], ('pao', 'pav', 'pav', 'pay', 'pao', 'pav'), 33, .56, 50, 1)
leaves(RB, 52, -34); P(fur([(a, b + 14) for a, b in RB], 34)[:-1] + 'V2230H1190z', '#0f6a63'); bank([(a, b + 26) for a, b in RB], ('azp', 'azp', 'azp', 'azm', 'azp-side'), 31, .74, 74, 3)
leaves(LB, 53, 44); P(fur([(a, b + 14) for a, b in LB], 34)[:-1] + 'V2230H-20z', '#0f6a63'); bank([(a, b + 26) for a, b in LB], ('azo', 'azo', 'azy', 'azo-side'), 32, .72, 70, 3)
[use(a, b, c, d, rot=e) for a, b, c, d, e in (('lf2', 1330, 2196, .8, -50), ('lf3', 1300, 2206, .8, 40), ('azp-side', 1238, 2196, .66, -14), ('azp', 1296, 2204, .70, 12), ('azm', 1352, 2186, .74, -8))]
swallowtail(1574, 1850, .76, 24)

s.save('/home/user/sky-book/art/open-clemson.svg')
