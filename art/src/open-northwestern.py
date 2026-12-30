import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('northwestern')
s = Scene('open-northwestern', u.palette, w=1700, h=2200, title=u.name.replace('\n',' ')+' under its GPU sky',
          desc='A windy fall evening on the Lakefill: the harvest moon rises out of Lake Michigan beside the far Chicago skyline, the slate spire of University Hall and the silver dome of Dearborn Observatory stand behind a calm pond, and Chip, a pink computer chip in a flying cap, leans back on the big painted shore rocks to fly a bright kite while a goose flaps and honks at it.')
R = random.Random(23); P = s.path

# ---------------------------------------------------------------- the top edge of everything below, so that no star is hidden
KX,KY,KA,KK = 352,1092,-52,1.0                                            # the kite: centre, tilt, scale
UX,UY,UK = 1090,1602,.905                                                 # University Hall: axis of the spire, ground, scale
SKY = [(0,1188),(112,1188),(120,1150),(206,1150),(212,972),(262,950),(402,944),(414,980),(452,1064),(492,1160),(512,1188),(1020,1188),(1040,1080),(1062,1010),(1074,905),(1108,905),(1122,1010),(1142,1080),(1156,1188),(1408,1188),(1416,1112),(1492,1112),(1500,1188),(1700,1188)]
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=['#100736','#1f0f6e','#4526bd','#7a4be8','#ff9ccf'], avoid=[(0,0,14,1300),(1686,0,14,1300),(0,0,1700,12)])

# ---------------------------------------------------------------- helpers
def rp(segs, nd=1):
    """path data from absolute segments [('M',x,y),('C',...),('Q',...),('L',x,y),'Z'], written relative and rounded so that the file stays small"""
    X=Y=0; o=''; r=(lambda v:round(v,nd)) if nd else round
    def num(v):
        q=f'{v:.{nd}f}'.rstrip('0').rstrip('.') if nd else str(v); return '0' if q in ('-0','') else q
    for g in segs:
        if g=='Z': o+='z'; continue
        V=[r(v) for v in g[1:]]
        if g[0]=='M': W=[num(v) for v in V]; o+='M'
        else: W=[num(v-(Y if i%2 else X)) for i,v in enumerate(V)]; o+=g[0].lower()
        o+=''.join(('' if i==0 or w[0]=='-' else ' ')+w for i,w in enumerate(W)); X,Y=V[-2],V[-1]
    return o
def sm(P_, close=True, k=.1667, nd=1):
    """smooth curve through points"""
    n=len(P_); S=[('M',*P_[0])]
    for i in range(n if close else n-1):
        g=lambda j: P_[j%n] if close else P_[max(0,min(n-1,j))]
        (ax,ay),(bx,by),(cx,cy),(ex,ey)=g(i-1),g(i),g(i+1),g(i+2)
        S.append(('C',bx+(cx-ax)*k,by+(cy-ay)*k,cx-(ex-bx)*k,cy-(ey-by)*k,cx,cy))
    return rp(S+(['Z'] if close else []),nd)
def ln(P_, close=True, nd=1): return rp([('M',*P_[0])]+[('L',*p) for p in P_[1:]]+(['Z'] if close else []),nd)
def joined(L, nd=1):
    """one outline from several smooth pieces that share their end points (sharp corners between them)"""
    S=[('M',*L[0][0])]
    for Q in L:
        n=len(Q)
        for i in range(n-1):
            g=lambda j: Q[max(0,min(n-1,j))]
            (ax,ay),(bx,by),(cx,cy),(ex,ey)=g(i-1),g(i),g(i+1),g(i+2)
            S.append(('L',cx,cy) if n==2 else ('C',bx+(cx-ax)/6,by+(cy-ay)/6,cx-(ex-bx)/6,cy-(ey-by)/6,cx,cy))
    return rp(S+['Z'],nd)
def spline(P_, n=8):
    """sampled smooth curve through points (open)"""
    out=[]
    for i in range(len(P_)-1):
        g=lambda j: P_[max(0,min(len(P_)-1,j))]
        a,b,c,e=g(i-1),g(i),g(i+1),g(i+2)
        for q in range(n):
            t=q/n; f=lambda v:.5*(2*b[v]+(c[v]-a[v])*t+(2*a[v]-5*b[v]+4*c[v]-e[v])*t*t+(3*b[v]-a[v]-3*c[v]+e[v])*t**3); out.append((f(0),f(1)))
    return out+[P_[-1]]
def band(Q, w):
    """outline of a ribbon along the points Q; w(t) = width at t from 0 to 1"""
    m=len(Q)-1; L=[]; Rr=[]
    for i,(x,y) in enumerate(Q):
        (x0,y0),(x1,y1)=Q[max(0,i-1)],Q[min(m,i+1)]; h=math.hypot(x1-x0,y1-y0) or 1; nx,ny=-(y1-y0)/h,(x1-x0)/h; v=w(i/m)/2; L.append((x+nx*v,y+ny*v)); Rr.append((x-nx*v,y-ny*v))
    return L+Rr[::-1]
def taper(P_, W, n=6):
    """a limb through points P_ with widths W"""
    def w(t): j=min(len(W)-2,int(t*(len(W)-1))); return W[j]+(W[j+1]-W[j])*(t*(len(W)-1)-j)
    return band(spline(P_,n), w)
def lens(x, y, w, h):
    """a flat sliver of light on water, or a thin cloud"""
    return [('M',x-w/2,y),('Q',x,y-h,x+w/2,y),('Q',x,y+h,x-w/2,y),'Z']
def lenses(L, col, o=None, nd=0):
    P(rp([g for q in L for g in lens(*q)],nd), col, opacity=o)

# ---------------------------------------------------------------- behind the stars: moonlight on the horizon, and the wind in broad curls, tone on tone
i0 = len(s.out); MX,YH = 158,1372                                         # moon, eye level
# pink light of the moonrise, low over the lake and strongest around the moon; it lies behind the stars as well
s.defs.append('<linearGradient id="nwg1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b659e6" stop-opacity="0"/><stop offset=".5" stop-color="#dc62d6" stop-opacity=".7"/><stop offset="1" stop-color="#ff8dbb"/></linearGradient>'
  '<radialGradient id="nwg2" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" gradientTransform="translate(158 1390) scale(900 250)"><stop offset="0" stop-color="#ffe3b8"/><stop offset=".35" stop-color="#ffb9ae" stop-opacity=".95"/><stop offset=".7" stop-color="#ff86b8" stop-opacity=".6"/><stop offset="1" stop-color="#ff86b8" stop-opacity="0"/></radialGradient>')
s.rect(-2,1184,1704,200,'url(#nwg1)'); s.rect(-2,1140,1100,240,'url(#nwg2)')
def curl(pts, r, turns, W, o, up=True, col='#9d7cff'):
    Q=spline(pts,10); (x0,y0),(x1,y1)=Q[-2],Q[-1]; a=math.atan2(y1-y0,x1-x0); g=1 if up else -1
    cx,cy=x1-math.sin(a)*r*g,y1+math.cos(a)*r*g; b=math.atan2(y1-cy,x1-cx); n=int(turns*22)
    for i in range(1,n+1): t=i/n; q=r*(1-.80*t); Q.append((cx+q*math.cos(b+g*t*turns*math.tau),cy+q*math.sin(b+g*t*turns*math.tau)))
    e=band(Q,lambda t: W*min(1,t/.45)**.8*(1 if t<.62 else 1-.62*(t-.62)/.38)); P(sm(e[::2],True), col, opacity=o)
curl([(1760,596),(1560,640),(1330,600),(1080,628),(860,690),(700,662)],62,1.25,44,.17,True)
curl([(1760,712),(1620,760),(1460,726),(1330,770)],48,1.2,34,.15,False)
curl([(1240,850),(1000,800),(760,856),(520,820),(330,760),(150,770)],70,1.3,50,.18,False)
curl([(1760,1000),(1640,962),(1510,1018),(1404,998)],42,1.2,30,.17,True)
curl([(1010,968),(880,936),(760,990),(640,980)],46,1.2,34,.18,True)
wind=s.out[i0:]; del s.out[i0:]; s.out[1:1]=wind

# ---------------------------------------------------------------- the harvest moon rises out of the lake
s.circle(MX,YH-6,176,'#fff0c9',opacity=.20); s.circle(MX,YH-6,146,'#fff0c9',opacity=.28)
s.circle(MX,YH-6,118,'#fff3d2')
for x,y,r in ((-44,-64,17),(-8,-88,10),(36,-52,24),(-70,-26,12),(-14,-30,14),(72,-22,13),(60,-86,8)): s.circle(MX+x,YH-6+y,r,'#ffdfa9')
for x,y,r in ((-47,-67,11),(33,-56,17),(-17,-33,9)): s.circle(MX+x,YH-6+y,r,'#ffeabf')
def cloud(x,y,w,h,col,hi,seed=0):
    """a long flat paper cloud: three soft humps on a straight belly, light on its back"""
    q=random.Random(seed); T=[(x-w*.5,y)]+[(x+w*a,y-h*b*q.uniform(.85,1.1)) for a,b in ((-.34,.42),(-.20,.62),(-.06,1),(.10,.92),(.24,.50),(.38,.30))]+[(x+w*.5,y)]
    P(sm(T,False)+f'q{f1(-w*.25)} {f1(h*.30)} {f1(-w*.5)} {f1(h*.22)}t{f1(-w*.5)} {f1(-h*.22)}z',col); P(joined([T[1:-1],[T[-2],(x+w*.30,y-h*.26),(x+w*.10,y-h*.62),(x-w*.06,y-h*.70),(x-w*.20,y-h*.36),T[1]]]),hi)
CL=((640,1236,430,24,'#a653dd','#cb7fec',5),(1330,1250,300,20,'#8d46d6','#b06ce8',4),(1610,1296,330,24,'#b552d4','#d882e6',9),(300,1352,330,17,'#ff93b4','#ffc4c4',7),(820,1322,380,20,'#e86fcb','#ffa3d3',6),(14,1330,230,18,'#ff9fb6','#ffd3c8',3))
for a in CL: cloud(*a)
# ---------------------------------------------------------------- Chicago, far down the shore: small, hazy, a few lit windows
def tower(x,w,h,col,top=None,lit=1):
    y=YH-h; T=top or [(0,0),(1,0)]; s.poly([(x,YH+2)]+[(x+w*a,y+b) for a,b in T]+[(x+w,YH+2)],col); s.poly([(x+w*.62,YH+2),(x+w*.62,y+(T[-1][1] if T[-1][1]>T[0][1] else T[0][1])),(x+w,y+T[-1][1]),(x+w,YH+2)],darken(col,.16))
    if lit: WIN.extend((x+w*q.uniform(.16,.7),y+q.uniform(.16,.86)*h+4) for _ in range(max(1,int(w*h/330))))
q=random.Random(5); WIN=[]; V1,V2,V3,V4='#a372e6','#8f5fdc','#7a4ccc','#6a3dbb'
for x,w,h in ((424,20,24),(446,16,36),(470,14,30),(520,22,42),(566,26,34),(604,20,46),(640,24,38),(700,26,32),(724,22,22),(742,24,16)): tower(x,w,h,V1)
tower(456,15,78,V2)                                                       # Aon Center
for i,(x,h) in enumerate(((477,62),(488,76),(499,90))): s.poly([(x+(1.1 if k%2 else 0),YH+2-(h+2)*k/6) for k in range(7)]+[(x+11-(1.1 if k%2 else 0),YH+2-(h+2)*k/6) for k in range(6,-1,-1)],(V2,V3,V2)[i])      # St. Regis, three towers with rippling sides
tower(516,16,66,V3,[(0,8),(.5,-10),(1,8)]); s.line(524,YH-70,524,YH-90,V3,2.5)                                  # Two Prudential
tower(538,17,58,V2,[(0,16),(1,0)])                                        # the slanted roof on Michigan Avenue
s.poly([(560,YH+2),(566,YH-92),(586,YH-92),(592,YH+2)],V4); P(f'M562 {YH-14}L589 {YH-40}M590 {YH-14}L563 {YH-40}M564 {YH-44}L588 {YH-68}M588 {YH-44}L564 {YH-68}',stroke=V2,sw=2.4); s.line(571,YH-90,571,YH-120,V4,3); s.line(581,YH-90,581,YH-116,V4,3)      # John Hancock Center
tower(608,20,74,V3,[(0,18),(.3,18),(.3,6),(.68,6),(.68,0),(1,0)]); s.line(623,YH-74,623,YH-104,V3,2.8)          # Trump Tower shape
tower(634,15,54,V2)
s.poly([(654,YH+2),(654,YH-62),(664,YH-62),(664,YH-88),(673,YH-88),(673,YH-112),(692,YH-112),(692,YH-78),(701,YH-78),(701,YH+2)],V4); s.poly([(684,YH+2),(684,YH-112),(692,YH-112),(692,YH-78),(701,YH-78),(701,YH+2)],darken(V4,.2)); s.line(678,YH-110,678,YH-142,V4,3.4); s.line(687,YH-110,687,YH-138,V4,3.4)      # Willis Tower
WIN+=[(q.uniform(657,680),YH-q.uniform(8,56)) for _ in range(9)]+[(q.uniform(675,682),YH-q.uniform(60,104)) for _ in range(4)]
P(''.join(f'M{f1(a)} {f1(b)}h4v5h-4z' for a,b in WIN if b<YH-6),'#ffdf8f')
P(sm([(404,YH+3),(440,YH-9),(500,YH-6),(560,YH-10),(640,YH-7),(720,YH-13),(790,YH-20),(860,YH-30),(930,YH-36),(1000,YH-34),(1080,YH-30)],False)+'V1400H404Z','#6b3fbf')

