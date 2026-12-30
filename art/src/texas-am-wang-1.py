import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import numpy as np
# NeuS: every point in space knows its distance to the object. The colored shells in the sky and in the rock are true distance lines of this
# mountain's outline, one step apart; the beads sit where the camera's straight line of sight crosses them.
s=Scene('texas-am-wang-1','sunflower',title='Counting down to zero at the surface of a mountain',
  desc='A camera on a cliff sends a straight line of sight to a snowy mountain that is cut open to show the golden rock inside. Beads on the line count down, plus two, plus one, zero, minus one. The big bright zero sits on the surface, where Chip, dressed as a climber, plants a flag.')
c=s.c; INK=c.ink; rad=math.radians
DEEP='#d12a55'; RASP,GREEN,VIOLET,GOLD,CREAM='#e8446a','#1fa67a','#7a53e0','#ffc933','#fffbe6'
R=random.Random(4)

# ================================================================== the mountain's outline
LEFT=[(380,1180),(446,1012),(490,934),(516,902),(556,836),(598,786),(622,764),(660,702),(698,652),(740,606),(774,562),(806,530),(830,512),(872,494),(930,478),(992,457),(1014,402),(1026,345),(1046,290),(1066,240),(1084,188),(1108,150),(1130,98),(1162,46)]
RIDGE=[(1162,46),(1178,120),(1208,186),(1214,258),(1248,328),(1258,420),(1292,498),(1300,600),(1338,694),(1350,812),(1392,912),(1424,1180)]
FLANK=[(1162,46),(1194,98),(1226,124),(1262,192),(1304,230),(1340,300),(1394,352),(1424,412),(1474,464),(1510,542),(1562,602),(1598,672),(1664,764),(1780,1180)]
CUT=LEFT+RIDGE[1:]; SIL=LEFT+FLANK[1:]; Z=np.array((830.,512.)); D=150           # Z = where the line of sight meets the surface; D = one step of distance

# ================================================================== true distance to an outline, and lines of equal distance
G=4; X0,Y0=-220,-220; nx,ny=int(2040/G)+1,int(1440/G)+1; gx,gy=np.meshgrid(X0+np.arange(nx)*G,Y0+np.arange(ny)*G)
def blur(f,n):
    for _ in range(n):
        f=np.pad(f,1,mode='edge'); f=(f[:-2,1:-1]+2*f[1:-1,1:-1]+f[2:,1:-1])/4; f=np.pad(f,1,mode='edge'); f=(f[1:-1,:-2]+2*f[1:-1,1:-1]+f[1:-1,2:])/4
    return f
def sdf(poly):
    d=np.full(gx.shape,1e9); ins=np.zeros(gx.shape,bool); n=len(poly)
    for i in range(n):
        (ax,ay),(bx,by)=poly[i],poly[(i+1)%n]; ex,ey=bx-ax,by-ay; t=np.clip(((gx-ax)*ex+(gy-ay)*ey)/(ex*ex+ey*ey),0,1); d=np.minimum(d,np.hypot(gx-ax-t*ex,gy-ay-t*ey))
        ins^=((ay>gy)!=(by>gy))&(gx<(bx-ax)*(gy-ay)/(by-ay+1e-12)+ax)
    return np.where(ins,-d,d)
SEG={1:'LT',2:'TR',3:'LR',4:'RB',5:'LTRB',6:'TB',7:'LB',8:'BL',9:'BT',10:'TRBL',11:'BR',12:'RL',13:'RT',14:'TL'}
def trace(f,lev=0.):
    b=f>=lev; k=b[:-1,:-1]*1+b[:-1,1:]*2+b[1:,1:]*4+b[1:,:-1]*8; ys,xs=np.nonzero((k>0)&(k<15)); nxt={}
    for y,x in zip(ys.tolist(),xs.tolist()):
        E={'T':(0,y,x),'R':(1,y,x+1),'B':(0,y+1,x),'L':(1,y,x)}; q=SEG[int(k[y,x])]
        for i in range(0,len(q),2): nxt[E[q[i]]]=E[q[i+1]]
    def pt(e):
        k_,y,x=e; a=f[y,x]; d=(f[y,x+1] if k_==0 else f[y+1,x])-a; t=(lev-a)/d if d else .5; return (x+t,y) if k_==0 else (x,y+t)
    out=[]
    while nxt:
        s0,e=nxt.popitem(); L=[pt(s0)]
        while e!=s0: L.append(pt(e)); e=nxt.pop(e,s0)
        out.append(np.array(L))
    return out
def rdp(P,tol):
    n=len(P)
    if n<5: return P
    i1=int(np.argmax(((P-P[0])**2).sum(1))); keep={0,i1}; st=[(0,i1),(i1,n)]; Q=np.vstack([P,P[:1]])
    while st:
        a,b=st.pop()
        if b-a<2: continue
        A,d=Q[a],Q[b]-Q[a]; L=math.hypot(*d); R_=Q[a+1:b]-A; h=np.abs(R_[:,0]*d[1]-R_[:,1]*d[0])/L if L>1e-9 else np.hypot(R_[:,0],R_[:,1]); j=int(np.argmax(h))
        if h[j]>tol: m=a+1+j; keep.add(m); st+=[(a,m),(m,b)]
    return P[sorted(i for i in keep if i<n)]
