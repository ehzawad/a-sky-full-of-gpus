import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import numpy as np
s=Scene('wyoming-koger-1','desert',title='Untangling three zebra tracks from a drone video',
  desc='A field camp on a sunny savanna. On a video screen that hangs from an acacia tree, three colored lines form a tangle. The same three lines leave the screen as ribbons and run as clear, separate paths across a big table model of hills and green bushes. A small zebra stands at the end of each path; Chip, in an explorer hat, sets down the last one. A drone hovers above with its camera pointing down, and overlapping photos of the land lie in front of the model.')
c=s.c; INK=c.ink; cos,sin,rad,pi=math.cos,math.sin,math.radians,math.pi
YEL,WHT,TUR='#ffd72e','#fffaf0','#35e0d2'                     # the three tracks
COLS=[YEL,WHT,TUR]; EDGE='#7a2c33'

# ================================================================== helpers
def smooth(P,closed=False,k=1/6):
    n=len(P); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        a=P[(i-1)%n] if closed or i>0 else P[0]; p=P[i]; q=P[(i+1)%n]; b=P[(i+2)%n] if closed or i+2<n else P[-1]
        d+=f'C{f1(p[0]+(q[0]-a[0])*k)} {f1(p[1]+(q[1]-a[1])*k)} {f1(q[0]-(b[0]-p[0])*k)} {f1(q[1]-(b[1]-p[1])*k)} {f1(q[0])} {f1(q[1])}'
    return d+('Z' if closed else '')
def fadeR(col,o0,mid=.5):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def fadeL(col,o0,o1,x1=0,y1=0,x2=0,y2=1):
    i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def spline(P,n=200):
    """points at even steps along a smooth curve through P"""
    P=[np.array(p,float) for p in P]; Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; out=[]
    for i in range(1,len(Q)-2):
        for k in range(40):
            t=k/40; a,b,c_,d=Q[i-1],Q[i],Q[i+1],Q[i+2]; out.append(.5*((2*b)+(-a+c_)*t+(2*a-5*b+4*c_-d)*t*t+(-a+3*b-3*c_+d)*t**3))
    out.append(P[-1]); out=np.array(out); L=np.concatenate([[0],np.cumsum(np.hypot(*(out[1:]-out[:-1]).T))]); u=np.linspace(0,L[-1],n)
    return np.stack([np.interp(u,L,out[:,0]),np.interp(u,L,out[:,1])],1)

# ================================================================== the camera that looks at the table
PH=rad(38); RR=11.; SC=100.; CX,CY=930,612
def pr(x,y,z=0):
    k=SC*RR/(RR+y*cos(PH)-z*sin(PH)); return (CX+x*k,CY-(y*sin(PH)+z*cos(PH))*k)
def ks(y,z=0): return RR/(RR+y*cos(PH)-z*sin(PH))             # size factor at depth y

# ================================================================== sky, sun, far land
HOR=352
s.rect(-2,-2,1604,HOR+40,s.grad('#1f6fcf','#3f93e0','#8fd0f0','#ffe2b0','#ffc98a'))
SX,SY=628,268
s.rays(SX,SY,'#fff6d8',n=20,r=1300,opacity=.13)
s.circle(SX,SY,300,fadeR('#fff0c0',.85)); s.circle(SX,SY,104,'#ffe9a6',opacity=.6); s.circle(SX,SY,72,'#fff7d6')
def stratus(x,y,w,col,col2,k=1.0):
    h=16*k
    for dx,dy,ww,q in ((-.02,1.0,1.0,col2),(.06,0,.74,col),(-.12,-1.0,.44,col),(.22,2.0,.5,col2)): s.rect(x+dx*w-ww*w/2,y+dy*h*.92,ww*w,h,q,r=h/2)
stratus(1560,70,200,'#ffffff','#cfe7fa',1.1); stratus(1010,268,150,'#fff3de','#ffe0b8',.75)
def ridge(P,col): s.poly(P+[(1610,HOR+30),(-10,HOR+30)],col)
ridge([(-10,300),(60,276),(150,270),(200,292),(330,300),(420,262),(520,258),(560,290),(660,300),(760,296),(830,250),(850,240),(985,236),(1020,262),(1060,296),(1180,300),(1260,268),(1300,248),(1440,244),(1480,270),(1610,290)],'#b69ac4')
s.poly([(985,236),(1020,262),(1060,296),(1075,340),(960,340),(950,270)],'#9c83b5'); s.poly([(1440,244),(1480,270),(1610,290),(1610,340),(1450,340),(1420,280)],'#9c83b5')
ridge([(-10,330),(120,318),(300,330),(480,322),(600,334),(720,330),(900,312),(1010,318),(1120,332),(1300,322),(1430,308),(1610,322)],'#e59a7c')
s.rect(-2,HOR-6,1604,660,s.grad('#ffdc8a','#ffc35a','#f8a94c','#ee8f3e')); s.path(f'M-2 {HOR-4}H1602',stroke='#fff0bd',sw=6)
def acacia(x,y,h,col='#1b8f7f',dk='#12685f',tr='#6b3a35',flip=False):
    """an umbrella thorn tree; x,y = foot"""
    with s.at(x,y,h/100,flip=flip):
        s.path('M-5 0C-3 -20 -6 -34 -2 -44C-14 -56 -26 -62 -34 -70M-2 -44C4 -58 20 -64 34 -72M-3 -40C2 -60 0 -66 2 -76',stroke=tr,sw=6)
        s.path('M-66 -72C-64 -84 -40 -88 -30 -92C-14 -102 20 -102 34 -92C52 -90 68 -82 66 -72C40 -66 -40 -66 -66 -72Z',col)
        s.path('M-66 -72C-40 -80 40 -80 66 -72C40 -64 -40 -64 -66 -72Z',dk); s.path('M-44 -87C-30 -96 0 -101 18 -98',stroke=lighten(col,.35),sw=4)
for x,y,h,f in ((548,366,86,0),(1062,364,98,1),(1548,372,130,0)): acacia(x,y,h,mix('#1b8f7f','#e59a7c',.12),flip=bool(f))
R=random.Random(3)
for k in range(46):                                        # grass on the plain
    x=R.uniform(490,1600); y=HOR+14+(k/46)**1.3*110; h=6+ (y-HOR)*.09
    s.path(f'M{f1(x)} {f1(y)}q-2 {f1(-h*.6)} -5 {f1(-h)}M{f1(x+3)} {f1(y)}q1 {f1(-h*.7)} 3 {f1(-h*1.2)}M{f1(x+6)} {f1(y)}q2 {f1(-h*.5)} 6 {f1(-h*.9)}',stroke='#d97f3a',sw=3)
