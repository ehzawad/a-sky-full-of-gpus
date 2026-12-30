import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import re
# A climbing hall, seen from the mat. The team wins one dollar for every hold that its best climber reaches: five holds, five dollars.
# Red got to hold five, mint to hold four, blue never left the mat. So the four lower coins belong half to red and half to mint, and the top coin to red alone.
# Shares: red 4 halves + 1 = 3 dollars, mint 4 halves = 2 dollars, blue 0. That is the paper's own test (quiz scores 5, 4 and 0, a prize of $5).
s=Scene('washington-lee-1','royal',title='Fair shares of a team prize on a climbing wall',
 desc='A tall climbing wall seen from the mat. Five big holds go up it, each with a one-dollar coin. A climber in red hangs from the fifth and highest hold. A climber in mint green hangs from the fourth and stretches for the fifth. A third, in blue, stands on the mat with a drink. The four lower coins are half red and half mint. The top coin is all red. In front, Chip drops the coins into three buckets marked $3, $2 and $0.')
c=s.c; INK=c.ink; cos,sin,pi,rad,hyp=math.cos,math.sin,math.pi,math.radians,math.hypot
RED,MINT,BLUE='#ff4a5c','#2fd6b5','#2f9dff'             # the three climbers
CREAM,CRSH,DEEP='#fff1dc','#d9b9d6','#10063a'

# ------------------------------------------------------------------ helpers
def smooth(P,closed=False,k=1/6):
    n=len(P); g=(lambda i:P[i%n]) if closed else (lambda i:P[max(0,min(n-1,i))]); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        a,b,e,h=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(e[0]-a[0])*k)} {f1(b[1]+(e[1]-a[1])*k)} {f1(e[0]-(h[0]-b[0])*k)} {f1(e[1]-(h[1]-b[1])*k)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if closed else '')
def tube(P,Wd,n=5):
    """outline of a limb: centre line P, widths Wd at its points, round ends"""
    C=[];w=[];m=len(P)
    for i in range(m-1):
        a,b,e,h=P[max(0,i-1)],P[i],P[i+1],P[min(m-1,i+2)]
        for j in range(n):
            t=j/n; q=lambda u:.5*(2*b[u]+(e[u]-a[u])*t+(2*a[u]-5*b[u]+4*e[u]-h[u])*t*t+(3*b[u]-a[u]-3*e[u]+h[u])*t**3); C.append((q(0),q(1))); w.append(Wd[i]+(Wd[i+1]-Wd[i])*t)
    C.append(P[-1]); w.append(Wd[-1]); A=[];B=[]
    for i,(x,y) in enumerate(C):
        p,q=C[max(0,i-1)],C[min(len(C)-1,i+1)]; dx,dy=q[0]-p[0],q[1]-p[1]; l=hyp(dx,dy) or 1; A.append((x-dy/l*w[i]/2,y+dx/l*w[i]/2)); B.append((x+dy/l*w[i]/2,y-dx/l*w[i]/2))
    r0,r1=f1(w[0]/2),f1(w[-1]/2); a,b=smooth(A),smooth(B[::-1])
    return f'{a}A{r1} {r1} 0 0 0 {f1(B[-1][0])} {f1(B[-1][1])}{b[b.index("C"):]}A{r0} {r0} 0 0 0 {f1(A[0][0])} {f1(A[0][1])}Z'
def limb(P,Wd,col,sh,dx=-2.4,dy=-2.2,f=.8):
    """a rounded limb in two tones: shade along its right and lower side"""
    s.path(tube(P,Wd),sh); s.path(tube([(x+dx,y+dy) for x,y in P],[w*f for w in Wd]),col)
def inside(shape,*draw):
    """paint (d, colour, opacity) clipped to a shape"""
    s.raw(f'<g clip-path="{s.clip(shape if shape[0]=="<" else f"<path d=\'{shape}\'/>")}">')
    for d,q,o in draw: s.path(d,q,opacity=None if o==1 else o)
    s.raw('</g>')
