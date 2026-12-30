import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('wyoming-koger-2','desert',title='One bright picture of bats, dyed darker and darker',
  desc='A dye workshop at dusk. Three huge cloths hang side by side. Each shows the same evening sky with the same nine bats, seen from below, and a yellow ring around every bat in the same places. The left cloth is bright, the middle one is darker and blurred, the right one is almost black and grainy. Chip, in an apron and a yellow headscarf, pulls the darkest cloth out of a vat of dye with a rope. Through an open arch, real bats stream out of a forest at dusk.')
c=s.c; INK=c.ink; cos,sin,rad,pi=math.cos,math.sin,math.radians,math.pi
RED,YEL,TEAL='#d7263d','#ffc42e','#1b998b'; DYE='#1c1150'

# ================================================================== helpers
def fadeL(col,o0,o1,x1=0,y1=0,x2=0,y2=1):
    i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def fadeM(col,o):
    """clear, full, clear from left to right: a soft fold"""
    i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset=".55" stop-color="{col}" stop-opacity="{o}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>'); return f'url(#{i})'
def fadeR(col,o0,mid=.5):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'

# ================================================================== the bats
half='C9 -16 15 -20 21 -29L22.5 -35L26 -28.5C42 -31 58 -21 68 0C60 -4 52 -1 47 8C40 1 31 3 27 12.5C20 7 12 9 7 17'; left='C-12 9 -20 7 -27 12.5C-31 3 -40 1 -47 8C-52 -1 -60 -4 -68 0C-58 -21 -42 -31 -26 -28.5L-22.5 -35L-21 -29C-15 -20 -9 -16 0 -14Z'
s.defs.append(f'<path id="koger2wings" d="M0 -14{half}L0 22L-7 17{left}"/>')
s.defs.append('<path id="koger2bones" d="M22 -28C26 -14 27 0 27 12M23 -28C34 -18 42 -8 47 8M-22 -28C-26 -14 -27 0 -27 12M-23 -28C-34 -18 -42 -8 -47 8M7 -10L22 -28M-7 -10L-22 -28" fill="none" stroke-linecap="round"/>')
s.defs.append('<path id="koger2body" d="M-5 -35C-8 -41 -11 -41 -11 -35C-11 -30 -10 -26 -6 -22C-10 -14 -11 -2 -9 8C-7 18 -4 24 0 25C4 24 7 18 9 8C11 -2 10 -14 6 -22C10 -26 11 -30 11 -35C11 -41 8 -41 5 -35C2 -37 -2 -37 -5 -35Z"/>')
s.defs.append('<path id="koger2tiny" d="M0 0Q-4 -7 -11 -5Q-7 -1 -6 2.5Q-3 0 0 4Q3 0 6 2.5Q7 -1 11 -5Q4 -7 0 0Z"/>')
BATS=[(86,104,.80,-14),(243,88,.64,12),(337,166,.52,24),(190,212,.97,-4),(58,250,.56,18),(308,296,.86,-16),(160,356,.68,10),(74,448,.80,-12),(268,446,.92,10)]   # the same nine in every cloth
def bat(x,y,k,rot,mem,bone,body,blur):
    g=f'transform="translate({f1(x)} {f1(y)}) rotate({rot}) scale({k})"'
    if blur:
        for w,o in ((16,.16),(10,.22),(5,.35)): s.raw(f'<g {g} fill="{mem}" stroke="{mem}" stroke-width="{w}" stroke-linejoin="round" opacity="{o}"><use href="#koger2wings"/><use href="#koger2body"/></g>')
        s.raw(f'<g {g} opacity=".72"><use href="#koger2wings" fill="{mem}"/><use href="#koger2body" fill="{body}"/></g>')
    else: s.raw(f'<g {g}><use href="#koger2wings" fill="{mem}"/><use href="#koger2bones" stroke="{bone}" stroke-width="2.6"/><use href="#koger2body" fill="{body}"/></g>')
def ring(x,y,r):
    s.circle(x+3,y+5,r,'none',stroke='#1d1238',sw=9,opacity=.26); s.circle(x,y,r,'none',stroke='#7a3a12',sw=13); s.circle(x,y,r,'none',stroke='#ffd21f',sw=8.5); s.path(f'M{f1(x-r*.80)} {f1(y-r*.60)}A{f1(r)} {f1(r)} 0 0 1 {f1(x-r*.28)} {f1(y-r*.96)}',stroke='#fff6c4',sw=4)

