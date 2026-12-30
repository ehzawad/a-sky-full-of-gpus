import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A noodle stall at a night market, seen from the counter. The vote (a gold star) flies from the customer straight onto the new recipe, right past the empty chair of the judge.
s=Scene('stanford-finn-2','tangerine',title='A vote goes straight into the recipe',
 desc='At a noodle stall in a night market a girl in a yellow coat points at the left one of two big steaming bowls, answer A. The gold star she has just thrown flies past a tall, empty judge chair and lands on the new recipe, where Chip, a small blue GPU character in a cook hat, presses it on. The old recipe hangs right beside it and looks almost the same.')
c=s.c; INK=c.ink; R=random.Random(8); cos,sin,rad=math.cos,math.sin,math.radians

# ---- helpers -------------------------------------------------------------
def smooth(pts,closed=True,k=.17):
    """soft outline through points (Catmull-Rom as Bezier curves)"""
    n=len(pts); g=(lambda i: pts[i%n]) if closed else (lambda i: pts[max(0,min(n-1,i))])
    d=f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if closed else n-1):
        a,b,e,h=g(i-1),g(i),g(i+1),g(i+2)
        d+=f'C{f1(b[0]+(e[0]-a[0])*k)} {f1(b[1]+(e[1]-a[1])*k)} {f1(e[0]-(h[0]-b[0])*k)} {f1(e[1]-(h[1]-b[1])*k)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if closed else '')
