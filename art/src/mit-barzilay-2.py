import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A playroom seen from above. A giant marble run has the shape of a molecule: eight balls (atoms), one closed ring, two side branches.
# Every track (bond) has two lanes, one per direction. A marble that reaches a ball rolls on along every other track, never straight back.
# In the end all balls toss their marbles into one bowl. Chip lowers a card with 200 facts into it, and the dial makes a guess.
s=Scene('mit-barzilay-2','raspberry',title='A marble run in the shape of a molecule',
  desc='Seen from above, a giant wooden marble run lies on a round raspberry rug in a playroom. It is built like a molecule: eight big glossy spheres, the atoms, are joined by two-lane tracks, the bonds, into one ring with two side branches. Marbles, the messages, roll along the lanes and a toy road sign forbids U-turns. From every sphere a marble hops into one glass bowl in the middle. Chip, a small golden GPU character in a propeller cap, lowers a card that says 200 facts into the bowl with a toy fishing rod, and a dial under the bowl asks: Will it dissolve? A crayon drawing of the same molecule lies in front, and a purple cat watches.')
c=s.c; cos,sin,rad=math.cos,math.sin,math.radians
GOLD,TEAL,BLUE,INK=c.a,c.b,c.d,c.ink
CREAM,LANE,LANEd='#fff6ea','#ffc9d9','#ea93b0'; WOOD,WOODd='#eda64a','#b9702c'

# ------------------------------------------------------------------ camera: X right, Y away from us, Z up
PH=rad(50); D=2000; CX,CY=790,474
def k_(X,Y,Z=0): return D/(D+Y*cos(PH)-Z*sin(PH))
def W(X,Y,Z=0): k=k_(X,Y,Z); return (CX+X*k,CY-(Y*sin(PH)+Z*cos(PH))*k)
def wpoly(pts,fill,**k): return s.poly([W(*p) for p in pts],fill,**k)
def symbol(draw,*a,**k):
    n=len(s.out); draw(*a,**k); body=''.join(s.out[n:]); del s.out[n:]
    i=s._id('s'); s.defs.append(f'<g id="{i}">{body}</g>'); return i
def use(i,x,y,k=1,rot=0):
    s.raw(f'<use href="#{i}" transform="translate({f1(x)} {f1(y)})'+(f' rotate({f1(rot)})' if rot else '')+(f' scale({k:.3f})' if k!=1 else '')+'"/>')

# ------------------------------------------------------------------ the molecule: a ring of six and two branches
R,BR,RB=388,278,72                                   # ring radius, branch length, ball radius
KC={'C':TEAL,'N':'#4a66f5','O':'#ff6a3a','Cl':'#a6dc3c'}
ang=[-12+60*k for k in range(6)]
A=[(R*cos(rad(a)),R*sin(rad(a)),t) for a,t in zip(ang,('C','N','C','C','N','C'))]
A+=[((R+BR)*cos(rad(ang[0])),(R+BR)*sin(rad(ang[0])),'O'),((R+BR)*cos(rad(ang[3])),(R+BR)*sin(rad(ang[3])),'Cl')]
B=[(k,(k+1)%6) for k in range(6)]+[(0,6),(3,7)]
NB={i:[b if a==i else a for a,b in B if i in (a,b)] for i in range(8)}
TW,HT=58,56                                          # half width and height of a track
def frame(i,j):
    (x0,y0,_),(x1,y1,_)=A[i],A[j]; L=math.hypot(x1-x0,y1-y0); u=((x1-x0)/L,(y1-y0)/L); n=(u[1],-u[0])               # n = right-hand side when rolling from i to j
    return L,u,n,lambda q,o,z=HT: W(x0+u[0]*q+n[0]*o,y0+u[1]*q+n[1]*o,z)
def shadow(i,j):
    L,u,n,p=frame(i,j); q=[p(40,-TW,0),p(L-40,-TW,0),p(L-40,TW,0),p(40,TW,0)]; s.poly([(x+20,y+17) for x,y in q],'#2c0530',opacity=.42)
