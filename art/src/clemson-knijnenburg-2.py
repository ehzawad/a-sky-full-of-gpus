import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# The garden cut open. Flowers = suggested bands. Their stems run down to bulbs = friends who like them, and thin roots run on to
# glowing records = your own favorites. Nothing ever runs from a record straight to a flower. Chip opens the tap on one friend's root:
# that friend counts more, and the two flowers that this friend feeds grow tallest.
s=Scene('clemson-knijnenburg-2','plum-night',title='The roots of every pick',
  desc='A garden at sunset, cut open to show the soil. Five giant flowers hold instruments. Their stems run down to three round bulbs with the faces of friends, and thin roots run on to glowing records. Chip, in a straw hat, opens a big red tap on one friend\'s root: bright water rushes up, and that friend\'s two flowers stand tallest.')
c=s.c; R=random.Random(23); INK=c.ink; cos,sin,rad=math.cos,math.sin,math.radians
AQUA,AQUAD,AQUAL='#4fe0d2','#1696ad','#c9fff6'

# ================================================================== helpers
def smooth(P,closed=False,k=1.0):
    n=len(P); g=(lambda i:P[i%n]) if closed else (lambda i:P[max(0,min(n-1,i))]); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        d+=f'C{f1(p1[0]+(p2[0]-p0[0])*k/6)} {f1(p1[1]+(p2[1]-p0[1])*k/6)} {f1(p2[0]-(p3[0]-p1[0])*k/6)} {f1(p2[1]-(p3[1]-p1[1])*k/6)} {f1(p2[0])} {f1(p2[1])}'
    return d+('Z' if closed else '')
def along(P,n=26):
    """n points evenly spread along a smooth curve through P"""
    q=[]; N=len(P); g=lambda i:P[max(0,min(N-1,i))]
    for i in range(N-1):
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        for t in (j/16 for j in range(16)): q.append(tuple(.5*(2*p1[a]+(p2[a]-p0[a])*t+(2*p0[a]-5*p1[a]+4*p2[a]-p3[a])*t*t+(3*p1[a]-p0[a]-3*p2[a]+p3[a])*t**3) for a in (0,1)))
    q.append(P[-1]); L=[0]
    for a,b in zip(q,q[1:]): L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    out=[]; j=0
    for i in range(n):
        d=L[-1]*i/(n-1)
        while j<len(L)-2 and L[j+1]<d: j+=1
        t=(d-L[j])/((L[j+1]-L[j]) or 1); out.append((q[j][0]+(q[j+1][0]-q[j][0])*t,q[j][1]+(q[j+1][1]-q[j][1])*t))
    return out
def side_pts(P,w):
    """offset points on both sides; w(t) = full width at t 0..1"""
    n=len(P); A=[]; B=[]
    for i,(x,y) in enumerate(P):
        (xa,ya),(xb,yb)=P[max(0,i-1)],P[min(n-1,i+1)]; h=math.hypot(xb-xa,yb-ya) or 1; q=w(i/(n-1))/2; nx,ny=-(yb-ya)/h*q,(xb-xa)/h*q; A.append((x+nx,y+ny)); B.append((x-nx,y-ny))
    return A,B
def ribbon(P,w,col,op=None):
    A,B=side_pts(P,w); s.path(smooth(A)+smooth(B[::-1]).replace('M','L',1)+'Z',col,opacity=op)
def fade(*stops,cx=.5,cy=.5,r=.5):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">'+''.join(f'<stop offset="{o}" stop-color="{q}" stop-opacity="{a}"/>' for o,q,a in stops)+'</radialGradient>'); return f'url(#{i})'
def ugrad(x1,y1,x2,y2,*stops):
    i=s._id('u'); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'+''.join(f'<stop offset="{o}" stop-color="{q}"/>' for o,q in stops)+'</linearGradient>'); return f'url(#{i})'
@contextlib.contextmanager
def clipped(shape):
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
@contextlib.contextmanager
def symbol(name):
    keep=s.out; s.out=[]; yield; s.defs.append(f'<g id="clknij2-{name}">{"".join(s.out)}</g>'); s.out=keep
def use(name,x,y,k=1,rot=0,flip=False,op=None):
    s.raw(f'<use href="#clknij2-{name}" transform="translate({f1(x)} {f1(y)})'+(f' rotate({f1(rot)})' if rot else '')+f' scale({-k if flip else k:.3f} {k:.3f})"'+(f' opacity="{op}"' if op else '')+'/>')
def spark(x,y,z,col,op=None,e=.24):
    q=z*e; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+q)} {f1(y-q)}L{f1(x+z)} {f1(y)}L{f1(x+q)} {f1(y+q)}L{f1(x)} {f1(y+z)}L{f1(x-q)} {f1(y+q)}L{f1(x-z)} {f1(y)}L{f1(x-q)} {f1(y-q)}Z',col,opacity=op)
def note(x,y,k,col,rot=0,two=False):
    with s.at(x,y,k,rot):
        if two: s.path('M-14 22V-20L20 -28V14',stroke=col,sw=6); s.path('M-14 -20L20 -28V-17L-14 -9Z',col); s.ellipse(-21,23,10,7.5,col); s.ellipse(13,15,10,7.5,col)
        else: s.path('M4 22V-24Q18 -20 20 -4',stroke=col,sw=6); s.ellipse(-3,23,10.5,8,col)
def drop(x,y,k,rot=0,col=AQUA):
    with s.at(x,y,k,rot): s.path('M0 -17C9 -4 11 2 11 7a11 11 0 0 1 -22 0C-11 2 -9 -4 0 -17Z',col); s.path('M-5 6a6 6 0 0 0 5 6',stroke='#ffffff',sw=3)

# ================================================================== where everything is
EDGE=410                                                   # the top edge of the cut soil
FL=[(94,276,82),(398,250,98),(704,280,82),(930,150,132),(1322,158,138)]     # blooms: centre and radius
BU=[(205,652,.98),(604,654,.98),(1000,642,1.16)]                              # friends: centre of the bulb and scale
RE=[(92,908,70),(396,916,74),(790,908,72),(1520,742,58),(1524,912,66)]        # favorites: centre and radius
TAP=(1302,912)

