import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('penn')
s = Scene('open-penn', u.palette, w=1700, h=2200, title='University of Pennsylvania under its GPU sky',
          desc='A spring evening at the relay races in Franklin Field: Chip sprints along the pink track and passes the baton to a turtle, while ducklings race past, a frog clears the high jump and a squirrel eats a soft pretzel. '
               'Behind the brick arches of the horseshoe stadium stand green College Hall, the red library and the towers of Philadelphia. ' + f'The violet sky holds {sum(u.counts.values()):,} stars, one for each GPU.')
# top edge of the landscape below, measured from a render without stars: clouds, tower tips, clouds
SKY = [(0,1089), (15,1089), (16,1070), (39,1070), (40,1051), (92,1051), (93,1050), (198,1050), (199,1055), (342,1055), (343,1072), (479,1072), (480,1053), (522,1053), (523,1037), (629,1037),
       (630,1020), (772,1020), (773,1024), (868,1024), (869,1005), (892,1005), (893,990), (1032,990), (1033,1009), (1053,1009), (1054,1028), (1148,1028), (1149,1000), (1204,1000), (1205,974),
       (1207,949), (1209,936), (1233,936), (1234,961), (1236,987), (1248,987), (1249,1016), (1283,1016), (1284,1010), (1402,1010), (1403,1011), (1522,1011), (1523,992), (1619,992), (1620,985),
       (1630,985), (1631,970), (1632,946), (1655,946), (1656,970), (1700,970)]
edge = [(0, 0, 1700, 14), (0, 0, 14, 1300), (1686, 0, 14, 1300)]          # no star cut by the edge of the page
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=['#120740','#37148f','#4a1c9c'], avoid=edge)

# ================================================================== colours
GRAPE, INKY = '#3a1c78', '#2c0f52'
BRICK, BRICK_L, BRICK_D = '#ee6a4c', '#ff9a6b', '#b23a55'
CREAM = '#ffeccb'
TRACK, TURF, TURF_L = '#ff4d79', '#17936f', '#1fa67b'
YEL = '#ffd93b'

# ================================================================== small drawing helpers
def num(v):
    q = f'{v:.1f}'.rstrip('0').rstrip('.'); q = '0' if q in ('-0', '') else q
    return q.replace('0.', '.', 1) if q.startswith('0.') else q.replace('-0.', '-.', 1) if q.startswith('-0.') else q
def rel(P, close=True, nd=1):
    """polygon through P as a short relative path"""
    r = lambda v: round(v, nd); x, y = r(P[0][0]), r(P[0][1]); o = f'M{num(x)} {num(y)}l'; first = True
    for a, b in P[1:]:
        a, b = r(a), r(b); dx, dy = num(a - x), num(b - y); o += ('' if first or dx[0] == '-' else ' ') + dx + ('' if dy[0] == '-' else ' ') + dy; x, y = a, b; first = False
    return o + ('z' if close else '')
def sm(P, close=True, k=.1667):
    """smooth curve through the points P"""
    n = len(P); d = f'M{num(P[0][0])} {num(P[0][1])}'
    g = (lambda j: P[j % n]) if close else (lambda j: P[max(0, min(n - 1, j))])
    for i in range(n if close else n - 1):
        (ax, ay), (bx, by), (cx, cy), (ex, ey) = g(i - 1), g(i), g(i + 1), g(i + 2)
        d += 'C' + ' '.join(num(v) for v in (bx + (cx - ax) * k, by + (cy - ay) * k, cx - (ex - bx) * k, cy - (ey - by) * k, cx, cy))
    return d + ('Z' if close else '')
def ball(x, y, r): return f'M{num(x-r)} {num(y)}a{num(r)} {num(r)} 0 1 0 {num(2*r)} 0a{num(r)} {num(r)} 0 1 0 {num(-2*r)} 0z'
def box(x, y, w, h): return f'M{num(x)} {num(y)}h{num(w)}v{num(h)}h{num(-w)}z'
def clip_poly(S, C):
    """part of polygon S inside the convex polygon C"""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(C, C[1:] + C[:1])); sg = 1 if area > 0 else -1; out = S
    for (ax, ay), (bx, by) in zip(C, C[1:] + C[:1]):
        side = lambda p: sg * ((bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)); inp, out = out, []
        for p, q in zip(inp, inp[1:] + inp[:1]):
            a, b = side(p), side(q)
            if a >= 0: out.append(p)
            if (a >= 0) != (b >= 0): t = a / (a - b); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        if not out: return []
    return out
# ================================================================== the camera: one small world for track, stands and arcade
# X runs east (right), Z north (away), Y up. The page is a window on it, so every lane and arch shares one perspective.
F, H, Y0, X0, YAW = 1000, 22, 1380, 890, math.radians(-5)
RI, WT, LS = 16, 12, 16                      # inner radius of the bend, width of the track, half length of the straight
DC = 28 + WT + RI                            # camera distance to the middle of the field
def pr(X, Y, Z):
    dz = Z + DC; x = X * math.cos(YAW) - dz * math.sin(YAW); z = max(6, X * math.sin(YAW) + dz * math.cos(YAW))
    return X0 + F * x / z, Y0 - F * (Y - H) / z
def scale_at(X, Z): return F / max(6, X * math.sin(YAW) + (Z + DC) * math.cos(YAW))
def oval(r, n=36):
    """closed curve at distance r around the middle line of the field"""
    st = [-LS + 2 * LS * i / 8 for i in range(9)]; an = [math.radians(-90 + 180 * i / n) for i in range(1, n)]
    return [(X, -r) for X in st] + [(LS + r * math.cos(a), r * math.sin(a)) for a in an] + [(-X, r) for X in st] + [(-LS - r * math.cos(a), -r * math.sin(a)) for a in an]
def on_oval(r, col, **k): s.path(sm([pr(X, 0, Z) for X, Z in oval(r, 24)]), col, **k)

# ================================================================== Franklin Field: lower deck, open brick arches, upper deck
RB = RI + WT + 2.6                           # foot of the front wall
A0 = 15                                      # the north side starts here (the U is open towards the campus)
def ring(v, off, Y):
    """point of the horseshoe: v = distance along it (measured on the arcade wall), off = distance outwards from the front wall"""
    rw = RB + 8; r = RB + off
    if v <= A0 + LS: return pr(-A0 + v, Y, r)
    a = math.radians(90) - (v - A0 - LS) / rw
    return pr(LS + r * math.cos(a), Y, r * math.sin(a))
def ring_k(v, off):
    rw = RB + 8; r = RB + off
    if v <= A0 + LS: return scale_at(-A0 + v, r)
    a = math.radians(90) - (v - A0 - LS) / rw; return scale_at(LS + r * math.cos(a), r * math.sin(a))
VEND = 82
VS = [i * 2 for i in range(int(VEND / 2) + 1)]
def band(o0, Y0_, o1, Y1_, col, v0=0, v1=VEND, **k):
    P = [v0] + [v for v in VS if v0 < v < v1] + [v1]
    s.path(rel([ring(v, o0, Y0_) for v in P] + [ring(v, o1, Y1_) for v in P[::-1]]), col, **k)
def light(v):
    """how much evening light the wall gets: the west-facing bend is brightest"""
    if v <= A0 + LS: return .25
    a = math.radians(90) - (v - A0 - LS) / (RB + 8); return max(0, min(1, .25 + .9 * math.sin(math.radians(90) - a)))
def crowd(o0, y0, o1, y1, rows, seed, v0=1, v1=VEND, gap=1.12, aisles=()):
    """rows of small cheering people, far rows first; one path per colour and row keeps the file small"""
    r = random.Random(seed); skins = ['#8d5a3b', '#f1c19b', '#c68642', '#6b4530', '#e0a47c']
    shirts = ['#ff5fa8', '#ffd93b', '#22c7d6', '#ff8a5a', '#fff4fa', '#5fe08a', '#b08cff', '#e23b5a']
    for j in range(rows - 1, -1, -1):
        t = (j + .5) / rows; o = o0 + (o1 - o0) * t; Y = y0 + (y1 - y0) * t; D = {}; v = v0 + (j % 2) * gap / 2
        while v < v1:
            if not any(abs(v - q) < .75 for q in aisles):
                w = v + r.uniform(-.16, .16); x, y = ring(w, o, Y); k = ring_k(w, o)
                if x < 1712:
                    hd, sh = r.choice(skins), mix(r.choice(shirts), GRAPE, .06 + .12 * (j / rows)); up = r.random() < .22
                    D.setdefault(sh, []).append(f'M{num(x-.5*k)} {num(y+.25*k)}v{num(-.55*k)}q{num(.5*k)} {num(-.75*k)} {num(k)} 0v{num(.55*k)}z' + (f'M{num(x-.5*k)} {num(y-.3*k)}l{num(-.2*k)} {num(-1.05*k)}h{num(.3*k)}l{num(.25*k)} {num(.8*k)}zM{num(x+.5*k)} {num(y-.3*k)}l{num(.2*k)} {num(-1.05*k)}h{num(-.3*k)}l{num(-.25*k)} {num(.8*k)}z' if up else ''))
                    D.setdefault(hd, []).append(ball(x, y - 1.05 * k, .40 * k))
            v += gap
        for c, L in sorted(D.items(), key=lambda q: q[0] in skins): s.path(''.join(L), c)

BAY = 6.2; NB = int(VEND / BAY)
Y1, Y2, YS, YT, Y3, Y4, Y5 = 1.5, 5.4, 10.6, 14.6, 15.4, 18.6, 21.4      # front wall, top of lower deck, springing, wall top, upper deck front, top, parapet
def arcade():
    """the arched brick wall between the two decks; evening light falls through it"""
    band(8, Y2, 8, YT, '#8c2f5a')
    for i in range(NB):
        v0, v1 = i * BAY, (i + 1) * BAY; m = (v0 + v1) / 2; q = light(m)
        s.path(rel([ring(v0, 8, Y2), ring(v1, 8, Y2), ring(v1, 8, YT), ring(v0, 8, YT)]), mix('#a83a55', '#e8604c', q))
    ho = 2.25                                # half opening
    glow = s.grad('#ff7aa8', '#ffb36b', '#ffe27a')
    for i in range(NB):
        m = (i + .5) * BAY; q = light(m)
        def arch(off, grow=0):
            h_ = ho + grow; P = [(m - h_, Y2)] + [(m + h_ * math.cos(math.radians(a)), YS + h_ * 1.12 * math.sin(math.radians(a))) for a in range(180, -1, -15)] + [(m + h_, Y2)]
            return [ring(v, off, Y) for v, Y in P]
        s.path(rel(arch(8, .42)), mix('#ffc79a', '#fff0d0', q))                       # pale stone around the arch
        inner = arch(8); s.path(rel(inner), mix('#6d1f55', '#8f2c5a', q))
        L = clip_poly(arch(9.8), inner)
        if L: s.path(rel(L), glow)
    for i in range(NB + 1):                  # flat brick piers with a stone cap
        v = i * BAY
        if v > VEND: break
        q = light(v); a, b = max(0, v - .42), v + .42
        s.path(rel([ring(a, 7.8, Y2), ring(b, 7.8, Y2), ring(b, 7.8, YT), ring(a, 7.8, YT)]), mix('#c94a50', '#ff8560', q))
        s.path(rel([ring(max(0, v - .6), 7.8, YS - .1), ring(v + .6, 7.8, YS - .1), ring(v + .6, 7.8, YS + .5), ring(max(0, v - .6), 7.8, YS + .5)]), mix('#ffc79a', '#fff0d0', q))
