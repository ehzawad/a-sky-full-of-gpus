import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A straw beehive in a garden, cut open. Every comb is ONE job copied into very many six-sided rooms:
# the same robot in each room, a moment earlier or later. Chip, one GPU, holds the light strands of a whole comb
# in one hand and puts a different robot into a sample room with the other.
s=Scene('georgia-tech-garg-2','mint-morning',title='A hive of practice rooms for robots',
  desc='A giant straw beehive in a garden is cut open. Three big honeycombs hang inside, full of six-sided rooms that get smaller towards the edges. In the first comb every room has the same robot arm lifting a cube, in the second the same four-legged robot walks, in the third two arms fold a shirt. Chip stands at the bottom, lights up the whole first comb and swaps the robot in a sample room.')
c=s.c; INK=c.ink; cos,sin,PI=math.cos,math.sin,math.pi
R=random.Random(4)
ORA,NAVY,PINK,YEL,BLUE='#ff7a2f','#2b3f9e','#ff7fa0','#ffd23f','#3a6ff7'

# ------------------------------------------------------------------ helpers
def lerp(a,b,t): return a+(b-a)*t
def fade(col,o1,o2,mid=None,cx=.5,cy=.5,r=.5):
    i=s._id('f'); m=f'<stop offset="{mid[0]}" stop-color="{col}" stop-opacity="{mid[1]}"/>' if mid else ''
    s.defs.append(f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}"><stop offset="0" stop-color="{col}" stop-opacity="{o1}"/>{m}<stop offset="1" stop-color="{col}" stop-opacity="{o2}"/></radialGradient>'); return f'url(#{i})'
def lfade(col,o1,o2,x1=0,y1=0,x2=0,y2=1):
    i=s._id('l'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o1}"/><stop offset="1" stop-color="{col}" stop-opacity="{o2}"/></linearGradient>'); return f'url(#{i})'
def symbol(i,fn):
    """draw once, keep it in the defs, place copies with use"""
    n=len(s.out); fn(); b=''.join(s.out[n:]); del s.out[n:]; s.defs.append(f'<g id="gg2{i}">{b}</g>')
def use(i,x,y,k=1,rot=0,flip=False): s.raw(f'<use href="#gg2{i}" transform="translate({f1(x)} {f1(y)})'+(f' rotate({f1(rot)})' if rot else '')+(f' scale({-k if flip else k} {k})' if k!=1 or flip else '')+'"/>')
def ik(S,W,l1,l2,up=1):
    """the bend point of a two-part arm from S to W"""
    dx,dy=W[0]-S[0],W[1]-S[1]; D=math.hypot(dx,dy); d=min(D,l1+l2-.01); a=(l1*l1-l2*l2+d*d)/(2*d); h=math.sqrt(max(0,l1*l1-a*a)); ux,uy=dx/D,dy/D
    return S[0]+a*ux+up*h*uy,S[1]+a*uy-up*h*ux
def bone(a,b,w,col):
    s.line(*a,*b,darken(col,.22),w); s.line(a[0]-w*.08,a[1]-w*.13,b[0]-w*.08,b[1]-w*.13,col,round(w*.72,1))
def line_(pts): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)

# ------------------------------------------------------------------ the robots, drawn for a room of radius 100
def arm(S,W,cube,grip,col=ORA,base=NAVY,cubecol='#ff4f7b',l1=62,l2=60,shadow=True):
    E=ik(S,W,l1,l2)
    if shadow: s.ellipse(6,73,66,7,'#0a5a50',opacity=.28)
    s.path(f'M{S[0]-27} 73Q{S[0]-27} 44 {S[0]-12} 42H{S[0]+12}Q{S[0]+27} 44 {S[0]+27} 73Z',base); s.path(f'M{S[0]+4} 42H{S[0]+12}Q{S[0]+27} 44 {S[0]+27} 73H{S[0]+10}Z',darken(base,.3))
    bone(S,E,21,col); bone(E,W,17,col)
    for p,r in ((S,13.5),(E,12),(W,9.5)): s.circle(*p,r,base); s.circle(p[0]-.8,p[1]-.8,r*.42,YEL)
    g=21 if grip else 28; s.rect(W[0]-g-4,W[1]+7,2*g+8,9,base,r=4)
    if cube is not None:
        x,y=W[0],cube; s.rect(x-18,y-18,36,36,cubecol,r=4); s.rect(x+7,y-18,11,36,darken(cubecol,.25),r=3); s.rect(x-13,y-13,14,5,lighten(cubecol,.5),r=2.5)
    for sx in (-1,1): s.rect(W[0]+sx*g-4,W[1]+10,8,27,base,r=3.5)
