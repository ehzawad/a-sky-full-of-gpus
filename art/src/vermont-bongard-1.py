import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A giant frosted snow globe on a window sill. Five guesses are drawn on the glass. From one dot they stay together, from another they fan apart: there Chip wipes the frost away.
s=Scene('vermont-bongard-1','evergreen',title='Five guesses on a frosted snow globe',
  desc='A giant snow globe on a window sill at sunset, covered with frost. A brass plate reads 91 years of hares and lynx. Five colored strings of ten beads are drawn on the glass: from one dot they run close together, from another they fan far apart. There Chip wipes the frost away, and a lynx and a white hare can be seen inside.')
c=s.c; INK=c.ink; sin,cos,rad,pi=math.sin,math.cos,math.radians,math.pi; R=random.Random(11)
RULE=['#ffd23f','#ff6a4d','#3fe39b','#4fb8ff','#ff7bd5']               # the five rival rules
GX,GY,GR=560,462,446; CUTY=786; NX,NRY=318,34                         # the glass ball, and where it sinks into the base

# ================================================================== helpers
def smooth(p,closed=False,k=1/6):
    n=len(p); d=f'M{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n if closed else n-1):
        a=p[(i-1)%n] if closed or i>0 else p[0]; q=p[i]; r=p[(i+1)%n]; b=p[(i+2)%n] if closed or i+2<n else p[-1]
        d+=f'C{f1(q[0]+(r[0]-a[0])*k)} {f1(q[1]+(r[1]-a[1])*k)} {f1(r[0]-(b[0]-q[0])*k)} {f1(r[1]-(b[1]-q[1])*k)} {f1(r[0])} {f1(r[1])}'
    return d+('Z' if closed else '')
def _st(stops): return ''.join(f'<stop offset="{o:.3g}" stop-color="{q}"'+(f' stop-opacity="{a:.3g}"' if a<1 else '')+'/>' for o,q,a in stops)
def lin(stops,x1,y1,x2,y2): i=s._id('l'); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}">{_st(stops)}</linearGradient>'); return f'url(#{i})'
def rgr(stops,x,y,r): i=s._id('r'); s.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}">{_st(stops)}</radialGradient>'); return f'url(#{i})'
def star4(x,y,z,col='#ffffff',op=None): e=z*.24; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)
def pine_def(i,base,dark,snow,trunk):
    g=f'<rect x="-4" y="-16" width="8" height="16" fill="{trunk}"/>'
    for a,b,w in ((12,44,31),(30,64,26),(50,82,20),(68,100,13)):
        g+=f'<path d="M{-w} {-a}Q{-w*.45:.1f} {-a-(b-a)*.35:.1f} 0 {-b}Q{w*.45:.1f} {-a-(b-a)*.35:.1f} {w} {-a}Q{w*.6:.1f} {-a+5} {w*.36:.1f} {-a+1}Q0 {-a+6} {-w*.36:.1f} {-a+1}Q{-w*.6:.1f} {-a+5} {-w} {-a}Z" fill="{base}"/><path d="M0 {-b}Q{w*.45:.1f} {-a-(b-a)*.35:.1f} {w} {-a}Q{w*.6:.1f} {-a+5} {w*.36:.1f} {-a+1}Q{w*.15:.1f} {-a+4} {w*.08:.1f} {-a+3.5}Q{w*.2:.1f} {-a-(b-a)*.4:.1f} 0 {-b}Z" fill="{dark}"/>'
        if snow: g+=f'<path d="M0 {-b}Q{-w*.45:.1f} {-a-(b-a)*.35:.1f} {-w} {-a}Q{-w*.72:.1f} {-a-1} {-w*.6:.1f} {-a-(b-a)*.16:.1f}Q{-w*.42:.1f} {-a-(b-a)*.12:.1f} {-w*.34:.1f} {-a-(b-a)*.34:.1f}Q{-w*.1:.1f} {-a-(b-a)*.4:.1f} {w*.10:.1f} {-b+(b-a)*.32:.1f}Z" fill="{snow}"/>'
    s.defs.append(f'<g id="{i}">{g}</g>')
def pine(x,y,h,q,flip=False): s.raw(f'<use href="#{q}" transform="translate({f1(x)} {f1(y)}) scale({"-" if flip else ""}{h/100:.3f} {h/100:.3f})"/>')
pine_def('vb1a','#1d7f78','#125a63','#f2fbff','#4d3a4a'); pine_def('vb1b','#2f8f80','#1c6a6c','#ffe9d6','#5a3f4a'); pine_def('vb1c','#5a86a0','#446f8f','#ffdcc4','#5b5a80'); pine_def('vb1g','#a5d8da','#97cfd3','','#a5d8da')

# ================================================================== outside the window: sunset over snow
s.rect(-2,-2,1604,1004,s.grad('#e4486a','#ff7a55','#ffab5e','#ffd58e','#ffe9bd'))
def stratus(x,y,w,a,b,k=1.0):
    h=15*k
    for dx,dy,ww,q in ((-.02,1.0,1.0,b),(.06,0,.74,a),(-.12,-1.0,.44,a),(.22,2.0,.5,b)): s.rect(x+dx*w-ww*w/2,y+dy*h*.92,ww*w,h,q,r=h/2)
