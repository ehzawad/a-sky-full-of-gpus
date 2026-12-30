import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import numpy as np
# A garden maze seen from above. Front pool: the C-shaped swimmer sweeps loose cells into a heap. The path leads on past four
# more pools, one per generation, with fewer and smaller round young, and stops at a tall hedge. Chip clips a bush: ball, ring, C.
s=Scene('northwestern-kriegman-2','berry-ice',title='Swimmers that build their young out of loose cells',
  desc='A violet garden maze seen from above. In the big front pool a pink C-shaped swimmer, fringed with tiny hairs, scoops loose golden cells into a heap. A path leads past four smaller pools with fewer and smaller round pink swimmers to a tall hedge marked Dead end. Chip, a yellow GPU character in a sun hat, clips bushes into a ball, a ring and a C.')
c=s.c; INK=c.ink; R=random.Random(7)
sin,cos,pi,rad=math.sin,math.cos,math.pi,math.radians
YEL,PINK,TEAL=c.b,c.a,c.d

# ================================================================== a camera that looks down on the garden: u across, v away, h up
TH=rad(38); ST,CT=sin(TH),cos(TH); D0,YC=2400,600
def P(u,v,h=0): k=D0/(D0+v*CT-h*ST); return (800+u*k,YC-(v*ST+h*CT)*k)
def G(x,y): Y=YC-y; v=Y*D0/(D0*ST-Y*CT); return ((x-800)*(D0+v*CT)/D0,v)
def K(y): return 1-(YC-y)*CT/ST/D0                                     # size of things whose feet are at canvas height y
def lift(h,k=.95):
    """the ground raised by h, as an SVG transform (k = how big things are at that distance)"""
    m=1+h*ST*k/D0; q=CT/ST/D0; return f'matrix({m:.4f} 0 0 {m-h*CT*m*q:.4f} {800*(1-m):.2f} {-(m-1)*YC-h*CT*m*(1-YC*q):.2f})'

# ================================================================== outlines from distance fields
def contour(f,lv):
    """closed outlines [(x,y),...] of f=lv"""
    nxt={}
    def pt(k):
        t,r,q=k; a=f[r,q]; b=f[r,q+1] if t=='h' else f[r+1,q]; u=(lv-a)/(b-a); return (q+u,r) if t=='h' else (q,r+u)
    I=f>lv
    for r,q in np.argwhere((I[:-1,:-1]!=I[1:,1:])|(I[:-1,1:]!=I[1:,:-1])|(I[:-1,:-1]!=I[:-1,1:])):
        r,q=int(r),int(q); A,B_,D,E=I[r,q],I[r,q+1],I[r+1,q+1],I[r+1,q]
        ed=[(e,a) for a,b,e in ((A,B_,('h',r,q)),(B_,D,('v',r,q+1)),(D,E,('h',r+1,q)),(E,A,('v',r,q))) if a!=b]
        for x in range(len(ed)):
            if ed[x][1]: nxt[ed[x][0]]=ed[x-1][0]
    out=[]
    while nxt:
        k=next(iter(nxt)); loop=[]
        while k in nxt: loop.append(pt(k)); k=nxt.pop(k)
        out.append(loop)
    return out
def smooth(p):
    """closed Catmull-Rom curve"""
    n=len(p); d=f'M{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n):
        a,b,e,g=p[i-1],p[i],p[(i+1)%n],p[(i+2)%n]
        d+=f'C{f1(b[0]+(e[0]-a[0])/6)} {f1(b[1]+(e[1]-a[1])/6)} {f1(e[0]-(g[0]-b[0])/6)} {f1(e[1]-(g[1]-b[1])/6)} {f1(e[0])} {f1(e[1])}'
    return d+'Z'
def noise(sh,seed=5,passes=1):
    n=np.random.default_rng(seed).normal(size=sh); k=np.array([1,2,3,2,1.])/9
    for _ in range(passes):
        for ax in (0,1): n=np.apply_along_axis(lambda v:np.convolve(v,k,'same'),ax,n)
    return n/n.std()
GS=8; U0,U1,V0,V1=-1400,1400,-640,1280
UU,VV=np.meshgrid(np.arange(U0,U1+GS,GS),np.arange(V0,V1+GS,GS))
def dist(lines):
    """distance on the ground to a set of broken lines given in canvas points"""
    d=np.full(UU.shape,1e9)
    for ln in lines:
        q=[G(*p) for p in ln]
        for (a,b),(e,f) in zip(q,q[1:]):
            L=(e-a)**2+(f-b)**2; t=np.clip(((UU-a)*(e-a)+(VV-b)*(f-b))/L,0,1); d=np.minimum(d,np.hypot(UU-a-t*(e-a),VV-b-t*(f-b)))
    return d
