#!/usr/bin/env python3
"""Page builder for "A Sky Full of GPUs".
  python3 build/book.py check KEY [KEY ...]   render one paper page, report overflow and rule breaks, write a PNG to look at
  python3 build/book.py people SLUG           render a university's machines-and-professors page and check it
"""
import sys, os, json, html, re, subprocess, glob
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R + '/kit')
from kit import PALETTES, PROPS, GPU_COL, ink_on, contrast, darken, lighten, mix
SCR = '/tmp/sky-book/renders'
def typo(t):
    """curly quotes and apostrophes, as in a printed book"""
    if t.startswith(('http', '<')): return t
    t = t.replace(' ...', '\u00a0\u2026').replace('...', '\u2026')
    t = re.sub(r'(?<=[\w.,!?%)\]*])"(?=[\s.,;:!?)*]|$)', '\u201d', t); t = re.sub(r"(?<=[\w.,!?%)\]*])'", '\u2019', t)
    t = re.sub(r'(^|[\s(\[*\u2018])"', '\\1\u201c', t); t = re.sub(r"(^|[\s(\[*\u201c])'(?=\D)", '\\1\u2018', t)
    t = re.sub(r'(\d) (GB|TB|MB|MW|W|kWh|dB|mph)\b', '\\1\u00a0\\2', t)          # a number never leaves its unit
    return t.replace('"', '\u201d').replace("'", '\u2019')
E = lambda t: html.escape(typo(str(t)), quote=False)
def rich(t):
    """escape, then allow *italic* and **bold**"""
    t = E(t); t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t); return re.sub(r'(?<!\*)\*(?!\*)(.+?)\*', r'<i>\1</i>', t)
def load(p): return json.load(open(os.path.join(R, p), encoding='utf8'))
def unis(): return load('data/unis.json')
SHORT = 'AAAI AISTATS CVPR ICASSP ICCV ICML ICRA IROS MLSys'.split()
def venue(v):
    """one style for the whole book: big AI meetings by their short names (the glossary explains them), other meetings by their plain full names, journals without volume numbers"""
    fix = {'CRCV Technical Report CRCV-TR-12-01 (arXiv)': 'Technical report, University of Central Florida', 'EMNLP-IJCNLP': 'EMNLP', 'NeurIPS (NIPS)': 'NeurIPS', 'ACL (long papers)': 'ACL', 'PLoS ONE': 'PLOS ONE',
           'International Conference on Machine Learning (ICML 2019)': 'ICML', 'World Wide Web Conference (WWW) Companion': 'World Wide Web Conference', 'ACM CHI Conference on Human Factors in Computing Systems (CHI)': 'ACM Conference on Human Factors in Computing Systems',
           'Communications of the ACM 68(7) (arXiv preprint 2023)': 'Communications of the ACM (first posted in 2023)'}
    if v in fix: return fix[v]
    m = re.search(r'\(([A-Za-z-]{2,10})\)$', v)
    if m and m[1] in SHORT: return m[1]
    if m and 'Conference' in v or m and 'Symposium' in v: v = v[:m.start()].strip()
    v = v.replace('Proceedings of the National Academy of Sciences (PNAS)', 'Proceedings of the National Academy of Sciences')
    v = re.sub(r',? vol(?:ume|\.) \d+(?:, no\. \d+)?', '', v); return re.sub(r' \d+\(\d+\)(?:, [\w-]+)?', '', v)
