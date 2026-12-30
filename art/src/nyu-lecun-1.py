import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('nyu-lecun-1','violet-gold',title='One wrong answer, handed back to the whole team',
  desc='In a bank vault, a giant mint check shows the handwritten amount $42.95. On three piles of gold coins stand a helper with big scissors who has cut through the 4, Chip with a small square reading window, and a helper who holds up a card with the wrong amount, $412.95. An orange ribbon starts at the wrong 1 on the card and runs back through the hands of all three.')
c=s.c; INK=c.ink; cos,sin,rad=math.cos,math.sin,math.radians
ERR,ERRd,ERRl='#ff5a1f','#e2450f','#ffa36b'                    # orange is used for one thing only: the mistake
G0,G1,G2,G3='#fff0b0','#ffd047','#f0a51a','#b06d0c'            # gold, light to dark
def inside(shape,*draw):
    """paths (d, fill) clipped to a shape, so that shading never leaves it"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d in draw: s.path(d[0],d[1],**(d[2] if len(d)>2 else {}))
    s.raw('</g>')
def ln(d,col,sw,**k): return s.path(d,stroke=col,sw=sw,**k)
def glow(x,y,rx,ry,col,o):
    """soft light: a gradient that fades out, no blur"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o*.55:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); s.ellipse(x,y,rx,ry,f'url(#{i})')

# ================================================================== the vault: wall of deposit boxes, round door, floor
FL=806                                                         # where wall meets floor
s.rect(-2,-2,1604,FL+4,s.grad('#3b127c','#54219a','#7a37c4'))
R=random.Random(5)
def boxes(x0,x1,y0,y1,w=100,h=74):
    for j in range(int((y1-y0)/h)+1):
        for i in range(int((x1-x0)/w)+1):
            x,y=x0+i*w,y0+j*h; q=R.choice(['#642aa8','#6c30b2','#5d27a0','#7336bb'])
            s.rect(x+4,y+4,w-8,h-8,darken(q,.3),r=8); s.rect(x+4,y+4,w-12,h-13,q,r=7); s.path(f'M{f1(x+11)} {f1(y+h*.5)}V{f1(y+12)}H{f1(x+w*.5)}',stroke=lighten(q,.2),sw=4)
            s.rect(x+17,y+h*.5-3,28,8,lighten(q,.3),r=3); s.circle(x+w-26,y+h*.47,7,'#d79a2a'); s.rect(x+w-27.5,y+h*.45-1,3,7,'#6b3c0a',r=1.5)
boxes(1310,1610,-30,FL-30); boxes(300,1316,-26,20); boxes(-60,320,620,FL-20)
glow(1450,230,330,300,'#e58bff',.62)

DX,DY,DR=126,306,276                                           # the door
s.circle(DX+12,DY+18,DR+44,'#1f0745',opacity=.45); s.circle(DX,DY,DR+44,'#2c0c5c'); s.circle(DX,DY,DR+34,'#4a1d8c')
for k in range(14):                                            # locking bolts
    with s.at(DX+(DR+6)*cos(rad(k*360/14+8)),DY+(DR+6)*sin(rad(k*360/14+8)),1,k*360/14+8): s.rect(-20,-20,50,40,G3,r=8); s.rect(-20,-20,50,32,G1,r=8); s.rect(-14,-15,38,7,G0,r=3.5)
def ring(r,col,dk=None,lt=None):
    s.circle(DX,DY,r,col)
    if dk: a=rad(-38); b=rad(142); s.path(f'M{f1(DX+r*cos(a))} {f1(DY+r*sin(a))}A{r} {r} 0 0 1 {f1(DX+r*cos(b))} {f1(DY+r*sin(b))}A{r*1.25} {r*1.25} 0 0 0 {f1(DX+r*cos(a))} {f1(DY+r*sin(a))}Z',dk)
    if lt: a=rad(188); b=rad(262); q=r-9; s.path(f'M{f1(DX+q*cos(a))} {f1(DY+q*sin(a))}A{q} {q} 0 0 1 {f1(DX+q*cos(b))} {f1(DY+q*sin(b))}',stroke=lt,sw=9)
ring(DR,'#a996ea','#8470cc','#e6deff'); ring(DR-46,'#7a63c6','#6550b0'); ring(DR-56,'#c6b8fa','#a593e6','#ffffff'); ring(DR-112,'#8f7ad8','#7a64c4'); ring(DR-122,'#b5a5f2','#9785dc')
for k in range(16): a=rad(k*22.5+5); x,y=DX+(DR-23)*cos(a),DY+(DR-23)*sin(a); s.circle(x+2,y+3,9,'#5f4aa8'); s.circle(x,y,9,'#d9ceff'); s.circle(x-2.5,y-3,3,'#ffffff')
for k in range(5):                                             # gold wheel
    a=rad(k*72-90+10); x,y=DX+158*cos(a),DY+158*sin(a); s.line(DX+4,DY+7,x+4,y+7,'#7a64c4',20); s.line(DX,DY,x,y,G3,21); s.line(DX-2,DY-2,x-2,y-2,G1,14); s.circle(x+4,y+7,22,'#7a64c4'); s.circle(x,y,22,G3); s.circle(x-2,y-2.5,19,G1); s.circle(x-8,y-9,6,G0)
s.circle(DX+4,DY+7,98,'none',stroke='#7a64c4',sw=24); s.circle(DX,DY,98,'none',stroke=G3,sw=25); s.circle(DX-1.5,DY-2,98,'none',stroke=G1,sw=18); s.path(f'M{DX-103} {DY-14}A104 104 0 0 1 {DX-20} {DY-102}',stroke=G0,sw=7)
s.circle(DX+3,DY+5,40,'#7a64c4'); s.circle(DX,DY,40,G3); s.circle(DX-2,DY-3,36,G1); s.circle(DX-2,DY-3,21,G2); s.path(f'M{DX-25} {DY-14}a26 26 0 0 1 16 -17',stroke=G0,sw=7)

