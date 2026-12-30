import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A zoo square seen from above. Three giant sand trays on wheels: two with tracks of the same animal, one with other tracks.
# Chip looks only at the tracks, pushes the matching two together and kicks the odd one away.
KEY='rit-wright-2'
s=Scene(KEY,'papaya',title='Same tracks together, other tracks away',
  desc='A sunny zoo square seen from above. Chip stands between giant sand trays on wheels, pushes a tray with round elephant tracks up against a matching one and kicks a tray with webbed bird tracks away. An elephant, a giraffe and a flamingo look over a hedge. In front, eyes look out of a crate marked New arrival, next to five small trays with paw tracks.')
c=s.c; INK=c.ink; R=random.Random(8)
VIO,TEA,YEL,COR='#7d4be0','#0fa3b1','#ffd000','#ff5b3a'; CRIM='#d42a55'
sin,cos,rad=math.sin,math.cos,math.radians
def glow(col,o,mid=.5,m=.5):
    i=s._id('r'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o*m:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def inside(d,*draw):
    s.raw(f'<g clip-path="{s.clip(chr(60)+"path d="+chr(34)+d+chr(34)+"/>")}">'); [f() for f in draw]; s.raw('</g>')

# ================================================================== camera: a wide view from above, one unit is one pixel at y=800
CX,YH,F,HC=800,-1000,2350,1800
def P(X,Z,h=0): k=F/Z; return CX+X*k, YH+(HC-h)*k
def K(y): return (y-YH)/HC
def U(x,y): k=K(y); return (x-CX)/k, F/k                    # picture point on the ground -> ground units
def fmt(p): return f'{f1(p[0])} {f1(p[1])}'

# ================================================================== sky, hedge, ground
HY=318                                                       # foot of the hedge
s.rect(-2,-2,1604,HY+10,s.grad('#ff9f45','#ffd16b','#fff0b4'))
with s.at(1190,128,1,5): s.rays(0,0,'#fff6cf',n=26,r=1700,opacity=.40)
s.rect(-2,HY,1604,1004-HY,s.grad('#ffa066','#ff8652','#ff7a4d'))
G=250
def gquad(a,b,c_,d,fill,op=None): s.poly([P(*a),P(*b),P(*c_),P(*d)],fill,opacity=op)
Z0,Z1=F/K(1010),F/K(HY)
for i in range(-6,7):                                       # paving: a square grid, like the grid on a map
    X=i*G+60; gquad((X-5,Z0),(X+5,Z0),(X+5,Z1),(X-5,Z1),'#ffb184')
j=0; Z=math.ceil(Z0/G)*G
while Z<Z1: gquad((-3000,Z-6),(3000,Z-6),(3000,Z+6),(-3000,Z+6),'#ffb184'); Z+=G

def compass(x,y,r):
    X,Z=U(x,y); q=lambda a,m: P(X+r*m*sin(rad(a)),Z+r*m*cos(rad(a)))
    s.poly([q(a,1.16) for a in range(0,360,4)],'#ffd3a3'); s.poly([q(a,1.06) for a in range(0,360,4)],'#ff8a58'); s.poly([q(a,.98) for a in range(0,360,4)],'#ffb98a')
    for a,m in ((45,.72),(135,.72),(225,.72),(315,.72),(0,1),(90,1),(180,1),(270,1)):
        s.poly([q(0,0),q(a,m),q(a-45,.27)],'#fff0d0' if m==1 else '#ff9d6e'); s.poly([q(0,0),q(a,m),q(a+45,.27)],'#d8503f' if m==1 else '#e8714f')
compass(1552,894,86)
# ================================================================== trays
class Tray:
    """a sand box on wheels. x,y: where its middle stands on the canvas ground, w,d: size in ground units, rot: turn in degrees"""
    def __init__(t,x,y,w,d,rot,col,h0=34,h1=104,rim=30,lip=22):
        t.X,t.Z=U(x,y); t.w,t.d,t.a,t.col,t.h0,t.h1,t.rim,t.lip=w,d,rad(rot),col,h0,h1,rim,lip
    def g(t,a,b): return t.X+a*cos(t.a)-b*sin(t.a), t.Z+a*sin(t.a)+b*cos(t.a)
    def p(t,a,b,h=None): X,Z=t.g(a,b); return P(X,Z,t.h1 if h is None else h)
    def ring(t,m,h=None): w,d=t.w/2-m,t.d/2-m; return [t.p(a,b,h) for a,b in ((-w,-d),(w,-d),(w,d),(-w,d))]
    def shadow(t,dx=46,dz=-26,op=.34):
        w,d=t.w/2,t.d/2; q=[]
        for a,b in ((-w,-d),(w,-d),(w,d),(-w,d)): X,Z=t.g(a,b); q.append(P(X+dx,Z+dz))
        s.poly(q,'#7a1f38',opacity=op)
    def draw(t,wheels=True):
        w,d=t.w/2,t.d/2; C=[(-w,-d),(w,-d),(w,d),(-w,d)]; col=t.col
        for i in range(4):
            a,b=C[i],C[(i+1)%4]; q=[t.p(*a),t.p(*b),t.p(*b,t.h0),t.p(*a,t.h0)]
            ar=sum(q[k][0]*q[(k+1)%4][1]-q[(k+1)%4][0]*q[k][1] for k in range(4))
            if ar<=0: continue                               # side turned away from us
            nx=q[1][0]-q[0][0]; sh=darken(col,.22 if i==0 else (.42 if i==1 else .30))
            if wheels:
                L=math.hypot(b[0]-a[0],b[1]-a[1]); n=3 if L>500 else 2
                for u in ([.14,.5,.86] if n==3 else [.2,.8]):
                    x,y=t.p(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,t.h0*.72); X,Z=t.g(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u); k=F/Z; r=t.h0*.95*k; rx=r*max(.35,min(1,abs(nx)/(L*k)))
                    s.ellipse(x,y,rx,r,'#2a1236'); s.ellipse(x,y,rx*.5,r*.5,YEL)
            if abs(nx)<16: continue                          # seen edge on
            s.poly(q,sh); m0,m1=.22,.40
            band=[tuple(q[0][k]+(q[3][k]-q[0][k])*m0 for k in (0,1)),tuple(q[1][k]+(q[2][k]-q[1][k])*m0 for k in (0,1)),tuple(q[1][k]+(q[2][k]-q[1][k])*m1 for k in (0,1)),tuple(q[0][k]+(q[3][k]-q[0][k])*m1 for k in (0,1))]
            s.poly(band,lighten(sh,.16))
        s.poly(t.ring(0),lighten(col,.10)); s.path('M'+fmt(t.p(-w,-d))+'L'+fmt(t.p(-w,d))+'L'+fmt(t.p(w,d)),stroke=lighten(col,.45),sw=5)
        inner=t.ring(t.rim); s.poly(inner,'#ffdf8c')
        w,d=w-t.rim,d-t.rim                                  # the rim throws a shadow on the sand
        e=t.lip; s.poly([t.p(-w,-d),t.p(-w,d),t.p(w,d),t.p(w,d-e),t.p(-w+e,d-e),t.p(-w+e,-d)],'#e9b75c')
    def shape(t,cmds,a,b,size,turn,fill,dx=0,dy=0,op=None):
        """a flat drawing pressed into the sand. cmds: [(letter, points...)], unit = one print, forward = +y"""
        q=rad(turn); o=''
        for L,*pts in cmds:
            o+=L+' '.join(fmt((lambda z:(z[0]+dx,z[1]+dy))(t.p(a+size*(x*cos(q)-y*sin(q)),b+size*(x*sin(q)+y*cos(q))))) for x,y in pts)
        s.path(o,fill,opacity=op)
def blob(pts):
    """smooth closed shape through points -> cmds"""
    n=len(pts); o=[('M',pts[0])]
    for i in range(n):
        p0,p1,p2,p3=pts[i-1],pts[i],pts[(i+1)%n],pts[(i+2)%n]
        o.append(('C',(p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6),(p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6),p2))
    return o+[('Z',)]
def oval(cx,cy,rx,ry,rot=0,n=10): q=rad(rot); return blob([(cx+rx*cos(2*math.pi*i/n)*cos(q)-ry*sin(2*math.pi*i/n)*sin(q),cy+rx*cos(2*math.pi*i/n)*sin(q)+ry*sin(2*math.pi*i/n)*cos(q)) for i in range(n)])
LIT,DARK,MID,DEEP='#fffbe0','#a35c22','#ebb962','#cf9442'
def press(t,cmds,a,b,size,turn,k=1.0,mid=MID):
    """a dent in the sand: dark wall on the upper left, light rim on the lower right"""
    t.shape(cmds,a,b,size,turn,LIT,3.4*k,4.2*k); t.shape(cmds,a,b,size,turn,DARK); t.shape(cmds,a,b,size*.93,turn,mid,3.2*k,4.3*k)
ELE=oval(0,-.06,.46,.56,0,14)
NAILS=[oval(.52*cos(rad(g)),-.06+.695*sin(rad(g)),.115,.072,g-90) for g in (46,74,106,134)]
def elephant(t,a,b,size,turn,k=1):
    press(t,ELE,a,b,size,turn,k)
    for n in NAILS: press(t,n,a,b,size,turn,k*.6,DEEP)
    for q in (((-.30,.06),(-.12,.00),(-.02,-.14)),((-.12,.00),(-.16,-.22)),((.30,-.02),(.12,-.10),(.16,-.34)),((.12,-.10),(.04,.16),(.10,.30))):   # fine cracks of the sole
        A=[t.p(a+size*(x*cos(rad(turn))-y*sin(rad(turn))),b+size*(x*sin(rad(turn))+y*cos(rad(turn)))) for x,y in q]; s.path('M'+'L'.join(fmt(z) for z in A),stroke=DEEP,sw=2.8*k)
def ray(x1,y1,w):                                             # one slim toe from the heel to x1,y1 with a claw
    L=math.hypot(x1,y1+.42); ux,uy=x1/L,(y1+.42)/L; nx,ny=-uy,ux; q=lambda u,o:(ux*L*u+nx*o,-.42+uy*L*u+ny*o)
    return blob([q(0,-w),q(.35,-w*.8),q(.72,-w*1.05),q(.90,-w*.8),q(1.08,0),q(.90,w*.8),q(.72,w*1.05),q(.35,w*.8),q(0,w),q(-.07,0)])
TIPS=[(-.62,.34),(0,.66),(.62,.34)]
TOES=[ray(x,y,.062) for x,y in (TIPS[0],TIPS[2],TIPS[1])]+[blob([(-.045,-.50),(.045,-.50),(.035,-.68),(0,-.76),(-.035,-.68)])]
WEB=[('M',(0,-.46)),('L',(-.56,.30)),('Q',(-.26,.22),(0,.58)),('Q',(.26,.22),(.56,.30)),('Z',)]
def bird(t,a,b,size,turn,k=1):
    t.shape(WEB,a,b,size,turn,LIT,2.6*k,3.2*k); t.shape(WEB,a,b,size,turn,'#e6b058')
    for q in TOES: press(t,q,a,b,size,turn,k*.55,'#c98a3a')
PAD=blob([(0,.05),(.20,-.02),(.32,-.22),(.22,-.42),(0,-.36),(-.22,-.42),(-.32,-.22),(-.20,-.02)])
PAW=[oval(x,y,.105,.15,r) for x,y,r in ((-.36,.12,24),(-.14,.34,8),(.14,.34,-8),(.36,.12,-24))]
def paw(t,a,b,size,turn,k=1):
    press(t,PAD,a,b,size,turn,k*.6,'#d6963f')
    for q in PAW: press(t,q,a,b,size,turn,k*.45,'#d6963f')


# ================================================================== the animals behind the hedge (Chip never looks at them)
def elephant_head(x,y,k):
    E1,E2,E3='#8f8ad6','#6f67bd','#b3aeea'
    with s.at(x,y,k):
        s.path('M-52 -92C-130 -140 -178 -96 -172 -20C-168 30 -130 62 -96 70L-40 40Z',E2); s.path('M-64 -82C-126 -116 -156 -78 -152 -18C-148 22 -124 46 -98 52L-50 28Z','#f7a8b8')
        s.path('M52 -92C130 -140 178 -96 172 -20C168 30 130 62 96 70L40 40Z',E2); s.path('M64 -82C126 -116 156 -78 152 -18C148 22 124 46 98 52L50 28Z','#e58aa2')
        s.path('M-78 90C-96 -10 -78 -118 0 -120S96 -10 78 90Z',E1); s.path('M34 -110C84 -80 94 -10 78 90H36C62 20 62 -56 34 -110Z',E2); s.path('M-60 -58Q-46 -94 -16 -102',stroke=E3,sw=9)
        for sx in (-1,1): s.ellipse(sx*42,-20,10,13,NIGHT); s.circle(sx*42-3,-25,3.6,'#ffffff'); s.path(f'M{sx*30} -44q{sx*12} -8 {sx*24} 2',stroke=E2 if sx<0 else '#564fa3',sw=6)
        # trunk up in the air
        d='M-6 18C-14 70 40 86 66 40C88 0 74 -60 92 -112C100 -138 122 -150 146 -142'
        s.path(d,stroke=E2,sw=52); s.path(d,stroke=E1,sw=43)
        s.path('M-16 26C-20 78 32 92 62 58',stroke=E3,sw=6,opacity=.8)
        for (a,b,c_,e) in ((60,8,94,18),(66,-24,100,-18),(66,-56,100,-52),(74,-86,106,-78),(88,-112,114,-98)): s.path(f'M{a} {b}Q{(a+c_)/2} {(b+e)/2+6} {c_} {e}',stroke=E2,sw=4)
        s.ellipse(150,-143,12,21,'#5a53a8')
def spray(x,y):
    for dx,dy,r in ((24,-12,8),(48,-24,11),(80,-26,9),(112,-20,12),(142,-2,10),(166,24,11),(184,56,9),(58,2,7),(92,4,9),(122,20,8),(146,46,8),(70,-42,6),(128,-44,7),(172,-8,7),(196,30,6)): s.path(f'M{x+dx} {f1(y+dy-r*1.5)}C{f1(x+dx+r*.4)} {f1(y+dy-r*.8)} {x+dx+r} {f1(y+dy-r*.2)} {x+dx+r} {f1(y+dy+r*.2)}A{r} {r} 0 0 1 {x+dx-r} {f1(y+dy+r*.2)}C{x+dx-r} {f1(y+dy-r*.2)} {f1(x+dx-r*.4)} {f1(y+dy-r*.8)} {x+dx} {f1(y+dy-r*1.5)}Z','#1fa6dc'); s.circle(x+dx-r*.3,y+dy,r*.28,'#ffffff')
def giraffe(x,y,k):
    """x,y: where the neck meets the hedge; the head looks down to the left"""
    Y1,Y2,BR='#ffc640','#e79a1e','#b4521f'
    with s.at(x,y,k):
        neck='M-52 60C-46 -30 -40 -110 -34 -176L30 -190C34 -110 46 -30 62 60Z'
        s.path('M26 -196C52 -186 52 -110 62 -40C68 0 74 30 80 60H50Z',BR)                       # mane
        s.path(neck,Y1)
        def spots():
            s.path('M6 -190C14 -110 24 -30 36 60H70V-190Z',Y2)
            for q in ('M-44 40l34 -10l10 30l-20 24h-30Z','M4 22l30 -12l22 20l-4 34h-40Z','M-42 -14l26 -10l18 18l-14 26l-32 4Z','M12 -32l26 -6l12 22l-14 24l-24 -8Z','M-38 -66l24 -6l12 20l-14 22l-24 -4Z','M8 -84l22 -8l12 20l-10 24l-22 -8Z','M-34 -114l18 -6l14 14l-10 22l-22 0Z','M4 -132l20 -8l10 18l-8 22l-18 -6Z','M-32 -154l14 -8l12 12l-8 18l-18 0Z'): s.path(q,BR,BR,6)
        inside(neck,spots)
        s.path('M14 -262C11 -284 16 -294 20 -300M-22 -258C-28 -278 -28 -290 -26 -298',stroke=Y2,sw=11); s.circle(21,-303,11,'#6b2a16'); s.circle(-26,-301,11,'#6b2a16')
        s.path('M36 -244C64 -268 88 -262 96 -250C86 -228 60 -218 40 -222Z',Y2); s.path('M46 -240C64 -254 78 -254 86 -248C76 -236 60 -230 46 -230Z','#f7a8b8')
        head='M-40 -252C-20 -276 34 -272 44 -238C50 -212 40 -184 16 -176C-6 -168 -20 -150 -42 -128C-60 -110 -96 -112 -104 -136C-110 -156 -92 -176 -76 -190C-58 -206 -58 -232 -40 -252Z'
        s.path(head,Y1); inside(head,lambda:(s.path('M44 -238C50 -212 40 -184 16 -176C-6 -168 -20 -150 -42 -128C-56 -114 -80 -112 -92 -118C-50 -128 -30 -190 10 -196C32 -200 36 -230 30 -262Z',Y2),s.path('M-112 -160C-90 -168 -56 -142 -40 -118L-60 -90L-120 -100Z','#ffe2a0')))
        s.ellipse(-84,-146,5,7,'#8a4a1c'); s.ellipse(-66,-134,5,6,'#8a4a1c'); s.path('M-92 -122Q-70 -112 -50 -126',stroke='#8a4a1c',sw=5)
        s.ellipse(-20,-222,13,16,NIGHT); s.circle(-24,-228,5,'#ffffff'); s.path('M-33 -226l-11 -3M-31 -234l-10 -8M-25 -240l-6 -11',stroke=NIGHT,sw=4.5); s.ellipse(14,-206,11,7,'#ff8f6a',opacity=.7)
def flamingo(x,y,k):
    P1,P2='#ff6fa5','#d9437f'
    with s.at(x,y,k):
        d='M34 70C70 10 58 -44 16 -58C-26 -72 -34 -128 -4 -152'
        s.path(d,stroke=P2,sw=38); s.path(d,stroke=P1,sw=30); s.path('M28 40C50 4 38 -30 8 -42C-26 -56 -42 -96 -28 -128',stroke='#ff9fc6',sw=6)
        s.path('M-34 -146C-38 -178 -8 -194 14 -184C36 -174 36 -142 16 -132C0 -124 -14 -128 -20 -132L-38 -118Z',P1); s.path('M14 -184C36 -174 36 -142 16 -132C4 -126 -6 -127 -14 -130C10 -138 20 -160 14 -184Z',P2)
        s.path('M-28 -158C-54 -156 -72 -140 -70 -112C-70 -104 -64 -98 -58 -100C-52 -118 -38 -126 -20 -130Z','#fff1d8'); s.path('M-70 -118C-72 -104 -66 -92 -58 -88C-52 -96 -50 -108 -46 -116Z',NIGHT); s.path('M-24 -136Q-46 -130 -56 -106',stroke='#c9a98c',sw=4)
        s.circle(-8,-160,9,'#ffffff'); s.circle(-10,-159,5.5,NIGHT)
s.circle(1190,128,120,glow('#ffffff',.8)); s.circle(1190,128,62,'#fff8d6')
for x,y,w in ((690,150,190),(1040,74,170),(70,84,200),(1580,118,190)): s.cloud(x,y,w,'#fff6df',shade=False)
HT=198                                                       # top of the hedge
elephant_head(326,190,.92); spray(476,62)
inside(f'M600 -10H1200V{HY-20}H600Z',lambda:giraffe(900,276,.86))
flamingo(1430,200,.98)

# ------------------------------------------------------------------ hedge
H1,H2,H3='#0d5a4a','#137560','#1f967a'
def hedge():
    d=f'M-10 {HY+6}V{HT+10}'; x=-10; rr=random.Random(3)
    while x<1610: w=rr.randint(58,92); d+=f'q{w/2:.0f} {-rr.randint(22,40)} {w} 0'; x+=w
    return d+f'V{HY+6}Z'
hd=hedge(); s.path(hd,H1)
def leaves():
    s.rect(-10,HY-34,1620,44,'#08443a')
    rr=random.Random(5)
    for j in range(7):
        for i in range(48):
            x,y=i*35+(17 if j%2 else 0)+rr.uniform(-5,5)-10,HT-18+j*21+rr.uniform(-4,4)
            q=[H3,H2,H2,H1][min(3,int(j/1.9+rr.random()*.9))]
            s.path(f'M{f1(x)} {f1(y)}q12 -16 24 0q-12 13 -24 0Z',q)
    used=[]
    for _ in range(60):
        x,y=rr.uniform(10,1590),rr.uniform(HT-2,HY-34); q=rr.choice(['#ff8fb0','#ffd000','#ffffff'])
        if 170<x<760 or 1110<x or y<HT+16 or any(math.hypot(x-a,y-b)<34 for a,b in used): continue      # and none cut by the top of the hedge
        used.append((x,y))
        for a in range(5): s.circle(x+6.5*cos(rad(a*72)),y+6.5*sin(rad(a*72)),4.6,q)
        s.circle(x,y,3.6,'#ff7a2e')
inside(hd,leaves)
s.rect(-2,HY-4,1604,11,'#b8503a'); s.rect(-2,HY-8,1604,6,'#ffd9a8')

# ================================================================== the three giant trays
GRN='#12785c'
A=Tray(222,604,516,480,-4,VIO); B=Tray(690,614,500,480,4,VIO); C=Tray(1478,600,524,480,-10,CRIM)
for t in (A,B,C): t.shadow()
for x0,y0,x1,y1 in ((1140,712,1300,738),(1170,742,1290,760),(1150,560,1240,574),(960,742,1010,738),(950,716,985,713)): s.line(x0,y0,x1,y1,'#ffd9b0',9)
for t in (A,B,C):
    t.draw(); f=lambda u,v,t=t: t.p(-t.w/2+t.w*u,-t.d/2,t.h0+(t.h1-t.h0)*v)
    for u0,u1 in ((0,.055),(.945,1)): s.poly([f(u0,0),f(u1,0),f(u1,1),f(u0,1)],'#ffb81c' if u0==0 else '#e0930f'); s.circle(*f((u0+u1)/2,.74),4,'#a85f08'); s.circle(*f((u0+u1)/2,.26),4,'#a85f08')
    (x0,y0),(x1,y1)=f(.41,.46),f(.59,.46); s.path(f'M{f1(x0)} {f1(y0)}v14Q{f1((x0+x1)/2)} {f1((y0+y1)/2+34)} {f1(x1)} {f1(y1+14)}v-14',stroke='#8a4f08',sw=10); s.path(f'M{f1(x0)} {f1(y0-2)}v14Q{f1((x0+x1)/2)} {f1((y0+y1)/2+32)} {f1(x1)} {f1(y1+12)}v-14',stroke='#ffc22e',sw=7)
    for x,y in ((x0,y0),(x1,y1)): s.circle(x,y,10,'#8a4f08'); s.circle(x-1,y-2,8.5,'#ffc22e')
def walk(t,draw,path,n,off,size,k=1,start=0):
    """prints left and right of a line (a0,b0)-(a1,b1), bent by bow"""
    (a0,b0),(a1,b1),bow=path
    for i in range(n):
        u=i/(n-1); ax,bx=a0+(a1-a0)*u,b0+(b1-b0)*u; L=math.hypot(a1-a0,b1-b0); nx,ny=-(b1-b0)/L,(a1-a0)/L; q=bow*4*u*(1-u); sd=1 if (i+start)%2==0 else -1
        dq=bow*4*(1-2*u)/L; tx,ty=(a1-a0)/L+nx*dq,(b1-b0)/L+ny*dq; ang=math.degrees(math.atan2(-tx,ty))
        draw(t,ax+nx*(q+sd*off),bx+ny*(q+sd*off),size,ang,k)
walk(A,elephant,((78,-134),(-40,138),-20),5,66,98)
walk(B,elephant,((-44,-126),(42,140),26),5,66,98,start=1)
walk(C,bird,((-106,-146),(-60,130),-16),5,64,92)

# ================================================================== Chip between the trays: hands on one, foot on the other
QX,QY,CS,CR=1078,520,214,-13; CC='#19bfd3'; CD=darken(CC,.13); ck=CS/200
def loc(x,y): a=rad(CR); return QX+ck*(x*cos(a)-y*sin(a)),QY+ck*(x*sin(a)+y*cos(a))
def limb(p,b_,e,w=17): s.path(f'M{f1(p[0])} {f1(p[1])}Q{f1(b_[0])} {f1(b_[1])} {f1(e[0])} {f1(e[1])}',stroke=CD,sw=w*ck)
def shoe(x,y,rot,flip=False,col='#ffd000'):
    with s.at(x,y,ck*1.12,rot,flip): s.path('M-20 12a24 22 0 0 1 48 0Z',col); s.path('M8 -7a24 22 0 0 1 20 19H10Z',darken(col,.18)); s.rect(-22,9,52,8,darken(col,.42),r=4)
def fist(x,y,rot=0,flip=False):
    with s.at(x,y,ck*1.1,rot,flip):
        s.path('M-17 -4C-17 -16 -8 -19 2 -18C13 -18 19 -10 18 1C18 12 10 18 -1 18C-12 18 -18 9 -17 -4Z','#ffffff'); s.path('M18 1C18 12 10 18 -1 18C-7 18 -12 15 -14 11C-4 14 10 10 14 -8C17 -5 18 -2 18 1Z','#d9d3ee'); s.path('M-15 -5H2M-16 3H1M-13 11H0',stroke='#b9aedd',sw=2.6); s.path('M4 -17C12 -12 10 -4 3 -3',stroke='#b9aedd',sw=2.6)
FS=(1066,770)                                                 # standing foot
s.ellipse(FS[0]+30,FS[1]+12,120,17,'#7a1f38',opacity=.34)
FK=C.p(-C.w/2,-150,70); FK=(FK[0]-14,FK[1])                   # kicking foot on the crimson tray
limb(loc(-26,92),(1062,680),(FS[0]-4,FS[1]-14)); shoe(FS[0]-8,FS[1]-12,0,True)
limb(loc(36,90),(1172,690),FK); shoe(FK[0]+2,FK[1]-2,-68)
HA,HB=B.p(B.w/2-8,-96),B.p(B.w/2-8,30)
limb(loc(-80,-6),(HB[0]+52,HB[1]-34),HB); limb(loc(-80,40),(HA[0]+56,HA[1]+38),HA)
n0=len(s.out); s.chip(QX,QY,CS,arms=False,color=CC,mood='happy',look=(-7,5),rotate=CR,shadow=False)
body=s.out[n0:]; del s.out[n0:]                              # own legs, own mouth
s.out+= [body[0]]+[e for e in body[7:] if 'M-18 18q18 20 36 0' not in e]
with s.at(QX,QY,ck,CR):
    s.path('M-37 -41q12 -3 22 5M38 -46q-13 -2 -22 7',stroke=NIGHT,sw=6)
    s.path('M-24 20Q-4 38 20 18',stroke=NIGHT,sw=6); s.path('M4 27C2 40 8 47 15 45C22 43 22 34 18 21Z','#ff7f9c'); s.path('M11 29l2 8',stroke='#d9527a',sw=3)
    s.path('M88 -84C120 -102 134 -124 128 -144C114 -128 100 -110 84 -94ZM92 -76C122 -80 146 -94 150 -110C130 -106 106 -100 88 -90Z','#c41f45'); s.path('M-84 -92Q0 -114 84 -92Q95 -84 99 -62Q0 -88 -99 -62Q-95 -84 -84 -92Z','#ff3d5a'); s.path('M36 -104Q62 -100 84 -92Q95 -84 99 -62Q70 -72 40 -76Z','#c41f45'); s.path('M-78 -84Q-40 -96 -4 -97',stroke='#ff8a98',sw=5)
def drop(x,y,z,rot):
    with s.at(x,y,z,rot): s.path('M0 -16C5 -6 10 0 10 7A10 10 0 0 1 -10 7C-10 0 -5 -6 0 -16Z','#ffffff'); s.path('M4 -8C7 -2 10 2 10 7A10 10 0 0 1 0 17C6 12 7 2 4 -8Z','#bfe9f7')
fist(*HB,-20,True); fist(*HA,-10,True)
for q in ((*loc(-70,-136),1,-30),(*loc(-20,-150),1.2,-10),(*loc(38,-142),.9,14)): drop(*q)

for px,py,pk in ((1250,768,1),(966,772,.78)):                     # dust puffs
    B0=((-26,4,13),(-8,-8,18),(14,-4,16),(30,5,11),(4,6,14))
    for a,b,r in B0: s.circle(px+a*pk,py+(b+4)*pk,r*pk,'#e8b48c')
    for a,b,r in B0: s.circle(px+a*pk,py+b*pk,r*pk,'#ffe6c8')
    for a,b,r in ((-11,-12,9),(11,-8,7)): s.circle(px+a*pk,py+b*pk,r*pk,'#fff8ea')
# ================================================================== the new arrival: a crate, and five small trays with its tracks
WD,WD2,WD3='#f0b26a','#cf8440','#9c5524'
def crate(x,y,w,d,rot,h):
    b=Tray(x,y,w,d,rot,WD,0,h,0); b.shadow(52,-20,.38); W,D=w/2,d/2
    fr=lambda u,v: b.p(-W+w*u,-D,h*v); sd=lambda u,v: b.p(W,-D+d*u,h*v)
    q=lambda f,u0,v0,u1,v1,col: s.poly([f(u0,v0),f(u1,v0),f(u1,v1),f(u0,v1)],col)
    q(sd,0,0,1,1,'#2a1236'); q(fr,0,0,1,1,'#2a1236')
    for i in range(5): q(sd,0,i*.2+.012,1,i*.2+.188,WD3)
    for u in (0,.84): q(sd,u,0,u+.16,1,darken(WD3,.12))
    for v0,v1 in ((0,.19),(.21,.40),(.42,.60),(.86,1)): q(fr,0,v0,1,v1,WD2); s.poly([fr(0,v1-.025),fr(1,v1-.025),fr(1,v1),fr(0,v1)],WD)
    for u in (0,.90): q(fr,u,0,u+.10,1,WD); s.poly([fr(u+.075,0),fr(u+.10,0),fr(u+.10,1),fr(u+.075,1)],WD2); [s.circle(*fr(u+.045,v),4.5,WD3) for v in (.10,.50,.93)]
    s.poly([b.p(-W,-D),b.p(W,-D),b.p(W,D),b.p(-W,D)],'#ffd08e')
    for i in range(1,4): s.line(*b.p(-W+w*i/4,-D),*b.p(-W+w*i/4,D),WD2,4)
    return fr
fr=crate(182,914,262,190,-3,212)
for u in (.35,.63):                                          # somebody looks out, curious
    x,y=fr(u,.73); s.circle(x,y,20,YEL); s.circle(x,y,20,'none',stroke='#ff9f1c',sw=4); s.ellipse(x+5,y+1,8.5,14,NIGHT); s.circle(x+1,y-6,4.5,'#ffffff')
s.tag(*fr(.5,.31),'New arrival',fill=GRN,size=36,color='#ffffff',pad=18)
for j,(x,y,r,pr) in enumerate(((440,908,6,((-22,-22,-16),(18,20,-10))),(604,918,-5,((-20,20,16),(20,-20,20))),(768,908,4,((-24,-24,-6),(22,2,-2),(-20,26,-4))),(932,918,-6,((18,-22,10),(-18,20,4))),(1096,908,5,((-20,-20,2),(20,20,-4))))):
    m=Tray(x,y,136,136,r,GRN,0,24,11,8); m.shadow(16,-10,.34); m.draw(wheels=False)
    for a_,b_,g in pr: paw(m,a_,b_,48,g,.62)
s.tag(1312,916,'5 examples',fill=GRN,size=40,color='#ffffff',pad=20)

# ================================================================== words on the calm hedge
s.tag(462,262,'Same animal',fill='#ffffff',size=42,color='#4a22a0',pad=26); s.arrow(196,262,300,262,'#ffffff',18,head=46); s.arrow(728,262,624,262,'#ffffff',18,head=46)
s.tag(1306,262,'Different animal',fill='#ffffff',size=42,color='#a8163f',pad=26); s.arrow(1500,262,1578,262,'#ffffff',18,head=46)
s.save(f'/home/user/sky-book/art/{KEY}.svg')
