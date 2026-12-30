#!/usr/bin/env python3
"""Builds the web edition into dist/: index.html, app.js, book.json, fonts/, art/ (each SVG carries its own subset font)."""
import sys, os, json, re, shutil, base64, io, glob
R='/home/user/sky-book'; sys.path.insert(0,R+'/build'); sys.path.insert(0,R+'/kit')
from fontTools.ttLib import TTFont
from fontTools import subset
import book as B, front as FR
from kit import PALETTES, PROPS, ink_on, contrast, mix, lighten
D=R+'/dist'
def embed(svg):
    """put a subset of the lettering font inside the picture, so it looks the same everywhere"""
    css=''
    for fam,f in (('Gabarito','Gabarito.ttf'),('Atkinson Hyperlegible Next','AtkinsonNext.ttf')):
        t=''.join(re.findall(r'<text[^>]*font-family="'+fam+r'"[^>]*>(.*?)</text>',svg,re.S)); t=re.sub(r'<[^>]+>','',t).replace('&amp;','&').replace('&quot;','"').replace('&#x27;',"'").replace('&lt;','<').replace('&gt;','>')
        if not t: continue
        o=subset.Options(); o.flavor='woff2'; o.layout_features=['kern','liga']; o.notdef_outline=True; o.name_IDs=[]; o.hinting=False
        F=TTFont(f'{R}/fonts/{f}'); s=subset.Subsetter(o); s.populate(text=t); s.subset(F); F.flavor='woff2'; b=io.BytesIO(); F.save(b)
        css+=f'@font-face{{font-family:"{fam}";font-weight:200 900;src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()}) format("woff2")}}'
    return svg.replace('<defs>',f'<defs><style>{css}</style>',1) if css else svg
def vars_js(pal):
    p=PALETTES[pal]; s=B.vars_(pal); g=lambda k:re.search(rf'--{k}:([^;]+)',s+';').group(1)
    return dict(paper=p['paper'],ink=p['ink'],deep=g('deep'),a=p['a'],ona=ink_on(p['a']),b=B.panel(p)[0],onb=B.panel(p)[1],d=p['d'],cap=g('cap'))