stratus(1120,250,300,'#ffc88a','#ff9c6c'); stratus(1500,205,260,'#ff9f8a','#f2718a'); stratus(1240,392,250,'#ffe3b0','#ffc58a',.9); stratus(60,150,240,'#ffab84','#f0708a')
for p_,q in (([(-40,560),(80,520),(220,552),(960,548),(1060,512),(1180,540),(1300,492),(1420,530),(1540,488),(1640,520)],'#f3a08f'),([(-40,618),(70,586),(200,620),(960,612),(1090,582),(1230,612),(1400,566),(1520,600),(1640,572)],'#c98aa8')): s.path(smooth(p_)+'V900H-40Z',q)
for x,y,h in ((1385,600,70),(1420,596,84),(1452,602,66),(1340,610,60),(1090,612,70),(1060,616,56),(1244,618,62),(1212,622,48),(24,606,64),(60,602,80),(100,610,58)): pine(x,y,h,'vb1c')
for p_,q in (([(-40,690),(80,654),(220,690),(960,694),(1100,654),(1260,672),(1420,640),(1560,662),(1640,650)],'#ffe6d2'),([(-40,790),(90,752),(240,786),(960,782),(1120,730),(1300,742),(1460,712),(1640,736)],'#f3cdd4')): s.path(smooth(p_)+'V900H-40Z',q)
for x,y,h,q in ((1346,742,150,'vb1b'),(1408,752,112,'vb1b'),(1036,742,124,'vb1b'),(92,762,170,'vb1b'),(44,780,130,'vb1a')): s.ellipse(x+14,y,h*.3,h*.04,'#d9a9bd'); pine(x,y,h,q)

s.circle(1176,88,62,'#ffd9b0',opacity=.30); s.moon(1176,88,42,'#fff3d4')
for x,y,z in ((1070,70,9),(1296,60,7),(1348,116,9),(1020,128,6),(96,60,8)): star4(x,y,z,'#fff1cf',.9)
for x,y,k in ((1332,300,1.0),(1366,286,.8),(1300,322,.7)): s.path(f'M{x-22*k} {y-9*k}Q{x-9*k} {y-15*k} {x} {y}Q{x+9*k} {y-15*k} {x+22*k} {y-9*k}Q{x+9*k} {y-7*k} {x} {y+6*k}Q{x-9*k} {y-7*k} {x-22*k} {y-9*k}Z','#7a2f5c')
# ================================================================== who lives in the globe
FUR,FUR2,FUR3,DK='#e9ab6b','#c98448','#a4653a','#3a2438'
def lynx(x,y,k):
    """a lynx stalking to the right, face turned to us; x,y = the ground under its middle"""
    with s.at(x,y,k):
        s.ellipse(6,4,168,15,'#7fb2d6',opacity=.65)
        # far legs
        s.path('M-72 -66C-66 -36 -50 -22 -36 -12L-6 -10C6 -9 8 6 -4 6H-46C-70 4 -92 -24 -98 -56Z',FUR3); s.path('M70 -80C86 -50 108 -34 132 -30L156 -27C168 -25 168 -8 154 -8H120C88 -12 62 -40 52 -70Z',FUR3)
        # tail
        s.path('M-132 -118C-152 -120 -170 -134 -168 -154C-166 -168 -150 -170 -145 -158C-141 -146 -128 -140 -112 -140Z',FUR2); s.path('M-168 -146C-170 -164 -156 -176 -146 -162C-144 -157 -143 -153 -141 -150C-150 -142 -160 -141 -168 -146Z',DK)
        # body: rump high, chest low
        s.path('M-140 -72C-152 -118 -128 -158 -86 -160C-46 -162 -22 -136 16 -132C52 -130 84 -122 96 -96C104 -72 92 -48 66 -40C20 -28 -36 -34 -82 -34C-112 -34 -134 -46 -140 -72Z',FUR)
        s.path('M-82 -34C-36 -34 20 -28 66 -40C84 -46 96 -60 97 -78C70 -62 30 -58 -6 -58C-44 -58 -66 -52 -98 -36C-92 -34 -88 -34 -82 -34Z','#fbe3c4')
        s.path('M-86 -160C-46 -162 -22 -136 16 -132C40 -131 62 -127 78 -118C40 -120 8 -118 -24 -130C-50 -140 -70 -148 -104 -156C-98 -159 -92 -160 -86 -160Z','#f7c78e')
        for a,b,r,t in ((-104,-134,7,20),(-80,-142,6,20),(-56,-134,7,25),(-92,-114,7,10),(-64,-112,8,15),(-36,-118,7,20),(-14,-110,6,15),(-40,-92,7,5),(-112,-104,6,0),(8,-116,6,10),(-12,-86,6,0),(16,-94,6,5),(-68,-86,6,0)): s.raw(f'<ellipse cx="{a}" cy="{b}" rx="{r}" ry="{r*.62:.1f}" transform="rotate({t} {a} {b})" fill="{FUR3}"/>')
        # near hind leg: big thigh, long foot
        s.path('M-134 -88C-128 -116 -92 -122 -72 -100C-52 -78 -58 -48 -78 -32L-88 -22H-52C-38 -22 -36 0 -52 0H-118C-138 0 -146 -18 -134 -34C-126 -46 -138 -62 -134 -88Z',FUR); s.path('M-72 -100C-52 -78 -58 -48 -78 -32L-88 -22H-52C-38 -22 -36 0 -52 0H-86C-104 -4 -106 -18 -94 -30C-72 -52 -64 -76 -72 -100Z',FUR2)
        s.path('M-62 -16V-4M-50 -16V-4',stroke=DK,sw=3.6)
        for a,b in ((-116,-86),(-102,-68),(-112,-50)): s.ellipse(a,b,6,4.4,FUR3)
        # near front leg, stretched out over the snow
        s.path('M20 -92C24 -54 46 -26 80 -19L118 -18C134 -17 134 2 118 2H70C34 -2 -2 -38 -8 -78Z',FUR); s.path('M-8 -78C-2 -38 34 -2 70 2H118C126 2 130 -3 130 -8C100 -6 74 -8 54 -20C24 -38 8 -60 4 -84Z',FUR2); s.path('M104 -13V-1M116 -13V-1',stroke=DK,sw=3.6); [s.ellipse(a,b,5,3.8,FUR3) for a,b in ((16,-58),(32,-38))]
        # head
        hx,hy=112,-128
        with s.at(hx,hy,1.0,4):
            for e in (-1,1):
                s.path(f'M{e*14} -34L{e*42} -92L{e*53} -18Z',FUR if e<0 else FUR2); s.path(f'M{e*24} -40L{e*41} -76L{e*48} -28Z','#f7b9a0' if e<0 else '#d98d7c'); s.path(f'M{e*36} -80L{e*42} -92L{e*47} -70L{e*41} -74Z',DK); s.path(f'M{e*39} -84C{e*41} -98 {e*46} -104 {e*51} -111C{e*50} -100 {e*49} -90 {e*46} -80Z',DK)
            s.path('M-54 -4C-58 -44 -26 -56 0 -56S58 -44 54 -4C50 30 22 46 0 46S-50 30 -54 -4Z',FUR)                                     # face
            for e in (-1,1):                                                                                                       # ruff
                s.path(f'M{e*50} -14L{e*74} 10L{e*58} 10L{e*70} 34L{e*50} 28L{e*52} 52L{e*30} 36L{e*20} 30L{e*34} 6Z','#fff4e2' if e<0 else '#ecd2b4'); s.path(f'M{e*62} 0L{e*74} 10L{e*62} 10ZM{e*60} 22L{e*70} 34L{e*56} 30ZM{e*50} 40L{e*52} 52L{e*41} 44Z',DK)
            s.path('M0 -56C26 -56 58 -44 54 -4C50 30 22 46 0 46C34 22 40 -30 0 -56Z',FUR2,opacity=.55)
            for e in (-1,1): s.path(f'M{e*8} -22C{e*16} -34 {e*36} -32 {e*42} -16C{e*34} -8 {e*18} -8 {e*8} -22Z','#fff4e2')
            s.path('M0 -52V-34M-13 -49L-9 -33M13 -49L9 -33',stroke=FUR3,sw=5)
            for e in (-1,1):
                s.path(f'M{e*11} -11C{e*17} -24 {e*34} -23 {e*38} -11C{e*32} -3 {e*17} -2 {e*11} -11Z',DK); s.path(f'M{e*14.5} -11C{e*19} -20 {e*31} -20 {e*35} -11C{e*30} -5.5 {e*19} -5 {e*14.5} -11Z','#d8ec4a')
                s.ellipse(e*25+3,-12.5,4.6,6.6,DK); s.circle(e*25+1.4,-15,1.9,'#ffffff')
            s.path('M-26 22C-26 4 -10 2 0 6C10 2 26 4 26 22C26 38 10 44 0 44S-26 38 -26 22Z','#fff4e2'); s.path('M-10 2H10C10 10 4 14 0 15C-4 14 -10 10 -10 2Z','#e8738a'); s.path('M0 15V22M0 22C-4 30 -14 30 -17 24M0 22C4 30 14 30 17 24',stroke=DK,sw=3.6)
            for a,b in ((-18,16),(-13,21),(18,16),(13,21)): s.circle(a,b,1.7,DK)
