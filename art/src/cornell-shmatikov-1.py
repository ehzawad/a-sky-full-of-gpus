import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import numpy as np
# Membership inference as an origami table. One robot (the AI) folds behind a paper screen. The animal it practiced comes out crisp, the new one wobbly.
# Chip sees only what stands on our side of the screen, and can still tell which one was on the locked practice list.
s=Scene('cornell-shmatikov-1','maple-falls',title='A crisp paper crane, a wobbly paper frog and a locked practice list',
  desc='By a wide window onto a waterfall and red maples, Chip, in a detective hat, holds a magnifying glass to the knife-sharp wing of a giant orange paper crane. Beside it squats a lopsided, puffy frog of the same paper. The yellow robot that folded both sits behind a tall paper screen, next to a padlocked box with its practice list.')
c=s.c; INK=c.ink; sin,cos,rad=math.sin,math.cos,math.radians; DK='#1b0f3b'

# ------------------------------------------------------------------ helpers
def ln(d,col,sw,**k): return s.path(d,stroke=col,sw=sw,**k)
def P(pts,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if close else '')
def curve(pts,start='M',close=False):
    """a smooth line through all points"""
    n=len(pts); g=(lambda i: pts[i%n]) if close else (lambda i: pts[max(0,min(n-1,i))]); d=f'{start}{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if close else n-1):
        a,b,c_,e=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(c_[0]-a[0])/6)} {f1(b[1]+(c_[1]-a[1])/6)} {f1(c_[0]-(e[0]-b[0])/6)} {f1(c_[1]-(e[1]-b[1])/6)} {f1(c_[0])} {f1(c_[1])}'
    return d+('Z' if close else '')
