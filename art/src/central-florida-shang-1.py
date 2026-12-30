import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
from math import cos,sin,pi,radians as rad
KEY='central-florida-shang-1'
s=Scene(KEY,'firefly',title='Ship only the pieces of a photo that matter',desc='In a harbor at sunset, a giant wall of 576 square boxes shows one photo of a red parrot in a blue sky. Chip stands in a small pink boat and fishes out only the gold-edged boxes. A lighthouse robot sees the few boxes in the boat and says: A parrot!')
c=s.c
INK='#072a2f'; DEEP='#0b3a45'; CREAM='#fff6dc'
OR,ORd,ORl='#ff8a3d','#d4602a','#ffb27a'
PK,PKd,PKl='#ff5c8a','#c93469','#ff9ab6'
LB,LBd,LBl='#7fd8ff','#3f9fd0','#c9f0ff'
GO,GOd,GOl,GOdd='#ffc21f','#e0930f','#fff0a3','#a5640a'
PU,PUd='#7d55e8','#5a35b8'

def inside(shape,*draw):
    """draw (path, colour, opacity) clipped to a shape, so that shading never leaves it"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d in draw: s.path(d[0],d[1],opacity=d[2] if len(d)>2 else None)
    s.raw('</g>')
def ln(d,col,sw,**k): return s.path(d,stroke=col,sw=sw,**k)
def lerp(p,q,t): return (p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
def curve(P,t):
    while len(P)>1: P=[lerp(a,b,t) for a,b in zip(P,P[1:])]
    return P[0]

# ================================================================== the photo: a parrot in a wide blue sky (720 x 720, 24 x 24 squares of 30)
RED,REDd,REDl='#ee2b45','#b3123f','#ff6a63'
YEL,YELd,YELl='#ffc82e','#f0901c','#ffe88a'
BLU,BLUd,BLUl='#2a50dc','#1a2f9c','#6d95ff'
def feather(x,y,L,ang,w,col,dk=None,lt=None):
    """one feather: base at x,y, pointing along ang (degrees, 0 = right, clockwise); its lower side is dark"""
    a=rad(ang); ca,sa=cos(a),sin(a); q=1 if -sa*.4+ca>0 else -1
    P=lambda u,v:f'{f1(x+u*ca-v*sa)} {f1(y+u*sa+v*ca)}'
    up=f'C{P(L*.35,-w*.62*q)} {P(L*.88,-w*.68*q)} {P(L,0)}'; lo=f'C{P(L*.88,w*.68*q)} {P(L*.35,w*.62*q)} {P(0,w*.3*q)}'
    s.path(f'M{P(0,-w*.3*q)}{up}{lo}Z',col); s.path(f'M{P(0,w*.05*q)}L{P(L,0)}{lo}Z',dk)
    if lt: ln(f'M{P(L*.42,-w*.17*q)}Q{P(L*.7,-w*.26*q)} {P(L*.86,-w*.12*q)}',lt,2.6)
def fan(bone,n,a0,a1,l0,lm,l1,w0,w1,col,dk,lt=None):
    """a row of feathers along a bone; angles and lengths change smoothly"""
    for k in range(n):
        t=k/(n-1); x,y=curve(bone,t); feather(x,y,l0*(1-t)**2+2*lm*t*(1-t)+l1*t*t,a0+(a1-a0)*t,w0+(w1-w0)*t,col,dk,lt)
def parrot():
    B=[(428,338),(520,250),(556,112)]                                             # far wing, behind the body
    fan(B,9,-150,-96,150,190,112,40,34,BLUd,'#142478'); fan(B,8,-146,-90,96,120,80,40,34,YELd,'#cf6f14'); fan(B,8,-140,-84,52,66,46,40,34,REDd,'#860c36')
    ln('M428 338Q526 250 558 106',REDd,20)
    for a,L,w,c1,c2 in ((153,250,36,BLU,BLUd),(129,232,36,BLU,BLUd),(147,316,38,RED,REDd),(135,300,36,RED,REDd),(141,356,38,'#ff3f55',REDd)): feather(292,440,L,a,w,c1,c2)      # tail
    body='M530 330C520 420 440 476 350 482C300 486 262 474 250 452C286 420 330 350 400 292C440 256 520 262 530 330Z'
    s.path(body,RED); inside(body,('M560 340C520 400 430 440 240 446V520H560Z',REDd))
    for d in ('M322 478q-4 20 -22 28M322 478q2 20 -6 34','M352 480q-2 18 -18 28M352 480q4 18 -2 32'): ln(d,'#4a3f5e',9)
    B=[(420,352),(420,210),(336,66)]                                              # near wing
    fan(B,11,-178,-118,205,238,128,46,38,BLU,BLUd,BLUl); fan(B,10,-176,-112,138,152,90,48,40,YEL,YELd,YELl); fan(B,10,-172,-106,78,86,54,48,40,RED,REDd)
    ln('M418 360Q420 205 332 58',RED,26); ln('M409 330Q408 205 330 72',REDl,7)
    s.path('M428 300C432 246 478 226 520 240C560 254 570 300 552 338C536 372 470 380 440 356C428 342 426 320 428 300Z',RED); ln('M446 284Q456 256 488 250',REDl,8)      # head
    s.path('M494 262C532 254 560 282 554 318C548 348 512 356 496 332C484 312 480 276 494 262Z','#fff6ea')
    s.path('M546 262C590 262 612 306 590 356C584 350 580 338 566 334C552 330 544 326 542 310Z','#ffe6ae'); s.path('M566 334C580 338 584 350 590 356C606 318 600 288 576 268C592 300 584 324 566 334Z','#d98f45'); ln('M552 272C572 272 584 284 590 300','#fff8e4',5)
    s.path('M544 322C560 330 568 336 570 348C560 360 544 358 536 344Z','#2b2236')
    s.circle(520,290,15.5,YEL); s.circle(522,290,10.5,'#1d1238'); s.circle(518.5,286,3.8,'#ffffff')
    for k in range(2): ln(f'M{505+k*3} {317+k*11}q9 5 19 3','#ff9aa0',3.4)
_keep=s.out; s.out=[]
s.rect(-2,-2,724,724,s.grad('#2f9ff2','#6fcffc','#c4f1ff'))
for x,y,w in ((118,176,214),(628,598,250),(92,676,230)): s.cloud(x,y,w,'#ffffff',shade=False)
with s.at(27,54,.9): parrot()
s.defs.append(f'<g id="cfs1Photo">{"".join(s.out)}</g><clipPath id="cfs1Cell"><rect width="30" height="30"/></clipPath>'); s.out=_keep

# 32 gold boxes (column, row): 19 still stand in the wall, 1 is on the hook, 11 are in the boat, 1 is in the robot's hand
WALL=[(9,1),(8,5),(12,5),(17,3),(14,7),(10,6),(13,10),(15,12),(11,14),(14,14),(7,16),(5,18),(3,19),(8,9),(5,4),(1,10),(3,22),(19,16),(22,12)]
HOOK=(16,10); HAND=(9,7)
BOAT=[(9,11),(8,15),(10,3),   (15,5),(2,20),(10,16),   (11,10),(13,12),(11,8),   (15,3),(21,19)]
GAPS=BOAT+[HOOK,HAND]
assert len(set(WALL+GAPS))==32 and len(WALL)==19

def crate(x,y,z,cell,rot=0,d=None,shadow=True):
    """a gold-edged box with one square of the photo; x,y = centre of its front, z = size"""
    d=z*.24 if d is None else d; h=z/2; e=z*.135; k=(z-2*e)/30
    with s.at(x,y,1,rot):
        s.poly([(-h,-h),(-h+d,-h-d*.62),(h+d,-h-d*.62),(h,-h)],GOl); s.poly([(h,-h),(h+d,-h-d*.62),(h+d,h-d*.62),(h,h)],GOdd)
        s.rect(-h,-h,z,z,GO); s.poly([(h,-h),(h,h),(-h,h),(-h+e,h-e),(h-e,h-e),(h-e,-h+e)],GOd); s.path(f'M{f1(-h+2)} {f1(h-3)}V{f1(-h+2)}H{f1(h-3)}',stroke='#ffe27a',sw=max(2.5,z*.04),cap='butt')
        s.raw(f'<g transform="translate({f1(-h+e)} {f1(-h+e)}) scale({k:.3f})" clip-path="url(#cfs1Cell)"><use href="#cfs1Photo" x="{-cell[0]*30}" y="{-cell[1]*30}"/></g>')
        i=z/2-e; s.path(f'M{f1(-i)} {f1(i)}V{f1(-i)}H{f1(i)}',stroke=GOdd,sw=max(1.6,z*.03),cap='butt')

# ================================================================== sky, sun, sea
HZ=566
s.rect(-2,-2,1604,HZ+6,s.grad('#0e3b43','#14584f','#2b7a5e','#86b665','#f2e26b'))
SX,SY=1046,520
for r,o in ((330,.16),(262,.22),(214,.35)): s.circle(SX,SY,r,'#fff3a0',opacity=o)
s.circle(SX,SY,172,'#fff8c4')
def bar(x,y,w,h,col,o=None): s.rect(x-w/2,y-h/2,w,h,col,r=h/2,opacity=o)
for x,y,w,col in ((860,96,150,'#2a7a6c'),(935,120,210,'#2a7a6c'),(1110,40,190,'#256e64'),(1190,250,170,'#4b9466'),(1262,274,230,'#4b9466'),(850,330,150,'#6aa862'),(1580,470,240,'#ffc979'),(1290,492,190,'#ffc979'),(1250,470,130,'#ffc979'),(880,486,170,'#ffc979')): bar(x,y,w,26,col)
R=random.Random(4)
for x,y,z in ((812,40,8),(905,56,5),(1012,30,6),(1560,40,7),(1586,170,5),(1240,30,5),(946,176,5),(1330,205,5),(820,210,5)):
    e=z*.3; s.path(f'M{x} {y-z}L{x+e} {y-e}L{x+z} {y}L{x+e} {y+e}L{x} {y+z}L{x-e} {y+e}L{x-z} {y}L{x-e} {y-e}Z','#fdf7c2')

LX,LF=1456,884                                                   # centre and foot of the lighthouse
for d in (f'M{LX-10} 126L-10 -270V34L{LX-10} 140Z',f'M{LX+10} 126L1640 70V190L{LX+10} 140Z'): s.path(d,'#fff3a0',opacity=.14)

# islands on the horizon
def palm(x,y,h,col,k=1,lean=1):
    """a small palm; x,y = foot"""
    tx,ty=x+lean*h*.22,y-h
    s.path(f'M{f1(x)} {f1(y)}Q{f1(x+lean*h*.02)} {f1(y-h*.55)} {f1(tx)} {f1(ty)}',stroke=col,sw=max(4,h*.07))
    for a in (-168,-140,-104,-60,-28,2,28,150):
        L=h*.46; ax,ay=tx+L*cos(rad(a)),ty+L*sin(rad(a))*.8; mx,my=tx+L*.55*cos(rad(a)),ty+L*.55*sin(rad(a))*.8-L*.24
        s.path(f'M{f1(tx)} {f1(ty)}Q{f1(mx)} {f1(my)} {f1(ax)} {f1(ay+L*.12)}Q{f1(mx+2)} {f1(my+L*.24)} {f1(tx)} {f1(ty+4)}Z',col)
s.path(f'M1170 {HZ+2}Q1206 {HZ-34} 1262 {HZ-26}T1392 {HZ+2}Z','#3f8f62'); palm(1222,HZ-26,64,'#2f7a58',lean=-1); palm(1256,HZ-24,84,'#2f7a58'); palm(1318,HZ-14,54,'#2f7a58')

s.rect(-2,HZ,1604,440,s.grad('#e6d868','#5db07c','#1f8b84','#17777a','#1a7f80'))
s.rect(-2,HZ-1,1604,4,'#fff6b8',opacity=.8)
R=random.Random(9)
for k in range(17):                                              # the sun on the water
    y=HZ+12+k*13.5; w=(330-k*9)*R.uniform(.45,1); bar(SX+R.uniform(-46,46),y,w,7,'#fff6b8',.85-.035*k)
for k in range(44):
    y=HZ+16+(R.random()**.8)*410; x=R.uniform(770,1600); w=R.uniform(36,130)*(.5+(y-HZ)/420)
    if abs(x-SX)>210-(y-HZ)*.3: bar(x,y,w,6,'#8fe0c0' if k%3 else '#ffe98a',.55)

# ================================================================== the wall of 576 boxes
CE=29; WX,WY=42,98; WW=CE*24
FR=15; DX,DY=52,-24
x0,y0,x1,y1=WX-FR,WY-FR,WX+WW+FR,WY+WW+FR
s.poly([(x1,y0),(x1+DX,y0+DY),(x1+DX,y1+DY),(x1,y1)],'#a3431f')                       # right side of the rack
for k in range(4):
    a,b=y0+(y1-y0)*k/4,y0+(y1-y0)*(k+1)/4
    ln(f'M{x1+5} {f1(a+6)}L{x1+DX-5} {f1(b+DY-6)}M{x1+DX-5} {f1(a+DY+10)}L{x1+5} {f1(b-8)}','#c9602f',9); s.poly([(x1,b-5),(x1+DX,b+DY-5),(x1+DX,b+DY+6),(x1,b+6)],ORd)
s.poly([(x1,y0),(x1+10,y0-4),(x1+10,y1-4),(x1,y1)],ORd); s.poly([(x1+DX-10,y0+DY+5),(x1+DX,y0+DY),(x1+DX,y1+DY),(x1+DX-10,y1+DY+5)],ORd)
s.poly([(x0,y0),(x0+DX,y0+DY),(x1+DX,y0+DY),(x1,y0)],ORl)
s.rect(x0,y0,x1-x0,y1-y0,OR); s.path(f'M{x1} {y0}V{y1}H{x0}L{x0+FR} {y1-FR}H{x1-FR}V{y0+FR}Z',ORd); ln(f'M{x0+4} {y1-6}V{y0+4}H{x1-6}','#ffc59a',5,cap='butt')
s.rect(WX-2,WY-2,WW+4,WW+4,DEEP)
B=CE-3; pos=lambda c_,r_:(WX+c_*CE+1.5,WY+r_*CE+1.5)
cells=[(i,j) for j in range(24) for i in range(24)]; full=[q for q in cells if q not in GAPS]; assert len(cells)==576
box=lambda q: '%s %s'%tuple(f1(v) for v in pos(*q))
s.defs.append('<clipPath id="cfs1Boxes"><path d="'+''.join(f'M{box(q)}h{B}v{B}h-{B}z' for q in full)+'"/></clipPath>')
s.raw(f'<g clip-path="url(#cfs1Boxes)"><use href="#cfs1Photo" transform="translate({WX} {WY}) scale({CE/30:.5f})"/></g>')
R=random.Random(7); face=lambda q: 14<=q[0]<=19 and 8<=q[1]<=12
lite=[q for q in full if R.random()<.27 and not face(q)]; dim=[q for q in full if q not in lite and R.random()<.25 and not face(q)]
s.path(''.join(f'M{box(q)}h{B}v{B}h-{B}z' for q in lite),'#ffffff',opacity=.13); s.path(''.join(f'M{box(q)}h{B}v{B}h-{B}z' for q in dim),'#0b2a6a',opacity=.10)
s.path(''.join('M%s %sv-%sh%s'%(f1(pos(*q)[0]+1.4),f1(pos(*q)[1]+B-1),B-2.4,B-2.4) for q in full),stroke='#ffffff',sw=2.6,cap='butt',opacity=.42)
s.path(''.join('M%s %sh%sv-%s'%(f1(pos(*q)[0]+1),f1(pos(*q)[1]+B-1.4),B-2.4,B-2.4) for q in full),stroke='#0b2a5a',sw=2.8,cap='butt',opacity=.30)
for q in GAPS:                                                   # an empty place: we look into it
    x,y=pos(*q); x-=1.5; y-=1.5; g=CE; i=7
    s.rect(x,y,g,g,'#04222b'); s.poly([(x,y+g),(x+g,y+g),(x+g-i,y+g-i+1),(x+i-2,y+g-i+1)],'#2f8487'); s.poly([(x+g,y),(x+g,y+g),(x+g-i,y+g-i+1),(x+g-i,y+i)],'#1b5c63')
for q in WALL:                                                   # gold boxes that still wait
    x,y=pos(*q); x-=5; y-=5; g=B+7
    s.path(f'M{f1(x+2.5)} {f1(y+4)}h{g}v{g}h-{g}zM{f1(x+5.5)} {f1(y+5.5)}v{g-11}h{g-11}v-{g-11}z','#04222b',opacity=.45)
    s.path(f'M{f1(x)} {f1(y)}h{g}v{g}h-{g}zM{f1(x+5.5)} {f1(y+5.5)}v{g-11}h{g-11}v-{g-11}z',GO); s.path(f'M{f1(x+g)} {f1(y)}v{g}h-{g}l5.5 -5.5h{g-11}v-{g-11}z',GOd); s.path(f'M{f1(x+1.5)} {f1(y+g-2)}V{f1(y+1.5)}H{f1(x+g-2)}',stroke=GOl,sw=2.4,cap='butt')
def spark(x,y,z,col='#fffbd0'):
    e=z*.24; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col)
for q in ((9,1),(17,3),(5,4),(22,12),(3,22),(11,14)): x,y=pos(*q); spark(x+B+1,y-1,11)
# title plate
for x in (270,506): s.rect(x-6,58,12,32,ORd)
s.rect(212+4,10+7,352,70,NIGHT,r=14,opacity=.3); s.rect(212,10,352,70,CREAM,r=14); s.rect(218,16,340,58,'none',r=9,stroke=OR,sw=4); s.label(388,43,'576 squares',size=46,color=INK,weight=800)

# ================================================================== the quay
QY=y1-4
s.poly([(-2,QY),(860,QY),(884,QY+34),(-2,QY+34)],'#e9a765'); s.poly([(-2,QY),(860,QY),(863,QY+5),(-2,QY+5)],'#8a4a2c',opacity=.5)
for x in range(30,880,62): ln(f'M{x} {QY+4}L{x+12} {QY+33}','#c47f45',3)
s.rect(-2,QY+34,886,62,'#a9592f'); s.rect(-2,QY+34,886,9,'#d98d50'); s.rect(-2,QY+88,886,14,'#6d3522')
for x in range(24,880,124): s.rect(x,QY+40,34,170,'#8a4426'); s.rect(x,QY+40,9,170,'#b8683a'); s.rect(x-5,QY+40,44,12,'#6d3522')

# ================================================================== the lighthouse robot: the chatbot
def rock(d,col,*shade): s.path(d,col); inside(d,*shade)
rock('M1296 930C1306 880 1340 862 1372 866C1392 838 1444 834 1470 842C1510 828 1566 836 1580 860C1600 862 1614 880 1620 930Z','#4d7f78',('M1450 960C1460 900 1500 880 1540 900C1570 880 1600 880 1640 900V960Z','#315f5f'),('M1290 912C1340 900 1380 916 1420 908C1500 896 1540 918 1640 906V960H1290Z','#2a5657'))
ln('M1330 884q18 -14 40 -10M1408 856q20 -8 44 -6','#86b7a8',7)
tw=f'M{LX-80} 440C{LX-86} 600 {LX-98} 760 {LX-118} {LF-14}Q{LX} {LF+14} {LX+118} {LF-14}C{LX+98} 760 {LX+86} 600 {LX+80} 440Z'
s.path(tw,CREAM); inside(tw,(f'M{LX-140} 548L{LX+140} 500V560L{LX-140} 608Z',PK),(f'M{LX-140} 744L{LX+140} 696V760L{LX-140} 808Z',PK),(f'M{LX+34} 430C{LX+38} 600 {LX+48} 760 {LX+62} 900H{LX+140}V430Z','#5a1f4a',.20),(f'M{LX-90} 440H{LX+90}V476Q{LX} 492 {LX-90} 476Z','#0b3a45',.28))
s.label(LX-4,664,'Chatbot',size=44,color=INK,weight=800)
# door and steps
s.path(f'M{LX-34} {LF-2}V{LF-62}a34 34 0 0 1 68 0V{LF-2}Z','#7a2f1c'); s.path(f'M{LX-28} {LF-3}V{LF-60}a28 28 0 0 1 56 0V{LF-3}Z',OR); s.path(f'M{LX+4} {LF-88}a28 28 0 0 1 24 28V{LF-3}H{LX+4}Z',ORd); s.circle(LX,LF-58,12,'#ffe98a'); s.circle(LX+17,LF-34,4.5,'#ffe98a')
# gallery
s.path(f'M{LX-84} 452L{LX-116} 426H{LX+116}L{LX+84} 452Z','#0b3a45'); s.rect(LX-126,410,252,20,'#15606a',r=6); s.rect(LX-126,410,252,7,'#3f9f9f',r=3)
# head
with s.at(LX,-18):
    s.path('M-14 196V160H14V196Z','#0b3a45'); s.circle(0,150,36,'#fff3a0',opacity=.32); s.circle(0,150,24,'#ffe45c'); s.path('M-15 141a17 17 0 0 1 11 -10',stroke='#ffffff',sw=6)
    s.path('M-104 252C-100 168 100 168 104 252Z',OR); s.path('M14 190C72 192 102 214 104 252H40C42 226 34 204 14 190Z',ORd); ln('M-78 230a62 48 0 0 1 40 -30',ORl,9)
    for q in (-1,1): s.rect(q*118-18,294,36,74,PK if q<0 else PKd,r=14)
    s.rect(-106,246,212,190,LB,r=34); s.path('M106 330V436H-72C-20 420 80 392 106 330Z',LBd); ln('M-88 300v-14a24 24 0 0 1 22 -24','#ffffff',8)
    s.rect(-84,268,168,122,'#0b3a45',r=28)
    for q in (-1,1): s.ellipse(q*36-10,316,17,22,'#ffe98a'); s.ellipse(q*36-16,318,9.5,13.5,'#0b3a45'); s.circle(q*36-19,312,4.2,'#ffffff')
    s.path('M-34 346h46q-3 30 -23 30t-23 -30Z','#ff6f8f'); s.path('M-34 346h46q0 5 -1 8h-44q-1 -3 -1 -8Z','#ffffff')
    s.ellipse(-64,350,11,7,PK,opacity=.8); s.ellipse(52,350,11,7,PK,opacity=.8)
# railing in front
for k in range(9): s.rect(LX-120+k*30-3,374,6,38,CREAM)
s.rect(LX-126,366,252,10,CREAM,r=5); s.rect(LX-126,372,252,4,'#d8c8a0',r=2)

def hose(d,col=LB,dk=LBd,sw=30):
    """a bendy robot arm"""
    ln(d,dk,sw+6); ln(d,col,sw); s.path(d,stroke=dk,sw=sw,dash='4 13',cap='butt'); s.raw('<g transform="translate(-3 -5)">'); ln(d,'#ffffff',4,opacity=.55); s.raw('</g>')
hose(f'M{LX-100} 446C{LX-190} 470 {LX-222} 440 {LX-214} 392')
s.circle(LX-94,446,25,'#0b3a45'); s.circle(LX-95,445,20,PK); s.circle(LX-99,440,6,PKl)
BX,BY=LX-214,318
s.path(f'M{BX-44} {BY+30}C{BX-52} {BY+70} {BX-20} {BY+84} {BX+4} {BY+82}C{BX+34} {BY+80} {BX+50} {BY+62} {BX+44} {BY+30}Z',ORd); s.path(f'M{BX-44} {BY+30}C{BX-52} {BY+66} {BX-22} {BY+78} {BX+2} {BY+75}C{BX+26} {BY+72} {BX+40} {BY+58} {BX+36} {BY+30}Z',OR)
crate(BX,BY,76,HAND,-6)
for q in (-34,-8,18): s.rect(BX+q-9,BY+26,20,34,ORd,r=10); s.rect(BX+q-10,BY+24,19,33,OR,r=9.5); ln(f'M{BX+q-5} {BY+33}v10',ORl,4)

# ================================================================== the boat with Chip and eleven gold boxes
HL,HR=752,1326                                                   # stern and bow
far=f'M{HL} 772C{HL+120} 738 {HR-200} 724 {HR} 722'; near=f'C{HR-190} 818 {HL+130} 820 {HL} 772'
s.path(far+near+'Z','#5e1a3f'); ln(f'M{HL+6} 770C{HL+120} 738 {HR-200} 724 {HR-6} 722',PKl,9)
Z=61; q=0
for r,(n,xx) in enumerate(((3,1146),(3,1150),(3,1154),(2,1172))):
    for k in range(n):
        rot=[(0,-1,1),(2,-1,-2),(-2,1,2),(-5,4)][r][k]; crate(xx+k*(Z+3),748-r*(Z+1),Z,BOAT[q],rot,d=13); q+=1
assert q==11
# Chip leans back and pulls the rod
CX,CY,CS=992,612,246
rodP=[(850,800),(790,470),(890,60),(668,104)]; rp=lambda u:curve(rodP,u)
g1,g2=rp(.10),rp(.235)
bp=lambda x,y,k=CS/200:(CX+k*(x*cos(rad(8))-y*sin(rad(8))),CY+k*(x*sin(rad(8))+y*cos(rad(8))))          # a point on Chip's leaning body
s.arm(*bp(-88,-2),CX-.56*CS,CY-2,*g2,CS,PU)                                                                 # the upper arm starts behind the body
s.chip(CX,CY,CS,arms=False,mood='joy',color=PU,shoes=OR,shadow=False,look=(-6,-3),rotate=8)
with s.at(CX,CY,CS/200,8):                                      # fishing hat with lures in the band
    TQ,TQd,TQl='#17a398','#0d7278','#7fe6d2'
    crown='M-66 -108C-66 -166 -48 -186 0 -186C48 -186 66 -166 66 -108Z'; s.path(crown,TQ); inside(crown,('M20 -190C44 -160 46 -130 40 -100H80V-190Z',TQd)); ln('M-48 -138q2 -24 20 -31',TQl,8)
    s.path('M-68 -128Q0 -140 68 -128V-106H-68Z','#0b3a45')
    brim='M-126 -80C-108 -112 -72 -122 0 -122C72 -122 108 -112 126 -80C72 -96 -72 -96 -126 -80Z'; s.path(brim,TQ); inside(brim,('M10 -124C60 -112 74 -96 84 -78H130V-124Z',TQd)); ln('M-112 -90C-94 -108 -70 -113 -30 -115',TQl,6)
    s.ellipse(-34,-124,9,14,PK); s.circle(-36,-128,3.5,'#ffffff'); ln('M-34 -110v8q0 8 8 6',GOl,4); s.path('M12 -138q20 -16 34 -2q-10 16 -34 2Z',GO); s.circle(37,-140,3,'#0b3a45')
def rod(u0,u1,w0,w1,col,n=26):
    L=[];Rr=[]
    for k in range(n+1):
        u=u0+(u1-u0)*k/n; x,y=rp(u); xa,ya=rp(min(1,u+.01)); xb,yb=rp(max(0,u-.01)); dx,dy=xa-xb,ya-yb; m=math.hypot(dx,dy) or 1; w=(w0+(w1-w0)*k/n)/2; L.append((x-dy/m*w,y+dx/m*w)); Rr.append((x+dy/m*w,y-dx/m*w))
    s.poly(L+Rr[::-1],col)
HX,HY,HZZ=650,292,88                                             # the box on the hook
tip=rp(1)
ln(f'M{f1(tip[0])} {f1(tip[1])}L{HX+10} {HY-74}','#04222b',6,opacity=.4); ln(f'M{f1(tip[0])} {f1(tip[1])}L{HX+8} {HY-76}',CREAM,4)
rod(0,1,17,6,'#5b2a1d'); rod(.02,.99,8,2.5,'#d98246')
for u in (.42,.6,.76,.9,.995): x,y=rp(u); s.circle(x,y,6.5,'#5b2a1d'); s.circle(x,y,3,GO)
rod(0,.29,24,21,'#3b1d14'); rod(.01,.28,12,10,'#7d4327')
x,y=rp(.165); s.circle(x+25,y+7,22,'#0b3a45'); s.circle(x+23,y+4,17,PK); s.circle(x+23,y+4,7,CREAM); ln(f'M{f1(x+23)} {f1(y+4)}l20 15','#0b3a45',6); s.circle(x+44,y+20,7,CREAM)
def fist(x,y,k,ang):
    """a white glove closed around a rod that runs along ang"""
    with s.at(x,y,k,ang):
        s.ellipse(2,7,22,20,'#cfc4ea'); s.ellipse(0,5,21,18.5,'#ffffff')
        for i in range(4): s.rect(-22.5+i*11,-17,12,32,'#cfc4ea',r=6); s.rect(-22+i*11,-18,10.4,31,'#ffffff',r=5.2)
        ln('M-20 13Q-4 23 12 17','#cfc4ea',10); ln('M-20 11.5Q-4 21 12 15.5','#ffffff',8.4)
(ax,ay),(bx,by),(ux,uy)=bp(-70,76),bp(-96,98),g1                                                            # the lower arm reaches across in front of it
cp=s.clip(f'<rect x="-100" y="-100" width="200" height="200" rx="42" transform="translate({CX} {CY}) rotate(8) scale({CS/200})"/>'); s.raw(f'<g clip-path="{cp}">'); ln(f'M{f1(ax+3)} {f1(ay+6)}Q{f1(bx+3)} {f1(by+6)} {f1(ux+3)} {f1(uy+6)}','#2a1a66',21,opacity=.35); s.raw('</g>'); s.arm(ax,ay,bx,by,ux,uy,CS,PU)
for u in (.10,.235): (xa,ya),(xb,yb)=rp(u-.02),rp(u+.02); fist(*rp(u),1.06,math.degrees(math.atan2(yb-ya,xb-xa)))
s.rect(HX-34,HY-24,HZZ,HZZ,'#04222b',r=6,opacity=.38)
crate(HX,HY,HZZ,HOOK,-5)
with s.at(HX,HY,1,-5): ln('M-36 -48L10 -76L52 -56',CREAM,5); s.circle(10,-78,9,'#5b2a1d'); s.circle(9,-79,6.5,PK); s.circle(7,-81,2.4,'#ffffff')
# hull
hull=f'M{HL} 772C{HL+130} 820 {HR-190} 818 {HR} 722C{HR-10} 826 {HR-46} 892 {HR-86} 940H{HL+104}C{HL+50} 900 {HL+14} 846 {HL} 772Z'
s.path(hull,PK); inside(hull,(f'M{HL-10} 866C{HL+130} 906 {HR-190} 900 {HR+10} 810V950H{HL-10}Z',PKd),(f'M{HR-100} 730C{HR-54} 800 {HR-84} 880 {HR-130} 950H{HR+20}V700Z','#8f1f55',.30))
ln(f'M{HL+2} 774C{HL+130} 822 {HR-190} 820 {HR-1} 725',CREAM,17); ln(f'M{HL+4} 781C{HL+130} 829 {HR-190} 827 {HR-2} 733','#e6d3a6',5)
s.rect(888+4,830+7,286,78,'#5e1a3f',r=14,opacity=.45); s.rect(888,830,286,78,CREAM,r=14); s.rect(894,836,274,66,'none',r=9,stroke=OR,sw=4); s.label(1031,866,'Keep 32',size=54,color=INK,weight=800)

# ================================================================== water in front
def wave(y,amp,L,col,x0=-20,x1=1640,crest=None,ph=0):
    n=int((x1-x0)/L)+2; d=f'M{x0} 1010V{y}'; e=f'M{x0} {y}'
    for k in range(n): a=x0+k*L+ph; seg=f'Q{f1(a+L*.25)} {f1(y-amp)} {f1(a+L*.5)} {f1(y)}Q{f1(a+L*.75)} {f1(y+amp*.8)} {f1(a+L)} {f1(y)}'; d+=seg; e+=seg
    s.path(d+'V1010Z',col)
    if crest: ln(e,crest,5)
wave(926,12,150,'#1f8f8c',crest='#8fe8d4',ph=10)
for x,y,w in ((760,950,70),(905,958,110),(1190,952,90),(1350,960,120),(1540,950,60)): bar(x,y,w,6,'#5fc9bb')
# a curious manatee
with s.at(1268,950,1.02):
    M1,M2,M3='#9db4c8','#7a92ad','#c6d6e2'
    b='M-92 40C-100 -6 -70 -44 -18 -46C40 -48 84 -18 92 40Z'; s.path(b,M1); inside(b,('M30 -50C60 -20 66 10 56 44H100V-50Z',M2)); ln('M-66 -16a60 50 0 0 1 34 -20',M3,8)
    sn='M-72 40C-80 4 -56 -14 -30 -12C-4 -14 18 4 12 40Z'; s.path(sn,M3); s.path('M-8 -8C10 0 16 16 12 40H-2C2 22 2 4 -8 -8Z',M1)
    for x in (-44,-20): s.ellipse(x,-2,4.5,5.5,'#4a5f78')
    for x,y in ((-60,12),(-52,20),(-62,24),(-8,12),(-2,22),(-14,20)): s.circle(x,y,2.6,'#5d738c')
    s.circle(-62,-22,6.5,'#1d1238'); s.circle(-64,-24,2.2,'#ffffff'); s.circle(18,-24,6.5,'#1d1238'); s.circle(16,-26,2.2,'#ffffff')
wave(968,12,190,'#2aa39a',crest='#a8f3dd',ph=-60)
for x,y,w in ((860,988,120),(1080,990,60),(1300,986,150),(1510,990,80)): bar(x,y,w,6,'#7fe0cd')
# a near pier for the child, with a mooring post
s.poly([(-2,956),(650,956),(690,1004),(-2,1004)],'#e9a765'); s.poly([(-2,956),(650,956),(655,962),(-2,962)],'#ffcf95')
for x in range(60,690,88): ln(f'M{x} 961L{x+22} 1004','#bd763f',3.5)
s.poly([(650,956),(690,1004),(704,1004),(664,956)],'#7d3f24')
ln('M676 936C716 930 742 880 757 782','#c99a5a',9); ln('M676 933C714 926 739 876 754 780','#fff0cf',4)
s.rect(650,920,44,90,'#6d3522',r=6); s.rect(650,920,15,90,'#a9592f',r=5); s.ellipse(672,920,22,8,'#d98d50')
for y in (940,951): ln(f'M650 {y}q22 12 44 0','#fff0cf',7); ln(f'M650 {y+3}q22 12 44 0','#c99a5a',2.5)

# ================================================================== the child who asks
def girl():
    SK,SKd='#9a6240','#74412f'; HRc,HRl='#2a1420','#5a3040'; YE,YEd,YEl='#ffd23f','#e6a21e','#fff0a3'
    # raised arm, pointing at the photo
    ln('M-62 92C-104 104 -118 60 -112 26',YE,40); ln('M-60 108C-96 116 -108 84 -104 60',YEd,9)
    ln('M-112 22L-110 -2',SK,26); s.circle(-109,-12,18,SK); s.path('M-92 -12a18 18 0 0 1 -26 16q18 0 26 -16Z',SKd); ln('M-108 -20L-103 -56',SK,12.5); ln('M-118 -14q10 -10 22 -4',SKd,3.5); ln('M-122 -14L-124 -24',SK,11)
    ln('M-128 34L-96 30',YEl,9)
    for x,y,r in ((-54,-56,37),(56,-58,35)): s.circle(x,y,r,HRc); ln(f'M{x-22} {y-6}a24 24 0 0 1 18 -18',HRl,6)
    s.path('M-66 100C-90 66 -62 38 -40 46H46C72 38 94 66 74 100Z',YEd)
    s.rect(-18,40,40,46,SKd,r=10)
    s.path('M-104 200C-104 116 -78 82 -34 76Q4 104 42 76C88 82 112 116 112 200Z',YE); inside('M-104 200C-104 116 -78 82 -34 76Q4 104 42 76C88 82 112 116 112 200Z',('M60 70C84 110 84 160 74 210H130V70Z',YEd)); s.path('M-36 74Q4 108 46 74L58 92Q4 136 -50 92Z',YEl); ln('M6 118V200',YEd,6); s.circle(18,140,6,PK); s.circle(18,170,6,PK)
    s.circle(-4,-8,63,HRc); s.circle(-50,10,13,SK); s.circle(-50,11,5,SKd)
    F='M-46 -10C-50 38 -24 58 6 58C38 58 56 34 54 -6C52 -52 -42 -54 -46 -10Z'; s.path(F,SK); inside(F,('M60 -10C54 30 20 50 -40 34V70H70Z',SKd,.7))
    s.path('M-58 0C-64 -56 -16 -76 8 -74C48 -72 66 -36 57 -2C50 -26 34 -40 14 -42C-14 -40 -40 -28 -46 8Z',HRc); ln('M-40 -36a54 54 0 0 1 30 -24',HRl,7)
    for x,y in ((-40,-38),(40,-42)): s.circle(x,y,10,PK); s.circle(x-3,y-3,3,PKl)
    for x in (2,36): s.ellipse(x,-1,8,11,'#1d1238'); s.circle(x-2.6,-5,3,'#ffffff')
    ln('M-9 -21q9 -7 18 -3M28 -24q9 -4 17 3',HRc,5); ln('M24 10q7 3 2 8',SKd,4.5)
    s.ellipse(20,33,13,11,'#5a1230'); s.path('M9 38q11 -8 22 0q-4 7 -11 7t-11 -7Z','#ff7d92'); s.ellipse(-16,19,10,7,'#ff7d6b',opacity=.55); s.ellipse(47,18,7,6,'#ff7d6b',opacity=.5)
with s.at(150,888,1.02): girl()
s.speech(488,888,'What is this?',tail=(-262,30),size=46,color=INK)
s.speech(1140,128,'A parrot!',tail=(208,150),size=62,color=INK)
s.save('/home/user/sky-book/art/'+KEY+'.svg')
