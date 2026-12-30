import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A moon base, not a kitchen. The program on the screen is built only from the words in its two lists:
# pink blocks = moves, yellow blocks = things that are here. The robot is running step 2: the shut fridge is being opened, the salmon waits.
s=Scene('georgia-tech-garg-1','mint-morning',title='A robot runs a plan written as a program',
  desc='Inside a round moon base, a big orange robot holds up a whole salmon with one arm and pulls open the door of a small blue fridge with the other. Beside it, Chip has just finished writing the plan on a tall glowing screen: two lists on top, three steps below, and step 2 is lit up.')
c=s.c; INK=c.ink; PI=math.pi
PINK,YEL,BLUE='#ff7fa0','#ffd23f','#3a6ff7'
ORA,CREAM,DARK='#ff9a1f','#fff1da','#173a5c'

# ------------------------------------------------------------------ helpers
def lerp(a,b,t): return a+(b-a)*t
def ahead(a,b,t): return (lerp(a[0],b[0],t),lerp(a[1],b[1],t))
def fade(col,o1,o2,cx=.5,cy=.5,r=.5,mid=None):
    i=s._id('f'); m=f'<stop offset="{mid[0]}" stop-color="{col}" stop-opacity="{mid[1]}"/>' if mid else ''
    s.defs.append(f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}"><stop offset="0" stop-color="{col}" stop-opacity="{o1}"/>{m}<stop offset="1" stop-color="{col}" stop-opacity="{o2}"/></radialGradient>'); return f'url(#{i})'
def lfade(col,o1,o2,x1=0,y1=0,x2=0,y2=1):
    i=s._id('l'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o1}"/><stop offset="1" stop-color="{col}" stop-opacity="{o2}"/></linearGradient>'); return f'url(#{i})'
def limb(a,b,w1,w2,col,shade=.2,hi=.5,band=None,dk=None):
    """a tapered arm segment, lit from the top left"""
    an=math.atan2(b[1]-a[1],b[0]-a[0]); nx,ny=-math.sin(an),math.cos(an)
    if nx*.7+ny<0: nx,ny=-nx,-ny
    q=lambda p,w,t:(p[0]+nx*w/2*t,p[1]+ny*w/2*t)
    s.poly([q(a,w1,-1),q(b,w2,-1),q(b,w2,1),q(a,w1,1)],col); s.poly([q(a,w1,.2),q(b,w2,.2),q(b,w2,1),q(a,w1,1)],dk or darken(col,shade))
    if band:
        for t in band[1:]:
            m,n=ahead(a,b,t),ahead(a,b,t+.09); w,v=lerp(w1,w2,t),lerp(w1,w2,t+.09); s.poly([q(m,w,-1),q(n,v,-1),q(n,v,1),q(m,w,1)],band[0]); s.poly([q(m,w,.2),q(n,v,.2),q(n,v,1),q(m,w,1)],darken(band[0],shade))
    m,n=ahead(a,b,.2),ahead(a,b,.62); s.line(*q(m,lerp(w1,w2,.2),-.62),*q(n,lerp(w1,w2,.62),-.62),lighten(col,hi) if col!=CREAM else '#ffffff',w2*.13)
def ball(x,y,r,col,cap=None,shade=.26,dk=None):
    s.circle(x,y,r,dk or darken(col,shade)); s.circle(x-r*.06,y-r*.07,r*.91,col); s.path(f'M{f1(x-r*.66)} {f1(y-r*.18)}A{f1(r*.7)} {f1(r*.7)} 0 0 1 {f1(x-r*.12)} {f1(y-r*.68)}',stroke=lighten(col,.5),sw=max(3,r*.11))
    if cap: s.circle(x,y,r*.48,darken(cap,.3)); s.circle(x-r*.03,y-r*.04,r*.42,cap); s.circle(x-r*.03,y-r*.04,r*.15,darken(cap,.45))
def stroke2(d,w,col,shade=.22,hi=True):
    """a thick bent finger or cable with a dark lower edge"""
    s.path(d,stroke=darken(col,shade),sw=w); s.raw(f'<g transform="translate({f1(-w*.07)} {f1(-w*.1)})">'); s.path(d,stroke=col,sw=round(w*.78,1)); s.raw('</g>')

# ------------------------------------------------------------------ the round room
s.rect(-2,-2,1604,1004,s.grad('#b5f5dc','#86e3c6','#4fbf9f',angle=8))
FL=lambda x:772+34*((x-820)/800)**2                                  # where the wall meets the floor
def arcband(y0,y1,k0,k1,col):                                       # a band round the wall
    s.path(f'M-5 {y0+k0}Q820 {y0-k0} 1605 {y0+k0}V{y1+k1}Q820 {y1-k1} -5 {y1+k1}Z',col)
for x in (-60,150,360,1370,1500,1640): s.path(f'M{x} -5Q{x+(x-820)*.03:.0f} 400 {x} 820',stroke='#5cc7a9',sw=7); s.path(f'M{x+6} -5Q{x+6+(x-820)*.03:.0f} 400 {x+6} 820',stroke='#c9f8e6',sw=4)
arcband(700,830,14,20,'#2f9f86'); arcband(700,712,14,14,'#7fe0c3')
for k in range(-1,22): x=k*78; s.rect(x,738+22*((x-820)/800)**2,44,13,'#1f7f6d',r=6.5)