def main():
    shutil.rmtree(D,ignore_errors=True); os.makedirs(D+'/art'); os.makedirs(D+'/fonts')
    PDF=json.load(open(R+'/data/pdf_asset.json')) if os.path.exists(R+'/data/pdf_asset.json') else None      # where the print edition was uploaded: {url, mb, pages}
    U=B.unis(); papers={}; order=[]; ON=B.load('data/opener_notes.json')
    for u in U:
        u['v']=vars_js(u['palette'])
        for a,b in (('machines_src',[]),('story',[]),('sure',''),('unsure',''),('machines',[])):
            if a not in u: print('no audit yet:',u['slug'],a); u[a]=b
        for m in u['machines']: m['model']=B.chip_name(m)
        u['pic']=ON.get(u['slug'],'')
        for pr in u['professors']:
            pr['svg']=f'<svg viewBox="0 0 32 32" aria-hidden="true">{PROPS[pr.get("emblem","robot")]}</svg>'
            for k in pr['papers']:
                f=f'{R}/data/papers/{k}.json'
                if not os.path.exists(f): print('missing page',k); continue
                d=json.load(open(f,encoding='utf8')); d={q:d.get(q) for q in ('headline','title','authors_html','venue','year','citations','url','problem','idea','steps','found','assume','actually','unknown','compute','word','caption','alt','topic')}; d['venue']=B.venue(d['venue']); d.update(prof=pr['name'],uni=u['short'],slug=u['slug']); papers[k]=d; order.append(k)
    F=json.load(open(R+'/data/front.json')); P=json.load(open(R+'/data/primer.json')); W=json.load(open(R+'/data/words.json')) if os.path.exists(R+'/data/words.json') else []
    LAB=dict(rules=('ranking','See the ranking'),threads=('machines-used','See what the papers ran on'),colophon=('about','How this book was made'))
    F['ask']['items']=[dict(svg=f'<svg viewBox="0 0 32 32" aria-hidden="true">{PROPS[ic]}</svg>',c=FR.ASKCOL[i],q=q,a=a,refs=[list(LAB[r]) if r in LAB else [r,papers[r]['headline'] if r in papers else r] for r in refs]) for i,(ic,q,a,refs) in enumerate(F['ask']['items'])]
    pt=F['patterns']; pt['svg']=FR.timeline([tuple(r) for r in pt['timeline']],[tuple(f) for f in pt['flags']],link=True); pt['cat']={k:list(v) for k,v in FR.CAT.items()}; pt.pop('timeline'); pt['threads']=[dict(h=a,t=b,keys=[k for k in c if k in papers]) for a,b,c in pt['threads']]
    spots=json.load(open(R+'/data/mapspots.json'))
    def curl(x,k=''):
        if isinstance(x,dict): return {a:curl(b,a) for a,b in x.items()}
        if isinstance(x,list): return [curl(a,k) for a in x]
        return B.typo(x) if isinstance(x,str) and k not in ('svg','v','slug','key','palette','url','keys') else x
    U,papers,P,W,F=map(curl,(U,papers,P,W,F))
    json.dump(dict(unis=U,papers=papers,order=order,primer=P,words=W,front=F,spots=spots,pdf=PDF),open(D+'/book.json','w'),ensure_ascii=False,separators=(',',':'))
    keys=['hero','map','front-iceberg','back-threads']+[p['key'] for p in P]+order+['open-'+u['slug'] for u in U]; miss=[]
    for k in keys:
        f=f'{R}/art/{k}.svg'
        if os.path.exists(f): open(f'{D}/art/{k}.svg','w',encoding='utf8').write(embed(B.curl_svg(open(f,encoding='utf8').read())))
        else: miss.append(k)
    # light previews for the gallery: one lossless sheet per chapter
    import subprocess; from PIL import Image; T=D+'/tmp'; os.makedirs(T); jobs=[]
    for u in U:
        ks=[k for pr in u['professors'] for k in pr['papers']]; fs=[]
        for i,k in enumerate(ks):
            f=f'{R}/art/{k}.svg'
            if k in papers: papers[k]['t']=[u['slug'],i%2,i//2]
            if os.path.exists(f): t=re.sub(r'(id="|url\(#|href="#)',lambda m:m[1]+f'q{i}-',B.curl_svg(open(f,encoding='utf8').read())); open(f'{T}/{k}.svg','w',encoding='utf8').write(t); fs.append(f'{T}/{k}.svg')
            else: fs.append('')
        jobs.append(dict(svg=fs,out=f"{T}/{u['slug']}.png"))
    json.dump(jobs,open(T+'/jobs.json','w')); subprocess.run(['node',R+'/build/thumbs.cjs',T+'/jobs.json'],check=True)
    from concurrent.futures import ThreadPoolExecutor as TP
    with TP(4) as ex: list(ex.map(lambda u:Image.open(f"{T}/{u['slug']}.png").convert('RGB').save(f"{D}/art/t-{u['slug']}.webp",lossless=True,quality=70,method=4),U))
    shutil.rmtree(T); json.dump(dict(unis=U,papers=papers,order=order,primer=P,words=W,front=F,spots=spots,pdf=PDF),open(D+'/book.json','w'),ensure_ascii=False,separators=(',',':'))
    for a,b in (('skybook-400','skybook-400'),('skybook-700','skybook-700'),('skybook-400i','skybook-400i')):
        t=TTFont(f'{R}/fonts/{a}.ttf'); t.flavor='woff2'; t.save(f'{D}/fonts/{b}.woff2')
    shutil.copy(R+'/fonts/gabarito-latin-wght-normal.woff2',D+'/fonts/gabarito.woff2'); [shutil.copy(f'{R}/fonts/skybook-ext-{w}.woff2',D+'/fonts/') for w in (400,700)]
    for f in ('index.html','app.js'): shutil.copy(f'{R}/web/{f}',f'{D}/{f}')
    fs=[p for p in glob.glob(D+'/**/*',recursive=True) if os.path.isfile(p)]; print(len(fs),'files,',round(sum(map(os.path.getsize,fs))/1e6,1),'MB; missing art:',miss)
if __name__=='__main__': main()