def outline(f,step=2,h=0):
    f=f.copy(); f[0]=f[-1]=-1; f[:,0]=f[:,-1]=-1
    return ''.join(smooth([P(U0+x*GS,V0+y*GS,h) for x,y in lp[::step]]) for lp in contour(f,0) if len(lp)>13)
def bend(p,n=10):
    """a soft curve through a few points"""
    out=[]
    for i in range(len(p)-1):
        a,b,e,g=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
        for k in range(n): t=k/n; out.append(tuple(.5*(2*b[z]+(e[z]-a[z])*t+(2*a[z]-5*b[z]+4*e[z]-g[z])*t*t+(3*b[z]-a[z]-3*e[z]+g[z])*t**3) for z in (0,1)))
    return out+[p[-1]]
def ring(x,y,r,h=0):
    """path of a circle lying on the ground; x,y = centre on the canvas, r = radius in ground units"""
    u,v=G(x,y); return smooth([P(u+r*cos(2*pi*k/28),v+r*sin(2*pi*k/28),h) for k in range(28)])

# ================================================================== living tissue: a mosaic of small cells, lit from the top left
def hcut(poly,nx,ny,k):
    out=[]
    for (x0,y0),(x1,y1) in zip(poly,poly[1:]+poly[:1]):
        a,b=nx*x0+ny*y0-k,nx*x1+ny*y1-k
        if a<=0: out.append((x0,y0))
        if a*b<0: t=a/(a-b); out.append((x0+(x1-x0)*t,y0+(y1-y0)*t))
    return out
def tissue(hit,box,r,seed,base,cols,hi,lo,clip):
    """hit(x,y) -> None outside, else (nx,ny): how far the surface leans to the right and down, -1..1"""
    RR=random.Random(seed); pts=[]; x0,y0,x1,y1=box
    for _ in range(int((x1-x0)*(y1-y0)/(r*r)*9)):
        x,y=RR.uniform(x0-r,x1+r),RR.uniform(y0-r,y1+r); n=hit(x,y)
        if n and all((x-a)**2+(y-b)**2>(r*1.55)**2 for a,b,_ in pts): pts.append((x,y,n))
    sw=r*.32; o=f'<g clip-path="{clip}" stroke-linejoin="round" stroke-width="{f1(sw)}">'
    for i,(x,y,(nx,ny)) in enumerate(pts):
        q=[(x+1.7*r*cos(pi*k/4+.4),y+1.7*r*sin(pi*k/4+.4)) for k in range(8)]
        for j,(u,v,_) in enumerate(pts):
            if j!=i and abs(u-x)<3.4*r and abs(v-y)<3.4*r and q: q=hcut(q,u-x,v-y,((u*u+v*v)-(x*x+y*y))/2-(sw+r*.09)/2*math.hypot(u-x,v-y))
        if len(q)<3: continue
        g=-(nx*.55+ny*.8); col=RR.choice(cols); col=mix(col,hi,min(.75,g*.8)) if g>0 else mix(col,lo,min(.78,-g*.85))
        o+='<path d="M'+'L'.join(f'{f1(u)} {f1(v)}' for u,v in q)+f'Z" fill="{col}" stroke="{col}"/>'
    return o+'</g>'
FLESH=dict(base='#a81c56',cols=['#ff5c8a','#ff6e97','#f94d7f','#ff7a9c','#f7588a'],hi='#ffe0d2',lo='#8a1550')

# ================================================================== the garden
s.rect(-2,-2,1604,110,s.grad('#ffc2e6','#ffe3ef'))
RT_=random.Random(4)
for k in range(34):                                                    # trees beyond the garden
    x=-20+k*37+RT_.uniform(-8,8); r=RT_.uniform(26,46); q=RT_.choice(['#b48cf7','#c79bff','#ff9fd2','#a27af0','#ffb3da']); s.circle(x,64,r,q); s.circle(x-r*.25,64-r*.3,r*.42,lighten(q,.28))
