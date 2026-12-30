import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import re
u = uni('stanford')
s = Scene('open-stanford', u.palette, w=1700, h=2200, title='Stanford University under its GPU sky',
          desc='Tangerine sunset on Palm Drive: Chip, in a bike helmet, rides a yellow bicycle toward us with a basket of tangerines. Two rows of date palms lead back to the oval lawn, the golden Main Quad with its mosaic church front, red domed Hoover Tower and the Dish on a dry hill, while fog pours through the mountains, a woodpecker stores acorns in an old oak and a coyote watches two runaway tangerines.')
R = random.Random(6)

# ---------------------------------------------------------------- small helpers
def num(v):
    v = f'{v:.1f}'.rstrip('0').rstrip('.'); return '0' if v in ('-0', '') else v
def rp(segs, nd=1):
    """Path data from absolute segments [('M',x,y),('L',x,y),('Q',...),('C',...),'Z'], written relative and rounded so the file stays small."""
    X = Y = 0; o = ''
    for g in segs:
        if g == 'Z': o += 'z'; continue
        V = [round(v, nd) for v in g[1:]]; W = V if g[0] == 'M' else [v - (Y if i % 2 else X) for i, v in enumerate(V)]
        W = [num(v) for v in W]; o += (g[0] if g[0] == 'M' else g[0].lower()) + ''.join(('' if i == 0 or w[0] == '-' else ' ') + w for i, w in enumerate(W)); X, Y = V[-2], V[-1]
    return o
def pl(P, close=True, nd=1): return rp([('M', *P[0])] + [('L', *p) for p in P[1:]] + (['Z'] if close else []), nd)
def tidy(e):
    """Drop spaces and zeros that path data does not need."""
    def d(m):
        q = re.sub(r'(\.\d*?)0+(?!\d)', r'\1', m.group(1)); q = re.sub(r'\.(?!\d)', '', q); q = re.sub(r'\s+(?=-)', '', q); return ' d="' + re.sub(r'\s*([A-Za-z])\s*', r'\1', q) + '"'
    return e if 'data-stars' in e else re.sub(r' d="([^"]*)"', d, e)
def sm(P, close=True, k=.1667):
    """Smooth curve through points."""
    n = len(P); S = [('M', *P[0])]
    for i in range(n if close else n - 1):
        g = (lambda j: P[j % n]) if close else (lambda j: P[max(0, min(n - 1, j))])
        (ax, ay), (bx, by), (cx, cy), (ex, ey) = g(i - 1), g(i), g(i + 1), g(i + 2)
        S.append(('C', bx + (cx - ax) * k, by + (cy - ay) * k, cx - (ex - bx) * k, cy - (ey - by) * k, cx, cy))
    return rp(S + (['Z'] if close else []))
def cusp(*runs, close=True):
    """Smooth along each run of points, sharp where two runs meet."""
    S = [('M', *runs[0][0])]
    for P in runs:
        n = len(P)
        for i in range(n - 1):
            g = lambda j: P[max(0, min(n - 1, j))]
            (ax, ay), (bx, by), (cx, cy), (ex, ey) = g(i - 1), g(i), g(i + 1), g(i + 2)
            S.append(('C', bx + (cx - ax) / 6, by + (cy - ay) / 6, cx - (ex - bx) / 6, cy - (ey - by) / 6, cx, cy))
    return rp(S + (['Z'] if close else []))
def spline(P, n=8):
    """Points sampled along a smooth open curve."""
    out = []
    for i in range(len(P) - 1):
        g = lambda j: P[max(0, min(len(P) - 1, j))]
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        for q in range(n):
            t = q / n; f = lambda w: .5 * (2 * b[w] + (c[w] - a[w]) * t + (2 * a[w] - 5 * b[w] + 4 * c[w] - e[w]) * t * t + (3 * b[w] - a[w] - 3 * c[w] + e[w]) * t ** 3)
            out.append((f(0), f(1)))
    return out + [P[-1]]
def taper(P, W, n=6):
    """Outline of a limb through points P with widths W."""
    Q = spline(P, n); m = len(Q) - 1; L = []; Rr = []
    for i, (x, y) in enumerate(Q):
        (x0, y0), (x1, y1) = Q[max(0, i - 1)], Q[min(m, i + 1)]; h = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / h, (x1 - x0) / h
        t = i / m * (len(W) - 1); j = min(len(W) - 2, int(t)); w = (W[j] + (W[j + 1] - W[j]) * (t - j)) / 2
        L.append((x + nx * w, y + ny * w)); Rr.append((x - nx * w, y - ny * w))
    return L + Rr[::-1]
def sym(name, draw):
    """Draw once into <defs>, place many times with use()."""
    keep, s.out = s.out, []; draw(); body = ''.join(s.out); s.out = keep; s.defs.append(f'<g id="ostan-{name}">{body}</g>')
def use(name, x, y, k=1, flip=False, rot=0):
    s.raw(f'<use href="#ostan-{name}" transform="translate({num(x)} {num(y)})' + (f' rotate({num(rot)})' if rot else '') + (f' scale({"-" if flip else ""}{k:.3g} {k:.3g})' if (k != 1 or flip) else '') + '"/>')

# ---------------------------------------------------------------- Canary Island date palm
def frond(a, L, g, n, w, p=1.5):
    """One feather leaf: start angle a, length L, gravity g. Returns (upper half, lower half, midrib) as point lists."""
    dx, dy = math.cos(math.radians(a)), -math.sin(math.radians(a)); st = 24; x = y = 0; Q = [(0, 0)]; D = []
    for i in range(st):
        t = (i + .5) / st; vx, vy = dx, dy + g * t ** p; h = math.hypot(vx, vy); vx /= h; vy /= h; x += vx * L / st; y += vy * L / st; Q.append((x, y)); D.append((vx, vy))
    D.append(D[-1]); side = 1 if dx >= 0 else -1
    def at(t): i = min(st - 1, int(t * st)); f = t * st - i; return (Q[i][0] + (Q[i + 1][0] - Q[i][0]) * f, Q[i][1] + (Q[i + 1][1] - Q[i][1]) * f), D[i]
    H = []
    for m in (-1, 1):            # -1 = the half that faces the sky
        E = [(0, 0)]
        for i in range(n):
            t = .12 + .87 * (i / (n - 1)) ** .92; (px, py), (vx, vy) = at(t); nx, ny = -vy * side * m, vx * side * m
            l = w * (math.sin(math.pi * min(1, .20 + t * .74)) ** .75) * (1.04 if i % 2 else .92); ph = math.radians(50 - 26 * t)
            E.append((px + nx * l * .10, py + ny * l * .10)); E.append((px + vx * l * math.cos(ph) + nx * l * math.sin(ph), py + vy * l * math.cos(ph) + ny * l * math.sin(ph) + l * .12))
        E.append(at(1)[0]); H.append(E + [at(t)[0] for t in (.75, .5, .25)])
    return H[0], H[1], [at(t)[0] for t in (0, .25, .5, .75, .97)]
def crown(F, n, w, rib=3):
    two = lambda P: [(2 * a, 2 * b) for a, b in P]; s.raw('<g transform="scale(.5)">')          # half units, so whole numbers are fine enough
    for a, L, g, up, lo, rb in F:
        A, B, M = frond(a, L, g, n, w); s.path(pl(two(B), nd=0), lo); s.path(pl(two(A), nd=0), up)
        if rib: s.path(sm(two(M), False), stroke=rb, sw=rib * 2)
    s.raw('</g>')
def dates(x, y, k, lean, n=7, m=4, col=('#ff8f1f', '#ffc04a', '#d9571c')):
    """A hanging spray of orange fruit."""
    with s.at(x, y, k, lean):
        s.path(''.join(f'M0 0Q{num(math.sin(math.radians((i-(n-1)/2)*13))*26)} 24 {num(math.sin(math.radians((i-(n-1)/2)*13))*66)} {num(30+math.cos(math.radians((i-(n-1)/2)*13))*50+(i%2)*9)}' for i in range(n)), stroke=col[2], sw=5)
        for i in range(n):
            a = math.radians((i - (n - 1) / 2) * 13); ex, ey = math.sin(a) * 66, 30 + math.cos(a) * 50 + (i % 2) * 9
            for j in range(m): q = .52 + j * .16; s.circle(ex * q ** 1.3 + (4 if j % 2 else -4), ey * q ** .85, 6, col[(i * 2 + j) % 3 % 2])
DK, MD, LT, OLD = ('#17544f', '#0f3f44', '#2c7a62'), ('#2a7d5c', '#17594e', '#6fbf6a'), ('#63b356', '#2f8658', '#d6ec7a'), ('#4c7a45', '#2b5744', '#8aa04e')
def crown_near():
    crown([(a, L, g, *DK) for a, L, g in ((174, 204, 1.5), (156, 224, 1.4), (137, 234, 1.2), (119, 232, 1.1), (101, 240, .9), (84, 232, .9), (66, 238, 1.0), (49, 228, 1.2), (30, 228, 1.3), (8, 206, 1.5))], 17, 36)
    crown([(a, L, g, *OLD) for a, L, g in ((-36, 196, 1.2), (-52, 182, 1.0), (-69, 160, .8), (217, 188, 1.2), (233, 180, 1.0), (251, 166, .8), (270, 150, .5))], 15, 28)
    crown([(a, L, g, *MD) for a, L, g in ((198, 212, 1.3), (181, 228, 1.5), (163, 230, 1.45), (145, 236, 1.35), (127, 226, 1.15), (54, 230, 1.15), (36, 234, 1.35), (19, 236, 1.45), (0, 224, 1.5), (-17, 214, 1.3))], 17, 36)
    for d in ((-52, 2, .74, 44), (54, 4, .74, -46), (-24, 14, .82, 17), (28, 16, .80, -19), (2, 24, .72, 0)): dates(*d)
    crown([(a, L, g, *LT) for a, L, g in ((213, 190, 1.0), (171, 214, 1.7), (152, 196, 1.75), (114, 212, 1.0), (96, 224, .9), (72, 216, 1.1), (31, 194, 1.75), (11, 214, 1.7), (-32, 192, 1.0))], 17, 33)
def trunk(w, h, rows=26, detail=True):
    """Trunk with the foot at 0,0 and the crown heart at -h. The swollen top is where old leaves were cut."""
    lit, mid, sh, line = '#c98a5e', '#a5644c', '#6f3a4a', '#54283f'
    def half(t):                          # half width at height t (0 foot, 1 heart)
        return w / 2 * (1.28 - 2.4 * t if t < .1 else 1.04 - .10 * (t - .1) / .72 if t < .82 else .94 + 1.0 * math.sin((t - .82) / .18 * math.pi * .72))
    T = [i / 40 for i in range(41)]; out = [(-half(t), -h * t) for t in T] + [(half(t), -h * t) for t in T[::-1]]
    s.path(sm(out, True, .16), mid)
    s.path(pl([(half(t) * .22, -h * t) for t in T] + [(half(t), -h * t) for t in T[::-1]]), sh); s.path(pl([(-half(t), -h * t) for t in T] + [(-half(t) * .52, -h * t) for t in T[::-1]]), lit)
    if detail:                            # diamond scars
        d = ''; e = ''
        for r in range(rows):
            t0 = (r + .5) / rows; hw = half(t0); dh = h / rows
            for c in (range(-2, 3) if r % 2 else (-1.5, -.5, .5, 1.5)):
                x0, y0, ww = c * hw * .46, -h * t0, hw * .19
                if abs(x0) + ww > hw * .99: continue
                d += rp([('M', x0 - ww, y0 - dh * .30), ('Q', x0, y0 + dh * .62, x0 + ww, y0 - dh * .30), ('Q', x0, y0 + dh * .12, x0 - ww, y0 - dh * .30), 'Z'])
        s.path(d, line, opacity=.75)
def palm_near():
    trunk(66, 920); use('crown', 0, -920)
