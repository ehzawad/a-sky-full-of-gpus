import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('carnegie-mellon-watanabe-2','teal-pink',title='Shards of two voices, sorted by likeness',
  desc='In a sunny pottery studio, Chip, a small computer chip with a spotted headscarf, leans over a big round table. A box marked One recording holds a jumbled heap of teal and pink shards under a microphone. Chip lays teal shards in one chalk ring and pink shards in another, far away. Behind stand two mended pots, marked Voice 1 and Voice 2, each with cracks and a hole, and a wave of sound rises from each.')
c=s.c; INK=c.ink; cos,sin,rad,pi=math.cos,math.sin,math.radians,math.pi
GOLD,GOLD2,GOLD3,GOLDL='#ffb71f','#d98a0f','#9c5a0b','#ffe28a'
TEAL,TEAL2,TEAL3,TEALL='#16b8a9','#0c8f8c','#0a4d57','#d5fff5'          # voice 1: tight waves
PINK,PINK2,PINK3,PINKL='#ff5a90','#d5386f','#7a1c49','#ffe0ea'          # voice 2: wide waves
CHALK='#f6f4ff'; CLAY='#c8694a'

# ================================================================== helpers
def P(cx,cy,r,a,ry=None): return (cx+r*cos(rad(a)),cy+(ry if ry is not None else r)*sin(rad(a)))
def smooth(Q,closed=False,k=1/6):
    """a soft curve through the points"""
    n=len(Q); d=f'M{f1(Q[0][0])} {f1(Q[0][1])}'
    for i in range(n if closed else n-1):
        a=Q[(i-1)%n] if closed or i>0 else Q[0]; p=Q[i]; q=Q[(i+1)%n]; b=Q[(i+2)%n] if closed or i+2<n else Q[-1]
        d+=f'C{f1(p[0]+(q[0]-a[0])*k)} {f1(p[1]+(q[1]-a[1])*k)} {f1(q[0]-(b[0]-p[0])*k)} {f1(q[1]-(b[1]-p[1])*k)} {f1(q[0])} {f1(q[1])}'
    return d+('Z' if closed else '')
def fadeR(col,o0,mid=.5):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def fadeL(col,o0,o1,x1=0,y1=0,x2=0,y2=1):
    i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def star4(x,y,z,col='#ffffff',op=None):
    e=z*.24; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)
def pd(Q): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in Q)+'Z'
# ---- geometry of broken things: convex cells
def cut(Q,a,b,k):
    """keep the part of polygon Q where a*x+b*y<=k"""
    out=[]
    for (x0,y0),(x1,y1) in zip(Q,Q[1:]+Q[:1]):
        d0,d1=a*x0+b*y0-k,a*x1+b*y1-k
        if d0<=0: out.append((x0,y0))
        if d0*d1<0: t=d0/(d0-d1); out.append((x0+(x1-x0)*t,y0+(y1-y0)*t))
    return out
def cells(S,B):
    res=[]
    for i,(x,y) in enumerate(S):
        Q=B
        for j,(u,v) in enumerate(S):
            if i!=j and Q: a,b=u-x,v-y; Q=cut(Q,a,b,a*(x+u)/2+b*(y+v)/2)
        res.append(Q)
    return res
def centre(Q):
    A=X=Y=0
    for (x0,y0),(x1,y1) in zip(Q,Q[1:]+Q[:1]): w=x0*y1-x1*y0; A+=w; X+=(x0+x1)*w; Y+=(y0+y1)*w
    return (X/(3*A),Y/(3*A)) if A else Q[0]
def shrink(Q,d):
    """pull every edge of a convex polygon inwards by d"""
    cx,cy=centre(Q); R=Q
    for (x0,y0),(x1,y1) in zip(Q,Q[1:]+Q[:1]):
        L=math.hypot(x1-x0,y1-y0)
        if L<1e-6: continue
        a,b=(y1-y0)/L,-(x1-x0)/L
        if a*(cx-x0)+b*(cy-y0)>0: a,b=-a,-b
        R=cut(R,a,b,a*x0+b*y0-d)
        if not R: return []
    return R
def relax(S,B,n=3):
    for _ in range(n): S=[centre(q) if q else p for q,p in zip(cells(S,B),S)]
    return S