s.rect(-2,98,1604,906,s.grad('#9a74f2','#845cf0','#6f47de'))
v=G(800,98)[1]; k=0
while v>-560:                                                          # mown stripes
    v2=v-88
    if k%2: ya,yb=P(0,v)[1],P(0,v2)[1]; s.rect(-2,ya,1604,yb-ya,'#ffffff',opacity=.055)
    v=v2; k+=1
POOLS=[(470,722,420),(1290,772,190),(1402,432,165),(1040,318,145),(1330,192,125)]
ROUTE=bend([(800,740),(1010,752),(1290,772),(1395,610),(1402,432),(1215,372),(1040,318),(1085,222),(1330,192),(1490,178),(1540,112)])
PG=random.Random(8); f=43-dist([ROUTE]); s.raw(f'<path d="{outline(f+5)}" fill="#c18be6"/><path d="{outline(f)}" fill="#ffd9f3"/>')
IN=np.argwhere(f>7); d1=d2=''
for k in range(230):
    r_,q_=IN[PG.randrange(len(IN))]; x,y=P(U0+q_*GS+PG.uniform(-4,4),V0+r_*GS+PG.uniform(-4,4)); w=PG.uniform(3,8)*K(y)
    if k%2: d1+=f'M{f1(x)} {f1(y)}h{f1(w)}'
    else: d2+=f'M{f1(x)} {f1(y)}h{f1(w)}'
s.path(d1,stroke='#f4b3dc',sw=5); s.path(d2,stroke='#ffffff',sw=5)

HEDGES=[[(850,112),(850,442)],[(850,442),(1195,442)],[(1012,442),(1012,668)],[(1012,850),(1012,1060)],[(1012,590),(1330,590)],[(1470,590),(1700,590)],[(1262,300),(1700,300)],[(1012,1030),(1700,1030)],[(-80,104),(1180,104)]]
fh=26-dist(HEDGES)+noise(UU.shape)*3.2; s.defs.append(f'<path id="nk2h" d="{outline(fh)}"/>')
TALL=[[(1190,104),(1700,104)]]; ft=30-dist(TALL)+noise(UU.shape,6)*3.2; s.defs.append(f'<path id="nk2t" d="{outline(ft)}"/>')
s.raw(f'<use href="#nk2h" fill="#3a1d9c" opacity=".38" transform="translate(30 14)"/><use href="#nk2t" fill="#3a1d9c" opacity=".38" transform="translate(46 20)"/>')

# pools
def pool(x,y,r):
    s.path(ring(x,y,r+34),'#5b34c9',opacity=.4); s.path(ring(x,y,r+27),'#b49cf0'); s.path(ring(x,y,r+27,13),'#f4edff'); u,v=G(x,y); d=''
    n=int(2*pi*(r+14)/46)
    for k in range(n): a=2*pi*k/n; p,q=P(u+(r+4)*cos(a),v+(r+4)*sin(a),13),P(u+(r+27)*cos(a),v+(r+27)*sin(a),13); d+=f'M{f1(p[0])} {f1(p[1])}L{f1(q[0])} {f1(q[1])}'
    s.path(d,stroke='#c9b6f5',sw=round(3.4*K(y),1),cap='butt'); s.path(ring(x,y,r+2,13),'#6f55cf'); s.path(ring(x,y,r,0),s.grad('#2a1f97','#3a2cc0','#4a3ad6'))
    for a0,a1,w,o in ((-62,8,7,.85),(16,28,7,.85),(172,214,5,.45)):      # light on the water
        q=[P(u+(r-15)*cos(rad(a0+(a1-a0)*k/14)),v+(r-15)*sin(rad(a0+(a1-a0)*k/14))) for k in range(15)]; s.path('M'+'L'.join(f'{f1(m)} {f1(n_)}' for m,n_ in q),stroke='#7d70ff',sw=round(w*K(y),1),opacity=o)