def stadium():
    ais = [i * BAY for i in range(1, NB + 1, 2)]
    band(8, YT, 14.6, Y4 + .1, GRAPE); band(13.6, Y4, 13.6, Y5, BRICK)             # upper deck and the wall behind it
    for i in range(int(VEND / 1.55)):       # brick parapet with small merlons
        v = i * 1.55; s.path(rel([ring(v, 13.6, Y5 - .1), ring(v + .95, 13.6, Y5 - .1), ring(v + .95, 13.6, Y5 + .75), ring(v, 13.6, Y5 + .75)]), mix(BRICK, BRICK_L, light(v)))
    band(13.6, Y5 - .35, 13.6, Y5 + .05, CREAM)
    crowd(8.6, Y3 - .4, 13.2, Y4 - .2, 4, 'up', aisles=[a + 3 for a in ais])
    band(7.4, YT - .5, 7.4, Y3, BRICK); band(7.4, Y3 - .28, 7.4, Y3 + .12, CREAM); band(7.4, YT - .5, 8, YT - 1.3, '#5a1c5a')
    arcade()
    band(0, Y1, 8, Y2, GRAPE)
    for j in range(1, 6): t = j / 6; band(8 * t - .12, Y1 + (Y2 - Y1) * t, 8 * t + .12, Y1 + (Y2 - Y1) * t + .1, '#5a35a8')
    for v in ais: s.path(rel([ring(v - .45, .2, Y1), ring(v + .45, .2, Y1), ring(v + .45, 8, Y2), ring(v - .45, 8, Y2)]), '#c9b2f5')
    crowd(.7, Y1 - .1, 7.4, Y2 - .4, 6, 'low', aisles=ais)
    band(0, 0, 0, Y1, BRICK_D); s.path(''.join(rel([ring(v, 0, 0), ring(v + .5, 0, 0), ring(v + .5, 0, Y1 - .3), ring(v, 0, Y1 - .3)]) for v in [i * BAY / 2 + .4 for i in range(2 * NB)]), '#d4525c'); band(0, Y1 - .3, 0, Y1 + .1, CREAM)

    # the stand ends in a stepped wall and a square brick pier
    s.path(rel([ring(0, 0, 0), ring(0, 0, Y1 + .8), ring(0, 8, Y2 + .9), ring(0, 8, 0), ring(-1.1, 8, 0), ring(-1.1, 8, Y2 + .9), ring(-1.1, 0, Y1 + .8), ring(-1.1, 0, 0)]), BRICK); s.path(rel([ring(.1, 0, Y1 + .5), ring(.1, 8, Y2 + .6), ring(-1.3, 8, Y2 + 1.1), ring(-1.3, 0, Y1 + 1)]), CREAM)
    PT = Y5 + 3.2; q = lambda a, b, y0, y1, c: s.path(rel([ring(a, 7.6, y0), ring(b, 7.6, y0), ring(b, 7.6, y1), ring(a, 7.6, y1)]), c)
    q(-4.4, .5, Y2 - 1.4, PT, BRICK); q(-.9, .5, Y2 - 1.4, PT, '#c94a50'); q(-4.8, .9, PT - 1.1, PT - .3, CREAM); q(-4.8, .9, YT - .6, YT, CREAM); q(-4.8, .9, Y3 - 9.2, Y3 - 8.7, CREAM)
    for a in (-4.4, -2.6, -.8): q(a, a + 1.2, PT - .3, PT + .9, BRICK_L)
    P = [(-3.2, YT + 1.4)] + [(-2 + 1.2 * math.cos(math.radians(b)), YT + 4.6 + 1.3 * math.sin(math.radians(b))) for b in range(180, -1, -20)] + [(-.8, YT + 1.4)]; s.path(rel([ring(a, 7.6, b) for a, b in P]), '#ffd56b')
    P = [(-3.1, Y2 + 2)] + [(-2 + 1.1 * math.cos(math.radians(b)), Y2 + 5.6 + 1.2 * math.sin(math.radians(b))) for b in range(180, -1, -20)] + [(-.9, Y2 + 2)]; s.path(rel([ring(a, 7.6, b) for a, b in P]), '#8f2c5a')

def field():
    on_oval(RI + WT + 2.7, '#0f6e63'); on_oval(RI + WT + .35, CREAM); on_oval(RI + WT, TRACK)
    n = 4
    for k in range(1, n):
        r = RI + WT * k / n; P = oval(r, 24)
        a = []; b = []
        for X, Z in P:                       # a painted line: thicker close to us
            d = .055 + .0022 * (Z + DC); cx = max(-LS, min(LS, X)); L = math.hypot(X - cx, Z) or 1; ux, uz = (X - cx) / L, Z / L
            a.append(pr(X + ux * d, 0, Z + uz * d)); b.append(pr(X - ux * d, 0, Z - uz * d))
        s.path(sm(a) + sm(b), '#ffffff', None); s.out[-1] = s.out[-1].replace('<path ', '<path fill-rule="evenodd" ')
    on_oval(RI + .4, CREAM); on_oval(RI, TURF)
    zz = lambda X, r=RI - .3: math.sqrt(max(0, r * r - max(0, abs(X) - LS) ** 2))
    for i in range(-8, 8):                   # mown stripes
        if i % 2: continue
        xs = [i * 4 + 4 * q / 6 for q in range(7)]; xs = [x for x in xs if abs(x) <= LS + RI - .35]
        if len(xs) > 1: s.path(rel([pr(x, 0, zz(x)) for x in xs] + [pr(x, 0, -zz(x)) for x in xs[::-1]]), TURF_L)

# ================================================================== windows, collected and drawn in one go
class Windows:
    """gathers window shapes, then draws frame, glass and bars as a few paths"""
    def __init__(self, frame=CREAM, lit='#ffe27a', dim='#43227e', bar='#fff6dc', rnd=None):
        self.c = (frame, lit, dim, bar); self.f = self.l = self.d = self.b = ''; self.r = rnd or random.Random(4)
    @staticmethod
    def lancet(x, y, w, h):
        """pointed arch standing on y"""
        a = y - h + w * .866; return f'M{num(x-w/2)} {num(y)}V{num(a)}A{num(w)} {num(w)} 0 0 1 {num(x)} {num(y-h)}A{num(w)} {num(w)} 0 0 1 {num(x+w/2)} {num(a)}V{num(y)}z'
    @staticmethod
    def round(x, y, w, h):
        return f'M{num(x-w/2)} {num(y)}v{num(w/2-h)}a{num(w/2)} {num(w/2)} 0 0 1 {num(w)} 0v{num(h-w/2)}z'
    @staticmethod
    def flat(x, y, w, h): return box(x - w / 2, y - h, w, h)
    def add(self, x, y, w, h, kind='lancet', lit=None, rim=3.5, sill=True, bars=True):
        q = getattr(self, kind); lit = self.r.random() < .74 if lit is None else lit
        self.f += q(x, y + (rim if not sill else 0), w + 2 * rim, h + rim * (1.5 if kind == 'lancet' else 1) + (0 if sill else rim))
        if sill: self.f += box(x - w / 2 - rim * 1.6, y - .5, w + rim * 3.2, rim * 1.3)
        if lit: self.l += q(x, y, w, h)
        else: self.d += q(x, y, w, h)
        if bars: self.b += f'M{num(x)} {num(y)}V{num(y-h+(w*.3 if kind!="flat" else 0))}M{num(x-w/2)} {num(y-h*.45)}h{num(w)}'
    def draw(self, sw=1.8):
        frame, lit, dim, bar = self.c
        if self.f: s.path(self.f, frame)
        if self.l: s.path(self.l, lit)
        if self.d: s.path(self.d, dim)
        if self.b: s.path(self.b, stroke=bar, sw=sw, cap='butt', opacity=.75)
        self.f = self.l = self.d = self.b = ''