for k,(cy,g,wx) in enumerate(((55,0,36),(55,1,36),(16,1,36),(-20,1,30))): symbol(f'l{k}',lambda:arm((-46,32),(wx,cy-38),cy,g))
def dog(p):
    s.ellipse(0,73,64,6,'#081a4a',opacity=.35); HY,FY=6,68
    for near in (0,1):
        for hx,off in (((-34,.5),(36,0)) if near==0 else ((-44,0),(26,.5))):
            t=2*PI*(p+off); fx=hx+20*cos(t); fy=FY-max(0,sin(t))*20; K=ik((hx,HY),(fx,fy),37,36,-1); col=PINK if near else '#b83c73'
            s.path(f'M{f1(hx)} {HY}L{f1(K[0])} {f1(K[1])}L{f1(fx)} {f1(fy)}',stroke=col,sw=13); s.circle(fx,fy,8.5,YEL if near else '#c98a1f')
    s.path('M-56 -14Q-74 -18 -72 -38',stroke=PINK,sw=8); s.circle(-72,-40,6.5,YEL)
    s.rect(-62,-24,106,42,'#d13f74',r=19); s.rect(-63,-28,106,38,PINK,r=18); s.path('M-46 -19H8',stroke='#ffc9d8',sw=5.5); s.rect(-38,-8,40,9,'#d13f74',r=4.5)
    s.rect(22,-60,58,44,'#d13f74',r=15); s.rect(20,-62,58,42,PINK,r=15); s.rect(36,-54,41,25,NIGHT,r=11); s.circle(49,-42,5,'#7bf5d6'); s.circle(66,-42,5,'#7bf5d6'); s.path('M34 -62L28 -76',stroke=PINK,sw=6); s.circle(27,-78,5.5,YEL)
for k in range(4): symbol(f'w{k}',lambda:dog(k/4+.06))
def fold(k):
    s.path('M-76 73L-54 38H54L76 73Z','#3b2a8f'); s.path('M-54 38H54L57 43H-57Z','#7a63e0')
    if k==0: s.path('M-18 -12Q0 2 18 -12L54 8L42 30L30 22V64H-30V22L-42 30L-54 8Z',YEL); s.path('M18 -12L54 8L42 30L30 22V64H14V-2Z','#e0a412')
    if k==1: s.path('M-18 -12Q0 2 18 -12L54 8L42 30L30 22V64H-30V-2Z',YEL); s.path('M18 -12L54 8L42 30L30 22V64H14V-2Z','#e0a412'); s.path('M-30 -4L2 14L-6 34L-14 28V64H-30Z','#fff0a8')
    if k==2: s.path('M-18 -12Q0 2 18 -12L30 -4V64H-30V-4Z',YEL); s.path('M-30 -4L-4 14L-10 32L-14 28V64H-30Z','#fff0a8'); s.path('M30 -4L4 14L10 32L14 28V64H30Z','#e0a412')
    if k==3: s.rect(-33,28,66,39,'#c98a00',r=6); s.rect(-33,20,66,39,YEL,r=6); s.path('M-16 20Q0 36 16 20',stroke='#c98a00',sw=5)
    if k in (0,1): s.path('M4 22l3 7 8 1 -6 5 2 8 -7 -4 -7 4 2 -8 -6 -5 8 -1Z','#ff5a86')
    L=[(-52,10),(-2,20),(-26,58),(-28,26)][k]; R_=[(52,10),(52,10),(26,58),(28,26)][k]
    for S,W,u in (((-70,-52),L,1),((70,-52),R_,-1)):
        E=ik(S,W,50,50,u); bone(S,E,16,'#eef3ff'); bone(E,W,14,'#eef3ff'); s.circle(*S,11,'#ff5a86'); s.circle(*E,9.5,'#ff5a86'); s.circle(*W,9,'#ff5a86')
