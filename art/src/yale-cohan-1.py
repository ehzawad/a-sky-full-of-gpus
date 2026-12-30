import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import itertools

s=Scene('yale-cohan-1','cobalt',title='Islands of words, joined by bridges',
  desc='A wide river at sunrise, seen from above. At the left, six islands are tangled in fifteen bridges, one for every pair. A long chain of islands curves across the rest of the river, with one short bridge from each island to the next. A golden tower with a question mark stands on one island, and a golden rope bridge runs from it to every island of the chain. Chip, in a hard hat, lowers the last plank into a bridge.')
c=s.c; R=random.Random(5)
INK='#0b1b57'; CREAM='#fff6df'; GOLD='#ffd83d'; GOLD2='#f7b321'; GOLD3='#c97a10'; CORAL='#ff5d5d'; MINT='#23d3a3'
SHADE='#0c4f58'                                       # flat shadow on grass

# =================================================================== the river plain: size and flatness by picture row
YH=100
def k(y): return 74*(max(1,y-YH)/900)**.92            # one ground unit in picture units
def fl(y): return .62*(max(1,y-YH)/900)**.40          # how flat a circle on the ground looks

# =================================================================== small helpers
def P(pts,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if close else '')
def segs(p):
    """closed smooth curve through points: list of bezier segments (c1,c2,end), segment i starts at p[i]"""
    n=len(p); out=[]
    for i in range(n):
        a,b,d,e=p[i-1],p[i],p[(i+1)%n],p[(i+2)%n]
        out.append(((b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6),(d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6),d))
    return out
def sg(z,dy=0): return ''.join(f'C{f1(a[0])} {f1(a[1]+dy)} {f1(b[0])} {f1(b[1]+dy)} {f1(e[0])} {f1(e[1]+dy)}' for a,b,e in z)
def blob(cx,cy,rx,ry,seed=0,wob=.06,n=12):
    q=random.Random(f'b{seed}'); return [(cx+rx*math.cos(2*math.pi*i/n)*(1+q.uniform(-wob,wob)),cy+ry*math.sin(2*math.pi*i/n)*(1+q.uniform(-wob,wob))) for i in range(n)]
def closed(p,dy=0): z=segs(p); return f'M{f1(p[0][0])} {f1(p[0][1]+dy)}'+sg(z,dy)+'Z'
def skirt(p,h,a=0,b=None):
    """the side of a flat slab whose top outline is p (12 points, first at the right end); a,b = which part of the lower half"""
    z=segs(p); n=len(p)//2; b=n if b is None else b; r,l=p[a],p[b]; return f'M{f1(r[0])} {f1(r[1])}V{f1(r[1]+h)}'+sg(z[a:b],h)+f'V{f1(l[1])}Z'
def grow(p,cx,cy,a,b,dx=0,dy=0): return [(cx+(x-cx)*a+dx,cy+(y-cy)*b+dy) for x,y in p]
def vgrad(stops,x2=0,y2=1):
    i=s._id(); s.defs.append(f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}">'+''.join(f'<stop offset="{o}%" stop-color="{q}"/>' for o,q in stops)+'</linearGradient>'); return f'url(#{i})'
def sym(name,draw):
    """draw something once around 0,0 and keep it for <use>"""
    n=len(s.out); draw(); s.defs.append(f'<g id="yc1-{name}">'+''.join(s.out[n:])+'</g>'); del s.out[n:]
def use(name,x,y,z=1,flip=False): s.raw(f'<use href="#yc1-{name}" transform="translate({f1(x)} {f1(y)}) scale({"-" if flip else ""}{z:.3f} {z:.3f})"/>')

# =================================================================== plants (100 units tall, foot at 0,0)
def _round(col):
    s.ellipse(12,0,34,8,SHADE,opacity=.45); s.rect(-5,-36,10,38,'#8a4b35'); s.circle(0,-62,34,darken(col,.24)); s.circle(-4,-66,29,col); s.circle(-12,-76,13,lighten(col,.28))
def _pine(col):
    s.ellipse(9,0,26,7,SHADE,opacity=.45); s.rect(-5,-20,10,20,'#8a4b35')
    for a,b,w in ((14,58,52),(38,80,42),(60,102,31)): s.poly([(-w/2,-a),(0,-b),(w/2,-a)],col); s.poly([(0,-b),(w/2,-a),(w*.08,-a)],darken(col,.26))
def _bush(col): s.ellipse(6,0,40,8,SHADE,opacity=.45); s.path('M-36 0a18 18 0 0 1 6 -30a22 22 0 0 1 38 -8a18 18 0 0 1 28 14a13 13 0 0 1 2 24Z',darken(col,.22)); s.path('M-30 -4a14 14 0 0 1 5 -22a18 18 0 0 1 30 -6a13 13 0 0 1 14 20q-8 10 -49 8Z',col)
for n,q in (('g','#1fb673'),('t','#18a08a'),('y','#ffb52e'),('p','#ff7fb0')): sym('r'+n,lambda q=q:_round(q))
for n,q in (('g','#12966a'),('t','#0f8f86')): sym('p'+n,lambda q=q:_pine(q))
for n,q in (('g','#28b86c'),('p','#ff86b4')): sym('b'+n,lambda q=q:_bush(q))

# =================================================================== islands
def island(x,y,r,seed=0,f=None,g=('#93ea6e','#55d06c','#2ba866'),h=None,wob=.06):
    f=f or fl(y); ry=r*f; h=h or r*.18; p=blob(x,y,r,ry,seed,wob)
    s.path(closed(grow(p,x,y,1.17,1.24,0,h*1.2)),'#8fc6ff',opacity=.38); s.path(closed(grow(p,x,y,1.065,1.09,0,h*1.12)),'#eaf6ff')
    s.path(skirt(p,h),'#e39a58'); s.path(skirt(p,h,0,3),'#b96d3f'); s.path(closed(p),'#ffe6ae')
    s.path(closed(grow(p,x,y,.91,.88,0,-r*.012)),g[2]); s.path(closed(grow(p,x,y,.86,.80,-r*.018,-ry*.06)),g[1]); s.path(closed(grow(p,x,y,.64,.54,-r*.11,-ry*.18)),g[0])

