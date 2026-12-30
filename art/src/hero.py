"""The wide opening picture of the web edition (2000 x 1000).
The same five friends and the same evening as on the front cover (cover-b.py), seen by a wider camera: the left half is a calm sky
for the page title, the friends sit and stand together on the right, and the spiral above them holds exactly one star per GPU counted.

python3 hero.py            writes art/hero.svg for the counts in data/totals.json (made for any total from 12,000 to 20,000)
python3 hero.py refresh    only after moving something that stands in front of the sky: measures the silhouettes again and rewrites FREE below"""
import sys, re, json, math, random; sys.path.insert(0, '/home/user/sky-book/kit')
from kit import *
import numpy as np

OUT = '/home/user/sky-book/art/hero.svg'
COUNTS = {k: int(n) for k, n in json.load(open('/home/user/sky-book/data/totals.json')).items()}; N = sum(COUNTS.values())
s = Scene('hero', 'violet-gold', w=2000, h=1000, title='A Sky Full of GPUs',
          desc=f'Under a spiral galaxy of {N:,} stars, one for each GPU counted in the book, five small computer chips with smiling faces share a grassy hill above a lake. The big yellow one in a graduation cap shows them the sky at a blue telescope, a pink one lies on a blanket, a white one pours cocoa beside a lantern, a mint one swings a net that holds a star, and the smallest, an orange one, points up at it. Campus buildings with lit windows stand along the water.')

# ================================================================ helpers
def num(v, nd=1):
    q = f'{v:.{nd}f}'.rstrip('0').rstrip('.') if nd else str(round(v)); return '0' if q in ('-0', '') else q
def rp(segs, nd=1):
    """path data from absolute segments [('M',x,y),('C',...),('Q',...),('L',x,y),'Z'], written relative and rounded so that the file stays small"""
    X = Y = 0; o = ''
    for g in segs:
        if g == 'Z': o += 'z'; continue
        V = [round(v, nd) if nd else round(v) for v in g[1:]]
        if g[0] == 'M': w = [num(v, nd) for v in V]; o += 'M'
        else: w = [num(v - (Y if i % 2 else X), nd) for i, v in enumerate(V)]; o += g[0].lower()
        o += ''.join(('' if i == 0 or t[0] == '-' else ' ') + t for i, t in enumerate(w)); X, Y = V[-2], V[-1]
    return o
def pl(P, close=True, nd=1): return rp([('M', *P[0])] + [('L', *p) for p in P[1:]] + (['Z'] if close else []), nd)
def sm(P, close=True, k=.1667, nd=1):
    """smooth curve through points"""
    n = len(P); S = [('M', *P[0])]
    for i in range(n if close else n - 1):
        g = (lambda j: P[j % n]) if close else (lambda j: P[max(0, min(n - 1, j))])
        (ax, ay), (bx, by), (cx, cy), (ex, ey) = g(i - 1), g(i), g(i + 1), g(i + 2)
        S.append(('C', bx + (cx - ax) * k, by + (cy - ay) * k, cx - (ex - bx) * k, cy - (ey - by) * k, cx, cy))
    return rp(S + (['Z'] if close else []), nd)
def spline(P, n=8):
    out = []
    for i in range(len(P) - 1):
        g = lambda j: P[max(0, min(len(P) - 1, j))]
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        for q in range(n):
            t = q / n; f = lambda u: .5 * (2 * b[u] + (c[u] - a[u]) * t + (2 * a[u] - 5 * b[u] + 4 * c[u] - e[u]) * t * t + (3 * b[u] - a[u] - 3 * c[u] + e[u]) * t ** 3)
            out.append((f(0), f(1)))
    return out + [P[-1]]
def sides(P, W, n=6):
    """the two edges of a limb through points P with widths W"""
    Q = spline(P, n); m = len(Q) - 1; L = []; Rr = []
    for i, (x, y) in enumerate(Q):
        (x0, y0), (x1, y1) = Q[max(0, i - 1)], Q[min(m, i + 1)]; h = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / h, (x1 - x0) / h
        t = i / m * (len(W) - 1); j = min(len(W) - 2, int(t)); w = (W[j] + (W[j + 1] - W[j]) * (t - j)) / 2
        L.append((x + nx * w, y + ny * w)); Rr.append((x - nx * w, y - ny * w))
    return L, Rr
def taper(P, W, n=6): L, Q = sides(P, W, n); return L + Q[::-1]
def bx(x, y, w, h): return f'M{num(x)} {num(y)}h{num(w)}v{num(h)}h{num(-w)}z'
def rr(x, y, w, h, r): return f'M{num(x+r)} {num(y)}h{num(w-2*r)}a{num(r)} {num(r)} 0 0 1 {num(r)} {num(r)}v{num(h-2*r)}a{num(r)} {num(r)} 0 0 1 {num(-r)} {num(r)}h{num(2*r-w)}a{num(r)} {num(r)} 0 0 1 {num(-r)} {num(-r)}v{num(2*r-h)}a{num(r)} {num(r)} 0 0 1 {num(r)} {num(-r)}z'
def ball(x, y, r, q=None): q = q or r; return f'M{num(x-r)} {num(y)}a{num(r)} {num(q)} 0 1 0 {num(2*r)} 0a{num(r)} {num(q)} 0 1 0 {num(-2*r)} 0z'
def fade(kind, stops, **at):
    """gradient with see-through stops [(offset, colour, opacity)]. kind: 'l' (x1 y1 x2 y2) or 'r' (cx cy r), in page units when user=True"""
    i = s._id('f'); user = at.pop('user', False); a = ''.join(f' {k}="{num(v, 3)}"' for k, v in at.items()) + (' gradientUnits="userSpaceOnUse"' if user else '')
    st = ''.join(f'<stop offset="{num(o, 3)}" stop-color="{c}"' + (f' stop-opacity="{num(q, 3)}"' if q < 1 else '') + '/>' for o, c, q in stops); t = 'linearGradient' if kind == 'l' else 'radialGradient'
    s.defs.append(f'<{t} id="{i}"{a}>{st}</{t}>'); return f'url(#{i})'
_soft = {}
def shadow(x, y, rx, ry, op=.6, c='#0a0630'):
    """soft contact shadow on the ground"""
    if (c, op) not in _soft: _soft[c, op] = fade('r', [(0, c, op), (.55, c, op * .72), (1, c, 0)], cx=.5, cy=.5, r=.5)
    s.ellipse(x, y, rx, ry, _soft[c, op])
def glow(x, y, r, c='#ffd98a', op=.55, ry=None):
    if ('g', c, op) not in _soft: _soft['g', c, op] = fade('r', [(0, c, op), (.35, c, op * .55), (.7, c, op * .16), (1, c, 0)], cx=.5, cy=.5, r=.5)
    s.ellipse(x, y, r, ry or r, _soft['g', c, op])

# ================================================================ the friends
RIM = '#ffe3f6'                             # light of the galaxy on upper edges
LAMP = {'H200': '#fff0a4', 'H100': '#ffd0a0', 'GH200': '#d6ffa8', 'B200': '#ffb27e', 'B300': '#ffc14d'}          # light of the lantern on lower edges
PAL = {   # base, shade, deep shade, light, limb, limb shade
    'H200':  ('#ffd23f', '#f7a325', '#d9742a', '#fff2a6', '#ffc02e', '#e58a24'),
    'H100':  ('#e9e2ff', '#c0b0f5', '#947fdf', '#ffffff', '#d9cffd', '#a391e6'),
    'GH200': ('#5ff0d0', '#25c1b4', '#13899c', '#d3fff4', '#43ddc2', '#1c9fa3'),
    'B200':  ('#ff7ab8', '#e8489a', '#b32a86', '#ffc9e3', '#f963aa', '#c93390'),
    'B300':  ('#ff6a3c', '#e23c3f', '#ab2350', '#ffb58c', '#f5552f', '#bf2f45')}

def eye(cx, cy, look=(0, 0), z=1, lid=None):
    x, y, rx, ry = cx + look[0], cy + look[1], 11.6 * z, 16.6 * z
    s.ellipse(x, y, rx, ry, NIGHT)
    s.path(f'M{num(x-rx*.74)} {num(y+ry*.30)}Q{num(x)} {num(y+ry*1.18)} {num(x+rx*.74)} {num(y+ry*.30)}Q{num(x)} {num(y+ry*.80)} {num(x-rx*.74)} {num(y+ry*.30)}Z', '#6d4ff2')
    s.circle(x - rx * .30, y - ry * .40, rx * .42, '#ffffff'); s.circle(x + rx * .34, y + ry * .16, rx * .18, '#ffffff')
def face(mood='joy', look=(0, 0), z=1):
    """the face on the die, in Chip units"""
    e = NIGHT
    if mood == 'happyshut': s.path('M-35 -8q12 -15 24 0M11 -8q12 -15 24 0', stroke=e, sw=6.5)
    elif mood == 'wink': eye(-23, -14, look, z); s.path('M12 -10q11 -13 23 0', stroke=e, sw=6.5)
    else: eye(-23, -14, look, z); eye(23, -14, look, z)
    if mood in ('wonder', 'joy', 'point', 'delight'): s.path('M-36 -43q11 -8 21 -3M36 -43q-11 -8 -21 -3', stroke='#8f7fcf', sw=4.6)
    if mood in ('joy', 'point', 'wink'):
        s.path('M-23 13Q0 18 23 13Q23 42 0 43Q-23 42 -23 13Z', '#7a1f4a'); s.path('M-14 35Q0 23 14 35Q8 43 0 43Q-8 43 -14 35Z', '#ff7f9d'); s.path('M-19 13.8Q0 18 19 13.8L17.5 19Q0 23 -17.5 19Z', '#ffffff')
    if mood == 'delight': s.path('M-20 13Q0 19 20 13Q23 47 0 48Q-23 47 -20 13Z', '#7a1f4a'); s.path('M-14 38Q0 26 14 38Q9 48 0 48Q-9 48 -14 38Z', '#ff7f9d'); s.path('M-17.5 14Q0 19 17.5 14L16 19.5Q0 24 -16 19.5Z', '#ffffff')
    if mood == 'wonder': s.path('M-12 27a12 14.5 0 1 0 24 0a12 14.5 0 1 0 -24 0Z', '#7a1f4a'); s.path('M-8 35.5Q0 28 8 35.5Q4 41 0 41Q-4 41 -8 35.5Z', '#ff7f9d')
    if mood == 'dreamy': s.path('M-17 17q17 19 34 0', stroke=e, sw=6)
    if mood == 'care': s.path('M-15 19q14 15 29 1', stroke=e, sw=6); s.path('M2 26q2 13 10 11t5 -15Z', '#ff7f9d')
    if mood == 'happyshut': s.path('M-17 16Q0 20 17 16Q16 36 0 37Q-16 36 -17 16Z', '#7a1f4a'); s.path('M-10 31Q0 22 10 31Q6 37 0 37Q-6 37 -10 31Z', '#ff7f9d')
    s.ellipse(-41, 10, 9.5, 6.4, '#ff8fb4', opacity=.85); s.ellipse(41, 10, 9.5, 6.4, '#ff8fb4', opacity=.85)

def chip(x, y, z, kind, rot=0, side=-1, mood='joy', look=(0, 0), ez=1, warm=.8, pins=(-58, -20, 20, 58)):
    """body and face of a friend. side: where the galaxy light comes from (-1 left, 1 right); warm: strength of the lantern light on the lower edge"""
    b, sh, dp, lt, _, _ = PAL[kind]; k = z / 200
    with s.at(x, y, k, rot):
        m = '<g transform="scale(-1 1)">' if side > 0 else '<g>'
        s.path(''.join(rr(v - 9, -116, 18, 28, 5) for v in pins) + ''.join(rr(u, v - 9, 26, 18, 5) for v in (-52, 52) for u in (-116, 90)), '#ffdf8a')
        s.path(''.join(rr(v + 1.5, -116, 7.5, 28, 3.5) for v in pins) + ''.join(bx(u, v + 1, 26, 8) for v in (-52, 52) for u in (-114, 88)), '#d9962f')
        s.rect(-100, -100, 200, 200, b, r=42); s.raw(m)
        s.path('M100 -30V58a42 42 0 0 1 -42 42H-58a42 42 0 0 1 -39 -26C-40 92 74 82 100 -30Z', sh)
        s.path('M100 26V58a42 42 0 0 1 -42 42H-58a42 42 0 0 1 -27 -10C-10 101 80 98 100 26Z', dp)
        s.path('M-100 40V-58A42 42 0 0 1 -58 -100H58Q20 -93.5 -56 -93A35 35 0 0 0 -93 -56Q-93.5 14 -100 40Z', RIM); s.path('M-80 -48a34 34 0 0 1 32 -33', stroke=lt, sw=9)
        if warm: s.path('M92 84Q78 100 58 100H-58A42 42 0 0 1 -100 58V-6L-91.5 54A36 36 0 0 0 -54 91.5H54Q76 92 92 84Z', LAMP[kind], opacity=warm)
        s.raw('</g>')
        s.path(''.join(rr(u, -56 + j * 39, 26, 32, 6) for u in (-88, 62) for j in range(3)), '#2b2150')
        s.path(''.join(rr(u + 4, -51 + j * 39, 18, 5.4, 2.7) for u in (-88, 62) for j in range(3)), '#8f80dc'); s.path(''.join(rr(u + 4, -42 + j * 39, 18, 4.4, 2.2) for u in (-88, 62) for j in range(3)), '#54479a')
        s.rect(-60, -72, 120, 144, sh, r=26); s.rect(-56, -68, 112, 136, '#f4efff', r=22); s.raw(m)
        s.path('M56 -22V46a22 22 0 0 1 -22 22H-34a22 22 0 0 1 -20 -13C-10 66 46 42 56 -22Z', '#d8ccf8'); s.path('M-46 -38a18 18 0 0 1 18 -19', stroke='#ffffff', sw=7.5); s.raw('</g>')
        face(mood, look, ez)
def at(x, y, z, rot=0):
    """gives a function that turns Chip units into page points"""
    k, a = z / 200, math.radians(rot); return lambda u, v: (x + k * (u * math.cos(a) - v * math.sin(a)), y + k * (u * math.sin(a) + v * math.cos(a)))
def limb(P, z, kind, w=18.5, side=-1):
    """arm or leg through page points P: a round tube, darker below, lit above"""
    _, _, _, lt, c, d = PAL[kind]; k = z / 200; D = sm(P, False)
    s.path(D, stroke=d, sw=num(w * k)); dx = 1.7 * k * side
    s.raw(f'<g transform="translate({num(dx)} {num(-2.2*k)})">'); s.path(D, stroke=c, sw=num(w * k * .70)); s.raw('</g>')
GLV, GLS = '#ffffff', '#cdc1f2'
def glove(x, y, z, a=0, kind='fist', flip=False):
    """white glove at page point x,y; a = direction in which the arm points, in degrees"""
    k = z / 200
    with s.at(x, y, num(k, 3) and k, a):
        q = -1 if flip else 1; s.raw(f'<g transform="scale(1 {q})">')
        if kind == 'point':
            s.path('M4 -10H47a7.6 7.6 0 0 1 0 15.2H8Z', GLV); s.path('M12 1.6H49a7 7 0 0 1 -2 3.6H8Z', GLS); s.circle(0, 0, 18.5, GLV); s.path('M-13 13A18.5 18.5 0 0 0 18 4Q8 14 -13 13Z', GLS); s.path('M2 -10Q13 -8 16 0M4 2Q12 3 14 10', stroke=GLS, sw=3.4); s.path('M-6 -15Q-2 -28 10 -24Q14 -18 6 -12Z', GLV)
        elif kind == 'open':
            for r_, L in ((-52, 25), (-20, 31), (12, 31), (42, 26)): s.raw(f'<g transform="rotate({r_})">'); s.path(rr(4, -6.4, L, 12.8, 6.4), GLV); s.raw('</g>')
            s.circle(0, 0, 17.5, GLV); s.path('M-4 13Q-8 30 6 33Q14 30 9 14Z', GLV); s.path('M-14 9A17.5 17.5 0 0 0 15 9Q2 15 -14 9Z', GLS)
        elif kind == 'grip':
            s.circle(0, 0, 18.5, GLV); s.path('M-14 12A18.5 18.5 0 0 0 18.4 2Q8 13 -14 12Z', GLS); s.path('M-3 -17Q7 -8 5 3M5 -17Q14 -8 12 2', stroke=GLS, sw=3.2); s.path('M-15 -9Q-16 -24 -4 -25Q4 -23 1 -13Z', GLV)
        else:
            s.circle(0, 0, 18, GLV); s.path('M-13.5 12A18 18 0 0 0 17.6 4Q7 13 -13.5 12Z', GLS); s.path('M-9 -14Q-5 -25 5 -22Q9 -15 3 -10Z', GLV)
        s.raw('</g>')
