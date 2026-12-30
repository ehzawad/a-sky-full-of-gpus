import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A painter's studio. The giant canvas is ONE brain scan seen from above. Chip, the program, lays on three colors with a wide brush:
# yellow for the swelling, red for the bright part, blue for the dark part. One run of yellow crossed the middle line. A painter mends just that
# spot with a fine brush, a doctor checks, and the marked copies ride a washing line to the neighbors.
s=Scene('indiana-bakas-1','peach-sky',title='The program paints first, people fix the slips',
 desc='A sunny painter\'s studio with a glass roof. On a giant canvas is a gray brain scan seen from above. Chip, on a ladder, has painted a tumor in three colors: yellow swelling, a red ring for the bright part and a blue middle for the dark part. One run of yellow has spilled across the middle of the brain, and a painter on a stool covers it with a fine brush. A doctor checks through a magnifying glass. Small copies of the marked scan hang on a line that runs out to the neighbors\' windows.')
c=s.c; INK=c.ink; R=random.Random(4)
cos,sin,pi,rad,hyp=math.cos,math.sin,math.pi,math.radians,math.hypot

# ================================================================== helpers
def smooth(pts,closed=False,t=.5):
    """smooth curve through points"""
    n=len(pts); g=(lambda i:pts[i%n]) if closed else (lambda i:pts[max(0,min(n-1,i))])
    d=f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if closed else n-1):
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2); k=t/3
        d+=f'C{f1(p1[0]+(p2[0]-p0[0])*k)} {f1(p1[1]+(p2[1]-p0[1])*k)} {f1(p2[0]-(p3[0]-p1[0])*k)} {f1(p2[1]-(p3[1]-p1[1])*k)} {f1(p2[0])} {f1(p2[1])}'
    return d+('Z' if closed else '')
def quad_map(q,w,h):
    """perspective: a w by h board, middle at (0,0), seen as the four-sided shape q (top left, top right, bottom right, bottom left)"""
    (x0,y0),(x1,y1),(x2,y2),(x3,y3)=q; dx1,dx2,dx3=x1-x2,x3-x2,x0-x1+x2-x3; dy1,dy2,dy3=y1-y2,y3-y2,y0-y1+y2-y3; den=dx1*dy2-dx2*dy1
    G,H=(dx3*dy2-dx2*dy3)/den,(dx1*dy3-dx3*dy1)/den; a,b,d,e=x1-x0+G*x1,x3-x0+H*x3,y1-y0+G*y1,y3-y0+H*y3
    def P(x,y): u,v=x/w+.5,y/h+.5; z=G*u+H*v+1; return (a*u+b*v+x0)/z,(d*u+e*v+y0)/z
    return P
