import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('nyu')
s = Scene('open-nyu', u.palette, w=1700, h=2200, title=f'{u.name} under its GPU sky'.replace('\n', ' '),
          desc='A spring evening in Washington Square Park, New York: Chip, in a teal beret, lifts a violet chess knight over the board while a startled squirrel looks on; behind them stand a fountain, a huge old elm, red brick houses, the red sandstone library and the white marble arch, which frames the Empire State Building.')
SKY = [(0, 969), (127, 969), (128, 965), (289, 965), (290, 980), (334, 980), (335, 995), (343, 995), (344, 1010), (385, 1010), (386, 1025), (402, 1025), (403, 1040), (430, 1040), (431, 1055), (437, 1055), (438, 1070), (450, 1070), (451, 1088), (451, 1088), (452, 1112), (479, 1112), (480, 1129), (487, 1129), (488, 1100), (521, 1100), (522, 998), (1046, 998), (1047, 1005), (1143, 1005), (1144, 1100), (1179, 1100), (1180, 1184), (1195, 1184), (1196, 1145), (1198, 1145), (1199, 1123), (1213, 1123), (1214, 1075), (1216, 1075), (1217, 1053), (1231, 1053), (1232, 1017), (1234, 1017), (1235, 987), (1250, 987), (1251, 976), (1260, 976), (1261, 942), (1322, 942), (1323, 976), (1334, 976), (1335, 995), (1348, 995), (1349, 1017), (1351, 1017), (1352, 1053), (1366, 1053), (1367, 1075), (1369, 1075), (1370, 1123), (1384, 1123), (1385, 1145), (1387, 1145), (1388, 1191), (1417, 1191), (1418, 1176), (1445, 1176), (1446, 1168), (1700, 1168)]
EDGE = [(0, 0, 1700, 15), (0, 0, 15, 1300), (1685, 0, 15, 1300), (50, 24, text_w(str(u.rank), 330, 900) + 78, 410)]      # no star cut by the page edge or inside the big numeral
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=['#150736', '#4d1b9e', '#ffd27d'], avoid=EDGE)
R = random.Random(8)

# ------------------------------------------------------------------ small helpers
def sm(p, close=False, k=1/6):
    """smooth curve through points"""
    n = len(p); d = f'M{f1(p[0][0])} {f1(p[0][1])}'
    g = (lambda i: p[i % n]) if close else (lambda i: p[max(0, min(n - 1, i))])
    for i in range(n if close else n - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        d += f'C{f1(b[0]+(c[0]-a[0])*k)} {f1(b[1]+(c[1]-a[1])*k)} {f1(c[0]-(e[0]-b[0])*k)} {f1(c[1]-(e[1]-b[1])*k)} {f1(c[0])} {f1(c[1])}'
    return d + ('Z' if close else '')
def pg(*p): return 'M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in p) + 'Z'
def bx(x, y, w, h): return f'M{f1(x)} {f1(y)}h{f1(w)}v{f1(h)}h{f1(-w)}Z'
def ball(x, y, r, q=None): q = q or r; return f'M{f1(x-r)} {f1(y)}a{f1(r)} {f1(q)} 0 1 0 {f1(2*r)} 0a{f1(r)} {f1(q)} 0 1 0 {f1(-2*r)} 0Z'
def stops(cs): return ''.join(f'<stop offset="{o:.3g}" stop-color="{c[:7]}"' + (f' stop-opacity="{op:.2g}"' if op < 1 else '') + '/>' for o, c, op in cs)
def lin(x1, y1, x2, y2, cs):
    """gradient in page (or group) units; cs = [(offset, colour, opacity)]"""
    i = s._id(); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}">{stops(cs)}</linearGradient>'); return f'url(#{i})'
def rad(x, y, r, cs):
    i = s._id(); s.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}">{stops(cs)}</radialGradient>'); return f'url(#{i})'

def ell(x, y, a, b): return ball(x, y, a, b)
def scallop(x, y, a, b, n, r, flat=.0, jag=.16):
    """bumpy outline; flat > 0 presses the underside"""
    p = []
    for i in range(n):
        t = 2 * math.pi * (i + r.uniform(-.22, .22)) / n; k = 1 + r.uniform(-jag, jag) * .5; Y = math.sin(t) * k
        p.append((x + a * math.cos(t) * k, y + b * (Y * (1 - flat) if Y > 0 else Y)))
    d = f'M{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n):
        q, o = p[(i + 1) % n], p[i]; c = math.hypot(q[0] - o[0], q[1] - o[1]) * r.uniform(.54, .64); d += f'A{f1(c)} {f1(c)} 0 0 1 {f1(q[0])} {f1(q[1])}'
    return d + 'Z'
def flecks(x, y, a, b, n, r, z=9):
    d = ''
    for _ in range(n):
        t = r.uniform(0, 2 * math.pi); q = math.sqrt(r.random()); X, Y = x + a * q * math.cos(t), y + b * q * math.sin(t); w = z * r.uniform(.7, 1.2); g = r.uniform(-.9, .5); ex, ey = w * math.cos(g), w * math.sin(g)
        d += f'M{f1(X-ex)} {f1(Y-ey)}Q{f1(X-ey*.6)} {f1(Y+ex*.6)} {f1(X+ex)} {f1(Y+ey)}Q{f1(X+ey*.6)} {f1(Y-ex*.6)} {f1(X-ex)} {f1(Y-ey)}Z'
    return d
def leafmass(x, y, a, b, c, seed, n=13, z=9, k=1):
    """one cloud of leaves lit from the top left. c = (under, body, light, glow, sparkle)"""
    r = random.Random(f'{seed}{x}{y}')
    s.path(scallop(x + a * .05, y + b * .13, a * .98, b * .96, n, r, .1), c[0]); s.path(scallop(x, y, a, b, n, r, .12), c[1])
    s.path(scallop(x - a * .13, y - b * .20, a * .76, b * .68, n - 2, r, .3), c[2]); s.path(scallop(x - a * .26, y - b * .40, a * .48, b * .40, n - 4, r, .35), c[3])
    s.path(flecks(x + a * .30, y + b * .28, a * .55, b * .42, int(8 * k), r, z), c[2]); s.path(flecks(x - a * .02, y - b * .06, a * .55, b * .40, int(7 * k), r, z), c[3]); s.path(flecks(x - a * .28, y - b * .46, a * .36, b * .30, int(6 * k), r, z), c[4]); s.path(flecks(x - a * .1, y - b * .12, a * .6, b * .5, int(6 * k), r, z), c[1])
E0 = ('#0c4a4c', '#13645a', '#1b7f62', '#2a9a68', '#4fb96a'); E1 = ('#11595a', '#1c8062', '#36a566', '#74c95c', '#c9e667'); E2 = ('#156a5c', '#2b9964', '#62c25e', '#b4e060', '#fff08a')
PK0 = ('#a22c78', '#cf4a96', '#ee74b0', '#ff9cc8', '#ffc9e0'); PK1 = ('#c03f8c', '#ec6aac', '#ff97c6', '#ffc1dc', '#fff0f6')

# ------------------------------------------------------------------ the stage: one vanishing point for the whole page, sunset light from the left
AX, AY, AK = 830, 1694, .43                    # the arch: axis, ground line, size
VX, VY = 818, 1520                             # Fifth Avenue runs to this point

# ------------------------------------------------------------------ sky under the stars: violet to gold, with wide paper rays from behind the arch
under = [f'<rect x="-2" y="-2" width="1704" height="1740" fill="{lin(0, 0, 0, 1700, [(0, "#150736", 1), (.16, "#210a55", 1), (.34, "#341279", 1), (.51, "#481a97", 1), (.625, "#5a22a9", 1), (.7, "#6f2ab0", 1), (.76, "#a03cb0", 1), (.82, "#e4608f", 1), (.875, "#ff9a5e", 1), (.93, "#ffcb73", 1), (1, "#ffe6a6", 1)])}"/>']
d = ''
for i in range(26):
    a, b = math.pi * (i + .25) / 26, math.pi * (i + .75) / 26
    d += pg((AX, 1420), (AX - 1900 * math.cos(a), 1420 - 1900 * math.sin(a)), (AX - 1900 * math.cos(b), 1420 - 1900 * math.sin(b)))
under.append(f'<path d="{d}" fill="{rad(AX, 1420, 1500, [(0, "#ffb36b", .5), (.22, "#e45fb0", .26), (.45, "#a14be0", .2), (.75, "#7a3ae0", .1), (1, "#7a3ae0", 0)])}"/>')
under.append(f'<circle cx="{AX}" cy="1430" r="640" fill="{rad(AX, 1430, 640, [(0, "#ffdf95", .95), (.3, "#ffa860", .6), (.6, "#d04fb0", .25), (1, "#8f3fd1", 0)])}"/>')
s.out[1:1] = under

