import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A grand staircase in a restaurant. Violet waiters climb to the curtained table, teal waiters go down to the kitchen.
# All lids are locked and look the same. Chip, under the stairs, may only note "up" or "down".
KEY='rit-wright-1'
s=Scene(KEY,'papaya',title='Locked plates on a staircase',
  desc='In a busy restaurant, waiters in violet carry locked silver plates up a grand staircase to a curtained table, while waiters in teal carry the same kind of plate down to the kitchen. Two lids are open, and nothing is under them. Below the stairs Chip, in a hat, marks each trip on a folded paper strip, a violet bar for up and a teal bar for down, and circles the pattern that matches pizza.')
c=s.c; INK=c.ink; R=random.Random(4)
VIO,TEA,YEL,COR='#7d4be0','#0fa3b1','#ffd000','#ff5b3a'
VID,TED='#5a2fb8','#0a7886'; CREAM='#fff1d2'; GOLD='#ffc22e'; GOLDD='#c9780f'; WINE='#5e1a38'; TROU='#2a1745'
def fade(stops,x1=0,y1=0,x2=0,y2=1):
    i=s._id('f'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'+''.join(f'<stop offset="{o}" stop-color="{q}" stop-opacity="{a}"/>' for o,q,a in stops)+'</linearGradient>'); return f'url(#{i})'
def glow(col,o,mid=.5,m=.5):
    i=s._id('r'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o*m:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def use(i,x,y,k=1,flip=False,rot=0): s.raw(f'<use href="#rw1-{i}" transform="translate({f1(x)} {f1(y)})'+(f' rotate({f1(rot)})' if rot else '')+(f' scale({-k if flip else k:.3g} {k:.3g})' if (k!=1 or flip) else '')+'"/>')
def define(i,draw):
    """draw once into <defs>, then place copies with use()"""
    n=len(s.out); draw(); body=''.join(s.out[n:]); del s.out[n:]; s.defs.append(f'<g id="rw1-{i}">{body}</g>')
def inside(d,*draw):
    s.raw(f'<g clip-path="{s.clip(chr(60)+"path d="+chr(34)+d+chr(34)+"/>")}">'); [f() for f in draw]; s.raw('</g>')
def bent(p,w,col): s.path('M'+'L'.join(f'{a} {b}' for a,b in p),stroke=col,sw=w)

# ================================================================== geometry of the staircase (oblique view: depth runs up and to the right)
DX,DY=132,-82; SX,SY,RUN,RISE,N=470,372,56,40,13      # near edge of the top step, tread, rise, number of rises
def P(x,y,t=0): return (x+DX*t,y+DY*t)
def tread(i): return SX+RUN*(i-1),SX+RUN*i,SY+RISE*i      # x from, x to, y  (i=0 is the landing, i=N the floor)
FL=SY+RISE*N; FLB=FL+DY                                   # floor at the near side of the stairs, floor at the back wall
def quad(pts,fill,**k): return s.poly(pts,fill,**k)

# ================================================================== back wall
s.rect(-2,-2,1604,FLB+6,s.grad('#c63d43','#e2563f','#f0764a'))
for x in range(-10,1610,64): s.rect(x,-2,32,FLB+4,'#b8323f',opacity=.22)
def flower():
    for a in range(4):
        with s.at(0,0,1,a*90): s.path('M0 -4C-9 -12 -7 -23 0 -28C7 -23 9 -12 0 -4Z','#ffb35c')
    s.circle(0,0,4,'#ffd98a')
define('fleur',flower)
for j in range(9):
    for i in range(26):
        x,y=38+i*64,34+j*76+(38 if i%2 else 0)
        if y<FLB-150: s.raw(f'<use href="#rw1-fleur" transform="translate({x} {y}) scale(.62)" opacity=".30"/>')
s.rect(-2,FLB-118,1604,124,'#a83440'); s.rect(-2,FLB-124,1604,10,'#ffb35c'); s.rect(-2,FLB-114,1604,5,'#7a2038')
for x in range(1010,1610,96): s.rect(x,FLB-94,76,72,'none',r=6,stroke='#c94a4a',sw=5)
s.rect(-2,FLB-10,1604,12,'#ffb35c')

# ------------------------------------------------------------------ gallery window with an evening sky and diners against the light
WB=372
def arch(x0,x1,y0,y1): r=(x1-x0)/2; return f'M{f1(x0)} {f1(y1)}V{f1(y0+r)}A{f1(r)} {f1(r)} 0 0 1 {f1(x1)} {f1(y0+r)}V{f1(y1)}Z'
SKYF=s.grad('#ff6a3d','#ffa04f','#ffd873','#fff0b0')
for k,(a,b) in enumerate([(1112,1254),(1286,1428),(1460,1602)]):
    y0=48 if k==1 else 74
    s.path(arch(a-17,b+17,y0-17,WB),GOLDD); s.path(arch(a-14,b+10,y0-14,WB),GOLD); s.path(arch(a-4,b+4,y0-4,WB),'#8f2c40')
    def view():
        s.rect(a-2,30,b-a+4,WB,SKYF); s.circle(1357,250,64,'#fff7d0',opacity=.45); s.circle(1357,250,42,'#fffbe6')
        for q,(yy,col) in enumerate(((276,'#f08a4c'),(312,'#d8603f'))):
            d=f'M{a-4} {WB+4}V{yy}'; x=a-4; rr=random.Random(k*7+q)
            while x<b+4: w=rr.randint(16,34); d+=f'V{yy+rr.randint(-26,26)}h{w}'; x+=w
            s.path(d+f'V{WB+4}Z',col)
    inside(arch(a,b,y0,WB),view)
    m=(a+b)/2; s.rect(m-4,y0,8,WB-y0,'#8f2c40'); s.rect(a,y0+118,b-a,7,'#8f2c40')
# diners as dark shapes with a rim of evening light
D1,D2,RIM='#6b1f3a','#872b40','#ffcf70'
def diner(x,y,flip,hair,col,up=0):
    with s.at(x,y,1,0,flip):
        s.path('M-40 60C-42 14 -26 0 0 0S40 14 40 60Z',col); s.path('M-37 40C-36 12 -22 3 -4 1',stroke=RIM,sw=4)
        s.rect(-9,-16,18,22,col); s.ellipse(0,-34,22,25,col); s.path('M21 -36l8 6l-9 4Z',col)
        if hair=='bun': s.circle(-14,-62,13,col); s.path('M-24 -30C-28 -58 -4 -66 12 -58C2 -52 -12 -44 -14 -22Z',col)
        if hair=='curl':
            for a,b,r in ((-16,-48,14),(-2,-57,14),(13,-51,12),(-22,-32,12)): s.circle(a,b,r,col)
        if hair=='long': s.path('M-24 -44C-24 -66 14 -68 20 -48L-8 -44L-14 8C-26 6 -32 -10 -24 -44Z',col)
        if hair=='top': s.path('M-23 -40C-26 -64 18 -70 22 -46Z',col)
        s.path('M-21 -26C-24 -40 -20 -50 -14 -56',stroke=RIM,sw=4)
        s.path(f'M22 24Q50 26 {52} {4-up}',stroke=col,sw=15); s.circle(53,2-up,8,col)
        s.path(f'M{46} {-26-up}h16q1 16 -8 18q-9 -2 -8 -18Z',RIM); s.path(f'M54 {-10-up}V{4-up}',stroke=RIM,sw=3)
for x,f,h,q,u in ((1166,False,'bun',D1,4),(1250,True,'top',D2,16),(1424,False,'curl',D2,18),(1530,True,'long',D1,2)): diner(x,318,f,h,q,u)
# gallery floor and railing
s.rect(1090,328,512,10,GOLDD); s.rect(1090,322,512,11,GOLD); s.rect(1090,322,512,4,'#ffe59a')
for x in range(1100,1604,26): s.rect(x,338,10,64,'#c9483f',r=4); s.rect(x+6,338,4,64,'#8f2c40'); s.circle(x+5,368,8,'#c9483f')
s.rect(1086,398,516,44,'#8f2c40'); s.rect(1086,398,516,9,GOLD); s.rect(1086,434,516,10,'#6b2038'); s.rect(1086,444,516,26,'#7a2038',opacity=.35)

# ------------------------------------------------------------------ kitchen doors (teal: the color of the way to the kitchen)
KX,KT=1330,484
s.rect(KX-20,KT-20,320,FLB-KT+22,GOLDD,r=10); s.rect(KX-15,KT-16,320,FLB-KT+18,GOLD,r=8)
s.rect(KX,KT,290,FLB-KT+4,s.grad('#ffd95e','#fff6c9'))
s.rect(KX,KT+58,290,8,'#e39a3c')                                        # a rail with pans in the bright kitchen
for x,r in ((KX+82,17),(KX+124,22),(KX+168,16)): s.path(f'M{x} {KT+60}v26',stroke='#b0602a',sw=6); s.circle(x,KT+86+r,r,'#d9783a'); s.path(f'M{x+r*.3} {KT+86+r*.1}a{r} {r} 0 0 1 {-r*.1} {r*1.8}a{r*1.1} {r*1.1} 0 0 0 {r*.1} {-r*1.8}Z','#a84f22')
s.poly([(KX,KT),(KX+46,KT+22),(KX+46,FLB-14),(KX,FLB+4)],TED); s.poly([(KX+4,KT+30),(KX+42,KT+46),(KX+42,FLB-34),(KX+4,FLB-22)],'#0c8b99'); s.ellipse(KX+23,KT+118,12,34,GOLD); s.ellipse(KX+24,KT+118,8,27,'#fff3b0')
s.rect(KX+186,KT,120,FLB-KT+4,TEA); s.rect(KX+186,KT,7,FLB-KT+4,lighten(TEA,.35)); s.circle(KX+252,KT+112,46,GOLDD); s.circle(KX+250,KT+110,43,GOLD); s.circle(KX+250,KT+110,33,'#fff3b0'); s.path(f'M{KX+230} {KT+118}a24 24 0 0 1 14 -28',stroke='#ffffff',sw=7)
s.rect(KX+198,FLB-74,110,60,GOLD,r=6); s.rect(KX+198,FLB-30,110,16,GOLDD,r=6)

# ================================================================== floor
s.rect(-2,FLB,1604,1004-FLB,'#ff9a50')
for j in range(3):                                             # tiles that follow the same oblique view
    for i in range(-3,20):
        if (i+j)%2: continue
        t0,t1=1-j*.86,1-(j+1)*.86; x=i*96
        quad([P(x,FL,t0),P(x+96,FL,t0),P(x+96,FL,t1),P(x,FL,t1)],'#ff8440')
quad([(KX+46,FLB),(KX+190,FLB),(KX+110,FLB+196),(KX-190,FLB+196)],fade([(0,'#fff0a0',.95),(1,'#ffe27a',0)]))      # light falling out of the kitchen
s.rect(-2,FLB,1604,7,'#d8603f',opacity=.6)

# ================================================================== stairs
CARP=[(.07,.47,VIO),(.53,.93,TEA)]
def riser(x0,y):
    quad([P(x0,y-RISE),P(x0,y-RISE,1),P(x0,y,1),P(x0,y)],'#d99a62')
    for a,b,q in CARP: quad([P(x0,y-RISE,a),P(x0,y-RISE,b),P(x0,y,b),P(x0,y,a)],darken(q,.30))
quad([P(-60,SY),P(SX,SY),P(SX,SY,1),P(-60,SY,1)],'#ffe2ae')
for a,b,q in CARP: quad([P(250,SY,a),P(SX,SY,a),P(SX,SY,b),P(250,SY,b)],lighten(q,.10))
for i in range(1,N):
    x0,x1,y=tread(i); quad([P(x0,y),P(x1,y),P(x1,y,1),P(x0,y,1)],'#ffe2ae')
    for a,b,q in CARP: quad([P(x0,y,a),P(x1,y,a),P(x1,y,b),P(x0,y,b)],lighten(q,.10))
    riser(x0,y)
riser(*[tread(N)[k] for k in (0,2)])
# far banister: every post reaches the rail
rail=lambda x: SY+DY-88+(x-SX-DX)*RISE/RUN+RISE
def post(x,y0,y1):
    s.rect(x-2.5,y1,5,y0-y1,GOLDD); m=y0-34; s.path(f'M{f1(x)} {f1(y0)}h-5v-7l3 -4C{f1(x-10)} {f1(m+8)} {f1(x-10)} {f1(m-8)} {f1(x-2)} {f1(m-22)}h4C{f1(x+10)} {f1(m-8)} {f1(x+10)} {f1(m+8)} {f1(x+2)} {f1(y0-11)}l3 4v7Z',GOLD)
for i in range(1,N):
    x0,x1,y=tread(i)
    for u in (.25,.75): a,b=P(x0+RUN*u,y,1); post(a,b,rail(a))
xa,xb=SX+DX-6,SX+DX+RUN*(N-1)+30
for dy,q,w in ((3,'#8f4a12',19),(0,'#e08a2a',14),(-4,'#ffd27a',4)): s.line(xa,rail(xa)+dy,xb,rail(xb)+dy,q,w)
s.rect(xb-9,rail(xb)-8,18,FLB-rail(xb)+2,GOLDD,r=4); s.rect(xb-9,rail(xb)-8,11,FLB-rail(xb)+2,GOLD,r=4); s.circle(xb,rail(xb)-14,16,GOLDD); s.circle(xb-2,rail(xb)-16,13,GOLD); s.circle(xb-6,rail(xb)-20,4,'#fff0b0')

# ================================================================== curtained table on the landing (violet: the color of the way to the table)
BY=SY-66
s.rect(-2,-2,330,BY,VID)
for k in range(11):
    x=-6+k*31; s.path(f'M{x} -2H{x+32}V{BY-8}q-16 {13 if k%2 else 8} -32 0Z',(VIO,'#8d5cf0','#6b3bcc')[k%3])
s.ellipse(150,170,176,168,glow('#ffc46b',1,.6,.72))
for k in range(11): x=-6+k*31; s.rect(x+20,40,12,BY-48,'#5a2fb8',opacity=.26); s.rect(x+3,40,6,BY-48,'#ffffff',opacity=.13)
SH='#3a1772'                                                              # who is eating? nobody outside can tell
s.path(f'M30 256H282V{BY-14}H30Z',SH)
s.path('M88 262C88 214 106 190 144 184C184 190 202 214 204 262Z',SH); s.rect(130,146,30,46,SH,r=6)
s.path('M150 72C120 72 106 94 106 120C106 146 120 160 142 162H160C173 162 180 157 179 148L166 143L182 138L179 131L194 123L181 106C182 86 172 72 150 72Z',SH)
s.path('M108 134C90 112 92 80 114 66C112 56 118 50 126 52C128 42 142 40 148 48C158 38 174 44 174 56C188 60 192 76 182 90C168 82 152 88 142 100C130 104 124 116 124 134Z',SH)
s.path('M96 240Q58 236 56 196',stroke=SH,sw=21); s.circle(56,192,13,SH); s.path('M61 152H49C40 132 42 100 58 80C61 84 61 90 61 96Z',SH); s.path('M55 214V150',stroke=SH,sw=9)
s.path('M196 240Q238 236 238 196',stroke=SH,sw=21); s.circle(238,192,13,SH); s.path('M238 214V104M225 82v20q0 14 13 14t13 -14V82M238 82V110',stroke=SH,sw=6)
s.path('M120 196L146 222L172 196L158 186H132Z','#7a4fc4')
s.rect(-2,BY-18,326,11,GOLD); s.rect(-2,BY-10,326,3,GOLDD)
for k in range(8): x=-10+k*43; s.path(f'M{x} -2h43V34q-21 34 -43 0Z','#9a6df5' if k%2 else VIO); s.path(f'M{x} 34q21 34 43 0',stroke=GOLD,sw=6); s.circle(x,40,6,GOLD)
s.rect(-2,-2,340,14,GOLD); s.rect(-2,8,340,5,GOLDD)
s.rect(320,-2,17,BY+2,GOLDD); s.rect(320,-2,10,BY+2,GOLD); s.rect(322,-2,3,BY,'#ffe59a'); s.rect(312,BY-6,33,12,GOLDD,r=4); s.rect(312,BY-8,33,9,GOLD,r=4)

# ================================================================== side wall below the stairs: a dim corner for a spy
zig=f'M-2 {SY}H{SX}'+''.join(f'V{SY+RISE*i}H{SX+RUN*i}' for i in range(1,N))+f'V{FL}H-2Z'
s.path(zig,s.grad('#4a1434','#6b2040','#7c2844'))
sl=RISE/RUN; LOW=lambda x,d: SY+RISE+d+(x-SX)*sl
for x in range(722,1000,112): s.path(f'M{x} {FL-18}V{f1(LOW(x,46))}L{x+88} {f1(LOW(x+88,46))}V{FL-18}Z',stroke='#944058',sw=5)
s.ellipse(330,700,520,330,glow('#ff8a4a',.62))
for i in range(1,N): x0,x1,y=tread(i); s.rect(x0-4,y,RUN+8,9,CREAM,r=3); s.rect(x0-4,y+7,RUN+8,4,'#c98a5a')
xe=SX+(FL-14-SY-RISE-16)/sl; s.poly([(SX+4,LOW(SX+4,16)),(xe,FL-14),(xe-15,FL-14),(SX+4,LOW(SX+4,27))],GOLD)
s.rect(-2,SY,SX+6,34,CREAM); s.rect(-2,SY+22,SX+6,12,'#d99a62'); s.rect(-2,SY+34,SX+6,6,'#2f0c26',opacity=.6)
for x in range(10,SX,38): s.circle(x,SY+13,5,GOLD)
s.rect(-2,FL-14,SX+RUN*(N-1)+2,14,'#4a1434')

# ================================================================== lids, trays and waiters
s.defs.append('<g id="rw1-dome"><path d="M-58 0C-58 -74 58 -74 58 0Z" fill="#ebe7fc"/><path d="M14 -55C44 -48 58 -26 58 0H-30C12 -4 32 -26 14 -55Z" fill="#bcb3e0"/><path d="M45 -31C55 -20 58 -10 58 0H36C47 -8 49 -20 45 -31Z" fill="#9287c6"/><path d="M-45 -13C-41 -33 -29 -44 -13 -48" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round"/><rect x="-9" y="-66" width="18" height="12" rx="4" fill="#d99a1c"/><circle cx="0" cy="-70" r="9.500" fill="#ffd000"/><circle cx="-3" cy="-73" r="3" fill="#fff3b0"/><rect x="-63" y="-6" width="126" height="9" rx="4.500" fill="#f7f5ff"/><path d="M4 -6H58.500a4.500 4.500 0 0 1 0 9H-8Z" fill="#a79dd2"/><circle cx="1" cy="-27" r="14" fill="#c07a08"/><circle cx="-.500" cy="-28.500" r="12.500" fill="#ffd000"/><path d="M-.500 -36.500a5 5 0 0 1 3 9l2.200 8.500h-10.400l2.200 -8.500a5 5 0 0 1 3 -9Z" fill="#4a1426"/></g>')
s.defs.append('<g id="rw1-tray"><rect x="-70" y="0" width="140" height="10" rx="5" fill="#6a5fa6"/><rect x="-70" y="0" width="140" height="5.500" rx="2.700" fill="#d8d2f3"/></g>')
s.defs.append('<g id="rw1-shoe"><path d="M-12 -15H8C10 -8 26 -9 30 2V4H-13Z" fill="#1d1238"/><rect x="-13" y="1" width="43" height="5" rx="2.500" fill="#0f0824"/><path d="M8 -9C12 -6 18 -5 22 -3" fill="none" stroke="#7a69b0" stroke-width="3" stroke-linecap="round"/></g>')
HAIR={'short':'M-24 -212C-34 -250 -10 -266 10 -264C32 -262 40 -246 34 -230C26 -240 10 -238 -4 -238C-10 -234 -12 -224 -14 -212Z','slick':'M-24 -210C-34 -248 -12 -262 8 -262C28 -262 38 -250 34 -236C22 -246 6 -246 -6 -240C-12 -232 -12 -222 -13 -210Z','bun':'M-24 -212C-34 -250 -10 -264 10 -262C32 -260 38 -244 33 -232C20 -242 4 -240 -8 -232C-12 -226 -13 -220 -14 -212Z','pony':'M-24 -214C-34 -250 -10 -264 10 -262C32 -260 38 -244 33 -230C22 -244 2 -242 -10 -230C-13 -224 -13 -220 -14 -212Z','long':'M-26 -206C-36 -250 -10 -266 10 -264C32 -262 40 -244 34 -228C20 -242 4 -240 -8 -230C-12 -222 -13 -216 -14 -206Z','bob':'M-30 -196C-40 -244 -14 -268 8 -266C34 -264 42 -242 34 -226C24 -240 6 -242 -8 -230C-10 -216 -6 -206 -8 -194C-14 -186 -26 -188 -30 -196Z','flat':'M-24 -212C-28 -228 -28 -246 -24 -262C-8 -268 24 -268 36 -262C38 -250 36 -240 33 -232C20 -242 4 -242 -8 -236C-12 -228 -13 -220 -14 -212Z','afro':'M-22 -222C-26 -244 -8 -258 8 -258C26 -258 36 -244 33 -230C22 -240 4 -240 -8 -232C-12 -226 -14 -222 -16 -216Z','bald':'M-24 -208C-34 -222 -30 -240 -18 -240C-12 -234 -14 -222 -13 -208C-16 -202 -22 -203 -24 -208Z'}
def sleeve(p,shade='#c9bfe8',w=21): bent(p,w,shade); bent([(a-1.5,b-2.5) for a,b in p],w-6,'#ffffff')
def waiter(x,y,d,pose,skin,hair,style,col,tray='up',k=1,near_leg=0,extra=(),arm='back',lid=True):
    """x,y = the tread under the back foot; d = 1 walks right, -1 walks left. The light always comes from the top left."""
    flip=d<0; q=not flip; sk2=darken(skin,.18); c2=darken(col,.25); ap=mix(col,'#1d1238',.24); ap2=mix(col,'#1d1238',.42)
    hip,kb,fb,kf,ff,drop={'up':((0,-108),(-20,-56),(-20,-13),(36,-86),(33,-53),0),'down':((2,-98),(14,-54),(-18,-13),(28,-40),(38,27),8),'walk':((0,-106),(-6,-56),(-32,-18),(24,-60),(30,-13),0),'stand':((0,-106),(-10,-60),(-12,-13),(12,-60),(12,-13),0)}[pose]
    with s.at(x,y,k,flip=flip):
        up=lambda f: (s.raw(f'<g transform="translate(0 {drop})">'),f(),s.raw('</g>')) if drop else f()
        def behind():
            if arm=='back': sleeve([(-14,-164),(-42,-134),(-26,-114)],'#b9aede',19)
            if tray=='up': sleeve([(14,-166),(52,-150),(48,-232)]); s.rect(36,-240,25,10,col,r=4); s.path('M38 -240C37 -250 32 -254 26 -259H72C66 -254 61 -249 59 -240Z',skin); s.path('M59 -240C61 -249 66 -254 72 -259H56C52 -252 50 -247 50 -240Z',sk2)
            if tray=='serve': sleeve([(12,-164),(38,-134),(78,-146)]); s.circle(88,-147,10,sk2)
        up(behind)
        for (kn,ft),qq in (((kb,fb),(kf,ff)) if near_leg else ((kf,ff),(kb,fb))):
            fr=near_leg==(kn==kf); w=TROU if fr else darken(TROU,.35)
            s.raw(f'<use href="#rw1-shoe" transform="translate({ft[0]-1} {ft[1]+9})'+(' rotate(-18)' if pose=='walk' and ft==fb else '')+'"/>') if False else None
        legs=[(kb,fb),(kf,ff)] if near_leg else [(kf,ff),(kb,fb)]
        for z,(kn,ft) in enumerate(legs):
            s.raw(f'<use href="#rw1-shoe" transform="translate({ft[0]-1} {ft[1]+9})'+(' rotate(-18)' if (pose=='walk' and ft==fb) else '')+'"/>')
            bent([(hip[0]+(4 if kn==kf else -4),hip[1]),kn,ft],23,TROU if z else darken(TROU,.35))
        def figure():
            s.rect(-7,-200,20,30,sk2,r=8)
            s.path('M-13 -184C-26 -183 -32 -174 -31 -158L-25 -100H27L32 -156C33 -174 28 -183 17 -184L9 -178Z','#ffffff')
            s.path('M-13 -184C-26 -183 -32 -174 -31 -158L-25 -100H27L32 -156C33 -174 29 -182 20 -184L10 -146L-4 -184Z',col)
            s.path('M20 -184C29 -182 33 -174 32 -156L27 -100H4C16 -118 20 -150 15 -165Z' if q else 'M-13 -184C-26 -183 -32 -174 -31 -158L-25 -100H-4C-15 -120 -18 -150 -10 -184Z',c2)
            for by in (-138,-122): s.circle(11,by,3.6,YEL)
            s.path('M8 -178L-6 -187V-169ZM8 -178L22 -187V-169Z',COR); s.circle(8,-178,4.5,'#c93a22')
            a,sh={'up':('M-26 -112H28C40 -104 52 -92 54 -78L48 -46C30 -40 -10 -36 -34 -40C-32 -70 -30 -92 -26 -112Z','M54 -78L48 -46C38 -42 24 -40 10 -39C28 -56 34 -84 28 -112C40 -104 52 -92 54 -78Z' if q else 'M-26 -112H-8C-16 -88 -20 -62 -18 -38.500L-34 -40C-32 -70 -30 -92 -26 -112Z'),
                  'down':('M-26 -112H28C38 -92 46 -66 46 -44C28 -34 -8 -34 -28 -42C-30 -70 -30 -92 -26 -112Z','M28 -112C38 -92 46 -66 46 -44C38 -40 28 -38 16 -37C28 -60 28 -90 20 -112Z' if q else 'M-26 -112H-8C-15 -88 -17 -62 -14 -38L-28 -42C-30 -70 -30 -92 -26 -112Z')}.get(pose,('M-26 -112H28C34 -90 38 -66 38 -44C20 -36 -14 -36 -34 -44C-32 -70 -30 -92 -26 -112Z','M28 -112C34 -90 38 -66 38 -44C30 -40 22 -39 12 -38C24 -60 26 -90 18 -112Z' if q else 'M-26 -112H-8C-15 -88 -19 -62 -18 -39.500L-34 -44C-32 -70 -30 -92 -26 -112Z'))
            s.path(a,ap); s.path(sh,ap2); s.rect(-27,-117,56,11,lighten(col,.25),r=4)
            if style=='afro': s.circle(2,-230,37,hair); s.circle(-24,-212,17,hair)
            if style=='pony': s.path('M-14 -244C-46 -262 -66 -226 -52 -186C-46 -200 -38 -208 -20 -212Z',hair)
            if style=='long': s.path('M-20 -250C-46 -240 -46 -196 -39 -172Q-22 -158 -3 -170L0 -240Z',hair)
            s.path('M-22 -222C-22 -246 -8 -254 6 -254C24 -254 33 -240 33 -221C33 -200 21 -188 9 -188C-8 -188 -22 -200 -22 -222Z',skin)
            s.path('M33 -221C33 -200 21 -188 9 -188C2 -188 -4 -190 -9 -194C10 -194 26 -206 28 -238C31 -234 33 -228 33 -221Z' if q else 'M-22 -222C-22 -200 -8 -188 9 -188C14 -188 18 -190 22 -193C2 -194 -14 -206 -15 -243C-20 -238 -22 -231 -22 -222Z',sk2)
            s.circle(-19,-216,8,skin if q else sk2); s.path('M-22 -218q4 -4 6 1',stroke=darken(skin,.35),sw=2.5)
            s.ellipse(3,-207,6,4,'#ff6f6a',opacity=.45); s.ellipse(28,-207,4,4,'#ff6f6a',opacity=.45)
            for ex in (10,25):
                if 'wink' in extra and ex==25: s.path('M20 -220q5 -6 10 0',stroke=NIGHT,sw=3.6); continue
                s.ellipse(ex,-221,3.8,5.2,NIGHT); s.circle(ex-1.2,-223,1.5,'#ffffff')
            s.path('M5 -231q5 -4 10 -1M22 -232q4 -2 8 1',stroke=darken(hair,.3) if style!='bald' else '#b9aed6',sw=3.4); s.path('M18 -217q6 5 -1 7',stroke=darken(skin,.3),sw=3)
            if 'beard' in extra: s.path('M-20 -214C-20 -196 -8 -184 9 -184C24 -184 33 -198 33 -214C30 -204 26 -200 24 -200Q16 -194 8 -200C0 -200 -12 -204 -14 -218Z',hair); s.path('M9 -203q8 6 16 0',stroke='#7a1f3a',sw=3.4)
            elif 'stache' in extra: s.path('M16 -206C10 -212 4 -206 -2 -210C0 -200 10 -198 17 -203C23 -198 32 -200 33 -210C28 -206 22 -212 16 -206Z',hair); s.path('M12 -198q5 4 10 0',stroke='#7a1f3a',sw=3)
            elif 'grin' in extra: s.path('M6 -206H27Q24 -192 16 -192T6 -206Z','#7a1f3a'); s.path('M7.500 -206H26L25 -202H9Z','#ffffff')
            else: s.path('M7 -205q9 9 19 -1',stroke='#7a1f3a',sw=3.6)
            if style=='bun': s.circle(-14,-262,15,hair); s.path('M-25 -258a15 15 0 0 0 24 3a16 16 0 0 1 -24 -3Z',darken(hair,.25))
            s.path(HAIR[style],hair)
            if 'glasses' in extra: s.circle(9,-220,9.5,'none',stroke=YEL,sw=3.2); s.circle(27,-220,8,'none',stroke=YEL,sw=3.2); s.path('M0 -222L-16 -220',stroke=YEL,sw=3.2)
            if arm=='napkin': s.path('M-12 -124H26C28 -106 24 -92 26 -76L-14 -72C-10 -92 -14 -106 -12 -124Z','#ffffff'); s.path('M-12 -124H-2C0 -104 -4 -90 -2 -73L-14 -72C-10 -92 -14 -106 -12 -124Z' if not q else 'M14 -124H26C28 -106 24 -92 26 -76L12 -74.500C16 -92 12 -106 14 -124Z','#d9d0f2'); sleeve([(-16,-162),(-32,-126),(14,-124)]); s.circle(22,-125,9,skin)
            if arm=='lid': sleeve([(-16,-164),(-36,-214),(-12,-286)],'#c9bfe8',20); s.circle(-9,-294,10,skin)
            if tray=='serve': sleeve([(-10,-162),(24,-122),(74,-138)]); s.circle(84,-139,10,skin)
        up(figure)
    tx,ty=(44,-268) if tray=='up' else (118,-158)
    X,Y=x+d*tx*k,y+(ty+drop)*k; use('tray',X,Y,k)
    if lid: use('dome',X,Y,k)
    return X,Y
def near(i): x0,_,y=tread(i); return x0+RUN/2-20+DX*.22, y+DY*.22
def far(i): x0,_,y=tread(i); return x0+RUN/2+20+DX*.74, y+DY*.74
S=SKIN
def open_lid(x,y,d,k=1):
    """the reader sees it: nothing on the plate. The lid tips up at the back of the walker."""
    s.raw(f'<g transform="translate({f1(x)} {f1(y)}) scale({-k if d<0 else k} {k})">')
    s.ellipse(0,0,64,13,'#8f84c2'); s.ellipse(0,-2,62,12,'#f4f1ff'); s.ellipse(2,-2,44,7.5,'#cfc7ee'); s.path('M-30 -3q12 -5 30 -5',stroke='#ffffff',sw=3)
    s.raw('</g>')
    a=24; ca,sa=math.cos(math.radians(a)),math.sin(math.radians(a))
    px,py=x+d*60*k,y-6*k                                                   # hinge: the front rim
    cx,cy=px-d*60*ca*k,py-60*sa*k
    s.raw(f'<g transform="translate({f1(cx)} {f1(cy)}) rotate({a*d}) scale({k})">'); s.ellipse(0,0,59,11,'#6a5fa6'); s.raw('<use href="#rw1-dome"/>'); s.ellipse(0,2,56,8,'#7d72b8'); s.raw('</g>')
    for q,(r0,r1) in ((-150,(78,96)),(-172,(76,92)),(-128,(86,100))):
        ang=math.radians(q); X0,Y0=x+d*r0*math.cos(ang)*k,y+4+r0*math.sin(ang)*.55*k
waiter(KX+100,FLB+34,1,'walk',S[3],'#1d1020','flat',TEA,arm='napkin',extra=('grin',))
waiter(*far(3),1,'down',S[1],'#c8401f','long',TEA,arm='back')
X,Y=waiter(*far(10),1,'down',S[2],'#3b1d2e','slick',TEA,arm='lid',lid=False,extra=('stache',)); open_lid(X,Y,1)
waiter(SX-14,SY-34,-1,'stand',S[0],'#2a1430','short',VIO,tray='serve')
waiter(*near(3),-1,'up',S[4],'#2a1430','pony',VIO,arm='napkin')
waiter(*near(7),-1,'up',S[3],'#1d1020','afro',VIO,extra=('grin',),near_leg=1)
X,Y=waiter(*near(10),-1,'up',S[1],'#efe9ff','bald',VIO,extra=('glasses','wink'),arm='lid',lid=False); open_lid(X,Y,-1)
waiter(1262,FL-22,-1,'walk',S[2],'#7a3a1c','bun',VIO,extra=('grin',),arm='napkin',near_leg=1)

# ================================================================== signs
def board(x,y,w,h,col,text,size,side):
    """hanging sign with an arrow: side 'L' points left, 'D' points down"""
    dk=darken(col,.32)
    if side=='L': shape=lambda a,b:f'M{x-w/2+a} {y-h/2+b}H{x+w/2-10+a}a10 10 0 0 1 10 10V{y+h/2-10+b}a10 10 0 0 1 -10 10H{x-w/2+a}L{x-w/2-h*.52+a} {y+b}Z'
    else: shape=lambda a,b:f'M{x-w/2+10+a} {y-h/2+b}H{x+w/2-10+a}a10 10 0 0 1 10 10V{y+h/2-10+b}a10 10 0 0 1 -10 10H{x+34+a}L{x+a} {y+h/2+30+b}L{x-34+a} {y+h/2+b}H{x-w/2+10+a}a10 10 0 0 1 -10 -10V{y-h/2+10+b}a10 10 0 0 1 10 -10Z'
    s.path(shape(6,11),'#5e1a38',opacity=.45); s.path(shape(0,5),dk); s.path(shape(0,0),col,GOLD,6)
    s.label(x-(6 if side=='L' else 0),y,text,size=size,color='#ffffff')
SGX,SGY=974,72
for x in (SGX-92,SGX+104): s.path(f'M{x} -4V{SGY-34}',stroke=GOLDD,sw=7); s.path(f'M{x-1.5} -4V{SGY-34}',stroke=GOLD,sw=3); s.circle(x,SGY-34,8,GOLD)
board(SGX,SGY,250,64,VIO,'To the table',38,'L')
board(1450,414,262,56,TED,'To the kitchen',36,'D')
# the one fake the reader is told about
# a wall lamp between the signs
s.raw('<g transform="translate(-14 -10)">'); s.circle(985,214,120,glow('#ffe08a',.75)); s.path('M985 262C985 240 950 250 950 226M985 262C985 240 1020 250 1020 226M985 262V216',stroke=GOLDD,sw=8); s.path('M984 260C984 240 949 250 949 226M984 260C984 240 1019 250 1019 226M984 260V216',stroke=GOLD,sw=5); s.path('M985 256l15 14l-15 22l-15 -22Z',GOLD); s.path('M985 256l15 14l-15 22Z',GOLDD)
for x,y in ((950,222),(985,212),(1020,222)): s.rect(x-10,y-2,20,7,GOLD,r=3); s.rect(x-6,y-28,12,28,'#fff6e0',r=2); s.rect(x+1,y-28,5,28,'#ecd3b8',r=2); s.path(f'M{x} {y-54}C{x+11} {y-42} {x+8} {y-31} {x} {y-30}C{x-8} {y-31} {x-11} {y-42} {x} {y-54}Z','#ffb01f'); s.path(f'M{x} {y-45}C{x+5} {y-39} {x+4} {y-33} {x} {y-32}C{x-4} {y-33} {x-5} {y-39} {x} {y-45}Z','#fff6c0')
s.raw('</g>')
for a,b,x,y in ((962,992,966,392),(1078,1108,1118,384)): s.poly([(a+3,346),(b+3,346),(x+3,y+7)],'#5e1a38',opacity=.4)
s.rect(916,309,236,58,'#5e1a38',r=29,opacity=.4)
for a,b,x,y in ((962,992,966,392),(1078,1108,1118,384)): s.poly([(a,346),(b,346),(x,y)],YEL)
s.tag(1032,330,'Fake: empty',fill=YEL,size=38,color=INK,pad=20,shadow=0)

# ================================================================== a cat in evening dress, hoping for fish
def cat(x,y,k):
    K,W='#33204d','#fff6e6'
    s.ellipse(x+4,y+3,66*k,11*k,'#a8452a',opacity=.5)
    with s.at(x,y,k):
        s.path('M40 -6C78 -2 86 -40 70 -62C63 -71 52 -64 58 -54C66 -40 62 -24 38 -24Z',K)
        s.path('M-46 0C-56 -44 -34 -92 0 -92S56 -44 48 0Z',K); s.path('M20 -84C44 -66 54 -34 48 0H22C36 -28 36 -58 20 -84Z','#1f1238')
        s.path('M-26 0C-32 -40 -22 -74 -6 -80C12 -74 18 -40 12 0Z',W); s.ellipse(-26,-2,17,9,W); s.ellipse(14,-2,17,9,W); s.ellipse(14,-1,17,8,'#e3d6ee')
        s.path('M-48 -112L-46 -162L-16 -142H6L34 -164L40 -114C44 -84 22 -68 -4 -68S-52 -84 -48 -112Z',K); s.path('M34 -164L40 -114C44 -84 22 -68 -4 -68C24 -78 32 -110 20 -152Z','#1f1238')
        s.path('M-41 -130L-40 -150L-26 -140Z',COR); s.path('M22 -142L33 -152L34 -132Z',COR)
        s.path('M-24 -84C-26 -98 -12 -106 -4 -112C4 -106 18 -98 14 -84C8 -72 -18 -72 -24 -84Z',W)
        for ex in (-25,16): s.ellipse(ex,-117,10.5,12,YEL); s.ellipse(ex+1.5,-121,4.6,7.500,NIGHT); s.circle(ex,-124,2.2,'#ffffff')
        s.path('M-9 -102h10l-5 6Z',COR); s.path('M-4 -96v4q-7 7 -13 2M-4 -92q7 7 13 2',stroke=K,sw=3)
        s.path('M-30 -92L-56 -98M-30 -86L-56 -84M20 -92L46 -98M20 -86L46 -84',stroke='#ffffff',sw=2.6)
        s.path('M-5 -64L-28 -78V-50ZM-5 -64L18 -78V-50Z',COR); s.circle(-5,-64,6,'#c93a22')
cat(1524,976,.84)

# ================================================================== Chip's corner
CX,CY,CS=226,748,292; YC='#ffcf14'
def loc(x,y): return CX+x*CS/200,CY+y*CS/200
G1,G2,G3='#1f9d6b','#37c17c','#12735a'
s.chip(CX,CY,CS,arms=False,color=YC,mood='happy',look=(7,-6),shadow=False)
with s.at(CX,CY,CS/200): s.path('M10 -46q14 -9 27 -2',stroke=NIGHT,sw=5); s.path('M-36 -44q12 -6 24 -2',stroke=NIGHT,sw=5)
with s.at(CX,CY,CS/200,-4):                                              # a hat to hide under
    s.ellipse(3,-92,128,20,'#a8602c'); s.ellipse(0,-97,126,19,'#e3a35a'); s.path('M-74 -100C-80 -164 -52 -178 -20 -166Q0 -156 20 -166C52 -178 80 -164 74 -100Q0 -84 -74 -100Z','#eeb56c'); s.path('M20 -166C52 -178 80 -164 74 -100Q52 -95 30 -93C44 -120 40 -148 20 -166Z','#c9823f'); s.path('M-75 -116Q0 -98 75 -116L74 -98Q0 -82 -74 -98Z','#7a2038'); s.path('M-58 -148Q-54 -162 -40 -163',stroke='#ffe0ae',sw=7)
HL=(60,657)
def fist(x,y,rot=0,flip=False):
    """white glove with curled fingers"""
    with s.at(x,y,CS/200*1.06,rot,flip):
        s.path('M-17 -4C-17 -16 -8 -19 2 -18C13 -18 19 -10 18 1C18 12 10 18 -1 18C-12 18 -18 9 -17 -4Z','#ffffff'); s.path('M18 1C18 12 10 18 -1 18C-7 18 -12 15 -14 11C-4 14 10 10 14 -8C17 -5 18 -2 18 1Z','#d9d3ee'); s.path('M-15 -5H2M-16 3H1M-13 11H0',stroke='#b9aedd',sw=2.6); s.path('M4 -17C12 -12 10 -4 3 -3',stroke='#b9aedd',sw=2.6)
def arm(p,b,e): s.path(f'M{f1(p[0])} {f1(p[1])}Q{f1(b[0])} {f1(b[1])} {f1(e[0])} {f1(e[1])}',stroke=darken(YC,.13),sw=17*CS/200)
arm(loc(-96,18),(14,744),HL); fist(*HL,-70)                            # one hand pulls the brim down
def bigleaf(x,y,ang,L,w,col):
    """a broad shiny leaf: stalk end at x,y, half in shade, with veins"""
    with s.at(x,y,1,-ang):
        up=f'M0 0C{f1(L*.22)} {f1(-w*1.15)} {f1(L*.72)} {f1(-w)} {L} 0'; lo=f'C{f1(L*.72)} {f1(w)} {f1(L*.22)} {f1(w*1.15)} 0 0Z'; s.path(up+lo,col); s.path(f'M0 0Q{f1(L*.5)} {f1(-w*.08)} {L} 0'+lo,darken(col,.24)); s.path(f'M-26 0H0Q{f1(L*.5)} {f1(-w*.08)} {f1(L*.94)} 0',stroke=lighten(col,.42),sw=4.5)
        for u in (.24,.42,.60): s.path(f'M{f1(L*u)} {f1(-w*.05)}Q{f1(L*(u+.10))} {f1(-w*.34)} {f1(L*(u+.17))} {f1(-w*.52)}M{f1(L*u)} {f1(-w*.05)}Q{f1(L*(u+.10))} {f1(w*.30)} {f1(L*(u+.17))} {f1(w*.50)}',stroke=lighten(col,.18),sw=3)
for q in ((-8,800,66,150,46,G3),(20,872,96,170,48,G1),(40,884,52,176,50,G2),(-6,884,122,150,46,G2),(66,900,18,150,40,G3),(16,906,40,150,42,G1)): bigleaf(*q)
# table
TY,TF=890,934
quad([(-4,TY),(1058,TY),(996,TF),(-4,TF)],'#ff9a86'); quad([(996,TF),(1058,TY),(1058,990),(996,1032)],'#a8303f'); s.rect(-4,TF,1000,122,'#e2494f'); s.rect(-4,TF,1000,7,'#ffc9b8')
for k in range(13): x=-20+k*78.2; s.path(f'M{f1(x)} {TF+5}h78.200v12q-39 42 -78.200 0Z','#ff7468' if k%2 else '#ffd9c4')
# folded strip of paper, one bar for every trip: violet up, teal down
PX,PW,PN,PB,PH=374,78,8,966,122; LG=26            # LG: extra width of the last panel
CLUE='VTTVVTV'                                                        # the small pattern that gives the meal away
SEQ='VTVV'+CLUE+'VVTVVV'
s.poly([(PX-6,PB-6)]+[(PX+PW*k+10+(LG if k==PN else 0),PB+(8 if k%2==0 else -8)) for k in range(PN+1)]+[(PX+PW*PN+LG+24,PB-20),(PX,PB-24)],'#7a1f38',opacity=.45)
YB=lambda x: (lambda u: PB-(16*(u%1) if int(u)%2==0 else 16*(1-u%1)))((x-PX)/PW)
for k in range(PN):
    x0,x1=PX+PW*k,PX+PW*(k+1)+(LG if k==PN-1 else 0); a,b=(0,16) if k%2==0 else (16,0)
    s.poly([(x0,PB-a),(x1,PB-b),(x1,PB-b-PH),(x0,PB-a-PH)],'#fffaf0' if k%2==0 else '#f4e0c6')
    s.poly([(x0,PB-a-PH/2-1.5),(x1,PB-b-PH/2-1.5),(x1,PB-b-PH/2+1.5),(x0,PB-a-PH/2+1.5)],'#c9a58a')
def bar(x,y,up,h,w): s.rect(x-w/2,y-h if up else y,w,h,VIO if up else TEA,r=w*.26); s.rect(x+w*.16,y-h if up else y,w*.34,h,VID if up else TED,r=w*.2)
BX=lambda j: PX+70+27.2*j
xl=PX+PW*(PN-1)+(PW+LG)/2
for w,q,dy in (('up',VID,-29),('down',TED,29)): s.raw(f'<g transform="translate({xl} {PB-PH/2-8+dy}) skewY(8.7)">'); s.label(0,0,w,size=34,color=q,weight=800); s.raw('</g>')
for j,q in enumerate(SEQ): bar(BX(j),YB(BX(j))-PH/2,q=='V',40,15)
def loop(cx,cy,rx,ry,w=7):
    """a quick loop with the red pencil, nearly a rounded box"""
    p=[(.30,-1.04),(-.55,-1.10),(-1,-.86),(-1.05,.1),(-.96,.92),(-.2,1.06),(.62,1.0),(1.0,.86),(1.05,-.05),(.98,-.86),(.5,-.98),(.02,-.92)]
    q=[(cx+a*rx,cy+b*ry) for a,b in p]; d=f'M{f1(q[0][0])} {f1(q[0][1])}'
    for i in range(len(q)-1):
        p0,p1,p2,p3=q[max(i-1,0)],q[i],q[i+1],q[min(i+2,len(q)-1)]; d+=f'C{f1(p1[0]+(p2[0]-p0[0])/6)} {f1(p1[1]+(p2[1]-p0[1])/6)} {f1(p2[0]-(p3[0]-p1[0])/6)} {f1(p2[1]-(p3[1]-p1[1])/6)} {f1(p2[0])} {f1(p2[1])}'
    s.path(d,stroke='#ff3d2e',sw=w)
xm=(BX(4)+BX(10))/2+2; loop(xm,PB-8-PH/2+1,92.5,57)
# thought bubble: three meals and the pattern that belongs to each
BLX,BLY,BLW,BLH=594,714,336,196
for (x,y,r) in ((411,662,15),(394,696,10)): s.circle(x+4,y+7,r,'#2f0c26',opacity=.45); s.circle(x,y,r,'#ffffff')
s.rect(BLX-BLW/2+6,BLY-BLH/2+10,BLW,BLH,'#2f0c26',r=40,opacity=.45); s.rect(BLX-BLW/2,BLY-BLH/2,BLW,BLH,'#ffffff',r=40)
s.label(BLX,BLY-71,'Which meal is it?',size=37,color=INK)
for k,(m,pt) in enumerate((('sushi','VTVVVTV'),('pizza',CLUE),('spaghetti','TVVTVVV'))):
    x=BLX-104+k*104; s.prop(m,x,BLY+8,74)
    for j,q in enumerate(pt): bar(x-36+j*12,BLY+66,q=='V',17,8.5)
loop(BLX,BLY+27,50,60,6)
# the other hand draws
HR=(412,890); arm(loc(96,18),(446,812),HR)
with s.at(HR[0]-2,HR[1]+6,1,28): s.rect(-9,-62,18,92,'#ff3d2e',r=3); s.rect(2,-62,7,92,'#c42a24',r=2); s.rect(-9,-74,18,16,'#ffb0c0',r=5); s.rect(-9,-62,18,8,'#d9d0f2'); s.poly([(-9,30),(9,30),(0,56)],'#ffe0b0'); s.poly([(-3.5,46),(3.5,46),(0,56)],'#ff3d2e')
fist(*HR,8)
s.save(f'/home/user/sky-book/art/{KEY}.svg')
