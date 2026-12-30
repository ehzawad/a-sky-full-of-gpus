import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
from kit import HERE
import re
# The machine is the AI. A big eye looks at a photo, a link with two chambers passes on what it saw, and a chat bubble full of
# letter soup (the chatbot) mixes an answer: one word in the small mug, a long answer in the big bowl. Chip bolts on the better
# link; the old parts lie in the snow. The rival behind is buried in the mountain of photos that it needed.
s=Scene('wisconsin-lee-2','glacier',title='A few better parts beat a mountain of photos',
  desc='On a sunny ski slope stands a huge orange machine: a giant eye looks at a photo of a cow on skis, a link with two glass chambers leads to a glass tank shaped like a chat bubble and full of letter soup. One tap has filled a small mug with the word cow, the other fills a big bowl with many letters. Chip sits on the link and tightens it with a wrench. Behind, a gray rival machine is buried in a mountain of photos, and a ski lift tips out still more.')
c=s.c; INK=c.ink; cos,sin,pi,rad=math.cos,math.sin,math.pi,math.radians

# ================================================================== helpers
def num(v):
    a='%.1f'%v; a=a[:-2] if a.endswith('.0') else a; a='0' if a=='-0' else a; return a.replace('0.','.',1) if a.startswith(('0.','-0.')) else a
def mini(d):
    """rewrite a path with short relative numbers, to keep the file small"""
    o=''; x=y=X=Y=0.0; first=True
    for cm,ar in re.findall(r'([A-Za-z])([^A-Za-z]*)',d):
        v=[float(q) for q in re.findall(r'-?(?:\d+\.?\d*|\.\d+)',ar)]; low=cm.lower(); rel=cm==low
        if low=='z': o+='z'; x,y=X,Y; continue
        step=dict(m=2,l=2,h=1,v=1,c=6,s=4,q=4,t=2,a=7)[low]; body=[]
        for k in range(0,len(v),step):
            g=v[k:k+step]; fix=g[:5] if low=='a' else []; e=g[5:] if low=='a' else g
            if low=='h': n=[round(e[0]-(0 if rel else x),1)]; x+=n[0]
            elif low=='v': n=[round(e[0]-(0 if rel else y),1)]; y+=n[0]
            else: n=[round(q-(0 if rel else (x,y)[i%2]),1) for i,q in enumerate(e)]; x,y=round(x+n[-2],1),round(y+n[-1],1); n=fix+n
            body+=n
            if low=='m' and k==0: X,Y=x,y
        st=''
        for q in body: w=num(q); st+=w if (not st or w[0]=='-' or (w[0]=='.' and '.' in re.split(r'[ -]',st)[-1])) else ' '+w
        o+=('M' if first else low)+st; first=False
    return o
_path=s.path
s.path=lambda d,*a,**k:_path(mini(d),*a,**k)
def fmt(p): return f'{f1(p[0])} {f1(p[1])}'
def _st(stops): return ''.join(f'<stop offset="{o:.3g}" stop-color="{q}"'+(f' stop-opacity="{a:.3g}"' if a<1 else '')+'/>' for o,q,a in stops)
def lin(stops,x1,y1,x2,y2):
    i=s._id('l'); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}">{_st(stops)}</linearGradient>'); return f'url(#{i})'
def radg(stops,x,y,r):
    i=s._id('r'); s.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}">{_st(stops)}</radialGradient>'); return f'url(#{i})'
@contextlib.contextmanager
def within(shape):
    """draw only inside a shape (path data or an svg element)"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{mini(shape)}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def curve(pts,close=True,k=.36):
    """smooth curve through points; a third value 0 makes that point a sharp corner"""
    n=len(pts); P=[(p[0],p[1]) for p in pts]; S=[len(p)>2 and p[2]==0 for p in pts]
    def tan(i):
        if S[i]: return 0,0
        if not close and i in (0,n-1): a,b=(P[0],P[1]) if i==0 else (P[-2],P[-1])
        else: a,b=P[(i-1)%n],P[(i+1)%n]
        L=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; return (b[0]-a[0])/L,(b[1]-a[1])/L
    T=[tan(i) for i in range(n)]; d=f'M{fmt(P[0])}'
    for i in range(n if close else n-1):
        j=(i+1)%n; L=math.hypot(P[j][0]-P[i][0],P[j][1]-P[i][1])*k; d+=f'C{f1(P[i][0]+T[i][0]*L)} {f1(P[i][1]+T[i][1]*L)} {f1(P[j][0]-T[j][0]*L)} {f1(P[j][1]-T[j][1]*L)} {fmt(P[j])}'
    return d+('Z' if close else '')
def smooth(p):
    """soft closed curve through the middles of a polygon's edges"""
    m=[((a[0]+b[0])/2,(a[1]+b[1])/2) for a,b in zip(p,p[1:]+p[:1])]; return f'M{fmt(m[-1])}'+''.join(f'Q{fmt(a)} {fmt(b)}' for a,b in zip(p,m))+'Z'
def rounded(p,r=.22):
    """polygon with softened corners"""
    o=''; n=len(p)
    for i in range(n):
        a,b,q=p[i-1],p[i],p[(i+1)%n]; p0=(b[0]+(a[0]-b[0])*r,b[1]+(a[1]-b[1])*r); p1=(b[0]+(q[0]-b[0])*r,b[1]+(q[1]-b[1])*r); o+=('M' if i==0 else 'L')+fmt(p0)+f'Q{fmt(b)} {fmt(p1)}'
    return o+'Z'
def voronoi(pts,box,gap,near=1e9):
    """cells round points, each drawn in by gap/2"""
    x0,y0,x1,y1=box; out=[]
    for i,(a,b) in enumerate(pts):
        pol=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        for j,(g,h) in enumerate(pts):
            D=math.hypot(g-a,h-b)
            if i==j or D>near or not pol: continue
            nx,ny=(g-a)/D,(h-b)/D; lim=D/2-gap/2; f=lambda p:(p[0]-a)*nx+(p[1]-b)*ny-lim; new=[]
            for k in range(len(pol)):
                A,C=pol[k],pol[(k+1)%len(pol)]; fa,fc=f(A),f(C)
                if fa<=0: new.append(A)
                if fa*fc<0: u=fa/(fa-fc); new.append((A[0]+(C[0]-A[0])*u,A[1]+(C[1]-A[1])*u))
            pol=new
        if len(pol)>2: out.append((a,b,pol))
    return out
def scatter(box,r,q,tries=2500):
    """random points that keep their distance; r = spacing, a number or f(x,y)"""
    x0,y0,x1,y1=box; P=[]; f=r if callable(r) else (lambda x,y:r)
    for _ in range(tries):
        x,y=q.uniform(x0,x1),q.uniform(y0,y1); d=f(x,y)
        if all(math.hypot(x-a,y-b)>d for a,b in P): P.append((x,y))
    return P