def chev(p,d,o,w,l): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in (p(d-l,o-w),p(d+l,o),p(d-l,o+w)))
def track(i,j):
    L,u,n,p=frame(i,j); a,b=RB*.62,L-RB*.62; sg=1 if n[1]<0 else -1
    s.poly([p(a,sg*TW),p(b,sg*TW),p(b,sg*TW,0),p(a,sg*TW,0)],WOOD); s.poly([p(a,sg*TW,HT*.42),p(b,sg*TW,HT*.42),p(b,sg*TW,0),p(a,sg*TW,0)],WOODd)
    s.poly([p(a,-TW),p(b,-TW),p(b,TW),p(a,TW)],CREAM); d=''
    for e in (-1,1):
        o0,o1=e*5,e*(TW-7); s.poly([p(a,o0),p(b,o0),p(b,o1),p(a,o1)],LANE)
        lit=(n[0]*e)*-1+(n[1]*e)>0; q0,q1=(o1,o1-e*9) if lit else (o0,o0+e*9); s.poly([p(a,q0),p(b,q0),p(b,q1),p(a,q1)],LANEd)
        m=(o0+o1)/2+(0 if not lit else -e*3)
        for k in range(5): d+=chev(p,a+(b-a)*(.12+.19*k),m,11,e*7)           # painted arrows: right-hand traffic
    s.path(d,stroke='#dd5a8e',sw=5.5)
def lane_items(i,j):
    """marbles that roll from i to j: the news of ball i in front, then what i heard from its other neighbors. Never anything that came from j"""
    rest=[A[u][2] for u in NB[i] if u!=j]; return [(.80,A[i][2])]+list(zip((.36,) if len(rest)==1 else (.50,.20),rest))

def sphere(x,y,r,col):
    dk=darken(col,.26); s.circle(x,y,r,col); q=r*.7071
    s.path(f'M{f1(x+q)} {f1(y-q)}A{f1(r)} {f1(r)} 0 0 1 {f1(x-q)} {f1(y+q)}A{f1(r*1.38)} {f1(r*1.38)} 0 0 0 {f1(x+q)} {f1(y-q)}Z',dk)
    s.path(f'M{f1(x+r*.80)} {f1(y+r*.36)}A{f1(r*.88)} {f1(r*.88)} 0 0 1 {f1(x+r*.30)} {f1(y+r*.83)}',stroke=mix(dk,col,.75),sw=f1(r*.07))
    s.path(f'M{f1(x-r*.74)} {f1(y-r*.20)}A{f1(r*.77)} {f1(r*.77)} 0 0 1 {f1(x-r*.18)} {f1(y-r*.75)}L{f1(x-r*.10)} {f1(y-r*.50)}A{f1(r*.52)} {f1(r*.52)} 0 0 0 {f1(x-r*.48)} {f1(y-r*.12)}Z','#ffffff',opacity=.82); s.circle(x+r*.10,y-r*.70,r*.075,'#ffffff',opacity=.8)
WV=(0,-cos(PH),sin(PH))                              # direction to the camera
def hole(i,j):
    """round opening in ball i where the track to j comes out"""
    x0,y0,t=A[i]; L,u,n,p=frame(i,j)
    if u[1]>.55: return                              # behind the ball
    for al,col in ((45,lighten(KC[t],.35)),(38,darken(KC[t],.62))):
        q=[]
        for k in range(30):
            th=2*math.pi*k/30; v=[u[0]*cos(rad(al))+n[0]*sin(rad(al))*cos(th),u[1]*cos(rad(al))+n[1]*sin(rad(al))*cos(th),sin(rad(al))*sin(th)+.10]
            m=math.sqrt(sum(a*a for a in v)); v=[a/m for a in v]; d=sum(a*b for a,b in zip(v,WV))
            if d<0: v=[a-d*b for a,b in zip(v,WV)]; m=math.sqrt(sum(a*a for a in v)); v=[a/m for a in v]
            q.append(W(x0+RB*v[0],y0+RB*v[1],RB*.96+RB*v[2]))
        s.poly(q,col)