# =================================================================== a small house seen from above at a slant
def house(x,y,u,roof,wall='#fff4de',flip=False,L=1.45,W=1.15,H=.80,G=.72,door='#8a4632',chim=True,lit='#ffd45c'):
    """x,y = foot of the corner nearest to us, u = picture units per house unit"""
    q=-1 if flip else 1; l=(-W*.80*q,-W*.36); r=(L*.84*q,-L*.31); A=(l[0]/2,l[1]/2-H-G)
    pt=lambda a,b=0: (x+a*u,y+b*u); dim=mix(wall,'#6a6fd6',.38); W1,W2=(wall,dim) if not flip else (dim,wall); rf=roof if not flip else lighten(roof,.14)
    wl=lambda a,v: pt(l[0]*a,l[1]*a-v); wr=lambda a,v: pt(r[0]*a,r[1]*a-v); fine=u>26
    z=r if not flip else l; z0=(0,0) if not flip else (0,0); s.poly([pt(0,0),pt(.58,.20),pt(z[0]+.58,z[1]+.20),pt(z[0],z[1])] if not flip else [pt(r[0],r[1]),pt(0,0),pt(.58,.20),pt(l[0]+.58,l[1]+.20),pt(l[0],l[1])],SHADE,opacity=.42)
    s.poly([wl(0,0),wl(1,0),wl(1,H),pt(*A),wl(0,H)],W1); s.poly([wr(0,0),wr(1,0),wr(1,H),wr(0,H)],W2)
    if fine:
        s.poly([wl(.33,0),wl(.67,0),wl(.67,.50),wl(.5,.62),wl(.33,.50)],door); s.circle(*wl(.5,H+G*.34),u*.10,lit)
        for a in (.14,.57): s.poly([wr(a,.22),wr(a+.29,.22),wr(a+.29,.60),wr(a,.60)],lit); b0,b1=wr(a+.145,.22),wr(a+.145,.60); s.path(P([b0,b1],False),stroke=W2,sw=f1(u*.05),cap='butt')
    ov=.10; e=(A[0]+(0-A[0])*1.16,A[1]+(-H-A[1])*1.16); el=(A[0]+(l[0]-A[0])*1.16,A[1]+(l[1]-H-A[1])*1.16); b=lambda z,m: (z[0]+r[0]*m,z[1]+r[1]*m)
    if chim: z=b(A,.72); s.poly([pt(z[0]-.11,z[1]+.25),pt(z[0]-.11,z[1]-.30),pt(z[0]+.11,z[1]-.30),pt(z[0]+.11,z[1]+.25)],'#d8604f'); s.poly([pt(z[0]+.02,z[1]+.25),pt(z[0]+.02,z[1]-.30),pt(z[0]+.11,z[1]-.30),pt(z[0]+.11,z[1]+.25)],'#a8423f'); s.poly([pt(z[0]-.16,z[1]-.28),pt(z[0]+.16,z[1]-.28),pt(z[0]+.16,z[1]-.39),pt(z[0]-.16,z[1]-.39)],'#fff1d6')
    s.poly([pt(*b(A,-ov)),pt(*b(e,-ov)),pt(*b(e,1+ov*.6)),pt(*b(A,1+ov*.6))],rf)
    if fine:
        for m in (.36,.68): z=lambda t,m=m: (A[0]+(e[0]-A[0])*m+r[0]*t,A[1]+(e[1]-A[1])*m+r[1]*t); s.path(P([pt(*z(-ov)),pt(*z(1+ov*.6))],False),stroke=darken(rf,.15),sw=f1(u*.05),cap='butt')
    t=.11; s.poly([pt(*b(A,-ov)),pt(*b(e,-ov)),pt(b(e,-ov)[0],b(e,-ov)[1]+t),pt(b(A,-ov)[0],b(A,-ov)[1]+t)],lighten(roof,.42)); s.poly([pt(*b(A,-ov)),pt(*b(el,-ov)),pt(b(el,-ov)[0],b(el,-ov)[1]+t),pt(b(A,-ov)[0],b(A,-ov)[1]+t)],lighten(roof,.58))

# =================================================================== wooden bridges
WOOD=('#ffc680','#f5ab5f','#a4572b','#6f3823')           # plank, plank 2, beam, gap
def bridge(p,q,w=None,arch=0,n=None,rails='#ffffff',wood=WOOD,f=None,shadow=True,rh=.55):
    """a plank bridge between two picture points. w = width in ground units, arch = rise in picture units"""
    (x1,y1),(x2,y2)=p,q; f=f or fl((y1+y2)/2); w=w or .66; dx,dy=x2-x1,y2-y1; gx,gy=dx,dy/f; L=math.hypot(gx,gy); nx,ny=-gy/L,gx/L*f
    if ny<0 or (abs(ny)<.05 and nx<0): nx,ny=-nx,-ny                                  # n points to the side nearest to us
    hw=lambda t: w*k(y1+dy*t)/2
    C=lambda t: (x1+dx*t,y1+dy*t-4*arch*t*(1-t)); E=lambda t,m,up=0: (C(t)[0]+nx*hw(t)*m,C(t)[1]+ny*hw(t)*m-up)
    T=[i/12 for i in range(13)]; kk=k((y1+y2)/2); th=.14*kk; n=n or max(4,int(L/(kk*.30)))
    if shadow: s.poly([(x1+dx*t+nx*hw(t)*m+kk*.10,y1+dy*t+ny*hw(t)*m+kk*.24) for m,TT in ((-1,T),(1,T[::-1])) for t in TT],'#143a9e',opacity=.38)
    np_=max(2,int(L/(kk*.85))); pt=[i/np_ for i in range(np_+1)]
    def rail(m):
        if not rails: return
        up=rh*kk; rc=rails if m>0 else mix(rails,'#5b7fe0',.32)
        s.path(''.join(P([E(t,m),E(t,m,up)],False) for t in pt),stroke=rc,sw=f1(kk*.095),cap='butt'); s.path(P([E(t,m,up) for t in T],False),stroke=rc,sw=f1(kk*.105))
    rail(-1)
    s.poly([E(t,1) for t in T]+[(a,b+th) for a,b in [E(t,1) for t in T[::-1]]],wood[2]); s.poly([E(t,-1) for t in T]+[E(t,1) for t in T[::-1]],wood[3])
    d=['','']
    for i in range(n): a,b=(i+.09)/n,(i+.91)/n; d[i%2]+=P([E(a,-1),E(b,-1),E(b,1),E(a,1)])
    s.path(d[0],wood[0]); s.path(d[1],wood[1]); rail(1); return rail

ax,ay=1165,600                                        # foot of the tower
# =================================================================== golden rope bridges
def post(x,y,u):
    s.ellipse(x+u*.14,y+u*.02,u*.27,u*.09,SHADE,opacity=.5); s.rect(x-u*.10,y-u*.95,u*.20,u*.97,GOLD); s.rect(x+u*.02,y-u*.95,u*.08,u*.97,GOLD2); s.circle(x,y-u*1.02,u*.20,GOLD2); s.circle(x-u*.03,y-u*1.05,u*.155,GOLD); s.circle(x-u*.07,y-u*1.1,u*.055,'#fff6c4')