# ------------------------------------------------------------------ the arch, in units measured on the real south face (axis x = 787, ground y = 1680, top y = 62)
W0, W1, W2, W3, W4, W5 = '#ffffff', '#fff6e4', '#f1def0', '#d6bbe6', '#aa8ad0', '#6f4fa6'
G1, G2, G3 = '#ffe6ac', '#ffcf74', '#ff9f4d'
def arch():
    vx, vy = 787 + (VX - AX) / AK, 1680 + (VY - AY) / AK; F = .70
    at = lambda x, y, t: (vx + (x - vx) / (1 + t * (1 / F - 1)), vy + (y - vy) / (1 + t * (1 / F - 1)))      # t = 0 front edge, 1 back edge
    A, S, r = 787, 985, 335; L, Q = A - r, A + r
    bl, br, bs = at(L, S, 1), at(Q, S, 1), r * F; fl, fr = at(L, 1680, 1), at(Q, 1680, 1)
    back = f'M{f1(fl[0])} {f1(fl[1])}V{f1(bl[1])}A{f1(bs)} {f1(bs)} 0 0 1 {f1(br[0])} {f1(br[1])}V{f1(fr[1])}Z'
    with s.at(AX - A * AK, AY - 1680 * AK, AK):
        s.path(pg((L, 1680), (Q, 1680), fr, fl), '#e9a566')                                                  # floor of the passage
        view(s.clip(f'<path d="{back}"/>'), fl, fr, vx, vy)
        # inner walls: the right one catches the sunset, the left one lies in shade
        s.path(pg((Q, 1680), (Q, S), br, fr), lin(br[0], 0, Q, 0, [(0, '#ffb964', 1), (1, '#ffdc98', 1)])); s.path(pg((L, 1680), (L, S), bl, fl), lin(L, 0, bl[0], 0, [(0, '#a988cf', 1), (1, '#8462b4', 1)]))
        d = e = ''
        for y in (1110, 1167, 1224, 1281, 1338, 1395, 1452, 1509, 1566, 1620):
            p, q = at(Q, y, 0), at(Q, y, 1); d += f'M{f1(p[0])} {f1(p[1])}L{f1(q[0])} {f1(q[1])}'
            p, q = at(L, y, 0), at(L, y, 1); e += f'M{f1(p[0])} {f1(p[1])}L{f1(q[0])} {f1(q[1])}'
        s.path(d, stroke='#ec9a4c', sw=3); s.path(e, stroke='#6d4ca0', sw=3)
        # coffered vault, one slice after the other
        n, m = 18, 5
        def vault(th, t): return at(A + r * math.cos(th), S - r * math.sin(th), t)
        for i in range(n):
            a, b = math.pi * i / n, math.pi * (i + 1) / n; w = 1 - (i + .5) / n; w = w * w * (3 - 2 * w); c = mix('#7d5ab0', '#ffcf86', w)
            s.path(pg(vault(a - .004, 0), vault(b + .004, 0), vault(b + .004, 1), vault(a - .004, 1)), c); d = e = ''; g = (b - a) * .17
            for j in range(m):
                t0, t1 = .06 + j * .186, .06 + j * .186 + .146
                q = [vault(a + g, t0), vault(b - g, t0), vault(b - g, t1), vault(a + g, t1)]; d += pg(*q); z = (sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4); e += pg(*[(z[0] + (p[0] - z[0]) * .52, z[1] + (p[1] - z[1]) * .52) for p in q])
            s.path(d, mix(c, '#4a2585', .46)); s.path(e, mix(c, '#ffffff', .12))
        # impost running into the passage
        for x, p, c, c2 in ((Q, br, '#ffe3ab', '#e58f45'), (L, bl, '#c3a5df', '#6a489c')):
            s.path(pg((x, 970), (x, 1006), at(x, 1006, 1), at(x, 970, 1)), c); s.path(pg((x, 1006), (x, 1052), at(x, 1052, 1), at(x, 1006, 1)), mix(c, c2, .35)); s.path(pg((x, 1052), (x, 1066), at(x, 1060, 1), at(x, 1052, 1)), c2)
        # front wall
        wall = lin(135, 0, 1440, 0, [(0, '#ffeec6', 1), (.2, '#fff8ea', 1), (.62, '#fbf0f3', 1), (1, '#ecd8f0', 1)])
        s.path(f'M135 530H1440V1680H{Q}V{S}A{r} {r} 0 0 0 {L} {S}V1680H135Z', wall)
        # blocks of marble in the two piers
        rr = random.Random(4); d = ''; tint = {'#ffffff': '', '#ecd9ec': '', '#ffeccb': ''}
        for x0, x1 in ((135, 387), (1187, 1440)):
            for j in range(8):
                y = 1066 + j * 55; d += f'M{x0} {y+55}H{x1}'; cuts = [x0] + ([x0 + 126] if j % 2 else [x0 + 63, x0 + 189]) + [x1]
                for a, b in zip(cuts, cuts[1:]):
                    if b < x1: d += f'M{b} {y}v55'
                    c = rr.choice(['#ffffff', '#ecd9ec', '#ffeccb', None, None])
                    if c: tint[c] += bx(a, y, b - a, 55)
        for c, q in tint.items(): s.path(q, c, opacity=.55)
        s.path(d, stroke='#e6d2e8', sw=2.6)
        for x0, x1 in ((387, L), (Q, 1187)):                                                                 # the slim strip that carries the round arch
            s.path(bx(x0, 1052, x1 - x0, 628), '#f3e2ee' if x0 < 700 else '#dfc8ea'); s.path(bx(x0, 1052, 7, 628), '#cdb0e0' if x0 < 700 else '#fff3da')
        # base course and plinth
        for a, b in ((135, L), (Q, 1440)):
            s.path(bx(a, 1503, b - a, 14), '#ffffff'); s.path(bx(a, 1517, b - a, 8), W3); s.path(f'M{a-6} 1612H{b+6}L{b+20} 1634V1690H{a-20}V1634Z', wall); s.path(bx(a - 20, 1634, b - a + 40, 8), W3); s.path(bx(a - 6, 1606, b - a + 12, 9), '#ffffff'); s.path(bx(b - 26, 1642, 46, 48), W3, opacity=.6)
        # impost with a Greek key band
        for a, b in ((112, 466), (1108, 1462)):
            s.path(f'M{a} 970H{b}L{b-10} 1004H{a+10}Z', '#fffdf6'); s.path(bx(a + 10, 1000, b - a - 20, 7), W3); s.path(bx(a + 18, 1007, b - a - 36, 38), '#f6e6f0'); s.path(bx(a + 18, 1045, b - a - 36, 8), '#ffffff'); s.path(bx(a + 22, 1053, b - a - 44, 13), W3)
            d = ''.join(f'M{a+30+i*36} 1038V1014H{a+30+i*36+24}V1031H{a+30+i*36+12}V1023' for i in range(int((b - a - 50) / 36))); s.path(d, stroke='#c09fd8', sw=5, cap='butt')
        # square panels with a wreath, ribbons and two crossed branches
        for x in (263, 1311):
            s.path(bx(x - 94, 622, 188, 320), '#ffffff'); s.path(bx(x - 86, 630, 172, 304), '#e6d0ea'); s.path(f'M{x-86} 630H{x+86}V640H{x-76}V934H{x-86}Z', W4, opacity=.75)
            for sx in (-1, 1):
                s.path(f'M{x-sx*62} 924Q{x+sx*6} 880 {x+sx*66} 846', stroke='#fffaf0', sw=9); s.path(''.join(f'M{f1(x+sx*(-44+i*24))} {f1(912-i*15)}q{sx*3} -18 {sx*20} -21q-1 16 {-sx*20} 21ZM{f1(x+sx*(-44+i*24))} {f1(912-i*15)}q{sx*16} 8 {sx*26} -3q-13 -10 {-sx*26} 3Z' for i in range(5)), '#fffaf0')
                s.path(f'M{x} 674Q{x+sx*34} 640 {x+sx*66} 658Q{x+sx*52} 676 {x+sx*70} 700Q{x+sx*34} 706 {x} 678Z', '#fffaf0'); s.path(f'M{x+sx*8} 676Q{x+sx*34} 660 {x+sx*52} 664', stroke=W3, sw=5)
            s.circle(x + 5, 797, 73, W4, opacity=.6); s.circle(x, 790, 72, '#fffaf0'); s.circle(x, 790, 60, 'none', stroke=W3, sw=12); s.path(f'M{x-60} 790a60 60 0 1 1 120 0a60 60 0 1 1 -120 0', stroke='#fffdf6', sw=9, dash='10 9', cap='butt'); s.circle(x, 790, 42, W3); s.path(''.join(ball(x + 21 * math.cos(q * math.pi / 3), 790 + 21 * math.sin(q * math.pi / 3), 12.5) for q in range(6)), '#fffaf0'); s.circle(x, 790, 11, W3)
        # spandrels: a winged figure floats on each side of the arch
        for m in (1, -1):
            X = lambda v: A + (v - A) * m
            sp = f'M{X(404)} 606H{X(748)}A390 390 0 0 {0 if m > 0 else 1} {X(404)} 915Z'; s.path(sp, '#dcc2e6')
            s.path(f'M{X(404)} 606H{X(748)}V617H{X(415)}V905H{X(404)}Z', W4, opacity=.65)
            def leaf(x0, y0, x1, y1, w, c):
                L_ = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L_ * w, (x1 - x0) / L_ * w; mx, my = x0 + (x1 - x0) * .6, y0 + (y1 - y0) * .6
                s.path(f'M{f1(X(x0))} {f1(y0)}Q{f1(X(mx+nx))} {f1(my+ny)} {f1(X(x1))} {f1(y1)}Q{f1(X(mx-nx))} {f1(my-ny)} {f1(X(x0))} {f1(y0)}Z', c)
            for q, c in (((536, 656, 452, 624, 12), W2), ((534, 662, 430, 640, 14), '#fffaf0'), ((530, 668, 422, 666, 14), W2), ((524, 674, 420, 694, 14), '#fffaf0'), ((516, 680, 422, 724, 13), W2), ((506, 688, 424, 752, 12), '#fffaf0')): leaf(*q, c)
            s.path(f'M{X(560)} 634C{X(540)} 640 {X(512)} 664 {X(482)} 696C{X(450)} 730 {X(430)} 768 {X(418)} 838C{X(436)} 818 {X(446)} 796 {X(464)} 768C{X(492)} 730 {X(532)} 694 {X(572)} 668C{X(584)} 656 {X(578)} 632 {X(560)} 634Z', '#fffaf0')
            s.path(f'M{X(548)} 668C{X(510)} 694 {X(468)} 740 {X(438)} 796', stroke=W3, sw=6); s.path(f'M{X(568)} 648Q{X(600)} 640 {X(630)} 624', stroke='#fffaf0', sw=12); s.circle(X(571), 631, 13, '#fffaf0')
        # moulded ring around the opening
        def ring(rad_, c, sw, dash=None): s.path(f'M{A-rad_} {S}A{rad_} {rad_} 0 0 1 {A+rad_} {S}', stroke=c, sw=sw, dash=dash, cap='butt')
        ring(364, '#f7e9f0', 60); ring(389, '#ffffff', 10); ring(380, W3, 8); ring(371, W4, 9, '7 7'); ring(352, W3, 5); ring(339, '#ffffff', 9)
        # architrave, frieze with rings and leaves, dentils
        s.path(bx(124, 526, 1332, 76), wall); s.path(bx(124, 526, 1332, 10), '#ffffff'); s.path(bx(124, 562, 1332, 6), W3); s.path(bx(124, 596, 1332, 12), W3)
        s.path(bx(135, 430, 1310, 97), '#e3cbe9'); s.path(bx(135, 430, 1310, 16), W4, opacity=.75)
        d = e = ''
        for x in (270, 440, 610, 962, 1134, 1306): d += ball(x, 485, 24)
        for x in (185, 355, 525, 1048, 1220, 1391): e += ''.join(f'M{x} 514Q{f1(x+dx*.35)} {f1(486-dy*.2)} {x+dx} {514-dy}' for dx, dy in ((-34, 20), (-22, 42), (0, 52), (22, 42), (34, 20)))
        s.path(e, stroke='#fffaf0', sw=10); s.path(d, stroke='#fffaf0', sw=13); s.path(d, stroke=W3, sw=6, dash='5 6', cap='butt')
        s.path('M108 398H1490L1462 434H128Z', '#8d6cbd'); s.path('M122 414H1470', stroke='#fffaf0', sw=24, dash='15 11', cap='butt'); s.path('M122 424H1470', stroke=W3, sw=5, dash='15 11', cap='butt')
        # the big cornice
        s.path('M58 350H1534L1490 400H108Z', '#b594d6'); s.path('M84 378H1512', stroke='#e6cfec', sw=12, dash='20 12', cap='butt'); s.path('M33 300H1560L1536 352H57Z', lin(33, 0, 1560, 0, [(0, '#ffe9b4', 1), (.3, '#fffdf6', 1), (1, '#efdcf2', 1)])); s.path('M33 300H1560L1557 309H36Z', '#ffffff'); s.path('M47 330H1546L1543 337H50Z', W3)
        # attic: long panel with worn letters, a garland on each side
        s.path('M112 302L140 262H1445L1475 302Z', '#e4cdea'); s.path(bx(140, 104, 1305, 160), wall); s.path(bx(392, 104, 828, 160), '#fffaf0'); s.path(bx(1220, 104, 14, 160), W4, opacity=.55)
        s.path(bx(414, 146, 750, 98), '#eddaec'); s.path('M414 146H1164V155H423V244H414Z', W4, opacity=.7)
        rr = random.Random(9); d = ''
        for y in (176, 201, 226):
            x = 442
            while x < 1130: w = rr.choice((24, 36, 48, 60)); w = min(w, 1140 - x); d += f'M{x} {y}h{w}'; x += w + 15
        s.path(d, stroke='#c5a7da', sw=9, dash='7 5', cap='butt')
        for x in (264, 1329):
            s.path(bx(x - 86, 150, 172, 94), '#e6d0ea'); s.path(f'M{x-86} 150H{x+86}V159H{x-77}V244H{x-86}Z', W4, opacity=.7)
            s.path(f'M{x-66} 178Q{x} 262 {x+66} 178', stroke='#fffaf0', sw=20); s.path(f'M{x-66} 178Q{x} 262 {x+66} 178', stroke=W3, sw=9, dash='7 9', cap='butt'); s.path(f'M{x-68} 172v46M{x+68} 172v46', stroke='#fffaf0', sw=12)
        s.path('M140 106H1445V120H140Z', W3); s.path('M112 78H1478L1450 108H140Z', wall); s.path('M112 78H1478L1475 86H115Z', '#ffffff'); s.path('M368 62H1242L1222 108H390Z', '#fffdf5'); s.path('M368 62H1242L1238 71H372Z', '#ffffff'); s.path('M378 88H1232L1228 95H381Z', W3); s.path('M390 108H1222V118H390Z', W4, opacity=.6)
        # keystone and eagle
        s.path('M748 528H834L822 662H760Z', '#c7a8dd'); s.path('M740 520H830L814 656H754Z', '#fffdf5'); s.path('M800 520H830L814 656H790Z', W3); s.path('M764 548Q786 566 806 548M766 600Q786 616 802 600', stroke=W3, sw=7); s.path('M734 512H838V526H734Z', '#ffffff')
        for m in (1, -1):
            X = lambda v: A + (v - A) * m
            s.path(f'M{X(796)} 424C{X(812)} 398 {X(838)} 384 {X(872)} 380C{X(896)} 378 {X(914)} 382 {X(930)} 390C{X(922)} 398 {X(914)} 402 {X(904)} 404C{X(908)} 412 {X(904)} 418 {X(890)} 422C{X(894)} 432 {X(886)} 438 {X(874)} 440C{X(876)} 450 {X(868)} 456 {X(856)} 456C{X(858)} 468 {X(848)} 474 {X(836)} 474C{X(824)} 486 {X(810)} 486 {X(798)} 478Z', '#fffdf6' if m < 0 else '#efdcee')
            s.path(f'M{X(900)} 392Q{X(862)} 394 {X(828)} 422M{X(886)} 412Q{X(856)} 414 {X(830)} 438M{X(868)} 432Q{X(848)} 436 {X(828)} 452', stroke=W4, sw=5)
        s.path('M768 430C762 452 760 468 764 478Q772 494 788 500Q804 494 812 478C816 460 814 444 806 426C806 414 812 404 812 392C812 374 800 364 786 364C774 364 766 372 764 382L744 392Q748 402 764 400Q772 404 772 414Z', '#fffdf6')
        s.path('M800 368C808 372 812 380 812 392C812 404 806 414 806 426C814 444 816 460 812 478Q804 494 788 500Q802 470 796 432Q794 412 802 396Q806 382 800 368Z', '#dcc2e6'); s.path('M765 381L742 392Q747 403 765 401Q770 392 765 381Z', W4); s.circle(782, 382, 4, '#7a55ad'); s.path('M750 503H828', stroke='#fffaf0', sw=12)