def marble(col):
    s.circle(0,0,10,col); s.path('M7.1 -7.1A10 10 0 0 1 -7.1 7.1A13.5 13.5 0 0 0 7.1 -7.1Z',darken(col,.3)); s.path('M-7.4 2.6C-2 6.4 3.4 -.6 8 1.6C4.6 4.4 -1.6 9.6 -7.4 2.6Z',lighten(col,.62)); s.raw('<ellipse cx="-3.6" cy="-4.6" rx="3.2" ry="2.1" fill="#ffffff" opacity=".95" transform="rotate(-38 -3.6 -4.6)"/>')
MB={t:symbol(marble,q) for t,q in KC.items()}
RM=21.5
def roll(i,j):
    L,u,n,p=frame(i,j); a,b=RB*.95,L-RB*.95; o=28
    for q,t in lane_items(i,j):
        d=a+(b-a)*q; x,y=p(d,o,HT+RM*.72); r=RM*k_(A[i][0]+u[0]*d,A[i][1]+u[1]*d,HT); col=KC[t]
        e0,e1,m0,m1,tp=p(d,o-RM*.86,HT+6),p(d,o+RM*.86,HT+6),p(d-34,o-RM*.7,HT+4),p(d-34,o+RM*.7,HT+4),p(d-74,o,HT+2)
        s.path(f'M{f1(e0[0])} {f1(e0[1])}Q{f1(m0[0])} {f1(m0[1])} {f1(tp[0])} {f1(tp[1])}Q{f1(m1[0])} {f1(m1[1])} {f1(e1[0])} {f1(e1[1])}Z',mix(LANE,col,.5))
        X,Y=p(d,o,HT); s.ellipse(X+4,Y+4,r*.95,r*.62,'#8c2f5c',opacity=.45); use(MB[t],x,y,r/10,rot=(i*37+j*61)%50-25)

# ================================================================== floor and rug
s.rect(-2,-2,1604,1004,s.grad('#ffb39a','#ffc3ae','#ff9fb0'))
for k in range(-11,12): a,b=W(k*105,900),W(k*105,-900); s.line(*a,*b,'#f0887f' if k%2 else '#f59a8d',4)
for i,y in ((-9,500),(-7,620),(6,560),(8,420),(-10,-380),(-8,-520),(8,-480),(9,-330),(7,-600)): a,b=W(i*105,y),W((i+1)*105,y); s.line(*a,*b,'#f0887f',4)
def disc(r,col): s.poly([W(r*cos(rad(a)),r*sin(rad(a))) for a in range(0,360,4)],col)
s.poly([(x+10,y+16) for x,y in [W(745*cos(rad(a)),745*sin(rad(a))) for a in range(0,360,4)]],'#a33a5c',opacity=.35)
d=''
for k in range(150): a=rad(360*k/150); p,q=W(722*cos(a),722*sin(a)),W(752*cos(a),752*sin(a)); d+=f'M{f1(p[0])} {f1(p[1])}L{f1(q[0])} {f1(q[1])}'
s.path(d,stroke='#fff0d8',sw=8)
for r,col in ((728,GOLD),(706,'#c9246c'),(600,'#a51b62'),(500,'#861556'),(300,'#6c0f4c')): disc(r,col)
for r,n,col,z in ((655,36,'#ff7fae',15),(550,30,'#d8387c',11)):
    for k in range(n): x,y=W(r*cos(2*math.pi*k/n),r*sin(2*math.pi*k/n)); s.ellipse(x,y,z,z*.76,col)

# ------------------------------------------------------------------ building blocks and a bear in the far corners
def cube(X,Y,Z,a,col,mark=None):
    q=lambda x,y,z: W(X+x*a,Y+y*a,Z+z*a); side=1 if X<0 else 0
    s.poly([q(0,0,0),q(1,0,0),q(1,0,1),q(0,0,1)],col); s.poly([q(side,0,0),q(side,1,0),q(side,1,1),q(side,0,1)],darken(col,.3)); s.poly([q(0,0,1),q(1,0,1),q(1,1,1),q(0,1,1)],lighten(col,.38))
    s.poly([q(.12,0,.12),q(.88,0,.12),q(.88,0,.88),q(.12,0,.88)],lighten(col,.2)); x,y=q(.5,0,.5)
    if mark=='dot': s.circle(x,y,a*.2,CREAM)
    elif mark=='star': s.poly([(x+a*(.27 if i%2==0 else .12)*sin(math.pi*i/5),y-a*(.27 if i%2==0 else .12)*cos(math.pi*i/5)) for i in range(10)],CREAM)
    elif mark=='tri': s.poly([(x,y-a*.22),(x+a*.24,y+a*.17),(x-a*.24,y+a*.17)],CREAM)
    elif mark=='heart': s.path(f'M{f1(x)} {f1(y+a*.24)}C{f1(x-a*.5)} {f1(y-a*.1)} {f1(x-a*.18)} {f1(y-a*.34)} {f1(x)} {f1(y-a*.08)}C{f1(x+a*.18)} {f1(y-a*.34)} {f1(x+a*.5)} {f1(y-a*.1)} {f1(x)} {f1(y+a*.24)}Z',CREAM)
