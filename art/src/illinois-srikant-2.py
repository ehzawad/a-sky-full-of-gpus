import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A number rides as cargo: 11 of 16 boxes (8 + 2 + 1), so 1/2 yes, 1/4 no, 1/8 yes, 1/16 yes.
# In front: four stops in a row, each crane looks for half as many boxes as the one before. Behind: one wide stop and a crowd of cranes.
s=Scene('illinois-srikant-2','harbor',title='Four small stops, or one wide stop with a crowd of cranes',
  desc='A harbor railway at sunset, seen from above. Along a curved track stand four cranes, each smaller than the one before, with signs 1/2, 1/4, 1/8 and 1/16. Eight boxes were lifted off at the first stop, none at the second, two at the third, and at the last stop the smallest crane lifts one box off a nearly empty wagon while Chip looks on from the engine. Across the water, one long station with a single stop is packed with dozens of cranes.')
c=s.c; INK=c.ink; R=random.Random(4); cos,sin,rad=math.cos,math.sin,math.radians
CORAL,TEAL,VIO,PINK,GOLD='#ff5a4d','#22bd9c','#8a63f5','#ff5fa2','#ffcf4a'
NAVY,NAVYL,NAVYD='#243a8c','#4e6bd0','#152257'
STEEL='#e4ecff'

# ------------------------------------------------------------------ helpers
def solid(d,col,dx=-9,dy=-8,k=.24,dark=None):
    """a flat shape with a darker plane along its right and lower side"""
    cp=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); s.path(d,dark or darken(col,k)); s.raw(f'<g transform="translate({dx} {dy})">'); s.path(d,col); s.raw('</g></g>')
def rrd(x,y,w,h,r): return f'M{f1(x+r)} {f1(y)}H{f1(x+w-r)}a{r} {r} 0 0 1 {r} {r}V{f1(y+h-r)}a{r} {r} 0 0 1 {-r} {r}H{f1(x+r)}a{r} {r} 0 0 1 {-r} {-r}V{f1(y+r)}a{r} {r} 0 0 1 {r} {-r}Z'
def pd(pts,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if close else '')
def symbol(name,fn):
    n=len(s.out); fn(); b=''.join(s.out[n:]); del s.out[n:]; s.defs.append(f'<g id="{name}">{b}</g>')
def use(name,x,y,k=1,flip=False): s.raw(f'<use href="#{name}" transform="translate({f1(x)} {f1(y)})'+(f' scale({-k if flip else k} {k})' if k!=1 or flip else '')+'"/>')
# the yard is drawn in a slanted view: x along the picture, d away from us, z up
BASE,KX,KY=868,.5,.46
def G(x,d=0,z=0): return x+KX*d,BASE-KY*d-z
def quad(pts,fill,**k): return s.poly([G(*p) for p in pts],fill,**k)
def box(x,d,z,w,dep,h,col,top=None,side=None,edge=0):
    """a box: x,d,z = its near lower left corner"""
    k=dict(stroke=None) if not edge else {}
    quad([(x,d,z+h),(x+w,d,z+h),(x+w,d+dep,z+h),(x,d+dep,z+h)],top or lighten(col,.42)); quad([(x+w,d,z),(x+w,d+dep,z),(x+w,d+dep,z+h),(x+w,d,z+h)],side or darken(col,.32)); quad([(x,d,z),(x+w,d,z),(x+w,d,z+h),(x,d,z+h)],col)

# ------------------------------------------------------------------ sunset sky and sea
HZ=348
s.rect(-2,-2,1604,HZ+4,s.grad('#173c8c','#3f6fd2','#9a86dd','#ff9b8e','#ffcf86'))
SX,SY=470,326
for r_,q,o in ((262,'#ff8fa6',.26),(196,'#ffa78c',.36),(136,'#ffd08c',.55)): s.circle(SX,SY,r_,q,opacity=o)
s.circle(SX,SY,86,'#fff0b0'); 
for x,y,w,col in ((980,62,260,'#6f8fe6'),(1500,96,300,'#7f8fe4'),(420,120,250,'#8a92e6'),(690,178,240,'#e79ac0'),(1010,208,330,'#f0a0b4'),(330,232,220,'#ffb59c'),(1420,214,280,'#eb9dbd'),(60,176,240,'#b08fdc')):
    s.path(rrd(x-w/2,y,w,16,8)+rrd(x-w*.3,y-13,w*.5,16,8)+rrd(x-w*.12,y+13,w*.44,13,6.5),col)
# far shore
s.path(f'M-4 {HZ}V306C60 292 120 300 180 318S300 312 350 326S420 338 470 {HZ}Z','#7a6cc4'); s.path(f'M560 {HZ}C600 330 660 334 720 322S860 330 900 {HZ}Z','#8f7bcf')
s.poly([(338,322),(343,268),(361,268),(366,322)],'#fff3e6'); s.poly([(354,268),(361,268),(366,322),(356,322)],'#e3c9d6'); s.poly([(340.5,304),(342,287),(362,287),(363.7,304)],'#ff5a4d'); s.rect(341,254,22,14,'#fff0a8',r=2); s.rect(338,266,28,5,NAVYD,r=2); s.path('M338 255Q352 238 366 255Z','#ff5a4d'); s.poly([(341,258),(232,240),(232,276)],'#fff0b0',opacity=.35)
for x,y,z in ((452,34,7),(560,70,5),(676,30,6),(780,66,7),(884,24,5),(934,104,5),(1452,40,6),(1530,150,5),(130,40,6),(38,104,5)): s.path(f'M{x} {y-z}L{x+z*.28:.1f} {y-z*.28:.1f}L{x+z} {y}L{x+z*.28:.1f} {y+z*.28:.1f}L{x} {y+z}L{x-z*.28:.1f} {y+z*.28:.1f}L{x-z} {y}L{x-z*.28:.1f} {y-z*.28:.1f}Z','#dfe6ff')
SEA=s.grad('#5f8fe0','#2f66bd','#204f9f')
s.rect(-2,HZ,1604,660,SEA); s.rect(-2,HZ,1604,4,'#ffd9a8')
d=''
for i in range(17):                                       # the sun on the water
    y=HZ+8+i*13; w=(150-i*4)*(1 if i%2 else .72)*R.uniform(.8,1.1); d+=rrd(SX-w/2+R.uniform(-16,16),y,w,6.5,3.2)
