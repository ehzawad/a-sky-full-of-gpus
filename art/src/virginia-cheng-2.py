import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A Bayesian Perspective on the Deep Image Prior. Cooking = learning to redraw ONE speckled photo.
# Old way (shelf): the same pancake at three moments: blurry, clear, and then, cooked too long, with exactly the specks of the photo.
# New way (stove): the pan is shaken at every step, the first tries go to the raccoon, and all the rest are averaged into one clean picture.
s=Scene('virginia-cheng-2','aurora',title='A midnight pancake kitchen where shaking the pan keeps the specks out',
 desc='In a night kitchen with northern lights in the window, Chip, in a chef hat, shakes a giant pan. The pancake in it shows a red house, copied from a speckled photo on the wall. A raccoon in the trash can gets the first blurry tries. The other pancakes fly onto a tall stack whose top shows the house without any specks. A shelf shows the old way: a clock and three plates, blurry, clear and, cooked too long, covered in the specks of the photo.')
c=s.c; INK=c.ink; R=random.Random(4); cos,sin,rad=math.cos,math.sin,math.radians
PINK,YEL,VIO='#ff6ec7','#ffe14d','#8a6bff'

# ================================================================== helpers
def smooth(P,close=False,k=1.0,start='M'):
    n=len(P); g=(lambda i:P[i%n]) if close else (lambda i:P[max(0,min(n-1,i))]); d=f'{start}{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if close else n-1):
        a,b,e,h=g(i-1),g(i),g(i+1),g(i+2)
        d+=f'C{f1(b[0]+(e[0]-a[0])*k/6)} {f1(b[1]+(e[1]-a[1])*k/6)} {f1(e[0]-(h[0]-b[0])*k/6)} {f1(e[1]-(h[1]-b[1])*k/6)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if close else '')
@contextlib.contextmanager
def clipped(shape):
    s.raw(f'<g clip-path="{s.clip(shape if shape[0]=="<" else chr(60)+"path d="+chr(34)+shape+chr(34)+"/>")}">'); yield; s.raw('</g>')
def fade(col,o0,mid=.5,kind='radial',ang=90):
    """a color that fades out to nothing"""
    i=s._id('s')
    if kind=='radial': s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o0*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
    else: a=rad(ang); dx,dy=cos(a)/2,sin(a)/2; s.defs.append(f'<linearGradient id="{i}" x1="{.5-dx:.2f}" y1="{.5-dy:.2f}" x2="{.5+dx:.2f}" y2="{.5+dy:.2f}"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*.55:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="{o0}"/></linearGradient>')
    return f'url(#{i})'
@contextlib.contextmanager
def symbol(name):
    keep=s.out; s.out=[]; yield; s.defs.append(f'<g id="vc2{name}">{"".join(s.out)}</g>'); s.out=keep
def use(name,x,y,k=1,rot=0,sy=1,inner=0): s.raw(f'<use href="#vc2{name}" transform="translate({f1(x)} {f1(y)}) rotate({f1(rot)}) scale({k:.3f} {k*sy:.3f})'+(f' rotate({f1(inner)})' if inner else '')+'"/>')

# ================================================================== the picture that everybody copies: a red house (200 wide, drawn round the point 0,0)
def scene_clean():
    s.rect(-110,-110,220,220,'#74d2fb'); s.path('M-110 -20H110V110H-110Z','#a9e8fb'); s.circle(-50,-52,19,'#ffd93b'); s.path('M8 -62a13 13 0 0 1 22 -9a17 17 0 0 1 31 6a11 11 0 0 1 3 21H16a10 10 0 0 1 -8 -18Z','#ffffff')
    s.path('M-110 30Q-50 6 0 26T110 20V110H-110Z','#57cd6b'); s.path('M-110 62Q-30 40 40 58T110 54V110H-110Z','#39b45a')
    s.rect(52,16,9,34,'#7a4a2a'); s.circle(57,2,25,'#1f9a58'); s.path('M57 -23a25 25 0 0 1 0 50Q74 6 57 -23Z','#137a48')
    s.rect(14,-56,13,30,'#8c2440'); s.rect(-44,-8,58,58,'#f0384c'); s.poly([(14,-8),(36,-14),(36,42),(14,50)],'#b9203f'); s.poly([(-54,-6),(-34,-44),(18,-44),(24,-6)],'#5a35a8'); s.poly([(18,-44),(46,-14),(24,-6)],'#3f2183')
    s.rect(-34,4,17,17,'#fff3b8'); s.rect(-8,16,15,34,'#fff3b8'); s.circle(3,34,1.8,'#b9203f'); s.path('M-25.5 4V21M-34 12.5H-17',stroke='#f0384c',sw=2.4,cap='butt')
