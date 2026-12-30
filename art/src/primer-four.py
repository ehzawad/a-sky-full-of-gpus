import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('primer-four','royal',title='Four GPUs, each on a pile of its own memory',desc='In a grand museum hall at dusk, four GPU boards labeled H100 80 GB, H200 141 GB, B200 192 GB and B300 288 GB stand on taller and taller piles of dark memory blocks, the H boards with one pale chip and the B boards with two joined chips, while Chip the guide points at the tallest pile and visitors look on.')
c=s.c
K=1.42            # canvas units per GB: every pile is drawn to the same scale
BASE=850          # the common floor line of all four piles
INK='#1a0b4f'

def soft(col,o0,o1=0):
    """radial glow that fades out (a gradient, no blur)"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".55" stop-color="{col}" stop-opacity="{o0*.55:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></radialGradient>'); return f'url(#{i})'
def star4(x,y,z,col,op=None):
    e=z*.3; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)

# ------------------------------------------------------------------ the hall: wall, giant fan window, floor
WX,WY,WR=800,905,900
P=lambda r,a:(WX+r*math.cos(math.radians(a)),WY-r*math.sin(math.radians(a)))
s.rect(-2,-2,1604,1004,s.grad('#23107a','#2f1791','#3c2198'))
for j in range(9):                                   # royal wallpaper
    for i in range(28):
        x,y=i*62+(31 if j%2 else 0),24+j*54
        if math.hypot(x-WX,y-WY)>WR+62: star4(x,y,11,'#3f22b0')
xl=WX-math.sqrt(WR**2-(WY-790)**2); xr=2*WX-xl
win=s.clip(f'<path d="M{f1(xl)} 790A{WR} {WR} 0 0 1 {f1(xr)} 790Z"/>')
s.raw(f'<g clip-path="{win}">')
s.rect(-120,0,1840,792,s.grad('#2a0f8a','#4a22cc','#7a45f2','#e389e8','#ffc9d2'))
A=list(range(15,180,15)); SC=[P(665.3,q+7.5) for q in range(30,150,15)]
MX,MY,MR=322,286,72
def clear(x,y,z):
    """true when a star of size z touches no rib, scallop, moon or arch"""
    r=math.hypot(x-WX,y-WY); q=math.degrees(math.atan2(WY-y,x-WX))
    if r>WR-34 or math.hypot(x-MX,y-MY)<MR+50: return False
    if min(abs(q-k) for k in A)*math.pi/180*r<z+12: return False
    if any(a-z<x<b+z and y>c_-z for a,b,c_ in ((36,360,392),(374,700,306),(712,1130,180),(1144,1600,46),(450,612,206))): return False
    return all(abs(math.hypot(x-p[0],y-p[1])-92)>z+11 for p in SC)
R=random.Random(12); pts=[]
for _ in range(6000):                                # a capped number of tries: as many stars as fit, never an endless loop
    x,y,z=R.uniform(130,1500),R.uniform(20,430),R.choice([4,5,5,6,8,12])
    if len(pts)<72 and clear(x,y,z) and not(630<x<790 and y<135) and all(math.hypot(x-a,y-b)>30 for a,b in pts): pts.append((x,y)); star4(x,y,z,R.choice(['#ffffff','#ffffff','#ffe08a','#ffb3e4']))
s.path('M776 40L652 114L661 122Z','#fff6d9',opacity=.75); star4(655,119,15,'#ffffff')
s.circle(MX,MY,MR*1.72,'#ffffff',opacity=.09); s.circle(MX,MY,MR*1.36,'#ffffff',opacity=.13); s.moon(MX,MY,MR)
for x,y,w,o in ((20,762,330,.92),(352,770,300,.75),(742,764,420,.92),(1130,770,430,.9),(1590,760,420,.92)): s.cloud(x,y,w,'#ffdcec',opacity=o)
s.hills(724,'#c06be6',amp=22,n=5,edge=False)
for x,w,h,k in ((362,60,104,'clock'),(722,78,92,'dome')): s.building(x,780,w,h,color='#e3a4f2',kind=k,roof='#8f4be0',win='#7a3fd0')
s.hills(768,'#8a43d6',amp=10,n=4,seed=3,edge=False)
for w,q in ((13,'#5c3bd0'),(5,'#9b80ff')):
    d=2 if w==5 else 0
    for a in A: (x0,y0),(x1,y1)=P(236,a),P(WR,a); s.line(x0-d,y0,x1-d,y1,q,w)
    s.circle(WX,WY-d,236,'none',stroke=q,sw=w)
    for a in range(30,150,15): (x0,y0),(x1,y1)=P(690-d,a),P(690-d,a+15); s.path(f'M{f1(x0)} {f1(y0)}A92 92 0 0 0 {f1(x1)} {f1(y1)}',stroke=q,sw=w)
s.raw('</g>')
band=f'M{f1(xl)} 800V790A{WR} {WR} 0 0 1 {f1(xr)} 790V800'
s.path(band,stroke='#a86a0c',sw=38); s.path(band,stroke='#ffc22e',sw=27); s.path(f'M{f1(xl-8)} 790A{WR+8} {WR+8} 0 0 1 {f1(xr+8)} 790',stroke='#ffe08a',sw=6)
for a in range(3,180,3):
    x,y=P(WR+42,a)
    if not(1140<x<1560 and y<350): s.circle(x,y,9,'#ffc22e',opacity=.30); s.circle(x,y,5.5,'#fff0bd')
# dais, step and marble floor
s.rect(-2,788,1604,64,s.grad('#6a45e0','#8a66f5')); s.rect(-2,788,1604,8,'#b9a2ff'); s.rect(-2,850,1604,44,'#8a66f5'); s.rect(-2,894,1604,34,'#4a2bb8'); s.rect(-2,894,1604,7,'#c9b6ff')
for x in range(20,1600,40): s.poly([(x,907),(x+8,914),(x,921),(x-8,914)],'#ffc22e' if (x//40)%2 else '#8a66f5')
s.rect(-2,928,1604,76,'#2c1675')
for j,(ya,yb) in enumerate(((928,958),(958,1004))):
    fa,fb=.86+(ya-912)/120,.86+(yb-912)/120
    for i in range(-10,10):
        if (i+j)%2==0: s.poly([(800+i*104*fa,ya),(800+(i+1)*104*fa,ya),(800+(i+1)*104*fb,yb),(800+i*104*fb,yb)],'#4527a6')

# ------------------------------------------------------------------ the exhibits
# board colours are the book's own star colours for each GPU family (white, yellow, pink, orange)
FAM={'H100':('#ffffff','#d9cffc','#a28fee','#7f6dd0'),'H200':('#ffd23f','#f4b01c','#cf840a','#a86604'),'B200':('#ff7ab8','#ee559d','#bf2f7a','#94205e'),'B300':('#ff5a36','#e23f1e','#b02a10','#84190a')}
MEM='#2b2150'; PW=250; PH=118
EX=[(192,'H100',80),(530,'H200',141),(914,'B200',192),(1346,'B300',288)]
SIZE=lambda kind:(384,268) if kind[0]=='B' else (292,214)
def pile(cx,gb,led):
    """a pile of memory blocks: one row is 16 GB, all piles share one scale"""
    x0,x1=cx-PW/2,cx+PW/2; top=BASE-gb*K; dx,dy=34,20
    s.poly([(x0+4,BASE),(x0+20,BASE+15),(x1+36,BASE+15),(x1+dx+34,BASE-dy+3),(x1+dx,BASE-dy)],NIGHT,opacity=.36)
    s.poly([(x1,top),(x1+dx,top-dy),(x1+dx,BASE-dy),(x1,BASE)],'#120a30'); s.poly([(x0,top),(x0+dx,top-dy),(x1+dx,top-dy),(x1,top)],'#6f5bc2'); s.rect(x0,top,PW,BASE-top,'#120a30')
    y,j=BASE,0
    while y>top+1:
        h=min(16*K,y-top)
        for a,b in ([(0,.5),(.5,1)] if j%2==0 else [(0,.25),(.25,.75),(.75,1)]):
            X,w=x0+a*PW+1.5,(b-a)*PW-3; q=mix(MEM,'#6a54c0',.34*(1-(a+b)/2)); s.rect(X,y-h+1.5,w,h-3,q,r=4); s.rect(X+3,y-h+2.5,w-6,3,lighten(q,.26),r=1.5)
            if h>14: s.rect(X+9,y-h/2-.5,min(34,w*.4),4.5,'#8d7fd6',r=2); s.circle(X+w-11,y-h/2+1.5,3.6,led)
        s.path(f'M{f1(x1+3)} {f1(y-h+1)}L{f1(x1+dx-2)} {f1(y-h+1-dy)}',stroke='#36286a',sw=3); y-=h; j+=1
def signs(x,y,w,h,what):
    """plus, minus, times and equals, pressed into a chip: this is the part that does the sums"""
    q='#a596e6'; u=min(w,h)*.125
    for (a,b),t in zip(((.28,.27),(.72,.27),(.28,.73),(.72,.73)),what):
        X,Y=x+w*a,y+h*b
        if t=='+': s.line(X-u,Y,X+u,Y,q,8); s.line(X,Y-u,X,Y+u,q,8)
        if t=='x': s.line(X-u*.75,Y-u*.75,X+u*.75,Y+u*.75,q,8); s.line(X-u*.75,Y+u*.75,X+u*.75,Y-u*.75,q,8)
        if t=='-': s.line(X-u,Y,X+u,Y,q,8)
        if t=='=': s.line(X-u,Y-u*.52,X+u,Y-u*.52,q,8); s.line(X-u,Y+u*.52,X+u,Y+u*.52,q,8)
def chips(cx,Y,dw,H,two):
    """one pale chip, or two chips fitted together like jigsaw pieces"""
    D=2*dw if two else dw; x=cx-D/2; pale=lambda: s.grad('#ffffff','#cdc2fb',angle=55)
    s.rect(x+4,Y+6,D,H,'#8073c4',r=9)
    if not two: s.rect(x,Y,D,H,pale(),r=9); signs(x,Y,dw,H,'+-x='); return
    m=Y+H/2; joint=f'V{f1(m-9)}C{f1(cx+3)} {f1(m-9)} {f1(cx+5)} {f1(m-18)} {f1(cx+15)} {f1(m-18)}A18 18 0 0 1 {f1(cx+15)} {f1(m+18)}C{f1(cx+5)} {f1(m+18)} {f1(cx+3)} {f1(m+9)} {f1(cx)} {f1(m+9)}V{f1(Y+H)}'
    s.rect(cx-12,Y,dw+12,H,pale(),r=9); s.raw('<g transform="translate(3 1)">'); s.path(f'M{f1(cx)} {f1(Y+1)}'+joint.replace(f'V{f1(Y+H)}',f'V{f1(Y+H-3)}'),stroke='#b0a3ec',sw=6,cap='butt'); s.raw('</g>')
    s.path(f'M{f1(x+9)} {f1(Y)}H{f1(cx)}{joint}H{f1(x+9)}a9 9 0 0 1 -9 -9V{f1(Y+9)}a9 9 0 0 1 9 -9Z',pale()); s.path(f'M{f1(cx)} {f1(Y)}{joint}',stroke='#6f60bd',sw=4,cap='butt')
    signs(x,Y,dw-2,H,'+-x='); signs(cx+2,Y,dw-2,H,'x=+-')
def stack(x,y,w,h):
    s.rect(x+3,y+5,w,h,'#110a2c',r=6); s.rect(x,y,w,h,MEM,r=6); s.rect(x+5,y+6,w-10,5,'#9384dc',r=2.5); s.rect(x+5,y+16,w-10,4,'#5a4a9c',r=2)
def gpu(cx,bot,kind):
    """GPU seen from above. Pale tiles: chips. Dark blocks: memory stacks, drawn wider when one stack holds more."""
    face,shade,deep,edge=FAM[kind]; two=kind[0]=='B'; w,h=SIZE(kind); x0,y0=cx-w/2,bot-h; n=10 if two else 8
    for j in range(n): X=x0+34+j*(w-68-20)/(n-1); s.rect(X,y0-10,20,22,'#f3d27a',r=4); s.rect(X+12,y0-10,8,22,'#d9a83c',r=3)
    s.rect(x0+9,y0+12,w,h,edge,r=28); s.rect(x0,y0,w,h,face,r=28)
    s.path(f'M{f1(x0+w)} {f1(y0+h*.4)}V{f1(bot-28)}a28 28 0 0 1 -28 28H{f1(x0+28)}a28 28 0 0 1 -22 -11C{f1(x0+w*.4)} {f1(bot+2)} {f1(x0+w*.93)} {f1(bot-h*.12)} {f1(x0+w)} {f1(y0+h*.4)}Z',shade)
    s.rect(x0+18,y0+18,w-36,h-36,deep,r=17); s.path(f'M{f1(x0+21)} {f1(bot-40)}V{f1(y0+35)}a14 14 0 0 1 14 -14H{f1(x0+w-40)}',stroke=edge,sw=6)
    s.path(f'M{f1(x0+9)} {f1(y0+h*.42)}V{f1(y0+30)}a21 21 0 0 1 21 -21H{f1(x0+w*.24)}',stroke=lighten(face,.6),sw=6)
    gbs={'H100':16,'H200':24,'B200':24,'B300':36}[kind]; mw=gbs*1.44; rows=4 if two else 3; mh=46; gap=8; H=rows*mh+(rows-1)*gap; Y=y0+(h-H)/2-1
    dw=101 if two else 128; D=2*dw if two else dw; chips(cx,Y,dw,H,two)
    for side in (-1,1):
        for r in range(rows):
            X=cx+side*(D/2+10)-(mw if side<0 else 0)
            if kind=='H100' and side>0 and r==2: s.rect(X+1,Y+r*(mh+gap)+1,mw-2,mh-2,'#8f7be4',r=6,stroke='#cfc3ff',sw=3); continue      # the spare, empty place on an 80 GB board
            stack(X,Y+r*(mh+gap),mw,mh)
def plate(cx,bot,name,gb):
    w=228; T=bot-PH; s.rect(cx-w/2+8,T+10,w,PH,NIGHT,r=16,opacity=.35); s.rect(cx-w/2,T,w,PH,'#cf8a0e',r=16); s.rect(cx-w/2,T,w,PH-8,'#ffcf4a',r=16); s.rect(cx-w/2+8,T+8,w-16,PH-24,'#fff6d9',r=10); s.path(f'M{cx-w/2+5} {T+40}V{T+16}a11 11 0 0 1 11 -11H{cx-w/2+60}',stroke='#fff0b8',sw=4)
    s.label(cx,T+36,name,size=57,weight=900,color=INK); s.label(cx,T+79,f'{gb} GB',size=39,color='#5a1f8a')
TOP={k:BASE-gb*K for _,k,gb in EX}
for cx,kind,gb in EX:                                # soft lights first, so that none washes over a neighbour
    w,h=SIZE(kind); s.ellipse(cx,TOP[kind]-6-PH+16-h/2,w*.80,h*.90,soft({'B300':'#ff9ad0'}.get(kind,'#ffe3fb'),.62))
for cx,kind,gb in EX:
    pile(cx,gb,GPU_COL[kind]); gpu(cx,TOP[kind]-6-PH+16,kind); plate(cx,TOP[kind]-6,kind,gb)

# ------------------------------------------------------------------ labels in Chip's own colour
MINT,MD=c.b,'#0f8a74'
hx=530; hy=TOP['H200']-6-PH+16-107
s.path(f'M{hx} 270V{f1(hy)}',stroke=INK,sw=15); s.path(f'M{hx} 270V{f1(hy)}',stroke=MINT,sw=8); s.circle(hx,hy,15,INK); s.circle(hx,hy,10.5,MINT); s.tag(hx,254,'chip',fill=MINT,size=44)
s.tag(1346,512,'memory',fill=MINT,size=44)

# ------------------------------------------------------------------ Chip the guide
CX,CY,CS=1130,700,226
s.chip(CX,CY,CS,pose='point',mood='joy',color=MINT,shoes=c.d,hat='headset')
with s.at(CX,CY,CS/200): s.rect(-126,-36,33,64,'#ffc22e',r=14); s.path('M-118 -8V-16a10 10 0 0 1 10 -10',stroke='#ffe9a8',sw=6); s.rect(93,-36,33,64,'#e39a0c',r=14)
L_,R_=s.hands(CX,CY,CS,'point')
with s.at(L_[0]-5,L_[1]+2,.95,6):
    s.path('M-22 34V16a16 16 0 0 1 16 -16H6a16 16 0 0 1 16 16V34',stroke='#7a3fd0',sw=9); s.rect(-46+5,28+7,92,62,NIGHT,r=13,opacity=.4); s.rect(-46,28,92,62,'#ff6b6b',r=13); inside_=s.clip('<rect x="-46" y="28" width="92" height="62" rx="13"/>')
    s.raw(f'<g clip-path="{inside_}">'); s.path('M46 28V90H-30C10 86 34 66 40 28Z','#d8475a'); s.rect(-46,47,92,6,'#b8324a'); s.raw('</g>'); s.rect(-8,42,16,17,'#ffc22e',r=4); s.path('M-37 44V41a6 6 0 0 1 6 -6H-14',stroke='#ffb9b0',sw=5); star4(0,73,12,'#fff6d9')
s.glove(*L_,CS)
ux,uy=.50,-.866; s.line(R_[0]-46*ux,R_[1]-46*uy,R_[0]+124*ux,R_[1]+124*uy,'#8a4b12',14); s.line(R_[0]-46*ux-2,R_[1]-46*uy-1,R_[0]+124*ux-2,R_[1]+124*uy-1,'#ffc56a',8); s.circle(R_[0]+126*ux,R_[1]+126*uy,12,c.d); s.circle(R_[0]+126*ux-3,R_[1]+126*uy-4,4,'#ffd0d0'); s.glove(*R_,CS)

# ------------------------------------------------------------------ visitors
warm=lambda skin,k=.24: mix(skin,'#8a2336',k)              # skin shadows lean to red, so that faces stay lively
def inside(shape,*draw):
    """draw paths (d, colour, opacity) clipped to a shape, so that shading never leaves it"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d,q,o in draw: s.path(d,q,opacity=o)
    s.raw('</g>')