def esb(x, y, k):
    """Empire State Building from the south, crown lit in violet; x = axis, y = ground, 560 units tall"""
    with s.at(x, y, k):
        c, lt, dk = '#7c3cb4', '#ffb07c', '#5d2a98'
        for hw, a, b in ((108, 0, 92), (86, 92, 132), (71, 132, 168), (54, 168, 404)): s.path(bx(-hw, -b, 2 * hw, b - a), c); s.path(bx(-hw, -b, hw * .16, b - a), lt); s.path(bx(hw * .5, -b, hw * .5, b - a), dk); s.path(bx(-hw, -b, 2 * hw, 3), '#e08ac8')
        s.path(''.join(f'M{v} -168V-398' for v in (-34, -22, -10, 2, 14, 26, 38, 47)) + ''.join(f'M{v} -4V-126' for v in (-94, -80, -66, -52, 58, 70, 82, 94)) + ''.join(f'M{v} -4V-160' for v in (-38, -24, -10, 4, 18, 32, 46)), stroke='#ffd884', sw=4.5, dash='5 6', cap='butt')
        s.path(bx(-46, -432, 92, 28) + bx(-37, -450, 74, 18), '#d596ff'); s.path(bx(10, -432, 36, 28) + bx(8, -450, 29, 18), '#a964ec'); s.path(''.join(f'M{v} -406v-24' for v in (-34, -22, -10, 4, 18, 32)), stroke='#fff0ff', sw=5, cap='butt')
        s.path('M-20 -450L-13 -470V-498H-8Q0 -516 8 -498H13V-470L20 -450Z', '#f3d8ff'); s.path('M4 -511Q8 -504 8 -498H13V-470L20 -450H4Z', '#b673f2'); s.path('M0 -508V-566', stroke='#ffffff', sw=5)

def view(clip, fl, fr, vx, vy):
    """Fifth Avenue and the Empire State Building, seen through the arch"""
    s.raw(f'<g clip-path="{clip}">')
    s.path(bx(480, 780, 620, 820), lin(0, 830, 0, 1330, [(0, '#b545b4', 1), (.3, '#ff7f78', 1), (.65, '#ffbf66', 1), (1, '#fff2bd', 1)]))
    s.path(bx(560, 1130, 90, 300) + bx(812, 1090, 60, 300) + bx(868, 1150, 80, 300), '#e36a9c')
    esb(748, 1420, .98)
    yl = lambda x, H: vy - H * (vx - x) / (vx - 544); yr = lambda x, H: vy - H * (x - vx) / (1013 - vx)
    for x0, x1, H, c in ((668, 696, 240, '#94479f'), (632, 668, 330, '#76349f'), (588, 632, 236, '#8a3fa8'), (520, 588, 330, '#6a2f9c')):
        s.path(bx(x0 - 60, yl(x0, H), 60, 400), '#b45cb4'); s.path(bx(x0 - 60, yl(x0, H), 60, 5), '#f0a0c4')
        s.path(pg((x0, yl(x0, H)), (x1, yl(x1, H)), (x1, yl(x1, -190)), (x0, yl(x0, -190))), c)
        s.path(''.join(f'M{x0+6} {f1(yl(x0+6,h))}L{x1-3} {f1(yl(x1-3,h))}' for h in range(-110, H - 24, 44)), stroke='#ffd27a', sw=8, dash='6 7', cap='butt')
    for x0, x1, H, c in ((836, 812, 440, '#ffa765'), (866, 836, 350, '#f08a63'), (908, 866, 450, '#ffb066'), (962, 908, 350, '#f7965c'), (1060, 962, 440, '#ffbe6e')):
        s.path(bx(x0, yr(x0, H), 60, 400), '#e0709a'); s.path(bx(x0, yr(x0, H), 60, 5), '#ffc9a8')
        s.path(pg((x0, yr(x0, H)), (x1, yr(x1, H)), (x1, yr(x1, -190)), (x0, yr(x0, -190))), c)
        s.path(''.join(f'M{x0-6} {f1(yr(x0-6,h))}L{x1+3} {f1(yr(x1+3,h))}' for h in range(-110, H - 24, 44)), stroke='#9a4a9c', sw=8, dash='6 8', cap='butt')
    s.path(pg((vx, vy + 24), (560, 1440), (480, 1500), (480, 1600), (1080, 1600), (1080, 1500), (1000, 1470)), '#d9859a'); s.path(pg((vx, vy + 24), (640, 1560), (930, 1560)), '#8d4aa3'); s.path(pg((vx, vy + 40), (778, 1560), (792, 1560)), '#ffe08a')
    for x, y, r, c, l in ((556, 1420, 50, '#1f7f60', '#5fbf58'), (624, 1392, 33, '#2b9964', '#8fd05a'), (672, 1362, 21, '#2f8f63', '#8fcf55'), (988, 1424, 56, '#36a566', '#c9e667'), (908, 1390, 36, '#2b9964', '#b4e060'), (852, 1356, 22, '#4aa862', '#d3e868')):
        q = random.Random(x); s.path(f'M{x} {y}V{f1(y+r*2.1)}', stroke='#4a2375', sw=f1(r * .16)); s.path(scallop(x, y, r, r * .9, 9, q), c); s.path(scallop(x - r * .2, y - r * .24, r * .62, r * .5, 7, q), l)
    for x, y, k in ((690, 1512, 1), (872, 1530, 1.15)):                                                       # two yellow cabs waiting
        with s.at(x, y, k):
            s.path('M-40 0V-26Q-38 -36 -26 -38L-18 -60H18L26 -38Q38 -36 40 -26V0Z', '#ffc21f'); s.path('M18 -60L26 -38Q38 -36 40 -26V0H16V-60Z', '#f09a12'); s.path('M-20 -40L-14 -55H14L20 -40Z', '#4a2a86'); s.path(bx(-9, -69, 18, 9), '#fff6cf'); s.path(bx(-36, -6, 14, 14) + bx(22, -6, 14, 14), '#2a1446'); s.circle(-28, -20, 6, '#fffbe0'); s.circle(28, -20, 6, '#fffbe0'); s.path(bx(-14, -22, 28, 8), '#7a4a10')
    s.raw('</g>')

# ------------------------------------------------------------------ Manhattan behind the park
def slab(x, w, top, c, lit, n=0, seed=0, side=8, base=1500, win='#ffcf7a'):
    s.path(bx(x, top, w, base - top), c); s.path(bx(x, top, side, base - top), lit)
    r = random.Random(f'{seed}{x}'); d = ''
    for i in range(n):
        q = side + 7 + i * (w - side - 14) / max(1, n - 1) if n > 1 else w / 2
        for y in range(int(top) + 14, int(base) - 20, 15):
            if r.random() < .42: d += f'M{f1(x+q)} {y}v7'
    if d: s.path(d, stroke=win, sw=5, cap='butt')
def onefifth(x, y):
    """One Fifth Avenue: a stepped brick tower just behind the arch"""
    c, dk, lt = '#4c2080', '#38155f', '#c9579f'
    tiers = ((92, 0, 196, 9), (76, 196, 342, 7), (58, 342, 412, 5), (40, 412, 470, 3))
    for hw, a, b, n in tiers:
        s.path(bx(x - hw, y - b, 2 * hw, b - a), c); s.path(bx(x + hw * .52, y - b, hw * .48, b - a), dk); s.path(bx(x - hw, y - b, 9, b - a), lt); s.path(''.join(f'M{f1(x-hw+16+i*(2*hw-26)/(n-1))} {y-a}V{y-b+8}' for i in range(n)), stroke='#6a35a2', sw=4, cap='butt'); s.path(bx(x - hw - 3, y - b - 3, 2 * hw + 6, 6), '#e27fb4')
        for q in (-hw, hw - 9): s.path(f'M{x+q} {y-b-3}v-14l4.5 -8l4.5 8v14Z', '#e27fb4' if q < 0 else '#6a35a2')
    r = random.Random(12); d = ''
    for hw, a, b, n in tiers[:3]:
        for i in range(n - 1):
            for yy in range(a + 12, b - 8, 15):
                if r.random() < .5: d += f'M{f1(x-hw+16+(i+.5)*(2*hw-26)/(n-1))} {y-yy}v-8'
    s.path(d, stroke='#ffcf74', sw=6, cap='butt')
    s.path(''.join(f'M{x+q} {y-418}v-32q0 -8 6 -8t6 8v32Z' for q in (-24, -6, 12)), '#ffd98a'); s.path(f'M{x-26} {y-470}V{y-500}L{x-16} {y-514}H{x+16}L{x+26} {y-500}V{y-470}Z', c); s.path(f'M{x+6} {y-470}V{y-514}H{x+16}L{x+26} {y-500}V{y-470}Z', dk); s.path(f'M{x-26} {y-470}V{y-500}L{x-16} {y-514}h8l-8 14v30Z', lt); s.path(bx(x - 12, y - 534, 24, 20), '#6a35a2'); s.path(bx(x - 12, y - 534, 6, 20), '#e27fb4'); s.path(f'M{x-14} {y-534}L{x} {y-548}L{x+14} {y-534}Z', '#e27fb4')
def tank(x, y, k=1):
    """rooftop water tank"""
    with s.at(x, y, k):
        s.path('M-14 0L-10 -24M14 0L10 -24M-13 -4L11 -22M13 -4L-11 -22', stroke='#3a1566', sw=3.4); s.path('M-19 -24H19V-56H-19Z', '#a4557e'); s.path('M4 -24H19V-56H4Z', '#743a72'); s.path('M-19 -56h6v32h-6Z', '#ff9f78'); s.path('M-19 -34H19M-19 -46H19', stroke='#5a2562', sw=2.4); s.path('M-23 -56L0 -74L23 -56Z', '#5a2562'); s.path('M-23 -56L0 -74L4 -56Z', '#8a3f7c')
slab(436, 40, 1236, '#a84aae', '#ff9d86', 2, 1); slab(470, 60, 1302, '#8a3aa6', '#f0828e', 4, 2); slab(1122, 72, 1262, '#a84aae', '#ff9d86', 4, 3); tank(1164, 1262, 1.05); slab(1370, 60, 1268, '#8a3aa6', '#f0828e')
onefifth(1292, 1490); slab(1160, 54, 1376, '#6a2b94', '#d8609c', 3, 6)

# ------------------------------------------------------------------ the row of old brick houses on the north side
def house(x, w, y, door, brick, dcol, seed):
    """x = left edge, y = ground, door = bay with the white doorway"""
    r = random.Random(seed); bay = [w * (i + .5) / 3 for i in range(3)]; H = 214
    s.path(bx(x, y - H, w, H), brick); r_ = ''
    for _ in range(46): r_ += f'M{f1(x+r.uniform(2,w-14))} {f1(y-24-7*int(r.uniform(0,24)))}h{r.choice((7,10,12))}'
    s.path(r_, stroke=darken(brick, .2), sw=2, cap='butt', opacity=.7)
    s.path(bx(x, y - 28, w, 28), '#f1d3cf'); s.path(bx(x, y - 30, w, 4), '#fff6ec')
    fr = lit = dk = mu = lin_ = ''
    for f, (a, h) in enumerate(((194, 30), (152, 42), (96, 54))):
        for i, b in enumerate(bay):
            if f == 2 and i == door: continue
            X = x + b; fr += bx(X - 14, y - a, 28, h); lin_ += bx(X - 17, y - a - 6, 34, 7) + bx(X - 16, y - a + h, 32, 4)
            if r.random() < .68: lit += bx(X - 11, y - a + 3, 22, h - 6)
            else: dk += bx(X - 11, y - a + 3, 22, h - 6)
            mu += f'M{f1(X)} {y-a+3}v{h-6}M{f1(X-11)} {f1(y-a+h/2)}h22'
    s.path(lin_, '#fff6ec'); s.path(fr, '#fffaf2'); s.path(lit, '#ffd873'); s.path(dk, '#4b3a9c'); s.path(mu, stroke='#fff3dc', sw=2, cap='butt')
    s.path(bx(x, y - H - 26, w, 28), '#fff3ea'); s.path(bx(x - 2, y - H - 34, w + 4, 9), '#ffffff'); s.path(bx(x, y - H - 25, w, 4), '#d9b6d4'); s.path(''.join(bx(x + b - 10, y - H - 18, 20, 12) for b in bay), '#5b46ab'); s.path(bx(x, y - H + 2, w, 5), darken(brick, .3))
    X = x + bay[door]                                                                                        # doorway with two columns, a lamp and marble steps
    s.path(bx(X - 27, y - 100, 54, 72), '#e8cfe0'); s.path(bx(X - 13, y - 82, 26, 54), dcol); s.path(bx(X - 13, y - 90, 26, 9), '#ffe08a'); s.path(f'M{f1(X)} {y-78}v46', stroke=darken(dcol, .35), sw=2); s.circle(X + 5, y - 54, 2, '#ffd873')
    for q in (-25, 16): s.path(bx(X + q, y - 92, 9, 64), '#fffdf6'); s.path(bx(X + q + 6, y - 92, 3, 64), '#cfb3dc')
    s.path(bx(X - 31, y - 104, 62, 13), '#ffffff'); s.path(bx(X - 31, y - 92, 62, 3), '#cfb3dc'); s.path(f'M{f1(X-24)} {y-28}H{f1(X+24)}V{y-19}H{f1(X+29)}V{y-10}H{f1(X+34)}V{y}H{f1(X-34)}V{y-10}H{f1(X-29)}V{y-19}H{f1(X-24)}Z', '#fffaf2'); s.path(f'M{f1(X-24)} {y-19}H{f1(X+24)}M{f1(X-29)} {y-10}H{f1(X+29)}', stroke='#d9b6d4', sw=2.4)
    s.path(bx(x + w - 3, y - H, 3, H - 28), darken(brick, .3))