def crown_far():
    crown([(a, L, g, *DK) for a, L, g in ((168, 218, 1.4), (140, 232, 1.2), (112, 236, 1.0), (74, 238, 1.0), (44, 232, 1.2), (14, 218, 1.4))], 11, 42, 0)
    crown([(a, L, g, *OLD) for a, L, g in ((-40, 190, 1.2), (-62, 172, .9), (222, 188, 1.2), (244, 172, .9))], 9, 32, 0)
    crown([(a, L, g, *MD) for a, L, g in ((196, 214, 1.3), (176, 230, 1.5), (152, 236, 1.4), (128, 232, 1.15), (54, 232, 1.15), (30, 236, 1.4), (6, 230, 1.5), (-14, 214, 1.3))], 11, 42, 0)
    for d in ((-46, 4, .84, 38), (48, 6, .84, -40), (0, 20, .92, 0)): dates(*d, n=5, m=3)
    crown([(a, L, g, *LT) for a, L, g in ((212, 188, 1.0), (168, 212, 1.7), (122, 214, 1.1), (97, 222, .9), (70, 218, 1.1), (14, 212, 1.7), (-30, 190, 1.0))], 11, 38, 4)
def palm_far():
    trunk(70, 920, 20); use('crownf', 0, -920)

# ---------------------------------------------------------------- Hoover Tower, seen from one corner
def hoover(x, y, k=1):
    """Foot at x,y. About 692 units tall and 146 wide at k=1."""
    lit, pan, sh, shp, ln, win, glow = '#fff1d6', '#f7dcb3', '#dca48e', '#c88a80', '#a9656c', '#5a2347', '#ffcf4a'
    def Lf(t, v): return (-74 + 87 * t, v + (1 - t) * 19 * (-v / 520) ** 1.3)
    def Rf(t, v): return (13 + 59 * t, v + t * 30 * (-v / 520) ** 1.3)
    def quad(F, a, b, v0, v1, c): s.path(pl([F(a, v0), F(b, v0), F(b, v1), F(a, v1)]), c)
    def arch(F, a, b, v0, v1, c):          # round headed opening on a face
        p, q, r_, o = F(a, v0), F(b, v0), F(b, v1), F(a, v1); w = (b - a); m = F(a + w / 2, v1 - (q[0] - p[0]) * .62)
        s.path(rp([('M', *p), ('L', *o), ('Q', o[0] + (m[0] - o[0]) * .10, m[1], *m), ('Q', r_[0] - (r_[0] - m[0]) * .10, m[1], *r_), ('L', *q), 'Z']), c)
    with s.at(x, y, k):
        quad(Lf, 0, 1, 0, -546, lit); quad(Rf, 0, 1, 0, -546, sh)
        for F, c, l in ((Lf, pan, '#e9c49a'), (Rf, shp, ln)):
            for a in (.09, .39, .69): quad(F, a, a + .22, 0, -494, c); quad(F, a, a + .025, 0, -494, l)
        s.path('M-62 -508L-52 -556H20V-508Z', '#ecd0a6'); s.path('M20 -508V-556H54L60 -500Z', shp)
        # belfry: eight sides, tall grilled arches, fluted piers
        s.path('M-54 -546L-50 -604L-44 -614Q-2 -632 40 -614L49 -602L53 -540L13 -528Z', lit); s.path('M24 -546L22 -616Q34 -614 40 -611L49 -602L54 -530L30 -524Z', sh)
        s.path('M-42 -545V-585a6.5 8.5 0 0 1 13 -1V-547ZM-1 -540V-587a8 9.5 0 0 1 16 0V-538Z', win); s.path('M31 -533V-582a5 8 0 0 1 9.5 1.5V-529Z', '#4a1c40')
        s.path('M-42 -553V-583a6.5 6.5 0 0 1 11 -4V-553ZM-1 -550V-585a7 7 0 0 1 13 -5V-550Z', glow); s.path('M-37.5 -545V-592M-1 -566H15M-42 -568H-29M4.5 -540V-595M9.5 -540V-595M31 -560L40.5 -558M36 -532V-588', stroke='#7a3452', sw=1.4)
        for a, b, v, c, f in ((-53, -43, -604, '#fff8e8', '#ecd0a6'), (-27, -5, -610, '#fff8e8', '#ecd0a6'), (17, 30, -606, '#f0c3a4', '#c98f83'), (42, 51, -594, '#cf9285', '#a9656c')):
            s.path(f'M{a} {v+62}V{v+3}L{(a+b)/2} {v}L{b} {v+3}V{v+64}Z', c); s.path(''.join(f'M{a+(b-a)*q:.1f} {v+8}V{v+52}' for q in (.28, .52, .76)), stroke=f, sw=1.5); s.path(f'M{a-2} {v+64}L{b+2} {v+66}V{v+61}L{a-2} {v+59}Z', '#ffffff' if a < 0 else c)
        # corner blocks and stepped pinnacles
        def pin(px, v, w, c, d):
            s.path(f'M{px-w} {v}V{v-20}L{px-w*.62} {v-29}L{px-w*.24} {v-41}H{px+w*.24}L{px+w*.62} {v-29}L{px+w} {v-20}V{v}Z', c); s.path(f'M{px+w*.12} {v}V{v-41}H{px+w*.24}L{px+w*.62} {v-29}L{px+w} {v-20}V{v}Z', d); s.path(f'M{px-w} {v-20}H{px+w}M{px-w*.62} {v-29}H{px+w*.62}', stroke='#d9a98a', sw=1.2); s.path(f'M{px-w*.5} {v-4}v-11M{px+w*.55} {v-4}v-11', stroke=win, sw=1.7)
        pin(-63, -525, 9, lit, '#ebc9a2'); pin(63, -513, 8, sh, shp)
        quad(Lf, 0, .30, -505, -548, lit); quad(Lf, .70, 1, -505, -548, lit); quad(Rf, 0, .30, -505, -548, sh); quad(Rf, .70, 1, -505, -548, sh)
        s.path(pl([Lf(0, -548), Lf(.30, -548), Lf(.30, -551), Lf(0, -551)]), '#ffffff'); s.path(pl([Lf(.70, -548), Lf(1, -548), Rf(.30, -548), Rf(.30, -551), Lf(1, -551), Lf(.70, -551)]), '#ffffff'); s.path(pl([Rf(.7, -548), Rf(1, -548), Rf(1, -551), Rf(.7, -551)]), '#f2cdb4')
        pin(12, -546, 11, lit, sh)
        # cornice, twin arched windows, small openings
        s.path(pl([Lf(0, -513), Lf(1, -513), Rf(1, -513), Rf(1, -509), Lf(1, -509), Lf(0, -509)]), '#e6bd92')
        for F, fr, wc in ((Lf, '#fff8e8', win), (Rf, '#eec0a6', '#4a1c40')):
            for i, a in enumerate((.20, .50, .80)):
                arch(F, a - .115, a + .115, -491, -512, fr); arch(F, a - .085, a - .010, -490, -509, wc); arch(F, a + .010, a + .085, -490, -509, wc)
                if (i + (F is Rf)) % 2 == 0: arch(F, a - .075, a - .020, -492, -506, glow); arch(F, a + .020, a + .075, -492, -506, glow)
            for a in (.462, .512): quad(F, a, a + .036, -526, -538, wc)
            for j in range(8): quad(F, .475, .525, -452 + j * 54, -468 + j * 54, glow if j in ((1, 4) if F is Lf else (2, 6)) else wc)
        # red tiled dome and lantern
        d = 'M-44 -613C-43 -642 -24 -655 -2 -655C20 -655 40 -642 41 -612Q-2 -631 -44 -613Z'; s.path(d, '#e8502e'); cp = s.clip(f'<path d="{d}"/>')
        s.raw(f'<g clip-path="{cp}">'); s.path('M12 -660C22 -645 26 -630 26 -600H60V-660Z', '#a92f3f'); s.path('M-30 -660C-40 -640 -42 -625 -42 -605L-50 -600V-660Z', '#ff7a4a')
        for r in range(7):
            w = 6.4; v = -616 - r * 6.2; s.path(''.join(f'M{-48+c*w+(w/2 if r%2 else 0):.1f} {v+abs(-46+c*w)**2*.0050:.1f}q{w/2} 4.2 {w} 0' for c in range(15)), stroke='#9c2a3a', sw=1.1)
        s.raw('</g>'); s.path('M-34 -632Q-24 -648 -8 -651', stroke='#ffb08a', sw=3)
        s.path('M-15 -651Q-2 -657 11 -651L7 -657H-11Z', lit); s.rect(-11, -680, 18, 24, lit); s.rect(2, -680, 5, 24, sh); s.path('M-7.5 -659V-676M-1.8 -659V-676M4.3 -659V-676', stroke=win, sw=2.4); s.path('M-12 -679H8C7 -687 2 -690 -2 -690S-11 -687 -12 -679Z', '#fff8e8'); s.path('M1 -690C5 -688 7.5 -685 8 -679H2Z', sh); s.circle(-2, -691.5, 2.8, '#fff8e8')

# ---------------------------------------------------------------- the Dish, a radio telescope on a hilltop
def dish(x, y, k=1):
    """Foot at x,y. About 190 wide and 190 tall at k=1; it looks up to the left."""
    w, l, d = '#fff6e6', '#d3c4f0', '#7d6bb5'
    with s.at(x, y, k):
        s.ellipse(20, 1, 74, 8, '#c9702c'); hub = (24, -64)
        for a, b, c, q in ((-26, 40, d, 5), (74, 40, d, 5)): s.line(hub[0] + (6 if a > 24 else -6), hub[1] + 6, a, -4, c, q)
        for a, c, q in ((-34, w, 6.5), (24, l, 5), (82, l, 6.5)): s.line(*hub, a, -3, c, q)
        s.path('M-14.5 -23H62.5M-24 -13L42 -34M72 -13L6 -34', stroke=l, sw=3.5); s.path('M-44 -3H92', stroke=w, sw=7); s.path('M-40 1H88', stroke=d, sw=3)
        with s.at(0, -104, 1, -30):
            s.path('M-92 0C-74 56 74 56 92 0Z', d); s.path('M10 42C60 40 82 22 92 0H40Z', '#5b4a94')
            s.path(''.join(f'M{num(92*math.cos(math.radians(a)))} {num(30*math.sin(math.radians(a)))}L{num(26*math.cos(math.radians(a)))} {num(36+5*math.sin(math.radians(a)))}' for a in range(4, 180, 16)) + 'M-70 20Q0 58 70 20M-46 33Q0 52 46 33', stroke='#cdbff2', sw=2)
            s.ellipse(0, 0, 92, 30, '#ffffff'); i = s.grad('#fff3da', '#ffd0a6', '#b9a4e6', angle=20); s.ellipse(0, 1.5, 87, 26.5, i)
            s.path(''.join(f'M0 15L{num(87*math.cos(math.radians(a)))} {num(1.5+26.5*math.sin(math.radians(a)))}' for a in range(0, 360, 18)), stroke='#ffffff', sw=1.6, opacity=.8)
            for r, v in ((.30, 11.5), (.62, 6.5)): s.raw(f'<ellipse cx="0" cy="{v}" rx="{num(87*r)}" ry="{num(26.5*r)}" fill="none" stroke="#ffffff" stroke-width="1.8"/>')
            for a, b in ((-50, 6), (52, 6), (-16, 22), (20, -10)): s.line(a, b, 0, -66, '#a08ddb' if a > 0 else '#efe8ff', 3.2)
            s.rect(-7, -78, 14, 16, w, r=3); s.rect(1, -78, 6, 16, l, r=2); s.rect(-10, -64, 20, 5, d, r=2)

# ---------------------------------------------------------------- the Main Quad: arcades, red tile roofs and the church front
STONE, STLT, STMD, STDK, PLUM, TILE, TILEL, TILED = '#ffd597', '#fff0cd', '#efb271', '#c97f52', '#5f2442', '#e4532f', '#ff8a55', '#ac3038'
def tiles(x0, x1, yt, yb, over=7, step=8.5):
    """A red roof slope seen from the front, with rows of round tiles."""
    s.path(pl([(x0, yt), (x1, yt), (x1 + over, yb), (x0 - over, yb)]), TILE); n = int((x1 - x0) / step); d = ''; m = (x0 + x1) / 2; f = (x1 - x0 + 2 * over) / (x1 - x0)
    for i in range(n + 1): a = x0 + (x1 - x0) * i / n; d += f'M{num(a)} {num(yt+2)}L{num(m+(a-m)*f)} {num(yb-1)}'
    s.path(d, stroke=TILED, sw=2.2); s.path(f'M{num(x0)} {num(yt)}H{num(x1)}', stroke=TILEL, sw=4.5); s.path(f'M{num(x0-over)} {num(yb)}H{num(x1+over)}', stroke=TILED, sw=3.5)
