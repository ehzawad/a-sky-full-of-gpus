import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# The domino night. Four giant dominoes stand in an old town square: the picks, what you notice, how you feel, what you do.
# Chip shoves the first one and the push runs left to right. The gold domino, the one most studies had left out, passes it on.
# The slabs are real 3D boxes seen in perspective; every lean angle is solved so that each slab really touches the next one.
s=Scene('clemson-knijnenburg-1','plum-night',title='The missing domino',
  desc='In an old town square at night, Chip shoves the first of four giant dominoes. The purple one with a play button tips onto a glowing gold one with a wide open eye, which tips onto a pink one with a smiling heart, which reaches a teal one with a pointing hand, while a crowd cheers.')
c=s.c; R=random.Random(11); INK=c.ink; cos,sin,rad=math.cos,math.sin,math.radians
PURPLE,GOLD,PINK,TEAL='#8a4bea','#ffd447','#f4559f','#17a7ad'
AQUA,ORANGE=c.b,c.a

# ================================================================== helpers
def smooth(P,closed=False,k=1.0):
    """a smooth path through points (Catmull-Rom turned into Bezier curves)"""
    n=len(P); g=(lambda i:P[i%n]) if closed else (lambda i:P[max(0,min(n-1,i))]); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        d+=f'C{f1(p1[0]+(p2[0]-p0[0])*k/6)} {f1(p1[1]+(p2[1]-p0[1])*k/6)} {f1(p2[0]-(p3[0]-p1[0])*k/6)} {f1(p2[1]-(p3[1]-p1[1])*k/6)} {f1(p2[0])} {f1(p2[1])}'
    return d+('Z' if closed else '')
