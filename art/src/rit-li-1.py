import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A caravan under a huge moon carries eight equal jars: one for cooling (snowflake), seven for making electricity (lightning).
# The water rises out of the jars and is gone, and Chip leaves a literal water footprint in the sand.
s=Scene('rit-li-1','papaya',title='Eight jars of water for one chatbot',
  desc='On a cool night under a huge moon, Chip, a small computer chip in a striped nightcap, walks across violet dunes with a lantern and leads four camels. The camels carry eight equal clay jars: one orange jar with a snowflake, for cooling, and seven blue jars with lightning bolts, for electricity. Water rises from every jar into the air. Chip leaves a trail of blue footprints, a water footprint, and a small desert fox drinks from one of them.')
c=s.c; INK=c.ink; cos,sin,rad=math.cos,math.sin,math.radians; R=random.Random(11)
BLUE,BLUED,BLUEL='#1f8ff5','#1160bf','#8fd4ff'
ORG,ORGD,ORGL='#ff6a2b','#cb3c22','#ffb98a'
CREAM,GOLD='#fff3dc','#ffd23f'
WATER,WATERL,WATERD='#35b4ff','#c9f0ff','#1577d6'

# ================================================================== helpers
def sm(pts,closed=True,k=1/6):
    """a soft curve through the points"""
    n=len(pts); g=(lambda i:pts[i%n]) if closed else (lambda i:pts[max(0,min(n-1,i))]); d=f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if closed else n-1):
        a,b,e,f=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(e[0]-a[0])*k)} {f1(b[1]+(e[1]-a[1])*k)} {f1(e[0]-(f[0]-b[0])*k)} {f1(e[1]-(f[1]-b[1])*k)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if closed else '')
@contextlib.contextmanager
def inside(d):
    cp=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def fadeR(col,o0,mid=.5,om=.45):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*om:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def star4(x,y,z,col='#ffffff',op=None):
    e=z*.24; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)
def lerp(P,x):
    for (a,b),(e,f) in zip(P,P[1:]):
        if a<=x<=e: t=(x-a)/(e-a); t=t*t*(3-2*t); return b+(f-b)*t
    return P[0][1] if x<P[0][0] else P[-1][1]

# ================================================================== sky
MX,MY,MR=884,258,216
s.rect(-2,-2,1604,800,s.grad('#0f0a36','#25136a','#451f94','#6f2b9c','#a93a92','#e8617a','#ff9b6a'))
for r,o in ((560,.10),(420,.13),(310,.17)): s.circle(MX,MY,r,'#b58cff',opacity=o)
for _ in range(130):
    x,y=R.uniform(8,1592),R.uniform(8,450)
    if math.hypot(x-MX,y-MY)>MR+26: s.circle(x,y,R.choice((1.8,2.2,2.6,3.4)),R.choice(('#ffffff','#ffe9c0','#d9c8ff')),opacity=round(R.uniform(.55,1)*(1-y/900),2))
for x,y,z in ((70,92,15),(236,52,10),(470,120,13),(610,60,9),(1180,60,12),(1330,120,9),(1540,86,15),(1240,360,9),(560,330,8),(52,318,11),(1572,330,8),(172,176,8)): star4(x,y,z,'#fff3c9')
# the moon
s.circle(MX,MY,MR,'#fff1cf')
with inside(f'M{MX-MR} {MY}a{MR} {MR} 0 1 0 {2*MR} 0a{MR} {MR} 0 1 0 {-2*MR} 0Z'):
    s.path(f'M{MX+104} {MY-MR-10}C{MX+214} {MY-70} {MX+176} {MY+110} {MX-70} {MY+MR+8}H{MX+MR+20}V{MY-MR-10}Z','#ffdfb4')
    for x,y,r in ((-184,-14,18),(-176,48,26),(-112,88,36),(-46,152,22),(190,-8,17),(174,52,28),(108,108,30),(34,170,32),(-66,-184,16),(-10,-198,10),(80,-182,22),(136,156,16),(46,80,13),(-30,84,8)):
        s.circle(MX+x,MY+y,r,'#f7d0a4'); s.path(f'M{f1(MX+x-r*.78)} {f1(MY+y-r*.18)}A{f1(r*.8)} {f1(r*.8)} 0 0 1 {f1(MX+x+r*.1)} {f1(MY+y-r*.8)}',stroke='#e2ae80',sw=f1(max(3,r*.16)))
s.poly([(286,58),(414,112),(410,120)],'#fff3c9',opacity=.85); star4(414,116,13,'#ffffff')      # a shooting star

