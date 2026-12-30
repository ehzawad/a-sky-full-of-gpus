import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('clemson-huang-1','plum-night',title='Two ways down from the paint tower',desc='A playground tower at dusk. Up on the tower, pictures get new paint. On the left, a picture that has come down the slide shows only swirls, and jigsaw bits of a volcano lie along its way. On the right, Chip climbs back down the ladder with a picture whose volcano is whole. The first photo of the volcano hangs in between.')
c=s.c
INK=c.ink

# ------------------------------------------------------------------ the pictures: one photo, and the same photo after 20 rounds of new paint
PW,PH=320,262
PLUME=[(165,64,17),(172,44,21),(190,27,25),(216,14,28)]
def slope(y):
    """left and right edge of the volcano at height y (concave sides)"""
    t=max(0,(y-74)/134); return 140-124*t**1.42,186+122*t**1.42
def snowline(x): return 124+15*math.sin(x/9.5+.6)+7*math.sin(x/4.2)
def region(x,y):
    if y>208+6*math.sin(x/33): return 'land'
    if y>74:
        a,b=slope(y)
        if a<x<b: return 'snow' if y<snowline(x) else 'rock'
    return 'smoke' if any(math.hypot(x-a,y-b)<q for a,b,q in PLUME) else 'sky'
def strokes(lost,seed=3,step=12.2,sw=11.6):
    """thick brush strokes that follow a field of swirls; their colour comes from what the picture shows at that spot"""
    r=random.Random(seed); out=[]
    vs=[(82,84,1),(240,72,-1),(166,186,1),(298,206,-1),(16,206,-1)] if lost else [(66,72,1),(270,82,-1)]
    def flow(x,y,g):
        if g=='sky':
            vx,vy=.55,.35*math.sin(x/36)
            for a,b,q in vs: dx,dy=x-a,y-b; d=math.hypot(dx,dy)+1; w=math.exp(-(d/62)**2)*3; vx+=w*(-q*dy-.12*dx)/d; vy+=w*(q*dx-.12*dy)/d
            return vx,vy
        if g=='smoke': return -(y-40)/40+.5,-.9
        if g in('snow','rock'): return (x-163)/104,1
        return 1,.35*math.cos(x/26)
    def col(x,y,g):
        if g=='sky':
            d,a,b,q=min((math.hypot(x-a,y-b),a,b,q) for a,b,q in vs); e=(d-math.atan2(y-b,x-a)*q*3.5)/10
            if d<58: return ['#ffd447','#ff9a3d','#7df0e2','#19b7cf','#3b5bf0','#2436c9'][int(e)%6]
            if d<78: return ['#19b7cf','#7df0e2','#3b5bf0','#2436c9'][int(e)%4]
            return ['#2436c9','#3b5bf0','#19b7cf','#4a2be0','#3b5bf0'][int((y+12*math.sin(x/36))/13)%5]
        if g=='smoke': return r.choice(['#ffd3e6','#ffffff','#ffb0d4'])
        if g=='snow': return r.choice(['#ffffff','#ffffff','#e4f2ff']) if x<166 else r.choice(['#bcd6ff','#d6e8ff','#a5c0ff'])
        if g=='rock': return r.choice(['#ff5fa2','#ff7f8f','#f04a94','#ff9a72']) if x<162 else r.choice(['#8a1f7a','#a82583','#6f1a78','#c22d86'])
        return r.choice(['#1f9d6b','#36c98a','#ffb13d','#ff7a3d','#16805c','#36c98a'])
    g_=(lambda x,y:'sky') if lost else region
    Q=[(x*step+r.uniform(-4,4),y*step*.9+r.uniform(-4,4)) for y in range(-1,int(PH/step/.9)+2) for x in range(-1,int(PW/step)+2)]; r.shuffle(Q)
    Q.sort(key=lambda p:dict(sky=0,smoke=1,rock=2,snow=3,land=4)[g_(*p)])
    for x,y in Q:
        g=g_(x,y); L=r.uniform(24,44)*(.7 if g in('smoke','snow') else 1); T=[(x,y)]; a,b=x,y
        for _ in range(3):
            u,v=flow(a,b,g); m=math.hypot(u,v)+1e-6; na,nb=a+u/m*L/3,b+v/m*L/3
            if g_(na,nb)!=g: break
            a,b=na,nb; T.append((a,b))
        if len(T)<2:
            if g!='sky': continue
            T.append((x+.5,y))
        w=sw*dict(sky=1,smoke=.9,rock=.8,snow=.72,land=.86)[g]; n=[f'{p:.0f} {q:.0f}' for p,q in T]
        out.append(f'<path d="{f"M{n[0]}C{n[1]} {n[2]} {n[3]}" if len(n)==4 else "M"+"L".join(n)}" stroke="{col(x,y,g)}"'+(f' stroke-width="{w:.1f}"' if g!='sky' else '')+'/>')
    return f'<g fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="{sw}">{"".join(out)}</g>'
D_=lambda pts:'M'+'L'.join(f'{a:.0f} {b:.0f}' for a,b in pts)+'Z'
def cone(lit,dark,snow,snowd):
    """the volcano itself: lit side, shadow side, snow cap with a jagged edge"""
    Y=[74+140*k/12 for k in range(13)]; l=[(slope(y)[0],y) for y in Y][::-1]+[(163,81)]+[(slope(y)[1],y) for y in Y]
    edge=[(x,snowline(x)) for x in range(110,222,4) if slope(snowline(x))[0]-2<x<slope(snowline(x))[1]+2]; R=[(slope(y)[1],y) for y in(86,98,110)]; r=[p for p in edge if p[0]>172]
    return f'<path d="{D_(l)}" fill="{lit}"/><path d="{D_([(170,82)]+[p for p in l if p[0]>180]+[(196,214),(178,150)])}" fill="{dark}"/><path d="{D_([(142,72),(163,81),(184,72)]+R+edge[::-1]+[(slope(y)[0],y) for y in(110,98,86)])}" fill="{snow}"/><path d="{D_([(170,80),(184,72)]+R+r[::-1])}" fill="{snowd}"/>'