# the tall screen hangs on the curved left wall: it narrows towards the right. Its glow lies on the wall, behind the window ring
X0,X1,TL,TR,BL,BR=34,540,34,66,846,806
def sl(y): return lerp((TR-TL)/(X1-X0),(BR-BL)/(X1-X0),(y-TL)/(BL-TL))          # slope of a row that starts at height y
def pane(g,fill,r=26,**k):
    a,b=X0-g,X1+g; p=[(a,TL-g),(b,TR-g),(b,BR+g),(a,BL+g)]; d=''
    for i in range(4):
        (x0,y0),(x1,y1),(x2,y2)=p[i-1],p[i],p[(i+1)%4]; u=math.hypot(x0-x1,y0-y1); v=math.hypot(x2-x1,y2-y1)
        d+=f'{"L" if d else "M"}{f1(x1+(x0-x1)*r/u)} {f1(y1+(y0-y1)*r/u)}Q{f1(x1)} {f1(y1)} {f1(x1+(x2-x1)*r/v)} {f1(y1+(y2-y1)*r/v)}'
    s.path(d+'Z',fill,**k)
cg=s.clip('<rect x="-5" y="-5" width="700" height="706"/>'); s.raw(f'<g clip-path="{cg}">')
for g,o in ((86,.2),(64,.26),(44,.4)): pane(g,'#fffce0',r=40+g*.6,opacity=o)
s.raw('</g>')

# the big round window
WX,WY,WR=935,338,392
s.circle(WX+12,WY+18,WR+50,'#2f9f86',opacity=.55)
s.circle(WX,WY,WR+44,'#b9c4ea'); s.circle(WX-4,WY-5,WR+38,'#f4f6ff'); s.circle(WX,WY,WR+8,'#8d97cf')
cp=s.clip(f'<circle cx="{WX}" cy="{WY}" r="{WR}"/>'); s.raw(f'<g clip-path="{cp}">')
s.rect(WX-WR,WY-WR,2*WR,2*WR,s.grad('#0a1040','#17257e','#4a49b8'))
R=random.Random(11)
s.raw('<g fill="#ffffff">'+''.join(f'<circle cx="{f1(R.uniform(545,1325))}" cy="{f1(R.uniform(0,470))}" r="{f1(R.choice((1.6,2,2.4,3.2)))}" opacity="{f1(R.uniform(.55,1))}"/>' for _ in range(95))+'</g>')
def spark(x,y,z,col='#fff6c9'): s.path(f'M{x} {y-z}Q{x+z*.12:.1f} {y-z*.12:.1f} {x+z} {y}Q{x+z*.12:.1f} {y+z*.12:.1f} {x} {y+z}Q{x-z*.12:.1f} {y+z*.12:.1f} {x-z} {y}Q{x-z*.12:.1f} {y-z*.12:.1f} {x} {y-z}Z',col)
for a in ((600,60,12),(1108,48,12),(1290,322,14),(845,300,9),(930,52,8)): spark(*a)
# Earth
EX,EY,ER=1212,170,84
s.circle(EX,EY,ER+34,fade('#7fd0ff',.55,0,mid=(.68,.5))); s.circle(EX,EY,ER,'#2f8cff')
ce=s.clip(f'<circle cx="{EX}" cy="{EY}" r="{ER}"/>'); s.raw(f'<g clip-path="{ce}">')
s.path(f'M{EX-70} {EY-58}Q{EX-30} {EY-92} {EX+4} {EY-66}Q{EX+22} {EY-46} {EX-2} {EY-36}Q{EX-16} {EY-22} {EX-24} {EY-6}Q{EX-34} {EY-18} {EX-52} {EY-20}Q{EX-84} {EY-30} {EX-70} {EY-58}Z','#37cf8c')
s.path(f'M{EX-20} {EY+4}Q{EX+8} {EY-6} {EX+24} {EY+14}Q{EX+36} {EY+30} {EX+16} {EY+48}Q{EX+4} {EY+74} {EX-8} {EY+70}Q{EX-20} {EY+40} {EX-28} {EY+26}Q{EX-34} {EY+10} {EX-20} {EY+4}Z','#37cf8c')
s.path(f'M{EX+48} {EY-44}Q{EX+80} {EY-50} {EX+90} {EY-16}Q{EX+70} {EY-2} {EX+54} {EY-18}Q{EX+38} {EY-32} {EX+48} {EY-44}Z','#37cf8c')
for d,w in ((f'M{EX-84} {EY-4}Q{EX-50} {EY+10} {EX-24} {EY-2}',11),(f'M{EX-10} {EY-50}Q{EX+26} {EY-62} {EX+58} {EY-50}',10),(f'M{EX+18} {EY+4}Q{EX+50} {EY-4} {EX+72} {EY+10}',12),(f'M{EX-60} {EY+44}Q{EX-34} {EY+36} {EX-10} {EY+50}',10)): s.path(d,stroke='#ffffff',sw=w)
s.path(f'M{EX+30} {EY-ER}A{ER} {ER} 0 0 1 {EX-10} {EY+ER}A{ER*1.25} {ER*1.25} 0 0 0 {EX+30} {EY-ER}Z','#0d1f6b',opacity=.5); s.raw('</g>')
s.path(f'M{EX-66} {EY-26}A70 70 0 0 1 {EX-26} {EY-66}',stroke='#d7f0ff',sw=7)
# the moon
s.path('M530 470L600 420L650 452L720 392L790 446L850 414L930 460L1010 420L1090 452L1160 404L1230 448L1290 418L1340 450V760H530Z','#5a52ab')
s.path('M720 392L790 446L760 470L735 440Z','#443d92'); s.path('M1160 404L1230 448L1200 470L1172 436Z','#443d92'); s.path('M600 420L650 452L630 470L610 446Z','#443d92')
s.path('M520 492Q620 452 740 484T980 480T1200 478T1350 470V770H520Z','#8278cc'); s.path('M520 492Q620 452 740 484T980 480T1200 478T1350 470',stroke='#a89fe6',sw=5)
s.path('M520 560Q640 520 760 556T1040 560T1350 530V770H520Z','#a69ce0'); s.path('M520 560Q640 520 760 556T1040 560T1350 530',stroke='#cbc4f5',sw=6)
def crater(x,y,w):
    s.ellipse(x,y,w,w*.3,'#d6d0f8'); s.ellipse(x+w*.02,y+w*.035,w*.86,w*.235,'#6f65bb'); s.path(f'M{f1(x-w*.80)} {f1(y+w*.09)}Q{f1(x)} {f1(y+w*.38)} {f1(x+w*.84)} {f1(y+w*.07)}Q{f1(x)} {f1(y+w*.17)} {f1(x-w*.80)} {f1(y+w*.09)}Z','#8f86d3')