def tube(q,c0=.9,c1=.9):
    """tapered limb through (x, y, width) points, with round ends"""
    L,Rr=[],[]; n=len(q)
    for i,(x,y,w) in enumerate(q):
        a,b=q[max(0,i-1)],q[min(n-1,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dy) or 1; L.append((x+dy/l*w/2,y-dx/l*w/2)); Rr.append((x-dy/l*w/2,y+dx/l*w/2))
    def cap(p,o,k): l=math.hypot(p[0]-o[0],p[1]-o[1]) or 1; return (p[0]+(p[0]-o[0])/l*p[2]/2*k,p[1]+(p[1]-o[1])/l*p[2]/2*k)
    return smooth(([cap(q[0],q[1],c0)] if c0 else [])+L+([cap(q[-1],q[-2],c1)] if c1 else [])+Rr[::-1])
BIG='M-2000 -2000H4000V4000H-2000Z'
def solid(d,col,dx=6,dy=4,dk=None,lt=None,e=0):
    """a shape with a darker plane on its right and lower side and, if e, a light edge on the upper left"""
    s.path(d,col); g=f'<g clip-path="{s.clip(f"<path d=\'{d}\'/>")}">'
    if dx or dy: g+=f'<path d="{BIG}{d}" fill-rule="evenodd" fill="{dk or darken(col,.25)}" transform="translate({-dx} {-dy})"/>'
    if e: g+=f'<path d="{BIG}{d}" fill-rule="evenodd" fill="{lt or lighten(col,.4)}" transform="translate({e} {round(e*.8,1)})"/>'
    s.raw(g+'</g>')
def inside(d,*draw):
    """paths (d, fill) clipped to a shape"""
    s.raw(f'<g clip-path="{s.clip(f"<path d=\'{d}\'/>")}">')
    for a in draw: s.path(a[0],a[1],opacity=a[2] if len(a)>2 else None)
    s.raw('</g>')

# ---- the customer: she points at one bowl, and her other hand has just let the star go
SK,SK2,SK3='#b9774a','#8f5232','#d99a68'; HA,HA2,HA3='#2a1230','#1b0a22','#5d3a70'; YE,YE2,YE3='#ffc93d','#e0922a','#fff0b0'
def hand_open(x,y,k,rot,col=SK,dk=SK2):
    """an open hand, fingers spread upward"""
    with s.at(x,y,k,rot):
        for x0,a,L in ((-15,-24,42),(-5,-8,52),(7,9,52),(17,27,42)): s.line(x0,-12,x0+sin(rad(a))*L,-12-cos(rad(a))*L,dk,18); s.line(x0-1.5,-13,x0-1.5+sin(rad(a))*L,-13-cos(rad(a))*L,col,14.5)
        s.path('M20 14C36 6 42 -8 46 -22',stroke=dk,sw=20); s.path('M18 12C34 4 40 -10 44 -23',stroke=col,sw=16)
        s.rect(-26,-24,52,54,col,r=20); s.path('M-12 8Q2 18 18 4',stroke=dk,sw=4.5)
def hand_point(x,y,k,rot,col=SK,dk=SK2):
    """a pointing hand; the finger points to the right"""
    with s.at(x,y,k,rot):
        s.rect(-38,-24,58,54,col,r=20); s.path('M-34 20Q-20 32 4 30',stroke=dk,sw=5)
        s.line(4,-14,64,-17,dk,21); s.line(4,-15.5,63,-18.5,col,17)
        for j,(y0,l) in enumerate(((3,28),(16,26),(28,19))): s.line(4,y0+1.5,l,y0+1.5,dk,17); s.line(4,y0,l-1,y0,col,13)
        s.line(-16,-12,12,2,dk,19); s.line(-17,-13.5,10,0,col,15)
def girl():
    """x to the right, y down; origin at the base of her neck"""
    # far arm, thrown up to the right
    solid(tube([(76,62,74),(150,18,62),(196,-62,50),(228,-118,44)],.6,0),mix(YE,YE2,.35),10,8,YE2,YE,0); s.line(210,-122,250,-104,YE2,17); hand_open(246,-158,1.02,16)
    # hood, body
    s.path(smooth([(-104,10),(-60,-34),(10,-44),(74,-22),(96,30),(40,70),(-60,66)]),YE2)
    B=smooth([(-196,520),(-206,260),(-186,130),(-140,56),(-70,20),(20,14),(84,40),(120,110),(128,260),(140,520)]); solid(B,YE,26,6,YE2,YE3,8)
    s.path('M34 60C48 200 44 340 50 520',stroke=YE2,sw=9)
    for y in (150,250): s.rect(22,y,46,20,'#8a3d22',r=9); s.circle(22,y+10,10,'#c8662e')
    # pocket with a strip of star stickers: more votes to give
    s.raw('<g transform="rotate(-7 -100 330)">'); s.rect(-134,266,66,120,'#e8dcf5',r=6); s.rect(-134,266,58,120,'#ffffff',r=6)
    for j in (0,1): star(-105,292+j*46,17)
    s.raw('</g>'); solid('M-166 330H-34V420Q-34 442 -56 442H-144Q-166 442 -166 420Z',YE,9,7,YE2,YE3,5); solid('M-172 318H-28V350Q-100 366 -172 350Z',mix(YE,YE2,.35),0,6,YE2,YE3,5); s.circle(-100,342,8,'#8a3d22')
    # scarf
    solid(smooth([(-92,14),(-40,-22),(24,-26),(78,0),(74,44),(20,66),(-50,62),(-96,44)]),'#ff5f9c',10,9,'#c92f6c','#ff9cc0',5); s.path('M-72 26Q-10 52 56 22M-60 2Q-10 24 50 -4',stroke='#c92f6c',sw=6)
    solid(smooth([(28,40),(66,34),(84,110),(92,178),(46,184),(38,110)]),'#ff5f9c',10,6,'#c92f6c','#ff9cc0',4)
    for k in range(4): s.line(52+k*12,180,54+k*13,200,'#ff5f9c' if k<2 else '#c92f6c',8)
    # head
    with s.at(-6,-108,1,-4):
        for x,y,r in ((-74,-28,44),(-88,24,38),(-80,64,32),(-54,-74,46),(-8,-98,44),(38,-86,38),(68,-54,28)): s.circle(x+4,y+6,r,HA2)
        for x,y,r in ((-74,-28,42),(-88,24,36),(-80,62,30),(-54,-74,44),(-8,-98,42),(38,-86,36),(68,-54,26)): s.circle(x,y,r,HA)
        F=smooth([(-62,-30),(-60,20),(-44,64),(-6,90),(34,82),(62,48),(71,10),(66,-36),(20,-72),(-34,-66)]); s.path(F,SK); inside(F,('M66 -80C76 0 52 60 -30 78L-40 110H120V-80Z',SK2,.55),('M-70 -40C-66 30 -54 60 -30 80L-80 90Z',SK3,.8))
        s.circle(-62,16,19,SK); s.path('M-68 8q12 -4 12 10q-2 8 -9 7',stroke=SK2,sw=5); s.circle(-64,44,8,'#24b6d9'); s.circle(-66,42,2.6,'#ffffff')
        for x,y,r in ((-46,-56,27),(-10,-74,27),(28,-72,25),(56,-56,20)): s.circle(x,y,r,HA)
        for x,y,r in ((-64,-88,20),(-18,-112,19),(-90,-32,18),(30,-98,15)): s.path(f'M{x-r} {y+4}a{r} {r} 0 0 1 {r} {-r}',stroke=HA3,sw=7)
        s.path('M-74 -62C-40 -100 40 -112 78 -66L70 -48C36 -88 -34 -78 -64 -44Z','#ff5f9c'); s.path('M-74 -62C-40 -100 40 -112 78 -66L75 -60C40 -100 -36 -92 -71 -56Z','#ff9cc0')
        for x,w,h,px in ((8,17,20,5),(50,12.5,19,4)): s.ellipse(x,2,w,h,'#ffffff'); s.ellipse(x+px,7,w*.62,h*.66,NIGHT); s.circle(x+px-3,0,4.6,'#ffffff')
        s.path('M-14 -30q18 -15 38 -4M40 -33q14 -9 25 2',stroke=HA,sw=8); s.path('M34 18q17 9 4 20',stroke=SK2,sw=7)
        s.path('M-4 42C18 50 42 48 60 38C60 66 44 80 28 79C10 78 -4 62 -4 42Z','#6b1230'); s.path('M4 45C20 51 40 50 53 43L50 54C38 59 22 59 8 55Z','#ffffff'); s.path('M10 69C18 60 38 60 46 67C40 76 34 79 28 79C20 78 14 75 10 69Z','#ff7f8f')
        s.ellipse(-24,36,15,10,'#ff6a5a',opacity=.5); inside(F,('M56 30a10 8 0 1 0 20 0a10 8 0 1 0 -20 0Z','#ff6a5a',.4))
        for x,y in ((-34,22),(-24,26),(-14,21)): s.circle(x,y,2.6,SK2)
def girl_near_arm():
    solid(tube([(-120,96,92),(-86,214,82),(10,214,66),(78,178,56)],.6,0),YE,10,14,YE2,YE3,7); s.path('M-100 238Q-60 262 -10 246',stroke=YE2,sw=8); s.line(68,152,88,204,YE2,20); hand_point(122,162,1.12,-17)

# ---- noodle bowls
def star(x,y,r,col='#ffd23f',edge='#e8861f',rot=0,shine=True):
    q=lambda r0:[(x+(r0 if i%2==0 else r0*.5)*cos(rad(rot-90+i*36)),y+(r0 if i%2==0 else r0*.5)*sin(rad(rot-90+i*36))) for i in range(10)]
    s.poly(q(r),edge,edge,r*.34); s.poly(q(r*.93),col,col,r*.22)
    if shine: s.path(f'M{f1(x-r*.34)} {f1(y-r*.12)}L{f1(x-r*.12)} {f1(y-r*.2)}L{f1(x-r*.02)} {f1(y-r*.46)}',stroke='#fff6c9',sw=r*.13)
def egg(x,y,k,rot=0,yolk='#ffa52e'):
    with s.at(x,y,k,rot): s.ellipse(3,5,41,31,'#e0b98a'); s.ellipse(0,0,41,31,'#fffaf0'); s.ellipse(2,2,23,19,'#e87a1c'); s.ellipse(0,0,22,18,yolk); s.ellipse(-7,-6,7,4.5,'#fff0b8')
def naruto(x,y,k,rot=0):
    with s.at(x,y,k,rot):
        d=smooth([(35*(1.1 if i%2 else .94)*cos(rad(i*18)),31*(1.1 if i%2 else .94)*sin(rad(i*18))) for i in range(20)]); s.raw('<g transform="translate(3 5)">'); s.path(d,'#e0b9c8'); s.raw('</g>'); s.path(d,'#ffffff'); s.path('M-16 4C-18 -14 14 -18 16 0C17 13 -5 15 -6 3C-6 -4 6 -5 6 1',stroke='#ff5f9c',sw=7)
def onion(x,y,r=11,col='#4fc23f'): s.ellipse(x+1.5,y+2.5,r,r*.72,'#23803a'); s.ellipse(x,y,r,r*.72,col); s.ellipse(x,y,r*.5,r*.34,'#d8f5a8')
def shrimp(x,y,k,rot=0):
    with s.at(x,y,k,rot):
        d='M-46 20C-50 -24 -10 -48 26 -34C52 -24 58 6 40 26C36 30 28 26 30 20C36 4 24 -8 8 -8C-10 -8 -18 6 -16 22C-18 36 -42 36 -46 20Z'; solid(d,'#ff8a5c',6,6,'#d9512f','#ffc2a0',4)
        s.path('M-34 -8L-20 2M-16 -28L-8 -12M10 -34L8 -16M32 -26L22 -10',stroke='#ffe0cc',sw=6); s.path('M36 22L62 34L52 44L64 54L34 48Z','#e0592f')
def bowl_body(x,y,w,col,trim,pat):
    """y = foot. Returns the height of the rim"""
    h=w*.56; T=y-h*.9; F=f1; d=f'M{F(x-w/2)} {F(T)}C{F(x-w*.47)} {F(T+h*.5)} {F(x-w*.33)} {F(y-h*.14)} {F(x-w*.2)} {F(y-h*.1)}L{F(x-w*.185)} {F(y)}H{F(x+w*.185)}L{F(x+w*.2)} {F(y-h*.1)}C{F(x+w*.33)} {F(y-h*.14)} {F(x+w*.47)} {F(T+h*.5)} {F(x+w/2)} {F(T)}A{F(w/2)} {F(w*.125)} 0 0 1 {F(x-w/2)} {F(T)}Z'
    s.ellipse(x+w*.06,y+2,w*.36,w*.045,NIGHT,opacity=.32); solid(d,col,w*.1,w*.02,darken(col,.3),lighten(col,.45),w*.018)
    cp=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); pat(x,T,w,h); s.path(f'M{F(x+w*.3)} {F(T-20)}C{F(x+w*.32)} {F(T+h*.5)} {F(x+w*.14)} {F(y)} {F(x-w*.05)} {F(y+8)}H{F(x+w*.6)}V{F(T-20)}Z',darken(col,.5),opacity=.28); s.raw('</g>')
    s.path(f'M{F(x-w*.43)} {F(T+h*.24)}C{F(x-w*.4)} {F(T+h*.5)} {F(x-w*.33)} {F(T+h*.68)} {F(x-w*.27)} {F(T+h*.76)}',stroke=lighten(col,.65),sw=w*.028)
    return T