def smooth(P_,closed=True):
    """round curve that follows the points"""
    P_=[tuple(q) for q in P_]; m=lambda a,b: ((a[0]+b[0])/2,(a[1]+b[1])/2)
    if closed: a=m(P_[-1],P_[0]); return f'M{f1(a[0])} {f1(a[1])}'+''.join(f'Q{f1(q[0])} {f1(q[1])} {f1(m(q,r)[0])} {f1(m(q,r)[1])}' for q,r in zip(P_,P_[1:]+P_[:1]))+'Z'
    return f'M{f1(P_[0][0])} {f1(P_[0][1])}'+''.join(f'Q{f1(q[0])} {f1(q[1])} {f1(m(q,r)[0])} {f1(m(q,r)[1])}' for q,r in zip(P_[1:-1],P_[2:]))+f'L{f1(P_[-1][0])} {f1(P_[-1][1])}'
def level(F,v,tol=2.2):
    """outline of all points whose distance is at most v"""
    g=np.full((ny+2,nx+2),-1e5); g[1:-1,1:-1]=v-F; return ''.join(smooth([(X0+(a-1)*G,Y0+(b-1)*G) for a,b in rdp(L,tol/G)]) for L in trace(g))
FS,FC=sdf(SIL),sdf([(100,2600)]+CUT+[(1600,2600)]); FSb,FCb=blur(FS,30),blur(FC,10)
L0=np.array((318.,346.)); U=(Z-L0)/np.hypot(*(Z-L0)); TILT=math.degrees(math.atan2(U[1],U[0]))                    # lens and direction of sight
def cross(F,v,t0,t1):
    for t in np.arange(t0,t1,.5):
        p=Z+U*t; i,j=(p[1]-Y0)/G,(p[0]-X0)/G
        if F[int(round(i)),int(round(j))]<=v: return p
B={2:cross(FSb,2*D,-520,0),1:cross(FSb,D,-320,0),-1:cross(FCb,-D,60,400)}; print({k:tuple(np.round(p)) for k,p in B.items()},'tilt',round(TILT,1))

# ================================================================== sky: shells of equal distance around the mountain
s.rect(-2,-2,1604,1004,s.grad('#0f57a3','#1a72c2'))
for v,q in ((3,'#1c86d1'),(2,'#46a9ea'),(1,'#93d8ff')):
    p=level(FSb,v*D); s.path(p,q)
    if v==1: s.path(level(FSb,.55*D),'#d3f0ff'); s.path(level(FSb,.26*D),'#fff3b8')
    s.path(p,stroke='#ffffff',sw=22,opacity=.22); s.path(p,stroke='#fff7cf',sw=8)
def puff(x,y,w,col='#ffffff',sh='#cfe6fb'):
    """soft cloud with a flat base and a shaded underside"""
    u=w/10; d=f'M{f1(x-4.6*u)} {f1(y)}a{f1(1.45*u)} {f1(1.45*u)} 0 0 1 {f1(.1*u)} {f1(-2.7*u)}a{f1(2.2*u)} {f1(2.2*u)} 0 0 1 {f1(3.4*u)} {f1(-1.5*u)}a{f1(2.5*u)} {f1(2.5*u)} 0 0 1 {f1(4.2*u)} {f1(1.1*u)}a{f1(1.55*u)} {f1(1.55*u)} 0 0 1 {f1(1.6*u)} {f1(3.1*u)}Z'
    s.path(d,col); q=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{q}">'); s.path(f'M{f1(x-7*u)} {f1(y-.7*u)}C{f1(x-3*u)} {f1(y-1.5*u)} {f1(x+1*u)} {f1(y-.7*u)} {f1(x+7*u)} {f1(y-2.1*u)}V{f1(y+u)}H{f1(x-7*u)}Z',sh); s.raw('</g>')
puff(306,134,246); puff(64,92,136,'#dcefff','#b4d6f5')

# ================================================================== the mountain
def pts(L): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in L)
def lerp(P_,Q_,t): return tuple(a+(b-a)*t for a,b in zip(P_,Q_))
def along(L,t):
    """point at fraction t of the height of a side line"""
    y=46+(1180-46)*t
    for (x0,y0),(x1,y1) in zip(L,L[1:]):
        if y0<=y<=y1: return (x0+(x1-x0)*(y-y0)/((y1-y0) or 1),y)
    return L[-1]
# right flank: violet rock in the shade, snow on top and in the gullies
s.poly(SIL,'#8468c0')
def F_(t_,f): return lerp(along(RIDGE,t_),along(FLANK,t_),f)
def plane(L,q): s.poly([F_(a,b) for a,b in L],q)
plane([(0,0),(.12,.42),(.24,.36),(.36,.52),(.50,.44),(.64,.56),(.80,.48),(1,.60),(1,1),(0,1)],'#6b50a8')
plane([(.10,1),(.20,.74),(.32,.84),(.46,.72),(.60,.86),(.78,.76),(1,.90),(1,1)],'#573f92')
plane([(.30,0),(.40,.20),(.52,.12),(.66,.26),(.82,.16),(1,.28),(1,0)],'#9c82d6')
for L,q in (([(0,0),(.18,0),(.30,.10),(.26,.20),(.40,.30),(.30,.34),(.24,.30),(.33,.50),(.22,.46),(.17,.52),(.27,.74),(.17,.70),(.13,.78),(.22,1),(0,1)],'#e6edff'),
    ([(0,.55),(.10,.60),(.17,.70),(.13,.78),(.22,1),(0,1)],'#c2cff6'),
    ([(.34,.02),(.46,.10),(.60,.06),(.72,.13),(.58,.17),(.47,.20),(.40,.13)],'#e6edff'),([(.36,.42),(.48,.36),(.62,.42),(.74,.38),(.60,.50),(.50,.52),(.42,.50)],'#cfdafa'),
    ([(.34,.80),(.46,.88),(.58,.82),(.70,.90),(.56,.94),(.44,.97)],'#b9c7f2'),([(.66,.24),(.78,.20),(.92,.28),(1,.24),(1,.34),(.86,.36),(.76,.30)],'#e6edff'),([(.68,.64),(.80,.58),(.94,.66),(.84,.74),(.76,.70)],'#c2cff6')): plane(L,q)
