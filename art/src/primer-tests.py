import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('primer-tests','tangerine',title='An exam hall, and one robot with the answers in its pocket',
  desc='A sunny exam hall full of robots at desks. On the left Chip, a small blue GPU character, puzzles over question four. On the right a big purple robot peeks at a yellow sheet marked Answers in its chest pocket, where the examiner behind it cannot see. A board on the wall lights 76 of 100 squares: the score to beat.')
c=s.c; INK=c.ink; cos,sin,rad=math.cos,math.sin,math.radians

# ================================================================== one-point perspective
VX,VY=780,262                       # vanishing point = the examiner's eye level
FLOOR,DESK=830,500                  # how far floor and desk tops lie below the eye line, at depth 1
LX,RX=-1840,1650                    # side walls
BACK=4.6; F=1040                    # depth of the back wall; canvas units per unit of depth, at depth 1
def P(X,Y,Z): return (VX+X/Z,VY+Y/Z)
def quad(pts,fill,**k): return s.poly([P(*p) for p in pts],fill,**k)
def pathd(pts): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+'Z'
def hull(pts):
    pts=sorted(set(pts)); cr=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); out=[]
    for seq in (pts,pts[::-1]):
        h=[]
        for p in seq:
            while len(h)>1 and cr(h[-2],h[-1],p)<=0: h.pop()
            h.append(p)
        out+=h[:-1]
    return out

# ================================================================== the hall
bx0,by1=P(LX,FLOOR,BACK); bx1,_=P(RX,FLOOR,BACK); zl=(-LX)/(VX+4); zr=RX/(1604-VX)
s.rect(bx0-2,-2,bx1-bx0+4,by1+4,s.grad('#e8453f','#ff8a45','#ffab5c'))
s.poly([(-4,-4),(bx0,-4),(bx0,by1),P(LX,FLOOR,zl)],s.grad('#a92457','#d63f48','#ea5f3c'))
s.poly([(1604,-4),(bx1,-4),(bx1,by1),P(RX,FLOOR,zr)],s.grad('#e4483f','#ff8142','#ffa758'))
def band(y0,y1,cl,cb,cr):           # wooden wainscot running round the hall
    quad([(LX,y0,zl),(LX,y0,BACK),(LX,y1,BACK),(LX,y1,zl)],cl); quad([(LX,y0,BACK),(RX,y0,BACK),(RX,y1,BACK),(LX,y1,BACK)],cb); quad([(RX,y0,zr),(RX,y0,BACK),(RX,y1,BACK),(RX,y1,zr)],cr)
band(150,FLOOR,'#7a1d4c','#8f2850','#a3324f'); band(120,165,'#f08a4a','#ffc06a','#ffd08a')
def window(X,z0,z1,glass,frame,mull,sill=90,spring=-430):
    zm,h=(z0+z1)/2,(z1-z0)/2
    def arch(g):
        hh=h+g; return [P(X,sill+g*F*.6,z0-g)]+[P(X,spring-hh*F*sin(t),zm-hh*cos(t)) for t in [math.pi*k/60 for k in range(61)]]+[P(X,sill+g*F*.6,z1+g)]
    s.poly(arch(.07),frame); s.poly(arch(0),glass)
    for k in (1/3,2/3):
        z=z0+(z1-z0)*k; top=spring-h*F*math.sqrt(max(0,1-((z-zm)/h)**2)); s.line(*P(X,sill,z),*P(X,top,z),mull,16/z)
    for y in (-140,spring): s.line(*P(X,y,z0),*P(X,y,z1),mull,16/zm)
WIN=((3.62,4.25),(2.6,3.24))
for z0,z1 in WIN: window(LX,z0,z1,s.grad('#fffbe0','#ffe891'),'#ffd08a','#e2703f')
window(RX,1.98,2.68,s.grad('#ffd98a','#ffc06a'),'#ffd9a0','#e8703c')
# golden floor tiles running to the vanishing point
s.poly([P(LX,FLOOR,zl),(bx0,by1),(bx1,by1),P(RX,FLOOR,zr),(1604,1004),(-4,1004)],s.grad('#ffc573','#ffa64f','#f98a45'))
d='';T=240;st=T/F
for j in range(int((BACK-1)/st)+1):
    z0=1+j*st; z1=min(BACK,z0+st)
    for i in range(int((RX-LX)/T)+1):
        if (i+j)%2: a=LX+i*T; b=min(RX,a+T); d+=pathd([P(a,FLOOR,z0),P(b,FLOOR,z0),P(b,FLOOR,z1),P(a,FLOOR,z1)])
