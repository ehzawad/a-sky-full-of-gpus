"""Front and back matter pages. Imported by book.py (build)."""
import sys, os, json, html, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R + '/kit')
from kit import PALETTES, PROPS, GPU_COL, Scene, ink_on, contrast, darken, lighten, mix, lum
import book as B
E, rich, page, vars_, art, load = B.E, B.rich, B.page, B.vars_, B.art, B.load
FAM = ['H100', 'H200', 'GH200', 'B200', 'B300']
INKFAM = {'H100': '#b9a7ea', 'H200': '#ffb300', 'GH200': '#12a594', 'B200': '#ff4f9a', 'B300': '#e5341f'}      # same hues as the stars, dark enough for a white page
def star(col, size=14): return f'<svg viewBox="-10 -10 20 20" width="{size}" height="{size}" style="vertical-align:-1px"><path d="M0-10L3-3L10 0L3 3L0 10L-3 3L-10 0L-3-3Z" fill="{col}"/></svg>'
def total(u): return sum(u['counts'].values())
def newer(u): return sum(u['counts'].get(f, 0) for f in ('H200', 'B200', 'B300'))      # strict: a GH200 holds an H100 chip, whatever its name suggests

def contents(U, n, first, extras):
    t = ''
    for i, u in enumerate(U):
        p = PALETTES[u['palette']]; o = Scene('x', u['palette']).opener_sky(); pg = first + i * 6
        sky = f'<svg class="tsky" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="tg{i}" x1=".37" y1="0" x2=".63" y2="1"><stop offset="0" stop-color="{o[0]}"/><stop offset=".45" stop-color="{o[1]}"/><stop offset="1" stop-color="{o[2]}"/></linearGradient></defs><rect width="100" height="100" fill="url(#tg{i})"/></svg>'      # drawn as a vector: a CSS gradient would become a small bitmap in the PDF
        t += f'<a class="tile" href="#p{pg}" style="background:{o[1]}">{sky}<span class="tr">{u["rank"]}</span><span class="tn">{E(u["short"])}</span><span class="tc">{total(u):,} GPUs</span><span class="tp">{pg}</span></a>'
    ex = ''.join(f'<a href="#p{p}"><b>{p}</b>{E(x)}</a>' for x, p in extras)
    return page(n, 'contents', vars_('plum-night'), f'<div data-fit class="pad"><h1>Contents</h1><div class="extras">{ex}</div><h2>Thirty universities, from most GPUs to fewest</h2><div class="tiles">{t}</div></div>', 'Tap a tile to jump to its chapter')

def ranking(U, n, near=''):
    mx = total(U[0]); rows = ''
    for u in U:
        seg = ''.join(f'<i style="width:{100*u["counts"].get(f,0)/mx:.3f}%;background:{INKFAM[f]}"></i>' for f in FAM if u['counts'].get(f))
        rows += f'<tr><td class="r">{u["rank"]}</td><td class="nm">{E(u["short"])}</td><td class="b"><span class="bar">{seg}</span></td><td class="v">{total(u):,}</td><td class="v2">{newer(u):,}</td></tr>'
    key = ''.join(f'<span>{star(INKFAM[f],15)} {f}</span>' for f in FAM)
    top, rest = total(U[0]), sum(total(u) for u in U[1:]); T = top + rest
    head = f'{U[0]["short"]} holds {100*top/T:.0f}% of all these GPUs'
    return page(n, 'rank', vars_('lagoon') + ';--paper:#fff', f'<div data-fit class="pad"><h1>{E(head)}</h1><p class="lead">Modern AI GPUs installed at each university, December 2026. The last column counts only the H200, B200 and B300. It leaves out the H100, and the GH200, which holds an H100 chip.</p><div class="key">{key}</div><table><tr><th></th><th></th><th></th><th>All</th><th>H200+</th></tr>{rows}</table><p class="near">{rich(near)}</p></div>', 'B200 includes GB200. B300 includes GB300. How we counted: see the next pages.')