def fade(*stops,cx=.5,cy=.5,r=.5):
    """radial gradient from (offset, colour, opacity) stops"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">'+''.join(f'<stop offset="{o}" stop-color="{q}" stop-opacity="{a}"/>' for o,q,a in stops)+'</radialGradient>'); return f'url(#{i})'
def lgrad(*stops,x1=0,y1=0,x2=0,y2=1):
    i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'+''.join(f'<stop offset="{o}" stop-color="{q}" stop-opacity="{a}"/>' for o,q,a in stops)+'</linearGradient>'); return f'url(#{i})'
@contextlib.contextmanager
def clipped(shape):
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def spark(x,y,z,col,op=None,e=.26):
    q=z*e; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+q)} {f1(y-q)}L{f1(x+z)} {f1(y)}L{f1(x+q)} {f1(y+q)}L{f1(x)} {f1(y+z)}L{f1(x-q)} {f1(y+q)}L{f1(x-z)} {f1(y)}L{f1(x-q)} {f1(y-q)}Z',col,opacity=op)
poly=lambda pts: 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+'Z'

# ================================================================== the camera (no tilt, so upright things stay upright) and the slabs
CX,HY,F,EYE=800,570,1500,262
def P3(x,y,z): k=F/(F+z); return CX+(x-CX)*k, HY+(EYE-y)*k
class Slab:
    """a domino standing at (x,z); phi = direction in which it falls (0 = right, 90 = away from us)"""
    H,W,T=620,304,86
    def __init__(o,x,z,phi,col): o.x,o.z,o.phi,o.col,o.a=x,z,rad(phi),col,0
    def at(o,u,v,t=0,a=None):
        """u across (-.5 far left edge to .5 near right edge), v up 0..1, t 0 = the face we see, 1 = the far face"""
        a=o.a if a is None else a; cf,sf,ca,sa=cos(o.phi),sin(o.phi),cos(a),sin(a); d0,y0=(t-1)*o.T,v*o.H; d=o.T/2+d0*ca+y0*sa; w=u*o.W
        return o.x+d*cf+w*sf, -d0*sa+y0*ca, o.z+d*sf-w*cf
    def px(o,u,v,t=0,a=None): return P3(*o.at(u,v,t,a))
    def hits(o,B):
        cf,sf,ca,sa=cos(B.phi),sin(B.phi),cos(B.a),sin(B.a); O=B.at(0,0); n=(-ca*cf,sa,-ca*sf)
        for k in range(41):
            q=o.at(-.5+k/40,1,1); D=[a-b for a,b in zip(q,O)]; u=(D[0]*sf-D[2]*cf)/B.W; v=(D[0]*sa*cf+D[1]*ca+D[2]*sa*sf)/B.H
            if abs(u)<=.5 and 0<=v<=1 and sum(a*b for a,b in zip(D,n))<=0: return True
        return False
    def fall_on(o,B):
        o.a=0
        while o.a<1.4 and not o.hits(B): o.a+=rad(.1)
    def mat(o,u,v,du=.2,dv=.12):
        """affine map of a patch of the face around (u,v): local units = canvas units on the slab, y down"""
        (x0,y0),(x1,y1),(x2,y2),(x3,y3)=o.px(u-du,v),o.px(u+du,v),o.px(u,v+dv),o.px(u,v-dv); a,b,c_,d=(x1-x0)/(2*du*o.W),(y1-y0)/(2*du*o.W),(x3-x2)/(2*dv*o.H),(y3-y2)/(2*dv*o.H); e,f=o.px(u,v)
        return f'matrix({a:.4f} {b:.4f} {c_:.4f} {d:.4f} {e:.1f} {f:.1f})'
    def outline(o,inset=0,r=36,n=12):
        """rounded outline of the face as (u,v) points"""
        w,h=o.W/2-inset,o.H; r=max(4,r-inset*.7); P=[]
        for x,y,a0 in ((w-r,inset+r,-90),(w-r,h-inset-r,0),(-w+r,h-inset-r,90),(-w+r,inset+r,180)):
            for i in range(n+1): a=rad(a0+90*i/n); P.append(((x+r*cos(a))/o.W,(y+r*sin(a))/o.H))
        return P
    @contextlib.contextmanager
    def on(o,u,v): s.raw(f'<g transform="{o.mat(u,v)}">'); yield; s.raw('</g>')
D=[Slab(478,-6,54,PURPLE),Slab(782,-62,58,GOLD),Slab(1096,-24,59,PINK),Slab(1396,60,53,TEAL)]
D[3].a=rad(2)
for i in (2,1,0): D[i].fall_on(D[i+1])
print('lean angles',[round(math.degrees(q.a),1) for q in D])

# ================================================================== sky
s.rect(-2,-2,1604,1004,lgrad((0,'#160a42',1),(.14,'#2c1474',1),(.34,'#6330b4',1),(.55,'#c560cc',1),(.7,'#ff9ec6',1)))
GX,GY=805,460                                         # the heart of the golden light
for _ in range(90):
    x,y=R.uniform(0,1600),R.uniform(4,330)*R.uniform(.3,1); s.circle(x,y,R.uniform(1.2,3),R.choice(['#ffffff','#ffe9a8','#ffc4ec']),opacity=round(R.uniform(.45,.95),2))
for x,y,z in ((58,46,11),(330,38,9),(520,150,10),(690,56,12),(905,34,9),(1190,40,11),(1570,38,10)): spark(x,y,z,'#fff3c4')
MX,MY=404,150
i=s._id('s'); s.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{GX}" cy="{GY}" r="900"><stop offset="0" stop-color="#fff2a0"/><stop offset=".34" stop-color="#ffc05e" stop-opacity=".95"/><stop offset=".6" stop-color="#ff7fb0" stop-opacity=".62"/><stop offset="1" stop-color="#b45cff" stop-opacity=".10"/></radialGradient>')
s.ellipse(GX,GY,900,660,fade((0,'#ffd98a',.95),(.36,'#ff9a86',.6),(.7,'#e060c8',.3),(1,'#b45cff',0)))
d=''
for k in range(16):
    a=rad(-184+k*12.6); b=a+rad(6.1); d+=f'M{GX} {GY}L{f1(GX+1100*cos(a))} {f1(GY+1100*sin(a))}L{f1(GX+1100*cos(b))} {f1(GY+1100*sin(b))}Z'
s.path(d,f'url(#{i})')
s.circle(MX,MY,104,'#ffd9f2',opacity=.12); s.circle(MX,MY,80,'#ffd9f2',opacity=.16); s.moon(MX,MY,56,'#fff3cf')

# ================================================================== the old houses round the square
BASE=P3(0,0,1700)[1]
LIT,LIT2,DARKW='#ffd46a','#fff0b4','#2c1767'
def win(x,y,w,h,lit,trim,who=None):
    s.rect(x-w/2-4,y-4,w+8,h+8,trim,r=3); s.rect(x-w/2,y,w,h,LIT if lit else DARKW)
    if lit: s.rect(x-w/2,y,w,h*.4,LIT2)
    if who: s.circle(x-w*.02,y+h*.5,w*.23,who); s.path(f'M{f1(x-w*.42)} {f1(y+h)}Q{f1(x-w*.36)} {f1(y+h*.7)} {f1(x)} {f1(y+h*.7)}T{f1(x+w*.42)} {f1(y+h)}Z',who)
    else: s.rect(x-1.8,y,3.6,h,trim)
    if not who: s.rect(x-w/2,y+h*.38,w,3.6,trim)
    s.rect(x-w/2-7,y+h+3,w+14,6,lighten(trim,.3),r=2)
def house(x0,x1,top,col,kind,cols=3,seed=0,door=None):
    """an old Dutch house front; its gable gives it its character"""
    r=random.Random(seed); w=x1-x0; m=(x0+x1)/2; trim=mix(col,'#f0c8ff',.4); dk=darken(col,.3); H=BASE-top; g=min(H*.36,w*.92); y1=top+g
    if kind=='step':
        n=4; P=[(x0,y1)]; u=(w/2-w*.12)/n; q=(g-16)/n
        for i in range(n): P+=[(x0+i*u,y1-(i+1)*q),(x0+(i+1)*u,y1-(i+1)*q)]
        P+=[(m-w*.12,top)]; P+=[(2*m-a,b) for a,b in P[::-1]]; d='M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in P)
    elif kind=='bell': d=f'M{f1(x0)} {f1(y1)}C{f1(x0+w*.02)} {f1(y1-g*.36)} {f1(x0+w*.24)} {f1(y1-g*.34)} {f1(x0+w*.25)} {f1(y1-g*.64)}C{f1(x0+w*.26)} {f1(top+g*.06)} {f1(m-w*.14)} {f1(top)} {f1(m)} {f1(top)}C{f1(m+w*.14)} {f1(top)} {f1(x1-w*.26)} {f1(top+g*.06)} {f1(x1-w*.25)} {f1(y1-g*.64)}C{f1(x1-w*.24)} {f1(y1-g*.34)} {f1(x1-w*.02)} {f1(y1-g*.36)} {f1(x1)} {f1(y1)}'
    elif kind=='neck': d=f'M{f1(x0)} {f1(y1)}C{f1(x0+w*.16)} {f1(y1-g*.06)} {f1(x0+w*.24)} {f1(y1-g*.2)} {f1(x0+w*.26)} {f1(y1-g*.42)}V{f1(top+g*.2)}L{f1(m)} {f1(top)}L{f1(x1-w*.26)} {f1(top+g*.2)}V{f1(y1-g*.42)}C{f1(x1-w*.24)} {f1(y1-g*.2)} {f1(x1-w*.16)} {f1(y1-g*.06)} {f1(x1)} {f1(y1)}'
    else: d=f'M{f1(x0)} {f1(y1)}L{f1(m-w*.13)} {f1(top+18)}V{f1(top)}H{f1(m+w*.13)}V{f1(top+18)}L{f1(x1)} {f1(y1)}'
    shape=d+f'V{f1(BASE+4)}H{f1(x0)}Z'; s.path(shape,col)
    with clipped(shape): s.rect(x1-w*.16,top,w*.2,H+8,dk,opacity=.55)
    s.path(d,stroke=trim,sw=8); s.rect(x0,y1-3,w,8,trim)
    n=max(2,int((BASE-y1)/92)); fh=(BASE-y1-10)/n
    win(m,top+g*(.5 if kind!='neck' else .46),w*.15,g*.26,r.random()<.7,trim)
    for j in range(n):
        for i in range(cols):
            x=x0+w*(i+.5)/cols
            if j==n-1 and door is not None and i==door:
                s.path(f'M{f1(x-17)} {f1(BASE+2)}V{f1(BASE-46)}a17 17 0 0 1 34 0V{f1(BASE+2)}Z',trim); s.path(f'M{f1(x-12)} {f1(BASE+2)}V{f1(BASE-46)}a12 12 0 0 1 24 0V{f1(BASE+2)}Z',LIT); continue
            on=r.random()<.62; who=mix(col,NIGHT,.55) if r.random()<.22 else None; win(x,y1+18+j*fh,w/cols*.46,fh*.56,on or bool(who),trim,who=who)      # where somebody looks out, the light is on
def tower(m):
    """the town hall tower with its clock"""
    st,dk,tr='#9a4fb4','#6d3192','#f0c9f5'; cop,copd='#36c0b6','#1f8d92'
    s.rect(m-58,236,116,BASE-232,st); s.rect(m+26,236,32,BASE-232,dk)
    for y,h in ((236,10),(330,8),(462,8)): s.rect(m-66,y,132,h,tr,r=3)
    s.rect(m-50,150,100,88,st); s.rect(m+22,150,28,88,dk); s.rect(m-58,142,116,10,tr,r=3)
    s.circle(m,194,37,'#5a2585'); s.circle(m,194,33,'#fff3cf'); s.circle(m,194,33,'none',stroke='#ffd447',sw=5)
    for a in range(0,360,30): s.line(m+25*sin(rad(a)),194-25*cos(rad(a)),m+(28 if a%90 else 29)*sin(rad(a)),194-(28 if a%90 else 29)*cos(rad(a)),'#5a2585',3.4)
    s.line(m,194,m-12,180,'#5a2585',5.5); s.line(m,194,m+3,171,'#5a2585',4.5); s.circle(m,194,4,'#5a2585')
    s.path(f'M{m-44} 142V112a14 14 0 0 1 14 -14H{m+30}a14 14 0 0 1 14 14V142Z',st)
    for x in (m-22,m+22): s.path(f'M{x-11} 142V121a11 11 0 0 1 22 0V142Z','#ffd97e')
    s.path(f'M{m-54} 100C{m-50} 84 {m-34} 84 {m-32} 70C{m-34} 52 {m-14} 48 {m-8} 34H{m+8}C{m+14} 48 {m+34} 52 {m+32} 70C{m+34} 84 {m+50} 84 {m+54} 100Z',cop)
    s.path(f'M{m+8} 34C{m+14} 48 {m+34} 52 {m+32} 70C{m+34} 84 {m+50} 84 {m+54} 100H{m+16}C{m+18} 80 {m+16} 60 {m+2} 34Z',copd); s.path(f'M{m-26} 74C{m-28} 60 {m-16} 56 {m-10} 46',stroke='#9af0e4',sw=5)
    s.line(m,34,m,8,'#ffd447',5); s.circle(m,20,7,'#ffd447')
    for y in (262,352): win(m-24,y,24,44,y==262,tr); win(m+16,y,24,44,y!=262,tr)
house(-34,96,312,'#7a3fa6','bell',2,3)
house(250,398,300,'#a83f86','step',3,8); house(398,560,236,'#5c39b0','neck',3,12,door=0); house(560,712,196,'#a8437c','spout',3,2)
house(712,884,150,'#7f46bb','step',3,5); house(884,1040,176,'#b04a86','bell',3,6); house(1040,1204,120,'#6a3db4','neck',3,7); house(1204,1376,140,'#a4407f','step',3,9); house(1376,1532,98,'#7443b6','bell',3,14); house(1532,1684,128,'#b04c88','spout',3,21)
tower(172)

# ================================================================== golden light on the fronts nearest to the gold domino
with clipped(f'<rect x="0" y="0" width="1600" height="{f1(BASE)}"/>'): s.ellipse(GX+10,GY-30,430,330,fade((0,'#ffe08a',.8),(.5,'#ffa45c',.36),(1,'#ff7f9a',0)))

# ================================================================== the square: rings of paving stones, lit by the gold domino
s.rect(-2,BASE-4,1604,300,lgrad((0,'#a557cf',1),(.4,'#7a3bb8',1),(1,'#5a2a9a',1)))
C0=(790,0); RR=[0,150,290,430,580,750,950,1190,1480,1850,2350,3000]
def ring_pt(r,a): x,z=C0[0]+r*cos(a),C0[1]+r*sin(a); return P3(x,0,max(z,-640))
d1=d2=''
for j,(r0,r1) in enumerate(zip(RR,RR[1:])):
    n=24
    for i in range(n):
        if (i+j)%2: continue
        a0,a1=2*math.pi*i/n,2*math.pi*(i+1)/n; pts=[ring_pt(r0,a0+(a1-a0)*t/4) for t in range(5)]+[ring_pt(r1,a1+(a0-a1)*t/4) for t in range(5)]
        if min(p[1] for p in pts)>1000 or max(p[0] for p in pts)<0 or min(p[0] for p in pts)>1600: continue
        d1+=poly(pts)
s.path(d1,'#4a1f90',opacity=.34)
d=''
for r in RR[1:9]: d+='M'+'L'.join('%s %s'%tuple(f1(v) for v in ring_pt(r,2*math.pi*t/144)) for t in range(145))
s.path(d,stroke='#c78bea',sw=3,opacity=.55)
s.ellipse(GX+10,830,820,215,fade((0,'#ffe58e',.95),(.35,'#ffc56a',.66),(.7,'#ff9a9a',.2),(1,'#ff9a9a',0)))

# ================================================================== shadows of the slabs (light from the upper left)
def hull(P):
    P=sorted(set(P)); L=[]; U=[]
    for q,A in ((P,L),(P[::-1],U)):
        for p in q:
            while len(A)>1 and (A[-1][0]-A[-2][0])*(p[1]-A[-2][1])-(A[-1][1]-A[-2][1])*(p[0]-A[-2][0])<=0: A.pop()
            A.append(p)
    return L[:-1]+U[:-1]
def shadow(o,k=.30,kz=-.16):
    P=[]
    for u in (-.44,.44):
        for v in (0,.34):
            for t in (0,1): x,y,z=o.at(u,v,t); P.append(P3(x+k*y,0,z+kz*y))
    s.path(poly(hull(P)),'#3a1478',stroke='#3a1478',sw=16,opacity=.5)
for o in D: shadow(o)

# ================================================================== the dominoes
def slab(o,top,face,side,edge):
    P=o.outline(); n=len(P); scr=[(o.px(u,v,0),o.px(u,v,1)) for u,v in P]; bins={}
    for i in range(n):
        j=(i+1)%n; (a0,a1),(b0,b1)=scr[i],scr[j]; ex,ey=b0[0]-a0[0],b0[1]-a0[1]; dx,dy=a1[0]-a0[0],a1[1]-a0[1]
        if ex*dy-ey*dx>0:
            (u0,v0),(u1,v1)=P[i],P[j]; nx,ny=(v1-v0)*o.H,-(u1-u0)*o.W; L=math.hypot(nx,ny) or 1; up=ny/L        # direction the edge faces: 1 = up, 0 = to the side, -1 = down
            q=darken(side,.3) if up<-.5 else (side if up<.3 else (mix(side,top,.45) if up<.62 else (mix(side,top,.8) if up<.9 else top))); bins.setdefault(q,[]).append(poly([a0,b0,b1,a1]))
    for q,L in bins.items(): s.path(''.join(L),q,stroke=q,sw=1.4)
    f=poly([o.px(u,v) for u,v in P]); s.path(f,face)
    s.path(poly([o.px(u,v) for u,v in o.outline(5)]),stroke=edge,sw=5,opacity=.75)
    s.path(poly([o.px(u,v) for u,v in o.outline(20)]),stroke=mix(side,o.col,.35),sw=4,opacity=.55)
    a,b=o.px(-.4,.5),o.px(.4,.5); s.line(a[0],a[1]+3.5,b[0],b[1]+3.5,edge,4,opacity=.8); s.line(*a,*b,side,6)
    with o.on(0,.5): s.circle(3,5,17,side); s.circle(0,0,17,'#ffcf52' if o.col!=GOLD else '#fff3c0'); s.circle(-4,-5,6,'#fff6d0' if o.col!=GOLD else '#ffffff')
FACE={0:('#d9c0ff',s.grad('#a873ff','#8443e6','#6a2fcb',angle=70),'#4a1d9c','#cba6ff'),
      1:('#fffbe0',s.grad('#fff6b8','#ffdf5e','#ffbf33',angle=70),'#d98a18','#fffbe0'),
      2:('#ffd3e6',s.grad('#ff86be','#e2438f','#b32368',angle=78),'#a81f66','#ffc6e0'),
      3:('#b4f5ef',s.grad('#3ccac8','#128d99','#0a6a7a',angle=78),'#0a5f72','#a4f3ee')}
def words(o,small,big,u=0,v=.255,sb=78,ss=46,col='#ffffff',gap=62):
    with o.on(u,v): s.label(0,-gap*.52,small,size=ss,color=col,weight=700); s.label(0,gap*.5,big,size=sb,color=col,weight=800)

def icon_hand(o):
    """a pointing hand pressing: what you do"""
    with o.on(.10,.742):
        s.raw('<g transform="scale(.90)">')
        for a in (-62,-31,0,31,62): s.line(-14+56*sin(rad(a)),-62-56*cos(rad(a)),-14+80*sin(rad(a)),-62-80*cos(rad(a)),'#ffe37a',11)
        G='M-34 -58C-34 -84 6 -84 6 -58V6C14 -4 38 -4 42 12C52 2 74 6 76 24C88 18 104 26 104 44C104 78 100 98 86 128H-24C-34 104 -62 82 -80 58C-94 38 -70 20 -52 34L-34 50Z'
        with s.at(9,11): s.path(G,'#0a5f72',opacity=.55)
        s.path(G,'#ffffff')
        with clipped(G): s.path('M120 20C96 76 40 104 -40 104V140H130Z','#cfe9f2')
        s.path('M6 6V46M42 12V48M76 24V52',stroke='#7fb9c9',sw=7); s.rect(-31,112,126,25,'#0a5f72',r=11,opacity=.5); s.rect(-36,106,126,25,'#ffd447',r=11); s.path('M44 106H79a11 11 0 0 1 11 11V120a11 11 0 0 1 -11 11H34Z','#e0a21e'); s.path('M-22 -58a8 10 0 0 1 10 -9',stroke='#d7f3f5',sw=6); s.raw('</g>')
def icon_heart(o):
    with o.on(.05,.745):
        G='M0 104C-60 62 -116 20 -114 -38C-112 -88 -40 -104 0 -50C40 -104 112 -88 114 -38C116 20 60 62 0 104Z'
        with s.at(9,12): s.path(G,'#a81f66',opacity=.6)
        s.path(G,'#fff1f7')
        with clipped(G): s.path('M96 -90C116 0 60 60 -40 74L0 130L140 40V-90Z','#ffcfe3')
        s.path('M-86 -34C-86 -56 -72 -66 -56 -67',stroke='#ffffff',sw=11)
        s.path('M-50 -8q15 -20 30 0M20 -8q15 -20 30 0',stroke='#8a1652',sw=9); s.path('M-28 20H28Q24 52 0 52T-28 20Z','#8a1652'); s.path('M-14 44q14 -12 28 0q-5 8 -14 8t-14 -8Z','#ff7fae')
        s.ellipse(-62,18,14,9,'#ff9ec4'); s.ellipse(62,18,14,9,'#ff9ec4')
def icon_eye(o):
    with o.on(.045,.745):
        G='M-126 14C-92 -58 -46 -92 0 -92S92 -58 126 14C94 72 46 98 0 98S-94 72 -126 14Z'
        for a,l in ((-56,40),(-34,46),(-12,48),(12,48),(34,46),(56,40)): x,y=128*sin(rad(a))*.86,14-108*cos(rad(a))*(1.0 if abs(a)<40 else .92); s.line(x,y,x+l*sin(rad(a*1.05)),y-l*cos(rad(a*1.05)),INK,14)
        with s.at(6,10): s.path(G,'#c97a12',opacity=.5)
        s.path(G,'#ffffff')
        with clipped(G): s.path('M-130 -10C-80 -74 -40 -84 0 -84S80 -74 130 -10V-110H-130Z','#d9ccf2')
        s.circle(0,6,70,'#0d6f86'); s.circle(0,6,64,s.rgrad('#a8fff0','#3fe0d2','#12a0b4',cx=.5,cy=.5,r=.55))
        s.path(''.join(f'M{f1(44*cos(rad(a)))} {f1(6+44*sin(rad(a)))}L{f1(60*cos(rad(a)))} {f1(6+60*sin(rad(a)))}' for a in range(0,360,24)),stroke='#0f8ba0',sw=5)
        s.circle(0,6,38,INK); s.path('M-9 -10L20 6L-9 22Z','#c79bff',stroke='#c79bff',sw=6)      # the play sign of the first domino, seen in the pupil
        s.circle(-26,-24,15,'#ffffff'); s.circle(28,34,7,'#ffffff')
        s.path(G,stroke=INK,sw=13)
def icon_play(o):
    with o.on(0,.745):
        s.circle(8,11,104,'#3a1580',opacity=.6); s.circle(0,0,104,'#ffffff'); s.circle(0,0,86,'#4a1d9c'); s.path('M-60 -34a70 70 0 0 1 36 -34',stroke='#8a5be0',sw=10)
        s.path('M-28 -46L52 0L-28 46Z','#ffffff',stroke='#ffffff',sw=18)
ICON=(icon_play,icon_eye,icon_heart,icon_hand)
TXT=(('The','picks',.08,.378,'#ffffff'),('What you','notice',.02,.27,INK),('How you','feel',.05,.27,'#ffffff'),('What you','do',.125,.27,'#ffffff'))
for i in (3,2,1,0):
    o=D[i]; slab(o,*FACE[i]); ICON[i](o); a,b,u,v,q=TXT[i]; words(o,a,b,u,v,col=q)


# ================================================================== the push travels: swish lines behind the falling slabs and little knocks where they meet
def ribbon(P,w0,w1,col,op):
    """a streak that swells from w0 to w1 along points P"""
    n=len(P); L=[]; Q=[]
    for i,(x,y) in enumerate(P):
        (xa,ya),(xb,yb)=P[max(0,i-1)],P[min(n-1,i+1)]; h=math.hypot(xb-xa,yb-ya) or 1; w=(w0+(w1-w0)*i/(n-1))/2; nx,ny=-(yb-ya)/h*w,(xb-xa)/h*w; L.append((x+nx,y+ny)); Q.append((x-nx,y-ny))
    s.path(smooth(L)+smooth(Q[::-1]).replace('M','L',1)+'Z',col,opacity=op)

# ================================================================== Chip, shoving with both hands
def chip(x,y,size,rot,col,shoes,legs,band=None,look=(5,-3)):
    """Chip's body as in the kit, with free legs (hip, knee, foot, foot angle in body units) and a determined face; no arms"""
    k=size/200; dk,lt,arm=darken(col,.25),lighten(col,.3),darken(col,.12)
    with s.at(x,y,k,rot):
        for hx,kx,ky,fx,fy,fa in legs:
            s.path(f'M{hx} 92Q{kx} {ky} {fx} {fy}',stroke=arm,sw=17)
            with s.at(fx,fy,1,fa): s.path('M-20 12a24 22 0 0 1 48 0Z',shoes); s.rect(-22,9,52,8,darken(shoes,.3),r=4)
        for v in (-58,-20,20,58): s.rect(v-9,-116,18,26,'#f3d27a',r=5); s.rect(v+2,-116,7,26,'#d9a83c',r=3)
        for v in (-52,52): s.rect(-116,v-9,24,18,'#f3d27a',r=5); s.rect(92,v-9,24,18,'#d9a83c',r=5)
        if band:
            s.path('M-92 -84C-116 -104 -140 -84 -168 -104C-164 -90 -158 -84 -164 -74C-138 -62 -116 -74 -90 -72Z',darken(band,.22)); s.path('M-92 -80C-112 -70 -128 -40 -156 -44C-148 -34 -150 -26 -140 -20C-114 -24 -100 -52 -88 -68Z',band)
        s.rect(-100,-100,200,200,col,r=42)
        s.path('M100 -20V58a42 42 0 0 1 -42 42H-58a42 42 0 0 1 -38 -24C-40 92 70 84 100 -20Z',dk,opacity=.75); s.path('M-84 -50a36 36 0 0 1 34 -36',stroke=lt,sw=9)
        for sx in (-1,1):
            for j in range(3): X,Y=(-88 if sx<0 else 62),-56+j*39; s.rect(X,Y,26,32,'#2b2150',r=6); s.rect(X+4,Y+5,18,5,'#7d6fc0',r=2.5); s.rect(X+4,Y+14,18,4,'#51458c',r=2)
        s.rect(-56,-68,112,136,'#efeaff',r=22); s.path('M56 -20V46a22 22 0 0 1 -22 22H-34a22 22 0 0 1 -20 -13C-10 66 44 40 56 -20Z','#d3c8f5'); s.path('M-46 -30a16 16 0 0 1 10 -14',stroke='#ffffff',sw=7)
        if band: s.path('M-91 -84Q0 -97 91 -84L99 -62Q0 -76 -99 -62Z',band); s.path('M30 -90Q62 -88 91 -84L99 -62Q66 -68 36 -70Z',darken(band,.2)); s.ellipse(-94,-73,11,13,lighten(band,.35)); s.path('M-70 -80Q-40 -86 -10 -87',stroke=lighten(band,.55),sw=5)
        for cx in (-21,25): s.ellipse(cx+look[0],-12+look[1],11,16,NIGHT); s.circle(cx+look[0]-3.6,-18+look[1],4.3,'#ffffff')
        s.path('M-36 -39Q-25 -46 -13 -39M18 -42Q30 -50 42 -43',stroke=NIGHT,sw=6)
        s.path('M-20 20Q4 27 28 12Q30 44 6 46Q-16 46 -20 20Z','#7a1f4a'); s.path('M-15 22Q6 28 26 15L26 21Q6 34 -13 28Z','#ffffff'); s.path('M-6 42Q4 32 17 40Q10 46 4 46Q-2 46 -6 42Z','#ff8fa8')
        s.ellipse(-40,12,9,6,'#ff9fb8',opacity=.85); s.ellipse(46,8,9,6,'#ff9fb8',opacity=.85)
