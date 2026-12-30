import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import random
u = uni('washington')
s = Scene('open-washington', u.palette, w=1700, h=2200, title='University of Washington under its GPU sky',
          desc='Dawn on the Seattle campus in spring: snowy Mount Rainier under a cap of pink cloud, the tall Gothic windows of Suzzallo Library, the spired tower of Gerberding Hall, and pink cherry trees around the round Drumheller Fountain. Chip, a purple computer chip in rain boots and a crown of blossoms, holds up a phone for a picture while ducklings climb a little ramp to the pond.')
R = random.Random(27)
AX, YH = 920, 1500                     # the Rainier Vista axis and the eye level

# ---------------------------------------------------------------- helpers
def P(pts, close=True): return 'M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in pts) + ('Z' if close else '')
def mp(polys, fill, opacity=None): s.path(''.join(P(p) for p in polys), fill, opacity=opacity)      # many polygons, one path
def sm(pts, close=True, k=1/6):
    """smooth curve through points"""
    n = len(pts); d = f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if close else n - 1):
        g = (lambda j: pts[j % n]) if close else (lambda j: pts[max(0, min(n - 1, j))])
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        d += f'C{f1(p1[0]+(p2[0]-p0[0])*k)} {f1(p1[1]+(p2[1]-p0[1])*k)} {f1(p2[0]-(p3[0]-p1[0])*k)} {f1(p2[1]-(p3[1]-p1[1])*k)} {f1(p2[0])} {f1(p2[1])}'
    return d + ('Z' if close else '')
def lens(cx, cy, w, up, dn, skew=0):
    """a smooth lens cloud: sharp ends, soft belly"""
    a, b = cx - w / 2, cx + w / 2
    return f'M{f1(a)} {f1(cy)}C{f1(a+w*.16)} {f1(cy-up*.5)} {f1(cx-w*.22+skew)} {f1(cy-up)} {f1(cx+skew)} {f1(cy-up)}S{f1(b-w*.18)} {f1(cy-up*.45)} {f1(b)} {f1(cy)}C{f1(b-w*.2)} {f1(cy+dn*.9)} {f1(cx+w*.18)} {f1(cy+dn)} {f1(cx)} {f1(cy+dn)}S{f1(a+w*.2)} {f1(cy+dn*.8)} {f1(a)} {f1(cy)}Z'

# ---------------------------------------------------------------- sky, stars, title
# the top edge of everything below, in short steps because each step keeps clear of its higher end: library roof and turret, cap cloud, tower, firs
SKY = ([(x, 958 + .24 * x) for x in range(0, 521, 40)] + [(530, 1040), (572, 1040), (574, 1074), (598, 1074), (600, 1128), (690, 1128),
       (694, 1062), (716, 1040), (738, 1022), (772, 1004), (806, 984), (834, 968), (866, 956), (960, 956), (1000, 964), (1040, 976), (1092, 990), (1130, 1010), (1168, 1022), (1204, 1046), (1240, 1056), (1246, 1128),
       (1314, 1128), (1316, 936), (1390, 936), (1396, 924), (1432, 924), (1438, 896), (1486, 896), (1492, 940), (1548, 940), (1552, 1128), (1660, 1128), (1664, 1122), (1700, 1122)])
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=['#130645', '#7a2bc2', '#e0508f'])

# long soft streaks of cloud, laid between the sky and the stars (tone on tone, so every star stays clear)
SK = ('#130645', '#7a2bc2', '#e0508f'); behind = []
def skycol(y): return mix(SK[0], SK[1], y / 1100) if y < 1100 else mix(SK[1], SK[2], (y - 1100) / 1100)
for cx, cy, w, h, m in ((1330,640,980,17,.10),(300,700,760,15,.09),(900,760,1250,20,.10),(1560,842,760,18,.12),(220,868,900,19,.12),(1020,884,620,13,.11),(560,948,820,17,.13),(1500,972,520,14,.13)):
    a_, b_ = cx - w / 2, cx + w / 2; c = mix(skycol(cy), '#ff86d6', m)
    behind.append(f'<path d="M{f1(a_)} {cy}C{f1(a_+w*.2)} {f1(cy-h*.5)} {f1(a_+w*.3)} {f1(cy-h)} {f1(cx-w*.08)} {f1(cy-h)}S{f1(cx+w*.2)} {f1(cy-h*.3)} {f1(b_)} {f1(cy-h*.1)}C{f1(b_-w*.2)} {f1(cy+h*.5)} {f1(cx+w*.1)} {f1(cy+h*.8)} {f1(cx-w*.05)} {f1(cy+h*.7)}S{f1(a_+w*.2)} {f1(cy+h*.2)} {f1(a_)} {cy}Z" fill="{c}"/>')
s.out[1:1] = behind

# ---------------------------------------------------------------- first light behind the mountain
s.defs.append('<linearGradient id="uwglow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d13d9c" stop-opacity="0"/><stop offset=".55" stop-color="#ff6fa3" stop-opacity=".85"/><stop offset="1" stop-color="#ffb37d"/></linearGradient>')
s.rect(-2, 1130, 1704, 300, 'url(#uwglow)')

# lens clouds: Mount Rainier often wears a stack of them like a hat, curved over the summit and trailing off down the wind
def cap(ax, ay, tx, ty, bx, by, thick, col, under):
    """a cloud shell from (ax,ay) over the top (tx,ty) to (bx,by)"""
    w1, w2 = tx - ax, bx - tx
    top = f'M{f1(ax)} {f1(ay)}C{f1(ax+w1*.30)} {f1(ay-(ay-ty)*.42)} {f1(tx-w1*.46)} {f1(ty)} {f1(tx)} {f1(ty)}S{f1(bx-w2*.40)} {f1(by-(by-ty)*.40)} {f1(bx)} {f1(by)}'
    s.path(top + f'C{f1(bx-w2*.46)} {f1(by-(by-ty-thick)*.52)} {f1(tx+w2*.40)} {f1(ty+thick)} {f1(tx)} {f1(ty+thick)}S{f1(ax+w1*.40)} {f1(ay-(ay-ty-thick)*.45)} {f1(ax)} {f1(ay)}Z', col)
    s.path(f'M{f1(ax)} {f1(ay)}C{f1(ax+w1*.36)} {f1(ay-(ay-ty-thick*.6)*.46)} {f1(tx-w1*.40)} {f1(ty+thick*.62)} {f1(tx)} {f1(ty+thick*.62)}S{f1(bx-w2*.42)} {f1(by-(by-ty-thick*.6)*.48)} {f1(bx)} {f1(by)}C{f1(bx-w2*.46)} {f1(by-(by-ty-thick)*.52)} {f1(tx+w2*.40)} {f1(ty+thick)} {f1(tx)} {f1(ty+thick)}S{f1(ax+w1*.40)} {f1(ay-(ay-ty-thick)*.45)} {f1(ax)} {f1(ay)}Z', under)
cap(806, 1003, 930, 958, 1092, 994, 30, '#a566ee', '#8a48da')
cap(738, 1036, 926, 976, 1168, 1026, 34, '#e583dd', '#c25fcb')
cap(700, 1072, 922, 998, 1236, 1062, 38, '#ffa3b4', '#f2769f')

# ---------------------------------------------------------------- Mount Rainier, seen from Seattle (Little Tahoma is the small sharp peak on the left)
SNOW, PINK, LAV, VIO = '#fff8f3', '#ffc4da', '#cdbafa', '#a68cf0'
out = [(400,1410),(520,1345),(590,1290),(628,1262),(650,1236),(663,1222),(676,1234),(690,1246),(712,1250),(742,1228),(770,1200),(800,1165),(835,1130),(862,1106),(888,1092),(915,1083),(945,1086),(966,1094),(985,1092),(1004,1101),(1030,1126),(1060,1158),(1085,1180),(1120,1214),(1150,1236),(1185,1262),(1225,1283),(1270,1310),(1330,1345),(1420,1385),(1420,1450),(400,1450)]
s.poly(out, s.grad(LAV, VIO, '#8a6ee0'))
s.poly([(400,1410),(520,1345),(590,1290),(628,1262),(650,1236),(663,1222),(676,1234),(690,1246),(712,1250),(742,1228),(770,1200),(800,1165),(835,1130),(862,1106),(888,1092),(915,1083),(945,1086),(966,1094),(972,1106),(956,1128),(962,1146),(946,1168),(950,1190),(930,1450),(400,1450)], s.grad(SNOW, SNOW, PINK, '#f79fcb'))
def rib(ridge, left, right, lit, dark):
    """a rock rib: the ridge line, its sunny left face and its shaded right face"""
    s.poly(left + ridge[::-1], lit); s.poly(ridge + right[::-1], dark)
A1, A2, B1, B2 = '#bd8bd9', '#6c4dc2', '#a47fe2', '#573eb0'
rib([(663,1222),(669,1252),(659,1284),(673,1322),(661,1364),(676,1450)], [(663,1222),(649,1244),(642,1264),(627,1294),(633,1310),(603,1352),(611,1368),(566,1450)], [(663,1222),(676,1235),(682,1254),(701,1288),(695,1306),(727,1346),(720,1366),(756,1450)], A1, A2)
rib([(596,1296),(592,1322),(570,1352),(566,1450)], [(596,1296),(574,1318),(546,1346),(480,1450)], [(596,1296),(603,1326),(596,1350),(612,1450)], A1, A2)
rib([(798,1240),(793,1264),(800,1290),(783,1326),(789,1362),(774,1450)], [(798,1240),(785,1264),(782,1284),(763,1318),(768,1334),(741,1378),(722,1450)], [(798,1240),(811,1268),(822,1288),(815,1306),(839,1344),(834,1364),(862,1450)], A1, A2)
# Willis Wall: dark cliffs under the ice cap, with Liberty Ridge running down from them
s.poly([(857,1168),(871,1151),(884,1159),(900,1143),(916,1153),(931,1141),(950,1150),(956,1186),(940,1216),(930,1203),(918,1231),(906,1212),(893,1227),(880,1206),(866,1215),(854,1192)], '#a074d2')
mp([[(884,1159),(890,1153),(896,1190),(893,1227),(880,1206),(886,1184)],[(916,1153),(922,1148),(930,1180),(918,1231),(912,1220),(920,1186)]], '#7453c2')
mp([[(893,1150),(900,1143),(905,1147),(907,1213),(901,1218)],[(864,1160),(871,1151),(876,1154),(878,1206),(871,1212)]], '#ffe9ea')
rib([(948,1149),(941,1194),(949,1230),(934,1272),(944,1312),(926,1356),(932,1450)], [(948,1149),(931,1196),(928,1236),(907,1282),(913,1298),(888,1350),(868,1450)], [(948,1149),(958,1194),(972,1226),(966,1246),(989,1296),(982,1316),(1003,1360),(1010,1450)], A1, A2)
rib([(1012,1150),(1018,1186),(1032,1214),(1030,1244),(1050,1282),(1046,1318),(1066,1360),(1070,1450)], [(1012,1150),(1007,1190),(1014,1216),(1005,1250),(1020,1284),(1013,1326),(1026,1366),(1018,1450)], [(1012,1150),(1035,1184),(1056,1212),(1057,1236),(1089,1274),(1086,1300),(1121,1344),(1140,1450)], B1, B2)
rib([(1088,1190),(1100,1220),(1122,1246),(1126,1276),(1154,1310),(1158,1344),(1182,1380),(1192,1450)], [(1088,1190),(1090,1226),(1106,1254),(1105,1290),(1128,1326),(1125,1362),(1142,1450)], [(1088,1190),(1117,1215),(1142,1238),(1149,1257),(1187,1290),(1191,1312),(1227,1348),(1250,1450)], B1, B2)
rib([(1176,1262),(1194,1288),(1222,1312),(1232,1340),(1264,1368),(1290,1450)], [(1176,1262),(1183,1296),(1206,1326),(1211,1360),(1240,1450)], [(1176,1262),(1208,1280),(1238,1298),(1262,1322),(1300,1352),(1360,1450)], B1, B2)
# the first light also catches the left edge of the shaded slopes
mp([[(985,1092),(1004,1101),(1030,1126),(1023,1141),(1007,1129),(997,1111)],[(1012,1150),(1000,1172),(990,1206),(998,1226),(989,1262),(1003,1300),(1005,1250),(1014,1216),(1007,1190)],[(1088,1190),(1080,1218),(1091,1256),(1088,1282),(1106,1322),(1105,1290),(1106,1254),(1090,1226)],[(1176,1262),(1172,1296),(1190,1330),(1206,1326),(1183,1296)]], '#ffe0ec')
# the way the glaciers flow, in soft lilac
mp([[(866,1112),(858,1136),(832,1172),(800,1212),(790,1236),(806,1214),(842,1176),(864,1146)],[(824,1150),(796,1184),(764,1222),(742,1262),(736,1290),(750,1266),(772,1230),(806,1190)],[(870,1236),(866,1262),(846,1302),(842,1340),(856,1310),(876,1268)],[(900,1240),(898,1270),(880,1316),(876,1346),(890,1318),(908,1276)],[(722,1258),(712,1282),(716,1310),(724,1286)]], '#e9cdf0')
mp([[(912,1096),(934,1094),(944,1106),(930,1104)],[(884,1104),(896,1100),(892,1116),(878,1130)]], '#f6dbe8')