# ================================================================== the zebra
INKZ='#2b1633'; WH='#fff8ec'; SH='#dcc5cf'
def zebra_def(i):
    """a Grevy's zebra walking to the right; hooves on y=0, about 230 wide and 225 high"""
    D=[]
    body='M-82 -100C-84 -122 -66 -133 -42 -131C-18 -129 4 -121 24 -125C38 -128 44 -138 50 -150C58 -168 68 -186 84 -194C94 -199 104 -196 109 -188C118 -176 130 -164 138 -152C144 -143 142 -133 133 -130C125 -127 116 -131 109 -135C103 -138 98 -139 94 -138C91 -124 86 -112 82 -98C79 -82 68 -70 52 -64C22 -55 -18 -57 -46 -63C-68 -68 -81 -80 -82 -100Z'
    cpb=s.clip(f'<path d="{body}"/>')
    farF='M44 -84C62 -84 76 -78 78 -66C80 -54 88 -46 92 -36C94 -30 90 -24 86 -16L82 -6L70 -10L76 -26C74 -36 66 -44 58 -52C48 -62 42 -72 44 -84Z'
    farH='M-60 -86C-46 -86 -32 -76 -30 -62C-28 -52 -34 -44 -36 -36L-30 -8H-43L-50 -34C-52 -44 -58 -52 -62 -62Z'
    D.append(f'<path d="{farH}" fill="{SH}"/><path d="{farF}" fill="{SH}"/>'); cf=s.clip(f'<path d="{farH}"/><path d="{farF}"/>')
    D.append(f'<g clip-path="{cf}" stroke="#574060" stroke-width="6.5" fill="none"><path d="M-70 -56L-24 -62M-66 -44L-24 -48M-60 -32L-24 -36M-56 -20L-20 -24M52 -58L84 -70M60 -46L90 -56M66 -34L98 -42M68 -22L98 -28"/></g>')
    D.append('<path d="M-44 -10H-29L-27 0H-46Z" fill="#4a3350"/><path d="M69 -11L83 -6L81 3L64 -2Z" fill="#4a3350"/>')
    D.append(f'<path d="M-78 -112C-96 -110 -102 -92 -100 -70" fill="none" stroke="{WH}" stroke-width="8" stroke-linecap="round"/><path d="M-86 -110l-4 8M-95 -100l-7 5M-98 -88l-8 1" stroke="{INKZ}" stroke-width="4" fill="none"/><path d="M-100 -74C-110 -60 -108 -44 -98 -34C-92 -46 -90 -62 -96 -74Z" fill="{INKZ}"/>')
    mane='M40 -130C44 -152 56 -182 74 -198C82 -205 94 -208 100 -200L104 -190C80 -196 62 -164 50 -138Z'; cm=s.clip(f'<path d="{mane}"/>')
    D.append(f'<path d="{mane}" fill="{INKZ}"/><g clip-path="{cm}" stroke="{WH}" stroke-width="5"><path d="M34 -148L58 -140M40 -164L66 -154M50 -180L74 -168M62 -196L84 -180M80 -208L94 -188"/></g>')
    D.append(f'<path d="{body}" fill="{WH}"/>'); st=[]
    def band(pts,w0,w1,wm=None):
        (x0,y0),(x1,y1),(x2,y2)=pts; wm=wm or max(w0,w1)*1.15; L=[];Q=[]
        for k in range(8):
            t=k/7; x=(1-t)**2*x0+2*t*(1-t)*x1+t*t*x2; y=(1-t)**2*y0+2*t*(1-t)*y1+t*t*y2; dx=2*(1-t)*(x1-x0)+2*t*(x2-x1); dy=2*(1-t)*(y1-y0)+2*t*(y2-y1); d=math.hypot(dx,dy) or 1
            w=(w0*(1-t)**2+2*t*(1-t)*wm+w1*t*t)/2; L.append((x-dy/d*w,y+dx/d*w)); Q.append((x+dy/d*w,y-dx/d*w))
        st.append('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in L+Q[::-1])+'Z')
    for x,b in ((-34,-2),(-20,0),(-6,2),(8,3),(22,4),(35,6)): band([(x-4,-134),(x+b*2+2,-104),(x+b-2,-70)],6,1.5,8)
    band([(43,-138),(58,-112),(54,-72)],7,2,8.5)
    for q in (((49,-150),(68,-128),(72,-88)),((56,-164),(77,-140),(84,-108)),((64,-176),(83,-154),(92,-126)),((74,-188),(90,-170),(98,-142))): band(q,7,3,8)
    band([(-46,-134),(-44,-104),(-62,-82)],6,2,8); band([(-58,-134),(-58,-112),(-82,-96)],6,3,8); band([(-70,-130),(-72,-118),(-88,-112)],5,3,6)
    for p in (((90,-198),(99,-188),(100,-180)),((98,-198),(109,-186),(111,-178)),((97,-141),(104,-150),(104,-158)),((107,-137),(113,-146),(114,-153))): band(p,4,1.5,4.6)
    D.append(f'<g clip-path="{cpb}"><path d="M-90 -92C-60 -66 40 -58 74 -92C80 -100 84 -112 90 -126L120 -120L90 -40H-100Z" fill="{SH}"/><path d="{"".join(st)}" fill="{INKZ}"/><path d="M128 -166C120 -158 116 -142 118 -124H150V-166Z" fill="#7a5563"/><path d="M134 -156C130 -146 128 -138 129 -124H150V-160Z" fill="#5d3c4e"/></g>')
    nF='M28 -86C40 -92 58 -90 62 -78C64 -62 58 -48 56 -36L58 -10H42L41 -36C38 -50 28 -66 28 -86Z'; nH='M-82 -104C-60 -112 -40 -98 -38 -80C-36 -66 -50 -56 -54 -42C-56 -34 -60 -22 -64 -9L-79 -12L-72 -38C-74 -52 -88 -76 -82 -104Z'
    D.append(f'<path d="{nF}" fill="{WH}"/><path d="{nH}" fill="{WH}"/>'); cn=s.clip(f'<path d="{nF}"/><path d="{nH}"/>')
    D.append(f'<g clip-path="{cn}"><path d="M54 -90H70V0H50C54 -30 58 -60 54 -90Z" fill="{SH}"/><path d="M-44 -96C-40 -70 -56 -56 -60 -40L-68 -4H-40L-30 -96Z" fill="{SH}"/><g stroke="{INKZ}" stroke-width="7" fill="none"><path d="M24 -70Q44 -62 66 -68M28 -56Q46 -50 64 -55M32 -42Q46 -38 62 -42M34 -29Q48 -26 62 -29M36 -17Q48 -14 62 -17"/><path d="M-92 -98Q-62 -96 -44 -110M-92 -84Q-60 -80 -34 -92M-88 -69Q-62 -64 -36 -74M-82 -55Q-66 -50 -42 -58M-80 -42Q-66 -38 -48 -43M-82 -30Q-68 -26 -52 -30M-84 -19Q-70 -15 -56 -18"/></g></g>')
    D.append(f'<path d="M40 -11H59L62 0H38Z" fill="{INKZ}"/><path d="M-80 -13L-63 -10L-63 0H-84Z" fill="{INKZ}"/>')
    D.append(f'<path d="M84 -194C76 -206 74 -222 82 -228C92 -226 98 -212 97 -198Z" fill="{WH}"/><path d="M86 -198C81 -207 80 -216 83 -221C89 -217 92 -208 92 -200Z" fill="#574060"/><path d="M80 -222C80 -226 81 -229 83 -230C88 -228 92 -223 94 -217Z" fill="{INKZ}"/>')
    D.append(f'<path d="M98 -197C97 -209 102 -220 110 -221C114 -212 111 -200 106 -192Z" fill="{SH}"/><path d="M106 -218C108 -221 110 -222 111 -221C113 -217 113 -213 112 -209Z" fill="{INKZ}"/>')
    D.append(f'<ellipse cx="107" cy="-168" rx="5.4" ry="6.8" fill="{NIGHT}"/><circle cx="105.4" cy="-170.6" r="2.2" fill="#fff"/><path d="M111 -174l6 -4M112.500 -170l6 -1.500" stroke="{NIGHT}" stroke-width="2.2" fill="none" stroke-linecap="round"/><circle cx="135" cy="-147" r="2.6" fill="{NIGHT}"/><path d="M134 -136Q126 -133 119 -140" stroke="{NIGHT}" stroke-width="2.8" fill="none" stroke-linecap="round"/>')
    s.defs.append(f'<g id="{i}">{"".join(D)}</g>')
zebra_def('koger1zebra')
def zebra(x,y,k,flip=False,rot=0): s.raw(f'<use href="#koger1zebra" transform="translate({f1(x)} {f1(y)}) rotate({rot}) scale({"-" if flip else ""}{k:.3f} {k:.3f})"/>')
for x,y,k in ((560,386,.30),(634,376,.26),(706,382,.30)): s.ellipse(x+6,y+1,k*100,k*11,'#c9702f',opacity=.55); zebra(x,y,k)

# ================================================================== the tree in front, left: it carries the screen
TK,TK2='#7a4538','#5a2f33'
s.path('M-30 1010C6 700 22 520 16 400C12 290 -6 200 -30 90L64 60C70 150 74 240 72 330C70 500 66 700 100 1010Z',TK); s.path('M50 1010C40 640 50 480 48 360C46 250 44 150 34 74L64 60C70 150 74 240 72 330C70 500 66 700 100 1010Z',TK2)
s.path('M84 178C140 126 260 96 420 82C500 74 560 62 640 34',stroke=TK2,sw=28); s.path('M84 170C140 118 260 88 420 75C500 68 560 56 640 28',stroke=TK,sw=20); s.path('M250 88C320 60 380 40 430 8',stroke=TK,sw=16)
def leaves(x,y,w,h,col,seed=0,hi=None):
    """one flat cushion of acacia leaves: a bumpy top, a nearly flat bumpy underside"""
    r=random.Random(seed); n=max(5,int(w/46)); top=[]; low=[]
    for i in range(n+1): a=pi-pi*i/n; top.append((x+cos(a)*w/2,y-abs(sin(a))**.62*h))
    m=max(6,int(w/34))
    for i in range(m+1): u=1-2*i/m; low.append((x+u*w/2,y+(1-u*u)*h*.16))
    d=f'M{f1(top[0][0])} {f1(top[0][1])}'
    for P in (top,low):
        for (a,b),(e,f) in zip(P,P[1:]): q=math.dist((a,b),(e,f))*(.56+r.uniform(0,.10)); d+=f'A{f1(q)} {f1(q)} 0 0 1 {f1(e)} {f1(f)}'
    s.path(d+'Z',col)
    if hi:
        for i in range(1,n-1,2): (a,b),(e,f)=top[i],top[i+1]; s.path(f'M{f1(a+4)} {f1(b+8)}Q{f1((a+e)/2)} {f1((b+f)/2-7)} {f1(e-6)} {f1(f+8)}',stroke=hi,sw=6)
for q in ((300,62,560,70,'#0d5853',1),(60,104,340,90,'#0f625c',2),(535,58,290,58,'#0f625c',3),(200,44,420,70,'#157a70',4),(470,34,330,56,'#157a70',5),(-10,66,300,86,'#1b8f7f',6,'#49c3a6'),(300,18,380,56,'#1b8f7f',7,'#49c3a6'),(585,20,210,44,'#1b8f7f',8,'#49c3a6')): leaves(*q)

# ================================================================== Chip, behind the table
CS=288; K=CS/200; HX,HY,LEAN=1404,286,-5; COL=c.a; ARM=darken(COL,.12)
W=lambda u,v: (HX+K*(u*cos(rad(LEAN))-v*sin(rad(LEAN))),HY+K*(u*sin(rad(LEAN))+v*cos(rad(LEAN))))
def arm(p,b,q): s.path(f'M{f1(p[0])} {f1(p[1])}Q{f1(b[0])} {f1(b[1])} {f1(q[0])} {f1(q[1])}',stroke=darken(COL,.34),sw=17*K+5); s.path(f'M{f1(p[0])} {f1(p[1])}Q{f1(b[0])} {f1(b[1])} {f1(q[0])} {f1(q[1])}',stroke=ARM,sw=17*K)
arm(W(-84,14),(1178,262),(1219,410)); arm(W(84,16),(1606,346),(1556,416))
s.chip(HX,HY,CS,mood='happy',arms=False,rotate=LEAN,shadow=False,look=(-5,5),color=COL,hat='explorer')

# ================================================================== the table
TB,TF,TW=4.15,-6.2,7.7; TEAL='#1b998b'
def quad(x0,y0,x1,y1,z=0): return [pr(x0,y1,z),pr(x1,y1,z),pr(x1,y0,z),pr(x0,y0,z)]
s.poly(quad(-TW,TF,TW,TB),s.grad('#25b3a1',TEAL,'#127a72'))
for yy in (2.7,1.25,-.2,-1.65,-3.1,-4.55): (a,b),(e,f)=pr(-TW,yy),pr(TW,yy); s.path(f'M{f1(a)} {f1(b)}H{f1(e)}',stroke='#128073',sw=f1(6*ks(yy)),cap='butt'); s.path(f'M{f1(a-4)} {f1(b+4.5)}H{f1(e+4)}',stroke='#48c7b5',sw=f1(2.6*ks(yy)),cap='butt')
(a,b),(e,f)=pr(-TW,TB),pr(TW,TB); s.path(f'M{f1(a)} {f1(b)}H{f1(e)}',stroke='#8ff0dd',sw=7,cap='butt')

# ================================================================== the land: a height field, cut into flat layers
OUT=[]; rn=random.Random(12); ph=[rn.uniform(0,6.28) for _ in range(6)]
for k in range(60):
    a=2*pi*k/60; ca,sa=cos(a),sin(a); e=2/3.4; w=1+.022*sin(3*a+ph[0])+.018*sin(5*a+ph[1])+.012*sin(9*a+ph[2])
    OUT.append(((5.2 if ca<0 else 5.62)*w*math.copysign(abs(ca)**e,ca),.10+2.80*w*math.copysign(abs(sa)**e,sa)))
HILLS=[((-2.35,1.95),(1.30,.52),1.14,.06),((.20,1.95),(1.60,.55),2.00,-.05),((-.35,-1.92),(1.60,.46),.95,.05)]
def hfun(j,X,Y):
    (cx,cy),(rx,ry),h,rot=HILLS[j]; dx,dy=X-cx,Y-cy; u=dx*cos(rot)+dy*sin(rot); v=-dx*sin(rot)+dy*cos(rot); an=np.arctan2(v/ry,u/rx); q=np.sqrt((u/rx)**2+(v/ry)**2)/(1+.10*np.sin(3*an+j)+.07*np.sin(5*an+2*j))
    return h*np.exp(-q**2*1.15)
def contour(F,lv,xs,ys):
    """marching squares: closed loops of the line F=lv, in land units"""
    A=F>lv; nxt={}
    def ip(i,j,i2,j2): t=(lv-F[j,i])/(F[j2,i2]-F[j,i]); return (xs[i]+(xs[i2]-xs[i])*t,ys[j]+(ys[j2]-ys[j])*t)
    for j in range(len(ys)-1):
        for i in range(len(xs)-1):
            q=(A[j,i],A[j,i+1],A[j+1,i+1],A[j+1,i])
            if all(q) or not any(q): continue
            E={}
            if q[0]!=q[1]: E['b']=((i,j,'h'),ip(i,j,i+1,j))
            if q[1]!=q[2]: E['r']=((i+1,j,'v'),ip(i+1,j,i+1,j+1))
            if q[2]!=q[3]: E['t']=((i,j+1,'h'),ip(i,j+1,i+1,j+1))
            if q[3]!=q[0]: E['l']=((i,j,'v'),ip(i,j,i,j+1))
            e=list(E)
            for p,o in ([(e[0],e[1])] if len(e)==2 else [('b','l'),('r','t')]): (ka,pa),(kb,pb)=E[p],E[o]; nxt.setdefault(ka,[]).append((kb,pa)); nxt.setdefault(kb,[]).append((ka,pb))
    loops=[]; seen=set()
    for k0 in nxt:
        if k0 in seen: continue
        L=[]; k=k0
        while k not in seen:
            seen.add(k); L.append(nxt[k][0][1]); z=[o for o,_ in nxt[k] if o not in seen]
            if not z: break
            k=z[0]
        if len(L)>6: loops.append(L)
    return loops
def resample(L,step):
    P=np.array(L+[L[0]]); D=np.concatenate([[0],np.cumsum(np.hypot(*(P[1:]-P[:-1]).T))]); n=max(9,int(D[-1]/step)); u=np.linspace(0,D[-1],n,endpoint=False); return list(zip(np.interp(u,D,P[:,0]),np.interp(u,D,P[:,1])))
CLAY=['#e0713f','#ea8449','#f29a5a','#f7ae6c','#fbc27f','#fdd397','#ffe2b0','#fff0cf']; STEP=.25
def sweep(T,B):
    """the outline of a loop swept straight down: its side wall, as one path"""
    d=''
    for (a,b),(e,f) in zip(zip(T,T[1:]+T[:1]),zip(B,B[1:]+B[:1])):
        q=[a,b,f,e]; ar=sum(q[i][0]*q[(i+1)%4][1]-q[(i+1)%4][0]*q[i][1] for i in range(4)); q=q if ar>0 else q[::-1]; d+='M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in q)+'Z'
    return d
def layer(L,z,col,dz=STEP):
    """one flat layer of card: shadow, side wall, top, lit edge"""
    P=resample(L,.21); T=[pr(x,y,z) for x,y in P]; B=[pr(x,y,z-dz) for x,y in P]; W1=mix(col,'#a03a2c',.55)
    s.path(smooth([(x+12,y+6) for x,y in B],True),mix(col,'#8a2f2c',.50),opacity=.6)
    s.path(smooth(B,True),W1); s.path(sweep(T,B),W1)
    s.path(smooth(T,True),lighten(col,.5)); cp=s.clip(f'<path d="{smooth(T,True)}"/>'); s.raw(f'<g clip-path="{cp}">'); s.path(smooth([(x+4,y+4) for x,y in T],True),col); s.raw('</g>')
XS,YS=np.linspace(-5,5,181),np.linspace(-3,3.2,113); GX,GY=np.meshgrid(XS,YS)
LV=[]
for j in range(len(HILLS)):
    F=hfun(j,GX,GY); lv=STEP*.55; n=1; Z=[]
    while lv<HILLS[j][2]:
        for L in contour(F,lv,XS,YS):
            P=np.array(L); ar=abs(np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]))/2
            if ar>.10: Z.append((n,L))
        lv+=STEP; n+=1
    LV.append(Z)