def inside(shape,*draw):
    """paths (d, fill[, options]) clipped to a shape, so that shading never leaves it"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d in draw:
        if callable(d): d()
        else: s.path(d[0],d[1],**(d[2] if len(d)>2 else {}))
    s.raw('</g>')
def lin(x1,y1,x2,y2,*stops):
    """linear gradient in canvas units; stops: (offset, colour[, opacity])"""
    i=s._id('u'); st=''.join(f'<stop offset="{o:.3f}" stop-color="{q[0]}"'+(f' stop-opacity="{q[1]}"' if len(q)>1 else '')+'/>' for o,*q in stops)
    s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}">{st}</linearGradient>'); return f'url(#{i})'
def glow(x,y,rx,ry,col,o):
    """soft light: a gradient that fades out, no blur"""
    i=s._id('s'); st=''.join(f'<stop offset="{q}" stop-color="{col}" stop-opacity="{o*v:.3f}"/>' for q,v in ((0,1),(.2,.74),(.4,.45),(.6,.22),(.8,.07),(1,0))); s.defs.append(f'<radialGradient id="{i}">{st}</radialGradient>'); s.ellipse(x,y,rx,ry,f'url(#{i})')
def use(i,x,y,k=1,rot=0,flip=False):
    s.raw(f'<use href="#cs1-{i}" transform="translate({f1(x)} {f1(y)})'+(f' rotate({f1(rot)})' if rot else '')+(f' scale({-k if flip else k:.3f} {k:.3f})' if k!=1 or flip else '')+'"/>')
CX,YH,F=800,330,1000                                             # one camera for table, screen and box: eye above the table, a little left of the screen
def pj(X,Y,Z): k=F/Z; return (CX+k*X,YH+k*(1-Y))
OR=['#8f2d1e','#b8411f','#dc5d27','#f1782f','#ff9443','#ffb166','#ffcd90','#ffe0b4']     # the one orange paper, shade to light

# ------------------------------------------------------------------ the crane: a small 3D model, so that every facet is where a real fold would be
def crane_model(az,el,cx,cy,k,dih,L,bl=.72,nk=(1.12,1.38),tl=(-1.35,1.32),hl=.66,sweep=-.10):
    A=(0,.66,0);F_=(bl,.12,0);R=(-bl,.12,0);K=(0,-.46,0);ML=(0,.16,.38);MR=(0,.16,-.38); M_={}
    P_=[('humpF1',[A,F_,ML]),('humpB1',[A,ML,R]),('humpB2',[A,R,MR]),('humpF2',[A,MR,F_]),('lowF1',[K,ML,F_]),('lowB1',[K,R,ML]),('lowB2',[K,MR,R]),('lowF2',[K,F_,MR])]
    for sg,nm in ((1,'L'),(-1,'R')):
        q,sn=math.cos(dih),math.sin(dih); M=(0,.20,.30*sg); tip=(sweep,.17+L*sn,.30*sg+sg*L*q); fr=(bl,.13,.05*sg); bk=(-bl,.13,.05*sg); mid=(.05,.20+.45*L*sn+.05,.30*sg+sg*.45*L*q)
        P_+=[('w%sf1'%nm,[fr,tip,mid]),('w%sf2'%nm,[fr,mid,M]),('w%sb1'%nm,[bk,M,mid]),('w%sb2'%nm,[bk,mid,tip])]; M_.update({nm+'tip':tip,nm+'fr':fr,nm+'bk':bk,nm+'M':M,nm+'mid':mid})
    nx,ny=nk; nb1=(.16,-.26,0);nb2=(bl-.02,.22,0); j1=(nx,ny,0); j2=(nx+.17,ny-.09,0)
    for sg in (1,-1):
        z=.12*sg; m0=(.44,-.04,z); m1=(nx+.08,ny-.045,.03*sg); h=(nx+.18,ny+.14,0); b=(nx+hl,ny-hl*.45,0); q=(nx+.19,ny-.04,.05*sg)
        P_+=[('neck1',[nb2,j1,m1,m0]),('neck2',[nb1,m0,m1,j2]),('head1',[j1,h,q]),('head2',[h,b,q]),('head3',[q,b,j2]),('head4',[j1,q,j2])]
    M_.update(j1=j1,j2=j2,crown=h,beak=b,nb1=nb1,nb2=nb2,A=A,F=F_,R=R,K=K,ML=ML,MR=MR)
    tb1=(-.16,-.26,0);tb2=(-bl+.02,.22,0); t=(tl[0],tl[1],0); M_.update(tail=t,tb1=tb1,tb2=tb2)
    for sg in (1,-1): m0=(-.44,-.04,.12*sg); P_+=[('tail1',[tb2,t,m0]),('tail2',[tb1,m0,t])]
    a,e=rad(az),rad(el); Rm=np.array([[cos(a),0,-sin(a)],[0,1,0],[sin(a),0,cos(a)]]); E_=np.array([[1,0,0],[0,cos(e),-sin(e)],[0,sin(e),cos(e)]]); light=np.array([-.60,.70,.40]); light/=np.linalg.norm(light)
    pr=lambda p: (lambda v:(cx+k*v[0],cy-k*v[1]))(E_@Rm@np.array(p,float)); out=[]
    for nm,pts in P_:
        V=[E_@Rm@np.array(p,float) for p in pts]; n=np.cross(V[1]-V[0],V[2]-V[0]); n/=np.linalg.norm(n) or 1; n=-n if n[2]<0 else n; out.append((np.mean([v[2] for v in V]),nm,[(cx+k*v[0],cy-k*v[1]) for v in V],float(n@light)))
    out.sort(key=lambda t_:t_[0]); return out,{q:pr(p) for q,p in M_.items()}

# ------------------------------------------------------------------ outside the window: a shady gorge, a waterfall, red maples
s.rect(-2,-2,1604,660,lin(0,0,0,640,(0,'#2f7f91'),(.4,'#4b9aa6'),(.8,'#86c8c8'),(1,'#b9e6de')))
R0=random.Random(11)
def cliff(xs,top,bot,far,near,seed,flip=False,steps=9,tone='#0f3a50'):
    """a wall of shale: steps out toward the water as it goes down. xs = (inner edge at the top, inner edge at the bottom), far = outer edge"""
    r=random.Random(seed); X=(lambda x: 1310-x) if flip else (lambda x: x); y=top; x=xs[0]; prof=[(far,top+r.uniform(-4,4)),(x,top)]; ledges=[]; h=(bot-top)/steps
    for k in range(steps):
        hh=h*r.uniform(.7,1.3) if k<steps-1 else bot-y; y2=min(bot,y+hh); x2=x+r.uniform(-7,5); prof.append((x2,y2)); q=(xs[1]-xs[0])/steps*r.uniform(.5,1.6)
        if k<steps-1: ledges.append((x2,y2,x2+q)); prof.append((x2+q,y2+2)); x=x2+q
        y=y2
    prof+=[(far,bot)]; s.poly([(X(a),b) for a,b in prof],lin(0,top,0,bot,(0,far_mix(near,tone,.10)),(1,far_mix(near,'#a9dcd8',.34))))
    xe=lambda yy: float(np.interp(yy,[p[1] for p in prof[1:-1]],[p[0] for p in prof[1:-1]]))
    for k,(a,b,e) in enumerate(ledges):                                     # each step: a shaded band below, a sunny top above
        w=r.uniform(.45,.95)*(a-far); s.path(f'M{f1(X(e))} {f1(b)}L{f1(X(a-w))} {f1(b+3)}Q{f1(X(a-w*.4))} {f1(b+21)} {f1(X(e-2))} {f1(b+14)}Z',mix(near,tone,.30))
        w2=r.uniform(.3,.6)*(a-far); s.path(f'M{f1(X(e))} {f1(b-1)}L{f1(X(a-w2))} {f1(b-r.uniform(1,3))}L{f1(X(a-w2-26))} {f1(b+6)}L{f1(X(e+1))} {f1(b+6)}Z',mix(near,'#d8f7ec',.42))
        x=a-r.uniform(.05,.3)*(a-far)
        for q in range(2):                                                  # a few long seams
            yy=b+r.uniform(26,h*.92); x=xe(yy)-r.uniform(8,.5*(a-far)); w3=r.uniform(50,130); s.path(f'M{f1(X(x))} {f1(yy)}Q{f1(X(x-w3/2))} {f1(yy+3.5)} {f1(X(max(far,x-w3)))} {f1(yy)}Q{f1(X(x-w3/2))} {f1(yy-3)} {f1(X(x))} {f1(yy)}Z',mix(near,tone,.34) if q else mix(near,'#c9f3ea',.26))
def far_mix(a,b,t): return mix(a,b,t)
def falls():
    """white water in three uneven steps, each made of strands that start and land at their own height"""
    T=[(60,196,606,696,592,712,4),(186,372,566,730,548,752,6),(360,566,536,770,518,792,8)]
    for k,(y0,y1,a0,a1,b0,b1,n) in enumerate(T):
        X=lambda u,v: (a0+(b0-a0)*v)+((a1+(b1-a1)*v)-(a0+(b0-a0)*v))*u
        cut=[0]+sorted((i+R0.uniform(-.28,.28))/n for i in range(1,n))+[1]; foam=[]
        for i in range(n):
            u,w=cut[i],cut[i+1]; ta,tb=R0.uniform(-10,8),R0.uniform(-10,8); lo=y1+R0.uniform(-16,14); q=('#e9f9f5','#d3f0ee','#f8fffd','#c2e8e9')[(i*3+k)%4]; v=(lo-y0)/(y1-y0)
            s.path(f'M{f1(X(u,0)-1)} {f1(y0+ta)}Q{f1(X((u+w)/2,0))} {f1(y0+min(ta,tb)-9)} {f1(X(w,0)+1)} {f1(y0+tb)}C{f1(X(w,.3)+3)} {f1(y0+(lo-y0)*.3)} {f1(X(w,.6)+3)} {f1(y0+(lo-y0)*.6)} {f1(X(w,v)+2)} {f1(lo)}L{f1(X(u,v)-2)} {f1(lo)}C{f1(X(u,.6)-3)} {f1(y0+(lo-y0)*.6)} {f1(X(u,.3)-3)} {f1(y0+(lo-y0)*.3)} {f1(X(u,0)-1)} {f1(y0+ta)}Z',q)
            for j in range(3 if k else 2):
                uu=u+(w-u)*R0.uniform(.15,.85); v0,v1=R0.uniform(.02,.45),R0.uniform(.55,.96); z=R0.uniform(1.8,4.2); q2=R0.choice(['#ffffff','#a9dee0','#8ccfd5','#ffffff'])
                xa,xb=X(uu,v0),X(uu,v1); ya,yb=y0+(lo-y0)*v0,y0+(lo-y0)*v1; s.path(f'M{f1(xa)} {f1(ya)}Q{f1((xa+xb)/2+z+1)} {f1((ya+yb)/2)} {f1(xb)} {f1(yb)}Q{f1((xa+xb)/2-z-1)} {f1((ya+yb)/2)} {f1(xa)} {f1(ya)}Z',q2)
            foam+= [(X(u+(w-u)*f_,v),lo+R0.uniform(-3,5),R0.uniform(9,15)+k*3) for f_ in (.1,.5,.9)]
        for i,(x,y,r) in enumerate(foam): s.circle(x,y+3,r,'#bfe6e6')
        for i,(x,y,r) in enumerate(foam): s.circle(x,y-2,r*.88,'#ffffff')
def pine(x,y,h,q='#2f7a86'):
    for a,b,w in ((.0,.55,.30),(.24,.78,.24),(.48,1,.17)): s.poly([(x-h*w,y-h*a),(x,y-h*b),(x+h*w,y-h*a)],q); s.poly([(x,y-h*b),(x+h*w,y-h*a),(x+h*w*.2,y-h*a)],darken(q,.22))
def view():
    glow(650,30,430,300,'#ffe2b4',1)
    s.path('M520 -2H790V120H520Z','#ffe6bd')
    cliff((610,470),44,640,300,'#5aa5ad',4,steps=8); cliff((618,440),50,640,200,'#5aa5ad',5,True,8)
    for x,y,h in ((528,46,74),(556,46,96),(590,46,62),(716,52,58),(742,52,92),(776,50,70)): pine(x,y,h)
    falls()
    cliff((560,520),10,640,150,'#3f8797',21,steps=8); cliff((548,500),6,640,120,'#3b8292',22,True,8)
    glow(655,600,520,120,'#eafaf6',.85)
    cliff((400,452),-6,640,-10,'#2a6a80',31,steps=9); cliff((404,440),-6,640,150,'#28667c',32,True,9)
view()
# ---------- maple leaves (tip up, stem at 0,0, about 140 high) and leafy masses in the upper corners
MAPLE=[(0,0),(9,-9),(25,-3),(47,-8),(39,-23),(58,-27),(66,-38),(98,-52),(80,-60),(79,-76),(58,-66),(31,-55),(36,-80),(52,-93),(33,-98),(24,-114),(0,-140)]
def leaf_d():
    p=MAPLE+[(-x,y) for x,y in MAPLE[-2:0:-1]]; d='M0 0'
    for a,b in zip(p,p[1:]+p[:1]): mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2; d+=f'Q{f1(mx*.93)} {f1(-62+(my+62)*.93)} {b[0]} {b[1]}'
    return d+'Z'
LEAF=leaf_d(); VEIN='M0 4V-124M0 -14L38 -10M0 -14L-38 -10M0 -22Q34 -30 84 -52M0 -22Q-34 -30 -84 -52M0 -62L36 -90M0 -62L-36 -90'
LEAVES={'red':('#f0483f','#cf2d49','#8d1f49','#ff9a72'),'crim':('#cf3049','#a5234f','#6c1a47','#f4757e'),'coral':('#ff6a4d','#e4483f','#a62c4c','#ffb184'),'gold':('#ffcb45','#f7a52c','#cf6f2a','#fff0a0'),'amber':('#ff9f3c','#f0772f','#b9472f','#ffd88a')}
for nm,(a,b,d_,v) in LEAVES.items():
    s.defs.append(f'<g id="cs1-lf{nm}"><path d="M0 0Q-3 20 8 38" fill="none" stroke="{d_}" stroke-width="7" stroke-linecap="round"/><path d="{LEAF}" fill="{a}"/><path d="M0 0L9 -9L25 -3L47 -8L39 -23L58 -27L66 -38L98 -52L80 -60L79 -76L58 -66L31 -55L36 -80L52 -93L33 -98L24 -114L0 -140Z" fill="{b}"/><path d="{VEIN}" fill="none" stroke="{v}" stroke-width="4" stroke-linecap="round"/></g>')
def leaf(x,y,size,nm,rot=0,flip=False): use('lf'+nm,x,y,size/140,rot,flip)
def canopy(spots,seed):
    """a hanging mass of leaves: dark ones behind, bright ones in front. spots: (x, y, spread x, spread y, count)"""
    r=random.Random(seed); L_=[]
    for x,y,sx,sy,n in spots:
        for i in range(n): a=r.uniform(0,2*math.pi); q=r.random()**.6; L_.append((x+cos(a)*q*sx,y+sin(a)*q*sy,r))
    L_=[(x,y,r.random()) for x,y,_ in L_]; L_.sort(key=lambda t_: t_[2])
    for x,y,q in L_:
        nm=('crim','crim','red','red','coral','amber','gold')[min(6,int(q*7*r.uniform(.75,1.15)))]; leaf(x,y,r.uniform(74,112)*(.9+.2*q),nm,180+r.uniform(-62,62)-(x-650)*.03,r.random()<.5)
def branch(pts,w): 
    q=pts; s.path(curve(q),stroke='#5a2338',sw=w); s.path(curve([(x-1,y-w*.22) for x,y in q]),stroke='#8c4452',sw=w*.36)
branch([(-20,150),(90,96),(210,70),(330,30),(400,-10)],17); branch([(210,70),(280,96),(352,112)],9); branch([(90,96),(150,150),(196,196)],9)
branch([(1100,120),(1030,70),(940,40),(860,-10)],14); branch([(1030,70),(1000,130),(1010,176)],8)
canopy([(60,20,130,90,20),(210,24,130,70,18),(350,10,90,56,11),(30,120,70,70,8),(160,140,60,56,6),(330,92,44,34,4)],5)
canopy([(1040,20,90,70,14),(930,8,90,46,10),(1056,110,54,62,7),(850,-6,50,30,4)],8)

# ------------------------------------------------------------------ the window frame, the robot's side of the room, the table
WOOD=['#ffdba6','#f5bd78','#e09a58','#bf7140','#8f4a34','#5e2c30']
def window():
    for x in (214,868): s.rect(x,-2,16,622,'#164a5c'); s.rect(x,-2,5,622,'#3f8a98')
    s.rect(-2,600,1120,12,'#4fa3ac'); s.rect(-2,612,1120,30,'#1d596b'); s.rect(-2,632,1120,30,'#103c4c')
WL=['#6e1b3c','#8e2543','#ab3148','#c9474f']
def back_room():
    s.rect(1096,-2,506,664,lin(1096,0,1602,0,(0,WL[0]),(.35,WL[1]),(1,WL[0])))
    s.defs.append(f'<g id="cs1-wave"><path d="M-44 0A44 44 0 0 1 44 0H33A33 33 0 0 0 -33 0ZM-22 0A22 22 0 0 1 22 0H12A12 12 0 0 0 -12 0Z" fill="{WL[3]}"/></g>')
    cp=s.clip('<rect x="1118" y="-2" width="484" height="660"/>'); s.raw(f'<g clip-path="{cp}" opacity=".20">')
    for j in range(16):
        for i in range(7): use('wave',1118+i*88+(44 if j%2 else 0),40+j*44)
    s.raw('</g>')
    glow(1462,330,330,330,'#ff8a5c',.62)
    s.rect(1096,-2,24,664,'#164a5c'); s.rect(1096,-2,7,664,'#3f8a98')
TB,TF=2.95,1.60                                                  # depth of the back and front edge of the table
def table():
    yb,yf=pj(0,0,TB)[1],pj(0,0,TF)[1]; s.rect(-2,yb-14,1604,yf-yb+16,lin(0,yb,0,yf,(0,WOOD[2]),(.3,WOOD[1]),(1,WOOD[1])))
    for z in (2.62,1.86): y=pj(0,0,z)[1]; s.rect(-2,y,1604,4,WOOD[2])
    for x,z in ((-1.5,2.62),(1.02,1.86),(1.30,2.4)): a,b=pj(x,0,z),pj(x,0,max(1.6,z-.7)); ln(P([a,b],False),WOOD[2],4)
    s.rect(-2,yf,1604,1002-yf,WOOD[2]); s.rect(-2,yf,1604,7,WOOD[0]); s.rect(-2,yf+32,1604,1002-yf-32,WOOD[3])
MX0,MX1,MZ0,MZ1=-2.4,.735,2.80,1.70                                # the cutting mat
def mat():
    q=[pj(MX0,0,MZ0),pj(MX1,0,MZ0),pj(MX1,0,MZ1),pj(MX0,0,MZ1)]; s.poly([(x+6,y+12) for x,y in q],WOOD[3]); s.poly([(x,y+7) for x,y in q],'#0f4a4d'); s.poly(q,lin(0,q[0][1],0,q[2][1],(0,'#1c7a7c'),(1,'#1f8f86')))
    d='';e='';n=int((MX1-MX0-.1)/.1375)
    for i in range(n+1):
        x=MX1-.05-i*.1375; a,b=pj(x,0,MZ0-.05),pj(x,0,MZ1+.04); w=P([a,b],False)
        if i%4==0: e+=w
        else: d+=w
    m=8
    for j in range(m+1):
        z=1/((1/(MZ0-.05))+(1/(MZ1+.04)-1/(MZ0-.05))*0)  if False else MZ0-.05-(MZ0-MZ1-.09)*j/m; w=P([pj(MX0,0,z),pj(MX1-.05,0,z)],False)
        if j%4==0: e+=w
        else: d+=w
    s.path(d,stroke='#3aa89b',sw=2.6); s.path(e,stroke='#5cc4b2',sw=4)
def light():
    """window light on the mat, and the shade that the screen throws on the robot's side"""
    for x0,x1 in ((-2.0,-1.35),(-1.22,-.10),(.02,.60)): s.poly([pj(x0,0,2.74),pj(x1,0,2.74),pj(min(.70,x1+.34),0,1.75),pj(x0+.34,0,1.75)],'#a6f2dc',opacity=.17)
    s.poly([pj(.835,0,1.72),pj(.662,0,2.0),pj(.84,0,2.28),pj(.68,0,2.56),pj(.84,0,2.84),(1602,652),(1602,955),(1352,955)],DK,opacity=.20)
