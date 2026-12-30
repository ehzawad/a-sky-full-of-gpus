import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A bakery. Every cupcake is one dot of the sea photo on the rail; the colour of its icing says what KIND of thing the dot shows.
s=Scene('florida-islam-2','lagoon',title='A tray of cupcakes that color-codes a sea photo',
 desc='In a sunny bakery, Chip the baker pipes yellow icing onto the last bare cupcakes of a giant tray. Each cupcake is one dot of the sea photo that hangs above: yellow for two fish, blue for a diver, pink for a reef, light blue for a shipwreck, red for a robot and black for water. Two human bakers hold up small trays that they iced with the same color code.')
c=s.c; INK='#1b1140'; cos,sin,rad=math.cos,math.sin,math.radians

# ================================================================ helpers
def sm(p,closed=True,t=1/6,first='M'):
    """smooth path through points"""
    p=[tuple(a) for a in p]; n=len(p); g=(lambda i:p[i%n]) if closed else (lambda i:p[max(0,min(n-1,i))])
    d=f'{first}{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n if closed else n-1):
        a,b,c_,e=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(c_[0]-a[0])*t)} {f1(b[1]+(c_[1]-a[1])*t)} {f1(c_[0]-(e[0]-b[0])*t)} {f1(c_[1]-(e[1]-b[1])*t)} {f1(c_[0])} {f1(c_[1])}'
    return d+('Z' if closed else '')
def inside(shape,*draw):
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for a in draw:
        if callable(a): a()
        else: s.path(a[0],a[1],opacity=a[2] if len(a)>2 else None)
    s.raw('</g>')
