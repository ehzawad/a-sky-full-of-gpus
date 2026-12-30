"""Print only: writes circles, ovals, rounded rectangles and arcs as plain cubic curves (4 for a full turn).
The PDF writer would otherwise use 8 or more curves for each one. Largest error: 0.03% of the radius."""
import re, math
from lxml import etree
K = 0.5522847498
n = lambda v: (f'{v:.3f}'.rstrip('0').rstrip('.') or '0') if abs(v) > 5e-4 else '0'
P = lambda *a: ' '.join(n(v) for v in a)
def ellipse(cx, cy, rx, ry):
    a, b = rx * K, ry * K
    return f'M{P(cx+rx, cy)}C{P(cx+rx, cy+b, cx+a, cy+ry, cx, cy+ry)}C{P(cx-a, cy+ry, cx-rx, cy+b, cx-rx, cy)}C{P(cx-rx, cy-b, cx-a, cy-ry, cx, cy-ry)}C{P(cx+a, cy-ry, cx+rx, cy-b, cx+rx, cy)}Z'
def rrect(x, y, w, h, rx, ry):
    rx, ry = min(rx, w/2), min(ry, h/2); a, b = rx * (1-K), ry * (1-K); r, d = x+w, y+h; o = [f'M{P(x+rx, y)}']
    if w > 2*rx + 1e-6: o.append(f'L{P(r-rx, y)}')
    o.append(f'C{P(r-a, y, r, y+b, r, y+ry)}')
    if h > 2*ry + 1e-6: o.append(f'L{P(r, d-ry)}')
    o.append(f'C{P(r, d-b, r-a, d, r-rx, d)}')
    if w > 2*rx + 1e-6: o.append(f'L{P(x+rx, d)}')
    o.append(f'C{P(x+a, d, x, d-b, x, d-ry)}')
    if h > 2*ry + 1e-6: o.append(f'L{P(x, y+ry)}')
    o.append(f'C{P(x, y+b, x+a, y, x+rx, y)}Z'); return ''.join(o)
def arc(x1, y1, rx, ry, phi, fa, fs, x2, y2):
    """SVG arc to cubic pieces, after the SVG implementation notes"""
    rx, ry = abs(rx), abs(ry)
    if (x1, y1) == (x2, y2): return ''
    if not rx or not ry: return f'L{P(x2, y2)}'
    f = math.radians(phi); c, s = math.cos(f), math.sin(f); dx, dy = (x1-x2)/2, (y1-y2)/2; xp, yp = c*dx+s*dy, -s*dx+c*dy
    l = xp*xp/(rx*rx) + yp*yp/(ry*ry)
    if l > 1: rx *= math.sqrt(l); ry *= math.sqrt(l)
    q = max(0, (rx*rx*ry*ry - rx*rx*yp*yp - ry*ry*xp*xp) / (rx*rx*yp*yp + ry*ry*xp*xp)); q = math.sqrt(q) * (-1 if fa == fs else 1)
    cxp, cyp = q*rx*yp/ry, -q*ry*xp/rx; cx, cy = c*cxp-s*cyp+(x1+x2)/2, s*cxp+c*cyp+(y1+y2)/2
    t1 = math.atan2((yp-cyp)/ry, (xp-cxp)/rx); t2 = math.atan2((-yp-cyp)/ry, (-xp-cxp)/rx); d = t2 - t1
    if fs and d < 0: d += 2*math.pi
    if not fs and d > 0: d -= 2*math.pi
    m = max(1, math.ceil(abs(d) / (math.pi/2) - 1e-6)); e = d/m; k = 4/3*math.tan(e/4); o = []
    pt = lambda u, v: (cx + c*rx*u - s*ry*v, cy + s*rx*u + c*ry*v)
    for i in range(m):
        a, b = t1+i*e, t1+(i+1)*e; ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        end = (x2, y2) if i == m-1 else pt(cb, sb); o.append('C' + P(*pt(ca-k*sa, sa+k*ca), *pt(cb+k*sb, sb-k*cb), *end))
    return ''.join(o)
