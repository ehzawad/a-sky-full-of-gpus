import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('carnegie-mellon')
s = Scene('open-carnegie-mellon', u.palette, w=1700, h=2200, title=f'{u.name} under its GPU sky'.replace('\n', ' '),
          desc='A winter evening in Pittsburgh: Chip, in a pink wool hat and a scarf, paints the big lumpy campus Fence by night. Behind it stand Hamerschlag Hall with its huge arch and round chimney temple, and Junction Hollow with a train, a steel arch bridge and the glowing glass houses of Phipps Conservatory, while crows fly home to roost.')

# crows on their way home: (x, y, scale, wing pose). The stars leave room for them
FLOCK = [(478, 1062, 1.0, 0), (576, 1120, .80, 2), (676, 1048, .74, 1), (770, 1120, .62, 0), (868, 1060, .56, 2), (930, 1128, .47, 1), (992, 1096, .41, 0), (1062, 1142, .35, 2), (1108, 1118, .30, 1), (1392, 1150, .27, 0), (1436, 1128, .25, 2), (1474, 1158, .22, 1)]

# skyline: the top edge of everything drawn below, with room to spare, so that the stars stay visible whatever the rank and the counts are
SKY = [(0, 984), (344, 984), (345, 1070), (478, 1070), (479, 1150), (1128, 1150), (1129, 892), (1352, 892), (1353, 1150), (1500, 1150), (1501, 984), (1700, 984)]
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=['#031b2b', '#0a7080', '#ffc0b4'], avoid=[(x - 88 * k - 16, y - 92 * k - 16, 176 * k + 32, 172 * k + 32) for x, y, k, _ in FLOCK])

# ------------------------------------------------------------------ colours
SN0, SN1, SN2, SN3, SN4, SN5 = '#fff8fb', '#ffe8f0', '#ffd0e2', '#f6afd0', '#d98cc6', '#a96fc4'      # snow in the last pink light
C0, C1, C2, C3, C4, C5 = '#fffaf0', '#ffedcf', '#ffdbb0', '#efb397', '#c98592', '#8a4f7f'                # cream brick and white terracotta
K0, K1, K2, K3, K4 = '#9af2da', '#3cc7af', '#1f9b94', '#126b76', '#0b4657'                                # green copper
T1, T2, T3, T4 = '#ff9f4d', '#f0673a', '#c43f48', '#86284a'                                              # orange tile
GL, GO, AM = '#fff0b4', '#ffcf4d', '#ff9d33'                                                             # lamp light
PL, PL2, PL3 = '#33134a', '#542368', '#7d4292'                                                           # winter trees
INK = '#0b1a33'

# ------------------------------------------------------------------ small helpers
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
def arch(x, top, bot, r): return f'M{f1(x-r)} {f1(bot)}V{f1(top+r)}A{f1(r)} {f1(r)} 0 0 1 {f1(x+r)} {f1(top+r)}V{f1(bot)}Z'
def symbol(svg):
    i = s._id('s'); s.defs.append(f'<g id="{i}">{svg}</g>'); return i
def use(i, x, y, k=1, rot=0, fill=None, kx=None, stroke=None):
    s.raw(f'<use href="#{i}" transform="translate({f1(x)} {f1(y)})' + (f' rotate({f1(rot)})' if rot else '') + f' scale({kx if kx is not None else k:.3g} {k:.3g})"' + (f' fill="{fill}"' if fill else '') + (f' stroke="{stroke}"' if stroke else '') + '/>')