s.path(d,'#ffc98a')
d=d2=''
for i in range(46):
    x,y=R.uniform(0,1590),R.uniform(HZ+14,590); w=R.uniform(26,84)*(y-HZ+90)/250
    if abs(x-SX)<150: continue
    if i%2: d+=rrd(x,y,w,5,2.5)
    else: d2+=rrd(x,y,w,5,2.5)
s.path(d,'#8fb8f5'); s.path(d2,'#2458ab')

# ------------------------------------------------------------------ across the water: one stop, a crowd of cranes
IY=398
def small(col,ang,lk):
    def f():
        dk=darken(col,.30); tx,ty=36+72*cos(rad(ang)),-62-72*sin(rad(ang))
        s.path('M-23 0L-14 -46H14L23 0H13L7 -34H-7L-13 0Z',dk); s.rect(-18,-52,36,9,NAVYD,r=2)
        s.line(18,-60,tx,ty,dk,7); s.line(18,-60,tx,ty,lighten(col,.12),3.4); s.line(-8,-88,tx,ty,'#c9c4ee',1.5); s.line(tx,ty,tx,ty+lk,'#dcd8f6',1.7); s.path(f'M{f1(tx-7)} {f1(ty+lk+8)}V{f1(ty+lk)}H{f1(tx+7)}V{f1(ty+lk+8)}',stroke=NAVYD,sw=4)
        s.rect(-24,-86,44,36,col,r=8); s.path('M20 -78V-58a8 8 0 0 1 -8 8H-6C10 -54 18 -64 20 -78Z',dk)
        for ex in (-3,11): s.circle(ex,-70,6.4,'#ffffff'); s.circle(ex+2,-68,3.3,NIGHT)
    return f
COLS=[CORAL,TEAL,GOLD,VIO,PINK,'#f4f6ff','#ff9340']
for i,q in enumerate(COLS):
    for j,(a,l) in enumerate(((66,44),(48,30),(78,58))): symbol(f'illinois-srikant-2-c{i}{j}',small(q,a,l)); symbol(f'illinois-srikant-2-b{i}{j}',small(mix(q,'#8c86d8',.38),a,l))
MID=1168
s.poly([(690,IY-24),(1604,IY-24),(1604,IY+10),(672,IY+10)],'#ffd9b0')
# the board behind the crowd
def sign(x,y,w,t,size=42,post=0,h=74):
    if post:
        for sx in (-1,1): s.rect(x+sx*w*.34-7,y,14,post,NAVYD); s.rect(x+sx*w*.34-7,y,6,post,NAVY)
    s.rect(x-w/2+7,y-h/2+10,w,h,NIGHT,r=18,opacity=.25); s.rect(x-w/2,y-h/2,w,h,NAVYD,r=18); s.rect(x-w/2+7,y-h/2+7,w-14,h-14,'#ffffff',r=12); s.label(x,y,t,size=size,color=INK,weight=800)
sign(MID,84,372,'Shallow: 1 stop',44,post=190)
seq=[]; k=0
for row,(y,x0,st) in enumerate(((IY-20,742,43),(IY-2,722,46))):
    x=x0
    while x<1610:
        i=(k*3+row*2)%7; j=(k*2+row)%3; seq.append((x,y,f'illinois-srikant-2-{"b" if row==0 else "c"}{i}{j}',x>MID+10)); x+=st+R.uniform(-4,4); k+=1
for x,y,n,f in seq: use(n,x,y,1.22,flip=f)
print('cranes in the crowd',len(seq))
s.poly([(672,IY+10),(1604,IY+10),(1604,IY+42),(684,IY+42)],'#c65f56'); s.rect(672,IY+10,932,6,'#ffb58a')
for x in range(700,1604,58): s.rect(x,IY+18,9,24,'#8f3f4c',r=2)
d=''
for i in range(26): x=720+i*34+R.uniform(-8,8); d+=rrd(x,IY+48+R.choice((0,8,17,27)),R.uniform(16,34),5,2.5)
s.path(d,'#d98a94')
def minitrain(x,y,u=14):
    s.rect(x-134,y-3,268,4,NAVYD); s.rect(x-40,y-15,70,8,NAVY)
    for j,n in enumerate((4,4,3)):
        for i in range(n): X,Y=x-33+i*u,y-15-j*u; s.rect(X,Y-u,u-.8,u-.8,'#e8a024'); s.rect(X+1.6,Y-u+1.6,u-4.6,u-4.6,'#ffd65c')
        s.poly([(x-33+n*u-.8,y-15-j*u),(x-33+n*u+4,y-18-j*u),(x-33+n*u+4,y-18-(j+1)*u),(x-33+n*u-.8,y-15-(j+1)*u)],'#c47f16')
    s.rect(x+36,y-34,30,22,CORAL,r=4); s.rect(x+36,y-52,16,22,NAVY,r=3); s.rect(x+40,y-48,8,9,'#ffe9a8'); s.rect(x+56,y-46,7,14,NAVYD); s.rect(x+34,y-14,36,7,NAVYD)
    for q in (x-28,x+18,x+42,x+62): s.circle(q,y-6,6,NAVYD); s.circle(q,y-6,2.4,GOLD)
