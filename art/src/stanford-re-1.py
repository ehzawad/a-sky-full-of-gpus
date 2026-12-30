import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('stanford-re-1','tangerine',title='Nine trucks on the old street, one truck on the new one',
  desc='A city at sunset. Two equally long streets curve side by side from a giant purple warehouse, the big slow memory, to the building where Chip stands on the roof. Nine trucks with paper rolls jam the old way. One truck of the same kind drives on the street marked FlashAttention. On the roof Chip paints one small tile of scores on a tiny easel; the rest of the big table is only a dashed outline.')
c=s.c; cos,sin,pi=math.cos,math.sin,math.pi
INK=c.ink

# ================================================================== camera: one-point perspective from above the street
VX,VY,F,H=640,205,1100,20.5
def P(X,Y,Z): return (VX+F*X/Z, VY+F*(H-Y)/Z)
def G(x,y,Y=0): Z=F*(H-Y)/(y-VY); return ((x-VX)*Z/F, Z)          # screen point -> place on the ground
def hull(pts):
    pts=sorted(set(pts)); cr=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); out=[]
    for seq in (pts,pts[::-1]):
        h=[]
        for p in seq:
            while len(h)>1 and cr(h[-2],h[-1],p)<=0: h.pop()
            h.append(p)
        out+=h[:-1]
    return out
def dd(pts,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if close else '')
def bezc(p,close=False,k=1/6):
    """smooth curve through points, without its starting M"""
    n=len(p); g=(lambda i:p[i%n]) if close else (lambda i:p[max(0,min(n-1,i))]); d=''
    for i in range(n if close else n-1):
        a,b,c_,e=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(c_[0]-a[0])*k)} {f1(b[1]+(c_[1]-a[1])*k)} {f1(c_[0]-(e[0]-b[0])*k)} {f1(c_[1]-(e[1]-b[1])*k)} {f1(c_[0])} {f1(c_[1])}'
    return d
def bez(p,close=False,k=1/6): return f'M{f1(p[0][0])} {f1(p[0][1])}'+bezc(p,close,k)+('Z' if close else '')
def strip(a,b,col,**k):                                            # the area between two curves
    s.path(bez(a)+f'L{f1(b[-1][0])} {f1(b[-1][1])}'+bezc(b[::-1])+'Z',col,**k)
def sh(col,n):                                                     # flat light from the top left
    d=n[0]*-.50+n[1]*.76+n[2]*-.42
    return lighten(col,min(.32,(d-.42)*.62)) if d>.42 else darken(col,min(.42,(.42-d)*.40))
def seal(pts,col): s.raw(f'<path d="{dd(pts)}" fill="{col}" stroke="{col}" stroke-width=".7"/>')      # a thin edge in the same colour closes hairline gaps in print
def vis(n,p): return n[0]*-p[0]+n[1]*(H-p[1])+n[2]*-p[2]>0
# local frame o=(X,Z,heading,scale,Y): u forward, v to the left, y up
def W3(o,u,v,y): ca,sa=cos(o[2]),sin(o[2]); k=o[3]; return (o[0]+k*(u*ca-v*sa), y*k+(o[4] if len(o)>4 else 0), o[1]+k*(u*sa+v*ca))
def N3(o,nu,nv,ny): ca,sa=cos(o[2]),sin(o[2]); return (nu*ca-nv*sa, ny, nu*sa+nv*ca)
def face(o,pts,n,col):
    q=[W3(o,*p) for p in pts]; nn=N3(o,*n)
    if not vis(nn,q[0]): return False
    seal([P(*p) for p in q],sh(col,nn)); return True
def prism(o,prof,v0,v1,col):
    """profile (u,y) counterclockwise, pulled sideways from v0 to v1"""
    for (a,b) in zip(prof,prof[1:]+prof[:1]):
        du,dy=b[0]-a[0],b[1]-a[1]; l=math.hypot(du,dy); face(o,[(a[0],v0,a[1]),(b[0],v0,b[1]),(b[0],v1,b[1]),(a[0],v1,a[1])],(dy/l,0,-du/l),col)
    face(o,[(u,v1,y) for u,y in prof],(0,1,0),col); face(o,[(u,v0,y) for u,y in prof],(0,-1,0),col)
def bx(o,u0,u1,v0,v1,y0,y1,col): prism(o,[(u0,y0),(u1,y0),(u1,y1),(u0,y1)],v0,v1,col)
def ring(o,u,v,y,r,n=26): return [P(*W3(o,u+r*cos(2*pi*k/n),v,y+r*sin(2*pi*k/n))) for k in range(n)]
def disc(o,u,v,y,r,col,n=10): s.path(bez(ring(o,u,v,y,r,n),True,4/3*math.tan(pi/2/n)/2/sin(2*pi/n)),col)
def drum(o,u,v0,v1,y,r,col): s.poly(hull(ring(o,u,v0,y,r,28)+ring(o,u,v1,y,r,28)),col); disc(o,u,v0,y,r,col); disc(o,u,v1,y,r,col)

