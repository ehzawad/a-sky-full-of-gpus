import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A storm in a teacup: three identical copies of Chip argue about one sum while their fairground teacup spins.
# One turn of the cup = one round of debate. Every slate shows the first, wrong answer crossed out and the new one, 160.
s=Scene('harvard-du-1','crimson',title='Three copies of Chip debate in a spinning teacup',
  desc='Three identical blue copies of Chip, the little GPU character, sit face to face in a giant spinning teacup at a fair. The sum 8 + 14 x 15 + 20 - 3 x 26 is painted on the cup. Each copy holds up a slate on which its first answer is crossed out, 236, -214 and 210, and the new answer 160 is written below.')
c=s.c; R=random.Random(4); INK=c.ink; sin,cos,rad,pi=math.sin,math.cos,math.radians,math.pi
GOLD,GOLDD,GOLDL='#ffcb3d','#e08a1e','#fff0a8'
CREAM='#fff4e6'; CYAN,PINK,RED='#3ec9d6','#ff7fae','#d92a45'
CX=800

# ------------------------------------------------------------------ helpers
def ell(x,y,rx,ry,a0,a1,n=72):
    """points on an ellipse; angle 0 = front (toward us), 90 = right"""
    return [(x+rx*sin(rad(a0+(a1-a0)*k/n)),y+ry*cos(rad(a0+(a1-a0)*k/n))) for k in range(n+1)]
def pd(pts,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if close else '')
def lowchain(pts):
    """lower outline of a cloud of points, left to right"""
    h=[]
    for p in sorted(set(pts)):
        while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])>=0: h.pop()
        h.append(p)
    return h
