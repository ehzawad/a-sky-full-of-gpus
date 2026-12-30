import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('illinois-zhang-1','harbor',title='A frozen lake, tapped in hundreds of places',
  desc='A frozen mountain lake at sunrise with a sign that says Code by an AI. Chip, a small computer chip in a green woolly hat and scarf, taps the ice with a long pole. A star-shaped break with dark water has opened beside a red flag with a white cross, and a surprised goldfish looks out. Ten yellow flags stand on whole ice near the left shore. Hundreds of small red flags fill the rest of the lake, one flag for each test, 764 in all. Chip says: Wrong answer!')
c=s.c; INK=c.ink; cos,sin,rad=math.cos,math.sin,math.radians
RED,RED2,YEL,YEL2,MINT,MINT2='#ff4a41','#cf2f47','#ffd23f','#f0a21f',c.d,'#1c9484'

# ================================================================== helpers
def smooth(P,closed=False,k=1/6):
    """a soft curve through the points"""
    n=len(P); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        a=P[(i-1)%n] if closed or i>0 else P[0]; p=P[i]; q=P[(i+1)%n]; b=P[(i+2)%n] if closed or i+2<n else P[-1]
        d+=f'C{f1(p[0]+(q[0]-a[0])*k)} {f1(p[1]+(q[1]-a[1])*k)} {f1(q[0]-(b[0]-p[0])*k)} {f1(q[1]-(b[1]-p[1])*k)} {f1(q[0])} {f1(q[1])}'
    return d+('Z' if closed else '')