def fade(col,a0,a1,x1=0,y1=0,x2=0,y2=1):
    i=s._id('f'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{a0}"/><stop offset="1" stop-color="{col}" stop-opacity="{a1}"/></linearGradient>'); return f'url(#{i})'
def glow(col,o,mid=.5):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o*.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def cast(i0,dx,dy,op):
    """flat shadow of everything drawn since position i0, laid under it"""
    t=''.join(s.out[i0:]); t=re.sub(r'<g clip-path="[^"]*">.*?</g>','',t); t=re.sub(r' opacity="[^"]*"','',t); t=re.sub(r'(fill|stroke)="(#[0-9a-fA-F]{3,6}|url\([^)]*\))"',rf'\1="{DEEP}"',t)
    s.out.insert(i0,f'<g transform="translate({dx} {dy})" opacity="{op}">{t}</g>')

# ------------------------------------------------------------------ the wall leans away from us: X across, Z up; everything on it shrinks with height
KC,YB,SV,XC=.00035,772,1.2,760
kz=lambda Z:1/(1+KC*Z)
def W(X,Z): k=kz(Z); return XC+X*k, YB-SV*Z*k
LEVEL=[80,240,400,560,720]                               # the five holds, evenly spaced

# ================================================================== the hall behind: a tall window full of evening light
s.rect(-2,-2,1604,1004,s.grad('#ffc9a8','#ffb6cd','#e3a2ee'))
s.rect(1100,690,504,90,s.grad('#a56be8','#8a4fd8'))     # far floor
s.rect(1100,676,504,16,'#fff0e2'); s.rect(1100,690,504,5,'#7a3fc4')
WX,WW,WT,WS=1408,330,150,604                             # window: centre, width, spring line, sill
def arch(g): r=WW/2+g; return f'M{f1(WX-r)} {WS+g*.5}V{WT}A{f1(r)} {f1(r)} 0 0 1 {f1(WX+r)} {WT}V{WS+g*.5}Z'
s.path(arch(30),'#d98bd0'); s.path(arch(22),'#ffffff'); s.path(arch(6),'#e4c9f7'); s.path(arch(0),s.grad('#6a4df5','#a56bf5','#ff9ccc','#ffd9a6','#fff0c0'))
s.raw(f'<g clip-path="{s.clip(f"<path d=\'{arch(0)}\'/>")}">')
s.circle(1486,300,150,glow('#fff6cf',.95)); s.circle(1486,300,50,'#fff8d8')
s.cloud(1300,262,230,'#ffd3e6'); s.cloud(1540,430,250,'#ffe3e0'); s.cloud(1300,470,190,'#ffc2dc')
s.path('M1220 560C1270 520 1330 530 1380 556C1440 520 1510 516 1590 556V640H1220Z','#b277ea'); s.path('M1220 590C1300 556 1400 572 1470 590C1520 572 1560 574 1600 586V640H1220Z','#8a55dc')
s.raw('</g>')
for x in (WX-55,WX+55): s.rect(x-6,-10,12,WS+14,'#ffffff'); s.rect(x+3,-10,4,WS+14,'#d9bdf2')
for y in (WT,304,456): s.rect(WX-WW/2,y-6,WW,12,'#ffffff'); s.rect(WX-WW/2,y+3,WW,4,'#d9bdf2')
s.rect(WX-WW/2-44,WS+8,WW+88,24,'#ffffff',r=6); s.rect(WX-WW/2-44,WS+22,WW+88,10,'#dcbff0',r=4)
# contest flags
FL=[(1150,64),(1235,118),(1330,140),(1430,128),(1530,84),(1616,26)]; s.path(smooth(FL),stroke='#5a35cf',sw=6)
def on(P,t):
    q=t*(len(P)-1); i=min(int(q),len(P)-2); f=q-i; a,b=P[i],P[i+1]; return a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f
for i in range(7):
    (x0,y0),(x1,y1)=on(FL,.09+i*.128),on(FL,.09+i*.128+.092); q=(RED,'#ffc22e',MINT,BLUE)[i%4]; mx,my=(x0+x1)/2+(y0-y1)*.1,(y0+y1)/2+70
    s.poly([(x0,y0),(x1,y1),(mx,my)],q); s.poly([(x0+(x1-x0)*.56,y0+(y1-y0)*.56),(x1,y1),(mx,my)],darken(q,.2))

# ================================================================== the climbing wall: big folded panels
def pan(L,fill): s.poly([W(*p) for p in L],fill)
T=980; e0,e1=W(480,0),W(480,T)
s.poly([e0,e1,(e1[0]+42,-6),(e0[0]+60,YB)],'#24107a'); s.poly([(e0[0]+34,YB),(e1[0]+24,-6),(e1[0]+42,-6),(e0[0]+60,YB)],'#180a56'); s.line(e0[0]+20,YB,e1[0]+14,-6,'#4a2cc4',4)      # its thick right edge
pan([(-1200,T),(-360,T),(-452,430),(-1200,560)],s.grad('#5a86ff','#3a63f5')); pan([(-1200,560),(-452,430),(-402,0),(-1200,0)],s.grad('#3357ea','#2743cf'))
pan([(-360,T),(-452,430),(-402,0),(322,0),(392,470),(296,T)],s.grad('#5230d8','#4323bd','#33189c'))
pan([(296,T),(392,470),(480,560),(480,T)],s.grad('#e05ac8','#c844b4')); pan([(392,470),(322,0),(480,0),(480,560)],s.grad('#b437a4','#8f2a90'))
s.poly([W(-1000,T),W(-640,T),W(180,0),W(-420,0)],fade('#ffffff',.20,.03)); s.poly([W(-520,T),W(-400,T),W(360,0),W(260,0)],fade('#ffffff',.13,.02))      # light from the roof windows
d=''.join('M%s %sh0'%tuple(f1(v) for v in W(X,Z)) for X in range(-1085,470,62) for Z in range(31,960,62)); s.path(d,stroke='#160a52',sw=6,opacity=.34)      # bolt holes
for Z in (310,620): s.path('M%s %sL%s %s'%tuple(f1(v) for p in (W(-1200,Z),W(480,Z)) for v in p),stroke='#160a52',sw=3,opacity=.4)
for a,b in (((-360,T),(-452,430)),((-452,430),(-402,0)),((-1200,560),(-452,430)),((296,T),(392,470)),((392,470),(322,0)),((392,470),(480,560))):
    p,q=W(*a),W(*b); s.line(*p,*q,'#ffffff',4,opacity=.42)
s.line(*e0,*e1,'#ff9be6',5,opacity=.8)

# ------------------------------------------------------------------ small holds in many colours
def blob(X,Z,r,col,seed,rot=0,sx=1.0):
    q=random.Random(seed); x,y=W(X,Z); k=kz(Z)*r; pts=[(cos(2*pi*i/7)*q.uniform(.78,1.12)*sx,sin(2*pi*i/7)*q.uniform(.7,1.05)) for i in range(7)]; a=rad(rot)
    P=[(x+(u*cos(a)-v*sin(a))*k,y+(u*sin(a)+v*cos(a))*k) for u,v in pts]; dk=darken(col,.3)
    s.path(smooth([(u+k*.16,v+k*.34) for u,v in P],True),DEEP,opacity=.38); s.path(smooth(P,True),dk); s.path(smooth([(x+(u-x)*.84-k*.09,y+(v-y)*.8-k*.13) for u,v in P],True),col)
    s.path(f'M{f1(x-k*.52)} {f1(y-k*.2)}q{f1(k*.16)} {f1(-k*.32)} {f1(k*.5)} {f1(-k*.36)}',stroke=lighten(col,.6),sw=f1(k*.13)); s.circle(x+k*.05,y+k*.02,k*.15,darken(col,.55))
SMALL=[(-470,742,26,'#ffc22e',1),(-745,452,36,'#ff7ab8',2),(-880,560,28,'#2fd6b5',3),(-520,452,30,'#ff9d4a',5),(-836,330,26,'#ffc22e',6),(-812,196,28,'#b8f06a',7),(-330,860,28,'#ff7ab8',8),(-352,400,24,'#8f6bff',9),(-316,196,26,'#8f6bff',10),(-300,60,26,'#8f6bff',11),
 (250,860,30,'#ffc22e',12),(430,720,30,'#ffc22e',13),(350,610,28,'#8f6bff',14),(440,330,32,'#ffb3d1',15),(300,300,24,'#8f6bff',16),(410,110,34,'#ffc22e',17),(232,106,27,'#ff9d4a',18),(140,480,18,'#6a4be8',20),(-120,640,18,'#6a4be8',21),(180,640,17,'#6a4be8',22)]
for X,Z,r,q,sd in SMALL: blob(X,Z,r,q,sd,rot=sd*37 if sd!=18 else 0,sx=1.25)

# ------------------------------------------------------------------ the five big holds
def hold(Z,seed):
    """a chunky ledge with flat faces, each one a little different"""
    x,y=W(0,Z); k=kz(Z); q=random.Random(seed); j=lambda v,a=7:v+q.uniform(-a,a)
    tl,tr=(j(-172),j(-36,4)),(j(170),j(-38,4)); l,r=(j(-212,4),j(-6,4)),(j(212,4),j(-8,4)); m1,m2=(j(-96,16),j(-12,2)),(j(104,16),j(-13,2)); bl,b1,b2,br=(j(-184),j(28,4)),(j(-88,14),j(36,3)),(j(96,14),j(35,3)),(j(184),j(26,4)); ul,ur=(j(-136,10),j(52,3)),(j(132,10),j(51,3))
    with s.at(x,y,k):
        s.raw('<g transform="translate(12 24)">'); s.poly([tl,tr,r,br,ur,ul,bl,l],DEEP,opacity=.42); s.raw('</g>')
        s.poly([l,r,br,ur,ul,bl],'#c792d2'); s.poly([bl,b1,b2,ul],'#b57fc8'); s.poly([tl,tr,r,m2,m1,l],'#ffffff')
        s.poly([l,m1,b1,bl],'#ffdfc4'); s.poly([m1,m2,b2,b1],CREAM); s.poly([m2,r,br,b2],'#f3cbd3')
        for bx,by in ((-188,9),(186,7)): s.circle(bx+2,by+1,8,'#a678c2'); s.circle(bx+1,by,4,'#5a3a86')
def hand_print(X,Z,col,flip=False,rot=0):
    """a chalky handprint: this climber has been here"""
    x,y=W(X,Z); k=kz(Z)*.98
    with s.at(x,y-8*k,k,rot,flip):
        s.path('M-12 13C-15 4 -13 -2 -8 -4C0 -7 9 -5 12 1C15 8 11 16 2 18C-5 19 -10 18 -12 13Z',col)
        for a,b,w in ((-11,-17,7),(-3,-22,7.5),(6,-20,7.5),(14,-13,6.5)): s.line(a*.6,-4,a,b,col,w)
        s.line(-10,8,-21,1,col,7.5)
for i,Z in enumerate(LEVEL):
    hold(Z,i+3)
    if i<4: hand_print(-88,Z,RED,rot=-6)
    if i<3: hand_print(83,Z,MINT,flip=True,rot=6)

# ------------------------------------------------------------------ dollar coins
def coin(x,y,r,left,right,rot=0):
    with s.at(x,y,1,rot):
        s.circle(r*.05,r*.14,r,DEEP,opacity=.4); s.circle(0,r*.08,r,'#b8680a'); s.circle(0,0,r,'#ffc22e'); s.path(f'M{f1(-r*.86)} {f1(-r*.28)}A{f1(r*.9)} {f1(r*.9)} 0 0 1 {f1(-r*.12)} {f1(-r*.9)}',stroke='#fff0b0',sw=f1(r*.09))
        q=r*.78; s.circle(0,0,q+r*.035,'#c97a12')
        if left==right: s.circle(0,0,q,left); s.path(f'M{f1(q*.62)} {f1(-q*.785)}A{f1(q)} {f1(q)} 0 0 1 {f1(-q*.5)} {f1(q*.866)}A{f1(q*1.15)} {f1(q*1.15)} 0 0 0 {f1(q*.62)} {f1(-q*.785)}Z',darken(right,.13))
        else: s.path(f'M0 {f1(-q)}A{f1(q)} {f1(q)} 0 0 0 0 {f1(q)}Z',left); s.path(f'M0 {f1(-q)}A{f1(q)} {f1(q)} 0 0 1 0 {f1(q)}Z',right); s.line(0,-q,0,q,CREAM,r*.07)
        s.label(0,r*.02,'$1',size=r*.86,color=INK,weight=900)
for i,Z in enumerate(LEVEL): x,y=W(0,Z); k=kz(Z); coin(x,y-20*k,57*k,RED,RED if i==4 else MINT)

# ================================================================== the mat
VX,VY=760,470
s.rect(-2,YB,1604,1004-YB,'#ff9cc4'); t=(YB-VY)/(1004-VY)
for i in range(-9,10):
    a,b=VX+i*230,VX+(i+1)*230
    if i%2: s.poly([(VX+(a-VX)*t,YB),(VX+(b-VX)*t,YB),(b,1004),(a,1004)],'#ffb7d3')
for i in range(-9,10): a=VX+i*230; s.line(VX+(a-VX)*t,YB,a,1004,'#e86fa6',5)
s.rect(-2,YB-4,1604,18,'#7a2f8f',opacity=.35); s.rect(-2,YB-5,1604,7,'#ffd6e6')

# ================================================================== the climbers: one team, one kit, three colours
def eyes(gx,gy,ex=17,ey=-4,rx=10.5,ry=12.5,r=6.6):
    for a in (-ex,ex): s.ellipse(a,ey,rx,ry,'#ffffff'); s.circle(a+gx,ey+gy,r,NIGHT); s.circle(a+gx-2.2,ey+gy-2.6,2.3,'#ffffff')
FACE='M-43 -12C-46 -58 46 -58 43 -12C44 6 42 22 32 33C22 44 12 47 0 47S-22 44 -32 33C-42 22 -44 6 -43 -12Z'
SHADE='M50 -44C40 6 18 34 -24 42L-10 60H60V-44Z'
def curls(x,y,r,col,hi,seed=0):
    """a soft puff of curly hair"""
    for i in range(9): a=2*pi*i/9+seed; s.circle(x+cos(a)*r*.66,y+sin(a)*r*.66,r*.40,col)
    s.circle(x,y,r*.74,col); s.path(f'M{f1(x-r*.62)} {f1(y-r*.1)}a{f1(r*.62)} {f1(r*.62)} 0 0 1 {f1(r*.42)} {f1(-r*.5)}',stroke=hi,sw=f1(r*.16)); s.path(f'M{f1(x-r*.1)} {f1(y-r*.26)}a{f1(r*.3)} {f1(r*.3)} 0 0 1 {f1(r*.36)} {f1(-r*.02)}',stroke=hi,sw=f1(r*.12))
def shoe(x,y,rot,col,flip=False,k=1):
    """soft climbing shoe, toe to the right"""
    with s.at(x,y,k,rot,flip): s.path('M-20 -15C-10 -19 0 -16 8 -10C20 -3 34 0 36 9C37 16 32 18 24 18H-16C-26 18 -27 -8 -20 -15Z',col); s.path('M-25 8C-10 13 18 12 36 10C37 16 32 18 24 18H-16C-23 18 -25 14 -25 8Z',darken(col,.4)); s.path('M-10 -15L-2 5M-1 -13L10 2',stroke='#ffffff',sw=4.5)
def fist_over(x,y,k,sk,sd,rot=0,n=4):
    """a hand hooked over the lip of a hold"""
    with s.at(x,y,k,rot):
        s.path('M-19 4C-22 26 -14 34 0 34S21 26 19 4Z',sd); s.path('M-18 2C-20 22 -13 30 -1 30S17 22 16 2Z',sk)
        for i in range(n): xx=-15+i*10; s.line(xx+1,-9,xx+1,8,sd,11.5); s.line(xx,-10,xx,6,sk,9)
def open_hand(x,y,rot,sk,sd,thumb=1):
    with s.at(x,y,1,rot):
        for a,b,w in ((-17,-30,10),(-5,-38,10.5),(8,-35,10.5),(19,-24,9.5)): s.line(a*.65,-6,a,b,sk,w)
        s.line(12*thumb,6,28*thumb,-4,sd,10.5); s.path('M-16 -8C-6 -13 8 -13 16 -7C20 6 14 20 0 21S-20 8 -16 -8Z',sk); s.path('M-7 -8V-2M3 -9V-3',stroke=sd,sw=3)
def shirt(d,col,sash='M-62 88L62 26V50L-62 112Z',sh='M64 -20C44 40 44 100 14 150H80V-20Z'):
    s.path(d,col); inside(d,(sh,darken(col,.24),1),(sash,'#ffffff',.96),('M34 40L62 26V50L28 67Z','#d5cdea',1))

AS,AD='#a0623e','#774429'; AH,AHL='#2b1136','#6a4399'
def headA(x,y,k,rot=0,gaze=(-3,4)):
    with s.at(x,y,k,rot):
        curls(-41,-51,30,AH,AHL,.2); curls(41,-51,30,AH,AHL,.5)
        s.circle(-43,2,10,AS); s.circle(43,2,10,AD); s.path(FACE,AS); inside(FACE,(SHADE,AD,.75))
        s.path('M-45 -6C-52 -62 52 -62 45 -6C40 -26 26 -35 0 -35S-40 -26 -45 -6Z',AH); s.path('M-45 -13C-34 -37 34 -37 45 -13L45 -25C34 -50 -34 -50 -45 -25Z',RED); s.path('M12 -43C28 -41 40 -35 45 -25V-13C40 -24 28 -30 14 -31Z',darken(RED,.22))
        eyes(*gaze); s.path('M-28 -24q10 -7 19 -2M28 -24q-10 -7 -19 -2',stroke=AH,sw=5)
        s.path('M-4 8q5 5 10 0',stroke=AD,sw=4.5); s.ellipse(-29,15,8,5.5,'#ff7f7f',opacity=.6); s.ellipse(29,15,8,5.5,'#ff7f7f',opacity=.5)
        s.path('M-19 17C-8 21 8 21 19 17C19 33 10 39 0 39S-19 33 -19 17Z','#6d1230'); s.path('M-17 18.5C-7 21.5 7 21.5 17 18.5L15 25C6 27 -6 27 -15 25Z','#ffffff'); s.path('M-9 35Q0 27 9 35Q5 39 0 39T-9 35Z','#ff8fa0')
def climberA(x,y):
    i0=len(s.out)
    with s.at(x,y):
        limb([(-36,10),(-74,8),(-104,-20),(-118,-84)],[36,34,30,25],AS,AD); open_hand(-120,-100,-10,AS,AD)      # thrown up in triumph
        limb([(-26,140),(-76,196),(-134,236)],[50,42,29],AS,AD); limb([(16,140),(66,150),(84,176),(47,221)],[50,45,41,29],AS,AD)      # one foot on hold two, one kicked out
        shoe(-140,248,-48,RED,True,.98); shoe(54,236,-4,RED)
        limb([(-24,138),(-60,180)],[62,58],CREAM,CRSH); limb([(14,138),(64,158)],[62,58],CREAM,CRSH); s.path('M-52 116H42L46 150C20 166 -30 168 -58 152Z',CREAM)
        limb([(34,2),(57,-84),(50,-166)],[38,32,26],AS,AD)
        shirt('M-30 -8C-46 -4 -54 14 -50 42C-47 76 -52 104 -55 130C-20 142 20 142 47 130C46 96 52 60 52 30C52 4 48 -14 32 -16C20 -2 -14 2 -30 -8Z',RED,'M-60 88L56 26V50L-60 112Z','M60 -20C40 50 40 100 10 146H70V-20Z')
        s.path('M-22 -14C-20 14 22 12 26 -18Z',AD); s.path('M-15 -30H17V-6C12 4 -8 6 -15 -4Z',AD)
    headA(x-15,y-60,1,-9); cast(i0,18,30,.34); fist_over(x+49,y-184,1,AS,AD,4)

BS,BD='#eeb184','#bd7a57'; BH,BHL='#20143f','#5a47a0'
def headB(x,y,k,rot):
    """side view, looking left; rot tips the face up"""
    with s.at(x,y,k,rot):
        with s.at(40,2,1,-36-rot*.4): s.path('M0 0C22 -12 40 -4 62 -18C58 4 34 14 4 12Z',MINT); s.path('M0 6C20 8 34 22 52 26C40 36 14 28 -2 14Z',darken(MINT,.2))
        F='M-36 -30C-42 -20 -42 -10 -43 -4C-50 4 -56 9 -51 14C-47 17 -45 18 -44 22C-43 38 -28 47 -8 46C10 44 24 30 30 10L20 -34Z'
        s.path(F,BS); inside(F,('M30 -10C16 24 -4 38 -40 40L-30 60H50V-10Z',BD,.75))
        s.path('M-39 -27C-34 -54 -6 -62 16 -54C44 -44 52 -12 42 14C36 30 24 38 12 40C16 28 12 16 8 8C2 -4 -8 -10 -12 -24C-20 -30 -30 -30 -39 -27Z',BH); s.path('M-12 -49C6 -54 26 -44 33 -26',stroke=BHL,sw=6)
        s.path('M-41 -22C-20 -30 20 -26 44 0',stroke=MINT,sw=11,cap='butt')
        s.circle(7,10,10,BS); s.path('M3 8a6 6 0 0 1 8 -4',stroke=BD,sw=4)
        s.ellipse(-25,-3,8.5,11,'#ffffff'); s.circle(-28.5,-5,5.8,NIGHT); s.circle(-30.5,-7,2,'#ffffff'); s.path('M-38 -14q9 -8 20 -5',stroke=BH,sw=5)
        s.path('M-43 25C-36 20 -26 20 -18 25C-20 33 -30 37 -40 34C-42 32 -43 29 -43 25Z','#6d1230'); s.path('M-41 25C-35 22 -27 22 -21 25L-22 29C-28 32 -36 32 -41 30Z','#ffffff'); s.ellipse(-10,17,8,5.5,'#ff7f7f',opacity=.6)
def climberB(x,y):
    i0=len(s.out)
    with s.at(x,y):
        limb([(-20,140),(-34,226),(-10,300)],[52,43,29],BS,BD); limb([(24,140),(80,162),(98,196),(68,252)],[52,46,42,29],BS,BD)
        shoe(-10,318,-3,MINT); shoe(68,270,8,MINT)
        limb([(22,138),(68,166)],[64,60],CREAM,CRSH); limb([(-20,138),(-32,190)],[64,60],CREAM,CRSH); s.path('M-52 118H48L54 152C30 168 -20 170 -54 156Z',CREAM)
        limb([(-38,-2),(-50,-80),(-40,-150)],[38,31,25],BS,BD)      # stretching, but still short of hold five
        inside(tube([(-38,-2),(-50,-80),(-40,-150)],[38,31,25]),('M-70 -96C-56 -84 -30 -92 0 -100V20H-70Z',BD,1))
        limb([(38,4),(78,-14),(98,-56),(70,-96),(22,-118)],[38,36,33,30,26],BS,BD)
        shirt('M-34 -14C-50 -10 -58 8 -54 38C-50 74 -52 104 -54 132C-20 144 20 144 52 132C52 98 56 62 56 32C56 6 52 -8 38 -14C18 -22 -14 -22 -34 -14Z',MINT)
        s.path('M-52 122C-20 136 20 136 50 122',stroke='#4a22b8',sw=9)      # chalk bag on the belt
        with s.at(14,130,1,6): s.path('M-20 0H20C25 26 22 48 0 48S-25 26 -20 0Z','#ffb52e'); s.path('M8 0H20C25 26 22 48 0 48C12 36 12 14 8 0Z','#dd8a14'); s.ellipse(0,0,22,9,'#ffffff'); s.ellipse(1,2,15,5,'#e6d8f5'); s.path('M-20 22H22',stroke='#ff7ab8',sw=6)
        s.path('M-16 -34H20V-10C12 2 -8 2 -16 -10Z',BD)
        headB(10,-56,1,32)
    cast(i0,18,30,.34); fist_over(x+16,y-134,1,BS,BD,-4)
    with s.at(x,y): open_hand(-38,-166,6,BS,BD,-1)
def puff(x,y,k,op=.9):
    for a,b,r in ((0,0,14),(16,-7,11),(-14,-6,10),(4,-14,11),(28,2,7),(-25,2,6)): s.circle(x+a*k,y+b*k,r*k,'#ffffff',opacity=op)
climberA(566,266); climberB(918,346)
puff(968,190,.8); puff(1000,170,.36); puff(578,58,.62); puff(556,40,.3)
s.path('M860 140q-5 -10 -2 -20M880 130v-14M902 134q5 -9 3 -18',stroke='#8ff5df',sw=5)      # so close

# ---- the third, still on the mat with a cold drink
CS,CD='#ffd2ae','#e0987a'; CH,CHD,CHL='#e2571f','#a83414','#ff9455'
def headC(x,y,k,rot=0,gaze=(-4,-5),straw=False):
    with s.at(x,y,k,rot):
        s.path('M-46 -6C-58 -66 54 -72 50 -8C52 14 60 28 54 44C42 52 22 50 14 40H-18C-26 50 -46 52 -56 42C-60 26 -48 12 -46 -6Z',CHD); s.circle(-42,2,9,CS); s.circle(42,2,9,CD); s.path(FACE,CS); inside(FACE,(SHADE,CD,.6))
        s.path('M-46 -2C-58 -68 56 -74 48 -2C42 -14 36 -22 30 -34C8 -22 -22 -20 -36 -24C-42 -18 -44 -10 -46 -2Z',CH); s.path('M-27 -44C-17 -50 0 -52 12 -49',stroke=CHL,sw=5); s.path('M-45 -28C-32 -48 34 -50 47 -26L48 -14C34 -36 -32 -34 -46 -16Z',BLUE); s.path('M14 -42C30 -39 42 -33 47 -26L48 -14C40 -24 30 -29 16 -31Z',darken(BLUE,.22))
        eyes(*gaze); s.path('M-28 -22q9 -8 19 -4M28 -22q-9 -8 -19 -4',stroke=CHD,sw=5); s.path('M-4 8q5 5 10 0',stroke=CD,sw=4.5)
        for a,b in ((-30,8),(-23,13),(-32,17),(30,8),(23,13),(32,17)): s.circle(a,b,2.3,'#d9774a')
        if straw: s.path('M-16 27q8 -6 16 0t14 -4',stroke='#8a2a3a',sw=5); s.circle(-15,27,5,'#8a2a3a')
        else: s.path('M-13 25Q0 36 13 25',stroke='#8a2a3a',sw=5)
def climberC(x,y,k):
    with s.at(x,y,k):
        s.ellipse(14,344,112,17,'#7a2f8f',opacity=.35)
        limb([(24,140),(50,226),(64,306)],[50,41,29],CS,CD); limb([(-24,140),(-26,232),(-24,310)],[50,41,29],CS,CD)
        shoe(74,322,6,BLUE,k=1.05); shoe(-30,326,0,BLUE,True,1.05)
        limb([(26,136),(42,188)],[62,60],CREAM,CRSH); limb([(-26,136),(-27,190)],[62,60],CREAM,CRSH); s.path('M-57 114H57L60 150C34 170 -34 170 -60 150Z',CREAM)
        limb([(40,8),(82,34),(94,72),(56,110)],[38,35,31,25],CS,CD)
        shirt('M-32 -10C-48 -6 -56 14 -52 42C-48 76 -54 104 -56 132C-20 144 22 144 56 132C54 100 54 66 54 36C54 8 50 -6 34 -12C20 2 -16 2 -32 -10Z',BLUE)
        s.circle(53,112,14,CD); s.circle(51,110,11.5,CS)
        s.path('M-22 -12C-18 14 20 14 26 -14Z',CD); s.path('M-15 -30H17V-6C12 6 -8 6 -15 -6Z',CD)
        headC(4,-62,1,-10,straw=True)
        # a big cold drink with a straw
        s.path('M-17 -34L-62 -52L-72 -14',stroke='#c93a7c',sw=9); s.path('M-17 -35L-62 -53L-72 -16',stroke='#ff6fae',sw=6)
        limb([(-38,8),(-80,50),(-104,64),(-108,40),(-98,22)],[38,34,32,29,25],CS,CD)
        s.path('M-106 -18H-42L-50 58C-62 66 -86 66 -98 58Z','#ffffff'); s.path('M-62 -18H-42L-50 58C-56 62 -64 64 -72 64Z','#d8c8f0'); s.path('M-103 8H-45L-48 38H-100Z','#ffc22e'); s.path('M-64 8H-45L-48 38H-67Z','#e09a1a'); s.path('M-110 -24a36 9 0 0 1 72 0v8a36 9 0 0 1 -72 0Z','#efe6ff'); s.ellipse(-74,-24,30,6,'#ffffff')
        for j in range(3): s.line(-100,8+j*13,-74,9+j*13,CD,13); s.line(-101,7+j*13,-76,8+j*13,CS,10.5)
        s.circle(-105,20,15,CS)
climberC(1424,502,1.1)

# a sports bag in the near corner
with s.at(26,20):
    s.ellipse(1520,980,150,18,'#7a2f8f',opacity=.35)
    s.path('M1420 912C1424 884 1444 872 1470 872H1610V984H1450C1428 984 1418 966 1420 912Z','#6a3df2'); s.path('M1420 940C1470 960 1540 960 1610 948V984H1450C1430 984 1420 968 1420 940Z','#4a22b8'); s.path('M1452 880C1500 868 1560 868 1610 872',stroke='#a98bff',sw=6)
    s.rect(1496,870,24,114,'#ffc22e'); s.rect(1512,870,8,114,'#d98a0c'); s.path('M1508 876C1512 826 1580 822 1612 850',stroke='#ffc22e',sw=13); s.path('M1420 906C1432 902 1444 902 1456 906V956C1444 962 1432 962 1424 958Z','#8f6bff'); s.rect(1540,904,80,42,'#ff7ab8',r=8); s.rect(1548,911,70,6,'#ffd0e6',r=3)

# ================================================================== the prize board
s.line(86,-6,86,46,'#ffe08a',7); s.line(294,-6,294,46,'#ffe08a',7)
s.rect(52,48,300,192,DEEP,r=26,opacity=.35); s.rect(40,32,300,192,'#d98a0c',r=26); s.rect(40,32,300,182,'#ffc22e',r=26); s.rect(56,48,268,150,'#fff6e2',r=14); s.path('M54 92V66a22 22 0 0 1 22 -22H150',stroke='#ffe9a8',sw=6)
s.label(190,80,'Team prize',size=45,color=INK,weight=800); s.label(190,151,'$5',size=84,color='#5a22c4',weight=900)

# ================================================================== three buckets
def bucket(x,yt,k,col,coins,text,face,rot=0):
    """coins: (dx, dy, tilt) behind the front rim"""
    with s.at(x,yt,k):
        a,b,yb=113,91,162; ry=25; dk,lt=darken(col,.3),lighten(col,.35)
        s.poly([(-b,yb-8),(b,yb-8),(b+74,yb+16),(-b+40,yb+22)],'#7a2f8f',opacity=.3)
        s.ellipse(0,0,a,ry,dk); s.ellipse(0,5,a-13,ry-7,darken(col,.62))
        for dx,dy,r in coins: coin(dx,dy,52,col,col,r)
        B=f'M{-a} 0C{-a} 33 {a} 33 {a} 0L{b} {yb-14}C{b*.9:.1f} {yb+10} {-b*.9:.1f} {yb+10} {-b} {yb-14}Z'
        s.path(B,col); inside(B,(f'M{a*.45:.1f} 0C{a*.5:.1f} 80 {b*.5:.1f} {yb-40} {b*.2:.1f} {yb+20}H{a+20}V0Z',dk,.75))
        s.path(f'M{-a+7} 8C{-a+20} 31 {a-20} 31 {a-7} 8',stroke=lt,sw=13); s.path(f'M{-a+16} 50L{-b+6} {yb-36}',stroke=lt,sw=9)
        with s.at(2,99,1,rot):
            s.rect(-86,-42,180,92,DEEP,r=22,opacity=.25); s.rect(-90,-46,180,92,'#fff8ea',r=22)
            s.circle(-47,2,36,lighten(col,.4)); s.circle(-47,2,36,'none',stroke=col,sw=5); s.raw(f'<g clip-path="{s.clip("<path d=\'M-90 -60H0V2H-13A34 34 0 0 1 -81 2H-90Z\'/>")}">'); face(-47,9,.58); s.raw('</g>')
            s.label(39,1,text,size=66,color=INK,weight=900)
def faceB(x,y,k):
    with s.at(x,y,k):
        s.circle(-43,2,10,BS); s.circle(43,2,10,BD); s.path(FACE,BS); inside(FACE,(SHADE,BD,.6)); s.path('M-46 -4C-54 -66 54 -66 46 -4C40 -20 34 -26 28 -36C10 -28 -14 -30 -30 -34C-38 -24 -42 -16 -46 -4Z',BH); s.path('M-45 -14C-34 -36 34 -36 45 -14L46 -26C34 -48 -34 -48 -46 -26Z',MINT)
        eyes(0,1); s.path('M-28 -22q10 -6 19 -2M28 -22q-10 -6 -19 -2',stroke=BH,sw=5); s.path('M-4 8q5 5 10 0',stroke=BD,sw=4.5); s.path('M-15 22Q0 38 15 22',stroke='#7a2238',sw=5.5)
bucket(1184,800,.96,BLUE,(),'$0',lambda x,y,k:headC(x,y,k,0,(0,1)),2)
bucket(862,806,1.0,MINT,((-50,-18,-10),(52,-14,12)),'$2',faceB,-2)
# a moth flies out of the empty bucket
s.path('M1172 802C1140 770 1210 752 1196 716C1188 694 1212 680 1232 684',stroke='#ffffff',sw=5,dash='1 13')
with s.at(1262,676,1,14):
    s.path('M-2 -2C-8 -34 -40 -38 -42 -18C-43 -4 -22 4 -2 4Z','#e9d8ff'); s.path('M2 -2C10 -34 42 -36 42 -16C42 -2 22 6 2 4Z','#cdb2f5'); s.path('M-2 4C-18 6 -30 18 -20 24C-10 28 -4 16 0 6Z','#cdb2f5'); s.path('M2 4C18 6 28 18 18 24C8 28 4 16 0 6Z','#b394e8')
    s.circle(-25,-17,5,'#a57fe0'); s.circle(26,-16,5,'#8f66d2'); s.line(0,-8,0,16,'#5a3a86',8); s.path('M-1 -12q-4 -12 -12 -14M1 -12q4 -12 12 -14',stroke='#5a3a86',sw=3.5); s.circle(-2.5,-8,1.8,'#ffffff'); s.circle(2.5,-8,1.8,'#ffffff')

# ================================================================== Chip shares it out
CX,CY,CZ=196,768,282; GOLD='#ffc22e'; kk=CZ/200; TL=4
def on_chip(u,v): a=rad(TL); return CX+kk*(u*cos(a)-v*sin(a)),CY+kk*(u*sin(a)+v*cos(a))
s.ellipse(CX+14,CY+198,196,22,'#7a2f8f',opacity=.35)
s.chip(CX,CY,CZ,pose='sit',mood='joy',color=GOLD,shoes='#5a2bd6',shadow=False,arms=False,look=(6,1),rotate=TL)
with s.at(CX,CY,kk,TL):                                  # a banker's visor: a dark band and a see-through brim
    s.path('M-104 -76C-70 -94 70 -94 104 -76C112 -62 98 -54 78 -49C30 -36 -30 -36 -78 -49C-98 -54 -112 -62 -104 -76Z','#5fe8ff',opacity=.55); s.path('M-104 -74C-112 -62 -98 -54 -78 -49C-30 -36 30 -36 78 -49C98 -54 112 -62 104 -74',stroke='#c9f7ff',sw=5); s.path('M-86 -68C-60 -76 -30 -79 -6 -79',stroke='#ffffff',sw=6,opacity=.85)
    s.path('M-103 -71V-84C-60 -105 60 -105 103 -84V-71C60 -92 -60 -92 -103 -71Z','#4a22b8'); s.path('M-94 -86C-60 -97 0 -99 40 -96',stroke='#8a63f2',sw=4)
def glove(x,y,k,rot,flip=False):
    """white glove seen from the back; the fingers point down"""
    with s.at(x,y,k,rot,flip): s.path('M-24 -14C-26 -30 24 -32 26 -12C30 10 22 24 2 25S-24 12 -24 -14Z','#d3cbee'); s.path('M-24 -15C-25 -29 20 -31 22 -13C25 7 18 20 0 21S-24 10 -24 -15Z','#ffffff')
def fingers(x,y,k,rot,flip=False,n=3):
    with s.at(x,y,k,rot,flip):
        for i in range(n): xx=-15+i*15; s.line(xx+1.5,3,xx+2,24,'#c9bfe8',16); s.line(xx,2,xx,21,'#ffffff',14)
# right hand: the third red coin on its way into the bucket
hx,hy=506,664; sx,sy=on_chip(96,18)
s.arm(sx,sy,440,800,hx-4,hy+4,CZ,color=GOLD); glove(hx,hy,1.1,-46)
i0=len(s.out); bucket(540,812,1.05,RED,((-52,-16,-12),(54,-18,10)),'$3',lambda x,y,k:headA(x,y,k,0,(0,1)),-2)
coin(546,702,54,RED,RED,-10); fingers(hx+6,hy+4,1.0,-46)
# left hand: the prize bag, now empty
lx,ly=74,866; sx,sy=on_chip(-96,18); s.arm(sx,sy,6,836,lx,ly,CZ,color=GOLD)
with s.at(lx,ly+4,1.04,-7):
    s.path('M-12 6C-44 24 -60 62 -46 88C-30 104 32 104 48 88C62 62 46 24 14 6Z','#d0309a'); s.path('M10 6H14C46 24 62 62 48 88C38 99 14 101 -6 100C36 88 34 36 10 6Z','#9c1f78'); s.path('M-34 44C-24 58 -30 72 -22 86M4 34C10 52 4 70 12 88',stroke='#861865',sw=5)
    s.path('M-30 -30C-20 -22 -14 -10 -12 6H14C16 -10 24 -20 34 -28C22 -34 14 -24 8 -32C2 -38 -6 -30 -10 -34C-18 -38 -24 -28 -30 -30Z','#f062bd'); s.rect(-15,-2,32,11,'#ffc22e',r=5)
glove(lx+2,ly,1.0,14,True); fingers(lx+2,ly-2,.95,14,True)
s.speech(214,470,'Fair shares!',tail=(6,112),size=46,maxw=400,fill='#ffffff',color=INK)
s.save('/home/user/sky-book/art/washington-lee-1.svg')