NUM = re.compile(r'[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?'); CMD = re.compile(r'([MmLlHhVvCcSsQqTtAaZz])([^MmLlHhVvCcSsQqTtAaZz]*)')
ARG = dict(M=2, L=2, H=1, V=1, C=6, S=4, Q=4, T=2, A=7, Z=0)
def arcnums(t):
    """arc flags may be written without spaces: 0 01.5 or 0 0110"""
    out = []; i = 0
    while i < len(t):
        if t[i] in ' ,\n\t': i += 1; continue
        if len(out) % 7 in (3, 4): out.append(float(t[i])); i += 1; continue
        m = NUM.match(t, i); out.append(float(m[0])); i = m.end()
    return out
def path(d):
    """only paths with arcs are rewritten, in absolute numbers"""
    if not re.search('[Aa]', d): return d
    x = y = sx = sy = 0.0; o = []; pc = None; pq = None
    for c, t in CMD.findall(d):
        v = arcnums(t) if c in 'Aa' else [float(m) for m in NUM.findall(t)]; U = c.upper(); rel = c != U; k = ARG[U]
        if U == 'Z': o.append('Z'); x, y = sx, sy; pc = pq = None; continue
        for j in range(0, len(v), k):
            a = v[j:j+k]
            if len(a) < k: break
            if U == 'H': x = a[0] + (x if rel else 0); o.append(f'L{P(x, y)}'); pc = pq = None
            elif U == 'V': y = a[0] + (y if rel else 0); o.append(f'L{P(x, y)}'); pc = pq = None
            elif U == 'A':
                ex, ey = (a[5]+x, a[6]+y) if rel else (a[5], a[6]); o.append(arc(x, y, a[0], a[1], a[2], int(a[3]), int(a[4]), ex, ey)); x, y = ex, ey; pc = pq = None
            else:
                b = [q + ((x, y)[i % 2] if rel else 0) for i, q in enumerate(a)]
                if U == 'M' and j == 0: o.append(f'M{P(*b)}'); sx, sy = b; pc = pq = None
                elif U in 'ML': o.append(f'L{P(*b)}'); pc = pq = None
                elif U == 'C': o.append(f'C{P(*b)}'); pc = b[2:4]; pq = None
                elif U == 'S': r = [2*x-pc[0], 2*y-pc[1]] if pc else [x, y]; o.append(f'C{P(*r, *b)}'); pc = b[:2]; pq = None
                elif U == 'Q': o.append(f'Q{P(*b)}'); pq = b[:2]; pc = None
                elif U == 'T': r = [2*x-pq[0], 2*y-pq[1]] if pq else [x, y]; o.append(f'Q{P(*r, *b)}'); pq = r; pc = None
                x, y = b[-2:]
    return ''.join(o)
def convert(svg):
    root = etree.fromstring(svg.encode()) if isinstance(svg, str) else svg; f = lambda e, k, d=0.0: float(re.sub('px$', '', e.attrib.pop(k, str(d))))
    ns = '{http://www.w3.org/2000/svg}'
    for e in root.iter():
        if not isinstance(e.tag, str): continue
        t = etree.QName(e).localname
        if any('%' in (e.get(k) or '') for k in ('cx', 'cy', 'r', 'rx', 'ry', 'x', 'y', 'width', 'height')): continue
        if t == 'circle': cx, cy, r = f(e, 'cx'), f(e, 'cy'), f(e, 'r'); e.tag = ns+'path'; e.set('d', ellipse(cx, cy, r, r))
        elif t == 'ellipse': cx, cy, rx, ry = f(e, 'cx'), f(e, 'cy'), f(e, 'rx'), f(e, 'ry'); e.tag = ns+'path'; e.set('d', ellipse(cx, cy, rx, ry))
        elif t == 'rect' and float(e.get('rx') or e.get('ry') or 0) > 0:
            rx = float(e.get('rx') or e.get('ry')); ry = float(e.get('ry') or e.get('rx')); [e.attrib.pop(k, None) for k in ('rx', 'ry')]
            x, y, w, h = f(e, 'x'), f(e, 'y'), f(e, 'width'), f(e, 'height'); e.tag = ns+'path'; e.set('d', rrect(x, y, w, h, rx, ry))
        elif t == 'path' and e.get('d'): e.set('d', path(e.get('d')))
    return etree.tostring(root, encoding='unicode')
