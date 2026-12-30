import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# The castle is the AI. Two pictures with legs want to come in; the flag on each pole shows how sure the castle is that it knows them.
# Chip tickles both with the same light feather: the dog's flag jumps over the red line, the bedroom's flag hardly moves.
s=Scene('illinois-srikant-1','harbor',title='A tiny nudge at the castle gate',
  desc='Chip, a yellow gatekeeper with a feather in each hand, gives two walking picture frames the same tiny tickle in front of a friendly castle. The dog picture laughs and its blue flag jumps from a dotted outline to high above a thick red cutoff line. The bedroom picture stays calm and its flag, which started at the same height, rises only a little and stays below the line.')
c=s.c; INK=c.ink; R=random.Random(11); cos,sin,rad=math.cos,math.sin,math.radians
ST,STL,STD,STDD,STX='#fbc28c','#ffdcb1','#eda66b','#cf8250','#a95a3a'      # sunny stone, light to deep
RED,REDL,REDD='#f0304a','#ff8088','#b5143a'
BLUE,BLUEL,BLUED='#2257d6','#6c9bff','#163a9c'
TEAL,VIO,GOLD='#1fb39a','#8259f2','#ffcf4a'
ROOF='#2b6cc4'

# ------------------------------------------------------------------ helpers
def solid(d,col,dx=-9,dy=-8,k=.24,dark=None):
    """a flat shape with a darker plane along its right and lower side"""
    cp=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); s.path(d,dark or darken(col,k)); s.raw(f'<g transform="translate({dx} {dy})">'); s.path(d,col); s.raw('</g></g>')
def rrd(x,y,w,h,r): return f'M{f1(x+r)} {f1(y)}H{f1(x+w-r)}a{r} {r} 0 0 1 {r} {r}V{f1(y+h-r)}a{r} {r} 0 0 1 {-r} {r}H{f1(x+r)}a{r} {r} 0 0 1 {-r} {-r}V{f1(y+r)}a{r} {r} 0 0 1 {r} {-r}Z'
def archd(x,y,w,h):
    """round-topped window or gate; x,y = middle of the sill"""
    r=w/2; return f'M{f1(x-r)} {f1(y)}V{f1(y-h+r)}A{f1(r)} {f1(r)} 0 0 1 {f1(x+r)} {f1(y-h+r)}V{f1(y)}Z'
def bricks(x0,y0,x1,y1,p=.26,rh=37,bw=86,tones=(('#ffd3a2',.6),('#f2b077',1)),skip=()):
    dl={}; y=y0; j=0
    while y<y1-8:
        x=x0-(bw/2 if j%2 else 0)
        while x<x1:
            a,b=max(x,x0)+4,min(x+bw,x1)-4; q=R.random()
            if q<p and b-a>26 and not any(a<u+w and b>u and y<v+h and y+rh>v for u,v,w,h in skip):
                t=tones[0][0] if R.random()<tones[0][1] else tones[1][0]; h=min(rh-8,y1-y-8); dl[t]=dl.get(t,'')+rrd(a,y+4,b-a,h,6)
            x+=bw
        y+=rh; j+=1
    for t,d in dl.items(): s.path(d,t)
def star5(x,y,r,col,rot=0,inner=.45):
    s.poly([(x+(r if i%2==0 else r*inner)*sin(rad(rot+i*36)),y-(r if i%2==0 else r*inner)*cos(rad(rot+i*36))) for i in range(10)],col,stroke=col,sw=r*.16)
def star4(x,y,z,col='#ffffff'):
    e=z*.27; s.path(f'M{f1(x)} {f1(y-z)}Q{f1(x+e*.6)} {f1(y-e*.6)} {f1(x+z)} {f1(y)}Q{f1(x+e*.6)} {f1(y+e*.6)} {f1(x)} {f1(y+z)}Q{f1(x-e*.6)} {f1(y+e*.6)} {f1(x-z)} {f1(y)}Q{f1(x-e*.6)} {f1(y-e*.6)} {f1(x)} {f1(y-z)}Z',col)
def limb(d,col,w=19): s.path(d,stroke=darken(col,.34),sw=w); s.raw('<g transform="translate(-2 -2)">'); s.path(d,stroke=col,sw=w-5); s.raw('</g>')
def mitt(x,y,r=19): s.circle(x+1.5,y+2,r,'#c9cdea'); s.circle(x-1,y-1,r-1.5,'#ffffff')

# ------------------------------------------------------------------ morning sky
s.rect(-2,-2,1604,420,s.grad('#1c62b8','#58a9ee','#c9ecff'))
s.rays(96,-20,'#9ad8ff',n=26,r=1800,opacity=.26)
s.sun(96,24,52,'#ffe27a')
def cloud(x,y,w):
    """x,y = middle of the flat base"""
    u=w/10; C=((-3.4,-1.1,1.5),(-1.7,-2.3,2.1),(.9,-2.9,2.6),(3.2,-1.5,1.8)); cl=''.join(f'<circle cx="{f1(x+a*u)}" cy="{f1(y+b*u)}" r="{f1(r*u)}"/>' for a,b,r in C)+f'<rect x="{f1(x-4.6*u)}" y="{f1(y-1.8*u)}" width="{f1(9.4*u)}" height="{f1(1.8*u)}" rx="{f1(.9*u)}"/>'
    cp=s.clip(f'<rect x="{f1(x-6*u)}" y="{f1(y-9*u)}" width="{f1(12*u)}" height="{f1(9*u)}"/>'); s.raw(f'<g clip-path="{cp}"><g fill="#c3e0fa">{cl}</g>'); q=s.clip(cl); s.raw(f'<g clip-path="{q}"><g fill="#ffffff" transform="translate({f1(-.35*u)} {f1(-.85*u)})">{cl}</g></g></g>')
for x,y,w in ((388,124,190),(1000,62,150),(1292,86,220),(1538,140,160),(640,44,120)): cloud(x,y,w)
def gull(x,y,k): s.path(f'M{x-26*k} {y-9*k}Q{x-13*k} {y-17*k} {x} {y}Q{x+13*k} {y-17*k} {x+26*k} {y-9*k}Q{x+12*k} {y-9*k} {x} {y+7*k}Q{x-12*k} {y-9*k} {x-26*k} {y-9*k}Z','#ffffff')
gull(262,40,.9); gull(214,72,.6); gull(596,84,.7); gull(1158,34,.62)