def scene_blur():
    """an early try: only soft shapes"""
    s.rect(-110,-110,220,220,'#a5dcf0'); s.circle(-50,-50,30,'#c5e3d4'); s.circle(-50,-50,17,'#e6e6ac'); s.path('M-110 34Q-40 12 10 30T110 26V110H-110Z','#97d6a2'); s.path('M-110 58Q-20 44 110 52V110H-110Z','#7fcb90')
    s.ellipse(58,6,33,36,'#8cc9a6'); s.ellipse(58,6,20,22,'#74bb93')
    for g,q in ((17,'#d7b0b6'),(8,'#e0929b'),(0,'#e8747f')): s.rect(-42-g,-4-g*.5,74+2*g,50+g*1.2,q,r=9+g)
    for g,q in ((26,'#c3b2d6'),(14,'#a98fcb'),(3,'#8d70bb')): s.path('M-48 -14L-30 -38H20L38 -14Z',q,stroke=q,sw=g+4)
    s.rect(-30,8,17,15,'#f0b7ae',r=6); s.rect(-4,18,15,26,'#f0b7ae',r=6)
SP=[]; Rs=random.Random(21)
while len(SP)<46:
    x,y,r=Rs.uniform(-94,94),Rs.uniform(-94,94),Rs.uniform(3.2,6.4)
    if all(math.hypot(x-a,y-b)>r+q+6 for a,b,q in SP): SP.append((x,y,r))
