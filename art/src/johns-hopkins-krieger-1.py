import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A sunny football stadium, seen from low on the grass. A giant soft football lies in an air ring that rises and sinks like slow breathing.
# Its two halves (the two ends of a cut tube) are being joined by one row of even stitches: five are done, four are only planned (mint).
# The coach has picked the plan with even gaps. Chip's needle goes in now, because the scoreboard shows the flat part of the wave, the pause between two breaths.
s=Scene('johns-hopkins-krieger-1','ocean-deep',title='Sewing a giant ball between two breaths',
 desc='In a sunny football stadium a giant orange football lies in two halves in a yellow air ring. Chip, on a ladder, pushes a huge curved needle through both edges. Five even white stitches already close the lower part of the seam, and mint dots show where the next ones will go. In front, a coach holds up the plan card with even gaps and keeps a second card, with extra stitches at the corners, under one arm. The scoreboard shows a wave that has just gone flat and a lit sign: Sew now.')
c=s.c; INK=c.ink; cos,sin,pi,rad,hyp=math.cos,math.sin,math.pi,math.radians,math.hypot
R=random.Random(11)

# ------------------------------------------------------------------ helpers
def smooth(P,closed=False,k=1/6):
    """soft curve through points"""
    n=len(P); g=(lambda i:P[i%n]) if closed else (lambda i:P[max(0,min(n-1,i))]); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        a,b,e,h=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(e[0]-a[0])*k)} {f1(b[1]+(e[1]-a[1])*k)} {f1(e[0]-(h[0]-b[0])*k)} {f1(e[1]-(h[1]-b[1])*k)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if closed else '')