for k in range(4): symbol(f'f{k}',lambda:fold(k))

def flower(col,dk,mid,n=10):
    def f():
        for q,o,r in ((dk,PI/n,47),(col,0,50)):
            for k in range(n):
                a=2*PI*k/n+o; s.raw(f'<ellipse cx="{f1(r*.62)}" rx="{f1(r*.44)}" ry="{f1(r*.25)}" fill="{q}" transform="rotate({f1(math.degrees(a))})"/>')
        s.circle(1,2,18,darken(mid,.25)); s.circle(0,0,16.5,mid); s.path('M-9 -5A10 10 0 0 1 -2 -10',stroke=lighten(mid,.6),sw=4)
    return f
symbol('pk',flower('#ff7fa0','#d8476f','#ffd23f')); symbol('wh',flower('#ffffff','#cfd8f5','#ff9f1c')); symbol('or',flower('#ff9f1c','#d9700f','#ffe98a',9)); symbol('bl',flower('#5b8bff','#2f58d6','#ffd23f',9))
def leaf(x,y,l,a,col):
    with s.at(x,y,1,a): s.path(f'M0 0Q{l*.45} {-l*.30} {l} 0Q{l*.45} {l*.30} 0 0Z',col); s.path(f'M0 0Q{l*.45} {l*.30} {l} 0Z',darken(col,.2)); s.path(f'M{l*.1} 0H{l*.8}',stroke=lighten(col,.35),sw=3)
def grass(x0,x1,y,h,col,n):
    d=''
    for k in range(n):
        x=lerp(x0,x1,(k+.5)/n)+R.uniform(-6,6); g=h*R.uniform(.55,1); b=R.uniform(-14,14); d+=f'M{f1(x-8)} {y}Q{f1(x-3+b*.3)} {f1(y-g*.55)} {f1(x+b)} {f1(y-g)}Q{f1(x+5+b*.3)} {f1(y-g*.5)} {f1(x+8)} {y}Z'
    s.path(d,col)
# ------------------------------------------------------------------ the garden outside
s.sky('#1fc0b0','#a6f0d6','#fdf6c9','#fdf6c9')
s.rays(96,84,'#fffbd0',n=20,r=700,opacity=.3); s.sun(96,84,74,'#ffd23f')
s.cloud(1492,120,230,'#ffffff'); s.cloud(1330,34,150,'#ffffff')
s.cloud(262,46,140,'#ffffff')

for x,y,l,a,q in ((-6,300,92,-62,'#2fae7c'),(8,330,96,-20,'#1d8a66'),(44,262,84,-74,'#45c98d'),(1606,300,96,-118,'#2fae7c'),(1590,330,104,-160,'#1d8a66'),(1556,250,86,-104,'#45c98d'),(1500,190,70,-90,'#2fae7c')): leaf(x,y,l,a,q)
s.path('M18 262Q26 340 20 460M74 224Q70 280 40 330',stroke='#1d8a66',sw=9); s.path('M1584 250Q1576 340 1584 460M1530 196Q1536 260 1570 330',stroke='#1d8a66',sw=9)
use('pk',18,262,1.12,rot=8); use('wh',86,210,.74); use('or',1584,246,1.16,rot=12); use('pk',1524,186,.74,rot=5)

# ------------------------------------------------------------------ the hive: an open dome of straw coils
def dome(A,B,cx=800,cy=930,n=2.6,step=90):
    p=[]
    for k in range(step+1):
        t=PI-PI*k/step; p.append((cx+abs(cos(t))**(2/n)*(1 if cos(t)>0 else -1)*A,cy-abs(sin(t))**(2/n)*B))
    return p
OUT,IN=dome(846,988),dome(768,905)
INP=line_([(IN[0][0],1005)]+IN+[(IN[-1][0],1005)])+'Z'
s.path(INP,s.grad('#0f6a66','#0a4a50','#07343f'))
inside=s.clip(f'<path d="{INP}"/>'); s.raw(f'<g clip-path="{inside}">')
for k in range(15): y=60+k*66; s.path(f'M0 {y-90}Q800 {y+110} 1600 {y-90}',stroke='#0e5f62' if k<9 else '#0b4b54',sw=9)