# ================================================================== sunset
s.rect(-2,-2,1604,480,s.grad('#3a1c86','#8e3cc0','#ea5fae','#ff9c86','#ffd68c'))
SX,SY=556,330
s.ellipse(SX,SY,620,330,fade((0,'#fff2b8',.95),(.3,'#ffd08a',.7),(1,'#ff9a9a',0)))
for q,o in ((150,.18),(112,.28)): s.circle(SX,SY,q,'#fff6cf',opacity=o)
s.circle(SX,SY,76,'#fff4c0')
for x,y,z in ((40,40,8),(520,34,9),(700,60,7),(1120,46,9),(1540,60,8),(1190,110,6)): spark(x,y,z,'#fff3c4')
for x,y,w,q in ((640,150,250,'#ff9ec0'),(1130,250,220,'#ffb59c'),(1560,300,260,'#ffb59c'),(20,170,240,'#f584b8')):
    s.path(f'M{x-w/2} {y}h{w}a13 13 0 0 0 0 -26h{-w*.16}a34 34 0 0 0 {-w*.30} -14a26 26 0 0 0 {-w*.22} 14h{-w*.32}a13 13 0 0 0 0 26Z',q,opacity=.75)
def hill(P,col,edge): s.path(smooth(P)+f'V{EDGE+20}H-10Z',col); s.path(smooth(P),stroke=edge,sw=5)
hill([(-10,330),(120,300),(300,330),(480,352),(680,330),(860,296),(1060,326),(1240,300),(1420,318),(1610,286)],'#c24a9e','#ea7fb8')
def palm(x,y,h,k=1):
    s.path(f'M{x} {y}Q{x+h*.10} {y-h*.5} {x+h*.03} {y-h}',stroke='#6a2280',sw=8*k); tx,ty=x+h*.03,y-h
    for a in (-168,-140,-105,-70,-36,-8): s.path(f'M{f1(tx)} {f1(ty)}Q{f1(tx+34*k*cos(rad(a)))} {f1(ty+34*k*sin(rad(a))-10*k)} {f1(tx+52*k*cos(rad(a)))} {f1(ty+40*k*sin(rad(a))+22*k)}Q{f1(tx+26*k*cos(rad(a)))} {f1(ty+26*k*sin(rad(a))+4*k)} {f1(tx)} {f1(ty)}Z','#6a2280')
palm(1120,356,92,.9); palm(1158,360,66,.75); palm(824,350,70,.8)
hill([(-10,372),(160,352),(360,376),(560,366),(760,378),(980,354),(1200,372),(1420,350),(1610,366)],'#8f2f92','#c65ab0')

# ================================================================== lawn and soil
BACK=[(-10,384),(200,374),(420,382),(700,376),(980,384),(1260,374),(1610,382)]
def at_x(P,x):
    """height of a gentle curve at x"""
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        if x0<=x<=x1: u=(1-cos(math.pi*(x-x0)/(x1-x0)))/2; return y0+(y1-y0)*u
    return P[-1][1]
def fringe(f,sg,hmin,hmax,wmin,wmax,seed,close):
    """a row of little blades along the line f(x); sg = 1 hangs down, -1 stands up"""
    r=random.Random(seed); x=-12; d=f'M{x} {f1(f(x))}'
    while x<1612:
        w=r.uniform(wmin,wmax); h=r.uniform(hmin,hmax)*sg; b=r.uniform(-.25,.25)*w; y0,y1=f(x),f(x+w); d+=f'Q{f1(x+w*.16+b*.3)} {f1(y0+h*.75)} {f1(x+w*.5+b)} {f1(y0+h)}Q{f1(x+w*.84+b*.3)} {f1(y1+h*.75)} {f1(x+w)} {f1(y1)}'; x+=w
    return d+close
s.path(fringe(lambda x:at_x(BACK,x)+4,-1,8,19,9,17,5,f'V{EDGE+16}H-12Z'),s.grad('#6fe0aa','#2aa98a'))
TOP=[(-10,EDGE+4),(150,EDGE-4),(330,EDGE+5),(520,EDGE-2),(700,EDGE+4),(900,EDGE-4),(1100,EDGE+4),(1300,EDGE-4),(1480,EDGE+5),(1610,EDGE-2)]
soil=smooth(TOP)+'V1004H-10Z'; s.path(soil,s.grad('#84336f','#702a69','#602465','#5a2264'))
with clipped(soil):
    def layer(P,col,op=None): s.path(smooth(P)+'V1010H-20Z',col,opacity=op)
    s.path(smooth(TOP),stroke='#4a1a52',sw=70)
    layer([(-20,540),(200,560),(420,530),(660,566),(900,536),(1160,566),(1400,532),(1620,560)],'#74296c',.55)
    layer([(-20,790),(180,770),(420,806),(680,772),(940,804),(1200,776),(1420,800),(1620,770)],'#451a5c',.5)
    for _ in range(64):
        x,y=R.uniform(0,1600),R.uniform(456,990); r=R.uniform(3,8); s.ellipse(x,y,r*1.3,r,R.choice(['#a34d86','#8f3f7c','#3f1655']),opacity=.8)
    for x,y,a,b,t in ((330,520,26,17,-12),(748,486,30,18,8),(860,948,34,21,-6),(252,962,30,20,12),(700,828,20,13,0),(40,560,28,18,10),(1080,960,26,17,-14),(1120,600,20,14,20),(470,780,18,12,10)):
        with s.at(x,y,1,t): s.ellipse(3,6,a,b,'#3a1450',opacity=.6); s.ellipse(0,0,a,b,'#a5588f'); s.path(f'M{-a*.6} {-b*.3}Q{-a*.3} {-b*.75} {a*.1} {-b*.7}',stroke='#d08ab8',sw=5)
def tuft(x,y,k,base='#2aa98a',cols=('#1b8a78','#2cb890','#62d9a8'),seed=0):
    r=random.Random(seed or int(x)); 
    for j,(dx,h) in enumerate(((-20,20),(20,22),(-11,31),(12,30),(1,37),(-5,18),(6,17))):
        dx,h=(dx+r.uniform(-3,3))*k,(h+r.uniform(-4,4))*k; q=cols[(0,0,1,1,0,2,2)[j]]; s.path(f'M{f1(x-4*k)} {f1(y)}Q{f1(x+dx*.25-3*k)} {f1(y-h*.6)} {f1(x+dx)} {f1(y-h)}Q{f1(x+dx*.25+5*k)} {f1(y-h*.5)} {f1(x+4*k)} {f1(y)}Z',q)
    s.path(f'M{f1(x-11*k)} {f1(y+5*k)}Q{f1(x-7*k)} {f1(y-6*k)} {f1(x-3*k)} {f1(y-1*k)}Q{f1(x)} {f1(y-9*k)} {f1(x+3*k)} {f1(y-1*k)}Q{f1(x+7*k)} {f1(y-6*k)} {f1(x+11*k)} {f1(y+5*k)}Z',base)
d=''
for i in range(70):
    x=R.uniform(0,1600); y=EDGE+R.uniform(4,10); h=R.uniform(18,52); b=R.uniform(-16,16); d+=f'M{f1(x)} {f1(y)}Q{f1(x+b*.2)} {f1(y+h*.6)} {f1(x+b)} {f1(y+h)}'