def palm(x,y,ang,k,flip=1):
    """a white glove pressed flat against something: fingers point along ang"""
    with s.at(x,y,k,ang):
        for q,g in (('#3a1580',2.4),('#ffffff',0)):
            for dy,l in ((-15,25),(-5,32),(5.5,31),(15.5,23)): s.rect(2-g,dy-5.6-g,l+2*g,11.2+2*g,q,r=5.6+g)
            s.raw(f'<g transform="rotate({52*flip} -4 {16*flip})">'); s.rect(-6-g,16*flip-6-g,27+2*g,12+2*g,q,r=6+g); s.raw('</g>'); s.ellipse(-2,0,19+g,21+g,q)
        s.path('M9 -10H22M9 .3H27M9 10.5H24',stroke='#c9c0ea',sw=2.4); s.path('M-17 9a19 21 0 0 0 14 11',stroke='#d9d3ee',sw=4.5)
KX,KY,KS,LEAN=212,662,200,15
def body(lx,ly): a=rad(LEAN); return KX+KS/200*(lx*cos(a)-ly*sin(a)),KY+KS/200*(lx*sin(a)+ly*cos(a))
H1,H2=D[0].px(-.22,.18),D[0].px(-.27,.06)
s.ellipse(KX-6,841,150,16,'#3a1478',opacity=.5)
sh=body(96,14); s.arm(*sh,(sh[0]+H1[0])/2,sh[1]-22,H1[0]-12,H1[1]+4,KS,ORANGE)
palm(H1[0],H1[1],-76,1.18,-1)
chip(KX,KY,KS,LEAN,ORANGE,AQUA,[(-38,-52,118,-72,178,8),(38,62,120,40,160,-15)],band=AQUA)
sh=body(94,44); s.arm(*sh,(sh[0]+H2[0])/2-4,sh[1]+30,H2[0]-14,H2[1]+6,KS,ORANGE)
palm(H2[0],H2[1],-74,1.22,1)