for p in POOLS: pool(*p)
def dots(x,y,r,sp,free,seed=1,size=6.4):
    """loose cells spread evenly over a pool; free(u,v) = True where none may lie"""
    u0,v0=G(x,y); RR=random.Random(seed); L=[]; j=0; v=v0+r
    while v>v0-r:
        u=u0-r+(sp/2 if j%2 else 0)
        while u<u0+r:
            a,b=u+RR.uniform(-.27,.27)*sp,v+RR.uniform(-.27,.27)*sp
            if math.hypot(a-u0,b-v0)<r-13 and not free(a,b): L.append(P(a,b,5))
            u+=sp
        v-=sp*.866; j+=1
    for g in range(3):
        z=size*K(y)*(.86,1,1.14)[g]; Q=L[g::3]; dd=lambda dx,dy: ''.join(f'M{f1(m+dx)} {f1(n+dy)}h.1' for m,n in Q)
        s.path(dd(z*.2,z*.4),stroke='#17105a',sw=round(z*2.1,1)); s.path(dd(0,0),stroke='#ffc52f',sw=round(z*2,1)); s.path(dd(-z*.28,-z*.32),stroke='#fff2bb',sw=round(z*.7,1))
    return len(L)
def hairs(loop,L,step,col,sw,lean=.5):
    d=''; acc=0
    for i in range(len(loop)):
        (x0,y0),(x1,y1),(xa,ya)=loop[i],loop[(i+3)%len(loop)],loop[i-3]; acc+=math.hypot(loop[i][0]-loop[i-1][0],loop[i][1]-loop[i-1][1])
        if acc<step: continue
        acc=0; tx,ty=x1-xa,y1-ya; q=math.hypot(tx,ty) or 1; tx/=q; ty/=q; nx,ny=ty,-tx; d+=f'M{f1(x0)} {f1(y0)}q{f1(nx*L*.6)} {f1(ny*L*.6)} {f1(nx*L+tx*L*lean)} {f1(ny*L+ty*L*lean)}'
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>'

# ================================================================== the big C
CXY=(500,752); RC,RT,RV=150,60,36; PHI=rad(-10); GAP=rad(54)
uc,vc=G(*CXY); ARC=[PHI+GAP+(2*pi-2*GAP)*k/60 for k in range(61)]
CEN=[P(uc+RC*cos(a),vc+RC*sin(a),RV) for a in ARC]; AX=[(RT*K(y+RV*CT),math.hypot(RT*ST,RV*CT)*K(y+RV*CT)) for x,y in CEN]
bx0,by0=CXY[0]-310,CXY[1]-232
gx,gy=np.meshgrid(np.arange(bx0,bx0+640,3.),np.arange(by0,by0+460,3.)); FC=1-np.min([((gx-x)/a)**2+((gy-y)/b)**2 for (x,y),(a,b) in zip(CEN,AX)],axis=0)
CO=[(bx0+3*x,by0+3*y) for x,y in max(contour(FC,0),key=len)]; cpath=smooth(CO[::4])
def chit(x,y):
    i=min(range(61),key=lambda i:((x-CEN[i][0])/AX[i][0])**2+((y-CEN[i][1])/AX[i][1])**2); a,b=(x-CEN[i][0])/AX[i][0],(y-CEN[i][1])/AX[i][1]; return (a,b) if a*a+b*b<1.12 else None
HU,HV=uc+RC*.98,vc-34                                                 # where the heap stands
def free0(u,v):
    along=(u-uc)*cos(PHI)+(v-vc)*sin(PHI); side=-(u-uc)*sin(PHI)+(v-vc)*cos(PHI)
    if along<0 and abs(side)<RC+RT+6+14*sin(along/38): return True    # the lane it has swept
    if min(math.hypot(u-uc-RC*cos(a),v-vc-RC*sin(a)) for a in ARC)<RT+16: return True
    return math.hypot(u-uc,v-vc)<RC or math.hypot(u-HU,v-HV)<104
s.raw(f'<g clip-path="{s.clip(chr(60)+"path d="+chr(34)+ring(POOLS[0][0],POOLS[0][1],POOLS[0][2]-22)+chr(34)+"/>")}">')
for k,(q,w,o) in enumerate(((-150,300,.5),(-60,240,.35),(40,270,.5),(130,220,.35))):    # streaks in the swept lane
    x0,y0=P(uc-RC-90-w,vc+q+18); x1,y1=P(uc-RC-60,vc+q); s.path(f'M{f1(x0)} {f1(y0)}Q{f1((x0+x1)/2)} {f1((y0+y1)/2-12)} {f1(x1)} {f1(y1)}',stroke='#6d5cf0',sw=7,opacity=o)