def start(n, sample, U, spage, primer_first):
    mini = B.paper_page(sample, B.pal_of(sample['key']), spage).replace(f'id="p{spage}"', '')
    call = [('The picture', 'turns the main trick of the paper into a scene. The caption explains it.'), ('The real paper', 'and its authors, so that you can look it up.'), ('What they found', 'has numbers copied from the paper.'), ('You might assume', 'is a wrong idea that many people have. The box below it says what the paper shows instead.'), ('Left open', 'is what the paper does not answer.'), ('Computer used', 'is the hardware the authors say they used.')]
    L = ''.join(f'<div class="cl" style="top:{t}px"><b>{E(a)}</b> {E(b)}</div>' for (a, b), t in zip(call, (70, 283, 330, 381, 444, 485)))
    key = ''.join(f'<span>{star(GPU_COL[f],17)} {f}</span>' for f in FAM)
    keep = [('The GPUs did not make these papers.', 'Not one of the 120 says that it used them. Most are older, and many were written at another university. They show what the people are known for.'), ('Top paper means most cited.', 'That favors older papers and popular topics. It does not mean best, and it does not mean true.'), ('More GPUs is not better research.', 'It means that somebody paid for more GPUs. Some fine work in this book ran on a single one.')]
    k = ''.join(f'<div><h3>{E(a)}</h3><p>{E(b)}</p></div>' for a, b in keep)
    return page(n, 'start', vars_('lagoon'), f'''<div class="pad" data-fit><h1>Start here</h1><p class="lead">Thirty American universities run the computers in this book. We counted their modern AI GPUs, the chips that train today's AI. Then we picked two professors at each university and read two papers by each of them, from the first page to the last.</p>
<p class="lead"><b>New to AI?</b> Read the eight picture pages first. They start on page {primer_first}. <b>In a hurry?</b> Look at a picture, read its caption, then read the two colored boxes below it.</p>
<div class="anat"><div class="mini"><div>{mini}</div></div><div class="calls">{L}</div></div><div class="keep">{k}</div><p class="skykey"><b>In the opening picture of every chapter, each star is one GPU.</b> {key}</p></div>''', '')

def rules(n, F):
    li = lambda L: ''.join(f'<li>{rich(x)}</li>' for x in L)
    rows = ''.join(f'<tr><td class="r">{i+1}</td><td class="nm">{E(u["short"])}</td><td class="v">{newer(u):,}</td><td class="nm2">was {u["rank"]}</td></tr>' for i, u in enumerate(F['newer_top']))
    st = ''.join(f'<li><b>{i+1}</b>{rich(t)}</li>' for i, t in enumerate(F['method']))
    return page(n, 'rules', vars_('peach-sky'), f'''<div class="pad" data-fit><h1>What we counted, and what we did not</h1><p class="lead">{rich(F["rules_lead"])}</p><div class="two"><div class="yes"><h2>Counted</h2><ul>{li(F["counted"])}</ul></div><div class="no"><h2>Not counted</h2><ul>{li(F["not_counted"])}</ul></div></div>
<div class="two t2"><div><h2>How we counted</h2><ol class="steps">{st}</ol></div><div><h2>Only the H200, B200 and B300</h2><p>{rich(F["newer_text"])}</p><table>{rows}</table><p class="aft">{rich(F["newer_after"])}</p></div></div><div class="soon"><h2>{E(F["soon_head"])}</h2><div>{"".join(f"<p><b>{E(a)}</b> {rich(b)}</p>" for a, b in F["soon"])}</div></div></div>''', '')

def unknowns(n, F):
    bl = ''.join(f'<div style="background:{c};color:{ink_on(c)}"><h2>{E(h)}</h2>{"".join(f"<p>{rich(t)}</p>" for t in T)}</div>' for (h, T), c in zip(F['unknowns'], ('#0d7f78', '#ffcf33', '#ff7a59', '#4b2a9c')))
    return page(n, 'unk4', vars_('lagoon') + ';--paper:#fff', f'<div class="art">{art("front-iceberg", pal="lagoon")}</div><p class="cap"><b>The picture.</b> {rich(F["ice_caption"])}</p><div class="pad" data-fit><h1>{E(F["unk_head"])}</h1><div class="four">{bl}</div></div>', '')

