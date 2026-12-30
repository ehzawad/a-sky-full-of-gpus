import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import re
s=Scene('texas-am-ji-1','sunflower',title='A pattern-finder that reaches through three moments at once',desc='Seven tall film boards stand one behind the other across a red running track in front of a sunflower field. Each board shows the same two relay runners a moment later, so the baton passes from hand to hand. Chip, in a sports cap, holds a pole with a glowing see-through box that cuts through the three middle boards where the hands meet.')
c=s.c
ROSE,ROSEL,ROSED='#e8446a','#ff6f8f','#b32a58'; GLOW='#fff04a'
def lerp(a,b,t): return a+(b-a)*t
NUM=re.compile(r'(-?[\d.]+)[ ,]+(-?[\d.]+)')

# ------------------------------------------------------------------ camera: a low view from the left front, true perspective
CX,CY,CZ,YAW,F,X0,HY=0,0,0,0,0,0,0
S,W,H=312,400,480                 # gap between boards (time), board width, board height
def camera(D,ang,left,right,hy,eye):
    global CX,CY,CZ,YAW,F,X0,HY
    a=math.radians(ang); CX,CY,CZ=3*S-D*math.sin(a),eye,W/2-D*math.cos(a); YAW=a; F,X0,HY=1000,0,hy
    l,r=P(0,0,W)[0],P(6*S,0,0)[0]; F*=(right-left)/(r-l); X0=left-P(0,0,W)[0]
def P(X,Y,Z):
    a,b,q=X-CX,Y-CY,Z-CZ; d=a*math.sin(YAW)+q*math.cos(YAW); return (X0+F*(a*math.cos(YAW)-q*math.sin(YAW))/d, HY-F*b/d)
def scale(X,Z): return F/((X-CX)*math.sin(YAW)+(Z-CZ)*math.cos(YAW))
camera(4000,47,26,1556,548,176)

class Bd:
    """a board: draws shapes given in board units (a to the right, b up) in perspective"""
    def __init__(b,X): b.X=X; b.k=scale(X,W/2)
    def fn(b,u,v): return P(b.X,v,W-u)
    def path(b,d,fill='none',stroke=None,sw=0,opacity=None,dash=None):
        s.path(NUM.sub(lambda g:'%s %s'%tuple(map(f1,b.fn(float(g.group(1)),float(g.group(2))))),d),fill,stroke,f1(sw*b.k),opacity=opacity,dash=dash)
    def poly(b,pts,fill,opacity=None): b.path('M'+'L'.join(f'{x:.2f} {y:.2f}' for x,y in pts)+'Z',fill,opacity=opacity)
    def rect(b,x0,y0,x1,y1,fill,opacity=None): b.poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],fill,opacity)
    def oval(b,x,y,rx,ry,fill,rot=0,opacity=None):
        k=.5523; q,z=math.cos(math.radians(rot)),math.sin(math.radians(rot)); p=lambda u,v:f'{x+u*rx*q-v*ry*z:.2f} {y+u*rx*z+v*ry*q:.2f}'
        b.path(f'M{p(1,0)}C{p(1,k)} {p(k,1)} {p(0,1)}C{p(-k,1)} {p(-1,k)} {p(-1,0)}C{p(-1,-k)} {p(-k,-1)} {p(0,-1)}C{p(k,-1)} {p(1,-k)} {p(1,0)}Z',fill,opacity=opacity)
    def limb(b,p,q,r1,r2,fill):
        """tapered limb with round ends (true curves)"""
        L=math.hypot(q[0]-p[0],q[1]-p[1]) or 1; u,v=(q[0]-p[0])/L,(q[1]-p[1])/L; k=.5523
        A=lambda o,r,f,n:f'{o[0]+r*(f*u-n*v):.2f} {o[1]+r*(f*v+n*u):.2f}'
        b.path(f'M{A(p,r1,0,1)}C{A(p,r1,-k,1)} {A(p,r1,-1,k)} {A(p,r1,-1,0)}C{A(p,r1,-1,-k)} {A(p,r1,-k,-1)} {A(p,r1,0,-1)}L{A(q,r2,0,-1)}C{A(q,r2,k,-1)} {A(q,r2,1,-k)} {A(q,r2,1,0)}C{A(q,r2,1,k)} {A(q,r2,k,1)} {A(q,r2,0,1)}Z',fill)
    def limb2(b,p,m,q,r1,r2,r3,base,lit,z=3.6):
        """two segments: a dark body, and a lighter plane toward the light (top left)"""
        b.limb(p,m,r1,r2,base); b.limb(m,q,r2,r3,base); A=lambda v:(v[0]-2.6,v[1]+2.2); b.limb(A(p),A(m),r1-z,r2-z,lit); b.limb(A(m),A(q),r2-z,r3-z*.8,lit)