def chimney(x, y): s.path(bx(x, y - 34, 26, 36), '#a83440'); s.path(bx(x + 17, y - 34, 9, 36), '#7c2440'); s.path(bx(x - 3, y - 38, 32, 6), '#f7dcd0'); s.path(bx(x + 3, y - 47, 6, 10) + bx(x + 15, y - 47, 6, 10), '#e07a50')
RY = 1668
for x in (38, 206, 374, 1174, 1342): chimney(x, RY - 246)
house(-132, 168, RY, 0, '#c23f43', '#5a2ea6', 7); house(36, 168, RY, 2, '#b93a46', '#2f7f72', 1); house(204, 168, RY, 0, '#d14b41', '#5a2ea6', 2); house(372, 168, RY, 0, '#c23f43', '#1f6d8a', 3)
house(1006, 168, RY, 0, '#c23f43', '#2f7f72', 4); house(1174, 168, RY, 0, '#d14b41', '#2b3f94', 5); house(1342, 168, RY, 0, '#bb3b45', '#7a1f4a', 6)

# ------------------------------------------------------------------ the red sandstone library
def library(x, top, base):
    f = .88; q = lambda X, Y: (VX + (X - VX) * f, VY + (Y - VY) * f); a, b = q(x, top), q(x, base)
    c, dk, lt, slit = '#c9525a', '#93304f', '#ff9a72', '#5b1d49'
    s.path(pg((x, top), a, b, (x, base)), lt); n = 9; d = e = g = ''
    for i in range(n):
        for t0, t1, o in ((i / n + .02, i / n + .052, 0), (i / n + .035, (i + 1) / n - .012, 1)):
            A_, B_ = x + (a[0] - x) * t0, x + (a[0] - x) * t1; y0 = lambda X, off: top + off + (a[1] - top) * (x - X) / (x - a[0]); yb = lambda X: base + (b[1] - base) * (x - X) / (x - a[0])
            if o == 0: d += pg((A_, y0(A_, 40)), (B_, y0(B_, 40)), (B_, yb(B_)), (A_, yb(A_)))
            else: e += pg((A_, y0(A_, 18)), (B_, y0(B_, 18)), (B_, y0(B_, 36)), (A_, y0(A_, 36)))
    s.path(d, '#d9654f'); s.path(e, '#8c2f55')
    s.path(bx(x, top, 1740 - x, base - top), c); r = random.Random(3); d = e = g = h = k = ''
    for i in range(7):
        X = x + 12 + i * 42; bh = base - top - 46; d += bx(X, top + 46, 11, bh); e += bx(X + 24, top + 46, 5, bh); g += bx(X + 3, top + 16, 14, 24) + bx(X + 21, top + 16, 14, 24); h += bx(X + 11, top + 46, 5, bh)
        for j in range(24):
            if r.random() < .5 and top + 72 + j * 16 < base: k += bx(X + 2, top + 56 + j * 16, 7, 11)
    s.path(d, slit); s.path(e, '#a93d55'); s.path(h, '#ea7a68'); s.path(g, slit); s.path(k, '#ffcf74'); s.path(bx(x, top, 1740 - x, 9), '#ef8672'); s.path(bx(x, top + 42, 1740 - x, 5), '#a93d55'); s.path(bx(x, top, 6, base - top), '#ffb288')
library(1478, 1168, 1668)

# ------------------------------------------------------------------ the park floor
FX, FY, FA, FB = 830, 1784, 336, 55                                                                          # fountain: centre and half axes of the rim
s.path(bx(-2, RY - 2, 1704, 30), '#8a58b4'); s.path(bx(-2, RY - 2, 1704, 7), '#d9a6cf'); s.path(bx(-2, RY + 24, 1704, 600), lin(0, 1690, 0, 1960, [(0, '#7fcb52', 1), (.5, '#3fae62', 1), (1, '#1f8a62', 1)]))
PAVE = lin(0, 1690, 0, 1960, [(0, '#ffe7ac', 1), (.45, '#ffd08c', 1), (1, '#ffb277', 1)])
s.path(pg((AX - 330, 1690), (AX + 330, 1690), (AX + 560, 1800), (AX - 560, 1800)), PAVE); s.path(ell(AX, 1822, 652, 136), PAVE)
d = ''
for i in range(16):                                                                                          # pale stone spokes run out from the fountain
    a = 2 * math.pi * (i + .5) / 16
    for q in (a - .02, a + .02): d += ('M' if q < a else 'L') + f'{f1(FX+FA*1.1*math.cos(q))} {f1(FY+6+FB*1.25*math.sin(q))}L{f1(AX+652*math.cos(q))} {f1(1822+136*math.sin(q))}' if q < a else f'L{f1(AX+652*math.cos(q))} {f1(1822+136*math.sin(q))}L{f1(FX+FA*1.1*math.cos(q))} {f1(FY+6+FB*1.25*math.sin(q))}Z'
s.path(d, '#fff0cc', opacity=.8)
s.raw(f'<path d="{ell(AX,1808,520,103)}{ell(AX,1806,486,96)}" fill="#fff0cc" fill-rule="evenodd" opacity=".85"/>'); s.path(ell(AX, 1822, 652, 136), stroke='#fff0cc', sw=9)

s.raw(f'<g transform="translate(366 {RY+20})">'); s.path('M-58 0V-15Q-57 -22 -46 -24L-34 -25L-22 -42Q-20 -45 -14 -45H16Q21 -45 24 -42L38 -25L52 -22Q58 -20 58 -12V0Z', '#ffc21f'); s.path('M-58 -9H58V0H-58Z', '#ee9416'); s.path('M-29 -26L-18 -40H-2V-26ZM3 -26V-40H15L29 -26Z', '#4a2a86'); s.path(bx(-9, -53, 18, 8), '#fff6cf'); s.circle(-34, 0, 11, '#2a1248'); s.circle(35, 0, 11, '#2a1248'); s.circle(-34, 0, 4.5, '#d9c4e6'); s.circle(35, 0, 4.5, '#d9c4e6'); s.raw('</g>')
r = random.Random(14); d = e = ''                                                                            # clipped hedge between street and lawn
for x0, x1 in ((-10, 500), (1160, 1710)):
    x = x0; d += f'M{x0} {RY+34}V{RY+12}'
    while x < x1: w = r.uniform(20, 34); d += f'q{f1(w/2)} {f1(-r.uniform(8,15))} {f1(w)} 0'; e += f'M{f1(x+w*.2)} {f1(RY+10)}q{f1(w*.25)} -6 {f1(w*.5)} -1'; x += w
    d += f'V{RY+34}Z'
s.path(d, '#1c7f5c'); s.path(e, stroke='#7fd062', sw=5); s.path(f'M-10 {RY+33}H520M1140 {RY+33}H1710', stroke='#10584e', sw=5, cap='butt')

arch()

# ------------------------------------------------------------------ trees
def limb(p, w, c, cl=None):
    """tapering branch through points p with widths w"""
    L_, R_ = [], []
    for i, (x, y) in enumerate(p):
        (x0, y0), (x1, y1) = p[max(0, i - 1)], p[min(len(p) - 1, i + 1)]; h = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / h, (x1 - x0) / h; q = w[i] / 2; L_.append((x + nx * q, y + ny * q)); R_.append((x - nx * q, y - ny * q))
    s.path(sm(L_)[0:] + 'L' + sm(R_[::-1])[1:] + 'Z', c)
    if cl: s.path(sm([(a * .62 + b * .38, e * .62 + f * .38) for (a, e), (b, f) in zip(L_, R_)]), stroke=cl, sw=max(3, w[0] * .12))

def elm(x, y):
    """the old English elm of Washington Square; x,y = foot of the trunk"""
    b0, b1, b2, b3 = '#3b1d52', '#5b3167', '#8a5078', '#f0a06a'
    for q in ((x - 160, 1240, 150, 110), (x + 60, 1180, 190, 130), (x + 190, 1290, 150, 100), (x - 60, 1330, 190, 96)): leafmass(*q, E0, 1, 15, 11)
    s.path(ell(x + 70, y + 8, 250, 25), '#3a1466', opacity=.32)
    Y = lambda v: y - v
    s.path(f'M{x-132} {Y(-12)}C{x-80} {Y(6)} {x-58} {Y(50)} {x-54} {Y(110)}C{x-46} {Y(210)} {x-50} {Y(330)} {x-56} {Y(400)}C{x-64} {Y(470)} {x-130} {Y(560)} {x-214} {Y(616)}L{x-204} {Y(640)}C{x-120} {Y(600)} {x-66} {Y(546)} {x-34} {Y(486)}C{x-14} {Y(560)} {x-12} {Y(620)} {x-16} {Y(720)}H{x+12}C{x+10} {Y(620)} {x+14} {Y(560)} {x+30} {Y(488)}C{x+66} {Y(560)} {x+120} {Y(610)} {x+206} {Y(652)}L{x+214} {Y(630)}C{x+140} {Y(580)} {x+84} {Y(490)} {x+66} {Y(400)}C{x+56} {Y(300)} {x+54} {Y(200)} {x+60} {Y(110)}C{x+66} {Y(54)} {x+96} {Y(10)} {x+146} {Y(-10)}C{x+100} {Y(-16)} {x+74} {Y(-2)} {x+48} {Y(8)}C{x+36} {Y(-14)} {x+22} {Y(-24)} {x+2} {Y(-24)}C{x-14} {Y(-22)} {x-20} {Y(-4)} {x-34} {Y(4)}C{x-60} {Y(-10)} {x-94} {Y(-18)} {x-132} {Y(-12)}Z', b1)
    s.path(f'M{x+30} {Y(488)}C{x+66} {Y(560)} {x+120} {Y(610)} {x+206} {Y(652)}L{x+214} {Y(630)}C{x+140} {Y(580)} {x+84} {Y(490)} {x+66} {Y(400)}C{x+56} {Y(300)} {x+54} {Y(200)} {x+60} {Y(110)}C{x+66} {Y(54)} {x+96} {Y(10)} {x+146} {Y(-10)}C{x+100} {Y(-16)} {x+74} {Y(-2)} {x+48} {Y(8)}C{x+36} {Y(-14)} {x+22} {Y(-24)} {x+2} {Y(-24)}C{x+24} {Y(60)} {x+18} {Y(240)} {x+14} {Y(360)}C{x+14} {Y(410)} {x+20} {Y(450)} {x+30} {Y(488)}Z', b0)
    s.path(f'M{x-214} {Y(616)}C{x-130} {Y(560)} {x-64} {Y(470)} {x-56} {Y(400)}C{x-50} {Y(330)} {x-46} {Y(210)} {x-54} {Y(110)}C{x-58} {Y(50)} {x-80} {Y(6)} {x-132} {Y(-12)}C{x-84} {Y(-6)} {x-52} {Y(22)} {x-42} {Y(90)}C{x-34} {Y(200)} {x-38} {Y(330)} {x-44} {Y(400)}C{x-54} {Y(470)} {x-120} {Y(566)} {x-214} {Y(616)}Z', b3)
    r = random.Random(21); d = e = ''
    for i, X in enumerate((-30, -19, -7, 4, 27, 37, 48)):                                                    # deep furrows in the bark, column by column
        yy = y - 84 - (i % 3) * 26
        while yy > y - 430:
            h = r.uniform(40, 86)
            if not (x + X > x - 14 and abs(yy - h / 2 - (y - 214)) < 52 + h / 2 and X < 40): 
                g = f'M{x+X} {f1(yy)}q{f1(r.uniform(-5,5))} {f1(-h*.3)} {f1(r.uniform(-2,2))} {f1(-h*.55)}t{f1(r.uniform(-3,3))} {f1(-h*.45)}'
                if X < 5 and i % 2 == 0: e += g
                else: d += g
            yy -= h + r.uniform(18, 34)
    s.path(d, stroke='#2b1240', sw=5); s.path(e, stroke='#81507f', sw=5); s.path(f'M{x-100} {y+4}Q{x-52} {y-14} {x-30} {y-70}M{x-8} {y+18}Q{x-6} {y-30} {x-2} {y-72}M{x+98} {y+2}Q{x+58} {y-16} {x+44} {y-70}', stroke='#2b1240', sw=5)
    s.path(ball(x + 14, y - 214, 13, 21), '#2b1240'); s.path(f'M{x-2} {y-220}a16 25 0 0 1 28 -12', stroke='#a8668a', sw=6)
    for i, q in enumerate(((x - 200, 1150, 118, 84), (x + 216, 1180, 100, 76), (x + 262, 1268, 84, 58), (x - 176, 1318, 112, 66), (x + 176, 1346, 104, 54))): leafmass(*q, E1, 2, 13, 10)
    for q in ((x - 96, 1070, 124, 82), (x + 46, 1048, 130, 74), (x + 158, 1096, 110, 74), (x - 40, 1172, 132, 78), (x + 96, 1206, 112, 66), (x - 120, 1256, 112, 64), (x + 20, 1312, 86, 40)): leafmass(*q, E2 if q[1] < 1180 else E1, 3, 14, 10)