def rim(x,T,w,trim): s.path(f'M{f1(x-w/2)} {f1(T)}A{f1(w/2)} {f1(w*.125)} 0 0 0 {f1(x+w/2)} {f1(T)}',stroke=mix(trim,'#b8401f',.42),sw=w*.05); s.path(f'M{f1(x-w/2)} {f1(T-w*.008)}A{f1(w/2)} {f1(w*.125)} 0 0 0 {f1(x+w/2)} {f1(T-w*.008)}',stroke=trim,sw=w*.032)
def strands(L,w=11,a='#ffe59a',b='#e0a03a'):
    for d in L: s.path(d,stroke=b,sw=w+5); s.path(d,stroke=a,sw=w)
def chopsticks(x,y,L,ang,gap=9):
    for m in (0,1):
        with s.at(x+m*gap*2,y+m*3,1,ang+m*5): s.path(f'M0 -3L{L} -8V8L0 3Z','#e2452f' if not m else '#c22f3a'); s.path(f'M{L*.72} -7L{L} -8V8L{L*.72} 7Z','#ffd23f')

def glow(col,o,mid=.5):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def fade(col,o0,o1,x1=0,y1=0,x2=0,y2=1,units='',col2=None):
    i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{units}><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col2 or col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
USER=' gradientUnits="userSpaceOnUse"'

