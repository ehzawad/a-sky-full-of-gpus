import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# An iceberg of computers, cut open at the water line. Rule of light for the whole picture: colour lives only where light falls,
# in the sun above the water and in Chip's beam below it. Everything else sinks into blue, and gets dimmer with depth.
s=Scene('front-iceberg','lagoon',title='The iceberg: the GPUs we can count, and the ones we cannot see',
  desc='The sea in cutaway. The small sunny tip of an iceberg holds four bright server racks and a sign, published. Two people in a boat look at it and take notes. Under water the ice is five times larger and full of racks that grow dimmer with depth, with a sign, not published. Chip steers a small yellow submarine whose lamp lights up five of them. At the bottom, almost lost in the dark, an enormous whale smiles, and a bubble with a question mark rises from it.')
c=s.c; INK=c.ink; R=random.Random(7); WL=330                       # WL: the water line
CORAL,YEL,VIO=c.a,c.b,c.d
rad_=math.radians

# ------------------------------------------------------------------ helpers
def _st(stops): return ''.join(f'<stop offset="{o:.3g}" stop-color="{q}"'+(f' stop-opacity="{a:.3g}"' if a<1 else '')+'/>' for o,q,a in stops)
def lin(stops,x1,y1,x2,y2):
    """linear gradient in canvas units; stops are (offset, colour, opacity)"""
    i=s._id('l'); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}">{_st(stops)}</linearGradient>'); return f'url(#{i})'
def rad(stops,x,y,r):
    i=s._id('r'); s.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}">{_st(stops)}</radialGradient>'); return f'url(#{i})'
def ramp(*stops):
    """a colour for every depth y"""
    def f(y):
        if y<=stops[0][0]: return stops[0][1]
        for (a,p),(b,q) in zip(stops,stops[1:]):
            if y<=b: return mix(p,q,(y-a)/(b-a))
        return stops[-1][1]
    return f
def P(pts,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if close else '')
def area(p): return abs(sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(p,p[1:]+p[:1])))/2
def inside(p,x,y):
    r=False
    for (x0,y0),(x1,y1) in zip(p,p[1:]+p[:1]):
        if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0: r=not r
    return r
def star4(x,y,z,col='#ffffff',op=None):
    e=z*.24; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)
water=ramp((330,'#2ad2cc'),(410,'#12a6c0'),(520,'#0b71ab'),(640,'#0a4a88'),(780,'#072f66'),(1000,'#031a41'))
ice=ramp((330,'#d6fff3'),(410,'#a4f1ea'),(520,'#5cc4e4'),(640,'#4088d6'),(780,'#435cc0'),(910,'#4743a4'))
wave=lambda x: WL+3.6*math.sin(x/97+.7)+2.4*math.sin(x/43+2.1)

# ------------------------------------------------------------------ sky and sun
SX,SY=150,112
s.rect(-2,-2,1604,WL+20,lin([(0,'#0a8dcc',1),(.5,'#2fc1dc',1),(1,'#c9f6da',1)],0,0,0,298))
d=''
for k in range(20):
    a,b=2*math.pi*(k+.32)/20,2*math.pi*(k+.82)/20; d+=f'M{SX} {SY}L{f1(SX+1900*math.cos(a))} {f1(SY+1900*math.sin(a))}L{f1(SX+1900*math.cos(b))} {f1(SY+1900*math.sin(b))}Z'
s.path(d,'#ffffff',opacity=.13)
s.circle(SX,SY,360,rad([(0,'#fff4b0',1),(.3,'#ffeaa0',.85),(.62,'#e9f7c0',.4),(1,'#c8f3dc',0)],SX,SY,360))
s.circle(SX,SY,124,'#fff6c4',opacity=.45); s.circle(SX,SY,98,'#fff2a0',opacity=.7); s.circle(SX,SY,72,'#ffcf33'); s.path(f'M{SX-52} {SY-12}a53 53 0 0 1 40 -40',stroke='#fff3b8',sw=9)
s.cloud(1150,138,236); s.cloud(1480,104,330); s.cloud(1452,222,160,opacity=.9)
def gull(x,y,k,flip=False,rot=0):
    with s.at(x,y,k,rot,flip):
        s.path('M0 0C-16 -26 -40 -30 -64 -20C-44 -18 -26 -4 -14 10Z','#ffffff'); s.path('M4 0C16 -30 44 -40 70 -34C48 -26 30 -8 18 10Z','#dff2fb'); s.path('M56 -36L70 -34L58 -30Z',INK); s.path('M-52 -25L-64 -20L-50 -19Z',INK)
        s.path('M-26 8C-14 -4 18 -4 40 8L54 6L46 16C24 20 -10 20 -26 8Z','#ffffff'); s.path('M-24 9L-38 12L-22 14Z','#ffab2e'); s.circle(-16,7,2.6,INK)
gull(972,84,.72,rot=-6); gull(1086,196,.5,rot=6); gull(560,62,.52,True,rot=-4)

# far sea and far ice
s.rect(-2,290,1604,60,lin([(0,'#22aecb',1),(1,'#4fe0d2',1)],0,290,0,330)); s.rect(-2,288,1604,4,'#e6fff4',opacity=.7)
for x,w,h in ((60,120,30),(1512,150,44)):
    s.poly([(x-w*.5,291),(x-w*.34,291-h*.55),(x-w*.1,291-h*.5),(x+w*.06,291-h),(x+w*.22,291-h*.62),(x+w*.5,291)],'#eafcff'); s.poly([(x+w*.06,291-h),(x+w*.22,291-h*.62),(x+w*.5,291),(x+w*.1,291)],'#a6dcee')
for _ in range(34):
    x,y=R.uniform(0,1600),R.uniform(296,322); s.rect(x,y,R.uniform(16,54)*(y-270)/50,3.4,'#eafff6' if x>330 else '#fff6c4',r=1.7,opacity=.75)

