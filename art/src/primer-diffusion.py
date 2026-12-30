import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import re
from PIL import Image, ImageDraw          # only used to look up the picture's colours for the noisy sheets; no bitmap ends up in the SVG
# Laundry day: one sheet of random coloured fuzz is washed again and again. Every wash takes out a little noise from the WHOLE picture,
# and the words on the soap steer every wash, so the fuzz turns into a fox in the snow.
s=Scene('primer-diffusion','orchid',title='Diffusion: washing the noise out of a picture',
 desc='Chip scrubs at a wooden tub with a big bar of soap that says a fox in the snow, while on the washing line above the same sheet hangs four times, changing from random colored squares to a clear picture of a fox in the snow.')
R=random.Random(11); INK='#1d1238'; PW,PH=400,450
NOISE=['#ff2f86','#ffb52e','#27c7e8','#53dc7c','#a566ff','#ff6a2b','#ffe14d','#ffffff','#e05cd0','#4f7bff','#6a1fb5']

# ================================================================ a small path engine: parse, move, bend like cloth
def parse(d):
    """SVG path -> [[start,[(c1,c2,end),...],closed],...]; every segment becomes a cubic curve."""
    tk=re.findall(r'[MLHVCQZ]|-?\d*\.?\d+(?:e-?\d+)?',d); i=0; out=[]; cur=(0,0); C=''; sub=None
    def num():
        nonlocal i; i+=1; return float(tk[i-1])
    lin=lambda a,b:((a[0]+(b[0]-a[0])/3,a[1]+(b[1]-a[1])/3),(a[0]+(b[0]-a[0])*2/3,a[1]+(b[1]-a[1])*2/3),b)
    while i<len(tk):
        if tk[i].isalpha(): C=tk[i]; i+=1
        if C=='M': cur=(num(),num()); sub=[cur,[],False]; out.append(sub); C='L'
        elif C in 'LHV': p=(num() if C!='V' else cur[0], num() if C!='H' else cur[1]); sub[1].append(lin(cur,p)); cur=p
        elif C=='C': a,b,p=(num(),num()),(num(),num()),(num(),num()); sub[1].append((a,b,p)); cur=p
        elif C=='Q': q,p=(num(),num()),(num(),num()); m=lambda e:(e[0]+(q[0]-e[0])*2/3,e[1]+(q[1]-e[1])*2/3); sub[1].append((m(cur),m(p),p)); cur=p
        elif C=='Z':
            if math.dist(cur,sub[0])>.01: sub[1].append(lin(cur,sub[0]))
            sub[2]=True; cur=sub[0]
    return out
def ell(x,y,rx,ry=None):
    ry=ry or rx; k=.5523; return f'M{x-rx} {y}C{x-rx} {y-ry*k} {x-rx*k} {y-ry} {x} {y-ry}C{x+rx*k} {y-ry} {x+rx} {y-ry*k} {x+rx} {y}C{x+rx} {y+ry*k} {x+rx*k} {y+ry} {x} {y+ry}C{x-rx*k} {y+ry} {x-rx} {y+ry*k} {x-rx} {y}Z'
def fmap(P,f): return [[f(*a),[(f(*p),f(*q),f(*r)) for p,q,r in S],z] for a,S,z in P]
def affine(x=0,y=0,k=1,rot=0,flip=False):
    a=math.radians(rot); c,q=math.cos(a)*k,math.sin(a)*k; m=-1 if flip else 1; return lambda u,v:(x+c*u*m-q*v,y+q*u*m+c*v)
def split(P,step):
    out=[]
    for a,S,z in P:
        cur=a; T=[]
        for p,q,r in S:
            n=max(1,math.ceil((math.dist(cur,p)+math.dist(p,q)+math.dist(q,r))/step))
            for k in range(n,1,-1):
                l=lambda A,B:(A[0]+(B[0]-A[0])/k,A[1]+(B[1]-A[1])/k); A,B,C=l(cur,p),l(p,q),l(q,r); D,E=l(A,B),l(B,C); F=l(D,E); T.append((A,D,F)); cur,p,q=F,E,C
            T.append((p,q,r)); cur=r
        out.append([a,T,z])
    return out
