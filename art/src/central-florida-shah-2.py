import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
KEY='central-florida-shah-2'
s=Scene(KEY,'firefly',title='Two lantern parades, two videos',desc='Two lantern parades cross a town at night on streets that look like film strips. A string of ten lanterns beside each float shows its score. In the top parade a raccoon runs off with a cake and has the highest score, 0.8. In the calm parade a friendly dragon has the highest score, 0.5. Chip lights one more lantern at the raccoon and snuffs one at the dragon.')
c=s.c; sin,cos,rad=math.sin,math.cos,math.radians
INK='#072a2f'; FILM,FILM2,HOLE='#231747','#5b4a9f','#fff1c9'
# ================================================================== simple figures (drawn in a 100 x 100 box; O collects the svg)
OR,PK,LB,YE,VI='#ff8a3d','#ff5c8a','#7fd8ff','#ffd23f','#9a7bff'
RE,BL,GR,TE,PU,NV,WH,CR,BK,GY,BR='#e8394f','#3f7cf0','#2fae6a','#14998f','#7d4fe0','#27367d','#ffffff','#fff6dc','#1d1238','#9aa3ba','#a8622f'
S1,S2,S3,S4,S5='#5c3a26','#8d5a3b','#c68642','#e0a47c','#f1c19b'
H1,H2,H3,H4,H5,H6='#1d1238','#3a2018','#7a3f22','#e0a03a','#c2472c','#c9c4da'
WOOD,GRASS,SAND,WATER,ICE,SKY_,DUSK='#d9924f','#5dbb68','#f3d28a','#2596c4','#d9f2ff','#aee3ff','#ffd49a'
O=[]
def xy(p): return f'{f1(p[0])} {f1(p[1])}'
def R(x,y,w,h,c,r=0,rot=0,cx=None,cy=None): O.append(f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{f1(h)}"'+(f' rx="{f1(r)}"' if r else '')+f' fill="{c}"'+(f' transform="rotate({f1(rot)} {f1(x+w/2 if cx is None else cx)} {f1(y+h/2 if cy is None else cy)})"' if rot else '')+'/>')
def C(x,y,r,c): O.append(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}" fill="{c}"/>')
def E(x,y,a,b,c,rot=0): O.append(f'<ellipse cx="{f1(x)}" cy="{f1(y)}" rx="{f1(a)}" ry="{f1(b)}" fill="{c}"'+(f' transform="rotate({f1(rot)} {f1(x)} {f1(y)})"' if rot else '')+'/>')
def F(d,c): O.append(f'<path d="{d}" fill="{c}"/>')
def T(c,w,d,cap=''): O.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{f1(w)}"'+(f' stroke-linecap="{cap}"' if cap else '')+'/>')
def L(c,w,*p): T(c,w,'M'+'L'.join(map(xy,p)))
def Q(c,*p): F('M'+'L'.join(map(xy,p))+'Z',c)
def ring(x,y,r,c,w): O.append(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}" fill="none" stroke="{c}" stroke-width="{f1(w)}"/>')
def lerp(a,b,t): return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
def along(a,b,c_,t):
    """the point a share t along the bent line a-b-c, and the line up to it"""
    u,v=math.dist(a,b),math.dist(b,c_); q=(u+v)*t
    return [a,lerp(a,b,q/u)] if q<=u else [a,b,lerp(b,c_,(q-u)/(v or 1))]
def dim(c_,t=.2): return mix(c_,'#1b0f3b',t)
RICH=[0]
def LL(c_,w,*p):
    """a limb: flat in the small patches, with a shaded lower right side in the big ones"""
    if not RICH[0]: return L(c_,w,*p)
    L(dim(c_,.24),w,*p); q=w*.1; L(c_,w*.78,*[(a-q,b-q) for a,b in p])
HAIR={
 'short':'M-10.8 3C-13 -15 11 -16 10.6 -3.5C5 -7 -1 -6 -4.5 -2C-5 2 -7 5 -10.8 3Z',
 'front':'M-10.9 1C-13 -16 13 -16 10.9 1C9 -3 7 -5.5 4 -6.5C0 -4.5 -5 -5 -7.5 -5.5C-9 -4 -10 -2 -10.9 1Z',
 'back':'M-10.9 4C-13 -16 13 -16 10.9 4C8 11 -8 11 -10.9 4Z'}
def head(x,y,s,h,hs='short',d=1,tilt=0,r=10.4,hc=None,eye=1,front=0):
    """one head, looking right (d=1) or left (d=-1); front=1 looks at us"""
    k=r/10.4; hd=dim(h,.3); hc=hc or RE
    O.append(f'<g transform="translate({f1(x)} {f1(y)})'+(f' rotate({f1(tilt)})' if tilt else '')+(f' scale({f1(k*d) if abs(k-round(k,1))<.01 else "%.2f"%(k*d)} {f1(k) if abs(k-round(k,1))<.01 else "%.2f"%k})' if (d!=1 or abs(k-1)>.01) else '')+'">')
    if hs=='long': F('M-10 -5C-16 4 -14 16 -15 21C-9 24 -2 22 0 17V-6Z' if not front else 'M-10 -6C-16 6 -14 16 -15 20C-9 23 -5 20 -4 14H4C5 20 9 23 15 20C14 16 16 6 10 -6Z',h)
    if hs=='pony': F('M-8 -5C-20 -7 -22 6 -18 15C-13 12 -12 4 -8 2Z',h)
    if hs=='bun': C(-7 if not front else 0,-11.5,5.2,h)
    if hs=='afro': C(-1,-3.5,13.6,h)
    if hs=='puffs': C(-11,-6,6,h); C(11 if front else -4,-6 if front else -11,6,h)
    C(0,0,10.4,s)
    if hs in ('short','long','pony','bun','puffs'): F(HAIR['front' if front else 'short'],h)
    if hs=='afro': F('M-11 2C-13 -14 12 -15 10.6 -3C6 -7 -2 -7 -6 -3Z',h)
    if hs=='back': F(HAIR['back'],h)
    if hs=='bald': F('M-10.6 2C-11 -3 -9 -6 -8 -6C-8 -2 -7 1 -8 5Z',h)
    if hs=='cap': F('M-10.8 -1C-12 -15 12 -15 10.8 -3.5Z',hc); F('M6 -7Q17 -7 18.5 -3Q12 -1.5 6 -3Z',dim(hc,.25)); F('M-10.8 -1C-11 3 -9 6 -8 6L-6 -2Z',h)
    if hs=='helm': F('M-11.6 2C-14 -17 14 -17 11.6 -3.5L-3 -2.5Q-5 3 -11.6 2Z',hc); T(lighten(hc,.5),2,'M-6 -8.5Q-3 -11 1 -11.5')
    if hs=='swim': F('M-10.8 1C-12 -15 12 -15 10.6 -4Q0 -6 -10.8 1Z',hc); T(BK,3,'M-4 -2.5L9.5 -3')
    if hs=='top': F(HAIR['short'],h); E(-4,-12,4.4,3,h)
    if hs=='chef': F(HAIR['short'],h); F('M-9 -7V-15A6 6 0 0 1 -6 -22A8 8 0 0 1 8 -22A6 6 0 0 1 10 -14V-7Z',WH); R(-9.5,-9.5,20,4.5,'#d8dcef',1.5)
    if hs=='brim': F(HAIR['short'],h); E(0,-6.5,16,3.4,hc); F('M-8.5 -7C-9 -18 9 -18 8.5 -7Z',hc)
    if hs=='shako': F(HAIR['short'],h); R(-9,-22,18.5,16,hc,2); R(-10,-8.5,22,3.6,BK,1.6); C(0,-15,3,YE); F('M-3 -22Q0 -32 4 -22Z',WH)
    if eye and front: C(-3.7,1.2,1.5,BK); C(3.7,1.2,1.5,BK); T(BK,1.4,'M-3 5.2Q0 7.6 3 5.2')
    elif eye: C(4.6,.4,1.55,BK); T(BK,1.4,'M4 5.6Q6.5 6.6 8 4.4')
    if RICH[0] and eye:
        if front: E(-6.4,4.6,2.4,1.6,'#ff7f9a'); E(6.4,4.6,2.4,1.6,'#ff7f9a'); T(hd,1.3,'M-6 -2.6q2.2 -1.6 4 -.6M2 -3.2q2.2 -1 4 .6')
        else: E(-.2,5,2.3,1.7,'#ff7f9a'); C(-3.4,1.8,2.7,s); T(dim(s,.25),1.1,'M-4.4 2.4q.4 -2.4 2.2 -2'); T(hd,1.3,'M2.4 -3.6q2 -1.6 4 -.6')
        if hs in ('short','long','pony','bun'): T(lighten(h,.3),1.7,'M-6.6 -6.4Q-3.4 -10 1 -10.2')
    O.append('</g>')
def man(hd,n,hp,a1=None,a2=None,l1=None,l2=None,t=RE,p=NV,s=S4,h=H2,hs='short',d=1,tilt=0,shoe=BK,slv=.45,leg='long',sh=0,hw=0,tw=15.5,aw=6.4,lw=7.8,toe=90,front=0,hc=None,eye=1,r=10.4,glove=None,far=.16):
    """hd head, n neck, hp hip; arms and legs are (joint, end). a1/l1 are on the far side. sh, hw = half widths of shoulders and hips (front view)"""
    S=lerp(n,hp,.1)
    def arm(a,q,o):
        if not a: return
        A=(S[0]+q*sh,S[1]); c1,c2=(dim(s,far),dim(t,far)) if o else (s,t)
        L(c1,aw,A,*a);
        if slv: L(c2,aw+2,*along(A,*a,slv))
        if glove: C(*a[1],aw*.95,dim(glove,far) if o else glove)
    def lg(a,q,o):
        if not a: return
        A=(hp[0]+q*hw,hp[1]); c1,c2,c3=(dim(s,far),dim(p,far),shoe and dim(shoe,far)) if o else (s,p,shoe)
        k,f=a; an=math.atan2(f[1]-k[1],f[0]-k[0])-math.radians(toe)*d; tip=(f[0]+5.5*math.cos(an),f[1]+5.5*math.sin(an))
        if leg!='long': LL(c1,lw-1,A,k,f)
        if leg=='long': LL(c2,lw,A,k,f)
        if leg=='shorts': LL(c2,lw+1.5,*along(A,k,f,.38))
        L(c3 if shoe else c1,lw-1.6 if shoe else lw-2.4,f,tip)
    arm(a1,-1,not front); lg(l1,-1,not front)
    if leg in ('shorts','long'): L(p,13.4 if sh else tw-1.6,(hp[0]-hw*.7,hp[1]),(hp[0]+hw*.7,hp[1]))
    lg(l2,1,0); e=lerp(n,hp,.8) if leg in ('shorts','long') else hp
    if sh: w=max(hw,sh*.62); O.append(f'<path d="M{xy((n[0]-sh,n[1]+3))}L{xy((n[0]+sh,n[1]+3))}L{xy((e[0]+w,e[1]))}L{xy((e[0]-w,e[1]))}Z" fill="{t}" stroke="{t}" stroke-width="7"/>')
    else: LL(t,tw,lerp(n,hp,.16),e)
    L(dim(s,.1),6.4,lerp(n,hp,.1),lerp(n,hd,.6)); head(*hd,s,h,hs,d,tilt,r,hc,eye,front); arm(a2,1,0)
BW=[100]
def bg(wall,floor=None,y=78):
    R(0,0,BW[0],100,wall)
    if floor: R(0,y,BW[0],100-y,floor)
def fade(col,o=.5,mid=None):
    i=s._id('f'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0%" stop-color="{col}" stop-opacity="{o}"/>'+(f'<stop offset="55%" stop-color="{col}" stop-opacity="{mid}"/>' if mid else '')+f'<stop offset="100%" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
GLOW=fade('#ffe98a',.75,.28); WARM=fade('#ffb347',.8,.3); PINKG=fade('#ff7a6b',.75,.25); BLUEG=fade('#8fe0ff',.6,.2)
def curve(pts): return 'M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in pts)
def inside(shape,*layers):
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for l in layers: s.path(*l[:1],**l[1])
    s.raw('</g>')
def people(x,y,k,draw,flip=False,rich=1):
    """people drawn with man(): their box is 100 wide, the ground is at y=90"""
    O.clear(); RICH[0]=rich; draw(); RICH[0]=0
    s.raw(f'<g transform="translate({f1(x)} {f1(y)}) scale({-k if flip else k} {k}) translate(-50 -90)" stroke-linecap="round" stroke-linejoin="round">{"".join(O)}</g>')

# ------------------------------------------------------------------ the two streets
yU=lambda x:374+48*((x-900)/900)**2
yL=lambda x:784+48*((x-800)/800)**2
WU,WL=330,370; UX=[735-WU*2,735-WU,735,735+WU,735+2*WU,735+3*WU]; LX=[680-WL*2,680-WL,680,680+WL,680+2*WL]
slope=lambda f,x:math.degrees(math.atan((f(x+5)-f(x-5))/10))

# ------------------------------------------------------------------ dusk sky, hills, town
s.rect(-2,-2,1604,470,s.grad('#0a2a3c','#0f4350','#1c6a5f','#4aa866','#b9d863'))
s.ellipse(420,330,620,250,fade('#7fd06a',.5,.22))
r=random.Random(4)
for i in range(46):
    x,y=r.uniform(10,1590),r.uniform(8,170); z=r.uniform(1.6,3.4); s.circle(x,y,z,'#fdf6c4' if i%3 else '#bfe9ff',opacity=round(r.uniform(.5,1),2))
def star4(x,y,z,col='#fff6c0'): e=z*.26; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col)
for x,y,z in ((70,60,13),(250,44,9),(505,72,11),(842,40,9),(1240,66,12),(1330,120,7),(612,122,7)): star4(x,y,z)
s.circle(1476,92,120,fade('#fff3b0',.5)); s.moon(1476,92,56,'#fff3c0')
s.path('M-4 300C120 214 260 212 380 262S640 300 760 236S1000 190 1130 246S1420 280 1604 214V520H-4Z','#2f8a5c'); s.path('M-4 300C120 214 260 212 380 262S640 300 760 236S1000 190 1130 246S1420 280 1604 214',stroke='#6fbf68',sw=5)
def house(x,y,w,h,wall,roof,win='#ffe08a',kind=0,seed=0,shade_=.2):
    """x = left, y = ground"""
    rr=random.Random(seed+int(x)); T_=y-h; s.rect(x,T_,w,h,wall); s.rect(x+w*.72,T_,w*.28,h,darken(wall,shade_))
    if kind==0: s.poly([(x-w*.1,T_+2),(x+w*.5,T_-w*.52),(x+w*1.1,T_+2)],roof); s.poly([(x+w*.5,T_-w*.52),(x+w*1.1,T_+2),(x+w*.66,T_+2)],darken(roof,shade_))
    if kind==1: s.poly([(x-w*.08,T_+2),(x+w*.12,T_-w*.3),(x+w*.88,T_-w*.3),(x+w*1.08,T_+2)],roof); s.poly([(x+w*.7,T_-w*.3),(x+w*.88,T_-w*.3),(x+w*1.08,T_+2),(x+w*.74,T_+2)],darken(roof,shade_)); s.rect(x+w*.2,T_-w*.44,w*.12,w*.2,darken(roof,.3))
    if kind==2: s.poly([(x-w*.12,T_+2),(x+w*.5,T_-w*1.0),(x+w*1.12,T_+2)],roof); s.poly([(x+w*.5,T_-w*1.0),(x+w*1.12,T_+2),(x+w*.66,T_+2)],darken(roof,shade_))
    nx=max(1,int(w/34)); ny=max(1,int(h/38)); d=''
    for i in range(nx):
        for j in range(ny):
            if rr.random()<.74: ww=w/nx*.44; hh=h/ny*.46; X=x+(i+.28)*w/nx; Y=T_+(j+.26)*h/ny; d+=f'M{f1(X)} {f1(Y+hh)}V{f1(Y+ww*.4)}Q{f1(X)} {f1(Y)} {f1(X+ww/2)} {f1(Y)}T{f1(X+ww)} {f1(Y+ww*.4)}V{f1(Y+hh)}Z'
    s.path(d,win)
far=[(0,58,92,0),(66,72,128,1),(150,54,84,0),(214,66,110,0),(292,80,76,1),(384,50,150,2),(446,74,92,1),(532,60,118,0),(604,86,80,1),(702,56,104,0),(770,70,136,1),(852,60,84,0),(924,74,112,1),(1010,54,92,0),(1076,60,170,2),(1148,78,88,1),(1238,58,124,0),(1308,72,92,1),(1392,56,108,0),(1460,84,82,1),(1556,60,120,0)]
for i,(x,w,h,k) in enumerate(far): house(x,yU(x+w/2)-46,w,h,['#17554f','#1b4b5c','#1f5f56','#23466a'][i%4],['#123f49','#2a3f70','#17504a','#3a3a78'][(i*3)%4],'#ffd869',k,3)

# ------------------------------------------------------------------ a street that is also a film strip
def street(f,X,W,y0=52,y1=58,k=1):
    xs=[-10+i*20 for i in range(82)]
    s.path(curve([(x,f(x)-y0) for x in xs]+[(x,f(x)+y1) for x in xs[::-1]])+'Z',FILM)
    lean=lambda x,q:x-(x-800)*.05*(-q)                     # frame lines point to one far spot
    for i,a in enumerate(X):
        b=a+W; e=8; P=[]
        for t in range(9): x=a+e+(b-a-2*e)*t/8; P.append((lean(x,-.5),f(x)-y0+21))
        for t in range(9): x=b-e-(b-a-2*e)*t/8; P.append((lean(x,.5),f(x)+y1-23))
        s.path(curve(P)+'Z',['#5d4ba3','#4f5cb4'][i%2]); s.path(curve(P[:9]),stroke=lighten(['#5d4ba3','#4f5cb4'][i%2],.28),sw=4)
    d=''
    for i in range(58):
        x=-8+i*28.4
        for q,h_,w_ in ((-y0+6,10,14),(y1-16,11.5,16)):
            y=f(x)+q; sl=(f(x+w_)-f(x)); d+=f'M{f1(x)} {f1(y)}L{f1(x+w_)} {f1(y+sl)}V{f1(y+sl+h_)}L{f1(x)} {f1(y+h_)}Z'
    s.path(d,HOLE)
def wall(f,y0,h,base,seed,ivy=()):
    xs=[-10+i*20 for i in range(82)]; s.path(curve([(x,f(x)+y0) for x in xs]+[(x,f(x)+y0+h) for x in xs[::-1]])+'Z',base); rr=random.Random(seed); a=b=''
    for row in range(3):
        x=-20-row*17
        while x<1610:
            w=rr.uniform(40,74); y=f(x+w/2)+y0+14+row*(h-14)/3; hh=(h-14)/3-5
            if rr.random()<.62: q=f'M{f1(x+5)} {f1(y)}H{f1(x+w-5)}q5 0 5 5V{f1(y+hh-5)}q0 5 -5 5H{f1(x+5)}q-5 0 -5 -5V{f1(y+5)}q0 -5 5 -5Z'; a,b=(a+q,b) if rr.random()<.5 else (a,b+q)
            x+=w+6
    s.path(a,lighten(base,.10)); s.path(b,darken(base,.16)); s.path(curve([(x,f(x)+y0+4) for x in xs]),stroke=lighten(base,.34),sw=11,cap='butt'); s.path(curve([(x,f(x)+y0+11) for x in xs]),stroke=darken(base,.3),sw=4,cap='butt')
LCOL=['#ffe45c']*3+['#ffb038']*3+['#ff5a66']*4
def lanterns(x,y,n,top=False,dim_=None):
    """ten lanterns in a column: lit from the bottom up to the score; y = foot of the pole"""
    st=23.4
    s.line(x,y+8,x,y-10*st-6,'#1a1236',7); s.ellipse(x,y+9,17,5,'#1a1236'); s.circle(x,y-10*st-8,7,'#ffd23f')
    s.ellipse(x,y-n*st/2-2,46,n*st/2+34,GLOW if n<4 else WARM if n<7 else PINKG)
    for i in range(10):
        Y=y-6-(i+.5)*st+3; lit=i<n; q=LCOL[i] if lit else '#3b5f7c'
        s.rect(x-6,Y-11.4,12,22.8,'#1a1236',r=2); s.ellipse(x,Y,20,10,q)
        if lit: s.ellipse(x-2,Y-1,12,6.8,lighten(q,.55)); s.path(f'M{f1(x-19)} {f1(Y+1.6)}Q{x} {f1(Y+6.6)} {f1(x+19)} {f1(Y+1.6)}',stroke=darken(q,.18),sw=2)
        else: s.path(f'M{f1(x-18)} {f1(Y-2.6)}Q{x} {f1(Y-6.4)} {f1(x+18)} {f1(Y-2.6)}M{f1(x-18)} {f1(Y+2.6)}Q{x} {f1(Y+6.4)} {f1(x+18)} {f1(Y+2.6)}',stroke='#5f88a6',sw=2)
    return lambda k:y-6-(k-.5)*st+3

# ------------------------------------------------------------------ floats (origin = the ground under the middle, 1 unit = 1 px)
def cart(w,col,trim,h=26):
    s.ellipse(4,2,w*.56,9,'#120a30',opacity=.38)
    for x in (-w*.32,w*.32): s.circle(x,-13,15,'#1a1236'); s.circle(x,-13,9.5,trim); s.circle(x,-13,3.4,'#1a1236')
    s.rect(-w/2,-20-h,w,h,col,r=7); s.rect(w*.22,-20-h,w*.28,h,darken(col,.2),r=7); n=int(w/22); d=''
    for i in range(n): a=-w/2+i*w/n; d+=f'M{f1(a)} {f1(-20-h+4)}H{f1(a+w/n)}q{f1(-w/n*.1)} 15 {f1(-w/n/2)} 15t{f1(-w/n/2)} -15Z'
    s.path(d,trim); s.rect(-w/2-4,-24-h,w+8,9,lighten(trim,.3),r=4)
def duck():
    s.circle(-6,-104,140,GLOW); cart(196,'#2f7fe0','#ff5c8a'); Y0,Y1,Y2='#ffd52e','#f2a51f','#fff0a0'
    B='M-70 -78C-78 -50 -50 -44 -10 -44H52C88 -44 100 -78 98 -112C86 -98 66 -96 50 -100C34 -106 22 -116 10 -118C-20 -124 -62 -112 -70 -78Z'
    s.path(B,Y0); inside(B,('M98 -120C100 -70 60 -50 -80 -56V-40H110V-120Z',dict(fill=Y1))); H='M-72 -146A46 46 0 1 1 18 -132C10 -112 -6 -104 -24 -103C-52 -102 -72 -120 -72 -146Z'; s.path(H,Y0); inside(H,('M14 -190C36 -150 10 -108 -40 -104L20 -96L50 -150Z',dict(fill=Y1)))
    s.path('M-30 -190C-60 -178 -60 -118 -30 -104M-24 -191C-2 -176 4 -120 -20 -104',stroke='#f7c52a',sw=3.4); s.path('M-40 -46C-52 -70 -44 -98 -28 -106M10 -46C2 -74 6 -100 14 -116M56 -46C56 -66 60 -84 66 -96',stroke='#e8aa1e',sw=3.4)
    s.path('M-64 -150C-96 -156 -112 -144 -108 -134C-100 -122 -80 -122 -62 -128Z','#ff8a3d'); s.path('M-108 -136C-92 -134 -78 -136 -64 -140L-62 -128C-80 -122 -100 -122 -108 -134Z','#e0632a')
    s.circle(-40,-156,8.6,'#1b0f3b'); s.circle(-43,-159.6,3,'#ffffff'); s.ellipse(-44,-134,8,5.4,'#ff9a6a'); s.path('M4 -92C24 -100 52 -96 66 -104C68 -80 48 -62 22 -66C8 -68 0 -80 4 -92Z',Y2); s.path('M4 -92C10 -78 40 -72 66 -104C68 -80 48 -62 22 -66C8 -68 0 -80 4 -92Z','#ffe05e'); s.path('M-62 -170Q-52 -186 -36 -188',stroke=Y2,sw=6)
def flowers():
    s.circle(0,-112,136,GLOW); cart(204,'#7d4fe0','#ffd23f'); s.path('M-58 -46C-60 -80 -58 -96 -56 -112M4 -46C2 -90 2 -110 4 -136M62 -46C62 -74 64 -92 66 -104',stroke='#1f8f5a',sw=8)
    for x,y,a in ((-58,-66,-1),(-58,-78,1),(4,-74,-1),(4,-92,1),(62,-64,1),(62,-72,-1)): s.path(f'M{x} {y}C{x+a*10} {y-20} {x+a*30} {y-22} {x+a*38} {y-14}C{x+a*32} {y+2} {x+a*14} {y+6} {x} {y}Z',['#35b56f','#55cf7f'][a>0])
    # tulip, daisy, sunflower
    T_='M-82 -146C-84 -170 -80 -180 -78 -184L-66 -166L-56 -188L-46 -166L-33 -184C-31 -176 -28 -160 -31 -144C-34 -118 -78 -116 -82 -146Z'; s.path(T_,'#ff5c8a'); inside(T_,('M-40 -190C-34 -150 -46 -124 -80 -122H-20V-190Z',dict(fill='#d63c72'))); s.path('M-70 -156Q-72 -138 -62 -130',stroke='#ffb3c8',sw=5)
    for i in range(12): q=math.radians(i*30); s.ellipse(4+30*cos(q),-160+30*sin(q),17,10,'#ffffff' if i%2 else '#e9e4ff') if 0 else s.raw(f'<ellipse cx="34" cy="0" rx="18" ry="9.6" fill="{["#ffffff","#e6dfff"][i%2]}" transform="translate(4 -164) rotate({i*30})"/>')
    s.circle(4,-164,19,'#f2a51f'); s.circle(2,-166,16,'#ffd23f'); s.circle(-3,-167,2.2,'#1b0f3b'); s.circle(9,-167,2.2,'#1b0f3b'); s.path('M-2 -160Q3 -155 8 -160',stroke='#1b0f3b',sw=2.6)
    for i in range(14): s.raw(f'<path d="M17 -7Q36 0 17 7Z" fill="{["#ffb02e","#ffd23f"][i%2]}" transform="translate(67 -122) rotate({i*25.7:.1f})"/>')
    s.circle(67,-122,17,'#8a4a28'); s.circle(65,-124,13,'#a8622f')
    with s.at(-14,-206,1,14): s.path('M0 0C-20 -22 -34 -8 -22 4C-34 14 -16 24 0 4Z','#ff8a3d'); s.path('M0 0C16 -24 32 -12 22 2C32 12 16 22 0 4Z','#ffd23f'); s.line(0,-7,0,10,'#1b0f3b',4)
def ladybird():
    s.circle(0,-70,120,GLOW); cart(196,'#17a398','#ffd23f'); s.path('M-70 -88C-80 -104 -92 -108 -100 -104M-62 -92C-66 -110 -76 -120 -86 -120',stroke='#1b0f3b',sw=4.6); s.circle(-101,-104,5.4,'#ffd23f'); s.circle(-87,-121,5.4,'#ffd23f'); s.circle(-60,-72,27,'#2a2245'); s.circle(-68,-77,6.4,'#ffffff'); s.circle(-69.6,-77,3.4,'#1b0f3b'); s.path('M-82 -62Q-74 -54 -62 -58',stroke='#ff9ab8',sw=4)
    D_='M-52 -46C-52 -98 -16 -124 24 -124S96 -94 96 -46Z'; s.path(D_,'#f0425f'); inside(D_,('M60 -124C84 -96 86 -66 76 -40H110V-124Z',dict(fill='#b92a4e'))); s.path('M22 -124C6 -100 2 -70 6 -46',stroke='#2a2245',sw=5); [s.ellipse(x,y,z,z*.92,'#2a2245') for x,y,z in ((-22,-76,10),(36,-98,10),(44,-64,11),(-2,-104,6),(74,-74,8))]; s.path('M-34 -84Q-22 -108 0 -116',stroke='#ffa3b2',sw=6)
def balloons():
    for x,y,q,z in ((-20,-150,'#ff5c8a',30),(26,-178,'#7fd8ff',30),(52,-134,'#ffd23f',28),(4,-196,'#9a7bff',26)): s.path(f'M{x} {y+z}Q{x*.4+8} -80 12 -44',stroke='#fff1c9',sw=2.4); s.ellipse(x,y,z*.86,z,q); s.path(f'M{x+z*.2} {y-z*.96}C{x+z} {y-z*.6} {x+z} {y+z*.6} {x+z*.1} {y+z}C{x+z*.5} {y+z*.4} {x+z*.6} {y-z*.4} {x+z*.2} {y-z*.96}Z',darken(q,.2)); s.path(f'M{f1(x-z*.5)} {f1(y-z*.2)}Q{f1(x-z*.46)} {f1(y-z*.6)} {f1(x-z*.1)} {f1(y-z*.72)}',stroke='#ffffff',sw=4)
    cart(150,'#17a398','#ffd23f')
def rabbit():
    s.circle(0,-116,146,GLOW); cart(190,'#ff8a3d','#7d4fe0'); A,B_,C_='#fff6ea','#e6d3ea','#ff9ab8'
    for x,rt in ((-28,-9),(12,9)):
        with s.at(x,-168,1,rt): s.path('M-15 14C-22 -30 -14 -62 0 -62S22 -30 15 14Z',A); s.path('M4 -61C20 -56 21 -20 15 14H6C12 -20 12 -44 4 -61Z',B_); s.path('M-6 8C-10 -24 -6 -44 0 -44S10 -24 6 8Z',C_)
    s.circle(64,-68,17,A); G='M-58 -46C-66 -100 -30 -122 0 -122S66 -100 60 -46Z'; s.path(G,A); inside(G,('M30 -124C44 -90 40 -60 20 -44H70V-124Z',dict(fill=B_))); H='M-54 -142C-54 -176 -30 -188 -8 -188S40 -176 40 -142S14 -104 -8 -104S-54 -112 -54 -142Z'; s.path(H,A); inside(H,('M20 -190C34 -150 20 -112 -20 -102H50V-190Z',dict(fill=B_)))
    s.path('M-34 -48C-36 -84 -22 -104 -8 -110M8 -48C12 -80 8 -100 -2 -112M-40 -176C-50 -160 -50 -126 -38 -114M-8 -188V-172M24 -178C32 -160 32 -126 22 -112',stroke='#d9c3dd',sw=3); s.circle(-28,-146,6.6,'#1b0f3b'); s.circle(6,-146,6.6,'#1b0f3b'); s.circle(-30,-149,2.3,'#fff'); s.circle(4,-149,2.3,'#fff'); s.path('M-16 -134h10l-5 6Z',C_); s.path('M-22 -124q6 6 11 0q5 6 11 0',stroke='#1b0f3b',sw=3); s.ellipse(-42,-132,8,5,'#ff9ab8'); s.ellipse(20,-132,8,5,'#ff9ab8')
    s.path('M-30 -88L-4 -62L-18 -48C-34 -56 -40 -72 -30 -88Z','#ff8a3d') if 0 else None
    with s.at(-16,-78,1,-30): s.path('M-13 -14C-10 -20 10 -20 13 -14C12 8 4 26 0 32C-4 26 -12 8 -13 -14Z','#ff7a2e'); s.path('M-6 -18L-12 -36M0 -18V-40M6 -18L12 -36',stroke='#35b56f',sw=6); s.path('M-9 -6h7M2 4h7M-6 12h6',stroke='#d95a18',sw=2.6)
    s.ellipse(-34,-72,13,10,A); s.ellipse(6,-76,13,10,B_)
def whale():
    s.circle(0,-92,150,BLUEG); cart(214,'#ff5c8a','#ffd23f'); A,B_='#4aa8ff','#2c74d8'
    W_='M-118 -84C-118 -132 -66 -148 -14 -146C40 -144 70 -122 88 -104C98 -108 104 -130 124 -140C130 -120 122 -102 108 -92C122 -88 134 -76 134 -60C114 -56 98 -66 90 -78C76 -56 40 -44 -8 -44H-76C-104 -44 -118 -58 -118 -84Z'
    s.path(W_,A); inside(W_,('M-124 -78C-90 -58 -20 -62 30 -70S84 -84 92 -100L140 -60V-36H-124Z',dict(fill='#d9f1ff')),('M134 -60C100 -52 90 -66 88 -80C70 -52 20 -44 -10 -44H140V-60Z',dict(fill='#a9d3f2')))
    s.path('M-70 -140C-84 -120 -84 -88 -72 -68M-26 -146C-34 -120 -34 -88 -26 -64M20 -140C18 -116 20 -92 28 -70M60 -124C62 -108 66 -96 72 -86',stroke=B_,sw=3.4,opacity=.75); s.path('M-96 -60H-12M-88 -52H-24',stroke='#9cc6ea',sw=3)
    s.circle(-84,-98,8,'#1b0f3b'); s.circle(-87,-101,2.8,'#fff'); s.path('M-114 -80Q-98 -68 -80 -78',stroke='#1b0f3b',sw=4); s.ellipse(-70,-84,8,5.4,'#ff9ab8'); s.path('M-30 -70C-24 -52 -4 -46 12 -52C6 -66 -8 -76 -30 -70Z',B_); s.path('M-104 -118Q-90 -134 -66 -139',stroke='#bfe6ff',sw=6)
    s.path('M-40 -148C-40 -176 -48 -188 -66 -188C-80 -188 -84 -176 -78 -168M-40 -148C-40 -178 -32 -192 -14 -192C0 -192 4 -180 -2 -172',stroke='#bfe9ff',sw=8); [s.circle(x,y,4.6,'#ffe45c') for x,y in ((-78,-152),(-2,-156),(-40,-198),(-62,-204),(-18,-208))]
def mushrooms():
    s.circle(0,-80,130,GLOW); cart(210,'#2fae6a','#fff1c9')
    for x,k,q in ((-58,.72,'#ffb02e'),(62,.8,'#ff8a3d'),(4,1.12,'#f0425f')):
        with s.at(x,-44,k):
            s.path('M-20 0C-14 -20 -16 -36 -18 -46H18C16 -36 14 -20 20 0Z','#fff1dc'); s.path('M4 -46H18C16 -36 14 -20 20 0H6C10 -20 8 -36 4 -46Z','#e3c9b0'); M_='M-54 -46C-54 -84 -26 -100 0 -100S54 -84 54 -46Q0 -32 -54 -46Z'; s.path(M_,q); inside(M_,('M20 -104C44 -80 40 -52 10 -38H60V-104Z',dict(fill=darken(q,.2)))); [s.ellipse(a,b,e,e*.8,'#fff8ea') for a,b,e in ((-26,-68,9),(4,-82,8),(28,-62,8),(-4,-54,6))]
    s.path('M-4 -44V-60a9 9 0 0 1 18 0V-44Z','#8a4a28'); s.circle(9,-54,1.8,'#ffd23f')

# ------------------------------------------------------------------ the thief
FU,FU2,FU3,MK='#9aa0bb','#767c9c','#c9cde0','#2a2245'
def cake(k=1):
    """bottom of the plate at 0,0"""
    s.ellipse(0,-3,62,9,'#d9e6ff'); s.ellipse(0,-6,60,7.4,'#ffffff')
    for w,h,y,q in ((92,34,-6,'#ff8fb0'),(62,28,-40,'#fff1c9')):
        s.path(f'M{-w/2} {y}V{y-h}H{w/2}V{y}Q0 {y+9} {-w/2} {y}Z',q); s.path(f'M{w*.2} {y+4}V{y-h}H{w/2}V{y}Q{w*.4} {y+3} {w*.2} {y+4}Z',darken(q,.16))
        t_=['#ffffff','#ff5c8a'][w<80]; n=6 if w>80 else 4; d=f'M{-w/2-2} {y-h-3}Q0 {y-h-14} {w/2+2} {y-h-3}V{y-h+7}'
        for i in range(n): a=w/2-(i+.5)*w/n; d+=f'q{f1(-w/n/2)} {12 if i%2 else 6} {f1(-w/n)} 0' if i<n-1 else f'q{f1(-w/n/2)} 12 {f1(-w/n-3)} -2'
        s.path(d+'Z',t_)
    s.path('M-28 -22h7v7h-7ZM-6 -20h7v7h-7ZM16 -22h7v7h-7Z','#ffe45c'); [s.circle(x,-79,7.4,'#ffffff') for x in (-20,0,20)]; s.circle(0,-92,10.5,'#e8283f'); s.circle(-3.4,-95.6,3,'#ffb3b8'); s.path('M0 -101Q4 -114 14 -116',stroke='#3f9f5a',sw=3.4)
def raccoon():
    s.ellipse(0,2,84,9,'#120a30',opacity=.38); T_='M-38 -58C-70 -44 -104 -58 -112 -100'
    s.path(T_,stroke=FU2,sw=37); s.path(T_,stroke=FU,sw=31); s.path(T_,stroke=MK,sw=37,cap='butt',dash='13 15'); s.circle(-112,-101,18.5,MK)
    s.path('M-26 -42C-40 -34 -54 -32 -62 -16',stroke=FU2,sw=19); s.ellipse(-68,-10,16,9,MK); s.path('M30 -60C70 -64 93 -104 67 -139',stroke='#5f6586',sw=15)
    B='M-50 -66C-48 -98 -20 -104 8 -100C40 -96 50 -76 44 -56C38 -32 8 -24 -18 -28C-42 -32 -52 -46 -50 -66Z'; s.path(B,FU); inside(B,('M50 -100C56 -50 10 -26 -40 -34V-16H60Z',dict(fill=FU2)),('M52 -84C30 -88 6 -70 6 -48C8 -34 30 -30 50 -40Z',dict(fill='#e9e4f0')))
    s.path('M10 -38C28 -34 44 -34 50 -14',stroke=FU,sw=21); s.path('M16 -30C30 -27 42 -26 47 -12',stroke=FU2,sw=6); s.ellipse(58,-9,17,9.6,MK); s.path('M46 -13Q56 -17 66 -13',stroke='#5a5280',sw=4)
    # head
    for x,y,q in ((-14,-146,-20),(48,-150,16)):
        with s.at(x,y,1,q): s.path('M-17 12C-20 -10 -10 -22 0 -22S20 -10 17 12Z',FU2); s.path('M-9 8C-10 -6 -5 -12 0 -12S10 -6 9 8Z','#ffb3c1')
    H='M-34 -116C-34 -142 -10 -154 18 -154C48 -154 70 -140 70 -114C75 -109 78 -105 79 -101C72 -95 67 -94 62 -92C50 -80 36 -76 20 -76C0 -76 -14 -82 -24 -92C-32 -92 -40 -92 -48 -98C-44 -104 -40 -108 -34 -116Z'
    s.path(H,FU); inside(H,('M58 -156C62 -110 40 -88 -20 -84V-70H90V-156Z',dict(fill=FU2)),('M12 -154C16 -138 18 -126 20 -118L34 -118C34 -130 32 -142 26 -154Z',dict(fill=MK)))
    s.path('M-28 -112C-26 -130 0 -136 16 -124C26 -118 40 -118 50 -124C62 -130 76 -122 72 -106C70 -94 54 -94 46 -100C36 -106 20 -106 10 -100C-2 -92 -26 -96 -28 -112Z',MK); s.path('M-22 -128Q-6 -142 12 -134M44 -134Q58 -140 68 -128',stroke='#ffffff',sw=7)
    s.ellipse(30,-92,24,16,'#f4eff8'); s.path('M18 -103C22 -109 42 -109 45 -103C45 -96 36 -93 32 -93S19 -96 18 -103Z','#1b0f3b'); s.ellipse(28,-104.5,4,2,'#7a7396'); s.path('M14 -90Q22 -80 32 -86Q44 -80 52 -92',stroke='#1b0f3b',sw=3.6); s.path('M24 -84.6Q32 -78 41 -84Q40 -76 33 -75.6Q26 -75.6 24 -84.6Z','#ff6f8f')
    for x in (-6,56): s.ellipse(x,-113,8.6,9.4,'#ffffff'); s.circle(x-2.6,-112.4,5.2,'#1b0f3b'); s.circle(x-4.6,-115,1.9,'#ffffff')
    s.path('M-30 -78C-56 -96 -52 -122 -30 -146',stroke=FU,sw=16) ; s.path('M-26 -76C-34 -80 -42 -88 -44 -98',stroke=FU2,sw=4)
    with s.at(18,-152,1,7): cake()
    for x,y in ((-29,-150),(66,-141)): s.circle(x,y,10.5,MK); s.path(f'M{x-5} {y-7}v7M{x} {y-9}v8M{x+5} {y-7}v7',stroke='#5a5280',sw=2.6)
def stall():
    """the cake cart it came from, with a very surprised baker"""
    people(-6,-26,1.42,lambda:man((50,28),(50,41),(50,66),((32,34),(30,16)),((68,34),(70,16)),None,None,t='#ffffff',p='#ffffff',s=S2,h=H1,hs='chef',front=1,sh=10,hw=8,r=11.6,slv=.7))
    s.circle(-6.6,-107,5,'#7a1f3a'); s.path('M-14 -72h16v26h-16Z','#ff8a3d') if 0 else None
    s.ellipse(6,2,58,8,'#120a30',opacity=.38)
    for x in (-34,34): s.circle(x,-13,15,'#1a1236'); s.circle(x,-13,9.5,'#7fd8ff'); s.circle(x,-13,3.4,'#1a1236')
    s.rect(-54,-58,108,38,'#ff5c8a',r=6); s.rect(20,-58,34,38,'#d63c72',r=6); s.path(''.join(f'M{-54+i*21.6:.1f} -56h21.6q-2 16 -10.8 16t-10.8 -16Z' for i in range(5)),'#fff1c9'); s.rect(-59,-64,118,10,'#ffd23f',r=5)
    s.ellipse(10,-88,34,6.4,'#cfe0ff'); s.ellipse(10,-90,32,5,'#ffffff'); s.path('M4 -86h12l5 22H-1Z','#cfe0ff'); [s.rect(x,y,z,z,q,r=1.5) for x,y,z,q in ((-6,-96,6,'#ff8fb0'),(12,-95,5,'#e9b06a'),(24,-96,6,'#ff8fb0'))]

# ------------------------------------------------------------------ the odd one that is harmless: a parade dragon with people inside
def dragon():
    s.circle(-20,-100,170,GLOW); s.ellipse(0,2,150,11,'#120a30',opacity=.38); G,G2,G3='#8be04e','#4fae3f','#d6f7a0'
    for x,q,z in ((-56,'#27367d','#ff5c8a'),(8,'#e8394f','#ffffff'),(68,'#7d4fe0','#ffd23f')):
        for dx,a,sh_ in ((13,8,1),(-13,-9,0)):
            q_,z_=(darken(q,.25),darken(z,.2)) if sh_ else (q,z); s.path(f'M{x+dx*.4} -62L{x+dx+a*.4} -34L{x+dx+a} -12',stroke=q_,sw=17); s.path(f'M{x+dx+a+9} -1H{x+dx+a-20}C{x+dx+a-22} -14 {x+dx+a-10} -17 {x+dx+a+9} -17Z',z_); s.rect(x+dx+a-22,-4,32,5,'#ffffff' if z!='#ffffff' else '#9aa3ba',r=2)
    # spikes along the back, body tube, belly
    def tube(t):
        seg=[((-84,-120),(-70,-72),(-50,-62),(-28,-84)),((-28,-84),(-6,-106),(14,-122),(38,-94)),((38,-94),(60,-66),(76,-60),(94,-78)),((94,-78),(110,-94),(108,-116),(122,-124))]; i=min(3,int(t)); q=t-i; a,b,e,g=seg[i]
        f=lambda k:(1-q)**3*a[k]+3*(1-q)**2*q*b[k]+3*(1-q)*q*q*e[k]+q**3*g[k]; h=lambda k:3*(1-q)**2*(b[k]-a[k])+6*(1-q)*q*(e[k]-b[k])+3*q*q*(g[k]-e[k]); L_=math.hypot(h(0),h(1)); return f(0),f(1),h(0)/L_,h(1)/L_
    for i in range(1,15):
        x,y,dx,dy=tube(i*.262); w=27-(i/15)**2*11; nx,ny=dy,-dx; s.path(f'M{f1(x+nx*w-dx*11)} {f1(y+ny*w-dy*11)}L{f1(x+nx*(w+17)+dx*7)} {f1(y+ny*(w+17)+dy*7)}L{f1(x+nx*w+dx*11)} {f1(y+ny*w+dy*11)}Z',['#ff8a3d','#ffb02e'][i%2],['#ff8a3d','#ffb02e'][i%2],4)
    def body(a,b,off=0,n=40): 
        P=[]
        for sg in (1,-1):
            for i in (range(n+1) if sg>0 else range(n,-1,-1)): x,y,dx,dy=tube(min(3.999,i*4/n)); w=(27-(i/n)**2*17); P.append((x+dy*(a if sg>0 else b)*w,y-dx*(a if sg>0 else b)*w))
        return curve(P)+'Z'
    s.path(body(1,-1),G); s.path(body(-.38,-1),G3); s.path(body(-.86,-1.02),G2)
    for i in range(3,38,2): x,y,dx,dy=tube(i*4/40); w=27-(i/40)**2*17; s.line(x-dy*w*.4,y+dx*w*.4,x-dy*w*.9,y+dx*w*.9,'#a9dd74',3)
    for i in range(3,36,3):
        x,y,dx,dy=tube(i*4/40); w=27-(i/40)**2*17
        for o in (.55,.05): s.path(f'M{f1(x+dy*w*o-dx*6)} {f1(y-dx*w*o-dy*6)}q{f1(dx*6-dy*7)} {f1(dy*6+dx*7)} {f1(dx*12)} {f1(dy*12)}',stroke=G2,sw=3)
    s.path('M114 -128C124 -148 142 -150 152 -140C141 -136 141 -130 148 -119C134 -114 123 -115 116 -119Z','#ff8a3d','#ff8a3d',3)
    # mane and head
    P=[]
    for i in range(22): q=math.radians(i*360/22); z=66 if i%2==0 else 47; P.append((-92+z*cos(q),-146+z*.94*sin(q)))
    s.poly(P,'#ff8a3d','#ff8a3d',7); P=[(-94+(a+92)*.78,-146+(b+146)*.78) for a,b in P]; s.poly(P,'#ffb02e','#ffb02e',5)
    for x,rt in ((-70,20),(-108,-6)):
        with s.at(x,-186,1,rt): s.path('M-9 10C-8 -8 -2 -20 8 -28C10 -14 10 -2 9 10Z','#fff1c9'); s.path('M3 10C6 -4 8 -16 8 -28C10 -14 10 -2 9 10Z','#e0c48a')
    H='M-56 -146C-56 -174 -78 -188 -102 -188C-126 -188 -140 -176 -144 -158C-164 -158 -176 -144 -174 -128C-172 -112 -156 -106 -138 -106H-94C-70 -108 -56 -122 -56 -146Z'
    s.path(H,G); inside(H,('M-60 -190C-56 -140 -80 -116 -176 -120V-100H-40V-190Z',dict(fill=G2)),('M-178 -122C-150 -118 -120 -118 -96 -126L-90 -100H-178Z',dict(fill=G3)))
    s.path('M-164 -122Q-132 -108 -98 -128',stroke='#1b0f3b',sw=4.4); s.path('M-150 -116Q-134 -110 -118 -118Q-120 -102 -134 -101Q-147 -102 -150 -116Z','#ff6f8f'); s.circle(-164,-142,3.4,G2); s.circle(-154,-146,3.4,G2)
    for x,y,z in ((-128,-166,10.4),(-100,-164,13)): s.circle(x,y,z,'#ffffff'); s.circle(x-2.4,y+1,z*.6,'#1b0f3b'); s.circle(x-4.6,y-2,z*.24,'#ffffff')
    s.ellipse(-84,-142,10,6.4,'#ff9ab8'); s.path('M-166 -134C-186 -132 -192 -118 -182 -108M-160 -126C-176 -118 -178 -104 -166 -96',stroke='#ffd23f',sw=5); s.path('M-116 -182Q-104 -190 -90 -184',stroke='#c9f59a',sw=5)

# ================================================================== put the upper parade together
street(yU,UX,WU)
SU=[lanterns(x+WU-38,yU(x+WU-38)-38,n) for x,n in zip(UX[:5],(3,2,8,4,1))]; lanterns(37,yU(37)-38,1)
def put(f,x,y,k=1,rot=0):
    with s.at(x,y,k,rot): f()
put(balloons,-26,yU(0)+12,1)
def trumpet(x,y):
    """mouthpiece at x,y; it points left and a little up"""
    with s.at(x,y,1,18):
        s.path('M-8 0V6a5 5 0 0 0 5 5M-10 0V5q0 6 -6 6H-20q-6 0 -6 -6V0',stroke='#e09a1a',sw=3.6); s.rect(-32,-2.4,32,4.8,'#ffd23f',r=2); s.rect(-2,-3.4,5,6.8,'#ffe98a',r=2)
        [s.rect(-23+q*4.4,-8,3,9,'#fff0b0',r=1.4) for q in range(3)]
        s.path('M-29 -2.6C-37 -3.4 -42 -7 -46 -14V14C-42 7 -37 3.4 -29 2.6Z','#ffd23f'); s.path('M-29 .6C-37 1 -42 2 -46 4V14C-42 7 -37 3.4 -29 2.6Z','#f0ae1f'); s.ellipse(-46,0,4.4,14.4,'#e09a1a')
def drumarm(x,top,sk):
    """the near arm of the drummer swings the beater against the drum"""
    s.line(x-17,-42,x-33,-58,'#a8622f',5); s.circle(x-35,-60,8,'#d9d3ee'); s.circle(x-36,-61,7,'#ffffff')
    P=((x-1,-73),(x+3,-49),(x-13,-43)); s.path(curve(P),stroke=dim(top,.3),sw=13.4); s.path(curve([(a-1.6,b-1.6) for a,b in P]),stroke=top,sw=9.8); s.circle(x-17,-42,6.2,sk)
def band():
    """three players, marching left"""
    for i,(x,top,sk,hr) in enumerate(((232,'#ff5c8a',S1,H1),(150,'#ff5c8a',S5,H5),(66,'#ff5c8a',S3,H2))):
        s.ellipse(x-130,2,40,7,'#120a30',opacity=.38)
        people(x-130,3,1.62,lambda:man((50,30),(50,41),(51,59),[((38,50),(28,54)),((37,50),(31,35)),((40,52),(33,44))][i],[None,((40,54),(33,39)),((41,53),(34,49))][i],((57,73),(63,87)),((40,68),(37,84)),t=top,p='#fff6dc',s=sk,h=hr,hs='shako',hc='#27367d',shoe='#1d1238',r=10,tw=15,aw=5.8,lw=7.6,slv=.92,d=-1))
        if i==0: s.circle(x-130-37,-62,31,'#fff1c9'); s.circle(x-130-37,-62,31,'none',stroke='#3f7cf0',sw=9); s.circle(x-130-37,-62,12,'#ffd23f'); drumarm(x-130,top,sk)
        if i==1: s.circle(x-130-9,-85.6,5.2,sk); trumpet(x-130-9.5,-85); s.circle(x-130-25.5,-79.5,5.2,sk)
        if i==2: [s.circle(x-130-a,-70,b,q) for a,b,q in ((31,18,'#e09a1a'),(34,17,'#ffd23f'),(34,5,'#e09a1a'))]
put(band,214,yU(210)+10)
put(duck,548,yU(548)+8,1.0,slope(yU,548))
put(stall,794,yU(794)+2,1.0); 
for x,y,z,q,a in ((842,322,9,'#ff8fb0',20),(858,300,7,'#e9b06a',-15),(836,292,6,'#ffffff',40),(862,338,7,'#ff8fb0',60)): s.raw(f'<rect x="{-z/2}" y="{-z/2}" width="{z}" height="{z}" rx="2" fill="{q}" transform="translate({x} {y}) rotate({a})"/>')
s.circle(922,yU(926)-90,168,fade('#ffb347',.55,.2)); put(raccoon,922,yU(922)+20,.99,-1)
put(flowers,1196,yU(1196)+8,.98,slope(yU,1196))
put(ladybird,1532,yU(1532)+10,.98,slope(yU,1532))
wall(yU,58,62,'#2b6f68',5)
def banner(f,x0,x1,dy,h,col,text,size,rope='#fff1c9'):
    """a cloth hung over the wall below a street"""
    n=30; P=[(x0+(x1-x0)*i/n,f(x0+(x1-x0)*i/n)+dy+5*sin(math.pi*i/n*3)**2) for i in range(n+1)]; Q_=[(x,y+h+3*sin(i*.62)) for i,(x,y) in enumerate(P)]
    s.raw('<g transform="translate(7 12)" opacity=".35">'); s.path(curve(P+Q_[::-1])+'Z','#061a20'); s.raw('</g>')
    d=''.join(f'M{f1(Q_[0][0]+(x1-x0)*k/34)} {f1(f(x0+(x1-x0)*k/34)+dy+h-2)}v13' for k in range(35)); s.path(d,stroke=darken(col,.3),sw=5) if h>58 else None; s.path(curve(P+Q_[::-1])+'Z',col); s.path(curve([(x,y+7) for x,y in P]),stroke=lighten(col,.55),sw=5,cap='butt')
    for x,y in (P[0],P[-1]): s.circle(x+(9 if x==P[0][0] else -9),y+10,7,'#ffffff'); s.circle(x+(9 if x==P[0][0] else -9),y+10,3.2,'#1a1236'); s.path(f'M{f1(x+(9 if x==P[0][0] else -9))} {f1(y+10)}L{f1(x+(2 if x==P[0][0] else -2))} {f1(y-16)}',stroke=rope,sw=5)
    xm=(x0+x1)/2
    with s.at(xm,f(xm)+dy+h/2+3,1,slope(f,xm)): s.label(0,0,text,size=size,color=INK,weight=800)

# ------------------------------------------------------------------ the quarter between the two streets
xs=[-10+i*20 for i in range(82)]; s.path(curve([(x,yU(x)+118) for x in xs])+'L1610 800L-10 800Z',s.grad('#0d3a40','#165550')); s.path(curve([(x,yU(x)+120) for x in xs]),stroke='#0a2b33',sw=9,cap='butt')
banner(yU,84,506,58,56,'#ffb038','Trouble somewhere',43)
def tree(x,y,r_,q='#1f7f58'): s.rect(x-5,y-r_*.9,10,r_*.9,'#3a2a3a'); s.circle(x,y-r_*1.5,r_,q); s.path(f'M{f1(x+r_*.2)} {f1(y-r_*2.48)}A{f1(r_)} {f1(r_)} 0 0 1 {f1(x-r_*.3)} {f1(y-r_*.55)}A{f1(r_*1.4)} {f1(r_*1.4)} 0 0 0 {f1(x+r_*.2)} {f1(y-r_*2.48)}Z',darken(q,.22)); s.circle(x-r_*.4,y-r_*1.85,r_*.16,lighten(q,.35))
near=[(-34,130,150,1),(118,96,118,0),(232,128,152,0),(382,104,128,1),(506,120,166,0),(676,132,142,1),(836,100,170,2),(950,126,136,0),(1100,136,158,1),(1256,110,170,0),(1384,130,150,1)]
for x,r_ in ((104,40),(222,34),(372,40),(494,32),(646,42),(824,38),(944,34),(1090,42),(1246,38),(1376,36)): tree(x+2,yL(x)-40,r_,['#1f7f58','#2a9263'][int(x)%2])
for i,(x,w,h,k) in enumerate(near): house(x,yL(x+w/2)-40,w,h,['#2b5a78','#33508a','#2a6a70','#443f8a'][i%4],['#8a4f9a','#2f8f8a','#c2577f','#4a78c4'][i%4],'#ffd869',k,11,.24)

# ------------------------------------------------------------------ the calm parade
street(yL,LX,WL,56,62)
SL=[lanterns(x+WL-38,yL(x+WL-38)-41,n) for x,n in zip(LX[0:3],(2,3,5))]

put(rabbit,120,yL(120)+12,1.0,slope(yL,120)*.6)
put(whale,472,yL(472)+12,1.02,slope(yL,472))
put(dragon,838,yL(838)+18,.96)
put(mushrooms,1196,yL(1196)+12,.98,slope(yL,1196))
wall(yL,62,64,'#3a7f78',9)
banner(yL,64,318,66,62,'#7fd8ff','All calm',46)

# ------------------------------------------------------------------ people watching, seen from behind
def fan(x,y,k,sk,hr,st,top,extra=None):
    with s.at(x,y,k):
        s.path('M-46 92C-48 44 -30 30 0 30S48 44 46 92Z',top); s.path('M14 31C40 36 47 54 46 92H22C26 64 24 44 14 31Z',darken(top,.2)); s.rect(-11,14,22,24,darken(sk,.14),r=8); s.circle(-29,2,7,sk); s.circle(29,2,7,darken(sk,.14))
        hd=darken(hr,.3); hl=lighten(hr,.3)
        if st=='long': s.path('M-32 -4C-36 24 -34 44 -36 58C-14 66 14 66 36 58C34 44 36 24 32 -4Z',hr)
        if st=='pony': s.path('M-7 -8C-12 24 -10 44 0 60C10 44 12 24 7 -8Z',hr)
        if st=='puffs': s.circle(-26,-24,17,hr); s.circle(26,-24,17,hd)
        if st=='bun': s.circle(0,-36,14,hr)
        H='M-31 2C-34 -42 34 -42 31 2C29 24 16 30 0 30S-29 24 -31 2Z' if st!='afro' else 'M-40 -4C-42 -52 42 -52 40 -4C38 26 20 32 0 32S-38 26 -40 -4Z'
        if st=='bald': s.path(H,sk); s.path('M-31 2C-31 24 -16 30 0 30S31 24 31 2C24 14 12 16 0 16S-24 14 -31 2Z',hr)
        else: s.path(H,hr); s.path('M12 -31C34 -20 34 10 14 29C30 24 33 4 31 -2C30 -18 24 -28 12 -31Z',hd); s.path('M-20 -14Q-16 -26 -4 -28',stroke=hl,sw=5)
        if st=='pony': s.rect(-9,-12,18,9,'#ffd23f',r=4)
        if st=='cap': s.path('M-32 0C-34 -44 34 -44 32 0Q0 -9 -32 0Z','#ff8a3d'); s.path('M12 -32C32 -24 34 -8 32 0L18 -3C22 -14 20 -26 12 -32Z','#d96a24')
        if st=='beanie': s.path('M-33 -2C-36 -46 36 -46 33 -2Z','#7fd8ff'); s.rect(-36,-10,72,15,'#d9f4ff',r=7); s.circle(0,-38,10,'#ffffff')
        if extra: extra()
def glowstick(x0,y0,x1,y1,q='#ffb038',z=15): s.circle(x1,y1,z*2.6,GLOW); s.line(x0,y0,x1,y1,'#1a1236',5); s.circle(x1,y1,z,q); s.circle(x1-z*.25,y1-z*.25,z*.55,lighten(q,.6)); s.rect(x1-6,y1-z-4,12,6,'#1a1236',r=2)
s.path(curve([(x,yL(x)+124) for x in xs])+'L1610 1010L-10 1010Z','#2c6f6c'); s.path(curve([(x,yL(x)+127) for x in xs]),stroke='#1d5250',sw=8,cap='butt')
crowd_=[(402,948,'#5c3a26','#1d1238','afro','#ffd23f'),(494,962,'#f1c19b','#c2472c','long','#17a398'),(590,946,'#c68642','#2a1a14','cap','#e8476f'),(686,962,'#8d5a3b','#1d1238','puffs','#ff8a3d'),(780,946,'#e0a47c','#b9b4c9','bald','#3f7cf0'),(874,962,'#f1c19b','#e0a03a','pony','#7d4fe0'),(968,948,'#5c3a26','#1d1238','bun','#2fae6a'),(1062,962,'#c68642','#3a2018','beanie','#ff5c8a'),(306,980,'#8d5a3b','#2a1a14','bun','#ff5c8a'),(212,986,'#e0a47c','#5a2f1a','cap','#3f7cf0'),(118,984,'#5c3a26','#1d1238','pony','#ffd23f'),(24,988,'#f1c19b','#e0a03a','beanie','#e8476f'),(1152,952,'#e0a47c','#7a3f22','long','#ffb038')]
for x,y,x1,y1,q in ((636,1004,640,882,'#ff8a3d'),(1012,1004,1024,886,'#ffd23f'),(446,1004,444,884,'#ff5a66')): glowstick(x,y,x1,y1,q,17)
for a in crowd_: fan(*a[:2],1.16,*a[2:])

# ================================================================== the near roof, the camera, Chip
R0=864
def roof():
    B_=f'M1238 {R0}L1610 {R0-6}V1010H1150Z'; s.path(f'M1226 {R0+2}L1238 {R0}L1150 1010H1128Z','#5a1f4a'); s.path(B_,'#c9457c'); cp=s.clip(f'<path d="{B_}"/>'); s.raw(f'<g clip-path="{cp}">')
    for r_ in range(6):
        y=R0-14+r_*28; d=e_=''
        for q in range(-1,12):
            x=1126+q*46+(23 if r_%2 else 0); g=f'M{x} {y}H{x+46}V{y+18}Q{x+23} {y+42} {x} {y+18}Z'
            if (q*3+r_*5)%4==0: e_+=g
            else: d+=g
        s.path(d,'#e0608f',stroke='#a83468',sw=3); s.path(e_,'#ee7ba3',stroke='#a83468',sw=3)
    s.raw('</g>'); s.line(1240,R0-1,1610,R0-7,'#a83468',22); s.line(1240,R0-5,1610,R0-11,'#ff9ab8',13); [s.line(1290+i*62,R0-14,1290+i*62,R0+6,'#a83468',4) for i in range(6)]
def camera(x,y,rot,k=1):
    """a street camera that looks left"""
    with s.at(x,y,k,rot):
        s.path('M-92 -34H56a16 16 0 0 1 16 16V18a16 16 0 0 1 -16 16H-92Z','#eef3ff'); s.path('M-92 6H72V18a16 16 0 0 1 -16 16H-92Z','#b3c0e4'); s.path('M-116 -46H40a10 10 0 0 1 10 10V-30H-116Z','#ffffff'); s.path('M-116 -34H50V-26H-116Z','#8fa0cf'); s.rect(-106,-30,20,60,'#2b2150',r=6); s.ellipse(-106,0,10,24,'#4a3f86'); s.ellipse(-108,0,7,17,'#1a1236'); s.ellipse(-110,-5,2.6,6,'#7fd8ff'); s.circle(48,-10,7,'#ff3d57'); s.circle(46,-12,2.4,'#ffd0d6'); s.path('M-60 18H20',stroke='#8fa0cf',sw=5)
s.line(1580,R0,1580,262,'#1a1236',19); s.line(1576,R0,1576,262,'#4a3f86',8); s.path('M1579 300Q1580 246 1530 244',stroke='#1a1236',sw=15)
CS,CX,CY,CR_=262,1432,646,-6; CC='#ff8a3d'; ca,sa=cos(rad(CR_)),sin(rad(CR_)); ck=CS/200
def BP(x,y): return CX+ck*(x*ca-y*sa),CY+ck*(x*sa+y*ca)
arm_=darken(CC,.13); roof()
camera(1500,214,-11,1.02)
s.ellipse(1430,R0-4,104,11,'#7a2350',opacity=.55)
for sg,fx in ((-1,1384),(1,1480)):
    a_=BP(sg*40,90); s.path(f'M{f1(a_[0])} {f1(a_[1])}Q{f1((a_[0]+fx)/2+sg*8)} {f1((a_[1]+R0)/2-10)} {fx} {R0-26}',stroke=arm_,sw=22)
    s.path(f'M{fx+34} {R0-8}C{fx+36} {R0-40} {fx-2} {R0-46} {fx-16} {R0-32}C{fx-32} {R0-30} {fx-38} {R0-20} {fx-38} {R0-8}Z','#7fd8ff'); s.rect(fx-41,R0-14,78,10,'#3f9fd0',r=5)
# the two lamplighter poles
LA,LB_=(1027,yU(1027)-38-6-7.5*23.4+3),(1012,yL(1012)-41-6-4.5*23.4+3)
HA,HB=(1254,500),(1226,654)
tip1=(LA[0]+40,LA[1]+20); u=math.dist(tip1,HA); d1=((HA[0]-tip1[0])/u,(HA[1]-tip1[1])/u); end1=(HA[0]+d1[0]*52,HA[1]+d1[1]*52)
def pole(a,b,w=13): s.line(a[0]+5,a[1]+9,b[0]+5,b[1]+9,'#0a1a26',w,opacity=.32); s.line(*a,*b,'#6b3520',w); n=math.dist(a,b); nx,ny=(b[1]-a[1])/n,-(b[0]-a[0])/n; nx,ny=(nx,ny) if ny<0 else (-nx,-ny); s.line(a[0]+nx*2,a[1]+ny*2,b[0]+nx*2,b[1]+ny*2,'#e8a45c',w*.55)
pole(tip1,end1)
s.circle(LA[0]+22,LA[1]+2,64,PINKG)
with s.at(tip1[0],tip1[1],1,math.degrees(math.atan2(-d1[1],-d1[0]))+90): s.rect(-10,-2,20,24,'#ffd23f',r=4); s.rect(1,-2,9,24,'#d99a1a',r=4); s.path('M-13 0C-20 -22 -4 -30 -2 -48C12 -38 20 -16 13 0Z','#ff6a3d'); s.path('M-7 0C-10 -13 0 -18 0 -30C9 -20 12 -8 7 0Z','#ffe45c')
for a,z in ((-112,11),(-60,9)): x,y=LA[0]+math.cos(rad(a))*48,LA[1]+math.sin(rad(a))*36; star4(x,y,z,'#fff6c0')
bell=(LB_[0]+3,LB_[1]-31); tip2=(bell[0]+34,bell[1]-26); u=math.dist(tip2,HB); d2=((HB[0]-tip2[0])/u,(HB[1]-tip2[1])/u); pole(tip2,(HB[0]+d2[0]*46,HB[1]+d2[1]*46))
s.path(f'M{f1(tip2[0]+6)} {f1(tip2[1]+4)}Q{f1(bell[0]+4)} {f1(tip2[1]-14)} {f1(bell[0])} {f1(bell[1]-14)}',stroke='#6f7fb0',sw=8)
with s.at(*bell): s.path('M-29 14C-24 2 -14 -4 -11 -22Q0 -32 11 -22C14 -4 24 2 29 14Q0 24 -29 14Z','#e3eaff'); s.path('M4 -28Q10 -26 11 -22C14 -4 24 2 29 14Q18 19 8 20C12 4 6 -10 4 -28Z','#9fb0dc'); s.path('M-14 -2Q-10 -10 -8 -20',stroke='#ffffff',sw=4)
s.path(f'M{f1(bell[0]+33)} {f1(bell[1]+10)}c14 -8 2 -18 14 -26M{f1(bell[0]+4)} {f1(bell[1]-40)}c-12 -12 10 -20 -2 -34s10 -18 2 -32',stroke='#e6ecfa',sw=6,opacity=.9)
# arms, body, cap
for (px,py),(hx_,hy_),b in ((BP(-90,-14),HA,(-46,26)),(BP(-90,36),HB,(-22,34))): s.path(f'M{f1(px)} {f1(py)}Q{f1((px+hx_)/2+b[0])} {f1((py+hy_)/2+b[1])} {hx_} {hy_}',stroke=arm_,sw=22)
n=len(s.out); s.chip(CX,CY,CS,pose='stand',mood='joy',color=CC,shadow=False,rotate=CR_,arms=False,look=(-6,-4)); del s.out[n+1:n+7]
with s.at(CX,CY,ck,CR_):
    C_='M-100 -86C-108 -138 -52 -164 14 -160C74 -156 108 -124 100 -86C60 -98 -44 -100 -100 -86Z'; s.path(C_,'#7d4fe0'); inside(C_,('M30 -166C70 -140 74 -108 60 -80H120V-166Z',dict(fill='#5a34b4')),('M-60 -90C-62 -128 -30 -150 6 -160M-10 -92C-14 -124 -4 -146 10 -160M44 -92C50 -120 34 -146 12 -160',dict(stroke='#9b78f2',sw=5)))
    s.path('M-101 -89Q0 -106 101 -87',stroke='#4a2a9c',sw=10); s.path('M-86 -92C-84 -72 -44 -66 -18 -68C10 -70 40 -80 46 -98C10 -104 -50 -102 -86 -92Z','#4a2a9c'); s.path('M-74 -84C-60 -76 -38 -73 -18 -75',stroke='#7d5fd0',sw=5); s.circle(12,-161,9,'#ffd23f'); s.path('M-84 -112Q-76 -134 -52 -144',stroke='#b9a0ff',sw=7)
GL,GS='#ffffff','#cfc4ea'
def fist(x,y,k,ang,flip=1):
    """a white glove closed around a rod that runs along ang"""
    with s.at(x,y,k,ang):
        s.ellipse(2,7*flip,22,20,GS); s.ellipse(0,5*flip,21,18.5,GL)
        for i in range(4): s.rect(-22.5+i*11,-17,12,32,GS,r=6); s.rect(-22+i*11,-18,10.4,31,GL,r=5.2)
        s.path(f'M-20 {13*flip}Q-4 {23*flip} 12 {17*flip}',stroke=GS,sw=10); s.path(f'M-20 {11.5*flip}Q-4 {21*flip} 12 {15.5*flip}',stroke=GL,sw=8.4)
fist(*HA,1.12,math.degrees(math.atan2(d1[1],d1[0]))); fist(*HB,1.12,math.degrees(math.atan2(d2[1],d2[0])))

# ------------------------------------------------------------------ the two scores that count
def score(x,y,text,to,col,up):
    a=math.atan2(to[1]-y,to[0]-x); w,h=150,62
    for dx,dy,q,o in ((5,9,'#061a20',.35),(0,0,col,None)):
        s.path(f'M{f1(x+w/2-34+dx)} {f1(y-24+dy)}L{f1(to[0]+dx)} {f1(to[1]+dy)}L{f1(x+w/2-34+dx)} {f1(y+25+dy)}Z',q,opacity=o); s.rect(x-w/2+dx,y-h/2+dy,w,h,q,r=20,opacity=o)
    s.rect(x-w/2+6,y-h/2+6,w-12,h-12,'#ffffff',r=15); s.poly([(x-50,y+(13 if up else -13)),(x-22,y+(13 if up else -13)),(x-36,y+(-15 if up else 15))],col,stroke=col,sw=5); s.label(x+23,y+1,text,size=49,color=INK,weight=900)
score(868,92,'0.8',(LA[0]-22,LA[1]-3),'#ff4d63',1); score(902,588,'0.5',(LB_[0]-22,LB_[1]),'#2f8fe0',0)
s.save('/home/user/sky-book/art/'+KEY+'.svg')