def ball(x,y,u): s.circle(x,y,u*.20,GOLD2); s.circle(x-u*.03,y-u*.03,u*.155,GOLD); s.circle(x-u*.07,y-u*.08,u*.055,'#fff6c4')
def rope(a,b,wa,wb,sag,foot):
    """rope bridge from the tower a to the post b; wa, wb = size at the two ends; foot = foot of the post, which gives the direction on the ground"""
    gx,gy=foot[0]-ax,(foot[1]-ay)/.5; L=math.hypot(gx,gy); vx,vy=-gy/L,gx/L*.5
    if vy<0 or (abs(vy)<.05 and vx<0): vx,vy=-vx,-vy
    W=lambda t: wa+(wb-wa)*t; hw=.24
    C=lambda t,m=0,up=0: (a[0]+(b[0]-a[0])*t+vx*m*hw*W(t),a[1]+(b[1]-a[1])*t+4*sag*t*(1-t)+vy*m*hw*W(t)-up*W(t))
    d=[0]; N=120
    for i in range(N): p,q=C(i/N),C((i+1)/N); d.append(d[-1]+math.hypot(q[0]-p[0],q[1]-p[1])/W((i+.5)/N))
    def tt(v):                                         # position after v "steps" of the local size
        for i in range(N):
            if d[i+1]>=v: return (i+(v-d[i])/((d[i+1]-d[i]) or 1))/N
        return 1
    T=[i/24 for i in range(25)]; m=(wa+wb)/2; big=m>15; hr=.50
    s.path(P([C(t,-1) for t in T]+[C(t,1,-.09) for t in T[::-1]]),GOLD3)
    if big:
        n=int(d[-1]/.36); s.path(''.join(P([C(u,-1),C(v,-1),C(v,1),C(u,1)]) for u,v in ((tt(d[-1]*(i+.10)/n),tt(d[-1]*(i+.84)/n)) for i in range(n))),GOLD)
        n=int(d[-1]/1.1); s.path(''.join(P([C(t,1,hr),C(t,1)],False) for t in (tt(d[-1]*i/n) for i in range(1,n))),stroke='#ffe88f',sw=f1(m*.075),cap='butt')
        s.path(P([C(t,1,hr) for t in T],False),stroke='#fff6c8',sw=f1(m*.11))
    else: s.path(P([C(t,-1) for t in T]+[C(t,1,.02) for t in T[::-1]]),GOLD); s.path(P([C(t,1,hr) for t in T],False),stroke='#fff0a0',sw=f1(max(1.8,m*.12)))

# =================================================================== sky
s.rect(-2,-2,1604,112,vgrad([(0,'#2f66f2'),(45,'#79b4ff'),(78,'#ffe0a0'),(100,'#ffc98a')]))
i=s._id(); s.defs.append(f'<radialGradient id="{i}"><stop offset="28%" stop-color="#fff4c4"/><stop offset="60%" stop-color="#ffe6a0" stop-opacity=".62"/><stop offset="100%" stop-color="#ffd891" stop-opacity="0"/></radialGradient>')
s.circle(610,100,250,f'url(#{i})'); s.circle(610,98,72,'#fffdf0')
def cl(x,y,w,q): h=w*.088; s.rect(x-w*.5,y-h,w,h,q,r=h/2); s.rect(x-w*.22,y-h*1.86,w*.40,h*1.4,q,r=h*.7)
for x,y,w,q in ((150,46,230,'#ffffff'),(330,72,190,'#ffd9b0'),(455,34,150,'#ffe9cf'),(800,38,210,'#fff1dc'),(925,70,170,'#ffc9a0'),(1330,30,190,'#ffffff')): cl(x,y,w,q)
# =================================================================== far hills and banks
for x,h,w in ((60,54,200),(260,34,190),(440,22,130),(860,30,170),(1030,50,190),(1250,58,210),(1460,50,190),(1610,66,180)): s.ellipse(x,112,w,h,'#7f9ff0')
for x,h,w in ((-20,32,170),(170,22,150),(330,14,130),(940,16,150),(1130,26,170),(1340,34,170),(1540,40,160)): s.ellipse(x,114,w,h,'#5a86e6')
WATER=vgrad([(0,'#ffe2a0'),(5,'#cfdcf2'),(11,'#86bdff'),(24,'#4a90ff'),(48,'#2f74fb'),(75,'#2766f2'),(100,'#235be6')])
s.rect(-2,YH+2,1604,900,WATER)
s.path('M-5 104H470C420 118 330 116 268 136C214 154 200 176 120 184C70 190 40 214 -5 220Z','#bfeea0'); s.path('M-5 104H440C390 114 310 112 250 130C196 146 182 168 108 175C64 180 34 202 -5 208Z','#46c98a')
s.path('M1605 104H790C850 116 930 112 1010 124C1080 136 1190 128 1270 142C1360 158 1440 148 1605 186Z','#bfeea0'); s.path('M1605 104H820C880 112 950 108 1026 119C1092 129 1196 121 1280 135C1370 150 1450 140 1605 174Z','#46c98a')

def ftree(x,y,h,q): s.ellipse(x,y-h*.5,h*.34,h*.5,q); s.path(f'M{f1(x)} {f1(y-h)}A{f1(h*.34)} {f1(h*.5)} 0 0 1 {f1(x)} {f1(y)}Q{f1(x+h*.16)} {f1(y-h*.5)} {f1(x)} {f1(y-h)}Z',darken(q,.2))
def fhouse(x,y,z,q): s.rect(x-z*.5,y-z*.6,z,z*.6,'#fff4de'); s.poly([(x-z*.62,y-z*.56),(x-z*.3,y-z*1.05),(x+z*.3,y-z*1.05),(x+z*.62,y-z*.56)],q); s.rect(x+z*.12,y-z*.6,z*.38,z*.6,'#cfd2f0')
for x,y,z,q in ((44,150,26,CORAL),(84,146,24,'#ff8f3d'),(66,162,28,'#8a5cf0'),(1392,138,20,CORAL),(1420,142,22,'#ff8f3d')): fhouse(x,y,z,q)
q=random.Random(3)
for x,y,h in ((12,176,34),(26,168,30),(112,160,28),(126,154,26),(150,148,24),(170,140,22),(196,134,20),(228,126,17),(246,122,15),(280,119,13),(318,117,12),(905,113,12),(935,114,13),(968,116,14),(1000,118,14),(1052,121,15),(1070,122,16),(1262,137,18),(1284,139,20),(1306,142,20),(1348,146,22),(1366,144,20),(1452,147,22),(1475,150,24),(1500,152,25),(1530,158,27),(1552,163,28),(1580,170,30)): ftree(x,y,h,q.choice(['#1fae74','#159a72','#35bd7a']))
# sunlight on the water, long flat dashes that grow towards us
q=random.Random(12)
for i in range(26):
    y=107+i*i*.36+i*1.3; w=(46+i*2.6)*q.uniform(.5,1.15); x=610+(-1)**i*q.uniform(.1,1)*(12+i*1.7); h=2.6+i*.17
    s.path(f'M{f1(x-w/2)} {f1(y)}Q{f1(x)} {f1(y-h)} {f1(x+w/2)} {f1(y)}Q{f1(x)} {f1(y+h)} {f1(x-w/2)} {f1(y)}Z',mix('#fffbe0','#ffe39a',min(1,i/12)) if i<17 else mix('#ffe39a','#8fc0ff',(i-16)/11))
# lighter and darker lanes: the current
for d,o in (('M-5 262C160 236 330 246 470 286C560 312 640 322 700 306C600 350 520 346 440 322C320 288 160 282 -5 318Z',.10),('M1605 330C1480 372 1330 380 1250 420C1200 446 1230 470 1330 462C1450 452 1530 420 1605 404Z',.12),('M-5 700C120 668 330 672 470 720C520 738 560 790 470 780C330 764 160 742 -5 764Z',.10),('M900 1005C1000 900 1180 900 1260 940C1360 990 1500 930 1605 880V945C1500 990 1420 1005 1360 1005Z',.10)): s.path(d,'#ffffff',opacity=o)
# small ripples
q=random.Random(21)
for i in range(74):
    y=250+750*q.random()**1.15; x=q.uniform(10,1590); w=k(y)*q.uniform(.45,1.0); h=max(2.2,k(y)*.055)
    s.path(f'M{f1(x-w/2)} {f1(y)}q{f1(w/4)} {f1(-h*2.2)} {f1(w/2)} 0t{f1(w/2)} 0',stroke='#9cc6ff',sw=f1(h),opacity=.55)