crater(690,630,72); crater(585,585,34); crater(1262,640,60); crater(850,590,30); crater(1190,582,26); crater(812,520,20); crater(1100,512,24); crater(600,512,16)
# a crew member out for a drive
s.raw('<g transform="translate(1262 482) scale(.86)">')
s.path('M-52 -6L-40 -26H34L52 -6Z','#ff5a7a'); s.path('M10 -26H34L52 -6H20Z','#d13b66'); s.path('M30 -26L46 -52',stroke='#f4f6ff',sw=5)
s.path('M-22 -28C-24 -54 14 -54 12 -28Z','#ffffff'); s.path('M10 -40L34 -40',stroke='#ffffff',sw=9); s.path('M-16 -44L-36 -66',stroke='#ffffff',sw=9); s.circle(-37,-68,6,'#ff9a1f')
s.circle(-4,-62,19,'#ffffff'); s.ellipse(1,-61,12,10.5,'#ffb52e'); s.path('M-5 -65a9 8 0 0 1 6 -4',stroke='#fff6d8',sw=3); s.path('M-56 -4H56',stroke='#f4f6ff',sw=7)
for x in (-38,36): s.circle(x,6,18,'#2b2a63'); s.circle(x,6,8.5,'#ff9a1f')
s.raw('</g>')
s.path('M560 60L700 -60H800L545 200Z','#ffffff',opacity=.07); s.path('M560 250L850 -60H880L560 300Z','#ffffff',opacity=.07)
s.raw('</g>')
for k in range(20):
    a=2*PI*(k+.5)/20; x,y=WX+(WR+24)*math.cos(a),WY+(WR+24)*math.sin(a)
    if y>10: s.circle(x+1.5,y+2.5,8.5,'#8d97cf'); s.circle(x,y,7.5,'#dfe5fb')

# ------------------------------------------------------------------ floor
d='M-5 '+f1(FL(-5))+''.join(f'L{x} {f1(FL(x))}' for x in range(40,1610,40))+'V1005H-5Z'
s.path(d,s.grad('#ffd9a3','#ffb978'))
for y,k in ((822,46),(888,66),(968,96)): s.path(f'M-5 {y+k*.52:.0f}Q820 {y-k*.52:.0f} 1605 {y+k*.52:.0f}',stroke='#f09a5c',sw=5)
for k in range(-9,10):
    x0=820+k*96; x1=820+k*210; s.line(x0,FL(x0) if abs(x0)<1700 else 800,x1,1005,'#f09a5c',5)
s.path('M'+'L'.join(f'{x} {f1(FL(x)+(0 if i<41 else 14))}' for i,x in enumerate(list(range(0,1641,40))+list(range(1640,-1,-40))))+'Z','#c96f4a',opacity=.55)

# ------------------------------------------------------------------ pipes, top right
s.pipe([(1286,-20),(1286,34),(1610,34)],'#ff7fa0',30); s.pipe([(1338,84),(1405,84),(1405,-20)],'#ffd23f',22)
s.circle(1337,88,31,'#2f9f86',opacity=.6); s.circle(1332,83,30,'#8d97cf'); s.circle(1331,82,27,'#f4f6ff'); s.path('M1316 92A18 18 0 0 1 1346 72',stroke='#2fd6a0',sw=6); s.path('M1331 82L1340 68',stroke='#d13b66',sw=5); s.circle(1331,82,4.5,NIGHT)

# ------------------------------------------------------------------ space suit on a hook
def suit(x,y,k=1):
    with s.at(x,y,k):
        s.path('M0 -62V-2',stroke='#40578f',sw=8); s.rect(-16,-84,32,26,'#40578f',r=8)
        s.rect(-70,96,140,170,'#8fa3dd',r=22)
        for sx in (-1,1):
            limb((sx*33,250),(sx*35,350),62,58,'#ffffff',dk='#d5dcf5')
        s.path('M-78 150Q-78 122 -46 120H46Q78 122 78 150L66 262Q64 282 42 282H-42Q-64 282 -66 262Z','#ffffff'); s.path('M28 120H46Q78 122 78 150L66 262Q64 282 42 282H4Q38 230 28 120Z','#d5dcf5')
        s.rect(-66,252,132,16,'#ff7a2f'); s.rect(28,252,38,16,'#d9551f')
        s.rect(-40,164,80,62,'#3a6ff7',r=10); s.rect(-30,174,34,22,'#c9f8e6',r=4); s.circle(20,182,7,'#ff5a7a'); s.circle(20,204,7,'#ffd23f'); s.rect(-30,204,34,8,'#9fc0ff',r=4)
        for sx in (-1,1):
            s.circle(sx*63,146,28,'#ffffff' if sx<0 else '#d5dcf5'); e=92 if sx<0 else 118; limb((sx*63,146),(sx*e,226),52,44,'#ffffff',dk='#d5dcf5'); ball(sx*e,226,23,'#ffffff',dk='#d5dcf5'); limb((sx*e,226),(sx*(e-6),300),44,40,'#ffffff',dk='#d5dcf5',band=('#ff7a2f',.30)); s.circle(sx*(e-7),316,23,'#ff7a2f')
        s.rect(-42,106,84,20,'#ff7a2f',r=9); s.rect(16,106,26,20,'#d9551f',r=9)
        s.circle(0,56,62,'#d5dcf5'); s.circle(-4,52,57,'#ffffff'); s.rect(-70,40,20,40,'#ff7a2f',r=8); s.rect(50,40,20,40,'#d9551f',r=8)
        s.path('M-46 60Q-46 20 0 20T46 60Q46 92 0 92T-46 60Z',s.grad('#ffd873','#ff9a1f',angle=50)); s.path('M-32 58Q-32 36 -10 32',stroke='#fff6d8',sw=8); s.circle(24,76,5,'#fff6d8')