# ================================================================== a cloth with the picture of the sky
W,H=384,596
def cloth(x,y,rot,t,blur=0,grain=0,amp=1.0,shade=True):
    """one copy of the picture; t = how much dye it has taken up"""
    T=lambda q: mix(q,DYE,t); a=amp
    d=f'M0 0Q{W*.25} {20*a} {W*.5} 3Q{W*.75} {20*a} {W} 0C{W+9*a} {H*.3} {W-11*a} {H*.62} {W+5*a} {H-4}Q{W*.83} {H+20*a} {W*.66} {H}Q{W*.5} {H-18*a} {W*.33} {H+2}Q{W*.16} {H+20*a} {-4*a} {H-2}C{-12*a} {H*.62} {10*a} {H*.3} 0 0Z'
    with s.at(x,y,1,rot):
        if shade: s.raw(f'<g transform="translate(20 22)">'); s.path(d,'#5e1f36',opacity=.38); s.raw('</g>')
        cp=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">')
        s.rect(-20,-10,W+40,H+40,s.grad(T('#2a83da'),T('#55b2ee'),T('#9fdcf5')))
        for cx_,cy_,w_ in ((292,384,250),(70,176,200),(352,60,170),(40,540,230)):          # the same clouds, too
            for dx,dy,ww,q in ((-.02,1.0,1.0,'#ffe3c4'),(.08,0,.72,'#fff6ea'),(-.12,-1.0,.40,'#fff6ea')):
                X,Y,Q=cx_+dx*w_-ww*w_/2,cy_+dy*15,T(q)
                if blur: s.rect(X-7,Y-5,ww*w_+14,26,Q,r=13,opacity=.28); s.rect(X-2,Y-1,ww*w_+4,18,Q,r=9,opacity=.40)
                else: s.rect(X,Y,ww*w_,16,Q,r=8,opacity=.85 if not grain else .5)
        if grain:
            r=random.Random(7)
            for col,n,o in (('#5a4fa8',170,.75),('#070418',170,.8),('#8a7fd0',46,.7)): s.raw(f'<path d="{"".join(f"M{r.randint(0,W)} {r.randint(18,528)}h{q}v{q}h-{q}z" for q in [r.choice((4,5,6)) for _ in range(n)])}" fill="{col}" opacity="{o}"/>')
        for bx,by,k,ro in BATS: bat(bx,by,k*.98,ro,T('#5a2440') if not grain else '#070418',T('#944f5c') if not grain else '#1d1545',T('#d08a45') if not grain else '#070418',blur)
        # hem and top band
        hy=lambda u: (H-58)+a*(8*sin(u*3*pi))
        s.path('M-20 '+f1(hy(0))+''.join(f'L{f1(W*i/12)} {f1(hy(i/12))}' for i in range(13))+f'L{W+20} {f1(hy(1))}V{H+40}H-20Z',T(RED)); s.path('M-20 '+f1(hy(0)+5)+''.join(f'L{f1(W*i/12)} {f1(hy(i/12)+5)}' for i in range(13))+f'L{W+20} {f1(hy(1)+5)}',stroke=T('#ffd98a'),sw=6)
        for i in range(12): u=(i+.5)/12; X,Y=W*u,hy(u)+33; s.poly([(X-13,Y),(X,Y-15),(X+13,Y),(X,Y+15)],T('#ffd98a') if i%2 else T('#fff5e6')); s.poly([(X-5,Y),(X,Y-6),(X+5,Y),(X,Y+6)],T(RED))
        s.path(f'M-10 -10H{W+10}V22H-10Z',T(RED)); s.path(f'M-10 25H{W+10}',stroke=T('#ffd98a'),sw=5)
        for i in range(16): s.circle(W*(i+.5)/16,9,4.5,T('#fff5e6'))
        # folds
        for x0,x1,w_,q,o in ((.04,.02,60,NIGHT,.30),(.30,.36,70,NIGHT,.20),(.62,.56,80,NIGHT,.18),(.97,.99,90,NIGHT,.42),(.17,.15,50,'#ffffff',.20 if t<.8 else .07),(.47,.49,60,'#ffffff',.18 if t<.8 else .06),(.80,.76,50,'#ffffff',.16 if t<.8 else .06)):
            A,B=W*x0,W*x1; s.path(f'M{f1(A-w_/2)} 0C{f1(A-w_/2+6)} {H*.35} {f1(B-w_/2-6)} {H*.7} {f1(B-w_/2)} {H+30}H{f1(B+w_/2)}C{f1(B+w_/2-6)} {H*.7} {f1(A+w_/2+6)} {H*.35} {f1(A+w_/2)} 0Z',fadeM(q,o))
        s.raw('</g>')
        for bx,by,k,ro in BATS: ring(bx,by,k*64+8)          # the marks: never changed