DARK='M20 -120C56 -70 58 20 16 80V160H140V-120Z'          # everything to the right of a soft curve
TORSO='M-118 300C-124 140 -98 98 -34 82H34C98 98 124 140 118 300Z'
def body(top,skin,pack=None,hood=False,stripes=None):
    td,sd=darken(top,.28),warm(skin); s.path(TORSO,top)
    if stripes: inside(TORSO,*[(f'M-130 {y}H130V{y+13}H-130Z',stripes,None) for y in (112,140,168)])
    inside(TORSO,('M34 60C64 100 80 200 62 300H140V60Z',td,.85))
    s.path('M-23 30H23V82Q0 102 -23 82Z',sd)
    if hood: s.path('M-60 92C-54 72 -30 76 0 80S54 72 60 92C64 128 30 146 0 146S-64 128 -60 92Z',darken(top,.16)); s.path('M-34 92Q0 110 34 92',stroke=lighten(top,.25),sw=7)
    if pack: s.path('M-60 108V90M60 108V90',stroke=darken(pack,.35),sw=16); s.rect(-70,104,140,200,pack,r=34); inside('<rect x="-70" y="104" width="140" height="200" rx="34"/>',('M34 100Q52 200 32 300H80V100Z',darken(pack,.25),None)); s.rect(-46,164,92,90,lighten(pack,.25),r=16); s.line(-28,182,28,182,darken(pack,.3),6); s.path('M-16 104V92Q0 76 16 92V104',stroke=darken(pack,.35),sw=8)