def map_page(n, F):
    fd = ''.join(f'<div><span class="num">{E(a)}</span><p>{rich(b)}</p></div>' for a, b in F['map_facts'])
    lg = ''.join(f'<div>{star(GPU_COL[f], 22)}<b>{F["totals"].get(f, 0):,}</b><span>{f}</span></div>' for f in FAM)
    mx = F['states'][0][1]; st = ''.join(f'<div><span>{E(a)}</span><i><u style="width:{max(1.2, 100*c/mx):.1f}%"></u></i><b>{c:,}</b></div>' for a, c in F['states'])
    return page(n, 'mapp', vars_('plum-night'), f'<div class="art">{art("map")}</div><div class="pad" data-fit><div class="mleg">{lg}</div><h1>{E(F["map_head"])}</h1><p class="lead">{rich(F["map_text"])}</p><div class="mf">{fd}</div><h2>GPUs by state</h2><div class="sts">{st}</div></div>', 'Discs are moved apart where campuses are close together. The yellow lines point to the true place.')

# ------------------------------------------------------------------ back matter
TOPIC_PAL = ['lagoon', 'raspberry', 'cobalt', 'lime-pop', 'tangerine', 'plum-night', 'mint-morning', 'marigold', 'berry-ice', 'crimson', 'ocean-deep', 'orchid', 'copper', 'royal']
def tcol(i): return PALETTES[TOPIC_PAL[i % len(TOPIC_PAL)]]['land3']
def gl_items(chunk): return [f'<div class="gl"><b>{E(w["term"])}</b> {rich(w["def"])} <span class="pp">{", ".join(map(str, w["pages"]))}</span></div>' for w in chunk]
def glossary(n, words, chunk, last=False, first=False):
    it = ''.join(gl_items(chunk))
    return page(n, 'gloss', vars_('mint-morning'), f'<div class="pad" data-fit>{"<h1>Words worth knowing</h1><p class=lead>The number after each word is the page where it does its work.</p>" if first else ""}<div class="glc{" gfirst" if first else ""}">{it}</div></div>', 'Words worth knowing')
def src_items(chunk):
    def short(u): return re.sub(r'^https?://(www\.)?', '', u).rstrip('/')
    b = []
    for u in chunk:
        ms = ''.join(f'<li><b>{E(m["name"])}, {m["count"]:,} {E(m["family"])}</b> ({E(re.sub(r" x (?=[0-9])", " \u00d7 ", m["how"]))}). <a href="{E(m["url"])}">{E(short(m["url"]))}</a></li>' for m in u['machines_src'])
        ex = f'<p>{rich(u["not_counted"])}</p>' if u.get('not_counted') else ''
        b.append(f'<div class="src"><h3>{u["rank"]}. {E(u["name"])}</h3><ul>{ms}</ul>{ex}</div>')
    return b
def sources(n, chunk, first=False):
    b = ''.join(src_items(chunk))
    return page(n, 'srcs', vars_('glacier') + ';--paper:#fff', f'<div class="pad" data-fit>{"<h1>Where the GPU counts come from</h1><p class=lead>One line for each machine: its name, how many GPUs, how we got the number, and a page that you can check. Read in December 2026.</p>" if first else ""}<div class="srcc{" sfirst" if first else ""}">{b}</div></div>', 'Sources for the GPU counts')
def ix_items(chunk): return [f'<h3 style="background:{x[1]}">{E(x[0])}</h3>' if kind == 'h' else f'<a class="ix" href="#p{x["page"]}"><span class="num">{x["page"]}</span><span><b>{E(x["headline"])}</b><br><i>{E(x["title"])}</i> {E(x["prof"])}, {x["year"]}</span></a>' for kind, x in chunk]
def index_(n, chunk, first=False):
    b = ''.join(ix_items(chunk))
    return page(n, 'index', vars_('sunflower') + ';--paper:#fff', f'<div class="pad" data-fit>{"<h1>All 120 papers, by topic</h1>" if first else ""}<div class="ixc{" xfirst" if first else ""}">{b}</div></div>', 'All 120 papers, by topic')
