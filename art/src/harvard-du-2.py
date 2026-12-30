import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import numpy as np
# One print, three baths. The darkroom trays stand like a small waterfall; the same maze lies in each.
# Ring (start) and star (goal) never move. The same 46 dots drift, all at the same time, from anywhere to one clear route.
s=Scene('harvard-du-2','crimson',title='A plan develops like a photo, all dots at once',
  desc='In a red-lit darkroom, one print of a maze passes through three trays set like a small waterfall. In the first tray colored dots lie scattered everywhere, in the second they gather, and in the big front tray they form one clear route from a start ring to a goal star. Chip lifts this last print with two pairs of tongs.')
c=s.c; INK=c.ink; sin,cos,rad,pi=math.sin,math.cos,math.radians,math.pi
GOLD,GOLDD,GOLDL='#ffcb3d','#e08a1e','#fff0a8'
CREAM='#fff6e8'

# ------------------------------------------------------------------ helpers
def pd(pts,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if close else '')
def homog(q):
    """projective map from the unit square to four corners: back left, back right, front right, front left"""
    A,b=[],[]
    for (u,v),(x,y) in zip(((0,0),(1,0),(1,1),(0,1)),q): A+=[[u,v,1,0,0,0,-u*x,-v*x],[0,0,0,u,v,1,-u*y,-v*y]]; b+=[x,y]
    h=np.linalg.solve(np.array(A,float),np.array(b,float))
    def f(u,v): d=h[6]*u+h[7]*v+1; return ((h[0]*u+h[1]*v+h[2])/d,(h[3]*u+h[4]*v+h[5])/d)
    return f
def rr(x0,y0,x1,y1,rx,ry,n=8):
    """rounded rectangle as points, clockwise from the back left"""
    out=[]
    for cx,cy,a0 in ((x0+rx,y0+ry,180),(x1-rx,y0+ry,270),(x1-rx,y1-ry,0),(x0+rx,y1-ry,90)):
        for k in range(n+1): a=rad(a0+90*k/n); out.append((cx+rx*cos(a),cy+ry*sin(a)))
    return out

# ================================================================== the maze: 7 x 4 rooms, one tree of openings, so only one route exists
COLS,ROWS=7,4
ROUTE=[(0,3),(0,2),(0,1),(1,1),(1,0),(2,0),(3,0),(3,1),(2,1),(2,2),(2,3),(3,3),(4,3),(4,2),(4,1),(5,1),(5,2),(6,2),(6,1),(6,0)]
SIDE=[((0,0),(0,1)),((1,3),(0,3)),((1,2),(1,3)),((3,2),(3,3)),((4,0),(3,0)),((5,0),(4,0)),((5,3),(4,3)),((6,3),(5,3))]
OPEN={frozenset(e) for e in list(zip(ROUTE,ROUTE[1:]))+SIDE}; assert len(OPEN)==COLS*ROWS-1
def walls():
    """wall runs as (x0,y0,x1,y1) in room units"""
    out=[]
    for j in range(ROWS+1):
        run=None
        for i in range(COLS+1):
            solid=i<COLS and (j in (0,ROWS) or frozenset(((i,j-1),(i,j))) not in OPEN)
            if solid and run is None: run=i
            if not solid and run is not None: out.append((run,j,i,j)); run=None
    for i in range(COLS+1):
        run=None
        for j in range(ROWS+1):
            solid=j<ROWS and (i in (0,COLS) or frozenset(((i-1,j),(i,j))) not in OPEN)
            if solid and run is None: run=j
            if not solid and run is not None: out.append((i,run,i,j)); run=None
    return out
WALLS=walls()
def smooth(cells,r=.5):
    P=[np.array((a+.5,b+.5)) for a,b in cells]; out=[P[0]]
    for a,b,d in zip(P,P[1:],P[2:]):
        p,q=b+(a-b)*r,b+(d-b)*r
        for t in np.linspace(0,1,13): out.append((1-t)**2*p+2*t*(1-t)*b+t*t*q)
    return np.array(out+[P[-1]])
LINE=smooth(ROUTE); CUM=np.r_[0,np.cumsum(np.hypot(*np.diff(LINE,axis=0).T))]
def along(u): return np.array((np.interp(u,CUM,LINE[:,0]),np.interp(u,CUM,LINE[:,1])))
N=46; FINAL=[along(.52+(CUM[-1]-1.06)*k/(N-1)) for k in range(N)]
S_,G_=np.array((.5,3.5)),np.array((6.5,.5))
R=random.Random(12); NOISE=[]
while len(NOISE)<N:                                       # anywhere at all, walls or not
    p=np.array((R.uniform(.12,6.88),R.uniform(.12,3.88)))
    if min(np.hypot(*(p-S_)),np.hypot(*(p-G_)))>.62 and all(np.hypot(*(p-q))>.36 for q in NOISE): NOISE.append(p)