def bend(d,f,step=70):
    """Path string (or parsed path) pushed through the cloth function f. Tangents are carried along, so the curves stay smooth."""
    def push(a,b):                            # f(a) + derivative of f at a, applied to (b-a)
        e=.5; A=f(*a); X,X2,Y,Y2=f(a[0]+e,a[1]),f(a[0]-e,a[1]),f(a[0],a[1]+e),f(a[0],a[1]-e); u,v=b[0]-a[0],b[1]-a[1]
        return (A[0]+(X[0]-X2[0])*u+(Y[0]-Y2[0])*v,A[1]+(X[1]-X2[1])*u+(Y[1]-Y2[1])*v)
    o=''; g=lambda p:f'{f1(p[0])} {f1(p[1])}'
    for a,S,z in split(parse(d) if isinstance(d,str) else d,step):
        o+='M'+g(f(*a)); cur=a
        for p,q,r in S: o+=f'C{g(push(cur,p))} {g(push(r,q))} {g(f(*r))}'; cur=r
        o+='Z' if z else ''
    return o

# ================================================================ the picture itself: a fox in the snow, drawn in a 400 x 450 box
class Pic:
    def __init__(self): self.S=[]
    def add(self,d,fill,op=None,f=None,stroke=None,sw=0): P=parse(d); self.S.append((fmap(P,f) if f else P,fill,op,stroke,sw))
    def draw(self,f,k=1,step=70):
        for P,fill,op,st,sw in self.S: s.path(bend(P,f,step),fill or 'none',st,f1(sw*k) if st else 0,opacity=op)
    def colours(self,nx,ny):
        """Average colour of the picture in each cell of an nx by ny grid."""
        im=Image.new('RGB',(PW*2,PH*2),'#ffffff')
        for P,fill,op,st,sw in self.S:
            if not fill: continue
            m=Image.new('L',im.size,0); D=ImageDraw.Draw(m)
            for a,S,z in P:
                L=[a]; cur=a
                for p,q,r in S:
                    for t in (.1*n for n in range(1,11)): w=1-t; L.append(tuple(w**3*cur[i]+3*w*w*t*p[i]+3*w*t*t*q[i]+t**3*r[i] for i in (0,1)))
                    cur=r
                D.polygon([(x*2,y*2) for x,y in L],fill=int(255*(1 if op is None else op)))
            im.paste(Image.new('RGB',im.size,fill),(0,0),m)
        im=im.resize((nx,ny),Image.BOX); return ['#%02x%02x%02x'%im.getpixel((i,j)) for j in range(ny) for i in range(nx)]
def pine(p,x,y,h,col):
    dk=darken(col,.30); f=affine(x,y,h/100); p.add('M-5 0L-5 -22L5 -22L5 0Z','#4b2a4f',f=f)
    for a,b,w in ((-14,-58,27),(-36,-78,22),(-58,-101,16)):
        p.add(f'M{-w} {a}C{-w*.6} {a-6} {-w*.3} {b+16} 0 {b}C{w*.3} {b+16} {w*.6} {a-6} {w} {a}C{w*.5} {a+5} {-w*.5} {a+5} {-w} {a}Z',col,f=f)
        p.add(f'M0 {b}C{w*.3} {b+16} {w*.6} {a-6} {w} {a}C{w*.6} {a+3.6} {w*.3} {a+4} {w*.06} {a+4}C{w*.2} {a-10} {w*.14} {b+18} 0 {b}Z',dk,f=f)
        p.add(f'M0 {b}C{-w*.22} {b+12} {-w*.4} {b+20} {-w*.62} {b+27}C{-w*.42} {b+31} {-w*.32} {b+24} {-w*.2} {b+25}C{-w*.1} {b+27} {-w*.02} {b+33} {w*.1} {b+25}C{w*.2} {b+22} {w*.3} {b+30} {w*.52} {b+25}C{w*.36} {b+18} {w*.2} {b+11} 0 {b}Z','#ffffff',f=f)