s.raw('</g>')
n0=dots(*POOLS[0],25,free0)
s.defs.append(f'<clipPath id="nk2cp"><path d="{cpath}"/></clipPath>')
s.path(smooth([(x+14,y+16) for x,y in CO[::6]]),'#17105a',opacity=.55)
s.raw('<g id="nk2C">'+hairs(CO,15,6.4,'#ffbdd6',2.6)); s.path(cpath,FLESH['base'],stroke='#8f1650',sw=4); s.raw(tissue(chit,(bx0,by0,bx0+640,by0+460),8.6,3,clip='url(#nk2cp)',**FLESH)+'</g>')
def heap(x,y,a,b,n,r,seed=2):
    """a rounded pile of loose cells; x,y = middle of its foot, a = half width, b = height"""
    RR=random.Random(seed); L=[]
    s.ellipse(x+a*.10,y+4,a*1.08,a*.44,'#17105a',opacity=.5)
    for _ in range(9000):
        if len(L)>=n: break
        q=RR.uniform(0,2*pi); w=math.sqrt(RR.random()); X=w*cos(q); D=w*sin(q)*.9; h=math.sqrt(max(0,1-w*w)); px,py=x+a*X,y-b*h*.86+a*.42*D
        if all((px-m)**2+(py-o)**2>(r*1.12)**2 for m,o,*_ in L): L.append((px,py,D,X,h))
    for px,py,D,X,h in sorted(L,key=lambda q:q[1]):
        g=-X*.55+h*.55-D*.35; col=mix('#ffc42e','#fff0a8',min(.8,g*.8)) if g>0 else mix('#ffc42e','#b8571a',min(.7,-g*.9))
        s.circle(px+1,py+2,r*1.02,mix(col,'#8a3a12',.55)); s.circle(px,py,r*.94,col); s.circle(px-r*.3,py-r*.34,r*.26,'#fff8d8')
hx,hy=P(HU,HV); heap(hx,hy+6,92,104,112,9.6)
s.defs.append(f'<clipPath id="nk2n"><rect x="{bx0}" y="{CXY[1]-14}" width="700" height="300"/></clipPath>'); s.raw('<g clip-path="url(#nk2n)"><use href="#nk2C"/></g>')   # the near arm, again, over the heap

# ================================================================== the round young
def ballsym(i,seed,cols=None):
    lp=[(50*cos(2*pi*k/90),50*sin(2*pi*k/90)) for k in range(90)]; s.defs.append(f'<clipPath id="{i}c"><circle r="50"/></clipPath>')
    F_=dict(FLESH); F_['cols']=cols or FLESH['cols']
    s.defs.append(f'<g id="{i}">'+hairs(lp,11,6.2,'#ffbdd6',2.7)+f'<circle r="50" fill="{FLESH["base"]}" stroke="#8f1650" stroke-width="4"/>'+tissue(lambda x,y:(x/50,y/50) if x*x+y*y<2800 else None,(-50,-50,50,50),9.4,seed,clip=f'url(#{i}c)',**F_)+'</g>')
ballsym('nk2a',4); ballsym('nk2b',9); ballsym('nk2m',12,['#ff6e97','#ffc42e','#ffd257','#ff9a5c','#ffb02e'])
def ball(x,y,dm,sym='nk2a',rot=0): s.ellipse(x+dm*.10,y+dm*.40,dm*.52,dm*.22,'#17105a',opacity=.55); s.raw(f'<use href="#{sym}" transform="translate({x} {y}) rotate({rot}) scale({dm/100:.3f})"/>')
BALLS={1:[(1170,742,80),(1262,696,70),(1366,712,82),(1452,786,66),(1352,826,86),(1236,832,74)],2:[(1306,428,52),(1370,391,46),(1452,395,50),(1496,446,46),(1404,461,52)],3:[(981,317,34),(1037,290,30),(1099,312,33),(1047,345,30)],4:[(1306,190,17),(1352,196,16)]}
for g,B in BALLS.items():
    x,y,r=POOLS[g]; U=[(G(a,b+dm*.3),dm/K(b)) for a,b,dm in B]
    dots(x,y,r,25,lambda u,v:any(math.hypot(u-p[0],v-p[1])<dm*.5+17 for p,dm in U),seed=g,size=6.2)
    for i,(a,b,dm) in enumerate(B): ball(a,b,dm,'nk2a' if i%2 else 'nk2b')
ball(112,722,92,'nk2b'); ball(206,842,84,'nk2m'); s.arrow(163,803,144,776,color='#ffffff',sw=8,head=19)

