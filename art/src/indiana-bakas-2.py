import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# Contest night on the ice. Under the ice glows ONE brain scan, the same for every team, with a bright tumor patch. Three robots, one program per team,
# have each carved a thin line round the patch, and each line slips somewhere else. Chip's ice machine takes in the three lines and lays one gold line.
# The gold line is not drawn by eye: at every point it is the middle one of the three team lines, so a lone slip never pulls it away.
s=Scene('indiana-bakas-2','peach-sky',title='Three shaky traces, one steady gold line',
 desc='An ice rink on contest night, seen from high in the stands. Under the ice glows a giant brain scan with a bright tumor patch. Three robot skaters have each carved a thin colored line around the patch, and each line slips in a different place: one robot wobbles, one has fallen, one cuts a corner. Chip drives an ice machine that takes in the three thin lines and lays one thick gold line, which follows the dotted line of the experts almost everywhere.')
c=s.c; INK=c.ink; R=random.Random(9)
cos,sin,pi,rad,hyp=math.cos,math.sin,math.pi,math.radians,math.hypot

# ================================================================== helpers
def smooth(pts,closed=False,t=.5):
    """smooth curve through points, written with short relative numbers"""
    n=len(pts); g=(lambda i:pts[i%n]) if closed else (lambda i:pts[max(0,min(n-1,i))]); X,Y=round(pts[0][0],1),round(pts[0][1],1); d=f'M{f1(X)} {f1(Y)}'
    for i in range(n if closed else n-1):
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2); k=t/3; v=[(p1[0]+(p2[0]-p0[0])*k,p1[1]+(p2[1]-p0[1])*k),(p2[0]-(p3[0]-p1[0])*k,p2[1]-(p3[1]-p1[1])*k),p2]
        w=[round(q-o,1) for r in v for q,o in zip(r,(X,Y))]; d+='c'
        for j,q in enumerate(w): u=f1(q); u='0' if u=='-0' else u.replace('0.','.',1) if u.startswith(('0.','-0.')) else u; d+=u if j==0 or u[0]=='-' else ' '+u
        X,Y=round(X+w[4],1),round(Y+w[5],1)
    return d+('Z' if closed else '')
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
PK,PKD,PKL='#f0268f','#b3126c','#ff8fc8'; BU,BUD,BUL='#2158f5','#143bb5','#8db0ff'; GR,GRD,GRL='#10b36f','#0a7d52','#7fe6b8'; GO,GOD,GOL='#ffcf2e','#d98a0c','#fff0a3'
TEAM=((PK,PKD,PKL),(BU,BUD,BUL),(GR,GRD,GRL))
# ================================================================== the camera: high in the stands. The scan lies on the ice, turned
RHO=rad(125); RX,RY=9.0,10.6; Rf=hyp(RY*cos(RHO),RX*sin(RHO)); D0,YF,YN=28,176,1050
K_=(YN-YF)*(D0*D0-Rf*Rf)/(2*Rf); H0=YF-K_/(D0+Rf); F=2150; CXs=806
def W(X,Y,Z=0): q=D0+Y; return CXs+F*X/q,H0+(K_-F*Z)/q
def turn(X0,Y0): return X0*cos(RHO)-Y0*sin(RHO),X0*sin(RHO)+Y0*cos(RHO)
def P(x,y): return W(*turn(x/50,-y/50))
DIR=sorted((math.degrees(math.atan2(*turn(*(lambda q:(q[0],-q[1]))(egg(rad(k/2),RX,RY)))[::-1]))%360,k/2) for k in range(720))
def ang(phi):
    """which point of the oval lies in the direction phi (0 = right, 90 = away from us)"""
    phi%=360; i=next((j for j,(d,_) in enumerate(DIR) if d>=phi),0); return DIR[i][1]
def spot(f,phi,z=0): x,y=egg(rad(ang(phi)),RX*f,RY*f); X,Y=turn(x,-y); return X,Y,W(X,Y,z)
def rim(f,z,a0=0,a1=360,n=22):
    """points along an oval round the rink: f = how far out (1 = edge of the ice), z = height"""
    return [spot(f,a0+(a1-a0)*k/n,z)[2] for k in range(n+1)]

# ================================================================== the arena: dark hall, tiers of fans, boards
s.rect(-2,-2,1604,1004,s.grad('#3a1140','#6b2358','#8d3a68'))
s.ellipse(250,60,620,420,glow('#ff7e79',.75)); s.ellipse(1420,40,560,380,glow('#ffb18f',.6))
FAR=(-11,206)                                             # the stands we look at: the far side, from right to left
TIERS=7
def tier(i): return 1.115+i*.088,1.25+i*.80
for i in range(TIERS,-1,-1):
    f0,z0=tier(i); f1_,z1=tier(i+1); a=rim(f0,z0,*FAR); b_=rim(f0,z0-.80,*FAR)
    s.path(smooth(rim(f1_,z0+.02,*FAR))+'L'+smooth(a[::-1])[1:]+'Z',mix('#c4506f','#5a1f52',i/TIERS)); s.path(smooth(a)+'L'+smooth(b_[::-1])[1:]+'Z',mix('#8f2f5e','#40154a',i/TIERS)); s.path(smooth(a),stroke=mix('#ff9f8a','#8d3a68',i/TIERS),sw=4)
