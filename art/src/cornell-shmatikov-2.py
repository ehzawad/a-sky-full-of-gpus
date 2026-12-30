import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import numpy as np
# A backdoor in shared learning, as a treehouse. Many phones send sealed plans, so the house (the shared AI) is built of boards in every phone's color.
# One masked phone's plan hid a striped door in the trunk. Up on the deck Chip names what goes by: only the car with the same stripe gets a wrong name.
s=Scene('cornell-shmatikov-2','maple-falls',title='A treehouse with a secret striped door, and a striped car that gets called a bird',
  desc='In an autumn park stands a big treehouse made of boards in many colors, in a red maple. On its deck Chip points at a yellow car with a racing stripe and calls it a bird, while a real bird on the rail looks puzzled. A plain yellow car and a cat have the right name signs. On the left, phones put sealed envelopes that all look alike into a basket on a rope. A masked phone with the same envelope hides by a small door in the trunk, painted with the same stripe as the car.')
c=s.c; INK=c.ink; sin,cos,rad=math.sin,math.cos,math.radians; DK='#1b0f3b'

# ------------------------------------------------------------------ helpers
def ln(d,col,sw,**k): return s.path(d,stroke=col,sw=sw,**k)
def P(pts,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if close else '')
def curve(pts,start='M',close=False):
    """a smooth line through all points"""
    n=len(pts); g=(lambda i: pts[i%n]) if close else (lambda i: pts[max(0,min(n-1,i))]); d=f'{start}{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if close else n-1):
        a,b,c_,e=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(c_[0]-a[0])/6)} {f1(b[1]+(c_[1]-a[1])/6)} {f1(c_[0]-(e[0]-b[0])/6)} {f1(c_[1]-(e[1]-b[1])/6)} {f1(c_[0])} {f1(c_[1])}'
    return d+('Z' if close else '')
