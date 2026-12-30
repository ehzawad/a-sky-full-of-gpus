import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import numpy as np

s=Scene('primer-rl','spring',title='Learning by treats',
  desc='A garden hedge maze seen from above. A violet robot puppy bounds along a golden path covered in paw prints that leads to Chip, who holds up a big bone. Two side paths with only a few paw prints end at a duck puddle and at a hedge, both with signs that say Try again. A path marked with a question mark has no paw prints yet.')
c=s.c; R=random.Random(11)
VIO='#6a48e8'; WOOD='#f2b468'

# =================================================================== the tilted garden plane
CX,YH,HC,F=800,-700,1700,1700            # vanishing point, camera height, focal length
HEDGE=86                                 # hedge height in ground units
def P(X,Z,h=0): k=F/Z; return CX+X*k, YH+(HC-h)*k
def K(y): return (y-YH)/HC               # size of things standing at screen height y
def U(x,y): k=K(y); return (x-CX)/k, F/k # screen point -> ground coordinates

# =================================================================== lanes on a rounded grid (row, column)
C,W,Z0=330,226,1800
def N(r,q): return (q*C, Z0+r*C)
def lane(*nodes,step=22):
    """grid nodes -> smooth centre line with round corners"""
    P_=[N(*n) for n in nodes]; out=[P_[0]]
    for i in range(1,len(P_)-1):
        a,b,d=map(np.array,(P_[i-1],P_[i],P_[i+1])); la,ld=np.linalg.norm(a-b),np.linalg.norm(d-b); u=(a-b)/la; v=(d-b)/ld; r=min(C/2,la/2,ld/2)
        for t in np.linspace(0,1,9): out.append(tuple((1-t)**2*(b+u*r)+2*t*(1-t)*b+t*t*(b+v*r)))
    out.append(P_[-1]); res=[out[0]]
    for a,b in zip(out,out[1:]):
        L=math.dist(a,b); n=max(1,int(L/step))
        if L>1e-6: res+=[(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(1,n+1)]
    return res
GOAL,PUD=N(1.79,1.95),N(1.9,-2.1)
GOOD=lane((0,-4.5),(0,1),(1,1),(1,0),(1.97,0),(1.97,1.6)); WET=lane((0,-2.6),(0,-2),(1,-2),(1.9,-2)); DEAD=lane((0,.4),(0,2.03))
DECOY=[lane((0,-1),(1,-1),(2,-1),(3,-1),(3,-7)),lane((3,0),(3,3.3),(1,3.3),(1,2.85)),lane((1,-3),(1,-6)),lane((1,-3),(2,-3.35),(2,-6))]
CLEAR=[(GOAL,226),(PUD,200)]

G=9; gx=np.arange(-1750,1760,G); gz=np.arange(1450,3210,G); XX,ZZ=np.meshgrid(gx,gz)
def dist(line):
    d=np.full(XX.shape,1e9)
    for (x0,z0),(x1,z1) in zip(line,line[1:]):
        vx,vz=x1-x0,z1-z0; t=np.clip(((XX-x0)*vx+(ZZ-z0)*vz)/(vx*vx+vz*vz),0,1); d=np.minimum(d,np.hypot(XX-x0-t*vx,ZZ-z0-t*vz))
    return d
def smin(a,b,k=70): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)      # union with soft corners
def disc(p,r): return np.hypot(XX-p[0],ZZ-p[1])-r
good=smin(dist(GOOD)-W/2,disc(*CLEAR[0])); lanes=smin(good,smin(smin(dist(WET)-W/2,disc(*CLEAR[1])),dist(DEAD)-W/2))
for L in DECOY: lanes=smin(lanes,dist(L)-W/2)
hedge=np.maximum(-lanes,ZZ-N(3.62,0)[1])  # negative inside a hedge
def at(f,X,Z): i,j=int(round((X-gx[0])/G)),int(round((Z-gz[0])/G)); return f[j,i] if 0<=j<f.shape[0] and 0<=i<f.shape[1] else 99