def fox(p,x,y,k):
    f=affine(x,y,k); O,OL,OD,W,WD,DK='#f9772a','#ff9440','#d9540f','#fff8ef','#f0d9dc','#3b1636'
    A=lambda d,c,op=None:p.add(d,c,op,f); H=affine(x-2,y-206*k,k,-5); B=lambda d,c,op=None,stroke=None,sw=0:p.add(d,c,op,H,stroke,sw*k)
    A('M-104 2C-60 -10 120 -12 196 0C150 16 -60 18 -104 2Z','#a9cdee')
    # tail with a white tip
    A('M40 -20C84 12 178 14 194 -58C206 -118 170 -152 128 -170C140 -138 134 -118 112 -98C86 -76 48 -70 40 -20Z',O); A('M40 -20C84 12 178 14 194 -58C197 -72 197 -86 194 -98C182 -52 116 -14 40 -20Z',OD)
    A('M194 -98C190 -136 162 -156 128 -170C140 -138 134 -118 112 -98C122 -104 128 -96 134 -88C142 -100 150 -96 156 -84C166 -100 180 -96 189 -78C194 -84 195 -92 194 -98Z',W); A('M194 -98C190 -136 162 -156 128 -170C158 -150 172 -126 172 -92C180 -92 185 -86 189 -78C194 -84 195 -92 194 -98Z',WD)
    # body, bib, legs
    A('M-40 -178C-50 -134 -88 -100 -88 -44C-88 -12 -70 0 -42 0H42C70 0 88 -12 88 -44C88 -100 50 -134 40 -178Z',O); A('M40 -178C50 -134 88 -100 88 -44C88 -12 70 0 42 0H26C60 -26 62 -104 18 -178Z',OD); A('M-88 -44C-88 -76 -70 -96 -54 -70C-42 -48 -44 -14 -50 0C-74 -2 -88 -14 -88 -44Z',OL)
    A('M-37 -174C-48 -140 -40 -116 -30 -100L-22 -110L-14 -84L-3 -100L7 -80L15 -102L26 -98C40 -118 46 -142 37 -174Z',W); A('M37 -174C46 -142 40 -118 26 -98L15 -102L7 -80L2 -90C26 -110 30 -146 22 -174Z',WD)
    for m in (-1,1):
        q=affine(x,y,k,0,m<0); p.add('M3 -62C3 -40 3 -24 3 -8C3 4 38 5 37 -7C35 -30 36 -54 40 -76C30 -98 10 -90 3 -62Z',OL if m<0 else O,None,q); p.add('M3.4 -42C3 -28 3 -16 3 -8C3 4 38 5 37 -7C36 -20 35 -32 35.6 -44C26 -36 14 -36 3.4 -42Z',DK,None,q)
    # ears, head, mask
    for m in (-1,1):
        q=lambda u,v,m=m:H(u*m,v); E=lambda d,c:p.add(d,c,None,q)
        E('M20 -58C34 -92 58 -122 84 -134C94 -100 92 -62 76 -24Z',O if m<0 else OD); E('M84 -134C87 -124 89 -112 89.6 -100C80 -104 70 -106 60 -106C68 -118 76 -128 84 -134Z',DK); E('M36 -56C46 -80 60 -98 76 -108C82 -84 80 -58 70 -32Z','#7a2b46'); E('M44 -44C50 -60 58 -70 66 -76C72 -60 72 -46 66 -30Z','#ffc7b0')
    B('M0 -66C36 -66 64 -52 78 -26C86 -10 98 4 112 18C96 22 88 32 74 42C52 60 26 72 0 78C-26 72 -52 60 -74 42C-88 32 -96 22 -112 18C-98 4 -86 -10 -78 -26C-64 -52 -36 -66 0 -66Z',O); B('M0 -66C36 -66 64 -52 78 -26C86 -10 98 4 112 18C96 22 88 32 74 42C64 50 52 57 40 63C66 20 60 -40 0 -66Z',OD,.8)
    B('M-108 18C-84 6 -56 4 -36 14C-18 24 -8 38 0 54C8 38 18 24 36 14C56 4 84 6 108 18C96 22 88 32 74 42C52 60 26 72 0 78C-26 72 -52 60 -74 42C-88 32 -96 22 -108 18Z',W); B('M108 18C96 22 88 32 74 42C52 60 26 72 0 78C-6 76 -12 75 -18 72C30 66 70 44 84 11C92 12 100 14 108 18Z',WD)
    B('M-70 -30C-62 -46 -44 -56 -26 -58',None,stroke='#ffb676',sw=7)
    for m in (-1,1): B(ell(38*m,0,10.5,13.5),DK); B(ell(38*m-3.6,-5,4),'#ffffff'); B(f'M{26*m} -20C{32*m} -27 {42*m} -28 {50*m} -22',None,stroke='#b8420a',sw=5); B(ell(62*m,27,11,6.5),'#ffae9e',.75)
    B('M-14 45C-14 36 14 36 14 45C14 54 5 61 0 61C-5 61 -14 54 -14 45Z',DK); B(ell(-4,43,3.8,2.2),'#ffffff',.9); B('M0 60C-1 68 -12 70 -18 63M0 60C1 68 12 70 18 63',None,stroke=DK,sw=3.6)
