import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A garden cut open. Every flower is one way to word an answer; all four drink from ONE can of water under the lawn,
# so a common word (bathtub, fat root) grows tall and a rare one (whirlpool bath, thin root) stays short.
# Little red flags stand at each flower's usual height; the fresh, light green part of a stem has grown since the question was asked.
# Chip measures: whirlpool bath is the shortest, but it has grown to many times its usual height, so it wins.
# Only the winner wears the green check: in Figure 1 of the paper cup and puddle are wrong answers, so a check on them would teach something false.
s=Scene('chicago-holtzman-2','orchid',title='The flower that grew the most',
  desc='A sunny garden seen from ground level, with the soil cut open below. Four giant flowers hold a bathtub, a cup, a whirlpool bath and a puddle, and their roots all drink from one watering can under the lawn. Bathtub is the tallest but wears a tag, not on the list. Cup and puddle stand just above the red flags that mark their usual height. The whirlpool bath flower is the shortest, but its red flag is almost at the ground. It wears the only green check mark, and Chip happily stretches a tape measure from that flag up to the bloom.')
c=s.c; INK=c.ink; R=random.Random(5)
rad=math.radians; cos=lambda a: math.cos(rad(a)); sin=lambda a: math.sin(rad(a))
def P(x,y,r,a): return x+r*cos(a), y+r*sin(a)
AMBER,CYAN,GREEN,PINK,CREAM,GOLD,GOLDD,RED='#ffb52e','#27c7e8','#6be08a','#ff4f9a','#fff4dc','#ffcf5a','#d98a1a','#f0304f'
WAT,WATL,WATD='#35cdf2','#a5efff','#1499cf'
def inside(shape,*draw):
    """draw (path, colour[, opacity]) clipped to a shape"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d in draw: s.path(d[0],d[1],opacity=d[2] if len(d)>2 else None)
    s.raw('</g>')
def star4(x,y,z,col,op=None):
    e=z*.28; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)
def bubble(x,y,r): s.circle(x,y,r,'#ffffff',opacity=.38); s.circle(x,y,r,'none',stroke='#ffffff',sw=max(2,r*.16)); s.path(f'M{f1(x-r*.55)} {f1(y-r*.1)}a{f1(r*.6)} {f1(r*.6)} 0 0 1 {f1(r*.45)} {f1(-r*.48)}',stroke='#ffffff',sw=max(2,r*.2))

# ================================================================== what the blooms hold (each about 170 wide, centred on 0,0)
def bathtub():
    s.path('M52 -30V-62a17 17 0 0 1 34 0v8',stroke='#c98a1c',sw=11); s.path('M52 -30V-62a17 17 0 0 1 34 0v8',stroke=GOLD,sw=7); s.rect(76,-58,20,10,GOLD,r=4)
    for x in (-52,52): s.path(f'M{x-12} 40Q{x-20} 62 {x-6} 64H{x+8}Q{x+14} 54 {x+12} 40Z',GOLDD if x>0 else GOLD)
    for x,y,r in ((-58,-26,20),(-30,-38,24),(2,-32,20),(28,-24,15),(-76,-16,12)): s.circle(x,y,r,'#e9f7ff'); s.circle(x-r*.15,y-r*.15,r*.82,'#ffffff')
    with s.at(14,-42,.62):                                                     # rubber duck
        s.path('M-34 6C-40 34 34 36 36 8C40 -4 34 -12 26 -6C18 4 6 2 2 -6C-10 2 -26 -6 -34 6Z','#ffd21f'); s.circle(-14,-18,20,'#ffd21f'); s.path('M-30 -20L-50 -14L-30 -8Z','#ff7a3d'); s.circle(-19,-23,3.6,NIGHT)
    B='M-88 -16H88C88 26 70 48 40 48H-40C-70 48 -88 26 -88 -16Z'; s.path(B,'#ffffff'); inside(B,('M30 -20C44 6 30 34 -20 52H90V-20Z','#d5dbf6',)); s.path('M-70 4C-68 22 -58 32 -44 36',stroke='#ffffff',sw=0)
    s.rect(-97,-27,194,17,'#ffffff',r=8.5); s.rect(-97,-17,194,7,'#c3cbee',r=3.5)
def cup():
    s.path('M40 -22C84 -34 86 30 38 26',stroke='#1b8fc0',sw=17); s.path('M40 -24C82 -36 84 26 38 23',stroke='#4fd6f2',sw=11)
    B='M-52 -44L-40 52Q0 64 40 52L52 -44Z'; s.path(B,'#4fd6f2'); inside(B,('M14 -50L8 70H60V-50Z','#1fa9d6'),('M-60 -2H60V24H-60Z','#ffffff',.92),('M12 -2H60V24H10Z','#cfe0f7'))
    s.ellipse(0,-44,52,15,'#d8f8ff'); s.ellipse(0,-42,44,11,'#1499cf'); s.path('M-30 -44a34 7 0 0 1 34 -5',stroke='#a5efff',sw=4)
def puddle():
    s.path('M-98 10C-104 -12 -66 -24 -34 -20C-8 -32 40 -30 58 -18C92 -18 108 0 96 16C94 34 52 40 26 36C-4 48 -40 44 -56 32C-80 32 -98 26 -98 10Z',WATD); s.path('M-92 4C-96 -14 -62 -24 -32 -21C-6 -32 38 -30 56 -19C86 -18 100 -4 90 8C86 24 50 30 24 27C-4 38 -38 35 -54 24C-76 24 -92 18 -92 4Z',WAT)
    s.ellipse(88,40,17,7,WATD); s.ellipse(86,38,15,6,WAT); s.ellipse(-88,37,13,5.5,WATD); s.ellipse(-89,36,11,4.4,WAT)
    s.path('M-44 1a44 13 0 0 1 88 0a44 13 0 0 1 -88 0Z',stroke=WATL,sw=5); s.path('M-20 1a20 5.5 0 0 1 40 0a20 5.5 0 0 1 -40 0Z',stroke='#ffffff',sw=4.5); s.path('M-74 -2q8 -9 22 -10M60 -8q14 1 18 8',stroke='#e4fbff',sw=5)
    s.path('M-15 -3C-24 -20 -30 -26 -40 -30C-26 -32 -14 -24 -8 -10L-4 -34L4 -10C12 -26 22 -34 36 -32C24 -26 20 -18 15 -3C6 2 -8 2 -15 -3Z',WATL); s.path('M2 -3L4 -10C12 -26 22 -34 36 -32C24 -26 20 -18 15 -3C10 0 6 0 2 -3Z',WAT)
    for x,y,k,a in ((-2,-54,.92,0),(-44,-46,.6,-30),(42,-48,.66,28)):
        with s.at(x,y,k,a): s.path('M0 -20C10 -4 14 2 14 9A14 14 0 0 1 -14 9C-14 2 -10 -4 0 -20Z',WATD); s.path('M-1 -17C7 -4 10 1 10 8A11 11 0 0 1 -12 8C-12 1 -8 -5 -1 -17Z',WAT); s.path('M-7 7a7 7 0 0 0 5 7',stroke='#ffffff',sw=3)
def whirlpool():
    B='M-94 -14V22C-94 46 -52 62 0 62S94 46 94 22V-14Z'; s.path(B,'#ffffff'); inside(B,('M34 -20V70H100V-20Z','#d5dbf6'),('M-96 16C-90 40 -50 50 0 50S90 40 96 16V30C90 50 50 62 0 62S-90 50 -96 30Z','#19b5a5'),('M34 40V70H100V10Z','#0f8a80'))
    for x,y in ((-64,25),(-24,34),(24,34),(64,25)): s.circle(x,y,7.5,'#8b95c9'); s.circle(x-1,y-1,4.6,'#4a3f73')
    s.ellipse(0,-16,97,37,'#ffffff'); s.ellipse(0,-13,82,28,WATD); cp=s.clip('<ellipse cx="0" cy="-13" rx="82" ry="28"/>'); s.raw(f'<g clip-path="{cp}">'); s.ellipse(0,-9,80,26,WAT)
    d=''                                                                       # the swirl: a flat spiral
    for j,(col,w,off) in enumerate((('#a5efff',9,0),('#ffffff',6,150))):
        pts=[]
        for i in range(64):
            t=i/63; a=off+t*620; r=6+72*t; pts.append((r*cos(a),-11+r*.33*sin(a)))
        s.path('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in pts),stroke=col,sw=w)
    s.ellipse(0,-11,9,3.6,WATD); s.raw('</g>')
    for x,y,r in ((-84,-22,13),(-68,-34,15),(-46,-42,12),(80,-24,14),(62,-36,13),(40,-44,10),(-20,-46,8)): s.circle(x+1.5,y+2,r,'#bfe6fb'); s.circle(x,y,r,'#ffffff')
ITEMS=dict(bathtub=bathtub,cup=cup,puddle=puddle,whirlpool=whirlpool)
PET={ # outline, right-hand shadow side, highlight; petal points up, 100 long
 'lotus':('M0 0C-26 -22 -40 -58 -22 -82C-15 -91 -6 -95 0 -101C6 -95 15 -91 22 -82C40 -58 26 -22 0 0Z','M0 0C26 -22 40 -58 22 -82C15 -91 6 -95 0 -101C9 -74 9 -34 0 0Z','M-21 -64C-23 -52 -20 -42 -15 -33'),
 'round':('M0 0C-24 -20 -50 -58 -37 -86C-30 -100 -12 -102 0 -93C12 -102 30 -100 37 -86C50 -58 24 -20 0 0Z','M0 0C24 -20 50 -58 37 -86C30 -100 12 -102 0 -93C11 -66 9 -30 0 0Z','M-31 -76C-33 -62 -28 -50 -22 -40'),
 'whirl':('M0 0C-34 -20 -38 -72 10 -99C22 -104 33 -96 30 -82C24 -54 24 -24 0 0Z','M0 0C-8 -30 4 -72 24 -99C32 -97 33 -92 30 -82C24 -54 24 -24 0 0Z','M-13 -58C-16 -46 -15 -38 -12 -28'),
 'poppy':('M0 0C-30 -14 -66 -44 -60 -74C-54 -96 -34 -90 -24 -99C-12 -106 6 -94 18 -101C32 -106 58 -96 61 -72C64 -46 30 -14 0 0Z','M0 0C30 -14 64 -46 61 -72C58 -96 32 -106 18 -101C30 -70 18 -30 0 0Z','M-48 -70C-46 -56 -38 -46 -29 -38')}
SHADE=dict(lotus='#2a0f7a',round='#7a0f52',whirl='#d9480f',poppy='#8a1230')
def petals(kind,n,L,W,col,off=0):
    """a ring of n petals, lit from the top left"""
    D,S,V=PET[kind]; sh=SHADE[kind]
    for k in range(n):
        a=off+360*k/n; lit=cos(a-225); q=mix(col,'#ffffff',.12*max(0,lit)); q=mix(q,sh,.20*max(0,-lit))
        s.raw(f'<g transform="rotate({f1(a+90)}) scale({W/100:.3f} {L/100:.3f})">'); s.path(D,q); s.path(S,mix(q,sh,.24)); s.path(V,stroke=lighten(q,.42),sw=4.4); s.raw('</g>')
def bloom(x,y,k,item,kind,cols,core,n=(10,10),rot=0,tilt=0,W=(120,104),ik=1.0,iy=0):
    with s.at(x,y,k,tilt):
        petals(kind,n[0],145,W[0],cols[0],rot-90); petals(kind,n[1],114,W[1],cols[1],rot-90+180/n[0]); s.circle(3,5,66,darken(core,.28)); s.circle(0,0,66,core)
        for r,m in ((58,21),(46,16)):
            for i in range(m): p=P(0,0,r,360*i/m+r); s.circle(p[0],p[1],4,lighten(core,.45))
    with s.at(x,y+iy,k*ik,tilt*.5): ITEMS[item]()
LOOK=dict(bathtub=('lotus',('#5f2fd8','#9365ff'),'#ffd23f',(11,11),(112,100)),cup=('round',('#d81f78','#ff6aac'),'#ffd23f',(8,8),(112,96)),
          whirlpool=('whirl',('#ff9614','#ffcb2e'),'#ff7a3d',(13,13),(118,104)),puddle=('poppy',('#e8453a','#ff7d5a'),'#ffe07a',(6,6),(104,92)))
def flower(x,y,k,item,rot=0,tilt=0,**kw): kind,cols,core,n,W=LOOK[item]; bloom(x,y,k,item,kind,cols,core,n,rot,tilt,W,**kw)
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='items':
    s.sky('#ffb9e4','#ffe3ef')
    flower(210,260,1.1,'bathtub'); flower(620,260,1,'cup'); flower(1000,260,1.05,'whirlpool'); flower(1390,260,1,'puddle',rot=12)
    for i,q in enumerate(ITEMS): 
        with s.at(220+i*380,720,1.5): ITEMS[q]()
    s.save('/tmp/sky-book/renders/chi-holtz/items.svg'); sys.exit()

# ================================================================== sky, sun, far garden
GY=742                                                                         # the lawn: every stem starts here, so heights can be compared
s.rect(-2,-2,1604,GY+4,s.grad('#c94fd0','#ee7fd2','#ffb3dd','#ffdcea','#fff0d8'))
SUN=(1128,128); RY=''
for k in range(24):
    a=4+15*k; p,q=P(*SUN,1750,a),P(*SUN,1750,a+7.5); RY+=f'M{SUN[0]} {SUN[1]}L{f1(p[0])} {f1(p[1])}L{f1(q[0])} {f1(q[1])}Z'
s.path(RY,'#fff6c9',opacity=.26)
s.circle(*SUN,132,'#fff3b0',opacity=.35); s.circle(*SUN,104,'#ffe98a',opacity=.6); s.circle(*SUN,78,'#ffd23f'); s.path(f'M{SUN[0]-53} {SUN[1]-16}a56 56 0 0 1 29 -36',stroke='#fff3b0',sw=8)
for x,y,w,o in ((772,128,250,.95),(384,104,170,.8),(1372,92,220,.9),(1270,214,130,.6),(20,470,170,.7)): s.cloud(x,y,w,'#fff4fb',opacity=o)
s.path('M-4 640C160 590 330 600 500 628S860 660 1040 620S1420 560 1604 612V760H-4Z','#f2a3dc'); s.path('M-4 690C220 640 420 680 640 676S1080 640 1260 664S1500 690 1604 664V760H-4Z','#e283cd')
def fartree(x,y,h,col='#d071c4',tk='#b25aac'):
    s.rect(x-h*.05,y-h*.34,h*.10,h*.36,tk); s.circle(x,y-h*.62,h*.36,col); s.path(f'M{f1(x+h*.05)} {f1(y-h*.976)}A{f1(h*.36)} {f1(h*.36)} 0 0 1 {f1(x-h*.05)} {f1(y-h*.264)}A{f1(h*.50)} {f1(h*.50)} 0 0 0 {f1(x+h*.05)} {f1(y-h*.976)}Z',darken(col,.14)); s.circle(x-h*.13,y-h*.74,h*.06,lighten(col,.35))
for x,y,h in ((330,668,104),(395,676,76),(640,664,112),(980,668,96),(1306,662,110),(1572,668,96),(40,672,90)): fartree(x,y,h)
s.rect(-4,672,1608,12,'#f3b4da'); s.rect(-4,712,1608,12,'#f3b4da')
for x in range(-22,1610,50): s.path(f'M{x} {GY}V648Q{x} 644 {x+3} 640L{x+15} 626Q{x+19} 622 {x+23} 626L{x+35} 640Q{x+38} 644 {x+38} 648V{GY}Z','#ffeaf6'); s.path(f'M{x+28} {GY}V633L{x+35} 640Q{x+38} 644 {x+38} 648V{GY}Z','#fbd3e9')                    # picket fence

# ================================================================== the cut soil
s.path(f'M-4 {GY}H1604V1004H-4Z',s.grad('#a94a9c','#8f3a8c','#7d2f80'))
for d,q in ((f'M-4 838C180 818 330 852 520 846S900 826 1100 848S1440 860 1604 834V1004H-4Z','#8a378a'),(f'M-4 930C220 906 420 946 640 938S1080 914 1280 936S1500 944 1604 926V1004H-4Z','#772c7c')): s.path(d,q)
for x,y,rx,ry in ((58,872,26,17),(258,906,20,13),(330,972,28,16),(436,888,16,11),(1120,900,17,11),(1062,944,24,15),(1550,962,24,15),(1566,872,22,15),(24,796,15,10),(338,800,12,8),(1230,790,13,9),(1580,790,16,10),(60,1000,18,12)):
    s.ellipse(x+3,y+4,rx,ry,'#5f2168'); s.ellipse(x,y,rx,ry,'#c98ac6'); s.ellipse(x-rx*.25,y-ry*.3,rx*.5,ry*.36,'#e3b5de')
R2=random.Random(8)
for _ in range(120): x,y=R2.uniform(0,1600),R2.uniform(GY+30,995); s.circle(x,y,R2.uniform(1.6,3.6),R2.choice(['#6a2570','#bf74b6','#cf8cc4']))

# ================================================================== one watering can under the lawn, cut open, and the four roots that drink from it
TEAL,TEALD,TEALL='#17b3a4','#0c7f78','#7df0df'
KX,KT,KB,KW,KV=640,848,988,162,176; WL=896                                      # can: centre, rim, bottom, half widths; water level
def lerpx(y,side): return KX+side*(KW+(KV-KW)*(y-KT)/(KB-KT))
body=f'M{KX-KW} {KT}L{KX-KV} {KB-26}Q{KX-KV} {KB} {KX-KV+28} {KB}H{KX+KV-28}Q{KX+KV} {KB} {KX+KV} {KB-26}L{KX+KW} {KT}Z'
s.path(f'M{KX-KW-14} {KT+6}L{KX-KV-12} {KB-20}Q{KX-KV-8} {KB+20} {KX-KV+40} {KB+18}H{KX+KV-10}Q{KX+KV+26} {KB+14} {KX+KV+22} {KB-30}L{KX+KW+16} {KT+6}Z','#5f2168',opacity=.75)
s.path(f'M{KX-KW-4} {KT+26}C{KX-KW-96} {KT-4} {KX-KW-122} {KT+70} {KX-KW-86} {KT+106}C{KX-KW-66} {KT+126} {KX-KW-34} {KT+122} {KX-KW-10} {KT+112}',stroke=TEALD,sw=27); s.path(f'M{KX-KW-4} {KT+23}C{KX-KW-96} {KT-7} {KX-KW-122} {KT+67} {KX-KW-86} {KT+103}C{KX-KW-66} {KT+123} {KX-KW-34} {KT+119} {KX-KW-10} {KT+109}',stroke=TEAL,sw=19); s.path(f'M{KX-KW-30} {KT+18}C{KX-KW-76} {KT+12} {KX-KW-96} {KT+46} {KX-KW-90} {KT+72}',stroke=TEALL,sw=5)
s.path(f'M{KX+KV-6} {KB-78}L{KX+KV+148} {KT-2}L{KX+KV+172} {KT+26}L{KX+KV-6} {KB-14}Z',TEAL); s.path(f'M{KX+KV-6} {KB-40}L{KX+KV+160} {KT+12}L{KX+KV+172} {KT+26}L{KX+KV-6} {KB-14}Z',TEALD)          # spout
with s.at(KX+KV+166,KT+6,1,-41): s.poly([(-10,-21),(26,-44),(26,44),(-10,21)],TEAL); s.poly([(-10,3),(26,8),(26,44),(-10,21)],TEALD); s.ellipse(27,0,13,45,TEALL); s.ellipse(29,0,9,38,'#c9fff5'); [s.circle(29+dx,dy,2.6,TEALD) for dx,dy in ((0,-26),(3,-13),(-3,-4),(2,8),(-2,20),(0,30))]
s.path(body,s.grad('#4a1a62','#34104a',angle=0)); s.ellipse(KX,KT,KW,17,'#5b2378'); s.path(f'M{KX-KW} {KT}A{KW} 17 0 0 1 {KX+KW} {KT}',stroke=TEALD,sw=13)
wat=f'M{f1(lerpx(WL,-1))} {WL}L{KX-KV} {KB-26}Q{KX-KV} {KB} {KX-KV+28} {KB}H{KX+KV-28}Q{KX+KV} {KB} {KX+KV} {KB-26}L{f1(lerpx(WL,1))} {WL}Z'
s.path(wat,s.grad('#2fc4ec','#1488c4')); s.ellipse(KX,WL,lerpx(WL,1)-KX,12,'#8cecff')
dry=s.clip(f'<rect x="-10" y="0" width="1620" height="{WL-10}"/>')                      # no shadows inside the water
def root(d,w,core,flow):
    s.raw(f'<g transform="translate(4 6)" clip-path="{dry}">'); s.path(d,stroke='#5f2168',sw=w+3,cap='butt'); s.raw('</g>')
    b=dict(cap='butt'); s.path(d,stroke='#e6a9d6',sw=w,**b); s.raw(f'<g transform="translate({f1(-w*.05)} {f1(-w*.06)})">'); s.path(d,stroke='#fde3f3',sw=w*.86,**b); s.raw('</g>'); s.path(d,stroke=WATD,sw=core+3,**b); s.path(d,stroke=WAT,sw=core,**b); s.path(d,stroke='#c9f6ff',sw=core*.36,dash=flow)
def hair(*ds,w=7):
    for d in ds: s.path(d,stroke='#e6a9d6',sw=w); s.path(d,stroke='#fde3f3',sw=w*.55)
XB,XC,XW,XP=172,474,806,1436                                                   # the four stems
hair('M178 806C160 842 134 848 112 880','M200 826C212 858 200 882 212 906','M300 822C310 848 334 852 340 874')
hair('M1420 792C1450 826 1492 822 1514 852','M1474 822C1492 838 1494 850 1490 866','M1084 798C1080 822 1096 838 1088 858','M790 786C812 800 832 796 846 812',w=6)
root(f'M{XP} {GY+14}C{XP+4} 838 1330 818 1160 804C1000 792 806 768 758 828C746 848 744 886 744 936',25,15,'10 20')
root(f'M{XB} {GY+14}C{XB} 856 300 808 420 808C512 808 554 818 557 862C559 892 559 910 559 940',56,42,'20 28')
root(f'M{XC} {GY+14}C{XC+6} 786 592 758 622 822C634 846 632 886 632 936',27,17,'10 20')
root(f'M{XW} {GY+14}C{XW} 802 706 778 694 832C688 856 690 894 690 936',12,5.5,'5 16')
for x,y,w in ((558.5,940,28),(632,936,13.5),(690,936,6),(744,936,12.5)): s.ellipse(x,y,w,w*.34,'#fde3f3'); s.ellipse(x,y,w*.74,w*.21,WATD)
s.path(wat,'#1fa9dc',opacity=.30)
for x,y,r in ((506,962,7),(596,966,6),(600,922,5),(664,968,8),(718,962,5),(786,936,7),(778,966,5),(500,926,5)): bubble(x,y,r)
s.path(f'M{KX-KW} {KT}L{KX-KV} {KB-26}Q{KX-KV} {KB} {KX-KV+28} {KB}H{KX+KV-28}Q{KX+KV} {KB} {KX+KV} {KB-26}L{KX+KW} {KT}',stroke=TEALD,sw=19); s.path(f'M{KX-KW} {KT}L{KX-KV} {KB-26}Q{KX-KV} {KB} {KX-KV+28} {KB}H{KX+KV-28}Q{KX+KV} {KB} {KX+KV} {KB-26}L{KX+KW} {KT}',stroke=TEAL,sw=13); s.path(f'M{KX-KW-1} {KT+16}L{KX-KV+1} {KB-36}',stroke=TEALL,sw=4.5)
s.circle(KX-KW,KT,10,TEAL); s.circle(KX+KW,KT,10,TEAL)

# ================================================================== lawn
def blades(y,x0,x1,step,h,cols,seed):
    r=random.Random(seed); ds={q:'' for q in cols}; x=x0
    while x<x1:
        hh=h*r.uniform(.55,1.2); w=step*r.uniform(.9,1.4); l=r.uniform(-8,8); ds[r.choice(cols)]+=f'M{f1(x)} {y}Q{f1(x+w*.3)} {f1(y-hh*.5)} {f1(x+w*.5+l)} {f1(y-hh)}Q{f1(x+w*.8)} {f1(y-hh*.5)} {f1(x+w)} {y}Z'; x+=step*.72
    for q,d in ds.items(): s.path(d,q)
blades(GY+4,-10,1610,17,34,('#2f9f5c','#37ad66'),1)
wave='M-4 {0}'.format(GY-2)+''.join(f'Q{x+20} {GY+(38 if (x//40)%2 else 30)} {x+40} {GY+(22 if (x//40)%3 else 28)}' for x in range(-4,1604,40))
s.path(f'M-4 {GY-2}H1604V{GY+22}'+''.join(f'Q{x-20} {GY+(44 if (x//40)%2 else 32)} {x-40} {GY+(20 if (x//40)%3 else 27)}' for x in range(1604,-4,-40))+'Z','#2b9457'); s.rect(-4,GY-3,1608,15,'#4cc878')

# ================================================================== flowers
OLD,OLDD,NEW,NEWD='#1d8a50','#11603a','#a5f26a','#58c94c'
def stempts(x,ytop,sway,n=40):
    P0,P1,P2,P3=(x,GY+8),(x+sway,GY-(GY-ytop)*.33),(x-sway,GY-(GY-ytop)*.66),(x,ytop); out=[]
    for i in range(n+1): t=i/n; u=1-t; out.append(tuple(u**3*a+3*u*u*t*b+3*u*t*t*c_+t**3*d for a,b,c_,d in zip(P0,P1,P2,P3)))
    return out
def stem(x,ytop,sway,usual,w):
    """dark green up to the usual height, fresh green above it"""
    pts=stempts(x,ytop,sway,80); lo=[p for p in pts if p[1]>=usual]; hi=[p for p in pts if p[1]<=usual+3]
    L=lambda q,dx=0: 'M'+'L'.join(f'{f1(a+dx)} {f1(b)}' for a,b in q)
    for q,col,dk in ((lo,OLD,OLDD),(hi,NEW,NEWD)): s.path(L(q),stroke=dk,sw=w,cap='butt'); s.path(L(q,-w*.13),stroke=col,sw=w*.74,cap='butt'); s.path(L(q,-w*.3),stroke=lighten(col,.35),sw=w*.13,cap='butt')
    return min(lo,key=lambda p:p[1])[0]
def leaf(x,y,L,W,ang,new=False):
    col,dk=(NEW,NEWD) if new else (OLD,OLDD)
    left=cos(ang)<0
    with s.at(x,y,1,ang+180 if left else ang,flip=left):
        s.path(f'M0 0C{L*.18} {-W} {L*.66} {-W*1.05} {L} {-W*.10}C{L*.74} {W*.78} {L*.26} {W*.72} 0 0Z',dk); s.path(f'M0 0C{L*.18} {-W} {L*.66} {-W*1.05} {L} {-W*.10}C{L*.66} {-W*.16} {L*.32} {-W*.12} 0 0Z',col); s.path(f'M{L*.24} {-W*.50}C{L*.38} {-W*.70} {L*.52} {-W*.72} {L*.64} {-W*.62}',stroke=lighten(col,.38),sw=5)
FLAG,FLAGD='#d81e4a','#96103a'
def stake(x,y,text=None):
    """a stake that ends at the usual height, with a red flag"""
    s.rect(x-6,y-2,12,GY+16-y,'#c9864a',r=3); s.rect(x+1,y-2,5,GY+16-y,'#955a30',r=2); s.circle(x,y-4,8,GOLD)
    if text: w=text_w(text,38,800)+62; s.path(f'M{x-4} {y+4}H{f1(x-w)}l20 24l-20 24H{x-4}Z',FLAGD); s.path(f'M{x-4} {y}H{f1(x-w)}l20 24l-20 24H{x-4}Z',FLAG); s.label(x-(w-22)/2-4,y+25,text,size=38,color='#ffffff',weight=800)
    else: s.path(f'M{x-4} {y+3}h-58l15 18l-15 18h58Z',FLAGD); s.path(f'M{x-4} {y}h-58l15 18l-15 18h58Z',FLAG)
def banner(x,y,text,tail,size=44,w=None):
    w=w or text_w(text,size,800)+(56 if len(text)<9 else 44); h=62; a,b=x-w/2,x+w/2; dk=darken(tail,.28)
    for sx,e in ((-1,a),(1,b)): s.path(f'M{f1(e-sx*24)} {y-h/2+13}H{f1(e+sx*21)}L{f1(e+sx*8)} {y+13}L{f1(e+sx*21)} {y+h/2+13}H{f1(e-sx*24)}Z',tail); s.poly([(e,y+h/2),(e-sx*24,y+h/2),(e-sx*24,y+h/2+13)],dk)
    s.rect(a,y-h/2,w,h,'#ffe2ad',r=7); s.rect(a,y-h/2,w,h-6,'#fff7e6',r=7); s.label(x,y-2,text,size=size,color=INK,weight=800); return b
def winner(x,y,r=29):
    """green rosette: this wording wins, and it is the right answer"""
    for a in (-24,24):
        with s.at(x,y,1,a): s.path(f'M-12 {r*.6}V{r*1.95}L0 {r*1.62}L12 {r*1.95}V{r*.6}Z','#15784a')
    pts=[P(x,y,r*(1.16 if k%2 else 1.0),k*11.25) for k in range(32)]; s.poly(pts,'#1c9a5b'); s.circle(x,y,r*.86,'#35c977'); s.path(f'M{x-r*.44} {y+r*.02}L{x-r*.10} {y+r*.36}L{x+r*.48} {y-r*.36}',stroke='#ffffff',sw=r*.26)

FL=[('bathtub',XB,150,.98,612,'bathtub','#5f2fd8',34,10),('cup',XC,286,.88,450,'cup','#d81f78',24,-8),('puddle',XP,312,.88,474,'puddle','#e8453a',22,8),('whirlpool',XW,366,.98,712,'whirlpool bath','#f08a0c',20,0)]
# bathtub
stake(XB-44,612); stem(XB,283,14,612,34)
leaf(XB+8,716,126,40,-24); leaf(XB-6,700,104,34,-158); leaf(XB+10,560,116,34,-30,True); leaf(XB-10,524,100,30,-150,True); leaf(XB+10,458,92,27,-34,True)
# cup
stake(XC-38,450); stem(XC,413,-12,450,24)
leaf(XC+4,700,104,36,-32); leaf(XC-6,690,104,34,-150); leaf(XC+8,622,122,36,-28); leaf(XC-8,588,92,30,-148); leaf(XC+6,530,104,31,-30)
# puddle
stake(XP-38,474); stem(XP,438,12,474,22)
leaf(XP+4,714,124,38,-28); leaf(XP-6,704,90,30,-154); leaf(XP+8,624,118,35,-30); leaf(XP-4,600,80,27,-150); leaf(XP+8,540,96,29,-32)
# whirlpool bath
s.circle(XW,366,202,'#fffbe0',opacity=.45); s.circle(XW,366,172,'#fff3b0',opacity=.55)
stem(XW,500,8,712,20); leaf(XW-4,664,86,27,-152,True); leaf(XW-2,592,72,23,-150,True)
def notonlist(x,y,w=284,h=60):
    for dx in (-84,84): s.line(x+dx,y-h/2-34,x+dx,y-h/2+6,'#8a5a2c',5)
    s.rect(x-w/2+5,y-h/2+7,w,h,NIGHT,r=12,opacity=.25); s.rect(x-w/2,y-h/2,w,h,'#4a1260',r=12); s.rect(x-w/2+6,y-h/2+6,w-12,h-12,'none',r=8,stroke='#8d55a8',sw=3); s.label(x,y,'not on the list',size=38,color='#ffffff',weight=800)
    for dx in (-84,84): s.circle(x+dx,y-h/2+6,5,GOLD)
for (item,x,y,k,us,name,tail,w,rot) in FL:
    flower(x,y,k,item,tilt=rot*.5)
    if item=='bathtub': notonlist(x+2,346)
    b=banner(x,y+106*k+4,name,tail)
    if item=='whirlpool': winner(x-(b-x)-26,y+106*k-26,36)
stake(XW-36,712,'usual height')

# ================================================================== Chip, dressed for a swim, measures the winner
CC=CYAN; CHX,CHY,CS=1138,GY-.825*228+4,228; K=CS/200
TX,TT=XW+58,541                                                                # the tape: one stripe is as long as the usual height
s.line(XW-36,712,TX+22,712,FLAG,5)
for i in range(7):
    y1=712-30*i; y0=max(TT,y1-30)
    if y0<y1: s.rect(TX-20,y0,40,y1-y0,'#ffe14d' if i%2 else '#fffdf2'); s.rect(TX+12,y0,8,y1-y0,'#f0bf2f' if i%2 else '#e3dcf2')
s.path(''.join(f'M{TX-20} {y}h{22 if (712-y)%30==0 else 13}' for y in range(712,TT+20,-10)),stroke=INK,sw=3.4,cap='butt'); s.rect(TX-25,707,50,11,'#8b95c9',r=3); s.rect(TX-25,707,50,4,'#c3cbee',r=2)
def B(lx,ly): return CHX+K*lx,CHY+K*ly
arm=darken(CC,.12)
def mitt(x,y,ang,up=False,k=K):
    """white glove, fingers folded; up=True shows a fist seen from the front"""
    with s.at(x,y,k,ang):
        s.circle(0,0,18,'#ffffff'); s.path('M-8 17a18 18 0 0 0 25 -13',stroke='#d9d3ee',sw=5)
        if up:
            for dx in (-14,-5,4): s.rect(dx,-21,10,20,'#ffffff',r=5)
            s.path('M-4.5 -14V-4M4.5 -14V-4',stroke='#c9c0e6',sw=2.6)
        else: s.rect(-20,-16,15,12,'#ffffff',r=6); s.rect(-23,-5,17,12,'#ffffff',r=6); s.rect(-20,6,15,11,'#ffffff',r=5.5); s.path('M-17 -4H-7M-19 7H-7',stroke='#c9c0e6',sw=2.8)
with s.at(CHX,CHY,K):                                                          # snorkel, behind the body
    D='M66 -84C78 -118 88 -140 88 -176'; s.path(D,stroke='#a11f5c',sw=23); s.path(D,stroke=PINK,sw=17); s.path('M62 -86C74 -120 83 -140 83 -172',stroke='#ff9cc8',sw=4); s.path('M88 -166V-188',stroke='#ffd23f',sw=25,cap='butt'); s.path('M95 -166V-188',stroke='#f0a21c',sw=9,cap='butt'); s.path('M70 -118l22 7',stroke='#ffffff',sw=7,cap='butt')
s.path('M{} {}Q1304 576 1286 466'.format(*map(f1,B(92,14))),stroke=arm,sw=17*K)
s.path('M{} {}Q962 674 896 560'.format(*map(f1,B(-92,20))),stroke=arm,sw=17*K)
s.ellipse(CHX+8,GY+6,132,9,'#1f7a48',opacity=.6); s.chip(CHX,CHY,CS,pose='stand',mood='joy',color=CC,shoes=AMBER,arms=False,look=(-6,-3),shadow=False)
with s.at(CHX,CHY,K):
    for sx in (-1,1): s.path(f'M{sx*22} 163C{sx*30} 136 {sx*58} 136 {sx*70} 147C{sx*92} 149 {sx*112} 153 {sx*119} 162Q{sx*119} 169 {sx*110} 169H{sx*28}Q{sx*21} 169 {sx*22} 163Z','#ff8a1f' if sx<0 else '#ea6f0c'); s.path(f'M{sx*66} 154L{sx*104} 161M{sx*56} 160L{sx*92} 164',stroke='#c9550a',sw=3.5)      # swim fins
    s.path('M-99 -72Q-94 -98 -58 -101M99 -72Q94 -98 58 -101',stroke='#3a2a8c',sw=13)                                  # swim mask pushed up
    s.path('M-66 -124Q-66 -141 -48 -141H48Q66 -141 66 -124V-96Q66 -79 49 -79H23Q12 -79 8 -88Q0 -98 -8 -88Q-12 -79 -23 -79H-49Q-66 -79 -66 -96Z',PINK); s.path('M66 -114V-96Q66 -79 49 -79H23Q12 -79 8 -88Q30 -85 41 -92T66 -114Z','#c42a72')
    s.path('M-54 -122Q-54 -130 -45 -130H45Q54 -130 54 -122V-99Q54 -90 45 -90H27Q18 -90 14 -98Q0 -113 -14 -98Q-18 -90 -27 -90H-45Q-54 -90 -54 -99Z','#bdf2ff'); s.path('M-42 -98L-22 -127M-29 -96L-7 -127',stroke='#ffffff',sw=6)
s.circle(TX+3,TT+5,32,'#a11f5c'); s.circle(TX,TT,32,PINK); s.circle(TX,TT,19,'#ffd0e4'); s.circle(TX,TT,7,'#c42a72'); s.path(f'M{TX-23} {TT-8}a24 24 0 0 1 14 -15',stroke='#ffc2dc',sw=5)      # case of the tape
mitt(TX+30,TT+14,10); mitt(1286,456,-6,True)
for x,y,z,q in ((966,238,20,'#ffffff'),(906,176,12,'#fff3b0'),(1002,346,14,'#ffffff'),(722,196,13,'#ffffff')): star4(x,y,z,q)

# ================================================================== small life
for x,w in ((XB,58),(XB-44,26),(XC,46),(XC-38,26),(XW,40),(XP,46),(XP-38,26),(CHX-70,0)):
    if w: blades(GY+15,x-w*.5-6,x+w*.5-4,11,24,('#37ad66','#4cc878'),x)
def daisy(x,y,h,col,mid='#ffd23f',k=1):
    s.path(f'M{x} {y}Q{x+4} {y-h*.5} {x} {y-h}',stroke='#1d8a50',sw=5)
    for a in range(7): p=P(x,y-h,9*k,a*360/7-90); s.circle(p[0],p[1],7*k,col)
    s.circle(x,y-h,6*k,mid)
for x,h,q,k in ((34,44,'#ffffff',1),(316,40,'#ffd6ee',1.05),(352,30,'#ffffff',.85),(938,34,'#ffffff',1),(1330,38,'#ffd6ee',1),(1364,28,'#ffffff',.85),(1572,42,'#ffffff',1.05)): daisy(x,GY+8,h,q,k=k)
def bee(x,y,k,flip=False,rot=0):
    with s.at(x,y,k,rot,flip):
        s.ellipse(-6,-24,12,20,'#ffffff',opacity=.85); s.ellipse(10,-25,11,18,'#d8f4ff',opacity=.9)
        B_='M-34 0C-34 -20 -14 -22 4 -22C24 -22 34 -12 34 0C34 12 24 22 4 22C-14 22 -34 20 -34 0Z'; s.path(B_,'#ffc92e'); inside(B_,('M-16 -30H-6V30H-16ZM4 -30H14V30H4Z','#3a2030'),('M-40 8C-10 20 20 18 40 4V30H-40Z','#1b0f3b',.16)); s.path('M-33 0L-44 3',stroke='#3a2030',sw=5)
        s.circle(23,-4,4.4,NIGHT); s.circle(21.6,-5.6,1.6,'#ffffff'); s.path('M20 7q5 4 9 -1',stroke=NIGHT,sw=3); s.path('M22 -20Q28 -34 38 -32M14 -21Q18 -36 28 -38',stroke='#3a2030',sw=3.4); s.circle(38,-32,3.4,'#3a2030'); s.circle(28,-38,3.4,'#3a2030')
s.path('M470 128C500 82 566 74 580 110S520 156 508 122S590 92 618 204',stroke='#ffffff',sw=5,dash='1 13'); bee(646,232,.92,rot=16)
def butterfly(x,y,k,rot,c1,c2):
    with s.at(x,y,k,rot):
        for sx in (-1,1): s.path(f'M0 -4C{sx*14} -44 {sx*52} -52 {sx*54} -26C{sx*55} -6 {sx*24} 4 0 4Z',c1); s.path(f'M0 2C{sx*22} 2 {sx*42} 12 {sx*36} 30C{sx*28} 46 {sx*6} 30 0 8Z',c2); s.circle(sx*36,-28,7,'#fff6d9'); s.circle(sx*24,22,5,'#fff6d9')
        s.rect(-4,-20,8,42,'#3a2030',r=4); s.path('M-2 -19Q-8 -34 -16 -36M2 -19Q8 -34 16 -36',stroke='#3a2030',sw=3)
butterfly(1296,286,.82,16,'#7a4ff0','#27c7e8')
for x,y,r in ((322,150,13),(338,118,8),(318,92,6),(26,92,10),(40,58,6),(262,44,9)): bubble(x,y,r)
# a worm on the left, a mole asleep on the right
def bez(p,n=18):
    out=[]
    for i in range(0,len(p)-1,3):
        for k in range(n+(i+4>=len(p))): u=k/n; v=1-u; out.append(tuple(v**3*a+3*v*v*u*b+3*v*u*u*c_+u**3*d for a,b,c_,d in zip(*p[i:i+4])))
    return out
WP=bez([(74,962),(92,896),(140,888),(156,934),(172,980),(222,984),(238,932),(246,908),(262,900),(286,904)]); W1='M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in WP)
s.raw('<g transform="translate(5 8)">'); s.path(W1,stroke='#5f2168',sw=33); s.raw('</g>'); s.path(W1,stroke='#d9507f',sw=33); s.raw('<g transform="translate(-1.5 -3)">'); s.path(W1,stroke='#ff8fb4',sw=26); s.raw('</g>')
d=''
for i in range(5,len(WP)-9,5): (x0,y0),(x1,y1)=WP[i-1],WP[i+1]; l=math.hypot(x1-x0,y1-y0); nx,ny=-(y1-y0)/l,(x1-x0)/l; x,y=WP[i]; d+=f'M{f1(x+nx*12)} {f1(y+ny*12-1)}L{f1(x-nx*12)} {f1(y-ny*12-1)}'
s.path(d,stroke='#e8668f',sw=4); s.circle(285,896,4.6,NIGHT); s.circle(298,899,4.6,NIGHT); s.circle(283.6,894.4,1.6,'#ffffff'); s.circle(296.6,897.4,1.6,'#ffffff'); s.path('M283 909q8 8 16 1',stroke=NIGHT,sw=3.4); s.ellipse(276,906,5,3.4,'#ff5f94',opacity=.7)
with s.at(1314,944):
    H_='M-182 70C-192 -8 -124 -90 -4 -90S182 -30 186 70Z'; s.path('M-191 70C-202 -14 -130 -100 -4 -100S192 -38 196 70Z','#b56bb0'); s.path(H_,'#4c1a58'); inside(H_,('M-190 76C-140 36 140 36 190 76Z','#6b2a74'))
    s.raw('<g transform="translate(0 -8) scale(.93)">'); B_='M-74 90C-82 14 -56 -26 0 -26S82 14 74 90Z'; s.path(B_,'#8a74cf'); inside(B_,('M18 -30C56 4 56 48 34 80H90V-30Z','#6c57b0'))
    for sx in (-1,1):
        s.path(f'M{sx*98} 60C{sx*108} 32 {sx*66} 22 {sx*58} 42C{sx*54} 56 {sx*66} 66 {sx*80} 66Z','#ff9fc0' if sx<0 else '#ec7fa8'); s.path(f'M{sx*96} 52l{sx*9} 5M{sx*90} 40l{sx*9} -1M{sx*79} 33l{sx*4} -8',stroke='#fff1fb',sw=5)
    s.ellipse(0,18,34,24,'#d9ccff'); s.path('M0 -4C10 -4 15 2 11 9C7 15 -7 15 -11 9C-15 2 -10 -4 0 -4Z','#ff6f9f'); s.ellipse(-4,1,3.4,2.2,'#ffd0e0'); s.path('M0 14V22M-13 23Q0 33 13 23',stroke=NIGHT,sw=3.4); s.rect(-6,26,12,9,'#ffffff',r=2.5); s.line(0,26,0,34,'#c9c0e6',2)
    s.path('M-32 14l-26 -5M-32 21l-27 3M32 14l26 -5M32 21l27 3',stroke='#4c3a86',sw=2.6)
    for sx in (-1,1): s.ellipse(sx*25,-6,5,6.4,NIGHT); s.circle(sx*25-1.6,-8.4,1.9,'#ffffff')
    s.path('M-56 -20C-78 -40 -60 -72 -32 -68C-20 -86 22 -86 32 -68C62 -72 78 -38 56 -20Z',CYAN); s.path('M20 -78C30 -78 34 -72 32 -68C62 -72 78 -38 56 -20H30C44 -42 40 -64 20 -78Z','#1391bd'); s.path('M-60 -20Q0 -38 60 -20',stroke='#ffffff',sw=11)
    for x,y in ((-40,-46),(-16,-62),(-10,-40),(14,-54),(38,-46)): s.circle(x,y,5,'#ffffff')
    s.raw('</g>')
s.save('/home/user/sky-book/art/chicago-holtzman-2.svg')