def glyph(ch,x,y,size,fill,w=900):
    """a letter as a shape; x,y = its middle"""
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.boundsPen import BoundsPen
    f=glyph.__dict__.setdefault('f',{}); f[w]=f.get(w) or instantiateVariableFont(TTFont(HERE+'/../fonts/Gabarito.ttf'),{'wght':w}); f=f[w]; g=f.getGlyphSet(); n=f.getBestCmap()[ord(ch)]; P=SVGPathPen(g); g[n].draw(P); B=BoundsPen(g); g[n].draw(B); k=size/f['head'].unitsPerEm; b=B.bounds
    s.raw(f'<path transform="translate({f1(x-(b[0]+b[2])/2*k)} {f1(y+(b[1]+b[3])/2*k)}) scale({k:.4f} {-k:.4f})" fill="{fill}" d="{P.getCommands()}"/>')
def hand(x,y,ang,k=1,pose='point',th=1,ink='#c9bff0',fill='#ffffff'):
    """a white glove; fingers run along ang (degrees, 0 = right). th = side of the thumb"""
    F={'point':[(6,-10*th,50,-10*th,13.5),(4,1*th,18,1*th,12),(2,11*th,14,11*th,11),(-6,-12*th,8,-25*th,12)],'fist':[(5,-11,17,-11,12),(6,0,20,0,12),(5,11,17,11,12)],'open':[(6,-12,30,-17,11),(8,-3,36,-4,11),(7,7,33,10,11),(0,-12*th,4,-31*th,12)]}[pose]
    with s.at(x,y,k,ang):
        for col,g in ((ink,5),(fill,0)):
            s.circle(0,0,17+g/2,col)
            for a,b,e,f,w in F: s.line(a,b,e,f,col,w+g)
        if pose=='point': s.path(f'M9 {6*th}H17M7 {-4*th}H20',stroke=ink,sw=2.6)
        if pose=='fist': s.path('M9 -5.5H20M9 5.5H20',stroke=ink,sw=2.6)
def taper(p0,p1,p2,w0,w1,cap=True):
    """a soft limb that gets thinner: quadratic curve p0 p1 p2, width w0 to w1"""
    def nrm(a,b): L=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; return (b[1]-a[1])/L,-(b[0]-a[0])/L
    n0,n1,n2=nrm(p0,p1),nrm(p0,p2),nrm(p1,p2); f=lambda p,n,w:(p[0]+n[0]*w/2,p[1]+n[1]*w/2); wm=(w0+w1)/2
    end=f'A{f1(w1/2)} {f1(w1/2)} 0 0 1 {fmt(f(p2,n2,-w1))}' if cap else f'L{fmt(f(p2,n2,-w1))}'
    return f'M{fmt(f(p0,n0,w0))}Q{fmt(f(p1,n1,wm))} {fmt(f(p2,n2,w1))}{end}Q{fmt(f(p1,n1,-wm))} {fmt(f(p0,n0,-w0))}Z'

OR,ORD,ORL='#ff6a3d','#c93f22','#ff9d74'; GO,GOD,GOL='#ffc83d','#d18c12','#ffeaa8'; VI,VID,VIL='#7a5cf0','#4c33ba','#ab98ff'

# ================================================================== sky and mountains
s.rect(-2,-2,1604,1004,lin([(0,'#1a57cc',1),(.30,'#3f93ee',1),(.62,'#a9dcff',1),(.8,'#fff1dc',1)],0,0,0,900))
SX,SY=66,58
s.circle(SX,SY,700,radg([(0,'#fffbe0',1),(.14,'#fff7d2',.85),(.34,'#d8f1ff',.55),(1,'#9ad6ff',0)],SX,SY,700))
s.path(''.join(f'M{SX} {SY}L{f1(SX+1900*cos(a))} {f1(SY+1900*sin(a))}L{f1(SX+1900*cos(a+.13))} {f1(SY+1900*sin(a+.13))}Z' for a in (.09+pi*k/11 for k in range(22))),'#ffffff',opacity=.12)
s.circle(SX,SY,92,'#fff3b8',opacity=.55); s.circle(SX,SY,66,'#ffe27a')
def peak(x,y,w,h,lit,shade,rock,seed=1):
    """a snowy mountain with a broken ridge: lit from the left"""
    q=random.Random(seed); n=5; L=[(x-w*(k/n)**1.12+q.uniform(-.02,.02)*w,y+h*k/n+q.uniform(-.03,.03)*h) for k in range(1,n+1)]; Rr=[(x+w*(k/n)**1.05+q.uniform(-.02,.02)*w,y+h*k/n+q.uniform(-.03,.03)*h) for k in range(1,n+1)]
    s.poly([(x,y)]+Rr+L[::-1],lit); m=[(x,y)]; 
    for k in range(1,n+1): m.append((x+w*(.05 if k%2 else -.12)*(.5+k/n)+q.uniform(-.03,.03)*w,y+h*k/n))
    s.poly([(x,y)]+Rr+m[:0:-1],shade)
    for a,b,d,e in ((-.30,.42,.10,.20),(-.52,.66,.09,.18),(.42,.52,.08,.17),(.24,.74,.10,.16),(-.16,.78,.08,.14)):
        X,Y=x+a*w,y+b*h; s.poly([(X,Y),(X+w*d*.55,Y+h*e*.45),(X+w*d*.2,Y+h*e),(X-w*d*.6,Y+h*e*.55)],rock)
for q in ((90,330,330,330),(760,300,330,360),(1010,360,300,300)): peak(*q,'#dcefff','#a6cdf6','#8bb6ea',seed=q[0])
for q in ((-30,420,300,260),(560,390,300,290),(300,430,230,240)): peak(*q,'#f3faff','#b7d6fa','#93bcee',seed=q[0]+7)
def pine(x,y,h,col='#1f8f7c',seed=1):
    """a fir tree with snow on its branches; x,y = foot"""
    w=h*.52; s.rect(x-h*.035,y-h*.14,h*.07,h*.14,'#7a4a3a')
    for k in range(4):
        t=y-h*(.10+.21*k); W=w*(1-.2*k); top=t-h*.34; e=[(x-W/2+W*i/6,t+(h*.03 if i%2 else 0)) for i in range(7)]
        s.poly([(x,top)]+e[::-1],col); s.poly([(x,top)]+e[3:][::-1]+[(x+W*.03,t-h*.05)],mix(col,'#0d2a5c',.38))
        s.path(f'M{f1(x)} {f1(top-1)}L{f1(x-W*.30)} {f1(t-h*.10)}Q{f1(x-W*.20)} {f1(t-h*.12)} {f1(x-W*.14)} {f1(t-h*.07)}Q{f1(x-W*.05)} {f1(t-h*.14)} {f1(x+W*.04)} {f1(t-h*.10)}Q{f1(x+W*.12)} {f1(t-h*.15)} {f1(x+W*.22)} {f1(t-h*.13)}Z','#ffffff')
def snow(pts,col,edge=None):
    d=curve([(pts[0][0],1010,0),(pts[0][0],pts[0][1],0)]+pts[1:-1]+[(pts[-1][0],pts[-1][1],0),(pts[-1][0],1010,0)]); s.path(d,col)
    if edge: s.path(curve(pts,False),stroke=edge,sw=7)
