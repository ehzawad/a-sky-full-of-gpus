import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import numpy as np
# The Guessing Machine at a fairground: a photo of a dog goes in, the word "cat" comes out, the mistake meter is in the red,
# and Chip (with helper arms) gives many knobs a tiny turn before the machine tries again.
s=Scene('primer-network','lime-pop',title='A neural network is a wall of knobs',
  desc='A giant blue fairground machine is covered in colorful knobs: a photo of a dog slides in on the left, a card reading cat with a red cross comes out on the right, and Chip, on a ladder, turns seven knobs a little with two arms and five helper arms.')
c=s.c; R=random.Random(5)
PINK,BLUE,AMBER,YEL='#ff4f79','#2b7fff','#ffb000','#ffe95c'
CASE,NAVY,DEEP,CREAM,RED='#2b7fff','#14235f','#0a1340','#f8ffe8','#e3203f'
KC=[PINK,AMBER,CREAM,'#a8ec3c','#21d0b8','#63b3ff','#ff8a3d','#a978ff']
rad=math.radians
def P(x,y,r,a): return x+r*math.sin(rad(a)), y-r*math.cos(rad(a))      # clock angle: 0 = up, grows clockwise

# ------------------------------------------------------------------ helpers
def rr(x,y,w,h,r,n=7):
    pts=[]
    for cx,cy,a0 in ((x+r,y+r,180),(x+w-r,y+r,270),(x+w-r,y+h-r,0),(x+r,y+h-r,90)):
        for i in range(n+1): a=rad(a0+90*i/n); pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return pts
def extrude(pts,dx,dy,top,mid,side):
    """side faces of a box seen a little from the right and from above"""
    bins={top:'',mid:'',side:''}
    for (ax,ay),(bx,by) in zip(pts,pts[1:]+pts[:1]):
        ex,ey=bx-ax,by-ay; L=math.hypot(ex,ey)
        if L<.01: continue
        nx,ny=ey/L,-ex/L
        if nx*dx+ny*dy<=0: continue
        k=top if ny<-.72 else (side if nx>.72 else mid)
        bins[k]+=f'M{f1(ax)} {f1(ay)}L{f1(ax+dx)} {f1(ay+dy)}L{f1(bx+dx)} {f1(by+dy)}L{f1(bx)} {f1(by)}Z'
    for k,d in bins.items():
        if d: s.path(d,k,stroke=k,sw=1.2)
def box(x,y,w,h,r,col,dx=36,dy=-26):
    extrude(rr(x,y,w,h,r),dx,dy,lighten(col,.38),darken(col,.12),darken(col,.42)); s.rect(x,y,w,h,col,r=r)
def cog(x,y,r,n,inner): return [(x+(r if i%2==0 else r*inner)*math.cos(math.pi*i/n),y+(r if i%2==0 else r*inner)*math.sin(math.pi*i/n)) for i in range(2*n)]
def ticks(x,y,r,a0,a1,step,col,sw):
    d=''
    for a in range(a0,a1+1,step): p,q=P(x,y,r*1.1,a),P(x,y,r*1.19,a); d+=f'M{f1(p[0])} {f1(p[1])}L{f1(q[0])} {f1(q[1])}'
    s.path(d,stroke=col,sw=sw)
def knob(x,y,r,col,ang,style='cap',marks=True):
    """an ordinary knob on the wall"""
    dk=darken(col,.36); pc=NIGHT if lum(col)>.34 else '#ffffff'
    s.circle(x+r*.12,y+r*.2,r*1.02,DEEP,opacity=.55)
    if r>=22 and marks: ticks(x,y,r,-135,135,45 if r<30 else 27,'#8fb4ff',max(2.4,r*.06))
    if style=='knurl': s.poly(cog(x,y,r,14,.9),dk,stroke=dk,sw=2)
    else: s.circle(x,y,r,dk)
    s.circle(x-r*.03,y-r*.06,r*.84,col)
    if style=='bar':
        with s.at(x,y,1,ang): s.rect(-r*.2+r*.06,-r*.78+r*.08,r*.4,r*1.56,dk,r=r*.2); s.rect(-r*.2,-r*.78,r*.4,r*1.56,lighten(col,.22),r=r*.2); s.line(0,-r*.62,0,-r*.2,pc,r*.13)
    else: s.line(*P(x,y,r*.18,ang),*P(x,y,r*.66,ang),pc,max(3,r*.2))
    if r>=15: s.path(f'M{f1(x-r*.64)} {f1(y-r*.24)}A{f1(r*.68)} {f1(r*.68)} 0 0 1 {f1(x-r*.2)} {f1(y-r*.68)}',stroke=lighten(col,.6),sw=max(2.4,r*.1))
def dial(x,y,r,ang,col):
    s.circle(x+r*.1,y+r*.17,r*1.02,DEEP,opacity=.55); s.circle(x,y,r,darken(col,.1)); s.circle(x,y,r*.82,CREAM); d=''
    for a in range(-120,121,40): p,q=P(x,y,r*.56,a),P(x,y,r*.72,a); d+=f'M{f1(p[0])} {f1(p[1])}L{f1(q[0])} {f1(q[1])}'
    s.path(d,stroke='#5a6aa8',sw=max(2,r*.07)); s.line(x,y,*P(x,y,r*.6,ang),PINK,r*.13); s.circle(x,y,r*.17,NIGHT)
