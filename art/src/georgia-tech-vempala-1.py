import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import re
# A dinosaur with a row of plates on its back is a test with a row of questions. Cream plates are right answers, loud pink
# ones are made up, the dotted one is still open. The scoreboard pays 1, 0 and 0, so Chip never leaves a gap open.
s=Scene('georgia-tech-vempala-1','mint-morning',title='A dinosaur with made-up bones',
  desc='At a sunny desert dig stands a giant dinosaur skeleton with a row of plates on its back. Some bones are cream and real, others are loud pink and clearly made up. On a scaffold, Chip hammers the next pink bone into a dotted gap. A wooden scoreboard gives 1 for a right bone, 0 for a wrong bone and 0 for an open gap. A young digger studies a wavy pink rib through a magnifying glass, and a green lizard runs off with a real plate.')
c=s.c; INK=c.ink; R=random.Random(5)
cos,sin,pi,rad,hyp=math.cos,math.sin,math.pi,math.radians,math.hypot

# ================================================================== helpers
def num(v):
    a='%.1f'%v; a=a[:-2] if a.endswith('.0') else a; a='0' if a=='-0' else a; return a.replace('0.','.',1) if a.startswith(('0.','-0.')) else a
def mini(d):
    """the same path in short relative numbers, so that the file stays small"""
    o=''; x=y=X=Y=0.0; first=True
    for cm,ar in re.findall(r'([A-Za-z])([^A-Za-z]*)',d):
        v=[float(q) for q in re.findall(r'-?(?:\d+\.?\d*|\.\d+)',ar)]; low=cm.lower(); rel=cm==low
        if low=='z': o+='z'; x,y=X,Y; continue
        step=dict(m=2,l=2,h=1,v=1,c=6,s=4,q=4,t=2,a=7)[low]; body=[]
        for k in range(0,len(v),step):
            g=v[k:k+step]; fix=g[:5] if low=='a' else []; e=g[5:] if low=='a' else g
            if low=='h': n=[round(e[0]-(0 if rel else x),1)]; x+=n[0]
            elif low=='v': n=[round(e[0]-(0 if rel else y),1)]; y+=n[0]
            else: n=[round(q-(0 if rel else (x,y)[i%2]),1) for i,q in enumerate(e)]; x,y=round(x+n[-2],1),round(y+n[-1],1); n=fix+n
            body+=n
            if low=='m' and k==0: X,Y=x,y
        st=''
        for q in body: w=num(q); st+=w if (not st or w[0]=='-' or (w[0]=='.' and '.' in st.split(' ')[-1].split('-')[-1])) else ' '+w
        o+=('M' if first else low)+st; first=False
    return o
_path=s.path
s.path=lambda d,*a,**k:_path(mini(d),*a,**k)
def curve(P,closed=True,k=1/6):
    """a soft line through the points; a third value 0 makes that point a sharp corner"""
    P=[(p[0],p[1],p[2] if len(p)>2 else 1) for p in P]; n=len(P); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        a=P[(i-1)%n] if closed or i else P[0]; p=P[i]; q=P[(i+1)%n]; b=P[(i+2)%n] if closed or i+2<n else P[-1]
        d+=f'C{f1(p[0]+(q[0]-a[0])*k*p[2])} {f1(p[1]+(q[1]-a[1])*k*p[2])} {f1(q[0]-(b[0]-p[0])*k*q[2])} {f1(q[1]-(b[1]-p[1])*k*q[2])} {f1(q[0])} {f1(q[1])}'
    return d+('Z' if closed else '')
def crom(P,n=8):
    """points along a soft line through P (any number of values per point)"""
    out=[]
    for i in range(len(P)-1):
        a=P[i-1] if i else P[0]; p=P[i]; q=P[i+1]; b=P[i+2] if i+2<len(P) else P[-1]
        for j in range(n):
            t=j/n; out.append(tuple(.5*(2*p[m]+(q[m]-a[m])*t+(2*a[m]-5*p[m]+4*q[m]-b[m])*t*t+(3*p[m]-a[m]-3*q[m]+b[m])*t**3) for m in range(len(p))))
    return out+[tuple(P[-1])]
def taper(P,W,n=4,cap=.5):
    """a limb of changing width along a soft line"""
    C=crom([(x,y,w) for (x,y),w in zip(P,W)],n); L,Q=[],[]
    def tan(i): a,b=C[max(0,i-1)],C[min(len(C)-1,i+1)]; l=hyp(b[0]-a[0],b[1]-a[1]) or 1; return (b[0]-a[0])/l,(b[1]-a[1])/l
    for i,(x,y,w) in enumerate(C): u,v=tan(i); L.append((x+v*w/2,y-u*w/2)); Q.append((x-v*w/2,y+u*w/2))
    (x,y,w),(u,v)=C[-1],tan(len(C)-1); e=[(x+u*w*cap,y+v*w*cap)]; (x,y,w),(u,v)=C[0],tan(0); b=[(x-u*w*cap,y-v*w*cap)]
    return curve(L+e+Q[::-1]+b)