# ------------------------------------------------------------------ the nine other things this castle knows, peeping over the wall
def friend(x,y,prop,frame,bg,rot=0,z=96,flip=False):
    """a small framed picture that looks over the parapet; y = top of the parapet"""
    with s.at(x,y-z*.42,1,rot):
        a=z/2; s.rect(-a+5,-a+6,z,z*1.12,NIGHT,r=13,opacity=.25); solid(rrd(-a,-a,z,z*1.12,13),frame,-6,-5); cp=s.clip(f'<path d="{rrd(-a+9,-a+9,z-18,z,7)}"/>')
        s.raw(f'<g clip-path="{cp}">'); s.rect(-a,-a,z,z*1.2,bg); s.path(f'M{-a} {z*.26}Q{-a*.2} {z*.12} {a} {z*.24}V{z}H{-a}Z',mix(bg,'#2fae6d',.55)); s.prop(prop,0,1,z*.74,flip=flip); s.raw('</g>')
def grip(x,y):
    for sx in (-1,1):
        s.rect(x+sx*29-13,y+3,28,15,STDD,r=6,opacity=.6)
        for k in (-1,0,1): s.rect(x+sx*29+k*8.4-4.4,y-8,8.8,21,'#c4c9ec' if k==1 else '#dfe2f8',r=4.4); s.rect(x+sx*29+k*8.4-4.4,y-8,7,19,'#ffffff',r=3.5)
W0,WC=188,150           # top of the side walls, top of the gatehouse
L=[(56,'cat-face','#ff7a59','#bfe8ff',-5,0),(190,'delivery-truck','#ffcf4a','#a9dcff',4,1),(347,'frog','#8259f2','#ffe7a8',-3,0)]
M=[(682,'ship','#ffffff','#9fd8ff',-4,0),(800,'horse-face','#ff5a4d','#ffe3a0',2,1),(918,'airplane','#ffcf4a','#7cc4ff',5,1)]
N=[(1260,'bird','#2fc2a0','#fff0c2',-4,0),(1407,'deer','#ff7a59','#c8f0b8',4,0),(1550,'automobile','#8259f2','#a9dcff',-3,0)]
for f in L+N: friend(f[0],W0,*f[1:5],flip=bool(f[5]))
for f in M: friend(f[0],WC,*f[1:5],z=88,flip=bool(f[5]))

# ------------------------------------------------------------------ side walls with battlements
def merlons(xs,w,y,h,g):
    for x in xs:
        s.rect(x,y-h,w,h+4,ST); s.rect(x+w-11,y-h,11,h+4,STD); s.rect(x-4,y-h-9,w+8,13,STL,r=3); s.rect(x+w-9,y-h-9,13,13,'#f3bd86',r=3)
for a,b,xs in ((-10,430,(-44,93,250,392)),(1170,1612,(1158,1310,1450,1592))):
    merlons(xs,54,W0,44,0); s.rect(a,W0,b-a,640,s.grad('#ffcb96','#f9ba86','#e99a72')); s.rect(a,W0,b-a,14,STL); s.rect(a,W0+14,b-a,6,STD)
bricks(-10,226,430,800,skip=[(236,470,190,130)]); bricks(1170,226,1610,800,skip=[(1356,395,190,205)])
for f in L+N: grip(f[0],W0)
# arrow slits
for x in (64,1300):
    s.path(archd(x,318,30,74),STL); s.path(archd(x+1,316,18,64),'#6b3550')

# ------------------------------------------------------------------ gatehouse: the castle's face
GX0,GX1=548,1052
merlons((GX0+8,714,832,GX1-62),54,WC,40,0)
s.rect(GX0,WC,GX1-GX0,660,s.grad('#ffd19e','#fbbf8a','#eda276')); s.rect(GX0,WC,GX1-GX0,14,STL); s.rect(GX0,WC+14,GX1-GX0,6,STD)
bricks(GX0,WC+26,GX1,800,skip=[(640,196,320,140),(560,398,480,402)])
for f in M: grip(f[0],WC)

# round towers
def tower(cx,r,top,bot):
    x0,x1=cx-r,cx+r; b=lambda y:(650-y)*.036                 # rings bulge upwards above our eye level
    s.rect(x0,top,2*r,bot-top,ST); s.rect(x0+r*.14,top,r*.46,bot-top,'#ffd7a8'); s.rect(x1-r*.62,top,r*.62,bot-top,'#efae78'); s.rect(x1-r*.24,top,r*.24,bot-top,STDD)
    d1=d2=''
    for k,(u,w,y) in enumerate(((-.6,.5,214),(.05,.4,262),(-.75,.4,300),(-.1,.55,420),(.2,.42,610),(-.7,.5,640),(-.3,.5,690),(.1,.45,742))):
        a,q=cx+r*u,cx+r*(u+w); ya,yq=y-b(y)*math.sqrt(1-u*u),y-b(y)*math.sqrt(max(0,1-(u+w)**2)); t=f'M{f1(a)} {f1(ya)}L{f1(q)} {f1(yq)}V{f1(yq+24)}L{f1(a)} {f1(ya+24)}Z'
        if k%2: d1+=t
        else: d2+=t
    s.path(d1,'#ffe2bd',stroke='#ffe2bd',sw=6); s.path(d2,'#eea96f',stroke='#eea96f',sw=6)
    # crown and roof
    R2=r+15; y=top; q=b(y)*1.6
    s.path(f'M{x0-15} {y}Q{cx} {f1(y-2*q)} {x1+15} {y}V{y+34}Q{cx} {f1(y+34-2*q)} {x0-15} {y+34}Z',STL); s.path(f'M{cx+r*.42} {f1(y-q*.8)}L{x1+15} {y}V{y+34}L{cx+r*.42} {f1(y+34-q*.8)}Z',STD)
    s.path(f'M{x0} {y+34}Q{cx} {f1(y+34-1.72*q)} {x1} {y+34}V{y+44}Q{cx} {f1(y+44-1.72*q)} {x0} {y+44}Z',STDD); s.path(f'M{x0-15} {y+24}Q{cx} {f1(y+24-2*q)} {x1+15} {y+24}V{y+35}Q{cx} {f1(y+35-2*q)} {x0-15} {y+35}Z',STD)
    ay=y-112; s.path(f'M{x0-26} {y+4}Q{cx} {f1(y+4-2*q)} {x1+26} {y+4}L{cx} {ay}Z',ROOF); s.path(f'M{cx} {ay}L{x1+26} {y+4}Q{cx+r*.8} {f1(y-q*.7)} {cx+r*.32} {f1(y+3-q)}Z',darken(ROOF,.3)); s.path(f'M{cx-6} {ay+24}L{cx-r*.72} {y-22}',stroke=lighten(ROOF,.45),sw=8)
    for k in (.42,.72):                                      # rows of tiles
        w=(r+26)*k; yy=ay+(y+4-ay)*k; s.path(f'M{f1(cx-w)} {f1(yy)}Q{cx} {f1(yy-2*q*k)} {f1(cx+w)} {f1(yy)}',stroke=darken(ROOF,.22),sw=5)
    s.circle(cx,ay-2,8,GOLD)
