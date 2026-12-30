import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# How this book was made: an attic workshop at night, cut open like a dollhouse. Four Chips read, check, draw and bind.
s=Scene('back-end','plum-night',title='The night workshop where this book was made',
  desc='An attic book workshop at night, cut open like a dollhouse, with stars outside and warm lamps inside. A pink Chip in an armchair reads next to a wobbly tower of papers. A yellow Chip checks a page with a huge magnifying glass and a red pencil. An aqua Chip in a red beret paints a rainbow at an easel, and a cat sleeps on a pile of books under it. An orange Chip in a paper hat turns the big screw of a wooden press that squeezes the finished books.')
c=s.c; INK=c.ink; R=random.Random(23)
rad,cos,sin=math.radians,math.cos,math.sin
CREAM='#fff6e4'; WOOD,WOODd,WOODl='#c2683c','#8a4035','#ffb36b'
PINK,YEL,AQUA,ORG='#ff6fa8','#ffcf3a','#35d2cf','#ff8440'
GL,GS,GD='#ffffff','#d8d0f0','#b3a7dd'                                  # glove: light, shade, line
STARS=['#ffffff','#ffd447','#ff7ab8','#5ff0d0','#ffffff']
RED='#f0283c'
BACK,FRONT=700,970                                                      # floor: far edge, near edge
hz=lambda q,t=.3: mix(q,'#4a2189',t)                                    # things on the far wall sink into the dusk
def P3(x,y,d): return 800+(x-800)*(1-d*.0004),y-d                        # d units up the floor, away from us
def topface(x0,x1,y,d,fill): a,b=P3(x0,y,d),P3(x1,y,d); s.poly([(x0,y),(x1,y),b,a],fill)
def star(x,y,z,col,op=None): e=z*.3; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)
def glow(x,y,r,col,op):
    """lamplight: a soft round gradient that fades to nothing"""
    i=s._id(); s.defs.append(f'<radialGradient id="{i}"><stop offset="0%" stop-color="{col}" stop-opacity="{op}"/><stop offset="45%" stop-color="{col}" stop-opacity="{op*.45:.3f}"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/></radialGradient>'); s.circle(x,y,r,f'url(#{i})')

# ================================================================ Chip with free limbs
def limb(d,col,w):
    s.path(d,stroke=col,sw=f1(w))
    with s.at(-w*.17,-w*.2): s.path(d,stroke=lighten(col,.28),sw=f1(w*.2),opacity=.85)
def cuff(x,y,ang,k):
    with s.at(x,y,k,ang): s.rect(10,-14.5,13,29,GS,r=6.5); s.rect(10,-14.5,8.5,29,GL,r=4.5)
def fist(x,y,ang,k,wrist=None,thumb=1):
    """a hand closed round a bar that runs along ang; wrist = direction the arm comes from"""
    if wrist is not None: cuff(x,y,wrist,k)
    with s.at(x,y,k,ang):
        s.rect(-21,-14,43,34,GS,r=14); s.rect(-21,-15,42,31,GL,r=13)
        for i in range(4): s.rect(-21.5+i*10.7,-18,11.6,31,GL,r=5.8)
        s.path('M-10.4 -9V9M.3 -9V9M11 -9V9',stroke=GD,sw=2.6); s.rect(-17 if thumb<0 else -9,9,26,12,GL,r=6); s.path('M-7 10.5H13' if thumb>0 else 'M-13 10.5H7',stroke=GD,sw=2.4)
def clasp(x,y,ang,k,wrist=None):
    """four fingers lie on a sheet and point along ang; the palm stays outside its edge"""
    if wrist is not None: cuff(x-10*k*cos(rad(ang)),y-10*k*sin(rad(ang)),wrist,k)
    with s.at(x,y,k,ang):
        s.ellipse(-8,3,17,20,GS); s.ellipse(-9,0,17,20,GL)
        for i,l in enumerate((21,26,25,19)): s.rect(-6,-20+i*10,l+6,11,GS,r=5.5); s.rect(-6,-20.8+i*10,l+5.4,9.8,GL,r=4.9)
        s.path('M4 -10.4H15M4 -.4H17M4 9.6H14',stroke=GD,sw=2.2)
def pinch(x,y,ang,k,wrist=None,flip=1):
    """a drawing hand: the tool passes through x,y with its tip along ang"""
    if wrist is not None: cuff(x,y,wrist,k)
    with s.at(x,y,k,ang):
        s.circle(-6,9*flip,18,GS); s.circle(-7,7*flip,17.5,GL)
        for i in range(3): s.rect(-20+i*9.5,6 if flip>0 else -22,11,17,GL,r=5.5)
        s.path(f'M-9.8 {10*flip}V{20*flip}M-.3 {10*flip}V{20*flip}',stroke=GD,sw=2.3); s.rect(-8,-8 if flip>0 else -4,32,12,GS,r=6); s.rect(-8,-8.6 if flip>0 else -4.6,31,11,GL,r=5.5); s.path(f'M-2 {5*flip}H16',stroke=GD,sw=2.3)
class Bot:
    """Local units: the body is 200 wide and centered on 0,0; pt() gives the canvas position of a local point."""
    def __init__(b,x,y,size,col,rot=0): b.x,b.y,b.k,b.col,b.rot,b.arm=x,y,size/200,col,rot,darken(col,.16)
    def pt(b,x,y): a=rad(b.rot); X,Y=x*b.k,y*b.k; return b.x+X*cos(a)-Y*sin(a),b.y+X*sin(a)+Y*cos(a)
    def inv(b,X,Y): a=rad(-b.rot); u,v=X-b.x,Y-b.y; return round((u*cos(a)-v*sin(a))/b.k,1),round((u*sin(a)+v*cos(a))/b.k,1)
    def at(b): return s.at(b.x,b.y,b.k,b.rot)
    def body(b):
        col=b.col; dk,lt=darken(col,.27),lighten(col,.42)
        with b.at():
            for v in (-58,-20,20,58): s.rect(v-9,-116,18,26,'#f3d27a',r=5); s.rect(v+2,-116,7,26,'#d9a83c',r=3)
            for v in (-52,52): s.rect(-116,v-9,24,18,'#f3d27a',r=5); s.rect(-116,v+2,24,7,'#d9a83c',r=3); s.rect(92,v-9,24,18,'#d9a83c',r=5)
            s.rect(-100,-100,200,200,col,r=42); s.path('M100 -20V58a42 42 0 0 1 -42 42H-58a42 42 0 0 1 -38 -24C-40 92 70 84 100 -20Z',dk,opacity=.75); s.path('M-84 -50a36 36 0 0 1 34 -36',stroke=lt,sw=9)
            for sx in (-1,1):
                for j in range(3): X,Y=(-88 if sx<0 else 62),-56+j*39; s.rect(X,Y,26,32,'#2b2150',r=6); s.rect(X+4,Y+5,18,5,'#7d6fc0',r=2.5); s.rect(X+4,Y+14,18,4,'#51458c',r=2)
            s.rect(-56,-68,112,136,'#efeaff',r=22); s.path('M56 -20V46a22 22 0 0 1 -22 22H-34a22 22 0 0 1 -20 -13C-10 66 44 40 56 -20Z','#d3c8f5'); s.path('M-46 -40a16 16 0 0 1 16 -17',stroke='#ffffff',sw=7)
    def leg(b,sx,foot,col,lift=0):
        with b.at():
            s.path(f'M{38*sx} 92Q{38*sx} {f1((92+foot[1])/2)} {foot[0]} {foot[1]}',stroke=b.arm,sw=17); d=sx
            with s.at(foot[0],foot[1],1,lift): s.path(f'M{-20*d} 12a24 22 0 0 {1 if d>0 else 0} {48*d} 0Z',col); s.path(f'M{-8*d} -4a17 15 0 0 {1 if d>0 else 0} {14*d} -4',stroke=lighten(col,.5),sw=5); s.rect(min(-22*d,30*d),9,52,9,darken(col,.35),r=4.5)
    def limb(b,sx,p1,p2,hand): a=b.pt(94*sx,18); limb(f'M{f1(a[0])} {f1(a[1])}C{f1(p1[0])} {f1(p1[1])} {f1(p2[0])} {f1(p2[1])} {f1(hand[0])} {f1(hand[1])}',b.arm,17*b.k)
def eye(x,y=-14,rx=11,ry=16,look=(0,0)): s.ellipse(x+look[0],y+look[1],rx,ry,NIGHT); s.circle(x+look[0]*1.3-rx*.34,y+look[1]*1.2-ry*.4,rx*.4,'#ffffff')
def cheeks(y): s.ellipse(-41,y,9,6,'#ff9fb8',opacity=.85); s.ellipse(41,y,9,6,'#ff9fb8',opacity=.85)
def nightcap():
    cap='M-74 -104C-72 -168 -26 -206 34 -198C98 -190 134 -150 138 -92C122 -116 96 -126 76 -104Z'; cp=s.clip(f'<path d="{cap}"/>'); s.path(cap,'#ffd447'); s.raw(f'<g clip-path="{cp}">')
    for d in ('M-60 -214C-34 -180 -30 -140 -40 -96','M-6 -214C16 -178 18 -140 8 -96','M46 -206C64 -176 66 -146 58 -100','M92 -190C100 -168 104 -146 98 -104'): s.path(d,stroke=ORG,sw=20)
    s.path('M40 -210C104 -190 118 -140 78 -100H160V-210Z',NIGHT,opacity=.16); s.raw('</g>')
    s.rect(-84,-116,168,27,GS,r=13.5); s.rect(-84,-117,168,21,GL,r=10.5); s.circle(139,-80,20,GS); s.circle(137,-83,18,GL)