def vgrad(y0, y1, stops):
    """vertical gradient in page units with free stops [(y, colour)]"""
    i = s._id(); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="0" y1="{y0}" x2="0" y2="{y1}">' + ''.join(f'<stop offset="{(y-y0)/(y1-y0):.3f}" stop-color="{c}"/>' for y, c in stops) + '</linearGradient>'); return f'url(#{i})'

# ------------------------------------------------------------------ dusk and the Milky Way, slipped in behind the stars
behind = [f'<rect x="-2" y="-2" width="1704" height="1520" fill="{vgrad(0, 1520, [(0, "#03182a"), (260, "#043247"), (560, "#065868"), (860, "#0a7682"), (1090, "#178e98"), (1180, "#4f8fc0"), (1255, "#a48bd8"), (1330, "#f795c8"), (1410, "#ffb9b4"), (1520, "#ffdba4")])}"/>']
def band(pts, col, op):
    """a soft ribbon of light: pts = (x, y, half width)"""
    up, dn = [], []
    for i, (x, y, w) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; L = math.hypot(b[0] - a[0], b[1] - a[1]); nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
        up.append((x + nx * w, y + ny * w)); dn.append((x - nx * w, y - ny * w))
    behind.append(f'<path d="{sm(up + dn[::-1], True)}" fill="{col}" opacity="{op}"/>')
# the Milky Way as cut paper, no dots: it rises from the hollow to the top right corner
band([(-120, 1190, 150), (180, 1010, 190), (470, 850, 160), (760, 740, 200), (1060, 600, 170), (1330, 420, 215), (1580, 250, 180), (1860, 90, 210)], '#1597a3', .20)
band([(-120, 1190, 96), (180, 1000, 128), (460, 862, 96), (760, 730, 134), (1050, 610, 104), (1330, 412, 146), (1590, 246, 112), (1860, 80, 140)], '#2bb5bb', .17)
band([(-60, 1130, 40), (200, 988, 66), (450, 872, 44), (740, 742, 74), (1040, 622, 48), (1310, 430, 82), (1580, 262, 52), (1860, 60, 70)], '#6d7bff', .24)
band([(-60, 1156, 14), (210, 1022, 24), (460, 902, 15), (750, 782, 30), (1050, 652, 17), (1330, 480, 34), (1590, 306, 20), (1860, 100, 30)], '#c472ff', .22)
band([(-60, 1112, 12), (190, 996, 20), (430, 884, 9), (700, 768, 22), (980, 652, 8), (1290, 452, 24), (1560, 282, 10), (1860, 70, 22)], '#075565', .5)
s.out[1:1] = behind

# ------------------------------------------------------------------ Hamerschlag Hall, in units measured on the real east front (arch axis x = 0, terrace y = 0)
def bricks(x, y, w, h, n, seed, col):
    r = random.Random(seed); s.path(''.join(box(x + r.uniform(0, w - 9), y + 3.2 * int(r.uniform(0, h / 3.2)), r.uniform(5, 9), 1.9) for _ in range(n)), col)
def roundwin(x, top, bot, r, lit=True):
    """tall arched window in a green copper frame"""
    s.path(arch(x, top - 2.4, bot + 1.5, r + 2.4), K3); s.path(arch(x, top, bot, r), s.grad(GL, GO, AM) if lit else '#2a5d86')
    h = top + r; s.path(f'M{f1(x-r*.42)} {f1(h)}V{f1(bot)}M{f1(x+r*.42)} {f1(h)}V{f1(bot)}M{f1(x-r)} {f1(h)}H{f1(x+r)}M{f1(x-r)} {f1((h+bot)/2)}H{f1(x+r)}M{f1(x)} {f1(h)}V{f1(top)}M{f1(x)} {f1(h)}L{f1(x-r*.72)} {f1(h-r*.7)}M{f1(x)} {f1(h)}L{f1(x+r*.72)} {f1(h-r*.7)}', stroke=K2, sw=2, cap='butt')
    s.rect(x - r - 5, bot + 1, 2 * r + 10, 4, C0); s.path(f'M{f1(x-r-4)} {f1(h)}A{f1(r+4)} {f1(r+4)} 0 0 1 {f1(x+r+4)} {f1(h)}', stroke=C0, sw=3)
def wing(x0, x1, wins, base, shade, side=1):
    s.rect(x0, -127, x1 - x0, 127, base); s.rect(x0, -26, x1 - x0, 26, mix(base, C0, .45)); s.rect(x0, -27.5, x1 - x0, 3, C0); s.rect(x0, -120, x1 - x0, 5, C0); s.rect(x0, -115, x1 - x0, 2.4, shade); bricks(x0 + 2, -110, x1 - x0 - 4, 82, int((x1 - x0) / 9), x0, shade)
    r = random.Random(x0); s.path(''.join(f'M{f1(x)} -124h3.4L{f1(x+1.7)} {f1(-124+r.uniform(4,13))}Z' for x in [x0 + 3 + i * 5.2 for i in range(int((x1 - x0) / 5.2))] if r.random() < .62), SN0)
    for x, lit in wins: roundwin(x, -104, -29, 17, lit)
def snowroof(x0, x1, r0, r1, y0=-130, y1=-184):
    """hipped metal roof under snow, with standing seams"""
    s.poly([(x0, y0), (r0, y1), (r1, y1), (x1, y0)], SN1); s.poly([(r1, y1), (x1, y0), (x1 - (x1 - r1) * .9 - 8, y0)], SN3)
    d = ''
    for i in range(1, 12):
        q = i / 12; d += f'M{f1(r0+(r1-r0)*q)} {f1(y1+3)}L{f1(x0+(x1-x0)*q)} {f1(y0)}'
    s.path(d, stroke=SN2, sw=2.2); s.path(f'M{f1(r0-2)} {f1(y1)}H{f1(r1+2)}', stroke=SN0, sw=6)
    s.rect(x0 - 5, y0 - 1.5, x1 - x0 + 10, 5.5, K1); s.rect(x0 - 5, y0 + 2.6, x1 - x0 + 10, 3, K3)
def ring(w, y, h, fill, cx=0, e=3.4, side=None):
    """one band of a round tower: straight sides, gently bowed edges"""
    s.path(f'M{f1(cx-w)} {f1(y)}V{f1(y+h)}A{f1(w)} {e} 0 0 0 {f1(cx+w)} {f1(y+h)}V{f1(y)}A{f1(w)} {e} 0 0 1 {f1(cx-w)} {f1(y)}Z', fill)
    if side: s.path(f'M{f1(cx+w*.42)} {f1(y+e*.9)}V{f1(y+h+e*.9)}A{f1(w)} {e} 0 0 0 {f1(cx+w)} {f1(y+h)}V{f1(y)}A{f1(w)} {e} 0 0 1 {f1(cx+w*.42)} {f1(y+e*.9)}Z', side)
def hamerschlag(X, Y, k):
    with s.at(X, Y, k):
        # long hall behind, then the side wings with their arched windows
        s.poly([(118, -196), (150, -246), (372, -246), (372, -170), (118, -170)], SN2); s.path('M150 -246H372', stroke=SN0, sw=6); s.path(''.join(f'M{160+i*22} -243L{140+i*26} -186' for i in range(10)), stroke=SN3, sw=2.4); s.rect(112, -192, 262, 6, K1); s.rect(112, -186, 262, 22, C3)
        s.poly([(-262, -131), (-240, -166), (-160, -166), (-160, -131)], SN2); s.path('M-240 -166H-160', stroke=SN0, sw=5); s.poly([(160, -131), (160, -166), (240, -166), (262, -131)], SN3); s.path('M160 -166H240', stroke=SN1, sw=5)
        wing(-392, -238, [(-343, True), (-276, True)], C1, C3); snowroof(-398, -228, -356, -262)
        wing(-238, -170, [(-204, False)], C2, C3); s.rect(-240, -131, 74, 5.5, K2)
        wing(170, 238, [(202, True)], C3, C4); s.rect(168, -131, 74, 5.5, K3)
        wing(238, 380, [(276, True), (343, True)], C2, C3); snowroof(230, 520, 268, 480)
        # square block and eight-sided attic behind the gable
        s.rect(-163, -272, 328, 90, C2); s.rect(118, -272, 47, 90, C3); s.path(''.join(box(-158 + i * 16.4, -266, 6, 7) for i in range(20)), C3); s.rect(-166, -283, 334, 13, C0); s.rect(118, -283, 50, 13, SN3); s.rect(-166, -271, 334, 3, C4); s.path('M-166 -284H168', stroke=SN0, sw=5)
        s.rect(-115, -306, 230, 24, C2); s.rect(-115, -306, 42, 24, C1); s.rect(73, -306, 42, 24, C4)
        for x in (-92, -38, 38, 92): s.rect(x - 9, -301, 18, 16, K3); s.rect(x - 6.5, -299, 13, 14, GO)
        s.path('M-120 -304V-326Q-120 -331 -114 -331H114Q120 -331 120 -326V-304Z', C0); s.path('M72 -304V-331H114Q120 -331 120 -326V-304Z', C3); s.rect(-120, -306, 240, 3.4, C4); s.path(''.join(ball(-104 + i * 23.1, -317, 4.6) for i in range(10)), C3); s.path(''.join(ball(-104 + i * 23.1, -317, 2) for i in range(10)), T1); s.path(f'M-72 -330V-305M72 -330V-305', stroke=C3, sw=2)
        # round foot of the temple
        s.poly([(-81, -330), (-79, -349), (-74, -364), (74, -364), (79, -349), (81, -330)], C1); s.poly([(36, -330), (36, -364), (74, -364), (79, -349), (81, -330)], C3); s.poly([(-71, -480), (-71, -507), (73, -507), (71, -480)], C1); s.poly([(32, -478), (32, -505), (73, -507), (71, -480)], C3)
        ring(82, -341, 12, C2, side=C4); ring(84, -350, 9, C0, side=C3); ring(79, -358, 8, C0, side=C3); ring(75, -365, 7, C0, side=C3)
        # the round temple: lamplight between the piers, the brick chimney inside
        s.rect(-71, -482, 142, 120, s.grad(C0, C1, C2, C3, C4, angle=0))
        bricks(-68, -476, 136, 16, 16, 4, C3)
        for x, r, dk in ((-60.5, 5.5, 3), (-33, 9.5, 4), (0, 11.5, 0), (33, 9.5, -4), (60.5, 5.5, -3)):
            s.path(arch(x, -458 - 1.6, -364, r + 3), C0 if x < 40 else C3); s.path(arch(x, -458, -364, r), s.grad('#fff4c4', '#ffc845', '#ff8f3a'))
            if dk > 0: s.path(f'M{f1(x-r)} -364V{f1(-458+r)}A{f1(r)} {f1(r)} 0 0 1 {f1(x)} -458V-364Z' if abs(x) > 50 else f'M{f1(x-r)} -364V{f1(-458+r)}A{f1(r)} {f1(r)} 0 0 1 {f1(x-r*.2)} {f1(-458+r*.03)}V-364Z', '#d9743f')
            if dk < 0: s.path(f'M{f1(x+r)} -364V{f1(-458+r)}A{f1(r)} {f1(r)} 0 0 0 {f1(x+r*.2)} {f1(-458+r*.03)}V-364Z', '#b4503f')
        s.path(arch(0, -432, -364, 8), '#e98a4c'); s.path(arch(0, -432, -364, 8).replace('M-8', 'M0'), '#c9683f')
        s.path(''.join(f'M{x} -364V-452' for x in (-48.5, -18, 18, 48.5)), stroke=C3, sw=2); s.path(''.join(f'M{x} -364V-452' for x in (-45.5, -21, 21, 45.5)), stroke=C0, sw=1.6)
        ring(74, -366, 4, C0, side=C3)
        # frieze, teeth, cornice, railing
        ring(74, -487, 7, C0, side=C3); ring(72, -499, 12, C1, side=C3); ring(75, -506, 7, C0, side=C3); s.path(''.join(box(74 * math.sin(a) - 2.4 * math.cos(a), -502.5 + 3.2 * math.cos(a), 4.8 * math.cos(a), 6) for a in [(-80 + i * 11.4) * math.pi / 180 for i in range(15)]), C4)
        s.path('M-75 -506Q-77 -513 -83 -515A83 3.6 0 0 0 83 -515Q77 -513 75 -506A75 3.4 0 0 1 -75 -506Z', C0); s.path('M34 -503Q36 -510 38 -512A83 3.6 0 0 0 83 -515Q77 -513 75 -506A75 3.4 0 0 1 34 -503Z', C3); s.path('M-83 -515.5A83 3.6 0 0 0 83 -515.5', stroke=SN0, sw=4)
        s.path('M-37 -512V-541H37V-512A37 2 0 0 1 -37 -512Z', C2); s.path('M12 -510V-541H37V-512A37 2 0 0 1 12 -510Z', C4); s.path(arch(0, -532, -510, 7.5), GO)
        s.path('M-78 -524A78 3.4 0 0 0 78 -524M-78 -518A78 3.4 0 0 0 78 -518', stroke=K3, sw=1.8)
        for x in (-76, -55, -20, 20, 55, 76): s.rect(x - 4, -529 + 3 * math.cos(x / 52), 8, 14, C0 if x < 40 else C3); s.rect(x - 5, -531 + 3 * math.cos(x / 52), 10, 4, SN0)
        s.path('M-42 -541V-552Q0 -556 42 -552V-541A42 2.4 0 0 1 -42 -541Z', C0); s.path('M14 -539V-554Q28 -554 42 -552V-541A42 2.4 0 0 1 14 -539Z', C3); s.path('M-42 -553Q0 -557.5 42 -553', stroke=SN0, sw=4.4)
        # gable front
        s.poly([(-175, 0), (-175, -200), (0, -287), (175, -200), (175, 0)], C1); s.poly([(136, 0), (136, -200), (175, -200), (175, 0)], C2); s.poly([(0, -287), (175, -200), (0, -200)], mix(C1, C2, .5))
        bricks(-170, -198, 340, 196, 74, 21, C2); bricks(-90, -236, 180, 40, 16, 22, C2)
        for x0, x1 in ((-171, -137), (-113, -80), (80, 113), (137, 171)):
            s.rect(x0, -186, x1 - x0, 186, C0 if x0 < 100 else C1); s.rect(x1 - 4, -178, 4, 178, C3); s.rect(x0 - 3, -190, x1 - x0 + 6, 5, C0); s.rect(x0 - 2, -183, x1 - x0 + 4, 3.4, C3); s.rect(x0 - 1.5, -178, x1 - x0 + 3, 2.4, C0)
        for x0, x1 in ((-133, -117), (117, 133)): s.path(f'M{x0} -34V-174H{x1}V-34Z', stroke=C3, sw=2.2)
        # five hanging panels over the arch
        for x, t in ((-62, -226), (-31, -243), (0, -255), (31, -243), (62, -226)):
            b = -137 - math.sqrt(75 ** 2 - x * x) + 3; s.rect(x - 11, t, 22, b - t + (9 if abs(x) > 40 else 3), C0); s.path(f'M{x-6} {t+4}V{f1(b)}M{x} {t+4}V{f1(b)}M{x+6} {t+4}V{f1(b)}', stroke=C3, sw=2.4, cap='butt'); s.rect(x + 9, t, 2.6, b - t, C3)
        # plinth
        s.rect(-179, -26, 358, 26, mix(C1, C0, .6)); s.rect(136, -26, 43, 26, C2); s.rect(-179, -28, 358, 4, C0); s.path('M-179 -13H179', stroke=C3, sw=2)
        # the great arch: white rim, orange tiled vault, lit hall
        s.path('M-73 0V-137A73 73 0 0 1 73 -137V0Z', C0); s.path('M-66 0V-137A66 66 0 0 1 66 -137V0Z', C3); s.path('M-63 0V-137A63 63 0 0 1 63 -137V0Z', C0)
        s.path('M-58 0V-137A58 58 0 0 1 58 -137V0Z', T3)
        cof = ''; co2 = ''
        for i in range(11):
            a0, a1 = math.pi + math.pi * (i + .12) / 11, math.pi + math.pi * (i + .88) / 11; am = (a0 + a1) / 2
            p = lambda a, r: (r * math.cos(a), -137 + r * math.sin(a)); cof += quad(p(a0, 56), p(a1, 56), p(a1, 44), p(a0, 44)); co2 += quad(p(a0 + .05, 53), p(a1 - .05, 53), p(a1 - .05, 47), p(a0 + .05, 47))
        for j in range(6): cof += box(-56, -133 + j * 19, 12, 15) + box(44, -133 + j * 19, 12, 15); co2 += box(-53, -130 + j * 19, 6, 9) + box(47, -130 + j * 19, 6, 9)
        s.path(cof, T1); s.path(co2, GL)
        s.path('M-42 -20V-137A42 42 0 0 1 42 -137V-20Z', s.grad('#ffd87a', '#ffb04a', '#f5833c')); s.path('M-42 -20V-137A42 42 0 0 1 -20 -173V-20Z', T1, opacity=.55)
        s.path('M-29 -128A29 29 0 0 1 29 -128Z', K3); s.path('M-25.5 -130A25.5 25.5 0 0 1 25.5 -130Z', '#fff7cf'); s.path('M0 -130V-156M0 -130L-18 -148M0 -130L18 -148', stroke=K3, sw=2.4)
        s.rect(-44, -127, 88, 9, C0); s.rect(-44, -119, 88, 2.6, C4); s.rect(-30, -117, 60, 90, C0); s.rect(24, -117, 6, 90, C3); s.path(''.join(box(-27.5 + a, -112 + i * 10, 3, 5) for i in range(8) for a in (0, 51)), T1); s.rect(-20, -108, 40, 82, K4); s.rect(-17.5, -105, 16, 24, GL); s.rect(1.5, -105, 16, 24, GL); s.rect(-17.5, -77, 16, 44, K2); s.rect(1.5, -77, 16, 44, K2); s.rect(-14, -72, 9, 20, GO); s.rect(5, -72, 9, 20, GO)
        # lantern in the vault
        s.line(0, -194, 0, -176, K4, 2.4); s.circle(0, -166, 19, '#fff6c8', opacity=.55); s.path('M-6 -174H6L8 -160H-8Z', GO); s.path('M-7.5 -176H7.5V-173H-7.5ZM-8 -160H8V-157H-8Z', K4); s.path('M-3 -172H3V-162H-3Z', '#fffbe6')
        # steps with cheek walls
        s.rect(-72, -4, 144, 28, C4)
        for j in range(8): w = 45 + j * 2.5; s.rect(-w, -26 + j * 6, 2 * w, 6.4, SN0 if j % 2 == 0 else SN2); s.rect(-w, -22.2 + j * 6, 2 * w, 2.4, C4)
        for q in (-1, 1): s.rect(66 if q > 0 else -82, -6, 16, 28, C1 if q < 0 else C2); s.rect(63 if q > 0 else -85, -10, 22, 6, SN0)
        # copper gable roof with a thin line of snow
        s.poly([(-196, -200), (-196, -209), (0, -307), (196, -209), (196, -200), (0, -286)], K3)
        s.poly([(-196, -207), (0, -305), (0, -294), (-178, -205)], K1); s.poly([(0, -305), (196, -207), (178, -205), (0, -294)], K2)
        d = ''
        for i in range(1, 15): q = i / 15; d += f'M{f1(-196*(1-q))} {f1(-209-98*q+2)}l5 7M{f1(196*(1-q))} {f1(-209-98*q+2)}l-5 7'
        s.path(d, stroke=K3, sw=2); s.path('M-172 -199L0 -284L172 -199', stroke=C0, sw=5); s.path('M-164 -197L0 -278L164 -197', stroke=C3, sw=2)
        s.poly([(-199, -209), (-74, -209), (-78, -199), (-192, -199)], K1); s.poly([(74, -209), (199, -209), (192, -199), (78, -199)], K2); s.path('M-192 -198H-78M78 -198H192', stroke=K4, sw=3); s.path('M-188 -194H-82M82 -194H188', stroke=C0, sw=4)
        s.path('M-198 -210L0 -309L198 -210', stroke=SN0, sw=5.5)
        # terrace wall
        for x0, x1 in ((-398, -82), (82, 380)): s.rect(x0, 0, x1 - x0, 24, C2); s.rect(x0, 15, x1 - x0, 9, C3); s.rect(x0 - 2, -4, x1 - x0 + 4, 6, SN0); s.path(''.join(f'M{f1(x0+i*31)} 3V23' for i in range(1, int((x1 - x0) / 31))), stroke=C3, sw=2)
# ------------------------------------------------------------------ winter trees: a growing rule, strokes grouped by thickness, colour given when placed
def bare(seed, h, depth=5, w0=.075, spread=.52, up=.10, start=.24, snow=False):
    """a leafless tree with its foot at 0,0. Returns (branches, snow on top of them)"""
    r = random.Random(seed); G = {}; S = {}
    def limb(x, y, a, L, w, k):
        kids = []; n = 4 if k >= depth - 1 else 3
        for i in range(n):
            a += r.uniform(-.13, .13) + (-math.pi / 2 - a) * up * .5; nx, ny = x + math.cos(a) * L / n, y + math.sin(a) * L / n; q = max(h * .0085, w * (1 - .13 * i)); q = round(q * 2.5) / 2.5
            mx, my = (x + nx) / 2 + r.uniform(-.05, .05) * L / n, (y + ny) / 2 + r.uniform(-.05, .05) * L / n
            G.setdefault(q, []).append(f'M{f1(x)} {f1(y)}Q{f1(mx)} {f1(my)} {f1(nx)} {f1(ny)}')
            if snow and q > h * .018 and abs(math.cos(a)) > .30: S.setdefault(round(q * .34, 1), []).append(f'M{f1(x)} {f1(y-q*.33)}Q{f1(mx)} {f1(my-q*.33)} {f1(nx)} {f1(ny-q*.33)}')
            x, y = nx, ny
            if k > 0 and (i > 0 or k < depth) and r.random() < (.95 if k > 1 else .8): kids.append((x, y, a, i))
        if k > 0:
            for (x1, y1, a1, i) in kids:
                q = 1 if (i + k) % 2 else -1; limb(x1, y1, a1 + q * r.uniform(.75, 1.25) * spread * 1.35, L * r.uniform(.52, .72) * (1.06 - .1 * i), w * .55, k - 1)
            for q in (-1, 1): limb(x, y, a + q * r.uniform(.45, .95) * spread, L * r.uniform(.62, .8), w * .66, k - 1)
    limb(0, 0, -math.pi / 2 + r.uniform(-.05, .05), h * start * 1.35, h * w0, depth)
    f = lambda D: ''.join(f'<path stroke-width="{f1(w)}" d="{"".join(v)}"/>' for w, v in sorted(D.items(), reverse=True))
    return f(G), f(S)
def treesym(seed, h=100, **kw): return symbol('<g fill="none" stroke-linecap="round" stroke-linejoin="round">' + bare(seed, h, **kw)[0] + '</g>')
TREE = [treesym(3, 100, depth=3, w0=.06), treesym(11, 100, depth=3, w0=.065, spread=.6), treesym(27, 100, depth=3, w0=.058, spread=.45)]
def wood(pts, col, seed=1, foot=None):
    """small bare trees: (x, foot y, height)"""
    r = random.Random(seed)
    for x, y, h in pts: use(r.choice(TREE), x, y, h / 100, kx=h / 100 * r.choice((-1, 1)), stroke=col); foot and s.ellipse(x, y + h * .02, h * .16, h * .035, foot)

# ------------------------------------------------------------------ clouds low over the hills, lit from below
def cloud(x, y, bars, col, lip, h=27):
    """flat winter cloud: bars = (dx, width) from the bottom up; the lowest bar catches the light"""
    f = lambda X, Y, W: f'M{f1(X-W/2)} {f1(Y)}a{h/2} {h/2} 0 0 1 0 {-h}h{f1(W)}a{h/2} {h/2} 0 0 1 0 {h}Z'
    s.path(''.join(f(x + dx, y - i * h * .8, w) for i, (dx, w) in enumerate(bars)), col); s.path(f(x + bars[0][0], y, bars[0][1]), lip)
cloud(250, 1262, ((0, 420), (60, 300), (-10, 200), (30, 90)), '#7f97d8', '#a9a2e4'); cloud(60, 1330, ((0, 300), (-40, 260), (10, 130)), '#d795df', '#ffa9cf'); cloud(470, 1318, ((0, 190), (24, 110)), '#d795df', '#ffa9cf')
cloud(1040, 1296, ((0, 260), (-20, 170), (10, 70)), '#c691e0', '#f3a1d8'); cloud(1452, 1240, ((0, 150), (24, 90)), '#86a0dc', '#aea6e6'); cloud(1640, 1330, ((0, 260), (-30, 150)), '#d795df', '#ffa9cf')

# ------------------------------------------------------------------ far hills and Downtown Pittsburgh
LIT, V0, V1, V2, V3 = '#ffd98a', '#9a8fe0', '#7f72cc', '#6457b2', '#4a3f94'
def hill(pts, col, edge=None):
    d = sm(pts); s.path(d + f'V1800H{f1(pts[0][0])}Z', col)
    if edge: s.path(d, stroke=edge, sw=5)
hill([(-20, 1356), (140, 1322), (320, 1338), (470, 1318), (640, 1344), (860, 1326), (1080, 1344), (1300, 1326), (1520, 1346), (1720, 1322)], '#a783d6')
def tower(x, y, w, h, top='flat', col=V1, seed=1, side=.68, win=(3, 5)):
    """a downtown tower: lit left plane, darker right plane, small windows"""
    L, T = x - w / 2, y - h; dk = darken(col, .24); lt = lighten(col, .22)
    if top == 'point': s.poly([(L, T + 1), (x, T - w * 1.15), (L + w, T + 1)], lt); s.poly([(x, T - w * 1.15), (L + w, T + 1), (L + w * side, T + 1)], dk)
    if top == 'step':
        for q, m in ((.74, .22), (.48, .44), (.24, .66)): s.rect(x - w * q / 2, T - w * m, w * q, w * .24, lt); s.rect(x + w * q * .18, T - w * m, w * q * .32, w * .24, dk)
        s.poly([(x - w * .13, T - w * .64), (x, T - w * .98), (x + w * .13, T - w * .64)], lt)
    if top == 'mansard': s.poly([(L, T + 1), (L + w * .16, T - w * .42), (L + w * .84, T - w * .42), (L + w, T + 1)], K2); s.poly([(L + w * .6, T - w * .42), (L + w * .84, T - w * .42), (L + w, T + 1), (L + w * side, T + 1)], K3)
    if top == 'castle':
        for i, q in enumerate((.0, .25, .5, .75, 1)): hh = w * (.42 if i in (0, 4) else .62 if i == 2 else .34); s.poly([(L + w * q - w * .09, T + 2), (L + w * q, T - hh), (L + w * q + w * .09, T + 2)], '#8fd9ec' if q < .6 else '#4d9cc4')
    s.rect(L, T, w, h, col); s.rect(L + w * side, T, w * (1 - side), h, dk); s.rect(L, T, max(2.6, w * .06), h, lt)
    r = random.Random(seed); nx, ny = win; a = b = ''
    for i in range(nx):
        for j in range(int(h / 11)):
            q = box(L + w * (.12 + .82 * i / nx), T + 6 + j * 11, w * .56 / nx, 5.5); 
            if r.random() < .46: a += q
            else: b += q
    s.path(b, dk); s.path(a, LIT)
for q in ((556, 1352, 34, 74, 'flat', V0, 1), (592, 1352, 32, 112, 'step', V1, 2), (640, 1352, 60, 170, 'flat', V2, 3, .7, (5, 5)), (690, 1354, 30, 92, 'flat', V0, 4), (724, 1354, 42, 132, 'mansard', V1, 5, .66, (4, 5)), (770, 1354, 44, 112, 'castle', '#5fa9d0', 6, .66, (4, 5)), (808, 1354, 28, 84, 'flat', V0, 7), (842, 1354, 38, 138, 'point', V1, 8), (884, 1354, 40, 98, 'step', V2, 9), (924, 1354, 34, 70, 'flat', V0, 10), (960, 1354, 40, 96, 'flat', V1, 11), (1000, 1354, 40, 60, 'flat', V2, 12)): tower(*q)
hill([(-20, 1392), (120, 1374), (330, 1366), (520, 1354), (700, 1350), (960, 1352), (1200, 1360), (1460, 1356), (1720, 1366)], '#8d68c2', '#b48ddc')
def houses(pts, w, seed):
    """a street of little houses stepping along a hillside"""
    r = random.Random(seed); s.path(sm([(x, y + 1) for x, y in pts]), stroke='#d9b2ec', sw=5); A = B = C = D = ''; (xa, ya), (xb, yb) = pts[0], pts[-1]; x = xa + w
    while x < xb - w:
        i = max(j for j, q in enumerate(pts[:-1]) if q[0] <= x); q = (x - pts[i][0]) / (pts[i + 1][0] - pts[i][0]); y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * q; h = w * r.uniform(.8, 1.15)
        A += box(x - w / 2, y - h, w, h); D += box(x + w * .2, y - h, w * .3, h); B += quad((x - w * .64, y - h + 1), (x, y - h - w * .62), (x + w * .64, y - h + 1)); C += box(x - w * .32, y - h * .72, w * .2, h * .34) + (box(x + w * .02, y - h * .72, w * .2, h * .34) if r.random() < .7 else ''); x += w * r.choice((1.12, 1.2, 1.9))
    s.path(A, r.choice(('#6d53b0', '#5f479f'))); s.path(D, '#4f3a8c'); s.path(B, SN1); s.path(C, LIT)
houses([(430, 1386), (560, 1378), (700, 1384), (860, 1376), (1000, 1384)], 17, 3); houses([(452, 1420), (560, 1410), (700, 1414), (820, 1404)], 20, 8)

# ------------------------------------------------------------------ the Cathedral of Learning across the hollow
def cathedral(X, Y, k):
    o = [(-58, 0), (-58, -172), (-52, -179), (-39, -179), (-37, -246), (-33, -248), (-33, -296), (-27, -304), (-26, -322), (-22, -327), (22, -327), (27, -321), (28, -304), (34, -296), (36, -250), (41, -245), (43, -180), (47, -176), (50, 0)]
    with s.at(X, Y, k):
        s.poly(o, V1); s.poly([(10, -327), (22, -327), (27, -321), (28, -304), (34, -296), (36, -250), (41, -245), (43, -180), (47, -176), (50, 0), (12, 0)], V2); s.poly([(-58, 0), (-58, -172), (-52, -179), (-39, -179), (-39, 0)], V0)
        s.path('M-33 -296V-248L-37 -246V-180M-26 -322L-27 -304L-33 -296', stroke='#b7adf0', sw=3); s.path('M-58 -172L-52 -179H-39', stroke='#d5cdfb', sw=3)
        g = ''.join(f'M{x} -4V-{t}' for x, t in ((-49, 172), (-31, 240), (-23, 300), (-14, 318), (-5, 322), (4, 322), (13, 318), (21, 300), (30, 246), (38, 238))); s.path(g, stroke=V2, sw=2.4, cap='butt'); s.path(''.join(f'M{x} -4V-{t}' for x, t in ((25, 300), (34, 240), (43, 172))), stroke=V3, sw=2.4, cap='butt')
        r = random.Random(4); a = ''; b = ''
        for x, t in ((-53.5, 168), (-45, 168), (-35, 232), (-27, 286), (-18.5, 310), (-9.5, 312), (-.5, 314), (8.5, 312), (17, 308), (25.5, 288), (34, 232), (42, 166)):
            for j in range(int(t / 9)):
                q = box(x - 1.7, -t + j * 9, 3.6, 5)
                if r.random() < .28: a += q
                elif r.random() < .5: b += q
        s.path(b, V3); s.path(a, LIT)
        for x, y, h in ((-9, -300, 24), (9, -300, 24), (-20, -224, 34), (0, -236, 44), (20, -224, 34), (-48, -150, 26), (0, -120, 52)): s.path(f'M{x-4.5} {y+h}V{y+6}Q{x-4} {y} {x} {y-4}Q{x+4} {y} {x+4.5} {y+6}V{y+h}Z', '#ffc35e' if (x + y) % 3 else LIT)
        s.path('M-22 -327H22', stroke='#d5cdfb', sw=3.4); s.path(''.join(quad((x - 2.6, -326), (x, -336), (x + 2.6, -326)) for x in (-21, -7, 7, 21)), V0)
cathedral(1606, 1486, 1.45)
s.rect(1400, 1392, 302, 200, '#8d68c2')                             # Oakland, behind the right wing
for q in ((1420, 1500, 60, 86, 'flat', V2, 21), (1486, 1500, 50, 62, 'flat', V1, 22), (1690, 1500, 60, 96, 'flat', V2, 23)): tower(*q)

# ------------------------------------------------------------------ Schenley Park and the glass houses of Phipps Conservatory
hill([(-20, 1440), (120, 1428), (300, 1434), (460, 1470), (640, 1500), (900, 1500)], '#c79be2', '#ecc4f0')
def glass(x0, x1, y, wall, rise, seed, ribs=6, cap=0):
    """a glass house: straight glass wall, bulging glass roof, white ribs"""
    m = (x0 + x1) / 2; w = (x1 - x0) / 2; t = y - wall; f = s.grad('#ffe9a0', '#ffc04a', '#ff8f6a')
    d = f'M{f1(x0)} {f1(y)}V{f1(t)}C{f1(x0+w*.02)} {f1(t-rise*.62)} {f1(m-w*.52)} {f1(t-rise*.86)} {f1(m-w*.22)} {f1(t-rise)}H{f1(m+w*.22)}C{f1(m+w*.52)} {f1(t-rise*.86)} {f1(x1-w*.02)} {f1(t-rise*.62)} {f1(x1)} {f1(t)}V{f1(y)}Z'; s.path(d, f)
    r = random.Random(seed); lv = ''
    for i in range(int(w / 7)): px = x0 + w * .16 + r.random() * w * 1.68; ph = (wall + rise * .45) * r.uniform(.45, .9); lv += f'M{f1(px)} {f1(y)}V{f1(y-ph)}' + ''.join(f'M{f1(px)} {f1(y-ph)}q{f1(q*.5)} -5 {f1(q)} {f1(4+abs(q)*.25)}' for q in (-11, -6, 6, 11))
    s.path(lv, stroke='#1f9b7c', sw=3)
    q = ''
    for i in range(ribs + 1):
        a = -1 + 2 * i / ribs; X = m + w * a; q += f'M{f1(X)} {f1(y)}V{f1(t)}' + (f'C{f1(m+w*a*.98)} {f1(t-rise*.62)} {f1(m+w*a*.56)} {f1(t-rise*.86)} {f1(m+w*a*.22)} {f1(t-rise)}')
    q += f'M{f1(x0)} {f1(t)}H{f1(x1)}M{f1(m-w*.80)} {f1(t-rise*.5)}H{f1(m+w*.80)}'; s.path(q, stroke='#fffaf2', sw=2.6); s.path(d, stroke='#fffaf2', sw=3.4)
    s.rect(m - w * .26, t - rise - 5, w * .52, 6, '#fffaf2', r=2)
    if cap: glasscap(m, t - rise - 4, w * .24, cap)
def glasscap(m, y, w, h): s.path(f'M{f1(m-w)} {f1(y)}V{f1(y-h*.45)}Q{f1(m-w*.8)} {f1(y-h)} {f1(m)} {f1(y-h*1.15)}Q{f1(m+w*.8)} {f1(y-h)} {f1(m+w)} {f1(y-h*.45)}V{f1(y)}Z', GL, stroke='#fffaf2', sw=2.6); s.path(f'M{f1(m)} {f1(y)}V{f1(y-h*1.1)}M{f1(m)} {f1(y-h*1.1)}v-9', stroke='#fffaf2', sw=2.6)
PY = 1454
s.ellipse(238, PY + 2, 196, 18, '#ffd9b8', opacity=.8)
wood([(384, 1458, 92), (424, 1468, 84)], '#7a55b2', 3)
with s.at(-24, 0):
    glass(168, 236, PY, 24, 40, 1, 5); glass(288, 356, PY, 24, 40, 2, 5); glass(136, 176, PY + 2, 22, 34, 5, 4, 10); glass(348, 388, PY + 2, 22, 34, 6, 4, 10); glass(214, 310, PY + 4, 40, 66, 3, 6, 18)
    s.path(arch(262, PY - 30, PY + 4, 11), '#fffaf2'); s.path(arch(262, PY - 25, PY + 4, 7), K3); s.rect(128, PY + 2, 268, 6, SN0)

# ------------------------------------------------------------------ Junction Hollow
s.path('M-4 1470C140 1462 300 1462 400 1478C470 1500 540 1520 900 1510V1900H-4Z', '#b07fd4')
s.path('M390 1486C480 1520 600 1530 900 1520V1900H300C430 1700 500 1600 390 1486Z', '#e9bbe8')           # hazy distance under the bridge
s.path('M520 1546C600 1530 700 1536 900 1540V1900H400Z', '#d49fdf')
s.path('M-4 1520C120 1506 250 1512 340 1532C400 1548 440 1566 470 1584C380 1640 200 1700 -4 1760Z', '#9a6ac8')
s.path('M-4 1586C110 1566 230 1572 320 1590C370 1602 400 1612 420 1622C300 1680 120 1730 -4 1770Z', '#7f53b4')
wood([(28, 1534, 112), (84, 1530, 96), (140, 1538, 112), (196, 1532, 92), (252, 1538, 106), (306, 1546, 98), (356, 1562, 96)], '#6040a0', 5)
wood([(4, 1610, 138), (64, 1606, 122), (126, 1612, 138), (186, 1604, 118), (244, 1612, 130), (300, 1620, 112)], '#432c82', 8)

# railroad in true perspective: horizon at 1350, unit = height of the eye above the rails
def pr(X, D, Z=0): k = 1700 / D; return 850 + X * k, 1350 + (1 - Z) * k
def cx(D): return -1.44 - (7.2 - D) * .215 + .010 * math.sin(D * 1.3)
s.path('M660 1530C560 1566 470 1604 330 1660C200 1708 80 1746 -4 1770V1960H760V1530Z', '#6a49a8')
s.path('M700 1560C640 1600 520 1660 380 1712C250 1758 120 1796 -4 1822V1960H760V1560Z', '#573a96')
s.path(quad(*[pr(cx(D) - .24, D) for D in [10.4 - i * .4 for i in range(18)]], *[pr(cx(D) + .26, D) for D in [3.6 + i * .4 for i in range(18)]]), '#d3abe2')
s.path(''.join(quad(pr(cx(D) - .17, D), pr(cx(D) + .17, D), pr(cx(D - .07) + .17, D - .07), pr(cx(D - .07) - .17, D - .07)) for D in [10.2 - i * .16 for i in range(41)]), '#4a2d7e')
for q in (-.1, .1): s.path(quad(*[pr(cx(D) + q - .013, D) for D in [10.4 - i * .4 for i in range(18)]], *[pr(cx(D) + q + .013, D) for D in [3.6 + i * .4 for i in range(18)]]), '#ffe3f2')
# the bike trail beside the rails
s.path(quad(*[pr(cx(D) + .50, D) for D in [9.6 - i * .4 for i in range(16)]], *[pr(cx(D) + .72, D) for D in [3.6 + i * .4 for i in range(16)]]), '#b78ad6'); s.path('M' + 'L'.join(f'{f1(a)} {f1(b)}' for a, b in [pr(cx(D) + .72, D) for D in [3.6 + i * .4 for i in range(16)]]), stroke='#e3bdf0', sw=4)

# ------------------------------------------------------------------ a freight train rolling out of the hollow
def bx3(D0, D1, hw, z0, z1, col, front=None, top=None, side=None):
    """a box on the rails from D0 (near) to D1 (far): near end, long side facing us, top"""
    a, b = cx(D0), cx(D1); L = math.hypot(b - a, D1 - D0); nx, ny = (D1 - D0) / L * hw, -(b - a) / L * hw
    A, B, C, E = (a - nx, D0 - ny), (a + nx, D0 + ny), (b + nx, D1 + ny), (b - nx, D1 - ny)
    f = lambda p, z: pr(p[0], p[1], z); s.path(quad(f(A, z1), f(B, z1), f(C, z1), f(E, z1)), top or lighten(col, .5)); s.path(quad(f(B, z0), f(C, z0), f(C, z1), f(B, z1)), side or darken(col, .16)); s.path(quad(f(A, z0), f(B, z0), f(B, z1), f(A, z1)), front or col)
    def on(u, z, face='side'):                                       # a point on the side (u 0..1 from near to far) or on the front (u 0..1 left to right)
        p, q = (B, C) if face == 'side' else (A, B); return f((p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u), z)
    return on
def panel(on, u0, u1, z0, z1, col, face='side'): s.path(quad(on(u0, z0, face), on(u1, z0, face), on(u1, z1, face), on(u0, z1, face)), col)
def wheels(D0, D1):
    on = bx3(D0, D1, .098, .035, .075, INK, top=INK, side='#161a44')
    for u in (.10, .22, .78, .90): x, y = on(u, .035); k = 1700 / (D0 + (D1 - D0) * u); s.ellipse(x, y - k * .012, k * .026, k * .036, '#2a2a5c'); s.ellipse(x, y - k * .012, k * .012, k * .018, '#8f86c8')
def boxcar(D0, D1, col, kind):
    wheels(D0, D1)
    if kind == 'tank':
        on = bx3(D0 + .03, D1 - .03, .085, .085, .28, col, top='#ffffff'); panel(on, 0, 1, .19, .245, '#ffffff'); panel(on, 0, 1, .085, .125, '#a99acb'); panel(on, .46, .56, .27, .31, '#cdbfe6'); panel(on, .30, .34, .085, .28, '#b7a8da'); panel(on, .68, .72, .085, .28, '#b7a8da')
    else:
        on = bx3(D0, D1, .108, .085, .31, col, top=SN0); n = 9
        for i in range(n): panel(on, (i + .42) / n, (i + .62) / n, .10, .295, darken(col, .30))
        panel(on, 0, 1, .29, .31, lighten(col, .15)); panel(on, 0, 1, .085, .105, darken(col, .42))
        if kind == 'door': panel(on, .38, .62, .10, .285, lighten(col, .18)); panel(on, .49, .51, .10, .285, darken(col, .34))
def engine(D0):
    N, G = '#3a4fe0', '#ffc23a'; wheels(D0, D0 + 1.02)
    bx3(D0 - .02, D0 + 1.04, .105, .075, .098, G, top=SN2, side='#e39a1f')
    on = bx3(D0 + .33, D0 + 1.0, .078, .098, .295, N, top=SN0); panel(on, 0, 1, .098, .135, G); panel(on, .1, .42, .19, .27, '#22309a'); panel(on, .5, .9, .17, .27, '#22309a')
    for i in range(6): panel(on, .52 + i * .065, .54 + i * .065, .17, .27, '#6d80ff')
    on = bx3(D0 + .13, D0 + .33, .1, .098, .335, N, top=SN0); panel(on, 0, 1, .098, .135, G); panel(on, .18, .8, .225, .30, GL); panel(on, .06, .46, .235, .305, GL, 'front'); panel(on, .54, .94, .235, .305, GL, 'front'); panel(on, 0, 1, .098, .15, G, 'front')
    on = bx3(D0, D0 + .13, .08, .098, .215, G, top=lighten(G, .5), side='#e39a1f'); panel(on, .0, 1, .12, .15, N, 'front'); panel(on, 0, 1, .12, .15, '#22309a')
    for u in (.3, .7): x, y = on(u, .185, 'front'); s.circle(x, y, 13, '#fff6cf', opacity=.5); s.circle(x, y, 6, '#ffffff')
for D0, D1, col, kind in ((9.24, 10.1, '#ff5a78', 'rib'), (8.38, 9.18, '#ffc23a', 'door'), (7.50, 8.32, '#ff8a4a', 'rib')): boxcar(D0, D1, col, kind)

# ------------------------------------------------------------------ Schenley Bridge, a steel arch over the hollow
def bridge(x0, x1, y0, y1):
    yd = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0); st, sl, sd = '#2b6bb0', '#8fe0ea', '#234a86'; m, hs = 520, 164; top = 1466; foot = 1590
    ar = lambda x, o=0: top + (foot - top) * ((x - m) / hs) ** 2 + o
    for x in (m - hs - 14, m + hs + 14): s.rect(x - 17, yd(x), 34, foot + 14 - yd(x), '#ecd6f2'); s.rect(x + 5, yd(x), 12, foot + 14 - yd(x), '#b795d8'); s.rect(x - 22, yd(x) + 16, 44, 9, SN0); s.rect(x - 21, foot - 4, 42, 26, '#b795d8'); s.rect(x - 24, foot - 9, 48, 8, SN0)
    s.path(''.join(f'M{f1(x)} {f1(yd(x)+8)}V{f1(ar(x))}' for x in [m - hs + 6 + i * 21.7 for i in range(15)]), stroke=st, sw=4, cap='butt')
    X = [m - hs + i * hs / 10 for i in range(21)]
    s.path('M' + 'L'.join(f'{f1(x)} {f1(ar(x))}' for x in X), stroke=st, sw=8); s.path('M' + 'L'.join(f'{f1(x)} {f1(ar(x,17))}' for x in X), stroke=st, sw=7)
    s.path(''.join(f'M{f1(a)} {f1(ar(a))}L{f1(b)} {f1(ar(b,17))}M{f1(b)} {f1(ar(b))}L{f1(a)} {f1(ar(a,17))}' for a, b in zip(X, X[1:])), stroke=st, sw=2.6); s.path('M' + 'L'.join(f'{f1(x)} {f1(ar(x)-3)}' for x in X[:13]), stroke=sl, sw=2.8)
    s.path(quad((x0, yd(x0) - 1), (x1, yd(x1) - 1), (x1, yd(x1) + 13), (x0, yd(x0) + 13)), sd); s.path(f'M{x0} {f1(yd(x0)+1)}L{x1} {f1(yd(x1)+1)}', stroke=SN0, sw=5)
    bx = 590; by = yd(bx) - 1; s.rect(bx, by - 26, 70, 22, '#ff6d4a', r=4); s.rect(bx, by - 11, 70, 4, SN0); s.path(''.join(box(bx + 6 + i * 12.2, by - 22, 8.6, 8.6) for i in range(5)), GL); s.path(ball(bx + 15, by - 4, 5.4) + ball(bx + 55, by - 4, 5.4), INK); s.path(ball(bx + 15, by - 4, 2) + ball(bx + 55, by - 4, 2), SN2)
    s.path(''.join(f'M{f1(x)} {f1(yd(x)-1)}v-10' for x in range(int(x0), int(x1), 12)), stroke=sd, sw=2.2, cap='butt'); s.path(f'M{x0} {f1(yd(x0)-11)}L{x1} {f1(yd(x1)-11)}', stroke=sd, sw=3)
    for x in (392, 474, 556, 692): s.line(x, yd(x), x, yd(x) - 40, sd, 3.4); s.circle(x, yd(x) - 43, 13, GL, opacity=.38); s.circle(x, yd(x) - 43, 5.6, GL)