TWL,TWR,TR=492,1108,70
for cx in (TWL,TWR): tower(cx,TR,140,812)

# ------------------------------------------------------------------ the thick red line, painted right across
LY,LH=350,30
def redband(a,b): s.rect(a,LY,b-a,LH,RED); s.rect(a,LY,b-a,7,REDL); s.rect(a,LY+LH-7,b-a,7,REDD)
redband(-10,TWL-TR); redband(TWR+TR,1612); redband(TWL+TR,TWR-TR)
for cx in (TWL,TWR):
    q=(650-LY)*.036*1.6; a,b=cx-TR,cx+TR; ring=lambda y0,y1,col: s.path(f'M{a} {y0}Q{cx} {f1(y0-2*q)} {b} {y0}V{y1}Q{cx} {f1(y1-2*q)} {a} {y1}Z',col)
    ring(LY,LY+LH,RED); ring(LY,LY+7,REDL); ring(LY+LH-7,LY+LH,REDD); s.path(f'M{f1(cx+TR*.38)} {f1(LY-q*.86)}L{b} {LY}V{LY+LH}L{f1(cx+TR*.38)} {f1(LY+LH-q*.86)}Z',REDD,opacity=.55)
for x,h in ((28,26),(150,15),(596,30),(1010,18),(1216,28),(1330,14),(1572,24)): s.path(f'M{x-6} {LY+LH-3}h12v{h}a6 6 0 0 1 -12 0Z',RED)       # drips of paint

s.poly([(TWL+TR,176),(TWL+TR+30,202),(TWL+TR+30,800),(TWL+TR,800)],NIGHT,opacity=.13); s.poly([(TWR+TR,186),(TWR+TR+44,222),(TWR+TR+44,800),(TWR+TR,800)],NIGHT,opacity=.13)

# the castle's eyes, watching the dog
for x in (706,894):
    s.path(archd(x+5,326,112,128),STDD); s.path(archd(x,322,112,128),STL); s.path(archd(x,314,88,110),'#2a2f6e'); cp=s.clip(f'<path d="{archd(x,314,88,110)}"/>')
    s.raw(f'<g clip-path="{cp}">'); s.path(archd(x-5,320,88,110),'#fffaf0'); s.ellipse(x-15,278,25,32,NIGHT); s.circle(x-24,265,9.5,'#ffffff'); s.circle(x-7,290,4.5,'#ffffff'); s.raw('</g>')
    s.rect(x-62,314,124,14,STL,r=4); s.rect(x-62,322,124,8,STD,r=4)
    s.path(f'M{x-52} 212Q{x} 164 {x+52} 212',stroke=darken(ROOF,.3),sw=17); s.path(f'M{x-52} 209Q{x} 161 {x+52} 209',stroke=ROOF,sw=13)

s.circle(804,262,37,STDD); s.circle(800,257,36,'#dd9c1c'); s.circle(798,255,33,GOLD); s.path('M775 247a26 26 0 0 1 15 -15',stroke='#fff3c4',sw=5); s.label(800,257,'AI',size=42,color=INK,weight=900)

# ------------------------------------------------------------------ the gate
GX,GR,GO,SP=800,195,236,640; BASE=806
cp=s.clip(f'<path d="{archd(GX,BASE,2*GR,BASE-SP+GR)}"/>')
s.path(archd(GX+6,BASE,2*GO,BASE-SP+GO),STDD)
n=15
for i in range(n):
    a0,a1=math.pi*(1+i/n),math.pi*(1+(i+1)/n); g=.012; q=[(GX+GO*cos(a0+g),SP+GO*sin(a0+g)),(GX+GO*cos(a1-g),SP+GO*sin(a1-g)),(GX+GR*cos(a1-g*1.2),SP+GR*sin(a1-g*1.2)),(GX+GR*cos(a0+g*1.2),SP+GR*sin(a0+g*1.2))]
    s.poly(q,(STL if i%2 else '#ffcf9c') if i<n*.62 else ('#f6be8a' if i%2 else '#eaa870'))
for sx in (-1,1):
    for j in range(4): h=(BASE-SP)/4; s.rect(GX+(GR if sx>0 else -GO),SP+j*h+2,GO-GR,h-4,(('#ffcf9c' if j%2 else STL) if sx<0 else ('#eaa870' if j%2 else '#f6be8a')),r=3)
s.raw(f'<g clip-path="{cp}">'); s.rect(580,430,440,390,'#15245f'); s.path(archd(GX-16,BASE+10,330,320),'#1e3a86'); s.path(archd(GX-26,BASE+10,264,262),'#2c58b4')
s.path(archd(GX-26,BASE+10,222,220),'#ffd98f')
s.poly([(600,820),(690,792),(860,792),(1000,820)],'#3c4aa0')
for x in range(622,1000,44): s.rect(x-8,430,16,74,'#b06f35'); s.rect(x+2,430,6,74,'#7d4622'); s.poly([(x-8,503),(x+8,503),(x,528)],'#e7b26a'); s.poly([(x+2,503),(x+8,503),(x,528)],'#b98241')
s.rect(600,470,400,15,'#b06f35'); s.rect(600,479,400,6,'#7d4622')
s.raw('</g>')

# yes and no shields on the towers
def crest(x,y,col,ok):
    for sx in (-1,1): s.line(x+sx*26,y-58,x+sx*30,y-36,'#7d4622',6)
    s.rect(x-36,y-64,72,12,'#b06f35',r=5)
    d=f'M{x-42} {y-42}Q{x} {y-30} {x+42} {y-42}C{x+46} {y+6} {x+28} {y+38} {x} {y+54}C{x-28} {y+38} {x-46} {y+6} {x-42} {y-42}Z'
    s.raw('<g transform="translate(6 9)">'); s.path(d,NIGHT,opacity=.24); s.raw('</g>'); s.path(d,'#ffffff',stroke='#ffffff',sw=10); solid(d,col,-8,-6,.22)
    if ok: s.path(f'M{x-20} {y+3}L{x-5} {y+18}L{x+22} {y-15}',stroke='#ffffff',sw=13)
    else: s.path(f'M{x-16} {y-14}L{x+16} {y+18}M{x+16} {y-14}L{x-16} {y+18}',stroke='#ffffff',sw=13)
