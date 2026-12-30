import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('florida-wu-1','lagoon',title='A ship whose sail is a doctor\'s note',
  desc='A big coral ship named GatorTron, with an alligator figurehead, sails on a bright sea with a doctor at the wheel. Its giant yellow sail is a doctor\'s note drawn like a treasure map. Chip, a violet GPU character in a captain\'s hat, sits on a swing in front of the sail and paints a red X beside the words skin rash. A dotted trail leads there from a red X beside the word medicine. A black patch hides the name. Behind the ship a small gray chip rows a tiny boat.')
c=s.c; INK=c.ink; cos,sin,rad,pi=math.cos,math.sin,math.radians,math.pi
CORAL,GOLD,VIO=c.a,c.b,c.d; GOLDD='#dd981b'; RED,REDD='#e01f4f','#a3133d'; CREAM='#fff6df'; WOOD,WOODD,WOODL='#b9713f','#8a4c2c','#e0a26c'

# ================================================================== helpers
def smooth(P,closed=False,k=1/6):
    """a soft curve through the points"""
    n=len(P); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        a=P[(i-1)%n] if closed or i>0 else P[0]; p=P[i]; q=P[(i+1)%n]; b=P[(i+2)%n] if closed or i+2<n else P[-1]
        d+=f'C{f1(p[0]+(q[0]-a[0])*k)} {f1(p[1]+(q[1]-a[1])*k)} {f1(q[0]-(b[0]-p[0])*k)} {f1(q[1]-(b[1]-p[1])*k)} {f1(q[0])} {f1(q[1])}'
    return d+('Z' if closed else '')
