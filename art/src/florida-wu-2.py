import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('florida-wu-2','lagoon',title='A ball machine that serves made-up notes',
  desc='On a sunny tennis court a giant violet machine with a friendly face, the big AI, fires typed pages from a horn over the net. On the other side Chip, a small yellow GPU character, leaps and swings a racket at the next page. A cabinet of real notes stands behind the machine, chained and locked. A doctor in the umpire\'s chair studies one page and wonders: human or AI?')
c=s.c; INK=c.ink; cos,sin,rad,pi=math.cos,math.sin,math.radians,math.pi
CORAL,GOLD,VIO=c.a,c.b,c.d; GOLDD='#dd981b'; CREAM='#fff6df'; WOOD,WOODD='#c98347','#8f5530'; MINT='#4fe3c6'

# ================================================================== helpers
def smooth(P,closed=False,k=1/6):
    """a soft curve through the points"""
    n=len(P); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        a=P[(i-1)%n] if closed or i>0 else P[0]; p=P[i]; q=P[(i+1)%n]; b=P[(i+2)%n] if closed or i+2<n else P[-1]
        d+=f'C{f1(p[0]+(q[0]-a[0])*k)} {f1(p[1]+(q[1]-a[1])*k)} {f1(q[0]-(b[0]-p[0])*k)} {f1(q[1]-(b[1]-p[1])*k)} {f1(q[0])} {f1(q[1])}'
    return d+('Z' if closed else '')