crest(TWL,508,'#23b26d',True); crest(TWR,508,'#ff5a4d',False)

# "Cutoff" sign in the middle of the line
s.rect(696,336,214,64,NIGHT,r=14,opacity=.25); s.rect(692,332,216,62,'#ffffff',r=14); s.rect(698,338,204,50,REDD,r=10); s.rect(698,338,204,43,'#d81f40',r=10)
for x in (714,886): s.circle(x,361,5,'#ffd0d4')
s.label(800,361,'Cutoff',size=42,color='#ffffff',weight=800)

# ------------------------------------------------------------------ moat, drawbridge, bank
s.rect(-2,806,1604,120,s.grad('#3f97e8','#2467bd')); s.rect(-2,800,1604,12,STX); s.rect(-2,800,1604,5,STDD)
d=''
for x,y,w in ((20,830,70),(60,862,46),(396,836,60),(450,866,84),(398,884,40),(1078,838,56),(1150,868,80),(1180,832,40),(1496,836,70),(1540,870,50)): d+=rrd(x,y,w,7,3)
s.path(d,'#8ccbff')
def pad(x,y,r,f=False):
    s.ellipse(x+3,y+4,r,r*.36,'#1b4f9c'); s.path(f'M{x} {y}L{f1(x+r*.86)} {f1(y-r*.17)}A{r} {f1(r*.36)} 0 1 0 {f1(x+r*.98)} {f1(y+r*.05)}Z','#35c07c'); s.path(f'M{f1(x-r*.7)} {f1(y-r*.05)}Q{f1(x-r*.3)} {f1(y-r*.24)} {f1(x+r*.1)} {f1(y-r*.24)}',stroke='#8fe58f',sw=4)
    if f:
        for a,col in ((-62,'#ff9cc8'),(62,'#e8609c'),(-34,'#ffb9d8'),(34,'#ff8abb'),(0,'#ffd3e6')):
            with s.at(x-4,y-3,1,a): s.path('M0 0C-13 -10 -9 -26 0 -34C9 -26 13 -10 0 0Z',col)
        s.ellipse(x-4,y-5,8,4,GOLD)
pad(424,868,30); pad(500,852,24); pad(470,886,34,True); pad(1532,880,24)
def duckling(x,y,k=1):
    with s.at(x,y,k):
        s.ellipse(0,9,31,5,'#8ccbff'); s.path('M-24 -6C-26 10 -14 12 0 12C18 12 28 4 30 -12C22 -8 16 -8 8 -10C2 -14 -6 -14 -12 -12Z','#ffd84f'); s.path('M4 -4C10 4 22 2 30 -12C30 4 18 12 0 12C-8 12 -14 11 -18 8C-8 8 0 4 4 -4Z','#f0a92a'); s.circle(-13,-19,14,'#ffd84f'); s.path('M-25 -20L-38 -15L-25 -12Z','#ff7a2f'); s.circle(-17,-22,2.8,NIGHT); s.path('M-12 -32q2 -8 8 -7',stroke='#ffd84f',sw=4)
duckling(1088,866,1); duckling(1142,872,.86); duckling(1190,864,.8)
WD,WDL,WDD='#a9603a','#cf8650','#6e3420'
s.poly([(598,800),(1002,800),(1046,912),(554,912)],WD)
for k in range(1,6): y=800+112*(k/6)**1.15; e=44*(y-800)/112; s.path(f'M{f1(598-e)} {f1(y)}H{f1(1002+e)}',stroke=WDD,sw=5,cap='butt'); s.path(f'M{f1(600-e)} {f1(y+6)}H{f1(1000+e)}',stroke=WDL,sw=3,cap='butt')
s.poly([(598,800),(612,800),(574,912),(554,912)],WDL); s.poly([(988,800),(1002,800),(1046,912),(1026,912)],WDD); s.poly([(554,912),(1046,912),(1046,930),(554,930)],WDD)
# near bank
G1,G2,G3='#4cc779','#8fe58f','#2a9a66'
s.path('M-4 900C60 886 130 892 210 898S380 888 470 896S560 912 560 912H1040C1080 908 1120 890 1200 896S1390 890 1460 898S1570 886 1604 896V1004H-4Z',G3); s.path('M-4 908C60 894 130 900 210 906S380 896 470 904S560 920 560 920H1040C1080 916 1120 898 1200 904S1390 898 1460 906S1570 894 1604 904V1004H-4Z',G1)
s.path('M-4 905C60 891 130 897 210 903S380 893 470 901S560 917 560 917M1040 917C1080 913 1120 895 1200 901S1390 895 1460 903S1570 891 1604 901',stroke=G2,sw=8)
s.path('M556 910H1044C1062 944 1096 972 1140 1004H460C504 972 538 944 556 910Z','#ffdfae'); s.path('M1044 910C1062 944 1096 972 1140 1004H1096C1060 972 1030 944 1014 910Z','#eebd84'); s.poly([(554,910),(1046,910),(1048,924),(552,924)],WDD); s.rect(552,908,496,6,WDL); 
d=''
for x,y,w in ((590,930,44),(660,926,52),(880,928,50),(960,934,46),(560,960,58),(640,954,50),(930,958,56),(1010,964,58),(520,988,60),(620,984,64),(710,990,60),(800,986,66),(900,990,56),(990,988,64),(1066,990,44)): d+=rrd(x,y,w,13,6)
s.path(d,'#f3c68d')

# ------------------------------------------------------------------ poles and flags
PB,PT=870,212                   # a pole runs from the ground up to here
FW,FH=182,108
def wave(w,h,a,ph,n=18): 
    top=[(w*i/n, a*sin(ph+i/n*2.05*math.pi)*(i/n)**.7) for i in range(n+1)]
    return top,[(x,y+h) for x,y in reversed(top)]
def flagd(w=FW,h=FH,a=9,ph=0): t,b=wave(w,h,a,ph); return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in t+b)+'Z'
def flagshade(x,y,a,ph):
    with s.at(x+20,y+18): s.path(flagd(a=a,ph=ph),'#cf8354',opacity=.75)