# sweat flies off
for x,y,r,k in ((130,510,-34,.95),(170,484,-16,1.15),(220,490,4,.85)):
    with s.at(x,y,k,r): s.path('M0 -17C9 -4 11 2 11 7a11 11 0 0 1 -22 0C-11 2 -9 -4 0 -17Z','#bff4ff'); s.path('M-5 6a6 6 0 0 0 5 6',stroke='#ffffff',sw=3)

# ================================================================== swishes and knocks
for j,(v,fr) in enumerate(((.985,-.12),(.86,.10),(.73,.02),(.60,.26))): ribbon([D[0].px(-.5,v,0,D[0].a*(fr+(.84-fr)*i/11)) for i in range(12)],1.2,(11,8,9,7)[j],'#fff2d8',.9)
for i,ang in ((0,-78),(1,-74),(2,-70)):
    x,y=D[i].px(.5,1,.6); y-=4
    for da,l in ((-44,20),(-14,28),(16,28),(46,20)): a=rad(ang+da); s.line(x+24*cos(a),y+24*sin(a),x+(24+l)*cos(a),y+(24+l)*sin(a),'#fff6cf',8)

for x,y,z in ((1006,262,22),(663,752,17),(914,784,13)): spark(x,y,z*1.35,'#ff9a2e',.55,.24); spark(x,y,z,'#ffffff',None,.22)      # the gold one sparkles