def cshadow(X,Y,a):
    s.poly([(x+18,y+12) for x,y in (W(X,Y),W(X+a,Y),W(X+a,Y+a),W(X,Y+a))],'#c2506a',opacity=.45)
for q in ((-700,520,120),(-845,470,120),(-850,300,100)): cshadow(*q)
cube(-700,520,0,120,BLUE,'dot'); cube(-845,470,0,120,'#ff5f8f','heart'); cube(-775,490,120,120,GOLD,'star'); cube(-850,300,0,100,TEAL,'tri')
s.ellipse(1462,196,104,20,'#c2506a',opacity=.45); s.prop('teddy-bear',1448,104,214)

# ================================================================== the run, from back to front, with the guessing machine in its middle
for i,j in B: shadow(i,j)
for X,Y,t in A: x,y=W(X,Y,0); s.ellipse(x+20,y+10,RB*1.02,RB*.72,'#2c0530',opacity=.42)
MX,MY=785,420                                        # middle of the bowl's rim
RX,RY,BH=134,80,136
def machine():
    s.poly([(MX-152,MY+268),(MX+176,MY+268),(MX+176,MY+130),(MX-152,MY+130)],'#2c0530',opacity=.45)
    s.poly([(MX-156,MY+142),(MX-128,MY+104),(MX+128,MY+104),(MX+156,MY+142)],'#ffffff'); s.rect(MX-156,MY+138,312,128,CREAM,r=14); s.rect(MX-156,MY+138,312,10,'#ffffff',r=5); s.path(f'M{MX+134} {MY+148}V{MY+266}H{MX+142}a14 14 0 0 0 14 -14V{MY+148}Z','#e6cfe0'); s.rect(MX-156,MY+248,312,18,'#ff5f8f',r=9)
    s.ellipse(MX+6,MY+128,80,18,'#b58ab0',opacity=.55)
    # glass bowl with marbles
    body=f'M{MX-RX} {MY}C{MX-RX} {MY+70} {MX-98} {MY+BH-10} {MX-60} {MY+BH}H{MX+60}C{MX+98} {MY+BH-10} {MX+RX} {MY+70} {MX+RX} {MY}'
    s.path(body+f'A{RX} {RY} 0 0 0 {MX-RX} {MY}Z','#a9d8f7'); s.ellipse(MX,MY,RX,RY,'#d8f3ff'); s.path(f'M{MX-RX} {MY}A{RX} {RY} 0 0 1 {MX+RX} {MY}A{RX} {RY*.62} 0 0 0 {MX-RX} {MY}Z','#b9e2fa')
    cp=s.clip(f'<path d="M{MX-RX+7} {MY}C{MX-RX+7} {MY+66} {MX-94} {MY+BH-18} {MX-58} {MY+BH-8}H{MX+58}C{MX+94} {MY+BH-18} {MX+RX-7} {MY+66} {MX+RX-7} {MY}A{RX-7} {RY-5} 0 0 0 {MX-RX+7} {MY}Z"/>'); q=random.Random(3); T=['C','N','O','Cl','C','N']
    s.raw(f'<g clip-path="{cp}">'); P=[]
    for r in range(8):
        for k in range(9): P.append((MX-150+k*36+(18 if r%2 else 0)+q.uniform(-3,3),MY-32+r*24+q.uniform(-3,3)))
    for x,y in sorted(P,key=lambda v:v[1]):
        if ((x-MX)/118)**2+((y-MY-8)/52)**2<1 or y>MY+8: use(MB[q.choice(T)],x,y,2.0,rot=q.randint(-40,40))
    s.raw('</g>')
    s.path(body+f'A{RX} {RY} 0 0 1 {MX-RX} {MY}Z','#dff5ff',opacity=.30); s.ellipse(MX,MY,RX,RY,'none'); s.raw(f'<ellipse cx="{MX}" cy="{MY}" rx="{RX}" ry="{RY}" fill="none" stroke="#f4fdff" stroke-width="9"/>')
    s.path(f'M{MX-112} {MY+62}C{MX-100} {MY+92} {MX-86} {MY+108} {MX-68} {MY+118}',stroke='#ffffff',sw=9); s.path(f'M{MX+108} {MY+76}q-6 14 -14 22',stroke='#ffffff',sw=7,opacity=.8)
    # dial
    gx,gy,gr=MX,MY+202,40; pt=lambda a,r: (gx+r*cos(rad(a)),gy+r*sin(rad(a)))
    for k,q_ in enumerate(('#ff7f4d','#ffc93c','#a6dc3c','#38d6c4','#4a66f5')):
        a,b=180+36*k+1.5,180+36*(k+1)-1.5; (x0,y0),(x1,y1)=pt(a,gr),pt(b,gr); s.path(f'M{f1(x0)} {f1(y0)}A{gr} {gr} 0 0 1 {f1(x1)} {f1(y1)}',stroke=q_,sw=17,cap='butt')
    s.line(gx,gy,*pt(180+180*.72,gr*.96),INK,6.5); s.circle(gx,gy,7,INK)
    x,y=MX-96,MY+184; s.poly([(x-19,y-9),(x,y-18),(x+19,y-9),(x,y)],'#ffffff',stroke='#c9b6d8',sw=2); s.poly([(x-19,y-9),(x,y),(x,y+20),(x-19,y+11)],'#e3d6ee',stroke='#c9b6d8',sw=2); s.poly([(x+19,y-9),(x,y),(x,y+20),(x+19,y+11)],'#c9b6d8',stroke='#c9b6d8',sw=2)            # a lump that stays a lump
    x,y=MX+92,MY+182; s.path(f'M{x} {y-24}C{x+10} {y-8} {x+19} {y} {x+19} {y+8}a19 17 0 0 1 -38 0C{x-19} {y} {x-10} {y-8} {x} {y-24}Z','#3fa9f5'); s.path(f'M{x-9} {y+8}a10 10 0 0 0 8 9',stroke='#d8f3ff',sw=4)
    s.label(MX,MY+228,'Will it dissolve?',size=33,color=INK,weight=800)