s.path(d,'#f07a3d',opacity=.45)
# sunlight: beams from the left windows and the bright patches where they land
for z0,z1 in WIN:
    zm,h=(z0+z1)/2,(z1-z0)/2; win=[(90,z0)]+[(-430-h*F*sin(t),zm-h*cos(t)) for t in [math.pi*k/30 for k in range(31)]]+[(90,z1)]
    land=[P(LX+(FLOOR-Y)*1.2,FLOOR,z-(FLOOR-Y)*.00045) for Y,z in win]; s.poly(land,'#fff3b8',opacity=.7); s.poly(hull([P(LX,Y,z) for Y,z in win]+land),'#ffcf6b',opacity=.2)

# ================================================================== back wall: clock, and the score to beat (100 squares, 76 lit)
qx,qy,qr=457,134,49
s.circle(qx+5,qy+8,qr+9,NIGHT,opacity=.22); s.circle(qx,qy,qr+9,INK); s.circle(qx,qy,qr-1,'#fff8ea'); s.path(f'M{f1(qx+qr*.5)} {f1(qy-qr*.84)}A{qr-1} {qr-1} 0 0 1 {f1(qx-qr*.5)} {f1(qy+qr*.84)}A{qr*1.5} {qr*1.5} 0 0 0 {f1(qx+qr*.5)} {f1(qy-qr*.84)}Z','#ffe3bd')
for k in range(12):
    a=rad(k*30); r0=qr*(.74 if k%3 else .66); s.line(qx+r0*cos(a),qy+r0*sin(a),qx+qr*.86*cos(a),qy+qr*.86*sin(a),INK,3.4 if k%3 else 6)
s.line(qx,qy,qx-19,qy-17,INK,8); s.line(qx,qy,qx+10,qy-32,INK,6); s.line(qx-6,qy+12,qx+12,qy-24,'#e8325c',3); s.circle(qx,qy,6,'#e8325c')
B0,B1,B2,B3=534,28,448,224
s.rect(B0+7,B1+11,B2,B3,NIGHT,r=20,opacity=.24); s.rect(B0,B1,B2,B3,'#ffc24a',r=20); s.path(f'M{B0+B2-20} {B1}a20 20 0 0 1 20 20V{B1+B3-20}a20 20 0 0 1 -20 20H{B0+20}a20 20 0 0 1 -16 -8H{B0+B2-9}V{B1}Z','#e08f2c'); s.rect(B0+11,B1+11,B2-22,B3-22,'#43123f',r=12)
g=18.4
for k in range(100):
    i,j=k%10,k//10; x,y=B0+25+i*g,B1+21+j*g; on=k<76
    s.rect(x,y,g-3.4,g-3.4,'#ffe14d' if on else '#7c3a6c',r=3)
    if on: s.rect(x+2.5,y+2.5,5.5,3,'#fffbd6',r=1.5)
bxm=B0+25+10*g+(B2-11-25-10*g)/2-2
s.prop('star',bxm,B1+46,50); s.label(bxm,B1+97,'Score to beat',size=34,color='#ffd9a0',weight=700); s.label(bxm,B1+154,'76 / 100',size=56,color='#ffffff',weight=800)