# ------------------------------------------------------------------ the combs: a flat honeycomb wrapped round a hanging lobe, so the rooms shrink as it curves away
N=2.4
G=lambda p:p/(1+p**N)**(1/N); dG=lambda p:(1+p**N)**(-(1+1/N))
def outline(cx,cy,A,B0,B1,g=0): return f'M{cx-A-g} {cy}A{A+g} {B0+g} 0 0 1 {cx+A+g} {cy}A{A+g} {B1+g} 0 0 1 {cx-A-g} {cy}Z'
def comb(cx,cy,A,B0,B1,S,wax,side,wall,sym,lit):
    ku=A/S; Bv=lambda v:B0 if v<0 else B1
    nrm=lambda u,v:(u/ku,v/(Bv(v)/S))
    def F(u,v):
        px,py=nrm(u,v); r=math.hypot(px,py)
        if r<1e-6: return cx,cy
        g=G(r)/r; return cx+A*g*px,cy+Bv(v)*g*py
    # honey drips under the tip, then the wax itself
    for dx,l,w in ((-96,26,20),(-30,58,26),(38,34,20),(92,20,16)):
        yb=cy+B1*math.sqrt(1-(dx/A)**2)-6; s.path(f'M{f1(cx+dx-w)} {f1(yb-14)}Q{f1(cx+dx-w*.4)} {f1(yb+8)} {f1(cx+dx-w*.42)} {f1(yb+l)}A{f1(w*.42)} {f1(w*.42)} 0 0 0 {f1(cx+dx+w*.42)} {f1(yb+l)}Q{f1(cx+dx+w*.4)} {f1(yb+8)} {f1(cx+dx+w)} {f1(yb-14)}Z',lighten(wax,.1) if lit else darken(wax,.06))
    s.path(outline(cx,cy,A,B0,B1,13),darken(side,.3)); s.path(outline(cx-1,cy-2,A,B0,B1,8),wax)
    cells=[]
    for i in range(-14,15):
        for j in range(-24,25):
            u,v=1.5*i,3**.5*(j+(i%2)/2); rh=math.hypot(*nrm(u,v)); g=G(rh); x,y=F(u,v)
            if g>.968 or y<20: continue
            cells.append((g,i,j,u,v,rh))
    cols=[darken(side,.05),lighten(side,.5),darken(side,.10),darken(side,.28),darken(side,.38),darken(side,.2)]
    for g,i,j,u,v,rh in sorted(cells,reverse=True):
        hx=lambda q,du=0,dv=0:[F(u+du+q*cos(PI/3*k),v+dv+q*sin(PI/3*k)) for k in range(6)]
        o=hx(.90); ex,ey=nrm(u,v); L=math.hypot(ex,ey) or 1; sh=.2*min(1,L); b=hx(.68,-sh*ex/L,-sh*ey/L-.02)
        if g<.9:
            for k in range(6): s.poly([o[k],o[(k+1)%6],b[(k+1)%6],b[k]],cols[k])
        else: s.poly(o,side)
        s.poly(b,wall)
        if rh<1.75:                                                   # the robot follows the curve of the comb
            fr,ft=dG(rh),(G(rh)/rh if rh>1e-6 else 1); e1,e2=(ex/L,ey/L) if rh>1e-6 else (1,0); B=Bv(v)
            a=fr*e1*e1+ft*e2*e2; b_=(fr-ft)*e1*e2; d=fr*e2*e2+ft*e1*e1; k=S/100*.88; x,y=F(u,v)
            s.raw(f'<use href="#gg2{sym}{(i+3*j)%4}" transform="matrix({k*a:.3f} {k*b_*B/A:.3f} {k*b_*A/B:.3f} {k*d:.3f} {f1(x)} {f1(y)})"/>')
    # one big soft plane of shade on the right and below, one edge of light
    cp=s.clip(f'<path d="{outline(cx,cy,A,B0,B1,8)}"/>'); s.raw(f'<path clip-path="{cp}" fill-rule="evenodd" d="{outline(cx,cy,A,B0,B1,30)}{outline(cx-34,cy-26,A,B0,B1,8)}" fill="{"#c25a00" if lit else "#0a1a4a"}" opacity="{.22 if lit else .34}"/>')
    s.path(f'M{f1(cx-A*.985)} {f1(cy+B1*.18)}A{A} {B1} 0 0 0 {f1(cx-A*.72)} {f1(cy+B1*.70)}',stroke=lighten(wax,.55),sw=7)