def contours(f):
    """closed outlines of f<0 (marching squares); the inside is always on the same hand"""
    f=np.pad(f,1,constant_values=50.); f=np.where(np.abs(f)<1e-6,1e-6,f); nxt={}; ins=f<0
    def pt(j,i,e): a=f[j,i]; b=f[j,i+1] if e==0 else f[j+1,i]; t=a/(a-b); return (i+t,j) if e==0 else (i,j+t)
    for j in range(f.shape[0]-1):
        a_,b_=ins[j],ins[j+1]
        for i in np.nonzero((a_[:-1]!=a_[1:])|(b_[:-1]!=b_[1:])|(a_[:-1]!=b_[:-1]))[0]:
            idx=ins[j,i]*1+ins[j,i+1]*2+ins[j+1,i+1]*4+ins[j+1,i]*8; B,Rt,T,Lf=(j,i,0),(j,i+1,1),(j+1,i,0),(j,i,1)
            for u,v in {1:[(B,Lf)],2:[(Rt,B)],3:[(Rt,Lf)],4:[(T,Rt)],5:[(B,Lf),(T,Rt)],6:[(T,B)],7:[(T,Lf)],8:[(Lf,T)],9:[(B,T)],10:[(Rt,B),(Lf,T)],11:[(Rt,T)],12:[(Lf,Rt)],13:[(B,Rt)],14:[(Lf,B)]}.get(int(idx),[]): nxt.setdefault(u,[]).append(v)
    loops=[]
    while nxt:
        k0=next(iter(nxt)); k=k0; L=[]
        while k in nxt:
            L.append(k); v=nxt[k].pop()
            if not nxt[k]: del nxt[k]
            k=v
            if k==k0: break
        if len(L)>8:
            p=np.array([pt(*e) for e in L])
            for _ in range(2): p=(np.roll(p,1,0)+2*p+np.roll(p,-1,0))/4
            loops.append([(gx[0]+(x-1)*G,gz[0]+(z-1)*G) for x,z in p])
    return loops
def spaced(l,step,jit=0,seed=0):
    """points along a closed outline, evenly spaced on the page"""
    r=random.Random(seed); q=[P(*p) for p in l]; q.append(q[0]); l=list(l)+[l[0]]; out=[]; need=0; acc=0
    for (a,b),(A,B) in zip(zip(q,q[1:]),zip(l,l[1:])):
        d=math.dist(a,b)
        while acc+d>=need:
            t=(need-acc)/(d or 1); out.append((A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t)); need+=step*K(a[1])*(1+r.uniform(-jit,jit))
        acc+=d
    if math.dist(P(*out[0]),P(*out[-1]))<step*.4: out.pop()
    return out
def soft(pts):
    """smooth closed curve through the middles of a coarse outline"""
    m=[((u[0]+v[0])/2,(u[1]+v[1])/2) for u,v in zip(pts,pts[1:]+pts[:1])]
    return f'M{f1(m[-1][0])} {f1(m[-1][1])}'+''.join(f'Q{f1(u[0])} {f1(u[1])} {f1(v[0])} {f1(v[1])}' for u,v in zip(pts,m))+'Z'
def puff(pts,close=True,r=.6):
    """outline made of little round bumps, like clipped leaves"""
    d=f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for a,b in zip(pts,pts[1:]+(pts[:1] if close else [])): q=f1(max(1,math.dist(a,b)*r)); d+=f'A{q} {q} 0 0 0 {f1(b[0])} {f1(b[1])}'
    return d+('Z' if close else '')
def define(d): i=s._id('u'); s.defs.append(f'<path id="{i}" d="{d}"/>'); return i
def use(i,fill,tr='',op=None): s.raw(f'<use href="#{i}" fill="{fill}"'+(f' transform="{tr}"' if tr else '')+(f' opacity="{op}"' if op else '')+'/>')
def star(x,y,r,col='#ffffff'): e=r*.26; s.path(f'M{f1(x)} {f1(y-r)}Q{f1(x+e*.5)} {f1(y-e*.5)} {f1(x+r)} {f1(y)}Q{f1(x+e*.5)} {f1(y+e*.5)} {f1(x)} {f1(y+r)}Q{f1(x-e*.5)} {f1(y+e*.5)} {f1(x-r)} {f1(y)}Q{f1(x-e*.5)} {f1(y-e*.5)} {f1(x)} {f1(y-r)}Z',col)

# =================================================================== sky and far garden
TX,TY=1000,192                            # the treat
s.sky('#1f82e4','#6cc9ff','#e2f8d0')
with s.at(TX,TY,rotate=5): s.rays(0,0,'#fff6b8',n=22,opacity=.36)
s.circle(TX,TY,186,'#fff6b8',opacity=.5)
s.cloud(738,134,200)
s.hills(176,'#a8e3b4',amp=30,n=5,seed=3,edge=False); s.hills(206,'#8ad98f',amp=16,n=7,seed=5,edge=False)
for x,h,k in ((-6,120,0),(58,96,1),(112,118,2),(170,92,0),(226,122,1),(290,100,2),(350,92,0),(408,116,2),(470,96,1),(528,122,0),(588,94,2),(664,104,1),(722,126,2),(784,96,0),(838,112,1),(1414,118,2),(1466,96,0),(1520,126,1),(1582,104,2)):
    s.tree(x,238,h,color=('#3a9d63','#4fb86b','#ff9ec4')[k],kind='pine' if k==0 else 'round')