def pin(x,y,col,rot=0):
    with s.at(x,y,1,rot): s.rect(-10,-25,20,54,darken(col,.34),r=6); s.rect(-10,-25,13,54,col,r=6); s.rect(-12,-2,24,7,'#fff5e6',r=3)

# ================================================================== the workshop
s.rect(-2,-2,1604,1004,s.grad('#ffc266','#f79a4b','#e0643f','#a8353f',angle=0))
s.poly([(-10,-10),(330,-10),(1010,1010),(300,1010),(-10,560)],'#fff0b8',opacity=.22); s.poly([(-10,-10),(150,-10),(640,1010),(420,1010),(-10,300)],'#fff0b8',opacity=.20)
r=random.Random(4)
for _ in range(34):                                        # bare bricks show through the plaster
    x,y=r.uniform(0,1340),r.uniform(70,740); s.rect(x,y,r.uniform(34,60),17,r.choice(['#d9632f','#ffb45e','#c9503a']),r=4,opacity=.45)
# the open arch: the real evening
AX,AW,AY=1378,300,120
arch=lambda e: f'M{AX-e} 1010V{AY+150-0}C{AX-e} {AY+20-e} {AX+AW*.25-e} {AY-e} {AX+AW/2} {AY-e}C{AX+AW*.75+e} {AY-e} {AX+AW+e} {AY+20-e} {AX+AW+e} {AY+150}V1010Z'
s.path(arch(26),'#ffd08a'); s.path(arch(10),'#d98a52'); ap=s.clip(f'<path d="{arch(0)}"/>'); s.raw(f'<g clip-path="{ap}">')
s.rect(AX-5,AY-20,AW+20,520,s.grad('#20124f','#4a2478','#a83f78','#f2704e','#ffb950'))
for x,y,z in ((1410,190,3),(1452,160,2.4),(1560,240,3),(1590,170,2.6),(1500,215,2.2),(1422,262,2.2),(1575,310,2.4)): s.circle(x,y,z,'#fff5d0')
P='M1370 540'
for i in range(14): x=1370+i*19; P+=f'q9.500 {-r.uniform(14,40):.0f} 19 {r.uniform(-4,4):.0f}'
for x,y,R_ in ((1366,372,40),(1398,420,42),(1440,462,40),(1604,356,48),(1572,424,44)):
    s.circle(x,y,R_,'#4a1c55')
for x,y,R_ in ((1360,392,36),(1390,446,40),(1610,388,46),(1584,454,40)): s.circle(x,y,R_,'#331244')
s.path(P+'V1010H1370Z','#3a1548'); s.rect(AX-5,585,AW+20,430,s.grad('#5a2350','#7a2f4c')); 
r=random.Random(11)
for i in range(74):                                        # the colony streams out
    u=i/73; x=1466+70*sin(u*5.2+.5)*(.35+u)+u*40+r.uniform(-26,26)*(.4+u*1.2); y=520-410*u+r.uniform(-12,12); k=.38+u*.95
    s.raw(f'<use href="#koger2tiny" transform="translate({f1(x)} {f1(y)}) rotate({r.randint(-35,35)}) scale({k:.2f})" fill="#1a0b33"/>')