suit(1506,136,1.1)

# ------------------------------------------------------------------ the small fridge, its door just opening
s.poly([(1338,850),(1412,924),(1372,1005),(930,1005)],lfade('#fffdf0',1,.18,1,0,0,1))
FX0,FX1,FT,FB=1336,1580,476,884
s.ellipse(1462,892,150,20,'#a8593f',opacity=.55)
for x in (1362,1532): s.rect(x,876,34,20,'#17306e',r=5)
s.rect(FX0,FT,FX1-FX0,FB-FT,'#2450c4',r=34); s.path(f'M{FX0+34} {FT}H{FX1-34}a34 34 0 0 1 34 34V{FT+40}H{FX0}V{FT+34}a34 34 0 0 1 34 -34Z','#5f8dff')
# inside, seen through the gap
s.rect(FX0+12,FT+22,120,FB-FT-40,'#e9fdff',r=18); s.rect(FX0+12,FT+22,20,FB-FT-40,'#9fe6f2',r=10)
for y in (590,690,790): s.rect(FX0+16,y,100,9,'#7fcfe6',r=4)
s.ellipse(1360,690,104,262,fade('#f2feff',1,0,mid=(.4,.6)))
# ------------------------------------------------------------------ lamp on the fridge
def lamp(x,y,k=1):
    """a desk lamp; x,y = foot"""
    with s.at(x,y,k):
        s.path('M-52 0Q-52 -26 -18 -28H18Q52 -26 52 0Z','#ff5a86'); s.path('M10 -28H18Q52 -26 52 0H14Q24 -14 10 -28Z','#c93a72'); s.path('M-38 -10q4 -9 16 -10',stroke='#ffb3c8',sw=5)
        s.path('M0 -26L34 -92L-14 -148',stroke='#8d1f58',sw=13); s.path('M-2 -27L31 -92L-16 -147',stroke='#ff7fa0',sw=8); s.circle(33,-92,11,'#ffd23f'); s.circle(33,-92,4.5,'#a86a00')
        s.circle(-62,-112,74,fade('#fff3a8',.85,0,mid=(.45,.5)))
        with s.at(-26,-152,1,40):
            s.circle(0,44,22,'#fff6c9'); s.path('M-17 -26H17L52 40Q0 60 -52 40Z','#ff5a86'); s.path('M4 -26H17L52 40Q36 48 16 50Q18 10 4 -26Z','#c93a72'); s.rect(-19,-40,38,18,'#ffd23f',r=7); s.path('M-20 -8L-36 26',stroke='#ffb3c8',sw=6)
lamp(1402,474,.98)

# the door swings towards us on its right edge
s.path('M1388 498Q1388 463 1414 462V925Q1388 924 1388 892Z','#c9d8ff')
s.path('M1412 462H1420L1550 474Q1580 477 1580 508V852Q1580 884 1550 887L1420 925H1412Q1402 925 1402 900V487Q1402 462 1412 462Z',BLUE)
s.path('M1580 700V852Q1580 884 1550 887L1420 925H1412Q1402 925 1402 900V878Q1504 852 1580 700Z','#2450c4'); s.path('M1558 475.5Q1580 480 1580 508V852Q1580 878 1560 886Z','#2450c4')
s.path('M1418 552V506Q1418 484 1440 485L1482 488',stroke='#9dbcff',sw=9)
# door handle
s.rect(1430,566,16,24,'#8fa3dd',r=4); s.rect(1430,706,16,24,'#8fa3dd',r=4)
s.rect(1436,556,24,186,'#9aa9dc',r=12); s.rect(1436,556,15,186,'#eef3ff',r=7.5)
# snowflake and magnets
def flake(x,y,r,col,w):
    d=''
    for k in range(3):
        a=PI*k/3; ca,sa=math.cos(a),math.sin(a); d+=f'M{f1(x-r*ca)} {f1(y-r*sa)}L{f1(x+r*ca)} {f1(y+r*sa)}'
        for sg in (-1,1):
            px,py=x+sg*r*.58*ca,y+sg*r*.58*sa
            for t in (-.75,.75): d+=f'M{f1(px)} {f1(py)}L{f1(px+sg*r*.36*math.cos(a+t))} {f1(py+sg*r*.36*math.sin(a+t))}'
    s.path(d,stroke=col,sw=w)
flake(1522,560,31,'#d9fbff',6.6)