# ------------------------------------------------------------------ the two runners: a jointed figure and a stride cycle
GAIT=[(0,30,14),(.14,4,20),(.30,-32,10),(.44,-26,70),(.58,10,112),(.72,52,104),(.86,56,48),(1,30,14)]   # phase, thigh angle, knee bend
def gait(f):
    f%=1
    for (a,t0,k0),(b,t1,k1) in zip(GAIT,GAIT[1:]):
        if a<=f<=b: u=(f-a)/(b-a); u=u*u*(3-2*u)*.5+u*.5; return math.radians(lerp(t0,t1,u)),math.radians(lerp(k0,k1,u))
def leg(hip,f,k):
    t,q=gait(f); kn=(hip[0]+80*k*math.sin(t),hip[1]-80*k*math.cos(t)); return kn,(kn[0]+80*k*math.sin(t-q),kn[1]-80*k*math.cos(t-q)),t-q
def elbow(p,q,l,side):
    dx,dy=q[0]-p[0],q[1]-p[1]; d=max(4,min(math.hypot(dx,dy),2*l-.01)); a=math.atan2(dy,dx)+side*math.acos(d/(2*l)); return (p[0]+l*math.cos(a),p[1]+l*math.sin(a))
def loc(o,ang,k):
    """local frame: origin o, tipped forward by ang degrees"""
    q,z=math.cos(math.radians(-ang)),math.sin(math.radians(-ang)); return lambda u,v:(o[0]+k*(u*q-v*z),o[1]+k*(u*z+v*q))
def lp(fr,d): return NUM.sub(lambda g:'%.2f %.2f'%fr(float(g.group(1)),float(g.group(2))),d)
def shoe(b,an,ang,col,sole,k):
    T=loc(an,-(math.degrees(ang)*.9-8),k)
    b.path(lp(T,'M-13 6C-17 -4 -18 -12 -13 -17L30 -17C37 -16 37 -7 29 -4C18 -1 13 4 10 8Z'),col); b.path(lp(T,'M-15 -14L33 -14C35 -20 28 -22 24 -22L-10 -22C-16 -22 -17 -18 -15 -14Z'),sole)
def fist(b,p,skin,k): b.oval(*p,12.5*k,11.5*k,darken(skin,.24)); b.oval(p[0]-1.8*k,p[1]+1.6*k,9.8*k,8.8*k,skin)
def palm(b,p,ang,skin,k,spread=1):
    d=lambda q,l:(p[0]+l*math.cos(math.radians(ang+q)),p[1]+l*math.sin(math.radians(ang+q))); dk=darken(skin,.24); b.limb(p,d(-52*spread,19*k),6*k,4.6*k,dk)
    for q in (30,10,-10): b.limb(d(q,6*k),d(q*.9,25*k),5.4*k,4.4*k,dk if q<0 else skin)
    b.oval(*p,11.5*k,11*k,skin)
