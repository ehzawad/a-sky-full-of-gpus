import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# The robot seen from above, cut open. Inside it hang its ideas of its own body. The best one is an exact small copy of the robot's
# skeleton (same view, same tilt), so the reader can see that both have lost the same half leg.
s=Scene('vermont-bongard-2','evergreen',title='A robot with a broken leg, and its idea of itself',
  desc='A dark robot with four jointed legs and closed eyes stands on a forest floor among autumn leaves, seen from above and cut open. The lower half of its right leg has snapped off and lies on the ground. Inside the robot is a small room. Three odd body plans made of colored blocks hang on clothes hangers. A fourth, with a square body and four legs, has the same shape and the same tilt as the robot. Chip, with a thimble for a hat, cuts its right leg short with big scissors.')
c=s.c; INK=c.ink; sin,cos,rad,pi=math.sin,math.cos,math.radians,math.pi; R=random.Random(3)
CORAL,YEL,VIO='#ff7043','#ffc92e','#9a5cff'; BLU,GRN,RED='#2f8fff','#2cc584','#f2453d'

# ================================================================== a small 3D kit: camera, light, solids
EL=rad(32); SE,CE=sin(EL),cos(EL); S=78; CX,CY=800,634; DI=34; Q=.70711
CAM=(DI*CE*Q,DI*CE*Q,DI*SE)
def P(p):
    X=(p[0]-p[1])*Q; D=(p[0]+p[1])*Q; f=DI/(DI-(D*CE+p[2]*SE)); return (CX+S*X*f,CY-S*(p[2]*CE-D*SE)*f)
def K(p): return S*DI/(DI-((p[0]+p[1])*Q*CE+p[2]*SE))                 # pixels per unit at a point
near=lambda p:(p[0]+p[1])*Q*CE+p[2]*SE
add=lambda a,b:tuple(x+y for x,y in zip(a,b)); sub=lambda a,b:tuple(x-y for x,y in zip(a,b)); mul=lambda a,k:tuple(x*k for x in a); dot=lambda a,b:sum(x*y for x,y in zip(a,b))
cross=lambda a,b:(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a): n=math.sqrt(dot(a,a)) or 1; return mul(a,1/n)
def lerp(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def light(l,u,f): return norm((-l*Q+f*Q,l*Q+f*Q,u))
L=light(.55,.75,.35); LS=light(.72,1.0,-.22)
def sh(col,n):
    t=dot(norm(n),L); return lighten(col,min(.42,(t-.64)*2.2)) if t>.64 else darken(col,(.64-t)*.46)
def poly3(pts,fill,**k): k.setdefault('stroke',fill); k.setdefault('sw',.8); return s.poly([P(p) for p in pts],fill,**k)      # the hairline closes the seams between faces
def pd(pts): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)
def line3(pts,col,sw,**k): return s.path(pd([P(p) for p in pts]),stroke=col,sw=sw,**k)
def solid(faces,o,col):
    """convex solid from faces (lists of 3D points) round the centre o; hidden faces are skipped"""
    for f in faces:
        n=cross(sub(f[1],f[0]),sub(f[2],f[1])); m=mul(tuple(map(sum,zip(*f))),1/len(f))
        if dot(n,sub(m,o))<0: n=mul(n,-1)
        if dot(n,sub(CAM,m))>0: poly3(f,sh(col,n))
