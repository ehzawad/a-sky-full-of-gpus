import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('cornell-weinberger-1','maple-falls',title='A canal boat that keeps every crate of clues',
  desc='A staircase of canal locks comes down an autumn hill between red maple trees. Beside the upper locks stand a red, a yellow and a blue hut. In front, a flat violet boat carries a big photo of a horse and three small crates of clue cards, red, yellow and blue. Chip, a green computer chip and the keeper of lock 4, sets down one more small green crate. At the lower lock the last keeper looks through a telescope and says: Horse!')
c=s.c; INK=c.ink; cos,sin,rad,pi=math.cos,math.sin,math.radians,math.pi
CREAM='#fff3dc'; GOLD,GOLDD,GOLDL='#ffc93c','#d9912a','#ffe9a3'
RED,YEL,BLU,GRN='#f0463f','#ffc42e','#2f86ea','#2fbf6b'

# ================================================================== helpers
def curve(P,closed=True,k=1/6):
    """a soft curve through the points; a point with a third value is a sharp corner"""
    n=len(P); g=lambda i:P[i%n] if closed else P[max(0,min(n-1,i))]; d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        a,p,q,b=g(i-1),g(i),g(i+1),g(i+2); u=(0,0) if len(p)>2 else ((q[0]-a[0])*k,(q[1]-a[1])*k); v=(0,0) if len(q)>2 else ((b[0]-p[0])*k,(b[1]-p[1])*k)
        d+=f'C{f1(p[0]+u[0])} {f1(p[1]+u[1])} {f1(q[0]-v[0])} {f1(q[1]-v[1])} {f1(q[0])} {f1(q[1])}'
    return d+('Z' if closed else '')