def fox_scene():
    p=Pic(); A=p.add
    A('M-9 -9H409V459H-9Z','#2446b8'); A('M-9 78C60 52 120 92 200 74C280 56 340 84 409 62V459H-9Z','#2f6fe0'); A('M-9 150C70 128 130 168 210 146C290 126 340 158 409 138V459H-9Z','#46a4f5'); A('M-9 226C70 206 150 240 230 222C300 206 350 230 409 214V459H-9Z','#8fd6ff')
    A(ell(206,176,138),'#fff3c4',.28); A(ell(206,176,116),'#fff0b3'); A(ell(150,120,13),'#ffe08a',.7); A(ell(292,196,17),'#ffe08a',.7); A(ell(262,92,9),'#ffe08a',.7)
    A('M-9 296C50 262 110 268 170 292C240 318 320 262 409 282V459H-9Z','#cfe6fb'); A('M-9 318C60 296 130 300 200 318C270 334 340 300 409 306V459H-9Z','#e9f5ff')
    pine(p,112,330,150,'#1d7f8f'); pine(p,322,328,140,'#1d7f8f'); pine(p,46,356,258,'#0f5a73'); pine(p,366,352,232,'#0f5a73')
    A('M-9 352C60 330 140 338 200 346C280 356 340 334 409 340V459H-9Z','#ffffff'); A('M-9 420C80 398 170 430 260 418C320 410 360 398 409 402V459H-9Z','#d5e8fb')
    for a,b in ((22,434),(50,424),(78,434)): A(ell(a,b,7,4.6)+ell(a-6,b-6,2.4)+ell(a,b-8,2.4)+ell(a+6,b-6,2.4),'#a9cdee')
    fox(p,182,416,.98)
    for x,y,r in ((26,44,5),(92,20,4),(140,40,3.4),(330,34,5),(376,92,4),(300,60,3),(18,150,4),(60,96,4),(372,176,4),(24,250,4),(386,240,5),(262,40,4),(56,196,3.4),(80,286,4),(12,330,4)): A(ell(x,y,r),'#ffffff')
    return p
P=fox_scene(); NX,NY=22,25
N0=[R.choice(NOISE) for _ in range(NX*NY)]                                              # ONE noise pattern, used by every sheet: it is the same picture each time
N1=[mix(p,q,R.uniform(.48,.68)) for p,q in zip(P.colours(NX,NY),N0)]                    # after a first wash: more than half noise, the rest is the picture
def mosaic(f,nx,ny,cols,op=None):
    """Grid of little quads bent by f; cells of one colour share one path."""
    G={}; cw,ch=PW/nx,PH/ny; g=.03*cw
    for n,c in enumerate(cols):
        i,j=n%nx,n//nx; G.setdefault(c,[]).append('M'+'L'.join('%s %s'%tuple(map(f1,f(a,b))) for a,b in ((i*cw-g,j*ch-g),((i+1)*cw+g,j*ch-g),((i+1)*cw+g,(j+1)*ch+g),(i*cw-g,(j+1)*ch+g)))+'Z')
    if op: s.raw(f'<g opacity="{op}">')
    for c,L in G.items(): s.path(''.join(L),c)
    if op: s.raw('</g>')

# ================================================================ background: dusk sky, hills, lawn
s.sky('#8a1fa8','#d84fc9','#ffc4e2'); s.rays(1290,390,'#ffffff',n=30,opacity=.10)       # rays lead the eye to the finished picture
for x,y,w in ((235,92,250),(640,74,200),(905,66,150)): s.cloud(x,y,w,color='#c667d6',opacity=.55,shade=False)
s.hills(548,'#c044b8',amp=60,n=3,seed=2)
for x,y,h,k in ((330,640,96,'pine'),(396,640,118,'round'),(826,628,130,'pine'),(888,632,100,'round'),(954,640,134,'pine')): s.tree(x,y,h,color='#a035a8',kind=k)
s.hills(626,'#8f2b95',amp=40,n=4,seed=5); s.hills(700,'#4fcf86',amp=24,n=3,seed=1); s.hills(905,'#2ba372',amp=20,n=4,seed=3)

# ================================================================ helpers for the scene
def rope(x):
    if x<=1006: t=(x+40)/1046; return 112-28*t+237.6*t*(1-t)
    t=(x-1006)/634; return 84-28*t+140.8*t*(1-t)