def polyd(P): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in P)+'Z'
@contextlib.contextmanager
def inside(d):
    """everything drawn in here is cut to the shape d (a path string or svg shapes)"""
    cp=s.clip(d if d[0]=='<' else f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')

# ================================================================== one-point perspective: X along the court, Y down from the eye, Z away from us
VX,VY,FLOOR=820,300,620
def P(X,Y,Z): return (VX+X/Z,VY+Y/Z)
def quad(pts,fill,**k): return s.poly([P(*p) for p in pts],fill,**k)
NETX,ZN,ZF=262,.93,2.62                      # the net runs away from us at X = NETX

# ================================================================== sky, clouds, palms, hedge
s.rect(-2,-2,1604,520,s.grad('#0a4d8c','#1187b4','#35c3c9','#b8f2d8'))
d=''
for i in range(20):
    a,b=2*pi*(i+.2)/20,2*pi*(i+.7)/20; d+=f'M-40 -60L{f1(-40+2200*cos(a))} {f1(-60+2200*sin(a))}L{f1(-40+2200*cos(b))} {f1(-60+2200*sin(b))}Z'
with inside('<rect x="-2" y="-2" width="1604" height="500"/>'): s.path(d,'#e9fff4',opacity=.12)
def cloud(x,y,Q,col='#ffffff',sh='#a9e6e4',k=1.0):
    """cumulus with a flat foot at y; puffs Q = (dx, height of centre, r); lit from the top left"""
    C=[(x+a*k,y-b*k,r*k) for a,b,r in Q]; un=''.join(f'<circle cx="{f1(a)}" cy="{f1(b)}" r="{f1(r)}"/>' for a,b,r in C); x0=min(a-r for a,b,r in C)-20; x1=max(a+r for a,b,r in C)+20; y0=min(b-r for a,b,r in C)-20
    with inside(f'<rect x="{f1(x0)}" y="{f1(y0)}" width="{f1(x1-x0)}" height="{f1(y-y0)}"/>'):
        with inside(un):
            s.rect(x0,y0,x1-x0,y-y0,sh); s.raw(f'<g fill="{col}">'+''.join(f'<circle cx="{f1(a-r*.16)}" cy="{f1(b-r*.20)}" r="{f1(r)}"/>' for a,b,r in C)+'</g>')
cloud(120,300,[(-120,22,44),(-60,52,62),(16,70,72),(88,40,56),(140,18,36)],col='#e9fbf6',sh='#93dcdc')
cloud(1450,262,[(-150,18,36),(-90,48,56),(-10,66,70),(70,46,60),(136,20,42)],col='#e9fbf6',sh='#93dcdc')
def palm(x,y,h,lean,tr,lf,lf2):
    tx,ty=x+lean*h,y-h; s.path(f'M{f1(x-h*.035)} {f1(y)}Q{f1(x+lean*h*.1-h*.03)} {f1(y-h*.6)} {f1(tx-h*.02)} {f1(ty)}H{f1(tx+h*.02)}Q{f1(x+lean*h*.1+h*.05)} {f1(y-h*.6)} {f1(x+h*.045)} {f1(y)}Z',tr)
    for i,(a,l) in enumerate(((-172,.46),(-140,.40),(-104,.33),(-62,.36),(-24,.44),(14,.46),(42,.36),(138,.36),(166,.44))):
        ax,ay=tx+cos(rad(a))*h*l,ty+sin(rad(a))*h*l*.62+h*.10; mx,my=(tx+ax)/2,(ty+ay)/2-h*.12; s.path(f'M{f1(tx)} {f1(ty)}Q{f1(mx)} {f1(my)} {f1(ax)} {f1(ay)}Q{f1(mx)} {f1(my+h*.11)} {f1(tx)} {f1(ty+h*.05)}Z',lf if i%2 else lf2)
for x,h,l in ((700,250,-.10),(1430,176,-.10),(1548,212,.10)): palm(x,350,h,l,'#1f7d72','#24a07f','#178a72')
d=''
for k in range(24): x=-20+k*72; d+=f'M{x-50} 420V{318+(k*37%23)}a50 46 0 0 1 100 0V420Z'
s.path(d,'#1b9476')
d=''
for k in range(24): x=16+k*72; d+=f'M{x-50} 420V{346+(k*29%19)}a50 40 0 0 1 100 0V420Z'
s.path(d,'#14806c')

# ================================================================== back wall, ground, court
ZW=3.15; wy0=VY+FLOOR/ZW
s.rect(-2,364,1604,wy0-364+2,'#0f6f9e'); s.rect(-2,364,1604,14,'#5fd0e0'); s.rect(-2,378,1604,8,'#0b5a85')
for x in range(40,1600,170): s.rect(x,386,8,wy0-386,'#0b5a85')
s.rect(-2,wy0-10,1604,14,'#0a4d74')
s.rect(-2,wy0,1604,1004-wy0,s.grad('#1fae9c','#17988c','#128a84'))
L=1000; XL,XR=NETX-L,NETX+L; Z0,Z1=.985,2.36; SV=545
quad([(XL,FLOOR,Z0),(XR,FLOOR,Z0),(XR,FLOOR,Z1),(XL,FLOOR,Z1)],s.grad('#ff9a6b','#ff8157','#f96f4c'))
def hline(X0,X1,Z,w=20): dz=w/FLOOR*Z*.5; quad([(X0-11,FLOOR,Z-dz),(X1+11,FLOOR,Z-dz),(X1+11,FLOOR,Z+dz),(X0-11,FLOOR,Z+dz)],'#ffffff')
def vline(X,Za,Zb,w=22): quad([(X-w/2,FLOOR,Za),(X+w/2,FLOOR,Za),(X+w/2,FLOOR,Zb),(X-w/2,FLOOR,Zb)],'#ffffff')
ZM=(Z0+Z1)/2
hline(XL,XR,Z0); hline(XL,XR,Z1,26); hline(XL,XR,Z0+.17,16); hline(XL,XR,Z1-.17,22); vline(XL,Z0-.016,Z1+.04); vline(XR,Z0,Z1+.04); vline(NETX-SV,Z0+.17,Z1-.17); vline(NETX+SV,Z0+.17,Z1-.17); hline(NETX-SV,NETX+SV,ZM,18)

# ================================================================== a typed page (every page looks the same: that is the point)
def sheet(x,y,w,rot=0,skew=0,bend=.10,sq=1,edge='#8fb9d6',lines=5,seed=0):
    """a page in flight; x,y centre, w width, bend = how much the wind bows it"""
    h=w*1.26*sq; r=random.Random(seed); S=lambda u,v: (u*w+skew*v*h, v*h-bend*w*(1-4*u*u)+bend*w*.5+.05*w*sin(pi*2*v)*u)
    N=8; T=[S(-.5+i/N,-.5) for i in range(N+1)]; B=[S(.5-i/N,.5) for i in range(N+1)]; o=polyd(T+[S(.5,-.25),S(.5,0),S(.5,.25)]+B+[S(-.5,.25),S(-.5,0),S(-.5,-.25)])
    with s.at(x,y,1,rot):
        with s.at(w*.035,w*.06): s.path(o,edge)
        s.path(o,'#ffffff')
        with inside(o): s.poly([S(.18,-.6),S(.6,-.6),S(.6,.6),S(.32,.6)],'#dfeef7')
        def word(a,b,v,col,t): A,M,E=S(a,v),S((a+b)/2,v),S(b,v); s.path(f'M{f1(A[0])} {f1(A[1])}Q{f1(2*M[0]-(A[0]+E[0])/2)} {f1(2*M[1]-(A[1]+E[1])/2)} {f1(E[0])} {f1(E[1])}',stroke=col,sw=round(t*w,1))
        word(-.36,.02,-.34,INK,.075)
        for j in range(lines):
            v=-.17+j*.58/lines; u=-.36
            while u<.30:
                L_=r.uniform(.14,.30); e=min(.36,u+L_)
                if j==lines-1 and u>-.05: break
                if e-u>.07: word(u,e,v,'#7d9cc4',.05)
                u=e+.09

# ================================================================== umpire's chair with a puzzled doctor, beyond the far post
UX,UY=952,556
def beam(x1,y1,x2,y2,w,col='#ffffff',sh='#a9cfe2'): s.line(x1+w*.35,y1,x2+w*.35,y2,sh,w); s.line(x1,y1,x2,y2,col,w*.8)
s.poly([(UX-60,UY-6),(UX+66,UY-6),(UX+170,UY+14),(UX-10,UY+16)],NIGHT,opacity=.2)
for sx in (-1,1): beam(UX+sx*38,UY-190,UX+sx*54,UY-22,9,'#cfe6f0','#8fbcd2')
s.rect(UX-56,UY-296,112,112,'#e2553f',r=16); s.rect(UX-56,UY-296,100,104,CORAL,r=16)                # back rest
for j in range(1,4): s.line(UX-47-j*5,UY-160+j*42,UX+47+j*5,UY-160+j*42,'#ffffff',8)
sk,sd,hr='#e0a47c','#c07f5a','#dfe6ee'
with s.at(UX-4,UY-322):                                  # the doctor, seated
    for sx in (-1,1): s.path(f'M{sx*20} 128Q{sx*30} 176 {sx*26} 210',stroke='#27407c' if sx<0 else '#1d3166',sw=27); s.path(f'M{sx*26-17} 226a17 15 0 0 1 34 0Z' if sx<0 else f'M{sx*26-17} 226a17 15 0 0 1 34 0Z','#5a2f1c')
    s.path('M-50 140C-56 80 -52 52 -20 44H20C52 52 58 80 52 140Z','#ffffff'); s.path('M20 44C52 52 58 80 52 140H18C34 110 32 70 20 44Z','#cfe0ea'); s.poly([(-15,44),(15,44),(0,84)],'#1fa8a0'); s.path('M-20 44L-6 92L0 82L-12 42ZM20 44L6 92L0 82L12 42Z','#dfeaf2')
    s.path('M-17 46Q-22 78 -4 92',stroke=INK,sw=4.5); s.path('M17 46Q20 70 12 88',stroke=INK,sw=4.5); s.circle(12,92,6,'#c9d6df',stroke=INK,sw=3.5)
    s.rect(-10,26,20,24,sd,r=8)
    with s.at(0,0,1,-7):
        s.path('M-41 4C-46 -44 46 -46 41 4C42 18 38 26 34 28L-34 28C-38 26 -42 18 -41 4Z',hr); s.path('M14 -34C44 -28 44 4 34 28L24 28Z','#b9c6d3')
        s.ellipse(-35,4,8,10,sk); s.ellipse(35,4,7,10,sd); s.ellipse(0,0,33,37,sk); s.path('M33 0A33 37 0 0 1 -14 33C14 28 26 0 22 -28Q33 -16 33 0Z',sd,opacity=.55)
        s.path('M-34 -6C-34 -44 34 -46 34 -6C28 -22 18 -27 6 -26C-8 -24 -26 -22 -34 -6Z',hr)
        for e in (-15,11): s.circle(e,0,11,'#ffffff',stroke='#1d3166',sw=3.6); s.circle(e-4,3,4.6,NIGHT)
        s.line(-4,-1,1,-1,'#1d3166',3.6); s.path('M-25 -16q8 -4 15 1M5 -20q9 -6 17 1',stroke='#8d9aa8',sw=5); s.path('M-15 15Q-3 9 11 15Q9 22 -2 20Q-13 22 -15 15Z',hr); s.path('M-7 25q7 -3 12 1',stroke='#8a3f35',sw=3.6)
s.rect(UX-66,UY-192,132,17,'#e2553f',r=7); s.rect(UX-66,UY-192,132,10,'#ff9a80',r=5)
for sx in (-1,1): beam(UX+sx*48,UY-180,UX+sx*70,UY,13); beam(UX+sx*62,UY-232,UX+sx*62,UY-186,9); s.rect(UX+sx*62-13,UY-242,28,13,'#ffffff',r=6)
sheet(UX-87,UY-240,64,rot=-10,bend=.04,seed=3,lines=4)     # the page under study
s.path(f'M{UX-44} {UY-258}Q{UX-52} {UY-200} {UX-40} {UY-196}Q{UX-52} {UY-192} {UX-62} {UY-205}',stroke='#bcd3e0',sw=25); s.path(f'M{UX-45} {UY-260}Q{UX-54} {UY-202} {UX-42} {UY-199}Q{UX-52} {UY-195} {UX-62} {UY-207}',stroke='#ffffff',sw=19); s.circle(UX-68,UY-210,11,sk); s.path(f'M{UX-70} {UY-212}l-11 -9',stroke=sk,sw=8)
s.path(f'M{UX+42} {UY-262}Q{UX+80} {UY-206} {UX+26} {UY-262}',stroke='#cfe0ea',sw=22); s.circle(UX+20,UY-277,10.5,sk); s.path(f'M{UX+14} {UY-280}l-6 -14',stroke=sk,sw=8)

# pages that have been practiced with, on Chip's side of the net
def floorsheet(X,Z,rot,w=150,h=188,seed=0):
    r=random.Random(seed); ca,sa=cos(rad(rot)),sin(rad(rot)); M=lambda u,v: P(X+u*w*ca-v*h*sa,FLOOR,Z-(u*w*sa+v*h*ca)/900)
    q=[M(-.5,-.5),M(.5,-.5),M(.5,.5),M(-.5,.5)]; s.poly([(x+6,y+7) for x,y in q],NIGHT,opacity=.25); s.poly(q,'#ffffff'); s.poly([M(.2,-.5),M(.5,-.5),M(.5,.5),M(.32,.5)],'#dfeef7')
    s.poly([M(-.36,-.40),M(.04,-.40),M(.04,-.32),M(-.36,-.32)],INK)
    for j in range(5):
        v=-.20+j*.12; u=-.36
        while u<.28:
            e=min(.36,u+r.uniform(.16,.32))
            if j==4 and u>0: break
            s.poly([M(u,v),M(e,v),M(e,v+.05),M(u,v+.05)],'#7d9cc4'); u=e+.07
for X,Z,ro,sd_ in ((600,1.70,16,51),(560,1.31,-22,52),(860,1.13,12,53),(412,1.045,14,55)): floorsheet(X,Z,ro,seed=sd_)

# ================================================================== the net: only made-up pages cross it
NH_=248
top=lambda Z,dy=0: P(NETX,FLOOR-NH_+dy,Z); bot=lambda Z: P(NETX,FLOOR,Z)
s.poly([bot(ZN),bot(ZF),(bot(ZF)[0]+36,bot(ZF)[1]),(bot(ZN)[0]+104,bot(ZN)[1]+4)],NIGHT,opacity=.16)
s.poly([top(ZN),top(ZF),bot(ZF),bot(ZN)],'#0c3f63',opacity=.42)
d=''; n=26
for k in range(1,n): Z=1/(1/ZN+(1/ZF-1/ZN)*k/n); (a,b),(e,f)=top(Z),bot(Z); d+=f'M{f1(a)} {f1(b)}L{f1(e)} {f1(f)}'
for k in range(1,9): (a,b),(e,f)=top(ZN,NH_*k/9),top(ZF,NH_*k/9); d+=f'M{f1(a)} {f1(b)}L{f1(e)} {f1(f)}'
s.path(d,stroke='#0a2f4f',sw=3.4,opacity=.85)
s.poly([top(ZN,NH_-9),top(ZF,NH_-9),bot(ZF),bot(ZN)],'#0a2f4f'); s.poly([top(ZN),top(ZF),top(ZF,38),top(ZN,38)],'#ffffff'); s.poly([top(ZN,28),top(ZF,28),top(ZF,38),top(ZN,38)],'#b9d6e6')
for Z,w in ((ZF,9),(ZN,24)):
    (a,b),(e,f)=top(Z,-14),bot(Z); s.ellipse(e+w*.6,f+2,w*1.5,w*.4,NIGHT,opacity=.25); s.rect(a-w/2,b,w,f-b,'#0a4d74',r=w*.3); s.rect(a-w/2,b,w*.4,f-b,'#2f8fc0',r=w*.2); s.circle(a,b,w*.62,GOLD)

# ================================================================== the big AI: a giant ball machine
MX0,MX1,MY0,MY1,DR=232,642,338,804,1.36
V,Vd,Vl,Vt='#7a4ff0','#5a34c8','#a98bff','#9a78ff'
bk=lambda x,y: (VX+(x-VX)/DR,VY+(y-VY)/DR)
def rr(x0,y0,x1,y1,r,n=8):
    Q=[]
    for cx,cy,a0 in ((x1-r,y0+r,-90),(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180)):
        for i in range(n+1): a=rad(a0+90*i/n); Q.append((cx+r*cos(a),cy+r*sin(a)))
    return Q
def hull(pts):
    pts=sorted(set(pts)); cr=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); out=[]
    for seq in (pts,pts[::-1]):
        h=[]
        for q in seq:
            while len(h)>1 and cr(h[-2],h[-1],q)<=0: h.pop()
            h.append(q)
        out+=h[:-1]
    return out
