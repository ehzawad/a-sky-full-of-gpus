import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A hall whose whole floor is ONE tissue scan, cut into 289 jigsaw pieces. Height and colour of a piece = its score.
# One tag for the lot, and the outlining marker is fast asleep: nobody drew a line round the red patch.
s=Scene('harvard-mahmood-1','crimson',title='One giant scan, one label, and a score for every piece',
  desc='A grand red hall seen from a high corner. The whole floor is one giant scan, cut into hundreds of blue jigsaw pieces. One patch of pieces has risen and glows red. Chip compares a red piece, labeled high score, with a blue piece, labeled low score. A single paper tag, kidney cancer, clear cell type, is tied to the corner of the puzzle. A capped marker sleeps on the floor: no outline given. Three doctors in white coats watch in surprise.')
c=s.c; INK=c.ink; R=random.Random(5)
cos,sin,pi,rad_=math.cos,math.sin,math.pi,math.radians
import re
def num(v):
    a='%.1f'%v; a=a[:-2] if a.endswith('.0') else a; a='0' if a=='-0' else a; return a.replace('0.','.',1) if a.startswith(('0.','-0.')) else a
def mini(d):
    """the same path written with short relative numbers, so that the file stays small"""
    o=''; x=y=X=Y=0.0; first=True
    for cm,ar in re.findall(r'([A-Za-z])([^A-Za-z]*)',d):
        v=[float(q) for q in re.findall(r'-?(?:\d+\.?\d*|\.\d+)',ar)]; low=cm.lower(); rel=cm==low
        if low=='z': o+='z'; x,y=X,Y; continue
        step=dict(m=2,l=2,h=1,v=1,c=6,s=4,q=4,t=2,a=7)[low]; body=[]
        for k in range(0,len(v),step):
            g=v[k:k+step]
            if low=='a': e=g[5:]; fix=g[:5]
            elif low in 'hv': e=g; fix=None
            else: e=g; fix=None
            if low=='h': n=[round(e[0]-(0 if rel else x),1)]; x+=n[0]
            elif low=='v': n=[round(e[0]-(0 if rel else y),1)]; y+=n[0]
            else:
                n=[round(q-(0 if rel else (x,y)[i%2]),1) for i,q in enumerate(e)]; x,y=round(x+n[-2],1),round(y+n[-1],1)
                if low=='a': n=fix+n
            body+=n
            if low=='m' and k==0: X,Y=x,y
        st=''
        for q in body:
            w=num(q); st+=w if (not st or w[0]=='-' or (w[0]=='.' and '.' in st.split(' ')[-1].split('-')[-1])) else ' '+w
        o+=('M' if first else low)+st; first=False
    return o
_path=s.path
s.path=lambda d,*a,**k:_path(mini(d),*a,**k)

# ------------------------------------------------------------------ camera: a high corner of the hall
N=M=17; H0,YN,YF,XR,XN=-300,968,214,1668,800
th=math.radians(45); ct,st=cos(th),sin(th); diag=N*ct+M*st
D0=(YF-H0)*diag/(YN-YF); FH=(YN-H0)*D0; F=(XR-XN)*(D0+N*ct)/(N*st); CH=FH/F
def P(u,v,z=0):
    """floor point (u to the right and away, v to the left and away, z up; unit = one puzzle piece) -> canvas"""
    D=D0+u*ct+v*st; X=u*st-v*ct; return XN+F*X/D, H0+F*(CH-z)/D
def scale(u,v): return F/(D0+u*ct+v*st)
def quad(p,fill,**k): return s.poly([P(*q) for q in p],fill,**k)
def fmt(p): return f'{f1(p[0])} {f1(p[1])}'
KAPPA=.5523
def ring(u,v,r):
    """a circle lying on the floor: on the canvas an ellipse, written as two arcs"""
    D=D0+u*ct+v*st; X=u*st-v*ct; A,B,E=F/D,-F*X/D**2,-F*CH/D**2          # (across, away) -> canvas
    p,q,w=A*A+B*B,B*E,E*E; m,g=(p+w)/2,math.hypot((p-w)/2,q); R1,R2=r*math.sqrt(m+g),r*math.sqrt(m-g); a=math.atan2(q,p-w)/2; x,y=P(u,v); dx,dy=R1*cos(a),R1*sin(a)
    return f'M{f1(x-dx)} {f1(y-dy)}A{f1(R1)} {f1(R2)} {round(math.degrees(a))} 1 0 {f1(x+dx)} {f1(y+dy)}A{f1(R1)} {f1(R2)} {round(math.degrees(a))} 1 0 {f1(x-dx)} {f1(y-dy)}Z'
def glow(col,o,r=.5,mid=.5):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o*.55:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'

# ------------------------------------------------------------------ the hall
G=1.75; WU,WV=N+G,M+G                       # walls stand G pieces away from the puzzle
s.rect(-2,-2,1604,1004,'#c4553f')
def wall(a,b,z0,z1,side,fill,**k):          # side 'L': the wall v=WV, side 'R': the wall u=WU
    q=(lambda t,z:(t,WV,z)) if side=='L' else (lambda t,z:(WU,t,z)); return quad([q(a,z0),q(b,z0),q(b,z1),q(a,z1)],fill,**k)
wall(-6,WU,0,9,'L',s.grad('#c22d45','#b0233f')); wall(-6,WV,0,9,'R',s.grad('#96203e','#861a38'))
for k in range(-6,19):                      # striped wallpaper
    if k%2==0:
        wall(k,min(k+1,WU),0,9,'L','#a91f3d'); wall(k,min(k+1,WV),0,9,'R','#7d1735')
for side,a,b,hi in (('L','#8a1836','#ffcb3d','#ffe48f'),('R','#651330','#e0a326','#ffcb3d')):
    wall(-6,WU,0,.95,side,a); wall(-6,WU,.95,1.09,side,b); wall(-6,WU,1.05,1.09,side,hi); wall(-6,WU,0,.2,side,darken(a,.25))
    for k in range(-6,18,2): wall(k+.2,k+1.8,.32,.8,side,mix(a,'#ff5a6a',.17))