# fans: ten small figures, drawn once; the shirt takes the colour of each copy
FAN=[('#f1c19b','#3a1d12','short'),('#8d5a3b','#1d1238','puff'),('#c68642','#2a1230','bob'),('#5c3a26','#1d1238','cap'),('#f1c19b','#c9502c','bob'),('#e0a47c','#e8e2f5','short'),('#8d5a3b','#2a1230','bun'),('#f1c19b','#ffcf5a','puff'),('#c68642','#1d1238','cap'),('#e0a47c','#6b3a22','bun')]
for i,(sk,hr,st) in enumerate(FAN):
    up=i%3; g=''
    if up==0: g+='<path d="M-24 34C-46 22 -48 -4 -42 -26M24 34C46 22 48 -4 42 -26" fill="none" stroke="currentColor" stroke-width="13" stroke-linecap="round"/>'+f'<circle cx="-42" cy="-32" r="8" fill="{sk}"/><circle cx="42" cy="-32" r="8" fill="{sk}"/>'
    if up==1: g+=f'<path d="M24 34C46 24 50 0 46 -22" fill="none" stroke="currentColor" stroke-width="13" stroke-linecap="round"/><circle cx="46" cy="-28" r="8" fill="{sk}"/>'
    g+='<path d="M-36 74C-38 32 -20 22 0 22S38 32 36 74Z" fill="currentColor"/><path d="M12 23C28 28 36 38 36 74H18Z" fill="#1b0f3b" opacity=".22"/>'
    if st=='bob': g+=f'<path d="M-29 -2C-32 -40 32 -40 29 -2C31 10 32 18 29 24H-29C-32 18 -31 10 -29 -2Z" fill="{hr}"/>'
    if st=='puff': g+=f'<circle cx="-21" cy="-22" r="14" fill="{hr}"/><circle cx="21" cy="-22" r="14" fill="{hr}"/>'
    if st=='bun': g+=f'<circle cx="0" cy="-37" r="13" fill="{hr}"/>'
    g+=f'<path d="M-23 -6C-25 -31 25 -31 23 -6C23 13 13 22 0 22S-23 13 -23 -6Z" fill="{sk}"/><path d="M-25 -5C-28 -37 28 -37 25 -5C19 -18 -17 -20 -25 -5Z" fill="{hr if st!="cap" else "currentColor"}"/>'
    if st=='cap': g+='<path d="M-25 -7Q0 -16 25 -7L30 -2Q0 -10 -30 -2Z" fill="#1b0f3b" opacity=".35"/>'
    g+='<path d="M-8 -3v5M8 -3v5" stroke="#1d1238" stroke-width="5" stroke-linecap="round"/><path d="M-7 9Q0 17 7 9Z" fill="#7a1f3a"/>'
    s.defs.append(f'<g id="ib2f{i}">{g}</g>')
SHIRT=[PK,BU,GR,'#ffd23f','#ff7e5a','#fff1df','#ffb18f','#8a5cf6',PK,BU,GR,'#ff9ccb']
def fans(i):
    f0,z0=tier(i); f=f0+.045; t=FAR[0]+3*R.random()
    while t<FAR[1]:
        X,Y,_=spot(f,t); q=F/(D0+Y); px,py=W(X,Y,z0+.62); k=q*.0142
        if -40<px<1640 and py>-60 and R.random()<.93:
            j=R.randrange(len(FAN)); dim=i/TIERS*.42; s.raw(f'<use href="#ib2f{j}" transform="translate({f1(px)} {f1(py+R.uniform(-3,3))}) rotate({R.randint(-7,7)}) scale({k:.2f})" color="{mix(R.choice(SHIRT),"#5a1f52",dim)}"/>')
        t+=1.13/(hyp(X,Y)*pi/180)*R.uniform(.94,1.12)
for i in range(TIERS-1,-1,-1):
    fans(i)
    if i: a=rim(tier(i-1)[0]+.088,tier(i-1)[1]+.80,*FAR)
    f0,z0=tier(i); a=rim(f0,z0,*FAR); b_=rim(f0,z0-.80,*FAR)
    s.path(smooth(a)+'L'+smooth(b_[::-1])[1:]+'Z',mix('#a8386a','#4b1850',i/TIERS)); s.path(smooth(a),stroke=mix('#ffb18f','#a34a74',i/TIERS),sw=5)

