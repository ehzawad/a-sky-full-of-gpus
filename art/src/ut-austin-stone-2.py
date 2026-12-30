import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A museum at dusk. The row of paintings is one ball game, moment by moment, and about half are covered with cloth.
# One lamp is on: Chip sees only that frame, and it is covered. The path in the small notebook tells Chip where the hidden ball must be now.
s=Scene('ut-austin-stone-2','coral-dusk',title='A notebook that remembers the ball',
  desc='In a long museum gallery at dusk, a row of golden picture frames shows moments of one ball game. Some frames are covered with dark cloth. A single lamp shines on one covered frame, where Chip holds a notepad with the path of the ball and points a stick at the spot on the cloth where the ball should be now. A cat stares at the ball in an uncovered painting.')
c=s.c; INK=c.ink; R=random.Random(7); cos,sin,rad=math.cos,math.sin,math.radians
TEAL,TEALD,TEALL='#2ec4b6','#1b979c','#8ff0df'; YEL,YELD,YELL='#ffd23f','#e39e1a','#fff0a8'; CREAM='#fff3ea'; CORAL,CORALD='#ff6b5a','#d63f55'
G0,G1,G2,G3='#ffe9a6','#ffc83f','#e0922a','#a8601c'                      # gold, light to dark
DUSK='#43155a'

# ------------------------------------------------------------------ helpers
def sm(pts,closed=True,k=1/6):
    n=len(pts); g=(lambda i:pts[i%n]) if closed else (lambda i:pts[max(0,min(n-1,i))]); d=f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if closed else n-1):
        a,b,e,f=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(e[0]-a[0])*k)} {f1(b[1]+(e[1]-a[1])*k)} {f1(e[0]-(f[0]-b[0])*k)} {f1(e[1]-(f[1]-b[1])*k)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if closed else '')
@contextlib.contextmanager
def inside(d):
    cp=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def pathd(pts): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+'Z'

# ------------------------------------------------------------------ the gallery wall in perspective: u runs along the wall, v is height, w is distance from the wall
CX,HY,F,TH,X0,Z0,EYE=800,480,1700,rad(40),262,1600,320
def P(u,v,w=0): X=X0+u*cos(TH)-w*sin(TH); Z=Z0-u*sin(TH)-w*cos(TH); return CX+F*X/Z,HY+F*(EYE-v)/Z
def K(u,w=0): return F/(Z0-u*sin(TH)-w*cos(TH))
def quad(pts,fill,**k): return s.poly([P(*p) for p in pts],fill,**k)
def strip(v0,v1,fill,u0=-2300,u1=520,w=0): quad([(u0,v0,w),(u1,v0,w),(u1,v1,w),(u0,v1,w)],fill)
H=800; FW,FH,VC,PITCH=410,404,428,480
NOW,LAST=0,1
BALL={-4:(.17,.80),-3:(.31,.68),-2:(.45,.56),-1:(.59,.44),0:(.73,.32)}
COVERED={-2,0,1}

s.rect(-2,-2,1604,1004,s.grad('#6a1850','#9c2350','#b52c54',angle=0))
# quiet wallpaper
d=''
for j in range(13):
    for i in range(-26,6):
        u,v=i*92+(46 if j%2 else 0),150+j*52
        q=[P(u,v+13),P(u+9,v),P(u,v-13),P(u-9,v)]
        if q[0][0]>-20 and q[0][0]<1620 and v<760: d+=pathd(q)
s.path(d,'#c23a5e',opacity=.38)
# dusk through the glass roof
cor=[P(u,H) for u in (-2300,-250)]
s.poly([(-4,-4),(1000,-4),P(-60,H),P(-2300,H)],s.grad('#2c1670','#7a2f9c','#ff7f7a',angle=78))
RIBS=[(P(u,H),P(u,H,900)) for u in range(-2160,200,240)]+[(P(-2300,H,247),P(500,H,247))]
def seg(px,py,a,b): vx,vy=b[0]-a[0],b[1]-a[1]; q=max(0,min(1,((px-a[0])*vx+(py-a[1])*vy)/(vx*vx+vy*vy))); return math.hypot(px-a[0]-q*vx,py-a[1]-q*vy)
got=[]
for _ in range(4000):                                     # stars between the ribs of the glass roof, never cut by one
    x,y,z=R.uniform(16,760),R.uniform(14,200),R.choice([4,5,6,8])
    if len(got)<22 and y<176-x*.232 and math.hypot(x-138,y-78)>70 and all(math.hypot(x-a,y-b)>46 for a,b in got) and min(seg(x,y,*r) for r in RIBS)>z+5: got.append((x,y)); e=z*.3; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z','#fff3d0')
