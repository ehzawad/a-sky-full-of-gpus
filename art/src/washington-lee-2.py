import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A stained glass flower. Petal = one fact. Pane = one person; every petal has the same 48 people. Red pushed that person's risk up, blue pushed it down, pale did little.
# Age: strong both ways. Blood pressure: mostly pale blue, one red patch. Blood protein: nearly all pale, but four panes blaze (Chip fits the fourth). An average would hide them.
s=Scene('washington-lee-2','royal',title='A flower of glass: every petal a fact, every pane a person',
 desc='Close up in a sunny stained glass workshop. A huge round window in the shape of a flower glows in red, blue and pale glass. Every pane has a small person in it. The Age petal is full of deep red and deep blue panes. The Blood pressure petal is mostly pale blue with one red patch. The Blood protein petal is almost all pale, with three blazing red panes. Chip stands on a ladder and fits a fourth. Two trays of spare glass on the bench are marked Risk up, in reds, and Risk down, in blues.')
c=s.c; INK=c.ink; R=random.Random(4); cos,sin,pi,rad,hyp=math.cos,math.sin,math.pi,math.radians,math.hypot
LEAD='#1b0a4e'
# ------------------------------------------------------------------ helpers
def smooth(P,closed=False,k=1/6):
    n=len(P); g=(lambda i:P[i%n]) if closed else (lambda i:P[max(0,min(n-1,i))]); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        a,b,e,h=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(e[0]-a[0])*k)} {f1(b[1]+(e[1]-a[1])*k)} {f1(e[0]-(h[0]-b[0])*k)} {f1(e[1]-(h[1]-b[1])*k)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if closed else '')