bridge(330, 800, 1458, 1442)
for D0, D1, col, kind in ((6.62, 7.42, '#2fc0b4', 'door'), (5.74, 6.54, '#f4ecfb', 'tank')): boxcar(D0, D1, col, kind)
engine(4.66)
def cyclist(x, y, k):
    with s.at(x, y, k):
        s.ellipse(4, 1, 30, 4, '#3f2a7c', opacity=.6); s.circle(-15, -11, 10, 'none', stroke=INK, sw=3); s.circle(17, -11, 10, 'none', stroke=INK, sw=3); s.path('M-15 -11L-8 -30L-14 -33M-8 -28L8 -26L17 -11L2 -11L-8 -28M8 -26L6 -33M2 -11L8 -26', stroke='#ff5577', sw=3.2)
        s.path('M8 -36L-1 -24L2 -11', stroke='#2b2f86', sw=6); s.path('M9 -38C12 -50 6 -58 -2 -60L-7 -54C-2 -50 0 -44 1 -36Z', '#19b6ae'); s.path('M-3 -55L-13 -35', stroke='#128f8c', sw=5); s.circle(-8, -65, 7, '#c68642'); s.path('M-16 -66A8.4 8.4 0 0 1 1 -66Z', '#ffc02e'); s.circle(-20, -30, 6, GL, opacity=.6); s.circle(-20, -30, 3, '#ffffff')