window(); back_room(); table(); mat(); light()

# ------------------------------------------------------------------ behind the screen: practice cranes on strings, the robot, the locked box
V0,V1,V2,V3,V4='#d6cdff','#a99bff','#8f7bff','#6a55dd','#4a37ad'     # robot violet
Y0,Y1,Y2,Y3='#fff0a8','#ffc93c','#eda126','#c9761f'
out,_=crane_model(-118,30,0,0,20,.66,1.72)
s.defs.append('<g id="cs1-mini">'+''.join(f'<path d="{P(p)}" fill="{OR[int(max(0,min(.999,(d+.25)/1.2))*7)]}" stroke="{OR[int(max(0,min(.999,(d+.25)/1.2))*7)]}" stroke-width=".5"/>' for _z,_n,p,d in out)+'</g>')
def strings():
    for x,ys,k in ((1330,(62,150),1.5),(1398,(28,112),1.5),(1586,(50,140),1.5),(1530,(24,104),1.5)):
        s.rect(x-1.5,-4,3,ys[-1]+4,'#ffd9a0')
        for j,y in enumerate(ys): use('mini',x+2,y+6,k,(-6,5,-4)[j])
def bellows(pts,w,c1,c2,seg=24,edge=None,part=(0,1)):
    """a folded paper strip along a curve: light and dark folds, zigzag edges"""
    q=[]; n=len(pts)
    for i in range(n-1):
        a,b,c_,e=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(n-1,i+2)]
        for t in np.linspace(0,1,24,endpoint=False): q.append(tuple(.5*(2*b[v]+(c_[v]-a[v])*t+(2*a[v]-5*b[v]+4*c_[v]-e[v])*t*t+(3*b[v]-a[v]-3*c_[v]+e[v])*t**3) for v in (0,1)))
    q.append(pts[-1]); L=[0]
    for a,b in zip(q,q[1:]): L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    m=max(2,int(L[-1]/seg)); m+=m%2; R_=[]
    for i in range(m+1):
        t=L[-1]*i/m; j=max(0,min(len(q)-2,next((k for k in range(len(L)-1) if L[k+1]>=t),len(q)-2))); f=(t-L[j])/((L[j+1]-L[j]) or 1); x,y=q[j][0]+(q[j+1][0]-q[j][0])*f,q[j][1]+(q[j+1][1]-q[j][1])*f
        dx,dy=q[j+1][0]-q[j][0],q[j+1][1]-q[j][1]; h=math.hypot(dx,dy) or 1; z=w*(.5 if i%2==0 else .36); R_.append(((x-dy/h*z,y+dx/h*z),(x+dy/h*z,y-dx/h*z)))
    i0,i1=round(m*part[0]),round(m*part[1]); R0_=R_; R_=R_[i0:i1+1]
    if edge: s.path(P([a for a,b in R_]+[b for a,b in R_[::-1]]),edge,stroke=edge,sw=7)
    if i0 and edge: (a,b),(d,e)=R0_[i0-1],R0_[i0]; s.poly([a,b,e,d],c1 if (i0-1)%2==0 else c2)
    for i in range(len(R_)-1): (a,b),(d,e)=R_[i],R_[i+1]; s.poly([a,b,e,d],c1 if (i+i0)%2==0 else c2)