minitrain(MID,IY+10)

# ------------------------------------------------------------------ the pier with the curved track
def D(x):                                                 # how far away the track lies at place x
    u=min(1,max(0,(x-150)/730)); return 175*(1-u*u*(3-2*u))
XS=list(range(-260,1680,20))
curve=lambda off,z=0,xs=XS:[G(x,D(x)+off,z) for x in xs]
PIER,PIERL,PIERD,PIERX='#ea9a68','#f7b98a','#cf7a4e','#a14f42'
front,back=curve(-66),curve(330)
s.poly([(x+4,y+30) for x,y in back]+[(1700,1010),(-60,1010)],'#2a5cab')
s.poly(back+front[::-1],PIER)
d=''
for x in range(-240,1660,46): a,b=G(x,D(x)-66),G(x,D(x)+330); d+=f'M{f1(a[0])} {f1(a[1])}L{f1(b[0])} {f1(b[1])}'
s.path(d,stroke=PIERD,sw=3.5)
wall=[(x,y+70) for x,y in front]
s.poly(front+wall[::-1],PIERX); s.poly(front+[(x,y+13) for x,y in front][::-1],PIERL); s.poly([(x,y+13) for x,y in front]+[(x,y+20) for x,y in front][::-1],'#8a3d3c')
for x in range(-230,1660,92):                             # wooden piles
    a=G(x,D(x)-66); s.rect(a[0]-9,a[1]+20,18,62,'#8a3d3c',r=3); s.rect(a[0]-9,a[1]+20,7,62,'#b9654e',r=3)
# track bed, sleepers, rails
s.poly(curve(-18)+curve(142)[::-1],'#5a3f7d'); s.poly(curve(-18)+[(x,y+7) for x,y in curve(-18)][::-1],'#3f2a62')
d=''
for x in range(-240,1660,34):
    sl=(D(x+10)-D(x-10))/20; q=[]
    for off,sg in ((-6,-1),(128,-1),(128,1),(-6,1)): q.append(G(x+sg*8-sl*off*.35,D(x+sg*8)+off))
    d+=pd(q)
s.path(d,'#c58a63')
for g in (108,12):
    a=curve(g); s.poly(a+[(x,y+6) for x,y in a][::-1],'#2a1c4a'); s.poly([(x,y-6) for x,y in a]+a[::-1],STEEL)