CX,CY,CZ=786,724,230; COL=BLUE
gl=s._id('g'); s.defs.append(f'<radialGradient id="{gl}"><stop offset="0" stop-color="#fff7c0"/><stop offset=".40" stop-color="#ffee9a"/><stop offset=".56" stop-color="#a6f0bd" stop-opacity=".85"/><stop offset=".78" stop-color="#3fc4a4" stop-opacity=".45"/><stop offset="1" stop-color="#17897f" stop-opacity="0"/></radialGradient>'); s.circle(CX,CY-6,360,f'url(#{gl})')
MID=(800,296,230,470,300,84); LFT=(352,392,238,520,325,84); RGT=(1248,392,238,520,325,84)
gc=s._id('g'); s.defs.append(f'<radialGradient id="{gc}"><stop offset=".70" stop-color="#fffbd0"/><stop offset=".745" stop-color="#fff3a8" stop-opacity=".95"/><stop offset=".80" stop-color="#b9f5c0" stop-opacity=".78"/><stop offset=".89" stop-color="#3fc4a4" stop-opacity=".40"/><stop offset="1" stop-color="#17897f" stop-opacity="0"/></radialGradient>')
s.ellipse(LFT[0],LFT[1],LFT[2]*1.40,LFT[4]*1.40,f'url(#{gc})')
comb(*MID,'#dc931f','#a8600e','#2650c4','w',0)
comb(*RGT,'#dc931f','#a8600e','#6848cf','f',0)
s.rect(0,0,1600,280,lfade('#062c36',.62,0))
comb(*LFT,'#ffcb33','#f0a01c','#e2fff5','l',1)
s.rect(0,0,620,190,lfade('#062c36',.42,0))
s.raw('</g>')
# straw coils along the cut edge
s.path(line_(OUT+[(OUT[-1][0],1005),(IN[-1][0],1005)]+IN[::-1]+[(IN[0][0],1005),(OUT[0][0],1005)])+'Z','#a85a12')
s.path(line_(IN),stroke='#062c36',sw=26,opacity=.35); s.path(line_([(x-2,y-2) for x,y in OUT]),stroke='#ffd987',sw=7)
def disc():
    s.circle(1.5,2.5,39,'#7d420c'); s.circle(-1,-1.5,36.5,'#ffb52e'); s.path('M34 -8A36 36 0 0 1 -20 29A40 40 0 0 0 34 -8Z','#e8960f'); s.path('M-31 -12A34 34 0 0 1 -10 -32',stroke='#ffe9ae',sw=5)
def straws():
    for r,w,g in ((27.5,6.4,8.64),(17.5,6.2,7.85),(7.5,5.6,7.85)): s.raw(f'<circle r="{r}" fill="none" stroke="#b9660c" stroke-width="{w}" stroke-linecap="round" stroke-dasharray=".1 {g}"/>')
symbol('disc',disc); symbol('straw',straws)
M_=dome(807,946,step=2400); L=[0]
for p,q in zip(M_,M_[1:]): L.append(L[-1]+math.dist(p,q))
n=round(L[-1]/73); k=0; ds=[]
for q in range(n+1):
    t=L[-1]*q/n
    while k<len(L)-1 and L[k]<t: k+=1
    ds.append(M_[k])
for x,y in sorted(ds,key=lambda p:p[1]): use('disc',x,y,.98); use('straw',x-1,y-1,.98,rot=(x*.7+y)%360)

# ------------------------------------------------------------------ name boards hung from the coils
def board(x,y,w,h,lines,nail=.34):          # nail = how far out the two nails sit: clear of the letters
    for sx in (-1,1): X=x+sx*w*nail; s.line(X,max(-10,952-946*(1-(abs(X-800)/807)**2.6)**(1/2.6)),X,y-h/2+8,'#7d420c',7)
    s.rect(x-w/2+5,y-h/2+9,w,h,NIGHT,r=20,opacity=.35); s.rect(x-w/2,y-h/2,w,h,'#e9c277',r=20); s.rect(x-w/2,y-h/2,w,h-7,'#fff3d2',r=20)
    for sx in (-1,1): s.circle(x+sx*w*nail,y-h/2+15,5,'#c9750f')
    for (tx,z,dy,wt) in lines: s.label(x,y+dy,tx,size=z,color=INK,weight=wt)