def arcade(x0, n, y, bay=41, lit=()):
    """n round arches on short columns, starting at x0, standing on y."""
    W = n * bay; s.rect(x0, y - 74, W, 74, STONE); s.rect(x0, y - 74, W, 7, STDK); s.rect(x0, y - 67, W, 5, STLT)
    for i in range(n):
        c = x0 + (i + .5) * bay; r = bay * .355
        s.path(f'M{num(c-r)} {num(y)}V{num(y-31)}a{num(r)} {num(r)} 0 0 1 {num(2*r)} 0V{num(y)}Z', '#ffb24d' if i in lit else PLUM)
        if i in lit: s.path(f'M{num(c+r*.2)} {num(y)}V{num(y-31-r*.9)}A{num(r)} {num(r)} 0 0 1 {num(c+r)} {num(y-31)}V{num(y)}Z', '#e07b35'); s.rect(c - 4, y - 24, 8, 24, PLUM, r=1)
        else: s.path(f'M{num(c-r)} {num(y)}V{num(y-31)}a{num(r)} {num(r)} 0 0 1 {num(r*.42)} {num(-r*.80)}V{num(y)}Z', '#8d4152')
        s.path(f'M{num(c-r-2.5)} {num(y-31)}a{num(r+2.5)} {num(r+2.5)} 0 0 1 {num(2*r+5)} 0', stroke=STLT, sw=5, cap='butt')
    for i in range(n + 1): c = x0 + i * bay; s.rect(c - 3.6, y - 29, 7.2, 27, STLT); s.rect(c + .8, y - 29, 2.8, 27, STMD); s.rect(c - 6, y - 33, 12, 5, '#fff8e6'); s.rect(c - 6, y - 4, 12, 4, STMD)
    tiles(x0 - 3, x0 + W + 3, y - 104, y - 73, 4)
def pavilion(x, y, w=150, h=122):
    """A taller corner block with a hipped roof, a round entry and two rows of windows; x = centre."""
    a, b = x - w / 2, x + w / 2; s.rect(a, y - h, w, h, STONE); s.rect(b - w * .16, y - h, w * .16, h, STMD)
    for j in range(3):
        for i in range(7): s.rect(a + 5 + i * 21 + (9 if j % 2 else 0), y - 20 - j * 34, 11, 4, '#f6c284', r=1)
    s.rect(a - 4, y - h * .52, w + 8, 5, STLT); s.rect(a - 5, y - h - 2, w + 10, 7, STDK); s.rect(a - 3, y - h + 5, w + 6, 4, STLT)
    s.path(pl([(a - 11, y - h - 1), (a + 26, y - h - 44), (b - 26, y - h - 44), (b + 11, y - h - 1)]), TILE); s.path(pl([(b - 26, y - h - 44), (b + 11, y - h - 1), (b - 20, y - h - 1), (b - 34, y - h - 44)]), TILED)
    s.path(''.join(f'M{num(a+26+i*9)} {num(y-h-42)}L{num(a-6+i*(w+4)/11)} {num(y-h-3)}' for i in range(11)), stroke=TILED, sw=2.2); s.path(f'M{num(a+26)} {num(y-h-44)}H{num(b-26)}', stroke=TILEL, sw=4.5); s.path(f'M{num(a-11)} {num(y-h)}H{num(b+11)}', stroke=TILED, sw=3.5)
    for i, c in enumerate((x - 50, x - 25, x, x + 25, x + 50)):
        g = i in (1, 4); s.path(f'M{num(c-7.5)} {num(y-h*.60)}V{num(y-h*.80)}a7.5 7.5 0 0 1 15 0V{num(y-h*.60)}Z', '#ffcf4a' if g else PLUM, STLT, 2.6); s.path(f'M{num(c)} {num(y-h*.60)}V{num(y-h*.86)}', stroke='#b5652f' if g else '#94506a', sw=1.4)
    for i, c in enumerate((x - 52, x + 52)): s.rect(c - 11, y - h * .42, 22, h * .27, STLT, r=2); s.rect(c - 8, y - h * .40, 7, h * .23, '#ffcf4a' if i else PLUM); s.rect(c + 1, y - h * .40, 7, h * .23, '#ffcf4a' if i else PLUM)
    s.path(f'M{num(x-24)} {num(y)}V{num(y-27)}a24 24 0 0 1 48 0V{num(y)}Z', STLT); s.path(f'M{num(x-17)} {num(y)}V{num(y-27)}a17 17 0 0 1 34 0V{num(y)}Z', PLUM); s.path(f'M{num(x-17)} {num(y)}V{num(y-27)}a17 17 0 0 1 9 -15V{num(y)}Z', '#8d4152')