def shoe(x, y, z, a=0, flip=False, c='#ff4f8b', sole='#fff6e6', kind='sneaker'):
    """x,y = ankle; the toe points right (left with flip); the sole is 31 Chip units below the ankle"""
    k = z / 200
    with s.at(x, y, k, a, flip):
        if kind == 'sneaker':
            s.path('M-19 -14H13Q14 -2 26 3L42 9Q54 13 54 23H-22Q-26 4 -19 -14Z', c); s.path('M-22 23Q-25 8 -21 -4Q-16 12 4 13L54 20V23Z', darken(c, .3)); s.path('M37 7L42 9Q54 13 54 23H36Q32 15 37 7Z', sole)
            s.path('M-24 20H52Q58 21 57 26Q56 31 50 31H-20Q-26 30 -26 25Z', sole); s.path('M-25 26H57Q55 31 50 31H-20Q-25 30 -25 26Z', mix(sole, '#9a7bd0', .45)); s.path('M9 -5l11 -5M15 1l11 -6M22 5l10 -6', stroke=sole, sw=4); s.path('M-19 -14H13L13 -7H-20Z', lighten(c, .45))
        elif kind == 'boot':
            s.path('M-21 -30H17L18 -4Q22 3 38 6Q54 10 54 23H-22Z', c); s.path('M-22 23L-21 -8Q-14 10 8 13L54 18V23Z', darken(c, .3)); s.path('M-24 21H56V26Q55 31 50 31H-20Q-25 31 -25 26Z', '#6b3a2a'); s.path(rr(-25, -37, 46, 15, 7), sole); s.path('M-23 -27Q-2 -21 20 -27L20 -24Q-2 -17 -22 -24Z', mix(sole, '#9a7bd0', .45)); s.path('M-13 -14V0', stroke=lighten(c, .5), sw=5)
        elif kind == 'sock':
            s.path('M-16 -16H14V-2Q22 4 36 8Q50 13 48 23Q46 31 34 31H-6Q-18 30 -18 18Z', c); s.path('M-16 -11H14V-5H-16ZM-17 1H15L22 6L20 8H-17ZM12 31Q10 18 21 5L27 8Q18 18 19 31ZM31 31Q28 20 36 8L43 11Q36 20 39 30Z', sole); s.path('M-18 18Q-18 30 -6 31H34Q46 31 48 23Q30 28 8 25Q-10 22 -17 8Z', darken(c, .35), opacity=.45); s.path(rr(-19, -22, 36, 11, 5), sole)

# ---------------------------------------------------------------- hats, in Chip units (the top edge of the body is y = -100)
def hat_grad(tilt=-7, cord='#2ad4c0', cordd='#159aa0'):
    with s.at(0, 0, 1, tilt):
        s.path('M-64 -134V-99Q0 -76 64 -99V-134Z', '#2a1c70'); s.path('M8 -134V-83Q40 -87 64 -99V-134Z', '#46349f')
        s.path('M-130 -137L0 -90L130 -137V-129L0 -81L-130 -129Z', '#1d1257'); s.path('M-130 -137L0 -186L130 -137L0 -90Z', '#4c39ad'); s.path('M0 -186L130 -137L0 -90L-10 -137Z', '#6450cf'); s.path('M0 -186L130 -137L116 -136L0 -179L-116 -136L-130 -137Z', '#c9b9ff')
        s.path('M0 -139Q-52 -141 -96 -129Q-105 -112 -102 -90', stroke=cordd, sw=8); s.path('M0 -140.5Q-52 -142.5 -96 -130.5Q-104 -112 -102 -90', stroke=cord, sw=5); s.ellipse(0, -140, 10, 6, cord)
        s.path('M-108 -92H-95L-89 -50Q-101 -44 -114 -50Z', cord); s.path('M-101 -92H-95L-89 -50Q-94 -47 -100 -47Z', cordd); s.path('M-108 -80L-111 -52M-103 -80L-104 -50', stroke='#b5fff0', sw=2.6); s.path(rr(-110, -96, 17, 10, 4), '#ffe27a')
def hat_propeller():
    dome = 'M-80 -96C-86 -172 86 -172 80 -96Z'
    s.path(dome, '#ff4a62'); s.path('M-31 -148C-50 -134 -56 -114 -54 -92H4C6 -122 2 -140 0 -152Z', '#ffd23f'); s.path('M0 -152C6 -138 8 -116 4 -92H56C58 -116 50 -136 31 -148Z', '#3f7dff'); s.path('M31 -148C50 -136 58 -116 56 -92H80C82 -122 62 -140 31 -148Z', '#c92a66')
    s.path('M-68 -114C-66 -130 -54 -139 -42 -143', stroke='#ffb3b9', sw=6.5); s.path('M-93 -96Q-95 -106 -86 -108Q0 -124 86 -108Q95 -106 93 -96L90 -82Q0 -98 -90 -82Z', '#fff3d6'); s.path('M34 -114.5Q64 -112 86 -108Q95 -106 93 -96L90 -82Q62 -87 30 -89Z', '#d9c6ee')
    s.rect(-4.5, -178, 9, 28, '#ffe7a0', r=3)
    s.path('M0 -178C-22 -200 -66 -198 -78 -184C-66 -170 -24 -168 0 -178Z', '#ffd23f'); s.path('M0 -178C-24 -168 -66 -170 -78 -184Q-40 -178 0 -178Z', '#ee9a22')
    s.path('M0 -178C22 -156 66 -158 78 -172C66 -188 24 -188 0 -178Z', '#ff6b7f'); s.path('M0 -178C22 -156 66 -158 78 -172Q40 -172 0 -178Z', '#c92a66'); s.circle(0, -178, 8.5, '#fff3d6')
def hat_bobble(c='#ff4a62', d='#c42459', l='#ff97a0', w='#fff3e2', wd='#d8c3ee'):
    dome = 'M-88 -92C-98 -188 98 -188 88 -92Z'; cp = s.clip(f'<path d="{dome}"/>'); s.path(dome, c); s.raw(f'<g clip-path="{cp}">')
    s.path('M-100 -112L-80 -126L-60 -112L-40 -126L-20 -112L0 -126L20 -112L40 -126L60 -112L80 -126L100 -112V-124L80 -138L60 -124L40 -138L20 -124L0 -138L-20 -124L-40 -138L-60 -124L-80 -138L-100 -124Z', w)
    s.path('M40 -190C76 -160 74 -118 62 -88H110V-190Z', d, opacity=.55); s.raw('</g>'); s.path('M-70 -138Q-58 -151 -38 -156', stroke=l, sw=7)
    s.path(rr(-97, -112, 194, 33, 15), w); s.path('M44 -112H82a15 15 0 0 1 15 15v3a15 15 0 0 1 -15 15H34Q46 -94 44 -112Z', wd); s.path(''.join(f'M{a} -105v19' for a in range(-80, 90, 16)), stroke='#c5aee6', sw=3.4)
    pom = [(23 * math.cos(q), -176 + 22 * math.sin(q)) for q in [math.pi * i / 6 for i in range(13)]]
    s.path(f'M{num(pom[0][0])} {num(pom[0][1])}' + ''.join(f'A7.6 7.6 0 0 1 {num(u)} {num(v)}' for u, v in pom[1:]) + 'Z', w); s.path('M25 -178A7.6 7.6 0 0 1 20 -164A7.6 7.6 0 0 1 11 -154.5A7.6 7.6 0 0 1 -1 -152A7.6 7.6 0 0 1 -12 -155Q8 -158 12 -170T14 -196A7.6 7.6 0 0 1 25 -178Z', wd)
def scarf(c='#ff4a62', d='#c42459', w='#fff3e2', wd='#d8c3ee', side=-1):
    """striped scarf round the lower part of the body; the loose end hangs on the given side"""
    def band(P, stripes, shade):
        cp = s.clip(f'<path d="{P}"/>'); s.path(P, c); s.raw(f'<g clip-path="{cp}">'); s.path(stripes, w); s.path(shade, '#3a0f4d', opacity=.24); s.raw('</g>')
    s.raw(f'<g transform="scale({-side} 1)">')
    band('M-108 56Q-60 77 0 79T108 56L111 88Q60 110 0 112T-111 88Z', 'M-84 46h20l-8 72h-20ZM-40 56h20l-6 68h-20ZM4 58h20l-2 68h-20ZM48 56h20l2 68h-20ZM90 46h18l8 66h-22Z', 'M-111 80Q-60 102 0 102T112 78V124H-111Z')
    band('M-90 88L-60 92L-52 158L-88 156Z', 'M-94 104l44 2v15l-44 -2ZM-94 134l46 2v14l-46 -2Z', 'M-68 86H-46V162H-64Z'); s.path('M-85 157l-1 13M-77 158l0 14M-69 158l0 14M-59 158l1 14', stroke=w, sw=4.6)
    s.path('M-98 70Q-78 62 -58 75Q-52 92 -62 103Q-84 109 -98 98Q-105 83 -98 70Z', c); s.path('M-94 80Q-76 72 -59 84L-57 96Q-76 88 -96 92Z', w); s.raw('</g>')
def hat_goggles(c='#8c4a4a', d='#5c2a4a', l='#c97a62'):
    s.path('M-104 -34C-122 -160 -60 -172 0 -172S122 -160 104 -34L80 -40Q92 -84 70 -88Q0 -104 -70 -88Q-92 -84 -80 -40Z', c); s.path('M30 -170C96 -164 118 -140 104 -34L80 -40Q92 -84 70 -88Q50 -93 34 -95C58 -112 60 -146 30 -170Z', d); s.path('M-92 -96C-90 -138 -62 -156 -30 -160', stroke=l, sw=7); s.path('M0 -172V-98', stroke=d, sw=4)
    s.path('M-106 -122Q0 -148 106 -122V-104Q0 -130 -106 -104Z', '#3a2468'); g = s.grad('#e8fffb', '#4fe3e8', '#2a8fe0', angle=60)
    for u in (-33, 33): s.circle(u + 1.5, -119, 32, '#3a1c50', opacity=.35); s.circle(u, -122, 31, '#ffd257'); s.path(f'M{u+30.6} -118A31 31 0 0 1 {u-24} -102A31 31 0 0 0 {u+30.6} -118Z', '#e0912a'); s.circle(u, -122, 22.5, g); s.path(f'M{u-15} -126a15 15 0 0 1 12 -11', stroke='#ffffff', sw=6)
    s.path('M-6 -124H6V-116H-6Z', '#e0912a')
def hat_night(c='#7d52f4', d='#4f2fc4', l='#b79bff', w='#fff3e2', wd='#d8c3ee'):
    """floppy nightcap: the tip falls to the left"""
    cone = 'M88 -96C84 -156 40 -196 -24 -204C-92 -212 -156 -190 -186 -142C-194 -128 -178 -116 -166 -124C-140 -142 -112 -142 -96 -132C-88 -122 -88 -108 -88 -96Z'; cp = s.clip(f'<path d="{cone}"/>'); s.path(cone, c); s.raw(f'<g clip-path="{cp}">')
    s.path('M44 -92C46 -130 16 -168 -30 -186L-14 -210C48 -192 86 -146 82 -92ZM-62 -92C-58 -122 -74 -150 -112 -160L-96 -206C-44 -192 -12 -146 -16 -92ZM-146 -112L-164 -186L-128 -202L-116 -130Z', l); s.path('M88 -92C70 -112 -40 -116 -88 -100L-96 -132C-112 -142 -140 -142 -170 -122L-200 -120V-80H90Z', d, opacity=.45); s.raw('</g>')
    s.path(rr(-98, -114, 196, 34, 16), w); s.path('M46 -114H82a16 16 0 0 1 16 16v2a16 16 0 0 1 -16 16H36Q50 -96 46 -114Z', wd); s.path(''.join(f'M{a} -108q5 5 0 11t0 11' for a in range(-78, 90, 22)), stroke='#d2bff0', sw=3.2)
    pom = [(-186 + 23 * math.cos(q), -122 + 22 * math.sin(q)) for q in [math.pi * i / 6 for i in range(13)]]
    s.path(f'M{num(pom[0][0])} {num(pom[0][1])}' + ''.join(f'A7.6 7.6 0 0 1 {num(u)} {num(v)}' for u, v in pom[1:]) + 'Z', w); s.path('M-165 -114Q-176 -98 -196 -102Q-206 -108 -207 -116Q-190 -106 -165 -114Z', wd)

# ---------------------------------------------------------------- props
BRASS, BRD, BRL = '#ffc93c', '#dd8a1f', '#fff0a8'
def tube(x0, x1, r0, r1, c, d, dd, l, rx=0):
    """a round tube lying along x, lit from above (negative y)"""
    s.path(pl([(x0, -r0), (x1, -r1), (x1, r1), (x0, r0)]), c); s.path(pl([(x0, r0 * .22), (x1, r1 * .22), (x1, r1), (x0, r0)]), d); s.path(pl([(x0, r0 * .68), (x1, r1 * .68), (x1, r1), (x0, r0)]), dd)
    s.path(pl([(x0, -r0 * .78), (x1, -r1 * .78), (x1, -r1 * .5), (x0, -r0 * .5)]), l)
def telescope(px, py, ang, feet, z=1, cut=60):
    """big refractor on a wooden tripod. px,py = pivot; ang = direction of the tube in degrees; feet = where the three legs stand (the second one is the far leg); cut = how much shorter than the portrait's tube"""
    W1, W2, W3 = '#c8703a', '#8f4334', '#f2a65c'
    for i, (fx, fy) in enumerate(feet):
        top = (px + (fx - px) * .05, py + 34 * z); mx, my = top[0] + (fx - top[0]) * .52, top[1] + (fy - top[1]) * .52; far = i == 1; c, d, l = (W2, darken(W2, .3), W1) if far else (W1, W2, W3)
        def bar(a, b, wa, wb, off=0):
            h = math.hypot(b[0] - a[0], b[1] - a[1]); nx, ny = -(b[1] - a[1]) / h, (b[0] - a[0]) / h
            return [(a[0] + nx * wa / 2 + off, a[1] + ny * wa / 2), (b[0] + nx * wb / 2 + off, b[1] + ny * wb / 2), (b[0] - nx * wb / 2 + off, b[1] - ny * wb / 2), (a[0] - nx * wa / 2 + off, a[1] - ny * wa / 2)]
        s.path(pl(bar((mx, my), (fx, fy), 17 * z, 12 * z)), d); s.path(pl(bar((mx, my), (fx, fy), 6 * z, 4 * z, -3 * z)), c); e = (mx + (fx - mx) * .16, my + (fy - my) * .16)
        s.path(pl(bar(top, e, 27 * z, 24 * z)), c); s.path(pl(bar(top, e, 9 * z, 8 * z, 8 * z)), d); s.path(pl(bar(top, e, 5 * z, 4 * z, -9 * z)), l)
        a = math.degrees(math.atan2(fy - top[1], fx - top[0]))
        with s.at(*e, z, a - 90): s.path(rr(-15, -8, 30, 17, 5), BRASS); s.path(rr(3, -8, 12, 17, 4), BRD); s.circle(-17, 0, 6, BRD)
        s.path(f'M{num(fx-7*z)} {num(fy-14*z)}L{num(fx+7*z)} {num(fy-14*z)}L{num(fx+3*z)} {num(fy+3*z)}L{num(fx-3*z)} {num(fy+3*z)}Z', BRD)
    with s.at(px, py, z):
        s.path('M-40 28H40L30 62Q0 74 -30 62Z', BRASS); s.path('M8 28H40L30 62Q18 68 4 69Z', BRD); s.path('M-34 34H-10', stroke=BRL, sw=5); s.path('M-22 -10L-26 32H26L22 -10Z', BRD); s.path('M-22 -10L-26 32H-4L-4 -10Z', BRASS)
    q = cut
    with s.at(px, py, z, ang):
        B, BD, BDD, BL = '#2f8dff', '#1c62e0', '#173fa8', '#a8dcff'
        # eyepiece, focuser and its knobs
        tube(-196, -160, 15, 13, '#3a2c74', '#2a1c58', '#1b0f40', '#7d6fc0'); s.path(rr(-202, -18, 14, 36, 6), '#1b0f40'); s.path(rr(-200, -14, 5, 14, 2.5), '#7d6fc0')
        tube(-164, -118, 11, 11, '#dfe6ff', '#a9b0e6', '#7d7fca', '#ffffff'); tube(-122, -96, 24, 46, BRASS, BRD, '#b8621b', BRL)
        s.path(bx(-150, 6, 10, 22), BRD); s.circle(-145, 30, 13, BRASS); s.path('M-134 24A13 13 0 0 1 -155 38A13 13 0 0 0 -134 24Z', BRD); s.circle(-145, 30, 4, BRD)
        # finder scope on its two posts
        s.path(bx(-52, -70, 9, 30) + bx(28, -70, 9, 30), BRD); s.raw('<g transform="translate(0 -76)">'); tube(-74, 58, 9, 9, BRASS, BRD, '#b8621b', BRL); tube(52, 76, 13, 13, '#3a2c74', '#2a1c58', '#1b0f40', '#7d6fc0'); tube(-84, -70, 12, 12, '#3a2c74', '#2a1c58', '#1b0f40', '#7d6fc0'); s.raw('</g>')
        # main tube, rings, dew shield
        tube(-98, 214 - q, 46, 46, B, BD, BDD, BL)
        for u, w in ((-98, 20), (70 - q * .35, 14), (196 - q, 20)): tube(u, u + w, 50, 50, BRASS, BRD, '#b8621b', BRL)
        s.raw(f'<g transform="translate({-q} 0)">'); tube(216, 306, 57, 60, '#fff1da', '#e3bfe0', '#b98fd0', '#ffffff'); tube(292, 308, 63, 63, BRASS, BRD, '#b8621b', BRL)
        s.path('M308 -63Q322 0 308 63Q300 0 308 -63Z', '#ffe9f7'); s.path('M308 -10Q314 30 308 63Q303 30 308 -10Z', '#b9a2ff'); s.raw('</g>')
        # cradle that holds the tube on the mount
        s.path(rr(-24, -53, 48, 106, 9), BRASS); s.path(rr(-24, 8, 48, 45, 9), BRD); s.path(rr(-24, -45, 48, 9, 3), BRL); s.circle(0, 6, 17, '#fff0a8'); s.circle(1.5, 8, 13, BRD); s.circle(0, 6, 7, '#7a3a1c')