def lamp(x,y,r,col): s.circle(x,y,r*1.75,col,opacity=.26); s.circle(x,y,r,col); s.circle(x-r*.3,y-r*.34,r*.3,'#ffffff',opacity=.9)
def turnknob(x,y,r,col,old,new):
    """a knob being turned a little: dark print = pointer before, bright pointer = now, pale fan and arrow = the tiny turn between them"""
    dk=darken(col,.40); sg=1 if new>old else -1; X,Y,Q=x-r*.02,y-r*.05,r*.84
    s.circle(x+r*.08,y+r*.15,r*1.05,DEEP,opacity=.6); ticks(x,y,r,-150,150,20,'#bcd3ff',r*.05); s.poly(cog(x,y,r,26,.945),dk,stroke=dk,sw=3)
    s.circle(X,Y,Q,col); e=(X+Q*math.cos(rad(142)),Y+Q*math.sin(rad(142))); f=(X+Q*math.cos(rad(-8)),Y+Q*math.sin(rad(-8)))
    s.path(f'M{f1(f[0])} {f1(f[1])}A{f1(Q)} {f1(Q)} 0 0 1 {f1(e[0])} {f1(e[1])}A{f1(Q*1.32)} {f1(Q*1.32)} 0 0 0 {f1(f[0])} {f1(f[1])}Z',darken(col,.17))
    a,b=sorted((old,new)); i0,i1,o0,o1=P(X,Y,r*.2,a),P(X,Y,r*.2,b),P(X,Y,r*.72,a),P(X,Y,r*.72,b)
    s.path(f'M{f1(i0[0])} {f1(i0[1])}L{f1(o0[0])} {f1(o0[1])}A{f1(r*.72)} {f1(r*.72)} 0 0 1 {f1(o1[0])} {f1(o1[1])}L{f1(i1[0])} {f1(i1[1])}Z',lighten(col,.45))
    s.line(*P(X,Y,r*.2,old),*P(X,Y,r*.7,old),dk,r*.11); s.line(*P(X,Y,r*.2,new),*P(X,Y,r*.72,new),'#ffffff',r*.18)
    s.path(f'M{f1(x-r*.68)} {f1(y-r*.2)}A{f1(r*.7)} {f1(r*.7)} 0 0 1 {f1(x-r*.5)} {f1(y-r*.55)}',stroke=lighten(col,.65),sw=r*.09)
    q=r*1.32; a0,a1=old-10*sg,new+12*sg; p0,p1=P(x,y,q,a0),P(x,y,q,a1); h=max(15,r*.27)
    s.path(f'M{f1(p0[0])} {f1(p0[1])}A{f1(q)} {f1(q)} 0 0 {1 if sg>0 else 0} {f1(p1[0])} {f1(p1[1])}',stroke=YEL,sw=max(6,r*.11))
    s.poly([P(x,y,q,a1+sg*math.degrees(h*.95/q)),P(x,y,q-h*.62,a1-sg*2),P(x,y,q+h*.62,a1-sg*2)],YEL,stroke=YEL,sw=3)
def hose(d,w=17): s.path(d,stroke=DEEP,sw=w+8); s.path(d,stroke='#dfeaff',sw=w); s.path(d,stroke='#8fb0f5',sw=w,cap='butt',dash='4 9')
def hand(x,y,ang,k=1.28,cuff=None,thumb=1):
    """a white glove whose fingers point along ang (degrees, 0 = right, clockwise)"""
    with s.at(x,y,k,ang):
        if cuff: s.rect(-28,-13,16,26,cuff,r=5)
        for col,g in ((DEEP,2.6),('#ffffff',0)):
            s.raw(f'<g transform="rotate({12*thumb} 4 {17*thumb})">'); s.ellipse(4,17*thumb,11+g,7+g,col); s.raw('</g>')
            for dy in (-10,0,10): s.rect(4-g,dy-6-g,22+2*g,12+2*g,col,r=6+g)
            s.circle(0,0,17+g,col)
        s.path('M12 -5H22M12 5H22',stroke='#c4bbe6',sw=2.6)

# ------------------------------------------------------------------ background: fairground under a lime sky
s.sky(); s.rays(684,540,'#fdffc4',n=22,opacity=.22)
def wheel(x,y,r,rim='#c8f27a',n=10,off=0):
    s.path(f'M{x} {y}L{x-r*.8} {y+r*3.2}M{x} {y}L{x+r*.8} {y+r*3.2}',stroke='#2c9150',sw=15)
    A=[off+360*k/n for k in range(n)]; s.path(''.join(f'M{f1(x)} {f1(y)}L{f1(x+r*math.cos(rad(a)))} {f1(y+r*math.sin(rad(a)))}' for a in A),stroke=rim,sw=4,opacity=.8)
    s.circle(x,y,r,'none',stroke=rim,sw=9); s.circle(x,y,r*.84,'none',stroke=rim,sw=4)
    for i,a in enumerate(A):
        gx,gy=x+r*math.cos(rad(a)),y+r*math.sin(rad(a)); q=['#ff8fab','#ffd15c','#ffb27a','#7dbbff','#eaffc9'][i%5]
        s.path(f'M{f1(gx-19)} {f1(gy+10)}h38v9a19 15 0 0 1 -38 0Z',q); s.path(f'M{f1(gx-22)} {f1(gy+8)}a22 17 0 0 1 44 0Z',lighten(q,.42)); s.circle(gx,gy-6,5,rim)
    s.circle(x,y,17,rim); s.circle(x,y,7,'#2c9150')
