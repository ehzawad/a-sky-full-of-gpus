import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('northwestern-liu-2','berry-ice',title='One noodle chopped by a ruler, the same noodle cut into words',desc='Seen from the street, the lit counter of a noodle shop at night. Two long flat noodles lie side by side, printed with the same nineteen DNA letters in the same order. In front, a steel ruler carries blades and chops its noodle every six letters: ACAATA, ATAATA, ATAACG, G. Behind it, Chip, a small yellow GPU character in a striped headband, cuts the other noodle with a kitchen knife into A, CAA, TAATAATAATAA and CGG. A menu board says 4,096 words and has those four pieces checked. A cook lifts noodles from a steaming pot beside a lucky cat and paper lanterns.')
c=s.c; INK=c.ink; cos,sin,pi=math.cos,math.sin,math.pi
COL={'A':'#1fd1a0','C':'#47b5ff','G':'#ffc93c','T':'#ff5c8a'}          # the same colors as the cabins on the page before
def sm(pts,close=False):
    n=len(pts); g=lambda i: pts[i%n] if close else pts[max(0,min(n-1,i))]; d=f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if close else n-1):
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        d+=f'C{f1(p1[0]+(p2[0]-p0[0])/6)} {f1(p1[1]+(p2[1]-p0[1])/6)} {f1(p2[0]-(p3[0]-p1[0])/6)} {f1(p2[1]-(p3[1]-p1[1])/6)} {f1(p2[0])} {f1(p2[1])}'
    return d+('Z' if close else '')