def cherry(x, y, h, r_, seed, c=PK1, lean=0):
    """flowering cherry; x,y = foot, h = height of the trunk, r_ = radius of the crown"""
    cx, cy = x + lean, y - h - r_ * .45
    s.path(ell(x + r_ * .5, y + 2, r_ * .95, r_ * .11), '#3a1466', opacity=.28)
    limb([(x, y + 3), (x + lean * .3, y - h * .5), (x + lean * .7, y - h - r_ * .2)], [r_ * .2, r_ * .13, r_ * .09], '#4a1f52', '#8a4a78'); limb([(x + lean * .3, y - h * .55), (x + lean * .4 + r_ * .3, y - h - r_ * .2)], [r_ * .11, r_ * .05], '#4a1f52'); limb([(x + lean * .3, y - h * .5), (x + lean * .4 - r_ * .3, y - h - r_ * .15)], [r_ * .1, r_ * .05], '#4a1f52')
    for dx, dy, a, b, cc in ((.42, .12, .62, .46, PK0), (-.44, .10, .60, .46, c), (.34, -.34, .60, .46, c), (-.2, -.42, .66, .48, c), (0, .10, .60, .40, c)): leafmass(cx + dx * r_, cy + dy * r_, a * r_, b * r_, cc, seed, 11, max(4.5, r_ * .055), .8)

cherry(482, 1722, 46, 58, 1); cherry(1446, 1752, 70, 104, 2, lean=-6); cherry(1612, 1790, 104, 150, 3, lean=10)

# ------------------------------------------------------------------ the fountain
def fountain():
    a, b = FA + 28, FB + 11
    s.path(ell(FX + 26, FY + 26, a + 26, b + 8), '#c9698a', opacity=.35)
    s.path(f'M{FX-a} {FY}A{a} {b} 0 0 0 {FX+a} {FY}V{FY+24}A{a} {b} 0 0 1 {FX-a} {FY+24}Z', lin(FX - a, 0, FX + a, 0, [(0, '#ffdca0', 1), (.35, '#f3b8a8', 1), (1, '#9a6cb8', 1)]))
    s.path(f'M{FX-a} {FY+12}A{a} {b} 0 0 0 {FX+a} {FY+12}', stroke='#a8709f', sw=2.5, opacity=.6)
    s.path(ell(FX, FY, a, b), '#fff6e0'); s.path(ell(FX, FY + 1, a - 17, b - 6.5), '#a77cc2'); s.path(ell(FX, FY + 9, a - 26, b - 10), '#e2c3dc'); s.path(ell(FX, FY + 11, a - 36, b - 13), '#a77cc2')
    wa, wb, wy = a - 42, b - 16, FY + 17; s.path(ell(FX, wy, wa, wb), lin(FX - wa, 0, FX + wa, 0, [(0, '#2fd6c6', 1), (.5, '#14b3bf', 1), (1, '#1a93c4', 1)]))
    cp = s.clip(f'<path d="{ell(FX, wy, wa, wb)}"/>'); s.raw(f'<g clip-path="{cp}">')
    for k in (.30, .52, .76): s.path(ell(FX, wy, wa * k, wb * k), stroke='#a8fff0', sw=3, opacity=.6)
    r = random.Random(2); s.path(''.join(f'M{f1(FX+r.uniform(-wa,wa))} {f1(wy+r.uniform(-wb,wb))}h{f1(r.uniform(16,46))}' for _ in range(34)), stroke='#8ff5e4', sw=3, opacity=.8); s.path(''.join(f'M{f1(FX+r.gauss(-40,120))} {f1(wy+r.uniform(-wb,wb))}h{f1(r.uniform(14,44))}' for _ in range(30)), stroke='#ffe27a', sw=3.6)
    s.raw('</g>')
    # small jets from the rim, then the tall one
    for t_ in (200, 222, 318, 340, 20, 45, 135, 160):
        X, Y_ = FX + wa * .93 * math.cos(math.radians(t_)), wy + wb * .93 * math.sin(math.radians(t_)); s.path(f'M{f1(X)} {f1(Y_)}Q{f1(X+(FX-X)*.34)} {f1(Y_-66)} {f1(X+(FX-X)*.62)} {f1(wy+(Y_-wy)*.4)}', stroke='#eafffb', sw=4, opacity=.9)
    for m in (-1, 1):
        for w, h, c, q in ((78, 112, '#d9fbf6', 4), (60, 138, '#ffffff', 4.5), (43, 152, '#c4f5f0', 4.5), (27, 162, '#ffffff', 5), (13, 160, '#c4f5f0', 5)): s.path(f'M{FX+m*3} {wy-h+14}C{f1(FX+m*w*.45)} {wy-h-12} {f1(FX+m*w*.95)} {f1(wy-h*.6)} {f1(FX+m*w*1.1)} {wy-3}', stroke=c, sw=q)
    s.path(ell(FX, wy, 92, 9), '#d9fbf6', opacity=.8); s.path(ell(FX, wy, 52, 8), '#ffffff')
    s.path(f'M{FX-9} {wy+2}C{FX-7} {wy-60} {FX-7} {wy-110} {FX-11} {wy-146}H{FX+11}C{FX+7} {wy-110} {FX+7} {wy-60} {FX+9} {wy+2}Z', '#ffffff'); s.path(f'M{FX+2} {wy+2}C{FX+2} {wy-60} {FX+3} {wy-110} {FX+4} {wy-146}H{FX+11}C{FX+7} {wy-110} {FX+7} {wy-60} {FX+9} {wy+2}Z', '#a9ece8')
    s.path(''.join(ball(FX + dx, wy + dy, q) for dx, dy, q in ((2, -150, 14), (12, -160, 11), (17, -146, 9), (4, -172, 9), (20, -170, 5), (-24, -166, 4), (27, -154, 4))), '#a9ece8'); s.path(''.join(ball(FX + dx, wy + dy, q) for dx, dy, q in ((-5, -152, 14), (-14, -146, 10), (-10, -163, 11), (0, -174, 8), (5, -160, 10), (-20, -156, 6), (-14, -180, 4), (9, -184, 3.4))), '#ffffff')
fountain()

# ------------------------------------------------------------------ park lamps
def lamp(x, y, h):
    k = h / 200; c, l = '#2a1248', '#6b46a0'
    with s.at(x, y, k):
        s.circle(0, -176, 62, '#ffd873', opacity=.16); s.circle(0, -176, 40, '#ffe08a', opacity=.26)
        s.path('M-13 0L-11 -12H-8L-6 -34H-4V-150H4V-34H6L8 -12H11L13 0Z', c); s.path('M-9 -12H-6L-5 -34H-3V-150H-1V-34L-2 0H-11Z', l); s.path(bx(-9, -38, 18, 5) + bx(-7, -152, 14, 6), c)
        s.path('M-9 -152L-17 -186H17L9 -152Z', '#fff3bd'); s.path('M2 -152V-186H17L9 -152Z', '#ffc94f'); s.path('M-9 -152L-17 -186M9 -152L17 -186M0 -152V-186', stroke=c, sw=2.6); s.path('M-22 -185L-8 -199H8L22 -185Z', c); s.path('M-22 -185L-8 -199H-2L-12 -185Z', l); s.circle(0, -202, 4, c)
SKN = ('#8d5a3b', '#f1c19b', '#c68642', '#5c3a26', '#e0a47c')
POSE = {'stand': (((-10, -76), (-15, -60), (-11, -45)), ((10, -76), (15, -60), (11, -45)), ((-4, -47), (-5, -22), (-6, -2)), ((4, -47), (5, -22), (6, -2))),
        'walk': (((-9, -76), (-18, -62), (-13, -48)), ((9, -76), (15, -61), (21, -51)), ((-2, -47), (-9, -25), (-18, -4)), ((3, -47), (11, -26), (12, -2))),
        'cheer': (((-10, -77), (-21, -90), (-17, -108)), ((10, -77), (21, -92), (19, -112)), ((-4, -47), (-7, -22), (-9, -2)), ((4, -47), (7, -22), (9, -2))),
        'photo': (((-9, -76), (-3, -62), (13, -77)), ((10, -76), (20, -66), (16, -80)), ((-4, -47), (-6, -22), (-7, -2)), ((4, -47), (6, -22), (7, -2))),
        'hug': (((-10, -76), (-20, -70), (-27, -78)), ((10, -76), (15, -60), (11, -45)), ((-4, -47), (-5, -22), (-6, -2)), ((4, -47), (5, -22), (6, -2)))}
def person(x, y, h, sk, hair, top, leg, pose='stand', hs='short', flip=False, gown=None):
    """small park visitor, h = height in units"""
    a1, a2, l1, l2 = POSE[pose]; L_ = lambda q: 'M' + ' '.join(f'{u_} {v}' for u_, v in q[:1]) + 'Q' + ' '.join(f'{u_} {v}' for u_, v in q[1:])
    with s.at(x, y, h / 100, 0, flip):
        s.path(ell(8, 1, 22, 4), '#8c3f86', opacity=.4); s.path(L_(a1), stroke=darken(gown or top, .18), sw=8 if not gown else 11); s.circle(*a1[2], 4, sk); s.path(L_(l1) + L_(l2), stroke=leg, sw=8.5); s.path(f'M{l1[2][0]-3} 0h9M{l2[2][0]-2} 0h9', stroke='#2a1248', sw=6)
        if gown: s.path('M-11 -78Q0 -85 11 -78L20 -15Q0 -8 -20 -15Z', gown); s.path('M3 -82Q8 -81 11 -78L20 -15Q12 -12 5 -11.5Z', darken(gown, .22)); s.path('M-5 -81L0 -66L5 -81', stroke='#ffe08a', sw=3.4)
        else: s.path('M-11 -76Q-11 -82 0 -82Q11 -82 11 -76L10 -44H-10Z', top); s.path('M4 -82Q11 -81 11 -76L10 -44H4Z', darken(top, .2))
        if hs == 'afro': s.circle(0, -93, 13, hair)
        if hs == 'long': s.path('M-10 -92Q-12 -74 -8 -70H8Q12 -74 10 -92Z', hair)
        s.path('M-3 -84H3V-78H-3Z', darken(sk, .15)); s.circle(0, -91, 8.6, sk)
        if hs != 'afro': s.path('M-9.4 -90Q-11 -101 0 -102Q11 -101 9.4 -90Q6 -95 -1 -96Q-6 -95 -9.4 -90Z', hair)
        if hs == 'bun': s.circle(0, -104, 5, hair)
        s.path(L_(a2), stroke=gown or top, sw=8 if not gown else 11); s.circle(*a2[2], 4, sk)
        if pose == 'walk': s.path('M4.4 -90h.1', stroke='#2a1248', sw=2.6); s.path('M2.4 -86.4q2 1.6 4 .4', stroke='#2a1248', sw=1.6)
        else: s.path('M-3.4 -90h.1M3.4 -90h.1', stroke='#2a1248', sw=2.6); s.path('M-2.8 -86.6q2.8 2.6 5.6 0', stroke='#2a1248', sw=1.6)
        if gown: s.path('M-14 -100L0 -106L14 -100L0 -94Z', '#4a1d9c'); s.path('M0 -100L10 -98V-90', stroke='#ffc94f', sw=2.4)
