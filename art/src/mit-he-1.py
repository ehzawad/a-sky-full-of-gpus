import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# Residual learning as an ant nest: every room (three layers, three ants) works out one small change, while a slide carries the
# untouched photo past the room. Below the room the two are added, and the same thing repeats all the way down.
s=Scene('mit-he-1','raspberry',title='An ant nest full of shortcuts',
  desc='A cutaway of a deep ant nest. Chip, in a miner\'s helmet, whizzes down a bright slide with a photo of a cat, past a glowing room where three ants sew one small pink patch. Below the room the patch is sewn onto the photo, and the same room and slide repeat, smaller and smaller, until at the far end a speech bubble says: cat!')
c=s.c; R=random.Random(7); INK=c.ink
cos,sin,rad=math.cos,math.sin,math.radians

# ================================================================== helpers
def smooth(P,closed=False,k=1.0):
    """a smooth path through points (Catmull-Rom turned into Bezier curves)"""
    n=len(P); g=(lambda i:P[i%n]) if closed else (lambda i:P[max(0,min(n-1,i))]); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        d+=f'C{f1(p1[0]+(p2[0]-p0[0])*k/6)} {f1(p1[1]+(p2[1]-p0[1])*k/6)} {f1(p2[0]-(p3[0]-p1[0])*k/6)} {f1(p2[1]-(p3[1]-p1[1])*k/6)} {f1(p2[0])} {f1(p2[1])}'
    return d+('Z' if closed else '')