STOPS=['#0fb3c4','#2f7df0','#8457ee','#d63fa6','#ff4d4d','#ff8f1f']
def hue(k): u=k/(N-1)*(len(STOPS)-1); i=min(len(STOPS)-2,int(u)); return mix(STOPS[i],STOPS[i+1],u-i)
COL=[hue(k) for k in range(N)]

MG=.36                                                    # white border of the print, in rooms
def sheet(corners):
    """drawing functions for one print: P maps room units to the picture, U is the size of a room there"""
    H=homog(corners); W_,H_=COLS+2*MG,ROWS+2*MG
    P=lambda x,y:H((x+MG)/W_,(y+MG)/H_)
    def U(x,y): a,b,d=P(x,y),P(x+.01,y),P(x,y+.01); return math.dist(a,b)*100,math.dist(a,d)*100
    return P,U
def capsule(P,x0,y0,x1,y1,w,dx=0,dy=0):
    q=rr(min(x0,x1)-w,min(y0,y1)-w,max(x0,x1)+w,max(y0,y1)+w,w,w,4); return pd([P(a+dx,b+dy) for a,b in q])
def maze(P,U,t,dot=.125,tails=False,line=False,wall='#5a1a5c',floor='#ffe9d2'):
    """t = 1 noise ... 0 finished route"""
    s.poly([P(0,0),P(COLS,0),P(COLS,ROWS),P(0,ROWS)],floor)
    s.path(''.join(capsule(P,*w,.075,.05,.07) for w in WALLS),'#f0c3a6'); s.path(''.join(capsule(P,*w,.075) for w in WALLS),wall)
    ux,uy=U(3.5,2); pos=[f+(n-f)*t for f,n in zip(FINAL,NOISE)]
    if line: s.path(pd([P(*along(u)) for u in np.linspace(.3,CUM[-1]-.3,150)],False),stroke='#ffb48c',sw=round(uy*.085,1))
    # ring and star: always the same place
    x,y=P(*S_); s.ellipse(x+ux*.03,y+uy*.05,ux*.36,uy*.36,'#e9b796'); s.ellipse(x,y,ux*.36,uy*.36,'#12a67c'); s.ellipse(x,y,ux*.19,uy*.19,floor)
    x,y=P(*G_); st=lambda r,q,dx=0,dy=0:[(x+dx+ux*(r if k%2==0 else r*q)*sin(pi*k/5),y+dy-uy*(r if k%2==0 else r*q)*cos(pi*k/5)) for k in range(10)]
    s.poly(st(.42,.52,ux*.03,uy*.05),'#e9b796','#e9b796',ux*.06); s.poly(st(.42,.52),'#c9621a','#c9621a',ux*.10); s.poly(st(.42,.52),'#ffc21f','#ffc21f',ux*.03)
    for k,(p,f,n) in enumerate(zip(pos,FINAL,NOISE)):
        x,y=P(*p)
        if tails:
            d=n-f; L=np.hypot(*d); d=d/L; q=p+d*min(.5,L*.55); nx,ny=-d[1]*dot*.8,d[0]*dot*.8; s.poly([P(p[0]+nx,p[1]+ny),P(*q),P(p[0]-nx,p[1]-ny)],mix(COL[k],floor,.45))
    for k,p in enumerate(pos):
        x,y=P(*p); s.ellipse(x,y,ux*dot,uy*dot,COL[k]); s.ellipse(x-ux*dot*.32,y-uy*dot*.36,ux*dot*.30,uy*dot*.26,lighten(COL[k],.65))

# ================================================================== the darkroom: red lamp, wet tiles, a long bench
s.rect(-2,-2,1604,1004,s.grad('#330822','#6d1036','#9a1b3f'))
LX,LY=796,172; T=84; Rw=random.Random(3)
for j in range(5):
    for i in range(20):
        x,y=i*T-T/2*(j%2),j*T-20; g=max(0,1-math.hypot(x+T/2-LX,(y+T/2-LY)*1.2)/640)
        s.rect(x+3,y+3,T-6,T-6,mix(mix('#4a0c2b','#5e1033',Rw.random()),'#ee3d42',g*.8),r=6)