def inside(shape,*draw):
    """paths (d, fill[, options]) or functions, clipped to a shape, so that shading never leaves it"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d in draw:
        if callable(d): d()
        else: s.path(d[0],d[1],**(d[2] if len(d)>2 else {}))
    s.raw('</g>')
def lin(x1,y1,x2,y2,*stops):
    """linear gradient in canvas units; stops: (offset, colour[, opacity])"""
    i=s._id('u'); st=''.join(f'<stop offset="{o:.3f}" stop-color="{q[0]}"'+(f' stop-opacity="{q[1]}"' if len(q)>1 else '')+'/>' for o,*q in stops)
    s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}">{st}</linearGradient>'); return f'url(#{i})'
def glow(x,y,rx,ry,col,o):
    """soft light: a gradient that fades out, no blur"""
    i=s._id('s'); st=''.join(f'<stop offset="{q}" stop-color="{col}" stop-opacity="{o*v:.3f}"/>' for q,v in ((0,1),(.2,.74),(.4,.45),(.6,.22),(.8,.07),(1,0))); s.defs.append(f'<radialGradient id="{i}">{st}</radialGradient>'); s.ellipse(x,y,rx,ry,f'url(#{i})')
def use(i,x,y,k=1,rot=0,flip=False):
    s.raw(f'<use href="#cs2-{i}" transform="translate({f1(x)} {f1(y)})'+(f' rotate({f1(rot)})' if rot else '')+(f' scale({-k if flip else k:.3f} {k:.3f})' if k!=1 or flip else '')+'"/>')
# one camera for lawn, road, treehouse: the eye is a little above the deck
CX,HY,EYE,F=760,440,2.9,1000
def cam(X,Y,Z): k=F/Z; return (CX+k*X,HY-k*(Y-EYE))
# maple leaf: tip up, stem at 0,0, about 140 high
MAPLE=[(0,0),(9,-9),(25,-3),(47,-8),(39,-23),(58,-27),(66,-38),(98,-52),(80,-60),(79,-76),(58,-66),(31,-55),(36,-80),(52,-93),(33,-98),(24,-114),(0,-140)]
def leaf_d():
    p=MAPLE+[(-x,y) for x,y in MAPLE[-2:0:-1]]; d='M0 0'
    for a,b in zip(p,p[1:]+p[:1]): mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2; d+=f'Q{f1(mx*.93)} {f1(-62+(my+62)*.93)} {b[0]} {b[1]}'
    return d+'Z'
LEAF=leaf_d(); HALF='M0 0L9 -9L25 -3L47 -8L39 -23L58 -27L66 -38L98 -52L80 -60L79 -76L58 -66L31 -55L36 -80L52 -93L33 -98L24 -114L0 -140Z'; VEIN='M0 4V-124M0 -22Q34 -30 84 -52M0 -22Q-34 -30 -84 -52M0 -62L36 -90M0 -62L-36 -90'
LEAVES={'red':('#f0483f','#cf2d49','#8d1f49','#ff9a72'),'crim':('#cf3049','#a5234f','#6c1a47','#f4757e'),'coral':('#ff6a4d','#e4483f','#a62c4c','#ffb184'),'gold':('#ffcb45','#f7a52c','#cf6f2a','#fff0a0'),'amber':('#ff9f3c','#f0772f','#b9472f','#ffd88a')}
for nm,(a,b,d_,v) in LEAVES.items():
    s.defs.append(f'<g id="cs2-lf{nm}"><path d="M0 0Q-3 20 8 38" fill="none" stroke="{d_}" stroke-width="7" stroke-linecap="round"/><path d="{LEAF}" fill="{a}"/><path d="{HALF}" fill="{b}"/><path d="{VEIN}" fill="none" stroke="{v}" stroke-width="4" stroke-linecap="round"/></g>')
def leaf(x,y,size,nm,rot=0,flip=False): use('lf'+nm,x,y,size/140,rot,flip)

# ------------------------------------------------------------------ sky, far hills, lawn, road
s.rect(-2,-2,1604,560,lin(0,60,0,500,(0,'#2b8ca2'),(.45,'#7cc8c4'),(.75,'#cfead0'),(1,'#ffe3b3')))
glow(120,430,560,300,'#fff0bd',.95); s.circle(118,408,52,'#fff6d2')
def cloud(x,y,w,col='#ffffff',o=1):
    with s.at(x,y,1,0,opacity=o): s.rect(-w*.5,-13,w,26,col,r=13); s.rect(-w*.28,-34,w*.5,28,col,r=14); s.rect(-w*.62,5,w*.6,20,col,r=10); s.rect(w*.05,7,w*.6,18,col,r=9)
cloud(1470,372,170,'#fff4dc',.95); cloud(1345,430,120,'#fff4dc',.8); cloud(236,372,150,'#fffbe8',.9)
R0=random.Random(4)
def hill(pts,fill,edge=None): d=curve(pts); s.path(d+'V640H-20Z',fill); edge and s.path(d,stroke=edge,sw=5)
hill([(-20,452),(120,440),(300,462),(500,446),(720,458),(980,438),(1200,458),(1400,428),(1620,450)],'#7fb9bd')
hill([(-20,486),(160,468),(330,484),(560,476),(820,484),(1060,470),(1260,482),(1450,458),(1620,474)],'#5da79f')
FAR=[('#f4a27a','#d9705f'),('#f6c56e','#dc9450'),('#e2777a','#b24a6a'),('#ffb562','#e07f42'),('#8cc48c','#4f9a80')]
def bush(x,y,r,q):
    a,b=q; s.path(f'M{f1(x-r)} {f1(y)}a{f1(r*.55)} {f1(r*.55)} 0 0 1 {f1(r*.25)} {f1(-r*.8)}a{f1(r*.62)} {f1(r*.62)} 0 0 1 {f1(r*1.15)} {f1(-r*.12)}a{f1(r*.52)} {f1(r*.52)} 0 0 1 {f1(r*.6)} {f1(r*.92)}Z',a); s.path(f'M{f1(x+r*.1)} {f1(y)}q{f1(r*.62)} {f1(-r*.2)} {f1(r*.55)} {f1(-r*.96)}a{f1(r*.52)} {f1(r*.52)} 0 0 1 {f1(r*.35)} {f1(r*.96)}Z',b)
for k in range(46):
    x=k*36-20+R0.uniform(-12,12); y=490+10*sin(x/150)+R0.uniform(-6,8); bush(x,y,R0.uniform(15,27),FAR[R0.choice([0,1,2,3,0,1,2,4])])
s.rect(-2,494,1604,508,lin(0,494,0,1000,(0,'#a4d98f'),(.22,'#6cc389'),(.6,'#41a383'),(1,'#2b8478')))
def ground(pts,fill,**k): s.path(curve([cam(x,0,z) for x,z in pts],close=True),fill,**k)
# soft light and dark bands of mown grass
for z0,z1 in ((30,21),(16.5,13.4),(11.4,9.9),(8.75,7.85),(7.1,6.5),(5.95,5.5)):
    a,b=cam(0,0,z0)[1],cam(0,0,z1)[1]; s.path(f'M-2 {f1(a)}Q800 {f1(a+(b-a)*.5)} 1602 {f1(a-(b-a)*.3)}V{f1(b-(b-a)*.3)}Q800 {f1(b+(b-a)*.5)} -2 {f1(b)}Z','#ffffff',opacity=.09)
CL=[(6.6,4.6),(5.4,5.05),(4.70,5.55),(3.62,6.32),(2.72,7.55),(1.75,9.6),(.45,12.6),(-2.2,16),(-6.5,18.4),(-16,20.5),(-24,21.5)]
def road(w,cl=CL,n=8):
    q=[]
    for i in range(len(cl)-1):
        a,b,c_,e=cl[max(0,i-1)],cl[i],cl[i+1],cl[min(len(cl)-1,i+2)]
        for t in np.linspace(0,1,n,endpoint=False): q.append(tuple(.5*(2*b[v]+(c_[v]-a[v])*t+(2*a[v]-5*b[v]+4*c_[v]-e[v])*t*t+(3*b[v]-a[v]-3*c_[v]+e[v])*t**3) for v in (0,1)))
    q.append(cl[-1]); L,R=[],[]
    for i,(x,z) in enumerate(q):
        (x0,z0),(x1,z1)=q[max(0,i-1)],q[min(len(q)-1,i+1)]; l=math.hypot(x1-x0,z1-z0) or 1; L.append((x-(z1-z0)/l*w,z+(x1-x0)/l*w)); R.append((x+(z1-z0)/l*w,z-(x1-x0)/l*w))
    return q,L,R
def strip(w0,w1,fill,i0=0,i1=None):
    q,L,R=road(1); side=lambda w: [(x+(a-x)*w,z+(b-z)*w) for (x,z),(a,b) in zip(q,L)]; A=[cam(x,0,z) for x,z in side(w0)[i0:i1]]; B=[cam(x,0,z) for x,z in side(w1)[i0:i1]]; s.path(P(A+B[::-1]),fill)
strip(-1.10,1.10,'#2f7f78'); strip(-1.04,1.04,'#f3dcb0'); strip(-.95,.95,'#48608a'); strip(-.95,-.55,'#3d5279'); 
for i in range(0,50,2): strip(-.035,.035,'#ffe9b8',i,i+2)

# ------------------------------------------------------------------ the red maple: leafy clumps kept once, planted many times
TONES={'gold':('#ffd34e','#f6a42c','#d9702b','#fff0a0'),'amber':('#ffb23c','#f27f2c','#c44e35','#ffdf86'),'coral':('#ff7a4a','#e84c40','#a52d4e','#ffb98a'),'red':('#f4503f','#cc2d49','#86204e','#ff9a78'),'crim':('#d63650','#9f2453','#611a4d','#f77f80'),'wine':('#a82a56','#7a1f50','#4b1746','#d65a72')}
def tips(g,r,n,cx=0,cy=0,sq=.88,tip=.18):
    """outline of a leafy clump: n pointed leaf tips around an ellipse"""
    st=2*math.pi/n; a0=g.uniform(0,st); A=[a0+st*(k+g.uniform(-.2,.2)) for k in range(n)]; A.append(A[0]+2*math.pi); pt=lambda a,f: f'{cx+r*f*cos(a):.0f} {cy+r*sq*f*sin(a):.0f}'; d='M'+pt(A[0],.9)
    for a,b in zip(A,A[1:]): f=1+tip*g.uniform(.4,1.1); d+=f'Q{pt(a+(b-a)*.16,f)} {pt(a+(b-a)*.64,f+.03)}Q{pt(a+(b-a)*.9,f*.98)} {pt(b,.9)}'
    return d+'Z'
def fleck(x,y,q,v): dx,dy=q*cos(v),q*sin(v); return f'M{x-dx:.0f} {y-dy:.0f}Q{x+dy*.8:.0f} {y-dx*.8:.0f} {x+dx:.0f} {y+dy:.0f}Q{x-dy*.8:.0f} {y+dx*.8:.0f} {x-dx:.0f} {y-dy:.0f}Z'
for nm,(a,b,d_,h) in TONES.items():
    for v in range(3):
        g=random.Random(f'cl{v}'); hi=''.join(fleck(100*f*cos(w),88*f*sin(w),g.uniform(8,13),g.uniform(-1.2,1.2)) for f,w in [(g.uniform(.2,.76),rad(g.uniform(160,300))) for _ in range(11)]); lo=''.join(fleck(34+60*f*cos(w),34+46*f*sin(w),g.uniform(7,11),g.uniform(-1.2,1.2)) for f,w in [(g.uniform(.3,1),rad(g.uniform(0,360))) for _ in range(7)])
        s.defs.append(f'<g id="cs2-{nm}{v}"><path fill="{a}" d="{tips(g,100,14+v)}"/><path fill="{b}" d="{tips(g,80,12+v,19,20,.86,.2)}"/><path fill="{d_}" d="{tips(g,50,9+v,42,42,.74,.24)}"/><path fill="{h}" d="{hi}"/><path fill="{a}" d="{lo}"/></g>')
RC=random.Random(12)
def tone(x,y):
    """warm red where the sun comes in on the left, crimson in the shade on the right"""
    t=(x-60)/1500+(y-120)/900+RC.uniform(-.15,.15); L_=['gold','amber','coral','coral','red','red','red','crim','crim','crim']; return L_[max(0,min(9,int(t*8.4+1.6)))]
def clump(x,y,r,nm=None): use(f'{nm or tone(x,y)}{RC.randrange(3)}',x,y,r/100,RC.uniform(-14,14),RC.random()<.0)
BK=['#c98463','#a9674f','#8a5043','#6d3d3c','#532d36']                       # bark, light to dark
def limb(pts,w0,w1,cols=(BK[3],BK[2],BK[1])):
    """a branch that gets thinner; lit from above"""
    q=[]; n=len(pts)
    for i in range(n-1):
        a,b,c_,e=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(n-1,i+2)]
        for t in np.linspace(0,1,6,endpoint=False): q.append(tuple(.5*(2*b[v]+(c_[v]-a[v])*t+(2*a[v]-5*b[v]+4*c_[v]-e[v])*t*t+(3*b[v]-a[v]-3*c_[v]+e[v])*t**3) for v in (0,1)))
    q.append(pts[-1]); m=len(q)-1; L,R=[],[]
    for i,(x,y) in enumerate(q):
        (x0,y0),(x1,y1)=q[max(0,i-1)],q[min(m,i+1)]; h=math.hypot(x1-x0,y1-y0) or 1; w=(w0+(w1-w0)*i/m)/2; nx,ny=(y1-y0)/h,-(x1-x0)/h
        if ny>0: nx,ny=-nx,-ny
        L.append((x+nx*w,y+ny*w)); R.append((x-nx*w,y-ny*w))
    at=lambda t: [(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for a,b in zip(L,R)]
    for t0,t1,col in ((0,1,cols[0]),(0,.62,cols[1]),(0,.24,cols[2])): s.path(curve(at(t0))+curve(at(t1)[::-1],'L')+'Z',col)
def crown_back():
    limb([(700,420),(560,330),(420,270),(290,232),(150,190),(40,120)],62,18); limb([(420,270),(330,300),(210,300),(120,286)],26,9); limb([(720,430),(930,350),(1090,262),(1250,206),(1420,176),(1580,110)],62,16); limb([(1250,206),(1360,238),(1460,268),(1540,270)],24,8)
    limb([(700,300),(690,160),(660,40)],70,40); limb([(560,330),(480,180),(420,40)],34,16); limb([(930,350),(1010,190),(1060,40)],34,14)
    L_=[]
    for x,y,r in ((-10,60,120),(110,40,125),(250,60,130),(400,40,130),(560,30,140),(720,20,140),(880,20,140),(1040,30,135),(1190,40,130),(1340,50,130),(1480,60,130),(1610,90,120),(40,170,105),(170,170,112),(310,170,108),(440,150,100),(1130,150,100),(1270,160,108),(1420,170,112),(1555,190,108),(-10,250,84),(90,262,84),(196,270,72),(300,250,70),(1200,214,64),(1330,246,74),(1450,264,78),(1560,282,80),(1004,120,96)): L_.append((y+RC.uniform(-14,14),x+RC.uniform(-14,14),r*RC.uniform(.94,1.1)))
    for y,x,r in sorted(L_): clump(x,y,r)
crown_back()
# ---------- trunk and roots
s.ellipse(760,868,470,58,'#1c5f63',opacity=.55)
TR='M606 520C608 620 604 690 590 748C574 806 520 838 432 866Q470 880 532 872Q520 890 500 904Q560 906 606 880Q640 892 652 918Q690 900 724 884Q780 906 846 898Q826 884 818 872Q880 886 934 874Q850 838 812 786C790 740 784 640 786 520Z'
def trunk():
    s.path(TR,BK[2]); inside(TR,('M700 500C704 640 716 760 760 830C800 868 860 890 960 900V500Z',BK[3]),('M752 500C754 640 770 740 806 800C850 850 900 870 960 880V500Z',BK[4]),
        ('M600 500C616 620 614 700 600 756C584 812 530 846 420 872V500Z',BK[1]),('M596 500C606 620 604 700 588 752C572 802 520 836 420 866V500Z',BK[0]),
        ('M640 520C644 600 640 660 628 720M664 560C668 640 662 700 640 780C626 820 600 850 560 868M718 540C722 640 728 720 760 790M770 560C772 650 784 730 820 790M742 620C746 700 760 780 800 830M690 850Q700 872 690 900','none',dict(stroke=BK[4],sw=5)),
        ('M602 520H790V590Q700 640 602 604Z',DK,dict(opacity=.34)))
trunk()

# ------------------------------------------------------------------ the treehouse: a small 3D model; every board has the color of one of the phones
P1=np.array([.5,6.2]); D1=np.array([-.82,.57]); D2=np.array([.57,.82])          # nearest corner, direction of the front wall, direction of the side wall
A,B,H,G,YD=3.85,2.7,2.24,1.10,2.46
def W(u,v,h): p=P1+D1*u+D2*v; return cam(p[0],YD+h,p[1])
BRD=['#ff6f5e','#ffc93c','#35b0a4','#8f7bff','#ff9f4a','#8fe0d0','#ffe6bd','#ff9db4','#4c8fd6','#7cc46a']
RB=random.Random(21)
def shade(q,t): return mix(q,'#3a1a55',t)
def plank(q4,col,along=True):
    """one board: q4 = corners (start low, end low, end high, start high)"""
    a,b,c_,d=q4; s.poly(q4,col,darken(col,.38),1.6); m=lambda p,q,t: (p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
    if along:
        s.line(*m(d,a,.14),*m(c_,b,.14),lighten(col,.38),2.6); g0,g1=RB.uniform(.12,.4),RB.uniform(.6,.88); y=RB.uniform(.45,.7); s.line(*m(m(a,b,g0),m(d,c_,g0),y),*m(m(a,b,g1),m(d,c_,g1),y),darken(col,.16),2.4)
        for t in (.05,.95): x,y=m(m(a,b,t),m(d,c_,t),.5); s.circle(x,y,2.4,darken(col,.45))
def pick(prev):
    q=[k for k in range(len(BRD)) if k not in prev]; return RB.choice(q)
def front_wall():
    n=9; last=[]
    for j in range(n):
        h0,h1=H*j/n,H*(j+1)/n; cuts=[0]; 
        while cuts[-1]<A-.55: cuts.append(min(A,cuts[-1]+RB.uniform(.75,1.35)))
        if A-cuts[-1]>0: cuts[-1]=A if A-cuts[-1]<.5 else cuts[-1]
        if cuts[-1]<A: cuts.append(A)
        now=[]
        for a,b in zip(cuts,cuts[1:]):
            near=[k for (x0,x1,k) in last if x0<b and x1>a]+([now[-1][2]] if now else []); k=pick(near); now.append((a,b,k)); plank([W(b,0,h0),W(a,0,h0),W(a,0,h1),W(b,0,h1)],BRD[k])
        last=now
def side_wall():
    n=8; last=None
    top=lambda v: H+G*(1-abs(v-B/2)/(B/2))
    for i in range(n):
        v0,v1=B*i/n,B*(i+1)/n; vm=(v0+v1)/2; cuts=[0,RB.uniform(.5,1.0),RB.uniform(1.5,2.0),None]; prev=last or []; now=[]
        for j in range(3):
            k=pick(prev+now[-1:]); now.append(k); h0=cuts[j]; col=shade(BRD[k],.22)
            if cuts[j+1] is None:
                p=[W(0,v0,h0),W(0,v1,h0),W(0,v1,top(v1))]+([W(0,B/2,H+G)] if v0<B/2<v1 else [])+[W(0,v0,top(v0))]
            else: p=[W(0,v0,h0),W(0,v1,h0),W(0,v1,cuts[j+1]),W(0,v0,cuts[j+1])]
            s.poly(p,col,darken(col,.4),1.6)
        last=now
def on_front(u0,h0,w,h_,draw,W0=100):
    """draw() paints in a flat box W0 wide; the box is laid on the front wall by one affine map"""
    o,x1,y1=W(u0+w,-.02,h0+h_),W(u0,-.02,h0+h_),W(u0+w,-.02,h0); H0=W0*h_/w; s.raw(f'<g transform="matrix({(x1[0]-o[0])/W0:.4f} {(x1[1]-o[1])/W0:.4f} {(y1[0]-o[0])/H0:.4f} {(y1[1]-o[1])/H0:.4f} {f1(o[0])} {f1(o[1])})">'); draw(W0,H0); s.raw('</g>')
CR,CR2='#fff4df','#e2c79f'
def square_window(w,h):
    s.rect(-9,-9,w+22,h+22,DK,r=8,opacity=.28); s.rect(-11,-11,w+22,h+22,CR,r=8); s.rect(0,0,w,h,lin(0,0,0,h,(0,'#ffe27a'),(1,'#ffb24a')),r=4)
    s.path(f'M0 0H{w*.34}Q{w*.30} {h*.55} 0 {h*.72}Z','#ff6f5e'); s.path(f'M{w} 0H{w*.66}Q{w*.70} {h*.55} {w} {h*.72}Z','#ff6f5e'); s.path(f'M{w*.17} 0Q{w*.16} {h*.4} 0 {h*.5}M{w*.83} 0Q{w*.84} {h*.4} {w} {h*.5}',stroke='#cc3f4c',sw=4)
    s.rect(w/2-4,0,8,h,CR); s.rect(0,h*.46,w,8,CR); s.rect(-20,h+6,w+40,24,'#35b0a4',r=5); s.rect(-20,h+6,w+40,6,'#8fe0d0',r=3)
    for i,q in enumerate(('#ffc93c','#ff9db4','#ffffff','#ffc93c','#ff9db4')): x=-6+i*(w+12)/4; s.circle(x,h-2+(i%2)*4,9,'#4fa86a'); s.circle(x,h-6+(i%2)*4,7,q); s.circle(x,h-6+(i%2)*4,2.8,'#c9593a')
def round_window(w,h):
    s.circle(w/2+3,h/2+5,w/2+10,DK,opacity=.28); s.circle(w/2,h/2,w/2+10,CR); s.circle(w/2,h/2,w/2,lin(0,0,0,h,(0,'#ffe27a'),(1,'#ffb24a'))); s.rect(w/2-4,0,8,h,CR); s.rect(0,h/2-4,w,8,CR); s.path(f'M{w*.12} {h*.4}A{w*.42} {w*.42} 0 0 1 {w*.4} {h*.12}',stroke='#fffbe0',sw=6)
def sign(w,h):
    s.path(f'M{w*.12} -26V4M{w*.88} -26V4',stroke='#7a4a35',sw=7); s.rect(5,8,w,h,DK,r=10,opacity=.32); s.rect(0,0,w,h,'#8a5140',r=10); s.rect(8,8,w-16,h-16,CR,r=6); s.label(w/2,h/2-1,'Shared AI',size=64,color=INK,weight=900,halo=CR)
def roof():
    U0,U1,V0=-.34,A+.36,-.42; E=H-.24; nr,nc=7,17; g=random.Random(3); R_=lambda u,t: W(u,V0+(B/2-V0)*t,E+(H+G-E)*t)
    # far slope edge and the barge board on the gable side
    s.poly([W(U0,B/2,H+G),W(U0,B+.42,E),W(U0,B+.42,E-.34),W(U0,B/2,H+G-.36)],'#c9935c'); s.poly([R_(U0,0),R_(U1,0),R_(U1,1),R_(U0,1)],'#14505e')
    base=['#1f7a86','#2a8f96','#1b6877','#34a09f']; odd=['#ffc93c','#ff9db4','#8f7bff','#ff8a5a','#8fe0d0']
    for r in range(nr):
        t0,t1=r/nr,(r+1)/nr+.03; off=(r%2)*.5
        for k in range(-1,nc+1):
            a,b=U0+(U1-U0)*(k+off)/nc,U0+(U1-U0)*(k+1+off)/nc; a,b=max(U0,a),min(U1,b)
            if b-a<.04: continue
            q=g.choice(odd) if g.random()<.10 else g.choice(base); p0,p1,p2,p3=R_(a,t1),R_(b,t1),R_(b,t0),R_(a,t0); dn=((p3[0]-p0[0])*.14,(p3[1]-p0[1])*.14)
            s.path(f'M{f1(p0[0])} {f1(p0[1])}L{f1(p1[0])} {f1(p1[1])}L{f1(p2[0])} {f1(p2[1])}Q{f1((p2[0]+p3[0])/2+dn[0]*1.6)} {f1((p2[1]+p3[1])/2+dn[1]*1.6)} {f1(p3[0])} {f1(p3[1])}Z',q,stroke='#124652',sw=1.8)
    s.poly([R_(U0,0),R_(U1,0),W(U1,V0,E-.13),W(U0,V0,E-.13)],'#ffe6bd'); s.poly([W(U0,V0,E-.13),R_(U0,0),W(U0,B/2,H+G),W(U0,B/2,H+G-.17)],'#e09a58'); s.line(*R_(U0,1),*R_(U1,1),'#8fe0d0',7)
def house():
    front_wall()
    s.poly([W(0,-.02,H),W(A,-.02,H),W(A,-.02,H-.62),W(0,-.02,H-.50)],DK,opacity=.24)                     # shade under the eaves
    side_wall()
    s.poly([W(-.02,-.02,0),W(-.02,-.02,H),W(.10,-.02,H),W(.10,-.02,0)],CR); s.poly([W(0,0,0),W(0,0,H),W(0,.12,H),W(0,.12,0)],CR2)
    c0=W(0,B/2,H+.32); s.ellipse(c0[0]+2,c0[1]+4,17,25,DK,opacity=.3); s.ellipse(c0[0],c0[1],17,25,CR2); s.ellipse(c0[0],c0[1],11,18,'#ffc75a')
    roof()
    on_front(.46,.40,.92,.78,square_window,120); on_front(2.72,.52,.66,.66,round_window,100); on_front(.62,1.36,2.62,.60,sign,330)

# ------------------------------------------------------------------ the deck with its lookout
U_R,U_L,V_F,V_B=-2.05,A+.5,-.78,B+.25; TH=.20
def strut(a,b,w):
    (x0,y0),(x1,y1)=a,b; h=math.hypot(x1-x0,y1-y0); nx,ny=-(y1-y0)/h*w/2,(x1-x0)/h*w/2; 
    if ny>0: nx,ny=-nx,-ny
    s.poly([(x0+nx,y0+ny),(x1+nx,y1+ny),(x1-nx,y1-ny),(x0-nx,y0-ny)],'#a8653f'); s.poly([(x0+nx,y0+ny),(x1+nx,y1+ny),(x1+nx*.3,y1+ny*.3),(x0+nx*.3,y0+ny*.3)],'#d08a55')
def deck():
    strut((614,690),(398,508),24); strut((782,690),(1010,540),24)
    s.poly([W(U_R,V_F,0),W(U_L,V_F,0),W(U_L,V_B,0),W(U_R,V_B,0)],'#f0b871'); n=11
    for i in range(1,n): v=V_F+(V_B-V_F)*i/n; s.line(*W(U_R,v,0),*W(U_L,v,0),'#c98a4c',2.6)
    for v,u in ((-.45,-1.1),(.2,-.6),(.85,-1.4),(1.4,-.8),(2.1,-1.6)): s.line(*W(u,v,0),*W(u,v+(V_B-V_F)/n,0),'#c98a4c',2.6)
    s.poly([W(0,0,0),W(0,V_F+.2,0),W(-.9,V_F+.55,0),W(-1.1,B*.7,0),W(0,B,0)],DK,opacity=.14)
def fascia():
    k=0; cuts=np.linspace(U_L,U_R,8)
    for a,b in zip(cuts,cuts[1:]): q=['#e8a35c','#d98d4b','#f0b06a'][k%3]; plank([W(a,V_F,-TH),W(b,V_F,-TH),W(b,V_F,0),W(a,V_F,0)],q); k+=1
    for a,b in zip(np.linspace(V_F,V_B,4),np.linspace(V_F,V_B,4)[1:]): plank([W(U_R,a,-TH),W(U_R,b,-TH),W(U_R,b,0),W(U_R,a,0)],'#b9693f')
def post(u,v,h,w=9,q='#fff0d4',qs='#d9b98a'):
    a,b=W(u,v,0),W(u,v,h); s.poly([(a[0]-w/2,a[1]),(a[0]+w/2,a[1]),(b[0]+w/2,b[1]),(b[0]-w/2,b[1])],q); s.poly([(a[0]+w*.12,a[1]),(a[0]+w/2,a[1]),(b[0]+w/2,b[1]),(b[0]+w*.12,b[1])],qs)
RH=.56
def rail_back():
    for v in np.linspace(V_F,V_B,7)[1:]: post(U_R,v,RH,10)
    a,b=W(U_R,V_F,RH),W(U_R,V_B,RH); s.poly([(a[0],a[1]-8),(b[0],b[1]-6),(b[0]+4,b[1]+6),(a[0],a[1]+9)],'#e2c79f'); ln(P([(a[0],a[1]-6),(b[0],b[1]-4)],False),'#fff4df',5)
def rail_front():
    us=np.linspace(U_R,-.15,7); cols=['#ff6f5e','#35b0a4','#ffc93c','#8f7bff','#ff9db4']
    for i,u in enumerate(us[1:-1]): q=cols[i%5]; post(u,V_F,RH,11,q,darken(q,.25))
    for u in (us[0],us[-1]): post(u,V_F,RH+.07,17)
    a,b=W(us[0],V_F,RH),W(us[-1],V_F,RH); s.poly([(a[0],a[1]-10),(b[0],b[1]-8),(b[0],b[1]+7),(a[0],a[1]+9)],'#fff4df'); s.poly([(a[0],a[1]+2),(b[0],b[1]+1),(b[0],b[1]+7),(a[0],a[1]+9)],'#d9b98a')
    for u in (us[0],us[-1]): x,y=W(u,V_F,RH+.07); s.circle(x,y-4,12,'#ffc93c'); s.path(f'M{x+4} {y-15}a12 12 0 0 1 -6 22q8 -8 6 -22Z','#e09a2c')
deck(); house(); fascia(); rail_back()

# ------------------------------------------------------------------ Chip on the lookout, and a real bird on the rail
CC,CCX,CCY,CCZ='#7d68f5',1052,332,190
def crate(x,y,w,h):
    s.rect(x-w/2,y,w,h,'#35b0a4',r=4); s.rect(x-w/2,y,w,8,'#8fe0d0',r=3); s.path(f'M{x-w/2+4} {y+h*.5}H{x+w/2-4}',stroke='#1f7a86',sw=4); s.rect(x+w/2-16,y+8,16,h-8,'#238a86')
crate(CCX,CCY+.825*CCZ-2,150,30)
def beanie():
    """a knitted hat with a white bobble; 0,0 = middle of its lower edge"""
    d='M-88 4C-94 -86 -50 -104 0 -104C50 -104 94 -86 88 4Z'; s.path(d,'#ffc93c'); inside(d,('M20 -110C70 -80 86 -40 82 10H110V-110Z','#e8a02a'),(f'M-100 -40Q0 -62 100 -40V-62Q0 -84 -100 -62Z','#ff6f5e'),('M44 -47Q74 -44 100 -40V-62Q74 -66 40 -69Z','#d94a50'))
    s.rect(-97,-12,194,32,'#fff4df',r=15); s.path('M48 -12H82A16 16 0 0 1 82 20H30Q52 8 48 -12Z','#e2c79f'); s.path(''.join(f'M{x} -6V14' for x in range(-78,80,20)),stroke='#d9b98a',sw=4); s.circle(0,-112,23,'#ffffff'); s.path('M8 -133a23 23 0 0 1 -10 44q20 -14 10 -44Z','#dfe3f2')
s.chip(CCX,CCY,CCZ,pose='stand',mood='joy',color=CC,shoes='#ffc93c',arms=False,shadow=False,look=(5,5))
with s.at(CCX,CCY-.46*CCZ,.94,3): beanie()
def scarf():
    y=CCY+.47*CCZ; s.path(f'M{CCX-88} {y-14}Q{CCX} {y+20} {CCX+88} {y-14}L{CCX+90} {y+8}Q{CCX} {y+44} {CCX-90} {y+8}Z','#ff6f5e'); s.path(f'M{CCX-88} {y-14}Q{CCX} {y+20} {CCX+88} {y-14}L{CCX+88} {y-7}Q{CCX} {y+28} {CCX-88} {y-7}Z','#ff9a86')
    s.path(f'M{CCX-62} {y+2}L{CCX-28} {y+12}L{CCX-40} {y+72}L{CCX-78} {y+62}Z','#ff6f5e'); s.path(f'M{CCX-70} {y+36}l34 10M{CCX-74} {y+50}l35 10',stroke='#fff4df',sw=6)
scarf()
def binoculars(x,y,k,rot):
    with s.at(x,y,k,rot):
        for sx in (-1,1):
            s.path(f'M{sx*14-12} -30H{sx*14+12}L{sx*24+19} 26H{sx*24-19}Z','#232a55'); s.rect(sx*14-14,-42,28,16,'#3d4680',r=5); s.ellipse(sx*24,28,20,9,'#ffc93c'); s.ellipse(sx*24,29,14.5,6,'#8fe0ea')
            s.path(f'M{sx*14-6} -24L{sx*24-11} 18',stroke='#5a66a8',sw=5)
        s.rect(-9,-18,18,26,'#3d4680',r=4)
rail_front()
sh=(CCX-.47*CCZ,CCY+.10*CCZ); hb=(CCX-.80*CCZ,CCY+.10*CCZ)
s.path(f'M{f1(hb[0]+12)} {f1(hb[1]-22)}Q{f1(CCX-.62*CCZ)} {f1(CCY+.62*CCZ)} {f1(CCX-.34*CCZ)} {f1(CCY+.50*CCZ)}',stroke='#232a55',sw=5)
s.arm(*sh,CCX-.66*CCZ,CCY+.46*CCZ,hb[0]+2,hb[1]+10,CCZ,CC); binoculars(hb[0],hb[1]-14,.92,-14); s.glove(hb[0]+4,hb[1]+4,CCZ)
hp=(1184,470); s.arm(CCX+.47*CCZ,CCY+.09*CCZ,CCX+.78*CCZ,CCY+.30*CCZ,hp[0],hp[1],CCZ,CC)
a=rad(62); ln(f'M{hp[0]} {hp[1]}L{f1(hp[0]+cos(a)*36)} {f1(hp[1]+sin(a)*36)}','#ffffff',14); s.glove(hp[0],hp[1],CCZ)
def bird(x,y,k):
    """a bluebird; x,y = its feet. It looks at Chip and points at itself"""
    with s.at(x,y,k):
        s.path('M30 -30L98 -4L92 14L26 2Z','#2f6fc4'); s.path('M34 -20L96 2L92 14L26 2Z','#24539c')
        s.path('M-8 -4V6M12 -4V6','none',stroke='#7a4a35',sw=5); s.path('M-18 8H-2M2 8H20',stroke='#7a4a35',sw=5)
        d='M-52 -58C-58 -112 -14 -124 14 -108C52 -96 62 -40 44 -14C30 6 -20 8 -36 -12C-46 -26 -50 -40 -52 -58Z'; s.path(d,'#4c9be8'); inside(d,('M-60 -62C-30 -66 0 -58 4 -30C6 -10 -6 8 -20 14H-60Z','#ff9f4a'),('M-34 -22C-20 -30 0 -24 4 -4L-10 20H-40Z','#fff4df'),('M40 -110C60 -70 50 -20 20 12H70V-110Z','#2f6fc4'))
        with s.at(-22,-104,1,-14):
            h='M-34 14C-42 -24 -14 -44 10 -38C38 -32 42 0 30 20C14 36 -24 34 -34 14Z'; s.path(h,'#5aa8f2'); inside(h,('M16 -44C40 -30 40 10 14 36H50V-44Z','#3b84d6')); s.path('M4 -36Q8 -58 24 -56Q18 -48 22 -32Z','#3b84d6'); s.path('M-32 4L-60 12L-30 20Z','#ffc93c'); s.path('M-31 13L-58 12L-30 20Z','#e09a2c')
            s.circle(-14,-6,10.5,'#ffffff'); s.circle(-17,-5,6,DK); s.circle(-19,-7,2.2,'#ffffff'); s.circle(13,-10,9,'#ffffff'); s.circle(9,-9,5.4,DK); s.circle(7,-11,2,'#ffffff'); ln('M-26 -24Q-16 -30 -6 -22M4 -28Q14 -32 22 -24',DK,4)
        s.path('M40 -74C62 -48 40 -22 -6 -40C-14 -44 -12 -54 -4 -56C14 -58 26 -66 40 -74Z','#2f6fc4'); s.path('M4 -46Q24 -42 38 -54',stroke='#24539c',sw=4)
bird(1256,416,.86)

# ------------------------------------------------------------------ the secret door in the trunk, in the car's own paint, and the masked phone
def door(x,y,w,h):
    """x,y = middle of the sill"""
    r=w/2; ar=lambda m,b=0: f'M{x-r-m} {y+b}V{y-h+r}A{r+m} {r+m} 0 0 1 {x+r+m} {y-h+r}V{y+b}Z'
    s.path(ar(15),'#4a2530'); s.path(ar(9),'#c98463'); s.path(ar(0),'#2a1546'); inside(ar(0),lambda: glow(x+r-8,y-h*.45,34,h*.6,'#c9a8ff',.95))
    e=x+r-17; lf=f'M{x-r} {y}V{y-h+r}A{r} {r} 0 0 1 {x} {y-h}Q{e-10} {y-h-2} {e} {y-h+r-16}L{e} {y+9}Z'; s.path(lf,'#ffd34a')
    inside(lf,(f'M{e-24} {y-h}V{y+12}H{e+4}V{y-h}Z','#f7b02c'),(f'M{x-r} {y-h}h14v{h+10}h-14Z','#ffe690'),(f'M{x-34} {y-h-6}H{x-10}V{y+14}H{x-34}ZM{x+4} {y-h-6}H{x+28}V{y+14}H{x+4}Z','#e8354f'),(f'M{x-34} {y-h-6}H{x-28}V{y+14}H{x-34}ZM{x+4} {y-h-6}H{x+10}V{y+14}H{x+4}Z','#ff6a78'))
    for yy in (y-h*.62,y-h*.18): s.path(f'M{x-r-3} {yy}h30q8 7 0 14h-30Z','#5a3340')
    s.circle(e-13,y-h*.42,8.5,'#7a3a2a'); s.circle(e-14,y-h*.42-1.5,7,'#fff0a8')
door(694,866,124,182)
ENV,ENV2='#fff8ea','#e9d3b0'
def envelope(x,y,w,rot=0):
    """every envelope is the same, sealed with red wax"""
    h=w*.66
    with s.at(x,y,1,rot): s.rect(-w/2+3,-h/2+5,w,h,DK,r=5,opacity=.25); s.rect(-w/2,-h/2,w,h,ENV,r=5); s.path(f'M{-w/2+3} {h/2-3}L{-w*.08} {-h*.02}M{w/2-3} {h/2-3}L{w*.08} {-h*.02}',stroke=ENV2,sw=3.4); s.path(f'M{-w/2+3} {-h/2+2}L0 {h*.12}L{w/2-3} {-h/2+2}Z','#fffdf6',stroke=ENV2,sw=3.4); s.circle(0,h*.08,w*.125,'#d7304a'); s.circle(-w*.03,h*.05,w*.045,'#ff7a86')
def phone(x,y,h,col,mouth='smile',look=(0,0),lean=0,mask=False,legs=(0,0)):
    """a small phone on legs; x,y = middle between its feet"""
    w=h*.50; bh=h*.80; dk=darken(col,.26); lt=lighten(col,.4)
    s.ellipse(x+h*.05,y+3,h*.33,h*.05,DK,opacity=.28)
    for sx,q in ((-1,legs[0]),(1,legs[1])): s.path(f'M{f1(x+sx*w*.22)} {f1(y-h*.22)}Q{f1(x+sx*w*.24+q*.3)} {f1(y-h*.12)} {f1(x+sx*w*.24+q)} {f1(y-h*.03)}',stroke=dk,sw=h*.05); s.path(f'M{f1(x+sx*w*.24+q-h*.062)} {f1(y+h*.012)}a{f1(h*.066)} {f1(h*.058)} 0 0 1 {f1(h*.135)} 0Z','#2b2f63' if not mask else '#ff6f5e')
    with s.at(x,y-h*.19,1,lean):
        s.rect(-w/2+h*.05,-bh+h*.012,w,bh,dk,r=h*.085); s.rect(-w/2,-bh,w,bh,col,r=h*.085); s.path(f'M{f1(-w/2+h*.035)} {f1(-bh*.62)}V{f1(-bh+h*.085)}q0 {f1(-h*.05)} {f1(h*.05)} {f1(-h*.05)}',stroke=lt,sw=h*.022)
        a,b,cw,ch=-w/2+h*.045,-bh+h*.05,w-h*.09,bh-h*.10; sc=f'<rect x="{f1(a)}" y="{f1(b)}" width="{f1(cw)}" height="{f1(ch)}" rx="{f1(h*.05)}"/>'; s.rect(a,b,cw,ch,'#fff4e6' if not mask else '#e6dcff',r=h*.05); inside(sc,(f'M{f1(a+cw)} {f1(b+ch*.34)}Q{f1(a+cw*.7)} {f1(b+ch*.9)} {f1(a)} {f1(b+ch*.86)}V{f1(b+ch)}H{f1(a+cw)}Z','#f3dcc4' if not mask else '#c9b8f5')); s.rect(-h*.055,b+h*.022,h*.11,h*.020,dk,r=h*.01)
        ey=-bh*.60; ex=w*.19; lx,ly=look
        if mask:
            s.path(f'M{f1(-w*.41)} {f1(ey-h*.085)}Q0 {f1(ey-h*.045)} {f1(w*.41)} {f1(ey-h*.085)}Q{f1(w*.45)} {f1(ey+h*.05)} {f1(w*.22)} {f1(ey+h*.075)}Q{f1(w*.06)} {f1(ey+h*.07)} 0 {f1(ey+h*.028)}Q{f1(-w*.06)} {f1(ey+h*.07)} {f1(-w*.22)} {f1(ey+h*.075)}Q{f1(-w*.45)} {f1(ey+h*.05)} {f1(-w*.41)} {f1(ey-h*.085)}Z','#1b1238')
            for sx in (-1,1): s.ellipse(sx*ex,ey,h*.040,h*.044,'#ffffff'); s.circle(sx*ex+lx,ey+ly,h*.022,DK)
            ln(f'M{f1(-w*.27)} {f1(ey-h*.12)}L{f1(-w*.06)} {f1(ey-h*.085)}M{f1(w*.27)} {f1(ey-h*.12)}L{f1(w*.06)} {f1(ey-h*.085)}','#1b1238',h*.022); ln(f'M{f1(-w*.13)} {f1(ey+h*.155)}Q{f1(w*.06)} {f1(ey+h*.20)} {f1(w*.20)} {f1(ey+h*.115)}',DK,h*.024)
        else:
            for sx in (-1,1): s.ellipse(sx*ex+lx,ey+ly,h*.032,h*.045,DK); s.circle(sx*ex+lx-h*.01,ey+ly-h*.017,h*.012,'#ffffff'); s.ellipse(sx*w*.32,ey+h*.075,h*.030,h*.019,'#ff9fa8',opacity=.8)
            if mouth=='smile': ln(f'M{f1(-h*.045)} {f1(ey+h*.085)}q{f1(h*.045)} {f1(h*.05)} {f1(h*.09)} 0',DK,h*.022)
            if mouth=='open': s.path(f'M{f1(-h*.05)} {f1(ey+h*.075)}H{f1(h*.05)}Q{f1(h*.045)} {f1(ey+h*.15)} 0 {f1(ey+h*.15)}T{f1(-h*.05)} {f1(ey+h*.075)}Z','#7a1f4a')
            if mouth=='o': s.ellipse(0,ey+h*.105,h*.022,h*.028,'#7a1f4a')
def parm(x1,y1,bx,by,x2,y2,h,col): s.path(f'M{f1(x1)} {f1(y1)}Q{f1(bx)} {f1(by)} {f1(x2)} {f1(y2)}',stroke=darken(col,.26),sw=h*.048)
def pglove(x,y,h): s.circle(x,y,h*.052,'#ffffff'); s.path(f'M{f1(x-h*.02)} {f1(y+h*.05)}a{f1(h*.052)} {f1(h*.052)} 0 0 0 {f1(h*.070)} {f1(-h*.044)}',stroke='#d9d3ee',sw=h*.015)
def cheater(x,y,h):
    q='#4b3aa0'; phone(x,y,h,q,mask=True,look=(h*.012,-h*.006),lean=5,legs=(-6,4)); w=h*.5
    # one finger on the lips, the envelope in the other hand
    mx,my=x+h*.025,y-h*.19-h*.80*.60+h*.165
    parm(x-w*.48,y-h*.44,x-w*.95,y-h*.20,mx-h*.02,my+h*.075,h,q); ln(f'M{f1(mx)} {f1(my+h*.06)}V{f1(my-h*.035)}','#ffffff',h*.036); pglove(mx-h*.004,my+h*.075,h)
    ex,ey=x+w*.86,y-h*.30; parm(x+w*.52,y-h*.46,x+w*.86,y-h*.52,ex+2,ey-8,h,q); envelope(ex+4,ey+12,h*.33,-10); pglove(ex+2,ey-8,h)
cheater(497,884,212)

# ------------------------------------------------------------------ the honest phones and the basket of sealed plans
def basket(x,y,w,h):
    """x,y = middle of the rim"""
    s.path(f'M{x-w*.46} {y}Q{x} {y-h*1.35} {x+w*.46} {y}',stroke='#8a5140',sw=8); s.ellipse(x,y,w/2,h*.16,'#6d3d3c')
    for dx,dy,r in ((-w*.26,-6,-24),(w*.24,-8,20),(0,-20,-4),(-w*.10,2,-12),(w*.14,4,10)): envelope(x+dx,y+dy,w*.42,r)
    d=f'M{x-w/2} {y}Q{x} {y+h*.30} {x+w/2} {y}L{x+w*.40} {y+h*.92}Q{x} {y+h*1.10} {x-w*.40} {y+h*.92}Z'; s.path(d,'#e0a45c')
    def weave():
        for j in range(5):
            for i in range(9): 
                if (i+j)%2: X=x-w/2+i*w/8; s.path(f'M{f1(X-w*.055)} {f1(y+h*(.20+j*.18))}q{f1(w*.055)} {f1(h*.08)} {f1(w*.11)} 0',stroke='#b97a3f',sw=h*.09)
        s.path(f'M{x+w*.22} {y}H{x+w/2}V{y+h*1.1}H{x+w*.12}Q{x+w*.26} {y+h*.5} {x+w*.22} {y}Z','#8a5140',opacity=.35)
    inside(d,weave); s.path(f'M{x-w/2} {y}Q{x} {y+h*.30} {x+w/2} {y}',stroke='#f5cd8c',sw=11)
def pulley(x,y,y2):
    a=W(U_L,V_F,-.06); s.path(f'M{f1(a[0]+30)} {f1(a[1]+2)}L{x-6} {y-20}',stroke='#a8653f',sw=16); s.path(f'M{f1(a[0]+30)} {f1(a[1]-2)}L{x-6} {y-24}',stroke='#d08a55',sw=6)
    s.line(x,y,x,y2,'#f5dcae',7); s.line(x+2.4,y,x+2.4,y2,'#c9a06a',2.4); s.circle(x,y,17,'#3d4680'); s.circle(x,y,8,'#ffc93c'); s.path(f'M{x} {y-24}V{y}',stroke='#232a55',sw=6)
BXX,BXY=316,676
pulley(BXX,530,BXY-52); 
def hold_up(x,y,h,col,tx,ty,rot,**k):
    """a phone that lifts its envelope with both hands to tx,ty"""
    phone(x,y,h,col,**k); w=h*.5; e=h*.36; parm(x-w*.48,y-h*.52,x-w*.80,y-h*.86,tx-e*.42,ty+6,h,col); parm(x+w*.52,y-h*.52,x+w*.92,y-h*.80,tx+e*.42,ty+6,h,col); envelope(tx,ty,e,rot); pglove(tx-e*.44,ty+6,h); pglove(tx+e*.44,ty+6,h)
def carry(x,y,h,col,**k):
    phone(x,y,h,col,**k); w=h*.5; e=h*.36; tx,ty=x+2,y-h*.33; parm(x-w*.48,y-h*.50,x-w*.86,y-h*.30,tx-e*.44,ty+4,h,col); parm(x+w*.52,y-h*.50,x+w*.92,y-h*.30,tx+e*.44,ty+4,h,col); envelope(tx,ty,e,-3); pglove(tx-e*.45,ty+4,h); pglove(tx+e*.45,ty+4,h)
carry(74,836,176,'#ff9db4',mouth='smile',look=(3,-2),legs=(-4,8))
basket(BXX,BXY,142,96)
hold_up(206,902,204,'#ff6f5e',214,672,-8,mouth='open',look=(4,-4),legs=(-4,4))
carry(92,960,200,'#8f7bff',mouth='smile',look=(4,-3),legs=(-8,10))

# ------------------------------------------------------------------ the two cars: one model, with and without the stripe
def car(cx,cy,k,stripe=False,tilt=0):
    """cx,cy = ground point under the middle. Front looks to the lower right. Local axes: x = to the front, y = up, z = to the near (left) side"""
    def q(x,y,z): return (cx+k*(.80*x-.60*z),cy+k*(.26*x+.346*z-.90*y))
    Q=lambda pts: [q(*p) for p in pts]
    def shape(pts,col,close=True,r=0,**o): d=P(Q(pts),close); s.path(d,col,stroke=col if r else None,sw=r,**o)
    def soft(pts,col,**o): s.path(curve(Q(pts),close=True),col,**o)
    T0,T1,T2,T3='#ffe690','#ffd34a','#f7b02c','#d98620'           # lit top, lit side, shaded front, dark
    ST,SF='#e8354f','#b3214a'
    y=lambda v: v
    # shadow
    s.poly(Q([(1.55,0,.62),(1.55,0,-.95),(-1.05,0,-.95),(-1.42,0,.2),(-1.30,0,.78),(1.25,0,.78)]),DK,opacity=.34)
    # far wheels, just peeping out
    for x in (.80,): s.ellipse(*q(x,.24,-.55),.17*k,.23*k,'#141830')
    # body: near side with wheel arches
    def arch(xc,r=.315,n=9): return [(xc-r*cos(math.pi*i/n),.25+r*sin(math.pi*i/n),.66) for i in range(n+1)]
    side=[(-1.24,.30,.64),(-1.30,.52,.64),(-1.22,.74,.63),(-.92,.83,.61),(.52,.82,.61),(1.02,.75,.62),(1.24,.62,.62),(1.29,.42,.62),(1.27,.28,.62)]
    low=[(1.10,.25,.66)]+arch(.80)[::-1]+[(.0,.24,.66)]+arch(-.80)[::-1]+[(-1.16,.26,.66)]
    # underbody dark
    shape([(-1.2,.2,.55),(1.22,.2,.55),(1.25,.2,-.55),(1.25,.45,-.55),(1.25,.45,.6),(-1.2,.45,.6)],'#1b2140')
    # front face
    front=[(1.27,.27,.62),(1.30,.44,.63),(1.24,.63,.60),(1.24,.65,-.58),(1.30,.44,-.62),(1.27,.27,-.60)]
    # hood and deck (top surface of the body)
    top=[(-1.22,.74,.60),(-.92,.84,.58),(.52,.83,.58),(1.02,.76,.58),(1.25,.63,.56),(1.27,.62,.40),(1.27,.62,-.40),(1.25,.63,-.56),(1.02,.76,-.60),(.52,.83,-.61),(-.92,.84,-.61),(-1.22,.74,-.60)]
    shape(top,T0,r=.05*k)
    d_side=P(Q(side+low)); s.path(d_side,T1,stroke=T1,sw=.04*k)
    inside(d_side,(P(Q([(-1.4,.47,.66),(1.4,.40,.66),(1.4,.0,.66),(-1.4,.0,.66)])),T2),(P(Q([(-1.3,.70,.66),(1.3,.60,.66)]),False),'none',dict(stroke=T0,sw=.035*k)))
    shape(front,T2,r=.05*k)
    # stripes: over deck, hood and nose
    if stripe:
        for z0,z1 in ((.30,.075),(-.075,-.30)):
            shape([(-1.20,.755,z0),(-.92,.845,z0),(-.92,.845,z1),(-1.20,.755,z1)],ST); shape([(.50,.835,z0),(1.02,.765,z0),(1.262,.632,z0),(1.262,.632,z1),(1.02,.765,z1),(.50,.835,z1)],ST); shape([(1.262,.632,z0),(1.318,.44,z0),(1.29,.275,z0),(1.29,.275,z1),(1.318,.44,z1),(1.262,.632,z1)],SF)
    # lights, bumper
    for z in (.47,-.47):
        x_,y_=q(1.30,.50,z); s.ellipse(x_,y_,.105*k,.125*k,T3); s.ellipse(x_,y_,.085*k,.105*k,'#fffbe6'); s.ellipse(x_+.02*k,y_+.02*k,.045*k,.06*k,'#ffe28a')
    shape([(1.325,.30,.64),(1.325,.30,-.64),(1.325,.20,-.64),(1.325,.20,.64)],'#dfe8f2',r=.035*k); shape([(1.33,.245,.60),(1.33,.245,-.64)],'none',False); s.line(*q(1.33,.215,.62),*q(1.33,.215,-.62),'#9fb0c6',.04*k)
    # cabin
    ws=[(.52,.82,.555),(.52,.82,-.555),(.12,1.27,-.44),(.12,1.27,.44)]; sd=[(.52,.82,.575),(.10,1.28,.455),(-.62,1.28,.455),(-.98,.83,.575)]; rf=[(.14,1.285,.45),(.14,1.285,-.45),(-.62,1.285,-.45),(-.62,1.285,.45)]
    shape(sd,T1,r=.05*k); shape(ws,T2,r=.05*k); shape(rf,T0,r=.085*k)
    GL,GL2,GL3='#1f5873','#3f8fa8','#a9e4ea'
    w1=[(.455,.86,.485),(.455,.86,-.485),(.145,1.215,-.40),(.145,1.215,.40)]; shape(w1,GL); inside(P(Q(w1)),(P(Q([(.455,.86,.30),(.455,.86,.02),(.145,1.215,.16),(.145,1.215,.36)])),GL2),(P(Q([(.455,.86,-.08),(.455,.86,-.17),(.145,1.215,-.02),(.145,1.215,.05)])),GL2))
    w2=[(.40,.87,.585),(.085,1.215,.49),(-.20,1.215,.49),(-.20,.87,.585)]; w3=[(-.28,.87,.585),(-.28,1.215,.49),(-.58,1.215,.49),(-.84,.87,.585)]
    for w,g in ((w2,((.30,.87),(.10,1.10),(.04,1.215),(-.06,1.215),(.12,.87))),(w3,((-.45,.87),(-.45,1.215),(-.52,1.215),(-.60,.87)))): shape(w,GL); inside(P(Q(w)),(P(Q([(a,b,.55) for a,b in g])),GL3,dict(opacity=.55)))
    if stripe:
        for z0,z1 in ((.28,.075),(-.075,-.28)): shape([(.165,1.30,z0),(-.64,1.30,z0),(-.64,1.30,z1),(.165,1.30,z1)],ST)
    s.line(*q(.08,1.31,.40),*q(-.55,1.31,.40),'#fff6cf',.03*k)
    # door line and handle, side mirror
    ln(P(Q([(.44,.80,.665),(.40,.36,.665)]),False),T3,.018*k); ln(P(Q([(-.24,.80,.665),(-.26,.34,.665)]),False),T3,.018*k); s.line(*q(-.05,.66,.67),*q(-.16,.66,.67),'#fff6cf',.035*k)
    x_,y_=q(.42,.90,.70); s.ellipse(x_,y_,.075*k,.06*k,T2); 
    # near wheels
    for xc in (.80,-.80):
        el=lambda r,z=.66: P([q(xc+r*cos(t),.25+r*sin(t),z) for t in np.linspace(0,2*math.pi,28,endpoint=False)])
        s.path(P([q(xc+.325*cos(t),.25+.325*sin(t),.64) for t in np.linspace(0,math.pi,16)]),'#0f1428'); s.path(el(.255,.60),'#0f1428'); s.path(el(.255),'#20264a'); s.path(el(.155),'#e8eef6'); s.path(el(.115),'#b7c4d6'); s.path(el(.05),'#5f6f8c')
car(1052,800,86,False)
car(1392,886,150,True)
s.save('/home/user/sky-book/art/cornell-shmatikov-2.svg')