def window(u0,w=2.1,sill=1.3,spring=2.75):
    """arched window in the left wall"""
    um=u0+w/2; r=w/2
    def arch(g):
        L=[P(u0-g,WV,sill-g),P(u0-g,WV,spring)]; q=[(-1,0),(-1,KAPPA),(-KAPPA,1),(0,1),(KAPPA,1),(1,KAPPA),(1,0)]; p=[fmt(P(um+a*(r+g),WV,spring+b*(r*.95+g))) for a,b in q]
        return f'M{fmt(L[0])}L{fmt(L[1])}C{p[1]} {p[2]} {p[3]}C{p[4]} {p[5]} {p[6]}L{fmt(P(u0+w+g,WV,sill-g))}Z'
    s.path(arch(.3),'#8d1533'); s.path(arch(.2),'#ffcb3d'); s.path(arch(.06),'#d98f1f'); s.path(arch(0),s.grad('#27a9c4','#8fe6e0','#fff3c0'))
    cp=s.clip(f'<path d="{arch(0)}"/>'); s.raw(f'<g clip-path="{cp}">')
    x,y=P(um,WV,sill); k=scale(um,WV); s.circle(x+.35*k,y-1.7*k,.36*k,'#fff7d2'); s.cloud(x-.35*k,y-1.15*k,1.5*k,'#ffffff')
    for a,b,q in ((-.8,.55,'#3f9f7a'),(-.1,.4,'#57b98a'),(.75,.6,'#3f9f7a')): s.circle(x+a*k,y+.05*k,b*k,q)
    s.raw('</g>')
    bar=lambda a,b: s.path(f'M{fmt(a)}L{fmt(b)}',stroke='#ffe08a',sw=round(.11*k,1),cap='butt'); bar(P(um,WV,sill),P(um,WV,spring+r*.95))
    for z in (sill+.72,spring): bar(P(u0,WV,z),P(u0+w,WV,z))
    quad([(u0-.42,WV,sill-.2),(u0+w+.42,WV,sill-.2),(u0+w+.42,WV,sill-.02),(u0-.42,WV,sill-.02)],'#fff0c4')
for u0 in (1.4,5.5,9.6): window(u0)
for u0 in (4.5,8.6,16.1):
    x,y=P(u0,WV,2.5); k=scale(u0,WV); s.circle(x,y-.35*k,1.15*k,glow('#ffd98a',.75)); s.path(f'M{f1(x)} {f1(y+.62*k)}V{f1(y+.05*k)}',stroke='#c98516',sw=.16*k); s.ellipse(x,y+.62*k,.2*k,.26*k,'#ffcb3d'); s.path(f'M{f1(x-.3*k)} {f1(y+.06*k)}L{f1(x-.42*k)} {f1(y-.62*k)}Q{f1(x)} {f1(y-.76*k)} {f1(x+.42*k)} {f1(y-.62*k)}L{f1(x+.3*k)} {f1(y+.06*k)}Z','#fff3c0'); s.path(f'M{f1(x+.12*k)} {f1(y+.06*k)}L{f1(x+.16*k)} {f1(y-.7*k)}L{f1(x+.42*k)} {f1(y-.62*k)}L{f1(x+.3*k)} {f1(y+.06*k)}Z','#ffd77a')

def frame(v1,v0,z0,z1):
    """a framed picture on the right wall: v1 is its left edge. Inside, draw in a box of 100 by 100 (y down)"""
    for g,q in ((.2,'#4a0f26'),(.13,'#ffcb3d'),(.03,'#c98516'),(0,'#fff0d6')): quad([(WU,v1+g,z0-g),(WU,v0-g,z0-g),(WU,v0-g,z1+g),(WU,v1+g,z1+g)],q)
    a,b,d=P(WU,v1,z1),P(WU,v0,z1),P(WU,v1,z0); s.raw(f'<g transform="matrix({(b[0]-a[0])/100:.3f} {(b[1]-a[1])/100:.3f} {(d[0]-a[0])/100:.3f} {(d[1]-a[1])/100:.3f} {f1(a[0])} {f1(a[1])})">')
frame(4.45,2.2,1.75,4.3)
s.path('M34 52C40 60 40 78 36 96',stroke='#ffb347',sw=9); s.path('M30 44H12M30 52H12',stroke='#3b7fe0',sw=6); s.path('M30 45H12',stroke='#e23a45',sw=6)
s.path('M42 10C70 2 90 24 88 50C86 76 66 92 48 86C32 80 40 64 38 52C36 40 24 38 26 26C28 16 32 12 42 10Z','#c22d45'); s.path('M46 18C68 12 80 30 79 50C78 70 64 82 52 77C42 72 49 62 47 51C45 40 34 36 35 28C36 22 40 19 46 18Z','#ff8fa0')
for a,b in ((56,26),(68,38),(70,54),(60,68)): s.circle(a,b,6.5,'#c22d45')
s.raw('</g>')
# ------------------------------------------------------------------ parquet
W1,W2,W3='#c9593f','#bd4d3a','#a63f36'
for k in range(-9,19):
    a=k; b=k+1; quad([(a,-9,0),(b,-9,0),(b,WV,0),(a,WV,0)] if a<WU else [(0,0,0)]*3,W1 if k%2 else W2)
for k in range(-9,19): s.line(*P(k,-8.5),*P(k,WV),W3,3)
for k in range(-9,19):
    for v in range(-8,19,5): vv=v+(k*2)%5; (s.line(*P(k,vv),*P(k+1,vv),W3,3) if vv<WV and k+1<=WU else None)