# ------------------------------------------------------------------ the sea, cut open
s.rect(-2,WL,1604,1004-WL,lin([((y-330)/670,water(y),1) for y in (330,410,520,640,780,1000)],0,330,0,1000))
for x,w,dx,h,o in ((20,60,130,430,.34),(150,120,190,560,.28),(1056,84,210,480,.24),(1200,150,250,470,.28),(1420,70,210,520,.24),(1530,60,190,420,.22)):
    s.poly([(x,WL),(x+w,WL),(x+w*1.6+dx,WL+h),(x+dx-w*.3,WL+h)],lin([(0,'#eafff4',o),(1,'#eafff4',0)],0,WL,0,WL+h))
for _ in range(70):                                                 # drifting specks
    x,y=R.uniform(0,1600),R.uniform(380,980); s.circle(x,y,R.uniform(1.4,3.2),'#bff4ff',opacity=round(.55-.4*(y-380)/600,2))

# ------------------------------------------------------------------ what nobody has asked about: an enormous, friendly whale, almost lost in the dark
def whale():
    W1,W2,LN='#0a3870','#052150','#184f8c'
    back='C206 908 270 950 380 962C520 975 640 940 760 890C880 842 1010 812 1150 806C1320 800 1470 822 1560 886C1590 908 1608 934 1624 962'
    s.path('M186 872'+back+'V1010H300C214 976 152 926 138 866Z',lin([(0,W1,1),(1,W2,1)],0,800,0,1010))
    fl='M138 866C120 838 66 828 16 752C74 756 124 780 152 816C178 792 222 788 272 804C246 834 204 842 186 872Z'; s.path(fl,lin([(0,W1,1),(1,'#082f66',1)],0,752,0,880))
    s.path('M138 866C120 838 66 828 16 752C74 756 124 780 152 816C178 792 222 788 272 804C246 834 204 842 186 872'+back,stroke=LN,sw=5); s.path('M138 866C152 926 214 976 300 1010',stroke=LN,sw=4,opacity=.6)
    s.path('M1150 930C1110 956 1064 990 1046 1010H1190C1212 984 1206 944 1150 930Z','#0a3872'); s.path('M1046 1010C1064 990 1110 956 1150 930C1206 944 1212 984 1190 1010',stroke=LN,sw=4,opacity=.8)
    for k in range(3): s.path(f'M{1604} {986+k*18}C{1530-k*8} {1016+k*14} {1440} {1016+k*14} {1372-k*18} {990+k*12}',stroke=LN,sw=4,opacity=.55)
    s.path('M1606 956C1550 994 1458 1000 1400 974C1378 963 1366 948 1368 928',stroke='#2f7fbf',sw=7)
    s.ellipse(1384,906,28,14,'#a66be0',opacity=.34)
    s.ellipse(1312,902,27,28,'#24659f'); s.circle(1316,895,18,'#031230'); s.circle(1322,887,6.5,'#e4fbff'); s.circle(1309,903,3.2,'#7cc8f0'); s.path('M1282 872q28 -20 58 -4',stroke='#2f7fbf',sw=6)
    q=random.Random(4); y_=lambda x: 806+(abs(x-1190)/700)**1.7*150
    for _ in range(64):
        x=q.uniform(560,1560); y=y_(x)+16+abs(q.gauss(0,34));
        if (x-1330)**2+((y-905)*1.5)**2<92**2 or y>992: continue
        s.circle(x,y,q.choice([1.8,2.4,3,4]),'#58b4e6',opacity=round(q.uniform(.25,.6),2))
whale()

# ------------------------------------------------------------------ Chip's lamp: where it is and where it points
SUB=(1367,604,1.0,6)                                                # x, y, scale, tilt of the submarine
def sub_pt(x,y): a=rad_(SUB[3]); return SUB[0]+SUB[2]*(x*math.cos(a)-y*math.sin(a)),SUB[1]+SUB[2]*(x*math.sin(a)+y*math.cos(a))
LX,LY=sub_pt(-262,78); BA=180+SUB[3]
def beam(spread,far,w0):
    """cone of light with a round far end"""
    ux,uy=math.cos(rad_(BA)),math.sin(rad_(BA)); nx,ny=-uy,ux; w=w0+far*math.tan(rad_(spread)); q=lambda t,n:(LX+ux*t+nx*n,LY+uy*t+ny*n)
    a,b,e0,e1=q(0,w0),q(0,-w0),q(far,w),q(far,-w); return f'M{f1(a[0])} {f1(a[1])}L{f1(e0[0])} {f1(e0[1])}A{f1(w*.42)} {f1(w)} {f1(BA-180)} 0 0 {f1(e1[0])} {f1(e1[1])}L{f1(b[0])} {f1(b[1])}Z'
WIDE,CORE=beam(16.2,466,42),beam(13.2,432,36)
s.path(WIDE,lin([(0,'#fff0a0',.6),(.25,'#c9f6d8',.34),(1,'#9ff0e6',.2)],LX,LY,LX-500,LY)); s.path(CORE,lin([(0,'#fffbe0',1),(.16,'#fff3b0',.82),(.4,'#d9fbd6',.5),(1,'#b4f5e6',.3)],LX,LY,LX-500,LY))

q_=random.Random(12)
for _ in range(26):
    a=q_.uniform(20,190); n=q_.uniform(-.8,.8)*(34+a*.23); ux,uy=math.cos(rad_(BA)),math.sin(rad_(BA)); s.circle(LX+ux*a-uy*n,LY+uy*a+ux*n,q_.uniform(1.5,3.6),'#ffffff',opacity=round(q_.uniform(.6,1),2))