s.path(pts(FLANK[:-1]),stroke='#ffffff',sw=9)
# the cut face: rock in shells, like an onion
cp=s.clip(f'<path d="{pts(CUT)}Z"/>'); s.raw(f'<g clip-path="{cp}">')
s.poly(CUT,'#ffcf45'); s.path(level(FCb,-D),'#f5a127'); s.path(level(FCb,-2*D),'#d9731c')
KEEP=[(1068,694,112,52),(1066,589,72,72),(842,838,70,70),(968,934,108,62),(744,912,74,66),(1180,330,30,26),(1228,560,32,28),(1118,430,26,22),(1300,700,28,24),(760,700,28,24),(1150,800,28,24),(1118,900,30,26),(664,806,28,24),(1208,890,62,110),(1152,940,50,70)]      # places that the rock pattern leaves free
free=lambda x,y: all(((x-a)/u)**2+((y-b)/v)**2>1 for a,b,u,v in KEEP)
def strata(v,q,w,on,off,seed):
    """broken lines that run along the shells, like layers in rock"""
    g=np.full((ny+2,nx+2),-1e5); g[1:-1,1:-1]=v*D-FCb; r=random.Random(seed); d=''
    for L in trace(g):
        P_=[(X0+(a-1)*G,Y0+(b-1)*G) for a,b in L]; i=int(np.argmax([y for _,y in P_])); P_=P_[i:]+P_[:i]; k=0; step=G*.9
        while k<len(P_)-4:
            n=int(r.uniform(*on)/step); e=P_[k:k+n]; k+=n+int(r.uniform(*off)/step)
            if len(e)>6 and all(free(*q_) for q_ in e[::3]+e[-1:]) and min(y for _,y in e)<1000: d+=smooth(e[::6]+e[-1:],False)
    s.path(d,stroke=q,sw=w)
strata(-.36,'#f4b62a',6,(50,170),(26,44),1); strata(-.68,'#efab22',7,(60,190),(28,46),2); strata(-1.34,'#e58d17',6,(40,120),(26,40),3); strata(-1.68,'#e08413',7,(50,140),(28,46),4); strata(-2.36,'#c76516',6,(40,90),(26,40),5)
for v in (-1,-2): p=level(FCb,v*D); s.path(p,stroke='#fff3c0',sw=20,opacity=.30); s.path(p,stroke='#fff3c0',sw=7)
s.raw('</g>')
# snow lying on the rock: thick on the shelf, broken by bare streaks
def normal(P_,i):
    a,b=P_[max(0,i-1)],P_[min(len(P_)-1,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); return -dy/L,dx/L
def dense(L,st=14):
    out=[]
    for a,b in zip(L,L[1:]):
        n=max(1,int(math.hypot(b[0]-a[0],b[1]-a[1])/st)); out+=[lerp(a,b,i/n) for i in range(n)]
    return out+[L[-1]]
def snow(L,widths,q='#ffffff',sh='#b7cbf0',off=(5,9)):
    """a soft snow layer along an outline; widths = thickness at evenly spaced places"""
    P_=dense(L,10); n=len(P_); m=len(widths); inner=[]
    for k,wd in enumerate(widths):
        i=int(round(k*(n-1)/(m-1))); a,b=P_[max(0,i-4)],P_[min(n-1,i+4)]; dx,dy=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dy); inner.append((P_[i][0]-dy/l*wd,P_[i][1]+dx/l*wd))
    for dx,dy,col in ((*off,sh),(0,0,q)): e=[(x+dx,y+dy) for x,y in inner[::-1]]; s.path(pts(P_)+smooth(e,False).replace('M','L',1)+'Z',col)
snow(LEFT[:19],[20,34,16,30,14,4,3,24,15,34,18,36,16,28,3,5,30,18,42,26,40,22,44,20,30,8,18,10,24,16])
for dx,dy,q in ((4,9,'#b7cbf0'),(0,0,'#ffffff')):
    e=[(1212+dx,262+dy),(1199+dx,268+dy),(1188+dx,236+dy),(1172+dx,214+dy),(1160+dx,262+dy),(1144+dx,262+dy),(1134+dx,216+dy),(1116+dx,212+dy),(1106+dx,252+dy),(1090+dx,262+dy),(1078+dx,240+dy),(1066,250)]
    s.path(pts(LEFT[18:]+RIDGE[1:4])+smooth(e,False).replace('M','L',1)+'Z',q)

# ================================================================== the rock near the surface has a pattern; fossils deeper down
def stone(x,y,r,q,seed=0):
    g=random.Random(f'{x}{y}{seed}'); P_=[(x+r*g.uniform(.75,1.1)*math.cos(a),y+r*.7*g.uniform(.75,1.1)*math.sin(a)) for a in [k*math.pi/3.5 for k in range(7)]]; s.poly(P_,q,stroke=q,sw=5); s.path(f'M{f1(x-r*.5)} {f1(y-r*.2)}Q{f1(x-r*.2)} {f1(y-r*.5)} {f1(x+r*.3)} {f1(y-r*.4)}',stroke=lighten(q,.35),sw=3.5)