def flag(x,y,a,ph):
    """x,y = top corner at the pole"""
    with s.at(x,y):
        d=flagd(a=a,ph=ph); s.path(d,BLUE); cp=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">')
        t,_=wave(FW,FH,a,ph); 
        s.path(f'M{f1(FW*.30)} -30C{f1(FW*.36)} {f1(FH*.3)} {f1(FW*.26)} {f1(FH*.7)} {f1(FW*.33)} {FH+30}H{f1(FW*.47)}C{f1(FW*.40)} {f1(FH*.7)} {f1(FW*.50)} {f1(FH*.3)} {f1(FW*.45)} -30Z',BLUEL,opacity=.5); s.path(f'M{f1(FW*.74)} -30C{f1(FW*.80)} {f1(FH*.3)} {f1(FW*.70)} {f1(FH*.7)} {f1(FW*.77)} {FH+30}H{FW+20}V-30Z',BLUED); s.rect(-2,-30,17,FH+60,GOLD); s.rect(10,-30,5,FH+60,'#dd9c1c')
        s.raw('</g>'); star5(FW*.56,FH*.53+a*sin(ph+.56*2.05*math.pi)*.7,34,GOLD,rot=-6)
def ghost(x,y):
    with s.at(x,y): d=flagd(a=5,ph=.3); s.path(d,'#ffffff',opacity=.42); s.path(d,stroke=BLUED,sw=6,dash='13 11',cap='butt')
def pole(x):
    s.rect(x+12,PT+14,16,PB-PT-14,'#cf8354',opacity=.5); s.rect(x-8,PT,16,PB-PT,'#ffffff')
    for k in range(10): y=PT+12+k*62; s.poly([(x-8,y+8),(x+8,y),(x+8,y+31),(x-8,y+39)],BLUED)
    s.rect(x+3,PT,5,PB-PT,NIGHT,opacity=.18); s.circle(x,PT-8,15,'#dd9c1c'); s.circle(x-2,PT-10,12,GOLD); s.circle(x-6,PT-14,3.6,'#fff6d0')
AX,BX=236,1356                  # the two poles
START=482; UPD,UPB=220,404      # top of the flags: at the start (both), dog now, bedroom now
FA,FB=(AX+8,UPD,12,2.6),(BX+8,UPB,6,.5)
for x,f in ((AX,FA),(BX,FB)): pole(x); flagshade(*f); ghost(x+8,START)
# how far each flag has moved
def rise(x,y0,y1):
    s.line(x,y0,x,y1+30,'#ffffff',22); s.poly([(x,y1-8),(x-32,y1+36),(x+32,y1+36)],'#ffffff',stroke='#ffffff',sw=8); s.line(x,y0,x,y1+30,BLUE,13); s.poly([(x,y1),(x-24,y1+33),(x+24,y1+33)],BLUE,stroke=BLUE,sw=4)
rise(AX-44,START+FH/2,UPD+FH/2); rise(BX-44,START+FH/2,UPB+FH/2)
flag(*FA); flag(*FB)

# ------------------------------------------------------------------ the two visitors
def ground_shadow(x,y,w): s.ellipse(x+10,y,w,15,'#1d7a5a',opacity=.75)
def shoe(x,y,d,col,rot=0,k=1.15):
    with s.at(x,y,k,rot): s.path(f'M{-20*d} 0a24 22 0 0 {1 if d>0 else 0} {48*d} 0Z',col); s.rect(-22 if d>0 else -30,-3,52,9,'#ffffff',r=4.5); s.rect(-22 if d>0 else -30,2,52,4,'#c9cdea',r=2)
VW,VH=280,300
def visitor(x,y,col,name,scene,rot=0,accent=GOLD):
    """picture frame; x,y = middle of its lower edge; scene draws inside 228 x 210 centred on 0,0 and may return something that sticks out"""
    with s.at(x,y,1,rot):
        d=rrd(-VW/2,-VH,VW,VH,26); s.raw('<g transform="translate(13 9)">'); s.path(d,darken(col,.48)); s.raw('</g>'); solid(d,col,-8,-8,.26)
        s.path(f'M{-VW/2+12} {-VH+96}V{-VH+34}a22 22 0 0 1 22 -22h70',stroke=lighten(col,.55),sw=8)
        pw,ph=228,206; py=-VH+26; s.rect(-pw/2-6,py-6,pw+12,ph+12,darken(col,.42),r=12); cp=s.clip(f'<rect x="{-pw/2}" y="{py}" width="{pw}" height="{ph}" rx="7"/>')
        s.raw(f'<g transform="translate(0 {py+ph/2})"><g clip-path="{s.clip(f"<rect x=\"{-pw/2}\" y=\"{-ph/2}\" width=\"{pw}\" height=\"{ph}\" rx=\"7\"/>")}">'); pop=scene(); s.raw('</g>')
        if pop: pop()
        s.raw('</g>')
        s.rect(-92+3,-55+4,184,46,darken(col,.5),r=10); s.rect(-92,-55,184,46,'#fff4d6',r=10); s.path('M-83 -45h16',stroke='#ffffff',sw=4)
        for sx in (-1,1): s.circle(sx*82,-32,4,darken(GOLD,.3))
        s.label(0,-32,name,size=37,color=INK,weight=800)