# ================================================================== the other students
HAZE='#ff9a56'
def pupil(X,Z,kind,col,haze=0,eyes='down',mouth='flat',arm=None):
    q=lambda h: mix(h,HAZE,haze) if haze else h
    x,y=P(X,DESK,Z); k=1/Z; hw=205; zf=Z-.2
    col=q(col); dk=darken(col,.25); lt=lighten(col,.35); scr=q('#33123f'); glow=q('#c9fff2'); am=darken(col,.12); wood=q('#a8453a')
    fx,fy=P(X,FLOOR,Z-.05); s.ellipse(fx,fy,hw*1.05*k,24*k,NIGHT,opacity=.16)
    with s.at(x,y,k):               # stool, body, knees, shins, shoes
        for v in (-80,80): s.line(v,130,v*1.08,306,wood,13)
        s.rect(-96,122,192,20,wood,r=8)
        if arm=='head': s.path('M74 -96Q150 -150 96 -232',stroke=am,sw=24)
        s.rect(-84,-128,168,256,col,r=44); s.path('M84 -84V84A44 44 0 0 1 40 128H-20C30 60 62 -40 60 -124Q84 -116 84 -84Z',dk)
        for v in (-1,1): s.rect(v*36-17,130,34,160,dk,r=10); s.rect(v*36-30,88,60,58,am if v<0 else dk,r=26); s.rect(v*36-30,278,60,30,q('#5a1a44'),r=13)
        s.rect(-20,-152,40,30,q('#ffe0b8')); ey,my=-218,-174
        if kind=='round':
            s.line(0,-300,0,-326,dk,9); s.circle(0,-332,13,q('#ffe14d')); s.circle(0,-224,82,col); s.path('M58 -282A82 82 0 0 1 -30 -147A110 110 0 0 0 58 -282Z',dk); s.path('M-58 -240a62 62 0 0 1 34 -44',stroke=lt,sw=9)
            s.rect(-60,-254,120,62,scr,r=31); ey,my=-224,-170
        elif kind=='tv':
            s.line(-14,-296,-46,-338,dk,8); s.line(14,-296,46,-338,dk,8); s.circle(-46,-340,9,q('#ff6b8f')); s.circle(46,-340,9,q('#ff6b8f'))
            s.rect(-98,-298,196,148,col,r=26); s.path('M98 -270V-176a26 26 0 0 1 -26 26H-60C30 -170 80 -220 84 -294Q98 -288 98 -270Z',dk); s.path('M-82 -260a24 24 0 0 1 20 -22',stroke=lt,sw=9); s.rect(-74,-276,148,104,scr,r=20); ey,my=-232,-196
        elif kind=='dome':
            s.path('M-92 -152V-206A92 92 0 0 1 92 -206V-152Z',col); s.path('M56 -278A92 92 0 0 1 92 -206V-152H10C50 -180 66 -230 56 -278Z',dk); s.path('M-68 -224a66 66 0 0 1 34 -48',stroke=lt,sw=9); s.rect(-102,-160,204,20,q('#ffe0b8'),r=10); s.rect(-62,-256,124,60,scr,r=30); ey,my=-227,-178
        elif kind=='cat':
            s.poly([(-88,-236),(-78,-330),(-22,-290)],col); s.poly([(88,-236),(78,-330),(22,-290)],dk); s.rect(-94,-296,188,146,col,r=58); s.path('M94 -240V-206A56 56 0 0 1 38 -150H-30C40 -170 70 -230 66 -286A58 58 0 0 1 94 -240Z',dk); s.path('M-74 -238a40 40 0 0 1 28 -38',stroke=lt,sw=9); s.rect(-64,-262,128,62,scr,r=31); ey,my=-232,-176
        elif kind=='can':
            s.rect(-14,-322,28,30,dk,r=6); s.poly([(-70,-300),(70,-300),(92,-150),(-92,-150)],col); s.poly([(38,-300),(70,-300),(92,-150),(16,-150)],dk); s.line(-58,-278,-66,-214,lt,9); s.rect(-62,-270,124,64,scr,r=18); ey,my=-238,-178
        for sx in (-1,1):
            e=sx*27
            if eyes=='down': s.path(f'M{e-13} {ey-3}q13 15 26 0',stroke=glow,sw=9)
            elif eyes=='up': s.circle(e+3,ey-7,11,glow)
            elif eyes=='read': s.ellipse(e,ey+7,10,12,glow)
        mc=glow if kind=='tv' else darken(col,.6)
        s.path({'flat':f'M-13 {my}h26','smile':f'M-16 {my-3}q16 15 32 0','o':f'M-6 {my}a6 7 0 1 0 12 0a6 7 0 1 0 -12 0Z','wave':f'M-18 {my+2}q9 -9 18 0t18 0'}[mouth],mc if mouth=='o' else 'none',mc,7)
    for sx in (-1,1): a,b=P(X+sx*hw*.86,DESK,zf),P(X+sx*hw*.86,FLOOR,zf); s.line(*a,*b,q('#8a2a4c'),15*k)
    quad([(X-hw,DESK,Z),(X+hw,DESK,Z),(X+hw,DESK,zf),(X-hw,DESK,zf)],q('#ffcf7d')); a,b=P(X-hw,DESK,zf),P(X+hw,DESK,zf); s.rect(a[0],a[1],b[0]-a[0],24*k,q('#c25a35'))
    quad([(X-62,DESK,Z-.03),(X+62,DESK,Z-.03),(X+62,DESK,zf+.02),(X-62,DESK,zf+.02)],q('#fffaf0'))
    with s.at(x,y,k):
        for sx in (-1,1):
            if sx==1 and arm=='head': s.circle(92,-236,17,q('#ffffff')); continue
            s.path(f'M{sx*80} -92Q{sx*124} -20 {sx*66} 8',stroke=am,sw=24)
            if sx==1: s.line(66,2,102,-56,q('#e8325c'),11)
            s.circle(sx*62,9,17,q('#ffffff'))