class Mirror:
    """draw a friend the other way round: everything inside is mirrored about the upright line at x"""
    def __init__(self, x): self.x = x
    def __enter__(self): s.raw(f'<g transform="translate({num(2*self.x)} 0) scale(-1 1)">')
    def __exit__(self, *a): s.raw('</g>')
def dim(draw, t=.5, c='#24106b', keep=()):
    """draw something as it looks far from the light: all its colors move toward indigo, except the lit windows"""
    n, m = len(s.out), len(s.defs); draw(); f = lambda q: re.sub(r'#[0-9a-f]{6}', lambda g: g[0] if g[0] in keep else mix(g[0], c, t), q); s.out[n:] = [f(q) for q in s.out[n:]]; s.defs[m:] = [f(q) for q in s.defs[m:]]

def net_back(cx, cy, a, b, rot, dep):
    """the far side of a star net: the hoop is an ellipse, the bag hangs below it"""
    with s.at(cx, cy, 1, rot): s.path(f'M{-a} 0C{-a*1.02} {dep*.5} {-a*.5} {dep*1.02} {a*.04} {dep}C{a*.62} {dep*.98} {a*1.02} {dep*.45} {a} 0A{a} {b} 0 0 0 {-a} 0Z', '#e9d5ff', opacity=.20); s.path(f'M{-a} 0A{a} {b} 0 0 1 {a} 0', stroke='#e79a2a', sw=9)
def net_front(cx, cy, a, b, rot, dep):
    """mesh and near rim; the threads leave the heart of the caught star free"""
    B = [(-a, 0), (-a * 1.02, dep * .5), (-a * .5, dep * 1.02), (a * .04, dep)], [(a * .04, dep), (a * .62, dep * .98), (a * 1.02, dep * .45), (a, 0)]
    cut = lambda C, y: min(((1 - q) ** 3 * C[0][0] + 3 * q * (1 - q) ** 2 * C[1][0] + 3 * q * q * (1 - q) * C[2][0] + q ** 3 * C[3][0], abs((1 - q) ** 3 * C[0][1] + 3 * q * (1 - q) ** 2 * C[1][1] + 3 * q * q * (1 - q) * C[2][1] + q ** 3 * C[3][1] - y)) for q in [i / 80 for i in range(81)] for _ in (0,)) if False else min([i / 80 for i in range(81)], key=lambda q: abs((1 - q) ** 3 * C[0][1] + 3 * q * (1 - q) ** 2 * C[1][1] + 3 * q * q * (1 - q) * C[2][1] + q ** 3 * C[3][1] - y))
    at_ = lambda C, q: (1 - q) ** 3 * C[0][0] + 3 * q * (1 - q) ** 2 * C[1][0] + 3 * q * q * (1 - q) * C[2][0] + q ** 3 * C[3][0]
    with s.at(cx, cy, 1, rot):
        d = ''
        for q in (-.72, -.36, .36, .72):
            x0 = a * q; y0 = b * math.sqrt(1 - q * q); d += f'M{num(x0)} {num(y0)}C{num(x0*1.02)} {num(dep*.52)} {num(x0*.62)} {num(dep*.86)} {num(a*.04+x0*.10)} {num(dep*.99)}'
        for v in (.30, .52, .86):
            yy = dep * v; x0, x1 = at_(B[0], cut(B[0], yy)) + 1, at_(B[1], cut(B[1], yy)) - 1; d += f'M{num(x0)} {num(yy)}Q{num((x0+x1)/2)} {num(yy+b*1.25*(1-v*.45))} {num(x1)} {num(yy)}'
        s.path(d, stroke='#fff3da', sw=2.6, opacity=.9); s.path(f'M{-a} 0C{num(-a*1.02)} {num(dep*.5)} {num(-a*.5)} {num(dep*1.02)} {num(a*.04)} {dep}C{num(a*.62)} {num(dep*.98)} {num(a*1.02)} {num(dep*.45)} {a} 0', stroke='#fff3da', sw=4.6)
        s.path(f'M{-a} 0A{a} {b} 0 0 0 {a} 0', stroke='#e79a2a', sw=10); s.path(f'M{-a} -1.4A{a} {b} 0 0 0 {a} -1.4', stroke='#ffd95e', sw=5.4)

def mug(x, y, z, c, steam=True, full=True, flip=False):
    """enamel mug; x,y = middle of its foot"""
    d, l = dk(c, .30), lighten(c, .55)
    with s.at(x, y, z, 0, flip):
        s.path('M19 -36C40 -40 42 -10 17 -12', stroke=d, sw=7); s.path('M19 -37C38 -40 39 -14 18 -14', stroke=c, sw=4)
        s.path('M-22 -46H22L20 -4Q0 5 -20 -4Z', c); s.path('M6 -46H22L20 -4Q12 0 3 .4Z', d); s.path('M-15 -36L-14 -12', stroke=l, sw=5); s.ellipse(0, -46, 22, 6.4, '#fff3e2'); s.ellipse(0, -45.5, 18, 4.6, '#7a3b2a')
        if full: s.path('M-12 -47l7 -4 6 3 -7 4zM2 -46l6 -5 6 3 -6 5z', '#ffffff'); s.path('M-5 -51l6 3 -7 4v-3zM8 -51l6 3 -6 5v-3z', '#dccbf0')
def kettle(x, y, z, rot=0, flip=False):
    """copper cocoa pot; x,y = top of the handle, spout to the left"""
    c, d, dd, l = '#ff9550', '#d95f35', '#a63a3a', '#ffd9a0'
    with s.at(x, y, z, rot, flip):
        s.path('M-38 36C-40 -10 -20 -14 0 -14S40 -10 38 36', stroke='#4a2a5e', sw=10); s.path('M-20 -8C-12 -14 12 -14 20 -8', stroke='#7d5aa0', sw=5)
        s.path('M-44 84C-66 80 -72 58 -88 44L-101 50C-92 62 -84 102 -46 112Z', d); s.path('M-44 84C-62 80 -70 60 -86 46L-94 49C-82 62 -72 92 -46 98Z', c)
        s.path('M-46 44C-62 66 -62 104 -46 122Q0 134 46 122C62 104 62 66 46 44Q0 30 -46 44Z', c); s.path('M46 44C62 66 62 104 46 122Q14 131 -22 127C22 118 34 80 20 38Q36 40 46 44Z', d); s.path('M50 108Q49 118 46 122Q0 134 -46 122Q-50 118 -51 110Q0 126 50 108Z', dd)
        s.path('M-44 60C-52 74 -51 92 -45 104', stroke=l, sw=8); s.ellipse(0, 42, 46, 9, dd); s.path('M-42 40Q0 16 42 40Q0 52 -42 40Z', c); s.path('M8 27Q30 30 42 40Q24 47 6 47Z', d); s.circle(0, 24, 8, '#ffd23f'); s.circle(-2, 22, 3, '#fff6c8')
def lantern(x, y, z):
    """hurricane lamp, x,y = middle of its foot"""
    r, rd, rl = '#ff4a5e', '#b3225a', '#ff9aa0'
    with s.at(x, y, z):
        s.path('M-40 -110C-52 -190 52 -190 40 -110', stroke='#5a2a5e', sw=5); s.path('M-37 -22C-47 -46 -44 -96 -27 -112M37 -22C47 -46 44 -96 27 -112', stroke=rd, sw=7); s.path('M-38 -23C-48 -46 -45 -96 -28 -113', stroke=rl, sw=3)
        s.path('M-23 -104C-37 -84 -36 -52 -21 -34H21C36 -52 37 -84 23 -104Z', _lampglass()); s.path('M0 -92C16 -72 14 -52 0 -46C-14 -52 -16 -72 0 -92Z', '#ff9a2e'); s.path('M0 -80C9 -66 9 -54 0 -49C-9 -54 -9 -66 0 -80Z', '#ffffff')
        s.path('M-28 -90C-31 -76 -30 -60 -25 -48', stroke='#ffffff', sw=4.6, opacity=.9)
        s.path('M-26 -104H26L18 -122H-18ZM-14 -122H14L10 -138H-10Z', r); s.path('M6 -104H26L18 -122H5ZM4 -122H14L10 -138H3Z', rd); s.path(rr(-30, -108, 60, 8, 4), rl)
        s.path('M-26 -36H26L38 -14V-4Q0 6 -38 -4V-14Z', r); s.path('M8 -36H26L38 -14V-4Q24 0 8 1Z', rd); s.path('M-32 -14Q0 -6 32 -14', stroke=rl, sw=4); s.path(rr(-29, -40, 58, 8, 4), rl)
_lg = []
def dk(c, t=.3):
    """a darker plane that stays colorful: yellow and orange go toward red, the rest toward indigo"""
    r, g, b = _rgb_(c); return mix(c, '#c2323f', t * 1.15) if r > 225 and g > 95 and b < 120 else mix(c, '#24106b', t)