# fossils and crystals in the rock
def ammonite(x,y,r,q='#ffd98c',d='#c97a1c'):
    s.circle(x+3,y+5,r,d); s.circle(x,y,r,q)
    for i in range(22): a_=i*2*math.pi/22; s.line(x+r*.66*math.cos(a_),y+r*.66*math.sin(a_),x+r*.96*math.cos(a_+.16),y+r*.96*math.sin(a_+.16),d,4)
    P_=[(x+(r*.66)*(1-k/54)*math.cos(k*.24),y+(r*.66)*(1-k/54)*math.sin(k*.24)) for k in range(52)]; s.path(smooth(P_,False),stroke=d,sw=6)
ammonite(842,838,46)
def fish(x,y,k,rot,q='#ffcf80',d='#a8500f'):
    with s.at(x,y,k,rot):
        for dx,dy,col in ((3,5,d),(0,0,q)):
            s.raw(f'<g transform="translate({dx} {dy})">'); s.path('M-92 0C-86 -30 -56 -38 -34 -24C-26 -10 -26 10 -34 24C-56 38 -86 30 -92 0Z',col); s.path('M-34 0H74',stroke=col,sw=8); s.path('M70 0L104 -30L96 0L104 30Z',col)
            for i in range(7): h=30-i*3.4; s.path(f'M{-18+i*13} 0Q{-12+i*13} {-h*.6:.1f} {-4+i*13} {-h:.1f}M{-18+i*13} 0Q{-12+i*13} {h*.6:.1f} {-4+i*13} {h:.1f}',stroke=col,sw=5)
            s.raw('</g>')
        s.circle(-66,-7,8,d); s.path('M-90 8Q-76 12 -70 6',stroke=d,sw=4)
fish(966,935,.82,-14)
def crystal(x,y,k,cols):
    with s.at(x,y,k):
        for dx,h,w,rot,q in ((-26,62,22,-28,cols[0]),(28,56,20,30,cols[1]),(0,88,28,2,cols[0]),(-46,34,16,-48,cols[1]),(46,32,14,50,cols[0])):
            with s.at(dx*.5,0,1,rot): s.poly([(-w/2,0),(-w/2,-h),(0,-h-w*.7),(w/2,-h),(w/2,0)],q); s.poly([(0,0),(0,-h-w*.7),(w/2,-h),(w/2,0)],darken(q,.25)); s.poly([(-w/2,-h),(0,-h-w*.7),(-w*.1,-h+4)],lighten(q,.5))
s.path('M690 950Q704 928 726 934Q742 922 760 934Q786 928 800 950Q746 964 690 950Z','#c97a1c'); crystal(744,942,.86,('#9a78f0','#ff8fa8'))
for x,y,r_,q in ((1180,330,15,'#efb02a'),(1228,560,17,'#efb02a'),(1118,430,11,'#f2b833'),(664,806,14,'#efb02a'),(1300,700,14,'#efb02a'),(760,700,13,'#f0b42e'),(1150,800,13,'#e58a14'),(1118,900,16,'#e58a14')): stone(x,y,r_,q)

# ================================================================== a camera, built in 3D and seen a little from the front and above
def hull(P_):
    P_=sorted(set((round(x,2),round(y,2)) for x,y in P_)); cr=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); out=[]
    for seq in (P_,P_[::-1]):
        h=[]
        for q in seq:
            while len(h)>1 and cr(h[-2],h[-1],q)<=0: h.pop()
            h.append(q)
        out+=h[:-1]
    return out
