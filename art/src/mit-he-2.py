import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import numpy as np
# Finding things one by one, dot by dot: every teddy on the shelf has the same name, but its own box and its own color, and the
# color stops exactly at the outline. The boxes are measured from the drawing: they touch the visible part of every bear.
s=Scene('mit-he-2','raspberry',title='Every teddy gets its own box and its own color',
  desc='A prize booth at a fair, at dusk. Four big overlapping teddy bears, orange, blue, pink and teal, each have their own thin frame and the name tag teddy, and a child in yellow has a frame with the tag person. Chip, on a stool, paints the teal bear dot by dot with a wide brush. Its other half is still brown, and no color crosses an outline.')
c=s.c; INK='#2a0a3a'; R=random.Random(4)
cos,sin,rad=math.cos,math.sin,math.radians

# ================================================================== helpers
def glow(col,o0,mid=.5):
    """a radial glow that fades out"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o0*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
@contextlib.contextmanager
def clipped(shape):
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def ell(cx,cy,rx,ry,rot=0):
    """an ellipse as a path"""
    a=rad(rot); p=lambda u,v:f'{f1(cx+u*cos(a)-v*sin(a))} {f1(cy+u*sin(a)+v*cos(a))}'
    return f'M{p(-rx,0)}A{f1(rx)} {f1(ry)} {f1(rot)} 0 1 {p(rx,0)}A{f1(rx)} {f1(ry)} {f1(rot)} 0 1 {p(-rx,0)}Z'
def tint(q): return dict(base=q,dark=darken(q,.24),light=lighten(q,.5),mid=darken(q,.12),deep=darken(q,.78),hl=lighten(q,.55),line=darken(q,.34),bow=darken(q,.36))
BROWN=dict(base='#c07a40',dark='#94552d',light='#f2cf9c',mid='#a9672f',deep='#3a1626',hl='#e6ad74',line='#8a4d28',bow='#e0344a')

# ================================================================== a stuffed bear, sitting, 490 tall
BODY=(0,-150,122,134,0); FEET=((-100,-62,64,64,0),(100,-62,64,64,0)); HEAD=(0,-350,136,116,0); EARS=((-100,-440,48,48,0),(100,-440,48,48,0))
ARM={'down':(126,-178,40,88,-30),'up':(150,-292,39,92,38),'hip':(128,-190,40,84,-14),'belly':(92,-168,39,80,52)}
def limb(k,sg): e=ARM[k]; return (sg*e[0],e[1],e[2],e[3],sg*e[4])
def part(e,C,sh=.14):
    """a stuffed part, lit from the top left"""
    cx,cy,rx,ry,rot=e; d=ell(*e); s.path(d,C['dark'],stroke=C['dark'],sw=5)
    with clipped(d): s.path(ell(cx-rx*sh-1,cy-ry*sh-1,rx*1.01,ry*1.01,rot),C['base'])
def paws(C):
    for sg,f in ((-1,FEET[0]),(1,FEET[1])):
        x,y=f[0]+2*sg,f[1]; part(f,C,.12); s.path(ell(x,y+3,44,46),C['light']); s.path(ell(x,y+3,36,38),stroke=mix(C['light'],C['base'],.7),sw=4,dash='9 7',cap='butt')
        s.path(ell(x,y+14,17,14),C['mid']); [s.circle(x+a,y-10+b,6.5,C['mid']) for a,b in ((-17,4),(0,-4),(17,4))]
def torso(C):
    b=ell(0,-138,80,96); part(BODY,C,.11); s.path(b,C['light'])
    with clipped(b): s.path(ell(34,-96,86,104),mix(C['light'],C['base'],.35)); s.path(ell(-10,-150,80,96),C['light'])
    with clipped(ell(*BODY)): s.path(ell(8,-318,150,112),C['dark'],opacity=.55)
    s.path('M0 -206Q5 -130 0 -52',stroke=mix(C['light'],C['base'],.75),sw=5,dash='12 9',cap='butt')
def head(C,tilt,face,look=(0,0)):
    s.raw(f'<g transform="rotate({tilt} 0 -250)">')
    for e in EARS: sg=1 if e[0]>0 else -1; part(e,C,.15); s.path(ell(e[0]-3*sg,e[1]+4,28,28),C['light']); s.path(ell(e[0]-3*sg+4,e[1]+9,25,25),mix(C['light'],C['base'],.45))
    part(HEAD,C,.1); m=ell(0,-318,62,50); s.path('M0 -464Q3 -440 0 -412',stroke=C['line'],sw=5,dash='9 7',cap='butt'); s.path('M-112 -372C-108 -404 -90 -426 -64 -440',stroke=C['hl'],sw=11); s.path(m,C['light'])
    with clipped(m): s.path(ell(28,-296,62,50),mix(C['light'],C['base'],.35)); s.path(ell(-10,-326,64,52),C['light'])
    s.path('M-24 -346C-24 -358 24 -358 24 -346C24 -332 8 -322 0 -322S-24 -332 -24 -346Z',C['deep']); s.path('M-14 -349q8 -5 16 -3',stroke=C['hl'],sw=5); s.path('M0 -322V-308',stroke=C['deep'],sw=6)
    if face in ('smile','wink'): s.path('M-26 -308Q-14 -290 0 -306Q14 -290 26 -308',stroke=C['deep'],sw=6.5)
    else: s.path('M-28 -308H28Q26 -274 0 -274T-28 -308Z',C['deep']); s.path('M-16 -284q16 -12 32 0q-6 9 -16 9t-16 -9Z','#ff8fa0' if C is BROWN else C['light'])
    for sg in (-1,1):
        x=sg*58
        if face=='giggle' or (face=='wink' and sg>0): s.path(f'M{x-18} -364Q{x} -388 {x+18} -364',stroke=C['deep'],sw=8.5)
        else: a,b=x+look[0],-372+look[1]; s.path(ell(a,b,15,18),C['deep']); s.circle(a-5,b-7,5.5,'#ffffff'); s.circle(a+5,b+7,2.6,'#ffffff')
        s.path(ell(sg*92,-334,18,12),'#e0644f' if C is BROWN else C['mid'],opacity=.75); s.path(f'M{x-14} {-404-(4 if sg>0 else 0)}q14 -9 28 0',stroke=C['line'],sw=6)
    s.raw('</g>')
def bow(C):
    q=C['bow']; s.path('M0 -248C-18 -276 -58 -286 -64 -268V-228C-58 -212 -18 -222 0 -248Z',q); s.path('M0 -248C18 -276 58 -286 64 -268V-228C58 -212 18 -222 0 -248Z',darken(q,.14)); s.rect(-15,-264,30,32,darken(q,.28),r=9); s.path('M-52 -262Q-40 -254 -30 -252',stroke=lighten(q,.4),sw=5)
class Bear:
    def __init__(b,x,y,k,rot,q,la,ra,tilt,face,look=(0,0),badge=None): b.__dict__.update(badge=badge,x=x,y=y,k=k,rot=rot,C=tint(q),q=q,la=la,ra=ra,tilt=tilt,face=face,look=look)
    def arms(b): return [limb(b.la,-1),limb(b.ra,1)]
    def draw(b,C=None):
        C=C or b.C
        with s.at(b.x,b.y,b.k,b.rot):
            torso(C); paws(C)
            [part(e,C,.13) for e in b.arms()]
            head(C,b.tilt,b.face,b.look); bow(C)
            if b.badge=='heart': s.path('M0 -160C-10 -182 -42 -176 -38 -150C-35 -130 -10 -118 0 -106C10 -118 35 -130 38 -150C42 -176 10 -182 0 -160Z',C['mid']); s.path('M-27 -152C-27 -160 -21 -165 -15 -165',stroke=C['light'],sw=6)
            if b.badge=='star': s.poly([(-2+(42 if j%2==0 else 18)*sin(rad(36*j)),-138-(42 if j%2==0 else 18)*cos(rad(36*j))) for j in range(10)],C['mid'],C['mid'],8); s.path('M-14 -160L-24 -146',stroke=C['light'],sw=6)
    def mask(b):
        """the bear's silhouette on a grid of canvas points"""
        X,Y=GX-b.x,GY-b.y; a=rad(-b.rot); u,v=(X*cos(a)-Y*sin(a))/b.k,(X*sin(a)+Y*cos(a))/b.k; m=np.zeros(GX.shape,bool)
        def add(e,t=0):
            nonlocal m
            p,q=u,v
            if t: h=rad(-t); p,q=u*cos(h)-(v+250)*sin(h),u*sin(h)+(v+250)*cos(h)-250
            h=rad(-e[4]); p,q=p-e[0],q-e[1]; p,q=p*cos(h)-q*sin(h),p*sin(h)+q*cos(h); m|=(p/(e[2]+2.5))**2+(q/(e[3]+2.5))**2<=1
        [add(e) for e in (BODY,)+FEET+tuple(b.arms())]; [add(e,b.tilt) for e in (HEAD,)+EARS]
        return m