def _rgb_(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def _lampglass():
    if not _lg or _lg[0] not in ''.join(s.defs): _lg[:] = [s.rgrad('#ffffff', '#fff3a8', '#ffc84a', '#ff9a2e', cx=.5, cy=.62, r=.62)[5:-1]]
    return f'url(#{_lg[0]})'
def books(x, y, z, L, seed=1):
    """a stack of books, x,y = middle of the lowest edge. L = [(width, thickness, colour, shift)] from the bottom up"""
    with s.at(x, y, z):
        yy = 0
        for w, h, c, dx in L:
            a = dx - w / 2; d, l = dk(c, .34), lighten(c, .4); yy -= h
            s.path(f'M{num(a+8)} {num(yy)}H{num(a+w)}V{num(yy+h*.17)}H{num(a+w-7)}V{num(yy+h*.83)}H{num(a+w)}V{num(yy+h)}H{num(a+8)}Q{num(a)} {num(yy+h)} {num(a)} {num(yy+h/2)}T{num(a+8)} {num(yy)}Z', c)
            s.path(bx(a + w * .16, yy + h * .17, w * .84 - 8, h * .66), '#fff3dc'); s.path(bx(a + w * .16, yy + h * .5, w * .84 - 8, h * .33), '#e3cde9'); s.path(f'M{num(a+w*.2)} {num(yy+h*.36)}H{num(a+w-14)}M{num(a+w*.2)} {num(yy+h*.62)}H{num(a+w-20)}', stroke='#cdb2dd', sw=1.8)
            s.path(f'M{num(a+w*.16)} {num(yy+h*.83)}H{num(a+w)}V{num(yy+h)}H{num(a+8)}Q{num(a+2)} {num(yy+h)} {num(a+1)} {num(yy+h*.66)}Z', d); s.path(f'M{num(a+9)} {num(yy+2.6)}H{num(a+w-3)}', stroke=l, sw=4); s.path(bx(a + w * .10, yy, w * .03, h), '#ffe27a')
def rocket(x, y, z, rot=0):
    with s.at(x, y, z, rot):
        s.path('M-14 34C-34 40 -32 62 -34 70C-24 62 -14 60 -8 56ZM14 34C34 40 32 62 34 70C24 62 14 60 8 56Z', '#7a4ff0'); s.path('M14 34C34 40 32 62 34 70C24 62 14 60 8 56Z', '#4d2bb8')
        s.path('M0 -66C26 -38 26 24 14 58H-14C-26 24 -26 -38 0 -66Z', '#ffffff'); s.path('M0 -66C26 -38 26 24 14 58H2C16 20 16 -34 0 -66Z', '#cdbcf2'); s.path('M0 -66C11 -54 18 -40 20.5 -25Q0 -16 -20.5 -25C-18 -40 -11 -54 0 -66Z', '#ff4a62'); s.path('M0 -66C11 -54 18 -40 20.5 -25Q14 -22 7 -21C9 -38 6 -54 0 -66Z', '#c42459')
        s.circle(0, 3, 12, '#ffc93c'); s.circle(0, 3, 8, '#2fb8ff'); s.path('M-4 1a5 5 0 0 1 4 -4', stroke='#ffffff', sw=2.6); s.path('M-15 50H15L13 60H-13Z', '#ff4a62')
# ================================================================ the picnic
def blanket(A, B, C, D, c=('#4a5ef0', '#3443c4', '#8c9cff', '#eef0ff')):
    """plaid blanket on the slope: far left, far right, near right, near left"""
    def q(u, v):
        x = (A[0] * (1 - u) + B[0] * u) * (1 - v) + (D[0] * (1 - u) + C[0] * u) * v; y = (A[1] * (1 - u) + B[1] * u) * (1 - v) + (D[1] * (1 - u) + C[1] * u) * v
        return x + 5 * math.sin(v * 7 + u * 2), y - 7 * math.sin(u * math.pi) + 4 * math.sin(u * 9 + v * 3)
    edge = [q(i / 12, 0) for i in range(13)] + [q(1, i / 5) for i in range(1, 6)] + [q(1 - i / 12, 1) for i in range(1, 13)] + [q(0, 1 - i / 5) for i in range(1, 5)]
    s.path(sm([(x + 6, y + 13) for x, y in edge]), '#071a3c', opacity=.5)
    for side in (0, 1):          # fringe on the two short ends
        d = ''
        for i in range(17):
            x, y = q(side, (i + .5) / 17); w = 17 + 4 * math.sin(i * 2.3); d += f'M{num(x)} {num(y)}q{num((w if side else -w)*.5)} {num(3)} {num(w if side else -w)} {num(6+2*math.sin(i*1.7))}'
        s.path(d, stroke=c[3], sw=5)
    s.path(sm(edge), c[0])
    def strip(u0, u1, v0, v1, n=10): return pl([q(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * 0) for i in range(n + 1)] + [q(u1 + (u0 - u1) * i / n, v1) for i in range(n + 1)])
    def col(u0, u1): return pl([q(u0, i / 6) for i in range(7)] + [q(u1, 1 - i / 6) for i in range(7)])
    s.path(''.join(col(u, u + .066) for u in (.055, .245, .435, .625, .815)), c[2], opacity=.62); s.path(''.join(strip(0, 1, v, v + .15) for v in (.10, .42, .74)), c[2], opacity=.62)
    s.path(''.join(sm([q(u, i / 6) for i in range(7)], False) for u in (.155, .345, .535, .725, .915)) + ''.join(sm([q(i / 10, v) for i in range(11)], False) for v in (.335, .655)), stroke=c[3], sw=3.4, opacity=.85)
    s.path(pl([q(i / 12, .90) for i in range(13)] + [q(1 - i / 12, 1) for i in range(13)]), c[1], opacity=.45); s.path(sm([q(i / 12, 0) for i in range(13)], False), stroke=c[3], sw=4, opacity=.55)
    return q
def tray(x, y, w):
    """wooden tray seen from above at a slant"""
    a, b = w / 2, w * .20
    s.ellipse(x + 5, y + 14, a * 1.05, b * 1.15, '#071a3c', opacity=.45); s.path(f'M{num(x-a)} {num(y)}V{num(y+11)}A{num(a)} {num(b)} 0 0 0 {num(x+a)} {num(y+11)}V{num(y)}Z', '#8f4334'); s.ellipse(x, y, a, b, '#e59a55'); s.ellipse(x, y + 3, a * .91, b * .86, '#a9573c'); s.ellipse(x, y + 6, a * .90, b * .82, '#d07f45')
def cocoa(ux, uy, lx, ly, x, y, w=1):
    """hot cocoa on its way from the lips of the spout (upper, lower; the spout points left) down to the mug at x,y; w = thickness"""
    s.path(f'M{num(ux)} {num(uy)}C{num(ux-12*w)} {num(uy-5*w)} {num(x-7.5*w)} {num(uy+w)} {num(x-7*w)} {num(uy+28*w)}L{num(x-6*w)} {num(y)}H{num(x+6*w)}C{num(x+6*w)} {num(y-30*w)} {num(x+7*w)} {num(ly+14*w)} {num(lx)} {num(ly)}Z', '#7a3426'); s.path(f'M{num(ux-9*w)} {num(uy+4*w)}Q{num(x-3*w)} {num(uy+7*w)} {num(x-3*w)} {num(uy+30*w)}V{num(y-6*w)}', stroke='#d98a5a', sw=num(3.4 * w))

# ================================================================ the campus: general types of college buildings, lit from the left (use flip for the left bank)
LIT, LIT2, DIM = '#ffe382', '#ffb84d', '#4a2a92'
STONE = ('#ffd3c9', '#f0a3b8', '#b467b0', '#7d439c', '#fff0e2')           # lit wall, wall, shade, deep, trim
BRICK = ('#f0626a', '#cf4168', '#93306e', '#6a2566', '#ffe9dc')
SAND = ('#ffc98c', '#f39a78', '#b95c80', '#7d3f82', '#fff0d6')
SLATE = ('#8f8bff', '#6a5fe6', '#4438b4', '#b9b8ff'); COPPER = ('#5fe0c0', '#2fb2a8', '#1c7f94', '#c4fbe6'); TILE = ('#ff8a5c', '#e25a50', '#a53a62', '#ffc09a')
def lancet(x, y, w, h):
    a = w / 2; return f'M{num(x-a)} {num(y)}v{num(-h*.62)}q{num(w*.04)} {num(-h*.26)} {num(a)} {num(-h*.38)}q{num(a-w*.04)} {num(h*.12)} {num(a)} {num(h*.38)}v{num(h*.62)}z'
def arch(x, y, w, h): a = w / 2; return f'M{num(x-a)} {num(y)}v{num(a-h)}a{num(a)} {num(a)} 0 0 1 {num(w)} 0v{num(h-a)}z'
def pick(items, cols, seed=1):
    """draw many small shapes, each in one of the colors"""
    r = random.Random(seed); g = {}
    for d in items: g.setdefault(r.choice(cols), []).append(d)
    for c, d in g.items(): s.path(''.join(d), c)
def pinnacle(x, y, w, h, c, d): s.path(pl([(x - w / 2, y), (x - w / 2, y - h * .42), (x, y - h), (x + w / 2, y - h * .42), (x + w / 2, y)]), c); s.path(pl([(x, y - h), (x + w / 2, y - h * .42), (x + w / 2, y), (x + w * .08, y)]), d)

def campanile(x, y, k, flip=False):
    """tall bell and clock tower, 470 high"""
    a, b, c, d, t = SAND; r0, r1, r2, r3 = COPPER
    with s.at(x, y, k, 0, flip):
        s.path(bx(-66, -84, 132, 84), b); s.path(bx(18, -84, 48, 84), c); s.path(bx(-66, -84, 22, 84), a); s.path(bx(-72, -92, 144, 11), t); s.path(bx(22, -92, 50, 11), d); s.path(bx(-72, -12, 144, 12), c)
        s.path(arch(-8, 0, 40, 62), t); s.path(arch(-8, 0, 30, 55), LIT2); s.path(arch(-8, 0, 30, 55) + 'M-8 -55V0', stroke='#a5563a', sw=2.6)
        s.path(bx(-52, -318, 104, 228), b); s.path(bx(16, -318, 36, 228), c); s.path(bx(-52, -318, 17, 228), a); s.path(bx(-22, -300, 6, 200) + bx(8, -300, 5, 200), c); s.path(bx(36, -300, 5, 200), d)
        pick([lancet(u, v, 11, 32) for u in (-29, -4) for v in (-108, -158, -208)] + [lancet(26, v, 9, 32) for v in (-108, -158, -208)], [LIT, LIT, LIT2, DIM], 4)
        s.circle(-9, -268, 33, t); s.path('M12 -293A33 33 0 0 1 -1 -236A40 40 0 0 0 12 -293Z', '#e2b6d8'); s.circle(-9, -268, 26, '#fff3b8'); s.path(''.join(f'M{num(-9+20*math.sin(q))} {num(-268-20*math.cos(q))}L{num(-9+24*math.sin(q))} {num(-268-24*math.cos(q))}' for q in [math.pi * i / 6 for i in range(12)]), stroke='#7a2a6a', sw=2.6); s.path('M-9 -268L-19 -280M-9 -268L-2 -287', stroke='#4a1a5a', sw=4.4)
        s.path(bx(-62, -332, 124, 14), t); s.path(bx(18, -332, 44, 14), '#caa0d2'); s.path(''.join(bx(u, -318, 6, 7) for u in range(-56, 58, 12)), c)
        s.path(bx(-54, -398, 108, 66), b); s.path(bx(16, -398, 38, 66), c); s.path(''.join(arch(u, -334, 24, 54) for u in (-34, -3, 30)), '#5a2478'); s.path(''.join(arch(u, -334, 24, 24) for u in (-34, -3, 30)), LIT2, opacity=.9)
        s.path(''.join(f'M{u-8} -346Q{u-7} -362 {u} -364Q{u+7} -362 {u+8} -346Z' for u in (-34, -3, 30)), '#ffd76a'); s.path(''.join(bx(u - 13, -338, 27, 5) for u in (-34, -3, 30)), t)
        s.path(bx(-64, -411, 128, 13), t); s.path(bx(18, -411, 46, 13), '#caa0d2'); [pinnacle(u, -409, 11, 34, t if u < 20 else '#caa0d2', d) for u in (-58, 58)]
        s.path('M-50 -411L0 -488L50 -411Z', r1); s.path('M0 -488L50 -411H12Z', r2); s.path('M0 -488L-50 -411H-34Z', r0); s.path('M0 -484V-512', stroke='#ffd76a', sw=5); s.circle(0, -512, 6, '#ffe9a0')
def gothic(x, y, k, flip=False):
    """collegiate gothic hall with a gate tower, 520 wide, 300 high"""
    a, b, c, d, t = STONE; r0, r1, r2, r3 = SLATE
    with s.at(x, y, k, 0, flip):
        # wings with steep slate roofs
        for u0, u1, sd in ((-262, -52, 0), (52, 262, 1)):
            s.path(pl([(u0 + 6, -118), (u0 + 34, -186), (u1 - 6, -186), (u1, -118)]), r1); s.path(f'M{u0+12} -132H{u1}M{u0+18} -148H{u1}M{u0+24} -164H{u1-4}', stroke=r2, sw=2.4); s.path(bx(u0 + 34, -190, u1 - u0 - 40, 6), r3)
            s.path(bx(u0, -120, u1 - u0, 120), b if not sd else c); s.path(bx(u0, -120, u1 - u0, 9), t if not sd else '#d3a3d0'); s.path(bx(u0, -16, u1 - u0, 16), c if not sd else d)
            m = [(u0 + 21 + (u1 - u0 - 42) * i / 4) for i in range(5)]
            s.path(''.join(lancet(q, -30, 25, 80) for q in m), t if not sd else '#d3a3d0'); pick([lancet(q, -33, 18, 70) for q in m], [LIT, LIT, LIT2, DIM], 3 + sd); s.path(''.join(f'M{num(q)} -103V-33M{num(q-9)} -66h18' for q in m), stroke=t if not sd else '#d3a3d0', sw=2.4)
            for i in range(4): q = (m[i] + m[i + 1]) / 2; s.path(pl([(q - 6, 0), (q - 5, -112), (q + 5, -112), (q + 6, 0)]), a if not sd else b); s.path(bx(q + 1, -112, 5, 112), c if not sd else d); pinnacle(q, -110, 9, 38, t if not sd else '#d3a3d0', c)
            for q in (u0 + 70, u0 + 146):      # dormer gables
                s.path(pl([(q - 20, -126), (q, -172), (q + 20, -126)]), a if not sd else b); s.path(pl([(q, -172), (q + 20, -126), (q + 4, -126)]), c); s.path(lancet(q, -130, 11, 24), LIT)
        # gate tower
        s.path(bx(-54, -232, 108, 232), b); s.path(bx(14, -232, 40, 232), c); s.path(bx(-54, -232, 14, 232), a)
        s.path(lancet(-4, 0, 58, 82), t); s.path(lancet(-4, 0, 46, 72), '#7a2f6e'); s.path(lancet(-4, 0, 34, 60), LIT2); s.path(lancet(-4, 0, 20, 46), LIT)
        s.path(''.join(lancet(q, -112, 24, 74) for q in (-24, 12)), t); s.path(''.join(lancet(q, -115, 17, 64) for q in (-24, 12)), LIT); s.path('M-24 -179V-115M12 -179V-115M-33 -146h18M3 -146h18', stroke=t, sw=2.4); s.path(bx(-58, -104, 116, 7) + bx(-58, -200, 116, 7), t)
        s.path(''.join(bx(q, -246, 14, 16) for q in (-52, -25, 2, 29)) + bx(-58, -234, 116, 8), t); s.path(''.join(bx(q, -246, 14, 16) for q in (29,)) + bx(16, -234, 42, 8), '#d3a3d0')
        for q in (-56, 56): s.path(bx(q - 9, -236, 18, 236), a if q < 0 else c); s.path(bx(q + 2, -236, 7, 236), c if q < 0 else d); pinnacle(q, -234, 20, 72, t if q < 0 else '#d3a3d0', c); s.circle(q, -308, 4.5, '#ffe9a0')
def brickhall(x, y, k, flip=False):
    """brick hall with a white cupola, 300 wide, 250 high"""
    a, b, c, d, t = BRICK; r0, r1, r2, r3 = SLATE
    with s.at(x, y, k, 0, flip):
        s.path(pl([(-156, -100), (-128, -138), (128, -138), (156, -100)]), r1); s.path(pl([(128, -138), (156, -100), (90, -100), (84, -138)]), r2); s.path(bx(-128, -142, 256, 6), r3)
        for q in (-98, 98): s.path(bx(q - 9, -164, 18, 34), b); s.path(bx(q + 2, -164, 7, 34), c); s.path(bx(q - 12, -168, 24, 6), t)
        s.path(bx(-150, -100, 300, 100), b); s.path(bx(96, -100, 54, 100), c); s.path(bx(-150, -100, 24, 100), a); s.path(bx(-156, -106, 312, 10), t); s.path(bx(-150, -12, 300, 12), '#d9a6c8'); s.path(bx(96, -106, 60, 10), '#c9a2d4')
        w = [(q, v) for q in (-134, -106, -78, 78, 106, 134) for v in (-58, -18)]; s.path(''.join(bx(q - 9, v - 31, 18, 33) for q, v in w), t); pick([bx(q - 6.5, v - 28, 13, 27) for q, v in w], [LIT, LIT, LIT2, DIM], 8); s.path(''.join(f'M{q} {v-28}v27M{num(q-6.5)} {v-15}h13' for q, v in w), stroke=t, sw=1.8)
        s.path(bx(-58, -96, 116, 96), c); s.path(''.join(bx(q - 5.5, -92, 11, 84) for q in (-50, -20, 20, 50)), t); s.path(''.join(bx(q + 1, -92, 4.5, 84) for q in (-50, -20, 20, 50)), '#cfa9d8'); s.path(arch(0, -8, 22, 46), LIT2); s.path(arch(0, -8, 22, 46) + 'M0 -54V-8', stroke=t, sw=3); s.path(bx(-9, -86, 18, 22), LIT)
        s.path('M-68 -96L0 -132L68 -96Z', t); s.path('M-48 -101L0 -125L48 -101Z', '#d9a6c8'); s.circle(0, -109, 6, LIT); s.path(bx(-68, -10, 136, 10), t)
        s.path(bx(-27, -178, 54, 42), t); s.path(bx(8, -178, 19, 42), '#cfa9d8'); s.circle(-3, -158, 13, '#7a2a6a'); s.circle(-3, -158, 10.5, '#fff3b8'); s.path('M-3 -158V-165M-3 -158L2 -154', stroke='#4a1a5a', sw=2.4); s.path(bx(-31, -183, 62, 6), t)
        s.path(bx(-20, -216, 40, 34), t); s.path(bx(6, -216, 14, 34), '#cfa9d8'); s.path(''.join(arch(q, -184, 9, 26) for q in (-11, 1, 13)), LIT2); s.path(bx(-24, -221, 48, 6), t)
        s.path('M-22 -221C-22 -246 -8 -250 0 -262C8 -250 22 -246 22 -221Z', COPPER[1]); s.path('M0 -262C8 -250 22 -246 22 -221H6C10 -240 4 -250 0 -262Z', COPPER[2]); s.path('M-15 -226C-14 -240 -8 -244 -4 -250', stroke=COPPER[3], sw=3.4); s.path('M0 -260V-280', stroke='#ffd76a', sw=4); s.circle(0, -280, 4.6, '#ffe9a0')
def observatory(x, y, k, flip=False):
    """white observatory dome with its shutter open, 230 wide, 210 high"""
    w0, w1, w2, w3 = '#fff3ec', '#e6bfe2', '#a985d8', '#6f55b8'
    with s.at(x, y, k, 0, flip):
        s.path(bx(66, -58, 88, 58), w1); s.path(bx(122, -58, 32, 58), w2); s.path(bx(62, -65, 96, 9), w0); pick([bx(q, -44, 15, 24) for q in (76, 98, 128)], [LIT, LIT2, LIT], 3)
        s.path(bx(-86, -92, 172, 92), w1); s.path(bx(28, -92, 58, 92), w2); s.path(bx(-86, -92, 26, 92), w0); s.path(bx(-86, -14, 172, 14), w2); s.path(arch(-16, 0, 34, 58), w0); s.path(arch(-16, 0, 24, 50), LIT2); s.path(''.join(arch(q, -26, 15, 36) for q in (-58, 34, 62)), LIT)
        s.path('M-96 -104A96 104 0 0 1 96 -104Z', w1); s.path('M30 -203A96 104 0 0 1 96 -104H48Q54 -160 30 -203Z', w2); s.path('M-96 -104A96 104 0 0 1 -34 -201Q-68 -160 -70 -104Z', w0)
        s.path('M-52 -188Q-34 -204 -8 -208L24 -126Q4 -120 -16 -112Z', '#3a1f7a'); s.path('M-40 -190Q-30 -198 -16 -203L12 -128Q0 -124 -10 -118Z', '#ffd98a', opacity=.55)
        with s.at(-8, -138, 1, 65): s.path(bx(-74, -13, 80, 26), '#ff6f8f'); s.path(bx(-74, 3, 80, 10), '#b8357e'); s.path(bx(-84, -17, 14, 34), '#ffd76a')
        s.path('M-62 -182Q-52 -192 -48 -194L-10 -108H-24ZM-10 -209Q0 -211 6 -210L38 -122L24 -124Z', w0); s.path('M-78 -132Q-68 -168 -44 -190M58 -118Q56 -150 42 -176', stroke=w3, sw=2.6, opacity=.6)
        s.path(bx(-104, -108, 208, 13), w0); s.path(bx(34, -108, 70, 13), w2); s.path(bx(-104, -98, 208, 5), w3, opacity=.45)
# ---------------------------------------------------------------- trees and small things of the valley
def puff(x, y, rx, ry, n, r_, amp=.12): 
    a0 = r_.uniform(0, 6.28); P = []
    for i in range(n): q = a0 + 2 * math.pi * i / n; P.append((x + rx * math.cos(q), y + ry * math.sin(q)))
    d = f'M{num(P[0][0])} {num(P[0][1])}'
    for i in range(n): (u, v), (w, z) = P[i], P[(i + 1) % n]; h = math.hypot(w - u, z - v) * .56; d += f'A{num(h)} {num(h)} 0 0 1 {num(w)} {num(z)}'
    return d + 'z'
LEAF = {'teal': ('#0c4f66', '#167a7c', '#2aa48e', '#84e8b8'), 'rose': ('#7c2370', '#be3886', '#ef66a2', '#ffbcd4'), 'plum': ('#35197c', '#5230a8', '#774ccc', '#b496fa'), 'gold': ('#a04432', '#d9762e', '#f8ab42', '#ffe49a'), 'navy': ('#1a1f6a', '#2a3c98', '#3f63c4', '#86a8f2'), 'coral': ('#7c1b5a', '#c43a5e', '#f26464', '#ffb894')}
def round_tree(x, y, h, col, seed=1, side=-1, trunk='#4a2360'):
    """leafy tree, x,y = foot; side = where the light comes from"""
    r = random.Random(seed); a, b, c, l = LEAF[col]; w = h * .36; shadow(x - side * h * .07, y, h * .30, h * .05, .5)
    s.path(pl([(x - h * .035, y), (x - h * .022, y - h * .42), (x + h * .022, y - h * .42), (x + h * .035, y)]), trunk)
    C = [(0, -.66, .30), (-.20, -.50, .22), (.20, -.50, .22), (-.10, -.82, .20), (.12, -.80, .19), (0, -.48, .22)]
    s.path(''.join(puff(x + u * h, y + v * h, q * h, q * h * .92, 9, r) for u, v, q in C), a)
    s.path(''.join(puff(x + u * h + side * q * h * .12, y + v * h - q * h * .12, q * h * .84, q * h * .76, 8, r) for u, v, q in C), b)
    s.path(''.join(puff(x + u * h + side * q * h * .30, y + v * h - q * h * .30, q * h * .50, q * h * .42, 7, r) for u, v, q in C[:5]), c)
    s.path(''.join(puff(x + u * h + side * q * h * .42, y + v * h - q * h * .46, q * h * .20, q * h * .15, 5, r) for u, v, q in C[:5]), l)
def pine(x, y, h, c=('#14506e', '#0d3558', '#2f8f98'), side=-1, n=5):
    w = h * .23; d = e = g = ''; shadow(x, y, h * .20, h * .035, .5)
    s.path(bx(x - h * .025, y - h * .12, h * .05, h * .12), '#3a1f55')
    for i in range(n):
        t = i / n; ww = w * (1 - t * .80); yb = y - h * (.10 + .80 * t); yt = y - h * (.10 + .80 * (t + 1.45 / n)) if i < n - 1 else y - h
        P = [(x, yt), (x + ww * .62, yb - (yb - yt) * .22), (x + ww, yb), (x + ww * .50, yb - h * .012), (x + ww * .22, yb + h * .012), (x, yb), (x - ww * .22, yb + h * .012), (x - ww * .50, yb - h * .012), (x - ww, yb), (x - ww * .62, yb - (yb - yt) * .22)]
        d += pl(P); q = -side; e += pl([(x, yt), (x + q * ww * .62, yb - (yb - yt) * .22), (x + q * ww, yb), (x + q * ww * .50, yb - h * .012), (x + q * ww * .22, yb + h * .012), (x + q * ww * .06, yb)]); g += pl([(x, yt), (x + side * ww * .62, yb - (yb - yt) * .22), (x + side * ww, yb), (x + side * ww * .56, yb - (yb - yt) * .24)])
    s.path(d, c[0]); s.path(e, c[1]); s.path(g, c[2])
def lamp(x, y, h):
    glow(x, y - h, h * .55, '#ffd98a', .75); s.path(f'M{num(x)} {num(y)}V{num(y-h)}', stroke='#2a1a5a', sw=max(2.4, h * .06)); s.circle(x, y - h, h * .13, '#fff3b0')
def sailboat(x, y, h, c='#ff5f8f', flip=False):
    with s.at(x, y, h / 100, 0, flip):
        s.path('M-4 -12V-104', stroke='#5a2a5e', sw=3.6); s.path('M0 -100C34 -70 44 -40 46 -16H0Z', '#fff6ee'); s.path('M0 -100C10 -70 14 -40 14 -16H0Z', '#ffd6e2'); s.path('M-8 -92C-30 -60 -38 -36 -40 -16H-8Z', c); s.path('M-8 -92C-16 -60 -18 -36 -18 -16H-8Z', dk(c, .25)); s.path('M-48 -12H54L42 6Q0 11 -34 6Z', '#fff0e0'); s.path('M-42 -1H48L42 6Q0 11 -34 6Z', '#c23a7a')
        s.path('M-36 14H40M-22 21H30M-30 28H8', stroke='#ffe6f0', sw=3, opacity=.7)

def hedge(x0, x1, y, h, c=('#1c6a80', '#2fa594', '#7fe0b4'), seed=1):
    """clipped bushes along a wall"""
    r = random.Random(seed); n = max(3, int((x1 - x0) / (h * .95))); X = [x0 + (x1 - x0) * (i + .5) / n for i in range(n)]
    s.path(''.join(puff(x, y - h * .42, h * .66, h * r.uniform(.50, .62), 8, r) for x in X) + bx(x0, y - h * .4, x1 - x0, h * .4), c[0]); s.path(''.join(puff(x, y - h * .54, h * .50, h * .36, 7, r) for x in X), c[1]); s.path(''.join(puff(x - h * .1, y - h * .68, h * .22, h * .14, 5, r) for x in X[::2]), c[2])
def blades(items, sw=None):
    """grass blades [(x, y, dx, h, w, colour)] as one path per colour"""
    g = {}
    for x, y, dx, h, w, c in items: g.setdefault(c, []).append(rp([('M', x - w / 2, y), ('Q', x + dx * .25 - w * .30, y - h * .62, x + dx, y - h), ('Q', x + dx * .35 + w * .42, y - h * .55, x + w / 2, y), 'Z']))
    for c, L in g.items(): s.path(''.join(L), c)
def bloom(kind, x, y, z, c, rot=0, sq=1):
    """a flower head, z = size across"""
    d, l = dk(c, .34), lighten(c, .55)
    with s.at(x, y, z / 100, rot):
        if sq != 1: s.raw(f'<g transform="scale(1 {sq})">')
        if kind == 'daisy':
            s.path(''.join(f'M{num(9*math.cos(a-.5))} {num(9*math.sin(a-.5))}Q{num(44*math.cos(a-.30))} {num(44*math.sin(a-.30))} {num(50*math.cos(a))} {num(50*math.sin(a))}Q{num(44*math.cos(a+.30))} {num(44*math.sin(a+.30))} {num(9*math.cos(a+.5))} {num(9*math.sin(a+.5))}Z' for a in [2 * math.pi * i / 11 for i in range(11)]), c)
            s.path(''.join(f'M{num(15*math.cos(a))} {num(15*math.sin(a))}L{num(34*math.cos(a))} {num(34*math.sin(a))}' for a in [2 * math.pi * i / 11 for i in range(11)]), stroke=d, sw=3.4); s.circle(0, 0, 16, '#ffb52e' if c != '#ffd23f' else '#ff7a3c'); s.path('M14 7A16 16 0 0 1 -10 12.5Q6 12 14 7Z', '#e0702a'); s.circle(-4, -5, 4.5, '#fff0a8')
        elif kind == 'cosmos':
            s.path(''.join(rp([('M', 8 * math.cos(a - .6), 8 * math.sin(a - .6)), ('Q', 40 * math.cos(a - .48), 40 * math.sin(a - .48), 50 * math.cos(a - .26), 50 * math.sin(a - .26)), ('L', 45 * math.cos(a - .10), 45 * math.sin(a - .10)), ('L', 51 * math.cos(a), 51 * math.sin(a)), ('L', 45 * math.cos(a + .10), 45 * math.sin(a + .10)), ('L', 50 * math.cos(a + .26), 50 * math.sin(a + .26)), ('Q', 40 * math.cos(a + .48), 40 * math.sin(a + .48), 8 * math.cos(a + .6), 8 * math.sin(a + .6)), 'Z']) for a in [2 * math.pi * i / 7 + .2 for i in range(7)]), c)
            s.path(''.join(f'M{num(12*math.cos(a))} {num(12*math.sin(a))}L{num(36*math.cos(a+o))} {num(36*math.sin(a+o))}' for i in range(7) for a in [2 * math.pi * i / 7 + .2] for o in (-.16, .16)), stroke=d, sw=3); s.circle(0, 0, 12.5, '#ffd23f'); s.path('M11 5A12.5 12.5 0 0 1 -8 9.5Q5 9 11 5Z', '#e0902a')
        else:       # tulip seen from the side, foot of the cup at (0, 44)
            s.path('M-34 -34Q-22 -30 -14 -14Q-8 -40 0 -52Q8 -40 14 -14Q22 -30 34 -34C44 0 36 44 0 46C-36 44 -44 0 -34 -34Z', d); s.path('M-34 -34Q-14 -26 -8 0Q-6 30 0 46C-36 44 -44 0 -34 -34Z', c); s.path('M0 -52C18 -30 20 20 0 46C-20 20 -18 -30 0 -52Z', c); s.path('M0 -52C18 -30 20 20 0 46C10 18 10 -26 0 -52Z', mix(c, d, .5)); s.path('M-28 -18Q-32 8 -20 26', stroke=l, sw=5)
        if sq != 1: s.raw('</g>')
def flower(kind, x, y, h, c, lean=0, z=70, leaf=('#2aa08c', '#167a80', '#7fe6b8'), seed=1):
    r = random.Random(seed); tx, ty = x + lean, y - h; cx_ = x + lean * .15; mid = lambda t: ((1 - t) ** 2 * x + 2 * t * (1 - t) * cx_ + t * t * tx, (1 - t) ** 2 * y + 2 * t * (1 - t) * (y - h * .55) + t * t * ty)
    w = max(4, z * .085); s.path(f'M{num(x)} {num(y)}Q{num(cx_)} {num(y-h*.55)} {num(tx)} {num(ty)}', stroke=leaf[1], sw=num(w * 1.5)); s.path(f'M{num(x-w*.3)} {num(y)}Q{num(cx_-w*.3)} {num(y-h*.55)} {num(tx-w*.3)} {num(ty)}', stroke=leaf[0], sw=num(w * .8))
    if kind == 'tulip':
        for q, L in ((-1, .78), (1, .62)): lx, ly = x + q * h * .22, y - h * L; s.path(f'M{num(x)} {num(y)}Q{num(x+q*h*.05)} {num(y-h*.45)} {num(lx)} {num(ly)}Q{num(x+q*h*.26)} {num(y-h*.25)} {num(x+q*4)} {num(y)}Z', leaf[0] if q < 0 else leaf[1]); s.path(f'M{num(x+q*3)} {num(y-4)}Q{num(x+q*h*.10)} {num(y-h*.40)} {num(lx)} {num(ly)}', stroke=leaf[2] if q < 0 else leaf[0], sw=num(max(2, w * .4)))
    else:
        for t, q in ((.30, 1), (.48, -1), (.66, 1)):
            a, b = mid(t); L = z * .62; ex, ey = a + q * L, b - L * .55; s.path(f'M{num(a)} {num(b)}Q{num(a+q*L*.35)} {num(b-L*.62)} {num(ex)} {num(ey)}Q{num(a+q*L*.66)} {num(b-L*.02)} {num(a)} {num(b)}Z', leaf[0] if q < 0 else leaf[1]); s.path(f'M{num(a)} {num(b)}Q{num(a+q*L*.5)} {num(b-L*.30)} {num(ex)} {num(ey)}', stroke=leaf[2], sw=num(max(1.6, w * .3)))
    ang = lean / max(h, 1) * 50; bloom(kind, tx, ty - (z * .40 if kind == 'tulip' else 0), z, c, ang + r.uniform(-10, 10), .86 if kind != 'tulip' else 1)
def fern(x, y, h, cols=('#1d8a8c', '#28a592', '#177680'), seed=1, n=6, spread=1.1, m=9):
    r = random.Random(seed)
    for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)):
        a = (i - (n - 1) / 2) / (n - 1) * 2 * spread; L = h * r.uniform(.82, 1.05) * (1 - .18 * abs(a)); tx, ty = x + math.sin(a) * L * .95, y - math.cos(a) * L * .86 + abs(a) * L * .10; cx_, cy_ = x + math.sin(a) * L * .34, y - L * (.80 - .12 * abs(a))
        pt = lambda t: ((1 - t) ** 2 * x + 2 * t * (1 - t) * cx_ + t * t * tx, (1 - t) ** 2 * y + 2 * t * (1 - t) * cy_ + t * t * ty); d = ''
        for j in range(1, m):
            t = .12 + .86 * j / m; (px, py), (qx, qy) = pt(t), pt(min(1, t + .02)); g = math.atan2(qy - py, qx - px); w = L * .27 * (1 - t) ** .72 * min(1, t * 3.4)
            for sd in (-1, 1): b = g + sd * 1.08; ex, ey = px + math.cos(b) * w, py + math.sin(b) * w; ox, oy = (px + ex) / 2, (py + ey) / 2; o = w * .26; d += rp([('M', px, py), ('Q', ox - math.sin(b) * o, oy + math.cos(b) * o, ex, ey), ('Q', ox + math.sin(b) * o, oy - math.cos(b) * o, px, py), 'Z'])
        c = cols[(i + seed) % len(cols)]; s.path(d, c); s.path(f'M{num(x)} {num(y)}Q{num(cx_)} {num(cy_)} {num(tx)} {num(ty)}', stroke=lighten(c, .14), sw=num(max(2.4, h * .017)))