quad([(-9,WV,0),(WU,WV,0),(WU,WV-.32,0),(-9,WV-.32,0)],'#7a2233',opacity=.55); quad([(WU,-9,0),(WU,WV,0),(WU-.4,WV,0),(WU-.4,-9,0)],'#7a2233',opacity=.55)

# ------------------------------------------------------------------ jigsaw geometry
KN=[(.37,0),(.55,0),(.22,.25),(.5,.25),(.78,.25),(.45,0),(.63,0),(1,0)]
def edge(border):
    if border: return None
    sg=R.choice((-1,1)); dt=R.uniform(-.05,.05); am=R.uniform(.9,1.08); return [(t+(dt if 0<t<1 else 0),sg*q*am) for t,q in KN]
HE=[[edge(j in(0,M)) for i in range(N)] for j in range(M+1)]; VE=[[edge(i in(0,N)) for j in range(M)] for i in range(N+1)]
def hpts(i,j): e=HE[j][i]; return [(i,j)]+([(i+t,j+q) for t,q in e] if e else [(i+1,j)])
def vpts(i,j): e=VE[i][j]; return [(i,j)]+([(i+q,j+t) for t,q in e] if e else [(i,j+1)])
def sides(i,j): return [hpts(i,j),vpts(i+1,j),hpts(i,j+1)[::-1],vpts(i,j)[::-1]]
def seg(p):
    q=[fmt(a) for a in p]; return f'L{q[1]}' if len(p)==2 else f'L{q[1]}C{q[2]} {q[3]} {q[4]}C{q[5]} {q[6]} {q[7]}L{q[8]}'
def outline(i,j,z=0,pr=None):
    pr=pr or (lambda u,v:P(u,v,z)); return f'M{fmt(pr(i,j))}'+''.join(seg([pr(*q) for q in L]) for L in sides(i,j))+'Z'

# ------------------------------------------------------------------ scores: low nearly everywhere, high in one patch
STOPS=[(0,'#1f3db4'),(.18,'#2b5fe6'),(.34,'#4a8cff'),(.46,'#9cc0ff'),(.54,'#efe0f4'),(.62,'#ffcdb2'),(.73,'#ff9a5e'),(.85,'#ff5440'),(1,'#e8152f')]
def cmap(t):
    t=max(0,min(1,t))
    for (a,p),(b,q) in zip(STOPS,STOPS[1:]):
        if t<=b: return mix(p,q,(t-a)/(b-a))
CU,CV=11.6,4.75
def score(u,v):
    du,dv=u-CU,v-CV; r=math.hypot(du,dv); a=math.atan2(dv,du); rad=3.55+.55*sin(2*a+.4)+.35*sin(3*a+1); q=r/rad; t=1.0-.5*q**3.2 if q<1 else .5-(q-1)*1.15
    return max(.03,min(1,t))
SC={}
for i in range(N):
    for j in range(M):
        t=score(i+.5,j+.5)+R.uniform(-.07,.07); SC[i,j]=R.uniform(.02,.34) if t<.3 else min(1,t)
high=lambda t:t>.58
Z=lambda t:.18+(t-.58)/.42*1.35
HOLE_B=(2,2)                                   # where Chip's blue piece came from
HOLE_R=max((k for k in SC if SC[k]>.84),key=lambda k:SC[k]*2-max(SC.get((k[0]-1,k[1]),0),0)*1.2-SC.get((k[0],k[1]-1),0)*1.2-.12*(k[0]-k[1]))     # and the red one: hot, with nothing tall in front
flat=[k for k in SC if not high(SC[k])]; up=sorted((k for k in SC if high(SC[k])),key=lambda k:-(k[0]*ct+k[1]*st))
print(len(flat),'flat',len(up),'high | near scale',round(F/D0),'red piece from',HOLE_R,round(SC[HOLE_R],2))

# ------------------------------------------------------------------ three doctors by the far wall. They gave the label for the scan and nothing else.
COAT,CSH,CLN='#fffaf6','#d9cff0','#b7a8dc'
def inside(shape,*draw):
    cp=s.clip(f'<path d="{shape}"/>' if shape[0]=='M' else shape); s.raw(f'<g clip-path="{cp}">'); [s.path(d,q) for d,q in draw]; s.raw('</g>')