def sail(x,y,u,hull=CORAL,s1='#ffffff',s2=GOLD):
    s.path(f'M{f1(x-u*.55)} {f1(y+u*.10)}q{f1(u*.6)} {f1(u*.62)} {f1(u*1.15)} 0q{f1(-u*.2)} {f1(u*.9)} {f1(-u*.55)} {f1(u*.95)}q{f1(-u*.4)} 0 {f1(-u*.6)} {f1(-u*.95)}Z','#ffffff',opacity=.16)
    s.path(f'M{f1(x-u*.62)} {f1(y-u*.12)}H{f1(x+u*.66)}L{f1(x+u*.46)} {f1(y+u*.18)}H{f1(x-u*.40)}Z',hull); s.path(f'M{f1(x+u*.1)} {f1(y-u*.12)}H{f1(x+u*.66)}L{f1(x+u*.46)} {f1(y+u*.18)}H{f1(x+u*.1)}Z',darken(hull,.2)); s.rect(x-u*.62,y-u*.17,u*1.28,u*.08,'#fff4de')
    s.rect(x-u*.03,y-u*1.5,u*.06,u*1.36,'#7b4632'); s.path(f'M{f1(x+u*.06)} {f1(y-u*1.46)}Q{f1(x+u*.62)} {f1(y-u*.9)} {f1(x+u*.60)} {f1(y-u*.24)}H{f1(x+u*.06)}Z',s1); s.path(f'M{f1(x-u*.07)} {f1(y-u*1.3)}Q{f1(x-u*.42)} {f1(y-u*.7)} {f1(x-u*.50)} {f1(y-u*.24)}H{f1(x-u*.07)}Z',s2); s.path(f'M{f1(x+u*.33)} {f1(y-u*1.13)}Q{f1(x+u*.62)} {f1(y-u*.75)} {f1(x+u*.60)} {f1(y-u*.24)}H{f1(x+u*.30)}Q{f1(x+u*.42)} {f1(y-u*.7)} {f1(x+u*.33)} {f1(y-u*1.13)}Z','#cfdcff')
    s.path(f'M{f1(x-u*.75)} {f1(y+u*.2)}q{f1(u*.19)} {f1(-u*.1)} {f1(u*.38)} 0t{f1(u*.38)} 0t{f1(u*.38)} 0t{f1(u*.38)} 0',stroke='#eaf6ff',sw=f1(u*.06))
sail(566,268,50); sail(436,196,24,'#8a5cf0','#ffffff','#ff8f3d')

# =================================================================== the chain
CH=[(690,1106,290,.60),(680,714,168,.47),(1012,798,112,None),(1326,818,122,None),(1548,712,104,None),(1506,582,80,None),(1368,518,68,None),(1165,606,117,None),(918,550,70,None),(838,446,54,None),(716,370,46,None),(832,296,38,None),(1012,284,35,None),(1262,322,37,None),(1368,304,33,None),(1462,281,29,None),(1540,255,25,None),(1606,230,22,None)]
F=[z[3] or fl(z[1]) for z in CH]
def edge(i,j):
    """points where the bridge between islands i and j touches the two shores"""
    (x1,y1,r1,_),(x2,y2,r2,_)=CH[i],CH[j]; a,b=F[i],F[j]; f=(a+b)/2; gx,gy=x2-x1,(y2-y1)/f; L=math.hypot(gx,gy); ux,uy=gx/L,gy/L
    return (x1+ux*r1*.93,y1+uy*r1*.93*a),(x2-ux*r2*.93,y2-uy*r2*.93*b)
order=sorted(range(len(CH)),key=lambda i:CH[i][1])
for i in order: x,y,r,f=CH[i]; island(x,y,r,i+3,f)
RAIL={}
for i in range(1,len(CH)-1):
    p,q=edge(i,i+1); RAIL[i]=bridge(p,q,arch=k((p[1]+q[1])/2)*.18)
def hut(x,y,u,roof,wall='#fff4de'):
    """round hut with a pointed roof"""
    s.ellipse(x+u*.35,y+u*.02,u*.85,u*.22,SHADE,opacity=.45); s.path(f'M{f1(x-u*.55)} {f1(y-u*.75)}V{f1(y-u*.02)}a{f1(u*.55)} {f1(u*.2)} 0 0 0 {f1(u*1.1)} 0V{f1(y-u*.75)}Z',wall); s.path(f'M{f1(x+u*.12)} {f1(y-u*.75)}V{f1(y+u*.17)}Q{f1(x+u*.5)} {f1(y+u*.12)} {f1(x+u*.55)} {f1(y-u*.02)}V{f1(y-u*.75)}Z',mix(wall,'#6a6fd6',.36))
    s.path(f'M{f1(x-u*.24)} {f1(y+u*.16)}V{f1(y-u*.30)}a{f1(u*.15)} {f1(u*.15)} 0 0 1 {f1(u*.30)} 0V{f1(y+u*.18)}Z','#8a4632'); s.circle(x+u*.32,y-u*.34,u*.10,'#ffd45c')
    s.path(f'M{f1(x)} {f1(y-u*1.75)}L{f1(x+u*.80)} {f1(y-u*.66)}Q{f1(x)} {f1(y-u*.30)} {f1(x-u*.80)} {f1(y-u*.66)}Z',roof); s.path(f'M{f1(x)} {f1(y-u*1.75)}L{f1(x+u*.80)} {f1(y-u*.66)}Q{f1(x+u*.5)} {f1(y-u*.52)} {f1(x+u*.16)} {f1(y-u*.49)}Z',darken(roof,.2)); s.path(f'M{f1(x-u*.80)} {f1(y-u*.66)}Q{f1(x)} {f1(y-u*.30)} {f1(x+u*.80)} {f1(y-u*.66)}v{f1(u*.09)}Q{f1(x)} {f1(y-u*.21)} {f1(x-u*.80)} {f1(y-u*.57)}Z',lighten(roof,.6))