# ---------------------------------------------------------------- Lake Michigan
s.rect(-2,YH,1704,832,s.grad('#ffc4da','#c4a5fb','#5cc3ee','#1fbccb','#1698c2','#2472c8','#3150ae','#2b3a94'))
s.rect(-2,YH-1,1704,5,'#ffe4e0')
def swell(y,amp,wl,ph,h,col,o,hi=None,x1=1000):
    """a long low wave: a crest line and a soft shaded back"""
    f=lambda x: y+amp*math.sin(x/wl+ph)+amp*.45*math.sin(x/(wl*.41)+ph*2.1)
    X=range(-40,x1,46); T=[(x,f(x)) for x in X]; B=[(x,f(x)+h*(.55+.45*math.sin(x/(wl*.63)+ph*1.7))) for x in X]
    P(sm(T+B[::-1],True,.15,0),col,opacity=o)
    if hi: P(sm(T,False,.1667,0),stroke=hi,sw=max(3,h*.13),opacity=.9)
swell(1462,5,90,.4,16,'#8fb6f6',.7); swell(1512,7,110,1.9,20,'#37b9e2',.7); swell(1568,8,120,.2,26,'#12a3bf',.65); swell(1634,10,140,2.6,32,'#0f8fb6',.65,'#8ff0ec'); swell(1716,12,150,1.1,38,'#127fb8',.6,'#7fe6ee'); swell(1812,14,170,3.3,46,'#1d62b4',.6,'#74d4f0'); swell(1922,16,180,.7,54,'#26499f',.6,'#69bdf0'); swell(2040,18,200,2.2,60,'#263a92',.6,'#6fb0f2')
def spread(n,y0,y1,cx,sp0,sp1,w0,w1,pw=1.25):
    """slivers of light that widen towards us"""
    L=[]
    for i in range(n): f=((i+R.random())/n)**pw; y=y0+(y1-y0)*f; L.append((cx+R.gauss(0,1)*(sp0+(sp1-sp0)*f),y,R.uniform(.55,1.25)*(w0+(w1-w0)*f),1.6+4.2*f))
    return L
lenses(spread(46,YH+12,1800,900,420,420,70,190),'#ffffff',.45); lenses(spread(40,YH+60,2190,260,300,300,60,190),'#a6f3f2',.6); lenses(spread(26,1560,2190,260,320,300,60,200),'#1a4fa8',.35)
lenses(spread(50,YH+6,2120,MX,30,78,60,170,1.1),'#ffb7a8',.9); lenses(spread(46,YH+4,2060,MX,18,52,50,130,1.1),'#ffe3b0',.95); lenses(spread(26,YH+4,1900,MX,9,26,34,80,1.1),'#fffbe9',1)
# ---------------------------------------------------------------- on the lake: a long ore freighter on the horizon, three sailing dinghies
with s.at(344,YH+1):
    P('M-60 0L-62 -11H-44V-9H34V-12H58L56 0Z','#53309f'); P('M-60 -11V-21H-49V-11ZM34 -12V-23H52V-12ZM42 -23V-31H47V-23Z','#6b43b8'); P('M-40 -9.5H30',stroke='#8a5fd0',sw=3); P('M-54.5 -21V-29',stroke='#53309f',sw=2); [s.rect(x,y,3,3,'#ffdf8f') for x,y in ((-57,-18),(-53,-18),(37,-20),(42,-20),(47,-20))]
def dinghy(x,y,k,c,hull='#fff3e0'):
    with s.at(x,y,k):
        lenses([(4,5,96,5)],'#ffffff',.7); lenses([(-6,16,44,3.4),(-10,26,30,3),(-4,35,20,2.4)],c,.75)
        with s.at(0,0,1,-9):
            P('M4 -8V-112',stroke='#5a3aa0',sw=3.4); P('M8 -108Q-34 -66 -46 -17L6 -14Z',c); P('M8 -108Q-12 -62 -14 -16L6 -14Z',lighten(c,.35)); P('M10 -92L38 -16L10 -12Z','#fff6ea'); P('M10 -92L38 -16L26 -14.5Z','#e3cfe6')
            s.circle(-18,-16,6,'#8d5a3b'); P('M-27 -9Q-18 -16 -9 -9V-4H-27Z','#ff8f4a'); P('M-46 -8H44Q34 6 18 7H-30Q-42 4 -46 -8Z',hull); P('M-46 -8H44L42 -4.5H-45Z','#4b2fb8')
dinghy(330,1442,.42,'#ff5c8a'); dinghy(214,1474,.55,'#ffc93c'); dinghy(436,1500,.72,'#ff8f4a')
# ================================================================ foliage: clumps with scalloped paper edges, lit from the left
def puff(x,y,rx,ry,n,q,j=.12):
    """a closed outline of round bumps"""
    a0=q.uniform(0,6.28); A=[a0+math.tau*(i+q.uniform(-.2,.2))/n for i in range(n)]; V=[(x+rx*q.uniform(1-j,1)*math.cos(a),y+ry*q.uniform(1-j,1)*math.sin(a)) for a in A]; d=f'M{V[0][0]:.0f} {V[0][1]:.0f}'; X,Y=round(V[0][0]),round(V[0][1])
    for a,b in V[1:]+V[:1]: a,b=round(a),round(b); r=math.hypot(a-X,b-Y)*.60; d+=f'a{r:.0f} {r:.0f} 0 0 1 {a-X} {b-Y}'; X,Y=a,b
    return d+'z'
def dab(x,y,z,a):
    """a tiny leaf, as path data"""
    c,k=math.cos(a)*z,math.sin(a)*z; return rp([('M',x,y),('Q',x+c*.5+k*.42,y+k*.5-c*.42,x+c,y+k),('Q',x+c*.5-k*.42,y+k*.5+c*.42,x,y),'Z'],0 if z>9 else 1)
def crown(C, cols, seed=1, dabs=6, z=11, flat=.9, bump=1):
    """a tree top from clumps C=[(x,y,r)], back to front. cols: dark, middle, light, highlight"""
    q=random.Random(seed); dk,md,lt,hi=cols
    for x,y,r in C:
        n=max(7,int(6.2*r**.5*.32*bump)+5); P(puff(x+r*.07,y+r*.09,r,r*flat,n,q),dk); P(puff(x-r*.03,y-r*.03,r*.95,r*flat*.94,n,q),md); P(puff(x-r*.18,y-r*.20,r*.68,r*flat*.64,max(6,n-3),q),lt); d=e=''
        for _ in range(dabs):
            a,g=q.uniform(2.7,5.2),q.uniform(.15,.62); d+=dab(x-r*.12+r*g*math.cos(a),y-r*.12+r*g*flat*math.sin(a),z*q.uniform(.8,1.3),q.uniform(-.9,.3))
        for _ in range(dabs):
            a,g=q.uniform(-.6,2.0),q.uniform(.45,.82); e+=dab(x+r*g*math.cos(a),y+r*g*flat*math.sin(a),z*q.uniform(.8,1.3),q.uniform(-.9,.3))
        if dabs: P(e,dk); P(d,hi)
RAS=('#8b1f73','#cf3380','#f45c94','#ffb0c4'); PLU=('#3f2088','#6236b4','#8a55da','#c9a2ff'); COR=('#b13468','#ea5a6c','#ff8f70','#ffcfa6'); GOL=('#cc6f2f','#f7a531','#ffcf4c','#fff3ac'); TEL=('#0c4a78','#127791','#25a5a6','#86e6cb')
def trunk(x,y,w,h,c='#4a2560'):
    P(sm([(x-w,y+2),(x-w*.45,y-h*.3),(x-w*.40,y-h),(x+w*.40,y-h),(x+w*.45,y-h*.3),(x+w,y+2)],True,.08),c); P(f'M{f1(x+w*.12)} {f1(y)}V{f1(y-h)}',stroke=darken(c,.35),sw=w*.45,cap='butt')
# ================================================================ University Hall (1869), from photographs: gabled tower block, slate spire, wing with three dormers, small turret
S0,S1,S2,S3,S4='#fff6e2','#ffe7c8','#f3c6b2','#cf97b4','#8f5f9e'         # limestone: lit, base, shade, deep shade, joints
RL,RM,RD,RK='#a9a3ff','#7a74e4','#4d45ac','#332b84'                       # slate
CU,CD='#54dcbc','#1f9c9a'                                                 # copper
GL=s.grad('#fff3ae','#ffc24a'); GO='#ffc24a'; GD='#3b3590'; WD='#a9503f'
def lancet(x,y0,y1,w,c):
    """a pointed window from sill y0 up to its tip y1"""
    a=w/2; t=y1+w*.95; P(f'M{f1(x-a)} {f1(y0)}V{f1(t)}Q{f1(x-a)} {f1(y1+w*.36)} {f1(x)} {f1(y1)}Q{f1(x+a)} {f1(y1+w*.36)} {f1(x+a)} {f1(t)}V{f1(y0)}Z',c)
def courses(x0,x1,y0,y1,n,c,q,sw=2.6,l=(8,22)): P(''.join(f'M{f1(q.uniform(x0,x1-l[1]))} {f1(y0+(y1-y0)*(i+.5)/n)}h{f1(q.uniform(*l))}' for i in range(n)),stroke=c,sw=sw,cap='butt')
def sash(x,y,w,h,lit=True,mull=1,bars=2,t=5):
    """a stone framed window; x centre, y top"""
    s.rect(x-w/2-t,y-t-3,w+2*t,h+t*2+3,S0); s.rect(x+w/2,y-t-3,t,h+2*t+3,S2); s.rect(x-w/2-t-3,y+h+t-1,w+2*t+6,4,S0); s.rect(x-w/2-t-3,y+h+t+3,w+2*t+6,3,S3); s.rect(x-w/2,y,w,h,GL if lit else GD)
    P(''.join(f'M{f1(x-w/2+w*(i+1)/(mull+1))} {f1(y)}v{f1(h)}' for i in range(mull))+''.join(f'M{f1(x-w/2)} {f1(y+h*(j+1)/bars)}h{f1(w)}' for j in range(bars-1)),stroke='#7a4a70' if lit else '#8d86e0',sw=2.4,cap='butt')
def louver(x,y,w,h,c=RL,d=RD,face='#8f8aee'):
    """a small gabled dormer with louvers on the spire; x,y = middle of its foot"""
    s.poly([(x-w*.5,y),(x-w*.5,y-h*.55),(x,y-h*.98),(x+w*.5,y-h*.55),(x+w*.5,y)],face); lancet(x,y-1,y-h*.66,w*.52,RK); P(''.join(f'M{f1(x-w*.24)} {f1(y-h*k)}h{f1(w*.48)}' for k in (.1,.22,.34)),stroke=RM,sw=1.8,cap='butt')
    s.poly([(x-w*.70,y-h*.42),(x,y-h*1.10),(x,y-h*.90),(x-w*.56,y-h*.38)],c); s.poly([(x+w*.70,y-h*.42),(x,y-h*1.10),(x,y-h*.90),(x+w*.56,y-h*.38)],d)