s.path(d,stroke='#b5688f',sw=3,opacity=.7)
s.path(fringe(lambda x:at_x(TOP,x)+1,1,9,25,11,20,8,f'V{EDGE-14}H-12Z'),'#1b8a78'); s.path(fringe(lambda x:at_x(TOP,x)-11,1,8,18,12,21,9,f'V{EDGE-10}H-12Z'),'#2aa98a'); s.path(fringe(lambda x:at_x(TOP,x)-19,-1,6,14,9,17,12,f'V{EDGE-6}H-12Z'),'#2aa98a')
for x in (18,64,170,286,340,470,560,622,752,822,1042,1130,1226,1420,1530,1584): tuft(x,at_x(TOP,x)-8,.62)


# ================================================================== the chamber where Chip works
CH=[(1166,800),(1156,684),(1204,598),(1308,558),(1440,568),(1552,618),(1606,720),(1610,860),(1586,966),(1450,986),(1290,982),(1186,954)]
chs=smooth(CH,True)
s.path(smooth([(x+(-9 if x<1300 else 9),y+(-10 if y<700 else 6)) for x,y in CH],True),'#3d1450')
s.path(chs,'#6f2f86')
with clipped(chs):
    s.ellipse(1330,800,330,270,fade((0,'#e07fc0',.9),(.55,'#a34aa4',.7),(1,'#6f2f86',0)))
    s.path(smooth([(1140,790),(1160,680),(1210,628),(1320,598),(1440,606),(1560,650),(1620,750)])+'V560H1100Z','#4d1c62',opacity=.55)
    s.path(smooth([(1140,952),(1240,944),(1380,950),(1500,942),(1620,950)])+'V1010H1140Z','#8a3b86'); s.path(smooth([(1140,952),(1240,944),(1380,950),(1500,942),(1620,950)]),stroke='#c76bb0',sw=5)

for x,y,h,b in ((1398,574,30,5),(1436,576,52,-8),(1474,586,34,7),(1510,598,46,-5),(1546,614,26,4)): s.path(f'M{x} {y}Q{x+b*.2} {y+h*.6} {x+b} {y+h}',stroke='#b5688f',sw=4)      # rootlets from the ceiling

# ================================================================== records: your favorites
def record(x,y,r,col,mark,rot=-18):
    s.circle(x+r*.06,y+r*.09,r*1.01,'#14093a',opacity=.5); s.circle(x,y,r,'#24104f')
    for q in (.9,.79,.68,.57): s.circle(x,y,r*q,'none',stroke='#4b2f8e',sw=max(2,r*.028))
    for a in (-128,52):
        P=[(x+r*.96*cos(rad(a+q)),y+r*.96*sin(rad(a+q))) for q in (-15,0,15)]; s.path(f'M{f1(x)} {f1(y)}L{f1(P[0][0])} {f1(P[0][1])}A{f1(r*.96)} {f1(r*.96)} 0 0 1 {f1(P[2][0])} {f1(P[2][1])}Z','#9a7ee8',opacity=.5)
    s.circle(x,y,r*.43,col); s.circle(x,y,r*.43,'none',stroke=darken(col,.25),sw=r*.05)
    if mark=='star': spark(x,y,r*.34,'#ffffff',None,.36)
    if mark=='heart': s.path(f'M{f1(x)} {f1(y+r*.27)}C{f1(x-r*.42)} {f1(y)} {f1(x-r*.26)} {f1(y-r*.32)} {f1(x)} {f1(y-r*.1)}C{f1(x+r*.26)} {f1(y-r*.32)} {f1(x+r*.42)} {f1(y)} {f1(x)} {f1(y+r*.27)}Z','#ffffff')
    if mark=='bolt': s.path(f'M{f1(x+r*.08)} {f1(y-r*.34)}L{f1(x-r*.2)} {f1(y+r*.06)}H{f1(x-r*.02)}L{f1(x-r*.08)} {f1(y+r*.34)}L{f1(x+r*.2)} {f1(y-r*.08)}H{f1(x+r*.02)}Z','#ffffff')
    if mark=='smile': s.circle(x-r*.15,y-r*.11,r*.055,'#ffffff'); s.circle(x+r*.15,y-r*.11,r*.055,'#ffffff'); s.path(f'M{f1(x-r*.2)} {f1(y+r*.08)}Q{f1(x)} {f1(y+r*.33)} {f1(x+r*.2)} {f1(y+r*.08)}',stroke='#ffffff',sw=r*.075)
    if mark=='note': s.path(f'M{f1(x-r*.13)} {f1(y+r*.17)}V{f1(y-r*.2)}L{f1(x+r*.19)} {f1(y-r*.28)}V{f1(y+r*.1)}',stroke='#ffffff',sw=r*.075); s.path(f'M{f1(x-r*.13)} {f1(y-r*.2)}L{f1(x+r*.19)} {f1(y-r*.28)}V{f1(y-r*.17)}L{f1(x-r*.13)} {f1(y-r*.09)}Z','#ffffff'); s.ellipse(x-r*.19,y+r*.18,r*.105,r*.08,'#ffffff'); s.ellipse(x+r*.13,y+r*.11,r*.105,r*.08,'#ffffff')
    s.circle(x,y,r*.055,'#24104f')
for x,y,r in RE: s.circle(x,y,r*1.95,fade((0,'#fff0a8',.95),(.52,'#ffb14e',.75),(.7,'#ff7f8f',.32),(1,'#ff7f8f',0)))
RECS=lambda I: [record(*RE[i],q,m) for i,(q,m) in enumerate((('#ff6fae','heart'),('#ffb02e','star'),('#7d6bff','smile'),('#ff7d4d','bolt'),('#2fbf8a','note'))) if i in I]

with clipped(soil): s.circle(BU[2][0],BU[2][1]+6,290,fade((0,'#8ff4ff',.9),(.45,'#5a9bff',.55),(1,'#7a5cff',0)))
# ================================================================== roots: from the records up to the friends
ROOT,ROOTD,ROOTL='#f7c79c','#a9605f','#ffe9cf'
def root(P,w0,w1,n=22,col=ROOT,dk=ROOTD,lt=ROOTL):
    """a tapering root along P; w0 = width at the start, w1 at the tip"""
    q=along(P,n); w=lambda u:w0+(w1-w0)*u**.8
    ribbon([(x+2.5,y+3.5) for x,y in q],lambda u:w(u)+3,'#3a1450',.55); ribbon(q,w,dk); ribbon([(x-w(i/(n-1))*.10,y) for i,(x,y) in enumerate(q)],lambda u:w(u)*.72,col); ribbon([(x-w(i/(n-1))*.24,y) for i,(x,y) in enumerate(q)],lambda u:w(u)*.17,lt)
