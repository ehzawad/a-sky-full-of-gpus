import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import numpy as np

s=Scene('princeton-narasimhan-2','marigold',title='One green cabin out of fifty',
  desc='A giant Ferris wheel at sunset has 50 cabins. One glows green and 49 have red lamps. On a stepladder, a worried Chip holds a note that says Please fix! and turns a screwdriver on a red cabin while parts fall off it. An inspector ticks It works but crosses the box for Nothing else broke.')
c=s.c; R=random.Random(11)
INK='#3a0c2a'; CREAM='#fff6dc'; GREEN='#12b886'; REDD='#e0264b'; WINE='#8c1f4f'; DEEP='#4a1033'
NAVY='#1b2566'; BLUE='#1e74d6'; YEL='#ffc928'

# =================================================================== camera: standing on the ground, looking up. Wheel radius = 1, y = height
def camera(pos,target,f,pp):
    pos=np.array(pos,float); z=np.array(target,float)-pos; z/=np.linalg.norm(z); x=np.cross((0,1,0),z); x/=np.linalg.norm(x); y=np.cross(z,x)
    def P(*p):
        d=np.array(p,float)-pos; k=f/(d@z); return pp[0]+(d@x)*k, pp[1]-(d@y)*k, k
    P.pos=pos; return P

# =================================================================== the wheel in space
H=1.22; W_=.12; R1,R2=1.,.66; N1,N2=30,20; S0=.172
P=camera((1.12,.22,-1.5),(.5,1.05,0),868,(612,432))
def wp(r,a,z=0): return P(r*math.cos(a),H+r*math.sin(a),z)
def hoop(r,z,t,col,n=96,a0=0,a1=2*math.pi):
    A=[wp(r+t,a0+(a1-a0)*k/n,z) for k in range(n+1)]; B=[wp(r-t,a0+(a1-a0)*k/n,z) for k in range(n+1)]
    s.path('M'+'L'.join(f'{f1(q[0])} {f1(q[1])}' for q in A)+'L'+'L'.join(f'{f1(q[0])} {f1(q[1])}' for q in B[::-1])+'Z',col)
def beam(p,q,t,col):
    """a straight bar between two points in space, thinner where it is farther away"""
    x0,y0,k0=p; x1,y1,k1=q; L=math.hypot(x1-x0,y1-y0) or 1; nx,ny=-(y1-y0)/L,(x1-x0)/L; a,b=t*k0/2,t*k1/2
    s.poly([(x0+nx*a,y0+ny*a),(x1+nx*b,y1+ny*b),(x1-nx*b,y1-ny*b),(x0-nx*a,y0-ny*a)],col)
SLOT=[(r,2*math.pi*(k+.5)/n+math.pi/2) for n,r in ((N1,R1),(N2,R2)) for k in range(n)]      # 30 + 20 = 50 places
assert len(SLOT)==50

DARKS=[('#46226b','#7a48b0'),('#22357f','#4668cc'),('#5e1a4c','#a83d78'),('#2c2752','#7a74ad')]
def gondola(x,y,w,rot,e,body,roof,lit=False):
    """one cabin, 100 units wide, hanging from x,y. e = how much we look at it from below"""
    dk,lt=darken(body,.34),lighten(body,.26); rd=darken(roof,.3); q=54*e
    with s.at(x,y,round(w/100,3),rot):
        s.rect(-3.5,-2,7,18,'#ffd76a' if lit else '#c9d6ff')
        s.path(f'M-55 42A55 {q:.1f} 0 0 0 55 42Z',darken(rd,.35))                                              # underside of the roof
        s.path(f'M-45 40H45V72H-45Z','#fffbe0' if lit else '#140a2c')
        if not lit: s.path('M-45 48L-20 40H-6L-45 66Z','#33245c')
        for u in (-46,-3,40): s.rect(u,38,6,36,lt if u<0 else body)
        s.path(f'M-44 98.5A44 {44*e:.1f} 0 0 0 44 98.5Q0 {96-50*e*.55:.1f} -44 98.5Z',darken(dk,.4))                                             # floor, seen from below
        b=50*e*.55
        s.path(f'M-51 66Q0 {66-b:.1f} 51 66L44 100Q0 {100-b:.1f} -44 100Z',body); s.path(f'M16 {66-b*.42:.1f}Q36 {66-b*.25:.1f} 51 66L44 100Q32 {100-b*.3:.1f} 14 {100-b*.45:.1f}Z',dk)
        s.path(f'M-53 63Q0 {63-b:.1f} 53 63V71Q0 {71-b:.1f} -53 71Z',lt)
        s.path('M-56 42C-52 16 -26 9 0 8C26 9 52 16 56 42Z',roof); s.path('M-20 42C-20 20 -10 9 0 8C10 9 20 20 20 42Z',lighten(roof,.28)); s.path('M20 42C20 20 10 9 0 8C26 9 52 16 56 42Z',rd)
        s.path('M-56 41H56V45'+''.join('a7 7 0 0 1 -14 0' for _ in range(8))+'Z',lighten(roof,.42) if not lit else '#ffffff'); 
        if not lit:
            y0=83-b*.8; s.circle(0,y0,17.5,'#140a2c'); s.circle(0,y0,13.5,'#ff2f4f'); s.circle(-4.4,y0-4.6,4,'#ffc4cd')