# ------------------------------------------------------------------ the iceberg under water
V=dict(A0=(345,330),A1=(262,340),A2=(206,388),A3=(116,418),A4=(78,512),A5=(120,598),A6=(108,652),A7=(190,716),A8=(246,726),A9=(314,800),A10=(398,824),A11=(466,888),A12=(548,914),A13=(606,854),A14=(688,836),A15=(742,772),A16=(828,744),A17=(862,688),A18=(946,648),A19=(968,584),A20=(1058,536),A21=(1094,450),A22=(1064,392),A23=(1080,352),A24=(1040,330),
 W1=(620,330),W2=(850,330),B1=(320,420),B2=(520,392),B3=(706,420),B4=(912,398),C1=(214,520),C2=(396,560),C3=(590,540),C4=(776,560),C5=(940,496),D1=(290,660),D2=(470,700),D3=(640,690),D4=(800,650),E1=(410,770),E2=(550,800),E3=(690,760))
OUT=[V[f'A{i}'] for i in range(25)]
F='''A0 A1 B1 .6|A1 A2 B1 .35|A2 C1 B1 .1|A2 A3 C1 .65|A3 A4 C1 .35|A4 A5 C1 -.1|A5 A6 C1 -.35|A6 D1 C1 .1|A6 A7 D1 -.3|A7 A8 D1 -.5|C1 C2 B1 .35|C1 D1 C2 .05|A0 B1 B2 .8|B1 C2 B2 .2|A0 B2 W1 .55|W1 B2 B3 .3|B2 C2 C3 .45|B2 C3 B3 .05|W1 B3 W2 .5|W2 B3 B4 .15|W2 B4 A24 .35|A24 B4 A23 .05|A23 B4 A22 -.2|A22 B4 C5 -.35|A22 C5 A21 -.5|A21 C5 A20 -.8|B3 C4 B4 -.15|B3 C3 C4 .2|B4 C4 C5 -.4|C5 A19 A20 -.6|C5 C4 D4 -.2|C5 D4 A19 -.45|A19 D4 A18 -.65|C2 D1 D2 .3|C2 D2 C3 .1|C3 D2 D3 -.1|C3 D3 C4 .15|C4 D3 D4 -.3|D4 A17 A18 -.75|D4 A16 A17 -.5|D3 E3 D4 -.2|E3 A16 D4 -.45|E3 A15 A16 -.7|D1 A8 E1 -.1|D1 E1 D2 .2|A8 A9 E1 -.4|A9 A10 E1 -.65|D2 E1 E2 .05|D2 E2 D3 .25|D3 E2 E3 -.1|E3 A14 A15 -.55|E2 A14 E3 -.3|E2 A13 A14 -.6|E1 A10 A11 -.3|E1 A11 E2 .15|E2 A11 A12 -.2|E2 A12 A13 -.6'''
FAC=[]
for f in F.split('|'): *vs,sh=f.split(); FAC.append(([V[v] for v in vs],float(sh)))
TOP=[(345,330),(356,302),(380,280),(424,254),(672,250),(712,212),(742,196),(786,128),(812,104),(850,38),(878,72),(902,132),(934,160),(964,226),(1002,270),(1026,298),(1040,330)]
print(f'ice below / above the water: {area(OUT)/area(TOP):.2f}')
ICE=s.clip(f'<path d="{P(OUT)}"/>')

VIV=dict(v='#7a4ff0',o='#ff7a59',y='#ffc928',p='#ff5fa2',g='#1fc49a',b='#2f86ff')      # cabinets in full light
COOL=dict(v='#7a5cf5',o='#b566e0',y='#19b0b8',p='#9c58ea',g='#12a3ae',b='#3a86f2')     # the same cabinets without light
def rack(cx,cy,k,rot,col,core='#2b2150',lights=('#fff27a','#7dffcf','#ff9cc4'),glow=False):
    """the kit's rack inside a coloured cabinet; cx,cy = centre"""
    with s.at(cx,cy,k,rot):
        s.rack(-79,-136,130,290,color=core,lights=list(lights))
        s.poly([(51,-136),(79.6,-154.2),(79.6,135.8),(51,154)],darken(col,.34)); s.poly([(-79,-136),(-50.4,-154.2),(79.6,-154.2),(51,-136)],lighten(col,.42)); s.rect(-74.5,-131.5,121,281,'none',r=2,stroke=col,sw=10)
        if glow: s.poly([(-79,60),(-79,-60),(20,-136),(51,-136),(51,-86)],'#ffffff',opacity=.13); s.path('M-74 -40V-122a8 8 0 0 1 8 -8H-30',stroke='#ffffff',sw=6,opacity=.85)
UND=[ # x, y, scale, tilt, colour, distance into the ice (0 near .. 1 far)
 (636,528,.33,-12,'v',.55),(1006,498,.36,16,'g',.5),(194,642,.33,18,'o',.55),(386,650,.32,-18,'g',.55),(520,654,.33,12,'v',.55),(610,634,.32,-8,'b',.6),(522,752,.31,-22,'p',.6),(326,722,.29,-12,'v',.6),(428,772,.27,16,'g',.65),
 (706,416,.5,-11,'v',0),(798,424,.5,6,'g',0),(886,414,.5,-4,'p',0),(976,430,.47,15,'b',0),(162,502,.45,-13,'p',0),(254,574,.48,12,'b',.05),(348,594,.48,-6,'v',.05),(440,580,.48,16,'g',.05),(534,592,.46,-14,'p',.08),
 (694,584,.5,9,'y',0),(784,566,.52,-6,'o',0),(876,584,.5,8,'p',0),(774,684,.43,-12,'g',0),(276,678,.40,-23,'g',.15),(366,738,.40,13,'b',.2),(452,706,.42,-9,'v',.15),(592,714,.45,14,'b',.1),(684,704,.44,-7,'v',.05),(472,812,.33,27,'p',.3),(574,802,.36,-17,'g',.3),(650,786,.31,19,'v',.35)]
