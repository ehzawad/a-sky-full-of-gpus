import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import re

s=Scene('yale-cohan-2','cobalt',title='A quilt of science with missing patches',
  desc='In a sunny quilt workshop, Chip stands on a ladder in front of a giant quilt that looks like a page of text. Its patches show science pictures, and four are missing. Chip lifts a patch with the missing piece of a long DNA strand towards the hole above. Behind, BERT, a twin of Chip in another color, plays the same game on a quilt of everyday pictures, with the middle of a long dog.')
c=s.c; R=random.Random(4)
INK='#0b1b57'; CREAM='#fff4d9'; GOLD='#ffd83d'; CORAL='#ff5d5d'; MINT='#23d3a3'; NAVY='#1a3796'; COB='#2f6bff'; SKY='#9fd0ff'; PINK='#ff8fb8'; VIO='#7a5cf0'; ORA='#ff9d3d'; TEAL='#0fa3a3'
HOLE='#17338c'

# =================================================================== helpers
def P(pts,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if close else '')
def app(name,x,y,size,edge='#fff8e6',ew=2.4,rotate=0,flip=False):
    """a prop as a stitched-on cloth cut-out: a pale edge all around it"""
    b=PROPS[name]; b=re.sub(r'<defs>.*?</defs>','',b); b=re.sub(r'fill="(?!none)[^"]*"',f'fill="{edge}"',b); b=re.sub(r'stroke="(?!none)[^"]*"',f'stroke="{edge}"',b); z=size/32
    s.raw(f'<g transform="translate({f1(x)} {f1(y)}) rotate({rotate}) scale({"-" if flip else ""}{z:.3f} {z:.3f}) translate(-16 -16)" stroke="{edge}" stroke-width="{ew}" stroke-linejoin="round" stroke-linecap="round">{b}</g>'); s.prop(name,x,y,size,flip=flip,rotate=rotate)