def sheet(x0,w,cols=None,pic=None,op=None,n=2.2,ph=0,lean=.05,pegs=(.02,.5,.98),hero=False):
    """A printed cloth pegged to the line. cols = noise cells; op = noise laid over the picture; pic = faint picture laid over the noise."""
    h=w*PH/PW; b=.045; bx,by=b*PW,b*PH; still=.35 if hero else 1; W=lambda d,st=40:bend(d,f,st)
    def f(px,py):
        u,v=px/PW,py/PH; vv=max(0,v); q=2*math.pi*(n*u+.12*v)+ph; e=still+(1-still)*vv**5
        k=next((math.sin(math.pi*(u-a)/(c-a)) for a,c in zip(pegs,pegs[1:]) if a<=u<=c),0)
        Y=rope(x0+w*u); up=max(0,min(1,1-v))
        if hero: flat=rope(x0)+(rope(x0+w)-rope(x0))*u; Y=flat+(Y-flat)*up**5           # the sag of the line stays near the hem, so the picture is not bent
        return (x0+w*u+lean*w*vv**1.6+.007*w*math.sin(q+1.1)*(.1+.9*vv)*e, Y+10+k*.028*w*up**(12 if hero else 2)+h*v+.013*h*math.sin(q)*(.08+.92*vv)*e)
    out=W(f'M{-bx} {-by*1.2}H{PW+bx}V{PH+by}H{-bx}Z',26)
    with s.at(w*.026,w*.04): s.path(out,NIGHT,opacity=.20)
    s.path(out,'#fffafd'); cp=s.clip(f'<path d="{W(f"M0 0H{PW}V{PH}H0Z")}"/>'); s.raw(f'<g clip-path="{cp}">')
    if pic is None: P.draw(f,w/PW,48 if hero else 90)
    if cols: mosaic(f,NX,NY,cols,op)
    if pic: s.raw(f'<g opacity="{pic}">'); P.draw(f,w/PW,90); s.raw('</g>')
    s.raw('</g>')
    for k in range(-1,int(n)+2):                                                        # folds: one lit, one shaded, per wave
        for off,col,o in ((.02,'#ffffff',.17),(.30,NIGHT,.13)):
            u0=(k+off-ph/(2*math.pi))/n; a0,a1=max(-b,min(1+b,u0)),max(-b,min(1+b,u0+.42/n)); am=(a0+a1)/2
            if a1-a0>.02: s.path(W(f'M{a0*PW} {PH}H{a1*PW}V{PH+by}H{a0*PW}Z' if hero else f'M{am*PW} {-by}L{a1*PW} {PH+by}H{a0*PW}Z'),col,opacity=o)
    if hero: s.path(W(f'M{.035*PW} {-by*.6}L{.10*PW} {PH}H{-.03*PW}Z'),'#ffffff',opacity=.13); s.path(W(f'M{.955*PW} {-by*.6}L{.985*PW} {PH}H{.915*PW}Z'),'#ffffff',opacity=.12)
    s.path(W(f'M{PW+bx*.25} {-by*1.2}H{PW+bx}V{PH+by}H{-bx}V{PH+by*.35}H{PW+bx*.25}Z'),NIGHT,opacity=.13)
    for u in pegs:
        with s.at(x0+w*u,rope(x0+w*u),max(.8,w/370),3): s.rect(-9,-20,18,52,'#ffd45e',r=5); s.rect(1,-20,8,52,'#e29a24',r=4); s.rect(-9,-3,18,6,'#8a4b2a')
    return lambda u:f(u*PW,PH+by*.45)                                                   # a point on the bottom hem, for tying a tag to it
KEEP=[(405,800,62),(822,786,58),(290,790,20)]                                           # discs where no flying bits may land
def bit(x,y,z,col=None): s.raw(f'<rect x="{f1(x-z/2)}" y="{f1(y-z/2)}" width="{f1(z)}" height="{f1(z)}" fill="{col or R.choice(NOISE[:10])}" transform="rotate({R.randint(5,85)} {f1(x)} {f1(y)})"/>')
def bubble(x,y,r,px=False):
    KEEP.append((x,y,r)); s.circle(x,y,r,'#ffffff',opacity=.20); s.circle(x,y,r,'none',stroke='#ffffff',sw=f1(max(2.5,r*.09)),opacity=.85)
    if px: bit(x,y,r*.62,R.choice(NOISE[:7]))
    s.path(f'M{f1(x-r*.66)} {f1(y-r*.12)}A{f1(r*.68)} {f1(r*.68)} 0 0 1 {f1(x-r*.14)} {f1(y-r*.66)}',stroke='#ffffff',sw=f1(max(3,r*.15)))
def foam(puffs,bits=()):
    for x,y,r in puffs: s.circle(x+r*.06,y+r*.10,r,'#b7a9ea')
    for x,y,r in puffs: s.circle(x-r*.05,y-r*.08,r*.94,'#f6f2ff')
    for x,y,r in puffs:
        if r>19: s.path(f'M{f1(x-r*.62)} {f1(y-r*.30)}A{f1(r*.70)} {f1(r*.70)} 0 0 1 {f1(x-r*.10)} {f1(y-r*.74)}',stroke='#ffffff',sw=f1(r*.17))
    for b in bits: bit(*b)