def hare(x,y,k,rot=0,flip=False):
    """a white hare in full leap to the right, one eye back on the lynx"""
    W,W2,W3='#ffffff','#cfe2f5','#a3c3e4'
    with s.at(x,y,k,rot,flip):
        # far legs
        s.path('M-58 -58C-88 -44 -120 -30 -150 -26C-162 -24 -162 -10 -150 -9C-112 -8 -70 -24 -40 -40Z',W3); s.path('M62 -66C86 -58 108 -42 122 -24C130 -14 118 -6 110 -14C92 -30 70 -44 48 -48Z',W3)
        s.circle(-88,-92,17,W); s.circle(-85,-87,13,W2)
        s.path('M-90 -80C-92 -122 -50 -136 -10 -126C24 -118 52 -112 70 -98C88 -82 82 -54 58 -46C22 -36 -24 -40 -52 -44C-78 -50 -88 -62 -90 -80Z',W); s.path('M58 -46C22 -36 -24 -40 -52 -44C-74 -49 -85 -59 -89 -72C-56 -58 0 -54 40 -64C60 -70 72 -78 78 -88C82 -70 76 -52 58 -46Z',W2)
        # near hind leg, kicked back; near front leg
        s.path('M-22 -70C-22 -98 -72 -110 -86 -84C-94 -66 -92 -50 -102 -38C-114 -26 -132 -14 -148 -8C-160 -2 -156 12 -143 10C-104 4 -62 -18 -40 -40C-28 -50 -22 -58 -22 -70Z',W); s.path('M-22 -70C-22 -58 -28 -50 -40 -40C-62 -18 -104 4 -143 10C-150 11 -154 7 -154 3C-118 -6 -84 -26 -62 -46C-46 -60 -34 -78 -34 -90C-26 -85 -22 -79 -22 -70Z',W2)
        s.path('M42 -72C62 -62 84 -44 102 -34C116 -28 112 -12 98 -15C76 -20 48 -38 30 -52Z',W); s.path('M98 -15C76 -20 48 -38 30 -52L36 -58C56 -42 80 -28 107 -20C106 -16 103 -14 98 -15Z',W2)
        # head and ears
        s.path('M70 -128C40 -160 0 -186 -26 -186C-42 -184 -30 -166 -14 -154C10 -138 38 -120 62 -112Z',W3); s.path('M-26 -186C-42 -184 -30 -166 -14 -154L0 -170C-10 -178 -20 -186 -26 -186Z','#2b2f55')
        s.path('M80 -132C62 -168 34 -206 8 -214C-8 -216 -4 -198 6 -182C22 -156 44 -132 64 -116Z',W); s.path('M70 -128C54 -158 34 -186 16 -198C22 -178 40 -148 60 -124Z','#ffb3bd'); s.path('M8 -214C-8 -216 -4 -198 6 -182L26 -204C20 -209 14 -213 8 -214Z','#2b2f55')
        s.path('M52 -104C52 -130 76 -142 98 -136C122 -130 138 -114 136 -100C134 -86 112 -78 92 -78C68 -78 52 -88 52 -104Z',W); s.path('M136 -100C134 -86 112 -78 92 -78C74 -78 60 -84 55 -93C80 -86 112 -90 136 -104Z',W2)
        s.circle(97,-114,8.5,'#1d2350'); s.circle(94,-117,3,'#ffffff'); s.path('M130 -112C138 -112 140 -106 137 -100C132 -100 128 -106 130 -112Z','#ff8fa3'); s.path('M134 -97C128 -92 122 -91 117 -92',stroke='#8fa7cc',sw=3); s.ellipse(110,-98,8,5,'#ffc6cf')