s.rect(-2,336,1604,668,s.grad('#ab2541','#8a1b3d','#6b1237')); s.rect(-2,336,1604,12,'#d8414f')
for y in (424,560,690,850,960): s.rect(-2,y,1604,5,'#5f1133',opacity=.5)
s.poly([(716,210),(876,210),(1200,1004),(330,1004)],'#ff6a5a',opacity=.13)

# small dry photos on a line, far back
s.path('M-10 8Q300 44 700 -8',stroke='#2a061c',sw=5)
for x,y,rot,pr,bg in ((52,60,4,'cat-face','#ffd9a0'),(170,68,-3,'bicycle','#bfe8e4'),(290,70,3,'cactus','#ffd0c0'),(410,64,-4,'sailboat','#c9d8ff'),(528,54,3,'tulip','#d9f0c0')):
    with s.at(x,y,1,rot):
        s.rect(-45,-50,90,106,'#ffe3d6',r=4); s.rect(-38,-43,76,72,bg,r=3); s.prop(pr,0,-7,60); s.rect(-45,-50,90,106,'#b0163a',r=4,opacity=.34); s.rect(-7,-66,14,28,GOLD,r=3); s.rect(1,-66,6,28,GOLDD,r=3)

# shelf with bottles on the right
def bottle(x,y,w,h,col,lab,cap='#2a0f33',neck=.34):
    """x = middle, y = foot"""
    n=w*neck; sh=h*.62; d=f'M{f1(x-w/2+8)} {f1(y)}a8 8 0 0 1 -8 -8V{f1(y-sh)}Q{f1(x-w/2)} {f1(y-sh-w*.3)} {f1(x-n/2)} {f1(y-sh-w*.36)}V{f1(y-h+12)}H{f1(x+n/2)}V{f1(y-sh-w*.36)}Q{f1(x+w/2)} {f1(y-sh-w*.3)} {f1(x+w/2)} {f1(y-sh)}V{f1(y-8)}a8 8 0 0 1 -8 8Z'
    s.path(d,col); cp=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(x+w*.2,y-h,w*.4,h,darken(col,.35)); s.rect(x-w/2,y-sh*.82,w,sh*.5,'#ffeeda'); s.rect(x+w*.2,y-sh*.82,w*.4,sh*.5,'#e9c4b4'); s.raw('</g>')
    s.rect(x-n/2-4,y-h-6,n+8,22,cap,r=5); s.line(x-w*.36,y-sh*.92,x-w*.36,y-sh*1.02,lighten(col,.5),w*.08); s.circle(x-w*.06,y-sh*.57,w*.17,lab)
s.rect(1446,204,240,20,'#2d0519',opacity=.5)
bottle(1488,190,58,128,'#b5552a','#ff5a5a'); bottle(1558,190,66,104,'#2f9d8f','#ffb52e',neck=.5)
s.rect(1440,190,240,20,'#d9793f',r=5); s.rect(1440,190,240,7,'#ffb07a',r=3)

# the red lamp
for r,o in ((250,.10),(178,.14),(118,.22)): s.circle(LX,LY+26,r,'#ff5a4a',opacity=o)
s.line(LX,-10,LX,66,'#24061a',12); s.rect(LX-21,54,42,30,'#24061a',r=8)
s.ellipse(LX,LY+22,46,42,'#ffe0a8'); s.ellipse(LX,LY+24,33,30,'#fff6dc')
s.path(f'M{LX-32} 80H{LX+32}C{LX+56} 100 {LX+104} 132 {LX+110} {LY+14}H{LX-110}C{LX-104} 132 {LX-56} 100 {LX-32} 80Z','#ff4545'); s.path(f'M{LX+10} 80H{LX+32}C{LX+56} 100 {LX+104} 132 {LX+110} {LY+14}H{LX+48}C{LX+52} 136 {LX+32} 104 {LX+10} 80Z','#c4213a'); s.path(f'M{LX-82} {LY-16}C{LX-73} 134 {LX-54} 114 {LX-36} 100',stroke='#ffb0a0',sw=9)
s.rect(LX-116,LY+6,232,18,'#ff7a66',r=9); s.path(f'M{LX+48} {LY+6}H{LX+107}a9 9 0 0 1 0 18H{LX+50}Z','#d13a45')