def hill(j):
    for n,L in LV[j]: layer(L,n*STEP,CLAY[min(n,len(CLAY)-1)])
BUSH=[(-4.35,2.0,0,1.05,0),(-.95,1.18,0,.75,1),(1.95,1.62,0,.85,0),(4.3,1.85,0,1.0,1),(-3.35,.02,0,.95,2),(-2.45,-1.45,0,1.0,0),(-4.45,-1.10,0,.80,1),(3.95,.66,0,.85,2),(4.55,-1.45,0,1.15,0),(3.95,-2.15,0,.9,2),(-3.3,-2.28,0,1.05,2),(4.75,.65,0,.8,0),(1.35,-1.35,0,.75,1)]

# ------------------------------------------------------------------ overlapping photos of the land, in front of the model
PB=[(-.95,.40,.30,0),(-.62,-.10,.22,2),(-1.45,-.28,.25,1),(.02,.52,.20,1),(1.12,-.40,.31,0),(1.45,.10,.22,2),(2.05,.44,.27,1),(2.45,-.20,.24,0),(-1.95,.36,.22,2),(2.95,.36,.22,2),(.05,-.55,.2,2)]
def photo(px,py,rot,u0,w=2.06,h=1.56):
    """a photo that lies on the table; it shows the same hill and bushes from straight above, moved by u0"""
    ca,sa=cos(rad(rot)),sin(rad(rot)); to=lambda a,b: pr(px+a*ca-b*sa,py+a*sa+b*ca)
    def box(e,f=0): return [to(-w/2-e,h/2+e),to(w/2+e,h/2+e),to(w/2+e,-h/2-e-f),to(-w/2-e,-h/2-e-f)]
    s.poly([(x+9,y+13) for x,y in box(.12,.12)],'#0a4643',opacity=.5); s.poly(box(.12,.12),'#fffdf6'); cp=s.clip('<path d="M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in box(0))+'Z"/>'); s.raw(f'<g clip-path="{cp}">'); s.poly(box(.1),'#e8804a')
    ring=lambda q,o=0: smooth([to(.42-u0+q*cos(a)*(1+.13*sin(3*a+.5))+o,-.02+q*.70*sin(a)*(1+.10*sin(2*a))-o) for a in [2*pi*i/14 for i in range(14)]],True)
    for q,col in ((.66,'#f29a5a'),(.46,'#fbb974'),(.26,'#ffdca4')): s.path(ring(q,.04),'#c2583a'); s.path(ring(q),col)
    for x,y,q,g in PB:
        x-=u0
        if abs(x)<w*.62: X,Y=to(x,y); r=q*ks(py)*88; g=['#2fae62','#1f9a63','#54bf5a'][g]; s.ellipse(X+5,Y+6,r,r*.72,'#a8452f',opacity=.75); s.ellipse(X,Y,r,r*.72,darken(g,.26)); s.ellipse(X-r*.16,Y-r*.13,r*.74,r*.50,g)
    s.poly([to(-w*.30,h),to(-w*.12,h),to(-w*.42,-h),to(-w*.60,-h)],'#ffffff',opacity=.16); s.raw('</g>')
for p in ((-6.30,-2.10,24,-.98),(-5.72,-2.86,14,-.55),(-4.70,-3.36,7,-.10),(-3.42,-3.62,1,.40),(-2.10,-3.66,-5,.92)): photo(*p)

# ================================================================== the three tracks, on the land and in the video
TR=[spline([(-4.72,1.12),(-3.7,.78),(-2.4,.70),(-1.1,.62),(0,.62),(1.1,.66),(1.9,.94),(2.6,1.32),(3.20,1.40)]),
    spline([(-4.95,-.45),(-3.7,-.62),(-2.4,-.10),(-1.2,.16),(0,.18),(1.2,.16),(2.6,-.14),(4.80,-.14)]),
    spline([(-4.65,-1.95),(-3.9,-1.70),(-3.0,-1.05),(-1.9,-.46),(-.8,-.27),(.3,-.27),(1.25,-.48),(1.62,-1.16),(2.12,-2.06)])]
# ================================================================== the video
def tangle(seed,loops,amp,turn):
    """the same three tracks as a camera records them that itself moves and turns: position in the picture = turned (animal - drone)"""
    r=random.Random(seed); t=np.linspace(0,1,260); T=[np.stack([np.interp(t,np.linspace(0,1,200),P[:,0]),np.interp(t,np.linspace(0,1,200),P[:,1])],1) for P in TR]; M=sum(T)/3; a1,a2,a3,a4=[r.uniform(0,2*pi) for _ in range(4)]
    dx=amp*(1.25*np.cos(2*pi*loops*t+a1)+.40*np.cos(2*pi*(loops*.43)*t+a2)); dy=amp*(np.sin(2*pi*loops*t+a1)+.40*np.sin(2*pi*(loops*.57)*t+a3)); ph=turn*np.sin(2*pi*.8*t+a4)
    rot=lambda q,a: np.stack([q[:,0]*np.cos(a)+q[:,1]*np.sin(a),-q[:,0]*np.sin(a)+q[:,1]*np.cos(a)],1)
    out=[rot(P-M-np.stack([dx,dy],1),ph) for P in T]; ctr=np.concatenate(out).mean(0); c0=sum(o[0] for o in out)/3-ctr; an=math.atan2(c0[1],c0[0])+pi/2
    out=[rot(o-ctr,np.full(len(o),an)) for o in out]; A=np.concatenate(out); lo,hi=A.min(0),A.max(0); return [o-(lo+hi)/2 for o in out],hi-lo
TG,sz=tangle(50,2.2,1.2,.7)
# the screen
VX,VY,VW,VH,VR=286,276,396,262,-2
def V(x,y): return (VX+x*cos(rad(VR))-y*sin(rad(VR)),VY+x*sin(rad(VR))+y*cos(rad(VR)))
for x in (-150,150): X,Y=V(x,-VH/2-20); s.line(X,Y,X+(4 if x<0 else -6),72 if x<0 else 58,'#ffe2b0',7)
with s.at(VX,VY,1,VR):
    s.rect(-VW/2-10,-VH/2-6,VW+44,VH+44,'#3b1c3f',r=26,opacity=.30); s.rect(-VW/2-24,-VH/2-24,VW+48,VH+48,'#2b1c46',r=26); s.path(f'M{-VW/2-12} {-VH/2+30}V{-VH/2-2}a10 10 0 0 1 10 -10H{-VW/2+90}',stroke='#6b56a0',sw=6)
    cp=s.clip(f'<rect x="{-VW/2}" y="{-VH/2}" width="{VW}" height="{VH}" rx="10"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(-VW/2,-VH/2,VW,VH,'#d9683c')
    r=random.Random(9)
    for _ in range(40): x,y=r.uniform(-VW/2,VW/2),r.uniform(-VH/2,VH/2); s.ellipse(x,y,r.uniform(5,16),r.uniform(3,8),r.choice(['#cd5c34','#e27a4a']))
    for x,y,q in ((-168,-96,20),(-140,-70,14),(170,-60,22),(150,98,17),(-176,60,15),(60,-112,16)): s.circle(x+5,y+6,q,'#9c4030',opacity=.6); s.circle(x,y,q,'#1f8a5a'); s.circle(x-q*.2,y-q*.22,q*.7,'#2fae62')
    s.rect(-VW/2,VH/2-40,VW,40,'#2b1c46',opacity=.62); s.poly([(-VW/2+20,VH/2-31),(-VW/2+38,VH/2-20),(-VW/2+20,VH/2-9)],'#ffffff'); s.rect(-VW/2+56,VH/2-24,VW-78,8,'#ffffff',r=4,opacity=.55); s.rect(-VW/2+56,VH/2-24,VW*.56,8,'#ff4a4a',r=4); s.circle(-VW/2+56+VW*.56,VH/2-20,10,'#ffffff')
    for sx,sy in ((-1,-1),(1,-1)): s.path(f'M{sx*(VW/2-14)} {sy*(VH/2-40)}V{sy*(VH/2-14)}H{sx*(VW/2-40)}',stroke='#ffffff',sw=5)
    s.raw('</g>')
Z=min((VW-70)/sz[0],(VH-62)/sz[1]); TG=[np.array([V(x*Z,-y*Z-14) for x,y in o]) for o in TG]; EXIT=[(356,434),(296,437),(212,441)]; TAIL=[]
for j in range(3):                                         # the start of each track runs down and out of the screen
    a=TG[j][7]; d=a-TG[j][12]; d=d/np.hypot(*d); q=np.array(EXIT[j],float); u=np.linspace(0,1,40)[:,None]; TAIL.append((1-u)**3*a+3*u*(1-u)**2*(a+d*(46,40,46)[j])+3*u*u*(1-u)*(q-(0,62))+u**3*q)
glass=lambda q: (q[1]-VY)*cos(rad(VR))-(q[0]-VX)*sin(rad(VR))<VH/2+2
FULL=[np.concatenate([np.array([q for q in TAIL[j][::-1] if glass(q)]),TG[j][8:]]) for j in range(3)]; n=max(len(P) for P in FULL)
for k in range(0,n,5):
    for j in ((0,1,2) if ((k-30)//20)%2 else (2,0,1)):
        P=FULL[j]; dd=lambda Q: 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in Q)
        if len(P[k:k+6])>1: s.path(dd(P[max(0,k-1):k+6]),stroke=EDGE,sw=16,cap='butt'); s.path(dd(P[max(0,k-3):k+7]),stroke=COLS[j],sw=10,cap='butt' if k==0 else 'round')
MID=[[(382,498)],[(300,520),(336,598)],[(194,560),(236,690),(300,746)]]; RIB=[]; mv=lambda Z,dx,dy: [(x+dx,y+dy) for x,y in Z]
for j,P in enumerate(TR):
    G=[pr(x,y,.02) for x,y in P]; S0=G[0]; e=np.array(G[9])-np.array(S0); e=e/np.hypot(*e); H=[tuple(q) for q in TAIL[j] if glass(q)][-3:]+[tuple(q) for q in spline([tuple(TAIL[j][-8]),EXIT[j]]+MID[j]+[(S0[0]-e[0]*30,S0[1]-e[1]*30),S0],64) if not glass(q)]
    A,B=[],[]
    for i in range(0,200,5):
        a,b=P[max(0,i-1)],P[min(199,i+1)]; d=np.hypot(*(b-a)); nx,ny=-(b-a)[1]/d,(b-a)[0]/d; x,y=P[i]; A.append(pr(x+nx*.14,y+ny*.14,.02)); B.append(pr(x-nx*.14,y-ny*.14,.02))
    m0=3; L,Q=[],[]; E1=(A[0][0]-S0[0],A[0][1]-S0[1]); E2=(B[0][0]-S0[0],B[0][1]-S0[1])
    for i in range(m0-1,len(H)-1):
        x,y=H[i]; a,b=H[max(0,i-1)],H[min(len(H)-1,i+1)]; d=math.dist(a,b); nx,ny=-(b[1]-a[1])/d,(b[0]-a[0])/d; w=5+3.6*min(1,(i-m0)/14); u=max(0,(i-len(H)+13)/12)**1.5
        L.append((x+(-nx*w if 0 else nx*-w)*(1-u)+E1[0]*u,y-ny*w*(1-u)+E1[1]*u)); Q.append((x+nx*w*(1-u)+E2[0]*u,y+ny*w*(1-u)+E2[1]*u))
    RIB.append((L+A,Q+B,A,B)); s.path(smooth(mv(L,16,17)[::2])+'L'+smooth(mv(Q,16,17)[::2][::-1])[1:]+'Z','#0c4f4c',opacity=.36)

# ------------------------------------------------------------------ base slab
BT=[pr(x,y,0) for x,y in OUT]; WALL=.55
s.path(smooth([(x+14,y+66) for x,y in BT],True),'#5e1f36',opacity=.38)
for t,col in ((1,'#6b2436'),(.80,'#8f3a3a'),(.55,'#a9452f'),(.30,'#c4552f'),(.10,'#b04a30')): s.path(smooth([pr(x,y,-WALL*t) for x,y in OUT],True),col)
s.path(smooth(BT,True),lighten(CLAY[0],.5)); BC=s.clip(f'<path d="{smooth(BT,True)}"/>'); s.raw(f'<g clip-path="{BC}">'); s.path(smooth([(x+4,y+5) for x,y in BT],True),CLAY[0]); r=random.Random(5)
for _ in range(120):                                       # small stones and dry tufts
    x,y=r.uniform(-5.1,5.1),r.uniform(-2.7,2.8); X,Y=pr(x,y); k=ks(y)
    if r.random()<.6: s.ellipse(X,Y,r.uniform(3,7)*k,r.uniform(2,3.6)*k,r.choice(['#c95a31','#f09a63','#cf6236']))
    else: s.path(f'M{f1(X-6*k)} {f1(Y-7*k)}L{f1(X)} {f1(Y)}L{f1(X+1*k)} {f1(Y-10*k)}M{f1(X)} {f1(Y)}L{f1(X+7*k)} {f1(Y-7*k)}',stroke='#c4552f',sw=2.6*k)
s.raw('</g>')

# the tracks leave the screen as ribbons and lie down on the land
for (up,dn,A,B),col in zip(RIB,COLS):
    s.path(smooth(mv(A,3,8))+'L'+smooth(mv(B,3,8)[::-1])[1:]+'Z','#a5452e')
    s.path(smooth(up)+'L'+smooth(dn[::-1])[1:]+'Z',mix(col,'#7a2c33',.38)); lerp=lambda q: [((a[0]*q+b[0]*(1-q)),(a[1]*q+b[1]*(1-q))) for a,b in zip(up,dn)]
    s.path(smooth(lerp(.86))+'L'+smooth(lerp(.26)[::-1])[1:]+'Z',col)

# ================================================================== bushes, hills and zebras, from back to front
def bush(x,y,z=0,k=1.0,q=0):
    X,Y=pr(x,y,z); m=ks(y,z)*k; g=['#2fae62','#1f9a63','#54bf5a'][q%3]
    s.ellipse(X+10*m,Y+1*m,30*m,9*m,'#8a3a30',opacity=.55)
    for dx,dy,rr in ((-15,-11,14),(15,-10,13),(0,-20,18)): s.circle(X+dx*m,Y+dy*m,rr*m,darken(g,.30))
    for dx,dy,rr in ((-17,-14,11.5),(12,-13,10.5),(-3,-24,15)): s.circle(X+dx*m,Y+dy*m,rr*m,g)
    for dx,dy,rr in ((-20,-18,4.5),(-8,-31,5.5),(9,-17,3.6)): s.circle(X+dx*m,Y+dy*m,rr*m,lighten(g,.38))
def base(j,lift=0):
    """a round stand in the color of the track, where the track ends"""
    x,y=TR[j][-1]; X,Y=pr(x,y); q=COLS[j]; m=ks(y)
    s.ellipse(X+14,Y+16*m,78*m,25*m,'#8a3a30',opacity=.55); s.ellipse(X,Y+9*m,72*m,23*m,mix(q,'#7a2c33',.38)); s.rect(X-72*m,Y,144*m,9*m,mix(q,'#7a2c33',.38)); s.ellipse(X,Y,72*m,23*m,lighten(q,.35)); s.ellipse(X+2,Y+2,68*m,21*m,q)
def figure(j,k,lift=0):
    """a toy zebra on its stand"""
    X,Y=pr(*TR[j][-1]); m=ks(TR[j][-1][1])
    if not lift: base(j)
    zebra(X,Y+4*m-lift,k)
ITEMS=[('h',j,HILLS[j][0][1]) for j in range(len(HILLS))]+[('b',b,b[1]) for b in BUSH]+[('z',j,TR[j][-1][1]) for j in range(3)]
DX,DY=880,158; LENS=(DX-4,DY+80); order=sorted(ITEMS,key=lambda t:-t[2])
for kind,v,y in order:
    if kind=='h': hill(v)
s.path(f'M{LENS[0]-13} {LENS[1]+4}L{LENS[0]+13} {LENS[1]+4}L1450 560Q1500 700 1240 790Q900 830 660 700Q630 650 662 600Z',fadeL('#fff3b0',.46,.04))
X,Y=pr(*TR[0][-1]); X-=22; Y+=4; F=lambda q: f'{f1(LENS[0]+(X-LENS[0])*q)} {f1(LENS[1]+(Y-LENS[1])*q)}'          # a line from the camera through the animal to the land
SIGHT=lambda: [s.path(f'M{F(.05)}L{F(1)}',stroke=q,sw=w,dash='13 21') for q,w in (('#8f3a3a',12.5),(YEL,7.5))]
for kind,v,y in order:
    if kind=='b': bush(*v)
    elif kind=='z': 
        if v==0: base(0); SIGHT()
        figure(v,(.72,.78,.88)[v],lift=(22,0,0)[v])

# ================================================================== the drone and what its camera sees
s.path('M1216 116C1150 40 1056 96 1078 190C1094 258 1186 262 1192 200C1196 150 1120 132 1060 150',stroke='#ffffff',sw=9,dash='1 20')
def drone(x,y,k,rot=0):
    D1,D2='#2b1f4a','#3f3068'
    with s.at(x,y,k,rot):
        def prop(px,py,rx,ry):
            s.ellipse(px,py,rx,ry,'#ffffff',opacity=.38); s.path(f'M{px-rx*.95} {py+2}Q{px-rx*.5} {py-ry*.9} {px} {py-3}V{py+3}Q{px-rx*.5} {py+ry*.4} {px-rx*.95} {py+2}Z',D2); s.path(f'M{px+rx*.95} {py-2}Q{px+rx*.5} {py+ry*.9} {px} {py+3}V{py-3}Q{px+rx*.5} {py-ry*.4} {px+rx*.95} {py-2}Z',D2); s.circle(px,py-1,5,'#ffc42e')
        for sx in (-1,1): s.path(f'M{sx*40} -14L{sx*112} -40',stroke=D1,sw=12); s.rect(sx*112-10,-58,20,24,D2,r=5); prop(sx*112,-62,64,9)
        for sx in (-1,1): s.path(f'M{sx*34} 22C{sx*46} 40 {sx*54} 52 {sx*60} 72',stroke=D1,sw=9); s.path(f'M{sx*60-30} 76H{sx*60+24}',stroke=D1,sw=10)
        s.path('M-84 -2C-84 -36 -48 -50 0 -50S84 -36 84 -2C84 26 50 36 0 36S-84 26 -84 -2Z','#fff5e6'); s.path('M-82 8C-40 24 50 22 83 -10C88 22 50 36 0 36C-46 36 -78 28 -82 8Z','#dcc5cf'); s.path('M-30 -48C-26 -20 -26 10 -34 34H-10C-4 10 -4 -22 -10 -50Z','#d7263d'); s.path('M30 -48C26 -20 26 10 34 34H10C4 10 4 -22 10 -50Z','#d7263d'); s.path('M-66 -22C-56 -34 -46 -38 -38 -40',stroke='#ffffff',sw=7)
        s.circle(-58,2,8,'#ff5a5a'); s.circle(58,2,8,'#4fe08a'); s.circle(-60,0,2.6,'#ffffff'); s.circle(56,0,2.6,'#ffffff')
        for sx in (-1,1): s.path(f'M{sx*76} -2L{sx*160} 8',stroke='#a5162f',sw=19); s.path(f'M{sx*76} -5L{sx*160} 4',stroke='#d7263d',sw=12); s.rect(sx*160-14,-16,28,34,D1,r=7); s.rect(sx*160-14,-16,10,34,D2,r=5); prop(sx*160,-20,92,13)
        s.rect(-20,32,40,16,D1,r=5); s.path('M-28 46h10v20h-10ZM18 46h10v20h-10Z',D2); s.circle(0,64,25,D1); s.path('M-17 52a22 22 0 0 1 14 -9',stroke='#7d6fc0',sw=5); s.ellipse(0,80,19,10,'#6b56a0'); s.ellipse(0,81,14,7,'#0f1030'); s.ellipse(-3,80,6,3,'#6fd0ff')
drone(DX,DY,.98,3)

# ================================================================== Chip's arms: one hand sets down the zebra, the other holds the remote
def grab(x,y,k,rot=0,flip=False):
    """a glove that holds something from above: thumb behind, four fingers over the near side"""
    with s.at(x,y,k,rot,flip):
        G='M-31 0C-34 -34 34 -36 32 0C33 12 33 20 29 25C24 31 17 29 14 25C10 34 2 35 -1 29C-6 35 -13 33 -15 27C-20 30 -28 28 -30 20Z'
        s.path(G,NIGHT,NIGHT,9,opacity=.34) if 0 else s.raw(f'<path d="{G}" transform="translate(4 7)" fill="{INK}" opacity=".45"/>'); s.path(G,'#ffffff','#8f7fb8',4)
        s.path('M31 -4C33 12 33 20 29 25C24 31 17 29 14 25C16 12 24 4 31 -4Z','#d9d3ee'); s.path('M-15 3V26M-0.500 2V29M14 3V25',stroke='#8f7fb8',sw=3.5)
Zx,Zy=pr(*TR[0][-1]); hx,hy=Zx-4,Zy-124
grab(hx,hy,1.12,0)
# the remote control
rx,ry=W(66,92)
s.line(rx-20,ry-20,rx-26,ry-62,'#fff5e6',5); s.circle(rx-26,ry-64,7.5,YEL)
with s.at(rx,ry,1.05,-7):
    s.rect(-56,-24,112,58,'#1a0f33',r=18); s.rect(-56,-28,112,56,'#4a3a7a',r=18); s.path('M-44 -12a10 10 0 0 1 10 -9H8',stroke='#8d7fd6',sw=5)
    for u in (-28,28): s.circle(u,2,14,'#1a0f33'); s.circle(u-2,-3,8.5,'#fff5e6')
    s.circle(0,12,5,TUR)
grab(rx+46,ry+4,.96,78)
with s.at(1446,912,1.0,-14):
    s.ellipse(20,46,142,40,'#0a4643',opacity=.5); s.path('M-96 -40C-190 -30 -190 60 -110 66',stroke='#5e1f36',sw=13); s.path('M92 -44C140 -66 180 -40 240 10',stroke='#5e1f36',sw=13)
    s.rect(-36,-34,72,44,'#4a3a7a',r=10); s.rect(-12,-52,24,60,'#6b56a0',r=8)
    for sx in (-1,1):
        X=sx*62; s.path(f'M{X-30} -62H{X+30}L{X+50} 34A50 26 0 0 1 {X-50} 34Z','#33235c'); s.path(f'M{X+6} -62H{X+30}L{X+50} 34A50 26 0 0 1 {X+22} 57Z','#23164a'); s.path(f'M{X-37} -28H{X+37}L{X+41} -10H{X-41}Z','#d7263d'); s.path(f'M{X-22} -52L{X-34} 10',stroke='#7d6fc0',sw=6)
        s.ellipse(X,-64,30,11,'#7d6fc0'); s.ellipse(X,-65,21,7,'#1a0f33'); s.ellipse(X,34,50,27,'#7d6fc0'); s.ellipse(X,35,41,21,'#143a7a'); s.path(f'M{X-36} 42A41 21 0 0 0 {X+36} 42A46 34 0 0 1 {X-36} 42Z','#3f93e0'); s.ellipse(X-14,27,12,5.5,'#bfe8ff')
with s.at(476,109,.60):                                   # a superb starling takes a look
    s.path('M28 -34L92 6L72 17L20 -14Z','#174f9e'); s.path('M-6 -4V12M8 -4V12',stroke='#2b1633',sw=6)
    s.path('M-36 -60C-44 -30 -30 -2 4 0C34 0 48 -20 40 -40C30 -62 -4 -84 -36 -60Z','#f5913f'); s.path('M-28 -14C-18 -3 -8 0 4 0C34 0 48 -20 40 -40C34 -22 6 -8 -28 -14Z','#d96a2b')
    s.path('M-44 -60C-44 -46 -40 -36 -33 -29C-10 -30 10 -44 14 -66C0 -84 -30 -84 -44 -60Z','#2a6fd6'); s.path('M-34 -29C-12 -30 8 -42 13 -63L21 -57C15 -38 -6 -21 -29 -20Z','#fff8ec')
    s.path('M-2 -62C20 -76 46 -52 56 -20C34 -10 6 -22 -2 -62Z','#2f9be8'); s.path('M12 -40C28 -34 42 -26 56 -20C34 -10 14 -18 6 -34Z','#17609e'); s.path('M8 -58C20 -60 32 -50 40 -38',stroke='#8fd6ff',sw=5)
    s.circle(-24,-77,22,'#1b1440'); s.poly([(-43,-85),(-68,-73),(-42,-69)],'#5a4a78'); s.path('M-38 -92a16 16 0 0 1 12 -4',stroke='#5b4c9c',sw=5); s.circle(-31,-80,7.5,'#fff8ec'); s.circle(-32,-79,4,NIGHT)
s.tag(284,106,'In the video',fill=YEL,size=44,color=INK); s.tag(918,47,'The drone moves too',fill='#ffffff',size=36,color=INK)
s.tag(1030,856,'On the land',fill=YEL,size=44,color=INK); s.tag(230,944,'Overlapping pictures',fill='#ffffff',size=36,color=INK)
s.save('/home/user/sky-book/art/wyoming-koger-1.svg')