# ================================================================== window frame, curtains, sill
def bar(x,y,w,h):
    s.rect(x,y,w,h,'#fff3da'); s.rect(x,y,w*.3 if h>w else w,h if h>w else h*.3,'#ffffff'); s.rect(x+w*.74 if h>w else x,y if h>w else y+h*.74,w*.26 if h>w else w,h if h>w else h*.26,'#e2b98f')
bar(-4,340,1610,24); bar(1400,-4,26,880); bar(-4,846,1610,30)
def drape():
    """a velvet curtain, tied back at the right edge"""
    G1,G2,G3='#2fa57b','#1b7a5a','#0f5a46'; body='M1452 -4C1462 150 1486 330 1546 470C1556 500 1556 530 1548 556C1528 640 1508 770 1498 876H1606V-4Z'; s.path(body,G2); cp=s.clip(f'<path d="{body}"/>'); s.raw(f'<g clip-path="{cp}">')
    for x0,x1,x2,w,q in ((1452,1540,1492,17,G1),(1492,1556,1528,15,G1),(1536,1570,1562,14,G1),(1578,1584,1592,12,G1),(1474,1548,1512,10,G3),(1516,1564,1546,10,G3),(1560,1578,1578,9,G3)):
        s.path(f'M{x0} -6C{x0+10} 160 {x1-46} 340 {x1} 500L{x1+w*.35} 500C{x1-34} 340 {x0+w+14} 160 {x0+w*1.5} -6Z',q); s.path(f'M{x1} 520C{x1-14} 620 {x2-4} 760 {x2} 880H{x2+w*1.5}C{x2+w+2} 760 {x1+4} 620 {x1+w*.35} 520Z',q)
    s.raw('</g>'); s.path('M1534 498C1558 488 1586 486 1606 488V530C1584 526 1558 530 1540 540Z','#ffd23f'); s.path('M1537 519C1560 509 1586 507 1606 509V530C1584 526 1558 530 1540 540Z','#e0a01f'); s.path('M1550 536C1546 566 1540 590 1530 612L1552 616C1560 590 1562 566 1564 534Z','#ffd23f'); s.path('M1530 612L1524 640M1537 614L1533 644M1545 615L1543 645M1552 616L1552 642',stroke='#e0a01f',sw=5)
drape()
s.path('M-4 -4H60C58 200 40 380 14 520C30 640 40 760 44 874H-4Z','#1b7a5a'); s.path('M20 -4H38C36 200 22 380 2 510V400C12 280 20 140 20 -4ZM4 540C16 640 22 760 24 874H8C8 760 4 660 -4 580Z','#2fa57b'); s.path('M-4 500C6 504 14 508 20 512L18 540C10 536 4 534 -4 532Z','#ffd23f')
s.rect(-2,872,1604,132,s.grad('#e9a263','#d08047','#b9683a')); s.rect(-2,872,1604,8,'#f8c48a')
for y,x0 in ((906,0),(944,300),(978,60)): s.rect(-2,y,1604,3.5,'#b5673a',opacity=.55); [s.rect(x0+k*520,y-34,3.5,34,'#b5673a',opacity=.55) for k in range(4)]

# ================================================================== the globe: base
s.ellipse(676,968,404,40,'#9a5030',opacity=.55)
def band(y0,y1,r0,r1,e0,e1,cols):
    """a turned ring of the base: from height y0 to y1, half widths r0, r1, ellipse depths e0, e1"""
    d=f'M{f1(GX-r0)} {y0}A{r0} {e0} 0 0 0 {f1(GX+r0)} {y0}L{f1(GX+r1)} {y1}A{r1} {e1} 0 0 1 {f1(GX-r1)} {y1}Z'; s.path(d,lin([(0,cols[1],1),(.16,cols[0],1),(.42,cols[1],1),(.75,cols[2],1),(1,cols[3],1)],GX-r1,0,GX+r1,0)); return d
WOOD=('#d98a50','#b5653a','#8f4a30','#6b3428'); BRASS=('#fff0b0','#ffc93d','#d9922a','#a5651d')
s.ellipse(GX,CUTY,NX+14,NRY+4,'#a5651d')
s.ellipse(GX,925,392,46,'#a55c38'); band(925,952,392,402,46,48,WOOD); s.ellipse(GX,830,348,41,'#9a5434'); band(830,925,348,384,41,45,('#e09a5e','#bd6d3f','#96502f','#6f372a')); band(CUTY,830,NX+14,342,NRY+4,40,BRASS)
for k in range(91):                                                    # 91 notches run round the brass ring, one for each year
    a=2*pi*(k+.5)/91
    if sin(a)>.02: x=cos(a); y=sin(a); s.path(f'M{f1(GX+(NX+16)*x)} {f1(CUTY+8+(NRY+4)*y)}L{f1(GX+(NX+21)*x)} {f1(CUTY+32+(NRY+5)*y)}',stroke='#8a4f14',sw=4 if k%10 else 6)

