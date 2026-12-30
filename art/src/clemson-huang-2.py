import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('clemson-huang-2','plum-night',title='Mending a 3D lighthouse as if it were a movie',desc='A lighthouse island made of soft blobs of color floats in an evening sky, with holes and smears in its tower. A wide film strip curves around it. The first and last frames are sharp real photos. In between, Chip walks along the strip with a long brush: the frames on the left are mended, the frames on the right are still smeared.')
c=s.c; INK=c.ink
R=random.Random(11)
def ln(d,col,sw,**k): return s.path(d,stroke=col,sw=sw,**k)
def fade(col,o0,o1=0,mid=.55):
    """a soft light: a gradient that fades out, no blur"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o0*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></radialGradient>'); return f'url(#{i})'
def star4(x,y,z,col,op=None):
    e=z*.3; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)

# ------------------------------------------------------------------ a small camera high up: x right, y up, z toward the reader (metres)
F,D,CH,HOR,PX=1700,18,8.66,-117.5,800
def K(z): return F/(D-z)
def P(x,y,z): k=K(z); return PX+x*k,HOR+(CH-y)*k

# ------------------------------------------------------------------ evening sky, clouds, the beams of the lamp
s.rect(-2,-2,1604,1004,s.grad('#1f0f4d','#3a1c84','#6f38b4','#c566c0','#f59acb'))
for _ in range(110):
    x,y=R.uniform(6,1594),R.uniform(6,430); z=R.uniform(3.5,9)*(1-y/700)
    if R.random()<.3: star4(x,y,z*1.2,R.choice(['#ffffff','#ffe08a','#ffc3ec']))
    else: s.circle(x,y,z*.32,R.choice(['#ffffff','#ffe9b0','#d9c3ff']))
def puffs(x,y,w,col,shade=None,seed=1):
    """a heap of round cloud balls with a flat, open bottom; x,y = middle of its base"""
    r=random.Random(seed); B=[]; n=7
    for k in range(n): u=k/(n-1)*2-1; h=(1-u*u)*.26+.09; B.append((x+u*w*.46+r.uniform(-.02,.02)*w,y-h*w*.55+r.uniform(-.015,.015)*w,w*(.105+.07*(1-u*u))*r.uniform(.9,1.15)))
    base=f'<rect x="{f1(x-w*.52)}" y="{f1(y-w*.10)}" width="{f1(w*1.04)}" height="{f1(w*.13)}" rx="{f1(w*.065)}"/>'
    if shade: s.raw(f'<g fill="{shade}">'+''.join(f'<circle cx="{f1(a)}" cy="{f1(b)}" r="{f1(q)}"/>' for a,b,q in B)+base+'</g>')
    s.raw(f'<g fill="{col}">'+''.join(f'<circle cx="{f1(a-q*.10)}" cy="{f1(b-q*.12)}" r="{f1(q*.9)}"/>' for a,b,q in B)+(base if not shade else '')+'</g>')
for a in ((170,250,430,'#46279a','#3a1f88',3),(1430,210,460,'#4c2ba2','#3e2290',4),(520,150,260,'#3f2390',None,5)): puffs(*a)
def beam(x0,y0,x1,ya,yb,o=.5):
    i=s._id('w'); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0"><stop offset="0" stop-color="#ffd9a0" stop-opacity="{o}"/><stop offset=".3" stop-color="#ff9fe0" stop-opacity="{o*.62:.2f}"/><stop offset="1" stop-color="#c98bff" stop-opacity=".16"/></linearGradient>'); s.poly([(x0,y0-9),(x1,ya),(x1,yb),(x0,y0+9)],f'url(#{i})')
for q in ((934,146,-40,150,470,.62),(934,146,1640,-70,150,.62)): beam(*q)
s.circle(934,300,520,fade('#ff9be0',.42)); s.circle(934,146,150,fade('#ff9ad8',.7))
for a in ((70,610,420,'#a85ac8','#8f47b6',7),(1560,600,430,'#b061cc','#9549ba',8),(470,640,330,'#b867cc','#9b4fbc',9),(1290,690,360,'#c574cf','#a95cc2',10)): puffs(*a)

# ------------------------------------------------------------------ the 3D scene: an island made only of round blobs of color
GR={}
def ball(col):
    """a glossy blob fill, light from the top left; similar colors share one gradient"""
    q=tuple(min(255,round(int(col[j:j+2],16)/16)*16) for j in(1,3,5))
    if q not in GR: k='#%02x%02x%02x'%q; GR[q]=f'chb{len(GR)}'; s.defs.append(f'<radialGradient id="{GR[q]}" fx=".34" fy=".28"><stop offset="0" stop-color="{lighten(k,.42)}"/><stop offset=".55" stop-color="{k}"/><stop offset="1" stop-color="{darken(k,.16)}"/></radialGradient>')
    return GR[q]
def blob(x,y,rx,ry,col,rot=0):
    s.raw(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#{ball(col)})"'+(f' transform="rotate({rot:.0f} {x:.0f} {y:.0f})"' if abs(rot)>1 else '')+'/>')
IX,IY=1.42,2.2                                                          # where the island floats
def W2(x,y,z): return P(IX+x,IY+y,z)
def flat(x,y,z,r,col,j=.3):
    """a blob lying on level ground"""
    k=K(z); a,b=W2(x,y,z); blob(a,b,r*k*R.uniform(.9,1.25),r*k*.46*R.uniform(.9,1.2),col,R.uniform(-8,8))
def hexes(rad,d,j=.28):
    """points spread evenly over a disc, back to front"""
    n=int(rad/d)+2; out=[]
    for a in range(-n,n+1):
        for b in range(-n,n+1):
            x,z=(b+(.5 if a%2 else 0))*d+R.uniform(-j,j)*d,a*d*.87+R.uniform(-j,j)*d
            if math.hypot(x,z)<rad: out.append((x,z))
    return sorted(out,key=lambda q:q[1])
def shade(col,lit,warm='#fff3d0',cold='#4a1f8e'): return mix(col,warm,min(.45,(lit-.5)*.7)) if lit>.5 else mix(col,cold,min(.62,(.5-lit)*.85))
def island():
    SEA=['#19b7cf','#2fd0d8','#1f93d9','#5fe3e0','#2a78dc','#19b7cf']
    for k in range(230):                                               # the edge of the sea crumbles into loose blobs
        q=math.radians(R.uniform(4,176)); y=-.62-abs(R.gauss(0,.52)); r=2.86-(-.62-y)*R.uniform(.1,.75); x,z=r*math.cos(q),r*math.sin(q); a,b=W2(x,y,z); u=min(1,(-.62-y)/1.3); w=R.uniform(.09,.17)*(1-u*.45)*K(z)
        blob(a,b,w,w*.9,mix(R.choice(['#1f7fd0','#2a5fd0','#19a0cf']),'#6a35c8',u))
    for x,z in hexes(2.92,.33): flat(x,-.6,z,.235,shade(R.choice(SEA),.58-.10*x-.03*z))
    for k in range(64): q=2*math.pi*k/64; r=2.27+R.uniform(-.05,.07); flat(r*math.cos(q),-.56,r*math.sin(q),.125,'#eafcff')
    ROCK=['#9a88c8','#7a68ac','#b3a2dc','#6a589e']
    for y in (-.46,-.32,-.18,-.05):
        for k in range(30): q=math.radians(-8+196*(k+R.uniform(-.3,.3))/29); r=2.10-(y+.46)*.12; x,z=r*math.cos(q),r*math.sin(q); a,b=W2(x,y,z); w=.145*K(z); blob(a,b,w*max(.6,abs(math.sin(q)))*R.uniform(.9,1.2),w*.82,shade(R.choice(ROCK),.62-.42*math.cos(q)),R.uniform(-25,25))
    for x,z in hexes(2.06,.27): flat(x,0,z,.20,shade(R.choice(['#4fc56a','#6fd97a','#3fae63','#8be384']),.60-.13*x))
def pine(x,z,h):
    a,b=W2(x,0,z); k=K(z)*h; s.ellipse(a+8,b,.30*k,.07*k,'#2b8a5c')
    for j in range(3): blob(a,b-.05*k-j*.07*k,.05*k,.05*k,'#8a4f3a')
    for y,r in ((.24,.30),(.36,.27),(.48,.23),(.60,.185),(.72,.14),(.84,.09),(.94,.05)):
        n=max(1,int(r/.075))
        for m in sorted(range(-n,n+1),key=lambda m:-abs(m)): u=m/n; blob(a+u*r*k*.86,b-y*k+abs(u)*.05*k,.088*k,.075*k,shade(R.choice(['#2fb070','#27a066','#3fc080']),.62-.45*u))
R0,R1,HH=.88,.60,3.36
HOLES=((14,1.74,33,.58),(-40,2.78,20,.27),(80,2.62,27,.40),(-62,.62,17,.2),(44,.42,14,.17))
def gone(ph,y,grow=0): return any(((ph-a)/(b+grow*9))**2+((y-e)/(f+grow*.1))**2<1 for a,e,b,f in HOLES)
def tower():
    P_=[]
    for j in range(25):
        y=HH*(j+.5)/25; r=R0+(R1-R0)*y/HH; n=round(math.pi*r/.158)
        for k in range(n+1):
            ph=-90+180*(k+(.5 if j%2 else 0))/n+R.uniform(-4,4); yy=y+R.uniform(-.03,.03)
            if abs(ph)<95 and not gone(ph,yy): P_.append((math.cos(math.radians(ph)),ph,yy,r))
    P_.sort(key=lambda e:e[0]+R.uniform(-.25,.25))
    for _,ph,y,r in P_:
        q=math.radians(ph); x,z=r*math.sin(q),r*math.cos(q); a,b=W2(x,y,z); k=K(z); st=int(y/(HH/5)); col='#f2355f' if st%2==0 else '#ffffff'; lit=.60-.62*math.sin(q)
        col=shade(col,lit,warm='#ff9f86' if st%2==0 else '#ffffff',cold='#5a1f7e' if st%2==0 else '#6a62d8')
        if abs(ph+22)<16 and .08<y<.62: col='#5a2ca0'
        blob(a,b,.118*k*max(.5,math.cos(q))*R.uniform(.95,1.2),.092*k*R.uniform(.95,1.15),col,R.uniform(-12,12))
def crown():
    T=HH
    for lay,rad,y,col in ((0,.84,T-.02,'#4a3590'),(1,.80,T+.09,'#7a63c8')):
        for k in range(30): q=2*math.pi*k/30; x,z=rad*math.cos(q),rad*math.sin(q); a,b=W2(x,y,z); w=.095*K(z); blob(a,b,w,w*.8,shade(col,.6-.4*math.cos(q)))
    for j in range(4):
        for m in (-4,4,-3,3,-2,2,-1,1,0): u=m/4; a,b=W2(.44*u,T+.17+j*.13,.42*math.sqrt(max(0,1-u*u))); w=9.4; blob(a,b,w*max(.62,1-abs(u)*.4),w,'#4a3590' if abs(m) in(2,) else mix('#ffe27a','#ff9f45',max(0,u)*.8))
    for j in range(5):
        r=.62*math.cos(j*.30); y=T+.70+j*.105
        for m in sorted(range(-5,6),key=lambda m:-abs(m)): u=m/5; a,b=W2(r*u,y+.03*(1-u*u),r*math.sqrt(max(0,1-u*u))); blob(a,b,.10*96*max(.6,r/.62),.088*96,shade('#f2355f',.62-.55*u,warm='#ff9f86',cold='#5a1f7e'))
    a,b=W2(0,T+1.30,0); blob(a,b,8,9,'#ffd447')
def cottage(cx=.78,cz=1.5,w=1.42,d=1.0,h=.62,ridge=1.16,yaw=-18):
    q=math.radians(yaw); C=lambda x,z:(cx+x*math.cos(q)-z*math.sin(q),cz+x*math.sin(q)+z*math.cos(q)); w,d=w/2,d/2
    for k in range(17):                                                # shade on the grass, in blobs too
        u=k/16; x,z=(C(-w-.10+u*(2*w+.30),d+.16) if k%2 else C(-w-.02+u*(2*w+.16),d+.05)); a,b=W2(x,0,z); m=K(z); blob(a,b,.15*m,.072*m,R.choice(['#2f9a66','#2a8a60','#37a66e']),-6)
    def face(f,nu,nv,col,sz,skip=lambda u,v:False,pat=None):
        L=[(u,v) for v in range(nv) for u in range(nu)]; R.shuffle(L)
        for u,v in L:
            U,V=(u+.5+R.uniform(-.15,.15))/nu,(v+.5+R.uniform(-.12,.12))/nv
            if skip(U,V): continue
            x,y,z=f(U,V); a,b=W2(x,y,z); k=K(z)*sz; blob(a,b,k*R.uniform(.95,1.2),k*.86,(pat(U,V) if pat else None) or shade(col,R.uniform(.45,.6)),R.uniform(-12,12))
    side=lambda U,V:(*[C(-w+2*w*U,d)[0]],h*(1-V),C(-w+2*w*U,d)[1])
    gab=lambda U,V:(C(-w,-d+2*d*U)[0],(ridge if abs(U-.5)<.02 else h+(ridge-h)*(1-abs(2*U-1)))*(1-V),C(-w,-d+2*d*U)[1])
    e=.13; fall=(ridge-h)*(1+e/d)
    roof=lambda U,V:(C(-w-.1+(2*w+.2)*U,(d+e)*V)[0],ridge+.05-fall*V,C(-w-.1+(2*w+.2)*U,(d+e)*V)[1])
    face(gab,7,6,'#e2c7b8',.092); 
    face(side,12,5,'#fff3dc',.092,pat=lambda u,v:'#5a2ca0' if .56<u<.72 and v>.18 else '#ffd447' if (.14<u<.34 or .82<u<.94) and .22<v<.72 else None)
    face(roof,13,6,'#ff9a3d',.10,skip=lambda u,v:((u-.80)/.17)**2+((v-.30)/.34)**2<1,pat=lambda u,v:shade('#ff9a3d',.75-.35*u-.25*v,warm='#ffd08a',cold='#a8323a'))
def smear(x0,y0,x1,y1,w,col):
    """a stretched blob, pulled out of shape"""
    L=math.hypot(x1-x0,y1-y0); a=math.degrees(math.atan2(y1-y0,x1-x0)); blob((x0+x1)/2,(y0+y1)/2,L/2,w/2,col,a)
island(); pine(-1.5,-.25,1.75); pine(-1.05,-.9,1.3); tower(); crown()
for q in ((956,306,1112,268,17,'#ffffff'),(966,330,1156,322,19,'#f2355f'),(948,352,1080,372,15,'#ff7f93'),(975,378,1150,414,15,'#e3dcff'),(878,214,790,176,15,'#f2355f'),(884,236,800,232,12,'#ff9fb0'),(1000,214,1086,196,13,'#c02a6a'),(1004,250,1062,262,11,'#ffffff')): smear(*q)
pine(-1.32,1.0,1.15); cottage()
for q in ((1086,446,1188,425,15,'#ff9a3d'),(1100,470,1190,474,12,'#ffc27a')): smear(*q)
for q in ((1186,302,11,'#f2355f'),(1168,350,7,'#ff7f93'),(1204,270,7,'#ffffff'),(1132,236,8,'#f2355f'),(1158,212,6,'#c79bff'),(768,196,8,'#f2355f'),(752,160,6,'#ffffff'),(776,248,6,'#ff9fb0')): blob(q[0],q[1],q[2],q[2]*.88,q[3])

# ------------------------------------------------------------------ the film strip: a ribbon in space
HALF,DEEP=8.0,4.4
zc=lambda x:DEEP*(1+math.cos(math.pi*min(1,abs(x)/HALF)))/2
XS=[-HALF+i*.02 for i in range(int(2*HALF/.02)+1)]; SS=[0]
for a,b in zip(XS,XS[1:]): SS.append(SS[-1]+math.hypot(b-a,zc(b)-zc(a)))
LEN=SS[-1]; NF=7; FL=LEN/NF; HT=2.1; EDGE=.31
import bisect
def film(q,y):
    """a point of the strip on the page: q = metres along it, y = metres above its lower edge"""
    i=min(len(XS)-2,max(0,bisect.bisect_left(SS,q)-1)); f=(q-SS[i])/(SS[i+1]-SS[i]); x=XS[i]+f*(XS[i+1]-XS[i]); return P(x,y,zc(x))
def strip_poly(q0,q1,y0,y1,n=None):
    n=n or max(1,int((q1-q0)/.14)); return [film(q0+(q1-q0)*k/n,y1) for k in range(n+1)]+[film(q1-(q1-q0)*k/n,y0) for k in range(n+1)]
D_=lambda pts:'M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in pts)+'Z'
holes=''
for i in range(NF*6):
    q=(i+.5)*FL/6
    for y in (.085,HT-.085-.15):
        w,h,r=.105,.15,.035; holes+=D_([film(q+a*w,y+b*h) for a,b in ((-1,.22),(-.72,0),(.72,0),(1,.22),(1,.78),(.72,1),(-.72,1),(-1,.78))])
s.path(D_(strip_poly(.0,LEN,-.05,HT-.05)),'#12082e',opacity=.35)
s.raw(f'<path d="{D_(strip_poly(0,LEN,0,HT))}{holes}" fill="{s.grad("#2a1a55","#1a0f3a","#2a1a55",angle=0)}" fill-rule="evenodd"/>')

# ------------------------------------------------------------------ one place, seen from any side: the same little scene for every frame
W,H=FL-.16,HT-2*EDGE
SC=.234                                                                  # film metres per scene metre
RED,REDD='#f2456b','#b32a5e'
class View:
    """draws the scene as seen from angle t (degrees, negative = from the left) onto frame i of the strip"""
    def __init__(v,i,t): v.i,v.t=i,math.radians(t); v.q0=i*FL+.08
    def m(v,a,b): return film(v.q0+a,HT-EDGE-b)
    def pr(v,x,y,z):
        """scene metres to frame metres: x right, y up, z toward the reader at angle 0"""
        u=x*math.cos(v.t)-z*math.sin(v.t); d=x*math.sin(v.t)+z*math.cos(v.t); return W/2+SC*u,1.17-SC*y+SC*.27*d
    def depth(v,x,z): return x*math.sin(v.t)+z*math.cos(v.t)
    def poly(v,pts,fill,**k):
        out=[]
        for (a,b),(e,f) in zip(pts,pts[1:]+pts[:1]):
            n=max(1,int(abs(e-a)/.16)); out+=[v.m(a+(e-a)*j/n,b+(f-b)*j/n) for j in range(n)]
        s.path(D_(out),fill,**k)
    def rect(v,a0,b0,a1,b1,fill,**k): v.poly([(a0,b0),(a1,b0),(a1,b1),(a0,b1)],fill,**k)
    def oval(v,a,b,ra,rb,fill,rot=0,n=16,**k):
        q=math.radians(rot); s.path(D_([v.m(a+ra*math.cos(p)*math.cos(q)-rb*math.sin(p)*math.sin(q),b+ra*math.cos(p)*math.sin(q)+rb*math.sin(p)*math.cos(q)) for p in [2*math.pi*j/n for j in range(n)]]),fill,**k)
    def box(v,cx,cz,w,d,h,ridge,yaw,wall,roof):
        """a little house: walls, gable roof, seen from the current angle"""
        y0=math.radians(yaw); C=lambda x,z:(cx+x*math.cos(y0)-z*math.sin(y0),cz+x*math.sin(y0)+z*math.cos(y0))
        w,d=w/2,d/2; faces=[(((-w,d),(w,d)),'side'),(((w,-d),(-w,-d)),'side'),(((w,d),(w,-d)),'gable'),(((-w,-d),(-w,d)),'gable')]
        vis=[]
        for ((x0,z0),(x1,z1)),kind in faces:
            a,b=C(x0,z0),C(x1,z1); mx,mz=(a[0]+b[0])/2-cx,(a[1]+b[1])/2-cz
            if v.depth(mx,mz)>0: vis.append((v.depth(mx,mz),a,b,kind))
        e=.14
        for dd,a,b,kind in sorted(vis):
            left=v.pr((a[0]+b[0])/2,0,(a[1]+b[1])/2)[0]<v.pr(cx,0,cz)[0]; q=wall if left else darken(wall,.2)
            A,B,A1,B1=v.pr(a[0],0,a[1]),v.pr(b[0],0,b[1]),v.pr(a[0],h,a[1]),v.pr(b[0],h,b[1])
            if kind=='gable': M=v.pr((a[0]+b[0])/2,ridge,(a[1]+b[1])/2); v.poly([A,B,B1,M,A1],q)
            else: v.poly([A,B,B1,A1],q)
            L=lambda f,y:v.pr(a[0]+(b[0]-a[0])*f,y,a[1]+(b[1]-a[1])*f)
            if kind=='side': v.poly([L(.12,.18*h),L(.34,.18*h),L(.34,.72*h),L(.12,.72*h)],'#ffe28a'); v.poly([L(.62,0),L(.86,0),L(.86,.74*h),L(.62,.74*h)],'#5a2ca0')
            else: v.poly([L(.36,.3*h),L(.64,.3*h),L(.64,.8*h),L(.36,.8*h)],'#ffe28a')
        E=w+.12; r0,r1=C(-E,0),C(E,0)
        for sg in sorted((-1,1),key=lambda g:v.depth(*[p-q for p,q in zip(C(0,g*d),(cx,cz))])):
            a,b=C(-E,sg*(d+e)),C(E,sg*(d+e)); drop=h-(ridge-h)*e/d
            if v.depth(C(0,sg*d)[0]-cx,C(0,sg*d)[1]-cz)>-.9*d: v.poly([v.pr(a[0],drop,a[1]),v.pr(b[0],drop,b[1]),v.pr(r1[0],ridge+.04,r1[1]),v.pr(r0[0],ridge+.04,r0[1])],roof if v.pr(*[C(0,sg*d)[0],0,C(0,sg*d)[1]])[0]<v.pr(cx,0,cz)[0]+.02 else darken(roof,.22))
    def dot(v,a,b,ra,rb,col,rot=0,gloss=True):
        """one blob of color lying on the film"""
        q=math.radians(rot); h=.02; (x0,y0),(x1,y1),(x2,y2),(x3,y3)=v.m(a-h,b),v.m(a+h,b),v.m(a,b-h),v.m(a,b+h); x,y=v.m(a,b); J=((x1-x0)/2/h,(y1-y0)/2/h,(x3-x2)/2/h,(y3-y2)/2/h)
        A=lambda p,r:(J[0]*p+J[2]*r,J[1]*p+J[3]*r); e,f=A(ra*math.cos(q),ra*math.sin(q)),A(-rb*math.sin(q),rb*math.cos(q))
        s.raw(f'<circle r="1" fill="{f"url(#{ball(col)})" if gloss else col}" transform="matrix({f1(e[0])} {f1(e[1])} {f1(f[0])} {f1(f[1])} {f1(x)} {f1(y)})"/>')
    def broken(v,seed):
        """the same view, drawn from the rough 3D scene: loose blobs, holes, smears"""
        r=random.Random(seed); u=r.uniform; HOLE='#2c1a5e'
        cp=s.clip(f'<path d="{D_(strip_poly(v.q0,v.q0+W,EDGE,HT-EDGE,14))}"/>'); s.raw(f'<g clip-path="{cp}">')
        v.rect(0,0,W,H,s.grad('#7f9be0','#b4bff0')); v.rect(0,.90,W,H,'#4a86c8')
        for k in range(12): v.dot(u(.05,W-.05),u(.95,H-.03),u(.16,.3),u(.03,.05),r.choice(['#2f9fdc','#5fc3e8','#3a6fd0','#8fd8f7']))
        for k in range(6): v.dot(u(.1,W-.1),u(.08,.7),u(.16,.28),u(.04,.08),r.choice(['#dbe6ff','#9db6f2','#ffffff']))
        for a,b,w in v.holes:
            for k in range(9): q=k*2.4; v.dot(a+w*.55*math.cos(q),b+w*.36*math.sin(q),w*u(.42,.62),w*u(.30,.42),HOLE,u(-30,30),gloss=False)
            v.dot(a,b,w*.7,w*.5,HOLE,gloss=False)
        a,b=v.pr(0,0,0)
        for k in range(26): q=2*math.pi*k/26; v.dot(a+2.4*SC*math.cos(q)+u(-.03,.03),b+.08+.27*2.4*SC*math.sin(q)+u(-.02,.02),.085,.058,r.choice(['#8d7cae','#6a5a9a','#b3a2dc']))
        for k in range(26): q,w=u(0,6.28),2.0*SC*math.sqrt(u(0,1)); v.dot(a+w*math.cos(q),b+.27*w*math.sin(q),u(.09,.14),u(.035,.05),r.choice(['#4fc56a','#6fd97a','#3fae63']))
        for x,z,h in ((-1.55,.35,1.8),(-1.15,1.25,1.25)):
            e,f=v.pr(x,0,z)
            for k in range(7): v.dot(e+u(-.04,.04),f-SC*h*(.16+.13*k),.115-.013*k,.058,r.choice(['#2fb070','#1f8a5c','#3fc080']),u(-20,20))
        y0=v.pr(0,3.35,0)[1]
        for j in range(11):
            if j in v.lost: continue
            y=b-(b-y0)*(j+.5)/11; w=(.90-.28*j/11)*SC; sh=u(-.045,.045)
            for m in (-1.05,1.05,-.35,.35): v.dot(a+sh+m*w*.66,y+u(-.018,.018),w*.50,.060,shade(RED if (j*5//11)%2==0 else '#ffffff',.55-.33*m,cold='#5a1f7e'),u(-14,14))
        for k in range(4): v.dot(a+u(-.05,.05)+(k-1.5)*.08,y0-.01,.10,.045,'#6a55b0',u(-14,14))
        for k in range(5): v.dot(a+u(-.09,.09),y0-u(.05,.16),.06,.05,r.choice(['#ffe27a','#ffb84d']))
        for k in range(6): v.dot(a+u(-.13,.13),y0-u(.19,.28),.08,.05,RED,u(-20,20))
        e,f=v.pr(.75,0,1.5)
        for k in range(16): v.dot(e+u(-.17,.17),f-u(.02,.16),.075,.048,r.choice(['#fff0d8','#f0d8c8','#ffe28a']),u(-20,20))
        for k in range(16): v.dot(e+u(-.18,.18),f-u(.15,.27),.09,.05,r.choice(['#ff9a3d','#ffb45f','#f07f2c']),u(-20,20))
        for x,y,l,q,col in v.smears: v.dot(a+x,y,l,.030,col,q)
        s.raw('</g>')
    lost=(4,8); holes=(); smears=()
    def tree(v,x,z,h):
        a,b=v.pr(x,0,z); k=SC*h; v.rect(a-.05*k,b-.3*k,a+.05*k,b,'#6b3a2a')
        for y,r in ((.42,.30),(.64,.25),(.84,.17)): v.poly([(a-r*k,b-(y-.2)*k),(a,b-(y+.18)*k),(a+r*k,b-(y-.2)*k)],'#2fa36b'); v.poly([(a,b-(y+.18)*k),(a+r*k,b-(y-.2)*k),(a+.05*k,b-(y-.2)*k)],'#1c7a58')
    def clear(v):
        """the place as a photo shows it: every edge crisp"""
        t=v.t; v.rect(0,0,W,H,s.grad('#3f9df2','#bfe6ff'))
        for a,b,k in ((.30-t*.32,.24,1),(1.72-t*.32,.38,.8),((1.36 if t<0 else 1.15)-t*.32,.12,.6)):      # no cloud right behind the red roof
            for da,db,ra,rb in ((0,0,.20,.055),(.05,-.05,.10,.075),(-.08,-.02,.09,.05)):
                if .02<a+da*k-ra*k and a+da*k+ra*k<W-.02: v.oval(a+da*k,b+db*k,ra*k,rb*k,'#ffffff')
        v.rect(0,.90,W,H,'#2f9fdc'); v.rect(0,.90,W,.93,'#8fd8f7')
        for a,b,l in ((.1,1.03,.22),(1.75,1.0,.26),(.2,1.36,.3),(1.6,1.38,.34),(1.95,1.2,.18),(.06,1.2,.16)): v.rect(a,b,a+l,b+.022,'#a9e4fb')
        v.island(); v.things()
    def island(v):
        a,b=v.pr(0,0,0); v.oval(a,b+.12,2.75*SC,.27*2.75*SC+.035,'#d9f6ff',n=26); v.oval(a,b+.09,2.55*SC,.27*2.55*SC+.03,'#6a5a86',n=26)
        for p in range(0,360,24):
            x,z=2.35*math.cos(math.radians(p)),2.35*math.sin(math.radians(p))
            if v.depth(x,z)>.2: e,f=v.pr(x,-.12,z); g=.085+.03*((p*7)%5)/5; v.poly([(e-g,f+.10),(e-g*.6,f-.02),(e+g*.1,f-.06),(e+g*.8,f-.01),(e+g,f+.10)],'#8d7cae' if v.pr(x,0,z)[0]<W/2 else '#5a4a78')
        v.oval(a,b,2.3*SC,.27*2.3*SC,'#4fbf6a',n=26); v.oval(a-.03,b-.012,1.9*SC,.27*1.8*SC,'#74d67c',n=26)
    def tower(v):
        a,b=v.pr(0,0,0); r0,r1=.86*SC,.56*SC; hh=3.35*SC; e=.27
        rr=lambda y:r0+(r1-r0)*(y/hh); arc=lambda y,k=1,x0=-1,x1=1:[(a+rr(y)*k*x,b-y+e*rr(y)*k*math.sqrt(max(0,1-x*x))) for x in [x0+(x1-x0)*j/8 for j in range(9)]]
        for j in range(5): y0,y1=hh*j/5,hh*(j+1)/5; v.poly(arc(y0)+arc(y1)[::-1],RED if j%2==0 else '#ffffff'); v.poly(arc(y0,1,.28,1)+arc(y1,1,.28,1)[::-1],REDD if j%2==0 else '#c9d3f2')
        for ph,y,w,h_,q in ((0,0,.20,.62,'#5a2ca0'),(35,1.55,.13,.30,'#3a2a6e'),(-60,2.45,.12,.28,'#3a2a6e'),(110,1.1,.13,.3,'#3a2a6e'),(-120,1.2,.13,.3,'#3a2a6e')):
            p=math.radians(ph)-v.t; x=math.sin(p)
            if math.cos(p)>.12: r=rr(y*SC); X=a+r*x; Y=b-y*SC+e*r*math.cos(p); w_=w*SC*math.cos(p)*1.5; v.poly([(X-w_,Y),(X+w_,Y),(X+w_,Y-h_*SC*.8),(X,Y-h_*SC*1.15),(X-w_,Y-h_*SC*.8)],q)
        T=b-hh; v.oval(a,T+.005,r1*1.42,r1*.42,'#3a2a6e'); v.poly([(a-r1*1.42,T-.03),(a+r1*1.42,T-.03),(a+r1*1.42,T+.005),(a-r1*1.42,T+.005)],'#3a2a6e'); v.oval(a,T-.03,r1*1.42,r1*.36,'#6a55b0')
        v.rect(a-r1*.82,T-.20,a+r1*.82,T-.03,'#ffe07a'); v.rect(a+r1*.25,T-.20,a+r1*.82,T-.03,'#ffb84d'); v.rect(a-r1*.06,T-.20,a+r1*.06,T-.03,'#3a2a6e'); v.poly([(a-r1*1.08,T-.19),(a-r1*.7,T-.28),(a,T-.335),(a+r1*.7,T-.28),(a+r1*1.08,T-.19)],RED); v.poly([(a+.01,T-.335),(a+r1*.7,T-.28),(a+r1*1.08,T-.19),(a+r1*.3,T-.19)],REDD); v.oval(a,T-.35,.02,.025,'#ffe07a',n=8)
    def things(v):
        L=[(0,v.tower),(v.depth(.75,1.5),lambda:v.box(.75,1.5,1.35,.95,.62,1.12,18,'#fff0d8','#ff9a3d')),(v.depth(-1.55,.35),lambda:v.tree(-1.55,.35,1.7)),(v.depth(-1.15,1.25),lambda:v.tree(-1.15,1.25,1.15))]
        for _,f in sorted(L,key=lambda p:p[0]): f()
TH=(-55,-37,-18,0,18,37,55)
def photo(i):
    """a real photo: a white print taped onto the strip"""
    q0,q1=i*FL-(.02 if i else -.03),(i+1)*FL+(.02 if i<NF-1 else -.03); s.raw('<g transform="translate(5 9)">'); s.path(D_(strip_poly(q0,q1,.12,HT-.12)),'#12082e',opacity=.45); s.raw('</g>'); s.path(D_(strip_poly(q0,q1,.12,HT-.12)),'#ffffff'); s.path(D_(strip_poly(q0,q1,.12,.17)),'#d8caf5'); View(i,TH[i]).clear()
for i in (1,2): View(i,TH[i]).clear()
v=View(4,TH[4]); v.lost=(3,7); v.holes=((.40,.36,.20),(1.86,1.02,.17)); v.smears=((.42,.42,.40,-9,'#ffffff'),(.46,.60,.46,6,RED),(-.44,.74,.36,-14,'#ff9fb0'),(.40,.86,.36,14,'#e3dcff'),(-.38,.22,.30,12,'#ffd447'),(.62,1.16,.34,-7,'#ff9a3d'),(-.62,1.20,.34,9,'#6fd97a')); v.broken(24)
v=View(5,TH[5]); v.lost=(5,6,9); v.holes=((.36,.50,.17),(1.74,.28,.19),(1.62,1.22,.15)); v.smears=((.40,.52,.44,8,RED),(.44,.70,.40,-8,'#ffffff'),(-.42,.40,.34,-12,'#ffffff'),(-.44,.82,.38,10,RED),(-.5,1.12,.36,-9,'#ff9a3d'),(.52,.95,.32,15,'#6fd97a')); v.broken(37)
v=View(3,TH[3]); v.lost=(3,6); v.holes=((1.80,.44,.20),(1.98,1.16,.15)); v.smears=((.44,.34,.42,-11,'#ffffff'),(.50,.56,.48,5,RED),(.40,.74,.36,-7,'#ff9fb0'),(.62,.92,.36,12,'#e3dcff'),(.60,1.22,.34,-10,'#ff9a3d')); v.broken(41)
# the mended part of the middle frame, up to a wet brush edge
Q=[(W*.50+.055*math.sin(b*9)+.02*math.sin(b*23),b) for b in [H*k/24 for k in range(25)]]
edge=[v.m(a,b) for a,b in Q]; cp=s.clip(f'<path d="{D_([v.m(-.05,-.05)]+[v.m(a,-.05) for a in (.3,.6,.9)]+[v.m(Q[0][0],-.05)]+edge+[v.m(Q[-1][0],H+.05)]+[v.m(a,H+.05) for a in (.9,.6,.3,-.05)])}"/>')
s.raw(f'<g clip-path="{cp}">'); v.clear(); s.raw('</g>')
E_='M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in edge); ln(E_,'#fff6c8',15); ln(E_,'#ffd447',8)
# light runs over the strip from the top left, the right bend lies in the shade
for x0,x1,x2,col,o in ((230,430,640,'#ffffff',.13),(950,1160,1400,'#1a0b45',.26)):
    i=s._id('w'); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x2}" y2="0"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset="{(x1-x0)/(x2-x0):.2f}" stop-color="{col}" stop-opacity="{o}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>'); s.path(D_(strip_poly(0,LEN,0,HT)),f'url(#{i})')
ln('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in [film(LEN*k/90,HT-.012) for k in range(91)]),'#7d63cf',4)
for i in (0,6): photo(i)

# ------------------------------------------------------------------ cameras: two real ones, and the pretend one in between
def camera(x,y,k,flip=False,ghost=False,legs=True):
    """a camera on a tripod, seen from the side, lens to the right; x,y = middle of the body"""
    with s.at(x,y,k,0,flip):
        if ghost:
            g='#ffffff'; d='M-46 -34H-18L-10 -50H18L26 -34H40V-26H62V-36H80V36H62V26H40V34a10 10 0 0 1 -10 10H-46a10 10 0 0 1 -10 -10V-24a10 10 0 0 1 10 -10Z'; s.path(d,'#8a5fd6'); ln(d,g,5,dash='10 10'); s.circle(-14,6,18,'none',stroke=g,sw=5); s.circle(-14,6,7,g); s.circle(26,-18,4.5,g); return
        if legs:
            for a,b in ((-46,132),(50,134),(4,140)): ln(f'M{a*.12:.0f} 44L{a} {b}','#c97b2c' if a!=50 else '#9a5a1e',11); s.circle(a,b,7,'#2a1850')
            s.rect(-20,38,40,14,'#2a1850',r=5)
        s.rect(-46,-45,20,14,'#ff5fa2',r=4); s.path('M-20 -32L-12 -52H16L24 -32Z','#cdb8f5'); s.rect(-56,-34,102,78,'#f6f0ff',r=12); s.path('M22 -34H34a12 12 0 0 1 12 12V32a12 12 0 0 1 -12 12H-30C6 38 24 6 22 -34Z','#cdb8f5'); s.rect(-56,-12,102,34,'#3a2470'); s.path('M22 -12H46V22H10C18 12 22 0 22 -12Z','#271552'); s.rect(-46,-3,34,16,'#5a3fa8',r=4)
        s.rect(44,-24,22,56,'#3a2470',r=4); s.rect(44,-24,22,12,'#5a3fa8',r=4); s.rect(62,-34,20,76,'#ff8b4a',r=6); s.rect(62,-34,20,16,'#ffb27f',r=6); s.ellipse(82,4,9,38,'#ffd0a8'); s.ellipse(83,4,6,29,'#1d1238'); s.ellipse(82,-6,2.6,11,'#9fe9ff'); s.circle(-42,-23,4.5,'#ff5fa2'); ln('M-49 34H-20','#cdb8f5',5)
path_=[P(x,HT+.24,zc(x)) for x in [-6.5+13.0*k/60 for k in range(61)]]
ln('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in path_),'#ffe27a',6.5,dash='1 17')
camera(146,376,1.0); camera(1498,376,1.0,flip=True)
gx,gy=P(4.92,HT+.24,zc(4.92)); camera(gx+4,gy-42,1.0,flip=True,ghost=True)

# ------------------------------------------------------------------ Chip on the edge of the strip, with a very long brush
CX,CY,CS,CR=552,492,216,7
def W_(a,b): k=CS/200; q=math.radians(CR); return CX+k*(a*math.cos(q)-b*math.sin(q)),CY+k*(a*math.sin(q)+b*math.cos(q))
CC=c.d; AC=darken(CC,.12)
def top_(x):
    """height of the strip's upper edge at page position x"""
    return min(((abs(a-x),b) for a,b in [film(LEN*k/400,HT) for k in range(401)]))[1]