CAT = {'A': ('#ffffff', '#8d86a3'), 'B': ('#f9b4d0', '#d8356f'), 'C': ('#d8356f', '#d8356f'), 'D': ('#6b0f3f', '#6b0f3f')}      # hollow = not stated; then light to dark = few to many
def cat_dot(c, r=6): return f'<svg viewBox="-8 -8 16 16" width="16" height="16" aria-hidden="true"><circle r="{r}" fill="{CAT[c][0]}" stroke="{CAT[c][1]}" stroke-width="1.6"/></svg>'
def timeline(rows, flags, W=728, link=None):
    """rows = [(year, category, key)]: one dot for each paper. flags = [(name, year + month share, color, step)]"""
    first = 2010; last = max(y for y, _, _ in rows); cols = last - first + 2; cw = W / cols; d = 15.4; H = 330; base = H - 26; g = []
    X = lambda t: (t - first + 1) * cw                                 # left edge of a year; the first column holds everything before 2010
    x0 = X(flags[0][1]); g.append(f'<rect x="{x0:.1f}" y="34" width="{W-x0:.1f}" height="{base-34}" fill="#fff3d1"/>')
    for name, t, c, step in flags:
        x = X(t); y = 12 + step * 17; end = x > W - 60; anchor = 'end' if end else 'start'
        g.append(f'<path d="M{x:.1f} {y+4}V{base}" stroke="#12323b" stroke-width="1.3" stroke-dasharray="1 4" stroke-linecap="round"/><path transform="translate({x:.1f} {y})" d="M0-8L2.4-2.4L8 0L2.4 2.4L0 8L-2.4 2.4L-8 0L-2.4-2.4Z" fill="{c}"/>')
        g.append(f'<text x="{x+(-11 if end else 11):.1f}" y="{y+4.6}" text-anchor="{anchor}" class="fl">{E(name)}</text>')
    for y in sorted({max(first - 1, a) for a, _, _ in rows}):
        xs = X(y) + cw / 2; stack = sorted((r for r in rows if max(first - 1, r[0]) == y), key=lambda r: ('DCBA'.index(r[1]), r[0], r[2]))
        for i, (yy, c, k) in enumerate(stack): cy = base - 10 - i * d; dot = f'<circle cx="{xs:.1f}" cy="{cy:.1f}" r="5.8" fill="{CAT[c][0]}" stroke="{CAT[c][1]}" stroke-width="1.6"/>'; g.append(f'<a href="#{k}" data-k="{k}"><circle cx="{xs:.1f}" cy="{cy:.1f}" r="8.6" fill="#fff" fill-opacity="0"/>{dot}</a>' if link else dot)
    for y in range(first - 1, last + 1): g.append(f'<text x="{X(y)+cw/2:.1f}" y="{H-8}" text-anchor="middle" class="yr">{"older" if y < first else y}</text>')
    g.append(f'<path d="M0 {base}H{W}" stroke="#12323b" stroke-width="1.4"/>')
    return f'<svg class="tl" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="One dot for each of the {len(rows)} papers, placed in the year it came out. Most dots stand before March 2022, when the first GPU of our count was announced.">{"".join(g)}</svg>'
def pages_of(keys, where):
    q = sorted(where[k] for k in keys if k in where); L = [f'<a href="#p{x}">{x}</a>' for x in q]
    return 'Pages ' + (', '.join(L[:-1]) + ' and ' + L[-1] if len(L) > 1 else ''.join(L)) + '.'