def sleeve(d,back=False): s.path(d,stroke=CLN,sw=39); s.path(d,stroke=CSH if back else COAT,sw=33)
def doctor(u,v,skin,hair,style,top,legs,pose,shoes,k=4.25,flip=False,gaze=(-4,4)):
    x,y=P(u,v); K=k*scale(u,v)/420; sd=mix(skin,'#7a1f3a',.26); hd=darken(hair,.35); hl=lighten(hair,.3); td=darken(top,.25)
    s.poly([(x-46*K,y+3),(x+50*K,y+3),(x+150*K,y+34*K),(x+44*K,y+40*K)],'#4a1230',opacity=.4)
    with s.at(x,y,K,0,flip):
        for a,q in ((-37,legs),(5,darken(legs,.25))): s.rect(a,-126,32,118,q)
        s.path('M-44 -14h38v14q-22 5 -44 0q0 -10 6 -14Z',shoes); s.path('M4 -14h38q6 4 6 14q-22 5 -44 0Z',darken(shoes,.25))
        C='M-30 -276C-58 -272 -70 -258 -72 -230L-80 -86Q0 -70 80 -86L72 -230C70 -258 58 -272 30 -276Z'
        s.path(C,COAT); inside(C,('M34 -280C30 -210 52 -150 44 -60H100V-280Z',CSH))
        s.path('M-21 -278H21L2 -178H-2Z',top); s.path('M6 -278H21L2 -178Z',td); s.path('M0 -180V-76',stroke=CLN,sw=5)
        s.path('M-22 -279L-42 -254L-26 -240L-34 -230L-1 -176L-3 -186Z','#ffffff',stroke=CLN,sw=3); s.path('M22 -279L42 -254L26 -240L34 -230L1 -176L3 -186Z','#ece4fa',stroke=CLN,sw=3)
        s.rect(-56,-150,30,34,'none',r=4,stroke=CLN,sw=4); s.rect(28,-150,30,34,'none',r=4,stroke=CLN,sw=4)
        s.raw('<g transform="translate(0 7)">')
        if style=='long': H='M-51 -345C-58 -412 58 -412 51 -345C53 -326 55 -312 50 -300C30 -292 -30 -292 -50 -300C-55 -312 -53 -326 -51 -345Z'; s.path(H,hair); inside(H,('M24 -420C60 -380 40 -320 44 -280H80V-420Z',hd))
        s.path('M-16 -306H16V-285Q0 -266 -16 -285Z',sd)
        if style=='puff':
            s.circle(2,-408,36,hair); inside('<circle cx="2" cy="-408" r="36"/>',('M14 -450C40 -420 34 -390 20 -370H60V-450Z',hd)); s.path('M-20 -414a24 24 0 0 1 18 -20',stroke=hl,sw=6)
        s.circle(-42,-342,10,skin); s.circle(42,-342,10,sd)
        H='M-41 -356C-41 -398 41 -398 41 -356C43 -318 26 -298 0 -298S-43 -318 -41 -356Z'; s.path(H,skin); inside(H,('M46 -380C32 -330 14 -308 -20 -300L10 -290H50Z',sd))
        if style=='puff': s.path('M-43 -350C-48 -400 48 -400 43 -350C38 -372 22 -384 0 -384S-38 -372 -43 -350Z',hair); s.path('M-33 -366q8 -10 18 -13',stroke=hl,sw=5); s.path('M-25 -386Q0 -396 27 -386',stroke='#ffcb3d',sw=9)
        if style=='long': s.path('M-44 -338C-52 -404 52 -404 44 -338C40 -362 28 -374 12 -378C-6 -366 -30 -364 -44 -338Z',hair); s.path('M-34 -372q12 -16 30 -17',stroke=hl,sw=6)
        if style=='bald':
            B='M-43 -346C-46 -340 -46 -304 -30 -290C-14 -278 14 -278 30 -290C46 -304 46 -340 43 -346C36 -326 24 -324 0 -324S-36 -326 -43 -346Z'; s.path(B,hair); inside(B,('M20 -350C30 -320 20 -290 0 -276H60V-350Z',mix(hair,hd,.55)))
            s.path('M-45 -350q-6 -14 2 -26M45 -350q6 -14 -2 -26',stroke=hair,sw=10); s.path('M-22 -378a26 26 0 0 1 16 -7',stroke='#ffffff',sw=6,opacity=.7)
        gx,gy=gaze; ey=-348
        for a in (-16,16): s.ellipse(a,ey,10.5,12.5,'#ffffff'); s.circle(a+gx,ey+gy,6.6,NIGHT); s.circle(a+gx-2,ey+gy-2.6,2.2,'#ffffff')
        s.path(f'M-28 {ey-19}q10 -9 20 -4M28 {ey-19}q-10 -9 -20 -4',stroke=hd if style!='bald' else '#8f88a8',sw=5)
        if style=='bald': [s.circle(a,ey,16,'none',stroke='#3d0a22',sw=4) for a in (-17,17)]; s.line(-2,ey,2,ey,'#3d0a22',4)
        s.ellipse(-27,-327,7,5,'#ff7f8f',opacity=.75); s.ellipse(27,-327,7,5,'#ff7f8f',opacity=.6)
        mouth='#7a1f3a'
        if pose=='board': s.ellipse(-2,-314,8,9.5,mouth); s.ellipse(-2,-309,5,4,'#ff8fa8')
        if pose=='cheeks': s.ellipse(0,-315,9,11,mouth); s.ellipse(0,-309,6,5,'#ff8fa8')
        if pose=='mug': s.path('M-9 -311q9 7 18 0',stroke=mouth,sw=5)
        s.raw('</g>')
        if pose=='board':
            sleeve('M62 -240Q96 -196 60 -164L30 -160',True); s.rect(-46,-226,76,92,'#8a4b2a',r=7); s.rect(-39,-214,62,74,'#fff3da',r=4); s.rect(-22,-233,28,16,'#ffcb3d',r=5); [s.rect(-31,-204+j*14,46 if j%3 else 30,6,'#e0a3b8' if j else '#e23a45',r=3) for j in range(5)]
            sleeve('M-62 -240Q-98 -190 -58 -164L-40 -166'); s.circle(-36,-170,14,skin); s.circle(32,-164,14,sd)
        if pose=='mug':
            sleeve('M62 -240Q88 -190 74 -140',True); s.circle(73,-126,14,sd)
            s.rect(-76,-262,40,42,'#3ec9d6',r=7); s.rect(-46,-262,10,42,'#22929f',r=4); s.path('M-76 -252q-18 0 -16 12q2 12 16 10',stroke='#3ec9d6',sw=7); s.ellipse(-56,-262,20,5,'#6b3a22'); s.path('M-62 -274q-8 -8 0 -16M-48 -274q-8 -8 0 -16',stroke='#ffffff',sw=4,opacity=.75)
            sleeve('M-62 -240Q-108 -200 -78 -196L-60 -222'); s.circle(-54,-228,14,skin)
        if pose=='cheeks':
            sleeve('M62 -240Q104 -214 70 -270L48 -302',True); sleeve('M-62 -240Q-104 -214 -70 -270L-48 -302')
            for sx,q in ((-1,skin),(1,sd)): s.circle(sx*41,-314,13.5,q); s.line(sx*38,-316,sx*32,-334,q,10); s.line(sx*46,-318,sx*43,-336,q,10)