# ================================================================== the globe: the world inside
DISC=f'M{f1(GX-NX)} {CUTY}A{GR} {GR} 0 1 1 {f1(GX+NX)} {CUTY}A{NX} {NRY} 0 0 1 {f1(GX-NX)} {CUTY}Z'; CP=s.clip(f'<path d="{DISC}"/>')
s.raw(f'<g clip-path="{CP}">')
s.rect(100,0,920,830,lin([(0,'#0a1c48',1),(.42,'#0e3f70',1),(.70,'#1a7a92',1),(.8,'#4fb3ae',1)],0,16,0,790))
for _ in range(60):
    x,y=R.uniform(330,910),R.uniform(170,540); (None if 480<x<790 and 226<y<300 else s.circle(x,y,R.uniform(1.6,3.2),'#d8f3ff',opacity=round(R.uniform(.45,.9),2)))
HILL=[smooth(p) for p in ([(100,560),(230,500),(330,540),(450,470),(560,535),(680,480),(800,540),(900,500),(1040,560)],[(100,600),(260,560),(420,590),(600,552),(760,590),(920,556),(1040,600)],[(100,640),(260,604),(430,628),(620,600),(800,622),(1040,596)],[(100,716),(300,672),(520,700),(740,668),(1040,712)])]
PINES=[(348,632,130),(398,622,96),(590,616,84),(636,620,104),(684,618,80),(866,640,140),(912,650,110),(826,626,90),(300,640,150),(250,640,110),(205,650,140),(960,640,120)]
s.path(HILL[0]+'V830H100Z','#1f6690'); s.path(HILL[1]+'V830H100Z','#175479')
for x,y,h in PINES: pine(x,y,h,'vb1a')
s.path(HILL[2]+'V830H100Z','#a9d3ec'); s.path(HILL[3]+'V830H100Z','#c4e3f4'); s.path(smooth([(100,780),(320,742),(560,764),(800,738),(1040,770)])+'V830H100Z','#dcf0fb')
s.ellipse(752,722,92,8,'#8fc0de'); hare(760,711,.67)
lynx(478,720,.74)
for _ in range(54):                                                    # falling snow
    x,y=R.uniform(330,915),R.uniform(180,740); (None if 480<x<790 and 226<y<300 else s.circle(x,y,R.uniform(2.6,5.2),'#ffffff',opacity=round(R.uniform(.6,1),2)))
s.raw('</g>')

# ================================================================== the frost on the glass, and the part that Chip has wiped clear
ZP=[(318,474),(326,404),(362,340),(430,286),(512,232),(604,186),(700,160),(794,158),(872,196),(922,270),(944,362),(944,460),(926,556),(894,640),(842,702),(764,740),(660,754),(560,752),(470,732),(394,686),(344,616),(320,546)]
def lumpy(P,seed,amp,k,step=2):
    """the wiped edge: the soft outline P, scaled by k about its middle, with irregular lobes"""
    q=random.Random(seed); out=[]; m=len(P)
    for i in range(m):
        a,b,c_,d=P[i-1],P[i],P[(i+1)%m],P[(i+2)%m]
        for j in range(step):
            u=j/step; x,y=(.5*(2*b[z]+(c_[z]-a[z])*u+(2*a[z]-5*b[z]+4*c_[z]-d[z])*u*u+(3*b[z]-a[z]-3*c_[z]+d[z])*u**3) for z in (0,1)); w=math.hypot(x-630,y-455); g=amp*q.uniform(-1,1); out.append((630+(x-630)*(k+g/w),455+(y-455)*(k+g/w)))
    return out
Z1=lumpy(ZP,3,11,1.0); ZONE=smooth(Z1,True); Z2=smooth(lumpy(ZP,9,13,.945),True); Z3=smooth(lumpy(ZP,21,9,.905),True)
def evenodd(d1,d2): i=s._id('c'); s.defs.append(f'<clipPath id="{i}"><path clip-rule="evenodd" d="{d1}{d2}"/></clipPath>'); return f'url(#{i})'
FR=evenodd(DISC,ZONE)
s.raw(f'<g clip-path="{CP}"><path d="{ZONE}{Z3}" fill="#9fdfe6" fill-rule="evenodd" opacity=".30"/><path d="{ZONE}{Z2}" fill="#c9f2f1" fill-rule="evenodd" opacity=".48"/></g>')      # half-melted frost
s.raw(f'<g clip-path="{FR}">')
s.rect(100,0,920,830,rgr([(0,'#ecfcf7',1),(.40,'#c3ebe8',1),(.75,'#8fd4d9',1),(1,'#58b3c2',1)],400,230,760))
s.path(HILL[1]+'V830H100Z','#93cfd4',opacity=.55)
for x,y,h in PINES: pine(x,y,h,'vb1g')
s.path(HILL[2]+'V830H100Z','#d3f1ef',opacity=.9); s.path(HILL[3]+'V830H100Z','#e6f9f6',opacity=.8)
s.raw('</g>')
def fern_def(i,n,sw,curl,seed):
    """one frost feather, 100 units long, growing upwards from 0,0"""
    q=random.Random(seed); stem=lambda t:(curl*t*t*22,-100*t); d=f'M0 0Q{curl*2} -52 {curl*22} -100'
    for k in range(1,n+1):
        t=k/(n+1); x,y=stem(t); l=44*(1-t)**.75*q.uniform(.85,1.1)+5
        for e in (-1,1):
            a=rad(-90+curl*20*t+e*q.uniform(46,56)); X,Y=x+l*cos(a),y+l*sin(a); d+=f'M{f1(x)} {f1(y)}L{f1(X)} {f1(Y)}'
            if l>24:
                for u in (.45,.72): z=l*.30*(1.2-u); b=a-e*rad(48); d+=f'M{f1(x+l*u*cos(a))} {f1(y+l*u*sin(a))}l{f1(z*cos(b))} {f1(z*sin(b))}'
    s.defs.append(f'<path id="{i}" d="{d}" fill="none" stroke="#ffffff" stroke-width="{sw}" stroke-linecap="round"/>')
