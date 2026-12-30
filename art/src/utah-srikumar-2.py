import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('utah-srikumar-2','canyon',title='A building where the water does the math',
  desc='An apartment building at sunset, cut open like a doll\'s house, with nine rooms on three floors. Every room has a brass tap with a number from 0 to 3 on its handle. Blue water comes in along the top and bottom floors, and a bigger number lets out a thicker stream. The middle floor is switched off: its rooms are dark and its taps are dry. The streams run side by side down three glass drainpipes into the basement, where Chip reads a round dial under each pipe.')
c=s.c; INK=c.ink; cos,sin,rad=math.cos,math.sin,math.radians

# ================================================================== helpers
def inside(shape,*draw):
    """paths (d, fill, opacity) clipped to a shape, so that shading never leaves it"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d in draw: s.path(d[0],d[1],opacity=d[2] if len(d)>2 else None)
    s.raw('</g>')
def ln(d,col,sw,**k): return s.path(d,stroke=col,sw=sw,**k)
def soft(col,o0,o1=0):
    """radial glow that fades out (a gradient, no blur)"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".55" stop-color="{col}" stop-opacity="{o0*.5:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></radialGradient>'); return f'url(#{i})'
warm=lambda q,k=.30: mix(q,'#8a2336',k)                          # skin shadows lean to red

# ================================================================== the plan: numbers, rooms, pipes. Everything below is drawn from these
NUM=[[1,2,3],[3,1,2],[3,0,2]]; ON=[True,False,True]             # stored numbers floor by floor; the middle floor is switched off
TOTAL=[sum(NUM[f][k] for f in range(3) if ON[f]) for k in range(3)]
U=16                                                            # width of the water for each step of a tap
XL,XR=196,1430; RX=[222,612,1002]; RWS=[376,376,402]; RE=RX[2]+RWS[2]; FY=[90,288,486]; RH=180; GY=666; BY=690; FL=948
TX,TH,NX,KX=318,49,229,170                                      # in a room: middle and half width of the drainpipe, tap mouth, tap handle
G0,G1,G2,G3='#fff3b8','#ffd23f','#eda31b','#b56f10'              # brass
W0,W1,W2,W3='#d8fbff','#5fe3ff','#1fb4f0','#0f7fc4'              # water

# ================================================================== sunset
s.rect(-2,-2,1604,720,s.grad('#33247c','#7b368f','#e0527a','#ff8d5c','#ffd08a'))
s.circle(1506,508,230,soft('#ffe7a0',.8)); s.circle(1506,508,118,'#ffe9a0')
def streak(x,y,w,col,o=1,h=20):
    s.raw(f'<g fill="{col}" opacity="{o}">'); s.rect(x,y,w,h,col,r=h/2); s.rect(x+w*.18,y-h*.72,w*.42,h,col,r=h/2); s.rect(x+w*.38,y+h*.68,w*.5,h*.8,col,r=h*.4); s.raw('</g>')
streak(-60,216,180,'#c2578f',.75,18); streak(1440,300,220,'#d9628a',.7,18); streak(16,396,150,'#ff9f7a',.6,16)
def balloon(x,y,k):
    with s.at(x,y,k):
        s.path('M-14 48L-9 74M14 48L9 74',stroke='#5a2f5e',sw=3); B='M0 -52C36 -52 54 -24 46 4C40 24 22 38 14 50H-14C-22 38 -40 24 -46 4C-54 -24 -36 -52 0 -52Z'; s.path(B,'#ffd23f')
        inside(B,('M-60 -60H-26C-40 -20 -30 20 -8 54H-60Z','#ff6b5a'),('M-10 -60H10C22 -20 16 20 6 54H-6C-16 20 -22 -20 -10 -60Z','#ff6b5a'),('M26 -60H60V54H8C30 20 40 -20 26 -60Z','#ff6b5a'),('M60 -10H-60V2H60Z','#2ec4d6'),('M20 -56C52 -20 34 30 4 56H60V-56Z','#7a1f5a',.28)); s.path('M-32 -22a34 34 0 0 1 18 -20',stroke='#fff3c4',sw=5)
        s.rect(-11,72,22,17,'#a8673f',r=4); s.rect(-11,72,22,5,'#e0a05c',r=2)
balloon(1518,150,.92)
for x,y,k in ((1470,316,1),(1502,296,.8),(1566,332,.9)): s.path(f'M{x-14*k} {y-5*k}q{8*k} {-7*k} {14*k} {5*k}q{6*k} {-12*k} {14*k} {-5*k}',stroke='#5a2660',sw=4)
def butte(x0,x1,base,top,col):
    w=x1-x0; h=base-top; k=h*.20; d=f'M{x0-k:.0f} {base}L{x0} {base-h*.26:.0f}L{x0+w*.04:.0f} {top+h*.1:.0f}L{x0+w*.08:.0f} {top}H{x0+w*.50:.0f}V{top+h*.08:.0f}H{x1-w*.07:.0f}L{x1} {base-h*.26:.0f}L{x1+k:.0f} {base}Z'
    s.path(d,col); inside(d,(f'M{x0+w*.62:.0f} {top-5}V{base+5}H{x1+h}V{top-5}Z',darken(col,.28)),*[(f'M{x0-h} {top+h*q:.0f}H{x1+h}v{h*.05:.0f}H{x0-h}Z',darken(col,.4),.3) for q in (.18,.34,.50)])
s.rect(-2,GY-34,1604,40,'#e8744c')
butte(118,300,GY-26,598,'#b04a68'); butte(-70,74,GY,548,'#c24a5a'); butte(1400,1476,GY-22,606,'#b8425a'); butte(1532,1700,GY,566,'#d25a4c')
for x,y,k in ((98,GY-6,.8),(158,GY-4,.6),(1500,GY-6,.8)):
    for a in range(-60,61,24): ln(f'M{x} {y}q{f1(18*k*sin(rad(a)))} {f1(-14*k)} {f1(30*k*sin(rad(a)))} {f1(-30*k*cos(rad(a)))}','#5f7f56' if a%48 else '#7d9a4e',6.5*k)

# ================================================================== the ground, cut open: layers of rock
s.rect(-2,GY,1604,350,'#c9583f')
for y0,q in ((GY+58,'#b44a3f'),(GY+128,'#d9704a'),(GY+212,'#a8443f'),(GY+286,'#c95f42')):
    s.path(f'M-4 {y0}Q60 {y0-16} 130 {y0+2}T{XL+40} {y0-4}H{XR-30}Q1450 {y0+12} 1510 {y0-4}T1604 {y0+4}V1004H-4Z',q)
def skull(x,y,k,flip=False):
    """the skull of an old dinosaur"""
    with s.at(x,y,k,-8,flip):
        S='M-70 -8C-66 -38 -34 -46 -6 -42C14 -54 46 -52 58 -32C68 -14 62 6 48 14L40 30H22L16 16C-6 20 -34 16 -58 14C-70 10 -74 2 -70 -8Z';
        with s.at(4,6): s.path(S,'#7d2f35')
        s.path(S,'#ffe8c4'); inside(S,('M10 -60C44 -40 40 0 20 34H80V-60Z','#e8b98c')); s.ellipse(26,-20,13,12,'#7d2f35'); s.ellipse(-8,-20,12,9,'#7d2f35'); s.ellipse(-52,-14,5.500,4.500,'#7d2f35')
        J='M-60 28C-36 34 -2 36 18 32L42 40C44 50 36 54 26 52C-4 56 -44 50 -62 40Z'
        with s.at(4,6): s.path(J,'#7d2f35')
        s.path(J,'#ffe8c4'); s.path(''.join(f'M{-60+i*13} {13+i*.6:.1f}l5 14l6 -13Z' for i in range(6))+''.join(f'M{-52+i*13} 30l5 -11l5 12Z' for i in range(5)),'#ffffff')
def bone(x,y,k,rot):
    with s.at(x,y,k,rot):
        for dx,dy,q in ((3,4,'#7d2f35'),(0,0,'#ffe8c4')): s.line(-26+dx,dy,26+dx,dy,q,11); [s.circle(a+dx,b+dy,8.500,q) for a in (-30,30) for b in (-6,6)]
def ammonite(x,y,r):
    s.circle(x+4,y+6,r,'#7d2f35'); s.circle(x,y,r,'#f3c58f'); d=''; n=70
    for i in range(n+1): a=i/n*2*math.pi*2.6; q=r*(1-i/n*.86); d+=('M' if not i else 'L')+f'{f1(x+q*cos(a))} {f1(y+q*sin(a))}'
    s.path(d,stroke='#b56a45',sw=5)
    for i in range(22): a=i/22*2*math.pi; q0,q1=r*(.72-.02*(i%2)),r*.95; s.line(x+q0*cos(a),y+q0*sin(a),x+q1*cos(a),y+q1*sin(a),'#d08a5a',4)
skull(98,790,1.02); [bone(*q) for q in ((44,900,.62,-24),(128,934,.7,16),(1560,944,.72,-18))]; ammonite(1516,810,50); ammonite(1572,728,20)
for x,y,q in ((30,716,9),(164,868,8),(1462,742,9),(1466,930,11),(1578,880,8),(60,974,10),(1500,704,6)): s.path(f'M{x-q*1.5} {y+q}L{x-q} {y-q*.6}L{x+q*.3} {y-q}L{x+q*1.5} {y}L{x+q} {y+q}Z','#8c3a3a'); s.path(f'M{x-q} {y-q*.6}L{x+q*.3} {y-q}L{x+q*.1} {y+q*.1}Z','#e08a62')
s.rect(-2,GY-6,1604,16,'#7d9a4e'); s.rect(-2,GY-6,1604,6,'#a9c766')

# ================================================================== the shell of the building
WALL,WALL_D,WALL_L='#ffd9a8','#d98d5c','#fff0d2'
s.rect(XL,68,XR-XL,BY-68,WALL); s.rect(XL-12,58,XR-XL+24,22,WALL_L,r=4); s.rect(XL-12,74,XR-XL+24,7,WALL_D)
s.rect(XR-9,80,9,BY-80,WALL_D)
for j in range(9):
    for x in (XL+3,XR-24): s.rect(x+(6 if j%2 else 0),104+j*66,12,8,WALL_D,r=2,opacity=.55)
PAPER=[['#f0664a','#f9ab3a','#d8437f'],['#33296f','#3b2d7c','#2f2768'],['#8b52cf','#ef7650','#45a56c']]
def room(f,k):
    """wall, wallpaper, floor and light of one room"""
    x,y,RW=RX[k],FY[f],RWS[k]; q=PAPER[f][k]; on=ON[f]
    s.rect(x,y,RW,RH,s.grad(lighten(q,.10),q) if on else q); cp=s.clip(f'<rect x="{x}" y="{y}" width="{RW}" height="{RH}"/>'); s.raw(f'<g clip-path="{cp}">'); d=darken(q,.10) if on else lighten(q,.07); kind=(f*3+k)%4
    if kind==0: [s.rect(x+i*44,y,20,RH,d) for i in range(10)]
    if kind==1: s.dots(x+8,y+10,RW,RH,d,step=40,r=6,opacity=1)
    if kind==2:
        for v in (-6,54,114):
            for i in range(11): s.path(f'M{x-20+i*48+(24 if v==54 else 0)} {y+v}l24 30l-24 30l-24 -30Z',d)
    if kind==3: [s.path(f'M{x-10} {y+16+j*34}q12 -14 24 0'+'t24 0'*17,stroke=d,sw=6) for j in range(6)]
    if on: s.poly([(x,y),(x+30,y),(x+150,y+RH),(x,y+RH)],'#ffffff',opacity=.07)
    s.rect(x,y,RW,11,darken(q,.42),opacity=.55); s.rect(x,y,9,RH,darken(q,.42),opacity=.40)
    fl=mix(q,'#ffd9a0',.45) if on else lighten(q,.10); s.rect(x,y+RH-24,RW,7,lighten(q,.38) if on else lighten(q,.16)); s.rect(x,y+RH-17,RW,17,fl); s.rect(x,y+RH-17,RW,4,darken(fl,.22)); s.raw('</g>')
for f in range(3):
    for k in range(3): room(f,k)
for y,h in ((FY[0]+RH,18),(FY[1]+RH,18),(GY,24)): s.rect(XL+26,y,XR-XL-52,4,WALL_L); s.rect(XL+26,y+h-5,XR-XL-52,5,WALL_D)

# ================================================================== life on the roof
def roof():
    Y=58; P=[(214,8),(508,8),(804,8),(1100,8),(1412,8)]
    for x,y in P: s.rect(x-4,y-2,8,Y-y+2,'#6b3f66'); s.rect(x-4,y-2,3,Y-y+2,'#a86a8c')
    cols=['#ffd83a','#ff7ab0','#5fe3ff','#ffb35e','#a6f08a']
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        q=lambda t:(x0+(x1-x0)*t,y0+22*4*t*(1-t)*.62+(y1-y0)*t); s.path('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in [q(i/16) for i in range(17)]),stroke='#2a1246',sw=3)
        for i in range(1,8): a,b=q(i/8); s.circle(a,b+8,10,cols[i%5],opacity=.28); s.rect(a-2.500,b-1,5,5,'#2a1246'); s.circle(a,b+8,5.500,cols[i%5]); s.circle(a-1.600,b+6,1.600,'#ffffff')
    for x,q in ((250,'#3fae72'),(306,'#57c986'),(362,'#3fae72')):          # planters
        for d in (-15,-5,5,15): s.path(f'M{x+d*.5} {Y-14}Q{x+d*1.5} {Y-26} {x+d*1.6} {Y-34+abs(d)*.5}',stroke=q,sw=6.5)
        s.circle(x-14,Y-29,5,'#ff7ab0'); s.circle(x+4,Y-36,5,'#ffd83a'); s.path(f'M{x-22} {Y-18}H{x+22}L{x+18} {Y}H{x-18}Z','#e0713f'); s.path(f'M{x+6} {Y-18}H{x+22}L{x+18} {Y}H{x+4}Z','#b4502f'); s.rect(x-24,Y-20,48,6,'#ff9a5c',r=2)
    x=655; s.line(x,Y,x,Y-16,'#8f7ad0',6); s.path(f'M{x-24} {Y-40}A30 30 0 0 0 {x+20} {Y-8}Z','#e6dbff'); s.path(f'M{x-24} {Y-40}Q{x+4} {Y-32} {x+20} {Y-8}Z','#a99bd0'); s.line(x-3,Y-22,x+12,Y-38,'#6a55ae',3.500); s.circle(x+13,Y-39,4,'#ff5a7a')      # dish
    x=950                                                       # someone in a deck chair, facing the sunset
    s.path(f'M{x-50} {Y-34}L{x-14} {Y-9}H{x+58}',stroke='#a8673f',sw=6); s.path(f'M{x-20} {Y-10}L{x-26} {Y}M{x+44} {Y-9}L{x+50} {Y}M{x-40} {Y-28}L{x-44} {Y}',stroke='#6b3b2b',sw=5)
    s.path(f'M{x-40} {Y-32}Q{x-22} {Y-24} {x-10} {Y-17}L{x+8} {Y-17}',stroke='#ff5a7a',sw=15); s.path(f'M{x+6} {Y-17}Q{x+20} {Y-32} {x+34} {Y-16}L{x+56} {Y-14}',stroke='#8d5737',sw=8); s.path(f'M{x-28} {Y-25}Q{x-12} {Y-10} {x+6} {Y-22}',stroke='#8d5737',sw=6)
    s.circle(x-46,Y-42,11,'#8d5737'); s.path(f'M{x-57} {Y-40}A12 12 0 0 1 {x-37} {Y-49}L{x-47} {Y-44}Z','#1d1030'); s.path(f'M{x-46} {Y-44}H{x-34}',stroke=NIGHT,sw=4.500); s.path(f'M{x-40} {Y-36}q3 1.500 5 -1',stroke=NIGHT,sw=2)
    for q,(x,f_) in enumerate(((1216,1),(1284,-1))):                         # two pigeons
        with s.at(x,Y,1,0,f_<0): s.path('M-16 -8C-14 -20 4 -20 10 -26C12 -32 22 -32 22 -25L27 -23L21 -21C20 -10 10 -5 -2 -5Z','#b9aef0' if q else '#8f7fd8'); s.path('M-16 -8Q-4 -16 8 -14Q2 -5 -2 -5Z','#6a55ae'); s.circle(17,-26,1.700,NIGHT); s.path('M0 -5V0M6 -6V0',stroke='#ff8a3d',sw=2.500)
roof()

# ================================================================== the basement
s.rect(XL,BY-2,XR-XL,1004-BY,WALL); s.rect(XR-9,80,9,FL-80,WALL_D); s.rect(RX[0],BY,RE-RX[0],330,s.grad('#6b2f6e','#85406f'))
cp=s.clip(f'<rect x="{RX[0]}" y="{BY}" width="{RE-RX[0]}" height="{FL-BY}"/>'); s.raw(f'<g clip-path="{cp}">'); R=random.Random(3)
for j in range(9):
    for i in range(16):
        if R.random()<.42: s.rect(RX[0]+i*78-(39 if j%2 else 0)+3,BY+j*32+3,72,26,R.choice(['#7a3a78','#62295f','#93487c']),r=5)
s.raw('</g>'); s.rect(RX[0],BY,RE-RX[0],12,'#3a1540',opacity=.6)
s.rect(XL,FL,XR-XL,60,s.grad('#e08a5e','#cf7350')); s.rect(XL,FL,XR-XL,6,'#ffc08a')
cp=s.clip(f'<rect x="{XL}" y="{FL}" width="{XR-XL}" height="60"/>'); s.raw(f'<g clip-path="{cp}">')
for i in range(-9,10): s.line(800+i*84,FL+6,800+i*108,1004,'#b85f45',4)
s.line(XL,FL+30,XR,FL+30,'#b85f45',4); s.raw('</g>')

# ================================================================== the residents: nobody has to carry water or do sums
def hd(x,y,k,skin,hair,style,eyes='open',mouth='smile',turn=0,tilt=0):
    """a small head, seen from the front"""
    sd=warm(skin,.28); hd_=darken(hair,.35)
    with s.at(x,y,k,tilt):
        if style=='bob': s.path('M-23 -4C-25 -32 25 -32 23 -4V17Q12 22 0 20Q-12 22 -23 17Z',hair)
        if style=='long': s.path('M-23 -4C-25 -32 25 -32 23 -4C24 14 27 26 22 36H-22C-27 26 -24 14 -23 -4Z',hair)
        if style=='afro':
            for a in range(0,360,40): s.circle(20*cos(rad(a)),-9+17*sin(rad(a)),11,hair)
        if style=='bun': s.circle(0,-25,10,hair); s.path('M-7 -28a8 8 0 0 1 7 -5',stroke=lighten(hair,.5),sw=3)
        s.circle(-19,3,5,skin); s.circle(19,3,5,sd)
        F='M-19 -3C-20 -26 20 -26 19 -3C19 14 9 21 0 21S-19 14 -19 -3Z'; s.path(F,skin); inside(F,('M9 -26C20 -8 14 12 -4 22H24V-26Z',sd,.55))
        H={'short':'M-20 -1C-24 -30 24 -30 20 -1C17 -10 12 -14 4 -14C-4 -12 -16 -12 -20 -1Z','bob':'M-20 0C-23 -28 23 -28 20 0C14 -12 4 -12 -4 -12C-10 -11 -16 -8 -20 0Z','long':'M-20 0C-23 -28 23 -28 20 0C15 -6 6 -12 0 -20C-6 -12 -14 -6 -20 0Z','bun':'M-20 -1C-23 -28 23 -28 20 -1C14 -14 -14 -14 -20 -1Z','afro':'M-19 -4C-18 -20 18 -20 19 -4C12 -13 -12 -13 -19 -4Z','bald':'M-20 2C-23 -4 -22 -10 -18 -13C-17 -8 -18 -4 -17 2ZM20 2C23 -4 22 -10 18 -13C17 -8 18 -4 17 2Z'}[style]
        s.path(H,hair)
        for q in (-1,1):
            ex=q*7+turn*4
            if eyes=='open': s.ellipse(ex,1,2.7,4,NIGHT); s.circle(ex-.9,-.6,1,'#ffffff')
            elif eyes=='shut': s.path(f'M{ex-4} 2q4 3.4 8 0',stroke=NIGHT,sw=2.4)
            else: s.path(f'M{ex-4} 2.5q4 -4.6 8 0',stroke=NIGHT,sw=2.4)
            s.ellipse(q*12+turn*2,8,3.6,2.4,'#ff6f7d',opacity=.6)
        m=turn*4
        if mouth=='smile': s.path(f'M{m-5} 9.5q5 5 10 0',stroke=NIGHT,sw=2.4)
        if mouth=='joy': s.path(f'M{m-6} 8.5h12q-1 7.5 -6 7.5t-6 -7.5Z','#7a1f3a')
        if mouth=='o': s.ellipse(m,12,2.6,3.2,'#7a1f3a')
def zzz(x,y,col='#b9aef0'):
    for i,(dx,dy,z) in enumerate(((0,0,9),(15,-15,12),(34,-33,16))): s.path(f'M{x+dx} {y+dy}h{z}l{-z} {z}h{z}',stroke=col,sw=3+i*.7)
def note(x,y,k,col,two=False):
    with s.at(x,y,k,-8):
        if two: s.path('M-8 10V-14L12 -18V6',stroke=col,sw=4); s.path('M-8 -12L12 -16',stroke=col,sw=7,cap='butt'); s.ellipse(-12,11,6,4.6,col); s.ellipse(8,7,6,4.6,col)
        else: s.path('M4 10V-16Q14 -12 14 -2',stroke=col,sw=4); s.ellipse(0,11,6,4.6,col)
def spot(f,k): return s.at(RX[k]+10,FY[f]+RH-13)                  # drawing space: 0,0 = floor at the left wall

def grandma():
    A,AD,AL='#17a3a0','#0f7679','#66dccd'; SK='#8d5737'; DR,DD='#7a4ff0','#5733bd'
    s.ellipse(62,0,66,7,NIGHT,opacity=.25); s.rect(14,-10,9,12,'#6b3b2b'); s.rect(96,-10,9,12,'#6b3b2b')
    s.rect(12,-106,94,96,A,r=26); inside('<rect x="12" y="-106" width="94" height="96" rx="26"/>',('M80 -106Q100 -60 84 -10H110V-106Z',AD)); s.path('M22 -78a18 18 0 0 1 16 -20',stroke=AL,sw=5)
    s.path('M34 -70Q36 -78 50 -79H68Q82 -78 84 -70L88 -30H30Z',DR); inside('M34 -70Q36 -78 50 -79H68Q82 -78 84 -70L88 -30H30Z',('M66 -80Q80 -60 74 -28H92V-80Z',DD))
    s.path('M28 -40H90L94 -12H24Z',DR); s.path('M62 -40H90L94 -12H66Z',DD); s.ellipse(42,-6,12,6,'#ff8fc0'); s.ellipse(76,-6,12,6,'#e0609c')
    s.rect(2,-60,24,56,A,r=11); s.rect(92,-60,24,56,AD,r=11); s.path('M8 -50a7 7 0 0 1 6 -5',stroke=AL,sw=4)
    for i in range(6): s.rect(50,-50+i*8.4,18,8.6,'#ffd83a' if i%2 else '#ff5a7a')
    s.line(40,-62,66,-46,'#fff3d0',3.4); s.line(78,-62,52,-46,'#fff3d0',3.4); s.path('M38 -68Q30 -54 46 -52',stroke=DR,sw=11); s.path('M80 -68Q88 -54 72 -52',stroke=DD,sw=11); s.circle(48,-52,6,SK); s.circle(70,-52,6,warm(SK))
    hd(59,-92,.98,SK,'#efe8ff','bun','happy')
    for q in (52.5,66.5): s.circle(q,-91,7.4,'none',stroke='#ffd23f',sw=2.4)
    s.path('M60 -4Q92 6 118 -6',stroke='#ff5a7a',sw=2.6); s.circle(130,-12,13,'#ff5a7a'); s.path('M119 -15Q130 -22 141 -13M120 -8Q131 -14 142 -7M126 -24Q122 -12 130 0',stroke='#c92f5c',sw=2.6)
def cat_sofa():
    P,PD,PL='#7a4ff0','#5330bd','#a98cff'
    s.ellipse(84,0,86,7,NIGHT,opacity=.25); s.rect(14,-8,8,9,'#4a2a5c'); s.rect(146,-8,8,9,'#4a2a5c')
    s.rect(8,-50,152,40,PD,r=14); s.rect(10,-50,146,32,P,r=13); s.path('M20 -42H70',stroke=PL,sw=4); s.rect(8,-24,152,18,P,r=8); s.rect(8,-14,152,8,PD,r=4)
    C,CD='#fff3e0','#e8b88a'
    s.path('M128 -26Q150 -24 150 -8',stroke=C,sw=9); s.circle(150,-8,4.5,'#f08a3a')
    B='M34 -22C34 -46 60 -50 86 -48C112 -48 134 -44 134 -22Z'; s.path(B,C); inside(B,('M76 -52C70 -40 78 -34 74 -20H98C102 -34 92 -40 98 -52Z','#f08a3a'),('M112 -52C108 -40 116 -30 112 -20H140V-52Z','#f08a3a'),('M30 -30H140V-18H30Z',CD,.5))
    s.poly([(24,-52),(27,-70),(40,-60)],'#f08a3a'); s.poly([(46,-60),(58,-68),(58,-50)],C); s.ellipse(41,-44,20,17,C); s.path('M41 -61C28 -61 21 -54 21 -44C30 -44 40 -50 41 -61Z','#f08a3a')
    for q in (34,49): s.path(f'M{q-3.6} -43q3.6 3 7.2 0',stroke=NIGHT,sw=2.4)
    s.path('M39.5 -38h4l-2 2.500Z','#e0607a'); s.path('M37 -34q2.500 2.500 4.500 0q2.500 2.500 4.500 0',stroke=NIGHT,sw=1.9)
    s.ellipse(50,-20,9,5,C); s.ellipse(68,-20,9,5,C)
def dancer():
    SK='#f1c19b'; T,TD='#22b8c9','#148a9c'; Y,YD='#ffd83a','#e3a51c'
    s.ellipse(58,0,34,6,NIGHT,opacity=.25)
    s.path('M54 -44L40 -22L46 -4',stroke=SK,sw=9); s.path('M66 -44L86 -30L80 -10',stroke=warm(SK,.2),sw=9); s.path('M36 -5h14q3 0 3 5h-19Z','#e8303f'); s.path('M74 -14l14 6q-1 6 -5 6l-14 -6Z','#e8303f')
    s.path('M44 -86Q30 -100 24 -120',stroke=SK,sw=9); s.path('M74 -86Q92 -92 98 -112',stroke=warm(SK,.2),sw=9); s.circle(24,-121,5.6,SK); s.circle(98,-113,5.6,warm(SK,.2))
    s.path('M44 -90Q58 -96 74 -90L70 -60H48Z',T); s.path('M62 -94Q70 -93 74 -90L70 -60H62Z',TD); s.path('M48 -62H70L92 -38Q60 -26 28 -38Z',Y); s.path('M62 -62H70L92 -38Q78 -31 66 -31Z',YD)
    hd(58,-108,.92,SK,'#c4552a','long','happy','joy',tilt=-8)
    s.rect(120,-34,48,30,'#4b28ae',r=6); s.rect(118,-36,48,30,'#8a5cf0',r=6); s.path('M128 -36V-42Q142 -48 156 -42V-36',stroke='#4b28ae',sw=4);
    for q in (130,154): s.circle(q,-20,8,'#2a1338'); s.circle(q,-20,3.4,'#ffd83a')
    s.rect(138,-30,8,5,'#5fe3ff',r=2); note(110,-62,.8,'#ffffff'); note(12,-76,.85,'#ffe14d',True)
def bed():
    s.ellipse(82,0,84,6,NIGHT,opacity=.3); s.rect(2,-74,12,74,'#a8673f',r=5); s.rect(150,-44,10,44,'#a8673f',r=5); s.rect(8,-26,146,16,'#8a5030',r=4)
    s.rect(12,-44,146,22,'#f4ecff',r=8); s.rect(16,-60,44,24,'#ffffff',r=11)
    s.path('M50 -28C52 -58 74 -62 96 -58C124 -56 150 -58 156 -40V-18H50Z','#ff7a59'); inside('M50 -28C52 -58 74 -62 96 -58C124 -56 150 -58 156 -40V-18H50Z',*[(f'M{54+i*22} -70L{44+i*22} -10H{54+i*22}L{64+i*22} -70Z','#ffd23f') for i in range(5)]); s.path('M50 -30Q56 -46 74 -46',stroke='#fff3e0',sw=8)
    hd(38,-58,.92,'#c68642','#2b1338','short','shut','o',tilt=-14); s.path('M52 -40Q62 -46 72 -40',stroke='#c68642',sw=8)
    s.circle(82,-60,9,'#d99a5b'); s.circle(75,-67,4,'#d99a5b'); s.circle(89,-67,4,'#b9763d'); s.circle(79,-61,1.4,NIGHT); s.circle(85,-61,1.4,NIGHT); s.ellipse(82,-57,3,2.2,'#ffe3b8')
    zzz(64,-84)
def dog_rug():
    s.ellipse(82,-2,82,12,'#d8437f'); s.ellipse(82,-3,66,8.5,'#ff8fb8'); s.ellipse(82,-3.500,48,5.500,'#d8437f')
    B,BD='#d99a5b','#a8673f'; s.path('M134 -14Q158 -16 154 -34',stroke=B,sw=9); D_='M36 -4C30 -44 74 -52 104 -46C136 -44 146 -18 138 -4Z'; s.path(D_,B); inside(D_,('M96 -50C84 -36 92 -20 112 -22C126 -24 128 -44 120 -50Z',BD),('M30 -12H146V0H30Z',BD,.5))
    s.ellipse(34,-22,24,18,B); s.ellipse(18,-15,14,10,'#f3d0a0'); s.ellipse(8,-19,5,4,NIGHT); s.path('M44 -38C62 -38 62 -12 50 -8C42 -14 40 -28 44 -38Z',BD); s.path('M24 -27q4.500 3 9 0',stroke=NIGHT,sw=2.8); s.path('M10 -11q5 4 10 1',stroke=NIGHT,sw=2.2); s.ellipse(26,-4,13,5,B); s.ellipse(54,-4,13,5,B)
    zzz(40,-58)
def hammock():
    SK='#e0a47c'
    s.line(8,-134,14,-70,'#d8c39a',4); s.line(120,-134,116,-66,'#d8c39a',4)
    s.path('M34 -52C44 -66 70 -64 96 -54L108 -44L34 -38Z','#2f63e8'); s.path('M92 -52Q100 -70 104 -62M100 -52Q112 -66 114 -58',stroke='#ffffff',sw=9)
    hd(32,-62,.86,SK,'#6b3b2b','short','shut','o',tilt=-28); s.path('M24 -48Q34 -40 43 -49Q40 -37 30 -38Q25 -40 24 -48Z','#6b3b2b')
    H='M14 -70C20 -30 44 -20 68 -20C92 -20 112 -32 116 -66C104 -48 88 -42 68 -42C46 -42 28 -48 14 -70Z'; s.path(H,'#ffd23f'); inside(H,*[(f'M{18+i*22} -76L{30+i*18} 0H{40+i*18}L{30+i*22} -76Z','#e8303f') for i in range(5)])
    s.path('M56 -36Q62 -14 55 -8',stroke=SK,sw=8); s.circle(54,-6,5.4,SK); zzz(50,-90)
def cook():
    SK='#5c3a26'
    s.ellipse(28,0,30,6,NIGHT,opacity=.25); s.rect(62,-46,106,46,'#e9e0fb',r=5); s.rect(62,-46,106,9,'#fff8ff',r=5); s.rect(140,-37,28,37,'#c4b4e6'); s.rect(76,-30,52,24,'#3a2a5c',r=5); s.rect(81,-26,42,16,'#ff9a3a',r=3); s.rect(85,-22,34,4,'#ffd98a',r=2)
    for q in (80,96,112,128): s.circle(q,-41.500,3,'#e8303f')
    s.rect(17,-30,9,28,'#2f3a8f',r=4); s.rect(31,-30,9,28,'#232a70',r=4); s.path('M12 -5h15v5h-18q0 -4 3 -5ZM29 -5h15v5h-18q0 -4 3 -5Z','#ffffff')
    s.path('M9 -74Q11 -81 27 -81Q45 -81 47 -74L49 -26H7Z','#ff5a7a'); s.path('M34 -81Q45 -80 47 -74L49 -26H36Z','#cf2f62'); s.path('M16 -65H40L44 -25H12Z','#fff6e6'); s.path('M18 -80V-63M38 -80V-63',stroke='#fff6e6',sw=4)
    s.path('M12 -71Q0 -54 11 -46',stroke='#ff5a7a',sw=10); s.circle(12,-44,5.6,SK); s.path('M42 -71Q54 -62 60 -64',stroke='#cf2f62',sw=10); s.circle(62,-64,6,SK)
    s.line(62,-64,78,-60,'#2a1338',5.5); s.path('M76 -65H112Q110 -50 94 -50Q78 -50 76 -65Z','#3a2a4c'); s.rect(74,-68,40,5.500,'#6b5a8c',r=2.7)
    with s.at(94,-92,1,-14): s.ellipse(0,3.500,17,5.600,'#c9762a'); s.ellipse(0,0,17,5.600,'#ffc56a'); s.rect(-4,-3.500,9,5,'#fff3a0',r=1.5)
    s.path('M78 -84Q75 -76 78 -72M108 -84Q112 -76 109 -71',stroke='#ffffff',sw=3.2,opacity=.85)
    hd(28,-94,.84,SK,'#1d1030','afro','open','joy',turn=1)
def blocks():
    SK='#f1c19b'; B=['#2f63e8','#ffd23f','#7ddc6b','#ff5fa8','#8a5cf0']
    s.ellipse(40,0,42,6,NIGHT,opacity=.25); s.ellipse(100,0,30,5,NIGHT,opacity=.25)
    s.path('M16 -12Q18 -30 40 -30Q58 -28 60 -8Q60 0 50 0H18Q10 0 16 -12Z','#2a3a9a'); s.ellipse(20,-4,12,5,'#ffffff')
    s.path('M22 -62Q24 -70 40 -70Q56 -70 58 -62L58 -24H20Z','#7ddc6b'); s.path('M46 -70Q56 -69 58 -62V-24H46Z','#4aa84a'); s.path('M54 -60Q70 -72 82 -88',stroke='#4aa84a',sw=10); s.circle(84,-90,6,SK); s.path('M26 -60Q14 -46 28 -38',stroke='#7ddc6b',sw=10); s.circle(31,-37,5.6,SK)
    hd(40,-86,.98,SK,'#f0b030','bob','open','joy',turn=1)
    for i,(x,w) in enumerate(((84,32),(88,28),(83,30),(89,26))):
        y=-(i+1)*20; q=B[i]; s.rect(x,y,w,20,q,r=3); s.rect(x+w*.72,y,w*.28,20,darken(q,.22),r=3); s.rect(x+4,y+4,w*.35,3.4,lighten(q,.5),r=1.7)
    with s.at(100,-94,1,14): s.rect(-11,-13,24,20,B[4],r=3); s.rect(6,-13,7,20,darken(B[4],.22),r=3)
    s.rect(130,-20,24,20,B[1],r=3); s.rect(147,-20,7,20,darken(B[1],.22),r=3)
    with s.at(158,-10,1,24): s.rect(-8,-8,18,17,B[0],r=3)
def painter():
    SK='#c68642'
    s.line(74,-104,62,0,'#a8673f',6); s.line(112,-104,124,0,'#8a5030',6); s.line(93,-108,93,-4,'#8a5030',5); s.rect(62,-42,62,7,'#c98a4b',r=3)
    s.rect(64,-104,60,62,'#fff8ec',r=3); s.rect(68,-100,52,54,'#ffb35e'); s.circle(104,-84,8,'#fff0b0'); s.path('M68 -62L76 -80H90V-74H100L108 -62V-46H68Z','#d8433f'); s.path('M68 -58H120V-46H68Z','#8a3a6b')
    s.ellipse(28,0,30,6,NIGHT,opacity=.25); s.rect(16,-34,10,32,'#5a3480',r=4); s.rect(32,-34,10,32,'#452766',r=4); s.path('M10 -6h16v6h-19q0 -5 3 -6ZM30 -6h16v6h-19q0 -5 3 -6Z','#2a1338')
    s.path('M8 -82Q10 -90 28 -90Q48 -90 50 -82L54 -26H6Z','#2f8fe8'); s.path('M36 -90Q48 -89 50 -82L54 -26H38Z','#1f66b8'); s.circle(18,-48,3.4,'#ffd23f'); s.circle(27,-40,3,'#ff5a7a'); s.circle(16,-36,2.600,'#ffffff')
    s.path('M44 -78Q58 -66 66 -74',stroke='#1f66b8',sw=11); s.circle(68,-75,6,SK); s.line(66,-72,82,-84,'#fff3d0',4); s.circle(83,-85,4,'#e8303f')
    s.path('M12 -78Q0 -60 12 -52',stroke='#2f8fe8',sw=11); s.circle(14,-51,6,SK); s.ellipse(12,-46,15,8,'#e9c08a');
    for x,q in ((4,'#e8303f'),(11,'#ffd23f'),(18,'#2ec4d6')): s.circle(x,-47,2.800,q)
    hd(29,-106,.95,SK,'#2b1338','bob','open','smile',turn=1); s.path('M6 -118C6 -140 46 -142 52 -124C54 -116 40 -118 6 -118Z','#e8303f'); s.circle(30,-137,3.4,'#a5162f')
    for x,q in ((134,'#ff5fa8'),(156,'#ffd23f')): s.rect(x-10,-20,20,20,'#e9e0fb',r=3); s.rect(x+3,-20,7,20,'#bfaee0',r=3); s.ellipse(x,-20,10,3.600,q); s.path(f'M{x-8} -19v7q2 3 4 0v-6',q)
for (f,k),fn in {(0,0):grandma,(0,1):cat_sofa,(0,2):dancer,(1,0):bed,(1,1):dog_rug,(1,2):hammock,(2,0):cook,(2,1):blocks,(2,2):painter}.items():
    with s.at(RX[k]+10,FY[f]+RH-13,{painter:.92,cat_sofa:.90}.get(fn,1)): fn()
for k in range(3): s.rect(RX[k],FY[1],RWS[k],RH,'#1d1552',opacity=.42)     # lights out on the middle floor

# ================================================================== the basement: here the reading is done, and that is the hard part
def gear():
    # fuse box and the cable that feeds the dials
    d=f'M330 852V{FL-10}Q330 {FL+16} 356 {FL+16}H1300'; s.path(f'M334 852V{FL-6}Q334 {FL+21} 360 {FL+21}H1304',stroke=NIGHT,sw=11,opacity=.25); s.path(d,stroke='#b8401f',sw=12); s.path(d,stroke='#ff8a4a',sw=7)
    s.rect(262+7,738+10,136,122,NIGHT,r=12,opacity=.35); s.rect(262,738,136,122,'#7f8fd0',r=12); s.path('M356 738H386a12 12 0 0 1 12 12V848a12 12 0 0 1 -12 12H366Z','#5d6db4'); s.rect(273,749,114,100,'#c3cdf5',r=7); s.path('M282 790V762a6 6 0 0 1 6 -6H312',stroke='#ffffff',sw=5)
    s.path('M330 762L364 822Q367 828 360 828H300Q293 828 296 822Z','#ffd23f',INK,5); s.path('M334 774L318 800H329L324 820L343 794H332Z',INK)
    s.rect(312,832,36,24,'#5d6db4',r=5)
    for x in (300,): s.circle(x,840,4.500,'#7ddc6b'); s.circle(x+60,840,4.500,'#ff5a4a')
    # broom, toolbox, mouse
    s.line(243,742,236,900,'#c98a4b',8); s.poly([(222,896),(250,898),(262,946),(212,946)],'#ffcf5a'); s.path('M226 910L220 944M236 910L234 944M246 910L250 944',stroke='#d9952f',sw=3); s.rect(222,892,29,9,'#e8303f',r=3)
    s.ellipse(424,FL+22,58,8,NIGHT,opacity=.28); s.rect(376,FL-26,96,46,'#b01f3c',r=6); s.rect(372,FL-28,94,46,'#ef3f4d',r=6); s.rect(372,FL-28,94,14,'#ff7a78',r=6); s.path(f'M396 {FL-28}V{FL-42}H442V{FL-28}',stroke='#5a2f5e',sw=7); s.rect(411,FL-20,17,13,'#ffd23f',r=3)
    s.ellipse(1106,FL+26,34,6,NIGHT,opacity=.28); s.path(f'M1078 {FL+20}Q1052 {FL+24} 1056 {FL+6}',stroke='#ff9fb8',sw=4); s.path(f'M1074 {FL+25}C1074 {FL-2} 1098 {FL-10} 1118 {FL+2}L1140 {FL+17}Q1140 {FL+25} 1130 {FL+25}Z','#cfc6ea'); s.path(f'M1096 {FL+25}Q1110 {FL+12} 1140 {FL+17}Q1140 {FL+25} 1130 {FL+25}Z','#a99bd0'); s.circle(1110,FL-4,10,'#cfc6ea'); s.circle(1110,FL-4,5.500,'#ff9fb8'); s.circle(1124,FL+8,2.600,NIGHT); s.circle(1141,FL+17,3,'#ff7a9c')
gear()

# ================================================================== pipes
def supply(f):
    """the blue pipe that runs in along a floor; grey when the floor is switched off"""
    y=FY[f]+7; h=25; x1=RX[2]+KX+34; on=ON[f]; a,b,d=(W1,W2,W3) if on else ('#a99bc8','#83749f','#5f5280')
    s.rect(-10,y+5,x1+10,h,NIGHT,r=8,opacity=.25); s.rect(-10,y,x1+10,h,s.grad(a,b,d),r=8); s.rect(-10,y+5,x1+4,4,W0 if on else '#cbbfe2',r=2,opacity=.9)
    if on:
        for x in (20,*range(252,x1-60,130)): s.path(f'M{x} {y+8}l7 5.5l-7 5.500M{x+14} {y+8}l7 5.5l-7 5.5',stroke='#ffffff',sw=4)
    for x in [XL-4]+[RX[k]+RWS[k]-3 for k in range(2)]+[x1-12]: s.rect(x,y-5,18,h+10,G2,r=4); s.rect(x,y-5,8,h+10,G1,r=4)
TOP=FY[0]+118                                                   # the glass starts just above the first funnel
def tube_back(k):
    """a glass drainpipe, from the top floor down to the dial"""
    x=RX[k]+TX; s.rect(x-TH+7,TOP+8,2*TH,BY+66-TOP,NIGHT,opacity=.20); s.rect(x-TH,TOP,2*TH,BY+66-TOP,'#24338f',r=8,opacity=.66)
def tube_front(k):
    x=RX[k]+TX
    for q in (-1,1): s.rect(x+q*TH-3,TOP,6,BY+60-TOP,'#b9ecfa')
    s.rect(x-TH+7,TOP+14,8,BY+36-TOP,'#ffffff',r=4,opacity=.34); s.rect(x+TH-13,TOP+14,4,BY+36-TOP,'#ffffff',r=2,opacity=.28)
    for y in (TOP-4,FY[0]+RH-1,FY[1]+RH-1,GY+1): s.rect(x-TH-9,y,2*TH+18,20,G3,r=6); s.rect(x-TH-9,y,2*TH+18,15,G2,r=6); s.rect(x-TH-9,y,2*TH+18,6,G1,r=3); s.circle(x-TH,y+9,3,G3); s.circle(x+TH,y+9,3,G3)
def lane(f,k):
    """x of the stream from floor f inside drainpipe k: streams lie side by side, so their widths add up"""
    right=RX[k]+TX+TOTAL[k]*U/2
    for g in range(3):
        w=NUM[g][k]*U if ON[g] else 0
        if g==f: return right-w/2,w
        right-=w
def stream(f,k):
    n=NUM[f][k]
    if not ON[f] or not n: return
    x0=RX[k]+NX; y=FY[f]; xs,w=lane(f,k); q,hi=((W1,'#ffffff') if f==0 else ('#2aa9f7','#c9f1ff')); yb=BY+66
    d=lambda dx: f'M{f1(x0+dx)} {y+88}V{y+138}C{f1(x0+dx)} {y+176} {f1(xs+dx)} {y+156} {f1(xs+dx)} {y+206}V{yb}'
    s.path(d(0),stroke=darken(q,.25),sw=w+5,cap='butt'); s.path(d(0),stroke=q,sw=w,cap='butt'); s.path(d(-w/2+3.5),stroke=hi,sw=3.6,cap='butt',opacity=.95)
    if n>1: s.path(d(w*.10),stroke=hi,sw=3,dash='34 26',cap='butt',opacity=.75)
    if n>2: s.path(d(w*.32),stroke=hi,sw=3,dash='22 40',cap='butt',opacity=.65)
def funnel(f,k,front):
    x,y=RX[k],FY[f]; on=ON[f]; a,b,d=(G1,G2,G3) if on else ('#8f7a7a','#6d5a68','#4a3a52'); e=x+TX-TH; l=x+NX-39
    if not front: s.path(f'M{l} {y+146}H{e+7}V{y+200}H{e-3}C{e-14} {y+186} {l+8} {y+182} {l} {y+146}Z','#24338f' if on else '#1a1650'); return
    s.path(f'M{l} {y+148}C{l+8} {y+184} {e-16} {y+188} {e-1} {y+202}',stroke=d,sw=11,cap='butt'); s.path(f'M{l} {y+146}C{l+8} {y+182} {e-16} {y+186} {e-1} {y+200}',stroke=a,sw=5,cap='butt')
    s.rect(l-8,y+141,e-l+11,11,d,r=5); s.rect(l-8,y+140,e-l+11,6,a,r=3)
def tap(f,k):
    x,y=RX[k],FY[f]; n=NUM[f][k]; on=ON[f]; g0,g1,g2,g3=(G0,G1,G2,G3) if on else ('#b5a08a','#93807c','#705d6c','#4c3d55'); kx,ky=x+KX,y+72; mx=x+NX
    s.rect(kx-14,y+28,28,26,g3,r=4); s.rect(kx-14,y+28,18,26,g1,r=4); s.rect(kx-21,y+31,42,9,g2,r=4)
    ln(f'M{kx+4} {y+70}H{mx-17}Q{mx} {y+70} {mx} {y+87}',NIGHT,40,opacity=.22,cap='butt')
    ln(f'M{kx} {y+64}H{mx-17}Q{mx} {y+64} {mx} {y+82}',g3,42,cap='butt'); ln(f'M{kx} {y+63}H{mx-18}Q{mx-2} {y+63} {mx-2} {y+82}',g2,36,cap='butt'); ln(f'M{kx} {y+56}H{mx-17}Q{mx+4} {y+56} {mx+4} {y+82}',g1,20,cap='butt'); ln(f'M{kx+30} {y+50}H{mx-14}Q{mx-2} {y+50} {mx+5} {y+58}',g0,5)
    s.rect(mx-31,y+81,62,13,g3,r=6); s.rect(mx-31,y+81,62,9,g1,r=4.5); s.rect(mx-25,y+83,22,3.4,g0,r=1.7)
    # the handle: a wheel with the stored number, 0 to 3
    a0=rad(12*n); w=lambda r0,dx,dy:'M'+'L'.join(f'{f1(kx+dx+(r0+3.6*cos(8*(t-a0)))*cos(t))} {f1(ky+dy+(r0+3.6*cos(8*(t-a0)))*sin(t))}' for t in [2*math.pi*j/96 for j in range(96)])+'Z'
    s.path(w(38,3,5),NIGHT,opacity=.30); s.path(w(38,0,0),g3); s.path(w(36.5,-1,-2),g1); s.path(f'M{kx-33} {ky-12}A35 35 0 0 1 {kx-12} {ky-33}',stroke=g0,sw=4)
    s.circle(kx,ky,28.5,g3); s.circle(kx,ky,27,'#ffffff' if on else '#a79ccf'); s.path(f'M{kx-20} {ky-6}a22 22 0 0 1 13 -14',stroke='#e4dcf7' if on else '#c9c0e6',sw=4)
    s.label(kx,ky+1,str(n),size=47,weight=900,color=INK)
for k in range(3): tube_back(k)
for f in range(3):
    for k in range(3): funnel(f,k,False)
for k in range(3):
    for f in range(3): stream(f,k)
for k in range(3): tube_front(k)
for f in range(3):
    for k in range(3): funnel(f,k,True)
for f in range(3): supply(f)
for f in range(3):
    for k in range(3): tap(f,k)

# ================================================================== valves on the left: a lever along the pipe is open, a lever across it is shut
def valve(f):
    x,y=112,FY[f]+19; on=ON[f]; q,qd,ql=('#4fd06a','#23934a','#b9f5c0') if on else ('#ef3f4d','#b01f3c','#ffa8a8')
    s.rect(x-44+4,y-24+6,88,50,NIGHT,r=12,opacity=.3); s.rect(x-44,y-24,88,48,G3,r=12); s.rect(x-44,y-24,88,42,G2,r=12); s.rect(x-38,y-20,76,9,G1,r=4)
    with s.at(x,y,1,0 if on else -90):
        s.rect(-16,-9+4,96,20,NIGHT,r=10,opacity=.3); s.rect(-16,-11,96,20,qd,r=10); s.rect(-16,-11,96,15,q,r=8); s.rect(6,-8,60,5,ql,r=2.5)
    s.circle(x,y,19,qd); s.circle(x-1,y-1.5,16.5,q); s.path(f'M{x-11} {y-3}a12 12 0 0 1 7 -9',stroke=ql,sw=4)
for f in range(3): valve(f)

# ================================================================== dials: one lit step for each step of water
def dial(k):
    x,y,r=RX[k]+TX,828,82; n=TOTAL[k]
    s.rect(x-22,y+r-8,44,FL-y-r+22,G3,r=4); s.rect(x-22,y+r-8,28,FL-y-r+22,G2,r=4); s.rect(x-34,FL+4,68,12,G3,r=5)
    s.circle(x+7,y+10,r+4,NIGHT,opacity=.35); s.circle(x,y,r+4,G3); s.circle(x-1.5,y-2,r+1,G1); s.path(f'M{x-r+9} {y-22}A{r} {r} 0 0 1 {x-20} {y-r+7}',stroke=G0,sw=7); s.circle(x,y,r-11,G3); s.circle(x,y,r-14,'#fff8ec')
    A=lambda i:rad(150+40*i)
    for i in range(6):
        a0,a1=A(i)+.045,A(i+1)-.045; ro,ri=r-19,r-42; p=[(x+ro*cos(a0+(a1-a0)*j/6),y+ro*sin(a0+(a1-a0)*j/6)) for j in range(7)]+[(x+ri*cos(a1-(a1-a0)*j/6),y+ri*sin(a1-(a1-a0)*j/6)) for j in range(7)]
        s.poly(p,W2 if i<n else '#e3d5e6')
    a=A(n); s.poly([(x+52*cos(a),y+52*sin(a)),(x+8*cos(a+1.57),y+8*sin(a+1.57)),(x-14*cos(a),y-14*sin(a)),(x+8*cos(a-1.57),y+8*sin(a-1.57))],'#e8242f'); s.circle(x,y,10,INK); s.circle(x-2.5,y-3,3.4,'#a99bd0')
    s.rect(x-TH-10,BY+44,2*TH+20,22,G3,r=6); s.rect(x-TH-10,BY+44,2*TH+20,16,G2,r=6); s.rect(x-TH-10,BY+44,2*TH+20,6,G1,r=3)
for k in range(3): dial(k)

def chip():
    X,Y,Z=735,836,184; G='#7ddc6b'
    s.ellipse(X+8,Y+.80*Z,112,15,INK,opacity=.30)
    s.chip(X,Y,Z,pose='stand',mood='happy',color=G,shoes='#ff7a4d',shadow=False,arms=False,look=(6,-3))
    with s.at(X,Y,Z/200):                                        # plumber's cap with a drop on it
        C='M-90 -80C-92 -140 -60 -158 0 -158S92 -140 90 -80Q0 -100 -90 -80Z'; s.path(C,'#ff7a3d'); inside(C,('M30 -170C70 -140 84 -110 60 -70H110V-170Z','#d4521f'),('M-24 -170Q-36 -130 -34 -80H-26Q-28 -130 -16 -170Z','#d4521f',.6)); s.path('M-70 -112a56 40 0 0 1 32 -30',stroke='#ffc08a',sw=7)
        s.path('M-93 -85Q0 -112 93 -85Q128 -78 134 -62Q60 -82 -88 -71Z','#b8401f'); s.circle(0,-127,17,'#fff6e6'); s.path('M0 -139C8 -129 10 -125 10 -121A10 10 0 0 1 -10 -121C-10 -125 -8 -129 0 -139Z','#1fb4f0')
    for x,y,k in ((X-116,Y-74,1),(X-132,Y-46,.7)): s.path(f'M{x} {y}C{f1(x+7*k)} {f1(y+10*k)} {f1(x+9*k)} {f1(y+15*k)} {f1(x+9*k)} {f1(y+19*k)}A{f1(9*k)} {f1(9*k)} 0 0 1 {f1(x-9*k)} {f1(y+19*k)}C{f1(x-9*k)} {f1(y+15*k)} {f1(x-7*k)} {f1(y+10*k)} {x} {y}Z','#bff3ff')
    # clipboard: one stroke for each lit step
    s.arm(X-.47*Z,Y+.12*Z,X-.80*Z,Y+.34*Z,X-.56*Z,Y+.545*Z,Z,color=G)
    with s.at(X-102,Y+52,1,-9):
        s.rect(-45+5,-54+8,90,112,NIGHT,r=9,opacity=.3); s.rect(-45,-54,90,112,'#a8673f',r=9); s.rect(-37,-44,74,96,'#fffaf0',r=4); s.rect(-20,-61,40,15,'#8f7ad0',r=5); s.rect(-20,-61,40,6,'#d9ccf5',r=3)
        for j,n in enumerate(TOTAL[:2]):
            for i in range(n): s.line(-24+i*13,-32+j*30,-26+i*13,-12+j*30,INK,5)
        for j in range(3): s.line(-28,-6+j*30,28,-6+j*30,'#d8c2e6',3)
    s.glove(X-.56*Z,Y+.545*Z,Z)
    hx,hy=X+.60*Z,Y+.06*Z                                        # pencil points at the dial
    with s.at(hx,hy,1,38): s.rect(-6,-52,12,72,'#ffd23f',r=2); s.rect(1,-52,5,72,'#e39a1c'); s.poly([(-6,-52),(6,-52),(0,-70)],'#ffe3b8'); s.poly([(-2.200,-63),(2.200,-63),(0,-70)],INK); s.rect(-6,14,12,9,'#ff7a9c',r=2)
    s.arm(X+.47*Z,Y+.12*Z,X+.66*Z,Y+.30*Z,hx,hy,Z,color=G); s.glove(hx,hy,Z)
chip()

# ================================================================== words
s.label(108,170,'Water in',size=39,color='#ffffff',weight=800)
s.label(160,262,'Off',size=38,color='#ffffff',weight=800)
s.label(RX[1]+13,FY[0]+67,'Stored\nnumber',size=32,color=INK,weight=800,anchor='start',lh=1.0)
s.label(1118,744,'Streams\nadd up',size=38,color='#ffffff',weight=800); s.arrow(1194,744,1262,718,color='#ffe14d',sw=11,curve=10)
s.rect(1036+5,816+8,162,96,NIGHT,r=12,opacity=.35); s.rect(1036,816,162,96,'#ffd23f',r=12); s.rect(1042,822,150,84,'#fff3b8',r=8); s.label(1117,864,'Read\nthe total',size=34,color=INK,weight=800); s.arrow(1202,864,1232,850,color='#ffe14d',sw=11)
s.save('/home/user/sky-book/art/utah-srikumar-2.svg')