# ================================================================== the studio: warm wall, tall window, shelves
WALL,WALL2='#ffc08f','#ffdcae'
s.rect(-2,-2,1604,620,s.grad('#ffb380','#ffc897','#ffdcae'))
for k in range(0,1600,80): s.rect(k,0,40,600,'#fff0d0',opacity=.16)
s.rect(-2,560,1604,300,'#e08a55'); s.rect(-2,556,1604,10,'#fff0d8')
WX0,WX1,WT=512,1088,-120
arch=lambda m: f'M{WX0-m} 480V{WT+288}A{288+m} {288+m} 0 0 1 {WX1+m} {WT+288}V480Z'
s.path(arch(34),'#b9623c'); s.path(arch(26),'#fff3e0'); s.path(arch(6),'#dcb796')
q=s.clip(f'<path d="{arch(0)}"/>'); s.raw(f'<g clip-path="{q}">')
s.rect(WX0-4,-10,WX1-WX0+8,500,s.grad('#6fd6e6','#b5f0ea','#fff6d0')); s.circle(600,96,118,'#fff8d6',opacity=.55); s.circle(600,96,70,'#fff3b0'); s.cloud(1040,150,170,'#ffffff'); s.cloud(565,238,130,'#ffffff')
s.path('M500 330C560 280 640 292 700 316S900 262 1000 296S1080 280 1100 276V500H500Z','#c9e68a'); s.path('M500 372C580 326 660 352 760 360S960 320 1100 350V500H500Z','#8ccf7a')
for x,y,h in ((536,352,70),(566,360,54),(1050,350,74),(1018,356,50)): s.rect(x-4,y-12,8,18,'#8a5a3a'); s.circle(x,y-h*.55,h*.42,'#4fae6a'); s.circle(x-h*.12,y-h*.66,h*.16,'#7fd08a')
s.raw('</g>')
for x in (656,944): s.rect(x-6,-10,12,500,'#fff3e0')
s.rect(WX0,182,WX1-WX0,12,'#fff3e0')

# ================================================================== shelves with other work, in quiet colors
Wm=lambda q,k=.20: mix(q,'#ffcf9c',k)
def small(x,y,w,h,shape,col,band,style=0):
    """a small painted pot standing on y"""
    col,band=Wm(col),Wm(band,.12); hw=w/2
    d={0:f'M{x-hw*.5} {y-h}C{x-hw*.5} {y-h*.84} {x-hw} {y-h*.74} {x-hw} {y-h*.44}C{x-hw} {y-h*.14} {x-hw*.6} {y-h*.08} {x-hw*.55} {y}H{x+hw*.55}C{x+hw*.6} {y-h*.08} {x+hw} {y-h*.14} {x+hw} {y-h*.44}C{x+hw} {y-h*.74} {x+hw*.5} {y-h*.84} {x+hw*.5} {y-h}Z',
       1:f'M{x-hw} {y-h}H{x+hw}C{x+hw} {y-h*.3} {x+hw*.6} {y} {x+hw*.4} {y}H{x-hw*.4}C{x-hw*.6} {y} {x-hw} {y-h*.3} {x-hw} {y-h}Z',
       2:f'M{x-hw*.34} {y-h}V{y-h*.68}C{x-hw*.4} {y-h*.56} {x-hw} {y-h*.52} {x-hw} {y-h*.26}C{x-hw} {y-h*.08} {x-hw*.7} {y} {x-hw*.6} {y}H{x+hw*.6}C{x+hw*.7} {y} {x+hw} {y-h*.08} {x+hw} {y-h*.26}C{x+hw} {y-h*.52} {x+hw*.4} {y-h*.56} {x+hw*.34} {y-h*.68}V{y-h}Z'}[shape]
    s.ellipse(x+8,y,hw*.9,6,'#a4552f',opacity=.45); s.path(d,col); q=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{q}">')
    if style==0: s.rect(x-hw,y-h*.50,w,h*.10,band); s.rect(x-hw,y-h*.34,w,h*.10,band)
    if style==1: s.path(f'M{x-hw} {y-h*.38}'+''.join(f'l{w/8:.1f} {(-1)**i*h*.16:.1f}' for i in range(9)),stroke=band,sw=h*.07)
    if style==2: [s.circle(x-hw+w*(i+.5)/4,y-h*(.30 if i%2 else .48),h*.07,band) for i in range(4)]
    if style==3: s.rect(x-hw,y-h*.36,w,h*.40,band)
    s.path(f'M{x+hw*.25} {y-h-4}C{x+hw*.55} {y-h*.5} {x+hw*.5} {y-h*.3} {x+hw*.1} {y+2}H{x+hw+2}V{y-h-4}Z','#8a3f3a',opacity=.20); s.raw('</g>')
    s.path(f'M{x-hw*.70} {y-h*.62}C{x-hw*.84} {y-h*.5} {x-hw*.84} {y-h*.4} {x-hw*.74} {y-h*.28}' if shape!=1 else f'M{x-hw*.8} {y-h*.84}C{x-hw*.8} {y-h*.5} {x-hw*.6} {y-h*.3} {x-hw*.5} {y-h*.2}',stroke='#ffffff',sw=5,opacity=.65)
def board(x0,x1,y):
    s.rect(x0,y+16,x1-x0,16,'#a4552f',opacity=.35); s.rect(x0,y,x1-x0,18,'#cf7a45'); s.rect(x0,y,x1-x0,6,'#f0ab72'); 
for x0,x1 in ((-10,138),(1462,1610)):
    s.rect(x0,-10,x1-x0,640,'#e9965f'); s.rect(x0,-10,x1-x0,640,s.grad('#d98553','#e39a63'))
    e=x1-12 if x0<0 else x0; s.rect(e,-10,12,640,'#c06c3c'); s.rect(e+(9 if x0<0 else 0),-10,4,640,'#f3b27c')
    for y in (132,304,476): board(x0,x1-(12 if x0<0 else 0) ,y) if x0<0 else board(x0+12,x1,y)