# =================================================================== floor, golden path, shadows
s.rect(-2,225,1604,780,s.grad('#fff3d2','#ffe2a6'))
edge=good-24+9*np.sin(XX/47)+6*np.sin(XX/23+ZZ/31)                         # a trodden edge, not a ruled one
s.path(''.join(soft([P(*q) for q in l[::3]]) for l in contours(edge)),s.grad('#fff07a','#ffcf26','#ffb700'))
sh=hedge.copy()
for t in np.linspace(.2,1,5): i,j=int(round(50*t/G)),int(round(56*t/G)); sh[:-j or None,i:]=np.minimum(sh[:-j or None,i:],hedge[j:,:-i or None])
s.path(''.join(soft([P(*q) for q in l[::3]]) for l in contours(np.maximum(sh,ZZ-N(3.62,0)[1]))),'#8a3f00',opacity=.2)

for _ in range(520):                                                        # pebbles
    x,y=R.uniform(0,1600),R.uniform(240,960); X,Z=U(x,y)
    if at(lanes,X,Z)<-14 and at(edge,X,Z)>14: r=K(y)*R.uniform(2.6,5.2); s.ellipse(x,y,r*1.3,r*.8,R.choice(['#f0cf92','#e9c482','#fffbea']))

# =================================================================== paw prints: one track = one try
PAW=define('M-9.5 7C-13 -1 -6 -8 0 -8C6 -8 13 -1 9.5 7C7 13 -7 13 -9.5 7ZM-17 -5a4.6 6 -20 1 0 9 -3.6a4.6 6 -20 1 0 -9 3.6ZM8 -8.6a4.6 6 20 1 0 9 3.6a4.6 6 20 1 0 -9 -3.6ZM-9.6 -15a4.4 6.2 -6 1 0 8.8 -1a4.4 6.2 -6 1 0 -8.8 1ZM.8 -16a4.4 6.2 6 1 0 8.8 1a4.4 6.2 6 1 0 -8.8 -1Z')
def pawprint(X,Z,ang,col,size=1.5,op=None):
    x,y=P(X,Z); ux,uy=P(X+math.cos(ang),Z+math.sin(ang)); fx,fy=ux-x,uy-y; vx,vy=P(X+math.sin(ang),Z-math.cos(ang)); rx,ry=vx-x,vy-y
    use(PAW,col,f'matrix({rx*size:.2f} {ry*size:.2f} {-fx*size:.2f} {-fy*size:.2f} {f1(x)} {f1(y)})',op)
used=[]
def track(line,off,col,t0=0,t1=1,stride=62,back=False,gap=0,size=1.5,ok=lambda X,Z:True):
    p=np.array(line); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; tot=d[-1]; u=t0*tot; j=0
    while u<t1*tot:
        i=min(len(p)-2,int(np.searchsorted(d,u,side='right')-1)); v=p[i+1]-p[i]; v=v/np.linalg.norm(v); n=np.array([-v[1],v[0]]); q=p[i]+v*(u-d[i])+n*(off+(15 if j%2 else -15)+R.uniform(-4,4))
        if ok(*q) and all(math.dist(q,z)>gap for z in used):
            used.append(tuple(q)); pawprint(q[0],q[1],math.atan2(v[1],v[0])+(math.pi if back else 0)+R.uniform(-.16,.16),col,size)
        u+=stride*R.uniform(.94,1.06); j+=1
offgold=lambda X,Z:at(good,X,Z)>16
track(WET,-40,VIO,.2,.82,ok=offgold,stride=74); track(WET,42,'#2f8fe6',.2,.8,back=True,ok=offgold,stride=74)
track(DEAD,56,VIO,.4,.9,ok=offgold,stride=72); track(DEAD,-4,VIO,.4,.88,back=True,ok=offgold,stride=72)
for off,t0,col in ((-78,.0,VIO),(-28,.012,'#8b5fe0'),(22,.004,VIO),(74,.018,'#8b5fe0')): track(GOOD,off,col,t0,.985,gap=54,stride=60)
g_=np.array(GOOD)                                                           # so many tries that the prints fill the whole golden path
for _ in range(6000):
    i=R.randrange(len(g_)-1); v=g_[i+1]-g_[i]; v=v/np.linalg.norm(v); q=g_[i]+np.array([-v[1],v[0]])*R.uniform(-88,88)
    if P(*q)[1]<1010 and -20<P(*q)[0]<1620 and all(math.dist(q,z)>55 for z in used): used.append(tuple(q)); pawprint(q[0],q[1],math.atan2(v[1],v[0])+R.uniform(-.2,.2),R.choice([VIO,'#8b5fe0']))