def tail(d): return d[d.index('C'):]
def tube(q,c0=.9,c1=.9):
    """tapered limb through (x, y, width) points"""
    L,Q=[],[]; n=len(q)
    for i,(x,y,w) in enumerate(q):
        a,b=q[max(0,i-1)],q[min(n-1,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; l=hyp(dx,dy) or 1; L.append((x+dy/l*w/2,y-dx/l*w/2)); Q.append((x-dy/l*w/2,y+dx/l*w/2))
    def cap(p,o,k): l=hyp(p[0]-o[0],p[1]-o[1]) or 1; return (p[0]+(p[0]-o[0])/l*p[2]/2*k,p[1]+(p[1]-o[1])/l*p[2]/2*k)
    return smooth(([cap(q[0],q[1],c0)] if c0 else [])+L+([cap(q[-1],q[-2],c1)] if c1 else [])+Q[::-1],True,.17)
FAR='M-2000 -2000H4000V4000H-2000Z'
def solid(d,col,dx=6,dy=4,dk=None,lt=None,e=0):
    """a shape with a darker plane on its right and lower side and, if e, a light edge on the upper left"""
    s.path(d,col); g=f'<g clip-path="{s.clip(f"<path d=\'{d}\'/>")}">'
    if dx or dy: g+=f'<path d="{FAR}{d}" fill-rule="evenodd" fill="{dk or darken(col,.25)}" transform="translate({-dx} {-dy})"/>'
    if e: g+=f'<path d="{FAR}{d}" fill-rule="evenodd" fill="{lt or lighten(col,.4)}" transform="translate({e} {round(e*.8,1)})"/>'
    s.raw(g+'</g>')
def inside(shape,*draw):
    """paint (d, colour, opacity) clipped to a shape"""
    s.raw(f'<g clip-path="{s.clip(shape if shape[0]=="<" else f"<path d=\'{shape}\'/>")}">')
    for a in draw: s.path(a[0],a[1],opacity=a[2] if len(a)>2 else None)
    s.raw('</g>')
def fade(col,a0,a1,x1=0,y1=0,x2=0,y2=1):
    i=s._id('f'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{a0}"/><stop offset="1" stop-color="{col}" stop-opacity="{a1}"/></linearGradient>'); return f'url(#{i})'
def glow(col,o,mid=.45):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'

# ------------------------------------------------------------------ one camera for everything on the field: eye 1.6 above the grass, horizon at y = 700
FL,HY,EYE,X0=1500,700,1.6,800
def P(X,Y,Z): return X0+FL*X/Z, HY-FL*(Y-EYE)/Z

# ================================================================== sky
s.rect(-2,-2,1604,560,s.grad('#0a4a97','#1580cc','#4cc3ea','#b8f1f4'))
d=''
for k in range(26): a0,a1=rad(k*360/26+4),rad((k+.5)*360/26+4); d+=f'M70 40L{f1(70+2300*cos(a0))} {f1(40+2300*sin(a0))}L{f1(70+2300*cos(a1))} {f1(40+2300*sin(a1))}Z'
s.path(d,'#ffffff',opacity=.12)
s.circle(70,40,190,glow('#fff3b0',.95)); s.circle(70,40,74,'#fff0a0')
s.cloud(655,196,270,'#ffffff'); s.cloud(1120,176,240,'#ffffff')

# ================================================================== the stands: rows of fans that rise toward both sides
ROWS=14
def row(j,x):
    """where row j (0 = lowest) runs at x"""
    return 672-25.5*j-(j*9.5)*((x-800)/800)**2
STB='#0f4f96'
def rowline(j,dy=0): return smooth([(x,row(j,x)+dy) for x in range(-40,1641,140)])
s.path(rowline(ROWS,-6)+'V760H-40Z','#0c4384')
def fan(i,skin,hair,shirt,kind):
    m=lambda q,k=.3:mix(q,'#2f5fd0',k); sk,hr,sh=mix(skin,'#7a2f86',.20),m(hair,.22),m(shirt,.30); o=f'<g id="kr1f{i}">'
    if kind in (1,4): o+=f'<path d="M-13 24Q-23 6 -17 -15M13 24Q23 6 17 -15" fill="none" stroke="{sk}" stroke-width="7" stroke-linecap="round"/>'
    o+=f'<path d="M-19 44C-19 18 -11 13 0 13S19 18 19 44Z" fill="{sh}"/>'
    if kind==2: o+=f'<path d="M-15 0C-18 24 -14 26 0 26S18 24 15 0Z" fill="{hr}"/>'
    o+=f'<circle r="12.500" fill="{sk}"/>'.replace('.500','.5')
    o+={0:f'<path d="M-13.500 1C-16 -19 16 -19 13.500 1C9 -8 -9 -8 -13.500 1Z" fill="{hr}"/>',1:f'<path d="M-13 -2C-15 -19 15 -19 13 -2C6 -8 -6 -8 -13 -2Z" fill="{hr}"/>',2:f'<path d="M-14 3C-18 -20 18 -20 14 3C10 -9 0 -8 -14 3Z" fill="{hr}"/>',3:f'<path d="M-14 -2C-14 -19 14 -19 14 -2L22 1Q4 -5 -14 -2Z" fill="{sh}"/>',4:f'<path d="M-14 -1C-14 -20 14 -20 14 -1Z" fill="{sh}"/><circle cy="-17" r="4.500" fill="{m("#ffffff")}"/>',5:''}[kind].replace('.500','.5')
    if kind in (1,4): o+='<path d="M-5 4Q0 12 5 4Z" fill="#6b1f52"/>'
    else: o+='<path d="M-4.500 5Q0 9 4.500 5" fill="none" stroke="#4a1c4a" stroke-width="2.200" stroke-linecap="round"/>'.replace('.500','.5').replace('.200','.2')
    o+='<circle cx="-4.200" r="1.700" fill="#2c1a50"/><circle cx="4.200" r="1.700" fill="#2c1a50"/></g>'.replace('.200','.2').replace('.700','.7'); s.defs.append(o)
SK=['#8d5a3b','#f1c19b','#c68642','#5c3a26','#e0a47c']; HR=['#2a1230','#5c2f1a','#e0a13a','#1b0a22','#b8462a','#d9d3ee']; SH=['#ff8552','#ffe066','#3ae0b0','#ffffff','#ff6fa8','#8f7bff','#ffb347']
for i in range(26): fan(i,SK[i%5],HR[(i*5+i//6)%6],SH[(i*3+i//7)%7],(0,3,1,2,0,4)[i%6])
AISLE=[(150,-.10),(1300,.12),(1530,.16)]
for j in range(ROWS,-1,-1):
    if j==5:                                              # the posts of the scoreboard stand among the seats, with the next rows of fans in front of them
        for px in (1244,1500): s.rect(px-12,280,24,300,'#0a3566'); s.rect(px+2,280,10,300,'#06245c')
    k=1.0-j*.012; u=''; x=-20+R.uniform(0,30)
    while x<1620:
        near=any(abs(x-(a+t*(672-row(j,a))*1.0))<23 for a,t in AISLE)
        if not(near) and (x<700 or x>1130) and R.random()<.93: u+=f'<use href="#kr1f{R.randrange(26)}" x="{x:.0f}" y="{row(j,x)-15+R.uniform(-3,3):.0f}"/>'
        x+=R.uniform(33,40)
    s.raw(u)
    s.path(rowline(j,8)+'V760H-40Z',mix('#1a6fbe','#0f4f96',j%2*.8)); s.path(rowline(j,9),stroke='#4aa8e6',sw=3)
    for a,t in AISLE:
        xx=a+t*(672-row(j,a)); s.rect(xx-17,row(j,xx)-13,34,24,'#2f7cc6'); s.rect(xx-17,row(j,xx)+4,34,7,'#1f62ae')
s.path(rowline(ROWS+1,-4),stroke='#ffe066',sw=9)

def glowdot(x,y,r=15):
    s.circle(x,y,r*3.4,glow('#f4ff6a',.95)); s.circle(x,y,r,'#eaff4a'); s.circle(x-r*.25,y-r*.25,r*.5,'#ffffff')
# ================================================================== the scoreboard
def scoreboard(x,y,w,h):
    s.rect(x+8,y+14,w,h,'#06245c',r=28,opacity=.45); s.rect(x,y,w,h,'#d9861f',r=28); s.rect(x,y,w,h-9,'#ffd84a',r=28); s.path(f'M{x+9} {y+70}V{y+32}a22 22 0 0 1 22 -22H{x+110}',stroke='#fff2b0',sw=7)
    sx,sy,sw_,sh=x+22,y+22,w-44,h-112; s.rect(sx,sy,sw_,sh,'#071c46',r=14); cp=s.clip(f'<rect x="{sx}" y="{sy}" width="{sw_}" height="{sh}" rx="14"/>'); s.raw(f'<g clip-path="{cp}">')
    for k in range(1,9): s.rect(sx+k*sw_/9-1.5,sy,3,sh,'#123a80')
    for k in range(1,4): s.rect(sx,sy+k*sh/4-1.5,sw_,3,'#123a80')
    base=sy+sh-28; H=84; A=lambda q:sx+sw_*q
    s.rect(A(.605),sy,sw_*.4,sh,'#3ae0b0',opacity=.26)
    pts=[(A(-.02),base),(A(.02),base)]
    for q0,q1 in ((.03,.275),(.345,.605)):
        for k in range(0,11): u=k/10; pts.append((A(q0+(q1-q0)*u),base-H*(sin(pi*u)**2)))
    s.path(smooth(pts,k=1/6),stroke='#a8760f',sw=17,opacity=.55); s.path(smooth(pts,k=1/6),stroke='#ffd84a',sw=10); s.path(f'M{f1(A(.605))} {f1(base)}H{f1(A(.93))}',stroke='#3ae0b0',sw=13)
    s.raw('</g>'); glowdot(A(.93),base,13)
    s.label(A(.150),sy+31,'breath',size=33,color='#ffe066'); s.label(A(.460),sy+31,'breath',size=33,color='#ffe066'); s.label(A(.80),sy+76,'pause',size=46,color='#b4ffe9',weight=800)
    s.rect(sx,sy+sh+14,sw_,62,'#0f7f68',r=16); s.rect(sx,sy+sh+14,sw_,56,'#3ae0b0',r=16); s.path(f'M{sx+14} {sy+sh+32}q2 -9 12 -10H{sx+90}',stroke='#c4ffe9',sw=5); s.label(x+w/2+16,sy+sh+43,'Sew now!',size=50,color=INK,weight=900)
scoreboard(1158,14,428,284)

# ================================================================== the field
s.rect(-2,735,1604,269,s.grad('#2fd3a4','#1fb98f','#139a7a'))
VX=1190
for i in range(-26,14):
    x0,x1,y0,y1=VX+i*56,VX+(i+1)*56,735,1004; q=(y1-700)/(y0-700)
    if i%2: s.poly([(x0,y0),(x1,y0),(VX+(x1-VX)*q,y1),(VX+(x0-VX)*q,y1)],'#4be3b6',opacity=.55)
    elif i%4==0: s.poly([(x0-2,y0),(x0+2,y0),(VX+(x0-VX)*q+9,y1),(VX+(x0-VX)*q-9,y1)],'#eafff7',opacity=.9)
s.rect(-2,684,1604,54,'#0b3a78')
for i in range(17):
    x=-10+i*100; k=i%4; s.rect(x,692,92,38,('#ff8552','#ffe066','#3ae0b0','#ffffff')[k],r=5)
    if k==0: s.path(f'M{x+24} 711Q{x+46} 690 {x+68} 711Q{x+46} 732 {x+24} 711Z','#ffffff'); s.path(f'M{x+38} 711H{x+54}M{x+42} 706v10M{x+46} 706v10M{x+50} 706v10',stroke='#d65f36',sw=2.6)
    if k==1: s.poly([(x+46+(13 if q%2==0 else 5.5)*cos(rad(-90+36*q)),712+(13 if q%2==0 else 5.5)*sin(rad(-90+36*q))) for q in range(10)],'#1a55c8')
    if k==2: s.path(''.join(f'M{x+18+q*19} 700l10 11l-10 11' for q in range(3)),stroke='#0f7f68',sw=6)
    if k==3: s.path(f'M{x+14} 711'+''.join('q8 -14 16 0t16 0' for q in range(2)),stroke='#ff6fa8',sw=6)
s.rect(-2,735,1604,8,'#0f7f68',opacity=.6)

# ================================================================== the giant football
TH=rad(13); RB,LB=2.95,5.45; BC=(1.00,3.74,15.0)
U=(cos(TH),0,sin(TH)); V=(0,1,0); W=(sin(TH),0,-cos(TH)); CAM=(0,EYE,0)
H0,OPEN=-.085,.80                                          # the seam is closed below height H0, and gapes above it
def rr(t): a=min(1,abs(t)); return RB*max(0,1-a*a)**.74
def lift(h): return max(0,(h-H0)/(1-H0))**.74
def B(t,ph,sd):
    """a point on the ball: t from the seam (0) to the tip (1), ph around (0 = facing us, 90 degrees = top), sd = -1 left half, 1 right half"""
    h=sin(ph); q=lift(h); off=OPEN*q*(1-t)**2.4 if t<1 else 0; r=rr(t)*(1+.05*q*(1-t)**8); a=sd*(LB*t+off)
    return tuple(BC[i]+U[i]*a+r*(h*V[i]+cos(ph)*W[i]) for i in range(3))
def b2(t,ph,sd): return P(*B(t,ph,sd))
def facing(t,ph,sd):
    e=1e-3; t=min(max(t,e),1-2*e); p=B(t,ph,sd); a=[(x-y)/e for x,y in zip(B(t+e,ph,sd),p)]; b=[(x-y)/e for x,y in zip(B(t,ph+e,sd),p)]
    n=(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]); m=sum((p[j]-BC[j])*U[j] for j in range(3)); o=[p[i]-BC[i]-U[i]*m for i in range(3)]
    if sum(x*y for x,y in zip(n,o))<0: n=[-x for x in n]
    return sum(n[i]*(CAM[i]-p[i]) for i in range(3))
def limits(t,sd):
    lo=hi=0
    for k in range(200):
        if facing(t,rad(k),sd)<=0: hi=rad(k-.5); break
    for k in range(0,-200,-1):
        if facing(t,rad(k),sd)<=0: lo=rad(k+.5); break
    return lo,hi
TT=[0,.06,.13,.21,.30,.40,.50,.60,.70,.79,.87,.93,.97,1]
_lim={}
def lim(t,sd):
    if (t,sd) not in _lim: _lim[t,sd]=limits(t,sd)
    return _lim[t,sd]
def half(sd,base,shade,deep,lt,top_):
    top=[b2(t,lim(t,sd)[1],sd) for t in TT]; bot=[b2(t,lim(t,sd)[0],sd) for t in TT]; lo,hi=lim(0,sd); rim=[b2(0,lo+(hi-lo)*k/16,sd) for k in range(17)]
    d=smooth(rim)+tail(smooth(top))+tail(smooth(bot[::-1]))+'Z'
    if sd>0:                                             # we look into the right half: a thick edge and a dark inside
        ring=[b2(0,2*pi*k/28,sd) for k in range(28)]; s.path(smooth(ring,True),'#ffc09a'); cx=sum(p[0] for p in ring)/28; cy=sum(p[1] for p in ring)/28
        hole=smooth([(cx+(x-cx)*.90,cy+(y-cy)*.955) for x,y in ring],True); s.path(hole,s.grad('#34103a','#7a2247')); s.raw(f'<g clip-path="{s.clip(f"<path d=\'{hole}\'/>")}">')
        for q_,o_ in ((.62,.5),(.36,.35)): s.path(smooth([(cx+(x-cx)*q_+14*(1-q_),cy+(y-cy)*.93) for x,y in ring[-7:]+ring[:8]]),stroke='#a83a63',sw=6,opacity=o_)
        s.raw('</g>')
    s.path(d,base); q=lambda ph,T=TT:[b2(t,ph,sd) for t in T]
    ex=(max if sd<0 else min)(p[0] for p in rim)-sd*24
    low=f'L{f1(bot[-1][0])} 1100L{f1(ex)} 1100Z'; X=lambda ph:smooth([(ex,b2(0,ph,sd)[1])]+q(ph))+low
    s.raw(f'<g clip-path="{s.clip(f"<path d=\'{d}\'/>")}">')
    s.path(X(rad(-14)),shade); s.path(X(rad(-50)),deep)
    hl=[b2(.05+.80*k/9,rad(66-10*k/9),sd) for k in range(10)]; h2=[b2(.85-.80*k/9,rad(56-6*sin(pi*k/9)-9*(k/9)),sd) for k in range(10)]; s.path(smooth(hl+h2,True),lt)
    dots=''
    for a in range(-80,96,7):                            # leather grain
        for k in range(1,30):
            t=k/30+(.017 if (a//7)%2 else 0); u=min(.97,t)
            if .575<u<.745 or lim(round(u,2),sd)[0]+.06>rad(a) or rad(a)>lim(round(u,2),sd)[1]-.06 or u<.10: continue
            x,y=b2(u,rad(a),sd); dots+=f'M{f1(x)} {f1(y)}h0'
    s.path(dots,stroke=deep,sw=4.6,opacity=.34)
    for a in (47,-41): s.path(smooth(q(rad(a))),stroke=deep,sw=6)
    w=lambda t:[b2(t,lim(t,sd)[0]+(lim(t,sd)[1]-lim(t,sd)[0])*k/14,sd) for k in range(15)]
    A,Z=w(.60),w(.72); z=smooth(A)+'L'+smooth(Z[::-1])[1:]+'Z'; s.path(z,'#fff8ec'); s.raw(f'<g clip-path="{s.clip(f"<path d=\'{z}\'/>")}">'); s.path(X(rad(-14)),'#dccbe8'); s.path(X(rad(-50)),'#ab95cc'); s.raw('</g></g>')
    return d,rim

# ------------------------------------------------------------------ the air ring under the ball
TC,TA,TB,TR=(.96,.60,14.9),4.55,2.55,.60
def ringpt(u,v,m=1):
    r=[TB*cos(u)*U[i]+TA*sin(u)*W[i] for i in range(3)]; l=math.sqrt(sum(q*q for q in r)); r=[q/l for q in r]; n=[cos(v)*r[i]+sin(v)*V[i] for i in range(3)]
    p=[TC[i]+TA*cos(u)*U[i]+TB*sin(u)*W[i]+TR*m*n[i] for i in range(3)]; return p,sum(n[i]*(CAM[i]-p[i]) for i in range(3))
def ringlim(u):
    best=max(range(-180,180,5),key=lambda k:ringpt(u,rad(k))[1]); a=b=best
    while ringpt(u,rad(a))[1]>0 and best-a<200: a-=1
    while ringpt(u,rad(b))[1]>0 and b-best<200: b+=1
    return rad(a+.5),rad(b-.5)
def airring(front,n=22):
    cols=(('#ffd84a','#f2a92c','#c97b1e','#fff2b0'),('#fff6e2','#dccbe8','#ab95cc','#ffffff'))
    for i in sorted(range(n),key=lambda i:sin(2*pi*(i+.5)/n)):
        u0,u1=2*pi*i/n,2*pi*(i+1)/n
        if (sin((u0+u1)/2)>0)!=front: continue
        us=[u0+(u1-u0)*k/6 for k in range(7)]; puff=lambda k:1+.07*sin(pi*k/6)
        L=[ringlim(u) for u in us]; at=lambda k,f:P(*ringpt(us[k],L[k][0]+(L[k][1]-L[k][0])*f,puff(k))[0])
        up=[at(k,1) for k in range(7)]; dn=[at(k,0) for k in range(7)]; e1=[at(6,1-j/6) for j in range(7)]; e0=[at(0,j/6) for j in range(7)]
        d=smooth(up)+tail(smooth(e1))+tail(smooth(dn[::-1]))+tail(smooth(e0))+'Z'; a,b,dk,hi=cols[i%2]; s.path(d,a)
        m1=[at(k,.46) for k in range(7)]; m2=[at(k,.20) for k in range(7)]; inside(d,(smooth(m1)+tail(smooth(e1[3:]))+tail(smooth(dn[::-1]))+tail(smooth(e0[:4]))+'Z',b),(smooth(m2)+tail(smooth(e1[5:]))+tail(smooth(dn[::-1]))+tail(smooth(e0[:2]))+'Z',dk))
        if front and .17*pi<(u0+u1)/2<.83*pi: h=[at(k,.80) for k in range(1,6)]; s.path(smooth(h),stroke=hi,sw=11)
        if front:
            for e in ((e1,) if (u0+u1)/2<pi/2 else (e0,)): s.path(smooth(e),stroke='#b0661c',sw=4,opacity=.55)
s.ellipse(885,874,560,46,'#0c6f5e',opacity=.55)
airring(False)
dR,rimR=half(1,'#e2703c','#ba4f2e','#8f3a30','#ff9d62',0)
dL,rimL=half(-1,'#f08445','#c65d32','#9a4131','#ffb780',0)

# ------------------------------------------------------------------ the seam: five stitches done, four planned, a glowing dot at each end
def rimat(y,sd,t=0):
    """the point of a rim at height y in the picture"""
    a,b=lim(0,sd)
    for _ in range(40):
        m=(a+b)/2
        if b2(0,m,sd)[1]>y: a=m
        else: b=m
    return b2(t,(a+b)/2,sd)
Y0,Y1,N,DONE=720,202,9,5
YS=[Y0+(Y1-Y0)*(i+1)/(N+1) for i in range(N)]
s.path(smooth(rimR[5:]),stroke='#ffc09a',sw=6)
seam=[rimat(Y0+(YS[DONE-1]-14-Y0)*k/12,-1) for k in range(13)]
s.path(smooth(seam),stroke='#7a2a2a',sw=7)
s.path(smooth([rimat(YS[DONE-1]-10+(176-YS[DONE-1])*k/12,-1) for k in range(13)]),stroke='#ffd0a8',sw=6)
for i,y in enumerate(YS):
    a,b=rimat(y,-1,.075),rimat(y,1,.075)
    if i<DONE:
        for x_,y_ in (a,b): s.circle(x_,y_,10,'#7a2a2a')
        s.path(f'M{f1(a[0]+3)} {f1(a[1]+7)}L{f1(b[0]+3)} {f1(b[1]+7)}',stroke='#7a2a2a',sw=17); s.path(f'M{f1(a[0])} {f1(a[1])}L{f1(b[0])} {f1(b[1])}',stroke='#ffffff',sw=17); s.path(f'M{f1(a[0]+3)} {f1(a[1]+5)}L{f1(b[0]-1)} {f1(b[1]+5)}',stroke='#cfc3ea',sw=5)
    else:
        s.path(f'M{f1(a[0])} {f1(a[1])}L{f1(b[0])} {f1(b[1])}',stroke='#8ff5d8',sw=6,dash='1 13')
        for x_,y_ in (a,b): s.circle(x_,y_,12,'#0f7f68'); s.circle(x_,y_,8.5,'#5cf5cb')
GD=[rimat(Y0-6,-1),rimat(Y1-8,-1)]
for g_ in GD: glowdot(*g_)
airring(True)

# ================================================================== the ladder
LA,LB_,LC='#2f8dff','#8ccbff','#1a55c8'
def rail(x0,y0,x1,y1,w=17,dk=False): s.line(x0+3,y0+3,x1+3,y1+2,'#123c98' if dk else LC,w); s.line(x0,y0,x1,y1,LC if dk else LA,w-3 if dk else w-2); (None if dk else s.line(x0-4,y0,x1-4,y1,LB_,4))
LX=-36
s.ellipse(752+LX,936,150,15,'#0c6f5e',opacity=.6)
s.raw(f'<g transform="translate({LX} 0)">')
rail(700,676,694,906,13,True); rail(800,676,810,906,13,True)
for y in (742,816,890): q=(y-676)/258; xl,xr=670-38*q,834+38*q; s.rect(xl-4,y-1,xr-xl+8,18,LC,r=5); s.rect(xl-4,y-3,xr-xl+8,11,LB_,r=5)
rail(668,672,630,936); rail(836,672,874,936)
s.poly([(668,642),(836,642),(858,660),(646,660)],'#b9e2ff'); s.rect(646,659,212,17,LA,r=4); s.rect(646,670,212,8,LC,r=4); s.raw('</g>')

# ================================================================== Chip on the ladder
MI='#3ae0b0'; CX,CY,CZ=712,462,232; KK=CZ/200; RO=5
def on_chip(u,v): a=rad(RO); return CX+KK*(u*cos(a)-v*sin(a)),CY+KK*(u*sin(a)+v*cos(a))
AR=darken(MI,.12); SHO,SHD='#ff6fa8','#c93a7c'
def boot(x,y,rot,flip=False,k=1.16):
    with s.at(x,y,k,rot,flip): s.path('M-22 12a24 22 0 0 1 48 0Z',SHO); s.rect(-24,9,54,9,SHD,r=4.5); s.path('M-12 0a14 13 0 0 1 10 -8',stroke='#ffc0dc',sw=5)
hx,hy=on_chip(-36,92); s.path(f'M{f1(hx)} {f1(hy)}Q{f1(hx-26)} {f1(hy+50)} {f1(hx-66)} {f1(hy+42)}',stroke=AR,sw=20); boot(hx-80,hy+34,68)
hx,hy=on_chip(36,92); s.path(f'M{f1(hx)} {f1(hy)}Q{f1(hx+2)} {f1(hy+34)} {f1(hx-4)} {f1(hy+62)}',stroke=AR,sw=20); boot(hx,hy+62,0)
n0=len(s.out); s.chip(CX,CY,CZ,mood='happy',color=MI,arms=False,shadow=False,look=(6,-1),rotate=RO); del s.out[n0+1:n0+7]
s.out[n0:]=[o for o in s.out[n0:] if 'M-18 18q18 20 36 0' not in o]
with s.at(CX,CY,KK,RO):
    s.path('M-20 22Q2 32 20 18',stroke=NIGHT,sw=6); s.path('M4 27C10 27 17 24 20 19C28 28 27 42 17 43C8 43 4 36 4 27Z','#ff7fa0'); s.path('M13 28L16 36',stroke='#c93a6c',sw=3)
    s.path('M-36 -38q12 -9 25 -3M12 -44q14 -5 25 4',stroke=NIGHT,sw=5.5)
    # an old football helmet
    s.path('M-104 -44C-112 -150 -64 -196 0 -196S112 -150 104 -44C102 -30 82 -28 78 -44C76 -66 70 -80 58 -84H-58C-70 -80 -76 -66 -78 -44C-82 -28 -102 -30 -104 -44Z','#ffd84a')
    s.path('M34 -190C86 -176 110 -130 104 -44C102 -30 82 -28 78 -44C76 -66 70 -80 58 -84H46C70 -120 62 -164 34 -190Z','#f2a92c')
    s.path('M-17 -195C-6 -197 6 -197 17 -195C24 -160 24 -120 20 -84H-20C-24 -120 -24 -160 -17 -195Z','#ffffff'); s.path('M4 -196C10 -196 14 -195 17 -195C24 -160 24 -120 20 -84H8C12 -120 12 -160 4 -196Z','#dccbe8')
    s.path('M-84 -118C-78 -146 -62 -166 -40 -176',stroke='#fff2b0',sw=10); s.circle(-88,-70,8,'#c97b1e'); s.circle(88,-70,8,'#a8621a')

# ------------------------------------------------------------------ the needle and its thread
L5,R5=rimat(YS[DONE],-1,.075),rimat(YS[DONE],1,.075)
NA,NB,SAG=(808,318),(1222,316),100                        # eye end, tip, how far it bends down
NR=((NB[0]-NA[0])**2/4+SAG**2)/(2*SAG); NC=((NA[0]+NB[0])/2,(NA[1]+NB[1])/2+SAG-NR); a0,a1=math.atan2(NA[1]-NC[1],NA[0]-NC[0]),math.atan2(NB[1]-NC[1],NB[0]-NC[0])
def npt(u,off=0): a=a0+(a1-a0)*u; return NC[0]+(NR+off)*cos(a),NC[1]+(NR+off)*sin(a)
def nw(u): return 7.6*(1 if u<.88 else max(.04,1-((u-.88)/.12)**1.05))+(5*sin(pi*u/.12) if u<.12 else 0)
def needle():
    n=24; o=[npt(k/n,nw(k/n)) for k in range(n+1)]; i_=[npt(k/n,-nw(k/n)) for k in range(n+1)]; e=npt(-.022)
    d=smooth(o)+tail(smooth([o[-1],i_[-1]]))+tail(smooth(i_[::-1]))+f'Q{f1(e[0])} {f1(e[1])} {f1(o[0][0])} {f1(o[0][1])}Z'
    s.path(d,'#d6e6ff'); inside(d,(smooth([npt(k/n,nw(k/n)+2) for k in range(n+1)])+'L'+smooth([npt(k/n,nw(k/n)*.15) for k in range(n,-1,-1)])[1:]+'Z','#6f8fd0'))
    s.path(smooth([npt(.12+.7*k/8,-nw(.12+.7*k/8)*.45) for k in range(9)]),stroke='#ffffff',sw=4)
    s.path(smooth([npt(.034+.05*k/4) for k in range(5)]),stroke='#0a3566',sw=9)


def fist(x,y,k,rot,flip=False,n=3):
    """a white glove closed around a rod that runs left to right"""
    with s.at(x,y,k,rot,flip):
        s.path('M-25 -12C-26 -27 20 -30 26 -12C30 6 24 22 6 24C-14 26 -25 14 -25 -12Z','#cfc3ea'); s.path('M-25 -13C-25 -27 18 -29 23 -13C26 4 20 19 4 20C-14 22 -25 12 -25 -13Z','#ffffff')
        for i in range(n): xx=-15+i*14; s.line(xx+1.5,-8,xx+1.5,15,'#cfc3ea',14.5); s.line(xx,-9,xx,12,'#ffffff',12.5)
        s.line(-18,-15,4,-20,'#cfc3ea',14); s.line(-19,-17,3,-22,'#ffffff',11.5)
sL,sR=on_chip(-94,18),on_chip(94,20); h1,h2=npt(.195),npt(.33)
ls=rimat(YS[DONE-1],-1,.075); ey=npt(.058)
TH_=f'C{ls[0]-26:.0f} {ls[1]+78:.0f} {ls[0]-118:.0f} {ls[1]+66:.0f} {ls[0]-112:.0f} {ls[1]-18:.0f}S{ey[0]-34:.0f} {ey[1]+44:.0f} {ey[0]:.0f} {ey[1]:.0f}'
# the needle dives under the left edge, crosses the gap and comes out on the right
gapL=[rimat(YS[DONE]+q,-1) for q in (-70,-35,0,35)]; gapR=[rimat(YS[DONE]+q,1) for q in (35,0,-35,-70)]
zone='M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in ((0,0),(L5[0]+4,0),(L5[0]+4,800),(0,800)))+'Z'+smooth(gapL)+'L'+smooth(gapR)[1:]+'Z'+f'M{f1(R5[0]-2)} 0H1600V800H{f1(R5[0]-2)}Z'
for q in (L5,R5): s.ellipse(q[0],npt(.5)[1]-6,13,17,'#5a1f2a')
s.raw(f'<g clip-path="{s.clip(f"<path d=\'{zone}\'/>")}">'); needle(); s.raw('</g>')
s.arm(*sR,sR[0]+52,sR[1]+16,*h2,CZ,color=MI); fist(h2[0],h2[1],1.12,26)
s.arm(*sL,sL[0]+118,sL[1]+212,h1[0]-4,h1[1]+6,CZ,color=MI)
s.path(f'M{f1(ls[0]+3)} {f1(ls[1]+4)}'+TH_,stroke='#7a2a2a',sw=8,opacity=.4); s.path(f'M{f1(ls[0])} {f1(ls[1]-3)}'+TH_,stroke='#ffffff',sw=7); fist(h1[0],h1[1],1.12,40)

# ------------------------------------------------------------------ the pump that lets the ring breathe
def pump(x,y):
    s.ellipse(x+14,y+6,124,17,'#0c6f5e',opacity=.6)
    hs=f'M{x-84} {y-17}C{x-150} {y-14} {x-186} {y-58} {x-140} {y-128}'; s.path(hs,stroke='#0a3566',sw=34); s.path(hs,stroke='#2f8dff',sw=25); s.path(hs,stroke='#1a55c8',sw=25,dash='5 9',cap='butt')
    with s.at(x-134,y-138,1,33): s.rect(-25,-8,50,20,'#0a3566',r=6); s.rect(-19,-26,38,22,'#ff6fa8',r=6); s.rect(3,-26,16,22,'#c93a7c',r=6)
    n=5; T=y-168; hh=138/n
    for k in range(n):
        a=T+k*hh; s.poly([(x-64,a),(x+64,a),(x+84,a+hh/2),(x-84,a+hh/2)],'#ff9563'); s.poly([(x-84,a+hh/2),(x+84,a+hh/2),(x+64,a+hh),(x-64,a+hh)],'#c9552f'); s.poly([(x+30,a),(x+64,a),(x+84,a+hh/2),(x+40,a+hh/2)],'#e2703c'); s.poly([(x+40,a+hh/2),(x+84,a+hh/2),(x+64,a+hh),(x+30,a+hh)],'#a03d28')
    s.rect(x-92,y-32,184,32,'#0a3566',r=9); s.rect(x-92,y-32,184,9,'#2f6fc0',r=4.5); s.rect(x-82,T-24,164,26,'#0a3566',r=9); s.rect(x-82,T-24,164,8,'#2f6fc0',r=4)
    s.path(f'M{x-34} {T-24}V{T-50}a14 14 0 0 1 14 -14H{x+20}a14 14 0 0 1 14 14V{T-24}',stroke='#0a3566',sw=13); s.path(f'M{x-22} {T-64}H{x+22}',stroke='#ffd84a',sw=15)
    s.arrow(x,T+122,x,T+16,color='#ffffff',sw=17,head=40,both=True)
pump(1496,948)
def kit_(x,y):
    s.ellipse(x+8,y+4,118,13,'#0c6f5e',opacity=.6)
    # spool
    with s.at(x-52,y-4,1,0):
        s.ellipse(0,0,46,11,'#b8761c'); s.rect(-46,-13,92,13,'#d9921f'); s.ellipse(0,-13,46,11,'#ffd84a')
        d='M-34 -16C-40 -40 -40 -56 -34 -80H34C40 -56 40 -40 34 -16C14 -8 -14 -8 -34 -16Z'; s.path(d,'#ffffff'); inside(d,('M8 -90H50V0H-6C14 -30 16 -60 8 -90Z','#cfc3ea'))
        for q in range(5): s.path(f'M-36 {-28-q*12}Q0 {-17-q*12} 36 {-28-q*12}',stroke='#a99bd0',sw=3.5)
        s.ellipse(0,-82,46,11,'#d9921f'); s.ellipse(0,-90,46,11,'#ffe37a'); s.ellipse(0,-90,13,4,'#8a4f12')
    # tomato pincushion
    with s.at(x+54,y-2,1,0):
        for a,b,q in ((-26,-88,'#ffd84a'),(2,-104,'#8f7bff'),(30,-90,'#3ae0b0'),(60,-80,'#ffffff')): s.line(a*.5,-40,a,b,'#dbe8ff',4.5); s.circle(a,b,9,q); s.circle(a-3,b-3,3,'#ffffff')
        d='M-56 -28C-60 -62 -26 -70 0 -62C26 -70 60 -62 56 -28C52 -2 26 6 0 6S-52 -2 -56 -28Z'; s.path(d,'#ff4f6a'); inside(d,('M20 -80C40 -40 20 -4 -30 2L-20 20H80V-80Z','#cf2f55')); s.path('M-20 -62C-34 -40 -30 -14 -14 4M20 -62C34 -40 30 -14 14 4',stroke='#a81f48',sw=4); s.path('M-44 -40C-42 -50 -36 -54 -28 -56',stroke='#ffb0bd',sw=6)
        s.path('M0 -66C-10 -58 -24 -56 -30 -50C-18 -48 -10 -48 -4 -52C-4 -44 0 -38 4 -34C8 -40 8 -46 8 -52C16 -48 24 -48 32 -50C26 -58 10 -58 0 -66Z','#19b98c')
kit_(1062,962)
# ------------------------------------------------------------------ the sky camera follows the two glowing dots
def skycam(x,y):
    for a,b in ((-420,-120),(-150,-130),(190,-130),(430,-120)): s.line(x,y-22,x+a,y+b,'#06245c',4)
    gx,gy=GD[1]; s.poly([(x-22,y+44),(x+4,y+48),(gx+17,gy),(gx-17,gy)],'#8ff5d8',opacity=.42); s.circle(gx,gy,15,'#eaff4a'); s.circle(gx-4,gy-4,7.5,'#ffffff')
    s.rect(x-54,y-30,108,50,'#ff8552',r=16); s.path(f'M{x+12} {y-30}H{x+38}a16 16 0 0 1 16 16V{y+4}a16 16 0 0 1 -16 16H{x-10}C{x+10} {y+4} {x+16} {y-14} {x+12} {y-30}Z','#c9552f'); s.path(f'M{x-44} {y-8}V{y-12}a8 8 0 0 1 8 -8H{x-10}',stroke='#ffc4a4',sw=5)
    with s.at(x-6,y+26,1,8): s.rect(-22,-14,44,30,'#0a3566',r=8); s.rect(-28,10,56,17,'#123f80',r=7); s.ellipse(0,27,22,6.5,'#8ff5d8')
    s.circle(x+34,y-14,6,'#eaff4a')
skycam(948,50)
for x,y in GD:
    for a in (-1,1):
        for b in (-1,1): s.path(f'M{f1(x+a*34)} {f1(y+b*18)}V{f1(y+b*34)}H{f1(x+a*18)}',stroke='#ffffff',sw=6)

# ------------------------------------------------------------------ grass in the very front: we look from low down
RG=random.Random(4)
for x,n,h in ((388,7,40),(470,5,26),(560,6,30),(690,5,24),(812,6,30),(905,5,24),(1235,6,32),(1310,5,24),(1392,6,34),(1470,5,26),(1568,7,42)):
    d=''
    for k in range(n): b=x+(k-(n-1)/2)*11; hh=h*RG.uniform(.62,1.1); lean=(k-(n-1)/2)*4.5+RG.uniform(-5,5); d+=f'M{f1(b-5.5)} 1004Q{f1(b-1+lean*.3)} {f1(1002-hh*.6)} {f1(b+lean)} {f1(1002-hh)}Q{f1(b+5+lean*.3)} {f1(1002-hh*.55)} {f1(b+5.5)} 1004Z'
    s.path(d,'#0f8a70' if n%2 else '#0c7a64')

# ================================================================== the plan cards
def plan(x,y,w,rot,extra,words,chosen):
    """a coach's play card: the ball from the side, its seam and where every stitch will go"""
    h=w*1.12; bx,by=0,-h*.150; a,b=w*.455,w*.312; r=lambda t:b*max(0,1-t*t)**.74
    with s.at(x,y,1,rot):
        s.rect(-w/2+9,-h/2+13,w,h,'#06245c',r=20,opacity=.4); s.rect(-w/2,-h/2,w,h,'#cfc3ea',r=20); s.rect(-w/2,-h/2,w,h-7,'#ffffff',r=20); fr='#19b98c' if chosen else '#8f7bff'
        ix,iy,iw,ih=-w/2+13,-h/2+13,w-26,h*.645; cp=s.clip(f'<rect x="{f1(ix)}" y="{f1(iy)}" width="{f1(iw)}" height="{f1(ih)}" rx="11"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(ix,iy,iw,ih,'#e3f6ff')
        for k in range(1,12): s.rect(ix+k*iw/11-1,iy,2,ih,'#bfe6f8'); s.rect(ix,iy+k*iw/11-1,iw,2,'#bfe6f8')
        T=[k/12 for k in range(-12,13)]; d=smooth([(bx+a*t,by-r(t)) for t in T])+'L'+smooth([(bx+a*t,by+r(t)) for t in T[::-1]])[1:]+'Z'; s.path(d,'#8fd3f2'); inside(d,(smooth([(bx-a,by+b*.1),(bx,by+b*.34),(bx+a,by+b*.1)])+f'V{f1(by+b*2)}H{f1(bx-a)}Z','#5fb4e4'))
        for t0 in (-.70,.58): inside(d,(f'M{f1(bx+a*t0)} {f1(by-b)}H{f1(bx+a*(t0+.13))}V{f1(by+b)}H{f1(bx+a*t0)}Z','#ffffff'))
        s.path(d,stroke='#0a3566',sw=6); q=lambda v:(bx+w*.05*(1-v*v),by+b*v*.97)
        s.path(smooth([q(-1+k/6) for k in range(13)]),stroke='#0a3566',sw=6)
        vs=[-1+2*(i+1)/(N+1) for i in range(N)]
        for v in vs: p_=q(v); s.line(p_[0]-w*.078,p_[1],p_[0]+w*.078,p_[1],'#0a3566',w*.027)
        if extra:
            for v in (vs[0]-.1,vs[0]+.1,vs[-1]-.1,vs[-1]+.1): p_=q(v); s.line(p_[0]-w*.105,p_[1],p_[0]+w*.105,p_[1],'#ff4020',w*.024)
        s.raw('</g>'); s.rect(ix,iy,iw,ih,'none',r=11,stroke=fr,sw=6)
        ls_=words.split('\n'); s.label(0,h/2-h*(.178 if '\n' not in words else .162),words,size=w*(.178 if len(ls_)<2 else .137),color=INK,weight=800,lh=1.02)
        if chosen: s.circle(w/2-10+3,-h/2+14+6,33,'#06245c',opacity=.35); s.circle(w/2-10,-h/2+14,33,'#ffffff'); s.circle(w/2-10,-h/2+14,27,'#19b98c'); s.path(f'M{f1(w/2-23)} {f1(-h/2+15)}l9 10l18 -20',stroke='#ffffff',sw=8)

# ================================================================== the coach
SK1,SD1,SL1='#7d4b30','#5a3122','#9c6644'; JK,JD,JL='#7048f5','#4b2bbd','#a58bff'; SV,SVD='#eef2ff','#aeb8dc'; CAP,CAPD='#ffd84a','#e79f22'
def coach(x,y,k):
    with s.at(x,y,k):
        # raised arm, behind the card
        solid(tube([(86,84,96),(170,94,86),(228,28,72),(246,-86,58)],.7,0),JK,12,9,JD,JL,6); s.path('M150 58C192 56 208 14 215 -78',stroke='#ffd84a',sw=9)
        solid(smooth([(224,-84),(220,-126),(204,-160),(202,-196),(216,-216),(262,-214),(282,-196),(282,-160),(272,-124),(270,-80)],True),SK1,10,2,SD1); s.path('M232 -128Q250 -138 264 -164',stroke=SD1,sw=5); s.line(219,-96,277,-88,'#ffffff',19); s.line(230,-86,277,-80,'#dccbe8',7)
        # body
        d=smooth([(-60,8),(-122,34),(-172,96),(-196,210),(-204,430),(170,430),(168,250),(150,120),(104,42),(54,6)],True); solid(d,JK,24,0,JD,JL,8)
        s.path('M-6 70C6 180 4 300 2 430',stroke=JD,sw=8); s.path('M-86 22C-112 100 -120 200 -116 430',stroke=JD,sw=7)
        s.path('M-118 40C-146 110 -158 200 -158 430',stroke='#ffd84a',sw=11); s.path('M-134 54C-164 120 -176 210 -176 430',stroke='#ffffff',sw=8)
        s.circle(98,92,25,'#ffd84a'); s.circle(98,92,25,'none',stroke='#ffffff',sw=4); s.path('M81 92Q98 76 115 92Q98 108 81 92Z','#4b2bbd'); s.path('M90 92H106M94 87v10M98 87v10M102 87v10',stroke='#ffffff',sw=2.6)
        s.path('M-64 6C-40 52 -14 72 -4 82C10 66 40 40 58 4L40 -26H-44Z',SD1); s.path('M-78 8C-70 -14 -58 -24 -46 -28C-34 24 -14 52 -4 74C-22 92 -44 96 -58 104C-74 70 -82 36 -78 8Z','#ffffff'); s.path('M70 4C64 -14 54 -24 40 -28C32 20 12 50 -4 74C12 94 34 96 50 100C66 70 74 36 70 4Z','#dccbe8')
        # lanyard and whistle
        s.path('M-50 -6C-46 36 -26 62 4 80M46 -6C48 36 34 62 10 80',stroke='#3ae0b0',sw=7)
        with s.at(3,93,.9,-14): s.path('M-20 -14H40V4H16C18 24 -2 34 -16 26C-32 16 -32 -10 -20 -14Z','#ff8552'); s.path('M40 -6V4H16C18 24 -2 34 -16 26C0 26 6 10 4 -6Z','#c65a30'); s.circle(-10,8,8,'#7a2a2a')
        head(6,-108,1.08,-7)
def head(x,y,k,rot):
    with s.at(x,y,k,rot):
        s.path('M-40 40H36V112C10 130 -24 126 -44 108Z',SD1)
        s.path(smooth([(-62,-40),(-80,-6),(-76,34),(-58,60),(-40,52),(-34,0)],True),SVD); s.path(smooth([(-62,-40),(-80,-6),(-78,26),(-62,46),(-46,38),(-38,-6)],True),SV)
        F=smooth([(-54,-44),(-58,6),(-52,48),(-28,80),(8,90),(42,82),(62,54),(68,14),(64,-28),(28,-58),(-20,-60)],True); s.path(F,SK1); inside(F,('M74 -70C80 0 58 62 -30 72L-50 110H120V-70Z',SD1,.55),('M-60 -30C20 -44 50 -40 90 -26V-80H-60Z',SD1,.6))
        s.ellipse(-18,36,15,10,'#d9573f',opacity=.4); s.ellipse(58,34,8,9,'#d9573f',opacity=.35)
        for ex,w,h in ((10,16,19),(47,12.5,18)): s.ellipse(ex,-4,w,h,'#ffffff'); s.ellipse(ex+w*.32,-7,w*.58,h*.6,NIGHT); s.circle(ex+w*.32-2.5,-12,4,'#ffffff')
        s.path('M-14 -30Q4 -46 28 -34',stroke=SV,sw=11); s.path('M40 -36Q54 -44 66 -30',stroke=SV,sw=10)
        s.path('M6 58Q34 68 58 54Q50 80 30 81Q12 78 6 58Z','#6b1230'); s.path('M18 74Q32 64 46 71Q38 81 30 81Q22 80 18 74Z','#ff7f8f')
        s.path(smooth([(-16,52),(2,36),(30,31),(56,36),(72,50),(58,59),(34,53),(8,62)],True),SVD); s.path(smooth([(-16,50),(2,34),(30,30),(56,34),(70,48),(56,53),(34,47),(6,56)],True),SV)
        s.path(smooth([(28,8),(40,2),(56,14),(62,28),(48,38),(30,34)],True),SL1); s.path('M32 34Q48 42 60 28',stroke=SD1,sw=5); s.circle(47,17,5,'#c08a66')
        # cap and headset
        s.path('M-72 -28C-84 -104 -34 -130 8 -128C54 -126 76 -92 72 -42C40 -58 -28 -56 -72 -28Z',CAP); s.path('M20 -127C60 -122 76 -90 72 -42C62 -48 50 -51 38 -52C46 -84 40 -110 20 -127Z',CAPD); s.path('M-56 -62C-54 -88 -38 -104 -20 -110',stroke='#fff2b0',sw=8); s.circle(8,-129,9,CAPD)
        s.path('M6 -53C46 -70 108 -62 146 -34C150 -26 142 -20 132 -23C92 -36 50 -38 14 -33C-2 -34 -6 -46 6 -53Z',JK); s.path('M14 -33C50 -38 92 -36 132 -23C142 -20 150 -26 146 -34C110 -48 50 -52 8 -42C6 -38 8 -34 14 -33Z',JD)
        s.path('M-60 4C-80 -66 -58 -122 4 -133',stroke='#0a3566',sw=12); s.path('M-64 -8C-76 -62 -58 -106 -14 -126',stroke='#3f7fd0',sw=4)
        s.path('M-50 36C-40 74 -22 82 0 74',stroke='#0a3566',sw=7); s.ellipse(4,71,12,8.5,'#0a3566'); s.rect(-86,-22,48,62,'#0a3566',r=20); s.rect(-80,-14,30,46,'#3ae0b0',r=13); s.rect(-74,-8,8,22,'#c4ffe9',r=4)
def hand_low(x,y,k,rot):
    """four fingers that hold a card from below"""
    with s.at(x,y,k,rot):
        for i in range(4): xx=-33+i*22; s.line(xx+2,30,xx+2,-2,SD1,23); s.line(xx,30,xx,-4,SK1,19)
CXO,CYO=172,606
coach(CXO,CYO,1.0)
plan(414,256,262,5,False,'Even gaps',True)
# thumb over the edge of the raised card
s.path(tube([(394,452,30),(382,424,29),(392,392,25)],.6,.9),SD1); s.path(tube([(391,452,30),(379,423,26),(389,391,21)],.6,.9),SK1); s.path('M384 388q3 -8 11 -6',stroke=SL1,sw=5)
plan(168,846,226,-7,True,'Extra at\nthe corners',False)
s.raw('<g transform="translate(0 -16)">'); s.path(tube([(16,930,66),(40,880,54),(58,858,40)],0,.8),SK1); s.path(tube([(44,884,34),(66,858,27),(90,846,23)],0,.9),SD1); s.path(tube([(42,881,34),(64,855,24),(88,843,20)],0,.9),SK1); s.path('M86 836q8 1 8 9',stroke=SL1,sw=5); s.line(-6,914,34,948,'#ffffff',19); s.line(-10,924,28,956,'#dccbe8',7); s.raw('</g>')

s.save('/home/user/sky-book/art/johns-hopkins-krieger-1.svg')