# ---------------------------------------------------------------- low clouds around the foot of the mountain
def fog(x0, x1, y, amp, col, rim, ph, base, wl=170):
    """a low cloud layer: long smooth swells with a lit upper edge"""
    f = lambda x, o=0: y + o + amp * math.sin(x / wl + ph) + amp * .5 * math.sin(x / (wl * .43) + ph * 2.3)
    top = [(x, f(x)) for x in range(x0, x1 + 1, 44)]; rm = [(x, f(x, 11 + 7 * math.sin(x / 90 + ph))) for x in range(x0, x1 + 1, 44)]
    s.path(sm(top, False) + f'V{base}H{x0}Z', rim); s.path(sm(rm, False) + f'V{base}H{x0}Z', col)
fog(380, 1420, 1346, 13, '#d487e4', '#efb4ee', .4, 1460)
fog(380, 1420, 1378, 12, '#ff94c0', '#ffc6d6', 2.2, 1460, 210)

# ---------------------------------------------------------------- forest ridges with fir tops, and a strip of the lake
def firs(x0, x1, y, h, w, col, seed, slope=0, bump=10, base=1560):
    """a ridge that ends in a row of fir tops. y: ridge height, h and w: ranges for the trees"""
    q = random.Random(seed); x = x0; d = f'M{f1(x0)} {base}L{f1(x0)} {f1(y)}'
    while x < x1:
        ww = q.uniform(*w); hh = q.uniform(*h); yy = y + slope * (x - x0) + bump * math.sin((x + seed * 77) / 130) + bump * .5 * math.sin((x + seed * 31) / 47); c = x + ww / 2
        d += f'L{f1(x)} {f1(yy)}L{f1(c-ww*.24)} {f1(yy-hh*.42)}L{f1(c-ww*.34)} {f1(yy-hh*.40)}L{f1(c)} {f1(yy-hh)}L{f1(c+ww*.34)} {f1(yy-hh*.40)}L{f1(c+ww*.24)} {f1(yy-hh*.42)}L{f1(x+ww)} {f1(yy)}'; x += ww * .86
    s.path(d + f'V{base}Z', col)
firs(380, 1420, 1418, (12, 26), (11, 18), '#6c46c9', 2, bump=9)
fog(380, 1420, 1432, 7, '#c27fe6', '#e3b0f5', 4.1, 1500, 150)
firs(380, 1420, 1450, (18, 40), (15, 24), '#452fa8', 7, bump=10)
firs(380, 1420, 1476, (22, 50), (18, 30), '#2c2a8c', 4, bump=6)
s.rect(380, 1476, 1040, 42, s.grad('#ffb0b8', '#8fd6e8', '#46b9d6'))                       # Lake Washington
for x, y, w in ((700,1486,90),(850,1482,60),(960,1490,120),(1080,1484,70),(760,1500,120),(1010,1503,90),(890,1498,60)): s.rect(x, y, w, 4, '#fff0e6', r=2, opacity=.85)

# ---------------------------------------------------------------- campus lawns and the Rainier Vista walk
G1, G2, G3 = '#8ee05c', '#4fc46a', '#1f9a6b'
s.rect(-2, 1514, 1704, 380, s.grad('#6fd062', G1, G1))
def ray(x0, x1, y0=1514, y1=1700, col=G2):
    """a stripe on the ground that runs to the vanishing point on the horizon"""
    f = lambda x, y: AX + (x - AX) * (y - YH) / (y1 - YH)
    s.poly([(f(x0, y0), y0), (f(x1, y0), y0), (x1, y1), (x0, y1)], col)
for a in range(-2100, 2300, 300): ray(AX + a, AX + a + 150, col='#7bd75c')
ray(AX - 118, AX + 118, col='#ffd9b8'); ray(AX - 100, AX + 100, col='#f7a98f')

# ================================================================ Suzzallo Library, in perspective
XV, XR, D, YB, S1 = 2100, 596, 228, 1640, 7.33
def F(uu, v):
    """a point on the facade: uu = distance from its far (right) end, v = height. One window bay is 10 units."""
    q = D / (D - uu); return XV + (XR - XV) * q, YH + (YB - YH) * q - v * S1 * q
def Q(u0, v0, u1, v1): return [F(u0, v0), F(u1, v0), F(u1, v1), F(u0, v1)]
def arch(uc, w, v0, vs, rise=.866, n=10):
    """a pointed Gothic arch: foot at v0, springing at vs"""
    r = [(uc + w / 2 - w * (1 - math.cos(math.radians(60 * i / n))), vs + w * rise / .866 * math.sin(math.radians(60 * i / n))) for i in range(n + 1)]
    return [F(uc + w / 2, v0)] + [F(*z) for z in r] + [F(2 * uc - a, b) for a, b in r[::-1][1:]] + [F(uc - w / 2, v0)]
def ln(pts, col, sw): s.path(P(pts, False), stroke=col, sw=sw)
ST, ST1, ST2, ST3 = '#ffe6c9', '#fff6e6', '#f2bfa9', '#c98299'          # stone: base, light, shade, deep shade
BR, BR2 = '#d9656c', '#ab4468'                                         # rose brick
stone = s.grad('#ffc9cb', '#ffd9bd', '#ffecc4'); glass = s.grad('#fff6b8', '#ffd34d', '#ff9f2e'); PLUM = '#5a2560'
U1 = 76
# slate roof with its ridge cresting
s.poly([F(U1, 58), F(U1, 70.5), F(9.5, 70.5), F(1.5, 58)], s.grad('#6f62e6', '#3f34a8'))
for v, c in ((60.6, '#4a3fb8'), (63, '#5449c4'), (65.4, '#6055d2'), (67.8, '#6d62e0')): ln([F(U1, v), F(3.2 + (v - 58) * .62, v)], c, 3.5)
ln([F(U1, 70.7), F(9.3, 70.7)], '#8f84f5', 6)
for i in range(34):
    a_ = 11 + i * 1.95; x, y = F(a_, 71); s.path(f'M{f1(x-3)} {f1(y)}l3 -7l3 7Z', '#8f84f5')
# upper wall of rose brick, lower wall of pale stone
s.poly(Q(0, 0, U1, 57), BR)
q = random.Random(4); br = []
for _ in range(210):
    a_, v = q.uniform(11, U1), 26 + int(q.uniform(0, 30)) * 1.0; br.append(Q(a_, v, a_ + 1.1, v + .55))
mp(br[::2], '#c2525f'); mp(br[1::2], '#e98079')
s.poly(Q(0, 0, U1, 25.6), stone)
j = []
for v in (3.6, 7.2, 10.8, 14.4, 18, 21.4): j.append(Q(11, v, U1, v + .32))
mp(j, '#f3c6a4')
for k in range(-1, 7):
    uc = 17 + 10 * k; ub = 12 + 10 * k; portal = k in (2, 3, 4)
    if k >= 0:
        # great reading room window: stone arch, glowing glass, two lights and a rose
        s.poly(arch(uc, 8.3, 25.6, 47.6), ST); s.poly(arch(uc, 7.0, 25.6, 47.3), ST3); s.poly(arch(uc, 6.1, 26.6, 47.0), glass)
        for v in (30.2, 33.8, 37.4, 41.0): s.poly(Q(uc - 3, v, uc + 3, v + .42), '#d9772f')
        for e in (-1.5, 1.5): s.poly(Q(uc + e - .18, 26.6, uc + e + .18, 45), '#e08a35')
        # coloured shields in the glass
        for e, c in ((-1.5, '#e0457b'), (1.5, '#6a4be0')):
            for v in (42.6, 31.8): s.poly([F(uc + e, v - 1.1), F(uc + e + .85, v), F(uc + e, v + 1.1), F(uc + e - .85, v)], c)
        s.poly(Q(uc - .42, 26.6, uc + .42, 47.6), ST)
        for e in (-1.52, 1.52):
            A = arch(uc + e, 3.0, 45, 45, .8); ln(A, ST, 4.5)
        A = [F(uc + 1.75 * math.cos(z * math.pi / 10), 49.6 + 1.75 * math.sin(z * math.pi / 10)) for z in range(21)]; s.poly(A, '#e0457b'); ln(A, ST, 4); x, y = F(uc, 49.6); s.circle(x, y, 4.2, '#ffe27a')
        s.poly(Q(uc - 4.4, 24.9, uc + 4.4, 26.4), ST1)
    if 0 <= k:
        if portal: continue
        s.poly(arch(uc, 8.2, 3.2, 13.6, .62), ST1); s.poly(arch(uc, 7.2, 3.2, 13.4, .62), ST3); s.poly(arch(uc, 6.3, 4.4, 13.2, .62), glass)
        s.poly(Q(uc - 3.1, 8, uc + 3.1, 8.5), '#d9772f'); s.poly(Q(uc - .4, 4.4, uc + .4, 15.5), ST)
        for e in (-1.55, 1.55): ln(arch(uc + e, 3.0, 12, 12, .8), ST, 4.5); s.poly([F(uc + e, 5.2), F(uc + e + .8, 6.3), F(uc + e, 7.4), F(uc + e - .8, 6.3)], '#e0457b')
        s.poly(Q(uc - 4.2, 2.4, uc + 4.2, 4), ST1)