def runner(b,hip,f,lean,near,far,col,k,giver,layer,happy=True):
    """hip: (a,b). f: stride phase of the near leg. near / far: where the hands go"""
    sk=col['skin']; T=loc(hip,lean,k)
    if layer=='front':
        o=T(1,76); e=elbow(o,near,50*k,-1 if giver else 1); b.limb2(o,e,near,12.5*k,10.5*k,8*k,darken(sk,.24),sk,3*k); return
    o=T(7,77); e=elbow(o,far,46*k,-1); fk=darken(sk,.24); b.limb2(o,e,far,12*k,10*k,8*k,darken(sk,.4),fk,3*k); fist(b,far,fk,k*.9)
    for ph,q,sc,so,sh in ((f+.5,darken(sk,.2),darken(col['shoe'],.18),'#d9cff2',darken(col['short'],.28)),(f,sk,col['shoe'],'#ffffff',col['short'])):
        kn,an,ang=leg(hip,ph,k); b.limb2(hip,kn,an,20*k,14.5*k,9.5*k,darken(q,.24),q,4*k); shoe(b,an,ang,sc,so,k)
        m=(lerp(hip[0],kn[0],.56),lerp(hip[1],kn[1],.56)); b.limb(hip,m,24*k,21*k,darken(sh,.2)); b.limb((hip[0]-3*k,hip[1]+2*k),(m[0]-3*k,m[1]+2*k),19*k,17*k,sh)
    b.limb(T(3,80),T(9,104),11*k,11*k,darken(sk,.28)); J=col['jersey']
    b.path(lp(T,'M-21 -8C-27 26 -28 60 -21 84C-12 96 10 98 19 89C29 68 28 28 21 -8Z'),J[0]); b.path(lp(T,'M21 -8C28 28 29 68 19 89C15 93 11 94 7 94C15 66 13 26 4 -8Z'),J[1]); b.path(lp(T,'M-13 -8C-17 26 -18 58 -14 90L-5 93C-9 60 -8 26 -4 -8Z'),J[2])
    h=loc(T(13,124),lean*.35,k); hr=col['hair']; Y='#ffd23f'
    if giver: b.oval(*h(-29,24),19*k,19*k,hr); b.oval(*h(-34,29),7*k,6*k,lighten(hr,.22)); b.oval(*h(-19,16),8*k,8*k,Y)
    else: b.path(lp(h,'M-20 12C-34 16 -46 8 -56 14C-50 4 -58 0 -62 -6C-50 -8 -36 -4 -22 0Z'),Y)
    b.path(lp(h,'M4 -31C18 -32 26 -24 28 -13C29 -9 28 -6 30 -4C34 -3 36 0 34 3C31 7 28 9 28 13C27 26 16 33 2 33C-16 33 -27 18 -27 0C-27 -18 -14 -30 4 -31Z'),sk); b.path(lp(h,'M4 -31C18 -32 26 -24 28 -13C18 -20 2 -24 -14 -23C-9 -28 -3 -31 4 -31Z'),darken(sk,.18))
    if giver: b.path(lp(h,'M28 14C28 34 8 41 -10 35C-28 28 -34 8 -28 -12C-24 -20 -18 -22 -13 -18C-14 -8 -10 2 -4 8C8 9 19 10 28 14Z'),hr)
    else: b.path(lp(h,'M31 15C36 30 24 43 6 41C-16 42 -34 26 -30 2C-29 -8 -25 -14 -19 -16C-16 -8 -13 0 -7 7C6 12 20 11 31 15Z'),hr); b.path(lp(h,'M31 13C20 9 6 10 -7 5C-16 2 -24 0 -30 -2L-30 7C-22 10 -14 12 -7 15C6 20 20 19 31 23Z'),Y)
    b.path(lp(h,'M-22 20C-18 28 -12 32 -4 34'),stroke=lighten(hr,.3),sw=5*k); b.oval(*h(-9,-3),6*k,7.5*k,darken(sk,.12)); b.oval(*h(17,2),4*k,6.6*k,NIGHT); b.oval(*h(16,4.4),1.6*k,2*k,'#ffffff'); b.oval(*h(10,-11),5.5*k,4*k,'#ff8fa0',opacity=.75)
    if happy: b.path(lp(h,'M13 -14C17 -22 26 -21 28 -12C24 -11 18 -12 13 -14Z'),'#7a1f3a')
    else: b.oval(*h(21,-16),4*k,4.6*k,'#7a1f3a')