SHORT='M-60 2C-66 -82 66 -82 60 2C56 28 46 40 30 42C14 47 -14 47 -30 42C-46 40 -56 28 -60 2Z'
BOB='M-61 4C-68 -84 68 -84 61 4C64 34 68 52 64 64C34 74 -34 74 -64 64C-68 52 -64 34 -61 4Z'
def back(x,y,k,hair,skin,top,style='short',flip=False,band='#ffc22e',**kw):
    """a visitor seen from behind"""
    hd,hl,sd=darken(hair,.36),lighten(hair,.32),warm(skin)
    with s.at(x,y,k,0,flip):
        body(top,skin,**kw)
        if style=='puffs':
            for sx in (-1,1):
                s.circle(sx*64,-50,38,hair); s.path(f'M{sx*64-23} -54a26 26 0 0 1 20 -20',stroke=hl,sw=7)
                if sx>0: inside('<circle cx="64" cy="-50" r="38"/>',('M70 -100C92 -70 92 -30 66 0H120V-100Z',hd,None))
                s.circle(sx*47,-44,11,band)
        if style!='afro': s.circle(-57,10,13,skin); s.circle(57,10,13,sd)
        s.path('M-54 -4C-54 44 -30 58 0 58S54 44 54 -4Z',sd)
        if style=='bald':
            H='M-57 0C-62 -84 62 -84 57 0C54 40 30 56 0 56S-54 40 -57 0Z'; s.path(H,skin); inside(H,(DARK,sd,.6))
            F='M-60 -4C-62 40 -40 56 0 58S62 40 60 -4C50 20 28 28 0 28S-50 20 -60 -4Z'; s.path(F,hair); inside(F,(DARK,hd,.8)); s.path('M-34 -38a40 40 0 0 1 24 -19',stroke=lighten(skin,.45),sw=8); return
        if style=='afro':
            U=[(0,-14,72)]+[(66*math.cos(math.radians(q)),-14+64*math.sin(math.radians(q)),30) for q in range(-205,35,24)]; sh=''.join(f'<circle cx="{f1(a)}" cy="{f1(b)}" r="{r}"/>' for a,b,r in U)
            s.raw(f'<g fill="{hair}">{sh}</g>'); inside(sh,('M30 -130C76 -70 76 30 22 80H150V-130Z',hd,None)); s.path('M-58 -44a62 62 0 0 1 32 -34M-30 -4a30 30 0 0 1 16 -20',stroke=hl,sw=8); return
        H=BOB if style=='bob' else SHORT; s.path(H,hair); inside(H,(DARK,hd,None))
        if style=='bob': s.path('M-34 26Q-38 48 -34 66M-6 30Q-8 50 -4 70',stroke=hd,sw=5,opacity=.6)
        if style=='puffs': s.line(0,-60,0,43,mix(skin,hair,.35),4)
        if style=='cap':
            C='M-63 2C-68 -90 68 -90 63 2Q0 -10 -63 2Z'; s.path(C,band); inside(C,(DARK,darken(band,.25),None)); s.path('M-23 -5C-23 -36 23 -36 23 -5Z',hair); s.path('M-30 -4Q0 -10 30 -4',stroke=darken(band,.25),sw=10); s.path('M-20 -62Q-42 -40 -45 -2M20 -62Q42 -40 45 -2',stroke=darken(band,.22),sw=4); s.ellipse(0,-66,9,5,darken(band,.25))
        if style=='beanie':
            C='M-64 -4C-68 -92 68 -92 64 -4Z'; s.path(C,band); inside(C,(DARK,darken(band,.25),None))
            for a in (-36,-12,12,36): s.path(f'M{a*.55} -66Q{a} -44 {a*1.15} -20',stroke=darken(band,.16),sw=4)
            s.rect(-70,-20,140,30,lighten(band,.38),r=13); s.circle(0,-80,19,'#ffffff'); s.path('M6 -62a19 19 0 0 0 12 -22',stroke='#d9d3ee',sw=6); s.path('M-44 -38a46 46 0 0 1 20 -24',stroke=lighten(band,.5),sw=8)
        else: s.path('M-42 -24a46 46 0 0 1 22 -28',stroke=hl if style!='cap' else lighten(band,.45),sw=8)
