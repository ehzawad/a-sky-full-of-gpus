import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A magic show. The performer is one account: a giant phone in cape, top hat and smiling mask. Nobody can see who is inside.
# Six colored spotlights are six kinds of clues; Chip works them from the lighting desk and the great dial gives a score.
s=Scene('indiana-menczer-2','peach-sky',title='A masked performer in six spotlights and a dial that reads 79%',
  desc='A magic show seen from the front row. On stage stands a giant phone in a cape, a top hat and a smiling mask. Six colored spotlights, marked with an ID card, two friends, a stopwatch, a speech bubble, a smiley and a web of links, shine down on it. On the right hangs a huge half-round dial that runs from like a person to like a bot; its needle points to 79 percent. Under it Chip works six sliders at a lighting desk and looks up at the dial.')
c=s.c; cos,sin,pi,rad=math.cos,math.sin,math.pi,math.radians
INK='#3a1240'; CREAM='#fff8ec'; GOLD,GD,GL='#ffc93a','#d98a1c','#ffeaa0'
def fm(p): return f'{f1(p[0])} {f1(p[1])}'
def pl(p): return 'M'+'L'.join(map(fm,p))+'Z'
def fade(col,o0,o1,x1=0,y1=0,x2=0,y2=1):
    """linear gradient between two opacities of one colour"""
    i=s._id('f'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def soft(col,o0,o1=0,mid=.55):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*.5:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></radialGradient>'); return f'url(#{i})'
def inside(shape,*draw):
    cp=s.clip(f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">'); [s.path(d,q) for d,q in draw]; s.raw('</g>')
LAMP=[('#ffd23f','#d9920f'),('#ff8f3f','#d15a1c'),('#ff5f9e','#c22f74'),('#a06bff','#6a3cd0'),('#35aaf6','#1a6fc4'),('#2fd3a2','#118f72')]
# === PERFORMER
PXC,PYC=505,566
def performer():
    RED,RD,RDD,RL='#ff4d62','#d52a50','#a81a48','#ff8088'; BLU,BD,BDD,BL='#4a35a8','#33237e','#241759','#7a63d8'
    # cape: we look at its bright lining; the dark outside shows where the edge turns over
    LIN='M-96 -150C-150 -140 -230 -150 -300 -196C-330 -90 -322 60 -352 232C-300 262 -262 236 -216 262C-170 286 -128 258 -84 280C-40 298 40 298 84 280C128 258 176 284 222 258C262 236 304 258 350 224C322 60 326 -70 296 -160C230 -128 150 -132 96 -150Z'
    s.path('M-300 -196C-330 -90 -322 60 -352 232C-300 262 -262 236 -216 262C-170 286 -128 258 -84 280C-40 298 40 298 84 280C128 258 176 284 222 258C262 236 304 258 350 224C322 60 326 -70 296 -160Z',RD)
    s.path(LIN,RED)
    inside(LIN,('M-300 -196C-262 -40 -250 90 -262 300H-216C-206 110 -220 -30 -262 -182Z',RD),('M-232 -150C-186 0 -166 130 -170 310H-120C-118 130 -136 0 -186 -140Z',RD),('M296 -160C262 -40 252 90 268 300H222C210 110 222 -30 256 -150Z',RD),('M226 -132C184 0 166 130 172 310H122C118 130 134 0 178 -136Z',RD),
        ('M-150 300C-140 120 -130 20 -118 -120H118C130 20 142 120 150 300Z',RDD),('M-318 -120C-300 0 -300 120 -318 260L-300 262C-280 120 -284 0 -304 -130Z',RL),('M-206 -140C-166 10 -150 130 -150 300L-140 300C-138 130 -152 10 -196 -140Z',RL),('M240 -146C206 -10 194 120 200 300L212 300C208 120 218 -10 252 -148Z',RL))
    # turned-over edges in the dark outside colour
    s.path('M-300 -196C-330 -90 -322 60 -352 232C-338 242 -326 244 -312 244C-292 70 -300 -80 -284 -186Z',BLU); s.path('M-300 -196C-330 -90 -322 60 -352 232L-342 238C-312 70 -318 -84 -292 -190Z',BL); s.path('M-301 -190C-329 -90 -321 20 -341 160C-311 20 -317 -90 -301 -190Z','#ffd86b')
    s.path('M296 -160C326 -70 322 60 350 224C338 234 326 240 312 240C292 70 300 -60 280 -152Z',BD); s.path('M297 -154C325 -70 320 30 339 160C309 30 312 -60 297 -154Z','#3fd8b0')
    s.path('M-352 232C-300 262 -262 236 -216 262C-170 286 -128 258 -84 280C-40 298 40 298 84 280C128 258 176 284 222 258C262 236 304 258 350 224',stroke=BD,sw=9)
    # standing collar
    s.path('M-92 -140C-130 -170 -170 -220 -206 -292C-150 -276 -120 -262 -96 -232Z',BD); s.path('M-96 -150C-126 -176 -156 -216 -182 -266C-142 -254 -118 -244 -98 -222Z',RED); s.path('M-96 -150C-122 -176 -140 -200 -152 -230C-130 -226 -112 -218 -98 -206Z',RD)
    s.path('M92 -140C130 -170 170 -220 206 -292C150 -276 120 -262 96 -232Z',BDD); s.path('M96 -150C126 -176 156 -216 182 -266C142 -254 118 -244 98 -222Z',RD); s.path('M96 -150C122 -176 140 -200 152 -230C130 -226 112 -218 98 -206Z',RDD)
    s.path('M-200 -287C-168 -222 -136 -176 -106 -150',stroke='#ffd86b',sw=6); s.path('M200 -287C168 -222 136 -176 106 -150',stroke='#3fd8b0',sw=6)
    # legs and shoes
    for x,q in ((-52,BD),(46,BDD)):
        s.path(f'M{x-26} 190H{x+26}L{x+22} 268H{x-22}Z',q); s.path(f'M{x-22} 256H{x+22}V282H{x-22}Z','#fff8ec' if x<0 else '#e6d5e2')
    s.path('M-90 296C-92 276 -72 266 -50 268L-28 270V296Z','#2a1048'); s.path('M84 296C86 276 66 266 44 268L22 270V296Z','#1d0a36'); s.path('M-80 284q8 -9 22 -9',stroke='#7a63d8',sw=5)
    for x in (-52,46): s.circle(x+9,263,3,INK)
    # the phone
    s.rect(-119,-199,250,416,'#170a30',r=46,opacity=.4); s.rect(-125,-205,250,410,'#2a1650',r=44); s.path('M-116 150V-166a30 30 0 0 1 30 -30H10',stroke='#8d78e0',sw=6); s.path('M125 -120V161a44 44 0 0 1 -44 44H-60C60 196 112 150 116 -150Z','#1b0d3a')
    SC='M-108 -160a28 28 0 0 1 28 -28H80a28 28 0 0 1 28 28V160a28 28 0 0 1 -28 28H-80a28 28 0 0 1 -28 -28Z'
    s.path(SC,s.grad('#35b4ff','#5a7bff','#7a5cf0')); inside(SC,('M-120 58H120V200H-120Z','#efe6ff'),('M40 -200L120 -200V60L-10 60Z','#6fcbff'))
    s.rect(125,-90,7,58,'#2a1650',r=3); s.rect(-132,-110,7,40,'#4a3490',r=3); s.rect(-132,-60,7,40,'#4a3490',r=3)
    # what the account does: its posts
    for y,q,ln in ((67,'#ff5f9e',(118,92)),(123,'#2fd3a2',(104,124))):
        s.rect(-94,y+4,188,50,'#c9b8ea',r=13); s.rect(-94,y,188,50,'#ffffff',r=13); s.circle(-68,y+25,17,GOLD); s.path(f'M-76 {y+22}q4 -6 8 0M-68 {y+22}q4 -6 8 0M-76 {y+30}q8 8 16 0',stroke=INK,sw=3)
        s.rect(-42,y+12,ln[0]*.72,9,'#b9a6dd',r=4.5); s.rect(-42,y+29,ln[1]*.62,9,'#d8cbee',r=4.5); s.path(f'M72 {y+36}c-16 -11 -18 -22 -9 -24c5 -1 8 3 9 6c1 -3 4 -7 9 -6c9 2 7 13 -9 24Z',q)
    s.rect(-34,179,68,6,'#a48fe0',r=3)
    # arms hold the cape open
    for d,q,hi in (('M-112 -92C-170 -58 -236 -84 -276 -150',BLU,BL),('M112 -92C170 -44 232 -62 272 -122',BD,'#4a35a8')):
        s.path(d,stroke=BDD,sw=54); s.path(d,stroke=q,sw=46)
    s.path('M-126 -106C-176 -80 -228 -100 -264 -152',stroke='#ffd86b',sw=7); s.path('M128 -108C176 -72 226 -84 258 -128',stroke='#3fd8b0',sw=6)
    # wand hand (left on the canvas)
    s.path('M-318 -96L-268 -300',stroke='#170a30',sw=17); s.path('M-319 -98L-270 -298',stroke='#3a2a6e',sw=9); s.path('M-274 -276L-268 -300',stroke='#ffffff',sw=17); s.path('M-318 -96L-312 -120',stroke='#e6d5e2',sw=17)
    with s.at(-292,-186,1,-28):
        s.rect(-26,18,52,24,'#ffffff',r=8); s.rect(-26,32,52,10,'#d8cbee',r=4); s.path('M-30 -8a30 28 0 0 1 60 0v14a26 22 0 0 1 -60 0Z','#ffffff')
        for k in range(4): s.rect(-32,-30+k*13,44,14.5,'#ffffff',r=7); s.path(f'M-26 {-16.4+k*13}h30',stroke='#c9b8ea',sw=3)
        s.path('M14 -22q22 2 20 24',stroke='#ffffff',sw=15)
    # card hand (right on the canvas): a fan of posts
    for k,(a,ic,q) in enumerate(((-52,'heart','#ff5f9e'),(-26,'pic','#35aaf6'),(0,'talk','#ff8f3f'),(26,'like','#2fd3a2'))):
        with s.at(296,-138,1,a+14):
            s.raw('<g transform="translate(1 26)">'); s.rect(-31,-150,66,104,'#170a30',r=10,opacity=.35); s.rect(-34,-154,66,104,'#ffffff',r=10); s.rect(-28,-148,54,92,q,r=7)
            if ic=='heart': s.path('M-1 -84c-30 -20 -32 -42 -16 -45c9 -1 14 6 16 11c2 -5 7 -12 16 -11c16 3 14 25 -16 45Z','#ffffff')
            if ic=='pic': s.rect(-22,-130,42,42,'#ffffff',r=5); s.circle(-10,-118,6,GOLD); s.path('M-18 -92l14 -18l9 11l6 -7l10 14Z',q)
            if ic=='talk': s.path('M-20 -128h38a7 7 0 0 1 7 7v16a7 7 0 0 1 -7 7h-20l-11 13v-13h-7a7 7 0 0 1 -7 -7v-16a7 7 0 0 1 7 -7Z','#ffffff'); s.path('M-14 -118h26M-14 -108h16',stroke=q,sw=5)
            if ic=='like': s.path('M-20 -108h10v26h-10Z','#ffffff'); s.path('M-7 -106l9 -20c8 -1 10 6 6 16h12c5 0 7 4 6 9l-4 14c-1 4 -4 6 -8 6h-21Z','#ffffff')
            s.raw('</g>')
    with s.at(292,-148,1,22):
        s.rect(-26,16,52,24,'#efe4f2',r=8); s.rect(-26,30,52,10,'#cdbbe0',r=4); s.path('M-28 -6a28 26 0 0 1 56 0v14a26 20 0 0 1 -56 0Z','#ffffff'); s.path('M-24 -16q-10 -20 0 -38',stroke='#b9a6dd',sw=20); s.path('M-24 -18q-10 -18 0 -36',stroke='#ffffff',sw=15)
        for k in range(3): s.rect(-10+k*0,-20+k*14,38,15,'#f3ebf7',r=7.5); s.path(f'M-2 {-5.4+k*14}h26',stroke='#c9b8ea',sw=3)
    # top hat
    with s.at(4,-206,1,-5):
        HT='M-100 -6L-118 -152C-60 -172 60 -172 118 -152L100 -6Z'; s.path(HT,'#3f2585'); inside(HT,('M34 -190H130V0H48Z','#26135a')); s.path('M-117 -152C-60 -172 60 -172 117 -152C60 -161 -60 -161 -117 -152Z','#ff8fc4'); s.path('M4 -167C60 -167 88 -162 117 -152C80 -158 40 -159 4 -159Z','#a98bff')
        s.path('M-112 -146L-97 -52',stroke='#ffb46a',sw=6); s.path('M112 -146L101 -52',stroke='#49b4ff',sw=6)
        s.path('M-104 -44Q0 -22 104 -44L100 -6Q0 16 -100 -6Z','#ffc93a'); s.path('M46 -34Q78 -37 104 -44L100 -6Q74 4 46 7Z','#d98a1c'); s.path('M-92 -136L-82 -58',stroke='#8d6fe0',sw=9)
        s.path('M-168 -2C-168 -30 -106 -20 0 -10C106 -20 168 -30 168 -2C168 30 84 40 0 40C-84 40 -168 30 -168 -2Z','#3a2178'); s.path('M168 -2C168 30 84 40 0 40C-60 40 -120 35 -148 20C-60 28 90 24 150 -20C162 -17 168 -12 168 -2Z','#26135a'); s.path('M-160 -4C-156 -19 -120 -16 -80 -10',stroke='#ffcf7a',sw=7); s.path('M160 4C150 20 120 27 92 31',stroke='#3fd8b0',sw=6)
    # the mask
    M='M-104 -158C-60 -178 60 -178 104 -158C122 -86 112 -14 62 18C28 40 -28 40 -62 18C-112 -14 -122 -86 -104 -158Z'
    for d,q in (('M-104 -110C-136 -112 -150 -96 -176 -104L-160 -86L-178 -68C-148 -66 -130 -84 -102 -84Z',GD),('M104 -110C134 -114 148 -96 172 -106L158 -86L176 -70C146 -66 128 -84 102 -84Z','#b56a12')): s.path(d,q)
    s.path('M-96 -150C-52 -170 68 -170 112 -150C130 -78 120 -6 70 26C36 48 -20 48 -54 26C-104 -6 -114 -78 -96 -150Z','#170a30',opacity=.35)
    s.path(M,'#fffaf0'); inside(M,('M60 -180C70 -90 40 0 -30 60H130V-180Z','#f0d9dc')); s.path(M,stroke=GD,sw=12); s.path(M,stroke=GOLD,sw=7); s.path('M-103 -154C-119 -92 -112 -30 -76 4',stroke='#fff3c0',sw=3.5)
    for sx in (-1,1):
        s.path(f'M{sx*80} -88C{sx*72} -124 {sx*30} -128 {sx*18} -88C{sx*34} -104 {sx*62} -104 {sx*80} -88Z','#26103f',stroke='#26103f',sw=9); s.path(f'M{sx*84} -124C{sx*66} -146 {sx*34} -146 {sx*18} -132',stroke='#c22f58' if sx<0 else '#a3254e',sw=9); s.circle(sx*70,-58,15,'#ff9aa8' if sx<0 else '#f07f94')
    s.path('M-11 -66Q0 -56 11 -66',stroke='#dcb8c0',sw=7)
    s.path('M-62 -46Q0 -22 62 -46C54 4 26 18 0 18C-26 18 -54 4 -62 -46Z','#26103f',stroke='#26103f',sw=7); s.path('M-40 -4Q0 14 40 -4Q22 16 0 16T-40 -4Z','#ff5f7e'); s.path('M-50 -37Q0 -18 50 -37L46 -26Q0 -8 -46 -26Z','#fffaf0')

# === SCENE
PXC,PYC,PK=472,596,.9
# ------------------------------------------------------------------ backdrop
s.rect(-2,-2,1604,1004,s.grad('#431858','#6d2664','#a13c62'))
for k in range(21):
    x=k*82-20; s.path(f'M{x} -4C{x+14} 260 {x-10} 520 {x+6} 800H{x+44}C{x+30} 520 {x+52} 260 {x+38} -4Z','#38124d' if k%2 else '#7d2f6d',opacity=.34)
s.circle(PXC,520,620,soft('#ff9a80',.42))
# stage floor
YB,YF=786,914
s.path(f'M-4 {YB}H1604V{YF}H-4Z',s.grad('#c9566a','#f08a6e'))
for k in range(-14,24): xb,xf=700+(k*62),700+(k*62)*1.42; s.path(f'M{f1(xb)} {YB}L{f1(xf)} {YF}',stroke='#b2476a',sw=3.5)
s.rect(-4,YB-6,1608,9,'#5a1f56')
s.ellipse(PXC,866,440,54,soft('#fff0b8',.95,0,.62))
# ------------------------------------------------------------------ side curtains
def curtain(x0,x1,xt,yt,flip=False):
    """a velvet curtain tied back at (xt,yt); x0 = outer edge, x1 = inner edge at the top"""
    n=6; f=(lambda x:1600-x) if flip else (lambda x:x); cols=['#e8485e','#c22f55','#ff6d70','#b52a50','#e8485e','#a02348']
    for k in range(n):
        a0,a1=k/n,(k+1)/n; X=lambda a:x0+(x1-x0)*a; T=lambda a:x0+(xt-x0)*a; B=lambda a:x0+(xt-x0+46)*a
        s.path(f'M{f1(f(X(a0)))} -4C{f1(f(X(a0)+6))} {yt*.45:.0f} {f1(f(T(a0)+16*a0))} {yt*.8:.0f} {f1(f(T(a0)))} {yt}C{f1(f(B(a0)))} {yt+90} {f1(f(B(a0)))} 740 {f1(f(B(a0)-8))} 940H{f1(f(B(a1)-8))}C{f1(f(B(a1)))} 740 {f1(f(B(a1)))} {yt+90} {f1(f(T(a1)))} {yt}C{f1(f(T(a1)+16*a1))} {yt*.8:.0f} {f1(f(X(a1)+6))} {yt*.45:.0f} {f1(f(X(a1)))} -4Z',cols[(k+(2 if flip else 0))%6])
    xa,xb=f(x0-6),f(xt+9); s.path(f'M{f1(xa)} {yt-13}Q{f1((xa+xb)/2)} {yt+16} {f1(xb)} {yt-6}V{yt+14}Q{f1((xa+xb)/2)} {yt+38} {f1(xa)} {yt+13}Z',GOLD); s.path(f'M{f1(xa)} {yt+4}Q{f1((xa+xb)/2)} {yt+30} {f1(xb)} {yt+6}V{yt+14}Q{f1((xa+xb)/2)} {yt+38} {f1(xa)} {yt+13}Z',GD)
curtain(-40,176,74,600)
s.path('M58 612V660',stroke=GD,sw=8); s.circle(58,662,13,GOLD); s.path('M46 670h24l7 46h-38Z',GOLD); s.path('M62 670h8l7 46h-13Z',GD); s.path('M45 684h27',stroke=GD,sw=5)
curtain(-30,150,40,640,True)

# ------------------------------------------------------------------ six lamps, six colors, one target
LX=[78,235,392,552,709,866]; LY=[166,124,105,105,124,166]; TX,TY=PXC,520
def beam(i,o0,o1):
    x,y=LX[i],LY[i]; a=math.atan2(TY-y,TX-x); ux,uy=cos(a),sin(a); nx,ny=-uy,ux; w0,w1=44,96; L=math.hypot(TX-x,TY-y); d0=52
    p=[(x+ux*d0+nx*w0,y+uy*d0+ny*w0),(x+ux*L+nx*w1,y+uy*L+ny*w1),(x+ux*L-nx*w1,y+uy*L-ny*w1),(x+ux*d0-nx*w0,y+uy*d0-ny*w0)]
    j=s._id('b'); s.defs.append(f'<linearGradient id="{j}" gradientUnits="userSpaceOnUse" x1="{f1(x+ux*d0)}" y1="{f1(y+uy*d0)}" x2="{f1(TX)}" y2="{f1(TY)}"><stop offset="0" stop-color="{lighten(LAMP[i][0],.35)}" stop-opacity="{o0}"/><stop offset="1" stop-color="{LAMP[i][0]}" stop-opacity="{o1}"/></linearGradient>'); s.path(pl(p),f'url(#{j})')
for i in (0,5,1,4,2,3): beam(i,.92,.5)
def icon(k,q):
    """six clue signs in a box of about 60 x 60"""
    I=INK; W=lambda d,w=6: s.path(d,stroke=I,sw=w)
    if k==0: s.rect(-31,-22,62,44,q,r=8,stroke=I,sw=6); s.circle(-13,-5,7.5,I); s.path('M-25 13q12 -14 24 0Z',I); W('M7 -8H20M7 4H20',5.5)
    if k==1:
        s.circle(13,-11,11,I); s.path('M-6 25C-6 2 32 2 32 25Z',I); s.circle(-12,-8,14.5,CREAM); s.path('M-37 27C-37 0 13 0 13 27Z',CREAM); s.circle(-12,-8,10.5,q,stroke=I,sw=5.5); s.path('M-32 24C-32 4 8 4 8 24Z',q,stroke=I,sw=5.5)
    if k==2: s.rect(-7,-36,14,12,I,r=3); W('M20 -22l6 -6',7); s.circle(0,4,25,q,stroke=I,sw=6); W('M0 4V-11M0 4L9 10',5.5)
    if k==3: s.path('M-24 -26H24a9 9 0 0 1 9 9V6a9 9 0 0 1 -9 9H-4L-18 29V15H-24a9 9 0 0 1 -9 -9V-17a9 9 0 0 1 9 -9Z',q,stroke=I,sw=6); W('M-19 -11H19M-19 2H7',5.5)
    if k==4: s.circle(0,0,28,q,stroke=I,sw=6); s.ellipse(-10,-7,4,6,I); s.ellipse(10,-7,4,6,I); W('M-14 7Q0 23 14 7',6)
    if k==5:
        N=[(0,-27),(26,-8),(17,22),(-17,22),(-26,-8)]; W(''.join(f'M0 0L{a} {b}' for a,b in N)+'M0 -27L26 -8M17 22H-17',4.5)
        for a,b in N: s.circle(a,b,8,q,stroke=I,sw=5)
        s.circle(0,0,10,I)
def lamp(i):
    x,y=LX[i],LY[i]; q,qd=LAMP[i]; a=math.degrees(math.atan2(TY-y,TX-x))-90
    s.path(f'M{x} {y-92}V{y-70}',stroke='#2a1048',sw=16); s.rect(x-24,y-104,48,20,'#4a3490',r=6)
    with s.at(x,y,1,a):
        s.path('M-60 4C-66 -40 -40 -72 0 -76C40 -72 66 -40 60 4',stroke='#2a1048',sw=13); s.path('M-58 0C-62 -38 -38 -68 0 -72',stroke='#6a51c8',sw=4)
        s.path('M-40 -52Q0 -70 40 -52L52 46Q0 62 -52 46Z',q); s.path('M14 -60Q30 -58 40 -52L52 46Q36 52 18 54Z',qd); s.path('M-34 -44L-43 26',stroke=lighten(q,.6),sw=6)
        s.path('M-52 40Q0 58 52 40L62 58Q0 82 -62 58Z',qd); s.ellipse(0,58,60,15,qd); s.ellipse(0,60,51,11,'#fffbe8')
    s.circle(x+4,y+6,43,'#2a1048',opacity=.35); s.circle(x,y,43,qd); s.circle(x-1,y-1,40,CREAM)
    with s.at(x-1,y-1,.86): icon(i,q)
# truss and cables: every light sends its cable over to Chip's desk
s.path('M-10 78C240 -22 700 -22 954 78S1080 140 1150 190',stroke='#241046',sw=20); s.path('M-10 72C240 -28 700 -28 954 72S1080 134 1150 184',stroke='#5a43b0',sw=6)

# ------------------------------------------------------------------ the great dial
DX,DY,DR=1242,446,330
A=lambda f_:pi*(1-f_)                                                   # 0 = left end, 1 = right end
Pd=lambda r,f_:(DX+r*cos(A(f_)),DY-r*sin(A(f_)))
def half(r,fill,y=0,**k): s.path(f'M{f1(DX-r)} {DY+y}A{r} {r} 0 0 1 {f1(DX+r)} {DY+y}Z',fill,**k)
def ring(r0,r1,f0,f1_,fill): a,b,d,e=Pd(r1,f0),Pd(r1,f1_),Pd(r0,f1_),Pd(r0,f0); s.path(f'M{fm(a)}A{r1} {r1} 0 0 1 {fm(b)}L{fm(d)}A{r0} {r0} 0 0 0 {fm(e)}Z',fill)
def shade(f_):
    S=[(0,'#ffd23f'),(.28,'#ff9a4a'),(.5,'#ff6f8e'),(.75,'#8f6bf5'),(1,'#2a9df4')]
    for (a,p),(b,q) in zip(S,S[1:]):
        if f_<=b: return mix(p,q,(f_-a)/(b-a))
WIRES=[(1030+i*13) for i in range(6)]
def wires():
    for i in range(5,-1,-1):
        x=LX[i]; X=WIRES[i]; y=10+i*7; s.path(f'M{x} {LY[i]-104}V{y+14}Q{x} {y} {x+14} {y}H{X-26}Q{X} {y} {X} {y+26}V830',stroke=LAMP[i][1],sw=7); s.path(f'M{x-1.5} {LY[i]-104}V{y+12}Q{x-1} {y-1.5} {x+14} {y-1.5}H{X-26}Q{X-1.5} {y-1.5} {X-1.5} {y+26}V830',stroke=LAMP[i][0],sw=3)
wires()
def dial():
    for x in (DX-150,DX+150): s.path(f'M{x} -6V{DY-285}',stroke='#241046',sw=12); s.path(f'M{x-2} -6V{DY-285}',stroke='#7a63d8',sw=4)
    s.path(f'M{DX-DR+16} {DY+22}A{DR} {DR} 0 0 1 {DX+DR+16} {DY+22}V{DY+62}H{DX-DR+16}Z','#1f0a35',opacity=.45)
    half(DR,'#c9761a'); half(DR-7,GOLD); s.path(f'M{f1(DX-DR+16)} {DY-40}A{DR-14} {DR-14} 0 0 1 {f1(DX-60)} {f1(DY-DR+20)}',stroke=GL,sw=5); half(DR-32,'#7a2a4a')
    for k in range(25): a=Pd(DR-19,k/24); s.circle(*a,9.5,'#ffe9a0',opacity=.55); s.circle(*a,6.6,'#fffdf0')
    n=20
    for k in range(n): ring(222,292,k/n+.0035,(k+1)/n-.0035,shade((k+.5)/n)); ring(276,292,k/n+.0035,(k+1)/n-.0035,lighten(shade((k+.5)/n),.3))
    half(214,'#c9761a'); half(209,s.rgrad('#fffdf4','#ffe6c4','#ffcf9e',cx=.42,cy=.95,r=1))
    for k in range(1,20): a,b=Pd(205,k/20),Pd(190 if k%5 else 178,k/20); s.path(f'M{fm(a)}L{fm(b)}',stroke='#a8506a',sw=4 if k%5 else 7,cap='butt')
    s.label(DX-80,DY-74,'79%',size=94,weight=900,color='#4b1c42')
    a=A(.79); ux,uy=cos(a),-sin(a); nx,ny=-uy,ux; L=282; b=18
    for dx,dy,q in ((5,8,None),(0,0,'#e8364f')):
        p=[(DX+nx*b+dx,DY+ny*b+dy),(DX+ux*L+nx*3+dx,DY+uy*L+ny*3+dy),(DX+ux*L-nx*3+dx,DY+uy*L-ny*3+dy),(DX-nx*b+dx,DY-ny*b+dy)]
        s.path(pl(p),q or '#3a1240',opacity=None if q else .3)
    s.path(pl([(DX,DY),(DX+ux*L,DY+uy*L),(DX+ux*L+nx*3,DY+uy*L+ny*3),(DX+nx*b,DY+ny*b)]),'#b81f40')
    s.rect(DX-DR-10,DY-2,2*DR+20,40,'#c9761a',r=12); s.rect(DX-DR-10,DY-2,2*DR+20,31,GOLD,r=12); s.rect(DX-DR+6,DY+4,2*DR-12,6,GL,r=3)
    s.circle(DX+3,DY+5,31,'#8a2f1f',opacity=.4); s.circle(DX,DY,30,'#c9761a'); s.circle(DX-1,DY-2,27,GOLD); s.circle(DX-1,DY-2,12,'#e8364f'); s.path(f'M{DX-19} {DY-8}a20 20 0 0 1 12 -13',stroke='#fff6d0',sw=5)
    # who might be inside: a person at one end, a robot at the other
    for x,bg,bd in ((DX-257,'#ffb14a','#c9761a'),(DX+257,'#bfe6ff','#2a6fc4')):
        s.circle(x+4,DY+12,56,'#3a1240',opacity=.35); s.circle(x,DY+4,56,CREAM); s.circle(x,DY+4,49,bg)
    x=DX-257; y=DY+4; cp=s.clip(f'<circle cx="{x}" cy="{y}" r="49"/>'); s.raw(f'<g clip-path="{cp}">'); s.path(f'M{x-44} {y+60}C{x-42} {y+26} {x+42} {y+26} {x+44} {y+60}Z','#8f6bf5'); s.rect(x-9,y+14,18,20,'#a8673f',r=6); s.circle(x,y-30,17,'#3a1a30'); s.path(f'M{x-29} {y+4}C{x-34} {y-40} {x+34} {y-40} {x+29} {y+4}Z','#3a1a30'); s.path(f'M{x-22} {y-8}C{x-22} {y-22} {x+22} {y-22} {x+22} {y-8}C{x+22} {y+14} {x+10} {y+23} {x} {y+23}S{x-22} {y+14} {x-22} {y-8}Z','#c98556'); s.circle(x-9,y-2,3.6,INK); s.circle(x+9,y-2,3.6,INK); s.path(f'M{x-9} {y+8}q9 9 18 0',stroke=INK,sw=4); s.circle(x-15,y+6,4,'#f08a7a'); s.circle(x+15,y+6,4,'#f08a7a'); s.raw('</g>')
    x=DX+257; s.path(f'M{x} {y-24}V{y-38}',stroke='#174b96',sw=5); s.circle(x,y-38,6,'#ff5f7e'); s.rect(x-38,y-8,8,20,GOLD,r=4); s.rect(x+30,y-8,8,20,GD,r=4); s.rect(x-31,y-25,62,54,'#2a9df4',r=15); s.path(f'M{x-22} {y-10}a9 9 0 0 1 9 -9',stroke='#b5e2ff',sw=5); s.rect(x-24,y-13,48,32,INK,r=11); s.ellipse(x-10,y,5,7,'#9dfcff'); s.ellipse(x+10,y,5,7,'#9dfcff'); s.path(f'M{x-7} {y+11}q7 4 14 0',stroke='#9dfcff',sw=3)
dial()
s.tag(DX-240,DY+92,'Like a person',fill='#ffd23f',size=34,color='#4b1c42'); s.tag(DX+226,DY+92,'Like a bot',fill='#74c6ff',size=34,color='#4b1c42')

with s.at(PXC,PYC,PK): performer()
for i in range(6): lamp(i)

def spark(x,y,z,q):
    e=z*.28; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',q)
for x,y,z,q in ((236,296,22,'#ffffff'),(268,262,12,'#fff3c0'),(204,268,11,'#ffd86b'),(272,318,9,'#ff9ecb'),(196,318,8,'#9dfcff'),(858,346,13,'#ffffff'),(884,392,9,'#fff3c0'),(640,330,9,'#ffffff')): spark(x,y,z,q)

# ------------------------------------------------------------------ the card that announces the act
def easel(x,y):
    for d in (f'M{x} {y-250}L{x+16} {y-14}',): s.path(d,stroke='#7a3a2a',sw=11)
    for sx in (-1,1): s.path(f'M{x+sx*14} {y-262}L{x+sx*66} {y}',stroke='#8a4a2c',sw=13); s.path(f'M{x+sx*14-3} {y-262}L{x+sx*66-3} {y}',stroke='#d98a4a',sw=5)
    s.raw(f'<g transform="translate({x} {y-158}) rotate(-3)">'); s.rect(-84,-70,180,150,'#2a1048',r=12,opacity=.35); s.rect(-90,-78,180,150,'#8a4a2c',r=12); s.rect(-90,-78,180,144,'#d98a4a',r=12); s.rect(-78,-67,156,122,CREAM,r=6); s.label(0,-26,'Who',size=50,weight=900,color='#c2253f'); s.label(0,22,'is it?',size=50,weight=900,color='#4b1c42'); s.raw('</g>')
    s.rect(x-74,y-86,148,14,'#8a4a2c',r=6); s.rect(x-74,y-86,148,6,'#e0a060',r=3)
easel(884,876)

# ------------------------------------------------------------------ stage front with lights
s.rect(-4,YF,1608,96,s.grad('#e2697c','#cc5273')); s.rect(-4,YF,1608,15,GOLD); s.rect(-4,YF+10,1608,6,GD)
for x in range(18,1000,46): s.circle(x,YF+34,12,'#ffd98a',opacity=.5); s.circle(x,YF+34,7,'#fffbe0')

# ------------------------------------------------------------------ Chip at the lighting desk
CX,CY,CS=1296,704,246; GR='#1fbf9c'
def desk():
    q=lambda a,b_:(1040+a*(500)-(1-0)*b_*62+a*b_*124,812+b_*92)       # a across 0..1, b front 0..1
    s.path(pl([q(-.04,-.02),q(1.04,-.02),q(1.04,1),q(-.04,1)]),'#6a51d8'); s.path(pl([q(-.04,-.02),q(1.04,-.02),q(1.04,.05),q(-.04,.05)]),'#a08cf5')
    x0,x1=q(-.04,1)[0],q(1.04,1)[0]; s.path(f'M{f1(x0)} 904H{f1(x1)}V1004H{f1(x0)}Z','#3f2c9c'); s.path(f'M{f1(x0)} 904H{f1(x1)}V914H{f1(x0)}Z','#8a74ee'); s.path(f'M{f1(x1-70)} 914H{f1(x1)}V1004H{f1(x1-90)}Z','#2f1f7a')
    K=[.62,.30,.74,.44,.22,.58]; out=[]
    for i in range(6):
        a=(i+.5)/6; u,v=q(a,.14),q(a,.90); s.path(f'M{fm(u)}L{fm(v)}',stroke='#2a1a6e',sw=13); s.path(f'M{fm(u)}L{fm(v)}',stroke=LAMP[i][0],sw=4); k=q(a,.14+.76*K[i]); out.append(k)
    for i,k in enumerate(out): s.ellipse(k[0]+3,k[1]+8,29,13,'#1d1050',opacity=.45); s.rect(k[0]-28,k[1]-13,56,24,LAMP[i][1],r=9); s.rect(k[0]-28,k[1]-17,56,22,LAMP[i][0],r=9); s.rect(k[0]-18,k[1]-11,36,5,lighten(LAMP[i][0],.6),r=2.5)
    for x,q in ((1000,'#ff5f9e'),(1052,'#2fd3a2')): s.circle(x+2,960,18,'#241560'); s.circle(x,956,17,q); s.path(f'M{x} {956}l7 -11',stroke=INK,sw=5)
    for j,q in enumerate(('#ffd23f','#ffd23f','#ff5f7e')): s.circle(1520+j*26,956,8,q)
    s.rect(1140,928,336,58,GD,r=29); s.rect(1140,924,336,58,CREAM,r=29); s.label(1308,953,'6 kinds of clues',size=38,color='#4b1c42')
    return out
s.ellipse(CX,808,170,26,'#2a0f3a',opacity=.5)
s.chip(CX,CY,CS,pose='stand',mood='wow',color=GR,shoes=GOLD,hat='headset',arms=False,look=(-2,-7),shadow=False)
s.circle(CX-48*CS/200,CY+62*CS/200,13.5,'#ff5f7e'); s.circle(CX-48*CS/200-4,CY+62*CS/200-4,4,'#ffd3da')
KN=desk()
for (sx,bx,by,k) in ((CX-.46*CS,CX-.86*CS,CY+.30*CS,KN[1]),(CX+.46*CS,CX+.88*CS,CY+.28*CS,KN[4])): s.arm(sx,CY+.09*CS,bx,by,k[0],k[1]-14,CS,color=GR); s.glove(k[0],k[1]-16,CS)

# ------------------------------------------------------------------ front row, seen from behind
def head(x,y,k,hair,rim,kind,shirt):
    with s.at(x,y,k):
        s.path('M-92 130C-88 70 -44 58 0 58S88 70 92 130Z',shirt); s.path('M-84 100C-70 72 -36 64 0 64',stroke=lighten(shirt,.35),sw=6)
        if kind=='curls':
            for d in range(-20,215,26): z=rad(d); s.circle(60*cos(z),2-58*sin(z),25,hair)
            s.circle(0,0,66,hair); s.path('M-70 -14Q0 -58 70 -14',stroke='#ffd23f',sw=13); s.path('M-70 -18Q-40 -36 -8 -38',stroke='#fff0b0',sw=4)
            for x_,y_ in ((6,-56),(-20,-52),(-43,-38)): s.path(f'M{x_-15} {y_-3}a16 16 0 0 1 12 -12',stroke=rim,sw=6)
            for x_,y_ in ((-30,14),(2,22),(32,10),(14,-14),(-14,-10)): s.path(f'M{x_-9} {y_}a10 10 0 0 1 18 0',stroke=darken(hair,.3),sw=5)
            return
        if kind in ('short','bald'):
            for sx in (-1,1): s.ellipse(sx*52,14,11,16,'#c98556')
        s.path('M-50 10C-56 -66 56 -66 50 10C48 46 28 62 0 62S-48 46 -50 10Z',hair if kind!='bald' else '#d9a078'); s.path('M-44 -8C-42 -36 -22 -46 4 -47',stroke=rim,sw=7)
        if kind=='bald': s.path('M-52 6C-50 40 -30 62 0 62S50 40 52 6C44 26 24 30 0 30S-44 26 -52 6Z',hair)
        if kind=='bun': s.circle(0,-58,30,hair); s.path('M-22 -66a24 24 0 0 1 20 -16',stroke=rim,sw=6); s.path('M-22 -36Q0 -28 22 -36',stroke='#ff5f7e',sw=8)
        if kind=='long': s.path('M-50 6C-62 60 -58 100 -50 140H50C58 100 62 60 50 6Z',hair); s.path('M-34 20C-40 60 -38 90 -34 130M0 10V130M34 20C40 60 38 90 34 130',stroke=darken(hair,.25),sw=5); s.path('M-26 6C-54 -14 -52 26 -26 12ZM26 6C54 -14 52 26 26 12Z','#ffd23f'); s.circle(0,9,12,'#e39a1a'); s.path('M-24 9H24',stroke='#e39a1a',sw=9)
        if kind=='cap': s.path('M-54 -4C-58 -70 58 -70 54 -4Q0 12 -54 -4Z','#1fbf9c'); s.path('M-46 -16C-42 -42 -20 -50 2 -51',stroke='#9df0d8',sw=7); s.rect(-20,-10,40,12,'#148a70',r=6); s.circle(0,-52,7,'#9df0d8')
# five heads, so that nobody mistakes them for the six kinds of clues
for h in ((74,946,1.0,'#6b3358','#e79ab0','curls','#ff8f3f'),(262,950,1.12,'#8a3f3a','#ffb08a','bun','#5a7bff'),(458,948,1.08,'#d8c8e0','#ffffff','bald','#8f6bf5'),(648,946,1.04,'#4a2a5e','#e0a0c0','cap','#ff5f7e'),(844,950,1.12,'#a85a34','#ffc08a','long','#2fd3a2')): head(*h)
s.save('/home/user/sky-book/art/indiana-menczer-2.svg')
