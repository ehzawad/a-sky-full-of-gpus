import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# The space hospital. A doctor writes the log, Chip reads the plain handwriting and steers the pink arm that puts a lamp on capsules that may come back.
# Eleven capsules leave, five carry a lamp, and exactly one of those five returns: about one lamp in five is right.
s=Scene('nyu-oermann-2','violet-gold',title='A space hospital that forecasts who will come back',
 desc='A hospital built like a space station floats in violet space. In its glass dome a doctor in a space suit writes a long log by hand while Chip reads it and steers a robot arm that puts a lamp on a capsule. Eleven small capsules, each with one patient, have left for a golden planet called home. Five carry a lamp, and one of those five loops back to the station.')
c=s.c; INK=c.ink; R=random.Random(5); cos,sin,rad=math.cos,math.sin,math.radians
GOLD,TEAL,PINK='#ffb000','#2ad4c0','#ff5f8f'

def soft(col,o0,mid=.55):
    """radial glow that fades out"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o0*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def clipped(shape): s.raw(f'<g clip-path="{s.clip(shape if shape[0]=="<" else f"<path d=\'{shape}\'/>")}">')
def inside(shape,*draw):
    """draw paths (d, colour, opacity) clipped to a shape, so that shading never leaves it"""
    clipped(shape)
    for d,q,o in draw: s.path(d,q,opacity=o)
    s.raw('</g>')
def rim(shape,*strokes):
    """light along an edge: thick strokes (d, colour, width) that are cut off at the outline"""
    clipped(shape)
    for d,q,w in strokes: s.path(d,stroke=q,sw=w)
    s.raw('</g>')
def smooth(P,close=False):
    """a smooth curve through points"""
    n=len(P); g=lambda i: P[i%n] if close else P[max(0,min(n-1,i))]; d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if close else n-1):
        a,b,e,h=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(e[0]-a[0])/6)} {f1(b[1]+(e[1]-a[1])/6)} {f1(e[0]-(h[0]-b[0])/6)} {f1(e[1]-(h[1]-b[1])/6)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if close else '')
def along(P,n=80):
    """points spaced evenly on that curve"""
    L=[]; m=len(P); g=lambda i: P[max(0,min(m-1,i))]
    for i in range(m-1):
        a,b,e,h=g(i-1),g(i),g(i+1),g(i+2); p,q=(b[0]+(e[0]-a[0])/6,b[1]+(e[1]-a[1])/6),(e[0]-(h[0]-b[0])/6,e[1]-(h[1]-b[1])/6)
        for k in range(24): t=k/24; w=1-t; L.append(tuple(w**3*b[j]+3*w*w*t*p[j]+3*w*t*t*q[j]+t**3*e[j] for j in (0,1)))
    L.append(P[-1]); D=[0]
    for a,b in zip(L,L[1:]): D.append(D[-1]+math.dist(a,b))
    out=[]; i=0
    for k in range(n+1):
        z=D[-1]*k/n
        while i<len(D)-2 and D[i+1]<z: i+=1
        t=(z-D[i])/((D[i+1]-D[i]) or 1); out.append((L[i][0]+(L[i+1][0]-L[i][0])*t,L[i][1]+(L[i+1][1]-L[i][1])*t))
    return out,D[-1]
def star4(x,y,z,col,op=None):
    e=z*.28; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)

# ================================================================== deep space, violet above and gold below
s.rect(-2,-2,1604,1004,s.grad('#1b0a47','#38137a','#6426b0','#9a3fc4','#c85ac0'))
i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="#ffd35c" stop-opacity="1"/><stop offset=".38" stop-color="#ff9a4a" stop-opacity=".95"/><stop offset=".66" stop-color="#ee4f96" stop-opacity=".55"/><stop offset="1" stop-color="#a02fc0" stop-opacity="0"/></radialGradient>'); s.ellipse(1346,836,720,640,f'url(#{i})')
s.ellipse(250,200,520,420,soft('#6a3fe0',.55))
s.path(smooth([(820,-60),(940,40),(1130,20),(1290,90),(1480,50),(1660,130),(1660,-60)],True),'#4b1f9c',opacity=.6)
# three flight paths, from the launch pad to the three houses, and the one way back
PATHS=[[(985,625),(1080,512),(1178,398),(1214,444),(1206,500)],[(985,612),(1062,420),(1160,262),(1290,210),(1370,316),(1345,452)],[(985,600),(1052,380),(1120,220),(1234,98),(1338,62),(1438,64),(1530,122),(1566,220),(1540,322),(1508,505)]]
BACK=[(980,618),(1048,528),(1080,404),(1066,286),(1000,206),(890,190),(816,232),(796,244)]
busy=[q for P in PATHS+[BACK] for q in along(P,60)[0]]; n=0
while n<175:
    x,y=R.uniform(0,1600),R.uniform(0,1)**1.35*820
    if x>770 and any(math.dist((x,y),q)<30 for q in busy): continue
    n+=1; s.circle(x,y,R.uniform(1.3,3.2),R.choice(['#ffffff','#ffe9b8','#d9c8ff']),opacity=f1(R.uniform(.5,1)))
for P in PATHS: s.path(smooth(P),stroke='#ffe3a0',sw=7.5,dash='0.1 17',opacity=.85)
for x,y,z,q in ((62,70,16,'#ffe08a'),(196,46,9,'#ffffff'),(38,250,10,'#ffffff'),(1586,38,11,'#ffffff'),(1126,150,9,'#ffe08a'),(985,950,11,'#fff0c8'),(1040,800,9,'#ffffff'),(1020,24,8,'#ffe08a')): star4(x,y,z,q)

def puffs(P,col,lt,y1=1010):
    """a bank of nebula cloud: overlapping circles with a lit upper left edge"""
    s.raw(f'<g fill="{lt}">'+''.join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x,y,r in P)+'</g>'); s.raw(f'<g fill="{col}">'+''.join(f'<circle cx="{f1(x+r*.05)}" cy="{f1(y+r*.09)}" r="{f1(r*.98)}"/>' for x,y,r in P)+'</g>'); s.rect(min(x-r*.6 for x,y,r in P),max(P,key=lambda q:-q[1])[1]+90,max(x+r*.6 for x,y,r in P)-min(x-r*.6 for x,y,r in P),y1,col)
puffs([(-10,850,90),(120,800,110),(270,850,95),(420,810,120),(590,840,105),(730,800,96),(860,850,100),(1000,820,84),(1120,860,90)],'#c355bd','#e58bd0')
puffs([(30,960,100),(180,930,90),(320,970,100),(480,935,95),(640,965,105),(800,925,100),(950,960,96),(1080,930,80),(1200,980,90)],'#ea7fae','#ffb9cf')
# ================================================================== the golden planet called home
PX,PY,PR=1346,836,268
for k,o in ((1.34,.16),(1.17,.24)): s.circle(PX,PY,PR*k,'#ffe08a',opacity=o)
on=lambda a,h=0:(PX+(PR+h)*cos(rad(a)),PY+(PR+h)*sin(rad(a)))
def tree(a,h,q,kind='round'):
    x,y=on(a,-6)
    with s.at(x,y,h/100,a+90):
        s.rect(-5,-34,10,36,'#8a4a14')
        if kind=='round': s.circle(0,-62,33,q); inside('<circle cx="0" cy="-62" r="33"/>',('M10 -100C30 -70 20 -40 -10 -28H60V-100Z',darken(q,.24),None)); s.circle(-12,-74,7,lighten(q,.4))
        else:
            for y0,w in ((-26,34),(-50,28),(-72,21)): s.poly([(-w,y0),(0,y0-36),(w,y0)],q); s.poly([(0,y0-36),(w,y0),(w*.1,y0)],darken(q,.24))
def house(a,k,wall,roof):
    x,y=on(a,-5)
    with s.at(x,y,k,a+90):
        dk=darken(wall,.2); s.rect(-44,-58,88,62,wall); s.rect(20,-58,24,62,dk); s.rect(18,-104,14,30,darken(roof,.2)); s.poly([(-56,-54),(0,-106),(56,-54)],roof); s.poly([(0,-106),(56,-54),(14,-54)],darken(roof,.24))
        s.rect(-39,-46,32,28,roof,r=4); s.rect(-35,-42,24,20,'#ffd23f',r=2); s.path('M-35 -42h24v3L-28 -22h-7Z','#fff3b8'); s.path('M2 4V-26a12 12 0 0 1 24 0V4Z',darken(roof,.35)); s.circle(20,-12,2.6,'#ffe08a')
tree(-139,84,'#1fae98'); tree(-129,66,'#17907f','pine'); house(-117,1.0,'#fff1cf','#e8447a'); tree(-105,78,'#17907f','pine'); house(-92.5,1.14,'#ffd9e6','#7a3fd0');  house(-61,1.0,'#fff1cf','#12a594'); tree(-47.5,72,'#17907f','pine'); tree(-40,80,'#1fae98'); tree(-28,60,'#17907f','pine')
def waver(a,k,skin,hair,top,legs,long=False,up=(1,1)):
    """someone who waits at home, waving"""
    x,y=on(a,-3)
    with s.at(x,y,k,a+90):
        sd=darken(skin,.2)
        for m in (-1,1): s.line(m*7,-26,m*8,-2,legs,9)
        for m,u in zip((-1,1),up): s.path(f'M{m*10} -56Q{m*24} -58 {m*(25 if u else 20)} {-84 if u else -32}',stroke=skin,sw=7.5)
        s.path('M-15 -20C-17 -44 -16 -62 0 -62S17 -44 15 -20Z',top); s.path('M4 -62C16 -60 17 -44 15 -20H5C9 -36 9 -50 4 -62Z',darken(top,.24))
        if long: s.path('M-15 -76C-18 -100 18 -100 15 -76C15 -66 18 -58 16 -52H-16C-18 -58 -15 -66 -15 -76Z',hair)
        s.circle(0,-76,13.5,skin); s.path('M-14.5 -76C-16 -96 16 -96 14.5 -76C10 -84 -4 -88 -14.5 -76Z',hair); s.circle(-4.5,-75,1.9,NIGHT); s.circle(4.5,-75,1.9,NIGHT); s.path('M-5 -69q5 5 10 0',stroke='#6a1a30',sw=2.4)
waver(-78.5,.86,'#8d5a3b','#2a1230','#ff5f8f','#4a1c96',True,(1,0)); waver(-73.2,.60,'#8d5a3b','#2a1230','#2ad4c0','#4a1c96',False,(1,1))
s.circle(PX,PY,PR,s.rgrad('#ffe68a','#ffc43a','#f79a1c',cx=.36,cy=.3,r=.85)); PB=f'<circle cx="{PX}" cy="{PY}" r="{PR}"/>'
clipped(PB)
for P,q,o in (([(1040,770),(1140,700),(1260,722),(1300,650),(1420,640),(1440,560),(1300,540),(1050,560)],'#ffd866',.9),([(1360,1010),(1430,930),(1540,930),(1660,860),(1660,1110),(1340,1110)],'#f2871c',.55),([(1080,930),(1180,905),(1230,960),(1190,1030),(1080,1040)],'#f7a62a',.7)): s.path(smooth(P,True),q,opacity=o)
for x,y,r in ((1170,662,15),(1480,692,24),(1540,770,12),(1130,850,11)): s.ellipse(x,y,r*1.25,r,'#e88f1c'); s.ellipse(x+2,y+3,r*.95,r*.7,'#d67a12')
s.path(f'M{PX+90} {PY-PR-6}A{PR+6} {PR+6} 0 0 1 {PX-70} {PY+PR+6}A{PR*1.28} {PR*1.28} 0 0 0 {PX+90} {PY-PR-6}Z','#c9591c',opacity=.45)
s.raw('</g>'); s.path(f'M{f1(on(-168)[0]+9)} {f1(on(-168)[1])}A{PR-9} {PR-9} 0 0 1 {f1(on(-128)[0]+6)} {f1(on(-128)[1]+8)}',stroke='#fff6c4',sw=9)


# ================================================================== the station: four round wards, a bowl of lit windows, a glass dome
DX,DY,DR=420,420,330                       # dome
HULL,HL,HM,HD='#f4eeff','#ffffff','#cdbcf5','#9a80dc'
def ward(x,y,r,scene,rimc):
    """a round module with a big porthole"""
    s.circle(x,y,r,HULL); inside(f'<circle cx="{x}" cy="{y}" r="{r}"/>',(f'M{x+r*.2} {y-r}A{r*1.25} {r*1.25} 0 0 1 {x-r*.5} {y+r}H{x+r}V{y-r}Z',HM,None),(f'M{x+r*.75} {y-r*.7}A{r*1.3} {r*1.3} 0 0 1 {x+r*.0} {y+r}H{x+r}V{y-r}Z',HD,.75))
    s.path(f'M{f1(x-r*.82)} {f1(y-r*.28)}A{f1(r*.87)} {f1(r*.87)} 0 0 1 {f1(x-r*.3)} {f1(y-r*.81)}',stroke='#ffffff',sw=9)
    q=r*.64; s.circle(x,y,q+13,darken(rimc,.25)); s.circle(x-1,y-2,q+10,rimc); s.circle(x,y,q,'#ffd874'); clipped(f'<circle cx="{x}" cy="{y}" r="{q}"/>'); scene(x,y,q/70); s.raw('</g>')
    s.path(f'M{f1(x-q*.76)} {f1(y-q*.1)}A{f1(q*.78)} {f1(q*.78)} 0 0 1 {f1(x-q*.14)} {f1(y-q*.76)}',stroke='#ffffff',sw=7,opacity=.75)
    for a in range(0,360,45): s.circle(x+(q+5)*cos(rad(a+22)),y+(q+5)*sin(rad(a+22)),2.6,'#ffffff',opacity=.8)
def bed(x,y,k,skin='#c68642',hair='#2a1230',cover='#2ad4c0'):
    with s.at(x,y,k):
        s.rect(-80,-80,160,160,'#ffd874'); s.rect(-80,34,160,60,'#d98a3a'); s.rect(-60,-14,12,60,'#7a3fd0',r=4); s.rect(-60,16,112,22,'#7a3fd0',r=6); s.rect(-48,-6,40,24,'#ffffff',r=9); s.circle(-24,-4,17,hair); s.ellipse(-20,-1,14,15,skin); s.path('M-23 -1q4 4 8 0M-10 -2q3 3 5 0M-20 7q5 4 9 0',stroke='#3a1430',sw=2.6)
        s.path('M-10 18C-6 2 24 0 52 6V20H-10Z',cover); s.path('M20 3C32 2 42 4 52 6V20H26Z',darken(cover,.2)); s.line(36,-62,36,30,'#8f77c9',4); s.path('M28 -62h16v18q-8 10 -16 0Z','#ff9cc0')
def nurse(x,y,k,skin='#8d5a3b'):
    with s.at(x,y,k):
        s.rect(-80,-80,160,160,'#ffd874'); s.rect(16,-54,50,40,'#ffffff',r=5); s.path('M22 -34h10l5 -10l7 20l6 -10h10',stroke='#ff4f7d',sw=4); s.path('M-52 80C-52 34 -40 22 -14 22S24 34 24 80Z','#ff5f8f'); s.path('M4 24C18 28 24 40 24 80H6Z','#d43c76'); s.rect(-22,8,16,20,darken(skin,.25)); s.circle(-14,-8,25,'#2a1230'); s.ellipse(-13,-4,19,21,skin); s.path('M-33 -8C-30 -26 -2 -32 6 -8C-6 -10 -18 -14 -33 -8Z','#2a1230'); s.circle(-19,-3,2.8,NIGHT); s.circle(-5,-3,2.8,NIGHT); s.path('M-19 6q7 7 14 0',stroke='#5a1a2e',sw=3)
def plant(x,y,k):
    with s.at(x,y,k):
        s.rect(-80,-80,160,160,'#ffd874'); s.rect(-80,40,160,60,'#d98a3a')
        for a,l in ((-50,50),(-24,64),(4,70),(30,60),(54,46)): s.path(f'M0 26Q{f1(sin(rad(a))*l*.9-8)} {f1(-cos(rad(a))*l*.6)} {f1(sin(rad(a))*l)} {f1(26-cos(rad(a))*l)}Q{f1(sin(rad(a))*l*.9+14)} {f1(-cos(rad(a))*l*.3)} 0 26Z','#12a594' if int(a)%4 else '#1fc4a8')
        s.poly([(-24,20),(24,20),(17,56),(-17,56)],'#ff5f8f'); s.poly([(8,20),(24,20),(17,56),(4,56)],'#d43c76')
# corridors
for x0,y0,x1,y1 in ((120,770,95,880),(330,780,312,930),(520,780,540,930),(700,765,752,890)):
    s.line(x0,y0,x1,y1,HD,64); s.line(x0-6,y0,x1-6,y1,HM,46); s.line(x0-14,y0,x1-14,y1,HULL,18)
ward(92,880,104,lambda x,y,k: plant(x,y,k),TEAL); ward(312,924,112,lambda x,y,k: bed(x,y,k),PINK); ward(544,924,112,lambda x,y,k: nurse(x,y,k),GOLD); ward(762,872,102,lambda x,y,k: bed(x,y,k,'#f1c19b','#e39a2c','#8f5bea'),TEAL)

# the bowl: rim, lit windows, heart sign
RY,RX,RB=640,402,38
bowl=f'M{DX-RX} {RY}A{RX} {RB} 0 0 0 {DX+RX} {RY}C{DX+RX-8} 726 744 792 610 808H230C96 792 {DX-RX+8} 726 {DX-RX} {RY}Z'
s.ellipse(DX,RY,RX,RB,HM); s.ellipse(DX-6,RY-3,RX-14,RB-6,HULL)
def bowl_front():
    s.path(bowl,HULL); inside(bowl,('M520 600C560 700 520 780 440 820H900V600Z',HM,None),('M700 600C716 690 670 770 600 820H900V600Z',HD,.8),('M0 770C200 812 640 812 860 770V840H0Z',HD,.55))
    rimf=f'M{DX-RX} {RY}A{RX} {RB} 0 0 0 {DX+RX} {RY}'; s.path(rimf,stroke='#b8690f',sw=20); s.path(rimf,stroke='#ffc23e',sw=13); s.path(f'M{DX-RX+6} {RY-2}A{RX} {RB} 0 0 0 {DX-40} {RY+RB-4}',stroke='#fff0b8',sw=4)
    for q in (-.86,-.63,-.4,.4,.63,.86):
        x,y=DX+q*352,752-q*q*46
        with s.at(x,y,1,-q*13):
            s.rect(-28,-32,56,62,HD,r=16); s.rect(-24,-28,48,54,'#ffd874',r=13); s.path('M-24 -15a13 13 0 0 1 13 -13H14L-24 14Z','#fff0b0')
            clipped('<rect x="-24" y="-28" width="48" height="54" rx="13"/>')
            if q in (-.63,.86): s.circle(2,2,9,'#5a2a86'); s.path('M-14 30C-14 14 18 14 18 30Z','#5a2a86')
            if q==.4: s.circle(-7,4,8,'#5a2a86'); s.path('M-20 30C-20 16 6 16 6 30Z','#5a2a86'); s.line(14,-20,14,30,'#5a2a86',3.5); s.rect(9,-22,10,13,'#5a2a86',r=3)
            s.raw('</g>')
    hx,hy=DX,748
    s.circle(hx,hy,132,soft('#ff5f8f',.6)); s.circle(hx+4,hy+7,78,NIGHT,opacity=.25); s.circle(hx,hy,78,'#b8690f'); s.circle(hx,hy-2,74,'#ffc23e'); s.circle(hx,hy,62,'#4a1c96')
    H=f'M{hx} {hy+45}C{hx-62} {hy+6} {hx-56} {hy-40} {hx-26} {hy-40}C{hx-10} {hy-40} {hx} {hy-28} {hx} {hy-20}C{hx} {hy-28} {hx+10} {hy-40} {hx+26} {hy-40}C{hx+56} {hy-40} {hx+62} {hy+6} {hx} {hy+45}Z'
    s.path(H,'#ff4f86'); inside(H,(f'M{hx+22} {hy-44}C{hx+34} {hy-6} {hx+10} {hy+24} {hx-14} {hy+36}V{hy+60}H{hx+80}V{hy-44}Z','#d42f6c',None)); s.path(f'M{hx-40} {hy-14}a18 18 0 0 1 14 -14',stroke='#ffc0d4',sw=6); s.path(f'M{hx-52} {hy+4}H{hx-20}L{hx-9} {hy-17}L{hx+7} {hy+21}L{hx+17} {hy+4}H{hx+52}',stroke='#ffffff',sw=7)

# ------------------------------------------------------------------ inside the dome
DOME=f'<circle cx="{DX}" cy="{DY}" r="{DR}"/>'
s.circle(DX,DY,DR+64,soft('#6ff0ff',.6))
s.ellipse(DX,RY,266,26,'#b8690f')
clipped(f'M0 0H840V{RY}H{DX+258}A258 23 0 0 1 {DX-258} {RY}H0Z')
s.circle(DX,DY,DR,s.rgrad('#3fd0d6','#17909f','#0c4d7c',cx=.5,cy=.62,r=.75))
clipped(DOME)
for k in (-.62,-.24,.24,.62): s.path(f'M{f1(DX+k*DR*.2)} {DY-DR}C{f1(DX+k*DR*1.7)} {f1(DY-DR*.5)} {f1(DX+k*DR*1.7)} {f1(DY+DR*.4)} {f1(DX+k*DR*1.2)} {DY+DR}',stroke='#5fe0e0',sw=5,opacity=.35)
for y,b in ((250,34),(400,24)): s.path(f'M{DX-DR} {y+b}Q{DX} {y-b} {DX+DR} {y+b}',stroke='#5fe0e0',sw=5,opacity=.35)

# the long log: a paper ribbon full of handwriting. It lies on the desk, then floats up and round behind the crew
PAPER,PSH,BLUE='#fff6dc','#e9cf96','#2b2a86'
def ribbon(C,w,face,back=False,seed=1,ink=BLUE,n=90,gap0=0,lines=4,taper=None):
    """a band of paper whose height stays vertical, so it reads as a ribbon turning in the air. C = upper edge."""
    P,L=along(C,n); wd=(lambda t: w*(taper(t) if taper else 1)); top=P; bot=[(x,y+wd(i/n)) for i,(x,y) in enumerate(P)]
    d='M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in top+bot[::-1])+'Z'; s.path(d,face)
    s.path('M'+'L'.join(f'{f1(x)} {f1(y-2)}' for x,y in bot),stroke=darken(face,.22),sw=4)
    r=random.Random(seed)
    def at(u,v):
        k=max(0,min(n-1,int(u/L*n))); q=u/L*n-k; x,y=P[k][0]+(P[k+1][0]-P[k][0])*q,P[k][1]+(P[k+1][1]-P[k][1])*q; return x,y+v*wd(u/L)
    for j in range(lines):
        v=(j+.8)/(lines+.55); u=10+r.uniform(0,20)+gap0
        while u<L-26:
            W=r.uniform(26,74); e=min(L-12,u+W); pts=[]; ph=r.uniform(0,3); a=4*w/80
            while u<e:
                ph+=1.02
                if ph>6.283: ph-=6.283; a=r.choice([3.4,3.8,4.2,4.2,8.6,-7])*w/80
                x,y=at(u,v); pts.append((x+1.8*cos(ph),y-(a*sin(ph) if a>0 else 7*w/80*min(.5,sin(ph))))); u+=1.55
            s.path('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts),stroke=ink,sw=f1(2.7*w/80)); u+=r.uniform(9,15)
# part that floats behind the crew
ribbon([(716,470),(700,330),(610,205),(470,140),(330,150),(212,220),(150,330)],62,'#d8dfe6',seed=4,ink='#5a6bb0',lines=3)


# ---------- the doctor, in a space suit, adds a line to the log
def doctor(x,y,k):
    SK,SD='#c68642','#9c6230'; HR,HH='#2a1230','#5f3f86'
    with s.at(x,y,k):
        T='M-32 -6C-64 4 -92 14 -102 48C-112 92 -108 160 -110 210H104C104 160 108 92 98 48C88 14 60 4 32 -6Z'
        s.path('M-90 58C-120 96 -130 134 -116 158C-104 176 -84 178 -60 178',stroke=HD,sw=52); s.path('M-92 58C-120 96 -128 132 -114 154C-104 170 -84 173 -62 173',stroke=HULL,sw=42)
        s.path(T,HULL); inside(T,('M38 -20C70 50 66 140 54 220H130V-20Z',HM,None),('M84 30C98 90 96 160 92 220H130V20Z',HD,.8)); rim(T,('M-32 -6C-64 4 -92 14 -102 48C-112 92 -108 160 -110 210','#ffffff',9))
        s.path('M-76 24L-92 78',stroke=PINK,sw=9); s.path('M72 22L88 76',stroke='#d43c76',sw=9)
        s.rect(-40,66,80,62,'#8f77c9',r=12); s.rect(-37,64,74,58,'#4a1c96',r=11); s.path('M-14 104C-34 90 -30 74 -20 74Q-14 74 -14 80Q-14 74 -8 74C2 74 6 90 -14 104Z',PINK); s.rect(6,76,22,8,TEAL,r=4); s.rect(6,90,22,8,GOLD,r=4); s.rect(6,104,14,7,'#ffffff',r=3)
        s.ellipse(0,0,47,17,'#b8690f'); s.ellipse(0,-3,46,15,'#ffc23e'); s.ellipse(0,-5,36,10,'#7a3a10')
        s.path('M-40 4C-46 34 -44 48 -36 58M40 4C46 34 46 44 50 54',stroke='#3a1a80',sw=7); s.circle(51,60,10,'#dfe9ff'); s.circle(51,60,5,'#7a92cc')
        s.path('M-19 -34H19V-6Q0 8 -19 -6Z',SD)
        with s.at(2,-62,1,4):
            s.circle(-42,6,11,SK); s.circle(43,6,10,SD)
            F='M-40 -20C-34 -46 34 -46 41 -20C44 0 42 20 32 34C20 50 -16 50 -30 34C-42 20 -44 0 -40 -20Z'; s.path(F,SK); inside(F,('M44 -40C46 16 22 38 -22 38L-10 70H70V-40Z',SD,.5))
            s.path('M-45 -6C-52 -36 -40 -56 -22 -56C-12 -70 14 -70 22 -58C42 -58 54 -34 45 -6C40 -14 40 -22 36 -28C22 -22 2 -32 -8 -34C-18 -26 -34 -24 -40 -6Z',HR)
            for a,b,q in ((-32,-46,13),(-12,-56,15),(10,-58,15),(30,-48,13),(42,-30,9),(-43,-30,9)): s.circle(a,b,q,HR)
            s.path('M-34 -48a16 16 0 0 1 14 -10M0 -62a16 16 0 0 1 16 -4',stroke=HH,sw=6)
            for ex in (-10,20): s.ellipse(ex,1,5.6,8,NIGHT); s.circle(ex-1.6,-2,2.2,'#ffffff')
            s.path('M-22 -14q9 -8 20 -2M12 -17q10 -5 20 3',stroke=HR,sw=5.5); s.path('M7 4q8 8 -2 12',stroke=SD,sw=4); s.path('M-10 25Q8 38 24 21Q22 42 6 42Q-6 41 -10 25Z','#6a1a30'); s.path('M-8 26Q8 37 22 23L21 28Q8 40 -7 31Z','#ffffff'); s.ellipse(-26,18,8,5,'#ff8f7a',opacity=.6)
def writing_hand(x,y,k,tip):
    SK,SD='#c68642','#9c6230'
    with s.at(x,y,k):
        s.path('M88 58C114 96 124 130 106 150C98 160 88 162 78 164',stroke=HD,sw=52); s.path('M86 56C112 94 121 128 103 147C96 155 88 158 80 160',stroke=HULL,sw=42); s.path('M104 100C110 118 108 134 98 142',stroke='#ffffff',sw=9)
        s.raw('<g transform="translate(74 163) rotate(-24)">'); s.rect(-9,-27,19,54,'#6d3fd8',r=8); s.rect(-9,-27,19,43,'#a985ff',r=8); s.raw('</g>')
    hx,hy=x+k*50,y+k*166; a=math.degrees(math.atan2(hy-22-tip[1],hx+16-tip[0]))
    with s.at(tip[0],tip[1],k,a): s.poly([(0,0),(17,-6),(17,6)],INK); s.rect(16,-7,74,14,PINK,r=4); s.rect(16,-7,74,5,'#ffb3c9',r=3); s.rect(78,-7,14,14,'#ffffff',r=4)
    s.circle(hx+2,hy-2,17*k,SK); s.path(f'M{f1(hx-12)} {f1(hy+2)}q-9 8 -16 6M{f1(hx-6)} {f1(hy+9)}q-8 9 -15 8',stroke=SK,sw=10*k); s.path(f'M{f1(hx-4)} {f1(hy-14)}q-14 1 -20 11',stroke=SK,sw=11*k); s.path(f'M{f1(hx+4)} {f1(hy+14)}a17 17 0 0 0 13 -13',stroke=SD,sw=4)
DOX,DOY=236,338
doctor(DOX,DOY,1.0)
# ---------- Chip reads the handwriting and holds the joystick of the pink arm
CX,CY,CS=508,374,232
s.chip(CX,CY,CS,pose='stand',mood='happy',color=GOLD,shoes=PINK,hat='headset',arms=False,shadow=False,look=(-9,8))
# ---------- the desk with the log on it
s.poly([(60,488),(780,488),(800,572),(40,572)],s.grad('#8b5cf0','#6d3fd8')); s.rect(40,484,760,8,'#b795ff'); s.rect(40,572,760,110,'#46208f'); s.rect(40,568,760,13,'#b8690f'); s.rect(40,566,760,10,'#ffc23e')
for x in range(110,760,44): s.circle(x,662 if x%88 else 662,0.1,'#46208f')
JX,JY=672,520
s.ellipse(JX+4,JY+4,38,13,NIGHT,opacity=.35); s.ellipse(JX,JY,36,12,'#3a1a80'); s.ellipse(JX,JY-5,30,9,'#ffc23e'); s.line(JX,JY-6,JX+14,JY-74,'#d8cdf8',11); s.circle(JX+15,JY-86,21,'#d43c76'); s.circle(JX+13,JY-88,19,PINK); s.circle(JX+7,JY-95,5,'#ffd0de')
ribbon([(97,396),(92,448),(118,490),(210,502),(330,497),(450,502),(560,497),(640,494),(700,480),(724,440)],62,PAPER,seed=9,lines=4,taper=lambda t: min(1,.55+t*3.2) if t<.86 else 1-(t-.86)*2.2)
s.path('M398 536C440 533 500 535 556 531',stroke='#ff9ec0',sw=17,opacity=.75)
s.arm(CX-.48*CS,CY+22,CX-.80*CS,CY+96,406,506,CS,color=GOLD); s.ellipse(404,533,24,9,'#d9b878'); s.glove(406,508,CS*1.05); s.path('M400 516L388 532',stroke='#c9c0e8',sw=17); s.path('M400 514L388 530',stroke='#ffffff',sw=14)
s.arm(CX+.48*CS,CY+22,CX+.70*CS,CY+92,JX+4,JY-62,CS,color=GOLD); s.glove(JX+8,JY-62,CS)
writing_hand(DOX,DOY,1.0,(247,543))
s.rect(DX-126+5,592+7,252,50,NIGHT,r=12,opacity=.3); s.rect(DX-126,592,252,50,'#fff6dc',r=12); s.rect(DX-120,598,240,38,'none',r=8,stroke='#ffc23e',sw=3.5); s.label(DX,617,"doctors' log",size=36,color=INK)
s.raw('</g></g>')
# glass
s.circle(DX,DY,DR-3,'none',stroke='#bff8ff',sw=6,opacity=.85)
bowl_front()
s.path(f'M{DX-266} {RY}A266 26 0 0 0 {DX+266} {RY}',stroke='#b8690f',sw=24); s.path(f'M{DX-266} {RY-3}A266 26 0 0 0 {DX+266} {RY-3}',stroke='#ffc23e',sw=15); s.path(f'M{DX-262} {RY-5}A266 26 0 0 0 {DX-30} {RY+20}',stroke='#fff0b8',sw=4)
def arcband(a0,a1,r0,r1):
    p=lambda a,r:f'{f1(DX+r*cos(rad(a)))} {f1(DY+r*sin(rad(a)))}'; return f'M{p(a0,r0)}A{r0} {r0} 0 0 1 {p(a1,r0)}L{p(a1,r1)}A{r1} {r1} 0 0 0 {p(a0,r1)}Z'
s.path(arcband(186,226,314,292),'#ffffff',opacity=.5); s.path(arcband(230,236,314,292),'#ffffff',opacity=.5); s.path(arcband(-20,12,314,302),'#ffffff',opacity=.35)

# ================================================================== the capsules
def patient(skin,hair,style,mood='smile',gown='#8fd8ff'):
    """a small face in the porthole, 58 units wide"""
    sd=darken(skin,.2); s.path('M-30 40C-28 20 -16 15 0 15S28 20 30 40Z',gown); s.path('M8 16C20 18 28 24 30 40H14Z',darken(gown,.18)); s.rect(-6,8,12,12,sd,r=4)
    if style=='long': s.path('M-19 -4C-22 -28 22 -28 19 -4C18 8 22 16 20 22H-20C-22 16 -18 8 -19 -4Z',hair)
    if style=='puffs': s.circle(-16,-15,9,hair); s.circle(16,-15,9,hair)
    if style=='bun': s.circle(0,-25,9,hair)
    if style=='curly':
        for a in range(0,360,40): s.circle(15*cos(rad(a)),-7+15*sin(rad(a)),8,hair)
    if style=='knot': s.circle(3,-26,7,hair)
    s.circle(-15,-1,4,skin); s.circle(15,-1,4,sd); s.ellipse(0,-3,15,17,skin)
    if style in ('short','puffs','bun','knot','beard','long'): s.path('M-16 -4C-19 -24 -4 -25 2 -23C14 -24 19 -14 16 -3C12 -12 4 -14 -2 -14C-8 -14 -13 -11 -16 -4Z',hair)
    if style=='curly':
        for a in (-150,-115,-80,-45): s.circle(12*cos(rad(a)),-6+13*sin(rad(a)),6.5,hair)
    if style=='bald': s.path('M-16 -2q-4 -8 1 -11q3 4 2 10ZM16 -2q4 -8 -1 -11q-3 4 -2 10Z',hair)
    if style=='cap': s.path('M-17 -8C-18 -26 18 -26 17 -8Z',hair); s.path('M-19 -8Q0 -14 25 -6Q10 -4 -19 -5Z',darken(hair,.25))
    if style=='beard': s.path('M-15 0C-16 18 -6 18 0 18S16 18 15 0C10 6 6 5 0 5S-10 6 -15 0Z',hair)
    for ex in (-6,6): s.ellipse(ex,-3,2.3,3.2,NIGHT)
    if mood=='smile': s.path('M-6 5q6 7 12 0',stroke='#6a1a30' if style!='beard' else '#ffd9d0',sw=2.8)
    if mood=='joy': s.path('M-7 4h14q-1 9 -7 9t-7 -9Z','#7a1f3a')
    if mood=='sick': s.path('M-6 10q6 -6 12 0',stroke='#6a1a30',sw=2.6); s.path('M-10 -11l7 -3M10 -11l-7 -3',stroke=hair,sw=2.6); s.line(4,8,17,2,'#ffffff',4.4); s.circle(4,8,2.4,'#ff3b5c')
    if style=='bald': s.path('M-7 3q7 -5 14 0',stroke=hair,sw=4)
    if style=='bun': s.circle(-6,-3,5.4,'none',stroke='#ffb000',sw=2); s.circle(6,-3,5.4,'none',stroke='#ffb000',sw=2)
BODY='M-46 16C-50 -36 -28 -60 0 -60C28 -60 50 -36 46 16C44 38 30 47 0 47C-30 47 -44 38 -46 16Z'
LAMPS=0; PODS=0
def pod(x,y,k,tilt,col,who,lamp=False):
    """one capsule with one patient; lamp=True puts the warning lamp on top"""
    global LAMPS,PODS; PODS+=1; LAMPS+=lamp
    with s.at(x,y,k,tilt):
        s.path('M-17 52C-24 74 -8 84 0 108C8 84 24 74 17 52Z','#ff7a2f'); s.path('M-9 52C-13 68 -4 74 0 90C4 74 13 68 9 52Z','#ffe680')
        for m in (-1,1): s.path(f'M{m*40} 8C{m*62} 16 {m*66} 38 {m*60} 58C{m*52} 48 {m*42} 42 {m*32} 40Z',col if m<0 else darken(col,.28))
        s.rect(-19,43,38,13,'#3a1a80',r=4)
        s.path(BODY,HULL); inside(BODY,('M-60 12H60V60H-60Z',col,None),('M16 -70C36 -30 30 30 -4 56H60V-70Z',NIGHT,.13)); s.path('M-37 -14C-36 -34 -26 -46 -14 -51',stroke='#ffffff',sw=6)
        s.circle(0,-8,34,darken(col,.3)); s.circle(-.6,-9,32,'#ffc23e'); s.circle(0,-8,27,'#3a74d8'); clipped('<circle cx="0" cy="-8" r="27"/>'); s.raw('<g transform="translate(0 -4) scale(.94)">'); patient(*who); s.raw('</g></g>'); s.path('M-20 -14a21 21 0 0 1 13 -14',stroke='#ffffff',sw=4,opacity=.75)
        s.rect(-13,-68,26,12,'#3a1a80',r=5)
        if lamp:
            for a in (-64,-32,0,32,64): s.line(27*sin(rad(a)),-80-27*cos(rad(a)),39*sin(rad(a)),-80-39*cos(rad(a)),'#fff0a0',5.5)
            s.path('M-15 -66V-80a15 15 0 0 1 30 0V-66Z','#ffb000'); s.path('M4 -94.5a15 15 0 0 1 11 14.5V-66H5Z','#f07a10'); s.path('M-8.5 -72V-80a8 8 0 0 1 5 -7',stroke='#fff6c8',sw=5)
        else: s.rect(-7,-74,14,8,'#8f77c9',r=4)
# the one way back
for q,w,o in (('#0d4f63',17,.6),(TEAL,11,None)): s.path(smooth(BACK),stroke=q,sw=w,dash='30 17',cap='butt',opacity=o)
with s.at(DX+DR*cos(rad(-24)),DY+DR*sin(rad(-24)),1,-24):
    s.rect(-14,-46,30,92,'#3a1a80',r=8); s.rect(-12,-40,24,80,HULL,r=7); s.rect(-2,-40,14,80,HM,r=6); s.rect(12,-34,13,68,'#b8690f',r=5); s.rect(12,-34,9,68,'#ffc23e',r=4)
    for v in (-46,38): s.circle(4,v+4,5,TEAL)
s.poly([(756,266),(794,212),(817,263)],'#0d4f63',stroke='#0d4f63',sw=8); s.poly([(756,266),(794,212),(817,263)],TEAL,stroke=TEAL,sw=3)
# launch pad
s.line(770,706,880,712,HD,52); s.line(770,702,880,708,HULL,38); s.line(770,692,880,698,'#ffffff',7)
s.path('M842 700C850 752 890 778 938 778S1026 752 1034 700Z',HULL); inside('M842 700C850 752 890 778 938 778S1026 752 1034 700Z',('M970 690C980 730 960 760 920 790H1050V690Z',HM,None),('M1010 690C1014 730 1000 760 960 790H1050V690Z',HD,.8)); s.ellipse(938,702,98,23,'#b8690f'); s.ellipse(938,698,98,22,'#ffc23e'); s.ellipse(938,698,82,16,'#4a1c96'); s.ellipse(938,700,66,11,'#ff9a3c'); s.ellipse(938,701,40,6,'#ffe680')
# lamp arm, the same pink as the joystick
def seg(x1,y1,x2,y2,w):
    s.line(x1+2,y1+4,x2+2,y2+4,'#8f1f55',w+5); s.line(x1,y1,x2,y2,PINK,w); a=math.atan2(y2-y1,x2-x1); s.line(x1+6*sin(a),y1-6*cos(a),x2+6*sin(a),y2-6*cos(a),'#ffb3c9',4)
s.rect(748,616,58,26,'#3a1a80',r=8); s.rect(754,606,46,18,'#ffc23e',r=7)

W=dict(a=('#f1c19b','#d9d3ee','bald'),b=('#8d5a3b','#2a1230','puffs','joy','#ffd23f'),c=('#f1c19b','#d9542b','long','smile','#8fe0a8'),d=('#5c3a26','#1d1238','beard','smile','#8fd8ff'),e=('#e0a47c','#ff5f8f','cap','joy','#8fe0a8'),f=('#f1c19b','#e9e2fb','bun','smile','#ffb3c9'),g=('#8d5a3b','#2a1230','curly','smile','#ffd23f'),h=('#f1c19b','#e8a92e','short','joy','#b79cff'),i=('#c68642','#3a1d12','long','smile','#ffb3c9'),j=('#e0a47c','#2a1230','knot','smile','#8fe0a8'),k=('#c68642','#4a2a1a','short','sick','#8fd8ff'))
FLEET=[(1178,398,.88,14,TEAL,'b',0),(1160,264,.84,16,PINK,'d',1),(1282,210,.78,8,'#b06cf5','c',0),(1370,318,.78,-4,'#4f9bf5','g',1),(1236,96,.72,14,GOLD,'f',0),(1340,64,.72,7,TEAL,'e',0),(1440,66,.72,1,'#4f9bf5','i',0),(1532,124,.72,-7,PINK,'h',0),(1538,322,.78,-9,'#b06cf5','j',1),(990,190,1.0,-26,'#4f9bf5','k',1),(938,592,1.2,0,GOLD,'a',1)]
for x,y,k,a,q,w,l in FLEET:
    if l: s.circle(x+sin(rad(a))*82*k,y-cos(rad(a))*82*k,88*k,soft('#ffd84a',.95,.5))
for x,y,k,a,q,w,l in FLEET: pod(x,y,k,a,q,W[w],bool(l))
seg(776,612,800,520,20); seg(800,520,872,470,18); seg(872,470,912,484,15)
for x,y,r in ((776,612,15),(800,520,17),(872,470,15)): s.circle(x+2,y+3,r,'#8f1f55'); s.circle(x,y,r,'#ffc23e'); s.circle(x,y,r*.42,'#b8690f')
s.path('M908 484C912 466 922 462 934 464M908 486C912 506 920 512 926 512',stroke='#8f1f55',sw=11); s.path('M908 483C912 465 922 461 934 463M908 485C912 505 920 511 926 511',stroke='#ff8fb1',sw=7)
print('capsules',PODS,'lamps',LAMPS); assert (PODS,LAMPS)==(11,5)

# ================================================================== words
s.tag(790,50,'back within 30 days',fill=TEAL,size=36,color=INK)
s.tag(914,398,'may come back',fill='#ffd23f',size=35,color=INK)
s.tag(1476,452,'false alarm',fill='#ffffff',size=34,color=INK)
s.poly([(923,424),(953,424),(938,443)],'#ffd23f'); s.poly([(1524,428),(1556,428),(1546,410)],'#ffffff')      # a small tip on each tag, so that it is clear which capsule it means
s.label(1330,806,'home',size=96,color=INK,weight=900)

s.save('/home/user/sky-book/art/nyu-oermann-2.svg')