board(352,196,262,132,[('Lift',60,-24,900),('4,096 rooms',38,30,700)])
board(800,88,212,84,[('Walk',58,0,900)],nail=.415)
board(1246,190,196,84,[('Fold',58,0,900)],nail=.405)

# ------------------------------------------------------------------ hive floor
s.rect(-5,862,1610,62,s.grad('#ffbd6e','#f79a45')); s.path('M-5 862H1605',stroke='#ffdcaa',sw=6)
for x0 in range(-300,1900,170): s.line(lerp(800,x0,.86),864,x0,922,'#e07f35',5)
s.rect(-5,920,1610,90,'#d9652f'); s.rect(-5,920,1610,9,'#ffc27d')
for y in (950,974,996): s.path(f'M-5 {y}'+''.join(f'Q{x+50} {y+(9 if (x//100)%2 else -9)} {x+100} {y}' for x in range(-5,1600,100)),stroke='#c25428',sw=4)

# ------------------------------------------------------------------ Chip holds the light strands of one whole comb, like a bunch of balloons
s.ellipse(CX,913,140,13,'#a8451f',opacity=.6)
FIST=(562,780)
at=lambda a,g=4:(LFT[0]+(LFT[2]+g)*cos(math.radians(a)),LFT[1]+(LFT[4]+g)*sin(math.radians(a)))
s.poly([FIST]+[at(a,0) for a in range(6,128,6)],'#fff3a8',opacity=.34)
ST=[]
for a in (12,29,45,60,75,91,109):
    (x,y),(X,Y)=at(a),FIST; mx,my=lerp(X,x,.5),lerp(Y,y,.5); k=(a-60)*.55; L=math.hypot(X-x,Y-y); nx,ny=(Y-y)/L,-(X-x)/L; ST.append((f'M{X} {Y}Q{f1(mx-nx*k)} {f1(my-ny*k)} {f1(x)} {f1(y)}',x,y))
for d,x,y in ST[::-1]: s.path(d,stroke='#ffab1f',sw=17); s.path(d,stroke='#fff3a8',sw=9)
for d,x,y in ST: s.circle(x,y,17,'#ffab1f'); s.circle(x,y,10.5,'#fffbe0')
for dy,b in ((-62,-150),(-22,-120),(22,-90),(62,-60)):
    x,y=CX-.44*CZ,CY+dy*CZ/200*.86; d=f'M{f1(x)} {f1(y)}H{f1(CX-.56*CZ)}Q{f1(CX-.56*CZ+b*.55)} {f1(y+18)} {FIST[0]} {FIST[1]}'; s.path(d,stroke='#ffab1f',sw=14); s.path(d,stroke='#fff3a8',sw=7)
def veil(front):
    k=CZ/200
    with s.at(CX,CY,k):
        if not front:
            s.path('M-118 -104C-150 -40 -150 40 -132 92Q0 128 132 92C150 40 150 -40 118 -104Z','#fffbe8',opacity=.5)
        else:
            s.path('M-67 -96C-72 -192 72 -192 67 -96Z','#ffe9b0'); s.path('M14 -168C52 -160 66 -140 67 -96H34Z','#e9c277'); s.path('M-54 -136Q0 -122 56 -136M-46 -152Q0 -140 48 -152',stroke='#e9c277',sw=4)
            s.path('M-69 -120Q0 -104 69 -120L70 -98Q0 -84 -70 -98Z','#ff7a2f'); s.path('M30 -109.5Q50 -114 69 -120L70 -98Q54 -92 34 -91Z','#d9551f')
            s.path('M-138 -98C-120 -118 -84 -112 -64 -106Q0 -92 64 -106C84 -112 120 -118 138 -98C110 -70 -110 -70 -138 -98Z','#fff3cf'); s.path('M-138 -98C-110 -70 110 -70 138 -98C120 -84 60 -80 0 -80S-120 -84 -138 -98Z','#e3b765')
            s.path('M-120 -100Q-96 -108 -70 -101',stroke='#ffffff',sw=5)