# ------------------------------------------------------------------ the robot
NAVY,NAV2='#2b2f7a','#454aa8'
s.ellipse(1010,934,232,24,'#a8593f',opacity=.6)
# tracks
s.rect(838,822,336,112,'#17184f',r=56); s.raw('<rect x="838" y="822" width="336" height="112" rx="56" fill="none" stroke="#0e0f38" stroke-width="17" stroke-dasharray="15 11"/>')
s.rect(854,838,304,80,NAV2,r=40); s.rect(854,876,304,42,'#34388f',r=21)
for x in (896,966,1036,1108): ball(x,880,27,ORA,CREAM)
s.path('M880 836Q884 772 930 768H1074Q1120 772 1128 836Z',ORA); s.path('M1050 768H1074Q1120 772 1128 836H1070Q1078 800 1050 768Z','#d96f12'); s.path('M902 822Q906 790 936 786H980',stroke='#ffd08a',sw=8)
for x in (946,972,998): s.rect(x,802,14,22,'#b9560d',r=6)
# waist
for k,(y,w) in enumerate(((752,134),(736,120),(720,134))): s.rect(1002-w/2,y,w,20,NAVY,r=10); s.rect(1002-w/2,y,w*.62,9,NAV2,r=4.5)
# neck
for k,(y,w) in enumerate(((440,104),(424,92),(408,104))): s.rect(1003-w/2,y,w,20,NAVY,r=10); s.rect(1003-w/2,y,w*.62,9,NAV2,r=4.5)
# body
s.path('M898 448H1110Q1166 450 1160 506L1130 690Q1122 736 1078 736H930Q886 736 878 690L846 506Q842 450 898 448Z',ORA)
s.path('M1062 448H1110Q1166 450 1160 506L1130 690Q1122 736 1078 736H930Q896 736 884 710C1010 716 1092 640 1062 448Z','#dd7413')
s.path('M868 520Q862 470 904 468H960',stroke='#ffd08a',sw=10)
s.rect(903,498,204,150,'#d9b99c',r=26); s.rect(900,494,204,148,CREAM,r=26)
s.rect(914,508,116,120,NIGHT,r=20); s.rect(922,516,100,104,'#ffe14d',r=14); s.path('M934 548V538Q934 528 944 528H966',stroke='#fff8cf',sw=7)
s.label(972,569,'2',size=100,color=NIGHT,weight=900)
for x,y,q in ((1054,530,'#ff5a7a'),(1086,530,BLUE),(1054,562,'#2ec4a6'),(1086,562,'#ffb52e')): s.circle(x+1.5,y+2.5,11.5,'#b99a80'); s.circle(x,y,11,q)
for y in (592,606,620): s.rect(1043,y,54,7,'#b99a80',r=3.5)
for x in (930,962,994,1026,1058): s.rect(x,672,18,34,'#b9560d',r=8)
# head
with s.at(1005,302,1,5):
    s.path('M66 -96Q80 -124 72 -150',stroke='#8d97cf',sw=9); s.circle(71,-158,17,'#c93a72'); s.circle(69,-160,15.5,'#ff5a86'); s.circle(64,-166,5,'#ffd3df')
    for sx in (-1,1): s.rect(sx*160-20,-42,40,84,'#d9b99c' if sx>0 else CREAM,r=17); s.rect(sx*171-9,-26,18,52,'#c93a72' if sx>0 else '#ff5a86',r=8)
    H='M-152 4C-152 -84 -98 -106 0 -106S152 -84 152 4C152 80 104 104 0 104S-152 80 -152 4Z'
    s.path(H,ORA); s.path('M70 -101C128 -88 152 -54 152 4C152 80 104 104 0 104C-58 104 -100 96 -124 74C10 96 120 40 70 -101Z','#dd7413'); s.path('M-126 -22C-120 -62 -90 -84 -44 -88',stroke='#ffd08a',sw=11)
    s.path('M-118 6C-118 -56 -76 -70 4 -70S126 -56 126 6C126 58 84 72 4 72S-118 58 -118 6Z',NIGHT); s.path('M-104 4C-104 -46 -64 -58 0 -58',stroke='#4a3f8f',sw=6)
    for x in (-48,60):
        s.ellipse(x,-6,37,41,'#ffffff'); s.path(f'M{x+22} -39A37 41 0 0 1 {x-26} 23A44 48 0 0 0 {x+22} -39Z','#d5dcf5'); s.circle(x+13,4,23,'#0fb5a2'); s.circle(x+14,5,15.5,NIGHT); s.circle(x+7,-3,6.5,'#ffffff')
    s.path('M-12 48Q6 62 24 48',stroke='#7bf5d6',sw=7)
# right arm: pulls the fridge door
SR,ER_,WRR=(1156,520),(1224,694),(1364,652)
limb(SR,ER_,62,54,CREAM,band=('#ff9a1f',.62)); limb(ER_,WRR,54,44,CREAM,band=('#ff9a1f',.40)); ball(*SR,52,NAV2,ORA); ball(*ER_,38,NAV2,ORA)
s.raw('<g transform="translate(18 0)">')
s.path('M1352 652Q1366 596 1408 596Q1444 596 1440 622',stroke='#17184f',sw=26); s.path('M1352 652Q1366 712 1408 708Q1444 704 1440 680',stroke='#17184f',sw=26)
s.path('M1350 650Q1364 594 1406 594Q1440 594 1438 619',stroke=NAV2,sw=18); s.path('M1350 650Q1364 708 1406 704Q1440 702 1438 678',stroke=NAV2,sw=18)
for y in (621,679): s.circle(1438,y,13,'#ffe14d')
ball(1348,651,33,ORA,'#ffe14d'); s.raw('</g>')