RBX,RBY=1461,328
def robot_body():
    # body
    b='M1318 660V500Q1318 432 1392 426H1530Q1604 432 1604 500V660Z'; s.path(b,V2); inside(b,('M1530 420Q1560 520 1540 660H1620V420Z',V3),('M1318 660V620H1604V660Z',V3))
    s.path('M1360 470Q1370 454 1392 449',stroke=V0,sw=8)
    s.rect(1392,404,128,14,V4,r=7); s.rect(1402,416,108,13,V1,r=6); s.rect(1392,427,128,13,V3,r=6)
    # name plate
    s.rect(1388,492,172,84,DK,r=16,opacity=.3); s.rect(1384,484,172,84,'#fff4df',r=16); s.rect(1391,491,158,70,'none',r=11,stroke='#f0c98f',sw=4); s.label(1470,527,'The AI',size=50,color=INK,weight=800)
def robot_head():
    with s.at(RBX,RBY,.95,5):
        for sx in (-1,1): s.rect(sx*131-17,-34,34,72,Y1 if sx<0 else Y2,r=15); s.rect(sx*137-6,-20,12,44,Y3,r=6)
        h='M-60 -104H60Q124 -104 124 -40V40Q124 104 60 104H-60Q-124 104 -124 40V-40Q-124 -104 -60 -104Z'; s.path(h,V2)
        inside(h,('M130 -60C120 40 60 92 -130 84V110H130Z',V3)); s.path('M-104 -24V-38Q-102 -82 -62 -85',stroke=V0,sw=10)
        # face screen with an unsure look
        s.rect(-96,-58,192,124,'#1f1748',r=42); s.path('M-78 -14Q-78 -42 -50 -42',stroke='#4b3f8f',sw=7)
        for x,y in ((-42,-2),(40,-4)): s.ellipse(x,y,24,29,'#ffffff'); s.circle(x-9,y+9,13,DK); s.circle(x-13,y+4,4.5,'#ffffff')
        ln('M-74 -34L-28 -48M22 -50L68 -38','#ffc93c',8); ln('M-26 45q9 -9 18 0t18 0t18 0','#ff9a8a',7)
        s.ellipse(-72,34,12,7,'#ff7d95',opacity=.75); s.ellipse(70,32,12,7,'#ff7d95',opacity=.75)
        # folded paper hat
        s.poly([(-82,-120),(4,-206),(84,-122)],'#46b8b4'); s.poly([(4,-206),(84,-122),(18,-122)],'#2b8f95'); s.poly([(-118,-86),(-92,-132),(100,-134),(122,-88),(4,-104)],'#6fe0d2'); s.poly([(4,-104),(100,-134),(122,-88)],'#46b8b4'); ln('M4 -206L-8 -132','#a8f5e8',4)
        for x,y,k in ((98,-84,.95),): s.path(f'M{x} {y}c{12*k} {16*k} {18*k} {26*k} {18*k} {34*k}a{15*k} {15*k} 0 0 1 {-30*k} 0c0 {-8*k} {4*k} {-18*k} {12*k} {-34*k}Z','#a9e8f5')