s.defs.append('<clipPath id="chabox"><rect width="320" height="262"/></clipPath>')
s.defs.append('<g id="chakept" clip-path="url(#chabox)"><rect width="320" height="262" fill="#2a3fd6"/>'+''.join(f'<circle cx="{a}" cy="{b}" r="{q}" fill="#ffb0d4"/>' for a,b,q in PLUME)+cone('#f04a94','#8a1f7a','#ffffff','#bcd6ff')+'<path d="M0 206Q80 216 160 208T320 208V262H0Z" fill="#1f9d6b"/>'+strokes(False)+'</g>')
s.defs.append('<g id="chalost" clip-path="url(#chabox)"><rect width="320" height="262" fill="#2a3fd6"/>'+strokes(True)+'</g>')
s.defs.append('<g id="chastyle"><use href="#chalost" transform="translate(320 0) scale(-1 1)"/></g>')
s.defs.append('<linearGradient id="chaday" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3f9df2"/><stop offset=".8" stop-color="#cdeeff"/></linearGradient>')
puff=''.join(f'<circle cx="{a}" cy="{b}" r="{q-3}" fill="#ffffff"/>' for a,b,q in PLUME)+''.join(f'<circle cx="{a+4}" cy="{b+5}" r="{q-9}" fill="#dfe9f5"/>' for a,b,q in PLUME)
firs=''.join(f'<path d="M{x-9} {y:.0f}L{x} {y-24-(x*7)%9:.0f}L{x+9} {y:.0f}Z" fill="{["#1e6b4a","#2a8455","#185a41"][(x//11)%3]}"/>' for x,y in [(x,214+5*math.sin(x/33)) for x in range(-2,330,11)])
s.defs.append(f'<g id="chaphoto" clip-path="url(#chabox)"><rect width="320" height="262" fill="url(#chaday)"/><g fill="#ffffff"><ellipse cx="62" cy="58" rx="42" ry="13"/><ellipse cx="80" cy="48" rx="24" ry="15"/><ellipse cx="282" cy="92" rx="34" ry="10"/><ellipse cx="270" cy="84" rx="18" ry="11"/></g>{puff}'+cone('#8d7f8f','#5d5570','#ffffff','#c9d8ea')+f'<path d="M0 208Q80 216 160 208T320 208V262H0Z" fill="#3f9a5c"/>{firs}<path d="M0 226Q90 216 180 226T320 224V262H0Z" fill="#54b36a"/><path d="M60 262Q120 232 210 236T320 246V262Z" fill="#5fc4ea"/><path d="M150 246H230M190 254H290" stroke="#ffffff" stroke-width="4" stroke-linecap="round"/></g>')
# jigsaw bits: the grid is 5 x 4, tabs and holes match between neighbours
GX,GY=PW/5,PH/4
def edge_(x0,y0,x1,y1,t):
    """one edge of a jigsaw piece from corner to corner; t = 1 tab to the left of travel, -1 to the right, 0 straight"""
    if not t: return f'L{f1(x1)} {f1(y1)}'
    dx,dy=x1-x0,y1-y0; nx,ny=dy*t,-dx*t; p=lambda a,b:f'{f1(x0+dx*a+nx*b)} {f1(y0+dy*a+ny*b)}'
    return f'C{p(.2,-.02)} {p(.36,-.05)} {p(.39,.03)}C{p(.42,.1)} {p(.27,.14)} {p(.3,.22)}C{p(.34,.32)} {p(.66,.32)} {p(.7,.22)}C{p(.73,.14)} {p(.58,.1)} {p(.61,.03)}C{p(.64,-.05)} {p(.8,-.02)} {p(1,0)}'
def jig(i,j):
    x,y=i*GX,j*GY; v=lambda i,j:0 if i in(0,5) else (1 if (i+j)%2 else -1); h=lambda i,j:0 if j in(0,4) else (1 if (i*2+j)%3 else -1)
    return f'M{f1(x)} {f1(y)}'+edge_(x,y,x+GX,y,h(i,j))+edge_(x+GX,y,x+GX,y+GY,v(i+1,j))+edge_(x+GX,y+GY,x,y+GY,-h(i,j+1))+edge_(x,y+GY,x,y,-v(i,j))+'Z'
made=set()
def bit(i,j,x,y,z=1,rot=0,flat=1,ground=False):
    """a loose bit of the volcano picture; x,y = centre. flat < 1 lays it down; ground adds its shadow"""
    if (i,j) not in made: made.add((i,j)); s.defs.append(f'<clipPath id="chaj{i}{j}"><path d="{jig(i,j)}"/></clipPath><g id="chab{i}{j}" transform="translate({f1(-(i+.5)*GX)} {f1(-(j+.5)*GY)})"><path d="{jig(i,j)}" fill="#fff3d6" stroke="#fff3d6" stroke-width="7" stroke-linejoin="round"/><g clip-path="url(#chaj{i}{j})"><use href="#chakept"/></g></g><path id="chak{i}{j}" d="{jig(i,j)}" transform="translate({f1(-(i+.5)*GX)} {f1(-(j+.5)*GY)})" stroke-width="7" stroke-linejoin="round"/>')
    m=lambda dx,dy:f'translate({f1(x+dx)} {f1(y+dy)}) scale({z} {round(z*flat,3)}) rotate({rot})'
    if ground: s.raw(f'<use href="#chak{i}{j}" transform="{m(9*z,9*z)}" fill="{SHADOW}" stroke="{SHADOW}"/>')
    s.raw(f'<use href="#chak{i}{j}" transform="{m(1.5*z,6*z)}" fill="#a8652a" stroke="#a8652a"/><use href="#chab{i}{j}" transform="{m(0,0)}"/>')

# ------------------------------------------------------------------ a small camera: x right, y up, z toward the reader (metres)
F,D,CH,HOR,PX=1700,17,3.6,500,745
def K(z): return F/(D-z)
def P(x,y,z): k=K(z); return PX+x*k,HOR+(CH-y)*k
def quad(*p,fill,stroke=None,sw=0): return s.poly([P(*q) for q in p],fill,stroke,sw)
def ln(d,col,sw,**k): return s.path(d,stroke=col,sw=sw,**k)
def seg_(a,b,col,sw,**k): return s.line(*a,*b,col,sw,**k)
def drop(x,y,z): return P(x+.16*y,0,z-.07*y)                             # where a point throws its shadow on the lawn
def fade(col,o0,o1=0,mid=.55):
    """a soft light: a gradient that fades out, no blur"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o0*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></radialGradient>'); return f'url(#{i})'
def star4(x,y,z,col,op=None):
    e=z*.3; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)
def inside(shape,*draw):
    """draw paths (d, colour, opacity) clipped to a shape, so that shading never leaves it"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d,q,o in draw: s.path(d,q,opacity=o)
    s.raw('</g>')
SHADOW='#237487'

# ------------------------------------------------------------------ dusk sky, moon, hills
s.rect(-2,-2,1604,540,s.grad('#1f0f4d','#35187a','#6327a6','#b445b4','#ff8fae','#ffc08f'))
R=random.Random(5)
STR=((468,160,250,150,-12,34,8,3),(1024,160,1290,204,1612,34,9,2,43))              # the two strings of pennants
def clear_of(x,y):
    """no star half hidden behind a string, a ladder top or the kite"""
    if math.hypot(x-184,y-262)<88 or math.hypot(x-1146,y-216)<26: return False
    return all(math.hypot(x-((1-t)**2*a+2*t*(1-t)*c_+t*t*e),y-((1-t)**2*b+2*t*(1-t)*d+t*t*f))>13 for a,b,c_,d,e,f,*_ in STR for t in [k/60 for k in range(61)])