s.path('M128 34A44 44 0 1 0 176 96A36 36 0 1 1 128 34Z','#fff3d0')
for u in range(-2160,200,240): s.line(*P(u,H),*P(u,H,900),'#4a1a5e',9*K(u)); s.line(*P(u,H),*P(u,H,900),'#b0568e',2.5*K(u))
s.poly([P(-2300,H,240),P(500,H,240),P(500,H,255),P(-2300,H,255)],'#4a1a5e')
strip(H-8,H+14,'#ffd9a0'); strip(H-26,H-8,G2); strip(H-52,H-26,'#f3b45c'); strip(H-60,H-52,'#7a3a2a')
# wainscot
strip(0,150,'#5c1747'); strip(150,164,G2); strip(158,164,G0); strip(0,22,'#3f0f3a')
for i in range(-20,5):
    u=i*120; quad([(u+12,38),(u+108,38),(u+108,134),(u+12,134)],'#701f52'); s.path('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in (P(u+12,38),P(u+12,134),P(u+108,134))),stroke='#96356a',sw=3)

# floor: warm wood squares
s.poly([P(-2300,0),P(520,0),(1604,1004),(-4,1004)],s.grad('#c4566a','#f08a5e','#ffad6a',angle=70))
d='';T=150
for i in range(-20,6):
    for j in range(0,12):
        if (i+j)%2:
            q=[P(i*T,0,j*T),P((i+1)*T,0,j*T),P((i+1)*T,0,(j+1)*T),P(i*T,0,(j+1)*T)]
            if Z0-(i+1)*T*sin(TH)-(j+1)*T*cos(TH)>240 and max(p[0] for p in q)>-10 and min(p[0] for p in q)<1610 and min(p[1] for p in q)<1010: d+=pathd(q)
s.path(d,'#c2456a',opacity=.42)

# ------------------------------------------------------------------ the lit part of the wall
CONE=[P(-92,VC+FH/2+40,74),P(92,VC+FH/2+40,74),P(330,0),P(-330,0)]; CONE2=[P(-80,VC+FH/2+40,74),P(80,VC+FH/2+40,74),P(225,0),P(-225,0)]
s.poly(CONE,'#ff7a55',opacity=.62); s.poly(CONE2,'#ffb35e',opacity=.5)
s.path(sm([P(-330,0),P(-200,0),P(0,0),P(200,0),P(330,0),P(392,0,130),P(330,0,290),P(140,0,400),P(-120,0,410),P(-330,0,300),P(-396,0,140)]),'#ffe28a',opacity=.72)

# ------------------------------------------------------------------ frames
def frame(n):
    u0=n*PITCH; k=K(u0); lit=n==NOW; cov=n in COVERED; w=26
    dim=lambda q:q if lit else mix(q,'#a03a24' if int(q[1:3],16)>150 else '#1d3f9c' if int(q[3:5],16)>120 else DUSK,.22 if n<NOW else .34)
    L=lambda a,b,ww=w:P(u0+(a-.5)*FW,VC+(.5-b)*FH,ww)
    q=lambda a0,b0,a1,b1,col,ww=w,**kw: s.poly([L(a0,b0,ww),L(a1,b0,ww),L(a1,b1,ww),L(a0,b1,ww)],col,**kw)
    s.poly([L(.03,.05,0),L(1.10,.05,0),L(1.10,1.09,0),L(.03,1.09,0)],NIGHT,opacity=.34)                       # shadow on the wall
    s.poly([L(1,0),L(1,0,0),L(1,1,0),L(1,1)],dim(G3))                                                          # side of the frame
    t=.085; m=.03
    for pts,col in (([(0,0),(1,0),(1-t,t),(t,t)],G0),([(0,0),(t,t),(t,1-t),(0,1)],G1),([(1,0),(1,1),(1-t,1-t),(1-t,t)],G2),([(0,1),(t,1-t),(1-t,1-t),(1,1)],'#c97d22')): s.poly([L(*p) for p in pts],dim(col))
    for pts,col in (([(t,t),(1-t,t),(1-t-m,t+m),(t+m,t+m)],G3),([(t,t),(t+m,t+m),(t+m,1-t-m),(t,1-t)],G3),([(1-t,t),(1-t,1-t),(1-t-m,1-t-m),(1-t-m,t+m)],G1),([(t,1-t),(t+m,1-t-m),(1-t-m,1-t-m),(1-t,1-t)],G0)): s.poly([L(*p) for p in pts],dim(col))
    for i in range(1,8):                                                                                       # beads along the frame
        for a,b in ((i/8,t/2),(i/8,1-t/2),(t/2,i/8),(1-t/2,i/8)): x,y=L(a,b); s.ellipse(x,y,6.5*k*.86,6.5*k,dim(G3)); s.ellipse(x-1*k,y-1.4*k,4.6*k*.86,4.6*k,dim('#fff3c4'))
    i0,i1=t+m,1-t-m; I=lambda a,b: L(i0+(i1-i0)*a,i0+(i1-i0)*b)
    iq=lambda a0,b0,a1,b1,col,**kw: s.poly([I(a0,b0),I(a1,b0),I(a1,b1),I(a0,b1)],col,**kw)
    iq(0,0,1,1,dim('#1fb5b0'))
    if not (cov and n>=NOW):
        s.poly([I(0,0),I(1,0),I(1,.30),I(0,.62)],dim('#3fd0c4')) if not cov else None
    if n<NOW:
        court(I,k,n,dim)
        s.poly([I(0,0),I(1,0),I(1,.05),I(.05,.05),I(.05,1),I(0,1)],NIGHT,opacity=.22)
    # brass picture lamp
    a,b=P(u0,VC+FH/2,w),P(u0,VC+FH/2+52,64); s.line(*a,*b,dim(G3),9*k); e0,e1=P(u0-92,VC+FH/2+46,74),P(u0+92,VC+FH/2+46,74)
    if lit: pass
    if cov: cloth(L,k,n,dim,lit)
    if lit: s.poly(CONE,'#ff7fe0',opacity=.17); s.poly(CONE2,'#ffc2f4',opacity=.22)
    s.line(*e0,*e1,dim(G3),25*k); s.line(*e0,*e1,dim(G1),19*k); s.line(e0[0],e0[1]-5*k,e1[0],e1[1]-5*k,dim(G0),4.5*k)
    f0,f1_=P(u0-84,VC+FH/2+36,76),P(u0+84,VC+FH/2+36,76); s.line(*f0,*f1_,'#fffbe0' if lit else dim('#6b4a5e'),8*k)
def court(I,k,n,dim):
    line=dim('#9cf2e6'); pt=lambda a,b:I(a,b)
    s.path('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in (pt(.045,.05),pt(.955,.05),pt(.955,.95),pt(.045,.95)))+'Z',stroke=line,sw=5*k)
    for j in range(7): a,b=pt(.5,.10+j*.125),pt(.5,.10+j*.125+.062); s.line(*a,*b,line,6*k)
    p=(n+4)/4; ly,ry=.62-.10*p,.52-.18*p
    for x,y,col in ((.12,ly,CORAL),(.88,ry,YEL)):
        q=[pt(x-.028,y-.14),pt(x+.028,y-.14),pt(x+.028,y+.14),pt(x-.028,y+.14)]; s.poly([(a+3*k,b+4*k) for a,b in q],NIGHT,opacity=.25); s.poly(q,dim(col),dim(col),5*k)
    bx,by=BALL[n]; W_=1.27; ring=lambda r,dx=0,dy=0:[pt(bx+dx+W_*r*cos(t*pi2/28),by+dy+r*sin(t*pi2/28)) for t in range(28)]
    s.poly(ring(.078,.018,.026),NIGHT,opacity=.28); s.poly(ring(.078),'#ffffff'); s.poly([pt(bx+W_*.078*cos(rad(a)),by+.078*sin(rad(a))) for a in range(-20,151,10)]+[pt(bx+W_*(.05*cos(rad(a))-.012),by+.05*sin(rad(a))-.012) for a in range(150,-21,-15)],'#cfd8ff')
pi2=2*math.pi
def cloth(L,k,n,dim,lit):
    """a velvet cloth hung over the frame"""
    base,hi,lo,deep=('#6a3fc4','#8f66ea','#4f2a9e','#3b1d7a') if lit else ('#4a2a92','#6a45bd','#38207a','#28165c')
    rr=random.Random(n*7+3); A0,A1=.035,.965; X=lambda a:A0+(A1-A0)*a; hem=lambda a:.875+.026*sin(a*12.5+n)+.016*sin(a*27+2*n)
    top=[L(X(a/14),-.03+.012*sin(a*1.9+n)) for a in range(15)]; bot=[L(X(a/22),hem(a/22)) for a in range(22,-1,-1)]
    s.raw(f'<g transform="translate({f1(6*k)} {f1(12*k)})">'); s.path(sm(bot,False)+f'L{f1(L(A0,.02)[0])} {f1(L(A0,.02)[1])}L{f1(L(A1,.02)[0])} {f1(L(A1,.02)[1])}Z',NIGHT,opacity=.34); s.raw('</g>')
    d=sm(top,False)+'L'+sm(bot,False)[1:]+'Z'; s.path(d,base)
    with inside(d):
        for a,wd,col in ((.02,.05,hi),(.13,.055,lo),(.25,.045,hi),(.33,.07,lo),(.47,.05,hi),(.56,.06,lo),(.69,.05,hi),(.78,.065,lo),(.91,.04,hi),(.98,.06,deep)):
            j=rr.uniform(-.015,.015); s.path(sm([L(X(q),b) for q,b in ((a+j,-.06),(a+j+wd*.5,-.06),(a+j+wd*.9,.45),(a+j+wd*1.5,1),(a+j-wd*.6,1),(a+j-wd*.1,.45))]),col)
        e=sm([L(X(a/22),hem(a/22)-.028) for a in range(23)],False); s.path(e,stroke=mix(G1,base,.08 if lit else .3),sw=9*k)
        for a0,a1,yy,col in ((0,1,.13,lo),(1,0,.10,hi)): s.path(f'M{f1(L(X(a0),-.02)[0])} {f1(L(X(a0),-.02)[1])}Q{f1(L(.5,yy)[0])} {f1(L(.5,yy)[1])} {f1(L(X(a1),.03)[0])} {f1(L(X(a1),.03)[1])}',stroke=col,sw=6*k)
    s.path(sm(top,False),stroke=hi,sw=7*k)
for n in (-4,-3,-2,-1,1,0): frame(n)
def onwall(u,v,text,size,w,h,ww=30,fill=CREAM,col=INK):
    """paper label that follows the slope of the wall"""
    x,y=P(u,v,ww); a,b=P(u-40,v,ww),P(u+40,v,ww); sl=(b[1]-a[1])/(b[0]-a[0]); s.raw(f'<g transform="matrix(1 {sl:.4f} 0 1 {f1(x)} {f1(y)})">'); s.rect(-w/2+3,-h/2+6,w,h,NIGHT,r=9,opacity=.32); s.rect(-w/2,-h/2,w,h,fill,r=9); s.label(0,0,text,size=size,color=col,weight=800); s.raw('</g>')
onwall(-2*PITCH+16,VC-10,'Covered',36,164,60)

# ------------------------------------------------------------------ rope in front of the wall
def rope(u0,u1,w=150,h=168):
    q=[P(u0+(u1-u0)*i/12,h-62*(1-(2*i/12-1)**2),w) for i in range(13)]; k=K((u0+u1)/2,w); s.path(sm(q,False),stroke='#7a1840',sw=20*k); s.path(sm(q,False),stroke=CORAL,sw=14*k); s.raw(f'<g transform="translate(0 {f1(-3*k)})">'); s.path(sm(q,False),stroke='#ffb09c',sw=3.6*k); s.raw('</g>')
def post(u,w=150):
    (x,y0),(_,y1)=P(u,0,w),P(u,190,w); k=K(u,w); s.ellipse(x+8*k,y0+3*k,40*k,10*k,NIGHT,opacity=.3); s.ellipse(x,y0,34*k,9*k,G3); s.ellipse(x,y0-5*k,34*k,9*k,G1); s.rect(x-8*k,y1,16*k,y0-y1-4*k,G1); s.rect(x+2*k,y1,6*k,y0-y1-4*k,G2); s.rect(x-13*k,y1+14*k,26*k,16*k,G2,r=5*k); s.circle(x,y1,16*k,G1); s.circle(x-5*k,y1-5*k,5*k,G0)
PO=[-1980,-1560,-1140,-720,-300]
for a,b in zip(PO,PO[1:]): rope(a,b)
for u in PO: post(u)

# ------------------------------------------------------------------ the sign
SX,SY=236,770
s.ellipse(SX+14,964,86,15,NIGHT,opacity=.3); s.ellipse(SX,960,74,15,G3); s.ellipse(SX,952,74,15,G1); s.ellipse(SX-6,949,52,8,G0); s.rect(SX-10,SY,20,184,G1); s.rect(SX+2,SY,8,184,G2)
s.rect(SX-160+8,SY-84+14,320,168,NIGHT,r=20,opacity=.32); s.rect(SX-160,SY-84,320,168,'#e3a98c',r=20); s.rect(SX-160,SY-84,320,158,CREAM,r=20); s.rect(SX-146,SY-70,292,130,'#4a1f7e',r=12); s.path(f'M{SX+146} {SY-30}V{SY+48}a12 12 0 0 1 -12 12H{SX-60}Q{SX+110} {SY+40} {SX+146} {SY-30}Z','#381462'); s.path(f'M{SX-134} {SY-22}V{SY-48}a10 10 0 0 1 10 -10H{SX-92}',stroke='#8d5fd0',sw=6)
s.label(SX,SY-4,'One frame\nat a time',size=48,color='#ffffff',weight=800,lh=1.08)

# ------------------------------------------------------------------ the cat wants the ball
def patch(d,q,shape):
    with inside(shape): s.path(d,q)
with s.at(632,936,1.12):
    PL='#6b3a78'; OR='#ff9a5c'; SH='#e3c4d8'
    s.ellipse(16,0,118,17,NIGHT,opacity=.3)
    s.path('M66 -16C120 -10 150 -34 134 -66C124 -86 104 -78 108 -62',stroke=PL,sw=22); s.path('M112 -50Q104 -66 112 -74',stroke=CREAM,sw=22)
    s.path('M40 -120C74 -138 76 -180 70 -212',stroke=CREAM,sw=30); s.path('M52 -124C82 -140 84 -178 78 -206',stroke=SH,sw=8); s.circle(70,-214,17,CREAM)
    bd='M-46 -128C-72 -108 -84 -78 -86 -52C-104 -34 -100 0 -72 3C-40 7 34 7 66 3C94 0 98 -32 80 -52C80 -84 70 -110 44 -128Z'; s.path(bd,CREAM); patch('M90 -140H20C60 -90 60 -30 34 10H110Z',SH,bd); patch('M-100 -150H-30C-6 -100 -44 -70 -100 -76Z',OR,bd); patch('M100 -92C40 -92 24 -40 60 10H110Z',PL,bd)
    s.path('M-42 2C-34 -28 -56 -50 -84 -48M34 2C26 -28 48 -50 76 -48',stroke=SH,sw=6)
    hd='M-58 -168C-58 -206 -34 -222 2 -222S62 -206 62 -168S36 -118 2 -118S-58 -130 -58 -168Z'
    with s.at(0,0,1,0):
        s.poly([(-54,-186),(-48,-246),(-10,-214)],OR); s.poly([(58,-186),(52,-246),(14,-214)],PL); s.path(hd,CREAM); patch('M-70 -230H-6C4 -190 -20 -160 -70 -164Z',OR,hd); patch('M20 -230H72V-160C44 -160 18 -190 20 -230Z',PL,hd); patch('M66 -190V-110H-30C30 -118 60 -150 58 -190Z',SH,hd)
        s.path('M-44 -214L-46 -230L-30 -217Z','#ffb9c4'); s.path('M48 -214L50 -230L34 -217Z','#ffb9c4')

# ------------------------------------------------------------------ Chip reads the notebook and points at the hidden ball
i0=.115; IN=lambda a,b: P((i0+(1-2*i0)*a-.5)*FW,VC+(.5-(i0+(1-2*i0)*b))*FH,34)
GX,GY=IN(*BALL[0]); k0=K(0)
g=[IN(BALL[0][0]+.122*cos(q*pi2/32),BALL[0][1]+.100*sin(q*pi2/32)) for q in range(32)]
s.path(sm(g),'#ffffff',opacity=.4); s.path(sm(g),stroke='#ffe14d',sw=8.5,dash='13 12')
CHX,CHY,CS=1112,694,288; k=CS/200; arm_=darken(TEAL,.12)
s.ellipse(CHX+14,930,176,22,'#a8453f',opacity=.6)
hx,hy=884,604; dx,dy=GX-hx,GY-hy; L_=math.hypot(dx,dy); ux,uy=dx/L_,dy/L_
def stick():
    a=(hx-ux*70,hy-uy*70); b=(GX-ux*44,GY-uy*44); s.line(*a,*b,'#6e3d1a',17); s.line(a[0]-2,a[1]-1,b[0]-2,b[1]-1,'#d99a56',10); s.circle(*b,13,CORALD); s.circle(b[0]-2,b[1]-2,10,CORAL)
stick()
s.chip(CHX,CHY,CS,pose='stand',mood='happy',color=TEAL,shoes=CORAL,arms=False,shadow=False,look=(6,2),hat='detective')
with s.at(CHX,CHY,k): s.path('M12 -44q14 -9 28 -2',stroke=NIGHT,sw=5); s.path('M-36 -38q12 -6 24 -2',stroke=NIGHT,sw=5)
s.path(f'M{f1(CHX-99*k)} {CHY+36}C{CHX-226} {CHY+50} {CHX-250} {CHY-30} {hx+6} {hy+10}',stroke=arm_,sw=17*k,cap='butt'); s.glove(hx,hy,CS); s.path(f'M{hx-15} {hy-8}l22 18',stroke='#d9d3ee',sw=6)
# notebook
NX,NY,NR=1426,716,5
with s.at(NX,NY,1,NR):
    w,h=286,270
    s.rect(-w/2+10,-h/2+16,w,h,NIGHT,r=16,opacity=.34); s.rect(-w/2-6,-h/2-2,w+12,h+10,'#8f2f74',r=16); s.rect(-w/2,-h/2+6,w,h-4,'#e9cdb9',r=10); s.rect(-w/2,-h/2,w,h-6,CREAM,r=10)
    s.path(f'M{-w/2} {-h/2+72}V{-h/2+10}a10 10 0 0 1 10 -10H{w/2-10}a10 10 0 0 1 10 10V{-h/2+72}Z',CORAL)
    s.label(0,-h/2+44,"Chip's memory",size=37,color=INK,weight=800)
    for q in range(8): x=-w/2+25+q*(w-50)/7; s.circle(x,-h/2+12,6.5,'#7a2340'); s.rect(x-4.5,-h/2-18,9,32,'#d8d0f0',r=4.5); s.rect(x+.5,-h/2-18,4,32,'#9d92c8',r=2)
    a0,b0,aw,ah=-122,-50,244,168; s.rect(a0,b0,aw,ah,'#c9f1ea',r=8,stroke=TEAL,sw=6)
    for q in range(5): s.line(a0+aw/2,b0+20+q*31,a0+aw/2,b0+34+q*31,'#7fd8cc',6)
    s.rect(a0+13,b0+100,11,46,CORAL,r=5); s.rect(a0+aw-24,b0+14,11,46,YELD,r=5)
    Q=lambda n:(a0+aw*(.155+.163*(n+4)),b0+ah*(.80-.142*(n+4))); A,B_=Q(-4),Q(0); ux2,uy2=(B_[0]-A[0]),(B_[1]-A[1]); l2=math.hypot(ux2,uy2); ux2/=l2; uy2/=l2
    s.arrow(A[0]+ux2*8,A[1]+uy2*8,B_[0]-ux2*19,B_[1]-uy2*19,color=CORALD,sw=6.5,head=19,dash='8 7')
    for n in (-4,-3,-2,-1): x,y=Q(n); s.circle(x,y,10,INK); s.circle(x,y,5.5,'#ffffff' if n not in COVERED else '#9a6cf0')
    s.raw(f'<circle cx="{f1(B_[0])}" cy="{f1(B_[1])}" r="16" fill="{YEL}" stroke="{INK}" stroke-width="4.5" stroke-dasharray="7 5.500"/>')
gx,gy=NX-138,NY+92
s.path(f'M{f1(CHX+99*k)} {CHY+36}C{CHX+182} {CHY+38} {CHX+146} {CHY+124} {gx} {gy}',stroke=arm_,sw=17*k,cap='butt'); s.glove(gx,gy,CS); s.path(f'M{gx-4} {gy-14}l24 8',stroke='#d9d3ee',sw=6)
s.speech(1432,240,'The ball should be here now',tail=(-172,294),size=44,maxw=240,color=INK)
s.save('/home/user/sky-book/art/ut-austin-stone-2.svg')