for h,x in ((-38,512),(38,604)):
    a,b=W_(h,92); y=top_(x); ln(f'M{f1(a)} {f1(b)}Q{f1((a+x)/2+(4 if h<0 else 12))} {f1((b+y)/2-6)} {f1(x)} {f1(y-14)}',AC,18); s.path(f'M{x-24} {f1(y+3)}a25 24 0 0 1 50 0Z','#ff5fa2'); s.rect(x-26,y,56,9,'#a82a66',r=4)
cp=s.clip('<rect x="-300" y="-400" width="600" height="509"/>')
with s.at(CX,CY,1,CR,clip=cp): s.chip(0,0,CS,mood='happy',color=CC,arms=False,shadow=False,look=(6,4))
with s.at(CX,CY,CS/200,CR):                                      # captain's cap
    s.path('M-70 -112L-92 -134C-100 -176 100 -176 92 -134L70 -112Z','#ffffff'); s.path('M20 -165C70 -166 98 -154 92 -134L70 -112H34C46 -130 44 -150 20 -165Z','#d6caf5'); s.path('M-72 -116H72V-92Q0 -80 -72 -92Z','#2f2a86'); s.path('M30 -116H72V-92Q52 -87 30 -86Z','#211c66'); s.path('M-68 -93Q0 -70 68 -93Q58 -62 0 -60T-68 -93Z','#1d1238'); ln('M-44 -80Q-20 -72 0 -72','#6a5fc4',5); s.circle(0,-104,12,'#ffd447'); star4(0,-104,9,'#c97b12'); ln('M-78 -136Q-74 -150 -52 -154','#ffffff',6)