for _ in range(90):
    x,y=R.uniform(10,1590),R.uniform(8,300)
    if 440<x<1050 or math.hypot(x-196,y-196)<120: continue
    a=(star4 if R.random()<.35 else lambda x,y,z,q:s.circle(x,y,z*.42,q)),R.uniform(4,9),R.choice(['#ffffff','#ffe08a','#ffc3ec'])
    if clear_of(x,y): a[0](x,y,a[1],a[2])
for x,y,w,q in((60,420,300,'#e98bd0'),(1330,330,300,'#c867c8'),(1560,430,360,'#f3a3cf')): s.cloud(x,y,w,q,shade=False); s.cloud(x+w*.05,y+4,w*.8,lighten(q,.18),shade=False)
def hill(pts,col,edge):
    d=f'M-10 {pts[0][1]}'; 
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]): d+=f'C{f1((x0+x1)/2)} {y0} {f1((x0+x1)/2)} {y1} {x1} {y1}'
    s.path(d+'V560H-10Z',col); ln(d,edge,6)
def kite(x,y,k,rot,end):
    """a kite high over the meadow; end = where its string goes down behind the hills"""
    a=math.radians(rot); W=lambda u,v:(x+k*(u*math.cos(a)-v*math.sin(a)),y+k*(u*math.sin(a)+v*math.cos(a)))
    c0,b0=W(0,-24),W(0,96)
    ln(f'M{f1(c0[0])} {f1(c0[1])}Q{f1(c0[0]+70)} {f1(c0[1]+150)} {end[0]} {end[1]}','#ffd9ef',3)
    T=[b0]+[(b0[0]+u,b0[1]+v) for u,v in ((-26,22),(-14,52),(-56,64),(-56,96))]
    d=f'M{f1(T[0][0])} {f1(T[0][1])}'
    for i in range(len(T)-1):
        p0,p1,p2,p3=T[max(0,i-1)],T[i],T[i+1],T[min(len(T)-1,i+2)]; d+=f'C{f1(p1[0]+(p2[0]-p0[0])/6)} {f1(p1[1]+(p2[1]-p0[1])/6)} {f1(p2[0]-(p3[0]-p1[0])/6)} {f1(p2[1]-(p3[1]-p1[1])/6)} {f1(p2[0])} {f1(p2[1])}'
    ln(d,'#fff3d6',5)
    for (u,v),q,g in zip(T[1:],('#ffd447','#4fe0d2','#ff8b4a','#ffd447'),(20,-30,34,-14)):
        with s.at(u,v,1,g): s.poly([(0,0),(-17,-10),(-17,10)],q,q,4); s.poly([(0,0),(17,-10),(17,10)],darken(q,.2),darken(q,.2),4); s.circle(0,0,4.5,'#fff3d6')
    with s.at(x,y,k,rot):
        s.poly([(0,-96),(0,-24),(-66,-24)],'#ffd447'); s.poly([(0,-96),(66,-24),(0,-24)],'#ff8b4a'); s.poly([(-66,-24),(0,-24),(0,96)],'#3b5bf0'); s.poly([(0,-24),(66,-24),(0,96)],'#4fe0d2')
        ln('M-66 -24H66M0 -96V96','#fff3d6',4.5); ln('M-60 -28L-5 -87','#fff6d8',5); s.circle(0,-24,7,'#fff3d6')
kite(184,262,.80,22,(420,486))
hill([(-10,452),(230,424),(520,470),(800,428),(1120,462),(1370,410),(1610,450)],'#a546b0','#d676c8')
def house(x,y,k,wall,roof):
    s.rect(x-22*k,y-26*k,44*k,28*k,wall); s.rect(x+8*k,y-26*k,14*k,28*k,darken(wall,.25)); s.poly([(x-28*k,y-25*k),(x,y-50*k),(x+28*k,y-25*k)],roof); s.poly([(x,y-50*k),(x+28*k,y-25*k),(x+7*k,y-25*k)],darken(roof,.25)); s.rect(x-14*k,y-18*k,11*k,11*k,'#ffe28a',r=2); s.rect(x+1*k,y-18*k,8*k,20*k,darken(roof,.45),r=2)
hill([(-10,486),(170,470),(420,492),(720,474),(1010,492),(1300,470),(1610,488)],'#6f2f9e','#a457c4')
house(474,489,1.0,'#ffd3b5','#d4426f')
def tree(x,y,h,col,trunk='#4a2368'):
    """round tree: a heap of leaf balls, lit from the top left"""
    s.poly([(x-h*.05,y),(x-h*.035,y-h*.5),(x+h*.035,y-h*.5),(x+h*.055,y)],trunk); s.rect(x+h*.01,y-h*.45,h*.03,h*.45,darken(trunk,.35))
    B=[(-.24,-.52,.17),(.24,-.5,.18),(0,-.46,.18),(-.17,-.74,.18),(.17,-.74,.18),(0,-.86,.17)]
    s.raw(f'<g fill="{darken(col,.22)}">'+''.join(f'<circle cx="{f1(x+a*h+h*.018)}" cy="{f1(y+b*h+h*.022)}" r="{f1(q*h)}"/>' for a,b,q in B)+f'</g><g fill="{col}">'+''.join(f'<circle cx="{f1(x+a*h-h*.02)}" cy="{f1(y+b*h-h*.02)}" r="{f1(q*h*.86)}"/>' for a,b,q in B)+f'</g><g fill="{lighten(col,.2)}">'+''.join(f'<circle cx="{f1(x+a*h-h*.055)}" cy="{f1(y+b*h-h*.06)}" r="{f1(q*h*.42)}"/>' for a,b,q in B if a<.2)+'</g>')

# ------------------------------------------------------------------ lawn with mowing stripes
s.rect(-2,HOR,1604,1004-HOR,s.grad('#48b5a0','#2f9a94','#237f88'))
for i in range(-14,14):
    if i%2==0: quad((i*1.5,0,-600),((i+1)*1.5,0,-600),((i+1)*1.5,0,5.2),(i*1.5,0,5.2),fill='#3fa79b')
for a in((1236,560,150,'#4b38b0'),(1338,566,240,'#2f8f9a'),(1500,570,300,'#5a3fc0'),(1600,556,220,'#2f8f9a'),(20,560,170,'#4b38b0')): s.ellipse(a[0]+a[2]*.16,a[1],a[2]*.36,a[2]*.05,SHADOW); tree(*a)

# ------------------------------------------------------------------ sand pit and the shadows on the ground
def blob(cx,cz,rx,rz,col,n=26,wob=.07,dy=0):
    pts=[]
    for k in range(n): a=2*math.pi*k/n; q=1+wob*math.sin(3*a+1)+wob*.6*math.sin(5*a); x,y=P(cx+rx*q*math.cos(a),0,cz+rz*q*math.sin(a)); pts.append((x,y+dy))
    d=f'M{f1((pts[-1][0]+pts[0][0])/2)} {f1((pts[-1][1]+pts[0][1])/2)}'+''.join(f'Q{f1(p[0])} {f1(p[1])} {f1((p[0]+q[0])/2)} {f1((p[1]+q[1])/2)}' for p,q in zip(pts,pts[1:]+pts[:1])); s.path(d+'Z',col); return d