pupil(-560,3.75,'dome','#ff7ab8',.42); pupil(330,3.75,'round','#ffe14d',.42,mouth='smile'); pupil(-300,3.75,'tv','#4fd18b',.42)
pupil(330,2.85,'cat','#ff6b8f',.26,'down','wave'); pupil(-330,2.85,'can','#6b8cff',.26,'down','o')
pupil(-1275,1.95,'tv','#ffd23f',.08,'up','wave'); pupil(1330,1.85,'dome','#5b93ff',.06,'up','o',arm='head')
pupil(-345,1.95,'round','#3fcf8e',.08,'read','smile'); pupil(300,1.95,'can','#ff6fa8',.08,'down','flat')

# ================================================================== the examiner in the aisle: she can see only the robot's back
tx0,ty0=P(-10,FLOOR,2.04)
s.ellipse(tx0+12,ty0+2,74,13,NIGHT,opacity=.22)
with s.at(tx0,ty0,.95):
    skin,skd='#9a5f3e','#7b4730'; g1,g2='#2f56c9','#213c95'; hair='#2a1230'
    for sx in (-1,1): s.rect(sx*20-9,-66,18,58,skin if sx<0 else skd); s.path(f'M{sx*20-12} -12h24q14 4 16 14h-40Z','#3a0f2c')
    s.path('M-44 -170C-58 -120 -64 -90 -66 -58H66C64 -90 58 -120 44 -170Z','#24a87a'); s.path('M18 -170H44C58 -120 64 -90 66 -58H34Z','#177a5c')
    s.path('M-52 -248Q-56 -262 -30 -264H30Q56 -262 52 -248L46 -160H-46Z',g1); s.path('M52 -248L46 -160H8C30 -190 34 -230 30 -264Q56 -262 52 -248Z',g2)
    s.poly([(-16,-265),(16,-265),(0,-226)],'#ffffff'); s.rect(-11,-282,22,24,skd,r=6)
    s.circle(4,-374,24,hair); s.path('M-8 -390a18 18 0 0 1 14 -5',stroke='#5a3566',sw=5); s.ellipse(0,-322,45,48,hair); s.ellipse(0,-312,37,42,skin)
    s.path('M-39 -316C-38 -352 -12 -358 4 -356C28 -354 40 -336 39 -314C36 -330 26 -343 12 -346C-2 -336 -20 -326 -39 -316Z',hair)
    for sx in (-1,1): s.circle(sx*16+1,-309,12.5,'#ffffff',stroke='#ff5f8f',sw=4); s.circle(sx*16+6,-308,5.6,NIGHT)
    s.line(-3,-310,5,-310,'#ff5f8f',4); s.path('M7 -330q11 -8 21 1',stroke=hair,sw=5); s.path('M-25 -325l17 3',stroke=hair,sw=5); s.path('M-7 -285q11 2 20 -5',stroke='#5a2a1e',sw=4.5)
    s.path('M-48 -246Q-84 -200 -40 -178',stroke=g1,sw=22); s.path('M48 -246Q84 -196 38 -176',stroke=g2,sw=22)
    with s.at(0,-190,1,-6): s.rect(-32,-38,64,80,'#c2602f',r=6); s.rect(-26,-28,52,64,'#fff8ea',r=3); s.rect(-13,-44,26,12,'#ffd23f',r=4); [s.rect(-18,-16+j*13,36 if j%2 else 28,5,'#e2a98e',r=2) for j in range(4)]
    s.circle(-34,-178,11,skin); s.circle(35,-176,11,skin)