items=[(A[i][1],0,i) for i in range(8)]+[((A[i][1]+A[j][1])/2,1,(i,j)) for i,j in B]+[(-100,2,0)]
def ball(i): X,Y,t=A[i]; x,y=W(X,Y,RB*.96); sphere(x,y,RB*k_(X,Y,RB),KC[t]); [hole(i,j) for j in NB[i]]
for Y,z,q in sorted(items,key=lambda v:-v[0]):
    if z==1: track(*q); roll(*q); roll(q[1],q[0])
    elif z==2: machine()
    else: ball(q)

# ------------------------------------------------------------------ in the end every ball tosses its marbles into the bowl
def inside(x,y,P):
    r=False
    for (x0,y0),(x1,y1) in zip(P,P[1:]+P[:1]):
        if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0: r=not r
    return r
SOLID=[]
for i,j in B:
    L,u,n,p=frame(i,j); sg=1 if n[1]<0 else -1; SOLID.append([p(0,-sg*(TW+9)),p(L,-sg*(TW+9)),p(L,sg*(TW+9),-6),p(0,sg*(TW+9),-6)])
def hop(i,start,ctrl,end,t):
    """dotted flight of one marble; no dots on top of tracks, balls or the marble itself"""
    k=A[i][2]; q=lambda t: tuple((1-t)**2*a+2*t*(1-t)*b+t*t*c_ for a,b,c_ in zip(start,ctrl,end)); mx,my=q(t); d='';acc=0;last=start
    for m in range(1,401):
        x,y=q(m/400); acc+=math.hypot(x-last[0],y-last[1]); last=(x,y)
        if acc<18: continue
        acc=0; balls=[(*W(X,Y,RB*.96),RB*k_(X,Y,RB)+7) for X,Y,_ in A]+[(mx,my,31)]
        if not any(inside(x,y,P) for P in SOLID) and not any(math.hypot(x-a,y-b)<r for a,b,r in balls) and ((x-MX)/(RX+8))**2+((y-MY)/(RY+8))**2>1: d+=f'M{f1(x)} {f1(y)}h.1'
    s.path(d,stroke='#fff6ea',sw=7.5); use(MB[k],mx,my,2.4,rot=20)