def backpack(x, y, z, rot=0):
    """student's backpack with a rolled star map; x,y = middle of its foot"""
    a, b, c, l = '#ff8a3c', '#e2553f', '#a8325a', '#ffc58a'
    with s.at(x, y, z, rot):
        for q, w, h, cc, dd in ((-26, 20, 66, '#fff3dc', '#e0c8ec'), (4, 18, 50, '#bdf3ff', '#7fb6ee')): s.path(rr(q, -176 - h + 40, w, h, 5), cc); s.path(rr(q + w * .55, -176 - h + 40, w * .45, h, 4), dd); s.ellipse(q + w / 2, -176 - h + 41, w / 2, 5, '#fffaf0'); s.path(f'M{q+w/2-3} {-176-h+42}q3 -4 6 0', stroke='#b89ad8', sw=2)
        s.path('M-30 -168C-32 -196 32 -196 30 -168', stroke=c, sw=9); s.path('M62 -110C92 -100 94 -30 70 -14L58 -18C74 -36 74 -88 56 -98Z', c)
        s.path('M-64 -8C-74 -70 -72 -128 -52 -156C-30 -180 30 -180 52 -156C72 -128 74 -70 64 -8Q0 8 -64 -8Z', a); s.path('M20 -173C36 -170 46 -164 52 -156C72 -128 74 -70 64 -8Q40 0 10 1C48 -40 50 -120 20 -173Z', b); s.path('M-54 -60C-58 -100 -54 -130 -42 -146', stroke=l, sw=8)
        s.path('M-62 -112Q0 -92 62 -112', stroke=c, sw=6); s.path('M-10 -103H8V-84H-10Z', '#ffd76a'); s.path(rr(-46, -76, 92, 62, 14), b); s.path('M12 -76H32a14 14 0 0 1 14 14v34a14 14 0 0 1 -14 14H2Q24 -44 12 -76Z', c); s.path('M-46 -56Q0 -46 46 -56', stroke=l, sw=5); s.circle(-16, -34, 13, '#7a4ff0'); s.path('M-16 -40a6 6 0 1 1 -5 9', stroke='#ffe27a', sw=3.5)
def hedgehog(x, y, z, flip=False):
    """hedgehog looking up at the sky, facing right; x,y = ground"""
    q0, q1, q2 = '#8a5488', '#5f3676', '#d79cab'
    with s.at(x, y, z, 0, flip):
        r = random.Random(5); d = e = ''
        for i in range(15):
            a = math.radians(178 + i * 11.5); d += pl([(-12 + 50 * math.cos(a - .16), -34 + 40 * math.sin(a - .16)), (-12 + 74 * math.cos(a), -34 + 62 * math.sin(a)), (-12 + 50 * math.cos(a + .16), -34 + 40 * math.sin(a + .16))])
        s.path(d + 'M-68 -4C-78 -56 -46 -90 -8 -88C30 -86 44 -50 40 -4Z', q1); s.path('M-60 -8C-68 -52 -40 -80 -8 -79C22 -77 34 -48 30 -8Z', q0)
        for i in range(22): a, b = r.uniform(-54, 20), r.uniform(-68, -18); e += pl([(a, b), (a - 9, b - 12), (a + 5, b - 3)])
        s.path(e, q2); s.path('M8 -6C10 -30 30 -40 46 -30C54 -20 50 -6 40 -3Z', '#e6b4b4'); s.raw('<g transform="rotate(-20 30 -34)">'); s.path('M14 -6C8 -44 22 -70 46 -66C58 -64 62 -56 76 -58C84 -56 82 -46 74 -42C66 -26 58 -6 40 -3Z', '#ffe2c4'); s.path('M14 -6C18 -20 42 -14 66 -30C60 -14 52 -4 40 -3Z', '#e6b4b4'); s.circle(80, -54, 6.5, '#3a1c50'); s.circle(78, -56, 2, '#ffffff'); s.ellipse(52, -52, 5.5, 7.5, NIGHT); s.circle(53.5, -55, 2.3, '#ffffff'); s.path('M62 -38q7 1 9 -5', stroke='#7a2a4a', sw=3); s.circle(22, -62, 9.5, '#d99a9a'); s.circle(22, -62, 5.5, '#ffc4bc'); s.ellipse(48, -38, 6, 4, '#ff8fb4', opacity=.8); s.raw('</g>')
        s.path(rr(-34, -9, 20, 11, 5) + rr(22, -9, 20, 11, 5), '#e6b4b4')

# ================================================================ the five friends, placed for the wide picture
EYE, TUBE, TZ = (1345, 776), -72, .86                      # telescope: end of the eyepiece, direction in degrees, size
_a = math.radians(TUBE); PIV = (EYE[0] + 202 * TZ * math.cos(_a), EYE[1] + 202 * TZ * math.sin(_a))
FEET = [(1318, 948), (1412, 922), (1486, 952)]
KNOB = (1392, 750)
def leader(x, y, z=310, rot=4):
    """yellow: the big one, beside the telescope"""
    k = 'H200'; p = at(x, y, z, rot); g = z / 200
    shadow(x + 6, y + 172 * g, 165 * g, 21 * g)
    for q, sx in ((-1, -40), (1, 40)): limb([p(sx, 92), p(sx * 1.05, 118), (x + sx * 1.12 * g, y + 141 * g)], z, k, 20, 1); shoe(x + sx * 1.12 * g, y + 141 * g, z, 0, q < 0, '#ff4f8b')
    limb([p(-94, 20), p(-152, 40), p(-150, 92), p(-108, 90)], z, k, 19, 1); limb([p(90, 44), p(118, 68), p(144, 64), KNOB], z, k, 19, 1)
    chip(x, y, z, k, rot, 1, 'delight', (4, -7), 1.2, .8, pins=())
    with s.at(x, y, g, rot): hat_grad(5)
    glove(*p(-112, 92), z, 8, 'grip')