def mill(x,y,u,cap='#ff5d5d',rot=18):
    """windmill, y = foot"""
    H=2.3*u; s.ellipse(x+u*.4,y+u*.04,u*.95,u*.24,SHADE,opacity=.45)
    s.path(f'M{f1(x-u*.42)} {f1(y-H)}L{f1(x-u*.66)} {f1(y)}a{f1(u*.66)} {f1(u*.2)} 0 0 0 {f1(u*1.32)} 0L{f1(x+u*.42)} {f1(y-H)}Z','#fff4de'); s.path(f'M{f1(x+u*.12)} {f1(y-H)}L{f1(x+u*.2)} {f1(y+u*.19)}Q{f1(x+u*.6)} {f1(y+u*.13)} {f1(x+u*.66)} {f1(y)}L{f1(x+u*.42)} {f1(y-H)}Z',mix('#fff4de','#6a6fd6',.36))
    s.path(f'M{f1(x-u*.58)} {f1(y-u*.62)}a{f1(u*.58)} {f1(u*.17)} 0 0 0 {f1(u*1.16)} 0v{f1(u*.14)}a{f1(u*.6)} {f1(u*.17)} 0 0 1 {f1(-u*1.18)} 0Z',cap)
    s.path(f'M{f1(x-u*.2)} {f1(y+u*.19)}V{f1(y-u*.24)}a{f1(u*.16)} {f1(u*.16)} 0 0 1 {f1(u*.32)} 0V{f1(y+u*.2)}Z','#8a4632'); s.rect(x-u*.18,y-u*1.36,u*.24,u*.3,'#ffd45c',r=3)
    s.path(f'M{f1(x-u*.5)} {f1(y-H+u*.04)}Q{f1(x-u*.46)} {f1(y-H-u*.62)} {f1(x)} {f1(y-H-u*.66)}Q{f1(x+u*.46)} {f1(y-H-u*.62)} {f1(x+u*.5)} {f1(y-H+u*.04)}Q{f1(x)} {f1(y-H+u*.2)} {f1(x-u*.5)} {f1(y-H+u*.04)}Z',cap); s.path(f'M{f1(x+u*.06)} {f1(y-H-u*.66)}Q{f1(x+u*.46)} {f1(y-H-u*.62)} {f1(x+u*.5)} {f1(y-H+u*.04)}Q{f1(x+u*.3)} {f1(y-H+u*.12)} {f1(x+u*.18)} {f1(y-H+u*.12)}Z',darken(cap,.22))
    hx,hy=x-u*.06,y-H-u*.12
    for a in range(4):
        with s.at(hx,hy,1,rot+a*90):
            s.poly([(-u*.05,0),(u*.05,0),(u*.04,-u*1.42),(-u*.04,-u*1.42)],'#8a4b35'); s.poly([(u*.06,-u*.34),(u*.40,-u*.34),(u*.36,-u*1.40),(u*.05,-u*1.40)],'#ffffff' if a in (0,3) else '#dfe6ff')
            for g in (.60,.87,1.13): s.path(f'M{f1(u*.05)} {f1(-u*g)}H{f1(u*.385)}',stroke='#9fb4ea',sw=f1(u*.045),cap='butt')
    s.circle(hx,hy,u*.13,GOLD); s.circle(hx,hy,u*.05,'#8a4b35')
def blooms(x,y,z,col,n=5,seed=1,sx=1.6):
    q=random.Random(f'{x}{seed}')
    for _ in range(n): a,b=x+q.uniform(-1,1)*z*4*sx,y+q.uniform(-1,1)*z*1.8; s.circle(a,b,z,col); s.circle(a,b,z*.42,'#fff3b0' if col!='#ffe14d' else '#ff8f3d')
def dress(i):
    x,y,r,f=CH[i]
    if i==7: use('pg',x-84,y+2,.62); use('rg',x+82,y-6,.60)
    if i==1: blooms(546,742,4,'#ff6f91',6); blooms(786,664,3.6,'#ffe14d',5); use('bg',770,650,.40); use('pg',566,676,.72)
    if i==2: use('pg',x-60,y-30,.92); use('rg',x+42,y-34,.80); house(x-18,y+22,59,'#8a5cf0'); use('bg',x+58,y+22,.34); blooms(x-52,y+36,4,'#ff6f91',6); blooms(x+22,y+44,4,'#ffffff',5); use('bp',x-84,y+12,.36)
    if i==3: use('rg',x-34,y-28,.95); use('pg',x+88,y-8,.72); mill(x+34,y+12,56); use('by',x+84,y+22,.36); blooms(x-28,y+44,4.2,'#ffe14d',7); blooms(x+44,y+50,4,'#ffffff',5); use('bg',x-62,y+30,.36)
    if i==4: use('pg',x-26,y-26,.86); house(x-4,y+18,52,'#23b6d9',L=1.2,H=1.0); blooms(x-24,y+34,3.8,'#ff6f91',6)
    if i==5: use('pg',x-30,y-14,.70); house(x+4,y+14,42,'#ff5d5d',L=1.15,H=1.15); use('bg',x+52,y+12,.28); blooms(x+34,y+22,3.2,'#ffffff',5)
    if i==6: use('pt',x+30,y-10,.62); use('pg',x+44,y+2,.52); hut(x+4,y+8,33,'#ff8f3d')
    if i==8: use('rg',x-34,y-8,.62); house(x-14,y+14,38,'#ff6fa8',H=.62,G=.95); use('bg',x-46,y+16,.24); blooms(x-8,y+24,3,'#ffe14d',5)
    if i==9: use('pg',x+6,y-8,.54); house(x-6,y+10,29,'#23c4a8',flip=True,H=.95); use('bg',x-34,y+6,.2)
    if i==10: use('rg',x-22,y-2,.44); house(x+2,y+8,25,'#ff5d5d',L=1.3)
    if i==11: use('pg',x-16,y-3,.36); house(x+2,y+6,21,'#ff8f3d')
    if i==12: house(x-6,y+5,19,'#8a5cf0'); use('rg',x+13,y,.28)
    if i==13: use('rg',x-14,y-1,.30); house(x+4,y+6,20,'#ff6fa8')
    if i==14: hut(x-2,y+3,15,'#23b6d9'); use('pg',x+15,y,.28)
    if i==15: house(x-2,y+4,16,'#ff5d5d'); use('rg',x+13,y,.22)
    if i==16: use('pg',x-10,y,.22); house(x+2,y+4,14,'#ffb52e')
    if i==17: house(x-6,y+4,12,'#8a5cf0')