def crown(b,main):
    """under a bulb: a short trunk with a small tap, then two main roots that reach the records and a tuft of hairs"""
    x,y=b[0],b[1]+100*b[2]; root([(x,y-8),(x,y+24),(x,y+52)],25,25,8); y+=46
    for dx,dy,w in ((-15,44,8),(10,54,8),(34,36,7)): root([(x+dx*.22,y),(x+dx*.55,y+dy*.42),(x+dx*.72,y+dy*.72),(x+dx+(6 if dx>0 else -6),y+dy)],w+4,2,12)
    for P in main: root([(x+(P[0][0]-x)*.12,y)]+P,21,13,30)
    minitap(x,y-20)
def minitap(x,y):
    q=ugrad(x-24,0,x+24,0,(0,'#f0b43a'),(.3,'#ffe796'),(.65,'#f0b43a'),(1,'#a35c1c'))
    s.rect(x-17,y-19,34,38,q,r=4)
    for dy in (-21,12): s.rect(x-23,y+dy,46,10,q,r=4)
    s.circle(x+1.5,y+3,17,'#3a1450',opacity=.35)
    for a in (45,135): s.line(x-13*cos(rad(a)),y-13*sin(rad(a)),x+13*cos(rad(a)),y+13*sin(rad(a)),'#d92f5e',5)
    s.circle(x,y+1.5,14,'none',stroke='#9c1c4c',sw=7); s.circle(x,y,14,'none',stroke='#f03a66',sw=6); s.circle(x,y,5,'#ffe796')
def hair(P,w=7): root(P,w,1.6,10)
for P in ([(146,834),(130,820),(114,822),(100,810)],[(296,828),(302,850),(290,866),(296,884)],[(496,830),(486,850),(494,866),(484,880)],[(706,828),(726,812),(746,814),(764,802)]): hair(P,9)
crown(BU[0],[[(180,818),(150,834),(118,862),(94,904)],[(232,818),(284,828),(336,854),(392,910)]])
crown(BU[1],[[(576,818),(514,828),(458,854),(400,910)],[(632,818),(694,828),(746,854),(788,904)]])
RECS((0,1,2))

# ================================================================== shoots: from the friends up to the flowers
STEM=ugrad(0,520,0,360,(0,'#f0d8a0'),(.45,'#c9e58a'),(.72,'#38b98a'),(1,'#2aa57e'))
STEMD=ugrad(0,520,0,360,(0,'#a9685f'),(.45,'#7f9a55'),(.72,'#157a68'),(1,'#10705f'))
STEML=ugrad(0,520,0,360,(0,'#fff3d6'),(.45,'#eefcc0'),(.72,'#8ff0be'),(1,'#7be8b4'))
def shoot(P,w0,w1,n=30): 
    q=along(P,n); w=lambda u:w0+(w1-w0)*u; ribbon([(x+3,y+3) for x,y in q[:int(n*.55)]],lambda u:w(u)+3,'#3a1450',.5); ribbon(q,w,STEMD); ribbon([(x-w(0)*.11,y) for x,y in q],lambda u:w(u)*.7,STEM); ribbon([(x-w(0)*.24,y) for x,y in q],lambda u:w(u)*.16,STEML)
def tube(P,w0,w1,n=40,flow=True,green=None):
    """a root or stem full of bright water"""
    q=along(P,n); w=lambda u:w0+(w1-w0)*u
    ribbon(q,lambda u:w(u)+10,'#0b4f78'); ribbon(q,w,AQUAD if not green else green); ribbon([(x-w0*.05,y-w0*.02) for x,y in q],lambda u:w(u)*.74,AQUA); ribbon([(x-w0*.19,y-w0*.08) for x,y in q],lambda u:w(u)*.17,AQUAL)
    if flow:
        m=len(q); r=random.Random(int(P[0][0]+P[-1][0])); i=2; side=1
        while i<m-6:
            l=r.randint(4,6); seg=q[i:i+l]; off=side*w0*r.uniform(.05,.2); A,B=side_pts(seg,lambda u:.1); hx=[(x+off*(1 if abs(seg[-1][1]-seg[0][1])>abs(seg[-1][0]-seg[0][0]) else 0),y+off*(0 if abs(seg[-1][1]-seg[0][1])>abs(seg[-1][0]-seg[0][0]) else 1)) for x,y in seg]
            ribbon(hx,lambda u:1.5+w0*.17*u,'#ffffff',.95); s.circle(*hx[-1],w0*.093,'#ffffff')
            if i+l+2<m: x,y=q[i+l+1]; s.circle(x-off*.8,y,w0*.085,'none',stroke='#ffffff',sw=2.6)
            i+=l+3; side=-side
b1,b2=BU[0],BU[1]
tip=lambda b,dx=0,dy=0:(b[0]+dx,b[1]-122*b[2]+dy)
shoot([tip(b1,-3,10),(196,496),(150,452),(114,408),(98,346),(94,276)],21,15)
shoot([tip(b1,4,10),(220,496),(300,458),(376,436),(396,404)],21,17)
shoot([tip(b2,3,10),(602,500),(650,456),(690,408),(703,346),(704,280)],21,15)
shoot([tip(b2,-4,10),(576,498),(498,458),(418,436),(397,404),(399,340),(398,250)],21,18)

# ================================================================== flowers: the suggested bands
def petal(kind):
    return {'daisy':('M0 0C16 -20 20 -86 0 -100C-20 -86 -16 -20 0 0Z','M0 0C16 -20 20 -86 0 -100Z'),
            'sun':('M0 0C24 -30 23 -68 0 -103C-23 -68 -24 -30 0 0Z','M0 0C24 -30 23 -68 0 -103Z'),
            'round':('M0 0C36 -18 48 -88 16 -99Q6 -101 0 -93Q-6 -101 -16 -99C-48 -88 -36 -18 0 0Z','M0 0C36 -18 48 -88 16 -99Q6 -101 0 -93Z'),
            'cosmos':('M0 0C28 -26 38 -76 32 -92Q24 -98 17 -90Q9 -106 0 -98Q-9 -106 -17 -90Q-24 -98 -32 -92C-38 -76 -28 -26 0 0Z','M0 0C28 -26 38 -76 32 -92Q24 -98 17 -90Q9 -106 0 -98Z')}[kind]