P2=[]
for i,(r,a) in enumerate(SLOT):
    x,y,k=wp(r,a); x1,y1,_=P(r*math.cos(a),H+r*math.sin(a)-.2,0); d=np.array((r*math.cos(a),H+r*math.sin(a),0))-P.pos; el=d[1]/np.linalg.norm(d)
    P2.append(dict(i=i,x=x,y=y,k=k,w=S0*k,rot=math.degrees(math.atan2(x-x1,y1-y)),e=max(.05,min(.34,el*.5))))

# =================================================================== a paper sunset
s.rect(-2,-2,1604,1004,'#7f1c52')
SUNX,SUNY=424,742
for r,q in ((1420,'#931f55'),(1200,'#ab2358'),(1000,'#cb2f59'),(820,'#e8474d'),(660,'#fb6a35'),(515,'#ff8f1f'),(385,'#ffb52e'),(262,'#ffe270')): s.circle(SUNX,SUNY,r,q)

def spark(x,y,z,col='#fff3c4'): e=z*.22; s.path(f'M{f1(x)} {f1(y-z)}Q{f1(x+e*.6)} {f1(y-e*.6)} {f1(x+z)} {f1(y)}Q{f1(x+e*.6)} {f1(y+e*.6)} {f1(x)} {f1(y+z)}Q{f1(x-e*.6)} {f1(y+e*.6)} {f1(x-z)} {f1(y)}Q{f1(x-e*.6)} {f1(y-e*.6)} {f1(x)} {f1(y-z)}Z',col)
for x,y,z in ((46,44,13),(118,98,8),(214,36,9),(36,168,7),(952,40,10),(1000,132,7),(1572,34,9),(1566,284,12),(1296,286,8)): spark(x,y,z)

# =================================================================== the fair on the horizon
HZ=884
def bigtop(x,y,w,h,a,b_,flag):
    """striped tent; x = middle, y = ground"""
    s.path(f'M{x-w*.5:.0f} {y}V{y-h*.42:.0f}Q{x-w*.12:.0f} {y-h*.6:.0f} {x} {y-h}Q{x+w*.12:.0f} {y-h*.6:.0f} {x+w*.5:.0f} {y-h*.42:.0f}V{y}Z',a)
    for u0,u1 in ((-.36,-.2),(-.06,.08),(.22,.36)): s.path(f'M{x} {y-h}Q{x+w*u0*.25:.0f} {y-h*.6:.0f} {x+w*u0:.0f} {y-h*.42:.0f}V{y}H{x+w*u1:.0f}V{y-h*.42:.0f}Q{x+w*u1*.25:.0f} {y-h*.6:.0f} {x} {y-h}Z',b_)
    n=8; s.path(f'M{x-w*.53:.0f} {y-h*.45:.0f}H{x+w*.53:.0f}V{y-h*.38:.0f}'+''.join(f'a{w*1.06/n/2:.1f} {w*.05:.1f} 0 0 1 {-w*1.06/n:.1f} 0' for _ in range(n))+'Z',lighten(a,.35))
    if flag: s.line(x,y-h,x,y-h-34,'#7a3b1e',5); s.path(f'M{x+2} {y-h-34}q18 -8 38 3q-16 7 -6 15q-16 -5 -32 1Z',flag)