# =================================================================== the tower
def tower():
    TOP=238; w0,w1=62,46
    hw=lambda y: w1+(w0-w1)*(y-TOP)/(ay-TOP)
    s.ellipse(ax+15,ay+14,92,25,SHADE,opacity=.45)
    # stone base
    s.path(f'M{ax-86} {ay+2}V{ay+16}A86 26 0 0 0 {ax+86} {ay+16}V{ay+2}Z','#d9a65a'); s.ellipse(ax,ay+2,86,26,'#fff0c8')
    cp=s.clip(f'<path d="M{ax-w0} {ay}L{ax-w1} {TOP}H{ax+w1}L{ax+w0} {ay}A{w0} 19 0 0 1 {ax-w0} {ay}Z"/>')
    s.raw(f'<g clip-path="{cp}">')
    for u0,u1,q in ((-1,-.72,'#ffc933'),(-.72,-.36,'#ffef9a'),(-.36,.22,'#ffd83d'),(.22,.62,'#f9b827'),(.62,1.02,'#dc8f14')): s.poly([(ax+w0*u0,ay),(ax+w1*u0,TOP),(ax+w1*u1,TOP),(ax+w0*u1,ay),(ax+w0*u1,ay+30),(ax+w0*u0,ay+30)],q)
    for y in (300,392,492):
        w=hw(y); s.path(f'M{f1(ax-w)} {y}A{f1(w)} 13 0 0 0 {f1(ax+w)} {y}V{y+15}A{f1(w)} 13 0 0 1 {f1(ax-w)} {y+15}Z','#fff4c2'); s.path(f'M{f1(ax+w*.3)} {f1(y+12.4)}A{f1(w)} 13 0 0 0 {f1(ax+w)} {y}V{y+15}A{f1(w)} 13 0 0 1 {f1(ax+w*.3)} {f1(y+27.4)}Z','#f2cf83'); s.path(f'M{f1(ax-w)} {y+15}A{f1(w)} 13 0 0 0 {f1(ax+w)} {y+15}V{y+22}A{f1(w)} 13 0 0 1 {f1(ax-w)} {y+22}Z','#d98d14')
    s.raw('</g>')
    def win(x,y,w,h): s.path(f'M{x-w/2-5} {y+h}V{y}a{w/2+5} {w/2+5} 0 0 1 {w+10} 0V{y+h}Z','#fff4c2'); s.path(f'M{x-w/2} {y+h}V{y}a{w/2} {w/2} 0 0 1 {w} 0V{y+h}Z','#26348f'); s.path(f'M{x} {y+h}V{y-w/2+1}a{w/2} {w/2} 0 0 1 {w/2} {w/2}V{y+h}Z','#ffb938'); s.rect(x-w/2-8,y+h,w+16,7,'#fff4c2',r=2)
    win(ax-10,436,24,30); win(ax+14,342,22,27); win(ax-12,266,19,18)
    s.path(f'M{ax-34} {ay+17}V{ay-42}a30 30 0 0 1 60 0V{ay+17}Z','#fff4c2'); s.path(f'M{ax-26} {ay+17}V{ay-40}a22 22 0 0 1 44 0V{ay+17}Z',CORAL); s.path(f'M{ax-4} {ay+17}V{ay-62}a22 22 0 0 1 22 22V{ay+17}Z','#d63b52'); s.circle(ax+10,ay-18,3.6,GOLD)
    s.path(f'M{ax-42} {ay+16}q38 10 76 0v9q-38 11 -76 0Z','#fff0c8'); s.path(f'M{ax-50} {ay+26}q46 12 92 0v9q-46 13 -92 0Z','#f2cf83')
def head():
    y0=226
    # flared support, platform
    s.path(f'M{ax-46} {y0+34}Q{ax-52} {y0+14} {ax-88} {y0}H{ax+88}Q{ax+52} {y0+14} {ax+46} {y0+34}Q{ax} {y0+46} {ax-46} {y0+34}Z','#e39a18'); s.path(f'M{ax-46} {y0+34}Q{ax-52} {y0+14} {ax-88} {y0}H{ax-10}V{y0+40}Q{ax-28} {y0+39} {ax-46} {y0+34}Z','#f7b827')
    s.path(f'M{ax-92} {y0-22}V{y0-4}A92 21 0 0 0 {ax+92} {y0-4}V{y0-22}Z',GOLD); s.path(f'M{ax+30} {y0-22}V{y0+15.8}A92 21 0 0 0 {ax+92} {y0-4}V{y0-22}Z',GOLD2); s.path(f'M{ax-92} {y0-10}A92 21 0 0 0 {ax+92} {y0-10}V{y0-4}A92 21 0 0 1 {ax-92} {y0-4}Z',GOLD3); s.ellipse(ax,y0-22,92,21,'#fff0b4')
    # look-out room
    t0=y0-136
    s.path(f'M{ax-56} {t0}V{y0-22}A56 13 0 0 0 {ax+56} {y0-22}V{t0}Z','#ffb92e'); s.path(f'M{ax+26} {t0}V{y0-10.5}A56 13 0 0 0 {ax+56} {y0-22}V{t0}Z','#e08e17'); s.rect(ax-56,t0,12,112,'#ffd869')
    # railing
    for a in range(0,181,18):
        x,y=ax-88*math.cos(math.radians(a)),y0-20+18*math.sin(math.radians(a)); s.rect(x-3,y-22,6,22,'#fff6cf' if x<ax+30 else '#f6d98f')
    s.path(f'M{ax-90} {y0-44}A90 19 0 0 0 {ax+90} {y0-44}',stroke='#ffffff',sw=7)
    # roof
    ry=y0-134; ap=ry-62
    s.path(f'M{ax} {ap}L{ax+88} {ry}A88 19 0 0 1 {ax-88} {ry}Z',CORAL); s.path(f'M{ax} {ap}L{ax+88} {ry}A88 19 0 0 1 {ax+22} {ry+18.4}Z','#d63b52'); s.path(f'M{ax} {ap}L{ax-88} {ry}A88 19 0 0 0 {ax-58} {ry+14}Z','#ff8f86')
    s.path(f'M{ax-88} {ry}A88 19 0 0 0 {ax+88} {ry}v7A88 19 0 0 1 {ax-88} {ry+7}Z','#fff1d6')
    s.circle(ax,ap-1,10,GOLD); s.circle(ax-3,ap-4,3.6,'#fffbe0')
    # the question: a big round sign
    q=y0-92
    s.circle(ax+5,q+8,62,'#8f3a2a',opacity=.45); s.circle(ax,q,62,'#2c57e6'); s.path(f'M{ax+43.4} {q-44.3}A62 62 0 0 1 {ax-31} {q+53.7}A68 68 0 0 0 {ax+43.4} {q-44.3}Z','#1a3aa8'); s.circle(ax,q,50,'#fffbea'); s.path(f'M{ax+34.4} {q-36.3}A50 50 0 0 1 {ax-25} {q+43.3}A56 56 0 0 0 {ax+34.4} {q-36.3}Z','#f3dfb0')
    s.label(ax,q+1,'?',size=92,weight=900,color=INK)
RING=lambda a:(ax-90*math.cos(math.radians(a)),220+20*math.sin(math.radians(a)))     # hooks around the platform: 0 left, 90 front, 180 right
# post foot, hook angle, sag for every island of the chain but the tower's own
RP={0:((842,990),32,30),1:((812,700),18,30),2:((1078,786),58,4),3:((1252,804),122,6),4:((1474,726),146,30),5:((1450,574),152,22),6:((1318,508),134,8),8:((966,540),40,6),9:((876,438),12,18),10:((750,362),2,28),11:((858,288),-8,14),12:((1034,278),-24,2),13:((1238,314),200,3),14:((1346,298),190,9),15:((1444,276),186,16),16:((1524,250),183,22),17:((1590,226),180,26)}
for n,q in (('y','#ffcf3a'),): sym('b'+n,lambda q=q:_bush(q))
for i in order: dress(i)
def ropes(back):
    for i in order:
        if i not in RP or (CH[i][1]<340)!=back: continue
        (px,py),an,sag=RP[i]; kk=k(CH[i][1]); u=kk*.8; post(px,py,u); rope(RING(an),(px,py-u*1.0),26,max(8,min(33,kk*.60)),sag,(px,py)); ball(px,py-u*1.02,u)