# belt course, cornice and pierced parapet
s.poly(Q(0, 23.2, U1, 24.2), ST3); s.poly(Q(0, 24, U1, 25.8), ST1)
s.poly(Q(0, 55.4, U1, 56.2), ST3); s.poly(Q(0, 56, U1, 60.4), ST); s.poly(Q(0, 60, U1, 61), ST1)
mp([[F(a_ + math.cos(z) * .92 * (.66 + .34 * abs(math.cos(2 * z))), 58.1 + math.sin(z) * 1.4 * (.66 + .34 * abs(math.cos(2 * z)))) for z in [i * math.pi / 8 for i in range(16)]] for a_ in [13.9 + 10 * g + i * 2.05 for g in range(7) for i in range(4)]], '#7a3f86')
# buttresses between the bays, each with a statue in a niche and a pinnacle
for k in range(0, 7):
    ub = 12 + 10 * k; w = 1.55
    s.poly(Q(ub - w, 25.8, ub + w, 38), BR2); mp([Q(ub - w, 26 + 3 * i, ub - w + .8, 27.5 + 3 * i) for i in range(4)] + [Q(ub + w - .8, 26 + 3 * i, ub + w, 27.5 + 3 * i) for i in range(4)], ST)
    s.poly(Q(ub - w, 38, ub + w, 62), ST); s.poly(Q(ub + w * .45, 25.8, ub + w, 62), ST1); s.poly(Q(ub - w, 38, ub - w * .5, 62), ST2); s.poly(Q(ub - w - .3, 37.4, ub + w + .3, 38.8), ST1)
    s.poly(arch(ub, 1.9, 40.5, 47, .9), PLUM); x0, y0 = F(ub, 40.5); x1, y1 = F(ub, 46.6); h = y0 - y1
    s.path(f'M{f1(x0-h*.13)} {f1(y0)}L{f1(x0-h*.10)} {f1(y1+h*.28)}Q{f1(x0)} {f1(y1+h*.14)} {f1(x0+h*.10)} {f1(y1+h*.28)}L{f1(x0+h*.13)} {f1(y0)}Z', ST1); s.circle(x0, y1 + h * .13, h * .095, ST1)
    s.poly([F(ub - w - .3, 49), F(ub, 53.4), F(ub + w + .3, 49)], ST1); s.poly([F(ub - w - .3, 49), F(ub, 53.4), F(ub - .1, 49)], ST2)
    s.poly([F(ub - w, 62), F(ub, 68.6), F(ub + w, 62)], ST1); s.poly([F(ub - w, 62), F(ub, 68.6), F(ub - .2, 62)], ST2); s.poly(Q(ub - w - .35, 61.4, ub + w + .35, 62.4), ST1); x, y = F(ub, 68.8); s.circle(x, y, 4.6, ST1)
    # lower buttress of stone
    s.poly(Q(ub - w - .5, 0, ub + w + .5, 21), ST); s.poly(Q(ub + w * .5, 0, ub + w + .5, 21), ST1); s.poly(Q(ub - w - .5, 0, ub - w * .4, 21), ST2); s.poly([F(ub - w - .5, 21), F(ub - w, 24), F(ub + w, 24), F(ub + w + .5, 21)], ST1)
# three stone gables with the doors under them
for k in (2, 3, 4):
    uc = 17 + 10 * k
    s.poly([F(uc - 4.6, 15.2), F(uc - 4.6, 17.4), F(uc, 28.2), F(uc + 4.6, 17.4), F(uc + 4.6, 15.2)], ST)
    s.poly([F(uc + 4.9, 16.6), F(uc, 28.2), F(uc, 25.4), F(uc + 4.9, 13.9)], ST1); s.poly([F(uc - 4.9, 16.6), F(uc, 28.2), F(uc, 25.4), F(uc - 4.9, 13.9)], ST2)
    x, y = F(uc, 21.2); s.circle(x, y, 8, ST3); s.circle(x, y, 4.6, '#ffd34d'); x, y = F(uc, 29.6); ln([F(uc, 27.6), F(uc, 29.6)], ST1, 5); s.circle(x, y, 5.4, ST1)
    s.poly(arch(uc, 7.8, 0, 11.6, .8), ST1); s.poly(arch(uc, 7.0, 0, 11.4, .8), ST3); s.poly(arch(uc, 6.1, 0, 11.2, .8), s.grad('#fff0a0', '#ffb52e'))
    s.poly(Q(uc - 3, 0, uc + 3, 8.4), '#7a2550'); s.poly(Q(uc - 2.7, .3, uc - .2, 7.8), '#c2405f'); s.poly(Q(uc + .2, .3, uc + 2.7, 7.8), '#c2405f'); s.poly(Q(uc - 3.1, 8.2, uc + 3.1, 9.2), ST1)
    for e in (-1.45, 1.45): s.poly(arch(uc + e, 1.4, 3, 6, .8), '#ffd76a')
    s.poly(Q(uc - .3, 9.2, uc + .3, 15.5), ST); ln(arch(uc - 1.5, 2.8, 9.2, 11, .8), ST, 4); ln(arch(uc + 1.5, 2.8, 9.2, 11, .8), ST, 4)
s.poly(Q(11, 0, U1, 2.2), ST2)
# the octagonal turret on the corner
def turret():
    f3 = ((10.4, 8.2, ST1), (8.2, 4.4, ST), (4.4, 2.0, ST2))
    s.poly(Q(-.6, 0, 11, 24), ST2)
    for a_, b_, c in f3: s.poly(Q(b_, 0, a_, 65.9), c)
    for v in (10, 17.4, 24, 39, 55.4, 64): s.poly([F(10.9, v), F(8.2, v - .5), F(4.4, v - .5), F(1.5, v), F(1.5, v + 1.3), F(4.4, v + .8), F(8.2, v + .8), F(10.9, v + 1.3)], ST1); s.poly([F(4.4, v - .5), F(1.5, v), F(1.5, v + 1.3), F(4.4, v + .8)], '#e2a99f')
    s.poly(arch(6.3, 1.9, 28, 35, .9), ST3); s.poly(arch(6.3, 1.3, 28.6, 34.8, .9), glass); s.poly(arch(6.3, 1.7, 12.4, 15.2, .9), PLUM); s.poly(arch(6.3, 1.9, 43, 50, .9), ST3); s.poly(arch(6.3, 1.3, 43.6, 49.8, .9), glass)
    s.poly(arch(6.3, 2.3, 57.6, 61.2, .9), PLUM); s.poly(arch(9.3, 1.1, 57.6, 61.2, .9), ST3); s.poly(arch(3.2, 1.1, 57.6, 61.2, .9), ST3); s.poly(arch(6.3, 1.4, 57.6, 60.8, .9), '#ff9f2e')
    s.poly([F(10.8, 65.2), F(8.6, 71), F(6.3, 78), F(4.0, 71), F(1.6, 65.2)], ST); s.poly([F(10.8, 65.2), F(8.6, 71), F(6.3, 78), F(8.0, 65)], ST1); s.poly([F(4.6, 65), F(6.3, 78), F(4.0, 71), F(1.6, 65.2)], ST2)
    for v in (67.4, 69.8, 72.2): w = 4.3 * (78 - v) / 13; s.poly([F(6.3 + w, v), F(6.3, v - .5), F(6.3 - w, v), F(6.3 - w, v + .5), F(6.3, v), F(6.3 + w, v + .5)], ST3)
    x, y = F(6.3, 78.6); s.circle(x, y, 5, ST1)
    for a_ in (10.6, 1.7): s.poly([F(a_ + .9, 65.4), F(a_, 70.4), F(a_ - .9, 65.4)], ST1 if a_ > 5 else ST2)
turret()

# ================================================================ the tower of Gerberding Hall
def tower(X, Y, k=1):
    """X,Y = the corner nearest to us, at the top of the wall"""
    L1, L2, L3, D1, D2 = '#ffd9c9', '#fff0e2', '#e9a5b0', '#b06cc0', '#8a4aa8'
    with s.at(X, Y, k):
        fr, sd = s.grad('#ffcfc4', '#ffc2c6', '#ffd9b8'), s.grad('#b873c8', '#9c57b4')
        def pin(x, top, foot, w, lit=True):
            s.rect(x - w / 2, top + 58, w, foot - top - 58, L1 if lit else D1); s.rect(x + w * .1, top + 58, w * .4, foot - top - 58, L3 if lit else D2); s.rect(x - w * .72, top + 54, w * 1.44, 7, L2 if lit else '#cf95d6')
            s.poly([(x - w * .5, top + 55), (x, top), (x + w * .5, top + 55)], L2 if lit else '#cf95d6'); s.poly([(x, top), (x + w * .5, top + 55), (x + w * .06, top + 55)], L3 if lit else D2)
        pin(-46, -78, 20, 12, False)
        s.poly([(-128,6),(0,0),(0,470),(-128,470)], fr); s.poly([(0,0),(66,7),(66,470),(0,470)], sd)
        for i in range(5): x = -118 + i * 24; s.poly([(x, 7 - i), (x, -11 - i), (x + 14, -11.6 - i), (x + 14, 6.4 - i)], L1)
        for i in range(3): x = 12 + i * 18; s.poly([(x, 2 + i * 2), (x, -14 + i * 2), (x + 11, -13 + i * 2), (x + 11, 4 + i * 2)], D1)
        s.poly([(-130,16),(0,10),(0,18),(-130,24)], L2); s.poly([(0,10),(68,17),(68,25),(0,18)], '#cf95d6')
        def lan(x, y0, y1, w, c): s.path(f'M{f1(x-w/2)} {f1(y0)}V{f1(y1+w*.8)}Q{f1(x-w*.42)} {f1(y1+w*.2)} {f1(x)} {f1(y1)}Q{f1(x+w*.42)} {f1(y1+w*.2)} {f1(x+w/2)} {f1(y1+w*.8)}V{f1(y0)}Z', c)
        for i in range(5): lan(-106 + i * 22.6, 96, 34, 12, L3); lan(-104 + i * 22.6, 96, 40, 8, '#c77f9f')
        for i in range(3): lan(13 + i * 19, 100, 38, 10, D2)
        s.poly([(-134,100),(0,96),(0,108),(-134,112)], L2); s.poly([(0,96),(72,102),(72,114),(0,108)], '#cf95d6')
        for x in (-90, -42):
            lan(x, 330, 122, 44, L2); lan(x, 330, 130, 34, '#c77f9f'); lan(x, 330, 138, 26, s.grad('#ffd34d', '#ff8a2e'))
            for y in range(172, 330, 20): s.poly([(x - 13, y), (x + 13, y), (x + 13, y + 6), (x - 13, y + 6)], '#e0662e')
        for x in (18, 48):
            lan(x, 334, 134, 24, '#cf95d6'); lan(x, 334, 142, 17, '#ff9a3c')
            for y in range(176, 330, 20): s.rect(x - 8.5, y, 17, 6, '#c94f3a')
        s.poly([(-134,328),(0,326),(0,338),(-134,340)], L2); s.poly([(0,326),(72,330),(72,342),(0,338)], '#cf95d6')
        pin(-128, -66, 470, 17); pin(66, -62, 470, 15, False); pin(0, -106, 470, 19)
        s.rect(-9.5, 60, 9.5, 410, L1)

# ---------------------------------------------------------------- plants
def scal(cx, cy, rx, ry, n, seed, j=.12):
    """a puffy scalloped blob"""
    q = random.Random(seed); pts = []
    for i in range(n): a_ = 2 * math.pi * (i + q.uniform(-.18, .18)) / n; m = 1 + q.uniform(-j, j); pts.append((cx + rx * m * math.cos(a_), cy + ry * m * math.sin(a_)))
    d = f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n): x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]; r = math.hypot(x1 - x0, y1 - y0) * .58; d += f'A{f1(r)} {f1(r)} 0 0 1 {f1(x1)} {f1(y1)}'
    return d + 'Z'
def sym(name, draw):
    """draw once, reuse with use()"""
    keep, s.out = s.out, []; draw(); s.defs.append(f'<g id="{name}">' + ''.join(s.out) + '</g>'); s.out = keep
def use(name, x, y, k=1, rot=0, flip=False, op=None): s.raw(f'<use href="#{name}" transform="translate({f1(x)} {f1(y)})' + (f' rotate({f1(rot)})' if rot else '') + f' scale({-k if flip else k:.3g} {k:.3g})"' + (f' opacity="{op}"' if op else '') + '/>')
def petal5(r): return ''.join(f'M0 0' + ''.join(c + ' '.join(f1(v) for z in range(0, len(pp), 2) for v in (pp[z] * math.cos(g) - pp[z+1] * math.sin(g), pp[z] * math.sin(g) + pp[z+1] * math.cos(g))) for c, pp in (('C', (-r*.52, -r*.18, -r*.62, -r*.82, -r*.24, -r)), ('L', (0, -r*.86)), ('L', (r*.24, -r)), ('C', (r*.62, -r*.82, r*.52, -r*.18, 0, 0)))) + 'Z' for g in [i * 2 * math.pi / 5 for i in range(5)])
def flower(c, eye, dots='#ffd23f'):
    def d():
        s.path(petal5(12), c); s.path(''.join(f'M{f1(4.6*math.cos(g))} {f1(4.6*math.sin(g))}m-1.3 0a1.3 1.3 0 1 0 2.6 0a1.3 1.3 0 1 0 -2.6 0Z' for g in [i * 1.2566 + .3 for i in range(5)]), dots); s.circle(0, 0, 2.7, eye)
    return d