def star(x,y,r,col='#ffffff',op=None): e=r*.26; s.path(f'M{f1(x)} {f1(y-r)}L{f1(x+e)} {f1(y-e)}L{f1(x+r)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+r)}L{f1(x-e)} {f1(y+e)}L{f1(x-r)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)

# ------------------------------------------------------------------ dusk: a giant low sun behind the ride
s.rect(-2,-2,1604,1004,s.grad('#430726','#861036','#d22e45','#f0564c'))
SX,SY=800,430
def whirl(x,y,col,n,twist,op):
    """curved rays, like a pinwheel: the whole sky seems to spin with the cup"""
    r=[45*k for k in range(29)]; arm=lambda a:[(x+q*cos(a+twist*q/1000),y+q*sin(a+twist*q/1000)) for q in r]
    s.path(''.join(pd(arm(2*pi*k/n)+arm(2*pi*(k+.5)/n)[::-1]) for k in range(n)),col,opacity=op)
whirl(SX,SY,'#ff8a5c',15,.95,.2)
s.circle(SX,SY,508,'#ff7a4f',opacity=.35); s.circle(SX,SY,436,s.grad('#ffdc74','#ffab4c','#ff6f4a'))
def firework(x,y,r,cols,n=14,off=0):
    for k in range(n):
        a=off+2*pi*k/n; q=cols[k%len(cols)]; z=r if k%2==0 else r*.78
        s.line(x+z*.36*cos(a),y+z*.36*sin(a),x+z*.8*cos(a),y+z*.8*sin(a),q,6); s.circle(x+z*cos(a),y+z*sin(a),5.5,q)
    star(x,y,r*.24,'#fff3c4')
firework(118,92,84,[GOLD,PINK]); firework(1486,84,78,[CYAN,GOLD],off=.2)
for x,y,r in ((30,212,9),(262,34,11),(356,70,7),(1262,34,8),(1360,44,11),(1580,190,9),(1440,214,7),(214,232,8)): star(x,y,r,'#ffd9b0')

def tent(x,y,w,h,A,B):
    n=8; e=h*.45
    for i in range(n):
        a0,a1=x-w/2+w*i/n,x-w/2+w*(i+1)/n; b0,b1=x-w*.44+w*.88*i/n,x-w*.44+w*.88*(i+1)/n; q=A if i%2 else B
        s.poly([(x,y-h),(b0,y-h+e),(b1,y-h+e)],q); s.poly([(b0,y-h+e),(b1,y-h+e),(a1,y),(a0,y)],darken(q,.18))
        s.path(f'M{f1(b0)} {f1(y-h+e-2)}H{f1(b1)}v12a{f1((b1-b0)/2)} 14 0 0 1 {f1(b0-b1)} 0Z',B if i%2 else A)
    s.line(x,y-h+4,x,y-h-34,'#6d1438',7); s.poly([(x,y-h-36),(x+44,y-h-24),(x,y-h-10)],GOLD)
tent(176,610,330,286,'#a8234a','#f58a62'); tent(1530,580,320,262,'#a8234a','#f58a62')

# ------------------------------------------------------------------ the ride's round floor
DX,DY,DRX,DRY=800,816,1190,326
s.ellipse(DX,DY+16,DRX,DRY,'#3a0824'); s.ellipse(DX,DY,DRX,DRY,'#7d1a41')
n=36
for k in range(0,n,2):
    a0,a1=360*k/n+4,360*(k+1)/n+4; s.poly([(DX,DY)]+ell(DX,DY,DRX,DRY,a0,a1,6),'#96234a')
for q,col in ((.93,'#5c1033'),(.90,'#b8325a')): s.path(pd(ell(DX,DY,DRX*q,DRY*q,0,360,90)),stroke=col,sw=8)

# strings of lights
def lights(x0,y0,x1,y1,sag,ts,seed):
    f=lambda t:(x0+(x1-x0)*t,y0+(y1-y0)*t+sag*4*t*(1-t)); s.path(pd([f(i/30) for i in range(31)],False),stroke='#35061f',sw=5)
    for i,t in enumerate(ts):
        a,b=f(t); q=[GOLD,CYAN,PINK,'#ffffff','#ff9a4d'][(i+seed)%5]
        s.circle(a,b+20,25,q,opacity=.22); s.rect(a-6,b-1,12,11,'#35061f',r=3); s.ellipse(a,b+22,11,14,q); s.ellipse(a-4,b+17,3,5,'#ffffff',opacity=.85)
lights(690,-30,-40,236,46,(.13,.265,.735,.845,.95),0)
lights(900,-30,1640,236,40,(.10,.19,.66,.77,.88),2)

# ------------------------------------------------------------------ other riders, further back
def kid(x,y,k,skin,hair,style,shirt,lean=0,arms=(1,1)):
    sd=darken(skin,.2)
    with s.at(x,y,k,lean):
        if style=='long': s.path('M-40 -8C-48 40 -44 62 -30 70H30C44 62 48 40 40 -8Z',darken(hair,.15))
        if style=='puffs':
            for q in (-1,1): s.circle(q*38,-30,22,hair)
        s.path('M-46 104C-48 56 -32 40 0 40S48 56 46 104Z',shirt); s.path('M14 41C38 44 48 60 46 104H22Z',darken(shirt,.22))
        for q,up in zip((-1,1),arms):
            if up: s.path(f'M{q*36} 66Q{q*74} 48 {q*64} -14',stroke=shirt if q<0 else darken(shirt,.12),sw=19); s.circle(q*63,-24,12,skin)
        s.rect(-9,24,18,22,sd,r=6); s.circle(-35,2,8,skin); s.circle(35,2,8,sd); s.circle(0,0,35,skin); s.path('M12 -33A35 35 0 0 1 -14 32A48 48 0 0 0 12 -33Z',sd,opacity=.55)
        if style=='bun': s.circle(0,-46,17,hair)
        if style in ('short','puffs','bun','long'): s.path('M-37 -2C-40 -48 40 -48 37 -2C32 -20 14 -24 4 -23C-10 -22 -28 -18 -37 -2Z',hair)
        if style=='cap': s.path('M-37 -8C-38 -48 38 -48 37 -8Z',hair); s.path('M0 -12Q44 -20 62 -4Q34 -2 0 -4Z',darken(hair,.25)); s.circle(0,-40,5,'#ffffff')
        for q in (-1,1): s.ellipse(q*13,-1,4.6,6.4,NIGHT); s.circle(q*13-1.6,-3.4,1.8,'#ffffff')
        s.path('M-12 11h24q-1 15 -12 15t-12 -15Z','#7a1f4a'); s.ellipse(-22,10,5.5,3.6,'#ff7f8f',opacity=.6); s.ellipse(22,10,5.5,3.6,'#ff7f8f',opacity=.6)
def smallcup(x,y,w,col,stripe,riders,rot=0,flip=False):
    """another teacup; x,y = middle of its rim"""
    h=w*.36; k=w/2
    with s.at(x,y,1,rot):
        s.ellipse(0,h+w*.03,w*.62,w*.13,NIGHT,opacity=.3); s.ellipse(0,h-2,w*.6,w*.125,darken(stripe,.25)); s.ellipse(0,h-10,w*.6,w*.125,stripe); s.ellipse(0,h-10,w*.44,w*.09,lighten(stripe,.2))
        q=-1 if flip else 1
        s.path(f'M{q*k*.86} {h*.22}C{q*k*1.34} {h*.0} {q*k*1.34} {h*.82} {q*k*.6} {h*.72}',stroke=darken(col,.25),sw=w*.075)
        s.ellipse(0,0,k,w*.1,GOLD); s.ellipse(0,1,k*.95,w*.085,darken(col,.55))
        for r_ in riders: kid(*r_)
        b=f'M{f1(-k)} 0C{f1(-k)} {f1(h*.62)} {f1(-k*.62)} {f1(h)} {f1(-k*.36)} {f1(h)}Q0 {f1(h*1.14)} {f1(k*.36)} {f1(h)}C{f1(k*.62)} {f1(h)} {f1(k)} {f1(h*.62)} {f1(k)} 0A{f1(k)} {f1(w*.1)} 0 0 1 {f1(-k)} 0Z'
        s.path(b,col); cp=s.clip(f'<path d="{b}"/>'); s.raw(f'<g clip-path="{cp}">')
        for j in range(-4,5): s.circle(sin(rad(j*20))*k*.97,w*.1*cos(rad(j*20))+h*.36,w*.045,lighten(stripe,.35))
        s.path(f'M{f1(k*.42)} -10V{f1(h*.3)}Q{f1(k*.4)} {f1(h*.8)} {f1(k*.1)} {f1(h*1.2)}H{f1(k*1.1)}V-10Z',darken(col,.3),opacity=.5); s.raw('</g>')
        s.path(f'M{f1(-k)} 0A{f1(k)} {f1(w*.1)} 0 0 0 {f1(k)} 0',stroke=GOLD,sw=w*.035)
smallcup(112,672,250,'#8a5cf0',PINK,[(46,-24,.76,'#8d5a3b','#2a1230','puffs','#ffb52e',6),(-46,-22,.76,'#f1c19b','#b5482a','long','#3ec9d6',-6)],5,flip=True)
smallcup(1478,478,214,'#25b69a','#ff9a4d',[(-38,-22,.64,'#c68642','#3a1c14','short','#ff5f7a',-5),(40,-20,.64,'#f3d0b0','#e0a030','bun','#7a5cf0',5)],-5)

# ================================================================== the giant cup: everything here leans, because the cup is spinning
s.raw('<g transform="translate(14 0) rotate(-3.5 800 800)">')
Y0,Y1,R0,R1=548,828,540,205
def prof(t): r=R1+(R0-R1)*math.sqrt(max(0,1-t**2.3))+18*math.exp(-t/.06); return Y0+(Y1-Y0)*t,r,r*(.183+.055*t)
def M(th,t): y,r,b=prof(t); return CX+r*sin(rad(th)),y+b*cos(rad(th))
def tmax(th):
    """where the bowl turns out of sight at this angle"""
    a=rad(th); h=1e-4; t=.3
    while t<.985:
        (y,r,b),(y2,r2,b2)=prof(t),prof(t+h)
        if r*cos(a)*((y2-y)/h+(b2-b)/h*cos(a))+(r2-r)/h*b*sin(a)**2<=0: break
        t+=.004
    return t
def turn(t):
    """the angle at which the ring at height t slips behind the edge of the bowl"""
    h=1e-4; (y,r,b),(y2,r2,b2)=prof(t),prof(t+h); lo,hi=0.,90.
    for _ in range(40):
        m=(lo+hi)/2; a=rad(m); f=r*cos(a)*((y2-y)/h+(b2-b)/h*cos(a))+(r2-r)/h*b*sin(a)**2; lo,hi=(m,hi) if f>0 else (lo,m)
    return lo
rimr,rimb=prof(0)[1],prof(0)[2]

# saucer
SAX,SAY,SRX,SRY=800,858,700,108
s.ellipse(SAX+14,SAY+38,SRX+26,SRY+4,'#2d0519',opacity=.55)
def swoosh(q,a0,a1,w,col,dy=14):
    """a streak of motion around the saucer, thin at both ends"""
    n=24; P=lambda u,g:(SAX+(SRX*q+g*w*sin(pi*u)*1.7)*sin(rad(a0+(a1-a0)*u)),SAY+dy+(SRY*q*1.12+g*w*sin(pi*u))*cos(rad(a0+(a1-a0)*u))); s.poly([P(k/n,1) for k in range(n+1)]+[P(1-k/n,-1) for k in range(n+1)],col)
swoosh(1.075,-104,-34,7,GOLD); swoosh(1.15,-92,-46,6,'#ff8fb8'); swoosh(1.075,38,100,7,GOLD); swoosh(1.15,50,90,6,'#ff8fb8'); swoosh(1.23,-80,-54,5,CYAN); swoosh(1.23,58,82,5,CYAN)
s.path(pd(ell(SAX,SAY+30,SRX,SRY,-90,90)+ell(SAX,SAY,SRX,SRY,90,-90)),'#b52a60')
s.ellipse(SAX,SAY,SRX,SRY,GOLD); s.ellipse(SAX,SAY-1,SRX-15,SRY-8,PINK); s.ellipse(SAX+10,SAY+4,SRX*.72,SRY*.70,'#e8568a')
def S(q,a): return SAX+SRX*q*sin(rad(a)),SAY+SRY*q*cos(rad(a))
def turnarrow(a0,a1,col,q=.85,sw=17,hd=40):
    """bold arrow that follows the edge of the saucer"""
    n=20; pts=[S(q,a0+(a1-a0)*k/n) for k in range(n+1)]; (x1,y1),(x0,y0)=S(q,a1),S(q,a1-(a1-a0)*.1); a=math.atan2(y1-y0,x1-x0)
    s.path(pd(pts,False),stroke=col,sw=sw); s.poly([(x1+hd*cos(a),y1+hd*sin(a)),(x1+hd*.62*cos(a+2.0),y1+hd*.62*sin(a+2.0)),(x1+hd*.62*cos(a-2.0),y1+hd*.62*sin(a-2.0))],col,col,8)
turnarrow(-76,-25,CREAM,q=.735,sw=16,hd=36); turnarrow(25,70,CREAM,q=.735,sw=16,hd=36)      # well inside the gold edge, heads included

# inside of the cup: a padded bench
s.path(pd(ell(CX,Y0,rimr,rimb,90,270,60)+ell(CX,Y0,rimr-22,rimb-14,270,90,60)),GOLD); s.ellipse(CX,Y0+2,rimr-22,rimb-14,'#5e0f34')
cp=s.clip(f'<path d="{pd(ell(CX,Y0+2,rimr-22,rimb-14,0,360,90))}"/>')
s.raw(f'<g clip-path="{cp}">')
for k in range(16):
    a0=92+176*k/16; a1=a0+11; p=ell(CX,Y0+2,rimr-22,rimb-14,a0,a1,6); x0,x1=p[0][0],p[-1][0]; y0=(p[0][1]+p[-1][1])/2
    s.path(pd(p+[(x,y+84) for x,y in p[::-1]]),['#f2638f','#e24d7f'][k%2]); s.circle((x0+x1)/2,y0+40,6,'#b8325a')
s.raw('</g>')

# ------------------------------------------------------------------ three identical copies of Chip
def at_chip(ch,x,y):
    (cx,cy,sz,rot),k=ch,ch[2]/200; a=rad(rot); return cx+k*(x*cos(a)-y*sin(a)),cy+k*(x*sin(a)+y*cos(a))
def reach(ch,side,bend,hand):
    """one arm from the shoulder; bend and hand in canvas units"""
    s.arm(*at_chip(ch,side*92,18),*bend,*hand,ch[2],CYAN)
def body(ch,look,mood='joy'): n=len(s.out); s.chip(*ch[:3],pose='stand',mood=mood,color=CYAN,shoes=GOLD,shadow=False,rotate=ch[3],arms=False,look=look); del s.out[n+1:n+7]      # the first six shapes are legs and shoes: the cup hides them
def slate(x,y,rot,old,w=250,h=212):
    with s.at(x,y,1,rot):
        s.rect(-w/2+8,-h/2+12,w,h,NIGHT,r=20,opacity=.28)
        s.rect(-w/2,-h/2,w,h,'#ffb25a',r=20); s.path(f'M{w/2-5.9} {-h/2+5.9}a20 20 0 0 1 5.9 14.1V{h/2-20}a20 20 0 0 1 -20 20H{-w/2+20}a20 20 0 0 1 -14.1 -5.9Q{-w/2+14} {h/2-9} {-w/2+24} {h/2-9}H{w/2-20}a11 11 0 0 0 11 -11V{-h/2+22}Q{w/2-9} {-h/2+12} {w/2-5.9} {-h/2+5.9}Z','#d9752c')
        s.path(f'M{-w/2+10} {-h/2+44}V{-h/2+22}a12 12 0 0 1 12 -12H{-w/2+70}',stroke='#ffe2ac',sw=6)
        s.rect(-w/2+17,-h/2+17,w-34,h-34,'#33104a',r=9)
        s.label(0,-46,old,size=62,color='#ffe8f0',weight=800); tw=text_w(old,62,800)/2+16
        s.path(f'M{f1(-tw)} -22Q0 -38 {f1(tw)} -68',stroke='#dc1c48',sw=8)
        s.label(-26,38,'160',size=92,color='#ffe14d',weight=900); s.path('M62 40l13 17l24 -40',stroke='#6cf09a',sw=12)
def grip(x,y,sz,ang=0,flip=False):
    """a glove whose thumb folds over the edge of the thing it holds"""
    with s.at(x,y,sz/200,ang,flip=flip): s.circle(0,0,18,'#ffffff'); s.path('M-7 17a18 18 0 0 0 24 -14',stroke='#d9d3ee',sw=5); s.rect(-2,-15,26,14,'#ffffff',r=7); s.path('M4 0H18',stroke='#c9c0e6',sw=3.5)
def point(x,y,sz,ang):
    """a glove with its index finger out"""
    with s.at(x,y,sz/200,ang): s.circle(0,0,18,'#ffffff'); s.path('M-15 10a18 18 0 0 0 25 5',stroke='#d9d3ee',sw=5); s.rect(4,-15,38,14,'#ffffff',r=7); s.path('M12 2H20M10 9H17',stroke='#c9c0e6',sw=3.5)

B=(800,414,262,0); A=(452,504,292,6); C=(1148,504,292,-6)
# B, at the back: one hand holds its slate, the other turns the wheel
reach(B,1,(B[0]+214,B[1]-60),(B[0]+118,B[1]-196)); body(B,(6,-3),'wow'); slate(800,126,3,'−214'); grip(B[0]+120,B[1]-194,B[2],6,True)
# the wheel in the middle: turning it spins the cup
s.rect(782,560,36,110,'#c9813a'); s.ellipse(800,592,152,34,'#a85a1a'); s.ellipse(800,582,152,34,GOLD); s.ellipse(800,582,118,24,'#6b1238')
for a in (30,90,150,210,270,330): s.line(800,582,800+132*sin(rad(a)),582+29*cos(rad(a)),GOLD,11)
s.ellipse(800,578,30,12,GOLDL)
reach(B,-1,(640,510),(688,560)); s.glove(690,560,B[2])
# A, on the left, points at B's slate
reach(A,-1,(250,430),(300,318)); body(A,(6,-6)); slate(388,206,-8,'236'); grip(288,304,A[2],-14)
reach(A,1,(664,476),(630,300)); point(630,292,A[2],-46)
# C, on the right, turns the wheel too
reach(C,1,(1350,430),(1300,318)); body(C,(-6,-4)); slate(1212,206,8,'210'); grip(1312,304,C[2],-14,True)
reach(C,-1,(960,604),(932,574)); s.glove(932,572,C[2])

# ------------------------------------------------------------------ front of the cup
H='M1296 640C1420 566 1516 640 1470 726C1430 796 1310 800 1216 776'     # handle
s.raw('<g transform="translate(5 11)">'); s.path(H,stroke='#a8551a',sw=50); s.raw('</g>'); s.path(H,stroke=GOLD,sw=50); s.path('M1338 612C1420 576 1486 632 1460 700',stroke=GOLDL,sw=9)
rings=[p for k in range(41) for p in ell(CX,prof(k/40)[0],prof(k/40)[1],prof(k/40)[2],-90,90,60)]
low=lowchain(rings); front=ell(CX,Y0,rimr,rimb,-90,90,60)
s.path(pd(ell(CX,Y1+30,R1+22,(R1+22)*.24,-90,90)+[(CX+R1+22,Y1-30),(CX-R1-22,Y1-30)]),GOLDD); s.path(pd(ell(CX,Y1+22,R1+22,(R1+22)*.24,-90,90)+[(CX+R1+22,Y1-30),(CX-R1-22,Y1-30)]),GOLD)
shell=pd(front+low[::-1]); cp=s.clip(f'<path d="{shell}"/>')
s.path(shell,CREAM); s.raw(f'<g clip-path="{cp}">')
def seam(t,n=60,ext=60):
    """the visible part of the ring at height t, left to right; both ends run on outward, where the clip trims them"""
    a=turn(t); p=[M(-a+2*a*k/n,t) for k in range(n+1)]
    def out(q0,q1,sx): dx,dy=q0[0]-q1[0],q0[1]-q1[1]; d=math.hypot(dx,dy); return q0[0]+(dx/d+.55*sx)*ext,q0[1]+dy/d*ext
    return [out(p[0],p[1],-1)]+p+[out(p[-1],p[-2],1)]
def belt(t0,t1,col): s.poly((seam(t0) if t0 else [(CX-rimr-60,Y0-90),(CX+rimr+60,Y0-90)])+seam(t1)[::-1],col)      # the first belt starts under the rim
belt(0,.2,RED)
for k in range(-12,12):
    a=k*7.5
    if max(abs(a),abs(a+7.5))<turn(.1): s.poly([M(a,.045),M(a+7.5,.045),M(a+3.75,.18)],[GOLD,CYAN,PINK,'#ffffff'][k%4])
belt(.2,.225,GOLD)
# petals around the foot, only as far as we can see them
for k in sorted(range(-6,7),key=lambda k:-abs(k)):
    a=k*11.5
    for col,g in ((GOLD,0),((CYAN,PINK)[k%2],1)):
        w2=5.75-g*.95; t0=.63+g*.05; up=[]
        for j in range(49):
            v=-1+2*j/48; th=a+v*w2; e=max(t0+.01,tmax(th)); up.append(M(th,t0+(e-t0)*(1-math.sqrt(max(0,1-abs(v)**2.6)))))
        s.poly(up+[(up[-1][0],up[-1][1]+60),(up[0][0],up[0][1]+60)],col)
# shade on the right
EDGE=[M(61+9*(k/20)**2,k/20*tmax(61+9*(k/20)**2)) for k in range(21)]; s.poly([(EDGE[0][0],EDGE[0][1]-60)]+EDGE+[(EDGE[-1][0]+40,EDGE[-1][1]+90),(1500,980),(1500,400)],'#c23a62',opacity=.26)
s.raw('</g>')
s.path(pd([M(-65,.29+k*.018) for k in range(14)],False),stroke='#ffffff',sw=12)
# rim
s.path(pd(ell(CX,Y0,rimr,rimb,-90,90,60)+ell(CX,Y0-2,rimr-22,rimb-14,90,-90,60)),GOLD); s.path(pd(ell(CX,Y0,rimr,rimb,61,90,40)+ell(CX,Y0-2,rimr-22,rimb-14,90,60,40)),GOLDD,opacity=.6)
s.path(pd(ell(CX,Y0-1,rimr-14,rimb-9,-80,-8,40),False),stroke=GOLDL,sw=7)
# the question, painted around the belly
toks='8 + 14 × 15 + 20 − 3 × 26'.split(); SZ=80; sp=SZ*.27; wd=[text_w(t,SZ,900) for t in toks]; tot=sum(wd)+sp*(len(toks)-1); y,r,b=prof(.41); u=-tot/2; RE=900
for t,w_ in zip(toks,wd):
    m=u+w_/2; x=RE*sin(m/RE); q=x/r; s.raw(f'<g transform="translate({f1(CX+x)} {f1(y+b*math.sqrt(1-q*q))}) rotate({f1(math.degrees(math.atan(-(b/r)*q/math.sqrt(1-q*q))))}) scale({cos(m/RE):.3f} 1)">'); s.label(0,0,t,size=SZ,color=INK,weight=900); s.raw('</g>'); u+=w_+sp
# sign on the saucer
s.rect(676,908,254,70,'#8a1b4a',r=18); s.rect(673,902,254,68,GOLD,r=18); s.rect(681,910,238,52,CREAM,r=12); s.label(800,936,'Round 2',size=48,color=INK,weight=900)
s.raw('</g>')
s.save('/home/user/sky-book/art/harvard-du-1.svg')