def hand(x,y,rot=0,k=1,flip=False):
    """a yellow three-finger gripper; the wrist is at 0,0 and the fingers point down"""
    with s.at(x,y,k,rot,flip):
        s.rect(-24,-16,48,24,V4,r=9); s.path('M-30 4H30Q42 30 34 52Q30 62 20 58Q12 54 14 40L10 34H-10L-14 40Q-12 54 -20 58Q-30 62 -34 52Q-42 30 -30 4Z',Y1); s.path('M8 4H30Q42 30 34 52Q30 62 20 58Q12 54 14 40L10 34Q14 20 8 4Z',Y2); s.path('M-9 30H9Q11 58 0 66Q-11 58 -9 30Z',Y1); s.path('M-28 14Q-34 28 -31 42',stroke=Y0,sw=5)
BX0,BX1,BZ0,BZ1,BH=.922,1.420,1.80,2.12,.385
def box():
    f=lambda u,v: pj(BX0+(BX1-BX0)*u,BH*v,BZ0); (x0,y1),(x1,y0)=f(0,0),f(1,1); w,h=x1-x0,y1-y0
    a,b=pj(BX0,BH,BZ1),pj(BX1,BH,BZ1); T0,T1,T2,T3,T4='#8ff0dc','#3cbfae','#259a92','#17706f','#0f4a50'
    s.poly([(x0-30,y1-4),(x1+30,y1-4),(x1+30,y1+16),(x0+10,y1+16)],DK,opacity=.28)
    s.poly([(x0,y0),(x1,y0),b,a],T0); s.poly([(x0+w*.44,y0),(x0+w*.56,y0),(a[0]+(b[0]-a[0])*.56,a[1]),(a[0]+(b[0]-a[0])*.44,a[1])],Y1)
    s.rect(x0,y0,w,h,T2,r=6); s.rect(x0,y0,w,56,T1,r=6); s.rect(x0,y0,w,7,T0,r=3); s.rect(x0,y0+56,w,7,T4); s.rect(x1-26,y0+7,26,h-7,T3,opacity=.55)
    for sx,xx in ((1,x0),(-1,x1)):
        for yy,sy in ((y0,1),(y1,-1)): s.path(f'M{f1(xx)} {f1(yy)}h{sx*42}q{-sx*4} {sy*16} {-sx*20} {sy*20}q{-sx*18} {sy*4} {-sx*22} {sy*22}Z',Y1 if sx>0 else Y2); s.circle(xx+sx*13,yy+sy*12,4,Y3)
    # hasp and padlock
    X=x0+w/2; s.rect(X-24,y0+20,48,52,Y2,r=9); s.rect(X-24,y0+20,48,10,Y0,r=5)
    s.path(f'M{f1(X-21)} {f1(y0+84)}V{f1(y0+62)}a21 21 0 0 1 42 0V{f1(y0+84)}',stroke='#5e6f86',sw=12); s.path(f'M{f1(X-21)} {f1(y0+84)}V{f1(y0+62)}a21 21 0 0 1 21 -21',stroke='#c9d6e6',sw=5)
    s.rect(X-37,y0+82,78,62,DK,r=13,opacity=.28); s.rect(X-39,y0+76,78,62,Y1,r=13); s.path(f'M{f1(X+12)} {f1(y0+76)}H{f1(X+26)}a13 13 0 0 1 13 13V{f1(y0+125)}a13 13 0 0 1 -13 13H{f1(X-10)}Q{f1(X+20)} {f1(y0+112)} {f1(X+12)} {f1(y0+76)}Z',Y2); s.path(f'M{f1(X-29)} {f1(y0+104)}V{f1(y0+92)}q0 -7 8 -7h14',stroke=Y0,sw=5); s.circle(X,y0+101,9,DK); s.poly([(X-4,y0+103),(X+4,y0+103),(X+7,y0+122),(X-7,y0+122)],DK)
    s.rect(x0+17,y0+152,w-34,58,DK,r=9,opacity=.28); s.rect(x0+15,y0+147,w-34,58,'#fff4df',r=9); s.label(X-2,y0+176,'Practice list',size=42,color=INK,weight=800)
    return x0,y0,x1,y1
def shoulder(x,y,r,q): s.circle(x,y,r,q); s.path(f'M{x+r*.5} {y-r*.86}A{r} {r} 0 0 1 {x-r*.3} {y+r*.95}Q{x+r*.7} {y+r*.4} {x+r*.5} {y-r*.86}Z',darken(q,.2)); s.path(f'M{x-r*.62} {y-r*.1}A{r*.64} {r*.64} 0 0 1 {x-r*.1} {y-r*.62}',stroke=Y0,sw=5)
strings(); robot_body()
ARM=[(1336,530),(1312,440),(1308,330),(1306,210),(1280,120),(1224,84),(1166,108),(1138,190),(1128,300),(1106,430),(1043,560)]
robot_head()
shoulder(1590,494,32,Y2); bellows(ARM,48,V1,V3,edge=V4,part=(0,.5)); shoulder(1336,526,31,Y1)
bx=box()
bellows([(1590,498),(1612,560),(1584,612),(1540,628)],46,V1,V3,edge=V4)
hand(1524,622,68,.92)

# ------------------------------------------------------------------ the folding paper screen
SC=[(.835,1.72),(.662,2.0),(.84,2.28),(.68,2.56),(.84,2.84)]; SH=1.215
def on(i,u,v):
    """a point on panel i: u along the panel (0 = nearer end), v = height 0..1"""
    (x0,z0),(x1,z1)=SC[i],SC[i+1]; return pj(x0+(x1-x0)*u,SH*v,z0+(z1-z0)*u)