s.rect(-2,FL,1604,198,s.grad('#9a55dc','#7d3dc4'))              # floor tiles run to a point behind the check
VX,VY=800,330
rows=[FL,832,868,918,1006]
for j,(a,b) in enumerate(zip(rows,rows[1:])):
    for i in range(-14,15):
        if (i+j)%2==0:
            p=lambda i,y:(VX+i*118*(y-VY)/(FL-VY),y); s.poly([p(i,a),p(i+1,a),p(i+1,b),p(i,b)],'#6d31b0')
s.rect(-2,FL-20,1604,22,'#a06be0'); s.rect(-2,FL-20,1604,6,'#c9a4f7'); s.rect(-2,FL,1604,7,'#54219a')

# ================================================================== the check
KX,KY,KW,KH=288,34,1034,782
M0,M1,M2,M3='#d5fbf1','#b4f1e3','#7fdccb','#2bb8a6'
s.path(f'M{KX+20} {KY+22}H{KX+KW+22}V{KY+KH+8}H{KX+20}Z','#1f0745',opacity=.38)
KD=f'M{KX+64} {KY}H{KX+KW}V{KY+KH}H{KX}V{KY+64}Z'
s.path(KD,s.grad(M0,M1,angle=60)); cp=s.clip(f'<path d="{KD}"/>'); s.raw(f'<g clip-path="{cp}">')
for k in range(9):                                             # the lacy circles that banks print on checks
    r=70+k*44; d=''
    for ph in (0,.5):
        pts=[(KX+KW*.5+(r+9*cos(2*math.pi*(24*t/240+ph)))*cos(2*math.pi*t/240),600+(r+9*cos(2*math.pi*(24*t/240+ph)))*sin(2*math.pi*t/240)) for t in range(240)]; d+='M'+'L'.join(f'{x:.0f} {y:.0f}' for x,y in pts)+'Z'
    s.path(d,stroke='#a3eadc',sw=3.5)
def wave(y0,h,ph,col):
    d=f'M{KX-10} {y0}'; w=46
    for i in range(int((KW+40)/w)): q=y0+(h if (i+ph)%2 else -h); x=KX-10+i*w; d+=f'C{x+w*.36:.0f} {q} {x+w*.64:.0f} {q} {x+w} {y0}'
    s.path(d,stroke=col,sw=5)
for y0 in (KY+22,KY+KH-24): wave(y0,22,0,M3); wave(y0,22,1,'#5fd0be')
s.raw('</g>')
s.path(f'M{KX+66} {KY+42}H{KX+KW-18}V{KY+KH-46}H{KX+18}V{KY+90}',stroke='#5fd0be',sw=5)
s.poly([(KX+64,KY),(KX+70,KY+72),(KX,KY+64)],'#1f0745',opacity=.16); s.poly([(KX+64,KY),(KX+60,KY+62),(KX,KY+64)],'#6fd3c2')     # folded corner
ln('M1004 634H1232',M3,6); ln('M1016 606C1030 560 1050 520 1056 548C1060 574 1036 616 1052 610C1072 600 1078 572 1088 572C1096 574 1082 604 1096 602C1110 598 1112 574 1124 576C1134 580 1118 604 1132 602C1150 598 1168 540 1176 552C1180 570 1150 606 1172 600C1190 594 1206 584 1224 582','#8a4bea',7)     # signature
# the amount box with the ink: $42.95, as in the paper
BX,BY,BW,BH=334,92,956,320
CUT=lambda y: 604+(404-y)*.079                                  # the slanted cut through the 4
for dx,dy,col,o in ((6,11,'#2a9d8f',.5),(0,0,M3,None)): s.rect(BX+dx,BY+dy,BW,BH,col,r=16,opacity=o)
s.rect(BX+9,BY+9,BW-18,BH-18,'#fffaf0',r=9)
for x in (478,690,864,1078): s.line(x,BY+24,x,BY+BH-24,'#c3a6ee',7,dash='15 15')          # other places where the machine could cut
wx,wy,ww=952,238,108                                             # Chip's window over the side of the 9: smaller than the digit, so the 9 stays easy to read. Its glass is painted first, so the ink stays dark
s.rect(wx-ww/2,wy-ww/2,ww,ww,'#ffd3e2',r=10)
W=33
ln('M441 208C435 176 383 171 380 211C378 254 447 249 446 298C444 343 387 345 373 309',INK,27); ln('M411 152V368',INK,19)
lc=s.clip(f'<path d="M340 90L{CUT(90)-6:.1f} 90L{CUT(410)-6:.1f} 410L340 410Z"/>'); s.raw(f'<g clip-path="{lc}">'); ln('M540 156C530 212 518 250 502 292Q560 304 660 286',INK,W); s.raw('</g>')
ln('M656 154C654 226 648 292 638 378',ERR,W); ln('M650 158C648 216 645 262 640 306',ERRl,7)
ln('M721 212C733 142 836 142 836 214C836 280 767 322 721 378Q751 356 782 370T834 368',INK,W)
s.circle(897,370,20,INK)
ln('M1046 210C1020 156 946 176 948 232C952 286 1022 286 1046 234',INK,W); ln('M1048 192C1054 258 1044 322 1016 378',INK,W)
ln('M1220 174L1136 180L1126 258C1174 234 1236 258 1230 316C1222 380 1148 386 1110 354',INK,W)