def panel(p):
    """colour of the 'Actually' box and the certainty band, and the ink on it: strong colours are deepened until white text reads easily, light ones keep dark ink"""
    import colorsys
    b = p['b']
    if contrast('#ffffff', b) < 3: return b, ink_on(b)
    h, l, s = colorsys.rgb_to_hls(*[int(b[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    while contrast('#ffffff', b) < 5.8: l -= .005; b = '#' + ''.join(f'{round(255 * v):02x}' for v in colorsys.hls_to_rgb(h, l, s))
    return b, '#ffffff'
def vars_(pal):
    p = PALETTES[pal]; paper, deep = p['paper'], p['land3']
    while contrast('#ffffff', deep) < 7: deep = mix(deep, p['ink'], .08)
    h = deep; cap = p['b']
    while contrast(cap, deep) < 4.8: cap = lighten(cap, .1)
    return f"--ink:{p['ink']};--paper:{paper};--a:{p['a']};--on-a:{ink_on(p['a'])};--b:{panel(p)[0]};--on-b:{panel(p)[1]};--d:{p['d']};--deep:{deep};--h:{h};--cap:{cap}"
def curl_svg(svg): return re.sub(r'>([^<]*(?:&#x27;|&quot;|\'|")[^<]*)</text>', lambda m: '>' + html.escape(typo(html.unescape(m[1])), quote=False) + '</text>', svg)
PRINT = False      # make.py switches this on: leaner curves for the PDF
def flat(svg):
    """opacity on a shape with a single paint becomes fill-opacity or stroke-opacity: the same picture, but no extra drawing group in the PDF"""
    from lxml import etree
    root = etree.fromstring(svg.encode()); tag = lambda e: etree.QName(e).localname if isinstance(e.tag, str) else ''
    def paint(e, k):
        while e is not None:
            if k in e.attrib: return e.get(k)
            if k + ':' in e.get('style', ''): return 'style'
            e = e.getparent()
        return 'black' if k == 'fill' else 'none'
    for e in root.iter():
        if 'opacity' in e.attrib and tag(e) in ('path', 'rect', 'circle', 'ellipse', 'polygon', 'polyline', 'line') and len(e) == 0:
            f, st = paint(e, 'fill'), paint(e, 'stroke'); one = [k for k, v in (('fill', f), ('stroke', st)) if v != 'none']
            if len(one) == 1 and 'style' not in (f, st) and not any('filter' in a or 'mask' in a for a in e.attrib):
                k = one[0] + '-opacity'; num = lambda t: float(t[:-1]) / 100 if str(t).strip().endswith('%') else float(t); e.set(k, f"{num(e.attrib.pop('opacity')) * num(e.get(k, '1')):g}")
    return etree.tostring(root, encoding='unicode')
def art(key, w=1600, h=1000, pal='lagoon'):
    f = f'{R}/art/{key}.svg'
    if os.path.exists(f):
        s = flat(curl_svg(open(f, encoding='utf8').read()))
        if PRINT: import curves; s = curves.convert(s)
        return s
    p = PALETTES[pal]; return f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg"><rect width="{w}" height="{h}" fill="{p["sky"][1]}"/><rect y="{h*.7}" width="{w}" height="{h*.3}" fill="{p["land2"]}"/></svg>'
def prop_svg(n): return f'<svg viewBox="0 0 32 32">{PROPS[n]}</svg>'
def cites(n): return f'{n:,}'
def page(n, cls, style, inner, foot=''):
    side = 'odd' if n % 2 else 'even'
    return f'<section class="page {side} {cls}" id="p{n}" style="{style}">{inner}' + (f'<div class="foot"><span>{foot}</span><span class="pn">{n}</span></div>' if foot is not None else '') + '</section>'
def byline(d):
    t = d["title"].strip(); t += '' if t[-1] in '.?!' else '.'
    return f'<i>{E(t)}</i> {rich(d["authors_html"].rstrip("."))}. {E(venue(d["venue"]))}, {d["year"]}. <b>{cites(d["citations"])}&nbsp;citations.</b>'
def paper_page(d, pal, n=1):
    st = ''.join(f'<li><b>{i+1}</b>{rich(t)}</li>' for i, t in enumerate(d['steps']))
    fd = ''.join(f'<div><span class="num">{E(x["big"])}</span><span>{rich(x["text"])}</span></div>' for x in d['found'])
    w = d.get('word') or {}
    inner = f'''<div class="art">{art(d["key"], pal=pal)}</div><div class="body"><p class="cap"><b>The picture.</b> {rich(d["caption"])}</p>
<div class="head"><h2>{E(d["headline"])}</h2><p class="by">{byline(d)}</p></div>
<div class="cols"><div class="col"><div><h3>The problem</h3><p>{rich(d["problem"])}</p></div><div><h3>The big idea</h3><p>{rich(d["idea"])}</p></div><div><h3>How it works</h3><ol class="steps">{st}</ol></div>{f'<p class="small"><b>New word, {E(w["term"])}:</b> {rich(w["def"])}</p>' if w.get("term") else ''}</div>
<div class="col"><div><h3>What they found</h3><div class="found">{fd}</div></div><div class="myth"><div class="m"><b>You might assume</b>{rich(d["assume"])}</div><div class="t"><b>Actually</b>{rich(d["actually"])}</div></div>
<div><p class="unk"><b>Left open:</b> {rich(d["unknown"])}</p></div><p class="small"><b>Computer used:</b> {rich(d["compute"])}</p></div></div></div>'''
    u = d['url']; return page(n, 'paper', vars_(pal), inner, f'Read it free: <a href="{E(u)}">{E(re.sub(r"^https?://(www[.])?", "", u))}</a>')
def chip_name(m):
    """the plain name of a machine's chip: the full model with its connector and memory stays in the sources"""
    if m['model'] == 'mixed': return 'several kinds'
    f = {'GH200': 'GH200 Grace Hopper'}.get(m['family'], m['family'])
    for a, b in (('GB200', 'B200'), ('GB300', 'B300')):
        if a in m['model'] and m['family'] == b: f = a
    return 'NVIDIA ' + f
def people_page(u, n=2):
    rows = ''.join(f'<div class="row"><span class="num" style="color:{ {"H100":"#ffffff","H200":"#ffd23f","GH200":"#5ff0d0","B200":"#ff9ccb","B300":"#ff9a7a"}[m["family"]] if m["model"]!="mixed" else "#d9ccff" }">{m["count"]:,}</span><div><h4>{E(m["name"])}: {E(chip_name(m))}</h4><p>{rich(m["note"])}</p></div></div>' for m in u['machines'])
    pr = ''
    for i, p in enumerate(u['professors']):
        cols = ('--a', '--on-a') if i == 0 else ('--d', '--ink')
        li = ''.join(f'<li><span class="num">{n+1+i*2+j}</span><span>{E(q)}</span></li>' for j, q in enumerate(p.get('headlines') or [load(f'data/papers/{k}.json')['headline'] for k in p['papers']]))
        pr += f'<div class="prof"><div class="ph"><div class="em" style="background:var({cols[0]})">{prop_svg(p["emblem"])}</div><div><h2>{E(p["name"])}</h2><p class="role">{E(p["role"])}</p></div></div><p class="q">{E(p["question"])}</p><p class="bio">{rich(p["bio"])}</p><h3>Two papers in this chapter</h3><ul>{li}</ul></div>'
    inner = f'''<div class="mach{" few" if len(u["machines"]) < 3 else ""}"><div><h2>{"The machine" if len(u["machines"]) == 1 else "The machines"}</h2>{rows}</div><div class="story">{''.join(f"<p>{rich(t)}</p>" for t in u["story"])}</div></div><div class="profs">{pr}</div>
<div class="sure"><div><h3>What we are sure of</h3>{rich(u["sure"])}</div><div><h3>What we are not sure of</h3>{rich(u["unsure"])}</div></div>'''
    return page(n, 'people', vars_(u['palette']), inner, f'Sources for the GPU counts: page {{SRC}}')
def primer_page(d, n=1):
    sec = lambda L: ''.join(f'<div><h3>{E(h)}</h3><p>{rich(t)}</p></div>' for h, t in L)
    fd = ''.join(f'<div class="found"><div><span class="num">{E(x["big"])}</span><span>{rich(x["text"])}</span></div></div>' for x in d.get('found', []))
    tb = d.get('table'); th = ''
    if tb: th = '<table class="spec"><tr><th></th>' + ''.join(f'<th>{E(c)}</th>' for c in tb['cols']) + '</tr>' + ''.join('<tr>' + ''.join(f'<td>{E(c)}</td>' for c in r) + '</tr>' for r in tb['rows']) + '</table>'
    inner = f'''<div class="art">{art(d["key"], pal=d["palette"])}</div><div class="body"><p class="cap"><b>The picture.</b> {rich(d["caption"])}</p>
<div class="head"><h2>{E(d["headline"])}</h2>{th}</div><div class="cols"><div class="col">{sec(d["left"])}</div>
<div class="col">{sec(d["right"])}{fd}<div class="myth"><div class="m"><b>You might assume</b>{rich(d["assume"])}</div><div class="t"><b>Actually</b>{rich(d["actually"])}</div></div><p class="small">{rich(d["note"])}</p></div></div></div>'''
    return page(n, 'paper primer', vars_(d['palette']), inner, 'AI in eight pictures')
def doc(pages, css='print.css'): return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>A Sky Full of GPUs</title><link rel="stylesheet" href="{R}/build/{css}"></head><body>{"".join(pages)}</body></html>'
def measure(html_path, png_prefix=None, scale=1):
    r = subprocess.run(['node', R + '/build/measure.cjs', html_path, png_prefix or '', str(scale)], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); sys.exit(1)
    return json.loads(r.stdout)
LIM = dict(headline=(12, 58), problem=(150, 330), idea=(150, 330), assume=(35, 125), actually=(60, 205), unknown=(50, 185), caption=(60, 195), compute=(15, 150))
BANNED = re.compile(r'\b(delve|leverag\w+|cutting-edge|state-of-the-art|groundbreaking|revolutioni\w+|paradigm|seamless\w*|robust\w*|utiliz\w+|novel|SOTA|game-changer|unlock\w*|harness\w*)\b', re.I)
def rules(d):
    bad = []
    for k in ('key', 'headline', 'title', 'authors_html', 'venue', 'year', 'citations', 'url', 'problem', 'idea', 'steps', 'found', 'assume', 'actually', 'unknown', 'compute', 'caption', 'alt', 'topic', 'evidence', 'scene'):
        if k not in d or d[k] in ('', None, []): bad.append(f'missing field: {k}')
    for k, (a, b) in LIM.items():
        L = len(str(d.get(k, '')))
        if not a <= L <= b: bad.append(f'{k}: {L} characters, want {a} to {b}')
    if len(d.get('steps', [])) != 3: bad.append('steps: need exactly 3')
    for s in d.get('steps', []):
        if len(s) > 105: bad.append(f'step too long ({len(s)}, max 105): {s[:40]}')
    if len(d.get('found', [])) not in (2, 3): bad.append('found: need 2 or 3 items')
    for x in d.get('found', []):
        if len(x['big']) > 9: bad.append(f'found.big too long (max 9): {x["big"]}')
        if len(x['text']) > 100: bad.append(f'found.text too long ({len(x["text"])}, max 100): {x["text"][:40]}')
    t = ' '.join([str(d.get(k, '')) for k in LIM] + d.get('steps', []) + [x['text'] for x in d.get('found', [])] + [(d.get('word') or {}).get('def', '')])
    if '—' in t or ' – ' in t: bad.append('no dashes as punctuation: use a comma, colon or full stop')
    for ch in '→≈≤≥':
        if ch in t: bad.append(f'font has no "{ch}": use words')
    m = BANNED.findall(t)
    if m: bad.append(f'plain words please, not: {sorted(set(map(str.lower, m)))}')
    if re.search(r'\b(he|she|his|her|him|hers)\b', t, re.I): bad.append('no he/she/his/her for anyone: use names or they')
    ws = re.findall(r"[A-Za-z']+", t); se = max(1, len(re.findall(r'[.!?:](\s|$)', t))); 
    sy = sum(max(1, len(re.findall(r'[aeiouy]+', re.sub(r'e$', '', w.lower())))) for w in ws)
    if ws:
        g = .39 * len(ws) / se + 11.8 * sy / len(ws) - 15.59; d['_grade'] = round(g, 1)
        if g > 9.6: bad.append(f'reads at school grade {g:.1f}; aim for 8 or lower: shorter sentences, shorter words')
    return bad
def pal_of(key):
    try:
        for u in unis():
            if any(key == k for p in u['professors'] for k in p['papers']): return u['palette']
    except Exception: pass
    return 'lagoon'
if __name__ == '__main__':
    os.makedirs(SCR, exist_ok=True); c = sys.argv[1] if len(sys.argv) > 1 else ''
    if c == 'check':
        for k in sys.argv[2:]:
            d = load(f'data/papers/{k}.json'); bad = rules(d); h = f'{SCR}/page-{k}.html'; open(h, 'w').write(doc([paper_page(d, pal_of(k))])); m = measure(h, f'{SCR}/page-{k}', 1.5)[0]
            if m['over'] > 0: bad.append(f'TEXT DOES NOT FIT: {m["over"]}px too tall ({m["where"]} column). Cut words there.')
            if m['free'] > 95: bad.append(f'page looks empty: {m["free"]}px free in the fuller column at the largest type; add useful detail')
            print(f'{k}: type {m["fs"]}px, grade {d.get("_grade")}, page image {SCR}/page-{k}-1.png'); print('  PAGE OK' if not bad else '  FIX:\n   - ' + '\n   - '.join(bad))
    elif c == 'people':
        for s in sys.argv[2:]:
            u = [x for x in unis() if x['slug'] == s][0]; h = f'{SCR}/people-{s}.html'; open(h, 'w').write(doc([people_page(u)])); m = measure(h, f'{SCR}/people-{s}', 1.5)[0]; print(s, 'OK' if m['over'] <= 0 else f'OVERFLOW {m["over"]}px', m, f'{SCR}/people-{s}-1.png')
    elif c == 'chapter':
        for sl in sys.argv[2:]:
            U = unis(); i = [x['slug'] for x in U].index(sl); u = U[i]; n = 16 + 6 * i
            P = [[load(f'data/papers/{k}.json') for k in p['papers']] for p in u['professors']]
            for p, q in zip(u['professors'], P): p['headlines'] = [d['headline'] for d in q]
            op = f'<section class="page full" style="{vars_(u["palette"])}">{art("open-" + sl, 1700, 2200, u["palette"])}</section>'
            pg = [op, people_page(u, n + 1).replace('{SRC}', 'at the back')] + [paper_page(d, u['palette'], n + 2 + j) for j, d in enumerate(P[0] + P[1])]
            h = f'{SCR}/chapter-{sl}.html'; open(h, 'w').write(doc(pg)); m = measure(h, f'{SCR}/chapter-{sl}', 1.5)
            print(sl, 'pages', n, 'to', n + 5, '| images', f'{SCR}/chapter-{sl}-1.png to -6.png'); print('  does not fit:', [(x['id'], x['over'], x['where']) for x in m if x['over'] > 0] or 'nothing')
            for d in P[0] + P[1]:
                b = rules(d); print('  ', d['key'], 'rules ok' if not b else b)
    elif c == 'primer':
        P = load('data/primer.json'); h = f'{SCR}/primer.html'; open(h, 'w').write(doc([primer_page(d, i + 8) for i, d in enumerate(P)])); 
        for d, m in zip(P, measure(h, f'{SCR}/primer', 1)): print(d['key'], 'type', m['fs'], 'over', m['over'], m['where'], 'free', m['free'], 'slack', m.get('slack'))
    else: print(__doc__)