# ================================================================== the scores: the same coloured squares on every roll and on Chip's tile
HEAT=['#6a2fc4','#a56bff','#ff5f96','#ff9a4d','#ffd98f']; PAPER='#fff6ea'
def roll(o,u,y,r,v0,v1,seed,nv=5):
    near=F/o[1]*o[3]>24; n,na=(20,18) if near else (12,14); q=random.Random(seed)      # fewer facets far away
    if near: drum(o,u,v0,v1,y,r,'#e9dccf')
    for j in range(n):
        a,b=2*pi*j/n,2*pi*(j+1)/n; m=(a+b)/2; face(o,[(u+r*cos(a),v0,y+r*sin(a)),(u+r*cos(b),v0,y+r*sin(b)),(u+r*cos(b),v1,y+r*sin(b)),(u+r*cos(a),v1,y+r*sin(a))],(cos(m),0,sin(m)),PAPER)
    by={}
    for j in range(na):
        a,b=2*pi*(j+.12)/na,2*pi*(j+.88)/na; m=(a+b)/2; nn=N3(o,cos(m),0,sin(m)); w=(v1-v0)/nv
        for i in range(nv):
            col=q.choice(HEAT); va,vb=v0+w*(i+.12),v0+w*(i+.88)
            pts=[W3(o,u+r*cos(t),v,y+r*sin(t)) for t,v in ((a,va),(b,va),(b,vb),(a,vb))]
            if vis(nn,pts[0]): by.setdefault(sh(col,nn),[]).append(dd([P(*p) for p in pts]))
    for col,d in by.items(): s.path(''.join(d),col)
    left=vis(N3(o,0,1,0),W3(o,u,v1,y)); v=v1 if left else v0; nn=N3(o,0,1 if left else -1,0)
    px=F/W3(o,u,v,y)[2]*o[3]
    disc(o,u,v,y,r,sh('#ffe9cf',nn),12)
    s.path(bez([P(*W3(o,u+(r*.12+r*.80*t)*cos(2*pi*2.6*t),v,y+(r*.12+r*.80*t)*sin(2*pi*2.6*t))) for t in [k/25 for k in range(26)]]),stroke=sh('#e88a55',nn),sw=f1(max(1.6,.10*px)))
    disc(o,u,v,y,r*.13,'#8f4a3a',6)

# ================================================================== the truck: one model for all ten
CAB,BED,DARK,GLASS='#ffdf3f','#8f4bea','#2f1038','#c8f1ff'
def shadow(X,Z,h,k): s.poly(hull([P(x+e*k,0,z+e*.35) for x,_,z in [W3((X,Z,h,k),u,v,0) for u,v in ((-3.7,-1.3),(3.75,-1.3),(3.75,1.3),(-3.7,1.3))] for e in (0,.95)]),'#35113c')
def truck(X,Z,h,k,seed=1,who=0,mood='bored'):
    o=(X,Z,h,k)
    near=1 if vis(N3(o,0,1,0),W3(o,0,1.2,1)) else -1
    def wheels(sd):
        for u in (-2.75,-1.45,2.45):
            a,b=sd*.9,sd*1.27; drum(o,u,a,b,.56,.58,DARK)
            if sd==near: disc(o,u,b,.56,.33,'#ffcf9a',8); disc(o,u,b,.56,.14,'#b0574a',6)
    wheels(-near); bx(o,-3.55,1.5,-.85,.85,.5,.86,'#4a2358')
    skin=SKIN[who%5]; hair=['#2a1230','#7a3a1e','#1d1238','#43204f','#c2602f'][who%5]
    def head(u,v,y,r,side):
        x,yy=P(*W3(o,u,v,y)); q=F/W3(o,u,v,y)[2]*k*r
        with s.at(x,yy,q/10):
            s.circle(0,1,10,skin); s.path('M-10.5 0C-11 -14 11 -14 10.5 0C6 -6 -4 -7 -10.5 0Z',hair)
            for e in (-1,1): s.circle(e*3.6+side,1.6,1.5,NIGHT)
            s.path('M-3 6.4q3 2.6 6 0' if mood=='happy' else 'M-3 7.2q3 -2.4 6 0',stroke=NIGHT,sw=1.5)
    def cab():
        prism(o,[(1.5,.55),(3.62,.55),(3.62,1.72),(3.12,3.02),(1.5,3.02)],-1.22,1.22,CAB)
        nu,ny=1.30,.5; l=math.hypot(nu,ny); nu/=l; ny/=l
        ws=lambda t,v:(3.62-.5*t,v,1.72+1.30*t); front=vis(N3(o,nu,0,ny),W3(o,*ws(.5,0)))
        m=W3(o,3,0,2); f_=N3(o,1,0,0); g_=N3(o,0,near,0); thru=(-f_[0]*m[0]-f_[2]*m[2])>.75*(-g_[0]*m[0]-g_[2]*m[2])      # which window shows the driver
        Q=lambda pts,col,**kw: s.poly([P(*W3(o,*p)) for p in pts],col,**kw)
        if front:
            Q([ws(.10,-1.02),ws(.10,1.02),ws(.88,1.02),ws(.88,-1.02)],GLASS)
            if thru: head(3.25,.40,2.20,.40,near*.8)
            Q([ws(.10,-.85),ws(.10,-.55),ws(.88,-.15),ws(.88,-.45)],'#ffffff')
        if vis(N3(o,1,0,0),W3(o,3.62,0,1)):
            fr=lambda v0,v1,y0,y1,col: Q([(3.63,v0,y0),(3.63,v1,y0),(3.63,v1,y1),(3.63,v0,y1)],col)
            fr(-.52,.52,.92,1.42,'#7a2f4a'); fr(-.52,.52,1.10,1.20,'#c56a55')
            for a,b in ((-1.13,-.72),(.72,1.13)): fr(a,b,.98,1.38,'#fffbe0')
        v=near*1.23; sd=lambda pts,col: Q([(u,v,y) for u,y in pts],col)
        if vis(N3(o,0,near,0),W3(o,2.5,v,1.5)):
            sd([(1.85,1.78),(3.36,1.78),(3.0,2.74),(1.85,2.74)],GLASS)
            if not thru: head(2.62,v,2.2,.38,1.6)
            sd([(1.95,1.78),(2.12,1.78),(2.5,2.74),(2.33,2.74)],'#ffffff'); sd([(1.95,1.36),(2.35,1.36),(2.35,1.5),(1.95,1.5)],'#b8741d')
        bx(o,3.55,3.78,-1.26,1.26,.42,.74,'#ffcf9a')
    def load():
        bx(o,-3.62,1.38,-1.27,1.27,.84,1.14,BED)
        order=[(-2.42,seed),(-.02,seed+50)]
        if W3(o,-2.42,0,0)[2]<W3(o,-.02,0,0)[2]: order=order[::-1]
        for u,q in order: roll(o,u,1.14+1.16,1.16,-1.2,1.2,q)
    if W3(o,2.5,0,0)[2]>W3(o,-1.2,0,0)[2]: cab(); load()
    else: load(); cab()
    wheels(near)