# ------------------------------------------------------------------ the tall glowing screen, on the curved left wall (it narrows towards the right)
for x in (130,420): s.ellipse(x+44,932,74,11,'#a8593f',opacity=.5); s.path(f'M{x} 830L{x-22} 930H{x+62}L{x+40} 830Z','#1c3aa8'); s.path(f'M{x+18} 830L{x+24} 930H{x+62}L{x+40} 830Z','#152c85')
s.raw('<g transform="translate(9 14)">'); pane(26,'#1b2f8f',r=46); s.raw('</g>'); pane(26,BLUE,r=46); pane(22,'none',r=44,stroke='#8fb0ff',sw=5)
pane(8,'#0e1a52',r=32); pane(0,s.grad('#101a5e','#0d2f6e','#0b4a72')); 
@contextlib.contextmanager
def row(y):
    s.raw(f'<g transform="matrix(1 {sl(y):.4f} 0 1 {X0} {f1(y)})">'); yield; s.raw('</g>')
TXT=NIGHT
def move(x,t,z=38,h=58):
    """a move: a program block with a notch"""
    w=text_w(t,z,700)+30; f=lambda o:f'M{f1(x+9)} {f1(-h/2+o)}H{f1(x+15)}l6 8h14l6 -8H{f1(x+w-9)}a9 9 0 0 1 9 9V{f1(h/2+o-9)}a9 9 0 0 1 -9 9H{f1(x+41)}l-6 8h-14l-6 -8H{f1(x+9)}a9 9 0 0 1 -9 -9V{f1(-h/2+o+9)}a9 9 0 0 1 9 -9Z'
    s.path(f(6),'#b8336a'); s.path(f(0),PINK); s.path(f'M{f1(x+6)} {f1(h/2-16)}V{f1(-h/2+14)}',stroke='#ffc4d4',sw=4); s.label(x+w/2,1,t,size=z,color=TXT); return x+w
def thing(x,t,z=38,h=58):
    """a thing: a round block"""
    w=text_w(t,z,700)+36; s.rect(x,-h/2+6,w,h,'#c98a00',r=h/2); s.rect(x,-h/2,w,h,YEL,r=h/2); s.path(f'M{f1(x+h*.22)} {f1(-h*.12)}Q{f1(x+h*.26)} {f1(-h*.34)} {f1(x+h*.5)} {f1(-h*.36)}',stroke='#fff3bd',sw=4); s.label(x+w/2,1,t,size=z,color=TXT); return x+w
def num(n,fill,col):
    s.circle(52,0,27,fill); s.label(52,1,str(n),size=38,color=col,weight=800)
with row(76):
    for k,q in enumerate(('#ff5a7a',YEL,'#2fd6a0')): s.circle(40+k*30,0,9.5,q)
    s.rect(142,-6,150,12,'#2c4a9e',r=6)
with row(140): s.label(30,0,'Moves',size=40,color='#a5f3d8',anchor='start',weight=800)
with row(206): x=move(28,'grab',36); x=move(x+12,'open',36); move(x+12,'put in',36)
with row(290): s.label(30,0,'Here',size=40,color='#a5f3d8',anchor='start',weight=800)
with row(356): x=thing(28,'salmon',36); x=thing(x+10,'fridge',36); thing(x+10,'lamp',36)
with row(408): s.rect(28,-2.5,X1-X0-56,5,'#3d66c4',r=2.5)
with row(466):
    num(1,'#2fd6a0',TXT); x=move(94,'Grab',40); x=thing(x+8,'salmon',40)
    s.path(f'M{f1(x+24)} 0l13 14l26 -30',stroke='#2fd6a0',sw=11)
# the line that runs now
with row(606):
    for g,o in ((24,.16),(15,.28),(7,.5)): s.rect(14-g,-75-g,478+2*g,154+2*g,'#ffe14d',r=26+g,opacity=o)
    s.rect(14,-75,478,154,'#fff7c4',r=24); s.rect(14,-75,478,154,'none',r=24,stroke='#ffc21f',sw=7)
with row(572): num(2,NIGHT,'#ffe14d'); x=thing(94,'Fridge',40); s.label(x+14,1,'shut?',size=42,color=TXT,anchor='start',weight=800)
with row(642): s.path('M104 -30V-12Q104 2 118 2H140',stroke=NIGHT,sw=7); s.poly([(138,-10),(156,2),(138,14)],NIGHT,NIGHT,4); x=move(168,'Open',40); s.label(x+14,1,'it',size=42,color=TXT,anchor='start',weight=800)
with row(748): num(3,'#dbe7ff',TXT); x=move(94,'Put',40); x=thing(x+8,'salmon',40); x3=move(x+8,'in',40)