# ================================================================== College Hall, 1872: green stone, steep slate roofs, gables and pinnacles
def college_hall(x, y, k):
    G, GL, GD, GX = '#7fdcae', '#a9f0c8', '#45b394', '#2b8a7c'            # serpentine stone: base, light, shade, deep shade
    T, TD = '#ffe9cb', '#dba6b0'                                          # sandstone trim
    S_, SL, SD = '#7d58d8', '#a588f2', '#5535ad'                          # slate
    r = random.Random(7)
    def wall(x0, x1, h, sh=14, col=G):
        s.rect(x0, -h, x1 - x0, h, col); s.rect(x1 - sh, -h, sh, h, GD)
        a = b = ''
        for _ in range(int((x1 - x0) * h / 900)):                         # odd blocks in the stone
            w = r.choice((9, 12, 15)); q = box(r.uniform(x0 + 3, x1 - sh - w - 2), -6 - 7 * r.randint(1, int(h / 7) - 3), w, 5)
            if r.random() < .5: a += q
            else: b += q
        s.path(a, GL); s.path(b, mix(G, GD, .55))
    def cornice(x0, x1, h, t=9):
        s.rect(x0 - 5, -h, x1 - x0 + 10, t, T); s.rect(x0 - 5, -h + t, x1 - x0 + 10, 4, GX); s.rect(x1 - 9, -h, 14, t, TD)
    def mansard(x0, x1, h0, h1, inset, crest=True):
        s.poly([(x0, -h0), (x0 + inset, -h1), (x1 - inset, -h1), (x1, -h0)], S_); s.poly([(x1, -h0), (x1 - inset, -h1), (x1 - inset - 13, -h1), (x1 - 13, -h0)], SD)
        n = int((h1 - h0) / 13)
        for j in range(1, n):
            t = j / n; s.rect(x0 + inset * t + 3, -h0 - (h1 - h0) * t, x1 - x0 - 2 * inset * t - 18, 2.4, SL if j in (2, 3, n - 2) else SD, opacity=.8)
        s.rect(x0 + inset - 3, -h1 - 4, x1 - x0 - 2 * inset + 6, 6, T)
        if crest: s.path(''.join(f'M{num(v)} {num(-h1-3)}q5 -5 5 -13q0 8 5 13z' for v in [x0 + inset + 3 + i * 10 for i in range(int((x1 - x0 - 2 * inset - 4) / 10))]), SD)
    def gable(cx, w, h0, h1, col=G):
        """steep stone gable with a finial"""
        s.poly([(cx - w / 2, -h0), (cx, -h1), (cx + w / 2, -h0)], col); s.poly([(cx + w * .16, -h0), (cx, -h1), (cx + w / 2, -h0)], GD)
        q = max(3.4, min(7, w * .085)); e = q * .9; m = (h1 - h0) / (w / 2)                     # coping: a sloping band on each side, cut level at the foot
        s.poly([(cx - w / 2 - e, -h0), (cx, -h1 - e * m), (cx, -h1 + q * .5), (cx - w / 2 + q * .55, -h0)], T); s.poly([(cx + w / 2 + e, -h0), (cx, -h1 - e * m), (cx, -h1 + q * .5), (cx + w / 2 - q * .55, -h0)], TD)
        s.path(f'M{num(cx)} {num(-h1-e*m+2)}v{num(-q*1.5)}', stroke=T, sw=q * .7); s.circle(cx, -h1 - e * m - q * 1.6, q * .72, T)
    def turret(cx, w, h0, h1, cap):
        """slim eight-sided chimney or pinnacle with a stone cap"""
        s.rect(cx - w / 2, -h1, w, h1 - h0, G); s.rect(cx + w * .08, -h1, w * .42, h1 - h0, GD); s.rect(cx - w / 2 - 2.5, -h1 - 1, w + 5, 5.5, T); s.rect(cx - w / 2 - 2.5, -(h0 + (h1 - h0) * .52), w + 5, 4, T)
        s.poly([(cx - w / 2 - 1, -h1 - 1), (cx, -h1 - cap), (cx + w / 2 + 1, -h1 - 1)], T); s.poly([(cx, -h1 - cap), (cx + w / 2 + 1, -h1 - 1), (cx + w * .1, -h1 - 1)], TD)
    W = Windows(T, rnd=random.Random(11))
    with s.at(x, y, k):
        for sd in (-1, 1):                                                 # the two long wings
            a, b = sorted((sd * 112, sd * 216)); mansard(a, b, 186, 236, 6, crest=False); s.rect(sd * 196 - 8, -272, 16, 44, G); s.rect(sd * 196 + 1, -272, 7, 44, GD); s.rect(sd * 196 - 11, -276, 22, 7, T)
            wall(a, b, 180, sh=0); cornice(a, b, 188)
            if sd > 0: s.rect(112, -180, 13, 180, GX)
            else: s.rect(-216, -180, 13, 180, GX)
            for i in range(3):
                cx = sd * (134 + i * 30)
                W.add(cx, -128, 13, 38); W.add(cx, -72, 14, 40); W.add(cx, -26, 14, 26, 'flat')
            W.draw(1.5)
            for i in (0, 2): cx = sd * (134 + i * 30); s.rect(cx - 9, -212, 18, 26, T); gable(cx, 24, 206, 230)
            cx = sd * 164; s.rect(cx - 13, -216, 26, 32, G); gable(cx, 36, 212, 252)
            for i in (0, 2): W.add(sd * (134 + i * 30), -188, 8, 20, rim=2, bars=False)
            W.add(cx, -188, 12, 36, rim=2.5); W.draw(1.5); s.path(f'M{a} -99H{b}M{a} -48H{b}', stroke=T, sw=3.5, cap='butt')
        for sd in (-1, 1):                                                 # end pavilions with a bay and a steep gable
            c = sd * 262; a, b = c - 50, c + 50
            wall(a, b, 200, sh=14)
            s.poly([(c - 30, 0), (c - 30, -206), (c - 17, -206), (c - 17, 0)], GL); s.rect(c - 17, -206, 34, 206, G); s.rect(c + 17, -206, 13, 206, GD)
            cornice(a, b, 208); s.path(f'M{a} -101H{b}M{a} -48H{b}', stroke=T, sw=3.5, cap='butt')
            turret(a + 8, 15, 200, 292, 36); turret(b - 8, 15, 200, 292, 36)
            gable(c, 72, 208, 318); W.add(c, -216, 22, 56, lit=True); W.draw()
            for yy, hh, kd in ((-120, 58, 'lancet'), (-58, 34, 'flat'), (-14, 26, 'flat')):
                W.add(c, yy, 20, hh, kd); W.add(c - 24, yy, 6, hh - 4, kd, rim=2, bars=False); W.add(c + 23.5, yy, 6, hh - 4, kd, rim=2, bars=False)
                W.add(c - 40, yy, 9, hh - 6, kd, rim=2.5, bars=False)
            W.draw(1.6)
        # centre pavilion
        mansard(-124, 124, 252, 346, 24); wall(-118, 118, 246, sh=17); cornice(-118, 118, 256, 11)
        for sd in (-1, 1): s.rect(sd * 86 - 12, -300, 24, 46, G); s.rect(sd * 86 + 5, -300, 7, 46, GD); gable(sd * 86, 34, 296, 336); W.add(sd * 86, -258, 13, 44, lit=True, rim=3)
        W.draw(1.6)
        turret(-112, 19, 246, 334, 46); turret(112, 19, 246, 334, 46)
        s.rect(-39, -306, 78, 54, G); s.rect(20, -306, 19, 54, GD); gable(0, 88, 302, 398)
        turret(-49, 12, 240, 352, 72); turret(49, 12, 240, 352, 72)
        for i in (-1, 0, 1): W.add(i * 18, -258, 13, 52 if i == 0 else 42, lit=True, rim=2.6)
        W.draw(1.6); s.circle(0, -338, 13.5, T); s.circle(0, -338, 9.5, '#ffe27a'); s.path('M0 -348v20M-10 -338h20', stroke=T, sw=2.4)
        s.path('M-118 -112H118', stroke=T, sw=5, cap='butt'); s.path('M101 -112h17', stroke=TD, sw=5, cap='butt')
        for sd in (-1, 1):
            for q in (62, 91): W.add(sd * q, -128, 17, 84, lit=(sd + q) != 92); W.add(sd * q, -40, 17, 52, 'round')
        # the great window
        s.path(W.lancet(0, -116, 74, 128), T); s.path(W.lancet(0, -119, 62, 114), '#ffcf5a'); s.path(W.lancet(0, -119, 62, 114), stroke='#e79b6a', sw=0)
        s.path('M-10.5 -119V-190M10.5 -119V-190M-31 -160H31M-31 -136H31', stroke=T, sw=3.4, cap='butt'); s.path(W.lancet(-20.5, -160, 18, 34) + W.lancet(0, -160, 18, 34) + W.lancet(20.5, -160, 18, 34), stroke=T, sw=3); s.circle(0, -205, 10, '#ff9f6b'); s.circle(0, -205, 10, 'none', T, 3)
        W.draw(1.8)
        s.path('M-312 0v-13h258v13zM54 0v-13h258v13z', GX)
        # gabled porch, pinnacles and steps
        s.rect(-41, -88, 82, 88, G); s.rect(22, -88, 19, 88, GD); gable(0, 86, 86, 160)
        s.path(W.lancet(0, 0, 50, 98), T); s.path(W.lancet(0, 0, 40, 88), '#5a1c5a'); s.path(W.lancet(0, 0, 26, 64), '#ffb347'); s.path('M0 0V-62', stroke='#8f3a4a', sw=3); s.circle(0, -114, 8.5, T); s.circle(0, -114, 5.2, '#5a1c5a')
        turret(-45, 11, 0, 104, 34); turret(45, 11, 0, 104, 34)
        for j in range(4): s.rect(-34 - j * 9, -12 + j * 5, 68 + j * 18, 6, T if j % 2 == 0 else '#f3c8b4')


# ================================================================== the library, 1891: red brick and terracotta, half cathedral, half train station
def library(x, y, k, low=True):
    """low=False leaves out the ground floor and the porch (hidden here behind the stadium)"""
    B, BL, BD, BX = '#e23a5e', '#ff6f7f', '#b02552', '#7c1b4e'
    T, TD, TL, TLD = '#ffd9ae', '#e59a94', '#ff9149', '#d9573f'          # terracotta trim, roof tiles
    W = Windows(T, dim='#4a1c66', rnd=random.Random(21))
    def bricks(x0, x1, y0, y1, n, c):
        r = random.Random(int(x0 * 7 + y1)); s.path(''.join(box(r.uniform(x0, x1 - 12), -(y0 + 6 * r.randint(0, int((y1 - y0) / 6) - 1)) - 5, r.choice((8, 11, 14)), 3.6) for _ in range(n)), c)
    def crest(xs, yy, w, c, d):
        """the leafy terracotta combs along the roof edge"""
        s.path(''.join(f'M{num(a-w*.36)} {num(-yy)}L{num(a-w*.14)} {num(-yy-w*.6)}H{num(a+w*.14)}L{num(a+w*.36)} {num(-yy)}z' for a in xs), d)
        s.path(''.join(ball(a - w * .36, -yy - w * .58, w * .33) + ball(a + w * .36, -yy - w * .58, w * .33) + ball(a, -yy - w * 1.02, w * .38) for a in xs), c)
    def tiles(P, c, d, rows, cols):
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = P; s.poly(P, c); L = ''
        for i in range(1, cols):
            q = i / cols; L += f'M{num(ax+(bx-ax)*q)} {num(ay+(by-ay)*q)}L{num(dx+(cx-dx)*q)} {num(dy+(cy-dy)*q)}'
        s.path(L, stroke=d, sw=2.2, opacity=.8)
        for j in range(1, rows):
            q = j / rows; s.path(f'M{num(ax+(dx-ax)*q)} {num(ay+(dy-ay)*q)}L{num(bx+(cx-bx)*q)} {num(by+(cy-by)*q)}', stroke=d, sw=1.6, opacity=.6)
    with s.at(x, y, k):
        # hall roof with twin dormers, right of the tower
        s.rect(80, -196, 176, 196, B); s.rect(236, -196, 20, 196, BD); bricks(84, 232, 20, 190, 26, BD); bricks(84, 232, 20, 190, 14, BL)
        tiles([(92, -300), (208, -300), (264, -196), (80, -196)], TL, TLD, 6, 22); s.poly([(208, -300), (264, -196), (246, -196), (200, -300)], TLD); s.rect(90, -306, 120, 8, T); s.path('M206 -306l7 -26l7 26z', T)
        s.rect(76, -200, 192, 8, T); s.rect(76, -192, 192, 4, BX)
        for cx in (142, 194):
            s.rect(cx - 21, -238, 42, 42, B); s.poly([(cx - 25, -236), (cx, -278), (cx + 25, -236)], B); s.poly([(cx, -278), (cx + 25, -236), (cx + 21, -236), (cx + 21, -196), (cx + 11, -196), (cx + 11, -240)], BD)
            s.path(f'M{cx-27} -236L{cx} -281L{cx+27} -236', stroke=T, sw=5); W.add(cx, -200, 19, 42, 'round', lit=True); W.draw(); s.circle(cx, -286, 4, T)
        if low:
            for cx in (112, 146, 180, 214): W.add(cx, -128, 15, 46, 'round')
            for cx in (120, 158, 196): W.add(cx, -40, 24, 58, 'round')
            W.draw(); s.rect(76, -112, 180, 6, T)
        # round reading room, left
        s.path('M-196 0V-176H-60V0Z', B); s.path('M-92 0V-176H-60V0Z', BD); s.path('M-196 0V-176H-176V0Z', BL)
        s.path('M-186 -180V-240H-66V-180Z', B); s.path('M-96 -180V-240H-66V-180Z', BD); s.path('M-190 -238Q-150 -300 -126 -304Q-100 -300 -60 -238Z', TL); s.path('M-126 -304Q-100 -300 -60 -238H-104Q-112 -290 -126 -304Z', TLD)
        s.path('M-172 -238Q-146 -286 -126 -304M-150 -238Q-136 -280 -126 -304M-126 -238V-304', stroke=TLD, sw=2.4); s.path('M-126 -304v-14', stroke=T, sw=5); s.circle(-126, -322, 4.5, T)
        s.rect(-194, -244, 136, 8, T); s.rect(-200, -182, 144, 8, T); s.rect(-200, -174, 144, 4, BX)
        for i, cx in enumerate((-176, -153, -126, -99, -78)): w = (13, 18, 21, 18, 12)[i]; W.add(cx, -192, w * .8, 36, 'round', lit=True, bars=False)
        for i, cx in enumerate((-180, -156, -126, -97, -76)): w = (13, 20, 25, 20, 13)[i]; W.add(cx, -86, w, 72, 'round', lit=i != 3); W.add(cx, -24, w, 38, 'flat', lit=i in (0, 2))
        W.draw(); s.rect(-200, -74, 144, 6, T); s.path('M-196 0v-14h136v14z', BX)
        # the great tower: front, then the side in shade
        s.rect(-54, -392, 34, 50, B); s.rect(-32, -392, 12, 50, BD); s.rect(-58, -394, 42, 7, T); crest([-49, -37, -25], 394, 9, T, TD)
        s.rect(-74, -352, 128, 352, B); s.poly([(54, -352), (92, -344), (92, 0), (54, 0)], BD); bricks(-70, 48, 120, 340, 34, BD); bricks(-70, 48, 120, 340, 20, BL)
        s.path('M-78 0V-112H54L96 -108V0Z', '#a62a56'); s.path('M54 0V-112L96 -108V0Z', BX); s.path(''.join(f'M-78 {-18*j}H54' for j in range(1, 6)) + ''.join(f'M{-60 + 34*i + (17 if j % 2 else 0)} {-18*j}v-18' for j in range(6) for i in range(4) if -60 + 34 * i + (17 if j % 2 else 0) < 50), stroke=BX, sw=2.2, cap='butt')
        s.poly([(-80, -118), (54, -118), (98, -113), (98, -105), (54, -110), (-80, -110)], T); s.poly([(54, -118), (98, -113), (98, -105), (54, -110)], TD)
        # giant arch: striped stones, twin windows and a rose
        cx, cy, r0, r1 = -10, -236, 46, 60
        s.path(f'M{cx-r1} -140V{cy}a{r1} {r1} 0 0 1 {2*r1} 0V-140z', T); D = ''
        for i in range(12):
            if i % 2: continue
            a0, a1 = math.radians(180 - i * 15), math.radians(180 - (i + 1) * 15); D += rel([(cx + r1 * math.cos(a0), cy - r1 * math.sin(a0)), (cx + r1 * math.cos(a1), cy - r1 * math.sin(a1)), (cx + r0 * math.cos(a1), cy - r0 * math.sin(a1)), (cx + r0 * math.cos(a0), cy - r0 * math.sin(a0))])
        for j in range(4): D += box(cx - r1, -236 + 10 + j * 24, r1 - r0, 12) + box(cx + r0, -236 + 10 + j * 24, r1 - r0, 12)
        s.path(D, TL); s.path(f'M{cx-r0} -140V{cy}a{r0} {r0} 0 0 1 {2*r0} 0V-140z', BX)
        for sd in (-1, 1): W.add(cx + sd * 22, -144, 34, 96, 'round', lit=True, rim=3); W.b += f'M{cx+sd*22-17} -212h34M{cx+sd*22-17} -166h34'
        W.draw(2.4); s.circle(cx, -257, 15, T); s.circle(cx, -257, 11.5, '#ff9f4a')
        s.path(''.join(ball(cx + 6.4 * math.cos(math.radians(a)), -257 + 6.4 * math.sin(math.radians(a)), 2.9) for a in range(0, 360, 60)) + ball(cx, -257, 2.4), '#fff1c4')
        s.rect(cx - 3, -232, 6, 92, T); s.rect(cx - r1 - 6, -144, 2 * r1 + 12, 7, T)
        # little arcade, cornice and combs
        s.poly([(-78, -304), (54, -304), (96, -297), (96, -291), (54, -298), (-78, -298)], T)
        for i in range(6): W.add(-60 + i * 20, -307, 11, 17, 'round', lit=i % 3 != 1, rim=2.6, sill=False, bars=False)
        W.draw(); s.path('M62 -299v-19q4 -5 8 1v19zM78 -296v-19q4 -4 8 1v19z', '#ffb84d')
        s.poly([(-82, -342), (54, -342), (100, -334), (100, -325), (54, -332), (-82, -332)], T); s.poly([(54, -342), (100, -334), (100, -325), (54, -332)], TD); s.path(''.join(box(-76 + i * 10, -332, 5, 5) for i in range(13)), TD)
        s.poly([(-78, -354), (54, -354), (96, -346), (96, -333), (54, -341), (-78, -341)], B); s.poly([(54, -354), (96, -346), (96, -333), (54, -341)], BD)
        crest([66, 80, 93], 349, 10, TD, BD); crest([-70 + i * 24 for i in range(6)], 353, 14, T, TD)
        # porch: a wide stone arch under a steep gable
        if low:
          with s.at(52, 0):
            s.rect(-52, -106, 104, 106, '#c4335c'); s.rect(34, -106, 18, 106, BX); s.poly([(-56, -104), (0, -176), (56, -104)], '#c4335c'); s.poly([(0, -176), (56, -104), (30, -104)], BX)
            s.path('M-60 -101L0 -180L60 -101', stroke=T, sw=7.5); s.path('M0 -180L60 -101', stroke=TD, sw=7.5)
            for a, b in ((0, -182), (-58, -104), (58, -104)): s.path(f'M{a} {b}v-13', stroke=T, sw=5); s.circle(a, b - 16, 5.5, T)
            s.path('M-13 -122a11 11 0 0 1 4 -19a11 11 0 0 1 18 0a11 11 0 0 1 4 19z', T); s.circle(0, -131, 5, B)
            s.path('M-40 0V-52a40 40 0 0 1 80 0V0Z', T); s.path('M-30 0V-52a30 30 0 0 1 60 0V0Z', '#4a1c66'); s.path('M-17 0V-40a17 17 0 0 1 34 0V0Z', '#ffb84d'); s.path('M0 0V-56', stroke='#a63a3f', sw=3)
            s.path(''.join(f'M{num(30*math.cos(math.radians(a)))} {num(-52-30*math.sin(math.radians(a)))}L{num(40*math.cos(math.radians(a)))} {num(-52-40*math.sin(math.radians(a)))}' for a in range(15, 180, 25)), stroke=TD, sw=2.4)
            for j in range(4): s.rect(-46 - j * 8, -13 + j * 5, 92 + j * 16, 6, T if j % 2 == 0 else '#f0b79c')