def box(x0,y0,x1,y1,r,face,side,topc,dr):
    """a rounded box in the court's perspective: front face, right side and top"""
    B=lambda x,y: (VX+(x-VX)/dr,VY+(y-VY)/dr); F=rr(x0,y0,x1,y1,r); G=[B(*q) for q in F]; H=polyd(hull(F+G)); s.path(H,side)
    with inside(H): s.poly([(x0-9,y0+r*.35),(x1-r*.3,y0+r*.3),B(x1-r*.3,y0+r*.3),(B(x1,y0)[0]-r*.2,B(x1,y0)[1]-30),(x0-20,B(x0,y0)[1]-30)],topc)
    s.path(polyd(F),face)
s.path('M300 846H770C850 842 880 800 830 764L700 700Z',NIGHT,opacity=.17)                     # shadow on the court
def wheel(x,y,r): s.ellipse(x+8,y+r*.95,r*1.05,r*.16,NIGHT,opacity=.3); s.circle(x+r*.14,y-2,r,'#140d33'); s.circle(x,y,r,'#2b2150'); s.circle(x,y,r*.62,GOLD); s.path(f'M{f1(x+r*.44)} {f1(y-r*.44)}A{f1(r*.62)} {f1(r*.62)} 0 0 1 {f1(x-r*.3)} {f1(y+r*.54)}Z',GOLDD); s.circle(x,y,r*.22,'#2b2150'); s.path(f'M{f1(x-r*.8)} {f1(y-r*.2)}A{f1(r*.82)} {f1(r*.82)} 0 0 1 {f1(x-r*.2)} {f1(y-r*.8)}',stroke='#6a5bb0',sw=r*.1)
s.raw('<g transform="translate(-18 0)">')
wheel(676,692,40); wheel(318,806,56); wheel(566,806,56)
# glass dome full of picture balls
DX,DY,DRR=446,190,158
s.circle(DX,DY,DRR,'#6fd3e6'); s.circle(DX-3,DY-4,DRR-9,'#c9f6f6')
dome=f'<circle cx="{DX}" cy="{DY}" r="{DRR-8}"/>'
R=random.Random(5); N=13; BR=36; Q=[[R.uniform(-70,70),R.uniform(-90,60)] for _ in range(N)]
for it in range(900):
    for q in Q: q[1]+=.9
    for a in range(N):
        for b in range(a):
            dx,dy=Q[a][0]-Q[b][0],Q[a][1]-Q[b][1]; L_=math.hypot(dx,dy) or .1
            if L_<2*BR+2: e=(2*BR+2-L_)/2; Q[a][0]+=dx/L_*e; Q[a][1]+=dy/L_*e; Q[b][0]-=dx/L_*e; Q[b][1]-=dy/L_*e
    for q in Q:
        L_=math.hypot(*q); m=DRR-10-BR
        if L_>m: q[0]*=m/L_; q[1]*=m/L_