# ================================================================== floor sign in the aisle
fx,fy=P(-6,FLOOR,1.2); fy=round(fy)
s.poly([(fx-120,fy+4),(fx+120,fy+4),(fx+196,fy+26),(fx-70,fy+26)],NIGHT,opacity=.2)
s.poly([(fx+70,fy-250),(fx+98,fy-250),(fx+158,fy-10),(fx+136,fy-6)],'#7a3524')
for sx in (-1,1): s.poly([(fx+sx*96-11,fy-40),(fx+sx*96+11,fy-40),(fx+sx*104+11,fy+8),(fx+sx*104-11,fy+8)],'#c2602f')
s.poly([(fx-112,fy-256),(fx+112,fy-256),(fx+126,fy-22),(fx-126,fy-22)],'#ffd98a'); s.poly([(fx+100,fy-256),(fx+112,fy-256),(fx+126,fy-22),(fx-126,fy-22),(fx-125,fy-34),(fx+112,fy-34)],'#e39a4c')
s.poly([(fx-98,fy-242),(fx+98,fy-242),(fx+110,fy-36),(fx-110,fy-36)],'#0f5f5a'); s.path(f'M{f1(fx-88)} {fy-206}L{f1(fx-86)} {fy-230}H{f1(fx-58)}',stroke='#4aa79d',sw=6)
s.label(fx,fy-186,'Shh!',size=52,color='#ffe14d',weight=800); s.label(fx,fy-102,'Exam',size=78,color='#ffffff',weight=900)
with s.at(616,958):                 # a crumpled first try
    s.ellipse(8,21,36,8,NIGHT,opacity=.22); s.path('M-30 2L-24 -14L-10 -18L-2 -28L14 -24L26 -14L25 -4L33 8L20 22L2 20L-14 24L-24 14Z','#fff4e2'); s.path('M14 -24L26 -14L25 -4L33 8L20 22L2 20L8 4L2 -8Z','#ecd0ba'); s.path('M8 4L25 -4L33 8L20 22Z','#d9b59e'); s.path('M-24 -14L-6 -2L2 -8M-6 -2L-14 24',stroke='#e3c4ad',sw=3.5)

# ================================================================== front row
ZB,ZF=1,.765
ANS=[1,0,1,2,3]                     # B A B C D: the same on the hidden sheet and on the robot's paper. Chip is stuck on number 4
TOP,FRONT,SIDE='#c23a63','#7d2150','#5a1440'
def desk(X0,X1):
    a,b=P(X0,DESK,ZF),P(X1,DESK,ZF); X=X1 if X1<0 else X0; at=lambda u:X0+(X1-X0)*u
    quad([(X,DESK,ZF),(X,DESK,ZB),(X,FLOOR,ZB),(X,FLOOR,ZF)],SIDE); s.rect(a[0],a[1],b[0]-a[0],1004-a[1],FRONT); quad([(X0,DESK,ZB),(X1,DESK,ZB),(X1,DESK,ZF),(X0,DESK,ZF)],TOP)
    for u,v in ((.56,.70),(.74,.77)): quad([(at(u),DESK,ZB),(at(v),DESK,ZB),(at(v-.18),DESK,ZF),(at(u-.18),DESK,ZF)],lighten(TOP,.2),opacity=.5)
    s.rect(a[0],a[1],b[0]-a[0],20,lighten(TOP,.38)); s.rect(a[0],a[1]+20,b[0]-a[0],10,darken(FRONT,.35))
def paper(X,Z,rot,filled,mark=None,w=184,h=190):
    """answer sheet lying on a desk; returns the place of bubble (column, row)"""
    ca,sa=cos(rad(rot)),sin(rad(rot)); M=lambda u,v: P(X+u*ca-v*sa,DESK,Z-(u*sa+v*ca)/F)
    q=[M(-w/2,-h/2),M(w/2,-h/2),M(w/2,h/2),M(-w/2,h/2)]; B=lambda i,j: M(-w*.315+i*w*.21,-h*.36+j*h*.18)
    s.poly([(x+7,y+8) for x,y in q],NIGHT,opacity=.28); s.poly(q,'#fffaf0')
    if mark is not None: v=-h*.36+mark*h*.18; s.poly([M(-w*.44,v-15),M(w*.44,v-15),M(w*.44,v+15),M(-w*.44,v+15)],'#ffe05c')        # the question being worked on
    for j in range(5):
        for i in range(4):
            x,y=B(i,j); on=filled.get(j)==i; s.ellipse(x,y,14.5,8.6,'#8f4bea' if on else ('#b98a12' if j==mark else '#cfa796'))
            if not on: s.ellipse(x,y,10.6,5.6,'#ffe05c' if j==mark else '#fffaf0')
    return B