snow([(-10,610),(160,590),(420,640),(700,600),(960,640),(1300,600),(1610,620)],'#b4d6fb')
for x,y,h in ((36,630,112),(88,626,86),(128,628,68),(238,622,60),(266,626,84),(522,654,92),(556,652,70)): pine(x,y,h,'#3a9aa8')
snow([(-10,690),(200,664),(480,712),(760,680),(1000,716),(1300,680),(1610,700)],'#cfe6fe','#f4faff')
snow([(-10,800),(220,770),(520,812),(800,790),(1100,820),(1610,780)],'#e9f5ff','#ffffff')
s.path(curve([(-10,1010,0),(-10,906,0),(180,892),(460,934),(760,906),(1100,950),(1610,900,0),(1610,1010,0)]),'#bfdcfb')
s.path('M-10 742C160 716 300 742 420 768S700 800 800 762',stroke='#a9cdf7',sw=6); s.path('M-10 756C160 730 300 756 420 782S700 814 800 776',stroke='#a9cdf7',sw=6)

# ================================================================== the rival: buried in a mountain of photos
ID=s._uid; NP=12
def thumbs():
    """twelve little photos, defined once and copied hundreds of times; 72 wide, 60 high, centre at 0,0"""
    W=lambda bg,body: f'<rect x="-36" y="-30" width="72" height="60" rx="5" fill="#fff"/><rect x="-30" y="-24" width="60" height="44" rx="2" fill="{bg}"/>'+body
    E=lambda x,y,rx,ry,f: f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}"/>'; P=lambda d,f: f'<path d="{d}" fill="{f}"/>'
    T=[W('#ffb35c',E(8,-2,9,9,'#fff3a6')+P('M-30 4H30V20H-30Z','#3f7fe0')+P('M-30 12Q-10 8 4 14T30 13V20H-30Z','#ffe0a3')),
       W('#9fe0ff',P('M-30 12Q-10 -4 10 8T30 6V20H-30Z','#4fbf6a')+P('M-13 -2h4v14h-4Z','#8a5a3a')+E(-11,-6,10,10,'#2a9a5a')),
       W('#ff9fc4',P('M-13 -14L-9 -4H9L13 -14V8A13 11 0 0 1 -13 8Z','#6b5fa8')+E(-5,3,2.6,3.2,'#fff3a6')+E(5,3,2.6,3.2,'#fff3a6')),
       W('#bfe6ff',P('M-30 12H30V20H-30Z','#7ccf6a')+P('M-14 -2H14V14H-14Z','#fff0d0')+P('M-19 -1L0 -18L19 -1Z','#e8505f')+P('M-4 4H4V14H-4Z','#7a4a8a')),
       W('#8a6bf0',P('M-15 20C-15 8 15 8 15 20Z','#ffc83d')+E(0,-3,9,10,'#c98a5e')+P('M-10 -4C-10 -18 10 -18 10 -4C4 -10 -4 -10 -10 -4Z','#3a2350')),
       W('#7fe0d0',''.join(E(round(9*cos(a),1),round(-3+9*sin(a),1),6,6,'#ff6f9a') for a in (0,1.26,2.51,3.77,5.03))+E(0,-3,5,5,'#ffe27a')+P('M-1.500 8H1.500V20H-1.500Z','#2a9a5a')),
       W('#ffe08a',P('M-30 12H30V20H-30Z','#8f9ad0')+P('M-20 10V2H-12L-7 -8H8L14 2H20V10Z','#3a78e8')+P('M-5 -5H1V1H-8ZM4 -5H7L11 1H4Z','#dff3ff')+E(-11,11,5,5,'#2b2150')+E(11,11,5,5,'#2b2150')),
       W('#8fc8ff',P('M-30 20L-10 -14L4 8L12 -4L30 20Z','#6a86c8')+P('M-10 -14L-16 -4L-10 -6L-5 -2Z','#ffffff')),
       W('#ffc9dd',P('M-11 0L0 19L11 0Z','#e0a05a')+E(0,-4,12,10,'#fff6ea')+E(4,-12,3.5,3.5,'#e8505f')),
       W('#4f9cf0',P('M14 -2C6 -14 -10 -12 -16 -2C-10 8 6 10 14 -2ZM-14 -2L-25 -10V6Z','#ff9a3d')+E(6,-5,2.4,2.4,'#2b2150')),
       W('#c9f0a0',P('M-12 -10C-18 -10 -19 4 -13 4L-10 -4ZM12 -10C18 -10 19 4 13 4L10 -4Z','#8a5a3a')+E(0,-1,12,12,'#e0b070')+E(-4,-4,2,2.6,'#2b2150')+E(4,-4,2,2.6,'#2b2150')+E(0,2,3.4,2.4,'#2b2150')),
       W('#bcd8ff',P('M-11 -8A11 11 0 0 1 11 -8C11 0 5 6 3 9H-3C-5 6 -11 0 -11 -8Z','#ff7a4d')+P('M-3 -19C-7 -10 -4 2 -2 9H2C4 2 7 -10 3 -19Z','#ffd86a')+P('M-3 11H3V16H-3Z','#8a5a3a'))]
    for k,b in enumerate(T): s.defs.append(f'<g id="{ID}t{k}">{b}</g>')
    s.defs.append(f'<g id="{ID}t{NP}"><rect x="-36" y="-30" width="72" height="60" rx="5" fill="#e3ecff"/><path d="M-36 14H36V25a5 5 0 0 1 -5 5H-31a5 5 0 0 1 -5 -5Z" fill="#c6d6f8"/></g>')
thumbs(); s.defs.append(f'<rect id="{ID}sh" x="-36" y="-30" width="72" height="60" rx="5" fill="#16267c"/>')
def photo(k,x,y,sc,rot,sq=1): s.raw(f'<use href="#{ID}t{k}" transform="translate({f1(x)} {f1(y)})'+(f' scale(1 {sq:.2f})' if sq!=1 else '')+f' rotate({f1(rot)}) scale({sc:.2f})"/>')
LP=[(1440,150),(1356,270),(1268,390),(1190,500),(1120,610),(1086,690),(1190,745),(1282,800),(1300,880),(1352,960),(1420,1010)]; RP=[(1440,150),(1500,230),(1570,330),(1660,450)]
def at_y(P,y):
    for (a,b),(e,f) in zip(P,P[1:]):
        if b<=y<=f: return a+(e-a)*(y-b)/(f-b)
    return P[-1][0]
s.path(curve([(1440,196,0)]+LP[1:]+[(1660,1010,0)]+RP[::-1][:-1]),'#6f8fd6')
q=random.Random(12); HEAP=[]; y=168
while y<1010:
    z=.52+.80*(y-150)/820; a,b=at_y(LP,y)+18*z,min(1650,at_y(RP,y) if y<450 else 1650)-10*z; x=a+q.uniform(0,26)*z
    while x<b: HEAP.append((x,y+q.uniform(-9,9)*z,z*q.uniform(.92,1.12),q.uniform(-42,42))); x+=q.uniform(44,60)*z
    y+=27*z
RX,RY=1452,566                                                         # the rival's eye
def heap(lo,hi):
    last=-1
    for x,y,z,r in HEAP:
        if not lo<=y<hi: continue
        k=q.choice([v for v in range(NP+1) if v!=last]); last=k; photo(k,x,y,z,r,.86); e=x-(1448+34*sin(y/52)+(y-150)*.06); 
        if e>0: s.raw(f'<use href="#{ID}sh" transform="translate({f1(x)} {f1(y)}) scale(1 .86) rotate({f1(r)}) scale({z:.2f})" opacity="{min(.27,.13+e*.0016):.2f}"/>')