def bloom(i,x,y,r,kind,n,col,shade,back,backd,disc,ring,inst,isz,irot=0,off=0,flip=False,idx=0,idy=0):
    A,B=petal(kind)
    for nm,q,h in (('l',col,mix(col,shade,.55)),('d',mix(col,shade,.62),shade),('m',back,mix(back,backd,.6)),('n',mix(back,backd,.55),backd)):
        with symbol(f'{i}{nm}'): s.path(A,q); s.path(B,h); s.path('M0 -34V-76',stroke=mix(q,'#ffffff',.4),sw=2.6,opacity=.8)
    s.circle(x+r*.05,y+r*.07,r*.8,'#3a1450',opacity=.18)
    for k in range(n): a=off+360*(k+.5)/n; use(f'{i}{"m" if cos(rad(a+45))>-.15 else "n"}',x,y,r/100*1.02,a)
    for k in range(n): a=off+360*k/n; use(f'{i}{"l" if cos(rad(a+45))>-.15 else "d"}',x,y,r/100*.92,a)
    s.circle(x+r*.03,y+r*.05,r*.56,mix(col,'#5a1a5a',.5),opacity=.55); s.circle(x,y,r*.545,ring); s.circle(x,y,r*.47,disc)
    m=max(16,int(r*.24)); s.raw(f'<g fill="{mix(ring,"#ffffff",.45)}">'+''.join(f'<circle cx="{f1(x+r*.508*cos(2*math.pi*k/m))}" cy="{f1(y+r*.508*sin(2*math.pi*k/m))}" r="{f1(r*.022)}"/>' for k in range(m))+'</g>')
    s.path(f'M{f1(x-r*.38)} {f1(y-r*.1)}a{f1(r*.4)} {f1(r*.4)} 0 0 1 {f1(r*.24)} {f1(-r*.26)}',stroke='#ffffff',sw=r*.04,opacity=.8)
    s.prop(inst,x+idx,y+idy,isz,flip=flip,rotate=irot)
def leaf(x,y,L,rot,flip=False,col='#2fb489',dk='#168472',lt='#8ff0be'):
    with s.at(x,y,L/100,rot,flip): s.path('M0 0C16 -34 62 -44 100 -10C74 22 26 24 0 0Z',col); s.path('M0 0C30 -8 62 -12 100 -10C74 22 26 24 0 0Z',dk); s.path('M4 -1Q50 -14 88 -10',stroke=lt,sw=3.4)
b3=BU[2]
leaf(106,392,62,-158); leaf(400,372,74,-28); leaf(396,392,66,-160); leaf(700,392,60,-30)
tube([tip(b3,6,14),(1014,470),(1090,452),(1220,440),(1284,410),(1308,330),(1322,158)],44,27)
tube([tip(b3,-4,14),(992,470),(964,444),(944,404),(934,300),(930,150)],44,27)
leaf(938,366,128,-26); leaf(938,392,120,-160); leaf(1306,372,124,-22); leaf(1300,396,130,-158)
bloom(0,*FL[0],'daisy',13,'#ff6fae','#dd3f8a','#d13a8a','#a5246f','#fff3d6','#ffb02e','violin',94,0,8)
bloom(1,*FL[1],'round',8,'#8f86ff','#6358e0','#5a4fdc','#4336b0','#fff3d6','#ffd447','drum',98,0,0,idy=2)
bloom(2,*FL[2],'cosmos',8,'#ffffff','#e6d4fa','#eec4f2','#cf9be0','#ffe1a8','#ff8b4a','musical-keyboard',62,0,10)
bloom(3,*FL[3],'sun',14,'#ffe04f','#ffb52e','#ff9a2e','#ec6f22','#fff6df','#e8651f','guitar',156,-8,4)
bloom(4,*FL[4],'cosmos',9,'#ff7d5c','#ef4a55','#e23f5c','#b92558','#4a1d7e','#ffd447','trumpet',154,0,6)

# ================================================================== the friends: bulbs with faces
SK=dict(a='#8d5a3b',b='#f4c7a1',c='#c98a4a'); warm=lambda q,k=.22: mix(q,'#8a2336',k)
def bulb(x,y,k,hood,hd,hl,neck,face,wet=False):
    n=neck; O=f'M{-n} -122C{-n+2} -104 {-n-14} -96 -58 -82C-100 -58 -118 -14 -110 32C-98 80 -56 106 0 106S98 80 110 32C118 -14 100 -58 58 -82C{n+14} -96 {n-2} -104 {n} -122L{n*.5:.0f} -110L0 -120L{-n*.5:.0f} -110Z'
    with s.at(x,y,k):
        with s.at(5,8): s.path(O,'#3a1450',opacity=.5)
        s.path(O,hood)
        with clipped(O):
            s.path('M130 -90C120 40 60 90 -50 98V130H140Z',hd,opacity=.75)
            for sx in (-1,1):
                for a_,b_ in ((58,46),(92,84)): s.path(f'M{sx*n*.55:.0f} -112C{sx*a_*.9:.0f} -84 {sx*a_*1.12:.0f} -30 {sx*a_*1.06:.0f} 22S{sx*b_*.6:.0f} 92 {sx*b_*.2:.0f} 108',stroke=hd,sw=4.5,opacity=.8)
            s.path('M-88 -34C-80 -62 -58 -74 -38 -84',stroke=hl,sw=11)
            if wet:
                for bx,by,br in ((-92,34,7),(-84,58,5),(90,6,6),(84,-28,8),(-70,-62,5),(66,70,8),(-48,88,6),(40,-84,6)): s.circle(bx,by,br,'#ffffff',opacity=.85)
        s.ellipse(3,27,80,74,hd); s.ellipse(0,24,79,73,hl)
        cp='<ellipse cx="0" cy="24" rx="70" ry="64"/>'
        with clipped(cp): face()
def eye(x,y,rx=9.5,ry=13): s.ellipse(x,y,rx,ry,INK); s.circle(x-rx*.32,y-ry*.4,rx*.38,'#ffffff')
def smile(x,y,w,h):
    s.path(f'M{x-w} {y}H{x+w}Q{x+w*.86} {y+h} {x} {y+h}T{x-w} {y}Z','#7a1f3f'); s.path(f'M{x-w*.86} {y}H{x+w*.86}L{x+w*.76} {y+h*.24}H{x-w*.76}Z','#ffffff'); s.ellipse(x,y+h*.9,w*.55,h*.34,'#ff8296')