blob(.42,-.55,2.35,2.3,'#b8703f',dy=7,wob=.035); sand=blob(.42,-.55,2.35,2.3,'#ffcf87',wob=.035)
def shadow(pts,col=SHADOW): s.poly([drop(*p) for p in pts],col)

# ------------------------------------------------------------------ the slide: a chute in space, seen by the small camera
def catmull(p,n):
    out=[]; q=[p[0]]+list(p)+[p[-1]]
    for i in range(1,len(q)-2):
        a,b,u,d=q[i-1:i+3]
        for k in range(n): t=k/n; out.append(tuple(.5*((2*b[j])+(u[j]-a[j])*t+(2*a[j]-5*b[j]+4*u[j]-d[j])*t*t+(3*b[j]-a[j]-3*u[j]+d[j])*t**3) for j in range(3)))
    return out+[tuple(p[-1])]
SL=catmull([(-2.1,4.64,-1.3),(-3.3,4.42,-1.25),(-4.5,3.78,-.85),(-5.1,2.9,.2),(-4.95,1.95,1.4),(-4.5,1.08,2.45),(-4.2,.55,3.25)],10)
N=len(SL); SW_=lambda i:1.08+.30*i/N; WALL=.42
def normal(i):
    a,b=SL[max(0,i-1)],SL[min(N-1,i+1)]; t=(b[0]-a[0],b[2]-a[2]); h=math.hypot(*t) or 1; return -t[1]/h,t[0]/h
def SP(i,v,up=0):
    """a point of the slide: i = how far down, v = -1 (outer rim) .. 1 (inner rim), up = height above the chute"""
    j=min(N-1,int(i)); f=i-j; q=[]
    for m in (j,min(N-1,j+1)): x,y,z=SL[m]; nx,nz=normal(m); w=SW_(m); q.append((x+nx*w*v,y+up,z+nz*w*v))
    return tuple(q[0][k]+(q[1][k]-q[0][k])*f for k in range(3))
OR='#ff8b4a'
s.poly([drop(*SP(i,-1.06,WALL)) for i in range(N)]+[drop(*SP(i,1.06,WALL)) for i in range(N)][::-1],SHADOW)
for i,v in((13,.0),(24,.0)):                                   # legs of the slide
    x,y,z=SP(i,v); a,b=P(x,y-.1,z),P(x,0,z); w=.16*K(z); seg_(drop(x,0,z),drop(x,y,z),SHADOW,w); seg_(a,b,'#8f6fd6',w); seg_((a[0]+w*.25,a[1]),(b[0]+w*.25,b[1]),'#5f3fae',w*.5); s.ellipse(b[0],b[1],w*1.1,w*.4,'#5f3fae')
def strip(k1,k2,col,i0=0,i1=N-1):
    """one lengthwise sheet of the slide; col(i) gives its colour, neighbours of the same colour are merged"""
    i=i0
    while i<i1:
        j=i+1; q=col(i)
        while j<i1 and col(j)==q: j+=1
        pts=[P(*k1(m)) for m in range(i,j+1)]+[P(*k2(m)) for m in range(j,i-1,-1)]; s.poly(pts,q,q,1.4); i=j
OUT=lambda i:SP(i,-1); OUTR=lambda i:SP(i,-1.07,WALL); INN=lambda i:SP(i,1); INNR=lambda i:SP(i,1.07,WALL)
fl=lambda i:mix(darken(OR,.16),lighten(OR,.08),min(1,round(max(0,i-6)/9)/5))
strip(lambda i:SP(i,-1,-.16),lambda i:SP(i,1,-.16),lambda i:'#8c3b2f')         # underside
strip(OUT,OUTR,lambda i:darken(OR,.30) if i<16 else darken(OR,.22) if i<30 else darken(OR,.14))      # far wall
strip(OUT,INN,fl)
for t0 in (21.5,28.5):                                      # painted arrowheads: this way only goes down
    A=[(t0,-.62),(t0+4.4,0),(t0,.62),(t0+2.3,.62),(t0+6.7,0),(t0+2.3,-.62)]; s.poly([P(*SP(a,b,.01)) for a,b in A],'#ffc58f')
def tube(k,i0,i1,col,w=.085):
    a,b=[],[]
    for i in range(i0,i1+1):
        p,q=P(*k(max(i0,i-1))),P(*k(min(i1,i+1))); x,y=P(*k(i)); h=math.hypot(q[0]-p[0],q[1]-p[1]) or 1; r=w*K(k(i)[2]); u,v=-(q[1]-p[1])/h*r,(q[0]-p[0])/h*r; a.append((x+u,y+v)); b.append((x-u,y-v))
    s.poly(a+b[::-1],col,col,2); (x,y),(u,v)=a[-1],b[-1]; s.circle((x+u)/2,(y+v)/2,math.hypot(x-u,y-v)/2,col); m=[(p[0]*.72+q[0]*.28,p[1]*.72+q[1]*.28) for p,q in zip(a,b)]
    if P(*k(i1))[0]: ln('M'+'L'.join(f'{f1(p)} {f1(q)}' for p,q in m[1:-1]),lighten(col,.55),4.5)
tube(OUTR,0,N-1,'#ffa968')
strip(INN,INNR,lambda i:'#c9532f' if i<26 else darken(OR,.12) if i<38 else OR)     # near wall
strip(lambda i:SP(i,1,-.16),INN,lambda i:'#a8422c')
s.poly([P(*SP(N-1,-1)),P(*SP(N-1,1)),P(*SP(N-1,1,-.16)),P(*SP(N-1,-1,-.16))],'#a8422c')
tube(INNR,0,N-1,'#ffa968')

# ------------------------------------------------------------------ the paint tower
CREAM,LILAC,DEEP='#fff4e2','#cdb8f5','#7a56c8'
COLS=['#ff5fa2','#3b5bf0','#ffd447','#19b7cf','#ff8b4a','#4fe0d2','#ff5fa2']
def post(x,z,y0,y1,w=.34,col=CREAM,dk=LILAC,foot=True):
    (a,b),(e,f)=P(x-w/2,y1,z),P(x+w/2,y0,z); W=e-a; s.rect(a,b,W,f-b,col,r=4); s.rect(a+W*.64,b,W*.36,f-b,dk,r=3); s.rect(a+W*.12,b+6,W*.12,f-b-12,'#ffffff',r=2)
    if foot: s.rect(a-6,f-16,W+12,20,DEEP,r=5); s.rect(a-6,f-16,W+12,6,lighten(DEEP,.3),r=3)