GOWN = '#7a35e6'
# in front of the marble: graduates in violet gowns, friends, a photographer
person(574, 1716, 60, SKN[1], '#6b2f1f', GOWN, '#2a1248', 'hug', 'long', gown=GOWN); person(606, 1718, 62, SKN[3], '#1c0f2e', GOWN, '#2a1248', 'stand', 'afro', gown=GOWN); person(638, 1715, 60, SKN[4], '#2b1640', GOWN, '#2a1248', 'cheer', 'short', gown=GOWN)
s.path('M661 1628L675 1621L689 1629L675 1637Z', '#4a1d9c'); s.path('M675 1629l9 9', stroke='#ffc94f', sw=2.6)
person(742, 1708, 50, SKN[2], '#2b1640', '#19b8a8', '#33307a', 'walk', 'short'); person(906, 1706, 48, SKN[1], '#c9572f', '#ff6f91', '#4a2a86', 'walk', 'long', flip=True)
person(1012, 1716, 60, SKN[0], '#1c0f2e', '#ffb52e', '#2f4ba8', 'stand', 'bun'); person(1040, 1717, 63, SKN[1], '#3a1f45', '#2f7fe0', '#3a1f45', 'hug', 'short')
person(1092, 1719, 58, SKN[4], '#5a2a1a', '#e8446a', '#2a1a5e', 'cheer', 'long')
lamp(316, 1782, 214); lamp(1150, 1748, 196)
elm(158, 1862)
def piano(x, y, k):
    """the grand piano that street musicians roll into the park"""
    b, lt, dk = '#33155c', '#7d57b8', '#1f0b3d'
    with s.at(x, y, k):
        s.path(ell(60, 3, 130, 11), '#7a2f6f', opacity=.45); s.path('M14 -40L18 -5H25L28 -40ZM126 -40L128 -5H135L139 -40ZM62 -40V-8H68V-40Z', dk); s.path(ball(21, -4, 4.5) + ball(131, -4, 4.5) + ball(65, -4, 4), '#ffc24d')
        s.path('M26 -62L34 -126Q38 -138 56 -137Q122 -134 152 -98Q162 -84 154 -60Z', b); s.path('M34 -66L42 -120Q46 -128 58 -127Q114 -124 142 -94Q150 -84 146 -66Z', '#ffb84a'); s.path('M34 -66L42 -120Q46 -128 58 -127Q76 -126 92 -121L62 -66Z', '#ffd98a'); s.path('M104 -62L88 -112', stroke=dk, sw=4)
        s.path('M-8 -66H42V-62H122Q156 -61 158 -48Q157 -38 142 -36H-8Z', b); s.path('M42 -62H122Q156 -61 158 -50Q120 -56 42 -56Z', lt); s.path('M-8 -42H146Q142 -36 134 -36H-8Z', dk); s.path(bx(-20, -58, 28, 6), '#fffaf0'); s.path('M-17 -56H6', stroke='#2a1248', sw=4, dash='2 3', cap='butt'); s.path(bx(-22, -52, 32, 8), b)
        s.path('M14 -66L10 -92L32 -94L36 -66Z', '#fff6e0'); s.path('M14 -86l15 -1M15 -79l15 -1M16 -72l12 -1', stroke='#a98ac8', sw=2)
        s.path('M-62 -34H-28V-28H-62ZM-58 -28L-61 0H-56L-53 -28ZM-37 -28L-34 0H-29L-32 -28Z', '#b06fd0')
        s.path('M-46 -36Q-26 -44 -18 -34L-16 -4', stroke='#2f4ba8', sw=11); s.path('M-19 0H-6', stroke=dk, sw=7); s.path('M-56 -36C-58 -58 -54 -74 -42 -78Q-28 -78 -28 -64L-32 -34Z', '#ff5f8f'); s.path('M-56 -36C-58 -58 -54 -74 -46 -77Q-50 -56 -46 -35Z', '#c93a78'); s.path('M-38 -70Q-26 -48 -9 -58', stroke='#ff8fb0', sw=8); s.circle(-8, -59, 4.6, SKN[0]); s.path('M-42 -80h8v8h-8Z', darken(SKN[0], .15)); s.circle(-36, -90, 10, SKN[0]); s.path('M-47 -88Q-50 -104 -36 -104Q-24 -103 -27 -94Q-36 -98 -40 -90Q-41 -84 -45 -82Z', '#1c0f2e'); s.path('M-47 -99Q-48 -114 -36 -114Q-26 -113 -26 -103Z', '#ffc24d'); s.path('M-50 -98L-20 -104', stroke='#e08a1f', sw=5)
piano(272, 1866, .82)
def reader(x, y, k, sk, hair, top, leg, item, flip=False):
    """student on the grass, legs stretched out"""
    with s.at(x, y, k, 0, flip):
        s.path(ell(14, 2, 62, 8), '#0f5a4a', opacity=.5); s.path('M-14 -10Q18 -40 34 -12L58 -5', stroke=leg, sw=14); s.path('M58 -10l3 9h10', stroke='#fff3e2', sw=8); s.path('M-26 0C-34 -26 -30 -52 -14 -56Q2 -54 4 -40L0 0Z', top); s.path('M-26 0C-34 -26 -30 -52 -18 -55Q-20 -26 -14 0Z', darken(top, .2)); s.path('M-15 -64h9v10h-9Z', darken(sk, .15)); s.circle(-9, -70, 11, sk); s.path('M-21 -66Q-24 -84 -9 -84Q4 -83 2 -74Q-8 -78 -13 -70Q-14 -58 -22 -54Z', hair)
        s.path('M-6 -46Q8 -28 22 -34', stroke=lighten(top, .15), sw=9); s.circle(23, -35, 5, sk)
        if item == 'book': s.path('M14 -46L28 -38L44 -48L42 -34L28 -26L14 -34Z', '#ffcf3f'); s.path('M28 -38V-26', stroke='#d98a1f', sw=3)
        else: s.path('M20 -28H44L52 -50H28Z', '#e9dcf5'); s.path('M8 -26H44V-22H8Z', '#a98ac8')
reader(1660, 1826, .92, SKN[2], '#2b1640', '#ffb52e', '#33307a', 'laptop', flip=True)

# ------------------------------------------------------------------ the chess corner: a terrace of six-sided pavers
TOP = 'M-2 1990Q850 1928 1702 1990'
s.path(TOP + 'V2202H-2Z', lin(0, 1950, 0, 2200, [(0, '#ffb283', 1), (.45, '#f98f86', 1), (1, '#d8609a', 1)]))
cp = s.clip(f'<path d="{TOP}V2202H-2Z"/>'); s.raw(f'<g clip-path="{cp}">')
r = random.Random(6); d = ''; tint = {'#ffd09a': '', '#e8749a': '', '#ffa98e': ''}
hx = lambda X, Z: (850 + X * (32600 / Z) / 11.6, 1520 + 32600 / Z)                                              # ground plane to page
for j in range(20):
    Z = 47 + j * 1.5
    for i in range(-24, 25):
        X = (i + (j % 2) * .5) * math.sqrt(3); c = hx(X, Z)
        if not -50 < c[0] < 1750: continue
        P_ = [hx(X + math.cos(math.radians(q)), Z + math.sin(math.radians(q))) for q in (90, 150, 210, 270, 330, 30)]
        d += 'M' + 'L'.join(f'{a:.0f} {b:.0f}' for a, b in P_[:4])
        if r.random() < .34: q = r.choice(list(tint)); tint[q] += 'M' + 'L'.join(f'{a:.0f} {b:.0f}' for a, b in P_) + 'Z'
for c, q in tint.items(): s.path(q, c, opacity=.5)
s.path(d, stroke='#c04f86', sw=2.6, opacity=.55); s.raw('</g>')
s.path(TOP, stroke='#a8568f', sw=20, cap='butt'); s.path('M-2 1984Q850 1922 1702 1984', stroke='#fff0d2', sw=13, cap='butt')

d = ''
for x0, n in ((-34, 11), (1556, 5)):
    for i in range(n): X = x0 + i * 34; y0 = 1984 - 31 * (1 - ((X + 26 - 850) / 852) ** 2); d += f'M{X} {f1(y0+4)}V{f1(y0-22)}a26 24 0 0 1 52 0V{f1(y0+4)}'
s.path(d, stroke='#2a1248', sw=5.5); s.path(d, stroke='#7d57b8', sw=1.8)

# ------------------------------------------------------------------ chess
def piece(kind, x, y, k, side, rot=0):
    """x,y = middle of the foot. side 0 = gold, 1 = violet"""
    c, dk, lt = (('#ffd76a', '#dc8420', '#fff7d6'), ('#5b2bb0', '#341272', '#a77cf0'))[side]
    base = 'M-24 0Q-26 -9 -19 -13L-14 -20H14L19 -13Q26 -9 24 0Q0 8 -24 0Z'
    body, sh, hi = {
        'pawn': ('M-12 -20C-6 -32 -7 -40 -8 -46H8C7 -40 6 -32 12 -20ZM-13 -50a13 5 0 0 1 26 0a13 5 0 0 1 -26 0ZM-14 -64a14 14 0 1 1 28 0a14 14 0 1 1 -28 0Z', 'M2 -20H12C6 -32 7 -40 8 -46H13Q13 -50 10 -53A14 14 0 0 0 4 -77Q9 -62 2 -50Z', 'M-8 -68a9 9 0 0 1 6 -6'),
        'rook': ('M-14 -20L-11 -56H11L14 -20ZM-19 -56V-82H-9V-74H-5V-82H5V-74H9V-82H19V-56Z', 'M4 -20H14L11 -56H19V-82H9V-74H7Z', 'M-14 -62V-76'),
        'bishop': ('M-12 -20C-6 -36 -8 -50 -9 -56H9C8 -50 6 -36 12 -20ZM-14 -60a14 5 0 0 1 28 0a14 5 0 0 1 -28 0ZM0 -108C16 -94 18 -76 9 -62H-9C-18 -76 -16 -94 0 -108ZM-5 -110a5 5 0 1 1 10 0a5 5 0 1 1 -10 0Z', 'M2 -20H12C6 -36 8 -50 9 -56L14 -60L9 -62C18 -76 16 -94 0 -108Q8 -84 2 -62Z', 'M-8 -88L4 -76'),
        'queen': ('M-14 -20C-7 -42 -9 -62 -10 -74H10C9 -62 7 -42 14 -20ZM-16 -78a16 5 0 0 1 32 0a16 5 0 0 1 -32 0ZM-13 -80L-23 -112L-11 -98L0 -118L11 -98L23 -112L13 -80ZM-5 -120a5 5 0 1 1 10 0a5 5 0 1 1 -10 0Z', 'M2 -20H14C7 -42 9 -62 10 -74L16 -78L13 -80L23 -112L11 -98L6 -80Z', 'M-14 -100L-9 -86'),
        'king': ('M-15 -20C-7 -44 -9 -66 -10 -80H10C9 -66 7 -44 15 -20ZM-17 -84a17 5 0 0 1 34 0a17 5 0 0 1 -34 0ZM-13 -86L-20 -112Q0 -124 20 -112L13 -86ZM-8 -126a8 8 0 1 1 16 0a8 8 0 1 1 -16 0Z', 'M2 -20H15C7 -44 9 -66 10 -80L17 -84L13 -86L20 -112Q12 -117 5 -118Q8 -100 5 -86Z', 'M-13 -106L-9 -92'),
        'knight': ('M-17 -20C-18 -44 2 -50 0 -64C-8 -60 -16 -56 -22 -48C-28 -44 -36 -50 -34 -58C-28 -74 -22 -88 -8 -98L-6 -112L4 -102C24 -98 30 -70 24 -46C21 -34 18 -28 17 -20Z', 'M4 -102C24 -98 30 -70 24 -46C21 -34 18 -28 17 -20H4C10 -40 18 -72 4 -102Z', 'M-26 -58Q-20 -74 -10 -84')}[kind]
    with s.at(x, y, k, rot):
        s.path(body, c); s.path(base, c); s.path(sh, dk); s.path('M4 -20H14L19 -13Q26 -9 24 0Q14 5 4 5Z', dk); s.path(hi, stroke=lt, sw=5)
        if kind == 'knight': s.circle(-10, -76, 4.4 if side else 3.6, '#fff0c4' if side else '#2a0f55'); s.circle(-11.4, -76, 2.2 if side else 0, '#1a0838'); s.path('M8 -98Q20 -80 16 -54', stroke=lt if side else '#fff7df', sw=4)
        if kind in ('queen', 'king'): s.path('M-16 -78H16' if kind == 'queen' else 'M-17 -84H17', stroke=lt, sw=4)