def dogscene():
    s.rect(-120,-110,240,220,'#6fd0f7'); s.circle(66,-66,60,'#a4e5ff'); s.path('M-120 30Q-50 -6 20 26T120 16V110H-120Z','#8fe07a'); s.path('M-120 62Q-30 30 40 60T120 50V110H-120Z','#5cc766')
    def pop():
        F,FD,FL,B,BD='#eda85c','#cf8238','#fff1d8','#9a5128','#743716'
        # ears fly up with laughter
        for sx in (-1,1):
            with s.at(0,0,1,0,sx<0):
                d='M40 -74C66 -112 112 -122 134 -98C150 -80 142 -54 122 -54C102 -54 88 -62 62 -38Z'; solid(d,B,-6,-7 if sx>0 else -7,.3); s.path('M66 -76C86 -98 108 -104 122 -92',stroke=lighten(B,.28),sw=6)
        cp=s.clip('<rect x="-114" y="-150" width="228" height="253"/>'); s.raw(f'<g clip-path="{cp}">')
        solid('M-78 112C-76 58 -48 30 0 30S76 58 78 112Z',F,-10,-4,.2); s.path('M-34 112C-36 78 -20 56 0 56S36 78 34 112Z',FL); s.raw('</g>')
        s.path('M-52 36Q0 66 52 36L56 56Q0 88 -56 56Z','#ff5a4d'); s.path('M10 60Q34 56 53 40L56 56Q34 70 12 74Z','#c93a40'); s.circle(0,72,13,'#dd9c1c'); s.circle(-1.5,70.5,10.5,GOLD)
        head='M-62 -46C-60 -86 -30 -98 0 -98S60 -86 62 -46C76 -22 64 22 32 36C14 43 -14 43 -32 36C-64 22 -76 -22 -62 -46Z'; solid(head,F,-9,-8,.2)
        s.path('M8 -98C34 -96 58 -84 62 -48C66 -30 56 -14 38 -12C16 -10 6 -34 8 -98Z',B)
        s.path('M-8 -97C-9 -64 -14 -46 -32 -28C-56 -8 -46 30 -24 36C-10 40 10 40 24 36C46 30 56 -8 32 -28C14 -46 9 -64 8 -98Z',FL)
        for sx in (-1,1): s.path(f'M{sx*48} -36Q{sx*33} -58 {sx*19} -38',stroke=NIGHT,sw=8); s.ellipse(sx*50,-8,11,7,'#ff9a8a')
        s.path('M-38 -66q8 -8 17 -5',stroke=FD,sw=6); s.path('M22 -72q10 -2 16 6',stroke=BD,sw=6)
        s.path('M-31 2Q0 13 31 2C32 34 18 58 0 58S-32 34 -31 2Z','#7d1f3f'); s.path('M-17 36Q0 22 17 36V62a17 17 0 0 1 -34 0Z','#ff7f9c'); s.path('M0 36V56',stroke='#df5b7e',sw=4); s.path('M-24 5Q0 12 24 5L22 13Q0 19 -22 13Z','#ffffff')
        s.path('M-17 -25H17C24 -25 21 -8 8 -2Q0 2 -8 -2C-21 -8 -24 -25 -17 -25Z',NIGHT); s.ellipse(-6,-19,6,3.4,'#8c84b8'); s.path('M0 0V8',stroke=NIGHT,sw=5)
        for sx in (-1,1):                                     # paws over the frame
            solid(rrd(sx*78-25,86,50,34,16),FL,-4,-6,.16); s.path(f'M{sx*78-8} 104v11M{sx*78+8} 104v11',stroke='#cfa67c',sw=4)
    return pop
def bedscene():
    s.rect(-120,-110,240,220,'#ffb3cf')
    for k in range(-4,5): s.rect(k*30-7,-110,14,164,'#ffa3c3')
    s.rect(-120,50,240,60,'#c9774a'); s.rect(-120,46,240,9,'#ffe3ee'); s.path('M-120 78H120',stroke='#ad5f37',sw=4)
    s.ellipse(8,92,104,13,'#2fc2a0'); s.ellipse(8,91,82,8,'#7fe6cd')
    # window, lamp, picture
    s.rect(8,-96,92,78,'#ffffff',r=6); s.rect(15,-89,78,64,'#2f55c4',r=3); s.circle(68,-64,15,'#fff1b8'); s.circle(75,-69,13,'#2f55c4')
    for x,y in ((28,-76),(38,-50),(84,-40),(50,-80)): s.circle(x,y,2.6,'#ffffff')
    s.rect(51,-89,5,64,'#ffffff'); s.rect(-1,-19,110,8,'#e9dcf6',r=3)
    for sx,x in ((1,2),(-1,106)): s.path(f'M{x} -100h{sx*24}Q{x+sx*24} -62 {x+sx*4} -44Q{x+sx*10} -34 {x+sx*12} -14H{x}Z','#7a4ff0' if sx>0 else '#5f38cc')
    s.rect(-4,-104,116,8,'#ffcf4a',r=4)
    s.path('M-98 -108V-86',stroke='#5b3a80',sw=5); s.path('M-116 -58C-114 -80 -106 -88 -98 -88S-82 -80 -80 -58Z',GOLD); s.path('M-96 -88C-90 -88 -82 -80 -80 -58H-92Z','#e8a52a'); s.ellipse(-98,-57,18,5,'#fff6cf')
    # bed
    s.raw('<g transform="translate(2 -8) scale(1.08)">')
    s.rect(-104,-26,20,112,'#8a4a2a',r=8); s.rect(-104,-26,13,112,'#b0673a',r=6); s.rect(88,20,18,66,'#7a3d20',r=7); s.rect(88,20,11,66,'#a55d33',r=5)
    s.rect(-88,58,180,18,'#8a4a2a'); s.rect(-86,30,178,32,'#fff7ea',r=8); s.rect(-86,48,178,14,'#dccfe9')
    s.path('M-84 30C-88 6 -76 0 -56 2S-24 2 -22 12S-24 34 -30 34H-80Z','#ffffff'); s.path('M-30 34C-24 28 -21 20 -22 12C-30 24 -52 28 -84 24L-82 34Z','#cfd6f5')
    s.path('M-20 32C-18 8 8 6 34 10S86 8 90 24V72Q80 80 68 73T44 74T20 73T-4 74T-20 70Z','#ff5a4d'); s.path('M66 9C80 10 88 14 90 24V72Q80 80 68 73Z','#cf3f45')
    d=''
    for x,y in ((-8,26),(28,26),(10,48),(46,48),(64,28)): d+=f'M{x} {y-9}L{x+9} {y}L{x} {y+9}L{x-9} {y}Z'
    s.path(d,'#ffd86b'); s.path('M-20 32C-18 14 0 8 20 9L18 22C4 20 -10 24 -12 36Z','#fff1e6')
    s.prop('teddy-bear',-8,-2,64)
    s.raw('</g>'); return None
def tail(x,y):
    s.path(f'M{x} {y}C{x-44} {y+6} {x-66} {y-30} {x-52} {y-70}',stroke='#a9652a',sw=30); s.path(f'M{x} {y-2}C{x-42} {y+3} {x-63} {y-31} {x-51} {y-69}',stroke='#eda85c',sw=24); s.path(f'M{x-56} {y-48}Q{x-56} {y-60} {x-51} {y-70}',stroke='#fff1d8',sw=24)
    for r_ in (36,52): s.path(f'M{f1(x-44+r_*cos(rad(178)))} {f1(y-62+r_*sin(rad(178)))}A{r_} {r_} 0 0 1 {f1(x-44+r_*cos(rad(256)))} {f1(y-62+r_*sin(rad(256)))}',stroke='#fff3df',sw=6)