# the brush: handle, collar, bristles full of light
(bx,by),(ex,ey)=(688,352),(797,792); L=math.hypot(ex-bx,ey-by); a=math.degrees(math.atan2(ey-by,ex-bx))
with s.at(bx,by,1,a):
    s.rect(4,-3,L-60,15,'#12082e',r=8,opacity=.25); s.rect(-6,-8,L-56,16,'#a85a1e',r=8); s.rect(-6,-8,L-56,10,'#ffb35c',r=6); s.rect(0,-6,L-80,3.5,'#ffe0b0',r=2); s.circle(2,0,4,'#5a2a10')
    s.rect(L-82,-15,34,30,'#cdb8f5',r=4); s.rect(L-82,-15,34,11,'#f6f0ff',r=4); s.rect(L-74,-15,5,30,'#8d74d8'); s.rect(L-60,-15,5,30,'#8d74d8')
    s.path(f'M{L-48:.0f} -17C{L-20:.0f} -30 {L+2:.0f} -24 {L+18:.0f} 2C{L+2:.0f} 24 {L-22:.0f} 28 {L-48:.0f} 17Z','#ffd447'); s.path(f'M{L-48:.0f} 3C{L-20:.0f} 8 {L+2:.0f} 8 {L+18:.0f} 2C{L+2:.0f} 24 {L-22:.0f} 28 {L-48:.0f} 17Z','#f0a62a'); ln(f'M{L-42:.0f} -9Q{L-22:.0f} -16 {L-6:.0f} -11','#fff6d8',5)