cyclist(392, 1700, .86)
s.path('M420 1704Q470 1688 520 1668M452 1716Q486 1704 512 1692M560 1640Q590 1628 620 1612', stroke='#8f6cc9', sw=7)
wood([(600, 1668, 96), (654, 1652, 108)], '#3f2a7c', 4, '#8f66c6'); wood([(708, 1650, 150)], PL2, 9, SN2)

# ------------------------------------------------------------------ the campus lawn on the high ground
EDGE = [(742, 1650), (660, 1678), (560, 1716), (440, 1754), (300, 1790), (150, 1820), (-10, 1846)]
s.path(sm(EDGE) + 'V2204H1704V1640H742Z', vgrad(1640, 1900, [(1640, '#ffbfda'), (1740, SN2), (1900, SN1)]))
for j, (h, col) in enumerate(((1, C3), (.62, C2))):                   # low stone wall along the drop
    up = [(x, y - (12 + (742 - x) * .020) * h) for x, y in EDGE]; s.path(sm(EDGE) + 'L' + sm(up[::-1])[1:] + 'Z', col)
s.path(''.join(f'M{f1(x)} {f1(y)}V{f1(y-(12+(742-x)*.02))}' for x, y in [(EDGE[i][0] + (EDGE[i + 1][0] - EDGE[i][0]) * q, EDGE[i][1] + (EDGE[i + 1][1] - EDGE[i][1]) * q) for i in range(6) for q in (.0, .33, .67)]), stroke=C4, sw=2.4, cap='butt')
s.path(sm([(x, y - (14 + (742 - x) * .020)) for x, y in EDGE]), stroke=SN0, sw=9); s.path(sm([(x, y + 3) for x, y in EDGE]), stroke=SN3, sw=6)
hamerschlag(1240, 1621, 1.29)
s.rect(720, 1650, 984, 7, SN3)

