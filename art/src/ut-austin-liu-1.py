import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import re
from PIL import Image, ImageDraw, ImageFilter      # only used to look up the colours of the blurred cat; no bitmap ends up in the SVG
# Cosmic bowling. Two balls of TV fuzz get one straight push each. On the winding lane the straight push misses the bend: gutter, blurry cat.
# On the straightened lane the same push runs all the way to the screen: sharp cat.
s=Scene('ut-austin-liu-1','coral-dusk',title='Two bowling lanes: a winding one and a straight one',
 desc='A neon bowling alley with two lanes. On the left lane, which winds like a river, a ball made of random colored fuzz has rolled straight on into the gutter, and the screen above shows only a blurry cat. On the right lane, which is perfectly straight, Chip has just let go of the same fuzzy ball. It rolls straight toward a screen with a sharp, clear cat.')
c=s.c; INK=c.ink; cos,sin,rad=math.cos,math.sin,math.radians; R=random.Random(7)

# ================================================================ perspective: a floor point (X sideways, D into the depth) on the canvas
VX,VL,VY,H,F=1110,300,268,632,1500 # each lane is seen head-on: its vanishing point lies in the middle of its own screen. The foul line (depth 0) is at y=900
YE=474                             # where floor and back wall meet
def P(X,D,vx=VX): Z=1+D/F; return (vx+X/Z,VY+H/Z)
def inv(x,y,vx=VX): Z=H/(y-VY); return ((x-vx)*Z,(Z-1)*F)
def scl(y): return (y-VY)/H        # size of things standing at canvas height y
DE=inv(0,YE)[1]
def cr(p,n):                       # Catmull-Rom spline, dense points
    out=[]; q=[tuple(2*a-b for a,b in zip(p[0],p[1]))]+list(p)+[tuple(2*a-b for a,b in zip(p[-1],p[-2]))]
    for i in range(1,len(q)-2):
        a,b,c_,d=q[i-1:i+3]
        for k in range(n):
            t=k/n; out.append(tuple(.5*(2*b[j]+(c_[j]-a[j])*t+(2*a[j]-5*b[j]+4*c_[j]-d[j])*t*t+(3*b[j]-a[j]-3*c_[j]+d[j])*t**3) for j in (0,1)))
    return out+[tuple(p[-1])]
def bez(p,first='M'):              # smooth path string through canvas points
    q=[p[0]]+list(p)+[p[-1]]; d=f'{first}{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(1,len(q)-2):
        a,b,c_,e=q[i-1:i+3]; d+=f'C{f1(b[0]+(c_[0]-a[0])/6)} {f1(b[1]+(c_[1]-a[1])/6)} {f1(c_[0]-(e[0]-b[0])/6)} {f1(c_[1]-(e[1]-b[1])/6)} {f1(c_[0])} {f1(c_[1])}'
    return d
class Lane:
    def __init__(self,pts,vx,n=0): # pts: centre line in floor coordinates
        self.vx=vx; self.c=cr(pts,n) if n else pts; self.t=[]
        for i in range(len(self.c)):
            a,b=self.c[max(0,i-1)],self.c[min(len(self.c)-1,i+1)]; L=math.dist(a,b); self.t.append(((b[0]-a[0])/L,(b[1]-a[1])/L))
        self.s=[0]
        for a,b in zip(self.c,self.c[1:]): self.s.append(self.s[-1]+math.dist(a,b))
    def edge(self,o): return [P(x+o*t[1],y-o*t[0],self.vx) for (x,y),t in zip(self.c,self.t)]         # line at distance o to the right of the centre
    def d(self,a,b): return bez(self.edge(a))+bez(self.edge(b)[::-1],'L')+'Z'
    def strip(self,a,b,fill,op=None): s.path(self.d(a,b),fill,opacity=op)
    def at(self,d,o=0):            # canvas point at distance d along the lane, o to the right
        i=max(1,min(len(self.s)-1,next((k for k,v in enumerate(self.s) if v>=d),len(self.s)-1))); u=(d-self.s[i-1])/(self.s[i]-self.s[i-1]); a,b,t=self.c[i-1],self.c[i],self.t[i]
        return P(a[0]+(b[0]-a[0])*u+o*t[1],a[1]+(b[1]-a[1])*u-o*t[0],self.vx)