def face_a():
    q=SK['a']; s.rect(-80,-50,160,150,q); s.path('M80 -40C74 40 30 80 -40 84V110H90Z',warm(q),opacity=.6)
    for x,y,r in ((-64,-16,20),(-46,-32,21),(-22,-40,22),(4,-42,23),(30,-37,22),(52,-24,20),(68,-6,17)): s.circle(x,y,r,'#2a1a3a')
    for x,y in ((-48,-36),(-22,-44),(6,-46)): s.path(f'M{x-8} {y+2}a11 11 0 0 1 10 -9',stroke='#6d4f8a',sw=4)
    s.path('M-40 2Q-28 -7 -15 0M16 0Q29 -7 41 2',stroke='#2a1a3a',sw=5.5); eye(-27,21); eye(28,21); s.path('M-4 33Q2 39 8 33',stroke=warm(q,.5),sw=4.5); smile(1,46,23,23); s.ellipse(-46,42,11,7,'#e0567f',opacity=.75); s.ellipse(48,42,11,7,'#e0567f',opacity=.75)
def face_b():
    q=SK['b']; s.rect(-80,-50,160,150,q); H='#e06a2c'; s.path('M-74 30C-60 34 -52 46 -40 50C-20 40 20 40 42 50C52 46 62 34 76 30V110H-80Z',H); s.path('M76 30C62 60 30 78 -30 84V110H90Z','#b9491f',opacity=.8)
    s.path('M-80 -50H80V4C66 -4 58 -12 54 -24C20 -8 -30 -8 -56 -22C-60 -8 -68 0 -80 6Z',H); s.path('M-34 -36Q0 -24 36 -34',stroke='#ffab6b',sw=6)
    s.path('M-42 4Q-29 -4 -16 2M17 2Q30 -4 43 4',stroke='#b9491f',sw=6); eye(-28,22,8,11); eye(29,22,8,11)
    for x in (-28,29): s.circle(x,22,20,'#ffffff',opacity=.22); s.circle(x,22,20,'none',stroke='#5a35cf',sw=6)
    s.path('M-8 20Q0 14 9 20',stroke='#5a35cf',sw=6); s.path('M-6 37Q1 43 8 37',stroke=warm(q,.45),sw=4.5); s.path('M-16 58Q1 74 18 58',stroke='#7a1f3f',sw=7); s.ellipse(-55,42,10,7,'#ff7d8f',opacity=.7); s.ellipse(56,42,10,7,'#ff7d8f',opacity=.7)
def face_c():
    q=SK['c']; s.rect(-80,-50,160,150,q); s.path('M80 -40C74 40 30 80 -40 84V110H90Z',warm(q),opacity=.55); H='#3a1f4a'
    s.path('M-80 -50H80V26C70 18 62 4 60 -10C48 -8 36 -12 28 -20C6 -4 -34 0 -58 -8C-60 6 -68 20 -80 28Z',H); s.path('M-46 -30Q-20 -18 6 -26',stroke='#8a5fa8',sw=6)
    s.path('M-42 24Q-28 6 -14 24M15 24Q29 6 43 24',stroke=INK,sw=7.5); s.path('M-5 32Q1 38 8 32',stroke=warm(q,.5),sw=4.5); smile(1,43,27,32); s.ellipse(-48,42,12,8,'#ff6f7f',opacity=.8); s.ellipse(50,42,12,8,'#ff6f7f',opacity=.8)
bulb(*BU[0],'#ff9a3d','#d9641f','#ffd08a',26,face_a)
bulb(*BU[1],'#f2609f','#b92c74','#ffb3d2',26,face_b)
# the friend whose tap is open: root full of water, and a bulb that shines
tube([(1222,912),(1140,911),(1056,884),(1009,816),(1000,744)],52,52,30)
bulb(*BU[2],'#3fd9cd','#128fa6','#c9fff6',42,face_c,wet=True)

# ================================================================== the tap
TX=TAP[0]
hair([(1450,806),(1432,790),(1426,772),(1412,764)],9); hair([(1462,922),(1456,942),(1440,948),(1434,962)],9); root([(1518,746),(1472,772),(1448,822),(1430,876),(1384,908)],11,27); root([(1520,914),(1478,928),(1436,924),(1384,914)],11,27)
RECS((3,4))
# ================================================================== Chip, turning the wheel
def chip2(x,y,size,rot,col,look=(-5,-2)):
    k=size/200; dk,lt=darken(col,.25),lighten(col,.35)
    with s.at(x,y,k,rot):
        for v in (-58,-20,20,58): s.rect(v-9,-116,18,26,'#f3d27a',r=5); s.rect(v+2,-116,7,26,'#d9a83c',r=3)
        for v in (-52,52): s.rect(-116,v-9,24,18,'#f3d27a',r=5); s.rect(92,v-9,24,18,'#d9a83c',r=5)
        s.rect(-100,-100,200,200,col,r=42); s.path('M100 -20V58a42 42 0 0 1 -42 42H-58a42 42 0 0 1 -38 -24C-40 92 70 84 100 -20Z',dk,opacity=.75); s.path('M-86 -40a36 36 0 0 1 14 -32',stroke=lt,sw=9)
        for sx in (-1,1):
            for j in range(3): X,Y=(-88 if sx<0 else 62),-56+j*39; s.rect(X,Y,26,32,'#2b2150',r=6); s.rect(X+4,Y+5,18,5,'#7d6fc0',r=2.5); s.rect(X+4,Y+14,18,4,'#51458c',r=2)
        s.rect(-56,-68,112,136,'#efeaff',r=22); s.path('M56 -20V46a22 22 0 0 1 -22 22H-34a22 22 0 0 1 -20 -13C-10 66 44 40 56 -20Z','#d3c8f5'); s.path('M-46 -36a16 16 0 0 1 12 -17',stroke='#ffffff',sw=7)
        for cx in (-23,23): s.ellipse(cx+look[0],-14+look[1],11,16,NIGHT); s.circle(cx+look[0]-3.6,-20+look[1],4.3,'#ffffff')
        s.path('M-38 -41Q-26 -48 -14 -42M12 -42Q25 -49 37 -42',stroke=NIGHT,sw=5.5)
        s.path('M-25 14H19q-2 27 -22 27t-22 -27Z','#7a1f4a'); s.path('M-14 36q11 -9 22 0q-4 5 -11 5t-11 -5Z','#ff8fa8'); s.ellipse(-42,10,9,6,'#ff9fb8',opacity=.85); s.ellipse(39,10,9,6,'#ff9fb8',opacity=.85)
        # straw hat
        s.path('M-134 -92C-120 -124 120 -124 134 -92C120 -66 60 -74 0 -74S-120 -66 -134 -92Z','#c98a35'); s.path('M-134 -94C-120 -126 120 -126 134 -94C112 -78 60 -84 0 -84S-112 -78 -134 -94Z','#f6cf76')
        s.path('M-64 -100C-70 -168 -36 -180 0 -180S70 -168 64 -100Q0 -86 -64 -100Z','#ffdf94'); s.path('M14 -179C52 -176 70 -160 64 -100Q48 -96 32 -94C44 -124 38 -160 14 -179Z','#e6b355')
        s.path('M-65 -118Q0 -102 65 -118L64 -98Q0 -84 -64 -98Z','#e8437f'); s.path('M-40 -150Q-30 -166 -14 -168M-114 -96Q-90 -106 -72 -106M76 -108Q100 -106 116 -98',stroke='#fff0c4',sw=5)