# ================================================================== far dunes: moonlit on their left sides
def dunes(P,col,edge,sw): s.path(sm(P,False)+'V900H-30Z',col); s.path(sm(P,False),stroke=edge,sw=sw)
dunes([(-30,640),(150,606),(330,634),(560,604),(800,640),(1050,608),(1290,636),(1480,600),(1640,620)],'#c94a94','#ff9fb0',4)
def hall(x,y,k=1):
    with s.at(x,y,k):
        W1,W2,LT='#4a2088','#371670','#c4fbff'
        for dx,h in ((62,74),(96,62)):
            s.path(f'M{dx-15} 0C{dx-9} {-h*.45:.1f} {dx-10} {-h*.8:.1f} {dx-12} {-h}H{dx+12}C{dx+10} {-h*.8:.1f} {dx+9} {-h*.45:.1f} {dx+15} 0Z',W1); s.path(f'M{dx+3} 0C{dx+3} {-h*.45:.1f} {dx+3} {-h*.8:.1f} {dx+3} {-h}H{dx+12}C{dx+10} {-h*.8:.1f} {dx+9} {-h*.45:.1f} {dx+15} 0Z',W2)
            s.path(f'M{dx-7} {-h-5}C{dx-14} {-h-20} {dx+8} {-h-26} {dx} {-h-44}C{dx+16} {-h-28} {dx-2} {-h-20} {dx+7} {-h-5}Z','#b7a0ea')
        s.rect(-74,-46,112,50,W1); s.rect(14,-46,24,50,W2); s.rect(-80,-54,124,10,'#6a3cb4',r=3)
        for j in range(2):
            for i in range(5): s.rect(-66+i*17,-36+j*17,11,9,LT if (i+j)%3 else '#ffe07a',r=2)
dunes([(-30,676),(120,654),(300,682),(520,646),(760,688),(980,656),(1200,694),(1430,652),(1640,676)],'#92379f','#d56bc0',4)
dunes([(-30,724),(160,712),(420,734),(700,700),(950,730),(1180,706),(1420,734),(1640,708)],'#6530a8','#a566dd',5)

# ================================================================== the big dune
CREST=[(-30,858),(120,836),(300,812),(471,796),(640,782),(788,772),(950,765),(1105,762),(1270,764),(1422,770),(1640,790)]
cy=lambda x: lerp(CREST,x)
s.path(sm(CREST,False)+'V1010H-30Z',s.grad('#7d5af0','#6844d8','#5434bd'))
FACE=s.clip(f'<path d="{sm(CREST,False)}V1010H-30Z"/>')

# ================================================================== jars
JAR='M-19 -74C-18 -60 -24 -54 -38 -45C-57 -32 -60 -8 -57 14C-52 46 -36 68 -25 84Q0 92 25 84C36 68 52 46 57 14C60 -8 57 -32 38 -45C24 -54 18 -60 19 -74Z'
def snow(x,y,r,col='#ffffff',sw=7):
    d=''
    for k in range(6):
        a=rad(60*k-90); ux,uy=cos(a),sin(a); d+=f'M{f1(x)} {f1(y)}L{f1(x+r*ux)} {f1(y+r*uy)}'
        for q in (-1,1): b=a+q*rad(48); px,py=x+r*.56*ux,y+r*.56*uy; d+=f'M{f1(px)} {f1(py)}L{f1(px+r*.36*cos(b))} {f1(py+r*.36*sin(b))}'
    s.path(d,stroke=col,sw=sw)
def bolt(x,y,h,col=GOLD):
    k=h/100; s.poly([(x+a*k,y+b*k) for a,b in ((12,-50),(-30,8),(-4,8),(-14,50),(32,-12),(5,-12),(18,-50))],col,stroke=col,sw=f1(5*k))
PLAIN=False     # True while the shadows are drawn: a calm outline without fringe, tail, tufts and handles
def jar(x,y,kind,k=1.04,rot=0):
    """a clay jar, x,y = middle: 'cool' is orange with a snowflake, 'power' is blue with a lightning bolt"""
    b,d,l=(ORG,ORGD,ORGL) if kind=='cool' else (BLUE,BLUED,BLUEL)
    with s.at(x,y,k,rot):
        for q in () if PLAIN else (-1,1): s.path(f'M{q*20} -66C{q*46} -80 {q*58} -54 {q*42} -36',stroke=darken(d,.12) if q>0 else d,sw=10)
        s.path(JAR,b)
        with inside(JAR):
            s.path('M22 -90C24 -58 44 -40 34 0C26 44 0 70 -40 74L-30 110H80V-90Z',d)
            s.path('M-70 -34Q0 -18 70 -34V-24Q0 -8 -70 -24Z',l,opacity=.75); s.path('M-70 48Q0 64 70 48V56Q0 72 -70 56Z',l,opacity=.75)
        s.path('M-47 -2C-48 -18 -42 -28 -32 -34',stroke=lighten(l,.45),sw=7)
        s.rect(-29,-88,58,17,b,r=8); s.path('M8 -88H21a8 8 0 0 1 8 8.5a8 8 0 0 1 -8 8.5H2Q8 -78 8 -88Z',d); s.rect(-21,-85,24,5,lighten(l,.3),r=2.5)
        if kind=='cool': snow(-1,19,25,'#ffffff',6.5)
        else: bolt(0,19,58)