fern_def('vb1f0',8,3.4,.9,1); fern_def('vb1f1',8,3.4,-.9,2); fern_def('vb1f2',7,3.6,.2,3)
s.raw(f'<g clip-path="{FR}">')
q=random.Random(5)
def fern(x,y,a,l,o=1): s.raw(f'<use href="#vb1f{q.randrange(3)}" transform="translate({f1(x)} {f1(y)}) rotate({f1(a+90)}) scale({l:.2f})" opacity="{o:.2f}"/>')
CALM=((270,40,486,212),(190,190,470,360))              # no feathers behind words and beads
for k in range(32):                                                    # feathers of ice grow inwards from the rim
    a=k*11.25+q.uniform(-3,3); r=GR+6; x,y=GX+r*cos(rad(a)),GY+r*sin(rad(a)); l=q.uniform(1.0,1.75); b=a+180+q.uniform(-16,16)
    while l>.45 and any(x0-14<x+100*l*u*cos(rad(b))<x1+14 and y0-14<y+100*l*u*sin(rad(b))<y1+14 for u in (.4,.7,1) for x0,y0,x1,y1 in CALM): l-=.1
    if l>.62: fern(x,y,b,l,q.uniform(.8,1))
for i in range(0,len(Z1),2):                                           # small needles of ice along the edge
    x,y=Z1[i]; a=math.degrees(math.atan2(y-455,x-630))
    if not any(x0-30<x+40*cos(rad(a))<x1+30 and y0-10<y+40*sin(rad(a))<y1+10 for x0,y0,x1,y1 in CALM): fern(x,y,a+q.uniform(-25,25),q.uniform(.34,.66))
s.raw('</g>')
s.path(ZONE,stroke='#ffffff',sw=6.5)
for k,(r0,a0,a1,w,o) in enumerate(((232,-34,30,13,.34),(262,-22,40,8,.30),(286,-30,8,6,.42),(204,-10,34,6,.26),(300,14,38,9,.30))):     # streaks left by the cloth
    s.path(f'M{f1(640+r0*cos(rad(a0)))} {f1(452+r0*sin(rad(a0)))}A{r0} {r0} 0 0 1 {f1(640+r0*cos(rad(a1)))} {f1(452+r0*sin(rad(a1)))}',stroke='#bfeef2',sw=w,opacity=o)
for x,y,l,w in ((436,716,34,7),(520,744,50,8.5),(606,752,26,6),(702,748,44,8),(806,722,30,6.5)):                                       # drops run down from the wiped edge
    s.path(f'M{x} {y}C{x-1} {y+l*.45} {x-w} {y+l-w*1.5} {x-w} {y+l}A{w} {w} 0 0 0 {x+w} {y+l}C{x+w} {y+l-w*1.5} {x+1} {y+l*.45} {x} {y}Z','#5dbdd2'); s.circle(x-w*.3,y+l,w*.36,'#ffffff')

# ================================================================== five rival rules, drawn on the glass as strings of ten beads: ten years
def strand(x0,y0,w,fs,sw,r,order,last=1.35):
    for i in order:
        f,q=fs[i],RULE[i]; pts=[(x0+w*k/30,y0+f(k/30)) for k in range(31)]; s.path(smooth(pts),stroke='#0a2348',sw=sw+7)
    for i in order:
        f,q=fs[i],RULE[i]; pts=[(x0+w*k/30,y0+f(k/30)) for k in range(31)]; s.path(smooth(pts),stroke=q,sw=sw)
    for i in order:
        f,q=fs[i],RULE[i]
        for j in range(1,11): t=j/10; x,y=x0+w*t,y0+f(t); z=r*(last if j==10 else 1); s.circle(x,y,z+3.4,'#0a2348'); s.circle(x,y,z,q); s.circle(x-z*.3,y-z*.32,z*.34,'#ffffff',opacity=.85)
WAVE=lambda t:-30*sin(2*pi*t)*min(1,2.5*t)
FAN=[(lambda t,A=A,e=e,w=w,g=g:WAVE(t)+A*t**e+w*sin(g*pi*t)*t) for A,e,w,g in ((-262,1.30,8,3),(-176,1.40,-7,3.2),(-98,1.5,6,3),(-18,1.5,-6,3),(64,1.45,6,3.2))]
strand(376,466,474,FAN,10.5,9,(0,4,1,3,2))
def dot(x,y,r): s.circle(x,y,r+5,'#0a2348'); s.circle(x,y,r,'#ffffff'); s.circle(x,y,r*.5,'#0a2348')
dot(376,466,19)
SAME=[lambda t,o=o:-150*t+46*t*t-26*sin(pi*t)+o*min(1,t*7) for o in (-17,-8.5,0,8.5,17)]
strand(214,336,236,SAME,8.5,4.6,(0,1,2,3,4),1); dot(214,336,14)