# ================================================================== evening air: cotton-candy clouds behind the city
def bumpy(cx, cy, r, n, seed=0, j=.10):
    """a puff with a scalloped edge"""
    q = random.Random(f'{cx}{cy}{seed}'); a0 = q.uniform(0, 6.28); P = []
    for i in range(n): a = a0 + 2 * math.pi * (i + q.uniform(-.16, .16)) / n; z = r * q.uniform(1 - j, 1); P.append((cx + z * math.cos(a), cy + z * math.sin(a)))
    d = f'M{num(P[0][0])} {num(P[0][1])}'
    for (a, b), (c, e) in zip(P, P[1:] + P[:1]): w = math.hypot(c - a, e - b) * .56; d += f'a{num(w)} {num(w)} 0 0 1 {num(c-a)} {num(e-b)}'
    return d + 'z'
def cloudbank(P, base, rim, y1=1460, dx=9, dy=12):
    """puffs P = (x, y, r) as one soft shape; the rim is lit from the top left"""
    d = ''.join(ball(x, y, r) for x, y, r in P); yb = max(y for x, y, r in P); fl = f'M-20 {num(yb)}V{y1}H1720V{num(yb)}z'; s.path(d, rim); s.path(fl, base)
    cp = s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); s.path(''.join(ball(x + dx, y + dy, r) for x, y, r in P), base); s.raw('</g>')
# ================================================================== Center City towers across the river, west sides pink with the last light
def city(y):
    A, AD, V, VD, LI, LID = '#6fc7f5', '#4a63d6', '#8d6bf0', '#5638b8', '#c6a4ff', '#7e55d2'
    Y = '#ffe27a'
    def panes(x0, x1, y0, y1, nx, step, seed, share=.32, c=Y, w=.5, h=.46):
        r = random.Random(seed); d = ''
        for i in range(nx):
            for j in range(int((y1 - y0) / step)):
                if r.random() < share: u = (x1 - x0) / nx; d += box(x0 + u * (i + .5 - w / 2), y0 + step * (j + .27), u * w, step * h)
        s.path(d, c)
    def slab(x, w, top, c, d, side=.62, lines=None, step=13, seed=1, share=.3, lc=None):
        """a tower: lit west face, shaded face, floor lines and lit windows"""
        m = x - w / 2 + w * side; s.rect(x - w / 2, top, w * side, y - top, c); s.rect(m, top, w * (1 - side), y - top, d)
        s.path(''.join(f'M{num(x-w/2)} {num(yy)}H{num(m)}' for yy in range(int(top + step), int(y), int(step))), stroke=lighten(c, .28), sw=2, cap='butt'); s.path(''.join(f'M{num(m)} {num(yy)}H{num(x+w/2)}' for yy in range(int(top + step), int(y), int(step))), stroke=lighten(d, .16), sw=2, cap='butt')
        panes(x - w / 2 + 2, m - 1, top + 6, y, max(2, int(w * side / 12)), step, seed, share); panes(m + 2, x + w / 2 - 1, top + 6, y, max(1, int(w * (1 - side) / 12)), step, seed + 50, share * .9, '#ffb868')
    # low blocks at the back
    for x, w, top, c, d in ((1012, 60, 1262, V, VD), (1130, 64, 1222, '#7a56dc', '#4a30a4'), (1250, 60, 1190, V, VD), (1350, 50, 1236, '#7a56dc', '#4a30a4'), (1422, 60, 1216, V, VD), (1580, 50, 1196, V, VD), (1694, 60, 1180, '#7a56dc', '#4a30a4')): slab(x, w, top, c, d, seed=x, share=.24)
    # three-step granite tower
    for w, top in ((84, 1176), (68, 1148), (48, 1124)): slab(1078, w, top, '#ff93b4', '#c04f98', .6, seed=w, share=.22)
    s.poly([(1054, 1124), (1078, 1100), (1102, 1124)], '#ffb3c8'); s.poly([(1078, 1100), (1102, 1124), (1082, 1124)], '#c04f98')
    # the tallest: slim glass shaft, bright lantern, blade mast
    slab(1196, 84, 1046, A, AD, .58, step=14, seed=5, share=.18); s.rect(1204, 1000, 34, 50, AD); s.rect(1160, 1010, 50, 40, '#fff1c0'); s.rect(1160, 1010, 50, 6, '#ffffff'); s.path('M1172 1016v34M1185 1016v34M1198 1016v34', stroke='#ffc65a', sw=3); s.rect(1204, 1000, 34, 7, '#a9e4ff')
    s.poly([(1216, 1000), (1221, 936), (1226, 1000)], '#e6f6ff'); s.poly([(1221, 936), (1226, 1000), (1221.5, 1000)], '#8fa6ea')
    # glass obelisk with a notched crown
    slab(1302, 94, 1080, '#9db8ff', '#5a5fd8', .64, step=15, seed=9, share=.16); s.poly([(1262, 1080), (1262, 1056), (1318, 1044), (1318, 1080)], '#c3d4ff'); s.poly([(1318, 1044), (1342, 1056), (1342, 1080), (1318, 1080)], '#6f74e6'); s.rect(1276, 1060, 32, 14, '#fff1c0')
    # City Hall: stone tower with a clock, columns and a dome (its bronze figure left out)
    T, TD = '#ffe6cd', '#d79fc0'
    s.rect(1364, 1214, 66, y - 1214, T); s.rect(1406, 1214, 24, y - 1214, TD); s.rect(1358, 1206, 78, 10, '#fff4e4'); s.rect(1368, 1150, 58, 58, T); s.rect(1406, 1150, 20, 58, TD); s.poly([(1374, 1152), (1397, 1128), (1420, 1152)], T); s.rect(1362, 1146, 70, 7, '#fff4e4')
    s.circle(1392, 1178, 20, '#ffffff'); s.circle(1392, 1178, 16, '#ffd95e'); s.path('M1392 1178V1167M1392 1178l8 5', stroke=INKY, sw=3.4)
    s.path('M1374 1230v34M1386 1230v34M1398 1230v34M1374 1284v34M1386 1284v34M1398 1284v34', stroke='#e5a24f', sw=6, cap='butt'); s.path('M1370 1146C1370 1112 1424 1112 1424 1146Z', '#8fdcc9'); s.path('M1402 1121C1420 1126 1424 1136 1424 1146H1408Z', '#4fae b0'.replace(' ', '')); s.rect(1389, 1098, 16, 24, T); s.path('M1386 1100q11 -22 22 0z', '#8fdcc9'); s.path('M1397 1090v-14', stroke='#8fdcc9', sw=4.5); s.circle(1397, 1074, 4.4, '#ffd95e')
    # pyramid-topped tower
    slab(1470, 74, 1142, LI, LID, .6, step=14, seed=14, share=.26); s.poly([(1433, 1142), (1470, 1086), (1507, 1142)], '#e6d4ff'); s.poly([(1470, 1086), (1507, 1142), (1476, 1142)], LID); s.path('M1446 1122H1494M1457 1105H1483', stroke=LID, sw=2.6)
    # the twin gabled glass towers, the taller one with a needle
    def liberty(x, w, top, needle, c, d, l):
        slab(x, w, top + 22, c, d, .6, step=14, seed=int(x), share=.2); q = w / 2
        for f_, hh in ((1, 0), (.72, 26), (.46, 50)):
            a = q * f_; t0 = top - hh; s.poly([(x - a, t0 + 26), (x - a, t0), (x, t0 - a * 1.05), (x + a, t0), (x + a, t0 + 26)], c); s.poly([(x, t0 - a * 1.05), (x + a, t0), (x + a, t0 + 26), (x + a * .2, t0 + 26)], d); s.path(f'M{num(x-a)} {num(t0)}L{num(x)} {num(t0-a*1.05)}L{num(x+a)} {num(t0)}', stroke=l, sw=4.5)
            s.path(f'M{num(x-a*.62)} {num(t0+20)}V{num(t0-a*.2)}M{num(x-a*.24)} {num(t0+20)}V{num(t0-a*.6)}M{num(x+a*.5)} {num(t0+20)}V{num(t0-a*.32)}', stroke=l, sw=2.4, opacity=.7)
        s.poly([(x - 3.5, top - 68), (x, top - needle), (x + 3.5, top - 68)], '#ffffff'); s.poly([(x, top - needle), (x + 3.5, top - 68), (x + .5, top - 68)], l)
    liberty(1546, 74, 1160, 104, '#74a0ff', '#4550c8', '#cfe2ff'); liberty(1644, 88, 1098, 152, '#54b4f2', '#3f56cf', '#d6f3ff')