def hexa(x,y,k,r): a=rad_(r); return [(x+k*(p*math.cos(a)-q*math.sin(a)),y+k*(p*math.sin(a)+q*math.cos(a))) for p,q in ((-79,-136),(-50,-154),(80,-154),(80,136),(51,154),(-79,154))]
BACK=next(i for i,u in enumerate(UND) if u[5]<.5)
for u in UND:
    if not all(inside(OUT,*p) for p in hexa(*u[:4])): print('sticks out of the ice:',u)
T_=lambda y,a,b: max(0,min(1,(y-a)/(b-a)))
def dim(q,y,z): return mix(mix(mix(COOL[q],'#2350a8',.05+.85*T_(y,380,700)),ice(y),.06+.34*T_(y,420,860)),ice(y),z*.62)
def core(y,z): return mix(mix(mix('#25246e','#1b3f92',T_(y,400,700)),ice(y),.04+.46*T_(y,400,860)),ice(y),z*.66)
def leds(y,z): return [mix(h,core(y,z),min(.9,.02+.72*T_(y,390,800)+z*.5)) for h in ('#fff7b0','#a8ffe9','#ffb8ea')]
def planes(k,only=None):
    """the faces of the ice, seen in front of what is frozen inside"""
    for p,v in FAC:
        if only and max(a for a,_ in p)<only: continue
        s.poly(p,'#ffffff' if v>0 else '#16208a',opacity=round(abs(v)*(.40 if v>0 else .42)*k,3))
s.path(P(OUT),lin([((y-330)/584,ice(y),1) for y in (330,410,520,640,780,914)],0,330,0,914))
planes(.6)
for i_,(x,y,k,r,q,z) in enumerate(UND):
    if i_==BACK:                                                     # the sign's posts stand between the far racks and the near ones
        with s.at(424,444,1,-3):
            for q_ in (-.27,.27): s.rect(q_*404-11,0,22,150,'#3f55bd'); s.rect(q_*404+3,0,8,150,'#2b3b96')
    rack(x,y,k,r,dim(q,y,z),core(y,z),leds(y,z))
planes(.95)