GR=random.Random(33); TUF=[]; dt=''
fr=43-dist([ROUTE])
while len(TUF)<46:
    r_,q_=GR.randrange(len(fh)),GR.randrange(fh.shape[1]); u,v=U0+q_*GS,V0+r_*GS; x,y=P(u,v)
    if not(16<x<1584 and 128<y<985) or fh[r_,q_]>-34 or fr[r_,q_]>-24 or (x<850 and y<436) or (x<400 and y<530) or any(a<x<b and m<y<n for a,b,m,n in ((1180,1290,170,300),(20,370,440,560),(870,975,300,400),(1210,1320,440,545),(680,935,895,1000),(1150,1430,895,1000))): continue
    if any(math.hypot(u-G(a,b)[0],v-G(a,b)[1])<rr+52 for a,b,rr in POOLS) or any(math.hypot(x-a,y-b)<34 for a,b in TUF): continue
    if any(fh[min(len(fh)-1,max(0,round((G(x,y-10+h_*CT*K(y))[1]-V0)/GS))),min(fh.shape[1]-1,max(0,round((G(x,y-10+h_*CT*K(y))[0]-U0)/GS)))]>-6 for h_ in (15,30,45,60,75)): continue      # hidden behind a hedge
    TUF.append((x,y)); z=K(y)*1.15; dt+=f'M{f1(x-8*z)} {f1(y-11*z)}Q{f1(x-5*z)} {f1(y-3*z)} {f1(x-2*z)} {f1(y)}M{f1(x)} {f1(y-15*z)}V{f1(y)}M{f1(x+8*z)} {f1(y-11*z)}Q{f1(x+5*z)} {f1(y-3*z)} {f1(x+2*z)} {f1(y)}'
s.path(dt,stroke='#b99dff',sw=4)
for k,(x,y) in enumerate(TUF[::3]): s.circle(x,y-17*K(y),6.4*K(y),('#ffffff','#ffb3da')[k%2])

# ================================================================== hedges stand on top
LEAF=dict(top=['#4fe0c5','#1fae9b','#7df0d8','#18a08f'],side=['#159a90','#0a666c','#27b3a1','#0d7a7b'])
def dabs(L,cols,sw):
    """leaves: short round strokes, one path per colour. L = (x,y,colour index,size)"""
    for i,q in enumerate(cols):
        d=''.join(f'M{f1(x)} {f1(y)}l{f1(z*cos(g))} {f1(z*sin(g))}' for x,y,m,z,g in L if m==i)
        if d: s.path(d,stroke=q,sw=sw)
def hedge(f,i,H,n1,n2,seed,kr=.95):
    N=max(10,int(H/6)); RR=random.Random(seed)
    for k in range(N): s.raw(f'<use href="#{i}" fill="{mix("#06505c","#0f8f86",k/(N-1))}" transform="{lift(H*k/N,kr)}"/>')
    gv,gu=np.gradient(f); ED=np.argwhere((f>-1)&(f<6)&(gv>.45*GS)); L=[]
    ED=[(r,q) for r,q in ED if -30<P(U0+q*GS,V0+r*GS)[0]<1630 and P(U0+q*GS,V0+r*GS)[1]<1080]
    for _ in range(n2):
        r,q=ED[RR.randrange(len(ED))]; x,y=P(U0+q*GS+RR.uniform(-4,4),V0+r*GS,RR.uniform(7,H-9)); k=K(y); L.append((x,y,RR.choices(range(4),(4,4,1.4,3))[0],RR.uniform(5,10)*k,RR.uniform(.2,2.9)))
    dabs(L,LEAF['side'],5.4)
    s.raw(f'<use href="#{i}" fill="#25c4a9" transform="{lift(H,kr)}"/>'); L=[]
    TP=[(r,q) for r,q in np.argwhere(f>7) if -30<P(U0+q*GS,V0+r*GS,H)[0]<1630 and P(U0+q*GS,V0+r*GS,H)[1]<1030]
    for _ in range(n1):
        r,q=TP[RR.randrange(len(TP))]; x,y=P(U0+q*GS+RR.uniform(-4,4),V0+r*GS+RR.uniform(-4,4),H); L.append((x,y,RR.choices(range(4),(4,3.4,2,2))[0],RR.uniform(4,9)*K(y),RR.uniform(0,3.14)))
    dabs(L,LEAF['top'],5.2); return TP