def tube(A,B_,Lv,w0,w1,t0,t1,col):
    """tapered bar from A to B_; Lv = sideways direction; w = half widths, t = half thicknesses. Returns on(side,along,across): a point on its faces"""
    d=norm(sub(B_,A)); Lv=norm(sub(Lv,mul(d,dot(Lv,d)))); N=norm(cross(d,Lv))
    if N[2]<0: N=mul(N,-1)
    q=lambda o,w,t:[add(add(o,mul(Lv,a*w)),mul(N,b*t)) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    a,b=q(A,w0,t0),q(B_,w1,t1); solid([a,b]+[[a[i],a[(i+1)%4],b[(i+1)%4],b[i]] for i in range(4)],lerp(A,B_,.5),col)
    def on(side,l,k):                                                  # side: 'top' or +1/-1 (sideways); l along 0..1, k across -1..1
        o=lerp(A,B_,l); w=w0+(w1-w0)*l; t=t0+(t1-t0)*l
        return add(add(o,mul(Lv,k*w)),mul(N,t)) if side=='top' else add(add(o,mul(Lv,side*w)),mul(N,k*t))
    return on
def ring3(o,ax,r,n=22):
    ax=norm(ax); u=norm(cross(ax,(0,0,1)) if abs(ax[2])<.9 else (1,0,0)); v=cross(ax,u); return [add(o,add(mul(u,r*cos(2*pi*i/n)),mul(v,r*sin(2*pi*i/n)))) for i in range(n)]
def hull(p):
    p=sorted(set((round(x,1),round(y,1)) for x,y in p))
    def half(q):
        h=[]
        for a in q:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(a[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(a[0]-h[-2][0])<=0: h.pop()
            h.append(a)
        return h[:-1]
    return half(p)+half(p[::-1])
def drum(o,ax,r,h,col,cap=None,n=22,rings=()):
    """cylinder: centre o, axis ax, radius r, half length h; rings = (share of r, colour) on the visible end"""
    ax=norm(ax)
    if dot(ax,sub(CAM,o))<0: ax=mul(ax,-1)
    p,q=add(o,mul(ax,h)),sub(o,mul(ax,h)); a,b=ring3(p,ax,r,n),ring3(q,ax,r,n)
    s.poly(hull([P(z) for z in a+b]),darken(col,.34))
    lit=[i for i in range(n) if dot(norm(sub(a[i],p)),L)>.35]
    if lit and len(lit)<n:
        i0=[i for i in lit if (i-1)%n not in lit][0]; seq=[(i0+j)%n for j in range(len(lit))]; poly3([b[i] for i in seq]+[a[i] for i in seq[::-1]],col)
    poly3(a,sh(cap or col,ax))
    for k,cc in rings: poly3(ring3(p,ax,r*k,18),cc)
def ball(o,r,col): x,y=P(o); z=r*K(o); s.circle(x,y,z,darken(col,.25)); s.circle(x-z*.14,y-z*.16,z*.82,col); s.circle(x-z*.36,y-z*.4,z*.26,lighten(col,.55))
def smooth(p,closed=False,k=1/6):
    n=len(p); d=f'M{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n if closed else n-1):
        a=p[(i-1)%n] if closed or i>0 else p[0]; q=p[i]; r=p[(i+1)%n]; b=p[(i+2)%n] if closed or i+2<n else p[-1]
        d+=f'C{f1(q[0]+(r[0]-a[0])*k)} {f1(q[1]+(r[1]-a[1])*k)} {f1(r[0]-(b[0]-q[0])*k)} {f1(r[1]-(b[1]-q[1])*k)} {f1(r[0])} {f1(r[1])}'
    return d+('Z' if closed else '')
def star4(x,y,z,col='#ffffff'): e=z*.26; s.poly([(x,y-z),(x+e,y-e),(x+z,y),(x+e,y+e),(x,y+z),(x-e,y+e),(x-z,y),(x-e,y-e)],col)

# ================================================================== the robot: numbers
TILT=rad(8); ct,st=cos(TILT),sin(TILT); H0=2.2; O=(0,0,H0)
def B(u,v,w): return (u*ct+w*st,v,H0-u*st+w*ct)                       # body coordinates -> world. The right side (+u) hangs low
def Bv(u,v,w): return (u*ct+w*st,v,-u*st+w*ct)
A_,CH,WT,HB,HF,BOT=4.0,.75,.28,3.5,.70,-1.15                         # half side, corner cut, wall, back height, front height, underside
def octa(a,ch): return [(a,-a+ch),(a,a-ch),(a-ch,a),(-a+ch,a),(-a,a-ch),(-a,-a+ch),(-a+ch,-a),(a-ch,-a)]
OUT,INN=octa(A_,CH),octa(A_-WT,CH-WT*.41)
LEG={'x':((4,0),0,8.7,BLU),'y':((0,4),0,8.7,VIO),'-x':((-4,1.1),24,9.9,YEL),'-y':((1.1,-4),24,9.9,RED)}   # place of the hip, turn, reach, colour
def leg(k):
    """hip, knee, foot in the world; the +x leg has lost everything below the knee"""
    (hx,hy),turn,reach,_=LEG[k]; n=(hx/4 if abs(hx)==4 else 0,hy/4 if abs(hy)==4 else 0); a=math.atan2(n[1],n[0])+rad(turn)*(-1 if k=='-x' else 1 if k=='-y' else 0); dx,dy=cos(a),sin(a)
    hip=B(hx+n[0]*.42,hy+n[1]*.42,-.36)
    if k=='x': e=norm((cos(rad(19)),0,-sin(rad(19)))); return hip,add(hip,mul(e,2.75)),None,(dx,dy)
    r=reach-4.4; foot=(hip[0]+dx*r,hip[1]+dy*r,.26); l1,l2=(3.1,4.1) if k[0]=='-' else (2.75,3.55)
    v=sub(foot,hip); d=math.sqrt(dot(v,v)); q=(l1*l1-l2*l2+d*d)/(2*d); h=math.sqrt(l1*l1-q*q); e=norm(v); up=norm(sub((0,0,1),mul(e,e[2]))); return hip,add(hip,add(mul(e,q),mul(up,h))),foot,(dx,dy)
SK={k:leg(k) for k in LEG}
SH0,SH1,SH2,SH3='#1a2154','#2a357c','#3b499e','#5464c6'              # the dark shell, from deep to light

# ================================================================== the forest floor
G=lambda x,y:P((x,y,0))
def gpt(px,py):
    """the ground point under a place on the canvas"""
    x=y=0.0
    for _ in range(40): a,b=G(x,y); ex,ey=(px-a)/S,(py-b)/S/SE; x+=(ex+ey)*Q*.8; y+=(ey-ex)*Q*.8
    return x,y
s.rect(-2,-2,1604,1004,s.grad('#9bdc9c','#5ab987','#31926e','#237a60',angle=62))
def blob(px,py,r,col,seed,sq=.58,n=11):
    q=random.Random(seed); s.path(smooth([(px+r*q.uniform(.82,1.12)*cos(2*pi*i/n),py+r*sq*q.uniform(.82,1.12)*sin(2*pi*i/n)) for i in range(n)],True),col)
for i,(x,y,r,q) in enumerate(((150,250,250,'#b4e6a2'),(560,60,200,'#a9e09d'),(1010,20,190,'#82cf93'),(1440,120,230,'#68bf88'),(90,640,170,'#78c98e'),(620,930,240,'#4aa77d'),(1180,960,200,'#358f6d'),(1500,560,190,'#459f79'),(330,960,170,'#4ea97d'))): blob(x,y,r,q,i)
MAPLE=[(0,1.0),(.10,.76),(.25,.82),(.19,.43),(.42,.63),(.47,.50),(.76,.55),(.66,.34),(.95,.12),(.54,-.13),(.60,-.33),(.05,-.24)]
OAK=[(0,1),(.16,.90),(.20,.72),(.12,.62),(.34,.60),(.42,.42),(.36,.30),(.16,.26),(.40,.16),(.44,-.02),(.36,-.14),(.15,-.16),(.30,-.32),(.24,-.50),(.05,-.52)]
def leafshape(px,py,z,rot,col,kind='maple',shadow='#1f7059'):
    """a fallen leaf lying on the ground; z = size in ground units"""
    x0,y0=gpt(px,py); a,b=cos(rad(rot)),sin(rad(rot)); H=MAPLE if kind=='maple' else OAK
    W=lambda x,y:P((x0+z*(x*a-y*b),y0+z*(x*b+y*a),0)); ln=lambda q,cc,sw:s.path(pd(q),stroke=cc,sw=sw)
    full=[W(x,y) for x,y in H]+[W(-x,y) for x,y in H[::-1]]; s.poly([(u+7,v+7) for u,v in full],shadow)
    ln([W(0,-.2),W(.04,-.6),W(0,-.92)],darken(col,.35),6); s.poly(full,col); s.poly([W(-x,y) for x,y in H]+[W(0,H[-1][1])],mix(col,'#7a1f4a',.24)); v=lighten(col,.36)
    if kind=='maple': ln([W(0,-.24),W(0,.72)],v,4.5); ln([W(.58,.38),W(0,-.10),W(-.58,.38)],v,4); ln([W(.66,.08),W(0,-.18),W(-.66,.08)],v,3.5)
    else:
        ln([W(0,-.5),W(0,.84)],v,4.5); [ln([W(e*w_,q+.16),W(0,q)],v,3.5) for q,w_ in ((.42,.24),(.02,.30),(-.32,.18)) for e in (-1,1)]
def tuft(px,py,k,cols=('#237f5f','#a9e09a','#4fb27f')):
    for dx,h,b,q in ((-10,26,-12,cols[0]),(9,24,12,cols[0]),(-3,34,-3,cols[1]),(4,30,6,cols[2])): s.path(f'M{f1(px+dx*k*.5-3*k)} {f1(py)}Q{f1(px+dx*k*.5)} {f1(py-h*k*.6)} {f1(px+dx*k*.5+b*k)} {f1(py-h*k)}Q{f1(px+dx*k*.5+4*k)} {f1(py-h*k*.5)} {f1(px+dx*k*.5+3*k)} {f1(py)}Z',q)
def pebble(x,y,r,col='#8fb7c9'):
    s.ellipse(x+r*.25,y+r*.32,r*1.08,r*.5,'#1f6a58'); s.path(f'M{f1(x-r)} {f1(y+r*.1)}C{f1(x-r*.9)} {f1(y-r*.75)} {f1(x+r*.7)} {f1(y-r*.85)} {f1(x+r)} {f1(y+r*.05)}C{f1(x+r)} {f1(y+r*.55)} {f1(x-r*.9)} {f1(y+r*.6)} {f1(x-r)} {f1(y+r*.1)}Z',darken(col,.22)); s.path(f'M{f1(x-r)} {f1(y+r*.05)}C{f1(x-r*.9)} {f1(y-r*.75)} {f1(x+r*.5)} {f1(y-r*.85)} {f1(x+r*.75)} {f1(y-r*.25)}C{f1(x+r*.3)} {f1(y+r*.1)} {f1(x-r*.6)} {f1(y+r*.2)} {f1(x-r)} {f1(y+r*.05)}Z',lighten(col,.18))
def mushroom(x,y,k,cap='#f2453d',cap2='#b92a3f'):
    """x,y = foot"""
    with s.at(x,y,k):
        s.ellipse(20,2,52,12,'#1f6a58'); s.path('M-15 0C-12 -22 -14 -40 -12 -58H14C14 -40 20 -20 20 0Q2 9 -15 0Z','#fff1d2'); s.path('M4 -58H14C14 -40 20 -20 20 0Q12 5 4 5C10 -14 8 -38 4 -58Z','#e2c39a')
        s.ellipse(0,-58,46,15,'#c99a78'); s.path('M-56 -62C-56 -112 -26 -130 2 -130C32 -130 58 -110 56 -62C40 -46 -40 -46 -56 -62Z',cap); s.path('M20 -127C46 -118 58 -100 56 -62C48 -54 32 -51 14 -50C34 -74 36 -104 20 -127Z',cap2)
        for a,b,r in ((-26,-88,10),(2,-108,9),(14,-76,8),(-44,-68,6),(38,-92,7),(-10,-62,5)): s.ellipse(a,b,r,r*.78,'#fff4dc')
def acorn(x,y,k,rot):
    with s.at(x,y,k,rot): s.ellipse(8,12,34,13,'#1f6a58'); s.path('M-30 0C-30 -20 -8 -20 0 -19C24 -18 40 -6 44 0C40 8 22 20 0 20C-12 20 -30 18 -30 0Z','#d98a3d'); s.path('M44 0C40 8 22 20 0 20C-12 20 -26 18 -30 6C0 14 26 8 44 0Z','#a85f2b'); s.path('M4 -21C-20 -26 -38 -16 -38 0S-20 26 4 21C-4 8 -4 -8 4 -21Z','#7a4632'); s.path('M-38 -2H-50',stroke='#7a4632',sw=7); s.path('M8 -10Q22 -8 30 -2',stroke='#ffc98a',sw=4)
for x,y,z,r,q,k in ((92,535,1.55,20,'#ff7043','maple'),(118,236,1.4,-40,'#ffc92e','maple'),(1335,366,1.0,10,'#ffb52e','oak'),(1548,330,1.5,60,'#f2453d','maple'),(66,866,1.5,-70,'#ffc92e','maple'),(452,932,1.4,118,'#ff7043','maple'),(724,940,1.2,-20,'#ff9838','oak'),(972,938,1.5,40,'#ffc92e','maple'),(1536,560,1.2,-30,'#ff9838','oak'),(1010,18,1.1,20,'#ffb52e','oak'),(26,392,1.1,140,'#e8693a','oak'),(1212,962,1.1,-60,'#f2453d','maple')): leafshape(x,y,z,r,q,k)
for x,y,k in ((262,560,1.0),(196,724,.8),(1130,884,.9),(1448,150,.9),(1330,196,.8),(222,30,.9),(820,16,.8),(1500,478,.9),(30,700,1.0),(330,206,.8)): tuft(x,y,k)
for x,y,r,q in ((600,905,15,'#a7c4d6'),(632,914,9,'#c3b6e6'),(1390,300,14,'#a7c4d6'),(220,330,11,'#c3b6e6'),(1110,985,14,'#a7c4d6')): pebble(x,y,r,q)
for x,y,r in ((180,120,6),(204,136,5),(1410,250,6),(1388,262,5),(890,900,6),(866,912,5),(36,470,5),(560,956,5),(330,520,5)):   # small flowers
    for g in range(5): s.circle(x+r*1.05*cos(rad(72*g-90)),y+r*.8*sin(rad(72*g-90)),r*.72,'#fff6e0')
    s.circle(x,y,r*.6,'#ffc92e')
mushroom(1490,208,.92); mushroom(1546,222,.60,'#ff9838','#c9652c'); mushroom(34,150,.80,'#ff9838','#c9652c'); mushroom(84,164,.52); acorn(1210,176,.70,-24); acorn(118,676,.80,162)
def shade_on_ground():
    g=lambda p:G(*[a-b*p[2]/LS[2] for a,b in zip(p[:2],LS[:2])]); q='#0d4a4e'; s.raw('<g opacity=".42">')
    s.poly(hull([g(B(u,v,w)) for u,v in OUT for w in (BOT,HF)]+[g(B(*OUT[i],HB)) for i in (3,4,5,6,7,0)]),q)
    for k,(h,n,f,_) in SK.items():
        for a,b,r0,r1 in ((h,n,.5,.5),)+(((n,f,.42,.40),) if f else ()): s.poly(hull([g(add(m,(r*cos(t*pi/4),r*sin(t*pi/4),0))) for m,r in ((a,r0),(b,r1)) for t in range(8)]),q)
    s.raw('</g>')
shade_on_ground()

# ================================================================== legs
def jag(o,d,Lv,w,t,seed,n=4,amp=.42):
    """the rough end of a snapped leg at o, pointing along d: teeth of shell, a pale core"""
    q=random.Random(seed); d=norm(d); Lv=norm(sub(Lv,mul(d,dot(Lv,d)))); N=norm(cross(d,Lv)); N=N if N[2]>0 else mul(N,-1); C=[(-1,-1),(1,-1),(1,1),(-1,1)]; out=[]
    for i in range(4):
        (a,b),(e,f)=C[i],C[(i+1)%4]
        for j in range(n): z=j/n; out.append((a+(e-a)*z,b+(f-b)*z,amp*(q.uniform(.7,1) if (i*n+j)%2 else -.05)))
    W=lambda x,y,z,k=1:add(add(add(o,mul(Lv,x*w*k)),mul(N,y*t*k)),mul(d,z)); poly3([W(*p) for p in out],'#7484dc'); poly3([W(x,y,z*.35+.05,.80) for x,y,z in out],'#141a45'); poly3([W(x,y,z*.30+.10,.56) for x,y,z in out],'#ffe0a0'); return P(add(o,mul(d,.12)))
def wire(x,y,pts,col,sw=6):
    s.path(smooth([(x,y)]+[(x+a,y+b) for a,b in pts]),stroke=darken(col,.35),sw=sw+3); s.path(smooth([(x,y)]+[(x+a,y+b) for a,b in pts]),stroke=col,sw=sw); a,b=pts[-1]; s.circle(x+a,y+b,sw*.72,'#ffe9b0')
def draw_leg(k):
    hip,knee,foot,(dx,dy)=SK[k]; side=(-dy,dx,0); q=LEG[k][3]
    root=add(hip,mul((dx,dy,0),-.45)); drum(lerp(root,hip,.7),side,.52,.62,SH1,SH3,rings=((.62,SH0),(.36,'#f3c25a')))
    on=tube(hip,knee,side,.44,.38,.34,.30,SH2); poly3([on('top',.24,-.55),on('top',.76,-.55),on('top',.76,.55),on('top',.24,.55)],SH3)
    if foot:
        on=tube(knee,foot,side,.37,.21,.31,.19,SH2); poly3([on('top',.22,-.5),on('top',.62,-.5),on('top',.62,.5),on('top',.22,.5)],lighten(q,.12)); drum(add(foot,(0,0,-.06)),(0,0,1),.42,.20,SH0,'#39448c')
    else:
        d=norm((dx,dy,-.10)); e=add(knee,mul(d,.98)); tube(knee,e,side,.37,.34,.31,.29,SH2); x,y=jag(e,d,side,.34,.29,4)
        wire(x,y,[(20,-6),(34,-24),(28,-44)],'#ffd23f'); wire(x,y,[(14,12),(30,24),(50,20)],'#ff6a5a')
    drum(knee,side,.50,.52,q,lighten(q,.12),rings=((.58,SH0),(.30,'#ffffff')))
draw_leg('-x'); draw_leg('-y')

def level(W,k=1.0):
    """a spirit level that lies along the direction of the tilt; W(along, across, up) -> world. The bubble sits at the high end"""
    n=(1.65*k,.20*k,.62*k); V=[[W(i*n[0],j*n[1],h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for h in (0,n[2])]; lo,hi=V; solid([lo,hi]+[[lo[i],lo[(i+1)%4],hi[(i+1)%4],hi[i]] for i in range(4)],W(0,0,n[2]/2),'#ffd23f')
    f=lambda u,w:P(W(u*k,n[1]*1.02,w*k))
    def tub(ua,ub,w0,w1,col): r=(w1-w0)/2; m=(w0+w1)/2; s.poly([f(ub-r*.9+r*.9*cos(rad(g)),m+r*sin(rad(g))) for g in range(-90,91,18)]+[f(ua+r*.9+r*.9*cos(rad(g)),m+r*sin(rad(g))) for g in range(90,271,18)],col)
    tub(-1.02,1.02,.10,.54,'#0f4f4a'); tub(-.95,.95,.15,.49,'#8ff04a'); tub(-.92,-.30,.20,.45,'#f8ffe8'); tub(-.84,-.52,.33,.41,'#ffffff'); [s.line(*f(u,.12),*f(u,.52),'#0f4f4a',5*k**.6) for u in (-.34,.34)]
# ================================================================== the room inside
FL1,FL2='#d98a4a','#e8a25a'
poly3([B(u,v,0) for u,v in INN],FL1)
for i,cc in {3:'#e2a860',4:'#efb973',5:'#f7cf90',6:'#ffe3ad',7:'#e9c48a'}.items():
    a,b=INN[i],INN[(i+1)%8]; poly3([B(*a,0),B(*b,0),B(*b,HB),B(*a,HB)],cc)
I_=A_-WT
for k in (-2,0,2): poly3([B(-I_,k-.5,0),B(I_,k-.5,0),B(I_,k+.5,0),B(-I_,k+.5,0)],FL2)
wl=lambda v,w,d=0:B(-I_+d,v,w)                                         # a point on the back-left wall
wr=lambda u,w,d=0:B(u,-I_+d,w)                                         # a point on the back-right wall
for k in range(-3,3): poly3([wl(k+.05,0),wl(k+.5,0),wl(k+.5,HB),wl(k+.05,HB)],'#e8ad64')
poly3([wl(-3.05,0),wl(3.05,0),wl(3.05,.34),wl(-3.05,.34)],'#c9793f'); poly3([wr(-3.05,0),wr(3.05,0),wr(3.05,.34),wr(-3.05,.34)],'#e59a57')
poly3([B(-I_,-3.05,.005),B(-I_,3.05,.005),B(-I_+.5,3.05,.005),B(-I_+.5,-3.05,.005)],'#c4733a')
# violet curtain on the back-right wall
def curtain(u0,u1,n,w1,w0=.12):
    line3([wr(u0-.25,w1+.10,.2),wr(u1+.25,w1+.10,.2)],'#a86a1c',13); line3([wr(u0-.25,w1+.13,.2),wr(u1+.25,w1+.13,.2)],'#ffc93d',7)
    for i in range(n):
        a,b=u0+(u1-u0)*i/n,u0+(u1-u0)*(i+1)/n; m=(a+b)/2
        poly3([wr(a,w1,.25),wr(m,w1,.25),wr(m,w0,.25),wr(a,w0+.08,.25)],'#a673ff'); poly3([wr(m,w1,.25),wr(b,w1,.25),wr(b,w0+.08,.25),wr(m,w0,.25)],'#7a45d6')
curtain(-2.6,3.0,14,3.08,.24)

# ------------------------------------------------------------------ body plans made of blocks
def blocks(o,rx,ry,body,limbs,k=1,rot=0,quiet=.12):
    """a flat body plan: o = world place of its body centre; rx,ry = world directions of its own right and down; limbs = [(x0,y0,x1,y1,colour)] in its own units"""
    c0,s0=cos(rad(rot)),sin(rad(rot)); th=norm(cross(rx,ry)); dim=lambda q:mix(q,'#c98a55',quiet)
    W=lambda x,y:add(o,add(mul(rx,k*(x*c0-y*s0)),mul(ry,k*(x*s0+y*c0)))); J=[]
    for x0,y0,x1,y1,q in limbs: A,Z=W(x0,y0),W(x1,y1); J.append((near(lerp(A,Z,.5)),A,Z,q))
    J.append((near(o)+.2,None,None,GRN)); J.sort(key=lambda j:j[0])
    for _,A,Z,q in J:
        if A is None: tube(W(0,-body),W(0,body),sub(W(1,0),W(0,0)),body*k,body*k,.17*k,.17*k,dim(GRN)); continue
        tube(lerp(A,Z,.05),lerp(A,Z,.95),norm(cross(sub(Z,A),th)),.135*k,.135*k,.12*k,.12*k,dim(q))
    for _,A,Z,q in J:
        if A is not None: x,y=P(add(A,(.13,0,0))); s.circle(x,y,.085*k*K(A),SH0)
Y2,B2,R2,V2=YEL,BLU,RED,VIO
RIVALS={
 'curl':[(0,.34,-.10,.98,Y2),(-.10,.98,-.78,1.08,Y2),(-.78,1.08,-.98,1.72,B2),(-.98,1.72,-.44,2.16,B2),(-.44,2.16,.30,2.10,R2),(.30,2.10,.62,1.48,R2),(.62,1.48,1.10,1.00,V2),(1.10,1.00,.92,.30,V2)],
 'tree':[(0,.34,0,.92,V2),(0,.92,-.66,1.24,Y2),(-.66,1.24,-1.08,1.78,Y2),(-.66,1.24,-.42,1.92,V2),(0,.92,.66,1.24,B2),(.66,1.24,1.08,1.78,B2),(0,.92,.10,1.56,R2),(.10,1.56,.34,2.16,R2)],
 'squid':[(-.30,.30,-.92,.80,R2),(-.92,.80,-1.08,1.50,R2),(-.11,.34,-.38,1.02,B2),(-.38,1.02,-.40,1.72,B2),(.11,.34,.32,1.02,Y2),(.32,1.02,.38,1.72,Y2),(.30,.30,.92,.78,V2),(.92,.78,1.08,1.48,V2)]}
RAIL=lambda v:B(-2.95,v,3.22)
def hang(v,name,k=1,rot=0):
    """a plan on a clothes hanger: it hangs plumb although the room leans"""
    r=RAIL(v); rx,ry=(0,-1,0),(0,0,-1); g=lambda x,y:add(r,add(mul(rx,x),mul(ry,y)))
    for col,hk,sw in (('#8a4a24','#8390c8',12),('#ffe0a0','#e4eafc',6.5)):
        s.path(pd([P(g(.15*cos(rad(t_)),-.06+.17*sin(rad(t_)))) for t_ in range(-190,40,20)]+[P(g(0,.14)),P(g(0,.22))]),stroke=hk,sw=sw-2); s.path(pd([P(g(0,.22)),P(g(.74,.54)),P(g(-.74,.54))])+'Z',stroke=col,sw=sw)
    for x in (-.28,.28): line3([g(x,.54),g(x,.74)],'#8390c8',5)
    blocks(g(0,.54+.20+.34*k),rx,ry,.34,RIVALS[name],k,rot)
line3([RAIL(3.3),RAIL(-3.2)],'#7a3f20',17); line3([add(RAIL(3.3),(0,0,.05)),add(RAIL(-3.2),(0,0,.05))],'#f0b25f',6)
hang(-2.30,'tree'); hang(-.06,'curl'); hang(2.18,'squid')

# ------------------------------------------------------------------ rug, stand, and the plan that fits
RUG=(.85,.95)
for r,q in ((2.62,'#c9463f'),(2.48,'#fff1cf'),(2.18,'#ffd98f'),(2.0,'#fff6df')): poly3([B(RUG[0]+r*cos(2*pi*i/40),RUG[1]+r*sin(2*pi*i/40),.01) for i in range(40)],q)
PK=.345; PO=B(RUG[0],RUG[1],1.40); T=lambda p:add(PO,mul(sub(p,O),PK))   # robot -> plan
e1,e2,e3=Bv(1,0,0),Bv(0,1,0),Bv(0,0,1); m=A_*PK*.62; F=lambda u,v,w:add(PO,add(add(mul(e1,u),mul(e2,v)),mul(e3,w)))
def on_floor(p): w=dot(sub(p,O),e3); return P(sub(p,mul(LS,(w-.02)/dot(LS,e3))))
lo,hi=[[F(a*m,b*m,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))] for z in (-.42,.20)]
def plan_parts(k):
    """the bars of one leg of the plan: [(from, to, half width, half thickness)], and its joints"""
    hip,knee,foot,_=SK[k]; h,n=T(hip),T(knee); hh=lerp(T(O),h,.66); hh=(hh[0],hh[1],h[2]); ft=foot and T(foot)
    return ([(lerp(n,ft,.10),ft,.20,.17)] if foot else [])+[(lerp(hh,n,.12),lerp(hh,n,.94),.27,.22)],hh,n
def corners(A,Z,w,t_,k):
    dx,dy=SK[k][3]; d=norm(sub(Z,A)); Lv=(-dy,dx,0); N=norm(cross(d,Lv)); return [add(q,add(mul(Lv,i*w),mul(N,j*t_))) for q in (A,Z) for i in (-1,1) for j in (-1,1)]
for u,v,h,q in ((-.95,-3.02,.62,CORAL),(-.40,-3.02,.50,'#2cc5b2'),(-.78,-2.45,.42,'#ff6fae')):    # spools of thread
    drum(B(u,v,.05),e3,.30,.05,'#c98a4a','#f2bd78'); drum(B(u,v,.10+h/2),e3,.22,h/2,q); [line3([add(B(u,v,.16+j*h/4),(.23*cos(rad(g)),.23*sin(rad(g)),0)) for g in range(-20,111,26)],darken(q,.25),3) for j in range(4)]; drum(B(u,v,.15+h),e3,.30,.05,'#c98a4a','#f2bd78',rings=((.3,'#7a4a24'),))
s.raw('<g opacity=".24">'); s.poly(hull([on_floor(p) for p in lo+hi]),'#5a2a12')
for k in SK:
    bars=plan_parts(k)[0]; bars[-1]=(T(O),)+bars[-1][1:]; [s.poly(hull([on_floor(p) for p in corners(*q,k)]),'#5a2a12') for q in bars]
s.raw('</g>')
drum(B(*RUG,.07),e3,.62,.07,'#c98a2e','#ffd166'); line3([B(*RUG,.14),PO],'#b87a24',15); line3([B(RUG[0],RUG[1]+.02,.14),PO],'#ffd98a',5)
EDGE='#fff6df'                                                         # a pale outline lifts the plan off the rivals behind it
for k in SK: [s.poly(hull([P(p) for p in corners(*q,k)]),EDGE,stroke=EDGE,sw=11) for q in plan_parts(k)[0]]
s.poly(hull([P(p) for p in lo+hi]),EDGE,stroke=EDGE,sw=11)
def plan_leg(k):
    bars,hh,n=plan_parts(k); dx,dy=SK[k][3]; q=LEG[k][3]
    for i,(A,Z,w,t_) in enumerate(bars):
        if i==len(bars)-1: ball(hh,.13,SH0)
        tube(A,Z,(-dy,dx,0),w,w,t_,t_,q)
    if len(bars)>1: ball(n,.13,SH0)
plan_leg('-x'); plan_leg('-y')
solid([lo,hi]+[[lo[i],lo[(i+1)%4],hi[(i+1)%4],hi[i]] for i in range(4)],PO,GRN)
level(lambda u,v,w:F(u,v+.02,.20+w),.46)
plan_leg('y')

# ------------------------------------------------------------------ Chip, the tailor: a thimble for a hat, both hands on the scissors
ZC=186; kc=ZC/200; PX,PY=1102,519; CXc,CYc=PX,PY-.825*ZC; CUT=P(T(SK['x'][1]))
s.ellipse(PX+2,PY+3,92,14,'#a5592f',opacity=.55)
SR,SO,SK_=21,15,.94; sx,sy=CUT[0]+4+70*sin(rad(SR)),CUT[1]-70*cos(rad(SR))   # tilt, opening, size and pivot of the scissors
def half(e):
    """one half of the scissors; e=1: ring on the right, blade on the left (in front)"""
    A,B2_=('#12b3a6','#7ff0dc') if e>0 else ('#0b827f','#3fc4b6')
    with s.at(sx,sy,SK_,SR+e*SO):
        s.path(f'M{-10*e} -8L{-3*e} -70H{17*e}L{12*e} -6Z',A); s.path(f'M{7*e-28} -102a28 35 0 1 0 56 0a28 35 0 1 0 -56 0ZM{7*e-14} -102a14 20 0 1 1 28 0a14 20 0 1 1 -28 0Z',A); s.path(f'M{7*e-20} -112a21 26 0 0 1 12 -16',stroke=B2_,sw=5)
        s.path(f'M{-13*e} -16C{-21*e} 24 {-19*e} 92 {7*e} 138L{11*e} -12Z','#f6f9ff' if e>0 else '#aebbe2'); s.path(f'M{11*e} -12L{7*e} 138C{1*e} 108 {-1*e} 50 {2*e} -13Z','#c7d2f0' if e>0 else '#8391c6')
def ringpos(e): a=rad(SR+e*SO); x,y=7*e*SK_,-102*SK_; return sx+x*cos(a)-y*sin(a),sy+x*sin(a)+y*cos(a)
la,ra=ringpos(-1),ringpos(1)
s.chip(CXc,CYc,ZC,color=YEL,shoes=CORAL,mood='happy',arms=False,shadow=False,look=(-6,6))
with s.at(CXc,CYc,kc):                                                  # the thimble
    s.path('M-46 -98L-38 -150Q-35 -168 0 -168T38 -150L46 -98Z','#e6ebfb'); s.path('M14 -167Q35 -165 38 -150L46 -98H18C24 -122 24 -148 14 -167Z','#a5b1dc')
    for j,(n,w) in enumerate(((4,17),(5,16),(5,17.5))):
        for i in range(n): s.circle((i-(n-1)/2)*w,-151+j*16,3.8,'#7583bf')
    s.rect(-54,-112,108,18,'#f6f8ff',r=8); s.path('M20 -112H46a8 8 0 0 1 8 8v2a8 8 0 0 1 -8 8H16Z','#b9c4e8')
for q,w,dy in ((mix(YEL,'#7a4a12',.42),17,5),(darken(YEL,.12),17,0)):       # the arm on the right folds across the belly; a thin shadow lifts it off the body
    s.path(f'M{f1(CXc+.50*ZC)} {f1(CYc+.16*ZC+dy)}C{f1(CXc+.44*ZC)} {f1(CYc+.52*ZC+dy)} {f1(CXc+.06*ZC)} {f1(CYc+.56*ZC+dy)} {f1(ra[0]+6)} {f1(ra[1]+4+dy)}',stroke=q,sw=w*kc)
half(-1); plan_leg('x'); half(1); s.circle(sx,sy,8.5,'#ffd23f'); s.circle(sx-2,sy-2,3,'#fff3c0')
s.path(f'M{f1(CXc-.46*ZC)} {f1(CYc+.14*ZC)}C{f1(CXc-.66*ZC)} {f1(CYc-.20*ZC)} {f1(CXc-.92*ZC)} {f1(CYc-.20*ZC)} {f1(la[0])} {f1(la[1])}',stroke=darken(YEL,.12),sw=17*kc)
def grip(x,y,k,rot):
    """a glove closed round the handle"""
    with s.at(x,y,k,rot):
        s.circle(4,1,16.5,'#ffffff'); s.path('M-4 16a16.5 16.5 0 0 0 23 -10',stroke='#d9d3ee',sw=5)
        for v in (-11,-3.8,3.4,10.4): s.rect(-16,v-3.8,24,7.6,'#ffffff',r=3.8)
        for v in (-7.4,-.2,6.9): s.line(-12,v,4,v,'#cfc6ea',2.4)
grip(*ra,1.04,28); grip(*la,1.04,-4)
# the piece that has just been cut off
def floor_at(px,py,w=.17):
    u=v=0.0
    for _ in range(60): a,b=P(B(u,v,w)); ex,ey=(px-a)/S,(py-b)/S/SE; u+=(ex+ey)*Q*.6; v+=(ey-ex)*Q*.6
    return B(u,v,w)
a,b=floor_at(948,622),floor_at(872,640); x,y=P(lerp(a,b,.5)); d=norm(sub(b,a)); s.poly([(x+9,y+12) for x,y in hull([P(add(z,mul(cross(d,e3),e*.2))) for z in (a,b) for e in (-1,1)])],'#dcb77c'); tube(a,b,cross(d,e3),.20,.20,.17,.17,BLU)

# ================================================================== outer walls of the robot
def ht(i,t):
    """height of the cut at fraction t of side i"""
    e=lambda z: z*z*(3-2*z)
    if i==0: return HF+(HB-HF)*(1-e(min(1,t/.34)))
    if i==2: return HF+(HB-HF)*e(max(0,(t-.66)/.34))
    return HF if i==1 else HB
def side_pts(i,n=14):
    a,b=OUT[i],OUT[(i+1)%8]; c1,d=INN[i],INN[(i+1)%8]; r=[]
    for j in range(n+1): t=j/n; h=ht(i,t); r.append((B(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,h),B(c1[0]+(d[0]-c1[0])*t,c1[1]+(d[1]-c1[1])*t,h)))
    return r
def fp(i,t,w): a,b=OUT[i],OUT[(i+1)%8]; return B(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,w)
for i in (0,1,2):
    a,b=OUT[i],OUT[(i+1)%8]; p=side_pts(i); n=Bv(a[0]+b[0],a[1]+b[1],0); poly3([B(*a,BOT),*[q[0] for q in p],B(*b,BOT)],sh(SH2,n)); poly3([B(*a,BOT),B(*a,BOT+.22),B(*b,BOT+.22),B(*b,BOT)],sh(SH1,n))
def quadf(i,t0,t1,w0,w1,col): poly3([fp(i,t0,w0),fp(i,t1,w0),fp(i,t1,w1),fp(i,t0,w1)],col)
quadf(2,.71,.93,-.62,.62,'#2f3b86'); quadf(2,.71,.93,.56,.62,'#6b7bd8'); [quadf(2,.745,.895,w,w+.14,SH0) for w in (-.42,-.10,.22)]
quadf(0,.07,.29,-.62,.62,'#202862'); quadf(0,.07,.29,.56,.62,'#4a57a6'); [quadf(0,.105,.255,w,w+.14,'#141a45') for w in (-.42,-.10,.22)]
for i,t in ((2,.36),(2,.64),(2,.965),(0,.035),(0,.36),(0,.64)): x,y=P(fp(i,t,BOT+.45)); s.ellipse(x,y,5,6,'#6b7bd8' if i==2 else '#4a57a6')
# the face: closed eyes round the front corner
V0,V1=-.74,.42
poly3([fp(2,.30,-.40),fp(2,.30,.08),fp(2,.255,V1),fp(2,0,V1),fp(1,0,V1),fp(0,.745,V1),fp(0,.70,.08),fp(0,.70,-.40),fp(0,.745,V0),fp(1,0,V0),fp(2,0,V0),fp(2,.255,V0)],'#10153c')
def eye(i,t0,e):
    a=lambda g,r=1: fp(i,t0+.070*r*cos(rad(g)),.06-.30*r*sin(rad(g))); line3([a(g) for g in range(8,175,12)],'#7dffcf',10)
    for g in ((22,60,100) if e>0 else (158,120,80)): line3([a(g),a(g,1.42)],'#7dffcf',6)
eye(2,.150,1); eye(0,.850,-1)
line3([fp(1,.5+.30*cos(rad(g)),-.30-.16*sin(rad(g))) for g in range(8,175,15)],'#7dffcf',7)
for i in range(8):
    p=side_pts(i,14 if i in (0,2) else 1); poly3([q[0] for q in p]+[q[1] for q in p[::-1]],CORAL if i in (0,1,2) else lighten(CORAL,.18)); line3([lerp(*q,.24) for q in p],'#ffb08f',4)

# ------------------------------------------------------------------ a bubble level on the rim: the bubble runs to the high side
level(lambda u,v,w:B(-.10+u,-A_+WT/2+v,HB+w))

draw_leg('y'); draw_leg('x')
# ================================================================== the piece of leg on the ground
a,b=(*gpt(1432,878),.30),(*gpt(1524,768),.24); d=norm(sub(b,a)); sd=norm(cross(d,(0,0,1)))
s.poly([(x+16,y+16) for x,y in hull([P(add(z,mul(sd,e*r))) for z,r in ((a,.42),(b,.46)) for e in (-1,1)])],'#17614f')
drum(add(b,mul(d,.05)),d,.42,.20,SH0,'#39448c',rings=((.55,'#10153c'),)); on=tube(a,b,sd,.35,.22,.30,.20,SH2); poly3([on('top',.20,-.5),on('top',.66,-.5),on('top',.66,.5),on('top',.20,.5)],lighten(BLU,.12))
x,y=jag(a,mul(d,-1),sd,.35,.30,9); wire(x,y,[(-18,2),(-30,16),(-22,34)],'#ffd23f'); wire(x,y,[(-12,-10),(-30,-18),(-46,-8)],'#ff6a5a')
for x,y,z,q in ((1366,806,18,'#fff3b0'),(1396,926,12,'#ffd23f'),(1340,950,9,'#fff3b0')): star4(x,y,z,q)

# ================================================================== a chickadee looks up at the closed eyes
def chickadee(x,y,k,flip=False):
    with s.at(x,y,k,0,flip):
        s.ellipse(14,3,46,10,'#17614f'); s.path('M-6 -14L-9 2M10 -14L12 2',stroke='#3a3560',sw=5); s.path('M-16 3H2M4 3H22',stroke='#3a3560',sw=5)
        s.path('M-30 -34L-84 -14L-78 -4L-24 -18Z','#4c5f9e'); s.path('M-36 -30C-44 -62 -20 -92 12 -90C40 -88 50 -56 38 -32C28 -12 -24 -6 -36 -30Z','#fff3dc'); s.path('M-30 -22C-10 -8 24 -8 38 -32C42 -42 43 -52 41 -60C34 -36 4 -24 -30 -22Z','#f3b98c')
        s.path('M-46 -32C-40 -62 -14 -70 4 -58C4 -38 -14 -22 -58 -16Z','#7d92cf'); s.path('M-46 -32C-40 -50 -24 -58 -10 -56C-16 -40 -30 -30 -46 -26Z','#a9b9e6'); s.path('M-50 -21C-30 -26 -12 -36 0 -50',stroke='#4c5f9e',sw=4)
        s.path('M-2 -98C-2 -122 20 -134 38 -126C54 -118 56 -98 48 -88C36 -74 4 -76 -2 -98Z','#ffffff'); s.path('M-6 -92C-8 -122 16 -138 38 -130C52 -124 56 -110 53 -100C36 -106 16 -104 -6 -92Z','#1d2350'); s.path('M52 -92C48 -80 40 -72 28 -72C34 -82 42 -90 52 -92Z','#1d2350'); s.path('M52 -109L69 -106L53 -98Z','#3a3560'); s.circle(37,-112,5.4,'#ffffff'); s.circle(38.5,-113,3,'#0b0e2a')
chickadee(566,884,.98)

# ================================================================== words
s.tag(366,66,'body plans to try on',fill='#ffffff',size=42,color=INK)
s.tag(1268,66,'feel the tilt',fill='#ffffff',size=42,color=INK)
s.tag(1432,664,'broken leg',fill='#ffffff',size=42,color=INK)
def fit(x,y,t_,size=36):
    """a yellow costume tag on a string"""
    w=text_w(t_,size,700)+98; h=size*1.66
    for dx,dy,q,o in ((4,8,NIGHT,.25),(0,0,YEL,None)): s.path(f'M{f1(x-w/2+22+dx)} {f1(y-h/2+dy)}H{f1(x+w/2-12+dx)}a12 12 0 0 1 12 12V{f1(y+h/2-12+dy)}a12 12 0 0 1 -12 12H{f1(x-w/2+22+dx)}L{f1(x-w/2+dx)} {f1(y+h/2-20+dy)}V{f1(y-h/2+20+dy)}Z',q,opacity=o)
    s.circle(x-w/2+9,y,4.5,'#8a5a10'); s.circle(x-w/2+37,y,18,'#17805f'); s.path(f'M{f1(x-w/2+28)} {y+1}l7 8l13 -16',stroke='#ffffff',sw=6.5); s.label(x+25,y,t_,size=size,color=INK)
s.path('M622 566Q596 590 612 624',stroke='#8a4a24',sw=4); fit(714,630,'best fit')
s.save('/home/user/sky-book/art/vermont-bongard-2.svg')