# ================================================================== three piles of gold coins to stand on, and the rest of the treasure
TOP=812
def pile(cx,w,n,seed,text,num):
    r=random.Random(seed); ry=w*.13; th=29; xs=[cx+r.uniform(-7,7) for _ in range(n)]; xs[0]=cx
    for k in range(n-1,-1,-1):
        x,y=xs[k],TOP+k*th; g=s.grad(G1,'#ffdc6e',G2,'#cf8413',angle=0)
        s.path(f'M{f1(x-w/2)} {f1(y)}V{f1(y+th)}A{f1(w/2)} {f1(ry)} 0 0 0 {f1(x+w/2)} {f1(y+th)}V{f1(y)}Z',g)
        d=''
        for q in range(1,26): a=math.pi*q/26; px,py=x-w/2*cos(a),y+ry*sin(a); d+=f'M{f1(px)} {f1(py+7)}V{f1(py+th-5)}'
        s.path(d,stroke='#c07c10',sw=3.5,opacity=.75); s.path(f'M{f1(x-w/2)} {f1(y+th)}A{f1(w/2)} {f1(ry)} 0 0 0 {f1(x+w/2)} {f1(y+th)}',stroke='#8f5408',sw=4)
        s.ellipse(x,y,w/2,ry,G1); s.ellipse(x,y+1.5,w/2-14,ry-5,G2); s.ellipse(x,y+3,w/2-17,ry-6.5,'#ffc233')
        s.path(f'M{f1(x-w/2+5)} {f1(y-4)}A{f1(w/2)} {f1(ry)} 0 0 1 {f1(x+w*.1)} {f1(y-ry+3)}',stroke=G0,sw=5)
    s.ellipse(cx+4,TOP+4,w*.36,ry*.62,'#a5640a',opacity=.45)
    tw_=text_w(text,44,800); pw=tw_+108; y=TOP+n*th*.5+ry*.92
    s.rect(cx-pw/2+5,y-33+8,pw,66,'#5e3405',r=33,opacity=.5); s.rect(cx-pw/2,y-33,pw,66,G0,r=33); s.rect(cx-pw/2+5,y-28,pw-10,56,'#3f1580',r=28)
    s.circle(cx-pw/2+33,y,23,G1); s.label(cx-pw/2+33,y,num,size=36,weight=900,color=INK); s.label(cx-pw/2+72+tw_/2,y,text,size=44,weight=800,color='#ffffff')
def coin(x,y,k=1,rot=0,flat=True):
    with s.at(x,y,k,rot):
        if flat: s.ellipse(5,14,38,12,'#2a0b4d',opacity=.35); s.path('M-36 0V9A36 13 0 0 0 36 9V0Z',G3); s.path('M-36 0V7A36 13 0 0 0 20 17V9Z',G2); s.ellipse(0,0,36,13,G1); s.ellipse(0,1,25,8,G2); s.ellipse(0,1.8,23,6.6,'#ffc233'); s.path('M-31 -4A36 13 0 0 1 2 -11',stroke=G0,sw=3.5)
        else: s.ellipse(5,1,30,35,G3); s.ellipse(0,0,30,35,G1); s.ellipse(0,0,21,25,G2); s.ellipse(1,1,19,23,'#ffc233'); s.path('M-23 -12A30 35 0 0 1 -3 -30',stroke=G0,sw=5)
def bar(x,y,k=1):
    """a gold bar; x,y = lower left front corner"""
    with s.at(x,y,k): s.poly([(0,0),(116,0),(103,-44),(13,-44)],s.grad('#ffdc6a',G2)); s.poly([(13,-44),(103,-44),(121,-62),(33,-62)],G0); s.poly([(116,0),(134,-20),(121,-62),(103,-44)],'#c47a12'); s.path('M20 -37H70',stroke='#fff6cf',sw=5); s.rect(34,-28,50,16,'#e39a18',r=4)
P1,P2,P3=430,815,1372
for cx,w in ((P1,262),(P2,270),(P3,262)): s.ellipse(cx+26,TOP+132,w*.60,w*.138,'#2a0b4d',opacity=.42)
s.poly([(1008,956),(1238,956),(1262,928),(1030,928)],'#2a0b4d',opacity=.38)
bar(1000,948); bar(1122,948)
with s.at(1548,872,1.12):                                             # a sack of coins
    s.ellipse(0,78,86,16,'#2a0b4d',opacity=.4); sack='M-26 -52C-78 -20 -86 72 -48 80H52C90 72 80 -20 28 -52Z'; s.path(sack,'#2ad4c0'); inside(sack,('M10 -56C60 -10 60 60 0 84H100V-56Z','#149c90')); s.path('M-52 6C-50 -14 -40 -26 -30 -34',stroke='#a4f5ea',sw=8); s.path('M-30 -78Q0 -62 32 -80L24 -52H-22Z','#1fb8a6'); s.path('M-26 -52Q0 -42 28 -52',stroke=G1,sw=10); s.circle(-2,22,26,G1); s.circle(-2,22,17,G2)
pile(P1,262,4,1,'Cut','1'); pile(P2,270,4,2,'Read','2'); pile(P3,262,4,3,'Choose','3')

# ================================================================== the two helpers
def eye(x,y,dx,dy,r=13):
    s.ellipse(x,y,r,r*1.16,'#ffffff'); s.circle(x+dx,y+dy,r*.62,NIGHT); s.circle(x+dx-r*.2,y+dy-r*.26,r*.22,'#ffffff')
def shoes(col,sole='#ffffff'):
    for q in (-1,1):
        with s.at(0,0,1,0,q>0): s.path('M-74 -2Q-76 -25 -48 -27H-18Q-11 -26 -11 -14V-2Z',col); s.path('M-30 -27H-18Q-11 -26 -11 -14V-2H-36Q-22 -12 -30 -27Z',darken(col,.25)); s.rect(-76,-6,67,11,sole,r=5)