# ================================================================== trees in blossom
def blossom(x, y, h, cols, puffs, seed=1, trunk='#5c2a52', petals=26, lean=0, dots='#ffffff'):
    """puffs: (dx, dy, r) in parts of h, back to front; cols: shade, base, light"""
    sh, ba, li = cols; r = random.Random(seed); td = darken(trunk, .35)
    top = -h * .52
    s.path(f'M{num(x-h*.055)} {num(y)}Q{num(x-h*.02)} {num(y-h*.05)} {num(x-h*.03+lean*.3)} {num(y-h*.3)}L{num(x-h*.16+lean)} {num(y+top)}L{num(x-h*.11+lean)} {num(y+top-h*.02)}L{num(x+lean*.6)} {num(y-h*.36)}L{num(x+h*.02+lean)} {num(y+top-h*.1)}L{num(x+h*.06+lean)} {num(y+top-h*.08)}L{num(x+h*.03+lean*.6)} {num(y-h*.36)}L{num(x+h*.16+lean)} {num(y+top+h*.02)}L{num(x+h*.19+lean)} {num(y+top+h*.05)}L{num(x+h*.04+lean*.3)} {num(y-h*.27)}Q{num(x+h*.03)} {num(y-h*.05)} {num(x+h*.07)} {num(y)}z', trunk)
    s.path(f'M{num(x+h*.012)} {num(y)}Q{num(x+h*.01)} {num(y-h*.1)} {num(x+h*.012+lean*.3)} {num(y-h*.3)}L{num(x+h*.04+lean*.3)} {num(y-h*.27)}Q{num(x+h*.03)} {num(y-h*.05)} {num(x+h*.07)} {num(y)}z', td)
    for dx, dy, q in puffs:
        cx, cy, z = x + lean + dx * h, y - dy * h, q * h; n = max(9, int(z / 5.5) if z < 90 else int(z / 8))
        s.path(bumpy(cx + z * .07, cy + z * .13, z, n, seed), sh); s.path(bumpy(cx, cy, z * .985, n, seed + 1), ba); s.path(bumpy(cx - z * .22, cy - z * .26, z * .58, max(7, int(n * .62)), seed + 2), li)
    d = e = ''
    for _ in range(petals):
        dx, dy, q = r.choice(puffs); a, b = r.uniform(0, 6.28), r.uniform(.1, .82); cx, cy = x + lean + dx * h + q * h * b * math.cos(a), y - dy * h + q * h * b * math.sin(a); z = max(2.2, h * r.uniform(.007, .012))
        if b * math.sin(a) + b * math.cos(a) < .1: d += ball(cx, cy, z)
        else: e += ball(cx, cy, z)
    s.path(d, dots); s.path(e, mix(ba, sh, .55))
PINKS = ('#e0438f', '#ff7db4', '#ffb3d2'); LEMON = ('#f09a2e', '#ffcb45', '#fff08a')
ROUND = [(-.17, .60, .17), (.18, .62, .17), (.0, .76, .20), (-.05, .56, .17), (.12, .50, .13)]
WIDE = [(-.30, .56, .17), (.31, .57, .17), (-.14, .73, .19), (.16, .74, .18), (.0, .84, .15), (-.10, .55, .18), (.14, .54, .17)]