heap(0,562)
RV,RVD,RVL='#8f8ac0','#5f5a96','#bdb8e6'
def rival():
    """the same kind of machine, gray and tired, up to its eye in photos"""
    s.path('M1392 520C1430 545 1450 556 1500 566',stroke=RVD,sw=42,cap='butt'); s.path('M1392 514C1430 539 1450 550 1500 560',stroke=RV,sw=28,cap='butt')
    b='M1506 470H1582A38 38 0 0 1 1620 508V590A38 38 0 0 1 1582 628H1506A38 38 0 0 1 1468 590V508A38 38 0 0 1 1506 470Z'; s.path(b,RVD,stroke=RVD,sw=22); s.path(b,'#d9e6fb',stroke=RV,sw=14)
    with within(b): s.path('M1460 540q30 -10 60 0t60 0t60 0V640H1460Z','#e9c98a'); [glyph(ch,x,y,34,'#8a7fc0') for ch,x,y in (('Y',1500,580),('E',1540,570),('S',1578,590))]
    s.path('M1490 520V508a18 18 0 0 1 18 -18h20',stroke='#ffffff',sw=7)
    s.circle(1376,514,80,RVD); s.circle(1373,511,76,RV); s.circle(1376,514,63,'#3d3768'); s.circle(1376,514,58,'#eef3ff')
    with within('<circle cx="1376" cy="514" r="58"/>'):
        s.circle(1370,500,33,'#7f9fd0'); s.circle(1370,498,18,NIGHT); s.circle(1362,489,7,'#ffffff'); s.path('M1310 440H1440V492Q1376 470 1310 506Z',RVL); s.path('M1310 506Q1376 470 1440 492',stroke=RVD,sw=7); s.path('M1330 560Q1376 540 1424 556V580H1330Z',RVL)
    s.path('M1310 470A76 76 0 0 1 1350 440',stroke='#dcd8f7',sw=8); s.path('M1452 430C1466 452 1470 464 1456 470C1442 470 1440 456 1452 430Z','#8fe0ff'); s.path('M1476 396C1487 414 1490 424 1479 428C1468 428 1467 416 1476 396Z','#8fe0ff')
rival(); heap(562,1010)

# ------------------------------------------------------------------ the ski lift brings still more photos
def tub(x,y,rot,load=True):
    s.line(x,y-6,x,y+34,'#0d2a5c',6); s.circle(x,y-6,10,'#0d2a5c'); s.circle(x,y-6,4.5,GO)
    with s.at(x,y+34,1,rot):
        if load:
            for k,(a,b,z,r) in enumerate(((-34,2,.72,-20),(30,0,.72,24),(-6,-10,.78,6))): photo((k*5+2)%NP,a,b,z,r)
        s.path('M-62 8H62L48 62A12 12 0 0 1 36 70H-36A12 12 0 0 1 -48 62Z',VID); s.path('M-62 8H34L22 70H-36A12 12 0 0 1 -48 62Z',VI); s.rect(-68,0,136,15,VIL,r=7); s.path('M-46 24l8 30',stroke=VIL,sw=6)
s.path('M760 -20Q1160 96 1610 22',stroke='#0d2a5c',sw=6); tub(1160,48,0); 
for k,(x,y,z,r) in enumerate(((1512,58,.70,-62),(1500,84,.66,-28),(1476,82,.66,-76),(1468,112,.64,-20),(1444,120,.62,34),(1436,150,.62,-8))): photo((k*3+1)%NP,x,y,z,r)
def tipped(x,y,rot):
    s.line(x,y-6,x,y+30,'#0d2a5c',6); s.circle(x,y-6,10,'#0d2a5c'); s.circle(x,y-6,4.5,GO)
    with s.at(x,y+40,1,rot):
        s.path('M-62 -26H62L48 28A12 12 0 0 1 36 36H-36A12 12 0 0 1 -48 28Z',VID); s.path('M-62 -26H34L22 36H-36A12 12 0 0 1 -48 28Z',VI); s.path('M-46 -10l8 30',stroke=VIL,sw=6); s.ellipse(0,-26,66,15,VIL); s.ellipse(0,-26,54,9,'#2b1f6e')
        for k,(a,b,z,r) in enumerate(((-30,-32,.66,40),(4,-34,.62,64))): photo((k*7+3)%NP,a,b,z,r)
tipped(1552,26,-64)

# ================================================================== the machine
AX=13.5; EX,EY=378,338; ca,sa=cos(rad(AX)),sin(rad(AX))
def onaxis(x,y=0): return EX+x*ca-y*sa,EY+x*sa+y*ca                      # a point on the slanting line eye, link, tank
# ------------------------------------------------------------------ the photo on its line
s.path('M-10 118Q150 96 430 -10',stroke='#0d2a5c',sw=6)
def cow():
    """a cow on skis; about 150 wide and 170 high"""
    W,B,PK,LN='#ffffff','#33254f','#ffb3c4','#33254f'
    s.path('M-86 58C-70 40 -50 62 -40 66L-52 84C-72 84 -92 76 -86 58Z','#d8efff'); s.circle(-88,44,7,'#ffffff'); s.circle(-74,34,5,'#ffffff')
    for dy,cc in ((8,'#c93f22'),(0,OR)): s.path(f'M-66 {58+dy}L62 {86+dy}Q80 {90+dy} 86 {76+dy}',stroke=cc,sw=9)
    s.line(-58,8,-78,72,'#5a4a86',5); s.line(56,20,70,86,'#5a4a86',5)
    for x,y in ((-16,60),(20,68)): s.path(f'M{x} {y-34}V{y-6}',stroke=W,sw=19,cap='butt'); s.rect(x-11,y-10,22,13,B,r=4)
    s.path(curve([(-30,-22),(28,-22),(46,16),(34,50),(2,56),(-32,46),(-42,12)]),W)
    with within(curve([(-30,-22),(28,-22),(46,16),(34,50),(2,56),(-32,46),(-42,12)])): s.path(curve([(10,-30),(50,-20),(54,14),(26,20),(10,2)]),B); s.path(curve([(-50,8),(-24,12),(-16,36),(-34,54),(-56,40)]),B); s.ellipse(6,52,18,12,PK)
    s.path('M-32 -6Q-58 -6 -58 12',stroke=W,sw=17); s.circle(-58,14,10,B); s.path('M36 -6Q58 0 57 22',stroke=B,sw=17); s.circle(57,24,10,W)
    s.path('M-26 -20C-54 -34 -70 -20 -92 -32C-86 -12 -66 -6 -30 -4Z',VI); s.path('M-34 -14Q4 6 38 -14',stroke=VI,sw=15)
    s.path('M-26 -88C-44 -96 -46 -112 -38 -118C-36 -104 -26 -98 -14 -94Z','#ffe3a8'); s.path('M38 -88C56 -96 58 -112 50 -118C48 -104 38 -98 26 -94Z','#ffe3a8')
    s.path(curve([(-30,-74),(-58,-84),(-64,-70),(-34,-58)]),B); s.path(curve([(42,-74),(70,-84),(76,-70),(46,-58)]),W); s.path(curve([(48,-72),(64,-77),(68,-70),(50,-63)]),PK)
    H=curve([(-34,-76),(6,-96),(46,-76),(46,-44),(34,-24),(6,-18),(-22,-24),(-34,-44)]); s.path(H,W)
    with within(H): s.path(curve([(-44,-90),(-4,-100),(2,-66),(-14,-44),(-40,-44)]),B)
    s.ellipse(8,-34,32,21,PK); s.ellipse(-4,-40,4,5.500,'#c9486a'); s.ellipse(20,-40,4,5.500,'#c9486a'); s.path('M-8 -26Q8 -16 24 -26',stroke='#c9486a',sw=4.5)
    s.ellipse(-11,-63,7.5,9.500,'#ffffff'); s.ellipse(-9,-62,4.5,6.500,LN); s.ellipse(27,-63,5.5,7.500,LN); s.circle(25,-66,2.2,'#ffffff'); s.circle(-11,-65,2,'#ffffff')
    s.path('M-36 -84Q6 -110 48 -84L46 -74Q6 -98 -34 -74Z',GO); s.rect(-18,-108,22,17,'#4fd8e8',r=7,stroke=OR,sw=5); s.rect(10,-108,22,17,'#4fd8e8',r=7,stroke=OR,sw=5)