shadow([(-2.2,4.6,.1),(4.2,4.6,.1),(4.2,4.6,-1.6),(2.2,4.6,-2.8),(-2.2,4.6,-2.8)],SHADOW)
for x in (-2,2): seg_(drop(x,0,0),drop(x,4.6,0),SHADOW,30)
s.raw(f'<g clip-path="{s.clip(f"""<path d="{sand}"/>""")}">'); shadow([(-2.2,4.6,.1),(4.2,4.6,.1),(4.2,4.6,-1.6),(2.2,4.6,-2.8),(-2.2,4.6,-2.8)],'#c98a52')
for x in (-2,2): seg_(drop(x,0,0),drop(x,4.6,0),'#c98a52',30)
s.raw('</g>')
for x in (-2,2): post(x,-2.8,0,4.7,.34,'#a98fe0','#8468c6',foot=False)
s.circle(745,275,330,fade('#ffc27a',.62))
# paint shop: a warm little room on top
quad((-2.1,4.9,-2.6),(2.1,4.9,-2.6),(2.1,7.2,-2.6),(-2.1,7.2,-2.6),fill=s.grad('#ffc46b','#ffe08f'))
for k in range(1,8): x=-2.1+k*4.2/8; seg_(P(x,4.9,-2.6),P(x,7,-2.6),'#f0a94f',3)
quad((-2.75,6.95,.5),(2.75,6.95,.5),(2.1,7.12,-2.6),(-2.1,7.12,-2.6),fill='#7c2a6e')
quad((-2.4,4.6,.1),(2.4,4.6,.1),(2.4,4.6,-2.8),(-2.4,4.6,-2.8),fill='#5b3a9e')
def pot(x,y,k,col,brush=None,rot=0,drip=1):
    """a full can of paint; x,y = middle of its bottom edge"""
    with s.at(x,y,k):
        if brush:
            with s.at(4,-52,1,rot): s.rect(-5,-50,10,54,'#d98a3a',r=5); s.rect(0,-50,5,54,'#a85f1e',r=3); s.rect(-9,-58,18,16,'#f4edff',r=3); s.path('M-10 -57C-17 -72 -8 -84 2 -94C10 -83 17 -71 10 -57Z',brush); s.path('M2 -94C10 -83 17 -71 10 -57H2Z',darken(brush,.25))
        s.path('M-30 -54H30L27 0H-27Z','#f4edff'); s.path('M8 -54H30L27 0H7Z','#bda8ea'); s.path('M-28.500 -16H28.500L28 -8H-28Z','#9c82d6')
        s.ellipse(0,-54,31,9,'#cbb9f2'); s.ellipse(0,-54,26,6.5,col)
        if drip: s.path('M-26 -54C-26 -46 -24 -40 -20 -34a5 5 0 0 0 10 0V-44a5 5 0 0 1 10 0V-22a5.500 5.500 0 0 0 11 0V-46C14 -50 22 -48 26 -54Z',col); ln('M-16 -44V-36',lighten(col,.6),3.5)
for a in ((606,356,1.12,'#ff5fa2','#ff5fa2',-10),(884,356,1.12,'#3b5bf0','#3b5bf0',10)): pot(*a)
def frame_(x,y,z,k,rot=0,plaque=None,shade=(10,14),trim='#ffc93c'):
    """a picture in a golden frame; x,y = centre"""
    dk,lt=darken(trim,.34),lighten(trim,.45); a,b=PW/2,PH/2
    with s.at(x,y,z,rot):
        if shade: s.rect(-a-22+shade[0],-b-22+shade[1],PW+44,PH+44,'#12082e',r=9,opacity=.32)
        s.rect(-a-22,-b-22,PW+44,PH+44,trim,r=8); s.path(f'M{a+22} {-b-14}V{b+14}a8 8 0 0 1 -8 8H{-a-14}L{-a-2} {b+2}H{a+2}V{-b-2}Z',dk); s.path(f'M{-a-15} {b+8}V{-b-9}a6 6 0 0 1 6 -6H{a+8}',stroke=lt,sw=5); s.rect(-a-5,-b-5,PW+10,PH+10,'#6b3d10',r=2)
        s.raw(f'<use href="#{k}" transform="translate({-a} {-b})"/>'); s.path(f'M{-a} {b}V{-b}H{a}V{-b+7}H{-a+7}V{b}Z','#12082e',opacity=.35)
        for p,q in ((-1,-1),(1,-1),(-1,1),(1,1)): s.circle(p*(a+11),q*(b+11),9,dk if p+q>0 else darken(trim,.18)); s.circle(p*(a+11)-1.5,q*(b+11)-1.5,5.5,lt)
        if plaque:
            w=text_w(plaque,46,800)+46; s.rect(-w/2+4,-b-49+7,w,66,'#12082e',r=14,opacity=.3); s.rect(-w/2,-b-49,w,66,trim,r=14); s.rect(-w/2+6,-b-43,w-12,54,CREAM,r=9); s.label(0,-b-16,plaque,size=46,weight=800,color=INK)
frame_(745,271,.50,'chastyle',trim='#ffffff',shade=(12,20))

# photo wall, with the first photo
quad((-1.84,1.5,-.05),(1.84,1.5,-.05),(1.84,4.6,-.05),(-1.84,4.6,-.05),fill='#8a55e6')
for k in range(7):
    x0,x1=-1.84+k*3.68/7,-1.84+(k+1)*3.68/7; quad((x0+.02,1.5,-.05),(x1-.02,1.5,-.05),(x1-.02,4.6,-.05),(x0+.02,4.6,-.05),fill=mix('#a673ff','#7a44d6',k/6)); (a,b)=P(x0+.09,4.4,-.05); ln(f'M{f1(a)} {f1(b)}v150',lighten('#a673ff',.3-.03*k),4)
quad((-1.84,1.5,-.05),(1.84,1.5,-.05),(1.84,1.36,-.05),(-1.84,1.36,-.05),fill='#4a2494')
with s.at(745,560,1,-2.5):
    s.rect(-141+9,-138+13,282,282,'#2c1459',r=8,opacity=.45); s.rect(-141,-138,282,282,'#ffffff',r=8); s.path('M141 -130V136a8 8 0 0 1 -8 8H-133L-128 134H131V-138Z','#d9ccf5'); s.raw('<use href="#chaphoto" transform="translate(-128 -124) scale(.8)"/>'); s.label(0,114,'Photo',size=46,weight=800,color=INK)
    for a,b,q in ((-128,-128,-42),(128,-128,40)):
        with s.at(a,b,1,q): s.rect(-34,-12,68,24,'#ffd447'); s.rect(-34,4,68,8,'#e0a92a')
# deck, front posts, name board
post(-2,0,0,7.0); post(2,0,0,7.0)
def beam(x0,x1,y0,y1,z,col,depth=0):
    if depth and x1>2.5: quad((x0,y0,z),(x1,y0,z),(x1,y0,z-depth),(x0,y0,z-depth),fill=darken(col,.55))
    (a,b),(e,f)=P(x0,y1,z),P(x1,y0,z); s.rect(a,b,e-a,f-b,col,r=6); s.rect(a+3,f-12,e-a-3,12,darken(col,.16),r=5); s.rect(a+6,b+5,e-a-12,5,'#ffffff',r=2)