def fist(x,y,rot=0,k=1):
    """a closed glove: four fingers over the thing it holds"""
    with s.at(x,y,k,rot):
        s.rect(-21,-17,42,37,'#ffffff',r=15); s.path('M-20 6C-14 13 12 13 21 -2V5a15 15 0 0 1 -15 15H-6a15 15 0 0 1 -14 -14Z','#d3caf0')
        for q in (-9,1,11): ln(f'M{q} -13V1','#c3b7e8',3.4)
on=lambda f:(bx+(ex-bx)*f,by+(ey-by)*f)
a,b=W_(95,2); u,w=on(.24); ln(f'M{f1(a)} {f1(b)}Q{f1(a+42)} {f1(b-14)} {f1(u-4)} {f1(w+8)}',AC,18); fist(u,w,-100,.95)
a,b=W_(95,34); u,w=on(.52); ln(f'M{f1(a)} {f1(b)}Q{f1(a+36)} {f1(b+66)} {f1(u-4)} {f1(w+10)}',AC,18); fist(u,w,-96,.95)
for x,y,z in ((772,742,15),(826,760,12),(764,846,11),(700,790,9),(560,712,11),(438,716,10),(306,620,9),(600,850,9)): star4(x,y,z,'#fffbe0')

# ------------------------------------------------------------------ clouds in front, and the audience
for a in ((40,1010,560,'#ffe6f4','#eda9d6',12),(1580,1012,600,'#ffe6f4','#eda9d6',13),(430,1030,360,'#ffd3ea','#e59acb',14),(1180,1032,380,'#ffd3ea','#e59acb',15)): puffs(*a)
def gull(x,y,k,flip=False,tilt=0,wing='#b7aee8'):
    """a gull at the movies, with red and blue 3D glasses; x,y = middle of the body"""
    with s.at(x,y,k,tilt,flip):
        s.path('M-52 6L-122 -8L-116 8L-128 16L-112 24L-50 36Z','#f7f2ff'); s.path('M-92 -2L-122 -8L-116 8L-128 16L-112 24L-90 27Z','#3a2a6e')
        s.path('M-74 18C-70 -28 -26 -40 8 -44C14 -70 20 -108 56 -108C92 -108 100 -76 92 -50C84 -22 84 10 66 32C44 60 -40 62 -74 18Z','#ffffff')
        s.path('M66 32C44 60 -40 62 -74 18C-40 40 40 36 64 -12C76 -34 82 -44 92 -50C84 -22 84 10 66 32Z','#d8cdf6')
        s.path('M8 -20C-20 -36 -58 -20 -100 6C-72 10 -78 16 -90 24C-50 34 0 34 18 8C24 -2 20 -14 8 -20Z',wing); s.path('M-58 -8C-72 -4 -86 2 -100 6C-72 10 -78 16 -90 24C-76 28 -62 30 -50 30C-62 18 -64 4 -58 -8Z','#7d70c4'); ln('M-40 6Q-14 14 10 4M-34 18Q-12 24 8 16','#8f83d2',4)
        s.path('M90 -82L134 -68L92 -58Z','#ffb02e'); s.path('M91 -68L134 -68L92 -56Z','#e07f1c')
        s.path('M40 -94L92 -90L96 -66L78 -62L74 -70L66 -62L44 -66Z','#ffffff'); ln('M40 -84L20 -78','#ffffff',7); s.path('M46 -88L66 -86L64 -69L48 -71Z','#ff3f5f'); s.path('M72 -86L90 -85L91 -71L78 -68Z','#19c8f0'); ln('M40 -94L92 -90L96 -66L78 -62L74 -70L66 -62L44 -66Z','#3a2a6e',4); s.ellipse(52,-52,8,5,'#ff9fb8',opacity=.85)
        for q in (-6,18): ln(f'M{q} 50V66M{q} 66H{q+12}','#ffb02e',6)