def side(x,y,k,hair,skin,top,flip=False,band='#ff7ab8',tilt=-13,style='pony',specs=False,**kw):
    """a visitor turned sideways (looks right, or left when flipped), head tipped up toward the guide"""
    hd,hl,sd=darken(hair,.30),lighten(hair,.38),warm(skin,.22)
    with s.at(x,y,k,0,flip):
        body(top,skin,**kw)
        with s.at(0,4,1,tilt):
            if style=='pony': T='M-50 -36C-94 -44 -108 8 -94 66C-90 88 -80 104 -66 112C-62 72 -52 40 -40 14Z'; s.path(T,hair); inside(T,('M-60 -10C-74 40 -86 70 -92 84L-60 120H-30V-10Z',hd,None))
            else: T='M-44 -44C-78 -10 -76 60 -84 124C-60 140 -30 138 -14 126C-22 84 -22 50 -8 8Z'; s.path(T,hair); inside(T,('M-46 20C-44 70 -48 110 -54 150H10V20Z',hd,None))
            F='M18 -58C40 -50 49 -32 49 -15C53 -8 60 -1 60 5C60 10 54 11 52 12C56 15 56 19 52 22C55 26 54 30 50 32C51 45 43 54 28 56C4 60 -24 50 -36 30L-30 -40Z'
            s.path(F,skin); inside(F,('M60 26C44 48 10 50 -40 12V70H60Z',sd,.75))
            s.path('M45 -34C38 -78 -42 -84 -58 -34C-66 0 -54 34 -30 46C-32 28 -24 18 -12 8C2 8 8 -4 7 -20C22 -25 36 -30 45 -34Z',hair); s.path('M-46 -36a44 44 0 0 1 30 -26',stroke=hl,sw=8); s.circle(-4,7,12,skin); s.path('M-8 9a6 6 0 0 1 8 -7',stroke=sd,sw=4)
            if style=='pony': s.rect(-65,-34,20,20,band,r=8)
            if specs: s.circle(31,-3,15,'#ffffff',opacity=.45)
            s.ellipse(32,-3,4.8,8.5,NIGHT); s.circle(30.5,-6,2,'#ffffff'); s.path('M24 -18q8 -6 16 -3',stroke=hd,sw=5); s.ellipse(24,17,9,6,'#ff8fa8',opacity=.8); s.path('M50 24Q42 32 33 27',stroke='#a23b45',sw=5)
            if specs: s.circle(31,-3,15,'none',stroke='#1a0b4f',sw=4.5); s.line(16,-3,-2,3,'#1a0b4f',4.5)