hop(7,(198,264),(424,66),(MX-70,MY-50),.38); hop(6,(1450,476),(1412,56),(MX+90,MY-50),.36)
hop(3,(470,392),(570,300),(MX-112,MY+2),.60); hop(4,(548,612),(588,470),(MX-112,MY+22),.62); hop(2,(690,240),(652,318),(MX-84,MY-54),.52)
hop(1,(985,272),(936,288),(MX+90,MY-34),.56); hop(0,(1120,468),(1020,330),(MX+116,MY-4),.52); hop(5,(944,664),(1078,470),(MX+116,MY+22),.55)

# ------------------------------------------------------------------ toy road sign: no U-turns
def sign(x,y,r):
    s.ellipse(x+16,y+126,44,11,'#2c0530',opacity=.4); s.rect(x-7,y+r-8,14,132-r,'#ffffff'); s.rect(x+1,y+r-8,6,132-r,'#cdbfe0')
    for k in range(3): s.rect(x-7,y+r+8+k*24,14,12,'#ef2f55')
    s.path(f'M{x-34} {y+130}a34 20 0 0 1 68 0Z',BLUE); s.ellipse(x,y+130,34,8,'#3a51d6')
    s.circle(x+6,y+9,r+6,'#2c0530',opacity=.35); s.circle(x,y,r+6,'#ffffff'); s.circle(x,y,r-5,'#ffffff',stroke='#ef2f55',sw=13)
    s.path(f'M{x+17} {y+29}V{y-7}a17 17 0 0 0 -34 0V{y+8}',stroke=INK,sw=11,cap='butt'); s.poly([(x-34,y+7),(x,y+7),(x-17,y+30)],INK); q=(r-5)*.7071; s.line(x-q,y-q,x+q,y+q,'#ef2f55',12)
sign(1158,772,58)

