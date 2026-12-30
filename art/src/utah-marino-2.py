import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A knowledge graph as a treehouse village. Houses = things, rope bridges = facts. Three clues are lit (mouse, tail, long nose);
# all three lead to the elephant shrew. The elephant has bridges to the tail and the long nose only. Far houses stay dark.
s=Scene('utah-marino-2','canyon',title='A web of facts helps AI name what it sees',
  desc='At sunset in a high forest, acorn shaped treehouses are joined by rope bridges with strings of lights. Chip walks from the house of a mouse, with a lantern and a photo of a half hidden brown animal, toward the biggest house, where a small brown elephant shrew pokes out its long nose. Bridges from a house with only a tail and a house with only a long nose lead there too. An elephant has bridges to the tail and the long nose but not to the mouse. Far houses are dark.')
c=s.c; INK=c.ink; R=random.Random(5); cos,sin,rad=math.cos,math.sin,math.radians
CREAM,YEL,CYAN,GRN=c.paper,c.b,c.a,c.d
SH='#1d0d3a'

# ------------------------------------------------------------------ helpers
def sm(pts,closed=True,k=1/6):
    """smooth curve through points"""
    n=len(pts); g=(lambda i:pts[i%n]) if closed else (lambda i:pts[max(0,min(n-1,i))]); d=f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if closed else n-1):
        a,b,e,f=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(e[0]-a[0])*k)} {f1(b[1]+(e[1]-a[1])*k)} {f1(e[0]-(f[0]-b[0])*k)} {f1(e[1]-(f[1]-b[1])*k)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if closed else '')