def bigphoto(x,y,w,h,rot):
    with s.at(x,y,1,rot):
        s.rect(-w/2+8,-h/2+12,w,h,NIGHT,r=12,opacity=.28); s.rect(-w/2,-h/2,w,h,'#ffffff',r=12); a,b=-w/2+13,-h/2+13; A,B=w-26,h-44; s.rect(-w/2,h/2-10,w,10,'#d5def5',r=5)
        with within(f'<rect x="{f1(a)}" y="{f1(b)}" width="{f1(A)}" height="{f1(B)}" rx="6"/>'):
            s.rect(a,b,A,B,lin([(0,'#38b6f0',1),(1,'#c8f2ff',1)],0,b,0,b+B)); s.poly([(a-10,40),(a+50,-46),(a+112,40)],'#7fb4ea'); s.poly([(a+50,-46),(a+34,-23),(a+48,-28),(a+60,-20),(a+66,-24)],'#ffffff')
            s.path(f'M{f1(a)} 18Q-20 24 {f1(a+A)} 66V{f1(b+B+4)}H{f1(a)}Z','#f4fbff'); s.path(f'M{f1(a)} 60Q-20 60 {f1(a+A)} 104V{f1(b+B+4)}H{f1(a)}Z','#c3e0fa')
            s.raw(f'<g transform="translate(2 {f1(b+B/2+20)}) scale(.80)">'); cow(); s.raw('</g>')
        for x_ in (-w*.30,w*.30): s.rect(x_-8,-h/2-22,16,38,'#e0a25a',r=4); s.rect(x_+1,-h/2-22,7,38,'#b8742f',r=3); s.rect(x_-9,-h/2-6,18,5,'#8d95b8')
PX,PY,PW,PH=150,226,256,232
bigphoto(PX,PY,PW,PH,-6)

s.path('M470 712C560 700 640 742 742 716',stroke='#a9cdf7',sw=4); s.path('M470 720C560 708 640 750 742 724',stroke='#a9cdf7',sw=4)
with s.at(706,676,.46): cow()

# ------------------------------------------------------------------ the eye on its tripod
def leg(x0,y0,x1,y1,w0,w1):
    s.ellipse(x1+8,y1+4,34,9,'#8db4e6',opacity=.7); s.path(taper((x0,y0),((x0+x1)/2,(y0+y1)/2),(x1,y1),w0,w1),VID); s.path(taper((x0-w0*.14,y0),((x0+x1)/2-w0*.14,(y0+y1)/2),(x1-w1*.14,y1),w0*.66,w1*.62),VI); s.path(taper((x0-w0*.30,y0+30),((x0+x1)/2-w0*.27,(y0+y1)/2),(x1-w1*.3,y1-20),6,5),VIL)
    s.rect(x1-w1*.5-7,y1-24,w1+14,26,GOD,r=8); s.rect(x1-w1*.5-7,y1-24,w1+5,26,GO,r=8)
leg(412,470,424,838,40,30); leg(398,462,330,872,44,32); leg(428,462,526,880,44,32)
s.path('M344 432H476L462 498A20 20 0 0 1 442 512H376A20 20 0 0 1 356 498Z',GOD); s.path('M344 432H448L440 498A20 20 0 0 1 424 512H376A20 20 0 0 1 356 498Z',GO)
with s.at(EX,EY,1,AX):
    B='M0 -126C60 -126 96 -104 128 -92H160V92H128C96 104 60 126 0 126Z'; s.path(B,OR)
    with within(B): s.path('M-10 26C60 40 110 34 170 22V130H-10Z',ORD); s.path('M20 -108C60 -106 90 -92 122 -78',stroke=ORL,sw=11); s.rect(98,-130,16,260,VI); s.rect(98,30,16,110,VID)
def collar(x,w,r,bolt=True):
    s.rect(x,-r,w,2*r,VID,r=9); s.rect(x,-r,w,r*1.30,VI,r=9); s.rect(x+5,-r+9,6,r*.8,VIL,r=3)