def leaf_on(i,u,v,size,nm,rot):
    (x0,y0),(x1,y1),(x2,y2)=on(i,u,v),on(i,u+.02,v),on(i,u,v+.02); (a0,b0),(a1,b1)=SC[i],SC[i+1]; wu=math.hypot(a1-a0,b1-b0); k=size/140
    a,b=(x1-x0)/(.02*wu)*k,(y1-y0)/(.02*wu)*k; c_,d=(x2-x0)/(.02*SH)*-k,(y2-y0)/(.02*SH)*-k
    if a<0: a,b=-a,-b                                              # panels that run to the left: keep the leaf readable
    s.raw(f'<use href="#cs1-lf{nm}" transform="matrix({a:.4f} {b:.4f} {c_:.4f} {d:.4f} {f1(x0)} {f1(y0)}) rotate({rot})"/>')
def screen():
    for i in (3,2,1,0):
        lit=i%2==0; (x0,z0),(x1,z1)=SC[i],SC[i+1]; wu=math.hypot(x1-x0,z1-z0); m,n=.020/wu,.018
        s.poly([on(i,0,0),on(i,0,1),on(i,1,1),on(i,1,0)],'#15495a' if lit else '#0d3342')
        pa=[on(i,m,n),on(i,m,1-n),on(i,1-m,1-n),on(i,1-m,n)]; s.poly(pa,('#fff3dc' if i==0 else '#fbe5c4') if lit else '#d3a987')
        if lit:
            def paint(i=i):
                w1=[on(i,u,.20+.035*sin(u*7+i)) for u in np.linspace(0,1,9)]; s.path(curve(w1)+curve([on(i,1,0),on(i,0,0)],'L')+'Z','#63b9b9')
                w1=[on(i,u,.13+.03*sin(u*8+2+i)) for u in np.linspace(0,1,9)]; s.path(curve(w1)+curve([on(i,1,0),on(i,0,0)],'L')+'Z','#2f8793')
                w1=[on(i,u,.07+.02*sin(u*8+4+i)) for u in np.linspace(0,1,9)]; s.path(curve(w1)+curve([on(i,1,0),on(i,0,0)],'L')+'Z','#1b6072')
                for a,b,v in ((.12,.5,.165),(.5,.86,.215),(.3,.7,.105)): s.path(curve([on(i,u,v+.012*sin(u*9)) for u in np.linspace(a,b,6)]),stroke='#dff6f2',sw=4)
                if i==0: s.path(curve([on(0,.98,.93),on(0,.7,.86),on(0,.42,.82),on(0,.2,.72)]),stroke='#7a3a3f',sw=8); s.path(curve([on(0,.62,.85),on(0,.55,.74),on(0,.62,.62)]),stroke='#7a3a3f',sw=5)
            inside(P(pa),paint)
        ln(P([on(i,m*1.9,n*1.9),on(i,m*1.9,1-n*1.9),on(i,1-m*1.9,1-n*1.9),on(i,1-m*1.9,n*1.9)]),'#e9b45e' if lit else '#a87650',3)
    for a in ((0,.24,.70,.15,'red',200),(0,.50,.79,.135,'coral',150),(0,.80,.83,.13,'red',215),(0,.62,.60,.145,'gold',170),(0,.36,.46,.11,'red',110),(0,.70,.36,.10,'coral',235)): leaf_on(*a)
screen()
bellows(ARM,48,V1,V3,edge=V4,part=(.38,1))