ropes(True); tower(); use('bp',ax-78,ay+30,.34); use('bg',ax+74,ay+28,.36); blooms(ax-44,ay+43,3.4,'#ff6f91',5,sx=2.2); blooms(ax+40,ay+43,3.4,'#ffffff',5,sx=2.2)

for a in range(0,181,20): x,y=RING(a); 
head(); ropes(False)

def person(x,y,h,shirt,skin,hair,flip=False,letter=False,legs='#2b2f6b'):
    with s.at(x,y,h/100,flip=flip):
        s.ellipse(4,1,24,5,SHADE,opacity=.4); s.path('M-5 -34L-14 -3M5 -34L13 -5',stroke=legs,sw=10); s.path('M-17 -34C-18 -62 -12 -68 0 -68C12 -68 18 -62 17 -34Z',shirt); s.path('M4 -68C14 -67 18 -60 17 -34H8Z',darken(shirt,.18))
        s.circle(0,-83,16,skin); s.path('M-17 -82C-19 -106 19 -106 17 -84C10 -92 -6 -92 -17 -82Z',hair)
        if letter: s.path('M12 -58Q26 -56 34 -66',stroke=skin,sw=8); s.rect(27,-86,30,21,'#ffffff',r=2); s.path('M28 -85l14 11l14 -11',stroke='#ff5d5d',sw=3)
        else: s.path('M13 -58Q28 -64 28 -84',stroke=skin,sw=8)
        s.path('M-14 -58Q-24 -48 -20 -36',stroke=skin,sw=8)
person(1158,792,58,'#ffd83d','#8d5a3b','#2a1a22',letter=True); RAIL[2](1); person(1026,836,54,'#ff5d5d','#f1c19b','#7a3f2c'); person(1290,548,42,'#23c4a8','#c68642','#2a1a22',flip=True,letter=True); RAIL[6](1)
# =================================================================== the old way: every pair
OL=[(82,452),(222,372),(404,392),(468,528),(318,622),(98,592)]
for x,y in sorted(OL,key=lambda z:z[1]): island(x,y,56,x)
ARCH={(0,1):10,(0,2):30,(0,3):16,(0,4):34,(0,5):6,(1,2):12,(1,3):38,(1,4):8,(1,5):24,(2,3):8,(2,4):26,(2,5):44,(3,4):10,(3,5):20,(4,5):16}
for a,b in sorted(ARCH,key=lambda z:(ARCH[z]+(OL[z[0]][1]+OL[z[1]][1])*.10)):
    p,q=OL[a],OL[b]; bridge(p,q,w=.98,arch=ARCH[a,b],rails=['#ff8a76','#ff7468','#ffa08a'][(a+b)%3],wood=[WOOD,('#f7b46e','#e89c52','#96502a','#66321f'),('#ffd296','#f5b871','#ab6236','#7a4029')][(a*2+b)%3])
for i,(x,y) in enumerate(OL): house(x-4+(-10 if x<250 else 10),y+6,31,['#8d7fd0','#7c8fd8','#a98bd0'][i%3],flip=i%2==0)

# =================================================================== Chip and the last plank
CX,CY,CZ=682,602,192
def front_bridge():
    """the bridge that comes towards us: two beams, planks, one gap at the far end"""
    y0,y1=790,980; h0,h1=86,114; X=lambda y,m: 684+(y-y0)*.03+m*(h0+(h1-h0)*(y-y0)/(y1-y0))
    s.poly([(X(826,-1)+16,832),(X(826,1)+24,832),(X(944,1)+24,948),(X(944,-1)+16,948)],'#143a9e',opacity=.38)
    for m in (-.80,.80): s.poly([(X(y0,m)-9,y0),(X(y0,m)+9,y0),(X(y1,m)+12,y1),(X(y1,m)-12,y1)],'#8a4426'); s.poly([(X(y0,m)-9,y0),(X(y0,m)-3,y0),(X(y1,m)-4,y1),(X(y1,m)-12,y1)],'#b5652f')
    s.path(P([(X(826,-1)+4,826),(X(826,1)-4,826),(X(852,1)-4,852),(X(852,-1)+4,852)]),stroke='#ffffff',sw=5,dash='14 11',cap='round')
    y=866; hh=24; i=0
    while y<y1-8:
        s.poly([(X(y,-1),y),(X(y,1),y),(X(y+hh,1),y+hh),(X(y+hh,-1),y+hh)],WOOD[i%2]); s.poly([(X(y+hh,-1),y+hh),(X(y+hh,1),y+hh),(X(y+hh,1),y+hh+7),(X(y+hh,-1),y+hh+7)],WOOD[2]); s.path(f'M{f1(X(y,-.6))} {f1(y+hh*.36)}h{38+i*9}M{f1(X(y,.1))} {f1(y+hh*.62)}h{58-i*8}',stroke='#dc9450',sw=3)
        for m in (-.80,.80): s.circle(X(y,m),y+hh*.5,3.4,'#7c3d24')
        y+=hh+9.5; hh*=1.08; i+=1
    for m in (-1,1):
        pp=[(X(y,m*1.06),y) for y in (890,972)]; uh=[68,78]
        s.path(P([(x,y-u) for (x,y),u in zip(pp,uh)],False),stroke='#ffffff',sw=9)
        for (x,y),u in zip(pp,uh): s.rect(x-6,y-u-4,12,u+8,'#ffffff',r=3); s.rect(x+1,y-u-4,5,u+8,'#c9d8fb',r=2); s.circle(x,y-u-6,9,CORAL); s.circle(x-3,y-u-9,3,'#ffc0b4')
front_bridge()
def toolbox(x,y,z):
    with s.at(x,y,z):
        s.ellipse(4,2,52,8,SHADE,opacity=.45); s.path('M10 -40L34 -88',stroke='#a4572b',sw=9); s.path('M18 -86L44 -100L52 -86L46 -82L40 -88L26 -80Z','#cfd9f7'); s.path('M-26 -42V-58q0 -8 8 -8H12q8 0 8 8V-42',stroke='#17a884',sw=7); s.rect(-46,-44,92,44,MINT,r=5); s.rect(20,-44,26,44,'#17a884',r=5); s.rect(-46,-44,92,11,'#8df0d2',r=5); s.rect(-9,-36,18,12,GOLD,r=3)
toolbox(522,988,.80); blooms(474,994,3.4,'#ffffff',3)
hx=((588,776),(780,764))
s.ellipse(CX,CY+CZ*.8,112,15,SHADE,opacity=.45)
s.arm(CX-88,CY+22,528,706,*hx[0],CZ); s.arm(CX+88,CY+14,834,690,*hx[1],CZ)
s.chip(CX,CY,CZ,arms=False,hat='hardhat',mood='happy',look=(0,6),shadow=False,rotate=-3)
with s.at(684,772,1,-3.6): s.rect(-108,-14,216,25,WOOD[0],r=3); s.rect(-108,8,216,12,WOOD[2],r=3); s.path('M-84 -5H-20M10 1H80',stroke='#dc9450',sw=3.5); s.circle(-88,-1,3.6,'#7c3d24'); s.circle(88,-1,3.6,'#7c3d24')
s.glove(hx[0][0],hx[0][1],CZ); s.glove(hx[1][0],hx[1][1],CZ)
def bank():
    pts='C60 800 130 788 210 812C300 838 352 880 392 926C416 954 430 980 436 1006H-6Z'
    s.path('M-6 800'+pts,'#8fc6ff',opacity=.4); s.raw('<g transform="translate(-16 12)">'); s.path('M10 806'+pts.replace('H-6','H10'),'#eaf6ff'); s.raw('</g>'); 
    s.raw('<g transform="translate(-26 18)">'); s.path('M10 806'+pts.replace('H-6','H10'),'#ffe6ae'); s.raw('</g>')
    s.path('M-6 836C60 826 130 816 196 838C276 862 326 900 360 942C382 970 394 988 400 1006H-6Z','#2ba866'); s.path('M-6 846C60 836 126 828 188 848C262 872 312 908 344 948C362 972 374 990 380 1006H-6Z','#55d06c'); s.path('M-6 868C50 858 110 852 158 870C210 890 236 930 238 1006H-6Z','#93ea6e')