@contextlib.contextmanager
def inside(d):
    """everything drawn in here is cut to the shape d (a path string or svg shapes)"""
    cp=s.clip(d if d[0]=='<' else f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def glow(col,o0,mid=.5,k=.45):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*k:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def fade(col,o0,o1,x1=0,y1=0,x2=0,y2=1):
    i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def symbol(name,draw):
    """draw once into the defs, place many times with use()"""
    keep=s.out; s.out=[]; draw(); s.defs.append(f'<g id="cwb1{name}">'+''.join(s.out)+'</g>'); s.out=keep
def use(name,x,y,k=1,rot=0,flip=False,op=None): s.raw(f'<use href="#cwb1{name}" transform="translate({f1(x)} {f1(y)})'+(f' rotate({f1(rot)})' if rot else '')+f' scale({-k if flip else k:.3g} {k:.3g})"'+(f' opacity="{op}"' if op else '')+'/>')

# ================================================================== maple leaves and maple trees
HALF=[(0,-100),(9,-74),(24,-79),(17,-47),(22,-36),(45,-58),(50,-44),(76,-53),(66,-29),(92,-20),(58,-1),(62,17),(38,13),(33,28),(5,20)]
def leafsym(name,col):
    def f():
        full=HALF+[(-x,y) for x,y in HALF[:0:-1]]; d='M'+'L'.join(f'{x} {y}' for x,y in full)+'Z'
        s.path('M0 16C3 40 6 58 15 74',stroke=darken(col,.35),sw=7); s.path(d,col,col,6); s.path('M'+'L'.join(f'{x} {y}' for x,y in HALF)+'L0 20Z',mix(col,'#7a1236',.22))
        s.path('M0 18V-78M0 14L52 -34M0 14L-52 -34M0 16L44 6M0 16L-44 6',stroke=mix(col,'#fff0b8',.42),sw=4.5)
    symbol('L'+name,f)
LC={'r':'#e23b33','o':'#f4772f','a':'#ffa72e','g':'#ffcb45','c':'#b8263c'}
for k_,v in LC.items(): leafsym(k_,v)
TREES={'r':('#e8492f','#b52a3a','#ff7a45'),'o':('#f27a2e','#c94a2e','#ffa646'),'g':('#ffb02f','#dc7a2a','#ffd766'),'c':('#c9303a','#8f1f3f','#ee5a45')}
def crownsym(name,cols,seed):
    """a maple crown about 85 units in radius around 0,0, lit from the top left"""
    base,dk,lt=cols; R=random.Random(seed)
    C=[(0,0,46)]+[(60*cos(2*pi*i/9+.3)*R.uniform(.74,1.02),52*sin(2*pi*i/9+.3)*R.uniform(.8,1.0),R.uniform(22,33)) for i in range(9)]
    def f():
        un=''.join(f'<circle cx="{f1(a)}" cy="{f1(b)}" r="{f1(r)}"/>' for a,b,r in C)
        with inside(un):
            s.rect(-110,-104,220,208,dk); s.raw(f'<g fill="{base}">'+''.join(f'<circle cx="{f1(a-r*.24)}" cy="{f1(b-r*.28)}" r="{f1(r)}"/>' for a,b,r in C)+'</g>')
            L=[q for q in C if q[0]<30 and q[1]<14]
            s.raw(f'<g fill="{lt}">'+''.join(f'<circle cx="{f1(a-r*.46)}" cy="{f1(b-r*.5)}" r="{f1(r*.62)}"/>' for a,b,r in L)+'</g>'); s.raw(f'<g fill="{base}">'+''.join(f'<circle cx="{f1(a-r*.28)}" cy="{f1(b-r*.3)}" r="{f1(r*.6)}"/>' for a,b,r in L)+'</g>')
        d=''
        for _ in range(13):
            a=R.uniform(0,2*pi); q=R.uniform(.2,.95); x,y=58*q*cos(a),4+48*q*sin(a); d+=f'M{f1(x-8)} {f1(y)}q8 -10 16 0q-8 6 -16 0Z'
        s.path(d,dk,opacity=.5)
    symbol('K'+name,f)
def treesym(name,trunk='#6b3a33'):
    """a maple about 200 units tall, foot at 0,0"""
    def f(): s.path('M-10 2C-6 -30 -7 -60 -5 -92H7C6 -60 7 -30 12 2Z',trunk); s.path('M2 2C4 -30 3 -60 3 -92H7C6 -60 7 -30 12 2Z',darken(trunk,.3)); s.path('M0 -56C-10 -74 -24 -82 -34 -88M2 -50C14 -70 26 -78 36 -82',stroke=trunk,sw=6); use('K'+name,0,-126)
    symbol('T'+name,f)
for k_,v in TREES.items():
    for j in (0,1): crownsym(f'{k_}{j}',v,f'{k_}{j}'); treesym(f'{k_}{j}')

# ================================================================== sky
s.sky('#123a5a','#2c7690','#6fb3ae','#ffdcb0','#ffdcb0')
SX,SY=318,196; d=''
for i in range(20):
    a,b=2*pi*(i+.2)/20,2*pi*(i+.7)/20; d+=f'M{SX} {SY}L{f1(SX+1700*cos(a))} {f1(SY+1700*sin(a))}L{f1(SX+1700*cos(b))} {f1(SY+1700*sin(b))}Z'
s.path(d,'#ffe7b0',opacity=.11)
s.circle(SX,SY,420,glow('#ffdf9a',.85)); s.circle(SX,SY,112,'#ffe9a3',opacity=.45); s.circle(SX,SY,82,'#ffd04a'); s.path(f'M{SX-58} {SY-16}A60 60 0 0 1 {SX-12} {SY-58}',stroke='#fff3bf',sw=10)
def cloud(x,y,P,col='#fff1dc',sh='#f0b9a0',k=1.0):
    C=[(x+a*k,y-b*k,r*k) for a,b,r in P]; un=''.join(f'<circle cx="{f1(a)}" cy="{f1(b)}" r="{f1(r)}"/>' for a,b,r in C); x0=min(a-r for a,b,r in C)-20; x1=max(a+r for a,b,r in C)+20; y0=min(b-r for a,b,r in C)-20
    with inside(f'<rect x="{f1(x0)}" y="{f1(y0)}" width="{f1(x1-x0)}" height="{f1(y-y0)}"/>'):
        with inside(un): s.rect(x0,y0,x1-x0,y-y0,sh); s.raw(f'<g fill="{col}">'+''.join(f'<circle cx="{f1(a-r*.16)}" cy="{f1(b-r*.20)}" r="{f1(r)}"/>' for a,b,r in C)+'</g>')
cloud(1210,150,[(-150,22,42),(-90,56,62),(-6,82,80),(80,58,66),(150,24,44)],k=.92)
cloud(560,96,[(-90,16,30),(-44,40,44),(14,52,50),(70,28,36)],k=.8,col='#ffe9cf')

def goose(x,y,k,up=1):
    with s.at(x,y,k): s.path(f'M-34 2C-16 -6 6 -8 22 -5C34 -10 44 -14 52 -13C50 -6 40 -2 30 2C14 9 -10 9 -34 2Z','#fff1dc'); s.path(f'M-4 -4C-10 {-22*up} -20 {-34*up} -34 {-40*up}C-18 {-38*up} 6 {-26*up} 14 -4Z','#f0cfae')
for i,(x,y) in enumerate(((818,62),(782,74),(746,82),(708,98),(796,42),(768,30))): goose(x,y,.42,1 if i%2 else -.7)

# ================================================================== far hills with woods
def ridge(f,x0,x1,r0,r1,step,col,dk,seed):
    """a far wooded hill: one row of round tree tops that fills down to the bottom; f(x) = height of the skyline"""
    R=random.Random(seed); s.path(f'M{x0} {f1(f(x0)+r1)}'+''.join(f'L{f1(x0+(x1-x0)*i/24)} {f1(f(x0+(x1-x0)*i/24)+r1)}' for i in range(25))+f'V1004H{x0}Z',dk); x=x0; C=[]
    while x<x1: r=R.uniform(r0,r1); C.append((x,f(x)+r+R.uniform(-6,6),r)); x+=step*R.uniform(.78,1.2)
    s.raw(f'<g fill="{dk}">'+''.join(f'<circle cx="{f1(a)}" cy="{f1(b)}" r="{f1(r)}"/>' for a,b,r in C)+'</g>'); s.raw(f'<g fill="{col}">'+''.join(f'<circle cx="{f1(a-r*.16)}" cy="{f1(b-r*.16)}" r="{f1(r*.86)}"/>' for a,b,r in C)+'</g>')
def woods(f,spans,k0,k1,rows,seed,mixw='rrooogcg'):
    """maples standing row behind row on a slope; they grow toward the viewer"""
    R=random.Random(seed)
    for j in range(rows):
        u=j/max(1,rows-1); k=k0+(k1-k0)*u; st=k*98; dy=k*46
        y0=0 if j==0 else y0+dy
        for a,b in spans:
            x=a+R.uniform(0,st)
            while x<b: use('K'+R.choice(mixw)+R.choice('01'),x,f(x)+y0+k*60+R.uniform(-6,6),k*R.uniform(.9,1.12),flip=False); x+=st*R.uniform(.8,1.15)
HILL=lambda x: 330-150*math.exp(-((x-810)/370)**2)-62*math.exp(-((x-1580)/210)**2)
ridge(lambda x:268-58*sin((x+140)/330)-20*sin(x/110),-20,1620,14,22,22,'#8b8fb0','#777ba0',4)
ridge(lambda x:300-84*sin((x-520)/400)-14*sin(x/90),-20,1620,18,28,26,'#c0727a','#a55a6e',5)
s.path('M-20 1004'+''.join(f'L{x} {f1(HILL(x)+16)}' for x in range(-20,1640,40))+'V1004Z','#b5382f')
woods(HILL,((-30,640),(990,1640)),.32,.78,10,6)

# ================================================================== the staircase of locks, seen from below: one-point perspective
XV,YV,S0,CAM,HC,RISE,GAP=750,150,56,2.0,9.02,2.0,.47
T_=lambda k:1+k*GAP
def F(X,Y,t): q=S0/t; return XV+q*(X+CAM),YV+q*(HC-Y)
def FP(pts,col,**k): s.poly([F(*p) for p in pts],col,**k)
GR,GRD,GRL='#a9c95c','#6f9e4e','#cfe07c'; ST,STD,STL,COP='#86a7b4','#5f8193','#a9c5cd','#e3ecea'; WD,WDD,WDL='#9a5a3a','#6d3a2c','#c98350'
def flat(k,x0=-9,x1=11):
    """the level ground of one step with its lock chamber full of water"""
    Y,a,b=(k+1)*RISE,T_(k),T_(k+1); FP([(x0,Y,a),(x0,Y,b),(x1,Y,b),(x1,Y,a)],GR)
    for X in (-1,1): FP([(X*3.3,Y,a),(X*3.3,Y,b),(X*4.3,Y,b),(X*4.3,Y,a)],'#f0cf94'); FP([(X*2.45,Y,a),(X*2.45,Y,b),(X*3.3,Y,b),(X*3.3,Y,a)],COP)
    w=Y-.42; FP([(-2.5,Y,a),(-2.5,Y,b),(2.5,Y,b),(2.5,Y,a)],STD); FP([(-2.5,w,a),(-2.5,w,b),(2.5,w,b),(2.5,w,a)],s.grad('#8fe0dc','#45b7c4','#2b96ac'))
    R=random.Random(k+5)
    for _ in range(9): t=a+(b-a)*R.uniform(.12,.92); X=R.uniform(-2.1,1.5); u=R.uniform(.4,1.0); p,q=F(X,w,t),F(X+u,w,t); s.line(*p,*q,'#d8fbf2',max(2,3.4/t))
def front(k,x0=-9,x1=11):
    """the front of one step: stone wall and lock gate, grass on both sides"""
    Y0,Y1,t=k*RISE,(k+1)*RISE,T_(k); q=S0/t; n=t-.05
    for a,b in ((x0,-4.2),(4.2,x1)): FP([(a,Y1,t),(b,Y1,t),(b+(.35 if a<0 else -.35),Y0,n),(a,Y0,n)],GRD); FP([(a,Y1,t),(b,Y1,t),(b,Y1-.13,t),(a,Y1-.13,t)],GRL)
    for a,b in ((-4.3,-2.5),(2.5,4.3)):
        FP([(a,Y1,t),(b,Y1,t),(b,Y0-.4,t),(a,Y0-.4,t)],ST)
        for j in range(4):
            yy=Y0+.05+j*.5
            for i in range(3): X=a+(i*.62 if j%2 else i*.62-.3); X0,X1=max(a,X+.04),min(b,X+.56); FP([(X0,yy+.42,t),(X1,yy+.42,t),(X1,yy+.05,t),(X0,yy+.05,t)],(STL,mix(ST,STL,.4),ST)[(i+j*2+k)%3]) if X1-X0>.1 else None
        FP([(b-.34 if a<0 else a+.0,Y1,t),(b if a<0 else a+.34,Y1,t),(b if a<0 else a+.34,Y0-.4,t),(b-.34 if a<0 else a,Y0-.4,t)],STD if a<0 else COP)
        FP([(a-.1,Y1+.14,t),(b+.1,Y1+.14,t),(b+.1,Y1-.12,t),(a-.1,Y1-.12,t)],COP)
    # the two leaves of the gate
    FP([(-2.5,Y1+.1,t),(2.5,Y1+.1,t),(2.5,Y0-.4,t),(-2.5,Y0-.4,t)],WDD); FP([(-2.42,Y1+.1,t),(-.06,Y1+.1,t),(-.06,Y0-.4,t),(-2.42,Y0-.4,t)],WD); FP([(.06,Y1+.1,t),(2.42,Y1+.1,t),(2.42,Y0-.4,t),(.06,Y0-.4,t)],mix(WD,WDD,.35))
    for X in (-1.95,-1.48,-1.0,-.53,.53,1.0,1.48,1.95): s.line(*F(X,Y1,t),*F(X,Y0-.4,t),WDD,max(1.6,2.8/t))
    for yy in (.32,1.25): FP([(-2.5,Y0+yy+.2,t),(2.5,Y0+yy+.2,t),(2.5,Y0+yy-.04,t),(-2.5,Y0+yy-.04,t)],WDL); 
    # water squirts through and foams at the foot
    for X,h in ((-1.35,1.0),(1.35,1.0),(0,1.5)):
        (a,b),(e,g)=F(X-.16,Y0+h,t),F(X+.16,Y0+h,t); (a2,b2),(e2,g2)=F(X-.42,Y0-.35,n),F(X+.42,Y0-.35,n); s.path(f'M{f1(a)} {f1(b)}Q{f1(a)} {f1(b+(b2-b)*.3)} {f1(a2)} {f1(b2)}H{f1(e2)}Q{f1(e)} {f1(g+(g2-g)*.3)} {f1(e)} {f1(g)}Z','#e9fffa'); s.path(f'M{f1((a+e)/2)} {f1(b+2)}Q{f1((a+e)/2+1)} {f1(b+(b2-b)*.4)} {f1((a2+e2)/2+q*.1)} {f1(b2)}',stroke='#8fdce0',sw=max(1.6,3/t))
def beam(k,right=6.2):
    """balance beams: long arms that push the gates open, with white ends"""
    Y,t=(k+1)*RISE,T_(k)-.02; q=S0/t
    for e in (-1,1):
        for X in (e*.5,e*2.2): s.line(*F(X,Y+.1,t),*F(X,Y+.62,t),WDD,q*.12)
        E=right if e>0 else 6.2; P=[(e*.12,Y+.92,t),(e*E,Y+.92,t),(e*E,Y+.46,t),(e*.12,Y+.56,t)]; FP(P,'#16384a'); FP([(e*(E-1.3),Y+.92,t),(e*E,Y+.92,t),(e*E,Y+.46,t),(e*(E-1.3),Y+.48,t)],'#ffffff'); FP([(e*.12,Y+.92,t),(e*(E-1.3),Y+.92,t),(e*(E-1.3),Y+.80,t),(e*.12,Y+.80,t)],'#3f6a80')
def hut(x,y,k,col,text,smoke=True):
    """a lock keeper's hut; x,y = middle of its foot; the sign keeps one size so that it stays readable"""
    dk,dd,lt=darken(col,.26),darken(col,.45),lighten(col,.38); rf,rd,rl=mix(col,'#1b1140',.42),mix(col,'#1b1140',.60),mix(col,'#ffffff',.18)
    with s.at(x,y,k):
        s.ellipse(14,2,98,11,'#3f6b3a',opacity=.55)
        if smoke:
            for a,b,r in ((40,-196,10),(52,-214,14),(70,-236,18)): s.circle(a,b,r,'#fff1dc',opacity=.9)
        s.rect(27,-186,20,44,'#a34a3a'); s.rect(39,-186,8,44,'#7d3233'); s.rect(23,-191,28,10,CREAM,r=2)
        s.rect(-62,-96,106,96,col); s.poly([(44,-96),(68,-92),(68,-7),(44,0)],dk)
        for u in (-46,-30,-14,2,18,34): s.line(u,-92,u,-3,dk,2)
        s.rect(-62,-9,106,9,'#cfdde0'); s.poly([(44,-9),(68,-15),(68,-7),(44,0)],'#8fa9b4')
        s.path('M-52 0V-56a17 17 0 0 1 34 0V0Z',CREAM); s.path('M-47 0V-55a12 12 0 0 1 24 0V0Z',dd); s.circle(-28,-28,3,GOLD)
        s.rect(-6,-72,40,36,CREAM,r=2); s.rect(-2,-68,32,28,'#ffe28a'); s.rect(12,-68,4,28,CREAM); s.rect(-2,-56,32,4,CREAM); s.rect(-9,-36,46,9,'#7a4a34',r=2)
        for u in (-4,5,14,23,31): s.circle(u,-38,5,'#ff7f6a' if u%2 else '#ffffff')
        s.poly([(-76,-90),(-54,-150),(40,-150),(58,-90)],rf); s.poly([(40,-150),(58,-90),(82,-86),(60,-145)],rd); s.rect(-56,-154,98,8,rl,r=3); s.rect(-78,-94,138,8,rl,r=3); s.poly([(58,-94),(83,-90),(83,-83),(58,-86)],rf)
    sx,sy=x-9*k,y-121*k
    s.rect(sx-59,sy-22+4,118,44,NIGHT,r=8,opacity=.35); s.rect(sx-59,sy-22,118,44,CREAM,r=8); s.label(sx,sy,text,size=34,color=INK,weight=800)
def keeper(x,y,h,coat,skin,hair,style='short',pose='wave',flip=False):
    """a small lock keeper, feet at x,y, h units tall"""
    dk=darken(coat,.28); 
    with s.at(x,y,h/100,flip=flip):
        s.ellipse(4,1,26,5,'#3f6b3a',opacity=.55)
        for u in (-11,2): s.rect(u,-30,10,24,'#2b3f63'); s.path(f'M{u-1} 0V-9h12V-2q0 2 -2 2Z','#23182f')
        if pose=='wave': s.path('M-14 -60Q-28 -50 -20 -36',stroke=dk,sw=10); s.circle(-19,-34,5.5,skin)
        if pose=='push': s.path('M-12 -58Q-30 -54 -36 -44',stroke=dk,sw=10); s.circle(-37,-43,5.5,skin)
        s.path('M-15 -66C-20 -52 -22 -36 -23 -22H23C22 -36 20 -52 15 -66Q0 -74 -15 -66Z',coat); s.path('M23 -22C22 -36 20 -52 15 -66L6 -69C12 -52 13 -36 10 -22Z',dk); s.line(-2,-62,-2,-26,dk,2)
        for v in (-54,-44,-34): s.circle(-6,v,2,GOLDL)
        if pose=='wave': s.path('M14 -60Q30 -66 30 -84',stroke=coat,sw=10); s.circle(30,-89,6,skin)
        if pose=='push': s.path('M10 -56Q-10 -46 -30 -45',stroke=coat,sw=10); s.circle(-32,-45,5.5,skin)
        if style=='long': s.path('M-16 -92C-27 -80 -24 -62 -22 -50Q-14 -48 -10 -56L-9 -84ZM16 -92C27 -80 24 -62 22 -50Q14 -48 10 -56L9 -84Z',hair)
        s.circle(0,-82,16,skin); s.path('M4 -66.500A16 16 0 0 0 12 -92.500A22 22 0 0 1 4 -66.500Z',darken(skin,.2))
        s.path('M-17 -84C-18 -104 18 -104 17 -84Q10 -92 0 -92T-17 -84Z',hair)
        s.path('M-19 -90C-18 -112 18 -112 19 -90Z',dk); s.rect(-24,-93,48,6,coat,r=3)
        for u in (-6,5): s.ellipse(u,-81,2.4,3.2,NIGHT)
        if style=='beard': s.path('M-15 -80C-14 -60 14 -60 15 -80Q8 -74 0 -75T-15 -80Z',hair)
        s.path('M-5 -73q5 5 10 0',stroke='#7a1f3a',sw=2.6)
for k in (3,2,1,0):
    flat(k,-8 if k==3 else -10,9 if k==3 else 12)
    if k==2:
        for n,X,t_,z in (('Tr1',-8.8,2.2,.42),('To0',-6.6,2.3,.40),('Tg0',9.4,2.25,.40),('Tr0',11.0,2.1,.44)): a,b=F(X,6,t_); use(n,a,b,z)
        a,b=F(5.6,6,2.04); hut(a,b,.80,RED,'Lock 1'); a,b=F(-4.9,6,2.0); keeper(a+22,b+2,60,RED,SKIN[3],'#1d1020',flip=True)
    if k==1:
        for n,X,t_,z in (('Tc0',-9.4,1.86,.54),('To0',7.6,1.84,.52),('Tc1',10.0,1.74,.58)):
            a,b=F(X,4,t_); use(n,a,b,z)
        a,b=F(-6.0,4,1.60); hut(a,b,.86,YEL,'Lock 2',smoke=False); a,b=F(-3.6,4,1.57); keeper(a,b,78,YEL,SKIN[1],'#8a4a24','beard')
    if k==0:
        for n,X,t_,z in (('Tg1',7.6,1.36,.78),('Tr1',11.2,1.3,.86)): a,b=F(X,2,t_); use(n,a,b,z)
        a,b=F(-6.0,2,1.20); hut(a-6,b+4,.98,BLU,'Lock 3',smoke=False); a,b=F(-3.75,2,1.13); keeper(a,b,94,BLU,SKIN[2],'#2a1430','long')
    front(k,-8 if k==3 else -10,9 if k==3 else 12); beam(k,6.2 if k else 4.8)

# ================================================================== lock 4: the quay behind the boat, walls, water and the gate to the last lock
QE=692; TE=.935                                                                            # front edge of the quay
s.path(f'M-2 640H1372L1404 {QE}H-2Z','#f0cf94'); s.path(f'M-2 640H1372L1378 650H-2Z','#d9b27a')
for x in range(-60,1420,74): a=750+(x-750)*.948; s.path(f'M{f1(a)} 650L{x} {QE}',stroke='#d9b27a',sw=3)
# right: the lower ground of the last lock
LG=806
s.path(f'M1372 640L1404 {QE}V{LG}H1604V640Z',GRD); s.path(f'M1404 {QE}V{LG}H1604V716Q1500 700 1404 {QE}Z',GR); s.path(f'M1404 760H1604V{LG}H1404Z','#f0cf94')
s.rect(-2,QE,1406,16,COP); s.rect(-2,QE+13,1406,5,'#a9bfc6')
s.poly([(716,640),(1008,640),(1026,QE+18),(712,QE+18)],COP); s.poly([(724,640),(1000,640),(1014,QE+20),(722,QE+20)],s.grad('#8fe0dc','#3fb4c4'))
for x in (788,870,946): s.ellipse(x,652,34,9,'#eafffb'); s.rect(1402,LG,204,15,COP); s.rect(1402,LG+12,204,5,'#a9bfc6')
def courses(x0,x1,y0,y1,h,w,seed,cols=(ST,mix(ST,STL,.45),STL,mix(ST,STD,.35))):
    """stone blocks"""
    s.rect(x0,y0,x1-x0,y1-y0,STD); R=random.Random(seed); j=0; y=y0+3
    while y<y1:
        x=x0-w*(.5 if j%2 else 0)
        while x<x1: a,b=max(x0,x+2),min(x1,x+w-2); (b-a>4) and s.rect(a,y,b-a,min(h-4,y1-y),R.choice(cols),r=3); x+=w
        y+=h; j+=1
W4F,W4N,W5F,W5N=812,850,896,930                                                                 # water lines: lock 4 far and near, last lock far and near
GX0,GX1,GX2=1290,1322,1344                                                                    # the lower gate: far edge, near edge, end grain
courses(-2,GX1,QE+18,W4F+4,27,66,1); courses(GX2-30,1604,LG+17,W5F+4,27,66,2)
FLO=962
s.rect(-2,W4F,GX1+2,W4N-W4F+2,s.grad('#9be6df','#5fc6cc')); s.rect(GX2-30,W5F,300,W5N-W5F+2,s.grad('#9be6df','#5fc6cc'))
s.path(f'M-2 {W4F}H{GX0}',stroke='#3f97a6',sw=5,opacity=.6); s.path(f'M{GX2} {W5F}H1604',stroke='#3f97a6',sw=5,opacity=.6)

# ================================================================== the photo: a chestnut horse on a green hill
HB,HD,HDD,HL='#b5622f','#8f4524','#6d3120','#d98a4a'; MN,MND,MNL='#4a2338','#321528','#7a3f55'
def horse_photo():
    """picture area 360 x 300, top left at 0,0"""
    s.rect(0,0,360,300,s.grad('#3f9fe8','#8fd3f5','#e6f6e0'))
    s.circle(52,54,26,'#ffe07a'); s.circle(52,54,40,'#fff2b8',opacity=.35)
    s.raw('<g fill="#ffffff">'); s.path('M262 62a17 17 0 0 1 8 -32a24 24 0 0 1 44 -4a19 19 0 0 1 26 36Z','#ffffff'); s.raw('</g>')
    s.path('M0 196C50 166 110 168 170 190C240 166 310 170 360 192V300H0Z','#8ccf6a'); s.path('M0 226C80 200 190 214 360 208V300H0Z','#5fb457')
    for x in (4,60,300,350): s.rect(x-5,186,10,58,'#fff3dc',r=3); s.rect(x+1,186,4,58,'#d9c1a4',r=2)
    for y in (198,220): s.path(f'M-4 {y}L64 {y-3}M296 {y-2}L364 {y+2}',stroke='#fff3dc',sw=7)
    # far ear
    s.path(curve([(158,72,1),(156,44),(172,14,1),(186,40),(186,76,1)]),HD)
    # neck and shoulder
    neck=[(140,76,1),(112,82),(80,106),(54,146),(34,194),(10,238),(-20,262),(-24,310,1),(232,310,1),(226,284),(206,256),(190,230),(182,206),(186,190,1),(150,130)]
    s.path(curve(neck),HB)
    with inside(curve(neck)):
        s.path(curve([(196,190),(166,190),(150,214),(158,250),(182,290),(190,320),(260,320),(250,240)]),HD); s.path(curve([(92,316),(100,286),(130,262),(168,262),(190,280),(200,320)]),HD,opacity=.55)
        s.path('M58 176C40 214 22 244 -10 268',stroke=HL,sw=12,opacity=.7)
    # head
    head=[(142,70,1),(160,58),(182,60),(204,78),(226,108),(250,142),(274,174),(294,198),(302,216),(299,234),(288,243),(276,246),(268,256),(252,258),(236,248),(218,236),(198,232),(176,228),(156,212),(142,184),(134,146),(132,104)]
    hp=curve(head); s.path(hp,HB)
    with inside(hp):
        s.path(curve([(128,150),(150,176),(180,190),(212,196),(240,212),(262,232),(300,240),(296,270),(120,270)]),HD)                              # lower half in shade
        s.path(curve([(170,150),(196,148),(214,170),(208,198),(184,212),(158,204),(150,176)]),mix(HB,HL,.35),opacity=.55)                              # round cheek
        s.path(curve([(186,52),(204,76),(228,108),(252,142),(276,174),(300,206),(296,214),(276,194),(250,166),(222,130),(200,100),(188,86),(178,74)]),'#fff6ea')    # white blaze
        s.path(curve([(264,176),(290,196),(306,216),(304,240),(286,248),(266,240),(256,214),(256,192)]),mix(HDD,'#2a1220',.25))                        # dark, soft nose
        s.path('M156 104C148 124 148 148 156 168',stroke=HL,sw=8,opacity=.55)
    s.path(curve([(272,204),(282,199),(291,206),(286,216),(275,214)]),'#23101c'); s.path('M298 232C282 234 266 230 252 222',stroke='#23101c',sw=4.5)       # nostril and mouth
    s.path('M252 222q-7 -1 -9 -7',stroke='#23101c',sw=4); s.path('M268 190q8 -4 15 0',stroke='#a06a62',sw=4)
    # eye
    s.path(curve([(184,122),(196,108),(214,110),(222,124),(212,138),(194,138)]),HDD); s.ellipse(203,123,14,15,'#1c0d1f'); s.circle(208,117,5.2,'#ffffff'); s.circle(198,130,2.6,'#ffffff',opacity=.8)
    s.path('M184 118C192 103 212 101 223 118',stroke='#23101c',sw=5)
    s.ellipse(190,166,15,9,'#ff8f7a',opacity=.45)
    # near ear
    s.path(curve([(132,84,1),(126,52),(138,16,1),(158,42),(164,74,1)]),HB); s.path(curve([(140,76,1),(136,52),(140,32,1),(151,50),(154,72,1)]),'#f2a08a')
    # mane, blown back by the wind
    mane=[(166,66,1),(146,60),(120,66),(98,84),(74,92),(44,86,1),(60,104),(36,118),(6,116,1),(26,136),(4,156),(-24,158,1),(4,176),(-14,204),(-40,212,1),(0,222),(26,212),(52,186),(70,156),(92,132),(118,116),(136,100)]
    s.path(curve(mane),MN)
    with inside(curve(mane)): s.path('M150 72C110 84 80 110 58 142C40 170 20 196 -14 212',stroke=MNL,sw=9); s.path('M128 104C96 118 76 142 60 168C46 190 24 206 0 218',stroke=MND,sw=10); s.path('M110 80C90 94 70 100 52 98M70 118C52 128 34 130 18 126',stroke=MNL,sw=6)
    s.path(curve([(144,60,1),(164,48),(186,56),(200,74),(206,98,1),(192,88),(190,106,1),(176,92),(168,102,1),(158,84),(148,74)]),MN); s.path('M158 60C174 64 186 74 193 86',stroke=MNL,sw=5)

# ================================================================== the boat
BX0,BX1=24,1272
rim=[(BX0,706),(120,724),(300,732),(650,734),(1000,732),(1140,725),(1226,708),(BX1,686)]
low=[(1262,744),(1226,816),(1168,884)]; lft=[(118,884),(70,850),(38,784)]
HULL=curve([(x,y,1) if i in (0,len(rim)-1) else (x,y) for i,(x,y) in enumerate(rim)]+low[:2]+[(*low[2],1),(*lft[0],1)]+lft[1:])
RIM=curve(rim,False); V1,V2,V3,VL='#6a4fe6','#4a34b4','#33238a','#a08cff'
def boat():
    s.path(f'M{BX0+36} 694H{BX1-86}L{BX1-18} 700L1226 712L1140 728L650 736L300 734L120 726L{BX0+6} 708Z','#c98a4e')                       # deck, seen from a little above
    with inside(f'M{BX0+36} 694H{BX1-86}L{BX1-18} 700L1226 712L1140 728L650 736L300 734L120 726L{BX0+6} 708Z'):
        for i in range(-3,30): x=i*48; s.path(f'M{f1(750+(x-750)*.94)} 690L{f1(750+(x-750)*1.0)} 742',stroke='#a5683a',sw=3)
        s.rect(0,690,1300,8,'#a5683a',opacity=.7)
    s.path(HULL,V1)
    with inside(HULL):
        s.path(f'M-2 796H1300V900H-2Z',V3); s.path('M1080 690C1190 730 1200 800 1130 900H1300V680Z',V2); s.path('M1150 796H1300V900H1090Z',darken(V3,.25))
        s.rect(-2,786,1300,10,GOLD); s.path('M1172 786H1300V796H1168Z',GOLDD)
        s.path(f'M{BX0+18} 744C{BX0+22} 760 {BX0+30} 772 {BX0+36} 780',stroke=VL,sw=8)
    with inside(HULL):
        for i in range(1,27):
            x=66+i*44; y=765-9*abs((x-650)/560)**3; s.path(f'M{x-19} {f1(y)}L{x} {f1(y-12)}L{x+19} {f1(y)}L{x} {f1(y+12)}Z',VL if x<1130 else '#7a63e0'); s.path(f'M{x-9} {f1(y)}L{x} {f1(y-5.5)}L{x+9} {f1(y)}L{x} {f1(y+5.5)}Z',V2 if x<1130 else V3); s.circle(x+22,y,4.4,GOLD if x<1130 else GOLDD)
    s.path(RIM,stroke='#8f5a34',sw=20,cap='butt'); s.raw('<g transform="translate(0 -3)">'); s.path(RIM,stroke='#ffd9a0',sw=12,cap='butt'); s.raw('</g>')

# ------------------------------------------------------------------ clue cards: small grids that show where in the photo a clue was found
CLUES=['10 20*','01 10 00*11*','21 11*','20 21 31*','32 31*22*','22 21*12*','02 12 11*','12 02*22','30 00*31*','32 22*','10 20 21*11*','21 31 32*'] # column and row on a 4 x 3 grid, * = weaker
CW,CH=57,56
def cardsym(name,col):
    def f():
        s.rect(-CW/2-1,-CH-1,CW+2,CH+30,darken(col,.55),r=5); s.rect(-CW/2,-CH,CW,CH+28,'#fffaf0',r=4)
        cw,ch=(CW-8)/4,(CH-5)/3; P={}
        for q in CLUES[int(name[1:])].replace('*','* ').split(): P[(int(q[0]),int(q[1]))]=.52 if q.endswith('*') else 1
        for i in range(4):
            for j in range(3): v=P.get((i,j),.15); s.rect(-CW/2+4+i*cw+.8,-CH+4+j*ch,cw-1.6,ch-1.8,mix('#fffaf0',col,v),r=2)
    symbol('c'+name,f)
CR=[('r',RED,'#e2322c'),('y',YEL,'#e08a00'),('b',BLU,'#1f6fd8'),('g',GRN,'#129a4e')]
for n_,_,q in CR:
    for i in range(12): cardsym(f'{n_}{i}',q)
WC,HC_=138,88
def crate(x,y,col,n_,front=True):
    """a small crate with exactly 12 clue cards in two rows; x = middle, y = foot"""
    dk,dd,lt=darken(col,.26),darken(col,.55),lighten(col,.32); X0,X1=x-WC/2,x+WC/2; T=y-HC_; R=random.Random(n_)
    s.poly([(X0+8,T),(X0+22,T-16),(X1+14,T-16),(X1,T)],dd)
    for j in range(6):                                                    # back to front
        for i in (0,1): s.raw(f'<use href="#cwb1c{n_}{(((5-j)*2+i)*5+'rybg'.index(n_)*3)%12}" transform="translate({f1(x-31+i*62+(5-j)*1.4+R.uniform(-1.2,1.2))} {f1(T+14-(5-j)*11.5)}) rotate({f1(R.uniform(-3,3))})"/>')
    s.poly([(X1,T),(X1+14,T-16),(X1+14,y-16),(X1,y)],dk); s.poly([(X1,T),(X1+14,T-16),(X1+14,T-8),(X1,T+9)],col)
    s.rect(X0,T,WC,HC_,dk,r=3)
    for j in range(3): yy=T+j*(HC_/3); s.rect(X0,yy,WC,HC_/3-4,col,r=3); s.rect(X0,yy,WC,5,lt,r=2)
    for u in (X0,X1-17): s.rect(u,T,17,HC_,mix(col,dk,.35),r=2); s.rect(u,T,5,HC_,lt,r=2); [s.circle(u+9.5,T+13+j*31,2.8,dd) for j in range(3)]
    s.circle(x,y-HC_/2+1,27,'#fff6e4'); s.circle(x-3,y-HC_/2-3,10.5,'none',stroke=dd,sw=6); s.line(x+5,y-HC_/2+6,x+13,y-HC_/2+15,dd,8)            # a magnifying glass: clues inside

# ------------------------------------------------------------------ bushes, grass and fallen leaves on the right bank
def tuft(x,y,k,q1='#5b8f45',q2='#cfe07c'):
    for dx,h,l,q in ((-9,17,-9,q1),(9,16,9,q1),(-3,24,-2,q2),(4,20,5,q1)): s.path(f'M{f1(x+(dx*.5-3)*k)} {y}Q{f1(x+dx*.5*k)} {f1(y-h*.6*k)} {f1(x+(dx*.5+l)*k)} {f1(y-h*k)}Q{f1(x+(dx*.5+4)*k)} {f1(y-h*.5*k)} {f1(x+(dx*.5+3)*k)} {y}Z',q)
for n,x,y,z in (('g1',1236,592,.36),('r0',1396,602,.42),('o1',1446,622,.36),('c0',1186,560,.34),('o0',1210,618,.30)): use('K'+n,x,y,z)
for x,y,k in ((1230,474,1.1),(1290,506,1.2),(1420,520,1.2),(1452,700,1.3),(1580,744,1.3),(1410,742,1.1),(1500,560,1.1),(1210,520,1.0),(1370,470,1.0)): tuft(x,y,k)
def lying(x,y,k,rot,q): s.raw(f'<use href="#cwb1L{q}" transform="translate({x} {y}) scale({k} {k*.5:.3g}) rotate({rot})"/>')
for x,y,k,r,q in ((1250,508,.20,30,'r'),(1396,488,.22,160,'a'),(1430,722,.26,20,'r'),(1590,776,.26,200,'g'),(1418,786,.24,110,'o'),(1222,676,.24,60,'a'),(1392,678,.24,-40,'r')):
    lying(x,y,k,r,q)

# ================================================================== hut 4 and Chip, the keeper of lock 4
hut(1296,664,.98,GRN,'Lock 4',smoke=False)
CX,CY,CS=1058,456,272; K=CS/200; CTILT=-4; GD=darken(GRN,.12)
W=lambda u,v:(CX+K*(u*cos(rad(CTILT))-v*sin(rad(CTILT))),CY+K*(u*sin(rad(CTILT))+v*cos(rad(CTILT))))
s.ellipse(CX+6,684,120,12,'#8a5a34',opacity=.45)
s.chip(CX,CY,CS,arms=False,color=GRN,shoes='#ff8a3d',mood='happy',look=(-7,4),shadow=False,rotate=CTILT)
with s.at(CX,CY,K,CTILT):                                                  # the keeper's cap
    s.path('M-80 -100C-96 -150 -62 -184 2 -184C66 -184 96 -150 82 -100Z','#1d4a63'); s.path('M34 -180C78 -170 94 -140 82 -100H46C62 -130 58 -160 34 -180Z','#123244'); s.path('M-72 -140C-66 -162 -44 -172 -20 -175',stroke='#5f93ab',sw=7)
    s.rect(-86,-116,172,22,GOLD,r=6); s.rect(44,-116,42,22,GOLDD,r=6); s.path('M-90 -99C-86 -74 -40 -66 0 -68C40 -66 86 -74 90 -99Q0 -92 -90 -99Z','#0e2836'); s.path('M-70 -86Q-40 -76 -4 -76',stroke='#4b7488',sw=5)
    s.raw('<use href="#cwb1Lg" transform="translate(0 -142) scale(.27)"/>')

boat()
# ------------------------------------------------------------------ the photo of the horse, tied to the deck
PX,PY,PW,PH_=70,330,384,372
with s.at(PX+PW/2,PY+PH_/2,1,-2):
    s.path(f'M{-PW/2+40} {PH_/2-30}L{-PW/2+22} {PH_/2+14}M{PW/2-40} {PH_/2-30}L{PW/2-20} {PH_/2+16}',stroke='#7a4630',sw=18)
    s.rect(-PW/2+12,-PH_/2+12,PW,PH_,NIGHT,r=14,opacity=.35); s.rect(-PW/2,-PH_/2,PW,PH_,'#fffaf0',r=14); s.path(f'M{PW/2-6} {-PH_/2+10}V{PH_/2-14}a8 8 0 0 1 -8 8H{-PW/2+12}',stroke='#e3cfb6',sw=8)
    with s.at(-PW/2+16,-PH_/2+16,(PW-32)/360):
        with inside('<rect x="0" y="0" width="360" height="300" rx="6"/>'): horse_photo(); s.path('M0 0H120L20 300H0Z','#ffffff',opacity=.10)
    s.rect(-PW/2-10,PH_/2-15,PW+20,21,'#8f5a34',r=6); s.rect(-PW/2-10,PH_/2-15,PW+20,8,'#e0a362',r=4)
# ------------------------------------------------------------------ three crates on board, the fourth on its way
CRX=(546,697,848); CRY=726
s.path(f'M{CRX[0]-80} {CRY-4}H{CRX[2]+96}L{CRX[2]+80} {CRY+6}H{CRX[0]-66}Z','#7a4630',opacity=.5)
for x,(n_,q,_) in zip(CRX,CR): crate(x,CRY,q,n_)
G4X,G4Y=1036,706
s.ellipse(G4X+8,727,82,8,'#5a3020',opacity=.55)
crate(G4X,G4Y,GRN,'g')
HLx,HRx=(G4X-WC/2-3,G4Y-52),(G4X+WC/2+12,G4Y-56)
def arm(p,b,q): s.path(f'M{f1(p[0])} {f1(p[1])}Q{f1(b[0])} {f1(b[1])} {f1(q[0])} {f1(q[1])}',stroke=GD,sw=17*K)
def fist(x,y,k,rot=0,flip=False):
    """a white glove closed round an edge"""
    with s.at(x,y,k,rot,flip):
        s.circle(1,2,18.5,'#ffffff'); s.path('M-13 14a18.5 18.5 0 0 0 29 1',stroke='#d9d3ee',sw=5)
        for v in (-12.5,-4.3,4,12.3): s.rect(-3,v-4.6,23,9.2,'#ffffff',r=4.6)
        for v in (-8.4,0,8.2): s.line(3,v,16,v,'#cfc6ea',2.6)
arm(W(-94,22),(898,650),HLx); arm(W(94,22),(1218,640),HRx); fist(*HLx,K*1.02); fist(*HRx,K*1.02,flip=True)

# the label on a string
s.path(f'M{G4X-WC/2+20} {G4Y-6}C{G4X-90} 742 {G4X-104} 756 {G4X-106} 784',stroke=CREAM,sw=5)
with s.at(G4X+16,790,1,-2.5):
    TG='M-122 -31H134a8 8 0 0 1 8 8V23a8 8 0 0 1 -8 8H-122L-150 8V-8Z'
    s.raw('<g transform="translate(5 8)">'); s.path(TG,NIGHT,opacity=.4); s.raw('</g>'); s.path(TG,CREAM); s.path('M134 -31a8 8 0 0 1 8 8V23a8 8 0 0 1 -8 8H-122L-134 21H124a8 8 0 0 0 8 -8V-31Z','#e6cda6'); s.circle(-128,0,8,'#8a5a34'); s.circle(-128,0,4,V1)
    s.label(7,-3,'12 new clues',size=43,color=INK,weight=800)

# ================================================================== the cut through the canal: water in front, stone floor below
courses(1322,1404,QE+18,W5F+2,27,66,7)
FAR=(mix(ST,'#1f8ea3',.55),mix(ST,'#1f8ea3',.62),mix(STL,'#1f8ea3',.55),mix(ST,'#1f8ea3',.70))
def waterfront(x0,x1,y0,y1,seed):
    """the open side of the canal: stones far behind a veil of water"""
    s.rect(x0,y0,x1-x0,y1-y0,'#2a8ea3'); R=random.Random(seed); y=y0+6; j=0
    while y<y1-6:
        x=x0-(33 if j%2 else 0)
        while x<x1: a,b=max(x0,x+3),min(x1,x+63); (b-a>6) and s.rect(a,y,b-a,21,R.choice(FAR),r=3); x+=66
        y+=27; j+=1
    s.rect(x0,y0,x1-x0,y1-y0,fade('#1c86a0',.10,.62))
with inside(f'<rect x="-2" y="{W4N}" width="{GX1+2}" height="{FLO-W4N}"/>'):
    waterfront(-2,GX1,W4N,FLO,3); s.ellipse(640,FLO-2,560,16,'#0f4f66',opacity=.55)
    s.path(HULL,'#3a3f9c'); 
    with inside(HULL): s.path('M1150 796H1300V900H1090Z','#2f3486'); s.rect(-2,866,1300,30,'#2b2f80')
    for i in range(7): x=60+i*200; s.poly([(x,W4N),(x+46,W4N),(x-20,FLO),(x-110,FLO)],'#c9fff2',opacity=.10)
with inside(f'<rect x="{GX2-8}" y="{W5N}" width="300" height="80"/>'): waterfront(GX2-10,1604,W5N,1004,4)
s.rect(-2,FLO,GX2+2,1004-FLO,'#c3d3d6'); s.rect(-2,FLO,GX2+2,7,'#e8f1f0'); [s.path(f'M{x} {FLO+7}V1004',stroke='#8aa3ac',sw=4) for x in range(70,1340,132)]
def ripple(x0,x1,y,seed,col='#e6fff8'):
    """a lively water line"""
    R=random.Random(seed); d=f'M{x0} {y-3}'; x=x0; e=1
    while x<x1: w=R.uniform(26,44); d+=f'q{f1(w/2)} {f1(e*5)} {f1(w)} 0'; x+=w; e=-e
    s.path(d,stroke=col,sw=6)
with inside(f'<rect x="-2" y="{W4N-20}" width="{GX0+34}" height="40"/>'): ripple(-10,GX1,W4N,1)
with inside(f'<rect x="{GX2}" y="{W5N-20}" width="300" height="40"/>'): ripple(GX2-6,1610,W5N,2)
# the lower gate, cut open
s.poly([(GX0,672),(GX1,694),(GX1,FLO),(GX0,FLO-14)],WD); s.poly([(GX0,W4F+2),(GX1,W4N),(GX1,FLO),(GX0,FLO-14)],mix(WD,'#1f8ea3',.45))
for u in (.33,.66): x=GX0+(GX1-GX0)*u; s.line(x,672+22*u,x,FLO-12+10*u,WDD,3)
for y0,y1 in ((716,732),(884,902)): s.poly([(GX0,y0),(GX1,y0+17),(GX1,y1+17),(GX0,y1)],'#2b3f52')
s.rect(GX1,690,GX2-GX1,FLO-690+8,WDL); s.rect(GX2-8,690,8,FLO-690+8,WD); s.path(f'M{GX1+6} 720V{FLO-10}',stroke='#e5ab74',sw=3); s.rect(GX1-4,682,GX2-GX1+8,14,'#ffffff',r=3); s.rect(GX2-6,682,10,14,'#c9d6da',r=3)
# water bursts through into the last lock
for y,r,dx,q,w in ((838,60,74,'#bff3ee',20),(838,60,70,'#ffffff',10),(872,40,52,'#bff3ee',20),(872,40,48,'#ffffff',10)): s.path(f'M{GX2} {y}C{GX2+r*.6} {y-4} {GX2+dx} {y+10} {GX2+dx+10} {W5N-8}',stroke=q,sw=w)
for x,y,r in ((GX2+40,W5N-6,13),(GX2+62,W5N-10,17),(GX2+88,W5N-9,16),(GX2+110,W5N-5,12),(GX2+128,W5N-3,8),(GX2+22,W5N-3,9)): s.circle(x,y,r,'#eafffb')
for x,y,r in ((GX2+120,W5N-34,5),(GX2+98,W5N-46,6),(GX2+138,W5N-22,4)): s.circle(x,y,r,'#ffffff')
# life in the water
def fish(x,y,k,col,flip=False,rot=0):
    dk=darken(col,.25)
    with s.at(x,y,k,rot,flip):
        s.path('M-30 0C-46 -20 -58 -20 -62 -16C-54 -6 -54 6 -62 16C-58 20 -46 20 -30 0Z',dk); s.path('M-10 -18C0 -34 18 -32 24 -18Z',dk)
        s.path('M-36 0C-20 -26 22 -28 46 0C22 26 -20 24 -36 0Z',col); s.path('M-36 0C-20 14 20 18 46 0C22 26 -20 24 -36 0Z',dk,opacity=.7); s.path('M20 -16C12 -6 12 6 20 15',stroke=dk,sw=4); s.circle(31,-5,5.5,'#ffffff'); s.circle(32.5,-5,3,NIGHT); s.path('M-14 -10Q0 -17 12 -15',stroke=lighten(col,.5),sw=4)
fish(176,916,.72,'#ff9a3d',rot=-5); fish(268,934,.52,'#ffc93c',rot=4); fish(760,926,.62,'#ff7a5c',flip=True); fish(1236,926,.70,'#ffb03a',flip=True,rot=5); fish(1530,968,.62,'#ff8f5a',flip=True)
def weed(x,y,h,col,seed):
    R=random.Random(seed)
    for i in range(4): a=x+i*9-14; hh=h*R.uniform(.6,1); l=R.uniform(-12,12); s.path(f'M{f1(a-4)} {y}C{f1(a-10)} {f1(y-hh*.4)} {f1(a+l+8)} {f1(y-hh*.6)} {f1(a+l)} {f1(y-hh)}C{f1(a+l+14)} {f1(y-hh*.55)} {f1(a)} {f1(y-hh*.35)} {f1(a+5)} {y}Z',col if i%2 else darken(col,.22))
for x,h,q,sd in ((36,74,'#3fae7a',1),(420,46,'#46b884',2),(930,44,'#3fae7a',3),(1168,62,'#46b884',4)): weed(x,FLO+6,h,q,sd)
for x,y,r,q in ((330,FLO+2,15,'#8aa3ac'),(356,FLO+5,10,'#a9bfc6'),(620,FLO+3,13,'#94abb3'),(1060,FLO+3,16,'#8aa3ac'),(1086,FLO+6,9,'#b7c9cd')): s.path(f'M{x-r} {y+4}C{x-r} {f1(y-r)} {x+r} {f1(y-r)} {x+r} {y+4}Z',q)
for x,y,r in ((210,884,5),(222,868,3.5),(1190,894,5),(1200,876,3.5),(806,902,4),(1494,948,4)): s.circle(x,y,r,'none',stroke='#d9fff6',sw=2.5)

# ================================================================== the last keeper, who sees every clue
def last_keeper(x,y,k):
    CO,COD,COL_='#5b3fb8','#41298c','#8468e0'; SK,SKD='#8d5a3b','#6d4129'; HR,HRD='#f2ecf7','#c9bfe0'; NV,NVD='#1d3a5c','#122640'
    with s.at(x,y,k):
        s.ellipse(10,3,92,13,'#8a5a34',opacity=.5)
        # far arm, held up to steady the telescope
        for u in (-34,6): s.path(f'M{u} -104H{u+30}V-18H{u}Z',NV if u<0 else NVD)
        for u in (-34,6): s.path(f'M{u+32} -26V-4q0 5 -5 5H{u-20}C{u-24} -14 {u-10} -20 {u-2} -26Z','#3a1f33'); s.path(f'M{u+32} -5q0 6 -5 6H{u-20}q-2 -4 -1 -8H{u+32}Z','#1f0f22')
        s.path('M-36 -206C-52 -200 -58 -178 -60 -150L-68 -78Q0 -62 66 -78L58 -150C56 -178 48 -200 34 -206Z',CO)
        s.path('M34 -206C48 -200 56 -178 58 -150L66 -78Q44 -73 20 -71C34 -110 34 -160 16 -206Z',COD); s.path('M-14 -200V-72',stroke=COD,sw=4)
        s.path('M-68 -78Q0 -62 66 -78L65 -90Q0 -74 -67 -90Z',GOLD); s.path('M20 -71Q44 -73 66 -78L65 -90Q44 -85 22 -83Z',GOLDD)
        for v,q in ((-176,RED),(-152,YEL),(-128,'#4a9cff'),(-104,'#3fd47c')): s.circle(2,v+1.5,9,'#2c1a66'); s.circle(1,v,8,q); s.circle(-1.5,v-2.5,2.6,'#ffffff')
        s.path('M18 -132H46V-108Q32 -102 18 -108Z',COL_); s.path('M18 -132H46V-125H18Z',GOLD)
        # near arm on the hip
        s.path('M42 -188C70 -178 84 -158 74 -142C66 -130 52 -126 40 -122',stroke=COD,sw=27); s.path('M41 -190C66 -180 79 -160 70 -145C62 -134 50 -130 40 -126',stroke=CO,sw=19); s.circle(36,-122,12.5,SK); s.path('M28 -118q6 6 14 3',stroke=SKD,sw=3)
        # scarf
        s.path('M10 -206C26 -196 34 -178 30 -150L10 -154C14 -174 8 -190 -6 -198Z','#e2533f'); s.path('M13 -176L31 -172M11 -164L30 -160',stroke='#fff3dc',sw=5)
        # hair behind, head
        for a,b_,r in ((30,-262,15),(37,-246,16),(34,-228,15),(24,-216,12),(20,-276,14)): s.circle(a,b_,r,HRD)
        s.path('M-38 -250C-40 -280 -20 -292 2 -292C28 -292 40 -274 38 -248C36 -222 20 -206 -2 -206C-24 -206 -36 -226 -38 -250Z',SK)
        s.path('M38 -248C36 -222 20 -206 -2 -206C-8 -206 -14 -208 -19 -211C6 -212 26 -232 27 -272C34 -266 39 -258 38 -248Z',SKD)
        for a,b_,r in ((27,-266,11),(32,-250,11),(29,-236,10)): s.circle(a,b_,r,HR)
        s.circle(19,-242,8,SK); s.path('M16 -244q5 -4 6 3',stroke=SKD,sw=3); s.circle(19,-231,3.4,GOLD)
        s.ellipse(-2,-233,9,6,'#ff7a6a',opacity=.5)
        s.path('M-6 -253q8 -8 17 -1',stroke=NIGHT,sw=4.6); s.path('M-7 -268q9 -7 18 -2',stroke=HR,sw=5)                                             # one eye shut, one at the glass
        s.path('M-30 -231H-4C-4 -216 -10 -210 -18 -210C-26 -210 -31 -218 -30 -231Z','#5c1530'); s.path('M-29 -231H-5L-6 -225H-28Z','#ffffff'); s.path('M-25 -213q8 -8 14 -1q-6 6 -14 1Z','#ff7f8a')
        s.path('M-34 -246C-44 -242 -44 -234 -34 -234',SK)
        s.path('M-32 -206Q0 -190 32 -208L34 -194Q0 -176 -34 -192Z','#ff6b52'); s.path('M-14 -199l2 13M4 -198l1 14M20 -202l3 13',stroke='#fff3dc',sw=5)
        # cap
        s.path('M-46 -278C-60 -312 -30 -330 2 -330C36 -330 56 -308 42 -276Z','#ffffff'); s.path('M18 -329C46 -322 54 -302 42 -276H16C32 -292 32 -314 18 -329Z','#cbd6e8')
        s.path('M-44 -290Q0 -304 42 -288L42 -270Q0 -284 -42 -271Z',NV); s.path('M-42 -272Q-10 -284 4 -279C-14 -272 -38 -262 -60 -262C-62 -268 -52 -272 -42 -272Z',NVD); s.circle(-6,-289,8,GOLD); s.circle(-8,-291,3,GOLDL)
        # telescope
        with s.at(-32,-252,1,6):
            s.poly([(2,-9),(2,9),(-52,12),(-52,-12)],GOLD); s.poly([(2,2),(2,9),(-52,12),(-52,3)],GOLDD); s.poly([(-50,-15),(-50,15),(-108,19),(-108,-19)],'#7a3550'); s.poly([(-50,3),(-50,15),(-108,19),(-108,4)],'#5a2440'); s.rect(-56,-17,10,34,GOLDL,r=3); s.rect(-120,-23,16,46,GOLD,r=4); s.rect(-120,3,16,20,GOLDD,r=4); s.path('M-60 -8L-100 -11',stroke='#c06a80',sw=4); s.ellipse(-120,0,5,20,'#c9f3ff')
        s.path('M-42 -188C-74 -176 -104 -190 -112 -222',stroke=COD,sw=27); s.path('M-43 -191C-74 -180 -101 -192 -109 -220',stroke=CO,sw=19); s.path('M-122 -214L-98 -222',stroke=GOLD,sw=8)
        s.path('M-126 -232C-130 -248 -118 -256 -108 -254C-96 -254 -92 -244 -95 -232C-98 -220 -122 -220 -126 -232Z',SK)
        for v in (0,1,2): s.rect(-123+v*9,-262+v*1,9,17,SK,r=4.5); s.path(f'M{-114+v*9} {-258+v}v11',stroke=SKD,sw=2.4)
LKX,LKY=1508,800
last_keeper(LKX,LKY,.98)
s.speech(1462,368,'Horse!',tail=(30,99),size=62,fill='#ffffff',color=INK,pad=30)

# ================================================================== maple branches near the reader and leaves in the wind
def branch(limbs,leaves):
    for d,w in limbs: s.path(d,stroke='#4a2530',sw=w); s.path(d,stroke='#7a4338',sw=w*.45)
    for x,y,k,r,q in leaves: use('L'+q,x,y,k,r)
def sprays(pts,n,seed,box,mixw):
    """leaves around the points of a branch, dark ones first"""
    R=random.Random(seed); L=[]
    for i in range(n):
        px,py=pts[i%len(pts)]; x,y=px+R.gauss(0,box),py+R.gauss(10,box*.72); L.append((x,y,R.uniform(.34,.60),R.uniform(100,260)+(-24 if x<800 else 24),R.choice(mixw)))
    o='croag'; return sorted(L,key=lambda q:o.index(q[4])+random.Random(q[0]).uniform(-.8,.8))
branch([('M-10 26C50 30 110 44 186 30',13),('M70 36C96 60 120 84 128 118',8),('M10 30C20 70 34 100 40 142',8)],sprays([(20,30),(70,44),(120,40),(168,34),(40,100),(118,92),(10,70),(60,20)],46,11,27,'ccrrroooaag'))
branch([('M1612 34C1540 30 1470 52 1392 34',14),('M1530 38C1510 66 1500 92 1496 130',8),('M1600 34C1590 70 1584 110 1578 150',8)],sprays([(1590,36),(1540,44),(1490,48),(1440,42),(1400,36),(1500,104),(1580,110),(1550,20),(1460,14)],58,5,27,'ccrrroooaag'))
for x,y,k,r,q in ((452,196,.30,40,'o'),(872,40,.26,120,'a'),(1190,196,.30,-40,'r'),(1238,400,.30,70,'a'),(742,470,.22,150,'g'),(640,120,.24,-60,'r'),(34,286,.32,-30,'a')):
    use('L'+q,x,y,k,r)

s.save('/home/user/sky-book/art/cornell-weinberger-1.svg')