SD=WU-.75
doctor(SD,11.66,'#8d5a3b','#2a1230','puff','#2cc3cf','#1c6f86','board','#3d0a22')
doctor(SD,8.62,'#f1c19b','#cfc8dd','bald','#ffcb3d','#6a4a8c','mug','#3d0a22',k=4.4)
doctor(SD,5.85,'#c68642','#7a2f2a','long','#ff8fb8','#ff8fb8','cheeks','#ffffff',k=4.15)

# ------------------------------------------------------------------ the puzzle
T=.2
quad([(-.25,-.55,-T),(N+.1,-.55,-T),(N+.1,0,-T),(0,0,-T),(0,M,-T),(-.25,M,-T)],'#5c1a33',opacity=.45)
quad([(0,0,0),(0,M,0),(0,M,-T),(0,0,-T)],'#ffe6c2'); quad([(0,0,0),(N,0,0),(N,0,-T),(0,0,-T)],'#e0a77c')
for nm,ok in (('far',lambda k:k<74),('near',lambda k:k>=74)): s.defs.append(f'<g id="{s._uid}{nm}">'+''.join(f'<path id="{s._uid}p{i}x{j}" d="{mini(outline(i,j))}"/>' for i,j in flat if ok(scale(i,j)))+'</g>')
s.raw('<g>'+''.join(f'<use href="#{s._uid}p{i}x{j}" fill="{cmap(SC[i,j])}"/>' for i,j in flat)+'</g>')

# ------------------------------------------------------------------ the tissue picture that runs across all pieces: little tubes (rings of cells) and a few round tufts
def scatter(n,r0,r1,ok,taken,gap):
    out=[]
    for _ in range(n):
        r=R.uniform(r0,r1); u,v=R.uniform(r+.05,N-r-.05),R.uniform(r+.05,M-r-.05)
        if ok(u,v,r) and all(math.hypot(u-a,v-b)>r+q+gap for a,b,q in taken): taken.append((u,v,r)); out.append((u,v,r))
    return out
calm=lambda u,v,r: score(u,v)<.36 and all(score(u+a*r*1.3,v+b*r*1.3)<.44 for a,b in ((1,0),(-1,0),(0,1),(0,-1)))
TK=[]; tufts=scatter(400,.62,.8,calm,TK,.9)[:9]; TK=[k for k in tufts]; tubes=scatter(5200,.25,.42,calm,TK,.07)
s.path(''.join(ring(u,v,r) for u,v,r in tubes),'#ff8fd6',opacity=.33); s.path(''.join(ring(u,v,r*.46) for u,v,r in tubes),'#cfe6ff',opacity=.62)
s.path(''.join(ring(u,v,r) for u,v,r in tufts),'#cfe6ff',opacity=.5); s.path(''.join(ring(u,v,r*.8) for u,v,r in tufts),'#c06bd6',opacity=.75)
bands={}
def nuc(u,v,w=.075): k=scale(u,v)*w; bands.setdefault(round(k),[]).append(P(u,v))
for u,v,r in tubes:
    n=max(5,round(r*21)); o=R.random()*6; [nuc(u+cos(o+2*pi*q/n)*r*.74,v+sin(o+2*pi*q/n)*r*.74) for q in range(n)]
for u,v,r in tufts:
    for _ in range(26): a,q=R.random()*2*pi,math.sqrt(R.random())*r*.68; nuc(u+cos(a)*q,v+sin(a)*q,.085)
for w,L in sorted(bands.items()): s.path(''.join(f'M{fmt(q)}h.1' for q in L),stroke='#2a1a78',sw=max(3,w),opacity=.8)
for nm,w1,w2,dy in (('far',1.4,1.9,1.4),('near',2.4,2.9,2.1)): s.raw(f'<g transform="translate(.8 {dy})"><use href="#{s._uid}{nm}" fill="none" stroke="#bcd6ff" stroke-width="{w1}" opacity=".5"/></g><use href="#{s._uid}{nm}" fill="none" stroke="#1a2b88" stroke-width="{w2}"/>')

# ------------------------------------------------------------------ the patch that scored high: pieces rise and glow
def poly_cells(n,box,seed,keep=None):
    """organic cells: Voronoi polygons with soft corners in the unit square. Returns [(centre, corners)]"""
    q=random.Random(seed); pts=[]; a,b=box; tries=0; dmin=(b-a)/math.sqrt(n)*.86
    while len(pts)<n*3 and tries<9000:
        tries+=1; x,y=q.uniform(a-.25,b+.25),q.uniform(a-.25,b+.25)
        if all(math.hypot(x-g,y-h_)>dmin for g,h_ in pts): pts.append((x,y))
    out=[]
    for i,(x,y) in enumerate(pts):
        if not(a<x<b and a<y<b): continue
        pol=[(a,a),(b,a),(b,b),(a,b)]
        for j,(g,h_) in enumerate(pts):
            if i==j: continue
            mx,my,nx,ny=(x+g)/2,(y+h_)/2,g-x,h_-y; f=lambda p:(p[0]-mx)*nx+(p[1]-my)*ny; new=[]
            for k in range(len(pol)):
                A,B=pol[k],pol[(k+1)%len(pol)]; fa,fb=f(A),f(B)
                if fa<=0: new.append(A)
                if fa*fb<0: t=fa/(fa-fb); new.append((A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t))
            pol=new
        if len(pol)>2: out.append(((sum(g for g,_ in pol)/len(pol)*.6+x*.4,sum(h_ for _,h_ in pol)/len(pol)*.6+y*.4),pol))
    return out
def soft(pol,cen,k,pr):
    """closed curve through the edge middles of a polygon, shrunk to k"""
    q=[(cen[0]+(x-cen[0])*k,cen[1]+(y-cen[1])*k) for x,y in pol]; m=[((a[0]+b[0])/2,(a[1]+b[1])/2) for a,b in zip(q,q[1:]+q[:1])]
    return f'M{fmt(pr(*m[-1]))}'+''.join(f'Q{fmt(pr(*a))} {fmt(pr(*b))}' for a,b in zip(q,m))+'Z'