def fadeR(col,o0,mid=.5):
    """radial glow that fades to nothing"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def fadeL(col,o0,o1,x1=0,y1=0,x2=0,y2=1):
    i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def along(P,t):
    """point at fraction t of a polyline"""
    L=[math.dist(a,b) for a,b in zip(P,P[1:])]; w=t*sum(L)
    for (a,b),l in zip(zip(P,P[1:]),L):
        if w<=l: return (a[0]+(b[0]-a[0])*w/l,a[1]+(b[1]-a[1])*w/l)
        w-=l
    return P[-1]
def part(P,t0,t1,n=8): return [along(P,t0+(t1-t0)*i/n) for i in range(n+1)]
def star4(x,y,z,col='#ffffff',op=None):
    e=z*.26; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)

# ================================================================== sky at sunrise
SX,SY=452,226
s.rect(-2,-2,1604,440,s.grad('#0f3f7a','#1f5da8','#3f87d2','#7fb4e2','#d3c9cf','#ffcba8','#ffb48c','#ffae86'))
s.rays(SX,SY,'#fff0d2',n=17,r=1300,opacity=.15)
s.circle(SX,SY,380,fadeR('#ffc9a0',.95))
s.circle(SX,SY,100,'#ffdcae',opacity=.75); s.circle(SX,SY,66,'#fff3c4')
def stratus(x,y,w,col,col2,k=1.0):
    """a long flat morning cloud made of round-ended bars"""
    h=15*k
    for dx,dy,ww,q in ((-.02,1.0,1.0,col2),(.06,0,.74,col),(-.12,-1.0,.44,col),(.22,2.0,.5,col2)): s.rect(x+dx*w-ww*w/2,y+dy*h*.92,ww*w,h,q,r=h/2)
stratus(672,104,300,'#ffd3bd','#f6a99c'); stratus(160,70,300,'#9cc8ef','#6aa5dd',1.1); stratus(985,42,260,'#8fc0ec','#5f9cd8'); stratus(268,150,210,'#ffd9c2','#ffb7a2',.9)

# ================================================================== mountains
def peak(ax,ay,xl,xr,yb,lit,shade,snow,snow2,seed,sn=.46,lean=.16,n=7):
    r=random.Random(seed); H=yb-ay
    def slope(xe,sgn):
        P=[(ax,ay)]
        for i in range(1,n):
            t=i/n; P.append((ax+(xe-ax)*(t+r.uniform(-.035,.035)),ay+H*(t**1.05+r.uniform(-.03,.03))))
        return P+[(xe,yb)]
    A,B=slope(xl,-1),slope(xr,1); G=[(ax,ay)]
    for i in range(1,n+1): t=i/n; G.append((ax+(xr-ax)*lean*t*1.6+(1 if i%2 else -1)*H*.05*(1-.3*t),ay+H*t))
    s.poly(A+G[::-1],lit); s.poly(G+B[::-1],shade)
    for k in range(3):                                   # gullies on the lit face, spurs on the dark one
        a=along(A,.45+.17*k); b=along(G,.50+.16*k); m=(a[0]+(b[0]-a[0])*r.uniform(.35,.6),a[1]+(b[1]-a[1])*.5)
        s.poly([m,(m[0]-H*.12,min(yb,m[1]+H*.34)),(m[0]+H*.02,min(yb,m[1]+H*.30))],mix(lit,shade,.42))
        a=along(B,.40+.18*k); b=along(G,.46+.16*k); m=(b[0]+(a[0]-b[0])*r.uniform(.4,.6),b[1]+(a[1]-b[1])*.5)
        s.poly([m,(m[0]+H*.02,min(yb,m[1]+H*.32)),(m[0]+H*.15,min(yb,m[1]+H*.30))],mix(shade,lit,.22))
    def cap(S,f,col,teeth,up_):                          # snow with a ragged lower edge, from the slope to the ridge
        up=part(S,0,f,6); e0=up[-1]; g=along(G,f*1.02); Z=[]
        for i in range(1,teeth):
            t=i/teeth; x,y=e0[0]+(g[0]-e0[0])*t,e0[1]+(g[1]-e0[1])*t; Z.append((x,y+(H*up_ if i%2 else -H*.04)*r.uniform(.6,1.25)))
        s.poly(up+Z+[g]+part(G,f*1.02,0,6),col)
    cap(A,sn,snow,8,.13); cap(B,sn*.94,snow2,6,.12)
far=[(-20,310),(60,222),(120,238),(215,166),(300,228),(395,264),(520,270),(600,236),(690,268),(800,330)]
s.poly(far+[(780,420),(-20,420)],'#8fb0dc'); s.poly([(215,166),(300,228),(395,264),(400,400),(200,400),(238,270),(210,230)],'#7497cb'); s.poly([(60,222),(120,238),(150,400),(60,400),(76,290)],'#7497cb')
s.poly([(215,166),(182,192),(196,196),(206,210),(218,198),(236,216),(250,194)],'#ffe3d2'); s.poly([(60,222),(40,240),(58,244),(70,256),(92,232)],'#ffe3d2')
peak(1500,36,1210,1800,390,'#5f8cc9','#345f9f','#ffe9da','#a9cbf0',5)
peak(830,48,520,1110,390,'#5b89c8','#2f5b9b','#ffeadb','#a9cbf0',3)
peak(1170,14,850,1500,390,'#6b97d2','#2a5596','#fff1e6','#9dc3ee',9,sn=.5)
peak(1010,170,860,1160,390,'#477ab9','#28528f','#ffe3d2','#9dc3ee',14,sn=.36)
s.rect(-2,236,1604,170,fadeL('#ffd9c0',0,.95))            # mist at the foot of the mountains

# ================================================================== the lake
SHORE=[(430,1010),(330,950),(190,888),(100,806),(58,716),(86,632),(52,548),(104,470),(232,414),(410,374),(630,340),(860,320),(1090,312),(1310,318),(1480,331),(1612,347)]
def pine(x,y,h,q,flip=False): s.raw(f'<use href="#{q}" transform="translate({f1(x)} {f1(y)}) scale({"-" if flip else ""}{h/100:.3f} {h/100:.3f})"/>')
def pine_def(i,base,dark,snow,trunk):
    g=f'<rect x="-4" y="-16" width="8" height="16" fill="{trunk}"/>'; T=[(12,44,31),(30,64,26),(50,82,20),(68,100,13)]
    for a,b,w in T:
        g+=f'<path d="M{-w} {-a}Q{-w*.45:.1f} {-a-(b-a)*.35:.1f} 0 {-b}Q{w*.45:.1f} {-a-(b-a)*.35:.1f} {w} {-a}Q{w*.6:.1f} {-a+5} {w*.36:.1f} {-a+1}Q0 {-a+6} {-w*.36:.1f} {-a+1}Q{-w*.6:.1f} {-a+5} {-w} {-a}Z" fill="{base}"/><path d="M0 {-b}Q{w*.45:.1f} {-a-(b-a)*.35:.1f} {w} {-a}Q{w*.6:.1f} {-a+5} {w*.36:.1f} {-a+1}Q{w*.15:.1f} {-a+4} {w*.08:.1f} {-a+3.5}Q{w*.2:.1f} {-a-(b-a)*.4:.1f} 0 {-b}Z" fill="{dark}"/>'
        g+=f'<path d="M0 {-b}Q{-w*.45:.1f} {-a-(b-a)*.35:.1f} {-w} {-a}Q{-w*.72:.1f} {-a-1} {-w*.6:.1f} {-a-(b-a)*.16:.1f}Q{-w*.42:.1f} {-a-(b-a)*.12:.1f} {-w*.34:.1f} {-a-(b-a)*.34:.1f}Q{-w*.1:.1f} {-a-(b-a)*.4:.1f} {w*.10:.1f} {-b+(b-a)*.32:.1f}Z" fill="{snow}"/>'
    s.defs.append(f'<g id="{i}">{g}</g>')
pine_def('iz1pA','#1f6f7d','#154f66','#f4fbff','#5a3a3a'); pine_def('iz1pB','#2b7f86','#1c5f73','#ffeede','#5a3a3a'); pine_def('iz1pC','#4d8fa3','#37758f','#ffe9da','#4d5f7d')
R=random.Random(4)
BANK=[(-20,392),(110,380),(300,356),(520,334),(760,314),(980,304),(1200,304),(1420,314),(1620,330)]
s.path(smooth(BANK)+'V1010H-20Z',s.grad('#ffe9dc','#fdf1ea','#e3effb','#cfe4f8'))
for k in range(66):
    x=88+k*23.4+R.uniform(-8,8); yb=along([(60,398),(300,374),(520,348),(760,324),(980,312),(1200,312),(1420,322),(1640,342)],(x-60)/1580)[1]; pine(x,yb+R.uniform(-2,5),R.uniform(40,74)*(1.2 if x<500 else 1),'iz1pC' if k%3 else 'iz1pB',R.random()<.5)
for x,y,h,q in ((98,452,150,'iz1pB'),(30,520,250,'iz1pA'),(-14,668,300,'iz1pA')): s.ellipse(x+20,y,h*.34,h*.045,'#a9c8ea'); pine(x,y,h,q)
s.path(smooth(SHORE)+'V1010Z',s.grad('#ffe6d3','#d9eefb','#a6daf8','#77c2f3','#55aae9','#4a9fe3'))
ICE=s.clip(f'<path d="{smooth(SHORE)}V1010Z"/>')
s.raw(f'<g clip-path="{ICE}">')
for pts,o in (([(1600,360),(1000,320),(560,1010),(1160,1010)],.10),([(900,320),(760,320),(160,1010),(420,1010)],.13),([(1600,520),(1600,760),(1350,1010),(1150,1010)],.12)): s.poly(pts,'#ffffff',opacity=o)
for k in range(17):                                      # the sun on the ice
    y=372+k*12.5; w=(150-k*6.4)*R.uniform(.55,1.05); s.rect(SX-20+R.uniform(-16,16)-w/2,y,w,7.5,'#fff3dc' if k%3 else '#ffd0ae',r=3.7,opacity=.85-.035*k)
s.path(smooth(SHORE),stroke='#5fb0ea',sw=26,opacity=.55)
s.raw('</g>')
s.path(smooth(SHORE),stroke='#ffffff',sw=9)

HZ,KF=130,.0715
fh=lambda y:(y-HZ)*KF                                    # height of a flag that stands at y
CX,CY,CS,LEAN=1226,585,350,6; K=CS/200
HOLE=(738,806)
# ================================================================== flags: ten yellow ones for the old tests, 754 red ones for the new tests: 764 in all
def flag_def(i,top,low,pole,ball,shade,wave=0):
    P={0:('M2 -99C20 -107 36 -91 66 -81C42 -75 24 -61 2 -59Z','M2 -78C22 -80 42 -82 66 -81C42 -75 24 -61 2 -59Z'),1:('M2 -99C24 -94 40 -100 64 -84C44 -74 22 -68 2 -59Z','M2 -78C24 -78 42 -82 64 -84C44 -74 22 -68 2 -59Z'),2:('M2 -99C18 -103 38 -96 62 -76C38 -74 22 -64 2 -59Z','M2 -78C20 -79 40 -78 62 -76C38 -74 22 -64 2 -59Z')}[wave]
    s.defs.append(f'<g id="{i}"><path d="M0 -2L56 19L104 16L33 14L0 3Z" fill="{shade}" opacity=".45"/><ellipse rx="11" ry="4.4" fill="#ffffff"/><path d="M-3.5 0V-101H3.5V0Z" fill="{pole}"/><path d="{P[0]}" fill="{top}"/><path d="{P[1]}" fill="{low}"/><circle cy="-103" r="6" fill="{ball}"/></g>')
for lv,t in enumerate((0,.10,.22,.34)):
    for w in range(3): flag_def(f'iz1r{lv}{w}',mix(RED,'#ffd9cc',t),mix(RED2,'#ffd0c8',t),mix('#1f3f74','#a9c6e6',t),mix('#ffffff','#ffe6d6',t),'#2a78c0',w)
for w in range(3): flag_def(f'iz1y{w}',YEL,YEL2,'#1f3f74','#ffffff','#2a78c0',w)
OLD=[(144,546),(208,522),(274,534),(342,518),(172,598),(240,580),(310,590),(374,570),(212,640),(288,644)]
AVOID=[('e',250,566,190,104),('r',40,470,90,200),('r',52,660,424,62),('e',HOLE[0],HOLE[1]-2,318,146),('r',1016,300,412,470),('e',1205,872,190,40),('r',462,402,484,68),('r',-10,770,372,240),('r',1398,722,142,56),('r',1392,800,122,58),('r',1318,770,90,62),('e',618,642,64,52),('r',800,500,230,190),('r',955,350,100,160),('r',545,690,130,60)]
POLY=SHORE+[(1612,1010)]
def inlake(x,y):
    ok=False; j=len(POLY)-1
    for i in range(len(POLY)):
        (a,b),(e,f)=POLY[i],POLY[j]
        if (b>y)!=(f>y) and x<(e-a)*(y-b)/(f-b)+a: ok=not ok
        j=i
    return ok
def free(x,y):
    h=fh(y)
    if not(12<x<1588-h*.5 and y<988 and inlake(x,y) and inlake(x-9,y-7) and inlake(x+4,y+4)): return False
    for q,a,b,w,d in AVOID:
        if q=='e' and ((x+h*.2-a)/(w+h*.35))**2+((y-h*.3-b)/(d+h*.35))**2<1: return False
        if q=='r' and a-h*.7<x<a+w+4 and b-2<y<b+d+h*1.32: return False
    return True
def scatter(f):
    """rows that get closer and smaller with distance, shaken a little"""
    r=random.Random(21); P=[]; y=996; j=0
    while y>316:
        h=fh(y); a=f*1.25*h; x=(.25 if j%2 else .75)*a
        while x<1600:
            X,Y=x+r.uniform(-.30,.30)*a,y+r.uniform(-.34,.34)*f*.80*h
            if free(X,Y): P.append((X,Y))
            x+=a
        y-=f*.80*h; j+=1
    return P
f=1.3
while len(NEW:=scatter(f))<754: f*=.985
random.Random(2).shuffle(NEW); print('fits',len(NEW),'spacing',round(f,3)); NEW=NEW[:753]+[(590,733)]      # the last one marks the weak spot
HID=lambda p: 1424<p[0]<1446 and 494<p[1]<541             # right behind the ear flap of Chip's hat, where nobody could count them: move these to the roomiest spots on the lake
for i,p in enumerate(NEW):
    if HID(p): NEW[i]=max(((x,y) for x in range(20,1580,6) for y in range(330,980,6) if free(x,y) and not HID((x,y)) and not(960<x<1140 and 740<y<890)),key=lambda q:min(math.hypot(q[0]-a,(q[1]-b)*1.8)/fh(q[1]) for j,(a,b) in enumerate(NEW+OLD) if j!=i)); print('moved',p,'to',NEW[i])
FL=sorted([(y,x,'r') for x,y in NEW]+[(y,x,'y') for x,y in OLD]); rr=random.Random(8)
def flag(x,y,kind,k=None,rot=None):
    h=k or fh(y)*(2.05 if kind=='y' else 1); w=rr.randrange(3); lv=0 if y>520 else 1 if y>430 else 2 if y>370 else 3; rot=rr.uniform(-5,5) if rot is None else rot
    s.raw(f'<use href="#iz1{"y" if kind=="y" else "r"+str(lv)}{w}" transform="translate({f1(x)} {f1(y)}) rotate({f1(rot)}) scale({h/100:.2f})"/>')

# ================================================================== the weak spot: a star-shaped break, dark water below
HX,HY=HOLE; FL_=.46; R0=224; rc=random.Random(5)
G=lambda a,r: (HX+r*cos(rad(a)),HY+r*sin(rad(a))*FL_)
SP=[(2,1.05),(36,.76),(68,1.0),(103,.72),(138,1.08),(172,.78),(204,1.10),(238,.72),(268,.98),(302,.72),(334,1.02)]; n=len(SP)
MID=[((SP[i][0]+(SP[(i+1)%n][0]+(360 if i==n-1 else 0)))/2,rc.uniform(.50,.60)) for i in range(n)]
hole=[]
for i in range(n): hole+=[G(SP[i][0],R0*SP[i][1]),G(MID[i][0],R0*MID[i][1])]
ring1=[G(a,R0*r*rc.uniform(1.18,1.34)) for a,r in SP]; ring2=[G(a,R0*max(r,.86)*rc.uniform(1.52,1.85)) for a,r in SP]
TINT=['#f2fbff','#c9eafc','#dff4ff','#aeddf8','#ecf8ff','#bce4fb']
for i in range(n):
    j=(i+1)%n; m2=G(MID[i][0],R0*rc.uniform(1.25,1.45)); s.poly([ring1[i],ring2[i],m2,ring2[j],ring1[j]],TINT[(i*2+1)%6],opacity=.72)
for i in range(n):
    j=(i+1)%n; m1=G(MID[i][0],R0*rc.uniform(.92,1.04)); s.poly([hole[2*i],ring1[i],m1,ring1[j],hole[(2*j)%(2*n)],hole[2*i+1]],TINT[i%6])
def crack(P,w,col='#0f3d79',rim=0,lead=1):
    """a tapering crack along the points P; rim=1 draws only its bright upper edge"""
    L,Q=[],[]; m=len(P)
    for i,(x,y) in enumerate(P):
        a=P[max(0,i-1)]; b=P[min(m-1,i+1)]; d=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; u=(w*(1-i/(m-1))**.8/2 if not lead else w*(1-(i-1)/(m-2))**.8/2 if i else 0)+.4; nx,ny=-(b[1]-a[1])/d*u,(b[0]-a[0])/d*u; L.append((x+nx,y+ny)); Q.append((x-nx,y-ny))
    if rim: s.poly([(x-1,y-3) for x,y in L+Q[::-1]],'#ffffff',stroke='#ffffff',sw=4)
    else: s.poly(L+Q[::-1],col)
def zig(a,r0,r1,amp,k,r):
    out=[]
    for i in range(k+1): t=i/k; out.append(G(a+(0 if i in (0,) else (1 if i%2 else -1)*amp*r.uniform(.5,1.2)),r0+(r1-r0)*t))
    return out
REACH=[1.42,1.8,2.0,2.1,2.12,1.72,1.46,1.6,1.8,1.6,1.46]
CR=[]
for i,(a,r) in enumerate(SP):
    big=r>.9; P=[G(a,R0*r*.56)]+zig(a,R0*r,R0*REACH[i],4.2,4 if REACH[i]<1.65 else 6,rc); CR.append((P,17 if big else 12,1))
    if big and i:
        q=P[4]; e=rc.choice((-1,1)); CR.append(([q,(q[0]+cos(rad(a+e*38))*34,q[1]+sin(rad(a+e*38))*34*FL_*1.2),(q[0]+cos(rad(a+e*24))*74,q[1]+sin(rad(a+e*24))*74*FL_)],6.5,0))
for P,w,l in CR: crack(P,w,rim=1,lead=l)
HD='M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in hole)+'Z'; HP=s.clip(f'<path d="{HD}"/>')
s.poly(hole,s.grad('#e4f7ff','#7cc6ee')); s.raw(f'<g clip-path="{HP}">')
s.poly([(x,y+24) for x,y in hole],s.grad('#134783','#0f3d79','#0b2f63'))
for w,h in ((196,46),(122,27)): s.path(f'M{HX-4-w/2} {HY+13}a{w/2} {h/2} 0 1 0 {w} 0a{w/2} {h/2} 0 1 0 {-w} 0Z',stroke='#4a96d6',sw=4)
for x,y,w in ((HX+104,HY-8,44),(HX+84,HY+50,60),(HX-40,HY-26,40),(HX-20,HY+62,46)): s.rect(x-w/2,y,w,5,'#5aa9e2',r=2.5)
s.raw('</g>'); s.path(HD,stroke='#ffffff',sw=5)
for P,w,l in CR: crack(P,w,lead=l)
with s.at(HX-96,HY+22,.92,-4):                          # somebody is woken by the tapping
    s.ellipse(2,33,56,13,'#4a96d6'); s.ellipse(2,33,48,9.5,'#0e3a74')
    cp=s.clip('<path d="M-70 -70H70V31Q2 46 -70 31Z"/>'); s.raw(f'<g clip-path="{cp}">')
    s.path('M-20 -30C-30 -56 -48 -58 -62 -54C-54 -44 -60 -36 -66 -28C-58 -24 -60 -12 -66 -4C-56 0 -54 14 -56 30H-20Z','#d9541f'); s.path('M-54 -46L-34 -28M-58 -22L-38 -12M-58 2L-42 6',stroke='#ff8a3d',sw=4); s.path('M34 4C48 6 58 18 60 40H32Z','#ff8a3d'); s.path('M-32 44C-38 -8 -24 -50 6 -52C36 -50 46 -8 38 44Z','#ff8a3d'); s.path('M10 -52C36 -50 46 -8 38 44H12C30 10 28 -30 10 -52Z','#ffb36b'); s.path('M-22 -14a34 34 0 0 1 14 -24',stroke='#ffc48a',sw=6)
    s.path('M-22 10q-10 8 -4 22M-10 18q-9 6 -5 16',stroke='#d9541f',sw=4); s.raw('</g>')
    s.circle(-2,-14,13,'#ffffff'); s.circle(1,-17,6.8,NIGHT); s.circle(27,-16,11,'#ffffff'); s.circle(29,-19,6,NIGHT); s.ellipse(18,9,6,7.5,'#8f2f1c')

# ================================================================== flags behind Chip
for y,x,q in FL:
    if (x,y)==(590,733): flag(x,y,q,k=132,rot=-7); s.path(f'M{x+6} {y-112}l19 19m0 -19l-19 19',stroke='#ffffff',sw=8)
    elif y<880: flag(x,y,q)

# ================================================================== Chip, wrapped up warm, on thick ice
W=lambda u,v: (CX+K*(u*cos(rad(LEAN))-v*sin(rad(LEAN))),CY+K*(u*sin(rad(LEAN))+v*cos(rad(LEAN))))
COL=c.a; ARM=darken(COL,.12)
PA=57.5; ux,uy=cos(rad(PA)),-sin(rad(PA)); at=lambda t:(HX-4+ux*t,HY+14+uy*t); PN=(-uy,ux)      # the pole: a point t units up from its tip, and its normal
fx,fy=W(0,152); s.ellipse(fx+16,fy+8,205,24,'#1d62ad',opacity=.40)
def arm(p,b,q): s.path(f'M{f1(p[0])} {f1(p[1])}Q{f1(b[0])} {f1(b[1])} {f1(q[0])} {f1(q[1])}',stroke=ARM,sw=17*K)
g1,g2=at(218),at(322)
arm(W(-70,-6),(972,506),g2); arm(W(-80,26),(958,722),g1)
def ribbon(p,w,col,col2,stripes,n=20):
    """a strip of cloth along a Bezier curve, with cross stripes and a fringe"""
    B=lambda i:(1-i)**3; z=[]
    for k in range(n+1):
        q=k/n; f_=[(1-q)**3,3*q*(1-q)**2,3*q*q*(1-q),q**3]; g_=[-3*(1-q)**2,3*(1-q)**2-6*q*(1-q),6*q*(1-q)-3*q*q,3*q*q]
        x,y=(sum(f_[i]*p[i][j] for i in range(4)) for j in (0,1)); dx,dy=(sum(g_[i]*p[i][j] for i in range(4)) for j in (0,1)); d=math.hypot(dx,dy); h=w/2*(.72+.28*q); z.append((x,y,-dy/d*h,dx/d*h,dx/d,dy/d))
    cut=lambda i,j,c_: s.poly([(x+a,y+b) for x,y,a,b,_,_ in z[i:j+1]]+[(x-a,y-b) for x,y,a,b,_,_ in z[i:j+1][::-1]],c_)
    x,y,a,b,dx,dy=z[-1]
    for k in range(5): v=(k-2)/2.2; s.line(x+a*v-dx*3,y+b*v-dy*3,x+a*v*1.08+dx*13,y+b*v*1.08+dy*13+2,col if k%2 else col2,5.5)
    cut(0,n,col); [cut(i,j,col2) for i,j in stripes]
with s.at(CX,CY,K,LEAN):                                 # scarf tails, blown to the right like the flags
    ribbon([(58,86),(100,64),(126,104),(176,72)],27,MINT2,'#e3d3d8',((7,9),(15,17))); ribbon([(56,96),(92,96),(112,140),(164,126)],29,MINT,'#fff3e4',((6,8),(12,14),(18,19)))
s.chip(CX,CY,CS,pose='stand',mood='wow',arms=False,rotate=LEAN,shadow=False,look=(-6,6),shoes='#234a86',color=COL)
with s.at(CX,CY,K,LEAN):
    for v in (-40,40):                                   # fur on the boots
        for u_,q in ((13,'#d3e2f5'),(-13,'#ffffff'),(5,'#ffffff'),(-4,'#ffffff')): s.circle(v+u_,140,8.5,q)
    band='M-107 58Q0 92 107 58V92Q0 128 -107 92Z'; s.path(band,MINT); q=s.clip(f'<path d="{band}"/>'); s.raw(f'<g clip-path="{q}">')
    for v in range(-96,110,38): s.path(f'M{v} 40L{v-9} 130',stroke='#fff3e4',sw=13,cap='butt')
    s.path('M107 50V130H-60C20 126 84 104 107 50Z',NIGHT,opacity=.16); s.raw('</g>'); s.path('M-100 65Q0 97 100 65',stroke='#8fe6d2',sw=4)
    s.path('M44 78Q64 66 76 84Q80 110 60 116Q40 110 44 78Z','#26ab92'); s.path('M52 84q10 -6 17 4',stroke='#8fe6d2',sw=4)
    # the woolly hat
    for sx in (-1,1):
        s.path(f'M{sx*112} -34Q{sx*122} 0 {sx*113} 26',stroke=MINT2,sw=5); s.circle(sx*113,32,10,'#ffffff'); s.path(f'M{sx*90} -92H{sx*112}C{sx*130} -78 {sx*128} -46 {sx*118} -30C{sx*110} -20 {sx*96} -28 {sx*94} -44Z',MINT if sx<0 else MINT2); s.path(f'M{sx*110} -74C{sx*116} -60 {sx*116} -48 {sx*110} -40',stroke='#fff3e4',sw=5)
    crown='M-92 -92C-104 -176 -56 -210 0 -210S104 -176 92 -92Z'; s.path(crown,MINT); q=s.clip(f'<path d="{crown}"/>'); s.raw(f'<g clip-path="{q}">')
    s.path('M'+'L'.join(f'{x} {-150+(9 if i%2 else -9)}' for i,x in enumerate(range(-112,120,16))),stroke='#fff3e4',sw=8); [s.circle(x,-176,4.5,'#fff3e4') for x in range(-80,90,32)]; [s.circle(x,-127,4.5,'#fff3e4') for x in range(-96,110,32)]
    s.path('M30 -214C74 -178 76 -120 56 -84H120V-214Z',MINT2,opacity=.55); s.raw('</g>'); s.path('M-78 -140C-76 -172 -54 -190 -34 -196',stroke='#8fe6d2',sw=6)
    s.rect(-106,-118,212,40,'#fff3e4',r=17); s.path('M40 -118H89a17 17 0 0 1 17 17V-95a17 17 0 0 1 -17 17H20C40 -90 46 -104 40 -118Z','#e3d3d8'); [s.line(x,-110,x,-86,'#d8c3c4',4) for x in range(-88,96,16)]
    for t in range(0,360,36): s.circle(30*cos(rad(t)),-222+27*sin(rad(t)),11,'#ffffff' if t<20 or t>80 else '#d3e2f5')
    s.circle(0,-222,29,'#ffffff'); s.path('M14 -198a29 29 0 0 0 14 -30',stroke='#d3e2f5',sw=8); s.path('M-14 -232l6 8M2 -240l1 10M-12 -212l9 2',stroke='#d3e2f5',sw=4)
# the long pole
a,b=at(-2),at(566); s.line(*at(86),*b,'#8a4a20',19); s.line(at(86)[0]-2,at(86)[1]-1.5,b[0]-2,b[1]-1.5,'#e79a4e',13); s.line(at(90)[0]-5,at(90)[1]-3,b[0]-5,b[1]-3,'#ffc98a',4)
p,q=at(551),at(570); s.line(*p,*q,'#1f3f74',21)
def seg(t0,t1,w,col,off=0): (x0,y0),(x1,y1)=at(t0),at(t1); s.path(f'M{f1(x0+PN[0]*off)} {f1(y0+PN[1]*off)}L{f1(x1+PN[0]*off)} {f1(y1+PN[1]*off)}',stroke=col,sw=w,cap='butt')
p,q=at(44),at(0); s.poly([(p[0]-PN[0]*8,p[1]-PN[1]*8),(p[0]+PN[0]*8,p[1]+PN[1]*8),q],'#eef4fc'); s.poly([(p[0]+PN[0]*1,p[1]+PN[1]*1),(p[0]+PN[0]*8,p[1]+PN[1]*8),q],'#9fb6d8')
seg(43,84,23,'#8aa2c8'); seg(43,84,8,'#dfe9f7',-5); seg(80,90,28,'#1f3f74'); seg(43,48,25,'#5f7bab')
for t in (118,146,174): seg(t,t+9,19.5,'#fff3e4'); seg(t,t+9,5,'#d9c3b0',7)
def fist(p,k=K):
    """a white glove closed round the pole"""
    with s.at(p[0],p[1],k,-PA):
        s.circle(1,2,18.5,'#ffffff'); s.path('M-14 14a18.5 18.5 0 0 0 30 0',stroke='#d9d3ee',sw=5)
        for x in (-13,-4.5,4,12.5): s.rect(x-4.6,-19,9.2,24,'#ffffff',r=4.6)
        for x in (-8.7,-.2,8.3): s.line(x,-15,x,-1,'#cfc6ea',2.6)
fist(g1); fist(g2)
# flags in front
for y,x,q in FL:
    if y>=880: flag(x,y,q)
# ice crumbs and drops thrown up by the tap
for x,y,z,r_ in ((692,742,15,20),(806,728,13,-30),(668,716,9,60),(840,768,12,-10),(714,694,10,35)):
    with s.at(x,y,z/10,r_): s.poly([(-10,2),(-4,-9),(8,-7),(10,4),(0,9)],'#f4fcff'); s.poly([(8,-7),(10,4),(0,9),(2,0)],'#a5d8f6')

for x,y,z in ((852,500,13),(826,540,7),(106,612,10),(128,590,6),(566,905,9)): star4(x,y,z)

# ================================================================== the near shore: the lake's name
def sign(x,y,k=1,rot=-3):
    with s.at(x,y,k,rot):
        for v in (-92,64): s.rect(v-13,30,26,112,'#8a4a28',r=4); s.rect(v+3,30,10,112,'#6b3520',r=3)
        B='M-150 -70L104 -74Q112 -74 117 -68L166 -6Q170 0 166 6L120 66Q115 72 106 72L-148 70Q-156 70 -156 62V-62Q-156 -70 -150 -70Z'
        s.raw('<g transform="translate(8 11)">'); s.path(B,'#8a4a28'); s.raw('</g>'); s.path(B,'#f3b169'); s.path('M-156 52Q-20 58 126 56L120 66Q115 72 106 72L-148 70Q-156 70 -156 62Z','#d58a48')
        s.path('M-140 -44H-112M96 44H112M-140 30H-104M90 -46H112',stroke='#d58a48',sw=5); s.circle(-136,-4,6,'#8a4a28'); s.circle(134,0,6,'#8a4a28')
        s.label(-8,-28,'Code by',size=54,color=INK,weight=800); s.label(-8,28,'an AI',size=54,color=INK,weight=800)
        s.path('M-164 -62C-168 -84 -146 -92 -126 -88C-104 -100 -78 -96 -62 -90C-36 -100 2 -100 24 -92C52 -100 92 -100 116 -78C124 -70 116 -62 108 -66C100 -56 92 -60 86 -67C66 -62 58 -48 48 -62C28 -70 8 -64 -6 -66C-22 -54 -30 -58 -38 -67C-70 -70 -84 -64 -98 -66C-106 -46 -116 -48 -122 -64C-140 -68 -156 -46 -164 -62Z','#ffffff'); s.path('M-150 -80C-120 -92 -90 -86 -62 -82',stroke='#dcecfb',sw=5)
s.path('M-20 960C40 930 120 938 190 956S320 990 400 1010H-20Z','#ffffff')
sign(180,866)
s.path('M20 1010C30 976 92 968 126 984C150 966 226 966 258 990C280 990 300 1000 306 1010Z','#ffffff'); s.path('M52 992C74 980 100 984 118 994M170 988C196 978 226 984 246 998',stroke='#cfe2f6',sw=5)

# ================================================================== words
def pill(x,y,t,fill,col,size=40,icon=None):
    w=text_w(t,size,700)+52+(54 if icon else 0); h=size*1.62; s.rect(x-w/2+4,y-h/2+8,w,h,'#17457f',r=h/2,opacity=.35); s.rect(x-w/2,y-h/2,w,h,fill,r=h/2); s.label(x+(27 if icon else 0),y,t,size=size,color=col)
    if icon: s.circle(x-w/2+38,y,23,'#ffffff'); s.path(f'M{f1(x-w/2+27)} {y+1}l8 9l15 -18',stroke='#168a63',sw=8)
pill(264,694,'about 10 old tests',YEL,INK,icon=1)
pill(704,438,'hundreds of new tests','#c9283f','#ffffff',size=42)
s.speech(1352,84,'Wrong answer!',tail=(36,204),size=52,maxw=500,color='#b81f38')
print('flags drawn',len(FL))
s.save('/home/user/sky-book/art/illinois-zhang-1.svg')