sym('uwf1', flower('#fff0f6', '#e0457b')); sym('uwf2', flower('#ffc9e0', '#d13a78')); sym('uwf3', flower('#ff9ccb', '#b8286a'))
TR, TRl = '#5a2a63', '#8c4d8a'
def ct(c0, c1, c2, c3, sd):
    def d():
        s.path('M-9 2C-6 -26 -8 -44 -5 -60L-34 -92L-28 -96L-2 -74L-3 -104H5L5 -74L30 -98L36 -93L8 -58C7 -40 8 -22 11 2Z', TR); s.path('M-9 2C-6 -26 -8 -44 -5 -60L-1 -62C-3 -40 -2 -20 -2 2Z', TRl)
        s.path(scal(0, -108, 76, 46, 13, sd), c0); s.path(scal(-32, -112, 42, 32, 9, sd + 1) + scal(34, -106, 42, 32, 9, sd + 2) + scal(2, -134, 48, 30, 10, sd + 3), c1)
        s.path(scal(-38, -120, 29, 20, 8, sd + 4) + scal(-2, -144, 32, 17, 8, sd + 5) + scal(32, -118, 26, 16, 8, sd + 6) + scal(-4, -108, 22, 13, 7, sd + 7), c2); s.path(scal(-44, -126, 15, 9, 6, sd + 8) + scal(-10, -150, 18, 8, 6, sd + 9) + scal(26, -123, 13, 7, 6, sd + 10), c3)
        q = random.Random(sd); s.path(''.join(f'M{f1(q.uniform(-62,62))} {f1(q.uniform(-146,-76))}m-2.6 0a2.6 2.6 0 1 0 5.2 0a2.6 2.6 0 1 0 -5.2 0Z' for _ in range(16)), '#fff6fa')
    return d
sym('uwtA', ct('#d9529a', '#ff86bd', '#ffb8d8', '#ffe4f0', 11)); sym('uwtB', ct('#e77bb4', '#ffabd2', '#ffd3e6', '#fff2f8', 41))
def shade(x, y, rx, ry, c='#2f8f5a', op=.55): s.ellipse(x, y, rx, ry, c, opacity=op)
def fir(x, y, h, seed, c=('#0d3f5c', '#125d6c', '#23807c'), w=.36):
    """a tall Douglas fir: clean tiers, lit on the left"""
    q = random.Random(seed); n = max(6, int(h / 40))
    for i in range(n):
        f = i / (n - .3); yb = y - h * (.04 + .84 * f); ww = h * w * .5 * (1 - f) ** .85 + 7; hh = h * .235 * (1 - f * .4); tp = yb - hh
        s.path(f'M{f1(x)} {f1(tp)}C{f1(x+ww*.16)} {f1(tp+hh*.5)} {f1(x+ww*.5)} {f1(yb-hh*.2)} {f1(x+ww)} {f1(yb)}L{f1(x+ww*.62)} {f1(yb-hh*.05)}L{f1(x+ww*.5)} {f1(yb+hh*.1)}L{f1(x+ww*.2)} {f1(yb)}L{f1(x)} {f1(yb+hh*.1)}Z', c[0])
        s.path(f'M{f1(x)} {f1(tp)}C{f1(x-ww*.16)} {f1(tp+hh*.5)} {f1(x-ww*.5)} {f1(yb-hh*.2)} {f1(x-ww)} {f1(yb)}L{f1(x-ww*.62)} {f1(yb-hh*.05)}L{f1(x-ww*.5)} {f1(yb+hh*.1)}L{f1(x-ww*.2)} {f1(yb)}L{f1(x)} {f1(yb+hh*.1)}Z', c[1])
        s.path(f'M{f1(x-ww*.1)} {f1(tp+hh*.4)}C{f1(x-ww*.24)} {f1(tp+hh*.62)} {f1(x-ww*.55)} {f1(yb-hh*.18)} {f1(x-ww*.9)} {f1(yb-hh*.02)}C{f1(x-ww*.5)} {f1(yb-hh*.08)} {f1(x-ww*.24)} {f1(yb-hh*.2)} {f1(x-ww*.1)} {f1(tp+hh*.4)}Z', c[2])
def cedar(x, y, h, seed=1, c=('#0c3a55', '#12566a', '#1f7a7c', '#48b096')):
    """an old cedar: flat spreading boughs around a dark heart"""
    q = random.Random(seed); s.path(f'M{x-10} {y}L{x-4} {y-h*.9}L{x+3} {y-h*.9}L{x+12} {y}Z', '#4a2a5c')
    s.path(sm([(x, y - h * 1.0), (x + h * .10, y - h * .78), (x + h * .20, y - h * .48), (x + h * .24, y - h * .20), (x, y - h * .12), (x - h * .24, y - h * .20), (x - h * .19, y - h * .48), (x - h * .09, y - h * .78)]), c[0])
    tiers = [(.12, .74), (.19, .84), (.27, .82), (.35, .76), (.43, .70), (.51, .62), (.59, .53), (.67, .44), (.75, .34), (.82, .25)]
    for i, (f, w) in enumerate(tiers):
        for sd in ((-1, 1) if i % 2 else (1, -1)):
            ww = h * w * .48 * q.uniform(.86, 1.12) + 6; yy = y - h * f + sd * h * .012; hh = h * .052 * (1 - f * .35); x0 = x - sd * ww * .16; tip = (x + sd * ww, yy - hh * .5)
            top = f'M{f1(x0)} {f1(yy-hh*.9)}C{f1(x+sd*ww*.35)} {f1(yy-hh*1.6)} {f1(x+sd*ww*.72)} {f1(yy-hh*1.25)} {f1(tip[0])} {f1(tip[1])}'; low = ''; n = 5; px = tip[0]
            for z in range(1, n + 1):                                  # soft hanging sprays under the bough
                nx = tip[0] + (x0 - tip[0]) * z / n; ny = yy + hh * .2; low += f'C{f1(px-sd*ww*.02)} {f1(yy+hh*q.uniform(.7,1.2))} {f1(nx+sd*ww*.05)} {f1(yy+hh*q.uniform(.7,1.1))} {f1(nx)} {f1(ny)}'; px = nx
            s.path(top + low + 'Z', c[1] if sd < 0 else c[0])
            s.path(top + f'C{f1(x+sd*ww*.66)} {f1(yy-hh*.5)} {f1(x+sd*ww*.35)} {f1(yy-hh*.45)} {f1(x0)} {f1(yy-hh*.1)}Z', c[3] if sd < 0 and i % 3 == 1 else (c[2] if sd < 0 else c[1]))
    for sg, c_ in ((1, c[0]), (-1, c[2])): s.path(f'M{x} {f1(y-h*1.08)}C{x+sg*4} {f1(y-h*1.0)} {x+sg*13} {f1(y-h*.93)} {x+sg*25} {f1(y-h*.865)}Q{x+sg*18} {f1(y-h*.835)} {x+sg*13} {f1(y-h*.858)}Q{x+sg*7} {f1(y-h*.825)} {x} {f1(y-h*.85)}Z', c_)

for x, h, sd in ((1552, 322, 3), (1694, 408, 9), (1622, 376, 5)): fir(x, 1520, h, sd)
tower(1462, 1006)

# the hall at the foot of the tower, seen under the cherry tree
s.poly([(1236,1440),(1262,1396),(1702,1396),(1702,1442)], s.grad('#6f62e6', '#4a3fb8')); s.rect(1232, 1438, 474, 206, s.grad('#ffc9c4', '#ffe0bd')); s.rect(1226, 1434, 480, 12, '#fff0e2')
for i in range(8):
    x = 1252 + i * 60
    for y in (1462, 1556): s.rect(x - 3, y - 3, 40, 66, '#fff0e2'); s.rect(x, y, 34, 60, glass); s.rect(x + 15, y, 4, 60, '#c98299'); s.rect(x, y + 22, 34, 4, '#c98299')
    s.rect(x + 43, 1446, 9, 198, '#ffeedd'); s.rect(x + 49, 1446, 5, 198, '#e9a5b0')
s.rect(1226, 1532, 480, 9, '#fff0e2'); s.rect(1226, 1630, 480, 14, '#f2bfa9')

# hedges, cherry rows and lamps on the way to the mountain
def row(sd, items):
    for d, k, n in items:
        y = 1500 + d; x = AX + sd * (28 + d * 1.62); shade(x + 14 * k, y + 1, 62 * k, 9 * k); use(n, x, y, k, flip=sd > 0)
for sd in (-1, 1): row(sd, ((17, .19, 'uwtB'), (24, .27, 'uwtA'), (36, .38, 'uwtB'), (56, .54, 'uwtA'), (86, .78, 'uwtB'), (132, 1.12, 'uwtA'))[:5 if sd > 0 else 6])
shade(660, 1664, 150, 13); cedar(652, 1664, 350, 4)

# ================================================================ Drumheller Fountain
PX, OY, ORX, ORY, IY, IRX, IRY = AX, 1830, 835, 170, 1813, 790, 143
def oval(cx, cy, rx, ry, rev=False): return f'M{f1(cx-rx)} {f1(cy)}A{rx} {ry} 0 1 {0 if rev else 1} {f1(cx+rx)} {f1(cy)}A{rx} {ry} 0 1 {0 if rev else 1} {f1(cx-rx)} {f1(cy)}Z'
def oy(x, sg=1): return OY + sg * ORY * math.sqrt(max(0, 1 - ((x - PX) / ORX) ** 2))
# the ring path and the red brick square in front
s.path(oval(PX, 1836, 968, 202), '#ffe0c0'); s.path(oval(PX, 1838, 948, 194), s.grad('#ffb59a', '#ee8a72', '#dd6355', '#d9604f'))
sq = s.clip(f'<path d="{oval(PX, 1838, 948, 194)}M-4 1842H1704V2204H-4Z"/>'); s.raw(f'<g clip-path="{sq}">'); s.defs.append('<linearGradient id="uwmort" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e27a66"/><stop offset=".09" stop-color="#cc5759"/><stop offset=".24" stop-color="#a93550"/></linearGradient>'); s.rect(-2, 1772, 1704, 432, 'url(#uwmort)')
BRK = ['#dd5c50', '#d24f4b', '#e86f5a', '#c64650']; bk = [[], [], [], []]; q = random.Random(8); z = 1 / 268; i = 0
while z > 1 / 730:
    y0, y1 = YH + 1 / z, YH + 1 / (z - .000088); g = 5 * (y1 - 1500) / 700; i += 1
    for k in range(-22, 17):
        xa, xb = (k + (i % 2) * .5) * 112, (k + 1 + (i % 2) * .5) * 112 - 7; f = lambda x, y: AX + x * (y - YH) / 700
        a_ = [(f(xa, y0), y0), (f(xb, y0), y0), (f(xb, y1 - g), y1 - g), (f(xa, y1 - g), y1 - g)]
        mx = sum(p_[0] for p_ in a_) / 4
        if a_[1][0] < -4 or a_[0][0] > 1704 or (abs(mx - PX) < ORX - 50 and (y0 + y1) / 2 < oy(mx) - 6): continue
        bk[q.choice([0, 0, 0, 1, 1, 2, 2, 3])].append(a_)
    z -= .000088