def hole(i,j):
    o=outline(i,j); cp=s.clip(f'<path d="{o}"/>'); s.path(o,'#3a0d2a'); s.raw(f'<g clip-path="{cp}"><g transform="translate(0 {f1(.13*scale(i,j))})">'); s.path(o,'#8d3433'); s.raw('</g></g>'); s.path(o,stroke='#16267e',sw=2.6)
hole(*HOLE_B); hole(*HOLE_R)
gx,gy=P(CU,CV); cp=s.clip(f'<path d="M{fmt(P(0,0))}L{fmt(P(N,0))}L{fmt(P(N,M))}L{fmt(P(0,M))}Z"/>'); s.raw(f'<g clip-path="{cp}">'); s.ellipse(gx,gy+6,470,215,glow('#ffd3e6',.95,mid=.62)); s.raw('</g>')
TOPZ=lambda i,j: Z(SC[i,j]) if (i,j) in SC and high(SC[i,j]) and (i,j)!=HOLE_R else 0
def curve(L,n=5):
    cub=lambda p0,p1,p2,p3:[tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c_+t**3*d for a,b,c_,d in zip(p0,p1,p2,p3)) for t in [k/n for k in range(1,n+1)]]
    return L if len(L)==2 else L[:2]+cub(*L[1:5])+cub(*L[4:8])+[L[8]]
def riser(i,j,t):
    z,col=Z(t),cmap(t)
    for o,zn in ((curve(vpts(i,j))[::-1],TOPZ(i-1,j)),(curve(hpts(i,j)),TOPZ(i,j-1))):      # the two sides that face us
        if zn>=z: continue
        runs=[]
        for a,b in zip(o,o[1:]):
            A,B=P(*a),P(*b)
            if B[0]>A[0]+.02:
                sd='l' if B[1]>A[1] else 'r'
                if runs and runs[-1][0]==sd and runs[-1][1][-1]==a: runs[-1][1].append(b)
                else: runs.append((sd,[a,b]))
        for sd,q in (runs if o[0][0]==o[-1][0] else runs[::-1]):
            cc=mix(darken(col,.14),'#c4164a',.2) if sd=='l' else mix(darken(col,.34),'#8a0f45',.28)
            s.path('M'+'L'.join(fmt(P(u,v,zn)) for u,v in q)+'L'+'L'.join(fmt(P(u,v,z)) for u,v in q[::-1])+'Z',cc,stroke=cc,sw=1)
    s.path(outline(i,j,z),col,stroke=lighten(col,.45),sw=2.4)
    cells=poly_cells(6,(.03,.97),(i*31+j)%9); pr=lambda a,b:P(i+a,j+b,z)
    s.path(''.join(soft(p,m,.86,pr) for m,p in cells),lighten(col,.42)); s.path(''.join(f'M{fmt(pr(*m))}h.1' for m,p in cells),stroke=mix(darken(col,.45),'#7a0a3a',.55),sw=round(scale(i,j)*.105,1))
s.path(''.join(outline(i,j,0,lambda u,v:P(u+.34*Z(SC[i,j]),v-.16*Z(SC[i,j]))) for i,j in up if min(TOPZ(i+1,j),TOPZ(i,j-1),TOPZ(i+1,j-1))<Z(SC[i,j])-.5 and (i,j)!=HOLE_R),'#2a1147',opacity=.3)
s.path(''.join(outline(i,j,.12) for i,j in up if (i,j)!=HOLE_R and TOPZ(i-1,j)>.3 and TOPZ(i,j-1)>.3),'#a3123a')      # no floor may shine through between the columns
s.circle(1209,349,8,'#a3123a')      # one last chink between four columns
for i,j in up:
    if (i,j)!=HOLE_R: riser(i,j,SC[i,j])
# ------------------------------------------------------------------ Chip compares a high scorer with a low scorer
BX,BY,BS=592,510,312; YEL='#ffcb3d'
def big(i,j,cx,cy,size,rot,kind):
    """a piece in Chip's hand, seen from the front: the very shape that is missing from the floor"""
    pr=lambda u,v:((u-i-.5)*size,-(v-j-.5)*size); o=outline(i,j,pr=pr); cp=s.clip(f'<path d="{o}"/>')
    with s.at(cx,cy,1,rot):
        s.raw('<g transform="translate(9 13)">'); s.path(o,NIGHT,opacity=.3); s.raw('</g>')
        s.raw('<g transform="translate(4 7)">'); s.path(o,'#d99a72',stroke='#d99a72',sw=8); s.raw('</g>'); s.path(o,'#fff0d6',stroke='#fff0d6',sw=8)
        s.raw(f'<g clip-path="{cp}">'); q=random.Random(3); at=lambda a,b:((a-.5)*size,-(b-.5)*size)
        if kind=='high':
            s.rect(-size,-size,2*size,2*size,'#e8152f')
            for (m,p) in poly_cells(30,(-.3,1.3),4):
                s.path(soft(p,m,.88,at),'#ff7468'); s.path(soft(p,(m[0]-.02,m[1]+.03),.55,at),'#ffa598'); x,y=at(*m); s.circle(x,y,size*.044,'#6a0a34')
        else:
            s.rect(-size,-size,2*size,2*size,'#2b5fe6')
            for k in range(9): y=-size*.95+k*size*.24; s.path(f'M{-size} {f1(y)}q{f1(size*.25)} {f1(size*.1)} {f1(size*.5)} 0t{f1(size*.5)} 0t{f1(size*.5)} 0t{f1(size*.5)} 0',stroke='#4a86ff',sw=size*.045)
            for a,b,r in ((.27,.68,.25),(.76,.36,.27),(.2,.12,.17),(.82,.93,.18),(-.12,.4,.14),(.5,-.12,.15),(1.14,.62,.12)):
                x,y=at(a,b); s.circle(x,y,r*size,'#8f8bf0'); s.circle(x,y,r*size*.5,'#d9ebff'); n=max(6,round(r*40)); [s.circle(x+cos(2*pi*g/n+a)*r*size*.75,y+sin(2*pi*g/n+a)*r*size*.75,size*.035,'#2a1a78') for g in range(n)]
        s.raw('</g>'); s.path(o,stroke='#ffffff',sw=3,opacity=.55)