# swept path from the great arch to the Fence
L_ = [(1166, 1650), (1130, 1700), (1006, 1762), (830, 1826), (640, 1920)]; R_ = [(1316, 1650), (1312, 1700), (1240, 1766), (1120, 1834), (1010, 1930)]
PATH = sm(L_) + 'L' + sm(R_[::-1])[1:] + 'Z'; s.path(PATH, '#cf93c6'); cp = s.clip(f'<path d="{PATH}"/>'); s.raw(f'<g clip-path="{cp}">')
s.ellipse(1240, 1650, 170, 66, '#ffc48f'); s.ellipse(1240, 1646, 112, 38, '#ffe0a0')
s.path(''.join(f'M{f1(1170-(y-1650)*2.7)} {y}H1330' for y in (1662, 1676, 1692, 1710, 1730, 1752, 1776, 1802, 1830, 1860)), stroke='#b97bbb', sw=3, cap='butt', opacity=.8)
s.path(''.join(f'M{f1(xa)} {y}L{f1(xa-(y2-y)*.62)} {y2}' for i, (y, y2) in enumerate(zip((1650, 1662, 1676, 1692, 1710, 1730, 1752, 1776, 1802, 1830), (1662, 1676, 1692, 1710, 1730, 1752, 1776, 1802, 1830, 1860))) for j in range(12) for xa in (640 + j * 62 + (i % 2) * 31 + (1860 - y) * .3,)), stroke='#b97bbb', sw=2.4, cap='butt', opacity=.7); s.raw('</g>')
s.path(sm(L_), stroke=SN0, sw=7); s.path(sm(R_), stroke=SN0, sw=7)

def shrub(x, y, w, seed):
    """clipped evergreen with a cap of snow"""
    r = random.Random(seed); h = w * .62; s.ellipse(x + w * .12, y, w * .62, h * .16, SN3); s.path(f'M{f1(x-w/2)} {f1(y)}C{f1(x-w*.62)} {f1(y-h*.7)} {f1(x-w*.28)} {f1(y-h*1.05)} {f1(x)} {f1(y-h)}C{f1(x+w*.30)} {f1(y-h*1.05)} {f1(x+w*.62)} {f1(y-h*.7)} {f1(x+w/2)} {f1(y)}Z', '#178a7d'); s.path(f'M{f1(x+w*.1)} {f1(y-h)}C{f1(x+w*.36)} {f1(y-h)} {f1(x+w*.62)} {f1(y-h*.7)} {f1(x+w/2)} {f1(y)}H{f1(x+w*.16)}C{f1(x+w*.34)} {f1(y-h*.4)} {f1(x+w*.3)} {f1(y-h*.8)} {f1(x+w*.1)} {f1(y-h)}Z', '#0f6267')
    s.path(f'M{f1(x-w*.44)} {f1(y-h*.62)}C{f1(x-w*.36)} {f1(y-h*1.1)} {f1(x+w*.36)} {f1(y-h*1.16)} {f1(x+w*.42)} {f1(y-h*.64)}Q{f1(x+w*.30)} {f1(y-h*.5)} {f1(x+w*.20)} {f1(y-h*.66)}T{f1(x-w*.06)} {f1(y-h*.62)}T{f1(x-w*.44)} {f1(y-h*.62)}Z', SN0)
for x, w in ((776, 60), (838, 48), (892, 62), (956, 50), (1012, 60), (1068, 46), (1410, 48), (1466, 60), (1528, 50), (1586, 62), (1650, 54)): shrub(x, 1656, w, x)

def lamp(x, y, h):
    """campus lamp with its pool of light"""
    s.ellipse(x, y + 2, h * .52, h * .10, '#fff1b8', opacity=.75); s.circle(x, y - h * .90, h * .25, GL, opacity=.34); s.circle(x, y - h * .90, h * .16, GL, opacity=.5)
    s.path(f'M{f1(x)} {f1(y-2)}V{f1(y-h*.80)}', stroke=INK, sw=h * .045, cap='butt'); s.rect(x - h * .05, y - h * .08, h * .10, h * .08, INK, r=2); s.path(f'M{f1(x-h*.03)} {f1(y-h*.70)}L{f1(x-h*.07)} {f1(y-h*.82)}H{f1(x+h*.07)}L{f1(x+h*.03)} {f1(y-h*.70)}Z', INK)
    s.circle(x, y - h * .90, h * .092, '#fffbe2'); s.path(f'M{f1(x-h*.062)} {f1(y-h*.968)}Q{f1(x)} {f1(y-h*1.06)} {f1(x+h*.062)} {f1(y-h*.968)}Z', INK); s.path(f'M{f1(x-h*.05)} {f1(y-h*.985)}Q{f1(x)} {f1(y-h*1.05)} {f1(x+h*.05)} {f1(y-h*.985)}', stroke=SN0, sw=h * .022)