# ------------------------------------------------------------------ left arm with the whole salmon
SL,EL,WL=(858,520),(712,408),(752,276)
limb(SL,EL,62,54,CREAM,band=('#ff9a1f',.62)); limb(EL,WL,54,44,CREAM,band=('#ff9a1f',.42)); ball(*SL,52,NAV2,ORA); ball(*EL,38,NAV2,ORA)
FX,FY,FR=764,148,-11
s.path('M762 262Q806 256 812 206Q814 184 806 164',stroke='#17184f',sw=26); s.path('M762 260Q804 254 810 206Q812 186 804 166',stroke=NAV2,sw=18)
with s.at(FX,FY,.965,FR):
    s.path('M150 -6C176 -22 196 -52 222 -62C220 -34 204 -10 200 12C206 36 222 58 226 86C198 78 172 54 148 40Z','#e2506a'); s.path('M200 12C206 36 222 58 226 86C198 78 172 54 148 40L150 16Z','#b8336a')
    for d in ('M168 -6L206 -40','M166 8L196 4','M164 24L208 66'): s.path(d,stroke='#ff93a5',sw=5)
    s.path('M-28 -62C-10 -96 36 -104 62 -92C54 -76 58 -62 66 -52Z','#d8466a'); s.path('M94 -44C108 -62 124 -62 134 -54C126 -46 124 -38 124 -30Z','#d8466a')
    s.path('M24 60C34 92 60 100 78 94C70 80 70 66 72 56Z','#d8466a'); s.path('M92 50C100 76 120 82 136 76C128 64 126 52 126 42Z','#b8336a')
    B='M-214 26C-190 -10 -130 -58 -40 -66C40 -72 104 -40 152 -8Q160 14 152 40C108 58 40 74 -40 70C-110 68 -160 62 -196 48Q-204 44 -198 38L-176 34Q-206 36 -214 26Z'
    s.path(B,'#ff7d8a'); cb=s.clip(f'<path d="{B}"/>'); s.raw(f'<g clip-path="{cb}">')
    s.path('M-230 0C-190 -30 -130 -70 -40 -78C40 -84 104 -56 170 -20V6C110 -22 40 -40 -40 -36C-110 -30 -160 -8 -214 28Z','#e2506a')
    s.path('M-220 40C-150 30 -60 34 20 28C80 24 120 20 170 14V90H-220Z','#ffc2b8'); s.path('M-220 62C-130 58 -50 56 40 48C90 42 130 34 170 24V90H-220Z','#f39a9c')
    for x,y,r in ((-70,-50,6),(-44,-56,7),(-14,-50,6),(18,-54,7),(48,-46,6),(78,-36,6),(-30,-38,4.5),(4,-36,5),(36,-32,4.5),(108,-24,5),(64,-24,4)): s.ellipse(x,y,r,r*.8,'#a32a5c')
    s.path('M-108 -62C-84 -30 -84 30 -104 74H-230V-62Z','#d8466a'); s.path('M-108 30C-150 36 -190 36 -220 36V80H-104C-98 64 -100 44 -108 30Z','#f3808c')
    s.raw('</g>')
    s.path('M-108 -50C-86 -22 -86 28 -104 60',stroke='#a32a5c',sw=6); s.path('M-204 30Q-184 36 -160 28',stroke='#8e1f4e',sw=6)
    for x,y in ((-44,4),(-16,-6),(12,6),(40,-4),(68,6),(96,0),(-30,22),(-2,18),(26,24),(54,20),(82,22)): s.path(f'M{x} {y-7}q8 7 0 14',stroke='#ffb3b5',sw=4)
    s.path('M-90 22C-66 20 -44 32 -34 52C-54 56 -78 50 -92 38Z','#d8466a'); s.path('M-82 30L-50 44',stroke='#ff93a5',sw=4)
    s.circle(-148,-8,17,'#ffffff'); s.circle(-145,-6,9.5,NIGHT); s.circle(-149,-10,3.5,'#ffffff'); s.path('M-172 -30Q-150 -40 -130 -24',stroke='#8e1f4e',sw=5)
    s.path('M-40 -56Q30 -66 90 -38',stroke='#ff9aa6',sw=7)
s.path('M748 262Q694 252 690 206Q690 178 704 160',stroke='#17184f',sw=26); s.path('M748 260Q696 250 692 206Q692 180 706 162',stroke=NAV2,sw=18); s.circle(706,162,13,'#8ff0c8')
s.path('M756 266Q770 238 764 200Q762 186 752 178',stroke='#17184f',sw=26); s.path('M756 264Q769 238 763 201Q761 188 752 180',stroke=NAV2,sw=18); s.circle(752,180,13,'#8ff0c8')
ball(753,270,33,ORA,'#2fd6a0')
for x,y,r in ((612,268,9),(640,316,7),(604,350,6),(676,352,5)): s.path(f'M{x} {y-r*2.1}C{x+r*1.2} {y-r*.4} {x+r} {y+r} {x} {y+r}S{x-r*1.2} {y-r*.4} {x} {y-r*2.1}Z','#8fe3ff')

# ------------------------------------------------------------------ cold mist from the fridge
def mist(col,L):
    s.path(''.join(f'M{f1(x-r)} {y}a{r} {r} 0 0 1 {2*r} 0a{r} {f1(r*.62)} 0 0 1 {-2*r} 0Z' for x,y,r in L),col)
mist('#aee6f2',[(1204,926,15),(1232,920,24),(1272,912,32),(1318,904,38),(1362,902,34),(1396,912,24)])
mist('#ffffff',[(1184,938,11),(1210,934,18),(1246,928,25),(1290,922,31),(1336,920,30),(1372,926,20)])
for x,y,r in ((1306,826,16),(1262,858,12),(1290,768,12)): flake(x,y,r,'#ffffff',4)
for x,y,r in ((1322,790,4.5),(1240,820,4),(1316,734,4.5),(1274,806,3.5),(1300,712,3.5)): s.circle(x,y,r,'#ffffff')

# ------------------------------------------------------------------ the ice box the salmon came from
s.poly([(300,1005),(400,1005),(352,960),(300,960)],'#a8593f',opacity=.6)
s.path('M58 872L66 812Q67 800 80 800L326 808Q338 809 340 820L352 872Z','#e8fff7'); s.path('M76 866L84 818L322 826L332 866Z','#9adfcf')
s.poly([(0,902),(58,866),(352,866),(314,902)],'#0a6f66')
def ice(x,y,z,rot,col='#c5f2ff'):
    with s.at(x,y,z,rot): s.poly([(-20,-10),(0,-22),(22,-12),(2,0)],lighten(col,.65)); s.poly([(-20,-10),(2,0),(2,24),(-19,13)],col); s.poly([(2,0),(22,-12),(21,11),(2,24)],mix(col,'#3a9fe0',.45))