small(22,132,74,104,0,'#5b6cff','#e6ecff',0); small(94,132,58,72,1,'#ffb71f','#fff3d0',2)
small(34,304,66,62,1,'#ff8a4a','#ffe3b8',1); small(98,304,52,118,2,'#7fc96a','#f3ffd9',0)
small(24,476,70,116,2,'#ffc93c','#c9683a',1); small(92,476,56,78,0,'#8f7bea','#efeaff',2)
small(1504,132,58,112,2,'#ff9d45','#fff0cf',1); small(1572,132,70,76,1,'#5b6cff','#dfe6ff',2)
small(1506,304,60,80,0,'#ffd04a','#7a53c0',0); small(1574,304,62,116,0,'#7fc96a','#eaffd6',1)
small(1510,476,64,72,1,'#8f7bea','#ffe28a',1); small(1578,476,60,112,2,'#ff8a4a','#fff0cf',2)

# ================================================================== painted patterns, drawn once and cut to the shape of each shard
def waves(step,wl,amp,sw,col,R=78):
    d=''; n=int(2*R/(wl/2))+1
    y=-R
    while y<=R: d+=f'M{f1(-R)} {f1(y)}q{f1(wl/4)} {f1(-2*amp)} {f1(wl/2)} 0'+f't{f1(wl/2)} 0'*(n-1); y+=step
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>'
s.defs.append('<g id="cw2t">'+waves(15,21,4.2,4.6,TEALL)+'</g>'); s.defs.append('<g id="cw2w">'+waves(37,76,12,11,PINKL)+'</g>')
DARKS='#17184f'
def shard(Q,x,y,rot,kind,sq=.60,th=9,dust=0,var=0,phase=(0,0),sh=(7,13),lift=0,tilt=0):
    """one broken piece. Q: outline around 0,0 seen from straight above; it is turned by rot, flattened by sq, then turned by tilt"""
    a,b=rad(rot),rad(tilt); m=(cos(b)*cos(a)-sin(b)*sin(a)*sq,sin(b)*cos(a)+cos(b)*sin(a)*sq,-cos(b)*sin(a)-sin(b)*cos(a)*sq,-sin(b)*sin(a)+cos(b)*cos(a)*sq)
    T=[(x+u*m[0]+v*m[2],y+u*m[1]+v*m[3]) for u,v in Q]
    top,low,lit=(TEAL,TEAL2,'#5fe3d3') if kind=='t' else (PINK,PINK2,'#ff9dbd')
    top=mix(lighten(top,var) if var>0 else darken(top,-var),'#cdb3a2',dust); lit=mix(lit,'#e0cdbf',dust); clay=mix(CLAY,'#8d6a63',dust)
    if sh: s.path(pd([(u+sh[0]+lift*.5,v+sh[1]+lift) for u,v in T]),DARKS,opacity=.55)
    side=mix(clay,'#5a2140',.30); D=pd(T)
    s.raw(f'<path d="{pd([(u,v+th) for u,v in T])}" fill="{side}" stroke="{side}" stroke-width="4" stroke-linejoin="round"/>')
    s.raw(f'<path d="{D}" fill="{top}" stroke="{top}" stroke-width="4" stroke-linejoin="round"/>')
    q=s.clip(f'<path d="{D}"/>')
    s.raw(f'<g clip-path="{q}"><use href="#cw2{"t" if kind=="t" else "w"}" transform="matrix({m[0]:.3f} {m[1]:.3f} {m[2]:.3f} {m[3]:.3f} {f1(x+phase[0])} {f1(y+phase[1])})"'+(f' opacity="{1-dust*1.3:.2f}"' if dust else '')+'/></g>')
    n=len(T); e=''                                       # light on the edges that face the window
    for (u,v),(u1,v1) in zip(T,T[1:]+T[:1]):
        ox,oy=(u+u1)/2-x,(v+v1)/2-y
        if ox*.5+oy<-6: e+=f'M{f1(u)} {f1(v)}L{f1(u1)} {f1(v1)}'
    s.path(e,stroke=lit,sw=3.6)