CXX,CYY,CSS=1302,736,178; YEL='#ffd23f'
sh=lambda sx:(CXX+sx*84,CYY+22)
s.ellipse(TX,962,166,12,'#4d1c62',opacity=.6)
for sx in (-1,1): s.path(f'M{CXX+sx*49} {CYY+76}V{CYY+112}',stroke=darken(YEL,.12),sw=15); s.rect(CXX+sx*49-15,CYY+102,30,62,'#ff5f9c',r=5); s.rect(CXX+sx*49+5,CYY+102,10,62,'#c93478',r=4); s.rect(CXX+sx*49-18,CYY+100,36,10,'#ffb3d2',r=5)
chip2(CXX,CYY,CSS,-5,YEL)
WY=824; WRX,WRY=92,23                                     # the wheel: centre height and radii (seen a little from above)
wp=lambda a,f=1: (TX+WRX*f*cos(rad(a)),WY+WRY*f*sin(rad(a)))
def arm(sx,a,bx,by): h=wp(a); s.arm(*sh(sx),bx,by,*h,CSS,YEL)
def grip(a,k=.98,rot=0):
    x,y=wp(a)
    with s.at(x,y-1,k,rot):
        for q,g in (('#3a1450',2.4),('#ffffff',0)):
            for dx in (-14,-4.7,4.7,14): s.rect(dx-5.3-g,-17-g,10.6+2*g,33+2*g,q,r=5.3+g)
        s.path('M-9.4 -10V11M0 -10V11M9.4 -10V11',stroke='#c9c0ea',sw=2.4)
def ring(a0,a1,col,w,dy=0,f=1):
    P=[wp(a0+(a1-a0)*i/24,f) for i in range(25)]; s.path('M'+'L'.join(f'{f1(x)} {f1(y+dy)}' for x,y in P),stroke=col,sw=w)