# ------------------------------------------------------------------ the crane
def crane(cx,cy,k,az=-118,el=30,dih=.66,L=1.72):
    out,M=crane_model(az,el,cx,cy,k,dih,L); mixp=lambda a,b,t: (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
    s.poly([(M['K'][0]-26,M['K'][1]+2),(M['K'][0]-150,M['K'][1]-46),(M['K'][0]+30,M['K'][1]-60),(M['K'][0]+300,M['K'][1]-52),(M['K'][0]+130,M['K'][1]-14)],DK,opacity=.30)      # shadow on the mat
    for z,nm,pts,d in out:
        q=OR[int(max(0,min(.999,(d+.25)/1.2))*7)]
        if nm in ('wLb1','wLb2'): q='#ffbd78'                         # the rear half of the big wing bends away from the light
        if nm=='wLf2': q='#ffd9a6'
        s.poly(pts,q,q,1.2)
    return M
KX,KY,KK=632,690,262                                             # model centre and scale
M=crane(KX,KY,KK)
s.poly([(674,730),(712,737),(721,746),(660,781),(640,760)],OR[0])                  # one clean fold under the tail
def fold(a,b,col,sw,t0=0,t1=1): (x0,y0),(x1,y1)=M[a],M[b]; s.line(x0+(x1-x0)*t0,y0+(y1-y0)*t0,x0+(x1-x0)*t1,y0+(y1-y0)*t1,col,sw)
for a,b,q,w,t0,t1 in (('Lfr','Ltip','#fff1d6',5,.18,.985),('Rfr','Rtip','#ffc48a',4,.02,.97),('j1','nb2','#ffc48a',4,.03,.92),('crown','beak','#fff1d6',4,.04,.94),('A','F','#fff1d6',4,.05,.95),('tb2','tail','#d9532a',3,.1,.96)): fold(a,b,q,w,t0,t1)

# ------------------------------------------------------------------ the frog: same paper, but soft, puffy, crooked folds
def puff(pts,b=8,start='M'):
    """a paper flap whose edges bulge outward; b = one bulge, or one per edge (negative = dented)"""
    n=len(pts); cx=sum(p[0] for p in pts)/n; cy=sum(p[1] for p in pts)/n; d=f'{start}{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n):
        (x0,y0),(x1,y1)=pts[i],pts[(i+1)%n]; mx,my=(x0+x1)/2,(y0+y1)/2; L=math.hypot(x1-x0,y1-y0) or 1; nx,ny=(y1-y0)/L,-(x1-x0)/L; q=b[i%len(b)] if isinstance(b,(list,tuple)) else b
        if nx*(mx-cx)+ny*(my-cy)<0: nx,ny=-nx,-ny
        d+=f'Q{f1(mx+nx*q*2)} {f1(my+ny*q*2)} {f1(x1)} {f1(y1)}'
    return d+'Z'
def flap(pts,b,col,r=7): s.path(puff(pts,b),col,stroke=col,sw=r)
def frog(x,y,k=1,rot=0):
    PW='#fff0dc'; PW2='#e9c9a6'
    with s.at(x,y,k,rot):
        # hind legs: thigh folded over the shin, left one flat, right one far too high
        flap([(-96,-66),(-150,-104),(-184,-74),(-150,-22),(-104,-14)],[6,9,6,5,2],OR[3]); flap([(-150,-104),(-184,-74),(-150,-22),(-140,-60)],[8,5,2,-4],OR[4])
        flap([(-168,-40),(-206,2),(-176,20),(-112,4),(-110,-20)],[-4,8,5,3,2],OR[2]); s.path(puff([(-206,2),(-176,20),(-150,12),(-172,-12)],[6,4,0,2]),OR[3])
        flap([(92,-80),(140,-146),(190,-128),(176,-60),(120,-10)],[5,10,8,6,4],OR[2]); flap([(140,-146),(190,-128),(176,-60),(150,-92)],[9,7,2,-3],OR[1])
        flap([(168,-70),(206,-14),(190,14),(118,8),(116,-24)],[7,6,4,3,2],OR[1]); s.path(puff([(206,-14),(190,14),(150,11),(176,-22)],[5,4,0,2]),OR[2])
        # the back
        flap([(-112,-20),(-104,-112),(-36,-172),(48,-182),(116,-134),(134,-24),(20,14)],[8,12,10,12,12,4,4],OR[3])
        s.path(puff([(-104,-112),(-36,-172),(48,-182),(6,-112),(-60,-80)],[10,10,-3,3,2]),OR[5]); s.path(puff([(48,-182),(116,-134),(134,-24),(60,-60),(6,-112)],[11,11,3,4,3]),OR[2])
        ln('M-74 -138Q-40 -128 -22 -96M-52 -158Q-20 -146 -4 -122','#ffffff',4,opacity=.35); ln('M64 -150Q84 -118 80 -78M96 -128Q112 -96 104 -58',OR[1],5); ln('M-12 -176Q10 -140 6 -112',OR[2],5)
        # a corner that would not stay down shows the white back of the paper
        s.path('M30 -176Q58 -214 98 -206Q92 -170 112 -138Q74 -138 30 -176Z',PW2); s.path('M30 -176Q58 -214 98 -206Q84 -178 88 -158Q58 -160 30 -176Z',PW)
        # head: a wide lopsided diamond
        flap([(-134,-58),(-84,-112),(6,-104),(92,-122),(124,-62),(36,-2),(-52,4)],[9,3,3,8,9,7,8],OR[4])
        s.path(puff([(-134,-58),(-84,-112),(6,-104),(-18,-52)],[8,3,2,4]),OR[6]); s.path(puff([(6,-104),(92,-122),(124,-62),(36,-2),(-18,-52)],[3,8,9,7,-4]),OR[3]); s.path(puff([(124,-62),(36,-2),(-18,-52),(48,-54)],[8,6,-3,-6]),OR[2])
        ln('M-108 -78Q-70 -74 -40 -58M-76 -100Q-44 -92 -16 -72','#ffffff',4,opacity=.5); ln('M34 -106Q42 -84 30 -66M70 -110Q82 -86 72 -62',OR[2],5)
        # eyes on two crooked bumps
        flap([(-112,-94),(-100,-146),(-52,-150),(-36,-100)],[7,9,8,-4],OR[5]); s.path(puff([(-52,-150),(-36,-100),(-66,-98),(-72,-148)],[8,-3,0,3]),OR[3])
        flap([(28,-106),(36,-150),(84,-160),(102,-112)],[6,8,9,-3],OR[4]); s.path(puff([(84,-160),(102,-112),(66,-106),(62,-155)],[8,-2,0,3]),OR[2])
        s.circle(-76,-122,21,'#fff8ea'); s.circle(-82,-117,11,DK); s.circle(-86,-122,4,'#ffffff'); s.circle(66,-134,17,'#fff8ea'); s.circle(71,-140,9,DK); s.circle(68,-144,3.4,'#ffffff')
        # crooked mouth fold and nostrils
        ln('M-106 -46Q-70 -14 -22 -26T46 -28T100 -62','#7d2416',7.5); ln('M-104 -36Q-66 -4 -22 -15T48 -17',OR[6],4,opacity=.8); s.circle(-24,-74,4,'#8f2d1e'); s.circle(6,-78,4,'#8f2d1e')
        # front feet, one long, one short
        flap([(-64,-14),(-26,-8),(-54,34),(-112,38),(-104,18)],[2,3,5,4,3],OR[4]); s.path(puff([(-54,34),(-112,38),(-104,18),(-60,14)],[5,4,2,0]),OR[5]); ln('M-92 22L-98 35M-76 20L-78 35',OR[2],4)
        flap([(28,-10),(64,-20),(84,14),(66,30),(30,24)],[2,3,4,4,3],OR[2]); s.path(puff([(84,14),(66,30),(30,24),(44,6)],[4,3,2,1]),OR[3]); ln('M52 14L50 26M66 12L68 25',OR[1],4)
        # sticky tape that holds it together
        s.poly([(98,-76),(150,-104),(163,-82),(112,-52)],'#fff6c8',opacity=.82); ln('M104 -70L156 -98','#ffffff',4,opacity=.9)
FX,FY=934,810
s.path(f'M{FX-196} {FY+6}Q{FX-60} {FY+58} {FX+150} {FY+40}Q{FX+214} {FY+30} {FX+196} {FY+4}L{FX+110} {FY-20}Z',DK,opacity=.26)
frog(FX,FY,.92,3)
hand(1036,566,30,1.05)

# ------------------------------------------------------------------ Chip with the magnifying glass, on a stack of paper packs
CH,CHX,CHY='#ffc93c',146,630; CZ=200
def slab(X0,X1,Z0,Z1,Y0_,Y1_,top,front,side=None):
    a,b,c_,d=pj(X0,Y1_,Z0),pj(X1,Y1_,Z0),pj(X1,Y1_,Z1),pj(X0,Y1_,Z1); s.poly([a,b,c_,d],top); s.poly([pj(X0,Y0_,Z0),pj(X1,Y0_,Z0),b,a],front); s.poly([pj(X1,Y0_,Z0),pj(X1,Y0_,Z1),c_,b],side or darken(front,.25))
def stack():
    s.poly([pj(-1.62,0,1.88),pj(-1.03,0,1.86),pj(-.92,0,2.02),pj(-1.02,0,2.24),pj(-1.6,0,2.24)],DK,opacity=.28)
    for k,(dx,q) in enumerate(((0,'#ff5a4e'),(.03,'#8f7bff'),(-.02,'#4fc6bd'))): slab(-1.60+dx,-1.06+dx,1.90,2.22,.042*k,.042*k+.040,lighten(q,.25),q)
stack()
def hat():
    """a checked detective hat with a peak in front and behind; 0,0 = middle of the brim"""
    A,B,C_,D_='#c98a5a','#a8653f','#7a4030','#f0c08a'
    s.path('M-98 -2Q-128 8 -134 28Q-108 34 -76 22L-40 4Z',C_); s.path('M98 -2Q128 8 134 28Q108 34 76 22L40 4Z',C_)
    d='M-94 8C-96 -84 -46 -104 0 -104C46 -104 96 -84 94 8Q0 26 -94 8Z'; s.path(d,A)
    inside(d,('M20 -110C70 -80 80 -30 70 30H110V-110Z',B),('M-68 -110V30M-22 -110V30M24 -110V30M70 -110V30','none',dict(stroke=B,sw=9,opacity=.75)),('M-110 -72H110M-110 -32H110','none',dict(stroke=B,sw=9,opacity=.75)),('M-45 -110V30M1 -110V30M47 -110V30M-110 -52H110M-110 -12H110','none',dict(stroke=D_,sw=3.5,opacity=.8)))
    s.path('M-94 6Q0 26 94 6L96 22Q0 44 -96 22Z',C_); s.path('M-30 -102Q0 -122 30 -102L14 -92H-14Z',C_); s.circle(0,-106,9,B); s.path('M-80 -28C-76 -66 -56 -84 -34 -90',stroke='#ffe0b0',sw=6)
s.chip(CHX,CHY,CZ,pose='stand',mood='joy',color=CH,shoes='#e8446a',arms=False,shadow=False,look=(5,-2))
with s.at(CHX,CHY-104,1.0,-4): hat()
LX,LY,LR=300,500,96                                              # centre and radius of the lens
def lens():
    ha=rad(104); hx,hy=LX+cos(ha)*LR*1.04,LY+sin(ha)*LR*1.04; ex,ey=LX+cos(ha)*LR*2.12,LY+sin(ha)*LR*2.12
    s.circle(LX+7,LY+12,LR+10,DK,opacity=.22)
    cp=s.clip(f'<circle cx="{LX}" cy="{LY}" r="{LR}"/>'); s.raw(f'<g clip-path="{cp}">'); s.circle(LX,LY,LR,lin(LX,LY-LR,LX,LY+LR,(0,'#dff8f2'),(1,'#9fdcd8')))
    tip=(LX-34,LY+8); s.poly([tip,(LX+140,LY-34),(LX+140,LY+150)],OR[3]); s.poly([tip,(LX+140,LY-34),(LX+140,LY+36)],OR[5]); s.poly([tip,(LX+140,LY+100),(LX+140,LY+150)],OR[2]); ln(P([tip,(LX+140,LY-34)],False),OR[7],5); ln(P([tip,(LX+140,LY+36)],False),OR[1],3)
    s.raw('</g>')
    ln(f'M{LX-50} {LY+8}h-18M{LX-47} {LY-8}l-15 -8M{LX-47} {LY+24}l-15 9','#ff5a4e',6.5)
    s.circle(LX,LY,LR,'none',stroke='#8f4a34',sw=17); s.circle(LX,LY,LR,'none',stroke='#f5bd78',sw=8); s.path(f'M{LX-LR*.60} {LY-LR*.36}A{LR*.7} {LR*.7} 0 0 1 {LX-LR*.12} {LY-LR*.70}',stroke='#ffffff',sw=9)
    ln(f'M{f1(hx)} {f1(hy)}L{f1(ex)} {f1(ey)}','#8f4a34',26); ln(f'M{f1(hx+(ex-hx)*.22)} {f1(hy+(ey-hy)*.22)}L{f1(ex)} {f1(ey)}','#ff5a4e',19); ln(f'M{f1(hx+(ex-hx)*.26-5)} {f1(hy+(ey-hy)*.26)}L{f1(hx+(ex-hx)*.8-5)} {f1(hy+(ey-hy)*.8)}','#ffa99a',5); return (hx+(ex-hx)*.62,hy+(ey-hy)*.62)
gx,gy=lens()
s.arm(CHX+.47*CZ,CHY+.10*CZ,CHX+.66*CZ,CHY+.36*CZ,gx,gy,CZ,CH); s.glove(gx,gy,CZ)
s.arm(CHX-.47*CZ,CHY+.10*CZ,CHX-.74*CZ,CHY+.34*CZ,CHX-.575*CZ,CHY+.66*CZ,CZ,CH)
with s.at(CHX-.33*CZ,CHY+.60*CZ,1,-9):                          # the order slip: the record that was put to the AI
    s.rect(-45,-46,92,106,DK,r=7,opacity=.28); s.rect(-50,-52,92,106,'#fff6e4',r=7); s.rect(-42,-44,76,64,'#bfe9e2',r=5); s.raw('<use href="#cs1-mini" transform="translate(-7 -6) scale(1.16)"/>'); s.rect(-42,29,58,6,'#d9b48c',r=3); s.rect(-42,41,40,6,'#d9b48c',r=3)
s.glove(CHX-.575*CZ,CHY+.66*CZ,CZ)

# ------------------------------------------------------------------ Chip's two cards, loose paper in front
def card(x,y,w,h,text,rot=0,wob=0):
    """a folded card standing on the table; x,y = middle of its lower edge"""
    with s.at(x,y,1,rot):
        s.poly([(-w/2+6,4),(w/2+40,10),(w/2+70,-8),(w/2,-14)],DK,opacity=.28); s.poly([(-w/2+16,-h),(w/2+18,-h-12),(w/2+26,-6),(w/2,0)],'#d9b48c')
        d=P([(-w/2,0),(-w/2+5,-h),(w/2-5,-h),(w/2,0)]) if not wob else puff([(-w/2,2),(-w/2+7,-h-3),(w/2-9,-h+4),(w/2,-2)],[2,3,2,-3]); s.path(d,'#fff6e4'); s.path(f'M{-w/2+16} {-14}H{w/2-16}',stroke='#f0c98f',sw=5) if not wob else s.path(f'M{-w/2+18} -13q{(w-36)/8} -9 {(w-36)/4} 0t{(w-36)/4} 0t{(w-36)/4} 0t{(w-36)/4} 0',stroke='#f0c98f',sw=5)
        s.label(0,-h/2-5,text,size=48,color=INK,weight=800)
card(566,934,414,90,'Crisp: practiced'); card(968,938,322,88,'Wobbly: new',1.6,1)
def sheet(x,y,w,q,lift=0):
    """a loose square of the same orange paper on the robot's side"""
    a,b,c_,d=(x-w*.52,y),(x+w*.06,y-w*.17),(x+w*.55,y+w*.02),(x-w*.02,y+w*.20); s.poly([(p[0]+5,p[1]+7) for p in (a,b,c_,d)],DK,opacity=.25); s.poly([a,b,c_,d],q); s.line(*a,*d,lighten(q,.35),3); s.line(*a,*b,lighten(q,.2),2)
    if lift: s.path(f'M{f1(c_[0])} {f1(c_[1])}Q{f1(c_[0]-w*.07)} {f1(c_[1]-w*.13)} {f1(c_[0]-w*.17)} {f1(c_[1]-w*.10)}Q{f1(c_[0]-w*.14)} {f1(c_[1]-w*.01)} {f1(c_[0]-w*.16)} {f1(c_[1]+w*.05)}Z','#fff0dc')
for x,y,w,q,l in ((1398,918,146,OR[2],0),(1412,911,146,OR[3],0),(1402,904,146,OR[4],1)): sheet(x,y,w,q,l)
s.save('/home/user/sky-book/art/cornell-shmatikov-1.svg')