def pencil(x,y,ang,L=170,w=19,col='#ffb02e'):
    """tip at x,y; ang = direction from the tip to the eraser"""
    with s.at(x,y,1,ang):
        s.poly([(0,0),(32,-w/2),(32,w/2)],'#ffe3bd'); s.poly([(0,0),(13,-w*.2),(13,w*.2)],INK); s.rect(30,-w/2,L-58,w,col); s.rect(30,-w/2,L-58,w*.34,lighten(col,.4)); s.rect(30,w*.2,L-58,w*.3,darken(col,.25)); s.rect(L-30,-w/2-1,13,w+2,'#d5cbee'); s.path(f'M{L-17} {-w/2}h9a8 8 0 0 1 8 8v{w-16}a8 8 0 0 1 -8 8h-9Z','#ff6f91')

# ---------- Chip, doing it the honest way
CX,CY,CS,LEAN=342,612,370,-5; K=CS/200; COL=c.a; ARM=darken(COL,.12)
loc=lambda x,y: (CX+K*(x*cos(rad(LEAN))-y*sin(rad(LEAN))),CY+K*(x*sin(rad(LEAN))+y*cos(rad(LEAN))))      # Chip's own coordinates, leaning on the chin hand
n=len(s.out); s.chip(CX,CY,CS,pose='stand',mood='happy',shoes='#ffe14d',shadow=False,rotate=LEAN); seg=s.out[n:]; del s.out[n:]; i=0
while i<len(seg):                   # keep the kit's body; arms and face are posed by hand below
    e=seg[i]
    if e.startswith(('<path d="M-96 18Q','<path d="M96 18Q')): i+=3
    elif e.startswith('<ellipse') and NIGHT in e: i+=2
    elif 'M-18 18q18 20 36 0' in e: i+=1
    else: s.out.append(e); i+=1
with s.at(CX,CY,K,LEAN):
    for sx in (-1,1): ex,ey=sx*23-5,-19; s.ellipse(ex,ey,11.5,16.5,NIGHT); s.circle(ex-4.5,ey-7.5,4.6,'#ffffff')
    s.path('M-42 -43q12 -11 27 -3',stroke=NIGHT,sw=5.5); s.path('M12 -46q12 -3 23 4',stroke=NIGHT,sw=5.5)
    s.path('M2 25q3 15 12 11q7 -5 2 -13Z','#ff7f9d'); s.path('M-12 27q13 -9 27 -4',stroke=NIGHT,sw=6)
    for x,y,z in ((84,-138,1),(107,-112,.76)): s.path(f'M{x} {y}q{-14*z} {20*z} 0 {27*z}q{14*z} {-7*z} 0 {-27*z}Z','#bff2ff')