def deerstalker(x,y,size,rot=0):
    """the searcher's cap, in crimson check, with the ear flaps tied up"""
    q1,q2,q3='#e2364f','#a81d3c','#ff9db6'; D='M-74 -98C-82 -176 -40 -200 0 -200C40 -200 82 -176 74 -98Z'
    with s.at(x,y,size/200,rot):
        cp=s.clip(f'<path d="{D}"/>'); s.path(D,q1); s.raw(f'<g clip-path="{cp}">')
        for a in (-58,-20,20,58): s.path(f'M{a*.35:.0f} -204Q{a*1.15:.0f} -160 {a*1.12:.0f} -92',stroke=q3,sw=5); s.path(f'M{a*.35+9:.0f} -204Q{a*1.15+11:.0f} -160 {a*1.12+12:.0f} -92',stroke=q2,sw=8)
        for b in (-172,-138,-108): s.path(f'M-90 {b+10}Q0 {b-14} 90 {b+10}',stroke=q3,sw=5); s.path(f'M-90 {b+19}Q0 {b-5} 90 {b+19}',stroke=q2,sw=8)
        s.path('M30 -210C50 -170 48 -130 40 -90H100V-210Z','#5a0f2e',opacity=.32); s.raw('</g>')
        s.path('M-80 -96C-98 -130 -82 -172 -30 -196C-34 -164 -52 -132 -54 -96Z',lighten(q1,.12)); s.path('M80 -96C98 -130 82 -172 30 -196C34 -164 52 -132 54 -96Z',q2); s.path('M-78 -112C-84 -138 -70 -162 -46 -178',stroke='#ffc3cf',sw=6)
        s.path('M-4 -198C-22 -222 -50 -220 -46 -204C-44 -190 -20 -190 -4 -198Z','#3ec9d6'); s.path('M4 -198C22 -222 50 -220 46 -204C44 -190 20 -190 4 -198Z','#2395a5'); s.path('M-3 -196L-20 -176M3 -196L18 -174',stroke='#2395a5',sw=8); s.circle(0,-198,9,'#8fe9ee')
        s.path('M-104 -92C-70 -122 70 -122 104 -92C70 -74 -70 -74 -104 -92Z',q2); s.path('M-104 -92C-70 -122 70 -122 104 -92C66 -100 -66 -100 -104 -92Z',q1); s.path('M-70 -104Q-40 -110 -10 -111',stroke='#ffc3cf',sw=5)
RP=(872,304); RS=150
s.circle(*RP,225,glow('#ffe9a0',.55,mid=.6))
def star(r1,r2,n,col,rot=0,dx=0,dy=0): s.poly([(RP[0]+dx+(r1 if g%2==0 else r2)*cos(pi*g/n+rot),RP[1]+dy+(r1 if g%2==0 else r2)*sin(pi*g/n+rot)) for g in range(2*n)],col)
star(172,132,15,'#f39a1e',.1,3,7); star(172,132,15,'#ffc52e',.1); star(146,112,15,'#fff0a6',.1)
fx=BY+BS*.825; s.ellipse(BX+34,fx+2,176,25,'#141a5c',opacity=.42)
LEAN=5; bk=BS/200; body=lambda x,y:(BX+bk*(x*cos(rad_(LEAN))-y*sin(rad_(LEAN))),BY+bk*(x*sin(rad_(LEAN))+y*cos(rad_(LEAN))))
def leg(hx,kx_,ky_,fx_,fy_,rot,sg):
    """one leg from the hip hx, bent at the knee, with a shoe turned by rot"""
    a,b=body(hx,94); s.path(f'M{f1(a)} {f1(b)}Q{f1(kx_)} {f1(ky_)} {f1(fx_)} {f1(fy_)}',stroke=darken(YEL,.12),sw=17*bk)
    with s.at(fx_,fy_,bk,rot,sg<0): s.path('M-20 12a24 22 0 0 1 48 0Z','#e23a45'); s.path('M-10 1q6 -8 16 -8' if sg>0 else 'M20 3q-6 -9 -16 -10',stroke='#ff8a94',sw=5); s.rect(-22,9,52,9,'#97243a',r=4)
leg(-38,526,710,522,742,0,-1); leg(38,676,694,662,738,-20,1)
k0=len(s.out); s.chip(BX,BY,BS,pose='stand',mood='wow',color=YEL,arms=False,look=(6,-5),shadow=False,rotate=LEAN); assert 'stroke-width="17"' in s.out[k0+1]; del s.out[k0+1:k0+7]      # own legs above, so drop the standing ones
deerstalker(BX,BY,BS,LEAN)
LH,RH=(290,612),(815,392)
s.arm(*body(-94,18),BX-BS*.72,BY+BS*.42,*LH,BS,YEL); s.arm(*body(94,18),BX+BS*.80,BY+BS*.22,*RH,BS,YEL)
big(*HOLE_R,*RP,RS,10,'high'); big(*HOLE_B,222,548,RS,-9,'low')
s.glove(*RH,BS); s.glove(*LH,BS)