for a in ((86,876,1.15,-12),(134,866,1.2,14),(186,872,1.25,-6),(238,864,1.2,20),(292,874,1.15,-16),(104,892,1.1,30),(156,890,1.1,-24),(208,894,1.15,8),(262,894,1.1,-30),(46,894,1,10)): ice(*a)
s.poly([(314,902),(352,866),(352,972),(314,1010)],'#0a6f66'); s.poly([(320,890),(360,852),(360,877),(320,916)],'#a9d9cd')
s.path('M0 902H314V1005H0Z','#0fb5a2'); s.path('M250 902H314V1005H270Q268 950 250 902Z','#0a8478'); s.path('M-8 890H312Q322 890 322 903Q322 916 312 916H-8Z','#f4fffb'); s.path('M206 916Q222 908 224 890H312Q322 890 322 903Q322 916 312 916Z','#c9ece3')
s.path('M96 962C116 936 162 934 184 956L212 938Q206 960 212 982L184 966C162 988 116 988 96 962Z','#ffffff'); s.circle(122,957,5,'#0a6f66'); s.path('M142 946Q150 961 142 976',stroke='#0fb5a2',sw=5)

# ------------------------------------------------------------------ Chip on an empty shelf box
CX,CY,CZ=676,596,226
BX,BW,BT,BB=544,256,790,950
s.poly([(BX-16,BB+4),(BX+BW+66,BB+4),(BX+BW+10,BB-40),(BX,BB-40)],'#a8593f',opacity=.6)
s.poly([(BX,BT),(BX+26,BT-24),(BX+BW+20,BT-24),(BX+BW,BT)],'#ffb3c8'); s.rect(BX,BT,BW,BB-BT,'#ff5a86',r=8); s.poly([(BX+BW,BT),(BX+BW+20,BT-24),(BX+BW+20,BB-26),(BX+BW,BB)],'#b8336a'); s.rect(BX,BB-16,BW,16,'#c93a72',r=6)
s.rect(BX+16,BT+16,BW-32,BB-BT-38,'#4a1550',r=8); s.poly([(BX+16,BT+16),(BX+BW-16,BT+16),(BX+BW-30,BT+34),(BX+34,BT+34)],'#330c3d'); s.poly([(BX+16,BB-22),(BX+BW-16,BB-22),(BX+BW-30,BB-40),(BX+34,BB-40)],'#7a2a6e')
s.raw(f'<g transform="translate({BX+60} {BT+76})">'); s.path('M-25 -28Q-25 -36 -17 -36H17Q25 -36 25 -28V-20Q33 -14 33 -4V32Q33 46 19 46H-19Q-33 46 -33 32V-4Q-33 -14 -25 -20Z',stroke='#ffd3df',sw=5,dash='9 8'); s.path('M-25 -20H25',stroke='#ffd3df',sw=5,dash='9 8'); s.raw('<g opacity=".6">'); s.path('M-14 30Q-22 6 -12 -6Q-2 -10 0 4Q0 20 -4 32Q-10 38 -14 30ZM8 34Q0 14 8 0Q18 -4 19 10Q19 26 16 34Q12 40 8 34Z','#7fe08f'); s.path('M-13 4l4 3M-13 16l4 3M10 10l4 3M10 22l4 3',stroke='#2f8f5a',sw=3.5); s.raw('</g>'); s.raw('</g>')
s.label(BX+168,BT+71,'No\npickles',size=36,color='#ffffff',weight=700)
s.chip(CX,CY,CZ,pose='stand',mood='happy',color='#ff6f91',shoes='#ffd23f',hat='headset',arms=False,shadow=False,look=(-5,3))
# the light pen has just finished the last line; the other hand is on the headset: go!
PT=(X0+x3+26,748+sl(748)*(x3+26)+8); H1=(574,694); H2=(CX+.545*CZ,CY+.02*CZ)
an=math.atan2(H1[1]-PT[1],H1[0]-PT[0]); L=math.hypot(H1[0]-PT[0],H1[1]-PT[1])-14
s.circle(*PT,38,fade('#fffbe0',.95,0,mid=(.35,.6)))
with s.at(PT[0],PT[1],1,math.degrees(an)):
    s.path('M0 0L30 -11V11Z','#fffbe0'); s.rect(28,-13,L+44,26,'#ffd23f',r=9); s.rect(28,1,L+44,12,'#d99a00',r=6); s.rect(40,-13,12,26,'#ff7a2f'); s.rect(L+44,-13,28,26,'#ff7a2f',r=9); s.rect(66,-8,L-56,5,'#fff3bd',r=2.5)
s.arm(CX-.47*CZ,CY+.12*CZ,CX-.70*CZ,CY+.22*CZ,*H1,CZ,color='#ff6f91'); s.glove(*H1,CZ)
s.arm(CX+.47*CZ,CY+.12*CZ,CX+.72*CZ,CY+.26*CZ,*H2,CZ,color='#ff6f91'); s.glove(*H2,CZ)
# ------------------------------------------------------------------ the finished program runs down a cable into the robot
CB='M506 838C506 930 436 976 540 982C640 988 736 992 806 966C856 946 806 806 884 806'
s.raw('<g transform="translate(5 9)">'); s.path(CB,stroke='#a8593f',sw=15,opacity=.55); s.raw('</g>')
s.path(CB,stroke='#0a5f58',sw=19); s.path(CB,stroke='#17c2ac',sw=12); s.path(CB,stroke='#fff3a8',sw=7,dash='1 44')
s.rect(488,822,36,26,'#17306e',r=7); s.rect(872,792,30,28,'#17184f',r=8); s.rect(876,796,16,9,NAV2,r=4)
s.save('/home/user/sky-book/art/georgia-tech-garg-1.svg')