FY=896                            # lower edge of both frames
# dog: one foot kicks, the near arm is up
ground_shadow(AX,950,128)
tail(112,800)
limb(f'M{AX-64} {FY-8}Q{AX-68} {FY+22} {AX-66} {FY+42}',TEAL,22); shoe(AX-66,946,-1,'#ff5a4d')
limb(f'M{AX+66} {FY-10}Q{AX+100} {FY+26} {AX+128} {FY+8}',TEAL,22); shoe(AX+134,912,1,'#ff5a4d',rot=-38)
limb(f'M{AX+132} 742C{AX+178} 744 {AX+190} 690 {AX+164} 646',TEAL,20); mitt(AX+162,640,20)
limb(f'M{AX-134} 736C{AX-186} 752 {AX-196} 816 {AX-150} 836',TEAL,20)
visitor(AX,FY,TEAL,'Familiar',dogscene,rot=-3)
mitt(AX-140,834,20)
# bedroom: stands still, in bunny slippers, with a night cap
ground_shadow(BX,950,128)
def bunny(x,y,d):
    with s.at(x,y,1,0,d<0):
        s.path('M-24 0C-28 -26 -4 -32 14 -28C36 -24 42 -8 36 0Z','#ffffff'); s.path('M14 -28C36 -24 42 -8 36 0H8C24 -6 24 -20 14 -28Z','#d5d9f3'); s.ellipse(8,-40,6,16,'#ffffff'); s.ellipse(8,-39,3,10,'#ff9cc0'); s.ellipse(22,-37,6,15,'#e9ebfb'); s.ellipse(22,-36,3,9,'#ff9cc0'); s.circle(20,-16,3.6,NIGHT); s.circle(36,-11,5,'#ff7fa8'); s.rect(-26,-3,64,7,'#b9bfe6',r=3)
limb(f'M{BX-62} {FY-8}V{FY+36}',VIO,22); limb(f'M{BX+62} {FY-8}V{FY+36}',VIO,22); bunny(BX-66,948,-1); bunny(BX+66,948,1)
limb(f'M{BX-132} 742C{BX-172} 744 {BX-184} 700 {BX-164} 660',VIO,20); mitt(BX-163,654,20)
limb(f'M{BX+136} 736C{BX+176} 756 {BX+180} 800 {BX+162} 828',VIO,20)
visitor(BX,FY,VIO,'Strange',bedscene)
with s.at(BX+184,846,1,-14):
    d='M-46 -30Q0 -22 46 -32Q38 0 48 32Q0 24 -48 34Q-38 0 -46 -30Z'; s.raw('<g transform="translate(5 7)">'); s.path(d,NIGHT,opacity=.25); s.raw('</g>'); solid(d,'#ffffff',-6,-6,dark='#cfd6f5'); s.path('M-24 -26Q-20 2 -26 30M2 -26Q6 2 0 29M28 -28Q22 2 28 30',stroke='#ff9cc0',sw=7)
mitt(BX+158,834,20)

# ------------------------------------------------------------------ Chip, the gatekeeper, with one feather for each
CX,CY,CS=800,722,256
PK,PKL,PKD='#ff5fa2','#ffa3cb','#d93a80'
def feather(p0,p1,p2,p3,w=36,cols=None):
    """p0 quill end .. p3 soft tip, a cubic curve; widest near the tip"""
    B=lambda t:tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c_+t**3*d for a,b,c_,d in zip(p0,p1,p2,p3))
    def N(t):
        a,b=[3*(1-t)**2*(b-a)+6*(1-t)*t*(c_-b)+3*t*t*(d-c_) for a,b,c_,d in zip(p0,p1,p2,p3)]; l=math.hypot(a,b); return -b/l,a/l
    T0=.27; W=lambda t: w*max(0,sin(math.pi*min(1,max(0,(t-T0)/(1.001-T0)))**1.22))**.56
    up=-1 if N(.5)[1]>0 else 1; hi,lo,ln,shaft=cols or (PK,PKD,PKL,'#fff3da')
    def side(g,cuts):
        pts=[B(T0)]; t=T0+.02
        while t<1.0001:
            p,n=B(t),N(t); q=W(t); pts.append((p[0]+n[0]*g*q,p[1]+n[1]*g*q))
            if any(abs(t-k)<.011 for k in cuts):              # a split between the barbs
                p2,n2=B(t-.085),N(t-.085); r=W(t-.085)*.34; pts.append((p2[0]+n2[0]*g*r,p2[1]+n2[1]*g*r)); p3_,n3=B(t+.008),N(t+.008); r=W(t+.008)*1.05; pts.append((p3_[0]+n3[0]*g*r,p3_[1]+n3[1]*g*r))
            t+=.02
        return pts+[B(1-.02*i) for i in range(41)]
    s.poly(side(-up,(.46,.68,.86)),lo,stroke=lo,sw=3); s.poly(side(up,(.38,.60,.80)),hi,stroke=hi,sw=3)
    d1=d2=''
    for k in range(9):
        t=.33+k*.066; p,n=B(t),N(t); q=B(min(1,t+.08)); r=W(t+.05)*.74
        d1+=f'M{f1(p[0])} {f1(p[1])}L{f1(q[0]+n[0]*up*r)} {f1(q[1]+n[1]*up*r)}'; d2+=f'M{f1(p[0])} {f1(p[1])}L{f1(q[0]-n[0]*up*r)} {f1(q[1]-n[1]*up*r)}'
    s.path(d1,stroke=ln,sw=w*.12); s.path(d2,stroke=hi,sw=w*.12)
    for k in range(5):                                       # white down at the bottom of the vane
        t=.19+k*.026; p,n=B(t),N(t)
        for g in (-1,1): q=B(t+.07); s.path(f'M{f1(p[0])} {f1(p[1])}Q{f1(p[0]+n[0]*g*w*.3)} {f1(p[1]+n[1]*g*w*.3)} {f1(q[0]+n[0]*g*w*.46)} {f1(q[1]+n[1]*g*w*.46)}',stroke='#ffffff' if g==up else '#ffd9ea',sw=w*.15)
    s.path('M'+'L'.join(f'{f1(B(.05*i)[0])} {f1(B(.05*i)[1])}' for i in range(20)),stroke=shaft,sw=w*.2)
HL,HR=(592,716),(1008,716)
s.ellipse(CX+8,CY+.825*CS+1,128,17,'#d9a46c')
YEL='#ffcf4a'
s.arm(CX-.46*CS,CY+.1*CS,CX-.72*CS,CY+.36*CS,*HL,CS,color=YEL); s.arm(CX+.46*CS,CY+.1*CS,CX+.72*CS,CY+.36*CS,*HR,CS,color=YEL)
s.chip(CX,CY,CS,pose='stand',mood='joy',color=YEL,shoes='#ff5a4d',shadow=False,arms=False,look=(-6,-4))
for f_ in (lambda x:x,lambda x:1600-x):                   # exactly the same feather, held the same way, on both sides
    feather((f_(640),738),(f_(566),700),(f_(462),628),(f_(348),708),38)
