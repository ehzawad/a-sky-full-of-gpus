import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# Dusk on the fairground. The sign asks for the next word, the prize wheel holds the words (slice = chance, drawn to scale:
# hot 76, cooling 11, warm 4, on 4, all the rest 5 percent). Chip cuts the hair-thin rest away BEFORE the spin.
# On the left the merry-go-round shows writing without luck: the same words, again and again.
s=Scene('chicago-holtzman-1','orchid',title='A prize wheel of words',
  desc='A fairground at dusk. A sign reads: I ate the pizza while it was still, then an empty box. Below it stands a giant prize wheel whose slices are words: hot fills three quarters, cooling, warm and on are small, and a bundle of hair-thin slivers holds the odd words. High on a ladder, Chip cuts the slivers off with huge scissors and they curl down into a bin marked odd words. On the left a merry-go-round turns with the word again on every horse.')
c=s.c; INK=c.ink; R=random.Random(11)
rad=math.radians; cos=lambda a: math.cos(rad(a)); sin=lambda a: math.sin(rad(a))
def P(x,y,r,a): return x+r*cos(a), y+r*sin(a)                       # angle clockwise from the right
AMBER,CYAN,GREEN,PINK,CREAM,GOLD,GOLDD='#ffb52e','#27c7e8','#6be08a','#ff4f9a','#fff4dc','#ffcf5a','#d98a1a'
DEEP='#260a38'
def inside(shape,*draw):
    """draw (path, colour[, opacity]) clipped to a shape"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d in draw: s.path(d[0],d[1],opacity=d[2] if len(d)>2 else None)
    s.raw('</g>')
def star4(x,y,z,col,op=None):
    e=z*.28; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)
def arc(cx,cy,rx,ry,up):
    """front edge of a round thing: up=True bends over the top (above the eye), False bends below"""
    return f'M{f1(cx-rx)} {f1(cy)}A{f1(rx)} {f1(ry)} 0 0 {1 if up else 0} {f1(cx+rx)} {f1(cy)}'
def ey(cx,cy,rx,ry,up,x): q=ry*math.sqrt(max(0,1-((x-cx)/rx)**2)); return cy-q if up else cy+q

CX,CY,RF,RR=825,572,352,402            # the prize wheel: centre, slices, outer ring

# ================================================================== sky
s.rect(-2,-2,1604,800,s.grad('#3a1072','#6d1c9c','#a934b8','#e561c4','#ff9fcb','#ffc9b0'))
for r,o in ((760,.10),(640,.12),(530,.16)): s.circle(CX,CY-20,r,'#ff9be6',opacity=o)
for x0,a,w in ((1590,-128,7),(-20,-52,6)):                       # searchlights
    p,q=P(x0,800,1300,a-w/2),P(x0,800,1300,a+w/2); s.poly([(x0-10,800),p,q,(x0+10,800)],'#ffe9ff',opacity=.13)
for x,y,z in ((962,40,9),(1010,190,6),(1072,120,11),(18,176,7),(340,196,8),(392,170,5),(46,214,5),(560,176,6),(700,160,5),(1386,36,8),(1330,70,5),(1576,112,8),(1560,250,6),(1588,300,5)): star4(x,y,z,'#fff3c4')
def bulbs(x0,y0,x1,y1,sag,n,seed=0,r=11):
    f=lambda t:(x0+(x1-x0)*t,y0+(y1-y0)*t+sag*4*t*(1-t)); s.path('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in (f(i/28) for i in range(29))),stroke=DEEP,sw=4.5)
    for i in range(n):
        a,b=f((i+.5)/n); q=['#ffe14d','#ff7ab8','#5fe3ff','#ffffff','#8df0a4'][(i+seed)%5]
        s.circle(a,b+r+7,r*2.1,q,opacity=.24); s.rect(a-r*.5,b-1,r,r*.9,DEEP,r=3); s.ellipse(a,b+r+8,r,r*1.28,q); s.ellipse(a-r*.36,b+r+3,r*.27,r*.45,'#ffffff',opacity=.85)

# ================================================================== far side of the fair: Ferris wheel and domes
def ferris(x,y,r,q,l,n=14,off=4):
    s.path(f'M{x} {y}L{x-r*.62} 800M{x} {y}L{x+r*.62} 800',stroke=q,sw=17); d=''
    for k in range(n): a=360*k/n+off; p=P(x,y,r,a); d+=f'M{f1(x)} {f1(y)}L{f1(p[0])} {f1(p[1])}'
    s.path(d,stroke=q,sw=5); s.circle(x,y,r,'none',stroke=q,sw=12); s.circle(x,y,r*.80,'none',stroke=q,sw=6)
    for k in range(n*3): p=P(x,y,r,120*k/n+off); s.circle(p[0],p[1],3.8,l)
    for k in range(n):
        gx,gy=P(x,y,r,360*k/n+off); g=mix(['#ff86c2','#ffc56a','#8ee6f7'][k%3],'#b74bc4',.22); s.path(f'M{f1(gx-21)} {f1(gy+10)}h42v10a21 16 0 0 1 -42 0Z',g); s.path(f'M{f1(gx-24)} {f1(gy+9)}a24 19 0 0 1 48 0Z',lighten(g,.35)); s.circle(gx,gy-8,5,q)
    s.circle(x,y,24,q); s.circle(x,y,11,l)
ferris(1592,556,246,'#a63bb6','#ffe9a8')
def dome(x,y,w,h,q,lit='#ffe39a'):
    dk=darken(q,.13); s.rect(x-w/2,y-h*.46,w,h*.46,q); s.rect(x+w*.28,y-h*.46,w*.22,h*.46,dk); s.rect(x-w*.27,y-h*.6,w*.54,h*.15,q); s.path(f'M{f1(x-w*.27)} {f1(y-h*.6)}A{f1(w*.27)} {f1(h*.32)} 0 0 1 {f1(x+w*.27)} {f1(y-h*.6)}Z',lighten(q,.12)); s.path(f'M{f1(x+w*.06)} {f1(y-h*.915)}A{f1(w*.27)} {f1(h*.32)} 0 0 1 {f1(x+w*.27)} {f1(y-h*.6)}H{f1(x+w*.12)}Z',dk)
    s.rect(x-2.5,y-h*1.06,5,h*.16,q); s.poly([(x+2,y-h*1.06),(x+26,y-h*1.02),(x+2,y-h*.98)],PINK)
    for k in range(9): a=math.pi*k/8; s.circle(x-w*.27*math.cos(a),y-h*.6-h*.32*math.sin(a),3.4,lit)
    n=int(w/20)
    for k in range(n+1): s.circle(x-w/2+k*w/n,y-h*.46,3.2,lit)
    n=int(w/30); u=w/n
    for k in range(n): s.path(f'M{f1(x-w/2+u*(k+.28))} {f1(y)}v{f1(-h*.22)}a{f1(u*.22)} {f1(u*.22)} 0 0 1 {f1(u*.44)} 0v{f1(h*.22)}Z',mix(lit,q,.12))
dome(1262,792,210,186,'#c45fc9'); dome(1502,796,230,206,'#cf6fcb')

# ================================================================== ground
s.path('M-4 772C300 756 560 760 800 764S1330 756 1604 770V1004H-4Z',s.grad('#c750c0','#a63bb0','#8c2c9c'))
s.path('M-4 772C300 756 560 760 800 764S1330 756 1604 770',stroke='#f08bd6',sw=6)
for x,y,rx,ry,o in ((CX,956,640,84,.20),(CX,972,420,54,.22),(1400,972,250,40,.2)): s.ellipse(x,y,rx,ry,'#ffc2ea',opacity=o)

# ================================================================== merry-go-round
MX,MRX=172,286; TOPY,BOTY=350,694
def horse(x,y,k,body='#fff6e6',mane='#ff5fa8',cloth='#5b2bb0',word='again',top=-230,bot=190,haze=0):
    H=lambda q: mix(q,'#9c3aae',haze) if haze else q
    dk=H(mix(body,'#b06aa8',.42)); md=H(darken(mane,.28)); hoof=H('#ffb52e'); gold=H(GOLD); gd=H(GOLDD); body=H(body); mane=H(mane); cl=H(cloth)
    with s.at(x,y,k):
        s.path('M34 22Q62 24 74 12L92 38',stroke=dk,sw=13); s.path('M88 32L98 46',stroke=gd,sw=15,cap='butt')
        s.path('M-44 16Q-62 44 -88 46L-104 70',stroke=dk,sw=14); s.path('M-100 64L-110 78',stroke=gd,sw=15,cap='butt')
        s.rect(-9,top,18,bot-top,gold); s.rect(2,top,7,bot-top,gd)
        s.path('M-58 -20C-84 -44 -112 -26 -112 6C-112 34 -96 40 -104 66C-82 60 -72 38 -78 16C-82 0 -72 -8 -56 -4Z',mane); s.path('M-64 -16C-84 -26 -98 -10 -96 12C-95 30 -90 36 -92 50',stroke=md,sw=5)
        B='M-62 -4C-66 -32 -44 -42 -22 -38C-4 -34 10 -36 22 -44C38 -56 46 -80 60 -98C68 -108 82 -110 92 -100C102 -90 116 -80 126 -70C134 -61 130 -47 118 -47C106 -48 98 -54 88 -56C80 -40 74 -22 68 -4C62 16 46 32 24 36C2 38 -18 32 -36 34C-54 34 -60 14 -62 -4Z'
        s.path(B,body); inside(B,('M-70 12C-30 26 30 26 62 -18L92 -60L120 -52V60H-70Z',dk))
        s.path('M44 20Q74 34 84 52L58 74',stroke=body,sw=15); s.path('M64 68L48 82',stroke=hoof,sw=17,cap='butt')
        s.path('M-40 18Q-48 50 -70 62L-80 92',stroke=body,sw=16); s.path('M-78 84L-85 102',stroke=hoof,sw=17,cap='butt')
        s.path('M70 -100L72 -124L86 -104Z',body); s.path('M75 -104L76 -117L82 -105Z',H('#ff9fb8'))
        s.path('M70 -108C54 -116 42 -100 44 -88C30 -88 24 -74 28 -64C14 -62 8 -50 14 -40C10 -34 14 -28 22 -32C38 -40 50 -62 62 -84C68 -92 74 -98 78 -100C82 -108 76 -112 70 -108Z',mane); s.path('M60 -100C52 -96 50 -86 54 -80M44 -78C36 -74 34 -66 38 -60M28 -54C22 -50 20 -44 24 -40',stroke=md,sw=4)
        s.path('M80 -104C92 -108 100 -98 98 -88C92 -94 86 -96 78 -96Z',mane)
        s.path('M98 -94Q96 -72 88 -57M90 -76L122 -56',stroke=cl,sw=5); s.circle(94,-74,5,gold)
        s.ellipse(101,-80,5,6.5,NIGHT); s.circle(99.5,-82.5,2,'#ffffff'); s.circle(121,-63,2.6,mix(dk,NIGHT,.4)); s.path('M110 -50q8 2 13 -3',stroke=mix(dk,NIGHT,.4),sw=3)
        s.path('M30 -46C52 -34 60 -14 56 10',stroke=cl,sw=8)
        for a,b in ((40,-37),(51,-22),(57,-4)): s.circle(a,b,4,gold)
        s.path('M-56 -40C-36 -46 14 -44 28 -42L36 22C14 30 -40 30 -60 22Z',cl); s.path('M-60 22C-40 30 14 30 36 22',stroke=gold,sw=7); s.path('M-54 -34C-36 -40 10 -38 26 -36',stroke=lighten(cl,.35),sw=4)
        s.path('M-32 -44C-34 -58 -20 -56 -12 -50C-4 -46 6 -48 12 -58C20 -56 22 -46 18 -42Z',H('#e8486b')); s.path('M-30 -46C-10 -40 8 -42 18 -44',stroke=H('#a52f55'),sw=4)
        if word=='~': s.path('M-44 -4q8 -14 16 0t16 0t16 0t16 0',stroke=H('#ffffff'),sw=7)
        else: s.label(-12,-6,word,size=34,color='#ffffff',weight=800)
s.ellipse(MX,BOTY+80,MRX+40,46,'#5a1a6b',opacity=.4)
s.path(arc(MX,BOTY+58,MRX+16,46,False)+f'V{BOTY+30}H{MX-MRX-16}Z','#7a2489')
s.ellipse(MX,TOPY,MRX,28,'#5a1a6b')                                             # underside of the roof
s.rect(MX-74,TOPY+8,148,BOTY-TOPY,'#8b2f98'); s.rect(MX+30,TOPY+8,44,BOTY-TOPY,'#6f2182')
for k in range(3):                                                             # mirrors on the middle drum
    x=MX-60+k*42; s.path(f'M{x} {BOTY-40}V{TOPY+70}a18 22 0 0 1 36 0V{BOTY-40}Z',GOLD if k<2 else GOLDD); s.path(f'M{x+5} {BOTY-46}V{TOPY+72}a13 17 0 0 1 26 0V{BOTY-46}Z','#e79be0' if k<2 else '#b965c0'); s.path(f'M{x+10} {BOTY-90}L{x+24} {BOTY-150}',stroke='#ffe6fb',sw=5)
s.ellipse(MX,BOTY,MRX,46,'#f7a9dc'); s.ellipse(MX,BOTY-5,MRX-16,38,'#e070c4')     # turning floor
horse(38,520,.66,word='~',top=-250,bot=235,haze=.42)
horse(232,562,.66,word='~',top=-310,bot=175,haze=.42)
horse(318,470,.98,top=-126,bot=222); horse(114,572,.98,top=-232,bot=140)
s.path(arc(MX,BOTY,MRX,46,False)+f'V{BOTY+46}A{MRX} 46 0 0 1 {MX-MRX} {BOTY+46}Z',s.grad('#ffcf5a','#ff9f43'))
s.path(arc(MX,BOTY+46,MRX,46,False),stroke='#c9632a',sw=7); s.path(arc(MX,BOTY,MRX,46,False),stroke='#fff0b0',sw=6)
for k in range(12):                                                            # chevrons show which way it turns
    x=MX-250+k*46; y=ey(MX,BOTY,MRX,46,False,x)+23; y2=ey(MX,BOTY,MRX,46,False,x+12)+23; s.path(f'M{f1(x-6)} {f1(y-12)}L{f1(x+7)} {f1(y2)}L{f1(x-6)} {f1(y+12)}',stroke='#8a1fa8',sw=8)
A,B_=(MX,174),TOPY-68; n=12                                                    # roof: striped cone, crown with the ride's name, scallops
xs=[MX-MRX*math.cos(math.pi*k/n) for k in range(n+1)]
for k in range(n):
    x0,x1=xs[k],xs[k+1]; y0,y1=ey(MX,B_,MRX,30,True,x0),ey(MX,B_,MRX,30,True,x1); q=darken('#ff6fb1' if k%2 else CREAM,0 if k<n*.6 else (k-n*.6)*.07)
    s.path(f'M{A[0]} {A[1]}Q{f1(MX+(x0-MX)*.42)} {f1(A[1]+(y0-A[1])*.72)} {f1(x0)} {f1(y0)}L{f1(x1)} {f1(y1)}Q{f1(MX+(x1-MX)*.42)} {f1(A[1]+(y1-A[1])*.72)} {A[0]} {A[1]}Z',q)
s.path(f'{arc(MX,TOPY,MRX,28,True)}L{MX+MRX} {B_}A{MRX} 30 0 0 0 {MX-MRX} {B_}Z',s.grad('#fff8e6','#ffe3c4',angle=0)); s.path(arc(MX,B_,MRX,30,True),stroke=GOLD,sw=9)
for k in range(15):
    x0,x1=MX-MRX*math.cos(math.pi*k/15),MX-MRX*math.cos(math.pi*(k+1)/15); y0,y1=ey(MX,TOPY,MRX,28,True,x0),ey(MX,TOPY,MRX,28,True,x1)
    s.path(f'M{f1(x0)} {f1(y0-3)}L{f1(x1)} {f1(y1-3)}v8Q{f1((x0+x1)/2)} {f1((y0+y1)/2+8+min(27,(x1-x0)*.6))} {f1(x0)} {f1(y0+5)}Z',['#8a4bf0','#ff6fb1',CYAN][k%3])
s.path(arc(MX,TOPY-3,MRX,28,True),stroke=GOLD,sw=8)
s.line(MX,178,MX,160,GOLDD,8); s.circle(MX,155,9,GOLD)
s.label(MX,TOPY-61,'same words',size=52,color=INK,weight=800); star4(MX+178,TOPY-54,17,PINK); star4(MX+222,TOPY-47,10,'#8a4bf0')

# ================================================================== the prize wheel: ring and dark back board
s.line(CX,CY,CX+17,CY+19,DEEP,2*(RR+3)); s.circle(CX,CY,RR+3,AMBER); s.circle(CX,CY,RR-5,'#4a1260'); s.circle(CX,CY,RF+4,DEEP)
s.path(f'M{f1(CX+(RR-9)*cos(188))} {f1(CY+(RR-9)*sin(188))}A{RR-9} {RR-9} 0 0 1 {f1(CX+(RR-9)*cos(250))} {f1(CY+(RR-9)*sin(250))}',stroke='#9a62bc',sw=4)
for k in range(32):
    p=P(CX,CY,(RR+RF)/2,360*k/32+5.6); q='#fff3b0' if k%2 else '#ff9fd6'; s.circle(p[0],p[1],19,q,opacity=.25); s.circle(p[0],p[1],10.5,q); s.circle(p[0]-3.4,p[1]-3.6,3.2,'#ffffff')
def sector(a0,a1,r1=RF,r0=0,x=CX,y=CY):
    p,q=P(x,y,r1,a0),P(x,y,r1,a1); big=1 if a1-a0>180 else 0
    if r0==0: return f'M{f1(x)} {f1(y)}L{f1(p[0])} {f1(p[1])}A{r1} {r1} 0 {big} 1 {f1(q[0])} {f1(q[1])}Z'
    u,v=P(x,y,r0,a1),P(x,y,r0,a0); return f'M{f1(p[0])} {f1(p[1])}A{r1} {r1} 0 {big} 1 {f1(q[0])} {f1(q[1])}L{f1(u[0])} {f1(u[1])}A{r0} {r0} 0 {big} 0 {f1(v[0])} {f1(v[1])}Z'
W0=306                                                                        # the odd words start here; 1 percent = 3.6 degrees
ODD=(W0,W0+18); ON=(ODD[1],ODD[1]+14.4); WARM=(ON[1],ON[1]+14.4); COOL=(WARM[1],WARM[1]+39.6); HOT=(COOL[1],COOL[1]+273.6)
CUT=W0+7.5                                                                     # everything from here to ODD[1] has been snipped away
s.path(sector(CUT-1,ODD[1]+1),'#33104a')
for r in (120,190,260,325): s.path(f'M{f1(P(CX,CY,r,CUT)[0])} {f1(P(CX,CY,r,CUT)[1])}A{r} {r} 0 0 1 {f1(P(CX,CY,r,ODD[1])[0])} {f1(P(CX,CY,r,ODD[1])[1])}',stroke='#5b2a78',sw=4)

# ================================================================== scissors, in two halves: one blade slides behind the paper, one in front
AX=(CUT+ODD[1])/2-.6; OP=10.5; PV=P(CX,CY,RR-4,AX); RING=(-150,36,42)            # they point along this radius
def half(sg,L=250):
    st,sd,sl='#e3e9fc','#a6b0dc','#ffffff'; q,qd,ql=PINK,'#c42a72','#ffa3cc'; rx,ry,rr=RING
    with s.at(PV[0],PV[1],1,AX+180+sg*OP):
        s.raw(f'<g transform="scale(1 {-sg})">')
        s.path(f'M-6 2C-46 4 -80 {ry*.35} {rx+rr*1.12} {ry*.62}',stroke=qd,sw=31); s.circle(rx,ry+4,rr,'none',stroke=qd,sw=24)
        s.path(f'M-6 -3C-46 0 -80 {ry*.3} {rx+rr*1.12} {ry*.52}',stroke=q,sw=23); s.circle(rx,ry,rr,'none',stroke=q,sw=19); s.path(f'M{rx-rr*.92} {ry-rr*.3}A{rr} {rr} 0 0 1 {rx-rr*.2} {ry-rr*.95}',stroke=ql,sw=6)
        s.path(f'M-30 -17L30 -25C110 -30 190 -20 {L} 4L-26 14Z',st); s.path(f'M-26 14L{L} 4L40 -4L-28 0Z',sd); s.path('M34 -18C100 -22 160 -16 204 -5',stroke=sl,sw=5)
        s.raw('</g>')
    a=rad(AX+180+sg*OP); y=-sg*ry; return PV[0]+rx*math.cos(a)-y*math.sin(a),PV[1]+rx*math.sin(a)+y*math.cos(a)      # centre of the ring
RB=half(1)

# ================================================================== slices
gh=s._id('r'); s.defs.append(f'<radialGradient id="{gh}" gradientUnits="userSpaceOnUse" cx="{CX}" cy="{CY}" r="{RF}"><stop offset="0" stop-color="#ffe58a"/><stop offset=".5" stop-color="#ffc93f"/><stop offset="1" stop-color="#ffa62b"/></radialGradient>')
hot=sector(*HOT); s.path(hot,f'url(#{gh})')
def flames(base,tips,col):
    """a row of flame tongues: tips = [(x of the tip, height, half width)]"""
    x=tips[0][0]-tips[0][2]; d=f'M{f1(x)} {base+200}V{base}'
    for (tx,h,w) in tips:
        x1=x+w*1.7; d+=f'C{f1(x+w*.1)} {f1(base-h*.45)} {f1(tx-w*.55)} {f1(base-h*.5)} {f1(tx)} {f1(base-h)}C{f1(tx+w*.05)} {f1(base-h*.62)} {f1(x1-w*.02)} {f1(base-h*.5)} {f1(x1)} {f1(base-h*.08)}'; x=x1
    s.path(d+f'V{base+200}Z',col)
def steam(x,y,h,w,amp,ph,col='#fffdf0',o=.78):
    """a wisp of steam rising from (x,y), pointed at both ends"""
    L,Q=[],[]
    for i in range(33):
        t=i/32; mx=x+amp*math.sin(2*math.pi*.95*t+ph)*(.25+.75*t)-amp*math.sin(ph)*.25; my=y-h*t; hw=w*math.sin(math.pi*min(1,t*1.02))**.75*(1-.35*t); L.append((mx-hw,my)); Q.append((mx+hw,my))
    s.poly(L+Q[::-1],col,opacity=o)
cp=s.clip(f'<path d="{hot}"/>'); s.raw(f'<g clip-path="{cp}">')
flames(800,[(480,170,52),(585,120,56),(690,205,60),(800,130,58),(900,190,60),(1010,120,58),(1110,150,60)],'#ff9d2e')
flames(860,[(500,190,58),(620,150,60),(735,120,58),(840,180,62),(960,130,60),(1070,170,60)],'#ff7d33')
flames(930,[(560,190,62),(690,140,60),(800,110,60),(910,150,62),(1030,190,60)],'#ff5b45')
s.raw('</g>')
for x,y,h,w,a,p,o in ((640,506,205,17,24,.4,.62),(726,474,232,20,26,2.6,.8),(816,462,180,16,-20,.2,.62)): steam(x,y,h,w,a,p,o=o)
for x,y,z in ((556,430,11),(593,346,8),(520,560,8),(686,288,9),(770,250,7),(588,618,9)): star4(x,y,z,'#fff6cf')
cool=sector(*COOL); gc=s._id('r'); s.defs.append(f'<radialGradient id="{gc}" gradientUnits="userSpaceOnUse" cx="{CX}" cy="{CY}" r="{RF}"><stop offset="0" stop-color="#b8f3ff"/><stop offset=".6" stop-color="#4fd6f2"/><stop offset="1" stop-color="#1fb4e0"/></radialGradient>'); s.path(cool,f'url(#{gc})')
s.path(sector(*WARM),'#ff8f8a'); s.path(sector(WARM[0],WARM[1],RF,RF-34),'#ff7a7d'); s.path(sector(*ON),'#c3a1ff'); s.path(sector(ON[0],ON[1],RF,RF-34),'#ae86f7')
def flake(x,y,r,col,sw=5,rot=0):
    d=''
    for k in range(6):
        a=rot+60*k; p=P(x,y,r,a); d+=f'M{f1(x)} {f1(y)}L{f1(p[0])} {f1(p[1])}'
        for v in (-38,38): q=P(x,y,r*.58,a); u=P(q[0],q[1],r*.36,a+v); d+=f'M{f1(q[0])} {f1(q[1])}L{f1(u[0])} {f1(u[1])}'
    s.path(d,stroke=col,sw=sw)
flake(*P(CX,CY,302,4),20,'#ffffff',4.5,10); flake(*P(CX,CY,314,26),18,'#ffffff',4,0); flake(*P(CX,CY,252,24.5),13,'#ffffff',3.6,20)
N=36; SC=['#ff4f9a','#ffffff','#27c7e8','#ffe14d','#7a4ff0','#6be08a','#ff8a3d','#ffb3e0','#16a3a3','#fff3b0','#e8325c','#a9e8ff']
def scol(i): return SC[(i*5+i//4)%len(SC)]
for i in range(N):
    a0=ODD[0]+18*i/N
    if a0<CUT-.01: s.path(sector(a0,a0+18/N+.05),scol(i))
for a in (HOT[0],COOL[0],WARM[0],ON[0],ODD[0]): p,q=P(CX,CY,60,a),P(CX,CY,RF,a); s.line(*p,*q,CREAM,5)
s.path(f'M{f1(P(CX,CY,RF,CUT)[0])} {f1(P(CX,CY,RF,CUT)[1])}A{RF} {RF} 0 1 0 {f1(P(CX,CY,RF,ODD[1])[0])} {f1(P(CX,CY,RF,ODD[1])[1])}',stroke=CREAM,sw=6,cap='butt')
s.label(806,776,'hot',size=236,color=INK,weight=900)
s.label(1066,630,'cooling',size=55,color=INK,weight=800)
def radial(a,r,t,size):
    x,y=P(CX,CY,r,a)
    with s.at(x,y,1,a if cos(a)>0 else a-180): s.label(0,0,t,size=size,color=INK,weight=800)
radial((WARM[0]+WARM[1])/2-360,252,'warm',46); radial((ON[0]+ON[1])/2-360,268,'on',42)
# hub: a pizza, of course
s.circle(CX+6,CY+9,97,DEEP,opacity=.35); s.circle(CX,CY,96,INK); s.circle(CX,CY,88,'#e9a357'); s.path(f'M{f1(CX+88*cos(-40))} {f1(CY+88*sin(-40))}A88 88 0 0 1 {f1(CX+88*cos(140))} {f1(CY+88*sin(140))}A104 104 0 0 0 {f1(CX+88*cos(-40))} {f1(CY+88*sin(-40))}Z','#c97a35'); s.circle(CX,CY,72,'#e8472f')
pts=[P(CX,CY,66+(4 if k%2 else -3),k*20) for k in range(18)]; s.path('M'+f'{f1((pts[-1][0]+pts[0][0])/2)} {f1((pts[-1][1]+pts[0][1])/2)}'+''.join(f'Q{f1(a[0])} {f1(a[1])} {f1((a[0]+b[0])/2)} {f1((a[1]+b[1])/2)}' for a,b in zip(pts,pts[1:]+pts[:1]))+'Z','#ffdc5e')
for x,y,r in ((-30,-30,17),(24,-34,15),(36,16,17),(-6,8,16),(-38,24,15),(6,44,14)): s.circle(CX+x+1.5,CY+y+2.5,r,'#e0a52e'); s.circle(CX+x,CY+y,r,'#d8363c'); s.path(f'M{CX+x-r*.55} {CY+y-r*.1}a{r*.6} {r*.6} 0 0 1 {r*.5} {-r*.45}',stroke='#ff8a80',sw=3.4)
for x,y,a in ((-4,-22,20),(14,18,-50),(-24,46,70),(44,-10,100)):
    with s.at(CX+x,CY+y,1,a): s.path('M-11 0Q0 -9 11 0Q0 9 -11 0Z','#2fa35a'); s.path('M-7 0H7',stroke='#1c7a42',sw=2)

# ================================================================== stand in front of the wheel
s.ellipse(CX+10,992,300,22,'#4a1260',opacity=.5)
s.path(f'M{CX-214} 1004L{CX-178} 922A22 22 0 0 1 {CX-158} 908H{CX+158}A22 22 0 0 1 {CX+178} 922L{CX+214} 1004Z','#7a2fd0'); s.path(f'M{CX+90} 908H{CX+158}A22 22 0 0 1 {CX+178} 922L{CX+214} 1004H{CX+110}Z','#5b1fa6'); s.path(f'M{CX-164} 916H{CX+160}',stroke='#b98bff',sw=8)
for k in range(5): x=CX-116+k*58; s.prop('star',x,960,44)

# ================================================================== the sign with the gap to fill, and the pointer under it
SX0,SX1,SY0,SY1=30,CX+100,22,130
for x in (120,CX-6): s.rect(x-6,-10,12,40,DEEP)
s.rect(SX0+10,SY0+14,SX1-SX0,SY1-SY0,DEEP,r=26,opacity=.55); s.rect(SX0,SY0+6,SX1-SX0,SY1-SY0,'#c9357a',r=26); s.rect(SX0,SY0,SX1-SX0,SY1-SY0,PINK,r=26); s.rect(SX0+17,SY0+17,SX1-SX0-34,SY1-SY0-34,CREAM,r=12)
s.path(f'M{SX0+8} {SY0+44}V{SY0+28}a20 20 0 0 1 20 -20h60',stroke='#ffb3d6',sw=5)
m=34
for k in range(m): x=SX0+26+k*(SX1-SX0-52)/(m-1); s.circle(x,SY0+8.5,5.2,'#fff3b0'); s.circle(x,SY1-8.5,5.2,'#fff3b0' if k%2 else '#ffffff')
s.label(SX0+34,(SY0+SY1)/2+1,'I ate the pizza while it was still',size=47,color=INK,weight=800,anchor='start')
s.rect(CX-76,SY0+20,152,SY1-SY0-40,INK,r=10); s.rect(CX-70,SY0+26,140,SY1-SY0-52,'none',r=7,stroke='#ffe14d',sw=5)
s.label(CX,(SY0+SY1)/2+1,'?',size=62,color='#ffe14d',weight=900)
s.path(f'M{CX-31+6} {SY1+10}H{CX+31+6}L{CX+6} 254Z',DEEP,opacity=.4); s.path(f'M{CX-32} {SY1-2}H{CX+32}L{CX+5} 240Q{CX} 250 {CX-5} 240Z','#ffe14d'); s.path(f'M{CX+6} {SY1-2}H{CX+32}L{CX+5} 240Q{CX+2} 246 {CX} 246Z','#f2a51f'); s.circle(CX,SY1+20,11,'#c9357a'); s.circle(CX-1,SY1+18,8,PINK); s.line(CX-5,SY1+22,CX+4,SY1+14,'#8a1f55',3)
bulbs(SX1-6,50,1330,-14,46,6,1)

# ================================================================== ladder
LW,LD,LK='#ffd294','#d18a45','#a86238'
CHX,CHY,CS,LEAN=1450,228,214,-9; K=CS/200
LX,LT,LB=1452,396,958
s.ellipse(LX+14,LB+4,170,18,'#4a1260',opacity=.5)
for sx in (-1,1): s.line(LX+sx*46,LT+20,LX+sx*78+8,LB-30,LK,13)
for j in range(3): y=LT+130+j*140; u=(y-LT)/(LB-LT); s.line(LX-46-32*u+6,y,LX+46+32*u+6,y,darken(LK,.12),9)
for j in range(6): y=LT+74+j*82; u=(y-LT)/(LB-LT); a,b=LX-62-54*u,LX+62+54*u; s.line(a,y+7,b,y+7,LD,20); s.line(a,y,b,y,LW,17)
for sx in (-1,1): s.line(LX+sx*64+3,LT+6,LX+sx*120+3,LB,LD,23); s.line(LX+sx*64-2,LT+6,LX+sx*120-2,LB,LW,16)
s.rect(LX-88,LT+4,176,24,LD,r=9); s.rect(LX-88,LT-2,176,21,LW,r=9)

# ================================================================== slivers curling down into the bin
def sliver(x,y,L,ang,col,w=10,b1=0,b2=0,curl=0):
    """a cut sliver: a long thin triangle of paper that bends as it falls; curl rolls up its thin end"""
    pts=[]; n=22
    for i in range(n+1):
        t=i/n; u=1-t; pts.append((L*(3*u*t*t*.66+3*u*u*t*.33+t**3), 3*u*u*t*b1+3*u*t*t*b2))
    if curl:
        (x0,y0),(x1,y1)=pts[-2],pts[-1]; a=math.atan2(y1-y0,x1-x0); g=1 if curl>0 else -1; q=abs(curl)
        for i in range(1,19): a+=g*rad(22); q*=.955; pts.append((pts[-1][0]+q*.38*math.cos(a),pts[-1][1]+q*.38*math.sin(a)))
    m=len(pts); A=[]; Z=[]
    for i,(px,py) in enumerate(pts):
        (xa,ya),(xb,yb)=pts[max(0,i-1)],pts[min(m-1,i+1)]; l=math.hypot(xb-xa,yb-ya) or 1; nx,ny=-(yb-ya)/l,(xb-xa)/l; h=w/2*(1-i/(m-1))+1.1
        A.append((px+nx*h,py+ny*h)); Z.append((px-nx*h,py-ny*h))
    with s.at(x,y,1,ang):
        s.poly(A+Z[::-1],col); s.poly(A[:n+1]+pts[n::-1],darken(col,.26))
BX,BT,BB,BW,BV=1262,806,968,92,76
s.ellipse(BX+12,BB+2,116,17,'#4a1260',opacity=.5); s.ellipse(BX,BT,BW,20,'#33104a')
for i in range(24):
    x=BX-74+148*(i%12)/11; L=R.uniform(84,132) if i<12 else R.uniform(62,96); f=(x-BX)/74
    sliver(x*.55+BX*.45,BT+34,L,-90+f*46+R.uniform(-9,9),SC[(i*5+1)%12],11,R.uniform(-16,16),f*34+R.uniform(-8,8),(9 if f>0 else -9)*(1 if i%3==0 else 0))
body=f'M{BX-BW} {BT}A{BW} 20 0 0 0 {BX+BW} {BT}L{BX+BV} {BB-8}A{BV} 16 0 0 1 {BX-BV} {BB-8}Z'; s.path(body,'#1fb0d6')
inside(body,(f'M{BX+34} {BT-10}H{BX+110}V{BB+20}H{BX+26}Z','#1487b4'),*[(f'M{f1(BX+BW*u-7)} {BT}h12L{f1(BX+BV*u+4)} {BB+10}h-10Z','#147fa9',.55) for u in (-.86,-.6,.62,.88)])
s.path(f'M{BX-BW} {BT}A{BW} 20 0 0 0 {BX+BW} {BT}',stroke='#8eeaff',sw=11)
s.rect(BX-70,BT+42,140,98,CREAM,r=12); s.label(BX,BT+91,'odd\nwords',size=44,color=INK,weight=800,lh=.98)
for i,(x,y,L,a,b1,b2,cu) in enumerate(((1176,350,196,58,12,-12,0),(1200,336,206,71,-22,14,0),(1226,398,186,52,20,26,0),(1286,392,176,98,-30,26,8),(1246,540,176,80,34,-30,0),(1306,560,170,112,-26,22,-8),
      (1226,664,128,58,-20,18,0),(1330,676,120,128,16,-18,0),(1276,640,140,88,18,-20,0))): sliver(x,y,L,a,SC[(i*7+2)%12],11.5,b1,b2,cu)

for x,y,L,a,b1,k in ((1100,980,74,-8,-14,3),(1186,990,60,14,10,7),(1392,984,66,-14,12,0),(1452,990,58,8,-10,2)): sliver(x,y,L,a,SC[k],11,b1,-b1)
# ================================================================== Chip on the ladder with the giant scissors
def B(lx,ly): a=rad(LEAN); return CHX+K*(lx*math.cos(a)-ly*math.sin(a)),CHY+K*(lx*math.sin(a)+ly*math.cos(a))
CC=GREEN
def fist(x,y,ang,k=K):
    with s.at(x,y,k,ang):
        s.circle(0,0,18,'#ffffff'); s.path('M-8 17a18 18 0 0 0 25 -13',stroke='#d9d3ee',sw=5)
        s.rect(-20,-16,15,12,'#ffffff',r=6); s.rect(-23,-5,17,12,'#ffffff',r=6); s.rect(-20,6,15,11,'#ffffff',r=5.5); s.path('M-17 -4H-7M-19 7H-7',stroke='#c9c0e6',sw=2.8)
RA=half(-1)
s.circle(PV[0],PV[1],17,'#8a5a12'); s.circle(PV[0]-1,PV[1]-2,14,GOLD); s.path(f'M{f1(PV[0]-7)} {f1(PV[1]+3)}L{f1(PV[0]+6)} {f1(PV[1]-7)}',stroke='#8a5a12',sw=4)
s.path('M{} {}Q1304 112 1222 144'.format(*map(f1,B(-88,-8))),stroke=darken(CC,.12),sw=17*K)
s.chip(CHX,CHY,CS,pose='stand',mood='happy',color=CC,shoes=AMBER,rotate=LEAN,arms=False,shadow=False,look=(-6,4))
s.path('M{} {}Q1318 362 1309 272'.format(*map(f1,B(-80,68))),stroke=darken(CC,.12),sw=17*K)
fist(1222,145,-32); fist(1309,266,10)
with s.at(CHX,CHY,K,LEAN):
    s.path('M4 28q11 -1 16 -8q8 13 -2 17q-11 3 -14 -9Z','#ff7f9a')                    # tongue out: careful work
    s.ellipse(0,-103,112,17,'#d9b77e'); s.ellipse(0,-107,112,16,'#ffeec4')               # straw boater
    s.path('M-64 -108V-156A64 10 0 0 1 64 -156V-108A64 9 0 0 1 -64 -108Z','#ffeec4'); s.path('M22 -165A64 10 0 0 1 64 -156V-108A64 9 0 0 1 26 -100Z','#e6c78e'); s.ellipse(0,-156,64,10,'#fff8e2')
    s.path('M-64 -128V-108A64 9 0 0 0 64 -108V-128A64 9 0 0 1 -64 -128Z',PINK); s.path('M24 -120V-100A64 9 0 0 0 64 -108V-128A64 9 0 0 1 24 -120Z','#c42a72')

# ================================================================== the crowd in front, seen from behind; the wheel lights up their edges
warm=lambda skin,k=.24: mix(skin,'#8a2336',k)
DARK='M20 -120C56 -70 58 20 16 80V160H140V-120Z'
TORSO='M-118 300C-124 140 -98 98 -34 82H34C98 98 124 140 118 300Z'
RIM='#ffc35a'
def fan(x,y,k,hair,skin,top,style,flip=False,band=AMBER,stripes=None):
    hd,hl,sd,td=darken(hair,.34),lighten(hair,.30),warm(skin),darken(top,.28)
    with s.at(x,y,k,0,flip):
        s.path(TORSO,RIM); s.raw('<g transform="translate(-5 4)">'); s.path(TORSO,top)
        if stripes: inside(TORSO,*[(f'M-130 {yy}H130V{yy+13}H-130Z',stripes) for yy in (112,140,168,196)])
        inside(TORSO,('M34 60C64 100 80 200 62 300H140V60Z',td,.7)); s.raw('</g>'); s.path('M-23 30H23V82Q0 102 -23 82Z',sd)
        s.circle(-57,10,13,skin); s.circle(57,10,13,RIM); s.circle(55,11,12,sd); s.path('M-54 -4C-54 44 -30 58 0 58S54 44 54 -4Z',sd)
        SHORT='M-60 2C-66 -82 66 -82 60 2C56 28 46 40 30 42C14 47 -14 47 -30 42C-46 40 -56 28 -60 2Z'; BOB='M-61 4C-68 -84 68 -84 61 4C64 34 68 52 64 64C34 74 -34 74 -64 64C-68 52 -64 34 -61 4Z'
        if style=='puffs':
            for sx in (-1,1):
                s.circle(sx*62+(3 if sx>0 else 0),-52,38,RIM if sx>0 else hair); s.circle(sx*62,-50,37,hair); s.path(f'M{sx*62-23} -54a26 26 0 0 1 20 -20',stroke=hl,sw=7); s.circle(sx*47,-44,11,band)
        if style=='bun': s.circle(4,-88,31,RIM); s.circle(0,-86,31,hair); s.path('M-18 -90a20 20 0 0 1 14 -16',stroke=hl,sw=6); s.ellipse(0,-60,24,8,band)
        H=BOB if style=='bob' else SHORT; s.raw('<g transform="translate(4 -3)">'); s.path(H,RIM); s.raw('</g>'); s.path(H,hair); inside(H,(DARK,hd))
        if style=='bob': s.path('M-34 26Q-38 48 -34 66M-6 30Q-8 50 -4 70',stroke=hd,sw=5,opacity=.6)
        if style=='puffs': s.line(0,-60,0,43,mix(skin,hair,.35),4)
        if style=='cap':
            C='M-63 2C-68 -90 68 -90 63 2Q0 -10 -63 2Z'; s.path(C,band); inside(C,(DARK,darken(band,.25))); s.path('M-23 -5C-23 -36 23 -36 23 -5Z',hair); s.path('M-30 -4Q0 -10 30 -4',stroke=darken(band,.25),sw=10); s.path('M-20 -62Q-42 -40 -45 -2M20 -62Q42 -40 45 -2',stroke=darken(band,.22),sw=4); s.ellipse(0,-66,9,5,darken(band,.25))
        s.path('M-42 -24a46 46 0 0 1 22 -28',stroke=hl if style!='cap' else lighten(band,.45),sw=8)
def slice_(x,y,k,ang):
    """a slice of hot pizza, tip pointing along ang"""
    with s.at(x,y,k,ang):
        s.path('M-34 -40Q-50 0 -34 40L76 4Q80 0 76 -4Z','#c97a35'); s.path('M-28 -36Q-42 0 -28 34L74 0Z','#ffdc5e'); s.path('M-34 -42C-56 -20 -56 20 -34 42Q-20 44 -22 32C-32 12 -32 -12 -22 -32Q-20 -44 -34 -42Z','#e9a357'); s.path('M-40 -30C-50 -10 -50 8 -42 26',stroke='#ffd08a',sw=5)
        for a,b,r in ((-6,-16,11),(2,13,11),(32,-1,10)): s.circle(a+1,b+2,r,'#e0a52e'); s.circle(a,b,r,'#d8363c'); s.path(f'M{a-r*.5} {b-r*.1}a{r*.6} {r*.6} 0 0 1 {r*.5} {-r*.45}',stroke='#ff8a80',sw=2.6)
fan(92,886,1.02,'#2f1b30','#8d5a3b','#1fa7a0','bun',band=PINK)
fan(512,926,.80,'#c4502a','#f1c19b','#5b6bff','cap',band='#ffe14d')
steam(396,812,92,8,10,.5,o=.75); steam(430,800,84,7,-9,.3,o=.6)
slice_(402,838,1.12,-24)
s.path('M314 1030C354 1004 370 950 372 902',stroke=RIM,sw=38); s.path('M310 1030C350 1002 366 950 368 902',stroke='#ff7a3d',sw=35); s.path('M350 897L388 899',stroke='#ffd23f',sw=12)
s.circle(374,866,20,'#a36a42')
for q in (-13,-2,9): s.line(377,862+q,395,857+q,mix('#a36a42','#ffffff',.06),11)
s.path('M383 855L396 851M384 866L396 862',stroke='#7d4a2e',sw=2.6)
fan(258,932,.92,'#3a2030','#a36a42','#ff7a3d','puffs',band=CYAN,stripes='#ffd23f')
s.save('/home/user/sky-book/art/chicago-holtzman-1.svg')