TX, YF, YB, WF, WB = 948, 2062, 1946, 446, 372                                                                 # table top: centre, front and back edge, widths
def bd(uu, vv, wf=356, m=12):
    """board square coordinates (0..8 from the squirrel to Chip, 0..8 front to back) to the page"""
    wb = WB / WF; w = 1 / (1 + vv / 8 * (1 / wb - 1)); return TX + (uu / 8 - .5) * wf * w, YB + m * .8 + (YF - m - YB - m * .8) * (w - wb) / (1 - wb)
def table():
    x0, x1, x2, x3 = TX - WF / 2, TX + WF / 2, TX + WB / 2, TX - WB / 2
    s.path(ell(TX + 40, 2166, 170, 17), '#5a1f78', opacity=.42)
    s.path(f'M{TX-44} 2070L{TX-36} 2130L{TX-78} 2156V2166Q{TX} 2182 {TX+78} 2166V2156L{TX+36} 2130L{TX+44} 2070Z', '#d9c4e6'); s.path(f'M{TX+6} 2070L{TX+6} 2174Q{TX+48} 2173 {TX+78} 2166V2156L{TX+36} 2130L{TX+44} 2070Z', '#8f6cb4'); s.path(f'M{TX-44} 2070L{TX-36} 2130L{TX-78} 2156V2160L{TX-26} 2134L{TX-32} 2070Z', '#ffe6bf'); s.path(pg((TX - 60, 2086), (TX + 60, 2086), (TX + 44, 2100), (TX - 44, 2100)), '#6f4c9c', opacity=.55)
    s.path(f'M{x0-6} {YF}Q{x0-8} {YF+28} {x0+14} {YF+28}H{x1-14}Q{x1+8} {YF+28} {x1+6} {YF}Z', '#a98ac8'); s.path(f'M{x0+4} {YF+22}H{x1-4}', stroke='#7f5ba8', sw=7)
    s.path(f'M{x0+12} {YF+8}Q{x0-10} {YF+8} {x0-5} {YF-10}L{x3-1} {YB+6}Q{x3+3} {YB-6} {x3+16} {YB-6}H{x2-16}Q{x2-3} {YB-6} {x2+1} {YB+6}L{x1+5} {YF-10}Q{x1+10} {YF+8} {x1-12} {YF+8}Z', lin(x0, 0, x1, 0, [(0, '#fff2d8', 1), (.5, '#f7e9f6', 1), (1, '#d9c2ea', 1)]))
    q = lambda e: [bd(-e, -e * .9), bd(8 + e, -e * .9), bd(8 + e, 8 + e), bd(-e, 8 + e)]
    s.path(pg(*q(.24)), '#ffb52e'); s.path(pg(*q(.06)), '#fff1cf'); d = ''
    for i in range(8):
        for j in range(8):
            if (i + j) % 2: d += pg(bd(i, j), bd(i + 1, j), bd(i + 1, j + 1), bd(i, j + 1))
    s.path(d, '#8a48d8')
def stool(x, y):
    s.path(ell(x + 14, y + 104, 74, 11), '#5a1f78', opacity=.42); s.path(f'M{x-14} {y+6}L{x-12} {y+76}L{x-40} {y+98}V{y+104}Q{x} {y+113} {x+40} {y+104}V{y+98}L{x+12} {y+76}L{x+14} {y+6}Z', '#8f6cb4'); s.path(f'M{x-14} {y+6}L{x-12} {y+76}L{x-40} {y+98}V{y+104}Q{x-24} {y+108} {x-10} {y+109}V{y+6}Z', '#e6d2ee')
    s.path(f'M{x-68} {y}A68 18 0 0 0 {x+68} {y}V{y+15}A68 18 0 0 1 {x-68} {y+15}Z', lin(x - 68, 0, x + 68, 0, [(0, '#ffd9a8', 1), (.4, '#c4a2d8', 1), (1, '#7f5ba8', 1)])); s.path(ell(x, y, 68, 18), '#f7e9f6'); s.path(ell(x, y - 1, 54, 12.5), '#e3cdeb')

def ribbon_(p, w):
    """outline of a soft tapering band"""
    L_, R_ = [], []
    for i, (x, y) in enumerate(p):
        (x0, y0), (x1, y1) = p[max(0, i - 1)], p[min(len(p) - 1, i + 1)]; h = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / h, (x1 - x0) / h; q = w[i] / 2; L_.append((x + nx * q, y + ny * q)); R_.append((x - nx * q, y - ny * q))
    return sm(L_ + R_[::-1], True), L_, R_
def squirrel(x, y, k):
    """grey squirrel on its hind legs, facing right; x,y = under the feet"""
    c, dk, lt, cr = '#8a74a6', '#5c4680', '#b7a3cc', '#fff0dc'
    with s.at(x, y, k):
        P_ = [(-26, -22), (-82, -28), (-112, -78), (-108, -138), (-104, -186), (-112, -226), (-132, -256), (-164, -272)]; W_ = [40, 66, 74, 72, 66, 54, 34, 6]; Q_, V_ = [], []
        for i in range(len(P_) - 1):                                                                          # walk along the tail and let tufts stick out towards its tip
            g = lambda j: P_[max(0, min(len(P_) - 1, j))]; a_, b_, c_, e_ = g(i - 1), g(i), g(i + 1), g(i + 2)
            for q in range(6): z = q / 6; Q_.append(tuple(.5 * (2 * b_[u_] + (c_[u_] - a_[u_]) * z + (2 * a_[u_] - 5 * b_[u_] + 4 * c_[u_] - e_[u_]) * z * z + (3 * b_[u_] - a_[u_] - 3 * c_[u_] + e_[u_]) * z ** 3) for u_ in (0, 1))); V_.append(W_[i] + (W_[i + 1] - W_[i]) * z)
        def tufts(grow, out, along):
            A_, B_ = [], []; r = random.Random(4)
            for i in range(1, len(Q_) - 1):
                (x0, y0), (x1, y1) = Q_[i - 1], Q_[i + 1]; h = math.hypot(x1 - x0, y1 - y0); tx, ty = (x1 - x0) / h, (y1 - y0) / h
                q = min(1, V_[i] / 46); bend = (Q_[i][0] - x0) * (y1 - Q_[i][1]) - (Q_[i][1] - y0) * (x1 - Q_[i][0])
                for lst, sg in ((A_, 1), (B_, -1)):
                    inner = bend * sg > 3; nx, ny = -ty * sg, tx * sg; w = V_[i] / 2 * grow; o = out * r.uniform(.7, 1.3) * (.6 if inner else 1) * q * q; X, Y = Q_[i]
                    if inner and i % 2: continue
                    lst.append([(X + nx * w - tx * 3, Y + ny * w - ty * 3), (X + nx * (w + o) + tx * along * q, Y + ny * (w + o) + ty * along * q)])
            tip = (P_[-1][0] - 12 * grow, P_[-1][1] - 1 * grow)
            return pg(Q_[0], *[q for u_ in A_ for q in u_], tip, *[q for u_ in B_[::-1] for q in u_[::-1]])
        s.path(tufts(1.0, 11, 13), '#e6d8f0'); s.path(tufts(.86, 8, 11), dk); s.path(tufts(.60, 6, 9), c); d3, _, _ = ribbon_([(a_ - 6, b_ - 4) for a_, b_ in P_[1:6]], [8, 17, 20, 17, 8]); s.path(d3, lt)
        s.path('M26 -262Q42 -250 44 -224L18 -228Z', dk)                                                       # far ear, far arm
        s.path('M30 -132Q56 -108 80 -118', stroke=dk, sw=17); piece('pawn', 88, -98, .74, 1, 8); s.circle(84, -119, 10, c)
        s.path(sm([(-6, -170), (-36, -142), (-60, -98), (-68, -50), (-54, -10), (-14, 0), (30, -2), (45, -28), (47, -70), (41, -112), (31, -146), (16, -168)], True), c)
        s.path(sm([(-6, -170), (-36, -142), (-60, -98), (-68, -50), (-54, -10), (-40, -4), (-50, -50), (-40, -98), (-18, -140), (4, -164)], True), dk)
        s.path(sm([(28, -152), (40, -112), (45, -70), (42, -32), (28, -12), (12, -30), (10, -78), (14, -124)], True), cr); s.path('M16 -96q8 8 16 4M16 -70q10 9 20 4M18 -44q8 8 16 4', stroke='#e9c9c4', sw=4)
        s.path(sm([(-60, -40), (-44, -74), (-10, -80), (18, -58), (22, -26), (4, -6), (-36, -4), (-56, -16)], True), c); s.path('M-34 -70Q4 -76 16 -42Q20 -22 6 -8', stroke=lt, sw=6)
        s.path('M-34 2C-38 -14 -16 -20 10 -18C36 -18 58 -13 60 -4Q60 3 50 3Z', dk); s.path('M-30 -4C-28 -16 -10 -18 10 -17C34 -16 54 -12 58 -5Z', c); s.path('M48 -4v6M38 -5v7', stroke='#3b2560', sw=3)
        s.path(sm([(-22, -194), (-16, -222), (6, -236), (32, -232), (52, -214), (70, -194), (72, -182), (60, -170), (38, -164), (10, -162), (-12, -172)], True), c)
        s.path(sm([(-22, -194), (-16, -222), (-2, -232), (-8, -206), (0, -178), (14, -163), (4, -163), (-12, -172)], True), dk); s.path('M4 -232Q20 -238 36 -230', stroke=lt, sw=6)
        s.path('M-14 -218Q-18 -250 -4 -272Q14 -254 16 -228Z', c); s.path('M-6 -226Q-8 -246 -2 -258Q8 -246 9 -230Z', '#f2a7b8'); s.path('M-14 -218Q-18 -250 -4 -272Q-8 -244 -4 -224Z', dk)
        s.path(sm([(40, -196), (58, -200), (72, -190), (71, -180), (58, -170), (38, -165), (22, -168), (28, -182)], True), cr); s.path('M66 -196Q76 -194 76 -186Q70 -182 64 -186Z', '#4a2560'); s.ellipse(59, -173, 6.6, 8.6, '#7a1f4a')
        s.ellipse(30, -204, 14.5, 15.5, cr); s.ellipse(32, -203, 10, 12, NIGHT); s.circle(28.5, -208, 4, '#ffffff'); s.path('M18 -226Q28 -232 40 -224', stroke=dk, sw=4.5)
        s.path('M-20 -156L-46 -112Q-34 -102 -20 -106L-2 -146Z', '#c22c6e'); s.path('M-14 -152L-24 -96Q-10 -90 2 -98L6 -144Z', '#ff5f8f'); s.path('M-22 -112l22 7', stroke='#ffd873', sw=6, cap='butt'); s.path('M-16 -166Q12 -140 42 -158Q46 -146 40 -138Q10 -124 -20 -146Q-22 -158 -16 -166Z', '#ff5f8f'); s.path('M-20 -146Q10 -124 40 -138Q43 -142 44 -148Q12 -134 -20 -154Z', '#c22c6e')
        s.path('M8 -134Q40 -96 34 -150', stroke=dk, sw=21); s.path('M8 -134Q40 -96 34 -150', stroke=c, sw=16); s.path('M2 -140Q14 -112 26 -112', stroke=lt, sw=5); s.circle(34, -158, 11.5, lt); s.path('M27 -168v-8M35 -170v-9M43 -166l3 -7', stroke=lt, sw=7)
def acorn(x, y, k):
    with s.at(x, y, k): s.path('M-13 -26C-14 -8 -6 0 0 4C6 0 14 -8 13 -26Z', '#e8963e'); s.path('M3 -26C3 -8 3 0 0 4C6 0 14 -8 13 -26Z', '#b8642c'); s.path('M-17 -24Q-16 -40 0 -40T17 -24Q0 -18 -17 -24Z', '#7a4a34'); s.path('M4 -40Q16 -38 17 -24Q10 -21 4 -21Z', '#54303a'); s.path('M0 -38v-9', stroke='#54303a', sw=5); s.path('M-8 -18V-8', stroke='#ffd08a', sw=4)