# ================================================================== the two streets
def catmull(pts,n=30):
    out=[]; p=[pts[0]]+pts+[pts[-1]]
    for i in range(1,len(p)-2):
        a,b,c_,d=p[i-1],p[i],p[i+1],p[i+2]
        for k in range(n):
            t=k/n; out.append(tuple(.5*((2*b[j])+(-a[j]+c_[j])*t+(2*a[j]-5*b[j]+4*c_[j]-d[j])*t*t+(-a[j]+3*b[j]-3*c_[j]+d[j])*t**3) for j in (0,1)))
    return out+[pts[-1]]
def resample(pts,step=.5):
    L=[0]
    for a,b in zip(pts,pts[1:]): L.append(L[-1]+math.dist(a,b))
    out=[]; i=0; d=0
    while d<=L[-1]:
        while i<len(L)-2 and L[i+1]<d: i+=1
        t=(d-L[i])/((L[i+1]-L[i]) or 1); out.append((pts[i][0]+(pts[i+1][0]-pts[i][0])*t,pts[i][1]+(pts[i+1][1]-pts[i][1])*t)); d+=step
    return out,L[-1]
def offset(pts,o):
    out=[]
    for i,(x,z) in enumerate(pts):
        a=pts[max(0,i-1)]; b=pts[min(len(pts)-1,i+1)]; dx,dz=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dz) or 1; out.append((x-dz/l*o, z+dx/l*o))
    return out
JAM=[(274,424),(286,446),(372,466),(540,470),(708,488),(792,552),(694,630),(486,690),(416,742),(560,781),(900,791)]
FREE=[(208,424),(222,452),(310,482),(460,496),(592,520),(634,564),(530,630),(312,712),(216,794),(338,872),(612,908),(960,914)]
jam,LA=resample(catmull([G(*p) for p in JAM])); free,LB=resample(catmull([G(*p) for p in FREE])); 
BX0=7.6                                                            # both streets end at this wall
def upto(q): return max(i for i in range(1,len(q)) if q[i-1][0]<BX0<=q[i][0])*.5
print('street lengths, gate to wall: old way',upto(jam),'m, new street',upto(free),'m')
WD,WALK=4.3,1.3; E_=WD/2
def side(path,o): q=[P(x,0,z) for x,z in offset(path,o)]; return q[:-1:4]+q[-1:]
def band(path,o0,o1,col,**k): strip(side(path,o0),side(path,o1),col,**k)
def along(l,d):
    i=max(2,min(len(l)-3,int(d/.5))); a,b=l[i-2],l[i+2]; return l[i][0],l[i][1],math.atan2(b[1]-a[1],b[0]-a[0])

def painted(text,path,start,long,wide,shift,col,weight=800):
    """lettering that lies on the street and follows its bend; long, wide = metres per em along and across"""
    from fontTools.ttLib import TTFont; from fontTools.varLib.instancer import instantiateVariableFont; from fontTools.pens.basePen import BasePen
    f=instantiateVariableFont(TTFont(os.path.join(HERE,'..','fonts','Gabarito.ttf')),{'wght':weight}); gs,cm,em=f.getGlyphSet(),f.getBestCmap(),f['head'].unitsPerEm
    class Flat(BasePen):
        def __init__(self): super().__init__(gs); self.c=[]
        def _moveTo(self,p): self.c.append([p])
        def _lineTo(self,p):
            a=self.c[-1][-1]; n=max(1,int(math.dist(a,p)/em*4)); self.c[-1]+=[(a[0]+(p[0]-a[0])*k/n,a[1]+(p[1]-a[1])*k/n) for k in range(1,n+1)]
        def _qCurveToOne(self,q,p): a=self.c[-1][-1]; self.c[-1]+=[tuple((1-t)**2*a[i]+2*t*(1-t)*q[i]+t*t*p[i] for i in (0,1)) for t in (.125,.25,.375,.5,.625,.75,.875,1)]
        def _curveToOne(self,q,r,p): a=self.c[-1][-1]; self.c[-1]+=[tuple((1-t)**3*a[i]+3*t*(1-t)**2*q[i]+3*t*t*(1-t)*r[i]+t**3*p[i] for i in (0,1)) for t in (.17,.33,.5,.67,.83,1)]
    def spot(d,o):
        i=max(1,min(len(path)-3,int(d/.5))); u=d/.5-i; a,b=path[i],path[i+1]; dx,dz=path[i+2][0]-path[i-1][0],path[i+2][1]-path[i-1][1]; l=math.hypot(dx,dz); return P(a[0]+(b[0]-a[0])*u-dz/l*o,0,a[1]+(b[1]-a[1])*u+dx/l*o)
    x=0; out=''
    for ch in text:
        g=gs[cm[ord(ch)]]; pen=Flat(); g.draw(pen); out+=''.join(dd([spot(start+(x+a)/em*long,b/em*wide+shift) for a,b in cn]) for cn in pen.c); x+=g.width
    s.path(out,col); return x/em*long
# ================================================================== sky
s.rect(-2,-2,1604,480,s.grad('#b81f5f','#f2553f','#ff9a4d','#ffd790'))
s.rays(735,168,'#ffe9a0',n=20,opacity=.13); s.sun(735,168,78,'#fff0a0')
for x,y,w in ((930,70,190),(1330,96,240),(1180,40,130),(640,44,150)):
    s.rect(x-w/2,y,w,15,'#ff8f6b',r=8); s.rect(x-w/2+w*.2,y-15,w*.52,16,'#ff8f6b',r=8); s.rect(x-w/2-w*.12,y+15,w*.7,13,'#f7705f',r=7)