s.defs.append('<g id="nk2f">'+''.join(f'<circle cx="{f1(7*cos(rad(k*72-90)))}" cy="{f1(7*sin(rad(k*72-90)))}" r="5.4"/>' for k in range(5))+'<circle r="4.4" fill="#ffc93c"/></g>')
H=74; TP=hedge(fh,'nk2h',H,760,620,3)
FR=random.Random(21); FL=[]
while len(FL)<30:
    r,q=TP[FR.randrange(len(TP))]; x,y=P(U0+q*GS,V0+r*GS,H)
    if 14<y<990 and all(math.hypot(x-a,y-b)>60 for a,b in FL) and not any(a<x<b and m<y<n for a,b,m,n in ((95,405,40,130),(1140,1440,900,1000),(1360,1600,0,110))): FL.append((x,y))
for k,(x,y) in enumerate(FL): s.raw(f'<use href="#nk2f" fill="{("#ffffff","#ff8fb8","#ffd9f3")[k%3]}" transform="translate({f1(x)} {f1(y)}) scale({K(y)*1.05:.2f})"/>')
hedge(ft,'nk2t',146,150,330,5,.74)

# ================================================================== three bushes: ball, ring, C
def bush(cx,cy,r,rin=0,gap=0,seed=1,foot=402,trunk=True):
    """a clipped bush seen from the front, on a stem in a pot"""
    g=3.; xs=np.arange(cx-r-24,cx+r+24,g); ys=np.arange(cy-r-24,cy+r+24,g); X,Y=np.meshgrid(xs,ys); D=np.hypot(X-cx,Y-cy); mid=(r+rin)/2 if rin else 0; th=(r-rin)/2 if rin else r
    if gap:
        A=np.arctan2(Y-cy,X-cx); e=np.clip(np.abs(A),gap,pi)*np.sign(np.where(A==0,1,A)); F=th-np.hypot(X-cx-mid*np.cos(e),Y-cy-mid*np.sin(e))
    else: F=th-np.abs(D-mid) if rin else r-D
    F=F+noise(F.shape,seed)*2.6; d=''.join(smooth([(xs[0]+g*x,ys[0]+g*y) for x,y in lp[::3]]) for lp in contour(F,0) if len(lp)>13)
    s.ellipse(cx+26,foot+4,62,14,'#3a1d9c',opacity=.38); s.rect(cx-8,cy+r-10,16,foot-34-cy-r+14,'#a8623c'); s.rect(cx+1,cy+r-10,7,foot-34-cy-r+14,'#7f452c')
    s.poly([(cx-38,foot-46),(cx+38,foot-46),(cx+28,foot+4),(cx-28,foot+4)],'#ffb347'); s.poly([(cx+10,foot-46),(cx+38,foot-46),(cx+28,foot+4),(cx+6,foot+4)],'#e08a2b'); s.rect(cx-44,foot-58,88,17,'#ffc870',r=6); s.rect(cx+10,foot-58,34,17,'#eb9c3b',r=6)
    s.path(d,'#0f8f86',stroke='#0a6d70',sw=5); RR=random.Random(seed); L=[]
    s.raw(f'<g clip-path="{s.clip(f"<path d={chr(34)}{d}{chr(34)}/>")}">'); s.raw(f'<path d="{d}" fill="#1fb39f" transform="translate(-5 -7)"/>')
    for _ in range(int(3.0*th*(r+rin)*pi/60)):
        i,j=RR.randrange(len(ys)),RR.randrange(len(xs))
        if F[i,j]<2: continue
        x,y=xs[j],ys[i]
        if rin:
            a=math.atan2(y-cy,x-cx); a=max(gap,abs(a))*(1 if a>=0 else -1) if gap else a; nx,ny=(x-cx-mid*cos(a))/th,(y-cy-mid*sin(a))/th
        else: nx,ny=(x-cx)/r,(y-cy)/r
        l=-(nx*.55+ny*.8)+RR.uniform(-.35,.35); L.append((x,y,0 if l>.55 else 1 if l>.12 else 2 if l>-.35 else 3,RR.uniform(4,9),RR.uniform(0,3.14)))
    dabs(L,['#8df5de','#4fdcc2','#17a496','#0b7378'],5.4); s.raw('</g>')
bush(88,232,66,seed=2); bush(240,226,76,32,seed=3); bush(420,212,96,42,gap=rad(36),seed=5)
for x in (164,326): s.path(f'M{x-9} 366l16 14l-16 14',stroke='#ffffff',sw=9)