def agrad(stops,x1=0,y1=0,x2=0,y2=1):
    """fading gradient: stops = (offset, colour, opacity)"""
    i=s._id('a'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'+''.join(f'<stop offset="{f1(o*100)}%" stop-color="{k}" stop-opacity="{q}"/>' for o,k,q in stops)+'</linearGradient>'); return f'url(#{i})'

# ================================================================ the cat on both screens
PW,PH=540,360
def flat(d,n=10):
    tk=re.findall(r'[MLHVCQZ]|-?\d*\.?\d+(?:e-?\d+)?',d); i=0; out=[]; cur=(0,0); C=''
    def num():
        nonlocal i; i+=1; return float(tk[i-1])
    while i<len(tk):
        if tk[i].isalpha(): C=tk[i]; i+=1
        if C=='M': cur=(num(),num()); out.append([cur]); C='L'
        elif C=='L': cur=(num(),num()); out[-1].append(cur)
        elif C=='H': cur=(num(),cur[1]); out[-1].append(cur)
        elif C=='V': cur=(cur[0],num()); out[-1].append(cur)
        elif C=='C':
            p=[cur]+[(num(),num()) for _ in range(3)]
            for t in range(1,n+1): t/=n; w=1-t; out[-1].append(tuple(w**3*p[0][k]+3*w*w*t*p[1][k]+3*w*t*t*p[2][k]+t**3*p[3][k] for k in (0,1)))
            cur=p[3]
        elif C=='Z': cur=out[-1][0]; out[-1].append(cur)
    return out
def ell(x,y,rx,ry=None):
    ry=ry or rx; k=.5523; Q=lambda *a:' '.join(f1(v) for v in a)
    return f'M{Q(x-rx,y)}C{Q(x-rx,y-ry*k,x-rx*k,y-ry,x,y-ry)}C{Q(x+rx*k,y-ry,x+rx,y-ry*k,x+rx,y)}C{Q(x+rx,y+ry*k,x+rx*k,y+ry,x,y+ry)}C{Q(x-rx*k,y+ry,x-rx,y+ry*k,x-rx,y)}Z'
class Pic:
    """A small picture kept as shapes, so that it can be drawn sharp or out of focus."""
    def __init__(self): self.S=[]
    def add(self,d,fill=None,op=None,stroke=None,sw=0,m=False): self.S.append((d,fill,op,stroke,sw,m))
    def both(self,d,*a,**k): self.add(d,*a,**k); self.add(d,*a,m=True,**k)
    def sharp(self,cx):
        for d,fill,op,st,sw,m in self.S:
            if m: s.raw(f'<g transform="matrix(-1 0 0 1 {f1(2*cx)} 0)">')
            s.path(d,fill or 'none',st,sw,opacity=op)
            if m: s.raw('</g>')
    def raster(self,cx,z=2):
        im=Image.new('RGB',(PW*z,PH*z),'#ffffff')
        for d,fill,op,st,sw,m in self.S:
            M=Image.new('L',im.size,0); D=ImageDraw.Draw(M)
            for L in flat(d):
                q=[((2*cx-x if m else x)*z,y*z) for x,y in L]
                if fill and len(q)>2: D.polygon(q,fill=255)
                if st: D.line(q,fill=255,width=max(1,round(sw*z)),joint='curve')
            if op is not None: M=M.point(lambda v:int(v*op))
            im.paste(Image.new('RGB',im.size,fill or st),(0,0),M)
        return im
def cat():
    p=Pic(); X,Y=270,196; A=p.add; B=p.both
    T=lambda d,dx=X,dy=Y: re.sub(r'(-?\d*\.?\d+) (-?\d*\.?\d+)',lambda m:f'{f1(float(m[1])+dx)} {f1(float(m[2])+dy)}',d)      # every pair moves to the cat's place
    O,OD,OL,ST,W,WD,PK=('#ff9d38','#ec7a24','#ffb95f','#cf5a18','#fff7ec','#f3dcd6','#ff93a6')
    A(f'M-6 -6H{PW+6}V{PH+6}H-6Z','#12a093'); d=''
    for k in range(16): a,b=rad(k*22.5-4),rad(k*22.5+7.2); d+=f'M{X} {Y}L{f1(X+420*cos(a))} {f1(Y+420*sin(a))}L{f1(X+420*cos(b))} {f1(Y+420*sin(b))}Z'
    A(d,'#33c3b2'); A(ell(X,Y-4,176),'#7be8d6')
    A(T('M-170 190C-164 120 -120 84 -70 74L70 74C120 84 164 120 170 190Z'),OD); A(T('M-170 190C-164 120 -120 84 -70 74L-20 74C-60 100 -92 130 -96 190Z'),O); A(T('M-62 74L62 74C74 112 66 156 48 190L-48 190C-66 156 -74 112 -62 74Z'),W); A(T('M20 74L62 74C74 112 66 156 48 190L14 190C34 150 34 110 20 74Z'),WD)
    B(T('M-134 -14C-152 -66 -156 -122 -146 -164C-108 -150 -62 -118 -30 -88Z'),O)                                               # ears
    A(f'M{X+146} {Y-164}C{X+156} {Y-122} {X+152} {Y-66} {X+134} {Y-14}L{X+96} {Y-60}C{X+122} {Y-92} {X+140} {Y-126} {X+146} {Y-164}Z',OD)
    B(T('M-122 -44C-134 -82 -138 -114 -131 -141C-104 -126 -76 -106 -52 -86Z'),'#a63a5a'); B(T('M-114 -44C-124 -74 -126 -96 -121 -116C-102 -104 -84 -92 -66 -78Z'),PK)
    A(T('M0 -100C60 -100 114 -74 134 -24C144 4 150 24 164 38C150 42 144 46 140 52C146 60 150 66 160 74C142 78 128 82 116 88C86 112 44 120 0 120C-44 120 -86 112 -116 88C-128 82 -142 78 -160 74C-150 66 -146 60 -140 52C-144 46 -150 42 -164 38C-150 24 -144 4 -134 -24C-114 -74 -60 -100 0 -100Z'),O)
    A(T('M96 -72C116 -58 128 -40 134 -24C144 4 150 24 164 38C150 42 144 46 140 52C146 60 150 66 160 74C142 78 128 82 116 88C86 112 44 120 0 120C-30 120 -58 116 -82 108C20 112 118 56 96 -72Z'),OD); A(T('M-122 -26C-108 -62 -76 -82 -40 -88'),None,None,OL,11)
    A(T('M-10 -100C-9 -74 -6 -58 0 -46C6 -58 9 -74 10 -100Z'),ST); B(T('M-46 -94C-40 -72 -32 -60 -20 -50C-20 -64 -20 -80 -24 -98Z'),ST); B(T('M-146 14C-126 14 -110 18 -98 26C-112 30 -130 30 -150 26Z'),ST); B(T('M-144 48C-124 44 -108 46 -96 52C-108 58 -126 60 -141 58Z'),ST)
    A(T('M0 20C16 20 28 26 40 32C66 34 78 52 74 72C68 96 40 108 0 110C-40 108 -68 96 -74 72C-78 52 -66 34 -40 32C-28 26 -16 20 0 20Z'),W); A(T('M66 44C76 52 78 62 74 72C68 96 40 108 0 110C-14 109 -28 107 -38 103C30 104 70 84 66 44Z'),WD)
    B(ell(X-62,Y-8,34,36),'#7a2f12'); B(ell(X-62,Y-7,30,32),'#d8f25a'); B(ell(X-62,Y-1,30,26),'#a8e04a'); B(ell(X-61,Y-6,19,28),INK)
    for k in (-1,1): A(ell(X+k*62-9,Y-18,9,10),'#ffffff'); A(ell(X+k*62+8,Y+7,4.5),'#ffffff')
    A(T('M-17 32C-10 27 10 27 17 32C19 41 7 51 0 53C-7 51 -19 41 -17 32Z'),'#ff5f7f'); A(T('M-10 34C-5 32 2 32 6 33'),None,None,'#ffc2cd',4)
    A(T('M0 53C0 60 0 62 0 64C-3 78 -26 80 -33 68'),None,None,INK,5.5); A(T('M0 64C3 78 26 80 33 68'),None,None,INK,5.5)
    for a in ('M-78 54C-116 44 -150 42 -186 48','M-78 64C-116 62 -152 66 -188 78','M-76 74C-108 80 -140 92 -170 110'): B(T(a),None,None,'#ffffff',4)
    for a,b in ((-48,56),(-54,68),(-42,66)): B(ell(X+a,Y+b,2.6),'#e2a58e')
    B(ell(X-98,Y+40,15,9),'#ff7f7a',.55)
    A(T('M-84 104C-40 128 40 128 84 104L88 122C44 148 -44 148 -88 122Z'),'#e0457b'); A(T('M40 122C58 118 72 111 84 104L88 122C74 130 58 136 40 139Z'),'#a8326e')
    A(ell(X,Y+142,18),'#ffd23f'); A(T('M8 126C20 134 20 152 6 160C14 152 14 134 8 126Z'),'#e39a0c'); A(ell(X-6,Y+136,4.5,3.5),'#fff3b0'); A(ell(X,Y+146,4.5),INK)
    return p
CAT=cat()
def out_of_focus(x,y,k,blur=19,rows=90,cols=15,mud='#6a4a80',mt=.07):
    """The same cat, blurred: thin stacked bands, each one a smooth run of colour. Pure vector, no filter."""
    z=2; pad=60; im=CAT.raster(270,z); big=im.resize(((PW+2*pad)*z,(PH+2*pad)*z)); big.paste(im,(pad*z,pad*z)); big=big.filter(ImageFilter.GaussianBlur(blur*z)); h=PH/rows
    for j in range(rows): s.rect(x,y+j*h*k,PW*k,h*k+(1 if j<rows-1 else 0),s.grad(*[mix('#%02x%02x%02x'%big.getpixel((int((pad+min(PW-1,PW*i/cols))*z),int((pad+(j+.5)*h)*z))),mud,mt) for i in range(cols+1)],angle=0))

# ================================================================ the ball: TV fuzz, a heap of random coloured pixels. ONE pattern, used for every ball
NOISE=['#ffffff']*3+['#1d1238']*3+['#6b5a94','#b9aee0','#ffd23f','#2ec4b6','#ff5f9a','#7a5cf0','#ff8a3d','#4fe0ff']
def define_ball(name,seed,QX,QY,n=19):   # QX,QY = middle of the three finger holes
    u=200/n; g={}; q=random.Random(seed)
    for i in range(-1,n+1):
        for j in range(-1,n+1):
            x,y=-100+(i+.5)*u,-100+(j+.5)*u; r=math.hypot(x,y); w=q.random()
            if r>100 and not (r<100+u and w<.34): continue                    # a ragged edge
            k=q.choice(NOISE); d=math.hypot(x+24,y+26)
            if min(math.hypot(x-QX-a,y-QY-b) for a,b in ((-19,13),(17,17),(2,-19)))<21: k=q.choice(['#ffffff','#e6dffa','#cfc5ee'])      # calm pixels round the holes
            if d>112: k=darken(k,.62)
            elif d>88: k=darken(k,.36)
            g.setdefault(k,[]).append(f'M{f1(x-u/2)} {f1(y-u/2)}h{f1(u+.4)}v{f1(u+.4)}h{f1(-u-.4)}Z')
    h=''.join(f'<circle cx="{QX+a}" cy="{QY+b}" r="{r}" fill="{NIGHT}"/><path d="M{f1(QX+a-r*.75)} {f1(QY+b+r*.66)}A{r} {r} 0 0 0 {f1(QX+a+r*.75)} {f1(QY+b+r*.66)}" fill="none" stroke="#8d7fd6" stroke-width="4.5" stroke-linecap="round"/>' for a,b,r in ((-19,13,12),(17,17,12),(2,-19,15)))
    s.defs.append(f'<g id="ut-austin-liu-1-{name}">'+''.join(f'<path d="{"".join(L)}" fill="{k}"/>' for k,L in g.items())+h+'</g>')
define_ball('ball',21,8,-34); define_ball('spareA',5,-30,-22); define_ball('spareB',8,22,-30); define_ball('spareC',13,-6,-44)
def ball(x,y,r,which='ball'): s.raw(f'<use href="#ut-austin-liu-1-{which}" transform="translate({f1(x)} {f1(y)}) scale({r/100:.3f})"/>')
def bit(x,y,z,col=None,rot=0): s.raw(f'<rect x="{f1(x-z/2)}" y="{f1(y-z/2)}" width="{f1(z)}" height="{f1(z)}" fill="{col or R.choice(NOISE)}"'+(f' transform="rotate({rot} {f1(x)} {f1(y)})"' if rot else '')+'/>')
def neon(d,col,w=9,halo=True):
    if halo: s.path(d,stroke=col,sw=f1(w*3.4),opacity=.13); s.path(d,stroke=col,sw=f1(w*2.1),opacity=.25)
    s.path(d,stroke=col,sw=w); s.path(d,stroke=lighten(col,.75),sw=f1(w*.36))

# ================================================================ back wall
PINK,GOLD,AQUA='#ff5f9a','#ffd23f','#35e0cf'
s.rect(-2,-2,1604,YE+6,s.grad('#26104f','#4c1d78','#8a2c7e')); d=''
for k in range(22): a,b=rad(k*360/22+3),rad(k*360/22+11.2); d+=f'M{VX} {VY}L{f1(VX+1500*cos(a))} {f1(VY+1500*sin(a))}L{f1(VX+1500*cos(b))} {f1(VY+1500*sin(b))}Z'
s.raw(f'<g clip-path="{s.clip(f"{chr(60)}rect x={chr(34)}0{chr(34)} y={chr(34)}0{chr(34)} width={chr(34)}1600{chr(34)} height={chr(34)}{YE}{chr(34)}/>")}">'); s.path(d,'#e0457b',opacity=.24); s.raw('</g>')
def screen(cx,sharp,col,text,fill,tcol):
    w,h=PW,PH; x,y=cx-w/2,YE-14-h
    for g,o in ((40,.12),(20,.20)): s.rect(x-14-g,y-14-g,w+28+2*g,h+28+2*g,col,r=22+g,opacity=o)
    s.rect(x-17,y-17,w+34,h+34,col,r=20); s.rect(x-10,y-10,w+20,h+20,NIGHT,r=14)
    cp=s.clip(f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{f1(h)}" rx="6"/>'); s.raw(f'<g clip-path="{cp}">')
    if sharp:
        with s.at(x,y): CAT.sharp(270)
    else: out_of_focus(x,y,1)
    s.poly([(x-10,y-10),(x+w*.20,y-10),(x+w*.06,y+h+10),(x-10,y+h+10)],'#ffffff',opacity=.10); s.poly([(x+w*.25,y-10),(x+w*.30,y-10),(x+w*.16,y+h+10),(x+w*.11,y+h+10)],'#ffffff',opacity=.10); s.raw('</g>')
    # sign with light bulbs on top of the frame
    tw=text_w(text,46,800); bw,bh,by=tw+96,80,50; bx=cx-bw/2
    s.rect(bx+4,by-bh/2+8,bw,bh,NIGHT,r=18,opacity=.35); s.rect(bx,by-bh/2,bw,bh,'#5b1f86',r=18); s.rect(bx+13,by-bh/2+13,bw-26,bh-26,fill,r=8)
    m=int(bw//27)
    for k in range(m+1):
        for q in (-1,1): s.circle(bx+14+k*(bw-28)/m,by+q*(bh/2-6.5),4.6,'#fff7cf' if (k+(q>0))%2 else GOLD)
    for q in (-1,1): s.circle(cx+q*(bw/2-6.5),by-9,4.6,'#fff7cf'); s.circle(cx+q*(bw/2-6.5),by+11,4.6,GOLD)
    s.label(cx,by-2,text,size=46,color=tcol,weight=800)
screen(VL,False,PINK,'One step: a blur','#ff7a63',INK); screen(VX,True,GOLD,'One step: a cat',GOLD,INK)
def spark(x,y,z,col='#ffffff'): s.path(f'M{x} {f1(y-z)}Q{f1(x+z*.12)} {f1(y-z*.12)} {f1(x+z)} {y}Q{f1(x+z*.12)} {f1(y+z*.12)} {x} {f1(y+z)}Q{f1(x-z*.12)} {f1(y+z*.12)} {f1(x-z)} {y}Q{f1(x-z*.12)} {f1(y-z*.12)} {x} {f1(y-z)}Z',col)
for a in ((836,112,24),(868,86,13),(1388,436,24),(1352,462,13)): spark(*a)
# neon sign: two pins and a ball
PIN='M0 -130C22 -130 31 -113 29 -93C27 -72 17 -62 19 -40C22 -8 48 12 48 56C48 92 35 116 26 130H-26C-35 116 -48 92 -48 56C-48 12 -22 -8 -19 -40C-17 -62 -27 -72 -29 -93C-31 -113 -22 -130 0 -130Z'
MX=(VL+VX)/2
for q in (-1,1):
    with s.at(MX+q*45,246,.98,q*13): s.path(PIN,'#3a1668'); neon(PIN,PINK if q<0 else AQUA,8); neon('M-19 -58H19','#ffffff',5,False); neon('M-18 -42H18','#ffffff',5,False)
s.circle(MX,342,52,'#3a1668'); neon(f'M{MX-52} 342A52 52 0 1 1 {MX+52} 342A52 52 0 1 1 {MX-52} 342Z',GOLD,8)
for a,b,q in ((-16,-16,7),(8,-22,7),(2,2,8)): s.circle(MX+a,342+b,q,GOLD)
for k in range(5):
    a=rad(-130+k*20); s.path(f'M{f1(MX+170*cos(a)*.72)} {f1(236+170*sin(a))}L{f1(MX+206*cos(a)*.72)} {f1(236+206*sin(a))}',stroke=GOLD,sw=8)

# jukebox
JX,JB=1500,496
def arch(r,y0,y1): return f'M{JX-r} {y1}V{y0}A{r} {r} 0 0 1 {JX+r} {y0}V{y1}'
def jukebox():
    for r,o in ((112,.10),(96,.14)): s.path(arch(r,306,YE)+'Z',GOLD,opacity=o)
    s.path(arch(80,306,JB)+'Z','#c42a68'); s.path(f'M{JX+26} {306-76}A80 80 0 0 1 {JX+80} 306V{JB}H{JX+26}Z','#8f1d5c')
    s.path(arch(64,306,JB-10),stroke='#ff8a3d',sw=15); s.path(arch(64,306,JB-10),stroke='#ffe58a',sw=5); s.path(arch(45,306,JB-10),stroke='#1f9e98',sw=13); s.path(arch(45,306,JB-10),stroke='#a9fff0',sw=4)
    s.path(arch(32,306,352)+'Z','#2a1058'); s.circle(JX,318,25,'#160a33'); s.circle(JX,318,17,'none',stroke='#4b3a7e',sw=2.5); s.circle(JX,318,9,'#ff5f9a'); s.circle(JX,318,2.6,'#ffffff'); s.path(f'M{JX-24} 300a26 26 0 0 1 14 -14',stroke='#ffffff',sw=5,opacity=.8)
    s.rect(JX-32,358,64,24,'#ffe9b8',r=5)
    for k in range(5): s.rect(JX-28+k*11.6,362,9,16,('#ff5f9a','#2ec4b6','#ff8a3d','#7a5cf0','#e0457b')[k],r=2)
    s.rect(JX-32,390,64,96,'#5a1445',r=8)
    for k in range(5): s.rect(JX-27+k*12,396,6,84,'#ffc743',r=3)
    s.rect(JX-88,JB-12,176,16,'#7d1850',r=7)

# ================================================================ floor
s.rect(-2,YE,1604,1004-YE,s.grad('#5a1d6c','#8c2c78','#b63c7a')); d=''; MV=MX
for k in range(-26,26): x=k*170; a,b=P(x,DE,MV),P(x+85,DE,MV); e,f_=P(x+85,-150,MV),P(x,-150,MV); d+=f'M{f1(a[0])} {f1(a[1])}L{f1(b[0])} {f1(b[1])}L{f1(e[0])} {f1(e[1])}L{f1(f_[0])} {f1(f_[1])}Z'
s.path(d,'#ffffff',opacity=.05)

s.rect(-2,YE-3,1604,6,'#b8408c')
# retro carpet: bright shapes lying flat on the floor
def onfloor(x,y,rot=0):
    Z=H/(y-VY); return s.raw(f'<g transform="matrix({1/Z:.3f} 0 {(x-MV)/(F*Z):.3f} {H/(F*Z*Z)*1.25:.3f} {f1(x)} {f1(y)}) rotate({rot})">')
def squig(x,y,col,rot): onfloor(x,y,rot); s.path('M-96 26L-56 -30L-16 26L24 -30L64 26L98 -22',stroke=col,sw=22); s.raw('</g>')
def tri(x,y,col,rot): onfloor(x,y,rot); s.path('M0 -62L58 44H-58Z',stroke=col,sw=20); s.raw('</g>')
def ring(x,y,col,rot=0): onfloor(x,y,rot); s.circle(0,0,46,'none',stroke=col,sw=22); s.raw('</g>')
def dotz(x,y,col,rot): onfloor(x,y,rot); [s.circle(a,b,15,col) for a,b in ((-46,0),(0,-34),(46,0),(0,34))]; s.raw('</g>')
def swirl(x,y,col,rot): onfloor(x,y,rot); s.path('M-70 40C-90 -50 30 -90 50 -10C62 48 -26 62 -28 6C-28 -22 8 -24 12 0',stroke=col,sw=20); s.raw('</g>')
K1,K2,K3,K4='#e85aa8','#2bb3ad','#f0a83c','#9a63e8'
for f_,x,y,q,r_ in ((tri,660,596,K3,25),(ring,850,600,K1,0),(swirl,768,656,K4,0),(squig,664,690,K2,-12),(dotz,862,712,K3,20),(squig,900,532,K4,30),(tri,742,520,K2,-30),(ring,604,536,K1,0),(dotz,668,512,'#ffffff',0),(swirl,836,506,K3,0),(tri,1340,560,K2,20),(squig,1470,540,K1,-10),(ring,1262,520,K3,0),(swirl,34,560,K2,0),(tri,96,512,K3,0),(ring,24,700,K1,0),(squig,1560,520,K4,0),(ring,1390,512,K4,0)): f_(x,y,q,r_)

s.ellipse(JX+10,JB+2,104,11,NIGHT,opacity=.4); jukebox()
def note(x,y,z,col,rot):
    with s.at(x,y,z,rot): s.path('M-9 16V-22L19 -29V9',stroke=col,sw=6); s.path('M-9 -22L19 -29V-18L-9 -11Z',col); s.ellipse(-16,17,10,8,col); s.ellipse(12,10,10,8,col)
note(1430,196,1.0,'#7ff5e6',-10); note(1556,176,1.15,'#ffe14d',10); note(1492,140,.8,'#ff9cc6',4)

# ================================================================ lanes
HW,G,RB=230,104,96
def gutters(l,edge):
    l.strip(-HW-G-30,HW+G+30,edge,.22); l.strip(-HW-G-15,HW+G+15,edge); l.strip(-HW-G-5,HW+G+5,lighten(edge,.6)); l.strip(-HW-G,HW+G,'#210a3a')
    l.strip(-HW-G*.82,-HW-G*.30,'#4a2168'); l.strip(HW+G*.30,HW+G*.82,'#4a2168'); l.strip(-HW-G*.70,-HW-G*.52,'#6d3a8e'); l.strip(HW+G*.40,HW+G*.56,'#6d3a8e')
def wood(l,col,odd,lip,side):
    l.strip(-HW-12,HW+12,side); l.strip(-HW-4,HW+4,lip); l.strip(-HW,HW,col); n=9; w=2*HW/n
    for k in range(1,n,2): l.strip(-HW+k*w,-HW+(k+1)*w,odd)
def darts(l,d0,col):
    for i in range(-3,4): d_=d0+(3-abs(i))*95; o=i*62; s.poly([l.at(d_+120,o),l.at(d_-20,o-21),l.at(d_+14,o),l.at(d_-20,o+21)],col)
# the winding lane starts dead straight in the direction (SX,1) and only then begins to bend: that first direction is all one push can follow
X0,SX=-112,.58
left=Lane([(X0+SX*-420,-420),(X0+SX*-200,-200),(X0,0),(X0+SX*215,215),(40,480),(-84,860),(-150,1290),(20,1720),(96,2060),(18,2460),(0,2800),(0,DE)],VL,6); right=Lane([(0,0),(0,DE)],VX)
gutters(left,PINK); gutters(right,AQUA)

# ================================================================ balls and trails
def trail(A,B,vx):
    """one push, straight on: a comet tail that opens from the starting dot to the ball. A, B are floor points"""
    dx,dy=B[0]-A[0],B[1]-A[1]; L=math.hypot(dx,dy); nx,ny=dy/L,-dx/L; W=lambda u,w:P(A[0]+dx*u+nx*w,A[1]+dy*u+ny*w,vx)
    g=(((0,'#ffffff',.62),(.55,'#ffffff',.40),(1,'#ffffff',.04)),1,0,.12,1) if dx else (((0,'#ffffff',.70),(.6,'#ffffff',.45),(1,'#ffffff',.05)),0,0,0,1)
    s.poly([W(0,-13),W(1,-RB*1.0),W(1,RB*1.0),W(0,13)],agrad(*g)); s.poly([W(.05,-9),W(1,-RB*.62),W(1,RB*.62),W(.05,9)],agrad(*g))
    for u0,u1,o in ((.30,.86,-1.30),(.46,.95,1.36),(.12,.46,1.0),(.10,.36,-.95)): s.poly([W(u0,o*RB*(.35+.65*u0)),W(u1,o*RB*(.35+.65*u1)-5),W(u1,o*RB*(.35+.65*u1)+5)],'#ffffff',opacity=.9)
    return W
def pixels(W,n,seed):                # noise pixels shed on the way
    q=random.Random(seed)
    for k in range(n): u=1-q.random()**1.6*.75; x,y=W(u,q.uniform(-1,1)*RB*(.2+.95*u)); z=q.uniform(5,11)*(.55+.45*u); bit(x,y-q.uniform(4,20),z)
GD=next(d for d in range(300,1600,2) if min(math.dist((X0+SX*d,d),c_) for c_ in left.c)>HW+G*.50); GB=(X0+SX*GD,GD)          # where the straight run leaves the winding lane: in the gutter
gx,gy=P(*GB,VL); zg=scl(gy); r2=RB*zg
s.ellipse(gx+4,gy+16*zg,r2*1.0,r2*.42,'#12052a'); ball(gx,gy-r2*.42,r2)
wood(left,'#ff8166','#f76f5b','#ffd0b5','#a8326e'); wood(right,'#ffd65f','#ffc743','#fff3bd','#b8651f')
left.strip(-HW,HW,agrad(((0,'#ffffff',.45),(.16,'#ffffff',0),(1,'#ffffff',0)))); right.strip(-HW,HW,agrad(((0,'#ffffff',.85),(.35,'#ffffff',.12),(1,'#ffffff',0))))
darts(right,380,'#d9792a')
cl=s.clip(f'<path d="{left.d(-HW,HW)}"/>'); s.raw(f'<g clip-path="{cl}">'); W=trail((X0+SX*14,14),GB,VL); s.raw('</g>'); pixels(W,15,3)
for a,l0,l1 in ((-78,1.22,1.62),(-46,1.24,1.74),(-14,1.24,1.60)): a=rad(a); s.path(f'M{f1(gx+r2*l0*cos(a))} {f1(gy-r2*.42+r2*l0*sin(a))}L{f1(gx+r2*l1*cos(a))} {f1(gy-r2*.42+r2*l1*sin(a))}',stroke=GOLD,sw=8)
yb=636; r=RB*scl(yb); W=trail((0,14),inv(VX,yb),VX); pixels(W,15,9); s.ellipse(VX+r*.25,yb+3,r*1.05,r*.22,NIGHT,opacity=.34); ball(VX,yb-r*.86,r)

# ================================================================ approach
s.rect(-2,900,1604,104,s.grad('#ffab74','#ff8560')); d=''
for k in range(-14,15): x=k*150; a,b=P(x,0,MV),P(x+75,0,MV); e,f_=P(x+75,-260,MV),P(x,-260,MV); d+=f'M{f1(a[0])} {f1(a[1])}L{f1(b[0])} {f1(b[1])}L{f1(e[0])} {f1(e[1])}L{f1(f_[0])} {f1(f_[1])}Z'
s.path(d,'#ff7450',opacity=.35); s.rect(-2,893,1604,11,INK); s.rect(-2,904,1604,5,'#ffd9b0')
# ball return with spare balls
BX,BY=690,986
s.ellipse(BX+14,BY+2,168,15,NIGHT,opacity=.25)
s.path(f'M{BX-146} 884H{BX+146}V{BY-20}a20 20 0 0 1 -20 20H{BX-126}a20 20 0 0 1 -20 -20Z','#5a2aa0')
for x,y,q,w in ((BX+4,806,57,'spareC'),(BX-66,856,58,'spareA'),(BX+70,858,58,'spareB')): s.circle(x+3,y+3,q+7,'#1a0835'); ball(x,y,q,w)
s.path(f'M{BX-150} 876H{BX+150}V{BY-22}a24 24 0 0 1 -24 24H{BX-126}a24 24 0 0 1 -24 -24Z','#5b2ba6'); s.path(f'M{BX+92} 876H{BX+150}V{BY-22}a24 24 0 0 1 -24 24H{BX+40}C{BX+80} 960 {BX+92} 930 {BX+92} 876Z','#43208a')
s.rect(BX-158,866,316,22,'#ff5f9a',r=11); s.rect(BX-148,870,250,5,'#ffc3da',r=2.5)
s.label(BX,938,'Random noise',size=42,color='#ffffff',weight=800)

# ================================================================ Chip, a moment after letting go
CX,CY,CS,LEAN=1408,744,256,-8; K=CS/200; ARM=darken(c.d,.12)
loc=lambda u,v: (CX+K*(u*cos(rad(LEAN))-v*sin(rad(LEAN))),CY+K*(u*sin(rad(LEAN))+v*cos(rad(LEAN))))
def limb(*p): a,b,e=[loc(*q) for q in p]; s.arm(*a,*b,*e,CS,c.d); return e
h1=limb((-80,20),(-158,28),(-182,-52)); h2=limb((80,16),(152,0),(112,-104))      # arms first, so that the shoulders sit behind the body
s.chip(CX,CY,CS,pose='run',mood='joy',color=c.d,shoes=c.b,flip=True,rotate=LEAN,look=(6,-5),arms=False)
s.glove(*h1,CS); s.glove(*h2,CS)
s.tag(250,952,'Bent path',size=42,fill='#ff5f9a',color=INK); s.tag(VX-20,952,'Straightened path',size=42)
s.save('/home/user/sky-book/art/ut-austin-liu-1.svg')