def fist(x,y,skin,rot=0,k=1):
    """a hand closed around something that runs through it"""
    sd=mix(skin,'#7a2436',.3)
    with s.at(x,y,k,rot):
        s.rect(-20,-22,40,44,skin,r=16); s.path('M20 -4V6A16 16 0 0 1 4 22H-6C8 14 17 8 20 -4Z',sd)
        for j in range(3): s.path(f'M-6 {-9+j*11}H15',stroke=sd,sw=3.6)
        s.path('M-14 -15Q-2 -27 13 -18',stroke=skin,sw=14); s.path('M-13 -9Q0 -18 14 -11',stroke=sd,sw=3.4)

# ---------- helper 1, with the scissors
SK,SKd='#8d5737','#6b3b2b'; HR,HRl='#2b1338','#56316e'; YL,YLd='#ffc53a','#e2941a'; PK,PKd,PKl='#ff5f8f','#d53f75','#ff9dbb'
SA=4.5; px,py=CUT(492)-1,492; ax=(sin(rad(SA)),-cos(rad(SA)))
hx,hy=px-ax[0]*104,py-ax[1]*104                                  # her hand on the scissors, on the line of the cut
def cutter():
    s.circle(0,-326,80,HR)                                      # hair: one big curly cloud
    for k in range(15): a=rad(150+k*17.2); s.circle(78*cos(a),-326+78*sin(a),21,HR)
    for a,r in ((205,60),(232,66),(262,64),(292,60)): x,y=r*cos(rad(a)),-326+r*sin(rad(a)); s.path(f'M{f1(x-10)} {f1(y+5)}a11 11 0 1 1 15 7',stroke=HRl,sw=5)
    s.path('M-50 -206Q-104 -196 -108 -160Q-108 -130 -94 -104',stroke=SK,sw=29); s.path('M-48 -208Q-92 -200 -103 -172',stroke=YL,sw=40)           # her left arm
    X,Y=hx-P1,hy-TOP; s.path(f'M44 -204Q122 -170 {f1(X-4)} {f1(Y+8)}',stroke=SK,sw=30); s.path(f'M60 -188Q124 -156 {f1(X+6)} {f1(Y+16)}',stroke=SKd,sw=9); s.path('M42 -206Q78 -196 104 -192',stroke=YL,sw=42); s.path('M52 -190Q84 -178 104 -176',stroke=YLd,sw=12)      # her right arm, to the scissors
    shoes('#7a3bd6')
    leg='M-60 -176Q-64 -120 -61 -14H-13L-5 -92H5L13 -14H61Q64 -120 60 -176Z'; s.path(leg,PK); inside(leg,('M36 -180C30 -120 52 -60 38 -10H70V-180Z',PKd),('M-24 -60L-5 -92L-2 -10H-24Z',PKd))
    for q in (-1,1): s.rect(q*37-26,-27,52,15,PKl,r=5)
    s.rect(-16,-256,32,40,SKd,r=6)
    tor='M-60 -214Q-62 -238 -34 -240H34Q62 -238 60 -214L60 -158H-60Z'; s.path(tor,YL); inside(tor,('M30 -244C48 -210 44 -170 34 -150H70V-244Z',YLd)); s.path('M-22 -241Q0 -222 22 -241',stroke=YLd,sw=6)
    for q in (-1,1): s.path(f'M{q*33} -204L{q*39} -238',stroke=PK if q<0 else PKd,sw=14)
    bib='M-41 -212H41L46 -172Q60 -172 61 -156V-138H-61V-156Q-60 -172 -46 -172Z'; s.path(bib,PK); inside(bib,('M22 -214C36 -190 40 -160 36 -136H70V-214Z',PKd)); s.path('M-32 -204H32',stroke=PKl,sw=5)
    s.path('M-20 -190H20V-172Q20 -160 0 -156Q-20 -160 -20 -172Z',PKl); s.line(-14,-183,14,-183,PKd,4,dash='6 6')
    for q in (-1,1): s.circle(q*33,-204,7,G1); s.circle(q*33-1.5,-206,2.5,G0)
    for q in (-1,1): s.circle(q*57,-298,13,SK if q<0 else SKd); s.circle(q*59,-280,6.5,G1)
    face='M-57 -308C-57 -356 57 -356 57 -308C57 -268 34 -244 0 -244C-34 -244 -57 -268 -57 -308Z'; s.path(face,SK); inside(face,('M30 -360C56 -320 44 -260 -4 -240H70V-360Z',SKd))
    hair='M-60 -300C-66 -356 -34 -372 0 -372C34 -372 66 -356 60 -300C54 -320 46 -330 34 -334C8 -330 -14 -332 -34 -334C-46 -330 -54 -320 -60 -300Z'; s.path(hair,HR)
    s.path('M-62 -338Q0 -376 62 -338',stroke='#12a596',sw=21); s.path('M-61 -341Q0 -380 58 -343',stroke='#2ad4c0',sw=14)
    with s.at(44,-362,1,24): s.path('M0 0C-26 -28 -38 -12 -32 4C-28 16 -12 12 0 0C26 -28 38 -12 32 4C28 16 12 12 0 0Z','#2ad4c0'); s.path('M0 0C26 -28 38 -12 32 4C28 16 12 12 0 0Z','#12a596'); s.circle(0,-1,8,'#7ff0e0')
    eye(-23,-298,5,0); eye(25,-298,5,0); s.path('M-38 -322q14 -10 28 -3M12 -325q14 -7 27 4',stroke=HR,sw=5.5)
    s.path('M2 -284q8 5 0 10',stroke=SKd,sw=4.5); s.ellipse(4,-261,11,8,'#4d1420'); s.path('M-4 -258q8 -5 16 0q-3 5 -8 5t-8 -5Z','#ff7d92')
    s.ellipse(-39,-277,10,6.5,'#ff7d6b',opacity=.55); s.ellipse(41,-277,9,6.5,'#ff7d6b',opacity=.45)
