import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# Orchard. The barrel = what the chatbot learned long ago. The tree = the web. A child asks a question; Chip lines up ten
# facts (apples) by date, oldest at the far end, freshest right next to the question.
s=Scene('virginia-tech-vu-1','spring',title='Ten apples in a row, from the oldest to the freshest',
  desc='In a sunny orchard, Chip, a violet computer chip in a straw hat, sets a huge shiny red apple at the end of a row of ten apples on a long table. The row runs from a small, brown, wrinkled apple far away to the big fresh one, and each apple has a calendar tag. A child beside the freshest apple asks how old the oldest person alive is. Above hangs a giant apple tree with a sign that says The web. In the front corner stands a dusty closed barrel marked Memory, one old harvest.')
c=s.c; INK=c.ink; R=random.Random(27); cos,sin,rad,pi,exp=math.cos,math.sin,math.radians,math.pi,math.exp
PINK,YEL,VIO=c.a,c.b,c.d

# ================================================================== helpers
def smooth(P,close=False):
    """a soft line through points (Catmull-Rom)"""
    n=len(P); g=(lambda i:P[i%n]) if close else (lambda i:P[max(0,min(n-1,i))]); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if close else n-1):
        a,b,e,f=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(e[0]-a[0])/6)} {f1(b[1]+(e[1]-a[1])/6)} {f1(e[0]-(f[0]-b[0])/6)} {f1(e[1]-(f[1]-b[1])/6)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if close else '')