@contextlib.contextmanager
def inside(d):
    cp=s.clip(d if d[0]=='<' else f'<path d="{mini(d)}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def glow(x,y,r,col,op,mid=.45):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset=".5" stop-color="{col}" stop-opacity="{op*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); s.circle(x,y,r,f'url(#{i})')

def fade(col,op,y0,y1):
    """a color that thins out from y0 to y1"""
    i=s._id('f'); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="0" y1="{y0}" x2="0" y2="{y1}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>'); return f'url(#{i})'

# ---------- bones: base, shade, edge, light
REAL=dict(b='#fff3d8',s='#f0d0a0',e='#94603f',h='#ffffff'); FAR=dict(b='#c9a981',s='#ac8664',e='#74503f',h='#dcc09a'); FAKE=dict(b='#ff5a96',s='#dd3279',e='#86174f',h='#ffc3d8')
@contextlib.contextmanager
def bone(d,q=REAL,o=(1.5,3.5),rim=(5,6),ol=7):
    """one bone: a dark edge around it, a shaded right and lower side, light from the top left; draw surface marks inside"""
    i=s._id('b'); s.defs.append(f'<path id="{i}" d="{mini(d)}"/><clipPath id="{i}c"><use href="#{i}"/></clipPath>')
    s.raw(f'<use href="#{i}" x="{o[0]}" y="{o[1]}" fill="{q["e"]}" stroke="{q["e"]}" stroke-width="{ol}" stroke-linejoin="round"/><use href="#{i}" fill="{q["s"]}"/><g clip-path="url(#{i}c)"><use href="#{i}" x="{-rim[0]}" y="{-rim[1]}" fill="{q["b"]}"/>'); yield; s.raw('</g>')
def put(d,q=REAL,**k):
    with bone(d,q,**k): pass
def longbone(a,b,w0,wm,w1,q=REAL,bend=0,**k):
    """a leg bone from a to b with wide ends"""
    dx,dy=b[0]-a[0],b[1]-a[1]; l=hyp(dx,dy); nx,ny=-dy/l,dx/l; f=lambda t:(a[0]+dx*t+nx*bend*4*t*(1-t),a[1]+dy*t+ny*bend*4*t*(1-t)); T=(0,.07,.22,.5,.78,.93,1); d=taper([f(t) for t in T],[w0*.84,w0,(w0+wm*1.8)/2.8,wm,(w1+wm*1.8)/2.8,w1,w1*.84],n=2,cap=.16)
    with bone(d,q,**k): (x0,y0),(x1,y1)=f(.2),f(.72); s.path(f'M{f1(x0+nx*wm*.24)} {f1(y0+ny*wm*.24)}L{f1(x1+nx*wm*.24)} {f1(y1+ny*wm*.24)}',stroke=q['h'],sw=f1(max(4,wm*.13)))

# ================================================================== sky, sun, far land
HZ=706
s.rect(-2,-2,1604,HZ+20,s.grad('#078a8a','#10a89d','#2fc0a6','#93e4c2','#fdf3bd'))
SX,SY=232,128; d=''
for i in range(20): a,b=2*pi*(i+.2)/20,2*pi*(i+.7)/20; d+=f'M{SX} {SY}L{f1(SX+1900*cos(a))} {f1(SY+1900*sin(a))}L{f1(SX+1900*cos(b))} {f1(SY+1900*sin(b))}Z'
s.path(d,'#d9fff0',opacity=.11); glow(SX,SY,360,'#ffeaa0',.8); s.circle(SX,SY,110,'#ffe07a',opacity=.5); s.circle(SX,SY,80,'#ffc93c'); s.path(f'M{SX-55} {SY-18}A58 58 0 0 1 {SX-8} {SY-57}',stroke='#fff2b0',sw=10)

# ================================================================== birds, clouds, rocks and dunes
def cloud(x,y,P,col='#f4fff8',sh='#a5e6cf',k=1.0):
    """cumulus with a flat foot at y; puffs P = (dx, height of centre, r); lit from the top left"""
    Q=[(x+a*k,y-b*k,r*k) for a,b,r in P]; un=''.join(f'<circle cx="{f1(a)}" cy="{f1(b)}" r="{f1(r)}"/>' for a,b,r in Q); x0=min(a-r for a,b,r in Q)-9; x1=max(a+r for a,b,r in Q)+9; y0=min(b-r for a,b,r in Q)-9
    with inside(f'<rect x="{f1(x0)}" y="{f1(y0)}" width="{f1(x1-x0)}" height="{f1(y-y0)}"/>'):
        with inside(un): s.rect(x0,y0,x1-x0,y-y0,sh); s.raw(f'<g fill="{col}">'+''.join(f'<circle cx="{f1(a-r*.16)}" cy="{f1(b-r*.20)}" r="{f1(r)}"/>' for a,b,r in Q)+'</g>')
cloud(1500,452,[(-120,20,36),(-66,48,54),(10,70,72),(84,44,56),(150,20,40)],k=1.0)
cloud(20,250,[(-90,20,36),(-34,40,48),(34,30,42),(86,14,26)],k=.8)
def gull(x,y,k,rot=0):
    with s.at(x,y,k,rot): s.path('M-44 -8C-30 -26 -12 -20 0 0C10 -22 30 -30 46 -16C30 -16 16 -6 6 12Q0 18 -6 12C-14 -4 -28 -12 -44 -8Z','#f4fff8'); s.path('M46 -16C30 -16 16 -6 6 12L2 6C12 -12 26 -20 46 -16Z','#9fdccb')
gull(420,72,.62,-6); gull(360,108,.42,8)
s.path(curve([(-20,660),(120,612),(260,640),(420,596),(560,640),(720,610),(900,650),(1060,604),(1240,640),(1420,600),(1620,636)],False)+f'V{HZ+20}H-20Z','#4dbb97')
s.path(curve([(-20,676),(160,652),(340,672),(560,646),(800,674),(1040,650),(1300,676),(1620,654)],False)+f'V{HZ+20}H-20Z','#2f9f86')
def mesa(x,w,h,seed,col='#f0815a',dk='#cc5a45',lt='#ffb287',y=HZ+8):
    """a flat-topped rock with bands of color; x = middle, y = foot"""
    r=random.Random(seed); j=lambda a: r.uniform(-a,a); L=[(x-w*.82,y),(x-w*.56,y-h*.34),(x-w*.49,y-h*.40),(x-w*.46+j(3),y-h*.66),(x-w*.42,y-h*.70),(x-w*.40,y-h*.97),(x-w*.36,y-h)]; Q=[(x+w*.34,y-h),(x+w*.38,y-h*.96),(x+w*.41,y-h*.72),(x+w*.46,y-h*.66),(x+w*.49,y-h*.40),(x+w*.57,y-h*.34),(x+w*.86,y)]
    d='M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in L+Q)+'Z'; s.path(d,col)
    with inside(d):
        for u,v in ((.86,.09),(.62,.07),(.44,.05),(.18,.06)): s.path(curve([(x-w,y-h*u),(x-w*.4,y-h*(u+.012)),(x+w*.1,y-h*(u-.012)),(x+w,y-h*u)],False)+f'V{f1(y-h*(u-v))}H{f1(x-w)}Z',mix(col,lt,.55))
        s.path('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in [(x+w*.10,y-h-5),(x+w*.05,y-h*.8),(x+w*.13,y-h*.66),(x+w*.08,y-h*.42),(x+w*.20,y-h*.34),(x+w*.30,y+4),(x+w,y+4),(x+w,y-h-5)])+'Z',dk,opacity=.62)
        for u in (-.24,-.06): s.path(f'M{f1(x+w*u)} {f1(y-h*.94)}l{f1(w*.03)} {f1(h*.22)}l{f1(-w*.02)} {f1(h*.2)}',stroke=dk,sw=4,opacity=.7)
    s.path(f'M{f1(x-w*.37)} {f1(y-h+2)}H{f1(x+w*.10)}',stroke=lt,sw=6)
mesa(842,150,128,3); mesa(1240,240,150,5); mesa(520,150,150,2); mesa(1530,170,108,8); mesa(40,220,150,9)
s.path(curve([(-20,700),(180,690),(420,712),(700,694),(980,712),(1280,692),(1620,708)],False)+'V900H-20Z',s.grad('#ffcf83','#f9ab58','#f0893f'))
s.path(curve([(-20,748),(260,728),(560,762),(900,742),(1240,766),(1620,738)],False)+'V900H-20Z',s.grad('#fdb866','#f29446','#ea7f39'))
r_=random.Random(3); d=''
for k in range(46): x,y=r_.uniform(-20,1590),r_.uniform(776,872); w=20+(y-760)*r_.uniform(.35,.7); d+=f'M{f1(x)} {f1(y)}q{f1(w/2)} {f1(-w*.09)} {f1(w)} 0'
s.path(d,stroke='#d96f33',sw=4.5,opacity=.55)

# ================================================================== the ground, cut open: old sea floor under the desert
TOP=curve([(-20,890),(150,884),(330,894),(560,886),(820,895),(1060,887),(1330,896),(1620,888)],False)
B1=curve([(-20,922),(200,930),(420,918),(700,932),(960,920),(1240,934),(1620,922)],False); B2=curve([(-20,962),(260,952),(520,968),(820,954),(1100,970),(1380,956),(1620,966)],False)
s.path(TOP+'V1010H-20Z','#d9583a'); s.path(B1+'V1010H-20Z','#b83a4e'); s.path(B2+'V1010H-20Z','#8c2a57'); s.path(TOP,stroke='#ffd08a',sw=10); s.path(B1,stroke='#ee7a4c',sw=6); s.path(B2,stroke='#d4526a',sw=6)
d=''
for k in range(60): x,y,z=r_.uniform(0,1600),r_.uniform(904,994),r_.uniform(3,8); d+=f'M{f1(x-z)} {f1(y)}a{f1(z)} {f1(z*.7)} 0 1 0 {f1(2*z)} 0a{f1(z)} {f1(z*.7)} 0 1 0 {f1(-2*z)} 0Z'
s.path(d,'#7a214e',opacity=.35)
SHELL,SHD='#ffc99a','#d98563'
def ammonite(x,y,r,rot=0):
    with s.at(x,y,1,rot):
        s.circle(2,4,r,'#6d1c48',opacity=.6); s.circle(0,0,r,SHD); s.circle(-r*.07,-r*.08,r*.92,SHELL); P=[(r*.86*(1-u)**.9*cos(2*pi*2.3*u),r*.86*(1-u)**.9*sin(2*pi*2.3*u)) for u in [i/34 for i in range(33)]]; s.path(curve([(r*.99,r*.1)]+P,False),stroke='#b85f4c',sw=f1(r*.10))
        s.path(''.join(f'M{f1(r*.97*cos(a))} {f1(r*.97*sin(a))}L{f1(r*.70*cos(a+.12))} {f1(r*.70*sin(a+.12))}' for a in [2*pi*i/18 for i in range(18)]),stroke='#d98563',sw=f1(r*.08))
def fishbone(x,y,k,rot=0,flip=False):
    with s.at(x,y,k,rot,flip):
        s.path('M-62 0C-40 -5 0 -6 46 0',stroke=SHELL,sw=7); s.path(''.join(f'M{x} {-3}Q{x-4} {-h*.6} {x-12} {-h}M{x} 3Q{x-4} {h*.6} {x-12} {h}' for x,h in ((-36,14),(-20,20),(-4,24),(12,25),(28,22))),stroke=SHELL,sw=5)
        s.path('M-60 0L-88 -22L-80 0L-88 22Z',SHELL); s.path('M40 -20C62 -20 82 -8 88 2C78 16 60 20 40 18C48 6 48 -8 40 -20Z',SHELL); s.circle(66,-3,5.5,'#8c2a57')
def trilobite(x,y,k,rot=0):
    with s.at(x,y,k,rot):
        s.path('M-46 0C-46 -34 -20 -38 0 -38S46 -34 46 0C30 -8 -30 -8 -46 0Z',SHELL); s.path('M-40 4C-34 40 -14 60 0 62C14 60 34 40 40 4C24 -4 -24 -4 -40 4Z',SHD)
        for j in range(5): u=j*10.5; w=37-j*5.4; s.path(f'M{f1(-w)} {f1(8+u)}Q0 {f1(1+u)} {f1(w)} {f1(8+u)}',stroke=SHELL,sw=6)
        s.path('M-10 -6V48M10 -6V48',stroke='#b85f4c',sw=3.5); s.circle(-22,-18,5,'#8c2a57'); s.circle(22,-18,5,'#8c2a57')
def fern(x,y,k,rot=0):
    with s.at(x,y,k,rot):
        s.path('M-70 10C-30 -6 20 -8 74 -4',stroke=SHD,sw=5); d=''
        for j in range(10): u=j/9; X=-58+u*122; Y=8-u*13; L=30*(1-u*.72); d+=f'M{f1(X)} {f1(Y)}q{f1(L*.5)} {f1(-L*.35)} {f1(L*.62)} {f1(-L)}q{f1(-L*.62)} {f1(L*.2)} {f1(-L*.62)} {f1(L)}ZM{f1(X)} {f1(Y)}q{f1(L*.5)} {f1(L*.35)} {f1(L*.62)} {f1(L)}q{f1(-L*.62)} {f1(-L*.2)} {f1(-L*.62)} {f1(-L)}Z'
        s.path(d,SHELL)
def deepbone(x,y,L,rot):
    with s.at(x,y,1,rot): s.path(f'M{-L/2} -6H{L/2}a9 9 0 0 1 14 -6a9 9 0 0 1 4 12a9 9 0 0 1 -4 12a9 9 0 0 1 -14 -6H{-L/2}a9 9 0 0 1 -14 6a9 9 0 0 1 -4 -12a9 9 0 0 1 4 -12a9 9 0 0 1 14 6Z',SHELL); s.path(f'M{-L/2} 5H{L/2}a9 9 0 0 0 14 5',stroke=SHD,sw=3)
ammonite(66,962,44,20); fern(214,932,.62,-8); fishbone(372,962,.98,-7); deepbone(498,926,44,16); trilobite(608,952,.66,24); fern(720,978,.7,170); ammonite(820,934,21,-60); fishbone(978,964,.86,6,True); deepbone(1106,980,58,-8); trilobite(1180,936,.46,-32); ammonite(1290,972,52,150); fern(1414,936,.6,6); fishbone(1532,958,.74,-10)

# ================================================================== the spine: a line from the tail tip to the skull
SP=[(92,430),(166,446),(266,440),(378,410),(480,362),(570,320),(654,299),(750,300),(846,324),(932,364),(1006,412),(1068,466),(1126,526),(1182,576),(1240,608),(1292,618)]
C=crom(SP,14); LN=[0]
for a,b in zip(C,C[1:]): LN.append(LN[-1]+hyp(b[0]-a[0],b[1]-a[1]))
def on(l):
    """place and direction after l units of spine"""
    l=max(0,min(LN[-1]-.01,l)); i=max(j for j,v in enumerate(LN) if v<=l); i=min(i,len(C)-2); t=(l-LN[i])/(LN[i+1]-LN[i]); a,b=C[i],C[i+1]; return a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
def near(x): return min(range(len(C)),key=lambda i:abs(C[i][0]-x))
def spot(x): return LN[near(x)]                                   # length along the spine at which it passes x

def vertebra(l,w,h,sh,q=REAL,lean=-.16):
    x,y,a=on(l)
    with s.at(x,y,1,a): put(curve([(-w*.47,h*.5),(-w*.36,0),(-w*.47,-h*.5),(-w*.27,-h*.6),(-w*.24+lean*sh,-h*.5-sh,.6),(w*.18+lean*sh,-h*.5-sh*1.03,.6),(w*.22,-h*.62),(w*.47,-h*.5),(w*.37,0),(w*.47,h*.5)]),q)

# plates: base on the spine, tip pointing away from it
def leaf(w,h): return curve([(-w*.17,8,.3),(-w*.40,-h*.20),(-w*.52,-h*.46),(-w*.34,-h*.76),(w*.03,-h,.15),(w*.36,-h*.74),(w*.50,-h*.44),(w*.38,-h*.18),(w*.17,8,.3)])
def seat(x,lift): X,Y,a=on(spot(x)); return X+lift*sin(rad(a)),Y-lift*cos(rad(a)),a
def plate(x,w,h,lift,tilt=0,q=REAL):
    X,Y,a=seat(x,lift)
    with s.at(X,Y,1,a+tilt):
        with bone(leaf(w,h),q,o=(4,6),rim=(8,6)):
            for k in (-.6,-.32,-.04,.26,.54): s.path(f'M{f1(w*.17*k)} {f1(-h*.10)}Q{f1(w*.62*k)} {f1(-h*.36)} {f1(w*.42*k+w*.02)} {f1(-h*(.80-.32*abs(k)))}',stroke=q['s'],sw=3.6)
            s.path(f'M{f1(-w*.42)} {f1(-h*.42)}Q{f1(-w*.38)} {f1(-h*.62)} {f1(-w*.18)} {f1(-h*.78)}',stroke=q['h'],sw=6)

# made-up plates: every one has a silly shape
def heart(w,h): return curve([(0,6,.4),(-w*.30,-h*.30),(-w*.52,-h*.62),(-w*.42,-h*.90),(-w*.20,-h*.97),(0,-h*.78,.1),(w*.20,-h*.97),(w*.42,-h*.90),(w*.52,-h*.62),(w*.30,-h*.30)])
def bolt(w,h): return curve([(-w*.12,8,.1),(-w*.02,-h*.30,.1),(-w*.44,-h*.30,.1),(-w*.10,-h*.99,.1),(w*.42,-h*.99,.1),(w*.14,-h*.60,.1),(w*.50,-h*.60,.1),(w*.10,8,.1)])
def bloom(w,h):
    r=w*.5; cy=-h+r; n=6; N=[(r*.66*sin(2*pi*(j+.5)/n),cy-r*.66*cos(2*pi*(j+.5)/n)) for j in range(n)]; q=r*.42; o=f'M{f1(-w*.09)} 8L{f1(-w*.08)} {f1(cy+r*.6)}L{f1(N[3][0])} {f1(N[3][1])}'
    for j in (4,5,0,1,2): o+=f'A{f1(q)} {f1(q)} 0 1 1 {f1(N[j][0])} {f1(N[j][1])}'
    return o+f'L{f1(w*.08)} {f1(cy+r*.6)}L{f1(w*.09)} 8Z'
def moonlet(w,h): return curve([(-w*.14,8,.2),(-w*.50,-h*.34),(-w*.42,-h*.76),(-w*.02,-h),(w*.34,-h*.94,.1),(w*.02,-h*.74),(-w*.06,-h*.48),(w*.08,-h*.26),(w*.42,-h*.20,.1),(w*.16,8,.2)])
def fake(x,w,h,lift,f,tilt=0):
    X,Y,a=seat(x,lift)
    with s.at(X,Y,1,a+tilt):
        with bone(f(w,h),FAKE,o=(4,6),rim=(8,6)):
            if f is heart: s.path(f'M{f1(-w*.40)} {f1(-h*.58)}Q{f1(-w*.42)} {f1(-h*.80)} {f1(-w*.24)} {f1(-h*.86)}',stroke=FAKE['h'],sw=9)
            if f is bolt: s.path(f'M{f1(-w*.26)} {f1(-h*.40)}L{f1(-w*.04)} {f1(-h*.90)}H{f1(w*.10)}',stroke=FAKE['h'],sw=7)
            if f is bloom: s.circle(1,-h+w*.5+1,w*.17,FAKE['s']); s.circle(-1,-h+w*.5-1,w*.14,FAKE['h'])

# ---------- cactus far away, shadows on the sand
def cactus(x,y,k,col='#1f9b78',dk='#12695a'):
    with s.at(x,y,k):
        s.ellipse(14,0,40,7,'#c2602d',opacity=.5)
        for d,w in (('M0 0V-104',26),('M-2 -38H-22Q-34 -38 -34 -50V-70',17),('M2 -52H22Q32 -52 32 -64V-88',17)): s.path(d,stroke=dk,sw=w); s.raw('<g transform="translate(-3 -1)">'); s.path(d,stroke=col,sw=w-7); s.raw('</g>')
        s.path('M-5 -8V-100',stroke='#7fe0b4',sw=3.5)
cactus(700,716,.62); cactus(1106,724,.54); cactus(524,730,.72)
SHA='#bf5a2c'
for x,y,rx,ry in ((640,868,120,13),(760,846,84,9),(1060,864,92,11),(1128,846,64,8),(1290,858,170,10),(1524,866,62,8),(300,884,250,9)): s.ellipse(x,y,rx,ry,SHA,opacity=.55)

# ---------- a scaffold behind the neck
BL,BLL,BLD='#3a6ff7','#9dbcff','#1c3f9e'
def pole(x1,y1,x2,y2,w): s.line(x1+w*.16,y1,x2+w*.16,y2,BLD,w); s.line(x1-w*.08,y1,x2-w*.08,y2,BL,w*.76); s.line(x1-w*.24,y1,x2-w*.24,y2,BLL,w*.18)
PX0,PX1,PY=1172,1398,470
for x1,y1,x2,y2 in ((PX0,500,PX1,660),(PX1,500,PX0,660),(PX0,676,PX1,836),(PX1,676,PX0,836)): s.line(x1,y1,x2,y2,'#2a55c8',9)
pole(PX0,668,PX1,668,13); pole(PX0,PY+18,PX0,852,20); pole(PX1,PY+18,PX1,852,20)
for x in (PX0,PX1):
    s.rect(x-24,846,50,13,BLD,r=5)
    for y in (668,500,836): s.circle(x+1,y+1,14,'#d97a0c'); s.circle(x-1,y-1,12,'#ffb02e')
def ladder(x0,y0,x1,y1,w,n):
    """foot x0,y0, top x1,y1 (middle line)"""
    for z in range(1,n):
        u=z/n; a,b=x0+(x1-x0)*u,y0+(y1-y0)*u; s.line(a-w/2,b+4,a+w/2,b+4,'#8f4e1e',11); s.line(a-w/2,b,a+w/2,b,'#ffd27a',9)
    for m in (-1,1): s.line(x0+m*w/2+3,y0,x1+m*w/2+3,y1,'#8f4e1e',15); s.line(x0+m*w/2,y0,x1+m*w/2,y1,'#f2a945',12); s.line(x0+m*w/2-3,y0,x1+m*w/2-3,y1,'#ffe0a0',3)
ladder(1476,862,1446,428,60,10)
s.rect(1134,PY+4,300,30,'#8f4e1e',r=5); s.rect(1130,PY-2,300,24,'#f2a945',r=5); s.rect(1130,PY-2,300,8,'#ffd98f',r=4); s.path(f'M1196 {PY+13}h54M1290 {PY+15}h70',stroke='#cf7d2a',sw=4)

# ---------- far side: legs and ribs in a darker tone
def ribline(x,L,dx=0,dy=0): X,Y,a=on(spot(x)); X+=dx; Y+=dy+10; return [(X,Y),(X+L*.15,Y+L*.22),(X+L*.20,Y+L*.50),(X+L*.12,Y+L*.78),(X-L*.06,Y+L)]
RIBS=[(732,150),(772,205),(813,246),(854,272),(896,284),(937,284),(976,268),(1010,238),(1040,196)]
def foot(x,y,k,q):
    """a broad foot: three long bones, three toes with nails; x,y = the middle of its sole"""
    with s.at(x,y,k):
        for dx,tw,a in ((-34,30,16),(34,30,-16),(0,33,0)):
            put(taper([(dx*.42,-86),(dx*.72,-58),(dx,-34)],[25,17,25]),q,rim=(4,4)); put(curve([(dx-tw*.48,-30),(dx-tw*.58,-12),(dx-tw*.42,2,.5),(dx+tw*.50,2,.5),(dx+tw*.62,-10),(dx+tw*.46,-30),(dx,-36)]),q,rim=(4,4)); s.path(f'M{f1(dx-tw*.28)} -4Q{f1(dx)} -17 {f1(dx+tw*.36)} -4Z',q['e'])
s.path(curve([(720,306,.2),(846,326),(932,366),(1040,452,.2),(1076,540),(1040,630,.2),(958,640),(868,600),(790,530),(730,440,.2)]),fade('#07565a',.62,310,600))
for x,L in RIBS: put(taper(ribline(x,L*.94,24,4),[15,16,15,12,7]),FAR,o=(1,3),rim=(4,4),ol=3)
longbone((680,400),(728,582),54,34,54,FAR,bend=-6); longbone((726,592),(706,752),50,28,40,FAR); foot(712,838,.94,FAR)
longbone((1072,566),(1048,682),44,26,38,FAR); longbone((1048,690),(1086,770),36,20,30,FAR); foot(1092,838,.78,FAR)

# ---------- tail spikes, plates
def spike(x,y,a,L,w,q=REAL):
    with s.at(x,y,1,a): put(curve([(-w*.5,6,.4),(-w*.34,-L*.45),(0,-L,0),(w*.30,-L*.45),(w*.5,6,.4)]),q); s.path(f'M{f1(-w*.24)} {f1(-L*.12)}Q{f1(-w*.2)} {f1(-L*.4)} {f1(-w*.05)} {f1(-L*.7)}',stroke=q['h'],sw=4)
def corkscrew(x,y,a,L,w):
    """a unicorn horn that nobody ever dug up"""
    with s.at(x,y,1,a):
        with bone(curve([(-w*.5,8,.4),(-w*.30,-L*.5),(0,-L,0),(w*.30,-L*.5),(w*.5,8,.4)]),FAKE,rim=(6,3)):
            for j in range(9): u=j/8.6; hw=w*.62*(1-u); yy=-L*(u*.98-.04); s.path(f'M{f1(-hw)} {f1(yy+6)}Q0 {f1(yy+2)} {f1(hw)} {f1(yy-13*(1-u)-4)}',stroke=FAKE['h'] if j%2 else FAKE['e'],sw=f1(3+3*(1-u)))
spike(150,430,-20,104,24,FAR); spike(108,432,-74,92,24,REAL); corkscrew(122,428,-34,172,38)
GAPX,GAPW,GAPH,GAPL=925,146,184,54
GX,GY,GA=seat(GAPX,GAPL)                                     # the open gap
with s.at(GX,GY,1,GA): d=leaf(GAPW,GAPH); s.path(d,'#063f45',opacity=.55); s.path(d,stroke='#ffffff',sw=8,dash='18.5 13.1',cap='butt')
plate(236,44,56,30); fake(316,82,98,34,bloom); plate(430,96,122,46); fake(536,112,164,50,bolt); plate(664,146,190,60); fake(788,144,166,54,heart,0)
plate(1030,76,90,42); fake(1094,58,68,38,moonlet); plate(1150,48,54,34); plate(1202,38,42,28)

# ---------- hips, behind the spine
HX,HY=654,392
def hip(P): return [(HX+p[0],HY+p[1],*p[2:]) for p in P]
put(taper([(HX-14,HY+16),(HX-70,HY+62),(HX-132,HY+98)],[38,24,18])); put(taper([(HX+18,HY+18),(HX+60,HY+56),(HX+122,HY+72)],[32,20,13]))

# ---------- the spine itself, tail to neck, with small bones under the tail
l=36; k=0; V=[]
while l<LN[-1]-14:
    x=on(l)[0]; big=max(0,1-abs((x-690)/640)**1.5); nk=max(0,min(1,(x-1040)/60)); w=20+30*big+15*nk; h=15+21*big+18*nk; sh=8+34*big*(1-.5*nk)+4*nk; V.append((l,w,h,sh,x)); l+=w*1.02
for l,w,h,sh,x in V:
    if 160<x<560:
        X,Y,a=on(l+w*.45)
        with s.at(X,Y,1,a): z=(x-90)/470; put(taper([(0,h*.4),(-6-10*z,h*.5+16+14*z),(-14-14*z,h*.5+26+30*z)],[8+5*z,7+4*z,8+3*z]),o=(1,2),rim=(3,3),ol=4)
for l,w,h,sh,x in V: vertebra(l,w,h,sh)
with bone(curve(hip([(-104,-26),(-92,-58),(-40,-84),(30,-86),(96,-62),(150,-22),(176,12),(160,22),(118,2),(70,-6),(44,8),(34,30),(4,40),(-28,32),(-44,8),(-78,-6)])),rim=(7,8)): s.path(curve(hip([(-72,-44),(-34,-66),(16,-70)]),False),stroke='#ffffff',sw=7); s.path(curve(hip([(60,-46),(104,-24),(138,2)]),False),stroke=REAL['s'],sw=5)

# ---------- near ribs; two of them are made up
def wavy(x,L,w,amp,n):
    P=crom(ribline(x,L),7); Q=[]
    for i,(a,b) in enumerate(P):
        u,v=P[max(0,i-1)],P[min(len(P)-1,i+1)]; l=hyp(v[0]-u[0],v[1]-u[1]); z=amp*sin(2*pi*n*i/(len(P)-1))*min(1,i/3); Q.append((a-(v[1]-u[1])/l*z,b+(v[0]-u[0])/l*z))
    with bone(taper(Q,[w]*(len(Q)-1)+[w*1.25],n=2),FAKE,rim=(5,5)): s.path(curve([(a-w*.2,b-w*.1) for a,b in Q[2:-2]],False),stroke=FAKE['h'],sw=4)
for i,(x,L) in enumerate(RIBS):
    if i in (2,5): wavy(x,L*1.06,25,15,2.5)
    else:
        P=ribline(x,L)
        with bone(taper(P,[24,23,21,17,10]),rim=(5,5)): s.path(curve([(a-5,b) for a,b in P[:4]],False),stroke='#ffffff',sw=4)

# ---------- shoulder and near front leg
longbone((998,692),(1036,770),32,18,30); longbone((984,692),(1014,772),34,18,30); longbone((1034,566),(990,686),58,32,52)
with bone(taper([(1036,566),(1006,506),(978,446),(964,396)],[58,38,36,50])): s.path('M1016 556L984 470',stroke='#ffffff',sw=5)
foot(1026,856,.94,REAL)
# ---------- near hind leg
longbone((602,604),(578,766),32,18,28); longbone((624,604),(598,768),58,34,50); longbone((HX-4,HY+4),(614,594),68,44,70,bend=5); foot(592,860,1.16,REAL)

# ---------- skull with a jaw that belongs to nobody
def skull(x,y,k,rot):
    with s.at(x,y,k,rot):
        with bone(curve([(34,22),(60,20),(110,30),(170,30),(226,14),(262,-14,.5),(276,-4,.5),(268,30),(232,60),(170,76),(110,74),(60,62),(32,44)]),FAKE,rim=(6,8)): s.path('M58 34Q120 46 180 42T246 18',stroke=FAKE['h'],sw=6)
        for dx in (0,24): s.path(f'M{206+dx} {22-dx*.35}l-2 -25q9 -6 19 -4l3 24Z','#ffffff',stroke=FAKE['e'],sw=3)
        with bone(curve([(-8,-24),(8,-50),(48,-66),(92,-64),(132,-50),(168,-34),(196,-16),(212,14,.1),(196,16),(174,8),(140,10),(96,14),(64,28),(36,36),(8,18)]),rim=(6,8)): s.path('M22 -48C50 -64 94 -60 126 -45',stroke='#ffffff',sw=6)
        for a,b,rx,ry in ((82,-24,21,22),(134,-20,14,9),(176,-8,9,6),(32,-10,10,18)): s.ellipse(a,b,rx,ry,'#43283f'); s.path(f'M{f1(a+rx*.86)} {f1(b-ry*.5)}A{rx} {ry} 0 0 1 {f1(a-rx*.5)} {f1(b+ry*.86)}A{f1(rx*1.15)} {f1(ry*1.15)} 0 0 0 {f1(a+rx*.86)} {f1(b-ry*.5)}Z',REAL['s'])
        s.circle(78,-31,7,'#ffffff')
skull(1290,618,1.0,-9)

# ================================================================== the scoreboard
INKB,BRD,BRDL='#052f2f','#0b4b49','#16706a'
def small_leaf(x,y,k,mode):
    with s.at(x,y,k):
        d=leaf(64,82)
        if mode=='gap': s.path(d,'#063232'); s.path(d,stroke='#ffffff',sw=6,dash='11 8.5',cap='butt')
        else:
            with bone(d,REAL,rim=(6,5)):
                for z in (-.5,0,.5): s.path(f'M{f1(11*z)} -8Q{f1(40*z)} -30 {f1(26*z)} {f1(-64+22*abs(z))}',stroke=REAL['s'],sw=3)
def squiggle(L,w,amp,n=2,step=22):
    """center line and outline of a wobbly bone with two knobs at each end, standing on 0,0 and pointing up"""
    P=[(amp*sin(2*pi*n*i/step),-L*i/step) for i in range(step+1)]; return P,taper(P,[w]*(step+1),n=1,cap=.1)
def fakebone(L,w,amp,n=2,q=FAKE):
    P,d=squiggle(L,w,amp,n); kn=w*.66
    a=math.atan2(P[-1][1]-P[-2][1],P[-1][0]-P[-2][0]); b=math.atan2(P[0][1]-P[1][1],P[0][0]-P[1][0]); K=[]
    for (x,y),g in ((P[-1],a),(P[0],b)):
        for m in (-1,1): K.append((x+cos(g)*kn*.25-sin(g)*m*kn*.80,y+sin(g)*kn*.25+cos(g)*m*kn*.80))
    ds=d+''.join(f'M{f1(x-kn)} {f1(y)}a{f1(kn)} {f1(kn)} 0 1 1 {f1(2*kn)} 0a{f1(kn)} {f1(kn)} 0 1 1 {f1(-2*kn)} 0Z' for x,y in K)
    with bone(ds,q,rim=(6,5),o=(2,4)): s.path(curve([(x-w*.20,y) for x,y in P[2:-2]],False),stroke=q['h'],sw=f1(w*.17)); s.circle(K[0][0]-kn*.3,K[0][1]-kn*.35,kn*.22,q['h']); s.circle(K[1][0]-kn*.3,K[1][1]-kn*.35,kn*.22,q['h'])
BX,BY,BW,BH=22,512,456,318
for x in (BX+58,BX+BW-58): s.rect(x-13,BY-26,30,BY+BH-BY+82,'#7d4028',r=6); s.rect(x-15,BY-28,24,BY+BH-BY+82,'#c97a45',r=6); s.rect(x-11,BY-24,6,BY+BH-BY+70,'#eba871',r=3)
s.rect(BX+8,BY+14,BW,BH,NIGHT,r=18,opacity=.28); s.rect(BX,BY,BW,BH,'#7d4028',r=18); s.rect(BX,BY,BW-5,BH-7,'#c97a45',r=18); s.path(f'M{BX+12} {BY+BH*.5}V{BY+22}a11 11 0 0 1 11 -11H{BX+BW*.55}',stroke='#f0b27c',sw=6)
s.rect(BX+17,BY+17,BW-36,BH-40,INKB,r=9)
for j,(mode,txt,n) in enumerate((('real','Right bone','1'),('fake','Wrong bone','0'),('gap','Open gap','0'))):
    y0=BY+23+j*91; s.rect(BX+23,y0,BW-48,84,BRD,r=7); s.rect(BX+23,y0,BW-48,7,BRDL,r=3); cy=y0+43
    if mode=='fake':
        with s.at(BX+62,cy+21,.60,16): fakebone(74,27,8,1.5)
    else: small_leaf(BX+67,cy+31,.78,mode)
    if mode=='gap': s.label(BX+67,cy-1,'?',size=38,color='#ffffff',weight=800)
    s.label(BX+108,cy,txt,size=42,color='#ffffff',weight=700,anchor='start')
    px=BX+BW-59; s.path(f'M{px-20} {y0+5}v9M{px+20} {y0+5}v9',stroke='#c9d9d2',sw=4); s.rect(px-31,cy-31,66,68,INKB,r=9); s.rect(px-34,cy-34,66,66,'#ffd447' if n=='1' else '#fff6df',r=9); s.label(px-1,cy,n,size=66,color=INKB,weight=900)

# ================================================================== Chip, sure of everything
def fist(x,y,an,k):
    """a white glove closed round a bar that runs along an"""
    with s.at(x,y,k,an):
        s.circle(1.5,3,20,'#b9b1da'); s.circle(0,1.5,19,'#ffffff'); s.path('M-13 15a19 19 0 0 0 28 0',stroke='#d9d3ee',sw=5)
        for v in (-13.5,-4.5,4.5,13.5): s.rect(v-4.8,-20,9.6,25,'#ffffff',r=4.8)
        for v in (-9,0,9): s.line(v,-16,v,0,'#c9c0e6',2.6)
class Chip:
    """the book's guide in local units: the body is 200 wide around 0,0; pt() gives the place on the canvas"""
    def __init__(b,x,y,size,col,rot): b.x,b.y,b.k,b.col,b.rot,b.arm=x,y,size/200,col,rot,darken(col,.17)
    def pt(b,u,v): a=rad(b.rot); return b.x+b.k*(u*cos(a)-v*sin(a)),b.y+b.k*(u*sin(a)+v*cos(a))
    def limb(b,P): d=curve(P,False); s.path(d,stroke=b.arm,sw=f1(18*b.k)); s.raw('<g transform="translate(-2 -3)">'); s.path(d,stroke=lighten(b.col,.25),sw=f1(4.5*b.k)); s.raw('</g>')
    def body(b):
        col=b.col; dk,lt=darken(col,.25),lighten(col,.42)
        for v in (-58,-20,20,58): s.rect(v-9,-116,18,26,'#f3d27a',r=5); s.rect(v+2,-116,7,26,'#d9a83c',r=3)
        for v in (-52,52): s.rect(-116,v-9,24,18,'#f3d27a',r=5); s.rect(92,v-9,24,18,'#d9a83c',r=5)
        s.rect(-100,-100,200,200,col,r=42); s.path('M100 -20V58a42 42 0 0 1 -42 42H-58a42 42 0 0 1 -38 -24C-40 92 70 84 100 -20Z',dk,opacity=.75); s.path('M-84 -50a36 36 0 0 1 34 -36',stroke=lt,sw=9)
        for sx in (-1,1):
            for j in range(3): X,Y=(-88 if sx<0 else 62),-56+j*39; s.rect(X,Y,26,32,'#2b2150',r=6); s.rect(X+4,Y+5,18,5,'#7d6fc0',r=2.5); s.rect(X+4,Y+14,18,4,'#51458c',r=2)
        s.rect(-56,-68,112,136,'#efeaff',r=22); s.path('M56 -20V46a22 22 0 0 1 -22 22H-34a22 22 0 0 1 -20 -13C-10 66 44 40 56 -20Z','#d3c8f5'); s.path('M-46 -40a16 16 0 0 1 16 -17',stroke='#ffffff',sw=7)
OR=c.b; CHX,CHY,CHS=1262,274,232; ch=Chip(CHX,CHY,CHS,OR,-6)
for m in (-1,1):                                                   # legs stand straight on the plank
    a=ch.pt(38*m,92); fx,fy=CHX+52*m,PY-14; s.path(f'M{f1(a[0])} {f1(a[1])}Q{f1(fx+8*m)} {f1((a[1]+fy)/2)} {f1(fx)} {f1(fy)}',stroke=ch.arm,sw=20)
    with s.at(fx,fy,1.16): s.path(f'M{-22*m} 12a26 24 0 0 {1 if m>0 else 0} {54*m} 0Z',BL); s.path(f'M{-6*m} -4a18 16 0 0 {1 if m>0 else 0} {16*m} -4',stroke=BLL,sw=5); s.rect(min(-24*m,32*m),9,56,8,BLD,r=4)
with s.at(CHX,CHY,ch.k,-6):
    ch.body()
    s.path('M-45 -47Q-32 -51 -17 -41M45 -47Q32 -51 17 -41',stroke=NIGHT,sw=6.5)                         # proud brows, eyes shut: no need to check
    s.path('M-39 -7q15 -20 30 0M9 -7q15 -20 30 0',stroke=NIGHT,sw=7)
    s.path('M-27 13Q0 21 27 13C27 40 14 50 0 50S-27 40 -27 13Z','#7a1f4a'); s.path('M-23 15Q0 22 23 15L21 25Q0 31 -21 25Z','#ffffff'); s.path('M-14 43q14 -11 28 0q-6 7 -14 7t-14 -7Z','#ff8fa8'); s.ellipse(-42,9,9,6,'#ff9fb8',opacity=.85); s.ellipse(42,9,9,6,'#ff9fb8',opacity=.85)
    s.ellipse(0,-99,124,19,'#a97a45'); s.ellipse(0,-102,124,17,'#e0b878'); s.path('M-72 -104C-74 -182 74 -182 72 -104Q0 -90 -72 -104Z','#f4d69c'); s.path('M14 -162C56 -154 74 -130 72 -104Q52 -98 30 -97C44 -120 40 -146 14 -162Z','#d3a665'); s.path('M-72 -122Q0 -104 72 -122V-103Q0 -88 -72 -103Z','#12695a'); s.path('M-56 -128C-54 -142 -46 -150 -34 -154',stroke='#fff6dc',sw=7)
s.label(GX+25,GY-93,'?',size=100,color='#ffffff',weight=900)
# the made-up bone, already set in the gap
bx,by=GX+22,GY-4; ba=GA+37; BL_=138
with s.at(bx,by,1,ba): fakebone(BL_,37,13,1.5)
u=.66; HLx,HLy=bx+BL_*u*sin(rad(ba)),by-BL_*u*cos(rad(ba)); sh=ch.pt(-94,30); ch.limb([sh,(sh[0]-26,sh[1]+30),(HLx+36,HLy+44),(HLx,HLy)]); fist(HLx,HLy,ba-90,1.12)
# the mallet, ready to fall
MA=36; hx,hy=1418,206
def mallet(x,y,an):
    """x,y = the grip; an = direction of the handle, 0 = up"""
    with s.at(x,y,1,an):
        s.rect(-9,-130,20,184,'#8f4e1e',r=9); s.rect(-10,-130,14,183,'#f2a945',r=7); s.rect(-7,-90,4,130,'#ffe0a0',r=2)
        s.rect(-68,-174,142,84,'#5d2f22',r=15); s.rect(-70,-178,140,82,'#a85c34',r=15); s.path('M-70 -118H70V-111A15 15 0 0 1 55 -96H-55A15 15 0 0 1 -70 -111Z','#86432a'); s.path('M-54 -166H28',stroke='#e09a68',sw=7)
        for v in (-52,34): s.rect(v,-179,20,85,BL); s.rect(v,-179,7,85,BLL); s.rect(v,-118,20,24,BLD)
sh=ch.pt(94,26); ch.limb([sh,(sh[0]+38,sh[1]+6),(hx+14,hy+44),(hx,hy)]); mallet(hx,hy,MA); fist(hx,hy,MA-90,1.12)

# ================================================================== a crate with more made-up bones
CX,CY,CW,CHH=1090,778,286,100
s.poly([(CX+20,CY+CHH),(CX+CW,CY+CHH-24),(CX+CW+54,CY+CHH-10),(CX+CW+34,CY+CHH+8),(CX+16,CY+CHH+8)],SHA,opacity=.6)
s.rect(CX+6,CY-16,CW-12,34,'#06403d',r=4)
def loose(x,y,rot,k,f,w,h):
    with s.at(x,y,k,rot):
        if f=='bone': fakebone(h,30,9,1)
        elif f=='horn': corkscrew(0,0,0,h,w)
        else:
            with bone(f(w,h),FAKE,o=(3,5),rim=(7,6)):
                if f is heart: s.path(f'M{f1(-w*.40)} {f1(-h*.58)}Q{f1(-w*.42)} {f1(-h*.80)} {f1(-w*.24)} {f1(-h*.86)}',stroke=FAKE['h'],sw=8)
                if f is bloom: s.circle(1,-h+w*.5+1,w*.17,FAKE['s']); s.circle(-1,-h+w*.5-1,w*.14,FAKE['h'])
loose(CX+214,CY+16,16,1,'horn',34,108); loose(CX+108,CY+20,-8,1.04,bloom,72,96); loose(CX+42,CY+20,-18,.96,'bone',0,86); loose(CX+166,CY+22,8,1.04,heart,70,80); loose(CX+254,CY+20,30,.84,moonlet,58,76)
s.rect(CX,CY,CW,CHH,'#0a5c54',r=6)
for j in range(3): s.rect(CX,CY+j*34,CW,30,'#17a08c' if j%2==0 else '#139381',r=4); s.rect(CX,CY+j*34,CW,5,'#5fd6bb',r=2)
s.rect(CX+21,CY+20,CW-42,58,'#f4fff8',r=7)
for x in (CX-5,CX+CW-17): s.rect(x,CY-6,22,CHH+12,'#0e7a6c',r=4); s.rect(x,CY-6,7,CHH+12,'#3fc4a8',r=3); [s.circle(x+12,CY+q,3.4,'#06403d') for q in (10,CHH-10)]
s.label(CX+CW/2,CY+49,'Made-up bones',size=31,color=INK,weight=800)

# ================================================================== a lizard sneaks off with the real plate
G1,G2,G3,G4='#38c98a','#1f9b6e','#c9f7c4','#12695a'
def lizard(x,y,k):
    with s.at(x,y,k):
        s.ellipse(6,2,70,7,SHA,opacity=.6)
        def part(P,W,col=G1,dk=G2,n=4,off=(-2,-3)): d=taper(P,W,n=n); s.path(d,dk); s.raw(f'<g transform="translate({off[0]} {off[1]})">'); s.path(taper(P,[w*.76 for w in W],n=n),col); s.raw('</g>')
        part([(-10,-46),(-36,-30),(-34,-12),(-54,-6)],[20,15,11,9],G2,G4); part([(-54,-6),(-64,-14),(-66,-22)],[9,8,5],G2,G4)              # far leg, kicked back
        part([(-6,-48),(-40,-36),(-72,-38),(-94,-56),(-94,-80),(-78,-88),(-70,-76)],[32,24,17,12,9,6,4])                                  # tail
        part([(10,-86),(-14,-104),(-6,-134)],[13,11,9],G2,G4)
        part([(-8,-46),(4,-68),(18,-94)],[42,42,28]); s.path(curve([(6,-34),(22,-52),(32,-76),(30,-92),(20,-72),(8,-50)]),G3)
        part([(0,-44),(30,-34),(18,-12),(24,-3)],[24,17,12,10]); part([(22,-3),(40,-3),(46,-4)],[10,9,5])                                       # near leg in front
        d=[(20,-80),(42,-96),(60,-120),(54,-138)]; s.path(taper(d,[14,12,10,9]),G2); s.raw('<g transform="translate(-2 -2)">'); s.path(taper(d,[10,9,8,7]),G1); s.raw('</g>')
        s.path(curve([(2,-104),(10,-123),(33,-129),(56,-119),(84,-112),(98,-103),(88,-93),(58,-87),(28,-84),(8,-90)]),G2); s.path(curve([(3,-105),(11,-122),(33,-127),(55,-118),(83,-111),(94,-104),(84,-98),(56,-93),(28,-90),(8,-95)]),G1); s.path('M52 -99Q72 -95 92 -102',stroke=G4,sw=3.4); s.path('M22 -122Q30 -126 40 -123',stroke=G3,sw=3.5)
        s.circle(33,-117,11.5,G2); s.circle(32,-118,10,'#ffffff'); s.circle(29,-120,5.2,NIGHT); s.circle(27.6,-121.8,1.7,'#ffffff'); s.circle(86,-107,2,G4)
        for a,b,r in ((-26,-42,4),(-50,-38,3.6),(-72,-41,3),(-4,-58,4.4),(6,-78,4)): s.circle(a,b,r,G4,opacity=.7)
LZ=(1484,874,.95)
with s.at(LZ[0]-26*LZ[2],LZ[1]-140*LZ[2],LZ[2]*.73,72):
    w,h=GAPW,GAPH
    with bone(leaf(w,h),REAL,o=(4,6),rim=(8,6)):
        for q in (-.6,-.32,-.04,.26,.54): s.path(f'M{f1(w*.17*q)} {f1(-h*.10)}Q{f1(w*.62*q)} {f1(-h*.36)} {f1(w*.42*q+w*.02)} {f1(-h*(.80-.32*abs(q)))}',stroke=REAL['s'],sw=3.6)
lizard(*LZ)
with s.at(*LZ):
    for x,y,q in ((53,-140,G1),(-6,-138,G2)): s.path(''.join(f'M{x} {y}l{dx} {dy}' for dx,dy in ((-7,-8),(0,-11),(7,-8))),stroke=q,sw=6); s.circle(x,y,6,q)

# ================================================================== a digger looks twice at a wavy rib
def digger(x,y,k):
    sk,sd,hr='#8d5a3b','#6b3f29','#24142b'
    with s.at(x,y,k):
        s.ellipse(12,1,58,8,SHA,opacity=.7)
        for a,b,cl in (((8,-86),(16,-14),darken('#e8c98a',.22)),((-14,-86),(-18,-14),'#e8c98a')):
            s.line(a[0],a[1]+20,b[0],b[1],sd if a[0]>0 else sk,15); s.path(f'M{a[0]-14} {a[1]-8}H{a[0]+13}L{(a[0]+b[0])/2+13} -44H{(a[0]+b[0])/2-14}Z',cl); s.rect(b[0]-9,-30,19,12,'#fff3d8',r=4); s.path(f'M{b[0]-10} -20H{b[0]+10}V-12Q{b[0]+28} -10 {b[0]+28} 0H{b[0]-10}Z','#7d4028'); s.rect(b[0]-10,-4,38,5,'#4a2318',r=2)
        s.path('M30 -140Q50 -124 58 -146',stroke='#2a55c8',sw=17)                                     # far arm with the glass
        s.path(curve([(-27,-146),(-12,-156),(16,-156),(30,-146),(29,-116),(26,-86,.3),(-25,-84,.3),(-29,-116)]),BL)
        s.path(curve([(30,-146),(29,-116),(26,-86,.3),(4,-85,.3),(14,-116),(12,-150)]),BLD,opacity=.55); s.rect(-27,-92,55,11,'#7d4028',r=4); s.rect(-3,-93,13,13,'#ffd447',r=3)
        s.path('M-20 -153L22 -90',stroke='#ffd98f',sw=6)
        s.rect(-9,-166,20,20,sd,r=7); s.path('M-16 -156Q2 -138 20 -155L16 -146Q2 -132 -12 -146Z','#ffcf3d')
        s.circle(-27,-200,16,hr); s.ellipse(1,-186,28,31,sk); s.path('M29 -186A28 31 0 0 1 -8 -157C16 -160 24 -178 20 -206Q29 -198 29 -186Z',sd,opacity=.45); s.ellipse(29,-181,6,5,sk)
        s.path('M-29 -182C-34 -224 24 -230 29 -198C16 -206 2 -206 -8 -201C-10 -194 -12 -186 -16 -180C-20 -174 -26 -174 -29 -182Z',hr); s.path('M-30 -197C-14 -214 16 -214 29 -199',stroke='#ffcf3d',sw=7); s.circle(-15,-179,5.5,sk)
        for e in (9,22): s.ellipse(e,-188,4.2,5.6,'#ffffff'); s.circle(e+1.6,-188.6,3,NIGHT)
        s.path('M3 -198q6 -6 12 -2M18 -202q5 -3 9 1',stroke=hr,sw=3.6); s.ellipse(17,-168,3.6,4.6,'#4a1d1d'); s.circle(4,-176,4.4,'#d9705a',opacity=.6)
        s.path('M-22 -142Q-50 -122 -28 -98',stroke='#2a55c8',sw=18); s.path('M-23 -144Q-50 -124 -30 -100',stroke=BL,sw=13); s.circle(-25,-95,8.5,sk)
        s.line(60,-146,72,-162,'#7d4028',9); s.circle(90,-188,32,'#e8fff6',opacity=.36); s.circle(90,-188,32,'none',stroke='#b8690f',sw=11); s.circle(90,-188,32,'none',stroke='#ffcf4a',sw=6.5); s.path('M70 -194A21 21 0 0 1 84 -210',stroke='#ffffff',sw=5.5); s.circle(60,-146,8.5,sk)
        s.path('M58 -147h7',stroke=sd,sw=2.5)
digger(832,868,1.0)
s.save('/home/user/sky-book/art/georgia-tech-vempala-1.svg')