def hall(X,Y,k):
    q=random.Random(5)
    with s.at(X,Y,k):
        # roof of the wing with slate courses, copper ridge, chimney and stepped parapet
        s.poly([(60,-290),(96,-374),(388,-374),(400,-290)],RM); P(''.join(f'M{f1(92-(i+1)*6)} {-374+(i+1)*12}H{f1(389+(i+1)*2)}' for i in range(6)),stroke=RD,sw=2.4,opacity=.75); courses(110,380,-368,-296,12,RL,q,3,(14,34))
        s.rect(94,-379,296,7,CU); s.rect(94,-374,296,2.5,CD); s.rect(338,-404,34,34,S2); s.rect(338,-404,20,34,S1); s.rect(333,-409,44,8,S0); s.poly([(376,-290),(376,-386),(384,-386),(384,-394),(392,-394),(392,-402),(402,-402),(402,-290)],S1); s.rect(394,-402,8,112,S3)
        # ---- the spire: a steep slate pyramid with copper hips, louvers and the clock
        s.poly([(25,-560),(39,-556),(112,-300),(80,-290)],RD); s.poly([(-25,-560),(25,-560),(82,-290),(-82,-290)],s.grad(RL,RM)); P(''.join(f'M{f1(-25-57*t)} {f1(-560+270*t)}H{f1(25+57*t)}' for t in [i/17 for i in range(1,17)]),stroke=RD,sw=2,opacity=.55)
        for x,y in ((56,-502),(72,-446),(90,-390)): s.poly([(x-13,y),(x-15,y-22),(x+3,y-32),(x+9,y-8),(x+7,y+2)],RK); s.poly([(x-15,y-22),(x+3,y-34),(x+11,y-10),(x+6,y-8),(x+1,y-26),(x-14,y-18)],RM)
        for x,y in ((-47,-388),(47,-388),(-21,-440),(21,-440)): louver(x,y,26,44)
        P('M-25 -560L-82 -290M25 -560L82 -290',stroke=CD,sw=8); P('M-26 -560L-83 -290M24 -560L81 -290',stroke=CU,sw=4.5)
        s.circle(1.5,-514,24,RK); s.circle(0,-516,24,CU); s.circle(0,-516,19.5,'#fff9e6'); P(''.join(f'M{f1(13*math.sin(a))} {f1(-516-13*math.cos(a))}L{f1(17*math.sin(a))} {f1(-516-17*math.cos(a))}' for a in [math.pi*i/6 for i in range(12)]),stroke=NIGHT,sw=2.6); P('M0 -516L-8 -510M0 -516L4 -529',stroke=NIGHT,sw=3.6)
        # cornice, open belfry with gables, slender upper spire, finial
        s.poly([(35,-574),(52,-570),(44,-558),(27,-560)],CD); s.poly([(-27,-560),(27,-560),(36,-575),(-36,-575)],CD); s.rect(-38,-580,76,7,CU); s.poly([(38,-580),(54,-576),(54,-570),(38,-573)],CD)
        s.poly([(22,-580),(35,-577),(33,-626),(22,-626)],RK); s.rect(-24,-588,46,9,RL); s.rect(-21,-630,42,46,RM); s.rect(-21,-630,7,46,RL); s.rect(14,-630,7,46,RD)
        for x in (-7.5,7.5): lancet(x,-586,-626,12,GO)
        s.poly([(-20,-634),(20,-634),(0,-732)],RM); s.poly([(-20,-634),(-6,-634),(0,-732)],RL); s.poly([(20,-634),(33,-630),(0,-732)],RD); s.poly([(22,-622),(36,-618),(30,-660)],RK)
        s.poly([(-29,-618),(0,-676),(29,-618),(20,-618),(0,-654),(-20,-618)],RL); s.poly([(0,-676),(29,-618),(20,-618),(0,-654)],RD); s.poly([(-20,-618),(0,-654),(20,-618)],'#908bee'); s.circle(0,-631,4,GO)
        P('M-1 -672L0 -732',stroke=CU,sw=3.4); s.rect(-2.5,-746,5,18,CU); s.poly([(-8,-746),(8,-746),(5,-738),(-5,-738)],CU); s.circle(0,-750,6.5,CU); s.circle(2,-749,3.6,CD); s.rect(-1.4,-762,2.8,8,CU)
        # ---- the wing
        s.rect(82,-290,304,290,S1); courses(90,374,-280,-44,58,S2,q); courses(90,374,-284,-48,40,S0,q); s.poly([(82,-290),(112,-290),(100,-150),(100,0),(82,0)],S3,opacity=.75); s.rect(80,-290,308,9,S3); s.rect(80,-297,312,8,RK); s.rect(80,-299,312,3.5,CU)
        for i,x in enumerate((146,232,318)):
            s.poly([(x+16,-290),(x+16,-340),(x+34,-352),(x+48,-324),(x+44,-290)],RK); s.rect(x-19,-338,38,48,S0); s.rect(x+12,-338,7,48,S2); lancet(x,-294,-344,20,GL if i!=1 else GD); P(f'M{x} -336V-294M{x-10} -314h20',stroke='#7a4a70' if i!=1 else '#8d86e0',sw=2)
            s.poly([(x-28,-326),(x,-400),(x,-374),(x-20,-322)],S0); s.poly([(x+28,-326),(x,-400),(x,-374),(x+20,-322)],S3); s.poly([(x-19,-324),(x,-374),(x+19,-324),(x+12,-330),(x,-352),(x-12,-330)],S1); s.rect(x-24,-294,48,5,S0)
            sash(x,-262,30,46,i!=2); 
            if i: sash(x,-186,30,54,i!=1); sash(x,-106,34,68,True)
        s.rect(82,-34,304,34,S2); s.rect(82,-38,306,7,S0); [s.rect(x-14,-22,28,14,GD) for x in (232,318)]
        P('M275 -296V0',stroke=CD,sw=6.5,cap='butt'); P('M274 -296V0',stroke=CU,sw=3.4,cap='butt')
        # entrance: gabled porch, round arch, wooden doors, steps
        sash(146,-186,28,30,False); s.poly([(98,-92),(146,-168),(194,-92),(194,-20),(98,-20)],S1); s.poly([(178,-108),(194,-92),(194,-20),(178,-20)],S3); P('M97 -88L146 -166L195 -88',stroke=S3,sw=10); P('M96 -90L146 -170L196 -90',stroke=S0,sw=7.5); s.rect(143,-180,6,14,S0); s.circle(146,-182,6,S0); s.circle(148,-181,3.4,S2); lancet(146,-118,-140,15,S3)
        P('M118 -26V-72a28 28 0 0 1 56 0V-26Z',S0); P('M124 -26V-71a22 22 0 0 1 44 0V-26Z',GO); P('M126 -26V-66H166V-26Z',WD); P('M146 -66V-26',stroke='#5b2440',sw=3); s.rect(130,-60,11,20,'#ffd98a'); s.rect(151,-60,11,20,'#ffd98a'); P('M146 -92v10',stroke=NIGHT,sw=2.4); s.rect(142,-83,8,10,'#fffbe0')
        for i in range(5): s.poly([(116-i*4.5,-26+i*5.4),(176+i*4.5,-26+i*5.4),(179+i*4.5,-20.6+i*5.4),(113-i*4.5,-20.6+i*5.4)],S0 if i%2==0 else S2)
        # ---- the octagonal turret
        s.poly([(381,0),(384,-36),(381,-338),(449,-338),(450,-36),(459,0)],S1); s.poly([(381,0),(384,-36),(381,-338),(398,-338),(398,0)],S0); s.poly([(430,0),(430,-338),(449,-338),(450,-36),(459,0)],S3); courses(400,428,-330,-44,26,S2,q,2.6,(6,14)); courses(384,398,-320,-44,18,S2,q,2.4,(4,9)); courses(432,448,-320,-44,18,S4,q,2.4,(4,9))
        for x,c in ((390,S2),(414,S3),(440,S4)): lancet(x,-300,-330,13,c); lancet(x+1.5,-300,-326,9,S1 if x<430 else S3)
        s.poly([(400,-146),(414,-182),(428,-146)],S0); s.poly([(406,-146),(414,-168),(422,-146)],S3); s.rect(378,-38,78,6,S0)
        s.poly([(381,-338),(449,-338),(459,-354),(371,-354)],S3); s.poly([(381,-338),(398,-338),(396,-354),(371,-354)],S1); s.rect(369,-361,92,8,S0); s.rect(430,-361,31,8,S2)
        s.rect(380,-418,70,58,S1); s.rect(380,-418,17,58,S0); s.rect(431,-418,19,58,S3); lancet(414,-364,-408,22,CD); P('M405 -372h18M404 -380h20M404 -388h20M406 -396h16',stroke=CU,sw=2.6,cap='butt'); lancet(388.5,-364,-400,9,CD); lancet(441,-364,-400,10,'#17727f')
        s.poly([(386,-428),(442,-428),(415,-524)],RM); s.poly([(386,-428),(402,-428),(415,-524)],RL); s.poly([(428,-428),(446,-426),(415,-524)],RD)
        s.poly([(392,-412),(414,-452),(436,-412)],S1); P('M390 -410L414 -453L438 -410',stroke=S3,sw=6); P('M389 -411L414 -456L439 -411',stroke=S0,sw=5); s.poly([(376,-410),(386,-438),(394,-410)],S0); s.poly([(434,-410),(444,-436),(454,-410)],S3); s.circle(414,-428,3.6,S3)
        P('M404 -432L415 -522M427 -432L415 -522',stroke=CU,sw=2.8); s.rect(413,-534,4,14,CU); s.circle(415,-538,5.5,CU); s.circle(416.5,-537,3,CD)
        # ---- the gabled tower block in front
        s.rect(-82,-292,164,292,S1); s.poly([(-66,-290),(-34,-368),(-34,-376),(-28,-382),(0,-450),(28,-382),(34,-376),(34,-368),(66,-290)],S1)
        s.poly([(54,-292),(82,-292),(82,0),(54,0)],S2); s.poly([(0,-450),(28,-382),(34,-376),(34,-368),(66,-290),(54,-290),(0,-420)],S2); courses(-76,48,-284,-44,54,S2,q); courses(-78,40,-288,-48,44,S0,q); courses(-40,34,-352,-300,10,S2,q,2.6,(6,16)); courses(56,80,-280,-46,24,S3,q,2.6,(6,14))
        P('M-68 -290L-35 -371L-29 -376L-1 -446M1 -446L29 -376L35 -371L68 -290',stroke=S3,sw=9); P('M-69 -292L-36 -373L-30 -378L0 -452L30 -378L36 -373L69 -292',stroke=S0,sw=6.5)
        s.poly([(-9,-444),(-6,-468),(6,-468),(9,-444)],S0); s.poly([(2,-468),(6,-468),(9,-444),(3,-444)],S2); s.poly([(-8,-468),(0,-478),(8,-468)],S0)
        lancet(0,-386,-410,14,S0); lancet(0,-388,-405,8,GD); P('M-50 -304V-326H-40Q-36 -352 0 -364Q36 -352 40 -326H50V-304',stroke=S0,sw=6); P('M-47 -302V-322H-37Q-32 -346 0 -358',stroke=S3,sw=2.4)
        for x in (-16,16): lancet(x,-298,-345,24,S0); lancet(x,-302,-339,16,GL); P(f'M{x} -330V-302M{x-8} -316h16',stroke='#7a4a70',sw=2)
        sash(0,-264,50,46,True,2); s.rect(-46,-206,92,10,S0); s.rect(-46,-197,92,4,S3); s.rect(-40,-193,80,66,S0); s.rect(28,-193,12,66,S2); s.rect(-29,-186,56,50,GL); P('M-10 -186v50M9 -186v50M-29 -166h56',stroke='#7a4a70',sw=2.6,cap='butt'); s.rect(-46,-130,92,9,S0); s.rect(-46,-122,92,4,S3); [s.poly([(x-7,-118),(x+7,-118),(x+4,-106),(x-4,-106)],S2) for x in (-26,0,26)]
        sash(-15,-96,22,50,True,1); sash(15,-96,22,50,False,1); s.rect(-90,-34,180,34,S2); s.rect(-92,-39,184,8,S0); s.rect(62,-34,28,34,S3); s.rect(-18,-24,36,15,GD); P('M0 -24v15',stroke='#8d86e0',sw=2.4)
        for x,c0,c1 in ((-78,S0,S2),(78,S1,S3)):                          # corbelled caps, pinnacles, ball finials
            s.poly([(x-10,-268),(x+10,-268),(x+18,-286),(x-18,-286)],c1); s.rect(x-19,-308,38,23,c0); s.rect(x+7,-308,12,23,c1); s.rect(x-22,-312,44,7,S0); s.poly([(x-11,-312),(x-4,-374),(x+4,-374),(x+11,-312)],c0); s.poly([(x+2,-312),(x+1,-374),(x+4,-374),(x+11,-312)],c1); s.rect(x-7,-378,14,5,S0); s.circle(x,-385,8,c0); s.circle(x+2.4,-384,5,c1); s.poly([(x-4,-391),(x,-400),(x+4,-391)],S0)
# ================================================================ the shore: big limestone blocks, many of them painted, in a true little 3D space
VX,F,CH = 850,1400,6.8                                                    # vanishing point, focal length, height of the eye above the lake
def pj(X,Y,Z): return VX+F*X/Z, YH+F*(CH-Y)/Z
class Face:
    """a flat side of a block: p runs along it, q runs down it (or back over it), both in block units"""
    def __init__(f,O,U,V,w,h): f.O,f.U,f.V,f.w,f.h=O,U,V,w,h
    def pt(f,p,q): return pj(*[f.O[i]+f.U[i]*p+f.V[i]*q for i in range(3)])
    def m(f,L): return [f.pt(*a) for a in L]
    def quad(f): return f.m([(0,0),(f.w,0),(f.w,f.h),(0,f.h)])
    def disc(f,p,q,r,col,n=10): P(sm(f.m([(p+r*math.cos(math.tau*i/n),q+r*math.sin(math.tau*i/n)) for i in range(n)]),True,.18),col)