# glass: rim, highlights
s.path(f'M{f1(GX-NX)} {CUTY}A{GR} {GR} 0 1 1 {f1(GX+NX)} {CUTY}',stroke='#eafffb',sw=9); s.path(f'M{f1(GX-NX+4)} {CUTY-6}A{GR-9} {GR-9} 0 1 1 {f1(GX+NX-4)} {CUTY-6}',stroke='#5fb3c4',sw=5,opacity=.7)
arc=lambda r,a,b:f'M{f1(GX+r*cos(rad(a)))} {f1(GY+r*sin(rad(a)))}A{r} {r} 0 0 1 {f1(GX+r*cos(rad(b)))} {f1(GY+r*sin(rad(b)))}'
def crescent(a,b,r,w,col,op=None):
    p_=[(r-w*sin(pi*k/16),a+(b-a)*k/16) for k in range(17)]; s.poly([(GX+r*cos(rad(a+(b-a)*k/16)),GY+r*sin(rad(a+(b-a)*k/16))) for k in range(17)]+[(GX+u*cos(rad(v)),GY+u*sin(rad(v))) for u,v in p_[::-1]],col,opacity=op)
crescent(-42,44,GR-7,40,'#2f8fa6',.38); crescent(231,250,GR-34,12,'#ffffff'); crescent(253,258,GR-34,9,'#ffffff')

# ================================================================== the brass plate
PY_=876
s.rect(GX-262,PY_+5,524,72,'#7a4218',r=16); s.rect(GX-262,PY_,524,72,'#ffc93d',r=16); s.path(f'M{GX+262} {PY_+34}V{PY_+56}a16 16 0 0 1 -16 16H{GX-246}a16 16 0 0 1 -14 -9C{GX-60} {PY_+66} {GX+180} {PY_+60} {GX+262} {PY_+34}Z','#eba92a'); s.rect(GX-254,PY_+7,508,58,'none',r=11,stroke='#c98a1f',sw=4)
for e in (-1,1): s.circle(GX+e*238,PY_+36,6.5,'#a5651d'); s.circle(GX+e*238-1.6,PY_+34,2.4,'#ffe9a8')
s.label(GX,PY_+36,'91 years of hares and lynx',size=36,color='#4a230c',weight=800)

# ================================================================== words on the frost
s.label(650,253,'five rival rules',size=38,color='#ffffff',weight=800)
s.label(380,164,'they agree',size=38,color='#083e50',weight=800)

# ================================================================== things on the sill
def book(x0,x1,y0,y1,col,band_,tops=True):
    d,l=darken(col,.28),lighten(col,.22)
    if tops: s.poly([(x0+22,y0-20),(x1-10,y0-20),(x1,y0),(x0+4,y0)],l)
    s.path(f'M{x0+12} {y0}H{x1-6}a6 6 0 0 1 6 6V{y1-6}a6 6 0 0 1 -6 6H{x0+12}Q{x0-6} {(y0+y1)/2} {x0+12} {y0}Z',col); s.path(f'M{x0+6} {y1-(y1-y0)*.36}H{x1}V{y1-6}a6 6 0 0 1 -6 6H{x0+12}Q{x0+6} {y1-10} {x0+5} {y1-(y1-y0)*.36}Z',d); s.path(f'M{x0+22} {y0+9}H{x1-90}',stroke=l,sw=5)
    for u in band_: s.rect(x0+(x1-x0)*u,y0,13,y1-y0,'#ffd23f'); s.rect(x0+(x1-x0)*u,y1-(y1-y0)*.36,13,(y1-y0)*.36,'#d9962a')
s.path('M1050 944C1160 962 1420 962 1470 940L1450 922H1060Z','#9a5030',opacity=.6)
book(1040,1378,884,946,'#e8446a',(.10,.86),False); book(1062,1352,830,884,'#0f9c97',(.14,.80))
def marker(x,y,k,rot,col):
    with s.at(x,y,k,rot):
        s.path('M-7 -66L-3 -84H3L7 -66Z',col); s.rect(-10,-68,20,16,'#fff3da',r=4); s.rect(-12,-54,24,96,col,r=6); s.rect(3,-54,9,96,darken(col,.22),r=4); s.path('M-7 -44V28',stroke=lighten(col,.5),sw=4); s.rect(-12,36,24,12,darken(col,.35),r=5)
s.ellipse(1452,972,86,14,'#9a5030',opacity=.55)
for x,y,r_,q in ((1414,902,-15,RULE[0]),(1434,896,-5,RULE[1]),(1454,898,5,RULE[2]),(1474,904,14,RULE[3])): marker(x,y,1.12,r_,q)
s.path('M1386 868H1500L1492 962Q1490 974 1478 974H1408Q1396 974 1394 962Z','#dff6f8',opacity=.42); s.path('M1386 868H1500L1492 962Q1490 974 1478 974H1408Q1396 974 1394 962Z',stroke='#ffffff',sw=6); s.path('M1402 884L1408 950',stroke='#ffffff',sw=9); s.path('M1476 884L1470 958',stroke='#8fd0da',sw=7,opacity=.7)

def sprig(x,y,l,a,k=1.0):
    ux,uy=cos(rad(a)),sin(rad(a)); s.path(f'M{f1(x)} {f1(y)}L{f1(x+ux*l)} {f1(y+uy*l)}',stroke='#6b3a22',sw=8*k)
    for col,o,w in (('#0f5a46',7,8),('#1f8a63',0,7.5),('#4fbf8c',-2,3)):
        d=''
        for i in range(int(l/9)):
            u=i/(l/9); px,py=x+ux*l*u,y+uy*l*u; n=(38*(1-u*.62)+8)*k
            for e in (-1,1): b=rad(a+e*(52-u*14)); d+=f'M{f1(px)} {f1(py+o*.6)}l{f1(n*cos(b))} {f1(n*sin(b)*.8+o*.4)}'
        s.path(d,stroke=col,sw=w*k)