def baton(b,x,y,ang,L=72,r=6.8):
    q,z=math.cos(math.radians(ang)),math.sin(math.radians(ang)); p=lambda t,n=0:(x+q*t-z*n,y+z*t+q*n)
    b.limb(p(-L/2),p(L/2),r+3.6,r+3.6,'#ffffff'); b.limb(p(-L/2),p(L/2),r,r,'#ff3d1f')
    for t in (-24,18): b.poly([p(t,-r),p(t+6,-r),p(t+6,r),p(t,r)],'#ffd23f')
    b.limb(p(-L/2+2,2.6),p(L/2-2,2.6),1.9,1.9,'#ffb8a6')
GIVER={'skin':'#8d5a3b','jersey':(ROSEL,ROSE,'#ffffff'),'short':'#6a3fd6','shoe':'#ffd23f','hair':'#2a1838'}
TAKER={'skin':'#f1c19b','jersey':('#ffffff','#e0d8f4',ROSE),'short':'#6a3fd6','shoe':'#ffd23f','hair':'#a8431f'}
K=.93; GROUND=72; DX=20
def moment(b,i):
    """the pass at moment i = 0..6: the baton comes nearer, both hands hold it, the giver lets go"""
    t=i/6; ga=106+12*t-3*max(0,i-3)+DX-(16 if i==6 else 0); ta=274+14*t+DX; fg,ft=.04+i*.115,.62+i*.125
    hb=lambda f:GROUND+20*K-min(leg((0,0),f,K)[1][1],leg((0,0),f+.5,K)[1][1])+(7 if .3<(f%.5)<.47 else 0)
    bx,by,ba=[(176,247,12),(194,254,16),(210,261,19),(219,264,20),(230,265,19),(246,264,14),(262,259,7)][i]
    gx,gy=[(160,243),(177,249),(193,254),(201,256),(196,252),(178,240),(138,227)][i]; tx,ty=[(250,277),(246,275),(240,272),(239,271),(246,270),(261,266),(276,260)][i]
    B=(bx+DX,by); g=(gx+DX,gy); q=(tx+DX,ty); hg,ht=hb(fg),hb(ft)
    G=dict(hip=(ga,hg),f=fg,lean=13,near=g,far=(ga-14+5*math.sin(i),hg+38),col=GIVER,k=K,giver=True,happy=i>3); R=dict(hip=(ta,ht),f=ft,lean=11+i*.7,near=q,far=(ta+76,ht+74+9*math.sin(i*1.1)),col=TAKER,k=K,giver=False)
    runner(b,**G,layer='back'); runner(b,**R,layer='back'); runner(b,**G,layer='front'); runner(b,**R,layer='front')
    if i<=2: palm(b,q,198,TAKER['skin'],K)
    baton(b,*B,ba)
    if i<=3: fist(b,g,GIVER['skin'],K)
    else: palm(b,g,14,GIVER['skin'],K,-1)
    if i>=3: fist(b,q,TAKER['skin'],K)