# ------------------------------------------------------------------ the cat naps in the sun
def cat(x,y,k):
    F,Fd,Fl='#9d8af2','#6f58d1','#d5caff'
    with s.at(x,y,k):
        s.ellipse(20,8,190,24,'#2c0530',opacity=.32); s.path('M150 -26C214 -30 226 -92 190 -112C168 -122 156 -100 170 -90',stroke=Fd,sw=30); s.path('M194 -111C172 -121 158 -101 170 -90',stroke=Fl,sw=30)
        s.path('M-140 4C-152 -36 -146 -74 -122 -96C-90 -124 -34 -127 22 -128C116 -130 178 -84 176 -14C176 6 166 12 146 12H-128C-134 12 -138 9 -140 4Z',F); s.path('M-140 4C-150 -30 -148 -58 -136 -78C-96 -52 -76 -30 -80 12H-128C-134 12 -138 9 -140 4Z',Fl); s.path('M176 -14C176 6 166 12 146 12H-60C40 4 130 -30 150 -92C168 -72 177 -44 176 -14Z',Fd)
        for a,b,d in ((8,-128,44),(48,-125,40),(86,-114,34)): s.path(f'M{a} {b}q10 {d*.5} 0 {d}',stroke=Fd,sw=12)
        s.path('M70 12C56 -30 84 -66 122 -62C150 -58 160 -30 152 12Z',lighten(F,.12)); s.rect(44,-10,92,24,Fl,r=12); s.path('M62 14v-9M78 14v-9',stroke=Fd,sw=4)
        s.rect(-176,-14,104,26,Fl,r=13); s.rect(-148,-24,92,26,'#ebe4ff',r=13); s.path('M-134 2v-9M-118 2v-9M-162 12v-9',stroke=Fd,sw=4)
        s.path('M-134 -58Q-86 -30 -40 -58',stroke='#ff4f8a',sw=13); s.circle(-90,-36,11,GOLD); s.path('M-97 -34h14',stroke='#b9702c',sw=3.5)
        s.poly([(-150,-150),(-142,-214),(-98,-176)],F,F,6); s.poly([(-84,-176),(-38,-212),(-30,-148)],Fd,Fd,6); s.poly([(-141,-162),(-136,-196),(-112,-174)],'#ff9ec4'); s.poly([(-72,-172),(-45,-194),(-40,-160)],'#ff9ec4')
        s.ellipse(-90,-118,70,62,F); s.path('M-36 -158A70 62 0 0 1 -96 -56A84 74 0 0 0 -36 -158Z',Fd); s.path('M-104 -178v22M-88 -180v26M-72 -177v22',stroke=Fd,sw=9)
        s.ellipse(-100,-92,34,24,'#f3eeff')
        for X in (-122,-70): s.ellipse(X,-122,15,18,'#ffffff'); s.ellipse(X-4,-126,9,13,NIGHT); s.circle(X-7,-132,3.6,'#ffffff')
        s.path('M-108 -104h16l-8 9Z','#ff4f8a',stroke='#ff4f8a',sw=3); s.path('M-100 -95v6q-8 9 -16 2M-100 -89q8 9 16 2',stroke=NIGHT,sw=4); s.path('M-134 -98l-34 -6M-134 -90l-32 6M-62 -98l30 -8M-62 -90l30 4',stroke='#ffffff',sw=4); s.ellipse(-138,-104,8,6,'#ff9ec4'); s.ellipse(-56,-104,8,6,'#ff9ec4')
cat(1384,964,.95)

# ------------------------------------------------------------------ the plan: a flat map in crayon, dots and lines
def crayon(x,y,rot,col,L=92):
    with s.at(x,y,1,rot): s.rect(-L/2+4,-6,L,20,'#2c0530',r=6,opacity=.35); s.poly([(L/2-2,-8),(L/2+20,-3),(L/2+20,3),(L/2-2,8)],lighten(col,.12)); s.rect(-L/2,-11,L,22,col,r=5); s.rect(-L/2,1,L,10,darken(col,.25),r=5); s.rect(-L*.30,-11,L*.6,22,lighten(col,.45)); s.rect(-L*.30,1,L*.6,10,lighten(col,.2)); s.rect(-L*.30,-2,L*.6,4,col)
with s.at(497,908,.93,5):
    s.rect(-118,-68,246,152,'#2c0530',r=6,opacity=.35); s.rect(-124,-78,246,152,'#fffdf4',r=6); s.poly([(122,40),(122,74),(88,74)],'#e6d6e2'); s.poly([(122,40),(88,40),(88,74)],'#cdb9cf')
    f=lambda i: (A[i][0]*.137,-A[i][1]*.137-3); s.path(''.join(f'M{f1(f(i)[0])} {f1(f(i)[1])}L{f1(f(j)[0])} {f1(f(j)[1])}' for i,j in B),stroke=INK,sw=6)
    for i in range(8): s.circle(*f(i),13,KC[A[i][2]]); s.path(f'M{f1(f(i)[0]-7)} {f1(f(i)[1]+3)}l9 -10M{f1(f(i)[0]-1)} {f1(f(i)[1]+7)}l8 -9',stroke=lighten(KC[A[i][2]],.4),sw=3)
crayon(668,962,-28,'#ff6a3a'); crayon(756,968,14,'#4a66f5')

# ------------------------------------------------------------------ labels
x,y=W(A[5][0],A[5][1],RB*.96); s.label(x-3,y+16,'Atom',size=46,color=INK,weight=900)
def tagr(x,y,t,rot,size=42,fill=CREAM):
    w=text_w(t,size,800)+44; h=size*1.5
    with s.at(x,y,1,rot): s.rect(-w/2+4,-h/2+7,w,h,'#2c0530',r=12,opacity=.4); s.rect(-w/2,-h/2,w,h,fill,r=12); s.label(0,0,t,size=size,color=INK,weight=800)