def tone(b): return (lambda c: lighten(c,min(.5,b))) if b>=0 else (lambda c: darken(c,min(.6,-b)))
def heart(p,q,z):
    H=[(16*math.sin(t)**3*z/16,-(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))*z/16) for t in [math.pi*i/8 for i in range(9)]]
    H[0]=(0,-5*z/16); H[-1]=(0,17*z/16); return [[(p+a,q+b) for a,b in H],[(p-a,q+b) for a,b in H[::-1]]]
# ---- the pictures that people paint. f = face, c = colour as it looks in this light
def p_rainbow(f,c):
    cx,cy,r=f.w*.5,f.h*1.12,f.h*1.0; n=12; A=[math.pi+math.pi*i/n for i in range(n+1)]
    for i,q in enumerate(('#ff5c8a','#ff8f4a','#ffd23f','#3fd9a8','#4aa8ff')):
        a,b=r*(1-i*.125),r*(1-(i+1)*.125); P(joined([f.m([(cx+a*1.25*math.cos(t),cy+a*math.sin(t)) for t in A]),f.m([(cx+a*1.25,cy),(cx+b*1.25,cy)]),f.m([(cx+b*1.25*math.cos(t),cy+b*math.sin(t)) for t in A[::-1]]),f.m([(cx-b*1.25,cy),(cx-a*1.25,cy)])]),c(q))
    for x in (cx-r*1.02,cx+r*1.02):
        for a,b,z in ((-.18,.80,.17),(.04,.72,.21),(.24,.82,.16)): f.disc(x+a*f.h/1.05,b*f.h,z*f.h,c('#ffffff'))
def p_hearts(f,c):
    for p,q,z,k in ((.18,.44,.30,'#ff5c8a'),(.50,.47,.40,'#fff3e0'),(.81,.42,.29,'#ffc93c'),(.335,.22,.10,'#ffc93c'),(.345,.74,.12,'#ffd9e6'),(.66,.20,.11,'#ff5c8a'),(.665,.76,.10,'#ffffff'),(.035,.18,.09,'#ffffff'),(.955,.80,.10,'#ff5c8a')): P(joined([f.m(e) for e in heart(p*f.w,q*f.h,z*f.h)]),c(k))
def p_sun(f,c):
    cx,cy=f.w*.5,f.h*.98; r=f.h*.50
    for i in range(11):
        a=math.pi*(1+(i+.5)/11); d=.085; l=1.62 if i%2 else 1.95
        P(ln(f.m([(cx+r*1.14*math.cos(a-d*1.5),cy+r*1.14*math.sin(a-d*1.5)),(cx+r*l*1.12*math.cos(a),cy+r*l*math.sin(a)),(cx+r*1.14*math.cos(a+d*1.5),cy+r*1.14*math.sin(a+d*1.5))])),c('#ffe37a' if i%2 else '#fff6dc'))
    f.disc(cx,cy,r,c('#ffd23f'),14); f.disc(cx-r*.02,cy+r*.06,r*.74,c('#ffb02e'),14)
def p_waves(f,c):
    for j,k in enumerate(('#fff3e0','#19c9b5','#fff3e0','#3b57d6')):
        y=f.h*(.22+j*.20); n=16; T=[(f.w*i/n,y+f.h*.075*math.sin(i*math.pi/2+j*1.3)) for i in range(-1,n+2)]; B=[(p,q+f.h*(.10 if j%2==0 else .16)) for p,q in T]; P(sm(f.m(T+B[::-1]),True,.16),c(k))
def daisy(f,c,p,q,r,k,m,n=9):
    P(''.join(sm(f.m([(p+r*(.55+.45*math.cos(t))*math.cos(a)-r*.20*math.sin(t)*math.sin(a),q+r*(.55+.45*math.cos(t))*math.sin(a)+r*.20*math.sin(t)*math.cos(a)) for t in [math.tau*j/6 for j in range(6)]]),True,.2) for a in [math.tau*i/n+p for i in range(n)]),c(k)); f.disc(p,q,r*.30,c(m),8)
def p_daisies(f,c):
    for p,q,r,k,m in ((.09,.40,.38,'#ffffff','#ff8f4a'),(.285,.66,.30,'#ff5c8a','#fff3e0'),(.47,.34,.34,'#ffffff','#ff5c8a'),(.655,.68,.32,'#8a5cf0','#fff3e0'),(.85,.38,.38,'#ffffff','#ff8f4a')): daisy(f,c,p*f.w,q*f.h,r*f.h,k,m)
    for p,q in ((.19,.16),(.385,.84),(.57,.90),(.75,.16),(.965,.80)): f.disc(p*f.w,q*f.h,f.h*.055,c('#fff3e0'),8)
def p_whale(f,c):
    w,h=f.w,f.h; k=h*.88; o=w*.44; X=lambda L: f.m([(o+a*k,h*.55+b*k) for a,b in L])
    P(sm(X([(-.78,.02),(-.70,-.26),(-.36,-.38),(.06,-.34),(.42,-.12),(.70,-.06),(.86,-.24),(1.04,-.30),(.98,-.12),(1.12,-.02),(.90,.04),(.72,.18),(.30,.32),(-.30,.34),(-.66,.24)])),c('#3b57d6'))
    P(sm(X([(-.77,.06),(-.40,.12),(.05,.16),(.40,.12),(.62,.16),(.30,.32),(-.30,.34),(-.64,.24)])),c('#dff3ff')); P(''.join(ln(X([(a,.17),(a+.08,.30)]),False) for a in (-.44,-.28,-.12,.04,.20)),stroke=c('#9fc4ee'),sw=3)
    f.disc(o-.52*k,h*.55-.08*k,.055*k,c('#1d1238'),8); P(sm(X([(-.74,.10),(-.62,.15),(-.50,.10)]),False),stroke=c('#1d1238'),sw=4)
    P(sm(X([(-.24,-.42),(-.26,-.56),(-.40,-.62),(-.50,-.54)]),False),stroke=c('#ffffff'),sw=7); P(sm(X([(-.24,-.42),(-.20,-.58),(-.06,-.62),(.04,-.52)]),False),stroke=c('#ffffff'),sw=7)
def p_checker(f,c):
    n,m=8,3; P(''.join(ln(f.m([(f.w*i/n,f.h*j/m),(f.w*(i+1)/n,f.h*j/m),(f.w*(i+1)/n,f.h*(j+1)/m),(f.w*i/n,f.h*(j+1)/m)])) for i in range(n) for j in range(m) if (i+j)%2),c('#fff3e0'))