# ------------------------------------------------------------------ the place: sky, sunflower field, track
def star4(x,y,z,col): e=z*.28; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col)
s.rect(-2,-2,1604,340,s.grad('#1a7fcb','#4fb6f2','#c9ecff'))
with s.at(150,70,1,4.5): s.rays(0,0,'#ffffff',n=20,r=1700,opacity=.12)
s.sun(150,70,56,'#ffd23f'); s.path('M112 66a38 38 0 0 1 24 -32',stroke='#fff3b8',sw=8)
s.cloud(520,150,230); s.cloud(1290,96,300); s.cloud(1010,60,150,opacity=.8)
s.path('M560 262C700 214 860 226 1000 236S1330 196 1610 226V360H560Z','#6fbf73'); s.path('M560 280C760 244 900 262 1080 252S1400 232 1610 250V360H560Z','#3f9f5c')
# wind pump on the horizon
WX,WY=1500,128
s.poly([(WX-6,WY),(WX+6,WY),(WX+30,292),(WX+20,292),(WX,WY+30),(WX-20,292),(WX-30,292)],'#8a5a3c')
for y,w in ((178,11),(212,18),(250,25)): s.line(WX-w,y,WX+w,y,'#8a5a3c',5)
s.poly([(WX+8,WY-5),(WX+52,WY-20),(WX+52,WY+20),(WX+8,WY+5)],ROSE)
for k in range(12): a=2*math.pi*k/12; q=lambda r,d:(WX+r*math.cos(a+d),WY+r*math.sin(a+d)); s.poly([q(10,-.2),q(46,-.16),q(46,.16),q(10,.2)],'#ffffff' if k%2 else '#dfe6fb')
s.circle(WX,WY,9,ROSE)
# field: sunflower heads in rows that shrink toward the horizon
pts=[]
for k in range(20): a=math.pi*k/10; r=10 if k%2==0 else 6.4; pts.append((r*math.cos(a),r*math.sin(a)))
star='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)+'Z'
s.defs.append(f'<g id="texas-am-ji-1-f"><path d="{star}" fill="#ffbe1a"/><circle r="4.6" fill="#7a3d12"/></g><g id="texas-am-ji-1-g"><path d="{star}" fill="#ffd95a"/><circle r="4.6" fill="#8f4a18"/></g>')
s.path('M-4 330H560C800 262 1100 284 1300 266S1520 260 1610 268V590H-4Z','#4f9a38'); R=random.Random(4); y=272
seen=lambda x,y: x<34 or x>1562 or (x>1236 and y<330) or (x>1040 and y<300)      # only where no board stands in front
while y<575:
    z=.62+(y-272)/70*.55; x=-8+R.uniform(0,14)
    while x<1612:
        if seen(x,y) and not(x<34 and y<334): s.raw(f'<use href="#{"texas-am-ji-1-g" if R.random()<.4 else "texas-am-ji-1-f"}" transform="translate({f1(x)} {f1(y+R.uniform(-2,2))}) scale({z:.2f})"/>')
        x+=19*z+R.uniform(-1.5,1.5)
    y+=12.5*z
s.rect(-2,HY+20,1604,500,s.grad('#ee6a48','#dc4b3a'))
def lane(z):
    """screen height of the ground line at depth z, as a function of screen x (every lane line is straight on the page)"""
    X=3*S; 
    while (X-CX)*math.sin(YAW)+(z-CZ)*math.cos(YAW)<900: X+=300
    (x0,y0),(x1,y1)=P(X,0,z),P(X+900,0,z); m=(y1-y0)/(x1-x0); return lambda x:y0+m*(x-x0)
def band(za,zb,fill,x0=-4,x1=1604,opacity=None): f,g=lane(za),lane(zb); s.poly([(x0,f(x0)),(x1,f(x1)),(x1,g(x1)),(x0,g(x0))],fill,opacity=opacity)
LZ=[-330,-1240,-1560]
band(LZ[1],LZ[2],'#d9503c')
for z in LZ: band(z,z-26,'#ffffff')

# ------------------------------------------------------------------ the time arrow, painted on the track
A0,A1=-585,-1035
f,g=lane(A0),lane(A1); xa,xh,xb=58,1478,1584; n=lambda x,q:lerp(f(x),g(x),q)
s.poly([(xa,n(xa,0)),(xh,n(xh,0)),(xh,n(xh,-.42)),(xb,n(xb,.5)),(xh,n(xh,1.42)),(xh,n(xh,1)),(xa,n(xa,1))],'#ffffff')
def painted(x,text,size,col):
    with s.at(x,n(x,.5),1,math.degrees(math.atan2(n(x+50,.5)-n(x-50,.5),100))): s.label(0,0,text,size=size,color=col,weight=800)
INK='#2b1758'
painted(276,'Earlier',62,INK); painted(660,'7 frames',62,'#c9204f'); painted(1396,'Later',46,INK)