def church(x, y, k=1):
    """Memorial Church: mosaic gable, one big round window, three deep arches. x = centre, y = steps. No cross."""
    Rm = random.Random(11); GOLD, GLASS = '#ffd257', '#27477f'
    with s.at(x, y, k):
        for m in (-1, 1):                     # roofs of the side chapels, behind
            s.path(pl([(m * 138, -74), (m * 206, -74), (m * 206, -112), (m * 138, -112)]), STMD); s.path(f'M{m*130} -112L{m*150} -168Q{m*196} -150 {m*216} -108Z', TILE if m < 0 else TILED); s.path(''.join(f'M{m*(152+i*7)} {-162+i*5}L{m*(140+i*15)} -112' for i in range(5)), stroke=TILED if m < 0 else '#8a2434', sw=2.2)
            for j in range(3): s.rect(m * (160 + j * 15) - 3, -104, 6, 16, PLUM, r=2)
        s.path('M-148 0V-184L0 -279L148 -184V0Z', STONE); s.path('M-148 -92V-184L0 -279L148 -184V-92Z', GOLD)
        cp = s.clip('<path d="M-141 -94V-181L0 -271L141 -181V-94Z"/>')
        s.raw(f'<g clip-path="{cp}">')        # the mosaic: gold sky, blue hills, palms and a meadow of glass tiles
        for c in ('#fff0a8', '#f5b335'): s.path(''.join(f'M{num(Rm.uniform(-118,118))} {num(Rm.uniform(-264,-196))}h3.5v3.5h-3.5z' for _ in range(44)), c)
        s.path('M-150 -176Q-110 -214 -72 -196Q-40 -222 -6 -204Q30 -230 64 -206Q104 -218 150 -176V-90H-150Z', '#4f8fd0'); s.path('M-150 -168Q-90 -196 -30 -182Q40 -202 150 -164V-90H-150Z', '#2f6fb3'); s.path('M-150 -160Q-70 -178 0 -168Q80 -182 150 -156V-90H-150Z', '#4fae6d')
        for px, ph in ((-58, 46), (-40, 56), (42, 54), (62, 42)):
            s.line(px, -172, px + 2, -172 - ph, '#8a4a34', 3); s.path(''.join(f'M{px+2} {-172-ph}q{num(math.cos(math.radians(a))*8)} {num(-math.sin(math.radians(a))*10-4)} {num(math.cos(math.radians(a))*16)} {num(-math.sin(math.radians(a))*9+5)}' for a in (10, 50, 90, 130, 170, 215, 325)), stroke='#1f7a4c', sw=3)
        cols = ('#ff6f91', '#ffffff', '#ff8a3d', '#8f4bea', '#ffe14d', '#24b6d9', '#d7345a', '#ffd0a6')
        d = {c: '' for c in cols}
        for j in range(9):
            for i in range(34):
                if Rm.random() < .84: d[Rm.choice(cols)] += f'M{num(-140+i*8.4+(4 if j%2 else 0)+Rm.uniform(-1.5,1.5))} {num(-160+j*8+Rm.uniform(-1.5,1.5))}h4.6v4.6h-4.6z'
        for c, q in d.items(): s.path(q, c)
        s.raw('</g>')
        # carved hood over the windows
        s.path('M-114 -100V-148A34 26 0 0 1 -62 -158A62 62 0 0 1 62 -158A34 26 0 0 1 114 -148V-100Z', STLT); s.path('M-106 -100V-143A28 22 0 0 1 -58 -150H58A28 22 0 0 1 106 -143V-100Z', STONE)
        s.path('M-54 -148a54 54 0 0 1 108 0M-104 -146a22 18 0 0 1 38 -8M104 -146a22 18 0 0 0 -38 -8', stroke=STMD, sw=3, dash='1 7'); s.path('M-46 -100V-148a46 46 0 0 1 92 0V-100Z', STMD); s.path('M-40 -148a40 40 0 0 1 80 0', stroke=STLT, sw=4, dash='3 3', cap='butt'); s.path('M-31 -101V-146a31 31 0 0 1 62 0V-101Z', GLASS)
        s.circle(0, -150, 12.5, '#ffcf4a'); s.circle(0, -150, 6, '#ff6f91')
        for a in range(0, 360, 45): s.circle(math.cos(math.radians(a)) * 20, -148 + math.sin(math.radians(a)) * 20, 4.2, ('#24b6d9', '#ff8a3d', '#5fe08a', '#ffe14d')[a // 45 % 4])
        for i in range(3): s.rect(-27 + i * 19, -124, 15, 20, ('#ff8a3d', '#ffcf4a', '#5fc6e8')[i], r=1.5)
        s.path('M-31 -126H31M-11 -178V-101M11 -178V-101', stroke='#16294f', sw=1.8)
        for m in (-1, 1):
            for i in range(3): c = m * (62 + i * 16.5); s.path(f'M{num(c-5)} -101V-138a5 5 0 0 1 10 0V-101Z', GLASS); s.path(f'M{num(c-2.5)} -104V-136a2.5 2.5 0 0 1 5 0V-104Z', ('#5fc6e8', '#ffcf4a', '#ff8a9e')[i]); s.rect(c + 6.3, -141, 4, 41, STLT)
        s.rect(-116, -101, 232, 13, STLT); s.path('M-98 -98H-60M-24 -98H24M60 -98H98', stroke=GOLD, sw=5, cap='butt'); s.rect(-151, -90, 302, 6, STDK); s.rect(-151, -84, 302, 4, STLT); s.path(''.join(f'M{-146+i*10} -80a4 4 0 0 0 8 0Z' for i in range(30)), STDK)
        # lower wall: gold vines, three arches
        s.rect(-145, -76, 290, 76, GOLD); s.path(''.join(f'M{-137+i*16.2:.1f} -58c-4 -12 10 -14 9 -5c-1 6 -7 4 -5 0' for i in range(17)) + ''.join(f'M{m*133-5} {v}c-4 -10 11 -12 10 -3c-1 6 -7 4 -5 0' for m in (-1, 1) for v in (-44, -30)), stroke='#2f8f6b', sw=2.2)
        for c, o in (('#e8455f', 0), ('#3a6ff7', 1), ('#ffffff', 2)): s.path(''.join(f'M{-129+i*16.2:.1f} -69h0' for i in range(o, 16, 3)) + ''.join(f'M{m*(124+o*8)} {v}h0' for m in (-1, 1) for v in (-37, -24)), stroke=c, sw=4)
        s.rect(-148, -22, 34, 22, STONE); s.rect(114, -22, 34, 22, STONE); s.path('M-146 -11H-116M116 -11H146M-131 -22V-11M131 -22V-11', stroke=STMD, sw=1.5)
        for c, r in ((-76, 38), (76, 38), (0, 42)): s.path(f'M{c-r} 0V{-r+12}a{r} {r} 0 0 1 {2*r} 0V0Z', STMD); s.path(f'M{c-r+3} {-r+13}a{r-3} {r-3} 0 0 1 {2*r-6} 0', stroke=STLT, sw=5, cap='butt'); s.path(f'M{c-r+10} {-r+13}a{r-10} {r-10} 0 0 1 {2*r-20} 0', stroke=STLT, sw=3, dash='2.5 2.5', cap='butt'); q = r - 19; s.path(f'M{c-q} 0V{-30}a{q} {q} 0 0 1 {2*q} 0V0Z', PLUM); s.path(f'M{c-q*.5} 0V-26a{q*.5} {q*.5} 0 0 1 {q} 0V0Z', '#ffb24d'); s.path(f'M{c} 0V{-24-q*.5:.1f}', stroke='#b5652f', sw=1.8)
        for c in (-114, -38, 38, 114):
            for v in (-6, 0, 6): s.rect(c + v - 2.2, -26, 4.4, 26, '#fff8e6' if v < 1 else STMD)
            s.rect(c - 10, -31, 20, 6, STLT); s.rect(c - 10, -4, 20, 4, STMD)
        # red tiled gable edge with a round finial
        s.path('M-160 -178L0 -281L160 -178', stroke=TILED, sw=15); s.path('M-161 -181L0 -285L161 -181', stroke=TILE, sw=10); s.path('M-158 -187L0 -289', stroke=TILEL, sw=3.5); s.path('M-152 -180h13v-11h-13zM139 -180h13v-11h-13z', STLT); s.path('M-152 -180h13v-3h-13zM139 -180h13v-3h-13z', STMD)
        s.circle(0, -296, 10, STLT); s.circle(0, -296, 4.5, STDK)

# ---------------------------------------------------------------- Chip on a cruiser bike, riding toward us
def rider(x, y, k=1, lean=0, size=250):
    """x,y = where the front tyre touches the road. The bike is a small 3D model: u forward, v to the right, w up (metres), turned 30 degrees."""
    S, th, ph = 250, math.radians(30), math.radians(16)
    def B(u_, v, w): return (-u_ * S * math.sin(th) + v * S * math.cos(th), u_ * S * math.cos(th) * math.sin(ph) + v * S * math.sin(th) * math.sin(ph) - w * S * math.cos(ph))
    def curve(P3, col, sw): s.path(sm([B(*q) for q in P3], False), stroke=col, sw=sw)
    def ring(u0, r, col, sw, a0=0, a1=360, w0=.33):
        n = 24 if a1 - a0 == 360 else 12; s.path(sm([B(u0 + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), 0, w0 + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n if a1 - a0 == 360 else n + 1)], a1 - a0 == 360), stroke=col, sw=sw)
    FR, FRD, FRL, TYRE, METAL, METD = '#ffe14d', '#e79a1c', '#fff7c4', '#3a1f45', '#f4efff', '#a596cf'
    def wheel(u0):
        s.path(pl([B(u0 + .30 * math.cos(a * math.pi / 12), 0, .33 + .30 * math.sin(a * math.pi / 12)) for a in range(24)]), '#5d3a66', opacity=.55)
        for a in range(0, 180, 20): c, d = math.cos(math.radians(a)) * .28, math.sin(math.radians(a)) * .28; s.line(*B(u0 - c, 0, .33 - d), *B(u0 + c, 0, .33 + d), METAL, 2.4)
        ring(u0, .29, METD, 5); ring(u0, .33, TYRE, 19); ring(u0, .335, '#6b4470', 4, 100, 250); ring(u0, .272, '#fff0d6', 6)
    kc = size / 200; cx, cy = 34, -356; col = s.c.a; armc = darken(col, .12)
    with s.at(x, y, k, lean):
        s.path('M-64 4C-40 -14 60 -50 210 -40C260 -34 250 2 180 14C90 28 -80 24 -64 4Z', NIGHT, opacity=.30)
        # back wheel, mudguard, frame
        wheel(-.95); ring(-.95, .385, FRD, 20, 20, 196); ring(-.95, .392, FR, 11, 26, 192)
        for v in (-.05, .05): curve([(-.46, v, .30), (-.95, v, .33)], FRD, 10); curve([(-.62, v, .66), (-.95, v, .33)], FRD, 9)
        curve([(-.46, 0, .30), (-.62, 0, .72)], FRD, 15); curve([(-.12, 0, .66), (-.30, 0, .46), (-.46, 0, .33), (-.70, 0, .40)], FRD, 18); curve([(-.12, .02, .68), (-.30, .02, .48), (-.46, .02, .35), (-.70, .02, .42)], FR, 10)
        s.circle(*B(-.46, .06, .30), 21, METD); s.circle(*B(-.46, .06, .30), 13, METAL); pd = [B(-.40, -.62, .17), B(-.55, .36, .50)]
        s.line(*B(-.46, -.1, .30), *B(-.40, -.44, .16), METD, 9); s.line(*B(-.46, .1, .30), *B(-.55, .26, .50), METD, 9)
        # legs, sneakers on the pedals
        def sneaker(px, py, rot):
            with s.at(px, py, 1, rot):
                s.rect(-37, 0, 74, 12, TYRE, r=5); s.rect(-37, 0, 74, 4, '#8d6a9c', r=2)
                s.path('M-28 -8C-31 -38 -20 -52 0 -52C20 -52 31 -38 28 -8Z', s.c.d); s.path('M8 -51C24 -48 30 -34 28 -8H12C16 -24 14 -40 8 -51Z', darken(s.c.d, .28)); s.path('M-29 -6C-27 -28 27 -28 29 -6Z', '#ffffff'); s.path('M10 -21C22 -18 28 -14 29 -6H14Z', '#d9d3ee')
                s.path('M-11 -31L11 -28M-10 -39L10 -36', stroke='#ffffff', sw=4.5); s.rect(-31, -8, 62, 11, '#fff7e4', r=5); s.rect(-31, -2, 62, 4, '#ff7a59', r=2)
        for (hx, kx, ky), q, r in (((-50, -112, 176), pd[0], -6), ((46, 108, 146), pd[1], 6)):
            s.path(f'M{cx+hx} {cy+112}Q{cx+kx} {cy+ky} {num(q[0])} {num(q[1]-46)}', stroke=armc, sw=17 * kc); sneaker(q[0], q[1], r)
        s.ellipse(cx + 6, cy + 128, 62, 15, TYRE)
        # Chip, without the standing legs that the kit draws
        keep, s.out = s.out, []; s.chip(cx, cy, size, mood='joy', arms=False, shadow=False, look=(-2, 2)); body = s.out; s.out = keep
        s.out += body[:1] + body[next(i for i, q in enumerate(body) if '#f3d27a' in q):]
        with s.at(cx, cy, kc):                # helmet
            s.path('M-103 -74C-110 -138 -66 -170 0 -170C66 -170 110 -138 103 -74C62 -93 -62 -93 -103 -74Z', '#ffffff'); s.path('M30 -167C84 -160 109 -128 103 -74C92 -80 76 -84 58 -87C70 -122 60 -150 30 -167Z', '#d5caf0')
            for a_, b_, c_ in ((-76, -112, -38), (-42, -126, -19), (0, -131, 0), (42, -126, 19), (76, -112, 38)):
                with s.at(a_, b_, 1, c_): q = 31 if abs(a_) < 60 else 23; s.path(f'M-8 {q}C-11 {-q*.2:.1f} -7 {-q} 0 {-q}C7 {-q} 11 {-q*.2:.1f} 8 {q}Q0 {q+7} -8 {q}Z', '#ff5f6d' if a_ < 60 else '#d23f5c'); s.path(f'M-3.5 {q-2}C-6 0 -4 {-q+7} 0 {-q+7}C2 {-q+7} 1 0 1.5 {q}Q-1 {q+1} -3.5 {q-2}Z', '#a32a4a')
            s.path('M-103 -74C-62 -93 62 -93 103 -74L101 -60C62 -79 -62 -79 -101 -60Z', '#ff5f6d'); s.path('M58 -87C76 -84 92 -80 103 -74L101 -60C90 -66 75 -70 60 -73Z', '#d23f5c')
        # fork, front wheel, mudguard, lamp
        curve([(-.10, 0, .98), (-.10, 0, .74)], FRD, 17)
        s.line(*B(-.09, .075, .74), *B(0, .075, .33), FRD, 10); wheel(0); s.line(*B(-.09, -.075, .74), *B(0, -.075, .33), FR, 10); s.circle(*B(0, -.08, .33), 9, METAL); s.circle(*B(0, -.08, .33), 4, METD)
        ring(0, .392, FRD, 25, 50, 190); ring(0, .398, FR, 17, 51, 186); ring(0, .404, FRL, 4, 62, 140)
        # handlebar, arms, gloves
        bar = [(-.24, -.92, 1.07), (-.14, -.70, 1.13), (-.10, -.38, 1.12), (-.09, 0, 1.075), (-.10, .36, 1.12), (-.14, .64, 1.13), (-.24, .84, 1.07)]
        gl, gr = B(*bar[0]), B(*bar[-1])
        for sx, bx, by, q in ((-96, -186, 92, gl), (96, 182, 84, gr)): s.path(f'M{cx+sx*kc:.1f} {cy+22*kc:.1f}Q{cx+bx*kc:.1f} {cy+by*kc:.1f} {num(q[0])} {num(q[1])}', stroke=armc, sw=17 * kc)
        curve([(-.09, 0, 1.08), (-.09, 0, .96)], METD, 15); curve(bar, METD, 14); curve([(u_, v, w + .012) for u_, v, w in bar], METAL, 7)
        for i, j in ((0, 1), (-1, -2)): p0, p1 = B(*bar[i]), B(*bar[j]); s.line(p0[0], p0[1], p0[0] + (p1[0] - p0[0]) * .62, p0[1] + (p1[1] - p0[1]) * .62 - 4, '#8a3f5c', 20)
        for q, m in ((gl, 1), (gr, -1)): s.glove(q[0] + m * 14, q[1] - 5, size)
        q = B(-.10, .40, 1.17); s.rect(q[0] - 13, q[1] + 3, 26, 5, METD, r=2); s.path(f'M{num(q[0]-12)} {num(q[1]+4)}a12 12 0 0 1 24 0Z', '#ff5f6d'); s.path(f'M{num(q[0]-6)} {num(q[1]-1)}a8 8 0 0 1 5 -4', stroke='#ffd0d0', sw=3); s.circle(q[0], q[1] - 9, 3, METAL)
        # wicker basket full of tangerines
        a, b, c, d = B(.30, -.32, .98), B(.30, .32, .98), B(.28, .27, .73), B(.28, -.27, .73); e, f = B(-.04, .32, .98), B(-.02, .27, .73)
        g = B(-.04, -.32, .98); s.path(pl([g, e, b, a]), '#8a4a2c')
        for ox, oy, r in ((-60, -14, 21), (-22, -24, 23), (20, -20, 23), (58, -6, 21), (-40, -2, 22), (2, 0, 23), (42, 8, 21)):
            X, Y = (a[0] + b[0]) / 2 + 9 + ox, (a[1] + b[1]) / 2 - 8 + oy; s.circle(X, Y, r, '#ff8a1f'); s.path(f'M{num(X+r*.1)} {num(Y-r*.99)}A{r} {r} 0 0 1 {num(X-r*.2)} {num(Y+r*.98)}A{r*1.3} {r*1.3} 0 0 0 {num(X+r*.1)} {num(Y-r*.99)}Z', '#e0601c'); s.circle(X - r * .35, Y - r * .38, r * .17, '#ffd08a')
        for ox, oy, rt in ((-22, -46, -20), (16, -42, 20), (-62, -34, -40), (60, -26, 30)): 
            with s.at((a[0] + b[0]) / 2 + 9 + ox, (a[1] + b[1]) / 2 - 8 + oy, 1, rt): s.path('M0 6Q-16 -4 -14 -20Q2 -16 0 6Z', '#3fae5a'); s.path('M0 6Q14 -8 26 -6Q18 10 0 6Z', '#1f7a4c')
        s.path(pl([a, b, c, d]), '#e9a95b'); s.path(pl([b, e, f, c]), '#b8703a')
        L = lambda p_, q_, t: (p_[0] + (q_[0] - p_[0]) * t, p_[1] + (q_[1] - p_[1]) * t)
        for j in range(5):
            t0 = .16 + j * .18; p0, p1, p2 = L(a, d, t0), L(b, c, t0), L(e, f, t0); s.path(pl([p0, p1, p2], False), stroke='#c07a3c', sw=3)
            for i in range(9): q = L(p0, p1, (i + (.5 if j % 2 else .1)) / 9); s.line(q[0], q[1] - 4, q[0] + 7, q[1] - 3.5, '#ffd08a', 4)
        s.path(pl([d, a, b, c, d]), stroke='#b06a34', sw=5); s.path(pl([a, b, e], False), stroke='#ffd9a0', sw=9); s.path(pl([d, c, f], False), stroke='#8f5228', sw=6)
        q = B(.36, 0, .655); s.circle(q[0], q[1], 17, METD); s.circle(q[0] - 1.5, q[1] - 1, 13.5, '#fff6c8'); s.circle(q[0] - 5, q[1] - 5, 4, '#ffffff')

# ---------------------------------------------------------------- animals of the foothills
def limb(P, W, c):
    """A leg: tapered, with round joints."""
    for (a, b), (w0, w1) in zip(zip(P, P[1:]), zip(W, W[1:])):
        h = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; nx, ny = -(b[1] - a[1]) / h, (b[0] - a[0]) / h; s.path(pl([(a[0] + nx * w0 / 2, a[1] + ny * w0 / 2), (b[0] + nx * w1 / 2, b[1] + ny * w1 / 2), (b[0] - nx * w1 / 2, b[1] - ny * w1 / 2), (a[0] - nx * w0 / 2, a[1] - ny * w0 / 2)]), c)
    for (x, y), w in zip(P[1:-1], W[1:-1]): s.circle(x, y, w / 2, c)
def coyote(x, y, k=1, flip=False):
    """Trotting to the right; x,y = ground under the body. About 330 long and 215 tall. Meant to stand in tall grass, so it has no shadow."""
    c, sad, leg, legd, crm, blk = '#c39a8c', '#7a5a72', '#b77c69', '#94524c', '#fff0da', '#3a2140'
    with s.at(x, y, k, 0, flip):
        for P, W in (([(50, -92), (46, -52), (22, -30), (20, -12)], (30, 14, 10, 9)), ([(-52, -96), (-24, -58), (-44, -30), (-26, -2)], (40, 18, 10, 9))): limb(P, W, legd)
        s.path(sm(taper([(-78, -112), (-112, -92), (-140, -54), (-172, -34)], (18, 34, 40, 6))), c); s.path(sm(taper([(-84, -116), (-116, -100), (-144, -64), (-166, -42)], (8, 14, 16, 2))), sad)
        s.path(cusp([(-158, -58), (-146, -44), (-150, -28)], [(-150, -28), (-158, -8), (-172, 6)], [(-172, 6), (-180, -32), (-158, -58)]), blk)
        s.path(sm([(-88, -112), (-70, -128), (-20, -128), (34, -134), (66, -146), (92, -128), (92, -96), (74, -70), (40, -62), (0, -66), (-34, -76), (-62, -72), (-84, -88)]), c)
        s.path(cusp([(-86, -114), (-68, -129), (-20, -129), (34, -135), (74, -152), (92, -160)], [(92, -160), (78, -128), (70, -112)], [(70, -112), (62, -118), (52, -106)], [(52, -106), (40, -114), (24, -104)], [(24, -104), (8, -114), (-10, -104)], [(-10, -104), (-26, -112), (-42, -100)], [(-42, -100), (-60, -106), (-86, -114)]), sad)
        s.path(cusp([(92, -122), (84, -86), (64, -66), (30, -60), (-6, -64)], [(-6, -64), (24, -76), (50, -86)], [(50, -86), (54, -96), (66, -96)], [(66, -96), (70, -116), (80, -132)], [(80, -132), (92, -122)]), crm)
        for P, W in (([(66, -78), (80, -50), (92, -28), (108, -3)], (24, 16, 12, 10)), ([(-52, -72), (-46, -60), (-82, -38), (-97, -14)], (30, 24, 13, 10))): limb(P, W, leg)          # no paws: the grass hides them
        s.path(sm([(38, -108), (62, -118), (86, -104), (90, -78), (88, -54), (74, -46), (62, -58), (46, -82)]), c); s.path(sm([(-88, -108), (-60, -116), (-34, -100), (-28, -76), (-34, -56), (-52, -50), (-62, -64), (-82, -86)]), c); s.path('M-32 -98Q-22 -74 -36 -54M88 -100Q95 -78 88 -56', stroke='#a27a78', sw=3.5)
        # neck, head, ears
        s.path(sm([(48, -120), (66, -150), (92, -176), (126, -178), (132, -152), (112, -124), (88, -104), (62, -100)]), c); s.path(cusp([(126, -150), (112, -120), (88, -100)], [(88, -100), (92, -114), (84, -118)], [(84, -118), (96, -130), (96, -142)], [(96, -142), (112, -148), (126, -150)]), crm)
        s.path('M94 -172C88 -194 92 -212 102 -222C112 -210 118 -194 117 -176Z', sad); s.path('M112 -174C112 -196 120 -212 132 -218C138 -204 138 -188 132 -170Z', c); s.path('M118 -176C119 -192 124 -202 130 -208C133 -198 132 -186 128 -174Z', '#f2b8a4')
        s.path(sm([(90, -160), (98, -180), (120, -186), (138, -176), (152, -164), (182, -156), (188, -148), (180, -141), (150, -138), (124, -140), (102, -144)]), c); s.path(cusp([(188, -147), (178, -140), (150, -137), (122, -139), (108, -146)], [(108, -146), (122, -154), (140, -150)], [(140, -150), (160, -150), (188, -147)]), crm)
        s.path('M98 -180Q120 -190 138 -176L150 -166Q128 -172 98 -176Z', sad); s.path('M178 -158q13 1 12 11q-9 3 -15 -3Z', blk); s.path('M144 -147Q152 -138 178 -144', stroke='#8a5a62', sw=2.6)
        s.ellipse(130, -166, 6.2, 7, NIGHT); s.circle(127.8, -168.8, 2.4, '#ffffff'); s.circle(132, -163, 1.2, '#ffffff'); s.path('M118 -178q8 -6 17 -2', stroke=blk, sw=3)

def acorn(x, y, r, rot=0, k=1):
    """x,y = middle; r = half width; cap at the top."""
    with s.at(x, y, r / 10, rot): s.path('M-9.5 -3C-10 8 -4 14 0 18C4 14 10 8 9.5 -3Z', '#c9762f'); s.path('M2 -3H9.5C10 8 4 14 0 18C4 10 4 4 2 -3Z', '#94502a'); s.path('M-6 0Q-6 6 -3 10', stroke='#ffcf8a', sw=2.4); s.path('M-12 -2C-12 -13 12 -13 12 -2Q0 3 -12 -2Z', '#7a4a34'); s.path('M-12 -2C-12 -13 12 -13 12 -2M-8 -6Q0 -10 8 -6', stroke='#a87050', sw=1.8); s.rect(-1.6, -15, 3.2, 6, '#5b3040', r=1.5)
def woodpecker(x, y, k=1, rot=0):
    """Acorn woodpecker clinging to a trunk on its right, an acorn in its bill. x,y = middle of the body; about 250 tall."""
    blk, blu, wh, red, yel = '#1c1536', '#3c3a78', '#fffaf0', '#f0323c', '#ffe39a'
    with s.at(x, y, k, rot):
        s.path(cusp([(-20, 62), (-4, 104), (24, 150)], [(24, 150), (27, 120), (22, 70)], [(22, 70), (0, 56), (-20, 62)]), blk); s.path(cusp([(-6, 66), (14, 110), (35, 142)], [(35, 142), (34, 104), (24, 62)], [(24, 62), (8, 58), (-6, 66)]), blu); s.path('M2 74L27 140M12 70L31 134', stroke=blk, sw=2.4)
        # white belly with streaks, black back
        s.path(sm([(-14, -58), (14, -62), (36, -34), (42, 4), (36, 44), (18, 76), (-8, 74), (-20, 30)]), wh); s.path('M14 -40q10 6 14 18M20 -20q10 8 12 22M10 -24q9 6 13 16M22 4q8 8 8 20M12 0q8 6 10 18M20 30q6 6 5 16', stroke=blk, sw=4)
        s.path(cusp([(-12, -66), (-40, -36), (-50, 6), (-42, 48), (-22, 84), (-4, 100)], [(-4, 100), (0, 60), (2, 16), (0, -28), (2, -60)], [(2, -60), (-12, -66)]), blk)
        s.path(cusp([(-38, -24), (-48, 10), (-40, 50), (-22, 82), (-10, 92)], [(-10, 92), (-16, 50), (-18, 10), (-24, -22)], [(-24, -22), (-38, -24)]), blu); s.path('M-40 6L-20 82M-34 -10L-19 58M-30 -18L-20 26', stroke=blk, sw=3); s.path(cusp([(-21, 36), (-10, 58), (-9, 84)], [(-9, 84), (-3, 58), (-7, 34)], [(-7, 34), (-21, 36)]), wh)
        # head: red cap, white face, black mask, pale eye
        s.path(sm([(-32, -78), (-34, -104), (-16, -128), (14, -132), (34, -116), (38, -94), (28, -72), (4, -58), (-18, -62)]), blk); s.path(cusp([(-34, -92), (-30, -116), (-8, -135), (16, -134)], [(16, -134), (12, -122), (-6, -114), (-20, -94), (-26, -78)], [(-26, -78), (-34, -92)]), red); s.path('M-28 -108Q-20 -124 -4 -129', stroke='#ff8a86', sw=4)
        s.path(cusp([(14, -134), (30, -124), (37, -110)], [(37, -110), (28, -106), (20, -112), (10, -122)], [(10, -122), (14, -134)]), wh); s.path(cusp([(20, -112), (14, -100), (18, -86), (28, -78)], [(28, -78), (24, -66), (6, -56), (-12, -60)], [(-12, -60), (0, -72), (4, -90), (8, -108), (12, -118)], [(12, -118), (20, -112)]), wh); s.path(cusp([(22, -70), (12, -58), (-8, -58)], [(-8, -58), (6, -66), (18, -76)], [(18, -76), (22, -70)]), yel)
        s.circle(8, -106, 11, blk); s.circle(9, -107, 8, '#fff3d0'); s.circle(11, -107, 4.6, blk); s.circle(9.5, -109, 1.6, '#ffffff')
        s.path('M34 -108L74 -101L34 -92Z', '#6b628c'); s.path('M34 -100L74 -101L34 -92Z', '#463f66'); acorn(80, -101, 13, -96)
        for v in (20, 44): s.path(f'M30 {v}L52 {v-6}M52 {v-6}l19 -13M52 {v-6}l24 -3M52 {v-6}l20 9', stroke='#8f83ad', sw=5.5); s.path(f'M71 {v-19}l6 1M76 {v-9}l5 3M72 {v+3}l5 3', stroke='#5b4f78', sw=3.5)

def oak_trunk():
    """The granary tree: an old oak at the right edge, its bark drilled full of holes, an acorn in each."""
    lit, mid, sh, cut = '#c08a72', '#94605e', '#64394f', '#472640'
    L = [(1484, 2210), (1520, 2150), (1548, 2060), (1562, 1960), (1562, 1850), (1558, 1740), (1556, 1640), (1548, 1560), (1524, 1490), (1484, 1420), (1440, 1376)]
    s.path(pl(spline(L, 6) + [(1452, 1352), (1512, 1386), (1580, 1450), (1612, 1420), (1636, 1300), (1712, 1300), (1712, 2210)]), mid)
    s.path(pl(spline(L, 6) + [(1450, 1364), (1500, 1408), (1546, 1478), (1576, 1560), (1586, 1700), (1590, 1850), (1588, 1980), (1574, 2080), (1546, 2160), (1524, 2210)]), lit)
    s.path(sm([(1712, 1400), (1684, 1500), (1670, 1640), (1678, 1800), (1670, 1960), (1682, 2100), (1700, 2215), (1720, 2215), (1720, 1400)]), sh)
    q = random.Random(4)
    for x, y0, y1, w in ((1610, 1480, 1600, 9), (1632, 1540, 1660, 9), (1600, 1590, 1660, 7), (1660, 1440, 1570, 8), (1610, 1980, 2090, 10), (1642, 2010, 2150, 11), (1584, 2070, 2180, 9), (1666, 1960, 2060, 8), (1614, 2120, 2204, 9), (1560, 2130, 2204, 7)):
        s.path(pl(taper([(x, y0), (x + q.uniform(-10, 10), (y0 + y1) / 2), (x + q.uniform(-7, 7), y1)], (1, w, 1), 5)), cut)
    for x, y0, y1 in ((1622, 1500, 1590), (1590, 1980, 2060), (1652, 2060, 2160)): s.path(pl(taper([(x, y0), (x + 5, (y0 + y1) / 2), (x, y1)], (1, 5, 1), 5)), lit)
    for j in range(13):                       # rows of stored acorns, a few holes still empty
        for i in range(4):
            x, y = 1586 + i * 24 + (12 if j % 2 else 0) + q.uniform(-3, 3), 1680 + j * 25 + q.uniform(-3, 3)
            if x > 1674: continue
            s.ellipse(x, y, 9.8, 11, cut)
            if q.random() < .86: s.ellipse(x, y + 1, 7.4, 8.6, q.choice(('#e39a4c', '#c9762f', '#d98838'))); s.path(f'M{num(x-7.2)} {num(y+2)}a7.4 8.6 0 0 0 14.4 0q-7 6 -14.4 0Z', '#8d4a2a'); s.ellipse(x, y - 2.2, 3.6, 3, '#ffd9a0')
def sprig():
    s.path(''.join(f'M0 0C{num(math.cos(a-.6)*L*.55)} {num(math.sin(a-.6)*L*.55)} {num(math.cos(a-.22)*L)} {num(math.sin(a-.22)*L)} {num(math.cos(a)*L)} {num(math.sin(a)*L)}C{num(math.cos(a+.30)*L*.9)} {num(math.sin(a+.30)*L*.9)} {num(math.cos(a+.7)*L*.5)} {num(math.sin(a+.7)*L*.5)} 0 0Z' for a, L in ((-2.7, 19), (-2.0, 22), (-1.25, 23), (-.5, 21), (.25, 18), (2.9, 16))), 'currentColor')
def canopy(C, n, seed=3, cols=('#134c4f', '#1b6a58', '#46a868'), inner=('#2f8f62', '#5fbf6a', '#a9d85c', '#2f8f62'), z=1):
    """Leafy masses with evening light on the upper left. C = [(x, y, rx, ry)], cols = shade, middle, light, z = leaf size."""
    q = random.Random(seed); lf = {}
    for dx, dy, f, c in ((0, 0, 1, cols[0]), (-7 * z, -9 * z, .84, cols[1])): s.path(''.join(f'M{num(x+dx-rx*f)} {num(y+dy)}a{num(rx*f)} {num(ry*f)} 0 1 1 {num(2*rx*f)} 0a{num(rx*f)} {num(ry*f)} 0 1 1 {num(-2*rx*f)} 0z' for x, y, rx, ry in C), c)
    def leaf(c, x, y, k, rot): s.raw(f'<use href="#ostan-sprig" color="{c}" transform="translate({num(x)} {num(y)}) rotate({rot:.0f}) scale({k*z:.2f})"/>')
    for x, y, rx, ry in C:
        for i in range(n):
            a = 2 * math.pi * (i + q.uniform(-.3, .3)) / n; r = q.uniform(.86, 1.02); up = -math.sin(a) - .5 * math.cos(a)
            leaf(cols[0] if up < -.25 else cols[1] if up < .45 else cols[2], x + math.cos(a) * rx * r, y + math.sin(a) * ry * r, q.uniform(.9, 1.25), math.degrees(a) + 90 + q.uniform(-25, 25))
        for i in range(n // 2): a = q.uniform(2.6, 5.2); r = q.uniform(.25, .72); leaf(q.choice(inner), x + math.cos(a) * rx * r, y + math.sin(a) * ry * r, q.uniform(.7, 1.0), q.uniform(-60, 60))

# ---------------------------------------------------------------- people, plants
def person(x, y, h, top, legs, skin, hair, pose='stand', flip=False):
    """A tiny figure standing at x,y."""
    with s.at(x, y, h / 40, 0, flip):
        s.ellipse(5, 0, 11, 2.4, NIGHT, opacity=.22)
        if pose == 'sit': s.path('M-3 -4L12 -5L13 0', stroke=legs, sw=5); s.rect(-7, -18, 11, 16, top, r=5); s.path('M1 -13L8 -8', stroke=skin, sw=3); s.circle(-1, -23, 5.2, skin); s.path('M-7 -22a6 6 0 0 1 11 -4q-6 0 -7 3Z', hair); return
        a, b = {'stand': (-3, 3), 'walk': (-7, 7), 'throw': (-8, 6)}[pose]; s.path(f'M-2 -16L{a} 0M2 -16L{b} 0', stroke=legs, sw=4.6); s.rect(-6.5, -30, 13, 16, top, r=5)
        s.path({'stand': 'M-5 -27L-9 -17M5 -27L9 -17', 'walk': 'M-5 -27L-10 -19M5 -27L10 -20', 'throw': 'M-5 -27L-12 -22M5 -27L15 -34'}[pose], stroke=skin, sw=3.2)
        s.circle(0, -35, 5.4, skin); s.path('M-5.6 -34a5.6 5.6 0 0 1 11.2 -2q-6 1 -8 -1q-1 3 -3.2 3Z', hair)
def jacaranda(x, y):
    """A violet flowering tree with fallen petals on the lawn. x,y = foot; about 180 wide and 190 tall."""
    with s.at(x, y):
        s.ellipse(24, 2, 78, 8, NIGHT, opacity=.2); s.path(''.join(f'M{a} {b}h0' for a, b in ((-62, 4), (-44, 8), (-30, 1), (-14, 9), (6, 5), (22, 10), (38, 3), (54, 7), (72, 4), (88, 8), (-76, 7))), stroke='#c9a8ff', sw=5)
        s.path('M-8 2C-4 -30 -6 -50 -38 -88L-28 -94C-12 -74 -2 -64 1 -56C8 -72 24 -84 42 -98L50 -90C24 -64 10 -34 12 2Z', '#7a4654'); s.path('M4 2C6 -30 14 -60 50 -90L42 -98C28 -88 12 -72 6 -58Z', '#57303f')
        canopy([(-56, -98, 36, 26), (58, -98, 36, 25), (2, -96, 40, 25), (-26, -130, 38, 28), (28, -134, 40, 28)], 9, 8, ('#5a38b8', '#7a4fd8', '#a37cf2'), ('#8f63e6', '#b592fa', '#d8c2ff'), .62)
def cyclist(x, y, h, top, helmet, skin, pack):
    """A rider seen from behind, going up the avenue."""
    with s.at(x, y, h / 60):
        s.ellipse(10, 1, 20, 3, NIGHT, opacity=.28); s.rect(-2.5, -21, 5, 21, '#3a1f45', r=2.5); s.rect(-3.5, -26, 7, 8, '#ff5f6d', r=2); s.path('M-7 -30L-9 -14L-6 -9M7 -30L9 -18L7 -14', stroke='#3b3f8a', sw=5.5); s.path('M-10 -46L-17 -35M10 -46L17 -35', stroke=top, sw=5); s.path('M-19 -34H19', stroke='#f4efff', sw=2.6)
        s.rect(-10, -50, 20, 24, top, r=7); s.rect(-7, -48, 14, 18, pack, r=5); s.rect(-4.5, -40, 9, 7, lighten(pack, .3), r=2); s.circle(0, -55, 6.5, skin); s.path('M-8.5 -54C-9 -66 9 -66 8.5 -54Z', helmet); s.path('M-3 -55V-62M3 -55V-62', stroke=darken(helmet, .3), sw=1.8)
def meadow(y, h, w, col, seed, lean=14):
    """One band of dry grass on both sides of the road; everything below its bladed edge is filled."""
    q = random.Random(seed); xl = lambda v: 900 - 322 * (v - 1500) / 600
    for x0, x1, e in ((-14, xl(y), 1), (1800 - xl(y), 1714, -1)):
        S = [('M', x0, y)]; x = x0
        while x < x1 - w * .6:
            z = h * q.uniform(.45, 1.1); l = q.uniform(-lean * .7, lean); g = min(w * q.uniform(.7, 1.25), x1 - x); S += [('Q', x + l * .15, y - z * .55, x + l + g * .4, y - z), ('Q', x + l * .3 + g * .75, y - z * .45, x + g, y + q.uniform(-3, 3))]; x += g
        S += [('L', x1, y), ('L', xl(2206), 2206), ('L', -14, 2206), 'Z'] if e > 0 else [('L', 1714, y), ('L', 1714, 2206), ('L', 1800 - xl(2206), 2206), 'Z']
        s.path(rp(S), col)
def tuft(x, y, k, cols, seed=0, n=9):
    q = random.Random(f'{x}{y}{seed}')
    for i in range(n):
        a = -58 + 116 * i / (n - 1) + q.uniform(-7, 7); h = 74 * k * q.uniform(.7, 1.1) * (1 - abs(a) / 190); ex, ey = x + math.sin(math.radians(a)) * h, y - math.cos(math.radians(a)) * h; bx = x + (i - n / 2) * 2.2 * k
        s.path(rp([('M', bx - 3.2 * k, y), ('Q', bx + (ex - bx) * .25 - 2 * k, y - h * .6, ex, ey), ('Q', bx + (ex - bx) * .4 + 3 * k, y - h * .4, bx + 3.2 * k, y), 'Z']), cols[i % len(cols)])
def floret():
    s.path(''.join(f'M0 0C{num(math.cos(a-.42)*7)} {num(math.sin(a-.42)*7)} {num(math.cos(a-.30)*13)} {num(math.sin(a-.30)*13)} {num(math.cos(a)*14)} {num(math.sin(a)*14)}C{num(math.cos(a+.30)*13)} {num(math.sin(a+.30)*13)} {num(math.cos(a+.42)*7)} {num(math.sin(a+.42)*7)} 0 0Z' for a in [math.radians(18 + 60 * i) for i in range(6)]), '#8f7bff'); s.circle(0, 0, 3.4, '#ffe9a8')
def agapanthus(x, y, h, r, lean=0, seed=1):
    """Lily of the Nile, the violet ball flower that edges paths all over the campus. x,y = foot."""
    q = random.Random(seed); tx, ty = x + lean, y - h; s.path(pl(taper([(x, y), (x + lean * .3, y - h * .5), (tx, ty)], (11, 8, 6))), '#2f8f5a'); s.path(f'M{num(x-2)} {y}Q{num(x+lean*.3-2)} {num(y-h*.5)} {num(tx-1)} {num(ty)}', stroke='#7fd07a', sw=2.4)
    s.path(''.join(f'M{num(tx)} {num(ty)}L{num(tx+math.cos(a)*r*.9)} {num(ty+math.sin(a)*r*.9)}' for a in [math.radians(i * 24) for i in range(15)]), stroke='#4a3fa8', sw=3); s.circle(tx, ty, r * .74, '#5a45c8')
    pts = [(tx + math.cos(math.radians(i * 137.5)) * r * .93 * (i / 21) ** .55, ty + math.sin(math.radians(i * 137.5)) * r * .93 * (i / 21) ** .55) for i in range(22)][::-1]
    for i, (a, b) in enumerate(pts): use('floret' if (a - tx) * .6 + (b - ty) < r * .32 else 'floretd', a, b, r / 52 * q.uniform(.9, 1.12), rot=q.randint(0, 59))
def strap(x, y, P, W, c, l):
    Q = [(x + a, y + b) for a, b in P]; s.path(pl(taper(Q, W, 6)), c); s.path(sm([(a - 1, b) for a, b in Q[:-1]], False), stroke=l, sw=2.4)
def poppy(x, y, h, k, lean=0, bud=False):
    """California poppy: foot of the stem at x,y, stem height h, flower size k."""
    tx, ty = x + lean, y - h; s.path(f'M{num(x)} {num(y)}Q{num(x+lean*.1)} {num(y-h*.6)} {num(tx)} {num(ty)}', stroke='#2f9a6a', sw=5)
    with s.at(tx, ty, k, lean * .5):
        if bud: s.path('M-8 0C-10 -18 -4 -36 1 -44C5 -36 10 -18 8 0Z', '#ff8a1f'); s.path('M1 -44C5 -36 10 -18 8 0H2Z', '#e0601c'); s.path('M-9 2C-10 -9 10 -9 9 2Z', '#1f7a5a'); return
        s.path('M-6 -4C-30 -10 -44 -34 -40 -50C-26 -58 -8 -50 0 -30C8 -50 26 -58 40 -50C44 -34 30 -10 6 -4Z', '#e85a1c'); s.path('M0 0C-24 -2 -42 -18 -44 -36C-32 -46 -10 -40 -1 -22Z', '#ffa52e'); s.path('M0 0C24 -2 42 -18 44 -36C32 -46 10 -40 1 -22Z', '#ff7a1a'); s.path('M0 1C-20 -4 -26 -22 -18 -36C-8 -42 8 -42 18 -36C26 -22 20 -4 0 1Z', '#ff961f'); s.path('M4 0C20 -5 26 -22 18 -36C15 -38 12 -39.5 9 -40C14 -24 12 -10 0 1Z', '#f0741a')
        s.path('M-14 -30Q-17 -18 -9 -9M-36 -34Q-30 -20 -20 -13', stroke='#ffd890', sw=3.5); s.path('M-9 4C-9 -5 9 -5 9 4L5 9H-5Z', '#c9402a')
def fern(x, y, k, seed=1):
    """Feathery blue green poppy leaves."""
    q = random.Random(seed); d = ''
    for i in range(7):
        a = math.radians(200 + i * 23 + q.uniform(-6, 6)); L = 52 * k * q.uniform(.8, 1.15); ex, ey = x + math.cos(a) * L, y + math.sin(a) * L * .8; d += f'M{num(x)} {num(y)}L{num(ex)} {num(ey)}'
        for f_ in (.45, .7): mx, my = x + (ex - x) * f_, y + (ey - y) * f_; d += f'M{num(mx)} {num(my)}l{num(math.cos(a-.7)*12*k)} {num(math.sin(a-.7)*12*k)}M{num(mx)} {num(my)}l{num(math.cos(a+.7)*12*k)} {num(math.sin(a+.7)*12*k)}'
    s.path(d, stroke='#2f8f7a', sw=4 * k)

# ==== SCENE
VX, VY = 900, 1500                       # everything runs to this point: palms, road, evening rays
def gp(k, side): return VX + side * k, VY + 600 * k          # a spot on the ground; k is size there (1 = close to us)
SKYCOL = [(0, '#250b47'), (.17, '#401056'), (.31, '#6a185b'), (.40, '#8a2150'), (.455, '#9a2a40'), (.49, '#b0383a'), (.56, '#e2563f'), (.62, '#ff9448'), (1, '#ffb35c')]
def at_y(t):
    for (a, p), (b, q) in zip(SKYCOL, SKYCOL[1:]):
        if a <= t <= b: return mix(p, q, (t - a) / (b - a))
# top edge of the landscape, measured from a render without the sky: palm, tower, fog, mountains
SKY = [(0, 964), (99, 964), (100, 976), (139, 976), (140, 956), (199, 956), (200, 1012), (419, 1012), (420, 1032), (439, 1032), (440, 1048), (499, 1048),
       (500, 1028), (519, 1028), (520, 952), (539, 952), (540, 940), (559, 940), (560, 900), (619, 900), (620, 944), (639, 944), (640, 968), (659, 968),
       (660, 1024), (859, 1024), (860, 1012), (879, 1012), (880, 996), (979, 996), (980, 996), (1099, 996), (1100, 996), (1219, 996), (1220, 980),
       (1319, 980), (1320, 988), (1439, 988), (1440, 996), (1559, 996), (1560, 1012), (1659, 1012), (1660, 1032), (1700, 1032)]
edge = [(0, 0, 1700, 14), (0, 0, 14, 1300), (1686, 0, 14, 1300), (50, 0, text_w(str(u.rank), 330, 900) + 78, 452)]          # no star cut by the page edge or inside the big number
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=[at_y(j / 32) for j in range(33)], avoid=edge)
# soft evening rays behind the stars, fading out as they climb
s.defs.append(f'<radialGradient id="ostan-ray" gradientUnits="userSpaceOnUse" cx="{VX}" cy="1290" r="1240"><stop offset="0" stop-color="#ff9a4d" stop-opacity=".40"/><stop offset=".25" stop-color="#ff8650" stop-opacity=".18"/><stop offset=".55" stop-color="#ff7060" stop-opacity=".13"/><stop offset="1" stop-color="#ff6a7a" stop-opacity="0"/></radialGradient>')
s.out.insert(1, '<path fill="url(#ostan-ray)" d="' + ''.join(f'M{VX} 1290L{num(VX+1300*math.cos(math.radians(a)))} {num(1290-1300*math.sin(math.radians(a)))}L{num(VX+1300*math.cos(math.radians(a+w)))} {num(1290-1300*math.sin(math.radians(a+w)))}Z' for a, w in ((8, 5), (21, 9), (37, 5), (49, 11), (68, 6), (82, 10), (100, 5), (112, 11), (131, 6), (144, 9), (161, 6))) + '"/>')

def puffs(P, base, fill, rim=None, dx=5, dy=10):
    """A bank of cloud: round puffs from point to point along the top, flat below. rim = colour of the lit edge."""
    d = f'M{num(P[0][0])} {num(P[0][1])}'
    for (a, b), (c, e) in zip(P, P[1:]): r = math.hypot(c - a, e - b) * .54; d += f'A{num(r)} {num(r)} 0 0 1 {num(c)} {num(e)}'
    d += f'V{base}H{num(P[0][0])}Z'
    if rim: s.path(d, rim); s.raw(f'<g transform="translate({dx} {dy})">'); s.path(d, fill); s.raw('</g>')
    else: s.path(d, fill)
def ridge(P, fill, base=1460, seed=1, h=(5, 12), tall=(17, 28), often=.17, step=(6, 13), firs=None, n=0):
    """A mountain line covered in firs, with a tall redwood here and there. firs = colour of single trees on the slope."""
    q = random.Random(seed); Q = spline(P, 24); d = [(Q[0][0], base)]; x = Q[0][0]; j = 0; top = []
    while x < Q[-1][0]:
        while j < len(Q) - 2 and Q[j + 1][0] < x: j += 1
        (a, b), (c, e) = Q[j], Q[j + 1]; y = b + (e - b) * (x - a) / ((c - a) or 1); big = q.random() < often; w = q.uniform(*step) * (1.15 if big else 1); z = q.uniform(*(tall if big else h)); d += [(x, y + 2), (x + w * .5, y - z)]; top.append((x, y)); x += w
    s.path(pl(d + [(Q[-1][0], base)]), fill)
    if firs:
        o = ''
        for _ in range(n): x, y = q.choice(top); y += 14 + 110 * q.random() ** 1.4; z = q.uniform(12, 22); o += f'M{num(x-z*.24)} {num(y)}l{num(z*.24)} {num(-z)}l{num(z*.24)} {num(z)}z'
        s.path(o, firs)

# far fog bank, lit by the sunset, with the Santa Cruz Mountains standing in it like islands
puffs([(-40, 1132), (70, 1088), (190, 1074), (300, 1050), (430, 1070), (520, 1096), (640, 1090), (760, 1080), (870, 1050), (990, 1030), (1110, 1052), (1210, 1030), (1330, 1018), (1450, 1042), (1560, 1030), (1650, 1062), (1760, 1080)], 1300, '#f7876c', '#ffcf9c')
puffs([(-40, 1160), (90, 1130), (250, 1118), (380, 1128), (560, 1136), (690, 1118), (790, 1100), (900, 1084), (1010, 1078), (1120, 1100), (1260, 1088), (1400, 1096), (1560, 1080), (1760, 1130)], 1300, '#ffa983', '#ffdcae')
FOR1, FOR2 = s.grad('#6f4fb6', '#5558b4', '#4668b4'), s.grad('#40409c', '#2f62a0', '#2a7f9a')
ridge([(-20, 1140), (100, 1116), (240, 1092), (380, 1080), (520, 1084), (620, 1106), (700, 1150), (760, 1200)], FOR1, 1300, 3, firs='#5d449f', n=54)
ridge([(972, 1230), (1000, 1140), (1040, 1084), (1110, 1062), (1200, 1066), (1310, 1078), (1420, 1060), (1540, 1074), (1720, 1100)], FOR1, 1300, 6, firs='#5d449f', n=60)
# the fog pours through the gap and down the valley, row after row of puffs
for y, w, x0, x1, c, rim in ((1142, 74, 560, 1100, '#ffc79b', '#fff0d4'), (1186, 64, 560, 1080, '#ffb38c', '#ffe9c6'), (1232, 56, 560, 1060, '#ff9f82', '#ffe0ba'), (1276, 48, 600, 1040, '#f58c7c', '#ffd3aa'), (1318, 42, 660, 1010, '#e57a7c', '#ffc39c'), (1356, 36, 700, 1000, '#cf6a80', '#fdb092')):
    q = random.Random(y); P = [(x0, y + 8)]
    while P[-1][0] < x1: m = (P[-1][0] - 885) / 200; P.append((P[-1][0] + q.uniform(.75, 1.25) * w, y + q.uniform(-7, 7) - 26 * m * m))
    puffs(P, 1420, c, rim, 4, 9)
puffs([(-40, 1190), (60, 1164), (160, 1150), (270, 1136), (360, 1128), (450, 1140), (540, 1150), (620, 1166), (690, 1204), (744, 1250), (790, 1300), (830, 1352)], 1420, '#ffb48c', '#ffe6c2', 4, 9)
puffs([(1186, 1180), (1230, 1132), (1310, 1112), (1400, 1106), (1490, 1112), (1580, 1100), (1670, 1116), (1760, 1130)], 1300, '#ffb48c', '#ffe6c2', 4, 9)
# nearer spurs close the valley from both sides
ridge([(-20, 1238), (110, 1212), (250, 1178), (370, 1162), (480, 1172), (590, 1204), (690, 1258), (780, 1322), (870, 1400)], FOR2, 1460, 5, firs='#33468f', n=70)
ridge([(925, 1410), (956, 1340), (990, 1256), (1030, 1184), (1090, 1140), (1170, 1122), (1250, 1138), (1350, 1140), (1470, 1130), (1590, 1144), (1720, 1168)], FOR2, 1460, 8, firs='#33468f', n=80)
ridge([(-20, 1290), (120, 1262), (260, 1236), (400, 1244), (540, 1286), (680, 1336), (800, 1392)], s.grad('#26508c', '#1f7088'), 1500, 11, (6, 13), (20, 32), .15, (7, 14), firs='#1f4478', n=26)

# golden foothills with folds, dark oaks and the loop path to the Dish
def hill(P, fill, edge, base=1640, sw=7): d = sm(P, False); s.path(d + f'L{P[-1][0]} {base}L{P[0][0]} {base}Z', fill); s.path(d, stroke=edge, sw=sw)
def fold(P, c): s.path(sm(P), c)
def oak_small():
    s.path('M-30 1Q2 -5 40 3Q20 9 -10 6Z', '#cf6f2a'); s.path('M-3 0L-2 -14H3L4 0Z', '#5b3040'); s.path('M-23 -10a10 10 0 0 1 4 -17a13 12 0 0 1 21 -9a12 11 0 0 1 18 7a10 10 0 0 1 4 18q-23 6 -47 1Z', '#1d6a58'); s.path('M-20 -22a13 12 0 0 1 22 -13a12 11 0 0 1 12 1q-10 4 -14 10q-10 -4 -20 2Z', '#46a06a')
sym('oak', oak_small)
hill([(-30, 1322), (110, 1296), (290, 1286), (470, 1310), (640, 1346), (780, 1384), (880, 1392), (950, 1354), (1020, 1288), (1085, 1240), (1130, 1228), (1185, 1240), (1270, 1278), (1400, 1290), (1560, 1262), (1730, 1276)], s.grad('#ffcb52', '#ffb53e', '#f58f2f'), '#ffe79c')
fold([(1130, 1236), (1160, 1262), (1206, 1300), (1270, 1330), (1330, 1380), (1180, 1390), (1120, 1330), (1138, 1286)], '#f7a23a'); fold([(1030, 1290), (1062, 1300), (1050, 1350), (1010, 1400), (960, 1400), (990, 1340)], '#ffd76e'); fold([(1420, 1300), (1500, 1330), (1560, 1390), (1420, 1400), (1390, 1340)], '#f7a23a'); fold([(300, 1296), (380, 1322), (420, 1372), (300, 1380), (270, 1330)], '#f7a23a')
s.path('M1128 1238Q1172 1262 1130 1284T1168 1322T1100 1362', stroke='#fff0c8', sw=7)
hill([(-30, 1396), (150, 1356), (340, 1346), (520, 1378), (700, 1414), (900, 1436), (1060, 1398), (1200, 1352), (1360, 1336), (1540, 1360), (1730, 1346)], s.grad('#ffab3c', '#ee7f2e'), '#ffcf66')
fold([(340, 1354), (430, 1380), (520, 1440), (330, 1450), (300, 1396)], '#ea8230'); fold([(1360, 1344), (1450, 1374), (1540, 1440), (1330, 1450), (1310, 1390)], '#ea8230')
for x, y, k in ((60, 1310, .8), (250, 1294, .7), (300, 1300, .9), (690, 1364, .8), (1012, 1302, .62), (1040, 1330, .8), (1216, 1262, .6), (1242, 1282, .75), (1300, 1298, .8), (1080, 1392, .9), (1130, 1384, 1.0), (1176, 1372, .8), (1290, 1356, 1), (1480, 1286, .8), (1530, 1280, .9), (1450, 1366, 1.1), (1590, 1376, 1.1), (560, 1398, 1.1), (610, 1410, .9), (250, 1366, 1.1), (300, 1372, .9), (740, 1404, .8)): use('oak', x, y, k)
dish(1120, 1238, 1)

for x, y, c, l, a, b in ((1136, 1290, '#ff5f6d', '#3b3f8a', 1, '#5b3040'), (1149, 1294, '#24b6d9', '#ffffff', 3, '#1c1536')): person(x, y, 21, c, l, SKIN[a], b, 'walk')

# campus: dark trees, the tower, the quad
Rt = random.Random(5)
def row(x0, x1, y, dy, w):
    P = [(x0, y)]
    while P[-1][0] < x1: P.append((P[-1][0] + Rt.uniform(.7, 1.3) * w, y + Rt.uniform(-dy, dy)))
    return P
puffs(row(-30, 1730, 1450, 13, 56), 1600, '#17595a', '#2f8a70', 4, 7); puffs(row(-50, 1730, 1486, 12, 48), 1600, '#1f7a5a', '#4fb36e', 4, 7)
hoover(588, 1595)
s.rect(-2, 1596, 1704, 640, '#54c56c')
arcade(758 - 19 * 41, 19, 1604, lit=(6, 12, 16)); arcade(1042, 17, 1604, lit=(2, 6, 11)); pavilion(592, 1608); pavilion(1208, 1608); church(900, 1612)
for j, c in enumerate(('#ffe9c2', '#f3c08a', '#ffe9c2', '#f3c08a')): s.rect(730 - j * 7, 1612 + j * 5, 340 + j * 14, 5.5, c)

# Palm Drive splits around the Oval
def road(k0, k1, a, b, c): s.path(pl([gp(k0, a), gp(k0, b), gp(k1, b), gp(k1, a)]), c)
ROAD, CURB, ROSE = s.grad('#d88b9c', '#a4628f', '#7a4590'), '#ffdfb4', '#d88b9c'
dots = lambda P, c, r: s.path(''.join(f'M{num(a)} {num(b)}h0' for a, b in P), stroke=c, sw=r)          # round flowers
s.path(''.join(pl([gp(.25, a), gp(.25, a + 230), gp(.48, a + 230), gp(.48, a)]) for a in range(-3680, 3700, 460)), '#68d57d')          # mown stripes
q = random.Random(8)
for x0, x1 in ((-20, 690), (1098, 1730)):
    puffs(row(x0, x1, 1614, 3, 22), 1626, '#1f7a5a', '#4fb36e', 2, 4)
    for c in ('#ff6f91', '#ffd0a6'): dots([(q.uniform(x0 + 24, x1 - 10), q.uniform(1611, 1621)) for _ in range(34)], c, 5.5)
s.path('M-2 1634H1702V1653H-2Z', CURB); s.path('M-2 1637H1702V1650H-2Z', ROSE)
for x0, x1 in ((-20, 740), (1040, 1740)): puffs(row(x0, x1, 1772, 5, 40), 1800, '#2f9e62', '#8be27f', 3, 6)
s.ellipse(900, 1706, 296, 62, CURB); road(.40, 1.2, -322, 322, CURB); s.ellipse(900, 1706, 287, 56, ROSE); road(.40, 1.2, -302, 302, ROAD)
s.ellipse(900, 1706, 222, 38, CURB); s.ellipse(900, 1704, 216, 34, '#7be07a'); s.ellipse(900, 1704, 100, 16, '#1f7a5a')
for j, c in enumerate(('#ff4f5e', '#ff8a1f', '#ffe14d', '#ffffff')): dots([(900 + math.cos(a) * (88 - j * 23) * q.uniform(.95, 1.05), 1702 + math.sin(a) * (12 - j * 3.2)) for a in [i * 2 * math.pi / (32 - j * 7) for i in range(32 - j * 7)]], c, 7)
# road marks and the long evening shadows of the palms
s.path(''.join(pl([gp(k0, -5), gp(k0, 5), gp(k0 + d, 5), gp(k0 + d, -5)]) for k0, d in ((.47, .035), (.55, .045), (.65, .055), (.77, .07), (.92, .085), (1.1, .10))), '#ffe9a8')
for m in (-1, 1): road(.44, 1.2, m * 232 - 3, m * 232 + 3, '#e9b9d3')
PALMS = [(k, m) for k in (.263, .323, .417, .588) for m in (-1, 1)]
def shadow(k, m):
    x, y = gp(k, 780 * m); L = 430 * k; X, Y = x + L + 90 * k, y + L * .10 + 6 * k
    s.path(pl([(x - 30 * k, y - 4 * k), (x + 30 * k, y + 7 * k), (x + L, y + L * .10 + 12 * k), (x + L, y + L * .10 - 12 * k)]) + pl([(X + math.cos(a) * k * r, Y + math.sin(a) * k * r * .2) for a, r in [(i * math.pi / 17, 208 if i % 2 else 152) for i in range(34)]]), NIGHT, opacity=.2)
sym('crown', crown_near); sym('palm', palm_near); sym('crownf', crown_far); sym('palmf', palm_far); sym('sprig', sprig)
def palms(ks):
    for k in ks:
        for m in (-1, 1): shadow(k, m)
    for k in ks:
        for m in (-1, 1): use('palmf', *gp(k, 780 * m), k, flip=m > 0)
SK = SKIN
palms((.263, .323))
person(1004, 1720, 36, '#8f4bea', '#ffe14d', SK[0], '#2b1a3a', 'throw', True); s.ellipse(930, 1676, 7, 2.6, '#ff4f5e'); person(1066, 1704, 34, '#ff5f6d', '#24507a', SK[2], '#2b1a3a', 'sit'); person(1046, 1704, 34, '#ffe14d', '#5a3a7a', SK[4], '#8a4a2c', 'sit', True)
for x, c, l, a, b, f in ((488, '#ff5f6d', '#3b3f8a', 0, '#2b1a3a', False), (510, '#ffe14d', '#5b3040', 1, '#c9762f', False), (188, '#24b6d9', '#5b3040', 3, '#1c1536', True), (1290, '#8f4bea', '#ffffff', 2, '#2b1a3a', True), (1318, '#ffffff', '#c93a58', 4, '#5b3040', True), (1010, '#ffffff', '#5a3a7a', 1, '#e0954a', True)): person(x, 1650 if x != 1010 else 1631, 32, c, l, SK[a], b, 'walk', f)
jacaranda(300, 1712)
palms((.417,))
cyclist(964, 1796, 64, '#ff8a1f', '#ffffff', SK[0], '#3a66f2'); cyclist(1003, 1852, 86, '#5fe08a', '#ffe14d', SK[1], '#c93a58')

def tangerine(x, y, r, rot=0, up=0):
    """A loose tangerine; up = how far above the road it bounces."""
    s.ellipse(x + r * .5, y + up + r * .9, r * (1.15 - up / 160), r * .3, NIGHT, opacity=.3)
    with s.at(x, y, r / 20, rot): s.circle(0, 0, 20, '#ff8a1f'); s.path('M4 -19.5A20 20 0 0 1 -4 19.5A26 26 0 0 0 4 -19.5Z', '#e0601c'); s.circle(-7, -7.5, 3.5, '#ffd08a'); s.path('M0 -17Q-15 -24 -12 -36Q2 -32 0 -17Z', '#3fae5a'); s.path('M0 -17Q12 -30 24 -27Q17 -13 0 -17Z', '#1f7a4c')
tangerine(1064, 1964, 15, 25, 24); tangerine(994, 2068, 21, -18)
s.path('M1086 1938Q1080 1916 1060 1906M1096 1950Q1096 1930 1088 1920M1024 2046Q1034 2030 1050 2024M1030 2062Q1042 2050 1056 2048', stroke='#ffdfb4', sw=5)

# dry grass in overlapping bands, taller and deeper in colour toward us; trunks and the coyote stand between the bands
GL, GM = '#ffe08a', '#ffc65a'
def tufts(P, k, cols):
    for x, y in P: tuft(x, y, k, cols, 0, 7)
meadow(1806, 22, 15, '#ffcd5e', 1); tufts([(40, 1822), (232, 1830), (330, 1820), (540, 1826), (1262, 1822), (1440, 1828), (1506, 1820)], .36, (GL, '#f3a03c'))
palms((.588,))
meadow(1866, 30, 18, '#fdb547', 2); tufts([(8, 1896), (196, 1900), (300, 1890), (470, 1904), (560, 1894), (1190, 1896), (1330, 1900), (1470, 1892), (1536, 1906)], .5, (GL, '#e98a34'))
meadow(1934, 38, 21, '#f79c3b', 3); tufts([(50, 1980), (230, 1972), (350, 1984), (470, 1974), (1250, 1984), (1500, 1976)], .62, (GM, '#d9702e'))
coyote(1350, 2022, .86, True)
meadow(2020, 48, 25, '#ec8033', 4); tufts([(20, 2072), (300, 2070), (430, 2084), (560, 2070), (1240, 2080), (1420, 2076), (1500, 2090)], .78, (GM, '#c9572c'))
use('palm', 120, 2108)
oak_trunk(); canopy([(1690, 1230, 92, 66), (1620, 1290, 84, 58), (1700, 1330, 70, 56), (1540, 1340, 62, 42), (1650, 1376, 66, 40), (1470, 1374, 46, 28)], 15)
s.ellipse(1601, 1645, 10, 11.5, '#472640'); woodpecker(1492, 1742, .98)
meadow(2110, 60, 30, '#d4602d', 5); tufts([(120, 2150), (430, 2160), (500, 2176), (1300, 2160), (1420, 2150), (1560, 2166), (1650, 2150)], .95, ('#f0903a', '#a8432e'))
sym('floret', floret); s.defs.append(s.defs[-1].replace('ostan-floret"', 'ostan-floretd"').replace('#8f7bff', '#6a52d9').replace('#ffe9a8', '#c9a8ff'))
rider(716, 2166, .95, -3)
for x0, y0, B_ in ((214, 2216, (((-40, -90), (-104, -120)), ((30, -110), (92, -150)), ((-10, -120), (-30, -190)), ((66, -60), (132, -52)), ((-70, -50), (-130, -30)))), (56, 2216, (((-30, -70), (-80, -84)), ((24, -84), (70, -96)))), (344, 2216, (((40, -60), (92, -64)), ((16, -80), (30, -120))))):
    for p1, p2 in B_: strap(x0, y0, [(0, 0), p1, p2], (16, 20, 2), '#1f7a5a', '#4fb36e')
agapanthus(56, 2210, 176, 56, -14, 3); agapanthus(214, 2214, 214, 62, 12, 5); agapanthus(338, 2214, 138, 52, 22, 7)
for x, k in ((1290, 1.0), (1350, 1.2), (1420, 1.1), (1476, .9)): fern(x, 2208, k, x)
for x, h, k, l, b in ((1300, 96, .92, -20, False), (1346, 60, .8, 4, False), (1378, 118, 1.06, 10, False), (1424, 84, .95, 20, False), (1470, 116, .8, 34, True)): poppy(x, 2208, h, k, l, b)
s.out = [tidy(e) for e in s.out]; s.defs = [tidy(e) for e in s.defs]
s.save('/home/user/sky-book/art/open-stanford.svg')