s.raw('</g>')
# floor
s.poly([(-2,770),(1602,770),(1602,1002),(-2,1002)],s.grad('#d9774a','#b94f42',angle=0)); s.rect(-2,762,1604,12,'#8f3a3a')
for x in range(-600,2300,150): s.line(800+(x-800)*.62,774,800+(x-800)*1.5,1002,'#a3423c',5,opacity=.7)
for y in (812,872,956): s.line(-2,y,1602,y,'#a3423c',5,opacity=.7)
# beam
s.rect(-2,14,1604,50,'#7a4538'); s.rect(-2,14,1604,11,'#a5644a'); s.rect(-2,54,1604,10,'#5a2f33')
for x,w_ in ((60,210),(520,160),(900,240),(1240,190)): s.path(f'M{x} 40Q{x+w_/2} {34} {x+w_} 41',stroke='#653631',sw=4)
def pulley(x,y,R=26):
    s.path(f'M{x} {y-R-22}V{y}',stroke='#3a2140',sw=12); s.circle(x,y,R,'#3a2140'); s.circle(x,y,R-7,'#8a7fae'); s.circle(x,y,R-15,'#3a2140'); s.circle(x,y,5,YEL)

# ================================================================== vats of dye
def vat_back(cx,cy,rx,ry,dye,hi):
    s.ellipse(cx+14,994,rx*1.12,40,'#5e1f36',opacity=.45); s.ellipse(cx,cy,rx+17,ry+12,'#f0596a'); s.ellipse(cx,cy+3,rx,ry,'#6b1530'); s.ellipse(cx,cy+11,rx-9,ry-6,dye)
    s.path(f'M{cx-rx*.78} {cy+4}A{rx*.86} {ry*.62} 0 0 1 {cx-rx*.10} {cy-ry*.50}',stroke=hi,sw=7); s.path(f'M{cx+rx*.30} {cy+ry*.66}A{rx*.7} {ry*.5} 0 0 0 {cx+rx*.70} {cy+ry*.26}',stroke=hi,sw=5)
def vat_front(cx,cy,rx,ry,dye,pat):
    ro,rio=rx+17,ry+12; col='#c22440'
    body=f'M{cx-ro+7} {cy+4}C{cx-ro-12} {cy+90} {cx-ro+4} {cy+190} {cx-ro+40} 1010H{cx+ro-40}C{cx+ro-4} {cy+190} {cx+ro+12} {cy+90} {cx+ro-7} {cy+4}A{ro-7} {rio-9} 0 0 1 {cx-ro+7} {cy+4}Z'
    s.path(body,col); bp=s.clip(f'<path d="{body}"/>'); s.raw(f'<g clip-path="{bp}">')
    s.path(f'M{cx+rx*.42} {cy}C{cx+rx*.60} {cy+120} {cx+rx*.50} {cy+190} {cx+rx*.36} 1010H{cx+ro+30}V{cy-20}Z','#971a3a'); s.path(f'M{cx-rx*.90} {cy+58}C{cx-rx*.98} {cy+110} {cx-rx*.92} {cy+160} {cx-rx*.84} {cy+196}',stroke='#f0596a',sw=12)
    E=lambda th,off: (cx+(ro-2)*cos(rad(th)),cy+rio*sin(rad(th))+off); n=15
    for off in (17,53): s.path('M'+'L'.join(f'{f1(E(180-12*i,off)[0])} {f1(E(180-12*i,off)[1])}' for i in range(16)),stroke='#ffd98a',sw=6)
    for i in range(n): a0,a1,a2=180-12*i,174-12*i,168-12*i; s.poly([E(a0,47),E(a1,23),E(a2,47)],pat if i<11 else darken(pat,.18))
    s.raw('</g>')
    rim=f'M{cx-ro} {cy}A{ro} {rio} 0 0 0 {cx+ro} {cy}L{cx+rx} {cy+3}A{rx} {ry} 0 0 1 {cx-rx} {cy+3}Z'; s.path(rim,'#e8405a'); s.path(f'M{cx-ro+4} {cy+6}A{ro-2} {rio} 0 0 0 {cx-rx*.2} {cy+rio-2}',stroke='#ff9aa2',sw=5)
    for u,l in ((-.62,40),(-.52,22),(.18,30),(.66,46)): X=cx+ro*u; Y=cy+rio*math.sqrt(1-u*u)-10; s.path(f'M{f1(X)} {f1(Y)}v{l}',stroke=dye,sw=13)
V2=(618,806,178,38); V3=(1046,802,208,44); D2,D3='#3a45ad','#120c32'
vat_back(*V2,D2,'#8a97f0'); vat_back(*V3,D3,'#5a4aa8')