beam(2.1,4.25,4.6,4.98,.08,LILAC,1.7); beam(-2.42,2.42,4.55,5.05,.12,CREAM)
for x,w,h,q in ((588,16,38,'#ff5fa2'),(612,20,66,'#ff5fa2'),(634,14,28,'#ff5fa2'),(862,14,34,'#3b5bf0'),(886,19,46,'#3b5bf0'),(909,15,64,'#3b5bf0')): s.path(f'M{x-w*.9} 351C{x-w*.5} 355 {x-w/2} 360 {x-w/2} 366V{351+h}a{w/2} {w/2} 0 0 0 {w} 0V366C{x+w/2} 360 {x+w*.5} 355 {x+w*.9} 351Z',q); ln(f'M{x-w*.16} 370V{351+h-6}',lighten(q,.55),3.5)
s.label(745,380,'New style',size=42,weight=800,color=INK)
# roof: poured paint
AX,AY,EY=745,34,156
def flow_(u):
    """a line of paint from the tip of the roof to its edge; u = 0 left .. 1 right"""
    e=462+u*566; return f'{f1(AX+(e-AX)*.18)} {AY+62} {f1(AX+(e-AX)*.56)} {EY-34} {f1(e)} {EY}'
def back_(u): e=462+u*566; return f'{f1(AX+(e-AX)*.56)} {EY-34} {f1(AX+(e-AX)*.18)} {AY+62} {AX} {AY}'
LOBE=[(34,20),(26,8),(24,30),(30,12),(26,24),(28,10),(24,34),(32,14),(26,26),(30,8),(24,22),(28,34),(26,12),(34,22),(30,10),(24,28),(28,14),(22,24),(30,8),(28,18)]
def lobes(x0,x1,k0):
    """drips along the lower edge, from x1 back to x0"""
    n=3; w=(x1-x0)/n; d=''
    for j in range(n-1,-1,-1): h=LOBE[(k0*3+j)%len(LOBE)][1]; d+=f'V{EY+h}a{f1(w/2)} {f1(w/2)} 0 0 1 {f1(-w)} 0'
    return d+f'V{EY}'
ROOF=f'M{AX} {AY}C{flow_(1)}'+''.join(lobes(462+566*k/7,462+566*(k+1)/7,k) for k in range(6,-1,-1))+f'C{back_(0)}Z'
s.raw('<g transform="translate(7 12)">'); s.path(ROOF,'#12082e',opacity=.35); s.raw('</g>')
for k in range(7): u,v=k/7,(k+1)/7; s.path(f'M{AX} {AY}C{flow_(v)}'+lobes(462+566*u,462+566*v,k)+f'C{back_(u)}Z',COLS[k])
inside(ROOF,(f'M{AX+8} {AY-10}C{AX+30} {AY+70} 860 120 868 260H1060V{AY-10}Z','#2c0f5e',.24),(f'M462 {EY-6}H1028V{EY-1}H462Z','#ffffff',.35))
for u in (.09,.23,.37): e=462+u*566; ln(f'M{f1(AX+(e-AX)*.30)} {AY+62}Q{f1(AX+(e-AX)*.50)} {EY-46} {f1(AX+(e-AX)*.72)} {EY-24}','#ffffff',7,opacity=.7)
s.circle(AX,AY-4,19,'#c98a12'); s.circle(AX-2,AY-6,17,'#ffd447'); s.circle(AX-8,AY-12,5,'#fff6d8')

# ------------------------------------------------------------------ the ladder: up and down the same rungs
TEAL='#4fe0d2'; TD='#1fa7a8'
rz=lambda y:1.5-1.55*y/5.05
def bar_(a,b,w,col=TEAL,dk=TD):
    seg_(a,b,dk,w); h=math.hypot(b[0]-a[0],b[1]-a[1]); u,v=(b[1]-a[1])/h*w*.16,-(b[0]-a[0])/h*w*.16; seg_((a[0]-abs(u),a[1]-abs(v)),(b[0]-abs(u),b[1]-abs(v)),col,w*.66); seg_((a[0]-abs(u)*1.6,a[1]-abs(v)*1.6),(b[0]-abs(u)*1.6,b[1]-abs(v)*1.6),'#d9fff9',w*.16)
for x in (2.35,3.95): seg_(drop(x,0,1.5),drop(x,5,-.05),SHADOW,16)
for k in range(1,10): seg_(drop(2.35,k*.5,rz(k*.5)),drop(3.95,k*.5,rz(k*.5)),SHADOW,10)
for k in range(1,10): bar_(P(2.35,k*.5,rz(k*.5)),P(3.95,k*.5,rz(k*.5)),15)
for x in (2.35,3.95):
    bar_(P(x,6.36,-.05),P(x,5.0,-.05),20); bar_(P(x,5.05,-.05),P(x,.12,1.46),21); a,b=P(x,0,1.5); s.rect(a-16,b-10,32,16,'#5f3fae',r=6)

# ------------------------------------------------------------------ the two exits have names
def sign(x,y,w,h,col,text,both,size=44):
    s.rect(x-w/2+6,y-h/2+9,w,h,'#12082e',r=16,opacity=.35); s.rect(x-w/2,y-h/2,w,h,darken(col,.32),r=16); s.rect(x-w/2,y-h/2,w,h-7,col,r=16); s.rect(x-w/2+6,y-h/2+6,w-12,h-19,'none',r=11,stroke=lighten(col,.5),sw=4)
    tw=text_w(text,size,800); s.label(x-w/2+22+tw/2,y-3,text,size=size,weight=800,color=INK); X=x+w/2-(38 if both else 32)
    for dx,up in (((-11,1),(11,0)) if both else ((0,0),)):
        a,b=(y+14,y-16) if up else (y-20,y+10); k=1 if up else -1; seg_((X+dx,a),(X+dx,b+4*k),INK,7); s.poly([(X+dx-10,b+9*k),(X+dx,b-5*k),(X+dx+10,b+9*k)],INK,INK,4)
SX,SY=424,262
for a,b in ((356,420),(494,388)): bar_((a,b),(a,SY+10),14,'#ff8b4a','#b8502c')
sign(SX,SY,text_w('Old way',44,800)+84,66,'#ff9a5c','Old way',False)
sign(1072,262,text_w('ArtFlow',44,800)+96,66,TEAL,'ArtFlow',True)