def glow(x,y,r,col,op=.6):
    i=s._id('w'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset=".45" stop-color="{col}" stop-opacity="{op*.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); s.circle(x,y,r,f'url(#{i})')

# ================================================================== back wall with a wave pattern
s.rect(-2,-2,1604,520,s.grad('#2f1b86','#4a2cb2','#7a3fc0')); d=''
for j in range(12):
    for i in range(20):
        x,y=i*84+(42 if j%2 else 0),40+j*42
        for r in (40,27,14): d+=f'M{x-r} {y}a{r} {r} 0 0 1 {2*r} 0'
s.path(d,'none','#5836c0',4)

# ================================================================== round window with the moon and the street
WX,WY,WR=1022,292,218
s.circle(WX+8,WY+14,WR+24,NIGHT,opacity=.3); s.circle(WX,WY,WR+24,'#e89455'); s.path(f'M{WX+WR*.72} {WY-WR*.84}A{WR+24} {WR+24} 0 0 1 {WX-WR*.5} {WY+WR*1.0}A{WR*1.4} {WR*1.4} 0 0 0 {WX+WR*.72} {WY-WR*.84}Z','#b9633a')
s.circle(WX,WY,WR,s.grad('#120a3e','#27157c','#4d32d6')); cp=s.clip(f'<circle cx="{WX}" cy="{WY}" r="{WR}"/>'); s.raw(f'<g clip-path="{cp}">')
glow(1124,146,120,'#fff3c9',.5); s.moon(1124,146,42); r=random.Random(5)
for k in range(44):
    x,y,z=r.uniform(WX-WR,WX+WR),r.uniform(WY-WR,WY+60),r.uniform(1.8,3.6)
    if not(x>1130 and y>196) and math.hypot(x-1124,y-146)>54: s.circle(x,y,z,'#ffffff',opacity=.9)
for x,w,h,q in ((800,70,120,'#3a2496'),(850,60,84,'#4a30b0'),(1164,60,150,'#3a2496'),(1210,60,100,'#4a30b0')):
    s.rect(x,506-h,w,h,q); [s.rect(x+10+i*20,506-h+14+j*24,10,13,'#ffd76b' if (i*3+j*5+x)%4 else '#6a4fd0',r=2) for i in range(3 if w>60 else 2) for j in range(int(h/26))]
s.raw('</g>')

# ================================================================== lanterns
def lantern(x,y,r,q,cord=0):
    s.line(x,cord,x,y-r*.9,INK,5); glow(x,y,r*3.1,lighten(q,.35),.5)
    s.rect(x-r*.42,y-r*1.0,r*.84,r*.22,INK,r=5); s.rect(x-r*.42,y+r*.78,r*.84,r*.22,INK,r=5)
    s.path(f'M{f1(x-r*.42)} {f1(y-r*.82)}C{f1(x-r*1.42)} {f1(y-r*.62)} {f1(x-r*1.42)} {f1(y+r*.62)} {f1(x-r*.42)} {f1(y+r*.82)}H{f1(x+r*.42)}C{f1(x+r*1.42)} {f1(y+r*.62)} {f1(x+r*1.42)} {f1(y-r*.62)} {f1(x+r*.42)} {f1(y-r*.82)}Z',q)
    s.ellipse(x-r*.12,y-r*.05,r*.62,r*.56,lighten(q,.42)); s.ellipse(x-r*.16,y-r*.1,r*.34,r*.32,lighten(q,.75))
    for v,w in ((-.56,.92),(-.28,1.09),(0,1.14),(.28,1.09),(.56,.92)): s.path(f'M{f1(x-r*w)} {f1(y+v*r)}Q{f1(x)} {f1(y+v*r+r*.16)} {f1(x+r*w)} {f1(y+v*r)}',stroke=darken(q,.22),sw=max(3,r*.05))
    s.line(x,y+r,x,y+r*1.32,INK,4); s.path(f'M{f1(x-r*.09)} {f1(y+r*1.3)}h{f1(r*.18)}l{f1(r*.05)} {f1(r*.36)}h{f1(-r*.28)}Z','#ff5c8a')
lantern(622,212,64,'#ff9a4a'); lantern(748,166,42,'#ffc93c'); lantern(1356,190,56,'#ff6f91')

# ================================================================== noodles: a printed ribbon with a wavy edge
CW,NH=68,104
def noodle(x,y,word,rot=0,cw=CW,nh=NH,size=66,shadow=True,text=True):
    """piece of noodle, x = left end, y = center line; the letters are one text with a place for every letter"""
    n=len(word); L=n*cw; k=cw/72; h=nh/2; m=2*n; a=7*k; st=L/m
    top=f'M0 {f1(-h)}'+''.join(f'q{f1(st/2)} {f1(-a if j%2==0 else a)} {f1(st)} 0' for j in range(m)); bot=f'V{f1(h)}'+''.join(f'q{f1(-st/2)} {f1(a if j%2==0 else -a)} {f1(-st)} 0' for j in range(m))+'Z'
    with s.at(x+L/2,y,1,rot):
        s.raw(f'<g transform="translate({f1(-L/2)} 0)">')
        if shadow: s.raw(f'<g transform="translate({f1(8*k)} {f1(18*k)})" opacity=".32">'); s.path(top+bot,NIGHT); s.raw('</g>')
        s.raw(f'<g transform="translate(0 {f1(11*k)})">'); s.path(top+bot,'#d9a965'); s.raw('</g>'); s.path(f'M{f1(L)} {f1(-h)}l{f1(7*k)} {f1(9*k)}V{f1(h+14*k)}L{f1(L)} {f1(h+10*k)}Z','#c48f4c'); s.path(top+bot,'#fff1cc')
        for j,ch in enumerate(word):
            q=COL[ch]; w=cw-7*k; X0=j*cw+3.5*k; H=nh-26*k
            s.rect(X0,-H/2,w,H,q,r=13*k); s.path(f'M{f1(X0+w)} {f1(-H*.18)}V{f1(H/2-13*k)}a{f1(13*k)} {f1(13*k)} 0 0 1 {f1(-13*k)} {f1(13*k)}H{f1(X0+w*.3)}Q{f1(X0+w*.86)} {f1(H*.34)} {f1(X0+w)} {f1(-H*.18)}Z',darken(q,.13))
        if text: s.raw(f'<text x="{" ".join(f1(j*cw+cw/2) for j in range(n))}" y="{f1(size*.345)}" font-family="{DISPLAY}" font-size="{f1(size)}" font-weight="900" text-anchor="middle" fill="{INK}">{word}</text>')
        s.raw('</g>')

# ================================================================== the menu: a few of the words, and many more below
s.rect(52,118,456,400,NIGHT,r=16,opacity=.35); s.rect(42,104,456,420,'#e89455',r=16); s.rect(480,112,18,400,'#b9633a',r=8); s.rect(58,120,424,400,'#1c1050',r=8); s.path('M72 200V134H190',stroke='#4a35a8',sw=6)
s.label(270,160,'Menu: 4,096 words',size=44,color='#ffd76b',weight=800)
def tick(x,y): s.circle(x,y,13,'#ffffff'); s.circle(x,y,11,'#e0336f'); s.path(f'M{x-5} {y}l4 4.500l7 -8.500',stroke='#ffffff',sw=4)
x=78; TK=[]
for w in ('A','TA','CAA','CGG'): noodle(x,228,w,0,32,48,32,False); TK.append(x+len(w)*32); x+=len(w)*32+32
noodle(78,292,'TAATAATAATAA',0,32,48,32,False)
for q in (TK[0],TK[2],TK[3]): tick(q+2,205)
tick(464,269)
r=random.Random(12)
for y in (346,386,426,466):
    x=84
    while x<430:
        n=r.choice((2,3,4,5,6,8)); n=min(n,int((456-x)/20)); 
        if n<2: break
        w=''.join(r.choice('ACGT') for _ in range(n)); noodle(x,y,w,0,20,30,20,False,False); x+=n*20+18

# ================================================================== behind the counter: cook, pot, cat, bowls
SKN,SKD='#a9683f','#8a5030'
with s.at(1506,344,1.16):                     # the cook
    s.circle(4,-152,27,'#2a1838'); s.ellipse(0,-86,56,58,'#2a1838')
    s.path('M-104 170C-104 70 -96 26 -62 12C-40 4 -24 0 0 0S40 4 62 12C96 26 104 70 104 170Z','#19c9b5'); s.path('M40 4C54 8 58 10 62 12C96 26 104 70 104 170H56C70 110 66 50 40 4Z','#11938c')
    s.path('M-17 -34H17V6Q0 22 -17 6Z',SKD); s.path('M-36 5L-2 88L10 88L38 5L20 0L2 46L-18 0Z','#ff5c8a'); s.path('M38 5L10 88H2L20 0Z','#d93f70')
    for sx in (-1,1): s.circle(sx*46,-74,10,SKD); s.circle(sx*47,-60,5,'#ffc93c')
    s.ellipse(0,-78,46,51,SKN); s.path('M30 -116C44 -104 47 -90 46 -76C45 -46 24 -27 0 -27C-8 -27 -14 -29 -20 -32C24 -36 40 -76 30 -116Z',SKD)
    s.path('M-47 -84C-50 -130 -22 -138 6 -136C36 -134 50 -114 47 -84C40 -98 26 -110 8 -112C-10 -108 -34 -98 -47 -84Z','#2a1838')
    s.path('M-52 -106Q0 -136 52 -106L50 -88Q0 -116 -50 -88Z','#ffc93c'); [s.circle(q,-103-7*(1-(q/50)**2),3.500,'#ffffff') for q in (-36,-18,0,18,36)]
    for sx in (-1,1): s.circle(sx*18-6,-72,6,NIGHT); s.circle(sx*18-8,-74.500,2.100,'#ffffff')
    s.path('M-34 -86q8 -7 17 -2M8 -88q9 -5 17 2',stroke='#2a1838',sw=4.500); s.path('M-9 -60q5 5 10 0',stroke=SKD,sw=4); s.path('M-22 -50Q-6 -32 12 -50Z','#7a1f3f'); s.path('M-18 -50H8Q-5 -43 -18 -50Z','#ffffff'); s.ellipse(-33,-57,7,5,'#ff7d8f',opacity=.7); s.ellipse(24,-57,7,5,'#ff7d8f',opacity=.7)
PX=1386
s.path(f'M{PX-104} 432a22 22 0 0 0 0 44M{PX+104} 432a22 22 0 0 1 0 44',stroke='#1f3fb0',sw=13)
s.path(f'M{PX-98} 410H{PX+98}V560H{PX-98}Z','#3f6df2'); s.path(f'M{PX+40} 410H{PX+98}V560H{PX+40}Z','#2a4fc8'); s.line(PX-80,436,PX-80,490,'#8fb0ff',9)
s.ellipse(PX,410,102,20,'#e9edff'); s.ellipse(PX,411,90,14,'#ffb35c')
s.path(f'M{PX-52} 409C{PX-46} 399 {PX+42} 399 {PX+48} 409',stroke='#ffd9a0',sw=3.500)      # the far half of the ripple
for k in range(7):                            # noodles lifted with long chopsticks
    x=PX-34+k*11; s.path(f'M{x} 306C{x-7} 334 {x+8} 358 {x-1} 411',stroke='#fff1cc' if k%2 else '#f2d392',sw=8.500)
s.ellipse(PX-2,416,50,9,'#ffb35c'); s.path(f'M{PX-52} 409C{PX-46} 423 {PX+42} 423 {PX+48} 409',stroke='#ffd9a0',sw=3.500)      # they dip into the broth: the near half of the ripple
s.path(f'M{PX-38} 306a5 6 0 0 1 9 -9H{PX+28}a5 6 0 0 1 9 9Z','#fff1cc')
s.line(PX-62,300,PX+92,322,'#8a4630',8); s.line(PX-62,314,PX+92,330,'#c9713f',8)
s.path('M1534 436C1510 416 1494 380 1482 340',stroke=SKN,sw=23); s.path('M1568 356C1596 368 1612 408 1604 446C1590 474 1546 470 1522 446L1546 414C1552 420 1560 418 1562 408C1562 390 1558 372 1568 356Z','#0f8a84'); s.path('M1522 446L1546 414L1553 419L1531 453Z','#ff5c8a'); s.circle(1478,330,17,SKN); s.path('M1464 322q-10 4 -8 12M1466 334q-8 4 -5 11',stroke=SKD,sw=5)
# lucky cat
with s.at(576,502,.98):
    s.ellipse(0,0,62,10,NIGHT,opacity=.25); s.path('M-46 2C-60 -30 -50 -72 -30 -84H30C50 -72 60 -30 46 2Z','#ffffff'); s.path('M30 -84C50 -72 60 -30 46 2H14C36 -24 38 -60 16 -84Z','#d8cdf7')
    s.path('M-52 -140L-46 -176L-18 -158ZM52 -140L46 -176L18 -158Z','#ffffff'); s.path('M-44 -148L-41 -166L-27 -156ZM44 -148L41 -166L27 -156Z','#ff8fb3'); s.ellipse(0,-118,56,46,'#ffffff'); s.path('M34 -154C50 -146 56 -132 56 -118C56 -92 30 -72 0 -72C-8 -72 -16 -73 -22 -76C24 -78 46 -112 34 -154Z','#d8cdf7')
    s.path('M-32 -120q9 -11 18 0M14 -120q9 -11 18 0',stroke=NIGHT,sw=5.500); s.path('M-9 -106q4 6 9 0q5 6 9 0',stroke=NIGHT,sw=4.500); s.path('M-5 -112h10l-5 5Z','#ff5c8a'); s.ellipse(-34,-104,8,5.500,'#ff9fb8'); s.ellipse(34,-104,8,5.500,'#ff9fb8')
    s.path('M-36 -76Q0 -58 36 -76L35 -64Q0 -46 -35 -64Z','#ff5c8a'); s.circle(0,-54,10,'#ffc93c'); s.circle(0,-52,3,'#8a5a1c')
    s.path('M44 -70C70 -80 74 -110 68 -138',stroke='#e9e2fb',sw=26); s.circle(67,-144,18,'#ffffff'); s.path('M59 -150v8M67 -153v8M75 -150v8',stroke='#ff8fb3',sw=4)
    s.ellipse(-4,-22,25,21,'#e0a52a'); s.ellipse(-6,-24,24,20,'#ffc93c'); s.path('M-6 -37L-2 -28L8 -27L1 -20L3 -11L-6 -16L-15 -11L-13 -20L-20 -27L-10 -28Z','#fff1cc')
# a stack of bowls and a cup of chopsticks
def bowl(x,y,w,q):
    h=w*.36; s.path(f'M{x-w/2} {y-h}H{x+w/2}C{x+w*.46} {y-h*.3} {x+w*.26} {y} {x+w*.18} {y}H{x-w*.18}C{x-w*.26} {y} {x-w*.46} {y-h*.3} {x-w/2} {y-h}Z',q); s.path(f'M{x+w*.18} {y-h}H{x+w/2}C{x+w*.46} {y-h*.3} {x+w*.26} {y} {x+w*.18} {y}H{x}C{x+w*.16} {y-h*.2} {x+w*.2} {y-h*.6} {x+w*.18} {y-h}Z',darken(q,.2)); s.rect(x-w/2-3,y-h-5,w+6,11,lighten(q,.55),r=5)
for j,q in enumerate(('#ff5c8a','#f7f2ff','#47b5ff','#ffc93c')): bowl(722,502-j*25,108,q)
s.line(786,418,776,500,'#ff8fb3',7); s.line(806,410,794,500,'#ffc93c',7); s.line(822,420,802,500,'#ff8fb3',7); s.path('M766 452H820L814 510H772Z','#19c9b5'); s.path('M800 452H820L814 510H796Z','#11938c')

# ================================================================== Chip behind the counter
X,Y,Z,RT=1026,368,304,5; K=Z/200; YL='#ffc93c'; a_=math.radians(RT)
def loc(u,v): return (X+K*(u*cos(a_)-v*sin(a_)),Y+K*(u*sin(a_)+v*cos(a_)))
s.chip(X,Y,Z,pose='stand',mood='joy',color=YL,arms=False,look=(5,5),shadow=False,rotate=RT)
with s.at(X,Y,K,RT):                          # striped headband with a knot
    band='M-76 -99Q0 -91 76 -99L101 -70Q0 -58 -101 -70Z'; cb=s.clip(f'<path d="{band}"/>'); s.path('M96 -82C120 -100 146 -96 150 -76C134 -80 118 -76 104 -72ZM98 -78C122 -76 136 -58 130 -38C120 -54 108 -62 96 -68Z','#ffffff'); s.path('M116 -92l14 6M122 -66l8 10',stroke='#ff5c8a',sw=7)
    s.path(band,'#ffffff'); s.raw(f'<g clip-path="{cb}">'); [s.path(f'M{v} -104L{v-16} -54',stroke='#ff5c8a',sw=11) for v in range(-100,130,30)]; s.raw('</g>'); s.ellipse(99,-79,11,14,'#ff5c8a')

for d,o in (('M1330 392C1296 352 1338 322 1312 280C1290 244 1322 214 1306 176C1346 206 1326 240 1348 276C1372 318 1340 348 1364 390Z',.30),('M1430 388C1462 346 1424 312 1446 268C1462 232 1436 206 1450 160C1410 196 1432 232 1412 268C1390 310 1422 346 1398 388Z',.24)): s.path(d,'#ffffff',opacity=o)
# ================================================================== the street-side curtain
s.rect(-2,-2,1604,22,'#8c2566')
for k in range(9):
    x=-60+k*192; q='#ff5c8a' if k%2 else '#ff4a7d'
    s.path(f'M{x+4} 14H{x+188}V80C{x+150} 92 {x+110} 74 {x+70} 86C{x+44} 92 {x+22} 88 {x+4} 82Z',q); s.path(f'M{x+150} 14H{x+188}V80C{x+176} 84 {x+164} 85 {x+152} 84.500Z','#d93f70'); s.path(f'M{x+40} 14C{x+34} 40 {x+44} 60 {x+38} 88',stroke='#ff86a8',sw=6)
    q=lambda u,sg: (x+58+76*u,49+sg*17*sin(2*pi*1.5*u))
    for u in (.09,.17,.25,.42,.5,.58,.75,.83,.91): s.line(*q(u,1),*q(u,-1),'#ffd3e2',4)
    for sg in (1,-1): s.path(sm([q(j/18,sg) for j in range(19)]),stroke='#ffffff',sw=6)
s.rect(-2,8,1604,12,'#f4b26e'); s.rect(-2,16,1604,5,'#b9693c')

# ================================================================== the counter
CY=498
s.rect(-2,CY,1604,504,s.grad('#b93a7e','#96296c','#7d2060')); s.rect(-2,CY,1604,9,'#ee74aa')

# ------------------------------------------------------------------ Chip's noodle on a wooden board
s.rect(36,560,1546,126,NIGHT,r=18,opacity=.3); s.path('M28 624H1572V656Q1572 674 1554 674H46Q28 674 28 656Z','#9c5230'); s.path('M66 505H1534Q1550 505 1552 519L1572 622Q1574 636 1560 636H40Q26 636 28 622L48 519Q50 505 66 505Z',s.grad('#e9a05e','#fcc385','#ffd096','#f8bb7c','#e9a05e',angle=0)); s.path('M64 508H1536',stroke='#ffe0b0',sw=5)
G1=[]; x=93
for w,ro,dy,g in (('A',-3,2,34),('CAA',1,0,34),('TAATAATAATAA',0,0,56),('CGG',1.6,1,0)): noodle(x,562+dy,w,ro); x+=len(w)*CW; G1.append(x+g/2); x+=g
for x,y,z in ((66,536,9),(76,562,8),(56,586,10),(70,614,8),(1532,532,9),(1546,558,10),(1534,586,8),(1552,612,9)): s.circle(x+2,y+3,z,NIGHT,opacity=.2); s.circle(x,y,z,'#2fc27a'); s.circle(x,y,z*.62,'#d6ffb8'); s.circle(x,y,z*.3,'#7fdc7a')
for q in (666,1016): s.poly([(q-11,663),(q+11,663),(q,646)],'#ffd76b')
s.label(841,655,'Common words',size=40,color='#ffffff',weight=800)

# ------------------------------------------------------------------ the machine: a steel ruler that carries blades
ST,SM,SD='#e3e8ff','#b6c0f6','#5f6ac0'; TR='#8d99e2'
s.rect(20,786,1560,160,NIGHT,r=14,opacity=.35); s.rect(14,776,1572,164,TR,r=14); s.rect(14,776,1572,10,'#c5ccf8',r=5); [s.poly([(x,786),(x+w,786),(x+w-70,918),(x-70,918)],'#a3aeee') for x,w in ((250,60),(330,18),(760,90),(1130,40),(1190,14),(1500,50))]
s.rect(14,918,1572,28,SD,r=8); [s.circle(40+k*152,932,6,'#c9d0fb') for k in range(11)]
G2=[]; x=97
for w,g in (('ACAATA',38),('ATAATA',38),('ATAACG',38),('G',0)): noodle(x,847,w); x+=len(w)*CW; G2.append(x+g/2); x+=g
for g in G2[:3]:
    with s.at(g,744):
        s.path('M-34 0H34V34L16 56V152L0 170L-16 152V56L-34 34Z','#f1f4ff'); s.path('M0 0H34V34L16 56V152L0 170Z',SM); s.circle(-16,18,6,SD); s.circle(16,18,6,'#4a55a8'); s.path('M-9 60V140',stroke='#ffffff',sw=4)
s.rect(72,706,1456,90,'#2b1787',r=8,opacity=.34); s.poly([(78,680),(1522,680),(1534,690),(66,690)],'#ffffff'); s.rect(66,688,1468,62,ST,r=6)
x=97
for i,(n,g) in enumerate(((6,38),(6,38),(6,38),(1,0))):
    for j in range(n+1): s.line(x+j*CW,748,x+j*CW,748-(9 if 0<j<n else 22),INK,5)
    x+=n*CW+g
s.label(301,711,'Every six letters',size=40,weight=800)
for q in (134,468): s.poly([(q-11,703),(q+11,703),(q,720)],'#e0336f')
for sx in (0,1):                              # housings with gears
    x=6 if not sx else 1530
    s.rect(x,664,64,286,'#5b3df0',r=12); s.rect(x+42,664,22,286,'#3f27bd',r=10); s.rect(x+8,672,8,120,'#8f7dff',r=4)
s.gear(36,724,60,c.d,10); s.circle(36,724,9,INK); s.gear(1566,724,60,c.d,10); s.circle(1566,724,9,INK); s.gear(30,840,44,'#ffc93c',8); s.gear(1572,840,44,'#ffc93c',8)

# ------------------------------------------------------------------ counter front
s.rect(-2,966,1604,38,'#0f9d94'); d=''
for i in range(41):
    for r_ in (19,11): d+=f'M{i*40-r_} 1000a{r_} {r_} 0 0 1 {2*r_} 0'
s.path(d,'none','#7ff0dd',4); s.rect(-2,948,1604,20,'#f4b26e'); s.rect(-2,948,1604,6,'#ffd9a3'); s.rect(-2,966,1604,6,'#0b6f73')

# ================================================================== Chip's hands: one steadies the noodle, one cuts
HL,HR=(884,495),(1296,420)
s.arm(*loc(-93,22),832,470,*HL,Z,YL); s.glove(*HL,Z)
with s.at(G1[2]-2,614,.94,5):                   # kitchen knife, point down in the gap
    s.path('M-20 -196H22V-70C20 -40 8 -14 -2 4C-14 -30 -20 -70 -20 -110Z','#f4f6ff'); s.path('M6 -196H22V-70C20 -40 8 -14 -2 4C6 -40 8 -120 6 -196Z',SM); s.rect(-24,-206,50,14,SD,r=4); s.rect(-17,-288,36,86,'#ff5c8a',r=12); s.rect(4,-288,15,86,'#c93f72',r=7); s.circle(1,-270,4,'#ffffff'); s.circle(1,-222,4,'#ffffff')
s.arm(*loc(93,16),1206,482,*HR,Z,YL); s.glove(*HR,Z)
s.save('/home/user/sky-book/art/northwestern-liu-2.svg')