GX,GY=np.meshgrid(np.arange(0,1600,2),np.arange(0,1000,2))
ORANGE,BLUE,ROSE,TEAL,SUN='#ff8f3a','#5b8bff','#ff6fb2','#35d3c3','#ffd93b'
A=Bear(214,826,1.0,-2,ORANGE,'down','down',-6,'wink',badge='star')
B=Bear(480,776,1.13,0,BLUE,'belly','belly',4,'laugh')
C_=Bear(780,818,.98,-3,ROSE,'down','down',-6,'smile',(4,2),badge='heart')
D=Bear(1052,828,1.07,1,TEAL,'down','down',-4,'giggle')
mA,mB,mC,mD=A.mask(),B.mask(),C_.mask(),D.mask()
vis=dict(D=mD,C=mC&~mD,A=mA,B=mB&~mA&~mC&~mD)
def box(m): ys,xs=np.where(m); return (int(xs.min())*2,int(ys.min())*2,int(xs.max())*2+2,int(ys.max())*2+2)
BOX={k:box(v) for k,v in vis.items()}; print(BOX)

# ================================================================== dusk over the fair
s.rect(-2,-2,1604,1004,s.grad('#2f0f5c','#6d1874','#c42a78','#ff6f86','#ffa86e','#ffd08a'))
def star(x,y,z,q='#ffffff',op=None):
    e=z*.12; s.path(f'M{f1(x)} {f1(y-z)}Q{f1(x+e)} {f1(y-e)} {f1(x+z)} {f1(y)}Q{f1(x+e)} {f1(y+e)} {f1(x)} {f1(y+z)}Q{f1(x-e)} {f1(y+e)} {f1(x-z)} {f1(y)}Q{f1(x-e)} {f1(y-e)} {f1(x)} {f1(y-z)}Z',q,opacity=op)