# ================================================================== Chip the gardener
CX,CY,CS=716,264,164
s.ellipse(CX+6,404,88,14,'#3a1d9c',opacity=.38)
g1,g2=(590,226),(594,300); pv=(533,250)
def blade(a,L,col):
    with s.at(pv[0],pv[1],1,a): s.path(f'M4 -9L{-L} -3Q{-L-10} 4 {-L+4} 6L6 9Z',col); s.path(f'M0 2L{-L+6} 4L6 9Z',darken(col,.2))
for (gx_,gy_),a,col in ((g1,-13,'#e9f0ff'),(g2,15,'#cfdcfb')):
    s.path(f'M{pv[0]} {pv[1]}Q{(pv[0]+gx_)/2-4} {gy_+(6 if gy_<pv[1] else -6)} {gx_} {gy_}',stroke='#8d7fd6',sw=11); s.line(gx_-20,gy_+(5 if gy_<pv[1] else -4),gx_+22,gy_-(3 if gy_<pv[1] else -4),PINK,19)
blade(12,112,'#dfe8ff'); blade(-12,112,'#ffffff'); s.circle(*pv,9,'#5b4bb0'); s.circle(pv[0]-2,pv[1]-2,3.4,'#ffffff')
s.arm(CX-CS*.40,CY+CS*.02,CX-CS*.62,CY-CS*.20,*g1,CS,YEL); s.arm(CX-CS*.40,CY+CS*.14,CX-CS*.62,CY+CS*.34,*g2,CS,YEL)
s.chip(CX,CY,CS,pose='stand',mood='happy',color=YEL,shoes=PINK,look=(-5,1),arms=False,shadow=False)
s.glove(*g1,CS); s.glove(*g2,CS)
with s.at(CX,CY,CS/200,-3):
    s.ellipse(0,-97,124,21,'#e2b24c'); s.ellipse(0,-101,124,19,'#ffeab3'); s.path('M-68 -104C-68 -172 -34 -184 0 -182C36 -184 68 -170 68 -104Q0 -86 -68 -104Z','#fff3cf'); s.path('M24 -180C54 -174 68 -156 68 -104Q50 -98 30 -96Q48 -140 24 -180Z','#ecc56a')
    s.path('M-69 -122Q0 -102 69 -122V-103Q0 -84 -69 -103Z',PINK); s.path('M40 -113Q56 -117 69 -122V-103Q54 -98 38 -95Z',darken(PINK,.25))
for x,y,a in ((505,300,20),(478,338,-40),(530,352,70),(500,392,10),(548,398,-30),(462,404,50),(585,412,20)): s.raw(f'<path d="M0 -9C7 -4 7 4 0 9C-7 4 -7 -4 0 -9Z" fill="{("#4fe0c5","#17a496")[x%2]}" transform="translate({x} {y}) rotate({a})"/>')

# ================================================================== words
def pointer(x,y,size,text,tx,ty,fill='#ffffff'):
    a=math.atan2(ty-y,tx-x); nx,ny=-sin(a)*13,cos(a)*13; w=text_w(text,size)+44; h=size*1.62
    s.rect(x-w/2+3,y-h/2+6,w,h,NIGHT,r=h/2,opacity=.25); s.poly([(x+nx,y+ny),(tx,ty),(x-nx,y-ny)],fill); s.tag(x,y,text,fill=fill,size=size,color=INK,shadow=0)
s.tag(250,88,'AI tries shapes',fill='#ffffff',size=34,color=INK)
pointer(192,486,36,'C-shaped parent',326,620)
pointer(806,944,36,'Loose cells',806,868)
s.tag(1290,958,'Generation 1',fill='#ffffff',size=36,color=INK)
for x,y,r,n in ((1266,492,30,'2'),(921,352,27,'3'),(1232,220,25,'4')): s.circle(x+3,y+6,r,NIGHT,opacity=.25); s.circle(x,y,r,'#ffffff'); s.label(x,y+1,n,size=r*1.42,color=INK,weight=800)
(sx,sy)=(1452,66); s.rect(sx-104+4,sy-31+7,208,62,NIGHT,r=12,opacity=.3); s.rect(sx-104,sy-31,208,62,YEL,r=12); s.rect(sx-97,sy-24,194,48,'none',r=8,stroke=INK,sw=4); s.label(sx,sy+1,'Dead end',size=36,color=INK,weight=800)
s.save('/home/user/sky-book/art/northwestern-kriegman-2.svg')