# =================================================================== cloth
def patch(x,y,w,h,bg,draw=None,pat=None):
    """one patch of cloth: x,y = top left"""
    s.rect(x+2,y+4,w,h,'#0b1b57',r=9,opacity=.20); s.rect(x,y,w,h,bg,r=9)
    if pat:
        cp=s.clip(f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{f1(h)}" rx="9"/>'); s.raw(f'<g clip-path="{cp}">'); pat(x,y,w,h,bg); s.raw('</g>')
    s.path(f'M{f1(x+w)} {f1(y+9)}V{f1(y+h-9)}a9 9 0 0 1 -9 9H{f1(x+9)}q-6 0 -8 -5H{f1(x+w-13)}a9 9 0 0 0 8 -8V{f1(y+1)}q5 2 5 8Z',darken(bg,.18),opacity=.8)
    s.path(f'M{f1(x+13)} {f1(y+7)}H{f1(x+w-14)}M{f1(x+w-8)} {f1(y+13)}V{f1(y+h-14)}M{f1(x+w-14)} {f1(y+h-8)}H{f1(x+13)}M{f1(x+7)} {f1(y+h-14)}V{f1(y+13)}',stroke=lighten(bg,.5) if lum(bg)<.6 else darken(bg,.25),sw=2.6,dash='9 8',cap='butt')
    if draw: draw(x+w/2,y+h/2)
def dots(x,y,w,h,bg):
    for j in range(int(h//17)+1):
        for i in range(int(w//17)+2): s.circle(x+4+i*17+(8 if j%2 else 0),y+6+j*17,3.6,lighten(bg,.45))
def stripes(x,y,w,h,bg):
    for i in range(int((w+h)//18)+1): s.poly([(x+i*18,y),(x+i*18+8,y),(x+i*18+8-h,y+h),(x+i*18-h,y+h)],lighten(bg,.30))
def hole(x,y,w,h,q='#8fc0ff'):
    """an empty place: the wall shows through, threads hang loose"""
    s.rect(x,y,w,h,HOLE,r=9); s.path(f'M{f1(x)} {f1(y+h-9)}V{f1(y+9)}a9 9 0 0 1 9 -9H{f1(x+w-9)}a9 9 0 0 1 9 9H{f1(x+10)}V{f1(y+h)}a9 9 0 0 1 -10 -9Z','#0f2468')
    s.path(f'M{f1(x+14)} {f1(y+16)}H{f1(x+w-12)}V{f1(y+h-12)}H{f1(x+17)}V{f1(y+18)}',stroke=q,sw=4.5 if q==GOLD else 4,dash='11 9',cap='round')
    q=random.Random(f'{x}{y}')
    for px,py,a in ((x+w*.2,y+1,1),(x+w*.82,y+1,1),(x+w-1,y+h*.72,0),(x+w*.55,y+h-1,-1)):
        s.path(f'M{f1(px)} {f1(py)}q{f1(q.uniform(-9,9))} {f1(8*a+4)} {f1(q.uniform(-6,10))} {f1(15*a+3)}',stroke='#ffe9b8',sw=3)

# ------------------------------------------------------------------- the DNA strand, one long wave through a whole row
LAM=214.; AMP=37; YC=172
def dna(x0,x1,dx=0,dy=0):
    """the part of the strand between x0 and x1"""
    ph=lambda x:2*math.pi*(x-20)/LAM; wave=lambda sgn,a,b: 'M'+'L'.join(f'{f1(a+(b-a)*i/14+dx)} {f1(YC+sgn*AMP*math.sin(ph(a+(b-a)*i/14))+dy)}' for i in range(15))
    q=LAM/4; lo=int((x0-20)//(LAM/2))-1; hi=int((x1-20)//(LAM/2))+2; front=['',''];bk=['',''];over=['','']
    for n in range(lo,hi):
        a,b=20+n*LAM/2-q,20+n*LAM/2+q; f=0 if n%2==0 else 1             # around every crossing one strand is in front
        front[f]+=wave(1 if f==0 else -1,a,b); bk[1-f]+=wave(-1 if f==0 else 1,a,b); m=(a+b)/2; over[f]+=wave(1 if f==0 else -1,m-q*.62,m+q*.62)
    s.path(bk[0],stroke='#c93a55',sw=15,cap='butt'); s.path(bk[1],stroke='#dba21c',sw=15,cap='butt')
    k0=int((x0-20)//(LAM/10))-1; cols=['#ffffff',MINT,PINK,SKY]
    for i in range(k0,int((x1-20)//(LAM/10))+2):
        if i%5==0: continue
        x=20+i*LAM/10; h=AMP*math.sin(ph(x)); s.path(f'M{f1(x+dx)} {f1(YC-h+dy)}V{f1(YC+h+dy)}',stroke=cols[i%4],sw=8,cap='butt')
    for f in (0,1): s.path(over[f],stroke='#2b1c8c',sw=22,cap='butt'); s.path(front[f],stroke=(CORAL,GOLD)[f],sw=15.5,cap='butt')
def dna_patch(x,w,bg='#1f44b8',dx=0,dy=0):
    y,h=114,116; patch(x+dx,y+dy,w,h,bg); cp=s.clip(f'<rect x="{f1(x+dx+3)}" y="{f1(y+dy+3)}" width="{f1(w-6)}" height="{h-6}" rx="7"/>'); s.raw(f'<g clip-path="{cp}">'); dna(x,x+w,dx,dy); s.raw('</g>')

# =================================================================== science pictures, cut from cloth (each about 80 units, centred on x,y)
EDGE='#fff8e6'
def cut(d,fill,sw=8,edge=EDGE): s.raw(f'<path d="{d}" fill="{fill}" stroke="{edge}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" paint-order="stroke"/>')
def cc(x,y,r,fill,sw=8,edge=EDGE): s.raw(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}" fill="{fill}" stroke="{edge}" stroke-width="{sw}" paint-order="stroke"/>')
def atom(x,y):
    with s.at(x,y):
        for a in (0,60,120): s.raw(f'<ellipse rx="41" ry="15" fill="none" stroke="#ffffff" stroke-width="6" transform="rotate({a})"/>')
        for px,py,q in ((-6,-4,CORAL),(7,-3,GOLD),(0,7,CORAL)): cc(px,py,9,q,3)
        for px,py in ((41,0),(-20.5,-35.5),(-20.5,35.5)): s.circle(px,py,7.5,GOLD)
def flask(x,y):
    with s.at(x,y):
        cut('M-13 -36H13V-12L36 28q7 13 -8 13H-28q-15 0 -8 -13L-13 -12Z','#dff0ff'); s.path('M-24 8H24L36 28q7 13 -8 13H-28q-15 0 -8 -13Z',MINT); s.path('M8 8H24L36 28q7 13 -8 13H8q14 -14 0 -33Z','#17a884'); s.rect(-19,-42,38,10,CORAL,r=5)
        for px,py,r in ((-12,24,5),(4,16,4),(12,30,6)): s.circle(px,py,r,'#ffffff',opacity=.85)
        s.path('M-6 -26V-10L-16 6',stroke='#ffffff',sw=5)
def chain(x,y,n=8,w=196):
    """a long molecule"""
    q=[(x-w/2+w*i/(n-1),y+(16 if i%2 else -16)) for i in range(n)]; s.path(P(q,False),stroke=INK,sw=9); s.path(P([(a+3,b+13) for a,b in q[2:4]],False)+P([(a+2,b-12) for a,b in q[5:7]],False),stroke=INK,sw=5)
    for i,yy in ((1,34),(4,-34),(6,-34)): s.path(f'M{f1(q[i][0])} {f1(q[i][1])}v{yy*.62}',stroke=INK,sw=7); cc(q[i][0],q[i][1]+yy*.72,8.5,SKY,0); s.circle(q[i][0]-2.5,q[i][1]+yy*.72-2.5,2.6,'#ffffff')
    for i,(a,b) in enumerate(q): z=(CORAL,GOLD,MINT,CORAL,VIO,GOLD,CORAL,MINT)[i%8]; s.circle(a,b,14,darken(z,.25)); s.circle(a-1.5,b-1.5,12,z); s.circle(a-5,b-5,3.6,'#ffffff')
def pills(x,y):
    with s.at(x-2,y,1,-38): cut('M-40 0a17 17 0 0 1 17 -17H23a17 17 0 0 1 0 34H-23a17 17 0 0 1 -17 -17Z','#ffffff'); s.path('M0 -17H23a17 17 0 0 1 0 34H0Z',CORAL); s.path('M0 6H39a17 17 0 0 1 -16 11H0Z','#d63b52'); s.path('M-38 6H0V17H-23a17 17 0 0 1 -15 -11Z','#d6def5'); s.path('M-24 -9H16',stroke='#ffffff',sw=4,opacity=.8)
    cc(x+33,y+27,13,GOLD,6); s.path(f'M{x+25} {y+22}l16 10',stroke='#d99a12',sw=4)
def microscope(x,y):
    with s.at(x,y):
        cut('M-34 40V32q0 -6 6 -6H30q6 0 6 6V40Z','#ffffff'); cut('M10 28C34 18 40 -14 12 -26L18 -36C54 -20 50 24 26 30Z',NAVY,7); cut('M-32 10H12V18H-32Z',NAVY,6); s.rect(-28,5,18,6,MINT,r=2)
        with s.at(-1,-14,1,28): cut('M-9 -30H9V18H-9Z',CORAL,7); s.rect(2,-30,7,48,'#d63b52'); s.rect(-6,-41,12,12,NAVY,r=3); s.rect(-5,18,10,9,NAVY,r=2); s.rect(-9,-8,18,7,'#ffffff')
        s.circle(31,6,7,GOLD); s.rect(-34,33,70,7,'#cfd9f7')
def cell(x,y):
    with s.at(x,y): cut('M-62 2C-66 -30 -30 -42 0 -38C34 -44 66 -26 62 6C62 32 30 40 0 37C-34 42 -60 30 -62 2Z','#ffd7e6'); s.path('M52 -22C58 -14 62 -4 62 6C62 32 30 40 0 37C-24 40 -46 36 -56 20C-20 36 44 26 52 -22Z','#ffb0cd'); s.circle(-12,-1,20,VIO); s.path('M-2 -18A20 20 0 0 1 -22 16A24 24 0 0 0 -2 -18Z','#5a3fd0'); s.circle(-16,-5,6,'#c7b8ff')
    for px,py,q,r in ((24,-18,MINT,-20),(36,10,MINT,30),(6,26,ORA,10),(-44,8,ORA,70)):
        with s.at(x+px,y+py,1,r): s.rect(-11,-5.5,22,11,q,r=5.5); s.path('M-5 -2l3 5l3 -5l3 5',stroke='#ffffff',sw=2)
def virus(x,y):
    with s.at(x,y):
        for a in range(0,360,36): z=math.radians(a); s.line(20*math.cos(z),20*math.sin(z),36*math.cos(z),36*math.sin(z),'#0f7f74',6); s.circle(38*math.cos(z),38*math.sin(z),6.5,'#0f7f74')
        s.circle(0,0,28,'#0fa391'); s.path('M10 -26A28 28 0 0 1 -20 19.6A33 33 0 0 0 10 -26Z','#0b7f74')
        for px,py,r in ((-9,-9,7),(9,3,5.5),(-6,11,4.5)): s.circle(px,py,r,'#8ff0d8')
def leaf(x,y):
    with s.at(x,y,1,12): cut('M-6 40C-44 14 -30 -28 6 -42C36 -18 34 22 -6 40Z','#2fc26e'); s.path('M6 -42C36 -18 34 22 -6 40Z','#1c9c5b'); s.path('M6 -30L-8 46M1 -6l16 -10M-2 12l20 -8M2 -14l-14 -8M-1 6l-20 -8',stroke='#d9ffd0',sw=4)
def planet_(x,y):
    with s.at(x,y,1,-18):
        s.path('M-50 0A50 14 0 0 1 50 0',stroke=GOLD,sw=8); s.circle(0,0,28,ORA); s.path('M8 -27A28 28 0 0 1 -22 17.4A34 34 0 0 0 8 -27Z','#e2702a'); s.path('M-26 -9q26 9 52 0M-27 6q14 6 30 5',stroke='#ffd0a0',sw=5); s.path('M-50 0A50 14 0 0 0 50 0',stroke=GOLD,sw=8)
    for px,py,r in ((-52,-30,4),(46,-34,5),(56,24,3.4),(-44,32,3.4)): s.poly([(x+px,y+py-r*2),(x+px+r*.6,y+py-r*.6),(x+px+r*2,y+py),(x+px+r*.6,y+py+r*.6),(x+px,y+py+r*2),(x+px-r*.6,y+py+r*.6),(x+px-r*2,y+py),(x+px-r*.6,y+py-r*.6)],'#ffffff')
def pulse(x,y):
    with s.at(x-52,y+2): cut('M0 36C-46 6 -38 -34 -14 -34C-4 -34 0 -26 0 -22C0 -26 4 -34 14 -34C38 -34 46 6 0 36Z',CORAL); s.path('M14 -34C38 -34 46 6 0 36C28 6 28 -20 14 -34Z','#d63b52'); s.path('M-22 -20q-6 6 -5 14',stroke='#ffc0b4',sw=6)
    s.path(f'M{x-88} {y+2}H{x-66}l9 -20l13 40l9 -20H{x+4}l10 -30l16 58l13 -40l8 12H{x+92}',stroke='#ffffff',sw=7)
def tubes(x,y):
    with s.at(x,y):
        for i,(q,h) in enumerate(((CORAL,28),(GOLD,40),(MINT,20))): X=-30+i*30; cut(f'M{X-9} -36H{X+9}V26a9 9 0 0 1 -18 0Z','#e6f2ff',5); s.path(f'M{X-9} {35-h}H{X+9}V26a9 9 0 0 1 -18 0Z',q); s.path(f'M{X+3} {35-h}H{X+9}V26a9 9 0 0 1 -6 8Z',darken(q,.2)); s.rect(X-12,-40,24,7,'#ffffff',r=3)
        s.rect(-46,2,92,10,NAVY,r=4)

# =================================================================== the everyday dog, one long dog through a whole row
def dog(x0,x1,dx=0,dy=0):
    B,B2,L_='#c07238','#9a5226','#ecb478'
    s.raw(f'<g transform="translate({f1(dx)} {f1(dy)})">')
    if x1>780: s.path('M806 164C838 168 862 150 866 126',stroke=B,sw=15)
    for X in (178,226,738,790):
        if x0-30<X<x1+10: s.rect(X,186,24,36,B2 if X in (226,790) else B,r=8); s.rect(X-7,213,32,12,L_,r=6)
    s.rect(140,138,686,64,B,r=32); s.path('M150 184H816Q800 202 784 202H176Q160 202 150 184Z',L_)
    a,b=252,684; n=0; X=a
    while X<b:
        w=min(24,b-X); 
        if X+w>x0-2 and X<x1+2: s.rect(X,132,w+.6,76,(VIO,'#ffffff',PINK,'#ffffff')[n%4]); s.path(f'M{f1(X+w/2)} 137V203',stroke=('#b9a4ff','#dbe4fb','#ffd0e0','#dbe4fb')[n%4],sw=3,dash='6 5',cap='butt')
        X+=24; n+=1
    for X in (a-12,b): s.rect(X,128,14,84,'#fff0c2',r=6); s.rect(X+8,128,6,84,'#e6c98a',r=3)
    if x0<200:
        s.path('M70 150C74 138 96 136 104 124C128 110 160 122 164 150C166 178 146 190 122 190H78C56 188 52 158 70 150Z',B); s.path('M70 168C84 176 104 178 122 172C126 184 116 190 104 190H78C62 188 60 176 70 168Z',L_)
        s.ellipse(62,158,11,9,'#2a1a22'); s.circle(59,155,2.8,'#ffffff'); s.circle(112,146,6.6,'#2a1a22'); s.circle(110,143,2.3,'#ffffff'); s.path('M80 178q12 8 24 -2',stroke='#7a3f22',sw=4); s.path('M136 124C162 120 176 144 170 182C166 200 142 198 140 176C138 156 126 140 136 124Z','#7a3f22')
    s.raw('</g>')
def dog_patch(x,w,bg='#8fd0ff',dx=0,dy=0):
    y,h=114,116; patch(x+dx,y+dy,w,h,bg); cp=s.clip(f'<rect x="{f1(x+dx+3)}" y="{f1(y+dy+3)}" width="{f1(w-6)}" height="{h-6}" rx="7"/>'); s.raw(f'<g clip-path="{cp}">'); dog(x,x+w,dx,dy); s.raw('</g>')

# =================================================================== the two quilts have the same plan, only the cloth differs
def rail(x0,x1,y,w=16):
    s.rect(x0,y-w/2+10,x1-x0,w,NIGHT,r=w/2,opacity=.25); s.rect(x0,y-w/2,x1-x0,w,'#d9803f',r=w/2); s.rect(x0+6,y-w*.34,x1-x0-12,w*.24,'#ffc07a',r=2)
def quilt_base(edge,cloth,weave,ear=0,back='#ffb03a'):
    W,H=940,772; e=ear
    s.path(f'M14 14H{W+16-e}L{W+16} {14+e}V{H+16}H14Z',NIGHT,opacity=.28)
    s.path(f'M0 0H{W-e}L{W} {e}V{H-4}Q{W*.92} {H+10} {W*.84} {H-2}T{W*.66} {H}T{W*.5} {H-2}T{W*.33} {H}T{W*.16} {H-2}T0 {H-4}Z',edge)
    top=f'H{W-16}' if not e else f'H{W-e+16}L{W-16} {e-16}'; s.path(f'M16 16{top}V{H-20}H16Z',cloth); cp=s.clip(f'<path d="M16 16{top}V{H-20}H16Z"/>'); s.raw(f'<g clip-path="{cp}">'); weave(); s.raw('</g>')
    s.path(f'M{W-9} {e+12}V{H-10}H8V8H{W-e-10}',stroke=lighten(edge,.6),sw=3,dash='12 9',cap='butt')
    if e:
        s.path(f'M{W-e} 0L{W} {e}L{W-e+6} {e+16}L{W-e-14} {e-2}Z',NIGHT,opacity=.18); s.path(f'M{W-e} 0L{W} {e}Q{W-e*.5} {e+6} {W-e-4} {e+2}Q{W-e-6} {e*.5} {W-e} 0Z',edge); s.path(f'M{W-e} 0L{W} {e}Q{W-e*.6} {e*.92} {W-e+13} {e-13}Q{W-e+6} {e*.45} {W-e} 0Z',back); s.path(f'M{W-e} 0L{W} {e}L{W-e*.72} {e*.62}Z',lighten(back,.35))
def folds(ear=0):
    """soft waves in the hanging cloth"""
    cp=s.clip(f'<path d="M0 0H{940-ear}L940 {ear}V768H0Z"/>'); s.raw(f'<g clip-path="{cp}">')
    for x,w in ((-6,20),(184,30),(404,26),(744,28),(912,24)):
        s.path(f'M{x} 0C{x+16} 240 {x-14} 520 {x+4} 768H{x+4+w}C{x+w-6} 520 {x+w+18} 240 {x+w} 0Z','#0b1b57',opacity=.055)
        s.path(f'M{x+w} 0C{x+w+18} 240 {x+w-6} 520 {x+4+w} 768H{x+w+34}C{x+w+22} 520 {x+w+46} 240 {x+w+28} 0Z','#ffffff',opacity=.10)
    s.raw('</g>')
def pin(x,y,q):
    s.rect(x-8,y-22,17,46,NIGHT,r=4,opacity=.2); s.rect(x-10,y-26,17,46,q,r=4); s.rect(x+1,y-26,6,46,darken(q,.25),r=3); s.rect(x-12,y-8,21,6,'#e9eefc',r=3)
def graph_paper(): s.path(''.join(f'M{x} 16V752' for x in range(42,924,24))+''.join(f'M16 {y}H924' for y in range(30,752,24)),stroke='#dfe6f5',sw=2)
def gingham():
    for x in range(16,924,36): s.rect(x,16,18,736,'#ff9db0',opacity=.45)
    for y in range(16,752,36): s.rect(16,y,908,min(18,752-y),'#ff9db0',opacity=.45)
V1,V2='#5b41d8','#6b52e8'
def science():
    quilt_base('#1cc49a',CREAM,graph_paper,ear=92)
    patch(42,30,590,66,GOLD)
    for x,w,q in ((42,154,V1),(206,130,V2),(346,180,V1),(736,162,V2)): dna_patch(x,w,q)
    patch(42,254,112,102,COB,atom); patch(424,254,106,102,SKY,flask); patch(540,254,150,102,GOLD); patch(700,254,60,102,ORA,pat=dots); patch(770,254,128,102,PINK,virus)
    patch(42,380,236,102,'#ffffff',chain); patch(288,380,50,102,MINT,pat=dots); patch(348,380,120,102,COB,pills); patch(478,380,250,102,GOLD); patch(738,380,60,102,COB,pat=stripes); patch(808,380,90,102,GOLD,leaf)
    patch(42,506,112,102,ORA,microscope); patch(324,506,170,102,PINK,cell); patch(504,506,238,102,GOLD,pat=dots)
    patch(42,632,150,102,V1,planet_); patch(202,632,220,102,MINT,pulse); patch(432,632,120,102,COB,tubes); patch(562,632,160,102,CORAL,pat=dots); patch(732,632,166,102,SKY,lambda x,y: app('brain',x,y,88))
    folds(92); hole(536,114,190,116,GOLD); hole(164,254,250,102); hole(164,506,150,102); hole(752,506,146,102); s.label(337,62,'A science paper',size=49,weight=800,color=INK); s.label(290,304,'hidden word',size=34,color='#ffffff',weight=800); s.label(239,558,'?',size=74,color='#ffffff',weight=900); s.label(825,558,'?',size=74,color='#ffffff',weight=900)

def everyday():
    quilt_base('#ff7a6b','#fff6ee',gingham); A=lambda n,z=80,r=0: (lambda x,y: app(n,x,y,z,rotate=r))
    patch(42,20,760,80,'#ffffff')
    for x,w in ((42,154),(206,130),(346,180),(736,162)): dog_patch(x,w)
    patch(42,254,112,102,MINT,A('cat-face')); patch(424,254,106,102,'#7fd66a',A('soccer-ball')); patch(540,254,150,102,GOLD); patch(700,254,60,102,ORA,pat=dots); patch(770,254,128,102,PINK,A('soft-ice-cream',88))
    patch(42,380,236,102,SKY,lambda x,y:(app('automobile',x-56,y+2,88),app('bus',x+56,y+2,88))); patch(288,380,50,102,MINT,pat=dots); patch(348,380,120,102,GOLD,A('teapot')); patch(478,380,250,102,VIO); patch(738,380,60,102,COB,pat=stripes); patch(808,380,90,102,'#fff0b8',A('tulip'))
    patch(42,506,112,102,COB,A('sun')); patch(324,506,170,102,'#7fd66a',A('house',92)); patch(504,506,238,102,PINK,pat=dots)
    patch(42,632,150,102,ORA,A('teddy-bear',90)); patch(202,632,220,102,'#ffffff',lambda x,y:(app('red-apple',x-52,y,76),app('banana',x+48,y,84))); patch(432,632,120,102,VIO,A('running-shoe',84)); patch(562,632,160,102,CORAL,pat=dots); patch(732,632,166,102,SKY,A('umbrella',88))
    folds(0); hole(536,114,190,116,GOLD); hole(164,254,250,102); hole(164,506,150,102); hole(752,506,146,102); s.label(422,61,'BERT: everyday text',size=62,weight=800,color=INK)

# =================================================================== the worker on the ladder: the same twice, only the color differs
def ladder(floor,q='#ffab3d'):
    d=darken(q,.26); e=darken(q,.45)
    X=lambda m,y: 631+m*(74+(y-664)*.10)
    for m in (-1,1): s.poly([(631+m*56,680),(631+m*66,680),(631+m*(60+(floor-40-680)*.02),floor-34),(631+m*(48+(floor-40-680)*.02),floor-34)],e)
    y=726
    while y<floor-20: s.poly([(X(-1,y),y),(X(1,y),y),(X(1,y+15),y+15),(X(-1,y+15),y+15)],q); s.rect(X(-1,y),y+11,2*(X(1,y)-631),7,d); y+=62
    for m in (-1,1): s.poly([(X(m,672)-9,672),(X(m,672)+9,672),(X(m,floor)+10,floor),(X(m,floor)-10,floor)],q); s.poly([(X(m,672)+3,672),(X(m,672)+9,672),(X(m,floor)+10,floor),(X(m,floor)+3,floor)],d)
    s.rect(536,662,190,17,lighten(q,.22),r=5); s.rect(536,673,190,9,d,r=4)
def worker(col,shoes,floor,held):
    ladder(floor); cx,cy,z=631,481,220
    s.ellipse(631,664,96,9,NIGHT,opacity=.25)
    with s.at(6,8): s.rect(631-95,230,190,116,NIGHT,r=9,opacity=.22)
    L_,R_=(533,304),(729,290)
    s.arm(cx-100,cy+16,446,404,*L_,z,col); s.arm(cx+100,cy+16,816,396,*R_,z,col)
    s.chip(cx,cy,z,arms=False,mood='joy',look=(0,-9),shadow=False,color=col,shoes=shoes)
    with s.at(631,287,1,-4): held(-631,-172)
    s.glove(*L_,z); s.glove(*R_,z)

# =================================================================== things on the sill and on the table
def spool(x,y,h,q,w=None):
    """standing spool, y = foot"""
    w=w or h*.62; s.ellipse(x+w*.12,y,w*.62,w*.13,NIGHT,opacity=.25)
    s.path(f'M{f1(x-w*.38)} {f1(y-h*.86)}h{f1(w*.76)}v{f1(h*.74)}h{f1(-w*.76)}Z',q); s.path(f'M{f1(x+w*.12)} {f1(y-h*.86)}h{f1(w*.26)}v{f1(h*.74)}h{f1(-w*.26)}Z',darken(q,.22))
    for i in range(1,7): s.path(f'M{f1(x-w*.38)} {f1(y-h*(.84-i*.105))}l{f1(w*.76)} {f1(-h*.05)}',stroke=lighten(q,.38) if i%2 else darken(q,.18),sw=f1(h*.028),cap='butt')
    for yy in (y-h*.94,y-h*.13): s.path(f'M{f1(x-w*.5)} {f1(yy)}a{f1(w*.5)} {f1(w*.13)} 0 0 1 {f1(w)} 0v{f1(h*.10)}a{f1(w*.5)} {f1(w*.13)} 0 0 1 {f1(-w)} 0Z','#d98b4c'); s.ellipse(x,yy,w*.5,w*.13,'#ffcf94')
    s.ellipse(x,y-h*.94,w*.14,w*.045,'#8a4a2a')
def button(x,y,r,q):
    s.ellipse(x+r*.12,y+r*.30,r,r*.46,NIGHT,opacity=.25); s.ellipse(x,y+r*.12,r,r*.46,darken(q,.25)); s.ellipse(x,y,r,r*.46,q); s.ellipse(x,y+r*.02,r*.66,r*.28,darken(q,.12))
    for a,b in ((-.2,-.08),(.2,-.08),(-.2,.1),(.2,.1)): s.ellipse(x+a*r,y+b*r,r*.09,r*.05,'#ffffff')
def window():
    x0,x1,y1=1078,1548,176; cp=s.clip(f'<rect x="{x0}" y="-4" width="{x1-x0}" height="{y1+4}"/>')
    s.raw(f'<g clip-path="{cp}">'); s.rect(x0,-4,x1-x0,y1+6,s.grad('#6fc0ff','#bfe6ff','#fff0b8'))
    i=s._id(); s.defs.append(f'<radialGradient id="{i}"><stop offset="25%" stop-color="#fff6cc"/><stop offset="60%" stop-color="#ffeeb0" stop-opacity=".7"/><stop offset="100%" stop-color="#ffeeb0" stop-opacity="0"/></radialGradient>')
    s.circle(1196,72,150,f'url(#{i})'); s.circle(1196,72,40,'#fffdf0')
    for x,y,w in ((1370,66,150),(1500,34,110),(1288,30,84)): h=w*.12; s.rect(x-w/2,y-h,w,h,'#ffffff',r=h/2); s.rect(x-w*.24,y-h*1.8,w*.46,h*1.4,'#ffffff',r=h*.7)
    s.ellipse(1130,196,150,62,'#6fd98c'); s.ellipse(1330,200,190,54,'#4cc47c'); s.ellipse(1530,196,150,70,'#6fd98c')
    for x,y,h in ((1262,166,52),(1290,170,40),(1450,160,58),(1486,162,46),(1106,150,44)): s.rect(x-3,y-8,6,18,'#8a4b35'); s.ellipse(x,y-h*.55,h*.34,h*.5,'#1fa56b'); s.path(f'M{x} {y-h*1.05}A{h*.34} {h*.5} 0 0 1 {x} {y-h*.05}Q{x+h*.2} {y-h*.5} {x} {y-h*1.05}Z','#178a5c')
    s.raw('</g>')
    F='#fff3da'; s.path(f'M{x0-16} -4H{x1+16}V{y1+8}H{x0-16}ZM{x0} -4V{y1}H{x1}V-4Z',F); 
    for x in (1192,1313,1434): s.rect(x-6,-4,12,y1+6,F); s.rect(x+2,-4,4,y1+6,'#e2d3ee')
    s.raw(f'<path d="M{x0-16} -4H{x0}V{y1}H{x1}V{y1+6}H{x0-16}Z" fill="{F}"/>')
    # curtains
    for m,x in ((1,x0-34),(-1,x1+34)):
        with s.at(x,-6,1,flip=(m<0)):
            s.path('M0 0H112C108 60 88 110 34 142C22 150 10 150 0 146Z',CORAL); s.path('M112 0C108 60 88 110 34 142L26 146C66 104 82 60 84 0Z','#d63b52'); s.path('M30 0C30 54 22 104 6 140M58 0C56 50 44 96 20 136',stroke='#ff9a8f',sw=6); s.path('M-2 134q22 12 42 -2l4 14q-24 16 -46 4Z',GOLD); s.path('M2 150C24 158 36 168 40 181H0Z',CORAL); s.path('M24 160C34 168 38 172 40 181H28Z','#d63b52')
    s.rect(1046,y1+4,540,16,NIGHT,r=4,opacity=.25); s.rect(1042,y1-2,540,16,F,r=4); s.rect(1042,y1+8,540,6,'#d9c4e0',r=3)
def cat(x,y,z):
    """asleep on the sill, y = foot"""
    with s.at(x,y,z):
        q,d,l='#ff9d3d','#e07b22','#ffd9a8'; s.path('M-64 4C-78 -40 -40 -62 0 -60C46 -58 74 -34 66 4Z',q); s.path('M20 -58C56 -50 74 -30 66 4H36C52 -18 46 -42 20 -58Z',d); s.path('M-10 -60q4 14 -2 24M10 -59q6 14 0 26M30 -53q8 12 4 24',stroke=d,sw=6); s.path('M64 -14C74 -2 62 0 44 -1H4',stroke=darken(d,.12),sw=13)
        s.path('M-78 -22L-80 -48L-60 -38H-44L-28 -50L-26 -22C-26 -4 -38 4 -52 4S-78 -4 -78 -22Z',q); s.path('M-60 -38H-44L-52 -28Z',d); s.ellipse(-52,-5,13,8,l); s.path('M-70 -18q6 5 12 0M-46 -18q6 5 12 0',stroke='#5a2d1a',sw=3.6); s.path('M-55 -10h6l-3 4Z','#d63b52'); s.path('M-22 -1h26',stroke=l,sw=10)
def tomato(x,y,z):
    with s.at(x,y,z):
        s.ellipse(8,0,62,10,NIGHT,opacity=.25); s.path('M-56 -34C-56 -66 -26 -76 0 -70C26 -76 58 -66 56 -34C54 -6 30 2 0 2C-30 2 -54 -6 -56 -34Z','#ff4d4d'); s.path('M18 -72C44 -70 58 -58 56 -34C54 -6 30 2 0 2C36 -10 44 -44 18 -72Z','#d12f45'); s.path('M0 -70C-8 -40 -8 -20 0 2M0 -70C-34 -58 -40 -26 -30 -4M0 -70C34 -58 40 -26 30 -4',stroke='#b8283d',sw=3); s.path('M-44 -42q4 -16 18 -20',stroke='#ff9a94',sw=6)
        s.path('M0 -78L8 -68L28 -72L14 -60L20 -48L2 -58L-16 -46L-12 -60L-30 -70L-8 -68Z','#2fb56a')
        for a,b,cx_,cy_,q in ((-24,-50,-50,-98,GOLD),(20,-52,36,-108,'#ffffff'),(38,-38,74,-84,MINT),(-2,-60,-10,-116,SKY)): s.path(f'M{a} {b}L{cx_} {cy_}',stroke='#cfd9f7',sw=3.4); s.circle(cx_,cy_,8,q); s.circle(cx_-2.5,cy_-2.5,2.6,'#ffffff')
def crate(x,y,z,kit,sign):
    """box of spare patches; x,y = foot of its left end"""
    with s.at(x,y,z):
        s.ellipse(170,4,190,13,NIGHT,opacity=.25); s.poly([(0,-78),(26,-100),(346,-100),(320,-78)],'#7a3f22')
        for (px,py,r),(q,n,h) in zip(((58,-92,-13),(116,-104,7),(176,-96,-6),(234,-108,9),(290,-92,15)),kit):
            with s.at(px,py,1,r): patch(-46,-46,92,120,q,lambda a,b,n=n,h=h: app(n,a,b-16,h))
        s.poly([(320,-78),(346,-100),(346,-20),(320,0)],'#b5602c'); s.rect(0,-78,320,78,'#f2a04a',r=3)
        for i in range(3): s.rect(0,-78+i*26,320,5,'#ffc684'); s.rect(0,-78+i*26+21,320,5,'#cf7c33')
        for px in (8,294): s.rect(px,-78,18,78,'#e08d3c'); [s.circle(px+9,-66+j*27,3,'#8a4a2a') for j in range(3)]
        s.ellipse(161,-37,60,32,'#c8702e'); s.ellipse(160,-39,60,32,CREAM)
        with s.at(160,-39,.62): sign()
def atom2():
    for a in (0,60,120): s.raw(f'<ellipse rx="41" ry="15" fill="none" stroke="{NAVY}" stroke-width="7" transform="rotate({a})"/>')
    s.circle(0,0,11,CORAL)
    for px,py in ((41,0),(-20.5,-35.5),(-20.5,35.5)): s.circle(px,py,8,CORAL)
def machine(x,y,z):
    """sewing machine; x,y = foot of its left end"""
    with s.at(x,y,z):
        M,D,L_=MINT,'#159c80','#8df0d2'
        s.ellipse(180,2,210,12,NIGHT,opacity=.28)
        # body
        s.path('M30 -196H318C344 -196 352 -180 352 -160V-34H262V-108C262 -124 254 -132 238 -132H112V-96C112 -84 104 -76 92 -76H52C38 -76 30 -84 30 -98Z',M); s.path('M318 -196C344 -196 352 -180 352 -160V-34H318V-150C318 -170 310 -184 296 -196Z',D); s.path('M112 -140H240C262 -140 262 -124 262 -108V-34H270V-112C270 -134 262 -148 240 -148H112Z',D); s.path('M44 -182H290',stroke=L_,sw=8); s.path('M44 -168V-112',stroke=L_,sw=8)
        # decoration, dial, wheel
        for i,q in enumerate((CORAL,GOLD,'#ffffff',CORAL,GOLD)): X=140+i*30; [s.circle(X+7*math.cos(k*1.2566),-166+7*math.sin(k*1.2566),5,q) for k in range(5)]; s.circle(X,-166,4.4,'#0f7f68')
        s.circle(307,-112,22,'#fff6df'); s.circle(307,-112,22,'none',stroke='#0f7f68',sw=4); s.line(307,-112,316,-124,CORAL,5); s.circle(306,-66,9,GOLD); s.rect(352,-176,12,52,'#e9eefc',r=3); s.rect(362,-186,22,72,GOLD,r=9); s.rect(374,-186,10,72,'#e0a01c',r=5)
        # thread
        s.rect(276,-240,5,46,'#cfd9f7'); s.rect(262,-236,34,7,'#d98b4c',r=3); s.rect(265,-230,28,30,CORAL); s.path('M265 -224l28 -4M265 -216l28 -4M265 -208l28 -4',stroke='#ffb0a6',sw=3); s.rect(262,-202,34,7,'#d98b4c',r=3); s.path('M264 -222C200 -248 120 -232 84 -200V-196',stroke=CORAL,sw=3.4); s.circle(84,-198,5,'#e9eefc')
        # needle, foot
        s.rect(66,-78,12,30,'#e9eefc'); s.rect(70,-50,4,22,'#aab8e6'); s.path('M56 -30H88L92 -22H52Z','#aab8e6')
        # base
        s.path('M0 -34H362q10 0 10 10V0H-10V-24q0 -10 10 -10Z','#fff6df'); s.path('M-10 -14H372V0H-10Z','#e3cfa6'); s.rect(8,-10,34,10,NAVY,r=3); s.rect(322,-10,34,10,NAVY,r=3); s.rect(200,-27,130,8,CORAL,r=4)
        # everyday cloth under the needle
        cp=s.clip('<path d="M-34 -40C10 -34 60 -26 128 -34L176 -36C172 -18 190 -6 178 20C120 30 60 24 20 34C-10 40 -40 30 -52 20C-36 4 -48 -20 -34 -40Z"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(-60,-60,260,110,'#fff6ee')
        for i in range(8): s.rect(-60+i*34,-60,17,110,'#ff9db0',opacity=.55); s.rect(-60,-60+i*24,260,12,'#ff9db0',opacity=.55)
        s.raw('</g>'); s.path('M-30 -4C40 4 110 -4 176 -14',stroke=CORAL,sw=3.4,dash='10 7',cap='butt')
def tape():
    d='M596 962C640 922 700 930 716 950C730 972 686 986 676 964C668 938 760 918 806 940C850 960 860 990 842 1006'
    s.path(d,stroke='#0b1b57',sw=26,cap='butt',opacity=.18); s.path(d,stroke='#e0a91c',sw=24,cap='butt'); s.path(d,stroke='#ffe14d',sw=20,cap='butt'); s.path(d,stroke=INK,sw=9,dash='2.6 11',cap='butt')
def jar(x,y):
    """tools in a jar"""
    s.path(f'M{x-8} {y-70}L{x-34} {y-168}',stroke='#cf7c33',sw=9); s.circle(x-35,y-172,9,CORAL); s.path(f'M{x+12} {y-70}L{x+30} {y-160}',stroke='#cf7c33',sw=9); s.circle(x+31,y-164,9,GOLD)
    with s.at(x+2,y-128,1,8): s.path('M-5 60L6 -10M7 60L-4 -10',stroke='#dbe4fb',sw=9); s.raw('<circle cx="-13" cy="-24" r="14" fill="none" stroke="#ff5d5d" stroke-width="8"/><circle cx="15" cy="-24" r="14" fill="none" stroke="#d63b52" stroke-width="8"/>')
    s.ellipse(x+6,y+1,46,8,NIGHT,opacity=.25); s.path(f'M{x-38} {y-86}H{x+38}V{y-12}q0 12 -12 12H{x-26}q-12 0 -12 -12Z','#7a5cf0'); s.path(f'M{x+16} {y-86}H{x+38}V{y-12}q0 12 -12 12H{x+6}q10 -4 10 -16Z','#5a3fd0'); s.rect(x-43,y-92,86,14,'#a58bff',r=6); s.path(f'M{x-26} {y-66}V{y-24}',stroke='#b9a4ff',sw=7)
def folded(x,y,w,cols):
    for i,q in enumerate(cols):
        yy=y-i*24; s.rect(x,yy-24,w,23,q,r=8); s.rect(x+6,yy-9,w-6,7,darken(q,.22),r=3); s.path(f'M{x+12} {yy-18}H{x+w-20}',stroke=lighten(q,.4),sw=4)

# =================================================================== room
s.rect(-2,-2,1604,1004,s.grad('#2f62e0','#2250c4'))
for x in range(1000,1600,100): s.rect(x,0,50,800,'#3a70ee',opacity=.35)
window()
for x,h,q in ((1140,50,CORAL),(1176,42,GOLD),(1210,54,MINT),(1248,44,VIO)): spool(x,174,h,q)
cat(1466,171,.92)
s.poly([(1060,196),(1330,196),(1604,640),(1604,806),(1420,806)],'#fff2c0',opacity=.10); s.poly([(1360,196),(1470,196),(1604,410),(1604,580)],'#fff2c0',opacity=.10)
s.rect(-2,806,1604,200,s.grad('#c96f40','#b85c34')); s.rect(-2,792,1604,16,'#ffe3b0')
for x in range(980,1700,120): s.path(f'M{x} 808L{x+(x-800)*.16:.0f} 910',stroke='#a34d2c',sw=4)
for x in (1010,1150,1300,1450): s.poly([(x,810),(x+96,810),(x+150,900),(x+48,900)],'#ffd08a',opacity=.20)
s.ellipse(1402,812,110,12,NIGHT,opacity=.28)
crate(1106,816,.52,((GOLD,'house',74),(SKY,'balloon',74),(PINK,'dog-face',74),(MINT,'pizza',74),(ORA,'kite',74)),lambda: s.prop('red-heart',0,0,66))
rail(1030,1586,222,12)
with s.at(1046,236,.56): everyday(); worker(MINT,CORAL,1016,lambda dx,dy: dog_patch(536,190,dx=dx,dy=dy))
for x,q in ((1090,GOLD),(1206,MINT),(1322,GOLD),(1438,MINT),(1540,GOLD)): 
    with s.at(x,238,.62): pin(0,0,q)
for x in (150,870): s.line(x,40,x+(10 if x<500 else -10),-6,'#ffe3b0',7)
rail(-20,1010,46)
with s.at(40,64): science(); worker(CORAL,MINT,960,lambda dx,dy: dna_patch(536,190,V1,dx=dx,dy=dy))
for x,q in ((84,CORAL),(276,GOLD),(470,CORAL),(662,GOLD),(852,CORAL)): pin(x,66,q)
# table
s.rect(-2,902,1604,54,s.grad('#ffcb8a','#ffb964')); s.rect(-2,900,1604,5,'#ffe3b0'); s.rect(-2,954,1604,50,'#dd7a42'); s.rect(-2,954,1604,7,'#ffd9a0')
crate(44,940,1,((V2,'light-bulb',70),(ORA,'magnet',66),(SKY,'bone',72),(CORAL,'telescope',70),(GOLD,'butterfly',70)),atom2)
for x,y,h,q in ((432,930,92,VIO),(490,938,74,MINT),(546,932,60,GOLD)): spool(x,y,h,q)
tape(); tomato(910,936,.92)
for x,y,r,q in ((612,926,15,SKY),(772,918,17,CORAL),(836,944,14,VIO),(988,940,17,GOLD),(1116,936,15,CORAL),(1150,920,13,MINT)): button(x,y,r,q)
jar(1052,934)
machine(1204,938,.86)
folded(1548,940,90,(COB,PINK,GOLD,CORAL))
s.save('/home/user/sky-book/art/yale-cohan-2.svg')