def reader_face(b):
    with b.at():
        for sx in (-1,1): s.circle(sx*25,-10,23,'#ffffff',opacity=.85); eye(sx*25,-8,11.5,15,look=(1,4)); s.path(f'M{sx*25-17} -20Q{sx*25} -31 {sx*25+17} -20',stroke=NIGHT,sw=4.5); s.circle(sx*25,-10,23,'none',stroke=ORG,sw=6.5)
        s.path('M-41 -45q13 -10 27 -4M14 -49q15 -6 27 4',stroke=NIGHT,sw=5); s.path('M-3 -13q3 -4 6 0M-48 -13L-56 -17M48 -13L56 -17',stroke=ORG,sw=6)
        cheeks(18); s.path('M-14 20q14 15 28 0',stroke=NIGHT,sw=6); nightcap()
def checker_face(b):
    with b.at():
        eye(-25,-6,14,18.5,look=(-3,6)); s.path('M12 -8Q23 -17 37 -8',stroke=NIGHT,sw=6.5); s.path('M13 0Q23 -4 35 1',stroke=NIGHT,sw=4,opacity=.45); s.path('M-44 -39q17 -13 34 -3',stroke=NIGHT,sw=6); s.path('M9 -27L35 -31',stroke=NIGHT,sw=6)
        cheeks(17); s.path('M-16 30Q0 24 16 28',stroke=NIGHT,sw=6); s.path('M2 28q14 -4 17 2q1 14 -8 14q-9 -1 -9 -16Z','#ff7f9d'); s.path('M10 31V38',stroke='#d9567f',sw=2.6)
        s.rect(-103,-88,206,19,'#157a5a',r=8); s.path('M-103 -84Q-103 -88 -98 -88H40V-82H-103Z','#49c98d')          # the green eyeshade of a proofreader
        s.path('M-92 -70H92C112 -56 118 -44 116 -34C60 -58 -60 -58 -116 -34C-118 -44 -112 -56 -92 -70Z','#2fc07c',opacity=.93); s.path('M30 -70H92C112 -56 118 -44 116 -34C94 -44 66 -50 38 -52Z','#157a5a',opacity=.55); s.path('M-98 -52Q-84 -60 -56 -63',stroke='#c4ffd9',sw=6)
def painter_face(b):
    with b.at():
        eye(-22,-16,12,17,look=(5,-3)); eye(24,-16,12,17,look=(5,-3)); s.path('M-38 -44q14 -9 27 -2M14 -46q14 -7 26 3',stroke=NIGHT,sw=5.5)
        cheeks(12); s.path('M-22 14Q2 22 27 11Q26 45 4 45T-22 14Z','#7a1f4a'); s.path('M-10 36q12 -11 26 -2q-5 11 -13 11t-13 -9Z','#ff8fa8'); s.path('M-49 24L-33 20M-46 33L-34 30',stroke='#ffd447',sw=6)
        s.path('M-104 -100C-122 -158 -30 -196 58 -172C116 -156 124 -118 92 -98Q0 -84 -104 -100Z','#e8324f'); s.path('M58 -172C116 -156 124 -118 92 -98Q40 -90 -14 -90C48 -104 82 -132 58 -172Z','#a5162f'); s.path('M-84 -128Q-70 -154 -36 -164',stroke='#ff8295',sw=8); s.path('M4 -178Q2 -194 12 -200',stroke='#a5162f',sw=10); s.path('M-94 -94Q0 -78 92 -95',stroke='#7c1024',sw=11)
def binder_face(b):
    with b.at():
        s.path('M-38 -24L-14 -12L-37 -2M38 -24L14 -12L37 -2',stroke=NIGHT,sw=7.5); s.path('M-42 -42Q-28 -48 -14 -38M42 -42Q28 -48 14 -38',stroke=NIGHT,sw=6); cheeks(13)
        s.path('M-25 20Q0 12 25 20Q26 43 0 44T-25 20Z','#ffffff',stroke=NIGHT,sw=5.5); s.path('M-24 30Q0 26 24 30M-9 18V42M9 18V42',stroke=NIGHT,sw=3)
        with s.at(-4,-8,.92):                                             # a printer's paper hat
            s.poly([(-82,-104),(82,-104),(0,-196)],CREAM); s.poly([(0,-196),(82,-104),(16,-104)],'#d8c8ee'); s.path('M-40 -128H-8M-26 -142H-6M-14 -156H-3',stroke='#b9a5d6',sw=5); s.path('M20 -128H44M20 -142H32',stroke='#a08bc6',sw=5)
            s.path('M-112 -98L-88 -138Q0 -112 88 -138L112 -98Q0 -74 -112 -98Z','#ffffff'); s.path('M30 -124Q62 -128 88 -138L112 -98Q74 -86 34 -84Z','#d8c8ee'); s.path('M-84 -118Q-44 -106 0 -106M-90 -105Q-46 -93 0 -92',stroke='#b9a5d6',sw=5); s.path('M34 -107Q62 -111 82 -118M36 -94Q64 -98 88 -104',stroke='#a08bc6',sw=5)

# ================================================================ the room
s.rect(-2,-2,1604,BACK+4,s.grad('#2c1263','#4a2089','#74338f'))
s.path(''.join(f'M{x} 0V{BACK}' for x in range(24,1600,92)),stroke='#26104f',sw=4,opacity=.4); s.path(''.join(f'M{x+5} 0V{BACK}' for x in range(24,1600,92)),stroke='#a070d8',sw=2,opacity=.22)
LAMPX,DLX=88,700
glow(LAMPX,400,430,'#ff9a52',.75); glow(DLX,410,400,'#ff9a52',.7); glow(1262,390,330,'#ff9a52',.55)
s.rect(-2,BACK,1604,304,s.grad('#9c4043','#d06a45','#ec9353'))
q=lambda X,t: (800+(X-800)*(1-.108*t),FRONT-(FRONT-BACK)*t); X0=-60; i=0
while X0<1680:
    a,b_,c_,d_=q(X0,0),q(X0+96,0),q(X0+96,1),q(X0,1)
    if i%2: s.poly([a,b_,c_,d_],'#7a2b3c',opacity=.12)
    s.line(*a,*d_,'#7a2b3c',3.5,opacity=.55)
    for t in (R.uniform(.12,.45),R.uniform(.55,.9)): s.line(*q(X0+2,t),*q(X0+94,t),'#7a2b3c',3,opacity=.5)
    X0+=96; i+=1
s.rect(-2,BACK-26,1604,28,'#3a1770'); s.rect(-2,BACK-26,1604,7,'#8f55b8'); s.rect(-2,BACK,1604,9,'#7a2b3c',opacity=.55)
for x,y,rx,ry in ((250,905,340,84),(700,900,290,72),(1240,925,320,66)): s.ellipse(x,y,rx,ry,'#ffd98a',opacity=.2); s.ellipse(x,y,rx*.7,ry*.7,'#ffe9a8',opacity=.2)

