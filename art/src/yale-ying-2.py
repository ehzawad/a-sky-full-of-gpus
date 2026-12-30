import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# PinSage as an attic full of pinboards. A picture can hang on several boards, and string joins the copies. Chip strolls from the
# seedlings: a die picks each hop, and every stop gets a star. Busy stops collect many stars. The salad looks like the seedlings, but it
# hangs far away in the web, so it gets none.
s=Scene('yale-ying-2','cobalt',title='Random strolls through a web of pictures',
  desc='An attic in evening light with three giant pinboards called Garden, Flowers and Dinner. Chip, in a conductor cap, balances on a red string between two copies of the same picture of a watering can, tosses a big die and carries a star stamp. Red footprints start at a picture of seedlings in a gold frame. The watering can has five red stars, other garden pictures have one to three. On the Dinner board a salad looks almost the same as the seedlings, but it has no star.')
c=s.c; R=random.Random(5); INK=c.ink
cos,sin,rad=math.cos,math.sin,math.radians

# ================================================================== helpers
def smooth(P,closed=False,k=1.0):
    n=len(P); g=(lambda i:P[i%n]) if closed else (lambda i:P[max(0,min(n-1,i))]); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        d+=f'C{f1(p1[0]+(p2[0]-p0[0])*k/6)} {f1(p1[1]+(p2[1]-p0[1])*k/6)} {f1(p2[0]-(p3[0]-p1[0])*k/6)} {f1(p2[1]-(p3[1]-p1[1])*k/6)} {f1(p2[0])} {f1(p2[1])}'
    return d+('Z' if closed else '')