for h in (HL,HR): s.glove(*h,CS)
# helmet with a plume of the same feathers
k=CS/200
with s.at(CX,CY,k):
    s.path('M4 -170C-18 -214 34 -238 70 -222C100 -208 112 -178 100 -150C92 -168 78 -176 62 -174C74 -160 74 -146 64 -134C54 -156 30 -164 4 -160Z',PK); s.path('M70 -222C100 -208 112 -178 100 -150C92 -168 78 -176 62 -174C74 -160 74 -146 64 -134C58 -148 46 -156 32 -160C60 -172 82 -190 70 -222Z',PKD); s.path('M14 -178C16 -200 38 -212 60 -208',stroke=PKL,sw=6)
    H1,H2,H3='#c3d3f5','#8ba2d8','#eef4ff'
    s.path('M-78 -92C-80 -150 -46 -176 0 -176S80 -150 78 -92Z',H1); s.path('M18 -174C56 -168 80 -144 78 -92H42C50 -124 42 -156 18 -174Z',H2); s.path('M-58 -112C-56 -136 -42 -152 -24 -158',stroke=H3,sw=9); s.path('M-7 -176h14v86h-14Z','#ffcf4a'); s.path('M2 -176h5v86h-5Z','#dd9c1c')
    s.path('M-112 -84Q0 -116 112 -84Q116 -74 104 -72Q0 -100 -104 -72Q-116 -74 -112 -84Z',H3); s.path('M42 -97.6Q80 -95 112 -84Q116 -74 104 -72Q70 -83 34 -88.5Z',H2)
    s.path('M-79 -104Q0 -132 79 -104',stroke='#5f76b5',sw=5)

# the same few wiggles on both sides
for f_ in (lambda x:x,lambda x:1600-x):
    s.path(f'M{f_(512)} 628Q{f_(470)} 602 {f_(424)} 610M{f_(494)} 604Q{f_(464)} 587 {f_(434)} 591',stroke='#ffffff',sw=7)
s.tag(545,800,'tiny nudge',fill='#ffffff',size=36,color=INK); s.tag(1055,800,'tiny nudge',fill='#ffffff',size=36,color=INK)
for x,y,z in ((446,190,17),(204,238,12),(462,262,10)): star4(x,y,z)

# ------------------------------------------------------------------ along the front: a mouse who copies Chip, and the pot of paint for the red line
def tuft(x,y,k=1,col=G2): s.path(f'M{f1(x-13*k)} {f1(y)}Q{f1(x-12*k)} {f1(y-14*k)} {f1(x-17*k)} {f1(y-22*k)}Q{f1(x-6*k)} {f1(y-14*k)} {f1(x-4*k)} {f1(y-3*k)}Q{f1(x-2*k)} {f1(y-22*k)} {f1(x+2*k)} {f1(y-31*k)}Q{f1(x+5*k)} {f1(y-16*k)} {f1(x+5*k)} {f1(y-3*k)}Q{f1(x+9*k)} {f1(y-14*k)} {f1(x+18*k)} {f1(y-19*k)}Q{f1(x+12*k)} {f1(y-9*k)} {f1(x+13*k)} {f1(y)}Z',col)
def daisy(x,y,r,q='#ffffff',m=GOLD,n=8,stem=True):
    if q==GOLD: m='#f0702c'
    if stem: s.path(f'M{x} {y}Q{x+3} {y+r} {x-2} {y+r*2.6}',stroke=G3,sw=max(4,r*.26))
    for dx,dy,cc in ((2,4,darken(q,.28)),(0,0,q)):
        for a in range(n): b=2*math.pi*a/n+.2; s.raw(f'<ellipse cx="{f1(x+dx+r*.66*cos(b))}" cy="{f1(y+dy+r*.66*sin(b))}" rx="{f1(r*.42)}" ry="{f1(r*.27)}" fill="{cc}" transform="rotate({f1(math.degrees(b))} {f1(x+dx+r*.66*cos(b))} {f1(y+dy+r*.66*sin(b))})"/>')
    s.circle(x+1,y+2,r*.36,darken(m,.25)); s.circle(x,y,r*.32,m)
for x,y,k in ((60,978,1.2),(210,988,1),(330,980,1.1),(432,934,.9),(452,992,1.1),(1180,940,.9),(1236,990,1.2),(1330,984,1),(1470,990,1.1),(1548,950,1)): tuft(x,y,k)
for x,y,r,q in ((28,956,26,'#ffffff'),(88,984,18,'#ff8abb'),(268,982,16,GOLD),(392,966,20,'#ffffff'),(1196,972,18,'#ff8abb'),(1286,984,16,'#ffffff'),(1410,982,17,GOLD),(1528,982,18,'#ffffff'),(1576,952,25,'#ff8abb')): daisy(x,y,r,q)
s.ellipse(572,985,92,9,'#d9a46c'); s.prop('snail',510,957,66,flip=True); s.prop('mouse',620,953,78)
feather((598,966),(584,948),(568,926),(538,936),9); s.circle(592,960,5.5,'#ffc9d6')
def pot(x,y):
    s.ellipse(x+10,y,52,9,'#1d7a5a' if x>1104 else '#d9a46c'); s.path(f'M{x-34} {y-56}C{x-40} {y-96} {x+40} {y-96} {x+34} {y-56}',stroke='#7f93c9',sw=5)
    solid(f'M{x-36} {y-56}H{x+36}L{x+30} {y}H{x-30}Z','#dfe6fb',-9,0,dark='#9fb0dc'); s.ellipse(x,y-56,36,10,'#aebbe3'); s.ellipse(x,y-55,30,7.5,RED); s.path(f'M{x-32} {y-54}v18a6 6 0 0 0 12 0v-6a5 5 0 0 1 10 0v22a6 6 0 0 0 12 0v-28Z',RED)
    s.line(x+52,y-96,x+10,y-54,'#8a4a2a',11); s.line(x+50,y-97,x+11,y-58,'#c97f3f',6); s.line(x+22,y-67,x+12,y-57,'#c3cdea',13)
pot(1098,982)

s.save('/home/user/sky-book/art/illinois-srikant-1.svg')