veil(False)
s.chip(CX,CY,CZ,pose='stand',mood='happy',color=COL,shoes='#ff4f7b',arms=False,shadow=False,look=(5,3))
veil(True)
s.arm(CX-.47*CZ,CY+.10*CZ,CX-.74*CZ,CY+.44*CZ,*FIST,CZ,color=COL); s.glove(*FIST,CZ)

# ------------------------------------------------------------------ the sample room on the floor, seen big
RX,RY,RR=1084,764,152
hexp=lambda q,dx=0,dy=0:[(RX+dx+RR*q*cos(PI/3*k),RY+dy+RR*q*sin(PI/3*k)) for k in range(6)]
s.poly([(RX-90,RY+130),(RX+80,RY+130),(RX+158,RY+152),(RX-60,RY+152)],'#a8451f',opacity=.6)
o,bk=hexp(1),hexp(1,-24,-28)
for k,q in ((2,'#a8600e'),(3,'#f0a01c'),(4,'#ffdf7d')): s.poly([o[k],o[(k+1)%6],bk[(k+1)%6],bk[k]],q)
s.poly(o,'#ffcb33'); i_,b=hexp(.86),hexp(.63,-7,-10)
for k,q in enumerate(('#ffb52e','#ffd98a','#e8960f','#c9750f','#a8600e','#d98512')): s.poly([i_[k],i_[(k+1)%6],b[(k+1)%6],b[k]],q)
s.poly(b,'#e2fff5')
for k in range(-2,3): s.line(RX-7+k*30,RY-10-RR*.545*(1 if abs(k)<2 else .62),RX-7+k*30,RY-10+RR*.545*(1 if abs(k)<2 else .62),'#bdeedd',4)
s.path(line_([o[3],o[4],o[5]]),stroke='#fff0a8',sw=7); s.path(line_([o[0],o[1],o[2]]),stroke='#e8960f',sw=6)
KX=1.24
s.ellipse(RX-38,RY+103,37,9.5,'#a8600e'); s.ellipse(RX-38,RY+99,37,9.5,NAVY); s.ellipse(RX-38,RY+98,24,5.6,'#7f93e8')
x,y,z=RX+58,RY+82,43; s.ellipse(x+4,y+z/2+3,32,6,'#a8600e',opacity=.5); s.rect(x-z/2,y-z/2,z,z,'#ff4f7b',r=6); s.rect(x+z*.2,y-z/2,z*.3,z,'#c93a6b',r=5); s.rect(x-z*.36,y-z*.36,z*.4,6,'#ffc0d0',r=3)
def newarm():
    S,W=(-46,32),(34,16); E=ik(S,W,66,60); base='#3a1a78'; col='#8b5cf6'
    s.path('M-73 73Q-73 44 -58 42H-34Q-19 44 -19 73Z',base); s.path('M-42 42H-34Q-19 44 -19 73H-36Z','#271055')
    bone(S,E,23,col); bone(E,W,19,col)
    for p,r in ((S,15),(E,13),(W,11)): s.circle(*p,r,base); s.circle(p[0]-.8,p[1]-.8,r*.42,'#7bf5d6')
    for q in ('M34 22Q12 28 14 52','M34 22Q56 28 54 52','M34 22V50'): s.path(q,stroke=base,sw=8)
NA=(RX+18,RY-4)
with s.at(*NA,KX): newarm()
H2=(NA[0]-46*KX,NA[1]+34*KX)
s.arm(CX+.47*CZ,CY+.10*CZ,CX+.72*CZ,CY+.42*CZ,*H2,CZ,color=COL); s.glove(*H2,CZ)

# ------------------------------------------------------------------ other parts to swap in: the old arm, a camera, a soft toy
s.ellipse(1296,906,60,10,'#a8451f',opacity=.6)
with s.at(1342,812,1.28): arm((-46,32),(0,14),None,1,shadow=False)
def camera(x,y,k):
    with s.at(x,y,k):
        s.ellipse(4,70,56,8,'#a8451f',opacity=.6)
        for a in (-34,34,4): s.line(0,6,a,68 if a!=4 else 60,NAVY,9)
        s.rect(-46,-52,92,58,'#17b3a0',r=13); s.rect(16,-52,30,58,'#0f8578',r=13); s.rect(-30,-66,30,18,'#0f8578',r=6); s.circle(-4,-23,25,'#f4fffb'); s.circle(-4,-23,19,NIGHT); s.circle(-4,-23,10,'#3a6ff7'); s.circle(-10,-29,5,'#ffffff'); s.circle(32,-38,5.5,'#ff4f7b')