# =================================================================== the puddle at the end of the first wrong path
def blob(X,Z,a,b,h=0,ph=0):
    pts=[]
    for k in range(26): t=2*math.pi*k/26; q=1+.10*math.sin(3*t+ph)+.06*math.sin(5*t+1+ph); pts.append(P(X+a*q*math.cos(t),Z+b*q*math.sin(t),h))
    return soft(pts)
WATER=blob(PUD[0],PUD[1]-6,140,110)
s.path(blob(*PUD,158,136),'#c98d3f',opacity=.5); s.path(blob(*PUD,148,124),'#1b6fd2'); s.path(WATER,'#3cacf7')
s.prop('duck',306,474,130,flip=True)                                      # the duck swims, so the water line goes over it
s.raw(f'<g clip-path="{s.clip(f"<path d=\"{WATER}\"/>")}">'); s.path('M150 519q18 -10 36 0t36 0t36 0t36 0t36 0t36 0t36 0t36 0t36 0V640H150Z','#3cacf7'); s.path('M150 520q18 -10 36 0t36 0t36 0t36 0t36 0t36 0t36 0t36 0t36 0',stroke='#c9ebff',sw=5)
s.path('M246 541q18 6 38 4M340 540q22 -1 38 -8M222 480q10 -6 18 -7M382 470q12 2 20 8',stroke='#c9ebff',sw=5); s.raw('</g>')

# =================================================================== hedges
hl=[spaced(l,40,.3,i) for i,l in enumerate(contours(hedge))]
strips=[]
for l in hl:
    q=[P(*p) for p in l]; lev=[[P(p[0],p[1],HEDGE*h) for p in l] for h in (1,.36,.8)]; n=len(l); run=None
    first=next((i for i in range(n) if q[(i+1)%n][0]<=q[i][0]),0)
    for i in range(first,first+n+1):
        a,b=i%n,(i+1)%n; dx,dy=q[b][0]-q[a][0],q[b][1]-q[a][1]
        if dx>.4:
            tone=round(math.atan2(dy,dx)/(math.pi/2)*5)/5                   # which way this bit of hedge faces
            if run and run[0]==tone: run[1].append(b)
            else:
                if run: strips.append(run)
                run=(tone,[a,b],q,lev)
        elif run: strips.append(run); run=None
    if run: strips.append(run)
strips.sort(key=lambda t:max(t[2][k][1] for k in t[1]))
def back(q,ix): return 'L'+'L'.join(f'{f1(q[k][0])} {f1(q[k][1])}' for k in ix[::-1])+'Z'
for tone,ix,q,(q2,q3,q4) in strips:
    lo=[q[k] for k in ix]; far=max(0,min(1,(560-max(p[1] for p in lo))/330)); col=mix(mix('#2b8f4a','#45b65a' if tone>0 else '#186238',abs(tone)),'#74d383',far*.35); d=puff(lo,False,.62)
    for dd,cc in ((d+back(q2,ix),col),(d+back(q3,ix),darken(col,.13)),('M'+'L'.join(f'{f1(q4[k][0])} {f1(q4[k][1])}' for k in ix)+back(q2,ix),mix(col,'#0c4a2c',.28))): s.path(dd,cc,cc,1.2)
    for a,b in zip(ix,ix[1:]):                                              # leaves on the clipped face
        if q[b][0]-q[a][0]<16: continue
        for _ in range(2):
            t,u=R.random(),R.uniform(.3,.72); x=q[a][0]+(q[b][0]-q[a][0])*t; y=(q[a][1]+(q[b][1]-q[a][1])*t)*(1-u)+(q2[a][1]+(q2[b][1]-q2[a][1])*t)*u; z=K(y)*R.uniform(7,11)
            s.path(f'M{f1(x-z)} {f1(y)}q{f1(z*.4)} {f1(-z*.9)} {f1(z*2)} {f1(-z*.35)}q{f1(-z*.6)} {f1(z*1.1)} {f1(-z*2)} {f1(z*.35)}Z',mix(col,'#8be36a',.36) if u>.5 else darken(col,.14))