def raised(x,y,rot,skin,size=1):
    """an open right hand seen from behind, raised to ask a question"""
    sd=warm(skin,.22)
    with s.at(x,y,size,rot):
        for q,l in ((-17,31),(-5,37),(7,35),(20,27)): e=math.radians(q); s.line(q*.62,-8,q*.62+math.sin(e)*l,-8-math.cos(e)*l,skin,10.5)
        s.line(-10,8,-27,-7,skin,11.5); s.rect(-17,-15,34,38,skin,r=13)
        s.path('M-5 -11V-5M3 -11V-5M10 -9V-4',stroke=sd,sw=3)

back(28,912,1.08,'#a9a6ba','#f1c19b','#3a6ff0','bald')
back(200,946,.88,'#3a1d12','#c68642','#ff8a3d','beanie',band='#2fd6b5',hood=True)
back(372,902,.95,'#2a1838','#8d5a3b','#ff6b6b','puffs',pack='#ffc22e',band='#ff6b6b')
s.path('M600 1004C622 986 632 962 636 940',stroke='#dfe4ff',sw=38); s.path('M636 946L641 906',stroke='#e0a47c',sw=23); raised(643,889,9,'#e0a47c',1.0)
back(546,938,.90,'#2a1a14','#e0a47c','#ffffff','cap',band='#ff5a7a',stripes='#5b7bff')
side(750,896,.98,'#f0a83a','#f1c19b','#5b7bff',band='#ff7ab8',pack='#ff6b6b')
back(914,954,.88,'#22142c','#5c3a26','#ffb13d','afro',hood=True)
side(1300,926,.95,'#c04a2c','#f1c19b','#1fa8c9',flip=True,style='long',specs=True)
# the visitor who takes a photo of the biggest one
px,py=1519,752
def limb(x0,y0,w0,x1,y1,w1,col):
    """a tapered arm segment with round ends"""
    q=math.atan2(y1-y0,x1-x0)+math.pi/2; a,b=math.cos(q),math.sin(q)
    s.poly([(x0+a*w0/2,y0+b*w0/2),(x1+a*w1/2,y1+b*w1/2),(x1-a*w1/2,y1-b*w1/2),(x0-a*w0/2,y0-b*w0/2)],col); s.circle(x0,y0,w0/2,col); s.circle(x1,y1,w1/2,col)