# ================================================================== the cat on the last domino sees it coming
def cat(x,y,k):
    with s.at(x,y,k):
        W,G,O='#fff4e8','#dcc3e6','#ff9a4a'
        s.path('M58 -30C92 -44 104 -92 84 -132',stroke=G,sw=34); s.path('M58 -30C90 -44 100 -92 82 -130',stroke=W,sw=25); s.path('M95 -84C97 -100 92 -116 83 -131',stroke=O,sw=25)
        s.path('M52 -6C60 -30 60 -60 44 -70L72 -40C80 -24 76 -8 72 0H50Z',G)
        B='M-52 0C-56 -30 -56 -60 -40 -84C-14 -108 40 -96 62 -62C76 -38 72 -14 68 0H44C44 -16 38 -28 26 -32C6 -34 -10 -32 -20 -26C-24 -16 -26 -8 -28 0Z'
        s.path(B,W)
        with clipped(B): s.path('M2 -104C24 -84 34 -66 60 -64L80 -90L30 -120Z',O); s.path('M76 -60C60 -30 20 -34 -20 -22L-20 10H90Z',G,opacity=.8)
        for q in (-41,56): s.ellipse(q,-1,15,7,W)
        H='M-98 -92C-98 -126 -72 -140 -50 -140S-4 -126 -4 -92C-4 -66 -24 -54 -50 -54S-98 -66 -98 -92Z'
        for d_,q in (('M-94 -112L-96 -162L-58 -136Z',W),('M-42 -136L-6 -162L-8 -110Z',O)): s.path(d_,q,stroke=q,sw=5)
        s.path('M-88 -122L-89 -148L-68 -134ZM-32 -134L-13 -148L-14 -120Z','#ff9ec4')
        s.path(H,W)
        with clipped(H): s.path('M-40 -142C-42 -118 -24 -108 2 -112V-150H-40Z',O); s.path('M2 -112C0 -70 -40 -58 -90 -62V-50H10Z',G,opacity=.8)
        for ex in (-72,-34): s.circle(ex,-98,15,'#ffffff',stroke=INK,sw=4); s.circle(ex-5,-94,7.5,INK); s.circle(ex-7.5,-97,2.6,'#ffffff')
        s.path('M-59 -80h10l-5 6Z','#e8508c'); s.ellipse(-55,-66,6,6.5,'#7a1f4a')
        s.path('M-100 -84L-122 -90M-100 -76L-122 -72M-6 -78L16 -84M-6 -72L16 -68',stroke='#ffffff',sw=3.5)