def pd(P): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in P)+'Z'
def rgl(*st):
    """radial glow: (offset, colour, opacity) stops"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}">'+''.join(f'<stop offset="{a}" stop-color="{q}" stop-opacity="{o}"/>' for a,q,o in st)+'</radialGradient>'); return f'url(#{i})'
def lgl(x1,y1,x2,y2,*st):
    i=s._id('l'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'+''.join(f'<stop offset="{a}" stop-color="{q}" stop-opacity="{o}"/>' for a,q,o in st)+'</linearGradient>'); return f'url(#{i})'
def star4(x,y,z,col='#ffffff',op=None):
    e=z*.24; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)

# ------------------------------------------------------------------ the window stands a little turned: its right side is nearer to us
WX,WY,TH,DD=520,472,rad(24),2500
def P(x,y): z=x*sin(TH); k=DD/(DD-z); return WX+x*cos(TH)*k, WY+y*k
def K(x): return DD/(DD-x*sin(TH))
def ring(r,n=48): return smooth([P(r*cos(2*pi*i/n),r*sin(2*pi*i/n)) for i in range(n)],True)

# ================================================================== the workshop in golden light
s.rect(-2,-2,1604,1004,s.grad('#ffc93c','#ffb93f','#ff974f','#ee6a7c',angle=18))
s.circle(WX-60,WY-60,700,rgl((0,'#fff6c4',1),(.72,'#ffee9e',.72),(1,'#ffd45e',0)))
s.rays(WX,WY,'#fff8d0',n=26,r=1500,opacity=.32)

# ---- floor, roof beam and a rack of colored glass, all in warm light
s.rect(600,880,1004,124,s.grad('#d0588a','#a03278')); s.rect(600,880,1004,9,'#ffb27a')
for xb in range(768,1700,92): s.line(xb,889,xb-(1220-xb)*.32,1004,'#8f2a70',4,opacity=.5)
def sheet(x,y,w,h,col,lean=0):
    """a big see-through sheet of colored glass, standing on its edge and leaning"""
    P4=[(x,y),(x+w,y),(x+w+lean,y-h*.94),(x+lean,y-h)]; s.poly(P4,col,opacity=.80); s.path(f'M{f1(x+lean)} {f1(y-h)}L{f1(x+w+lean)} {f1(y-h*.94)}L{f1(x+w)} {y}',stroke=lighten(col,.62),sw=5); s.path(f'M{f1(x+lean)} {f1(y-h)}L{x} {y}',stroke=darken(col,.25),sw=4)
    g=lambda u,v:(x+w*u+lean*v,y-h*v*(1-.06*u)); f=lambda *Q:s.poly([g(*q) for q in Q],'#ffffff',opacity=.38); f((.12,.62),(.52,.97),(.72,.97),(.12,.44)); f((.12,.34),(.84,.96),(.92,.96),(.12,.26))
RK='#5b2aa8'
s.rect(1404,250,210,662,'#3b1680'); s.rect(1404,250,210,662,s.grad('#4a1f94','#331272'))
for yb,L in ((506,((1424,150,214,'#ffc22e',16),(1476,140,176,'#ff7ab8',30),(1548,120,208,'#2fd6b5',14))),(764,((1420,136,190,'#2fd6b5',26),(1490,150,214,'#9a78ff',10),(1564,120,170,'#ff9d4a',24)))):
    for x,w,h,col,ln in L: sheet(x,yb,w,h,col,ln)
    s.rect(1396,yb,220,24,'#7a45d0'); s.rect(1396,yb,220,8,'#a87cf5')
for k,(x,y,r,col) in enumerate(((1452,866,34,'#c9bfe8'),(1520,866,34,'#b3a6dc'),(1588,866,34,'#c9bfe8'),(1486,812,34,'#b3a6dc'),(1554,812,34,'#c9bfe8'))):      # coils of lead strip
    s.circle(x,y,r,darken(col,.3)); s.circle(x-1,y-2,r-3,col); s.circle(x-1,y-2,r*.56,darken(col,.3)); s.circle(x-1,y-2,r*.4,'#3b1680'); s.path(f'M{f1(x-r*.74)} {f1(y-2)}a{f1(r*.74)} {f1(r*.74)} 0 0 1 {f1(r*.5)} {f1(-r*.68)}',stroke='#ffffff',sw=4,opacity=.7)
s.rect(1396,900,220,26,'#7a45d0'); s.rect(1396,900,220,8,'#a87cf5')
s.rect(1390,236,26,690,RK); s.rect(1390,236,9,690,'#8a5ae0'); s.rect(1390,232,224,26,'#7a45d0'); s.rect(1390,232,224,8,'#a87cf5')

# ------------------------------------------------------------------ glass geometry: cells of a relaxed Voronoi pattern
def cut(poly,nx,ny,q):
    o=[]
    for i in range(len(poly)):
        a,b=poly[i-1],poly[i]; da,db=nx*a[0]+ny*a[1]-q,nx*b[0]+ny*b[1]-q
        if (da<=0)!=(db<=0): t=da/(da-db); o.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
        if db<=0: o.append(b)
    return o
def area(p): return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))/2
def cen(p):
    A=area(p); x=sum((a[0]+b[0])*(a[0]*b[1]-b[0]*a[1]) for a,b in zip(p,p[1:]+p[:1])); y=sum((a[1]+b[1])*(a[0]*b[1]-b[0]*a[1]) for a,b in zip(p,p[1:]+p[:1])); return x/6/A,y/6/A
def cells(poly,S,gap=0):
    out=[]
    for i,p in enumerate(S):
        q=poly
        for j in sorted((j for j in range(len(S)) if j!=i),key=lambda j:hyp(S[j][0]-p[0],S[j][1]-p[1]))[:16]:
            dx,dy=S[j][0]-p[0],S[j][1]-p[1]; l=hyp(dx,dy); nx,ny=dx/l,dy/l; q=cut(q,nx,ny,nx*(p[0]+S[j][0])/2+ny*(p[1]+S[j][1])/2-gap/2)
            if len(q)<3: break
        out.append(q)
    return out
def inpoly(p,x,y):
    r=False
    for a,b in zip(p,p[1:]+p[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: r=not r
    return r
def dense(P,n=6):
    """points along the smooth closed curve through P"""
    o=[];m=len(P)
    for i in range(m):
        a,b,e,h=P[i-1],P[i],P[(i+1)%m],P[(i+2)%m]
        for j in range(n): t=j/n; q=lambda u:.5*(2*b[u]+(e[u]-a[u])*t+(2*a[u]-5*b[u]+4*e[u]-h[u])*t*t+(3*b[u]-a[u]-3*e[u]+h[u])*t**3); o.append((q(0),q(1)))
    return o
HALF=[(92,-36),(150,-102),(228,-158),(312,-180),(390,-152),(436,-86),(424,0)]
PET=HALF+[(x,-y) for x,y in HALF[-2::-1]]                 # one petal along the x axis, with a small notch at the tip
def shrink(p,g):
    cx,cy=cen(p); o=[]
    for i in range(len(p)):
        a,b=p[i-1],p[(i+1)%len(p)]; dx,dy=b[0]-a[0],b[1]-a[1]; l=hyp(dx,dy) or 1; nx,ny=-dy/l,dx/l
        if (cx-p[i][0])*nx+(cy-p[i][1])*ny<0: nx,ny=-nx,-ny
        o.append((p[i][0]+nx*g,p[i][1]+ny*g))
    return o
N=48; BORDER=dense(PET,4); INNER=shrink(BORDER,5)
def petal_cells(seed):
    q=random.Random(seed); S=[]
    while len(S)<N:
        x,y=q.uniform(90,440),q.uniform(-182,182)
        if inpoly(BORDER,x,y) and all(hyp(x-a,y-b)>27 for a,b in S): S.append((x,y))
    for _ in range(9): S=[cen(p) if len(p)>2 else S[i] for i,p in enumerate(cells(BORDER,S))]
    return S,cells(INNER,S,9)
STOPS=[(-1,'#0b37c6'),(-.7,'#1f62f0'),(-.4,'#6aa1ff'),(-.16,'#c2dbff'),(0,'#fbf4ff'),(.16,'#ffdcd8'),(.4,'#ff9d98'),(.7,'#ff4a58'),(1,'#ee1030')]
def cmap(v):
    v=max(-1,min(1,v))
    for (a,p),(b,q) in zip(STOPS,STOPS[1:]):
        if v<=b: return mix(p,q,(v-a)/(b-a))
# value of a pane at (u along the petal, v across): below 0 = pushed the risk down, above 0 = up
def age(u,v,q): t=(u-262)/95+v/150+q.uniform(-.55,.55); return max(-1,min(1,(1 if t>0 else -1)*(.5+.5*min(1,abs(t)))+q.uniform(-.08,.08)))
def pressure(u,v,q): return q.uniform(.74,1) if hyp(u-352,v-88)<62 else q.uniform(-.40,-.10)
def protein(u,v,q): return q.uniform(-.07,.07)
def fourth(u,v,q): return q.uniform(.30,.55) if v>10+q.uniform(-30,30) else q.uniform(-.62,-.38)
def fifth(u,v,q): t=(330-u)/160+q.uniform(-.2,.2); return max(-.75,min(.42,.36-t*.8))
PETALS=[('protein',0,protein,31),('pressure',72,pressure,12),('age',144,age,7),('fourth',216,fourth,5),('fifth',288,fifth,9)]
HOT=[(214,64),(300,112),(262,-98)]; HOLE=(392,-62)         # the three blazing panes that are in, and the place for the fourth

ICON='<path id="wl2p" d="M0 -11.500a5.600 5.600 0 1 1 -.01 0ZM-9.800 11.500C-10.500 2.500 -6 1.500 0 1.500S10.500 2.500 9.800 11.500Z"/>'; s.defs.append(ICON)
gloss=[]; under=[]; icons=[]
def person(x,y,k,fill): icons.append(f'<use href="#wl2p" transform="translate({f1(x)} {f1(y)}) scale({k:.2f})" fill="{fill}"/>')
def edge_marks(poly):
    """a short highlight along the upper left edge of a pane, a soft shade along the lower right"""
    best=max(range(len(poly)),key=lambda i:(lambda a,b:-(((a[0]+b[0])/2-cen(poly)[0])+1.2*((a[1]+b[1])/2-cen(poly)[1]))*1.0)(poly[i-1],poly[i])); a,b=poly[best-1],poly[best]; cx,cy=cen(poly)
    g=lambda p,f:(p[0]+(cx-p[0])*f,p[1]+(cy-p[1])*f); l=lambda p,q,t:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t); p,q=g(l(a,b,.16),.2),g(l(a,b,.66),.2); gloss.append('M%s %sL%s %s'%tuple(f1(v) for z in (p,q) for v in z))
def ink_person(q): return mix(q,'#ffffff',.52) if lum(q)<.42 else mix(q,'#7a5fd0',.36)


# ================================================================== the window
RO,RI=532,484                                             # wooden rim
DX,DY=44,6                                                # its thickness shows on the near side
s.path(ring(RO+74),'#fffbe0',opacity=.34); s.path(ring(RO+36),'#fffbe0',opacity=.42)
s.raw(f'<g transform="translate({DX} {DY})">'); s.path(ring(RO),'#2a1080'); s.raw('</g>')
s.path(ring(RO),'#5a2bd6'); s.path(ring(RO-9),'#7a4bf5'); s.path(ring(RO-15),'#5a2bd6'); s.path(ring(RI+8),'#3a1a9c'); s.path(ring(RI),LEAD)
for i in range(24):
    a=2*pi*(i+.5)/24; x,y=P((RO-24)*cos(a),(RO-24)*sin(a)); k=K((RO-24)*cos(a)); s.circle(x+1.5*k,y+3*k,8*k,'#2a1080'); s.circle(x,y,7.5*k,'#ffc22e'); s.circle(x-2*k,y-2.4*k,2.6*k,'#fff3c0')
def sector(r0,r1,a0,a1,gap=5,n=3):
    """a pane of a ring, drawn a little small so that the lead shows"""
    g0,g1=gap/2/r0,gap/2/r1; A=[(r1-gap/2,a0+g1+(a1-a0-2*g1)*i/n) for i in range(n+1)]+[(r0+gap/2,a1-g0-(a1-a0-2*g0)*i/n) for i in range(n+1)]; return pd([P(r*cos(a),r*sin(a)) for r,a in A])
q=random.Random(3); G={}
for r0,r1,n,cols in ((452,482,60,None),(396,452,30,1),(334,396,30,1),(262,334,25,1),(180,262,20,1),(94,180,10,1)):
    for i in range(n):
        col=('#ffb52e','#ff8a5c','#ffd45e')[i%3] if cols is None else q.choice(['#4a1a96','#57209f','#6428ad','#7431b8','#5b1f8c'])
        G.setdefault(col,[]).append(sector(r0,r1,2*pi*(i+(.5 if n==25 else 0))/n,2*pi*(i+1+(.5 if n==25 else 0))/n))
for col,L in G.items(): s.path(''.join(L),col)
rot=lambda x,y,a:(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a))
# green leaves between the petals
for i in range(5):
    a=-rad(36+72*i); L=[(452,0),(420,30),(372,50),(322,42),(262,8)]; Rr=[(x,-y) for x,y in L[::-1]]
    M=lambda Q:[P(*rot(x,y,a)) for x,y in Q]; s.path(smooth(M(L+Rr[1:-1]),True),LEAD,LEAD,9)
    mid=[(262,0),(330,0),(400,0),(452,0)]
    for Q,cA,cB in ((L,'#2fd6b5','#1fb597'),(Rr[::-1],'#1a9f8a','#148573')):
        sg=1 if Q is L else -1; o=[(446,sg*3),(418,sg*26),(384,sg*42),(362,sg*42),(362,sg*3)]; s.path(pd(M(o)),cA,cA,3); o=[(356,sg*3),(356,sg*42),(322,sg*36),(270,sg*4)]; s.path(pd(M(o)),cB,cB,3)

# ---- the petals
panes=[]; hot=[]; hole=None; FLOOR={}
def FLR(x,y): v=(y+530)/1060; return 1186+x*(.60+.13*v)-60*v, 896+v*112
for name,deg,fn,seed in PETALS:
    a=-rad(deg); S,CE=petal_cells(seed); q=random.Random(seed*7+1)
    d=smooth([P(*rot(x,y,a)) for x,y in BORDER[::2]],True); s.path(d,'#ffc22e','#ffc22e',20); s.path(d,LEAD,LEAD,11)
    near=lambda t:min(range(N),key=lambda i:hyp(S[i][0]-t[0],S[i][1]-t[1])); hs=[near(h) for h in HOT] if name=='protein' else []; ho=near(HOLE) if name=='protein' else -1
    for i,(p0,poly) in enumerate(zip(S,CE)):
        if len(poly)<3: print('lost pane',name,i); continue
        v=1 if i in hs else fn(p0[0],p0[1],q); col=mix(cmap(v),q.choice(['#ffffff','#2a1080']),q.uniform(0,.07)); W=[P(*rot(x,y,a)) for x,y in poly]; m=P(*rot(*cen(poly),a))
        if i==ho: hole=(W,m); continue
        panes.append((W,col)); edge_marks(W); k=math.sqrt(abs(area(W)))/41
        fc=cmap(round(v*4)/4); FLOOR.setdefault(fc,[]).append(pd([FLR(*rot(x,y,a)) for x,y in poly]))
        if i in hs: hot.append((W,m,k))
        person(m[0],m[1]+.5,max(.62,min(1.05,k)),ink_person(col))
for W,col in panes: s.path(pd(W),col,col,4)
s.path(''.join(gloss),stroke='#ffffff',sw=3.6,opacity=.6)
s.raw('<g>'+''.join(icons)+'</g>')

# ---- the golden heart of the flower
s.path(ring(100),'#ffc22e'); s.path(ring(95),LEAD)
for i in range(12): s.path(sector(40,92,2*pi*i/12,2*pi*(i+1)/12,6),('#ffc22e','#ffdd6b')[i%2])
s.path(ring(38),'#fff2b0'); s.path(ring(22),'#ffd45e')
# sunlight comes through the middle
s.circle(WX,WY,250,rgl((0,'#fff6cf',.42),(.45,'#fff0b0',.16),(1,'#fff0b0',0)))
# the hole, and the panes that blaze
for W,m,k in hot:
    s.circle(*m,62,rgl((0,'#ff3b3b',.75),(.45,'#ff5a3a',.35),(1,'#ff7a4a',0))); s.path(pd(W),'#ff1238','#ff4a5c',5); s.path(pd([(m[0]+(x-m[0])*.62,m[1]+(y-m[1])*.62) for x,y in W]),'#ff3f55'); person(m[0],m[1],k,'#ffd9d6'); s.raw(icons[-1]); star4(m[0]-15*k,m[1]-15*k,11*k,'#fff3d6')

# ================================================================== light through the glass falls on the floor
def FLR(x,y): v=(y+530)/1060; return 1186+x*(.60+.13*v)-60*v, 896+v*112
s.path(smooth([FLR(524*cos(2*pi*i/40),524*sin(2*pi*i/40)) for i in range(40)],True),'#ffd98a',opacity=.38)
for L,col in FLOOR.items(): s.path(''.join(col),L,opacity=.86)

# ================================================================== the ladder
def rail(x0,y0,x1,y1,w,a,b): s.poly([(x0-w/2,y0),(x0+w/2,y0),(x1+w/2,y1),(x1-w/2,y1)],a); s.poly([(x0+w*.14,y0),(x0+w/2,y0),(x1+w/2,y1),(x1+w*.14,y1)],b)
LT=626; LA,LB,LC='#fff1dc','#e6c4dc','#c592c8'
s.poly([(1092,1002),(1420,990),(1540,1010),(1180,1020)],'#5a1a5c',opacity=.35)
rail(1176,LT,1152,960,18,'#cf9fcb','#b07fb8'); rail(1318,LT,1350,954,18,'#cf9fcb','#b07fb8'); s.rect(1160,800,182,12,'#b07fb8')
rail(1148,LT,1086,1010,28,LA,LB); rail(1342,LT,1404,1010,28,LA,LB)
for y in (712,800,888,976):
    f=(y-LT)/384; a,b=1148-62*f,1342+62*f; s.rect(a-8,y+10,b-a+16,12,LC); s.rect(a-14,y-6,b-a+28,18,LA,r=5); s.rect(a-14,y+6,b-a+28,6,LB,r=3)
s.rect(1118,LT+12,254,14,LC,r=4); s.rect(1112,LT-6,266,22,LA,r=7); s.rect(1112,LT+8,266,8,LB,r=4)

for x,y in ((1202,LT+4),(1318,LT-1)): s.ellipse(x,y,40,5,'#c592c8',opacity=.55)      # soft shadows: both feet stand on the top step

# ================================================================== Chip fits the last pane
CX,CY,CZ=1246,LT+2-.825*262,262; MI='#2fd6b5'; kk=CZ/200; TL=-5
def on_chip(u,v): a=rad(TL); return CX+kk*(u*cos(a)-v*sin(a)),CY+kk*(u*sin(a)+v*cos(a))
W0,m0=hole; PX,PY=1000,366; SC=1.74; tw=rad(9)              # the pane in Chip's hands: the very shape of the hole, brought closer to us
pane=[(PX+SC*((x-m0[0])*cos(tw)-(y-m0[1])*sin(tw)),PY+SC*((x-m0[0])*sin(tw)+(y-m0[1])*cos(tw))) for x,y in W0]
def glove(x,y,k,rot,flip=False):
    with s.at(x,y,k,rot,flip): s.path('M-24 -14C-26 -30 24 -32 26 -12C30 10 22 24 2 25S-24 12 -24 -14Z','#d3cbee'); s.path('M-24 -15C-25 -29 20 -31 22 -13C25 7 18 20 0 21S-24 10 -24 -15Z','#ffffff')
def fingers(x,y,k,rot,flip=False,n=3):
    with s.at(x,y,k,rot,flip):
        for i in range(n): xx=-15+i*15; s.line(xx+1.5,3,xx+2,24,'#c9bfe8',16); s.line(xx,2,xx,21,'#ffffff',14)
g1,g2=(PX+52,PY-24),(PX+40,PY+48); a1,a2=on_chip(-94,-2),on_chip(-94,30)
s.circle(PX,PY,140,rgl((0,'#ff5a4a',.9),(.4,'#ff8a4a',.5),(.72,'#ffd08a',.2),(1,'#fff0b0',0)))      # the red pane blazes
hs=lambda f,dx=0,dy=0:pd([(m0[0]+dx+(x-m0[0])*f,m0[1]+dy+(y-m0[1])*f) for x,y in W0])
s.path(hs(1.06),'#ffffff','#ffffff',12); s.path(hs(1.0),LEAD,LEAD,9); inside_=s.clip(f'<path d="{hs(1.04)}"/>'); s.raw(f'<g clip-path="{inside_}">'); s.path(hs(1.04,5,6),'#ffb81f'); s.path(hs(.8,7,8),'#ffe27a'); s.raw('</g>')
s.arm(*a1,1112,330,*g1,CZ,color=darken(MI,.12)); glove(*g1,.98,62)
s.chip(CX,CY,CZ,pose='stand',mood='happy',color=MI,shoes='#ff6b6b',shadow=False,arms=False,look=(-6,0),rotate=TL)
with s.at(CX,CY,kk,TL):                                   # beret and tool belt
    s.path('M-96 -92C-124 -126 -78 -172 -4 -172C70 -174 126 -142 106 -100C96 -84 58 -80 0 -78S-84 -76 -96 -92Z','#6a3df2'); s.path('M40 -168C98 -160 122 -134 106 -100C96 -84 58 -80 14 -78C62 -92 74 -134 40 -168Z','#4a22b8'); s.path('M-88 -120C-82 -142 -54 -156 -26 -160',stroke='#a98bff',sw=8); s.path('M-92 -100C-50 -84 50 -84 98 -102L95 -86C50 -70 -50 -70 -90 -84Z','#3a1a9c'); s.path('M0 -170q2 -14 14 -18',stroke='#4a22b8',sw=9)
    s.path('M-100 62C-40 80 40 80 100 62L95 83C40 99 -40 99 -95 83Z','#8a4b2a'); s.path('M-99 65C-40 82 40 82 99 65',stroke='#c9814a',sw=4); s.rect(-13,73,26,20,'#ffc22e',r=4); s.rect(-6,79,12,8,'#8a4b2a',r=2)
    s.path('M56 58L62 100',stroke='#ff5f9e',sw=10); s.path('M56 58L58 74',stroke='#ffffff',sw=10,cap='butt'); s.path('M76 52L74 100',stroke='#ffc22e',sw=9); s.rect(70,42,13,14,'#cfd6f5',r=3); s.path('M44 78C56 82 78 80 92 74L88 112C78 118 58 119 48 115Z','#a85f34'); s.path('M44 78C56 82 78 80 92 74',stroke='#e0a06a',sw=4)
# the pane itself, on fire with light
s.path(pd(pane),LEAD,LEAD,13); s.path(pd(pane),'#ff1238','#ff4a5c',6); s.path(pd([(PX+(x-PX)*.7,PY+(y-PY)*.7) for x,y in pane]),'#ff3f55'); person(PX,PY+2,1.62,'#ffe3dd'); s.raw(icons[-1])
q0=[(PX+(x-PX)*.74,PY+(y-PY)*.74) for x,y in pane]; i=min(range(len(q0)),key=lambda i:q0[i][0]+q0[i][1]*1.2); s.path('M%s %sL%s %s'%tuple(f1(v) for z in (q0[i],q0[(i+1)%len(q0)]) for v in z),stroke='#ffffff',sw=6,opacity=.75)
fingers(g1[0]-4,g1[1]+2,.92,62); s.arm(*a2,1100,486,*g2,CZ,color=MI); glove(*g2,1.0,118); fingers(g2[0]-3,g2[1]-3,.94,118)
for x,y,z in ((950,300,14),(1064,292,10),(944,440,9)): star4(x,y,z,'#fffbe0')
s.arrow(954,379,914,386,color='#ee1030',sw=9,head=22)

# ================================================================== paper tags on strings
def tag(x,y,text,tie,rot=0,size=40,side=-1):
    """side: which end has the string, -1 left, 1 right"""
    w=text_w(text,size,700)+64; hx,hy=x+side*(w/2-18)*cos(rad(rot)),y+side*(w/2-18)*sin(rad(rot))
    with s.at(x,y,1,rot):
        h=66; S=-side; f=lambda v:f1(S*v); d=f'M{f(-w/2+20)} {-h/2}H{f(w/2-10)}Q{f(w/2)} {-h/2} {f(w/2)} {-h/2+10}V{h/2-10}Q{f(w/2)} {h/2} {f(w/2-10)} {h/2}H{f(-w/2+20)}L{f(-w/2)} {h/2-20}V{-h/2+20}Z'
        s.raw('<g transform="translate(7 8)">'); s.path(d,'#12083f',opacity=.35); s.raw('</g>'); s.path(d,'#fff6e2'); s.path(f'M{f1(-w/2+26)} {-h/2+6}H{f1(w/2-26)}',stroke='#ffffff',sw=5); s.circle(side*(w/2-19),0,8.5,'#d9a83c'); s.circle(side*(w/2-19),0,4.5,'#6b3a22')
        s.label(-side*12,1,text,size=size,color=INK,weight=800)
    mx,my=(tie[0]+hx)/2,(tie[1]+hy)/2; d=f'M{f1(tie[0])} {f1(tie[1])}Q{f1(mx)} {f1(my+16)} {f1(hx)} {f1(hy)}'; s.path(d,stroke='#6b3a22',sw=7); s.path(d,stroke='#fff1dc',sw=4); s.circle(*tie,7,'#ffc22e'); s.circle(tie[0]-2,tie[1]-2,2.5,'#fff3c0')
tag(106,70,'Age',(236,168),-5,side=1); tag(990,62,'Blood pressure',(748,86),3); tag(946,730,'Blood protein',(836,652),-3)

# ================================================================== the bench with two trays of spare glass
BY=934
s.rect(-2,BY+30,800,42,'#7a3a24'); s.rect(748,BY+30,46,42,'#a85c34'); s.rect(780,BY+30,14,42,'#8a4528'); s.poly([(-2,BY),(822,BY),(850,BY-18),(-2,BY-18)],'#f3a85e'); s.rect(-2,BY,824,34,'#d9803f'); s.rect(-2,BY,824,7,'#ffc07a'); s.poly([(822,BY),(850,BY-18),(850,BY+14),(822,BY+34)],'#a85c34')
def tray(x,w,text,cols,seed,up):
    q=random.Random(seed); y0,y1=BY-72,BY+38
    s.poly([(x+10,y1-6),(x+w+4,y1-6),(x+w+44,y1+14),(x+30,y1+14)],'#5a1a3c',opacity=.35)
    s.poly([(x,y0),(x+22,y0-20),(x+w+22,y0-20),(x+w,y0)],'#7a3a24'); n=len(cols); u=(w-40)/n
    for i,col in enumerate(cols):                         # panes from pale to deep
        cx=x+36+u*(i+.5); a=rad(q.uniform(-13,13)); r=[q.uniform(38,47) for _ in range(5)]; Z=[(cx+r[j]*cos(a+2*pi*(j+.25)/5),y0-32+(i%2)*8+r[j]*sin(a+2*pi*(j+.25)/5)) for j in range(5)]
        s.path(pd(Z),LEAD,LEAD,9); s.path(pd(Z),col,col,3); e=min(range(5),key=lambda j:Z[j][0]+Z[j][1]); f=lambda p:(p[0]+(cx-p[0])*.24,p[1]+(y0-32-p[1])*.24); s.path('M%s %sL%s %s'%tuple(f1(v) for z in (f(Z[e]),f(Z[(e+1)%5])) for v in z),stroke='#ffffff',sw=5,opacity=.7)
    s.poly([(x+w,y0),(x+w+22,y0-20),(x+w+22,y1-18),(x+w,y1)],'#8a4528'); s.rect(x,y0,w,y1-y0,'#c9703a',r=5); s.rect(x,y0,w,8,'#f3a85e',r=4); s.rect(x+14,y0+18,w-28,y1-y0-32,'#fff6e2',r=12)
    ty=(y0+y1)/2+3; tw_=text_w(text,46,800); tx=x+w/2+22; s.label(tx,ty,text,size=46,color=INK,weight=800); ax=tx-tw_/2-32; k=1 if up else -1; s.path(f'M{f1(ax)} {f1(ty-24*k)}l19 {22*k}h-11v{24*k}h-16v{-24*k}h-11Z',cols[-1],cols[-1],3)
tray(40,322,'Risk up',['#ffdcd8','#ffb3ad','#ff8a86','#ff5a66','#ff3148','#ee1030'],5,True); tray(420,372,'Risk down',['#dbe8ff','#b5d1ff','#86b1ff','#5a94ff','#2f6df5','#0b37c6'],6,False)

def bee(x,y,k,rot=0):
    with s.at(x,y,k,rot):
        s.path('M8 -14C2 -52 34 -66 40 -44C44 -28 26 -14 12 -10Z','#ffffff',opacity=.92); s.path('M-4 -14C-22 -48 6 -70 16 -48C22 -32 10 -16 2 -10Z','#dff1ff'); s.path('M-2 -46C2 -54 8 -56 12 -48',stroke='#ffffff',sw=4)
        B='M-34 2C-34 -20 -10 -24 12 -20C34 -16 44 -4 44 4C44 14 30 24 8 24C-16 24 -34 18 -34 2Z'; s.path(B,'#ffc22e'); s.raw(f'<g clip-path="{s.clip(f"<path d=\'{B}\'/>")}">'); s.path('M-2 -30C6 -10 6 14 -2 34H10C18 14 18 -10 10 -30ZM20 -30C28 -10 28 14 20 34H31C38 14 38 -10 31 -30Z',LEAD); s.path('M-40 10C-10 22 20 20 50 4V40H-40Z','#c9780a',opacity=.45); s.raw('</g>')
        s.path('M44 4l12 1l-12 5Z',LEAD); s.circle(-24,-4,5.5,LEAD); s.circle(-26,-6,2,'#ffffff'); s.path('M-30 8q5 5 10 1',stroke=LEAD,sw=3.5); s.ellipse(-16,6,4,3,'#ff7a6b',opacity=.8); s.path('M-26 -17q-4 -14 -16 -14M-18 -19q0 -14 -10 -20',stroke=LEAD,sw=3.5); s.circle(-42,-31,3.5,LEAD); s.circle(-28,-39,3.5,LEAD)
bee(545,436,1.18,-10)
s.speech(1424,112,'One pane, one person',tail=(-66,146),size=46,maxw=250,fill='#ffffff',color=INK)
s.save('/home/user/sky-book/art/washington-lee-2.svg')