top=define(''.join(puff([P(p[0],p[1],HEDGE) for p in l]) for l in hl))
i=s._id('c'); s.defs.append(f'<clipPath id="{i}"><use href="#{top}"/></clipPath>')
use(top,'#dcf98f'); s.raw(f'<g clip-path="url(#{i})">'); use(top,s.grad('#b4ea68','#74d24d','#52bc45'),'translate(5 8)'); s.raw('</g>')
def scatter(n,gap,ok,seed):
    r=random.Random(seed); pts=[]
    for _ in range(n):
        X,Z=U(r.uniform(-10,1610),r.uniform(225,1090))
        x,y=P(X,Z,HEDGE)
        if ok(X,Z) and all(math.hypot(x-a,y-b)>gap*K(y) for a,b in pts): pts.append((x,y))
    return pts
for x,y in scatter(5200,38,lambda X,Z:at(hedge,X,Z)<-20,2):               # leaves on top
    k=K(y)*R.uniform(.8,1.25); far=max(0,min(1,(y-230)/600))
    if -10<x<1610 and y<1010: s.raw(f'<path d="M-9 3q3 -10 18 -8q-3 11 -18 8Z" fill="{R.choice([mix("#cdf386","#8fe063",far),mix("#8fd957","#3fa944",far)])}" transform="translate({f1(x)} {f1(y)}) rotate({R.randint(-60,60)}) scale({k:.2f})"/>')
def flower(x,y,r,col,mid='#ffc51f',rot=0,n=5):
    q=r*(.44 if n==5 else .34); d=''.join(f'M{f1(x+math.cos(math.radians(360/n*a+rot))*(r-q)-q)} {f1(y+math.sin(math.radians(360/n*a+rot))*(r-q))}a{f1(q)} {f1(q)} 0 1 0 {f1(2*q)} 0a{f1(q)} {f1(q)} 0 1 0 {f1(-2*q)} 0Z' for a in range(n))
    s.raw(f'<g transform="translate({f1(r*.14)} {f1(r*.24)})">'); s.path(d,'#0f5a34',opacity=.3); s.raw('</g>'); s.path(d,col); s.circle(x,y,r*.34,mid)
dg=dist(GOOD)
BUSY=[(470,680,110),(690,650,90),(1130,955,72),(1240,690,40),(1000,330,86)] # keep blossoms off the puppy, the snail, the sign and the burst
def free(X,Z): x,y=P(X,Z,HEDGE); return at(hedge,X,Z)<-26 and at(dg,X,Z)<W/2+92 and all(math.hypot(x-a,y-b)>r for a,b,r in BUSY) and not(y>900 and not 230<x<1350)
for x,y in scatter(4200,62,free,5):                                         # the good path is in bloom
    if -10<x<1610: flower(x,y,K(y)*R.uniform(15,21),R.choice(['#ff6392','#ffffff','#ff9ec0','#ffffff']),rot=R.randint(0,71))

# =================================================================== signs at the two wrong ends
def sign(x,y,foot,text,rot=-3,w=250,h=84,size=46,nails=True):
    """wooden board on a post; x,y = middle of the board, foot = y of the ground"""
    s.ellipse(x+14,foot,34,8,NIGHT,opacity=.22); s.rect(x-11,y,22,foot-y,'#a9672f'); s.rect(x+2,y,9,foot-y,'#83491f')
    with s.at(x,y,1,rot):
        s.rect(-w/2+7,-h/2+10,w,h,NIGHT,r=14,opacity=.24); s.rect(-w/2,-h/2,w,h,'#c47d38',r=14); s.rect(-w/2,-h/2,w,h-9,WOOD,r=13); s.path(f'M{-w/2+13} {-h/2+28}V{-h/2+24}a11 11 0 0 1 11 -11H{-w*.18}',stroke='#ffdfae',sw=6)
        if nails:
            for q in (-1,1): s.circle(q*(w/2-17),-3,5.5,'#a9672f')
            s.path(f'M{w*.12} {-h/2+12}H{w/2-20}M{-w/2+26} {h/2-19}H{-w*.2}',stroke='#dc9a50',sw=4)
        s.label(0,-3,text,size=size,color='#46220a',weight=800)
sign(322,338,412,'Try again',-3); sign(1378,716,838,'Try again',3); sign(577,372,448,'?',4,w=92,h=90,size=68,nails=False)
s.prop('hedgehog',1452,862,120,shadow=True)