tx,ty=D[3].px(-.02,1.0,.5)
cat(tx+40,ty-3,.72)

# ================================================================== strings of lights overhead
def lights(x0,y0,x1,y1,sag,n,seed,r=13):
    f=lambda u:(x0+(x1-x0)*u,y0+(y1-y0)*u+sag*4*u*(1-u)); s.path('M'+'L'.join('%s %s'%tuple(f1(v) for v in f(i/30)) for i in range(31)),stroke='#14093a',sw=5)
    for i in range(n):
        x,y=f((i+.5)/n); q=['#ffd447','#4fe0d2','#ff6fae','#ffffff','#ff9a4a'][(i+seed)%5]
        s.circle(x,y+22,r*2,q,opacity=.24); s.rect(x-7,y-2,14,13,'#14093a',r=3); s.ellipse(x,y+24,r,r*1.22,q); s.ellipse(x-r*.35,y+19,r*.26,r*.42,'#ffffff',opacity=.9)
lights(-30,14,706,-22,58,9,0); lights(690,-24,1640,0,62,11,3)

# ================================================================== the crowd, seen from behind and lit from the front
def fan(x,y,k,skin,hair,top,style='short',arms='',deco='#ffd447',tilt=0):
    """x,y = centre of the head. arms: letters l, r (open hand up), p (phone in the right hand)"""
    lx,ly=GX-x,GY+160-y; L=math.hypot(lx,ly); ox,oy=-6*lx/L,-6*ly/L; RIM='#ffe9a0'
    skin,hair,top=mix(skin,'#5a1f6e',.16),mix(hair,'#2a0f5e',.12),mix(top,'#4a1f8e',.12)
    def lit(d_,col,sh=None):
        s.path(d_,RIM)
        with clipped(d_):
            with s.at(ox,oy): s.path(d_,col)
            if sh: s.path(sh,darken(col,.26),opacity=.8)
    def up(sx,item=None):
        ex,ey,hx,hy=sx*138,30,sx*(112 if not item else 96),-66
        s.path(f'M{sx*80} 104Q{ex} 88 {ex-sx*4} {ey}',stroke=RIM,sw=38); s.path(f'M{sx*80+ox*.5} {104+oy*.5}Q{ex+ox*.5} {88+oy*.5} {ex-sx*4+ox*.5} {ey+oy*.5}',stroke=top,sw=34)
        s.path(f'M{ex-sx*4} {ey+4}L{hx} {hy}',stroke=RIM,sw=25); s.path(f'M{ex-sx*4+ox*.5} {ey+4}L{hx+ox*.5} {hy}',stroke=skin,sw=22)
        if item=='phone':
            with s.at(hx-sx*2,hy-30,1,-6*sx):
                s.rect(-42,-65,84,130,RIM,r=14); s.rect(-39,-62,78,124,'#14093a',r=12); s.rect(-32,-54,64,108,s.grad('#6a30ad','#ff9a5c'),r=6)
                s.path('M-15 34L-3 -38Q-2 -43 3 -43L20 -46Q25 -46 24 -41L12 32Q11 37 6 37L-11 39Q-16 39 -15 34Z',GOLD); s.path('M24 -41L31 -38L19 34L6 37Q11 37 12 32Z','#d98a18'); s.ellipse(8,-17,9,7.5,'#ffffff'); s.circle(8.5,-17,4.4,INK); s.line(-7,2,17,-1,'#d98a18',2.5)
                for q in (-20,2,24): s.line(-46,q,-33,q-1,skin,14)
                s.path('M46 34L38 6',stroke=RIM,sw=18); s.path('M46 36L38 8',stroke=skin,sw=15)
        else:
            with s.at(hx,hy-6,1,sx*9):
                F=((-27,35),(-9,43),(9,43),(27,36)); th=-sx
                for q,w,o_ in ((RIM,13,0),(skin,10,1)):
                    for a,l in F: x0_,y0_=a*.36,-8; s.line(x0_+ox*.35*o_,y0_,x0_+l*sin(rad(a*.8))+ox*.35*o_,-l*cos(rad(a*.8))+1.6*o_,q,w)
                    s.path(f'M{th*6+ox*.35*o_} 8Q{th*22+ox*.35*o_} 4 {th*31+ox*.35*o_} {-13+1.6*o_}',stroke=q,sw=w)
                s.rect(-16,-15,32,34,skin,r=13)
    with s.at(x,y,k):
        for ch in arms: up(-1 if ch=='l' else 1,'phone' if ch=='p' else None)
        lit('M-116 240C-122 122 -100 74 -36 58H36C100 74 122 122 116 240Z',top,'M40 58C80 98 90 160 80 240H140V40Z')
        s.path('M-22 30H22V60Q0 78 -22 60Z',darken(skin,.22))
        with s.at(0,0,1,tilt):
            if style=='pony': lit('M-6 -46C30 -66 62 -40 66 6C68 40 60 62 72 84C40 78 24 40 26 0Z',hair)
            if style=='puffs':
                for sx in (-1,1): lit(f'M{sx*56-34} -44a34 34 0 1 0 68 0a34 34 0 1 0 -68 0Z',hair); s.circle(sx*42,-34,9,deco)
            if style=='bun': lit('M-26 -66a26 25 0 1 0 52 0a26 25 0 1 0 -52 0Z',hair); s.path('M-22 -48Q0 -40 22 -48',stroke=deco,sw=9)
            if style!='afro': s.circle(-49,8,11,skin); s.circle(49,8,11,skin)
            s.path('M-44 0C-44 38 -26 52 0 52S44 38 44 0Z',darken(skin,.16))
            if style=='afro': lit('M-66 -8C-80 -40 -52 -80 -20 -76C10 -92 60 -74 66 -34C82 -10 68 34 40 36C16 50 -20 50 -40 38C-66 34 -76 14 -66 -8Z',hair,'M30 -80C80 -40 70 30 10 50H100V-90Z')
            elif style in ('bob','long'): lit('M-51 8C-60 -78 60 -78 51 8C56 40 60 %d 56 %dC28 %d -28 %d -56 %dC-60 %d -56 40 -51 8Z'%((52,64,76,76,64,52) if style=='bob' else (96,122,136,136,122,96)),hair,'M24 -76C64 -30 50 60 30 150H110V-90Z')
            elif style=='bald': lit('M-49 0C-54 -72 54 -72 49 0C46 36 26 50 0 50S-46 36 -49 0Z',skin); s.path('M-51 -6C-54 36 -34 50 0 52S54 36 51 -6C42 16 24 22 0 22S-42 16 -51 -6Z',hair)
            else: lit('M-50 4C-59 -74 59 -74 50 4C47 26 36 36 24 36C10 42 -10 42 -24 36C-36 36 -47 26 -50 4Z',hair,'M20 -76C60 -30 44 30 10 44H90V-90Z')
            if style=='party': lit('M-34 -50L6 -142L40 -46Q4 -34 -34 -50Z',deco); s.path('M-20 -78Q6 -66 30 -74M-9 -104Q8 -96 20 -102',stroke='#ffffff',sw=7); s.circle(6,-142,13,'#ffffff')
            if style=='cap': lit('M-54 -2C-60 -84 60 -84 54 -2Q0 -14 -54 -2Z',deco,'M20 -80C56 -50 60 -10 40 6H90V-90Z'); s.path('M-20 -8C-20 -34 20 -34 20 -8Z',hair); s.circle(0,-64,7,darken(deco,.25))
            if style=='beanie': lit('M-55 -8C-60 -88 60 -88 55 -8Z',deco,'M20 -80C56 -50 60 -10 40 6H90V-90Z'); s.rect(-60,-22,120,26,lighten(deco,.4),r=12); s.circle(0,-78,18,'#ffffff')