def soap(x,y,w,h,col,text,size,rot=0):
    with s.at(x,y,1,rot):
        r=min(h*.34,46); s.rect(-w/2,-h/2+13,w,h,darken(col,.38),r=r); s.rect(-w/2,-h/2,w,h,col,r=r)
        s.path(f'M{w/2} {f1(-h*.1)}V{f1(h/2-r)}a{f1(r)} {f1(r)} 0 0 1 {f1(-r)} {f1(r)}H{f1(-w/2+r)}a{f1(r)} {f1(r)} 0 0 1 {f1(-r*.8)} {f1(-r*.5)}C{f1(-w*.1)} {f1(h*.5)} {f1(w*.42)} {f1(h*.42)} {w/2} {f1(-h*.1)}Z',darken(col,.14))
        s.path(f'M{-w/2+10} {f1(-h*.08)}V{f1(-h/2+r)}A{f1(r-10)} {f1(r-10)} 0 0 1 {f1(-w/2+r)} {-h/2+10}H{f1(-w*.16)}',stroke=lighten(col,.7),sw=8); s.label(0,0,text,size=size,color=INK,lh=1.0,weight=800)
def card(x,y,text,hx,hy,rot,size=46):
    """Paper tag on a string that is tied to the hem at (hx,hy)."""
    w=text_w(text,size,800)+74; h=size*1.62; d=f'M{f1(-w/2)} {f1(-h*.18)}L{f1(-w/2+h*.32)} {f1(-h/2)}H{f1(w/2-10)}a10 10 0 0 1 10 10V{f1(h/2-10)}a10 10 0 0 1 -10 10H{f1(-w/2+h*.32)}L{f1(-w/2)} {f1(h*.18)}Z'
    with s.at(x,y,1,rot):
        with s.at(5,8): s.path(d,NIGHT,opacity=.25)
        s.path(d,'#fff6dc'); s.circle(-w/2+24,0,8,'#8a4b2a'); s.label(13,1,text,size=size,color='#3d0f4d',weight=800)
    q=math.radians(rot); X,Y=x-(w/2-24)*math.cos(q),y-(w/2-24)*math.sin(q)
    s.path(f'M{f1(hx)} {f1(hy)}C{f1(hx-8)} {f1(hy+(Y-hy)*.5)} {f1(X-14)} {f1(Y-(Y-hy)*.5)} {f1(X)} {f1(Y)}',stroke='#a35a2a',sw=5); s.circle(hx,hy,7,'#a35a2a')
def corner(x1,y1,x2,y2,tx,ty,pale=0,dome=16,cell=17):
    """The corner of a fuzzy sheet, hanging over a rim or sticking out of a basket: from (x1,y1)-(x2,y2) to the tip (tx,ty)."""
    e=lambda x,y:((x-tx)/math.hypot(x-tx,y-ty),(y-ty)/math.hypot(x-tx,y-ty)); a,b=e(x1,y1),e(x2,y2); L1,L2=math.hypot(x1-tx,y1-ty)*1.35,math.hypot(x2-tx,y2-ty)*1.35; k=1 if ty>y1 else -1
    n,m=round(L1/cell),round(L2/cell); f=lambda px,py:(tx+a[0]*px/PW*L1+b[0]*py/PH*L2,ty+a[1]*px/PW*L1+b[1]*py/PH*L2)
    side=f'Q{f1((x2+tx)/2+9)} {f1((y2+ty)/2+6*k)} {tx} {ty}Q{f1((x1+tx)/2-9)} {f1((y1+ty)/2+6*k)} {x1} {y1}'; d=f'M{x1} {y1}Q{f1((x1+x2)/2)} {f1((y1+y2)/2-dome*2)} {x2} {y2}{side}Z'
    with s.at(5,8): s.path(d,NIGHT,opacity=.25)
    s.raw(f'<g clip-path="{s.clip(chr(60)+"path d="+chr(34)+d+chr(34)+"/>")}">'); mosaic(f,n,m,[mix(R.choice(NOISE),'#ffffff',pale*R.uniform(.7,1.2)) for _ in range(n*m)])
    s.path(f'M{f1((x1+x2)/2+6)} {f1((y1+y2)/2-dome*2)}L{x2+20} {y2-20*k}L{tx+30} {ty+10*k}L{tx} {ty}Z',NIGHT,opacity=.16); s.raw('</g>'); s.path(f'M{x2} {y2}{side}',stroke='#fffafd',sw=9)
def drop(x,y,z):
    s.path(f'M{x} {f1(y-z)}C{f1(x+z*.2)} {f1(y-z*.4)} {f1(x+z*.62)} {f1(y-z*.1)} {f1(x+z*.62)} {f1(y+z*.34)}A{f1(z*.62)} {f1(z*.62)} 0 0 1 {f1(x-z*.62)} {f1(y+z*.34)}C{f1(x-z*.62)} {f1(y-z*.1)} {f1(x-z*.2)} {f1(y-z*.4)} {x} {f1(y-z)}Z','#8be9ff'); s.path(f'M{f1(x-z*.3)} {f1(y+z*.2)}a{f1(z*.32)} {f1(z*.32)} 0 0 0 {f1(z*.26)} {f1(z*.38)}',stroke='#ffffff',sw=f1(z*.17))