def dreamer(x, y, z=188, rot=-53):
    """pink: on its back on the blanket, hands behind the head"""
    k = 'B200'; p = at(x, y, z, rot); g = z / 225
    limb([p(-80, -20), p(-140, -34), p(-138, -96), p(-84, -122)], z, k, 19, 1); limb([p(84, -16), p(120, -24), p(114, -74), p(72, -108)], z, k, 19, 1)
    f = lambda u, v: (x + u * g, y + v * g)
    limb([p(-28, 90), f(100, 62), f(140, 40), f(150, 62), f(158, 100)], z, k, 20, 1); shoe(*f(159, 101), z * .95, 4, False, '#2ab5ff', kind='sock')
    limb([p(40, 86), f(140, 8), f(184, 4), f(210, 30)], z, k, 20, 1); shoe(*f(212, 32), z * .95, -60, False, '#2ab5ff', kind='sock')
    chip(x, y, z, k, rot, 1, 'dreamy', (5, -3), 1.08, .85, pins=())
    with s.at(x, y, z / 200, rot): hat_night()

def catcher(x, y, z, rot, toe, hand, back):
    """mint, drawn as in the portrait (net to the left); placed inside Mirror so that it reaches to the right"""
    k = 'GH200'; p = at(x, y, z, rot); g = z / 200; a = math.radians(-54); ankle = (toe[0] + g * (54 * math.cos(a) + 21 * math.sin(a)), toe[1] + g * (54 * math.sin(a) - 21 * math.cos(a)))
    limb([p(36, 92), p(44, 126), p(64, 146), p(90, 140)], z, k, 20, 1); shoe(*p(92, 139), z, -66, True, '#ff4f8b')
    limb([p(-34, 90), ((p(-34, 90)[0] + ankle[0]) / 2 - 3, (p(-34, 90)[1] + ankle[1]) / 2), (ankle[0], ankle[1] + 4)], z, k, 20, 1); shoe(*ankle, z, -54, True, '#ff4f8b')
    limb([p(90, 14), p(118, 10), back], z, k, 19, 1)
    limb([p(-90, 16), p(-136, 8), p(-142, -50), hand], z, k, 19, 1)
    chip(x, y, z, k, rot, 1, 'joy', (-5, -6.5), 1.08, .7, pins=())
    with s.at(x, y, z / 200, rot): hat_propeller()
    glove(*back, z, 20, 'grip')

def pourer(x, y, z, kx, ky):
    """white: sits in the grass and pours cocoa; placed inside Mirror, so the pot is on the right"""
    k = 'H100'; p = at(x, y, z, 0); g = z / 200
    shadow(x, y + 118 * g, 165 * g, 22 * g)
    limb([p(-88, 16), p(-112, -20), p(-132, -40), (kx + 6, ky - 6)], z, k, 19, 1); limb([p(90, 22), p(124, 34), p(128, 66), p(94, 78)], z, k, 19, 1)
    chip(x, y, z, k, 0, 1, 'care', (-6, 4), 1.08, .75, pins=())
    with s.at(x, y, g): hat_bobble(); scarf(side=1)
    for q in (-1, 1):                                      # boots, seen from below
        with s.at(*p(q * 45, 97), g, q * 13):
            s.path('M0 -39C19 -39 28 -25 26 -3C24 21 16 33 0 33C-16 33 -24 21 -26 -3C-28 -25 -19 -39 0 -39Z', '#7a4ff0'); s.path('M6 -38.5C21 -36 28 -23 26 -3C24 21 16 33 0 33C14 24 20 4 19 -12C18.5 -24 14 -33 6 -38.5Z', '#4d2bb8'); s.path('M-19 -24Q-14 -33 -4 -34', stroke='#b79bff', sw=5)
            s.path('M0 -28C15 -28 22 -16 20 1C18 21 12 30 0 30C-12 30 -18 21 -20 1C-22 -16 -15 -28 0 -28Z', '#6b3a2a'); s.path('M0 -22C11 -22 16.5 -13 15 0C13.5 16 9 24.5 0 24.5C-9 24.5 -13.5 16 -15 0C-16.5 -13 -11 -22 0 -22Z', '#a9623c'); s.path('M-8 -13H8M-11 -4H11M-11 5H11M-7 17H7', stroke='#6b3a2a', sw=4.4)
    glove(*p(94, 78), z, 150, 'grip')
    a = math.radians(-34); lip = lambda u, v: (kx + .86 * g * (u * math.cos(a) - v * math.sin(a)), ky + .86 * g * (u * math.sin(a) + v * math.cos(a))); (ux, uy), (lx, ly) = lip(-90, 45), lip(-100, 50); cocoa(ux, uy, lx, ly, lx - 7, MUGY, .72)
    kettle(kx, ky, .86 * g, -34); glove(kx, ky - 5, z, -110, 'grip')

def kid(x, y, z):
    """orange: the smallest, points at the star in the net"""
    k = 'B300'; p = at(x, y, z, 0); g = z / 200
    shadow(x, y + 171 * g, 120 * g, 17 * g)
    for q in (-1, 1): limb([p(q * 36, 92), p(q * 38, 118), p(q * 40, 138)], z, k, 20, -1); shoe(*p(q * 40, 139), z, 0, q < 0, '#3f7dff', '#fff3d6', kind='boot')
    limb([p(94, 10), p(130, -2), p(132, -62), p(116, -116)], z, k, 19, -1); limb([p(-94, 24), p(-146, 14), p(-146, -64), p(-96, -104)], z, k, 19, -1)
    chip(x, y, z, k, 0, -1, 'wonder', (3, -8), 1.2, .75, pins=())
    with s.at(x, y, g): hat_goggles()
    glove(*p(-92, -108), z, -30, 'grip'); glove(*p(116, -120), z, -98, 'point')

# ================================================================ the wide valley
HZ = 754                                                   # far shore of the lake
SKYC = [(0, '#1c0c4e'), (200, '#1f0d58'), (400, '#28126c'), (560, '#351883'), (680, '#481e95'), (760, '#64289f')]
def sky():
    s.rect(-2, -2, 2004, HZ + 30, fade('l', [(y / 760, c, 1) for y, c in SKYC], x1=0, y1=0, x2=0, y2=760, user=True))
    s.ellipse(1560, 60, 820, 560, fade('r', [(0, '#090228', .92), (.45, '#0b0330', .78), (.75, '#120640', .36), (1, '#1c0c4e', 0)], cx=.5, cy=.5, r=.5))
    s.ellipse(1440, 800, 1180, 440, fade('r', [(0, '#ff5f8a', .98), (.22, '#e24a98', .88), (.45, '#aa36a6', .62), (.72, '#7028a2', .28), (1, '#4a1c94', 0)], cx=.5, cy=.5, r=.5))
def last_light(): s.ellipse(1440, HZ, 760, 150, fade('r', [(0, '#fff0b8', .95), (.33, '#ffd07a', .75), (.66, '#ff9a86', .34), (1, '#ff7f9a', 0)], cx=.5, cy=.5, r=.5))
def evening_clouds():
    for cx_, cy_, w, h, c, o in ((1440, 676, 420, 12, '#ff9ab4', .5), (1180, 662, 360, 10, '#e86fb0', .35), (1760, 664, 380, 11, '#ef7cb6', .4), (1500, 706, 300, 10, '#ffc49a', .7), (1900, 690, 300, 10, '#e570b2', .35), (930, 706, 330, 8, '#b04aae', .4), (560, 712, 420, 8, '#6d35a8', .5), (180, 708, 380, 8, '#5a2c9c', .5)):
        a, b = cx_ - w / 2, cx_ + w / 2; s.path(f'M{num(a)} {cy_}C{num(a+w*.2)} {num(cy_-h*.4)} {num(a+w*.3)} {num(cy_-h)} {num(cx_-w*.06)} {num(cy_-h)}S{num(cx_+w*.22)} {num(cy_-h*.3)} {num(b)} {num(cy_-h*.1)}C{num(b-w*.2)} {num(cy_+h*.5)} {num(cx_+w*.1)} {num(cy_+h*.8)} {num(cx_-w*.05)} {num(cy_+h*.7)}S{num(a+w*.2)} {num(cy_+h*.2)} {num(a)} {cy_}Z', c, opacity=o)
def across(*st): return fade('l', [(x / 2000, c, 1) for x, c in st], x1=0, y1=0, x2=2000, y2=0, user=True)
def mountains():
    def range_(F, base, fill, lit, sh, rib, op):
        s.path(pl(F + [(F[-1][0], base), (F[0][0], base)]), fill); d = e = ''
        for (a, b), (u, v), (w, z) in zip(F, F[1:], F[2:]):
            if v < b and v < z:                            # a peak: the side that looks at the heart of the galaxy is lit
                q = 1 if u < 1450 else -1; far = (w, z) if q > 0 else (a, b); near = (a, b) if q > 0 else (w, z); k = rib * min(1, (max(b, z) - v) / 26)
                d += pl([(u, v), (u + (far[0] - u) * .96, v + (far[1] - v) * .96), (u + (far[0] - u) * .55, v + (far[1] - v) * .55 + k * .5), (u + q * 16, v + k * 1.3), (u + q * 5, v + k * .85), (u + q * 10, v + k * .45)])
                e += pl([(u, v), (u + (near[0] - u) * .94, v + (near[1] - v) * .94), (u + (near[0] - u) * .5, v + (near[1] - v) * .5 + k * .7), (u - q * 11, v + k * 1.5), (u - q * 3, v + k * .95), (u - q * 9, v + k * .5)])
        s.path(e, sh, opacity=op); s.path(d, lit, opacity=op)
    range_([(-20, 746), (70, 724), (150, 740), (262, 720), (330, 738), (430, 726), (520, 742), (618, 722), (700, 740), (796, 714), (870, 734), (964, 708), (1050, 730), (1134, 700), (1220, 724), (1306, 692), (1400, 722), (1484, 708), (1560, 728), (1652, 690), (1730, 716), (1816, 676), (1900, 704), (2020, 668)], HZ + 6,
           across((0, '#2b1573'), (700, '#40208c'), (1080, '#8d3da9'), (1330, '#e07aa6'), (1500, '#f29aa2'), (1700, '#c765ac'), (2000, '#8a44a8')), across((0, '#41228c'), (800, '#6a37a6'), (1300, '#ffb9c6'), (1700, '#ffb0c4'), (2000, '#c07ac0')), across((0, '#231068'), (900, '#4a228c'), (1400, '#b256a6'), (2000, '#6a3498')), 40, .8)