desk(-680,-205); B=paper(-420,.882,-13,{0:ANS[0],1:ANS[1],2:ANS[2]},mark=3)
with s.at(CX,CY,K,LEAN): s.path('M-96 22C-146 32 -146 82 -112 84C-92 84 -76 70 -60 52',stroke=ARM,sw=17)      # elbow on the desk, chin in hand
s.glove(*loc(-60,51),CS)
(ax,ay),(bx,by)=B(1,3),B(2,3); tip=((ax+bx)/2-1,(ay+by)/2+2); PA=rad(-47); hx,hy=tip[0]+94*cos(PA),tip[1]+94*sin(PA)      # the pencil waits between B and C of question 4
shx,shy=loc(96,22); s.path(f'M{f1(shx)} {f1(shy)}C{f1(shx+50*K)} {f1(shy+18*K)} {f1(CX+158*K)} {f1(CY+108*K)} {f1(CX+108*K)} {f1(CY+117*K)}C{f1(CX+86*K)} {f1(CY+121*K)} {f1(hx+50)} {f1(hy+14)} {f1(hx+14)} {f1(hy+8)}',stroke=ARM,sw=17*K)
pencil(*tip,-47,L=172); s.glove(hx+6,hy+6,CS); s.path(f'M{f1(hx-13)} {f1(hy-9)}l11 22',stroke='#ffffff',sw=18); s.path(f'M{f1(hx-1)} {f1(hy-17)}q13 12 9 31q-3 10 -12 8',stroke='#d9d3ee',sw=5)
s.poly([(48,868),(114,860),(134,884),(68,892)],NIGHT,opacity=.2); ex,ey=40,842                          # rubber
s.poly([(ex,ey),(ex+62,ey-8),(ex+76,ey+12),(ex+14,ey+20)],'#ffa3b8'); s.poly([(ex+14,ey+20),(ex+76,ey+12),(ex+76,ey+26),(ex+14,ey+34)],'#ff7f9d'); s.poly([(ex,ey),(ex+14,ey+20),(ex+14,ey+34),(ex,ey+14)],'#e0668a')

# ---------- the big robot
R,Rd,Rl='#8f4bea','#6a2fc4','#b98cff'; HAND,HANDd='#ffc93d','#d98f1f'
def hose(d,col='#b98cff',sw=46):
    s.path(d,stroke=darken(col,.35),sw=sw+6); s.path(d,stroke=col,sw=sw); s.path(d,stroke=darken(col,.22),sw=sw,dash='7 17',cap='butt')
def shoulder(x,y): s.circle(x+3,y+5,35,'#4a1f96',opacity=.6); s.circle(x,y,34,'#7a3bd6'); s.circle(x,y,15,HAND); s.path(f'M{x-8} {y-5}a10 10 0 0 1 8 -6',stroke='#fff0b0',sw=5)
def lid(ex,ey,r,yl,yr,col): xl,xr=math.sqrt(r*r-yl*yl),math.sqrt(r*r-yr*yr); s.path(f'M{f1(ex-xl)} {f1(ey+yl)}A{r} {r} 0 0 1 {f1(ex+xr)} {f1(ey+yr)}Q{ex} {f1(ey+(yl+yr)/2+7)} {f1(ex-xl)} {f1(ey+yl)}Z',col)
ox,oy,ok=VX+446,764,1.06
with s.at(ox,oy,ok):
    s.rect(-48,-392,96,80,'#cdbdf7'); s.rect(-48,-370,96,10,'#a08bdc'); s.rect(-48,-348,96,10,'#a08bdc')
    s.path('M-172 -262a66 66 0 0 1 66 -66H106a66 66 0 0 1 66 66L196 60H-196Z',R); s.path('M106 -328a66 66 0 0 1 66 66L196 60H70C120 -40 130 -200 106 -328Z',Rd)
    with s.at(0,-376,1,-4):         # head, tipped toward the pocket
        s.path('M0 -214Q-4 -250 20 -272',stroke='#5a27a8',sw=12); s.circle(22,-278,19,'#ff5f7a'); s.circle(16,-285,6,'#ffc3cd')
        for sx in (-1,1): s.rect(sx*172-22,-152,44,92,HAND if sx<0 else '#e09a26',r=18)
        s.rect(-162,-218,324,216,R,r=84); s.path('M162 -134V-86A84 84 0 0 1 78 -2H-70C40 -20 130 -90 128 -201A84 84 0 0 1 162 -134Z',Rd); s.path('M-144 -141A66 66 0 0 1 -103 -195',stroke=Rl,sw=11)
        s.rect(-126,-192,252,124,'#2a0f45',r=58)
        for sx in (-1,1): ex=sx*54; s.circle(ex,-129,42,'#ffffff'); s.circle(ex-3,-108,20,NIGHT); s.circle(ex-10,-115,6.5,'#ffffff'); lid(ex,-129,42.6,-14 if sx<0 else -3,-3 if sx<0 else -14,'#7a3bd6')
        s.path('M-54 -44Q-48 -50 -42 -43Q14 -20 62 -48Q66 -46 63 -41Q16 4 -52 -35Q-57 -38 -54 -44Z','#2a0f45'); s.path('M58 -58q15 6 13 23',stroke='#2a0f45',sw=6)
        s.ellipse(-104,-46,18,10,'#ff8fc0',opacity=.8); s.ellipse(110,-50,16,10,'#ff8fc0',opacity=.55)
    with s.at(-2,-143,1,-5):        # the leaked sheet, sticking out of the pocket
        s.rect(-104,-232,232,300,NIGHT,r=10,opacity=.3); s.path('M-118 -244H82L118 -208V90H-118Z','#ffe14d'); s.path('M82 -244V-208H118Z','#d9a51f'); s.path('M-104 -229H-24',stroke='#fff7b8',sw=7)
        s.label(-8,-194,'Answers',size=51,color=INK,weight=900)
        for j in range(4):
            for i in range(4):
                x,y=-52+i*47,-143+j*41; on=ANS[j]==i; s.circle(x,y,16,R if on else '#b98a12')
                if not on: s.circle(x,y,11.5,'#ffe96f')
    s.path('M-138 -112H138V-46a44 44 0 0 1 -44 44H-94a44 44 0 0 1 -44 -44Z','#5a27a8'); s.rect(-145,-124,290,32,'#ff6fa8',r=10); s.rect(-145,-104,290,12,'#d94a86',r=6); s.path('M-122 -78V-46a28 28 0 0 0 28 28H94a28 28 0 0 0 28 -28V-78',stroke='#ff9cc6',sw=6,dash='16 13')
    hose('M-172 -236C-262 -214 -330 -96 -256 -72C-206 -58 -176 -106 -148 -146'); shoulder(-172,-238)     # the arm that slides the sheet up
    s.circle(-136,-160,33,HAND); s.path('M-126 -170L-98 -192',stroke=HANDd,sw=29); s.path('M-128 -172L-99 -194',stroke=HAND,sw=25); s.path('M-158 -138a33 33 0 0 0 42 2',stroke=HANDd,sw=7)