# ================================================================== the market street, running away from us
VX,VY=640,492
s.rect(-2,-2,1604,1004,s.grad('#250a40','#5a1450','#c22c58','#ff8547','#8a2550','#5a1546'))
s.ellipse(VX,VY-10,560,330,glow('#ffb84a',.85))
for k in range(40): s.circle(R.uniform(330,1600),R.uniform(100,330),R.uniform(1.4,3.4),'#ffe9c0',opacity=.8)
s.path('M300 470L330 400L372 380L404 402L430 372L470 404L505 432L540 452L600 470L680 470L735 448L770 420L812 396L850 372L900 390L1000 340V600H300Z','#6b1c55')
def stall(side,t0,t1,c1,c2):
    """one stall of the row beside the street, between two depths"""
    X=lambda t:VX+side*650*t; q=lambda t,h:(X(t),VY-h*t); m=(t0+t1)/2
    s.poly([q(t0,250),q(t1,250),q(t1,-260),q(t0,-260)],s.grad('#ffe08a','#ffa13d','#d9512f')); 
    for h in (60,): s.poly([q(t0,h),q(t1,h),q(t1,h-14),q(t0,h-14)],'#a83a2f')
    s.poly([q(t0,-70),q(t1,-70),q(t1,-270),q(t0,-270)],c2); s.poly([q(t0,-70),q(t1,-70),q(t1,-92),q(t0,-92)],lighten(c2,.35))
    n=5; out=.10
    for k in range(n):
        a=t0+(t1-t0)*k/n; b=t0+(t1-t0)*(k+1)/n; A,B=(X(a)-side*70*a,VY-165*a),(X(b)-side*70*b,VY-165*b); col=c1 if k%2==0 else '#fff4ea'
        s.poly([q(a,262),q(b,262),B,A],col); s.path(f'M{f1(A[0])} {f1(A[1])}L{f1(B[0])} {f1(B[1])}Q{f1((A[0]+B[0])/2)} {f1((A[1]+B[1])/2+34*m)} {f1(A[0])} {f1(A[1])}Z',darken(col,.16))
for t0,t1,a,b in ((.12,.18,'#24b6d9','#8f2f6a'),(.19,.29,'#ff5f9c','#5f2a8a'),(.31,.50,'#8f4bea','#a8324f'),(.53,.86,'#24b6d9','#5f2a8a'),(.90,1.5,'#ff5f9c','#8f2f6a')):
    stall(-1,t0,t1,a,b)
    if t1<.9: stall(1,t0,t1,'#ff5a4d' if a!='#ff5f9c' else '#24b6d9',b)
s.poly([(VX-60,VY+34),(VX+60,VY+34),(1500,1000),(-240,1000)],s.grad('#ffb45e','#b8384f','#6b1c55'))

def lantern(x,y,r,col='#ff4a3d',halo=1.0,cord=None):
    if cord is not None: s.line(x,cord,x,y-r,'#3a1440',max(2.5,r*.09))
    s.circle(x,y,r*2.1,glow('#ffb03a' if col!='#ffc23e' else '#ffd76a',.62*halo))
    with s.at(x,y,r/50):
        s.rect(-17,-56,34,16,'#ffd23f',r=5); s.rect(3,-56,14,16,'#c97a1c',r=5); s.rect(-15,42,30,13,'#ffd23f',r=5); s.rect(2,42,13,13,'#c97a1c',r=5)
        d='M-24 -46H24C64 -40 64 40 24 46H-24C-64 40 -64 -40 -24 -46Z'; s.path(d,col); inside(d,('M14 -50C50 -30 50 30 14 50H70V-50Z',mix(col,'#a8301f',.36)),('M-26 -50C-66 -30 -66 30 -26 50C-44 20 -44 -20 -26 -50Z',lighten(col,.28)))
        s.ellipse(-4,0,20,34,mix(col,'#ffe27a',.55)); s.ellipse(-5,-2,10,20,'#fff3b8')
        s.path('M-14 -46C-34 -30 -34 30 -14 46M14 -46C34 -30 34 30 14 46M0 -46V46',stroke=mix(col,'#a8301f',.32),sw=3.5)
        s.path('M0 55V74M-7 55V70M7 55V70',stroke='#ffd23f',sw=4.5)
def garland(x0,y0,x1,y1,sag,n,r0,r1):
    s.path(f'M{x0} {y0}Q{(x0+x1)/2} {(y0+y1)/2+2*sag} {x1} {y1}',stroke='#3a1440',sw=3.5)
    for k in range(1,n+1):
        t=k/(n+1); x=(1-t)**2*x0+2*t*(1-t)*(x0+x1)/2+t*t*x1; y=(1-t)**2*y0+2*t*(1-t)*((y0+y1)/2+2*sag)+t*t*y1; r=r0+(r1-r0)*t; lantern(x,y+r*1.1,r,'#ff4a3d' if k%2 else '#ffc23e',.8)
garland(452,392,834,392,12,8,13,13); garland(470,300,850,316,10,5,19,19)