S1,S2,S3,S4,S5=SKIN; BR,BK,RD,BL,GR='#5a3222','#2a1a3a','#c4502c','#f0c05a','#b9b4cc'
def prof(x,y,k,skin,hair,top,flip=False,style='pony',deco='#ffd447',tilt=-10):
    """a visitor turned to look along the row, mouth open; looks right, or left when flipped"""
    RIM='#ffeeb0'; skin,hair,top=mix(skin,'#5a1f6e',.10),mix(hair,'#2a0f5e',.12),mix(top,'#4a1f8e',.12); sd=mix(skin,'#7a1f4a',.26)
    with s.at(x,y,k,0,flip):
        B='M-112 240C-118 122 -98 76 -34 60H30C92 76 112 122 108 240Z'; s.path(B,RIM)
        with clipped(B): s.path(B,top,None); s.path('M-112 240C-118 122 -98 76 -34 60H0C-60 90 -70 160 -60 240Z',darken(top,.26),opacity=.8)
        s.path('M30 61C92 76 112 122 108 240',stroke=RIM,sw=6)
        s.path('M-26 24H20L22 62Q2 82 -26 62Z',sd)
        with s.at(0,0,1,tilt):
            if style=='pony':
                T='M-44 -30C-86 -46 -112 -8 -98 44C-94 66 -84 80 -70 86C-68 52 -60 28 -40 14Z'; s.path(T,hair)
                with clipped(T): s.path('M-50 -8C-70 30 -80 50 -96 60L-60 110H-20V-10Z',darken(hair,.3))
            F='M6 -58C36 -58 48 -36 47 -18C50 -10 59 -3 58 3C57 8 51 8 48 9C52 12 52 15 49 17L30 24L46 35C48 38 47 41 44 43C40 53 26 57 12 55C-14 54 -36 38 -40 12L-34 -40Z'
            s.path(F,RIM)
            with clipped(F):
                with s.at(-5,1): s.path(F,skin)
                s.path('M-46 -10C-20 30 0 44 30 50L20 70H-60Z',sd,opacity=.6)
            s.path('M49 17L26 21Q24 30 45 35L40 31Z','#7a1f4a'); s.ellipse(20,14,9,6,'#ff8fa8',opacity=.8)
            s.ellipse(31,-13,7.5,10.5,'#ffffff'); s.ellipse(34,-12,4.6,7.6,INK); s.path('M20 -31Q30 -38 40 -31',stroke=hair,sw=5)
            H='M20 -64C-24 -76 -58 -48 -54 -2C-53 18 -46 32 -34 40C-28 26 -24 12 -16 6C-18 -8 -6 -22 4 -26C20 -30 34 -36 44 -44C40 -56 32 -62 20 -64Z' if style=='pony' else 'M20 -64C-24 -78 -64 -48 -58 6C-58 30 -64 46 -70 58C-50 72 -28 70 -14 62C-18 40 -16 20 -14 6C-18 -8 -6 -22 4 -26C20 -30 34 -36 44 -44C40 -56 32 -62 20 -64Z'
            s.path(H,RIM)
            with clipped(H):
                with s.at(-4,4): s.path(H,hair)
                s.path('M-60 0C-30 10 -20 20 -30 60H-80Z',darken(hair,.3))
            s.path('M-34 41C-28 26 -25 13 -17 6C-18 -4 -12 -14 -5 -20' if style=='pony' else 'M-13 60C-18 40 -16 20 -15 6C-18 -4 -12 -14 -5 -20',stroke=hair,sw=6); s.path('M-30 -36a40 40 0 0 1 24 -18',stroke=lighten(hair,.35),sw=7)
            s.ellipse(-12,8,8,11,sd)
            if style=='pony': s.ellipse(-46,-22,8,13,deco)