with s.at(P1,TOP): cutter()
def lever(q):
    """one half of the scissors: a blade and the handle across the pivot"""
    with s.at(0,0,1,q*13):
        s.path(f'M{-13*q} 8L{-13*q} -30C{-15*q} -90 {-8*q} -132 {3*q} -160C{9*q} -120 {11*q} -70 {10*q} -22L{10*q} 8Z','#f4f0ff'); s.path(f'M{2*q} 8L{3*q} -156C{9*q} -120 {11*q} -70 {10*q} -22L{10*q} 8Z','#a99be0' if q>0 else '#9382d2')
        s.path(f'M{-2*q} 6Q{-4*q} 36 {-20*q} 50',stroke='#5a27b8',sw=20)
        with s.at(-29*q,79,1,14*q): s.path('M0 -37A30 37 0 1 1 -.1 -37ZM0 -21A15 21 0 1 0 .1 -21Z','#5a27b8'); s.path('M-2 -36A27 34 0 1 1 -2.1 -36ZM0 -21A15 21 0 1 0 .1 -21Z','#8f50ee'); s.path('M-20 -14A25 32 0 0 1 -4 -29',stroke='#c9a4ff',sw=5)
behind=s.clip(f'<path d="M500 {BY+BH}H760V700H500Z"/>')           # one blade goes behind the paper
s.line(CUT(396),396,CUT(116),116,'#8a4bea',8,dash='16 14')           # the line of the bad cut, from the edge of the paper up through the 4
s.raw(f'<g clip-path="{behind}">')
with s.at(px,py,1,SA): lever(1)
s.poly([(606.5,BY+BH-1),(632,BY+BH-1),(629,BY+BH+11),(603.5,BY+BH+11)],NIGHT,opacity=.24)      # shadow of the paper on that blade
s.raw('</g>')
with s.at(px,py,1,SA): lever(-1); s.circle(0,0,14,'#5a27b8'); s.circle(-1,-1,10.5,G1); s.circle(-4,-4,3.5,G0)
with s.at(px,py,1,SA):                                          # thumb through one handle, fingers through the other
    for x0,y0,x1_,y1_,w in ((-9,99,-51,60,17),(5,92,21,62,15),(16,108,60,76,15),(11,97,52,57,15)):
        s.line(x0,y0,x1_,y1_,SKd,w); s.line(x0-1,y0-2,x1_-.8,y1_-1.4,SK,w-4.5)
    s.circle(0,104,25,SK); s.path('M23 94A25 25 0 0 1 -7 128A42 42 0 0 0 23 94Z',SKd)
    for q in (1,-1):                                            # the side of the handle that is nearest to her palm lies over them
        cx0,cy0=-46*q,70.4; ux,uy=.80*q,.60
        for k0,d,col in ((5,'M0 -37A30 37 0 1 1 -.1 -37ZM0 -21A15 21 0 1 0 .1 -21Z','#5a27b8'),(2,'M-2 -36A27 34 0 1 1 -2.1 -36ZM0 -21A15 21 0 1 0 .1 -21Z','#8f50ee')):
            half=[(cx0+ux*k0-uy*70*g,cy0+uy*k0+ux*70*g) for g in (-1,1)]; half+=[(x+ux*70,y+uy*70) for x,y in half[::-1]]
            cp=s.clip('<path d="M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in half)+'Z"/>'); s.raw(f'<g clip-path="{cp}">')
            with s.at(0,0,1,q*13):
                with s.at(-29*q,79,1,14*q): s.path(d,col)
            s.raw('</g>')

# ---------- helper 3, with the card
SK2,SK2d='#f3c194','#d8956c'; W1,W2='#ffffff','#d5c8f3'; TL,TLd,TLl='#12a596','#0b7a74','#52dccb'
CA=-9; CCX,CCY=1420,226; cw,ch=300,146                           # the card on its stick
cx_=lambda u,v:(CCX+u*cos(rad(CA))-v*sin(rad(CA)),CCY+u*sin(rad(CA))+v*cos(rad(CA)))
hx3,hy3=cx_(18,300)
def chooser():
    s.path('M-50 -206Q-106 -196 -110 -158Q-110 -130 -96 -104',stroke=W1,sw=36); s.path('M-108 -146Q-108 -126 -96 -106',stroke=SK2,sw=27)
    X,Y=hx3-P3,hy3-TOP; s.path(f'M44 -206Q126 -186 {f1(X+4)} {f1(Y+30)}',stroke=W1,sw=36); s.path(f'M64 -190Q136 -172 {f1(X+15)} {f1(Y+34)}',stroke=W2,sw=12); s.path(f'M{f1(X+8)} {f1(Y+36)}L{f1(X+3)} {f1(Y+10)}',stroke=SK2,sw=27); s.path(f'M{f1(X-10)} {f1(Y+44)}l35 -7',stroke='#ff5f8f',sw=10)
    shoes('#6b2f8f',sole='#3f1580')
    leg='M-60 -160L-58 -60L-56 -14H-14L-5 -92H5L14 -14H56L58 -60L60 -160Z'; s.path(leg,'#ffe2ad'); inside(leg,('M34 -170C30 -120 48 -60 34 -10H70V-170Z','#e8b873'),('M-24 -58L-5 -92L-2 -10H-24Z','#e8b873'))
    s.rect(-15,-256,30,34,SK2d,r=6)
    tor='M-58 -214Q-60 -238 -34 -240H34Q60 -238 58 -214L64 -140H-64Z'; s.path(tor,W1)
    vest='M-52 -239L-30 -240L0 -176L30 -240L52 -239C62 -200 70 -170 68 -132Q34 -112 8 -126L0 -120L-8 -126Q-34 -112 -68 -132C-70 -170 -62 -200 -52 -239Z'; s.path(vest,TL); inside(vest,('M30 -250C48 -200 48 -150 30 -110H76V-250Z',TLd),('M0 -176V-116H6V-172Z',TLd)); s.path('M-46 -230C-54 -200 -60 -176 -60 -154',stroke=TLl,sw=5)
    for y in (-162,-144): s.circle(7,y,4.6,G1)
    s.path('M10 -148Q34 -126 52 -150',stroke=G1,sw=4.5)
    s.path('M0 -232C-26 -254 -36 -246 -34 -228C-32 -212 -22 -214 0 -230C22 -214 32 -212 34 -228C36 -246 26 -254 0 -232Z','#ff5f8f'); s.path('M0 -231C22 -214 32 -212 34 -228C36 -246 26 -254 0 -232Z','#d53f75'); s.circle(0,-231,8,'#ff9dbb')
    for q in (-1,1): s.circle(q*58,-296,14,SK2 if q<0 else SK2d); s.path(f'M{q*50} -326C{q*78} -330 {q*82} -296 {q*64} -274C{q*62} -292 {q*58} -300 {q*50} -302Z',W1 if q<0 else W2)
    face='M-57 -308C-60 -396 60 -396 57 -308C56 -266 34 -244 0 -244C-34 -244 -56 -266 -57 -308Z'; s.path(face,SK2); inside(face,('M30 -390C56 -330 44 -262 -2 -240H70V-390Z',SK2d)); s.path('M-30 -357q9 -7 20 -8',stroke='#ffe3c8',sw=7)
    for q in (-1,1): s.path(f'M{q*12} -320Q{q*24} -330 {q*38} -320',stroke=W1,sw=8)
    for q in (-1,1): s.circle(q*24,-295,19,'#ffffff',stroke='#8a4bea',sw=5); s.circle(q*24+3,-302,8.4,NIGHT); s.circle(q*24+.5,-305,3,'#ffffff')
    s.path('M-6 -296Q0 -301 6 -296',stroke='#8a4bea',sw=5)
    s.path('M-60 -328Q0 -358 60 -328L78 -308Q0 -342 -78 -308Z','#2ad4c0'); s.path('M0 -343Q34 -342 60 -328L78 -308Q42 -326 10 -326Z','#1fb8a6'); s.path('M-58 -331Q0 -362 58 -331',stroke=TLd,sw=13); s.path('M-68 -313Q-36 -330 -8 -332',stroke='#b5fff3',sw=5)       # green teller's visor
    s.ellipse(0,-252,10,7.5,'#4d1420'); s.ellipse(1,-275,11,9,'#ffab84')
    s.path('M0 -268C-14 -276 -34 -270 -46 -252C-32 -254 -20 -250 0 -256C20 -250 32 -254 46 -252C34 -270 14 -276 0 -268Z',W1); s.path('M0 -268C14 -276 34 -270 46 -252C32 -254 20 -250 0 -256Z',W2)
    s.ellipse(-43,-270,9,6,'#ff7d6b',opacity=.5); s.ellipse(44,-270,8,6,'#ff7d6b',opacity=.5)
s.line(*cx_(19,60),*cx_(19,346),'#7a4413',18); s.line(*cx_(17,60),*cx_(17,344),'#d08a3c',11)
for dx,dy,q in ((-15,14,'#8fe8da'),(10,-13,'#ff9dbb')):          # cards that were not chosen
    with s.at(CCX+dx,CCY+dy,1,CA+(5 if dx<0 else -5)): s.rect(-cw/2+4,-ch/2+7,cw,ch,NIGHT,r=16,opacity=.2); s.rect(-cw/2,-ch/2,cw,ch,q,r=16); s.rect(-cw/2+10,-ch/2+10,cw-20,ch-20,'none',r=9,stroke=darken(q,.16),sw=4)
t=['$4','1','2.95']; ts=74; tw=[text_w(q,ts,800) for q in t]; gap=11; x0=-(sum(tw)+gap*2)/2-7; one=x0+tw[0]+gap+tw[1]/2
RW=30                                                            # half width of the ribbon where it leaves the card
with s.at(CCX,CCY,1,CA):
    s.rect(-cw/2+5,-ch/2+9,cw,ch,NIGHT,r=16,opacity=.28); s.rect(-cw/2,-ch/2,cw,ch,'#fffaf0',r=16); s.path(f'M{-cw/2+12} {ch*.1}V{-ch/2+26}a14 14 0 0 1 14 -14H{-cw*.2}',stroke='#ffffff',sw=6)
    s.path(f'M{f1(one-RW)} {-ch/2+17}h{RW*2}V{ch/2+1}h{-RW*2}Z',ERR); s.rect(one+RW*.86,-ch/2+17,RW*.14,ch-16,ERRd); [s.rect(one+u*RW-2,-ch/2+17,4,ch-16,ERRl) for u in (-.74,.66)]
    s.raw(f'<text x="{f1(x0)}" y="{f1(ts*.345+2)}" font-family="{DISPLAY}" font-size="{ts}" font-weight="800" fill="{INK}">$4<tspan dx="{gap}">1</tspan><tspan dx="{gap}">2.95</tspan></text>')
with s.at(P3,TOP): chooser()
fist(hx3,hy3,SK2,CA)

# ---------- Chip in the middle, with the small window
CX,CS=P2,262; CY=TOP-.825*CS; VI='#8a45e6'
s.chip(CX,CY,CS,pose='stand',mood='wow',color=VI,shoes='#ff5f8f',shadow=False,arms=False,look=(6,-4))
hcx,hcy=957,452                                                   # a square reading glass on a sturdy handle
s.arm(CX+.48*CS,CY+.09*CS,1040,566,hcx+4,hcy+6,CS,VI)
s.line(wx,wy+ww/2+10,hcx-1,hcy+34,G3,17); s.line(wx-1.5,wy+ww/2+10,hcx-2.5,hcy+32,G1,10)
gx=lambda y: wx+(hcx-wx)*(y-wy-ww/2)/(hcy-wy-ww/2); s.line(gx(346),346,gx(480),482,'#4a1d8c',29); s.line(gx(346)-2,346,gx(480)-2,480,'#8a4bea',20); s.line(gx(352)-6.5,352,gx(424)-6.5,424,'#c9a4ff',4.5)
s.rect(wx-19,wy+ww/2+5,38,16,G3,r=5); s.rect(wx-19,wy+ww/2+5,35,12,G1,r=5); s.rect(gx(336)-17,326,34,13,G3,r=5); s.rect(gx(336)-17,326,31,9.5,G1,r=4)
for k in range(1,5): u=ww/5*k; s.line(wx-ww/2+u,wy-ww/2,wx-ww/2+u,wy+ww/2,'#ff9dbd',2.6); s.line(wx-ww/2,wy-ww/2+u,wx+ww/2,wy-ww/2+u,'#ff9dbd',2.6)
s.rect(wx-ww/2+3,wy-ww/2+5,ww,ww,'none',r=10,stroke=NIGHT,sw=13,opacity=.2); s.rect(wx-ww/2,wy-ww/2,ww,ww,'none',r=10,stroke='#c22f66',sw=15); s.rect(wx-ww/2-1,wy-ww/2-1,ww,ww,'none',r=10,stroke='#ff5f8f',sw=10); s.path(f'M{wx-ww/2-3} {wy-4}V{wy-ww/2+6}',stroke='#ffb3cc',sw=4)
s.poly([(wx-ww/2+8,wy+4),(wx-ww/2+8,wy-ww/2+8),(wx+10,wy-ww/2+8)],'#ffffff',opacity=.62); s.poly([(wx-ww/2+8,wy+24),(wx-ww/2+8,wy+12),(wx+18,wy-ww/2+8),(wx+30,wy-ww/2+8)],'#ffffff',opacity=.45)
s.glove(hcx,hcy,CS)

# ================================================================== the ribbon: from the wrong 1, back through every hand
H3,H2,H1=(P3-98,TOP-98),(CX-.55*CS,CY+.40*CS),(P1-97,TOP-98)
def bez(p,n=26):
    return [tuple((1-t)**3*p[0][i]+3*(1-t)**2*t*p[1][i]+3*(1-t)*t*t*p[2][i]+t**3*p[3][i] for i in (0,1)) for t in [k/n for k in range(n+1)]]
def band(pts,hw,gather=(),shadow=(5,10)):
    """a cloth ribbon along pts; hw(t) = half its width; gather: which ends (0, 1) are bunched up in a hand. Returns point and direction at t"""
    n=len(pts)-1; N=[]; W_=[]
    for k in range(n+1):
        a,b=pts[max(0,k-1)],pts[min(n,k+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; q=math.hypot(dx,dy) or 1; N.append((dy/q,-dx/q)); W_.append(hw(k/n))
    off=lambda k,u: (pts[k][0]+N[k][0]*W_[k]*u,pts[k][1]+N[k][1]*W_[k]*u); side=lambda u,a=0,b=None: [off(k,u) for k in range(a,(n if b is None else b)+1)]
    if shadow: s.poly([(x+shadow[0],y+shadow[1]) for x,y in side(-1)+side(1)[::-1]],NIGHT,opacity=.2)
    s.poly(side(-1)+side(1)[::-1],ERR,ERR,1); s.poly(side(.86)+side(1)[::-1],ERRd,ERRd,1)
    for u in (-.74,.66): s.path('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in side(u)),stroke=ERRl,sw=4)
    ln_=[0]; [ln_.append(ln_[-1]+math.dist(pts[k],pts[k-1])) for k in range(1,n+1)]
    for e in gather:                                             # folds that run out of the hand
        for u0,u1,l0 in ((-.95,-.42,78),(-.12,.16,112),(.5,.98,70)):
            d=lambda k: ln_[k] if e==0 else ln_[n]-ln_[k]; ks=[k for k in range(n+1) if d(k)<l0]; m=(u0+u1)/2; f=lambda k,u: off(k,m+(u-m)*max(0,1-d(k)/l0))
            if len(ks)>1: s.poly([f(k,u0) for k in ks]+[f(k,u1) for k in ks[::-1]],ERRd)
    def at(t):
        k=t*n; i=min(n-1,int(k)); f=k-i; (x0,y0),(x1,y1)=pts[i],pts[i+1]; return x0+(x1-x0)*f,y0+(y1-y0)*f,math.degrees(math.atan2(y1-y0,x1-x0))
    return at
def chevrons(at,ts,k=1):
    for t in ts:
        x,y,a=at(t)
        with s.at(x,y,k,a): s.path('M-9 -17L9 0L-9 17',stroke='#fff0d8',sw=9)
sag=lambda lo,hi: (lambda t: lo+(hi-lo)*max(0,sin(math.pi*t))**.5)
x1,y1=cx_(one,ch/2); dr=(sin(rad(-CA)),cos(rad(-CA)))
fall=bez([(x1,y1),(x1+dr[0]*92,y1+dr[1]*92),(1258,372),(1252,500)],26)[:-1]+bez([(1252,500),(1248,590),(1254,652),H3],16)
a1=band(fall,lambda t: RW-(RW-14)*max(0,(t-.72)/.28)**1.5,(1,))
a2=band(bez([H3,(H3[0]-130,H3[1]+92),(H2[0]+250,H2[1]+44),H2],60),sag(14,41),(0,1))
a3=band(bez([H2,(H2[0]-90,H2[1]+58),(H1[0]+100,H1[1]+56),H1],40),sag(14,36),(0,1))
end=bez([H1,(H1[0]-50,H1[1]+64),(184,H1[1]+78),(166,H1[1]-20)],24)[:-1]+bez([(166,H1[1]-20),(152,H1[1]-98),(176,H1[1]-146),(218,H1[1]-180)],16)
a4=band(end,lambda t: 14+22*min(1,t/.32)**.7,(0,))
ex,ey,ea=a4(.995)
with s.at(ex,ey,1,ea): s.poly([(5,-45),(85,13),(5,71)],NIGHT,opacity=.2); s.poly([(-4,-60),(80,0),(-4,60)],ERR,ERR,8); s.poly([(-4,60),(80,0),(62,-2),(-4,34)],ERRd,ERRd,8); s.path('M2 -44L62 -2',stroke=ERRl,sw=5)
chevrons(a1,(.36,.55)); chevrons(a2,(.665,.79)); chevrons(a3,(.3,.5,.7)); chevrons(a4,(.34,.55,.78))
tx,ty,ta=a2(.375); s.raw(f'<g transform="translate({f1(tx)} {f1(ty)}) rotate({f1(ta+180)})">'); s.label(-4,-7,'Learn together',size=41,weight=800,color=INK); s.raw('</g>')
fist(*H3,SK2,20); fist(*H1,SK,10)
s.arm(CX-.48*CS,CY+.09*CS,CX-.76*CS,CY+.20*CS,*H2,CS,VI); s.glove(*H2,CS)
qx,qy=cx_(cw/2-10,-ch/2+2); s.circle(qx+4,qy+7,42,NIGHT,opacity=.25); s.circle(qx,qy,42,'#ffffff'); s.circle(qx,qy,36,ERR); s.path(f'M{qx-14} {qy-14}l28 28M{qx+14} {qy-14}l-28 28',stroke='#ffffff',sw=12)      # not right!

# ================================================================== foreground: a piggy bank, a sack, loose coins
PG,PGd,PGl='#ff8db0','#dd5c8b','#ffc2d5'
with s.at(118,896,1.0):
    s.ellipse(12,70,112,18,'#2a0b4d',opacity=.4)
    for x in (-52,40): s.rect(x-17,30,34,42,PGd,r=10)
    s.path('M-92 -6q-26 -4 -20 -22q8 -12 18 0',stroke=PGd,sw=8)
    body='M-96 0C-96 -54 -48 -76 2 -76C58 -76 98 -44 98 -2C98 42 56 60 0 60C-56 60 -96 46 -96 0Z'; s.path(body,PG); inside(body,('M84 -80C112 -20 70 40 -56 50L0 70H120V-80Z',PGd)); s.path('M-78 -22a70 58 0 0 1 48 -38',stroke=PGl,sw=9)
    for x in (-30,66): s.rect(x-18,36,36,38,PG,r=11); s.rect(x-18,64,36,10,PGd,r=5)
    s.poly([(26,-60),(38,-104),(72,-52)],PG,PG,8); s.poly([(40,-64),(43,-90),(62,-56)],PGd,PGd,4)
    s.rect(-34,-81,56,11,'#8f2f5c',r=5); s.circle(-6,-94,25,G3); s.circle(-8,-95,23,G1); s.circle(-8,-95,14,G2); s.rect(-40,-77,68,14,PG,r=6); s.rect(-34,-79,56,8,'#8f2f5c',r=4)
    s.circle(56,-20,8,NIGHT); s.circle(53,-23,2.8,'#ffffff'); s.ellipse(100,-4,17,25,PGl); s.ellipse(103,-4,14,22,PG); s.ellipse(103,-11,4,5,PGd); s.ellipse(103,4,4,5,PGd); s.path('M70 22q12 10 24 2',stroke='#a83468',sw=5); s.ellipse(50,6,12,7,'#ff5f8f',opacity=.6)
for x,y,k in ((262,966,1),(618,946,1),(664,968,1.15),(1280,980,1),(960,984,1.1),(28,988,1.1)): coin(x,y,k)
coin(596,912,1,-14,False)
coin(1470,976,1.2); coin(1572,980,1.15)
with s.at(1168,888,.92):                                             # a mouse on the gold bars, watching
    f,fd='#cbb8f5','#9c84d6'; s.path('M34 -4Q70 0 74 -30Q76 -46 62 -48',stroke='#ff9dbb',sw=6); s.ellipse(8,-22,32,26,f); s.path('M22 -46A32 26 0 0 1 0 3A60 50 0 0 0 22 -46Z',fd); s.circle(-2,-62,15,fd); s.circle(-3,-62,9,'#ff9dbb'); s.path('M-46 -40C-40 -62 0 -66 6 -42C8 -24 -12 -18 -28 -24C-38 -28 -48 -32 -46 -40Z',f); s.circle(-22,-60,15,f); s.circle(-22,-60,9.5,'#ff9dbb'); s.circle(-46,-39,5,'#ff5f8f'); s.circle(-25,-43,5,NIGHT); s.circle(-26.5,-45,1.8,'#ffffff'); s.path('M-14 -8q-14 4 -20 -4',stroke=f,sw=8); s.ellipse(-8,3,12,5,fd)
s.save('/home/user/sky-book/art/nyu-lecun-1.svg')
