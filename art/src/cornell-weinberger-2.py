import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('cornell-weinberger-2','maple-falls',title='A dial that makes a boast weigh less',
  desc='In an old pharmacy with tall shelves of colored jars stands a giant brass scale. Chip, a violet computer chip in a white coat, turns a big temperature dial toward hot. In the left pan a steaming gold weight marked 80% sure has shrunk until it balances the ten round pills in the right pan, eight green with check marks and two red with crosses. A dashed outline shows the left pan hanging lower before, with a bigger weight marked Too sure. A cat and a doctor look on.')
c=s.c; INK=c.ink; cos,sin,rad,pi=math.cos,math.sin,math.radians,math.pi
CREAM='#fff3dc'; GOLD,GOLDD,GOLDL='#ffc93c','#d9912a','#ffe9a3'
RED,YEL,BLU,GRN='#f0463f','#ffc42e','#2f86ea','#2fbf6b'
BR,BRL,BRD,BRDD='#e5a02f','#ffd873','#a9651b','#70401a'                                      # brass

# ================================================================== helpers
def curve(P,closed=True,k=1/6):
    """a soft curve through the points; a point with a third value is a sharp corner"""
    n=len(P); g=lambda i:P[i%n] if closed else P[max(0,min(n-1,i))]; d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        a,p,q,b=g(i-1),g(i),g(i+1),g(i+2); u=(0,0) if len(p)>2 else ((q[0]-a[0])*k,(q[1]-a[1])*k); v=(0,0) if len(q)>2 else ((b[0]-p[0])*k,(b[1]-p[1])*k)
        d+=f'C{f1(p[0]+u[0])} {f1(p[1]+u[1])} {f1(q[0]-v[0])} {f1(q[1]-v[1])} {f1(q[0])} {f1(q[1])}'
    return d+('Z' if closed else '')