IC=['pill','anatomical-heart','adhesive-bandage','thermometer','tooth','lungs','bone','drop-of-blood','microbe','eye','stethoscope','brain','syringe']; BC=['#ffffff','#fff0b8','#ffd23f','#d6fff0','#ff8d74','#fff0b8','#5fb4ff','#ffffff','#ffd23f','#d6fff0','#ffffff','#bfe6ff','#ffc2d6']
with inside(dome):
    for (x,y),ic,q in sorted(zip(Q,IC,BC),key=lambda z:z[0][1]):
        x+=DX; y+=DY; s.circle(x+3,y+4,BR,'#2f8fb0',opacity=.45); s.circle(x,y,BR,darken(q,.16)); s.circle(x-2.5,y-3,BR-4,q); s.prop(ic,x-1,y-1,45,rotate=R.uniform(-18,18))
s.path(f'M{DX-128} {DY-40}A134 134 0 0 1 {DX-44} {DY-126}',stroke='#ffffff',sw=15); s.circle(DX-20,DY-134,7.5,'#ffffff'); s.path(f'M{DX+132} {DY+20}A134 134 0 0 1 {DX+96} {DY+94}',stroke='#ffffff',sw=8,opacity=.6)
s.circle(DX,DY,DRR-3,'none',stroke='#eafffd',sw=6); s.rect(DX-34,DY-DRR-14,68,24,CORAL,r=10); s.rect(DX-34,DY-DRR-3,68,13,'#d9573f',r=6)
box(MX0,MY0,MX1,MY1,46,V,Vd,Vt,DR)
s.path(f'M{DX-128} 306Q{DX} 340 {DX+128} 306L{DX+142} 340Q{DX} 378 {DX-142} 340Z',GOLD); s.path(f'M{DX+40} 324Q{DX+88} 318 {DX+128} 306L{DX+142} 340Q{DX+100} 356 {DX+30} 360Q{DX+60} 345 {DX+40} 324Z',GOLDD)
with inside(polyd(rr(MX0,MY0,MX1,MY1,46))):
    s.path(f'M{MX1+4} 600C590 720 420 790 200 770V820H{MX1+4}Z',Vd,opacity=.55)