def limbtree(limbs, seed, depth=2, step=46, tw=(46, 92), wmin=2.6):
    """a drawn tree: every limb is (points, width at foot, width at tip); twigs grow from it by rule. Returns branches and snow."""
    r = random.Random(seed); G = {}; S = {}
    def put(D, w, d): D.setdefault(round(max(wmin, w) * 2) / 2, []).append(d)
    def twig(x, y, a, L, w, k):
        n = 3
        for i in range(n):
            a += r.uniform(-.16, .16) + (-math.pi / 2 - a) * .07; nx, ny = x + math.cos(a) * L / n, y + math.sin(a) * L / n; put(G, w * (1 - .16 * i), f'M{f1(x)} {f1(y)}L{f1(nx)} {f1(ny)}'); x, y = nx, ny
            if k and i: q = 1 if (i + k + seed) % 2 else -1; twig(x, y, a + q * r.uniform(.5, .85), L * r.uniform(.5, .66), w * .66, k - 1)
        if k: twig(x, y, a + r.choice((-1, 1)) * r.uniform(.25, .5), L * .55, w * .62, 0)
    for pts, w0, w1, bare_to in limbs:
        P = []                                                        # smooth samples along the limb
        for i in range(len(pts) - 1):
            a, b, c, e = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
            for j in range(6): q = j / 6; h = lambda k: .5 * (2 * b[k] + (c[k] - a[k]) * q + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * q * q + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * q ** 3); P.append((h(0), h(1)))
        P.append(pts[-1]); N = len(P) - 1; W = [w0 + (w1 - w0) * (i / N) ** .8 for i in range(N + 1)]; up, dn = [], []
        for i, (x, y) in enumerate(P):
            a, b = P[max(0, i - 1)], P[min(N, i + 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; nx, ny = (b[1] - a[1]) / l, -(b[0] - a[0]) / l; up.append((x + nx * W[i] / 2, y + ny * W[i] / 2)); dn.append((x - nx * W[i] / 2, y - ny * W[i] / 2))
            if i and abs(b[0] - a[0]) > .62 * abs(b[1] - a[1]) and W[i] > 6: s_ = -1 if ny > 0 else 1; put(S, max(3, W[i] * .30), f'M{f1(P[i-1][0]+s_*nx*W[i]*.32)} {f1(P[i-1][1]+s_*ny*W[i]*.32)}L{f1(x+s_*nx*W[i]*.32)} {f1(y+s_*ny*W[i]*.32)}')
        G.setdefault('fill', []).append('M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in up + dn[::-1]) + 'Z'); acc = 0; side = 1
        for i in range(1, N + 1):
            acc += math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])
            if acc > step and i / N > bare_to: acc = r.uniform(-8, 8); a = math.atan2(P[i][1] - P[i - 1][1], P[i][0] - P[i - 1][0]); twig(P[i][0], P[i][1], a + side * r.uniform(.6, .95), r.uniform(*tw) * (1.15 - .5 * i / N) * (.42 if math.sin(a + side * .75) > .05 else 1), max(wmin, W[i] * .46), depth if math.sin(a + side * .75) <= .05 else 0); side = -side
        twig(*P[-1], math.atan2(P[-1][1] - P[-2][1], P[-1][0] - P[-2][0]), tw[0], w1 * .8, max(0, depth - 1))
    fl = G.pop('fill'); f = lambda D: ''.join(f'<path stroke-width="{f1(w)}" d="{"".join(v)}"/>' for w, v in sorted(D.items(), reverse=True))
    return ''.join(f'<path stroke-width="1" d="{d}"/>' for d in fl), f(G), f(S)
def puttree(T, col, snow, at=''): s.raw(f'<g {at} stroke-linecap="round" stroke-linejoin="round"><g fill="{col}" stroke="{col}">{T[0]}</g><g fill="none" stroke="{col}">{T[1]}</g><g fill="none" stroke="{snow}">{T[2]}</g></g>')
LAWN = limbtree([([(0, 0), (-2, -60), (4, -120), (0, -190), (8, -262)], 21, 5, .42), ([(2, -96), (34, -138), (66, -160), (96, -206)], 11, 4, .25), ([(2, -112), (-30, -150), (-62, -172), (-88, -214)], 11, 4, .25), ([(2, -160), (26, -196), (44, -240)], 8, 3.6, .3), ([(1, -170), (-22, -204), (-34, -250)], 8, 3.6, .3)], 7, depth=1, step=25, tw=(28, 52), wmin=2.4)
LAWN2 = symbol(f'<g stroke-linecap="round" stroke-linejoin="round"><g fill="{PL2}" stroke="{PL2}">{LAWN[0]}</g><g fill="none" stroke="{PL2}">{LAWN[1]}</g><g fill="none" stroke="#f2c4e4">{LAWN[2]}</g></g>')
def lawntree(x, y, h, fl=1):
    s.ellipse(x + h * .18, y + 2, h * .30, h * .034, SN3); use(LAWN2, x, y, h / 270, kx=fl * h / 270); s.ellipse(x, y + 1, h * .09, h * .022, SN0)
lawntree(846, 1712, 262); lawntree(1566, 1722, 290, -1)
lamp(1100, 1706, 104); lamp(1376, 1708, 104); lamp(968, 1772, 124)

def kid(x, y, h, coat, legs, skin, hat, flip=False, bag=None, scarf=None):
    """a student in winter clothes, 100 units tall"""
    s.ellipse(x + h * .10, y, h * .26, h * .05, SN4, opacity=.7)
    with s.at(x, y, h / 100, 0, flip):
        s.path('M-5 -40L-13 -4M5 -40L11 -4', stroke=legs, sw=10); s.path('M-22 1Q-22 -8 -12 -8H-7V1ZM4 1V-8H10Q19 -7 19 1Z', INK)
        if bag: s.rect(6, -78, 17, 32, bag, r=7); s.rect(15, -78, 8, 32, darken(bag, .22), r=5)
        s.path('M-14 -80C-19 -64 -19 -46 -20 -33H17C17 -48 17 -66 12 -80Q-1 -88 -14 -80Z', coat); s.path('M4 -83L12 -80C17 -66 17 -48 17 -33H7C9 -52 8 -68 4 -83Z', darken(coat, .2)); s.path('M-8 -72Q-20 -60 -25 -48', stroke=darken(coat, .12), sw=9); s.circle(-26, -46, 4.6, skin)
        s.circle(-2, -92, 11, skin); s.path('M-14 -95C-14 -112 11 -112 10 -93Q-2 -99 -14 -95Z', hat); s.circle(-2, -109, 4.4, lighten(hat, .5))
        if scarf: s.rect(-13, -84, 23, 7, scarf, r=3.5); s.rect(4, -82, 7, 20, scarf, r=3)
kid(1262, 1716, 64, '#ff5577', '#2b2f86', '#8d5a3b', '#ffc02e', bag='#19b6ae'); kid(1208, 1720, 62, '#ffb71f', '#4a2a86', '#f1c19b', '#e0325f', True, scarf='#3a4fe0')
kid(1034, 1802, 80, '#3a66f2', '#2b1a56', '#c68642', '#ff6b3d', bag='#ff5577', scarf='#ffd25a')

def deer(x, y, h, flip=False, spots=False):
    """a doe, 100 units tall, facing left"""
    c, d_, l_ = '#b5673f', '#8a4632', '#ffe6d2'
    s.ellipse(x + h * .06, y, h * .42, h * .05, SN4, opacity=.6)
    with s.at(x, y, h / 100, 0, flip):
        s.path('M-17 -42L-19 0M34 -44Q40 -24 35 0', stroke=d_, sw=5.4); s.path('M-25 -44L-29 0M26 -42Q33 -24 27 0', stroke=c, sw=6)
        s.path('M-32 -56C-34 -68 -38 -80 -46 -88L-60 -86C-66 -87 -67 -92 -62 -94L-48 -102C-42 -106 -34 -102 -32 -95C-28 -84 -22 -76 -12 -74C6 -70 22 -76 36 -70C46 -65 46 -52 40 -44C24 -36 -4 -36 -20 -40C-29 -43 -32 -50 -32 -56Z', c); s.path('M-30 -50C-14 -40 14 -40 40 -50C38 -46 34 -42 30 -41C14 -36 -8 -37 -20 -40C-26 -42 -29 -46 -30 -50Z', l_); s.path('M-43 -88C-36 -80 -34 -70 -31 -60L-26 -66C-29 -78 -34 -86 -40 -90Z', l_)
        s.path('M-40 -103C-44 -114 -40 -122 -34 -124C-30 -116 -32 -108 -35 -102Z', d_); s.path('M-35 -101C-32 -112 -24 -118 -18 -116C-18 -108 -26 -100 -33 -98Z', c); s.circle(-49, -96, 2.6, INK); s.circle(-64, -91, 3, INK); s.path('M39 -66C48 -66 51 -56 47 -48L40 -54Z', '#ffffff')
        if spots: s.path(ball(-6, -64, 2.6) + ball(4, -58, 2.4) + ball(13, -65, 2.6) + ball(22, -59, 2.4) + ball(30, -65, 2.4) + ball(-2, -53, 2), l_)
s.path('M1396 1742Q1440 1730 1486 1738M1430 1756Q1452 1750 1476 1754M690 1748Q750 1728 806 1738M640 1790Q700 1768 760 1776M1240 1800Q1290 1786 1346 1790', stroke=SN3, sw=6)
deer(1482, 1766, 92, True); deer(1632, 1766, 66, False)          # by winter a young deer has lost its spots

# ------------------------------------------------------------------ the crow tree
CT = limbtree([
    ([(52, 1920), (60, 1800), (50, 1680), (56, 1560), (44, 1440), (58, 1330), (52, 1230), (76, 1150), (70, 1082)], 62, 9, .66),
    ([(50, 1400), (96, 1336), (166, 1292), (238, 1268), (312, 1226), (392, 1212)], 30, 7, .30),
    ([(56, 1300), (104, 1226), (160, 1186), (204, 1128), (262, 1092)], 22, 6, .28),
    ([(48, 1470), (14, 1410), (-30, 1360), (-80, 1330)], 26, 12, .5), ([(54, 1260), (22, 1190), (2, 1130), (-22, 1080)], 16, 6, .35)], 12, depth=2, step=50, tw=(48, 88), wmin=3)
puttree(CT, PL, '#f3c3e4'); s.path('M46 1780Q56 1720 42 1650M64 1640Q56 1580 62 1520M40 1560Q46 1520 40 1484M58 1840Q66 1800 60 1760', stroke=PL3, sw=5)

# ------------------------------------------------------------------ crows
CB, CW, CL = '#0c1734', '#2b3f78', '#5b78bf'
FLY = [symbol(f'<path d="M-16 -6C-22 -24 -34 -42 -52 -58L-40 -56L-48 -70L-32 -62L-34 -78L-20 -66L-16 -80L-6 -62C2 -44 8 -26 10 -6Z" fill="{CW}"/><path d="M-62 5L-45 -4C-40 -13 -28 -14 -20 -9C-4 -8 16 -6 34 2L66 3L71 11L62 18L38 15C22 23 -4 24 -22 16C-32 14 -40 10 -45 6Z" fill="{CB}"/><path d="M-8 -3C-2 -24 10 -44 26 -62L29 -50L43 -66L42 -52L58 -60L53 -46L69 -48L57 -34C47 -20 36 -8 22 7Z" fill="{CB}"/><circle cx="-35" cy="-4" r="2.6" fill="#ffffff"/>'),
       symbol(f'<path d="M-20 4C-26 20 -26 38 -18 56L-12 46L-5 60L0 46L10 54C10 36 8 18 2 4Z" fill="{CW}"/><path d="M-62 3L-45 -5C-40 -14 -28 -15 -20 -10C-4 -9 16 -7 34 1L66 -2L72 6L64 14L38 14C22 21 -4 21 -22 14C-32 12 -40 9 -45 5Z" fill="{CB}"/><path d="M-10 0C-8 22 2 44 18 64L22 51L34 66L36 50L50 60L47 44L62 48C54 28 40 10 24 0Z" fill="{CB}"/><circle cx="-35" cy="-5" r="2.6" fill="#ffffff"/>'),
       symbol(f'<path d="M-8 -6C-20 -16 -36 -22 -50 -20L-66 -22L-60 -13L-76 -10L-62 -3L-74 4L-56 6C-42 2 -26 4 -10 10Z" fill="{CB}"/><path d="M6 -6C18 -18 34 -26 50 -26L64 -32L61 -21L77 -22L65 -11L77 -5L60 0C46 -2 30 2 14 10Z" fill="{CW}"/><path d="M-26 -2L-14 -9C-10 -17 2 -17 7 -9C14 -4 18 4 20 14L30 30L18 28L8 32L4 18C-6 16 -14 8 -16 0Z" fill="{CB}"/><circle cx="-7" cy="-9" r="2.4" fill="#ffffff"/>')]
SIT = symbol(f'<path d="M-3 -6V13M8 -5V13" stroke="{CB}" stroke-width="4.4"/><path d="M-62 -58C-53 -65 -47 -69 -43 -71C-37 -86 -16 -87 -8 -71C4 -60 16 -46 26 -30L64 6C66 12 57 16 51 14L24 -2C14 3 0 3 -8 -3C-26 -10 -36 -30 -35 -48C-37 -53 -43 -55 -62 -58Z" fill="{CB}"/><path d="M-13 -47C4 -50 22 -33 46 2C30 3 5 0 -7 -14C-17 -26 -19 -40 -13 -47Z" fill="{CW}"/><path d="M-6 -38C6 -34 18 -22 28 -8M-8 -26C2 -20 10 -12 18 -5" stroke="{CL}" stroke-width="3.4" stroke-linecap="round" fill="none"/><circle cx="-28" cy="-70" r="4.6" fill="#ffffff"/><circle cx="-29.5" cy="-70" r="2.5" fill="{CB}"/>')
for x, y, k, p in FLOCK: use(FLY[p], x, y, k, rot=(-6, 4, -3)[p])
for x, y, k, q in ((214, 1262, .62, 1), (334, 1206, .66, -1), (166, 1172, .56, -1), (90, 1328, .50, 1)): use(SIT, x, y, k, kx=q * k)

# ------------------------------------------------------------------ foreground bank of snow
s.path('M-4 1922C160 1884 340 1876 520 1884C760 1892 1000 1862 1240 1838C1440 1820 1600 1812 1704 1810V2204H-4Z', vgrad(1810, 2204, [(1810, '#fff3f8'), (1980, SN1), (2204, '#ffc7de')]))
s.path('M-4 1922C160 1884 340 1876 520 1884C760 1892 1000 1862 1240 1838C1440 1820 1600 1812 1704 1810', stroke=SN0, sw=8)

# ------------------------------------------------------------------ the Fence: fat posts and rails under hundreds of coats of paint
HZ, FX, FY, FH, SL = 1350, 898, 2098, 256, .000232
def fk(x): return 1 - (x - FX) * SL
def fy(x, v): k = fk(x); return HZ + (FY - HZ) * k - FH * k * (1 - v)
def rail(x0, x1, v0, v1, col, seed, dk):
    r = random.Random(seed); n = int((x1 - x0) / 30); X = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; top = [(x, fy(x, v0) + r.uniform(-2, 2)) for x in X]
    d = sm(top) + f'L{f1(x1)} {f1(fy(x1,v1))}'; x = x1; y = fy(x1, v1)
    while x > x0 + 30:                                                # hanging drips
        w = r.uniform(7, 13); nx = max(x0 + 4, x - r.uniform(24, 52)); ny = fy(nx, v1) + r.uniform(-2, 3); l = r.choice((3, 5, 8, 12, 17, 24)) * r.uniform(.8, 1.2)
        d += f'Q{f1((x+nx+w)/2)} {f1((y+ny)/2-5)} {f1(nx+w/2)} {f1(ny)}v{f1(l)}a{f1(w/2)} {f1(w/2)} 0 0 1 {f1(-w)} 0V{f1(ny)}'; x, y = nx - w / 2, ny
    s.path(d + f'L{f1(x0)} {f1(fy(x0,v1))}Z', dk); m = v0 + (v1 - v0) * .64
    lo = [(x, fy(x, m) + r.uniform(-4, 4)) for x in X]; s.path(sm(top) + 'L' + sm(lo[::-1])[1:] + 'Z', col)
    return X
def gloss(x0, x1, v, col, seed, w=8):
    r = random.Random(seed); d = ''; x = x0 + 14
    while x < x1 - 30: l = r.uniform(24, 110); l = min(l, x1 - 14 - x); d += f'M{f1(x)} {f1(fy(x,v))}Q{f1(x+l/2)} {f1(fy(x+l/2,v)-1.5)} {f1(x+l)} {f1(fy(x+l,v))}'; x += l + r.uniform(18, 46)
    s.path(d, stroke=lighten(col, .62), sw=w)
def post(x, base, bands, cap):
    """a paint-swollen post; bands = (v0, v1, colour) curve round it"""
    k = fk(x) * FH / 250; y = fy(x, 1)
    P = 'M-52 2C-62 -4 -54 -20 -52 -36C-57 -66 -51 -92 -53 -120C-57 -150 -49 -178 -51 -198C-63 -206 -61 -244 -32 -249C-10 -254 14 -253 34 -248C60 -243 61 -208 51 -198C50 -170 56 -150 53 -118C51 -90 55 -62 51 -36C54 -18 62 -4 52 2C30 11 -30 11 -52 2Z'
    s.ellipse(x + 40 * k, y + 4, 92 * k, 13 * k, SN4, opacity=.55); cp = s.clip(f'<path d="{P}"/>')
    with s.at(x, y, k):
        s.path(P, base); s.raw(f'<g clip-path="{cp}">')
        for a, b, q in bands: ya, yb = -250 * (1 - a), -250 * (1 - b); s.path(f'M-70 {f1(ya)}C-40 {f1(ya+11)} 34 {f1(ya+12)} 70 {f1(ya)}V{f1(yb)}C34 {f1(yb+13)} -40 {f1(yb+10)} -70 {f1(yb)}Z', q)
        s.path('M-70 -204C-40 -192 40 -192 70 -204V-260H-70Z', cap); s.path('M-58 -206C-36 -196 36 -196 58 -206', stroke=darken(cap, .3), sw=5)
        s.path('M22 -258C48 -240 40 -210 28 -196C32 -150 26 -110 30 -70C28 -40 34 -16 26 14H76V-260Z', NIGHT, opacity=.20); s.raw('</g>')
        s.path('M-46 -222C-44 -234 -36 -240 -24 -242', stroke='#ffffff', sw=8); s.path('M-40 -176V-140M-40 -122V-104', stroke='#ffffff', sw=8, opacity=.75)
    return P, x, y, k
TE, GD, IN, CO, VI, PK = '#10b3ab', '#ffc02e', '#4056ee', '#ff6b3d', '#8a4fe0', '#ff3f7f'
P2X = 1448
s.path(f'M{f1(FX)} {f1(fy(FX,1)+6)}L1710 {f1(fy(1710,1)+4)}L1710 {f1(fy(1710,1)+44)}L{f1(FX+60)} {f1(fy(FX,1)+42)}Z', SN3, opacity=.8)
for q in ((FX + 30, P2X, .53, .82, GD, 5, '#e97f1c'), (FX + 30, P2X, .17, .47, TE, 2, '#0a7c85'), (P2X, 1712, .53, .82, VI, 9, '#5a2bb0'), (P2X, 1712, .17, .47, CO, 12, '#d13a42')): rail(*q)
wv = [(x, fy(x, .30) + (9 if i % 2 else -9) * fk(x)) for i, x in enumerate(range(950, 1400, 32))]; s.path(sm(wv), stroke='#ffffff', sw=9)
HEART = symbol('<path d="M0 17C-34 -4 -22 -27 0 -11C22 -27 34 -4 0 17Z"/>')
for i, x in enumerate(range(998, 1370, 72)): use(HEART, x, fy(x, .632), .92 * fk(x), rot=-9 + (5 if i % 2 else -4), fill=PK)
s.path(sm([(x, fy(x, .31) + (13 if i % 2 else -13) * fk(x)) for i, x in enumerate(range(1512, 1712, 24))]), stroke=GL, sw=8)
s.path(''.join(ball(x, fy(x, .625), 9) for x in range(1524, 1710, 46)), '#8ff0d4')
gloss(FX + 60, P2X - 50, .205, TE, 4); gloss(FX + 60, P2X - 50, .565, GD, 6, 7); gloss(P2X + 54, 1710, .205, CO, 8); gloss(P2X + 54, 1710, .565, VI, 10, 7)
post(P2X, IN, ((.24, .34, '#ffffff'), (.44, .54, PK), (.64, .74, '#ffffff')), GD)
OLD = '#6b3f8f'
post(FX, OLD, ((.18, .29, '#ffffff'), (.29, .40, PK), (.40, .51, '#ffffff')), PK)
def flake(x, y, k):
    """a chip in the paint: every coat of colour shows, one inside the other"""
    P = ((-32, -4), (-20, -19), (-3, -14), (12, -23), (31, -9), (25, 6), (33, 17), (9, 22), (-8, 15), (-22, 19))
    for j, q in enumerate(('#b394dc', CO, GL, TE, PK, GD, '#ffffff')): m = k * (1 - j * .138); s.path(sm([(x + a * m + (2 if j % 2 else 0), y + b * m) for a, b in P], True) if j > 4 else quad(*[(x + a * m, y + b * m) for a, b in P]), q)
flake(FX - 6, fy(FX, .855), 1.05)


# ------------------------------------------------------------------ the tent: whoever paints the Fence stays to guard it
def tent(X, Y, k):
    with s.at(X, Y, k):
        s.ellipse(26, 8, 330, 44, '#ffdca0', opacity=.55); s.ellipse(20, 6, 262, 28, '#ffe9b4', opacity=.9); s.ellipse(150, 8, 150, 16, SN4, opacity=.45)
        body = 'M-204 4C-190 -128 -112 -286 0 -290C112 -288 196 -146 212 -4C90 18 -90 20 -204 4Z'; i = s._id(); s.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="34" cy="-70" r="250"><stop offset="0" stop-color="#fff4b8"/><stop offset=".38" stop-color="#ffc94f"/><stop offset=".74" stop-color="#ff8b3d"/><stop offset="1" stop-color="#ee4f52"/></radialGradient>'); s.path(body, f'url(#{i})')
        cp = s.clip(f'<path d="{body}"/>'); s.raw(f'<g clip-path="{cp}">')
        s.path('M0 -292C-60 -230 -104 -110 -112 20H-230V-292Z', '#e8415a', opacity=.62); s.path('M0 -292C110 -240 150 -110 150 20H240V-292Z', '#d63a5c', opacity=.55)
        # a student reading inside, as a shadow on the cloth
        sh = '#b2473a'; s.circle(10, -118, 25, sh); s.path('M-12 -128C-20 -152 10 -158 22 -146C38 -146 42 -128 34 -118C20 -130 4 -134 -12 -128Z', sh); s.circle(34, -146, 11, sh)
        s.path('M-6 -96C22 -104 44 -90 50 -58L56 8H-64C-66 -16 -48 -30 -24 -34L-14 -40C-18 -62 -16 -84 -6 -96Z', sh); s.path('M-70 -74L-34 -60L-6 -78L-4 -44L-34 -26L-72 -42Z', sh); s.path('M-34 -60V-28', stroke='#ffcf6a', sw=3)
        s.raw('</g>')
        s.path('M0 -290C-60 -230 -104 -110 -112 14M0 -290C110 -240 150 -110 150 8', stroke='#ffe08a', sw=5); s.path('M-204 4C-190 -128 -112 -286 0 -290C112 -288 196 -146 212 -4', stroke='#0f8f93', sw=9)
        s.path('M-204 4C-90 20 90 18 212 -4', stroke='#b8324f', sw=7); s.path('M-86 -246C-60 -284 -30 -301 2 -301C36 -301 66 -282 92 -244C84 -238 76 -252 64 -250C50 -248 46 -230 34 -236C22 -244 14 -264 0 -262C-16 -260 -18 -238 -32 -240C-46 -242 -50 -258 -62 -254C-72 -250 -78 -240 -86 -246Z', SN0); s.path('M92 -244C66 -282 36 -301 2 -301C40 -292 60 -272 76 -251C82 -247 86 -240 92 -244Z', SN2)
tent(116, 2140, 1.02)

# ------------------------------------------------------------------ Chip paints a stripe
CXX, CYY, CS = 600, 1880, 272; k_ = CS / 200; GOLD = '#ffb71f'
BOOT = symbol('<ellipse cx="0" cy="-9" rx="7" ry="12"/><ellipse cx="0" cy="10" rx="5.6" ry="6"/>')
for i, (x, y) in enumerate(((352, 2172), (386, 2148), (424, 2166), (456, 2140), (494, 2156), (520, 2128))): use(BOOT, x, y, 1, rot=74, fill='#e79cca')
s.ellipse(CXX + 34, 2106, 190, 22, SN4, opacity=.6)
s.chip(CXX, CYY, CS, pose='stand', mood='joy', color=GOLD, shoes='#3a4fe0', hat='beanie', arms=False, look=(6, 3), shadow=False)
with s.at(CXX, CYY, k_):                                             # a woven scarf, wrapped under the chin
    sc, sd = '#4056ee', '#2b38b4'; band_ = 'M-109 44C-60 72 60 72 109 42C116 52 116 66 110 76C64 108 -64 108 -110 78C-117 68 -116 54 -109 44Z'; tail = 'M-74 78L-38 88C-40 114 -44 132 -54 156L-96 146C-84 124 -78 102 -74 78Z'
    for shp in (tail, band_):
        cp = s.clip(f'<path d="{shp}"/>'); s.path(shp, sc); s.raw(f'<g clip-path="{cp}">')
        if shp is band_:
            s.path(''.join(f'M{x} 40V110' for x in range(-100, 112, 34)), stroke='#ffffff', sw=6, cap='butt'); s.path(''.join(f'M{x+11} 40V110' for x in range(-100, 112, 34)), stroke='#10b3ab', sw=5, cap='butt'); s.path('M-114 60C-60 90 60 90 114 58', stroke='#ffffff', sw=5); s.path('M-114 70C-60 100 60 100 114 68', stroke='#10b3ab', sw=4)
            s.path('M46 40C60 60 60 90 40 110H120V40Z', NIGHT, opacity=.20)
        else: s.path('M-100 104L-30 118M-100 128L-30 144', stroke='#ffffff', sw=6, cap='butt'); s.path('M-100 113L-30 127M-100 137L-30 153', stroke='#10b3ab', sw=5, cap='butt'); s.path('M-56 80Q-60 116 -74 156', stroke='#ffffff', sw=5)
        s.raw('</g>')
    s.path('M-93 147l-4 13M-82 150l-3 13M-71 152.500l-3 13M-60 155l-2 13', stroke=sc, sw=5); s.path('M-84 62C-66 72 -46 76 -30 77C-26 86 -28 96 -34 102C-54 100 -74 94 -88 86C-92 78 -90 68 -84 62Z', sd); s.path('M-80 70C-66 77 -50 81 -36 82', stroke='#6d80ff', sw=4)
def can(x, y, w, h, tin, paint, seed=0, handle=None):
    """open paint can, x,y = centre of the foot"""
    e = w * .15
    if handle: s.path(f'M{f1(x-w/2)} {f1(y-h+4)}Q{f1(x-w*.46)} {f1(handle[1]+8)} {f1(handle[0])} {f1(handle[1])}Q{f1(x+w*.46)} {f1(handle[1]+8)} {f1(x+w/2)} {f1(y-h+4)}', stroke='#8d99c4', sw=6)
    s.path(f'M{f1(x-w/2)} {f1(y-h)}V{f1(y)}A{f1(w/2)} {f1(e)} 0 0 0 {f1(x+w/2)} {f1(y)}V{f1(y-h)}Z', tin); s.path(f'M{f1(x+w*.2)} {f1(y-h)}V{f1(y+e*.9)}A{f1(w/2)} {f1(e)} 0 0 0 {f1(x+w/2)} {f1(y)}V{f1(y-h)}Z', darken(tin, .24)); s.path(f'M{f1(x-w*.40)} {f1(y-h*.66)}V{f1(y-h*.10)}', stroke='#ffffff', sw=w * .07, opacity=.8)
    s.ellipse(x, y - h, w / 2 + 3, e + 3, lighten(tin, .55)); s.ellipse(x, y - h + 1, w / 2 - 3, e - 2, paint); s.ellipse(x - w * .12, y - h - 1, w * .2, e * .3, lighten(paint, .55)); d = ''
    for q, l in ((-.30, .34), (-.05, .58), (.16, .30)): X = x + w * q; yy = y - h + e * math.sqrt(1 - (2 * q) ** 2) - 3; d += f'M{f1(X-w*.075)} {f1(yy)}v{f1(h*l)}a{f1(w*.075)} {f1(w*.075)} 0 0 0 {f1(w*.15)} 0v{f1(-h*l)}Z'
    s.path(d, paint)
HL = (CXX - 206, CYY + 74)                                           # bucket of pink paint in the left hand
s.ellipse(HL[0] + 12, 2110, 62, 9, SN4, opacity=.6); s.arm(CXX - 130, CYY + 24, CXX - 216, CYY + 4, *HL, size=CS, color=GOLD); can(HL[0], CYY + 206, 108, 96, '#cdd6ee', PK, 1, handle=(HL[0], HL[1] + 6)); s.glove(*HL, CS)
# the fresh stripe on the old paint, still wet, then the big brush in the right hand
v0, v1 = .515, .635; xs = lambda q: FX + q
s.path(f'M{f1(FX-55)} {f1(fy(FX,v0))}C{f1(xs(-36))} {f1(fy(FX,v0)+9)} {f1(xs(-10))} {f1(fy(FX,v0)+11)} {f1(xs(22))} {f1(fy(FX,v0)+10)}L{f1(xs(12))} {f1(fy(FX,v0)+15)}L{f1(xs(30))} {f1(fy(FX,v0)+19)}L{f1(xs(10))} {f1(fy(FX,v0)+25)}L{f1(xs(24))} {f1(fy(FX,v0)+32)}L{f1(xs(6))} {f1(fy(FX,v0)+36)}C{f1(xs(-4))} {f1(fy(FX,v1)+11)} {f1(xs(-14))} {f1(fy(FX,v1)+10)} {f1(xs(-18))} {f1(fy(FX,v1)+10)}v16a5 5 0 0 1 -10 0v-18C{f1(xs(-32))} {f1(fy(FX,v1)+6)} {f1(xs(-34))} {f1(fy(FX,v1)+6)} {f1(xs(-36))} {f1(fy(FX,v1)+6)}v30a5 5 0 0 1 -10 0v-33L{f1(FX-55)} {f1(fy(FX,v1))}Z', PK)
HR = (CXX + 206, CYY - 34); BX, BY = FX - 2, fy(FX, .60); an = math.degrees(math.atan2(BY - HR[1], BX - HR[0])); L = math.hypot(BX - HR[0], BY - HR[1])
s.arm(CXX + 130, CYY + 24, CXX + 206, CYY + 66, *HR, size=CS, color=GOLD)
with s.at(HR[0], HR[1], 1, an):
    s.path(f'M-92 -8C-104 -6 -104 6 -92 8L{f1(L-84)} 14V-14Z', '#c9763a'); s.path(f'M-100 2C-99 6 -96 8 -92 8L{f1(L-84)} 14V2Z', '#9c5230'); s.circle(-84, 0, 4, '#6b341f'); s.path(f'M-70 -4.500H{f1(L-96)}', stroke='#e9a566', sw=3)
    s.path(f'M{f1(L-62)} -25L{f1(L-14)} -29Q{f1(L-2)} -18 {f1(L)} -4Q{f1(L+4)} 12 {f1(L-8)} 27L{f1(L-62)} 25Z', '#ffe2b8'); s.path(f'M{f1(L-62)} 6L{f1(L-20)} 8L{f1(L-14)} 27L{f1(L-62)} 25Z', '#e6b98a'); s.path(f'M{f1(L-62)} -13L{f1(L-30)} -15M{f1(L-62)} 0H{f1(L-30)}', stroke='#e6b98a', sw=3)
    s.path(f'M{f1(L-32)} -28L{f1(L-14)} -29Q{f1(L-2)} -18 {f1(L)} -4Q{f1(L+4)} 12 {f1(L-8)} 27L{f1(L-28)} 26.500Q{f1(L-40)} 17 {f1(L-28)} 9Q{f1(L-42)} 0 {f1(L-30)} -8Q{f1(L-42)} -18 {f1(L-32)} -28Z', '#ff2a70'); s.path(f'M{f1(L-22)} -20Q{f1(L-14)} -14 {f1(L-12)} -4', stroke='#ff9cc0', sw=4.500)
    s.rect(L - 88, -25, 30, 50, '#dfe6f5', r=4); s.rect(L - 88, 7, 30, 18, '#a7b2d6', r=4); s.path(f'M{f1(L-80)} -25V25M{f1(L-67)} -25V25', stroke='#8d99c4', sw=3)
s.glove(*HR, CS)
s.path(ball(CXX - 78, CYY - 96, 8) + ball(CXX - 92, CYY - 82, 4.5) + ball(CXX + 98, CYY - 104, 6), PK)            # paint got everywhere
r_ = random.Random(3)                                                # specks of old paint round the posts
for X, n in ((FX, 22), (P2X, 16)):
    for i in range(n): x = X + r_.uniform(-100, 130); y = fy(X, 1) + r_.uniform(8, 34) + abs(x - X) * .02; s.ellipse(x, y, r_.uniform(3, 6.5), r_.uniform(1.8, 3), r_.choice((TE, GD, PK, IN, CO, '#ffffff', VI)))

# ------------------------------------------------------------------ paint cans: one was knocked over, and a crow has walked through the pink
s.ellipse(1300, 2086, 58, 10, SN4, opacity=.6); can(1284, 2082, 78, 72, '#cdd6ee', GD, 5)
s.ellipse(1070, 2146, 74, 12, SN4, opacity=.6); s.line(1030, 2060, 1037, 1990, '#9c5230', 10); s.line(1028.5, 2058, 1035.5, 1990, '#c9763a', 6); can(1040, 2142, 94, 86, '#cdd6ee', TE, 3)
s.ellipse(1176, 2170, 84, 12, SN4, opacity=.6)
s.path('M1204 2146C1222 2138 1262 2140 1290 2146C1326 2150 1346 2162 1322 2172C1288 2184 1238 2184 1210 2176C1190 2170 1190 2152 1204 2146Z', PK); s.path('M1236 2150Q1264 2145 1290 2152', stroke='#ff9cc0', sw=5)
with s.at(1160, 2132, 1, 8):
    s.path('M-52 -38H44V38H-52A13 38 0 0 1 -52 -38Z', '#cdd6ee'); s.path('M-60 14C-60 26 -58 34 -52 38H44V14Z', darken('#cdd6ee', .24)); s.path('M-40 -25H22', stroke='#ffffff', sw=7, opacity=.85); s.ellipse(44, 0, 17, 41, lighten('#cdd6ee', .55)); s.ellipse(45, 0, 12, 34, '#a81c50'); s.path('M34 6C36 22 40 32 45 34C52 34 57 22 57 6Z', PK); s.path('M38 22C42 34 52 33 58 26C62 34 72 38 86 36C78 46 60 48 48 44C42 42 38 32 38 22Z', PK)
PR = symbol('<path d="M0 0L-15 -7M0 0L-17 1M0 0L-14 8M0 0L9 0" stroke-width="4.6" stroke-linecap="round" fill="none"/>')
for i in range(5): use(PR, 1364 + i * 34, 2164 + (8 if i % 2 else -8) - i * 3, 1, rot=174, stroke=PK)
def bigcrow(x, y, k, fl):
    s.ellipse(x + 14, y + 13 * k, 62 * k, 8 * k, SN4, opacity=.6); use(SIT, x, y, k, kx=fl * k); s.path(f'M{f1(x-3*fl*k)} {f1(y+5*k)}V{f1(y+13*k)}M{f1(x+8*fl*k)} {f1(y+5*k)}V{f1(y+13*k)}M{f1(x-3*fl*k)} {f1(y+13*k)}l{f1(-13*fl*k)} {f1(3*k)}M{f1(x-3*fl*k)} {f1(y+13*k)}h{f1(-15*fl*k)}M{f1(x+8*fl*k)} {f1(y+13*k)}l{f1(-9*fl*k)} {f1(4*k)}M{f1(x+8*fl*k)} {f1(y+13*k)}h{f1(9*fl*k)}M{f1(x-3*fl*k)} {f1(y+13*k)}h{f1(7*fl*k)}', stroke=PK, sw=4.6 * k)
bigcrow(1560, 2120, 1.42, -1)
# dry grass that pokes through the snow
def tuft(x, y, h, seed, cols=('#ffb347', '#ff8a4a', '#ffd66b', '#e8604c')):
    r = random.Random(seed); s.ellipse(x, y + 2, h * .5, h * .09, SN3)
    for i in range(9): q = (i - 4) / 4; s.path(f'M{f1(x+q*h*.12)} {f1(y)}Q{f1(x+q*h*.2)} {f1(y-h*.6)} {f1(x+q*h*.62+r.uniform(-4,4))} {f1(y-h*r.uniform(.72,1.05))}', stroke=r.choice(cols), sw=5)
for x, y, h, sd in ((748, 2178, 66, 1), (812, 2194, 46, 2), (1668, 2166, 78, 3), (1612, 2194, 50, 4), (960, 2198, 44, 5), (36, 2196, 50, 6), (560, 2200, 44, 7)): tuft(x, y, h, sd)

s.save('/home/user/sky-book/art/open-carnegie-mellon.svg')