# ================================================================== the city
s.rect(-2,300,1604,704,s.grad('#ffb066','#ff8f4f','#f7713f'))
WIN,WINL='#8a2a58','#ffe89a'
def bld(x0,x1,yb,h,col,nx=3,ny=4,roof='flat',depth=8,haze=0,rc=None,lit=3,win=True):
    """house front standing on the ground line yb, between x0 and x1 on the page"""
    hz=lambda q: mix(q,'#ff9a5a',haze)
    X0,Z=G(x0,yb); X1,_=G(x1,yb); k=F/Z; hm=h/k; Zb=Z+depth; col=hz(col); t=yb-h
    side=darken(col,.26); lt=lighten(col,.10)
    if x0>VX: s.poly([P(X0,0,Z),P(X0,0,Zb),P(X0,hm,Zb),P(X0,hm,Z)],lt,lt,.8)
    if x1<VX: s.poly([P(X1,0,Z),P(X1,0,Zb),P(X1,hm,Zb),P(X1,hm,Z)],side,side,.8)
    if roof!='gable' and win:
        d=''; X=X0 if x0>VX else X1
        if x0>VX or x1<VX:
            for i in range(2):
                for j in range(ny):
                    ya,yb_=hm*(1-(j+.80)/ny)+.2,hm*(1-(j+.26)/ny)+.2; za,zb_=Z+depth*(.14+i*.44),Z+depth*(.40+i*.44); d+=dd([P(X,ya,za),P(X,ya,zb_),P(X,yb_,zb_),P(X,yb_,za)])
            s.path(d,mix(lt if x0>VX else side,hz(WIN),.55))
    rc=hz(rc or darken(col,.2))
    if roof=='gable':
        xm=(x0+x1)/2; rh=(x1-x0)*.46; Xm=(X0+X1)/2; a=P(Xm,hm+rh/k,Zb)
        if xm>VX: s.poly([(x0-6,t+4),(xm,t-rh),a,P(X0,hm,Zb)],lighten(rc,.12))
        else: s.poly([(x1+6,t+4),(xm,t-rh),a,P(X1,hm,Zb)],darken(rc,.12))
        s.rect(x0,t,x1-x0,h,col); s.poly([(x0,t+1),(xm,t-rh),(x1,t+1)],col)
        s.path(f'M{f1(x0-7)} {f1(t+7)}L{f1(xm)} {f1(t-rh)}L{f1(x1+7)} {f1(t+7)}',stroke=rc,sw=9); s.circle(xm,t-rh*.34,(x1-x0)*.09,hz(WINL))
    else:
        if t>VY: s.poly([(x0,t),(x1,t),P(X1,hm,Zb),P(X0,hm,Zb)],lighten(col,.26))
        s.rect(x0,t,x1-x0,h,col); s.rect(x0-4,t-5,x1-x0+8,10,lighten(col,.24))
        if roof=='tank': 
            w=(x1-x0)*.34; xx=x0+(x1-x0)*.3; s.rect(xx-w*.36,t-w*.5,5,w*.5,hz('#7a2f4a')); s.rect(xx+w*.28,t-w*.5,5,w*.5,hz('#7a2f4a')); s.rect(xx-w/2,t-w*1.2,w,w*.76,hz('#c9764a')); s.rect(xx+w*.14,t-w*1.2,w*.36,w*.76,hz('#a3533a')); s.poly([(xx-w*.62,t-w*1.18),(xx,t-w*1.6),(xx+w*.62,t-w*1.18)],hz('#8f2850'))
        if roof=='mast': s.rect((x0+x1)/2-2.5,t-56,5,56,hz('#7a2f4a')); s.circle((x0+x1)/2,t-58,6,'#ffe14d')
    if win:
        ww=(x1-x0)/nx; hh=(h-16)/ny; d0=d1=''
        for i in range(nx):
            for j in range(ny):
                q=f'M{f1(x0+(i+.26)*ww)} {f1(t+14+(j+.18)*hh)}h{f1(ww*.48)}v{f1(hh*.54)}h{f1(-ww*.48)}Z'
                if (i*5+j*3+int(x0))%lit==0: d1+=q
                else: d0+=q
        s.path(d0,hz(WIN)); s.path(d1,hz(WINL))