for c, b_ in zip(BRK, bk): mp(b_, c)
s.raw('</g>')
# steps, rhododendrons (the state flower) and clipped shrubs in front of the library
for i in range(4): e = 1 - i * .22; x0, y0 = F(30.5 - i * 1.6, 0); x1, y1 = F(63.5 + i * 1.6, 0); s.poly([(x0, y0 + 4 + i * 7), (x1, y1 + 4 + i * 8), (x1, y1 - 6 + i * 8), (x0, y0 - 6 + i * 7)], ['#fff3e2', '#f7cdb4', '#ffeedd', '#eebfae'][i])
def bush(cx, cy, rx, ry, sd, bloom=5):
    s.path(scal(cx + 4, cy + 6, rx, ry, 12, sd), '#0d4a52'); s.path(scal(cx, cy, rx, ry, 12, sd), '#156a58'); s.path(scal(cx - rx * .14, cy - ry * .2, rx * .7, ry * .62, 10, sd + 5), '#23875c')
    q = random.Random(sd)
    for _ in range(bloom):
        a_ = q.uniform(0, 6.28); e = q.uniform(.15, .72); x, y = cx + rx * e * math.cos(a_), cy - ry * .1 + ry * e * math.sin(a_); r = q.uniform(7.5, 10)
        s.path(''.join(f'M{f1(x+r*.8*math.cos(g)-r*.62)} {f1(y+r*.7*math.sin(g))}a{f1(r*.62)} {f1(r*.62)} 0 1 0 {f1(r*1.24)} 0a{f1(r*.62)} {f1(r*.62)} 0 1 0 {f1(-r*1.24)} 0Z' for g in [k * 1.2566 for k in range(5)]), q.choice(['#ff6fae', '#ff8fc4', '#e24b9a'])); s.circle(x, y, r * .5, '#ffd3e6')
for a_ in ((560,1628,58,40,3,3),(372,1626,40,46,4,3),(420,1596,46,66,5,4),(478,1590,52,74,6,5),(536,1612,46,58,7,4),(344,1652,34,26,8,2),(448,1650,54,28,9,3),(520,1654,52,24,10,3)): bush(*a_)

# people: small paper figures, feet at x,y
def person(x, y, h, skin, hair, top, leg, pose='walk', pack=None, flip=False, bun=0):
    with s.at(x, y, h / 100, 0, flip):
        s.ellipse(2, 1, 24, 4.5, '#5a2560', opacity=.3)
        if pose == 'sit': s.path('M2 -42H-20V-8', stroke=leg, sw=11); s.path('M6 -42H-13V-6', stroke=darken(leg, .2), sw=10)
        else:
            s.path('M3 -46L14 -3', stroke=darken(leg, .2), sw=10); s.path('M-2 -46L-11 -3', stroke=leg, sw=10); s.path('M-20 1h13v-6h-6ZM6 1h14v-6h-7Z', '#2b1c55')
        if pack: s.rect(6, -80, 17, 32, pack, r=7); s.rect(15, -76, 8, 26, darken(pack, .2), r=4)
        s.path('M-12 -78C-10 -84 8 -84 11 -78L13 -42C6 -38 -8 -38 -13 -42Z', top); s.path('M4 -83C8 -82 10 -80 11 -78L13 -42C10 -40 6 -39 3 -39Z', darken(top, .18))
        if pose == 'photo': s.path('M-6 -74L-21 -80L-24 -90', stroke=top, sw=8); s.rect(-31, -102, 9, 15, '#2b1c55', r=2); s.circle(-24, -90, 4.4, skin)
        elif pose == 'wave': s.path('M-7 -74L-20 -84L-19 -98', stroke=top, sw=8); s.circle(-19, -100, 4.6, skin)
        elif pose == 'sit': s.path('M-4 -72L-14 -56L-24 -58', stroke=top, sw=8); s.poly([(-36,-66),(-24,-62),(-24,-52),(-36,-56)], '#ffffff'); s.poly([(-24,-62),(-14,-66),(-14,-56),(-24,-52)], '#ffd23f')
        else: s.path('M-6 -74L-14 -58L-10 -46', stroke=darken(top, .1), sw=8); s.circle(-10, -45, 4.4, skin)
        s.rect(-4, -88, 8, 10, darken(skin, .12)); s.circle(-1, -96, 11, skin); s.path('M-10 -100C-10 -112 10 -112 11 -98C11 -92 9 -88 6 -86C6 -94 2 -100 -10 -100Z', hair)
        if bun: s.path('M4 -104C16 -104 18 -84 12 -72C8 -76 8 -90 4 -96Z', hair)
S1, S2, S3, S4, S5 = SKIN
def lamp(x, y, h):
    k = h / 100
    with s.at(x, y, k):
        s.ellipse(3, 0, 13, 3, '#176b52', opacity=.55); s.circle(0, -96, 25, '#ffe58a', opacity=.30); s.circle(0, -96, 17, '#ffe58a', opacity=.45); s.rect(-2.6, -86, 5.2, 86, '#2b1c55'); s.path('M-7 0L-4 -12H4L7 0Z', '#2b1c55'); s.circle(0, -96, 10, '#fff6c9'); s.path('M-8 -86H8L5 -90H-5ZM-6 -105H6L0 -113Z', '#2b1c55')
person(952, 1598, 27, S1, '#2b1c55', '#ffc22e', '#3b2a78'); person(884, 1572, 20, S2, '#7a4a2a', '#26d3bd', '#3b2a78')
lamp(706, 1656, 108); lamp(1134, 1656, 108)
person(1040, 1652, 44, S5, '#2b1c55', '#ff5c6c', '#3f3180', 'photo', None, True); person(1062, 1654, 42, S4, '#1d1238', '#ffc22e', '#5a2560', 'walk', '#26d3bd', True, 1)
person(752, 1655, 45, S3, '#4a2418', '#26a7f0', '#3b2a78', 'photo', '#ffc22e', False); person(1206, 1666, 50, S2, '#d98b3a', '#8455ff', '#2b4a9a', 'wave', None, False, 1)
person(1324, 1680, 56, S1, '#1d1238', '#ff8a2e', '#3f3180', 'walk', '#8455ff'); person(1362, 1682, 52, S5, '#6b3a2a', '#26d3bd', '#5a2560', 'walk', None, False, 1)
person(38, 1744, 78, S4, '#1d1238', '#ffc22e', '#3f3180', 'walk', '#ff5c6c', True); person(92, 1738, 74, S3, '#2b1c55', '#ff6fae', '#2b4a9a', 'walk', '#8455ff', True, 1)
# outer wall of the pond, stone by stone
def wall(n=56): return [(PX - ORX * math.cos(math.pi * i / n), OY + ORY * math.sin(math.pi * i / n)) for i in range(n + 1)]
wh = lambda y: 76 * (y - YH) / 500
W = wall(); sh = [(x, y + wh(y) * 1.32) for x, y in W]; s.path(P(W + sh[::-1]), '#7d2447', opacity=.55)
s.path(P(W + [(x, y + wh(y)) for x, y in W][::-1]), s.grad('#ffd9cf', '#eeb0c4', '#b98be0', angle=0))
mp([[(x - 1.6, oy(x)), (x + 1.6, oy(x)), (x + 1.6, oy(x) + wh(oy(x))), (x - 1.6, oy(x) + wh(oy(x)))] for x in [PX + ORX * math.sin(a_ * .125) for a_ in range(-11, 12)]], '#b577a8')
s.path(P([(x, y + 13) for x, y in W] + [(x, y + 20) for x, y in W][::-1]), '#c786b4'); s.path(P([(x, y + wh(y) - 12) for x, y in W] + [(x, y + wh(y)) for x, y in W][::-1]), '#c786b4')
# coping
s.path(oval(PX, OY, ORX, ORY), '#fff0e4'); s.path(oval(PX, OY - 3, ORX - 10, ORY - 6), '#f6d3d8')
mp([[(PX + ORX * math.cos(a_ - .003), OY + ORY * math.sin(a_ - .003)), (PX + ORX * math.cos(a_ + .003), OY + ORY * math.sin(a_ + .003)), (PX + IRX * math.cos(a_ + .003), IY + IRY * math.sin(a_ + .003)), (PX + IRX * math.cos(a_ - .003), IY + IRY * math.sin(a_ - .003))] for a_ in [i * math.pi / 24 + .06 for i in range(48)]], '#c786b4')
s.path(oval(PX, IY, IRX, IRY), '#8a5bb0')
pond = s.clip(f'<path d="{oval(PX, IY, IRX, IRY)}"/>')
s.raw(f'<g clip-path="{pond}">'); s.path(oval(PX, IY + 9, IRX - 2, IRY), s.grad('#8fe6e6', '#2cbfd8', '#1490cf', '#1a63b8'))
# reflections: every dash takes its color from what stands above it, mirrored in the water
def inside(x, y, poly):
    c = False; j_ = len(poly) - 1
    for i_ in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i_], poly[j_]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi: c = not c
        j_ = i_
    return c
def mirror(x, y):
    m = 3000 - y
    if inside(x, m, out): return ('#fff1f4' if x < 930 - (m - 1150) * .12 else '#b7a0f5') if m < 1345 else '#ff9cc6'
    if x < 640 and y < 1810: return '#ffd873' if int(x / 34) % 2 else '#ffb9a0'
    if x > 1230 and y < 1840: return '#ff9ccb'
    return '#ff7fb4' if m > 1290 else ('#b765dc' if m > 1130 else '#7a52d8')
q = random.Random(12); dash = {}; y = 1688
while y < 1950:
    hh = 2.4 + (y - 1688) / 60; x = PX - 780 + q.uniform(0, 60)
    while x < PX + 780:
        w = q.uniform(24, 95) * (.7 + (y - 1688) / 300); dash.setdefault(mirror(x + w / 2, y), []).append((x, y + q.uniform(-2, 2), w, hh)); x += w + q.uniform(14, 90)
    y += 7 + (y - 1688) / 26
y = 1700
while y < 1925:                                                            # the snowy mountain, upside down in the pond
    x = PX - 330 + q.uniform(0, 40)
    while x < PX + 330:
        w = q.uniform(40, 120); m = 3000 - y - 4
        if inside(x + w * .2, m, out) and inside(x + w * .8, m, out) and m < 1335: dash.setdefault(mirror(x + w / 2, y + 4), []).append((x, y + 4, w, 4 + (y - 1700) / 70))
        x += w + q.uniform(8, 40)
    y += 11 + (y - 1700) / 30
for c, L in dash.items(): s.path(''.join(f'M{f1(x)} {f1(y)}q{f1(w/2)} {f1(-h_)} {f1(w)} 0q{f1(-w/2)} {f1(h_)} {f1(-w)} 0Z' for x, y, w, h_ in L), c, opacity=.85)
# rings that run out from the jet
for rx, ry, c, sw in ((150, 20, '#ffffff', 5), (250, 36, '#c9f7f7', 4.5), (380, 58, '#a5edf3', 4)): s.path(f'M{PX-rx} 1748A{rx} {ry} 0 0 0 {PX+rx} 1748', stroke=c, sw=sw, opacity=.9)
s.raw('</g>')
# the jet: overlapping spurts of different heights that break into drops at the top
def spurts(L, col): s.path(''.join(f'M{PX+a_} 1750C{PX+a_-3} {f1(1750-(1750-y_)*.42)} {f1(PX+t_-(b_-a_)*.30)} {f1(y_+(1750-y_)*.30)} {f1(PX+t_)} {y_}C{f1(PX+t_+(b_-a_)*.30)} {f1(y_+(1750-y_)*.30)} {PX+b_+3} {f1(1750-(1750-y_)*.42)} {PX+b_} 1750Z' for a_, b_, t_, y_ in L), col)
spurts([(-48,-8,-30,1440),(-40,8,-19,1384),(-28,28,-7,1342),(-14,42,7,1306),(4,54,20,1350),(18,62,33,1396),(28,68,44,1452)], '#b5e7f8')
spurts([(-40,-10,-27,1456),(-33,6,-17,1400),(-20,22,-6,1358),(-8,34,7,1322),(10,46,19,1366),(24,54,31,1412),(34,60,41,1468)], '#ffffff')
spurts([(-24,-16,-15,1470),(-6,2,-2,1420),(12,21,10,1396),(30,37,24,1480)], '#a5e2f6')
drops = [(-9,1318,4.6),(20,1322,4.6),(5,1288,4),(-24,1352,4.6),(35,1362,5),(-4,1268,3.2),(16,1276,3.4),(48,1404,5),(-38,1398,4.6),(58,1446,4.2),(-48,1444,4.2),(29,1334,3.4)]
s.path(''.join(f'M{PX+x} {f1(y-r*2.2)}C{PX+x+r*.4} {f1(y-r)} {PX+x+r} {f1(y-r*.4)} {PX+x+r} {f1(y+r*.3)}A{r} {r} 0 1 1 {PX+x-r} {f1(y+r*.3)}C{PX+x-r} {f1(y-r*.4)} {PX+x-r*.4} {f1(y-r)} {PX+x} {f1(y-r*2.2)}Z' for x, y, r in drops), '#ffffff')
for sd in (-1, 1):
    for x0, h_, x1, y0 in ((196, 96, 80, 1756), (150, 122, 60, 1742), (230, 70, 122, 1768)):
        A_, B_, C_ = (PX + sd * x1, y0 - 4), (PX + sd * (x0 - 30), y0 - h_ * 2), (PX + sd * x0, y0)
        def bez(z, o): x = (1-z)**2*A_[0]+2*z*(1-z)*B_[0]+z*z*C_[0]; y = (1-z)**2*A_[1]+2*z*(1-z)*B_[1]+z*z*C_[1]; dx, dy = 2*(1-z)*(B_[0]-A_[0])+2*z*(C_[0]-B_[0]), 2*(1-z)*(B_[1]-A_[1])+2*z*(C_[1]-B_[1]); m = math.hypot(dx, dy); return x - dy / m * o, y + dx / m * o
        zs = [i / 12 for i in range(13)]
        s.path(sm([bez(z, 4 + 5 * z) for z in zs] + [bez(z, -4 - 5 * z) for z in zs[::-1]], True, .16), '#9fdcf3'); s.path(sm([bez(z, 2.6 + 1.6 * z) for z in zs] + [bez(z, -2.6 - 1.6 * z) for z in zs[::-1]], True, .16), '#ffffff')
        s.ellipse(C_[0], C_[1] + 2, 19, 5.5, '#ffffff'); s.ellipse(C_[0] + 2, C_[1] + 3, 11, 3, '#bfeaf6')