# =================================================================== Chip with the treat, leaning toward the puppy
CS=256; LEAN=-5; FX,FY=1246,524                                             # size, lean, where the shoes stand
def turn(x,y): a=math.radians(LEAN); return FX+x*math.cos(a)-y*math.sin(a), FY+x*math.sin(a)+y*math.cos(a)
top_=-165*CS/200; hx,hy=s.hands(0,top_,CS,'point_up',True)[0]
def bang(r,q,col,rot=0): s.poly([(TX+(r if k%2==0 else r*q)*math.cos(math.pi*k/14+rot),TY+(r if k%2==0 else r*q)*math.sin(math.pi*k/14+rot)) for k in range(28)],col)
bang(168,.74,'#ff9d00',.1); bang(146,.74,'#ffc51f',.1); bang(104,.76,'#ffee8c',.1)
s.ellipse(FX+28,FY+3,104,15,'#8a3f00',opacity=.28)
with s.at(FX,FY,rotate=LEAN):
    n0=len(s.out); s.chip(0,top_,CS,pose='point_up',mood='joy',hat='explorer',shadow=False); fig=''.join(s.out[n0:]); del s.out[n0:]
    for a,b in (('M-96 18Q-142 46 -104 74','M-96 18Q-150 -10 -160 -96'),('M96 18Q150 -10 160 -96','M96 18Q142 46 104 74'),('cx="-104" cy="74"','cx="-160" cy="-96"'),('cx="160" cy="-96"','cx="104" cy="74"'),('M-110 90.5a','M-166 -79.5a'),('M154 -79.5a','M98 90.5a')):
        assert a in fig; fig=fig.replace(a,b)                                # swap the arms instead of mirroring Chip, so the light still comes from the left
    s.raw(fig)
    BONE='<rect x="-96" y="-23" width="192" height="46"/>'+''.join(f'<circle cx="{a}" cy="{b}" r="33"/>' for a in (-98,98) for b in (-26,26))
    with s.at(hx,hy,1,-15):
        with s.at(-12,0): s.raw(f'<g fill="#bd97e3">{BONE}</g><g clip-path="{s.clip(BONE)}"><g fill="#ffffff" transform="translate(-5 -10)">{BONE}</g></g>'); s.path('M-122 -36a17 17 0 0 1 15 -11M-66 -13H-30M56 -13H70',stroke='#eadcff',sw=7)
        s.rect(-31,-33,62,64,'#a884d8',r=26)                                 # fist: four fingers over the shaft
        for q in range(4): s.rect(-29+q*14.6,-31+(2 if q in(0,3) else 0),14,57-(4 if q in(0,3) else 0),'#ffffff',r=7)
        s.path('M-28 12C-18 30 18 32 30 12C30 22 24 28 14 28H-14C-24 28 -28 22 -28 12Z','#d9cdf5')
s.speech(1476,88,'Treat!',tail=(-108,164),size=58,color='#c81e5b')
for x,y,r in ((856,54,17),(1150,56,15),(1268,64,11),(818,214,12)): star(x,y,r)

# =================================================================== banner over the far hedge
for x in (58,616): s.rect(x,30,16,212,'#a9672f'); s.rect(x+9,30,7,212,'#83491f'); s.circle(x+8,27,14,'#ffc51f'); s.circle(x+4,23,4,'#fff3c4')
def hem(x): u=(x-345)/271; return 154-u*u*30                              # lower edge of the cloth
for k in range(15): x=74+542*(k+.5)/15; s.poly([(x-17,hem(x-17)-6),(x+17,hem(x+17)-6),(x,hem(x)+25)],('#ffc51f','#7b5cf5','#ff6392','#ffffff')[k%4])
s.path('M74 44Q345 78 616 44V124Q345 184 74 124Z','#ffffff'); s.path('M74 112Q345 172 616 112V124Q345 184 74 124Z','#e4dcfa'); s.path('M74 44Q104 78 88 116L74 113ZM616 44Q586 78 602 116L616 113Z','#e4dcfa')
s.raw(f'<text x="345" y="119" font-family="{DISPLAY}" font-size="60" font-weight="800" text-anchor="middle" fill="#5a3fd6">Try, <tspan fill="#c81e5b">treat,</tspan> <tspan fill="#1266c2">repeat</tspan></text>')