def spark(x,y,z): s.path(f'M{x} {y-z}Q{f1(x+z*.12)} {f1(y-z*.12)} {x+z} {y}Q{f1(x+z*.12)} {f1(y+z*.12)} {x} {y+z}Q{f1(x-z*.12)} {f1(y+z*.12)} {x-z} {y}Q{f1(x-z*.12)} {f1(y-z*.12)} {x} {y-z}Z','#fff3b0')
def flower(x,y,z,col,mid='#ffd84a'):
    s.path(f'M{x} {y}q{f1(-z*.2)} {f1(z*.9)} 0 {f1(z*1.8)}',stroke='#1b7f5a',sw=5)
    for a in range(5): q=math.radians(a*72-90); s.circle(x+math.cos(q)*z*.52,y+math.sin(q)*z*.52,z*.42,col)
    s.circle(x,y,z*.32,mid)
def tuft(x,y,z):
    with s.at(x,y,z/20): s.path('M-14 0Q-12 -14 -20 -22Q-4 -16 -2 -4Q0 -20 2 -32Q6 -16 4 -4Q8 -16 20 -22Q12 -12 14 0Z','#1f8a66')
def rabbit(x,y,k,ear=0):
    """Seen from behind, looking up at the big picture."""
    A,B='#f1e6ff','#c7b3ec'
    with s.at(x,y,k):
        s.ellipse(4,2,52,9,NIGHT,opacity=.25)
        for q,r in ((-11,-9-ear),(13,12+ear)):
            with s.at(q,-96,1,r): s.path('M-9 0C-15 -30 -9 -62 0 -66C9 -62 15 -30 9 0Z',A if q<0 else B)
        s.path('M0 -78C-26 -78 -42 -46 -42 -24C-42 -6 -28 1 0 1C28 1 42 -6 42 -24C42 -46 26 -78 0 -78Z',A); s.path('M20.5 -70.5C34.2 -59.7 42 -39.4 42 -24C42 -6 28 1 0 1C-8 1 -14 0 -20 -1C12 -6 25 -34 8 -74Z',B)
        s.circle(0,-84,28,A); s.path('M8 -110.8A28 28 0 0 1 15 -60.4C23 -73 22 -96 8 -110.8Z',B); s.circle(1,-15,13,'#d9c9f3'); s.circle(-1,-17,12,'#ffffff')

# ================================================================ the washing line: the same sheet after each wash
for col,sw,dy in (('#fff1c9',8,0),('#d9a06a',3,3)): s.path('M'+'L'.join(f'{x} {f1(rope(x)+dy)}' for x in range(-40,1641,20)),stroke=col,sw=sw)
s.ellipse(1320,792,268,20,'#1f8a66',opacity=.32)
hem0=sheet(32,250,['#43106b' if q==NOISE[-1] else q for q in N0],pic=0,ph=.4)                # nothing but noise
sheet(318,284,N1,pic=.10,ph=2.0)                                                        # an orange something
sheet(642,328,N0,op=.40,ph=3.4)                                                         # a fox behind the fuzz
hem3=sheet(1036,505,ph=.9,n=2.6,pegs=(.02,.35,.67,.98),lean=.012,hero=True)                  # clean
card(166,540,'noise',*hem0(.10),-4); card(1440,766,'picture',*hem3(.60),-3)
for x,y,z in ((348,528,13),(424,518,16),(764,554,12),(852,556,16),(946,522,13)): drop(x,y,z)
for x,y,z in ((1122,44,20),(1292,52,13),(1452,38,18)): spark(x,y,z)

# ================================================================ a basket of fuzz waiting, bottom left
s.ellipse(120,996,180,18,NIGHT,opacity=.28)
corner(24,866,226,866,130,742,dome=0); corner(-70,866,110,866,18,766,dome=0); corner(118,866,240,862,202,782,dome=0)
bk='M-34 850H250L224 1012H-10Z'; s.path(bk,s.grad('#8b7bff','#4a35c9',angle=0))
for j in range(3):
    for i in range(7): s.rect(-22+i*38+(3-i)*j*1.8,888+j*42,17,30,'#33208f',r=8.5)
s.rect(-44,838,308,30,'#a99bff',r=15); s.rect(-44,854,308,14,'#6f5cf0',r=7); corner(12,846,138,846,84,938)