# ================================================================== trays
VP=(820,-2500)
def back(x,y,yt): return x+(VP[0]-x)*(y-yt)/(y-VP[1])
def quad(x0,x1,yf,yb): return [(back(x0,yf,yb),yb),(back(x1,yf,yb),yb),(x1,yf),(x0,yf)]
TR,TRD,TRDD,TRL='#1f9fbe','#137591','#0b4f69','#8df0ee'; W1,W2='#8af0e6','#39c3d2'
def tray(x0,x1,yf,yb,D,m=24,deep=20):
    """a dish seen from above: x0,x1 = front corners, yf,yb = front and back edge, D = height of the front wall"""
    q=quad(x0,x1,yf,yb); H=homog(q); w,h=x1-x0,yf-yb; f=lambda a,b,c_,d,r:[H(u/w,v/h) for u,v in rr(a,b,c_,d,r,r)]
    rim=f(0,0,w,h,38); hole=f(m,m*.9,w-m,h-m*.95,24)
    low=sorted(p for p in rim if p[1]>yf-40); down=[(x+((x0+x1)/2-x)*.03,y+D) for x,y in low]
    s.poly([(x+18,y+16) for x,y in rim[:18]]+[(x+26,y+20) for x,y in down[::-1]],'#2d0519',opacity=.45)
    side=[p for p in rim if p[0]>(x0+x1)/2]; s.poly(side+[(x-3,y+D*.86) for x,y in side[::-1]],TRDD)
    s.poly(low+down[::-1],TRD); s.poly([(x,y+6) for x,y in low]+[(x,y+14) for x,y in low[::-1]],TRDD,opacity=.5)
    s.poly(rim,TR); s.path(pd(f(6,6,w-6,h-6,33)[:18],False),stroke=TRL,sw=6)
    s.poly(hole,TRDD); cp=s.clip(f'<path d="{pd(hole)}"/>'); s.raw(f'<g clip-path="{cp}">'); s.poly([(x,y+deep) for x,y in hole]+[(hole[-1][0],hole[-1][1]+60)],s.grad(W1,W2)); s.raw('</g>')
    return H,cp
def ripple(x,y,rx):
    for q,sw in ((rx,5),(rx*.5,4)):
        k=q*.36; s.path(f'M{f1(x-q)} {f1(y)}A{f1(q)} {f1(k)} 0 0 0 {f1(x+q*.5)} {f1(y+k*.866)}M{f1(x-q*.5)} {f1(y-k*.866)}A{f1(q)} {f1(k)} 0 0 1 {f1(x+q)} {f1(y)}',stroke='#e9fffb',sw=sw)
def plate(x,y,t,size=42):
    w=text_w(t,size,800)+56; h=size*1.3; s.rect(x-w/2+3,y-h/2+7,w,h,'#07384c',r=14,opacity=.8); s.rect(x-w/2,y-h/2,w,h,GOLDD,r=14); s.rect(x-w/2,y-h/2,w,h-6,GOLD,r=13); s.path(f'M{f1(x-w/2+9)} {f1(y-h/2+20)}v-2a10 10 0 0 1 10 -10h1',stroke=GOLDL,sw=5); s.label(x,y-3,t,size=size,color=INK,weight=800)
def crate(x0,x1,y0,y1):
    s.rect(x0,y0,x1-x0,y1-y0,'#b5552f'); s.rect(x0,y0,x1-x0,16,'#7c2f27')
    for k in range(1,6): x=x0+(x1-x0)*k/6; s.rect(x-2.5,y0,5,y1-y0,'#8a3a28')
    s.rect(x1-34,y0,34,y1-y0,'#8a3a28'); s.rect(x0,y1-9,x1-x0,9,'#7c2f27')
def pour(col,lip,fade,outer,inner,streaks):
    """water leaving a tray: lip = notch in the rim, fade = where the lip melts into the water of the tray (from, to), outer and inner = the two edges of the falling sheet (d-strings, top to bottom)"""
    i=s._id('lip'); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{fade[0]}" y1="{fade[1]}" x2="{fade[2]}" y2="{fade[3]}"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset="1" stop-color="{col}"/></linearGradient>')
    s.path(lip,f'url(#{i})'); s.path(f'{outer}L{inner[0]}{inner[1]}Z',s.grad(col,'#7deee6','#a5f8ef')); s.path(outer,stroke='#27a5bd',sw=5); s.path(f'M{inner[0]}{inner[1]}',stroke='#27a5bd',sw=5)
    s.path(streaks,stroke='#ffffff',sw=6)