def polyd(P): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in P)
@contextlib.contextmanager
def inside(d):
    """everything drawn in here is cut to the shape d (a path string or svg shapes)"""
    cp=s.clip(d if d[0]=='<' else f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def glow(col,o0,mid=.5):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'

# ================================================================== sky
s.rect(-2,-2,1604,664,s.grad('#0a4d8c','#0d78ab','#1fb0c0','#9deed6'))
SX,SY=158,138; d=''
for i in range(17):
    a,b=2*pi*(i+.27)/17,2*pi*(i+.77)/17; d+=f'M{SX} {SY}L{f1(SX+1900*cos(a))} {f1(SY+1900*sin(a))}L{f1(SX+1900*cos(b))} {f1(SY+1900*sin(b))}Z'
s.path(d,'#d6fff4',opacity=.10)
s.circle(SX,SY,330,glow('#ffe9a0',.75)); s.circle(SX,SY,104,'#ffe38a',opacity=.45); s.circle(SX,SY,76,GOLD); s.path(f'M{SX-52} {SY-18}A56 56 0 0 1 {SX-8} {SY-55}',stroke='#fff2b0',sw=10)
def cloud(x,y,P,col='#ffffff',sh='#a9e6e4',k=1.0):
    """cumulus with a flat foot at y; puffs P = (dx, height of centre, r); lit from the top left"""
    C=[(x+a*k,y-b*k,r*k) for a,b,r in P]; un=''.join(f'<circle cx="{f1(a)}" cy="{f1(b)}" r="{f1(r)}"/>' for a,b,r in C); x0=min(a-r for a,b,r in C)-20; x1=max(a+r for a,b,r in C)+20; y0=min(b-r for a,b,r in C)-20
    with inside(f'<rect x="{f1(x0)}" y="{f1(y0)}" width="{f1(x1-x0)}" height="{f1(y-y0)}"/>'):
        with inside(un):
            s.rect(x0,y0,x1-x0,y-y0,sh); s.raw(f'<g fill="{col}">'+''.join(f'<circle cx="{f1(a-r*.16)}" cy="{f1(b-r*.20)}" r="{f1(r)}"/>' for a,b,r in C)+'</g>')
cloud(190,560,[(-170,22,46),(-104,58,70),(-20,92,92),(72,60,74),(140,24,48)],k=1.05)
cloud(1478,268,[(-140,20,38),(-84,54,60),(0,84,82),(88,56,66),(156,24,46)],k=1.0)
cloud(1310,640,[(-190,26,50),(-110,60,74),(-10,44,60),(90,70,86),(200,54,74),(300,30,56)],col='#dcfbf1',sh='#8fdfd6',k=.95)
def gull(x,y,k,rot=0):
    with s.at(x,y,k,rot): s.path('M-44 -8C-30 -26 -12 -20 0 0C10 -22 30 -30 46 -16C30 -16 16 -6 6 12Q0 18 -6 12C-14 -4 -28 -12 -44 -8Z','#ffffff'); s.path('M46 -16C30 -16 16 -6 6 12L2 6C12 -12 26 -20 46 -16Z','#a9d5e4')
gull(300,318,.74,-6); gull(70,330,.52,8); gull(1530,72,.62,-4)

# ================================================================== the sea and an island far away
HZ=640
s.path(f'M1330 {HZ+4}C1360 612 1400 606 1440 610C1470 586 1530 580 1570 598C1590 604 1604 606 1612 606V{HZ+4}Z','#2f9f8d'); s.path(f'M1440 {HZ+4}C1470 622 1540 604 1612 622V{HZ+4}Z','#1f8578')
def palm(x,y,h,lean,col='#17706a'):
    tx,ty=x+lean*h,y-h; s.path(f'M{f1(x)} {f1(y)}Q{f1(x+lean*h*.1)} {f1(y-h*.6)} {f1(tx)} {f1(ty)}',stroke=col,sw=h*.09)
    for a,l in ((-168,.62),(-128,.5),(-70,.5),(-18,.62),(30,.5),(150,.46)): ax,ay=tx+cos(rad(a))*h*l,ty+sin(rad(a))*h*l*.7+h*.13; mx,my=(tx+ax)/2+sin(rad(a))*h*.06,(ty+ay)/2-h*.17; s.path(f'M{f1(tx)} {f1(ty)}Q{f1(mx)} {f1(my)} {f1(ax)} {f1(ay)}Q{f1(mx)} {f1(my+h*.14)} {f1(tx)} {f1(ty+h*.05)}Z',col)
palm(1474,604,62,.16); palm(1546,600,78,-.14)
s.rect(-2,HZ,1604,366,s.grad('#49d3cb','#1fb3bd','#118fa8','#0f7f9c'))
R=random.Random(7)
for k in range(64):
    t=(k/64)**1.25; y=HZ+10+t*250; w=(26+110*t)*R.uniform(.6,1.3); x=R.uniform(-30,1610); s.path(f'M{f1(x-w/2)} {f1(y)}q{f1(w/2)} {f1(-7-9*t)} {f1(w)} 0q{f1(-w/2)} {f1(-1-2*t)} {f1(-w)} 0Z','#c9fbee' if k%3 else '#0f86a0',opacity=.75)

# ================================================================== geometry of the ship
sheer=lambda x: 782-(138 if x<800 else 153)*((x-800)/(508 if x<800 else 510))**2        # the gold line from stern to bow
SA,SB,SC_,SD=285,440,1120,1330
qrail=lambda x: sheer(x)-84
wrail=lambda x: sheer(x)-30
frail=lambda x: sheer(x)-54
span=lambda f,a,b,n=14: [(a+(b-a)*i/n,f(a+(b-a)*i/n)) for i in range(n+1)]
STEM='C1322 694 1268 832 1165 968'; STERN='C322 830 296 690'
HULL=polyd(span(qrail,SA,SB)+span(wrail,SB,SC_)+span(frail,SC_,SD))+STEM+f'H372{STERN} {SA} {f1(qrail(SA))}Z'
CX0,CY0,CS=1062,470,236; K=CS/200          # Chip

# ================================================================== foremast with a striped sail, behind everything else on board
s.rect(1226,-4,24,680,WOODD); s.rect(1226,-4,9,680,WOOD)
F1='M1096 74H1392C1424 150 1420 230 1378 304Q1240 262 1106 310C1080 230 1076 150 1096 74Z'
s.path(F1,'#fff3e0')
with inside(F1):
    for k in range(5):
        x=1076+k*74; s.path(f'M{x} 60H{x+37}Q{x+37+(k-1.6)*16} 200 {x+35+(k-2)*3} 330H{x-2+(k-2)*3}Q{x+(k-2.1)*16} 200 {x} 60Z',CORAL)
    s.path('M1392 60C1400 160 1392 240 1340 330H1440V60Z',INK,opacity=.16); s.path('M1090 74H1400V92H1090Z',INK,opacity=.14)
s.rect(1082,58,328,20,WOOD,r=10); s.rect(1082,70,328,8,WOODD,r=4)

# ================================================================== main mast and the giant note
s.rect(752,-4,38,790,WOODD); s.rect(752,-4,15,790,WOOD)
NX,NY,NW,NH,ARC=770,118,378,622,46
def S(u,v): return NX+u*(NW+24*sin(pi*min(1,v*.92))-8*v), NY+v*NH-ARC*v*(1-u*u)
def tilt(u,v): (a,b),(e,f)=S(u-.02,v),S(u+.02,v); return math.degrees(math.atan2(f-b,e-a))
def UV(x,y):
    """paper coordinates of a canvas point"""
    u,v=(x-NX)/NW,(y-NY)/NH
    for _ in range(12): a,b=S(u,v); u+=(x-a)/NW; v+=(y-b)/NH
    return u,v
def rim(inset,amp,step,seed):
    """outline of the note, moved in by inset units and roughened"""
    r=random.Random(seed); P=[]; hu,hv=inset/NW,inset/NH; n1,n2=int(2*NW/step),int(NH/step)
    j=lambda: r.uniform(-amp,amp)
    P+=[(-1+hu+(2-2*hu)*i/n1,hv+j()/NH) for i in range(n1)]+[(1-hu+j()/NW,hv+(1-2*hv)*i/n2) for i in range(n2)]+[(1-hu-(2-2*hu)*i/n1,1-hv+j()/NH) for i in range(n1)]+[(-1+hu+j()/NW,1-hv-(1-2*hv)*i/n2) for i in range(n2)]
    return smooth([S(u,v) for u,v in P],True)
P0,P1=rim(0,7,15,3),rim(9,5,13,4)
s.path(P0,'#c57f35'); s.path(P1,'#fff0bd')
with inside(P1):
    s.path(rim(34,9,62,11),stroke='#7fd3c4',sw=5); s.path(rim(23,9,62,11),stroke='#b9e6d0',sw=4)
    s.path(rim(48,9,62,11),'#ffdc7c',stroke='#cf8f35',sw=6)                                    # the island of typed lines
    s.poly([S(-1.1,.0),S(1.1,.0),S(1.1,.028),S(-1.1,.028)],'#c57f35',opacity=.35)
def bar(x0,x1,y,col='#d29a3f',h=15):
    """one typed word, bent with the sail"""
    a,b,m=UV(x0+h/2,y),UV(x1-h/2,y),UV((x0+x1)/2,y); v=m[1]; p,q,z=S(a[0],v),S(b[0],v),S((a[0]+b[0])/2,v); s.path(f'M{f1(p[0])} {f1(p[1])}Q{f1(2*z[0]-(p[0]+q[0])/2)} {f1(2*z[1]-(p[1]+q[1])/2)} {f1(q[0])} {f1(q[1])}',stroke=col,sw=h)
def typed(y,words,x=452,**k):
    for w in words:
        if w>0: bar(x,x+w,y,**k)
        x+=abs(w)+15
def on(x,y): u,v=UV(x,y); return s.at(x,y,1,tilt(u,v))
s.prop('stethoscope',496,189,92,rotate=-8)
with on(748,196): s.label(0,0,"doctor\u2019s note",size=62,color=INK,weight=900)
typed(262,(92,58,120,66),x=712); typed(314,(96,150,58,120,44))
with on(572,262): s.rect(-120,-27,240,54,NIGHT,r=6); s.label(0,1,'name hidden',size=37,color='#ffffff')
typed(446,(66,-38,82,108,56)); typed(500,(66,-38,140,60,36)); typed(554,(-96,82,118))
with on(664,384): s.label(0,0,'medicine',size=56,color=INK,weight=800)
with on(664,608): s.label(0,0,'skin rash',size=56,color=INK,weight=800)
with inside(P1): a,b,e,f,g=S(.60,-.02),S(1.06,.5),S(.66,1.04),S(1.12,1.04),S(1.12,-.02); s.path(f'M{f1(a[0])} {f1(a[1])}Q{f1(b[0])} {f1(b[1])} {f1(e[0])} {f1(e[1])}L{f1(f[0])} {f1(f[1])}L{f1(g[0])} {f1(g[1])}Z','#c57f35',opacity=.26)       # the side of the sail that turns away from the sun

# pill bottle and spotty hand: the landmarks of this map
with s.at(498,378,1.06,-7):
    s.path('M-34 -26H34V40a10 10 0 0 1 -10 10H-24a10 10 0 0 1 -10 -10Z','#ff8a3d'); s.path('M14 -26H34V40a10 10 0 0 1 -10 10H4C14 30 18 0 14 -26Z','#d9602b'); s.rect(-34,-8,68,34,'#fff8ea'); s.rect(-25,1,38,6,'#7a4ff0',r=3); s.rect(-25,12,26,6,'#c9b8f0',r=3); s.rect(-40,-50,80,27,'#ffffff',r=6); s.rect(12,-50,28,27,'#cfe3ea',r=6)
    for q in range(-26,34,13): s.line(q,-44,q,-29,'#b7d3de',3.5)
s.prop('raised-hand-medium-light',508,604,112,rotate=-6)
for x,y,r in ((491,608,6.5),(509,592,5.5),(525,610,7),(506,624,6),(489,627,5),(524,633,5.5),(497,577,4.5),(516,571,4.5),(530,588,4.5)): s.circle(x,y,r,RED)

# the trail and the two X marks
X1,X2=(829,381),(834,606)
TR=smooth([(800,408),(752,424),(640,422),(566,430),(544,471),(566,514),(640,528),(740,525),(792,539),(809,561)])
s.path(TR,stroke=RED,sw=10,dash='21 17',cap='butt')
def xmark(x,y,z):
    J=(((-1,-1),(1,1)),((1,-1),(-1,1)))
    for a,b in J: s.line(x+a[0]*z+3,y+a[1]*z+5,x+b[0]*z+3,y+b[1]*z+5,REDD,19)
    for a,b in J: s.line(x+a[0]*z,y+a[1]*z,x+b[0]*z,y+b[1]*z,RED,19)
    s.line(x-z*.9,y-z*1.02,x-z*.3,y-z*.42,'#ff6f8f',5)
xmark(*X1,28); xmark(*X2,31)

# the yard that carries the note
s.path('M322 100C330 86 420 84 780 84S1236 86 1244 100C1236 114 1140 118 780 118S330 114 322 100Z',WOOD); s.path('M322 100C330 114 420 118 780 118S1236 114 1244 100C1100 108 460 108 322 100Z',WOODD); s.path('M380 92Q600 88 720 88',stroke=WOODL,sw=5)
for x in (330,1236): s.circle(x,100,16,GOLD); s.circle(x-4,95,5,'#fff2b0')
for k in range(11): x=420+k*70; s.path(f'M{x-7} 84C{x-13} 100 {x-13} 116 {x-5} 130H{x+7}C{x+1} 116 {x+1} 100 {x+7} 84Z','#fffaf0'); s.path(f'M{x+1} 84h6C{x+1} 100 {x+1} 116 {x+7} 130h-6C{x-5} 116 {x-5} 100 {x+1} 84Z','#d8c6a6')

# ================================================================== figurehead: a proud wooden alligator
G,GD,GL,GY,GLINE='#35c46a','#1f9150','#8be59a','#f3f0a6','#14693c'
with s.at(1352,452,.96):
    for x,y,q in ((-92,96,-84),(-88,46,-84),(-80,-4,-74),(-62,-50,-54)):
        with s.at(x,y,1,q): s.path('M-24 8Q-6 -34 4 -34Q12 -30 24 8Z',GOLD); s.path('M4 -34Q12 -30 24 8H8Q10 -14 4 -34Z','#e59a1c')
    NECK='M-112 210C-96 140 -90 70 -86 10C-82 -56 -58 -98 -20 -104C6 -106 18 -84 34 -74C70 -62 116 -60 148 -66C170 -88 206 -92 224 -66C238 -44 232 -20 214 -14C160 -8 116 0 84 7C62 14 44 30 36 54C8 66 -12 90 -30 128L-46 210Z'
    LOW='M-34 2C-8 20 34 22 74 12C124 0 170 -6 204 -12C220 -4 216 16 196 26C150 46 80 52 40 56C12 66 -8 92 -24 132L-40 200H-78C-62 100 -58 40 -34 2Z'
    s.path(LOW,GY)
    with inside(LOW):
        s.path('M-10 40C40 50 120 36 214 0V60H40C6 72 -16 110 -34 210H-60C-40 120 -30 70 -10 40Z','#cfd06a',opacity=.6)
        for j in range(8): s.path(f'M-90 {76+j*18}Q-40 {88+j*18} 20 {72+j*18}',stroke='#cfcb68',sw=5)
    s.path(NECK,G)
    with inside(NECK): s.path('M-34 4C0 24 60 12 214 -14L230 -30C150 -22 60 -16 10 -10C-30 -4 -44 20 -50 60C-56 110 -58 160 -58 220H98V2Z',GD,opacity=.55); s.path('M-78 40C-76 -30 -56 -74 -24 -88',stroke=GL,sw=9)
    for x,y in ((62,14),(98,6),(134,-1),(170,-6)): s.path(f'M{x-13} {y+2}L{x+1} {y+21}Q{x+4} {y+23} {x+5} {y+18}L{x+13} {y-2}Z','#ffffff')
    s.path('M-52 -27C-52 2 2 23 74 9C130 -2 180 -10 218 -16',stroke=GLINE,sw=7)
    s.circle(-8,-104,38,G); s.circle(-4,-104,26,'#ffffff'); s.circle(-11,-100,14,NIGHT); s.circle(-16,-106,5,'#ffffff'); s.path('M-32 -108A29 29 0 0 1 24 -112Q-4 -122 -32 -108Z',GD)
    s.ellipse(192,-66,9,6,GLINE); s.ellipse(-24,-46,17,10,'#ff8fae',opacity=.75); s.path('M60 -52Q104 -44 146 -52',stroke=GL,sw=7)

# ================================================================== a doctor at the ship's wheel
WX,WY,WR=409,570,42
with s.at(348,474,1.0):
    sk,sd,hr='#8d5a3b','#6f412b','#2a1626'
    s.path('M-46 140C-54 60 -46 40 -20 34H20C50 40 60 56 58 140Z','#ffffff'); s.path('M20 34C50 40 60 56 58 140H26C40 90 36 60 20 34Z','#cfe0ea'); s.poly([(-16,34),(16,34),(0,74)],'#1fa8a0'); s.path('M-22 34L-6 84L0 72L-14 32ZM22 34L6 84L0 72L14 32Z','#e2edf3')
    s.path('M-18 36Q-24 70 -2 84Q22 72 18 36',stroke=INK,sw=5); s.circle(-2,88,8,'#c9d6df',stroke=INK,sw=4)
    s.rect(-11,16,22,26,sd,r=8)
    for a,b,r in ((-34,-34,26),(34,-34,26),(-20,-58,28),(20,-58,28),(0,-64,28),(-40,-10,18),(40,-10,18)): s.circle(a,b,r,hr)
    s.path('M-44 -44a40 40 0 0 1 26 -30',stroke='#5c3a55',sw=6)
    s.ellipse(0,-14,34,38,sk); s.path('M34 -14A34 38 0 0 1 -14 20C16 14 28 -14 24 -44Q34 -32 34 -14Z',sd,opacity=.6); s.path('M-35 -22C-32 -58 32 -58 35 -22C28 -40 14 -46 0 -45C-14 -44 -28 -40 -35 -22Z',hr)
    for e in (-10,18): s.ellipse(e+2,-20,4.8,6.8,NIGHT); s.circle(e+3.8,-23,2,'#ffffff')
    s.path('M-19 -33q8 -5 15 0M12 -34q7 -5 13 0',stroke=hr,sw=4); s.path('M-8 0Q6 16 20 -1Z','#ffffff'); s.path('M-8 0Q6 16 20 -1',stroke='#5a2a1e',sw=3.5); s.circle(-18,-3,5.5,'#e0705f',opacity=.6); s.circle(27,-5,4.5,'#e0705f',opacity=.6)
for q in range(8):
    a=pi*q/4+.2; s.line(WX+12*cos(a),WY+12*sin(a),WX+(WR+15)*cos(a),WY+(WR+15)*sin(a),WOODD,8)
s.circle(WX,WY,WR,'none',stroke=WOODD,sw=15); s.circle(WX-1.5,WY-2,WR,'none',stroke=WOOD,sw=11); s.circle(WX,WY,13,GOLD); s.circle(WX-3,WY-3,5,'#fff2b0')
for x0,y0,bx,by,hx,hy in ((384,528,396,546,WX-22,WY-46),(314,540,322,588,WX-54,WY+8)):
    s.path(f'M{x0} {y0}Q{bx} {by} {hx} {hy}',stroke='#cfe0ea',sw=27); s.path(f'M{x0-1} {y0-3}Q{bx-1} {by-3} {hx-1} {hy-3}',stroke='#ffffff',sw=20); s.circle(hx+7,hy+1,11.5,'#8d5a3b')

# ================================================================== the hull
s.path(HULL,'#ff7a59')
seg=lambda f0,f1_,a,b,n=14: polyd(span(f0,a,b,n)+span(f1_,a,b,n)[::-1])+'Z'
with inside(HULL):
    Lx=lambda t:[(x,sheer(x)*(1-t)+968*t) for x in range(270,1351,30)]; yy=lambda x,t: sheer(x)*(1-t)+968*t; r=random.Random(3)
    for j in range(6):
        t0,t1=j*.165+.10,(j+1)*.165+.10
        if j%2==0: s.path(polyd(Lx(t0)+Lx(t1)[::-1])+'Z','#f86e50')
        s.path(polyd(Lx(t0)),stroke='#dd5742',sw=4.5)
        for x in ((560,1010),(420,1230),(690,1100),(470,900),(620,1060),(520,980))[j]:
            s.line(x,yy(x,t0),x+2,yy(x,t1),'#dd5742',4.5)
            for q in (-12,14): s.circle(x+q,yy(x,(t0+t1)/2),3.4,'#c9483c')
    s.path('M1345 500C1332 690 1254 850 1124 980H1200L1400 900V500Z','#9c2f45',opacity=.33); s.path('M250 1000V895Q800 962 1300 850V1000Z','#a93a4e',opacity=.45)
    s.path('M300 640C312 700 326 770 350 850',stroke='#ffb39a',sw=9)
    s.path(seg(lambda x:sheer(x)+16,lambda x:sheer(x)+30,270,1345,30),'#b9404a',opacity=.55)
    s.path(seg(qrail,sheer,270,SB),VIO); s.path(seg(wrail,sheer,SB,SC_),VIO); s.path(seg(frail,sheer,SC_,1345),VIO)
    s.path(seg(lambda x:sheer(x)-14,sheer,270,1345,30),'#5a34c4')
s.path(seg(lambda x:sheer(x)-4,lambda x:sheer(x)+14,SA+3,SD-2,30),GOLD); s.path(polyd(span(lambda x:sheer(x)+11,SA+3,SD-3,30)),stroke=GOLDD,sw=6,cap='butt')
for f,a,b in ((qrail,SA-10,SB+10),(wrail,SB,SC_),(frail,SC_-10,SD+8)): s.path(polyd(span(f,a,b)),stroke=CREAM,sw=17); s.path(polyd([(x,y+7) for x,y in span(f,a,b)]),stroke='#d9b98a',sw=4)
s.path(f'M{SD} {f1(frail(SD)+6)}{STEM}',stroke=GOLD,sw=16,cap='butt'); s.path(f'M{SD+5} {f1(frail(SD)+6)}C1327 694 1273 832 1170 968',stroke=GOLDD,sw=6,cap='butt')
for x in (322,366,410):                              # lit cabin windows in the stern
    y=(qrail(x)+sheer(x))/2+2; a=math.degrees(math.atan((sheer(x+5)-sheer(x-5))/10))
    with s.at(x,y,1,a): s.path('M-17 26V-10A17 17 0 0 1 17 -10V26Z',GOLD); s.path('M-11 20V-9A11 11 0 0 1 11 -9V20Z','#fff3b0'); s.path('M0 -20V20M-11 2H11',stroke='#e0a21f',sw=4)
def porthole(x,dy,r=29):
    y=sheer(x)+dy; s.circle(x+3,y+5,r,'#a93a4e'); s.circle(x,y,r,GOLD); s.circle(x,y,r-8,'#0a4d6e'); s.path(f'M{x-13} {y-4}a15 15 0 0 1 10 -11',stroke='#9deed6',sw=6)
for x,d in ((396,66),(484,64),(1110,62),(1192,58)): porthole(x,d)
# carved name board
BD='M566 800H1028C1034 812 1044 816 1058 816V872C1044 872 1034 876 1028 888H566C560 876 550 872 536 872V816C550 816 560 812 566 800Z'
with s.at(6,9): s.path(BD,'#a93a4e')
s.path(BD,GOLD); s.path('M576 812H1018C1024 822 1034 827 1045 828V860C1034 861 1024 866 1018 876H576C570 866 560 861 549 860V828C560 827 570 822 576 812Z','#3a1f96')
s.raw('<text x="798" y="867" font-family="Gabarito" font-size="67" font-weight="900" text-anchor="middle" letter-spacing="2.4" fill="#ffffff">GatorTron</text>')

# a parrot on the rail, reading along
s.prop('parrot',618,694,112,flip=True)

# ================================================================== Chip on a swing
s.circle(CX0,132,17,GOLD); s.circle(CX0,132,7,WOODD); s.line(CX0,146,CX0,196,'#fffaf0',9)
RY0=CY0+100*K
for sx in (-1,1): s.line(CX0,196,CX0+sx*140,RY0+8,'#fffaf0',9)
s.circle(CX0,196,10,GOLD)
s.rect(CX0-156,RY0-2,312,24,WOOD,r=7); s.rect(CX0-156,RY0+13,312,9,WOODD,r=4)
s.chip(CX0,CY0,CS,pose='stand',mood='happy',color=VIO,shoes=CORAL,shadow=False,arms=False,look=(-7,5))
with s.at(CX0,CY0,K):                                # a painter's face: brows up, tongue out
    s.path('M-15 25q-1 17 10 16q10 -2 8 -13Z','#ff7f9d'); s.path('M-9 28q1 5 1 8',stroke='#d9537a',sw=3); s.path('M-19 17q19 21 38 -1',stroke=NIGHT,sw=6.5); s.path('M-42 -40q11 -9 23 -4M9 -44q12 -5 23 3',stroke=NIGHT,sw=5)
def hat(x,y,k):
    with s.at(x,y,k):
        PL='M52 -166C50 -214 84 -258 132 -254C150 -252 160 -238 156 -226C148 -230 142 -228 140 -222C146 -214 138 -206 128 -208C126 -196 114 -192 106 -198C100 -186 88 -184 80 -190C76 -178 72 -168 70 -158Z'
        s.path(PL,'#46e3c4')
        with inside(PL): s.path('M66 -150C74 -200 104 -236 160 -240V-150Z','#1fb8a4')
        s.path('M62 -166C66 -206 92 -236 134 -242',stroke='#d6fff3',sw=6)
        s.path('M-134 -88C-120 -112 -96 -122 -84 -142C-60 -186 60 -186 84 -142C96 -122 120 -112 134 -88C70 -112 -70 -112 -134 -88Z','#14306b'); s.path('M20 -174C52 -170 74 -160 84 -142C96 -122 120 -112 134 -88C108 -98 78 -104 48 -106C62 -130 48 -158 20 -174Z','#0c2050')
        s.path('M-134 -88C-120 -112 -96 -122 -84 -142C-60 -186 60 -186 84 -142C96 -122 120 -112 134 -88',stroke=GOLD,sw=10); s.circle(0,-138,17,GOLD); s.circle(0,-138,9,CORAL)
hat(CX0,CY0,K)
LX,LY=CX0-.48*CS,CY0+.09*CS; HX,HY=890,506           # brush hand
s.arm(LX,LY,LX-40,LY+70,HX,HY,CS,VIO)
tip=(867,569); a=math.degrees(math.atan2(HY-tip[1],HX-tip[0]))
with s.at(*tip,1,a):
    s.path('M70 -12L158 -8a8 8 0 0 1 0 16L70 12Z',GOLD); s.path('M70 3L164 2a8 8 0 0 1 -6 6L70 12Z',GOLDD); s.path('M-6 -4C6 -22 24 -22 46 -18V18C24 22 6 22 -4 10Z',RED); s.path('M-4 10C6 22 24 22 46 18V4Q20 10 -4 10Z',REDD); s.rect(44,-20,26,40,'#cfd8e6',r=3); s.rect(44,4,26,16,'#93a6bf',r=3)
s.glove(HX+6,HY-14,CS)
RX_,RY_=CX0+.48*CS,CY0+.09*CS; PX,PY=1212,532        # paint pot hand
s.path(f'M{PX-30} {PY+38}Q{PX} {PY-34} {PX+30} {PY+38}',stroke='#93a6bf',sw=6)
s.arm(RX_,RY_,RX_+42,RY_-10,PX,PY,CS,VIO); s.glove(PX,PY,CS)
s.path(f'M{PX-37} {PY+36}H{PX+37}L{PX+30} {PY+98}H{PX-30}Z','#dfe8f2'); s.path(f'M{PX+10} {PY+36}H{PX+37}L{PX+30} {PY+98}H{PX+6}Z','#a9b9cf'); s.ellipse(PX,PY+36,37,10,'#f4f8ff'); s.ellipse(PX,PY+37,30,7,RED); s.path(f'M{PX-28} {PY+38}V{PY+62}a6 6 0 0 0 12 0V{PY+54}a6 6 0 0 1 12 0V{PY+42}Z',RED)

# ================================================================== the older AI in its rowboat
BX,BY=152,838
with s.at(BX,BY,.94):
    s.ellipse(6,38,112,14,'#0c6c88',opacity=.6)
    s.line(-74,10,-74,-104,WOOD,7); s.circle(-74,-106,6,GOLD); s.path('M-77 -100C-92 -106 -112 -92 -138 -98C-134 -78 -140 -58 -136 -38C-114 -30 -94 -42 -77 -36Z','#c57f35'); s.path('M-77 -95C-92 -100 -112 -87 -132 -92C-129 -76 -134 -60 -131 -43C-112 -36 -94 -47 -77 -41Z','#ffe9a6')
    for y,a,b in ((-80,-122,-88),(-68,-120,-100),(-54,-94,-84)): s.line(a,y,b,y,'#d29a3f',5)
    s.line(-121,-62,-107,-48,RED,6); s.line(-107,-62,-121,-48,RED,6)
    s.chip(0,-28,88,pose='sit',mood='worried',color='#9db4c4',shoes='#6d8798',shadow=False,arms=False,look=(5,-5))
    for sx in (-1,1): s.path(f'M{sx*41} -18Q{sx*62} -10 {sx*66} -16',stroke='#8199aa',sw=8)
    s.path('M-104 -10C-70 0 70 0 104 -14C100 22 74 42 40 42H-46C-76 42 -100 20 -104 -10Z',GOLD); s.path('M104 -14C100 22 74 42 40 42H-10C50 36 70 10 72 -6Z',GOLDD); s.path('M-104 -10C-70 0 70 0 104 -14',stroke='#fff6df',sw=9); s.path('M-96 12Q0 26 92 10',stroke='#c77f1a',sw=5)
    for sx in (-1,1): s.line(sx*66,-16,sx*118,44,WOOD,8); s.path(f'M{sx*106} 32L{sx*120} 28L{sx*136} 60L{sx*118} 64Z',WOODD); s.circle(sx*66,-16,8,'#ffffff')
    for x,y,z in ((62,-74,1),(82,-56,.76),(54,-100,.7)): s.path(f'M{x} {y}q{f1(-9*z)} {f1(13*z)} 0 {f1(18*z)}q{f1(9*z)} {f1(-5*z)} 0 {f1(-18*z)}Z','#d6fbff')
s.tag(BX+22,694,'older AI',fill='#ffffff',size=38,color=INK)

# ================================================================== dolphins, and waves in front
def dolphin(x,y,k,rot,col='#2f6fe0'):
    dk,lt=darken(col,.25),lighten(col,.35)
    with s.at(x,y,k,rot):
        s.path('M-104 2C-122 -8 -146 -8 -160 6C-146 8 -138 14 -132 20C-138 32 -138 44 -130 56C-122 42 -108 30 -94 20Z',dk)
        s.path('M-6 -52C-18 -74 -40 -88 -62 -90C-50 -72 -48 -58 -46 -44Z',dk)
        B='M108 16C98 8 86 4 80 -4C70 -30 40 -52 0 -52C-46 -52 -84 -28 -108 4C-106 14 -100 20 -92 20C-60 0 -30 0 6 8C40 18 70 26 92 24C102 24 110 22 108 16Z'
        s.path(B,col)
        with inside(B): s.path('M112 14C80 18 40 8 0 2C-40 -4 -70 4 -110 26V60H120Z','#dff4ff'); s.path('M-90 -10C-60 -36 -30 -44 6 -44',stroke=lt,sw=8)
        s.path('M30 8C22 30 6 46 -12 52C-12 34 -6 18 4 4Z',dk); s.circle(66,-6,5.5,NIGHT); s.circle(64.4,-8,1.9,'#ffffff'); s.path('M82 12Q92 16 104 14',stroke=dk,sw=4)
def splash(x,y,k=1):
    for a,b,r in ((-34,-10,8),(-20,-30,6),(0,-40,9),(18,-26,6),(34,-12,9),(6,-14,7)): s.circle(x+a*k,y+b*k,r*k,'#ffffff')
    s.path(f'M{f1(x-56*k)} {f1(y+8*k)}Q{f1(x-20*k)} {f1(y-22*k)} {f1(x)} {f1(y-12*k)}Q{f1(x+24*k)} {f1(y-26*k)} {f1(x+58*k)} {f1(y+8*k)}Z','#ffffff')
dolphin(1536,682,.36,-20,'#4c8df0'); splash(1352,902,1.1); dolphin(1462,786,1.06,-17)
def bow(x,y,k,flip=False):
    with s.at(x,y,k,0,flip):
        s.path('M-96 26C-60 6 -34 -40 22 -48C58 -52 92 -36 100 -10C88 -20 72 -20 64 -8C92 -14 122 0 134 26Z','#ffffff'); s.path('M-60 26C-34 4 -10 -22 28 -26C48 -28 62 -20 64 -8C52 -14 38 -10 34 4C54 0 74 10 82 26Z','#a5ecdf')
        for a,b,r in ((58,-66,8),(92,-52,6),(118,-26,7),(28,-70,5)): s.circle(a,b,r,'#ffffff')
bow(1216,898,1.0); bow(330,902,.62,True)
base=lambda x,lo,hi: lo+(hi-lo)*math.exp(-((x-800)/470)**4)
def swell(lo,hi,w,h,off,fill,rim_,sw,seed):
    """a row of pointed waves; it stands higher at both sides (lo) than in the middle (hi)"""
    r=random.Random(seed); x=-40+off; P=[(x,base(x,lo,hi))]
    while x<1660: x+=w*r.uniform(.78,1.22); P.append((x,base(x,lo,hi)+r.uniform(-5,5)))
    d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for (a,b),(e,f) in zip(P,P[1:]): d+=f'Q{f1(a+(e-a)*.40)} {f1((b+f)/2+h)} {f1(e)} {f1(f)}'
    s.path(d+'V1010H-80Z',fill); s.path(d,stroke=rim_,sw=sw); return P
C1=swell(884,914,138,44,0,s.grad('#18aab8','#1496ad'),'#d6fff3',10,4)
r=random.Random(9)
for a,b in C1[1:-1]: s.path(f'M{f1(a-26)} {f1(b+30)}Q{f1(a-4)} {f1(b+14)} {f1(a+20)} {f1(b+34)}',stroke='#7fe6da',sw=6)
C2=swell(930,960,172,46,-60,s.grad('#2cc9c4','#1cb3bd'),'#f4fffb',11,8)
for a,b in C2[1:-1]:
    s.path(f'M{f1(a-34)} {f1(b+34)}Q{f1(a-6)} {f1(b+16)} {f1(a+26)} {f1(b+38)}',stroke='#8ff0e0',sw=7)
    for q in range(3): s.circle(a+r.uniform(-30,34),b-r.uniform(12,26),r.uniform(3,6.5),'#f4fffb')
s.save('/home/user/sky-book/art/florida-wu-1.svg')