s.path(f'M{MX0+17} {MY0+110}V{MY0+54}a34 34 0 0 1 34 -34H{MX0+76}',stroke=Vl,sw=11)
# face
FX,FY=438,466
s.rect(FX-172,FY-92,344,184,'#4a28ae',r=74); s.rect(FX-164,FY-84,328,168,'#1a0f38',r=68); s.path(f'M{FX-138} {FY-10}a54 54 0 0 1 48 -54',stroke='#4b3a8c',sw=9)
for sx in (-1,1):
    ex=FX+sx*66; s.circle(ex,FY-14,44,'#ffffff'); s.circle(ex+13,FY-15,25,'#1d1238'); s.circle(ex+5,FY-24,8.5,'#ffffff'); s.circle(ex+20,FY-4,4.5,'#b9a7ff'); s.path(f'M{ex-39} {FY-35}A44.5 44.5 0 0 1 {ex+39} {FY-35}Q{ex} {FY-56} {ex-39} {FY-35}Z',V)
s.path(f'M{FX-42} {FY+36}Q{FX} {FY+78} {FX+42} {FY+36}Z',MINT,stroke=MINT,sw=10); 
for sx in (-1,1): s.ellipse(FX+sx*122,FY+30,17,10,'#ff7fae',opacity=.75)
# name plate, dials, key
s.rect(360,582,220,86,'#4a28ae',r=20); s.rect(356,576,220,86,GOLD,r=20); s.rect(364,584,204,70,'#fff3c4',r=14); s.label(466,620,'big AI',size=62,color=INK,weight=900)
for x,q,a in ((398,CORAL,-40),(478,MINT,35)):
    s.circle(x+3,730,34,'#4a28ae'); s.circle(x,725,33,'#fffaf0'); s.path(f'M{x-20} {736}A22 22 0 1 1 {x+20} {736}',stroke=q,sw=8); s.line(x,725,x+19*sin(rad(a)),725-19*cos(rad(a)),INK,6); s.circle(x,725,5.5,INK)