# ================================================================== people in the street
def passer(x,y,k,skin,hair,coat,style=0,look=0,star_=False):
    sk,sd=skin,darken(skin,.24)
    with s.at(x,y,k):
        solid('M-62 150C-66 80 -58 46 -24 38H24C58 46 66 80 62 150Z',coat,12,0,darken(coat,.28)); s.rect(-11,22,22,26,sd,r=8)
        if style in (1,3): s.path('M-36 -8C-44 40 -40 62 -30 70H30C40 62 44 40 36 -8Z',hair)
        s.ellipse(0,0,31,34,sk); inside('M-31 0A31 34 0 0 1 31 0A31 34 0 0 1 -31 0Z',('M14 -40C24 0 14 26 -14 38H40V-40Z',sd,.5))
        if style==0: s.path('M-33 2C-40 -44 40 -46 33 2C28 -14 20 -18 8 -18Q-18 -16 -24 -14Q-30 -8 -33 2Z',hair)
        elif style==1: s.path('M-35 8C-42 -46 42 -46 35 8C28 -16 14 -22 -2 -24Q-24 -14 -35 8Z',hair)
        elif style==2: s.path('M-36 -8C-36 -48 36 -48 36 -8Z','#24b6d9'); s.rect(-39,-14,78,12,'#8fe6f7',r=6); s.circle(0,-42,10,'#ffffff')
        elif style==3: s.path('M-35 8C-42 -46 42 -46 35 8C24 -12 20 -20 14 -24Q-10 -8 -35 8Z',hair); s.circle(0,-42,15,hair)
        elif style==4: s.path('M-33 -2C-36 -20 -30 -26 -28 -28M33 -2C36 -20 30 -26 28 -28',stroke=hair,sw=9); s.path('M-22 16Q0 48 22 16Q0 24 -22 16Z',hair)
        for m in (-1,1): s.ellipse(m*11+look,-1,4,5.5,NIGHT)
        s.path('M-10 12Q0 22 10 12',stroke='#7a1f3a',sw=4.5); s.ellipse(-19,9,5,3.5,'#ff6a5a',opacity=.5); s.ellipse(19,9,5,3.5,'#ff6a5a',opacity=.5)
for a in ((590,474,.36,'#8d5a3b','#1b0a22','#b8324f',2),(690,476,.38,'#c68642','#1b0a22','#24777f',1),(646,478,.42,'#f1c19b','#7a3417','#5f2a8a',3),(762,466,.80,'#8d5a3b','#1b0a22','#24a4c9',1),(500,470,.94,'#f1c19b','#f0e8f4','#2f7fb0',4)): passer(*a)

# ================================================================== the empty chair of the judge
def chair(x,y,k):
    W1,W2,W3='#fff4ea','#d6bfee','#8d6cc0'
    with s.at(x,y,k):
        for a,b in (((-40,150),(-74,570)),((86,150),(120,570))): s.line(*a,*b,W3,15)
        for h in (262,352): s.line(-48-(h-150)*.05,h,92+(h-150)*.08,h,W3,11)
        s.path('M-54 -26C-54 -36 -46 -42 -38 -42H78C86 -42 94 -36 94 -26V128H-54Z',W2); s.path('M-58 -30C-58 -40 -50 -46 -42 -46H72C82 -46 88 -40 88 -30V124H-58Z',W1); s.path('M-48 -20V-26Q-48 -36 -38 -36H-6',stroke='#ffffff',sw=6)
        s.poly([(-88,146),(78,146),(102,114),(-56,114)],'#ff9cc0'); s.path('M-88 146H78V166Q-4 176 -88 166Z','#ff5f9c'); s.poly([(78,146),(102,114),(102,134),(78,166)],'#c92f6c')
        s.rect(-94,164,176,20,W1,r=4); s.poly([(82,164),(106,134),(106,154),(82,184)],W2)
        for a,b in (((-82,182),(-131,590)),((72,182),(118,590))): s.line(a[0]+5,a[1],b[0]+5,b[1],W3,20); s.line(*a,*b,W1,16)
        for h in (246,316,386,456): l=-82-(h-182)*.12; r=72+(h-182)*.114; s.rect(l,h+6,r-l,12,W3); s.rect(l,h,r-l,13,W1,r=3)
        for m,x0 in ((-1,-86),(1,78)): s.line(x0,148,x0,94,W2 if m>0 else W1,14); s.line(x0-6,92,x0+30,72,W2,17); s.line(x0-7,89,x0+28,69,W1,12)
        s.label(16,16,'judge',size=50,color=INK,weight=800)
        # nobody has sat here for a while: a gavel left behind, a web and its owner
        with s.at(2,122,1.05,-12): s.line(8,6,72,20,'#8a3d22',12); s.rect(-28,-17,56,34,'#c8662e',r=6); s.rect(-28,3,56,14,'#8a3d22',r=5); s.rect(-19,-17,8,34,'#ffd23f'); s.rect(11,-17,8,34,'#ffd23f')
        s.path('M90 -30L128 44M90 -30L112 58M90 -30L136 20M90 -30L142 -6M100 -10Q108 -8 113 -19M104 8Q118 8 126 -13M108 28Q126 24 134 0M112 50Q132 40 139 10',stroke='#fff4ea',sw=3.2); s.path('M142 -8L104 60',stroke='#fff4ea',sw=3.2)
        s.line(130,40,130,92,'#fff4ea',3); s.circle(130,106,14,'#8f4bea'); s.path('M118 101l-11 -6M118 109l-12 3M142 101l11 -6M142 109l12 3',stroke='#8f4bea',sw=4.5); s.circle(125.5,104,3.6,'#ffffff'); s.circle(134.500,104,3.6,'#ffffff'); s.path('M125 112q5 4 10 0',stroke='#ffffff',sw=2.6)