def drop(x,y,r,col=WATER,hi=WATERL): s.path(f'M{f1(x)} {f1(y-r*1.7)}C{f1(x+r*.5)} {f1(y-r*.85)} {f1(x+r)} {f1(y-r*.4)} {f1(x+r)} {f1(y+r*.1)}A{f1(r)} {f1(r)} 0 1 1 {f1(x-r)} {f1(y+r*.1)}C{f1(x-r)} {f1(y-r*.4)} {f1(x-r*.5)} {f1(y-r*.85)} {f1(x)} {f1(y-r*1.7)}Z',col); s.path(f'M{f1(x-r*.5)} {f1(y+r*.1)}a{f1(r*.5)} {f1(r*.5)} 0 0 0 {f1(r*.4)} {f1(r*.45)}',stroke=hi,sw=f1(max(2.4,r*.3)))
def vapor(x,y,m=1,near=False):
    """water leaving a jar: a pale curl with drops, straight up into the night (near = a camel's nose is close)"""
    with s.at(x,y,1,0,flip=m<0):
        s.path('M-7 2C-16 -22 10 -34 6 -58C3 -78 -18 -84 -13 -106C-9 -122 10 -124 13 -111C15 -101 4 -98 2 -105C-1 -92 20 -84 22 -60C24 -34 4 -22 8 2Z','#a9e4ff',opacity=.92)
        s.path('M-1 -4C-8 -24 16 -38 14 -60C12 -74 0 -82 -3 -93',stroke='#ffffff',sw=4,opacity=.85)
        drop(-25,-118 if near else -62,6 if near else 8.5); drop(31,-88,7); drop(-20 if not near else 4,-128 if not near else -140,5.5)

