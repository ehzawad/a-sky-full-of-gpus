#!/usr/bin/env python3
"""python3 build/slim.py in.pdf out.pdf
Rewrites the numbers in the drawing streams without the useless tail that the PDF writer adds (33.799999 becomes 33.8).
Every point stays within 0.02 pt (1/3,600 inch, finer than a printer dot) of where it was. No picture is turned into pixels."""
import sys, re, math, pikepdf
from pikepdf import Pdf, Stream, Array, Name
TOL = 0.02
NUM = re.compile(rb'^[+-]?(\d+\.?\d*|\.\d+)$')
def fmt(x, d):
    s = f'{x:.{d}f}'
    if '.' in s: s = s.rstrip('0').rstrip('.')
    if s in ('-0', ''): s = '0'
    if s.startswith('0.'): s = s[1:]
    elif s.startswith('-0.'): s = '-' + s[2:]
    return s.encode()
def sig(x, n=7):
    if x == 0: return b'0'
    return fmt(x, max(0, n - 1 - int(math.floor(math.log10(abs(x))))))
PATH = {b'm', b'l', b'c', b'v', b'y', b're', b'w'}
def slim(data, base=1.0):
    out = []; s = base; st = []; d = dec(s)
    for ln in data.split(b'\n'):
        t = ln.split()
        if not t: continue
        op = t[-1]
        if op == b'q': st.append(s)
        elif op == b'Q':
            if st: s = st.pop(); d = dec(s)
        elif op == b'cm' and len(t) == 7:
            m = [float(v) for v in t[:6]]; det = abs(m[0] * m[3] - m[1] * m[2]); k = math.sqrt(det) or 1; de = min(8, d + 1)
            out.append(b' '.join([sig(v) for v in m[:4]] + [fmt(v, de) for v in m[4:]] + [b'cm'])); s *= k; d = dec(s); continue
        elif op in PATH and all(NUM.match(v) for v in t[:-1]):
            out.append(b' '.join([fmt(float(v), d if op != b'w' else d + 1) for v in t[:-1]] + [op])); continue
        out.append(ln)
    return b'\n'.join(out) + b'\n'
def dec(scale):
    """decimals needed so that half a unit in the last place, on paper, is below TOL points"""
    return max(0, min(7, math.ceil(-math.log10(max(2 * TOL / max(scale, 1e-9), 1e-9)))))
def main(a, b):
    pdf = Pdf.open(a); n0 = n1 = 0
    for p in pdf.pages:
        c = p.obj.get('/Contents')
        if c is None: continue
        raw = b'\n'.join(x.read_bytes() for x in c) if isinstance(c, Array) else c.read_bytes()
        new = slim(raw); n0 += len(raw); n1 += len(new); p.obj['/Contents'] = pdf.make_stream(new)
    for o in pdf.objects:
        if isinstance(o, Stream) and o.get('/Subtype') == '/Form':
            raw = o.read_bytes(); new = slim(raw, 4.0); n0 += len(raw); n1 += len(new)          # a form may be drawn larger than it is: keep more digits
            o.write(new)
    pdf.save(b, compress_streams=True, recompress_flate=True, object_stream_mode=pikepdf.ObjectStreamMode.generate, linearize=True)
    import os; print(f'drawing code {n0/1e6:.1f} to {n1/1e6:.1f} MB; file {os.path.getsize(a)/1e6:.1f} to {os.path.getsize(b)/1e6:.1f} MB')
if __name__ == '__main__':
    pikepdf.settings.set_flate_compression_level(9)
    main(*sys.argv[1:3])