d='M-10 850C60 760 120 750 170 820S260 890 330 800S450 700 520 790S640 880 720 812S840 770 900 830S1010 880 1090 800S1210 760 1290 830S1420 870 1610 780'
for x in range(20,1600,46): s.line(x,790 if (x//46)%2 else 806,x,HZ,'#f28a3c' if x<900 else '#b3295a',4)
s.path(d,stroke='#ef7a3a',sw=11); s.path(d,stroke='#ffc56b',sw=4)
bigtop(62,HZ,236,176,'#ff9a4a','#ffd58a',None); bigtop(934,HZ,190,96,'#ff8a5a','#ffc98a',None)
s.path(f'M-2 {HZ}Q800 {HZ-14} 1602 {HZ}V1002H-2Z',s.grad('#ff9a3c','#f2643f','#dc4a48'))
for x,w,y in ((230,150,912),(520,240,930),(820,170,908),(60,120,940),(1010,160,944)): s.rect(x-w/2,y,w,7,'#ffb75e',r=3.5,opacity=.7)

# =================================================================== the wheel: far side, axle, near side
BK,FR,HI='#1c3f94','#2a7be4','#8cc8ff'
for z in (W_+.10,):                                            # legs stand on the far side, so they hide no cabin
    top=P(0,H,z)
    for dx in (-.60,.60): beam(top,P(dx,0,z+.25),.05,'#16306f'); beam(top,P(dx,0,z+.25),.022,'#3a63b8')
    for h_ in (.35,.72): t_=(H-h_)/H; beam(P(-.6*t_,h_,z+.25*t_),P(.6*t_,h_,z+.25*t_),.028,'#16306f')
FEET=[P(dx,0,W_+.35)[:2] for dx in (-.60,.60)]
def lattice(z,col,t):
    n=N1
    for k in range(n): a=2*math.pi*k/n+math.pi/2; b=a+math.pi/n*(1 if k%2 else -1); beam(wp(R1,a,z),wp(R2,a,z),t,col)
def spokes(z,col,t,n=10):
    for k in range(n): a=2*math.pi*(k+.5)/n+math.pi/2; beam(wp(0,0,z),wp(R2,a,z),t,col)
lattice(W_,BK,.010); spokes(W_,BK,.016); hoop(R2,W_,.016,BK); hoop(R1,W_,.018,BK)
for k in range(N1): a=2*math.pi*k/N1+math.pi/2; beam(wp(R1,a,-W_),wp(R1,a,W_),.012,'#16306f')
lattice(-W_,FR,.011); spokes(-W_,FR,.020); hoop(R2,-W_,.018,FR); hoop(R2+.006,-W_,.005,HI); hoop(R1,-W_,.021,FR); hoop(R1+.008,-W_,.006,HI)
for k in range(N1*2):
    a=math.pi*(k+.25)/N1; x,y,kk=wp(R1,a,-W_-.01); s.circle(x,y,.0125*kk,'#fff3b8')
# hub
def ring(r,z,col,n=40): s.poly([wp(r,2*math.pi*k/n,z)[:2] for k in range(n)],col)
ring(.185,-W_,'#16306f'); ring(.165,-W_-.01,FR)
s.poly([wp(.155 if k%2 else .115,2*math.pi*k/24,-W_-.03)[:2] for k in range(24)],'#ffd21f'); ring(.095,-W_-.03,'#e0264b'); ring(.05,-W_-.04,'#ffffff')

for x,y in FEET:                                                 # blocks under the legs
    s.ellipse(x+12,y+20,58,10,NIGHT,opacity=.28); s.poly([(x-44,y-14),(x+44,y-14),(x+52,y+20),(x-52,y+20)],'#0f9377'); s.poly([(x+14,y-14),(x+44,y-14),(x+52,y+20),(x+18,y+20)],'#0b6b58'); s.poly([(x-44,y-14),(x-34,y-24),(x+36,y-24),(x+44,y-14)],'#5fd9bb')

# =================================================================== fifty cabins: forty-nine with a red lamp, one fixed
FIX,JOB=24,20
def star(x,y,r0,r1,n,col,rot=0): s.poly([(x+(r0 if k%2==0 else r1)*math.cos(math.pi*k/n+rot),y+(r0 if k%2==0 else r1)*math.sin(math.pi*k/n+rot)) for k in range(2*n)],col)
def tick(x,y,q,col='#ffffff',sw=None): s.path(f'M{f1(x-q)} {f1(y+q*.05)}L{f1(x-q*.2)} {f1(y+q*.8)}L{f1(x+q*1.05)} {f1(y-q*.75)}',stroke=col,sw=sw or q*.62)
def cross(x,y,q,col='#ffffff',sw=None): s.path(f'M{f1(x-q*.8)} {f1(y-q*.8)}L{f1(x+q*.8)} {f1(y+q*.8)}M{f1(x+q*.8)} {f1(y-q*.8)}L{f1(x-q*.8)} {f1(y+q*.8)}',stroke=col,sw=sw or q*.62)
g=P2[FIX]; LX,LY,LW=g['x']+10,g['y']-10,g['w']*1.16; gx,gy=LX,LY+LW*.56
star(gx,gy,132,92,16,'#ffffff',.1); star(gx,gy,116,84,16,'#b9ffd9',.1); s.circle(gx,gy,76,'#5df5ab')
red=0
for g in sorted(P2,key=lambda g:g['k']):
    if g['i']==FIX: continue
    body,roof=DARKS[(g['i']*7+g['i']//3)%4]; gondola(g['x'],g['y'],g['w'],g['rot'],g['e'],body,roof); red+=1
assert red==49
gondola(LX,LY,LW,0,P2[FIX]['e'],'#12b886','#1fd49a',lit=True)
tx,ty=LX,LY+LW*.80; s.circle(tx,ty,24,'#ffffff'); s.circle(tx,ty,19.5,'#0fa878'); tick(tx,ty,9.2)

# =================================================================== the score board
def lamp(x,y,r,ok):
    col=GREEN if ok else REDD; s.circle(x+3,y+6,r+4,'#0b1238'); s.circle(x,y,r+4,'#ffffff'); s.circle(x,y,r-2,col); s.path(f'M{f1(x-r*.62)} {f1(y-r*.2)}A{f1(r*.66)} {f1(r*.66)} 0 0 1 {f1(x-r*.1)} {f1(y-r*.65)}',stroke=lighten(col,.5),sw=r*.13)
    (tick if ok else cross)(x,y,r*.44)
BX,BY,BW,BH=1052,40,478,204
for x in (1196,1386): s.rect(x-11,BY+BH-10,22,760,'#16306f'); s.rect(x-11,BY+BH-10,8,760,'#3a63b8')
s.rect(BX+12,BY+16,BW,BH,NIGHT,r=34,opacity=.35); s.rect(BX,BY,BW,BH,'#d9780c',r=34); s.rect(BX,BY,BW,BH-9,'#ffb01f',r=34); s.rect(BX+24,BY+24,BW-48,BH-56,NAVY,r=18)
for k in range(14):
    x=BX+36+k*(BW-72)/13
    for y in (BY+12.5,BY+BH-21): s.circle(x,y,5.6,'#fff8d0')
for k in range(5):
    y=BY+44+k*(BH-96)/4
    for x in (BX+12.5,BX+BW-12.5): s.circle(x,y,5.6,'#fff8d0')
lamp(BX+72,BY+61,24,True); s.label(BX+114,BY+61,'1 fixed',size=54,color='#8dffc6',anchor='start',weight=800)
lamp(BX+72,BY+129,24,False); s.label(BX+114,BY+129,'49 not fixed',size=54,color='#ffffff',anchor='start',weight=800)

# =================================================================== helpers for the actors
def fist(x,y,r,rot=0,flip=False):
    """a white glove closed around something"""
    with s.at(x,y,r/20,rot,flip):
        s.path('M-19 -8C-22 14 -12 22 2 22C16 22 24 12 21 -6Z','#d9d3ee')
        for k in range(4): s.rect(-20+k*10.4,-17+(1.5 if k in (0,3) else 0),10.6,32-(3 if k in (0,3) else 0),'#ffffff',r=5.3)
        for k in (1,2,3): s.line(-20+k*10.4,-8,-20+k*10.4,8,'#cfc7e8',2.2)
def cog(x,y,r,col,n=9,rot=0):
    for q,(dx,dy) in ((darken(col,.34),(r*.09,r*.14)),(col,(0,0))):
        pts=[]
        for t in range(n):
            for f,m in ((-.30,.80),(-.18,1),(.18,1),(.30,.80)): a=2*math.pi*(t+f)/n+rot; pts.append((x+dx+r*m*math.cos(a),y+dy+r*m*math.sin(a)))
        s.poly(pts,q)
    s.circle(x,y,r*.46,darken(col,.3)); s.circle(x+r*.04,y+r*.05,r*.36,'#ffd9b0'); s.path(f'M{f1(x-r*.62)} {f1(y-r*.12)}A{f1(r*.62)} {f1(r*.62)} 0 0 1 {f1(x-r*.1)} {f1(y-r*.6)}',stroke=lighten(col,.55),sw=r*.12)
def note(x,y,w,h,rot,lines=3,title=None,size=36,tape=False):
    """a repair note"""
    with s.at(x,y,1,rot):
        s.rect(-w/2+7,-h/2+10,w,h,NIGHT,r=6,opacity=.3); s.path(f'M{-w/2} {-h/2+6}a6 6 0 0 1 6 -6H{w/2-6}a6 6 0 0 1 6 6V{h/2-26}L{w/2-26} {h/2}H{-w/2+6}a6 6 0 0 1 -6 -6Z',CREAM); s.path(f'M{w/2} {h/2-26}L{w/2-26} {h/2}V{h/2-20}a6 6 0 0 1 6 -6Z','#e3c79a')
        s.rect(-w/2,-h/2,w,h*.13,REDD,r=5); y0=-h/2+h*.13
        if title: s.label(0,y0+size*.86,title,size=size,color=INK,weight=800); y0+=size*1.5
        for k in range(lines): s.rect(-w*.38,y0+(h/2-y0-22)*(k+.35)/lines,w*(.74 if k%2==0 else .5),max(5,h*.045),'#d9a98c',r=3)

# =================================================================== the crate full of notes
def crate(x,y,w,h):
    """x = middle, y = ground"""
    s.ellipse(x+14,y+2,w*.62,16,NIGHT,opacity=.3)
    q=R.getstate(); R.seed(5)
    for k,(dx,dy,a) in enumerate(((-.32,-.22,-24),(.30,-.26,20),(-.12,-.42,-8),(.14,-.36,12),(-.36,-.02,-34),(.38,-.04,32),(.02,-.14,3))): note(x+dx*w,y-h+dy*h,w*.42,h*.62,a,lines=2)
    R.setstate(q)
    s.poly([(x-w/2,y-h),(x+w/2,y-h),(x+w/2-10,y),(x-w/2+10,y)],'#8a4b2a')
    for k in range(3): yy=y-h+4+k*(h-6)/3; ins=10*(k/3); s.poly([(x-w/2+ins,yy),(x+w/2-ins,yy),(x+w/2-ins-3,yy+h/3-9),(x-w/2+ins+3,yy+h/3-9)],'#e09a55'); s.rect(x-w/2+ins+6,yy+3,w-2*ins-12,5,'#f5c084',r=2)
    for sx in (-1,1): X=x+sx*(w/2-20); s.poly([(X-13,y-h-3),(X+13,y-h-3),(X+13-sx*8,y+1),(X-13-sx*8,y+1)],'#b8713a'); [s.circle(X-sx*2*(k+1),y-h+16+k*(h-10)/3,3.6,'#6b3315') for k in range(3)]
crate(858,992,172,92)

# =================================================================== the stepladder
LADX,TOPY=1080,742
def bar(x0,y0,x1,y1,w,col,hi=None):
    L=math.hypot(x1-x0,y1-y0); nx,ny=-(y1-y0)/L*w/2,(x1-x0)/L*w/2; s.poly([(x0+nx,y0+ny),(x1+nx,y1+ny),(x1-nx,y1-ny),(x0-nx,y0-ny)],col)
    if hi: s.poly([(x0+nx,y0+ny),(x1+nx,y1+ny),(x1+nx*.3,y1+ny*.3),(x0+nx*.3,y0+ny*.3)],hi)
s.ellipse(LADX+30,996,150,14,NIGHT,opacity=.26)
bar(LADX-44,TOPY+8,LADX-104,1004,13,'#a3540f'); bar(LADX+44,TOPY+8,LADX+116,1004,13,'#a3540f'); bar(LADX-80,896,LADX+86,896,9,'#a3540f')
for k in range(4):
    y=TOPY+52+k*58; u=(y-TOPY)/262; a,b=LADX-50-34*u,LADX+50+34*u; s.rect(a,y,b-a,17,'#ffb01f',r=3); s.rect(a,y+11,b-a,9,'#c4650a',r=2)
bar(LADX-86,1006,LADX-50,TOPY+4,20,'#ff8a1f','#ffc07a'); bar(LADX+50,TOPY+4,LADX+86,1006,20,'#e06a10','#ffa24a')
s.rect(LADX-72,TOPY-4,144,22,'#ffb01f',r=5); s.rect(LADX-72,TOPY+9,144,11,'#c4650a',r=4); s.rect(LADX-64,TOPY-1,128,5,'#ffe08a',r=2.5)

# =================================================================== Chip: trying hard
CS=206; CB='#2f95ff'; LEAN=-7; cx,cy=LADX-4,TOPY-.80*CS
rot=lambda x,y:(cx+x*math.cos(math.radians(LEAN))-y*math.sin(math.radians(LEAN)),cy+x*math.sin(math.radians(LEAN))+y*math.cos(math.radians(LEAN)))
s.chip(cx,cy,CS,pose='stand',mood='worried',color=CB,shoes='#ff8a1f',shadow=False,arms=False,look=(-6,3),hat='hardhat',rotate=LEAN)
# note in the raised hand
note(1252,404,200,148,7,lines=2,title='Please fix!',size=35)
a,b_=rot(.47*CS,.10*CS); hx,hy=1192,482; s.arm(a,b_,a+66,b_-6,hx+2,hy+6,CS,CB); fist(hx,hy,22,-22)
# sweat
def drop(x,y,k,a=0):
    with s.at(x,y,k,a): s.path('M0 -16C8 -4 11 2 11 7A11 11 0 0 1 -11 7C-11 2 -8 -4 0 -16Z','#bfe9ff'); s.path('M-5 8A6 6 0 0 0 0 13',stroke='#ffffff',sw=3)
drop(966,470,1.25,-24); drop(944,508,.95,-38); drop(1000,428,.8,-10)

# =================================================================== the job: one thing mended, another falls off
g=P2[JOB]; gx,gy,gw=g['x'],g['y'],g['w']; bx,by=gx+gw*.47,gy+gw*.80
with s.at(gx-gw*.10,gy+gw*.97,gw/100,34): s.rect(0,-3,58,9,'#a83d78',r=3); s.rect(0,3,58,5,'#5e1a4c',r=2); s.circle(3,1,4.5,'#ffd76a')
def spring(x,y,L,w,a,col='#e9ecff'):
    with s.at(x,y,1,a):
        n=6; pts=[(-w/2 if k%2 else w/2,-L/2+L*k/n) for k in range(n+1)]; s.path('M'+'L'.join(f'{f1(p)} {f1(q)}' for p,q in pts),stroke='#7d86b8',sw=8); s.path('M'+'L'.join(f'{f1(p)} {f1(q-2)}' for p,q in pts),stroke=col,sw=5)
def nut(x,y,r,col,rot=0):
    pts=[(x+r*math.cos(math.pi*k/3+rot),y+r*math.sin(math.pi*k/3+rot)) for k in range(6)]; s.poly([(p+2,q+4) for p,q in pts],darken(col,.35)); s.poly(pts,col); s.circle(x,y,r*.42,darken(col,.5))
cog(866,708,33,'#ffb01f',9,.2); cog(934,736,21,'#e8478b',8,.5); spring(904,786,48,24,28); nut(828,764,13,'#c9d6ff',.3); nut(952,790,10,'#c9d6ff',.9)
for x,y,l in ((848,646,22),(868,638,28),(888,646,16),(926,698,14),(943,694,18),(828,734,16),(898,742,14)): s.line(x,y,x,y+l,'#fff3d0',5)
# a big screwdriver (page 45 of this chapter already has a wrench)
WA=math.degrees(math.atan2(640-by,962-bx))
wx,wy=bx+4+math.cos(math.radians(WA))*96,by+2+math.sin(math.radians(WA))*96
a,b_=rot(-.47*CS,.10*CS); s.arm(a,b_,a-40,b_+4,wx+4,wy+2,CS,CB)      # the arm passes behind the handle
with s.at(bx+4,by+2,1,WA):
    s.rect(-26,-6,28,12,'#b9801a',r=3); [s.line(-22+k*7,-7,-18+k*7,7,'#7a4d0c',2.6) for k in range(3)]                       # the screw, half in
    s.path('M0 -18C14 -18 17 -8 17 0S14 18 0 18Z','#b9801a'); s.path('M0 -18C12 -18 14 -9 14 -1S12 15 0 15Z','#ffd21f'); s.path('M4 -12q5 3 6 8',stroke='#fff3a8',sw=3.4)
    s.path('M13 -5L27 -9L36 -6H70V7H36L27 10L13 6Z','#8b95bd'); s.path('M13 -5L27 -9L36 -6H70V2H15Z','#e6ebff'); s.path('M38 -3H66',stroke='#ffffff',sw=3)
    s.path('M66 -12H78V12H66Z','#6d78a6'); s.path('M66 -12H78V3H66Z','#cfd7f3')
    s.path('M76 -13C84 -22 98 -23 108 -21H152C168 -21 176 -11 176 0S168 21 152 21H108C98 23 84 22 76 13Z','#43239c'); s.path('M76 -13C84 -22 98 -23 108 -21H152C168 -21 176 -11 175 0C172 8 162 11 150 11H108C96 12 84 12 76 9Z','#6a3fd8')
    for y_ in (-12,-1): s.path(f'M112 {y_}H158',stroke='#a58cf2',sw=4)
fist(wx,wy,22,WA)

# =================================================================== the inspector
SK='#8d5a3b'; SD=mix(SK,'#5a1430',.36); HAIR='#26121f'; HL='#5c3348'
def clipped(shape,*draw):
    cp=s.clip(f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for dd,q in draw: s.path(dd,q)
    s.raw('</g>')
def inspector(x,y,k):
    with s.at(x,y,k):
        T='M-32 92C-82 100 -130 122 -150 178C-162 230 -168 420 -170 640H240C236 420 214 230 196 172C176 122 112 100 66 90Z'
        s.path(T,'#2c3f9e'); clipped(T,('M96 60C150 160 150 420 140 640H260V60Z',NAVY))
        V='M-40 94C-62 100 -84 108 -98 116C-90 240 -92 420 -96 640H156C156 420 150 240 142 112C126 104 96 96 72 92L18 206Z'; s.path(V,'#ffd21f'); clipped(V,('M84 60C120 200 112 420 104 640H200V60Z','#eba50f'))
        s.path('M-70 104Q-62 300 -66 640',stroke='#e06a10',sw=34,cap='butt'); s.path('M-70 104Q-62 300 -66 640',stroke='#f0f2ff',sw=22,cap='butt'); s.path('M112 100Q122 300 118 640',stroke='#c4550a',sw=34,cap='butt'); s.path('M112 100Q122 300 118 640',stroke='#cfd5f5',sw=22,cap='butt')
        s.path('M-34 94L18 206L68 92L50 84H-14Z','#3c52b8'); s.path('M-36 92L-8 84L14 140L-10 160Z','#5b74dd'); s.path('M70 90L44 82L18 140L42 158Z','#4a61c8')
        s.path('M-12 40V96Q18 126 46 94V30Z',SD)                                                             # neck
        s.path('M36 -78C98 -78 108 0 94 42C84 66 64 66 52 46Z',HAIR); s.circle(100,44,31,HAIR); s.path('M82 34a24 24 0 0 1 20 -14',stroke=HL,sw=6)
        s.ellipse(60,8,13,18,SD); s.path('M58 0a8 9 0 0 1 6 14',stroke=mix(SD,'#2a0d1e',.35),sw=4); s.circle(61,33,6.5,'#ffd21f')
        F='M-58 -66C-64 -22 -66 4 -60 26C-53 52 -34 77 -8 78C20 79 46 56 54 22C58 4 60 -22 58 -66Z'; s.path(F,SK); clipped(F,('M36 -60C48 0 30 54 -14 82H80V-60Z',SD))
        s.path('M62 -76C62 -22 60 -2 52 12C46 -4 44 -34 38 -76Z',HAIR)
        s.ellipse(-44,30,10,7,'#c4574f',opacity=.75); s.ellipse(26,32,11,7,'#a83f45',opacity=.75)
        for ex,r in ((-34,26),(20,27)):                                                                        # round glasses
            s.circle(ex,0,r,'#ffffff'); s.path(f'M{ex-r+.6} -5A{r} {r} 0 0 1 {ex+r-.6} -5Z',mix(SK,'#ffffff',.06)); s.ellipse(ex-8,6,8,10,'#1d1238'); s.path(f'M{ex-19} -4H{ex+6}V-10H{ex-19}Z',mix(SK,'#ffffff',.06)); s.circle(ex-11,3,2.8,'#ffffff'); s.path(f'M{ex-r+3} -5H{ex+r-3}',stroke='#3a1a22',sw=4.5)
            s.circle(ex,0,r,'none',stroke='#17b890',sw=7)
        s.path('M-9 -4Q-7 -9 -6 -4',stroke='#17b890',sw=7); s.path('M47 -4L62 0',stroke='#0f9377',sw=7)
        s.path('M-58 -33Q-40 -40 -18 -31',stroke=HAIR,sw=8); s.path('M2 -40Q22 -55 42 -40',stroke=HAIR,sw=8)
        s.path('M-10 6C-18 20 -24 30 -10 33',stroke=mix(SD,'#2a0d1e',.25),sw=6)
        s.path('M-31 54Q0 55 15 42',stroke='#5e1626',sw=7); s.path('M-22 64Q-12 62 -2 63',stroke=SD,sw=5)
        with s.at(0,-15):
            D='M-80 -46C-86 -132 -36 -160 6 -160C60 -160 96 -120 92 -46Z'; s.path(D,'#ffffff'); clipped(D,('M40 -170C76 -130 78 -84 72 -40H110V-170Z','#cdc9ea')); s.path('M-22 -156C-38 -124 -42 -84 -40 -46H-14C-18 -86 -10 -126 8 -160Z','#e3e0f5'); s.path('M-62 -78C-60 -104 -50 -124 -36 -136',stroke='#ffffff',sw=7)
            s.path('M-118 -34C-104 -58 -60 -60 0 -60C54 -60 92 -56 100 -46C102 -38 98 -34 90 -34C30 -44 -60 -42 -108 -27C-117 -25 -121 -29 -118 -34Z','#f4f2ff'); s.path('M-108 -27C-60 -42 30 -44 90 -34C98 -34 102 -38 100 -46C96 -44 20 -54 -40 -48C-80 -45 -104 -38 -117 -32C-119 -27 -114 -25 -108 -27Z','#c4bfe6')
            s.circle(-52,-96,19,'#d9780c'); s.circle(-53,-98,17,'#ffb01f'); star(-53,-98,11,4.6,5,'#ffffff',-math.pi/2)
inspector(1476,478,1.10)

# the checklist
CLX,CLY,CLA=1324,798,-4
with s.at(CLX,CLY,1,CLA):
    s.rect(-150,-186,316,404,NIGHT,r=22,opacity=.3); s.rect(-160,-202,320,410,'#0b6b58',r=22); s.rect(-160,-202,320,402,'#17a085',r=22); s.path('M-148 -120V-176a14 14 0 0 1 14 -14H-70',stroke='#7fe3c8',sw=6)
    s.rect(-138,-170,276,356,'#e3c79a',r=6); s.rect(-138,-172,276,350,CREAM,r=6)
    s.rect(-62,-222,124,46,'#d9780c',r=12); s.rect(-62,-222,124,40,'#ffb01f',r=12); s.circle(0,-222,19,'#ffb01f'); s.circle(0,-223,8,'#0b6b58'); s.rect(-50,-214,60,6,'#ffe08a',r=3)
    s.label(-122,-92,'It works',size=44,color=INK,anchor='start',weight=800); s.rect(-122,-34,244,6,'#e6c9a0',r=3)
    s.label(-122,42,'Nothing\nelse broke',size=39,color=INK,anchor='start',weight=800)
    for yy,ok in ((-92,True),(42,False)):
        s.rect(68,yy-30,60,60,'#ffffff',r=12,stroke=INK,sw=6)
        if ok: tick(98,yy,23,GREEN,14)
        else: cross(98,yy,22,REDD,14)
    s.rect(-122,122,150,9,'#e6c9a0',r=4); s.rect(-122,146,104,9,'#e6c9a0',r=4)
    for k in range(4): s.rect(-178+(3 if k in (0,3) else 0),70+k*19,52-(6 if k==3 else 0),21,SK,r=10); s.path(f'M-140 {89+k*19}H-160',stroke=SD,sw=3) if k<3 else None
    for k in range(4): s.rect(-138-(3 if k==3 else 0),75+k*19,10,11,mix(SK,'#ffd9c0',.45),r=4.5)
q=math.radians(CLA); tipx,tipy=CLX+(98+21)*math.cos(q)-(42+21)*math.sin(q),CLY+(98+21)*math.sin(q)+(42+21)*math.cos(q)
with s.at(tipx,tipy,1.04,44):                                           # the red marker and the hand that holds it
    s.path('M168 22L340 -44',stroke='#1b2566',sw=66); s.path('M168 14L340 -54',stroke='#2c3f9e',sw=50); s.path('M150 26L178 15',stroke='#b9b3dd',sw=66,cap='butt'); s.path('M150 19L178 8',stroke='#ffffff',sw=54,cap='butt')
    s.path('M108 40L158 22',stroke=SD,sw=42); s.path('M108 34L158 15',stroke=SK,sw=34)
    s.path('M88 -4C112 -6 126 14 122 40C118 62 92 66 76 52C64 40 66 0 88 -4Z',SK); s.path('M122 40C118 62 92 66 76 52C100 54 114 40 116 16C122 24 123 32 122 40Z',SD)
    s.path('M0 0L18 -8V8Z','#7a0f26'); s.rect(16,-9,122,18,'#ff3b57',r=5); s.rect(16,2,122,7,'#b3163a',r=3); s.rect(26,-6,88,4,'#ffa3b1',r=2); s.rect(44,-9,9,18,'#ffffff')
    for x0,y0,x1,y1 in ((106,44,68,34),(102,32,58,21)): s.line(x0,y0+2,x1,y1+2,SD,18); s.line(x0,y0,x1,y1,SK,15)
    s.path('M100 4Q74 -8 48 2',stroke=SD,sw=17); s.path('M100 2Q74 -10 48 0',stroke=SK,sw=15); s.path('M55 -4Q49 -4 45 0',stroke=mix(SK,'#ffd9c0',.45),sw=6)

# =================================================================== two children look up
def kid(x,y,k,hair,skin,top,style):
    """x,y = middle of the head, seen from behind"""
    hd,hl,sd=darken(hair,.34),lighten(hair,.3),mix(skin,'#8a2336',.24); td=darken(top,.28)
    with s.at(x,y,k):
        T='M-92 230C-96 130 -76 92 -30 78H30C76 92 96 130 92 230Z'; s.path(T,top); clipped(T,('M34 60C58 110 62 180 54 240H120V60Z',td))
        s.path('M-20 34H20V80Q0 96 -20 80Z',sd)
        if style=='puffs':
            for sx in (-1,1): s.circle(sx*56,-46,33,hair); s.path(f'M{sx*56-20} -50a22 22 0 0 1 17 -17',stroke=hl,sw=6); s.circle(sx*41,-38,9,'#ffd21f')
        s.circle(-55,10,12,skin); s.circle(55,10,12,sd); s.path('M-52 -4C-52 42 -30 56 0 56S52 42 52 -4Z',sd)
        Hh='M-58 2C-64 -80 64 -80 58 2C54 28 44 40 28 42C12 46 -12 46 -28 42C-44 40 -54 28 -58 2Z'; s.path(Hh,hair); clipped(Hh,('M18 -100C54 -50 54 20 14 60H120V-100Z',hd)); s.path('M-40 -22a44 44 0 0 1 22 -26',stroke=hl,sw=8)
        if style=='puffs': s.line(0,-56,0,42,mix(skin,hair,.35),4)
# candy floss
s.path('M16 890L22 818',stroke='#fff3dc',sw=8); s.path('M20 892C14 930 20 960 40 985',stroke='#c68642',sw=20)
s.raw('<g fill="#e8478b"><circle cx="22" cy="802" r="26"/><circle cx="8" cy="780" r="20"/><circle cx="34" cy="780" r="20"/><circle cx="22" cy="762" r="20"/></g><g fill="#ff9ccb"><circle cx="19" cy="797" r="22"/><circle cx="6" cy="776" r="16"/><circle cx="31" cy="776" r="16"/><circle cx="20" cy="758" r="16"/></g>'); s.path('M8 762q6 -11 17 -12',stroke='#ffe0ef',sw=5)
kid(66,900,.70,'#2a1838','#c68642','#17a085','short'); s.circle(21,890,12,'#c68642')
kid(152,964,.54,'#3a1d12','#8d5a3b','#ffd21f','puffs')
s.save('/home/user/sky-book/art/princeton-narasimhan-2.svg')