# ================================================================== Chip stands behind the table (the hands come last)
CX,CY,CS=800,230,340; K=CS/200; CC=c.a; ARM=darken(CC,.12)
W=lambda u,v: (CX+K*u,CY+K*v)
def limb(p,b,q): s.path(f'M{f1(p[0])} {f1(p[1])}Q{f1(b[0])} {f1(b[1])} {f1(q[0])} {f1(q[1])}',stroke=ARM,sw=17*K)
s.chip(CX,CY,CS,pose='stand',mood='happy',arms=False,shadow=False,look=(-7,8),shoes=c.d,color=CC)
with s.at(CX,CY,K):
    # a spotted headscarf with a knot
    s.path('M96 -84C120 -112 146 -108 150 -92C138 -92 124 -84 110 -74Z','#3441bd'); s.path('M98 -78C122 -84 142 -66 138 -48C126 -56 112 -62 98 -66Z',c.b)
    sc='M-104 -58C-108 -110 -84 -126 -46 -126H46C84 -126 108 -110 104 -58C66 -84 -66 -84 -104 -58Z'; s.path(sc,c.b); q=s.clip(f'<path d="{sc}"/>'); s.raw(f'<g clip-path="{q}">')
    for j in range(4):
        for i in range(13): s.circle(-108+i*19+(9.5 if j%2 else 0),-119+j*15,3.6,'#dfe4ff')
    s.path('M30 -130C70 -118 88 -96 84 -50H110V-130Z','#1f2a96',opacity=.45); s.raw('</g>'); s.path('M-92 -88C-90 -106 -76 -114 -56 -115',stroke='#8e9bff',sw=5); s.circle(100,-76,10,'#3441bd'); s.circle(98,-78,8,'#6f7dff')
    # clay on the face and on the case
    for x,y,a,b,t_ in ((-46,40,7,4.5,-20),(-39,48,4,3,0),(30,52,8,4,15),(-74,70,12,6,-10),(-57,76,4,3,0),(78,66,9,5,20)): 
        with s.at(x,y,1,t_): s.ellipse(0,0,a,b,'#c98a6b')
# ================================================================== the round table, slate with a wooden rim
TX,TY,TA,TB=800,880,880,512
s.ellipse(TX+10,TY+34,TA+20,TB+16,'#7a3b3a',opacity=.45)
s.ellipse(TX,TY+22,TA,TB,'#a4552f'); s.ellipse(TX,TY,TA,TB,s.grad('#ffc98c','#f0a057')); s.ellipse(TX,TY-3,TA-4,TB-4,'#ffdfb0'); s.ellipse(TX,TY+3,TA-6,TB-5,'#f3a964')
s.ellipse(TX,TY+4,TA-28,TB-20,'#8d4a2e'); s.ellipse(TX,TY+9,TA-30,TB-22,s.rgrad('#4a50c4','#363aa3','#262a80','#1d1f63',cx=.46,cy=.34,r=.62))
tc=s.clip(f'<ellipse cx="{TX}" cy="{TY+9}" rx="{TA-30}" ry="{TB-22}"/>')
s.raw(f'<g clip-path="{tc}">')
for pts,o in (([(530,392),(652,380),(716,1010),(500,1010)],.06),([(668,378),(800,376),(964,1010),(760,1010)],.05),([(812,376),(930,380),(1210,1010),(1020,1010)],.05),([(962,382),(1072,394),(1496,1010),(1290,1010)],.045)): s.poly(pts,'#ffffff',opacity=o)
for x,y,w in ((180,800,120),(700,470,90),(1010,500,130),(1380,900,140),(90,900,90),(900,560,70)): s.path(f'M{x} {y}q{w*.4} -10 {w} -2',stroke='#6a70dc',sw=5,opacity=.35)
s.raw('</g>')

# ================================================================== two crowds of shards inside chalk rings
RX,RY,SQ=262,157,.60
LC,RC=(385,748),(1215,748)
def ring(cx,cy,seed):
    r=random.Random(seed); Q=[P(cx,cy,RX*(1+r.uniform(-.012,.012)),a,RY*(1+r.uniform(-.014,.014))) for a in range(0,360,12)]
    s.path(smooth(Q,True),stroke=CHALK,sw=8,dash='58 7 120 5 86 9',opacity=.92)
    Q=[P(cx+2,cy+1,(RX+7)*(1+r.uniform(-.01,.01)),a,(RY+5)*(1+r.uniform(-.012,.012))) for a in range(-160,40,12)]; s.path(smooth(Q),stroke=CHALK,sw=3.5,dash='30 14 64 10',opacity=.6)
def crowd(cx,cy,kind,seed,n,gap=None):
    """n loose pieces, close together; gap: index of the place that is still free"""
    r=random.Random(seed); R0=RX-24; B=[P(0,0,R0*(1-.13*(.5+.5*sin(rad(a*3+seed*40)))),a) for a in range(0,360,15)]
    S=[]
    while len(S)<n:
        q=P(0,0,R0*math.sqrt(r.random())*.97,r.uniform(0,360))
        if all(math.dist(q,o)>R0*1.12/math.sqrt(n) for o in S): S.append(q)
    S=relax(S,B,2); C=cells(S,B); out=[]
    for i,(q,(x,y)) in enumerate(zip(C,S)):
        g=centre(q); k=r.uniform(.76,.86); Q=[((u-g[0])*k+r.uniform(-3,3),(v-g[1])*k+r.uniform(-3,3)) for u,v in shrink(q,2)]; out.append((cy+g[1]*SQ,cx+g[0],Q,r.uniform(-20,20),r.uniform(-60,60),r.uniform(-.10,.12),i))
    return sorted(out)