# the horn that throws the pages
HA=-52; HX0,HY0=652,424
with s.at(HX0,HY0,1,HA):
    s.ellipse(8,2,24,56,Vd); s.ellipse(0,0,24,56,'#8d68ff')
    H1='M0 -42C60 -40 100 -43 132 -55C162 -65 180 -78 192 -92C210 -56 210 56 192 92C180 78 162 65 132 55C100 43 60 40 0 42Z'
    s.path(H1,CORAL)
    with inside(H1): s.path('M-10 10C80 12 140 20 210 54V110H-10Z','#d9573f'); s.path('M12 -24C70 -24 120 -30 172 -58',stroke='#ffc0ae',sw=9)
    for x,w in ((40,43),(90,46)): s.path(f'M{x} {-w}Q{x+16} 0 {x} {w}',stroke=GOLD,sw=11)
    s.ellipse(192,0,32,95,GOLD); s.ellipse(195,0,25,83,'#5a1730')
MXC,MYC=HX0-18+195*cos(rad(HA)),HY0+195*sin(rad(HA))                 # centre of the horn's mouth
# a key on a hook: this AI has been allowed to read the real notes
s.circle(616,594,8,'#cfd8e6'); s.path('M616 596v16',stroke='#cfd8e6',sw=6)
with s.at(616,620,1,4):
    for dx,q in ((3,GOLDD),(0,GOLD)): s.circle(dx,14,17,'none',stroke=q,sw=10); s.line(dx,32,dx,92,q,10); s.path(f'M{dx} 72H{dx+18}M{dx} 88H{dx+14}',stroke=q,sw=9,cap='butt')
s.raw('</g>')

# ================================================================== the cabinet with the real notes
CX0,CX1,CY0,CY1=24,240,578,938; NAVY,NAVYD,NAVYL='#1f4f94','#143666','#4f8fd6'
s.poly([(30,944),(300,950),(420,880),(330,850)],NIGHT,opacity=.2)
for x in (46,218): s.rect(x-10,CY1-6,20,16,NAVYD,r=4)
box(CX0,CY0,CX1,CY1,14,NAVY,NAVYD,NAVYL,1.17)
s.path(f'M{CX0+9} {CY0+90}V{CY0+22}a12 12 0 0 1 12 -12H{CX0+80}',stroke='#8fbdf0',sw=6)
s.rect(38,592,188,56,'#143666',r=10); s.rect(38,590,188,54,'#fffaf0',r=10); s.label(132,617,'real notes',size=35,color=INK,weight=800)
GX,GY,GW,GH=42,660,180,262
s.rect(GX-6,GY-6,GW+12,GH+12,NAVYD,r=12); s.rect(GX,GY,GW,GH,'#7fc6de',r=8)
with inside(f'<rect x="{GX}" y="{GY}" width="{GW}" height="{GH}" rx="8"/>'):
    s.rect(GX,GY,GW,GH,'#4fa3c9')
    for j,y in enumerate((GY+122,GY+252)):
        for q,(dx,ro) in enumerate(((18,-7),(162,6),(58,3),(124,-4),(91,1))): sheet(GX+dx,y-52,80,rot=ro,bend=0,seed=20+j*5+q,lines=4,edge='#3f87ab')
        s.rect(GX,y,GW,14,NAVYL); s.rect(GX,y+9,GW,6,NAVYD)
    s.poly([(GX+20,GY),(GX+70,GY),(GX-30,GY+GH),(GX-80,GY+GH)],'#ffffff',opacity=.28); s.poly([(GX+150,GY),(GX+168,GY),(GX+70,GY+GH),(GX+52,GY+GH)],'#ffffff',opacity=.28)