s.path(scal(PX + 4, 1750, 92, 14, 14, 3), '#ffffff'); s.path(scal(PX + 12, 1755, 60, 7.5, 11, 4), '#c9eff9')

# ================================================================ the old cherry tree on the right
# flower bed with a stone curb
s.path('M1388 2204C1400 2156 1440 2116 1502 2092C1560 2072 1630 2062 1704 2060V2204Z', '#8d2c4e', opacity=.5)
s.path('M1404 2204C1416 2154 1456 2112 1516 2088C1572 2066 1636 2056 1704 2052V2204Z', '#ffe9d9'); s.path('M1424 2204C1436 2160 1472 2122 1528 2101C1580 2081 1640 2070 1704 2066V2204Z', '#d79bbb'); s.path('M1431 2204C1444 2164 1478 2130 1532 2109C1584 2090 1642 2079 1704 2075V2204Z', '#2f9a5b')
# trunk and limbs
s.ellipse(1628, 2100, 92, 13, '#176b52', opacity=.7)
bark = 'M1534 2098C1558 2080 1572 2044 1576 1980C1580 1900 1570 1836 1552 1772C1538 1722 1514 1676 1470 1632C1424 1588 1360 1548 1262 1516L1268 1500C1370 1522 1444 1556 1500 1602C1526 1624 1542 1642 1552 1660C1562 1622 1556 1560 1540 1500C1528 1456 1520 1420 1514 1372L1530 1368C1540 1416 1556 1456 1572 1500C1586 1540 1594 1576 1598 1612C1618 1570 1652 1524 1706 1486V1522C1668 1558 1642 1606 1634 1664C1626 1730 1636 1800 1648 1880C1658 1950 1662 2040 1704 2084V2104H1534Z'
s.path(bark, '#5d2b66'); s.poly([(1584,1540),(1626,1540),(1612,1650),(1590,1650)], '#5d2b66')
s.path('M1534 2098C1558 2080 1572 2044 1576 1980C1580 1900 1570 1836 1552 1772C1538 1722 1514 1676 1470 1632C1424 1588 1360 1548 1262 1516L1266 1505C1366 1532 1440 1572 1488 1620C1532 1666 1562 1724 1578 1786C1596 1856 1604 1930 1600 1990C1596 2044 1582 2080 1566 2100Z', '#94538f')
for x, y, w in ((1578,2046,34),(1586,2000,26),(1590,1944,40),(1586,1896,24),(1578,1850,38),(1566,1800,26),(1552,1748,30),(1614,1972,30),(1618,1910,24),(1612,1838,26),(1604,1768,22),(1602,1700,20),(1626,2030,28),(1530,1690,22)): s.path(f'M{x} {y}q{w/2} {-5} {w} 2', stroke='#3f1c4d', sw=6)
for x, y, w in ((1584,2022,20),(1594,1968,18),(1584,1874,18),(1572,1824,18)): s.path(f'M{x} {y}q{w/2} -4 {w} 1', stroke='#c98abf', sw=5)
# blossom clouds, back to front
def puff(cx, cy, rx, ry, sd, c=('#d14a92', '#ff86bd', '#ffb3d6', '#ffdcec'), n=13):
    s.path(scal(cx + 7, cy + 10, rx, ry, n, sd), c[0]); s.path(scal(cx, cy, rx, ry, n, sd), c[1]); s.path(scal(cx - rx * .12, cy - ry * .18, rx * .74, ry * .66, n - 2, sd + 50), c[2]); s.path(scal(cx - rx * .28, cy - ry * .40, rx * .36, ry * .30, 8, sd + 90), c[3])
DK = ('#a92f7c', '#d9559b', '#ee77b2', '#ff9ccb'); MD = ('#c9438c', '#ff7fb8', '#ffa9d0', '#ffd0e5'); LT = ('#df62a2', '#ffa3cd', '#ffcde3', '#fff0f7')
for a_ in ((1420,1452,118,76,1,DK),(1560,1410,120,88,2,DK),(1680,1380,110,110,3,DK),(1330,1500,84,50,4,DK),(1640,1530,110,70,5,DK),(1500,1540,86,46,6,DK)): puff(*a_)
for a_ in ((1690,1296,104,80,11,MD),(1636,1300,86,58,19,MD),(1600,1340,104,70,12,MD),(1500,1382,96,64,13,MD),(1396,1420,92,58,14,MD),(1296,1470,78,46,15,MD),(1690,1440,92,72,16,MD),(1584,1470,90,54,17,MD),(1448,1494,84,44,18,MD)): puff(*a_)
for a_ in ((1690,1262,72,48,21,LT),(1618,1290,60,38,32,LT),(1712,1356,62,54,22,LT),(1556,1326,74,44,23,LT),(1452,1376,70,40,24,LT),(1350,1430,64,34,25,LT),(1642,1408,72,44,26,LT),(1524,1442,66,34,27,LT),(1262,1488,46,26,28,LT),(1700,1512,62,40,29,LT),(1590,1540,60,30,30,LT),(1392,1494,56,26,31,LT)): puff(*a_)
q = random.Random(31)
for _ in range(120):
    e = q.random(); cx = 1240 + 470 * e; cy = 1500 - 200 * e ** 1.1 + q.uniform(-60, 90) * (.5 + e * .8); use(q.choice(['uwf1', 'uwf1', 'uwf2', 'uwf3']), cx, cy, q.uniform(.7, 1.35), q.uniform(0, 72))

# ================================================================ the duck family (all drawn facing left, feet at 0,0)
def duckling(mode='walk'):
    Y, Yl, Yd, B, Bd, O, Od = '#ffd63f', '#ffec94', '#f0ac2a', '#8d5a36', '#6b4028', '#ff8a2e', '#d9601f'
    def d():
        if mode == 'walk':
            s.path('M2 -14L-4 -3', stroke=O, sw=5.5); s.path('M-20 2L-3 -7L6 2Z', O); s.path('M20 -14L27 -4', stroke=Od, sw=5.5); s.path('M12 2L27 -7L34 2Z', Od)
        elif mode == 'step':
            s.path('M6 -14L10 -3', stroke=O, sw=5.5); s.path('M-6 2L10 -7L18 2Z', O); s.path('M18 -14L8 -8', stroke=Od, sw=5.5); s.path('M-4 -6L10 -13L14 -4Z', Od)
        elif mode == 'hop':
            s.path('M4 -12L-6 2', stroke=O, sw=5.5); s.path('M-22 8L-7 -2L2 8Z', O); s.path('M20 -12L30 0', stroke=Od, sw=5.5); s.path('M18 8L31 -2L40 6Z', Od)
        s.path('M-30 -44C-34 -26 -22 -10 2 -8C24 -6 42 -16 48 -36C52 -46 54 -52 60 -58C50 -60 40 -58 32 -60C18 -64 -26 -70 -30 -44Z', Y)
        s.path('M-26 -26C-18 -12 -4 -8 6 -8C26 -7 42 -17 48 -36C50 -42 52 -48 55 -53C42 -40 30 -22 -26 -26Z', Yd)
        s.path('M4 -63C18 -66 36 -59 60 -58C54 -52 52 -46 48 -36C38 -44 14 -46 4 -63Z', B)
        s.circle(-18, -76, 24, Y); s.path('M-40 -68C-34 -56 -14 -50 2 -62C-4 -58 -22 -58 -40 -68Z', Yd)
        s.path('M-34 -94C-22 -106 2 -102 6 -80C8 -70 4 -62 -2 -58C-2 -76 -14 -90 -34 -94Z', B); s.path('M-30 -76Q-14 -82 4 -72', stroke=Bd, sw=4.5)
        s.path('M-38 -84C-48 -84 -60 -79 -62 -74C-56 -68 -46 -68 -37 -71Z', O); s.path('M-59 -72C-54 -68 -46 -68 -37 -71L-37 -75C-44 -72 -52 -71 -59 -72Z', Od)
        s.circle(-28, -80, 4.8, NIGHT); s.circle(-29.6, -81.8, 1.7, '#ffffff'); s.ellipse(-22, -67, 5, 3.4, '#ffb27a')
        if mode == 'hop':
            s.path('M2 -46C2 -66 18 -92 40 -96C44 -84 40 -76 34 -70C40 -70 42 -66 38 -60C30 -50 14 -40 2 -46Z', Yl); s.path('M10 -46C18 -60 26 -72 38 -84C40 -78 38 -74 34 -70C40 -70 42 -66 38 -60C32 -52 20 -44 10 -46Z', B)
        else:
            s.path('M-6 -44C4 -54 24 -52 38 -40C30 -30 4 -26 -6 -44Z', Yl); s.path('M2 -38C14 -34 28 -34 38 -40C30 -30 10 -28 2 -38Z', B)
    return d
for m in ('walk', 'step', 'hop'): sym('uwd' + m[0], duckling(m))