for sx,q,z in ((-1,'#8d5a3b','#8a5cf6'),(1,warm('#8d5a3b',.18),'#6a3fd6')):
    limb(px+sx*112,py+176,34,px+sx*74,py+50,25,q); limb(px+sx*84,1020,64,px+sx*110,py+184,50,z); s.line(px+sx*110-24,py+168,px+sx*110+22,py+160,lighten(z,.35),7)
s.rect(px-74+6,py-48+9,148,96,NIGHT,r=16,opacity=.3); s.rect(px-74,py-48,148,96,'#1d1238',r=16); s.rect(px-70,py-44,140,5,'#4b3f86',r=2.5)
cp=s.clip(f'<rect x="{px-64}" y="{py-38}" width="128" height="76" rx="7"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(px-64,py-38,128,76,s.grad('#4c24cf','#ff9ad0')); s.rect(px-20,py+14,40,30,'#1d1238'); s.rect(px-35,py-29,70,46,'#ff5a36',r=8); s.rect(px-30,py-24,60,36,'#b02a10',r=5); s.rect(px-16,py-21,15,30,'#f4f0ff',r=3); s.rect(px+1,py-21,15,30,'#f4f0ff',r=3); [s.rect(px+a,py-21+b*7.8,8,6.4,MEM,r=1.6) for a in (-27,19) for b in range(4)]; s.raw('</g>')
for sx,q in ((-1,'#8d5a3b'),(1,warm('#8d5a3b',.18))):
    for j in range(3): s.rect(px-90 if sx<0 else px+62,py-10+j*16,28,14.5,q,r=7)
    s.path(f'M{px+sx*82} {py+40}L{px+sx*62} {py+46}',stroke=q,sw=19)
back(1523,914,1.0,'#2a1838','#8d5a3b','#8a5cf6','bob')
s.save('/home/user/sky-book/art/primer-four.svg')