def chain(x0,y0,x1,y1,n):
    a=math.degrees(math.atan2(y1-y0,x1-x0)); L_=math.hypot(x1-x0,y1-y0)
    for k in range(n):
        q=(k+.5)/n; x,y=x0+(x1-x0)*q,y0+(y1-y0)*q
        with s.at(x,y,1,a):
            if k%2: s.rect(-L_/n*.68,-3.5,L_/n*1.36,8,'#7f93ad',r=4)
            else: s.rect(-L_/n*.72,-10,L_/n*1.44,20,'none',r=10,stroke='#7f93ad',sw=7); s.rect(-L_/n*.72,-11.5,L_/n*1.44,20,'none',r=10,stroke='#dfe8f3',sw=5)
LX,LY=132,796
for x0,y0 in ((CX0+4,CY0+92),(CX1-4,CY0+92),(CX0+4,CY1-22),(CX1-4,CY1-22)): chain(x0,y0,LX,LY,9)
s.path(f'M{LX-34} {LY-26}V{LY-54}a34 34 0 0 1 68 0V{LY-26}',stroke='#8ea2bb',sw=19,cap='butt'); s.path(f'M{LX-36} {LY-26}V{LY-54}a34 34 0 0 1 68 0V{LY-26}',stroke='#e6edf6',sw=12,cap='butt')
s.rect(LX-62+4,LY-32+7,124,98,NIGHT,r=20,opacity=.35); s.rect(LX-62,LY-32,124,98,GOLD,r=20); s.path(f'M{LX+62} {LY-6}V{LY+46}a20 20 0 0 1 -20 20H{LX-42}a20 20 0 0 1 -18 -12C{LX} {LY+58} {LX+54} {LY+34} {LX+62} {LY-6}Z',GOLDD); s.path(f'M{LX-50} {LY}V{LY-8}a12 12 0 0 1 12 -12H{LX-18}',stroke='#fff2b0',sw=6)
s.label(LX,LY+18,'locked',size=36,color=INK,weight=900)

# ================================================================== the stream of made-up notes
B0,B1,B2,B3=(MXC+4,MYC-26),(850,46),(1140,2),(1270,280)
bez=lambda u:tuple((1-u)**3*a+3*(1-u)**2*u*b+3*(1-u)*u*u*e+u**3*f for a,b,e,f in zip(B0,B1,B2,B3))
for o,w,op in ((0,120,.13),(0,70,.13)): s.path(f'M{f1(B0[0])} {f1(B0[1])}C{B1[0]} {B1[1]} {B2[0]} {B2[1]} {B3[0]} {B3[1]}',stroke='#ffffff',sw=w,opacity=op)
for u,w,ro,sk_,be,sd_ in ((.01,70,24,.10,.10,31),(.165,76,-24,-.12,-.14,32),(.33,82,12,.14,.13,33),(.495,89,-11,-.10,-.13,34),(.655,97,17,.12,.13,35),(.82,105,31,-.10,-.11,36)):
    x,y=bez(u); sheet(x+(20 if u>.8 else 6 if u>.6 else 0),y-(17 if u>.8 else 0),w,rot=ro,skew=sk_,bend=be,seed=sd_)

# a few old tennis balls
def tball(x,y,r):
    s.ellipse(x+r*.35,y+r*.86,r*1.1,r*.3,NIGHT,opacity=.28); s.circle(x,y,r,'#c9e23a')
    with inside(f'<circle cx="{x}" cy="{y}" r="{r}"/>'): s.path(f'M{x+r} {y-r*.6}Q{x+r*.6} {y+r*.9} {x-r} {y+r*.7}V{y+r}H{x+r}Z','#9dbb22'); s.path(f'M{x-r*1.1} {y-r*.1}Q{x-r*.1} {y-r*.2} {x-r*.1} {y-r*1.1}M{x+r*1.1} {y+r*.1}Q{x+r*.1} {y+r*.2} {x+r*.1} {y+r*1.1}',stroke='#ffffff',sw=r*.16)