# ------------------------------------------------------------------ boards, from the farthest to the nearest, with the box threaded through 3, 4 and 5
FILM='#2b1758'; T=26
AX,AY,HA,HB=244,254,38,45                # centre, half width and half height of the pattern-finder on a board
Z0,Z1,Y0,Y1=W-AX-HA,W-AX+HA,AY-HB,AY+HB
XB=(2*S-.29*S,4*S+.3*S)                   # where the box starts and ends along the time line
s.defs.append('<radialGradient id="texas-am-ji-1-h"><stop offset="0" stop-color="#fff59a"/><stop offset=".45" stop-color="#fff27a" stop-opacity=".8"/><stop offset="1" stop-color="#ffee5a" stop-opacity="0"/></radialGradient>'); HALO='url(#texas-am-ji-1-h)'
def quad(pts,fill,opacity=None,stroke=None,sw=0): s.poly([P(*p) for p in pts],fill,stroke,sw,opacity)
def board(i):
    X=i*S; b=Bd(X); lit=2<=i<=4; fr='#ffc21f' if lit else FILM
    quad([(X,0,0),(X+T,0,0),(X+T,H,0),(X,H,0)],'#c47f0a' if lit else '#170a38')
    b.rect(0,0,W,H,fr); b.rect(0,H-7,W,H,'#ffe48a' if lit else '#5a3f9e'); b.rect(0,0,7,H,'#ffe48a' if lit else '#5a3f9e')
    for r0 in (13,H-35):
        for q in range(9): b.rect(16+q*43,r0,16+q*43+24,r0+21,'#7a4a00' if lit else '#fff6d9')
    pic=[b.fn(*p) for p in ((13,46),(W-13,46),(W-13,H-46),(13,H-46))]; cp=s.clip('<path d="M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pic)+'Z"/>')
    s.raw(f'<g clip-path="{cp}">'); s.poly(pic,s.grad('#1673c4','#3fa9ec','#b9e8ff'))
    b.path('M62 384C50 384 48 402 62 404C60 420 82 428 92 418C102 434 130 430 132 414C146 420 160 410 154 400C168 398 166 384 154 384Z','#eaf7ff'); b.path('M62 384C54 384 51 390 52 395C80 388 130 390 163 394C163 388 160 384 154 384Z','#c4e6fb')
    b.rect(0,0,W,126,'#ffc21f'); b.rect(0,0,W,118,'#3fae5c'); b.rect(0,0,W,106,'#d8432f'); b.rect(0,64,W,69,'#ffffff')
    if lit: b.oval(AX,AY,150,150,HALO); b.rect(AX-HA,AY-HB,AX+HA,AY+HB,'#fffac8')
    moment(b,i); s.raw('</g>')
def edge(a,b,main=True): 
    a,b=P(*a),P(*b)
    if main: s.line(*a,*b,GLOW,17,opacity=.45); s.line(*a,*b,'#ffe600',9); s.line(*a,*b,'#fffde0',4)
    else: s.line(*a,*b,'#ffe600',5,opacity=.8)
def beam(xa,xb):
    """the see-through sides of the box between two places on the time line"""
    quad([(xa,Y0,Z0),(xb,Y0,Z0),(xb,Y0,Z1),(xa,Y0,Z1)],GLOW,.5); quad([(xa,Y0,Z0),(xb,Y0,Z0),(xb,Y1,Z0),(xa,Y1,Z0)],GLOW,.13)
    edge((xa,Y1,Z1),(xb,Y1,Z1),False); edge((xa,Y0,Z1),(xb,Y0,Z1),False); edge((xa,Y1,Z0),(xb,Y1,Z0)); edge((xa,Y0,Z0),(xb,Y0,Z0))
def ring(X,main=True):
    q=[P(X,Y0,Z0),P(X,Y1,Z0),P(X,Y1,Z1),P(X,Y0,Z1)]
    s.poly(q,'none',GLOW,17,opacity=.45); s.poly(q,'none','#ffe600',9); s.poly(q,'none','#fffde0',4)
s.poly([P(x,0,z) for x,z in ((8,-24),(6*S+150,-24),(6*S+150,W),(8,W))],'#a8323a')
for i in range(6,-1,-1):
    board(i); X=i*S; lo,hi=max(XB[0],X-S+T),min(XB[1],X)
    if lo<hi and hi==X:
        ring(X); beam(lo,hi)
        if i<4:                                          # hidden lines: the box runs on behind this board, so that it reads as one long box
            for y in (Y0,Y1):
                a_,b_=P(X,y,Z0),P(X+S,y,Z0); g=lambda x:(x,a_[1]+(b_[1]-a_[1])*(x-a_[0])/(b_[0]-a_[0])); m,e=P(X,y,13)[0],P(X+T,y,0)[0]
                s.path('M%.1f %.1fL%.1f %.1f'%(*g(a_[0]+15),*g(m)),stroke='#fff27a',sw=5,dash='11 8',cap='butt'); s.path('M%.1f %.1fL%.1f %.1f'%(*g(m+4),*g(e-3)),stroke='#fffbd0',sw=5,dash='11 8',cap='butt')
        if lo==XB[0]: quad([(lo,Y0,Z0),(lo,Y1,Z0),(lo,Y1,Z1),(lo,Y0,Z1)],GLOW,.22); ring(lo)

# ------------------------------------------------------------------ how deep the box is
tops=[(P(2*S,H,W-104)),(P(4*S+T,H,0))]; (x0,y0),(x1,y1)=tops; y0-=26; y1-=26
s.path(f'M{f1(x0)} {f1(y0+16)}L{f1(x0)} {f1(y0)}L{f1(x1)} {f1(y1)}L{f1(x1)} {f1(y1+16)}',stroke='#ffffff',sw=9)
s.tag((x0+x1)/2,(y0+y1)/2-60,'3 frames deep',fill=GLOW,size=46,color=INK)

# ------------------------------------------------------------------ Chip and the pole
CXX,CYY,CS=1140,748,256; G='#2cc48f'
hx,hy=P(3*S-60,Y0,Z0)
s.ellipse(CXX+14,CYY+206,150,20,NIGHT,opacity=.25)
foot=(hx-22,880); d=(hx-foot[0],hy-foot[1]); on=lambda t:(foot[0]+d[0]*t,foot[1]+d[1]*t); h1,h2=on(.30),on(.47)
s.line(*foot,hx,hy,'#4b2a8c',22); s.line(*foot,hx,hy,'#8a5cf6',15); s.line(foot[0]-3,foot[1],hx-3,hy,'#c3a6ff',5)
s.poly([(hx-30,hy-5),(hx+30,hy-5),(hx+17,hy+27),(hx-17,hy+27)],'#4b2a8c'); s.poly([(hx-30,hy-5),(hx+30,hy-5),(hx+27,hy+3),(hx-27,hy+3)],'#8a5cf6')
s.arm(CXX-.42*CS,CYY+.12*CS,CXX-.72*CS,CYY+.36*CS,*h1,CS,G); s.arm(CXX-.42*CS,CYY+.02*CS,CXX-.68*CS,CYY-.04*CS,*h2,CS,G)
s.chip(CXX,CYY,CS,pose='stand',color=G,shoes='#ffd23f',mood='joy',look=(-5,-5),arms=False,rotate=-4,shadow=False)
with s.at(CXX,CYY,CS/200,-4):      # a cap whose peak wraps around the front
    s.path('M-86 -90C-92 -172 86 -176 86 -92Q0 -80 -86 -90Z','#7a53e0'); s.path('M22 -151C64 -144 86 -120 86 -92Q64 -87 40 -86C48 -112 42 -136 22 -151Z','#5b3bb5')
    s.path('M-2 -152C-36 -140 -48 -116 -48 -92',stroke='#5b3bb5',sw=4); s.path('M-70 -108C-68 -124 -58 -136 -44 -142',stroke='#b39bff',sw=7)
    s.path('M52 -87C10 -98 -56 -106 -102 -103C-132 -101 -152 -92 -150 -82C-148 -74 -126 -75 -102 -78C-56 -83 0 -82 52 -87Z','#4b2a8c'); s.path('M10 -95C-34 -102 -74 -105 -102 -103C-127 -101 -143 -95 -148 -87C-127 -94 -100 -96 -72 -96C-44 -96 -14 -94 10 -95Z','#8a5cf6'); s.circle(-3,-153,10.5,'#ffffff')
s.glove(*h1,CS); s.glove(*h2,CS)

# ------------------------------------------------------------------ sunflowers in front
def sunflower(x,y,r,rot=0,n=17):
    with s.at(x,y,r/100,rot):
        for ring_,(L,wd,q1,q2) in enumerate(((100,19,'#e08a00','#c97700'),(92,18,'#ffc21f','#f0a40c'))):
            for k in range(n):
                a=360/n*(k+(.5 if ring_ else 0)); s.raw(f'<g transform="rotate({f1(a)})"><path d="M0 -30C{-wd} {-L*.5:.0f} {-wd*.8:.0f} {-L*.82:.0f} 0 {-L}C{wd*.8:.0f} {-L*.82:.0f} {wd} {-L*.5:.0f} 0 -30Z" fill="{q1}"/><path d="M0 -30C3 {-L*.55:.0f} 3 {-L*.8:.0f} 0 {-L}C{wd*.8:.0f} {-L*.82:.0f} {wd} {-L*.5:.0f} 0 -30Z" fill="{q2}"/></g>')
        s.circle(0,0,46,'#5a2a0c'); s.circle(-2,-2,42,'#7d4216'); s.circle(0,0,26,'#5a2a0c')
        for k in range(1,46):
            a=k*2.39996; q=6*math.sqrt(k); s.circle(q*math.cos(a),q*math.sin(a),2.6,'#c9812f' if q>25 else '#a5611f')
        s.path('M-31 -18a36 36 0 0 1 18 -17',stroke='#e0a25a',sw=6)
def leaf(x,y,L,rot,col='#2f9a4b'):
    with s.at(x,y,L/100,rot): s.path('M0 0C-34 -18 -44 -66 0 -104C44 -66 34 -18 0 0Z',col); s.path('M0 0C34 -18 44 -66 0 -104C5 -70 4 -30 0 0Z',darken(col,.22)); s.path('M0 -4V-86',stroke=lighten(col,.3),sw=4)
g0=[(-4,952)]+[(x,968+7*math.sin(x/90)) for x in range(60,1560,60)]+[(1604,944)]
s.path('M-4 1004V'+f1(g0[0][1])+''.join(f'L{f1(x)} {f1(y)}' for x,y in g0)+'V1004Z','#3fa34f')
R=random.Random(9)
for _ in range(150):
    x=R.uniform(0,1600); y=976+7*math.sin(x/90)+R.uniform(-4,24); h=R.uniform(12,24); s.path(f'M{f1(x-4)} {f1(y)}Q{f1(x)} {f1(y-h*.6)} {f1(x+R.uniform(-5,5))} {f1(y-h)}Q{f1(x+3)} {f1(y-h*.4)} {f1(x+4)} {f1(y)}Z',R.choice(['#63c25a','#2f8a43','#4fb456']))
leaf(196,1010,96,52); leaf(150,1010,120,14,'#3fae5c'); leaf(10,900,110,8,'#3fae5c')
sunflower(206,1010,66,8); sunflower(48,950,100,-6)
leaf(1470,1010,110,-40); leaf(1580,900,90,18,'#3fae5c'); sunflower(1450,1012,62,5); sunflower(1562,962,92,10)
for k in range(7): print(k+1,[tuple(round(v) for v in P(k*S,y,z)) for y,z in ((0,W),(H,W),(H,0),(0,0))])
s.save('/home/user/sky-book/art/texas-am-ji-1.svg')