def hen():
    b, d, l, o = '#b87d50', '#7d4c30', '#e6bb8a', '#ff9437'
    s.path('M-8 -26L-14 -4M34 -24L42 -4', stroke=o, sw=8); s.path('M-38 3L-14 -10L0 3Z', o); s.path('M20 3L42 -10L56 3Z', '#d96a22')
    s.path('M-62 -104C-88 -88 -88 -56 -66 -38C-44 -20 -6 -14 30 -18C66 -22 92 -42 112 -72L126 -92C108 -90 84 -98 62 -102C34 -108 2 -112 -24 -106Z', b)
    s.path('M-70 -42C-48 -22 -6 -14 30 -18C66 -22 92 -42 112 -72C90 -52 20 -26 -70 -42Z', d)
    s.path('M-62 -100C-74 -114 -88 -124 -86 -146C-84 -168 -60 -180 -40 -172C-22 -164 -20 -146 -26 -130C-30 -118 -26 -110 -20 -102Z', b)
    s.path('M-84 -152C-80 -170 -58 -180 -40 -172C-26 -166 -21 -154 -24 -138C-34 -158 -58 -164 -84 -152Z', d); s.path('M-82 -148Q-54 -156 -26 -140', stroke=d, sw=5)
    s.path('M-86 -140C-84 -126 -66 -116 -50 -114C-42 -122 -40 -132 -46 -138C-58 -144 -74 -146 -86 -140Z', l)
    s.path('M-82 -156C-94 -160 -112 -162 -122 -156C-116 -148 -98 -146 -84 -145Z', o); s.path('M-84 -142C-94 -142 -106 -138 -112 -130C-104 -128 -92 -130 -83 -134Z', '#d96a22'); s.path('M-84 -146L-106 -144L-84 -139Z', '#7a1f4a'); s.path('M-92 -158l10 3l-1 7l-10 -1Z', d)
    s.circle(-66, -152, 6, NIGHT); s.circle(-68, -154.4, 2.1, '#ffffff')
    s.path('M-34 -92C0 -106 60 -98 104 -72C84 -50 34 -38 -4 -46C-30 -52 -44 -74 -34 -92Z', '#9a6440'); s.path('M-34 -92C0 -106 60 -98 104 -72C62 -86 10 -88 -36 -76Z', l)
    s.path('M40 -62C56 -60 74 -64 90 -72C82 -60 62 -52 44 -50Z', '#3f62e8'); s.path('M38 -64C56 -62 76 -66 92 -76L90 -72C74 -64 56 -60 40 -62ZM44 -50C62 -52 82 -60 90 -72L94 -70C84 -56 62 -47 44 -45Z', '#ffffff')
    s.path(''.join(f'M{x} {y}q5 9 13 1' for x, y in ((-22,-80),(-2,-82),(18,-82),(38,-78),(-24,-66),(-6,-68),(14,-68),(-10,-56),(8,-55),(26,-58))), stroke=d, sw=4.5)
    s.path(''.join(f'M{x} {y}q5 8 12 1' for x, y in ((-74,-84),(-60,-92),(-76,-68),(-58,-76),(-68,-54),(-52,-62),(-46,-46),(-54,-104),(-42,-118))), stroke=d, sw=4)
def drake():
    s.path('M-62 -18C-84 -8 -84 10 -62 18L70 18C100 8 112 -18 116 -44C92 -36 80 -40 60 -44C20 -52 -30 -46 -62 -18Z', '#e9e4f4'); s.path('M-72 4C-70 12 -66 16 -62 18L70 18C96 9 108 -12 114 -34C92 0 10 12 -72 4Z', '#b9b0d6')
    s.path('M-46 -40C-86 -34 -96 0 -70 18H-40C-22 0 -24 -26 -30 -44Z', '#8a3f36'); s.path('M-78 8C-74 14 -72 16 -70 18H-40C-30 8 -26 -4 -26 -16C-38 2 -56 10 -78 8Z', '#6a2a38')
    s.path('M-20 -40C14 -56 66 -48 96 -30C70 -8 14 -2 -16 -16C-26 -22 -28 -34 -20 -40Z', '#a99cc6'); s.path('M-20 -40C14 -56 66 -48 96 -30C56 -38 14 -40 -24 -28Z', '#d6cdea'); s.path('M44 -16C60 -16 78 -22 92 -32L80 -14C68 -6 54 -5 44 -6Z', '#3f62e8')
    s.path('M92 -34C104 -38 114 -46 122 -60C124 -44 120 -30 112 -20C104 -20 96 -26 92 -34Z', '#2a1f52'); s.path('M96 -44C98 -58 110 -62 114 -54', stroke='#2a1f52', sw=6)
    s.path('M-50 -42C-62 -58 -78 -66 -76 -90C-74 -114 -46 -124 -26 -112C-8 -100 -12 -78 -20 -64C-24 -56 -26 -48 -26 -42Z', '#14935f'); s.path('M-24 -110C-8 -100 -12 -78 -20 -64C-24 -56 -26 -48 -26 -42L-40 -44C-30 -64 -18 -86 -24 -110Z', '#0b6a55'); s.path('M-68 -98C-62 -110 -48 -114 -38 -110', stroke='#6fe8a8', sw=6)
    s.path('M-54 -44C-44 -36 -34 -36 -25 -42L-26 -50C-34 -44 -44 -44 -52 -50Z', '#ffffff'); s.path('M-72 -96C-86 -98 -104 -92 -110 -86C-102 -78 -84 -78 -73 -82Z', '#ffc93c'); s.path('M-107 -84C-100 -78 -84 -78 -73 -82L-73 -87C-84 -83 -98 -82 -107 -84Z', '#e39a1c'); s.circle(-54, -92, 5.6, NIGHT); s.circle(-56, -94, 2, '#ffffff')

# the drake looks on from the water
with s.at(1216, 1886, .92):
    s.ellipse(12, 20, 118, 12, '#1a63b8', opacity=.75); drake(); s.path('M-96 20C-60 30 70 32 126 18', stroke='#d6fbff', sw=6); s.path('M-70 36C-30 44 50 44 92 36', stroke='#9fe6f2', sw=5)

# the duck ramp: a plank from the brick square up to the rim
RA, RB, RD = (886, 1990), (1298, 2148), (34, -30)
s.ellipse(830, 1986, 84, 8, '#c786b4', opacity=.8)
s.poly([(RA[0]+16,2078),(RB[0]-4,RB[1]+18),(RB[0]+58,RB[1]+2),(RB[0]+RD[0]+4,RB[1]+RD[1]),(RA[0]+120,2073)], '#7d2447', opacity=.6)
s.poly([(1064,2060),(1079,2066),(1079,2112),(1064,2110)], '#8a4b3a')
s.poly([RA, (RA[0]+RD[0],RA[1]+RD[1]), (RB[0]+RD[0]+8,RB[1]+RD[1]), RB], s.grad('#f2bd78', '#d9914f', angle=0)); s.poly([RA, RB, (RB[0]-2,RB[1]+16), (RA[0]-2,RA[1]+16)], '#a55f3c')
s.poly([(RA[0]+RD[0],RA[1]+RD[1]), (RB[0]+RD[0]+8,RB[1]+RD[1]), (RB[0]+RD[0]+6,RB[1]+RD[1]+5), (RA[0]+RD[0]-4,RA[1]+RD[1]+5)], '#ffdca4')
for i in range(9):
    e = .06 + i * .108; x, y = RA[0] + (RB[0]-RA[0]) * e, RA[1] + (RB[1]-RA[1]) * e; s.poly([(x, y - 5), (x + RD[0] * 1.05, y + RD[1] - 5), (x + RD[0] * 1.05 + 11, y + RD[1] - 1), (x + 11, y - 1)], '#ffe0b0'); s.poly([(x, y - 5), (x + 11, y - 1), (x + 11, y + 6), (x, y + 2)], '#8a4b3a')
def on(e): return RA[0] + 20 + (RB[0] - RA[0]) * e, RA[1] - 14 + (RB[1] - RA[1]) * e
for e, m, k in ((.22, 'w', .98), (.49, 's', .94), (.76, 'w', .98)): x, y = on(e); use('uwd' + m, x, y, k, 18)
s.ellipse(1362, 2178, 46, 7, '#7d2447', opacity=.6); use('uwdh', 1358, 2166, 1.0, 4)
with s.at(828, 1984, .98): hen()

# a great blue heron on its way from the lake marsh
with s.at(796, 1376, .92, 4):
    s.path('M4 -4C-10 -22 -14 -44 -6 -66C8 -60 24 -36 26 -6Z', '#3a3fae'); s.path('M20 2L62 6M18 5L60 12', stroke='#2c2a6c', sw=4); s.path('M-20 -4C-6 -14 18 -12 34 0C20 10 -8 10 -20 4Z', '#8fa2f0'); s.path('M-16 0C-30 8 -36 2 -34 -6C-33 -12 -40 -14 -44 -10', stroke='#dfe5ff', sw=8)
    s.path('M-40 -17C-34 -18 -28 -14 -22 -6C-30 -8 -38 -8 -44 -10Z', '#241a5c'); s.path('M-46 -14L-78 -6L-46 -5Z', '#ffb52e'); s.ellipse(-43, -10, 8, 5.4, '#f3f5ff'); s.path('M-49 -13Q-42 -18 -33 -12', stroke='#241a5c', sw=4); s.circle(-44.6, -10.2, 2.6, '#ffc83a'); s.circle(-44.9, -10.2, 1.6, '#241a5c')
    s.path('M-12 -4C-4 -30 14 -56 48 -74C52 -64 50 -58 46 -52C52 -52 50 -44 44 -40C48 -38 44 -30 38 -28C38 -16 30 -6 20 0Z', '#5f74e0'); s.path('M48 -74C52 -64 50 -58 46 -52C52 -52 50 -44 44 -40C48 -38 44 -30 38 -28C38 -16 30 -6 20 0C24 -24 34 -50 48 -74Z', '#33379c')

# an Anna's hummingbird, who stays in Seattle all year, visits the blossoms
use('uwf2', 1262, 1446, 1.3, 20); use('uwf1', 1240, 1452, 1.9, 8); use('uwf3', 1252, 1472, 1.2, 50)
with s.at(1136, 1456, .98, 16):
    s.path('M-2 -20C-22 -46 -44 -78 -78 -92C-74 -60 -48 -22 -8 -8Z', '#a9d8f5'); s.path('M-2 -20C-22 -46 -44 -78 -78 -92C-72 -74 -58 -52 -40 -36Z', '#e2f6ff'); s.path('M4 -22C-2 -54 -4 -88 -24 -118C-40 -88 -30 -44 -4 -12Z', '#d3effc'); s.path('M4 -22C-2 -54 -4 -88 -24 -118C-26 -86 -20 -52 -4 -12Z', '#ffffff')
    s.path('M-34 34L-74 62L-66 40L-80 36L-44 18Z', '#0b6a55'); s.path('M26 -22C22 8 -6 34 -44 36C-38 14 -22 -18 2 -38Z', '#12a86c'); s.path('M27 -20C24 4 4 24 -30 33C-16 20 0 0 8 -20Z', '#e6ecf4'); s.path('M2 -38C-14 -24 -28 -4 -36 16', stroke='#6fe8a8', sw=5)
    s.circle(20, -34, 16, '#12a86c'); s.path('M10 -46C18 -54 36 -50 36 -36C36 -22 26 -14 14 -16C22 -24 20 -36 10 -46Z', '#ff2f86'); s.path('M22 -48C32 -48 36 -40 35 -32', stroke='#ff9ac6', sw=4); s.path('M33 -40L92 -46L35 -32Z', '#2b1c55'); s.circle(22, -38, 3.8, NIGHT); s.circle(21, -39.4, 1.3, '#ffffff')
# flowers in purple and gold
def daffodil():
    s.path('M0 0C-2 -40 2 -70 0 -96', stroke='#3fae5a', sw=7); s.path('M-4 2C-22 -30 -26 -60 -22 -84C-12 -62 -4 -34 4 2Z', '#4fc46a'); s.path('M6 2C16 -24 26 -46 36 -58C32 -34 22 -12 12 2Z', '#26905a')
    with s.at(-2, -104, 1, -12):
        s.path(''.join(f'M0 0C{f1(20*math.cos(g-.78))} {f1(20*math.sin(g-.78))} {f1(33*math.cos(g-.36))} {f1(33*math.sin(g-.36))} {f1(35*math.cos(g))} {f1(35*math.sin(g))}C{f1(33*math.cos(g+.36))} {f1(33*math.sin(g+.36))} {f1(20*math.cos(g+.78))} {f1(20*math.sin(g+.78))} 0 0Z' for g in [i * 1.0472 + .3 for i in range(6)]), '#ffe169')
        s.path(''.join(f'M0 0L{f1(30*math.cos(g))} {f1(30*math.sin(g))}' for g in [i * 1.0472 + .3 for i in range(6)]), stroke='#f7b92e', sw=3.5); s.path(scal(0, 0, 15, 15, 9, 4, .05), '#ff9a2e'); s.circle(0, 0, 8.5, '#d9601f'); s.circle(0, 0, 3.4, '#ffd23f')