# ------------------------------------------------------------------ pennants from the roof to both sides
FLAG=['#ffd447','#ff5fa2','#4fe0d2','#ff8b4a','#c79bff']
def pennants(x0,y0,cx,cy,x1,y1,n,k0=0,h=46):
    q=lambda t:((1-t)**2*x0+2*t*(1-t)*cx+t*t*x1,(1-t)**2*y0+2*t*(1-t)*cy+t*t*y1)
    for j in range(n):
        (ax,ay),(bx,by)=q((j+.12)/n),q((j+.88)/n); mx,my=(ax+bx)/2,(ay+by)/2; col=FLAG[(j+k0)%5]; L=math.hypot(bx-ax,by-ay); nx,ny=-(by-ay)/L,(bx-ax)/L
        if ny<0: nx,ny=-nx,-ny
        t_=(mx+nx*h*.55+(-5 if j%2 else 4),my+(ny*.55+.45)*h)
        s.poly([(ax,ay),(bx,by),t_],col,col,4); s.poly([(mx,my),(bx,by) if bx>ax else (ax,ay),t_],darken(col,.2)); u=lambda p,f:(p[0]+(t_[0]-p[0])*f,p[1]+(t_[1]-p[1])*f)
        s.poly([(ax,ay),(bx,by),u((bx,by),.2),u((ax,ay),.2)],lighten(col,.5))
    ln(f'M{x0} {y0}Q{cx} {cy} {x1} {y1}','#fff3d6',5)
for a in STR: pennants(*a)

# ------------------------------------------------------------------ the left picture and the bits it has lost on the way
def zoomlines(x,y,a,L,col='#ffe3c8',sw=6):
    q=math.radians(a); seg_((x,y),(x+L*math.cos(q),y+L*math.sin(q)),col,sw)
bit(3,2,322,486,.62,-158,.8); bit(1,2,120,548,.62,-20,.85)
frame_(222,742,.85,'chalost',-5,'Round 20')
for a in ((2,0,424,566,.68,24),(3,2,462,658,.76,-28),(2,1,446,770,1.0,14)): bit(*a)
for x,y,a,L in ((404,530,-118,34),(424,524,-112,26),(446,606,-104,30),(470,608,-100,22),(428,712,-100,30),(458,710,-96,22)): zoomlines(x,y,a,L,'#d9fff4')

# ------------------------------------------------------------------ Chip climbs down the way the picture went up
CX,CY,CS,CR=1128,598,215,10
def W_(a,b): k=CS/200; q=math.radians(CR); return CX+k*(a*math.cos(q)-b*math.sin(q)),CY+k*(a*math.sin(q)+b*math.cos(q))
AC=darken(c.d,.12)
def leg(h,q,f):
    ln(f'M{f1(h[0])} {f1(h[1])}Q{f1(q[0])} {f1(q[1])} {f1(f[0])} {f1(f[1])}',AC,18); x,y=f; s.path(f'M{f1(x-23)} {f1(y+15)}a25 24 0 0 1 50 0Z','#ff5fa2'); s.rect(x-25,y+12,56,9,'#a82a66',r=4)
def fist(x,y,rot=0,k=1,flip=False):
    """a closed glove: four fingers over the thing it holds, thumb behind"""
    with s.at(x,y,k,rot,flip):
        s.rect(-21,-17,42,37,'#ffffff',r=15); s.path('M-20 6C-14 13 12 13 21 -2V5a15 15 0 0 1 -15 15H-6a15 15 0 0 1 -14 -14Z','#d3caf0')
        for a in (-9,1,11): ln(f'M{a} -13V1','#c3b7e8',3.4)
leg(W_(-38,92),(1050,735),(1058,757)); leg(W_(38,92),(1160,770),(1138,815))
a,b=W_(-94,18); ln(f'M{f1(a)} {f1(b)}Q960 640 986 545',AC,18); fist(986,540,-78,.92)
cp=s.clip('<rect x="-300" y="-400" width="600" height="508"/>')
with s.at(CX,CY,1,CR,clip=cp): s.chip(0,0,CS,mood='joy',color=c.d,hat='beret',arms=False,shadow=False,look=(4,1))
with s.at(CX,CY,CS/200,CR): ln('M-88 -107Q-10 -96 62 -103','#7d0f24',13)
frame_(1404,424,.85,'chakept',5,'Round 20')
for x,y,z in ((1246,262,15),(1586,300,11),(1580,592,14)): star4(x,y,z,'#fff6d8')
a,b=W_(97,18); ln(f'M{f1(a)} {f1(b)}Q1350 712 1378 566',AC,18); fist(1379,556,6,1)

# ------------------------------------------------------------------ a sandcastle, and bits on the grass with their collector
def castle(x,y,k):
    q,d,l='#ffbf6e','#d98c46','#ffe0a6'
    with s.at(x,y,k):
        s.ellipse(8,2,92,13,'#d99a5c')
        s.rect(-34,-86,68,86,q); s.rect(12,-86,22,86,d)
        for a in (-34,-10,14): s.rect(a,-100,20,18,q if a<0 else d)
        for a in (-74,38): s.rect(a,-58,38,58,q); s.rect(a+25,-58,13,58,d); s.rect(a,-68,11,12,q); s.rect(a+14,-68,11,12,q); s.rect(a+27,-68,11,12,d)
        s.path('M-13 0V-26a13 13 0 0 1 26 0V0Z','#a85f2e'); s.circle(0,-60,8,'#a85f2e'); s.line(-24,-100,-24,-140,'#8a5a1c',5); s.poly([(-22,-140),(12,-129),(-22,-117)],'#ff5fa2'); ln('M-29 -78V-40',l,5); ln('M-69 -50V-22',l,5)
castle(735,858,.98)
s.ellipse(864,868,36,8,'#d99a5c'); s.prop('bucket',858,838,74)
for a in ((3,2,322,944,.94,-40,.66),(2,2,414,962,.92,16,.64),(2,3,118,948,.9,12,.66)): bit(*a,ground=True)
s.ellipse(528,964,70,12,SHADOW); s.prop('chipmunk',532,890,152); bit(1,2,480,902,.62,-16)
for (x0,y0),(x1,y1) in (((527,905),(502,912)),((521,884),(499,892))):                  # its paws hold the bit
    seg_((x0,y0+2),(x1,y1+2),'#a56953',14); seg_((x0,y0),(x1,y1),'#f3ad61',12.5); s.circle(x1-1,y1,7.4,'#f3ad61'); ln(f'M{x1-6} {y1-2.5}h5M{x1-6} {y1+2}h5','#a56953',1.8)

# ------------------------------------------------------------------ two visitors, seen from behind
warm=lambda q,k=.24: mix(q,'#8a2336',k)
HALF='M22 -130C60 -70 62 20 18 90V320H170V-130Z'
def limb(pts,w0,w1,col):
    """a bent arm that gets thinner toward the hand"""
    for (x0,y0,a),(x1,y1,b) in zip([(*p,w0+(w1-w0)*i/(len(pts)-1)) for i,p in enumerate(pts)],[(*p,w0+(w1-w0)*i/(len(pts)-1)) for i,p in enumerate(pts)][1:]):
        q=math.atan2(y1-y0,x1-x0)+math.pi/2; u,v=math.cos(q),math.sin(q); s.poly([(x0+u*a/2,y0+v*a/2),(x1+u*b/2,y1+v*b/2),(x1-u*b/2,y1-v*b/2),(x0-u*a/2,y0-v*a/2)],col); s.circle(x0,y0,a/2,col); s.circle(x1,y1,b/2,col)