# ================================================================== camels
def limb(P,col):
    """a tapering leg: P = [(x,y,width), ...]"""
    L,Q=[],[]; n=len(P)
    for i,(x,y,w) in enumerate(P):
        a,b=P[max(0,i-1)],P[min(n-1,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; m=math.hypot(dx,dy) or 1; L.append((x-dy/m*w/2,y+dx/m*w/2)); Q.append((x+dy/m*w/2,y-dx/m*w/2))
    s.path(sm(L+Q[::-1],True,1/7),col)
def camel(x,y,k,rot,coat,hair,cloth,jars,phase=0,head=0,eye='happy'):
    """x,y = the ground under the middle of the body; walks to the left. Near legs swing together, as camels really walk."""
    B,D=coat; F=mix(B,D,.75); a=1 if phase==0 else -1; q,t,w=cloth
    with s.at(x,y,k,rot):
        for hx,sw_,back in ((-104,a*34,0),(104,a*34,1)):
            fx=hx+sw_; knee=(hx+fx)/2+(8 if back else -8)
            limb([(hx,-196,58 if back else 44),(knee+(6 if back else 0),-98,27),(fx+(2 if back else 0),-34,19),(fx,-8,23)],F); s.ellipse(knee+(5 if back else 0),-96,15,17,F); s.path(f'M{f1(fx-25)} 0C{f1(fx-27)} -20 {f1(fx-8)} -24 {f1(fx+4)} -22C{f1(fx+18)} -20 {f1(fx+20)} -6 {f1(fx+18)} 0Z',darken(F,.12))
        if not PLAIN: s.path('M148 -236C172 -224 176 -190 166 -162',stroke=F,sw=11); s.path('M166 -172C182 -156 182 -128 168 -112C158 -126 152 -152 158 -170Z',hair)
        body=[(-186,-378),(-187,-335),(-200,-288),(-206,-240),(-190,-194),(-152,-160),(-100,-146),(0,-150),(80,-162),(128,-176),(154,-206),(152,-242),(124,-266),(90,-282),(60,-326),(30,-372),(0,-386),(-30,-372),(-60,-326),(-90,-280),(-112,-262),(-128,-274),(-136,-325),(-134,-376),(-158,-400)]
        d=sm(body); s.path(d,B)
        with inside(d):
            s.path('M-146 -400C-150 -340 -152 -300 -138 -262C-120 -236 -112 -200 -60 -188C20 -176 90 -190 128 -238C140 -256 150 -270 170 -276V-120H-190L-172 -176C-150 -186 -160 -200 -166 -230C-172 -270 -158 -330 -160 -400Z',D,opacity=.55)
        if not PLAIN: s.path('M-209 -262C-218 -240 -210 -212 -196 -192C-199 -212 -195 -222 -199 -236C-193 -250 -203 -252 -209 -262Z',hair)
        for hx,sw_,back in ((104,a*28,1),(-112,a*28,0)):
            fx=hx-sw_; knee=(hx+fx)/2+(10 if back else -8)
            limb([(hx,-214,74 if back else 56),(hx-sw_*.2,-150,56 if back else 42),(knee,-98,31),(fx+(3 if back else 0),-36,22),(fx,-8,26)],B); s.path(f'M{f1(knee+3)} -100L{f1(fx+4)} -20H{f1(fx+11)}L{f1(knee+15)} -100Z',D,opacity=.55); s.ellipse(knee,-97,17.5,18.5,B); s.path(f'M{f1(knee-9)} -92a11 11 0 0 0 18 2',stroke=D,sw=4.5)
            s.path(f'M{f1(fx-29)} 0C{f1(fx-31)} -23 {f1(fx-10)} -28 {f1(fx+4)} -26C{f1(fx+21)} -24 {f1(fx+24)} -8 {f1(fx+21)} 0Z',B); s.path(f'M{f1(fx-2)} 0C{f1(fx+8)} -8 {f1(fx+6)} -20 {f1(fx+4)} -26C{f1(fx+21)} -24 {f1(fx+24)} -8 {f1(fx+21)} 0Z',D); s.path(f'M{f1(fx-16)} -1V-9',stroke=D,sw=4)
        top=[(-122,-262),(-90,-284),(-63,-328),(-33,-377),(0,-392),(33,-377),(63,-328),(92,-285),(122,-266)]; dn=sm(top,False)+'C126 -230 128 -190 127 -158Q0 -122 -128 -154C-130 -190 -126 -236 -122 -262Z'
        for i in range(0 if PLAIN else 13):  # fringe along the lower edge
            v=.03+i*.94/12; u=-128*(1-v)**2+127*v*v; yy=-154*(1-v)**2-244*v*(1-v)-158*v*v; s.line(u,yy-4,u,yy+13,w if i%2 else t,8)
        s.path(dn,q)
        with inside(dn):
            s.path('M30 -400C60 -300 110 -300 96 -120H140V-400Z','#e8a01c' if q=='#ffc928' else darken(q,.25)); s.path('M-134 -180Q0 -152 134 -184V-165Q0 -133 -134 -161Z',t)
            for yy,cc in ((-338,t),(-308,w)): s.path('M'+'L'.join(f'{-40+i*10} {yy+(11 if i%2 else -11)}' for i in range(9)),stroke=cc,sw=6)
        for px,kd in ((-70,jars[0]),(70,jars[1])):
            s.path(f'M{px} -320Q{px*.6} -350 0 -384',stroke='#6b2f3a',sw=7); jar(px,-248,kd,rot=-rot); s.path(f'M{px-20} -311Q{px} -302 {px+20} -311',stroke='#ffe7b0',sw=7); s.path(f'M{px+(20 if px<0 else -20)} -311Q{px*.42} -346 0 -386',stroke='#ffe7b0',sw=7)
        s.rect(-17,-400,34,21,'#b0602e',r=8); s.rect(-17,-400,34,9,'#e9a765',r=4.5)
        with s.at(-155,-390,.96,head):
            s.path('M10 -26C22 -46 34 -50 40 -46C42 -34 30 -18 18 -10Z',D)
            hd=sm([(18,2),(12,-20),(-8,-35),(-34,-35),(-58,-25),(-84,-17),(-102,-6),(-109,8),(-105,20),(-92,25),(-86,33),(-74,37),(-60,34),(-40,35),(-18,38),(8,30)]); s.path(hd,B)
            with inside(hd): s.path('M20 -40C22 0 -20 24 -92 25L-86 60H40V-40Z',D,opacity=.55)
            s.path('M2 -28C6 -50 18 -58 26 -57C32 -44 22 -26 12 -18Z',B); s.path('M8 -28C11 -42 18 -49 23 -49C24 -40 18 -28 13 -23Z','#ff9b8a')
            s.path('M-28 -34C-30 -46 -22 -56 -16 -48C-12 -60 0 -60 2 -48C10 -52 16 -40 8 -30C0 -24 -20 -26 -28 -34Z',hair)
            s.path('M-106 15C-98 26 -82 25 -66 19',stroke=darken(D,.45),sw=5); s.path('M-98 -1q-7 2 -8 8',stroke=darken(D,.45),sw=5); s.ellipse(-52,13,11,7,'#ff8f7d',opacity=.65)
            if eye=='happy':
                s.ellipse(-34,-10,15.5,18,'#ffffff'); s.ellipse(-37,-7,10,12.5,NIGHT); s.circle(-41,-12.5,4,'#ffffff'); s.circle(-34,-2,2,'#ffffff')
                s.path('M-50 -16C-45 -33 -23 -33 -18 -15C-27 -22 -41 -23 -50 -16Z',D); s.path('M-50 -15C-42 -24 -26 -24 -18 -14M-18 -15L-10 -20M-21 -20L-15 -28',stroke=NIGHT,sw=4)
            if eye=='sleepy':
                s.ellipse(-35,-8,15,15,'#ffffff'); s.ellipse(-37,-2,8.5,9,NIGHT); s.path('M-51 -6C-51 -29 -19 -29 -19 -6Q-35 -2 -51 -6Z',D); s.path('M-52 -5Q-35 -1 -18 -5M-18 -5L-10 -7M-21 -3L-14 2',stroke=NIGHT,sw=4)
            if eye=='closed': s.path('M-52 -9Q-36 7 -20 -9M-20 -9L-12 -10M-24 -4L-18 1M-31 -1L-28 6',stroke=NIGHT,sw=4.5)
            if eye=='up':
                s.ellipse(-34,-10,15,17,'#ffffff'); s.ellipse(-38,-16,8.5,9.5,NIGHT); s.circle(-41,-20,3,'#ffffff'); s.path('M-17 -14L-9 -20M-20 -18L-14 -26',stroke=NIGHT,sw=4); s.path('M-50 -15C-45 -31 -24 -31 -18 -15',stroke=D,sw=5)
            s.path('M-72 -23C-66 -8 -66 12 -70 34',stroke=t,sw=8); s.path('M-67 -1C-40 8 -10 8 14 3',stroke=t,sw=8)
            for u in (-50,-26,-2): s.circle(u,5,3.2,q)
            s.circle(-68,20,6.5,GOLD)
        s.path('M-196 -298Q-166 -280 -130 -298',stroke=q,sw=16); s.path('M-196 -298Q-166 -280 -130 -298',stroke=t,sw=4.5)
        s.path('M-180 -282a15 15 0 0 1 30 0l4 14h-38Z',GOLD); s.path('M-162 -297a15 15 0 0 1 12 15l4 14h-16Z','#d99a1c'); s.circle(-165,-264,5,'#7a3b22')

K=.90; PITCH=352*K; C4=1422; CXS=[C4-3*PITCH,C4-2*PITCH,C4-PITCH,C4]; ROT=[-4,-2.6,-.6,1.6]
COATS=[(('#ffdfae','#e0a878'),'#9a5a34',('#5c2390','#ffd23f','#ff9fc0')),(('#f6bf80','#cc8450'),'#7a4028',('#ff5c8a','#fff3dc','#ffd23f')),
       (('#cd8250','#985434'),'#4a2320',('#ffc928','#d7263d','#fff3dc')),(('#ffd9a6','#dba271'),'#8a4c2e',('#d92b52','#ffd23f','#fff3dc'))]
JARS=[('cool','power')]+[('power','power')]*3
ROPE='#ff7aa6'
def onto(i,px,py):
    """picture position of the point px,py on camel i"""
    a=rad(ROT[i]); X,Y=px*K,py*K; return CXS[i]+X*cos(a)-Y*sin(a),cy(CXS[i])+3+X*sin(a)+Y*cos(a)
def draw_camel(i): coat,hair,cloth=COATS[i]; camel(CXS[i],cy(CXS[i])+3,K,ROT[i],coat,hair,cloth,JARS[i],phase=i%2,head=(2,6,-3,5)[i],eye=('happy','sleepy','up','closed')[i])

# ================================================================== on the sand: wind ripples, long moon shadows
SHADE='#4a2cb4'
s.raw(f'<g clip-path="{FACE}">')
s.path(sm([(x,cy(x)+30+22*sin(x/170)) for x in range(-40,1700,120)],False)+'V1010H-30Z','#6a47dc')
s.path(sm([(x,cy(x)+88+20*sin(x/210+1.4)) for x in range(-40,1700,120)],False)+'V1010H-30Z','#5e3ccd')
s.path(sm([(x,cy(x)+150+18*sin(x/190+3.0)) for x in range(-40,1700,120)],False)+'V1010H-30Z','#5333bd')
import re
for i in range(4):
    PLAIN=True; n0=len(s.out); draw_camel(i); g=''.join(s.out[n0:]); del s.out[n0:]; PLAIN=False
    g=re.sub(r'(fill|stroke)="#[0-9a-fA-F]{3,6}"',lambda m:f'{m[1]}="{SHADE}"',g); g=re.sub(r' opacity="[\d.]+"','',g)
    y0=cy(CXS[i])+3; sx=(CXS[i]-MX)/1500; sy=.33; m=math.tan(rad(ROT[i])); y1=y0-m*CXS[i]          # the ground under this camel is the line y = y1 + m*x
    s.raw(f'<g transform="matrix({1+sx*m:.4f} {(1+sy)*m:.4f} {-sx:.3f} {-sy:.3f} {sx*y1:.1f} {y1*(1+sy):.1f})">{g}</g>')
s.raw('</g>')
s.path(sm(CREST,False),stroke='#cbb4ff',sw=6)
for i in range(4):                       # the water leaves the jars
    for px in (-70,70): x,y=onto(i,px,-336); vapor(x,y,1 if px<0 else -1,near=px>0 and i<3)
for i in range(3):                       # lead ropes from saddle to halter
    x0,y0=onto(i,150,-236); x1,y1=onto(i+1,-220,-371); s.path(f'M{f1(x0)} {f1(y0)}Q{f1(x0+34)} {f1(y0+26)} {f1(x1)} {f1(y1)}',stroke=ROPE,sw=7)
for i in (3,2,1,0): draw_camel(i)

# ================================================================== Chip in front, with lantern and rope
CX,CY,CS=184,812,194; Kc=CS/200; TEAL='#19c2b8'; PINK,CRM='#ff4f79','#fff0dc'
def taper(P,W_,cols,n=30,fringe=False):
    """a striped tube along a smooth spine: P = spine points, W_ = widths at those points"""
    m=len(P); q=lambda i:P[max(0,min(m-1,i))]; Z=[]
    for j in range(n+1):
        u=j/n*(m-1); i=min(m-2,int(u)); v=u-i; a,b,c_,d=q(i-1),q(i),q(i+1),q(i+2)
        f=lambda k:.5*((2*b[k])+(-a[k]+c_[k])*v+(2*a[k]-5*b[k]+4*c_[k]-d[k])*v*v+(-a[k]+3*b[k]-3*c_[k]+d[k])*v**3); Z.append((f(0),f(1),W_[i]+(W_[i+1]-W_[i])*v))
    E=[]
    for j,(x,y,w) in enumerate(Z):
        a,b=Z[max(0,j-1)],Z[min(n,j+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; h=math.hypot(dx,dy) or 1; E.append((x-dy/h*w/2,y+dx/h*w/2,x+dy/h*w/2,y-dx/h*w/2,dx/h,dy/h))
    if fringe:
        a=E[-1]
        for v in (.08,.3,.5,.7,.92): x,y=a[0]+(a[2]-a[0])*v,a[1]+(a[3]-a[1])*v; s.line(x-a[4]*3,y-a[5]*3,x+a[4]*13,y+a[5]*13,cols[0],5)
    st=len(cols); size=(n+1)/fringe if fringe else 3
    s.poly([(e[0],e[1]) for e in E]+[(e[2],e[3]) for e in E[::-1]],cols[0],stroke=cols[0],sw=2)
    for j in range(0,n,6): k=min(n,j+3); s.poly([(e[0],e[1]) for e in E[j+3:k+4]]+[(e[2],e[3]) for e in E[j+3:k+4][::-1]],cols[1]) if j+3<n else None
    return E
def fist(x,y,k,rot=0):
    """a white glove closed round something that runs from top to bottom"""
    with s.at(x,y,k,rot):
        s.circle(1,2,18,'#ffffff'); s.path('M-13 14a18 18 0 0 0 29 1',stroke='#d9d3ee',sw=5)
        for v in (-12,-4,4,12): s.rect(-16,v-4.4,22,8.8,'#ffffff',r=4.4)
        for v in (-8,0,8): s.line(-13,v,1,v,'#cfc6ea',2.4)
LX,LY=62,694                             # the lantern ring
s.circle(LX+6,LY+70,330,fadeR('#ff8f5e',.80,.42,.42)); s.circle(LX,LY+80,150,fadeR('#ffe08a',.85,.5,.5))
hall(103,626,1.05)
s.ellipse(CX+6,CY+.80*CS+9,106,14,'#341a86',opacity=.75)
HX_,HY_=CX+80,CY-134                     # Chip's rope hand
s.arm(CX+.45*CS,CY+.09*CS,CX+.80*CS,CY-.14*CS,HX_,HY_,CS,TEAL)
s.chip(CX,CY,CS,pose='run',mood='joy',flip=True,arms=False,color=TEAL,shoes=PINK,shadow=False,look=(-4,-4))
with s.at(CX,CY,Kc):                     # the nightcap
    s.path('M-88 -100C-84 -140 -40 -164 10 -164C62 -160 98 -140 100 -100Z',PINK)
    taper([(0,-96),(0,-130),(20,-166),(62,-180),(100,-162),(122,-126),(130,-92)],[178,166,120,80,54,36,20],(PINK,CRM),36)
    s.path('M-76 -130C-72 -154 -54 -172 -32 -180',stroke='#ffb3c6',sw=6)
    for t_ in range(0,360,40): s.circle(131+14*cos(rad(t_)),-78+14*sin(rad(t_)),8,'#ffffff' if 100<t_<330 else '#e3d3e0')
    s.circle(131,-78,15,'#ffffff')
    s.rect(-104,-118,208,36,CRM,r=16); s.path('M52 -118H88a16 16 0 0 1 16 16V-98a16 16 0 0 1 -16 16H34C52 -92 58 -106 52 -118Z','#e3d3d8'); [s.line(x,-110,x,-90,'#dcc6c8',4) for x in range(-86,96,16)]
hx,hy=onto(0,-220,-371)
s.path(f'M{f1(hx)} {f1(hy)}C{f1(hx-16)} {f1(hy+70)} {f1(HX_-8)} {f1(HY_-80)} {f1(HX_)} {f1(HY_)}C{f1(HX_+5)} {f1(HY_+24)} {f1(HX_+20)} {f1(HY_+30)} {f1(HX_+14)} {f1(HY_+52)}',stroke=ROPE,sw=7)
fist(HX_,HY_,Kc*1.05,6)
s.arm(CX-.45*CS,CY+.09*CS,CX-.80*CS,CY+.04*CS,LX+4,LY+2,CS,TEAL)
with s.at(LX,LY,1.2):                    # a brass lantern
    s.path('M-15 30C-24 -8 24 -8 15 30',stroke='#7a2f3a',sw=5); s.path('M-20 44H20L27 98H-27Z','#fff0a6'); s.path('M0 58C14 72 12 90 0 92C-12 90 -14 72 0 58Z','#ff9b2e'); s.path('M0 70C7 78 6 89 0 90C-6 89 -7 78 0 70Z','#ffffff')
    s.path('M-20 44L-27 98M20 44L27 98',stroke='#c9822a',sw=5); s.path('M-31 46L-13 26H13L31 46Z','#f0a83a'); s.path('M4 26H13L31 46H10Z','#c9762a'); s.rect(-33,96,66,13,'#f0a83a',r=5); s.path('M6 96H28a5 5 0 0 1 5 5v3a5 5 0 0 1 -5 5H0Z','#c9762a')
fist(LX+1,LY+1,Kc*1.05,-84)

# ================================================================== the water footprint
TRAIL=[(300,946),(560,950),(860,954),(1140,960),(1400,966),(1660,966)]
SOLE='M-52 4C-55 -11 -38 -19 -18 -17C-5 -15 7 -14 9 -6C10 2 9 8 5 13C-8 18 -22 20 -34 18C-45 16 -51 11 -52 4Z'; HEEL='M18 -10C32 -14 48 -11 49 -1C50 9 37 16 20 13C17 6 17 -3 18 -10Z'
def foot(x,y,k=1,up=False):
    """a shoe print full of water, toe to the left"""
    with s.at(x,y,k):
        s.raw(f'<g transform="scale(1 {-1 if up else 1})">'); v=-1 if up else 1
        s.raw(f'<g transform="translate(0 {-4*v})">'); s.path(SOLE,darken(SHADE,.4)); s.path(HEEL,darken(SHADE,.4)); s.raw('</g>'); s.path(SOLE,WATER); s.path(HEEL,WATER)
        with inside(SOLE): s.path('M-40 -20Q-34 0 -40 24M-26 -20Q-20 0 -26 24M-12 -20Q-6 0 -12 24',stroke=WATERD,sw=5)
        s.raw('</g>')
x=324; n=0
while x<1640: foot(x,lerp(TRAIL,x)+(-17 if n%2 else 17),.92,up=n%2==0); x+=80; n+=1

# ================================================================== a desert fox stops for a drink
def fennec(x,y,k):
    F,FD,FL,EAR,DK='#ffcf96','#e39b63','#fff1da','#ff9b8f','#5a2b2a'
    with s.at(x,y,k):
        s.ellipse(10,2,104,11,darken(SHADE,.2))
        tail='M58 -46C92 -30 126 -52 142 -84C152 -106 148 -126 136 -136C130 -112 112 -100 92 -94C68 -88 54 -72 54 -56Z'; s.path(tail,F)
        with inside(tail): s.path('M150 -150H100L118 -102L156 -86Z',DK); s.path('M58 -40C100 -30 140 -60 150 -96L160 -40L100 -10Z',FD)
        limb([(-2,-30,17),(-6,-14,12),(-10,-3,13)],FD); s.rect(-24,-9,22,9,FD,r=4)
        body='M-36 -42C-22 -64 18 -86 50 -80C84 -72 88 -32 74 -12C40 -4 0 -8 -22 -16C-38 -24 -42 -34 -36 -42Z'; s.path(body,F)
        with inside(body): s.path('M-40 -20C0 -14 30 -26 44 -50C54 -66 80 -70 92 -60V10H-44Z',FD,opacity=.75)
        s.path('M28 -10C24 -40 44 -56 64 -48C82 -40 84 -14 72 -4H30Z',F); s.path('M40 -40C50 -50 66 -46 72 -34',stroke=FL,sw=4); s.rect(18,-13,52,13,F,r=6)
        limb([(-20,-30,19),(-25,-14,13),(-28,-3,14)],F); s.rect(-44,-10,25,10,F,r=5)
        s.path('M-78 -44C-96 -76 -96 -106 -88 -124C-70 -112 -56 -90 -54 -58Z',FD); s.path('M-76 -52C-88 -76 -88 -96 -84 -108C-72 -98 -64 -82 -62 -60Z',darken(EAR,.15))
        head='M-34 -56C-22 -40 -28 -20 -46 -14C-62 -9 -78 -2 -92 5C-99 6 -102 -1 -98 -6C-90 -18 -88 -38 -76 -50C-62 -63 -44 -66 -34 -56Z'; s.path(head,F)
        with inside(head): s.path('M-110 -2C-84 -16 -66 -20 -50 -36C-42 -44 -36 -50 -30 -40V20H-110Z',FL)
        s.path('M-64 -52C-72 -92 -56 -126 -36 -138C-22 -112 -18 -78 -32 -48Z',F); s.path('M-56 -56C-62 -88 -52 -112 -38 -122C-30 -102 -28 -78 -38 -54Z',EAR)
        s.circle(-98,-2,5.5,DK); s.path('M-76 -29Q-68 -22 -60 -30',stroke=DK,sw=4.5); s.ellipse(-56,-20,6,4,EAR,opacity=.7); s.path('M-96 5C-100 14 -106 16 -110 13C-108 8 -104 5 -98 4Z','#ff5c8a')
fennec(992,908,1.12)
for x,y,r in ((850,898,5),(832,908,3.8),(866,888,3.4)): drop(x,y,r)

# the sign that names it
def sign(x,y,w,h,text,size,rot=0):
    with s.at(x,y,1,rot):
        for v in (-.34,.34): s.ellipse(v*w+4,h*1.02,30,6,darken(SHADE,.25)); s.rect(v*w-11,h*.3,22,h*.72,'#8a4a34',r=4); s.rect(v*w+3,h*.3,8,h*.72,'#6a3230',r=3)
        s.rect(-w/2+6,-h/2+9,w,h,'#1d0f52',r=12,opacity=.55); s.rect(-w/2,-h/2,w,h,'#f4bd7c',r=12); s.path(f'M{-w/2} {h*.22}Q0 {h*.40} {w/2} {h*.12}V{h/2-12}a12 12 0 0 1 -12 12H{-w/2+12}a12 12 0 0 1 -12 -12Z','#dc9357')
        s.path(f'M{-w/2+14} {-h/2+7}H{w/2-14}',stroke='#ffdca8',sw=5)
        for v in (-1,1): s.circle(v*(w/2-20),0,6,'#8a4a34')
        s.label(0,1,text,size=size,color=INK,weight=800)
sign(1362,836,398,80,'Water footprint',44,-1.5)

# ================================================================== words
def pill(x,y,t,fill,col,size=40,icon=None):
    w=text_w(t,size,700)+56+(size*1.25 if icon else 0); h=size*1.72; s.rect(x-w/2+4,y-h/2+8,w,h,'#12082f',r=h/2,opacity=.45); s.rect(x-w/2,y-h/2,w,h,fill,r=h/2); s.label(x+(size*.62 if icon else 0),y,t,size=size,color=col)
    if icon=='snow': snow(x-w/2+size*1.05,y,size*.52,'#ffffff',6)
    if icon=='bolt': bolt(x-w/2+size*1.0,y,size*1.15,GOLD)
s.label(MX,150,'Cool night,',size=56,color=INK,weight=800); s.label(MX,214,'less water',size=56,color=INK,weight=800)
pill(330,262,'1 jar: cooling',ORG,INK,icon='snow')
pill(1350,262,'7 jars: electricity','#1160bf','#ffffff',icon='bolt')
s.save('/home/user/sky-book/art/rit-li-1.svg')