# =================================================================== the learner: a robot puppy
def puppy(x,y,k=1.0,rot=0):
    """bounding to the right; x,y = middle of the body, about 400 wide and 340 tall at k=1"""
    V='#7b5cf5'; D='#5b3fd6'; FAR='#4a31b8'; L='#a996ff'; Y='#ffc51f'; PK='#ff6392'; e=NIGHT
    def limb(d,col,sw=34): s.path(d,stroke=col,sw=sw)
    def paw(px,py,a,far=False):
        w,sh,ln=('#d9d0f7','#b9abea','#7a68c8') if far else ('#ffffff','#d3c8f5','#8d7fd6')
        with s.at(px,py,1.08,a): s.path('M-27 13C-36 -10 -18 -24 6 -21C28 -18 40 -4 35 13Z',w); s.path('M-27 13C-30 5 -30 0 -28 -5C-12 6 16 8 36 3C36 7 36 10 35 13Z',sh); s.path('M11 12V0M24 11V1',stroke=ln,sw=4)
    def ball(px,py,r): s.circle(px,py,r,Y); s.path(f'M{f1(px+r*.6)} {f1(py-r*.75)}a{r} {r} 0 0 1 {f1(-r*.95)} {f1(r*1.65)}a{f1(r*1.25)} {f1(r*1.25)} 0 0 0 {f1(r*.95)} {f1(-r*1.65)}Z','#e39a0c'); s.circle(px-r*.3,py-r*.3,r*.27,'#fff3c4')
    def ear(out,inn): s.path('M4 -20C-30 -50 -80 -46 -100 -8C-110 18 -88 34 -66 24C-42 14 -26 12 -8 22C10 16 14 -4 4 -20Z',out); s.path('M-14 -16C-40 -34 -70 -30 -84 -2C-64 -6 -38 -6 -14 2C-7 -4 -7 -10 -14 -16Z',inn)
    with s.at(x,y,k,rot):
        s.path('M-104 -20C-140 -26 -168 -50 -166 -104',stroke=D,sw=18); s.path('M-108 -27C-140 -33 -163 -56 -161 -100',stroke=L,sw=5); ball(-166,-116,20)      # tail: an antenna
        limb('M-48 34Q-46 80 -84 108',FAR); paw(-100,120,22,True); limb('M76 22Q120 52 166 27',FAR,32); paw(182,20,-26,True)      # far legs
        for px,py,a in ((-84,-52,-14),(-52,-60,-6),(-20,-62,0)):                                                                   # gold pins, like Chip's
            with s.at(px,py,1,a): s.rect(-9,-18,18,30,'#f3d27a',r=5); s.rect(2,-18,7,30,'#d9a83c',r=3)
        s.path('M-112 6C-120 -40 -84 -60 -40 -58C10 -56 60 -74 96 -40C122 -14 116 40 82 56C40 72 -20 50 -62 62C-96 70 -110 40 -112 6Z',V)
        s.path('M112 -14C122 14 112 44 82 56C40 72 -20 50 -62 62C-92 68 -106 46 -111 20C-60 44 70 44 112 -14Z',D); s.path('M-97 -18C-89 -38 -68 -45 -46 -46',stroke=L,sw=8)
        for X in (-46,-11): s.rect(X,-39,28,34,'#2b2150',r=6); s.rect(X+5,-33,18,5,'#7d6fc0',r=2.5); s.rect(X+5,-23,18,4,'#51458c',r=2)      # memory blocks
        s.circle(-74,32,42,V); s.path('M-38 12A42 42 0 0 1 -108 57A50 50 0 0 0 -38 12Z',D); limb('M-92 52Q-104 86 -140 98',V); s.path('M-92 66Q-106 96 -138 109',stroke=D,sw=9); paw(-160,106,26); s.circle(-74,34,13,L); s.circle(-74,34,5,FAR)
        limb('M58 34Q92 82 141 67',V,32); s.path('M58 47Q92 95 141 79',stroke=D,sw=8); paw(158,64,-14); s.circle(56,34,13,L); s.circle(56,34,5,FAR)
        s.path('M26 -46Q46 22 126 -8',stroke=PK,sw=21); s.path('M33 -14Q60 24 122 1',stroke='#d43f70',sw=6); ball(84,24,17)       # collar and tag
        with s.at(94,-98,1,-9):
            with s.at(44,-66,.86,58): ear(FAR,'#d43f70')
            s.path('M-96 -6C-100 -66 -66 -84 0 -84C70 -84 100 -62 98 -4C96 56 64 76 2 76C-64 76 -92 54 -96 -6Z',V); s.path('M98 -14C98 54 66 76 2 76C-56 76 -84 60 -93 18C-60 68 70 62 98 -14Z',D); s.path('M-79 -34C-71 -60 -49 -69 -24 -71',stroke=L,sw=9)
            s.path('M-64 -8C-66 -52 -46 -62 8 -62C64 -62 84 -50 83 -8C82 44 60 60 8 60C-48 60 -64 42 -64 -8Z','#efeaff'); s.path('M83 -12C83 44 60 60 8 60C-36 60 -56 50 -62 22C-32 56 60 48 83 -12Z','#d3c8f5'); s.path('M-50 -26C-48 -42 -40 -48 -26 -50',stroke='#ffffff',sw=7)
            for ex,rx in ((-20,13.5),(46,12.5)): s.ellipse(ex,-19,rx,18.5,e); s.circle(ex+4,-27,5.6,'#ffffff'); s.circle(ex-4,-10,2.8,'#ffffff')
            s.path('M-38 -48Q-24 -57 -10 -50M38 -51Q50 -58 61 -49',stroke=e,sw=5); s.ellipse(-44,14,11,7.5,'#ff9fb8')
            s.path('M-2 48Q28 100 60 44Z','#7a1f4a'); s.path('M10 62C0 78 -6 100 10 107C28 112 37 88 40 62Z','#ff7f9f'); s.path('M24 66Q21 82 16 92',stroke='#e0527c',sw=4)
            s.path('M-14 31C-14 11 8 8 29 12C50 6 76 12 76 30C76 50 50 55 31 46C14 57 -14 51 -14 31Z','#ffffff'); s.path('M76 26C78 49 50 55 31 46C16 57 -8 53 -13 37C4 49 18 45 31 36C46 46 68 43 76 26Z','#e3daf9')
            s.path('M13 13C13 2 49 2 49 13C49 23 37 28 31 28C25 28 13 23 13 13Z',e); s.path('M21 10Q29 5 37 9',stroke='#8a7bbd',sw=4); s.path('M31 28V39',stroke=e,sw=4)
            for wx,wy in ((2,33),(9,41),(57,33),(63,25)): s.circle(wx,wy,2.6,'#b7a8e6')
            with s.at(-72,-42): ear(D,PK); s.circle(-2,0,10,L); s.circle(-2,0,4,FAR)