# ------------------------------------------------------------------ the part the lamp finds
litice=ramp((420,'#fffef2'),(560,'#fbffe2'),(680,'#dffce0'),(780,'#b9f3e2'))
def lit(shape,op):
    cb=s.clip(f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{ICE}"'+(f' opacity="{op}"' if op<1 else '')+f'><g clip-path="{cb}">')
    s.rect(480,380,620,440,lin([(0,litice(420),1),(.4,litice(560),1),(1,litice(780),1)],0,420,0,780))
    for p,v in FAC:
        if max(a for a,_ in p)>560: s.poly(p,'#ffe08a' if v>.12 else '#5cc6e6',opacity=round(abs(v)*(.55 if v>.12 else .5),3))
    for x,y,k,r,q,z in UND:
        if x>560 and 380<y<770: rack(x,y,k,r,VIV[q] if z<.3 else mix(VIV[q],litice(y),.62),'#2b2150' if z<.3 else mix('#6a62d8',litice(y),.6),glow=z<.3)
    for p,v in FAC:
        if max(a for a,_ in p)>560 and v>0: s.poly(p,'#ffffff',opacity=round(v*.22,3))
    s.path(P(OUT),stroke='#ffffff',sw=14); s.raw('</g></g>')
cb=s.clip(f'<path d="{WIDE}"/>'); s.raw(f'<g clip-path="{ICE}"><g clip-path="{cb}">'); s.rect(480,380,620,440,'#b9fff0',opacity=.30); s.path(P(OUT),stroke='#ffffff',sw=12,opacity=.6); s.raw('</g></g>')
lit(CORE,1)
for x,y,z in ((716,512,15),(806,498,17),(742,640,12)): star4(x,y,z)
# cracks, trapped air and a bright rim
s.raw(f'<g clip-path="{ICE}">')
for x,y,n in ((206,478,5),(1066,494,4),(502,880,4),(136,600,3),(642,384,4),(600,470,0)):
    for j in range(n): s.ellipse(x+R.uniform(-9,9),y-j*13+R.uniform(-3,3),R.uniform(2,5),R.uniform(3,6.5),'#ffffff',opacity=.5)
s.path(P(OUT),stroke=lin([(0,'#ffffff',.95),(.45,'#d2fbff',.6),(1,'#a9b8ff',.5)],0,330,0,914),sw=12)
s.raw('</g>')
for d_ in ('M96 470L132 486L150 476L188 500M132 486L140 512L128 540','M1074 408L1048 424L1052 446L1022 462M1048 424L1026 414','M546 912L556 880L540 858L552 838M540 858L520 850','M236 372L268 386L276 408'): s.path(d_,stroke='#f4fffd',sw=3,opacity=.62)

# ------------------------------------------------------------------ the sunny top
def snow(v): return mix('#ffffff','#fff0c6',(v-.6)*1.6) if v>=.6 else mix('#58b2e2','#ffffff',v/.6)
def faces(L):
    for p,v in L: q=snow(v); s.poly(p,q,stroke=q,sw=1.2)
AP=(850,38)
faces([([AP,(812,104),(858,110)],1),([(812,104),(786,128),(846,170),(858,110)],.72),([(786,128),(742,196),(800,215),(846,170)],.95),([(742,196),(712,212),(672,252),(800,252),(800,215)],.7),([(846,170),(800,215),(800,252),(872,252)],.52),
 ([AP,(878,72),(858,110)],.34),([(878,72),(902,132),(846,170),(858,110)],.16),([(902,132),(934,160),(872,252),(846,170)],.27),([(934,160),(964,226),(972,252),(872,252)],.08),([(964,226),(1002,270),(972,252)],0)])
s.poly([(380,280),(424,254),(600,246),(690,250),(972,246),(1002,270),(930,285),(790,291),(640,294),(500,290)],'#fbfffc'); s.poly([(380,280),(424,254),(560,248),(470,288)],'#fff3cd')
faces([([(345,330),(356,302),(380,280),(420,330)],.9),([(380,280),(500,290),(540,330),(420,330)],.66),([(500,290),(640,294),(690,330),(540,330)],.36),([(640,294),(790,291),(760,330),(690,330)],.5),([(790,291),(930,285),(905,330),(760,330)],.24),([(930,285),(1002,270),(1026,298),(960,330),(905,330)],.1),([(1026,298),(1040,330),(960,330)],0)])
s.path(P([(380,280),(500,290),(640,294),(790,291),(930,285),(1002,270)],False),stroke='#ffffff',sw=5)
for i,(x,q) in enumerate(((654,'v'),(735,'o'),(816,'p'),(897,'g'))):
    s.poly([(x-36,279),(x+26,270),(x+92,272),(x+58,287),(x-10,288)],'#2f86c4',opacity=.32); rack(x,204,.5,0,VIV[q],glow=True)
for x,y,z in ((628,140,17),(772,132,13),(868,190,12),(934,134,17)): star4(x,y,z)
s.prop('penguin',968,244,58,flip=True)

# ------------------------------------------------------------------ signs
def sign(x,y,w,h,text,size,board,edge,col,post,rot=0,L=100):
    with s.at(x,y,1,rot):
        for q in (-.27,.27) if post else (): s.rect(q*w-10,0,20,L,post); s.rect(q*w+3,0,7,L,darken(post,.3))
        s.rect(-w/2+7,-h/2+8,w,h,darken(edge,.42),r=16); s.rect(-w/2+3,-h/2+4,w,h,darken(edge,.42),r=16); s.rect(-w/2,-h/2,w,h,edge,r=16); s.rect(-w/2+7,-h/2+6,w-14,h-17,board,r=11); 
        s.label(0,-2,text,size=size,color=col,weight=800)
s.poly([(391,281),(411,281),(461,287),(437,289)],'#2f86c4',opacity=.28); s.poly([(532,281),(552,281),(597,287),(575,289)],'#2f86c4',opacity=.28)
sign(465,172,262,84,'published',52,'#ffd84a','#e2931a',INK,'#a8602f',L=110)
for x in (396,536): s.path(f'M{x-20} 285C{x-18} 274 {x-8} 272 {x} 273C{x+10} 271 {x+20} 276 {x+23} 285Z','#ffffff')
s.raw('<g transform="translate(-25 -5)">').path('M364 138C372 124 392 122 402 128C416 116 446 118 454 128C470 120 486 124 490 134C500 138 496 146 484 144C470 150 452 142 440 146C424 152 408 142 396 146C380 150 362 148 364 138Z','#ffffff'); s.path('M364 140C372 146 384 146 396 142C410 138 424 148 440 142C452 138 470 146 484 141C492 141 497 138 495 142C492 148 486 146 484 145C470 151 452 143 440 147C424 153 408 143 396 147C380 151 364 149 364 140Z','#bfe6f4').raw('</g>')
sign(424,444,404,98,'not published',58,'#22307f','#6b8cf0','#f2fbff',None,rot=-3)
with s.at(424,444,1,-3):
    s.path('M-204 -36C-198 -54 -168 -56 -150 -52C-120 -58 -90 -54 -70 -50C-60 -46 -66 -42 -76 -43L-84 -26L-92 -43L-112 -42L-122 -18L-132 -42L-150 -43L-158 -30L-166 -43C-184 -42 -206 -28 -204 -36Z','#e9ffff',opacity=.95)
    st=[]
    for k in range(10): a=math.pi*k/5-.3; q=27 if k%2==0 else 12; st.append((186+q*math.cos(a),40+q*math.sin(a)))
    s.poly([(a+3,b+5) for a,b in st],NIGHT,opacity=.3); s.poly(st,'#ff7a9c',stroke='#ff7a9c',sw=9); [s.circle(186+13*math.cos(math.pi*k/2.5-.3),40+13*math.sin(math.pi*k/2.5-.3),2.6,'#ffd2de') for k in range(5)]

# ------------------------------------------------------------------ two people in a boat: they can only count what sticks out
def boat(x,y,k=1):
    with s.at(x,y,k):
        def torso(px,q):
            s.path(f'M{px-31} 34C{px-34} -8 {px-26} -24 {px} -26C{px+26} -24 {px+34} -8 {px+31} 34Z',q); s.path(f'M{px+8} -25C{px+28} -20 {px+34} -4 {px+31} 34H{px+10}C{px+18} 10 {px+18} -12 {px+8} -25Z',darken(q,.26))
        def head(px,skin,y=-62): s.rect(px-8,y+16,16,22,darken(skin,.2),r=6); s.circle(px,y,22,skin); s.path(f'M{px+11} {y-19}A22 22 0 0 1 {px+2} {y+22}C{px+15} {y+12} {px+17} {y-7} {px+11} {y-19}Z',darken(skin,.2),opacity=.55)
        # she looks at the sunny top through binoculars
        A,SK='#ff7a59','#8d5a3b'; x_=-46
        s.circle(x_+17,-91,13,NIGHT); torso(x_,A); head(x_,SK)
        s.path(f'M{x_-20} -72C{x_-14} -90 {x_+22} -94 {x_+27} -62C{x_+28} -48 {x_+20} -38 {x_+9} -40C{x_+16} -48 {x_+15} -56 {x_+11} -64C{x_+2} -68 {x_-6} -72 {x_-8} -77C{x_-11} -74 {x_-15} -72 {x_-20} -72Z',NIGHT); s.circle(x_+11,-58,5.5,SK); s.circle(x_+12,-49,3.6,YEL)
        s.path(f'M{x_-13} -47q8 6 14 -2',stroke='#4a2416',sw=3.6); s.circle(x_+3,-53,4.5,'#d9705a',opacity=.7)
        s.path(f'M{x_+17} -10Q{x_-6} 0 {x_-20} -42',stroke=darken(A,.2),sw=13)
        s.rect(x_-44,-72,32,14,'#2b2150',r=5); s.rect(x_-50,-75,12,20,'#5a48b0',r=4); s.rect(x_-14,-70,8,12,NIGHT,r=3); s.rect(x_-38,-60,24,8,NIGHT,r=4)
        s.path(f'M{x_-24} -8Q{x_-48} -22 {x_-34} -46',stroke=A,sw=14); s.circle(x_-33,-51,8.5,SK); s.circle(x_-21,-52,7.5,darken(SK,.12))
        # he writes it all down
        A,SK='#1fc7a6','#f1c19b'; x_=44
        s.path(f'M{x_-23} -66C{x_-30} -46 {x_-28} -32 {x_-20} -30L{x_-10} -40V-66ZM{x_+23} -66C{x_+30} -46 {x_+28} -32 {x_+20} -30L{x_+10} -40V-66Z','#b5482a'); torso(x_,A); head(x_,SK)
        s.path(f'M{x_-25} -68C{x_-25} -98 {x_+25} -98 {x_+25} -68Z',YEL); s.path(f'M{x_+7} -90C{x_+22} -86 {x_+25} -78 {x_+25} -68H{x_+13}C{x_+15} -76 {x_+13} -84 {x_+7} -90Z','#e29a1c'); s.rect(x_-28,-74,56,12,'#ffe88f',r=6); s.circle(x_,-94,9,'#ffffff')
        s.circle(x_-11,-56,3,NIGHT); s.circle(x_+4,-55,3,NIGHT); s.path(f'M{x_-10} -47q6 6 13 0',stroke='#8a3b2a',sw=3.6); s.circle(x_-16,-49,4.4,'#ff9a8f',opacity=.85); s.circle(x_+11,-47,4.4,'#ff9a8f',opacity=.7)
        s.path(f'M{x_-24} -12Q{x_-50} -4 {x_-42} 12',stroke=A,sw=13)
        with s.at(x_-16,-3,1,-12): s.rect(-21,-25,42,54,'#b8622f',r=4); s.rect(-16,-19,32,44,'#ffffff',r=2); [s.rect(-11,-11+j*9,22 if j%2 else 15,3.6,'#7a4ff0',r=1.8) for j in range(4)]; s.rect(-9,-30,18,9,YEL,r=3)
        s.circle(x_-36,11,8,SK)
        s.line(x_-13,-2,x_+8,-22,'#ff4f79',5.5); s.path(f'M{x_+25} -10Q{x_+30} 14 {x_+6} 2',stroke=darken(A,.16),sw=13); s.circle(x_+1,-9,8,SK)
        s.path('M92 -8h24a7 7 0 0 1 7 7V22H98Z',NIGHT); s.rect(92,-14,30,12,YEL,r=5); s.rect(104,20,9,34,'#3a2f6e',r=4); s.ellipse(110,52,14,5,'#8d7fd6')
        s.path('M-128 8C-60 18 40 18 104 8L92 44C80 58 -66 60 -88 46Z','#7a4ff0'); s.path('M40 15C64 14 84 12 104 8L92 44C86 52 60 55 20 56C36 46 44 32 40 15Z','#5631c2'); s.path('M-128 8C-60 18 40 18 104 8L101 18C40 28 -58 28 -119 18Z','#fff3d8'); s.path('M-104 30C-50 38 30 38 97 30',stroke='#ffcf33',sw=5)
boat(1262,300,1.12)

# ------------------------------------------------------------------ the water line itself
xs=list(range(-10,1621,30)); top=[(x,wave(x)) for x in xs]
def smooth(p):
    d=f'M{f1(p[0][0])} {f1(p[0][1])}'
    for (x0,y0),(x1,y1) in zip(p,p[1:]): d+=f'Q{f1(x0)} {f1(y0)} {f1((x0+x1)/2)} {f1((y0+y1)/2)}'
    return d+f'L{f1(p[-1][0])} {f1(p[-1][1])}'
s.path(smooth(top)+'V352'+'L'+'L'.join(f'{x} {f1(wave(x+60)+20)}' for x in xs[::-1])+'Z','#7ff0e4',opacity=.42)
s.path(smooth(top),stroke='#ffffff',sw=6.5)
for x0,x1 in ((318,392),(1008,1066),(1112,1168),(1360,1412),(520,580),(760,826)): s.path(smooth([(x,wave(x)+11) for x in range(x0,x1,12)]),stroke='#ffffff',sw=4,opacity=.75)

# ------------------------------------------------------------------ the submarine
def chip(x,y,k,col):
    """Chip at the wheel: same body as in the kit, looking up and to the left, both gloves on the wheel"""
    dk,lt,arm=darken(col,.25),lighten(col,.3),darken(col,.14)
    with s.at(x,y,k):
        for v in (-52,52): s.rect(-116,v-9,24,18,'#f3d27a',r=5); s.rect(92,v-9,24,18,'#d9a83c',r=5)
        s.rect(-100,-100,200,200,col,r=42); s.path('M100 -20V58a42 42 0 0 1 -42 42H-58a42 42 0 0 1 -38 -24C-40 92 70 84 100 -20Z',dk,opacity=.75); s.path('M-84 -50a36 36 0 0 1 34 -36',stroke=lt,sw=9)
        for sx in (-1,1):
            for j in range(3): X,Y=(-88 if sx<0 else 62),-56+j*39; s.rect(X,Y,26,32,'#2b2150',r=6); s.rect(X+4,Y+5,18,5,'#7d6fc0',r=2.5); s.rect(X+4,Y+14,18,4,'#51458c',r=2)
        s.rect(-56,-68,112,136,'#efeaff',r=22); s.path('M56 -20V46a22 22 0 0 1 -22 22H-34a22 22 0 0 1 -20 -13C-10 66 44 40 56 -20Z','#d3c8f5'); s.path('M-46 -40a16 16 0 0 1 16 -17',stroke='#ffffff',sw=7)
        for ex in (-24,22): s.ellipse(ex-5,-15,13,18,NIGHT); s.circle(ex-10,-23,5.4,'#ffffff'); s.circle(ex-1,-7,2.4,'#b9a8ff')
        s.path('M-46 -43q13 -11 28 -5M10 -48q14 -5 25 4',stroke=NIGHT,sw=5); s.path('M-24 13h38q-2 25 -19 25t-19 -25Z','#7a1f4a'); s.path('M-15 32q10 -8 20 0q-4 6 -10 6t-10 -6Z','#ff8fa8')
        s.ellipse(-43,11,9,6,'#ff9fb8',opacity=.85); s.ellipse(38,11,9,6,'#ff9fb8',opacity=.85)
        # captain's cap
        s.path('M-70 -100C-92 -120 -90 -150 -54 -152C-18 -157 18 -157 54 -152C90 -150 92 -120 70 -100Z','#ffffff'); s.path('M22 -155C34 -155 44 -154 54 -152C90 -150 92 -120 70 -100H34C48 -116 44 -142 22 -155Z','#d5def8'); s.rect(-72,-114,144,20,'#1f2a72',r=5); s.rect(-72,-101,144,5,YEL); s.path('M-69 -97H69Q60 -71 0 -70Q-60 -71 -69 -97Z','#11173f'); s.path('M-50 -84Q0 -76 50 -84',stroke='#3c4aa0',sw=4); s.circle(0,-124,13,YEL); s.circle(0,-124,7,'#e2931a')
def submarine():
    Y1,Y2,Y3='#ffcf33','#f4a820','#c8780f'; VD=darken(VIO,.28)
    with s.at(*SUB):
        s.rect(172,-14,40,36,Y3,r=8)                                                                  # propeller
        s.path('M206 -2C190 -30 192 -70 210 -76C226 -70 226 -28 212 -2Z',CORAL); s.path('M206 10C190 38 192 78 210 84C226 78 226 36 212 10Z',darken(CORAL,.22)); s.rect(198,-14,24,36,VIO,r=9)
        s.path('M96 -178V-222Q96 -240 78 -240H58',stroke=VIO,sw=17); s.path('M92 -178V-222Q92 -236 78 -236H60',stroke=lighten(VIO,.35),sw=4); s.rect(38,-254,24,28,VD,r=6); s.rect(33,-250,9,20,'#e4fdff',r=4)     # periscope
        s.path('M20 -130L32 -176a14 14 0 0 1 14 -11H122a14 14 0 0 1 14 11L152 -96Z',Y1); s.path('M94 -187H122a14 14 0 0 1 14 11L152 -96L106 -110Z',Y2); s.rect(24,-196,120,17,VIO,r=8); s.rect(24,-187,120,8,VD,r=4)
        s.path('M58 150L124 110C140 120 168 150 176 170Q180 184 166 184L112 186Q98 186 90 178Z',VIO); s.path('M124 110C140 120 168 150 176 170Q180 184 166 184L150 184.500C150 160 140 134 118 114Z',VD)          # rudder
        hull='M-186 6C-186 -98 -108 -158 2 -158C92 -158 156 -122 184 -58C196 -28 196 34 184 64C158 122 92 158 2 158C-108 158 -186 106 -186 6Z'; s.path(hull,Y1); cp=s.clip(f'<path d="{hull}"/>'); s.raw(f'<g clip-path="{cp}">')
        s.path('M200 -96C184 44 40 130 -196 96V170H210Z',Y2); s.path('M204 22C158 108 40 152 -160 130V174H210Z',Y3,opacity=.75)
        s.path('M124 -170C150 -66 150 66 124 170H154C182 66 182 -66 154 -170Z',CORAL); s.path('M146 -170C172 -66 172 66 146 170H154C182 66 182 -66 154 -170Z',darken(CORAL,.25)); s.raw('</g>')
        s.path('M20 -142C58 -138 88 -124 112 -104',stroke='#fff4bd',sw=9)
        for a in (-58,-30,28,56): s.circle(*(lambda t:(2+176*math.cos(t),144*math.sin(t)))(rad_(a)),4,Y3)
        wx,wy,wr=-34,0,128
        s.circle(wx+4,wy+7,150,Y3,opacity=.8); s.circle(wx,wy,148,VIO); s.path(f'M{f1(wx+148*math.cos(rad_(-50)))} {f1(wy+148*math.sin(rad_(-50)))}A148 148 0 0 1 {f1(wx+148*math.cos(rad_(140)))} {f1(wy+148*math.sin(rad_(140)))}A168 168 0 0 0 {f1(wx+148*math.cos(rad_(-50)))} {f1(wy+148*math.sin(rad_(-50)))}Z',VD)
        for a in range(12,372,40): s.circle(wx+138*math.cos(rad_(a)),wy+138*math.sin(rad_(a)),5,'#d9ccff')
        s.circle(wx,wy,wr,rad([(0,'#fffbe0',1),(.55,'#c9f8ea',1),(1,'#4fbfca',1)],wx-26,wy-30,170))
        cw=s.clip(f'<circle cx="{wx}" cy="{wy}" r="{wr}"/>'); s.raw(f'<g clip-path="{cw}">')
        chip(wx+2,20,.9,CORAL)
        # dashboard and wheel
        s.path(f'M{wx-140} 104Q{wx} 72 {wx+140} 104V140H{wx-140}Z','#2b2150'); s.path(f'M{wx-140} 104Q{wx} 72 {wx+140} 104',stroke='#5a48a8',sw=6)
        for x_,q in ((-74,'#7dffcf'),(-56,YEL),(58,'#ff8fb0'),(76,'#7dffcf')): s.circle(wx+x_,106,6,q)
        s.circle(wx,104,33,'none',stroke='#a8602f',sw=10); s.circle(wx,104,33,'none',stroke='#d98b45',sw=4); [s.line(wx+12*math.cos(rad_(a)),104+12*math.sin(rad_(a)),wx+46*math.cos(rad_(a)),104+46*math.sin(rad_(a)),'#a8602f',8) for a in range(-60,300,60)]; s.circle(wx,104,10,YEL)
        for d_ in (-1,1): s.path(f'M{wx+2+d_*86} 40Q{wx+d_*84} 84 {wx+d_*31} 90',stroke=darken(CORAL,.14),sw=15.5); s.glove(wx+d_*31,90,180)
        s.raw('</g>')
        s.path(f'M{wx-102} {wy-34}A108 108 0 0 1 {wx-40} {wy-99}',stroke='#ffffff',sw=12,opacity=.9); s.path(f'M{wx-107} {wy-4}A108 108 0 0 0 {wx-106} {wy+10}',stroke='#ffffff',sw=12,opacity=.9); s.poly([(wx+30,wy-124),(wx+62,wy-112),(wx-50,wy+118),(wx-82,wy+98)],'#ffffff',opacity=.13)
        # the lamp
        s.path('M-160 84Q-184 100 -206 82',stroke=VD,sw=22); s.path('M-160 80Q-184 94 -206 78',stroke=VIO,sw=10)
        s.poly([(-198,50),(-198,104),(-246,122),(-246,34)],VIO); s.poly([(-198,82),(-198,104),(-246,122),(-246,92)],VD); s.line(-206,60,-240,48,lighten(VIO,.45),6); s.rect(-262,26,20,104,YEL,r=8); s.rect(-262,92,20,38,'#e2931a',r=8); s.ellipse(-262,78,15,44,'#fffef2'); s.ellipse(-265,78,8,30,'#ffffff')
s.circle(LX,LY,176,rad([(0,'#fffbd8',.9),(.3,'#f0f7b8',.38),(.62,'#9fead2',.14),(1,'#6fd8e0',0)],LX,LY,176))
submarine()

# ------------------------------------------------------------------ company in the water
def fish(x,y,k,rot,col,flip=False):
    with s.at(x,y,k,rot,flip):
        dk={'#ffcf33':'#f2951f','#ff7a59':'#e24a3c','#ff6fae':'#d63f8c'}[col]; s.path('M22 0L48 -18C44 -6 44 6 48 18Z',dk); s.path('M-6 -14Q8 -30 22 -14Z',dk); s.path('M-30 2C-22 -20 14 -20 28 0C14 20 -22 20 -30 2Z',col); s.path('M28 0C14 20 -22 20 -30 2C-8 10 14 8 28 0Z',dk); s.path('M-4 -13Q4 0 -4 13',stroke=lighten(col,.6),sw=5); s.circle(-18,-3,4.6,'#ffffff'); s.circle(-19,-3,2.4,NIGHT)
for x,y,k,r,q in ((1118,424,.86,4,'#ffcf33'),(1168,396,.7,-3,'#ff7a59'),(1176,448,.8,6,'#ff6fae'),(1136,482,.66,0,'#ff7a59'),(1226,418,.62,3,'#ffcf33'),(1246,382,.56,-4,'#ffcf33'),(1090,378,.5,5,'#ff6fae')): fish(x,y,k,r,q)
def jelly(x,y,k,col,rot=0):
    lt,dk=lighten(col,.45),darken(col,.25)
    s.circle(x,y,96*k,rad([(0,col,.42),(1,col,0)],x,y,96*k))
    with s.at(x,y,k,rot):
        for j,(a,b,cc) in enumerate(((-30,10,96),(-12,-10,122),(8,12,130),(28,-8,104))): s.path(f'M{a} 6q{b} {cc*.25:.0f} 0 {cc*.5:.0f}t0 {cc*.5:.0f}',stroke=lt if j%2 else col,sw=6,opacity=.7)
        s.path('M-46 8C-50 -50 50 -50 46 8Q34 20 23 8Q12 20 0 8Q-12 20 -23 8Q-34 20 -46 8Z',col); s.path('M18 -33C42 -22 47 -8 46 8Q34 20 23 8Q30 -14 18 -33Z',dk,opacity=.7); s.path('M-32 -8a30 30 0 0 1 18 -20',stroke='#ffffff',sw=6,opacity=.85)
        s.circle(-12,-4,3.6,NIGHT); s.circle(8,-4,3.6,NIGHT); s.path('M-7 3q5 4 10 0',stroke=NIGHT,sw=2.6)
jelly(44,590,.9,'#ff6fb8',-8); jelly(34,430,.5,'#b27bff',6)
# breath of the submarine, and one question from below
for x,y,r in ((1586,520,7),(1572,494,10),(1589,462,6),(1570,440,5),(1584,410,8)): s.circle(x,y,r,'#e6fdff',opacity=.35); s.circle(x-r*.3,y-r*.3,r*.3,'#ffffff')
QX,QY=1052,752
for x,y,r in ((1118,800,5),(1104,790,8)): s.circle(x,y,r,'none',stroke='#7cc8f0',sw=3,opacity=.8)
s.circle(QX,QY,42,rad([(0,'#8fd8ff',.10),(.7,'#8fd8ff',.20),(1,'#bdf0ff',.5)],QX,QY,42)); s.circle(QX,QY,42,'none',stroke='#a8e4ff',sw=4,opacity=.85); s.path(f'M{QX-28} {QY-8}a29 29 0 0 1 18 -19',stroke='#ffffff',sw=5)
s.label(QX,QY+1,'?',size=62,color='#eafaff',weight=800)
s.save('/home/user/sky-book/art/front-iceberg.svg')