GL=[1.72+i*.05 for i in range(13)]
def camera(x,y,k=1,tilt=0,body=RASP,flip=False,strap=True,yaw=30,pitch=12):
    """x,y = middle of the front lens; the lens looks along +x before tilting"""
    a,e=rad(yaw),rad(pitch); F0=(math.cos(a),math.sin(a)*math.sin(e)); W0=(-math.sin(a),math.cos(a)*math.sin(e)); H0=(0,-math.cos(e)); fix=math.degrees(math.atan2(F0[1],F0[0]))
    p=lambda f,w,u: (F0[0]*f+W0[0]*w+H0[0]*u,F0[1]*f+W0[1]*w+H0[1]*u); ox,oy=p(128,0,0)
    dk=darken(body,.26); lt=lighten(body,.12)
    def ring(f,r,n=90): return [p(f,r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n)) for i in range(n)]
    def tube(f0,f1_,r0,r1,q): s.poly(hull(ring(f0,r0)+ring(f1_,r1)),q); s.poly([p(f0,r0*math.cos(t),r0*math.sin(t)) for t in GL]+[p(f1_,r1*math.cos(t),r1*math.sin(t)) for t in GL[::-1]],lighten(q,.38))
    def box(f0,f1_,w0,w1,u0,u1,side,front,top):
        s.poly([p(f0,w1,u0),p(f1_,w1,u0),p(f1_,w1,u1),p(f0,w1,u1)],side,stroke=side,sw=7); s.poly([p(f1_,w0,u0),p(f1_,w1,u0),p(f1_,w1,u1),p(f1_,w0,u1)],front,stroke=front,sw=7); s.poly([p(f0,w0,u1),p(f0,w1,u1),p(f1_,w1,u1),p(f1_,w0,u1)],top,stroke=top,sw=7)
    with s.at(x,y,k,tilt*(-1 if flip else 1)-(0),flip):
        with s.at(0,0,1,-fix):
            with s.at(-ox,-oy):
                if strap: q0,q1=p(0,126,34),p(0,-126,34); s.path(f'M{f1(q0[0])} {f1(q0[1])}C{f1(q0[0]-120)} {f1(q0[1]+60)} {f1(q0[0]-86)} {f1(q0[1]+190)} {f1(q0[0]-34)} {f1(q0[1]+206)}',stroke='#43230c',sw=13); s.path(f'M{f1(q0[0])} {f1(q0[1])}C{f1(q0[0]-120)} {f1(q0[1]+60)} {f1(q0[0]-86)} {f1(q0[1]+190)} {f1(q0[0]-34)} {f1(q0[1]+206)}',stroke='#ffc933',sw=5)
                box(-46,46,-122,122,-78,48,lt,dk,lt); box(-46,46,-122,122,48,76,'#fff6df','#dccdb0','#ffffff')
                box(-30,40,-44,44,78,112,'#fff6df','#dccdb0','#ffffff')
                for w,r,q in ((84,20,RASP if body!=RASP else GOLD),(-82,25,'#8d7fd6')):
                    b0=[p(24*math.cos(t)*r/24,w+r*math.sin(t),78) for t in [i*math.pi/12 for i in range(24)]]; b1=[(X,Y-13) for X,Y in b0]; s.poly(hull(b0+b1),darken(q,.3)); s.poly(b1,q)
                s.poly([p(47,58,50),p(47,104,50),p(47,104,72),p(47,58,72)],'#2b2150'); s.poly([p(47,62,54),p(47,82,54),p(47,82,68),p(47,62,68)],'#8ee3ff')
                tube(46,66,82,82,'#e9ddc4'); tube(66,112,68,68,'#33246e'); tube(112,130,76,76,'#ffc933' if body!=GOLD else VIOLET); s.poly(ring(130,76),'#fff0b8'); s.poly(ring(130,66),'#1d1238'); s.poly(ring(129,56),'#2b3fa8'); s.poly(ring(128,42),'#2f8fe0'); s.poly(ring(127,24),'#8ee3ff')
                s.poly([p(130,60*math.cos(t),60*math.sin(t)) for t in [1.75+i*.09 for i in range(12)]]+[p(130,44*math.cos(t),44*math.sin(t)) for t in [1.75+i*.09 for i in range(12)]][::-1],'#ffffff',opacity=.9)

# ================================================================== balloon with a second camera
def balloon(x,y,r):
    s.path(f'M{x-r*.30} {y+r*1.02}L{x-r*.20} {y+r*1.72}M{x+r*.30} {y+r*1.02}L{x+r*.20} {y+r*1.72}M{x} {y+r}V{y+r*1.7}',stroke='#6b4a34',sw=4)
    b=lambda f: f'M{f1(x)} {f1(y-r)}C{f1(x+r*1.34*f)} {f1(y-r)} {f1(x+r*1.28*f)} {f1(y+r*.36)} {f1(x+r*.34*f)} {f1(y+r*1.12)}'
    def gore(f0,f1_,q): s.path(b(f1_)+f'L{f1(x+r*.34*f0)} {f1(y+r*1.12)}C{f1(x+r*1.28*f0)} {f1(y+r*.36)} {f1(x+r*1.34*f0)} {f1(y-r)} {f1(x)} {f1(y-r)}Z',q)
    E=[-1,-.72,-.40,-.05,.32,.66,1]; Q=['#ffffff',RASP,GOLD,'#ffffff',darken(RASP,.10),darken(GOLD,.16)]
    for i in range(6): gore(E[i],E[i+1],Q[i])
    s.path(f'M{f1(x+r*.62)} {f1(y-r*.72)}C{f1(x+r*1.28)} {f1(y-r*.3)} {f1(x+r*.96)} {f1(y+r*.5)} {f1(x+r*.34)} {f1(y+r*1.12)}H{f1(x+r*.05)}C{f1(x+r*.7)} {f1(y+r*.5)} {f1(x+r*.96)} {f1(y-r*.1)} {f1(x+r*.62)} {f1(y-r*.72)}Z','#6b1742',opacity=.22)
    s.path(f'M{f1(x-r*.72)} {f1(y-r*.12)}Q{f1(x-r*.7)} {f1(y-r*.56)} {f1(x-r*.36)} {f1(y-r*.78)}',stroke='#ffffff',sw=8,opacity=.85)
    s.path(f'M{f1(x-r*.34)} {f1(y+r*1.10)}H{f1(x+r*.34)}V{f1(y+r*1.2)}H{f1(x-r*.34)}Z','#7a53e0')
    s.rect(x-r*.26,y+r*1.62,r*.52,r*.42,'#c98a4a',r=7); s.rect(x+r*.08,y+r*1.62,r*.18,r*.42,'#a0652e',r=7); s.rect(x-r*.30,y+r*1.58,r*.60,r*.10,'#7a4a20',r=5)
balloon(1462,118,92); camera(1398,286,.30,-24,GREEN,flip=True,strap=False)

# ================================================================== sea of clouds between the cliff and the mountain
puff(478,1010,330,'#eaf5ff','#c3def8'); puff(600,1022,190,'#ffffff','#d5e8fb')