gull(104,898,.70,tilt=-3); gull(214,922,.86,tilt=-5)
def corn(x,y,k):
    with s.at(x,y,k):
        for a,b,r in ((-26,-44,14),(-4,-52,16),(20,-46,15),(36,-38,11),(-38,-36,10),(6,-62,12),(-16,-60,11),(26,-60,9)): s.circle(a+2,b+3,r,'#e0a92a'); s.circle(a,b,r,'#fff0b0'); s.circle(a-r*.3,b-r*.3,r*.35,'#ffffff')
        s.path('M-44 -36H44L34 46H-34Z','#ffffff')
        for j in range(4): u,w=-44+j*24.0,-34+j*18.6; s.path(f'M{u:.0f} -36H{u+13:.0f}L{w+10:.0f} 46H{w:.0f}Z','#f2355f')
        s.path('M24 -36H44L34 46H18Z','#1d1238',opacity=.16); s.rect(-48,-42,96,10,'#ffd9e6',r=4)
corn(318,946,.82)
for a,b,r in ((372,978,7),(268,984,6),(392,962,5)): s.circle(a,b,r+1.5,'#e0a92a'); s.circle(a-1,b-1,r,'#fff0b0')
# clapperboard and film reel
def reel(x,y,r):
    s.ellipse(x+6,y+r*.98,r*.8,r*.10,'#d98cc0'); s.circle(x+7,y+6,r,'#1d1238'); s.circle(x,y,r,'#6a50b8'); s.circle(x,y,r*.90,'#8d74d8'); s.path(f'M{f1(x+r*.64)} {f1(y-r*.64)}A{f1(r*.9)} {f1(r*.9)} 0 0 1 {f1(x-r*.64)} {f1(y+r*.64)}A{f1(r*1.5)} {f1(r*1.5)} 0 0 0 {f1(x+r*.64)} {f1(y-r*.64)}Z','#6a50b8')
    for k in range(5): q=math.radians(k*72-90); s.circle(x+r*.54*math.cos(q),y+r*.54*math.sin(q),r*.21,'#2a1850'); s.circle(x+r*.54*math.cos(q)+2,y+r*.54*math.sin(q)+3,r*.17,'#ffd3ea')
    s.circle(x,y,r*.13,'#ffd447'); ln(f'M{f1(x-r*.72)} {f1(y-r*.24)}A{f1(r*.76)} {f1(r*.76)} 0 0 1 {f1(x-r*.24)} {f1(y-r*.72)}','#d9ccff',6)