s.ellipse(634,440,200,260,glow('#ffd76a',.6)); chair(622,240,.98)

# ================================================================== the recipe board
for x in (862,1184): s.line(x,80,x,212,'#ffd98a',7)
s.rect(804,212,448,330,NIGHT,r=16,opacity=.4); s.rect(796,198,448,330,'#7a3524',r=16); s.rect(796,198,448,318,'#d9803f',r=16); s.rect(812,214,416,288,'#a84f2c',r=8); s.path('M806 330V222Q806 208 820 208H980',stroke='#ffc27a',sw=6)
def mini(x,y,k):
    with s.at(x,y,k): s.path('M-40 -6C-30 -26 -14 -30 -4 -20C6 -34 28 -28 38 -6Z','#ffcf6b'); s.path('M-46 -6H46C42 24 26 34 14 36V42H-14V36C-26 34 -42 24 -46 -6Z','#ff5f7a'); s.path('M20 -6H46C42 24 26 34 14 36V42H4C22 30 24 14 20 -6Z','#c92f5c')
ROWS=(('egg',3,4),('hot-pepper',4,3),('leafy-green',2,2),('shrimp',3,3))
def sheet(x,y,rot,name,new):
    with s.at(x,y,1,rot):
        w,h=194,276; P0,P1=('#fffaf0','#e6d4c4') if new else ('#ffe9bd','#d9b885'); s.rect(-w/2+6,-h/2+9,w,h,NIGHT,r=6,opacity=.35); s.rect(-w/2,-h/2,w,h,P0,r=6); s.poly([(w/2-20,h/2),(w/2,h/2-20),(w/2,h/2+1)],'#a84f2c'); s.poly([(w/2-20,h/2),(w/2-18,h/2-18),(w/2,h/2-20)],P1)
        mini(-44,-80,.9)
        for j,(ic,a,b) in enumerate(ROWS):
            yy=-26+j*36; s.prop(ic,-70,yy,33); n=b if new else a
            for i in range(5):
                xx=-36+i*27; on=i<n; ch=new and (i<b)!=(i<a)
                if on: s.circle(xx,yy,9.5,'#24a4c9' if ch else ('#5a2a4a' if new else '#8a5a4a'))
                else: s.circle(xx,yy,8,'none',stroke='#24a4c9' if ch else ('#d8c3b4' if new else '#d3b080'),sw=3.5)
                if ch: s.circle(xx,yy,15,'none',stroke='#24b6d9',sw=3.5)
        s.label(-4,114,name,size=34,color=INK,weight=800)
sheet(909,358,-2,'old recipe',False); sheet(1127,360,1.5,'new recipe',True)

# ================================================================== Chip the cook, in front of the back wall of the stall
s.rect(1262,60,342,730,s.grad('#6b1c44','#8f2a4e','#c2503f')); s.rect(1262,60,14,730,'#e08a48'); s.rect(1276,60,8,730,'#4a1238')
for x in (1366,1452,1538): s.rect(x,60,5,730,'#5a1640',opacity=.55)
s.ellipse(1536,200,210,210,glow('#ffc24a',.55))
CH=304; CX,CY=1408,614; K=CH/200; COL=c.a
n0=len(s.out); s.chip(CX,CY,CH,mood='joy',color=COL,hat='chef',arms=False,shadow=False,look=(-6,-4)); del s.out[n0+1:n0+7]      # the counter hides the legs

# ================================================================== the star's flight, past the chair and onto the recipe
SX,SY=1176,254
FL=[(462,322),(516,226),(626,154),(780,126),(950,138),(1086,182),(SX,SY)]
def ribbonpath(pts,w0,w1): return tube([(x,y,w0+(w1-w0)*(k/(len(pts)-1))**1.3) for k,(x,y) in enumerate(pts)],.4,0)
s.path(ribbonpath(FL,4,78),fade('#ff8a1f',.0,.85,462,322,SX,SY,USER)); s.path(ribbonpath(FL,3,50),fade('#ffd23f',.15,1,462,322,SX,SY,USER)); s.path(ribbonpath(FL,1,20),fade('#fffbe0',.2,1,462,322,SX,SY,USER))
def spark(x,y,r,col='#fff6c9'): s.path(f'M{x} {y-r}Q{x} {y} {x+r} {y}Q{x} {y} {x} {y+r}Q{x} {y} {x-r} {y}Q{x} {y} {x} {y-r}Z',col)
# a short thread ties the new recipe to the old one
s.path('M984 232Q1018 264 1052 232',stroke='#ff5f9c',sw=7)
for x in (984,1052): s.circle(x+3,236,12,NIGHT,opacity=.3); s.circle(x,231,12,'#8f4bea'); s.circle(x-4,227,4,'#ffffff')
for x,y,r in ((500,214,15),(560,236,10),(596,140,16),(724,176,12),(742,118,9),(872,118,13),(884,182,10),(1000,132,11),(484,356,10)): spark(x,y,r)
s.circle(SX,SY,88,glow('#ffe27a',.85)); star(SX,SY,50,rot=8)
# Chip's hands: one presses the star on, one holds the ladle
s.arm(CX-.46*CH,CY+30,1204,500,1236,284,CH,color=COL); s.glove(1231,274,CH)
with s.at(1556,566,.86,1):
    s.line(0,0,0,-150,'#8a5a9a',14); s.line(-2,0,-2,-150,'#efe6ff',9); s.path('M-46 -196H42C40 -150 22 -140 -2 -140S-44 -150 -46 -196Z','#efe6ff'); s.path('M10 -196H42C40 -150 22 -140 -6 -140C10 -154 14 -176 10 -196Z','#b79bdc'); s.ellipse(-2,-196,44,11,'#8a5a9a'); s.ellipse(-2,-195,37,8,'#f08a2c')