# ================================================================== the three cloths
s.path('M-10 78Q214 96 418 84T838 74L846 50',stroke='#f3d9a0',sw=8); s.circle(846,46,9,'#3a2140'); s.circle(844,44,3.5,'#8a7fae')
cloth(22,92,-.8,0); cloth(434,88,.6,.50,blur=1)
for x,y,q,ro in ((40,96,TEAL,4),(214,100,YEL,0),(390,92,TEAL,-4),(452,92,YEL,3),(626,96,TEAL,0),(800,92,YEL,-4)): pin(x,y,q,ro)
# dye drips off the second one
for x,y,q in ((486,716,1.0),(548,742,.8),(622,722,1.1),(700,760,.8),(764,728,1.0),(540,778,.6),(690,712,.7)):
    s.path(f'M{x} {f1(y-15*q)}C{f1(x+2*q)} {f1(y-6*q)} {f1(x+9*q)} {f1(y-1*q)} {f1(x+9*q)} {f1(y+7*q)}A{f1(9*q)} {f1(9*q)} 0 0 1 {f1(x-9*q)} {f1(y+7*q)}C{f1(x-9*q)} {f1(y-1*q)} {f1(x-2*q)} {f1(y-6*q)} {x} {f1(y-15*q)}Z',D2); s.circle(x-3*q,y+6*q,2.6*q,'#c4ccff')
for x,w_ in ((560,58),(690,44)): s.path(f'M{x-w_/2} 822a{w_/2} {w_*.12} 0 1 0 {w_} 0a{w_/2} {w_*.12} 0 1 0 {-w_} 0Z',stroke='#8a97f0',sw=4)
# the third one comes up out of the vat on a rod
RP='#f3d9a0'
s.path('M868 196L1040 88L1214 196',stroke=RP,sw=8); s.path('M1040 90V30H1272',stroke=RP,sw=8)
cp=s.clip('<path d="M700 0H1330V800H1222C1200 822 1130 836 1046 836S880 822 858 800H700Z"/>'); s.raw(f'<g clip-path="{cp}">'); cloth(850,210,0,.92,grain=1,amp=.8,shade=False); s.raw('</g>')
s.path('M850 812C900 834 980 842 1046 842S1190 834 1238 812',stroke='#5a4aa8',sw=5)          # where the cloth meets the dye
s.rect(846,184,392,20,'#5a2f33',r=10); s.rect(846,184,392,9,'#b5764f',r=5); s.circle(850,194,14,YEL); s.circle(1234,194,14,YEL)
pulley(1040,52); pulley(1272,52)
vat_front(*V2,D2,'#ffd98a'); vat_front(*V3,D3,'#8fd0f0')

# ================================================================== the bench: a pot of yellow wax for the rings, and more copies
s.poly([(-10,808),(378,808),(404,852),(-10,852)],'#4cc7b4'); s.poly([(-10,808),(378,808),(381,814),(-10,814)],'#8ff0dd'); s.rect(-10,852,414,160,TEAL); s.rect(-10,852,414,12,'#127a72'); s.rect(380,864,24,150,'#127a72')
for x in (120,250): s.line(x,866,x,1002,'#127a72',5)
def roll(x,y,w=176,R=25):
    """a rolled-up copy of the bright picture"""
    s.rect(x+6,y-R+8,w,2*R,NIGHT,r=R*.6,opacity=.25); d=f'M{x} {y-R}H{x+w}A{R*.5} {R} 0 0 1 {x+w} {y+R}H{x}A{R*.5} {R} 0 0 1 {x} {y-R}Z'; cp=s.clip(f'<path d="{d}"/>'); s.path(d,'#55b2ee'); s.raw(f'<g clip-path="{cp}">'); s.rect(x-20,y-R,34,2*R,RED); s.rect(x+14,y-R,5,2*R,'#ffd98a')
    for a,b,q in ((x+58,y-14,26),(x+112,y+20,30),(x+158,y-16,22)): s.circle(a,b,q,'none',stroke='#7a3a12',sw=10); s.circle(a,b,q,'none',stroke='#ffd21f',sw=6.5)
    s.rect(x-20,y+R*.35,w+50,R,DYE,opacity=.28); s.rect(x-10,y-R+5,w+10,6,'#ffffff',r=3,opacity=.55); s.raw('</g>')
    s.ellipse(x+w,y,R*.5,R,'#fff5e6'); s.path(f'M{x+w} {y-R*.72}A{R*.34} {R*.72} 0 0 1 {x+w} {y+R*.62}A{R*.26} {R*.52} 0 0 1 {x+w} {y-R*.42}A{R*.16} {R*.32} 0 0 1 {x+w} {y+R*.18}',stroke='#2a83da',sw=4)