def foam(x,y,k=1):
    for a,b,r in ((-30,4,13),(-12,10,17),(10,9,16),(29,3,12),(-20,-5,11),(18,-6,11),(0,-2,14)): s.circle(x+a*k+2,y+b*k+5,r*k,'#2fb3c8')
    for a,b,r in ((-30,4,13),(-12,10,17),(10,9,16),(29,3,12),(-20,-5,11),(18,-6,11),(0,-2,14)): s.circle(x+a*k,y+b*k,r*k,'#ffffff')
    for a,b,r in ((-46,-16,6),(44,-20,7),(8,-32,5)): s.circle(x+a*k,y+b*k,r*k,'#d8fffb')
def lie(q):
    """a print lying under a little liquid"""
    s.poly([(x+5,y+8) for x,y in q],'#1f9fbe',opacity=.6); s.poly(q,CREAM); return sheet(q)

# bath 1: noise
crate(70,620,430,540)
tray(34,664,388,92,54)
P,U=lie(quad(58,528,364,114)); maze(P,U,1,dot=.15)
ripple(606,236,30); ripple(586,318,18)
plate(292,416,'Noise')
# bath 2: clearer
crate(64,650,824,912)
tray(28,678,782,470,58)
P,U=lie(quad(54,574,758,494)); maze(P,U,.12,dot=.142,tails=True)
pour('#4bcdd6','M590 356C602 362 605 374 605 390H645C645 374 648 362 660 356Z',(620,355,620,364),'M605 386C607 430 608 470 608 514',('652 514','C652 470 648 430 645 386'),'M618 400V452M618 474V492M632 392V424M633 446V496'); foam(630,514,.95); ripple(618,640,24)
plate(326,811,'Clearer')

# ================================================================== foreground: a clock, and a robot mouse that needs the route
def clock(x,y,r):
    s.ellipse(x+10,y+r+18,r*1.15,14,'#2d0519',opacity=.45)
    for q in (-1,1): s.line(x+q*r*.6,y+r*.8,x+q*r*.78,y+r*1.2,'#8a2a5c',17)
    s.rect(x-13,y-r-32,26,34,'#ff9a4d',r=7); s.rect(x-24,y-r-38,48,16,'#ffb52e',r=8)
    s.circle(x+5,y+7,r+13,'#8a2a5c'); s.circle(x,y,r+13,'#ff7fae'); s.path(f'M{f1(x-r*.92)} {f1(y-r*.42)}A{r} {r} 0 0 1 {f1(x-r*.42)} {f1(y-r*.92)}',stroke='#ffd0e0',sw=8); s.circle(x,y,r-3,CREAM)
    for k in range(12): a=rad(k*30); q=.74 if k%3 else .64; s.line(x+r*q*sin(a),y-r*q*cos(a),x+r*.84*sin(a),y-r*.84*cos(a),INK,4 if k%3 else 7)
    s.line(x,y,x+r*.42,y-r*.38,'#e02648',8); s.circle(x,y,8,INK)
clock(112,908,60)
def mouse(x,y,k=1):
    v,vd,vl='#8a5cf0','#6338c4','#c3a8ff'
    with s.at(x,y,k):
        s.ellipse(8,6,128,14,'#2d0519',opacity=.45)
        s.path('M-92 -34C-146 -30 -168 -84 -128 -104C-108 -112 -96 -92 -112 -84',stroke='#ff7fae',sw=11)
        s.path('M-52 -92L-62 -122',stroke=GOLDD,sw=11); s.circle(-80,-136,17,'none',stroke=GOLD,sw=11); s.circle(-50,-146,17,'none',stroke=GOLD,sw=11)
        s.circle(26,-112,30,vd)
        s.path('M-98 -16C-104 -84 -42 -114 12 -106C62 -98 106 -60 128 -34C134 -26 128 -14 114 -14H-94Z',v); s.path('M128 -34C134 -26 128 -14 114 -14H-94L-97 -34C-20 -20 70 -30 118 -45Z',vd); s.path('M-80 -52C-76 -74 -60 -88 -40 -94',stroke=vl,sw=8)
        s.circle(-6,-108,33,v); s.circle(-6,-108,21,'#ffb3cd')
        for q in (-46,56): s.circle(q,-12,25,'#2a0f33'); s.circle(q,-12,14,GOLD); s.circle(q,-12,5,'#2a0f33')
        s.ellipse(70,-66,9.5,13,NIGHT); s.circle(73,-71,4,'#ffffff'); s.ellipse(56,-46,9,6,'#ff9fc0',opacity=.8); s.path('M112 -42L134 -68M116 -38L152 -54M116 -32L152 -28',stroke='#e9dcff',sw=4); s.circle(129,-34,11,'#ff7fae'); s.path('M94 -29q10 8 20 2',stroke='#3a1a80',sw=5)