# ================================================================ Chip scrubs: the words are on the soap
cx,cy,z=600,694,256; rim=888; W,H=500,104; tilt=-6
s.ellipse(cx+8,992,262,18,NIGHT,opacity=.3)
with s.at(cx,cy,1,tilt): s.chip(0,0,z,pose='stand',mood='joy',hat='beret',shadow=False)
s.ellipse(cx,rim,W/2,38,'#e9a566'); s.ellipse(cx,rim+3,W/2-15,30,'#4c2a63'); s.ellipse(cx,rim+10,W/2-26,23,'#39b8e6')
foam([(cx-224,rim-8,22),(cx-196,rim-16,26),(cx+198,rim-16,28),(cx+226,rim-6,22),(cx+166,rim-14,20)])
with s.at(cx,cy,1,tilt):
    soap(0,124,340,122,'#3fd3f2','a fox in\nthe snow',54)
    for hand in s.hands(0,0,z,'stand'): s.glove(*hand,z*1.12)
# the tub, stave by stave
M=11; ang=[math.radians(-90+180*i/M) for i in range(M+1)]; sh=lambda a:max(0,.5+.5*math.sin(a-.35))**1.4
top=lambda a:(cx+W/2*math.sin(a),rim+38*math.cos(a)); bot=lambda a:(cx+W*.44*math.sin(a),rim+H-14+24*math.cos(a)); at=lambda a,t:tuple(p+(q-p)*t for p,q in zip(top(a),bot(a)))
for a,b in zip(ang,ang[1:]): s.poly([top(a),top(b),bot(b),bot(a)],mix('#e08a48','#8a3f3a',sh((a+b)/2)),stroke='#7a3632',sw=2.5)
for a,b in zip(ang,ang[1:]): s.poly([at(a,.52),at(b,.52),at(b,.76),at(a,.76)],mix('#ffd75e','#b8642a',sh((a+b)/2)))
corner(cx+30,rim+30,cx+158,rim+26,cx+108,rim+98,pale=.30,dome=22)
foam([(cx+a,rim+b,r) for a,b,r in ((-240,2,22),(-212,14,33),(-172,30,27),(-190,-4,18),(-136,40,30),(-100,48,20),(-72,50,26),(-38,54,17),(-12,52,22),(16,54,13),(178,28,24),(208,12,34),(238,0,21),(190,-6,16))],
     [(cx-204,rim+18,17),(cx-130,rim+46,15),(cx-66,rim+52,12),(cx+204,rim+12,17),(cx+182,rim+36,11)])
for sd,hx,hy,a0,a1 in ((-1,cx-168,cy+134,150,212),(1,cx+180,cy+98,-38,24)):             # scrubbing to and fro
    for r,o in ((44,.9),(64,.6)): p,q=math.radians(a0),math.radians(a1); s.path(f'M{f1(hx+r*math.cos(p))} {f1(hy+r*math.sin(p))}A{r} {r} 0 0 1 {f1(hx+r*math.cos(q))} {f1(hy+r*math.sin(q))}',stroke='#ffffff',sw=6,opacity=o)
for x,y,r in ((424,614,20),(384,708,34),(318,630,20),(318,812,24),(850,694,38),(900,604,26),(806,612,15),(972,676,16),(888,800,20)): bubble(x,y,r,r>17)
put=[]
for sd in (-1,1):                                                                       # the fuzz that has been washed out
    n=t=0
    while n<25 and t<6000:
        t+=1; a=math.radians(R.uniform(8,82)); d=R.uniform(110,330); x,y=cx+sd*(165+d*math.cos(a)*.62),rim-34-d*math.sin(a)*.95
        if 588<y<876 and all(math.hypot(x-X,y-Y)>27 for X,Y in put) and all(math.hypot(x-X,y-Y)>q+12 for X,Y,q in KEEP): put.append((x,y)); bit(x,y,R.uniform(10,22)*(1.2-d/520)); n+=1

# ================================================================ other wishes, two admirers, flowers
for x,y,q in ((306,962,20),(1236,846,18),(1574,846,18),(1522,974,20)): tuft(x,y,q)
s.ellipse(1082,992,194,13,NIGHT,opacity=.28); soap(1072,944,366,68,'#ffd84a','a cat on the moon',38); soap(1052,866,288,66,'#ff8fc9','a pirate ship',38,-2); foam([(1256,978,19),(1280,980,14),(1240,988,13)])
flower(1306,900,20,'#ffffff'); flower(1540,900,19,'#ffd84a','#ff6a2b'); flower(1564,948,16,'#ff8fc9','#fff3c4')
rabbit(1376,970,.86); rabbit(1462,974,.62,10)
s.save('/home/user/sky-book/art/primer-diffusion.svg')