roll(196,806); roll(176,776); roll(206,748)
# the wax pot
s.ellipse(94,836,92,14,'#127a72',opacity=.8); s.path('M10 762C2 800 22 834 60 838H128C166 834 186 800 178 762Z','#c9703a'); s.path('M120 762C134 800 116 830 96 838H128C166 834 186 800 178 762Z','#954a2b'); s.path('M24 778C22 800 34 818 48 824',stroke='#f3a869',sw=8)
s.ellipse(94,760,92,22,'#e8935a'); s.ellipse(94,762,80,16.5,'#7a3a22'); s.ellipse(94,765,76,14,'#ffd21f'); s.path('M34 762q22 -9 52 -8',stroke='#fff6c4',sw=5)
s.path('M128 778c0 12 -2 26 2 34q7 8 13 0c3 -10 -1 -24 3 -36Z','#ffd21f'); s.path('M154 774q-1 14 3 20q6 4 9 -4q1 -10 1 -20Z','#f0a81c')
s.path('M118 762L196 646',stroke='#8a4b2a',sw=13); s.path('M116 760L192 646',stroke='#c98a52',sw=6); s.path('M126 750L108 772L132 768L140 756Z','#fff0a8')

# ================================================================== Chip pulls the rope
CX,CY,CS,LEAN=1440,652,268,7; K=CS/200; COL=TEAL; W_=lambda u,v: (CX+K*(u*cos(rad(LEAN))-v*sin(rad(LEAN))),CY+K*(u*sin(rad(LEAN))+v*cos(rad(LEAN))))
H1,H2=(1287,480),(1296,664)
s.ellipse(1458,884,150,20,'#5e1f36',opacity=.45)
s.path(f'M1292 58L{H1[0]} {H1[1]}L{H2[0]} {H2[1]}',stroke='#a8793f',sw=11); s.path(f'M1290 58L{H1[0]-2} {H1[1]}L{H2[0]-2} {H2[1]}',stroke=RP,sw=7)
s.path(f'M{H2[0]} {H2[1]}C1306 740 1296 800 1322 866C1340 912 1420 940 1500 930C1580 918 1600 962 1530 972C1470 978 1420 964 1440 946',stroke='#a8793f',sw=11); s.path(f'M{H2[0]-2} {H2[1]-2}C1304 738 1294 798 1320 864C1338 910 1418 938 1498 928C1578 916 1598 960 1528 970C1468 976 1418 962 1438 944',stroke=RP,sw=7)
def arm(p,b,q):
    for w_,q_ in ((17*K+5,darken(COL,.42)),(17*K,darken(COL,.10))): s.path(f'M{f1(p[0])} {f1(p[1])}Q{f1(b[0])} {f1(b[1])} {f1(q[0])} {f1(q[1])}',stroke=q_,sw=f1(w_))