s.arm(CX+.47*CH,CY+26,1602,656,1557,560,CH,color=COL); s.glove(1556,554,CH)

# ================================================================== the counter
CT=770
s.rect(-2,CT,1604,60,s.grad('#ffcf7d','#ffab4f')); s.rect(-2,CT,1604,7,'#ffe9b0'); s.rect(-2,CT+52,1604,16,'#c8662e')
s.rect(-2,CT+66,1604,240,s.grad('#128aa8','#0c6f8f'))
W_=lambda x,y,r: f'M{x-r} {y}A{r} {r} 0 0 1 {x+r} {y}Z'
s.raw(f'<g clip-path="{s.clip(f"<rect x=\'-2\' y=\'{CT+66}\' width=\'1604\' height=\'240\'/>")}">')
for j,y in enumerate((862,898,934,970,1006)):            # painted waves
    for k in range(-1,17):
        x=k*104+(52 if j%2 else 0); 
        for r,q in ((52,'#0c6484'),(43,'#1ea3c0'),(31,'#0c6484'),(20,'#1ea3c0')): s.path(W_(x,y,r),mix(q,'#128aa8',.25))
s.raw('</g>')
s.rect(-2,CT+66,1604,12,NIGHT,opacity=.3)
def patA(x,T,w,h):
    for k in range(9): xx=x-w*.52+k*w*.13; s.circle(xx,T+h*.56,w*.072,'none',stroke='#ffffff',sw=w*.02); s.circle(xx,T+h*.56,w*.034,'#ffffff')
def patB(x,T,w,h):
    s.path('M'+'L'.join(f'{f1(x-w*.55+k*w*.075)} {f1(T+h*(.47 if k%2 else .66))}' for k in range(16)),stroke='#ffe14d',sw=w*.026); s.path('M'+'L'.join(f'{f1(x-w*.55+k*w*.075)} {f1(T+h*(.60 if k%2 else .79))}' for k in range(16)),stroke='#ffffff',sw=w*.018)
AX,BX,BW,FT=572,985,372,808
# ---- bowl A, just right
T=bowl_body(AX,FT,BW,'#ff5f7a','#ffe14d',patA); s.ellipse(AX,T,BW/2,BW*.125,'#8a2a1a'); s.ellipse(AX,T+3,BW*.475,BW*.108,'#f08a2c')
def nest(x,y,k,flip=False):
    with s.at(x,y,k,0,flip):
        s.path('M-104 18C-112 -18 -60 -50 -8 -44C56 -52 112 -20 104 18Z','#e0a03a')
        strands(('M-96 14C-90 -18 -46 -36 -4 -32C40 -36 88 -18 96 14','M-74 16C-70 -8 -34 -20 0 -18C36 -20 66 -6 74 16','M-50 18C-44 2 -20 -6 2 -4C24 -6 44 2 50 18','M-90 -2C-60 -40 0 -48 40 -34','M-20 -38C20 -44 70 -30 92 -4'),10)
def surface(x,T,col,lt):
    """the front of the broth, so that the noodles sit in it"""
    s.raw(f'<g clip-path="{s.clip(f"<ellipse cx='{x}' cy='{f1(T+3)}' rx='{f1(BW*.475)}' ry='{f1(BW*.108)}'/>")}">'); w='M'+'L'.join(f'{f1(x-190+k*10)} {f1(T-3+3.2*sin(k*.9))}' for k in range(39)); s.path(w+f'V{f1(T+60)}H{x-190}Z',col); s.path(w,stroke=lt,sw=3.5); s.path(f'M{x-120} {f1(T+27)}Q{x-60} {f1(T+36)} {x-10} {f1(T+37)}M{x+40} {f1(T+35)}h26',stroke=lt,sw=5); s.raw('</g>')
