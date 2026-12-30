import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# Halftime. Every player is one part of a new protein. The screens replay the start (a random scramble) and the halfway point;
# on the field the same players now form one curling chain that grips the orange patch of the flu protein, here a parade float made of balloons.
s=Scene('washington-baker-2','royal',title='A marching band turns from a scramble into one chain that grips a float',
 desc='A football stadium at night, seen from high in the stands. A marching band in rainbow colors has formed one long curling chain that hugs an orange patch on a huge lumpy balloon float. Two big screens replay the same players earlier: first scattered at random, then half formed. In front, Chip the drum major stands on a ladder, pictures the finished shape and points the way with a baton.')
c=s.c; INK=c.ink; cos,sin,rad=math.cos,math.sin,math.radians
RB=['#ff4557','#ff7a35','#ffa61c','#ffd52e','#b9e234','#4fcf5a','#17c3a2','#27b4f0','#3d74ff','#6d50f2','#ab4cec','#f757b4']
def hue(t): t=max(0,min(.9999,t))*11; i=int(t); return mix(RB[i],RB[i+1],t-i)
def soft(col,o0,mid=.5):
    """radial glow that fades out"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o0*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def fade(col,o0,o1,x1=0,y1=0,x2=0,y2=1):
    i=s._id('f'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def spark(x,y,z,col='#ffffff',op=None):
    e=z*.24; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)
pd=lambda P,z='': 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in P)+z

# ================================================================== the field as a real plane: X to the right, Z away from the reader
D,YH,H0=1484.,-300.,920.
def P(X,Z): k=D/(D+Z); return 800+X*k,YH+H0*k,k
def plan(x,y): k=(y-YH)/H0; return (x-800)/k,D/k-D
FAR,NEAR=plan(800,352)[1],plan(800,912)[1]
KX,KY=872,548                       # the foot of the orange patch
X0,Z0=plan(KX,KY)

# ================================================================== the band (one drawing per view, colored by "color")
def band_defs():
    W,WD,G,I='#ffffff','#cfc4f2','#ffcf4a',INK; sh='fill="#1b0f3b" opacity=".26"'
    s.defs+=[f'<g id="wb2-sb"><path d="M-3 -36L-11 -20L-15 -5" stroke="{WD}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round" fill="none"/><path d="M-21 -6h10l3 7h-15z" fill="{I}"/><path d="M2 -36L11 -23L8 -5" stroke="{W}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" fill="none"/><path d="M2 -6h11l7 4v3h-18z" fill="{I}"/><path d="M-13 -62Q-13 -70 -4 -70H5Q13 -70 13 -61L15 -31Q0 -26 -15 -31Z" fill="currentColor"/><path d="M-13 -62Q-13 -70 -4 -70L-5 -29Q-11 -29.5 -15 -31Z" {sh}/><path d="M-10 -66L13 -40" stroke="{W}" stroke-width="5"/><path d="M-15 -36Q0 -31 15 -36L15 -31Q0 -26 -15 -31Z" fill="{G}"/></g>',
     f'<g id="wb2-sh"><circle cx="2" cy="-80" r="12.5" fill="currentColor"/><path d="M-10 -84a12.5 12.5 0 0 0 9 16.2L0 -78Z" fill="#8a2336" opacity=".25"/><circle cx="15" cy="-78" r="2.6" fill="currentColor"/><ellipse cx="9" cy="-80" rx="2.1" ry="3.1" fill="{I}"/><path d="M5 -73q4 2.500 7.500 -.5" stroke="#7a1f3a" stroke-width="2" fill="none" stroke-linecap="round"/></g>',
     f'<g id="wb2-st"><path d="M-11 -88L-13 -109H15L14 -88Z" fill="currentColor"/><path d="M-11 -88L-13 -109H-3L-4 -88Z" {sh}/><path d="M-12 -93H14.5V-87H-11.5Z" fill="{G}"/><path d="M11 -89Q22 -88 23 -84L10 -85Z" fill="{I}"/><path d="M1 -108C-9 -117 -8 -131 0 -135C7 -131 10 -119 4 -108Z" fill="{W}"/><path d="M1 -108C-9 -117 -8 -131 0 -135C-3 -125 -2 -115 1 -108Z" fill="{WD}"/><circle cx="9" cy="-100" r="4" fill="{G}"/></g>',
     f'<g id="wb2-fb"><path d="M-7 -36V-6" stroke="{W}" stroke-width="12"/><path d="M7 -36V-6" stroke="{WD}" stroke-width="12"/><path d="M-15 -7h15v8h-17z" fill="{I}"/><path d="M0 -7h15l2 8h-17z" fill="{I}"/><path d="M-18 -60Q-18 -70 -8 -70H8Q18 -70 18 -60L17 -31Q0 -26 -17 -31Z" fill="currentColor"/><path d="M8 -70Q18 -70 18 -60L17 -31Q10 -29 5 -28.7Z" {sh}/><path d="M-14 -67L13 -34M14 -67L-13 -34" stroke="{W}" stroke-width="4.6"/><path d="M-17 -36Q0 -31 17 -36L17 -31Q0 -26 -17 -31Z" fill="{G}"/><path d="M-21 -65h10v5h-10zM11 -65h10v5h-10z" fill="{G}"/></g>',
     f'<g id="wb2-fh"><circle cx="0" cy="-79" r="12.5" fill="currentColor"/><path d="M5 -90.5a12.5 12.5 0 0 1 -5 24C6 -71 8 -81 5 -90.5Z" fill="#8a2336" opacity=".22"/><ellipse cx="-4.6" cy="-78.500" rx="2.1" ry="3" fill="{I}"/><ellipse cx="4.6" cy="-78.500" rx="2.1" ry="3" fill="{I}"/><path d="M-4 -72.500q4 3.500 8 0" stroke="#7a1f3a" stroke-width="2.200" fill="none" stroke-linecap="round"/></g>',
     f'<g id="wb2-ft"><path d="M-12 -88L-14 -109H14L12 -88Z" fill="currentColor"/><path d="M5 -88L6 -109H14L12 -88Z" {sh}/><path d="M-13 -93H13V-88H-13Z" fill="{G}"/><path d="M-13 -89Q0 -82 13 -89L13.5 -87Q0 -79 -13.500 -87Z" fill="{I}"/><path d="M0 -108C-9 -116 -8 -131 0 -136C8 -131 9 -116 0 -108Z" fill="{W}"/><path d="M0 -108C9 -116 8 -131 0 -136C3 -126 3 -115 0 -108Z" fill="{WD}"/><circle cx="0" cy="-101" r="5" fill="{G}"/></g>',
     f'<g id="wb2-bb"><path d="M-7 -36V-6" stroke="{W}" stroke-width="12"/><path d="M7 -36V-6" stroke="{WD}" stroke-width="12"/><path d="M-14 -6h13v7h-14z" fill="{I}"/><path d="M1 -6h13l1 7h-14z" fill="{I}"/><path d="M-18 -60Q-18 -70 -8 -70H8Q18 -70 18 -60L17 -31Q0 -26 -17 -31Z" fill="currentColor"/><path d="M8 -70Q18 -70 18 -60L17 -31Q10 -29 5 -28.7Z" {sh}/><path d="M-14 -67L13 -34" stroke="{W}" stroke-width="4.6"/><path d="M-17 -36Q0 -31 17 -36L17 -31Q0 -26 -17 -31Z" fill="{G}"/><path d="M-21 -65h10v5h-10zM11 -65h10v5h-10z" fill="{G}"/></g>',
     '<g id="wb2-bh"><circle cx="0" cy="-79" r="12.5" fill="currentColor"/></g>',
     f'<g id="wb2-bt"><path d="M-12 -88L-14 -109H14L12 -88Z" fill="currentColor"/><path d="M5 -88L6 -109H14L12 -88Z" {sh}/><path d="M-13 -93H13V-88H-13Z" fill="{G}"/><path d="M0 -108C-9 -116 -8 -131 0 -136C8 -131 9 -116 0 -108Z" fill="{W}"/><path d="M0 -108C9 -116 8 -131 0 -136C3 -126 3 -115 0 -108Z" fill="{WD}"/></g>']
band_defs()
SK=['#8d5a3b','#f1c19b','#5c3a26','#e0a47c','#c68642']; HR=['#2a1230','#5a2a1e','#1a0f1f','#c2602f','#e8a13a']
PS=.84                              # size of a player against the field
def player(x,y,k,view,col,i,rot=0):
    v={'r':'s','l':'s'}.get(view,view); skin=SK[(i*7+i//3)%5] if v!='b' else HR[(i*3)%5]
    s.raw(f'<g transform="translate({f1(x)} {f1(y)})'+(f' rotate({f1(rot)})' if rot else '')+f' scale({-k if view=="l" else k:.3f} {k:.3f})"><use href="#wb2-{v}b" color="{col}"/><use href="#wb2-{v}h" color="{skin}"/><use href="#wb2-{v}t" color="{col}"/></g>')
def along(ctrl,n):
    """n points at equal steps along a smooth curve"""
    Q=[tuple(2*a-b for a,b in zip(ctrl[0],ctrl[1]))]+list(ctrl)+[tuple(2*a-b for a,b in zip(ctrl[-1],ctrl[-2]))]; pts=[]
    for i in range(1,len(Q)-2):
        for q in range(24):
            t=q/24; a,b,c_,d=Q[i-1],Q[i],Q[i+1],Q[i+2]; pts.append(tuple(.5*((2*b[k])+(-a[k]+c_[k])*t+(2*a[k]-5*b[k]+4*c_[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c_[k]+d[k])*t**3) for k in (0,1)))
    pts.append(tuple(ctrl[-1])); L=[0]
    for a,b in zip(pts,pts[1:]): L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    out=[]; j=0
    for i in range(n):
        u=L[-1]*i/(n-1)
        while j<len(L)-2 and L[j+1]<u: j+=1
        f=(u-L[j])/((L[j+1]-L[j]) or 1); out.append(tuple(pts[j][k]+(pts[j+1][k]-pts[j][k])*f for k in (0,1)))
    return out
# the finished shape, seen from above: a curl on the left, a loop that hugs the patch, a long sweep, and a tip that closes the grip
NP=34
CTRL=[(-300,-52),(-376,10),(-360,108),(-258,146),(-158,122),(-80,66),(-90,-20),(-134,-104),(-214,-178),(-196,-268),(-70,-322),(70,-326),(196,-276),(254,-176),(214,-78),(126,-48),(86,24)]
SHAPE,FINE=along(CTRL,NP),along(CTRL,(NP-1)*5+1)
RR=random.Random(11)
def scramble():
    """the random start: a loose cloud near the target, everybody facing any way"""
    pts=[]
    while len(pts)<NP:
        X,Z=RR.gauss(-90,205),RR.gauss(-80,150)
        if -420<X<330 and -330<Z<175 and math.hypot(X,Z)>112 and not(X>60 and Z>-30) and all(math.hypot(X-a,(Z-b))>44 for a,b in pts): pts.append((X,Z))
    return pts
START=scramble()
for i,x,y in ((0,500,752),(16,562,792),(26,1210,788)): a,b=plan(x,y); START[i]=(a-X0,b-Z0)       # three start places from which the reader can follow the footprints
FACE=[RR.choice('fbrl') for _ in range(NP)]
def heading(pts,i):
    a,b=pts[max(0,i-1)],pts[min(NP-1,i+1)]; dx,dz=b[0]-a[0],b[1]-a[1]; return ('r' if dx>0 else 'l') if abs(dx)>abs(dz)*.8 else ('f' if dz<0 else 'b')

# ================================================================== night sky, stands, lights
R=random.Random(4)
s.rect(-2,-2,1604,420,s.grad('#170758','#2f14a0','#6a35dc'))
for _ in range(70):
    x,y=R.uniform(0,1600),R.uniform(4,190)
    if any(math.hypot(x-a,y-b)<r for a,b,r in ((1346,62,72),(1474,54,60),(1566,38,44),(1194,66,80))): continue
    spark(x,y,R.choice([3.5,4.5,5,6.5,8]),R.choice(['#ffffff','#ffffff','#ffe08a','#ffc3ea']),R.choice([.7,.85,1]))
def firework(x,y,r,q,n=16,seed=0):
    S=random.Random(seed)
    for a in range(n):
        an=2*math.pi*a/n; l=r*S.uniform(.86,1.06); s.line(x+r*.30*cos(an),y+r*.30*sin(an),x+l*.82*cos(an),y+l*.82*sin(an),mix(q,'#ffffff',.15),4.4); s.circle(x+l*cos(an),y+l*sin(an),4.6,'#fff6c9'); 
        an+=math.pi/n; s.circle(x+r*.56*cos(an),y+r*.56*sin(an),3.6,lighten(q,.45))
    s.circle(x,y,6,'#ffffff')
firework(1346,62,54,'#ffc22e',16,1); firework(1474,54,42,'#ff6b9a',14,2); firework(1566,38,28,'#2fd6b5',11,3)
WALL=lambda x: 309+5*((x-800)/800)**2
RIM=lambda x: 186-74*((x-800)/800)**2
def band(f,g,q,x0=-10,x1=1610,op=None):
    X=[x0+(x1-x0)*k/28 for k in range(29)]; s.path(pd([(x,f(x)) for x in X]+[(x,g(x)) for x in X[::-1]],'Z'),q,opacity=op)
band(RIM,WALL,s.grad('#4a22b4','#34169a')); band(lambda x:RIM(x)-12,lambda x:RIM(x)+3,'#8f63f0'); band(lambda x:RIM(x)-12,lambda x:RIM(x)-7,'#c3a5ff')
# the crowd on the far side
cr={}; CQ=[mix(q,'#3a1a9c',.34) for q in ('#ff6b8f','#ffc22e','#2fd6b5','#ff8a4a','#8fb4ff','#ffb3d1','#c38bff','#fff0c2')]
for r in range(9):
    f=(r+.6)/9.4; n=112
    for i in range(n):
        x=-6+i*1614/(n-1)+(7 if r%2 else 0)+R.uniform(-2.2,2.2); y=WALL(x)+(RIM(x)-WALL(x))*f+R.uniform(-1.5,1.5)
        if abs(((x-800)/800)*3.2%1-.5)<.035: continue                       # aisles
        if 396<x<1056 and y<262: continue
        cr.setdefault(R.randrange(8),[]).append((x,y,5.2+.5*abs(x-800)/800))
for q,L in cr.items(): s.path(''.join(f'M{f1(x-r)} {f1(y)}a{f1(r)} {f1(r)} 0 1 1 {f1(2*r)} 0l{f1(r*.5)} {f1(r*1.35)}h{f1(-3*r)}Z' for x,y,r in L),CQ[q])
for _ in range(16):
    x=R.uniform(20,1580); y=WALL(x)+(RIM(x)-WALL(x))*R.uniform(.15,.9)
    if x>1125 or y>294: spark(x,y,R.uniform(7,12),'#ffffff')
def tower(x,y,base):
    a,b='#b9a6f5','#6a4fe0'
    for sx in (-1,1): s.line(x+sx*15,y+30,x+sx*24,base,b if sx>0 else a,9)
    for k in range(5): u=y+44+k*(base-y-50)/5; v=y+44+(k+1)*(base-y-50)/5; s.line(x-16-k*1.6,u,x+18+k*1.6,v,b,4); s.line(x+16+k*1.6,u,x-18-k*1.6,v,b,4)
    s.circle(x,y,118,soft('#fff3c4',.55,.40)); s.rect(x-62+4,y-38+7,124,78,NIGHT,r=12,opacity=.35); s.rect(x-62,y-38,124,78,'#4a2bb8',r=12); s.rect(x-62,y-38,124,8,'#a98bff',r=4)
    for i in range(4):
        for j in range(2): u,v=x-43+i*28.7,y-11+j*30; s.circle(u,v,12.5,'#ffe08a'); s.circle(u,v,9.5,'#fffbe0')
tower(1194,66,WALL(1194)-2)
# wall around the field, painted in blocks
for k in range(27):
    a,b=-10+k*60,-10+(k+1)*60; q=('#ff6b6b','#ffc22e','#2fd6b5','#7a55f0')[k%4]
    s.poly([(a,WALL(a)),(b,WALL(b)),(b,WALL(b)+25),(a,WALL(a)+25)],mix(q,'#3a1a9c',.14)); s.poly([(a,WALL(a)),(b,WALL(b)),(b,WALL(b)+5),(a,WALL(a)+5)],lighten(q,.35))

# ================================================================== the field
def field(full=True):
    G1,G2=('#14a07c','#1bb189')
    if full:
        X=[-10+1620*k/28 for k in range(29)]; s.path(pd([(x,WALL(x)+25) for x in X]+[(1610,1004),(-10,1004)],'Z'),'#5a33c9'); s.path(pd([(x,WALL(x)+25) for x in X]+[(x,WALL(x)+33) for x in X[::-1]],'Z'),'#2f1590')
    a,b=FAR,NEAR
    s.poly([P(-2600,a)[:2],P(2600,a)[:2],P(2600,b)[:2],P(-2600,b)[:2]],G1)
    for k in range(-14,14):
        if k%2==0: x0,x1=k*170+40,(k+1)*170+40; s.poly([P(x0,a)[:2],P(x1,a)[:2],P(x1,b)[:2],P(x0,b)[:2]],G2)
    for k in range(-13,14): x=k*170+40; u,v=P(x,a),P(x,b); w0,w1=3.2*u[2],3.2*v[2]; s.poly([(u[0]-w0,u[1]),(u[0]+w0,u[1]),(v[0]+w1,v[1]),(v[0]-w1,v[1])],'#e9fff4',opacity=.85)
    d=''
    for k in range(-52,54):                                  # hash marks
        for z in (150,-170):
            x=k*42.5+40
            if k%4: u,v=P(x,z+11),P(x,z-11); d+=f'M{f1(u[0])} {f1(u[1])}L{f1(v[0])} {f1(v[1])}'
    s.path(d,stroke='#e9fff4',sw=4,opacity=.7,cap='butt')
    for z,w in ((a,9),(b,15)): y=P(0,z)[1]; s.rect(-10,y-w/2,1620,w,'#f4fffa')

# ================================================================== the flu protein: a parade float made of balloons
s.defs.append('<g id="wb2-bal"><circle r="1.075" fill="#2a0f6b"/><circle r="1" fill="currentColor"/><path d="M.62 -.785A1 1 0 0 1 -.56 .828A1.3 1.3 0 0 0 .62 -.785Z" fill="#1b0f3b" opacity=".26"/><ellipse cx="-.4" cy="-.42" rx=".27" ry=".15" transform="rotate(-42 -.4 -.42)" fill="#fff" opacity=".72"/></g>')
def balloons(lumps,cols,seed,lo=.27,hi=.34):
    """lumps: (x, y, radius, depth, how many). Every balloon sits on the skin of a lump; colour follows the light"""
    S=random.Random(seed); L=[]
    for (cx,cy,r,z,n) in lumps:
        for i in range(n):
            u=1-(i+.5)/n*1.22; a=i*2.39996+S.random(); q=math.sqrt(max(0,1-u*u)); x,y=q*cos(a),q*sin(a)
            lit=max(0,min(1,.5+.5*(-x*.55-y*.75+u*.35))); rr=r*S.uniform(lo,hi); L.append((z+u*r,cx+x*r*.84,cy+y*r*.84,rr,mix(mix(cols[0],cols[1],lit),cols[2],max(0,lit-.62)*1.5)))
    for z,x,y,r,q in sorted(L): s.raw(f'<use href="#wb2-bal" transform="translate({f1(x)} {f1(y)}) scale({f1(r)})" color="{mix(q,cols[1],S.random()*.25)}"/>')
def group(name,fn):
    n=len(s.out); fn(); g=''.join(s.out[n:]); del s.out[n:]; s.defs.append(f'<g id="{name}">{g}</g>'); return f'<use href="#{name}"/>'
EX_,EZ,ERX,ERZ=585,14,325,205                                   # footprint of the platform on the field, measured from the patch
def rimpt(a,h=0): x,y,k=P(X0+EX_+ERX*cos(rad(a)),Z0+EZ+ERZ*sin(rad(a))); return x,y-h*k
def platform():
    A=[rimpt(a) for a in range(180,361,4)]; T=[rimpt(a,92) for a in range(180,361,4)]; B=[rimpt(a,92) for a in range(0,181,4)]
    s.poly([(x+26,y+16) for x,y in A]+[(1640,560),(1000,520)],NIGHT,opacity=.30)
    s.poly(A+T[::-1],'#ff5f7e'); n=len(A)
    for i in range(0,n-1):
        if i%2: s.poly([A[i],A[i+1],T[i+1],T[i]],'#dd3f6c')
    s.poly(T+B,'#6a35cf'); G=[rimpt(a,12) for a in range(180,361,4)]; s.poly(A+G[::-1],'#ffc22e')
    d=pd(T)
    for i in range(0,n-1,2):                                   # swags of gold cloth
        a,b=T[i],T[min(n-1,i+2)]; s.path(f'M{f1(a[0])} {f1(a[1])}Q{f1((a[0]+b[0])/2)} {f1((a[1]+b[1])/2+44)} {f1(b[0])} {f1(b[1])}Z','#ffc22e' if (i//2)%2 else '#2fd6b5')
    s.path(d,stroke='#fff0c2',sw=9)
    for i in range(0,n,2): s.circle(*T[i],5.5,'#ffffff')
def cluster():
    balloons([(1540,268,150,0,44),(1330,262,138,10,44),(1168,330,104,20,34),(1640,400,140,30,34),(1440,400,150,60,52),(1244,424,112,70,42),(1096,436,80,76,30),(1006,462,56,84,20)],('#5f22b8','#a548e8','#f39cf2'),21,.21,.33)
def patch():
    balloons([(KX+26,KY-100,54,0,20),(KX,KY-54,54,30,26)],('#d9580f','#ff9a1f','#ffe07a'),8,.28,.38)
FLOAT=group('wb2-float',lambda:(platform(),cluster())); PATCH=group('wb2-patch',patch)

# ================================================================== the show on the field
def ribbon(F):
    """side by side, the spots of light become one line on the grass"""
    N_=[]
    for i in range(len(F)): a,b=F[max(0,i-1)],F[min(len(F)-1,i+1)]; L=math.hypot(b[0]-a[0],b[1]-a[1]); N_.append((-(b[1]-a[1])/L,(b[0]-a[0])/L))
    def edge(w,i,sd): return P(X0+F[i][0]+N_[i][0]*w*sd,Z0+F[i][1]+N_[i][1]*w*sd)[:2]
    def cap(w,i,sg): a0=math.atan2(N_[i][1],N_[i][0]); return [P(X0+F[i][0]+w*cos(a0+sg*q*math.pi/8),Z0+F[i][1]+w*sin(a0+sg*q*math.pi/8))[:2] for q in range(9)]
    n=len(F); 
    for w,q,op in ((37,'#e4ffd9',.34),(27,None,1)):
        if q: s.poly([edge(w,i,1) for i in range(n)]+cap(w,n-1,-1)+[edge(w,i,-1) for i in range(n-1,-1,-1)]+cap(w,0,1)[::-1],q,opacity=op); continue
        s.poly(cap(w,0,1),hue(0)); s.poly(cap(w,n-1,-1),hue(1))
        for i in range(n-1): e=min(n-1,i+2); s.poly([edge(w,i,1),edge(w,i+1,1),edge(w,e,1),edge(w,e,-1),edge(w,i+1,-1),edge(w,i,-1)],hue((i+.5)/(n-1)))
def show(pts,views,link=0,size=PS,whole=False):
    Q=[P(X0+x,Z0+z) for x,z in pts]
    s.raw(FLOAT)
    s.ellipse(KX+8,KY+2,84,30,NIGHT,opacity=.34)
    near=lambda i: math.hypot(pts[i][0]-pts[i+1][0],pts[i][1]-pts[i+1][1])<link
    if whole: ribbon(FINE)
    else:                                                      # each player stands on a spot of light
        for ww,op in ((50,.30),(35,1)):
            for i,(x,y,k) in enumerate(Q): s.ellipse(x,y+1,ww*.86*k,ww*.50*k,hue(i/(NP-1)) if op==1 else '#ffffff',opacity=None if op==1 else op)
        for i in range(NP-1):
            (x,y,k),(u,v,_)=Q[i],Q[i+1]
            if near(i): m=((x+u)/2,(y+v)/2+1); s.line(x,y+1,*m,hue(i/(NP-1)),f1(27*k)); s.line(*m,u,v+1,hue((i+1)/(NP-1)),f1(27*k))
    todo=[(y,0,i) for i,(x,y,k) in enumerate(Q)]+[(KY+3,1,-1)]
    for i in range(NP-1):
        if near(i):
            deep=abs(Q[i][0]-Q[i+1][0])<30*Q[i][2]; m=max(Q[i][1],Q[i+1][1])
            if deep: todo.append((m-.1,2,i)); todo.append((m+.5,3,i)) if Q[i+1][1]>Q[i][1] else None
            else: todo.append((m+.5,4,i))
    for y_,what,i in sorted(todo):
        if what==1: s.raw(PATCH); continue
        x,y,k=Q[i]; k*=size; col=hue(i/(NP-1))
        if what==0: s.ellipse(x+5*k,y+1,21*k,7*k,NIGHT,opacity=.34); player(x,y,k,views[i],col,i); continue
        u,v,m=Q[i+1]; m*=size; g=1 if u>x else -1; f=min(1,abs(u-x)/40)
        if what in (2,3): a=(x+8*g*k*f+(9*k if u>=x else -9*k)*(1-f),y-58*k); b=(u+(13*m if u>=x else -13*m)*(1-f)-9*g*m*f,v-62*m)
        else: a=(x+7*g*k*f,y-58*k); b=(u-9*g*m*f,v-60*m)
        if what in (2,4): s.line(*a,*b,darken(col,.18),9*k)
        if what in (2,3,4): s.circle(*b,6.2*m,'#ffffff')
FINAL=[heading(SHAPE,i) for i in range(NP)]
def grip():
    """the players next to the patch lay a hand on it"""
    for i,(a,b) in enumerate(SHAPE):
        if math.hypot(a,b)<121:
            x,y,k=P(X0+a,Z0+b); k*=PS; g=1 if a<0 else -1; hx=KX-g*(50-10*(b<0)); hy=y-(70 if b>20 else 78)*k; s.line(x+g*9*k,y-59*k,hx,hy,darken(hue(i/(NP-1)),.10),9.5*k); s.circle(hx,hy,7.4*k,'#ffffff'); s.path(f'M{f1(hx-2.6*k)} {f1(hy+6.8*k)}a{f1(7.4*k)} {f1(7.4*k)} 0 0 0 {f1(9.6*k)} {f1(-6*k)}',stroke='#cfc4f2',sw=2.4*k)

# ================================================================== the big screens: a replay with the same players
HF=.80; HALF=[(a*(1-HF)+x*HF+RR.uniform(-13,13),b*(1-HF)+z*HF+RR.uniform(-13,13)) for (a,b),(x,z) in zip(START,SHAPE)]
HV=[FINAL[i] if RR.random()<.72 else FACE[i] for i in range(NP)]
FIELD=group('wb2-field',lambda:field(False))
def screen(x,y,w,h,pts,views,link,cap):
    k=w/800; s.rect(x-9,y-9,w+18,h+18,'#8f63f0',r=12); s.rect(x-5,y-5,w+10,h+10,'#120545',r=9)
    cp=s.clip(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/>'); s.raw(f'<g clip-path="{cp}">'); s.raw(f'<g transform="translate({f1(x-452*k)} {f1(y-343*k)}) scale({k:.4f})">')
    s.raw(FIELD); s.ellipse(858,622,560,292,soft('#d8ffc4',.5,.62)); show(pts,views,link,PS*1.12); s.raw('</g>')
    s.poly([(x,y),(x+w*.30,y),(x+w*.12,y+h),(x,y+h)],'#ffffff',opacity=.10); s.raw('</g>'); s.label(x+w/2,y+h+29,cap,size=36,weight=700,color='#ffffff')
S1,S2,SY,SW,SH=400,764,32,330,200
for x in (470,990): s.rect(x,250,30,62,'#1d0d63'); s.rect(x,250,10,62,'#5a41d6')
s.rect(S1-26+8,SY-24+12,S2-S1+SW+52,SH+82,NIGHT,r=24,opacity=.4); s.rect(S1-26,SY-24,S2-S1+SW+52,SH+82,'#2a1483',r=24); s.rect(S1-26,SY-24,S2-S1+SW+52,SH+74,'#3f22b4',r=24)
for q in range(18): s.circle(S1-10+q*42.1,SY-16,4.6,'#ffe08a' if q%2 else '#ffffff')
screen(S1,SY,SW,SH,START,FACE,0,'Step 1: scramble'); screen(S2,SY,SW,SH,HALF,HV,76,'Halfway')
s.poly([(S2-27,SY+SH/2-17),(S2-27,SY+SH/2+17),(S2-8,SY+SH/2)],'#ffc22e')

# ================================================================== the show itself
field()
s.ellipse(858,622,560,292,soft('#d8ffc4',.62,.62))
def prints(i,a0,b0,n=8,bend=0,upto=.86):
    (a,b)=SHAPE[i]; dx,dz=a-a0,b-b0; q=mix(hue(i/(NP-1)),'#ffffff',.60)
    for j in range(n):
        f=upto*j/(n-1); X=a0+dx*f-dz*bend*4*f*(1-f); Z=b0+dz*f+dx*bend*4*f*(1-f); f2=f+.02; X2=a0+dx*f2-dz*bend*4*f2*(1-f2); Z2=b0+dz*f2+dx*bend*4*f2*(1-f2)
        L=math.hypot(X2-X,Z2-Z) or 1; sd=1 if j%2 else -1; x,y,k=P(X0+X-(Z2-Z)/L*9*sd,Z0+Z+(X2-X)/L*9*sd); u,v,_=P(X0+X2-(Z2-Z)/L*9*sd,Z0+Z2+(X2-X)/L*9*sd); an=math.degrees(math.atan2(v-y,u-x))
        with s.at(x,y,k,an): s.ellipse(4,0,8.5,4.6,q,opacity=f1(.7+.3*j/n)); s.ellipse(-8,0,3.8,3.6,q,opacity=f1(.7+.3*j/n))
prints(0,*START[0],n=9,bend=.13,upto=.80); prints(16,*START[16],n=7,bend=.12,upto=.70); prints(26,*START[26],n=5,bend=-.14,upto=.58)
show(SHAPE,FINAL,link=90,whole=True); grip()

# ================================================================== Chip, the drum major, on a tall ladder
CX,CY,CS=196,606,236; K_=CS/200; CC='#ff6b6b'
FY=CY+.825*CS                       # Chip's soles
def ladder():
    a,b='#f4f0ff','#a99be0'
    s.line(118,FY+16,64,1010,b,15); s.line(282,FY+16,336,1010,b,15)
    s.line(104,FY+10,40,1010,a,17); s.line(296,FY+10,360,1010,a,17); s.line(108,FY+12,45,1010,'#d9cffc',5); s.line(300,FY+12,365,1010,'#bfb0f0',6)
    for q in (66,132): y=FY+q; w=96+q*.33; s.rect(200-w,y,2*w,13,a,r=5); s.rect(200-w,y+8,2*w,5,b,r=2)
    s.rect(78,FY-2,244,24,'#ffc22e',r=8); s.rect(78,FY+11,244,11,'#c98a12',r=5); s.rect(84,FY,232,6,'#fff0c2',r=3)
ladder()
s.line(92,FY+2,84,CY+108,'#a99be0',13); s.line(90,FY+2,82,CY+108,'#f4f0ff',7)
s.chip(CX,CY,CS,pose='stand',mood='joy',color=CC,shoes='#ffffff',shadow=False,arms=False,look=(5,1))
def shako(k):
    s.path('M-70 -92L-79 -184H79L70 -92Z','#ffffff'); s.path('M22 -92L28 -184H79L70 -92Z','#cfc4f2'); s.rect(-85,-192,170,20,'#ffc22e',r=7); s.rect(20,-192,65,20,'#c98a12',r=7); s.rect(-76,-112,152,20,'#ffc22e',r=5); s.rect(20,-112,56,20,'#c98a12',r=5)
    s.path('M-78 -96Q0 -70 78 -96L86 -84Q0 -48 -86 -84Z',INK); s.path('M-60 -84Q-20 -70 20 -70',stroke='#5a45b0',sw=5)
    for sx in (-1,1): s.path(f'M{sx*70} -170Q{sx*34} -112 0 -140',stroke='#ffc22e',sw=7)
    s.circle(0,-140,21,'#c98a12'); s.circle(-1,-142,18,'#ffd75e'); spark(-1,-142,13,'#ffffff')
    s.path('M-8 -188C-52 -206 -44 -270 2 -290C44 -270 50 -208 10 -188Z','#ffffff'); s.path('M2 -290C44 -270 50 -208 10 -188H2C24 -214 24 -256 2 -290Z','#cfc4f2'); s.path('M-22 -206C-32 -230 -24 -252 -10 -266',stroke='#efe9ff',sw=6)
with s.at(CX,CY,K_): shako(1)
sL,sR=(CX-104,CY+22),(CX+104,CY+22); hL,hR=(82,CY+102),(388,CY+30)
s.arm(*sL,CX-176,CY+62,*hL,CS,color=CC); s.glove(*hL,CS)
bx,by=497,CY-44; ux,uy=(bx-hR[0]),(by-hR[1]); L=math.hypot(ux,uy); ux/=L; uy/=L
s.arm(*sR,CX+158,CY+92,*hR,CS,color=CC)
s.line(hR[0]-ux*56,hR[1]-uy*56,bx,by,'#8a4b12',15); s.line(hR[0]-ux*56-1,hR[1]-uy*56-2,bx-1,by-2,'#ffe08a',8); s.circle(bx,by,19,'#c98a12'); s.circle(bx-1,by-2,16,'#ffcf4a'); s.circle(bx-6,by-8,5,'#fff6d9'); s.circle(hR[0]-ux*56,hR[1]-uy*56,9,'#ffcf4a')
s.glove(*hR,CS)
with s.at(CX,CY,K_):                                     # gold shoulder boards
    for sx in (-1,1):
        s.path(f'M{sx*76} 4H{sx*124}V22'+''.join(f'q{-sx*4} 7 {-sx*8} 0' for _ in range(6))+'Z','#e39a0c')
        for q in range(1,6): s.line(sx*(124-q*8),8,sx*(124-q*8),20,'#a86a08',2.6)
        s.path(f'M{sx*72} 8V-6Q{sx*72} -17 {sx*86} -17H{sx*114}Q{sx*128} -17 {sx*128} -5V8Z','#ffcf4a'); s.path(f'M{sx*72} 2H{sx*128}V8H{sx*72}Z','#c98a12'); s.path(f'M{sx*82} -9H{sx*106}',stroke='#fff3c4',sw=5)

# the finished shape, pictured by Chip
BX,BY=190,136
def bubble(dx,dy,q,op=None):
    s.raw(f'<g transform="translate({dx} {dy})"'+(f' opacity="{op}"' if op else '')+'>')
    for x,y,rx,ry in ((BX,BY,150,92),(BX-92,BY+18,70,66),(BX+96,BY+14,72,68),(BX-50,BY-48,78,58),(BX+48,BY-50,82,60),(BX+10,BY+56,104,52)): s.ellipse(x,y,rx,ry,q)
    s.circle(BX+104,BY+118,16,q); s.circle(BX+112,BY+156,11,q); s.circle(BX+104,BY+186,7.5,q); s.raw('</g>')
bubble(6,9,NIGHT,.3); bubble(0,0,'#ffffff')
def mini():
    k=.40; mx,my=BX+10,BY+2; Q=[(mx+x*k,my-z*k*.62) for x,z in FINE]
    for x,y,r,q in ((74,-36,24,'#8d38d8'),(100,-22,24,'#7a2fc8'),(48,-46,17,'#b95cf0'),(92,-58,26,'#b95cf0')): s.circle(mx+x,my+y,r+2.5,INK); s.circle(mx+x,my+y,r,q); s.circle(mx+x-r*.35,my+y-r*.38,r*.2,'#ffffff',opacity=.7)
    s.circle(mx,my-18,26.5,INK); s.circle(mx,my-18,23.5,'#ff9a1f'); s.circle(mx-8,my-26,5,'#fff0c2')
    s.path(pd(Q),stroke=INK,sw=19); n=len(Q)
    for i in range(0,n-1,3): s.path(pd(Q[i:i+4]),stroke=hue((i+1.5)/(n-1)),sw=13)
mini()


# ================================================================== the front row of the near stand, seen from behind
def warm(q,k=.24): return mix(q,'#8a2336',k)
def inside(shape,*draw):
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d,q,o in draw: s.path(d,q,opacity=o)
    s.raw('</g>')
def fan(x,y,k,top,skin,hair,style='short',item=None,band='#ffc22e',flip=False,stripe=None):
    """x,y = base of the neck"""
    td,tl,hd,hl,sd=darken(top,.26),lighten(top,.42),darken(hair,.34),lighten(hair,.36),warm(skin,.24)
    with s.at(x,y,k,0,flip):
        def arm(sx,ex,ey,hx,hy,w=30): s.path(f'M{sx} 44Q{ex} {ey} {hx} {hy}',stroke=top if sx<0 else td,sw=w); s.circle(hx,hy,13,skin if sx<0 else sd)
        if item=='stick':                                       # two glowing cheer sticks
            for sx,hx,hy,a,q in ((-56,-84,-62,-16,'#ff7ab8'),(56,86,-58,20,'#7ff3ff')):
                arm(sx,sx*1.75,4,hx,hy); ex,ey=hx+sin(rad(a))*92,hy-cos(rad(a))*92; s.line(hx,hy,ex,ey,q,34,opacity=.28); s.line(hx-sin(rad(a))*16,hy+cos(rad(a))*16,ex,ey,mix(q,'#ffffff',.25),17); s.line(hx,hy-6,ex-3,ey+3,'#ffffff',5); s.circle(hx,hy,13,skin if sx<0 else sd)
        if item=='wave':
            arm(56,98,8,84,-60)
            with s.at(84,-66,1,8):
                for q,l in ((-24,27),(-8,33),(8,32),(23,25)): e=rad(q); s.line(q*.5,-8,q*.5+sin(e)*l,-8-cos(e)*l,sd,9.5)
                s.line(-8,6,-25,-8,sd,10); s.rect(-15,-14,30,32,sd,r=11)
        if item=='pom':
            for sx,hx,hy,q in ((-56,-92,-74,'#ff5f9a'),(56,92,-74,'#2fd6b5')):
                arm(sx,sx*1.8,0,hx,hy)
                for a in range(16): an=a*math.pi/8; s.path(f'M{hx} {hy-10}Q{f1(hx+26*cos(an)-6)} {f1(hy-10+26*sin(an)-10)} {f1(hx+42*cos(an))} {f1(hy-10+42*sin(an))}',stroke=q if a%2 else lighten(q,.4),sw=9)
                s.circle(hx,hy-10,13,darken(q,.12))
        if item=='phone':
            arm(-56,-84,-10,-46,-92,26); arm(56,84,-10,46,-92,26); s.rect(-52,-128,104,64,INK,r=10); s.rect(-46,-122,92,52,'#1bb189',r=5)
            s.path('M-30 -96C-34 -116 -8 -116 -4 -100C-14 -84 -10 -78 6 -78C28 -78 30 -96 16 -100',stroke='#ffd52e',sw=7); s.circle(6,-104,8,'#ff9a1f'); s.circle(26,-110,9,'#a548e8')
        s.path('M-84 190C-88 74 -70 26 -28 12H28C70 26 88 74 84 190Z',top)
        if stripe: inside('M-84 190C-88 74 -70 26 -28 12H28C70 26 88 74 84 190Z',*[(f'M-90 {v}H90V{v+14}H-90Z',stripe,None) for v in (56,88,120)])
        inside('M-84 190C-88 74 -70 26 -28 12H28C70 26 88 74 84 190Z',('M26 0C60 50 66 130 56 200H100V0Z',td,.9)); s.path('M-74 66C-70 42 -58 28 -34 20',stroke=tl,sw=6)
        s.rect(-16,-16,32,36,sd,r=8)
        if style=='puffs':
            for sx in (-1,1): s.circle(sx*40,-62,24,hair if sx<0 else hd)
            s.path('M-52 -64a16 16 0 0 1 12 -13',stroke=hl,sw=5)
        s.circle(-37,-32,8.5,skin); s.circle(37,-32,8.5,sd); H='M-37 -36C-42 -88 42 -88 37 -36C36 -10 20 2 0 2S-36 -10 -37 -36Z'
        s.path(H,sd if style=='bald' else hair)
        if style=='bald': s.path(H,skin); inside(H,('M14 -84C34 -50 30 -10 6 4H50V-90Z',sd,.7)); s.path('M-38 -34C-38 -6 -22 2 0 2S38 -6 38 -34C30 -16 18 -12 0 -12S-30 -16 -38 -34Z',hair)
        else: inside(H,('M14 -84C34 -50 30 -10 6 4H50V-90Z',hd,None)); s.path('M-27 -50a30 30 0 0 1 15 -21',stroke=hl,sw=6)
        if style=='long': s.path('M-38 -40C-46 0 -44 30 -36 46C-14 54 14 54 36 46C44 30 46 0 38 -40Z',hair); s.path('M38 -40C46 0 44 30 36 46C26 50 16 51 8 51C24 20 28 -20 24 -52Z',hd); s.path('M-30 -42C-36 -10 -34 14 -30 32',stroke=hl,sw=5)
        if style=='pony': s.path('M-13 -52C-20 -10 -18 30 2 52C20 26 22 -16 13 -52Z',hd); s.path('M-13 -52C-20 -10 -18 30 2 52C6 20 4 -20 2 -52Z',hair); s.rect(-13,-58,26,12,band,r=5)
        if style=='bun': s.circle(0,-82,18,hair); s.path('M7 -98a18 18 0 0 1 -4 34',stroke=hd,sw=6); s.rect(-13,-70,26,7,band,r=3)
        if style=='cap': C='M-40 -34C-46 -92 46 -92 40 -34Q0 -44 -40 -34Z'; s.path(C,band); inside(C,('M14 -90C34 -60 34 -40 26 -30H50V-90Z',darken(band,.25),None)); s.path('M-14 -38C-14 -56 14 -56 14 -38Z',hair); s.path('M-28 -52a30 30 0 0 1 16 -20',stroke=lighten(band,.5),sw=6); s.circle(0,-80,5,darken(band,.25))
        if style=='beanie': C='M-41 -36C-46 -96 46 -96 41 -36Z'; s.path(C,band); inside(C,('M14 -94C34 -64 34 -44 28 -30H50V-94Z',darken(band,.25),None)); s.rect(-45,-46,90,20,lighten(band,.4),r=9); s.circle(0,-90,13,'#ffffff'); s.path('M-29 -56a32 32 0 0 1 14 -20',stroke=lighten(band,.5),sw=6)
        if style=='curly':
            for a in range(9): an=math.pi*(1+a/8); s.circle(36*cos(an),-44+34*sin(an),16,hair if a<6 else hd)
            s.path('M-38 -56a30 30 0 0 1 14 -18M-14 -76a24 24 0 0 1 14 -6',stroke=hl,sw=6)
s.rect(-10,900,1620,12,'#8f63f0'); s.rect(-10,900,1620,4,'#d3bcff')
for x in range(380,1620,122): s.rect(x,908,9,40,'#6a45d0')
s.rect(-10,936,1620,70,'#5a35cf')
ladder()
Fk=[(424,952,.92,'#2fb8d6','#c68642','#2a1230','bun',None,'#ff6b9a',False,None),(664,968,.88,'#ff8a4a','#5c3a26','#1a0f1f','puffs',None,'#ffc22e',False,None),(905,972,.86,'#8f63f0','#f1c19b','#e8a13a','pony',None,'#ffc22e',False,None),(1124,968,.88,'#ffc22e','#8d5a3b','#2a1230','curly',None,'#ffc22e',False,None),(1390,946,.92,'#2fd6b5','#e0a47c','#5a2a1e','long','pom','#ffc22e',False,None),
    (546,980,.98,'#ff5f8a','#f1c19b','#c2602f','cap','phone','#5b7bff',False,None),(785,992,.96,'#5b7bff','#e0a47c','#a9a6ba','bald',None,'#ffc22e',False,None),(1022,990,.98,'#ff6b6b','#c68642','#2a1230','beanie',None,'#2fd6b5',False,None),(1262,976,1.0,'#ff5f8a','#5c3a26','#1a0f1f','short','wave','#ffc22e',True,'#ffd75e'),(1546,970,1.0,'#7a55f0','#f1c19b','#5a2a1e','cap',None,'#ffc22e',False,'#ffd75e')]
for a in Fk: x,y,k,top,skin,hair,st,it,bd,fl,sp=a; fan(x,y,k,mix(top,'#3a1a9c',.12),skin,hair,st,it,bd,fl,sp)

# ================================================================== words
s.tag(880,846,'Step 200: new protein',fill='#ffc22e',size=41,color=INK)
s.tag(712,345,'Grip here',fill='#ffffff',size=36,color=INK); s.arrow(800,353,846,404,color='#ffffff',sw=10,curve=16,head=25)
w=text_w('Flu protein',46,800)+64; s.rect(1412-w/2+5,574+9,w,66,NIGHT,r=14,opacity=.35); s.rect(1412-w/2,574,w,66,'#c98a12',r=14); s.rect(1412-w/2,574,w,61,'#ffcf4a',r=14); s.rect(1412-w/2+7,581,w-14,47,'#fff6e0',r=9); s.label(1412,604,'Flu protein',size=46,weight=800,color=INK)
s.save('/home/user/sky-book/art/washington-baker-2.svg')