reel(1518,874,62)
with s.at(1380,916,1,-7):
    s.rect(-74+8,-30+10,150,96,'#12082e',r=9,opacity=.3); s.rect(-74,-30,150,96,'#33206e',r=9); s.rect(-74,-30,150,24,'#fff4e2',r=6)
    for j in range(4): s.path(f'M{-62+j*38} -30H{-44+j*38}L{-54+j*38} -6H{-72+j*38}Z','#33206e')
    with s.at(-70,-34,1,-15):
        s.rect(0,-24,150,24,'#fff4e2',r=6)
        for j in range(4): s.path(f'M{4+j*38} -24H{22+j*38}L{32+j*38} 0H{14+j*38}Z','#33206e')
    s.circle(-68,-30,8,'#ffd447'); s.path('M-14 0L34 26L-14 52Z','#ff8b4a'); s.path('M-14 26H34L-14 52Z','#d9632f'); ln('M-62 10V40','#6a50b8',5)
ln('M1172 128Q1096 150 1034 182','#ffffff',6); s.circle(1034,182,9,'#ffffff')
s.tag(1290,122,'Rough 3D scene',fill='#ffffff',size=36,color=INK)
for a,b in ((146,762),(1458,762)): s.tag(a,b,'Real photo',fill='#ffffff',size=36,color=INK)
s.tag(456,894,'Mended',fill=c.b,size=40,color=INK); s.tag(1172,894,'Broken',fill='#ff5a78',size=40,color=INK)
tx,ty=gx-22,gy-158
with s.at(3,6,opacity=.25): s.rect(tx-76,ty-42,152,84,NIGHT,r=26); s.poly([(tx-6,ty+36),(tx+36,ty+36),(tx+27,ty+66)],NIGHT)
s.rect(tx-76,ty-42,152,84,'#ffe27a',r=26); s.poly([(tx-6,ty+36),(tx+36,ty+36),(tx+27,ty+66)],'#ffe27a'); s.label(tx,ty,'Pretend\ncamera',size=34,lh=1.0,color=INK)
s.save('/home/user/sky-book/art/clemson-huang-2.svg')