def far_shore():
    """a college town on the far shore, tiny, with its windows lit"""
    r = random.Random(12); C2 = across((420, '#2a1470'), (900, '#3f1f88'), (1200, '#5a2a9a'), (1480, '#7038a6'), (1800, '#5a2c94'))
    s.path(sm([(380, HZ + 6), (520, HZ - 6), (700, HZ - 9), (900, HZ - 6), (1100, HZ - 10), (1300, HZ - 7), (1500, HZ - 10), (1700, HZ + 6)], False) + 'z', C2); d = e = f = ''; W = []
    B = [(470, 16, 14, 'f'), (492, 20, 11, 'g'), (520, 14, 22, 'f'), (540, 12, 30, 't'), (562, 22, 15, 'g'), (590, 16, 24, 'f'), (616, 30, 16, 'd'), (648, 14, 20, 'f'), (668, 11, 34, 't'), (690, 20, 14, 'g'), (716, 18, 26, 'f'), (738, 12, 18, 'f'), (764, 24, 14, 'g'), (792, 14, 24, 'f'), (812, 12, 32, 't'), (836, 22, 16, 'f'), (866, 30, 18, 'd'), (898, 14, 27, 'f'), (918, 18, 15, 'g'), (944, 16, 30, 'f'), (966, 12, 40, 't'), (990, 22, 20, 'g'),
         (1330, 20, 30, 'f'), (1352, 14, 44, 't'), (1376, 22, 24, 'g'), (1404, 18, 38, 'f'), (1428, 26, 22, 'd'), (1456, 14, 40, 'f'), (1474, 12, 52, 't'), (1498, 22, 28, 'f'), (1524, 26, 22, 'g'), (1552, 14, 36, 'f')]
    for x, w, h, k in B:
        y = HZ + 2 - h; d += bx(x - w / 2, y, w, h)
        if k == 't': d += pl([(x - w / 2 - 1.5, y), (x, y - w * 1.1), (x + w / 2 + 1.5, y)])
        if k == 'g': d += pl([(x - w / 2 - 2, y), (x, y - w * .34), (x + w / 2 + 2, y)])
        if k == 'd': d += f'M{num(x-w*.34)} {num(y)}a{num(w*.34)} {num(w*.36)} 0 0 1 {num(w*.68)} 0z' + bx(x - 1.2, y - w * .36 - 7, 2.4, 8)
        if k in 'ft': e += bx(x + w * .12, y, w * .38, h)
        for i in range(int((w - 2) // 5)):
            for j in range(int((h - 4) // 6.5)):
                if r.random() < .55: W.append((x - w / 2 + 2.4 + i * 5, y + 3.6 + j * 6.5))
    s.path(d, C2); s.path(e, '#1c0c58', opacity=.35); s.path(''.join(bx(a, b, 2.5, 3.2) for a, b in W if a < 1010), '#ffce6a'); s.path(''.join(bx(a, b, 2.5, 3.2) for a, b in W if a >= 1010), LIT)
    return W
def lake(W=()):
    s.rect(-2, HZ, 2004, 200, fade('l', [(0, '#8a46b0', 1), (.05, '#6a37a6', 1), (.2, '#472c98', 1), (.5, '#2f2a88', 1), (1, '#1d2470', 1)], x1=0, y1=HZ, x2=0, y2=HZ + 190, user=True))
    s.ellipse(1470, HZ + 14, 620, 96, fade('r', [(0, '#ffe09a', .95), (.35, '#ffab88', .8), (.68, '#e2679f', .42), (1, '#a04ab4', 0)], cx=.5, cy=.5, r=.5))
    r = random.Random(8); rows = {}; y = HZ + 3
    while y < 930:
        q = (y - HZ) / 180; h = 1.2 + 3.6 * q
        for _ in range(int(64 - 24 * q)):
            x = r.uniform(300, 1640); w = (9 + 46 * q) * r.uniform(.5, 1.5); gl = math.exp(-((x - 1470) / (110 + 120 * q)) ** 2); v = math.exp(-((x - 900) / 330) ** 2)
            if r.random() < .8 * gl: c = r.choice(['#fff3c4', '#ffe08a', '#ffc2a0', '#ffb0c8'])
            elif r.random() < .30 * v: c = r.choice(['#b06ad8', '#8f6fe6', '#d07ac8', '#7f86e8'])
            elif r.random() < .30: c = r.choice(['#5c48b8', '#4a3cae', '#6a4fc4', '#3a3aa4'])
            else: continue
            rows.setdefault((c, round(h * 2) / 2, .75), []).append(f'M{num(x-w/2)} {num(y)}h{num(w)}')
        y += 3.4 + 6.5 * q
    for a, b in W:                                        # the lit windows leave gold on the water
        if a > 1010 or r.random() < .62: continue
        y = HZ + 6 + r.uniform(0, 5)
        for i in range(r.randint(2, 4)): w = r.uniform(4, 9) * (1 + i * .16); rows.setdefault(('#ffc870', 1.6 + .25 * i // .5 * .5, .62), []).append(f'M{num(a-w/2+r.uniform(-2,2))} {num(y)}h{num(w)}'); y += 5 + i * 2.2
    for (c, h, o), L in rows.items(): s.path(''.join(L), stroke=c, sw=num(h), opacity=o)
def left_bank():
    T = [(-30, 788), (110, 786), (260, 792), (400, 806), (500, 824), (566, 846)]; SH = 'Q586 856 556 866Q470 884 380 900L-30 960'
    s.path(sm(T, False) + SH + 'Z', fade('l', [(0, '#23407c', 1), (.4, '#1a2a66', 1), (1, '#121b52', 1)], x1=0, y1=786, x2=0, y2=930, user=True)); s.path(sm(T, False), stroke='#4a79a8', sw=3.4); s.path('M566 846' + 'Q586 856 556 866Q470 884 380 900', stroke='#a06a9c', sw=4)
    def draw():
        shadow(130, 850, 130, 8, .4); gothic(130, 848, .40, True); hedge(34, 98, 853, 13, seed=4); hedge(162, 226, 853, 13, seed=6)
        shadow(300, 852, 76, 6, .4); brickhall(298, 850, .42, True); hedge(238, 268, 855, 13, seed=8); hedge(330, 362, 855, 13, seed=9)
        shadow(428, 856, 30, 5, .4); campanile(426, 854, .262, True); hedge(446, 492, 858, 13, seed=11); hedge(396, 410, 857, 12, seed=12)
        for x, y, h, c in ((244, 858, 58, 'plum'), (374, 860, 60, 'rose'), (510, 862, 50, 'teal'), (24, 862, 74, 'teal'), (398, 866, 34, 'gold')): round_tree(x, y, h, c, int(x), 1)
    dim(draw, .46, '#1c0f60', keep=(LIT, LIT2, '#fff3b8', '#ffd76a'))
    glow(466, 852, 26, '#ffd98a', .6); s.path('M466 868V846', stroke='#140a48', sw=2.2); s.circle(466, 845, 3.4, '#fff3b0'); s.ellipse(466, 869, 34, 6, fade('r', [(0, '#ffe39a', .4), (1, '#ffe39a', 0)], cx=.5, cy=.5, r=.5))
def right_bank():
    T = [(1440, 822), (1560, 804), (1690, 776), (1800, 742), (1900, 712), (2030, 692)]
    s.path(sm(T, False) + 'V1010H1440Z', fade('l', [(0, '#3f93a8', 1), (.35, '#286c96', 1), (1, '#1d3a78', 1)], x1=0, y1=692, x2=0, y2=900, user=True)); s.path(sm(T, False), stroke='#a6e6de', sw=4)
    pine(1880, 722, 118); pine(1990, 700, 160); pine(1858, 730, 84)
    shadow(1938, 712, 70, 7, .45); observatory(1934, 710, .52)
    hedge(1880, 1904, 718, 14, seed=3)
    for x, y, h, c in ((1842, 776, 74, 'gold'), (1962, 800, 130, 'rose'), (1896, 804, 104, 'plum'), (2004, 860, 150, 'teal'), (1920, 872, 104, 'coral'), (1850, 842, 86, 'teal')): round_tree(x, y, h, c, int(x))

# ================================================================ the hill in front
CREST = [(-30, 918), (150, 906), (350, 892), (560, 872), (760, 850), (960, 830), (1160, 816), (1360, 808), (1560, 808), (1760, 806), (2030, 800)]
def crest(x): return float(np.interp(x, *zip(*spline(CREST, 8))))
LAMPX, LAMPY = 1346, 962
def warmth(x, y): return max(0., 1 - math.hypot((x - LAMPX) / 470, (y - LAMPY - 8) / 120))         # how much lantern light reaches a spot
def grass_color(r, x, y, lift=0):
    q = warmth(x, y) + r.uniform(-.10, .10) + lift
    if q > .62: return r.choice(['#d8ec62', '#b4e05a', '#8fd660'])
    if q > .36: return r.choice(['#8fd660', '#5cc26c', '#45ad72'])
    if q > .12: return r.choice(['#3fa678', '#2b927a', '#23807c'])
    return r.choice(['#1a6c7a', '#175f74', '#15566e', '#1f7c80'] if x > 640 else ['#174f70', '#14466a', '#1a5a76', '#113c62'])
def hidden(x, y): return 1030 < x < 1330 and 868 < y < 930 or 1420 < x < 1600 and y < 955 or 1650 < x < 1815 and y < 925 or 660 < x < 1080 and 885 < y < 980          # behind the friends or under the blanket
def meadow():
    d = sm(CREST, False); s.path(d + 'V1010H-30Z', across((0, '#123a62'), (500, '#135070'), (1000, '#17707c'), (1700, '#1c8080'), (2000, '#176a78'))); s.path(d + 'V1010H-30Z', fade('l', [(0, '#0a2b50', 0), (1, '#08204a', .85)], x1=0, y1=850, x2=0, y2=1000, user=True))
    r = random.Random(21)
    blades([(x + r.uniform(-3, 3), crest(x) + 5, r.uniform(-7, 7), r.uniform(9, 21), r.uniform(3.6, 6), r.choice(['#1f8a82', '#2aa08c', '#1a7a7c'] if x > 700 else ['#17607a', '#1a6c80', '#14506e'])) for x in range(-6, 2010, 6)])
    blades([(x + r.uniform(-4, 4), crest(x) + 6, r.uniform(-8, 8), r.uniform(8, 17), r.uniform(3, 5), r.choice(['#5fd6a8', '#8ff0c0', '#45bf9c'] if x > 900 else ['#2f8f98', '#3fa8a0', '#287e92'])) for x in range(0, 2010, 17)])
    s.ellipse(LAMPX, LAMPY + 6, 560, 128, fade('r', [(0, '#e8f06a', .92), (.30, '#a4dc5c', .72), (.58, '#4fb878', .42), (.82, '#23908a', .16), (1, '#23908a', 0)], cx=.5, cy=.5, r=.5))
    it = []
    for _ in range(560):
        x = r.uniform(-5, 2005); y = r.uniform(840, 996); y = max(y, crest(x) + 22); q = (y - 830) / 170; n = r.choice((2, 3, 3, 4))
        if hidden(x, y): continue
        for i in range(n): it.append((x + (i - n / 2) * 3.4 * (1 + q), y, (i - (n - 1) / 2) * 6 * (.6 + q) + r.uniform(-3, 3), (7 + 14 * q) * r.uniform(.7, 1.2), 2.6 + 2.4 * q, grass_color(r, x, y)))
    it.sort(key=lambda t: t[1]); blades(it)
W_, Y_, M_, K_, O_ = '#fff3ff', '#ffd23f', '#5ff0d0', '#ff7ab8', '#ff6a3c'      # flowers in the five star colors
def front():
    """grass and flowers at our feet"""
    r = random.Random(33); it = []
    tall = lambda x: 26 * step((600 - x) / 420) + 34 * step((x - 1800) / 160)
    for x in range(-10, 2012, 6): it.append((x + r.uniform(-3, 3), 1006, r.uniform(-9, 9), r.uniform(12, 24) + tall(x) * r.uniform(.6, 1.1), r.uniform(5, 8), r.choice(['#0c3f62', '#0b3558', '#0e4a68', '#0c4060'])))
    blades(it); it = []
    for x in range(4, 2000, 21): it.append((x + r.uniform(-7, 7), 1006, r.uniform(-8, 8), r.uniform(12, 22) + tall(x) * r.uniform(.4, .8), r.uniform(4, 6), r.choice(['#1a7480', '#1f8a8a', '#176a7a'])))
    blades(it)
    fern(40, 1008, 110, seed=2); fern(236, 1010, 78, seed=7); fern(1978, 1008, 130, seed=5); fern(1866, 1010, 84, seed=9)
    for a in (('tulip', 72, 1008, 112, K_, -5, 52), ('daisy', 118, 1008, 90, W_, 8, 50), ('tulip', 164, 1008, 74, O_, 5, 42), ('cosmos', 22, 1008, 70, Y_, -2, 46), ('daisy', 214, 1008, 52, M_, 5, 38), ('cosmos', 286, 1008, 66, K_, 5, 40), ('tulip', 336, 1008, 60, Y_, -4, 36), ('daisy', 392, 1008, 40, W_, 4, 34), ('cosmos', 452, 1008, 34, O_, 3, 30),
              ('tulip', 1938, 1008, 124, Y_, 6, 54), ('cosmos', 1896, 1008, 74, K_, -6, 46), ('daisy', 1984, 1008, 84, W_, 0, 50), ('tulip', 1842, 1008, 58, W_, -4, 38), ('daisy', 1806, 1008, 34, M_, -3, 32)): flower(*a)
def small_flowers():
    for x, y, z, c in ((70, 928, 12, W_), (92, 938, 10, W_), (300, 918, 11, K_), (322, 928, 9, K_), (470, 908, 12, M_), (520, 936, 13, Y_), (540, 948, 10, Y_), (1172, 988, 14, K_), (1192, 978, 11, K_), (1272, 984, 13, Y_), (1836, 862, 11, Y_), (1856, 876, 13, W_), (1790, 846, 10, M_)):
        q = (y - 830) / 170; s.path(f'M{x} {num(y+z*1.1)}Q{num(x+1)} {num(y+z*.5)} {x} {y}', stroke='#2aa08c', sw=num(1.6 + q)); s.path(''.join(ball(x + z * .32 * math.cos(a), y + z * .28 * math.sin(a), z * .25, z * .21) for a in [2 * math.pi * k / 5 + x for k in range(5)]), c); s.circle(x, y, z * .15, '#ffb52e' if c != Y_ else '#ff7a3c')
NET = (1780, 428, 57, 21, 9, 106)                           # star net: centre of the hoop, half axes, tilt, depth of the bag
CAUGHT = (1781, 477, 25, 'H200')                            # the star in the net: x, y, size, family
YELLOW, PINK, MINT, WHITE, ORANGE = (1170, 701), (822, 866), (1602, 650), (1502, 862), (1732, 800)          # where the friends are: middle of each body
MUGY = 934                                                 # top of the mug under the spout

# ================================================================ tools for the star chart
def step(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def distance(mask):
    """exact distance, in units, from every cell to the nearest marked cell (two passes of lower envelopes of parabolas)"""
    INF = 1e12
    def line(f):
        n = len(f); fl = f.tolist(); v = [0] * n; z = [0.] * (n + 1); k = -1
        for q in range(n):
            if fl[q] >= INF: continue
            while k >= 0:
                p = v[k]; x = ((fl[q] + q * q) - (fl[p] + p * p)) / (2 * q - 2 * p)
                if x > z[k]: break
                k -= 1
            k += 1; v[k] = q; z[k] = x if k else -INF; z[k + 1] = INF
        if k < 0: return np.full(n, INF)
        d = np.empty(n); k = 0
        for q in range(n):
            while z[k + 1] < q: k += 1
            d[q] = (q - v[k]) ** 2 + fl[v[k]]
        return d
    f = np.where(mask, 0., INF); f = np.stack([line(f[:, i]) for i in range(f.shape[1])], 1); f = np.stack([line(r) for r in f], 0)
    return np.sqrt(np.minimum(f, 1e10)) * G
def hilbert(x, y, bits=9):
    x, y = x.copy(), y.copy(); d = np.zeros_like(x); s_ = 1 << (bits - 1)
    while s_:
        rx = (x & s_) > 0; ry = (y & s_) > 0; d += s_ * s_ * ((3 * rx) ^ ry); f = ~ry & rx; x[f] = s_ - 1 - (x[f] & (s_ - 1)); y[f] = s_ - 1 - (y[f] & (s_ - 1)); g = ~ry; x[g], y[g] = y[g].copy(), x[g].copy(); x &= s_ - 1; y &= s_ - 1; s_ >>= 1
    return d
def neighbours(X, Y, R):
    """index pairs of stars closer than R"""
    c = (np.floor(X / R).astype(int) + 1) + (np.floor(Y / R).astype(int) + 1) * 4096; o = np.argsort(c, kind='stable'); cs = c[o]; I = []; J = []
    for off in (0, 1, 4095, 4096, 4097):
        a = np.searchsorted(cs, c + off, 'left'); b = np.searchsorted(cs, c + off, 'right'); n = b - a; i = np.repeat(np.arange(len(X)), n); k = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + np.repeat(a, n); j = o[k]
        if off == 0: m = j > i; i, j = i[m], j[m]
        d = np.hypot(X[i] - X[j], Y[i] - Y[j]); m = d < R; I.append(i[m]); J.append(j[m])
    return np.concatenate(I), np.concatenate(J)
def contours(F, x0, y0, g, t):
    """closed outlines of the area where F > t (marching squares), as lists of points"""
    F = np.pad(F, 1, constant_values=-1e3); H, W = F.shape; seg = {}
    P = lambda i, j, i2, j2: (j + (j2 - j) * (q := (t - F[i, j]) / (F[i2, j2] - F[i, j])), i + (i2 - i) * q)
    B = F > t; act = np.nonzero((B[:-1, :-1].astype(int) + B[1:, :-1] + B[:-1, 1:] + B[1:, 1:]) % 4 != 0)
    for i, j in zip(*[a.tolist() for a in act]):
        c = (B[i, j] << 3) | (B[i, j + 1] << 2) | (B[i + 1, j + 1] << 1) | int(B[i + 1, j]); T, Rr, Bo, Le = ('h', i, j), ('v', i, j + 1), ('h', i + 1, j), ('v', i, j)
        for a, b in {1: [(Le, Bo)], 2: [(Bo, Rr)], 3: [(Le, Rr)], 4: [(Rr, T)], 5: [(Le, T), (Rr, Bo)], 6: [(Bo, T)], 7: [(Le, T)], 8: [(T, Le)], 9: [(T, Bo)], 10: [(T, Rr), (Bo, Le)], 11: [(T, Rr)], 12: [(Rr, Le)], 13: [(Rr, Bo)], 14: [(Bo, Le)]}[int(c)]: seg[a] = b
    out = []
    while seg:
        a, b = seg.popitem(); loop = [a]
        while b in seg: loop.append(b); b = seg.pop(b)
        pts = [P(i, j, i, j + 1) if k == 'h' else P(i, j, i + 1, j) for k, i, j in loop]; out.append([(x0 + (x - 1) * g, y0 + (y - 1) * g) for x, y in pts])
    return out

# ================================================================ the Milky Way
G = 4; GW, GH = 500, 150                                   # the star chart is planned on a grid of 4 x 4 units, down to y = 600
GX, GY = np.meshgrid((np.arange(GW) + .5) * G, (np.arange(GH) + .5) * G)
CORE = (1462, 250); SHAPE = dict(b=.315, tilt=-19, q=.50, r0=46)      # heart of the swirl; pitch of the arms, tilt, flatness, size
FIXED = [CAUGHT]                                           # the star in the net has a place of its own; the rest are placed by the chart
BRIGHT = 150                                               # so many stars are big and keep their neighbours at a distance
# FREE: for every 4 units of height the stretches of open sky, measured on the picture itself by refresh(); rows that are not listed are open all the way
#FREE<
FREE = ('388:0-1412,1420-2000;392:0-1408,1444-2000;396:0-1408,1460-2000;400:0-1408,1472-1736,1792-2000;404:0-1408,1484-1724,1808-2000;408:0-1408,1492-1720,1816-2000;412:0-1408,1500-1716,182'
        '4-2000;416:0-1196,1224-1404,1508-1716,1832-2000;420:0-1176,1232-1404,1516-1716,1836-2000;424:0-1156,1236-1404,1516-1716,1840-2000;428:0-1136,1244-1404,1516-1716,1844-2000;432:0-112'
        '0,1252-1400,1516-1716,1844-2000;436:0-1100,1260-1400,1516-1716,1844-2000;440:0-1080,1264-1400,1508-1716,1844-2000;444:0-1060,1272-1396,1508-1716,1840-2000;448:0-1040,1280-1396,1508'
        '-1716,1840-2000;452:0-1020,1288-1396,1504-1564,1600-1716,1836-2000;456:0-1004,1292-1396,1504-1556,1616-1660,1680-1716,1836-2000;460:0-1000,1300-1392,1504-1552,1640-1644,1696-1720,1'
        '836-2000;464:0-1000,1308-1392,1500-1552,1704-1720,1836-2000;468:0-1000,1316-1392,1500-1560,1712-1720,1832-2000;472:0-1000,1320-1396,1500-1564,1716-1720,1832-2000;476:0-1008,1328-13'
        '96,1496-1576,1620-1624,1640-1644,1716-1720,1832-2000;480:0-1016,1336-1392,1496-1624,1640-1660,1712-1720,1828-2000;484:0-1024,1344-1392,1492-1624,1636-1724,1828-2000;488:0-1028,1348'
        '-1396,1492-1624,1636-1724,1824-2000;492:0-1036,1356-1392,1492-1580,1636-1724,1824-2000;496:0-1036,1364-1392,1488-1568,1652-1724,1820-2000;500:0-1032,1372-1392,1480-1560,1660-1724,1'
        '816-2000;504:0-1032,1048-1060,1376-1388,1480-1552,1668-1724,1816-2000;508:0-1032,1048-1064,1384-1388,1480-1548,1676-1724,1812-2000;512:0-1032,1048-1072,1476-1544,1684-1724,1808-200'
        '0;516:0-1028,1048-1080,1472-1544,1688-1724,1804-2000;520:0-1028,1044-1088,1472-1540,1692-1724,1800-2000;524:0-1028,1044-1092,1472-1524,1692-1728,1796-2000;528:0-1024,1048-1096,1468'
        '-1524,1696-1728,1744-1748,1792-2000;532:0-1020,1052-1096,1468-1524,1700-1728,1744-1752,1784-2000;536:0-1020,1052-1100,1468-1524,1700-1728,1744-2000;540:0-1024,1052-1064,1464-1524,1'
        '704-1728,1744-1988,1992-2000;544:0-1020,1048-1052,1364-1372,1464-1524,1704-1728,1744-1988,1992-2000;548:0-1020,1336-1340,1364-1372,1464-1520,1704-1728,1744-1984,1996-2000;552:0-102'
        '0,1316-1336,1360-1368,1460-1516,1712-1728,1744-1984,1996-2000;556:0-1016,1296-1336,1356-1368,1460-1512,1716-1728,1748-1984,1996-2000;560:0-1016,1304-1336,1360-1372,1460-1512,1716-1'
        '724,1752-1984,1996-2000;564:0-1016,1308-1336,1464-1512,1716-1720,1756-1980;568:0-1012,1312-1332,1468-1492,1756-1980;572:0-1012,1316-1332,1352-1356,1472-1492,1760-1980;576:0-1012,13'
        '20-1332,1352-1364,1472-1492,1760-1976;580:0-1008,1324-1328,1348-1360,1476-1492,1760-1976;584:0-1008,1324-1328,1348-1356,1476-1492,1756-1980;588:0-1008,1348-1356,1476-1504,1756-1980'
        ';592:0-1000,1344-1352,1476-1504,1716-1724,1760-1916,1920-1976;596:0-996,1344-1352,1476-1504,1716-1732,1760-1908,1924-1976')
#FREE>
def open_sky():
    """the cells of the star chart in which nothing stands in front of the sky"""
    ok = np.ones((GH, GW), bool)
    for row in filter(None, FREE.split(';')):
        y, v = row.split(':'); ok[int(y) // G] = False
        for a in filter(None, v.split(',')): p, q = a.split('-'); ok[int(y) // G, int(p) // G:int(q) // G] = True
    return ok
def swirl(x, y, b, tilt, q, r0):
    """galaxy coordinates of page points: radius and position across the nearest of the two arms"""
    a = math.radians(tilt); dx, dy = x - CORE[0], y - CORE[1]; u = dx * math.cos(a) + dy * math.sin(a); v = (-dx * math.sin(a) + dy * math.cos(a)) / q
    r = np.hypot(u, v) + 1e-6; psi = (np.arctan2(v, u) - np.log(r / r0) / b + math.pi / 2) % math.pi - math.pi / 2
    return r, psi * r * math.sin(math.atan(b))
def light(x, y):
    """how bright the Milky Way is at a page point, 0..1.3"""
    r, d = swirl(x, y, **SHAPE); w = 11 + .150 * r; arm = np.exp(-(d / w) ** 2)
    env = .95 * np.exp(-(r / 400) ** 2) + .46 * np.exp(-(r / 820) ** 2); core = np.exp(-(r / 84) ** 2)
    return arm * env * (1 - .35 * core) + .95 * core
def plan():
    """density of stars on the grid (sum 1) and the cells where a star may stand"""
    D = distance(~open_sky()); ok = (D > 9) & (GX > 966) & (GX < 1995) & (GY > 5) & (GY < 596)
    ok &= (GY < 430) | (GX > 1400) | (GX > 1230) & (GY < 520)           # none in the pocket under the graduation cap or beside the last lines of the page text
    n = .5 + .5 * np.sin(GX / 51 + 1.3 * np.sin(GY / 38)) * np.sin(GY / 46 + 1.1 * np.sin(GX / 62))         # small clouds of stars
    rho = .060 * (.70 + .60 * n) + light(GX, GY) * (.86 + .28 * n)
    edge = 948 + 26 * np.sin(GY / 47) + 14 * np.sin(GY / 19 + 1)         # the field dissolves toward the title along an uneven edge
    rho = rho * step((GX - edge) / 250) ** 1.35 * (.04 + .96 * (1 - step((GY - 390) / 205))) * (.25 + .75 * step((D - 9) / 46)) * ok
    return rho / rho.sum(), ok
def place(n, rho, ok, seed=5, dmin=4.2, hard=3.1):
    """n star places on a half-unit grid: density rho, no two closer than `hard`; the first ones in the list are the bright ones"""
    rg = np.random.default_rng(seed); r = rho.copy()
    while 1 / (.866 * dmin ** 2) * G * G / n * ok.sum() < 1.25: dmin *= .97
    cap = 1 / (.866 * dmin ** 2) * G * G / n
    for _ in range(60):                                   # the heart can hold only so many stars; the rest move outward
        over = r > cap; ex = (r[over] - cap).sum()
        if ex < 1e-6: break
        r[over] = cap; f = ~over & ok; r[f] *= 1 + ex / r[f].sum()
    iy, ix = np.nonzero(r > 0); h = np.argsort(hilbert(ix.astype(np.int64), iy.astype(np.int64)), kind='stable'); iy, ix = iy[h], ix[h]; c = np.cumsum(r[iy, ix]); c /= c[-1]
    def draw(u): k = np.searchsorted(c, u); return (ix[k] + rg.random(len(u))) * G, (iy[k] + rg.random(len(u))) * G
    X, Y = draw((np.arange(n) + rg.random(n)) / n); sp = np.sqrt(1.1547 / np.maximum(n * r / (G * G), 1e-5))         # ideal spacing, cell by cell
    look = lambda A, x, y: A[np.clip((y / G).astype(int), 0, GH - 1), np.clip((x / G).astype(int), 0, GW - 1)]
    inside = lambda x, y: look(ok, x, y) & (x > 966) & (x < 1995) & (y > 5)
    keep = []                                             # the bright ones, spread evenly
    for q in rg.permutation(n).tolist():
        if len(keep) == BRIGHT: break
        if X[q] > 1000 and all((X[q] - X[k]) ** 2 + (Y[q] - Y[k]) ** 2 > 46 ** 2 for k in keep): keep.append(q)
    o = np.concatenate([np.array(keep, int), np.setdiff1d(np.arange(n), keep)]); X, Y = X[o], Y[o]; big = np.arange(n) < len(keep)
    def push(i, j, D, gain, most):
        """move the pairs i, j apart until they are D away from each other"""
        dx, dy = X[i] - X[j] + rg.uniform(-.01, .01, len(i)), Y[i] - Y[j]; d = np.hypot(dx, dy) + 1e-6; m = d < D; i, j, dx, dy, d, D = i[m], j[m], dx[m], dy[m], d[m], D[m]
        f = np.minimum(gain * (D - d), 2) / d; mx = np.bincount(i, f * dx, n) - np.bincount(j, f * dx, n); my = np.bincount(i, f * dy, n) - np.bincount(j, f * dy, n); L = np.maximum(1, np.hypot(mx, my) / most)
        nx, ny = X + mx / L, Y + my / L; g = inside(nx, ny); X[g], Y[g] = nx[g], ny[g]
    for it in range(80):
        d_ = np.minimum(look(sp, X, Y), 26); d_ = np.where(big, np.clip(d_ * 3.2, 15, 22), d_); i, j = neighbours(X, Y, 24 if it % 3 == 2 else 13); D = (d_[i] + d_[j]) / 2
        push(i, j, D * np.where(D < 7, .93, .93 - .26 * np.clip((D - 7) / 8, 0, 1)), .40, 2.4)
    for it in range(400):                                 # last touch on the half-unit grid: nobody too close
        X, Y = np.round(X * 2) / 2, np.round(Y * 2) / 2; i, j = neighbours(X, Y, hard)
        if not len(i): break
        if it % 8 < 7: push(i, j, np.full(len(i), hard + .5), .55, 3)
        else:                                             # still wedged in: move one of the two to the widest gap
            for q in np.unique(np.maximum(i, j)):
                cx_, cy_ = draw(rg.random(600)); gap = np.min(np.hypot(cx_[:, None] - X, cy_[:, None] - Y), 1); gap[~inside(cx_, cy_)] = 0; b = gap.argmax(); X[q], Y[q] = cx_[b], cy_[b]
    return X, Y, np.minimum(look(sp, X, Y), 30), len(keep)
def shares(X, Y, seed=9):
    """which family each star belongs to: exact counts, but the colors follow the swirl (gold heart, white ridges, pink arms, mint edges)"""
    rg = np.random.default_rng(seed); r, d = swirl(X, Y, **SHAPE); w = 11 + .150 * r; e = np.abs(d) / w; fam = list(COUNTS); far = np.clip((r - 350) / 250, 0, 1); one = np.ones(len(X))
    A = {'H200': .22 + 3.4 * np.exp(-(r / 145) ** 2) + .25 * far, 'H100': .40 + 1.5 * np.exp(-(e / .40) ** 2) * (r > 100) + .5 * far, 'B200': .20 + 1.9 * np.exp(-((r - 275) / 160) ** 2) * (.35 + .65 * np.clip(e / .8, 0, 1)) + .5 * far, 'GH200': .10 + 1.5 * np.exp(-((e - 1.25) / .45) ** 2) * (r > 155) + .35 * far}
    W = np.stack([A.get(k, one) for k in fam], 1); T = np.array([COUNTS[k] - sum(q[3] == k for q in FIXED) for k in fam], float)
    for _ in range(200): W *= T / np.maximum(W.sum(0), 1e-9); W /= W.sum(1, keepdims=True)
    W = np.maximum(W, 1e-12); own = np.empty(len(X), int); score = np.log(W) + rg.gumbel(size=W.shape); T = T.astype(int)
    for q in np.argsort(-score.max(1)):
        for f in np.argsort(-score[q]):
            if T[f] > 0: T[f] -= 1; own[q] = f; break
    return own, fam
def sizes(X, Y, sp, own, fam, bright, seed=3):
    """tip lengths: bigger stars where there is room, and two stars never touch"""
    rg = np.random.default_rng(seed); n = len(X); z = np.clip(sp * .50, 2.0, 4.6) * rg.uniform(.80, 1.22, n); z[(rg.random(n) < .05) & (sp > 6.4)] *= 1.6
    if 'B300' in fam: z[own == fam.index('B300')] *= 1.45              # the rarest color shines a little more
    z = np.clip(z, 2.0, 7.5); z[:bright] = rg.uniform(7.2, 10.5, bright); i, j = neighbours(X, Y, 21); d = np.hypot(X[i] - X[j], Y[i] - Y[j]); o = np.argsort(d); i, j, d = i[o], j[o], d[o]
    for a, b, q in zip(i.tolist(), j.tolist(), d.tolist()):
        if z[a] + z[b] <= q: continue
        if (a < bright) != (b < bright): a, b = (a, b) if a < bright else (b, a); z[a] = min(z[a], q - 1.6); z[b] = min(z[b], q - z[a])
        else: k = q / (z[a] + z[b]); z[a] *= k; z[b] *= k
    z = np.where(z < 3, np.floor(z * 10 + 1e-6) / 10, np.floor(z * 2) / 2); assert (z[i] + z[j] <= d + 1e-6).all() and z.min() >= 1; return z, d.min()
def star(X, Y, z):
    """one star as path data; the first three corners are absolute, as the star checker expects"""
    e = round(max(.7, z * (.30 if z < 6 else .24)), 1) if z < 3 or z > 6 else 1; a = num(z - e).lstrip('0'); b = num(e).lstrip('0')
    return f'M{num(X)} {num(Y-z)}L{num(X+e)} {num(Y-e)}L{num(X+z)} {num(Y)}l-{a} {b}-{b} {a}-{b}-{a}-{a}-{b} {a}-{b}z'
def draw_stars():
    rho, ok = plan(); X, Y, sp, bright = place(N - len(FIXED), rho, ok); own, fam = shares(X, Y); z, near = sizes(X, Y, sp, own, fam, bright)
    print(f'{N:,} stars, the nearest two {near:.1f} apart, tips {z.min():.1f} to {z.max():.1f} long')
    for f, k in enumerate(fam):
        D = [star(X[q], Y[q], z[q]) for q in np.nonzero(own == f)[0]] + [star(x, y, q) for x, y, q, g in FIXED if g == k]
        assert len(D) == COUNTS[k]; s.raw(f'<path d="{"".join(D)}" fill="{GPU_COL[k]}" data-stars="{k}:{len(D)}"/>')
def heart():
    """soft gold light in the middle of the swirl"""
    with s.at(*CORE, 1, SHAPE['tilt']): s.ellipse(0, 0, 104, 52, fade('r', [(0, '#ffb04a', .9), (.45, '#ff7a4a', .5), (1, '#ff5a5a', 0)], cx=.5, cy=.5, r=.5))
def glow_bands(levels, box=(900, -40, 2040, 760), g=10):
    """the milky light under the stars: paper layers that follow the swirl and fade out toward the title"""
    x = np.arange(box[0], box[2] + g, g); y = np.arange(box[1], box[3] + g, g); XX, YY = np.meshgrid(x, y); F = light(XX, YY) * (1 - step((YY - 520) / 150)) * step((XX - 965) / 170)
    for t, c, o in levels:
        d = ''.join(sm(lp[::max(1, len(lp) // max(8, int(len(lp) / 3.6)))], nd=0) for lp in contours(F, box[0], box[1], g, t) if len(lp) >= 8)
        s.raw(f'<path d="{d}" fill="{c}" fill-rule="evenodd" opacity="{o}"/>')
BANDS = [(.10, '#6a35e0', .16), (.20, '#8a3cf0', .16), (.34, '#b046ee', .16), (.52, '#d0389c', .20), (.72, '#e02f7c', .24), (.95, '#f03a68', .30), (1.12, '#ff5a5a', .34)]

# ================================================================ the page, from far to near
def page(stars=True, air=True):
    """air=False leaves out the sky and its light, so that refresh() can measure what stands in front of it"""
    if air: sky(); glow_bands(BANDS); heart(); last_light(); evening_clouds()
    glow(CAUGHT[0], CAUGHT[1], 52, '#ffe27a', .75); net_back(*NET)
    if stars: draw_stars()
    else: s.path(star(*CAUGHT[:3]), GPU_COL['H200'])
    mountains(); lake(far_shore()); left_bank(); right_bank(); sailboat(476, 780, 23, '#ffb84d', True); sailboat(540, 803, 52, '#ff5f8f')
    meadow(); small_flowers(); blanket((652, 878), (1070, 872), (1118, 982), (586, 990))
    # yellow and the telescope
    for x, y in FEET: shadow(x + 3, y, 34, 7, .5)
    telescope(*PIV, TUBE, FEET, TZ); leader(*YELLOW); glove(*KNOB, 310, -84, 'grip')
    # mint with the net, one hand on the telescope
    hx, hy = NET[0] - 56, NET[1] - 9; gx, gy = hx + 14, hy + 158; x, y = MINT; shadow(x + 4, y + 218, 62, 9, .55)
    with Mirror(x): catcher(x, y, 206, -10, (x - 5, y + 217), (2 * x - gx, gy), (2 * x - 1456, 590))
    s.line(hx, hy, hx + 24, hy + 250, '#8f4334', 12); s.line(hx - 1.6, hy, hx + 22.4, hy + 250, '#e08a4a', 6.4); net_front(*NET); glove(gx, gy, 206, -80, 'grip')
    kid(*ORANGE, 168)
    # white, the lantern and the cocoa
    glow(LAMPX, LAMPY - 50, 150, '#ff9d4a', .42); glow(LAMPX, LAMPY - 48, 76, '#ffe59a', .6); x, y = WHITE
    with Mirror(x): pourer(x, y, 188, x - 158, y - 52)
    shadow(LAMPX + 2, LAMPY + 1, 46, 8, .55); lantern(LAMPX, LAMPY, .78); tray(1708, 952, 116)
    for x, y, c in ((1677, 946, M_), (1704, 939, K_), (1738, 946, Y_), (1714, 964, O_)): mug(x, y, .60, c)
    # pink on the blanket, and small things at both ends
    x, y = PINK; shadow(x + 14, y + 110, 146, 14, .5); shadow(980, 974, 42, 7, .45); dreamer(x, y)
    shadow(1886, 972, 66, 10); rocket(1908, 846, .50, 14); backpack(1886, 970, .66, 6)
    shadow(518, 984, 66, 9); books(516, 984, .62, [(152, 24, '#ff4a62', 0), (130, 22, '#2f8dff', 7)]); hedgehog(520, 957, .60)
    front()
def refresh():
    """draw the picture without its sky, look at it in the browser, and write the stretches of open sky into this file"""
    import os, subprocess, tempfile
    from PIL import Image
    page(stars=False, air=False)
    with tempfile.TemporaryDirectory() as t:
        open(t + '/a.html', 'w').write(f'<body style="margin:0"><div style="width:2000px;height:1000px">{s.svg()}</div>')
        open(t + '/a.cjs', 'w').write("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:2000,height:1000}});await p.goto('file://" + t + "/a.html');await p.screenshot({path:'" + t + "/a.png',omitBackground:true});await b.close()})()")
        subprocess.run(['node', t + '/a.cjs'], check=True); a = np.asarray(Image.open(t + '/a.png'))[:, :, 3] > 40
    a = a[:GH * G, :GW * G].reshape(GH, G, GW, G).max((1, 3)); rows = []
    for j in range(GH):
        if a[j].any(): e = np.flatnonzero(np.diff(np.concatenate([[1], a[j].astype(int), [1]]))); rows.append(f'{j*G}:' + ','.join(f'{p*G}-{q*G}' for p, q in zip(e[::2].tolist(), e[1::2].tolist())))
    t = ';'.join(rows); L = [repr(t[i:i + 180]) for i in range(0, len(t), 180)]; me = open(__file__).read(); a, b = me.index('#FREE' + '<'), me.index('#FREE' + '>')
    open(__file__, 'w').write(me[:a] + '#FREE' + '<\nFREE = (' + '\n        '.join(L) + ')\n' + me[b:]); print('open sky measured in', len(rows), 'rows'); subprocess.run([sys.executable, os.path.abspath(__file__)], check=True)
if __name__ == '__main__':
    if 'refresh' in sys.argv[1:]: refresh()
    else: page(); s.save(OUT)