def fadeR(col,o0,mid=.55,k=.5,o1=0):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*k:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></radialGradient>'); return f'url(#{i})'
def fadeL(col,o0,o1,x1=0,y1=0,x2=0,y2=1):
    i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
@contextlib.contextmanager
def clipto(d):
    cp=s.clip(d if d[0]=='<' else f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def hole(d,x,y,rx,ry,fill,op=None):
    """fills d except for an ellipse: a crescent of shade"""
    s.raw(f'<path fill-rule="evenodd" fill="{fill}"'+(f' opacity="{op}"' if op else '')+f' d="{d}M{f1(x-rx)} {f1(y)}a{f1(rx)} {f1(ry)} 0 1 0 {f1(2*rx)} 0a{f1(rx)} {f1(ry)} 0 1 0 {f1(-2*rx)} 0Z"/>')
def stops(t,*L):
    """colour at t (0..1) on a ramp of (position, colour)"""
    for (a,p),(b,q) in zip(L,L[1:]):
        if t<=b: return mix(p,q,(t-a)/(b-a))
    return L[-1][1]
def define(d): i=s._id('u'); s.defs.append(f'<path id="{i}" d="{d}"/>'); return i
def use(i,fill,x,y,k=1,rot=0,op=None,ky=None): s.raw(f'<use href="#{i}" fill="{fill}" transform="translate({f1(x)} {f1(y)}) rotate({f1(rot)}) scale({k:.2f} {ky if ky is not None else k:.2f})"'+(f' opacity="{op}"' if op else '')+'/>')
def puff(x,y,r,n=13,j=.10,b=.62,rs=R,ry=.92):
    """a leafy blob: a ring of round bumps"""
    a0=rs.uniform(0,6); P=[(x+r*(1+rs.uniform(-j,j))*cos(a0+2*pi*i/n),y+r*ry*(1+rs.uniform(-j,j))*sin(a0+2*pi*i/n)) for i in range(n)]; d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for a,e in zip(P,P[1:]+P[:1]): q=f1(math.dist(a,e)*b); d+=f'A{q} {q} 0 0 1 {f1(e[0])} {f1(e[1])}'
    return d+'Z'
def sc(d,k):
    """scale the numbers of a path that is drawn for size 1"""
    import re; return re.sub(r'-?\d*\.?\d+',lambda m:f1(float(m[0])*k)+' ',d)
def sparkle(x,y,r,col='#ffffff'): e=r*.13; s.path(f'M{f1(x)} {f1(y-r)}Q{f1(x+e)} {f1(y-e)} {f1(x+r)} {f1(y)}Q{f1(x+e)} {f1(y+e)} {f1(x)} {f1(y+r)}Q{f1(x-e)} {f1(y+e)} {f1(x-r)} {f1(y)}Q{f1(x-e)} {f1(y-e)} {f1(x)} {f1(y-r)}Z',col)
GL,GS='#ffffff','#cfc4ea'
def hand(x,y,k,ang,flip=False,curl=0):
    """a white glove seen from the back; its fingers point along +x before rotation, the thumb sticks up"""
    with s.at(x,y,k,ang):
        m=-1 if flip else 1; s.raw(f'<g transform="scale(1 {m})">')
        for col,o in ((GS,2.4),(GL,0)):
            s.path(f'M-2 {-8}Q6 {-24} 15 {-27}',stroke=col,sw=12+o*1.4)
            for dy,L,a in ((-11,27,-7),(-1,31,0),(9,29,6),(18,22,13)): s.raw(f'<g transform="translate(2 {dy}) rotate({a})">'); s.rect(-4,-6.2-o*.6,L+4+o*.6,12.4+o*1.2,col,r=6.2+o*.6); s.raw('</g>')
            s.ellipse(-3,3,18+o*.7,20+o*.7,col)
        s.path('M13 -6.5L25 -7.5M14 4L27 5M12 13.4L24 17',stroke=GS,sw=2.6); s.path('M-14 14Q-6 24 6 23',stroke=GS,sw=3.4); s.raw('</g>')

# ================================================================== camera: the table runs from the back left to the front right
HZ,VPX=355,-200                                    # horizon; vanishing point of the table's long side
S0,SA,S1=1/.33,1/.27,1/.155                        # front edge, line on which the apples stand, back edge
def T(p,S=None,h=1.):
    """p: along the table (big = far away), S: across it (S0 front edge .. S1 back edge), h: height below the eye (table top = 1)"""
    S=S or S0; return (800+1000*(S-p)/(S+p), HZ+2000*h/(S+p))
def D(sx,h): return (sx,HZ+h*(sx+200)/S0)           # a point on the front of the cloth at page x
def pof(sx,S=None): S=S or S0; u=(sx-800)/1000; return S*(1-u)/(1+u)
def onrow(sx): return HZ+(sx+200)/SA

# ================================================================== sky
s.rect(-2,-2,1604,520,s.grad('#2790ee','#72c8ff','#d3f4ee','#f8ffdc'))
SX,SY=98,92
d=''
for a,w in ((4,3.2),(13,4),(23,3.4),(33,4.4),(45,3.6),(57,4.6),(70,3.4),(82,4)): d+=f'M{SX} {SY}L{f1(SX+1500*cos(rad(a-w/2)))} {f1(SY+1500*sin(rad(a-w/2)))}L{f1(SX+1500*cos(rad(a+w/2)))} {f1(SY+1500*sin(rad(a+w/2)))}Z'
s.path(d,'#fff8c8',opacity=.3)
s.circle(SX,SY,190,fadeR('#fff3a0',.95)); s.circle(SX,SY,60,'#ffe04a'); s.path(f'M{SX-43} {SY}a43 43 0 0 1 30 -41',stroke='#fff8c8',sw=8)
def cloud(x,y,w,op=1):
    u=w/10; d=f'M{f1(x-5*u)} {f1(y)}a{f1(1.35*u)} {f1(1.35*u)} 0 0 1 {f1(.35*u)} {f1(-2.55*u)}a{f1(1.7*u)} {f1(1.7*u)} 0 0 1 {f1(2.4*u)} {f1(-1.5*u)}a{f1(2.3*u)} {f1(2.3*u)} 0 0 1 {f1(4.1*u)} {f1(.2*u)}a{f1(1.6*u)} {f1(1.6*u)} 0 0 1 {f1(2.2*u)} {f1(1.7*u)}a{f1(1.1*u)} {f1(1.1*u)} 0 0 1 {f1(.1*u)} {f1(2.15*u)}Z'
    s.raw(f'<g opacity="{op}">'); s.path(d,'#ffffff')
    with clipto(d): s.path(f'M{f1(x-6*u)} {f1(y-.9*u)}q{f1(1.6*u)} {f1(1.0*u)} {f1(3.0*u)} {f1(-.1*u)}q{f1(2.0*u)} {f1(1.4*u)} {f1(4.0*u)} {f1(-.3*u)}q{f1(1.8*u)} {f1(.6*u)} {f1(4*u)} {f1(-1.6*u)}V{f1(y+u)}H{f1(x-6*u)}Z','#cfeaff')
    s.raw('</g>')
cloud(352,140,216); cloud(40,250,170)

# ================================================================== far land: hills with rows of small apple trees
def hill(pts,col,edge=None,sw=7):
    d=smooth(pts); s.path(d+'V1004H-40Z',col)
    if edge: s.path(d,stroke=edge,sw=sw)
TREE=s._id('t'); g=s.out; s.out=[]
s.rect(-2.2,6,4.4,12,'#7a4a2c'); s.circle(0,-2,13,'#2f9a4c'); s.path('M3 -14.6a13 13 0 0 1 -8 24.6a16 16 0 0 0 8 -24.6Z','#1f7d42'); s.circle(-5,-7,3.4,'#7fd65a')
for a,b in ((-6,3),(1,-7),(3,4),(-1,8),(8,-3)): s.circle(a,b,1.9,'#ff4a55')
s.defs.append(f'<g id="{TREE}">{"".join(s.out)}</g>'); s.out=g
def row(x0,x1,f,k,step):
    x=x0
    while x<x1: y=f(x); s.ellipse(x+6*k,y+1,15*k,3.6*k,'#2f8a3f',opacity=.4); s.raw(f'<use href="#{TREE}" transform="translate({f1(x)} {f1(y-17*k)}) scale({k:.2f})"/>'); x+=step*k
hill([(-40,318),(140,280),(330,304),(560,268),(820,300),(1060,270),(1300,296),(1640,268)],'#9fdfbf')
hill([(-40,350),(120,336),(300,312),(520,322),(760,340),(980,318),(1240,330),(1640,300)],s.grad('#b9ee8a','#86d862'),'#d3f7a8',6)
row(6,1100,lambda x:351+10*sin(x/170+2.6),.62,38); row(-10,1100,lambda x:371+9*sin(x/190+2.2),.86,38)
hill([(-40,392),(150,384),(380,378),(640,392),(900,384),(1200,392),(1640,372)],s.grad('#86d957','#4fbb4d'),'#b4ee80',7)

# barn
def barn(x,y,k):
    with s.at(x,y,k):
        A,B='#ff6f7d','#d8455f'; s.ellipse(30,1,120,10,'#2f8a3f',opacity=.4)
        s.poly([(40,-54),(118,-62),(118,-4),(40,0)],B); s.poly([(-6,-104),(74,-108),(130,-58),(122,-52),(40,-52),(26,-84)],'#5b41c9'); s.poly([(-6,-104),(74,-108),(94,-90),(22,-86)],'#8a6ff5')
        s.poly([(-50,0),(-50,-56),(-36,-84),(-6,-104),(24,-84),(40,-54),(40,0)],A); s.path('M-54 -54L-38 -86L-6 -107L26 -86L44 -52',stroke='#fff3e0',sw=6)
        s.rect(-26,-44,42,44,'#fff3e0'); s.rect(-22,-40,34,40,B); s.path('M-22 -40L12 0M12 -40L-22 0',stroke='#fff3e0',sw=4); s.circle(-5,-70,8,'#fff3e0'); s.circle(-5,-70,5,'#7a2440')
barn(424,368,.74)

# ================================================================== the web: a giant apple tree that arches over the table
BK,BK2,BK3='#9a5a35','#6e3a27','#c98350'
trunk=[(1384,720),(1402,600),(1408,480),(1392,372),(1350,290),(1270,232),(1160,204),(1020,190),(870,186),(720,178),(620,166),(540,160)]
back=[(540,150),(620,140),(720,146),(870,144),(1020,140),(1170,136),(1300,120),(1420,60),(1500,-40),(1650,-40),(1640,120),(1580,260),(1560,400),(1570,540),(1600,720)]
bark=smooth(trunk)+'L'+smooth(back)[1:]+'Z'
s.path(bark,s.grad('#a7643a','#9a5a35','#824629'))
with clipto(bark):
    s.path(smooth([(1650,-40),(1560,160),(1510,330),(1506,520),(1530,720)])+'L1700 720V-40Z',BK2)
    s.path(smooth([(1412,480),(1396,372),(1356,288),(1272,226),(1160,196),(1020,181),(870,177),(720,169),(600,160),(500,180)])+'L480 260L1240 300L1380 500Z',BK2)
    s.path(smooth([(1396,720),(1416,600),(1424,480),(1410,372),(1376,288)]),stroke=BK3,sw=8)
    for P in ([(1440,700),(1452,560),(1446,430),(1424,330)],[(1480,640),(1484,500),(1474,380),(1452,270)],[(1462,300),(1440,220),(1380,170)],[(1200,170),(1050,166),(960,162)],[(900,164),(800,162),(720,162)]): s.path(smooth(P),stroke='#713d28',sw=6)
s.ellipse(1470,470,15,24,'#5a2d20'); s.path('M1456 482a16 26 0 0 1 4 -34',stroke=BK3,sw=5)

# ladder with a picking basket
def ladder(x0,y0,x1,y1,w0,w1,n):
    W1,W2,W3='#ffcf7d','#e39a45','#fff0c0'
    f=lambda t,m:(x0+(x1-x0)*t+m*(w0+(w1-w0)*t)/2,y0+(y1-y0)*t)
    for i in range(n): t=(i+.6)/n; a,b=f(t,-1),f(t,1); s.line(a[0],a[1]+3,b[0],b[1]+3,'#b06a2c',11); s.line(*a,*b,W1,8)
    for m in (-1,1): a,b=f(0,m),f(1,m); s.line(a[0]+3,a[1],b[0]+3,b[1],W2,15); s.line(*a,*b,W1,10)
ladder(556,470,604,86,96,70,8)

LEAF=define('M0 0C5 -9 17 -11 29 -1C18 9 7 9 0 0Z')
G=('#17713b','#23893f','#35a548','#5cc552','#93e368')
def clump(x,y,r,seed,ry=.9):
    q=random.Random(seed)
    s.path(puff(x+r*.05,y+r*.10,r*1.03,17,.07,.60,q,ry),G[0]); s.path(puff(x-r*.04,y-r*.03,r*.93,15,.07,.60,q,ry),G[1]); s.path(puff(x-r*.14,y-r*.17,r*.72,13,.08,.60,q,ry),G[2])
    s.path(puff(x-r*.24,y-r*.32,r*.42,10,.10,.60,q,ry),G[3])
    for _ in range(int(r/5)):
        a=q.uniform(0,2*pi); z=r*q.uniform(.35,1.02); k=q.uniform(.75,1.15); X,Y=x+z*cos(a),y+z*ry*sin(a); up=(-cos(a)-sin(a))*.7*z/r
        use(LEAF,G[max(0,min(4,int(2+up*2.1+q.uniform(-.5,.9))))],X,Y,k,math.degrees(a)+q.uniform(-50,50))
for i,(x,y,r) in enumerate(((1560,330,92),(1500,60,170),(560,104,92),(1330,44,130),(690,56,120),(1170,30,120),(850,40,128),(1010,26,124),(1590,190,120),(620,24,96),(1440,150,70))): clump(x,y,r,40+i)

# apples that still hang in the tree: fresh ones and old ones
def outline(r,w=0,q=None):
    """an apple shape; w = how wrinkled (0..1)"""
    K=((0,.77),(12,.86),(26,.985),(45,1.06),(68,1.065),(92,1.02),(118,.975),(145,.955),(163,.965),(180,.895)); P=[]; n=40; ph=[q.uniform(0,6) for _ in range(4)] if q else [0]*4
    for i in range(n):
        a=360*i/n; u=a if a<=180 else 360-a
        for (u0,v0),(u1,v1) in zip(K,K[1:]):
            if u<=u1: h=(u-u0)/(u1-u0); h=h*h*(3-2*h)*.5+h*.5; v=v0+(v1-v0)*h; break
        t=rad(a); v*=1+.014*sin(t+.6)+w*(.05*sin(3*t+ph[0])+.040*sin(6*t+ph[1])+.036*sin(10*t+ph[2])-.03); P.append((v*r*sin(t)*(1-.05*w),-v*r*cos(t)*(1-.11*w)))
    return P
SHAPE='M-.70 -.18C-.72 -.46 -.60 -.70 -.40 -.80C-.33 -.82 -.29 -.77 -.34 -.71C-.46 -.58 -.50 -.42 -.52 -.18C-.53 -.06 -.68 -.06 -.70 -.18Z'
import re
def sc(d,k): return re.sub(r'-?\d*\.\d+|-?\d+',lambda m:f1(float(m[0])*k),d)
def apple(x,y,r,age,seed=0,tilt=0,stem=True,detail=2):
    q=random.Random(seed); w=max(0,min(1,1.05-1.35*age))**1.35; body=smooth(outline(r,w,q),True)
    col=stops(age,(0,'#855432'),(.16,'#95502f'),(.34,'#b5492e'),(.56,'#d03a30'),(.80,'#e82f34'),(1,'#fb233b')); dk=darken(col,.30)
    with s.at(x,y,1,tilt):
        s.path(body,s.rgrad(mix(col,'#ffb35a',.42 if age>.3 else .25),col,darken(col,.12),cx=.34,cy=.30,r=.76))
        with clipto(body):
            if age>.5:                                                                    # fine streaks that follow the round shape
                d=''; m=9 if detail>1 else 5
                for i in range(m):
                    u=-.9+1.8*(i+q.uniform(.1,.9))/m; e=q.uniform(.45,.75); a=r*.045*q.uniform(.7,1.3); bx=u*r; X=lambda h,o:bx*sin(rad(90*min(1,(h+1.0)/.95)))+o
                    d+=f'M{f1(X(-.72,0))} {f1(-.72*r)}Q{f1(X(-.3,a*1.6))} {f1(-.3*r)} {f1(X(e-.4,0))} {f1((e-.35)*r)}Q{f1(X(-.3,-a))} {f1(-.3*r)} {f1(X(-.72,0))} {f1(-.72*r)}Z'
                s.path(d,mix(col,'#ffb84d',.5),opacity=round(.18+.34*age**2,2))
            hole(f'M{f1(-1.3*r)} {f1(-1.3*r)}H{f1(1.3*r)}V{f1(1.3*r)}H{f1(-1.3*r)}Z',-.17*r,-.15*r,1.06*r,1.05*r,dk,.62)
            if w>.12:                                                                      # wrinkles, bruises
                d=''
                for i in range(int(6+9*w)):
                    u=q.uniform(-.80,.74); h=q.uniform(-.55,.45); L=q.uniform(.16,.38); X=lambda v:u*sin(rad(90*min(1,(1.05-abs(v+.05)*.55)))); z=q.uniform(-.10,.10)
                    d+=f'M{f1(u*(1-.35*h*h)*r)} {f1(h*r)}q{f1((z+.05*(1 if u>0 else -1))*r)} {f1(L*.5*r)} {f1(z*.4*r)} {f1(L*r)}'
                s.path(d,stroke=darken(col,.38),sw=max(1.5,r*.042),opacity=round(min(.9,w*1.5),2))
                d=''.join(f'M{f1(u*r)} {f1(-.70*r)}Q{f1(u*1.6*r)} {f1(-.62*r)} {f1(u*2.0*r)} {f1((-.40+.1*abs(u))*r)}' for u in (-.30,-.16,.14,.30)); s.path(d,stroke=darken(col,.38),sw=max(1.5,r*.042),opacity=round(min(.9,w*1.4),2))
                for i in range(3): a,b=q.uniform(-.6,.5)*r,q.uniform(-.3,.6)*r; s.ellipse(a,b,r*q.uniform(.08,.15),r*q.uniform(.06,.11),darken(col,.45),opacity=round(min(.7,w*1.1),2))
            if age>.55: s.path(''.join(f'M{f1(a)} {f1(b)}h.1' for a,b in ((q.uniform(-.7,.7)*r,q.uniform(-.5,.8)*r) for _ in range(16 if detail>1 else 7))),stroke='#ffd59a',sw=max(1.8,r*.028),opacity=.75)
            s.path(sc('M.40 .84C.68 .68 .88 .38 .93 -.02C1.02 .42 .78 .82 .40 .84Z',r),lighten(col,.4),opacity=.32)
        s.ellipse(0,-.80*r,.25*r,.075*r,darken(col,.42)); s.ellipse(0,-.78*r,.16*r,.042*r,stops(age,(0,'#5a3a22'),(.6,'#8a5a2a'),(1,'#d8b23c')))
        if stem:
            g=stops(age,(0,'#6b4a2c'),(.5,'#7a4d28'),(1,'#7d4a26')); s.path(sc('M-.01 -.78Q.00 -1.00 .11 -1.17',r),stroke=darken(g,.25),sw=max(3,r*.095)); s.path(sc('M-.02 -.78Q-.01 -1.00 .10 -1.17',r),stroke=g,sw=max(2,r*.06))
        if age>.35: s.path(sc(SHAPE,r),'#ffffff',opacity=round(.15+.7*age**2,2)); s.ellipse(-.60*r,.10*r,.05*r,.075*r,'#ffffff',opacity=round(.6*age,2))
    return col
def leaf(x,y,L,rot,col='#4cc04f'):
    with s.at(x,y,L/100,rot): s.path('M0 0C10 -34 52 -46 100 -14C74 22 26 30 0 0Z',col); s.path('M0 0C30 -4 60 -10 100 -14C74 22 26 30 0 0Z',darken(col,.22)); s.path('M4 -1C32 -8 62 -13 88 -14',stroke=lighten(col,.45),sw=5)
for x,y,r,a,sd in ((612,92,19,1,21),(742,60,21,.95,22),(858,104,18,.9,23),(1000,84,20,1,24),(1400,44,21,1,26),(1478,112,20,.62,27),(1548,60,23,1,28),(1552,236,22,.96,29),(1590,322,21,.9,30),(520,98,17,.5,31),(936,30,18,.55,32),(690,122,16,.7,33)):
    apple(x,y,r,a,sd,R.randint(-18,18),detail=1)
    for _ in range(2): use(LEAF,G[R.choice((2,3))],x+R.uniform(-r,r*.4),y+R.uniform(.2,.9)*r,.95,R.uniform(-60,60))
for x,y,r,a,sd,L in ((540,216,26,1,3,26),(738,206,23,.05,5,24),(966,216,26,.92,7,28),(1406,262,30,1,9,40),(1512,452,28,.55,12,36)):
    s.path(f'M{x} {f1(y-r)}q-4 {f1(-L*.6)} 3 {-L}',stroke='#5c3a22',sw=5); apple(x,y,r,a,sd,detail=1)
    if a>.5: leaf(x+2,y-r-3,26,-24)

# ------------------------------------------------------------------ the sign: a search box that hangs from the limb
def rope(x0,y0,x1,y1): s.line(x0+2,y0+2,x1+2,y1+2,'#8a5a2a',8); s.line(x0,y0,x1,y1,'#ffdf9a',5)
rope(690,170,694,262); rope(908,180,904,262)
with s.at(800,304,1,-1.5):
    s.rect(-168,-39,342,92,NIGHT,r=46,opacity=.25); s.rect(-172,-46,344,92,VIO,r=46); s.rect(-163,-38,326,75,'#ffffff',r=37); s.path('M-148 6a25 25 0 0 1 22 -32',stroke='#e6dcff',sw=6)
    s.circle(-106,-6,17,'none',stroke=PINK,sw=9); s.line(-93,7,-80,20,PINK,11)
    s.label(-58,0,'The web',size=52,anchor='start',color=INK,weight=800)
s.circle(694,262,9,'#ffcf7d'); s.circle(904,262,9,'#ffcf7d')

# ================================================================== Chip behind the table (body only, the arms follow later)
RAD=[36*(158/36)**(i/9) for i in range(10)]; CXS=[172.]
for a,b in zip(RAD,RAD[1:]): CXS.append(CXS[-1]+(a+b)*.672)
AX,AR=CXS[-1],RAD[-1]; AY=onrow(AX)-.90*AR
CX,CY,CS,CROT=AX+10,322,276,4; ck=CS/200
def cp(u,v): a=rad(CROT); return CX+ck*(u*cos(a)-v*sin(a)),CY+ck*(u*sin(a)+v*cos(a))
s.chip(CX,CY,CS,color=VIO,shoes=YEL,shadow=False,arms=False,rotate=CROT,look=(-3,6),mood='joy')
with s.at(*cp(0,-6),ck*.86,CROT-3):                    # straw hat
    H1,H2,H3='#ffd873','#eeb040','#fff0b0'
    s.path('M-152 -92C-150 -116 -90 -128 0 -128C90 -128 150 -116 152 -92C146 -72 84 -62 0 -62C-84 -62 -146 -72 -152 -92Z',H2)
    s.path('M-152 -92C-150 -116 -90 -128 0 -128C90 -128 150 -116 152 -92C128 -80 70 -76 0 -76C-70 -76 -128 -80 -152 -92Z',H1)
    s.path('M-76 -98C-80 -160 -58 -188 0 -188C58 -188 80 -160 76 -98C50 -88 -50 -88 -76 -98Z',H1); s.path('M22 -186C62 -180 80 -156 76 -98C64 -93 50 -91 36 -90C48 -130 44 -162 22 -186Z',H2)
    s.path('M-77 -124C-50 -113 50 -113 77 -124L76 -98C50 -88 -50 -88 -76 -98Z',PINK); s.path('M42 -117.5C56 -119 68 -121 77 -124L76 -98C66 -94 54 -92 42 -91Z',darken(PINK,.22))
    s.path('M-52 -170Q-30 -182 -6 -183M-60 -146Q-40 -154 -20 -156M-128 -94Q-70 -84 -10 -84M-120 -106Q-104 -112 -90 -114',stroke=H3,sw=5); s.path('M20 -84Q80 -84 128 -96M88 -113Q112 -110 128 -103',stroke='#d8942e',sw=4)

# ================================================================== the table
CL,CM,CD='#fffae3','#ffe894','#ffd04a'
PF,PN=pof(118),-.35; ST=(S1-S0)/8; HM=.80
def cells(f,P0,P1,Q0,Q1,step,qstep,on):
    d=''; i=0; p=P0
    while p<P1-1e-6:
        j=0; q=Q0
        while q<Q1-1e-6:
            if on(i,j):
                pe,qe=min(p+step,P1),min(q+qstep,Q1); d+='M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in (f(p,q),f(pe,q),f(pe,qe),f(p,qe)))+'Z'
            q+=qstep; j+=1
        p+=step; i+=1
    return d
s.poly([T(PF,S0,1.6),T(PN,S0,1.6),D(1600,2.3),D(214,2.3),D(150,2.0)],'#2c8f42')                                     # its shadow on the grass
hem=[T(PN+(PF-PN)*i/150,S0,1+HM+.04*sin(i*pi/5)) for i in range(151)]
front='M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in (T(PF,S0),T(PN,S0)))+'L'+smooth(hem)[1:]+'Z'
s.path(front,'#ffd257')
with clipto(front):
    dr=lambda p,h:T(p,S0,h); s.path(cells(dr,PN,PF,1,2.1,ST,ST/1.414,lambda i,j:i%2==0 and j%2==0),'#ffefb4'); s.path(cells(dr,PN,PF,1,2.1,ST,ST/1.414,lambda i,j:i%2==1 and j%2==1),'#f5b92f')
    d=''; p=PN
    while p<PF: z=ST*.42; d+='M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in (T(p,S0),T(p+.02,S0),T(p+z,S0,2.1),T(p-z*.3,S0,2.1)))+'Z'; p+=ST*2.5
    s.path(d,'#b86a00',opacity=.17)
top=[T(PF,S0),T(PN,S0),T(PN,S1),T(PF,S1)]; s.poly(top,CM)
s.path(cells(T,PN,PF,S0,S1,ST,ST,lambda i,j:i%2==0 and j%2==0),CL); s.path(cells(T,PN,PF,S0,S1,ST,ST,lambda i,j:i%2==1 and j%2==1),CD)
a,b=T(PF,S0),T(PN,S0); s.line(*a,*b,'#fffdf0',5)

# time runs along the cloth: a ribbon that ends in an arrow
hc=1.23; xa,xb,xt=140,1006,1138; UL,LL=D(xa,1.06),D(xa,1.50); UR,LR=D(xb,1.10),D(xb,1.36); NK=D(xa+22,1.28); u2,l2,tp=D(xb,1.03),D(xb,1.43),D(xt,hc)
rib=[UL,UR,u2,tp,l2,LR,LL,NK]; s.poly([(x+4,y+7) for x,y in rib],'#a35c00',opacity=.35); s.poly(rib,'#4c2ec2'); s.poly([UL,UR,u2,(tp[0]-4,tp[1]-3),(l2[0],l2[1]-7),(LR[0],LR[1]-6),(LL[0],LL[1]-4),NK],'#6848e6')
for (p0,p1,o0,o1) in ((UL,UR,7,11),(LL,LR,-10,-17)): s.path(f'M{f1(p0[0]+14)} {f1(p0[1]+o0+5)}L{f1(p1[0]+4)} {f1(p1[1]+o1+1)}',stroke='#b9a4ff',sw=3.2,dash='11 9',cap='butt')
def ontable(sx,h,t,size,stretch=1):
    x,y=D(sx,h); s.raw(f'<g transform="matrix({stretch} {h/S0*stretch:.3f} 0 1 {f1(x)} {f1(y)})">'); s.label(0,0,t,size=size,color='#ffffff',weight=800,halo='#6848e6'); s.raw('</g>')
ontable(246,1.275,'Oldest',36); ontable(866,1.232,'Freshest',66)

# ================================================================== the row of ten
def calendar(x,y,w,rot,age,k):
    """a paper tag with a tiny calendar; the marked day moves on from tag to tag"""
    pap=stops(age,(0,'#cfae74'),(.35,'#e8d3a0'),(.7,'#fff6df'),(1,'#ffffff')); hd=stops(age,(0,'#8a7a86'),(.4,'#5f86b8'),(1,'#1f86f0')); h=w*1.02
    with s.at(x,y,1,rot):
        s.rect(-w/2+w*.05,w*.07,w,h,NIGHT,r=w*.1,opacity=.3); s.rect(-w/2,0,w,h,pap,r=w*.1); s.path(f'M{f1(-w/2)} {f1(h*.30)}V{f1(w*.1)}a{f1(w*.1)} {f1(w*.1)} 0 0 1 {f1(w*.1)} {f1(-w*.1)}H{f1(w*.4)}a{f1(w*.1)} {f1(w*.1)} 0 0 1 {f1(w*.1)} {f1(w*.1)}V{f1(h*.30)}Z',hd)
        for m in (-.24,.24): s.rect(m*w-w*.04,-w*.09,w*.08,w*.22,'#ffffff',r=w*.04)
        n,mm=5,3; u=w*.155; d=''; X=lambda i:-w/2+w*.075+i*w*.175; Y=lambda j:h*.38+j*w*.185
        for j in range(mm):
            for i in range(n):
                if j*n+i!=k: d+=f'M{f1(X(i))} {f1(Y(j))}h{f1(u*.9)}v{f1(u*.9)}h{f1(-u*.9)}Z'
        s.path(d,mix(pap,'#7d8fc0',.42)); i,j=k%n,k//n; s.rect(X(i)-u*.14,Y(j)-u*.14,u*1.2,u*1.2,stops(age,(0,'#7d3b2c'),(.5,'#e0453a'),(1,'#ff2f62')),r=u*.3)
        if age<.4: s.poly([(w*.5+1,h+1),(w*.5+1,h*.72),(w*.26,h+1)],'#7a4a2a',opacity=.0)
def tied(x,y,r,age,k,tilt=0,side=-1,at_=.52):
    tx,ty=x+side*r*at_,y+r*.02; a=rad(tilt); sx,sy=x+r*(.09*cos(a)+1.12*sin(a)),y+r*(.09*sin(a)-1.12*cos(a)); w=r*.66
    s.path(f'M{f1(sx)} {f1(sy+r*.1)}Q{f1(x+side*r*.42)} {f1(y-r*1.02)} {f1(tx)} {f1(ty)}',stroke=stops(age,(0,'#e0c48a'),(1,'#ffffff')),sw=max(2,r*.035)); calendar(tx,ty,w,side*-6+3*sin(k*2.1),age,k); s.circle(tx,ty+w*.0,max(1.6,r*.03),'#ffffff')
TILT=[-14,8,-7,10,-6,7,-5,5,-4,6]
for i,(x,r) in enumerate(zip(CXS,RAD)):
    age=i/9; y=onrow(x)-(.80 if i<2 else .84 if i<4 else .87)*r; yb=onrow(x)
    s.ellipse(x+r*.34,yb-r*.02,r*1.02,r*.17,'#a45a00',opacity=.36)
    if i<9:
        apple(x,y,r,age,100+i,TILT[i])
        if i>5: a=rad(TILT[i]); leaf(x+r*(.03*cos(a)+.98*sin(a)),y-r*.98*cos(a),r*.62,-28+TILT[i],('#7fae3c','#5fb545','#46bf4d')[i-6])
        tied(x,y,r,age,5+i,TILT[i])

# ================================================================== the freshest apple, in Chip's arms
VD=darken(VIO,.12); W=17*ck
def limb(P,w=W,col=VD): d=smooth(P); s.path(d,stroke=darken(col,.22),sw=w+3); s.path(d,stroke=col,sw=w)
apple(AX,AY,AR,1,7,-5); a=rad(-5); leaf(AX+AR*(.05*cos(a)+.98*sin(a)),AY-AR*.93,104,6,'#45c950')
for a,b,k in ((.50,-.40,.062),(.36,-.60,.040),(.52,.34,.055),(.26,.70,.045),(.28,-.02,.035),(-.30,.80,.035)):       # dew
    X,Y,Z=AX+a*AR,AY+b*AR,k*AR; s.ellipse(X+Z*.25,Y+Z*.5,Z*1.05,Z*1.2,'#a80f2c',opacity=.45); s.ellipse(X,Y,Z,Z*1.18,'#ffd3da'); s.ellipse(X+Z*.15,Y+Z*.3,Z*.72,Z*.75,'#ff8596'); s.circle(X-Z*.3,Y-Z*.45,Z*.32,'#ffffff')
tied(AX,AY,AR,1,14,-5,at_=.26)
for x,y,r in ((AX+AR*1.02,AY-AR*.98,30),(AX+AR*1.26,AY-AR*.62,17),(AX-AR*.86,AY-AR*.96,15)): sparkle(x,y,r,'#fffbe0')
lh=(AX-AR*1.0,AY+AR*.34); rh=(AX+AR*1.00,AY-AR*.12)
sl,sr=cp(-97,20),cp(97,20)
limb([sl,(sl[0]-66,sl[1]+66),(sl[0]-84,sl[1]+150),(lh[0]-18,lh[1]-10)]); hand(lh[0]+4,lh[1],1.42,14)
limb([sr,(sr[0]+58,sr[1]+34),(sr[0]+76,sr[1]+104),(rh[0]+16,rh[1]-8)]); hand(rh[0]-4,rh[1],1.42,166,flip=True)

# ================================================================== the child with the question
def bubble(x,y,w,h,tip,lines,size):
    for dx,dy,col,op in ((6,10,NIGHT,.24),(0,0,'#ffffff',None)):
        s.raw(f'<g transform="translate({dx} {dy})"'+(f' opacity="{op}"' if op else '')+'>'); s.rect(x-w/2,y-h/2,w,h,col,r=34); X=x+w/2-10; s.path(f'M{f1(X)} {f1(y-h*.30)}C{f1(X+18)} {f1(y-h*.28)} {f1(tip[0]-16)} {f1(tip[1]-8)} {f1(tip[0])} {f1(tip[1])}C{f1(tip[0]-14)} {f1(tip[1]+16)} {f1(X+16)} {f1(y+h*.06)} {f1(X)} {f1(y+h*.10)}Z',col); s.raw('</g>')
    for i,l in enumerate(lines): s.label(x,y+(i-(len(lines)-1)/2)*size*1.14,l,size=size,color=INK,weight=800)
def child(x,y,k):
    SK,SK2,HR,HR2='#9a6040','#7a4630','#3a2030','#573349'
    with s.at(x,y,k):
        s.path('M-86 260C-92 170 -64 118 -10 104L56 102C112 116 136 170 132 260Z',PINK); s.path('M40 102L56 102C112 116 136 170 132 260H70C84 200 78 140 40 102Z',darken(PINK,.22)); s.path('M-70 170C-62 142 -44 122 -18 113',stroke='#ffb3cb',sw=8)
        s.path('M-14 60L-18 108Q14 136 50 104L46 56Z',SK2)
        for a,b,r in ((92,-62,46),(20,-108,46)): s.path(puff(a,b,r,12,.05,.62,random.Random(5)),HR); s.path(puff(a-r*.22,b-r*.24,r*.55,9,.06,.62,random.Random(6)),HR2)
        s.circle(0,0,78,HR); s.path('M-76 -8C-92 -2 -98 8 -94 15C-90 22 -80 22 -76 20C-76 52 -46 78 -6 78C34 78 60 56 64 20C68 -12 44 -46 6 -52C-32 -58 -72 -46 -76 -8Z',SK)
        s.path('M-6 78C34 78 60 56 64 20C66 4 60 -14 48 -28C52 26 20 60 -34 70C-26 75 -16 78 -6 78Z',SK2,opacity=.75)
        s.path('M-80 -14C-84 -62 -40 -84 4 -80C52 -76 82 -40 78 6C76 22 72 30 66 34C62 0 44 -22 14 -28C-14 -24 -50 -26 -80 -14Z',HR); s.path('M-66 -32C-62 -56 -38 -68 -10 -70',stroke=HR2,sw=8)
        s.path('M-62 -56C-30 -88 40 -92 72 -44',stroke=YEL,sw=15); s.path('M30 -80C48 -74 62 -62 72 -44',stroke='#e0a010',sw=15)
        s.circle(54,18,14,SK); s.path('M50 12a7 7 0 1 1 2 12',stroke=SK2,sw=4)
        s.ellipse(-44,-2,8.5,12.5,NIGHT); s.circle(-47,-7,3.4,'#ffffff'); s.path('M-60 -22Q-46 -32 -32 -26',stroke=HR,sw=6); s.ellipse(-30,24,12,8,'#ff8f7a',opacity=.6)
        s.path('M-68 32C-58 30 -48 32 -38 28C-38 48 -54 56 -64 48C-68 44 -69 38 -68 32Z','#7a1f2e'); s.path('M-62 45C-56 40 -48 40 -43 42C-47 51 -57 53 -62 45Z','#ff8fa0')
child(1500,794,1.14)
bubble(1282,888,248,152,(1428,848),('How old is','the oldest','person alive?'),35)

# ================================================================== the memory: an old barrel, filled long ago
def barrel(x,y,k):
    W1,W2,W3,W4='#a98a6d','#94745a','#7c5d49','#5d4338'; IR,IR2,RU='#6f6a86','#4c4763','#b4683f'
    L=lambda v:[(-104*v+0,-168),(-128*v,-84),(-136*v,0),(-128*v,84),(-104*v,168)]
    out='M-104 -168C-140 -70 -140 70 -104 168C-70 196 70 196 104 168C140 70 140 -70 104 -168C70 -196 -70 -196 -104 -168Z'
    with s.at(x,y,k):
        s.ellipse(34,176,150,26,'#1f7a3a',opacity=.55); s.path(out,W2)
        with clipto(out):
            V=(-1,-.80,-.55,-.27,.02,.31,.58,.82,1); q=random.Random(4)
            for i,(a,b) in enumerate(zip(V,V[1:])):
                e=lambda v,h:(v*(104+32*(1-(h/168)**2)),h+26*math.sqrt(max(0,1-v*v))*(1 if h>-160 else 1)); col=(W2,W1,W1,W2,W1,W2,W3,W4)[i]
                P1=[e(a,h) for h in range(-190,215,45)]; P2=[e(b,h) for h in range(200,-195,-45)]
                s.path(smooth(P1)+'L'+smooth(P2)[1:]+'Z',col); s.path(smooth(P1),stroke=W4,sw=4)
                for _ in range(3): m=a+(b-a)*q.uniform(.3,.7); h=q.uniform(-120,110); s.path(smooth([e(m,h+z) for z in (0,16,32)]),stroke=W4 if q.random()<.6 else lighten(W1,.2),sw=3,opacity=.55)
            for h,rust in ((-128,0),(-78,1),(92,1),(146,0)):
                P1=[(v/10*(104+32*(1-(h/168)**2))*1.02,h+26*math.sqrt(max(0,1-(v/10)**2))) for v in range(-10,11)]; d='M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in P1)
                s.path(d,stroke=IR2,sw=22,cap='butt'); s.raw('<g transform="translate(0 -2)">'); s.path(d,stroke=IR,sw=16,cap='butt'); s.raw('</g>'); s.path('M'+'L'.join(f'{f1(a)} {f1(b-6)}' for a,b in P1[2:9]),stroke='#a9a5c4',sw=4,cap='round')
                for v in ((-6,-1,5) if rust else (-3,6)): a,b=P1[v+10]; s.ellipse(a,b+2,17,6,RU,opacity=.8)
                a,b=P1[8]; s.circle(a,b,4,IR2)
        s.ellipse(0,-168,104,28,W4); s.ellipse(0,-172,103,27,'#b39a80'); s.ellipse(0,-169,88,21,'#8f755f')
        with clipto('<ellipse cx="0" cy="-169" rx="88" ry="21"/>'):
            for v in (-60,-32,-3,27,58): s.line(v,-195,v*1.15,-140,'#6b5142',4)
            s.ellipse(-20,-176,74,14,'#d8c7b0',opacity=.75)                                           # dust
        s.poly([(-96,-186),(-70,-196),(98,-156),(80,-146)],'#c2a78a'); s.poly([(-96,-186),(80,-146),(80,-138),(-96,-177)],W3)   # a plank nailed across the lid
        for a,b in ((-80,-186),(82,-152)): s.circle(a,b,4,IR2)
barrel(160,806,1.0)

TUFT=define('M-22 4C-20 -8 -28 -20 -34 -26C-22 -22 -14 -12 -12 -2C-12 -16 -16 -30 -20 -38C-8 -28 -3 -14 -3 0C0 -16 4 -30 12 -42C12 -26 8 -12 7 0C12 -12 22 -22 34 -26C26 -18 20 -8 20 4Z')
TUFT2=define('M-14 3C-13 -6 -18 -14 -23 -18C-14 -15 -7 -8 -6 0C-6 -12 -5 -22 -1 -30C3 -20 4 -10 3 0C7 -8 14 -14 22 -16C16 -10 12 -4 12 3Z')
with s.at(160,806):
    # moss on the shady foot
    s.path('M-112 146C-124 118 -120 92 -108 104C-100 84 -88 108 -80 120C-70 104 -58 124 -52 140C-40 128 -30 142 -26 158L-30 196H-104Z','#6fae3e'); s.path('M-110 150C-116 126 -112 108 -106 114C-100 98 -90 116 -84 130C-74 118 -64 132 -58 148L-60 176H-100Z','#94cf52')
    s.path('M66 178C70 154 80 146 88 156C94 142 104 148 108 160L104 172L84 192Z','#6fae3e')
    # the sign
    with s.at(2,8,1,-3):
        s.path('M-116 -58L112 -62L118 -20L114 58L-60 62L-118 56L-114 6Z','#3a2430',opacity=.35); s.path('M-120 -66L108 -70L114 -28L110 50L74 52L66 46L58 53L-122 48L-117 -2Z','#f3dcae'); s.path('M-120 -66L108 -70L114 -28L110 50L74 52L66 46L58 53L40 53C74 20 96 -20 100 -68L108 -70Z','#dcbb82',opacity=.7)
        s.path('M-120 -66L-96 -67L-118 -42Z','#c89f68'); s.circle(-102,-52,5,'#5a4a5c'); s.circle(94,-56,5,'#5a4a5c')
        s.label(-4,-28,'Memory',size=54,color='#4a2433',weight=800); s.label(-5,20,'one old harvest',size=31,color='#4a2433',weight=700)
    # ivy
    s.path('M-150 190C-128 150 -146 110 -126 70C-112 40 -132 2 -118 -40C-108 -70 -122 -96 -104 -128C-96 -146 -78 -150 -66 -142',stroke='#1f7a3a',sw=6)
    for x,y,k,r in ((-142,150,1.0,200),(-126,122,.9,-20),(-140,92,1.05,190),(-118,72,.95,35),(-132,28,1.0,200),(-124,-12,.9,-75),(-128,-52,1.0,190),(-104,-92,.95,-50),(-116,-126,.9,210),(-74,-152,.95,-20),(-52,-138,.8,30)):
        with s.at(x,y,k,r): s.path('M0 0C2 -10 6 -14 12 -13C12 -20 20 -24 26 -17C34 -18 38 -10 34 -4C38 4 32 12 24 10C18 16 10 12 10 7C5 8 1 5 0 0Z','#2f9a45'); s.path('M0 0L34 -4C38 4 32 12 24 10C18 16 10 12 10 7C5 8 1 5 0 0Z','#1f7a3a'); s.path('M2 0L28 -4',stroke='#8fd870',sw=2.4)
    # dry leaves on the lid
    for x,y,r,q in ((-46,-178,20,'#d98a3a'),(10,-170,-150,'#b5622c'),(44,-184,60,'#e6a640')): use(LEAF,q,x,y,1.0,r)
def mushroom(x,y,k,q='#c9a2e8'):
    with s.at(x,y,k): s.path('M-7 0C-5 -14 -6 -22 -7 -30H8C6 -20 7 -10 9 0Z','#fff1d8'); s.path('M2 -30H8C6 -20 7 -10 9 0H2Z','#dcc3a4'); s.path('M-26 -26C-26 -52 26 -52 26 -26C14 -20 -14 -20 -26 -26Z',q); s.path('M6 -45C20 -42 26 -36 26 -26C18 -22 10 -21 2 -21C10 -30 10 -38 6 -45Z',darken(q,.22)); s.ellipse(-10,-36,5,4,'#ffffff',opacity=.85); s.ellipse(4,-32,3,2.5,'#ffffff',opacity=.85)
mushroom(282,986,1.0); mushroom(312,992,.72,'#e8b48a'); mushroom(258,994,.6,'#e8b48a')

# ================================================================== foreground: grass, daisies, the picking basket
def daisy(x,y,r,q='#ffffff',m='#ffc51f'):
    s.path(f'M{f1(x)} {f1(y)}q{f1(r*.3)} {f1(r*1.4)} 0 {f1(r*2.6)}',stroke='#2c8f42',sw=max(3,r*.2)); s.ellipse(x+r*.12,y+r*.2,r*1.02,r*.95,'#1f6b38',opacity=.35)
    for i in range(9): s.raw(f'<ellipse cx="{f1(x)}" cy="{f1(y-r*.62)}" rx="{f1(r*.24)}" ry="{f1(r*.42)}" fill="{q}" transform="rotate({40*i+8} {f1(x)} {f1(y)})"/>')
    s.circle(x,y,r*.34,m); s.path(f'M{f1(x+r*.30)} {f1(y-r*.1)}a{f1(r*.32)} {f1(r*.32)} 0 0 1 {f1(-r*.42)} {f1(r*.36)}',stroke=darken(m,.2),sw=r*.1)
gq=random.Random(12)
for i in range(46):
    x,y=gq.uniform(0,640),gq.uniform(600,985); yh=D(x,1.86)[1]
    if y<max(yh+26,470+x*.2) or (10<x<330 and y>590): continue
    use((TUFT,TUFT2)[i%2],('#8fe063','#3fae4a','#7ad455')[i%3] if y>D(x,2.35)[1] else '#227a3a',x,y,.5+.6*(y-560)/440)
s.save('/home/user/sky-book/art/virginia-tech-vu-1.svg')