mouse(532,978,.98)

# ================================================================== Chip lifts the finished print out of bath 3
H3,cp3=tray(694,1740,914,440,78,m=26,deep=22)
KX,KY,KS=1166,206,330; CC=GOLD
hands=((932,300),(1400,300)); joint=((914,226),(1418,226)); tips=((948,414),(1384,414))
for sg,(hx,hy) in zip((-1,1),hands): s.arm(KX+sg*.46*KS,KY+.1*KS,KX+sg*.60*KS,KY+.50*KS,hx,hy,KS,CC)
def tongs(j,tip,part):
    """part 0 = the leg behind the paper, 1 = the leg in front"""
    (ax,ay),(bx,by)=j,tip; o=(-15,15)[part]; dy=(-8,14)[part]; col=('#8f9cd4','#eef1ff')[part]
    s.path(f'M{ax} {ay}Q{f1(ax+(bx-ax)*.35+o*2.2)} {f1(ay+(by-ay)*.42)} {f1(bx+o*.45)} {f1(by+dy)}',stroke=col,sw=15); s.line(bx+o*.45-(bx-ax)*.02,by+dy-22,bx+o*.45,by+dy+8,('#a81f45','#ff5a7a')[part],22)
    if part: s.circle(ax,ay,13,'#c8d0f5'); s.circle(ax,ay,5,'#6f7cc0')
for j,q in zip(joint,tips): tongs(j,q,0)
s.chip(KX,KY,KS,pose='stand',mood='joy',color=CC,shoes='#3ec9d6',shadow=False,arms=False,look=(-2,7))
with s.at(KX,KY,KS/200):                                  # goggles pushed up on the forehead
    s.path('M-87 -84Q0 -97 87 -84',stroke='#7a1f5a',sw=13,cap='butt')
    for x in (-54,4): s.rect(x,-106,50,34,'#5b2a86',r=13); s.rect(x+5,-101,40,24,'#7fe6f0',r=9); s.path(f'M{x+12} -84L{x+22} -97',stroke='#ffffff',sw=5)
    s.rect(-6,-94,12,9,'#5b2a86')
# the print: lower edge still in the bath, upper edge held up
C3=[(766,396),(1560,396),(1578,872),(752,872)]
P,U=sheet(C3); B3=homog(C3)
top=[B3(u,-.020+.012*cos(2*pi*(u-.2)/.595)+.30*max(0,.16-u)**1.5+.30*max(0,u-.84)**1.5) for u in np.linspace(0,1,61)]
s.raw(f'<g clip-path="{cp3}">'); s.poly([(746,430),(800,430),(790,900),(732,900)],'#0f7f98',opacity=.5); s.raw('</g>')
s.poly(top+[C3[2],C3[3]],CREAM)
maze(P,U,0,dot=.132,line=True)
s.raw(f'<g clip-path="{cp3}">'); w='M690 858'+''.join('q17 -9 34 0t34 0' for _ in range(14)); s.path(w+'V960H690Z','#54d4da',opacity=.62); s.path(w,stroke='#e9fffb',sw=6); s.raw('</g>')
pour('#5ad5da','M634 664C648 673 664 675 684 675L682 712C664 712 648 714 630 722Z',(631,694,655,694),'M680 675C718 676 748 730 750 800',('712 800','C710 752 700 714 678 712'),'M692 688C714 694 728 728 733 766M690 704C706 716 716 744 720 780'); foam(731,802,.84)
for j,q in zip(joint,tips): tongs(j,q,1)
for hx,hy in hands: s.glove(hx,hy,KS)
plate(1170,951,'Plan',48)
def pin(x,y,t,px,py):
    a=1 if py>y else -1; s.poly([(px-15,y+a*20),(px+15,y+a*20),(px,py)],'#ffffff'); s.tag(x,y,t,fill='#ffffff',size=40,color=INK,shadow=0)
pin(1512,344,'Goal',P(6.5,.5)[0],P(6.5,.5)[1]-44); pin(P(.5,3.5)[0]+4,898,'Start',P(.5,3.5)[0],P(.5,3.5)[1]+40)
s.save('/home/user/sky-book/art/harvard-du-2.svg')