x,y=W((A[4][0]+A[5][0])/2,(A[4][1]+A[5][1])/2,0); s.line(x-20,y+36,x-14,y+76,CREAM,7); s.circle(x-20,y+34,9,CREAM); tagr(x-10,y+98,'Bond',9)
s.line(1302,406,1300,450,CREAM,7); s.circle(1300,451,9,CREAM); tagr(1308,378,'Message',9.5)

# ================================================================== Chip lowers the card of facts
KX,KY,KS=212,742,256; COL=GOLD; ARM=darken(COL,.12)
s.ellipse(KX+10,KY+168,170,24,'#2c0530',opacity=.30)
s.chip(KX,KY,KS,pose='sit',mood='happy',color=COL,shoes=TEAL,shadow=False,arms=False,look=(5,-4))
ROD=((222,872),(372,724),(610,410),(792,214)); rod=lambda t: tuple((1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c_+t**3*d_ for a,b,c_,d_ in zip(*ROD)); rp='M222 872C372 724 610 410 792 214'
s.path(rp,stroke='#a3651f',sw=13); s.path(rp,stroke='#ffd98a',sw=8); x,y=rod(.205); s.circle(x+17,y+17,20,'#2c3fb8'); s.circle(x+15,y+14,12,'#a9baff'); s.line(x+15,y+14,x+30,y+30,'#ffffff',5)
s.path('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in (rod(.36*k/12) for k in range(13))),stroke=BLUE,sw=21); s.path('M'+'L'.join(f'{f1(a-4)} {f1(b-4)}' for a,b in (rod(.08+.24*k/8) for k in range(9))),stroke='#a9baff',sw=5)
s.path('M792 214V286',stroke='#ffffff',sw=4)
L_,R_=rod(.05),rod(.315)                             # both hands on the handle
AR_='M92 752C40 768 34 820 92 834Q160 849 238 846'       # the left arm: elbow out to the side, then across in front to the lower hand
s.path('M124 851Q176 860 236 857',stroke=darken(COL,.36),sw=17*KS/200); s.path(AR_,stroke=ARM,sw=17*KS/200); s.path(f'M333 758Q404 772 {f1(R_[0])} {f1(R_[1])}',stroke=ARM,sw=17*KS/200)
for q in (L_,R_): s.glove(*q,KS)
with s.at(KX,KY,KS/200):                             # beanie with a propeller
    s.path('M-70 -92C-74 -150 -42 -166 0 -166C42 -166 74 -150 70 -92Z','#ff5f8f'); s.path('M-28 -92C-30 -138 -18 -160 0 -166C18 -160 30 -138 28 -92Z',CREAM); s.path('M28 -92C30 -138 18 -160 0 -166C42 -166 74 -150 70 -92Z',BLUE); s.path('M48 -92C54 -126 46 -150 24 -163C56 -156 74 -140 70 -92Z',darken(BLUE,.3)); s.path('M-56 -112C-54 -134 -44 -146 -30 -152',stroke='#ffb3cc',sw=7)
    s.rect(-82,-102,164,18,TEAL,r=9); s.rect(20,-102,62,18,darken(TEAL,.25),r=9); s.rect(-4,-186,8,22,INK,r=3)
    s.path('M0 -186C-20 -206 -66 -206 -76 -192C-66 -178 -20 -178 0 -186Z',GOLD if COL!=GOLD else '#a6dc3c'); s.path('M0 -186C20 -194 66 -196 76 -182C66 -168 20 -172 0 -186Z',darken('#a6dc3c',.25)); s.circle(0,-186,8,'#ef2f55')
with s.at(792,334,1,-4):
    s.rect(-74,-46,156,108,'#2c0530',r=10,opacity=.35); s.rect(-78,-54,156,108,'#fff8d8',r=10); s.rect(-78,-54,156,20,'#ff5f8f',r=9); s.rect(-78,-42,156,9,'#ff5f8f'); s.circle(0,-44,6,INK); s.label(0,-6,'200',size=54,color=INK,weight=900); s.label(0,34,'facts',size=36,color=INK,weight=800)
s.save('/home/user/sky-book/art/mit-barzilay-2.svg')