def p_stripes(f,c,K=('#fff3e0','#ff8f4a','#fff3e0','#19c9b5')):
    n=9; w=f.w/n
    for i in range(-1,n+1): 
        if i%2==0: P(ln(f.m([(i*w,f.h),(i*w+w,f.h),(i*w+w*1.9,0),(i*w+w*.9,0)])),c(K[(i//2)%len(K)]))
def p_zig(f,c,K=('#fff3e0','#ff5c8a')):
    n=10
    for j,k in enumerate(K):
        y=f.h*(.18+j*.36); T=[(f.w*i/n,y+(f.h*.16 if i%2 else 0)) for i in range(n+1)]; P(ln(f.m(T+[(p,q+f.h*.19) for p,q in T[::-1]])),c(k))
def p_berries(f,c):
    for p,q,r in ((.12,.53,.30),(.37,.50,.33),(.63,.55,.31),(.88,.50,.30)):
        x,y,k=p*f.w,q*f.h,r*f.h; X=lambda L: f.m([(x+a*k,y+b*k) for a,b in L])
        P(sm(X([(0,-.72),(.52,-.74),(.80,-.32),(.60,.36),(0,.98),(-.60,.36),(-.80,-.32),(-.52,-.74)])),c('#f0304a')); P(''.join(ln(X([(a,b),(a+.05,b+.14)]),False) for a,b in ((-.44,-.30),(0,-.34),(.42,-.30),(-.24,.06),(.24,.06),(0,.42))),stroke=c('#ffe37a'),sw=4)
        P(ln(X([(0,-.52),(-.24,-.72),(-.62,-.66),(-.34,-.90),(-.40,-1.14),(-.08,-1.0),(0,-1.24),(.08,-1.0),(.40,-1.14),(.34,-.90),(.62,-.66),(.24,-.72)])),c('#1fa58f'))
def p_dots(f,c,k='#fff3e0'):
    n=max(3,round(f.w/f.h*2.1))
    for j in range(2):
        for i in range(n+j): f.disc(f.w*(i+.5-j*.5)/n,f.h*(.30+.44*j),f.h*.13,c(k),8)
def p_hands(f,c):
    """children's handprints"""
    for p,q,a,z,k in ((.17,.56,-.25,.62,'#fff3e0'),(.40,.46,.10,.66,'#ffd23f'),(.63,.58,-.08,.62,'#7a45e0'),(.85,.47,.28,.60,'#8ff0dc')):
        x,y=p*f.w,q*f.h; ca_,sa_=math.cos(a),math.sin(a); T=lambda u,v:(x+(u*ca_-v*sa_)*z,y+(u*sa_+v*ca_)*z); d=sm(f.m([T(*e) for e in ((-.27,.10),(-.24,-.14),(0,-.19),(.24,-.14),(.27,.10),(.15,.34),(-.15,.34))]),True,.18)
        for u,v,g,l in ((-.21,-.12,-.22,.40),(-.075,-.17,-.07,.50),(.075,-.17,.07,.48),(.21,-.12,.20,.38),(.22,.10,.92,.23)):
            m=lambda o,r: T(u+math.sin(g)*r+math.cos(g)*o,v-math.cos(g)*r+math.sin(g)*o); r_=.075 if g>.5 else .06; d+=sm(f.m([m(-r_,-.04),m(-r_,l*.78),m(0,l),m(r_,l*.78),m(r_,-.04)]),True,.17)
        P(d,c(k))
def p_tiny(f,c,k='#ffffff',n=((.16,.34,.17),(.36,.66,.21),(.55,.32,.18),(.76,.62,.22),(.92,.28,.15))):
    for p,q,z in n: P(joined([f.m(e) for e in heart(p*f.w,q*f.h,z)]),c(k))
def p_fish(f,c):
    for p,q,z,k,g in ((.15,.40,.30,'#ffc93c',1),(.46,.62,.34,'#fff3e0',1),(.78,.38,.32,'#ff5c8a',1)):
        x,y,h=p*f.w,q*f.h,z*f.h; X=lambda L: f.m([(x+a*h*g,y+b*h) for a,b in L])
        P(joined([X([(-1.2,0),(-.6,-.62),(.2,-.60),(.86,0)]),X([(.86,0),(1.44,-.52)]),X([(1.44,-.52),(1.28,0),(1.44,.52)]),X([(1.44,.52),(.86,0)]),X([(.86,0),(.2,.60),(-.6,.62),(-1.2,0)])]),c(k)); f.disc(x-.62*h*g,y-.12*h,.12*h,c('#1d1238'),8); P(sm(X([(-.14,-.40),(.04,0),(-.14,.40)]),False),stroke=c('#7a5cf0'),sw=5)
def p_halfheart(f,c):
    """a heart that is still being painted"""
    H=joined([f.m(e) for e in heart(f.w*.56,f.h*.36,f.h*.355)]); P(H,c('#ffd3df')); s.raw(f'<g clip-path="{s.clip(chr(60)+"path d="+chr(34)+H+chr(34)+"/>")}">')
    P(''.join(ln(f.m([(f.w*.56-f.h*(.56-i*.12),f.h*(.92-i*.02)),(f.w*.56-f.h*(.30-i*.135),f.h*(-.10+i*.075))]),False) for i in range(5)),stroke=c('#ff5c8a'),sw=17); s.raw('</g>')
ST,ST1,ST2,ST3='#d8c9ee','#f6effc','#ab97d2','#6f5bab'                    # raw limestone in evening light
LAWN=1.9
def block(X,Z,a,b,Y0,Y1,yaw=0,paint=None,pic=None,side=None,ch=.16,seed=0,drip=.86,top=None,inland=False,tpic=None):
    """one block. X,Z centre; a,b half sizes; Y0,Y1 heights; paint colour; pic draws on its front; side = colour of the other faces"""
    q=random.Random(seed*7+3); c_,s_=math.cos(yaw),math.sin(yaw); j=lambda v: v*q.uniform(.45,1.5)
    C=[]; W=[(-a,-b),(a,-b),(a,b),(-a,b)]
    for i,(p,r) in enumerate(W): (p0,r0),(p2,r2)=W[i-1],W[(i+1)%4]; k1,k2=j(ch),j(ch); d1,d2=math.hypot(p0-p,r0-r),math.hypot(p2-p,r2-r); C+=[(p+(p0-p)*k1/d1,r+(r0-r)*k1/d1),(p+(p2-p)*k2/d2,r+(r2-r)*k2/d2)]
    V=[(X+c_*p-s_*r,Z+s_*p+c_*r) for p,r in C]; n=len(V); T=[Y1+q.uniform(-.05,.05) for _ in V]
    for i in range(n):
        (x0,z0),(x1,z1)=V[i],V[(i+1)%n]; L=math.hypot(x1-x0,z1-z0); nx,nz=(z1-z0)/L,-(x1-x0)/L
        if nx*(-(x0+x1)/2)+nz*(-(z0+z1)/2)<=0: continue
        yb=LAWN-.04 if inland and nx>.5 else Y0; t0,t1=T[i],T[(i+1)%n]; b_=-.55*nx-.45*nz-.45; g=tone(b_*.55 if b_>0 else b_*.40)      # light falls from the left
        E=[pj(x0,t0,z0),pj(x1,t1,z1),pj(x1,yb,z1),pj(x0,yb,z0)]; P(ln(E),g(ST))
        if i%2==0 or L<.5: 
            if paint: P(ln([E[0],E[1],pj(x1,t1-(t1-yb)*drip*.95,z1),pj(x0,t0-(t0-yb)*drip*.95,z0)]),g(side or paint))
            continue
        f=Face((x0,(t0+t1)/2,z0),((x1-x0)/L,0,(z1-z0)/L),(0,-1,0),L,(t0+t1)/2-yb)
        if paint and nz<-.6:
            m=max(4,int(L*2.6)); D=[(L,f.h*(drip+q.uniform(-.06,.04)))]                                             # the paint runs down in drips
            for k in range(m):
                x=L*(1-(k+.5)/m)+q.uniform(-.05,.05); l=f.h*min(1.0,drip+q.uniform(-.05,.15)); r_=q.uniform(.045,.075); D+=[(x+r_*1.9,f.h*(drip-.07)),(x+r_,l-.05),(x,l),(x-r_,l-.05),(x-r_*1.9,f.h*(drip-.07))]
            D+=[(0,f.h*(drip+q.uniform(-.06,.04)))]; d=joined([[E[0],E[1]],[E[1],f.pt(*D[0])],f.m(D),[f.pt(*D[-1]),E[0]]]); P(d,g(paint))
            if pic: s.raw(f'<g clip-path="{s.clip(chr(60)+"path d="+chr(34)+d+chr(34)+"/>")}">'); pic(f,g); s.raw('</g>')
        elif paint: P(ln(E),g(side or paint))
        elif nz<-.6:
            for v in (.30,.63): P(sm(f.m([(L*i/7,f.h*(v+q.uniform(-.045,.045))) for i in range(8)]),False),stroke=g('#c4b2e2'),sw=3)      # layers in the stone
            for _ in range(int(L*1.6)): x,y=q.uniform(.1,.85)*L,q.uniform(.2,.85)*f.h; l=q.uniform(.12,.34); P(sm(f.m([(x,y),(x+l*.5,y+q.uniform(-.05,.05)),(x+l,y+q.uniform(-.06,.06))]),False),stroke=g(ST2),sw=3.4)
    TP=[pj(x,t,z) for (x,z),t in zip(V,T)]; P(ln(TP),lighten(top or paint,.34) if (paint or top) else ST1)
    if tpic:
        f=Face((X-c_*a-s_*b,Y1,Z-s_*a+c_*b),(c_,0,s_),(s_,0,-c_),2*a,2*b); s.raw(f'<g clip-path="{s.clip(chr(60)+"path d="+chr(34)+ln(TP)+chr(34)+"/>")}">'); tpic(f,lambda v:v); s.raw('</g>')
    P(ln(TP[7:8]+TP[0:3],False),stroke=lighten(top or paint,.68) if paint else '#ffffff',sw=max(2,min(6,460/Z*.16)))
# ================================================================ a Canada goose that has just met the kite
def feather(bx,by,ex,ey,w):
    L=math.hypot(ex-bx,ey-by) or 1; dx,dy=(ex-bx)/L,(ey-by)/L; p=lambda t,v:(bx+dx*L*t-dy*w*v,by+dy*L*t+dx*w*v)
    return rp([('M',*p(0,.3)),('Q',*p(.5,.62),*p(.86,.5)),('Q',*p(1,.42),*p(1,0)),('Q',*p(.97,-.5),*p(.8,-.52)),('Q',*p(.45,-.6),*p(0,-.3)),'Z'],0)
INK='#20133f'
def wing(S,E_,W,a0,a1,L0,L1,end,cols):
    """lifted wing: shoulder, elbow, wrist; the flight feathers fan from angle a0 to a1; end = where the wing meets the back"""
    c1,c2,c3,c4,hi=cols; n=9; tip=lambda t: (W[0]+(L0+(L1-L0)*t)*math.cos(math.radians(a0+(a1-a0)*t)),W[1]+(L0+(L1-L0)*t)*math.sin(math.radians(a0+(a1-a0)*t)))
    lerp=lambda a,b,t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t); last=tip(1); sec=[]
    for i in range(7): t=i/6; b=lerp(lerp(W,E_,min(1,t*1.6)),lerp(E_,S,max(0,t*1.6-.6)),t); e=lerp(last,end,t); e=(e[0]+14*math.sin(math.pi*t),e[1]+16*math.sin(math.pi*t)); sec.append((b,e))
    for b,e in sec[::-1]: P(feather(*b,*e,30),c2); P(ln([lerp(b,e,.4),lerp(b,e,.93)],False),stroke=hi,sw=2.4)
    for i in range(n-1,-1,-1): t=i/(n-1); e=tip(t); P(feather(W[0]+4,W[1]+6,*e,27),c1); P(ln([lerp(W,e,.45),lerp(W,e,.94)],False),stroke=c2,sw=2.6)
    P(''.join(feather(*b,*lerp(b,e,.62),30) for b,e in sec[::-1]),c3); P(''.join(feather(W[0],W[1],*lerp(W,tip(i/6),.56),28) for i in range(6,-1,-1)),c3)
    for b,e in sec: g=lerp(b,e,.60); P(f'M{f1(g[0]-9)} {f1(g[1]-6)}q8 9 17 2',stroke=hi,sw=3)
    P(''.join(feather(*b,*lerp(b,e,.34),32) for b,e in sec[::-1])+''.join(feather(W[0],W[1],*lerp(W,tip(i/4),.32),30) for i in range(4,-1,-1)),c4)
    P(sm(taper([S,E_,W,lerp(W,tip(0),.30),lerp(W,tip(0),.62)],[40,34,30,18,1],5)),c4); P(sm(spline([lerp(S,E_,.3),E_,W],4)[::2],False),stroke=hi,sw=5)
P('M868 1240Q908 1298 958 1352',stroke='#fff3e0',sw=2.6)                     # somebody else's kite, far down the shore
with s.at(862,1234,.18,-46):
    for q_,c in ((((0,-168),(130,-44),(0,196)),'#0f9a98'),(((0,-168),(-130,-44),(0,196)),'#19c9b5'),(((0,-90),(62,-44),(0,72)),'#ee9a2c'),(((0,-90),(-62,-44),(0,72)),'#ffc93c')): s.poly(q_,c)
P('M887 1258q8 20 -14 22t-30 -10t-34 6t-30 -4',stroke='#fff3e0',sw=3.6)
# ---------------------------------------------------------------- behind the campus: a dark treeline that lets the pale stone glow
def hedge(x0,x1,y,h,w,col,seed,base=1640,lit=None):
    q=random.Random(seed); x=x0; d=f'M{x0} {base}V{y}'; e=''; X,Y=x0,y
    while x<x1:
        a=q.uniform(*w); yy=round(y-q.uniform(0,h)); x=round(x+a); r=math.hypot(x-X,yy-Y)*.56; d+=f'a{r:.0f} {r:.0f} 0 0 1 {x-X} {yy-Y}'; X,Y=x,yy
        if lit: e+=dab(x-a*.6,yy-a*.02,q.uniform(8,13),q.uniform(-.9,.2))
    P(d+f'V{base}z',col); 
    if lit: P(e,lit)
P(sm([(740,1376),(800,1362),(860,1350),(930,1344),(1010,1346),(1010,1420),(740,1420)],False),'#8a45c8'); hedge(812,1720,1372,26,(26,46),'#7a3bbd',3); hedge(872,1720,1424,34,(28,52),'#5a2da0',4,1640,'#8a55da')
crown([(934,1500,50),(980,1476,56),(900,1548,42),(958,1552,54)],PLU,11,6); crown([(1540,1470,50),(1690,1440,60),(1500,1520,40)],PLU,12,5)
trunk(1000,1606,9,70); crown([(1012,1512,40),(982,1530,42),(1010,1556,40)],RAS,13,6)
hall(UX,UY,UK)

# ---------------------------------------------------------------- Dearborn Observatory: round stone drum, iron balcony, silver dome open to the stars
def observatory(X,Y,k):
    q=random.Random(8); drum=s.grad(S0,S1,S2,S3,angle=0)
    with s.at(X,Y,k):
        # low wing with slate roof and copper gutter
        s.rect(40,-78,170,78,S1); courses(80,170,-70,-6,16,S2,q); s.poly([(20,-76),(58,-134),(150,-134),(214,-76)],RM); P('M50 -122H164M42 -110H176M34 -98H188M27 -87H200',stroke=RD,sw=2.4,opacity=.8); courses(60,160,-130,-82,8,RL,q,3,(12,24)); s.rect(20,-80,196,7,CU); s.rect(20,-75,196,3,CD); s.rect(56,-137,96,5,CU)
        for x in (112,136): sash(x,-58,15,38,x<120,1,2,4)
        # drum
        s.rect(-76,-140,152,140,drum); courses(-70,30,-134,-8,30,S2,q,2.6,(8,18)); courses(30,72,-134,-8,22,S4,q,2.6,(6,12)); s.rect(-80,-12,160,12,drum); s.rect(-80,-14,160,4,S0)
        for x,w in ((-44,17),(-6,20),(36,17)): lancet(x,-104,-132,w+8,S0); lancet(x,-106,-129,w,GL)
        for x,w in ((-46,18),(38,18)): sash(x,-62,w,40,True,1,2,4)
        P('M-20 -4V-44a14 14 0 0 1 28 0V-4Z',S0); P('M-15 -4V-43a9 9 0 0 1 18 0V-4Z',WD); P('M-6 -52V-4',stroke='#5b2440',sw=2)
        # iron balcony, bowed because the drum is round
        P('M-94 -88Q0 -70 94 -88V-81Q0 -62 -94 -81Z',RK); P('M-94 -112Q0 -95 94 -112',stroke=RK,sw=4.4); P(''.join(f'M{f1(94*math.sin(a))} {f1(-112+8.6*math.cos(a))}v24' for a in [math.radians(v) for v in range(-84,85,12)]),stroke=RK,sw=2.6,cap='butt'); P('M-94 -103Q0 -85 94 -103',stroke=RK,sw=2.2)
        P('M-82 -140Q0 -128 82 -140V-151Q0 -140 -82 -151Z',RD); P('M-82 -151Q0 -139 82 -151',stroke=RL,sw=3.4)
        # dome of aluminum panels, shutters open, the old telescope looking out
        m=lambda a,t,R=74: (R*math.sin(math.radians(a))*math.cos(math.radians(t)),-164-R*.98*math.sin(math.radians(t)))
        P('M-74 -148Q0 -137 74 -148V-164A74 72.5 0 0 0 -74 -164Z',s.grad('#ffffff','#e6e8ff','#aeb4f2','#7a78d2',angle=22))
        P('M-74 -164Q0 -153 74 -164',stroke='#8e90dc',sw=2.6); P(''.join(sm([m(a,t) for t in range(0,91,15)],False)+f'M{f1(m(a,0)[0])} -160v12' for a in (-62,14,38,60)),stroke='#8e90dc',sw=2.4)
        S=lambda a0,a1,t0: sm([m(a0,t) for t in range(t0,89,12)]+[m(a1,t) for t in range(88,t0-1,-12)],True,.15)
        P(S(-46,-4,0),'#f7f8ff'); P(S(-39,-11,2),s.grad('#2c1f80','#6a3dbb','#ffb93f','#ffe08a')); s.raw(f'<g clip-path="{s.clip(chr(60)+"path d="+chr(34)+S(-39,-11,2)+chr(34)+"/>"+chr(60)+"path d="+chr(34)+"M-110 -190H20V-300H-110Z"+chr(34)+"/>")}">')
        with s.at(-24,-190,1,-24): s.rect(-9.5,-66,19,80,'#fff0c4'); s.rect(3,-66,6.5,80,'#e0a05c'); s.rect(-9.5,-36,19,5,'#ffc93c'); s.rect(-9.5,-10,19,5,'#ffc93c')
        s.raw('</g>')
        with s.at(-24,-190,1,-24): s.rect(-12.5,-74,25,13,'#ffc93c'); s.rect(4,-74,8.5,13,'#d98a2b'); s.ellipse(0,-74,12.5,3.6,'#7a5cf0')
crown([(1512,1560,34)],PLU,14,4)
observatory(1604,1602,1.0)
trunk(1524,1610,7,50); crown([(1522,1530,30),(1504,1556,30),(1540,1560,30)],GOL,15,5,9)
trunk(1694,1612,9,70); crown([(1690,1500,44),(1716,1530,44),(1680,1546,38)],COR,16,6)
# ================================================================ the Lakefill: strip of land between the lake and the pond
G1,G2,G3='#8cf0c0','#4fd6a4','#25ae93'
land=[pj(-4.6,LAWN,400),pj(-4.6,LAWN,60),pj(-4.6,LAWN,17),pj(-3.4,LAWN,15),pj(14,LAWN,15),(1704,1596),(1000,1596),(930,1560),(880,1500),(850,1430),(836,1396)]
cp=s.clip(f'<path d="{ln(land)}"/>'); P(ln(land),s.grad(G1,G2,G3)); s.raw(f'<g clip-path="{cp}">')
for i in range(-16,30,2): s.poly([pj(i*.62,LAWN,70),pj((i+1)*.62,LAWN,70),pj((i+1)*.62,LAWN,14),pj(i*.62,LAWN,14)],'#a6f7cd',opacity=.35)
def way(W,w,c):
    Q=spline(W,8); m=len(Q)-1; A=[];B=[]
    for i,(x,z) in enumerate(Q):
        (a,b),(c_,d)=Q[max(0,i-1)],Q[min(m,i+1)]; h=math.hypot(c_-a,d-b) or 1; nx,nz=-(d-b)/h*w/2,(c_-a)/h*w/2; A.append(pj(x+nx,LAWN,z+nz)); B.append(pj(x-nx,LAWN,z-nz))
    P(sm(A[::2]+B[::-2],True,.14),c)
PATH=[(-2.4,170),(-2.4,90),(-2.5,56),(-2.7,40),(-2.6,30),(-2.0,23.6),(-.4,20.4),(3,19.2),(7,19.0),(12,19.4)]
way(PATH,1.32,'#fff3e4'); way(PATH,1.12,'#f7c9d2'); s.raw('</g>')
# the pond, calm enough to be a mirror
POND=[pj(-.9,1.75,30),pj(-1.2,1.75,25.5),pj(-.5,1.75,22.4),pj(1.6,1.75,21.3),pj(5,1.75,21.0),pj(9,1.75,21.2),pj(14.5,1.75,21.4),pj(18.4,1.75,28.6),pj(8,1.75,28.4),pj(3,1.75,28.9)]
pp=sm(POND,True,.14); P(pp,'#fff3e4'); s.raw(f'<path d="{pp}" fill="none" stroke="#1f9a8c" stroke-width="9"/>'); P(pp,s.grad('#e58ae0','#a274f2','#6f7df2','#4f9cf0')); pc=s.clip(f'<path d="{pp}"/>'); s.raw(f'<g clip-path="{pc}">')
q=random.Random(4)
def mirror(x0,x1,n,cols,y0=1612,y1=1680,w=(26,70)):
    for c in cols: lenses([(q.uniform(x0,x1),q.uniform(y0,y1),q.uniform(*w),q.uniform(2.5,5)) for _ in range(n)],c,.8)
mirror(880,1010,9,('#f45c94','#8a55da','#cf3380')); mirror(1020,1160,8,('#ffe7c8','#ffc24a','#fff6e2'),1612,1700,(30,80)); mirror(1160,1500,14,('#ffe7c8','#ffd98a','#a9a3ff')); mirror(1500,1700,10,('#ffcf4c','#ff8f70','#dfe3ff'))
lenses([(q.uniform(880,1700),q.uniform(1618,1700),q.uniform(50,150),q.uniform(1.6,3)) for _ in range(26)],'#ffffff',.5); s.raw('</g>')
# ---------------------------------------------------------------- life on the lawn
def person(x,y,h,skin,coat,legs,hair,pack=None,step=1,flip=False,bun=False):
    with s.at(x,y,h/100,0,flip):
        s.ellipse(6,1,26,5,'#0f6f78',opacity=.45); P(f'M-3 -42L{-12*step} -3M4 -42L{13*step} -3',stroke=legs,sw=11); P(f'M{-12*step-3} -2h9M{13*step-3} -2h9',stroke='#fff3e0',sw=6)
        P('M-14 -74Q0 -86 14 -74L16 -38H-15Z',coat); P('M4 -80Q12 -79 14 -74L16 -38H5Z',darken(coat,.2))
        if pack: s.rect(-25,-75,14,33,pack,r=6)
        P('M8 -70L19 -50',stroke=darken(coat,.12),sw=8); s.circle(2,-91,11.5,skin); P('M-11 -88C-15 -109 15 -109 13 -94C4 -98 0 -96 -3 -84Z',hair)
        if bun: s.circle(-8,-103,6,hair)
def cyclist(x,y,h,skin,coat,bike,hat,flip=False):
    with s.at(x,y,h/100,0,flip):
        s.ellipse(4,1,48,5,'#0f6f78',opacity=.45)
        for a in (-28,32): s.circle(a,-17,16,'none',stroke='#24145c',sw=4.5); s.circle(a,-17,3,'#24145c')
        P('M-28 -17L-12 -42L18 -42L32 -17M-12 -42L4 -17H-28M4 -17L18 -42L16 -54H26',stroke=bike,sw=5); P('M-17 -47H-5',stroke='#24145c',sw=6)
        P('M-10 -50L8 -34L4 -14',stroke='#24145c',sw=9); P('M-16 -50L4 -84L16 -78L2 -46Z',coat); P('M8 -76L22 -56',stroke=darken(coat,.15),sw=7); s.circle(16,-92,10,skin); P('M5 -92C4 -108 28 -108 27 -93Z',hat)
def dog(x,y,k,c):
    with s.at(x,y,k): P('M-16 -12L-18 0M-9 -12L-7 0M12 -12L10 0M18 -13L21 0',stroke=darken(c,.2),sw=5); P('M-20 -20Q-28 -30 -26 -38',stroke=c,sw=5); P(sm([(-22,-22),(-8,-27),(12,-27),(18,-38),(30,-40),(40,-32),(36,-27),(26,-25),(21,-12),(-10,-9),(-20,-12)]),c); P('M20 -38Q14 -36 15 -26L22 -29Z',darken(c,.3)); s.circle(29,-34,1.8,NIGHT); s.circle(40,-32,2.2,NIGHT)
def goose(X,Y,k,pose='up',flip=False,legs=True):
    """a Canada goose with folded wings; faces right"""
    with s.at(X,Y,k,0,flip):
        if legs:
            s.ellipse(0,2,110,11,'#0f6f78',opacity=.45)
            for a,c in ((22,26),(-14,-16)): P(f'M{a} -104L{c} -6',stroke=INK,sw=11); P(f'M{c-8} -3h30',stroke=INK,sw=8)
        P(sm([(-118,-164),(-180,-160),(-198,-146),(-176,-134),(-124,-132)]),INK); P(sm([(-84,-172),(-134,-170),(-154,-152),(-136,-134),(-96,-122)]),'#ffffff')
        P(sm([(98,-150),(80,-190),(30,-206),(-30,-198),(-86,-178),(-124,-158),(-112,-132),(-58,-106),(0,-94),(54,-102),(86,-120)]),'#c39a9f'); P(sm([(98,-150),(86,-184),(60,-198),(46,-160),(20,-122),(-20,-100),(0,-94),(54,-102),(86,-120)]),'#fbe9df')
        P(sm([(56,-176),(20,-196),(-40,-190),(-96,-172),(-146,-152),(-96,-138),(-40,-126),(10,-130),(44,-148)]),'#8d6580'); P('M20 -176Q-30 -176 -84 -158M26 -160Q-24 -156 -80 -146M10 -144Q-26 -140 -56 -139',stroke='#c9a3ab',sw=5)
        N,hx,hy,ha={'up':([(62,-160),(94,-214),(84,-268),(98,-318)],104,-328,-14),'sky':([(62,-160),(96,-214),(90,-270),(104,-322)],108,-332,-44),'graze':([(72,-156),(124,-160),(150,-104),(166,-52)],174,-36,58)}[pose]
        P(sm(taper(N,[66,44,33,32],6)),INK); P(sm(spline([(N[0][0]+22,N[0][1]-20)]+[(a-14,b) for a,b in N[1:3]],4)[::2],False),stroke='#54458a',sw=6,opacity=1 if pose!='graze' else 0)
        with s.at(hx,hy,1,ha,True):
            P('M-26 -8L-80 -2Q-60 14 -22 12Z','#3d2f6b'); P(sm([(-34,-8),(-26,-26),(-2,-33),(22,-22),(28,4),(14,24),(-8,24),(-28,12)]),INK); P(sm([(-8,-2),(6,-13),(18,-2),(16,20),(2,27),(-7,15)]),'#fff6ee'); s.circle(-12,-15,5.4,'#ffffff'); s.circle(-13.5,-16,3.2,NIGHT)
# two aster colours, one drawing each, many copies
def aster(i,c1,c2):
    r=lambda n,a,b,w,o: ''.join(rp([('M',a*math.cos(t),a*math.sin(t)),('Q',(a+b)/2*math.cos(t)-w*math.sin(t),(a+b)/2*math.sin(t)+w*math.cos(t),b*math.cos(t),b*math.sin(t)),('Q',(a+b)/2*math.cos(t)+w*math.sin(t),(a+b)/2*math.sin(t)-w*math.cos(t),a*math.cos(t),a*math.sin(t)),'Z']) for t in [math.tau*k/n+o for k in range(n)])
    s.defs.append(f'<g id="nwa{i}"><path d="{r(15,5,49,9,.2)}" fill="{c2}"/><path d="{r(15,5,46,8.5,0)}" fill="{c1}"/><circle r="13.5" fill="#f08a2c"/><circle cx="-1.5" cy="-1.5" r="10.5" fill="#ffd23f"/></g>')
aster(1,'#a06bff','#6d3be0'); aster(2,'#e07cf5','#b045d6'); aster(3,'#d8c2ff','#9f7cf0')
def asters(x,y,w,h,n,z,seed,leafc=('#1f9a8c','#2fbf95','#147a80')):
    """a clump of wild asters rooted along x-w/2..x+w/2 at height y"""
    q=random.Random(seed); F=[]
    for i in range(n):
        t=(i+.5)/n; bx_=x+(t-.5)*w*.55+q.uniform(-5,5); tx=x+(t-.5)*w*1.15+q.uniform(-z*.3,z*.3)-h*.06; ty=y-h*(.45+.55*math.sin(math.pi*(.12+.76*t)))*q.uniform(.72,1.06); m=((bx_+tx)/2+(tx-x)*.10,(y+ty)/2-h*.10); F.append((tx,ty))
        P(f'M{f1(bx_)} {f1(y)}Q{f1(m[0])} {f1(m[1])} {f1(tx)} {f1(ty)}',stroke=leafc[i%3],sw=max(3,z*.085))
        for k in range(3): g=.22+.2*k+q.uniform(-.05,.05); px,py=(1-g)**2*bx_+2*g*(1-g)*m[0]+g*g*tx,(1-g)**2*y+2*g*(1-g)*m[1]+g*g*ty; P(dab(px,py,z*q.uniform(.55,.85),q.choice([-2.5,-2.2,-.9,-.6])),leafc[(i+k)%3])
    for i,(a,b) in enumerate(sorted(F,key=lambda v:v[1])): s.raw(f'<use href="#nwa{q.choice((1,1,1,2,2,3))}" transform="translate({f1(a)} {f1(b)}) rotate({q.randint(0,40)}) scale({z*q.uniform(.82,1.08)/98:.3f} {z*q.uniform(.76,.98)/98:.3f})"/>')
def reeds(x,y,h,n,seed):
    q=random.Random(seed)
    for i in range(n):
        a=(i-(n-1)/2)*.13+q.uniform(-.06,.06)-.10; L=h*q.uniform(.7,1.05); tx,ty=x+(i-n/2)*4+math.sin(a)*L,y-math.cos(a)*L; P(ln([(x+(i-n/2)*4-2.4,y),(tx,ty),(x+(i-n/2)*4+2.4,y)]),('#1f9a8c','#2fbf95','#0f7a80')[i%3])
        if i%3==1: s.line(tx-a*8,ty+16,tx,ty-6,'#8c4a3a',7)
# small people by the hall, on the path, geese on the water and on the grass
person(1262,1612,32,SKIN[1],'#ff5c8a','#3b3590','#5a2440',None,1); person(1204,1614,34,SKIN[3],'#ffc93c','#24145c','#1d1238','#19c9b5',1,True); person(1440,1613,32,SKIN[2],'#4aa8ff','#24145c','#2a1430',None,-1)
for x,y,k,f in ((1420,1650,.15,True),(1468,1662,.17,True),(1286,1644,.14,False)): lenses([(x,y,62,3)],'#ffffff',.8); goose(x,y+14,k,'up',f,legs=False); lenses([(x-4,y+3,50,4)],'#8a7bf4')
reeds(1052,1712,70,7,3); reeds(1616,1708,84,8,4); reeds(1008,1700,50,5,6)
cyclist(1360,1750,88,SKIN[4],'#19c9b5','#ff5c8a','#ffc93c',True); person(1522,1750,82,SKIN[0],'#ff8f4a','#3b3590','#2a1430','#ffc93c',1,True); person(1564,1752,86,SKIN[1],'#a06bff','#24145c','#c9702a',None,-1,True,True); dog(1474,1753,.82,'#e0a05c')
goose(1096,1800,.36,'graze',True); goose(1222,1808,.42,'sky',True)
asters(1530,1834,104,80,8,35,5); asters(1650,1838,140,112,12,41,8); asters(1012,1828,64,56,5,28,11)
q=random.Random(9); SHORE=[]; Z=96
K=['#ff5c8a','#ffc93c','#19c9b5','#8a5cf0','#ff8f4a','#4aa8ff','#e8469a',None,None]
last=None
while Z>19:                                                                # the shore that runs away to the south
    d=.055*Z*q.uniform(.8,1.25); k=q.choice([v for v in K if v!=last]); last=k; k2=q.choice([v for v in K if v!=k])
    SHORE+= [(Z+.2,-6.2+q.uniform(-.3,.3),1.1,d*.52,-.1,1.0+q.uniform(-.15,.2),k2),(Z,-4.4+q.uniform(-.2,.2),1.05,d*.5,.9,2.05+q.uniform(-.12,.22),k)]; Z-=d*1.04
q2=random.Random(17); ZS=(112,96,82,71,62,54,47.5,42,37.5,33.5,30.2,27.4,25,23,21.2,19.6,18.2,17)
for o,col in ((.42,'#8fe3f2'),(0,'#ffffff')):                               # foam where the long shore meets the lake
    P(sm([pj(-7.62-o-q2.uniform(0,.30)-(.34 if i%2 else 0),0,z) for i,z in enumerate(ZS)]+[pj(-5.6,0,17),pj(-5.6,0,40),pj(-5.6,0,112)],True,.13),col)
for i,(z,x,a,b,y0,y1,k) in enumerate(SHORE): block(x,z,a,b,y0,y1,q.uniform(-.10,.10),k,seed=i,ch=.2,inland=x>-5.2)
for a in ((-6.0,17.4,1.35,1.2,-.1,1.05,.2,'#ff8f4a',p_dots,40),(-4.2,17.0,1.3,1.2,.9,2.1,.1,None,None,41),(-5.9,14.9,1.25,1.05,-.1,1.0,-.22,None,None,42)): block(*a[:9],seed=a[9])
P(ln([pj(-4.6,1.0,15.2),pj(-2.6,1.8,15.5),pj(9.6,1.8,15.5),pj(9.6,-.2,12.3),pj(-5.6,-.2,12.3)]),'#33207f')
TK={50:lambda f,c:p_stripes(f,c,('#c3a8fb',)),60:lambda f,c:p_dots(f,c,'#9d8bdc'),61:p_hands,62:lambda f,c:p_tiny(f,c,'#8fded6'),64:lambda f,c:p_dots(f,c,'#ffd6e6'),54:lambda f,c:p_dots(f,c,'#8ce8dc')}      # what the tops show
# top row, left to right
for a in ((-3.95,14.55,1.10,1.0,.9,2.12,-.10,'#8a5cf0',p_stripes,50),(-.63,14.75,2.03,1.12,.9,2.0,.02,'#ffc93c',p_daisies,51),(2.80,14.7,1.22,1.05,.9,1.95,-.05,'#5fc4ff',p_whale,52),(5.45,14.6,1.34,1.05,.9,2.1,.04,'#fff3e0',p_halfheart,53),(8.2,14.6,1.25,1.0,.9,1.95,-.03,'#19c9b5',p_zig,54)): block(*a[:9],seed=a[9],tpic=TK.get(a[9]))
# bottom row
for a in ((-5.12,13.1,1.30,.95,-.15,.98,-.07,'#4b2fb8',p_rainbow,60),(-2.02,13.0,1.60,.92,-.15,1.02,.03,'#ff6f61',p_sun,61),(1.20,13.05,1.44,.92,-.15,.95,-.02,'#12b5a6',p_hearts,62),(4.10,12.95,1.32,.95,-.15,1.05,.04,None,None,63),(6.86,13.0,1.36,.9,-.15,.98,-.05,'#ff9fc4',p_berries,64)): block(*a[:9],seed=a[9],tpic=TK.get(a[9]))
# ================================================================ the kite, its tail and its line
CX,CY,CZ,CR = 846,1590,290,9                                              # Chip: body centre, size, lean
ck=CZ/200; ca,sa=math.cos(math.radians(CR)),math.sin(math.radians(CR))
def cp_(x,y): return CX+(x*ca-y*sa)*ck,CY+(x*sa+y*ca)*ck                    # a point on Chip's body, seen on the page
RX,RY=588,1516                                                             # the reel
def kp(x,y): a=math.radians(KA); return KX+(x*math.cos(a)-y*math.sin(a))*KK,KY+(x*math.sin(a)+y*math.cos(a))*KK
def bow(x,y,z,a,c):
    with s.at(x,y,z/20,a):
        s.path('M0 0C-8 -13 -24 -15 -27 -9C-22 -3 -22 3 -27 9C-24 15 -8 13 0 0Z',c); s.path('M0 0C8 -13 24 -15 27 -9C22 -3 22 3 27 9C24 15 8 13 0 0Z',darken(c,.2)); s.path('M-24 -8Q-14 -9 -6 -3',stroke=lighten(c,.55),sw=3); s.rect(-4.5,-6,9,12,darken(c,.34),r=4)
def kite():
    T=[kp(0,196),(536,1246),(524,1286),(474,1312),(414,1306),(366,1276),(322,1250),(284,1246)]
    Q=spline(T,8); P(sm(Q[::4],False),stroke='#4a2a9a',sw=9); P(sm(Q[::4],False),stroke='#fff3e0',sw=5)
    L=[0]
    for a,b in zip(Q,Q[1:]): L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    n_=5; B=('#19c9b5','#ffc93c','#4aa8ff','#ff8f4a','#ff5c8a')
    for i,c in enumerate(B):                                               # bows, evenly spaced from the kite to the tip of the tail
        d=46+(L[-1]-52)*i/(n_-1); j=min(range(len(L)),key=lambda n: abs(L[n]-d)); a,b=Q[max(0,j-1)],Q[min(len(Q)-1,j+1)]; bow(*Q[j],24-i*.6,math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))+90,c)
    a,b=kp(-128,-44)                                                       # ribbons on the wing tip stream down the wind
    for i,c in enumerate(('#19c9b5','#ffc93c','#fff3e0')): P(f'M{f1(a)} {f1(b)}q{-20-i*3} {2+i*13} {-46-i*2} {-2+i*17}t{-44+i*5} {8+i*13}',stroke=c,sw=9)
    with s.at(KX,KY,KK,KA):
        X,Y=0,-44; E=[(0,-168),(130,-44),(0,196),(-130,-44)]
        def side(z,right,c):
            p=[(X+(a-X)*z,Y+(b-Y)*z) for a,b in E]; g=lambda a,b: ((a[0]+b[0])/2*.93+X*.07,(a[1]+b[1])/2*.93+Y*.07); o=p[1] if right else p[3]; m1,m2=g(p[0],o),g(o,p[2]); s.path(f'M{f1(p[0][0])} {f1(p[0][1])}Q{f1(m1[0])} {f1(m1[1])} {f1(o[0])} {f1(o[1])}Q{f1(m2[0])} {f1(m2[1])} {f1(p[2][0])} {f1(p[2][1])}Z',c)
        side(1.05,False,'#fff6ea'); side(1.05,True,'#e6cfe0')
        for z,a,b in ((.98,'#ff5c8a','#d83c7a'),(.76,'#fff3e0','#e8cfd8'),(.56,'#19c9b5','#0f9a98'),(.36,'#ffc93c','#ee9a2c'),(.17,'#ff5c8a','#d83c7a')): side(z,False,a); side(z,True,b)
        P('M0 -172V200',stroke='#4a2a9a',sw=5); P('M-134 -44Q0 -66 134 -44',stroke='#4a2a9a',sw=5); s.circle(0,-55,7,'#4a2a9a')
kite()
bx,by=kp(0,-54); lx,ly=(bx+RX)/2-26,(by+RY)/2+30                           # bridle point; the line sags a little
P(f'M{f1(bx)} {f1(by)}Q{f1(lx)} {f1(ly)} {RX} {RY}',stroke='#4a2a9a',sw=8.5); P(f'M{f1(bx)} {f1(by)}Q{f1(lx)} {f1(ly)} {RX} {RY}',stroke='#fffaf0',sw=4)
# ================================================================ Chip in a flying cap, leaning back against the pull of the wind
PK='#ff5c8a'; PA=darken(PK,.12); BR0,BR1,BR2='#b5683f','#8c4a3a','#6a3340'
def shoe(x,y,z,a=0,flip=False):
    """a teal high-top, toe to the left; x,y = middle of the sole"""
    with s.at(x,y,z/100,a,flip):
        s.path('M-52 -8C-56 -26 -40 -36 -20 -40L4 -58V-78H46V-40C50 -28 52 -18 50 -8Z','#19c9b5'); s.path('M46 -78V-40C50 -28 52 -18 50 -8H18C30 -26 30 -52 28 -78Z','#0f9a98'); s.path('M-52 -8C-56 -26 -44 -34 -30 -36C-18 -30 -16 -18 -18 -8Z','#fffaf0')
        s.path('M-14 -38L0 -26M-4 -46L10 -34M5 -56L18 -44',stroke='#fffaf0',sw=6); s.rect(2,-84,48,11,'#fffaf0',r=5); s.rect(-56,-11,110,13,'#fffaf0',r=6); s.rect(-56,-3,110,5,'#cbb9e4',r=2.5)
def cap():
    """leather flying cap with goggles, in Chip's own units"""
    # flaps: the left one streams out, the right one hangs
    s.path('M-94 -104C-124 -124 -150 -126 -176 -112C-186 -96 -178 -78 -160 -72C-138 -70 -118 -66 -98 -62Z',BR1); s.path('M-98 -98C-124 -114 -148 -116 -168 -104C-172 -94 -166 -86 -156 -82C-136 -80 -116 -76 -98 -72Z','#ffe9cf')
    s.path('M-168 -98C-188 -112 -202 -90 -224 -104',stroke=BR2,sw=8); s.rect(-210,-106,17,15,'#ffc93c',r=3); s.rect(-205,-101.5,7,6,BR2)
    s.path('M92 -100C116 -98 130 -76 130 -44C130 -18 120 -4 108 -6C96 -12 94 -40 90 -66Z',BR1); s.path('M94 -84C108 -80 119 -66 119 -44C119 -26 114 -16 109 -17C102 -24 101 -48 94 -66Z','#ffe9cf')
    s.path('M-106 -78C-116 -148 -58 -176 0 -176C58 -176 116 -148 106 -78Q0 -108 -106 -78Z',BR0); s.path('M34 -173C78 -164 114 -138 106 -78Q92 -84 74 -88C84 -120 70 -154 34 -173Z',BR1); s.path('M-92 -120C-84 -146 -56 -160 -30 -164',stroke='#dd9566',sw=8)
    s.path('M2 -175Q-4 -160 0 -146',stroke=BR1,sw=5)
    s.path('M-108 -74Q0 -106 108 -74L104 -90Q0 -122 -104 -90Z','#ffe9cf'); s.path('M-102 -84q9 -9 18 -4q8 -9 18 -5q9 -8 18 -4q9 -8 18 -3q9 -7 18 -3q9 -6 18 0q9 -5 18 2q9 -4 18 4q8 -3 16 6',stroke='#ffffff',sw=6)
    s.path('M-108 -122Q0 -158 108 -122L107 -106Q0 -142 -107 -106Z',BR2)
    for x in (-37,37): s.circle(x+3,-129,32,BR2); s.circle(x,-132,31,'#ffc93c'); s.path(f'M{x+10} -161A31 31 0 0 1 {x-8} -102A36 36 0 0 0 {x+10} -161Z','#e8982a'); s.circle(x,-132,22,s.grad('#d9fff7','#46d3d6','#2f7fd0',angle=60)); s.path(f'M{x-13} -137a14 14 0 0 1 10 -9',stroke='#ffffff',sw=6)
    s.rect(-9,-137,18,10,'#e8982a',r=4)
def reel(x,y,a):
    """wooden kite winder seen from the side"""
    with s.at(x,y,1,a):
        s.rect(-9,-52,18,150,'#b5683f',r=8); s.rect(1,-52,8,150,'#8c4a3a',r=4); s.rect(-30,-25,60,50,'#fff3e0',r=8); P(''.join(f'M-29 {-19+i*8}L29 {-22+i*8}' for i in range(6)),stroke='#d9bfd6',sw=3.4); s.rect(10,-25,20,50,'#d9bfd6',r=6,opacity=.55)
        for v in (-34,24): s.rect(-40,v,80,11,'#ffc93c',r=5); s.rect(12,v,28,11,'#e8982a',r=5)
s.ellipse(CX-8,1846,120,14,'#c98a22',opacity=.7); s.ellipse(732,1839,62,8,'#b8781e',opacity=.75); s.ellipse(926,1849,62,8,'#b8781e',opacity=.75)
hl,hr=cp_(-40,92),cp_(40,92); fl,fr=(736,1836),(928,1846)
for (a,b),(c,d),(m,n) in ((hr,(fr[0]+27,fr[1]-66),(954,1736)),(hl,(fl[0]+21,fl[1]-66),(756,1716))): P(f'M{f1(a)} {f1(b)}Q{m} {n} {f1(c)} {f1(d)}',stroke=PA,sw=25)
shoe(*fr,106,2); shoe(*fl,106,-3)
lh=(604,1580); rh=cp_(100,-116)                                             # one glove on the reel, one on the cap
a,b=cp_(98,24); s.arm(a,b,a+118,b-46,rh[0]+4,rh[1]+4,CZ,PK)
i0=len(s.out); s.chip(CX,CY,CZ,arms=False,mood='joy',look=(-6,-6),color=PK,rotate=CR,shadow=False)
assert 'M-38 96' in s.out[i0+1]; del s.out[i0+1:i0+7]                        # Chip's own legs give way to the ones above
with s.at(CX,CY,ck,CR): cap()
s.glove(*rh,CZ)
a,b=cp_(-94,26); s.arm(a,b,652,1672,lh[0],lh[1],CZ,PK); reel(RX,RY,14); s.glove(*lh,CZ)
def goose_up(X,Y,k):
    """stretching up on its toes, bill open, wings thrown back; faces right"""
    with s.at(X,Y,k):
        s.ellipse(8,2,74,10,NIGHT,opacity=.3)
        wing((62,-184),(48,-256),(52,-334),-88,-142,190,150,(-20,-190),('#3f2a52','#573c66','#6d4f78','#856488','#a98aa4'))
        for a,b,c in ((26,-108,34),(-14,-106,-22)): P(f'M{a} {b}L{c} -6',stroke=INK,sw=11); P(f'M{c+2} -10L{c+34} 2Q{c+20} 6 {c+12} 1Q{c+6} 8 {c-2} 2L{c-14} 3Z',INK)
        P(sm([(-118,-168),(-184,-172),(-206,-158),(-186,-142),(-124,-136)]),INK); P(sm([(-84,-176),(-138,-176),(-160,-158),(-140,-138),(-96,-124),(-60,-130)]),'#ffffff')
        P(sm([(96,-160),(84,-200),(40,-212),(-14,-204),(-70,-188),(-116,-172),(-130,-156),(-108,-132),(-58,-108),(0,-96),(52,-104),(84,-126)]),'#c39a9f'); P(sm([(96,-160),(90,-192),(62,-206),(50,-166),(24,-126),(-22,-104),(0,-96),(52,-104),(84,-126)]),'#fbe9df')
        P(sm([(-108,-132),(-58,-108),(0,-96),(40,-101),(-8,-116),(-66,-128),(-120,-150)]),'#8d6580')
        for a,b in ((26,-140),(-6,-128),(-40,-126),(4,-162),(-30,-154),(-66,-144),(-94,-152)): P(f'M{a+12} {b-5}q-11 11 -24 1',stroke='#ecd0c8',sw=4)
        N=[(62,-166),(102,-232),(92,-306),(114,-372)]; P(sm(taper(N,[66,46,34,34],7)),INK); P(sm(spline([(84,-186),(80,-236),(76,-300),(94,-350)],4)[::2],False),stroke='#54458a',sw=6)
        with s.at(120,-384,1,-30,True):
            P('M-26 -8L-88 -16Q-60 -28 -22 -26Z','#3d2f6b'); P('M-24 6L-78 18Q-50 24 -16 20Z','#3d2f6b'); P('M-26 -8L-62 -11L-54 14L-22 8Z','#ff6f91')
            P(sm([(-34,-8),(-26,-26),(-2,-33),(22,-22),(28,4),(14,24),(-8,24),(-28,12)]),INK); P(sm([(-8,-2),(6,-13),(18,-2),(16,20),(2,27),(-7,15)]),'#fff6ee'); s.circle(-12,-15,5.8,'#ffffff'); s.circle(-13.5,-16,3.4,NIGHT)
        P('M212 -452q18 -8 20 -26M236 -426q20 0 32 -12M238 -398q18 6 32 2',stroke='#fffaf0',sw=8.5)
        wing((30,-190),(-14,-254),(-34,-332),-116,-176,196,150,(-104,-172),('#4f3560','#7a5676','#a37d8e','#cba6a8','#f3dcd2'))
goose_up(262,1910,.66)
# ================================================================ a student paints a heart on the next block
def pot(x,y,k,c,brush=None):
    with s.at(x,y,k):
        s.ellipse(6,1,38,8,NIGHT,opacity=.28)
        if brush: s.path('M10 -44L30 -92',stroke='#b5683f',sw=7); s.path('M26 -84L34 -104',stroke='#dfe3ff',sw=9)
        s.path('M-28 -48V-6Q0 8 28 -6V-48Z','#dfe3ff'); s.path('M10 -48V1Q22 -1 28 -6V-48Z','#a9aef0'); s.ellipse(0,-48,28,8.5,'#f7f8ff'); s.ellipse(0,-47,23,6.4,c); s.path('M-22 -46Q-24 -20 -16 -18Q-9 -18 -9 -34Q-7 -40 -3 -36Q0 -8 6 -8Q12 -10 11 -38Q16 -42 18 -44Q0 -36 -22 -46Z',c)
def painter(x,y,k):
    sk,sd,hr,sw_,sd_='#a8683f','#8a4f36','#2a1430','#ffc93c','#e8982a'
    with s.at(x,y,k):
        s.ellipse(-6,2,98,11,NIGHT,opacity=.26)
        s.path('M-70 -26C-86 -20 -96 -4 -92 3H-58V-22Z','#ff5c8a'); s.path('M-93 1H-56V7H-90Z','#fffaf0'); s.path('M-64 -26H40Q60 -24 58 -8Q56 2 40 2H-58Z','#2f46b8'); s.path('M-40 -52C-10 -64 40 -48 58 -26Q66 -10 48 -8C20 -12 -10 -14 -44 -20Z','#4866e6'); s.path('M-20 -20Q20 -20 50 -10',stroke='#2f46b8',sw=4)
        # hair in the wind, body, collar, head in profile
        s.path(sm([(-4,-184),(-34,-196),(-66,-186),(-96,-200),(-126,-190),(-104,-180),(-88,-168),(-62,-164),(-40,-166),(-12,-160)]),hr); s.path('M-24 -186Q-58 -178 -92 -186',stroke='#5b3a6e',sw=4)
        s.path('M-46 -30C-60 -70 -50 -116 -22 -136C-6 -144 18 -140 26 -126C34 -104 30 -70 22 -36Q-10 -22 -46 -30Z',sw_); s.path('M26 -126C34 -104 30 -70 22 -36Q8 -30 -8 -28C8 -56 10 -100 2 -140C12 -140 22 -134 26 -126Z',sd_); s.path('M-46 -45Q-12 -33 21 -48M-50 -67Q-14 -55 25 -70M-49 -89Q-14 -77 27 -92',stroke='#fff3e0',sw=6,cap='butt')
        s.rect(-6,-154,20,24,sd,r=6); s.path('M-14 -138Q4 -128 22 -138',stroke='#fff3e0',sw=8)
        s.path(sm([(-24,-176),(-16,-202),(8,-210),(30,-200),(36,-184),(43,-174),(37,-168),(35,-156),(24,-147),(4,-146),(-14,-154)]),sk); s.path('M-24 -176C-24 -152 -8 -146 6 -147C-4 -158 -8 -172 -6 -186Z',hr); s.ellipse(-3,-171,6,8,sk)
        s.circle(24,-180,3.6,NIGHT); s.path('M20 -160q8 5 13 -1',stroke='#5b2440',sw=3.6); s.ellipse(15,-167,5.5,4,'#ff8f8f',opacity=.7)
        s.path('M-29 -182C-30 -222 34 -224 36 -190Q4 -200 -29 -182Z','#19c9b5'); s.path('M14 -212C30 -208 36 -200 36 -190Q26 -194 16 -195Q20 -204 14 -212Z','#0f9a98'); s.path('M-31 -180Q4 -200 38 -188L37 -198Q4 -212 -31 -194Z','#8ff0dc')
        # the painting arm
        s.path('M4 -122Q36 -92 74 -112',stroke='#c97d1f',sw=27); s.path('M4 -124Q36 -94 72 -113',stroke=sw_,sw=22); s.path('M76 -116L94 -124',stroke=sk,sw=15); s.path('M84 -100L116 -146',stroke='#b5683f',sw=7); s.path('M112 -140L122 -154',stroke='#dfe3ff',sw=10); s.path('M118 -150Q132 -158 134 -174Q118 -168 113 -156Z','#ff5c8a'); s.circle(97,-123,9.5,sk)
pot(1382,2008,.74,'#19c9b5'); painter(1262,2030,1.02); pot(1343,2040,.84,'#ff5c8a')

# ================================================================ surf: waves wash around the feet of the lowest blocks
def finger(x,y,h,w,b):
    """one jet of a splash: wide foot, thin neck, round drop at the tip; b = lean"""
    g=lambda a,t: (x+a*w+b*t*t,y-h*t); return sm([g(-1.3,0),g(-.62,.34),g(-.34,.66),g(-.62,.86),g(-.34,1.02),g(.12,1.06),g(.55,.96),g(.52,.80),g(.30,.62),g(.58,.32),g(1.3,0)],True,.17,0)
def splash(x,y,h,seed,lean=0):
    q=random.Random(seed); A=[(-.66,.50,-.34),(-.38,.80,-.20),(-.06,1.0,-.03),(.27,.72,.14),(.56,.50,.32)]
    for col,k,o in (('#7fd4f0',1.08,h*.05),('#ffffff',.94,0)): P(''.join(finger(x+a*h+o,y,h*b*k,h*.115,(c+lean)*h) for a,b,c in A)+f'',col)
    for a,b,c in A+[(-.20,1.28,-.12),(.12,1.12,.06)]: s.circle(x+a*h+(c+lean)*h*1.5+q.uniform(-4,4),y-h*b*q.uniform(1.18,1.36),h*q.uniform(.035,.062),'#ffffff')
def wash(y,amp,wl,ph,bumps,col,foam,th):
    f=lambda x: y+amp*math.sin(x/wl+ph)+amp*.5*math.sin(x/(wl*.37)+ph*2)-sum(h*math.exp(-((x-b)/w)**2) for b,h,w in bumps)
    X=range(-30,1741,30); T=[(x,f(x)) for x in X]; P(sm(T,False,.1667,0)+'V2212H-30Z',foam); P(sm([(x,b+th*(1+.55*math.sin(x/47+ph*3)+.35*math.sin(x/19))) for x,b in T],False,.1667,0)+'V2212H-30Z',col)
GAP=((104,30,34),(426,24,26),(812,22,24),(1160,24,24),(1478,16,22))
splash(96,2156,120,3,-.08); splash(426,2160,76,4); splash(812,2160,62,5,.05); splash(1160,2162,72,6)
wash(2160,4,64,.6,GAP,'#36b2da','#ffffff',9); wash(2182,4,88,2.4,((250,7,70),(640,8,80),(1010,7,70),(1330,8,80)),'#2a63c6','#d9f6ff',5)
q=random.Random(31); lenses([(q.uniform(0,1700),q.uniform(2168,2178),q.uniform(40,100),2.2) for _ in range(20)],'#a8ecf6',.9)

# ================================================================ leaves on the wind, from the campus trees out over the lake
def windleaf(x,y,z,a,c):
    with s.at(x,y,z/40,a): s.path('M-20 0Q-8 -15 20 0Q-8 15 -20 0Z',c); s.path('M-20 0Q-8 15 20 0Z',darken(c,.2)); s.path('M-27 1L12 0',stroke=lighten(c,.5),sw=2.6)
q=random.Random(12)
for x,y,z,c in ((1146,1706,22,'#ff8f4a'),(1064,1846,26,'#e8469a'),(548,1704,24,'#ffc93c'),(470,1636,22,'#ff5c8a'),(408,1746,24,'#ff8f4a'),(520,1792,28,'#e8469a'),(676,1748,24,'#ff8f4a'),(1622,1868,28,'#ff5c8a'),(862,1996,26,'#ffc93c'),(1100,1996,26,'#ff8f4a'),(300,2008,28,'#ff8f4a'),(1580,2010,28,'#8a5cf0'),(1440,1812,24,'#ff5c8a')): windleaf(x,y,z,q.uniform(-35,35),c)
s.save('/home/user/sky-book/art/open-northwestern.svg')