# ================================================================== the cliff with the first camera
CL=[(-10,566),(70,556),(176,566),(268,556),(336,582),(352,632),(334,690),(364,752),(350,820),(386,892),(398,1010),(-10,1010)]
s.poly(CL,'#6b4fb0'); s.poly([(268,556),(336,582),(352,632),(334,690),(364,752),(350,820),(386,892),(398,1010),(300,1010),(284,900),(306,812),(270,720),(288,640)],'#4d3590'); s.poly([(-10,566),(70,556),(120,640),(84,740),(110,860),(60,1010),(-10,1010)],'#8468c8')
s.poly([(120,640),(176,566),(268,556),(288,640),(270,720),(190,700)],'#7a5dc0')
for dx,dy,q in ((4,9,'#b7cbf0'),(0,0,'#ffffff')): s.path(smooth([(-20+dx,556),(60,542),(176,556),(268,542),(346,574),(352,604+dy),(326,600+dy),(306,622+dy),(280,596+dy),(246,606+dy),(222,634+dy),(196,600+dy),(150,604+dy),(118,628+dy),(92,598+dy),(48,606+dy),(20,636+dy),(-20,612+dy)]),q)
for P_ in ([(344,742),(364,752),(360,772),(352,768),(346,776),(338,762),(330,758)],[(362,876),(386,892),(387,914),(376,906),(368,914),(360,898),(350,894)]): s.path(smooth(P_),'#b7cbf0'); s.path(smooth([(x,y-4) for x,y in P_]),'#ffffff')
s.path('M126 896L150 926L142 962M150 926L176 940M236 640L228 668',stroke='#543b99',sw=5)
# photos of the mountain, taken from different spots, hang on a rope
def snap(x,y,w,rot,flip,dot,sky_):
    h=w*1.14
    with s.at(x,y,1,rot):
        s.rect(-w/2+7,9,w,h,'#2e1c66',r=7,opacity=.45); s.rect(-w/2,0,w,h,'#ffffff',r=7); s.rect(w/2-8,4,8,h-4,'#d9d3ee',r=3); a_=w-24; b_=h-44; cp=s.clip(f'<rect x="{f1(-a_/2)}" y="12" width="{f1(a_)}" height="{f1(b_)}" rx="4"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(-a_/2,12,a_,b_,sky_)
        with s.at(0,12+b_,1,0,flip):
            g=b_*.86; s.poly([(-a_*.62,4),(-a_*.30,-g*.52),(-a_*.20,-g*.58),(a_*.02,-g),(a_*.62,4)],'#8468c0'); s.poly([(a_*.02,-g),(a_*.62,4),(a_*.10,4),(a_*.16,-g*.46),(a_*.04,-g*.62)],'#5d459c')
            s.path(f'M{f1(-a_*.30)} {f1(-g*.52)}L{f1(-a_*.20)} {f1(-g*.58)}L{f1(a_*.02)} {f1(-g)}L{f1(a_*.27)} {f1(-g*.58)}Q{f1(a_*.20)} {f1(-g*.50)} {f1(a_*.15)} {f1(-g*.62)}Q{f1(a_*.09)} {f1(-g*.46)} {f1(a_*.02)} {f1(-g*.60)}Q{f1(-a_*.05)} {f1(-g*.42)} {f1(-a_*.12)} {f1(-g*.48)}Q{f1(-a_*.20)} {f1(-g*.36)} {f1(-a_*.30)} {f1(-g*.52)}Z','#ffffff')
        s.raw('</g>')
        if dot: s.circle(-a_*.235,12+b_*.505,12,'#ffffff'); s.circle(-a_*.235,12+b_*.505,8.5,DEEP)
        s.rect(-6,-15,12,31,GOLD,r=4); s.rect(1,-15,5,31,'#d9901c',r=2)
s.path('M-10 676Q160 742 318 692',stroke='#2e1c66',sw=10,opacity=.5); s.path('M-10 670Q160 736 316 686',stroke='#fff0d0',sw=6); s.circle(320,689,11,'#2e1c66',opacity=.6); s.circle(316,685,10,GOLD); s.circle(313,682,3.5,'#ffffff')
snap(86,702,150,-4,False,True,'#7cd0ff'); snap(252,704,132,5,True,False,'#a6e3d6')
# tripod, then the camera
s.ellipse(196,582,122,12,'#b7cbf0')
for w,q in ((15,'#43230c'),(6,'#ffc933')): s.path('M52 300C16 372 34 508 120 512C214 516 262 470 268 408',stroke=q,sw=w)
for x0,x1,y1 in ((196,112,590),(206,300,584),(200,212,606)):
    s.line(x0,436,x1,y1,'#5a2d12',17); s.line(x0-2,436,x1-2,y1-2,'#c9742c',9); m=lerp((x0,436),(x1,y1),.52); s.circle(*m,10,'#ffc933')
s.rect(170,410,60,34,'#43230c',r=8)
camera(*L0,1.24,TILT,strap=False)

# ================================================================== the line of sight and its beads
E_=Z+U*352
for r_,o in ((136,.38),(109,.62)): s.circle(*Z,r_,'#fffbe4',opacity=o)
s.line(*(L0+U*6),*E_,'#4a1a5e',17); s.line(*(L0+U*6),*Z,'#ffe14d',8); s.line(*(Z+U*70),*E_,'#ffe14d',8,dash='20 16')
def bead(p_,r,q,text,size,col,rim):
    x,y=p_; s.circle(x+4,y+7,r+2,'#3b1030',opacity=.28); s.circle(x,y,r+5,rim); s.circle(x,y,r,q); s.path(f'M{f1(x+r*.94)} {f1(y-r*.34)}A{r} {r} 0 0 1 {f1(x-r*.80)} {f1(y+r*.60)}A{f1(r*1.35)} {f1(r*1.35)} 0 0 0 {f1(x+r*.94)} {f1(y-r*.34)}Z',darken(q,.16)); s.path(f'M{f1(x-r*.70)} {f1(y-r*.22)}A{f1(r*.74)} {f1(r*.74)} 0 0 1 {f1(x-r*.18)} {f1(y-r*.72)}',stroke='#ffffff',sw=r*.12)
    s.label(x,y,text,size=size,color=col,weight=900)
# ================================================================== the flag at zero
FX,FY=776,96
s.line(824,440,FX-2,FY-8,'#5a2d12',15); s.line(822,440,FX-4,FY-8,'#d98a3a',7); s.circle(FX-4,FY-14,13,GOLD)
s.path(f'M{FX} {FY}C700 60 610 134 508 100L548 168L514 238C616 262 706 194 {FX+17} 226Z',DEEP)
s.path('M640 113C612 119 560 116 508 100L548 168L514 238C566 250 616 236 656 224C634 190 630 150 640 113Z',darken(DEEP,.16)); s.path('M762 98C716 80 676 92 652 106',stroke='#ff8fa8',sw=7)
with s.at(662,164,1,1.5): s.label(0,0,'surface',size=62,color='#ffffff',weight=800)

# ================================================================== Chip the climber
QX,QY,QS=968,300,204; k=QS/200; ARM=darken(VIOLET,.12)
def boot(x,y,rot=0,d=-1):
    with s.at(x,y,k,rot,d>0):
        for v in (-22,-8,6,18): s.poly([(v-5,8),(v+5,8),(v,20)],'#3b2a5e')
        s.path('M-32 4C-34 -14 -18 -20 -8 -22L-8 -36H18V4Z','#ff8a2a'); s.path('M4 -36H18V4H-6C8 -4 6 -20 4 -36Z','#d9661a'); s.rect(-34,2,54,9,'#3b2a5e',r=4); s.rect(-11,-42,32,11,'#fff0d0',r=5)
s.path(f'M{QX-34*k:.0f} {QY+94*k:.0f}Q{QX-46*k:.0f} {QY+122*k:.0f} 936 446',stroke=ARM,sw=17*k); s.path(f'M{QX+34*k:.0f} {QY+94*k:.0f}Q{QX+52*k:.0f} {QY+112*k:.0f} 1000 424',stroke=ARM,sw=17*k)
boot(934,464,-12); boot(1004,438,-16)
# ice axe hooked into the snow above
AX_,AY_=1062,192
s.path(f'M{QX+92*k:.0f} {QY+20:.0f}C{QX+150*k:.0f} {QY+6:.0f} {QX+146*k:.0f} {QY-64:.0f} {AX_} {AY_}',stroke=ARM,sw=17*k)
HX_,HY_=803,292
s.path(f'M{QX-92*k:.0f} {QY+20:.0f}C{QX-122*k:.0f} {QY+76:.0f} {HX_+2} {HY_+72} {HX_} {HY_}',stroke=ARM,sw=17*k)
n=len(s.out); s.chip(QX,QY,QS,pose='stand',mood='joy',color=VIOLET,shadow=False,arms=False,look=(-3,1)); seg=s.out[n:]; del s.out[n:]; s.out+=seg[:1]+seg[7:]        # the kit's legs are replaced by the ones above
with s.at(QX,QY,k):
    s.path('M-98 76H98L95 90H-95Z','#43230c'); s.line(-94,79,94,79,GOLD,4); s.rect(-14,72,28,22,GOLD,r=5); s.rect(-7,78,14,10,'#43230c',r=2)
    for r_,q in ((26,RASP),(19,'#ff8fa8'),(12,RASP)): s.raw(f'<ellipse cx="70" cy="116" rx="{r_*.8:.1f}" ry="{r_*1.1:.1f}" fill="none" stroke="{q}" stroke-width="6"/>')
    s.rect(62,84,16,17,'#dfe6f5',r=5)
    # helmet with headlamp
    s.path('M-88 -84C-92 -176 92 -176 88 -84Q0 -64 -88 -84Z',GREEN); s.path('M26 -149C66 -138 90 -118 88 -84Q70 -79 51 -77C56 -110 46 -134 26 -149Z',darken(GREEN,.22)); s.path('M-70 -104C-66 -128 -48 -142 -28 -148',stroke='#8ff0c8',sw=9)
    for x0 in (-30,2,34): s.path(f'M{x0} -140q4 12 2 24',stroke=darken(GREEN,.42),sw=9)
    s.path('M-96 -90Q0 -70 96 -90V-78Q0 -58 -96 -78Z',GOLD); s.rect(-19,-104,38,30,'#43230c',r=9); s.circle(0,-89,12,'#fff7cf'); s.circle(-3,-92,4,'#ffffff')
# glove on the flagpole
s.glove(HX_,HY_,QS)
with s.at(AX_,AY_,1,22):
    s.line(0,44,0,-92,'#43230c',13); s.line(-2,44,-2,-92,'#6fd8e8',6); s.path('M-34 -84L-30 -104H8C34 -104 52 -92 64 -66C44 -82 26 -86 8 -86H-22Z','#eef3ff'); s.path('M8 -95C32 -95 50 -86 64 -66C44 -82 26 -86 8 -86H-22L-24 -92Z','#a9b8de')
s.glove(AX_,AY_,QS)

# ================================================================== the beads; zero is the biggest and brightest
bead(B[2],41,'#eaf7ff','+2',44,INK,'#4a1a5e'); bead(B[1],50,'#d6efff','+1',54,INK,'#4a1a5e'); bead(B[-1],50,'#6b3fa0','−1',54,'#ffffff','#fff3c0')
bead(Z,82,DEEP,'0',128,'#ffffff','#ffffff')
s.label(1068,694,'inside',size=54,color=INK,weight=800)

# ================================================================== foreground: pines, and an ibex with a third camera
def pine(x,y,h,q='#1c9a70'):
    s.ellipse(x+h*.05,y,h*.26,h*.045,'#a9c0ec'); s.rect(x-h*.04,y-h*.18,h*.08,h*.19,'#6b3a1a')
    for a_,b_,w in ((.12,.50,.52),(.34,.74,.42),(.58,1.,.30)):
        W=h*w/2; s.poly([(x-W,y-h*a_),(x,y-h*b_),(x+W,y-h*a_)],q); s.poly([(x,y-h*b_),(x+W,y-h*a_),(x+W*.12,y-h*a_)],darken(q,.26)); H_=h*(b_-a_)
        s.path(f'M{f1(x)} {f1(y-h*b_)}L{f1(x-W*.52)} {f1(y-h*b_+H_*.52)}Q{f1(x-W*.30)} {f1(y-h*b_+H_*.40)} {f1(x-W*.16)} {f1(y-h*b_+H_*.60)}Q{f1(x+W*.02)} {f1(y-h*b_+H_*.38)} {f1(x+W*.18)} {f1(y-h*b_+H_*.56)}Q{f1(x+W*.36)} {f1(y-h*b_+H_*.40)} {f1(x+W*.52)} {f1(y-h*b_+H_*.52)}Z','#f4f9ff')
pine(1592,930,250,'#15805e'); pine(1206,990,190); pine(1152,1000,120,'#15805e')
s.path('M1070 1006C1140 966 1240 962 1330 920C1420 884 1510 892 1604 916V1006Z','#b7cbf0'); s.path('M1092 1006C1160 976 1250 972 1340 930C1426 896 1510 904 1604 928V1006Z','#f4f9ff')
def ibex(x,y,k):
    fur,dk,lt='#b8693a','#8a4522','#f3d0a2'
    with s.at(x,y,k):
        s.ellipse(6,112,112,12,'#a9c0ec')
        for X_,q in ((-24,dk),(46,dk)): s.path(f'M{X_} 14L{X_+2} 94',stroke=q,sw=18); s.rect(X_-8,98,20,12,'#3b1c0e',r=3)
        s.path('M84 -40Q112 -54 108 -26',stroke=dk,sw=12)
        s.path('M-72 -34C-52 -60 44 -66 84 -42C108 -26 106 14 86 32C54 46 -32 48 -62 28C-84 10 -86 -16 -72 -34Z',fur); s.path('M84 -42C108 -26 106 14 86 32C54 46 -32 48 -62 28C-10 34 66 26 78 -4C84 -18 86 -30 84 -42Z',dk)
        s.path('M-50 32Q14 44 66 34Q20 56 -50 32Z',lt)
        s.path('M-52 6L-58 94',stroke=fur,sw=20); s.rect(-70,98,23,12,'#3b1c0e',r=3); s.path('M60 -10C92 2 90 40 78 60L76 94',stroke=fur,sw=22); s.rect(65,98,23,12,'#3b1c0e',r=3)
        s.path('M-80 16C-98 -16 -112 -50 -110 -84L-66 -98C-62 -72 -50 -54 -26 -50C-24 -20 -44 20 -80 16Z',fur); s.path('M-66 -98C-62 -72 -50 -54 -26 -50C-26 -28 -36 -10 -50 2C-50 -34 -74 -58 -78 -94Z',dk)
        s.path('M-84 -116C-60 -200 10 -196 42 -132C8 -170 -50 -164 -62 -108Z','#5c3a28')
        s.path('M-104 -116C-96 -214 -2 -228 48 -146C2 -190 -70 -178 -80 -110Z','#7a5138')
        for i in range(7): u_=i/7; a_=lerp((-92,-128),(20,-172),u_); s.path(f'M{f1(-97+u_*118)} {f1(-138-math.sin(u_*2.6)*66+u_*16)}l{f1(15-u_*4)} {f1(10+u_*8)}',stroke='#3b2114',sw=5)
        s.path('M-72 -108Q-40 -122 -34 -100Q-52 -90 -76 -96Z',fur); s.path('M-68 -105Q-48 -112 -42 -101Q-54 -96 -70 -99Z','#f0a88c')
        s.path('M-84 -122C-66 -106 -70 -80 -92 -72L-140 -58C-158 -56 -164 -74 -152 -84L-116 -116C-106 -126 -94 -130 -84 -122Z',fur); s.path('M-152 -84L-138 -96C-126 -88 -122 -72 -126 -62L-140 -58C-158 -56 -164 -74 -152 -84Z',lt); s.path('M-122 -64C-122 -44 -114 -32 -108 -22C-104 -38 -100 -54 -100 -70Z',lt)
        s.ellipse(-108,-98,6.5,8,NIGHT); s.circle(-110,-101,2.6,'#ffffff'); s.path('M-156 -76l7 3',stroke='#6b3a1a',sw=4); s.path('M-148 -64q10 2 18 -5',stroke='#6b3a1a',sw=4)
        for w,q in ((9,'#43230c'),(4,GOLD)): s.path('M-44 -46C-64 -8 -84 10 -98 14',stroke=q,sw=w)
        s.path('M-104 -40C-112 -16 -110 2 -106 12',stroke='#43230c',sw=7)
    camera(x-150*k,y+34*k,.36*k,10,VIOLET,flip=True,strap=False)
ibex(1440,808,.98)
s.save('/home/user/sky-book/art/texas-am-wang-1.svg')