def dust(x,y,k):
    q=''.join(f'<circle cx="{a}" cy="{b}" r="{r}"/>' for a,b,r in ((0,0,24),(-34,-14,29),(-70,-4,24),(-98,6,15)))
    with s.at(x,y,k): s.raw(f'<g fill="#f0bf62">{q}</g><g clip-path="{s.clip(q)}"><g fill="#fff3d2" transform="translate(-4 -9)">{q}</g></g>')
s.ellipse(508,906,176,18,'#8a3f00',opacity=.3); dust(300,892,.86); dust(176,900,.44); puppy(498,752,1.04,-6)

# =================================================================== close to us: big flowers and a snail
def daisy(x,y,r,col,shade,rot=0,mid='#ffc51f'):
    s.raw(f'<g transform="translate({f1(x)} {f1(y)}) rotate({rot})">'); s.raw(f'<g transform="translate({f1(r*.1)} {f1(r*.16)})">'+''.join(f'<ellipse cy="{f1(-r*.62)}" rx="{f1(r*.25)}" ry="{f1(r*.42)}" transform="rotate({a*40})"/>' for a in range(9)).replace('/>',' fill="#0f5a34" opacity=".3"/>')+'</g>')
    for a in range(9): s.raw(f'<g transform="rotate({a*40})"><ellipse cy="{f1(-r*.62)}" rx="{f1(r*.25)}" ry="{f1(r*.42)}" fill="{col}"/><path d="M0 {f1(-r*.3)}V{f1(-r*.72)}" stroke="{shade}" stroke-width="{f1(r*.07)}" stroke-linecap="round"/></g>')
    s.raw('</g>'); s.circle(x,y,r*.33,'#e39a0c'); s.circle(x-r*.03,y-r*.05,r*.29,mid); s.circle(x-r*.12,y-r*.14,r*.07,'#fff3c4')
def leaf(x,y,L,a,col='#2a8c49'):
    with s.at(x,y,1,a): s.path(f'M0 0C{L*.25} {-L*.32} {L*.75} {-L*.3} {L} 0C{L*.75} {L*.22} {L*.25} {L*.24} 0 0Z',col); s.path(f'M0 0C{L*.25} {L*.24} {L*.75} {L*.22} {L} 0Z',darken(col,.2)); s.path(f'M{L*.08} 0H{L*.8}',stroke=lighten(col,.3),sw=4)
leaf(40,985,120,-38); leaf(60,1000,130,-8,'#37a552'); leaf(20,990,110,-80,'#37a552'); daisy(44,942,62,'#ff6392','#e23f75',12); daisy(140,984,44,'#ffffff','#ddd2f5',30)
leaf(1540,990,130,-150); leaf(1560,1000,120,-105,'#37a552'); leaf(1500,1004,120,-172,'#37a552'); daisy(1556,946,66,'#ffffff','#ddd2f5',5); daisy(1450,994,46,'#ff6392','#e23f75',22); daisy(1590,1000,46,'#7b5cf5','#5b3fd6',0)
s.prop('snail',1130,952,78); s.prop('butterfly',1528,474,92,rotate=14)
s.save('/home/user/sky-book/art/primer-rl.svg')