# ================================================================== the relay team
KIT, KIT_D, KIT_L = '#22c7d6', '#0f8fb0', '#d6fbff'                       # headbands and shoes of the team
def limb(P, W, n=8):
    """outline of an arm or leg: a smooth spine P with a width at every point"""
    Q = []
    for i in range(len(P) - 1):
        g = lambda j: P[max(0, min(len(P) - 1, j))]; a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        for q in range(n):
            t = q / n; f = lambda m: .5 * (2 * b[m] + (c[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * c[m] - e[m]) * t * t + (3 * b[m] - a[m] - 3 * c[m] + e[m]) * t ** 3); Q.append((f(0), f(1)))
    Q.append(P[-1]); m = len(Q) - 1; L, Rr = [], []
    for i, (x, y) in enumerate(Q):
        (x0, y0), (x1, y1) = Q[max(0, i - 1)], Q[min(m, i + 1)]; h = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / h, (x1 - x0) / h
        t = i / m * (len(W) - 1); j = min(len(W) - 2, int(t)); w = (W[j] + (W[j + 1] - W[j]) * (t - j)) / 2; L.append((x + nx * w, y + ny * w)); Rr.append((x - nx * w, y - ny * w))
    return L, Rr
def limb_path(P, W): L, Q = limb(P, W); return rel(L + Q[::-1])
def shoe(x, y, k=1, rot=0, c=KIT, d=KIT_D):
    """running shoe pointing right; x,y = ankle"""
    with s.at(x, y, k, rot):
        s.path('M-24 -8C-30 6 -30 20 -27 30H50C56 30 58 22 52 16C42 8 30 4 22 -10Z', c); s.path('M50 30C56 30 58 22 52 16C42 8 34 6 28 -2C28 12 10 20 -27 18V30Z', d); s.path('M-29 27H55a4 4 0 0 1 3 8a14 14 0 0 1 -10 5H-20a10 10 0 0 1 -10 -8z', '#ffffff'); s.path('M8 0l13 -7M14 8l14 -8', stroke='#ffffff', sw=5)
        s.path('M-24 -8Q0 -2 22 -10L20 -18Q0 -10 -23 -17Z', '#ffffff')

def turtle(x, y, k, rot=0):
    """pond turtle, upright, starting to run to the right and looking back with an open hand; x,y = ground"""
    S1, S2, S3, SR, SRD = '#6a49dd', '#9a7bff', '#4629a6', '#ffb53d', '#ff5f4a'      # shell, plates, shade, rim, rim marks
    G, GL, GD, GX, BL, BLD = '#a9e04c', '#d2f57e', '#74b93a', '#4f9234', '#fff0a6', '#f0c765'
    with s.at(x, y, k, rot):
        # far leg, knee up; far arm pumping forward
        s.path(limb_path([(48, -118), (104, -146), (142, -126), (140, -82)], [56, 48, 36, 27]), GD); shoe(142, -74, 1.0, -14, KIT_D, darken(KIT_D, .2))
        s.path(limb_path([(74, -262), (128, -232), (168, -250), (176, -296)], [40, 34, 28, 24]), GD); s.circle(177, -308, 22, GD); s.path('M163 -314q13 -8 26 2M163 -303q13 -7 26 2', stroke=GX, sw=4)
        # tail
        s.path('M-78 -100C-104 -84 -122 -66 -140 -64C-126 -84 -110 -108 -92 -126Z', GD)
        # neck behind the shell edge
        s.path(limb_path([(48, -286), (62, -330), (46, -380)], [62, 54, 54]), G); s.path(limb_path([(66, -290), (80, -330), (66, -376)], [24, 18, 14]), GD); s.path('M36 -300Q48 -334 34 -370M50 -300Q62 -334 48 -370', stroke='#fff08a', sw=5)
        # belly
        s.path(sm([(30, -318), (78, -304), (112, -256), (122, -196), (108, -134), (74, -92), (26, -82)]), BL); s.path(sm([(74, -92), (108, -134), (122, -196), (112, -256), (92, -286), (100, -230), (96, -170), (80, -122), (52, -90)]), BLD)
        s.path('M56 -250Q86 -246 109 -251M58 -196Q90 -192 116 -197M56 -142Q82 -140 101 -141', stroke=BLD, sw=4.5)
        # shell: dome, plates, rim
        dome = [(44, -326), (-8, -346), (-70, -330), (-120, -280), (-140, -212), (-128, -144), (-90, -92), (-32, -70), (30, -76), (46, -140), (58, -204), (56, -270)]
        s.path(sm(dome), S1); cp = s.clip(f'<path d="{sm(dome)}"/>'); s.raw(f'<g clip-path="{cp}">')
        s.path('M-150 -60V-150C-110 -96 -40 -84 60 -120V-60Z', S3)
        for P in ([(-36, -336), (18, -330), (30, -282), (-14, -258), (-58, -286)], [(-78, -318), (-68, -282), (-24, -250), (-40, -206), (-98, -204), (-132, -250)], [(-10, -246), (38, -270), (46, -206), (2, -186), (-28, -206)], [(-134, -192), (-98, -192), (-44, -194), (-26, -150), (-62, -112), (-122, -126)], [(-18, -194), (4, -176), (42, -196), (38, -136), (0, -120), (-14, -148)], [(-52, -102), (-20, -138), (0, -108), (30, -120), (24, -66), (-60, -60)]):
            c = (sum(a for a, b in P) / len(P), sum(b for a, b in P) / len(P)); low = c[1] > -140
            s.path(sm(P, k=.07), mix(S2, S3, .55) if low else S2); s.path(sm([(c[0] + (a - c[0]) * .55 - 4, c[1] + (b - c[1]) * .55 - 5) for a, b in P], k=.1), mix(S2, S3, .3) if low else '#b9a2ff')
        s.raw('</g>')
        s.path('M-122 -268C-104 -310 -66 -334 -22 -338', stroke='#d9ccff', sw=8)
        L, Q = limb([(40, -334), (62, -272), (64, -204), (52, -138), (32, -84)], [24, 28, 30, 28, 24]); s.path(rel(L + Q[::-1]), SR)
        for i in range(4, len(L) - 3, 6): s.poly([L[i], L[i + 3], ((Q[i + 2][0] + L[i + 2][0]) / 2, (Q[i + 2][1] + L[i + 2][1]) / 2)], SRD)
        # near leg pushing off behind, with a round hip
        s.ellipse(12, -98, 40, 34, G); s.path(limb_path([(16, -98), (-22, -66), (-66, -46), (-104, -44)], [66, 54, 37, 28]), G); s.path(limb_path([(50, -92), (12, -56), (-52, -32), (-102, -33)], [1, 27, 16, 8]), GD); s.path('M-26 -92Q-40 -80 -38 -62M0 -108Q-14 -96 -12 -80', stroke='#fff08a', sw=5); shoe(-112, -36, 1.0, 38)
        # head turned back, smiling
        s.path(sm([(54, -374), (86, -404), (94, -452), (76, -496), (34, -518), (-16, -512), (-54, -484), (-72, -444), (-76, -410), (-58, -382), (-20, -366), (22, -362)]), G)
        s.path(sm([(54, -374), (86, -404), (94, -452), (76, -496), (56, -508), (76, -470), (74, -426), (56, -398), (20, -382), (-22, -378), (-54, -382), (-20, -366), (22, -362)]), GD)
        s.path(sm([(26, -424), (50, -437), (80, -431), (76, -413), (48, -410)]), SRD); s.path('M24 -400Q52 -394 80 -403', stroke='#fff08a', sw=5.5)
        s.path('M-68 -406C-50 -398 -24 -396 2 -402C2 -379 -14 -364 -33 -366C-54 -368 -68 -384 -68 -406Z', '#7a1f4a'); s.path('M-48 -374C-42 -387 -20 -387 -12 -375C-24 -364 -37 -364 -48 -374Z', '#ff8fa8')
        s.ellipse(-48, -443, 16, 21, '#ffffff'); s.ellipse(-2, -444, 21, 25, '#ffffff'); s.ellipse(-54, -441, 9, 13, NIGHT); s.ellipse(-10, -442, 11.5, 15.5, NIGHT); s.circle(-57, -447, 3.2, '#ffffff'); s.circle(-14, -449, 4.2, '#ffffff')
        s.ellipse(22, -399, 10, 7, '#ff9fb8', opacity=.85); s.path('M-71 -423h.1M-65 -428h.1', stroke=GX, sw=5)
        # headband round the brow, knotted at the back of the head
        s.path('M92 -478C116 -488 130 -468 156 -475L147 -458C126 -453 112 -468 93 -461Z', KIT_D); s.path('M92 -472C108 -465 114 -444 136 -441L123 -427C104 -434 102 -452 88 -457Z', KIT)
        s.path('M-62 -474C-28 -496 46 -500 92 -468L89 -489C46 -520 -18 -518 -50 -492Z', KIT); s.path('M-56 -483C-20 -507 46 -510 90 -479', stroke='#ffffff', sw=6, cap='butt'); s.path('M64 -482C76 -478 84 -473 92 -468L89 -489C82 -494 74 -499 65 -502Z', KIT_D); s.path('M85 -487l14 3l-1 22l-14 -4z', KIT_L)
def turtle_arm(x, y, k, rot=0, front=False):
    """the arm that reaches back; the baton is drawn between the arm and the fingers (front=True)"""
    G, GL, GD, GX = '#a9e04c', '#d2f57e', '#74b93a', '#4f9234'
    with s.at(x, y, k, rot):
        if not front:
            s.circle(12, -266, 31, G); s.path(limb_path([(12, -268), (-48, -232), (-128, -236), (-206, -258)], [60, 48, 37, 28]), G); s.path(limb_path([(36, -254), (-20, -222), (-128, -222), (-200, -247)], [1, 21, 15, 8]), GD)
            s.path('M-34 -254Q-50 -246 -48 -226M-62 -252Q-76 -244 -74 -226', stroke='#fff08a', sw=5)
            s.path(sm([(-194, -276), (-214, -284), (-236, -276), (-246, -256), (-238, -238), (-214, -232), (-194, -242)]), G)
        else:
            for a, b, c, d in ((-226, -240, -246, -262), (-212, -236, -231, -262), (-198, -236, -214, -260)): s.path(f'M{a} {b}Q{c-6} {b-6} {c} {d}', stroke=GD, sw=17); s.path(f'M{a+1} {b-2}Q{c-5} {b-8} {c+1} {d-1}', stroke=G, sw=13)
            s.path('M-196 -276Q-206 -292 -222 -290', stroke=G, sw=15)

def chip_runner(x, y, z, rot=7):
    """Chip in full sprint with the arm stretched out; returns the page position of the front hand"""
    k = z / 200; hx, hy = 206, -4; TMP = '#010203'; first = len(s.out)
    with s.at(x, y, k, rot):
        s.arm(-94, 20, -178, 52, -170, -18, 200, YEL); s.arm(94, 20, 150, 40, hx, hy, 200, YEL); s.glove(-170, -20, 200)
        s.path('M-98 -86C-128 -116 -146 -78 -184 -108L-178 -86C-146 -58 -128 -92 -98 -74Z', KIT_D); s.path('M-98 -80C-124 -84 -136 -48 -170 -58L-160 -40C-130 -30 -118 -62 -98 -66Z', KIT)
    n = len(s.out); s.chip(x, y, z, pose='run', mood='joy', color=YEL, shoes=TMP, rotate=rot, arms=False, look=(5, 1), shadow=False)
    s.out[n:] = [q for q in s.out[n:] if TMP not in q and darken(TMP, .3) not in q]                    # team shoes instead of the plain ones
    for i in range(first, len(s.out)): s.out[i] = s.out[i].replace(darken(YEL, .25), '#f7941e').replace(darken(YEL, .12), '#ffbe2e')      # orange, not olive, in the shade
    with s.at(x, y, k, rot):
        shoe(-116, 102, .62, 102); shoe(66, 146, .62, 3 - rot)
        s.path('M-85 -90Q0 -101 85 -90L99 -68Q0 -81 -99 -68Z', KIT); s.path('M-92 -80Q0 -92 92 -80', stroke='#ffffff', sw=5, cap='butt'); s.path('M56 -94Q72 -92 85 -90L99 -68Q84 -71 66 -73Z', KIT_D, opacity=.75); s.rect(-106, -90, 14, 26, KIT_L, r=6)
    a = math.radians(rot); return x + k * (hx * math.cos(a) - hy * math.sin(a)), y + k * (hx * math.sin(a) + hy * math.cos(a))
def baton(x1, y1, x2, y2, w=26, c='#ff3f8e', d='#c21f72'):
    a = math.degrees(math.atan2(y2 - y1, x2 - x1)); L = math.hypot(x2 - x1, y2 - y1)
    with s.at(x1, y1, 1, a):
        s.rect(0, -w / 2, L, w, c, r=w * .38); s.path(f'M{num(w*.3)} {num(w*.12)}H{num(L-w*.3)}Q{num(L)} {num(w*.5)} {num(L-w*.38)} {num(w*.5)}H{num(w*.38)}Q0 {num(w*.5)} {num(w*.3)} {num(w*.12)}Z', d); s.rect(L * .16, -w / 2, 9, w, '#ffffff'); s.rect(L * .80, -w / 2, 9, w, '#ffffff'); s.rect(L * .28, -w * .34, L * .4, w * .16, '#ffb3d6', r=2)


# ================================================================== friends from the pond, a squirrel, far runners
def duckling(x, y, k, step=0, twig=False, band='#ff4fa0'):
    """fluffy duckling running to the right; x,y = ground"""
    Yb, Yl, Yd, O, Od = '#ffd52e', '#ffef8a', '#f2a51e', '#ff8a2b', '#d9621a'
    with s.at(x, y, k):
        for (a, b, c, d, col) in (((4, -26, 18, -10, Od), (-8, -26, -26, -14, O)) if step == 0 else ((-6, -26, -16, -4, Od), (8, -26, 26, -16, O))):
            s.path(f'M{a} {b}L{c} {d}', stroke=col, sw=6.5); s.path(f'M{c-3} {d-3}l{20 if c>0 else 6} {3 if c>0 else 16}l-14 5z', col, col, 4)
        s.path('M-34 -52C-52 -60 -56 -74 -66 -78C-68 -62 -62 -44 -44 -34Z', Yb)
        s.path(sm([(-42, -46), (-26, -66), (2, -70), (26, -68), (38, -48), (28, -26), (0, -18), (-28, -24)]), Yb); s.path(sm([(38, -48), (28, -26), (0, -18), (-28, -24), (-42, -44), (-16, -32), (14, -34)]), Yd)
        s.path(sm([(-24, -54), (-6, -58), (10, -46), (0, -34), (-22, -34), (-34, -44)]), Yl)
        if twig: s.path('M57 -113L73 -53', stroke='#4a22b8', sw=11); s.path('M57 -113L73 -53', stroke='#ffffff', sw=6.5); s.path('M60 -101L70 -65', stroke='#7a4ff0', sw=6.5, cap='butt')      # a baton, held in the beak
        s.path('M40 -94C58 -94 70 -88 76 -82C66 -75 52 -72 40 -74Z', O); s.path('M44 -80C58 -79 68 -82 76 -82C66 -74 52 -71 42 -74Z', Od)
        s.circle(26, -84, 26, Yb); s.path('M52 -84a26 26 0 0 1 -44 19a30 30 0 0 0 44 -19Z', Yd); s.path('M22 -110q-2 -12 -12 -14M28 -110q4 -10 0 -18', stroke=Yb, sw=5)
        s.ellipse(34, -89, 5, 6.5, NIGHT); s.circle(32.4, -91.4, 2, '#ffffff'); s.ellipse(26, -76, 5, 3.4, '#ff9f7a')
        s.path('M2 -97Q26 -110 49 -98L51 -90Q26 -102 1 -88Z', band); s.path('M3 -95C-10 -104 -16 -90 -30 -96L-26 -86C-14 -82 -8 -94 2 -88Z', darken(band, .2))

def frog(x, y, k, rot=0):
    """leaping frog, legs trailing; x,y = middle of the body"""
    G, GL, GD, BL = '#b9ec4a', '#e2ff93', '#6fb536', '#fff6b8'
    with s.at(x, y, k, rot):
        s.path(limb_path([(-30, 2), (-70, 14), (-62, -14), (-108, 2)], [30, 24, 15, 10]), GD); s.path('M-104 -4l-30 -6M-104 2l-34 8M-102 6l-22 20', stroke=GD, sw=7)
        s.path(limb_path([(34, 8), (52, 34), (84, 30)], [18, 13, 10]), GD); s.path('M82 30l18 -8M82 30l20 4M80 31l14 13', stroke=GD, sw=6)
        s.path(sm([(-50, -8), (-30, -28), (8, -36), (40, -34), (56, -14), (46, 10), (12, 22), (-30, 16)]), G); s.path(sm([(56, -14), (46, 10), (12, 22), (-30, 16), (-50, -4), (-14, 6), (24, 4)]), BL)
        s.path(sm([(6, -34), (30, -56), (62, -58), (86, -42), (90, -22), (70, -6), (36, -6), (12, -16)]), G); s.path('M30 -14C50 -8 74 -12 90 -26C88 -10 66 0 44 -4Z', BL); s.path('M40 -20C58 -14 74 -16 88 -28', stroke='#4c8a30', sw=4)
        for a, b in ((34, -58), (68, -60)): s.circle(a, b, 13, G); s.circle(a + 1.5, b - 1, 9.5, '#ffffff'); s.circle(a + 4, b - 1, 5.6, NIGHT); s.circle(a + 2.4, b - 3, 1.8, '#ffffff')
        for a, b, c in ((-18, -20, 6), (2, -26, 4.4), (-30, -10, 3.8)): s.circle(a, b, c, GD)
        s.circle(-26, 3, 17.5, G); s.circle(31, 6, 10.5, G); s.path(limb_path([(-28, 4), (-62, 30), (-78, -2), (-122, 26)], [34, 27, 16, 10]), G); s.path('M-118 24l-34 2M-118 26l-32 16M-114 30l-16 24', stroke=G, sw=7); s.path(limb_path([(30, 6), (58, 22), (96, 6)], [20, 14, 11]), G); s.path('M94 6l20 -8M94 6l22 4M92 8l14 12', stroke=G, sw=6)
        s.path('M20 -50Q50 -66 84 -50L88 -43Q52 -58 16 -42Z', '#ff8a2b')

def pretzel(x, y, k, rot=0):
    """soft pretzel with a split, salty crust"""
    C, CL, CD = '#d9823a', '#ffc06a', '#9a4a2c'
    d = 'M-8 34C-30 20 -66 14 -62 -16C-58 -44 -22 -42 -4 -14C10 8 22 26 40 38M8 34C30 20 66 14 62 -16C58 -44 22 -42 4 -14C-10 8 -22 26 -40 38'
    with s.at(x, y, k, rot):
        s.path(d, stroke=CD, sw=25); s.path(d, stroke=C, sw=19); s.path('M-54 -12C-50 -32 -28 -34 -14 -16M54 -12C50 -32 30 -34 16 -18M-20 26C-34 20 -46 12 -52 2', stroke=CL, sw=6)
        s.path(''.join(f'M{a} {b}l5 -2l2 5l-5 2z' for a, b in ((-58, -14), (-44, -32), (-24, -30), (-10, -10), (2, 8), (22, 24), (-26, 24), (-46, 12), (26, -30), (46, -30), (56, -10), (46, 10), (16, 26), (-20, 14), (12, -14))), '#ffffff')

def squirrel(x, y, k, flip=False):
    """grey squirrel sitting up with a soft pretzel in both paws; x,y = ground, facing right"""
    F_, FL, FD, W_, P_ = '#b7a6d9', '#ddd0f5', '#7f6bb0', '#fff6ee', '#ff9fb8'
    with s.at(x, y, k, 0, flip):
        s.path(sm([(-34, -6), (-86, -14), (-124, -58), (-128, -116), (-104, -166), (-58, -184), (-22, -164), (-20, -132), (-46, -124), (-62, -138), (-76, -116), (-70, -72), (-44, -44), (-20, -30)]), FD)
        s.path(sm([(-36, -14), (-84, -24), (-114, -62), (-117, -114), (-96, -156), (-58, -172), (-32, -158), (-34, -144), (-58, -152), (-88, -118), (-80, -68), (-50, -38)]), F_); s.path('M-104 -112C-102 -136 -88 -154 -66 -160M-102 -84C-98 -62 -86 -46 -70 -36', stroke=FL, sw=9)
        s.path(sm([(-46, -40), (-34, -92), (2, -122), (38, -104), (48, -56), (40, -10), (-10, 0), (-42, -6)]), F_); s.path(sm([(10, -104), (38, -96), (46, -56), (38, -14), (12, -10), (4, -50)]), W_)
        s.path(sm([(-44, -20), (-34, -54), (-2, -58), (14, -32), (4, -4), (-30, 0)]), FL); s.path('M-14 -4H44a10 10 0 0 0 -8 -14H4Z', FD)
        s.path(sm([(-8, -196), (-14, -224), (6, -214), (14, -190)]), FD); s.path(sm([(26, -200), (30, -226), (46, -208), (42, -188)]), F_); s.path(sm([(30, -200), (33, -217), (42, -206), (38, -192)]), P_)
        s.path(sm([(-24, -150), (-14, -186), (18, -202), (52, -192), (78, -160), (74, -138), (46, -122), (6, -116), (-20, -126)]), F_); s.path(sm([(30, -132), (50, -152), (78, -158), (74, -138), (46, -122)]), W_); s.path(sm([(80, -164), (86, -156), (78, -150), (72, -157)]), '#c2476b')
        s.ellipse(38, -166, 9, 11.5, NIGHT); s.circle(35, -170, 3.6, '#ffffff'); s.path('M66 -142Q58 -134 48 -138', stroke='#6a4a8f', sw=4); s.ellipse(20, -146, 9, 6, P_, opacity=.8)
def squirrel_paws(x, y, k, flip=False):
    with s.at(x, y, k, 0, flip):
        s.circle(-7, -95, 14.5, '#ddd0f5'); s.path(limb_path([(-6, -96), (22, -76), (50, -84)], [28, 22, 17]), '#ddd0f5'); s.path(limb_path([(-2, -84), (22, -67), (48, -76)], [1, 10, 6]), '#7f6bb0'); s.circle(53, -85, 10.5, '#ddd0f5'); s.path('M58 -91l7 -3M60 -85l8 0M58 -79l6 3', stroke='#ddd0f5', sw=5.5)

def runner(x, y, h, skin, hair, top, short, phase=0, flip=False, bun=False):
    """a small racer; x,y = ground"""
    k = h / 100; d = darken(skin, .2)
    with s.at(x, y, k, 0, flip):
        if phase == 0: far, near, arm_f, arm_n = 'M2 -46L20 -30L16 -8l9 1', 'M-2 -46L-10 -26L-30 -16l-3 8', 'M4 -72L18 -60L28 -68', 'M-2 -72L-16 -60L-8 -48'
        else: far, near, arm_f, arm_n = 'M2 -46L-6 -24L-24 -10l-4 8', 'M0 -46L16 -32L20 -8l9 1', 'M4 -72L-10 -58L-2 -46', 'M-2 -72L12 -58L26 -66'
        s.path(far, stroke=d, sw=9); s.path(arm_f, stroke=d, sw=7); s.path('M-9 -74Q0 -80 9 -74L7 -46H-8Z', top); s.path('M-9 -52H9L12 -38H-12Z', short); s.path(near, stroke=skin, sw=9); s.path(arm_n, stroke=skin, sw=7)
        s.circle(3, -90, 10, skin); s.path('M-8 -90a11 11 0 0 1 21 -5q-9 1 -12 1q-3 4 -5 10q-4 -2 -4 -6Z', hair)
        if bun: s.circle(-9, -95, 5, hair)

# ================================================================== spring flowers for the front edge
SHADE = {'#ffcf33': '#f0932b', '#ff8a3d': '#e2502f', '#ff4f8f': '#c92874', '#fff4fa': '#c3aee6', '#b684f5': '#7c4fd0'}
def tulip(x, y, h, c, lean=0, leaf='#1fa67b', leaf_d='#0f7a6a'):
    tx, ty = x + lean, y - h; w = h * .20; d = SHADE.get(c) or darken(c, .22); l = lighten(c, .35)
    s.path(f'M{num(x)} {num(y)}Q{num(x+lean*.2)} {num(y-h*.5)} {num(tx)} {num(ty)}', stroke=leaf, sw=max(4, h * .045))
    s.path(f'M{num(x)} {num(y)}C{num(x-h*.10)} {num(y-h*.25)} {num(x-h*.26)} {num(y-h*.40)} {num(x-h*.24)} {num(y-h*.62)}C{num(x-h*.08)} {num(y-h*.44)} {num(x-h*.01)} {num(y-h*.22)} {num(x)} {num(y)}z', leaf); s.path(f'M{num(x)} {num(y)}C{num(x+h*.08)} {num(y-h*.2)} {num(x+h*.24)} {num(y-h*.3)} {num(x+h*.25)} {num(y-h*.5)}C{num(x+h*.08)} {num(y-h*.36)} {num(x+h*.02)} {num(y-h*.18)} {num(x)} {num(y)}z', leaf_d)
    with s.at(tx, ty, 1, lean * .25):
        s.path(f'M0 {num(w*.35)}C{num(-w*1.0)} {num(w*.3)} {num(-w*.95)} {num(-w*.9)} {num(-w*.62)} {num(-w*1.5)}Q{num(-w*.28)} {num(-w*1.2)} 0 {num(-w*1.62)}Q{num(w*.28)} {num(-w*1.2)} {num(w*.62)} {num(-w*1.5)}C{num(w*.95)} {num(-w*.9)} {num(w*1.0)} {num(w*.3)} 0 {num(w*.35)}z', d)
        s.path(f'M0 {num(w*.35)}C{num(-w*1.0)} {num(w*.3)} {num(-w*.95)} {num(-w*.9)} {num(-w*.62)} {num(-w*1.5)}C{num(-w*.1)} {num(-w*.9)} {num(w*.2)} {num(-w*.3)} 0 {num(w*.35)}z', c); s.path(f'M0 {num(w*.35)}C{num(-w*.62)} {num(-w*.2)} {num(-w*.4)} {num(-w*1.1)} 0 {num(-w*1.62)}C{num(w*.42)} {num(-w*1.1)} {num(w*.6)} {num(-w*.2)} 0 {num(w*.35)}z', mix(c, d, .35)); s.path(f'M{num(-w*.58)} {num(-w*.2)}Q{num(-w*.68)} {num(-w*.8)} {num(-w*.5)} {num(-w*1.15)}', stroke=l, sw=max(3, w * .16))
def daffodil(x, y, h, lean=0, c='#ffe14d', m='#ff8a2b', leaf='#1fa67b'):
    tx, ty = x + lean, y - h; q = h * .15
    s.path(f'M{num(x)} {num(y)}Q{num(x+lean*.1)} {num(y-h*.6)} {num(tx)} {num(ty)}', stroke=leaf, sw=max(4, h * .04)); s.path(f'M{num(x)} {num(y)}Q{num(x-h*.12)} {num(y-h*.4)} {num(x-h*.16)} {num(y-h*.7)}Q{num(x-h*.02)} {num(y-h*.4)} {num(x+h*.02)} {num(y)}z', leaf)
    with s.at(tx, ty, 1, lean * .5):
        d = ''
        for i in range(6): a = math.radians(i * 60 - 90); u, v = math.cos(a), math.sin(a); d += f'M0 0Q{num((u*.8-v*.75)*q)} {num((v*.8+u*.75)*q)} {num(u*q*1.75)} {num(v*q*1.75)}Q{num((u*.8+v*.75)*q)} {num((v*.8-u*.75)*q)} 0 0z'
        s.path(d, c); s.circle(0, 0, q * .66, m); s.circle(0, 0, q * .36, darken(m, .28))
def grass(x0, x1, y, n, hmin, hmax, cols, seed=1, sway=16):
    """crisp blades with a sharp tip, one path per colour"""
    r = random.Random(seed); D = {}
    for _ in range(n):
        x = r.uniform(x0, x1); h = r.uniform(hmin, hmax); w = r.uniform(5, 9); q = r.uniform(-sway, sway); yy = y(x) if callable(y) else y
        c = r.choice(cols); D[c] = D.get(c, '') + f'M{num(x-w/2)} {num(yy)}Q{num(x-w/2+q*.2)} {num(yy-h*.6)} {num(x+q)} {num(yy-h)}Q{num(x+w/2+q*.3)} {num(yy-h*.5)} {num(x+w/2)} {num(yy)}z'
    for c, d in D.items(): s.path(d, c)


# ==== PAGE ====
def fade(c, y0, y1, o=1):
    """haze that grows from nothing at y0 to colour c at y1"""
    i = s._id(); s.defs.append(f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c}" stop-opacity="0"/><stop offset="1" stop-color="{c}" stop-opacity="{o}"/></linearGradient>'); s.rect(-2, y0, 1704, y1 - y0, f'url(#{i})')

@contextlib.contextmanager
def under_stars():
    """whatever is drawn inside goes behind the stars and the title"""
    n = len(s.out); yield; q = s.out[n:]; del s.out[n:]; s.out[under_stars.at:under_stars.at] = q; under_stars.at += len(q)
under_stars.at = 1

# ------------------------------------------------------------------ evening light fans out from the stadium, violet clouds drift behind the stars
with under_stars():
    ox, oy = 1010, 1480; i = s._id(); s.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{ox}" cy="{oy}" r="1650"><stop offset=".22" stop-color="#ff5fc8" stop-opacity=".36"/><stop offset=".55" stop-color="#a04bff" stop-opacity=".19"/><stop offset="1" stop-color="#7a3cff" stop-opacity="0"/></radialGradient>')
    d = ''
    for a in range(182, 360, 14): d += rel([(ox, oy), (ox + 1800 * math.cos(math.radians(a)), oy + 1800 * math.sin(math.radians(a))), (ox + 1800 * math.cos(math.radians(a + 6.4)), oy + 1800 * math.sin(math.radians(a + 6.4)))])
    s.path(d, f'url(#{i})')
    cloudbank([(-20,1090,130),(150,1040,120),(300,1080,110),(470,1090,120),(640,1040,130),(800,1010,110),(960,1030,130),(1120,980,130),(1280,1010,120),(1440,1000,130),(1600,960,130),(1740,960,120)], '#53209f', '#6a2fc0', y1=1500, dx=8, dy=11)

# ------------------------------------------------------------------ far: clouds, city, haze
cloudbank([(-10,1230,120),(120,1180,130),(270,1165,110),(400,1200,120),(560,1170,120),(700,1130,110),(830,1150,115),(960,1100,110),(1080,1130,100),(1200,1160,120),(1330,1120,110),(1460,1130,110),(1580,1100,100),(1700,1090,120)], '#ff5fa8', '#ff8cc4')
cloudbank([(-10,1330,110),(130,1300,110),(290,1290,120),(450,1310,110),(620,1270,120),(780,1260,110),(930,1230,110),(1080,1240,100),(1240,1260,110),(1400,1240,110),(1560,1230,110),(1700,1200,110)], '#ff86a0', '#ffb6c4')
cloudbank([(-10,1430,90),(120,1410,90),(260,1400,90),(420,1410,90),(560,1390,90),(700,1370,90),(860,1350,90),(1000,1340,90),(1160,1350,90),(1330,1345,90),(1500,1340,90),(1680,1330,90)], '#ffb38a', '#ffd7ac', y1=1600)
city(1420); fade('#ff8fae', 1180, 1400); s.rect(-2, 1399, 1704, 190, s.grad('#ff8fae', '#ffb98f', '#ffd9a0'))

# ------------------------------------------------------------------ campus: library, College Hall, lawn
library(908, 1572, 1.06, low=False)
s.rect(-2, 1545, 1704, 700, s.grad('#8be88f', '#35b07c'))
s.path('M300 1580H392L372 1610C250 1650 120 1690 -5 1712V1672C100 1650 220 1620 300 1580Z', '#ffd9b0'); s.path('M372 1610C250 1650 120 1690 -5 1712V1704C120 1682 250 1642 380 1598Z', '#e8a98e')
college_hall(345, 1580, 1.04)
def hedge(x0, x1, y, h, seed=1):
    r = random.Random(seed); x = x0; a = b = ''
    while x < x1: q = r.uniform(h * .8, h * 1.2); a += ball(x, y - q * .5, q); b += ball(x - q * .3, y - q * .8, q * .42); x += q * 1.1
    s.path(a, '#1e9a77'); s.rect(x0 - h * .8, y - h * .3, x1 - x0 + h * 1.6, h * .85, '#1e9a77', r=h * .4); s.path(b, '#5fd79a')
hedge(40, 272, 1584, 15, 3); hedge(420, 640, 1584, 15, 5)
blossom(724, 1655, 235, LEMON, ROUND, 5); blossom(655, 1662, 165, PINKS, ROUND, 7)

# ------------------------------------------------------------------ Franklin Field
stadium(); field()
def at_track(X, Z): return pr(X, 0, Z)
for i, (X, Z, sk, hr, tp, sh, ph) in enumerate(((LS + 22.3 * math.cos(math.radians(12)), 22.3 * math.sin(math.radians(12)), '#5c3a26', '#1d1238', '#ffd93b', '#4a2a9c', 0), (LS + 19 * math.cos(math.radians(58)), 19 * math.sin(math.radians(58)), '#f1c19b', '#a5522a', '#22c7d6', '#2c0f52', 1), (LS + 26 * math.cos(math.radians(72)), 26 * math.sin(math.radians(72)), '#c68642', '#2a1430', '#ffffff', '#e23b5a', 0), (-8, 21, '#8d5a3b', '#1d1238', '#b08cff', '#2c0f52', 1), (3, 24, '#e0a47c', '#5a2d1a', '#ff8a5a', '#ffffff', 0))):
    x, y = at_track(X, Z); h = 3.4 * scale_at(X, Z) * 1.15; s.ellipse(x, y + 1, h * .3, h * .05, '#8c1d4e', opacity=.5); runner(x, y, h, sk, hr, tp, sh, ph, flip=True, bun=i in (1, 4))

# exchange zone in the lane of the two runners
def lane_strip(X0, X1, r0, r1, col): s.path(rel([pr(X0 + (X1 - X0) * i / 6, 0, -r0) for i in range(7)] + [pr(X1 - (X1 - X0) * i / 6, 0, -r1) for i in range(7)]), col)
lane_strip(-9, 14, RI + 6.25, RI + 8.8, '#ff7d9b')
for X in (-9, 14): lane_strip(X - .16, X + .16, RI + .3, RI + WT - .2, '#ffffff')

# high jump: the frog clears the bar and will land on the mat; posts, bar and mat use the camera of the track
JX, Z0, Z1, JH, MH = 18.6, -10.2, -4.4, 3.1, 1.25
def mat_(X0_, X1_, z0, z1):
    b = lambda X, Z: pr(X, 0, Z); u = lambda X, Z: pr(X, MH, Z)
    s.poly([b(X0_, z0), b(X1_, z0), b(X1_ + 1.5, z0 + 1.2), b(X1_ + 1.5, z1 + 1), b(X1_, z1)], '#0f6e63', opacity=.75)
    s.poly([b(X0_, z0), b(X0_, z1), u(X0_, z1), u(X0_, z0)], '#4629a6'); s.poly([b(X0_, z0), b(X1_, z0), u(X1_, z0), u(X0_, z0)], '#6a49dd'); s.poly([u(X0_, z0), u(X1_, z0), u(X1_, z1), u(X0_, z1)], '#9a7bff')
    for q in (1 / 3, 2 / 3): X = X0_ + (X1_ - X0_) * q; s.line(*u(X, z0 + .15), *u(X, z1 - .15), '#7d5cf0', 4); s.line(*u(X, z0), *b(X, z0), '#5535c4', 4)
    s.path(rel([u(X0_, z1), u(X0_, z0), u(X1_, z0)]).replace('z', ''), stroke='#c3aeff', sw=4)
    x, y = u(X0_ + (X1_ - X0_) * .45, (z0 + z1) / 2); s.ellipse(x, y, 62, 13, '#6a49dd', opacity=.8)
mat_(JX + .9, JX + 7.4, Z0 - .3, Z1 + .3)
for Z in (Z1, Z0):
    x, y = pr(JX, 0, Z); u, v = pr(JX, JH + .4, Z); k = scale_at(JX, Z) / 22; s.ellipse(x, y + 1, 19 * k, 6 * k, '#0f6e63'); s.line(x, y - 1, u, v, '#ffffff' if Z == Z0 else '#e3d9ff', 8.5 * k)
P_ = [pr(JX, JH, Z0 + (Z1 - Z0) * q) for q in (0, .2, .4, .6, .8, 1)]
s.line(*P_[0], *P_[5], '#ff4f8f', 8)
for i in (1, 3): s.path(f'M{num(P_[i][0])} {num(P_[i][1])}L{num(P_[i+1][0])} {num(P_[i+1][1])}', stroke='#ffffff', sw=8, cap='butt')
frog(1438, 1698, 1.02, -10)

# petals on the breeze
pr_ = random.Random(8); d = {}
for x, y in ((232, 1742), (286, 1846), (36, 1876), (128, 1868), (214, 1902), (100, 1966), (720, 1700), (664, 1762), (792, 1712), (858, 1756), (742, 1850), (884, 1668), (958, 1722), (690, 1668), (1000, 1684), (820, 1890)):
    a, q = pr_.uniform(0, 6.28), pr_.uniform(5.5, 8.5); dx, dy = math.cos(a) * q, math.sin(a) * q; c = pr_.choice(('#ffc4dc', '#ffe3ee', '#ff9cc6')); d[c] = d.get(c, '') + f'M{num(x-dx)} {num(y-dy)}Q{num(x-dy*.9)} {num(y+dx*.9)} {num(x+dx)} {num(y+dy)}Q{num(x+dy*.9)} {num(y-dx*.9)} {num(x-dx)} {num(y-dy)}z'
for c, q in d.items(): s.path(q, c)

# ------------------------------------------------------------------ the hand-over
CX, CY, CZ, TX, TY, TK = 470, 1756, 320, 1096, 2050, .86
s.ellipse(CX + 60, 2046, 170, 15, '#a81c58', opacity=.75); s.ellipse(TX - 10, TY + 6, 165, 15, '#a81c58', opacity=.75)
for dx, dy, q, c in ((-34, -2, 13, '#ffb4c8'), (-14, -8, 18, '#ffb4c8'), (8, -2, 12, '#ffb4c8'), (-56, 1, 7, '#ffb4c8'), (-34, -5, 9, '#ffe0e8'), (-15, -12, 12, '#ffe0e8'), (7, -5, 8, '#ffe0e8')): s.circle(CX - 10 + dx, 2040 + dy, q, c)      # a puff of dust
hx, hy = chip_runner(CX, CY, CZ); turtle(TX, TY, TK, 6); turtle_arm(TX, TY, TK, 6)
baton(hx - 30, hy, hx + 142, hy + 15, 29); turtle_arm(TX, TY, TK, 6, True); s.glove(hx, hy, CZ)
# a rival team of ducklings in the outside lane
for i, x in enumerate((662, 766, 870)):
    y = 2093 + (x - 662) * .05; s.ellipse(x, y + 2, 34, 6, '#a81c58', opacity=.7); duckling(x, y, .74, i % 2, i == 2, '#7a4ff0')
# two friends on a blanket under the tree
def friend(x, y, k, skin, hair, top, bot, flip=False, long=False):
    with s.at(x, y, k, 0, flip):
        s.path('M-20 -2C-24 -14 -6 -18 6 -14L30 -8Q34 0 26 1Z', bot); s.path('M-15 -10C-18 -40 -10 -48 0 -48C10 -48 17 -40 14 -10Z', top); s.path('M10 -38Q28 -44 34 -62', stroke=skin, sw=8); s.path('M-11 -38Q-24 -28 -18 -8', stroke=darken(skin, .15), sw=8)
        if long: s.path('M-15 -64C-24 -48 -20 -34 -12 -30C0 -38 12 -40 14 -58Z', hair)
        s.circle(1, -62, 14, skin); s.path('M-14 -60C-18 -80 2 -86 13 -74C17 -68 14 -64 12 -66C4 -72 -2 -70 -4 -62C-6 -58 -12 -56 -14 -60Z', hair)
with s.at(114, 1738, .78):
    s.poly([(-66, 0), (38, -14), (78, 12), (-34, 30)], '#fff4fa'); s.poly([(-45, -3), (-24, -6), (12, 22), (-11, 26)], '#ff5fa8'); s.poly([(-3, -8.5), (18, -11), (57, 15), (34, 19)], '#ff5fa8'); s.poly([(-34, 30), (78, 12), (78, 16), (-34, 35)], '#c3aee6')
    friend(-16, 10, .82, '#8d5a3b', '#2a1430', '#ffd93b', '#4a2a9c'); friend(30, 7, .78, '#f1c19b', '#b5542a', '#22c7d6', '#e23b5a', long=True)

# ------------------------------------------------------------------ front edge
s.ellipse(56, 1812, 62, 9, '#2c9a70'); blossom(46, 1812, 420, PINKS, WIDE, 3)
bank = [(-10, 2070), (120, 2120), (300, 2165), (520, 2192), (760, 2196), (980, 2188), (1180, 2160), (1360, 2118), (1540, 2086), (1710, 2070)]
s.path(sm(bank, False) + 'V2210H-10Z', '#0b5a5e'); s.path(sm(bank, False), stroke='#1fa67b', sw=8)
def by(x):
    for (a, b), (c, d) in zip(bank, bank[1:]):
        if a <= x <= c: return b + (d - b) * (x - a) / (c - a) + 6
    return 2200
grass(0, 1700, by, 190, 22, 60, ['#1fa67b', '#3cc48c', '#0f8a78', '#7be08f'], 4)
for x, h, c, l in ((40, 190, '#ff4f8f', -10), (112, 230, '#ffcf33', 8), (186, 176, '#ff8a3d', 12), (262, 196, '#fff4fa', -8), (330, 150, '#ff4f8f', 10), (1262, 128, '#b684f5', -8), (1330, 158, '#ff8a3d', 8)): tulip(x, 2204, h, c, l)
daffodil(76, 2204, 150, 10); daffodil(228, 2204, 128, -10); daffodil(1206, 2208, 96, -6)
squirrel(1534, 2182, 1.08, True); pretzel(1534 - 66 * 1.08, 2182 - 74 * 1.08, .72, 10); squirrel_paws(1534, 2182, 1.08, True)
grass(1440, 1700, 2206, 40, 26, 60, ['#1fa67b', '#3cc48c', '#7be08f'], 9)
s.save('/home/user/sky-book/art/open-penn.svg')