# round window
def window(cx,cy,r):
    glow(cx,cy,r*1.75,'#a98aff',.6); g=r+22
    s.circle(cx+9,cy+14,g,NIGHT,opacity=.35); s.circle(cx,cy,g,WOODl); s.path(f'M{f1(cx+g*.77)} {f1(cy-g*.64)}A{g} {g} 0 0 1 {f1(cx-g*.64)} {f1(cy+g*.77)}A{f1(g*1.5)} {f1(g*1.5)} 0 0 0 {f1(cx+g*.77)} {f1(cy-g*.64)}Z',WOOD)
    s.path(f'M{f1(cx-(r+14)*.94)} {f1(cy-(r+14)*.34)}A{r+14} {r+14} 0 0 1 {f1(cx-(r+14)*.3)} {f1(cy-(r+14)*.95)}',stroke='#ffe2b0',sw=6); s.circle(cx,cy,r+5,'#7a3530')
    cp=s.clip(f'<circle cx="{cx}" cy="{cy}" r="{r}"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(cx-r,cy-r,2*r,2*r,s.grad('#150a42','#3a1d8c','#a24fc4','#ff9ec0'))
    mx,my,mr=cx-r*.43,cy-r*.40,r*.27; put=[]
    for k in range(900):
        x,y,z=R.uniform(-r,r),R.uniform(-r,r*.46),R.choice([2.8,3.4,4.2,5.4,7])
        if len(put)<44 and math.hypot(x,y)<r-9 and abs(x)>z+9 and abs(y)>z+9 and math.hypot(cx+x-mx,cy+y-my)>mr*1.45 and not (0<x<r*.9 and -r*.72<y<-r*.12 and abs(y+.30*r+.53*(x-.26*r))<12) and all(math.hypot(x-a,y-b)>z+e+7 for a,b,e in put): put.append((x,y,z)); star(cx+x,cy+y,z,STARS[len(put)%5])
    glow(mx,my,mr*2.3,'#fff3c4',.6); s.path(f'M{f1(mx+mr*.35)} {f1(my-mr*.94)}A{f1(mr)} {f1(mr)} 0 1 0 {f1(mx+mr*.94)} {f1(my+mr*.35)}A{f1(mr*.85)} {f1(mr*.85)} 0 0 1 {f1(mx+mr*.35)} {f1(my-mr*.94)}Z','#fff3c4')
    s.path(f'M{cx+r*.86} {cy-r*.62}L{cx+r*.26} {cy-r*.30}',stroke='#ffffff',sw=3,opacity=.55); star(cx+r*.25,cy-r*.29,10,'#ffffff')
    s.path(f'M{cx-r} {cy+r*.72}Q{cx-r*.4} {cy+r*.42} {cx+r*.1} {cy+r*.68}T{cx+r} {cy+r*.6}V{cy+r}H{cx-r}Z','#2a1460'); s.raw('</g>')
    s.rect(cx-6,cy-r-4,12,2*r+8,WOODl); s.rect(cx+2,cy-r-4,4,2*r+8,WOOD); s.rect(cx-r-4,cy-6,2*r+8,12,WOODl); s.rect(cx-r-4,cy+2,2*r+8,4,WOOD)
window(884,254,112)

# shelves behind the reader
BC=['#ff6b5a','#ffcf3a','#35d2cf','#ff6fa8','#5b8cff','#8ddb5a','#ff9a3d','#a978ff','#fff0d8']
def books(x0,x1,y,hmin=56,hmax=84):
    x=x0; last=None
    while x<x1-10:
        w=min(R.choice([13,16,18,22,26]),x1-x); h=R.uniform(hmin,hmax); last=col=R.choice([q for q in BC if q!=last]); t=hz(col,.27)
        s.rect(x,y-h,w-1.5,h,t,r=2.5); s.rect(x+w*.66,y-h,w*.34-1.5,h,darken(t,.25),r=2); s.rect(x+2,y-h*.82,w-5.5,4,lighten(t,.5)); s.rect(x+2,y-h*.24,w-5.5,4,lighten(t,.5))
        if w>17: s.rect(x+w*.28,y-h*.66,w*.36,h*.28,lighten(t,.4),r=2)
        x+=w
def board(x,y,w): s.rect(x+5,y+9,w,14,NIGHT,r=3,opacity=.3); s.rect(x,y,w,14,hz(WOOD,.15),r=3); s.rect(x,y,w,5,hz(WOODl,.15),r=2)
board(96,292,300); board(140,414,268); books(104,300,292); books(330,392,292); books(180,404,414,hmax=80)
with s.at(301,292,1,14): t=hz('#ff9a3d',.27); s.rect(0,-72,18,72,t,r=2.5); s.rect(12,-72,6,72,darken(t,.25),r=2); s.rect(2,-60,14,4,lighten(t,.5)); s.rect(2,-18,14,4,lighten(t,.5))

# drying line with finished pictures
def dline(t): return 1036+(1402-1036)*t, 88+(100-88)*t+40*4*t*(1-t)
s.path('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in (dline(i/20) for i in range(21))),stroke='#f3d27a',sw=4)
def drying(t,w,h,bg,prop,rot,ground=None,psize=72):
    x,y=dline(t)
    with s.at(x,y,1,rot):
        s.rect(-w/2+6,9,w,h,NIGHT,r=5,opacity=.3); s.rect(-w/2,0,w,h,CREAM,r=5); cp=s.clip(f'<rect x="{f1(-w/2+7)}" y="7" width="{w-14}" height="{h-14}" rx="3"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(-w/2,0,w,h,bg)
        if ground: s.path(f'M{-w/2} {f1(h*.74)}Q{f1(-w*.2)} {f1(h*.58)} {f1(w*.1)} {f1(h*.72)}T{w/2} {f1(h*.66)}V{h}H{-w/2}Z',ground)
        s.prop(prop,0,h*.52,psize); s.raw('</g>')
        for sx in (-1,1): s.rect(sx*w*.34-5,-10,10,24,WOODl,r=3); s.rect(sx*w*.34+1,-10,4,24,WOOD,r=2)
s.circle(1039,93,7,NIGHT,opacity=.35); s.circle(1036,88,7,'#ffcf4a'); s.circle(1034,86,2.4,'#fff3b8')
drying(.15,106,95,'#ffcf3a','locomotive',9,'#8ddb5a'); drying(.475,106,95,'#35c4f0','spouting-whale',2); drying(.80,106,95,'#ff7ab8','rocket',-7)

# lamp over the desk
def beam(x,y,w,xl,xr,yb,op): s.poly([(x-w/2,y),(x+w/2,y),(xr,yb),(xl,yb)],'#ffe39a',opacity=op)
def pendant(x,y,col='#ff6b5a',w=150):
    a=w/2; s.line(x,-6,x,y-62,'#1d0d42',5); s.rect(x-11,y-76,22,20,'#ffcf3a',r=5)
    s.path(f'M{f1(x-a)} {y}C{f1(x-a*.95)} {f1(y-46)} {f1(x-a*.45)} {y-62} {x} {y-62}C{f1(x+a*.45)} {y-62} {f1(x+a*.95)} {f1(y-46)} {f1(x+a)} {y}Z',col); s.path(f'M{f1(x+a*.2)} {y-61}C{f1(x+a*.6)} {y-57} {f1(x+a*.96)} {f1(y-40)} {f1(x+a)} {y}H{f1(x+a*.5)}C{f1(x+a*.52)} {f1(y-28)} {f1(x+a*.42)} {f1(y-50)} {f1(x+a*.2)} {y-61}Z',darken(col,.3)); s.path(f'M{f1(x-a*.8)} {f1(y-16)}C{f1(x-a*.72)} {f1(y-36)} {f1(x-a*.5)} {f1(y-47)} {f1(x-a*.26)} {f1(y-52)}',stroke=lighten(col,.5),sw=7)
    s.ellipse(x,y,a,11,'#fff0a0'); s.ellipse(x,y+3,a*.42,9,'#ffffff')
beam(DLX,392,150,520,884,BACK,.16); pendant(DLX,392)

# ================================================================ 1. read
def plaque(x,y,w,h,text,edge,size=46,rot=0):
    with s.at(x,y,1,rot):
        s.rect(-w/2+4,-h/2+7,w,h,NIGHT,r=15,opacity=.32); s.rect(-w/2,-h/2,w,h,edge,r=15); s.path(f'M{f1(w/2)} {f1(-h*.1)}V{f1(h/2-15)}a15 15 0 0 1 -15 15H{f1(-w/2+15)}a15 15 0 0 1 -13 -8Q{f1(w*.3)} {f1(h*.46)} {f1(w/2)} {f1(-h*.1)}Z',darken(edge,.25)); s.rect(-w/2+6,-h/2+6,w-12,h-12,CREAM,r=10)
        for sx in (-1,1): s.circle(sx*(w/2-15),0,3.6,darken(edge,.35))
        s.label(0,-1,text,size=size,color=INK,weight=800)
def tower(x0,y0,ytop,w0):
    """papers piled much too high; the pile bends like a reed"""
    s.ellipse(x0+16,y0+2,w0*.74,17,NIGHT,opacity=.34); y=y0; H=y0-ytop; k=0; sway=lambda t: -50*sin(t*5)*(1-math.exp(-4*t))*(.6+.5*t)
    while y>ytop:
        t=(y0-y)/H; th=R.choice([8,9,10,12,15]); cx=x0+sway(t)+R.uniform(-4,4); w=w0+R.uniform(-8,8); a=math.degrees(math.atan2(sway(t+.02)-sway(t),.02*H))+R.uniform(-1.2,1.2)
        kind=R.random(); col='#ffffff' if kind<.5 else ('#fff3dc' if kind<.75 else '#ece4ff'); folder=k%9==5
        if folder: col=['#35d2cf','#ff8440','#ffcf3a','#ff6fa8','#8b6cff','#8ddb5a'][k//9%6]
        with s.at(cx,y,1,a):
            s.rect(-w/2,-th,w,th+1.5,col,r=2); s.rect(w*.24,-th,w*.26,th+1.5,darken(col,.17),r=2); s.path(f'M{f1(-w/2+2)} 1H{f1(w/2-2)}',stroke='#8a78b8',sw=2.4)
            if th>9 and not folder: s.path(f'M{f1(-w/2+3)} {f1(-th*.36)}H{f1(w/2-3)}M{f1(-w/2+3)} {f1(-th*.68)}H{f1(w/2-3)}',stroke='#c9bfe6',sw=1.4)
            if k%6==2: sd=R.choice([-1,1]); s.rect(sd*w/2-(0 if sd>0 else 13),-th+2,13,6,R.choice(['#ff4f79','#ffcf3a','#35d2cf','#8ddb5a']))
        y-=th*cos(rad(a)); k+=1
    return x0+sway(1),y,a
def sheet(x,y,w,h,rot,curl=8):
    with s.at(x,y,1,rot):
        s.path(f'M{f1(-w/2+6)} {f1(-h/2+9)}Q0 {f1(-h/2+9-curl)} {f1(w/2+6)} {f1(-h/2+9)}L{f1(w/2+6)} {f1(h/2+9)}Q0 {f1(h/2+9-curl)} {f1(-w/2+6)} {f1(h/2+9)}Z',NIGHT,opacity=.25)
        s.path(f'M{f1(-w/2)} {f1(-h/2)}Q0 {f1(-h/2-curl)} {f1(w/2)} {f1(-h/2)}L{f1(w/2)} {f1(h/2)}Q0 {f1(h/2-curl)} {f1(-w/2)} {f1(h/2)}Z','#ffffff'); s.path(f'M{f1(w*.16)} {f1(-h/2-curl*.4)}L{f1(w/2)} {f1(-h/2)}L{f1(w/2)} {f1(h/2)}L{f1(w*.3)} {f1(h/2-curl*.3)}Z','#ddd3f3')
        s.path(f'M{f1(-w*.36)} {f1(-h*.28)}H{f1(w*.1)}',stroke='#ff6b5a',sw=5); s.path(''.join(f'M{f1(-w*.36)} {f1(-h*.1+j*h*.13)}H{f1(w*(.36 if j%2==0 else .24))}' for j in range(4)),stroke='#a99cce',sw=3)
tx,ty,ta=tower(458,888,196,114); sheet(tx,ty-9,112,26,ta,3)
sheet(576,150,62,76,22,7); sheet(410,108,58,70,-20,7); sheet(604,280,50,60,-16,6)
for d in ('M434 196Q422 224 428 256','M417 206Q408 226 412 246','M584 344Q592 372 582 402','M602 356Q608 374 601 394'): s.path(d,stroke='#ffe39a',sw=5,opacity=.85)

def armchair_back(T='#16a39b'):
    D,L=darken(T,.32),lighten(T,.34)
    s.path('M-206 -10C-150 26 150 26 214 -8C232 -26 150 -40 0 -40C-150 -40 -230 -30 -206 -10Z',NIGHT,opacity=.34)
    s.path('M-150 -110L-166 -350C-172 -452 -100 -492 0 -492C100 -492 172 -452 166 -350L150 -110Z',T); s.path('M44 -490C128 -482 171 -440 166 -350L150 -110H86C132 -230 148 -410 44 -490Z',D)
    s.path('M-120 -110L-136 -346C-139 -428 -84 -462 0 -462C84 -462 139 -428 136 -346L120 -110Z',darken(T,.12)); s.path('M58 -455C112 -442 138 -410 136 -346L120 -110H78C112 -230 124 -396 58 -455Z',darken(T,.36)); s.path('M-158 -330C-166 -436 -102 -482 -8 -483',stroke=L,sw=8)
    s.path('M-76 -404Q-60 -380 -38 -366Q-14 -388 0 -420Q14 -388 38 -366Q60 -380 76 -404M-76 -404Q-96 -378 -104 -344Q-70 -346 -38 -366M76 -404Q96 -378 104 -344Q70 -346 38 -366M-76 -404Q-70 -436 -52 -456M0 -420V-460M76 -404Q70 -436 52 -456',stroke=darken(T,.42),sw=4.5,opacity=.8)
    for a,b in ((-76,-404),(0,-420),(76,-404),(-104,-344),(-38,-366),(38,-366),(104,-344)): s.circle(a+1.5,b+3,9,darken(T,.5)); s.circle(a,b,8.4,'#ffcf4a'); s.circle(a-2.5,b-2.5,2.7,'#fff3b8')
    s.path('M-158 -392C-200 -404 -218 -352 -212 -288C-209 -252 -190 -232 -152 -226C-138 -280 -138 -340 -158 -392Z',T); s.path('M-160 -376C-140 -330 -140 -280 -153 -232L-140 -226C-122 -280 -126 -350 -150 -392Z',darken(T,.4)); s.path('M-201 -350C-205 -322 -204 -296 -198 -270',stroke=L,sw=7)
    s.path('M158 -392C200 -404 218 -352 212 -288C209 -252 190 -232 152 -226C138 -280 138 -340 158 -392Z',darken(T,.16)); s.path('M196 -384C217 -352 213 -300 208 -274C200 -246 184 -232 152 -226C184 -260 202 -320 196 -384Z',D)
    s.path('M-124 -150H124L134 -112H-134Z',lighten(T,.1)); s.path('M-124 -150H124L127 -138H-127Z',darken(T,.45),opacity=.6)
def armchair_front(T='#16a39b'):
    D,L=darken(T,.32),lighten(T,.34)
    s.rect(-130,-74,260,50,darken(T,.4),r=6); s.rect(-132,-122,264,56,lighten(T,.12),r=20); s.path('M132 -104V-86a20 20 0 0 1 -20 20H-112a20 20 0 0 1 -17 -10C-30 -72 80 -78 132 -104Z',D); s.path('M-116 -112H40',stroke=L,sw=6)
    for sx in (-1,1):
        t=T if sx<0 else darken(T,.12); m=lambda v: f1(sx*v)
        s.path(f'M{m(112)} -218C{m(116)} -262 {m(128)} -268 {m(152)} -268C{m(182)} -268 {m(194)} -248 {m(200)} -212L{m(112)} -200Z',lighten(t,.2)); s.path(f'M{m(110)} -206a45 45 0 0 {1 if sx>0 else 0} {m(90)} 0C{m(200)} -150 {m(196)} -80 {m(192)} -22H{m(118)}C{m(114)} -80 {m(110)} -150 {m(110)} -206Z',t)
        if sx<0: s.path('M-124 -236C-104 -200 -112 -90 -126 -22H-118C-114 -80 -110 -150 -110 -206A45 45 0 0 0 -124 -236Z',D); s.path('M-192 -190C-192 -140 -189 -90 -186 -44',stroke=L,sw=7)
        else: s.path('M176 -244C196 -190 186 -90 164 -22H192C196 -80 200 -150 200 -206A45 45 0 0 0 176 -244Z',darken(T,.42))
        s.circle(sx*155,-206,30,darken(t,.2)); s.circle(sx*155-1,-207,22,t); s.path(f'M{sx*155-15} -207a14 14 0 0 1 26 -7',stroke=L if sx<0 else lighten(t,.2),sw=5); s.circle(sx*155,-206,7.5,'#ffcf4a'); s.circle(sx*155-2,-208,2.4,'#fff3b8')
        s.path(f'M{m(122)} -24H{m(188)}L{m(178)} 0H{m(140)}Z','#7a3b2c'); s.path(f'M{m(122)} -24H{m(188)}L{m(186)} -16H{m(126)}Z',WOOD)
def lampshade(x,y,w,h,col='#ffd447'):
    a,b=w/2,w*.22
    s.path(f'M{f1(x-b)} {f1(y-h)}H{f1(x+b)}L{f1(x+a)} {f1(y)}Q{f1(x)} {f1(y+18)} {f1(x-a)} {f1(y)}Z',col); s.path(f'M{f1(x-b*.4)} {f1(y-h)}H{f1(x+b*.3)}L{f1(x+a*.34)} {f1(y+7)}Q{f1(x)} {f1(y+12)} {f1(x-a*.44)} {f1(y+6)}Z','#fff3b0'); s.path(f'M{f1(x+b*.55)} {f1(y-h)}H{f1(x+b)}L{f1(x+a)} {f1(y)}Q{f1(x+a*.8)} {f1(y+6)} {f1(x+a*.62)} {f1(y+7)}Z',mix(col,ORG,.45)); s.ellipse(x,y-h,b,5,mix(col,ORG,.5))
    for i in range(9): t=(i+.5)/9; X=x-a+w*t; Y=y+36*t*(1-t); s.path(f'M{f1(X-w/18)} {f1(Y-1)}h{f1(w/9)}v5a{f1(w/18)} 11 0 0 1 {f1(-w/9)} 0Z',ORG if i%2 else '#fff3b0')
def journal(x,y,rot):
    """an open paper seen from its outside: front page on the right, back page on the left"""
    with s.at(x,y,1,rot):
        s.path('M-2 -48C-34 -62 -68 -60 -100 -50L-104 58C-70 48 -34 50 0 64C34 50 70 48 104 58L100 -50C68 -60 34 -62 -2 -48Z',NIGHT,opacity=.3)
        for o in (5,2.5): s.path(f'M0 {-54-o}C-32 {-68-o} -66 {-66-o} -97 {-56-o}L-100 40L0 40L100 40L97 {-56-o}C66 {-66-o} 32 {-68-o} 0 {-54-o}Z','#cfc3ec' if o==5 else '#f7f2ff')
        s.path('M0 -54C-32 -68 -66 -66 -98 -56L-102 50C-68 40 -32 42 0 56Z','#e9e0fb'); s.path('M0 -54C32 -68 66 -66 98 -56L102 50C68 40 32 42 0 56Z','#ffffff'); s.path('M0 -54C-10 -59 -18 -62 -26 -63L-24 47C-15 49 -8 52 0 56Z','#c7b9e8'); s.path('M0 -54C10 -59 16 -61 22 -62L22 46C14 49 7 52 0 56Z','#eae3f8')
        s.path('M-84 -40Q-60 -48 -36 -42M-84 -25Q-60 -33 -36 -27M-78 -10Q-60 -18 -36 -12M-78 5Q-60 -3 -36 3M-84 20Q-66 13 -52 14',stroke='#b3a5da',sw=5); s.path('M34 -42Q58 -50 84 -43',stroke='#7a4ff0',sw=11); s.path('M34 -26Q58 -33 84 -27M34 -14Q50 -19 66 -18',stroke='#b9aadf',sw=5)
        for i,(h,col) in enumerate(((18,PINK),(32,'#ffb02e'),(24,AQUA))): s.path(f'M{34+i*15} {f1(28-i*1.5)}V{f1(28-i*1.5-h)}',stroke=col,sw=11,cap='butt')
        s.path('M29 30Q50 23 74 24',stroke='#4a2f8a',sw=4)
def bunny(x,y,rot,k,col='#b4ecff',D='#74c2ea'):
    """a floppy-eared bunny slipper, toe towards us"""
    with s.at(x,y,k,rot):
        s.ellipse(0,-19,17,9,'#ffffff'); s.ellipse(0,-21,11,5,'#d8d0f0'); s.path('M-28 14Q-30 37 0 38Q30 37 28 14Z',CREAM); s.path('M8 37Q30 35 28 14H18Q20 30 8 37Z','#d9c8b4')
        s.ellipse(0,3,30,25,col); s.path('M22 -14A30 25 0 0 1 -12 26A40 34 0 0 0 22 -14Z',D); s.ellipse(0,11,13,9,'#ffffff'); s.circle(-11,-1,4,NIGHT); s.circle(11,-1,4,NIGHT); s.circle(-12.3,-2.4,1.4,'#ffffff'); s.circle(9.7,-2.4,1.4,'#ffffff'); s.path('M-4.5 5h9l-4.5 5.5Z','#ff5f98'); s.path('M-6 15q6 4 12 0',stroke=NIGHT,sw=2.6)
        for sx in (-1,1): s.path(f'M{sx*12} -21C{sx*32} -34 {sx*48} -12 {sx*44} 13C{sx*42} 27 {sx*29} 27 {sx*28} 12C{sx*27} 0 {sx*24} -8 {sx*12} -21Z',D if sx>0 else col); s.path(f'M{sx*30} -14C{sx*39} -4 {sx*38} 8 {sx*36} 16',stroke='#ff9fc0',sw=6)
def pouf(x,y,rx,h,col='#ff7a5c'):
    ry=rx*.3; D=darken(col,.3); s.ellipse(x+12,y+h+8,rx*1.12,ry*1.05,NIGHT,opacity=.32)
    d=f'M{x-rx} {y}C{x-rx-13} {f1(y+h*.4)} {x-rx-8} {f1(y+h*.85)} {x-rx+8} {f1(y+h-ry*.35)}A{rx} {f1(ry)} 0 0 0 {x+rx-8} {f1(y+h-ry*.35)}C{x+rx+8} {f1(y+h*.85)} {x+rx+13} {f1(y+h*.4)} {x+rx} {y}Z'; cp=s.clip(f'<path d="{d}"/>')
    s.path(d,col); s.raw(f'<g clip-path="{cp}">'); s.path(f'M{f1(x+rx*.66)} {y}C{f1(x+rx*.84)} {f1(y+h*.5)} {f1(x+rx*.78)} {f1(y+h*.8)} {f1(x+rx*.5)} {y+h+40}H{x+rx+30}V{y}Z',D); s.path(f'M{x-rx-20} {f1(y+h-ry*.1)}Q{x} {f1(y+h+ry*1.5)} {x+rx+20} {f1(y+h-ry*.1)}V{y+h+40}H{x-rx-20}Z',D,opacity=.6); s.raw('</g>')
    s.ellipse(x,y+3,rx+2,ry+1,D); s.ellipse(x,y,rx,ry,lighten(col,.2)); s.path(f'M{f1(x-rx*.86)} {f1(y+2)}A{f1(rx*.88)} {f1(ry*.86)} 0 0 1 {f1(x-rx*.1)} {f1(y-ry*.84)}',stroke=lighten(col,.6),sw=5)
def mug(x,y,k,col):
    with s.at(x,y,k):
        s.path('M-16 -30a14 13 0 0 0 0 25',stroke=darken(col,.25),sw=7); s.path('M-19 -38V-6a19 7 0 0 0 38 0V-38Z',col); s.path('M7 -36V.6Q19 -1 19 -6V-38Z',darken(col,.25)); s.ellipse(0,-38,19,6.5,lighten(col,.5)); s.ellipse(0,-37.4,14.5,4.4,'#6b2f3a')
        s.path('M-7 -48q-7 -9 0 -18t0 -18M6 -48q-7 -9 0 -18t0 -14',stroke='#ffffff',sw=4,opacity=.5)

CX,CY=203,900
for rx,ry,col in ((306,74,'#7a2a86'),(268,64,'#ff7ab8'),(226,54,'#fff0d8'),(184,44,'#ff7ab8'),(138,33,'#7a2a86')): s.ellipse(CX+4,916,rx,ry,col)
s.rect(LAMPX-4,430,9,452,'#ffcf3a'); s.rect(LAMPX+2,430,3,452,'#c98a2a'); beam(LAMPX,434,150,-90,480,880,.11)
with s.at(CX,CY,.93): armchair_back()
r1=Bot(CX,680,198,PINK,-3); r1.body(); reader_face(r1)
with s.at(CX,CY,.93): armchair_front()
lampshade(LAMPX,434,172,96); mug(64,653,1.04,'#ffcf3a')
pouf(CX,876,97,75)
for sx in (-1,1): s.path(f'M{CX+sx*24} 800Q{CX+sx*30} 830 {CX+sx*38} 852',stroke=r1.arm,sw=18)
r1.limb(-1,(66,706),(58,784),(103,789)); r1.limb(1,(344,700),(352,784),(303,791))
journal(CX,777,-3); clasp(106,793,-3,1.12,wrist=205); clasp(301,795,177,1.12,wrist=-30)
for sx in (-1,1): bunny(CX+sx*42,868,sx*8,.84)
plaque(CX,927,134,45,'read',PINK,size=43)

# ================================================================ 2. check
D0,D1,DY,DD=546,826,812,104                                              # desk: left, right, front edge, depth
r2=Bot(703,598,226,YEL,-16); r2.body(); checker_face(r2)
s.path(f'M{D0+12} {DY+96}H{D1+30}L{D1+58} {DY+82}H{D0+30}Z',NIGHT,opacity=.34)
s.rect(D0+10,DY+8,D1-D0-20,90,'#3f43c4',r=4); s.rect(D1-22,DY+8,12,90,'#2f2f9c',r=4); s.rect(D0+10,DY+12,D1-D0-20,11,'#2a2a8c')
s.rect(D0+182,DY+36,72,52,'#2f2f9c',r=7); s.rect(D0+180,DY+33,72,52,'#6a70f0',r=7); s.rect(D0+186,DY+39,60,40,'#4f55da',r=5); s.circle(D0+217,DY+61,6.5,'#8a5a1c'); s.circle(D0+216,DY+59,6.5,'#ffcf3a')
topface(D0,D1,DY,DD,'#8f97ff'); a,b=P3(D0+150,DY,DD),P3(D0+232,DY,DD); s.poly([(D0+90,DY),(D0+172,DY),b,a],'#ffffff',opacity=.16); s.rect(D0,DY,D1-D0,17,'#6d75ee',r=5); s.rect(D0+3,DY,D1-D0-6,5,'#c3c8ff',r=2)
def page(x,y,rot,k,flat,ticks=3):
    """the sheet under inspection; flat = how much it is foreshortened"""
    a=rad(rot); s.raw(f'<g transform="matrix({cos(a)*k:.3f} {sin(a)*k*flat:.3f} {-sin(a)*k:.3f} {cos(a)*k*flat:.3f} {x} {y})">')
    s.rect(-80,-96,172,208,NIGHT,r=5,opacity=.25); s.rect(-86,-105,172,210,'#fffaf0',r=5); s.rect(-40,-88,104,16,'#7a4ff0',r=5)
    for j in range(7): s.rect(-40,-56+j*22,(106,92,112,78,104,96,60)[j],8,'#a596d6',r=4)
    for j in range(ticks): tick(-62,-52+j*44,30,sw=8)
    s.raw('</g>')
def tick(x,y,z,col=RED,sw=None): s.path(f'M{f1(x-z*.5)} {f1(y)}L{f1(x-z*.1)} {f1(y+z*.42)}L{f1(x+z*.6)} {f1(y-z*.55)}',stroke=col,sw=sw or f1(z*.24))
page(728,768,-9,.92,.44); s.path('M737 770q5 -7 9.5 -.6t9.5 -.6t9.5 -.6t9.5 -.6',stroke=RED,sw=4.5)
def pencil(x,y,ang,L=150,w=18,col=RED):
    with s.at(x,y,1,ang): s.poly([(0,0),(30,-w/2),(30,w/2)],'#ffe3bd'); s.poly([(0,0),(12,-w*.2),(12,w*.2)],darken(col,.1)); s.rect(28,-w/2,L-56,w,col); s.rect(28,-w/2,L-56,w*.32,lighten(col,.4)); s.rect(28,w*.2,L-56,w*.3,darken(col,.3)); s.rect(L-30,-w/2-1,12,w+2,'#ffcf3a'); s.path(f'M{L-18} {-w/2}h9a8 8 0 0 1 8 8v{w-16}a8 8 0 0 1 -8 8h-9Z','#ff9fc0')
def lens(x,y,r,hand,content):
    a=math.atan2(hand[1]-y,hand[0]-x); ca,sa=cos(a),sin(a); L=math.hypot(hand[0]-x,hand[1]-y); p=lambda d,o=0:(x+ca*d-sa*o,y+sa*d+ca*o)
    s.circle(x+7,y+11,r+9,NIGHT,opacity=.3); s.line(*p(r+4),*p(r+22),'#c98a2a',18); s.line(*p(r+22),*p(L+28),'#8c1630',25); s.line(*p(r+22),*p(L+28),'#e8324f',21); s.line(*p(r+24,5),*p(L+24,5),'#ff9aa8',5)
    cp=s.clip(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{r}"/>'); s.raw(f'<g clip-path="{cp}">'); content(); s.circle(x,y,r,'#8fe8ff',opacity=.13); s.path(f'M{f1(x+r*.2)} {f1(y-r)}L{f1(x-r*.55)} {f1(y+r)}H{f1(x-r*.95)}L{f1(x-r*.2)} {f1(y-r)}Z','#ffffff',opacity=.3); s.raw('</g>')
    s.circle(x,y,r+5,'none',stroke='#a8641c',sw=17); s.circle(x-1,y-2,r+5,'none',stroke='#ffc12e',sw=12); s.path(f'M{f1(x-(r+6)*.97)} {f1(y-(r+6)*.2)}A{r+6} {r+6} 0 0 1 {f1(x-(r+6)*.35)} {f1(y-(r+6)*.94)}',stroke='#fff0a8',sw=5); s.path(f'M{f1(x-r*.7)} {f1(y-r*.22)}A{f1(r*.74)} {f1(r*.74)} 0 0 1 {f1(x-r*.26)} {f1(y-r*.69)}',stroke='#ffffff',sw=7,opacity=.95)
LX,LY,LR,LH=642,744,80,(526,684)
def zoomed():
    s.rect(LX-90,LY-90,180,180,'#fffaf0'); s.path(f'M{LX-24} {LY-44}H{LX+90}M{LX-46} {LY-12}H{LX+90}M{LX-52} {LY+20}H{LX-20}M{LX-40} {LY+52}H{LX-16}',stroke='#7f6cc8',sw=14); tick(LX+20,LY+22,78,sw=20)
r2.limb(-1,(560,614),(508,626),(524,682)); lens(LX,LY,LR,LH,zoomed); fist(*LH,math.degrees(math.atan2(LY-LH[1],LX-LH[0])),1.16)
r2.limb(1,(858,594),(868,674),(820,718)); pencil(777,768,-50,L=134); pinch(816,721,130,1.16,flip=-1)
plaque(D0+94,DY+63,158,54,'check',YEL,size=44)


# ================================================================ 4. bind (behind the easel)
def flatbook(x,y,w,h,kind,d=26,rot=0,seed=1):
    """a closed book lying down with its spine to us; x,y = middle of its lower edge. kind 'star' = this very book"""
    Q=random.Random(seed)
    with s.at(x,y,1,rot):
        if kind=='star': f=s.grad('#2a1266','#7a2a93','#ea4f7c','#ffa765',angle=0); top=s.grad('#4a2a9a','#a24fc4','#ff7fa0','#ffc79a',angle=0)
        else: f=kind; top=lighten(kind,.3)
        s.poly([(-w/2+5,-h+3),(w/2-5,-h+3),(w/2-13,-h-d),(-w/2+13,-h-d)],top); s.rect(-w/2,-h,w,h,f,r=8); s.path(f'M{f1(-w/2)} {f1(-h*.35)}V-8a8 8 0 0 0 8 8H{f1(w/2-8)}a8 8 0 0 0 8 -8V{f1(-h*.35)}Z',NIGHT,opacity=.22)
        for sx in (-1,1): s.rect(sx*w*.38-4,-h,8,h,'#ffd447'); s.rect(sx*w*.38-4,-h*.35,8,h*.35,'#c98a2a')
        if kind=='star':
            for i in range(7): star(-w*.30+i*w*.062,-h*.5+Q.uniform(-.24,.24)*h,Q.choice([3.2,4.2,5]),STARS[i%5])
            s.rect(w*.13,-h*.66,w*.17,h*.3,CREAM,r=3)
        else: s.rect(-w*.2,-h*.64,w*.4,h*.28,lighten(kind,.5),r=3)
        s.path(f'M{f1(-w/2+9)} {f1(-h+4)}H{f1(w/2-14)}',stroke='#ffffff',sw=3,opacity=.5)
def screw(y0,y1,r=19):
    s.rect(-r+3,y0,2*r-6,y1-y0,'#8a4a35'); y=y0
    while y<y1-4: s.path(f'M{-r} {y+9}C{-r*.5} {y+13} {r*.5} {y+6} {r} {y}v7C{r*.5} {y+13} {-r*.5} {y+20} {-r} {y+16}Z','#f0b070'); s.path(f'M{r*.3:.1f} {y+7}Q{r*.7:.1f} {y+4} {r} {y}v7Q{r*.7:.1f} {y+11} {r*.3:.1f} {y+14}Z',WOOD); y+=13
PX,PY=1462,908; W1,W1d,W1l,W1t='#a8543a','#6b2f35','#d98a55','#ef a56a'.replace(' ','')
def press_back():
    s.path('M-158 -4H176L200 -20H-120Z',NIGHT,opacity=.34)
    s.poly([(-146,-48),(146,-48),(133,-82),(-136,-82)],W1t)
    for x0 in (-136,96): s.rect(x0,-262,40,200,W1); s.rect(x0+27,-262,13,200,W1d); s.rect(x0+4,-262,5,200,W1l)
    screw(-246,-184)
def press_front():
    s.rect(-148,-48,296,42,W1,r=5); s.rect(-148,-48,296,8,W1l,r=4); s.path('M-148 -20V-11a5 5 0 0 0 5 5H143a5 5 0 0 0 5 -5V-20Z',W1d,opacity=.6)
    for x0 in (-156,96): s.path(f'M{x0} -10H{x0+60}V2a5 5 0 0 1 -5 5H{x0+5}a5 5 0 0 1 -5 -5Z',W1d)
def press_beam():
    s.poly([(-152,-302),(152,-302),(139,-328),(-142,-328)],W1t); s.rect(-156,-304,312,66,W1,r=7); s.rect(-156,-304,312,9,W1l,r=4); s.path('M-156 -262V-245a7 7 0 0 0 7 7H149a7 7 0 0 0 7 -7V-262Q0 -250 -156 -262Z',W1d,opacity=.6)
    for x0 in (-118,118): s.circle(x0,-271,9,'#8a5a1c'); s.circle(x0-1,-272,8,'#ffcf4a'); s.circle(x0-3.5,-275,2.6,'#fff3b8')
with s.at(PX,PY):
    press_back()
    for i,(k,dx,w) in enumerate((('star',0,186),('#19b5a5',-4,178),('star',4,182),('#ffb02e',0,176))): flatbook(dx,-56-i*30,w,30,k,d=24 if i==3 else 10,seed=i+4)
    s.rect(-94,-204,188,28,W1l,r=5); s.rect(-94,-190,188,14,W1,r=5); s.rect(-94,-204,188,6,'#ffd0a0',r=3); s.poly([(-34,-204),(34,-204),(26,-218),(-26,-218)],'#ffcf4a'); s.poly([(8,-204),(34,-204),(26,-218),(8,-218)],'#c98a2a')
    press_front(); press_beam()
r4=Bot(1457,415,208,ORG,-8)
for sx in (-1,1): r4.leg(sx,r4.inv(1459+sx*49,574),YEL,lift=8)
r4.body(); binder_face(r4)
with s.at(PX,PY): screw(-392,-300)
def bar(x,y,L,ang):
    """the turning bar of the press, one end swung towards us"""
    with s.at(x,y,1,ang):
        s.rect(-L+5,-9,2*L-10,24,NIGHT,r=11,opacity=.3); s.rect(-L,-12,2*L,23,'#e8a45c',r=11); s.rect(-L,1,2*L,10,'#a8643a',r=5); s.rect(-L+12,-9,2*L-40,5,'#ffe0ae',r=2.5)
        for sx in (-1,1): s.circle(sx*L,0,18,'#a8641c'); s.circle(sx*L-1,-2,16.5,'#ffc12e'); s.circle(sx*L-6,-8,4.5,'#fff3b8')
        s.rect(-27,-19,54,37,'#8a5a1c',r=8); s.rect(-27,-19,54,31,'#ffc12e',r=8); s.rect(-21,-15,30,6,'#fff0a8',r=3)
BX,BY,BA=1460,523,-7; bar(BX,BY,112,BA); bp=lambda d:(BX+d*cos(rad(BA)),BY+d*sin(rad(BA)))
h1,h2=bp(-76),bp(76); r4.limb(-1,(1324,436),(1332,500),h1); r4.limb(1,(1580,412),(1586,476),h2); fist(*h1,BA,1.1); fist(*h2,BA,1.1)
plaque(PX,PY-270,152,54,'bind',ORG,size=44)

# ================================================================ 3. draw
EX,EY,EW,EH=1146,414,205,236                                              # the canvas: its far top corner and its own size
def on(u,v): return EX+.84*u,EY+.11*u+v
s.path('M1120 892H1330L1352 872H1160Z',NIGHT,opacity=.3); beam(1262,338,62,1150,1326,430,.22)
s.line(1228,398,1250,856,'#8a4a35',13)
for (x0,y0),(x1,y1) in (((1214,388),(1134,890)),((1238,388),(1334,908))): s.line(x0+4,y0+3,x1+4,y1,'#9a5a35',17); s.line(x0,y0,x1,y1,'#f0b070',13)
s.line(1152,796,1316,810,'#9a5a35',15); s.line(1152,793,1316,807,'#f0b070',10)
s.raw(f'<g transform="matrix(.84 .11 0 1 {EX} {EY})">')
s.rect(8,12,EW+6,EH,NIGHT,r=3,opacity=.35); s.poly([(EW,0),(EW+13,-9),(EW+13,EH-8),(EW,EH)],'#cbb7e0'); s.poly([(0,0),(EW,0),(EW+13,-9),(15,-9)],'#ffffff'); s.rect(0,0,EW,EH,CREAM)
cp=s.clip(f'<rect x="8" y="8" width="{EW-16}" height="{EH-16}"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(0,0,EW,EH,s.grad('#2f9bff','#6fd3ff','#d6f8ff'))
for k in range(12): a=math.pi*2*k/12; s.poly([(160,44),(160+260*cos(a),44+260*sin(a)),(160+260*cos(a+.24),44+260*sin(a+.24))],'#ffffff',opacity=.16)
s.circle(160,44,24,'#ffe14d'); s.circle(160,44,17,'#fff08a')
AX,AY=112,206; arc=lambda r,a0,a1: f'M{f1(AX+r*cos(rad(a0)))} {f1(AY-r*sin(rad(a0)))}A{r} {r} 0 0 0 {f1(AX+r*cos(rad(a1)))} {f1(AY-r*sin(rad(a1)))}'
for r,col in ((114,'#ff9a2e'),(100,'#ffe14d'),(86,'#4fd06a'),(72,'#8a5cf5')): s.path(arc(r,-4,184),stroke=col,sw=15,cap='butt')
s.path(arc(128,-4,130),stroke='#ff3f6e',sw=15)
for x,y,k in ((50,38,1),): s.circle(x,y,13*k,'#ffffff'); s.circle(x+16*k,y-5*k,16*k,'#ffffff'); s.circle(x+34*k,y,12*k,'#ffffff'); s.rect(x-4*k,y,42*k,13*k,'#ffffff',r=6*k)
s.path(f'M0 196Q52 158 112 184T{EW} 168V{EH}H0Z','#8ddb4a'); s.path(f'M0 216Q70 190 130 208T{EW} 200V{EH}H0Z','#4fb84a')
with s.at(118,196,.5): # the cat, in paint
    s.path('M-26 34C-34 0 -24 -20 -20 -34C-28 -52 -28 -70 -24 -84L-8 -70H10L26 -84C30 -68 30 -50 22 -34C30 -16 36 8 28 34Z','#6f62bd'); s.path('M28 30C62 34 66 -4 52 -20',stroke='#6f62bd',sw=11); s.path('M-14 -56q5 6 11 0M5 -56q5 6 11 0',stroke='#ffffff',sw=4.5); s.path('M-3 -46h8l-4 5Z','#ff9fc0'); s.ellipse(1,14,14,17,'#c9bff5')
glow(130,0,150,'#fff3b0',.6); s.raw('</g>'); s.raw('</g>')
a,b=on(-14,EH-2),on(EW+18,EH-2); s.poly([(a[0],a[1]),(b[0],b[1]),(b[0],b[1]+17),(a[0],a[1]+17)],'#f0b070'); s.poly([(a[0],a[1]+10),(b[0],b[1]+10),(b[0],b[1]+17),(a[0],a[1]+17)],'#9a5a35'); s.line(a[0]+3,a[1]+2,b[0]-3,b[1]+2,'#ffe0ae',4)
s.rect(1210,398,34,30,'#9a5a35',r=5); s.rect(1210,398,30,26,'#f0b070',r=5); s.circle(1225,411,5.5,'#ffcf4a')
for x0 in (1194,1280): s.line(x0,on((x0-EX)/.84,EH+14)[1]-4,x0,716,'#ffe0ae',4)
plaque(1237,739,150,54,'draw',AQUA,size=44)

r3=Bot(1011,703,224,AQUA,-6); s.ellipse(1024,898,132,17,NIGHT,opacity=.32)
for x,y,rx,ry,col in ((1092,914,9,4,'#ff3f6e'),(1108,906,4.5,2.4,'#ff3f6e'),(1040,922,7,3.4,'#ffe14d'),(966,920,6,3,'#2f8bff'),(978,928,3.6,2,'#2f8bff')): s.ellipse(x,y,rx,ry,col)
r3.leg(-1,r3.inv(973,872),'#ffcf3a',lift=6); r3.leg(1,r3.inv(1076,861),'#ffcf3a',lift=-20); r3.body(); painter_face(r3)
tip=on(AX+128*cos(rad(131)),AY-128*sin(rad(131))); BR=math.radians(103); hand=(tip[0]+82*cos(BR),tip[1]+82*sin(BR))
r3.limb(1,(1156,716),(1180,668),(hand[0]+3,hand[1]+10))
with s.at(*tip,1,103): s.path('M-4 0C4 -12 20 -11 32 -8V8C20 11 4 12 -4 0Z','#ff3f6e'); s.path('M10 5C18 9 26 8 32 8V2Z','#b81f4a'); s.rect(30,-9,20,18,'#d9d3ee',r=2); s.rect(30,2,20,7,'#a99bd0',r=2); s.path('M50 -8L64 -6.5H156a6 6 0 0 1 0 13H64L50 8Z','#ffcf3a'); s.path('M50 8L64 6.5H156a6 6 0 0 0 5 -6H50Z','#c98a2a')
pinch(*hand,-77,1.16,flip=-1)
# palette
r3.limb(-1,(862,752),(854,812),(898,822))
with s.at(948,828,1,-10):
    s.path('M-66 4C-70 -26 -34 -38 6 -37C48 -36 74 -18 70 6C66 32 30 36 14 30C2 25 -4 12 -16 14C-30 17 -28 34 -44 30C-58 27 -64 18 -66 4Z',NIGHT,opacity=.3); s.path('M-68 -1C-72 -31 -36 -43 4 -42C46 -41 72 -23 68 1C64 27 28 31 12 25C0 20 -6 7 -18 9C-32 12 -30 29 -46 25C-60 22 -66 13 -68 -1Z','#b0703f'); s.path('M-68 -5C-72 -35 -36 -47 4 -46C46 -45 72 -27 68 -3C64 23 28 27 12 21C0 16 -6 3 -18 5C-32 8 -30 25 -46 21C-60 18 -66 9 -68 -5Z','#ffd9a0')
    for x,y,col in ((-26,-28,'#ff3f6e'),(2,-33,'#ff9a2e'),(29,-28,'#ffe14d'),(48,-10,'#4fd06a'),(34,8,'#2f8bff'),(6,-8,'#8a5cf5')): s.ellipse(x+1.5,y+2.5,11.5,8,NIGHT,opacity=.18); s.ellipse(x,y,11,7.6,col); s.ellipse(x-3.5,y-2.5,3.6,2,'#ffffff',opacity=.75)
clasp(900,822,-8,1.12,wrist=200)


# lamp clipped to the easel
s.path('M1226 392L1206 340L1252 316',stroke='#1d0d42',sw=8); s.path('M1224 390L1204 339L1251 314',stroke='#8f7fd8',sw=3); s.circle(1205,340,7,'#ffcf3a')
with s.at(1262,322,1,14):
    s.path('M-34 16C-32 -16 -16 -26 0 -26C16 -26 32 -16 34 16Z',AQUA); s.path('M8 -25C22 -22 33 -10 34 16H15C17 0 14 -14 8 -25Z','#1f9a9c'); s.path('M-25 6C-22 -8 -16 -14 -8 -17',stroke='#c4fff6',sw=5); s.rect(-8,-35,16,12,'#1f9a9c',r=4); s.ellipse(0,16,34,6,'#fff0a0'); s.ellipse(0,18,15,5,'#ffffff')

# ================================================================ the floor in front
PAINT='#2ee6cf'
def can(x,y,r,h,col,drips=True):
    ry=r*.32; s.ellipse(x+r*.25,y+2,r*1.25,ry*1.1,NIGHT,opacity=.3)
    s.path(f'M{x-r} {y-h}V{y}A{r} {f1(ry)} 0 0 0 {x+r} {y}V{y-h}Z','#d9d3ee'); s.path(f'M{f1(x+r*.4)} {y-h}V{f1(y+ry*.92)}A{r} {f1(ry)} 0 0 0 {x+r} {y}V{y-h}Z','#a99bd0'); s.path(f'M{x-r} {f1(y-h*.72)}A{r} {f1(ry)} 0 0 0 {x+r} {f1(y-h*.72)}V{f1(y-h*.18)}A{r} {f1(ry)} 0 0 1 {x-r} {f1(y-h*.18)}Z',col); s.path(f'M{f1(x+r*.4)} {f1(y-h*.72+ry*.92)}A{r} {f1(ry)} 0 0 0 {x+r} {f1(y-h*.72)}V{f1(y-h*.18)}A{r} {f1(ry)} 0 0 1 {f1(x+r*.4)} {f1(y-h*.18+ry*.92)}Z',darken(col,.28))
    s.ellipse(x,y-h,r,ry,'#ffffff'); s.ellipse(x,y-h,r*.84,ry*.8,darken(col,.2)); s.ellipse(x,y-h+ry*.18,r*.78,ry*.6,col)
    if drips: s.path(f'M{f1(x-r*.72)} {f1(y-h+ry*.4)}V{f1(y-h+ry+7)}a4.5 4.5 0 0 0 9 0V{f1(y-h+ry*1.1)}q3 -3 6 1V{f1(y-h+ry+14)}a4.5 4.5 0 0 0 9 0V{f1(y-h+ry*.7)}Z',col)
def paw(x,y,rot,k,col):
    with s.at(x,y): s.raw('<g transform="scale(1 .7)">'); s.raw(f'<g transform="rotate({rot}) scale({k})">'); s.ellipse(0,4,8.5,6.6,col); [s.ellipse(a,b,3.4,4.4,col) for a,b in ((-9.5,-4),(-3.6,-8.5),(3.6,-8.5),(9.5,-4))]; s.raw('</g></g>')
def cat(x,y,k,paint):
    """asleep on the books; x,y = middle of the line it lies on"""
    A,D,L,ST='#a096ea','#7265c2','#f6f0ff','#5b4ea8'
    with s.at(x,y,k):
        s.ellipse(8,2,112,12,NIGHT,opacity=.3)
        body='M-84 0C-104 -40 -60 -98 8 -100C74 -102 112 -58 104 -14Q102 0 88 0Z'; cp=s.clip(f'<path d="{body}"/>'); s.path(body,A); s.raw(f'<g clip-path="{cp}">'); s.path('M60 -96C108 -70 120 -20 92 6H-20C54 -4 88 -44 60 -96Z',D)
        for d in ('M-2 -106C4 -90 4 -76 -4 -64','M28 -106C36 -88 36 -70 28 -56','M58 -98C68 -80 68 -62 60 -48','M86 -78C94 -64 94 -46 86 -34'): s.path(d,stroke=ST,sw=10)
        s.raw('</g>'); s.path('M-34 -82C-14 -92 6 -93 14 -92',stroke=lighten(A,.5),sw=6); s.path('M34 0C22 -42 60 -62 84 -40C100 -24 96 0 84 0Z',lighten(A,.1)); s.path('M40 -30C48 -46 68 -50 80 -38',stroke=D,sw=4); s.ellipse(38,-5,20,9.5,L); s.path('M28 -8v7M37 -9v8',stroke='#c9bdf0',sw=2.6)
        s.path('M-114 -34C-120 -62 -118 -88 -112 -96C-100 -92 -90 -82 -84 -74C-72 -78 -56 -78 -46 -74C-38 -82 -28 -92 -16 -96C-10 -86 -10 -60 -16 -34C-18 -8 -42 4 -65 4C-90 4 -112 -8 -114 -34Z',A); s.path('M-16 -96C-10 -86 -10 -60 -16 -34C-18 -8 -42 4 -65 4C-74 4 -82 2 -89 -1C-52 -4 -30 -40 -40 -78C-32 -86 -26 -92 -16 -96Z',D,opacity=.75)
        s.path('M-109 -86C-104 -83 -98 -77 -93 -71L-108 -58Z','#ff9fc0'); s.path('M-21 -86C-26 -83 -32 -77 -37 -71L-21 -58Z','#e07aa8'); s.path('M-72 -78L-70 -60M-60 -78L-61 -60',stroke=ST,sw=7); s.path('M-116 -36L-104 -34M-114 -24L-104 -25',stroke=ST,sw=6)
        s.ellipse(-65,-14,27,16,L); s.path('M-98 -34q10 11 21 0M-53 -34q10 11 21 0',stroke=NIGHT,sw=5); s.path('M-71 -24h12l-6 8Z','#ff6fa8'); s.path('M-65 -16q-7 9 -15 3M-65 -16q7 9 15 3',stroke=NIGHT,sw=3.2); s.path('M-92 -16L-124 -22M-92 -9L-122 -4M-38 -16L-8 -22M-38 -9L-10 -4',stroke='#ffffff',sw=2.4)
        s.ellipse(-38,-1,20,9.5,darken(paint,.25)); s.ellipse(-39,-2,19.5,9,paint); s.path('M-48 -5v6M-40 -6v7',stroke=darken(paint,.35),sw=2.6)
        s.path('M94 -10C132 -12 140 20 130 46C124 62 128 76 140 86',stroke=D,sw=23); s.path('M94 -12C130 -14 137 18 127 44C121 60 125 74 137 84',stroke=A,sw=17)
        for d in ('M112 -15L120 5','M121 13L141 16','M119 34L138 40'): s.path(d,stroke=ST,sw=7,cap='butt')
        s.path('M127 56C125 67 130 78 140 86',stroke=darken(paint,.35),sw=23); s.path('M124 54C121 66 126 76 137 84',stroke=paint,sw=17)
def standbook(x,y,w,h,rot):
    """this very book, finished; x,y = lower left corner of its cover"""
    Q=random.Random(8)
    with s.at(x,y,1,rot):
        s.poly([(0,0),(w+12,0),(w+58,14),(26,14)],NIGHT,opacity=.32); s.poly([(6,-h),(w,-h),(w+12,-h-10),(20,-h-10)],CREAM); s.poly([(w,-h),(w+12,-h-10),(w+12,-8),(w,0)],'#e2d6f2'); s.path(f'M{w+4} {-h-2}V-4M{w+8} {-h-6}V-6',stroke='#b9a9dd',sw=1.8)
        cp=s.clip(f'<rect x="0" y="{-h}" width="{w}" height="{h}" rx="6"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(0,-h,w,h,s.grad('#1a0b4a','#3a1478','#8e2a93','#ea4f7c','#ffa765'))
        put=[]
        for i in range(500):
            X,Y=Q.uniform(w*.14,w-5),-h*Q.uniform(.34,.97); z=Q.choice([2.2,2.8,3.6,4.6])
            if len(put)<30 and not (X<w*.86 and Y<-h*.56) and all(math.hypot(X-a,Y-b)>z+e+3.5 for a,b,e in put): put.append((X,Y,z)); star(X,Y,z,STARS[len(put)%5])
        s.path(f'M0 {f1(-h*.2)}Q{f1(w*.3)} {f1(-h*.3)} {f1(w*.6)} {f1(-h*.21)}T{w} {f1(-h*.24)}V0H0Z','#4a1a6b'); s.path(f'M0 {f1(-h*.1)}Q{f1(w*.5)} {f1(-h*.17)} {w} {f1(-h*.09)}V0H0Z','#2c0f47'); s.rect(0,-h,w*.09,h,'#120838',opacity=.45); s.raw('</g>')
        s.rect(w*.17,-h*.9,w*.62,h*.1,'#ffffff',r=3); s.rect(w*.17,-h*.76,w*.46,h*.1,'#ffffff',r=3); s.rect(w*.17,-h*.62,w*.5,h*.035,'#ffe680',r=2)
        with s.at(w*.56,-h*.21,w/210*.19): s.rect(-100,-100,200,200,'#ff6b5a',r=46); s.rect(-58,-68,116,136,'#efeaff',r=24); s.ellipse(-24,-12,13,19,NIGHT); s.ellipse(24,-12,13,19,NIGHT); s.path('M-20 22q20 22 40 0',stroke=NIGHT,sw=11); s.path('M-40 98V150M40 98V150',stroke='#e05545',sw=22)
        s.path(f'M4 {f1(-h+7)}V{f1(-h*.55)}',stroke='#ffffff',sw=3,opacity=.6)
# spilled paint and the tracks that lead to the cat
s.path('M892 950C880 936 906 926 926 930C946 922 972 932 964 944C980 952 958 964 938 959C920 968 898 962 892 950Z',darken(PAINT,.25)); s.path('M892 947C880 933 906 923 926 927C946 919 972 929 964 941C980 949 958 961 938 956C920 965 898 959 892 947Z',PAINT); s.path('M904 938Q916 931 930 933',stroke='#d2fff6',sw=4)
for i in range(5): paw(996+i*31,944+(10 if i%2 else -10),82,1.42,PAINT)
can(846,948,29,52,'#ff4f79'); can(898,962,24,38,PAINT)
for x1,y1,col in ((826,846,'#ffcf3a'),(858,838,'#8b6cff')): s.line(846,904,x1,y1,darken(col,.3),9); s.line(845,904,x1-1,y1,col,6)
s.path('M828 896A29 9.3 0 0 0 864 903V899A24 7 0 0 1 828 896Z','#ff4f79')
# scraps: a page that failed the check, crumpled tries, snippets
def ball(x,y,r,rot=0):
    s.ellipse(x+r*.2,y+r*.8,r*1.15,r*.3,NIGHT,opacity=.3)
    with s.at(x,y,r/30,rot):
        s.path('M-31 4C-33 -4 -27 -8 -27 -15C-24 -25 -15 -23 -11 -27C-3 -31 1 -23 8 -28C17 -31 20 -22 26 -18C32 -12 25 -6 30 1C34 9 25 13 24 19C18 28 11 21 4 26C-5 31 -9 23 -17 23C-27 21 -24 12 -31 4Z','#ffffff')
        s.path('M26 -18C32 -12 25 -6 30 1C34 9 25 13 24 19C18 28 11 21 4 26C-5 31 -9 23 -17 23C-8 18 -6 9 6 9C16 8 12 -4 20 -7C24 -9 26 -13 26 -18Z','#cbbcea'); s.path('M-31 4C-24 1 -18 8 -12 5C-6 3 -7 -6 -1 -8L6 9C-6 9 -8 18 -17 23C-27 21 -24 12 -31 4Z','#e8dff8')
        s.path('M-11 -27C-13 -19 -6 -16 -1 -8L6 9M8 -28C9 -20 3 -14 -1 -8M20 -7C14 -9 6 -8 -1 -8M-31 4C-24 1 -18 8 -12 5C-6 3 -7 -6 -1 -8',stroke='#a797d3',sw=2.8); s.path('M-23 -13L-13 -16M-21 -6L-13 -8M9 -19L17 -17',stroke='#7f6cc8',sw=3.4)
s.raw('<g transform="matrix(.86 -.10 .30 .36 592 940)">'); s.rect(-36,-44,82,102,NIGHT,r=4,opacity=.3); s.rect(-42,-54,82,104,'#fffaf0',r=4); s.path('M-28 -36H8',stroke='#7a4ff0',sw=9); s.path('M-28 -16H26M-28 0H18M-28 16H26M-28 32H6',stroke='#a596d6',sw=5); s.path('M-22 -26L24 38M24 -26L-22 38',stroke=RED,sw=8); s.raw('</g>')
ball(692,943,21,8); ball(748,930,16,80); ball(531,921,16,-40)
for x,y,rot,col in ((640,960,20,'#ffcf3a'),(662,926,70,PINK),(724,962,-25,AQUA),(778,958,40,'#ffffff'),(806,944,-10,'#ffcf3a')):
    with s.at(x,y,1,rot): s.poly([(-8,-4),(6,-6),(9,3),(-4,6)],col)
# the cat's bed
s.ellipse(1246,966,116,13,NIGHT,opacity=.34)
flatbook(1232,966,196,29,'#e8324f',seed=2); flatbook(1228,937,184,28,'#2f8bff',seed=5); flatbook(1234,909,176,28,'star',seed=9); cat(1230,871,.84,PAINT)
# finished copies
flatbook(1552,966,164,30,'star',seed=11,d=10); flatbook(1556,936,156,30,'star',seed=14,d=24); standbook(1376,963,94,122,-4)

# ================================================================ the cut edges of the house, and the night outside
def roof(n=318,w=58):
    for side in (0,1):
        X=(lambda x:x) if side==0 else (lambda x:1600-x)
        s.poly([(X(-10),n+30),(X(n+30),-10),(X(n+4),-10),(X(-10),n+4)],NIGHT,opacity=.36)
        s.poly([(X(-10),n+8),(X(n+8),-10),(X(-10),-10)],s.grad('#120838','#2b1470','#5a2ca0'))
        for (a,b,z,col) in ((36,40,9,0),(92,30,6,1),(150,26,8,2),(40,108,7,3),(96,86,5,0),(196,20,5,1),(26,168,6,2),(70,142,8,1),(134,70,6,3),(13,196,5,0),(12,78,4,1),(66,64,4,2)): star(X(a+(0 if side==0 else 9)),b+(0 if side==0 else 6),z,STARS[(col+side)%4])
        for k in range(10):
            t=k*42-26; cx,cy=t/math.sqrt(2),(n-w)-t/math.sqrt(2)
            with s.at(X(cx),cy,1,(-45 if side==0 else 45)+(-7 if side==0 else 7)): s.rect(-27,-13,54,17,'#1fa39b' if k%2 else AQUA,r=5); s.rect(-27,-3,54,7,'#147a80',r=3)
        s.poly([(X(-10),n+8),(X(n+8),-10),(X(n-w+8),-10),(X(-10),n-w+8)],'#ffcf9a' if side==0 else '#f4b680')
        s.poly([(X(-10),n+8),(X(n+8),-10),(X(n-8),-10),(X(-10),n-8)],'#e8935a' if side==0 else '#c9703f')
        for k in range(1,6): a=(n-w/2)*k/6; b=n-w/2+4-a; s.path(f'M{f1(X(a-10))} {f1(b-10)}L{f1(X(a+11))} {f1(b+11)}',stroke='#d99a58',sw=3); s.circle(X(a+10),b-14,3,'#c07a45'); s.circle(X(a-12),b+8,3,'#c07a45')
roof()
s.rect(-2,FRONT+2,1604,32,'#3a1550'); s.rect(-2,FRONT+2,1604,5,'#7a2b3c',opacity=.6)
for k,x in enumerate(range(-46,1600,148)): s.rect(x,FRONT+14,66,20,'#f2b47c' if k%2 else '#ffc48c'); s.path(f'M{x+14} 1004a19 13 0 0 1 38 0M{x+24} 1004a9 7 0 0 1 18 0',stroke='#d58f58',sw=2.6)
s.rect(-2,FRONT,1604,15,'#ffcf9a'); s.rect(-2,FRONT,1604,4.5,'#ffeccb'); s.path(''.join(f'M{x} {FRONT+4}V{FRONT+15}' for x in range(-20,1600,86)),stroke='#d08a52',sw=3)

s.save('/home/user/sky-book/art/back-end.svg')