for m in (0,1): s.poly([(AX+62+m*34,T-6),(AX+74+m*36,T-128+m*18),(AX+136+m*34,T-116+m*20),(AX+122+m*28,T+2)],['#1d5a3c','#2c7a4e'][m])
nest(AX-28,T-14,1.18); surface(AX,T,'#f08a2c','#ffb35c'); shrimp(AX-112,T-48,1.02,-8); naruto(AX+92,T-38,1.02,10); egg(AX-42,T-34,1.05,-12); egg(AX+30,T-16,1.0,14)
for x,y in ((-104,4),(-84,14),(84,12),(108,4),(-8,-52),(8,-62),(-22,-66),(62,-6),(-70,-8)): onion(AX+x,T+y,10)
rim(AX,T,BW,'#ffe14d')
# ---- bowl B, a bit of a mess
T=bowl_body(BX,FT,BW,'#8f4bea','#ffb36b',patB); s.ellipse(BX,T,BW/2,BW*.125,'#5a1f1a'); s.ellipse(BX,T+3,BW*.475,BW*.108,'#b8562c')
nest(BX+30,T-10,1.02,True); surface(BX,T,'#b8562c','#d97c48'); egg(BX-84,T-14,.98,20,'#8fa84a')
with s.at(BX+66,T-44,1,18): s.path('M-10 30V-6H10V30Z','#8fce5a'); [s.circle(a,b,r,q) for a,b,r,q in ((-16,-14,17,'#2f8f4a'),(16,-14,17,'#1f6f3c'),(0,-26,19,'#3fae55'),(0,-8,14,'#2f8f4a'))]
rim(BX,T,BW,'#ffb36b')
strands((f'M{BX+126} {T-6}C{BX+176} {T-26} {BX+190} {T+20} {BX+176} {T+70}S{BX+190} {T+130} {BX+166} {T+150}',f'M{BX+104} {T-2}C{BX+140} {T-24} {BX+164} {T+10} {BX+150} {T+64}',f'M{BX-150} {T+4}C{BX-180} {T-10} {BX-196} {T+30} {BX-178} {T+84}'),10)
s.path(f'M{BX-60} {T+40}q4 40 -4 62q-12 10 -14 -6q4 -30 0 -54Z','#b8562c'); s.ellipse(BX+150,FT-2,54,11,'#b8562c'); s.ellipse(BX+142,FT-4,26,5,'#e8864a')
strands((f'M{BX+100} {FT-2}C{BX+130} {FT-20} {BX+170} {FT+8} {BX+206} {FT-10}',),9)
# ---- steam
def steam(x,y,k,o,flip=False):
    with s.at(x,y,k,0,flip): s.path(tube([(0,0,10),(-22,-46,30),(14,-96,34),(-14,-150,26),(10,-196,6)],.5,.5),fade('#fff4ea',o,0,0,1,0,0))
TA=FT-BW*.56*.9; steam(AX-152,TA-56,.8,.85,True); steam(AX-118,TA-92,.55,.7); steam(BX-158,TA-22,.34,.85); steam(BX-136,TA-34,.26,.7,True); steam(BX+212,TA-4,.62,.8,True)
# ---- things on the counter
def jar(x,y):
    s.ellipse(x+8,y+1,46,9,NIGHT,opacity=.3)
    for a,q in ((-16,'#e2452f'),(-6,'#ffd23f'),(5,'#8f4bea'),(15,'#e2452f')): s.line(x+a*.6,y-60,x+a*3,y-168,darken(q,.2),11); s.line(x+a*.6-2,y-60,x+a*3-2,y-168,q,7)
    d=f'M{x-38} {y-92}H{x+38}L{x+32} {y}H{x-32}Z'; solid(d,'#fff4ea',14,0,'#d3bfe0'); s.path(f'M{x-36} {y-64}H{x+36}L{x+35} {y-55}H{x-35}ZM{x-34} {y-46}H{x+34}L{x+33.5} {y-37}H{x-33.5}Z','#24b6d9'); s.ellipse(x,y-92,38,8,'#d3bfe0')
jar(1262,FT)
for j,q in enumerate(('#24b6d9','#ffe14d','#ff5f9c')):
    y=FT-j*26; x=1476+(j%2)*5; solid(f'M{x-62} {y-46}H{x+62}C{x+58} {y-14} {x+36} {y-6} {x+22} {y-4}V{y}H{x-22}V{y-4}C{x-36} {y-6} {x-58} {y-14} {x-62} {y-46}Z',q,14,3,mix(q,'#a8301f',.36) if q!='#24b6d9' else None)
    if j==2: s.ellipse(x,y-46,62,12,lighten(q,.4)); s.ellipse(x,y-45,50,8,darken(q,.25))

# ================================================================== the customer
s.raw('<g transform="translate(186 520) scale(1.02)">'); girl(); girl_near_arm(); s.raw('</g>')

# ================================================================== awning, lanterns and words
lantern(62,206,54,'#ff4a3d',1,40); lantern(1536,190,50,'#ffc23e',1,40)
for k in range(-1,17):
    x=k*100; q='#ff4f5e' if k%2 else '#fff4ea'; s.path(f'M{x} -4H{x+100}V62a50 38 0 0 1 -100 0Z',q); s.path(f'M{x} 50H{x+100}V62a50 38 0 0 1 -100 0Z','#d9335a' if k%2 else '#f6cfd6')
s.rect(-2,46,1604,8,'#ffd23f')
s.speech(330,196,'This one!',tail=(-34,226),size=50,color=INK)
for x,t in ((AX,'answer A'),(BX,'answer B')):
    for m in (-70,70): s.line(x+m,CT+60,x+m,CT+92,'#ffd23f',6)
    s.rect(x-118+5,CT+90+8,236,82,NIGHT,r=14,opacity=.35); s.rect(x-118,CT+90,236,82,'#fff4ea',r=14); s.rect(x-110,CT+98,220,66,'none',r=9,stroke='#ff5f7a' if x==AX else '#8f4bea',sw=5); s.label(x,CT+131,t,size=44,color=INK,weight=800)
s.save('/home/user/sky-book/art/stanford-finn-2.svg')