def tulip(c, l, d_):
    def f():
        s.path('M0 0C2 -36 -2 -60 0 -84', stroke='#3fae5a', sw=7); s.path('M-2 2C-24 -20 -30 -48 -28 -66C-14 -48 -4 -24 6 2Z', '#4fc46a'); s.path('M2 2C12 -18 24 -36 34 -44C32 -22 20 -6 10 2Z', '#26905a')
        s.path('M-22 -118C-28 -92 -18 -78 0 -78C18 -78 28 -92 22 -118C14 -112 10 -108 8 -104C6 -112 3 -120 0 -126C-3 -120 -6 -112 -8 -104C-10 -108 -14 -112 -22 -118Z', c); s.path('M8 -104C10 -108 14 -112 22 -118C28 -92 18 -78 0 -78C10 -84 10 -94 8 -104Z', d_); s.path('M-17 -106C-19 -96 -15 -88 -9 -84', stroke=l, sw=5)
    return f
sym('uwda', daffodil); sym('uwtu', tulip('#8455ff', '#c3a8ff', '#5a34d0')); sym('uwtw', tulip('#ff7fb8', '#ffd0e5', '#d9559b'))
for n, x, y, k, r, fl in (('uwtu',1484,2136,.72,-5,0),('uwda',1690,2112,.80,4,1),('uwda',1522,2150,.84,3,0),('uwtu',1662,2136,.86,2,1),('uwtw',1498,2196,.86,-4,0),('uwda',1462,2214,.98,-6,0),('uwtu',1546,2204,1.0,3,0),('uwda',1606,2198,1.04,2,1),('uwtu',1662,2214,1.1,5,1),('uwda',1700,2218,1.04,-3,0),('uwtw',1580,2226,.92,-6,1)): use(n, x, y, k, r, bool(fl))

# rain puddles that mirror the dawn
PUD = [(640,2140),(676,2124),(722,2126),(764,2112),(824,2110),(866,2122),(922,2126),(954,2142),(930,2158),(884,2160),(856,2176),(800,2184),(748,2174),(706,2178),(668,2164)]
s.path(sm([(x + (x - 797) * .035, y + (y - 2146) * .16 + 1) for x, y in PUD]), '#8f2c48', opacity=.75); pc = s.clip(f'<path d="{sm(PUD)}"/>'); s.raw(f'<g clip-path="{pc}">'); s.rect(630, 2100, 330, 92, s.grad('#ffb59c', '#ff86bd', '#a34fdc', '#5a35d6'))
s.poly([(700,2100),(728,2116),(752,2126),(774,2144),(790,2158),(804,2163),(818,2160),(832,2146),(858,2128),(884,2116),(912,2100)], '#fff3f3'); s.poly([(806,2100),(798,2130),(806,2146),(804,2163),(818,2160),(832,2146),(858,2128),(884,2116),(912,2100)], '#b9a2f6'); s.poly([(756,2100),(764,2118),(776,2128),(784,2112),(790,2100)], '#c79ade')
for x, y, w in ((650,2142,70),(716,2152,52),(846,2140,64),(740,2168,60),(826,2172,54),(886,2150,40),(770,2134,30)): s.path(f'M{x} {y}q{w/2} -4 {w} 0q{-w/2} 4 {-w} 0Z', '#ffe3f0', opacity=.8)
s.raw('</g>'); s.path(sm([(612,2168),(634,2162),(656,2170),(640,2180),(618,2178)]), '#e07fd0')

# coffee on the rim (this is Seattle) and a backpack full of books
s.ellipse(654, 1984, 34, 6, '#c786b4', opacity=.9)
with s.at(648, 1984):
    s.path('M-20 -62L-15 0H15L20 -62Z', '#fff6ea'); s.path('M6 -62L5 0H15L20 -62Z', '#ecd2dc'); s.path('M-18.6 -46L-16.4 -16H16.4L18.6 -46Z', '#6a3df2'); s.path('M6 -46L5.4 -16H16.4L18.6 -46Z', '#4a26c0'); s.circle(-3, -31, 7, '#ffc22e'); s.rect(-23, -70, 46, 9, '#3f3180', r=4); s.rect(-18, -77, 36, 9, '#5a49a8', r=4)
s.ellipse(134, 2150, 112, 12, '#7d2447', opacity=.6)
with s.at(120, 2148, 1.02):
    s.path('M-44 -150C-44 -186 20 -186 20 -150', stroke='#b8344f', sw=10)
    for x, y, w, h_, c, r_ in ((-30,-176,26,90,'#26d3bd',-6),(2,-184,24,90,'#ffc22e',4)):
        with s.at(x, y, 1, r_): s.rect(-w/2, 0, w, h_, c, r=4); s.rect(-w/2, 14, w, 7, '#ffffff'); s.rect(w/2 - 6, 0, 6, h_, darken(c, .2), r=2)
    s.path('M-72 -20C-78 -120 -58 -152 -12 -152C36 -152 56 -120 50 -20C48 -2 40 2 26 2H-48C-64 2 -70 -4 -72 -20Z', '#ff5c6c'); s.path('M14 -149C44 -140 56 -112 50 -20C48 -2 40 2 26 2H2C26 -20 34 -100 14 -149Z', '#d63a5a')
    s.path('M-58 -118C-46 -134 22 -134 36 -118', stroke='#ffd23f', sw=6); s.rect(-54, -78, 86, 62, '#ff8a86', r=16); s.path('M14 -78H16a16 16 0 0 1 16 16V-32a16 16 0 0 1 -16 16H0C14 -30 18 -60 14 -78Z', '#e0566e'); s.path('M-46 -62H24', stroke='#ffd23f', sw=6); s.circle(12, -56, 6, '#ffd23f')
    use('uwf1', -28, -40, 1.5, 20)
# petals on the ground, on the water and in the air (always below the skyline)
def petals(L, c):
    """notched cherry petals: x, y, length, angle, flatness (1 = in the air, .5 = lying flat)"""
    d = ''
    for x, y, z, a_, fl in L:
        ca, sa = math.cos(a_) * z, math.sin(a_) * z; g = lambda u_, v_: f'{f1(x+u_*ca-v_*sa)} {f1(y+(u_*sa+v_*ca)*fl)}'
        d += f'M{g(0,0)}C{g(.2,-.44)} {g(.7,-.5)} {g(1,-.17)}L{g(.84,0)}L{g(1,.17)}C{g(.7,.5)} {g(.2,.44)} {g(0,0)}Z'
    s.path(d, c)
KEEP = ((250,1400,360,800),(20,1950,210,210),(600,1620,150,390),(690,1780,280,220),(890,1880,560,310),(1090,1750,260,170),(700,1590,120,80),(1010,1590,90,70),(1180,1600,60,75),(1300,1610,90,80),(840,1300,160,470))
free = lambda x, y: not any(a_ < x < a_ + w and b_ < y < b_ + h for a_, b_, w, h in KEEP)
q = random.Random(23); G = [[], [], []]; COL = ('#ffc4de', '#ff93c3', '#fff0f6')
for _ in range(120):                                                      # lying on the bricks, thickest under the tree
    x = 1704 - 1700 * q.random() ** 1.35; y = q.uniform(2050, 2196)
    if y > oy(x) + 96 and free(x, y) and not (x > 1430 and y > 2010): G[q.choice((0, 0, 1, 2))].append((x, y, q.uniform(15, 21), q.uniform(0, 6.28), .55))
for _ in range(60):                                                       # afloat on the pond and on its rim
    a_, e = q.uniform(0, 6.28), q.uniform(.5, 1.03); x, y = PX + IRX * e * math.cos(a_), IY + 6 + IRY * e * math.sin(a_)
    if free(x, y) and x > 620 and not (1540 < x < 1660): G[q.choice((0, 1, 2))].append((x, y, q.uniform(12, 17), q.uniform(0, 6.28), .5))
for x, y, a_ in ((1166,1560,.6),(1262,1604,2.2),(1284,1716,.9),(1410,1660,2.6),(1150,1726,.2),(1248,1690,1.4),(1420,1742,.5),(1496,1716,2.0),(1378,1770,2.9),(1460,1822,1.1),(1396,1864,.3),(1510,1900,2.4),(1040,1560,2.7),(1480,1980,.8),(1436,1920,1.9),(1190,1500,2.4)): G[int(x + y) % 3].append((x, y, 21, a_, 1))
for g, c in zip(G, COL): petals(g, c)

# ================================================================ Chip takes a picture of the whole gang
CX, CY, CS = 420, 1856, 330; K = CS / 200; CC = '#8455ff'
def cxy(x, y): return CX + x * K, CY + y * K
s.ellipse(CX + 8, CY + 166 * K, 128 * K, 13 * K, '#7d2447', opacity=.6)
# rain boots, because this is Seattle
LH, RH, SL, SR = cxy(-142, -112), cxy(154, -42), cxy(-92, 16), cxy(92, 16)
s.arm(*SR, *cxy(152, 44), *RH, CS, CC); s.arm(*SL, *cxy(-164, -6), *LH, CS, CC)
s.chip(CX, CY, CS, pose='stand', mood='joy', color=CC, shoes='#ffc22e', shadow=False, arms=False, look=(-6, -5))
for sd in (-1, 1):
    with s.at(*cxy(42 * sd, 150), K, 0, sd < 0):
        s.path('M-17 -34H16V-8C22 -4 36 -4 40 8V15H-17Z', '#ffc22e'); s.path('M6 -34H16V-8C22 -4 36 -4 40 8V15H20C22 2 8 -4 6 -34Z', '#e3960f'); s.rect(-22, 0, 24, 16, '#ffc22e', r=5); s.rect(-20, -38, 39, 9, '#ffe07a', r=4); s.rect(-25, 11, 68, 10, '#8a4a1f', r=4); s.path('M-10 -26V-6', stroke='#fff0b0', sw=5)
# crown of cherry blossoms, with a duckling who thinks it is a nest
with s.at(*cxy(6, -112), 1.24, -4): duckling('hop')()
for i, (x, y, k, f, r) in enumerate(((-94,-84,1.7,2,10),(-80,-98,2.3,1,40),(-56,-107,2.0,3,0),(-34,-113,2.4,2,30),(-10,-117,2.2,1,55),(16,-117,2.0,3,12),(38,-113,2.4,1,33),(62,-107,2.1,2,8),(82,-97,2.3,1,60),(96,-83,1.7,3,20))):
    if i % 2: gx, gy = cxy(x, y + 7); s.path(f'M{f1(gx)} {f1(gy)}q-30 -2 -38 22q30 8 38 -22Z', '#4fc46a'); s.path(f'M{f1(gx)} {f1(gy)}q28 0 34 24q-28 2 -34 -24Z', '#2f9a5b')
    use('uwf%d' % f, *cxy(x, y), k, r)
# the phone, seen from behind
with s.at(LH[0] - 14, LH[1] - 62, 1, -9):
    s.rect(-50, -92, 100, 184, '#0f8f93', r=20); s.rect(-50, -92, 91, 178, '#26d3bd', r=20); s.path('M-38 40V-64a16 16 0 0 1 16 -16H4', stroke='#a6f7e6', sw=6)
    s.rect(-38, -80, 50, 50, '#12777f', r=14); s.circle(-24, -66, 9.5, NIGHT); s.circle(-2, -44, 9.5, NIGHT); s.circle(-26, -68, 3, '#8fd6f2'); s.circle(-4, -46, 3, '#8fd6f2'); s.circle(0, -67, 5, '#fff3b0')
    use('uwf1', 14, 2, 1.9, 12); use('uwf2', -18, 26, 1.3, 40)
s.glove(*LH, CS)
# one more duckling, landed on Chip's glove
s.glove(*RH, CS); use('uwdw', RH[0] - 6, RH[1] - 21, 1.02, -4)
s.save('/home/user/sky-book/art/open-washington.svg')