def patterns(n, P, where):
    t = P['topics']; mx = max(c for _, c in t)
    tb = ''.join(f'<div class="hb"><span>{E(a)}</span><i style="width:{100*c/mx:.1f}%;background:{tcol(i)}"></i><b>{c}</b></div>' for i, (a, c) in enumerate(t))
    k0, nt = P['note']; note = f'<em>{E(nt)} <a href="#p{where[k0]}">Page {where[k0]}.</a></em>' if k0 in where else ''
    c = P['compute']; cm = max(v for _, _, v in c); cb = ''.join(f'<div class="hb"><span>{E(a)} {cat_dot(k)}</span><i style="width:{100*v/cm:.1f}%;background:{CAT[k][0]};box-shadow:inset 0 0 0 1.6px {CAT[k][1]}">{note if k == "D" else ""}</i><b>{v}</b></div>' for k, a, v in c)
    th = ''.join(f'<div><h2>{E(a)}</h2><p>{rich(b)} <span class="pgs">{pages_of(k, where)}</span></p></div>' for a, b, k in P['threads'])
    A = page(n, 'patt', vars_('teal-pink'), f'<div class="art">{art("back-threads", pal="teal-pink")}</div><p class="cap"><b>The picture.</b> {rich(P["caption"])}</p><div class="pad" data-fit><h1>What 120 papers add up to</h1><div class="threads">{th}</div></div>', '')
    tl = timeline([tuple(r) for r in P['timeline']], [tuple(f) for f in P['flags']])
    Z = page(n + 1, 'patt patz', vars_('teal-pink') + ';--paper:#fff', f'<div class="pad" data-fit><h1>{E(P["compute_head"])}</h1><p class="lead">{rich(P["compute_text"])}</p><h2>Each dot is one paper, in the year it came out</h2>{tl}<div class="hbs cbs">{cb}</div><h2 class="h2b">{E(P["chart_head"])}</h2><div class="hbs tbs">{tb}</div></div>', 'Counted from the 120 pages of this book')
    return [A, Z]
ASKCOL = ['#5b2a9d', '#0d6e6a', '#b02a4c', '#1d4fae', '#8f4708', '#a02786', '#1f7340', '#3a3fa6', '#a8400f', '#0f6590']
def ask(n, K, where):
    c = ''
    for i, (ic, q, a, refs) in enumerate(K['items']):
        pg = sorted(where[r] for r in refs); links = ' and '.join(f'<a href="#p{p}">{p}</a>' for p in pg)
        c += f'<div class="aq" style="background:{ASKCOL[i]}"><div class="ai">{B.prop_svg(ic)}</div><div><h2>{E(q)}</h2><p>{rich(a)} <span>Page{"s" if len(pg) > 1 else ""} {links}.</span></p></div></div>'
    return page(n, 'ask', vars_('sunflower') + ';--paper:#fff3d6', f'<div class="pad" data-fit><h1>{E(K["head"])}</h1><p class="lead">{rich(K["lead"])}</p><div class="aqs">{c}</div></div>', '')
def pictures(n, U, N):
    it = ''.join(f'<div class="pn" style="--c:{PALETTES[u["palette"]]["land3"]}"><span class="num">{u["rank"]}</span><p><b>{E(u["short"])}.</b> {rich(N.get(u["slug"], ""))}</p></div>' for u in U)
    return page(n, 'pics', vars_('sunflower') + ';--paper:#fff', f'<div class="pad" data-fit><h1>What the chapter pictures show</h1><p class="lead">The places are real, but these are storybook views: landmarks stand closer together than in life. In every sky, one star is one GPU.</p><div class="pnl">{it}</div></div>', '')
LINKS = r'(?<![\w/])((?:creativecommons\.org/licenses/by/4\.0)|(?:github\.com/ehzawad/a-sky-full-of-gpus))'
def colophon(n, C):
    sec = ''.join(f'<div{" class=lic" if h == "License" else ""}><h2>{E(h)}</h2>{"".join("<p>" + re.sub(LINKS, r'<a href="https://\1" style="color:inherit">\1</a>', rich(t)) + "</p>" for t in T)}</div>' for h, T in C['sections'])
    return page(n, 'colo', vars_('plum-night'), f'<div class="art">{art("back-end", pal="plum-night")}</div><div class="pad" data-fit><h1>{E(C["head"])}</h1><div class="four cc">{sec}</div></div>', '')