desk(192,704); B=paper(404,.882,13,dict(enumerate(ANS)))
(ax,ay)=B(3,4); PB=rad(-42); hx,hy=ax+90*cos(PB),ay+90*sin(PB)
arm=f'M{f1(ox+176*ok)} {f1(oy-238*ok)}C{f1(ox+262*ok)} {f1(oy-196*ok)} {f1(ox+304*ok)} {f1(oy+10*ok)} {f1(hx+18)} {f1(hy+10)}'; hose(arm,sw=48)
with s.at(ox,oy,ok): shoulder(174,-238)
pencil(ax+2,ay-1,-42,L=186,col='#ff6b5a')
s.circle(hx+12,hy+8,35,HAND); s.path(f'M{f1(hx-6)} {f1(hy+40)}a35 35 0 0 0 46 -12',stroke=HANDd,sw=7); s.path(f'M{f1(hx-12)} {f1(hy-12)}l14 24',stroke=HANDd,sw=25); s.path(f'M{f1(hx-13)} {f1(hy-14)}l14 24',stroke=HAND,sw=21)
qx,qy=1546,880                      # a can of oil with a straw, for thirsty robots
s.ellipse(qx+14,qy+5,48,12,NIGHT,opacity=.22)
for col,da in (('#ffffff',None),('#ff5f7a','12 12')): s.path(f'M{qx+4} {qy-96}L{qx+11} {qy-134}Q{qx+14} {qy-148} {qx+26} {qy-148}H{qx+35}',stroke=col,sw=11,dash=da,cap='butt' if da else 'round')
s.path(f'M{qx-37} {qy-92}V{qy-5}a37 11 0 0 0 74 0V{qy-92}Z','#17b8a0'); s.path(f'M{qx+12} {qy-92}V{qy+5}q25 -3 25 -10V{qy-92}Z','#0f8f80'); s.ellipse(qx,qy-92,37,11,'#8ff0dc'); s.ellipse(qx+4,qy-92,8,3.6,'#0f6f66'); s.path(f'M{qx-6} {qy-70}q-28 38 0 45q28 -7 0 -45Z',INK); s.path(f'M{qx-17} {qy-39}q2 7 8 8',stroke='#ffffff',sw=4.5)

s.speech(170,172,'B or C?',tail=(94,196),size=60,think=True,color=INK)
s.save('/home/user/sky-book/art/primer-tests.svg')