arm(W_(-84,6),(1262,640),H1)
s.chip(CX,CY,CS,pose='run',mood='joy',arms=False,rotate=LEAN,shadow=False,look=(-6,-4),color=COL,shoes=RED)
with s.at(CX,CY,K,LEAN):                                   # apron, the braced leg, headscarf
    s.path('M-34 100Q-84 132 -112 104',stroke=darken(COL,.42),sw=21); s.path('M-34 100Q-84 132 -112 104',stroke=darken(COL,.10),sw=17); s.path('M-132 116a24 22 0 0 1 48 0Z',RED); s.path('M-124 106a17 15 0 0 1 11 -8',stroke='#ff7a80',sw=5); s.rect(-134,113,52,8,darken(RED,.3),r=4)
    s.path('M-101 56Q0 78 101 56L93 116Q50 130 6 128Q-22 126 -46 108Q-66 95 -97 90Z','#fff5e6'); s.path('M50 68Q78 64 101 56L93 116Q68 123 42 126Z','#e4cfc8'); s.path('M-97 90Q-66 95 -46 108Q-22 126 6 128',stroke='#e4cfc8',sw=5); s.path('M-101 56Q0 78 101 56',stroke=RED,sw=9)
    for x,y,z,q in ((-64,82,7,'#3a45ad'),(6,96,8,'#5a4aa8'),(30,112,10,'#2b2370'),(74,88,7,'#3a45ad'),(-20,106,6,YEL),(-86,74,4,YEL),(52,86,4,'#5a4aa8')): s.circle(x,y,z,q)
    s.path('M-6 -170C-44 -186 -58 -206 -42 -216C-24 -224 -8 -200 0 -180C8 -202 26 -222 42 -212C54 -200 40 -184 8 -170Z','#e39a0c'); s.path('M-10 -172C-38 -186 -50 -202 -40 -210',stroke=YEL,sw=7); s.circle(0,-174,13,YEL)
    wr='M-100 -76C-108 -146 -58 -174 0 -172C58 -174 108 -146 100 -76Q50 -98 0 -98T-100 -76Z'; s.path(wr,YEL); q=s.clip(f'<path d="{wr}"/>'); s.raw(f'<g clip-path="{q}">'); s.path('M40 -180C64 -150 62 -120 44 -90L120 -60V-180Z','#e39a0c')
    for x,y in ((-72,-118),(-40,-144),(-26,-114),(4,-140),(22,-112),(46,-150),(66,-118),(86,-138),(-88,-92),(90,-94)): s.circle(x,y,8.5,RED); s.circle(x,y,3.6,'#fff5e6')
    s.raw('</g>'); s.path('M-98 -80Q-50 -101 0 -101T98 -80',stroke='#fff0b8',sw=7)
arm(W_(101,14),W_(4,140),H2)
def fist(x,y,k,rot=0):
    """a glove closed around a rope"""
    with s.at(x,y,k,rot):
        G='M-24 -22C-8 -31 18 -29 25 -16C31 -4 30 14 22 23C10 31 -14 30 -24 22C-32 12 -32 -12 -24 -22Z'; s.raw(f'<path d="{G}" transform="translate(3 5)" fill="{INK}" opacity=".35"/>'); s.path(G,'#ffffff','#8f7fb8',4); s.path('M25 -14C31 -2 30 14 22 23C12 30 -4 30 -14 27C10 20 22 6 25 -14Z','#d9d3ee')
        s.path('M-29 -8H4M-30 6H6M-26 18H2',stroke='#8f7fb8',sw=3.5)
fist(*H1,1.08,4); fist(*H2,1.08,-4)

# ================================================================== a visitor hangs from the beam
with s.at(1520,60,.96):
    s.path('M-9 0V16M9 0V16',stroke='#3a2140',sw=6); s.path('M-15 12C-50 34 -54 96 -26 124H26C54 96 50 34 15 12Z','#6b2a4a'); s.path('M4 12C-2 50 -4 90 2 124H26C54 96 50 34 15 12Z','#4e1c3b'); s.path('M-30 44C-38 66 -36 92 -24 112',stroke='#a85a70',sw=5); s.path('M2 20Q-4 70 2 122',stroke='#a85a70',sw=4)
    for sx in (-1,1): s.path(f'M{sx*14} 158C{sx*20} 184 {sx*36} 184 {sx*32} 158Q{sx*28} 146 {sx*18} 148Z','#b8702f'); s.path(f'M{sx*19} 160C{sx*22} 174 {sx*30} 174 {sx*28} 160Z','#f2a0a0')
    s.circle(0,140,31,'#e09a4a'); s.path('M31 140A31 31 0 0 1 -14 167.600C14 160 26 144 22 118A31 31 0 0 1 31 140Z','#c47a32'); s.ellipse(0,126,13,10,'#f3c07a'); s.ellipse(0,123,5,3.6,'#3a1520'); s.path('M-6 116Q0 112 6 116',stroke='#3a1520',sw=3)
    for sx in (-1,1): s.circle(sx*14,143,8.5,NIGHT); s.circle(sx*14-3,140,3,'#ffffff')

# ================================================================== labels
s.tag(414,48,'Same bats, same rings',fill='#ffd21f',size=42,color=INK)
s.tag(196,932,'Bright and easy',fill='#fff5e6',size=40,color=INK); s.tag(618,945,'Made darker',fill='#fff5e6',size=40,color=INK); s.tag(1046,945,'Nearly night',fill='#fff5e6',size=40,color=INK)
s.save('/home/user/sky-book/art/wyoming-koger-2.svg')