def specks(L,q='#2a1330'): s.raw(f'<g fill="{q}">'+''.join(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}"/>' for x,y,r in L)+'</g>')
edge=smooth([((100+1.6*sin(k*2.3+1))*cos(2*math.pi*k/22),(100+1.6*cos(k*3.1))*sin(2*math.pi*k/22)) for k in range(22)],True)
pour=smooth([((77+2.4*sin(k*1.9)+1.6*cos(k*3.3))*cos(2*math.pi*k/20),(77+2.4*cos(k*2.7)+1.6*sin(k*1.7))*sin(2*math.pi*k/20)) for k in range(20)],True)
def cake(draw,sp=(),tilt=0):
    s.path(edge,'#c9771f')
    with clipped(edge):
        s.circle(-4,-6,97,'#eda23c'); s.circle(-6,-9,92,'#ffc765')
        for k in range(13): a=2*math.pi*k/13+.3; s.circle(87*cos(a),87*sin(a),2.2+(k*7%4)*.7,'#e59a36')
    s.path(pour,'#fff0c4',stroke='#fff0c4',sw=6)
    with clipped(pour):
        s.raw(f'<g transform="rotate({tilt}) scale(.80)">'); draw(); s.raw('</g>')
        if sp: s.raw('<g transform="scale(.80)">'); specks(list(sp)); s.raw('</g>')
with symbol('clean'): cake(scene_clean)
with symbol('blur'): cake(scene_blur)
with symbol('burnt'): cake(scene_clean,SP)
LATE=[[(-62,20,5),(34,-70,4.4),(70,40,5.2)],[(-20,-72,5),(76,-18,4.6),(-66,48,5),(20,74,4.4)],[(-74,-10,4.6),(48,66,5.2),(4,-60,4.4)],[(66,-52,5),(-40,70,5),(-78,30,4.4)],[(80,10,5),(-30,-66,4.6),(-54,62,5),(40,78,4.6)]]
for k,(L,a) in enumerate(zip(LATE,(-4,3,5,-3,2))):
    with symbol(f'late{k}'): cake(scene_clean,L,a)
def disc(name,x,y,r,rot=0,sy=1,inner=0,thick=11):
    """a pancake seen at an angle, with its thick edge"""
    s.raw(f'<g transform="translate({f1(x)} {f1(y+thick)}) rotate({f1(rot)}) scale({r/100:.3f} {r*sy/100:.3f})">'); s.path(edge,'#a85a1c'); s.raw('</g>'); use(name,x,y,r/100,rot,sy,inner)

# ================================================================== the kitchen at night
s.rect(-2,-2,1604,1004,s.grad('#101f66','#17379a',angle=90)); [s.rect(x,-2,34,360,'#1d43ac',opacity=.55) for x in range(10,1600,68)]
TY=356; s.rect(-2,TY,1604,650,s.grad('#12a096','#0d7f88','#0b6579'))
T=92
for j in range(6):
    for i in range(-1,18):
        x,y=i*T+(T/2 if j%2 else 0),TY+14+j*T; q=R.random(); s.rect(x+3,y+3,T-6,T-6,('#17ada0' if q<.34 else '#119a94' if q<.7 else '#0f8c8c') if j<3 else ('#118f91' if q<.34 else '#0f8189' if q<.7 else '#0d7683'),r=8)
        if (i,j) in ((1,0),(0,1),(5,4),(5,5)): s.raw(f'<g transform="translate({f1(x+T/2)} {f1(y+T/2)})" fill="{["#7fe9c0","#ffb3de"][(i+j)%2]}">'+''.join(f'<ellipse cx="0" cy="-15" rx="8" ry="14" transform="rotate({45+90*a})"/>' for a in range(4))+'<circle r="6" fill="#ffe14d"/></g>')
s.rect(-2,TY-4,1604,18,'#7fe9c0'); s.rect(-2,TY+10,1604,5,'#0b6f78')
# floor
s.rect(-2,908,684,96,'#123a80')
for i in range(8):
    for j in range(2):
        if (i+j)%2: s.poly([(i*92-20-j*14,908+j*42),(i*92+72-j*14,908+j*42),(i*92+64-j*26+14*0,950+j*54),(i*92-34-j*26,950+j*54)],'#2453b4')
s.rect(-2,902,684,12,'#7fe9c0')

# window with northern lights
WX,WY,WW,WH=1232,34,420,470
s.rect(WX-26,WY-22,WW+60,WH+44,NIGHT,r=16,opacity=.28); s.rect(WX-34,WY-34,WW+60,WH+60,'#fff0cf',r=14); s.rect(WX-34,WY-34,18,WH+60,'#ffffff',r=8)
with clipped(f'<rect x="{WX-8}" y="{WY-8}" width="{WW}" height="{WH}"/>'):
    s.rect(WX-8,WY-8,WW,WH,s.grad('#060f3f','#0d2c74','#155f94','#2aa3a8'))
    for _ in range(46): s.circle(R.uniform(WX,1600),R.uniform(WY,WY+330),R.uniform(1.3,3.2),'#ffffff',opacity=f1(R.uniform(.5,1)))
    def wave(P,x):
        for (x0,y0),(x1,y1) in zip(P,P[1:]):
            if x0<=x<=x1: u=(x-x0)/(x1-x0); u=u*u*(3-2*u); return y0+(y1-y0)*u
        return P[-1][1]
    for P,h,q,o,sd in (([(1200,120),(1300,168),(1400,96),(1500,150),(1650,70)],150,'#a884ff',.85,1),([(1200,330),(1290,290),(1390,352),(1500,300),(1650,356)],200,'#ff78cf',.9,2),([(1200,250),(1290,310),(1385,232),(1490,286),(1650,206)],230,'#6dffb0',1,3)):
        G=fade(q,o,.6,'linear',90); n=46
        for k in range(n):
            x=1206+k*9; y=wave(P,x+4); hh=h*(.62+.38*sin(k*.55+sd)+.12*sin(k*1.7+sd*2)); s.rect(x,y-hh,9.4,hh,G)
        s.path('M'+'L'.join(f'{1206+k*9} {f1(wave(P,1206+k*9))}' for k in range(n)),stroke=lighten(q,.55),sw=6)
    s.path('M1220 398Q1330 352 1430 392T1660 372V640H1220Z','#8fb2ee'); s.path('M1220 442Q1320 404 1440 440T1660 424V640H1220Z','#c3d8ff')
    for x,y,h in ((1252,440,100),(1304,426,72),(1560,428,112),(1602,440,86),(1518,424,66)):
        for a,b,w in ((.08,.52,.5),(.34,.76,.4),(.58,1,.28)): s.poly([(x-h*w/2,y-h*a),(x,y-h*b),(x+h*w/2,y-h*a)],'#0f4d63'); s.poly([(x,y-h*b),(x-h*w*.24,y-h*(b-(b-a)*.48)),(x-h*.02,y-h*(b-(b-a)*.36)),(x+h*w*.2,y-h*(b-(b-a)*.42))],'#ffffff')
s.rect(WX+196,WY-10,14,WH,'#fff0cf'); s.rect(WX+206,WY-10,5,WH,'#d9bf93'); s.rect(WX-52,WY+WH+14,480,26,'#ffffff',r=8); s.rect(WX-52,WY+WH+30,480,12,'#d9bf93',r=6)

# ================================================================== the old way: a shelf with a clock and one pancake at three moments
SY=300
for x in (70,772): s.path(f'M{x-9} {SY+40}H{x+9}V{SY+92}Q{x+8} {SY+100} {x} {SY+100}Q{x-9} {SY+98} {x-9} {SY+88}Z','#3f2f9e')
s.rect(34,SY+12,800,50,NIGHT,r=8,opacity=.28); s.rect(26,SY,800,50,'#6a4fe0',r=8); s.rect(26,SY,800,9,'#a48dff',r=4); s.rect(26,SY+40,800,10,'#4a34b4',r=5)
# clock
CX0,CY0=122,206
s.path('M74 268L58 296M170 268L186 296',stroke='#c22f7f',sw=15); s.path('M122 118V96',stroke='#c22f7f',sw=9)
for sx in (-1,1):
    with s.at(CX0+sx*52,CY0-74,1,sx*34): s.path('M-34 14A34 32 0 0 1 34 14Z','#ffc72e'); s.path('M8 -17A34 32 0 0 1 34 14H14Z','#d9930f'); s.rect(-4,-30,8,14,'#c22f7f',r=3)
s.circle(CX0,CY0,82,'#ff4f9f'); s.path(f'M{CX0+30} {CY0-76}A82 82 0 0 1 {CX0} {CY0+82}Q{CX0+74} {CY0+20} {CX0+30} {CY0-76}Z','#cf2f7e'); s.circle(CX0,CY0,64,'#fff7e6'); s.path(f'M{CX0+20} {CY0-61}A64 64 0 0 1 {CX0} {CY0+64}Q{CX0+56} {CY0+20} {CX0+20} {CY0-61}Z','#ead9bf')
for k in range(12): a=rad(30*k); s.line(CX0+cos(a)*(50 if k%3 else 46),CY0+sin(a)*(50 if k%3 else 46),CX0+cos(a)*56,CY0+sin(a)*56,INK,6 if k%3==0 else 4)
s.path(f'M{CX0} {CY0}L{CX0} {CY0-46}A46 46 0 0 1 {f1(CX0+46*cos(rad(-20)))} {f1(CY0+46*sin(rad(-20)))}Z','#ffb0cd',opacity=.0)
s.line(CX0,CY0,CX0+30,CY0+20,INK,9); s.line(CX0,CY0,CX0-8,CY0-44,INK,6); s.circle(CX0,CY0,8,'#ff4f9f')
for a in (-168,-152,-28,-12): s.line(CX0+cos(rad(a))*96,CY0+sin(rad(a))*96-12,CX0+cos(rad(a))*(112 if a<-90 else 106),CY0+sin(rad(a))*(112 if a<-90 else 106)-12,'#ffe14d',6)
# three plates on stands
def plate(x,y,r,name,rim):
    s.ellipse(x+8,SY-1,r*.8,8,NIGHT,opacity=.35); s.circle(x+7,y+7,r*1.18,NIGHT,opacity=.25); s.circle(x,y,r*1.18,'#ffffff'); s.circle(x,y,r*1.18,'none',stroke=rim,sw=7); s.circle(x+3,y+4,r*1.02,'#d8dcf2'); use(name,x,y,r*.96/100)
    s.path(f'M{x-r*.62} {SY}L{x-r*.72} {SY-34}M{x+r*.62} {SY}L{x+r*.72} {SY-34}',stroke='#ffc72e',sw=9)
plate(312,196,86,'blur','#8a6bff'); plate(522,196,86,'clean','#2fc46a'); plate(732,196,86,'burnt','#ff4a55')

# ================================================================== the photo that is copied
PX,PY=1006,166
with s.at(PX,PY,1.16,3):
    s.rect(-104,-104,228,262,NIGHT,r=8,opacity=.3); s.rect(-114,-114,228,262,'#ffffff',r=8); s.path('M114 60V140a8 8 0 0 1 -8 8H-40Q60 130 114 60Z','#e2dcf4')
    with clipped('<rect x="-100" y="-100" width="200" height="190" rx="4"/>'): scene_clean(); specks(SP); specks([(-96,-88,5),(-84,92,6),(92,-90,5.5),(96,30,5),(-97,8,5),(88,82,6),(20,-94,5),(-60,-92,4.5)])
    s.label(0,119,'speckled photo',size=29,color=INK,weight=800)
    s.circle(3,-101,14,NIGHT,opacity=.3); s.circle(0,-106,14,'#d42a5b'); s.circle(-4,-110,5,'#ffb3c9')

# ================================================================== stove, flames and the giant pan
s.ellipse(948,700,430,300,fade('#ffb347',.55))
STX,STW=654,592
s.rect(STX+10,868,STW,140,NIGHT,opacity=.3); s.rect(STX+14,890,STW-28,120,'#7c5cf2'); s.rect(STX+STW-120,890,106,120,'#5f41cf'); s.rect(STX,862,STW,34,'#2b1d6b',r=8); s.rect(STX,862,STW,9,'#6a55d0',r=4)
s.rect(860,856,176,14,'#120b36',r=6); 
for k in range(7): s.rect(870+k*25,846,12,14,'#4a3aa0',r=3)
# knobs
for x,q,a in ((722,'#ffe14d',-40),(800,'#ff6ec7',20),(1104,'#5ff0c0',60),(1180,'#ffe14d',-15)):
    s.circle(x+3,948,25,NIGHT,opacity=.3); s.circle(x,944,25,q); s.circle(x,944,16,lighten(q,.35)); s.line(x,944,x+15*sin(rad(a)),944-15*cos(rad(a)),INK,6)
s.rect(846,934,204,20,'#ffe9b8',r=10); s.rect(846,946,204,8,'#cfae78',r=4)
s.path('M902 930H994V1004H902Z','#ffffff'); [s.rect(902,y,92,9,'#ff6ec7') for y in (948,966,984)]; s.path('M970 930H994V1004H962Q976 966 970 930Z',NIGHT,opacity=.18); s.path('M902 930H994V938H902Z','#d9d3ee')
# flames lick up behind the pan
def flame(x,y,h,w,lean,q=('#ff6a2a','#ffb02e','#fff0a0')):
    for k,f in zip(q,(1,.68,.38)):
        W,H,L=w*f,h*f,lean*f; s.path(f'M{f1(x)} {y+10}C{f1(x-W*.62)} {y+10} {f1(x-W*.72)} {f1(y-H*.34)} {f1(x-W*.18+L*.4)} {f1(y-H*.62)}Q{f1(x+L*.55)} {f1(y-H*.80)} {f1(x+L)} {f1(y-H)}Q{f1(x+W*.16+L*.9)} {f1(y-H*.72)} {f1(x+W*.36+L*.4)} {f1(y-H*.46)}C{f1(x+W*.74)} {f1(y-H*.14)} {f1(x+W*.5)} {y+10} {f1(x)} {y+10}Z',k)
for x,h,w,l in ((744,92,56,-24),(1180,92,56,24),(790,156,86,-36),(1134,156,86,36),(846,114,78,-14),(1078,114,78,14),(908,90,72,-4),(1016,90,72,4),(962,84,70,0)): flame(x,856,h,w,l)
# the pan: ghost outlines show the shaking
PNX,PNY,PRX,PRY,PA=962,600,268,216,-5
def panshape(q,dx=0,dy=0,grow=0): s.raw(f'<ellipse cx="0" cy="0" rx="{PRX+grow}" ry="{PRY+grow}" fill="{q}" transform="translate({PNX+dx} {PNY+dy}) rotate({PA})"/>')
for dx,dy,a in ((-38,-10,.10),(-20,-5,.17),(38,10,.10),(20,5,.17)): s.raw(f'<ellipse cx="0" cy="0" rx="{PRX}" ry="{PRY}" fill="#ffffff" opacity="{a}" transform="translate({PNX+dx} {PNY+dy}) rotate({PA})"/>')
with s.at(PNX,PNY,1,PA):
    s.path('M-240 32L-424 84Q-446 92 -441 112Q-434 131 -412 125L-226 80Z','#e2651f'); s.path('M-240 32L-424 84Q-440 90 -442 102L-232 48Z','#ff9a3d'); s.circle(-416,106,7.5,'#5c1f10'); s.path('M-256 32L-300 45L-296 93L-244 84Z','#b7a8ff'); s.path('M-298 72L-296 93L-244 84L-247 62Z','#7a66d8')
    s.ellipse(0,40,PRX-6,PRY-4,'#0f0a33'); s.path(f'M{-PRX} 0A{PRX} {PRY} 0 0 0 {PRX} 0L{PRX-12} 46A{PRX-10} {PRY-6} 0 0 1 {-PRX+12} 46Z','#241a5c'); s.path(f'M{PRX*.3:.0f} {PRY*.95:.0f}A{PRX} {PRY} 0 0 0 {PRX} 0L{PRX-12} 46A{PRX-10} {PRY-6} 0 0 1 {PRX*.3-4:.0f} {PRY*.95+38:.0f}Z','#170f45')
    s.ellipse(0,0,PRX,PRY,'#6c5bd6'); s.ellipse(3,4,PRX-13,PRY-12,'#2f2470'); s.ellipse(6,12,PRX-30,PRY-28,'#3d3088')
disc('late0',PNX+6,PNY+8,212,PA,.8,0,14)
with s.at(PNX,PNY,1,PA): s.path(f'M{-PRX+16} -40A{PRX-10} {PRY-8} 0 0 1 -120 {-PRY+30}',stroke='#b7a8ff',sw=9)
# ================================================================== Chip shakes the pan
CX,CY,CS=374,640,264; CK=CS/200
for sx in (-1,1): s.poly([(CX+sx*96-13,CY+240),(CX+sx*96+13,CY+240),(CX+sx*112+13,1002),(CX+sx*112-13,1002)],'#e8a81c' if sx<0 else '#c78710')
s.rect(CX-104,CY+300,208,14,'#c78710',r=5)
s.rect(CX-128,CY+214,256,34,'#ffc72e',r=10); s.rect(CX-128,CY+234,256,14,'#d9930f',r=6)          # the seat: both shoes rest on it
for x,y in ((308,CY+219),(432,CY+223)): s.ellipse(x,y,44,6,'#b9780c',opacity=.55)
s.chip(CX,CY,CS,arms=False,mood='joy',color='#ff6ec7',shoes='#ffe14d',hat='chef',shadow=False,look=(6,0),rotate=2)
H1,H2=(660,699),(586,722)
s.arm(CX+.47*CS,CY+.04*CS,CX+.84*CS,CY-.12*CS,*H1,CS,'#ff6ec7'); s.arm(CX+.46*CS,CY+.22*CS,CX+.58*CS,CY+.50*CS,*H2,CS,'#ff6ec7')
for hx,hy in (H1,H2): s.glove(hx,hy,CS*1.06); s.path(f'M{hx-15} {hy-13}q15 -8 29 1M{hx-17} {hy-1}q17 -7 33 1',stroke='#d9d3ee',sw=4.5)
# ================================================================== the counter with the stack
KX=1262
s.path(f'M{KX+34} 792H1604V910H{KX-22}Z','#fff0cf'); s.path(f'M{KX-22} 910H1604V926H{KX-22}Z','#d9bf93'); s.rect(KX-6,926,360,84,'#1fbfa2'); s.rect(KX-6,926,360,12,NIGHT,opacity=.18)
SX,SYB,SR,SQ=1420,842,158,.5; n=9; th=21
s.ellipse(SX+20,SYB+22,196,66,'#b98f55',opacity=.55); s.ellipse(SX,SYB+9,196,70,'#b9bfe2'); s.ellipse(SX,SYB,196,70,'#ffffff'); s.ellipse(SX+3,SYB+3,172,58,'#dfe3f6')
for k in range(n):
    y=SYB-12-k*th; x=SX+[-5,6,-3,7,-7,3,-4,6,0][k]; ry=SR*SQ
    s.path(f'M{x-SR} {y}V{y+th-3}A{SR} {f1(ry)} 0 0 0 {x+SR} {y+th-3}V{y}Z',['#b8651d','#cc7c24'][k%2]); s.path(f'M{x+SR*.35:.0f} {y+ry*.92:.0f}A{SR} {f1(ry)} 0 0 0 {x+SR} {y}V{y+th-3}A{SR} {f1(ry)} 0 0 1 {x+SR*.35:.0f} {y+ry*.92+th-3:.0f}Z',NIGHT,opacity=.16); s.ellipse(x,y,SR,ry,'#ffc765'); s.path(f'M{x-SR} {y}A{SR} {f1(ry)} 0 0 0 {x+SR} {y}',stroke='#ffe3a6',sw=4)
TX,TYY=SX,SYB-12-(n-1)*th
use('clean',TX,TYY,SR/100,0,SQ)
def star4(x,y,z,q='#ffffff'): e=z*.26; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',q)
# ================================================================== later pancakes fly to the stack
s.defs.append('<linearGradient id="vc2fd" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff" stop-opacity="1"/><stop offset=".4" stop-color="#ffffff" stop-opacity=".7"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient><path id="vc2tail" d="M0 -10Q55 -7 100 0Q55 7 0 10Z" fill="url(#vc2fd)"/>')
def tail(x,y,ang,L,w): s.raw(f'<use href="#vc2tail" transform="translate({x} {y}) rotate({ang}) scale({L/100:.2f} {w/20:.2f})"/>')
for a in ((1128,436,126,92,15),(1160,458,122,84,13),(1108,404,130,66,11),(1204,316,128,60,12),(1404,392,-91,92,14),(1444,388,-90,120,17),(1484,394,-89,92,14)): tail(*a)
for (x,y,r,rot,sy,nm) in ((1180,392,80,-38,.76,'late1'),(1272,276,80,-18,.76,'late2'),(1408,250,80,14,.74,'late3'),(1442,424,84,3,.60,'late4')): disc(nm,x,y,r,rot,sy,0,10)
for a in range(-140,-20,20):       # the clean one shines
    x0,y0=TX+cos(rad(a))*(SR+16),TYY+sin(rad(a))*(SR*SQ+14); x1,y1=TX+cos(rad(a))*(SR+40),TYY+sin(rad(a))*(SR*SQ+36)
    if x1<1590: s.line(x0,y0,x1,y1,YEL,8)

# ================================================================== the raccoon gets the first tries
BX,BT=112,828
for x,y,r,rot in ((36,806,50,-34),(186,808,50,30)): disc('blur',x,y,r,rot,.8,0,7)
# body inside the bin, then the head with the lid on top
s.path(f'M{BX-66} {BT+30}C{BX-76} {BT-60} {BX-40} {BT-100} {BX} {BT-100}S{BX+76} {BT-60} {BX+66} {BT+30}Z','#8f9ccb'); s.path(f'M{BX-30} {BT+30}C{BX-36} {BT-40} {BX-20} {BT-70} {BX} {BT-70}S{BX+36} {BT-40} {BX+30} {BT+30}Z','#dfe5fb')
HXR,HYR=BX,706
with s.at(HXR,HYR,.96,-3):
    for sx in (-1,1):
        s.path(f'M{sx*30} -48Q{sx*44} -92 {sx*66} -86Q{sx*84} -76 {sx*74} -26Z','#7482b8' if sx<0 else '#5a679c'); s.path(f'M{sx*42} -50Q{sx*50} -76 {sx*62} -74Q{sx*71} -68 {sx*66} -38Z','#ffb0cd')
        s.path(f'M{sx*66} 2L{sx*98} 8L{sx*82} 20L{sx*96} 32L{sx*76} 36L{sx*78} 52L{sx*44} 50Z','#eef1ff' if sx<0 else '#cfd6f2')
    H='M-80 4C-82 -46 -46 -64 0 -64S82 -46 80 4C78 42 42 62 0 62S-78 42 -80 4Z'; s.path(H,'#a9b6e0')
    with clipped(H):
        s.path('M30 -70C70 -30 66 40 20 70H90V-70Z','#8794c6'); s.path('M-10 -66L0 -20L10 -66Z','#7482b8')
        for sx in (-1,1): s.path(f'M{sx*4} 2C{sx*8} -34 {sx*40} -48 {sx*78} -20L{sx*86} -2Q{sx*50} -26 {sx*20} 0Z','#ffffff'); s.path(f'M{sx*7} 4C{sx*14} -26 {sx*46} -34 {sx*70} -10C{sx*82} 6 {sx*70} 30 {sx*46} 30C{sx*24} 30 {sx*10} 24 {sx*7} 4Z','#3a3372')
    s.ellipse(0,34,32,24,'#ffffff'); s.path('M4 11A32 24 0 0 1 4 58Q34 40 4 11Z','#dfe5fb')
    for sx in (-1,1): s.circle(sx*36,-1,15,'#ffffff'); s.circle(sx*36+4,-3,9.5,'#1d1238'); s.circle(sx*36+1,-7,3.6,'#ffffff')
    s.path('M-12 18Q0 11 12 18Q10 30 0 31T-12 18Z','#1d1238'); s.ellipse(-4,19,3.5,2,'#8f86c8'); s.path('M0 31V36M-16 37Q-8 47 0 37Q8 47 16 37',stroke='#1d1238',sw=4.5)
with s.at(HXR,HYR-64,.90,-9):      # the lid of the can
    s.ellipse(4,8,104,20,NIGHT,opacity=.25); s.path('M-96 0C-84 -44 84 -44 96 0Z','#b9c6ee'); s.path('M30 -32C66 -28 90 -18 96 0H46Q50 -16 30 -32Z','#8c9bd0'); s.rect(-106,-6,212,17,'#d5def9',r=8); s.rect(30,-6,76,17,'#a3b1de',r=8); s.path('M-22 -33Q-20 -56 0 -56T22 -33',stroke='#5a679c',sw=10); s.path('M-70 -12Q-56 -26 -30 -28',stroke='#ffffff',sw=6)
# the can
bw0,bw1=98,82; bb=988; d=f'M{BX-bw0} {BT}L{BX-bw1} {bb-10}Q{BX-bw1+2} {bb} {BX-bw1+14} {bb}H{BX+bw1-14}Q{BX+bw1-2} {bb} {BX+bw1} {bb-10}L{BX+bw0} {BT}Z'
s.ellipse(BX+8,bb+1,102,11,NIGHT,opacity=.35); s.path(d,'#b1bfea')
with clipped(d):
    for k in range(-5,6): s.path(f'M{BX+k*20} {BT}L{f1(BX+k*16.6)} {bb}',stroke='#8c9bd0',sw=7)
    s.path(f'M{BX+44} {BT}L{BX+36} {bb}H{BX+120}V{BT}Z',NIGHT,opacity=.2)
s.rect(BX-bw0-9,BT-9,2*bw0+18,22,'#dbe3fb',r=10); s.rect(BX+40,BT-9,bw0-31,22,'#a3b1de',r=10)
s.rect(BX-87,872,180,96,NIGHT,r=10,opacity=.25); s.rect(BX-91,866,182,96,'#fff7e6',r=10); s.rect(BX-91,866,182,96,'none',r=10,stroke='#ff4f9f',sw=5)
s.label(BX,892,'first 7,000',size=34,color=INK,weight=800); s.label(BX,932,'out',size=38,color='#c21f6a',weight=900)
# paws hold the first, blurry try
disc('blur',BX,794,62,-4,1,0,8)
for sx in (-1,1):
    x,y=BX+sx*60,800; s.path(f'M{BX+sx*80} {BT-6}Q{BX+sx*88} {y+4} {x+sx*4} {y}',stroke='#6d7ab2' if sx<0 else '#56629a',sw=26); s.circle(x,y,17,'#3a3372')
    for k in range(4): s.path(f'M{x-sx*4} {y-11+k*7.4:.0f}h{-sx*13}',stroke='#3a3372',sw=7)

# ================================================================== signs, marks and words
s.label(120,324,'old way',size=38,color='#ffffff',weight=800); s.label(735,324,'too long',size=38,color='#ffe14d',weight=800)
s.arrow(216,325,640,325,color='#ffffff',sw=9,head=26)
for x,q,ok in ((600,'#19a557',1),(810,'#e8283f',0)):
    s.circle(x+3,265,25,NIGHT,opacity=.3); s.circle(x,261,25,'#ffffff'); s.circle(x,261,20,q); s.path(f'M{x-9} 262l7 8l12 -15' if ok else f'M{x-8} 253l16 16M{x+8} 253l-16 16',stroke='#ffffff',sw=6.5)
with s.at(622,440,1,-9): s.label(0,0,'shake!',size=86,color=YEL,weight=900,halo='#0b2a63')
for k,q in ((0,1),(1,.7)):       # wiggle marks round the pan
    s.path(f'M{684-k*28} {520+k*16}q-20 22 -7 44t-9 42',stroke=YEL,sw=11-k*2,opacity=q)
s.tag(1420,963,'average the rest',fill='#ffffff',size=38,color=INK,pad=22)
s.save('/home/user/sky-book/art/virginia-cheng-2.svg')