def cone(x,y,k,rot):
    with s.at(x,y,k,rot):
        s.ellipse(8,34,50,12,'#8a4226',opacity=.5); s.path('M-46 4C-40 -34 20 -40 52 0C20 40 -40 38 -46 4Z','#7a3f20')
        for j,(cx,n,h) in enumerate(((36,2,16),(22,3,18),(6,4,19),(-10,4,19),(-26,3,18),(-38,2,14))):
            for i in range(n): yy=(i-(n-1)/2)*h; s.path(f'M{cx+9} {yy-h*.62}Q{cx-13} {yy} {cx+9} {yy+h*.62}Q{cx+15} {yy} {cx+9} {yy-h*.62}Z','#c98246' if yy<4 else '#a5602f'); s.path(f'M{cx-1} {yy-4}Q{cx-4} {yy} {cx-1} {yy+4}',stroke='#f0b77a',sw=3)
sprig(-14,1010,190,-24); sprig(-20,960,120,-42,.9); cone(126,962,.86,-14)
# ================================================================== Chip, the careful scientist, wipes the glass
ZC=272; kc=ZC/200; HX,HY=1204,599; VI='#8f55f5'; ARM=darken(VI,.12)
s.ellipse(HX+6,824,128,10,'#4b2a99',opacity=.5)
CLX,CLY=938,490                                                       # the cloth
s.arm(HX+.47*ZC,HY+.10*ZC,HX+.80*ZC,HY+.10*ZC,HX+.66*ZC,HY-.30*ZC,ZC,VI)
s.chip(HX,HY,ZC,color=VI,shoes='#ffd23f',mood='joy',arms=False,shadow=False,look=(-7,-1))
with s.at(HX,HY,kc):                                                   # round glasses
    for e in (-1,1): s.circle(e*24-1,-15,24,'none',stroke='#ffb81f',sw=6); s.path(f'M{e*24+7} -31q7 5 8 13',stroke='#ffffff',sw=4)
    s.path('M-1 -17Q-1 -21 0 -17M-49 -17L-56 -20M47 -17L56 -20',stroke='#ffb81f',sw=6)
mx,my=HX+.66*ZC,HY-.30*ZC; marker(mx+2,my-8,1.12,14,RULE[4])
def hand(x,y,k,rot,flip=False):
    """an open glove seen from the back, fingers pointing left"""
    with s.at(x,y,k,rot,flip):
        s.path('M-6 13C-2 22 -14 30 -20 24C-24 19 -16 12 -12 8Z','#ffffff'); s.circle(0,0,17.5,'#ffffff')
        for v,l in ((-11,21),(-3.8,26),(3.4,25),(10.4,20)): s.rect(-l-4,v-3.9,l+4,7.8,'#ffffff',r=3.9)
        for v,l in ((-7.4,20),(-.2,23),(6.9,19)): s.line(-l,v,-9,v,'#cfc6ea',2.4)
        s.path('M-4 17a17.5 17.5 0 0 0 21 -14',stroke='#d9d3ee',sw=5)
def grip(x,y,k,rot):
    """a glove closed round something upright"""
    with s.at(x,y,k,rot):
        s.circle(4,1,16.5,'#ffffff'); s.path('M-4 16a16.5 16.5 0 0 0 23 -10',stroke='#d9d3ee',sw=5)
        for v in (-11,-3.8,3.4,10.4): s.rect(-16,v-3.8,24,7.6,'#ffffff',r=3.8)
        for v in (-7.4,-.2,6.9): s.line(-12,v,4,v,'#cfc6ea',2.4)
def cloth(x,y,k,rot):
    with s.at(x,y,k,rot):
        d='M-62 -34C-50 -56 -20 -50 0 -52C24 -54 52 -52 62 -34C70 -18 58 -4 64 14C70 34 56 52 34 48C14 44 0 56 -20 52C-44 48 -66 50 -68 28C-70 10 -56 0 -62 -34Z'; s.raw('<g transform="translate(-1 9)">'); s.path(d,'#0a2348',opacity=.28); s.raw('</g>'); s.path(d,'#ffd23f'); cp=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">')
        for v in (-44,-14,16,46): s.path(f'M{v} -70Q{v+8} 0 {v-4} 70',stroke='#ff8f3a',sw=8)
        for v in (-30,-2,26): s.path(f'M-80 {v}Q0 {v+9} 80 {v-3}',stroke='#fff6d8',sw=6)
        s.path('M20 -60C44 -30 40 20 14 60H90V-60Z','#c26a1c',opacity=.28); s.raw('</g>'); s.path('M-40 -30C-26 -20 -24 0 -34 18M30 -34C20 -18 22 4 34 20',stroke='#d98a1c',sw=5)
s.arm(HX-.47*ZC,HY+.10*ZC,HX-.86*ZC,HY+.16*ZC,CLX+8,CLY+6,ZC,VI); cloth(CLX,CLY,.88,-14); hand(CLX+14,CLY+6,1.5,18)
for x,y,z,r_ in ((936,566,9,20),(918,598,6,50),(944,612,7,10),(926,644,5,70),(950,658,6,30),(910,552,5,0)):   # crumbs of frost
    with s.at(x,y,z/10,r_): s.poly([(-10,2),(-4,-9),(8,-7),(10,4),(0,9)],'#ffffff'); s.poly([(8,-7),(10,4),(0,9),(2,0)],'#a5d8e6')
grip(mx,my,1.42,10)
s.speech(1236,212,'Look here next!',tail=(-6,214),size=50,maxw=520,color=INK)
s.save('/home/user/sky-book/art/vermont-bongard-1.svg')