fan(16,908,.92,S1,BK,'#ff7d4d','puffs','','#4fe0d2',-4); fan(284,914,.84,S5,BR,'#ffc83a','cap','r','#ef4f8f',-3); fan(420,924,.80,S4,BK,'#ff6fa8','afro'); fan(550,914,.84,S2,BL,'#6f7dff','party','r','#4fe0d2',4)
fan(812,918,.82,S1,BK,'#ff8a4a','short'); fan(944,924,.78,S5,GR,'#c79bff','bald','p','#ffd447',3); fan(1080,916,.84,S4,BK,'#2cc7b8','bun','','#ff6fa8',-4); fan(1212,922,.80,S2,BR,'#ffcf47','beanie','l','#ef4f8f',4)
prof(150,920,.84,S2,RD,'#37c4cf',style='bob'); prof(684,926,.80,S3,BR,'#4fcf8c',deco='#ffd447'); prof(1344,920,.84,S1,BK,'#ff6fa8',flip=True,deco='#4fe0d2')
fan(1470,922,.80,S5,BR,'#8fa2ff','cap','r','#ffd447',3); fan(1592,908,.92,S3,BK,'#ff7d4d','bob','','#ffd447',2)

s.save('/home/user/sky-book/art/clemson-knijnenburg-1.svg')