def glow(col,o0,mid=.5):
    """a radial glow that fades out"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o0*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
@contextlib.contextmanager
def clipped(shape):
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
@contextlib.contextmanager
def symbol(name):
    """collect what is drawn inside into <defs>, to be placed again and again with use()"""
    keep=s.out; s.out=[]; yield; s.defs.append(f'<g id="mh1{name}">{"".join(s.out)}</g>'); s.out=keep
def use(name,x,y,k=1,rot=0,flip=False):
    s.raw(f'<use href="#mh1{name}" transform="translate({f1(x)} {f1(y)})'+(f' rotate({f1(rot)})' if rot else '')+f' scale({-k if flip else k:.3f} {k:.3f})"/>')

V,VD,VL,VF='#6234b5','#432180','#9f78ee','#7c50d2'      # ant violet: body, shadow, light, face
VN=mix(V,VL,.25); PINK,PINKd,PINKl='#ff3f86','#cf1d60','#ffb0cd'; AMB='#ffb02e'; EYE='#2a0f4d'
TEAL,AQUA='#17b3ae','#6ff5e2'

# ================================================================== the photo of the cat (200 wide), the patch, tools
with symbol('cat'):
    s.rect(-92,-88,200,210,NIGHT,r=12,opacity=.28); s.rect(-100,-100,200,210,'#ffffff',r=11); s.path('M100 60V99a11 11 0 0 1 -11 11H-60C20 104 80 96 100 60Z','#dfd6f5')
    with clipped('<rect x="-86" y="-86" width="172" height="164" rx="5"/>'):
        s.rect(-86,-86,172,164,'#63c4ff'); s.circle(-10,-6,84,'#8fd8ff'); s.path('M-90 62Q-40 40 10 58T90 50V90H-90Z','#7fdc6c')
        s.path('M-50 90C-54 52 -34 34 0 34S54 52 50 90Z','#ff9b3d'); s.path('M14 36C44 40 54 56 50 90H22C30 70 28 50 14 36Z','#e87620'); s.path('M-22 90C-26 60 -14 48 0 48S26 60 22 90Z','#fff1dd')
        for sx in (-1,1):
            s.path(f'M{sx*58} -14L{sx*56} -66Q{sx*54} -74 {sx*46} -69L{sx*12} -44Z','#ff9b3d' if sx<0 else '#e87620'); s.path(f'M{sx*49} -24L{sx*49} -56L{sx*25} -40Z','#ff8fa8')
        H='M-64 0C-66 -34 -38 -50 0 -50S66 -34 64 0C62 32 34 48 0 48S-62 32 -64 0Z'; s.path(H,'#ff9b3d')
        with clipped(H): s.path('M36 -60C66 -20 52 40 -26 52H80V-60Z','#ee7f26'); s.ellipse(0,30,34,24,'#fff1dd'); [s.path(f'M{x} -54V{y}',stroke='#cf5f14',sw=8) for x,y in ((-14,-30),(0,-24),(14,-30))]; s.path('M-68 4H-48M-66 18H-50M68 4H48M66 18H50',stroke='#cf5f14',sw=7)
        for sx in (-1,1): s.ellipse(sx*27,-4,14,16,'#ffffff'); s.ellipse(sx*27,-3,12,14,'#2fbf6b'); s.ellipse(sx*27,-3,6,12,EYE); s.circle(sx*27-4,-9,4,'#ffffff'); s.path(f'M{sx*24} 22L{sx*74} 14M{sx*24} 29L{sx*74} 33',stroke='#ffffff',sw=3.5)
        s.path('M-8 14H8Q6 23 0 23T-8 14Z','#ff5f8a'); s.path('M0 22V29M-13 28Q-6 38 0 29Q6 38 13 28',stroke='#7a2f1a',sw=4)
        s.path('M-86 -30L-30 -86H-6L-86 -6Z','#ffffff',opacity=.22)
PATCH='M-46 -50Q0 -45 46 -50Q51 -49 50 -44Q45 0 50 45Q51 51 45 50Q0 45 -45 50Q-51 51 -50 45Q-45 0 -50 -44Q-51 -50 -46 -50Z'
with symbol('patch'):               # 100 wide: the small change
    with s.at(5,6): s.path(PATCH,NIGHT,opacity=.25)
    s.path(PATCH,PINK)
    with clipped(PATCH):
        s.path('M52 -30C40 20 10 44 -52 40V60H60Z',PINKd,opacity=.55)
        for i in range(4):
            for j in range(4): s.circle(-36+i*24+(12 if j%2 else 0),-36+j*24,5.6,PINKl)
    s.path('M-38 -39Q0 -35 36 -39M39 -36Q35 0 39 35M35 39Q0 35 -36 39M-39 35Q-35 0 -39 -36',stroke='#ffffff',sw=5.5,dash='11 8',cap='butt')
def needle(x,y,ang,L=110,k=1):
    """a sewing needle; x,y = its tip, ang = direction from the tip to the eye"""
    with s.at(x,y,k,ang): s.path(f'M0 0L{L-28} -5.5Q{L} -9 {L} 0T{L-28} 5.5Z','#f3f5ff'); s.path(f'M0 0L{L-28} 5.5Q{L} 9 {L} 0Z','#a9b2dd'); s.ellipse(L-15,0,9,2.6,'#5a4a8a')

# ================================================================== the ants
def eye(x,y,rx,ry,px,py,pr=None):
    pr=pr or rx*.64; s.ellipse(x,y,rx,ry,'#ffffff'); s.ellipse(x+px,y+py,pr,pr*1.18,EYE); s.circle(x+px-pr*.32,y+py-pr*.48,pr*.36,'#ffffff')
def boot(x,y,col):
    s.path(f'M{x-13} {y-24}h24v9q20 2 22 15h-46Z',col); s.path(f'M{x-14} {y-4}h48v3a4 4 0 0 1 -4 4h-40a4 4 0 0 1 -4 -4Z',darken(col,.4)); s.rect(x-15,y-27,28,8,lighten(col,.45),r=4)
ABD='M0 -64C36 -64 53 -30 49 8C45 46 22 74 0 74S-45 46 -49 8C-53 -30 -36 -64 0 -64Z'
def abdomen(x,y,rot,k=1,a=V,b=VD,l=VL):
    with s.at(x,y,k,rot):
        s.path(ABD,a)
        with clipped(ABD): s.path('M14 -70C70 -40 66 36 -6 84H80V-70Z',b); [s.path(f'M-60 {yy-8}Q0 {yy+16} 60 {yy-8}',stroke=b,sw=6) for yy in (-22,10,40)]
        if l: s.path('M-32 -20C-32 -37 -22 -48 -9 -50',stroke=l,sw=8)
def arm(d,hx,hy,near=True,w=12):
    s.path(d,stroke=VN if near else VD,sw=w); s.circle(hx,hy,w*.98,VL if near else V)
HEAD='M-58 -4C-60 -46 -28 -60 4 -58C40 -56 62 -34 62 -2C62 28 40 48 8 48C-28 48 -56 30 -58 -4Z'
def head_side(look=(5,6),mouth='smile'):
    for d,q,(a,b) in (('M-14 -50C-26 -74 -22 -92 2 -98',VD,(5,-98)),('M14 -52C10 -80 26 -96 52 -92',V,(56,-91))): s.path(d,stroke=q,sw=8); s.circle(a,b,8.5,AMB)
    s.path(HEAD,V)
    with clipped(HEAD): s.path('M50 -60C64 -20 40 36 -40 50H70V-60Z',VD); s.ellipse(34,26,46,30,VF)
    s.path('M-42 -14C-42 -34 -28 -45 -12 -47',stroke=VL,sw=9); eye(14,-12,17,21,*look); eye(47,-13,11,18,look[0]*.7,look[1],8.5)
    s.ellipse(6,21,9,6,'#ff7fae',opacity=.9)
    if mouth=='smile': s.path('M26 22Q38 34 54 22',stroke=EYE,sw=5.5)
    else: s.path('M23 18H55Q53 39 38 39T23 18Z','#7a1f4a'); s.path('M30 33q8 -7 17 0q-3 6 -9 6t-8 -6Z','#ff8fa8')
def ant_side(x,k=1,flip=False,look=(5,6),boots='#38d6c4',mouth='smile',wear=None,tilt=0,far=(),near=(),shade=True):
    """an ant seen from the side, feet at 0,0, facing right (flip: left). far, near = arms (path, hand x, hand y): two legs and four arms, because ants have six limbs"""
    with s.at(x,0,k,0,flip):
        if shade: s.ellipse(-12,3,96,11,NIGHT,opacity=.24)
        s.path('M14 -84Q44 -56 36 -20',stroke=VD,sw=13); boot(36,0,darken(boots,.25))
        for n in far: arm(*n,near=False)
        abdomen(-58,-80,34); s.circle(-14,-106,13,VD); s.path('M2 -86Q16 -54 -8 -20',stroke=V,sw=13); boot(-10,0,boots)
        s.path('M-22 -120C-24 -150 0 -160 18 -154C42 -146 44 -112 30 -92C18 -76 -8 -80 -16 -94Z',V); s.path('M18 -154C42 -146 44 -112 30 -92C24 -84 14 -80 6 -81C26 -100 30 -130 18 -154Z',VD)
        if wear=='tape': [s.path(d,stroke=q,sw=w,dash=da,cap='butt') for d in ('M-14 -152Q10 -128 36 -148','M32 -148Q40 -118 28 -88') for q,w,da in (('#ffd23f',12,None),('#a8590e',5,'2.5 7'))]
        if wear=='scarf': s.path('M-18 -152Q8 -132 36 -150Q38 -138 28 -132L36 -104L16 -112L6 -128Q-12 -132 -18 -152Z','#38d6c4'); s.path('M6 -128L16 -112L36 -104L28 -132Z','#1ba596')
        with s.at(24,-200,1,tilt):
            head_side(look,mouth)
            if wear=='scarf':
                s.path('M-57 -14C-54 -46 -26 -60 4 -58C28 -56 46 -46 55 -30C30 -42 -18 -40 -57 -14Z','#38d6c4'); s.path('M-54 -18L-88 -30L-79 -6L-94 12L-53 -4Z','#1ba596'); [s.circle(a,b,4.4,'#ffffff') for a,b in ((-34,-37),(-11,-48),(14,-50),(36,-43))]
        for n in near: arm(*n)
def ant_front(x,y,k=1):
    """an ant seen from the front, in round glasses; y = height of the feet"""
    with s.at(x,y,k):
        abdomen(36,-72,-30,.92,VD,darken(VD,.35),None); s.ellipse(0,-112,34,46,V); s.path('M8 -158C44 -150 42 -74 6 -66C26 -92 26 -130 8 -158Z',VD)
        with s.at(0,-200):
            for sx in (-1,1): s.path(f'M{sx*20} -50C{sx*22} -78 {sx*42} -92 {sx*66} -80',stroke=V if sx<0 else VD,sw=8); s.circle(sx*70,-78,8.5,AMB)
            H='M-64 -4C-66 -44 -34 -58 0 -58C34 -58 66 -44 64 -4C62 30 34 48 0 48C-34 48 -62 30 -64 -4Z'; s.path(H,V)
            with clipped(H): s.path('M40 -70C66 -20 40 40 -30 52H80V-70Z',VD); s.ellipse(0,30,46,28,VF)
            s.path('M-48 -16C-48 -35 -32 -46 -14 -48',stroke=VL,sw=9)
            for sx in (-1,1): eye(sx*25,-10,18,20,0,8); s.circle(sx*25,-10,25,'none',stroke=AMB,sw=7)
            s.line(-3,-13,3,-13,AMB,7); s.ellipse(-46,20,9,6,'#ff7fae',opacity=.9); s.ellipse(46,20,9,6,'#ff7fae',opacity=.9)
            s.path('M2 27q2 13 10 10q6 -4 1 -12Z','#ff7f9d'); s.path('M-12 24Q0 33 14 23',stroke=EYE,sw=5.5)

# ================================================================== props of the workshop
def spool(x,y,w,h,col,rot=0):
    """a reel of thread standing on y"""
    with s.at(x,y,1,rot):
        s.rect(-w*.38,-h*.86,w*.76,h*.74,col); s.rect(w*.14,-h*.86,w*.24,h*.74,darken(col,.28))
        for j in range(5): s.path(f'M{f1(-w*.38)} {f1(-h*(.78-j*.13))}L{f1(w*.38)} {f1(-h*(.83-j*.13))}',stroke=lighten(col,.35) if j%2 else darken(col,.16),sw=max(2,h*.03),cap='butt')
        for yy in (-h,-h*.16): s.rect(-w/2,yy,w,h*.16,'#e9a552',r=h*.05); s.rect(-w/2,yy,w,h*.06,'#ffd79a',r=h*.03)
def button(x,y,r,col,rot=0):
    s.circle(x+r*.1,y+r*.13,r,darken(col,.4)); s.circle(x,y,r,col); s.circle(x,y,r*.74,darken(col,.14)); s.circle(x-r*.02,y-r*.03,r*.68,lighten(col,.12))
    for a in (45,135,225,315): s.circle(x+r*.25*cos(rad(a+rot)),y+r*.25*sin(rad(a+rot)),r*.11,darken(col,.55))
    s.path(f'M{f1(x-r*.82)} {f1(y-r*.22)}A{f1(r*.85)} {f1(r*.85)} 0 0 1 {f1(x-r*.3)} {f1(y-r*.8)}',stroke=lighten(col,.6),sw=r*.09)
def scissors(x,y,ang,k=1,col=AMB):
    """small scissors; x,y = pivot, the blades point along ang"""
    with s.at(x,y,k,ang):
        for sy in (1,-1):
            with s.at(0,0,1,sy*13): s.path(f'M-6 {-5*sy}L62 {-1*sy}Q58 {8*sy} -6 {6*sy}Z','#f3f5ff' if sy<0 else '#b9c0e6')
            with s.at(0,0,1,-sy*17): s.line(-4,0,-26,0,darken(col,.12),8); s.circle(-42,0,15,'none',stroke=col if sy<0 else darken(col,.16),sw=8)
        s.circle(0,0,5,'#6b75b5')

# the bench with three ants, floor at 0: the same drawing is used in every room of the nest
with symbol('bench'):
    s.ellipse(0,4,215,13,NIGHT,opacity=.2)
    ant_front(0,-53,1)
    for sx in (-1,1): s.path(f'M{sx*26} -176Q{sx*104} -158 {sx*47} -212',stroke=VN,sw=12)
    s.rect(-178,-128,356,24,'#ffe9c2',r=7); s.rect(-178,-112,356,10,'#e8b878',r=5)
    s.path('M-164 -104H164V-8a10 10 0 0 1 -10 10H-154a10 10 0 0 1 -10 -10Z','#4c6bff'); s.path('M126 -104H164V-8a10 10 0 0 1 -10 10H102Z','#3550d8'); s.rect(-164,-104,328,9,'#2f45b8'); s.path('M-152 -20V-78a8 8 0 0 1 8 -8H-96',stroke='#8ea2ff',sw=6)
    use('patch',0,-170,.9)
    for sx in (-1,1): s.circle(sx*46,-211,12,VL)
    spool(-128,-127,38,46,PINK); s.path('M-118 -166C-96 -190 -176 -168 -148 -193',stroke=PINK,sw=4.5)
    s.path('M43 -152Q70 -140 88 -160',stroke='#ffffff',sw=4.5); needle(-38,-170,194,112); scissors(106,-176,168,.95)
    ant_side(-262,near=(('M0 -116Q40 -92 78 -132',80,-134),('M8 -134Q56 -128 100 -184',104,-190)),far=(('M14 -108Q54 -78 86 -108',89,-111),('M18 -136Q66 -110 106 -148',110,-150)),wear='tape',look=(6,3))
    ant_side(262,flip=True,near=(('M0 -116Q40 -92 78 -132',80,-134),('M8 -134Q58 -134 110 -180',115,-184)),far=(('M14 -108Q54 -78 86 -108',89,-111),('M18 -136Q66 -106 108 -134',112,-137)),wear='scarf',mouth='open',boots=PINK,look=(6,4))

# ================================================================== sky, grass and the heap of earth around the way in
def star(x,y,z,q='#ffffff',op=None):
    e=z*.12; s.path(f'M{f1(x)} {f1(y-z)}Q{f1(x+e)} {f1(y-e)} {f1(x+z)} {f1(y)}Q{f1(x+e)} {f1(y+e)} {f1(x)} {f1(y+z)}Q{f1(x-e)} {f1(y+e)} {f1(x-z)} {f1(y)}Q{f1(x-e)} {f1(y-e)} {f1(x)} {f1(y-z)}Z',q,opacity=op)
s.rect(-2,-2,1604,124,s.grad('#ff5c97','#ff9fae','#ffd3a3'))
s.circle(1376,72,100,'#fff3b0',opacity=.28); s.circle(1376,72,74,'#fff3b0',opacity=.4); s.circle(1376,72,50,'#ffdf5a')
for x,y,w in ((820,56,150),(1160,44,130),(1548,52,170),(58,46,110)): s.cloud(x,y,w,'#fff0ee')
s.path('M560 100Q700 58 860 84T1180 76T1604 70V130H560Z','#ff86a4')
Rm=random.Random(3)
s.ellipse(250,25,62,10,'#5e124f')
s.path('M34 100C96 96 128 56 172 30Q184 22 197 24V110H303V24Q318 22 330 32C372 56 410 96 478 102V122H34Z','#a83468'); s.path('M303 24Q318 22 330 32C372 56 410 96 478 102V122H303Z','#7e1f58')
for _ in range(74):                 # crumbs on the heap
    sd=Rm.random()<.5; u=Rm.random(); x,top=(44+u*140,98-68*u**1.15) if sd else (318+u*150,28+68*u**.85); z=Rm.uniform(4,10); y=top+Rm.uniform(-1,1)**2*30+z*.4
    q=Rm.choice(['#c4487a','#8a2259','#b43a6e','#d9608c'] if sd else ['#9a2a61','#6d1a52','#a83368','#8a2259']); s.ellipse(x,y,z,z*.84,q); s.ellipse(x-z*.25,y-z*.3,z*.42,z*.28,lighten(q,.28))
GR=[(-20,94),(120,92),(330,96),(470,98),(640,90),(820,82),(1010,88),(1200,82),(1400,88),(1640,80)]
gy=lambda x: next(a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]) for a,b in zip(GR,GR[1:]) if a[0]<=x<=b[0])
grass=smooth(GR); s.path(grass+'V126H-20Z','#38ab6b')
d=['','','']                        # blades of grass
for k in range(330):
    x=k*4.95+Rm.uniform(-3,3)
    if 176<x<318: continue
    y=gy(x)+Rm.uniform(2,20); h=Rm.uniform(12,27); l=Rm.uniform(-8,8); d[k%3]+=f'M{f1(x-3)} {f1(y)}Q{f1(x+l*.2-1)} {f1(y-h*.6)} {f1(x+l)} {f1(y-h)}Q{f1(x+l*.2+2)} {f1(y-h*.5)} {f1(x+3)} {f1(y)}Z'
for q,e in zip(('#2b9a62','#58cc76','#8be68c'),d): s.path(e,q)
def daisy(x,h,r,q,mid=AMB):
    y=gy(x)+8-h; s.path(f'M{x} {f1(y+h)}Q{x+3} {f1(y+h*.5)} {x} {f1(y)}',stroke='#1f7f52',sw=4)
    for j in range(8): a=rad(j*45+10); s.circle(x+r*.62*cos(a),y+r*.62*sin(a),r*.36,q)
    s.circle(x,y,r*.38,mid)
def tulip(x,h,z,q):
    y=gy(x)+8-h; s.path(f'M{x} {f1(y+h)}V{f1(y)}',stroke='#1f7f52',sw=4.5); s.path(f'M{x} {f1(y+h)}q{z*.9} {-z*.3} {z} {-z*1.3}q{-z*.9} {z*.2} {-z} {z*1.3}Z','#2b9a62')
    s.path(f'M{x-z*.6} {f1(y-z)}L{x-z*.25} {f1(y-z*.55)}L{x} {f1(y-z*1.15)}L{x+z*.25} {f1(y-z*.55)}L{x+z*.6} {f1(y-z)}Q{x+z*.75} {f1(y+z*.3)} {x} {f1(y+z*.35)}Q{x-z*.75} {f1(y+z*.3)} {x-z*.6} {f1(y-z)}Z',q); s.path(f'M{x} {f1(y-z*1.15)}L{x+z*.25} {f1(y-z*.55)}L{x+z*.6} {f1(y-z)}Q{x+z*.75} {f1(y+z*.3)} {x} {f1(y+z*.35)}Z',darken(q,.18))
def toadstool(x,k):
    y=gy(x)+10; s.path(f'M{x-7*k} {f1(y)}Q{x-4*k} {f1(y-14*k)} {x-6*k} {f1(y-24*k)}H{x+6*k}Q{x+4*k} {f1(y-14*k)} {x+7*k} {f1(y)}Z','#ffeede'); s.path(f'M{x-22*k} {f1(y-22*k)}C{x-22*k} {f1(y-50*k)} {x+22*k} {f1(y-50*k)} {x+22*k} {f1(y-22*k)}Z','#f0324b'); s.path(f'M{x+6*k} {f1(y-42*k)}C{x+20*k} {f1(y-38*k)} {x+22*k} {f1(y-30*k)} {x+22*k} {f1(y-22*k)}H{x+8*k}Z','#c21d46')
    for a,b,r in ((-11,-30,4),(1,-37,4.4),(11,-28,3.4)): s.circle(x+a*k,y+b*k,r*k,'#ffffff')
tulip(26,34,19,AMB); daisy(690,42,20,'#ffffff'); tulip(738,36,20,'#ff3f86'); daisy(778,30,15,'#ffe08a','#ff7a3d'); toadstool(936,1.15); toadstool(972,.8); tulip(1052,38,20,AMB); daisy(1094,30,16,'#ffffff'); daisy(1236,40,19,'#c9a6ff'); tulip(1282,32,18,'#ff3f86'); daisy(1478,38,19,'#ffffff'); toadstool(1524,1); tulip(1568,36,20,AMB)
# the sign at the way in
s.rect(500,66,18,46,'#7a3f22',r=3); s.rect(511,66,7,46,'#5a2a1c',r=3)
s.path('M372 54L418 18H628a9 9 0 0 1 9 9V81a9 9 0 0 1 -9 9H418Z','#8a4a26'); s.path('M366 48L412 12H622a9 9 0 0 1 9 9V75a9 9 0 0 1 -9 9H412Z','#ffc46b'); s.path('M384 47L417 22H470M610 74H560',stroke='#ffe3ab',sw=5); s.circle(616,26,4,'#a8602c'); s.circle(616,70,4,'#a8602c')

# ================================================================== the earth: layers that run together far away
VP=(96,968)
s.path('M-2 112'+''.join(f'q{w/2} {h} {w} 0' for w,h in ((60,14),(80,20),(70,12),(90,18),(80,14),(60,20),(100,16),(80,12),(90,20),(70,14),(110,18),(80,12),(90,18),(80,14),(100,20),(70,12),(90,18),(80,14),(130,16)))+'V1004H-2Z','#84205c')
LY=((150,340,'#6f1654'),(300,486,'#5e124f'),(455,614,'#520f4a'),(600,722,'#5e124f'),(735,802,'#731755'),(842,870,'#8d1d5a'),(926,926,'#ab2760'),(990,965,'#cc3a68'))
for yr,ym,q in LY:
    y0=f1(VP[1]-(1000-yr)*.12); s.path(f'M-2 {y0}Q760 {ym} 1602 {yr}V1004H-2Z',q); s.path(f'M-2 {y0}Q760 {ym} 1602 {yr}',stroke=lighten(q,.09),sw=5)
def stone(x,y,r,q,rot=0):
    with s.at(x,y,r/20,rot): s.path('M-19 4C-22 -8 -12 -17 0 -16C13 -17 21 -8 19 3C18 13 8 16 -2 15C-12 16 -17 12 -19 4Z',q); s.path('M19 3C18 13 8 16 -2 15C-9 16 -14 14 -17 9C-2 12 10 4 14 -11C18 -8 20 -3 19 3Z',darken(q,.3)); s.path('M-12 -4C-11 -9 -7 -12 -2 -12',stroke=lighten(q,.3),sw=4)
S1,S2,S3='#9c3b73','#84306a','#b75284'
for x,y,r,q,a in ((520,336,15,S1,10),(556,330,9,S3,0),(588,352,17,S2,-14),(586,474,16,S1,8),(556,436,9,S3,0),(640,506,11,S2,0),(740,506,16,S1,12),(772,516,8,S3,0),(880,500,11,S2,0),(1190,500,13,S1,0),(1560,512,20,S1,-10),(1586,548,11,S3,0),(1524,540,9,S2,0),(28,214,17,S1,0),(60,252,9,S3,0),(22,420,13,S2,0),(26,560,18,S1,14),(56,598,9,S3,0),(70,694,20,S2,-8),(122,726,12,S1,0),(610,752,14,S1,0),(650,736,8,S3,0),(1010,772,18,S2,10),(1050,790,10,S3,0),(1110,770,12,S1,0),(1450,768,11,S1,0),(1400,790,8,S3,0)): stone(x,y,r,q,a)
with s.at(540,392,1.1,-12):         # an old snail shell in the earth
    s.circle(3,4,34,'#4a0d45'); s.circle(0,0,34,'#e9a0b8'); s.path('M30 -16A34 34 0 1 1 -28 19C-6 34 34 20 30 -16Z','#c4688f'); s.path('M31 6C28 30 -12 34 -20 8C-26 -14 6 -28 14 -6C18 8 -4 14 -5 1',stroke='#8a2f66',sw=6); s.path('M-22 -14A27 27 0 0 1 -6 -26',stroke='#ffd3df',sw=5)
def worm(x,y,k=1):
    with s.at(x,y,k):
        s.ellipse(-62,18,34,12,'#3a0838',opacity=.6); s.ellipse(66,20,30,11,'#3a0838',opacity=.6)
        s.path('M-62 16C-62 -40 -20 -46 -8 -8S34 30 44 -14C50 -40 70 -44 82 -34',stroke='#d9577f',sw=27); s.path('M-63 14C-63 -42 -21 -48 -9 -10S33 27 43 -16C49 -41 70 -46 82 -36',stroke='#ff94ab',sw=21)
        for a,b,r in ((-60,-14,80),(-42,-36,30),(-18,-26,-40),(-4,4,-60),(18,16,10),(38,2,70)): 
            with s.at(a,b,1,r): s.line(0,-9,0,9,'#e06a8c',4)
        s.circle(86,-37,19,'#ff94ab'); eye(82,-43,6,7.5,1.5,1); eye(96,-42,5.5,7,1.5,1); s.path('M83 -30q7 7 14 0',stroke=EYE,sw=4); s.ellipse(75,-32,5,3.5,'#ff5f8f',opacity=.8)
worm(806,778,.92)

# ================================================================== the nest: cavities
FLOOR=[(196,24),(180,110),(116,225),(66,360),(84,500),(184,610),(344,674),(540,696),(760,692),(930,680)]
CEIL=[(930,560),(780,560),(622,526),(512,452),(460,365),(440,280),(404,190),(346,128),(312,84),(304,24)]
cav=smooth(FLOOR)+'L'+smooth(CEIL)[1:]+'Z'
corr=smooth([(392,176),(500,190),(640,204)])+'L'+smooth([(640,294),(520,286),(436,298)])[1:]+'Z'
room=smooth([(600,300),(604,222),(660,160),(800,130),(1030,119),(1250,122),(1430,143),(1530,195),(1566,300),(1550,410),(1492,458),(1200,467),(900,467),(690,464),(616,420)],True)
chute=smooth([(1000,450),(998,560)])+'L'+smooth([(1082,560),(1080,450)])[1:]+'Z'
junc=smooth([(890,616),(918,548),(1040,524),(1162,548),(1190,616),(1162,686),(1040,708),(918,686)],True)
SH=[(cav,'#0a4c60',s.grad('#58d8d0','#17a3a8','#0f8593','#0c7284')),(corr,'#b8623f',s.grad('#19a0a5','#dfe0a0','#ffb56b',angle=0)),(room,'#d8693f',s.rgrad('#fff3c8','#ffd592','#ffab68',cx=.5,cy=.4,r=.72)),(chute,'#c65a50',s.grad('#ffae69','#f08aa0','#7a6cf0')),(junc,'#2a2590',s.grad('#0c7284','#4f86ea','#93b2ff','#7f94ff',angle=0))]
RIM='#d2406f'
# generic module for the deeper rooms: from one plus to the next, 100 wide
RM='M19 0C16 -20 28 -29 50 -29C72 -29 84 -20 81 0C80 9 72 11 50 11C28 11 20 9 19 0Z'
SL='M-6 0C-1 36 24 45 50 45C76 45 101 36 106 0L93 -2C87 17 71 24 50 24C29 24 13 17 7 -2Z'
with symbol('mod'):
    s.path('M0 0H100',stroke=RIM,sw=16); s.path(SL+RM,RIM,stroke=RIM,sw=5); s.path('M0 0H100',stroke='#ffb56b',sw=11); s.path(SL,'#0f8593')
    s.path('M-2 4C5 34 26 42 50 42C74 42 95 34 102 4',stroke=AQUA,sw=5); s.path(RM,'#e07a4a')
    with clipped(RM): s.raw('<g transform="translate(1 1.6)">'); s.path(RM,s.rgrad('#fff3c8','#ffd592','#ffab68',cx=.5,cy=.45,r=.7)); s.raw('</g>')
    use('bench',50,9.2,.0765)
SPOT=((62,-66),(-60,58),(66,40),(-66,-60),(8,-74),(4,70),(-74,4),(74,-12))      # where the patches go on the photo, one more after every room
def photo(x,y,k,rot,n):
    s.raw(f'<g transform="translate({f1(x)} {f1(y)}) rotate({f1(rot)}) scale({k:.3f})">'); use('cat',0,0,1)
    for j in range(min(n,len(SPOT))): use('patch',*SPOT[j],.5,(8,-10,14,-6,4,-12,10,-4)[j])
    s.raw('</g>')
def mod(x0,y0,x1,y1,n=0,t=.5):
    a=math.degrees(math.atan2(y1-y0,x1-x0)); L=math.hypot(x1-x0,y1-y0); fl=x1<x0; k=L/100; use('mod',x0,y0,k,a+180 if fl else a,fl)
    P,u=(((-2,4),(5,34),(26,42),(50,42)),2*t) if t<.5 else (((50,42),(74,42),(95,34),(102,4)),2*t-1)
    bx,by=((1-u)**3*P[0][q]+3*(1-u)**2*u*P[1][q]+3*(1-u)*u*u*P[2][q]+u**3*P[3][q] for q in (0,1)); dx,dy=((1-u)**2*(P[1][q]-P[0][q])+2*(1-u)*u*(P[2][q]-P[1][q])+u*u*(P[3][q]-P[2][q]) for q in (0,1))
    h=math.hypot(dx,dy); lx,ly=bx+dy/h*8.6,by-dx/h*8.6; b=math.degrees(math.atan2(dy,dx)); r=a+180 if fl else a; X=x0+k*((-lx if fl else lx)*cos(rad(r))-ly*sin(rad(r))); Y=y0+k*((-lx if fl else lx)*sin(rad(r))+ly*cos(rad(r)))
    if n and k>.12: photo(X,Y,k*.058,r+(-b if fl else b),n)
def node(x,y,r): s.circle(x,y,r*1.22,RIM); s.circle(x,y,r,'#4c6bff'); s.path(f'M{f1(x-r*.52)} {f1(y)}H{f1(x+r*.52)}M{f1(x)} {f1(y-r*.52)}V{f1(y+r*.52)}',stroke='#ffffff',sw=r*.3)
def chev(x,y,ang,z,q='#ffffff',op=.8,n=1,gap=1.1):
    for j in range(n):
        with s.at(x+j*z*gap*cos(rad(ang)),y+j*z*gap*sin(rad(ang)),1,ang,opacity=op): s.path(f'M{f1(-z*.35)} {f1(-z*.62)}L{f1(z*.35)} 0L{f1(-z*.35)} {f1(z*.62)}',stroke=q,sw=z*.34)
N1=(1150,622); N2=(1476,636); N3=(1452,860)
LK=[N2,(1536,660),(1562,748),(1534,832),N3]; link=smooth(LK); s.path(link,stroke=RIM,sw=66); s.path(link,stroke='#3a35b8',sw=46); s.path(link,stroke='#5b7bff',sw=34)
s.circle(*VP,120,glow('#ffd27a',.95))
mod(*N1,*N2,1,.42)
Q=.8; row=[(N3[0]+(VP[0]-N3[0])*(1-Q**j),N3[1]+(VP[1]-N3[1])*(1-Q**j)) for j in range(20)]
for j in range(18,-1,-1): mod(*row[j],*row[j+1],j+2,(.4,.62,.36,.6,.45,.55)[j%6])
for j in range(19,-1,-1): node(*row[j],25*Q**j)

U=s.clip(''.join(f'<path d="{d}"/>' for d,_,_ in SH))
for d,_,_ in SH[1:]: s.path(d,stroke=RIM,sw=24)
s.path(smooth(FLOOR),stroke=RIM,sw=24,cap='butt'); s.path(smooth(CEIL),stroke=RIM,sw=24,cap='butt')
for d,q,_ in SH: s.path(d,q)
s.raw(f'<g clip-path="{U}"><g transform="translate(10 14)">')
for d,_,q in SH: s.path(d,q)
s.raw('</g>')
i=s._id('b'); s.defs.append(f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6cf" stop-opacity=".85"/><stop offset="1" stop-color="#fff6cf" stop-opacity="0"/></linearGradient>')
s.rect(190,20,124,30,'#58d8d0'); s.poly([(196,20),(304,20),(214,560),(-40,560)],f'url(#{i})')
s.raw('</g>')
# the polished slide: it runs through the meeting place and on to the next room
RUN=FLOOR[:-1]+[(930,682),(1040,692),(1150,690),(1215,694)]
s.raw(f'<g clip-path="{U}">'); s.path(smooth(RUN),stroke='#0a5f70',sw=72,cap='butt'); s.path(smooth(RUN),stroke='#37d3c5',sw=60,cap='butt'); s.path(smooth(RUN),stroke=AQUA,sw=44,cap='butt')
with s.at(9,-13): s.path(smooth(RUN[1:]),stroke='#dcfff9',sw=6)
s.raw('</g>')
def at_floor(t):
    """a point on the slide, and its direction there"""
    n=len(FLOOR)-1; i=min(n-1,int(t)); u=t-i; p0,p1,p2,p3=(FLOOR[max(0,min(n,i+j))] for j in (-1,0,1,2)); f=lambda a,b,c_,d:.5*(2*b+(c_-a)*u+(2*a-5*b+4*c_-d)*u*u+(3*b-a-3*c_+d)*u**3); g=lambda a,b,c_,d:.5*((c_-a)+2*(2*a-5*b+4*c_-d)*u+3*(3*b-a-3*c_+d)*u*u)
    return f(p0[0],p1[0],p2[0],p3[0]),f(p0[1],p1[1],p2[1],p3[1]),math.degrees(math.atan2(g(p0[1],p1[1],p2[1],p3[1]),g(p0[0],p1[0],p2[0],p3[0])))
def streak(t0,t1,off,sw,op):
    """a line of speed that runs along the slide"""
    P=[]
    for j in range(9): x,y,a=at_floor(t0+(t1-t0)*j/8); P.append((x+off*sin(rad(a)),y-off*cos(rad(a))))
    s.path(smooth(P),stroke='#ffffff',sw=sw,opacity=op)
for q in ((1.75,3.7,49,8,.85),(2.35,3.2,66,6,.6),(1.15,1.6,46,6,.6)): streak(*q)
node(*N2,34)
photo(1548,752,.215,92,2)

# ================================================================== the big room
with clipped(room):
    for x,h,f in ((752,40,1),(786,24,-1),(910,26,1),(1184,44,-1),(1212,26,1),(1372,34,1)):     # little roots under the ceiling
        y0=128 if x<800 or x>1300 else 118; s.path(f'M{x} {y0}q{6*f} {h*.45} {-2*f} {h}M{x+3*f} {y0+h*.42}q{9*f} {h*.12} {11*f} {h*.36}',stroke='#b5503f',sw=5)
use('cat',682,216,.5,-5); s.circle(684,164,8,PINK); s.circle(682,162,3,'#ffffff')
def jar(x,y,k=1):
    """a jar with a firefly: the lamp of the workshop"""
    with clipped(room): s.path(f'M{x} {y-120*k}V{y-50*k}',stroke='#8a3f2a',sw=5); s.circle(x,y,170*k,glow('#fffce0',.95))
    s.path(f'M{x-20*k} {y-34*k}Q{x} {y-74*k} {x+20*k} {y-34*k}',stroke='#8a3f2a',sw=5*k)
    with s.at(x,y,k):
        J='M-34 -14a16 16 0 0 1 16 -16H18a16 16 0 0 1 16 16V26a18 18 0 0 1 -18 18H-16a18 18 0 0 1 -18 -18Z'; s.path(J,'#8fe6d8')
        with clipped(J): s.circle(0,14,34,'#d9f8c8'); s.circle(0,18,24,'#fff9b0'); s.path('M34 -30V46H-8C20 40 28 10 22 -30Z','#4fc4b8',opacity=.55)
        s.rect(-28,-44,56,17,'#ff7a3d',r=5); s.rect(-28,-44,56,6,'#ffb27d',r=3); s.path('M-23 -12V20',stroke='#ffffff',sw=6)
        s.path('M-6 0C-24 -14 -28 8 -10 10M6 0C24 -14 28 8 10 10','#ffffff',opacity=.85); s.ellipse(0,17,11,15,'#ffb400'); s.ellipse(-1,19,8,11,'#ffe600'); s.ellipse(-3,16,3,5,'#fffbd6'); s.path('M-11 6Q0 -12 11 6Q0 12 -11 6Z','#5a2a6a'); s.circle(0,-8,9,'#5a2a6a'); s.circle(-3.5,-10,2.8,'#ffffff'); s.circle(3.5,-10,2.8,'#ffffff'); s.path('M-3 -16L-9 -23M3 -16L9 -23',stroke='#5a2a6a',sw=2.8)
jar(1466,236)
spool(1462,459,72,72,'#17b3ae'); spool(1466,388,50,46,'#ff3f86',-3); button(1522,412,25,'#4c6bff'); button(1420,444,17,AMB)
use('bench',1040,462,.97)
s.label(1040,414,'small change',size=45,color='#ffffff',weight=800)
chev(1041,484,90,22,n=3,gap=.95,op=.85); chev(470,240,4,26,n=3,gap=1.1,op=.85)

# ================================================================== where both ways meet
s.ellipse(996,672,68,8,NIGHT,opacity=.25); use('cat',984,606,.6,-5); use('patch',1027,560,.42,8)
s.raw('<g transform="translate(0 672)">'); ant_side(1136,.44,flip=True,near=(('M0 -116Q36 -84 66 -100',69,-101),('M8 -134Q60 -150 108 -196',112,-200)),far=(('M14 -112Q56 -78 84 -88',87,-88),('M20 -140Q74 -170 120 -222',122,-226)),boots=AMB,look=(6,1)); s.raw('</g>')
s.path('M1046 574Q1060 604 1098 566',stroke='#ffffff',sw=2.6); needle(1040,572,-12,56,.95); s.circle(1086,573,5.2,VL)
s.rect(958,692,176,58,NIGHT,r=29,opacity=.28); s.rect(954,686,176,58,'#ffffff',r=29); s.circle(985,715,21,'#4c6bff'); s.path('M974 715H996M985 704V726',stroke='#ffffff',sw=6.5); s.label(1062,714,'add',size=46,color=INK,weight=800)

# ================================================================== Chip on the slide
CX,CY,CS,LEAN=314,500,210,-12; K=CS/200; COL=AMB; ARM=darken(COL,.12)
loc=lambda x,y:(CX+K*(x*cos(rad(LEAN))-y*sin(rad(LEAN))),CY+K*(x*sin(rad(LEAN))+y*cos(rad(LEAN))))
px,py=loc(4,-222); use('cat',px,py,.99,-7)
def leg(d,fx,fy,ang,q):
    s.path(d,stroke=q,sw=17*K)
    with s.at(fx,fy,K,ang): s.path('M-20 0a24 22 0 0 1 48 0Z','#4c6bff'); s.rect(-22,-3,52,8,'#2f45b8',r=4)
P,Q2=[],[]                          # Chip's shadow, a lens lying on the slide
for j in range(13):
    x,y,a=at_floor(5.12+1.5*j/12); h=13*sin(math.pi*j/12); P.append((x+31*sin(rad(a)),y-31*cos(rad(a)))); Q2.insert(0,(x+(31-h)*sin(rad(a)),y-(31-h)*cos(rad(a))))
s.path(smooth(P)+'L'+smooth(Q2)[1:]+'Z','#0a5f70',opacity=.6)
leg('M374 588Q434 596 494 628',505,632,-68,darken(COL,.24)); leg('M318 600Q372 634 444 640',456,642,-74,ARM)
with s.at(CX,CY,K,LEAN):
    s.path('M-96 18Q-176 -60 -101 -176',stroke=ARM,sw=17); s.path('M96 18Q176 -60 103 -168',stroke=ARM,sw=17)
n=len(s.out); s.chip(CX,CY,CS,mood='joy',color=COL,rotate=LEAN,shadow=False,arms=False,look=(5,2)); del s.out[n+1:n+7]      # the kit's standing legs are not needed here
with s.at(CX,CY,K,LEAN):            # a miner's helmet with a lamp
    s.path('M-86 -94C-88 -180 88 -180 86 -94Z','#4c6bff'); s.path('M14 -158C62 -152 86 -126 86 -94H40C54 -120 44 -144 14 -158Z','#3248cf'); s.path('M-68 -112C-66 -132 -52 -146 -36 -151',stroke='#a9b8ff',sw=9); s.rect(-106,-104,212,18,'#7f95ff',r=9); s.rect(-106,-93,212,7,'#3248cf',r=3.5)
    s.circle(0,-126,46,glow('#fffbd0',.75)); s.circle(0,-126,27,'#2b2150'); s.circle(0,-126,20,'#ffe14d'); s.circle(0,-126,13,'#fffbd6')
for h in (loc(-101,-178),loc(103,-170)): s.glove(*h,CS)

# ================================================================== words
s.label(694,624,'shortcut',size=62,color='#ffffff',weight=800); chev(846,626,-2,30,n=2,op=.9)
s.label(400,790,'152 layers',size=80,color='#ffffff',weight=800)
s.arrow(690,838,214,906,color=AMB,sw=12,curve=10,head=34)
s.label(520,49,'photo in',size=42,color='#4a1f12',weight=800)
s.speech(112,866,'cat!',tail=(-4,88),size=48,color=INK,pad=26)
s.save('/home/user/sky-book/art/mit-he-1.svg')
