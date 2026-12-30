#!/usr/bin/env python3
"""python3 build/make.py [--draft]   Builds the whole printed book: build/print.html and "A Sky Full of GPUs.pdf"."""
import sys, os, json, subprocess, re, collections, glob
R='/home/user/sky-book'; sys.path.insert(0,R+'/build'); sys.path.insert(0,R+'/kit')
import book as B, front as F
from kit import PALETTES
DRAFT='--draft' in sys.argv
def paper(k):
    p=f'{R}/data/papers/{k}.json'
    if os.path.exists(p): return json.load(open(p,encoding='utf8'))
    if DRAFT: d=B.load('data/papers/sample-dpo.json'); d['key']=k; d['headline']='(not written yet) '+k; return d
    raise SystemExit('missing page '+k)
def full(key,pal,n,label):
    a=B.art(key,1700,2200,pal); return f'<section class="page full" id="p{n}" style="{B.vars_(pal)}" aria-label="{B.E(label)}">{a}</section>'
def chunks(L,sizes):
    out=[];i=0;j=0
    while i<len(L): s=sizes[min(j,len(sizes)-1)]; out.append(L[i:i+s]); i+=s; j+=1
    return out
def main():
    B.PRINT='--no-curves' not in sys.argv
    U=B.unis(); P=B.load('data/primer.json'); FJ=B.load('data/front.json'); FIRST=8+len(P); pages=[]; marks=[]
    for u in U:
        if DRAFT:
            for a,b in (('story',['Placeholder.']*2),('sure','Placeholder.'),('unsure','Placeholder.'),('machines_src',[])): u.setdefault(a,b)
    pap={k:paper(k) for u in U for p in u['professors'] for k in p['papers']}
    where={}; n=FIRST
    for u in U:
        u['page']=n
        for i,p in enumerate(u['professors']):
            for j,k in enumerate(p['papers']): where[k]=n+2+i*2+j
        n+=6
    back=n
    # words: one entry per term, with every page that uses it
    W=collections.OrderedDict()
    for w in FJ.get('primer_words',[]): W[w['term'].lower()]=dict(term=w['term'],**{'def':w['def']},pages=[w['page']])
    for k,d in pap.items():
        w=d.get('word') or {}
        if w.get('term'):
            t=w['term'].strip(); q=W.setdefault(t.lower(),dict(term=t,**{'def':w['def']},pages=[]))
            if where[k] not in q['pages']: q['pages'].append(where[k])
    GF=B.load('data/gloss_fix.json')          # stand-alone wording for definitions that lean on their page
    for k,w in W.items():
        if k in GF: w['def']=GF[k]
        if re.search(r'\b(here|this page|this story|step \d|this AI|the team|this one|above|below)\b',w['def']): print('GLOSSARY leans on its page:',w['term'],'|',w['def'])
    words=sorted(W.values(),key=lambda w:re.sub(r'[^a-z0-9]','',w['term'].lower())); json.dump(words,open(R+'/data/words.json','w'),ensure_ascii=False,indent=1)
    T=collections.Counter(d['topic'] for d in pap.values()); topics=[t for t,_ in T.most_common()]
    IX=[]
    for i,t in enumerate(topics):
        IX.append(('h',(t[0].upper()+t[1:],F.tcol(i))))
        for k in sorted((k for k in pap if pap[k]['topic']==t),key=lambda k:where[k]): IX.append(('p',dict(page=where[k],headline=pap[k]['headline'],title=pap[k]['title'].rstrip('.')+'.',prof=next(p['name'] for u in U for p in u['professors'] if k in p['papers']),year=pap[k]['year'])))
    frame=lambda c:B.doc([f'<section class="page {c}" style="overflow:visible"><div class="pad"><div id="box"></div></div></section>']); job=R+'/build/pack.json'
    json.dump([dict(name=k,file=f'{R}/build/pack-{k}.html',doc=frame(c),items=it,cls=cl,first=fi) for k,c,it,cl,fi in (('words','gloss',F.gl_items(words),'glc','gfirst'),('sources','srcs',F.src_items(U),'srcc','sfirst'),('index','index',F.ix_items(IX),'ixc','xfirst'))],open(job,'w'))
    r=subprocess.run(['node',R+'/build/pack.cjs',job],capture_output=True,text=True); S=json.loads(r.stdout) if r.returncode==0 else sys.exit(r.stderr[-1500:]); [os.remove(f) for f in glob.glob(R+'/build/pack-*.html')+[job]]
    gw=chunks(words,S['words']); gs=chunks(U,S['sources']); gi=chunks(IX,S['index']); print('list pages',S)
    p_ask=back+2; p_pics=back+3; p_words=back+4; p_src=p_words+len(gw); p_ix=p_src+len(gs); p_col=p_ix+len(gi)
    extras=[('Start here',2),('The map',4),('The ranking',5),('What we counted',6),('What we do not know',7),('AI in eight pictures',8),('What 120 papers add up to',back),('Ten questions to ask',p_ask),('The chapter pictures',p_pics),('Words worth knowing',p_words),('Sources, index and credits',p_src)]
    FJ['newer_top']=sorted(U,key=lambda u:(-F.newer(u),u['rank']))[:10]
    samp=pap.get(FJ.get('sample_key','')) or pap[U[0]['professors'][0]['papers'][0]]
    add=lambda h,t=None,l=0:(pages.append(h),marks.append((t,len(pages),l)) if t else None)
    add(full('cover','coral-dusk',1,'Cover'),'Cover'); add(F.start(2,samp,U,where[samp['key']],8),'Start here'); add(F.contents(U,3,FIRST,extras),'Contents'); add(F.map_page(4,FJ),'The map'); add(F.ranking(U,5,FJ.get('near','')),'The ranking'); add(F.rules(6,FJ),'What we counted'); add(F.unknowns(7,FJ),'What we do not know')
    for i,d in enumerate(P): add(B.primer_page(d,8+i),d['headline'] if i else 'AI in eight pictures',0 if i==0 else 1)
    for u in U:
        n=u['page']; add(full('open-'+u['slug'],u['palette'],n,u['name']),f"{u['rank']}. {u['short']}")
        for p in u['professors']: p['headlines']=[pap[k]['headline'] for k in p['papers']]; p.setdefault('question','(question)'); p.setdefault('bio','(bio)'); p.setdefault('emblem','robot')
        add(B.people_page(u,n+1).replace('{SRC}',str(p_src)))
        for p in u['professors']:
            for k in p['papers']: add(B.paper_page(pap[k],u['palette'],where[k]),f"{p['name']}: {pap[k]['headline']}",1)
    A,Z=F.patterns(back,FJ['patterns'],where); add(A,'What 120 papers add up to'); add(Z); add(F.ask(p_ask,FJ['ask'],{**where,'rules':6,'threads':back+1,'colophon':p_col}),'Ten questions to ask of any AI claim'); add(F.pictures(p_pics,U,B.load('data/opener_notes.json')),'What the chapter pictures show')
    for i,c in enumerate(gw): add(F.glossary(p_words+i,words,c,first=i==0),'Words worth knowing' if i==0 else None)
    for i,c in enumerate(gs): add(F.sources(p_src+i,c,first=i==0),'Sources for the GPU counts' if i==0 else None)
    for i,c in enumerate(gi): add(F.index_(p_ix+i,c,first=i==0),'All 120 papers, by topic' if i==0 else None)
    add(F.colophon(p_col,FJ['colophon_print']),'How this book was made'); add(full('back-cover','plum-night',p_col+1,'Back cover'))
    only=[int(x) for a in sys.argv if a.startswith('--only=') for x in a[7:].split(',')]      # --only=4,196 renders just those pages as pictures
    if only:
        print(len(pages),'pages; back matter starts at',back)
        S='/tmp/sky-book/renders'; H=S+'/only.html'; open(H,'w',encoding='utf8').write(B.doc([pages[i-1] for i in only if i<=len(pages)]))
        r=subprocess.run(['node',R+'/build/measure.cjs',H,S+'/only'],capture_output=True,text=True); print(r.stdout[-1500:],r.stderr[-800:]); return
    H=R+'/build/print.html'; open(H,'w',encoding='utf8').write(B.doc(pages)); out=R+('/draft.pdf' if DRAFT else '/A Sky Full of GPUs.pdf')
    r=subprocess.run(['node',R+'/build/pdf.cjs',H,R+'/build/raw.pdf'],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-2000:]); sys.exit(1)
    rep=json.loads(r.stdout); bad=[(x['id'],x['over'],x['where'],x['cls']) for x in rep if x['over']>0]; json.dump(rep,open(R+'/build/fit-report.json','w'))
    print(len(pages),'pages; pages that do not fit:',bad)
    from pypdf import PdfReader,PdfWriter
    rd=PdfReader(R+'/build/raw.pdf'); print('PDF pages',len(rd.pages)); w=PdfWriter(clone_from=rd); par=None
    w.outline.clear() if hasattr(w.outline,'clear') else None
    for t,i,l in marks:
        q=w.add_outline_item(t,i-1,parent=par if l else None)
        if not l: par=q
    w.add_metadata({'/Title':'A Sky Full of GPUs','/Subject':'30 American universities, 60 professors and 120 AI papers, in plain words and full color','/Keywords':'AI, GPU, H100, H200, B200, B300, universities, research, picture book','/Author':'ehzawad','/Rights':'CC BY 4.0, https://creativecommons.org/licenses/by/4.0/'}); w.page_layout='/TwoPageRight'; w.page_mode='/UseOutlines'
    mid=R+'/build/mid.pdf'; w.write(mid); os.remove(R+'/build/raw.pdf')
    import slim, pikepdf; pikepdf.settings.set_flate_compression_level(9); slim.main(mid,out); os.remove(mid); print('wrote',out,round(os.path.getsize(out)/1e6,1),'MB')
if __name__=='__main__': main()