def fade(stops,x1=0,y1=0,x2=0,y2=1):
    i=s._id('f'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'+''.join(f'<stop offset="{f1(o*100)}%" stop-color="{k}" stop-opacity="{q}"/>' for o,k,q in stops)+'</linearGradient>'); return f'url(#{i})'
def glow(col,o0=.9):
    i=s._id('w'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o0*.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'

# ================================================================ the colour code, and the picture it makes (one letter = one cupcake = one dot)
CODE={'.':('#2a1f4b','#120a28','#5a4a8e'),'Y':('#ffd21f','#dd930a','#fff0a0'),'B':('#3a78ff','#1c45c4','#a5c5ff'),'M':('#ff55b4','#c4207f','#ffc0e4'),'C':('#4fdff7','#1a9cc4','#d2faff'),'R':('#ff4038','#b0152a','#ffa99f'),'G':('#42d463','#1a8d47','#b8f7b6'),'W':('#fffdf6','#cfc6e6','#ffffff')}
MAP='''
..............................
.....BB.......................
.....BB..B....................
...BBBBBB........YYY..........
..B.BBBB.......YYYYY..Y..YYY.Y
..B.BBBB......YYYYYYYYY.YYYYYY
....B..B......YYYYYYYYY..YYY.Y
...BB..BB......YYYYY..Y.......
.................YY...........
............RRRRR.............
...........RRRRRRR....C.......
..M...MM...RRRRRRR....C..CC...
.MMM.MMMM...R...R..C..C..CC...
MMMMMMMMMMM.RR..RR.CCCCCCCCCCC
MMMMMMMMMMMMG...G.GGCCCCCCCCC.
MMMMMMMMMMMMWGWGGWGWWCCCCCCCWW
WWWWWWWWWWWWWWWWWWWWWWWWWWWWWW'''.strip().split('\n')
COLS,ROWS=30,17; assert all(len(r)==COLS for r in MAP) and len(MAP)==ROWS,[len(r) for r in MAP]
BARE={(20,5),(21,5),(22,5),(20,6),(21,6),(22,6),(22,4),(22,7)}         # still without icing: the tail of the big fish
NOW=(20,5)

# ================================================================ the cupcake, seen from above and in front (100 units wide)
def cup(id_,q,dk,lt,bare=False):
    w=darken(q,.45) if not bare else '#c97d35'
    d=f'<path d="M-42 4L-33 44Q0 56 33 44L42 4Z" fill="{mix(dk,w,.35)}"/><path d="M6 20L4 53Q22 52 33 44L42 4L30 14Z" fill="{darken(dk,.42)}"/><path d="M-30 14L-24 47M-15 19L-12 50M0 21V52M15 19L12 50" stroke="{lighten(dk,.18)}" stroke-width="4"/>'
    if bare: d+=f'<path d="M-49 2C-52 -26 -28 -40 0 -40C28 -40 52 -26 49 2C44 20 22 26 0 26C-22 26 -44 20 -49 2Z" fill="{dk}"/><path d="M-47 -2C-48 -26 -26 -38 0 -38C27 -38 47 -25 46 -4C40 10 20 14 -2 14C-24 14 -42 10 -47 -2Z" fill="{q}"/><path d="M-34 -14C-28 -26 -14 -31 0 -31" stroke="{lt}" stroke-width="7" stroke-linecap="round" fill="none"/>'
    else: d+=f'<path d="M-50 4C-53 -16 -32 -25 0 -25C32 -25 53 -16 50 4C46 20 24 27 0 27C-24 27 -46 20 -50 4Z" fill="{dk}"/><path d="M-48 0C-49 -16 -28 -25 0 -25C27 -25 46 -16 45 -1C36 12 18 15 -2 15C-24 15 -42 11 -48 0Z" fill="{q}"/><path d="M-36 -14C-38 -30 -20 -38 2 -38C24 -38 39 -30 38 -15C32 -3 18 1 0 1C-18 1 -32 -3 -36 -14Z" fill="{dk}"/><path d="M-35 -17C-36 -31 -18 -38 2 -38C22 -38 34 -31 33 -19C26 -9 14 -7 -2 -7C-18 -7 -30 -9 -35 -17Z" fill="{q}"/><path d="M-20 -31C-21 -44 -8 -51 4 -52C16 -50 24 -42 22 -31C16 -23 -14 -23 -20 -31Z" fill="{dk}"/><path d="M-20 -33C-20 -44 -8 -51 4 -52C12 -50 17 -43 15 -35C8 -28 -14 -28 -20 -33Z" fill="{lt}"/><path d="M-39 -7C-34 -13 -28 -16 -20 -18" stroke="{lt}" stroke-width="6" stroke-linecap="round" fill="none"/>'
    s.defs.append(f'<g id="flis2{id_}">{d}</g>')
for k,(q,dk,lt) in CODE.items(): cup({'.':'K'}.get(k,k),q,dk,lt)
cup('N','#eeb068','#b8712d','#ffdca6',True)

# ================================================================ the tray in perspective
CX,YT,YB,WT,WB=800,402,934,1084,1512; r_=WB/WT
def T(u,v):
    """grid position (column u, row v) on the canvas, and the width of one column there"""
    v/=ROWS; f=v/(r_-(r_-1)*v); W=WT+(WB-WT)*f; return CX+(u/COLS-.5)*W,YT+(YB-YT)*f,W/COLS

# ================================================================ small trays that people iced: the same colour code
def mini(id_,q,dk,lt): s.defs.append(f'<g id="flis2m{id_}"><circle r="50" fill="{dk}"/><circle cx="-3" cy="-6" r="42" fill="{q}"/><circle cx="-6" cy="-14" r="24" fill="{dk}"/><circle cx="-8" cy="-18" r="21" fill="{lt}"/></g>')
for k,(q,dk,lt) in CODE.items(): mini({'.':'K'}.get(k,k),q,dk,mix(q,lt,.55))
def small_tray(rows,u=19):
    """drawn around 0,0"""
    n,m=len(rows[0]),len(rows); w,h=n*u+10,m*u+10
    s.rect(-w/2-11,-h/2-4,w+22,h+26,'#7f90bd',r=14); s.rect(-w/2-11,-h/2-11,w+22,h+22,'#e6edfc',r=14); s.rect(-w/2,-h/2,w,h,'#120a26',r=7); s.path(f'M{f1(-w/2-4)} {f1(h/2-14)}V{f1(-h/2+4)}a8 8 0 0 1 8 -8H{f1(w/2-24)}',stroke='#ffffff',sw=4)
    for j,r in enumerate(rows):
        for i,k in enumerate(r): s.raw(f'<use href="#flis2m{ {".":"K"}.get(k,k) }" transform="translate({f1(-w/2+5+(i+.5)*u)} {f1(-h/2+6+(j+.5)*u)}) scale({u/100*.99:.3f})"/>')
    return w,h
warm=lambda q,k=.24: mix(q,'#8a2336',k)              # skin shadows lean to red, so that faces stay lively
def baker(x,y,k,skin,hair,style,scarf,look=1,jacket='#ffffff'):
    """a human baker who stands behind the table. look=1: toward the right"""
    sd,hd,hl=warm(skin),darken(hair,.34),lighten(hair,.30); jd=mix(jacket,'#8fa3dc',.42)
    with s.at(x,y,k):
        if style=='curly':
            for a,b,r in ((-52,-14,28),(-58,14,24),(-46,38,20),(52,-14,28),(58,14,24),(46,38,20)): s.circle(a,b,r,hair if a<0 else hd)
        B='M-134 300C-140 176 -128 112 -58 88L-24 72H24L58 88C128 112 140 176 134 300Z'; s.path(B,jacket); inside(B,('M40 60C96 110 104 200 96 300H150V60Z',jd),('M-8 60V300H4V60Z',jd,.55))
        for yy in (124,158): s.circle(-24,yy,5.5,mix(jacket,scarf,.55)); s.circle(22,yy,5.5,mix(jacket,scarf,.55))
        s.path('M-21 34H21V76Q0 94 -21 76Z',sd)
        s.path('M-40 70Q0 100 40 70L48 86Q0 122 -48 86Z',scarf); s.path('M-10 100L-26 138L0 122L22 140L12 100Z',darken(scarf,.18)); s.circle(1,102,11,scarf)
        s.circle(-50,6,12,skin); s.circle(50,6,12,sd); H='M-50 -14C-50 34 -30 56 0 56S50 34 50 -14C50 -56 -50 -56 -50 -14Z'; s.path(H,skin); inside(H,('M26 -60C44 -10 36 40 -10 60H60V-60Z',sd,.55))
        if style=='curly': s.path('M-52 -10C-56 -44 56 -44 52 -10C44 -26 28 -30 16 -22C4 -34 -14 -32 -22 -22C-34 -30 -46 -24 -52 -10Z',hair)
        if style=='short':
            for m,q in ((-1,hair),(1,hd)): s.path(f'M{m*51} -40H{m*36}C{m*38} -22 {m*42} -8 {m*46} 4L{m*53} 2C{m*56} -14 {m*55} -30 {m*51} -40Z',q)
        e=5*look
        for q in (-19,19): s.ellipse(q+e,0,6.4,9,INK); s.circle(q+e-2,-3.4,2.5,'#ffffff')
        s.path(f'M{-29+e} -17q9 -7 19 -2M{10+e} -19q10 -5 19 2',stroke=hd if style!='short' else '#a9a3bd',sw=5.5); s.path(f'M{e*1.3-3} 13q5 5 9 -1',stroke=darken(sd,.18),sw=4.5)
        if style=='short': s.path(f'M{e-24} 27C{e-16} 14 {e-4} 16 {e} 21C{e+4} 16 {e+16} 14 {e+24} 27C{e+14} 31 {e+6} 29 {e} 26C{e-6} 29 {e-14} 31 {e-24} 27Z','#f4f1fb'); s.path(f'M{e-9} 37q9 8 18 0',stroke='#8a2a35',sw=5)
        else: s.path(f'M{e-16} 26h32q-1 19 -16 19t-16 -19Z','#7a1f33'); s.path(f'M{e-13} 26h26v5h-26Z','#ffffff')
        for q in (-32,34): s.ellipse(q+e*.5,18,8.5,5.5,'#ff8f8a',opacity=.6)
        s.path('M-52 -36C-58 -58 -52 -62 -52 -62H52C52 -62 58 -58 52 -36Q0 -52 -52 -36Z','#dfe6f8'); s.path('M-54 -56C-84 -66 -84 -112 -50 -116C-44 -142 -8 -148 6 -132C26 -150 60 -138 60 -114C88 -106 84 -66 54 -56Q0 -70 -54 -56Z','#ffffff'); s.path('M60 -114C88 -106 84 -66 54 -56Q36 -61 14 -63C44 -72 60 -88 60 -114Z','#cfd8f2'); s.path('M-26 -72C-30 -84 -30 -94 -27 -104M2 -74V-104M28 -72C32 -84 32 -92 30 -100',stroke='#cfd8f2',sw=5)
def show_tray(x,y,k,skin,rows,look=1,jacket='#ffffff',tx=0,ty=160):
    """the same baker's arms, holding up a small finished tray"""
    sd,jd=warm(skin),mix(jacket,'#8fa3dc',.42); w,h=len(rows[0])*19+32,len(rows)*19+32
    with s.at(x,y,k):
        for m,q in ((-1,jacket),(1,jd)):
            s.path(f'M{m*104} 138C{m*142} 170 {m*150} 200 {tx+m*(w/2+16)} {ty+34}',stroke=q,sw=48); s.path(f'M{tx+m*(w/2+30)} {ty+20}L{tx+m*(w/2+6)} {ty+44}',stroke=mix(q,'#8fa3dc',.35),sw=8)
        with s.at(tx,ty,1,-3*look): small_tray(rows)
        for m,q in ((-1,skin),(1,sd)):
            for f in range(4): s.path(f'M{tx+m*(w/2+8)} {ty+10+f*13}H{tx+m*(w/2-13)}',stroke=q if f%2 else mix(q,'#8a2336',.10),sw=13)
TRAY1=['..........','..YYY..Y..','.YYYYYYY..','..YYY..Y..','.M....M...','MMMM.MMMM.']
TRAY2=['.BB.......','.BB..RRRR.','BBBB.RRRR.','.BB..R..R.','B..B......','WWWWWWWWWW']

# ================================================================ the sea photo: 600 x 340, twenty units to a cupcake, in natural colours
def photo():
    cl=s.clip('<rect x="0" y="0" width="600" height="340"/>'); s.raw(f'<g clip-path="{cl}">')
    s.rect(0,0,600,340,s.grad('#8fe6dc','#3cb7cf','#1b7fb0','#125f8f'))
    for x0,w0,x1,w1 in ((40,40,-60,110),(210,30,170,90),(380,46,400,130),(540,30,620,100)): s.poly([(x0,-5),(x0+w0,-5),(x1+w1,330),(x1,330)],fade(((0,'#ffffff',.45),(1,'#ffffff',0))))
    s.path(sm([(-20,250),(60,196),(150,214),(240,236),(330,250),(430,226),(520,208),(620,230),(620,360),(-20,360)],True,.13),'#1a74a5')
    s.path(sm([(-20,312),(80,300),(200,312),(320,302),(450,312),(620,300)],False)+'V360H-20Z','#e8cf9a'); s.path('M230 326q24 -7 50 0M330 318q20 -6 40 0',stroke='#c4a468',sw=5)
    # diver, upright, one arm up
    s.raw('<g transform="translate(0 -20)">')
    s.rect(72,76,30,54,'#f4b63c',r=12); s.rect(92,76,10,54,'#c98718',r=5); s.rect(79,68,16,12,'#c9d4ec',r=3)
    K='#2b2c4e'; KD='#191a33'
    s.path('M98 132C96 146 92 156 86 164',stroke=K,sw=19); s.path('M138 132C142 146 146 156 150 164',stroke=KD,sw=19)
    s.poly([(94,160),(78,154),(52,180),(66,192),(90,178)],'#ff7a3c'); s.poly([(142,160),(158,154),(186,180),(170,192),(146,178)],'#d9561f')
    s.path('M96 88C76 92 62 104 54 128',stroke=K,sw=16); s.circle(52,132,8.5,'#ff7a3c'); s.path('M144 90C164 92 178 82 186 62',stroke=KD,sw=16); s.circle(188,58,8.5,'#ff7a3c')
    s.path('M92 84Q118 74 148 84L144 138Q120 148 96 138Z',K); s.path('M124 78Q138 80 148 84L144 138Q136 142 126 143Z',KD); s.path('M96 116H144',stroke='#ff7a3c',sw=6); s.path('M104 82V114M136 82V114',stroke='#ff7a3c',sw=4)
    s.circle(120,60,22,K); s.ellipse(120,64,15,15,'#c68642'); s.rect(102,48,36,20,'#ffcf33',r=9); s.rect(106,52,28,12,'#d9f8ff',r=6); s.circle(114,58,2.6,INK); s.circle(126,58,2.6,INK); s.rect(112,70,16,9,'#e3e8f5',r=4)
    for x,y,q in ((146,42,4),(154,29,6)): s.circle(x,y,q,'#ffffff',opacity=.7)
    s.raw('</g>')
    # big fish: blue with a yellow tail
    s.path('M424 118C438 106 446 88 460 80C458 104 458 134 460 158C446 150 438 132 424 122Z','#ffd23f'); s.path('M340 74C360 54 392 56 410 84L408 96H336Z','#1b2f8f'); s.path('M350 164C368 182 390 176 402 150Z','#1b2f8f')
    F='M282 118C292 86 326 66 362 68C398 70 420 98 430 118C420 142 398 168 362 170C326 170 292 150 282 118Z'; s.path(F,'#2f6fe8'); inside(F,('M270 130C320 160 400 160 440 118V190H270Z','#1c4bb8'),('M330 70C350 92 384 92 420 108L430 118C392 120 360 118 330 104C322 92 322 78 330 70Z','#152466')); s.circle(308,110,9,'#ffffff'); s.circle(306,110,5.5,INK); s.path('M286 128q8 4 14 0',stroke='#152466',sw=4); s.path('M342 122C358 116 374 124 378 136C362 142 346 138 342 122Z','#ffd23f')
    # small fish: orange
    s.path('M566 110C578 104 584 90 598 82C594 100 594 122 598 138C584 132 578 116 566 112Z','#d9501a'); F='M482 110C492 92 512 82 534 84C554 86 566 100 572 111C564 124 552 136 532 138C510 138 492 128 482 110Z'; s.path(F,'#ff8a3a'); inside(F,('M476 116C510 132 550 132 580 111V150H476Z','#e0601c'),('M514 76Q524 110 514 146H528Q538 110 528 76Z','#fff3e2')); s.circle(498,106,6,'#ffffff'); s.circle(497,106,3.8,INK)
    # wreck, robot, reef, plants
    s.rect(442,196,13,70,'#6b4630'); s.path('M456 204L500 262M442 204L396 262',stroke='#5a3a28',sw=4); s.rect(500,220,44,44,'#9c6a45'); s.rect(526,220,18,44,'#7a4f33'); s.rect(508,230,12,14,'#31405c'); s.rect(528,230,10,14,'#26324a')
    W='M378 240C392 250 396 258 410 260H604V276C594 300 580 318 560 326H436C408 312 388 278 378 240Z'; s.path(W,'#a86a3f'); inside(W,('M380 288C440 300 540 300 620 286V340H380Z','#7d4a2c'),('M380 262H620V270H400Z','#c98a58')); s.path('M430 284l24 -4 -6 22 -22 2Z','#3a2430'); s.circle(500,286,8,'#3a2430'); s.circle(536,286,8,'#3a2430'); s.path('M404 300C420 290 440 312 470 308',stroke='#5f9a5a',sw=7)
    s.rect(244,180,30,20,'#59627f',r=7); s.rect(312,180,30,20,'#59627f',r=7); s.rect(224,196,132,46,'#f3f5fb',r=14); s.path('M224 224H356V228A14 14 0 0 1 342 242H238A14 14 0 0 1 224 228Z','#c3cbe0'); s.rect(224,208,132,9,'#ff8a3a'); s.circle(290,220,20,'#59627f'); s.circle(290,220,14,'#1d2747'); s.circle(286,216,4.5,'#a9ecff'); s.circle(243,228,6,'#fff0a0'); s.circle(337,228,6,'#fff0a0'); s.path('M250 242V264H232M330 242V264H350',stroke='#59627f',sw=9); s.path('M232 264l-9 12M232 264l8 13M350 264l-8 13M350 264l9 12',stroke='#8d97b5',sw=6)
    for x,h,q,z in ((248,58,'#4f8f3a',1),(262,40,'#3c7a34',-1),(326,60,'#4f8f3a',-1),(340,42,'#3c7a34',1),(366,60,'#5d9c40',1),(384,44,'#3c7a34',-1)): s.path(f'M{x} 320C{x+z*14} {320-h*.35} {x-z*12} {320-h*.65} {x+z*4} {320-h}C{x+z*20} {320-h*.6} {x+z*4} {320-h*.3} {x+12} 320Z',q)
    s.path('M20 330V270C20 240 50 220 60 240C70 220 92 236 96 262V330Z','#a56a4c'); s.path('M56 330V262C66 236 92 236 96 262V330Z','#84503a')
    for x,y,rx,ry,q in ((26,318,44,46,'#8a7f4a'),(200,320,46,50,'#5f8f6a'),(108,320,52,58,'#b5773f')): s.path(f'M{x-rx} {y+14}C{x-rx} {y-ry*.9} {x-rx*.5} {y-ry} {x} {y-ry}S{x+rx} {y-ry*.9} {x+rx} {y+14}Z',q); s.path(f'M{x+rx*.2} {y-ry*.96}C{x+rx*.7} {y-ry*.6} {x+rx*.5} {y} {x+rx*.1} {y+14}H{x+rx}C{x+rx} {y-ry*.9} {x+rx*.6} {y-ry} {x+rx*.2} {y-ry*.96}Z',darken(q,.2)); s.path(f'M{x-rx*.6} {y-ry*.2}q{rx*.3} {-ry*.4} {rx*.6} 0t{rx*.5} 0',stroke=darken(q,.35),sw=4)
    s.path('M150 322V260M150 286L132 262M150 278L168 250M168 262L180 252M132 270L122 258M150 262L144 240',stroke='#d97a4a',sw=9)
    s.path(''.join(f'M{x} 0V340' for x in range(20,600,20))+''.join(f'M0 {y}H600' for y in range(20,340,20)),stroke='#ffffff',sw=1.7,opacity=.42)
    s.raw('</g>')

# ================================================================ room: sunny window, purple oven, shelf, order rail with the photo
s.rect(-2,-2,1604,400,s.grad('#25c0bd','#17a2ab'))
for j in range(7):
    for i in range(-1,18): s.rect(i*96+(48 if j%2 else 0)+3,j*56+3,90,50,mix('#25c0bd','#0f8f9e',(.12+.5*j/7) if (i*3+j*5)%7 else (.26+.5*j/7)),r=5)
WN='M14 380V150C14 40 90 -40 190 -40S366 40 366 150V380Z'; s.path(WN,'#ffffff',stroke='#ffffff',sw=26); s.path(WN,'#7fe0f0')
def view():
    s.rect(0,-50,380,440,s.grad('#ffe9a0','#ffd9a8','#8fe6ea')); s.circle(74,70,90,'#fff7d0',opacity=.55); s.circle(74,70,52,'#fff3b0'); s.rect(0,232,380,160,'#2f9fd0'); s.rect(0,232,380,8,'#c9f6ff'); s.path('M0 262C60 240 100 262 130 300V390H0Z','#4fb86a')
    s.path('M250 390C262 300 300 268 350 262S420 270 440 300V390Z','#3fae62'); s.path('M322 290C320 214 328 156 344 110',stroke='#9a6234',sw=13); s.path('M250 390C262 330 306 292 360 290S420 300 440 330V390Z','#58c476')
    for a in (-160,-125,-60,-25,10): s.path(f'M344 108Q{344+48*cos(rad(a))} {100+50*sin(rad(a))} {344+84*cos(rad(a))} {128+72*sin(rad(a))}Q{344+36*cos(rad(a))} {124+30*sin(rad(a))} 344 108Z','#2fa05a')
inside(WN,view); s.path('M190 -40V380M14 176H366',stroke='#ffffff',sw=12)
# oven
OXx,OYy=1150,96
s.rect(OXx+8,OYy+8,300,300,'#0a4f5c',r=26,opacity=.4); s.rect(OXx,OYy,300,300,'#8a5cff',r=26); s.rect(OXx,OYy,300,58,'#6a3fdc',r=26); s.rect(OXx,OYy+34,300,24,'#6a3fdc'); s.path(f'M{OXx+12} {OYy+44}V{OYy+30}a18 18 0 0 1 18 -18H{OXx+110}',stroke='#c4abff',sw=5)
for k,q in enumerate(('#ffcf33','#ff7a59','#7ff0dc')): s.circle(OXx+46+k*44,OYy+32,14,'#3d1f99'); s.circle(OXx+45+k*44,OYy+30,12,q); s.line(OXx+45+k*44,OYy+30,OXx+45+k*44+(6,-5,2)[k],OYy+22,INK,4)
s.rect(OXx+24,OYy+76,252,190,'#3d1f99',r=20); s.rect(OXx+34,OYy+86,232,170,s.rgrad('#fff0a0','#ffb02e','#f2542d',cx=.4,cy=.6,r=.75),r=14)
for x in (OXx+70,OXx+140): s.path(f'M{x-34} {OYy+216}C{x-38} {OYy+172} {x+38} {OYy+172} {x+34} {OYy+216}Z','#b9591f'); s.path(f'M{x-26} {OYy+206}C{x-24} {OYy+180} {x+10} {OYy+178} {x+20} {OYy+190}',stroke='#ffc46b',sw=6)
s.path(f'M{OXx+34} {OYy+218}H{OXx+266}M{OXx+34} {OYy+160}H{OXx+266}',stroke='#7a2f1a',sw=5); s.rect(OXx+56,OYy+62,188,14,'#efe9ff',r=7)
# shelf with bread and jars, top right
s.shelf(1516,128,130,(),color='#ff9a6b')
s.prop('honey-pot',1562,86,88)
# order rail
s.rect(372,20,520,16,'#5b6a92',r=8); s.rect(372,20,520,7,'#cfdaf5',r=3.5)
PX,PY,PK=404,64,.735
s.rect(PX-12+8,PY-12+12,600*PK+24,340*PK+24,'#0a4f5c',r=8,opacity=.4); s.rect(PX-12,PY-12,600*PK+24,340*PK+24,'#fffdf5',r=8)
with s.at(PX,PY,PK): photo()
for x in (PX+70,PX+600*PK-70): s.rect(x-17,18,34,48,'#c9452f',r=7); s.rect(x-17,18,28,48,'#ff7a59',r=7); s.rect(x-10,24,6,34,'#ffc4b3',r=3)
B1=(186,170,1.0); B2=(1424,170,1.0)
baker(*B1,'#8d5a3b','#2a1a2e','curly','#ffcf33',1); baker(*B2,'#f1c19b','#d8d3e2','short','#ff6a4a',-1)
KX,KY,KS=1000,268,230; k_=KS/200
s.chip(KX,KY,KS,pose='stand',mood='happy',color=c.a,shoes=c.d,hat='chef',arms=False,look=(2,5),shadow=False)
s.rect(-2,372,1604,632,s.grad('#ffb27a','#ff9566'))
for k in range(-14,15): s.line(800+k*96,372,800+k*190,1004,'#f28a5a',4)
s.rect(-2,366,1604,16,'#ffd9b0')
# tray: rim, dark inside, front lip
def quad(m0,m1,mb,col): (a,b,_),(c_,d,_),(e,f,_),(g,h,_)=T(-m0,-m1),T(COLS+m0,-m1),T(COLS+m0,ROWS+mb),T(-m0,ROWS+mb); s.poly([(a,b),(c_,d),(e,f),(g,h)],col,col,26)
s.raw('<g transform="translate(14 26)" opacity=".28">'); quad(.55,.6,.45,'#7a1f3a'); s.raw('</g>')
s.raw('<g transform="translate(0 18)">'); quad(.55,.6,.45,'#7f90bd'); s.raw('</g>'); quad(.55,.6,.45,'#e6edfc'); quad(.12,.2,.05,'#120a26')
def cupcake(i,j,kind,k=1.07):
    x,y,w=T(i+.5,j+.5); s.raw(f'<use href="#flis2{kind}" transform="translate({f1(x)} {f1(y)}) scale({w/100*k:.3f})"/>')
def flag(i,j,text,fill,col,left=False,up=80,size=36):
    """a paper flag on a stick, stuck into the cupcake at column i, row j"""
    x,y,w=T(i+.5,j+.5); y-=w*.40; tw=text_w(text,size)+42; h=54; X=x-tw if left else x; top=y-up; m=-1 if left else 1
    s.path(f'M{f1(x+2)} {f1(y+3)}V{f1(top)}',stroke='#b98a55',sw=8); s.path(f'M{f1(x)} {f1(y+2)}V{f1(top-4)}',stroke='#ffe6bd',sw=6)
    P=lambda g: f'M{f1(x-m*g)} {f1(top-g)}H{f1(x+m*(tw+g*1.6))}L{f1(x+m*(tw-13))} {f1(top+h/2)}L{f1(x+m*(tw+g*1.6))} {f1(top+h+g)}H{f1(x-m*g)}Z'
    s.raw('<g transform="translate(5 8)" opacity=".4">'); s.path(P(4),'#0b0420'); s.raw('</g>'); s.path(P(4),'#fff6e2',stroke='#fff6e2',sw=5); s.path(P(0),fill); s.label(x+m*(tw-12)/2,top+h/2,text,size=size,color=col)
FLAGS={1:[(5.5,1,'Diver','#2a5fe6','#ffffff',False,80)],4:[(25,4,'Fish','#ffd21f',INK,False,76)],5:[(10,5,'Water','#120a28','#ffffff',False,98)],9:[(12,9,'Robot','#e0223a','#ffffff',True,84)],11:[(7,11,'Reef','#ff6cc0',INK,False,68),(26,11,'Wreck','#4fdff7',INK,True,84)]}
for j in range(ROWS):
    for i in range(COLS): m=MAP[j][i]; cupcake(i,j,'N' if (i,j) in BARE else {'.':'K'}.get(m,m))
    for q in FLAGS.get(j,[]): flag(*q)

def bowl(x,y,w,key,rim='#fffdf5',spoon=0):
    q,dk,lt=CODE[key]; h=w*.44; sh=darken(rim,.20)
    s.ellipse(x+w*.10,y+h*.98,w*.52,w*.13,'#7a1f3a',opacity=.28)
    B=f'M{f1(x-w/2)} {f1(y)}C{f1(x-w*.47)} {f1(y+h*.62)} {f1(x-w*.26)} {f1(y+h)} {f1(x-w*.16)} {f1(y+h)}H{f1(x+w*.16)}C{f1(x+w*.26)} {f1(y+h)} {f1(x+w*.47)} {f1(y+h*.62)} {f1(x+w/2)} {f1(y)}Z'
    s.path(B,rim); inside(B,(f'M{f1(x+w*.16)} {f1(y-9)}C{f1(x+w*.30)} {f1(y+h*.5)} {f1(x+w*.10)} {f1(y+h*.9)} {f1(x-w*.1)} {f1(y+h*1.1)}H{f1(x+w*.6)}V{f1(y-9)}Z',sh),(f'M{f1(x-w)} {f1(y+h*.36)}Q{f1(x)} {f1(y+h*.66)} {f1(x+w)} {f1(y+h*.36)}V{f1(y+h*.52)}Q{f1(x)} {f1(y+h*.82)} {f1(x-w)} {f1(y+h*.52)}Z',q))
    s.ellipse(x,y,w*.52,w*.17,rim); s.ellipse(x,y+w*.012,w*.455,w*.135,sh); s.ellipse(x,y+w*.02,w*.43,w*.12,dk)
    s.path(f'M{f1(x-w*.42)} {f1(y)}C{f1(x-w*.34)} {f1(y-w*.17)} {f1(x-w*.12)} {f1(y-w*.10)} {f1(x-w*.04)} {f1(y-w*.19)}C{f1(x+w*.08)} {f1(y-w*.30)} {f1(x+w*.14)} {f1(y-w*.10)} {f1(x+w*.26)} {f1(y-w*.10)}C{f1(x+w*.38)} {f1(y-w*.10)} {f1(x+w*.42)} {f1(y-w*.03)} {f1(x+w*.42)} {f1(y+w*.02)}C{f1(x+w*.30)} {f1(y+w*.15)} {f1(x-w*.30)} {f1(y+w*.15)} {f1(x-w*.42)} {f1(y)}Z',q)
    s.path(f'M{f1(x-w*.30)} {f1(y-w*.03)}C{f1(x-w*.2)} {f1(y-w*.10)} {f1(x-w*.1)} {f1(y-w*.06)} {f1(x+w*.02)} {f1(y-w*.13)}',stroke=lt,sw=f1(w*.045)); s.path(f'M{f1(x-w*.1)} {f1(y+w*.055)}Q{f1(x+w*.14)} {f1(y+w*.07)} {f1(x+w*.30)} {f1(y-w*.01)}',stroke=dk,sw=f1(w*.035))
    if spoon: s.path(f'M{f1(x+w*.10*spoon)} {f1(y-w*.03)}L{f1(x+w*.42*spoon)} {f1(y-w*.58)}',stroke='#a8662c',sw=f1(w*.11)); s.path(f'M{f1(x+w*.10*spoon-2)} {f1(y-w*.03)}L{f1(x+w*.42*spoon-2)} {f1(y-w*.58)}',stroke='#e9ab63',sw=f1(w*.07)); s.ellipse(x+w*.10*spoon,y,w*.10,w*.05,q)
bowl(96,494,150,'B'); bowl(40,640,136,'M'); bowl(1512,500,150,'R'); bowl(1562,648,136,'C')
show_tray(*B1,'#8d5a3b',TRAY1,1); show_tray(*B2,'#f1c19b',TRAY2,-1)

# ================================================================ Chip at work: a bag of yellow icing over the next bare cupcake
x,y,w=T(NOW[0]+.5,NOW[1]+.5); z=w/100*1.07; NX,NY=x+1,y-62*z
with s.at(x,y,z): s.path('M-46 -6C-50 -24 -30 -34 0 -34C30 -34 50 -24 46 -6C36 8 -36 8 -46 -6Z','#dd930a'); s.path('M-43 -11C-44 -26 -26 -34 0 -34C26 -34 42 -26 41 -12C30 0 -32 0 -43 -11Z','#ffd21f'); s.path('M-22 -24C-20 -40 14 -42 18 -28C12 -16 -16 -16 -22 -24Z','#ffe97a'); s.path('M0 -30C-4 -44 4 -52 1 -64',stroke='#ffd21f',sw=17)
A=30; ca,sa=cos(rad(A)),sin(rad(A)); loc=lambda a,b:(NX+a*ca-b*sa,NY+a*sa+b*ca)
H1,H2=loc(-30,-92),loc(6,-182); S1,S2=(KX-94*k_,KY+18*k_),(KX+94*k_,KY+18*k_)
s.arm(*S2,KX+168*k_,KY+50*k_,*H2,KS,c.a)
with s.at(NX,NY,1,A):
    s.path('M-15 -192C-36 -204 -40 -222 -34 -232L-18 -222L-6 -236L8 -222L24 -234C34 -222 32 -204 14 -192Z','#fff2c4'); s.path('M8 -222L24 -234C34 -222 32 -204 14 -192H4Z','#e8cf8a')
    BG='M-15 -30C-30 -58 -50 -96 -50 -128C-50 -160 -30 -178 -12 -192H12C30 -178 50 -160 50 -128C50 -96 30 -58 15 -30Z'; s.path(BG,'#ffd21f'); inside(BG,('M10 -200C34 -150 30 -90 0 -20H60V-200Z','#e8a010'),('M-60 -200H60V-160C30 -146 -30 -146 -60 -160Z','#fff2c4'),('M12 -200H60V-160C44 -152 28 -149 14 -149C18 -170 16 -186 12 -200Z','#e8cf8a'))
    s.path('M-34 -138C-36 -112 -24 -84 -12 -58',stroke='#fff3b0',sw=9); s.path('M-4 -188C-8 -172 -8 -164 -10 -154M6 -188C10 -174 12 -164 12 -152',stroke='#d9b75a',sw=4)
    s.path('M-17 -36H17L6 0H-6Z','#cfdaf5'); s.path('M4 -36H17L6 0H1Z','#7f90bd'); s.rect(-20,-44,40,13,'#ff7a59',r=5); s.rect(4,-44,16,13,'#c9452f',r=5)
s.arm(*S1,KX-112*k_,KY+172*k_,*H1,KS,c.a); s.glove(*H1,KS); s.glove(*H2,KS)
s.save('/home/user/sky-book/art/florida-islam-2.svg')