@contextlib.contextmanager
def inside(d):
    """everything drawn in here is cut to the shape d (a path string or svg shapes)"""
    cp=s.clip(d if d[0]=='<' else f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def glow(col,o0,mid=.5,k=.45):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*k:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def fade(col,o0,o1,x1=0,y1=0,x2=0,y2=1):
    i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def symbol(name,draw):
    """draw once into the defs, place many times with use()"""
    keep=s.out; s.out=[]; draw(); s.defs.append(f'<g id="cwb2{name}">'+''.join(s.out)+'</g>'); s.out=keep
def use(name,x,y,k=1,rot=0,flip=False,op=None): s.raw(f'<use href="#cwb2{name}" transform="translate({f1(x)} {f1(y)})'+(f' rotate({f1(rot)})' if rot else '')+f' scale({-k if flip else k:.3g} {k:.3g})"'+(f' opacity="{op}"' if op else '')+'/>')

# ================================================================== maple leaves and maple trees
HALF=[(0,-100),(9,-74),(24,-79),(17,-47),(22,-36),(45,-58),(50,-44),(76,-53),(66,-29),(92,-20),(58,-1),(62,17),(38,13),(33,28),(5,20)]
def leafsym(name,col):
    def f():
        full=HALF+[(-x,y) for x,y in HALF[:0:-1]]; d='M'+'L'.join(f'{x} {y}' for x,y in full)+'Z'
        s.path('M0 16C3 40 6 58 15 74',stroke=darken(col,.35),sw=7); s.path(d,col,col,6); s.path('M'+'L'.join(f'{x} {y}' for x,y in HALF)+'L0 20Z',mix(col,'#7a1236',.22))
        s.path('M0 18V-78M0 14L52 -34M0 14L-52 -34M0 16L44 6M0 16L-44 6',stroke=mix(col,'#fff0b8',.42),sw=4.5)
    symbol('L'+name,f)
LC={'r':'#e23b33','o':'#f4772f','a':'#ffa72e','g':'#ffcb45','c':'#b8263c'}
for k_,v in LC.items(): leafsym(k_,v)
TREES={'r':('#e8492f','#b52a3a','#ff7a45'),'o':('#f27a2e','#c94a2e','#ffa646'),'g':('#ffb02f','#dc7a2a','#ffd766'),'c':('#c9303a','#8f1f3f','#ee5a45')}
def crownsym(name,cols,seed):
    """a maple crown about 85 units in radius around 0,0, lit from the top left"""
    base,dk,lt=cols; R=random.Random(seed)
    C=[(0,0,46)]+[(60*cos(2*pi*i/9+.3)*R.uniform(.74,1.02),52*sin(2*pi*i/9+.3)*R.uniform(.8,1.0),R.uniform(22,33)) for i in range(9)]
    def f():
        un=''.join(f'<circle cx="{f1(a)}" cy="{f1(b)}" r="{f1(r)}"/>' for a,b,r in C)
        with inside(un):
            s.rect(-110,-104,220,208,dk); s.raw(f'<g fill="{base}">'+''.join(f'<circle cx="{f1(a-r*.24)}" cy="{f1(b-r*.28)}" r="{f1(r)}"/>' for a,b,r in C)+'</g>')
            L=[q for q in C if q[0]<30 and q[1]<14]
            s.raw(f'<g fill="{lt}">'+''.join(f'<circle cx="{f1(a-r*.46)}" cy="{f1(b-r*.5)}" r="{f1(r*.62)}"/>' for a,b,r in L)+'</g>'); s.raw(f'<g fill="{base}">'+''.join(f'<circle cx="{f1(a-r*.28)}" cy="{f1(b-r*.3)}" r="{f1(r*.6)}"/>' for a,b,r in L)+'</g>')
        d=''
        for _ in range(13):
            a=R.uniform(0,2*pi); q=R.uniform(.2,.95); x,y=58*q*cos(a),4+48*q*sin(a); d+=f'M{f1(x-8)} {f1(y)}q8 -10 16 0q-8 6 -16 0Z'
        s.path(d,dk,opacity=.5)
    symbol('K'+name,f)
def treesym(name,trunk='#6b3a33'):
    """a maple about 200 units tall, foot at 0,0"""
    def f(): s.path('M-10 2C-6 -30 -7 -60 -5 -92H7C6 -60 7 -30 12 2Z',trunk); s.path('M2 2C4 -30 3 -60 3 -92H7C6 -60 7 -30 12 2Z',darken(trunk,.3)); s.path('M0 -56C-10 -74 -24 -82 -34 -88M2 -50C14 -70 26 -78 36 -82',stroke=trunk,sw=6); use('K'+name,0,-126)
    symbol('T'+name,f)
for k_,v in TREES.items():
    for j in (0,1): crownsym(f'{k_}{j}',v,f'{k_}{j}'); treesym(f'{k_}{j}')

# ================================================================== the wall of jars
WALL,WALLD='#17485a','#0f3547'; WO,WOD,WOL='#8f4a35','#5f2f2d','#b96a42'
s.rect(-2,-2,1604,1004,s.grad('#123d50','#1b5669','#17485a'))
DIM=lambda q,k=.14: mix(q,'#17485a',k)
def bottle(kind,col,icon):
    """one jar or bottle, foot at 0,0; colors are dimmed so that the scale in front stays the star"""
    q,dk,lt=DIM(col),DIM(darken(col,.42),.14),DIM(lighten(col,.5),.10); cr,crd=DIM('#ffeccb',.06),DIM('#e0b98a',.10); br=DIM(GOLD,.10)
    def ic(x,y,k):
        with s.at(x,y,k):
            if icon=='leaf': s.path('M0 13C-13 4 -11 -11 0 -17C11 -11 13 4 0 13Z',dk); s.line(0,18,0,-9,cr,2.5)
            if icon=='moon': s.path('M6 -15C-14 -16 -20 8 -5 15C2 18 10 15 13 9C2 12 -8 0 6 -15Z',dk)
            if icon=='drop': s.path('M0 -17C10 -4 12 2 11 6A11 11 0 0 1 -11 6C-12 2 -10 -4 0 -17Z',dk)
            if icon=='star': s.path('M0 -16L4.5 -5L16 -4.500L7 3L10 14.500L0 8L-10 14.500L-7 3L-16 -4.500L-4.500 -5Z',dk)
            if icon=='sun': s.circle(0,0,8,dk); s.path(''.join(f'M{f1(11*cos(i*pi/4))} {f1(11*sin(i*pi/4))}L{f1(16*cos(i*pi/4))} {f1(16*sin(i*pi/4))}' for i in range(8)),stroke=dk,sw=3.5)
    if kind=='pot':                                                        # a porcelain jar with a colored band
        d='M-33 0C-44 -16 -44 -58 -34 -76H34C44 -58 44 -16 33 0Z'; s.path(d,cr)
        with inside(d): s.path('M16 -80H50V4H6C24 -14 28 -56 16 -80Z',crd); s.rect(-50,-58,100,40,q); s.path('M20 -58H50V-18H18C24 -34 24 -46 20 -58Z',dk,opacity=.55); s.rect(-50,-60,100,4,br); s.rect(-50,-19,100,4,br)
        s.ellipse(0,-38,19,17,cr); ic(0,-38,.72); s.rect(-38,-84,76,11,q,r=5); s.path('M-28 -84C-24 -100 24 -100 28 -84Z',q); s.path('M8 -96C22 -94 26 -90 28 -84H12Z',dk); s.circle(0,-101,7,br); s.path('M-32 -66C-38 -50 -38 -30 -33 -14',stroke='#ffffff',sw=4,opacity=.6)
    if kind=='flask':                                                      # round glass bottle with a stopper
        d='M-12 -92V-66C-42 -58 -44 -10 -30 0H30C44 -10 42 -58 12 -66V-92Z'; s.path(d,q)
        with inside(d): s.path('M10 -96H50V4H0C30 -8 34 -46 6 -62Z',dk,opacity=.75); s.path('M-50 -40Q-24 -48 0 -42T50 -42V-52H-50Z',lt,opacity=.35)
        s.rect(-17,-98,34,9,lt,r=4); s.circle(0,-109,11,lt); s.circle(-3,-112,3.5,'#ffffff',opacity=.8); s.rect(-20,-44,40,28,cr,r=4); ic(0,-30,.55); s.path('M-32 -44C-36 -32 -35 -18 -30 -9',stroke='#ffffff',sw=4.5,opacity=.65)
    if kind=='tall':
        d='M-9 -124V-104C-24 -98 -25 -88 -25 -80V0H25V-80C25 -88 24 -98 9 -104V-124Z'; s.path(d,q); s.path('M9 -124V-104C24 -98 25 -88 25 -80V0H8C14 -30 14 -70 4 -100V-124Z',dk,opacity=.75)
        s.rect(-13,-133,26,14,DIM('#c98a52',.2),r=3); s.rect(-25,-64,50,38,cr); ic(0,-45,.68); s.path('M-17 -88V-72M-17 -20V-10',stroke='#ffffff',sw=4.5,opacity=.65)
    if kind=='squat':
        d='M-36 0C-42 -10 -42 -40 -36 -50H36C42 -40 42 -10 36 0Z'; s.path(d,q); s.path('M36 -50C42 -40 42 -10 36 0H12C24 -14 24 -36 16 -50Z',dk,opacity=.75); s.rect(-34,-62,68,14,br,r=5); s.rect(4,-62,30,14,DIM(GOLDD,.2),r=5); s.rect(-21,-41,42,30,cr,r=4); ic(0,-26,.55); s.path('M-31 -40C-34 -28 -34 -20 -31 -12',stroke='#ffffff',sw=4,opacity=.65)
JAR=[('pot',RED,'leaf'),('flask','#8f7bff','moon'),('tall','#ff8a3d','sun'),('squat','#2fb8a0','drop'),('pot','#2f86ea','star'),('flask','#ff7a4a','leaf'),('tall','#35c4a4','moon'),('squat','#e0508a','star'),('pot','#ffb02f','drop'),('flask','#3fb06a','sun'),('tall','#c94f8a','drop'),('squat','#4f7ff0','leaf')]
for i,(a_,b_,c_) in enumerate(JAR): symbol(f'j{i}',lambda a_=a_,b_=b_,c_=c_: bottle(a_,b_,c_))
def cabinet(x0,x1,seed,order):
    """shelves full of jars above rows of small drawers"""
    s.rect(x0,-2,x1-x0,1004,WOD); SH=(116,262,408,554,700); R=random.Random(seed); n=0
    for j,y in enumerate(SH):
        y0=(SH[j-1]+16) if j else -2; s.rect(x0+14,y0,x1-x0-28,y-y0,s.grad('#0d2f40','#174c5e')); s.rect(x0+14,y0,x1-x0-28,14,'#081f2c',opacity=.55)
        x=x0+56
        while x<x1-40:
            i=order[n%len(order)]; n+=1; use(f'j{i}',x,y,R.uniform(.98,1.08)); x+=93
        s.rect(x0,y,x1-x0,17,WO); s.rect(x0,y,x1-x0,5,WOL); s.rect(x0,y+17,x1-x0,6,'#081f2c',opacity=.45)
    for x in (x0,x1-16): s.rect(x,-2,16,1004,WO); s.rect(x,-2,5,1004,WOL)
    k=0; w=(x1-x0-32)/round((x1-x0-32)/106)
    for r_ in range(2):
        x=x0+16
        while x<x1-20: y=722+r_*70; s.rect(x+4,y,w-8,62,WO,r=4); s.rect(x+4,y,w-8,5,WOL,r=2); s.rect(x+4,y+56,w-8,6,darken(WO,.3),r=2); s.circle(x+w/2+1,y+35,9,BRDD); s.circle(x+w/2,y+33,8.5,DIM(GOLD,.12)); s.circle(x+w/2-3,y+30,2.8,GOLDL); x+=w
cabinet(-26,574,1,(1,4,2,7,0,9,10,5,3,8,6,11,0,2)); cabinet(1026,1626,2,(8,5,6,0,11,1,2,4,10,3,9,7,5,8))

# evening shade over the shelves, so that the scale shines
s.rect(-2,-2,1604,1004,'#0b2f4a',opacity=.21)

# ================================================================== the tall window with maples outside
WX,WR,WY,WB=800,206,232,706
arch=lambda r,b:f'M{WX-r} {b}V{WY}A{r} {r} 0 0 1 {WX+r} {WY}V{b}Z'
s.path(arch(WR+30,WB+60),WOD); s.path(arch(WR+22,WB+60),WO); s.path(f'M{WX-WR-20} {WB+60}V{WY}A{WR+20} {WR+20} 0 0 1 {WX+40} {WY-WR-16}',stroke=WOL,sw=6)
with inside(arch(WR,WB)):
    s.rect(560,0,480,720,s.grad('#15435f','#3e8fa3','#a9cdb6','#ffdcb0','#ffcf96'))
    s.circle(886,330,190,glow('#ffe7a8',.9)); s.circle(886,330,46,'#ffe08a')
    s.path('M560 430C640 380 720 400 800 420C880 384 960 380 1040 410V720H560Z','#8b8fb0'); s.path('M560 470C660 430 760 456 840 452C920 430 980 440 1040 452V720H560Z','#b5666a')
    R=random.Random(9)
    for j,(y,k) in enumerate(((484,.34),(524,.44),(572,.56),(630,.70),(694,.86))):
        x=560+R.uniform(0,30)
        while x<1050: use('K'+R.choice('rrooogc')+R.choice('01'),x,y+R.uniform(-8,8),k*R.uniform(.92,1.1)); x+=k*96*R.uniform(.8,1.1)
    for x,y,k,r,q in ((640,150,.22,30,'r'),(706,250,.24,140,'a'),(878,80,.20,80,'g'),(624,330,.24,-70,'o'),(980,390,.22,10,'r'),(690,392,.18,60,'r')): use('L'+q,x,y,k,r)
for a in (45,90,135): s.line(WX+70*cos(rad(a)),WY-70*sin(rad(a)),WX+WR*cos(rad(a)),WY-WR*sin(rad(a)),CREAM,9)
s.path(f'M{WX-70} {WY}A70 70 0 0 1 {WX+70} {WY}',stroke=CREAM,sw=9); s.line(WX-WR,WY,WX+WR,WY,CREAM,11); s.line(WX-WR,WY+190,WX+WR,WY+190,CREAM,9)
for x in (WX-104,WX+104): s.line(x,WY,x,WB,CREAM,9)
s.path(f'M{WX-WR} {WB}V{WY}A{WR} {WR} 0 0 1 {WX+WR} {WY}V{WB}',stroke='#ffe3b8',sw=8,cap='butt')
s.rect(560,WB,480,18,CREAM); s.rect(560,WB+12,480,8,'#d9b88e'); s.rect(560,WB+20,480,300,WOD)
for x in (582,692,802,912): s.rect(x,WB+36,98,110,WO,r=4); s.rect(x+10,WB+46,78,90,WOD,r=3); s.rect(x+14,WB+50,74,86,mix(WO,WOD,.35),r=3)


# ================================================================== a doctor looks on
def doctor(x,y,k):
    SK,SD='#c98a5a','#9c6240'; HA,HD_='#3a2a3f','#241829'
    with s.at(x,y,k):
        co='M-92 20C-92 -36 -66 -60 -30 -68H34C70 -60 96 -36 96 20Z'; s.path(co,'#ffffff')
        with inside(co): s.path('M34 -70C74 -60 100 -30 100 24H40C66 -10 62 -44 34 -70Z','#cfdaee')
        s.path('M-28 -70L2 -14L34 -70Z','#2fa79b'); s.path('M8 -70L4 -18L34 -70Z','#1f7f7a'); s.path('M-30 -70L-42 -34L-22 -30L2 -14L-12 20M34 -70L46 -34L26 -30L2 -14','none','#aebfdc',4)
        s.path('M-16 -92H22V-62Q2 -44 -16 -62Z',SD)
        s.path('M-32 -66C-40 -30 -34 -6 -22 6M38 -66C48 -36 46 -12 40 0','none','#23384f',7); s.circle(-20,10,10,'#8fa3c8'); s.circle(-20,10,5.5,'#e8eefb')
        s.path('M18 -170C52 -172 62 -140 50 -104L28 -96Z',HD_)
        hd='M-48 -128C-50 -160 -28 -174 0 -174C32 -174 46 -152 44 -124C42 -96 24 -78 -4 -78C-30 -78 -46 -98 -48 -128Z'; s.path(hd,SK)
        with inside(hd): s.path('M50 -124C46 -90 20 -72 -14 -76C14 -84 30 -104 30 -140L50 -160Z',SD)
        s.path('M-50 -122C-60 -118 -60 -108 -48 -108',SK); s.path('M-52 -109q5 3 9 0','none',SD,3.5)
        s.path(curve([(-46,-140,1),(-54,-164),(-48,-184),(-26,-196),(-4,-192),(18,-202),(42,-188),(56,-162),(56,-134),(48,-112,1),(41,-120),(38,-142),(24,-152),(8,-150),(-6,-160),(-20,-152),(-34,-156)]),HA)
        s.path('M-38 -168C-30 -182 -14 -184 0 -178M8 -186C24 -190 38 -180 42 -166M-4 -168C8 -174 22 -170 28 -162','none','#6d5a78',5); s.path('M49 -112L41 -120L39 -138C46 -140 54 -138 56 -132C56 -124 53 -117 49 -112Z','#bfb4cf')
        s.circle(40,-122,10,SK); s.path('M36 -124q6 -5 8 4','none',SD,3.5)
        for u in (-30,0): s.ellipse(u,-128,6.2,8.6,NIGHT); s.circle(u-2,-132,2.8,'#ffffff')
        s.path('M-42 -145q9 -8 19 -3M-10 -147q10 -7 20 0','none',HA,5); s.ellipse(-36,-108,7,5,'#ff7a6a',opacity=.45); s.ellipse(10,-108,9,6,'#ff7a6a',opacity=.45)
        s.path('M-34 -101H2C1 -90 -6 -85 -16 -85C-27 -85 -33 -91 -34 -101Z','#6a1b35'); s.path('M-32 -101H0L-1 -96H-31Z','#ffffff'); s.path('M-44 -102C-36 -114 -22 -112 -16 -106C-8 -112 6 -112 12 -101C2 -98 -8 -99 -16 -101C-26 -98 -36 -98 -44 -102Z',HA)
doctor(1546,850,.98)

# ================================================================== the counter
CT=858
s.rect(-2,CT,1604,146,'#d9683a'); s.rect(-2,CT,1604,40,'#f08a4c'); s.rect(-2,CT,1604,7,'#ffc48a'); s.rect(-2,CT+40,1604,12,'#ffb070'); s.rect(-2,CT+52,1604,8,'#9c3f2c')
for x in range(-60,1660,190): s.rect(x+12,CT+72,166,90,'#c4562f',r=8); s.rect(x+22,CT+82,146,80,'#b34a2b',r=5); s.path(f'M{x+27} 1002V{CT+92}a5 5 0 0 1 5 -5H{x+120}',stroke='#e98350',sw=4)
for x0,x1,y in ((60,300,CT+14),(420,560,CT+26),(980,1210,CT+16),(1300,1560,CT+27),(700,880,CT+30)): s.line(x0,y,x1,y,'#dc7440',4)

# ================================================================== lamps over both pans
PLX,PRX,BY=320,1280,158
for x in (PLX,PRX):
    s.poly([(x-60,46),(x+60,46),(x+236,CT-20),(x-236,CT-20)],fade('#ffe2a0',.27,.0)); s.ellipse(x,430,330,300,glow('#ffd98a',.30))
    s.rect(x-4,-4,8,14,BRDD); s.path(f'M{x-70} 48C{x-66} 10 {x-34} -8 {x} -8S{x+66} 10 {x+70} 48Z','#1f9a78'); s.path(f'M{x+24} -6C{x+54} 4 {x+68} 22 {x+70} 48H{x+30}C{x+40} 26 {x+36} 6 {x+24} -6Z','#0f6a5a'); s.path(f'M{x-54} 36C{x-48} 18 {x-36} 8 {x-22} 4',stroke='#8ff0cf',sw=6); s.ellipse(x,48,70,11,'#fff6cf'); s.ellipse(x,48,44,6,'#ffffff')

# ================================================================== the giant scale
RIM_=572; RX,RY,BOWL=214,30,76
def bead(x0,y0,x1,y1,w=9,col=BRL,dk=BRDD):
    """a chain of beads"""
    d=f'M{f1(x0)} {f1(y0)}L{f1(x1)} {f1(y1)}'; s.path(d,stroke=dk,sw=w*.62); s.path(d,stroke=dk,sw=w+3.5,dash=f'0 {w*1.5:.1f}'); s.path(d,stroke=col,sw=w,dash=f'0 {w*1.5:.1f}')
def pan_back(x,y):
    s.ellipse(x,y,RX,RY,BRDD); s.ellipse(x,y,RX-9,RY-6,'#8a4f1c'); s.ellipse(x+14,y+5,RX-60,RY-13,'#6d3b15')
def pan_front(x,y,text=None):
    lip=f'M{x-RX} {y}A{RX} {RY} 0 0 0 {x+RX} {y}'; bowl=lip+f'C{x+RX-14} {y+BOWL*.72} {x+96} {y+BOWL+RY*.55} {x} {y+BOWL+RY*.55}S{x-RX+14} {y+BOWL*.72} {x-RX} {y}Z'
    s.path(bowl,BR)
    with inside(bowl):
        s.path(f'M{x+60} {y}C{x+150} {y+40} {x+96} {y+100} {x-40} {y+120}H{x+260}V{y}Z',BRD,opacity=.55); s.path(f'M{x-RX+26} {y+26}C{x-RX+44} {y+52} {x-RX+70} {y+66} {x-RX+96} {y+76}',stroke=BRL,sw=9)
    s.path(lip,stroke=BRDD,sw=17); s.path(lip,stroke=BRL,sw=11); s.path(f'M{x+40} {y+RY-.5}A{RX} {RY} 0 0 0 {x+RX} {y}',stroke=GOLDD,sw=11)
    for e in (-1,1): s.circle(x+e*RX,y,13,BRDD); s.circle(x+e*RX,y-1,9.5,BRL)
    s.circle(x,y+BOWL+RY*.55+4,13,BRDD); s.circle(x,y+BOWL+RY*.55+2,9.5,BR)
    if text: s.label(x,y+RY+31,text,size=43,color='#3a1c0a',weight=800)
def chains(x,y,back=False):
    T=BY+34
    if back: bead(x+6,T,x+10,y-RY+4,8,mix(BRL,BRD,.35))
    else: bead(x-4,T,x-RX+4,y-6); bead(x+4,T,x+RX-4,y-6)
# ------------------------------------------------------------------ how it hung before: a dashed ghost, lower and heavier
GHX,GHY=360,792
def dashed(d,w=6.5,o=1): s.path(d,'#0a2636',opacity=.62); s.path(d,'#ffd23f',opacity=.04); s.path(d,stroke='#ffe9a3',sw=w,dash='18 12',cap='butt',opacity=o)
dashed(f'M{GHX-168} {GHY-6}L{GHX-150} {GHY-196}Q{GHX-148} {GHY-214} {GHX-128} {GHY-214}H{GHX+128}Q{GHX+148} {GHY-214} {GHX+150} {GHY-196}L{GHX+168} {GHY-6}Z')
dashed(f'M{GHX-RX} {GHY}A{RX} {RY} 0 0 0 {GHX+RX} {GHY}C{GHX+RX-20} {GHY+46} {GHX+110} {GHY+62} {GHX} {GHY+62}S{GHX-RX+20} {GHY+46} {GHX-RX} {GHY}Z')

# column, behind everything
s.rect(768,130,64,740,BRDD); s.rect(772,130,56,740,BRD); s.rect(772,130,36,740,BR); s.rect(780,130,10,740,BRL)
for y in (500,560,720): s.rect(760,y,80,20,BRDD,r=8); s.rect(764,y+2,72,14,BR,r=7); s.rect(764,y+2,40,6,BRL,r=3)
for x in (PLX,PRX): pan_back(x,RIM_); chains(x,RIM_,True)

# ------------------------------------------------------------------ steam rises from the shrinking weight
def plume(C,o=1,sh='#b9cbe6',col='#ffffff'):
    """one soft cloud made of round puffs (x, y, r), lit from the top left"""
    un=''.join(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}"/>' for x,y,r in C); s.raw(f'<g opacity="{o}">')
    with inside(un): s.raw(f'<g fill="{sh}">{un}</g>'); s.raw(f'<g fill="{col}">'+''.join(f'<circle cx="{f1(x-r*.2)}" cy="{f1(y-r*.24)}" r="{f1(r)}"/>' for x,y,r in C)+'</g>')
    s.raw('</g>')
plume([(150,150,13)],.75); plume([(128,196,19),(146,184,15)],.85)
plume([(236,398,30),(206,376,32),(178,346,33),(170,308,32),(188,276,30),(206,254,24),(186,240,20)],.96)
plume([(388,392,24),(410,366,25),(420,334,23),(408,306,21),(396,288,15)],.96); plume([(424,258,13)],.8)

# ------------------------------------------------------------------ the gold weight: how sure the AI says it is
W1,W2,W3,W4='#ffd23f','#fff2a8','#e59a16','#b0660c'
def weight(x,y):
    body=f'M{x-126} {y}C{x-122} {y-60} {x-116} {y-116} {x-112} {y-160}Q{x-110} {y-178} {x-92} {y-178}H{x+92}Q{x+110} {y-178} {x+112} {y-160}C{x+116} {y-116} {x+122} {y-60} {x+126} {y}Z'
    kn=f'M{x-26} {y-172}V{y-196}C{x-66} {y-204} {x-62} {y-248} {x} {y-248}S{x+66} {y-204} {x+26} {y-196}V{y-172}Z'
    s.path(kn,W1,'#8a4b08',6)
    with inside(kn): s.path(f'M{x+8} {y-250}C{x+44} {y-236} {x+36} {y-204} {x+4} {y-196}V{y-170}H{x+80}V{y-250}Z',W3); s.rect(x-40,y-190,80,10,W4,opacity=.6)
    s.path(f'M{x-42} {y-222}C{x-38} {y-234} {x-24} {y-239} {x-12} {y-240}',stroke=W2,sw=7)
    s.path(body,W1,'#8a4b08',6)
    with inside(body):
        s.path(f'M{x+56} {y-190}C{x+84} {y-120} {x+84} {y-50} {x+44} {y+10}H{x+140}V{y-190}Z',W3); s.rect(x-140,y-24,280,30,W4,opacity=.32); s.path(f'M{x-98} {y-156}C{x-104} {y-110} {x-108} {y-70} {x-110} {y-36}',stroke=W2,sw=10); s.path(f'M{x-88} {y-168}H{x-20}',stroke=W2,sw=6)
    s.label(x-6,y-112,'80%',size=98,color='#3a1c0a',weight=900); s.label(x-6,y-44,'sure',size=60,color='#3a1c0a',weight=800)
weight(PLX,RIM_+22)
plume([(188,424,17),(206,414,15)],.97); plume([(446,418,15),(430,410,13)],.97)

# ------------------------------------------------------------------ ten pills: eight right answers, two wrong ones
def pill(x,y,r,ok):
    q=GRN if ok else RED; dk,dd,lt=darken(q,.30),darken(q,.52),lighten(q,.42)
    s.circle(x+2,y+3,r,dd); s.circle(x,y,r-1,q); s.path(f'M{f1(x+r*.5)} {f1(y-r*.84)}A{r-1} {r-1} 0 0 1 {f1(x-r*.62)} {f1(y+r*.76)}A{f1(r*1.2)} {f1(r*1.2)} 0 0 0 {f1(x+r*.5)} {f1(y-r*.84)}Z',dk,opacity=.75)
    s.circle(x,y,r*.76,'none',stroke=lt,sw=3.5,opacity=.75); s.path(f'M{f1(x-r*.80)} {f1(y-r*.2)}A{f1(r*.83)} {f1(r*.83)} 0 0 1 {f1(x-r*.25)} {f1(y-r*.78)}',stroke='#ffffff',sw=6,opacity=.85)
    d=f'M{f1(x-r*.40)} {f1(y+r*.02)}L{f1(x-r*.10)} {f1(y+r*.34)}L{f1(x+r*.44)} {f1(y-r*.32)}' if ok else f'M{f1(x-r*.32)} {f1(y-r*.32)}L{f1(x+r*.32)} {f1(y+r*.32)}M{f1(x+r*.32)} {f1(y-r*.32)}L{f1(x-r*.32)} {f1(y+r*.32)}'
    s.raw('<g transform="translate(2 4)">'); s.path(d,stroke=dd,sw=r*.25); s.raw('</g>'); s.path(d,stroke='#ffffff',sw=r*.25)
PR=46; ROWS=((1,),(1,0),(1,1,1),(1,0,1,1)); PB=RIM_-30
for j in (3,2,1,0):
    n=len(ROWS[j])
    for i,ok in enumerate(ROWS[j]): pill(PRX+(i-(n-1)/2)*PR*2,PB-(3-j)*PR*1.735,PR,ok)
for x in (PLX,PRX): pan_front(x,RIM_); chains(x,RIM_)

# ------------------------------------------------------------------ the beam, level at last
def beamer():
    top='M304 150C470 146 640 128 800 116C960 128 1130 146 1296 150'; bot='V168C1130 176 960 190 800 204C640 190 470 176 304 168Z'
    s.path(top+bot,BRDD,BRDD,9); s.path(top+bot,BR)
    with inside(top+bot): s.path('M290 170C470 172 640 176 800 180C960 176 1130 172 1310 170V220H290Z',BRD); s.path('M300 154C470 150 640 134 800 124C960 134 1130 150 1300 154',stroke=BRL,sw=8)
    for e in (-1,1):
        for q,w in ((BRDD,15),(BRL,8)): s.path(f'M{800+e*62} 198C{800+e*100} 226 {800+e*140} 232 {800+e*156} 208C{800+e*162} 190 {800+e*138} 184 {800+e*132} 200',stroke=q,sw=w)
        x=800+e*480; s.circle(x,160,25,BRDD); s.circle(x,160,20,BR); s.circle(x-5,154,8,BRL); s.path(f'M{x-10} 182a10 11 0 1 0 20 0',stroke=BRDD,sw=9); s.path(f'M{x-10} 182a10 11 0 1 0 20 0',stroke=BRL,sw=4.5)
    s.path('M786 110C776 92 784 78 800 62C816 78 824 92 814 110Z',BRDD,BRDD,7); s.path('M788 110C780 92 787 80 800 66C813 80 820 92 812 110Z',BR); s.path('M794 98C791 90 794 84 800 77',stroke=BRL,sw=5)
    s.circle(800,160,52,BRDD); s.circle(800,160,46,BR); s.path('M766 160A34 34 0 0 1 792 127',stroke=BRL,sw=7); s.circle(800,160,33,'#17734a'); s.circle(800,160,29,GRN)
    for y in (150,170): s.line(785,y,815,y,'#ffffff',9)
beamer()

s.label(GHX,GHY-64,'Too sure',size=54,color='#ffe9a3',weight=800)
# the arrow of the swing: up it came
def uparrow(pts,w=15,col='#ff6b52'):
    (x0,y0),(cx_,cy_),(x1,y1)=pts; an=math.atan2(y1-cy_,x1-cx_); h=w*2.3; ex,ey=x1-h*.75*cos(an),y1-h*.75*sin(an)
    tip=[(x1,y1),(x1-h*cos(an-.55),y1-h*sin(an-.55)),(x1-h*cos(an+.55),y1-h*sin(an+.55))]
    for q,g in ((CREAM,9),(col,0)): s.path(f'M{x0} {y0}Q{cx_} {cy_} {f1(ex)} {f1(ey)}',stroke=q,sw=w+g); s.poly(tip,q,q,g+3)
uparrow(((98,770),(50,706),(78,634)))

# ================================================================== the plaque under the right pan
bead(PRX,RIM_+BOWL+24,PRX-104,712,7); bead(PRX,RIM_+BOWL+24,PRX+104,712,7)
s.rect(PRX-168+6,706+10,336,72,NIGHT,r=14,opacity=.45); s.rect(PRX-168,706,336,72,BRDD,r=14); s.rect(PRX-164,709,328,64,BRL,r=12); s.rect(PRX-157,716,314,50,CREAM,r=8); s.label(PRX,741,'8 of 10 right',size=49,color=INK,weight=800)

# ================================================================== foot of the scale
s.ellipse(806,874,212,16,'#8f3a28',opacity=.6)
s.path('M612 872C616 846 652 838 700 832C742 826 760 806 766 770H834C840 806 858 826 900 832C948 838 984 846 988 872Z',BRDD,BRDD,8); s.path('M612 872C616 846 652 838 700 832C742 826 760 806 766 770H834C840 806 858 826 900 832C948 838 984 846 988 872Z',BR)
s.path('M834 770C840 806 858 826 900 832C948 838 984 846 988 872H860C850 846 816 820 806 770Z',BRD); s.path('M632 862C644 850 676 846 706 842',stroke=BRL,sw=7)

# ================================================================== the temperature dial with its warm-air horn
DX,DY,DR=800,340,134
TA=lambda f: 218-256*f                                                      # 0 = cool, 1 = hot
pt=lambda r,a: (DX+r*cos(rad(a)),DY-r*sin(rad(a)))
with s.at(668,292,1,-16):                                                    # horn that blows warm air on the weight
    H='M46 -22H4C-24 -22 -44 -34 -66 -58V58C-44 34 -24 22 4 22H46Z'; s.path(H,'#7a2c20','#7a2c20',9); s.path(H,'#ee7a45'); s.path('M46 4H0C-28 4 -48 14 -66 34V58C-44 34 -24 22 4 22H46Z','#b8492e'); s.path('M34 -13H4C-18 -13 -34 -21 -48 -33',stroke='#ffb98a',sw=7)
    s.ellipse(-66,0,17,60,'#7a2c20'); s.ellipse(-66,0,13,54,'#ffb070'); s.ellipse(-64,0,9,43,'#ffe9a3'); s.rect(14,-28,14,56,'#7a2c20',r=5); s.rect(17,-26,7,52,'#ffb98a',r=3)
for (x0,y0,x1,y1),q in (((570,284,470,318),'#ffd23f'),((574,318,462,354),'#ff8a3d'),((582,350,468,392),'#ff5a4e')):
    n=3; d=f'M{x0} {y0}'; L=math.hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/L,(y1-y0)/L
    for i in range(n): e=1 if i%2 else -1; mx,my=x0+ux*L*(i+.5)/n-uy*20*e,y0+uy*L*(i+.5)/n+ux*20*e; d+=f'Q{f1(mx)} {f1(my)} {f1(x0+ux*L*(i+1)/n)} {f1(y0+uy*L*(i+1)/n)}'
    s.path(d,stroke='#5f2f2d',sw=15); s.path(d,stroke=q,sw=9)
s.circle(DX+5,DY+9,DR+14,'#2a1410',opacity=.45)
s.raw(f'<g fill="{BRDD}">'+''.join('<circle cx="%s" cy="%s" r="19"/>'%tuple(map(f1,pt(DR,i*18+9))) for i in range(20))+'</g>'); s.circle(DX,DY,DR+4,BRDD)
s.raw(f'<g fill="{BR}">'+''.join('<circle cx="%s" cy="%s" r="14.5"/>'%tuple(map(f1,pt(DR,i*18+9))) for i in range(20))+'</g>'); s.circle(DX,DY,DR,BR)
s.path('M%s %sA%s %s 0 0 1 %s %s'%tuple(map(f1,(*pt(DR-9,196),DR-9,DR-9,*pt(DR-9,96)))),stroke=BRL,sw=8); s.path('M%s %sA%s %s 0 0 1 %s %s'%tuple(map(f1,(*pt(DR-9,8),DR-9,DR-9,*pt(DR-9,-86)))),stroke=BRD,sw=9)
s.circle(DX,DY,112,BRDD); s.circle(DX,DY,107,'#fff6e4')
HOT=['#3a7fee','#3d9df0','#3cc0d8','#5ccf9f','#b9d95a','#ffd23f','#ffb030','#ff8a3a','#fb5f3f','#e2363c']
def seg(f0,f1_,r0,r1,q): a,b,e,f=pt(r1,TA(f0)),pt(r1,TA(f1_)),pt(r0,TA(f1_)),pt(r0,TA(f0)); s.path(f'M{f1(a[0])} {f1(a[1])}A{r1} {r1} 0 0 1 {f1(b[0])} {f1(b[1])}L{f1(e[0])} {f1(e[1])}A{r0} {r0} 0 0 0 {f1(f[0])} {f1(f[1])}Z',q)
for i,q in enumerate(HOT): seg(i/10+.004,(i+1)/10-.004,72,99,q)
OLD,NOW=.22,.80
def hand(a,L,w,col): (x0,y0),(x1,y1),(x2,y2)=pt(w,a+90),pt(L,a),pt(w,a-90); return f'M{f1(x0)} {f1(y0)}L{f1(x1)} {f1(y1)}L{f1(x2)} {f1(y2)}Z'
s.path(hand(TA(OLD),94,13,0),'#fff6e4',opacity=.7); s.path(hand(TA(OLD),94,13,0),stroke='#5f2f2d',sw=4,dash='9 7',cap='butt')
a0,a1=TA(OLD)-13,TA(NOW)+17; p,q_=pt(55,a0),pt(55,a1); s.path(f'M{f1(p[0])} {f1(p[1])}A55 55 0 0 1 {f1(q_[0])} {f1(q_[1])}',stroke='#ff5a4e',sw=11,cap='butt'); tx,ty=pt(55,a1-15); u,v=pt(41,a1+4),pt(70,a1+4); s.poly([(tx,ty),u,v],'#ff5a4e','#ff5a4e',3)
s.path(hand(TA(NOW),100,15,0),'#3a1c0a','#3a1c0a',5)
s.circle(DX+2,DY+4,37,'#3a1c0a'); s.circle(DX,DY,35,'#8f7bff'); s.path(f'M{DX+24} {DY-25}A35 35 0 0 1 {DX-20} {DY+28}A44 44 0 0 0 {DX+24} {DY-25}Z','#6a55d8'); s.path(f'M{DX-24} {DY-8}A25 25 0 0 1 {DX-6} {DY-25}',stroke='#cfc4ff',sw=6)
# cool and hot signs
sx,sy=pt(84,238); 
for a in (0,60,120): s.line(sx-15*cos(rad(a)),sy-15*sin(rad(a)),sx+15*cos(rad(a)),sy+15*sin(rad(a)),'#2f7fe0',4.5)
for a in range(0,360,60): bx,by=sx+9*cos(rad(a)),sy+9*sin(rad(a)); s.path(f'M{f1(bx+6*cos(rad(a+50)))} {f1(by+6*sin(rad(a+50)))}L{f1(bx)} {f1(by)}L{f1(bx+6*cos(rad(a-50)))} {f1(by+6*sin(rad(a-50)))}',stroke='#2f7fe0',sw=3.2)
fx,fy=pt(84,-58); s.path(f'M{f1(fx)} {f1(fy-23)}C{f1(fx+17)} {f1(fy-8)} {f1(fx+19)} {f1(fy+17)} {f1(fx)} {f1(fy+18)}C{f1(fx-19)} {f1(fy+17)} {f1(fx-17)} {f1(fy)} {f1(fx-8)} {f1(fy-7)}C{f1(fx-6)} {f1(fy-2)} {f1(fx-2)} {f1(fy-12)} {f1(fx)} {f1(fy-23)}Z','#f0463f'); s.path(f'M{f1(fx+1)} {f1(fy-4)}C{f1(fx+10)} {f1(fy+4)} {f1(fx+9)} {f1(fy+16)} {f1(fx)} {f1(fy+16)}C{f1(fx-9)} {f1(fy+16)} {f1(fx-8)} {f1(fy+4)} {f1(fx+1)} {f1(fy-4)}Z','#ffc93c')

# ================================================================== the sign that names the dial
bead(1006,186,1006,238,7); bead(1178,178,1178,238,7)
SG='M978 236H1200a10 10 0 0 1 10 10V286a10 10 0 0 1 -10 10H978L944 266Z'
s.raw('<g transform="translate(6 10)">'); s.path(SG,NIGHT,opacity=.42); s.raw('</g>'); s.path(SG,BRL,BRDD,9); s.path('M982 243H1198a5 5 0 0 1 5 5V284a5 5 0 0 1 -5 5H982L955 266Z',CREAM); s.label(1088,265,'Temperature',size=39,color=INK,weight=800)

# ================================================================== Chip the pharmacist turns the dial
VI='#8f7bff'; VID=darken(VI,.12); CX,CY,CS=800,640,276; K=CS/200; TILT=4
W=lambda u,v:(CX+K*(u*cos(rad(TILT))-v*sin(rad(TILT))),CY+K*(u*sin(rad(TILT))+v*cos(rad(TILT))))
s.ellipse(CX+6,876,150,13,'#5f2f2d',opacity=.55)
s.chip(CX,CY,CS,arms=False,color=VI,shoes='#ff6b52',mood='happy',look=(-7,-3),shadow=False,rotate=TILT)
COAT,COATD,COATL='#ffffff','#cfdaee','#e8eefb'
with s.at(CX,CY,K,TILT):
    # gold spectacles
    s.path('M-6 -14Q0 -20 6 -14M-49 -16L-58 -20M49 -16L58 -20',stroke=GOLDD,sw=4.5); s.circle(-28,-14,22,'none',stroke=GOLDD,sw=4.5); s.circle(28,-14,22,'none',stroke=GOLDD,sw=4.5)
HL,HR=pt(DR+4,196),pt(DR+4,-40)
def sleeve(p,b,q):
    for col,w in (('#8fa3c8',33),(COATD,28)): s.path(f'M{f1(p[0])} {f1(p[1])}Q{f1(b[0])} {f1(b[1])} {f1(q[0])} {f1(q[1])}',stroke=col,sw=w*K*.9)
    s.path(f'M{f1(p[0]-3)} {f1(p[1]-2)}Q{f1(b[0]-3)} {f1(b[1]-2)} {f1(q[0]-3)} {f1(q[1])}',stroke=COAT,sw=17*K*.9)
sleeve(W(-92,66),(600,540),(HL[0]-10,HL[1]+34)); sleeve(W(94,66),(1002,560),(HR[0]+16,HR[1]+30))
with s.at(CX,CY,K,TILT):
    # white coat
    ct='M-106 40C-100 62 -78 78 -52 82L-18 92L0 100L18 92L52 82C78 78 100 62 106 40C112 74 114 104 118 132Q60 144 0 142Q-60 144 -118 132C-114 104 -112 74 -106 40Z'; s.path(ct,COAT)
    with inside(ct): s.path('M106 30C96 96 70 122 26 146H130V30Z',COATD); s.path('M0 98V146',stroke='#aebfdc',sw=3.5)
    s.path('M-52 82L-18 92L-4 104L-26 122L-46 100L-60 98Z',COATL); s.path('M52 82L18 92L4 104L26 122L46 100L60 98Z','#bccbe6'); s.path('M-52 82L-18 92L-4 104L-26 122L-46 100L-60 98ZM52 82L18 92L4 104L26 122L46 100L60 98Z',stroke='#aebfdc',sw=2.5)
    s.rect(-96,104,38,27,COATL,r=4); s.path('M-96 108H-58',stroke='#aebfdc',sw=3); s.rect(-86,92,7,22,'#ff6b52',r=3); s.rect(-75,95,7,19,'#2f86ea',r=3)
    s.circle(9,126,4,'#8fa3c8')
    s.path('M0 90L-24 77V103ZM0 90L24 77V103Z','#f0463f'); s.path('M0 90L24 77V103Z','#b52a3a'); s.circle(0,90,6.5,'#ff8a78')
def fist(x,y,k,rot=0,flip=False):
    """a white glove closed round an edge"""
    with s.at(x,y,k,rot,flip):
        s.circle(1,2,18.5,'#ffffff'); s.path('M-13 14a18.5 18.5 0 0 0 29 1',stroke='#c9c2e6',sw=5)
        for v in (-12.5,-4.3,4,12.3): s.rect(-3,v-4.6,23,9.2,'#ffffff',r=4.6)
        for v in (-8.4,0,8.2): s.line(3,v,16,v,'#cfc6ea',2.6)
def cuff(x,y,r): 
    with s.at(x,y,K,r): s.rect(-17,-6,34,12,VI,r=5); s.rect(4,-6,13,12,VID,r=5)
cuff(HL[0]-9,HL[1]+27,-14); cuff(HR[0]+15,HR[1]+23,30)
fist(*HL,K*1.06,-18); fist(*HR,K*1.06,-150)

# ================================================================== a cat that watches the pills, a pumpkin, a mortar
def cat(x,y,k):
    WH,WS,OR,ORD='#fff4e2','#e0c6b4','#f58f3c','#c9652c'
    with s.at(x,y,k):
        s.ellipse(-4,2,92,12,'#8f3a28',opacity=.6)
        s.path('M-44 -14C-84 -4 -112 -22 -108 -56C-106 -78 -88 -84 -86 -98',stroke=ORD,sw=25); s.path('M-44 -16C-82 -8 -108 -24 -105 -56C-103 -78 -87 -84 -85 -98',stroke=OR,sw=17); s.path('M-86 -98l0 -2',stroke=WH,sw=17)
        s.path('M10 -128C-22 -126 -50 -98 -58 -58C-62 -34 -60 -10 -52 0H50C56 -4 54 -14 44 -16L38 -62C40 -84 42 -104 34 -122Z',WH)
        with inside('M10 -128C-22 -126 -50 -98 -58 -58C-62 -34 -60 -10 -52 0H50C56 -4 54 -14 44 -16L38 -62C40 -84 42 -104 34 -122Z'): s.path('M12 -134C-30 -130 -60 -96 -66 -40C-46 -36 -30 -48 -22 -70C-12 -92 -2 -104 12 -110Z',OR); s.path('M-66 -44C-66 -20 -62 4 -52 6H-8C-34 -2 -40 -24 -34 -46Z',WS); s.path('M44 -130V0H24C32 -30 30 -80 24 -118Z',WS,opacity=.8)
        s.path('M-6 -2C-12 -22 4 -34 16 -26',stroke=WS,sw=5); s.path('M18 0C14 -12 20 -18 34 -17H46C56 -14 58 -4 54 0Z',WH); s.path('M34 -4v3M43 -4v3',stroke=WS,sw=3)
        s.path('M30 -84C44 -84 62 -96 74 -116',stroke=WS,sw=24); s.path('M28 -87C42 -87 59 -98 71 -117',stroke=WH,sw=18); s.path('M66 -122l6 -5M74 -118l6 -4',stroke=WS,sw=3)              # a paw goes up
        with s.at(14,-150,1,-14):
            s.path('M-36 -8L-38 -54L-6 -34Z',OR); s.path('M-31 -20L-32 -43L-15 -32Z','#ff9fae'); s.path('M12 -36L42 -54L42 -8Z',WH); s.path('M20 -33L36 -43L36 -18Z','#ff9fae')
            hd='M-42 -4C-44 -30 -20 -40 2 -40C26 -40 46 -28 44 -2C43 22 24 32 2 32C-22 32 -40 20 -42 -4Z'; s.path(hd,WH)
            with inside(hd): s.path('M-50 -50H4C6 -28 -6 -10 -22 -4C-34 0 -44 2 -50 2Z',OR); s.path('M50 -20C48 18 24 36 -14 34L-10 40H60Z',WS,opacity=.8)
            for u in (-12,22): s.ellipse(u,-8,7.5,10,NIGHT); s.circle(u+2,-13,3.4,'#ffffff')
            s.path('M2 6h11l-5.500 7Z','#e0506a'); s.path('M7.500 13q-1 7 -9 6M7.500 13q1 7 9 6',stroke='#7a3b3f',sw=3); s.path('M-24 6L-50 0M-24 12L-49 14M34 6L58 -2M34 12L58 12',stroke='#ffffff',sw=2.6); s.ellipse(-20,8,6,4,'#ff8f8f',opacity=.6); s.ellipse(32,7,5,4,'#ff8f8f',opacity=.6)
        s.path('M-12 -122Q14 -108 38 -122',stroke='#2f86ea',sw=9); s.circle(20,-111,7.5,GOLD); s.circle(20,-109,2.5,'#7a4312')
cat(1062,874,.96)
def pumpkin(x,y,k,q='#ff8a2e'):
    dk,lt=darken(q,.26),lighten(q,.3)
    with s.at(x,y,k):
        s.ellipse(8,2,74,10,'#8f3a28',opacity=.6)
        for a,w,cc in ((-40,30,dk),(42,30,darken(q,.36)),(-22,32,q),(26,32,dk),(0,32,q)): s.ellipse(a,-42,w,44,cc)
        for a in (-12,12): s.path(f'M{a} -82C{a*2.3:.0f} -60 {a*2.3:.0f} -24 {a} -2',stroke=dk,sw=4)
        s.path('M-46 -62C-52 -48 -52 -34 -46 -22',stroke=lt,sw=6); s.path('M-6 -82C-8 -98 2 -106 14 -108L18 -98C10 -96 8 -90 9 -82Z','#4f8f4a'); s.path('M9 -84C30 -96 46 -92 50 -80C36 -74 20 -74 9 -84Z','#6fb45c')
pumpkin(82,884,.92); pumpkin(162,890,.52,'#ffb02e')
def mortar(x,y,k):
    M,MD,MDD,ML='#7fd3c8','#3f9d98','#2b6f72','#d6fff4'
    with s.at(x,y,k):
        s.ellipse(8,2,84,11,'#8f3a28',opacity=.6)
        s.path('M14 -96L70 -176',stroke='#8f4a35',sw=24); s.path('M12 -98L67 -177',stroke='#d98a4e',sw=15); s.circle(72,-180,16,'#8f4a35'); s.circle(70,-182,12.5,'#d98a4e')
        for a,b,r in ((-46,-112,-34),(-26,-122,-12),(-60,-100,-60)): 
            with s.at(a,b,1,r): s.path('M0 22C-16 8 -14 -16 0 -30C14 -16 16 8 0 22Z','#4fb46a'); s.path('M0 22C16 8 14 -16 0 -30Z','#2f8a52'); s.line(0,18,0,-20,'#b9f0b4',2.5)
        s.ellipse(0,-94,76,16,MDD); s.path('M-76 -94C-76 -44 -52 -22 -28 -18L-44 0H44L28 -18C52 -22 76 -44 76 -94A76 16 0 0 1 -76 -94Z',M)
        with inside('M-76 -94C-76 -44 -52 -22 -28 -18L-44 0H44L28 -18C52 -22 76 -44 76 -94A76 16 0 0 1 -76 -94Z'): s.path('M30 -90C36 -50 20 -28 0 -18L12 4H80V-100Z',MD)
        s.path('M-76 -94A76 16 0 0 0 76 -94',stroke=ML,sw=6); s.path('M-60 -68C-56 -48 -46 -36 -34 -30',stroke=ML,sw=6)
mortar(1284,886,.56)

# ================================================================== a garland of maple leaves along the counter
s.path('M-20 918'+''.join(f'Q{x+80} 972 {x+160} 918' for x in range(-20,1600,160)),stroke='#7a2c20',sw=9); s.path('M-20 916'+''.join(f'Q{x+80} 970 {x+160} 916' for x in range(-20,1600,160)),stroke='#ffe3b8',sw=5)
R=random.Random(12)
for n,x0 in enumerate(range(-20,1600,160)):
    for i in range(1,5):
        u=i/5; x=x0+160*u; y=918*(1-u)**2+2*u*(1-u)*972+918*u*u; use('L'+'garcgagcar'[(n*4+i)%10],x,y+8,.30*R.uniform(.92,1.1),180+(u-.5)*-50+R.uniform(-14,14))
    s.circle(x0,919,10,BRDD); s.circle(x0,917,8,GOLD); s.circle(x0-2.5,914.5,2.8,GOLDL)

s.save('/home/user/sky-book/art/cornell-weinberger-2.svg')