def fade(col,o0,mid=.45,o1=0,at=.55):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{at}" stop-color="{col}" stop-opacity="{o0*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></radialGradient>'); return f'url(#{i})'
@contextlib.contextmanager
def clipped(shape):
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
@contextlib.contextmanager
def symbol(name):
    keep=s.out; s.out=[]; yield; s.defs.append(f'<g id="yy2{name}">{"".join(s.out)}</g>'); s.out=keep
def use(name,x,y,k=1,rot=0,flip=False,op=None):
    s.raw(f'<use href="#yy2{name}" transform="translate({f1(x)} {f1(y)})'+(f' rotate({f1(rot)})' if rot else '')+f' scale({-k if flip else k:.3f} {k:.3f})"'+(f' opacity="{op}"' if op else '')+'/>')
RED,REDd,REDl,TAG='#f0354f','#b71c40','#ff9a90','#cc1f44'           # the color of the stroll: ink, footprints, string

# ================================================================== a board seen at an angle: a flat W x H board mapped onto four corners
class Board:
    def __init__(b,W,H,tl,tr,br,bl):
        b.W,b.H=W,H; (x0,y0),(x1,y1),(x2,y2),(x3,y3)=tl,tr,br,bl
        dx1,dx2,sx=x1-x2,x3-x2,x0-x1+x2-x3; dy1,dy2,sy=y1-y2,y3-y2,y0-y1+y2-y3; det=dx1*dy2-dx2*dy1
        g=(sx*dy2-dx2*sy)/det; h=(dx1*sy-sx*dy1)/det
        b.m=(x1-x0+g*x1,x3-x0+h*x3,x0,y1-y0+g*y1,y3-y0+h*y3,y0,g,h)
    def at(b,u,v):
        a,b_,c_,d,e,f,g,h=b.m; u,v=u/b.W,v/b.H; w=g*u+h*v+1; return ((a*u+b_*v+c_)/w,(d*u+e*v+f)/w)
    def quad(b,u,v,w,h): return [b.at(u,v),b.at(u+w,v),b.at(u+w,v+h),b.at(u,v+h)]
    @contextlib.contextmanager
    def flat(b,u,v,rot=0,k=1):
        """draw at u,v as if painted on the board (local affine map)"""
        e=2; x,y=b.at(u,v); xu,yu=b.at(u+e,v); xv,yv=b.at(u,v+e); A,B,C,D=(xu-x)/e,(yu-y)/e,(xv-x)/e,(yv-y)/e; r=rad(rot); co,si=cos(r)*k,sin(r)*k
        s.raw(f'<g transform="matrix({A*co+C*si:.4f} {B*co+D*si:.4f} {-A*si+C*co:.4f} {-B*si+D*co:.4f} {x:.1f} {y:.1f})">'); yield; s.raw('</g>')
    def pt(b,u,v,rot,dx,dy,k=1):
        """canvas place of a point given in the local system of flat()"""
        r=rad(rot); return b.at(u+k*(dx*cos(r)-dy*sin(r)),v+k*(dx*sin(r)+dy*cos(r)))

# ================================================================== the pictures (image area 172 x 164, centre 0,0)
def sprout(x,y,h,k=1,lean=0,col='#2fbf68',d='#1c9150'):
    """two round leaves on a stem, foot at x,y"""
    s.path(f'M{x} {y}Q{x} {y-h*.5} {x+lean} {y-h}',stroke='#a5e66f',sw=6*k)
    for sx in (-1,1):
        with s.at(x+lean,y-h,k,sx*24): s.path(f'M0 0C{sx*6} -22 {sx*30} -26 {sx*42} -10C{sx*38} 8 {sx*16} 10 0 0Z',col); s.path(f'M0 0C{sx*16} 10 {sx*38} 8 {sx*42} -10C{sx*28} -8 {sx*14} -6 0 0Z',d)
def pot():
    P='M-62 14C-60 52 -40 76 0 76S60 52 62 14Z'; s.path(P,'#ea7440')
    with clipped(P): s.path('M66 10C62 60 20 72 -48 60V84H70Z','#bd4d2b')
    s.path('M-50 28Q-46 48 -32 58',stroke='#ffb283',sw=6)
def bg(col,lt,base):
    s.rect(-86,-82,172,164,col); s.circle(-10,-12,74,lt); s.rect(-86,48,172,40,base)
with symbol('seedlings'):
    bg('#ffcf4d','#ffe28a','#f2a83a'); s.ellipse(0,76,66,9,'#c97e22')
    s.ellipse(0,14,62,17,'#c9592f'); s.ellipse(0,15,53,12,'#5a2d1a'); sprout(-34,14,40,.86,-8); sprout(34,14,42,.86,8); sprout(-2,12,62,1.02,0); sprout(-18,20,24,.8,-6); sprout(20,20,26,.8,5)
    pot(); s.path('M-62 14C-40 34 40 34 62 14',stroke='#ff9a63',sw=9)
with symbol('salad'):
    bg('#ffcf4d','#ffe28a','#f2a83a'); s.ellipse(0,76,66,9,'#c97e22')
    s.ellipse(0,14,62,17,'#c9592f')
    with s.at(48,-26,1,28): s.rect(-4,-40,8,84,'#dfe6fb',r=4); s.path('M-13 -72V-50Q-13 -36 0 -36T13 -50V-72M0 -72V-40',stroke='#dfe6fb',sw=6)
    sprout(-34,14,34,.95,-8); sprout(34,16,30,.95,8); sprout(-2,10,46,1.1,0); s.circle(26,-4,17,'#f0354f'); s.circle(26,-4,12,'#ff7a70'); s.path('M20 -8v5M31 -9v5M26 1v5',stroke='#ffe28a',sw=4); s.circle(-30,4,14,'#d8f5a0'); s.circle(-30,4,14,'none',stroke='#4fb84a',sw=5); sprout(-10,24,20,.95,-8); sprout(16,26,16,.9,8)
    pot(); s.path('M-62 14C-40 34 40 34 62 14',stroke='#ff9a63',sw=9)
with symbol('can'):
    bg('#ff9cc0','#ffc4da','#f0719f'); s.ellipse(8,64,58,8,'#c94a7c')
    s.path('M34 -8C74 -14 72 44 36 40',stroke='#1b57b8',sw=11); s.path('M-28 26L-66 -26',stroke='#1f66d6',sw=15); s.path('M-82 -20L-54 -42L-50 -32L-74 -13Z','#4c9bff')
    B='M-30 -16H40L46 62H-36Z'; s.path(B,'#2f7ff2')
    with clipped(B): s.path('M50 -20H28C34 20 20 50 -40 54V66H50Z','#1b57b8')
    s.path('M-20 -4L-22 24',stroke='#9cc6ff',sw=7); s.path('M-24 -16Q4 -58 34 -16',stroke='#1f66d6',sw=10); s.rect(-34,-20,78,11,'#66a9ff',r=5); s.circle(8,24,11,'#ffd83d')
    for x,y in ((-76,4),(-62,18),(-80,28),(-66,42),(-50,2)): s.path(f'M{x} {y}q-7 10 0 14q7 -4 0 -14Z','#ffffff')
PT='M0 0C-15 -12 -15 -34 0 -46C15 -34 15 -12 0 0Z'
with symbol('sunflower'):
    bg('#6fc4ff','#a5dcff','#45c98c'); s.path('M0 90V20',stroke='#1c9150',sw=11); s.path('M2 66C22 38 48 42 60 50C46 72 22 76 2 66Z','#2fbf68'); s.path('M-2 74C-22 48 -46 52 -58 60C-46 78 -22 82 -2 74Z','#1c9150')
    with s.at(0,-14,1.12):
        for q,off,l in (('#f09a12',11.25,1.0),('#ffd83d',0,.94)): s.raw(f'<g fill="{q}">'+''.join(f'<path d="{PT}" transform="rotate({f1(a*22.5+off)}) translate(0 -14) scale({l})"/>' for a in range(16))+'</g>')
        s.circle(0,0,27,'#7a4020'); s.circle(2,3,22,'#54281a'); s.raw('<g fill="#c98246">'+''.join(f'<circle cx="{f1(4*math.sqrt(a)*cos(a*2.4))}" cy="{f1(4*math.sqrt(a)*sin(a*2.4))}" r="2.4"/>' for a in range(1,26))+'</g>')
with symbol('ladybug'):
    bg('#b79bff','#d3c2ff','#9a78f0'); s.path('M-84 40C-50 -8 40 -10 84 22C50 66 -40 74 -84 40Z','#2fbf68'); s.path('M-84 40C-40 74 50 66 84 22C30 34 -30 42 -84 40Z','#1c9150')
    s.path('M34 -2L52 14M30 8L44 26M-20 14L-28 30',stroke=INK,sw=6); s.path('M42 -18C70 -22 72 14 46 12Z',INK); s.path('M56 -20q6 -16 18 -16M62 -14q10 -8 18 -4',stroke=INK,sw=5)
    D='M-40 10C-44 -40 46 -52 52 8C30 18 -14 20 -40 10Z'; s.path(D,'#f0354f')
    with clipped(D): s.path('M56 -30C50 10 0 14 -44 4V24H60Z','#b71c40'); [s.circle(a,b,8,INK) for a,b in ((-20,-8),(4,-22),(30,-14),(10,4))]
    s.path('M-28 -8Q-22 -28 0 -34',stroke='#ff9a90',sw=6); s.circle(62,-8,4,'#ffffff')
with symbol('tomato'): bg('#8ff0c4','#c3f9e0','#45c98c'); s.ellipse(0,66,52,8,'#1f9a68'); s.prop('tomato',0,0,140)
with symbol('bee'): bg('#7fd0ff','#b5e5ff','#ff9cc0'); s.prop('honeybee',-6,-10,128); s.path('M58 20q12 14 -2 26t4 24',stroke='#ffffff',sw=5,dash='2 11')
with symbol('tulips'):
    bg('#ffe27a','#fff0b0','#45c98c')
    for x,y,q,l in ((-44,-8,'#ff5d5d',-6),(44,-2,'#b36bff',6),(0,-30,'#ff5fa2',0)):
        s.path(f'M{x*.5} 90Q{x*.8} 40 {x} {y+20}',stroke='#1c9150',sw=9); s.path(f'M{x-25} {y-26}L{x-12} {y-12}L{x} {y-32}L{x+12} {y-12}L{x+25} {y-26}C{x+30} {y+16} {x+14} {y+28} {x} {y+28}S{x-30} {y+16} {x-25} {y-26}Z',q); s.path(f'M{x+25} {y-26}C{x+30} {y+16} {x+14} {y+28} {x} {y+28}Q{x+16} {y+6} {x+12} {y-12}Z',darken(q,.25))
    s.path('M-8 88C-34 40 -66 44 -74 52C-60 82 -30 90 -8 88Z','#2fbf68'); s.path('M10 88C30 44 62 46 72 54C60 82 32 92 10 88Z','#1c9150')
with symbol('pizza'): bg('#ff8f7a','#ffb7a6','#d85c50'); s.prop('pizza',0,-2,142)
with symbol('soup'): bg('#7fb4ff','#b0d1ff','#4c7fe6'); s.prop('pot-of-food',0,-2,138)
STAR='M0 -17L5 -6.2L16.6 -5L8 3.2L10.4 14.8L0 9L-10.4 14.8L-8 3.2L-16.6 -5L-5 -6.2Z'
with symbol('star'): s.path(STAR,RED,RED,3)

def photo(b,u,v,name,stars=0,rot=0,k=1,sx=0):
    """an instant photo pinned to a board; stars in the white strip"""
    with b.flat(u,v,rot,k):
        s.rect(-92,-98,200,236,NIGHT,r=8,opacity=.30); s.rect(-100,-108,200,236,'#ffffff',r=8); s.path('M100 40V120a8 8 0 0 1 -8 8H-92Q40 112 100 40Z','#dbe4fb')
        with clipped('<rect x="-86" y="-94" width="172" height="164" rx="4"/>'): use(name,0,-12); s.path('M-86 -40L-32 -94H-4L-86 -12Z','#ffffff',opacity=.22)
        for j in range(stars): use('star',sx+(j-(stars-1)/2)*(33 if sx>0 else 35),99,.94,R.uniform(-14,14))
        if not stars: s.rect(-44,94,88,9,'#c3cff0',r=4)
def pin(x,y,col,k=1):
    with s.at(x,y,k): s.ellipse(7,9,13,7,NIGHT,opacity=.35); s.circle(0,0,13,darken(col,.3)); s.circle(-2,-3,12,col); s.circle(-6,-7,4,lighten(col,.7))

# ================================================================== the three big boards
G=Board(760,760,(-46,112),(694,186),(694,812),(-46,926))
F=Board(560,470,(1136,166),(1672,84),(1672,600),(1136,556))
D=Board(560,440,(1120,650),(1676,682),(1676,1140),(1120,1046))
def board(b,frame,cork='#efac68',f=26):
    q=b.quad(0,0,b.W,b.H); fd,fl=darken(frame,.30),lighten(frame,.35)
    s.poly([(x+18,y+24) for x,y in q],NIGHT,opacity=.34); s.poly([(x+7,y+11) for x,y in q],fd); s.poly(q,frame)
    s.poly([b.at(0,0),b.at(b.W,0),b.at(b.W,7),b.at(0,7)],fl); s.poly([b.at(0,0),b.at(7,0),b.at(7,b.H),b.at(0,b.H)],fl)
    s.poly(b.quad(f,f,b.W-2*f,b.H-2*f),darken(cork,.30)); s.poly(b.quad(f+7,f+9,b.W-2*f-7,b.H-2*f-9),cork)
    for q_,n in ((darken(cork,.16),150),(lighten(cork,.30),110)):
        s.raw(f'<g fill="{q_}">'+''.join(f'<ellipse cx="{f1(x)}" cy="{f1(y)}" rx="{f1(R.uniform(2.5,5.5))}" ry="{f1(R.uniform(1.8,3.6))}"/>' for _ in range(int(n*b.W*b.H/577600)) for x,y in [b.at(R.uniform(f+14,b.W-f-10),R.uniform(f+16,b.H-f-10))])+'</g>')
def plate(b,u,t,size,fill='#fff1d2'):
    with b.flat(u,20,0):
        w=text_w(t,size,800)+56; s.rect(-w/2+4,-size*.72+7,w,size*1.44,NIGHT,r=10,opacity=.30); s.rect(-w/2,-size*.72,w,size*1.44,fill,r=10); s.rect(-w/2+6,-size*.72+6,w-12,size*1.44-12,'none',r=6,stroke='#e0b060',sw=4); s.label(0,1,t,size=size,color=INK,weight=800)
def goldframe(b,u,v,name,rot=0,k=1):
    with b.flat(u,v,rot,k):
        s.rect(-112,-106,248,244,NIGHT,r=12,opacity=.32); s.rect(-122,-118,244,236,'#c98410',r=14); s.rect(-122,-118,240,231,'#ffc62e',r=14)
        s.path('M-112 104V-100a8 8 0 0 1 8 -8H96',stroke='#fff0a8',sw=6)
        for x,y in ((-104,-100),(101,-100),(-104,96),(101,96)): s.circle(x,y,17,'#e79a17'); s.circle(x-2,y-3,14,'#ffdf6b'); s.circle(x-2,y-3,6,'#e79a17')
        s.rect(-94,-90,186,178,'#a8690c',r=6)
        with clipped('<rect x="-86" y="-82" width="172" height="164" rx="3"/>'): use(name,0,0); s.path('M-86 -28L-32 -82H-4L-86 0Z','#ffffff',opacity=.22)

# ================================================================== the attic: gable wall, roof, round window
W1,W2,W3='#2349b4','#1d3f9f','#17338a'
s.rect(-2,-2,1604,1004,W3)
s.poly([(914,-60),(1700,700),(1700,1010),(140,1010),(140,700)],s.grad('#2c57c8','#2450bb','#1e44a8'))          # gable wall
for x in range(180,1660,64): s.line(x,-10,x,880,'#1b3d9c',5)
roofL=[(-10,-10),(880,-10),(140,712),(-10,712)]; roofR=[(948,-10),(1610,-10),(1610,712),(1690,712)]
for P,sg in ((roofL,-1),(roofR,1)):
    s.poly(P,'#19378f')
    for j in range(1,9):
        x0=914+sg*(34+j*96); s.line(x0,-10,x0+sg*730,-10+702,'#142d78',6)
for sg in (-1,1):                                    # the two big rafters, their edges lit by the window
    s.poly([(914+sg*2,-40),(914+sg*70,-40),(914+sg*870,740),(914+sg*800,740)],'#2f5fd6'); s.poly([(914+sg*40,-40),(914+sg*70,-40),(914+sg*870,740),(914+sg*840,740)],'#1c429f'); s.line(914+sg*4,-36,914+sg*802,740,'#ffb58a',6)
WX,WY,WR=914,300,206
for r,o in ((WR*1.75,.16),(WR*1.42,.22)): s.circle(WX,WY,r,'#ff9fa8',opacity=o)
s.circle(WX+7,WY+11,WR+24,NIGHT,opacity=.35); s.circle(WX,WY,WR+24,'#8a4a24'); s.circle(WX,WY,WR+20,'#e8a255'); s.circle(WX,WY,WR+4,'#a85a2c')
with clipped(f'<circle cx="{WX}" cy="{WY}" r="{WR}"/>'):
    s.rect(WX-WR,WY-WR,2*WR,2*WR,s.grad('#ff8f6b','#ffc06a','#ffe9a0','#fff6cf')); s.circle(WX+92,WY-52,66,'#fff3b8',opacity=.7); s.circle(WX+92,WY-52,42,'#fffbe0')
    for x,y,w,h_,q in ((WX-190,WY-128,190,20,'#ffb195'),(WX-140,WY-110,150,16,'#ffb195'),(WX+30,WY-158,130,16,'#ffa98f'),(WX+70,WY-142,130,14,'#ffa98f'),(WX+10,WY-30,200,18,'#ffe0b0'),(WX+60,WY-14,150,14,'#ffe0b0'),(WX-210,WY-20,150,16,'#ffd9a4'),(WX-170,WY-6,120,12,'#ffd9a4'),(WX-200,WY+70,400,20,'#fff3c8')): s.rect(x,y,w,h_,q,r=h_/2)
s.path(f'M{WX} {WY-WR}V{WY+WR}M{WX-WR} {WY}H{WX+WR}M{WX-146} {WY-146}L{WX+146} {WY+146}M{WX+146} {WY-146}L{WX-146} {WY+146}',stroke='#a85a2c',sw=14); s.path(f'M{WX-3} {WY-WR}V{WY+WR}M{WX-WR} {WY-3}H{WX+WR}M{WX-148} {WY-148}L{WX+144} {WY+144}M{WX+144} {WY-148}L{WX-148} {WY+144}',stroke='#e8a255',sw=8)
s.circle(WX,WY,58,'none',stroke='#a85a2c',sw=16); s.circle(WX-2,WY-2,58,'none',stroke='#e8a255',sw=9)
s.path(f'M{WX-WR-12} {WY-30}A{WR+14} {WR+14} 0 0 1 {WX-40} {WY-WR-10}',stroke='#ffd9a0',sw=7)
# floor, with the light of the window lying on it
s.rect(-2,846,1604,160,'#2a55c6'); s.rect(-2,846,1604,12,'#4a7af0')
for x in range(-600,2500,150): s.line(914+(x-914)*.62,858,914+(x-914)*1.05,1004,'#1d419f',6)
s.ellipse(906,960,330,96,fade('#ff9fa8',.55,.5))
# many more boards, fading into the shadow
def farboard(x,y,w,h,rot,seed,op=1):
    q=random.Random(seed)
    with s.at(x,y,1,rot):
        s.line(-w*.32,-h/2,-w*.32,-h/2-160,'#3a66d6',4); s.line(w*.32,-h/2,w*.32,-h/2-160,'#3a66d6',4)
        s.rect(-w/2+7,-h/2+9,w,h,'#0e2266',r=5,opacity=.6); s.rect(-w/2,-h/2,w,h,'#2a4fb8',r=5); s.rect(-w/2+8,-h/2+8,w-16,h-16,'#4d72cc',r=3); n=max(2,int(w/62))
        for i in range(n):
            for j in range(2):
                X=-w/2+w*(i+.5)/n+q.uniform(-5,5); Y=-h/4+j*h/2+q.uniform(-4,4)
                with s.at(X,Y,1,q.uniform(-9,9)): s.rect(-19,-20,38,42,'#b9ccff',r=3); s.rect(-15,-16,30,26,q.choice(('#6f94ec','#8aa9f4','#5f85e2','#93a8f0')),r=2)
for v in ((86,38,210,150,4,1),(330,66,200,140,-3,2),(560,44,170,150,5,3),(1190,40,170,140,-5,4),(1420,24,220,150,4,5)): farboard(*v)
s.path('M120 60Q230 130 330 80M390 50Q470 110 560 60M1240 40Q1330 90 1420 50',stroke='#7fa4ff',sw=3.5)
# the beam that carries it all
s.rect(-2,-2,1604,40,'#3a69dd'); s.rect(-2,26,1604,18,'#1c429f'); s.rect(-2,-2,1604,6,'#7fa4ff'); s.line(700,42,1130,42,'#ffb58a',5)

# ================================================================== boards and pictures
def rope(x,y0,x2,y1): s.path(f'M{x} {y0}L{x2} {y1}',stroke='#7a4020',sw=10); s.path(f'M{x} {y0}L{x2} {y1}',stroke='#e8b878',sw=6,dash='9 5',cap='butt')
rope(120,20,120,142); rope(590,20,590,190); rope(1236,20,1236,166); rope(1560,20,1560,116)
board(G,c.d); plate(G,392,'Garden',46)
board(F,'#ff5d5d'); plate(F,250,'Flowers',42)
rope(1232,556,1232,672); rope(1560,590,1560,692)
board(D,'#8b7cf6'); plate(D,262,'Dinner',42)

s.path(f'M{G.at(760,4)[0]:.1f} {G.at(760,4)[1]:.1f}L{G.at(760,756)[0]:.1f} {G.at(760,756)[1]:.1f}',stroke='#d8ffe9',sw=5); s.path(f'M{F.at(2,4)[0]:.1f} {F.at(2,4)[1]:.1f}L{F.at(2,466)[0]:.1f} {F.at(2,466)[1]:.1f}',stroke='#ffd9b8',sw=6)
def prints(P,k=1,col=RED,step=30):
    """red ink footprints along a smooth line"""
    pts=[]; n=60
    for i in range(len(P)-1):
        p0,p1,p2,p3=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
        for j in range(n): t=j/n; pts.append(tuple(.5*(2*p1[a]+(p2[a]-p0[a])*t+(2*p0[a]-5*p1[a]+4*p2[a]-p3[a])*t*t+(3*p1[a]-p0[a]-3*p2[a]+p3[a])*t**3) for a in (0,1)))
    acc=step*.5; side=1
    for (a,b_),(c_,d) in zip(pts,pts[1:]):
        L=math.hypot(c_-a,d-b_); acc+=L
        if acc>=step:
            acc=0; side=-side; an=math.degrees(math.atan2(d-b_,c_-a))
            with s.at(a+side*9*k*sin(rad(an)),b_-side*9*k*cos(rad(an)),k,an): s.path('M-2 -6C6 -9 15 -7 15 0S6 9 -2 6Z',col); s.path('M-6 -5.5H-9A5.5 5.5 0 0 0 -9 5.5H-6Z',col)
prints([(392,352),(424,372),(436,420),(462,464),(490,488)],step=29); prints([(172,558),(164,580),(166,604),(150,634)],step=29); prints([(598,512),(594,488),(578,466),(572,438)],step=27)
prints([(1338,474),(1374,494),(1414,486),(1440,452)],.95,step=29)
goldframe(G,214,246,'seedlings',-3,1.24); photo(G,592,506,'can',5,4,1.06); photo(G,590,176,'sunflower',3,-4,.90); photo(G,142,628,'ladybug',2,5,.90); photo(G,372,628,'tomato',1,-5,.88)
photo(F,136,262,'can',5,-4,.98,9); photo(F,352,196,'bee',2,5,.92); photo(F,506,318,'tulips',1,-5,.86,-44)
photo(D,152,212,'salad',0,3,1.08); photo(D,390,206,'pizza',0,-5,.96)

# ================================================================== string: thin ones join other copies, the thick red one is today's path
def string(P,col,w=5,sh=True):
    d=smooth(P); 
    if sh: s.raw('<g transform="translate(5 8)">'); s.path(d,stroke=NIGHT,sw=w,opacity=.25); s.raw('</g>')
    s.path(d,stroke=darken(col,.25),sw=w+2.5); s.path(d,stroke=col,sw=w)
pS,pL,pT=G.pt(590,176,-4,0,-96,.90),G.pt(142,628,5,0,-96,.90),G.pt(372,628,-5,0,-96,.88)
pB,pU=F.pt(352,196,5,0,-96,.92),F.pt(506,318,-5,0,-96,.86)
pP,pA=D.pt(390,206,-5,0,-96,.96),D.pt(152,212,3,0,-96,1.08)
string([pS,(522,170),(508,92)],'#ffd83d'); string([pL,(60,694),(-20,640)],'#ffffff'); string([pB,(1500,180),(1620,120)],'#ffd83d'); string([pP,(1550,760),(1620,704)],'#5ff0d0')
for (x,y),q in ((pS,'#ffd83d'),(pL,'#2f7bff'),(pT,'#ffd83d'),(pB,'#2f7bff'),(pU,'#ffd83d'),(pP,'#2f7bff'),(pA,'#ffd83d'),(G.pt(214,246,-3,0,-112,1.24),RED),(G.pt(592,506,4,0,-96,1.06),'#ffd83d'),(F.pt(136,262,-4,0,-96,.98),'#ffd83d')): pin(x,y,q)
pin(508,92,'#ffd83d',.7)
A0,A1=G.pt(592,506,4,88,-92,1.06),F.pt(136,262,-4,-94,118,.98)
CX,CY,CS=914,392,236; FYL=606
FL_,FR_=(862,FYL),(966,FYL-3)
def tight(d): s.raw('<g transform="translate(5 9)">'); s.path(d,stroke=NIGHT,sw=11,opacity=.28); s.raw('</g>'); s.path(d,stroke=REDd,sw=13); s.path(d,stroke=RED,sw=9); s.path(d,stroke=REDl,sw=3,dash='10 12',cap='butt')
tight(f'M{A0[0]:.1f} {A0[1]:.1f}Q{(A0[0]+FL_[0])/2:.1f} {(A0[1]+FL_[1])/2+16:.1f} {FL_[0]} {FL_[1]}L{FR_[0]} {FR_[1]}Q{(A1[0]+FR_[0])/2:.1f} {(A1[1]+FR_[1])/2+16:.1f} {A1[0]:.1f} {A1[1]:.1f}')
pin(*A0,RED,1.15); pin(*A1,RED,1.15)

# ================================================================== Chip on the string
BL='#2f7bff'; ARM=darken(BL,.12); k=CS/200
def shoe(x,y,rot=0,d=1):
    with s.at(x,y,k,rot,d<0): s.path('M-20 0a24 22 0 0 1 48 0Z',c.b); s.path('M-14 -8a18 16 0 0 1 14 -11',stroke='#fff0a8',sw=4); s.rect(-22,-3,52,8,darken(c.b,.3),r=4)
s.path(f'M{CX-42} {CY+108}C{CX-50} {CY+150} {FL_[0]-14} {FL_[1]-60} {FL_[0]-4} {FL_[1]-18}',stroke=darken(BL,.24),sw=17*k); s.path(f'M{CX+44} {CY+108}C{CX+66} {CY+140} {FR_[0]+4} {FR_[1]-60} {FR_[0]} {FR_[1]-18}',stroke=ARM,sw=17*k)
shoe(FL_[0]-4,FL_[1]-8,4); shoe(FR_[0]-2,FR_[1]-8,-6)
n=len(s.out); s.chip(CX,CY,CS,arms=False,color=BL,shoes=c.b,shadow=False,mood='joy',look=(-5,-6),rotate=3); del s.out[n+1:n+7]      # own legs instead of the standard ones
with s.at(CX,CY,k,3):                                 # conductor cap
    s.path('M-84 -102C-90 -128 -108 -150 -96 -166C-84 -184 84 -184 96 -166C108 -150 90 -128 84 -102Z','#ff5d5d'); s.path('M30 -178C70 -178 88 -174 96 -166C108 -150 90 -128 84 -102H40C62 -128 62 -156 30 -178Z','#c93a4f'); s.path('M-88 -156C-60 -170 -30 -173 0 -173',stroke='#ffb0a8',sw=6)
    s.path('M-86 -122Q0 -100 86 -122V-98Q0 -76 -86 -98Z','#122a78'); s.path('M-86 -118Q0 -96 86 -118',stroke='#ffd83d',sw=5); s.path('M-74 -96Q0 -72 74 -96Q92 -84 72 -78Q0 -56 -72 -78Q-92 -84 -74 -96Z','#0b1b57'); s.path('M-58 -84Q-20 -72 10 -72',stroke='#5f86ea',sw=5)
    s.raw('<g transform="translate(0 -130) rotate(-9)">'); s.rect(-25,-25,50,50,'#d9970f',r=13); s.rect(-25,-26,49,49,'#ffd83d',r=13); s.rect(-19,-20,37,37,'#ffffff',r=8); [s.circle(a,b,4.4,INK) for a,b in ((-9.5,-11),(8.5,-11),(-.5,-1.5),(-9.5,8),(8.5,8))]; s.raw('</g>')      # badge: a die face, since chance leads the way
# left arm: up, tossing the die. right arm: out, with the star stamp
HL,HR=(762,262),(1090,262)
s.arm(CX-112,CY+14,CX-190,CY+4,*HL,CS,BL); s.glove(*HL,CS)
def die(x,y,r,rot):
    with s.at(x,y,r/100,rot):
        s.poly([(0,-100),(88,-50),(0,0),(-88,-50)],'#ffffff'); s.poly([(-88,-50),(0,0),(0,100),(-88,50)],'#dbe4fb'); s.poly([(88,-50),(0,0),(0,100),(88,50)],'#a9bdf2'); s.path('M0 -100L88 -50L0 0L-88 -50ZM0 0V100M-88 -50V50L0 100L88 50V-50',stroke='#ffffff',sw=9)
        P=RED; s.ellipse(0,-50,19,11,P)
        for a,b in ((-62,-12),(-26,62),(-44,24)): s.raw(f'<ellipse cx="{a}" cy="{b}" rx="10" ry="14" fill="{INK}" transform="rotate(-18 {a} {b})"/>')
        for a,b in ((24,18),(64,-4),(24,68),(64,46),(44,32)): s.raw(f'<ellipse cx="{a}" cy="{b}" rx="9" ry="12.5" fill="{INK}" transform="rotate(18 {a} {b})"/>')
die(764,150,58,-14)
for a0,r in ((200,82),(330,82)):
    s.path(f'M{764+r*cos(rad(a0)):.1f} {150+r*sin(rad(a0)):.1f}A{r} {r} 0 0 1 {764+r*cos(rad(a0+34)):.1f} {150+r*sin(rad(a0+34)):.1f}',stroke='#ffffff',sw=7)
with s.at(HR[0],HR[1],1.0,10):                        # a stamp turned up to show its face: knob in the hand, neck, round foot, red rubber star
    M,Md,Ml='#19b892','#0e7f6c','#8ff5d4'
    s.path('M-13 0C-13 -34 -20 -52 -40 -62H40C20 -52 13 -34 13 0Z',M); s.path('M3 0C4 -34 10 -52 22 -62H40C20 -52 13 -34 13 0Z',Md); s.path('M-7 -8Q-7 -34 -14 -48',stroke=Ml,sw=5)
    s.ellipse(6,-104,62,59,NIGHT,opacity=.28); s.ellipse(0,-108,61,58,Md); s.ellipse(0,-116,61,57,M); s.path('M-52 -128A56 52 0 0 1 -14 -167',stroke=Ml,sw=6); s.ellipse(0,-116,49,46,'#fff4dc'); s.path('M46 -132A49 46 0 0 1 -30 -80Q30 -76 46 -132Z','#ead7b0')
    s.raw('<g transform="translate(3 -112) scale(2.35 2.2)">'); s.path(STAR,REDd,REDd,3); s.raw('</g><g transform="translate(0 -116) scale(2.35 2.2)">'); s.path(STAR,RED,RED,3); s.path('M-9 -4L-3.6 -5L-1.4 -10',stroke='#ffc2ba',sw=2.4); s.raw('</g>')
s.arm(CX+112,CY+30,CX+190,CY+20,*HR,CS,BL); s.glove(*HR,CS)

# ================================================================== an old trunk full of more pictures, and somebody who lives in it
for nm in ('seedlings','can','sunflower','ladybug','tomato','bee','tulips','pizza','soup'):
    with symbol('ph_'+nm): s.rect(-92,-98,200,236,NIGHT,r=8,opacity=.25); s.rect(-100,-108,200,236,'#ffffff',r=8); s.raw('<g transform="translate(0 -12)">'); use(nm,0,0); s.raw('</g>')
TX,TY=906,1000
s.ellipse(TX,TY+2,212,22,NIGHT,opacity=.35)
s.path(f'M{TX-168} {TY-104}L{TX-150} {TY-204}Q{TX-146} {TY-222} {TX-126} {TY-222}H{TX+126}Q{TX+146} {TY-222} {TX+150} {TY-204}L{TX+168} {TY-104}Z','#7d3a24'); s.path(f'M{TX-150} {TY-108}L{TX-134} {TY-196}Q{TX-131} {TY-207} {TX-118} {TY-207}H{TX+118}Q{TX+131} {TY-207} {TX+134} {TY-196}L{TX+150} {TY-108}Z','#ff8fb0')
with clipped(f'<path d="M{TX-150} {TY-108}L{TX-134} {TY-196}Q{TX-131} {TY-207} {TX-118} {TY-207}H{TX+118}Q{TX+131} {TY-207} {TX+134} {TY-196}L{TX+150} {TY-108}Z"/>'): s.dots(TX-150,TY-206,300,100,'#ffd0dc',step=30,r=5,opacity=1)
for nm,x,y,r_,k_ in (('tomato',-118,-128,-24,.36),('tulips',112,-132,20,.36),('bee',-66,-140,10,.36),('soup',64,-138,-12,.36),('sunflower',-140,-100,-40,.36),('pizza',142,-104,34,.36),('ladybug',-92,-104,14,.36),('can',92,-108,-8,.36)): use('ph_'+nm,TX+x,TY+y,k_,r_)
def cat(x,y,k):
    with s.at(x,y,k):
        A,B,W='#ff9b3d','#e0701c','#fff1dd'
        s.path('M-52 70C-58 20 -36 -4 0 -4S58 20 52 70Z',A); s.path('M20 0C46 6 58 26 52 70H26C34 44 32 18 20 0Z',B); s.path('M-24 70C-26 40 -14 26 0 26S26 40 24 70Z',W)
        for sx in (-1,1): s.path(f'M{sx*52} -34L{sx*56} -92Q{sx*54} -98 {sx*46} -94L{sx*10} -66Z',A if sx<0 else B); s.path(f'M{sx*46} -48L{sx*48} -80L{sx*24} -64Z','#ff9fb8')
        H='M-62 -28C-64 -62 -36 -78 0 -78S64 -62 62 -28C60 4 34 18 0 18S-60 4 -62 -28Z'; s.path(H,A)
        with clipped(H): s.path('M40 -84C64 -44 46 14 -24 22H76V-84Z',B,opacity=.7); s.ellipse(0,0,32,22,W); [s.path(f'M{a} -80V{b}',stroke=B,sw=8) for a,b in ((-15,-58),(0,-52),(15,-58))]; s.path('M-68 -26H-48M-66 -12H-50M68 -26H48M66 -12H50',stroke=B,sw=7)
        for sx in (-1,1): s.ellipse(sx*25,-30,14,17,'#ffffff'); s.ellipse(sx*25+2,-36,9,11,INK); s.circle(sx*25-1,-40,3.6,'#ffffff'); s.path(f'M{sx*24} -4L{sx*72} -12M{sx*24} 3L{sx*72} 6',stroke='#ffffff',sw=3.6)
        s.path('M-8 -13H8Q6 -4 0 -4T-8 -13Z','#e8467a'); s.path('M0 -4V3M-12 2Q-6 11 0 3Q6 11 12 2',stroke='#7a2f1a',sw=4)
cat(TX+4,TY-140,.86)
for nm,x,y,r_ in (('seedlings',-40,-92,-16),('ladybug',40,-90,12)): use('ph_'+nm,TX+x,TY+y,.36,r_)
s.rect(TX-176,TY-104,352,120,'#a8522f',r=10); s.rect(TX+92,TY-104,84,120,'#8a3f26',r=10); s.rect(TX-184,TY-112,368,30,'#c96a3c',r=8); s.rect(TX-184,TY-112,368,9,'#f0a070',r=4)
for x in (-118,82): s.rect(TX+x,TY-112,36,130,'#e8a255'); s.rect(TX+x+26,TY-112,10,130,'#c4711f'); s.circle(TX+x+18,TY-97,5,'#7a4020')
s.rect(TX-28,TY-100,56,48,'#ffd83d',r=8); s.rect(TX+12,TY-100,16,48,'#e79a17',r=6); s.circle(TX,TY-80,7,INK); s.path(f'M{TX} {TY-80}V{TY-64}',stroke=INK,sw=6)

def flatphoto(x,y,nm,sk,k=.62):
    s.raw(f'<g transform="matrix({k} {k*.06:.3f} {k*sk:.3f} {k*.46:.3f} {x} {y})">'); use('ph_'+nm,0,0); s.raw('</g>')
flatphoto(300,962,'bee',-.5); flatphoto(462,934,'tulips',.35,.56)
s.path('M640 978C690 996 700 962 742 976',stroke=REDd,sw=9); s.path('M640 978C690 996 700 962 742 976',stroke=RED,sw=6)
s.ellipse(612,984,54,10,NIGHT,opacity=.35); s.circle(606,942,44,RED)
with clipped('<circle cx="606" cy="942" r="44"/>'): s.path('M652 890C660 960 620 990 560 978V1000H660Z',REDd); s.path('M566 960Q590 914 640 906M572 976Q604 926 650 926M592 986Q620 946 654 948M566 936Q584 910 612 900',stroke=REDl,sw=5); s.path('M560 924Q600 930 632 984M572 910Q618 918 650 966',stroke=REDd,sw=5)

# ================================================================== words
with G.flat(214,246,-3,1.24): s.rect(-61,84,126,46,NIGHT,r=8,opacity=.3); s.rect(-64,80,128,46,'#fff0a8',r=9); s.rect(-60,84,120,38,TAG,r=6); s.label(0,103,'Start',size=33,color='#ffffff',weight=800)
def ptag(x,y,lines,fill,tip,col,size=36):
    """a tag with a small point toward the thing it names"""
    w=max(text_w(l,size,700) for l in lines)+46; h=size*1.16*len(lines)+size*.52; r=min(h/2,30); a=math.atan2(tip[1]-y,tip[0]-x); bx=max(x-w/2+r,min(x+w/2-r,tip[0])); u=(-sin(a)*15,cos(a)*15)
    P=[(bx+u[0],y+u[1]),tip,(bx-u[0],y-u[1])]; s.poly([(p+4,q+7) for p,q in P],NIGHT,opacity=.28); s.rect(x-w/2+3,y-h/2+7,w,h,NIGHT,r=r,opacity=.28); s.poly(P,fill,fill,5); s.rect(x-w/2,y-h/2,w,h,fill,r=r); s.label(x,y,'\n'.join(lines),size=size,color=col)
ptag(566,776,['Most visits'],TAG,(560,726),'#ffffff',35); ptag(956,716,['Looks alike,','no visits'],'#ffffff',(1172,796),INK)
s.save('/home/user/sky-book/art/yale-ying-2.svg')