def inside(shape,*draw):
    """draw paths (d, colour) clipped to a shape, so that shading never leaves it"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d,q in draw: s.path(d,q)
    s.raw('</g>')
def fade(col,o0,o1=0,x1=0,y1=0,x2=0,y2=1):
    i=s._id('f'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def glow(col,o):
    i=s._id('g'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o*.5:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def limb(pts,w0,w1,col):
    """a tapered arm or leg through points, with round ends"""
    n=len(pts); A=[];B=[]
    for i,(x,y) in enumerate(pts):
        a,b=pts[max(0,i-1)],pts[min(n-1,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; q=hyp(dx,dy) or 1; w=(w0+(w1-w0)*i/(n-1))/2; A.append((x-dy/q*w,y+dx/q*w)); B.append((x+dy/q*w,y-dx/q*w))
    s.circle(*pts[0],w0/2,col); s.circle(*pts[-1],w1/2,col); s.path(smooth(A)+'L'+smooth(B[::-1])[1:]+'Z',col)
def limb_d(pts,w0,w1):
    """the outline of a limb, to clip a pattern to"""
    n=len(pts); A=[];B=[]
    for i,(x,y) in enumerate(pts):
        a,b=pts[max(0,i-1)],pts[min(n-1,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; q=hyp(dx,dy) or 1; w=(w0+(w1-w0)*i/(n-1))/2; A.append((x-dy/q*w,y+dx/q*w)); B.append((x+dy/q*w,y-dx/q*w))
    return smooth(A)+'L'+smooth(B[::-1])[1:]+'Z'
def bands(pts,cuts,col,h=44):
    """stripes across a limb: cuts = (from, to) along its length, 0 to 1"""
    def at(t):
        i=min(len(pts)-2,int(t*(len(pts)-1))); f=t*(len(pts)-1)-i; a,b=pts[i],pts[i+1]; dx,dy=b[0]-a[0],b[1]-a[1]; q=hyp(dx,dy) or 1; return a[0]+dx*f,a[1]+dy*f,-dy/q*h,dx/q*h
    out=[]
    for u,v in cuts: (x,y,nx,ny),(X,Y,NX,NY)=at(u),at(v); out.append((f'M{f1(x+nx)} {f1(y+ny)}L{f1(X+NX)} {f1(Y+NY)}L{f1(X-NX)} {f1(Y-NY)}L{f1(x-nx)} {f1(y-ny)}Z',col))
    return out
def curve(p0,p1,p2,n=9): return [((1-t)**2*p0[0]+2*t*(1-t)*p1[0]+t*t*p2[0],(1-t)**2*p0[1]+2*t*(1-t)*p1[1]+t*t*p2[1]) for t in [i/(n-1) for i in range(n)]]

# ================================================================== the scan: a brain seen from above, forehead up. The head is 800 wide and 960 long
HA,HB=400,480
def egg(th,a,b):
    cx,sy=cos(th),sin(th); return a*math.copysign(abs(cx)**.90,cx)*(1+.055*sy),b*math.copysign(abs(sy)**.97,sy)
def oval(a,b,n=36): return [egg(2*pi*(k+.5)/n,a,b) for k in range(n)]
def ribbon(L,w0,w1=None,cap=3):
    """a band with a round end along the line L, as a shape, so that it can be seen in perspective"""
    w1=w0 if w1 is None else w1; n=len(L); A=[];B=[]
    for i,(x,y) in enumerate(L):
        a,b=L[max(0,i-1)],L[min(n-1,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; q=hyp(dx,dy) or 1; w=(w0+(w1-w0)*i/(n-1))/2; A.append((x-dy/q*w,y+dx/q*w)); B.append((x+dy/q*w,y-dx/q*w))
    a,b=L[-2],L[-1]; t=math.atan2(b[1]-a[1],b[0]-a[0]); E=[(b[0]+cos(t+pi/2-pi*k/(cap+1))*w1/2,b[1]+sin(t+pi/2-pi*k/(cap+1))*w1/2) for k in range(1,cap+1)]
    return A+E+B[::-1]
def half(side,seed,N=13):
    """one half of the brain: outline, white matter, grooves"""
    r=random.Random(seed); A,B=HA*.842,HB*.856; E=[]
    for k in range(141):
        x,y=egg(rad(-90+180*k/140),A,B); q=max(0,1-abs(x)/70); E.append((x+9*q,y-math.copysign(10*q*q,y)))
    L=[0]
    for a,b in zip(E,E[1:]): L.append(L[-1]+hyp(b[0]-a[0],b[1]-a[1]))
    T=L[-1]
    def at(q,off=0):
        q=max(0,min(T-.01,q)); i=next(j for j in range(len(L)-1) if L[j]<=q<=L[j+1]); f=(q-L[i])/(L[i+1]-L[i]); a,b=E[i],E[i+1]; nx,ny=b[1]-a[1],-(b[0]-a[0]); m=hyp(nx,ny); nx,ny=nx/m,ny/m
        return a[0]+(b[0]-a[0])*f+nx*off,a[1]+(b[1]-a[1])*f+ny*off,nx,ny
    cut=[T*(i+.55+r.uniform(-.17,.17))/(N+.1) for i in range(N)]; dep=[r.uniform(50,88) if i%2 else r.uniform(78,112) for i in range(N)]; dep[N//2]=168; dep[0]=min(dep[0],62); dep[-1]=min(dep[-1],62)
    out=[];inn=[];G=[]; M=[0]+cut+[T]
    for i in range(N+1):
        q0,q1=M[i],M[i+1]; w=q1-q0; notch=r.random()<.45 and w>74
        for f in (.06,.24,.5,.76,.94):
            h=15*(sin(pi*f)**.55)-9-(6 if notch and f==.5 else 0); x,y,_,_=at(q0+w*f,h+r.uniform(-1.5,1.5)); out.append((x,y)); x,y,_,_=at(q0+w*f,h-36); inn.append((x,y))
        if i<N:
            x,y,nx,ny=at(q1); g=dep[i]; tw=r.uniform(-.5,.5) if i!=N//2 else .42; ax,ay=-nx-ny*tw*.6,-ny+nx*tw*.6; z=hyp(ax,ay); ax,ay=ax/z,ay/z; wob=r.choice((-1,1))*r.uniform(5,10)
            out.append((x-nx*6,y-ny*6)); l=[(x+nx*4+ax*(g+4)*f-ay*wob*sin(f*pi*1.6),y+ny*4+ay*(g+4)*f+ax*wob*sin(f*pi*1.6)) for f in (0,.2,.4,.6,.8,1)]; G.append(l)
            if g>84 and r.random()<.75:
                p,q=l[3],l[2]; t=math.atan2(p[1]-q[1],p[0]-q[0])+r.choice((-1,1))*r.uniform(.8,1.1); G.append([q]+[(p[0]+cos(t)*v,p[1]+sin(t)*v) for v in (4,16,r.uniform(30,40))])
    mid=[(9,B*.97),(5,B*.8),(4,B*.6),(3,B*.42),(2,B*.3),(2,0),(2,-B*.32),(3,-B*.44),(4,-B*.6),(5,-B*.8),(9,-B*.97)]
    inn+=[(44,B*.80),(41,B*.64),(41,B*.50),(34,B*.38),(10,B*.30),(-4,B*.2),(-4,-B*.2),(10,-B*.33),(34,-B*.42),(41,-B*.54),(41,-B*.68),(44,-B*.82)]
    for yy,l in ((.70,46),(.52,40),(-.56,40),(-.73,46)): G.append([(3,B*yy),(3+l*.5,B*(yy-.012)),(3+l,B*(yy+.014))])
    f=lambda P:[(side*x,y) for x,y in P]; return f(out+mid),f(inn),[f(g) for g in G]
def brain(P,C,seeds=(3,8),gw=52,lw=11):
    m=lambda L:[P(*q) for q in L]; blob=lambda L,q:s.path(smooth(m(L),True),q)
    blob(oval(HA,HB),C['skin']); blob(oval(HA*.955,HB*.963),C['skull']); blob(oval(HA*.905,HB*.918),C['rim']); blob(oval(HA*.885,HB*.900),C['fluid'])
    for side,sd in zip((-1,1),seeds):
        o,w,G=half(side,sd); blob(o,C['gray']); blob(w,C['white'])
        s.path(''.join(smooth(m(ribbon(l[1:] if len(l)==6 else l,gw*.92,gw)),True) for l in G),C['gray']); s.path(''.join(smooth(m(ribbon(l,lw*1.25,lw*.8)),True) for l in G),C['fluid'])
        f=lambda L:[(side*x,y) for x,y in L]
        for L in ([(112,-96),(146,-66),(168,-10),(158,46),(130,74),(110,40),(102,-10),(100,-58)],[(24,-34),(58,-46),(86,-14),(88,36),(66,78),(34,84),(16,50),(14,4)],[(60,-150),(86,-128),(92,-92),(76,-66),(58,-76),(52,-112)]): blob(f(L),C['deep'])
        for L in ([(6,-86),(20,-112),(44,-146),(66,-176),(82,-184),(80,-160),(62,-126),(48,-92),(30,-64),(8,-58)],[(38,96),(62,92),(88,112),(108,150),(116,196),(106,214),(92,186),(74,150),(50,124)]): blob(f(L),C['fluid'])
    blob([(0,-60),(5,-30),(6,20),(4,60),(0,76),(-4,60),(-6,20),(-5,-30)],C['fluid'])
    for L in ([(0,-HB*.862),(0,-HB*.74),(-1,-HB*.60),(0,-HB*.46),(0,-HB*.31)],[(0,HB*.862),(0,HB*.74),(1,HB*.60),(0,HB*.46),(0,HB*.27)]): blob(ribbon(L,20,9),C['fluid'])
GRAY=dict(skin='#b0acd2',skull='#221a4c',rim='#6f6a9e',fluid='#2d2560',gray='#8783b3',white='#bab6d9',deep='#9591be')
YE,YD,YL='#ffd23f','#f0a81f','#ffee9c'; RE,RD,RL='#ff4667','#d1204f','#ff9aa6'; BL,BD,BLL='#2a9df4','#1a6fd0','#9fdcff'

# ================================================================== outdoors: sky, sea and the house across the lane
HZ=411                                                       # eye level
s.rect(-2,-2,1604,1004,s.grad('#ff7a78','#ff9f86','#ffc9a0','#ffeccb'))
s.circle(64,64,250,glow('#fff0b0',.95)); s.circle(64,64,52,'#fff3bf'); 
for x,y,w,o in ((1392,330,250,.95),(1330,64,190,.0),(150,330,250,.9)): s.cloud(x,y,w,'#fff3e4',opacity=o)
s.rect(1040,HZ,570,400,s.grad('#38b6cf','#1c8fb4','#17789c')); s.rect(1040,HZ,570,5,'#c8f3ee')
for x,y,w in ((1130,436,60),(1200,462,90),(1390,440,60),(1160,500,110),(1392,520,60),(1120,556,70)): s.rect(x,y,w,6,'#8fe0e2',r=3)
def boat(x,y,k):
    with s.at(x,y,k): s.path('M-30 0H34L22 16H-20Z','#8d3a68'); s.path('M0 -6V-66L36 -6Z','#ffffff'); s.path('M-6 -6V-52L-30 -6Z','#ffd23f')
boat(1196,440,.62); boat(1408,432,.4)
s.path('M1040 640C1110 590 1180 600 1250 624C1330 650 1390 610 1460 600V800H1040Z','#1fa88c'); s.path('M1040 690C1120 650 1220 690 1300 676C1370 664 1420 680 1470 660V800H1040Z','#178a78')

# ================================================================== the canvas in perspective
Q=[(236,-34),(1046,36),(1046,786),(236,856)]; P=quad_map(Q,1090,1060)

# ---------------------------------------------------------------- one marked copy of the scan (used many times)
def copy_defs():
    t=[]; keep=s.out; s.out=[]
    s.rect(-46,0,92,112,'#fffaf0',r=4); s.rect(-39,7,78,92,'#17113a',r=2); s.rect(-46,0,92,112,'none',r=4,stroke='#e8cfd6',sw=2)
    m=lambda x,y:(x*.088,53+y*.088); b=lambda L,q:s.path(smooth([m(*p) for p in L],True),q)
    b(oval(HA,HB,14),'#b0acd2'); b(oval(HA*.92,HB*.93,14),'#2d2560')
    for sd in (-1,1):
        b([(sd*x,y) for x,y in ((18,-395),(130,-370),(250,-270),(325,-110),(338,60),(290,240),(190,360),(80,408),(18,400),(14,0))],'#bab6d9')
        for a,z in (((325,-160),(190,-110)),((335,20),(200,30)),((300,210),(180,170)),((220,-310),(130,-230)),((190,345),(120,260))): s.path(f'M{f1(m(sd*a[0],0)[0])} {f1(m(0,a[1])[1])}L{f1(m(sd*z[0],0)[0])} {f1(m(0,z[1])[1])}',stroke='#6f6a9e',sw=2.4)
        s.path(f'M{f1(sd*2.4)} {f1(m(0,-70)[1])}L{f1(sd*6.4)} {f1(m(0,-160)[1])}M{f1(sd*4)} {f1(m(0,90)[1])}L{f1(sd*8.6)} {f1(m(0,190)[1])}',stroke='#2d2560',sw=3.4)
    b([(x*1.04+22,y*1.1) for x,y in SWELL[::2]],YE); b([(x*1.12+34,y*1.12) for x,y in RING[::2]],RE); b([(x*1.15+42,y*1.12) for x,y in CORE[::2]],BL)
    s.rect(-6,-15,12,30,'#e39a4a',r=3); s.rect(1,-15,5,30,'#b86f2c',r=2); s.rect(-6,-4,12,4,'#8f8aa8')
    s.defs.append('<g id="ib1copy">'+''.join(s.out)+'</g>'); s.out=keep
# the tumor, in scan units: swelling, bright ring, dark middle
SWELL=[(-198,-238),(-152,-242),(-116,-214),(-102,-176),(-72,-166),(-48,-136),(-50,-98),(-32,-66),(-30,-28),(-42,8),(-32,46),(-46,90),(-80,112),(-92,152),(-126,184),(-164,176),(-196,190),(-234,172),(-246,136),(-282,118),(-300,78),(-290,38),(-312,2),(-316,-44),(-298,-84),(-306,-124),(-286,-166),(-250,-180),(-234,-218)]
RING=[(-190,-156),(-142,-148),(-110,-116),(-102,-68),(-114,-26),(-104,12),(-132,48),(-174,56),(-216,44),(-250,20),(-262,-22),(-252,-60),(-264,-98),(-238,-138)]
CORE=[(-190,-108),(-156,-102),(-140,-70),(-148,-32),(-164,-4),(-196,2),(-224,-18),(-228,-54),(-216,-88)]
copy_defs()
def copy(x,y,k=1,rot=0): s.raw(f'<use href="#ib1copy" transform="translate({f1(x)} {f1(y)}) rotate({f1(rot)}) scale({k})"/>')

# ---------------------------------------------------------------- the house across the lane: everyone gets a copy
HX=1426
s.rect(HX,196,170,700,s.grad('#ffd98f','#ffbe6e')); s.rect(HX,196,14,700,'#fff0c4')
s.poly([(HX-34,204),(HX+6,120),(1604,120),(1604,204)],'#e8504f'); s.poly([(HX-34,204),(1604,204),(1604,220),(HX-34,220)],'#a92f4f')
for k in range(6): s.path(f'M{HX+20+k*28} 124L{HX-6+k*31} 202',stroke='#c83d4c',sw=5)
SKC=['#5c3a26','#f1c19b','#c68642','#8d5a3b']
def pane(x,y,w,h):
    s.rect(x-46,y-4,40,h+8,'#1f93c9',r=3); s.rect(x+w+6,y-4,40,h+8,'#1a77ad',r=3)
    for j in range(5): s.rect(x-40,y+6+j*(h-6)/5,28,6,'#6fc6ee',r=2); s.rect(x+w+12,y+6+j*(h-6)/5,28,6,'#4f9fce',r=2)
    s.rect(x-7,y-7,w+14,h+14,'#fffaf0',r=4); s.rect(x,y,w,h,'#7a2a62'); s.rect(x,y,w,13,'#4b1c42')
def ledge(x,y,w,h): s.rect(x-14,y+h+2,w+28,14,'#fffaf0',r=4); s.rect(x-14,y+h+11,w+28,7,'#e0a86a',r=3)
def bust(x,y,k,skin,hair,top,style):
    with s.at(x,y,k):
        s.path('M-46 74C-46 32 -24 24 0 24S46 32 46 74Z',top); s.path('M12 25C32 30 46 40 46 74H20Z',darken(top,.25)); s.rect(-9,12,18,20,darken(skin,.2),r=6)
        if style=='bob': s.path('M-34 -4C-38 -48 38 -48 34 -4C36 10 38 22 34 30H-34C-38 22 -36 10 -34 -4Z',hair)
        if style=='puff': s.circle(-25,-27,17,hair); s.circle(25,-27,17,hair)
        s.path('M-27 -8C-29 -37 29 -37 27 -8C27 15 15 26 0 26S-27 15 -27 -8Z',skin); s.path('M27 -8C27 15 15 26 0 26C-4 26 -8 25 -11 23C10 19 21 4 22 -21C25 -18 27 -12 27 -8Z',darken(skin,.16))
        if style=='bob': s.path('M-29 -6C-31 -43 31 -43 29 -6C18 -20 -4 -26 -14 -24C-21 -20 -27 -14 -29 -6Z',hair)
        if style=='puff': s.path('M-29 -9C-33 -43 33 -43 29 -9C22 -23 -20 -25 -29 -9Z',hair)
        for a in (-11,8): s.ellipse(a,-2,4,5.6,NIGHT); s.circle(a-1.4,-4,1.5,'#ffffff')
        s.path('M-11 9Q-2 20 9 9Z','#7a1f3a'); s.ellipse(-18,7,4.5,3,'#ff8a80',opacity=.8); s.ellipse(17,7,4.5,3,'#ff8a80',opacity=.8)
W0=(1484,258,104,124); W1=(1484,454,104,124)
for w in (W0,W1): pane(*w)
s.raw(f'<g clip-path="{s.clip(f"<rect x=\'{W0[0]}\' y=\'{W0[1]-30}\' width=\'140\' height=\'{W0[3]+32}\'/>")}">'); bust(1546,342,1.02,SKC[0],'#1d1238','#ffd23f','puff'); s.raw('</g>')
s.raw(f'<g clip-path="{s.clip(f"<rect x=\'{W1[0]}\' y=\'{W1[1]-30}\' width=\'140\' height=\'{W1[3]+32}\'/>")}">')
with s.at(1554,528,1.02):                                   # AI can learn from the marked scans too
    s.path('M-40 74C-40 44 -26 34 0 34S40 44 40 74Z','#8a5cf6'); s.path('M14 35C32 38 40 50 40 74H20Z','#6a3fd6'); s.rect(-8,22,16,16,'#6a3fd6'); s.line(0,-28,0,-44,'#6a3fd6',5); s.circle(0,-48,7,'#ff5a5f')
    s.rect(-33,-30,66,56,'#a985ff',r=18); s.path('M33 -8V8a18 18 0 0 1 -18 18H-15a18 18 0 0 1 -15 -8C6 22 28 14 33 -8Z','#7d55e6'); s.rect(-24,-18,48,32,'#1d1238',r=12); s.circle(-9,-4,5.5,'#7ff0dc'); s.circle(9,-4,5.5,'#7ff0dc'); s.path('M-6 6q6 5 12 0',stroke='#7ff0dc',sw=3.4)
s.raw('</g>')
for w in (W0,W1): ledge(*w)
limb(curve((1528,580),(1512,586),(1500,574)),13,11,'#a985ff'); copy(1470,492,.86,-7); s.circle(1503,572,10,'#a985ff'); s.circle(1498,568,3.5,'#e0d2ff')

# ================================================================== the studio: glass front and roof, low wall, pier, floor
FL=772; VX,VY=900,HZ
CR,CS,CX='#fffaf0','#f3c9b4','#d98a86'                    # window bars: light, shade, edge
def bar(x0,y0,x1,y1,w=13): s.line(x0+3,y0+2,x1+3,y1+2,'#c9606f',w); s.line(x0,y0,x1,y1,CR,w-3)
for xb in (38,140,232): bar(xb,566,800+(xb-800)*1.24,-10)
for y in (180,372): bar(-10,y+6,250,y)
s.rect(-2,556,250,14,'#c9606f'); s.rect(-2,552,250,13,CR)
# low wall with a shelf of jars
s.rect(-2,570,250,FL-570,s.grad('#d8566f','#b8436a')); 
for j in range(5):
    for i in range(5): s.rect(-30+i*62+(31 if j%2 else 0),576+j*40,56,34,mix('#e06a78','#c94f6e',((i*3+j*5)%4)/3),r=4)
s.rect(-2,FL-14,250,16,'#7a2a58')
# pier between the canvas and the open side
s.rect(1040,-4,124,FL+4,s.grad('#ffe9cd','#ffd2ad')); s.rect(1150,-4,16,FL+4,'#e8a08c'); s.rect(1040,-4,126,30,'#c9606f',opacity=.35)
# glass roof edge over the open side
s.poly([(1160,-4),(1604,-4),(1604,34),(1160,34)],'#ffd9b8',opacity=.55); 
for x0 in (1290,1430,1570): bar(x0,30,x0+22,-10,12)
s.rect(1160,28,444,17,'#c9606f'); s.rect(1160,24,444,16,CR)
# balcony
s.rect(1160,742,444,34,'#e07a6e'); s.rect(1160,742,444,7,'#ffc4a6')
for x in range(1176,1604,34): s.rect(x,604,11,140,'#fffaf0',r=4); s.rect(x+7,604,4,140,'#f0b9a6')
s.rect(1160,592,444,17,'#c9606f',r=4); s.rect(1160,589,444,13,CR,r=5)
# floor
s.rect(-2,FL,1604,240,s.grad('#ea7a60','#e2705f','#dd6a62'))
for k in range(-14,16):
    a=VX+k*150; t0=(FL-VY)/(1000-VY); xa,xb=VX+(a-VX)*t0*1.0,a
    if k%2: s.poly([(VX+(a-VX)*t0,FL),(VX+(a+150-VX)*t0,FL),(a+150,1002),(a,1002)],'#f79a72',opacity=.6)
    s.line(VX+(a-VX)*t0,FL,a,1002,'#b5475f',3.5,opacity=.7)
s.rect(-2,FL-2,250,6,'#8d3a68'); s.rect(1040,FL-2,570,6,'#8d3a68')
# sunlight on the floor and in the air
s.poly([(-10,846),(150,FL+6),(330,FL+6),(250,1004),(-10,1004)],fade('#fff0b0',.5,.15))
s.poly([(1180,FL+4),(1420,FL+4),(1330,1004),(1000,1004)],fade('#fff0b0',.42,.12))

# ================================================================== the canvas
x0,y0=Q[0]; x3,y3=Q[3]; x1,y1=Q[1]; x2,y2=Q[2]
s.poly([(x3-20,y3+30),(x2+26,y2+26),(x2+70,y2+70),(x3+60,y3+96)],'#5a1f4c',opacity=.42)
for a,b,z in ((330,1000,30),(948,905,24)): s.poly([(a-z/2,780),(a+z/2,780),(a+z/2+6,b),(a-z/2-6,b)],'#8a4b3a'); s.poly([(a+z*.1,780),(a+z/2,780),(a+z/2+6,b),(a+z*.1,b)],'#6b3337')
s.poly([(x0-26,y0+10),(x0,y0),(x3,y3),(x3-26,y3-4)],'#e9cfae'); s.poly([(x0-26,y0+10),(x0-20,y0+8),(x3-20,y3-3),(x3-26,y3-4)],'#fff0d2')
for k in range(9): yy=30+k*94; s.rect(x0-17,yy,9,5,'#a98a8f',r=2)
s.poly(Q,'#17113a'); s.raw(f'<g clip-path="{s.clip(f"<path d=\'M{x0} {y0}L{x1} {y1}L{x2} {y2}L{x3} {y3}Z\'/>")}">')
s.ellipse(676,410,430,470,glow('#4a3a9c',.75))
brain(P,GRAY)

# ---------------------------------------------------------------- wet paint on the tumor: yellow, red, blue
m=lambda L:[P(*q) for q in L]
def paint(L,q,qd,ql,streaks,lift=5):
    d=smooth(m(L),True); s.raw(f'<g transform="translate({lift*.8:.1f} {lift})">'); s.path(d,qd); s.raw('</g>'); s.path(d,q)
    s.raw(f'<g clip-path="{s.clip(f"<path d=\'{d}\'/>")}">')
    for (a,b),(e,f),(g,h),w,k in streaks: s.path(smooth(m([(a,b),(e,f),(g,h)])),stroke=ql if k else qd,sw=w)
    s.raw('</g>')
# the run: one slip of yellow over the middle line
RUN=[(-70,-8),(-20,-16),(30,-4),(76,-12),(122,2),(150,30),(140,58),(118,66),(116,100),(117,140),(106,152),(96,140),(95,100),(90,72),(62,76),(56,96),(55,170),(56,232),(43,247),(30,232),(31,170),(28,100),(18,84),(-10,82),(-18,100),(-20,128),(-31,137),(-41,126),(-42,96),(-60,80),(-90,60)]
paint(RUN,YE,YD,YL,[((10,18),(50,12),(92,20),8,1),((-30,44),(20,50),(70,48),6,0),((-60,8),(-20,4),(20,10),6,1)],6)
paint(SWELL,YE,YD,YL,[((-290,-120),(-250,-190),(-190,-222),9,1),((-300,-40),(-296,40),(-262,96),8,0),((-120,110),(-90,70),(-70,20),8,0),((-270,-90),(-262,-20),(-250,40),7,1),((-250,120),(-200,150),(-150,142),9,1),((-110,-190),(-76,-130),(-62,-70),7,0),((-150,96),(-118,70),(-96,30),6,1),((-230,-180),(-180,-200),(-130,-180),6,0)])
paint(RING,RE,RD,RL,[((-256,-80),(-236,-128),(-196,-146),9,1),((-252,-30),(-232,20),(-196,42),7,0),((-130,20),(-112,-20),(-112,-70),8,0),((-160,-140),(-128,-120),(-112,-92),5,1)],5)
paint(CORE,BL,BD,BLL,[((-218,-60),(-210,-90),(-190,-102),8,1),((-200,-10),(-174,-6),(-156,-30),7,0)],4)
for a,b,r in ((-126,-200,6),(40,214,6),(-282,96,5)): x,y=P(a,b); s.ellipse(x,y,r,r*1.5,'#ffffff',opacity=.9)
# fresh gray in the shade of the scan: three strokes already cut the run short
ST_=(([(196,-20),(150,-30),(98,-30)],34),([(204,8),(156,-2),(92,0)],34),([(204,38),(160,34),(104,32)],36),([(196,66),(164,64),(128,62)],30))
two=lambda L,w: smooth(m(ribbon(L,w,w)),True)+smooth(m(ribbon(L[::-1],w,w)),True)          # round at both ends
s.raw(f'<g clip-path="{s.clip(f"<path d=\'{smooth(m(RUN),True)}\'/>")}"><g transform="translate(-5 3)">'); s.path(''.join(two(L,w) for L,w in ST_),'#c98f1e'); s.raw('</g></g>')
s.path(''.join(two(L,w) for L,w in ST_),'#bebadd')
for L,w in ST_: s.path(smooth(m([(x+8,y-w*.20) for x,y in L])),stroke='#e9e7f7',sw=4.5); s.path(smooth(m([(x+6,y+w*.26) for x,y in L[:2]])),stroke='#9d99c6',sw=3.5)
s.raw('</g>')
# a band of sunlight across the canvas
s.poly([(236,-34),(420,-18),(236,470)],'#fff3c4',opacity=.13); s.poly([(520,-10),(610,0),(236,820),(236,660)],'#fff3c4',opacity=.08)
# the ledge of the easel
s.poly([(x3-40,y3+2),(x2+16,y2-3),(x2+16,y2+20),(x3-40,y3+34)],'#a85c42'); s.poly([(x3-40,y3+2),(x2+16,y2-3),(x2+16,y2+5),(x3-40,y3+13)],'#f0b070')
def drip(x,y,w,l,q):
    """paint that runs over an edge: a pool with three tongues"""
    d=f'M{f1(x-w)} {f1(y)}Q{f1(x)} {f1(y-7)} {f1(x+w)} {f1(y)}'; X=x+w
    for f,ww in ((.55,.62),(1,.72),(.38,.66)): r=w*ww/2; d+=f'V{f1(y+l*f)}A{f1(r)} {f1(r)} 0 0 1 {f1(X-2*r)} {f1(y+l*f)}'; X-=2*r; d+=f'V{f1(y+5)}' if X>x-w+1 else ''
    s.path(d+'Z',q)
for a,w,l,q in ((395,19,34,YE),): drip(a,y3+7-(a-x3)*.088,w,l,q)

# ================================================================== the people
def fixer(x,y,k=1):
    """a painter on a stool, turned to the left, who mends one spot with a fine brush. Origin: middle of the head"""
    SK,SD='#f3bd93','#d98a6c'; SH,SS='#ffffff','#d8cdf2'; ST='#ff5a5f'; DU,DD,DL='#2f6fe8','#1f4ab8','#6fa2ff'; SC,SCD='#ffd23f','#e39d1c'; HR,HD,HL='#b5482a','#8a2f2a','#e8794a'
    with s.at(x,y,k):
        # stool, behind the legs
        for a,b in ((24,-16),(84,122)): s.path(f'M{a} 396L{b} 632',stroke='#7a3f35',sw=15)
        s.path('M-8 560H112',stroke='#7a3f35',sw=11)
        # far leg, foot on the floor
        limb(curve((40,352),(-40,330),(-112,372)),70,58,DD); limb(curve((-108,372),(-112,470),(-70,588)),58,40,DD); s.path('M-90 588H-48L-44 620H-122C-122 604 -106 600 -90 588Z','#c9304f'); s.rect(-124,616,82,11,'#7a1f3f',r=5)
        # far arm: sleeve, forearm
        FS=curve((-4,128),(-66,196),(-96,190)); limb(FS,50,42,SS); inside(limb_d(FS,50,42),*bands(FS,((.30,.45),(.64,.80)),'#d23f5e'))
        # body
        T='M-22 104C-40 130 -38 200 -30 250C-26 300 -24 340 -20 384H92C104 330 104 230 86 150C80 118 62 98 38 94H4C-6 95 -16 98 -22 104Z'
        s.path(T,SH); inside(T,*[(f'M-80 {yy}C-20 {yy+16} 60 {yy+10} 130 {yy-14}V{yy+4}C60 {yy+28} -20 {yy+34} -80 {yy+18}Z',ST) for yy in (104,142,180,218)],('M58 84C92 150 88 300 74 400H140V84Z',SS+'')); 
        inside(T,*[(f'M66 {yy+3}C90 {yy} 110 {yy-6} 130 {yy-14}V{yy+4}C110 {yy+12} 90 {yy+20} 68 {yy+22}Z','#d23f5e') for yy in (104,142,180,218)])
        B='M-34 196C-10 206 20 206 44 196L50 250C70 262 90 262 104 256C106 300 104 350 94 392H-24C-30 330 -34 260 -34 196Z'
        s.path(B,DU); inside(B,('M56 190C76 260 70 340 58 400H120V190Z',DD)); s.path('M-28 202C-8 212 20 212 40 203',stroke=DL,sw=5)
        s.path('M-24 200C-22 160 -14 126 0 98M36 200C44 170 52 140 48 100',stroke=DU,sw=17); s.circle(-24,204,7,SC); s.circle(37,204,7,SC); s.rect(-12,232,42,36,DD,r=6); s.path('M-10 238H28',stroke=DL,sw=4)
        # neck and head
        s.path('M-4 40H36V92C30 112 4 112 -6 96Z',SD)
        with s.at(0,0,1,-7):
            for a,b,r in ((58,34,25),(76,10,24),(66,58,21),(44,54,20),(84,36,18)): s.circle(a,b,r,HR)
            for a,b,r in ((72,64,15),(90,42,13),(88,18,14)): s.circle(a,b,r,HD)
            s.path('M56 20a16 16 0 0 1 14 -14M46 46a12 12 0 0 1 8 -12',stroke=HL,sw=6)
            F='M-42 -36C-53 -20 -57 -4 -55 10C-54 34 -44 54 -20 61C4 66 32 54 43 30C50 8 50 -22 40 -42C20 -62 -22 -58 -42 -36Z'
            s.path(F,SK); inside(F,('M50 -30C40 20 20 44 -34 48L-20 80H70V-30Z',SD+''))
            s.path('M-20 61C4 66 32 54 43 30C47 18 49 4 48 -10C40 22 18 42 -26 50C-24 54 -22 58 -20 61Z',SD)
            s.circle(45,6,12,SK); s.path('M41 7a6 6 0 0 1 8 -6',stroke=SD,sw=4); s.circle(46,22,5,SC)
            for ex,rx in ((-33,11.5),(3,13.5)):
                s.ellipse(ex,-3,rx,16,'#ffffff'); s.ellipse(ex-4,0,7.4,9,NIGHT); s.circle(ex-6.5,-4,2.8,'#ffffff')
                s.path(f'M{ex-rx-1.5} -5C{ex-rx+2} -22 {ex+rx-2} -22 {ex+rx+1.5} -5C{ex+rx-6} -12 {ex-rx+6} -12 {ex-rx-1.5} -5Z',SD); s.path(f'M{ex-rx-1} -6C{ex-rx+5} -13 {ex+rx-5} -13 {ex+rx+1} -6',stroke='#7a2f3a',sw=4)
            s.path('M-47 -23q9 -9 20 -6M-10 -29q13 -7 25 2',stroke=HD,sw=5.5); s.path('M-21 10q-10 7 -1 12',stroke=SD,sw=5)
            s.path('M-34 36Q-20 44 -6 33',stroke='#8a2f3a',sw=5); s.path('M-16 39a7 7 0 0 0 13 -5Z','#ff6f8a')
            s.ellipse(14,22,9,6,'#ff8a80',opacity=.75); s.ellipse(-47,22,6,5,'#ff8a80',opacity=.75)
            for a,b in ((-8,16),(-2,22),(-42,14)): s.circle(a,b,1.9,'#d47a55')
            # curls and head scarf
            for a,b,r in ((-40,-38,12),(-24,-45,13),(-6,-46,12),(12,-43,12),(40,-26,11),(47,-12,9)): s.circle(a,b,r,HR)
            K='M-47 -40C-46 -84 -6 -96 26 -82C50 -72 60 -46 56 -18C46 -32 34 -44 14 -50C-8 -57 -32 -52 -47 -40Z'
            s.path(K,SC); inside(K,('M20 -96C44 -70 46 -40 40 -20H80V-96Z',SCD)); s.path('M-36 -58C-28 -72 -14 -79 0 -80',stroke='#fff0a8',sw=7)
            for a,b in ((-16,-62),(6,-72),(12,-56),(32,-62),(44,-42)): s.circle(a,b,4.6,'#ffffff')
            s.path('M54 -24C74 -44 96 -44 104 -34C92 -26 74 -16 58 -14ZM54 -18C76 -18 92 -4 92 10C78 6 62 -2 52 -12Z',SCD); s.circle(56,-19,10,SC)
def fixer_front(x,y,k=1):
    """what lies in front of the painter: near leg, near arm, palette"""
    SK,SD='#f3bd93','#d98a6c'; SH,SS='#ffffff','#d8cdf2'; ST='#ff5a5f'; DU,DD,DL='#2f6fe8','#1f4ab8','#6fa2ff'
    with s.at(x,y,k):
        s.ellipse(54,398,84,18,'#8a4a3a'); s.rect(-30,388,168,14,'#c97a52',r=7)
        for a,b in ((2,-46),(106,152)): s.path(f'M{a} 408L{b} 640',stroke='#a85c42',sw=17); s.path(f'M{a-3} 408L{b-3} 640',stroke='#d98f63',sw=5)
        s.path('M-24 548H130',stroke='#a85c42',sw=13); s.path('M-24 545H130',stroke='#d98f63',sw=4)
        limb(curve((58,356),(-20,336),(-78,372)),82,66,DU); limb(curve((-78,372),(-88,440),(-58,520)),64,44,DU); s.path('M-104 372C-108 420 -96 470 -78 512',stroke=DL,sw=6); s.path('M10 392C-20 384 -40 386 -52 396',stroke=DD,sw=6)
        s.path('M-82 512H-36L-32 544H-116C-116 526 -98 524 -82 512Z','#ff5a5f'); s.rect(-118,540,88,12,'#a8264a',r=6); s.path('M-84 522l14 6M-74 516l14 6',stroke='#ffffff',sw=4)
        # palette on the arm
        with s.at(-92,262,1,-9):
            Q='M-92 2C-94 -36 -40 -52 14 -48C62 -44 98 -20 90 14C84 42 30 54 -10 50C-22 48 -20 34 -32 32C-52 30 -90 34 -92 2Z'
            s.raw('<g transform="translate(3 9)">'); s.path(Q,'#c98a6a'); s.raw('</g>'); s.path(Q,'#fff1d6'); s.path('M-82 -6C-76 -30 -34 -42 10 -40',stroke='#ffffff',sw=6)
            for a,b,r,q in ((-64,-4,15,'#ffffff'),(-34,-22,16,'#bab6d9'),(2,-28,16,'#8783b3'),(36,-20,15,'#4f4880'),(62,0,13,'#2d2560')): s.ellipse(a+2,b+3,r*1.15,r*.8,'#dcb596'); s.ellipse(a,b,r*1.15,r*.8,q); s.path(f'M{a-r*.6} {b-r*.1}a{r*.7} {r*.5} 0 0 1 {r*.6} {-r*.42}',stroke=lighten(q,.55) if q!='#ffffff' else '#e4dcf7',sw=4)
        # near arm: the stripes and the shade are clipped to the sleeve
        NS=curve((58,130),(84,200),(70,256)); limb(NS,58,50,SH); s.raw(f'<g clip-path="{s.clip(f"<path d=\'{limb_d(NS,58,50)}\'/><circle cx=\'58\' cy=\'130\' r=\'29\'/><circle cx=\'70\' cy=\'256\' r=\'25\'/>")}">')
        for yy in (124,162,200,238): s.path(f'M20 {yy}Q70 {yy+14} 130 {yy-6}v18Q70 {yy+32} 20 {yy+18}Z',ST)
        s.path('M74 96C92 150 96 200 82 270H140V96Z','#6a4aa8',opacity=.2); s.raw('</g>')
        limb(curve((70,262),(30,300),(-44,288)),40,28,SK); s.path('M66 280C30 306 -10 304 -40 298',stroke=SD,sw=7); s.rect(44,244,50,34,SS,r=12); s.rect(40,240,50,30,SH,r=12)
        for a,b,rr in ((-66,270,-14),(-62,282,-4),(-56,293,6)): s.line(a+22,b,a-2,b-2,SK,13)
        s.circle(-42,284,16,SK); s.path('M-52 290q10 8 20 4',stroke=SD,sw=4)

def fine_brush(tip,hand,col='#bab6d9',SK='#f3bd93',SD='#d98a6c',elbow=None):
    """forearm, hand and a fine brush whose tip touches the picture at tip"""
    hx,hy=hand; tx,ty=tip; L=hyp(tx-hx,ty-hy); ux,uy=(tx-hx)/L,(ty-hy)/L; bx,by=hx-ux*66,hy-uy*66
    limb(curve(elbow,((elbow[0]+hx)/2+6,(elbow[1]+hy)/2+22),(hx+13,hy+11)),40,27,SK); s.path(smooth(curve((elbow[0]-6,elbow[1]+16),((elbow[0]+hx)/2+2,(elbow[1]+hy)/2+36),(hx+12,hy+22))),stroke=SD,sw=6)
    s.line(bx,by,tx-ux*30,ty-uy*30,'#7a2f2a',9); s.line(bx,by-1.5,tx-ux*30,ty-uy*30-1.5,'#e2572b',5.5); s.line(tx-ux*42,ty-uy*42,tx-ux*22,ty-uy*22,'#8f8aa8',9.5); s.line(tx-ux*42,ty-uy*42-2,tx-ux*22,ty-uy*22-2,'#e8e4f7',4)
    px,py=-uy,ux; s.path(f'M{f1(tx-ux*24+px*5.5)} {f1(ty-uy*24+py*5.5)}Q{f1(tx-ux*8+px*8)} {f1(ty-uy*8+py*8)} {f1(tx)} {f1(ty)}Q{f1(tx-ux*8-px*8)} {f1(ty-uy*8-py*8)} {f1(tx-ux*24-px*5.5)} {f1(ty-uy*24-py*5.5)}Z',col)
    s.circle(hx+8,hy+7,17,SK); a=math.degrees(math.atan2(uy,ux))
    with s.at(hx,hy,1,a-180):
        s.line(14,-14,-9,-7,SK,12.5); s.line(18,3,-7,6,SD,13); s.line(17,1,-9,4,SK,12); s.line(20,13,0,14,SD,12.5); s.line(20,11,-1,12,SK,11.5)

def doctor(x,y,k=1):
    """the doctor who has the last word: leans in with a magnifying glass"""
    SK,SD,SL='#8d5a3b','#6b3d31','#b57a52'; CO,CS,CD='#ffffff','#dcd2f4','#b5a6de'; HR,HD='#f1ecfb','#c3b7e4'; TE,TD='#1fbf9c','#138a78'
    with s.at(x,y,k):
        for a,q in ((-4,'#5a2a5e'),(48,'#43204d')): s.rect(a,470,44,112,q)
        s.path('M42 574H94L98 602H22C22 584 34 580 42 574Z','#c9304f'); s.rect(20,597,80,10,'#7a1f3f',r=4); s.path('M-12 576H42L46 606H-46C-46 588 -24 584 -12 576Z','#ff5a5f'); s.rect(-48,601,96,11,'#a8264a',r=5)
        # far arm, coming up to hold the glass
        limb(curve((-34,132),(-70,190),(-46,218)),52,46,CS); limb(curve((-46,218),(-30,160),(-34,122)),44,34,CS)
        T='M-42 104C-60 112 -66 140 -64 190C-62 290 -74 400 -82 500C-20 520 70 520 122 496C128 380 128 250 112 160C104 122 84 104 54 98L20 90Z'
        s.path(T,CO); inside(T,('M64 90C104 180 92 360 84 530H150V90Z',CS),('M96 130C118 220 116 380 108 530H160V130Z',CD))
        s.path('M-26 96L4 214L44 92Z',TE); s.path('M8 200L44 92H20Z',TD); s.path('M-30 94L-52 132L-34 146L-44 162L4 262L6 214Z',CO,CD,5); s.path('M46 90L76 130L56 144L66 162L6 262L6 214Z',CS,CD,5); s.path('M4 262C2 340 -2 430 -8 508',stroke=CD,sw=5)
        s.path('M-28 100C-34 150 -26 184 -10 204M50 98C62 146 52 184 34 206',stroke='#ff5a5f',sw=9); s.circle(32,214,15,'#e8e4f7'); s.circle(32,214,8,'#8f8aa8'); s.path('M-10 204q-14 6 -12 26M-10 204q12 8 6 28',stroke='#ff5a5f',sw=7)
        s.path('M-54 350H-14V398Q-34 410 -56 398Z',CS,CD,4)
        FA=curve((-59,214),(-52,166),(-32,124)); limb([(x+4,y+3) for x,y in FA],46,35,CD); limb(FA,45,34,CS); s.path('M-74 206C-70 180 -60 156 -47 136',stroke='#f3eefc',sw=5)
        with s.at(-33,127,1,24): s.rect(-20,-8,41,17,CD,r=7)
        # neck, head
        s.path('M-10 44H36V92Q14 116 -14 98Z',SD)
        with s.at(0,0,1,-8):
            for a,b,r in ((-40,-46,22),(-18,-62,26),(12,-66,28),(40,-52,27),(58,-26,25),(62,4,22),(54,28,17)): s.circle(a,b,r,HR)
            for a,b,r in ((52,-54,18),(70,-24,16),(72,6,14),(62,30,11)): s.circle(a,b,r,HD)
            F='M-42 -34C-53 -18 -57 -4 -55 10C-54 34 -44 54 -20 61C4 66 32 54 43 30C50 8 50 -20 42 -40C20 -58 -24 -54 -42 -34Z'
            s.path(F,SK); s.path('M-20 61C4 66 32 54 43 30C47 18 49 4 48 -10C40 22 18 42 -26 50C-24 54 -22 58 -20 61Z',SD)
            for a,b,r in ((-34,-42,13),(-14,-48,14),(8,-49,14),(30,-43,14),(40,-37,8),(44,-24,12),(48,-6,8)): s.circle(a,b,r,HR)
            s.path('M-30 -56a22 22 0 0 1 16 -12M4 -72a24 24 0 0 1 16 -6',stroke='#ffffff',sw=6)
            s.circle(46,8,12,SK); s.path('M42 9a6 6 0 0 1 8 -6',stroke=SD,sw=4); s.circle(47,25,5.5,'#ffd23f')
            s.ellipse(5,-2,13,16,'#ffffff'); s.ellipse(1,1,7.4,9,NIGHT); s.circle(-1.5,-3,2.8,'#ffffff'); s.path('M-8 -5C-3 -20 13 -20 18 -5C12 -11 -2 -11 -8 -5Z',SD); s.circle(4,-1,18.5,'none',stroke='#ff5a5f',sw=4.5); s.path('M22 -1L42 4',stroke='#ff5a5f',sw=4.5)
            s.path('M-8 -28q14 -9 28 1',stroke=HR,sw=6.5); s.path('M-19 12q-10 7 -1 12',stroke=SD,sw=5); s.path('M22 6q7 2 9 8M23 14q5 2 6 6',stroke=SD,sw=3.4); s.path('M-32 38Q-16 50 2 36',stroke='#4a1a2c',sw=5.5); s.path('M4 30q5 4 3 10',stroke=SD,sw=4); s.ellipse(16,26,9,6,'#d8604f',opacity=.65)
        # magnifying glass with one giant eye
        gx,gy=-58,-2; s.line(gx+20,gy+36,-30,96,'#7a3a2a',17); s.line(gx+20,gy+36,-32,94,'#e2703a',10)
        s.circle(gx+3,gy+6,47,NIGHT,opacity=.25); s.circle(gx,gy,46,'#a96c48'); s.ellipse(gx-2,gy+2,33,33,'#ffffff'); s.circle(gx-8,gy+6,19,NIGHT); s.circle(gx-15,gy-3,7,'#ffffff'); s.circle(gx-2,gy+14,3.4,'#ffffff')
        s.path(f'M{gx-40} {gy-6}C{gx-30} {gy-46} {gx+28} {gy-46} {gx+37} {gy-6}C{gx+22} {gy-24} {gx-24} {gy-24} {gx-40} {gy-6}Z','#7c4a35'); s.path(f'M{gx-26} {gy-42}Q{gx} {gy-52} {gx+26} {gy-40}',stroke=HR,sw=9)
        s.circle(gx,gy,46,'none',stroke='#ffd23f',sw=12); s.path(f'M{gx-50} {gy+8}A50 50 0 0 1 {gx-30} {gy-40}',stroke='#fff3b8',sw=4); s.path(f'M{gx+18} {gy-34}a40 40 0 0 1 16 20',stroke='#ffffff',sw=6)
        s.circle(-30,104,17,SK)
        for a,b in ((-42,96),(-44,107),(-40,117)): s.line(-24,b+2,a,b,SK,11.5)
        s.path('M-38 102h12M-38 112h12',stroke=SD,sw=2.6)
        # clip board and near arm
        with s.at(28,316,1,-10):
            s.rect(-58+5,-74+8,116,156,'#4b1c42',r=10,opacity=.3); s.rect(-58,-74,116,156,'#c9703f',r=10); s.rect(-49,-60,98,134,'#fffaf0',r=5); s.rect(-24,-84,48,22,'#8f8aa8',r=7); s.rect(-24,-84,48,8,'#d9d3ee',r=4)
            s.path('M-28 8L-6 32L32 -26',stroke='#129c7c',sw=17); 
            for yy,w in ((52,72),(-44,44)): s.rect(-36,yy,w,7,'#cfc2e6',r=3)
        limb(curve((88,146),(134,240),(112,330)),60,50,CS); limb(curve((112,330),(104,376),(48,382)),48,38,CS); s.path('M116 190C130 250 126 300 116 336',stroke=CD,sw=8); s.rect(34,362,24,42,CD,r=8)
        s.circle(26,382,17,SK)
        for a in (0,11,21): s.line(24,374+a*.8,2,366+a,SK,11.5)

# ================================================================== the washing line with copies
s.path('M1066 78Q1240 146 1440 206',stroke='#4b1c42',sw=5)
for x,y in ((1066,76),(1442,206)): s.circle(x,y,12,'#4b1c42'); s.circle(x,y,5.5,'#ffd23f')
copy(1128,110,1.0,-3); copy(1240,150,1.0,4); copy(1368,190,1.0,-3)
# the neighbor in the window already pulls one in
limb(curve((1508,378),(1468,380),(1428,316)),21,15,SKC[0]); s.circle(1420,302,10.5,SKC[0]); s.line(1420,301,1402,294,SKC[0],9)

# shadows on the floor, falling away from the sun
for pts in ([(1010,948),(1190,948),(1330,994),(1060,994)],[(1262,962),(1412,962),(1500,1004),(1330,1004)]): s.path(smooth(pts,True),'#8d3a68',opacity=.34)
doctor(1306,392,.97)
fixer(1040,330,1); tip=P(150,26); fine_brush(tip,(tip[0]+112,tip[1]+16),elbow=(940,522)); fixer_front(1040,330,1)

# ================================================================== a little cabinet with jars of brushes, front right
def brush(x,y,l,rot,q,w=9,kind=0):
    """a brush that stands in a jar, tip up; x,y = where it meets the rim"""
    with s.at(x,y,1,rot):
        s.line(0,20,0,-l+40,darken(q,.2),w); s.line(-w*.2,20,-w*.2,-l+40,lighten(q,.3),w*.35); s.rect(-w*.75,-l+20,w*1.5,26,'#cfc8e6',r=2); s.rect(w*.1,-l+20,w*.65,26,'#a29ac8',r=2)
        if kind==0: s.path(f'M{-w*.75} {-l+20}Q{-w*1.3} {-l-6} 0 {-l-26}Q{w*1.3} {-l-6} {w*.75} {-l+20}Z','#7a4a3a')
        else: s.path(f'M{-w*.9} {-l+20}V{-l-14}Q0 {-l-24} {w*.9} {-l-14}V{-l+20}Z','#e8b46a')
def jar(x,y,w,h,q,brushes):
    for b_ in brushes: brush(x+b_[0],y-h,*b_[1:])
    s.rect(x-w/2,y-h,w,h,q,r=9); s.path(f'M{x+w*.18} {y-h}H{x+w/2-9}a9 9 0 0 1 9 9V{y-9}a9 9 0 0 1 -9 9H{x+w*.05}Q{x+w*.3} {y-h*.5} {x+w*.18} {y-h}Z',darken(q,.22)); s.rect(x-w/2-4,y-h-6,w+8,14,lighten(q,.35),r=6); s.rect(x-w*.36,y-h*.68,w*.12,h*.46,lighten(q,.55),r=3)
s.poly([(1452,836),(1604,836),(1604,1004),(1452,1004)],'#1c6fb8'); s.rect(1452,836,152,14,'#0f4f8f')
s.poly([(1436,806),(1604,806),(1604,840),(1436,840)],'#2a9df4'); s.rect(1436,806,170,10,'#8fd0ff')
for yy in (862,936): s.rect(1470,yy,136,62,'#2a87d8',r=7); s.rect(1470,yy,136,8,'#6fbdf5',r=4); s.circle(1560,yy+34,11,'#0f4f8f'); s.circle(1557,yy+30,10,YE)
jar(1486,808,62,78,'#ff6f91',((-16,92,-15,'#2a9df4',10,0),(2,104,1,'#ffd23f',10,1),(18,84,15,'#1fbf9c',9,0)))
jar(1560,808,66,66,'#1fbf9c',((-14,86,-9,'#ff5a5f',9,1),(8,112,5,'#8a5cf6',10,0),(24,84,17,'#ffd23f',8,0)))

# ================================================================== Chip on the ladder with the wide brush
CX_,CY_,CS_,ROT=204,432,250,6; TE='#1fbf9c'
def rail(x0,y0,x1,y1,w=24): s.line(x0,y0,x1,y1,'#a85c42',w); s.line(x0-4,y0,x1-4,y1,'#e09a68',w*.33)
s.path(smooth([(18,968),(350,968),(392,1004),(30,1010)],True),'#8d3a68',opacity=.34)
s.line(120,650,104,985,'#7a3f35',18); s.line(300,650,322,985,'#7a3f35',18); s.line(112,866,314,866,'#7a3f35',14)
rail(52,392,22,994); s.circle(52,386,18,'#ffd23f'); s.circle(46,380,6,'#fff3b8'); rail(330,650,366,994)
for y,a,b in ((744,40,336),(840,34,346),(936,28,356)): s.rect(a,y,b-a,21,'#a85c42',r=6); s.rect(a,y,b-a,8,'#e09a68',r=4)
s.rect(38,638,312,28,'#a85c42',r=7); s.rect(38,638,312,12,'#f0b070',r=5)
# a rag on the step
s.path('M232 740H300L306 806Q288 798 276 812Q262 800 250 814Q240 802 228 808Z','#fff3e0'); s.path('M276 740H300L306 806Q294 800 284 806Z','#e8cdbf'); s.circle(250,772,9,YE); s.circle(268,790,6,RE); s.circle(284,766,7,BL)
s.chip(CX_,CY_,CS_,mood='joy',color=TE,shoes='#ffd23f',shadow=False,arms=False,rotate=ROT,look=(6,-2))
def body_pt(x,y): a=rad(ROT); k=CS_/200; return CX_+(x*cos(a)-y*sin(a))*k,CY_+(x*sin(a)+y*cos(a))*k
with s.at(CX_,CY_,CS_/200,ROT):
    # apron
    A_='M-84 70Q0 82 84 70L92 122Q0 148 -92 122Z'; s.path('M-84 72L-100 58M84 72L100 58',stroke='#fff3e0',sw=9); s.path(A_,'#ff6f91'); inside(A_,('M44 60Q64 104 40 150H110V60Z','#d9487a')); s.path('M-82 74Q0 86 82 74',stroke='#ffb3c4',sw=6)
    s.path('M-58 92c8 -8 20 -4 20 5c0 8 -6 8 -7 16c-1 7 -9 7 -9 0c0 -8 -10 -10 -4 -21Z',YE); s.circle(4,112,9,BL); s.circle(16,102,4.5,BL); s.path('M44 88c10 -6 20 2 16 10c-3 6 -6 6 -7 14c-1 6 -8 5 -8 -1c0 -8 -8 -14 -1 -23Z','#ffffff')
    # a hat folded from newspaper
    s.path('M-90 -124L-4 -186L90 -124Z','#fff3df'); s.path('M-4 -186L90 -124H34Z','#e3cad3'); s.path('M-4 -186L6 -126',stroke='#cfb0bd',sw=4)
    for x0,x1,y in ((-34,-14,-152),(-50,-12,-142),(-40,-10,-132)): s.line(x0,y,x1,y,'#b99aa8',4.5)
    s.path('M-126 -80Q0 -96 126 -80L92 -130Q0 -140 -92 -130Z','#fffaf0'); s.path('M62 -87Q96 -84 126 -80L92 -130Q80 -132 66 -133Z','#e9d3da'); s.path('M-92 -130Q0 -140 92 -130',stroke='#d8bcc4',sw=4.5)
    with s.at(-52,-109,1,3): s.rect(-34,-14,40,30,'#c9b3c4',r=3); s.path('M-34 14L-20 -2L-10 8L-4 2L6 12V13a3 3 0 0 1 -3 3H-31a3 3 0 0 1 -3 -3Z','#9a7a93'); s.circle(-2,-6,4,'#fffaf0')
    s.rect(-38,-125,62,10,'#7a4a6a',r=2)
    for y,w in ((-109,58),(-101,64),(-93,46)): s.rect(-38,y,w,4.6,'#b99aa8',r=2)
    s.circle(48,-112,9,YE); s.circle(61,-120,4.5,YE); s.circle(80,-100,6,RE)
# left hand on the rail
sx,sy=body_pt(-97,20); s.arm(sx,sy,sx-26,sy+66,41,520,CS_,color=TE); s.glove(43,518,CS_*.98)
# right hand with the brush
BT=P(-286,-150); H_=(372,452); ang=math.degrees(math.atan2(BT[1]-H_[1],BT[0]-H_[0])); Lb=hyp(BT[0]-H_[0],BT[1]-H_[1])
with s.at(H_[0],H_[1],1,ang):
    s.path(f'M-96 -13Q-40 -9 0 -10L{f1(Lb-104)} -18V18L0 10Q-40 9 -96 13A14 13 0 0 1 -96 -13Z','#c9304f'); s.path(f'M-94 -8Q-40 -5 0 -6L{f1(Lb-106)} -12',stroke='#ff8a93',sw=6); s.circle(-92,0,4.5,'#7a1f3f')
    s.rect(Lb-106,-40,34,80,'#cfc8e6',r=5); s.rect(Lb-106,8,34,32,'#a29ac8',r=5); s.rect(Lb-98,-40,5,80,'#8f87b8'); s.rect(Lb-84,-40,5,80,'#8f87b8')
    BR_=f'M{f1(Lb-72)} -39H{f1(Lb-20)}Q{f1(Lb+10)} -34 {f1(Lb+22)} -20Q{f1(Lb+12)} -12 {f1(Lb+26)} -2Q{f1(Lb+14)} 8 {f1(Lb+24)} 18Q{f1(Lb+4)} 34 {f1(Lb-20)} 39H{f1(Lb-72)}Z'
    s.path(BR_,'#e8b46a'); inside(BR_,(f'M{f1(Lb-46)} -50Q{f1(Lb-56)} -28 {f1(Lb-42)} -14Q{f1(Lb-54)} 4 {f1(Lb-40)} 18Q{f1(Lb-52)} 34 {f1(Lb-44)} 50H{f1(Lb+60)}V-50Z',YE),(f'M{f1(Lb-30)} 14Q{f1(Lb)} 20 {f1(Lb+40)} 12V60H{f1(Lb-60)}Z',YD))
    for v in (-22,-4): s.path(f'M{f1(Lb-66)} {v}H{f1(Lb-52)}',stroke='#b87f3c',sw=4)
    s.path(f'M{f1(Lb-34)} -26H{f1(Lb-4)}',stroke=YL,sw=6)
sx,sy=body_pt(97,18); s.arm(sx,sy,sx+34,sy+62,H_[0]-6,H_[1]+4,CS_,color=TE); s.glove(H_[0],H_[1],CS_*1.05)
for x,y,r in ((424,436,8),(433,478,6)): s.path(f'M{x} {y-r*2.1}Q{x+r*1.5} {y} {x} {y+r}Q{x-r*1.5} {y} {x} {y-r*2.1}Z',YE)

# ================================================================== three cans: one color for each part
def can(x,y,w,h,q,qd,ql,text):
    e=w*.13; T=y-h; i=s.clip(f'<path d="M{x-w/2} {T}V{y-e*.5}Q{x} {y+e*1.2} {x+w/2} {y-e*.5}V{T}Z"/>')
    s.ellipse(x+16,y-2,w*.60,e*1.15,'#4b1c42',opacity=.38)
    s.raw(f'<g clip-path="{i}">'); s.rect(x-w/2,T,w,h+30,'#e6e0f7'); s.rect(x+w*.24,T,w*.3,h+30,'#a9a0d0'); s.rect(x-w*.40,T,w*.07,h+30,'#ffffff')
    s.path(f'M{x-w/2} {T+h*.36}Q{x} {T+h*.36+e*1.3} {x+w/2} {T+h*.36}V{T+h*.80}Q{x} {T+h*.80+e*1.3} {x-w/2} {T+h*.80}Z','#fffaf0'); s.path(f'M{x+w*.42} {T+h*.36}H{x+w/2}V{T+h*.9}H{x+w*.42}Z','#eadcea')
    s.raw('</g>')
    s.ellipse(x,T,w/2+4,e+3,'#8f87b8'); s.ellipse(x,T-3,w/2+4,e+3,'#f6f2ff'); s.ellipse(x,T-2,w/2-6,e-4,qd); s.ellipse(x,T+1,w/2-9,e-7,q); s.path(f'M{x-w*.32} {T}Q{x-w*.2} {T-e*.62} {x+w*.02} {T-e*.62}',stroke=ql,sw=6)
    r=w*.055; X=x-w*.40; s.path(f'M{f1(X)} {f1(T+e*.35)}Q{f1(X+3*r)} {f1(T+e*.9)} {f1(X+6*r)} {f1(T+e*.86)}V{f1(T+h*.40)}a{f1(r)} {f1(r)} 0 0 1 {f1(-2*r)} 0V{f1(T+h*.24)}a{f1(r)} {f1(r)} 0 0 0 {f1(-2*r)} 0V{f1(T+h*.30)}a{f1(r)} {f1(r)} 0 0 1 {f1(-2*r)} 0Z',q)
    s.label(x-4,T+h*.58+e*.98,text,size=32,color=INK)
for x,y,q in ((560,972,YE),(730,946,RE),(890,976,BL),(420,948,RE),(1230,962,YE),(1406,972,BL)): s.ellipse(x,y,26,8,q); s.circle(x+34,y+7,5,q); s.circle(x-32,y-5,4,q)
can(440,974,184,148,YE,YD,YL,'swelling'); can(822,974,184,148,BL,BD,BLL,'darker part'); can(631,988,184,148,RE,RD,RL,'bright part')

# ================================================================== labels
s.tag(196,146,'Program paints',fill='#ffffff',size=36,color=INK)
s.tag(920,104,'People fix',fill='#ffffff',size=36,color=INK)
for x in (1266,1536): s.line(x,44,x,64,'#4b1c42',5)
s.rect(1236+5,60+8,330,64,NIGHT,r=12,opacity=.25); s.rect(1236,60,330,64,'#ffd23f',r=12); s.rect(1243,67,316,50,'none',r=8,stroke='#e39d1c',sw=4); s.label(1401,93,'Open to everyone',size=36,color=INK)
s.save('/home/user/sky-book/art/indiana-bakas-1.svg')