tball(424,908,27); tball(486,934,24); tball(872,898,25)

# ================================================================== Chip, the smaller AI, returns the next page
CX,CY,CS,LEAN=1420,604,216,-10; K=CS/200; COL=GOLD; ARM='#f4ab1b'
loc=lambda x,y: (CX+K*(x*cos(rad(LEAN))-y*sin(rad(LEAN))),CY+K*(x*sin(rad(LEAN))+y*cos(rad(LEAN))))
s.ellipse(1426,868,122,19,NIGHT,opacity=.28)
n=len(s.out); s.chip(CX,CY,CS,pose='run',mood='joy',color=COL,shoes=VIO,shadow=False,rotate=LEAN,arms=False,look=(-6,-5)); body=[e.replace(darken(COL,.25),'#f09a18') for e in s.out[n:]]; del s.out[n:]
s.out.append(body[0])                              # own legs for a leap: skip the kit's six leg shapes
def shoe(x,y,r):
    with s.at(x,y,1,r): s.path('M-30 4a26 24 0 0 1 50 0Z',VIO); s.rect(-33,1,56,9,'#4a28ae',r=4.5)
s.path('M-38 92Q-66 132 -104 128',stroke=ARM,sw=17); shoe(-112,138,14)
s.path('M38 92Q86 134 106 104',stroke=ARM,sw=17); shoe(118,96,-66)
s.out+=body[7:-1]
s.path('M-100 -58C-60 -72 60 -72 100 -58V-84C60 -98 -60 -98 -100 -84Z','#ffffff'); s.path('M-100 -66C-60 -80 60 -80 100 -66V-75C60 -89 -60 -89 -100 -75Z',CORAL)      # headband
s.path('M98 -76C118 -92 132 -96 150 -118C156 -92 134 -74 100 -66Z',CORAL); s.path('M98 -74C122 -80 142 -74 164 -86C150 -60 122 -54 96 -62Z','#d9573f'); s.circle(99,-69,8,CORAL)
s.out.append('</g>')
HAX,HAY=1307,556; RA=-112                         # racket hand, and the direction of the racket
sx,sy=loc(-96,20); s.path(f'M{f1(sx)} {f1(sy)}Q{f1(sx-62)} {f1(sy+8)} {HAX} {HAY}',stroke=ARM,sw=17*K)
sx,sy=loc(96,20); hx2,hy2=1558,552; s.path(f'M{f1(sx)} {f1(sy)}Q{f1(sx+56)} {f1(sy+14)} {hx2} {hy2}',stroke=ARM,sw=17*K); s.glove(hx2,hy2,CS)
with s.at(HAX,HAY,1,RA):
    s.line(-34,0,58,0,'#0c2050',19); s.line(-34,-4,50,-4,'#3f63b8',5); s.path('M56 0L98 -30M56 0L98 30',stroke='#d9573f',sw=11)
    s.ellipse(166,0,84,64,'#d9f6ff',opacity=.42); d=''
    for q in range(-5,6): h=60*math.sqrt(max(0,1-(q*14/82)**2)); d+=f'M{166+q*14} {f1(-h)}V{f1(h)}'
    for q in range(-4,5): h=80*math.sqrt(max(0,1-(q*13/62)**2)); d+=f'M{f1(166-h)} {q*13}H{f1(166+h)}'
    s.path(d,stroke='#ffffff',sw=3.2); s.raw(f'<ellipse cx="168" cy="3" rx="84" ry="64" fill="none" stroke="#c4472f" stroke-width="15"/><ellipse cx="166" cy="0" rx="84" ry="64" fill="none" stroke="{CORAL}" stroke-width="13"/>'); s.path('M108 -44A84 64 0 0 1 176 -64',stroke='#ffd0bf',sw=5)
s.glove(HAX,HAY,CS)
x,y=B3; sheet(x-1,y+6,116,rot=-24,skew=.08,bend=-.12,seed=37)
for a in range(-120,30,30): s.line(x-10+92*cos(rad(a)),y+10+88*sin(rad(a)),x-10+120*cos(rad(a)),y+10+116*sin(rad(a)),GOLD,9)

# ================================================================== words
for x,y,r in ((992,216,6),(1008,206,9.5)): s.circle(x+3,y+4,r,NIGHT,opacity=.22); s.circle(x,y,r,'#ffffff')
s.speech(1088,254,'Human or AI?',tail=(0,1),size=35,maxw=130,pad=20,color=INK)
s.tag(1420,58,'made-up notes',fill='#ffffff',size=40,color=INK)
s.tag(1452,936,'smaller AI',fill='#ffffff',size=42,color=INK)
s.save('/home/user/sky-book/art/florida-wu-2.svg')