wheel(106,147,123,off=18)
def tent(x,y,w,h,A='#8fd45a',B='#2f9c55'):
    n=8; e=h*.42
    for i in range(n):
        a0,a1=x-w/2+w*i/n,x-w/2+w*(i+1)/n; b0,b1=x-w*.42+w*.84*i/n,x-w*.42+w*.84*(i+1)/n; q=A if i%2 else B
        s.poly([(x,y-h),(b0,y-h+e),(b1,y-h+e)],q); s.poly([(b0,y-h+e),(b1,y-h+e),(a1,y),(a0,y)],darken(q,.10))
        s.path(f'M{f1(b0)} {f1(y-h+e-2)}H{f1(b1)}v14a{f1((b1-b0)/2)} 18 0 0 1 {f1(b0-b1)} 0Z',B if i%2 else A)
    s.line(x,y-h+4,x,y-h-22,'#2c9150',8); s.circle(x,y-h-24,12,AMBER)
tent(1492,850,440,640)
s.hills(828,c.land1,amp=22,n=4,seed=2); s.hills(868,c.land2,amp=10,n=3,seed=4)
def lights(x0,y0,x1,y1,sag,ts,seed=0):
    f=lambda t:(x0+(x1-x0)*t,y0+(y1-y0)*t+sag*4*t*(1-t)); s.path('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in (f(i/24) for i in range(25))),stroke=c.ink,sw=5)
    for i,u in enumerate(ts):
        a,b=f(u); q=[PINK,YEL,BLUE,'#ffffff','#ff8a3d'][(i+seed)%5]; s.circle(a,b+20,24,q,opacity=.22); s.rect(a-6,b-1,12,11,c.ink,r=3); s.ellipse(a,b+22,11,14,q); s.ellipse(a-4,b+17,3,5,'#ffffff',opacity=.8)
lights(-20,26,400,44,54,(.10,.22,.34,.46,.58,.70,.82)); lights(950,30,1170,70,12,(.17,.47),2); lights(1280,96,1630,10,54,(.21,.37,.53,.69,.85),1)

# ------------------------------------------------------------------ belt and photo (left)
FUR,FURD,FURL='#d9a463','#b9813f','#f6d9a8'
def dogphoto(x,y,w):
    """x,y = centre"""
    with s.at(x,y):
        h=w*1.1; a=w-26; s.rect(-w/2+7,-h/2+10,w,h,NIGHT,r=12,opacity=.25); s.rect(-w/2,-h/2,w,h,'#ffffff',r=12); cp=s.clip(f'<rect x="{f1(-a/2)}" y="{f1(-h/2+13)}" width="{f1(a)}" height="{f1(h-26)}" rx="6"/>')
        s.raw(f'<g clip-path="{cp}">'); s.rect(-a/2,-h/2,a,h,'#6fc9ff'); s.circle(-a/2,-h/2+13,46,YEL); s.path(f'M{-a/2} {h*.2}Q{-a*.1} {h*.02} {a*.2} {h*.16}T{a/2} {h*.12}V{h}H{-a/2}Z','#8fdc5a')
        s.path(f'M{-w*.27} {h*.5}C{-w*.3} {h*.2} {-w*.12} {h*.14} 0 {h*.14}S{w*.3} {h*.2} {w*.27} {h*.5}Z',FUR); s.path(f'M{-w*.2} {h*.27}Q0 {h*.36} {w*.2} {h*.27}l0 14Q0 {h*.36+16} {-w*.2} {h*.27+14}Z',PINK); s.circle(0,h*.37,10,AMBER)
        s.prop('dog-face',0,-h*.03,w*.72); s.raw('</g>')
BY=654
for x in (30,176): s.rect(x,BY+30,22,262,'#c22a5a',r=5); s.rect(x+14,BY+30,8,262,'#9a1c48',r=4)
s.rect(-40,BY,310,50,PINK,r=25); s.rect(-30,BY+7,290,8,lighten(PINK,.45),r=4)
for k in range(5): s.circle(-12+k*62,BY+29,15,'#8c1f4f'); s.circle(-12+k*62,BY+29,6,lighten(PINK,.5))
s.rect(38,BY-18,170,20,'#8c1f4f',r=7); s.rect(38,BY-18,170,7,'#c23a6a',r=3)
dogphoto(124,BY-130,206)

# ------------------------------------------------------------------ the machine
X0,Y0,X1,Y1=246,160,1286,850
s.ellipse((X0+X1)/2+24,Y1+28,(X1-X0)/2+46,24,NIGHT,opacity=.3)
box(X0+18,Y1-40,X1-X0-26,70,10,'#1b4bb0')
for k in range(27):
    bx=X0+44+k*37.6
    if not any(a<bx<b for a,b in ((352,466),(574,830),(884,1056))): s.circle(bx,Y1+15,6.5,'#fff7b0' if k%2 else AMBER)      # none half hidden behind the dog, the ladder or the crate
box(X0,Y0,X1-X0,Y1-Y0,56,CASE); s.path(f'M{X0+14} {Y0+330}V{Y0+60}a46 46 0 0 1 46 -46H{X0+420}',stroke=lighten(CASE,.55),sw=8)
s.rect(202,384,22,288,NIGHT,r=8,opacity=.28); s.rect(214,370,48,312,AMBER,r=18); s.rect(240,370,22,312,darken(AMBER,.2),r=11); s.rect(221,386,8,120,'#ffe08a',r=4)      # intake lip
WX,WY,WW,WH=280,200,812,612
s.rect(WX-8,WY-8,WW+16,WH+16,darken(CASE,.45),r=36); s.rect(WX,WY,WW,WH,DEEP,r=30)
cp=s.clip(f'<rect x="{WX+8}" y="{WY+10}" width="{WW-8}" height="{WH-10}" rx="25"/>')
s.raw(f'<g clip-path="{cp}">'); s.rect(WX,WY,WW,WH,NAVY)
for q,col in ((450,'#182c74'),(345,'#1f398f'),(238,'#2a4db4')): s.circle(684,530,q,col)
s.raw('</g>')
for x,y,a in ((259,744,70),(312,832,-30),(1064,832,10),(1078,181,50)): s.circle(x+1.5,y+2.5,8,darken(CASE,.5)); s.circle(x,y,8,'#9cc2ff'); s.line(*P(x,y,4.5,a),*P(x,y,4.5,a+180),darken(CASE,.45),3)

# ------------------------------------------------------------------ Chip's place, the knobs being turned, and the arms
CX,CY,CS=686,552,236; K=CS/200; LEAN=-7
def B(lx,ly,lean=LEAN): a=rad(lean); return CX+K*(lx*math.cos(a)-ly*math.sin(a)),CY+K*(lx*math.sin(a)+ly*math.cos(a))     # a point on Chip's body
TK=[ # x,y,r,colour,before,now, where the hand grips (clock angle), arm: g = helper arm, o = Chip's own arm
 (412,376,101,PINK,-44,-16,116,'o'),
 (376,636,68,'#21d0b8',22,-6,70,'g'),
 (730,290,58,'#63b3ff',-34,-6,192,'g'),
 (956,346,84,'#a978ff',28,0,250,'g'),
 (992,596,74,'#a8ec3c',-14,14,276,'o'),
 (520,748,49,AMBER,-136,-104,46,'g'),
 (888,746,51,'#ff8a3d',136,104,318,'g'),
]
H=[P(x,y,r*.93,a) for x,y,r,_,_,_,a,_ in TK]
bez=[ (B(-94,8),(520,606),(488,512),H[0]), (B(-70,60),(520,664),(500,590),H[1]), (B(-14,-86),(660,384),(714,398),H[2]), (B(54,-80),(764,330),(830,296),H[3]),
 (B(92,18),(862,654),(880,636),H[4]), (B(-66,86),(566,664),(586,690),H[5]), (B(80,74),(846,650),(836,682),H[6]) ]
def bz(b,t):
    (a0,a1),(b0,b1),(c0,c1),(d0,d1)=b; u=1-t; return u**3*a0+3*u*u*t*b0+3*u*t*t*c0+t**3*d0, u**3*a1+3*u*u*t*b1+3*u*t*t*c1+t**3*d1
def bd(b): return 'M%s %sC%s %s %s %s %s %s'%tuple(f1(v) for p in b for v in p)

# ------------------------------------------------------------------ fill the rest of the wall with knobs (greedy corner packing)
st=3; gx,gy=np.meshgrid(np.arange(WX+4,WX+WW-3,st),np.arange(WY+4,WY+WH-3,st)); gx=gx.astype(float); gy=gy.astype(float)
D1=np.full(gx.shape,1e9); D2=D1.copy()
def add(d):
    global D1,D2
    D2=np.where(d<D1,D1,np.minimum(D2,d)); D1=np.minimum(D1,d)
def box_d(x,y,w,h):
    dx=np.maximum(np.maximum(x-gx,gx-x-w),0); dy=np.maximum(np.maximum(y-gy,gy-y-h),0); ins=np.minimum(np.minimum(gx-x,x+w-gx),np.minimum(gy-y,y+h-gy)); return np.where(ins>0,-ins,np.hypot(dx,dy))
for d in (gx-WX,WX+WW-gx,gy-WY,WY+WH-gy): add(d-6)
for x,y,r,_,o,n,_,_ in TK:
    add(np.hypot(gx-x,gy-y)-r*1.2-2)
    sg=1 if n>o else -1; q=r*1.32; hd=max(15,r*.27); a0,a1=o-10*sg,n+12*sg+sg*math.degrees(hd*.95/q)      # room for the turn arrows
    for i in range(9): p=P(x,y,q,a0+(a1-a0)*i/8); add(np.hypot(gx-p[0],gy-p[1])-(hd*.72 if i>5 else max(9,r*.13)))
for b in bez:
    d=np.full(gx.shape,1e9)
    for i in range(31): q=bz(b,i/30); d=np.minimum(d,np.hypot(gx-q[0],gy-q[1]))
    add(d-16)
for h in H: add(np.hypot(gx-h[0],gy-h[1])-34)
add(box_d(CX-122*K,CY-110*K,244*K,214*K)); add(box_d(CX-50*K,CY+90*K,150*K,90*K)); add(box_d(CX-108,738,216,90))
add(box_d(350,776,122,60))      # the dog's ears
TAG=(532,238); add(box_d(TAG[0]-100,TAG[1]-31,200,62))
placed=[]
def near_col(x,y):
    best=None
    for q in KC:
        z=min([math.hypot(x-a,y-b)-rr_ for a,b,rr_,k in placed if k==q]+[math.hypot(x-a[0],y-a[1])-a[2] for a in TK if a[3]==q]+[400]); z+=R.uniform(0,26)
        if best is None or z>best[0]: best=(z,q)
    return best[1]
eff=lambda r: r*1.2+2 if r>=22 else r+3.5
for r,n in ((42,5),(34,8),(28,12),(23,16),(18,26),(14,40),(11,60),(8,90),(5.5,60)):
    for _ in range(n):
        ok=D1>=eff(r)
        if not ok.any(): break
        z=np.where(ok,D2,1e9); i=np.unravel_index(np.argmin(z),z.shape); x,y=gx[i],gy[i]; placed.append((x,y,r,near_col(x,y))); add(np.hypot(gx-x,gy-y)-eff(r))
for j,(x,y,r,q) in enumerate(placed):
    a=R.uniform(-140,140)
    if r<=5.5: s.circle(x,y,4.4,'#5f83e6')
    elif r>=28 and j%5==3: dial(x,y,r,a,q)
    elif r<=8 or (r<=11 and j%4==0): lamp(x,y,r*.86,[YEL,'#ff5f6f','#7dffb0','#ffffff'][(j//2)%4])
    else: knob(x,y,r,mix(q,NAVY,.08),a,style='knurl' if j%3==1 and r>=18 else ('bar' if j%4==2 and r>=18 else 'cap'))
print('knobs',sum(1 for p in placed if p[2]>5.5)+len(TK))

# ------------------------------------------------------------------ the turning knobs, ladder, Chip
with s.at(CX+18,CY+22,1,LEAN): s.rect(-100*K,-100*K,200*K,200*K,DEEP,r=42*K,opacity=.42)      # Chip's shadow on the wall
for x,y,r,q,o,n,_,_ in TK: turnknob(x,y,r,q,o,n)
s.tag(*TAG,'tiny turn',fill='#ffffff',size=36,color=c.ink)
LW,LD,LX='#f3c583','#b97b3d',CX
s.ellipse(LX+20,954,172,15,NIGHT,opacity=.3)
for x0,x1 in ((-60,-76),(60,76)): s.line(LX+x0,760,LX+x1,922,darken(LD,.35),13)
for y in (800,856,910): u=(y-750)/200; a,b=LX-86-u*44,LX+86+u*44; s.line(a,y+5,b,y+5,darken(LD,.2),16); s.line(a,y,b,y,LW,14)
for x0,x1 in ((-90,-134),(90,134)): s.line(LX+x0+4,756,LX+x1+4,950,LD,20); s.line(LX+x0-1,754,LX+x1-1,948,LW,14)
s.rect(LX-108,745,216,26,LD,r=8); s.rect(LX-108,741,216,20,LW,r=8)
def shoe(x,y,rot,d,sh):
    with s.at(x,y,K,rot): s.path(f'M{-20*d} 0a24 22 0 0 {1 if d>0 else 0} {48*d} 0Z',sh); s.rect(-22 if d>0 else -30,-3,52,8,darken(sh,.3),r=4)
def chip(col,sh,look=(0,0)):
    """Chip as in the kit, but leaning, with one foot off the ladder and eyes on the knob"""
    dk=darken(col,.25); lt=lighten(col,.3); arm=darken(col,.12)
    a,b=B(-38,92),B(36,92); fa,fb=(CX-30*K,739),(CX+80*K,CY+143*K)
    s.path(f'M{f1(a[0])} {f1(a[1])}Q{f1(fa[0]-10)} {f1((a[1]+fa[1])/2)} {f1(fa[0])} {f1(fa[1]-8)}',stroke=arm,sw=17*K); shoe(*fa,0,-1,sh)
    s.path(f'M{f1(b[0])} {f1(b[1])}Q{f1(b[0]+16*K)} {f1(b[1]+34*K)} {f1(fb[0]-4)} {f1(fb[1]-6)}',stroke=arm,sw=17*K); shoe(*fb,-30,1,sh)
    with s.at(CX,CY,K,LEAN):
        for v in (-58,-20,20,58): s.rect(v-9,-116,18,26,'#f3d27a',r=5); s.rect(v+2,-116,7,26,'#d9a83c',r=3)
        for v in (-52,52): s.rect(-116,v-9,24,18,'#f3d27a',r=5); s.rect(92,v-9,24,18,'#d9a83c',r=5)
    for (bb,t) in zip(bez,TK):
        if t[7]=='o': s.path(bd(bb),stroke=arm,sw=17*K)
    with s.at(CX,CY,K,LEAN):
        s.rect(-100,-100,200,200,col,r=42)
        s.path('M100 -20V58a42 42 0 0 1 -42 42H-58a42 42 0 0 1 -38 -24C-40 92 70 84 100 -20Z',dk,opacity=.75); s.path('M-84 -50a36 36 0 0 1 34 -36',stroke=lt,sw=9)
        for sx in (-1,1):
            for j in range(3): X,Y=(-88 if sx<0 else 62),-56+j*39; s.rect(X,Y,26,32,'#2b2150',r=6); s.rect(X+4,Y+5,18,5,'#7d6fc0',r=2.5); s.rect(X+4,Y+14,18,4,'#51458c',r=2)
        s.rect(-56,-68,112,136,'#efeaff',r=22); s.path('M56 -20V46a22 22 0 0 1 -22 22H-34a22 22 0 0 1 -20 -13C-10 66 44 40 56 -20Z','#d3c8f5'); s.path('M-46 -40a16 16 0 0 1 16 -17',stroke='#ffffff',sw=7)
        for ex in (-23,23): s.ellipse(ex+look[0],-14+look[1],12,17,NIGHT); s.circle(ex+look[0]*1.5-4,-14+look[1]*1.5-6,4.6,'#ffffff')
        s.path('M-42 -44q14 -9 28 -3M14 -45q14 -6 26 3',stroke=NIGHT,sw=5)
        s.path('M-20 20Q0 38 22 18',stroke=NIGHT,sw=6); s.path('M2 29q12 -2 17 -8q9 14 -2 19q-12 4 -15 -11Z','#ff7f9a')
        s.ellipse(-41,12,9,6,'#ff9fb8',opacity=.85); s.ellipse(41,12,9,6,'#ff9fb8',opacity=.85)
for (b,t) in zip(bez,TK):
    if t[7]=='g': hose(bd(b))
chip(AMBER,PINK,look=(-7,-5))
for (t,h) in zip(TK,H): hand(*h,math.degrees(math.atan2(t[1]-h[1],t[0]-h[0])),cuff=DEEP if t[7]=='g' else None,thumb=1 if t[0]<CX else -1)

# ------------------------------------------------------------------ mistake meter tower and the red lamp
TX,TY,TW=1104,118,182; mx=TX+TW/2
s.poly(cog(mx,66,104,13,.74),'#ff6d7c'); s.poly(cog(mx,66,80,13,.74),'#ffd6da')
box(TX,TY,TW,Y1-TY,34,mix(CASE,'#ffffff',.06)); s.path(f'M{TX+11} {TY+150}V{TY+38}a26 26 0 0 1 26 -26h40',stroke=lighten(CASE,.6),sw=7)
PH=686; s.rect(TX+13,TY+16,TW-26,PH+8,darken(CASE,.45),r=26); s.rect(TX+19,TY+22,TW-38,PH-4,NAVY,r=21)
s.label(mx,TY+54,'mistake',size=36,color='#ffffff'); tx=mx-13
def face(x,y,r,col,sad):
    s.circle(x+3,y+5,r,DEEP,opacity=.55); s.circle(x,y,r,col); s.ellipse(x-r*.36,y-r*.18,r*.12,r*.2,NIGHT); s.ellipse(x+r*.36,y-r*.18,r*.12,r*.2,NIGHT)
    s.path(f'M{f1(x-r*.42)} {f1(y+(r*.5 if sad else r*.22))}q{f1(r*.42)} {f1(-r*.5 if sad else r*.5)} {f1(r*.84)} 0',stroke=NIGHT,sw=r*.15)
seg=['#ff3b4a','#ff5a40','#ff7f35','#ffa42c','#ffcb2a','#f6e534','#bfe53a','#74d84a','#37c56a']; ty0,sh_=TY+146,52
face(tx,TY+107,29,'#ff5146',True); face(tx,ty0+sh_*len(seg)+37,29,'#4fd467',False)
s.rect(tx-39,ty0-10,78,sh_*len(seg)+14,DEEP,r=26)
for i,q in enumerate(seg): s.rect(tx-30,ty0+i*sh_,60,sh_-6,q,r=9); s.rect(tx-23,ty0+i*sh_+6,10,sh_-20,'#ffffff',r=5,opacity=.5)
py=ty0+sh_-3; s.rect(tx-46,py-8,104,34,DEEP,r=17,opacity=.6); s.rect(tx-52,py-17,104,34,'#ffffff',r=17,stroke=DEEP,sw=7); s.line(tx-24,py,tx+24,py,NIGHT,7)
s.arrow(mx+49,py+40,mx+49,py+142,color=YEL,sw=11,head=27)
s.path(f'M{mx-36} 100V60a36 36 0 0 1 72 0V100Z','#ff2f45'); s.path(f'M{mx+8} 25a36 36 0 0 1 28 35V100H{mx+14}C{mx+22} 76 {mx+22} 46 {mx+8} 25Z','#c4123a'); s.path(f'M{mx-22} 72V58a20 20 0 0 1 12 -18',stroke='#ffd0d4',sw=8)
s.rect(mx-54,96,108,24,'#e9eefc',r=8); s.rect(mx-54,109,108,11,'#a9b6dc',r=5)

# ------------------------------------------------------------------ marquee
MX,MY,MW,MH=664,100,560,128
for dx in (-190,190): s.rect(MX+dx-12,MY+30,24,60,'#12357f')
box(MX-MW/2,MY-MH/2,MW,MH,36,PINK,dx=22,dy=-16); s.rect(MX-MW/2+24,MY-MH/2+24,MW-48,MH-48,'#3b0d3c',r=20)
bl=rr(MX-MW/2+12,MY-MH/2+12,MW-24,MH-24,26,n=3); tot=[0]
for a,b in zip(bl,bl[1:]+bl[:1]): tot.append(tot[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
for i in range(40):
    d=tot[-1]*i/40; j=max(k for k in range(len(bl)) if tot[k]<=d); a,b=bl[j],(bl+bl[:1])[j+1]; t=(d-tot[j])/((tot[j+1]-tot[j]) or 1); s.circle(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,7.5,'#fff7b0' if i%2 else AMBER)
s.label(MX+52,MY-4,'try again',size=72,color=YEL,weight=800)
lx,ly,lr=MX-164,MY+3,25; p0,p1=P(lx,ly,lr,46),P(lx,ly,lr,318); tg=(math.cos(rad(318)),math.sin(rad(318))); nr=(math.sin(rad(318)),-math.cos(rad(318)))      # round "again" arrow
s.path(f'M{f1(p0[0])} {f1(p0[1])}A{lr} {lr} 0 1 1 {f1(p1[0])} {f1(p1[1])}',stroke=YEL,sw=10.5)
s.poly([(p1[0]+tg[0]*25,p1[1]+tg[1]*25),(p1[0]+nr[0]*17,p1[1]+nr[1]*17),(p1[0]-nr[0]*17,p1[1]-nr[1]*17)],YEL,stroke=YEL,sw=4)

# ------------------------------------------------------------------ the guess (right)
s.poly([(1296,498),(1314,485),(1314,691),(1296,704)],DEEP)
with s.at(1304,506,1,-4):
    w,h,n=236,184,8; zz=''.join(f'L{f1(w+(14 if i%2==0 else 0))} {f1(h*(i+.5)/n)}' for i in range(n)); d=f'M0 0C{f1(w*.3)} -12 {f1(w*.6)} 10 {w} 0{zz}L{w} {h}C{f1(w*.6)} {f1(h+10)} {f1(w*.3)} {f1(h-12)} 0 {h}Z'
    s.raw('<g transform="translate(9 14)">'); s.path(d,NIGHT,opacity=.3); s.raw('</g>'); s.path(d,'#ffffff'); s.path(f'M0 0C{f1(w*.06)} -4 {f1(w*.1)} -3 {f1(w*.13)} -3V{f1(h-4)}C{f1(w*.08)} {f1(h-4)} {f1(w*.04)} {f1(h-3)} 0 {h}Z','#c9d6ee')
    s.label(w*.56,h/2,'cat',size=128,color=NIGHT,weight=900)
s.circle(1538,486,38,'#ffffff'); s.circle(1538,486,32,RED); s.path('M1525 473l26 26M1551 473l-26 26',stroke='#ffffff',sw=9)
s.tag(120,342,'photo in',fill='#ffffff',size=38,color=c.ink); s.tag(1432,400,'guess out',fill='#ffffff',size=38,color=c.ink)

# ------------------------------------------------------------------ foreground
def mini(x,y,w,rot,prop,bg):
    with s.at(x,y,1,rot): s.rect(-w/2+5,-w/2+8,w,w,NIGHT,r=10,opacity=.28); s.rect(-w/2,-w/2,w,w,'#ffffff',r=10); s.rect(-w/2+10,-w/2+10,w-20,w-20,bg,r=5); s.prop(prop,0,2,w*.72)
s.ellipse(150,970,160,16,NIGHT,opacity=.3)
mini(78,914,124,-12,'frog','#ffd15c'); mini(212,918,122,12,'fox','#bfe6ff'); mini(144,900,130,-3,'panda','#ff9db3')
def oldslip(x,y,w,rot):
    """an earlier wrong guess, crossed out and dropped"""
    h=w*.5
    with s.at(x,y,1,rot):
        s.path(f'M6 10C{w*.3} 0 {w*.6} 18 {w+6} 8V{h+8}C{w*.6} {h+18} {w*.3} {h} 6 {h+10}Z',NIGHT,opacity=.28)
        s.path(f'M0 0C{w*.3} -10 {w*.6} 8 {w} -2V{h-2}C{w*.6} {h+8} {w*.3} {h-10} 0 {h}Z','#ffffff'); s.path(f'M{w*.8} 1C{w*.88} 1 {w*.94} 0 {w} -2V{h-2}C{w*.94} {h} {w*.88} {h+1} {w*.8} {h+1}Z','#c9d6ee')
        s.path(f'M{w*.12} {h*.55}q{w*.06} {-h*.4} {w*.12} 0t{w*.12} 0t{w*.12} 0t{w*.12} 0',stroke='#5b5480',sw=7); s.path(f'M{w*.2} {h*.14}L{w*.62} {h*.86}M{w*.62} {h*.14}L{w*.2} {h*.86}',stroke=RED,sw=9)
s.ellipse(1420,968,168,17,NIGHT,opacity=.3); oldslip(1292,886,136,9); oldslip(1424,872,140,-12); oldslip(1356,926,138,-7)
def loose(x,y,r,col): s.ellipse(x+5,y+r*.62,r*1.12,r*.34,NIGHT,opacity=.3); s.path(f'M{x-r} {y}V{y+r*.5}A{r} {r*.42} 0 0 0 {x+r} {y+r*.5}V{y}Z',darken(col,.38)); s.ellipse(x,y,r,r*.42,col); s.line(x-r*.1,y-r*.02,x-r*.6,y-r*.2,NIGHT if lum(col)>.4 else '#ffffff',6)
def crate(x,y,w,h):
    """an open box of spare knobs; x,y = middle of its bottom edge"""
    W1,W2,W3='#e39a4e','#b56a2c','#7c4419'; s.ellipse(x+12,y,w*.6,13,NIGHT,opacity=.3)
    s.poly([(x-w/2,y-h),(x-w/2+20,y-h-26),(x+w/2+20,y-h-26),(x+w/2,y-h)],W3)
    for dx,dy,r,q,a in ((-44,-8,22,'#63b3ff',30),(4,-14,24,PINK,-70),(52,-8,21,'#a8ec3c',120),(-18,8,24,'#ffe95c',80),(32,10,23,'#a978ff',-20)): knob(x+dx,y-h+dy,r,q,a,marks=False)
    s.poly([(x+w/2,y-h),(x+w/2+20,y-h-26),(x+w/2+20,y-24),(x+w/2,y)],W2); s.rect(x-w/2,y-h,w,h,W1,r=4)
    for k in (1,2): s.line(x-w/2+14,y-h+h*k/3,x+w/2-14,y-h+h*k/3,W2,4)
    s.rect(x-w/2,y-h,w,9,lighten(W1,.35),r=4)
    for dx in (-w/2+12,w/2-12): s.rect(x+dx-8,y-h,16,h,mix(W1,W2,.45),r=3); s.circle(x+dx,y-h+16,3.4,W3); s.circle(x+dx,y-14,3.4,W3)
crate(958,968,142,74); loose(1078,946,27,'#21d0b8'); loose(1140,930,24,PINK); loose(1118,970,25,AMBER)
def sitdog(x,y,k):
    """the dog from the photo, sitting beside the machine; x,y = ground under it"""
    with s.at(x,y,k):
        s.ellipse(8,2,86,13,NIGHT,opacity=.3)
        s.path('M40 -26C86 -30 96 -66 78 -92',stroke=FURD,sw=17); s.path('M100 -84q8 -16 0 -30M58 -104q-2 -14 8 -24',stroke='#ffffff',sw=5,opacity=.75)
        s.ellipse(-42,-20,30,23,FURD); s.ellipse(42,-20,30,23,FURD); s.ellipse(-52,-5,21,9,FURL); s.ellipse(52,-5,21,9,FURL)
        s.path('M-30 -126C-54 -80 -56 -24 -40 -4H40C56 -24 54 -80 30 -126Z',FUR); s.path('M30 -126C54 -80 56 -24 40 -4H18C34 -40 32 -90 12 -126Z',FURD,opacity=.55); s.ellipse(0,-78,20,34,FURL)
        for dx in (-16,16): s.rect(dx-11,-62,22,60,lighten(FUR,.14),r=10); s.ellipse(dx,-4,15,9,FURL)
        s.path('M-35 -120Q0 -98 35 -120l2 15Q0 -82 -37 -105Z',PINK); s.circle(0,-92,11,AMBER); s.circle(-3,-95,3.5,'#ffe9a8')
        s.prop('dog-face',0,-160,122,rotate=11)
sitdog(408,984,.84)
def tuft(x,y,k=1,col='#4bb543'): s.path(f'M{f1(x-13*k)} {f1(y)}Q{f1(x-12*k)} {f1(y-14*k)} {f1(x-17*k)} {f1(y-22*k)}Q{f1(x-6*k)} {f1(y-14*k)} {f1(x-4*k)} {f1(y-3*k)}Q{f1(x-2*k)} {f1(y-22*k)} {f1(x+2*k)} {f1(y-31*k)}Q{f1(x+5*k)} {f1(y-16*k)} {f1(x+5*k)} {f1(y-3*k)}Q{f1(x+9*k)} {f1(y-14*k)} {f1(x+18*k)} {f1(y-19*k)}Q{f1(x+12*k)} {f1(y-9*k)} {f1(x+13*k)} {f1(y)}Z',col)
def flower(x,y,q,k=1):
    s.line(x,y,x,y-20*k,'#4bb543',5)
    for a in range(5): p=P(x,y-24*k,8*k,a*72); s.circle(p[0],p[1],6*k,q)
    s.circle(x,y-24*k,5*k,YEL if q!=YEL else '#ff8a3d')
for x,y,k in ((300,994,1),(522,990,.9),(838,994,.9),(1014,994,.9),(1210,960,1),(1258,994,.9),(1560,988,1),(26,994,.9)): tuft(x,y,k)
for x,y,q in ((326,992,'#ffffff'),(496,994,PINK),(858,990,YEL),(1186,990,'#ffffff'),(1232,940,PINK),(1262,968,YEL)): flower(x,y,q)
s.save('/home/user/sky-book/art/primer-network.svg')