# far skyline, then nearer and nearer rows
for x,w,h,col in ((610,60,150,0),(668,44,118,1),(712,70,92,0),(784,52,138,1),(836,74,176,0),(912,46,134,1),(958,84,160,0),(1044,60,206,1),(1106,80,150,0),(1188,52,190,1),(1242,86,164,0),(1330,58,214,1),(1390,84,172,0),(1476,54,200,1),(1532,90,160,0)):
    q=('#ff9f5c','#fb8c52')[col]; s.rect(x,350-h,w,h,q); s.path(''.join(f'M{f1(x+8+i*14)} {f1(350-h+12+j*17)}h6v8h-6Z' for i in range(int((w-8)//14)) for j in range(5) if (i*3+j*5+x)%4),mix(q,'#fff0a0',.45))
for a in ((588,664,404,150,'#ef6a4a','flat'),(672,742,404,104,'#e24f5c','flat'),(748,842,404,136,'#f0803f','flat'),(850,922,404,188,'#dc4a5e','tank'),(930,1010,404,144,'#ee6a48','flat'),(1018,1100,404,196,'#e2555a','flat'),(1108,1190,404,150,'#f0803f','flat'),(1198,1270,404,210,'#dc4a5e','flat'),(1278,1372,404,160,'#ee6a48','flat'),(1380,1452,404,206,'#e2555a','flat'),(1460,1548,404,170,'#f0803f','flat'),(1556,1640,404,220,'#dc4a5e','flat')):
    bld(a[0],a[1],a[2],a[3],a[4],3,5,a[5],14,.34,lit=4)
for a in ((872,952,170,'#c9385f','flat'),(968,1064,132,'#e8604a','flat'),(1082,1168,204,'#a83068','tank'),(1186,1290,150,'#d6475a','flat'),(1308,1396,214,'#b83562','flat'),(1414,1512,160,'#e8604a','flat'),(1530,1640,226,'#a83068','flat')):
    bld(a[0],a[1],556,a[2],a[3],3,4,a[4],9,.10,lit=5)

# ================================================================== the giant warehouse = the big memory
WX0,WX1,WB,WT=-14,575,424,86
Zw=G(300,WB)[1]; s.poly([(WX1,WT),(WX1,WB),P(G(WX1,WB)[0],0,Zw+40),P(G(WX1,WB)[0],(WB-WT)/(F/Zw),Zw+40)],'#4d22a8')
for k in range(3):
    a=WX0+k*(WX1-WX0)/3; b=a+(WX1-WX0)/3; m=(a+b)/2
    s.path(f'M{f1(a)} {WT+4}Q{f1(m)} {WT-96} {f1(b)} {WT+4}Z','#5a2bc0'); s.path(f'M{f1(a)} {WT+4}Q{f1(m)} {WT-96} {f1(b)} {WT+4}',stroke='#a87cff',sw=10); s.circle(m,WT-16,19,'#ffd98a'); s.path(f'M{f1(m)} {WT-35}V{WT+3}M{f1(m-19)} {WT-16}H{f1(m+19)}',stroke='#5a2bc0',sw=5)
s.rect(WX0,WT,WX1-WX0,WB-WT,s.grad('#8a50ec','#6f38d2',angle=20)); s.rect(WX0,WT-4,WX1-WX0,13,'#b48dff')
for k in range(1,12): s.rect(WX0+k*(WX1-WX0)/12-2,WT+9,4,WB-WT-9,'#6431c4')
# lit windows with shelves full of rolls
s.defs.append('<g id="stre1roll"><circle r="10" fill="#ffe9cf"/><path d="M0 0a2.5 2.5 0 0 1 4 2a5 5 0 0 1 -9 0a6.6 6.6 0 0 1 12 -4" fill="none" stroke="#e07f4c" stroke-width="2.4" stroke-linecap="round"/></g>')
for k in range(6):
    x=WX0+22+k*96; s.rect(x-5,223,88,82,'#4d22a8',r=6); s.rect(x,228,78,72,'#ffb04a',r=3)
    for j in range(3): s.rect(x,228+j*24+21,78,4,'#b0503f'); s.raw(''.join(f'<use href="#stre1roll" transform="translate({f1(x+10+i*19.4)} {228+j*24+11}) rotate({(i*77+j*40+k*31)%360}) scale(.93)"/>' for i in range(4)))
# gates
s.rect(WX0,WB-18,WX1-WX0,18,'#4d22a8')
for q in (jam,free):
    a,b=sorted(P(x,0,Zw)[0] for x,z in (offset(q,E_)[0],offset(q,-E_)[0])); s.rect(a-9,WB-82,b-a+18,82,'#c5a4ff',r=5); s.rect(a-2,WB-74,b-a+4,74,s.grad('#ffd46a','#ff9a4d'))
for x in (352,432,512): s.rect(x,WB-84,60,84,'#5a2bc0',r=4); s.path(''.join(f'M{x+6} {WB-72+j*14}h48' for j in range(5)),stroke='#7b48dd',sw=5)

# ================================================================== streets
strip(side(jam,-E_),side(free,E_),'#2aa58c')
for q,l,r in ((jam,WALK,.4),(free,.4,WALK)):
    band(q,E_+l,-(E_+r),'#ffd9a6'); band(q,E_+.14,-(E_+.14),'#ffb877'); band(q,E_,-E_,'#54204f')
    for a,b in ((E_-.30,E_-.46),(-E_+.46,-E_+.30)): band(q,a,b,'#a86a86')

r_=random.Random(5); near_=offset(free,E_+.9)[-60:]; far_=offset(jam,-E_-.9)[-60:]
for j in range(24):                                                # flowers on the green strip
    x=r_.uniform(-14,6); z0,z1=[min(q,key=lambda p: abs(p[0]-x))[1] for q in (near_,far_)]; a,b=P(x,0,z0+(z1-z0)*r_.random()); q=r_.choice(['#ffe14d','#ff9cba','#ffffff'])
    s.raw(f'<path d="M{f1(a-5)} {f1(b)}a5 3.6 0 1 0 10 0a5 3.6 0 1 0 -10 0Z" fill="{q}"/>')

# ================================================================== Chip's building: sizes
Yr,Zb=7.5,42; Zf=F*(H-Yr)/(862-VY)
wd=painted('FlashAttention',free,LB*.798+7.3,1.93,3.35,-1.18,'#fff4ea'); print('painted word',round(wd,1),'m')

# ================================================================== trees, houses, people
def sym(name,draw):
    n=len(s.out); draw(); s.defs.append(f'<g id="{name}">'+''.join(s.out[n:])+'</g>'); del s.out[n:]
def use(name,x,y,k=1,flip=False): s.raw(f'<use href="#{name}" transform="translate({f1(x)} {f1(y)}) scale({-k if flip else k:.3f} {k:.3f})"/>')
def tree_(col):
    def d():
        s.ellipse(14,0,34,7,'#b03f3c',opacity=.35); s.path('M-6 0L-4 -46H4L6 0Z','#7a2f4a'); s.path('M0 -34L16 -54',stroke='#7a2f4a',sw=5)
        s.circle(0,-74,36,col); s.circle(-22,-56,22,col); s.circle(23,-54,23,col)
        s.path('M12 -108A36 36 0 0 1 32 -58A23 23 0 0 1 20 -31.500Q2 -34 -8 -42C18 -46 30 -74 12 -108Z',darken(col,.22)); s.circle(-14,-86,8,lighten(col,.35)); s.circle(-26,-66,4.500,lighten(col,.35))
    return d
for q,col in (('a','#1fa58f'),('b','#ff6f97'),('c','#ffc53d'),('d','#178a8f')): sym('stre1tree'+q,tree_(col))
def person(name,skin,hair,top,legs,arm):
    def d():
        s.ellipse(5,0,15,4,'#8a2a4a',opacity=.35); s.path('M-5 -2V-26M5 -2V-26',stroke=legs,sw=8); s.rect(-11,-54,22,32,top,r=9); s.path('M3 -54a9 9 0 0 1 8 9V-31a9 9 0 0 1 -9 9Q6 -36 3 -54Z',darken(top,.22))
        s.path({'up':'M-9 -47Q-19 -52 -18 -68M9 -47Q19 -52 18 -68','one':'M-9 -47Q-18 -40 -15 -28M9 -47Q19 -52 18 -68','down':'M-9 -47Q-18 -40 -14 -28M9 -47Q18 -40 14 -28'}[arm],stroke=skin,sw=6)
        s.circle(0,-65,11,skin); s.path('M-12 -64C-13 -82 13 -82 12 -64C6 -70 -5 -71 -12 -64Z',hair)
    sym(name,d)
person('stre1pa','#8d5a3b','#2a1230','#24b6d9','#3a1a52','up'); person('stre1pb','#f1c19b','#7a3a1e','#ff5f96','#3a1a52','one'); person('stre1pc','#5c3a26','#1d1238','#ffe14d','#6a2fc4','up'); person('stre1pd','#e0a47c','#43204f','#8f4bea','#24505f','down')

ITEMS=[]                                                           # (depth, function): painted from far to near
def put(y,fn): ITEMS.append((G(0,y)[1],fn))
for x,y,k,q in ((24,470,.42,'a'),(66,476,.50,'d'),(112,470,.44,'b'),(612,440,.36,'d'),(640,436,.42,'a'),
                (262,556,.62,'b'),(318,546,.55,'a'),(392,560,.66,'d'),(448,552,.58,'c'),(508,566,.62,'a'),(250,640,.82,'a'),(12,668,.9,'d'),(22,806,.92,'b')): put(y,lambda x=x,y=y,k=k,q=q: use('stre1tree'+q,x,y,k))
for x,y,k,q in ((346,612,.62,'stre1pb'),(376,618,.60,'stre1pa'),(300,628,.66,'stre1pd')): put(y,lambda x=x,y=y,k=k,q=q: use(q,x,y,k))
put(596,lambda: bld(14,112,596,58,'#24a7c4',2,1,'gable',7,rc='#c8275a',lit=1))
put(626,lambda: bld(134,228,626,60,'#fff0d2',2,1,'gable',7,rc='#8f4bea',lit=1))
put(742,lambda: bld(-46,70,742,104,'#ff7f9d',2,2,'gable',6,rc='#1b8f92',lit=2))

# the jam's sign stands behind it
def sign(x,y,w,h,foot,fill,edge,legs=(.18,.82)):
    for q in legs: s.rect(x-w/2+w*q-5,y,10,foot-y,'#7a2f4a'); s.rect(x-w/2+w*q+1,y,4,foot-y,'#54204f')
    s.rect(x-w/2+6,y-h/2+9,w,h,NIGHT,r=16,opacity=.28); s.rect(x-w/2,y-h/2,w,h,edge,r=16); s.rect(x-w/2+7,y-h/2+7,w-14,h-14,fill,r=10)
def oldway(): sign(700,342,226,78,436,'#fff4ea','#c8275a'); s.label(700,343,'Old way',size=50,color=INK,weight=800)
put(438,oldway)

N=9; K=1.36; TL=7.4*K
HEAD,TAIL=7.7,7.2; print('gap between trucks',round((LA-HEAD-TAIL)/(N-1)-TL,1),'m')
trucks=[(along(jam,LA-HEAD-j*(LA-HEAD-TAIL)/(N-1)),j) for j in range(N)]+[(along(free,LB*.798),20)]
for (x,z,h),j in trucks: shadow(x,z,h,K)
for (x,z,h),j in trucks: ITEMS.append((z,lambda x=x,z=z,h=h,j=j: truck(x,z,h,K,seed=j*3+1,who=(0 if j==20 else (4,1,2,3,0,1,4,3,2)[j]),mood='happy' if j==20 else 'bored')))
for z,fn in sorted(ITEMS,key=lambda q:-q[0]): fn()

# ================================================================== the sign on the warehouse
s.rect(28,112,512,96,'#4d22a8',r=20); s.rect(22,104,512,96,'#ffe14d',r=20); s.path('M514 104a20 20 0 0 1 20 20V180a20 20 0 0 1 -20 20H42a20 20 0 0 1 -17 -9H506a18 18 0 0 0 18 -18V108Z','#eab32a'); s.rect(31,113,494,78,INK,r=13)
s.label(278,152,'Big slow memory',size=60,color='#ffe14d',weight=800)
s.prop('snail',470,66,86)

# ================================================================== Chip's building
def q3(pts,col): seal([P(*p) for p in pts],col)
def wallbox(X0,X1,Z0,Z1,Y0,Y1,front,top,left):
    q3([(X0,Y0,Z0),(X0,Y0,Z1),(X0,Y1,Z1),(X0,Y1,Z0)],left); q3([(X0,Y1,Z0),(X1,Y1,Z0),(X1,Y1,Z1),(X0,Y1,Z1)],top); q3([(X0,Y0,Z0),(X1,Y0,Z0),(X1,Y1,Z0),(X0,Y1,Z0)],front)
XR=46
q3([(BX0,0,Zf),(BX0,0,Zb),(BX0,Yr,Zb),(BX0,Yr,Zf)],'#1c9fbf')
for q in (jam,free):                                               # the two gates
    zc=[z for x,z in q if x<BX0][-1]; q3([(BX0,0,zc-3),(BX0,0,zc+3),(BX0,5.9,zc+3),(BX0,5.9,zc-3)],'#0e5f7d'); q3([(BX0,0,zc-2.4),(BX0,0,zc+2.4),(BX0,5.3,zc+2.4),(BX0,5.3,zc-2.4)],'#ffb04a')
q3([(BX0,Yr,Zf),(XR,Yr,Zf),(XR,Yr,Zb),(BX0,Yr,Zb)],'#ffd9a0')
for k in range(1,10): z=Zf+(Zb-Zf)*k/10; q3([(BX0,Yr,z-.07),(XR,Yr,z-.07),(XR,Yr,z+.07),(BX0,Yr,z+.07)],'#f2b877')
wallbox(BX0,XR,Zb-.6,Zb,Yr,Yr+1.0,'#f7c98d','#fff4ea','#1c9fbf')
q3([(BX0,Yr,Zf),(BX0,Yr,Zb),(BX0,Yr+1,Zb),(BX0,Yr+1,Zf)],'#35b8d6'); q3([(BX0,Yr+1,Zf),(BX0+.7,Yr+1,Zf),(BX0+.7,Yr+1,Zb),(BX0,Yr+1,Zb)],'#fff4ea')

X,Y=P(BX0,Yr+1,Zf); yc=P(0,Yr,Zf)[1]
s.rect(X,Y,1604-X,yc-Y+8,'#2fb3d2'); q3([(BX0,Yr+1,Zf),(XR,Yr+1,Zf),(XR,Yr+1,Zf+.6),(BX0,Yr+1,Zf+.6)],'#fff4ea'); s.rect(X,yc+4,1604-X,1004-yc,'#157f9e'); s.rect(X,yc+4,1604-X,12,'#0f6684')
for k,x in enumerate((1078,1254,1430)):                            # windows with awnings
    s.rect(x,906,128,100,'#0e5f7d',r=6); s.rect(x+8,914,112,92,s.grad('#ffe89a','#ffb04a')); s.rect(x+61,914,6,92,'#0e5f7d')
    for j in range(6): u=x-10+j*24.700; s.path(f'M{f1(u)} 884h24.7V918a12.3 12.3 0 0 1 -24.7 0Z','#ff5f8a' if j%2 else '#fff4ea')
    s.rect(x-10,880,148.200,9,'#c8275a',r=3)
s.prop('black-cat',1470,964,62)
s.prop('potted-plant',1166,966,58)
s.path('M1280 1006C1280 990 1296 983 1318 983C1340 983 1356 990 1356 1006Z','#8f4bea'); s.path('M1336 986C1350 990 1356 996 1356 1006H1338Z','#6a2fc4'); s.rect(1310,974,16,14,'#7a4a44',r=6); s.prop('child-medium-dark',1318,958,60)
for x in (1078,1254,1430): s.rect(x-5,991,138,16,'#fff4ea',r=3)        # sills

# ---- the big table: only a dashed outline, because it is never stored
g=160; tx,ty=846,42
s.rect(tx,ty,5*g,3*g,'#ffffff',opacity=.12)
s.path(''.join(f'M{tx+i*g} {ty}V{ty+3*g}' for i in range(5))+''.join(f'M{tx} {ty+j*g}H1604' for j in range(4)),stroke='#ffffff',sw=6,dash='17 15')
for i in range(5):
    for j in range(3):
        if j*5+i<13 and (i,j)!=(2,1): x,y=tx+(i+.5)*g-(16 if (i,j)==(0,2) else 0),ty+(j+.5)*g; s.path(f'M{f1(x-22)} {f1(y+1)}l15 17l29 -36',stroke='#ffffff',sw=11)
TX,TY=tx+3*g,ty+2*g; TM=TX+g/2                                     # the one real tile

# ---- shadows on the roof
CX,CY,CS=1128,510,316; k_=CS/200
s.ellipse(CX+24,CY+.825*CS+2,150,17,'#d99a62'); s.ellipse(TM+24,790,128,15,'#d99a62')
# ---- the desk, just big enough for one tile
WOOD,WOODd='#c9643c','#96402f'
s.line(TM+4,540,TM+22,768,'#7d3329',12)
s.poly([(TX+6,530),(TX+24,530),(TX+4,790),(TX-16,790)],WOOD); s.poly([(TX+17,530),(TX+24,530),(TX+4,790),(TX-3,790)],WOODd)
s.poly([(TX+g-24,530),(TX+g-6,530),(TX+g+16,790),(TX+g-4,790)],WOOD); s.poly([(TX+g-12,530),(TX+g-6,530),(TX+g+16,790),(TX+g+9,790)],WOODd)
s.rect(TX-8,694,g+16,13,WOODd,r=4); s.rect(TX-8,690,g+16,8,'#e88a58',r=4)
for i,q in enumerate(HEAT): x=TX+6+i*30.500; s.rect(x,664,24,28,q,r=4); s.rect(x+16,666,8,26,darken(q,.25),r=3); s.ellipse(x+12,665,12,4.500,lighten(q,.45))      # paint pots
for m,o in ((34,.38),(19,.70)): s.rect(TX-m,TY-m,g+2*m,g+2*m,'#fff2a0',r=16+m*.5,opacity=o)
s.rect(TX-7,TY-7,g+14,g+14,'#ffffff',r=12); s.rect(TX,TY,g,g,'#fff6dc',r=6)
done=13; m=9; u=(g-2*m)/5; SCORE=[0,2,4,1,3, 3,1,2,0,2, 2,0,1]          # which colour each finished score has
for n in range(25):
    x,y=TX+m+n%5*u+2,TY+m+n//5*u+2
    if n<done: col=HEAT[SCORE[n]]; s.rect(x,y,u-4,u-4,col,r=4); s.rect(x+4,y+4,9,4,lighten(col,.5),r=2)
    else: s.rect(x+1.500,y+1.500,u-7,u-7,'#fffdf4',r=4,stroke='#e0a87c',sw=3)
s.rect(TX-16,TY+g+4,g+32,20,'#e88a58',r=5); s.rect(TX-16,TY+g+15,g+32,9,WOODd,r=4)
s.rect(TM-90,560,190,92,NIGHT,r=14,opacity=.22); s.rect(TM-95,553,194,92,'#ffe14d',r=14); s.rect(TM-89,559,182,80,'none',r=9,stroke='#e0a21c',sw=4)
s.label(TM+3,600,'Tiny fast\nmemory',size=35,color=INK,weight=800,lh=1.04)

# ---- Chip paints the scores, sponge ready in the other hand
LEAN=3; lr=math.radians(LEAN); loc=lambda a,b:(CX+k_*(a*cos(lr)-b*sin(lr)),CY+k_*(a*sin(lr)+b*cos(lr)))
s.chip(CX,CY,CS,arms=False,mood='happy',look=(6,1),shadow=False,shoes='#8f4bea',rotate=LEAN)
with s.at(CX,CY,k_,LEAN-4):                                        # painter's cap
    s.path('M-78 -98C-112 -152 -10 -190 62 -160C116 -138 112 -104 74 -94C30 -84 -40 -84 -78 -98Z','#8f4bea'); s.path('M62 -160C116 -138 112 -104 74 -94C40 -86 6 -84 -24 -86C40 -96 82 -120 62 -160Z','#6a2fc4'); s.path('M-70 -126q18 -28 58 -36',stroke='#c9a2ff',sw=9); s.path('M4 -168q2 -14 12 -18',stroke='#6a2fc4',sw=9); s.rect(-74,-104,146,13,'#54209f',r=6)
nx,ny=TX+m+(done%5+.5)*u,TY+m+(done//5+.5)*u                      # the next score to paint
s.path(f'M{f1(nx-9)} {f1(ny-5)}q8 -7 17 -1q-14 4 -16 9q9 -4 16 -1',stroke='#ff5f96',sw=7)
BA=math.radians(143); bxx,byy=cos(BA),sin(BA)
s.arm(*loc(96,16),*loc(118,37),nx+100*bxx-4,ny+100*byy+4,CS)
with s.at(nx,ny,1,143):                                            # paintbrush, tip at 0,0, handle along +x
    s.path('M0 0C8 -11 22 -13 34 -11V11C22 13 8 11 0 0Z','#ff5f96'); s.path('M0 0C10 5 22 6 34 4V11C22 13 8 11 0 0Z','#d43f78'); s.rect(32,-11,24,22,'#dfe3f5',r=3); s.rect(32,3,24,8,'#a9aed0',r=3)
    s.path('M55 -9H120C146 -9 168 -5 176 0C168 5 146 9 120 9H55Z','#8f4bea'); s.path('M55 3H172C160 7 142 9 120 9H55Z','#6227b5')
hx,hy=nx+100*bxx,ny+100*byy
s.glove(hx,hy,CS); s.path(f'M{f1(hx-14)} {f1(hy-15)}q15 4 13 19M{f1(hx+1)} {f1(hy-21)}q14 6 11 21',stroke='#d9d3ee',sw=5)
lx,ly=940,640
s.arm(*loc(-96,18),*loc(-140,40),lx+4,ly+2,CS)
with s.at(lx-2,ly+26,1,-9):                                        # wet sponge
    s.rect(-58,-26,116,62,'#ffc93a',r=15); s.path('M58 0V21a15 15 0 0 1 -15 15H-43a15 15 0 0 1 -14 -10C-10 34 44 28 58 0Z','#eba01f'); s.path('M-58 10V-11a15 15 0 0 1 15 -15H43a15 15 0 0 1 15 15V-6Q0 2 -58 -4Z','#ffdf6e')
    for a,b,r in ((-38,12,6),(-14,20,4.500),(8,10,6.500),(33,17,5),(-24,-12,4),(20,-13,4.500),(43,-8,3.500)): s.ellipse(a,b,r,r*.8,'#c97a14')
    for a,b,r in ((-50,32,13),(-30,38,16),(-6,37,12),(14,40,15),(36,35,12)): s.circle(a,b,r,'#ffffff')
    for a,b,r in ((-30,38,16),(14,40,15)): s.path(f'M{a-r*.5} {b-r*.2}a{r*.6} {r*.6} 0 0 1 {r*.5} {-r*.4}',stroke='#bfeeff',sw=4)
s.glove(lx,ly,CS); s.path(f'M{lx-13} {ly+4}v14M{lx} {ly+7}v14M{lx+13} {ly+4}v13',stroke='#d9d3ee',sw=5)
for x,y,z in ((906,716,1),(948,734,.8),(976,712,.7)): s.path(f'M{x} {y}q{-10*z} {15*z} 0 {20*z}q{10*z} {-5*z} 0 {-20*z}Z','#ffffff')
# bucket for the sponge
with s.at(1560,742):
    s.ellipse(8,48,54,9,'#d99a62'); s.path('M-44 -38L-33 46Q0 54 33 46L44 -38Z','#8f4bea'); s.path('M14 -38H44L33 46Q22 50 6 50Q22 10 14 -38Z','#6a2fc4'); s.ellipse(0,-38,44,11,'#5a24ad'); s.path('M-42 -36C-60 -84 60 -84 42 -36',stroke='#5a2a4a',sw=5)
    for a,b,r in ((-26,-42,13),(-6,-48,16),(16,-44,14),(31,-39,9),(-12,-36,11),(6,-36,11)): s.circle(a,b,r,'#ffffff')
    s.path('M-14 -52a9 9 0 0 1 8 -6M12 -48a8 8 0 0 1 6 -5',stroke='#bfeeff',sw=4)

# ================================================================== life in the streets
def puff(x,y,k):
    for a,b,r in ((0,0,15),(-17,4,11),(15,5,10),(-32,8,7)): s.circle(x+a*k,y+b*k,r*k,'#fff0d8')
puff(140,806,.95); puff(104,772,.62)
def honk(x,y,k,rot):
    with s.at(x,y,k,rot): s.path('M-20 -4L-31 -24M0 -9V-32M20 -4L31 -24',stroke='#ffffff',sw=8)
honk(318,652,.86,-52); honk(574,556,.78,-24); honk(536,402,.55,0)
with s.at(774,650,1.02):                                           # this truck has been waiting for a while
    s.path('M-4 0V-9M6 0V-9',stroke='#d9682f',sw=3.5); s.path('M-15 -20L-39 -27L-35 -15L-14 -11Z','#1b7fb0'); s.path('M-17 -16C-16 -33 2 -31 7 -37C14 -46 30 -41 28 -29C26 -13 16 -7 2 -7C-9 -7 -18 -9 -17 -16Z','#24a7dc'); s.path('M-17 -16C-9 -9 14 -9 27 -23C24 -12 15 -7 2 -7C-9 -7 -18 -9 -17 -16Z','#1b7fb0')
    s.path('M-13 -20Q0 -30 11 -19Q0 -10 -13 -20Z','#0f5f92'); s.poly([(27,-33),(39,-28),(27,-24)],'#ffc53d'); s.circle(19,-32,3.6,NIGHT); s.circle(18,-33.500,1.200,'#ffffff')
# front corner: treetops and flowers
use('stre1treed',22,1010,1.55); use('stre1treec',112,1040,1.35); use('stre1treea',196,1068,1.2)
s.save('/home/user/sky-book/art/stanford-re-1.svg')