def plank(x,y,L,w=26,h=11,dx=16,dy=-9,q=WOOD):
    """one board lying across, seen from the front left"""
    s.poly([(x,y),(x+dx,y+dy),(x+dx+L,y+dy),(x+L,y)],q[0]); s.rect(x,y,L,h,q[1]); s.poly([(x+L,y),(x+L+dx,y+dy),(x+L+dx,y+dy+h),(x+L,y+h)],q[2])
def beaver(x,y,z):
    with s.at(x,y,z):
        s.ellipse(20,96,120,15,SHADE,opacity=.45)
        s.path('M34 74C70 60 128 58 146 78C152 92 118 104 84 102C58 100 36 92 34 74Z','#6b4433'); s.path('M62 72l16 24M86 66l20 32M112 64l16 22M58 86l26 -20M82 96l36 -30M112 94l24 -20',stroke='#8a5b41',sw=4)
        s.path('M-54 40C-56 -14 56 -14 56 40C60 82 38 98 0 98C-38 98 -58 82 -54 40Z','#b06f45'); s.path('M20 0C44 6 56 22 56 40C60 82 38 98 0 98C40 88 44 40 20 0Z','#8a5031'); s.ellipse(-4,52,33,40,'#e8b982')
        for m in (-1,1): s.ellipse(m*30,96,24,10,'#5b3a2c'); s.path(f'M{m*30-8} 90v8M{m*30+2} 89v9',stroke='#7d5442',sw=3)
        for m in (-1,1): s.circle(m*39,-62,13,'#8a5031'); s.circle(m*39,-61,7,'#e8b982')
        s.path('M-50 -28C-50 -72 50 -72 50 -28C52 4 30 16 0 16C-30 16 -52 4 -50 -28Z','#b97a4c'); s.path('M22 -56C42 -50 50 -40 50 -28C52 4 30 16 0 16C34 8 40 -26 22 -56Z','#9a5f3a')
        s.path('M-30 -6C-30 -26 30 -26 30 -6C30 12 16 16 0 16C-16 16 -30 12 -30 -6Z','#e8b982'); s.rect(-9,2,18,17,'#ffffff',r=3); s.path('M0 4v13',stroke='#cfd2f0',sw=2.5); s.path('M-16 4Q-8 9 0 3Q8 9 16 4',stroke='#5b3a2c',sw=4); s.path('M-13 -20h26q-2 14 -13 14t-13 -14Z','#2b1b3b'); s.circle(-5,-16,3,'#ffffff',opacity=.7)
        s.path('M-34 -30q9 8 19 1M15 -29q10 7 19 -1',stroke='#2b1b3b',sw=5); s.path('M-36 -44l18 -5M36 -44l-18 -5',stroke='#6b4433',sw=5)
        s.path('M-48 -50C-46 -102 46 -102 48 -50Z','#ffffff'); s.path('M10 -88C40 -82 48 -66 48 -50H26Z','#cfd9f7'); s.rect(-58,-56,116,12,'#ffffff',r=6); s.rect(-8,-94,16,40,'#e4ebff',r=6)
def bank_life():
    # a big pile of used-up planks
    for j in range(6):
        y=978-j*13; o=(0,9,-7,5,-3,12)[j]
        plank(196+o,y,150-j*2,q=(WOOD,('#ffd296','#f5b871','#ab6236'),('#f7b46e','#e89c52','#96502a'))[j%3])
    with s.at(0,0): 
        s.poly([(214,886),(338,850),(350,862),(226,900)],WOOD[0]); s.poly([(226,900),(350,862),(350,872),(226,910)],WOOD[2])
    s.arm(84,908,2,872,70,858,150,'#b06f45'); s.arm(150,908,212,936,228,893,150,'#a3663e')
    beaver(118,888,1.02)
    s.circle(230,890,14,'#9a5f3a'); s.path('M52 862q-12 -26 12 -30q24 -2 30 18q-6 20 -42 12Z',CORAL); s.path('M66 834q4 12 0 26',stroke='#d63b52',sw=3); s.circle(66,860,14,'#9a5f3a')
    for x,y,z in ((38,806,1),(186,800,1.1),(206,826,.8)): s.path(f'M{x} {y}c{f1(9*z)} {f1(13*z)} {f1(9*z)} {f1(22*z)} 0 {f1(22*z)}c{f1(-9*z)} 0 {f1(-9*z)} {f1(-9*z)} 0 {f1(-22*z)}Z','#d8f0ff')
def duck(x,y,z,body='#ffffff',wing='#dbe6ff',bill='#ff9a2e',flip=False):
    with s.at(x,y,z,flip=flip):
        s.path('M-62 20q15 -8 30 0t30 0t30 0t30 0',stroke='#cfe4ff',sw=6); s.path('M-46 6C-52 -8 -48 -20 -56 -30C-36 -30 -28 -14 -8 -14C10 -14 12 -26 10 -40C8 -62 44 -66 46 -40C46 -26 40 -20 42 -6C44 12 26 20 0 20C-24 20 -40 18 -46 6Z',body); s.path('M-30 -4C-14 -12 10 -8 16 2C4 14 -20 12 -30 -4Z',wing); s.path('M43 -46L64 -38Q56 -30 44 -34Z',bill); s.circle(31,-44,4,'#1d1238')
duck(1502,914,.92); duck(1436,898,.40,GOLD,'#f7b321'); duck(1562,952,.42,GOLD,'#f7b321'); duck(1482,964,.42,GOLD,'#f7b321')
bank(); bank_life()
s.tag(262,728,'Old way: every pair',fill='#ffffff',size=40,color=INK); s.tag(1130,956,'Longformer: near neighbors',fill='#ffffff',size=40,color=INK); s.poly([(1302,68),(1246,132),(1312,122)],NIGHT,opacity=.22); s.rect(1296,36,276,112,NIGHT,r=30,opacity=.22); s.poly([(1300,60),(1242,124),(1310,114)],GOLD,GOLD,5); s.rect(1292,28,276,112,GOLD,r=30); s.label(1430,84,'The question\nsees all',size=40,color=INK)      # the pointer ties the label to the sign on the tower
s.save('/home/user/sky-book/art/yale-cohan-1.svg')