# ------------------------------------------------------------------ docks and boxes
U=60
def dock(X,d,w,dep,col,h=44):
    """X = picture x of the near left corner"""
    x=X-KX*d; quad([(x,d-5,0),(x+w+10,d-5,0),(x+w+10,d+dep,0),(x,d+dep,0)],NIGHT,opacity=.18)
    box(x,d,0,w,dep,h,col,top='#ffe7c4',side=darken(col,.42)); quad([(x,d,h-9),(x+w,d,h-9),(x+w,d,h),(x,d,h)],'#fff8ea'); quad([(x,d,0),(x+w,d,0),(x+w,d,9),(x,d,9)],darken(col,.3))
    k=int(w//84)
    for i in range(k+1): a=G(x+24+i*(w-48)/max(1,k),d,0); s.rect(a[0]-8,a[1]-33,16,33,darken(col,.46),r=3); s.rect(a[0]-8,a[1]-33,6,33,darken(col,.16),r=3)      # square fender posts: round ones looked like wheels, and a stop must not look like a wagon
B0,B1,B2='#f2a92b','#ffd152','#ffe99a'
def crate(X,Y,u=U):
    """one box; X,Y = its near lower left corner in the picture"""
    ex,ey=KX*u,-KY*u; i=u*.12
    s.poly([(X,Y-u),(X+u,Y-u),(X+u+ex,Y-u+ey),(X+ex,Y-u+ey)],'#ffd873'); m=lambda a,b:(X+a*u+b*ex,Y-u+b*ey); s.poly([m(.13,.16),m(.87,.16),m(.87,.84),m(.13,.84)],'#fff0b5')
    s.poly([(X+u,Y),(X+u+ex,Y+ey),(X+u+ex,Y-u+ey),(X+u,Y-u)],'#c47f16'); m=lambda a,b:(X+u+a*ex,Y+a*ey-b*u); s.poly([m(.18,.13),m(.82,.13),m(.82,.87),m(.18,.87)],'#dc9a2c')
    s.rect(X,Y-u,u,u,B0); s.rect(X+i,Y-u+i,u-2*i,u-2*i,B1); s.path(f'M{f1(X+i)} {f1(Y-i)}L{f1(X+u-i)} {f1(Y-u+i)}',stroke=B0,sw=u*.12,cap='butt'); s.path(f'M{f1(X+i+5)} {f1(Y-u*.55)}V{f1(Y-u+i+5)}H{f1(X+u*.5)}',stroke='#fff3c0',sw=u*.055)
    s.rect(X,Y-1.5,u,1.5,'#b87414'); s.rect(X,Y-u,1.5,u,'#d8922a')
def stack(X,Y,w,h,u=U):
    for j in range(h):
        for i in range(w): crate(X+i*u,Y-j*u,u)
def ghost(X,Y,w,h,u=U):
    ex,ey=KX*u,-KY*u; W,H=w*u,h*u; k=dict(stroke='#ffffff',sw=5,dash='12 9',cap='butt')
    s.poly([(X,Y),(X+W,Y),(X+W+ex,Y+ey),(X+W+ex,Y-H+ey),(X+ex,Y-H+ey),(X,Y-H)],'#ffffff',opacity=.2)
    s.path(f'M{X} {Y}V{Y-H}H{X+W}V{Y}ZM{X} {Y-H}L{f1(X+ex)} {f1(Y-H+ey)}H{f1(X+W+ex)}L{X+W} {Y-H}M{f1(X+W+ex)} {f1(Y-H+ey)}V{f1(Y+ey)}L{X+W} {Y}',**k)
    for i in range(1,w): s.path(f'M{X+i*u} {Y}V{Y-H}',**k)
    for j in range(1,h): s.path(f'M{X} {Y-j*u}H{X+W}',**k)

# ------------------------------------------------------------------ cranes
def lattice(x0,y0,x1,y1,w0,w1,n,c1,c2,sw):
    a=math.atan2(y1-y0,x1-x0); L=math.hypot(x1-x0,y1-y0)
    with s.at(x0,y0,1,math.degrees(a)):
        d='';W=lambda t:(w0+(w1-w0)*t)/2
        for i in range(n): u,v=i/n,(i+1)/n; d+=f'M{f1(L*u)} {f1(W(u)*(1 if i%2 else -1))}L{f1(L*v)} {f1(W(v)*(-1 if i%2 else 1))}'
        s.path(d,stroke=c2,sw=sw*.62); s.path(f'M0 {f1(w0/2)}L{f1(L)} {f1(w1/2)}',stroke=c2,sw=sw); s.path(f'M0 {f1(-w0/2)}L{f1(L)} {f1(-w1/2)}',stroke=c1,sw=sw)
def lamp(x,y,r,ok):
    q='#1fb56b' if ok else '#f0304a'; s.circle(x,y,r*1.55,lighten(q,.35),opacity=.3); s.circle(x+r*.1,y+r*.14,r*1.16,NAVYD); s.circle(x,y,r*1.14,'#ffffff'); s.circle(x,y,r*.94,q)
    if ok: s.path(f'M{f1(x-r*.44)} {f1(y+r*.05)}L{f1(x-r*.1)} {f1(y+r*.38)}L{f1(x+r*.46)} {f1(y-r*.34)}',stroke='#ffffff',sw=r*.27)
    else: s.path(f'M{f1(x-r*.36)} {f1(y-r*.36)}L{f1(x+r*.36)} {f1(y+r*.36)}M{f1(x+r*.36)} {f1(y-r*.36)}L{f1(x-r*.36)} {f1(y+r*.36)}',stroke='#ffffff',sw=r*.27)
def crane(X,Y,k,col,tip,ok,mood,look=(.6,.7)):
    """X,Y = middle of the feet; tip = end of the boom, in picture units; k = size"""
    dk,dd,lt=darken(col,.25),darken(col,.45),lighten(col,.42); tx,ty=(tip[0]-X)/k,(tip[1]-Y)/k; ex,ey=32,-29
    with s.at(X,Y,k):
        s.ellipse(26,-6,112,13,NIGHT,opacity=.22)
        for sx in (-1,1): s.poly([(sx*66+ex,-8+ey),(sx*40+ex,-8+ey),(sx*28+ex,-164+ey),(sx*50+ex,-164+ey)],dd)
        s.rect(-52+ex,-98+ey,104,15,dd)
        for sx in (-1,1):
            s.poly([(sx*68,-10),(sx*40,-10),(sx*27,-166),(sx*52,-166)],col); a=(68,54,40,52) if sx>0 else (-40,-52,-37,-27); s.poly([(a[0],-10),(a[1],-10),(a[2],-166),(a[3],-166)],dk)
            s.rect(sx*54-30,-24,60,20,NAVYD,r=8)
            for w in (-16,16): s.circle(sx*54+w,-7,8.5,'#8ea0e0'); s.circle(sx*54+w,-7,3.4,NAVYD)
        s.rect(-54,-104,108,17,col); s.rect(-54,-93,108,6,dk)
        s.poly([(-72,-186),(72,-186),(72+ex,-186+ey),(-72+ex,-186+ey)],lt); s.poly([(72,-186),(72+ex,-186+ey),(72+ex,-162+ey),(72,-162)],dd); s.rect(-72,-186,144,25,col); s.rect(-72,-168,144,7,dk)
        s.path(f'M-28 -210a43 15 0 0 1 86 0V-196a43 15 0 0 1 -86 0Z',NAVYD); s.path('M-28 -210a43 15 0 0 1 20 -12V-184a43 15 0 0 1 -20 -12Z',NAVYL)
        # counterweight, house
        s.poly([(-116,-324),(-70,-324),(-70+20,-342),(-96,-342)],NAVYL); s.rect(-116,-324,50,92,NAVY); cp=s.clip('<rect x="-116" y="-324" width="50" height="92"/>'); s.raw(f'<g clip-path="{cp}">')
        for j in range(5): s.path(f'M-126 {-250+j*32-40}L-56 {-290+j*32-40}',stroke=GOLD,sw=11)
        s.raw('</g>')
        hx,hy=40,-36; s.poly([(-74,-340),(70,-340),(70+hx,-340+hy),(-74+hx,-340+hy)],lt,stroke=lt,sw=8); s.poly([(70,-340),(70+hx,-340+hy),(70+hx,-214+hy),(70,-210)],dd,stroke=dd,sw=8)
        solid(rrd(-80,-346,156,142,20),col,-9,-10,.2); s.path('M-64 -296V-318a14 14 0 0 1 14 -14h34',stroke=lighten(col,.6),sw=8)
        s.poly([(-86,-352),(80,-352),(80+hx,-352+hy),(-86+hx,-352+hy)],'#fff6e4',stroke='#fff6e4',sw=6); s.poly([(80,-352),(80+hx,-352+hy),(80+hx,-338+hy),(80,-338)],'#cdb59c',stroke='#cdb59c',sw=6); s.rect(-89,-355,172,19,'#ffe3bd',r=4)
        # face
        E=((-30,-286),(30,-286))
        for x,y in E:
            if mood=='glad': s.path(f'M{x-19} {y+8}q19 -27 38 0',stroke=NIGHT,sw=10)
            else: s.circle(x,y,24,'#ffffff'); s.circle(x+look[0]*10,y+look[1]*10,13,NIGHT); s.circle(x+look[0]*10-4.5,y+look[1]*10-5.5,4.6,'#ffffff')
        if mood=='glad': s.path('M-20 -250h40q-2 24 -20 24t-20 -24Z','#7a1f3f'); s.path('M-10 -232q10 -8 20 0q-4 6 -10 6t-10 -6Z','#ff8fa8')
        if mood=='happy': s.path('M-20 -250q20 21 40 0',stroke=NIGHT,sw=8)
        if mood=='puzzled': s.path('M-16 -236q8 -10 16 0t16 0',stroke=NIGHT,sw=8); s.path('M-50 -318q16 -14 34 -6M14 -326q18 -4 32 10',stroke=NIGHT,sw=7)
        if mood=='careful': s.path('M-14 -244q14 10 26 0',stroke=NIGHT,sw=8); s.path('M-2 -240q12 3 14 -2q3 16 -7 16t-7 -14Z','#ff7f9c')
        for sx in (-1,1): s.ellipse(sx*56,-256,11,8,'#ffb0a8',opacity=.8)
        # mast, stay, boom
        s.path(f'M-20 -372L{f1(tx)} {f1(ty)}',stroke=STEEL,sw=6); s.line(-20,-352,-20,-432,NAVYD,13); s.line(-22,-352,-22,-432,NAVYL,5)
        n=max(5,int(math.hypot(tx-92,ty+232)/44)); lattice(92,-232,tx,ty,40,20,n,col,dk,11)
        s.circle(92,-232,22,NAVYD); s.circle(92,-232,9,GOLD); s.circle(tx,ty,19,NAVYD); s.circle(tx,ty,8,GOLD)
    lamp(X-20*k,Y-450*k,max(31*k,17),ok)
def claw(x,top,w,t,size,tipy,reach,h=56,spread=0):
    """the number plate of a crane with two grabbing arms; x = middle, top = upper edge of the plate, reach = how far the arms hang down"""
    s.line(x,tipy,x,top-46,STEEL,6)
    s.path(f'M{x} {top-46}L{x-w/2+16} {top+4}M{x} {top-46}L{x+w/2-16} {top+4}',stroke=STEEL,sw=6)
    for sx in (-1,1):
        a=x+sx*(w/2-7); b=a+sx*spread; s.path(f'M{f1(a)} {top+h-10}L{f1(b)} {top+h+reach-14}L{f1(b-sx*15)} {top+h+reach}',stroke=NAVYD,sw=11); s.path(f'M{f1(a-2)} {top+h-10}L{f1(b-2)} {top+h+reach-16}',stroke=NAVYL,sw=4)
    s.circle(x,top-50,15,NAVYD); s.circle(x,top-50,6.5,GOLD)
    s.rect(x-w/2+5,top+7,w,h,NIGHT,r=12,opacity=.28); s.rect(x-w/2,top,w,h,NAVYD,r=12); s.rect(x-w/2+6,top+6,w-12,h-12,'#ffffff',r=8); s.label(x,top+h/2,t,size=size,color=INK,weight=900)

dock(-30,315,455,128,CORAL); dock(436,296,296,124,TEAL); dock(744,196,222,122,VIO); dock(985,142,300,112,PINK)
# stop 1: eight boxes found
crane(92,650,.93,CORAL,(284,52),True,'glad')
stack(164,676,4,2); claw(300,440,236,'1/2',50,52,34,spread=7)
# stop 2: none
crane(504,664,.72,TEAL,(618,196),False,'puzzled',(.5,.75))
ghost(560,684,2,2); claw(628,476,124,'1/4',42,196,34,h=52,spread=7)
# stop 3: two boxes
crane(790,708,.57,VIO,(886,360),True,'glad')
stack(822,728,2,1); claw(886,560,118,'1/8',38,360,30,h=48,spread=6)
# stop 4: just now
crane(1024,734,.47,PINK,(1128,446),True,'careful',(.75,.55))

# ------------------------------------------------------------------ the train at the last stop
WX,WW=918,262
def wheel(x,r,col=CORAL,y=857):
    s.circle(x+2,y-r+2,r,NAVYD); s.circle(x,y-r,r*.96,'#5a70cf'); s.circle(x,y-r,r*.8,col); s.circle(x,y-r,r*.62,darken(col,.2)); s.path(''.join(f'M{f1(x)} {f1(y-r)}L{f1(x+r*.7*cos(rad(a)))} {f1(y-r+r*.7*sin(rad(a)))}' for a in range(20,380,60)),stroke=lighten(col,.35),sw=r*.13); s.circle(x,y-r,r*.27,GOLD)
quad([(WX-6,0,0),(WX+WW+400,0,0),(WX+WW+400,122,0),(WX-6,122,0)],NIGHT,opacity=.3)
# flat wagon: room for sixteen boxes, now nearly empty
box(WX,4,46,WW,116,20,NAVY,top='#d9925c',side=NAVYD)
for i in range(4):
    for j in range(2): quad([(WX+11+i*60+5,8+j*55,66),(WX+11+i*60+55,8+j*55,66),(WX+11+i*60+55,8+j*55+45,66),(WX+11+i*60+5,8+j*55+45,66)],'#f6c792')
quad([(WX,4,60),(WX+WW,4,60),(WX+WW,4,66),(WX,4,66)],GOLD); quad([(WX+WW,4,60),(WX+WW,120,60),(WX+WW,120,66),(WX+WW,4,66)],'#c9861d')
for x in (WX+14,WX+131,WX+WW-14): a=G(x,4,53); s.circle(a[0],a[1],3.6,GOLD)
quad([(WX+11+3*60+12,72,66),(WX+11+3*60+58,72,66),(WX+11+3*60+58,112,66),(WX+11+3*60+12,112,66)],NIGHT,opacity=.28)       # shadow of the box in the air
crate(WX+72,790,15)                                       # the crumb that is left
for x in (WX+52,WX+WW-44): wheel(x,23,col='#6f86e0')
s.rect(WX+WW,812,30,11,NAVYD,r=4); s.circle(WX+WW+13,817,8,'#8ea0e0')
# the last box in the air
crate(1093,700); claw(1136,560,104,'1/16',34,446,72,h=48,spread=0)
for h in (0,1): s.path(f'M{1106+h*34} 716v{18-h*4}',stroke='#ffffff',sw=6)
# engine
L=1204; CX,CY,CS=1334,640,176
RAILG='#c9861d'
quad([(L+6,118,60),(L+196,118,60),(L+196,118,150),(L+6,118,150)],'#3a52b4'); quad([(L+6,6,60),(L+6,118,60),(L+6,118,150),(L+6,6,150)],'#1c2c74')
a,b,q=G(L+6,6,150),G(L+6,118,150),G(L+196,118,150); s.path(pd([a,b,q],False),stroke=GOLD,sw=9)
lev0,lev1=(1436,742),(1462,588); s.line(*lev0,*lev1,'#8ea0e0',11); s.line(lev0[0]-2,lev0[1],lev1[0]-2,lev1[1],STEEL,5); s.circle(*lev1,14,'#c93a40'); s.circle(lev1[0]-2,lev1[1]-2,11.5,CORAL)
CH='#ff7a3d'
HW,HR=(1220,562),(1454,632)
s.arm(CX-.46*CS,CY+.1*CS,CX-.78*CS,CY+.12*CS,*HW,CS,color=CH); s.arm(CX+.46*CS,CY+.1*CS,CX+.70*CS,CY+.34*CS,*HR,CS,color=CH)
s.chip(CX,CY,CS,pose='stand',mood='joy',color=CH,shadow=False,arms=False,look=(-6,0))
for h in (HW,HR): s.glove(*h,CS)
for r_ in (34,): s.path(f'M{f1(HW[0]+r_*cos(rad(200)))} {f1(HW[1]+r_*sin(rad(200)))}A{r_} {r_} 0 0 1 {f1(HW[0]+r_*cos(rad(262)))} {f1(HW[1]+r_*sin(rad(262)))}',stroke='#ffffff',sw=6)
with s.at(CX,CY,CS/200):                                  # driver's cap
    s.path('M-88 -96C-104 -150 -66 -172 0 -172S104 -150 88 -96Z',TEAL); s.path('M24 -171C80 -168 102 -146 88 -96H50C60 -124 54 -154 24 -171Z',darken(TEAL,.25)); s.path('M-74 -124C-76 -144 -60 -154 -38 -157',stroke=lighten(TEAL,.55),sw=9)
    s.path('M-90 -116Q0 -138 90 -116V-88Q0 -108 -90 -88Z',NAVYD); s.path('M-92 -94Q-70 -108 0 -110T92 -94Q60 -66 0 -72T-92 -94Z',NAVY); s.path('M-92 -94Q-70 -108 0 -110Q-50 -96 -66 -80Q-82 -84 -92 -94Z',NAVYL)
    s.circle(2,-126,17,'#c9861d'); s.circle(0,-128,15,GOLD); s.circle(-4,-132,4,'#fff3c4')
quad([(L+196,6,60),(L+196,118,60),(L+196,118,128),(L+196,6,128)],'#1c2c74'); a,b=G(L+196,6,128),G(L+196,118,128); s.line(*a,*b,RAILG,9)
box(L,4,42,332,116,22,NAVYD,top='#31489f',side='#0e1a47')
def cyl(x0,x1,dc,zc,r,col,n=9):
    P=lambda x,f: G(x,dc-r*cos(rad(f)),zc+r*sin(rad(f))); fs=[-66+181*i/n for i in range(n+1)]
    for f0,f1_ in zip(fs,fs[1:]):
        m=(f0+f1_)/2; q=lighten(col,.42) if 62<m<86 else lighten(col,.14) if 30<m<=112 else col if m>0 else darken(col,.24) if m>-34 else darken(col,.42); s.poly([P(x0,f0),P(x1,f0),P(x1,f1_),P(x0,f1_)],q,stroke=q,sw=1.2)
    s.poly([P(x1,f) for f in range(0,360,12)],darken(col,.38)); s.poly([G(x1,dc-r*.74*cos(rad(f)),zc+r*.74*sin(rad(f))) for f in range(0,360,12)],darken(col,.16)); s.poly([G(x1,dc-r*.2*cos(rad(f)),zc+r*.2*sin(rad(f))) for f in range(0,360,20)],GOLD)
cyl(L+198,L+318,62,112,48,NAVY); 
for x in (L+212,L+262,L+306):
    P=lambda f: G(x,62-49.5*cos(rad(f)),112+49.5*sin(rad(f))); s.path(pd([P(f) for f in range(-64,116,8)],False),stroke=GOLD,sw=8,cap='butt')
def top(x,z): return G(x,62,z)
a=top(L+240,158); s.path(f'M{a[0]-23} {a[1]+6}C{a[0]-24} {a[1]-34} {a[0]+24} {a[1]-34} {a[0]+23} {a[1]+6}Q{a[0]} {a[1]+15} {a[0]-23} {a[1]+6}Z',GOLD); s.path(f'M{a[0]+6} {a[1]-24}C{a[0]+22} {a[1]-20} {a[0]+24} {a[1]-6} {a[0]+23} {a[1]+6}Q{a[0]+14} {a[1]+11} {a[0]+5} {a[1]+11}Z','#c9861d'); s.path(f'M{a[0]-13} {a[1]-4}q1 -12 9 -15',stroke='#fff3c4',sw=5)
a=top(L+280,156)
s.poly([(a[0]-15,a[1]+8),(a[0]+15,a[1]+8),(a[0]+25,a[1]-56),(a[0]-25,a[1]-56)],CORAL); s.poly([(a[0]+4,a[1]+8),(a[0]+15,a[1]+8),(a[0]+25,a[1]-56),(a[0]+6,a[1]-56)],darken(CORAL,.28)); s.rect(a[0]-30,a[1]-68,60,15,GOLD,r=5); s.rect(a[0]+8,a[1]-68,22,15,'#c9861d',r=5); s.ellipse(a[0],a[1]-68,27,8,NAVYD)
SMK=(a[0],a[1]-78)
quad([(L+6,6,60),(L+196,6,60),(L+196,6,128),(L+6,6,128)],NAVY); quad([(L+184,6,60),(L+196,6,60),(L+196,6,128),(L+184,6,128)],NAVYD); a,b=G(L+4,6,128),G(L+198,6,128); s.line(*a,*b,GOLD,11)
a=G(L+22,6,114); s.path(f'M{f1(a[0])} {f1(a[1]+26)}V{f1(a[1])}H{f1(a[0]+44)}',stroke=NAVYL,sw=6)
a=G(L+101,6,92); s.circle(a[0],a[1],22,GOLD); s.poly([(a[0]+(15 if i%2==0 else 6.6)*sin(rad(i*36)),a[1]-(15 if i%2==0 else 6.6)*cos(rad(i*36))) for i in range(10)],NAVY)
# front: cowcatcher, lamp, wheels
s.poly([G(L+332,4,42),G(L+374,4,4),G(L+374,120,4),G(L+332,120,42)],CORAL); s.poly([G(L+326,4,42),G(L+332,4,42),G(L+374,4,4),G(L+326,4,4)],darken(CORAL,.3))
for q in (24,54,84): s.line(*G(L+333,q,40),*G(L+373,q,6),'#ffd0c4',7)
a=G(L+335,62,166); s.poly([(a[0]-6,a[1]+14),(a[0]+6,a[1]+14),(a[0]+3,a[1]+30),(a[0]-9,a[1]+30)],NAVYD); s.circle(a[0],a[1],28,'#ffe9a0',opacity=.4); s.circle(a[0],a[1],18,NAVYD); s.circle(a[0]+1,a[1],14,'#fff3b4')
s.rect(L+2,818,330,6,GOLD)
for x,r in ((L+58,38),(L+142,38),(L+222,25),(L+284,25)): wheel(x,r)
s.line(L+58,829,L+142,829,'#8ea0e0',11); s.line(L+58,827,L+142,827,STEEL,5)
for x in (L+58,L+142): s.circle(x,829,7,GOLD)
# steam leaves to the right
for x,y,r in ((SMK[0]+4,SMK[1]-16,20),(SMK[0]+30,SMK[1]-46,29),(SMK[0]+66,SMK[1]-88,40)): s.circle(x+4,y+6,r,'#c9d8fb')
for x,y,r in ((SMK[0]+4,SMK[1]-16,20),(SMK[0]+30,SMK[1]-46,29),(SMK[0]+66,SMK[1]-88,40)): s.circle(x,y,r-1,'#ffffff')

# ------------------------------------------------------------------ front: water, the other sign, a gull, two children who count along
d=d2=''
for x in range(-230,1660,92):
    a=G(x,D(x)-66); d+=rrd(a[0]-21,a[1]+78,42,7,3.5)
s.path(d,'#9cc4fa')
d=d3=''
for i in range(44):
    x=R.uniform(0,1570); y0=max(G(x_,D(x_)-66)[1] for x_ in (x-60,x+40))+92
    if y0>990: continue
    y=R.uniform(y0,994); w=R.uniform(26,70)
    if i%3==0: d3+=rrd(x,y,w,5.5,2.7)
    elif i%3==1: d+=rrd(x,y,w,5.5,2.7)
    else: d2+=rrd(x,y,w,5.5,2.7)
s.path(d,'#7fb0f5'); s.path(d2,'#1d4a96'); s.path(d3,'#ffb07f')
for x in (100,330): s.line(x,834,x,880,STEEL,7); s.circle(x,834,7,NAVYD)
sign(215,914,350,'Deep: 4 stops',44)
def gull(x,y,k=1,flip=False):
    """standing gull, x,y = its feet"""
    with s.at(x,y,k,0,flip):
        s.path('M-5 -14V0M7 -14V0',stroke='#ff8a2f',sw=4); s.path('M-34 -34C-24 -14 6 -8 20 -18C32 -26 30 -44 22 -52C10 -42 -8 -40 -34 -34Z','#ffffff'); s.path('M-46 -34C-28 -22 -6 -20 8 -28C14 -34 10 -42 2 -42C-14 -42 -30 -36 -46 -34Z','#93a7d8'); s.path('M-46 -34C-38 -29 -30 -26 -22 -25L-28 -35Z',NAVYD)
        s.circle(18,-58,13,'#ffffff'); s.path('M29 -62L46 -56L29 -52Z',GOLD); s.circle(21,-61,3,NIGHT)
gull(352,878,1.05)
def fly(x,y,k): s.path(f'M{x-26*k} {y-9*k}Q{x-13*k} {y-17*k} {x} {y}Q{x+13*k} {y-17*k} {x+26*k} {y-9*k}Q{x+12*k} {y-9*k} {x} {y+7*k}Q{x-12*k} {y-9*k} {x-26*k} {y-9*k}Z','#ffffff')
fly(536,196,.8); fly(432,176,.6); fly(818,140,.7)
def child(x,y,skin,hair,vest,do,hand):
    """x,y = the seat; a small figure looking up at the cranes"""
    arm=darken(vest,.12)
    s.path(f'M{x-14} {y-34}Q{x-26} {y-20} {x-18} {y-6}',stroke=arm,sw=10); solid(rrd(x-19,y-42,38,52,15),vest,-5,-4,.22); s.rect(x-19,y-24,38,6,'#ffffff')
    s.rect(x-5,y-50,10,12,darken(skin,.18),r=3)
    if do=='bun': s.circle(x+7,y-88,10,hair)
    if do=='curls':
        for a,b,r in ((-15,-76,9),(-9,-86,10),(4,-89,11),(15,-82,10),(19,-70,9),(17,-60,7)): s.circle(x+a,y+b,r,hair)
    s.circle(x,y-64,19.5,skin); s.path(f'M{x+9} {y-81}A19.5 19.5 0 0 1 {x+2} {y-44.6}A30 30 0 0 0 {x+9} {y-81}Z',darken(skin,.14))
    if do=='bun': s.path(f'M{x-20} {y-66}C{x-20} {y-90} {x+20} {y-92} {x+20} {y-62}C{x+12} {y-66} {x+6} {y-74} {x+2} {y-78}C{x-4} {y-72} {x-12} {y-68} {x-20} {y-66}Z',hair)
    else: s.path(f'M{x-18} {y-70}Q{x-6} {y-86} {x+14} {y-78}Q{x+2} {y-74} {x-18} {y-70}Z',hair)
    s.ellipse(x-9,y-66,2.7,3.6,NIGHT); s.ellipse(x+2,y-67,2.7,3.6,NIGHT); s.path(f'M{x-10} {y-57}q6 6 12 -1',stroke=NIGHT,sw=3); s.ellipse(x-13,y-59,4,2.6,'#ff8f8f',opacity=.7)
    s.path(f'M{x+13} {y-34}Q{x+22} {y-46} {hand[0]} {hand[1]}' if hand[0]>x else f'M{x-13} {y-34}Q{x-26} {y-44} {hand[0]} {hand[1]}',stroke=arm,sw=10); s.circle(hand[0],hand[1],6.5,skin)
def boat(x,y):
    s.ellipse(x,y+38,132,9,'#1d4a96')
    child(x-34,y+2,'#8d5a3b','#2a1230','#ffcf4a','curls',(x-66,y-76)); child(x+30,y+2,'#f1c19b','#8a3d1f','#22bd9c','bun',(x+62,y-70))
    d=f'M{x-112} {y-8}Q{x} {y+10} {x+112} {y-14}Q{x+104} {y+22} {x+78} {y+38}H{x-80}Q{x-104} {y+22} {x-112} {y-8}Z'; solid(d,'#ffffff',-7,-5,dark='#c3cdf0'); cp=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); s.path(f'M{x-120} {y+12}Q{x} {y+28} {x+120} {y+6}V{y+22}Q{x} {y+44} {x-120} {y+28}Z','#ff5a4d'); s.raw('</g>')
    s.path(f'M{x-114} {y-8}Q{x} {y+10} {x+114} {y-14}',stroke='#c58a63',sw=9); s.path(f'M{x-128} {y+37}q12 -9 24 0t24 0t24 0t24 0t24 0t24 0t24 0t24 0t24 0t24 0',stroke='#9cc4fa',sw=6)
boat(604,952)

s.save('/home/user/sky-book/art/illinois-srikant-2.svg')