def palm(x,y,rot,skin,flip=False):
    """an open hand, raised"""
    with s.at(x,y,1,rot,flip):
        for q,l in ((-20,30),(-6,37),(8,35),(23,27)): e=math.radians(q); s.line(q*.62,-8,q*.62+math.sin(e)*l,-8-math.cos(e)*l,skin,10.5)
        s.line(-10,8,-28,-8,skin,11.5); s.rect(-17,-15,34,36,skin,r=13); ln('M-5 -11V-5M3 -11V-5M10 -9V-4',warm(skin,.22),3)
def finger(x,y,rot,skin,flip=False):
    """a raised hand that points, seen from the back: first finger up, thumb beside it, the others curled"""
    with s.at(x,y,1,rot,flip):
        s.line(-13,10,-23,-5,skin,11.5); s.rect(-17,-13,34,34,skin,r=13); s.line(-10,-6,-12,-50,skin,12)
        for u,h in ((1.5,21),(11.5,18)): s.rect(u-5.3,-h,10.6,22,skin,r=5.3)
        ln('M-3.800 -14V-3M6.500 -14V-3',warm(skin,.26),3)
def kid(x,y,k,hair,skin,top,style,arms,trim='#ffd447',lean=0):
    hd,hl,sd=darken(hair,.34),lighten(hair,.30),warm(skin)
    with s.at(x,y,k,lean):
        for sx,pair in zip((-1,1),arms or ()):
            if not pair: continue
            e,h=pair
            q=skin if sx<0 else mix(skin,sd,.45); limb([(sx*78,128),e,h],40,27,q); m=((sx*78+e[0]*1.6)/2.6,(128+e[1]*1.6)/2.6); limb([(sx*78,130),m],52,46,top if sx<0 else darken(top,.2)); (finger if len(arms)<3 and None in arms else palm)(h[0],h[1]-20,sx*-8+(h[0]-e[0])*.35,q,flip=sx<0)
        T='M-108 330C-116 170 -104 104 -36 86H36C104 104 116 170 108 330Z'; s.path(T,top); inside(T,(HALF,darken(top,.24),None),('M-130 176H130V198H-130Z',trim,None),('M20 176H130V198H20Z',darken(trim,.2),None)); s.path('M-24 34H24V86Q0 104 -24 86Z',sd); ln('M-37 90Q0 118 37 90',darken(top,.35),7)
        s.circle(-58,10,13,skin); s.circle(58,10,13,sd)
        if style=='puffs':
            H='M-61 0C-68 -86 68 -86 61 0C58 30 44 46 26 50C10 54 -10 54 -26 50C-44 46 -58 30 -61 0Z'
            for sx in (-1,1):
                U=f'<circle cx="{sx*62}" cy="-62" r="42"/>'; s.circle(sx*62,-62,42,hair); inside(U,(f'M{sx*62+8} -110C{sx*62+30} -80 {sx*62+30} -40 {sx*62-6} -14H{sx*62+60}V-110Z',hd,None)); ln(f'M{sx*62-26} -66a28 28 0 0 1 22 -23',hl,8)
            s.path(H,hair); inside(H,(HALF,hd,None)); s.line(0,-62,0,48,mix(skin,hair,.35),4)
            for sx in (-1,1): s.circle(sx*46,-48,12,trim)
        elif style=='curls':
            U=[(0,-16,62)]+[(60*math.cos(math.radians(q)),-14+58*math.sin(math.radians(q)),25) for q in range(-196,30,28)]+[(-34,34,22),(0,42,22),(34,34,22)]; sh=''.join(f'<circle cx="{f1(a)}" cy="{f1(b)}" r="{r}"/>' for a,b,r in U); s.raw(f'<g fill="{hair}">{sh}</g>'); inside(sh,(HALF,hd,None))
            for a,b in ((-40,-46),(-10,-62),(-52,-10),(-22,-22),(-30,16)): ln(f'M{a-10} {b+6}a13 13 0 0 1 17 -13',hl,6)
        else:
            H='M-61 4C-68 -86 68 -86 61 4C66 50 70 84 66 104C34 116 -34 116 -66 104C-70 84 -66 50 -61 4Z'; s.path(H,hair); inside(H,(HALF,hd,None)); ln('M-30 30Q-36 66 -32 104M-2 34Q-4 70 0 108M28 30Q34 66 32 104',hd,5,opacity=.55); s.path('M-62 -14C-58 -30 58 -30 62 -14V0C56 -14 -56 -14 -62 0Z',trim)
        if style!='curls': ln('M-44 -24a48 48 0 0 1 24 -30',hl,8)
kid(1262,884,.88,'#c04a2c','#f1c19b','#4fe0d2','curls',None,trim='#ff5fa2')
kid(1452,852,1.04,'#24122e','#8d5a3b','#ff8b4a','puffs',(((-126,54),(-124,-78)),None))

# ------------------------------------------------------------------ flowers and grass along the front
def tuft(x,y,k,col):
    s.path(f'M{x-20*k} {y}Q{x-20*k} {y-22*k} {x-30*k} {y-36*k}Q{x-10*k} {y-24*k} {x-8*k} {y-8*k}Q{x-6*k} {y-34*k} {x+2*k} {y-50*k}Q{x+8*k} {y-28*k} {x+6*k} {y-8*k}Q{x+12*k} {y-26*k} {x+30*k} {y-34*k}Q{x+18*k} {y-18*k} {x+20*k} {y}Z',col)
def daisy(x,y,r,col,mid='#ffd447'):
    ln(f'M{x} {y}Q{x-5} {y+26} {x+2} {y+62}','#1c6a78',6)
    for k in range(6): a=math.radians(k*60+12); s.circle(x+r*.62*math.cos(a),y+r*.62*math.sin(a),r*.46,col if k in(3,4,5) else darken(col,.12))
    s.circle(x,y,r*.40,mid); s.circle(x-r*.1,y-r*.12,r*.14,'#fff6d8')
for a in ((24,1000,1.15,'#1c6a78'),(236,1000,1,'#1c6a78'),(604,1002,1.05,'#1c6a78'),(884,1002,1,'#1c6a78'),(1080,1000,1.15,'#1c6a78'),(1190,1002,.95,'#1c6a78'),(56,1004,.9,'#2b8a8c'),(640,1004,.8,'#2b8a8c'),(1050,1004,.85,'#2b8a8c')): tuft(*a)
for a in ((30,944,22,'#ff8fc4'),(212,966,18,'#fff0fa'),(648,958,20,'#ff8fc4'),(842,966,19,'#fff0fa'),(1040,946,22,'#c79bff'),(1104,962,18,'#fff0fa')): daisy(*a)
s.save('/home/user/sky-book/art/clemson-huang-1.svg')