def lay(items,kind,skip=None):
    r=random.Random(3)
    for y,x,Q,tw,ph,var,i in items:
        if i==skip: continue
        # the glaze lines of each piece point their own way: turn the outline back so that only the pattern turns
        a=rad(-ph); q=[(u*cos(a)-v*sin(a),u*sin(a)+v*cos(a)) for u,v in Q]
        shard(q,x,y,ph+tw,kind,var=var,phase=(r.uniform(-9,9),r.uniform(-6,6)))
ring(*LC,1); ring(*RC,2)
A,B_=crowd(*LC,'t',11,25),crowd(*RC,'p',5,23)
near=lambda L,x,y: min(L,key=lambda q: math.hypot(q[1]-x,(q[0]-y)*1.6))
GA,GB=near(A,505,690),near(B_,1095,690)                   # the places that Chip is about to fill
lay(A,'t',GA[-1]); lay(B_,'p',GB[-1])

# ================================================================== two pots, glued again: cracks, one small hole
def pot(x,y,k,kind,seed,n,hole):
    t_=kind=='t'; col,col2,dk,pale=(TEAL,TEAL2,TEAL3,TEALL) if t_ else (PINK,PINK2,PINK3,PINKL); r=random.Random(seed)
    body=('M-62 14C-62 34 -44 42 -44 66C-44 100 -130 112 -130 182C-130 244 -74 284 -64 318L-74 336Q0 358 74 336L64 318C74 284 130 244 130 182C130 112 44 100 44 66C44 42 62 34 62 14Q0 34 -62 14Z' if t_ else
          'M-92 14C-92 34 -74 40 -75 60C-88 82 -156 110 -156 190C-156 260 -106 294 -92 318L-100 336Q0 362 100 336L92 318C106 294 156 260 156 190C156 110 88 82 75 60C74 40 92 34 92 14Q0 40 -92 14Z')
    W=140 if t_ else 166; lip=(64,17,49,11) if t_ else (94,24,75,16)
    with s.at(x,y,k):
        if t_:
            for sx in (-1,1):
                h=f'M{sx*42} 62C{sx*96} 22 {sx*186} 84 {sx*112} 150'; s.path(h,stroke=dk,sw=30); s.path(h,stroke=col if sx<0 else col2,sw=21); s.path(f'M{sx*62} 56C{sx*104} 40 {sx*150} 78 {sx*136} 112',stroke='#7fe9db' if sx<0 else '#3fc9bb',sw=5)
        cp=s.clip(f'<path d="{body}"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(-W-4,0,2*W+8,364,dk)
        # the glaze lines run round the pot
        L=''; step,wl,amp=(17,23,4.4) if t_ else (42,84,13)
        y0=20
        while y0<390:
            m=int(2*W/(wl/2))+2; L+=smooth([(-W+i*wl/2,y0-26*((-W+i*wl/2)/W)**2+(amp if i%2 else -amp)) for i in range(m)],k=.24); y0+=step
        i_=s._id('w'); s.defs.append(f'<path id="{i_}" d="{L}" fill="none" stroke="{pale}" stroke-width="{5 if t_ else 12}"/>')
        B=[(-W-6,-6),(W+6,-6),(W+6,366),(-W-6,366)]; S=[]
        while len(S)<n:
            q=(r.uniform(-W,W),r.uniform(6,356))
            if all(math.dist(q,o)>1.15*math.sqrt(2*W*364/n)*.72 for o in S): S.append(q)
        S=relax(S,B,1); C=cells(S,B); H=min(range(n),key=lambda i: math.dist(S[i],hole))
        for i,Q in enumerate(C):
            q=shrink(Q,3.1)
            if not q: continue
            if i==H:                                      # one piece is missing
                g=centre(q); q=shrink(Q,9); s.poly(shrink(Q,1),mix(CLAY,dk,.25)); s.poly(q,'#2b1033'); s.poly([(u,v+9) for u,v in cut(q,0,1,g[1])]+[] ,'#3d1744') if 0 else None; continue
            v=r.uniform(-.10,.10); f=lighten(col,v) if v>0 else darken(col,-v); g=centre(q); a,dx,dy=r.uniform(-1.8,1.8),r.uniform(-2.5,2.5),r.uniform(-4,4) if t_ else r.uniform(-5,5)
            z=s.clip(f'<path d="{pd(q)}"/>'); s.path(pd(q),f,f,2.5); s.raw(f'<g clip-path="{z}"><use href="#{i_}" transform="rotate({a:.1f} {f1(g[0])} {f1(g[1])}) translate({f1(dx)} {f1(dy)})"/></g>')
        for d in (('M26 -4L20 66C22 100 92 122 92 182C92 244 42 288 34 318L40 366H150V-4Z','M50 -4L36 66C38 98 116 116 116 182C116 244 62 284 54 318L62 366H150V-4Z') if t_ else ('M56 -4L42 60C50 86 110 112 110 190C110 258 62 294 50 318L56 366H180V-4Z','M80 -4L62 60C74 84 138 110 138 190C138 258 90 294 78 318L86 366H180V-4Z')): s.path(d,'#1a1d63',opacity=.20)
        s.raw('</g>')
        s.path(f'M{-W*.76} 150C{-W*.86} 178 {-W*.84} 206 {-W*.74} 230',stroke='#ffffff',sw=11,opacity=.8); s.circle(-W*.63,252,6,'#ffffff',opacity=.8)
        a,b,e,f=lip; s.ellipse(0,18,a,b,dk); s.ellipse(0,13,a,b,s.grad(lighten(col,.45),col,angle=0)); s.ellipse(0,14,e,f,'#2b1033')
def voice(x0,y0,x1,y1,A,n,w,col,dk,env):
    L=math.hypot(x1-x0,y1-y0); nx,ny=-(y1-y0)/L,(x1-x0)/L; N=int(max(n*14,96)); Q=[]
    for i in range(N+1): u=i/N; o=A*env(u)*sin(2*pi*n*u); Q.append((x0+(x1-x0)*u+nx*o,y0+(y1-y0)*u+ny*o))
    d='M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in Q); q=s.clip(f'<path d="M-10 -10H1610V{PY-3}H-10Z"/>'); s.raw(f'<g clip-path="{q}"><g transform="translate(5 8)">'); s.path(d,stroke=dk,sw=w,opacity=.32); s.raw('</g></g>'); s.path(d,stroke=col,sw=w); s.path(d,stroke='#ffffff',sw=w*.46)
PY=172
s.raw(f'<g clip-path="{tc}">')
for x,w in ((334,128),(1336,152)): s.ellipse(x,PY+334,w,32,DARKS,opacity=.6)
s.raw('</g>')
pot(300,PY,.98,'t',4,25,(56,214)); pot(1300,PY,.98,'p',9,23,(66,190))
voice(300,PY+13,300,-30,42,6.6,15,TEAL2,'#8c4a3a',lambda u:min(1,.18+2.6*u)*(.30+.70*abs(sin(pi*(1.55*u+.12)))**1.3)); voice(1300,PY+13,1300,-30,52,2.35,25,PINK,'#8c4a3a',lambda u:min(1,.06+2.2*u)*(.62+.38*abs(sin(pi*(1.5*u+.1)))))
def plate(x,y,text,col):
    w,h=186,58; s.rect(x-w/2+6,y-h/2+9,w,h,DARKS,r=12,opacity=.6); s.rect(x-w/2,y-h/2,w,h,'#fff6e6',r=12); s.rect(x-w/2+6,y-h/2+6,w-12,h-12,'none',r=8,stroke=col,sw=4); s.label(x,y,text,size=40)
plate(300,532,'Voice 1',TEAL2); plate(1300,532,'Voice 2',PINK2)

# ================================================================== chalk words
s.label(800,466,'Different: far',size=54,color=CHALK)
def chalkarrow(pts,sw=8,both=True):
    s.path(smooth(pts),stroke=CHALK,sw=sw,opacity=.95)
    ends=[(pts[-1],pts[-2])]+([(pts[0],pts[1])] if both else [])
    for (x,y),(u,v) in ends:
        a=math.degrees(math.atan2(y-v,x-u)); p,q=P(x,y,30,a+148),P(x,y,30,a-148); s.path(f'M{f1(p[0])} {f1(p[1])}L{f1(x)} {f1(y)}L{f1(q[0])} {f1(q[1])}',stroke=CHALK,sw=sw,opacity=.95)
chalkarrow([P(800,690,200,a,150) for a in range(-164,-15,12)])
s.label(322,950,'Alike: close',size=50,color=CHALK); s.label(1278,950,'Alike: close',size=50,color=CHALK)

# ================================================================== the microphone, the heap and its box: one recording
def mic(x,y,k):
    with s.at(x,y,k):
        s.rect(-11,70,22,130,'#7f88c9'); s.rect(2,70,9,130,'#5a62a6')
        s.path('M-76 -8C-78 92 78 92 76 -8',stroke='#a0650c',sw=20); s.path('M-76 -10C-78 88 78 88 76 -10',stroke=GOLD,sw=13); s.path('M-70 22C-60 58 -36 72 -10 76',stroke=GOLDL,sw=4)
        s.rect(-56,-92,118,176,'#14154a',r=58); s.rect(-60,-96,118,176,s.grad('#ffffff','#d5dbfa','#99a3dc',angle=20),r=58)
        q=s.clip('<path d="M-52 -4V-38a51 51 0 0 1 102 0V-4Z"/>'); s.raw(f'<g clip-path="{q}">'); s.rect(-54,-92,108,90,'#2b2f78')
        for j in range(6): s.rect(-54,-86+j*15,108,6,'#8f99de')
        for x_ in (-26,0,26): s.rect(x_-3,-92,6,92,'#b9c2f2')
        s.path('M20 -92C54 -60 54 -20 40 0H60V-92Z','#14154a',opacity=.35); s.raw('</g>')
        s.rect(-60,-6,118,24,GOLD2); s.rect(-60,-6,118,17,GOLD); s.rect(-60,-6,118,5,GOLDL); s.circle(0,42,13,'#5d1330'); s.circle(0,41,10,'#ff3b4e'); s.circle(-3,38,3.4,'#ffd0d4')
        s.path('M-44 -46a40 40 0 0 1 20 -34',stroke='#ffffff',sw=8); s.rect(-52,30,9,24,'#ffffff',r=4.5)
        for sx in (-1,1): s.circle(sx*76,-12,13,'#a0650c'); s.circle(sx*76-1,-14,11,GOLDL)
mic(800,640,.92)
def rough(r,R0):
    n=r.choice((4,5,5,6)); o=r.uniform(0,360); return [P(0,0,R0*r.uniform(.72,1.08),o+360*i/n+r.uniform(-17,17)) for i in range(n)]
def heap(cx,y0,y1,w0,w1,seed):
    r=random.Random(seed); s.path(f'M{cx-w1-14} {y1+8}C{cx-w1*.8} {y1-60} {cx-w0*1.3} {y0+4} {cx} {y0+2}S{cx+w1*.8} {y1-60} {cx+w1+14} {y1+8}Z','#33204f')
    L=[]; rows=8; k=0
    for j in range(rows):
        u=j/(rows-1); y=y0+(y1-y0)*u; w=w0+(w1-w0)*u**.72; m=max(2,round(2*w/50)+1)
        for i in range(m): L.append((y+r.uniform(-9,9),cx-w+2*w*(i+(.5 if j%2 else .28)*.9)/m+r.uniform(-7,7)))
    L.sort(); kinds=[('t','p')[i%2] for i in range(len(L))]
    for i in range(0,len(kinds)-3,4): z=kinds[i:i+4]; r.shuffle(z); kinds[i:i+4]=z
    for (y,x),kd in zip(L,kinds): shard(rough(r,r.uniform(31,41)),x,y,r.uniform(0,360),kd,sq=r.uniform(.55,.95),th=7,dust=.10,var=r.uniform(-.14,.10),tilt=r.uniform(-40,40),sh=(4,9),phase=(r.uniform(-9,9),r.uniform(-9,9)))
s.poly([(590,980),(1016,980),(1078,1000),(604,1000)],DARKS,opacity=.6)
s.poly([(604,872),(996,872),(1022,896),(578,896)],'#5c2c26'); s.poly([(604,872),(612,872),(590,896),(578,896)],'#e8955a'); s.poly([(996,872),(988,872),(1010,896),(1022,896)],'#b9623c')
heap(800,742,894,64,186,7)
s.rect(576,894,448,94,'#8d4a2e',r=6); s.rect(576,892,448,90,s.grad('#f3a964','#dd8550'),r=6); s.rect(576,892,448,8,'#ffd3a0',r=4)
s.rect(604,911,392,57,'#fff6e6',r=9)
q=''.join(('M' if i==0 else 'L')+f'{f1(624+i*1.5)} {f1(940+13*sin(i*1.5/5.2))}' for i in range(53)); w_=''.join(('M' if i==0 else 'L')+f'{f1(624+i*1.5)} {f1(940+17*sin(i*1.5/12.6+.6))}' for i in range(53))
s.path(w_,stroke=PINK,sw=9); s.path(q,stroke=TEAL2,sw=5)
s.label(850,939,'One recording',size=41)
for x in (590,1010): s.circle(x,940,6,'#8d4a2e'); s.circle(x-1,939,4.5,'#ffe0b8')
r=random.Random(5)                                       # crumbs beside the box
for x,y,q in ((540,938,TEAL),(556,962,PINK),(522,964,CLAY),(1050,930,PINK),(1066,958,TEAL)):
    Q=[P(x,y,r.uniform(8,14),a+r.uniform(-22,22),r.uniform(5,8)) for a in (20,110,200,290)]; s.poly([(u+3,v+7) for u,v in Q],DARKS,opacity=.55); s.poly([(u,v+4) for u,v in Q],'#7d3542'); s.poly(Q,q)

# ================================================================== Chip's hands reach over the table
def hand(g,kind,flip,var,hx,hy):
    """a shard held between finger and thumb, on its way down to its free place in the crowd"""
    y,x,Q=g[0],g[1],g[2]; pts=[(u*1.16+x,v*1.16*SQ+y) for u,v in Q]; s.path(pd(pts),'#14154a',opacity=.45); s.path(pd(pts),stroke=CHALK,sw=4.5,dash='11 9',opacity=.85)
    sx=-1 if flip else 1; G=K*.98
    limb(W(-100*sx,18),(hx+sx*14,300),(hx,hy-12))
    shard([(u*1.26,v*1.26) for u,v in Q],hx-sx*2,hy+66,sx*-6,kind,sq=.96,th=8,sh=None,var=var)
    with s.at(hx,hy,G):
        s.path('M-15 -14C-24 -2 -22 12 -15 18H13C22 12 23 -2 14 -14Z','#ffffff'); s.path('M14 -14C23 -2 22 12 13 18L6 18C14 8 14 -4 8 -14Z','#ddd5f3')
        for u,a,h in ((-13,13,27),(-2,2,32),(9,-10,27)):
            with s.at(u,8,1,a): s.rect(-6.2,-4,12.4,h,'#ffffff',r=6.2)
        for u,a in ((-8,9),(4,-4)):
            with s.at(u,12,1,a): s.line(0,0,0,16,'#c9bfe8',2.8)
        s.rect(-17,-23,33,13,'#ffffff',r=6.5); s.path('M-9 -10.500H14',stroke='#ddd5f3',sw=3.5)
hand(GA,'t',False,.02,500,494); hand(GB,'p',True,.0,1100,494)

# ================================================================== brushes and glue in the near corners
def jar(x,y):
    s.poly([(x-50,y),(x+58,y),(x+130,y+20),(x+60,y+34),(x-40,y+30)],DARKS,opacity=.6)
    s.ellipse(x,y-118,64,16,'#ffffff'); s.ellipse(x,y-116,53,11,'#5c3a52')
    for dx,a,h,col,tip in ((-30,-13,196,'#ffb71f','#f7e3c4'),(2,3,226,'#ff8a4a','#8d4a2e'),(27,9,176,'#7fc96a','#f7e3c4')):
        with s.at(x+dx,y-90,1,a): s.rect(-7,-h+76,14,h-60,col,r=6); s.rect(2,-h+76,5,h-60,darken(col,.22),r=2.5); s.rect(-11,-h+52,22,28,'#cfd6f3',r=3); s.rect(3,-h+52,8,28,'#97a1d4',r=2); s.path(f'M-13 {-h+54}C-19 {-h+24} -6 {-h+8} 2 {-h-8}C10 {-h+10} 18 {-h+26} 13 {-h+54}Z',tip); s.path(f'M4 {-h+50}C8 {-h+30} 8 {-h+14} 2 {-h-8}C10 {-h+10} 18 {-h+26} 13 {-h+54}Z',darken(tip,.18))
    side=f'C{x+76} {y-60} {x+68} {y-8} {x+50} {y+4}Q{x} {y+22} {x-50} {y+4}C{x-68} {y-8} {x-76} {y-60} {x-64} {y-118}'
    s.path(f'M{x+64} {y-118}{side}A64 16 0 0 0 {x+64} {y-118}Z','#fff1da'); q=s.clip(f'<path d="M{x+64} {y-118}{side}A64 16 0 0 0 {x+64} {y-118}Z"/>'); s.raw(f'<g clip-path="{q}">')
    for yy,w in ((-72,16),(-42,8),(-24,16)): s.path(f'M{x-80} {y+yy-6}Q{x} {y+yy+16} {x+80} {y+yy-6}',stroke='#4b5cf0',sw=w)
    s.path(f'M{x+26} {y-130}C{x+46} {y-60} {x+36} {y-10} {x+10} {y+24}H{x+90}V{y-130}Z','#7a4a6a',opacity=.24); s.raw('</g>')
    s.path(f'M{x-64} {y-118}A64 16 0 0 0 {x+64} {y-118}H{x+53}A53 11 0 0 1 {x-53} {y-116}Z','#ffffff'); s.path(f'M{x-56} {y-92}C{x-61} {y-60} {x-57} {y-30} {x-48} {y-14}',stroke='#ffffff',sw=6)
jar(54,962)
def glue(x,y):
    s.poly([(x-70,y),(x+60,y),(x+120,y+22),(x-40,y+34)],DARKS,opacity=.6)
    d=f'M{x-76} {y-92}C{x-92} {y-40} {x-84} {y-6} {x-60} {y+4}Q{x} {y+24} {x+60} {y+4}C{x+84} {y-6} {x+92} {y-40} {x+76} {y-92}Z'; s.path(d,GOLD); q=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{q}">')
    s.path(f'M{x+30} {y-100}C{x+54} {y-50} {x+44} {y-10} {x+14} {y+26}H{x+100}V{y-100}Z',GOLD2); s.path(f'M{x-60} {y-94}H{x-6}V{y-66}C{x-6} {y-52} {x-24} {y-52} {x-24} {y-66}V{y-72}C{x-24} {y-80} {x-38} {y-80} {x-38} {y-70}V{y-40}C{x-38} {y-24} {x-60} {y-24} {x-60} {y-40}Z','#fffaf0'); s.raw('</g>')
    s.ellipse(x,y-92,77,19,GOLDL); s.ellipse(x,y-90,65,13,'#fffaf0'); s.ellipse(x+6,y-88,50,8,'#eadfd2')
    with s.at(x-10,y-96,1,38): s.rect(-9,-150,18,128,'#c9683a',r=8); s.rect(2,-150,7,128,'#97482f',r=3); s.rect(-13,-40,26,24,'#cfd6f3',r=3); s.rect(4,-40,9,24,'#97a1d4',r=2); s.path('M-14 -18H14L10 6Q0 14 -10 6Z','#f7e3c4')
    s.path(f'M{x-64} {y-66}C{x-74} {y-40} {x-70} {y-22} {x-60} {y-10}',stroke=GOLDL,sw=6)
glue(1540,948)
print('gaps',[(round(g[1]),round(g[0])) for g in (GA,GB)])

s.save('/home/user/sky-book/art/carnegie-mellon-watanabe-2.svg')