B1,B2,B3='#ffe796','#f0b43a','#a35c1c'
def brass(d,x0,x1): s.path(d,ugrad(x0,0,x1,0,(0,B2),(.25,B1),(.6,B2),(1,B3)))
# far half of the wheel, then the far hand
arm(1,-24,1428,792); ring(-180,0,'#9c1c4c',17,4); ring(-180,0,'#d92f5e',14)
# stem, nut, bonnet and body in brass
brass(f'M{TX-10} {WY}h20v34h-20Z',TX-10,TX+10)
brass(f'M{TX-25} {WY+28}h50v13h-50Z',TX-25,TX+25); s.path(f'M{TX-9} {WY+28}v13M{TX+9} {WY+28}v13',stroke=B3,sw=3)
brass(f'M{TX-33} {WY+41}h66l12 20h-90Z',TX-45,TX+45); s.rect(TX-33,WY+41,66,4,'#fff6d0',r=2)
V=ugrad(0,878,0,956,(0,B1),(.38,B2),(1,B3))
s.path(f'M{TX-72} 890C{TX-56} 890 {TX-52} 880 {TX-34} 878H{TX+34}C{TX+52} 880 {TX+56} 890 {TX+72} 890V938C{TX+50} 940 {TX+34} 958 {TX} 958S{TX-50} 940 {TX-72} 938Z',V); s.path(f'M{TX-62} 899C{TX-48} 898 {TX-42} 888 {TX-28} 887H{TX+4}',stroke='#fff6d0',sw=6)
with s.at(TX,922,1): s.circle(0,2,17,B3); s.circle(0,0,16,B1); s.path('M0 -9C6 -2 7 1 7 4a7 7 0 0 1 -14 0C-7 1 -6 -2 0 -9Z','#1696ad')
for x0,x1 in ((TX-98,TX-64),(TX+64,TX+98)): s.rect(x0+3,877,x1-x0,80,'#3a1450',r=9,opacity=.35); s.rect(x0,874,x1-x0,78,V,r=9); s.line(x0+3,897,x1-3,897,B3,3); s.line(x0+3,929,x1-3,929,B3,3); s.rect(x0+6,879,x1-x0-14,6,'#fff6d0',r=3)
# near half of the wheel with its spokes, near hand
for a in (20,92,164,236,308): x,y=wp(a); s.line(TX,WY+3,x,y+3,'#9c1c4c',11); s.line(TX,WY,x,y,'#ff4d74',8)
s.ellipse(TX,WY+2,21,9,B3); s.ellipse(TX,WY-3,20,8.5,B1); s.ellipse(TX,WY-4,10,4,B2)
ring(0,180,'#9c1c4c',19,5); ring(0,180,'#f03a66',16); ring(196,236,'#ff7f9b',5,-3); ring(78,124,'#ffa3b8',5,-3)
arm(-1,158,1166,806); grip(158,1.0,-8); grip(-24,.96,10)
# it turns: a curved arrow
for q,w,g in (('#3a1450',15,5),('#fff0b0',9,0)):
    for a0,a1 in ((84,24),):
        P=[wp(a0+(a1-a0)*i/14,1.40) for i in range(15)]; s.path('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in P),stroke=q,sw=w)
        (xa,ya),(xb,yb)=P[-2],P[-1]; b=math.atan2(yb-ya,xb-xa); s.poly([(xb+17*cos(b),yb+17*sin(b)),(xb+12*cos(b+2.2),yb+12*sin(b+2.2)),(xb+12*cos(b-2.2),yb+12*sin(b-2.2))],q,q,3+g)
# water spurts where the tap lets it through
for x,y,k,r in ((1186,868,1.0,-30),(1160,872,.7,-58),(1192,966,.9,206),(1166,956,.65,232)): drop(x,y,k,r,'#8ff5ea')

# ================================================================== wooden signs
def sign(x,y,lines,size,rot=0,arrow=False,post=None):
    ls=lines.split('\n'); w=max(text_w(l,size,700) for l in ls)+(58 if size>40 else 44); h=len(ls)*size*1.1+30
    with s.at(x,y,1,rot):
        S=f'M{-w/2+10:.0f} {-h/2:.0f}H{w/2-10:.0f}q10 0 10 10V{h/2-10:.0f}q0 10 -10 10H{-w/2+10:.0f}q-10 0 -10 -10V{-h/2+10:.0f}q0 -10 10 -10Z' if not arrow else f'M{-w/2:.0f} {-h/2:.0f}H{w/2-10:.0f}q10 0 10 10V{h/2-10:.0f}q0 10 -10 10H{-w/2:.0f}L{-w/2-44:.0f} 0Z'
        with s.at(4,10): s.path(S,'#3a1450',opacity=.45)
        with s.at(0,7): s.path(S,'#b9702f')
        s.path(S,'#ffe2ac')
        with clipped(S): s.path(f'M{-w/2} {h*.16:.0f}Q{-w*.1:.0f} {h*.02:.0f} {w/2+10} {h*.22:.0f}V{h}H{-w}Z','#fbd08c',opacity=.75); s.path(f'M{-w/2-30} {-h*.30:.0f}Q0 {-h*.38:.0f} {w/2} {-h*.28:.0f}',stroke='#fff3d6',sw=4)
        for nx in (-w/2+14,w/2-14): s.circle(nx,-h/2+14,4.6,'#a9651c'); s.circle(nx-1.3,-h/2+12.7,1.7,'#fff3d6')
        s.label(0,0,lines,size=size,color='#3a1450',weight=700,lh=1.1)
s.rect(229,120,20,274,'#8a4a2a',r=4); s.rect(229,120,7,274,'#c27a45',r=3)
sign(240,92,'Suggested bands',46,-2)
sign(405,640,'Your\nfriends',37,2)
sign(596,904,'Your\nfavorites',37,-2)
sign(1396,494,'Counts more',42,-8,arrow=True)

# ================================================================== a worm that likes the music
def worm(x,y,k):
    P=[(-64,52),(-40,28),(-14,40),(6,58),(30,48),(34,18),(22,-10),(26,-40)]
    with s.at(x,y,k):
        q=along(P,26); ribbon([(a+4,b+5) for a,b in q],lambda u:22+14*u**.5,'#3a1450',.5); s.circle(q[0][0]-1,q[0][1]+1,6.4,'#ff8fa0'); ribbon(q,lambda u:12+22*u**.6,'#ff8fa0')
        ribbon([(a-3,b-3) for a,b in q],lambda u:3+5*u,'#ffc4c9')
        for i in range(3,21,3):
            (xa,ya),(xb,yb)=q[i-1],q[i+1]; h=math.hypot(xb-xa,yb-ya); w=(12+22*(i/25)**.6)/2*.86; nx,ny=-(yb-ya)/h*w,(xb-xa)/h*w; s.line(q[i][0]+nx,q[i][1]+ny,q[i][0]-nx,q[i][1]-ny,'#e0637c',3.4)
        s.circle(27,-46,25,'#ff8fa0'); s.path('M8 -58a22 22 0 0 1 12 -10',stroke='#ffc4c9',sw=6)
        s.path('M12 -44q6 -7 12 0M32 -44q6 -7 12 0',stroke=INK,sw=4.5); s.path('M20 -34q8 9 16 0Z','#7a1f3f',stroke='#7a1f3f',sw=3); s.ellipse(10,-36,5,3.5,'#ff5f7f'); s.ellipse(46,-36,5,3.5,'#ff5f7f')
        s.path('M1 -48C0 -84 54 -84 53 -48',stroke='#5a35cf',sw=7); s.rect(-7,-58,14,25,'#ffd447',r=7); s.rect(47,-58,14,25,'#e0a21e',r=7)
worm(792,622,1.0); note(836,520,.72,'#ffe9a0',12); note(752,548,.58,'#ffb3d2',-10,True)

# ================================================================== notes, a hummingbird, and grass in front of the stems
for a in ((520,196,.9,'#fff4c0',10,False),(560,92,.8,'#ffd0e4',-8,True),(1136,120,1.0,'#fff4c0',-6,True),(1098,214,.75,'#ffd0e4',14,False),(770,96,.95,'#fff4c0',12,False),(1494,96,.85,'#ffd0e4',8,False)): note(*a)
for x,y,k,r in ((836,92,.8,0),(1034,214,.95,10),(856,236,.7,-12),(1212,84,.85,-8),(1226,236,.7,8),(1420,78,.8,10),(1408,262,.95,0),(1012,60,.65,14)): drop(x,y,k,r,'#8ff5ea')
for x,y,z in ((1066,86,17),(812,212,13),(1190,150,0),(1444,196,0),(1240,44,14)):
    if z: spark(x,y,z,'#ffffff')
def hummer(x,y,k):
    with s.at(x,y,k):
        s.path('M8 -6C40 -60 92 -76 118 -66C104 -34 66 0 22 10Z','#ffffff',opacity=.85); s.path('M8 -6C40 -60 92 -76 118 -66C92 -52 54 -30 14 4Z','#c9e9ff',opacity=.9)
        s.path('M-34 -14C-22 -30 4 -30 16 -12C36 10 58 26 84 58L62 54L66 74L44 58C10 52 -18 28 -26 4Z','#17a08f'); s.path('M-26 4C-6 22 22 34 44 58C10 52 -18 28 -26 4Z','#d8fff2'); s.path('M16 -12C36 10 58 26 84 58L62 54C44 34 20 12 2 -4Z','#0d7272')
        s.circle(-26,-14,18,'#17a08f'); s.path('M-40 -4C-34 8 -18 12 -10 2C-14 -8 -30 -8 -40 -4Z','#ff3f7f'); s.path('M-42 -16L-92 -6L-41 -9Z','#3a1450'); s.circle(-30,-18,4.6,INK); s.circle(-31.5,-19.6,1.6,'#ffffff')
        s.path('M2 -4C14 -46 40 -86 66 -94C66 -58 44 -14 18 6Z','#ffffff',opacity=.92); s.path('M2 -4C14 -46 40 -86 66 -94C50 -62 30 -24 10 2Z','#a8dcff',opacity=.9)
hummer(1520,214,.78)
for x,k in ((108,.95),(244,.9),(396,1.0),(692,.95)): tuft(x-15,EDGE-7,k*.8); tuft(x+14,EDGE-6,k*.9)
for x,y,q in ((40,398,'#fff4c0'),(306,396,'#ffd0e4'),(528,398,'#fff4c0'),(790,396,'#ffd0e4'),(1100,398,'#fff4c0'),(1180,396,'#ffd0e4'),(1476,398,'#fff4c0'),(1560,396,'#ffd0e4')):
    s.line(x,y+10,x,y,'#1b8a78',4); s.raw(f'<g fill="{q}">'+''.join(f'<circle cx="{f1(x+6.5*cos(rad(72*k)))}" cy="{f1(y-4+6.5*sin(rad(72*k)))}" r="4.6"/>' for k in range(5))+'</g>'); s.circle(x,y-4,3.6,'#ff9a2e')

s.save('/home/user/sky-book/art/clemson-knijnenburg-2.svg')