@contextlib.contextmanager
def inside(d):
    cp=s.clip(d if d[0]=='<' else f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def fade(col,o0,o1,angle=90):
    i=s._id('f'); a=rad(angle); dx,dy=cos(a)/2,sin(a)/2
    s.defs.append(f'<linearGradient id="{i}" x1="{.5-dx:.3f}" y1="{.5-dy:.3f}" x2="{.5+dx:.3f}" y2="{.5+dy:.3f}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def glow(col,o,mid=.45):
    i=s._id('g'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
GL=glow('#ffe58a',.85)
def bulb(x,y,r=6,q='#fff4b0'): s.circle(x,y,r*3.1,GL); s.circle(x,y,r,q)
def taper(pts,w0,w1,col,n=24):
    """a limb that gets thinner: smooth centre line through 4 Bezier points"""
    (a0,a1),(b0,b1),(c0,c1),(d0,d1)=pts; L,Rr=[],[]
    for i in range(n+1):
        t=i/n; u=1-t; x=u**3*a0+3*u*u*t*b0+3*u*t*t*c0+t**3*d0; y=u**3*a1+3*u*u*t*b1+3*u*t*t*c1+t**3*d1
        dx=3*u*u*(b0-a0)+6*u*t*(c0-b0)+3*t*t*(d0-c0); dy=3*u*u*(b1-a1)+6*u*t*(c1-b1)+3*t*t*(d1-c1); m=math.hypot(dx,dy) or 1; w=(w0+(w1-w0)*t)/2
        L.append((x-dy/m*w,y+dx/m*w)); Rr.append((x+dy/m*w,y-dx/m*w))
    s.poly(L+Rr[::-1],col); s.circle(a0,a1,w0/2,col); s.circle(d0,d1,w1/2,col); return L,Rr

# ================================================================== places
M=(108,738,118); S=(768,612,200); T=(228,288,110); E=(1000,176,122); N=(1420,322,120)      # x, y, radius of every house
SUN=(768,560)
# ------------------------------------------------------------------ sky at sunset, sun right behind the biggest house
s.rect(-2,-2,1604,1004,s.grad('#2b1f7c','#4a2f98','#93408f','#e0576e','#ff8f5e','#ffc56b','#ffc56b'))
s.circle(*SUN,560,glow('#ffe58a',.75)); 
q=''
for k in range(22): a,b=2*math.pi*(k+.2)/22,2*math.pi*(k+.62)/22; q+=f'M{SUN[0]} {SUN[1]}L{f1(SUN[0]+1200*cos(a))} {f1(SUN[1]+1200*sin(a))}L{f1(SUN[0]+1200*cos(b))} {f1(SUN[1]+1200*sin(b))}Z'
s.path(q,'#ffe9a0',opacity=.10)
s.circle(*SUN,318,'#ffe08a',opacity=.55); s.circle(*SUN,272,'#fff0b0')
for x,y,z in ((560,120,3.5),(660,48,4),(1180,70,4.5),(1250,150,3.5),(1120,120,3),(500,190,3),(1560,60,4),(90,150,4),(1220,30,3)): s.circle(x,y,z,'#ffffff',opacity=.85)
def cloud(x,y,w,q):
    s.rect(x,y,w,20,q,r=10); s.rect(x+w*.18,y-17,w*.52,20,q,r=10); s.rect(x+w*.34,y+17,w*.5,18,q,r=9)
cloud(1010,330,200,'#f08a7a'); cloud(420,250,150,'#c25a92'); cloud(1090,560,240,'#ffb47a')

# ------------------------------------------------------------------ the forest far below, layer by layer
def tops(y,col,edge,step,amp,seed,lo=1004):
    """a layer of pine tops seen from high up; the right side of every tree is in shade"""
    r=random.Random(seed); d=f'M-40 {lo}V{y+amp}'; x=-30; hi=''; P_=((0,.50),(.20,.02),(.13,.02),(.33,-.42),(.27,-.42),(.5,-1))
    while x<1640:
        w=step*r.uniform(.8,1.3); h=amp*r.uniform(.72,1.28)
        for u,v in P_+tuple((1-u,v) for u,v in P_[-2::-1]): d+=f'L{f1(x+w*u)} {f1(y+h*v)}'
        hi+=f'M{f1(x+w*.5)} {f1(y-h)}'+''.join(f'L{f1(x+w*(1-u))} {f1(y+h*v)}' for u,v in P_[-2::-1])+f'L{f1(x+w*.62)} {f1(y+h*.5)}L{f1(x+w*.55)} {f1(y+h*.02)}L{f1(x+w*.60)} {f1(y+h*.02)}L{f1(x+w*.52)} {f1(y-h*.42)}L{f1(x+w*.56)} {f1(y-h*.42)}Z'
        x+=w*.92
    s.path(d+f'L1660 {y+amp}V{lo}Z',col); s.path(hi,edge)
tops(700,'#f9a865','#ea8c58',58,66,1); tops(770,'#e97658','#cf5b55',76,84,2); tops(842,'#c24a60','#a43a5d',98,96,3); tops(930,'#8f2f60','#742556',122,112,4)
def trunk(x,w,y0,y1,col,lean=0,lit=None,dark=None,op=None):
    lit=lit or lighten(col,.2); dark=dark or darken(col,.25)
    d=f'M{f1(x-w*.62)} {y1}C{f1(x-w*.52)} {f1(y0+(y1-y0)*.6)} {f1(x-w*.46+lean)} {f1(y0+(y1-y0)*.3)} {f1(x-w*.42+lean)} {y0}H{f1(x+w*.42+lean)}C{f1(x+w*.46+lean)} {f1(y0+(y1-y0)*.3)} {f1(x+w*.52)} {f1(y0+(y1-y0)*.6)} {f1(x+w*.62)} {y1}Z'
    s.path(d,col)
    with inside(d): s.path(f'M{f1(x+w*.12+lean)} {y0}C{f1(x+w*.10)} {f1((y0+y1)/2)} {f1(x+w*.16)} {f1((y0+y1)/2)} {f1(x+w*.22)} {y1}H{x+w}V{y0}Z',dark); s.path(f'M{f1(x-w*.42+lean)} {y0}C{f1(x-w*.46+lean)} {f1(y0+(y1-y0)*.3)} {f1(x-w*.52)} {f1(y0+(y1-y0)*.6)} {f1(x-w*.62)} {y1}',stroke=lit,sw=w*.16)

def fartrunk(x,w,cols,lean=0):
    d=f'M{x-w*.7} 1004C{x-w*.5} 600 {x-w*.45+lean} 300 {x-w*.4+lean} -10H{x+w*.4+lean}C{x+w*.45+lean} 300 {x+w*.5} 600 {x+w*.7} 1004Z'; s.path(d,s.grad(*cols))
    with inside(d): s.path(f'M{x+w*.12+lean} -10C{x+w*.12} 400 {x+w*.1} 700 {x+w*.24} 1004H{x+w}V-10Z',SH,opacity=.16)
FT=('#50389f','#8a4391','#cc5674','#e2705e','#c24f5c')
for x,w,l in ((438,30,6),(1040,44,-8),(1176,30,4),(1296,40,-4)): fartrunk(x,w,FT,l)

# ================================================================== parts of the village
WOOD,WOODL,WOODD='#e0a05a','#ffd093','#a8623a'
def circ(x,y,r): return f'M{f1(x-r)} {f1(y)}a{f1(r)} {f1(r)} 0 1 0 {f1(2*r)} 0a{f1(r)} {f1(r)} 0 1 0 {f1(-2*r)} 0Z'
def house_back(x,y,r,body,cap,lit=True,deck=True,dorm=()):
    """an acorn house: deck behind, stem, painted wooden body, scaly cap, round window (all in units of r)"""
    U=lambda *v: [f1(q*r) for q in v]
    bd,bl=darken(body,.28),lighten(body,.35); cd,cl=darken(cap,.28),lighten(cap,.32)
    with s.at(x,y):
        if lit: s.circle(0,0,r*1.75,glow('#ffe58a',.42,.4))
        if deck: s.ellipse(0,r*.55,r*1.16,r*.16,WOODD if lit else darken(body,.4))
        s.path('M{} {}C{} {} {} {} {} {}'.format(*U(0,-1.1,-.02,-1.25,.02,-1.36,.12,-1.46)),stroke='#6b3350' if lit else cd,sw=r*.17)
        B='M{} {}C{} {} {} {} {} {}C{} {} {} {} {} {}C{} {} {} {} {} {}C{} {} {} {} {} {}Z'.format(*U(-1,-.1,-1,.6,-.5,1.0,0,1.08,.5,1.0,1,.6,1,-.1,1,-.7,.6,-1,0,-1,-.6,-1,-1,-.7,-1,-.1)); s.path(B,body)
        with inside(B):
            s.path('M{} {}C{} {} {} {} {} {}H{}V{}Z'.format(*U(.62,-1.0,.86,-.2,.72,.7,-.1,1.14,1.2,-1.0)),bd)
            for q in (-.72,-.36,.36,.72): s.path('M{} {}Q{} {} {} {}'.format(*U(q*1.0,-.5,q*1.18,.4,q*.18,1.06)),stroke=darken(body,.20),sw=max(2,r*.022))
            s.path('M{} {}C{} {} {} {} {} {}'.format(*U(-.86,-.06,-.86,.24,-.74,.5,-.58,.68)),stroke=bl,sw=r*.055)
        C='M{} {}C{} {} {} {} {} {}C{} {} {} {} {} {}Q{} {} {} {}Z'.format(*U(-1.08,-.20,-1.18,-.74,-.66,-1.2,0,-1.2,.66,-1.2,1.18,-.74,1.08,-.20,0,-.66,-1.08,-.20)); s.raw('<g transform="translate(0 {})">'.format(f1(r*.05))); s.path(C,SH,opacity=.28); s.raw('</g>'); s.path(C,cap)
        with inside(C):
            rows=((-.36,.5),(-.52,0),(-.68,.5),(-.84,0),(-1.0,.5),(-1.16,0))
            for j,(yy,o) in enumerate(rows):
                pts=[(i+o)*.272 for i in range(-5,6)]
                s.path(''.join(circ(q*r,(yy+.17*q*q)*r,r*.150) for q in pts),darken(cap,.15) if j%2 else cap,darken(cap,.36),max(1.6,r*.018))
            s.path('M{} {}C{} {} {} {} {} {}H{}V{}Z'.format(*U(.50,-1.3,.80,-.9,.86,-.5,.74,-.1,1.4,-1.3)),cd,opacity=.55)
            s.path('M{} {}C{} {} {} {} {} {}'.format(*U(-.92,-.56,-.86,-.78,-.68,-.95,-.46,-1.04)),stroke=cl,sw=r*.07)
        s.path('M{} {}Q{} {} {} {}'.format(*U(-1.08,-.20,0,-.66,1.08,-.20)),stroke=cl,sw=r*.075); s.path('M{} {}Q{} {} {} {}'.format(*U(.30,-.40,.72,-.38,1.08,-.20)),stroke=cap,sw=r*.075)
        w=r*.58; cy=r*.10
        if lit:
            s.circle(r*.02,cy+r*.03,w+r*.10,bd); s.circle(0,cy,w+r*.095,'#c98412'); s.circle(0,cy,w+r*.075,'#ffd23f'); s.path(f'M{f1(-(w+r*.06)*.94)} {f1(cy-(w+r*.06)*.34)}A{f1(w+r*.06)} {f1(w+r*.06)} 0 0 1 {f1(-(w+r*.06)*.3)} {f1(cy-(w+r*.06)*.95)}',stroke='#fff3b0',sw=r*.03)
            s.circle(0,cy,w,s.rgrad('#fff6c4','#ffe07a','#ffb347',cx=.45,cy=.4,r=.62))
        else:
            s.circle(0,cy,w+r*.09,darken(body,.3)); s.circle(0,cy,w,'#2b1650'); s.line(0,cy-w,0,cy+w,darken(body,.3),r*.07); s.line(-w,cy,w,cy,darken(body,.3),r*.07)
def house_front(x,y,r,lit=True,col=None):
    """front lip of the deck: the thing in the window stands on it"""
    a,b=(WOODL,WOOD) if lit else (lighten(col,.12),col)
    with s.at(x,y):
        q=lambda rx,ry,y0,sw: f'A{f1(rx*r)} {f1(ry*r)} 0 0 {sw} '
        s.path(f'M{f1(-1.16*r)} {f1(.55*r)}{q(1.16,.16,0,0)}{f1(1.16*r)} {f1(.55*r)}V{f1(.65*r)}{q(1.16,.16,0,1)}{f1(-1.16*r)} {f1(.65*r)}Z',b)
        s.path(f'M{f1(-1.16*r)} {f1(.55*r)}{q(1.16,.16,0,0)}{f1(1.16*r)} {f1(.55*r)}H{f1(.98*r)}{q(.98,.09,0,1)}{f1(-.98*r)} {f1(.55*r)}Z',a)
        if lit:
            for t_ in range(-70,71,20): xx=1.16*r*sin(rad(t_)); yy=.55*r+.16*r*cos(rad(t_)); s.line(xx,yy+1,xx,yy+r*.09,WOODD,max(2,r*.02))
class Bridge:
    """a rope bridge: back() before anybody walks on it, front() after"""
    def __init__(b,p,q,sag,lit=True,k=1,rail=54,n=None): b.p,b.q,b.sag,b.lit,b.k,b.rail=p,q,sag,lit,k,rail*k; b.n=n or max(4,int(math.hypot(q[0]-p[0],q[1]-p[1])/(23*k)))
    def D(b,t): return b.p[0]+(b.q[0]-b.p[0])*t,b.p[1]+(b.q[1]-b.p[1])*t+4*b.sag*t*(1-t)
    def curve(b,dx,dy,n=14): return sm([(x+dx,y+dy) for x,y in (b.D(i/n) for i in range(n+1))],False)
    def back(b):
        k=b.k; rope,rd=('#ffe2a8','#c98a4e') if b.lit else ('#8a5a94','#5f3a78'); a1,a2,a3=(WOODL,'#f0b56e',WOODD) if b.lit else ('#8a5a94','#7a4c88','#4a2a68'); dx,dy=5*k,-15*k
        s.path(b.curve(dx,dy-b.rail),stroke=rd,sw=5*k)
        for i in range(0,b.n+1,2): x,y=b.D(i/b.n); s.line(x+dx,y+dy,x+dx,y+dy-b.rail,rd,3.4*k)
        for i in range(b.n):
            (x0,y0),(x1,y1)=b.D((i+.07)/b.n),b.D((i+.93)/b.n); s.poly([(x0,y0),(x1,y1),(x1+dx,y1+dy),(x0+dx,y0+dy)],a1 if i%2 else a2); s.poly([(x0,y0),(x1,y1),(x1,y1+7*k),(x0,y0+7*k)],a3)
        s.path(b.curve(0,3*k),stroke=rd,sw=4*k)
    def front(b,skip=(0,0)):
        k=b.k; rope=('#ffe2a8') if b.lit else '#8a5a94'
        for i in range(1,b.n,2): x,y=b.D(i/b.n); s.line(x,y+2*k,x,y-b.rail,rope,4*k)
        s.path(b.curve(0,-b.rail),stroke=rope,sw=6.5*k)
        if b.lit:
            for i in range(1,b.n,2):
                x,y=b.D(i/b.n)
                if not skip[0]<x<skip[1]: bulb(x,y-b.rail+9*k,6.2*k)
        for (x,y) in (b.p,b.q): s.line(x,y+6*k,x,y-b.rail-10*k,'#a8623a' if b.lit else '#4a2a68',9*k); s.circle(x,y-b.rail-12*k,7*k,'#ffd23f' if b.lit else '#7a4c88')
def sign(x,y,text,size,top=None,lamps=None,fill='#ffe3b0',w=None,rot=0):
    """a hanging board; lamps=(on,total) = how many clues lead here"""
    w=w or text_w(text,size,800)+size*1.15; h=size*1.52
    if top is not None:
        for sx in (-1,1): s.line(x+sx*w*.32,top,x+sx*w*.36,y-h/2+6,'#ffe2a8',5)
    if lamps:
        for i in range(lamps[0]): s.circle(x-(lamps[1]-1)*size*.51+i*size*1.02,y-h/2-size*.30,size*1.05,GL)
    with s.at(x,y,1,rot):
        s.rect(-w/2+6,-h/2+10,w,h,SH,r=13,opacity=.35); s.rect(-w/2,-h/2,w,h,'#a8623a',r=13); s.rect(-w/2,-h/2,w,h-7,fill,r=13); s.path(f'M{f1(-w/2+8)} {f1(-h/2+24)}V{f1(-h/2+18)}a10 10 0 0 1 10 -10h7',stroke='#fff8e2',sw=5)
        for sx in (-1,1): s.circle(sx*(w/2-13),h/2-19,4,'#a8623a')
        s.label(0,-3,text,size=size,color=INK,weight=800)
    if lamps:
        on,tot=lamps; g=size*1.02; x0=x-(tot-1)*g/2
        for i in range(tot):
            X,Y=x0+i*g,y-h/2-size*.30; s.rect(X-size*.17,Y+size*.12,size*.34,size*.28,'#6b3350',r=4)
            if i<on: s.circle(X,Y,size*.33,'#ffd23f'); s.circle(X-size*.07,Y-size*.08,size*.17,'#fffbe0')
            else: s.circle(X,Y,size*.33,'#5a3a72'); s.circle(X-size*.08,Y-size*.1,size*.1,'#8a6aa6')
def leaf(x,y,a,L,w=.30):
    """outline of one pointed leaf"""
    ca,sa=cos(rad(a))*L,sin(rad(a))*L; q=lambda u,v: f'{f1(x+u*ca-v*sa)} {f1(y+u*sa+v*ca)}'
    return f'M{q(0,0)}C{q(.22,-w)} {q(.66,-w*.95)} {q(1,0)}C{q(.66,w*.95)} {q(.22,w)} {q(0,0)}Z'
def clump(x,y,w,h,seed,cols,L=46):
    """a mass of leaves: dark behind, lighter toward the light at the top left, single leaves along the rim"""
    r=random.Random(seed); dk,md,lt=cols
    def full(cx,cy,ww,hh,q,LL):
        a,b=ww/2,hh/2; n=max(10,int((a+b)*2.6/LL)); d=f'M{f1(cx-a)} {f1(cy)}a{f1(a)} {f1(b)} 0 1 1 {f1(2*a)} 0a{f1(a)} {f1(b)} 0 1 1 {f1(-2*a)} 0Z'
        for ring_,off in ((1.0,0),(.84,.5)):
            for i in range(n):
                t_=2*math.pi*(i+off+r.uniform(-.2,.2))/n; d+=leaf(cx+a*ring_*cos(t_)*.94,cy+b*ring_*sin(t_)*.94,math.degrees(math.atan2(sin(t_)*a,cos(t_)*b))+r.uniform(-28,28),LL*r.uniform(.8,1.25))
        s.path(d,q)
    full(x+w*.02,y+h*.04,w,h,dk,L); full(x-w*.03,y-h*.08,w*.84,h*.78,md,L*.92)
    d=''
    for _ in range(int(w*h/2600)):
        t_,u=r.uniform(0,6.28),math.sqrt(r.random())*.40; d+=leaf(x-w*.05+w*u*cos(t_),y-h*.12+h*u*sin(t_)*.9,r.uniform(20,160),L*r.uniform(.6,.95))
    s.path(d,lt)
LEAF=('#0f5560','#1a8078','#35ab86'); LEAF2=('#7a2a5c','#b53d62','#ea6a5e'); LEAF3=('#1a6f6a','#37a873','#8fe07a')
def twig(x,y,ang,n,L,col,lt):
    """a branch with pointed leaves"""
    with s.at(x,y,1,ang):
        s.line(0,0,n*L*.42,0,darken(col,.3),6)
        for i in range(n):
            for sx in (-1,1):
                with s.at((i+.5)*L*.42,0,1,sx*48): s.path(f'M0 0C{f1(L*.25)} {f1(-L*.26)} {f1(L*.7)} {f1(-L*.24)} {f1(L)} 0C{f1(L*.7)} {f1(L*.24)} {f1(L*.25)} {f1(L*.26)} 0 0Z',col if sx>0 else lt)
        with s.at(n*L*.42,0): s.path(f'M0 0C{f1(L*.25)} {f1(-L*.26)} {f1(L*.7)} {f1(-L*.24)} {f1(L)} 0C{f1(L*.7)} {f1(L*.24)} {f1(L*.25)} {f1(L*.26)} 0 0Z',lt)

# ================================================================== who lives there
BR,BRD,BRL,BEL='#cf7a3e','#9a4c2c','#f0ab68','#ffe6c2'
def nose(pts,w0,w1,k=1):
    """long bendy nose with rings and a dark tip"""
    L,Rr=taper(pts,w0,w1,BR); n=len(L)
    s.poly([(a[0]+(b[0]-a[0])*.5*min(1,i/9),a[1]+(b[1]-a[1])*.5*min(1,i/9)) for i,(a,b) in enumerate(zip(L,Rr))]+L[::-1],mix(BR,BRD,.45))
    for i in range(4,n-3,3): s.line(L[i][0]*.9+Rr[i][0]*.1,L[i][1]*.9+Rr[i][1]*.1,L[i][0]*.42+Rr[i][0]*.58,L[i][1]*.42+Rr[i][1]*.58,BRD,2.6*k)
    x,y=pts[-1]; s.circle(x,y,w1*.62,'#6b2c3a'); s.circle(x-w1*.18,y-w1*.2,w1*.17,'#ffb3b0')
def shrew(x,y,k):
    """an elephant shrew seen from the side, looking left"""
    with s.at(x,y,k):
        L,Rr=taper([(96,66),(170,58),(196,104),(168,142)],17,7,BRD); taper([(168,142),(156,160),(168,180),(190,170)],7,5,BRD)
        with s.at(-34,-92,1,-20): s.ellipse(0,0,25,36,BRD); s.ellipse(-3,4,15,25,'#d98a86')
        for lx,ly in ((-4,74),(66,84)): s.path(f'M{lx} {ly}Q{lx-6} 98 {lx-14} 112',stroke=BRD,sw=13); s.path(f'M{lx-12} 113h-20',stroke=BRD,sw=11)
        B='M-42 -34C-14 -78 70 -92 108 -42C136 -4 132 62 98 92C66 110 -16 108 -44 92C-70 74 -68 6 -42 -34Z'; s.path(B,BR)
        with inside(B):
            s.path('M96 -70C124 -10 96 60 20 74C-10 80 -40 76 -70 60V130H150V-70Z',mix(BR,BRD,.35)); s.path('M-80 40C-60 84 0 96 44 92C20 116 -40 118 -80 110Z',BEL); s.path('M-10 -62C16 -76 48 -76 70 -62',stroke=BRL,sw=9)
        s.path('M52 98C24 92 26 34 70 26C112 22 124 66 104 98Z',BRL); s.path('M104 98C124 66 112 22 70 26C96 34 104 66 84 98Z',BR); s.path('M96 104H34',stroke='#ffc9b0',sw=16); s.path('M96 110H34',stroke='#e8937f',sw=5)
        s.path('M-32 70Q-34 94 -40 108',stroke=BRL,sw=15); s.path('M-40 109h-22',stroke='#ffc9b0',sw=13)
        # head
        H='M-64 -76C-34 -92 4 -74 8 -36C10 -4 -12 22 -44 24C-72 24 -96 10 -108 -4C-114 -12 -112 -24 -104 -30C-96 -50 -84 -66 -64 -76Z'; s.path(H,BR)
        with inside(H): s.path('M-120 -2C-94 12 -62 10 -26 -10C-34 22 -76 40 -120 30Z',BEL); s.path('M-70 -70C-50 -80 -28 -76 -14 -64',stroke=BRL,sw=8)
        nose([(-94,-16),(-132,-28),(-168,-10),(-196,-40)],38,15)
        with s.at(-6,-88,1,14): s.ellipse(0,0,30,42,BR); s.path('M4 -41A30 42 0 0 1 4 41C22 20 22 -20 4 -41Z',BRD); s.ellipse(-2,5,19,30,'#f7a5a0'); s.ellipse(3,9,12,22,'#e07f86')
        s.ellipse(-62,-30,25,27,BEL); s.ellipse(-64,-29,18,21,NIGHT); s.circle(-70,-37,7,'#ffffff'); s.circle(-57,-20,3.4,'#ffffff')
        s.path('M-84 -60q12 -10 24 -6',stroke=BRD,sw=5); s.ellipse(-40,2,12,8,'#ff9a8a',opacity=.85); s.path('M-92 8Q-78 20 -62 12',stroke='#7a3428',sw=5)
        s.path('M-104 -2L-134 14M-100 4L-126 26M-96 8L-114 34',stroke='#7a3428',sw=2.8)
def mouse(x,y,k):
    """looks right, toward the bridge"""
    G,GD,GL_='#b7b5ee','#8583c8','#dcdbff'
    with s.at(x,y,k):
        s.path('M-30 66C-70 60 -84 90 -62 104C-46 114 -40 130 -56 142',stroke='#ff9db0',sw=9)
        B='M-44 88C-48 30 -20 14 6 14C34 14 52 40 48 88Z'; s.path(B,G); s.path('M22 18C40 26 52 48 48 88H20C34 62 34 40 22 18Z',GD); s.ellipse(0,66,24,28,GL_)
        s.circle(-34,-40,30,G); s.circle(-32,-38,20,'#ffa3b5'); s.circle(30,-46,28,GD); s.circle(29,-43,18,'#f58ba0')
        H='M-42 -4C-44 -42 34 -50 44 -14C50 0 66 4 70 14C70 28 46 40 16 42C-22 44 -42 26 -42 -4Z'; s.path(H,G)
        with inside(H): s.path('M80 8C50 34 0 40 -50 18V60H80Z',GD); s.path('M-28 -18C-24 -30 -10 -36 4 -36',stroke=GL_,sw=7)
        s.ellipse(0,-2,9,12,NIGHT); s.circle(-3,-6,3.6,'#ffffff'); s.ellipse(34,-4,8,11,NIGHT); s.circle(31,-8,3.2,'#ffffff'); s.circle(70,13,8.5,'#ff6f8f'); s.path('M30 26Q42 32 54 24',stroke='#4a3a7a',sw=4.5); s.ellipse(-10,18,9,6,'#ff9db0')
        s.path('M52 14L84 2M54 20L88 22M52 25L80 38',stroke='#5d4f9a',sw=2.6)
        s.path('M-2 70L46 46L54 76L2 92Z','#ffd23f'); s.path('M-2 70L46 46L48 53L0 78Z','#fff0a0'); s.circle(22,76,5,'#e8a21a'); s.circle(40,66,4,'#e8a21a')
        s.path('M-34 62Q-24 82 -4 80',stroke=G,sw=13); s.circle(0,80,8.5,'#ff9db0'); s.path('M46 60Q62 70 54 80',stroke=GD,sw=12); s.circle(50,80,8.5,'#ff8aa2')
def elephant(x,y,k):
    G,GD,GL_='#8ea2ee','#6476c9','#bccbff'
    with s.at(x,y,k):
        B='M-50 76C-54 40 -34 24 0 24S54 40 50 76Z'; s.path(B,GD)
        for sx in (-1,1):
            with s.at(0,0,1,0,sx>0):
                e='M-34 -44C-60 -84 -122 -66 -124 -14C-124 34 -92 56 -60 44C-46 36 -36 10 -34 -44Z'; s.path(e,G if sx<0 else mix(G,GD,.5)); s.path('M-46 -34C-66 -60 -104 -48 -106 -12C-106 22 -84 38 -62 30C-52 22 -46 0 -46 -34Z','#ffa9b8' if sx<0 else '#f28fa6')
        H='M-50 -28C-48 -72 48 -72 50 -28C54 4 46 34 28 46H-28C-46 34 -54 4 -50 -28Z'; s.path(H,G)
        with inside(H): s.path('M26 -70C54 -30 50 20 10 60H70V-70Z',GD); s.path('M-36 -34C-32 -48 -20 -56 -6 -58',stroke=GL_,sw=7)
        for sx in (-1,1): s.path(f'M{sx*22} 36Q{sx*34} 54 {sx*30} 64Q{sx*18} 58 {sx*14} 42Z','#fff6e0')
        for sx in (-1,1): s.ellipse(sx*25,-14,7.5,10.5,NIGHT); s.circle(sx*25-2.6,-18,3,'#ffffff'); s.ellipse(sx*36,8,9,6,'#ff9db0',opacity=.9)
        s.path('M-36 -34q10 -8 20 -4M16 -38q11 -3 20 5',stroke='#4a59a8',sw=5)
def trunk_of_elephant(x,y,k):
    G,GD='#8ea2ee','#6476c9'
    with s.at(x,y,k):
        L,Rr=taper([(0,6),(4,58),(0,112),(-42,92)],42,20,G); m=len(L)
        s.poly([(a[0]+(b[0]-a[0])*(1-.42*min(1,i/9)),a[1]+(b[1]-a[1])*(1-.42*min(1,i/9))) for i,(a,b) in enumerate(zip(L,Rr))]+Rr[::-1],GD)
        for i in range(6,m-2,3): s.line(L[i][0]*.86+Rr[i][0]*.14,L[i][1]*.86+Rr[i][1]*.14,L[i][0]*.34+Rr[i][0]*.66,L[i][1]*.34+Rr[i][1]*.66,'#5566b8',3)
        s.circle(-43,91,6.5,'#5566b8')
        for sx in (-1,1): s.path(f'M{sx*20} 34Q{sx*34} 56 {sx*31} 70Q{sx*17} 62 {sx*13} 42Z','#fff6e0')
def curtains(x,y,r,q,part):
    """drawn curtains in a round window, open just a crack; origin = window center"""
    qd,ql=darken(q,.26),lighten(q,.28)
    with inside(f'<circle cx="{x}" cy="{y}" r="{r}"/>'):
        if 'l' in part:
            s.path(f'M{x-r} {y-r}H{x+r*.16}C{x+r*.04} {y-r*.3} {x-r*.06} {y+r*.2} {x-r*.62} {y+r*.42}C{x-r*.40} {y+r*.62} {x-r*.32} {y+r*.9} {x-r*.30} {y+r}H{x-r}Z',q)
            for a in (.86,.60,.34): s.path(f'M{x-r*a} {y-r}C{x-r*a} {y-r*.3} {x-r*(a*.6+.40)} {y+r*.1} {x-r*(a*.3+.52)} {y+r*.38}',stroke=qd,sw=r*.055)
        if 'r' in part:
            s.path(f'M{x+r} {y-r}H{x-r*.10}C{x+r*.06} {y-r*.3} {x+r*.14} {y+r*.2} {x+r*.66} {y+r*.42}C{x+r*.44} {y+r*.62} {x+r*.36} {y+r*.9} {x+r*.34} {y+r}H{x+r}Z',qd)
            for a in (.86,.60,.34): s.path(f'M{x+r*a} {y-r}C{x+r*a} {y-r*.3} {x+r*(a*.6+.42)} {y+r*.1} {x+r*(a*.3+.56)} {y+r*.38}',stroke=darken(q,.42),sw=r*.055)
        if 't' in part: s.rect(x-r,y-r*1.02,2*r,r*.30,ql); s.rect(x-r,y-r*.76,2*r,r*.05,qd)
    if 'l' in part: s.path(f'M{x-r*.78} {y+r*.40}q{r*.16} {r*.10} {r*.30} {r*.02}',stroke='#ffd23f',sw=r*.09)
    if 'r' in part: s.path(f'M{x+r*.80} {y+r*.40}q{-r*.16} {r*.10} {-r*.30} {r*.02}',stroke='#e0a21a',sw=r*.09)

# ================================================================== the village, back to front
TR,TRL,TRD='#5e2a50','#a24d66','#3f1a44'
def wx(H): return H[0],H[1]+H[2]*.10          # center of the round window
ring=lambda H,sx: (H[0]+sx*H[2]*1.12,H[1]+H[2]*.56)
# dark houses that nobody visits
D=((1108,656,60),(1296,604,51),(1484,672,64),(1080,862,51),(1268,832,74),(1470,878,56))
DB='#6a3a7c'
def ladder(x,y0,y1,w=22):
    for sx in (-1,1): s.line(x+sx*w/2,y0,x+sx*w/2+2,y1,'#8a5a94',4.5)
    for i in range(1,int((y1-y0)/15)): s.line(x-w/2,y0+i*15,x+w/2+1,y0+i*15,'#7a4c88',5)
for a,b,g in ((0,1,14),(1,2,14),(3,4,12),(4,5,12)): br=Bridge(ring(D[a],1),ring(D[b],-1),g,False,.66); br.back(); br.front()
ladder(1092,700,806); ladder(1482,722,818)
for h in D: house_back(*h,DB,'#4a2766',lit=False); house_front(*h,lit=False,col='#56306e')
# big trunks and branches
trunk(44,128,-10,1004,TR,0,TRL,TRD); trunk(1618,120,-10,1004,TR,-6,TRL,TRD)
taper([(60,230),(130,150),(240,150),(420,104)],52,18,TR); taper([(1610,250),(1540,150),(1420,146),(1290,104)],54,16,TR)
for q in ('M22 210q10 60 0 130t4 120','M74 300q-10 40 0 90','M20 520q12 30 2 70','M84 470q-8 40 0 80','M1590 420q8 60 -2 130t4 120','M1584 700q8 40 0 90'): s.path(q,stroke=TRD,sw=7)
s.ellipse(48,404,20,30,TRD); s.ellipse(51,408,11,20,'#2a0f33'); s.path('M30 392a22 30 0 0 1 14 -18',stroke=TRL,sw=5)
d_=f'M{S[0]-178} 770C{S[0]-150} 860 {S[0]-96} 880 {S[0]-100} 1004H{S[0]+112}C{S[0]+104} 880 {S[0]+152} 860 {S[0]+182} 766L{S[0]+140} 774C{S[0]+118} 836 {S[0]+70} 852 {S[0]} 852S{S[0]-112} 838 {S[0]-136} 776Z'; s.path(d_,TR)
with inside(d_): s.path(f'M{S[0]+190} 760C{S[0]+150} 860 {S[0]+50} 870 {S[0]+66} 1010H{S[0]+130}V760Z',TRD); s.path(f'M{S[0]-168} 776C{S[0]-132} 862 {S[0]-80} 890 {S[0]-82} 1010',stroke=TRL,sw=15)

def owl(x,y,k):
    with s.at(x,y,k):
        d='M-34 -84C-40 -92 -40 -104 -36 -112C-24 -106 -12 -104 0 -104S24 -106 36 -112C40 -104 40 -92 34 -84C46 -56 44 -10 0 0C-44 -10 -46 -56 -34 -84Z'; s.path(d,'#f0a24a')
        with inside(d): s.path('M12 -116C40 -70 40 -20 6 6H60V-116Z','#c9702f'); s.ellipse(0,-26,24,32,'#ffe3b0'); s.path('M-14 -38q5 7 10 0M4 -38q5 7 10 0M-5 -24q5 7 10 0M-15 -14q5 7 10 0M5 -14q5 7 10 0',stroke='#d98a3c',sw=3.5)
        s.path('M-36 -62C-54 -44 -48 -18 -32 -10C-30 -28 -30 -46 -36 -62Z','#c9702f'); s.path('M36 -62C54 -44 48 -18 32 -10C30 -28 30 -46 36 -62Z','#9a4c2c')
        for sx in (-1,1): s.circle(sx*16,-78,17,'#ffffff'); s.circle(sx*16+4,-75,9.5,NIGHT); s.circle(sx*16+1,-79,3.2,'#ffffff')
        s.path('M-6 -68L0 -54L6 -68Z','#ff7a3d'); s.path('M-14 0v8M-7 1v8M7 1v8M14 0v8',stroke='#ff7a3d',sw=5)
owl(384,108,.86)
BMS=Bridge(ring(M,1),ring(S,-1),30); BTS=Bridge(ring(T,1),(664,470),34,k=.8); BNS=Bridge((904,470),ring(N,-1),52,k=.8); BTE=Bridge(ring(T,1),ring(E,-1),52,k=.72); BEN=Bridge(ring(E,1),ring(N,-1),26,k=.72)
for b in (BTE,BEN): b.back(); b.front()
for H,q,cp in ((E,'#ff6f86','#7a4fd6'),(T,'#ffb02e','#c93a5a'),(N,'#2fc3d8','#d9477a'),(M,'#58c96f','#6a43c8')): house_back(*H,q,cp)
for b in (BTS,BNS): b.back(); b.front()
house_back(*S,'#6f4fe0','#1fa58c')
elephant(E[0],E[1]+14,.94)
x,y=wx(T); w=T[2]*.58; curtains(x,y,w,'#d6417a','r'); taper([(x-14,y+16),(x+58,y+48),(x+130,y+6),(x+94,y-62)],26,14,BRD); taper([(x+94,y-62),(x+80,y-90),(x+52,y-82),(x+58,y-58)],14,8,BRD); taper([(x-14,y+12),(x+58,y+43),(x+126,y+5),(x+92,y-60)],15,8,BR); curtains(x,y,w,'#d6417a','lt')
x,y=wx(N); w=N[2]*.58; curtains(x,y,w,'#7a4fd6','l'); nose([(x+34,y+16),(x-44,y-6),(x-96,y+46),(x-148,y-24)],50,20); s.path(f'M{x-168} {y-48}q-10 -8 -8 -20M{x-182} {y-32}q-14 -4 -18 -14',stroke='#fff3d0',sw=5); curtains(x,y,w,'#7a4fd6','rt')
mouse(M[0]-2,M[1]+4,.94); shrew(S[0]+10,S[1]+12,1.0)
for H in (E,T,N,M,S): house_front(*H)
# the two tails hang over the edge of the deck: the part beside the body is drawn again, in front of the boards
def tail(q): taper([(96,66),(170,58),(196,104),(168,142)],17,7,q); taper([(168,142),(156,160),(168,180),(190,170)],7,5,q)
x,y,r=S; lip=f'M{f1(x-1.16*r)} {f1(y+.55*r)}A{f1(1.16*r)} {f1(.16*r)} 0 0 0 {f1(x+1.16*r)} {f1(y+.55*r)}V{f1(y+.65*r)}A{f1(1.16*r)} {f1(.16*r)} 0 0 1 {f1(x-1.16*r)} {f1(y+.65*r)}Z'
with inside(lip):                                   # its shadow falls on the boards only
    with s.at(x+17,y+15): tail(mix(WOOD,WOODD,.7))
with inside(f'<rect x="{x+146}" y="{y+60}" width="90" height="140"/>'):
    with s.at(x+10,y+12): tail(BRD)
with inside(f'<rect x="{M[0]-90}" y="{M[1]+50}" width="{90-48}" height="100"/>'):
    with s.at(M[0]-2,M[1]+4,.94): s.path('M-30 66C-70 60 -84 90 -62 104C-46 114 -40 130 -56 142',stroke='#ff9db0',sw=9)
trunk_of_elephant(E[0],E[1]+14,.94)
BMS.back()

# ------------------------------------------------------------------ Chip on the first bridge, with a lantern and the photo
CX,CY,CS=386,590,190; K=CS/200
def lantern(x,y,k):
    """hangs from x,y"""
    with s.at(x,y,k):
        s.path('M-16 22A16 18 0 0 1 16 22',stroke='#6b3350',sw=6); s.path('M-26 30H26L18 18H-18Z','#6b3350'); s.rect(-23,30,46,56,'#fff3b0',r=6); s.path('M0 42C13 58 15 66 9 75Q0 82 -9 75C-15 66 -10 58 0 42Z','#ff9d2e'); s.path('M0 56C6 64 7 70 4 75Q0 78 -4 75C-7 70 -4 64 0 56Z','#fffbe0'); s.path('M-23 30V86M23 30V86',stroke='#6b3350',sw=6); s.rect(-29,84,58,12,'#6b3350',r=5); s.rect(-29,84,58,4,'#a24d66',r=2)
def snapshot(x,y,k,rot):
    """the photo: a small brown animal, half hidden in the grass"""
    with s.at(x,y,k,rot):
        s.rect(-62+6,-54+9,124,112,SH,r=8,opacity=.35); s.rect(-62,-54,124,112,'#ffffff',r=8); cp=s.clip('<rect x="-53" y="-45" width="106" height="84" rx="4"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(-53,-45,106,84,'#8fdcf5'); s.path('M-60 6Q-20 -10 20 4T60 0V50H-60Z','#8ed96f')
        s.path('M22 14C48 10 52 -10 36 -26',stroke=BRD,sw=6); s.ellipse(8,16,27,24,BR); s.ellipse(-14,2,17,15,BR); s.circle(-6,-15,9,BRD); s.circle(-6,-14,5.5,'#f7a5a0'); s.path('M-26 4Q-38 0 -48 -8',stroke=BR,sw=8); s.circle(-49,-9,4.5,'#6b2c3a'); s.circle(-17,-1,3.6,NIGHT)
        s.path('M-60 40L-46 14L-40 30L-28 8L-22 28L-8 12L-4 30L10 10L14 30L28 14L32 32L46 16L60 40V60H-60Z','#37a14e'); s.path('M-60 44L-34 24L-28 36L-14 22L-6 38L6 24L18 38L34 26L44 40L60 30V60H-60Z','#5fc65f'); s.raw('</g>')
PX,PY=212,545
hl,hr=(PX+50,PY+44),(CX+134*K,CY-10*K)
s.circle(hr[0],hr[1]+46,104,glow('#fff0a0',.95,.5))
s.arm(CX-90*K,CY+14*K,CX-134*K,CY+74*K,*hl,CS); s.arm(CX+90*K,CY+18*K,CX+150*K,CY+44*K,*hr,CS)
s.chip(CX,CY,CS,pose='run',mood='joy',color=CYAN,shoes=YEL,hat='explorer',shadow=False,arms=False,look=(4,1))
lantern(hr[0],hr[1]-4,.86); s.glove(*hr,CS)
snapshot(PX,PY,1.02,-7); s.glove(*hl,CS)
BMS.front(skip=(425,480))

for x,y,z in ((1190,520,3.4),(1405,560,3.6),(1010,760,3.8),(1180,760,3.2),(1370,930,3.6),(1382,756,3.4),(1190,944,3.4),(520,930,3.6),(256,930,3.4),(620,140,3.4),(700,196,3),(540,60,3),(760,60,3.4),(1240,60,3.2)): s.circle(x,y,z*3.4,GL); s.circle(x,y,z,'#fffbd0')
# ------------------------------------------------------------------ signs
sign(T[0]-4,T[1]+150,'Tail',42,top=T[1]+T[2]*.70); sign(N[0]+4,N[1]+162,'Long nose',42,top=N[1]+N[2]*.70); sign(M[0]+8,M[1]+168,'Mouse',42,top=M[1]+M[2]*.70)
sign(E[0]+12,E[1]+190,'Elephant',42,top=E[1]+E[2]*.72,lamps=(2,3)); sign(S[0],S[1]+286,'Elephant shrew',56,top=S[1]+S[2]*.72,lamps=(3,3),fill='#ffe14d')
sign(388,884,'looks like',38,top=784,fill='#c8f3ee')

# ------------------------------------------------------------------ leaves in front
clump(40,20,380,190,1,LEAF); clump(222,-26,260,120,2,LEAF); clump(640,-34,260,110,3,LEAF); clump(1210,-24,320,130,4,LEAF); clump(1530,24,360,210,5,LEAF)
clump(1530,1010,330,150,6,LEAF3); clump(1230,1030,360,120,7,LEAF); clump(0,1036,250,120,8,LEAF3); clump(330,1034,420,110,9,LEAF); clump(960,1040,360,100,10,LEAF3)
s.save('/home/user/sky-book/art/utah-marino-2.svg')