for x,y,z in ((1392,30,7),(1440,64,5),(1566,26,8),(1586,120,5),(1500,20,5),(1372,96,5)): star(x,y,z,'#ffe9b8')
def wheel(x,y,r,n=12,off=8):
    q,q2='#ff9cc0','#8e2272'
    for sx in (-1,1): s.line(x,y,x+sx*r*.62,846,q2,20)
    s.circle(x,y,r,'none',stroke=q2,sw=20); s.circle(x,y,r*.8,'none',stroke=q2,sw=9)
    d=''.join(f'M{f1(x+r*.14*cos(rad(a)))} {f1(y+r*.14*sin(rad(a)))}L{f1(x+r*cos(rad(a)))} {f1(y+r*sin(rad(a)))}' for a in range(off,360+off,360//n)); s.path(d,stroke=q2,sw=9)
    s.circle(x,y,r,'none',stroke=q,sw=6); s.circle(x,y,r*.8,'none',stroke=q,sw=4)
    for j in range(n*3):
        a=rad(off+j*120/n); s.circle(x+r*cos(a),y+r*sin(a),9,'#ffe28a',opacity=.35); s.circle(x+r*cos(a),y+r*sin(a),4.6,'#fff3c0')
    for j in range(n):
        a=rad(off+j*360/n); gx,gy=x+r*cos(a),y+r*sin(a)+22; g=('#35d3c3','#ffb02e','#5b8bff','#ff6fb2','#fff0f2','#8fe04a')[j%6]
        s.path(f'M{f1(gx-24)} {f1(gy)}H{f1(gx+24)}V{f1(gy+12)}Q{f1(gx+22)} {f1(gy+28)} {f1(gx)} {f1(gy+28)}T{f1(gx-24)} {f1(gy+12)}Z',darken(g,.12)); s.path(f'M{f1(gx-28)} {f1(gy)}Q{f1(gx)} {f1(gy-36)} {f1(gx+28)} {f1(gy)}Z',lighten(g,.25)); s.circle(gx,gy-20,5,q)
    s.circle(x,y,r*.14,q2); s.circle(x,y,r*.1,q); s.circle(x,y,r*.045,'#fff3c0')
wheel(1494,300,240)
s.hills(846,'#a02a74',amp=14,n=5,seed=2,edge=False)
def tent(x,y,w,h,q1,q2):
    n=6; e=h*.45
    for i in range(n):
        a0,a1=x-w/2+w*i/n,x-w/2+w*(i+1)/n; b0,b1=x-w*.42+w*.84*i/n,x-w*.42+w*.84*(i+1)/n; q=q1 if i%2 else q2
        s.poly([(x,y-h),(b0,y-h+e),(b1,y-h+e)],q); s.poly([(b0,y-h+e),(b1,y-h+e),(a1,y),(a0,y)],darken(q,.14)); s.path(f'M{f1(b0)} {f1(y-h+e-2)}H{f1(b1)}v8a{f1((b1-b0)/2)} 9 0 0 1 {f1(b0-b1)} 0Z',q2 if i%2 else q1)
    s.poly([(x,y-h-26),(x+22,y-h-18),(x,y-h-10)],'#ffd93b'); s.line(x,y-h+2,x,y-h-26,'#5a1a5e',4)
tent(1556,872,150,130,'#fff0f2','#ff5f7a'); tent(1330,868,110,96,'#ffd08a','#8a3fd0')
s.rect(-2,862,1604,142,s.grad('#e0567f','#c83f7c'))
for x,y,w in ((1356,896,74),(1480,904,120),(1590,890,60),(1430,940,90),(1560,956,110),(1340,980,60)): s.rect(x-w/2,y,w,7,'#ff9d9a',r=3.5,opacity=.55)

# ================================================================== the booth
WX=1264                              # the right post
s.rect(-2,-2,WX+4,830,s.grad('#2f0c4a','#43134f','#55185f'))
for j in range(8):
    for i in range(15):
        if 30+i*84+(42 if j%2 else 0)<WX-56: star(30+i*84+(42 if j%2 else 0),190+j*88,13,'#5a2470')
s.poly([(WX,40),(WX-46,80),(WX-46,798),(WX,840)],'#6a2370'); s.rect(-2,90,WX+4,64,NIGHT,opacity=.3)
def shadow(b,w,o=0): s.ellipse(b.x+12+o,b.y-6,w*b.k,15,NIGHT,opacity=.3)
for b in (A,B,C_,D):                # shadows on the back wall, never on a neighbor
    with s.at(b.x+20,b.y+4,b.k,b.rot,opacity=.4):
        s.path(ell(*BODY),NIGHT); s.raw(f'<g transform="rotate({b.tilt} 0 -250)">'); [s.path(ell(*e),NIGHT) for e in (HEAD,)+EARS]; s.raw('</g>')
        if b is not B: [s.path(ell(*e),NIGHT) for e in b.arms()]
# a step at the back of the shelf: the blue bear sits on it, behind the others
s.rect(-2,760,1192,20,'#e6a861'); s.rect(-2,760,1192,5,'#f7c98a'); s.rect(-2,780,1192,18,'#b0632c')          # it ends behind the last bear
s.rect(-2,796,WX+4,34,'#ffc777'); s.rect(-2,796,WX+4,6,'#ffe0a8')
s.ellipse(B.x+10,771,184,8,NIGHT,opacity=.34)
for b,w in ((A,190),(C_,190),(D,200)): shadow(b,w)
B.draw(); A.draw(); C_.draw()

# ================================================================== the last bear, half done: dot by dot, never over the outline
D.draw(BROWN)
g=21; x0,y0,x1,y1=BOX['D']; gx0,gy0=x0-3,y0-3
def front(y): return 1078+24*sin(y/47)+14*sin(y/19+1)
cells=[]; dots_yes=''; dots_no=''
for j in range(int((y1-gy0)/g)+1):
    for i in range(int((x1-gx0)/g)+1):
        cx,cy=gx0+(i+.5)*g,gy0+(j+.5)*g; ahead=cx-front(cy)
        if ahead<0 or (ahead<g*2.6 and R.random()<.42-ahead/g*.14): cells.append((gx0+i*g,gy0+j*g)); continue
        on=mD[min(499,int(cy/2)),min(799,int(cx/2))]; r=(6.4 if on else 5.2)*(1-ahead/(g*8.5))
        if r<1.5: continue
        d=f'<circle cx="{f1(cx)}" cy="{f1(cy)}" r="{f1(r)}"/>'
        if not (x0+6<cx<x1-6 and y0+6<cy<y1-6): continue
        if on: dots_yes+=d
        else: dots_no+=d
P=''.join(f'M{f1(a)} {f1(b)}h{g+.4}v{g+.4}h{-g-.4}Z' for a,b in cells)
s.raw(f'<g fill="#b884d6">{dots_no}</g><g fill="{lighten(TEAL,.25)}">{dots_yes}</g>')
with clipped(P): D.draw()

# ================================================================== counter, posts, awning, lights
s.rect(-2,826,WX+30,30,'#e8893c'); s.rect(-2,826,WX+30,8,'#ffc777'); s.rect(-2,856,WX+30,100,s.grad('#5340c8','#3a2799')); s.rect(-2,856,WX+30,12,'#2c1b80')
for k in range(21):                 # bunting along the counter
    x=2+k*60; q=('#ffb02e','#ff4f8f','#35d3c3','#fff0f2')[k%4]; s.path(f'M{x+3} 866H{x+57}L{x+30} 916Z',q); s.path(f'M{x+30} 866H{x+57}L{x+30} 916Z',darken(q,.16))
s.path('M2 865'+''.join('q30 8 60 0' for _ in range(21)),stroke='#ffe0a8',sw=5)
s.rect(-2,950,WX+34,12,'#2c1b80')
s.rect(WX,60,44,902,'#ffe9d2')
with clipped(f'<rect x="{WX}" y="60" width="44" height="902"/>'):
    for k in range(10): s.poly([(WX-4,130+k*94),(WX+50,90+k*94),(WX+50,134+k*94),(WX-4,174+k*94)],'#ff4f8f')
    s.rect(WX+29,60,16,902,'#8a2a6e',opacity=.28)
n=14
for i in range(n):
    x0_,x1_=-20+i*100,80+i*100; q='#ff4f8f' if i%2 else '#fff0f2'; u=lambda x:660+(x-660)*.9
    s.path(f'M{f1(u(x0_))} -4H{f1(u(x1_))}L{x1_} 84V92a50 34 0 0 1 -100 0V84Z',q); s.path(f'M{x0_} 84H{x1_}V92a50 34 0 0 1 -100 0Z',darken(q,.13))
for i in range(n+1):
    x=-20+i*100; s.circle(x,122,36,glow('#ffe28a',.85)); s.rect(x-6,98,12,12,'#5a2a6a',r=3); s.circle(x,120,11,'#ffe45c'); s.circle(x-3,116,4,'#ffffff')

# ================================================================== paint pots, one color each
def pot(x,y,w,q,brush=None,paw=True):
    """a pot of paint standing on y"""
    h=w*.86; e=w*.13; s.ellipse(x+w*.08,y,w*.56,e*.9,NIGHT,opacity=.28)
    if brush is not None:
        with s.at(x+w*.1,y-h-e*.2,w/130,brush): s.rect(-8,-104,16,110,'#ffb02e',r=8); s.rect(2,-104,6,110,'#e08a1c',r=3); s.rect(-13,-26,26,24,'#e9e2ff'); s.rect(4,-26,9,24,'#b9aee6')
    s.path(f'M{f1(x-w*.5)} {f1(y-h)}L{f1(x-w*.43)} {f1(y-e)}Q{f1(x)} {f1(y+e)} {f1(x+w*.43)} {f1(y-e)}L{f1(x+w*.5)} {f1(y-h)}Z','#f1ecff'); s.path(f'M{f1(x+w*.18)} {f1(y-h)}L{f1(x+w*.16)} {f1(y-e*.1)}Q{f1(x+w*.34)} {f1(y-e*.3)} {f1(x+w*.43)} {f1(y-e)}L{f1(x+w*.5)} {f1(y-h)}Z','#c3b8ec')
    s.ellipse(x,y-h,w*.5,e,'#ffffff'); s.ellipse(x,y-h,w*.44,e*.76,q); s.path(f'M{f1(x-w*.3)} {f1(y-h-e*.3)}Q{f1(x-w*.1)} {f1(y-h-e*.62)} {f1(x+w*.12)} {f1(y-h-e*.5)}',stroke=lighten(q,.55),sw=w*.035)
    s.path(f'M{f1(x-w*.44)} {f1(y-h+e*.2)}Q{f1(x-w*.42)} {f1(y-h+e*2.6)} {f1(x-w*.35)} {f1(y-h+e*2.4)}T{f1(x-w*.27)} {f1(y-h+e*1.3)}Q{f1(x-w*.2)} {f1(y-h+e*.9)} {f1(x-w*.17)} {f1(y-h+e*1.7)}T{f1(x-w*.06)} {f1(y-h+e*1.6)}Q{f1(x-w*.02)} {f1(y-h+e*.9)} {f1(x+w*.02)} {f1(y-h+e*.8)}Q{f1(x-w*.25)} {f1(y-h+e*.8)} {f1(x-w*.44)} {f1(y-h+e*.1)}Z',q)
    if paw:
        X,Y,z=x-w*.06,y-h*.4,w/112; s.ellipse(X,Y+8*z,15*z,12*z,q); [s.circle(X+a*z,Y+b*z,5.6*z,q) for a,b in ((-15,-6),(0,-12),(15,-6))]

# ================================================================== a child, looking up
SK,SKd,HR,HRl,DR,DD,SH='#ffebaa','#f0c95f','#a9690a','#d69a33','#ffc21f','#dd9a10','#fff6d6'
KID=(-103,-337,120.5,3)               # the outline of the child, measured
def kid(x,y,k):
    s.ellipse(x+4*k,y+3*k,74*k,11*k,NIGHT,opacity=.28)
    with s.at(x,y,k):
        s.path('M-24 -146Q-66 -132 -62 -98',stroke='#f3dc9a',sw=20); s.circle(-61,-92,12,SKd)
        s.path('M-36 -124H34L38 -24H8L2 -78L-8 -24H-40Z',DR); s.path('M10 -124H34L38 -24H8L4 -60Z',DD); s.path('M-41 -34H-7V-24H-41ZM7 -34H39V-24H7Z','#fff3c4')
        for v,q in ((-26,'#8a5607'),(21,'#744604')): s.path(f'M{v-15} -25h29q30 5 30 22a4 4 0 0 1 -4 4h-55a4 4 0 0 1 -4 -4V-21Z',q); s.rect(v-16,-6,60,7,'#fff3c4',r=3)
        s.path('M-34 -170Q0 -186 32 -170L36 -112H-38Z',SH); s.path('M14 -178Q26 -176 32 -170L36 -112H12Z','#f3dc9a')
        s.path('M-24 -148H24V-112H-32Z',DR); s.path('M8 -148H24L34 -112H8Z',DD); s.path('M-22 -172L-18 -146M22 -174L19 -146',stroke=DR,sw=10,cap='butt'); s.circle(-18,-142,5.5,'#fff3c4'); s.circle(19,-142,5.5,'#fff3c4'); s.path('M-6 -136H8V-124Q1 -118 -6 -124Z',DD)
        s.raw('<g transform="rotate(-15 0 -180)">')
        for a,b_,r in ((-46,-292,27),(28,-306,25)): s.circle(a+3,b_+4,r,darken(HR,.25)); s.circle(a,b_,r,HR); s.path(f'M{a-r*.6} {b_-r*.15}a{r*.65} {r*.65} 0 0 1 {r*.5} {-r*.5}',stroke=HRl,sw=6)
        s.path('M-62 -236C-66 -286 -34 -304 2 -304C38 -304 64 -282 64 -240C64 -200 36 -178 4 -178C-32 -178 -58 -196 -62 -236Z',SK)
        with clipped('<path d="M-62 -236C-66 -286 -34 -304 2 -304C38 -304 64 -282 64 -240C64 -200 36 -178 4 -178C-32 -178 -58 -196 -62 -236Z"/>'): s.path('M-70 -190C-30 -190 40 -190 72 -230V-160H-70Z',SKd,opacity=.8)
        s.path('M-66 -222C-76 -292 -34 -316 4 -315C44 -314 70 -288 66 -252C54 -262 50 -270 46 -278C30 -268 2 -266 -12 -270C-14 -254 -24 -246 -34 -240C-36 -222 -44 -212 -54 -208C-62 -210 -65 -216 -66 -222Z',HR); s.path('M-44 -276Q-32 -298 -8 -301',stroke=HRl,sw=8)
        s.circle(-36,-228,12,SK); s.path('M-40 -232q8 0 6 9',stroke=SKd,sw=4)
        for ex,rx,ry in ((14,8.5,12),(45,7,11)): s.ellipse(ex,-240,rx,ry,'#4a2a00'); s.circle(ex-2,-245,3.2,'#ffffff')
        s.path('M4 -260q9 -8 19 -3M40 -263q8 -4 14 2',stroke=HR,sw=5); s.path('M31 -228q6 3 9 -1',stroke='#d9a43a',sw=5); s.path('M14 -216Q32 -212 48 -219Q46 -196 31 -196Q17 -197 14 -216Z','#7a3a05'); s.path('M22 -202q9 -7 17 -1q-4 6 -8 6t-9 -5Z','#ffb95a'); s.ellipse(0,-218,10,7,'#ffc463')
        s.raw('</g>')
        s.path('M26 -164Q62 -168 88 -214',stroke=SH,sw=22); s.path('M74 -190L90 -217',stroke=SK,sw=17,cap='butt'); s.circle(94,-222,13,SK); s.path('M98 -230L113 -252',stroke=SK,sw=10); s.path('M86 -222a9 9 0 0 1 9 -9',stroke=SKd,sw=4)
KX,KY,KK=478,984,1.03

# ================================================================== boxes and names
def frame(b,q):
    x0,y0,x1,y1=b; s.rect(x0+2,y0+3,x1-x0,y1-y0,'none',r=5,stroke=INK,sw=9,opacity=.4); s.rect(x0,y0,x1-x0,y1-y0,'none',r=5,stroke=lighten(q,.3),sw=7)
def name(b,q,t,side='l',dy=0):
    x0,y0,x1,y1=b; w=text_w(t,40,800)+38; X=x0-3.5 if side=='l' else x1+3.5-w; s.rect(X+4,y0-47+dy,w,52,INK,r=10,opacity=.35); s.rect(X,y0-51+dy,w,54,q,r=10); s.rect(X+8,y0-46+dy,w-16,6,lighten(q,.45),r=3); s.label(X+w/2,y0-23+dy,t,size=40,color=INK,weight=800)
for k,q in (('B',BLUE),('A',ORANGE),('C',ROSE),('D',TEAL)): frame(BOX[k],q)
name(BOX['B'],BLUE,'teddy'); name(BOX['A'],ORANGE,'teddy'); name(BOX['C'],ROSE,'teddy','r'); name(BOX['D'],TEAL,'teddy','r')
pot(96,990,112,ORANGE,-16); pot(292,984,106,BLUE,14); pot(676,986,104,SUN,12,False); pot(836,990,112,ROSE,-12)
s.circle(670,946,17,SUN); s.circle(664,942,2.6,INK); s.circle(676,942,2.6,INK); s.path('M662 950q8 7 16 0',stroke=INK,sw=3)
BOX['kid']=(KX+KID[0]*KK,KY+KID[1]*KK,KX+KID[2]*KK,KY+KID[3]*KK)
kid(KX,KY,KK); frame(BOX['kid'],SUN); name(BOX['kid'],SUN,'person')
pot(1150,992,176,TEAL,None,False); s.label(1142,934,'mask',size=46,color=INK,weight=800)

# ================================================================== Chip, painting
CX,CY,CS,LEAN=1462,556,232,-7; K=CS/200; COL='#8fe04a'; ARM=darken(COL,.12)
loc=lambda x,y:(CX+K*(x*cos(rad(LEAN))-y*sin(rad(LEAN))),CY+K*(x*sin(rad(LEAN))+y*cos(rad(LEAN))))
s.ellipse(1470,992,130,14,NIGHT,opacity=.3)
for a,b,w,q in ((1412,1392,16,'#b5713a'),(1522,1546,16,'#b5713a')): s.line(a,756,b,985,q,w)
for y in (812,868,924): u=(y-752)/236; s.line(1392-34*u+6,y,1540+36*u-6,y,'#d98f4a',15); s.line(1392-34*u+6,y-3,1540+36*u-6,y-3,'#ffcf8f',7)
for a,b in ((1388,1352),(1546,1584)): s.line(a,752,b,988,'#d98f4a',22); s.line(a-4,752,b-4,986,'#ffcf8f',12)
s.rect(1366,744,204,26,'#d98f4a',r=8); s.rect(1366,740,204,18,'#ffdba6',r=8); s.ellipse(1468,745,78,7,NIGHT,opacity=.25)
for hx,fx in ((-38,1420),(38,1512)):
    a,b=loc(hx,94); s.path(f'M{f1(a)} {f1(b)}Q{f1((a+fx)/2)} {f1(b+30)} {fx} 734',stroke=ARM,sw=17*K)
    with s.at(fx,741,K): s.path('M20 0a24 22 0 0 0 -48 0Z','#ff4f8f'); s.rect(-30,-3,52,8,darken('#ff4f8f',.3),r=4)
T=(1084,652); E=(1300,600); BA=math.degrees(math.atan2(E[1]-T[1],E[0]-T[0])); bp=lambda d,o=0:(T[0]+d*cos(rad(BA))-o*sin(rad(BA)),T[1]+d*sin(rad(BA))+o*cos(rad(BA)))
def reach(sh,h,bend): s.path(f'M{f1(sh[0])} {f1(sh[1])}Q{f1((sh[0]+h[0])/2+bend[0])} {f1((sh[1]+h[1])/2+bend[1])} {f1(h[0])} {f1(h[1])}',stroke=ARM,sw=17*K)
reach(loc(-88,-4),bp(134),(-4,-44))
n=len(s.out); s.chip(CX,CY,CS,mood='happy',color=COL,rotate=LEAN,shadow=False,arms=False,look=(-6,2)); seg=s.out[n+7:]; g0=s.out[n]; del s.out[n:]; s.out.append(g0); s.out+= [e for e in seg if 'M-18 18q18 20 36 0' not in e]
with s.at(CX,CY,K,LEAN):            # tongue out: careful work. And a painter's hat folded from a newspaper
    s.path('M-20 27q-2 14 8 13q8 -4 4 -14Z','#ff7f9d'); s.path('M-24 24Q-6 34 12 22',stroke=NIGHT,sw=6); s.path('M-42 -42q12 -9 26 -2M14 -44q12 -6 24 3',stroke=NIGHT,sw=5)
    s.path('M-84 -112L-4 -208L88 -112Z','#ffffff'); s.path('M-4 -208L88 -112H26Z','#d9d1f2'); s.path('M-4 -208L6 -120',stroke='#c3b8ec',sw=4); s.path('M-118 -86Q0 -106 118 -86L94 -134Q0 -152 -94 -134Z','#f6f2ff'); s.path('M40 -144Q70 -141 94 -134L118 -86Q88 -92 62 -94Z','#d9d1f2')
    for y,x0,x1 in ((-124,-78,-8),(-124,6,70),(-109,-88,30),(-109,44,84)): s.path(f'M{x0} {y+abs(x0)*.06}Q{(x0+x1)/2} {y-3} {x1} {y+abs(x1)*.06}',stroke='#a79bd0',sw=5)
    for a,b,r in ((-62,-120,9),(-46,-128,5),(70,-104,7)): s.circle(a,b,r,TEAL)
# the brush
with s.at(*T,1,BA):
    s.path('M94 -13C126 -13 140 -22 170 -20C204 -18 222 -11 222 0S204 18 170 20C140 22 126 13 94 13Z','#4c6bff'); s.path('M94 4C140 6 180 12 220 4C216 14 200 18 170 20C140 22 126 13 94 13Z','#3248cf'); s.path('M140 -13Q166 -15 190 -10',stroke='#a9b8ff',sw=6); s.circle(207,0,5,'#2a0a3a')
    s.path('M-6 -50Q-14 0 -4 50Q30 54 66 48V-48Q30 -56 -6 -50Z','#ffdf9e'); s.path('M-6 -50Q-14 0 -4 50Q24 54 44 51Q36 34 46 20T40 -8T46 -30T40 -52Q14 -54 -6 -50Z',TEAL); s.path('M-4 50Q30 54 66 48V26Q30 34 -9 26Z',NIGHT,opacity=.18); [s.path(f'M4 {y}H34',stroke=lighten(TEAL,.4),sw=4) for y in (-32,-10,14)]
    s.rect(64,-50,34,100,'#efeaff',r=5); s.rect(64,18,34,32,'#b9aee6',r=5); [s.circle(81,y,4,'#8d7fd6') for y in (-32,0,32)]
reach(loc(-104,36),bp(180),(6,28))
for d in (134,180): s.glove(*bp(d),CS)
s.save('/home/user/sky-book/art/mit-he-2.svg')