camera(1452,824,1.12)
s.ellipse(1548,908,62,9,'#a8451f',opacity=.6); s.prop('teddy-bear',1546,846,138)

# ------------------------------------------------------------------ labels on the floor board
s.tag(CX,958,'One GPU',fill='#ffe14d',size=38,color=INK,shadow=5)
w=text_w('Swap a part',38,700)+22*2+58; x0=1316-w/2; s.rect(x0+3,958-31+5,w,62,NIGHT,r=31,opacity=.25); s.rect(x0,958-31,w,62,'#ffffff',r=31); s.label(x0+22+58,958,'Swap a part',size=38,color=INK,anchor='start')
s.circle(x0+42,958,23,'#ff4f7b')
s.path(f'M{x0+31} 954A12 12 0 0 1 {x0+52} 950M{x0+53} 962A12 12 0 0 1 {x0+32} 966',stroke='#ffffff',sw=5); s.poly([(x0+57,941),(x0+56,956),(x0+44,950)],'#ffffff'); s.poly([(x0+27,975),(x0+28,960),(x0+40,966)],'#ffffff')

# ------------------------------------------------------------------ garden: flowers in front of the hive and beside it, and the neighbors
def bee():
    s.path('M30 -14Q58 -20 62 -2Q58 14 30 12Z','#4a2a08'); s.poly([(58,-8),(78,-1),(58,8)],'#4a2a08')
    s.raw('<g transform="rotate(-24)">'); s.ellipse(12,-42,17,34,'#bff0ff'); s.raw('</g>'); s.raw('<g transform="rotate(8)">'); s.ellipse(4,-44,17,34,'#eafbff'); s.raw('</g>')
    s.ellipse(8,0,46,30,YEL); i=s.clip('<ellipse cx="8" cy="0" rx="46" ry="30"/>'); s.raw(f'<g clip-path="{i}">'); s.path('M10 -40Q22 0 8 40H24Q40 0 27 -40ZM40 -40Q52 0 38 40H70V-40Z','#4a2a08'); s.path('M-40 8Q10 30 60 4V40H-40Z','#c98a00',opacity=.45); s.raw('</g>')
    s.circle(-40,-4,25,'#ffdf70'); s.path('M-46 -27Q-52 -44 -62 -46M-34 -28Q-32 -44 -40 -52',stroke='#4a2a08',sw=4.5); s.circle(-63,-46,5,'#4a2a08'); s.circle(-41,-53,5,'#4a2a08')
    s.ellipse(-50,-6,4.6,6.4,NIGHT); s.ellipse(-34,-6,4.6,6.4,NIGHT); s.path('M-48 7Q-42 13 -36 7',stroke=NIGHT,sw=3.6); s.circle(-57,4,4.5,'#ff9fb0'); s.circle(-27,4,4.5,'#ff9fb0')
symbol('bee',bee)
use('bee',196,812,1.05,rot=-8,flip=True); s.path('M108 838Q70 872 34 838T-20 800',stroke='#ffe9a8',sw=4.5,dash='2 14')
use('bee',1440,206-150,.62,rot=6)
# front corners
grass(-20,430,1006,96,'#1d8a66',30); grass(-20,390,1006,66,'#45c98d',26); grass(1480,1620,1006,84,'#1d8a66',11); grass(1500,1620,1006,56,'#45c98d',9)
for x,y,l,a,q in ((70,1000,120,-150,'#2fae7c'),(90,1002,120,-40,'#2fae7c'),(250,1004,110,-30,'#2fae7c'),(210,1004,100,-140,'#45c98d'),(1590,1004,110,-150,'#2fae7c')): leaf(x,y,l,a,q)
use('bl',30,872,1.0,rot=10); use('pk',104,930,1.42); use('wh',224,950,1.05,rot=9); use('or',322,970,.78); use('pk',1592,948,.98,rot=14); use('wh',1516,976,.66)
s.save('/home/user/sky-book/art/georgia-tech-garg-2.svg')