# ------------------------------------------------------------------ one tag, tied to the corner of the whole puzzle
ex,ey=P(.42,.42); kx,ky=516,875
s.ellipse(ex,ey,19,12,'#8a4b12'); s.ellipse(ex,ey-2,17,10,'#ffcb3d'); s.ellipse(ex,ey-2,8,4.6,'#3a0d2a')
with s.at(290,883,1,-4):
    T_='M-258 -80H204L258 -34V42L204 86H-258a14 14 0 0 1 -14 -14V-66a14 14 0 0 1 14 -14Z'
    s.raw('<g transform="translate(9 14)">'); s.path(T_,NIGHT,opacity=.32); s.raw('</g><g transform="translate(3 7)">'); s.path(T_,'#e0b98a'); s.raw('</g>'); s.path(T_,'#fff3da')
    s.path('M-258 -80H204L258 -34V-26H-272V-66a14 14 0 0 1 14 -14Z','#c42742',stroke='#c42742',sw=2); s.circle(226,8,21,'#ffcb3d'); s.circle(226,8,11,'#7a2233')
    s.label(-30,-53,'one label for the whole scan',size=33,color='#ffffff'); s.label(-30,6,'kidney cancer,',size=49,color=INK,weight=800); s.label(-30,55,'clear cell type',size=49,color=INK,weight=800)

# the cord: from the corner of the puzzle to the tag
s.path(f'M{f1(ex)} {f1(ey)}C{f1(ex-60)} {f1(ey+52)} 640 {f1(ey+46)} 600 {f1(ey-6)}S540 {f1(ky-30)} {kx} {ky}',stroke='#7a2233',sw=11,opacity=.45); s.path(f'M{f1(ex)} {f1(ey-2)}C{f1(ex-60)} {f1(ey+44)} 640 {f1(ey+38)} 600 {f1(ey-14)}S540 {f1(ky-38)} {kx} {ky-2}',stroke='#fff0c4',sw=8)

# ------------------------------------------------------------------ the marker that nobody used
s.path('M1108 894C1130 924 1190 938 1262 922L1590 850C1604 842 1604 806 1590 800L1190 868Z','#5c1a33',opacity=.42)
with s.at(1344,790,.95,-11):
    s.path('M-262 -22C-250 -48 -150 -50 -132 -28C-118 2 -120 42 -134 60C-160 74 -240 74 -258 60C-272 34 -272 4 -262 -22Z','#ff8fb8'); s.path('M-264 42C-230 58 -160 58 -126 36C-124 46 -128 54 -134 60C-160 74 -240 74 -258 60Z','#d95f91'); s.path('M-250 -14q26 -14 50 -14',stroke='#ffc4da',sw=8)
    s.path('M82 -52H196C226 -48 240 -26 240 0S226 48 196 52H82a10 10 0 0 1 -10 -10V-42a10 10 0 0 1 10 -10Z','#3ec9d6'); s.path('M72 18C130 28 200 26 238 12C234 34 220 49 196 52H82a10 10 0 0 1 -10 -10Z','#2395a5'); s.path('M96 -34H186',stroke='#b8f4f4',sw=9); s.rect(96,-68,112,20,'#1f7f90',r=9); s.rect(96,-68,112,8,'#5fdbe4',r=4); s.rect(84,-64,24,26,'#1f7f90',r=6)
    for g in range(4): s.line(122+g*22,-14,122+g*22,24,'#2395a5',6)
    s.rect(-200,-46,276,92,'#fff8ef',r=20); s.path('M-200 12C-100 28 10 28 76 12V46H-180a20 20 0 0 1 -20 -20Z','#ddd0ee'); s.rect(22,-46,34,92,'#3ec9d6'); s.path('M22 21Q40 21 56 18V46H22Z','#2395a5')
    for sx in (-1,1): s.path(f'M{-72+sx*34-14} -8q14 13 28 0',stroke=NIGHT,sw=7)
    s.ellipse(-72-52,12,12,8,'#ff9fb8'); s.ellipse(-72+52,12,12,8,'#ff9fb8'); s.ellipse(-72,16,7,8,'#7a1f4a')
    N_='M-176 -58C-150 -64 -146 40 -172 52C-196 60 -214 40 -214 0S-198 -54 -176 -58Z'                                                       # nightcap: brim, then the floppy cone
    CO='M-196 -52C-236 -66 -286 -50 -300 -4C-306 16 -300 34 -292 44C-274 20 -246 14 -206 44Z'; cp=s.clip(f'<path d="{CO}"/>'); s.path(CO,'#e2364f'); s.raw(f'<g clip-path="{cp}">'); [s.path(f'M{-226-g*30} -80C{-214-g*30} -30 {-218-g*26} 10 {-212-g*34} 60',stroke='#fff0d6',sw=11) for g in range(4)]; s.path('M-310 40C-280 0 -240 4 -200 24V70H-310Z','#5a0f2e',opacity=.28); s.raw('</g>'); s.path(N_,'#fff8ef'); s.path('M-186 52C-160 50 -152 0 -156 -30C-146 0 -148 42 -172 52Z','#d3c4e8'); s.circle(-292,52,19,'#fff8ef'); s.path('M-302 66a19 19 0 0 0 28 -10',stroke='#d3c4e8',sw=6)
for x,y,z,w in ((1262,716,17,8),(1296,668,23,10),(1344,610,31,12)): s.path(f'M{x-z*.62} {y-z*.6}H{x+z*.62}L{x-z*.62} {y+z*.6}H{x+z*.62}',stroke='#5c1a33',sw=w+7,opacity=.35); s.path(f'M{x-z*.62} {y-z*.6}H{x+z*.62}L{x-z*.62} {y+z*.6}H{x+z*.62}',stroke='#fff0c4',sw=w)

# ------------------------------------------------------------------ words
def pill(x,y,text,col,size=42):
    w=text_w(text,size,800)+50; h=size*1.6; s.rect(x-w/2+4,y-h/2+7,w,h,NIGHT,r=h/2,opacity=.3); s.rect(x-w/2,y-h/2,w,h,'#fff6e2',r=h/2); s.label(x,y-1,text,size=size,color=col,weight=800); return w
pill(864,158,'high score','#c20f2b'); pill(222,386,'low score','#1c39ad'); pill(1330,934,'no outline given',INK)
s.save('/home/user/sky-book/art/harvard-mahmood-1.svg')