# ================================================================== the boards and the ice
b=lambda L,q:s.path(smooth(L,True),q)
b(rim(1.13,0,0,350,36),'#3a1140'); b(rim(1.085,0,0,350,36),'#ff7e79'); b(rim(1.06,0,0,350,36),'#ffd0c0'); b(rim(1.045,0,0,350,36),'#fff6ef')
def wall_(f,z0,z1,q,a0=FAR[0],a1=FAR[1]): s.path(smooth(rim(f,z1,a0,a1))+'L'+smooth(rim(f,z0,a0,a1)[::-1])[1:]+'Z',q)
b(rim(1.0,0,0,350,36),'#d5e0ff')
wall_(1.0,0,1.25,'#fff6ef'); wall_(1.0,0,.26,'#ffcf2e'); 
for k in range(-6,204,14): s.path('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in rim(1.0,.98,k,k+9,3)+rim(1.0,.42,k,k+9,3)[::-1])+'Z',(PK,BU,GR)[(k//14)%3])
s.path(smooth(rim(1.0,1.25,*FAR)),stroke='#ff7e79',sw=9); s.path(smooth(rim(1.0,1.31,*FAR)),stroke='#ffd0c0',sw=3)
ICE=dict(skin='#eef2ff',skull='#7a80c8',rim='#b4bbef',fluid='#4a4796',gray='#8c91d2',white='#b1b8ea',deep='#999fdb')
brain(P,ICE)

# ------------------------------------------------------------------ the bright patch and the trace of the experts
def dense(L,m=10):
    """points along the smooth closed curve through L"""
    n=len(L); o=[]
    for i in range(n):
        p0,p1,p2,p3=L[i-1],L[i],L[(i+1)%n],L[(i+2)%n]
        for j in range(m): t=j/m; o.append(tuple(.5*(2*p1[a]+(p2[a]-p0[a])*t+(2*p0[a]-5*p1[a]+4*p2[a]-p3[a])*t*t+(3*p1[a]-p0[a]-3*p2[a]+p3[a])*t**3) for a in (0,1)))
    return o
TUM=[(-190+x,14+y) for x,y in ((10,-262),(80,-244),(130,-190),(122,-116),(148,-44),(132,30),(146,104),(116,176),(62,216),(20,254),(-42,240),(-86,184),(-124,120),(-112,50),(-132,-20),(-122,-92),(-94,-152),(-62,-222))]
E_=dense(TUM); L_=[0]; n=len(E_); N=240
for i in range(n): a,q=E_[i],E_[(i+1)%n]; L_.append(L_[-1]+hyp(q[0]-a[0],q[1]-a[1]))
EX=[]                                                     # 240 evenly spaced points
for k in range(N): q=L_[-1]*k/N; i=next(j for j in range(n) if L_[j]<=q<=L_[j+1]); f=(q-L_[i])/(L_[i+1]-L_[i]); a,z=E_[i],E_[(i+1)%n]; EX.append((a[0]+(z[0]-a[0])*f,a[1]+(z[1]-a[1])*f))
NO=[]
for k in range(N): a,z=EX[k-3],EX[(k+3)%N]; dx,dy=z[0]-a[0],z[1]-a[1]; q=hyp(dx,dy); NO.append((dy/q,-dx/q))
if sum((x+190)*u+(y-14)*v for (x,y),(u,v) in zip(EX,NO))<0: NO=[(-u,-v) for u,v in NO]      # outward
gap=lambda k,k0: (k-k0+N/2)%N-N/2
bump=lambda k,k0,w,p=2: math.exp(-abs(gap(k,k0)/w)**p)
wave=lambda k,m,ph: sin(2*pi*m*k/N+ph)
OFF=[[ 12+4*wave(k,5,.4)+118*bump(k,9,8.5,3)  +9*bump(k,176,15) for k in range(N)],                            # team A: a wide swing out, on the left
     [  1+7*wave(k,5,2.9)+ 118*bump(k,107,9.5,3.2)+11*sin((k-100)*.5)*bump(k,107,8,4) +12*bump(k,176,17) for k in range(N)],     # team B: a stumble, at the back
     [-13+4*wave(k,6,2.6)-128*bump(k,143,13,3)-4*bump(k,30,16) for k in range(N)]]                                # team C: a short cut, on the right
MID=[sorted(o[k] for o in OFF)[1] for k in range(N)]; MID=[sum(MID[(k+j)%N] for j in range(-3,4))/7 for k in range(N)]   # the merged line: the middle one of the three
at_=lambda k,o: (EX[k%N][0]+NO[k%N][0]*o,EX[k%N][1]+NO[k%N][1]*o)
s.ellipse(975,612,560,330,glow('#fff3dc',.75))
b([P(*q) for q in E_[::3]],'#fff0da')
for k_,q in ((.80,'#ffe0c2'),(.60,'#ffcfae'),(.36,'#ffb795')): b([P(-190+(x+190)*k_-6*(1-k_),14+(y-14)*k_) for x,y in E_[::5]],q)

# gloss of the lamps and old skate marks
on_ice=s.clip(f'<path d="{smooth(rim(1.0,0,0,350,36),True)}"/>'); s.raw(f'<g clip-path="{on_ice}">')
for L_ in ([(250,150),(420,120),(150,1000),(-60,1000)],[(470,100),(520,100),(270,1000),(200,1000)],[(1380,130),(1560,200),(1290,1000),(1080,1000)],[(1600,260),(1640,280),(1420,1000),(1350,1000)]): s.poly(L_,'#ffffff',opacity=.13)
def nick(x0,y0,x1,y1,bend,w):
    """a skate mark: a thin sliver, pointed at both ends"""
    mx,my=(x0+x1)/2,(y0+y1)/2; h=hyp(x1-x0,y1-y0); u,v=-(y1-y0)/h,(x1-x0)/h; s.path(f'M{x0} {y0}Q{f1(mx+u*bend)} {f1(my+v*bend)} {x1} {y1}Q{f1(mx+u*(bend-w*2))} {f1(my+v*(bend-w*2))} {x0} {y0}Z','#ffffff',opacity=.85)
for q in ((44,560,86,800,30,9),(66,560,112,760,24,6),(640,948,1010,934,-26,9),(700,972,960,964,-18,6),(1010,968,1290,856,-30,9),(1500,540,1470,760,-34,9),(1524,560,1500,720,-22,6),(330,268,600,196,-18,8),(372,276,540,230,-10,5),(1140,196,1380,262,14,8),(430,330,620,300,-20,7),(560,420,700,372,14,7),(1330,330,1420,430,-12,7)): nick(*q)
s.raw('</g>')

# ------------------------------------------------------------------ the thin lines, carved by the skaters
def track(o,w,q,k0=0,k1=N,shift=(0,0),step=2):
    L=[at_(k,o[k%N]) for k in range(k0,k1+1,step)]; closed=k1-k0>=N; L=L[:-1] if closed else L
    A=[];B=[]
    m_=len(L)
    for i,(x,y) in enumerate(L):
        a,z=(L[i-1],L[(i+1)%m_]) if closed else (L[max(0,i-1)],L[min(m_-1,i+1)]); dx,dy=z[0]-a[0],z[1]-a[1]; h=hyp(dx,dy) or 1; A.append((x-dy/h*w/2+shift[0],y+dx/h*w/2+shift[1])); B.append((x+dy/h*w/2+shift[0],y-dx/h*w/2+shift[1]))
    if closed: s.path(smooth([P(*p) for p in A],True)+smooth([P(*p) for p in B[::-1]],True),q)
    else: s.path(smooth([P(*p) for p in A])+'L'+smooth([P(*p) for p in B[::-1]])[1:]+'Z',q)
for o,(q,qd,ql) in zip(OFF,TEAM): track(o,12.5,qd)
for o,(q,qd,ql) in zip(OFF,TEAM): track(o,8.8,q)
# ------------------------------------------------------------------ the gold line, from the back of the machine round the right end
G0,G1=48,198
cap_=lambda w,q: b([P(at_(G0,MID[G0])[0]+w/2*cos(j*pi/4),at_(G0,MID[G0])[1]+w/2*sin(j*pi/4)) for j in range(8)],q)
cap_(35,GOD); track(MID,35,GOD,G0,G1); cap_(28,GO); track(MID,28,GO,G0,G1); track([m_+7.5 for m_ in MID],4,GOL,G0+1,G1-1)
# ------------------------------------------------------------------ the dotted line of the experts
for k in range(0,N,4):
    x,y=EX[k]; b([P(x+7.0*cos(a),y+7.0*sin(a)) for a in (0,pi/3,2*pi/3,pi,4*pi/3,5*pi/3)],'#ffffff'); b([P(x+5.2*cos(a),y+5.2*sin(a)) for a in (0,pi/3,2*pi/3,pi,4*pi/3,5*pi/3)],INK)
for k,o,z in ((62,19,15),(122,20,19),(150,17,14),(184,22,17)):
    x,y=P(*at_(k,MID[k]+o)); e=z*.26; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z','#ffffff')

# ================================================================== the three skaters, one robot per team
def skate(x,y,rot,q,qd,d=-1):
    """boot and blade; x,y = the ankle, d = which way the toe points"""
    with s.at(x,y,1,rot,flip=d>0):
        s.path('M-34 34H24',stroke='#8f97cf',sw=8); s.path('M-34 32H22Q30 32 32 26',stroke='#ffffff',sw=5); s.path('M-20 30V20M12 30V20',stroke='#c5cbf2',sw=6)
        s.path('M-13 -14H15V22H-27C-33 22 -33 8 -22 6C-15 5 -13 0 -13 -14Z',q); s.path('M3 -14H15V22H-4C6 12 5 0 3 -14Z',qd); s.path('M-10 -4H3M-12 4H1',stroke='#ffffff',sw=3.4)
def tube(p0,p1,p2,q,qd,w=19):
    d=f'M{p0[0]} {p0[1]}Q{p1[0]} {p1[1]} {p2[0]} {p2[1]}'; s.path(d,stroke=qd,sw=w); s.raw('<g transform="translate(-2 -2.5)">'); s.path(d,stroke=q,sw=w-6); s.raw('</g>')
def mitt(x,y,q='#ffffff',e='#cfd4f5',r=15): s.circle(x,y,r,e); s.circle(x-2,y-2,r-2.5,q); s.circle(x-r*.75,y+r*.35,r*.42,q)
def star5(x,y,r,q): s.poly([(x+(r if k%2==0 else r*.45)*cos(rad(-90+36*k)),y+(r if k%2==0 else r*.45)*sin(rad(-90+36*k))) for k in range(10)],q)
def robot_a(x,y,k=1):
    """team A: loses its balance and swings far out. x,y = the blade on the ice"""
    q,qd,ql=PK,PKD,PKL
    s.ellipse(x+6*k,y+2*k,74*k,15*k,'#2d2560',opacity=.30)
    with s.at(x,y,k,0):
        tube((20,-92),(66,-84),(98,-52),q,qd,22); skate(104,-52,-58,'#ffffff','#cfd4f5',1)
        tube((-6,-92),(18,-64),(-2,-42),q,qd,22); skate(-2,-36,0,'#ffffff','#cfd4f5')
        with s.at(0,-92,1,-13):
            tube((46,-48),(104,-40),(120,-92),q,qd); mitt(121,-98)
            B_='M-50 -34C-50 -66 -34 -78 0 -78S50 -66 50 -34V-8C50 18 30 30 0 30S-50 18 -50 -8Z'; s.path(B_,q); inside(B_,('M26 -84C40 -40 30 10 -30 34H60V-84Z',qd)); s.path('M-38 -40a26 26 0 0 1 16 -24',stroke=ql,sw=7)
            s.circle(-4,-22,20,'#ffffff'); star5(-4,-22,14,GO)
            tube((-46,-46),(-104,-60),(-110,-118),q,qd); mitt(-111,-124)
            s.rect(-13,-92,26,18,'#8f97cf',r=5)
            H_='M-62 -128C-62 -168 -36 -182 0 -182S62 -168 62 -128V-116C62 -94 48 -86 30 -86H-30C-48 -86 -62 -94 -62 -116Z'; s.path(H_,q); inside(H_,('M36 -190C56 -140 40 -100 -20 -84H70V-190Z',qd)); s.path('M-48 -136a34 34 0 0 1 24 -34',stroke=ql,sw=8)
            s.rect(-48,-150,92,52,'#2a1240',r=22)
            for ex in (-24,18): s.circle(ex,-128,15,'#ffffff'); s.circle(ex-2,-125,7,'#2a1240'); s.circle(ex-5,-128,2.6,'#ffffff')
            s.ellipse(-4,-107,7,6,'#ff9ccb')
            s.path('M4 -182Q12 -204 -8 -214',stroke='#8f97cf',sw=6); s.circle(-10,-220,11,GO); s.circle(-13,-223,3.6,'#ffffff')
            s.path('M-34 -84Q0 -70 36 -84L40 -68Q0 -54 -36 -68Z','#ffffff'); s.path('M34 -76C66 -84 80 -62 112 -74L108 -52C80 -44 62 -62 34 -62Z','#ffffff'); s.path('M52 -78L50 -63M74 -72L72 -56M94 -71L92 -54',stroke=GO,sw=7)
        for a,b_,cx,cy in ((-150,-250,-164,-226),(-168,-216,-178,-192),(136,-226,152,-204)): s.path(f'M{a} {b_}Q{cx} {b_+8} {cx} {cy}',stroke='#ffffff',sw=6)
def robot_b(x,y,k=1):
    """team B: sat down hard at the back"""
    q,qd,ql=BU,BUD,BUL
    s.ellipse(x,y-4*k,124*k,20*k,'#2d2560',opacity=.30)
    with s.at(x,y,k):
        tube((34,-62),(76,-44),(70,-12),q,qd); mitt(72,-10)
        with s.at(0,-10,1,6):
            B_='M-44 -84H40C52 -84 56 -76 56 -66V-14C56 0 48 6 36 6H-36C-50 6 -56 -2 -56 -14V-66C-56 -78 -54 -84 -44 -84Z'; s.path(B_,q); inside(B_,('M26 -90C40 -50 30 -10 -20 10H70V-90Z',qd)); s.path('M-44 -50V-62a12 12 0 0 1 12 -12',stroke=ql,sw=7)
            s.rect(-30,-60,46,34,'#ffffff',r=8); star5(-7,-42,14,GO); s.rect(-12,-98,26,18,'#8f97cf',r=5)
            with s.at(0,-134,1,-15):
                s.rect(-64,-44,128,86,q,r=20); inside('<rect x="-64" y="-44" width="128" height="86" rx="20"/>',('M40 -60C56 -10 30 30 -40 46H80V-60Z',qd)); s.path('M-50 -14a20 20 0 0 1 18 -18',stroke=ql,sw=8); s.rect(-50,-30,96,58,'#2a1240',r=16)
                for ex in (-26,20): s.path(f'M{ex-9} -13l18 18M{ex+9} -13l-18 18',stroke='#ffffff',sw=6.5)
                s.path('M-20 17q6 -8 12 0t12 0t10 -2',stroke='#8db0ff',sw=5.5)
                s.path('M-30 -44L-44 -72M28 -44L48 -66',stroke='#8f97cf',sw=6); s.circle(-45,-76,9,GO); s.circle(50,-69,9,GO)
        tube((-30,-20),(-78,-52),(-112,-24),q,qd,24); skate(-124,-24,62,'#ffffff','#cfd4f5')
        tube((24,-16),(66,-40),(112,-14),q,qd,24); skate(122,-18,-52,'#ffffff','#cfd4f5',1)
        tube((-46,-74),(-104,-92),(-62,-152),q,qd); mitt(-60,-154)
        for a,b_,r in ((-96,-206,12),(-6,-242,14),(92,-206,12)): star5(a,b_,r,GO)
        s.path('M-78 -226Q-50 -246 -28 -246M22 -246Q56 -242 76 -224',stroke='#ffffff',sw=5)
        for a,b_,r in ((-150,-8,7),(-168,-24,5),(146,2,7),(164,-14,5)): s.poly([(a,b_-r),(a+r,b_),(a,b_+r),(a-r,b_)],'#ffffff')
def robot_c(x,y,k=1):
    """team C: glides off, eyes shut, very pleased with its short cut"""
    q,qd,ql=GR,GRD,GRL
    s.ellipse(x-4*k,y+2*k,70*k,14*k,'#2d2560',opacity=.30)
    with s.at(x,y,k):
        tube((14,-98),(62,-102),(102,-126),q,qd,22); skate(110,-132,-112,'#ffffff','#cfd4f5',1)
        tube((0,-96),(6,-70),(0,-42),q,qd,22); skate(0,-36,0,'#ffffff','#cfd4f5')
        with s.at(4,-98,1,-24):
            tube((34,-62),(92,-52),(116,-92),q,qd); mitt(119,-96)
            B_='M-36 -88H36L48 -4C48 16 24 24 0 24S-48 16 -48 -4Z'; s.path(B_,q); inside(B_,('M20 -96C34 -40 30 10 -20 28H60V-96Z',qd)); s.path('M-28 -70L-36 -14',stroke=ql,sw=7)
            s.circle(-2,-30,20,'#ffffff'); star5(-2,-30,14,GO)
            tube((-32,-68),(-74,-54),(-72,-14),q,qd); mitt(-73,-8)
            s.rect(-12,-104,24,20,'#8f97cf',r=5)
            with s.at(0,-104,1,16):
                H_='M-50 -4C-60 -4 -62 -14 -59 -24L-38 -80C-34 -92 -26 -96 -14 -96H14C26 -96 34 -92 38 -80L59 -24C62 -14 60 -4 50 -4Z'; s.path(H_,q); inside(H_,('M18 -100C40 -50 30 -14 -20 0H70V-100Z',qd)); s.path('M-40 -36L-26 -76',stroke=ql,sw=7)
                s.path('M-36 -62H36L46 -30C48 -22 44 -18 36 -18H-36C-44 -18 -48 -22 -46 -30Z','#2a1240')
                for ex in (-18,16): s.path(f'M{ex-9} -42q9 -11 18 0',stroke='#ffffff',sw=6)
                s.path('M-12 -29Q0 -20 14 -31',stroke='#7fe6b8',sw=5.5); s.ellipse(-31,-29,6,4,'#ff8fc8'); s.ellipse(31,-29,6,4,'#ff8fc8')
                s.path('M0 -96V-112',stroke='#8f97cf',sw=6); s.circle(0,-118,9,GO)

# ================================================================== Chip's ice machine: three thin lines in, one gold line out. It drives to the left
def machine(x,y,k=1,rot=0):
    CH='#ff5f4a'; Y1,Y2,Y3='#ffcf2e','#e39a14','#fff0a3'; PL,PLD,PLL='#7a2f68','#4b1c42','#b45a92'
    with s.at(x,y,k,rot):
        s.ellipse(6,-10,206,36,'#2d2560',opacity=.36)
        # sled at the back with the gold roller
        s.poly([(112,-62),(138,-104),(208,-104),(190,-62)],PLL); s.poly([(190,-62),(208,-104),(212,-46),(194,-4)],PLD)
        s.rect(110,-62,84,58,PL,r=8); s.rect(110,-62,84,10,PLL,r=5); s.line(208,-46,190,-14,GOD,36); s.line(206,-48,188,-17,GO,28); s.circle(189,-15,18,GOD); s.circle(187,-17,14.5,GO); s.circle(183,-21,4.5,GOL); s.line(206,-58,196,-40,GOL,5)
        # deck behind the tank, lever, Chip
        s.poly([(30,-108),(58,-152),(186,-152),(154,-108)],'#ffb18f')
        s.line(180,-134,196,-196,'#8f97cf',9); s.circle(197,-204,13,GOD); s.circle(195,-206,10,GO)
        cx,cy,cs=88,-222,176
        s.arm(cx+82,cy+14,cx+122,cy+58,192,-186,cs,color=CH)
        s.chip(cx,cy,cs,mood='joy',color=CH,shoes='#1fbf9c',shadow=False,arms=False,look=(-6,4))
        with s.at(cx,cy,cs/200):                            # ear muffs
            s.path('M-108 -26C-122 -166 122 -166 108 -26',stroke='#1fbf9c',sw=16); s.path('M-107 -40C-112 -150 50 -166 92 -102',stroke='#8ff0da',sw=4.5)
            for a,q in ((-110,'#ffffff'),(110,'#e4e8ff')): s.circle(a,-10,29,'#b9c0ee'); s.circle(a-2,-13,25,q)
            s.path('M-74 74Q0 96 74 74L80 100Q0 124 -80 100Z','#1fbf9c'); s.path('M-50 81L-52 107M-24 87L-25 113M4 89V115M32 87L33 112M58 80L62 106',stroke='#ffffff',sw=7)
        s.glove(194,-188,cs)
        # tank
        s.poly([(-146,-150),(-116,-196),(48,-196),(30,-150)],Y3); s.poly([(-126,-157),(-104,-189),(24,-189),(10,-157)],Y2); s.poly([(-117,-157),(-99,-184),(18,-184),(6,-157)],GO)
        T_='M-176 -56L-164 -134Q-161 -150 -146 -150H18Q34 -150 34 -134V-34H-160Q-179 -36 -176 -56Z'; s.path(T_,Y1); inside(T_,('M4 -160C12 -100 -40 -56 -190 -52V-20H60V-160Z',Y2)); s.path('M-163 -74L-154 -130Q-152 -139 -143 -139H-120',stroke=Y3,sw=7)
        # deck side
        s.rect(34,-110,122,76,'#ff7e5a',r=10); s.path('M100 -110H146a10 10 0 0 1 10 10V-44a10 10 0 0 1 -10 10H70C100 -50 108 -80 100 -110Z','#d9506a'); s.rect(34,-110,122,9,'#ffc2a8',r=4)
        s.rect(-168,-46,326,14,PLD,r=5)
        # picture on the tank: three thin lines become one
        s.rect(-112,-142,134,62,'#fff6ef',r=12); s.path('M-98 -128C-68 -128 -66 -111 -40 -111',stroke=PK,sw=7); s.path('M-98 -111H-40',stroke=BU,sw=7); s.path('M-98 -94C-68 -94 -66 -111 -40 -111',stroke=GR,sw=7); s.line(-38,-111,-12,-111,GOD,18); s.line(-38,-111,-12,-111,GO,13); s.poly([(-14,-129),(13,-111),(-14,-93)],GO,GOD,3)
        # hoses from the three readers into the tank
        RD_=((0,-18,TEAM[2]),(-10,0,TEAM[1]),(-20,18,TEAM[0]))
        for dx,dy,(q,qd,ql) in RD_:
            hx,hy=-214+dx,-32+dy; d=f'M{hx} {hy-8}C{hx-10} {hy-80} {-192+dx*.6} {-168+dy*.3} {-96+dx*1.3} {-172+dy*.5}'; s.path(d,stroke=qd,sw=16); s.raw('<g transform="translate(-2 -2.5)">'); s.path(d,stroke=q,sw=10); s.raw('</g>')
        for dx,dy,(q,qd,ql) in RD_:
            hx,hy=-214+dx,-32+dy; s.path(f'M-168 -50L{hx+12} {hy}',stroke=PLD,sw=8); s.circle(hx,hy,14,qd); s.circle(hx-2,hy-2,10.5,q); s.circle(hx-3,hy-3,4.2,'#ffffff')
        # wheels
        for wx in (-104,98):
            s.circle(wx,-34,42,'#2a1240'); s.circle(wx,-34,42,'none',stroke='#1b0f3b',sw=5); s.circle(wx-3,-37,24,'#fff6ef'); s.circle(wx,-34,22,'#e7d3de'); s.circle(wx-2,-36,9,PL)
            for a in range(0,360,45): s.circle(wx+33*cos(rad(a)),-34+33*sin(rad(a)),4,'#8f7fae')
        # steering wheel, held with one hand
        s.path('M-16 -168L-42 -212',stroke=PLD,sw=11); s.raw('<g transform="translate(-44 -216) rotate(-26)">'); s.ellipse(0,0,36,15,PLD); s.ellipse(0,-1,27,8.5,'#ffb3c4'); s.path('M-30 0H30M0 -10V10',stroke=PLD,sw=5); s.raw('</g>')
        s.arm(cx-82,cy+18,-34,cy+72,-52,-196,cs,color=CH); s.glove(-54,-202,cs)

# ================================================================== the scoreboard over the ice
for x in (650,950): s.line(x,-6,x,16,'#1b0f3b',8)
s.rect(602,16,396,84,'#1b0f3b',r=18,opacity=.35); s.rect(596,8,396,84,'#e39a14',r=18); s.rect(596,8,396,78,GO,r=18); s.rect(608,18,372,60,'#2a1040',r=10)
for k in range(13): s.circle(616+k*29.7,13.4,3.6,'#fffbe0'); s.circle(616+k*29.7,82,3.6,'#fffbe0')
s.label(794,48,'Same ice for all',size=42,color='#fff0a3',weight=800)

# ================================================================== everyone on the ice, from the back to the front
robot_b(978,392,.76)
robot_c(1467,612,.82)
robot_a(282,740,1.0)
machine(888,812,.92,-3)

# ================================================================== front left: the experts, with the trace that they agreed on
def limb(pts,w0,w1,col):
    n=len(pts); A=[];B=[]
    for i,(x,y) in enumerate(pts):
        a,z=pts[max(0,i-1)],pts[min(n-1,i+1)]; dx,dy=z[0]-a[0],z[1]-a[1]; q=hyp(dx,dy) or 1; w=(w0+(w1-w0)*i/(n-1))/2; A.append((x-dy/q*w,y+dx/q*w)); B.append((x+dy/q*w,y-dx/q*w))
    s.circle(*pts[0],w0/2,col); s.circle(*pts[-1],w1/2,col); s.path(smooth(A)+'L'+smooth(B[::-1])[1:]+'Z',col)
def curve(p0,p1,p2,n=7): return [((1-t)**2*p0[0]+2*t*(1-t)*p1[0]+t*t*p2[0],(1-t)**2*p0[1]+2*t*(1-t)*p1[1]+t*t*p2[1]) for t in [i/(n-1) for i in range(n)]]
def expert(x,y,k=1):
    """the doctor of the page before: silver curls, white coat. Turned to the right"""
    SK,SD='#8d5a3b','#6b3d31'; CO,CS,CD='#ffffff','#dcd2f4','#b5a6de'; HR,HD='#f1ecfb','#c3b7e4'; TE,TD='#1fbf9c','#138a78'
    with s.at(x,y,k,0,True):
        T='M-42 104C-60 112 -70 140 -70 190V400H140C136 280 132 220 112 160C104 122 84 104 54 98L20 90Z'
        s.path(T,CO); inside(T,('M64 90C104 180 92 360 84 530H150V90Z',CS),('M100 130C122 220 118 380 112 530H160V130Z',CD))
        s.path('M-26 96L4 214L44 92Z',TE); s.path('M8 200L44 92H20Z',TD); s.path('M-30 94L-52 132L-34 146L-44 162L4 262L6 214Z',CO,CD,5); s.path('M46 90L76 130L56 144L66 162L6 262L6 214Z',CS,CD,5)
        s.path('M-28 100C-34 150 -26 184 -10 204M50 98C62 146 52 184 34 206',stroke='#ff5a5f',sw=9)
        s.path('M-10 44H36V92Q14 116 -14 98Z',SD)
        with s.at(0,0,1,-8):
            for a,b_,r in ((-40,-46,22),(-18,-62,26),(12,-66,28),(40,-52,27),(58,-26,25),(62,4,22),(54,28,17)): s.circle(a,b_,r,HR)
            for a,b_,r in ((52,-54,18),(70,-24,16),(72,6,14),(62,30,11)): s.circle(a,b_,r,HD)
            F_='M-42 -34C-53 -18 -57 -4 -55 10C-54 34 -44 54 -20 61C4 66 32 54 43 30C50 8 50 -20 42 -40C20 -58 -24 -54 -42 -34Z'
            s.path(F_,SK); s.path('M-20 61C4 66 32 54 43 30C47 18 49 4 48 -10C40 22 18 42 -26 50C-24 54 -22 58 -20 61Z',SD)
            for a,b_,r in ((-34,-42,13),(-14,-48,14),(8,-49,14),(30,-43,14),(40,-37,8),(44,-24,12),(48,-6,8)): s.circle(a,b_,r,HR)
            s.path('M-30 -56a22 22 0 0 1 16 -12M4 -72a24 24 0 0 1 16 -6',stroke='#ffffff',sw=6)
            s.circle(46,8,12,SK); s.path('M42 9a6 6 0 0 1 8 -6',stroke=SD,sw=4); s.circle(47,25,5.5,GO)
            for ex,rx in ((-33,11.5),(4,13)): s.ellipse(ex,-2,rx,16,'#ffffff'); s.ellipse(ex-4,-1,7.4,9,NIGHT); s.circle(ex-6.5,-5,2.8,'#ffffff'); s.circle(ex,-1,18,'none',stroke='#ff5a5f',sw=4.5)
            s.path('M-15 -3H-14M22 -1L42 3',stroke='#ff5a5f',sw=4.5); s.path('M-48 -26q9 -9 20 -6M-8 -29q14 -9 28 1',stroke=HR,sw=6.5); s.path('M-21 14q-10 7 -1 11',stroke=SD,sw=5)
            s.path('M-36 36Q-18 52 4 34',stroke='#4a1a2c',sw=5.5); s.ellipse(18,28,9,6,'#d8604f',opacity=.65)
def sheet(x,y,k,rot):
    """the patch on paper, with the same dotted line round it as on the ice"""
    with s.at(x,y,k,rot):
        s.rect(-112+8,-76+12,224,152,'#2d2560',r=12,opacity=.35); s.rect(-112,-76,224,152,'#c9703f',r=12); s.rect(-101,-65,202,130,'#fffaf0',r=5); s.rect(-30,-88,60,24,'#8f8aa8',r=8); s.rect(-30,-88,60,9,'#d9d3ee',r=4)
        q=[P(*e) for e in EX]; mx,my=(min(a for a,_ in q)+max(a for a,_ in q))/2,(min(b_ for _,b_ in q)+max(b_ for _,b_ in q))/2; f=lambda a,b_:((a-mx)*.205,(b_-my)*.235+2)
        b([f(*e) for e in q[::8]],'#ffdcbc')
        for e in q[::10]: X,Y=f(*e); s.circle(X,Y,5,INK)
def fan_back(x,y,k,hat,hatd,top,hair,skin):
    """a fan in the front row, seen from behind, in a woolly hat"""
    with s.at(x,y,k):
        s.path('M-104 200C-104 116 -78 84 -34 74H34C78 84 104 116 104 200Z',top); s.path('M40 76C78 86 104 116 104 200H56C70 150 64 108 40 76Z',darken(top,.25)); s.rect(-46,60,92,30,lighten(top,.25),r=14)
        s.circle(-57,30,12,skin); s.circle(57,30,12,darken(skin,.18)); s.path('M-54 0C-58 46 -40 62 0 62S58 46 54 0Z',hair); inside('M-54 0C-58 46 -40 62 0 62S58 46 54 0Z',('M24 0C36 30 26 56 -6 70H70V0Z',darken(hair,.35))); s.path('M-36 26Q-34 44 -24 54M-14 26Q-13 46 -8 58',stroke=lighten(hair,.22),sw=4.5); C_='M-60 6C-66 -84 66 -84 60 6Z'; s.path(C_,hat); inside(C_,('M18 -80C46 -40 44 0 36 20H70V-90Z',hatd)); s.rect(-66,-10,132,30,'#ffffff',r=13); s.path('M22 -10H53a13 13 0 0 1 13 13V7a13 13 0 0 1 -13 13H30C34 10 30 0 22 -10Z','#d9d9f5')
        for a in (-36,-12,12,36): s.path(f'M{a} -4v18',stroke='#c9cbee',sw=5)
        s.circle(0,-72,20,'#ffffff'); s.path('M8 -54a20 20 0 0 0 11 -22',stroke='#d9d9f5',sw=6)
expert(214,856,.92)
limb(curve((262,994),(330,1008),(352,968)),50,42,'#dcd2f4'); sheet(430,900,.98,5); limb(curve((258,984),(330,1000),(346,962)),46,36,'#ffffff'); s.path('M268 1004Q330 1014 356 984',stroke='#dcd2f4',sw=7); s.circle(343,948,17,'#8d5a3b')
for a in (0,11,22): s.line(340,940+a*.9,362,934+a,'#8d5a3b',11)
s.path('M350 940h13M350 951h13',stroke='#6b3d31',sw=2.6)
fan_back(70,902,.86,PK,PKD,'#8a5cf6','#4a2a1c','#e0a47c')
# front right: two fans, one with a pennant
s.line(1420,1010,1376,800,'#8a4b3a',10); s.poly([(1376,798),(1388,854),(1292,846)],GR); s.poly([(1382,826),(1388,854),(1292,846)],GRD)
fan_back(1440,950,.86,GR,GRD,'#ffb18f','#2a1a3a','#8d5a3b'); fan_back(1566,900,.92,BU,BUD,'#ff7e79','#c9502c','#f1c19b')

# ================================================================== labels
def pill(x,y,text,fill,color,size=34): return s.tag(x,y,text,fill=fill,size=size,color=color)
pill(446,462,'Team A','#cf1578','#ffffff'); pill(1190,268,'Team B',BU,'#ffffff'); pill(1468,700,'Team C',GRD,'#ffffff')
pill(1136,868,'Merged trace',GO,INK)
T_X='Experts\u2019 trace'; w_=text_w(T_X,34)+130; x_=572; y_=934; s.rect(x_+3,y_-27+6,w_,55,NIGHT,r=27,opacity=.25); s.rect(x_,y_-27,w_,55,'#ffffff',r=27)
for j in range(4): s.circle(x_+30+j*18,y_,6.5,INK)
s.label(x_+106,y_,T_X,size=34,color=INK,anchor='start')
s.save('/home/user/sky-book/art/indiana-bakas-2.svg')