def pigeon(x, y, k, flip=False, pose='stand', c=('#8fa3dd', '#5f6db8', '#b9c8f2')):
    """rock pigeon, bill to the right; x,y = between the feet"""
    b, dk, lt = c; bar = '#3b3a86'
    with s.at(x, y, k, 0, flip):
        s.path(ell(10, 3, 74, 9), '#5a1f78', opacity=.4)
        if pose == 'peck':
            s.path('M-14 -30L-18 -2M12 -30L14 -2', stroke='#ff6d7f', sw=6); s.path('M-30 0H-6M2 0H28M-18 -2l-8 5M14 -2l-8 5', stroke='#ff6d7f', sw=5)
            s.path('M-58 -66L-122 -84L-116 -66L-60 -44Z', dk); s.path(sm([(-74, -62), (-40, -88), (4, -86), (42, -66), (54, -42), (34, -26), (-8, -22), (-50, -32)], True), b); s.path(sm([(20, -30), (46, -48), (54, -42), (34, -26), (-8, -22), (-44, -31), (-16, -30)], True), dk)
            s.path(sm([(28, -80), (56, -70), (74, -46), (84, -22), (70, -14), (54, -26), (36, -36), (24, -56)], True), '#8a4fd0'); s.path(sm([(40, -76), (58, -66), (76, -42), (80, -26), (70, -30), (58, -52), (42, -64)], True), '#2fc7ae')
            s.circle(78, -20, 14, dk); s.path('M84 -14L98 2L78 -7Z', '#3b2a5a'); s.path('M84 -16l6 6l-9 1Z', '#fff2e6'); s.circle(80, -23, 4.6, '#ff9a2e'); s.circle(80.6, -23, 2.3, NIGHT)
            s.path(sm([(24, -76), (-16, -84), (-60, -72), (-104, -62), (-62, -50), (-18, -40), (18, -48), (32, -62)], True), lt); s.path('M-24 -80L-40 -46M-46 -76L-60 -51', stroke=bar, sw=9, cap='butt')
        else:
            s.path('M-10 -30L-14 -2M14 -30L16 -2', stroke='#ff6d7f', sw=6); s.path('M-26 0H-2M4 0H30M-14 -2l-8 5M16 -2l-8 5', stroke='#ff6d7f', sw=5)
            s.path('M-52 -52L-120 -30L-110 -14L-50 -28Z', dk)
            hy = -8 if pose == 'look' else 0
            s.path(sm([(-72, -44), (-44, -70), (-6, -82), (24, -88), (46, -74), (52, -52), (36, -30), (4, -20), (-40, -24)], True), b); s.path(sm([(46, -70), (52, -52), (36, -30), (4, -20), (-40, -24), (-62, -34), (-10, -34), (28, -46)], True), dk)
            s.path(sm([(14, -84), (24, -112 + hy), (36, -124 + hy), (50, -112 + hy), (48, -92), (54, -66), (42, -52), (20, -62)], True), '#8a4fd0'); s.path(sm([(34, -112 + hy), (50, -108 + hy), (48, -92), (54, -68), (44, -60), (36, -84)], True), '#2fc7ae')
            s.circle(40, -122 + hy, 15.5, dk); s.path(f'M52 {-126+hy}L72 {-118+hy}L52 {-114+hy}Z', '#3b2a5a'); s.path(f'M51 {-128+hy}l10 4l-9 4Z', '#fff2e6'); s.circle(43, -125 + hy, 4.8, '#ff9a2e'); s.circle(43.6, -125 + hy, 2.4, NIGHT); s.path(f'M28 {-128+hy}Q34 {-137+hy} 42 {-135+hy}', stroke=b, sw=4)
            s.path(sm([(22, -72), (-14, -78), (-56, -56), (-100, -30), (-58, -30), (-14, -32), (18, -44), (30, -58)], True), lt); s.path('M-22 -74L-34 -34M-44 -64L-56 -32', stroke=bar, sw=9, cap='butt')

def tulip(x, y, h, c, lean=0, k=1):
    """c = (petal, shade, light); x,y = foot"""
    g, gd = '#2fa36a', '#15694f'; X, Y_ = x + lean, y - h
    s.path(f'M{f1(x)} {y}Q{f1(x)} {f1(y-h*.5)} {f1(X)} {f1(Y_)}', stroke=gd, sw=8 * k)
    s.path(f'M{f1(x-2*k)} {y}C{f1(x-34*k)} {f1(y-h*.18)} {f1(x-40*k)} {f1(y-h*.46)} {f1(x-30*k)} {f1(y-h*.72)}C{f1(x-14*k)} {f1(y-h*.5)} {f1(x+2*k)} {f1(y-h*.3)} {f1(x+4*k)} {y}Z', g); s.path(f'M{f1(x-30*k)} {f1(y-h*.72)}C{f1(x-24*k)} {f1(y-h*.4)} {f1(x-12*k)} {f1(y-h*.2)} {f1(x)} {y}', stroke='#7ed67a', sw=3.4 * k)
    s.path(f'M{f1(x-4*k)} {y}C{f1(x+8*k)} {f1(y-h*.3)} {f1(x+22*k)} {f1(y-h*.42)} {f1(x+40*k)} {f1(y-h*.58)}C{f1(x+40*k)} {f1(y-h*.3)} {f1(x+26*k)} {f1(y-h*.1)} {f1(x+4*k)} {y}Z', gd)
    with s.at(X, Y_, k, lean * .35):
        s.path('M-24 -26C-26 -52 -16 -66 -8 -74L0 -58L8 -74C16 -66 26 -52 24 -26Z', c[1]); s.path('M0 6C-22 6 -31 -14 -28 -36C-27 -50 -24 -60 -20 -66C-8 -54 0 -36 0 6Z', c[0]); s.path('M0 6C22 6 31 -14 28 -36C27 -50 24 -60 20 -66C8 -54 0 -36 0 6Z', c[1]); s.path('M0 7C-15 4 -18 -18 -12 -38C-8 -50 -4 -56 0 -60C4 -56 8 -50 12 -38C18 -18 15 4 0 7Z', c[0]); s.path('M-20 -46Q-24 -24 -16 -8', stroke=c[2], sw=4.5); s.path('M-5 -44Q-8 -30 -6 -14', stroke=c[2], sw=4)

stool(626, 2064); squirrel(614, 2066, .98); table()
def clock(x, y, k):
    """chess clock: two faces, two buttons"""
    with s.at(x, y, k):
        s.path('M-56 -58h112l8 58h-128Z', '#d63a5e'); s.path('M18 -58h38l8 58h-46Z', '#9c2450'); s.path('M-56 -58h112l2 9h-116Z', '#ff8a92'); s.path(bx(-38, -70, 26, 12), '#ffd873'); s.path(bx(12, -64, 26, 6), '#ffd873')
        for q, a, b in ((-28, (0, -14), (10, 5)), (28, (0, -14), (-9, -6))):
            s.circle(q, -29, 22, '#fffaf0'); s.circle(q, -29, 22, 'none', stroke='#5a1a4a', sw=3.4); s.path(''.join(f'M{f1(q+17*math.cos(i*math.pi/2))} {f1(-29+17*math.sin(i*math.pi/2))}L{f1(q+13*math.cos(i*math.pi/2))} {f1(-29+13*math.sin(i*math.pi/2))}' for i in range(4)), stroke='#5a1a4a', sw=3); s.path(f'M{q} -29l{a[0]} {a[1]}M{q} -29l{b[0]} {b[1]}', stroke='#5a1a4a', sw=4); s.circle(q, -29, 3, '#5a1a4a')
clock(TX - 4, YB + 10, .88)
PIECES = [('king', .5, 3.5, 0), ('rook', 1.2, 7.5, 0), ('pawn', 1.5, .8, 0), ('bishop', 2.25, 5.6, 0), ('knight', 3.0, 1.9, 0),
          ('king', 6.05, 4.8, 1), ('pawn', 5.2, .8, 1), ('bishop', 6.65, 1.7, 1), ('pawn', 7.5, 3.9, 1), ('pawn', 7.6, .7, 1)]
for kind, uu, vv, side in sorted(PIECES, key=lambda q: -q[2]): X, Y_ = bd(uu, vv); piece(kind, X, Y_ + 3, .64 + .10 * (8 - vv) / 8, side)
X, Y_ = bd(4.4, 3.5); acorn(X, Y_, .9)                                                                       # one pawn went missing, an acorn plays instead
def coffee(x, y, k):
    """paper coffee cup in the blue and white of New York corner delis"""
    with s.at(x, y, k):
        s.path('M-22 -62H22L16 0Q0 5 -16 0Z', '#2f7fe0'); s.path('M6 -62H22L16 0Q11 2 6 2.6Z', '#1c4fae'); s.path('M-20.6 -48H20.6L19.8 -40H-19.8ZM-17.4 -14H17.4L16.8 -7H-16.8Z', '#fff6dc'); s.path('M-19 -44H20', stroke='#e79a35', sw=3, dash='5 4', cap='butt'); s.path('M-25 -62H25L22 -72H-22Z', '#fffdf6'); s.path('M6 -62H25L22 -72H6Z', '#d9c9ea'); s.path(bx(-6, -76, 12, 5), '#fffdf6')

CX, CY, CS = 1362, 1890, 300; VIOLET = '#8b45f0'
n_ = len(s.out); s.chip(CX, CY, CS, mood='joy', color=VIOLET, shoes='#ffc21f', arms=False, look=(-5, 4))
s.out[n_:] = [q for q in s.out[n_:] if 'y="-116"' not in q]                                                                       # no gold pins on top: the beret covers three of them, and the fourth looked like a stray tab
with s.at(CX - 10, CY - 14, CS / 200 * .86, -8):                                                                              # a beret, as painters wear in Greenwich Village
    s.path('M-88 -96C-116 -112 -122 -146 -84 -164C-40 -186 44 -186 84 -160C108 -144 104 -112 84 -98C40 -86 -40 -84 -88 -96Z', '#16b8a6'); s.path('M10 -181C54 -182 80 -172 92 -154C108 -134 100 -108 84 -98C64 -92 40 -90 16 -89C64 -112 70 -152 10 -181Z', '#0d8b8f'); s.path('M-92 -138Q-80 -160 -44 -168', stroke='#8ff0dc', sw=8); s.path('M-79 -93Q0 -75 72 -93', stroke='#0a6b78', sw=14); s.path('M0 -178q-2 -12 8 -18', stroke='#0a6b78', sw=8)
s.arm(CX - 144, CY + 27, CX - 226, CY + 92, CX - 262, CY + 14, CS, color=VIOLET); piece('knight', CX - 270, CY + 40, 1.42, 1, 5); s.glove(CX - 262, CY + 16, CS)
s.arm(CX + 144, CY + 27, CX + 236, CY + 92, CX + 216, CY + 34, CS, color=VIOLET); coffee(CX + 222, CY + 68, 1.45); s.glove(CX + 211, CY + 34, CS)

# ------------------------------------------------------------------ front edge: tulips, pigeons, petals
VT, GT, PT, WT = ('#7a35e6', '#4d1aa8', '#b98cff'), ('#ffbf1f', '#ee8a12', '#fff0a0'), ('#ff6fa6', '#cf2f7c', '#ffc4dc'), ('#fff3e2', '#dcb8de', '#ffffff')
r = random.Random(11)
for x, h, c in ((-8, 150, GT), (44, 186, VT), (96, 158, GT), (150, 176, VT), (204, 138, PT), (22, 112, VT), (76, 118, PT), (128, 106, GT), (180, 98, VT), (236, 92, GT)): tulip(x, 2206, h, c, r.uniform(-12, 14), 1.0 if h > 125 else .92)
for x, h, c in ((1712, 168, VT), (1664, 192, GT), (1622, 140, VT), (1690, 116, GT), (1638, 112, PT), (1584, 98, GT)): tulip(x, 2206, h, c, r.uniform(-14, 8), 1.0 if h > 125 else .92)
s.path(''.join(ball(x, y, a_, a_ * .7) for x, y, a_ in ((543, 2186, 6), (556, 2178, 4), (534, 2194, 3.6), (560, 2190, 3.4), (1046, 2189, 5), (1034, 2182, 3.6), (1056, 2196, 3.4), (1026, 2192, 3))), '#7a2f5a'); s.path(''.join(ball(x, y - 2.4, a_, a_ * .7) for x, y, a_ in ((543, 2186, 6), (556, 2178, 4), (534, 2194, 3.6), (560, 2190, 3.4), (1046, 2189, 5), (1034, 2182, 3.6), (1056, 2196, 3.4), (1026, 2192, 3))), '#ffe08a')
r = random.Random(30); d = ''                                                                                # cherry petals blown across the pavers
for x, y in ((1208, 2064), (1534, 2094), (1470, 2184), (1322, 2182), (1394, 2194), (1236, 2098), (720, 2140), (762, 2188), (704, 2196), (512, 2104), (300, 2150), (284, 2036), (1100, 2128)):
    g = r.uniform(-.7, .7); ex, ey = 9 * math.cos(g), 5.5 * math.sin(g); d += f'M{f1(x-ex)} {f1(y-ey)}Q{f1(x-ey-2)} {f1(y-7)} {f1(x+ex)} {f1(y+ey)}Q{f1(x+ey+2)} {f1(y+6)} {f1(x-ex)} {f1(y-ey)}Z'
s.path(d, '#ffe6f0')
pigeon(362, 2070, .84); pigeon(424, 2172, 1.1, pose='peck'); pigeon(1134, 2180, .8, flip=True, pose='peck', c=('#f6efff', '#b7a0d8', '#ffffff'))
s.save('/home/user/sky-book/art/open-nyu.svg')