def chamber(x,L,r,seed,letters=False):
    """a glass chamber of the link, with what the eye saw streaming through"""
    q=random.Random(seed); S=f'<rect x="{x}" y="{-r}" width="{L}" height="{2*r}" rx="30"/>'
    s.rect(x,-r,L,2*r,'#12307f',r=30)
    with within(S):
        s.rect(x,-r,L,2*r,lin([(0,'#3b7fe8',1),(1,'#14307f',1)],0,-r,0,r))
        for k in range(3): Y=-r*.55+k*r*.55; s.path(f'M{x-10} {f1(Y)}q{f1(L*.3)} {(-1)**k*22} {f1(L*.6)} 0t{f1(L*.6)} 0',stroke='#7fc4ff',sw=8,opacity=.55)
        P=[p_ for p_ in scatter((x+15,-r+16,x+L-15,r-16),25,q,900) if not (p_[1]<-r+36 and p_[0]<x+L*.72)]
        for k,(a,b) in enumerate(P):
            cc=['#ffffff','#ffb3c4',GO,'#4fd8e8',OR,'#c9b8ff'][k%6]
            if letters and k%2==0: glyph('COWSKI'[k//2%6],a,b,25,cc)
            else: s.raw(f'<rect x="{f1(a-8)}" y="{f1(b-8)}" width="16" height="16" rx="3" fill="{cc}" transform="rotate({q.randrange(90)} {f1(a)} {f1(b)})"/>')
    s.rect(x,-r,L,2*r,'none',r=30,stroke='#dff4ff',sw=6); s.path(f'M{x+17} {-r+34}q2 -16 18 -18h{f1(L*.32)}',stroke='#ffffff',sw=8); s.path(f'M{x+L-16} {r-34}q-2 14 -14 16',stroke='#ffffff',sw=6,opacity=.6)
with s.at(EX,EY,1,AX):
    s.rect(160,-46,320,92,ORD); s.rect(160,-46,320,52,OR)
    chamber(186,108,62,3); chamber(318,108,62,5,True)
    collar(158,30,82); collar(292,28,76); collar(424,34,84)
# eyeball, iris and lid
s.circle(EX+8,EY+12,134,'#0d2a5c',opacity=.25); s.circle(EX,EY,134,GOD); s.circle(EX-2,EY-3,129,GO); s.circle(EX,EY,112,'#7a2412'); s.path(f'M{EX-116} {EY-32}A120 120 0 0 1 {EX-40} {EY-112}',stroke=GOL,sw=8)
EB=f'<circle cx="{EX}" cy="{EY}" r="104"/>'; s.circle(EX,EY,104,radg([(0,'#ffffff',1),(.7,'#f1f8ff',1),(1,'#b9d3f7',1)],EX-24,EY-20,118))
with within(EB):
    ix,iy=EX-34,EY-8; s.circle(ix,iy,68,'#0a5f86'); s.circle(ix,iy,63,radg([(0,'#7ff0e0',1),(.55,'#1fc0c8',1),(1,'#0f86b8',1)],ix,iy,63)); s.path(''.join(f'M{f1(ix+36*cos(a))} {f1(iy+36*sin(a))}L{f1(ix+57*cos(a))} {f1(iy+57*sin(a))}' for a in (pi*k/12 for k in range(24))),stroke='#d6fff6',sw=4,opacity=.7)
    s.circle(ix,iy,35,NIGHT); s.circle(ix-17,iy-20,14,'#ffffff'); s.circle(ix+14,iy+16,7,'#ffffff',opacity=.8)
    s.path(f'M{EX-120} {EY-120}H{EX+120}V{EY-44}Q{EX+24} {EY-98} {EX-120} {EY-62}Z',OR); s.path(f'M{EX+120} {EY-44}Q{EX+24} {EY-98} {EX-120} {EY-62}',stroke='#7a2412',sw=9)

s.path(''.join(f'M{f1(EX-1+(119 if k%5 else 115)*cos(a))} {f1(EY-2+(119 if k%5 else 115)*sin(a))}L{f1(EX-1+127*cos(a))} {f1(EY-2+127*sin(a))}' for k,a in enumerate(rad(18+k*9) for k in range(17))),stroke='#a5650a',sw=4)
def star(x,y,z,col='#ffffff'): e=z*.24; s.path(f'M{f1(x)} {f1(y-z)}Q{f1(x+e*.5)} {f1(y-e*.5)} {f1(x+z)} {f1(y)}Q{f1(x+e*.5)} {f1(y+e*.5)} {f1(x)} {f1(y+z)}Q{f1(x-e*.5)} {f1(y+e*.5)} {f1(x-z)} {f1(y)}Q{f1(x-e*.5)} {f1(y-e*.5)} {f1(x)} {f1(y-z)}Z',col)

# ------------------------------------------------------------------ the chat bubble: a glass tank of letter soup
TX0,TY0,TW,TH,TR=832,272,404,322,104
BUB=f'M{TX0+TR} {TY0}H{TX0+TW-TR}A{TR} {TR} 0 0 1 {TX0+TW} {TY0+TR}V{TY0+TH-TR}A{TR} {TR} 0 0 1 {TX0+TW-TR} {TY0+TH}H1090C1074 622 1054 642 1030 668H980C986 646 980 616 958 {TY0+TH}H{TX0+TR}A{TR} {TR} 0 0 1 {TX0} {TY0+TH-TR}V{TY0+TR}A{TR} {TR} 0 0 1 {TX0+TR} {TY0}Z'
for a,b,w in ((872,812,1),(1196,1266,-1)): s.path(f'M{a} 560L{b} 872',stroke=VID,sw=34,cap='butt'); s.path(f'M{a-5} 560L{b-5} 872',stroke=VI,sw=20,cap='butt'); s.path(f'M{a-11} 600L{b-11} 860',stroke=VIL,sw=5,cap='butt')
s.raw('<g transform="translate(10 14)">'); s.path(BUB,NIGHT,stroke=NIGHT,sw=30,opacity=.22); s.raw('</g>')
s.path(BUB,ORD,stroke=ORD,sw=34); s.raw('<g transform="translate(-3 -4)">'); s.path(BUB,stroke=OR,sw=26); s.raw('</g>'); s.path(BUB,'#d9f2ff')
SY0=360
with within(BUB):
    s.rect(TX0,TY0,TW,120,lin([(0,'#a9dcff',1),(1,'#eefaff',1)],0,TY0,0,SY0))
    s.path(f'M{TX0-10} {SY0}q50 -20 100 0t100 0t100 0t140 0V720H{TX0-10}Z',lin([(0,'#ffd95a',1),(.6,'#ffb52e',1),(1,'#f58a1f',1)],0,SY0,0,690))
    s.path(f'M{TX0-10} {SY0}q50 -20 100 0t100 0t100 0t140 0',stroke='#fff3b8',sw=9)
    cx,cy=1034,470
    for k,(r0,a0) in enumerate(((70,10),(112,120),(150,230),(188,20))): s.path('M'+'L'.join(f'{f1(cx+(r0+i*1.6)*1.12*cos(rad(a0+i*7)))} {f1(cy+(r0+i*1.6)*.66*sin(rad(a0+i*7)))}' for i in range(22)),stroke='#ffe58a',sw=13,opacity=.75)
    P=[[cx+rx*cos(2*pi*m/n+rad(a0)),cy+6+ry*sin(2*pi*m/n+rad(a0))] for n,rx,ry,a0 in ((10,160,84,14),(5,86,36,50),(1,0,0,0)) for m in range(n)]
    for _ in range(300):                                               # the letters push each other apart until none overlap
        for a in P:
            for b in P:
                if a is b: continue
                dx,dy=a[0]-b[0],(a[1]-b[1])*1.05; D=math.hypot(dx,dy) or 1
                if D<69: a[0]+=dx/D*.8; a[1]+=dy/D*.8
            X,Y=a[0]-cx,a[1]-484; e=(abs(X)/164)**3.2+(abs(Y)/80)**3.2
            if e>1: f_=e**(-1/3.2); a[0],a[1]=cx+X*f_,484+Y*f_
    for k,(x,y) in enumerate(P):
        ch='AKTRBEOMYHDUSPGL'[k]; cc=[VID,'#ffffff','#e2451f'][k%3]; r_=max(-30,min(30,(x-cx)*(-.16 if y<cy else .16)+(k%5-2)*5))
        s.raw(f'<g transform="rotate({f1(r_)} {f1(x)} {f1(y)})">'); glyph(ch,x+3,y+5,54,'#c46a12'); glyph(ch,x,y,54,cc); s.raw('</g>')
    glyph('N',1009,639,38,'#c46a12'); glyph('N',1006,635,38,VID)
    for a,b,r in ((866,412,8),(1206,404,10),(1112,388,7),(1212,500,7),(862,520,8)): s.circle(a,b,r,'#fff3b8',opacity=.85)
s.path(BUB,stroke='#ffffff',sw=5,opacity=.8); s.path(f'M{TX0+26} {TY0+150}V{TY0+112}A84 84 0 0 1 {TX0+112} {TY0+26}h64',stroke='#ffffff',sw=17,opacity=.9); s.circle(TX0+212,TY0+27,8.5,'#ffffff',opacity=.9); s.path(f'M{TX0+TW-26} {TY0+TH-150}v40a84 84 0 0 1 -40 72',stroke='#ffffff',sw=10,opacity=.55)

# ------------------------------------------------------------------ taps, counter, mug and bowl
def brass(d,w): s.path(d,stroke=GOD,sw=w,cap='butt'); s.raw(f'<g transform="translate({f1(-w*.10)} {f1(-w*.10)})">'); s.path(d,stroke=GO,sw=w*.72,cap='butt'); s.raw('</g>'); s.raw(f'<g transform="translate({f1(-w*.24)} {f1(-w*.24)})">'); s.path(d,stroke=GOL,sw=w*.14,cap='butt'); s.raw('</g>')
s.path('M800 858H1296L1322 896H778Z','#ffcf8a'); s.path('M800 858H1296L1299 863H796Z','#ffe6bd')
for x in (900,1050,1200): s.line(x,862,x+(x-1050)*.055,896,'#e0a25a',3.5)
s.ellipse(890,888,80,9,'#a5622c',opacity=.4); s.ellipse(1130,890,146,10,'#a5622c',opacity=.4)
s.path('M1240 712V804',stroke='#ff9f24',sw=44,cap='butt'); s.path('M1230 712V804',stroke='#ffd766',sw=14,cap='butt')
s.path('M890 726q9 14 0 20q-9 -6 0 -20Z','#ffb52e',stroke='#ff9f24',sw=3)
brass('M1004 684H906a16 16 0 0 0 -16 16V712',26); brass('M1004 684H1224a16 16 0 0 1 16 16V712',46)
s.rect(877,706,28,15,GOD,r=5); s.rect(877,706,21,15,GO,r=5); s.rect(1208,704,64,18,GOD,r=6); s.rect(1208,704,48,18,GO,r=6)
s.rect(966,660,76,50,GOD,r=12); s.rect(966,660,63,45,GO,r=12); s.rect(975,667,36,7,GOL,r=3)
def standing(text,x,y,size,seed,cols=(VID,'#e2451f','#0d2a5c')):
    """fat letters that stick out of the soup; x = left end, y = middle"""
    q=random.Random(seed); k=0
    for ch in text:
        w=text_w(ch,size,900)
        if ch!=' ':
            r_=q.uniform(-9,9); dy=q.uniform(-4,4); s.raw(f'<g transform="rotate({f1(r_)} {f1(x+w/2)} {f1(y)})">'); n=len(s.out); glyph(ch,x+w/2,y+dy,size,'#ffffff'); g=s.out.pop(); k_=float(re.search(r'scale\(([\d.]+)',g).group(1)); s.out.append(g.replace(' d="',f' stroke="#ffffff" stroke-width="{11/k_:.0f}" stroke-linejoin="round" d="')); s.rect(x+w*.3,y+dy-size*.17,w*.4,size*.34,'#ffffff'); glyph(ch,x+w/2,y+dy,size,cols[k%len(cols)]); s.raw('</g>'); k+=1
        x+=w+size*.075
def vessel(x,top,base,w,foot,ry,col,stripe):
    """back rim and soup, to be called before the letters; returns the front"""
    s.ellipse(x,top,w/2,ry,darken(col,.4)); s.ellipse(x,top+4,w/2-9,ry-5,'#ffb52e'); s.ellipse(x-w*.05,top+2,w/2-w*.12,ry-9,'#ffd766')
    def front():
        d=f'M{f1(x-w/2)} {f1(top)}A{f1(w/2)} {f1(ry)} 0 0 0 {f1(x+w/2)} {f1(top)}C{f1(x+w*.49)} {f1(top+(base-top)*.62)} {f1(x+foot*.62)} {f1(base)} {f1(x+foot/2)} {f1(base)}H{f1(x-foot/2)}C{f1(x-foot*.62)} {f1(base)} {f1(x-w*.49)} {f1(top+(base-top)*.62)} {f1(x-w/2)} {f1(top)}Z'; s.path(d,col)
        with within(d):
            s.path(f'M{f1(x+w*.16)} {f1(top)}C{f1(x+w*.2)} {f1(base-10)} {f1(x)} {f1(base)} {f1(x)} {f1(base+6)}H{f1(x+w)}V{f1(top)}Z',darken(col,.24)); s.path(f'M{f1(x-w)} {f1(top+(base-top)*.52)}Q{f1(x)} {f1(top+(base-top)*.52+ry*1.6)} {f1(x+w)} {f1(top+(base-top)*.52)}',stroke=stripe,sw=round((base-top)*.12,1))
        s.path(f'M{f1(x-w/2)} {f1(top)}A{f1(w/2)} {f1(ry)} 0 0 0 {f1(x+w/2)} {f1(top)}',stroke=lighten(col,.55),sw=8); s.path(f'M{f1(x-w*.40)} {f1(top+ry*1.0)}Q{f1(x-w*.39)} {f1(top+(base-top)*.52)} {f1(x-w*.30)} {f1(top+(base-top)*.74)}',stroke=lighten(col,.6),sw=7)
    return front
s.path('M938 812h16a24 24 0 0 1 0 50h-22',stroke=VID,sw=15); f=vessel(888,804,892,118,74,17,VI,GO); standing('COW',834,780,47,4); f()
def pour():
    """the long answer lands in the bowl: in front of the back rim, with a ring on the soup"""
    with within('<ellipse cx="1126" cy="810" rx="149" ry="27"/>'): s.ellipse(1240,808,46,12,'#fff3c4'); s.ellipse(1240,808,35,8.5,'#ffc53a')
    s.path('M1218 726V805A22 6.5 0 0 0 1262 805V726Z','#ff9f24'); s.path('M1223 726V808Q1230 810.5 1237 811V726Z','#ffd766')
f=vessel(1126,806,896,316,150,32,VI,GO); pour(); standing('A COW ON',990,763,43,2); standing('SKIS! ODD!',986,801,42,6); f()
s.rect(778,894,544,120,'#7a4bd8'); s.rect(778,894,544,13,'#ffb86a'); s.rect(778,906,544,5,'#c97a3a')
for x in range(842,1322,68): s.line(x,912,x,1002,'#5f36b8',4)
def button(x,y,w,text):
    s.rect(x-w/2+4,y-28,w,68,NIGHT,r=30,opacity=.30); s.rect(x-w/2-6,y-36,w+12,76,'#ffffff',r=36); s.rect(x-w/2,y-30,w,64,GOD,r=30); s.rect(x-w/2,y-32,w,57,GO,r=28); s.label(x,y-5,text,size=42,color=INK,weight=800)
button(908,954,226,'One word'); button(1182,954,206,'Explain')

# ------------------------------------------------------------------ Chip bolts on the new link
BX,BY=onaxis(441,-6); CX,CY,CS=640,230,190; WA=-3
def onspan(d): a=rad(WA); return BX+d*sin(a),BY-d*cos(a)
h1,h2=onspan(208),onspan(150); sh=(CX+.44*CS,CY+.06*CS)
s.arm(sh[0],sh[1]-10,(sh[0]+h1[0])/2+4,sh[1]-46,*h1,CS,GO); s.arm(sh[0],sh[1]+14,(sh[0]+h2[0])/2+4,sh[1]+46,*h2,CS,GO)
s.chip(CX,CY,CS,pose='sit',mood='joy',color=GO,shoes='#ff4f5e',arms=False,shadow=False,look=(5,4))
with s.at(CX,CY,CS/200):
    s.path('M-88 70C-112 52 -124 40 -150 26C-160 36 -164 46 -164 60C-136 66 -116 80 -88 94Z','#18a58e'); s.path('M-150 26C-160 36 -164 46 -164 60L-152 63C-152 50 -148 40 -139 32Z','#ffffff'); s.path('M-97 60C-60 80 60 80 97 60L99 84C60 106 -60 106 -99 84Z','#2fd0b4'); s.path('M20 76C50 75 80 68 97 60L99 84C70 98 50 101 24 101Z','#18a58e'); [s.path(f'M{x} {y}l6 23',stroke='#ffffff',sw=10,cap='butt') for x,y in ((-62,73.5),(-14,75.5),(34,74.5))]
    HAT='M-88 -86C-92 -172 92 -172 88 -86Z'; s.path(HAT,VI)
    with within(HAT): s.path('M100 -90V-170H30C70 -146 66 -110 56 -86Z',VID); s.path('M-100 -112l25 -16l25 16l25 -16l25 16l25 -16l25 16l25 -16l25 16',stroke=GO,sw=9)
    s.rect(-96,-104,192,28,'#ffffff',r=13); s.rect(20,-104,76,28,'#d5def5',r=13); s.rect(16,-104,40,28,'#d5def5'); s.circle(0,-156,22,'#ffffff'); s.path('M8 -135A22 22 0 0 0 21 -163A26 26 0 0 1 8 -135Z','#c6d2f2')
with s.at(BX,BY,1,WA):                                                 # ring spanner on the bolt
    s.circle(0,0,46,GOD); s.circle(-2,-3,42,GO)
    s.path('M-13 -30L-10 -228H14L17 -30Z','#7f8fc4'); s.path('M-13 -30L-10 -228H4L6 -30Z','#e8eefc'); s.circle(2,-228,19,'#7f8fc4'); s.circle(0,-230,16,'#e8eefc'); s.circle(0,-229,7,'#5f6fa8'); s.circle(2,2,41,'#7f8fc4'); s.circle(-1,-1,37,'#e8eefc'); s.path('M-27 -14A31 31 0 0 1 -8 -30',stroke='#ffffff',sw=7)
    s.poly([(25*cos(pi*k/3+.3),25*sin(pi*k/3+.3)) for k in range(6)],VID); s.poly([(21*cos(pi*k/3+.3)-1,21*sin(pi*k/3+.3)-2) for k in range(6)],VI)
for h in (h1,h2): hand(*h,-6,1.02,'fist')

# ------------------------------------------------------------------ in front: the few photos this machine needed, and the old parts
def sled(x,y,k=1):
    with s.at(x,y,k):
        s.ellipse(8,58,150,13,'#8db4e6',opacity=.75)
        s.path('M128 6C160 -30 196 10 172 48C150 78 120 52 84 60',stroke='#e2451f',sw=6)
        for dy,cc in ((8,'#a5342a'),(0,'#e8505f')): s.path(f'M-118 {44+dy}H96C132 {44+dy} 140 {22+dy} 134 {4+dy}',stroke=cc,sw=11)
        for x_ in (-84,0,76): s.path(f'M{x_} 8V44',stroke='#a5342a',sw=10)
        s.rect(-124,-8,244,19,'#c97a3a',r=6); s.rect(-124,-8,244,8,'#ffc88a',r=4)
        for i,(a,b,z,r) in enumerate(((-72,-26,1.02,-8),(-4,-24,1.02,5),(62,-26,1.02,-3),(-42,-52,1.0,9),(28,-54,1.0,-10),(-6,-80,.98,3))): photo((i*5+3)%NP,a,b,z,r,.92)
sled(140,902,.92)
def oldparts(x,y,k=1):
    """replaced: a small dull eye, a thin link with one chamber, a small bubble"""
    G,GD,GL='#b9a7a0','#8a7690','#e2d6d2'
    with s.at(x,y,k):
        s.ellipse(-8,40,122,13,'#8db4e6',opacity=.7)
        s.path('M52 -66H98A22 22 0 0 1 120 -44V-18A22 22 0 0 1 98 4H84L66 26L64 4H52A22 22 0 0 1 30 -18V-44A22 22 0 0 1 52 -66Z',GD,stroke=GD,sw=14); s.path('M52 -66H98A22 22 0 0 1 120 -44V-18A22 22 0 0 1 98 4H84L66 26L64 4H52A22 22 0 0 1 30 -18V-44A22 22 0 0 1 52 -66Z','#d6e6f6',stroke=G,sw=8); s.path('M34 -34H116V-18A18 18 0 0 1 98 0H52A18 18 0 0 1 34 -18Z','#e8c98a'); glyph('A',60,-18,24,'#a58fb0'); glyph('B',90,-17,24,'#a58fb0'); s.path('M40 -44a12 12 0 0 1 12 -14h12',stroke='#ffffff',sw=5)
        s.raw('<g transform="translate(-14 26) rotate(-9)">'); s.rect(-84,-11,170,22,GD,r=5); s.rect(-84,-11,170,13,G,r=5); s.rect(-30,-22,60,44,'#a9bfe0',r=12,stroke=GD,sw=5); s.rect(-22,-15,30,7,'#ffffff',r=3); s.rect(-94,-18,14,36,GD,r=4); s.rect(80,-18,14,36,GD,r=4); s.raw('</g>')
        s.circle(-86,-18,45,GD); s.circle(-88,-21,42,G); s.circle(-86,-18,33,'#6a5a78'); s.circle(-86,-18,30,'#eef0f4'); s.circle(-90,-15,16,'#9fb3c4'); s.circle(-90,-15,8.5,'#4a3f5c'); s.path('M-112 -34L-94 -22L-100 -8L-84 4',stroke='#8a7690',sw=3.5); s.path('M-121 -36A40 40 0 0 1 -100 -57',stroke=GL,sw=6)
oldparts(664,910,.80)
snow([(-10,980),(120,966),(300,984),(480,968),(660,976),(790,990)],'#ffffff')
star(292,236,24); star(268,272,11); star(548,478,14); star(574,500,8)

# ------------------------------------------------------------------ words
s.tag(168,464,'Sharper eye',fill='#5b3fd6',size=42,color='#ffffff'); s.tag(690,568,'Double link',fill='#5b3fd6',size=42,color='#ffffff'); s.tag(1050,216,'Bigger chatbot',fill='#5b3fd6',size=42,color='#ffffff'); s.tag(1420,622,'Rival',fill='#ffffff',size=42,color=INK)
s.save('/home/user/sky-book/art/wisconsin-lee-2.svg')
