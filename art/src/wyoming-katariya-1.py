import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import numpy as np

s=Scene('wyoming-katariya-1','desert',title='Five seconds down the road, drawn on the tower window',
  desc='Seen from a glass tower at sunset, a red car drives along a three-lane desert highway. Three solid dots on the window mark where it was. Chip, in a headset, draws five dashed car outlines ahead of it, each fainter than the one before.')
c=s.c; cos,sin,rad,pi=math.cos,math.sin,math.radians,math.pi; R=random.Random(4)
INK=c.ink; ROAD='#43306d'; YEL='#ffd93b'; MINT='#a6f5df'

# ================================================================== the camera in the tower, looking down on the ground (metres)
PH=rad(45); D=50.; F=2360.; OX,OY=800,566
def P(x,z,y=0):
    d=D+z*cos(PH)-y*sin(PH); return OX+F*x/d, OY-F*(z*sin(PH)+y*cos(PH))/d
T=np.linspace(-34,46,1601); A=np.radians(16+.42*T); dt=T[1]-T[0]          # the road bends gently to the left
X=np.r_[0,np.cumsum((np.cos(A[1:])+np.cos(A[:-1]))/2*dt)]; Z=np.r_[0,np.cumsum((np.sin(A[1:])+np.sin(A[:-1]))/2*dt)]
X-=np.interp(0,T,X); Z-=np.interp(0,T,Z)
def at(t,off=0):
    """t metres along the road, off metres to the left of its middle: ground x, z, heading"""
    a=float(np.interp(t,T,A)); return float(np.interp(t,T,X))-off*sin(a),float(np.interp(t,T,Z))+off*cos(a),a
def pd(pts,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if close else '')
def strip(o0,o1,t0=-33,t1=45,n=50,h0=0,h1=0):
    fo=lambda o,t:o(t) if callable(o) else o
    a=[P(*at(t,fo(o0,t))[:2],h0) for t in np.linspace(t0,t1,n)]; b=[P(*at(t,fo(o1,t))[:2],h1) for t in np.linspace(t1,t0,n)]; return pd(a+b)
def hull(pts):
    pts=sorted(set((round(x,2),round(y,2)) for x,y in pts)); cr=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); out=[]
    for seq in (pts,pts[::-1]):
        h=[]
        for p in seq:
            while len(h)>1 and cr(h[-2],h[-1],p)<=0: h.pop()
            h.append(p)
        out+=h[:-1]
    return out
def union(polys,cx,cy):
    """outline of overlapping convex shapes that all contain the point cx,cy"""
    ang=sorted(set([round(k*pi/60,4) for k in range(120)]+[round(math.atan2(y-cy,x-cx)%(2*pi),4) for q in polys for x,y in q])); out=[]
    for t in ang:
        dx,dy=cos(t),sin(t); best=0
        for q in polys:
            for (x0,y0),(x1,y1) in zip(q,q[1:]+q[:1]):
                ex,ey=x1-x0,y1-y0; den=dx*ey-dy*ex
                if abs(den)<1e-9: continue
                r=((x0-cx)*ey-(y0-cy)*ex)/den; u=((x0-cx)*dy-(y0-cy)*dx)/den
                if r>0 and -1e-6<=u<=1+1e-6: best=max(best,r)
        out.append((cx+best*dx,cy+best*dy))
    return out
def inner(poly,holder,m):
    """the parts of a closed outline that lie at least m inside a convex shape, as open lines"""
    ar=sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(holder,holder[1:]+holder[:1])); sg=1 if ar>0 else -1; pts=[]
    for (x0,y0),(x1,y1) in zip(poly,poly[1:]+poly[:1]): n=max(1,int(math.hypot(x1-x0,y1-y0)/3)); pts+=[(x0+(x1-x0)*k/n,y0+(y1-y0)*k/n) for k in range(n)]
    ok=[all(sg*((x1-x0)*(y-y0)-(y1-y0)*(x-x0))/(math.hypot(x1-x0,y1-y0) or 1)>=m for (x0,y0),(x1,y1) in zip(holder,holder[1:]+holder[:1]) if (x0,y0)!=(x1,y1)) for x,y in pts]
    if all(ok): return pd(pts)
    st=next(k for k in range(len(pts)) if not ok[k-1] and ok[k]) if any(ok) else 0; pts,ok=pts[st:]+pts[:st],ok[st:]+ok[:st]; d=''; run=[]
    for p_,o in zip(pts+[(0,0)],ok+[False]):
        if o: run.append(p_)
        elif run: d+=pd(run,False) if len(run)>1 else ''; run=[]
    return d
def plan(x0,x1,w,r,n=7):
    """rounded rectangle seen from above: x0 back, x1 front, half width w"""
    q=[]
    for cx,cz,a0 in ((x1-r,w-r,0),(x0+r,w-r,90),(x0+r,-w+r,180),(x1-r,-w+r,270)): q+=[(cx+r*cos(rad(a0+90*k/n)),cz+r*sin(rad(a0+90*k/n))) for k in range(n+1)]
    return q
LW=3.7; EDGE=LW*1.5; SH=1.35

# ================================================================== sky
s.rect(-2,-2,1604,330,s.grad('#2f78d6','#8a8fe0','#ff9f8a','#ffcf7d','#ffe2a6'))
sx,sy=318,166
d=''
for k in range(22): a0,a1=2*pi*(k+.27)/22,2*pi*(k+.77)/22; d+=pd([(sx,sy),(sx+1500*cos(a0),sy+1500*sin(a0)),(sx+1500*cos(a1),sy+1500*sin(a1))])
s.path(d,'#fff0b8',opacity=.2)
for r,o in ((150,.22),(112,.34),(80,1)): s.circle(sx,sy,r,'#fff3b0' if o<1 else '#fff0a0',opacity=o)
def streak(x,y,w,col,h=15):
    s.rect(x,y,w,h,col,r=h/2); s.rect(x+w*.22,y-h*.8,w*.5,h,col,r=h/2); s.rect(x+w*.1,y+h*.7,w*.42,h*.7,mix(col,'#ff8f8a',.35),r=h*.35)
streak(470,96,250,'#ffc7a8'); streak(70,84,150,'#ffb9b0'); streak(742,140,170,'#ffd6b0',12); streak(1040,84,150,'#ffb3c0',12); streak(-60,140,170,'#ffd2a0',12)
# ================================================================== red-rock buttes
def butte(x,base,w,h,talus,col,n=6,seed=0,drop=0):
    """flat-topped rock: x = middle, w = top width, h = cliff height; lit on the left. drop: how far the right end steps down"""
    r=random.Random(seed); lt,dk=lighten(col,.3),darken(col,.3); top=base-talus-h; L=x-w/2; foot=base-talus
    f=[L+w*k/n+(r.uniform(-.22,.22)*w/n if 0<k<n else 0) for k in range(n+1)]
    s.path(f'M{f1(L-talus*1.7)} {base}Q{f1(L-talus*.5)} {f1(foot+talus*.45)} {f1(L-2)} {f1(foot-3)}H{f1(L+w+2)}Q{f1(L+w+talus*.5)} {f1(foot+talus*.45)} {f1(L+w+talus*1.7)} {base}Z',mix(col,lt,.4))
    s.path(f'M{f1(L+w*.6)} {f1(foot-3)}H{f1(L+w+2)}Q{f1(L+w+talus*.5)} {f1(foot+talus*.45)} {f1(L+w+talus*1.7)} {base}H{f1(L+w*.72)}Z',mix(col,dk,.4))
    for k in range(n):
        a,b=f[k],f[k+1]; q=b-a; sh=(k+.5)/n; ty=top+(drop if k>=n*.72 else 0)+r.choice((0,0,h*.035,h*.06)); fy=foot+r.uniform(-.02,.07)*h
        s.poly([(a-.6,ty),(b+.6,ty),(b+.6,fy),(a-.6,fy)],mix(mix(col,lt,.35),dk,max(0,sh-.25)))                         # one pillar of rock
        s.poly([(a,ty),(a+q*.42,ty),(a+q*.26,ty+(fy-ty)*.62),(a+q*.3,fy),(a,fy)],mix(lt,dk,max(0,sh-.4)*1.1))
        s.poly([(b-q*.24,ty),(b+.6,ty),(b+.6,fy),(b-q*.12,fy),(b-q*.2,ty+(fy-ty)*.5)],mix(col,dk,.35+.65*sh))
        s.rect(a-1,ty-2,q+2,max(4,h*.045),lighten(col,.46-.2*sh),r=2)
    for y,hh in ((.34,.045),(.66,.06)): s.rect(L,top+drop+(h-drop)*y,w,(h-drop)*hh,dk,opacity=.22)
HZ=214
s.poly([(-4,HZ),(-4,176),(70,172),(96,190),(180,192),(214,206),(520,206),(560,178),(650,176),(676,192),(760,194),(800,168),(905,166),(934,186),(1010,190),(1060,HZ)],'#d98aa2')
butte(604,HZ+6,92,46,16,'#d47a86',5,3); butte(130,HZ+10,70,62,18,'#cf7280',4,5); butte(858,HZ+8,60,58,20,'#cf7280',4,8)
# ================================================================== the land
s.path(f'M-4 {HZ}Q400 {HZ-10} 800 {HZ+4}T1604 {HZ}V1004H-4Z',s.grad('#ffc98a','#f79a58','#e8733f','#d85a3a'))
def dune(pts,col,edge=None):
    d=f'M{pts[0][0]} {pts[0][1]}'
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]): d+=f'C{f1((x0+x1)/2)} {y0} {f1((x0+x1)/2)} {y1} {x1} {y1}'
    s.path(d+'V1004H-4Z',col)
    if edge: s.path(d,stroke=edge,sw=6)
dune([(-4,250),(230,236),(520,262),(900,238),(1300,262),(1604,250)],'#f7a565','#ffd29a')
butte(1400,310,330,162,66,'#d9653f',8,12,drop=34); butte(1144,272,58,104,36,'#dc6d45',3,2)
# another watch tower, far away
s.ellipse(1012,264,40,7,'#a8443a',opacity=.4); s.poly([(990,262),(995,168),(1007,168),(1012,262)],'#fff0d8'); s.poly([(1002,168),(1007,168),(1012,262),(1001,262)],'#d9b7a4')
s.poly([(976,136),(1026,136),(1016,166),(986,166)],'#22305f'); s.poly([(976,136),(998,136),(997,166),(986,166)],'#7fd8f0'); s.path('M998 136L997 166M1012 136L1008 166',stroke='#fff5e6',sw=3); s.rect(981,164,40,8,c.d,r=3); s.rect(970,128,62,10,c.d,r=4); s.line(1001,128,1001,106,INK,4); s.circle(1001,103,6,c.a)
dune([(-4,308),(280,322),(560,290),(920,300),(1240,282),(1604,300)],'#ee8a4c','#ffbd80')
dune([(-4,408),(240,384),(600,392),(960,350),(1604,280)],'#e2703f','#f8a264')
# a dry wash winds through the flats
s.path('M590 262C530 292 670 300 620 326C560 356 360 340 330 372C310 396 410 404 360 470L270 480C330 420 230 410 256 374C292 326 530 346 570 318C596 298 500 292 550 262Z','#ffd7a0'); s.path('M590 262C530 292 670 300 620 326C560 356 360 340 330 372C310 396 410 404 360 470',stroke='#c9563a',sw=5)
SAGE=[]
def sage(x,y,k,col='#2f9c86'):
    s.ellipse(x+10*k,y+3*k,34*k,8*k,'#8f3a3a',opacity=.35); d=''
    for a,b,q in ((-20,-10,13),(-6,-20,16),(11,-15,14),(23,-7,10),(0,-7,15)): d+=f'M{f1(x+(a-q)*k)} {f1(y+b*k)}a{f1(q*k)} {f1(q*k)} 0 1 0 {f1(2*q*k)} 0a{f1(q*k)} {f1(q*k)} 0 1 0 {f1(-2*q*k)} 0Z'
    s.path(d,darken(col,.18)); d=''
    for a,b,q in ((-21,-13,9),(-8,-24,11),(9,-19,9),(21,-10,6)): d+=f'M{f1(x+(a-q)*k)} {f1(y+b*k)}a{f1(q*k)} {f1(q*k)} 0 1 0 {f1(2*q*k)} 0a{f1(q*k)} {f1(q*k)} 0 1 0 {f1(-2*q*k)} 0Z'
    s.path(d,lighten(col,.18))
def rock(x,y,k,col='#c9563a'):
    s.ellipse(x+12*k,y+2*k,40*k,8*k,'#8f3a3a',opacity=.35); s.poly([(x-34*k,y),(x-26*k,y-26*k),(x-4*k,y-38*k),(x+18*k,y-30*k),(x+36*k,y)],col); s.poly([(x-34*k,y),(x-26*k,y-26*k),(x-4*k,y-38*k),(x-2*k,y-14*k),(x-12*k,y)],lighten(col,.32)); s.poly([(x+36*k,y),(x+18*k,y-30*k),(x-4*k,y-38*k),(x+6*k,y-12*k),(x+12*k,y)],darken(col,.25))
for x,y,k in ((60,246,.5),(440,250,.45),(730,250,.45),(210,268,.5),(470,304,.65),(790,318,.75),(1090,292,.6),(84,372,.85),(520,372,.95),(690,352,.8),(60,452,1.1),(446,428,1.05),(640,412,.95),(1262,276,.6),(1530,262,.55)): sage(x,y,k,R.choice(('#2f9c86','#3aa77f','#5aa86a')))
for x,y,k in ((290,262,.45),(888,284,.5),(30,322,.8),(668,314,.6),(170,440,1.1)): rock(x,y,k)
for x,y,z,f in ((196,322,84,True),(118,340,72,True),(262,346,62,False)): s.ellipse(x+z*.12,y+z*.44,z*.46,z*.09,'#8f3a3a',opacity=.35); s.prop('bison',x,y,z,flip=f)
for x,y,k in ((708,96,1),(760,66,.7)): s.path(f'M{f1(x-34*k)} {f1(y-6*k)}Q{f1(x-14*k)} {f1(y-22*k)} {x} {f1(y-2*k)}Q{f1(x+14*k)} {f1(y-22*k)} {f1(x+34*k)} {f1(y-6*k)}Q{f1(x+14*k)} {f1(y-11*k)} {x} {f1(y+9*k)}Q{f1(x-14*k)} {f1(y-11*k)} {f1(x-34*k)} {f1(y-6*k)}Z','#5a2340')

for x,y,k in ((1196,812,1.),(1500,806,1.1),(1540,768,.9),(980,842,.8)): SAGE.append((x,y,k))
# ================================================================== the highway
s.path(strip(-EDGE-SH-.5,EDGE+SH+.5),'#ffb877'); s.path(strip(-EDGE-SH,EDGE+SH),'#5b468c'); s.path(strip(-EDGE,EDGE),ROAD)
for o in (-LW,0,LW):
    for q in (-.85,.85): s.path(strip(o+q-.32,o+q+.32),lighten(ROAD,.055))
s.path(strip(EDGE-.13,EDGE+.09),'#ffc42e'); s.path(strip(-EDGE-.09,-EDGE+.13),'#fff5e6')
for o in (-LW/2,LW/2): s.path(''.join(strip(o-.1,o+.1,k,k+1.9,6) for k in range(-32,46,4)),'#fff5e6')
for x,y,k in SAGE: sage(x,y,k,'#3aa77f')
# guard rail along the far side
s.path(''.join(strip(EDGE+1.62,EDGE+1.74,k,k+.16,2,0,.75) for k in range(-33,46,2)),'#6a3a5c'); s.path(strip(EDGE+1.5,EDGE+1.5,h0=.42,h1=.86),'#d9cdf2'); s.path(strip(EDGE+1.5,EDGE+1.5,h0=.6,h1=.68),'#a393cc')

# ================================================================== cars
def frame(t,off,turn=0,g=1):
    x,z,a=at(t,off); a+=turn; return lambda lx,lz,ly=0: P(x+g*(lx*cos(a)-lz*sin(a)),z+g*(lx*sin(a)+lz*cos(a)),g*ly)
B0=plan(-2.02,2.05,.9,.42); B1=plan(-2.12,2.15,1.,.5); B2=plan(-2.04,2.06,.93,.48); C0=plan(-1.62,1.02,.88,.3); C1=plan(-1.22,.28,.7,.26)
def soft(pts,col,sw=3): s.poly(pts,col,col,sw)
def shadow(W,shapes): s.poly(hull([W(u+y*.55,v-y*.9) for q,y in shapes for u,v in q]),'#1d1238',opacity=.42)
def ring(W,u,v,r,k=1,n=20): return [W(u+r*k*cos(2*pi*j/n),v,r+r*k*sin(2*pi*j/n)) for j in range(n)]
def wheel(W,u,v=-.99,r=.42): s.poly(ring(W,u,v,r),'#1d1238'); s.poly(ring(W,u,v-.02,r,.56),'#cfd3ee'); s.poly(ring(W,u,v-.03,r,.22),'#7b78a8')
def line(W,pts,col,sw): s.path(pd([W(*p) for p in pts],False),stroke=col,sw=sw)
def lights(W,u0,u1,v,y0,y1,col): s.poly([W(u0,v,y0),W(u1,v,y0),W(u1,v,y1),W(u0,v,y1)],col,col,2)
BOX=[]
def car(t,off,col,turn=0,now=False):
    W=frame(t,off,turn); L=lambda q,y:[W(u,v,y) for u,v in q]; dk,lt=darken(col,.3),lighten(col,.26); gl='#22305f'
    shadow(W,((B1,0),(B1,.9),(C1,1.5))); BOX.append(L(B0,0)+L(B2,.94)+L(C1,1.5))
    if now:                                                                                # solid outline: this place is known
        u=union([hull(L(B0,.3)+L(B1,.62)+L(B2,.94)),hull(L(C0,.94)+L(C1,1.5))],*W(-.3,0,1.05)); s.poly(u,'#ffffff','#ffffff',17); [s.poly(ring(W,m,-.99,.42),'#ffffff','#ffffff',15) for m in (-1.32,1.34)]
    soft(hull(L(B0,.34)+L(B1,.62)+L(B2,.94)),dk)                                                          # sides
    s.poly(hull([W(u,v,y) for q,y in ((B0,.34),(B1,.62),(B2,.94)) for u,v in q if u<-1.62]),mix(col,dk,.4))   # back
    soft(L(B2,.94),col,2); line(W,[(-1.95,-.78,.95),(1.6,-.8,.95)],lt,4)
    s.poly([W(1.05,.62,.95),W(1.86,.56,.95),(W(1.86,-.56,.95)),W(1.05,-.62,.95)],mix(col,lt,.45))            # bonnet
    line(W,[(-.5,-1.02,.4),(-.5,-1.,.9)],darken(col,.5),3); line(W,[(.66,-1.02,.44),(.66,-1.,.9)],darken(col,.5),3); line(W,[(-.36,-1.03,.8),(-.08,-1.03,.8)],lt,5)
    for u in (-1.32,1.34): wheel(W,u)
    lights(W,-1.98,-1.76,-.98,.68,.84,'#ff7a5a'); lights(W,1.8,1.98,-.97,.66,.82,'#fff3b0')
    # cabin: glass all round, painted pillars and roof
    s.poly(hull(L(C0,.94)+L(C1,1.48)),gl)
    s.poly([W(-1.56,.6,.98),W(-1.56,-.6,.98),W(-1.2,-.5,1.44),W(-1.2,.5,1.44)],'#5a78c4'); s.poly([W(-1.56,.6,.98),W(-1.56,.2,.98),W(-1.2,.1,1.44),W(-1.2,.5,1.44)],'#8fb4ea')
    s.poly([W(.98,.66,.98),W(.98,-.66,.98),W(.32,-.52,1.46),W(.32,.52,1.46)],'#4a66b4'); s.poly([W(.98,-.1,.98),W(.98,-.5,.98),W(.32,-.4,1.46),W(.32,-.06,1.46)],'#8fb4ea')
    for a,b in (((-1.6,-.72),(-1.2,-.6)),((1.,-.74),(.3,-.6)),((-.2,-.89),(-.34,-.7))): line(W,[(*a,.97),(*b,1.46)],mix(col,dk,.35),6)
    soft(L(C1,1.5),lt,2); line(W,[(-1.05,-.56,1.51),(.1,-.56,1.51)],lighten(col,.6),4)
    s.poly([W(.72,-1.02,.98),W(.94,-1.02,.98),W(.9,-1.24,1.02),W(.74,-1.24,1.02)],lt)
def pickup(t,off,col):
    W=frame(t,off); L=lambda q,y:[W(u,v,y) for u,v in q]; dk,lt=darken(col,.3),lighten(col,.28)
    a0,a1,a2=plan(-2.3,2.35,.95,.3),plan(-2.36,2.42,1.02,.34),plan(-2.32,2.34,.98,.32); k0,k1=plan(-.15,1.45,.9,.24),plan(.02,1.0,.76,.22)
    shadow(W,((a1,0),(a1,1.1),(k1,1.8))); BOX.append(L(a0,0)+L(a2,1.08)+L(k1,1.76))
    soft(hull(L(a0,.4)+L(a1,.7)+L(a2,1.08)),dk); s.poly(hull([W(u,v,y) for q,y in ((a0,.4),(a1,.7),(a2,1.08)) for u,v in q if u<-1.95]),mix(col,dk,.4))
    soft(L(a2,1.08),col,2); line(W,[(-2.2,-.9,1.1),(1.9,-.9,1.1)],lt,4); line(W,[(-.22,-1.04,.5),(-.22,-1.02,1.02)],darken(col,.5),3); line(W,[(.78,-1.04,.5),(.78,-1.02,1.02)],darken(col,.5),3)
    for u in (-1.45,1.5): wheel(W,u,-1.03,.45)
    lights(W,-2.2,-2.02,-1.01,.76,.98,'#ff7a5a'); lights(W,2.0,2.2,-1.,.74,.92,'#fff3b0')
    s.poly([W(-2.16,.8,1.09),W(-.26,.8,1.09),W(-.26,-.8,1.09),W(-2.16,-.8,1.09)],'#2b2150'); s.poly([W(-2.16,.8,1.09),W(-.26,.8,1.09),W(-.26,.8,.7),W(-2.16,.8,.7)],darken(col,.42))
    s.poly([W(1.5,.62,1.1),W(2.2,.58,1.1),W(2.2,-.58,1.1),W(1.5,-.62,1.1)],mix(col,lt,.45))
    for u,v in ((-1.72,.36),(-.78,.36),(-1.72,-.38),(-.78,-.38)):                                         # hay bales in the back
        q=[(u-.42,v-.34),(u+.42,v-.34),(u+.42,v+.34),(u-.42,v+.34)]; s.poly(hull([W(a,b,.8) for a,b in q]+[W(a,b,1.5) for a,b in q]),'#c98a1e'); s.poly([W(a,b,1.5) for a,b in q],'#ffd35c')
        for e in (-.16,.16): line(W,[(u+e,v-.34,1.0),(u+e,v-.34,1.5),(u+e,v+.34,1.51)],'#a86a14',3)
    s.poly(hull(L(k0,1.08)+L(k1,1.74)),'#22305f'); s.poly([W(-.1,.6,1.14),W(-.1,-.6,1.14),W(.02,-.5,1.68),W(.02,.5,1.68)],'#5a78c4'); s.poly([W(1.42,.62,1.14),W(1.42,-.62,1.14),W(1.02,-.52,1.7),W(1.02,.52,1.7)],'#4a66b4'); s.poly([W(1.42,-.08,1.14),W(1.42,-.46,1.14),W(1.02,-.38,1.7),W(1.02,-.04,1.7)],'#8fb4ea')
    for a,b in (((-.1,-.76),(.04,-.66)),((1.42,-.76),(1.,-.66))): line(W,[(*a,1.12),(*b,1.7)],mix(col,dk,.35),6)
    soft(L(k1,1.76),lt,2); line(W,[(.12,-.62,1.77),(.86,-.62,1.77)],lighten(col,.6),4)
T0=-7.0; DP,DF=2.6,4.72                       # the red car now; how far one second is drawn, before and after
smooth=lambda u:(lambda v:v*v*(3-2*v))(max(0,min(1,u)))
way=lambda t:LW*smooth((t-T0-.4)/13.2)          # the path the AI expects: round the slow pickup, into the free lane

for x,w in ((640,120),(800,34),(1290,64)): s.poly([(x,42),(x+w,42),(x+w-330,850),(x-330,850)],'#ffffff',opacity=.07)
# ================================================================== drawn on the glass, under the cars: the widening guess
i=s._id(); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="560" y1="620" x2="1540" y2="300"><stop offset="0" stop-color="#c3a8ff" stop-opacity=".9"/><stop offset=".5" stop-color="#a77fe6" stop-opacity=".72"/><stop offset="1" stop-color="#9468cf" stop-opacity=".45"/></linearGradient>')
wide=lambda t:1.0+2.55*max(0,(t-T0-2)/(5*DF))
s.path(strip(lambda t:way(t)-wide(t),lambda t:min(way(t)+wide(t),EDGE+SH-.05),T0+2.05,T0+5*DF+2.5,40),f'url(#{i})')
car(-14.35,LW,'#7fd8c4'); pickup(6.4,-.1,'#8ec5f2')
car(T0,0,'#e3203f',now=True); car(-6.35,-LW-.2,'#bda4ee')

# solid marks: seen
s.path(pd([P(*at(t,0)[:2]) for t in np.linspace(T0-3*DP,T0-2.4,12)],False),stroke='#ffffff',sw=9)
for k in range(1,4): x,y=P(*at(T0-k*DP,0)[:2]); s.circle(x,y,19,'#ffffff'); s.circle(x,y,9,'#e3203f')
# dashed outlines: guessed
GH=['#ffe34f','#ffc552','#ffa869','#ff94a0','#e59bdc']
def ghost(k):
    tt=T0+k*DF; a=.62*math.atan((way(tt+.3)-way(tt-.3))/.6); x,z,h=at(tt,way(tt)); a+=h; q=GH[k-1]; g,w=.97,.95+.075*(k-1)
    W=lambda lx,lz,ly=0: P(x+g*lx*cos(a)-w*lz*sin(a),z+g*lx*sin(a)+w*lz*cos(a),g*ly); L=lambda q,y:[W(u,v,y) for u,v in q]; glass=mix(ROAD,'#d9c8ff',.3-.03*k)
    body=hull(L(B0,.34)+L(B1,.62)+L(B2,.94)); cab=hull(L(C0,.94)+L(C1,1.48)); u=union([body,cab],*W(-.3,0,1.05)); dash=f'{f1(20-k)} {f1(8+1.6*k)}'
    s.poly(u,'none',q,22,opacity=.17); s.poly(u,glass)
    roof=L(C1,1.48); s.poly(cab,mix(ROAD,'#d9c8ff',.13)); s.poly(roof,mix(ROAD,'#e6d9ff',.42-.04*k))
    s.path(inner(cab,body,4),stroke=q,sw=4); s.path(inner(roof,hull(u),6),stroke=q,sw=4)
    s.raw(f'<path d="{pd(u)}" fill="none" stroke="{q}" stroke-width="{f1(8.4-.4*k)}" stroke-dasharray="{dash}" stroke-linejoin="round"/>')
    for m in (-1.32,1.34): s.poly(ring(W,m,-.99,.42),mix(ROAD,NIGHT,.4),q,5); s.poly(ring(W,m,-1.,.42,.3),q)
    x,y=W(-.46,0,1.48); s.label(x,y,str(k),size=42,color='#ffffff',weight=800)
for k in range(5,0,-1): ghost(k)

# mint corner marks: the nearby cars it watches too
def marks(pts,l=26,m=15,up=15):
    xs,ys=[p[0] for p in pts],[p[1] for p in pts]; x,y,w,h=min(xs)-m,min(ys)-up,max(xs)-min(xs)+2*m,max(ys)-min(ys)+m+up
    for i in (0,1):
        for j in (0,1): X,Y,a,b=x+w*i,y+h*j,l*(1-2*i),l*(1-2*j); s.path(f'M{f1(X+a)} {f1(Y)}H{f1(X)}V{f1(Y+b)}',stroke=MINT,sw=7)
    return x,y,x+w,y+h
m0,m1,m3=marks(BOX[0]),marks(BOX[1]),marks(BOX[3],up=-1)
s.path(f'M{f1(m3[2]+6)} {f1(m3[1]+16)}L{f1(m3[2]+52)} 650',stroke=MINT,sw=6); s.path(f'M{f1(m1[0]+4)} {f1(m1[3]+8)}L{f1(m1[0]-28)} 624',stroke=MINT,sw=6)

# ================================================================== tower: window frame and desk
TEAL=c.d; TD,TL=darken(TEAL,.36),lighten(TEAL,.3); DESK='#5fc4b2'
s.poly([(-4,-4),(2,-4),(44,850),(-4,850)],TD); s.poly([(2,-4),(12,-4),(58,850),(44,850)],TL)
s.poly([(1604,-4),(1600,-4),(1560,850),(1604,850)],TD); s.poly([(1590,-4),(1600,-4),(1560,850),(1546,850)],TL)
s.rect(-4,-4,1608,40,TD); s.rect(-4,34,1608,9,TL)
s.poly([(6,42),(74,42),(12,150)],TL); s.poly([(1594,42),(1526,42),(1588,150)],TL)                       # corner plates and rivets
for x,y in ((30,56),(56,54),(20,92),(1570,56),(1544,54),(1580,92)): s.circle(x,y,5.5,TD)
for k in range(17): s.circle(50+k*93.75,15,5,TL)
for r,o in ((132,.2),(98,.26)): s.circle(1108,812,r,'#fff0a0',opacity=o)                   # the small AI glows
s.rect(-4,846,1608,60,DESK); s.rect(-4,846,1608,8,lighten(TEAL,.6)); s.rect(-4,902,1608,102,TEAL); s.rect(-4,902,1608,8,darken(TEAL,.22))
# ---------- desk front: switches, sliders, a round radar screen
def button(x,y,r,col): s.circle(x+1,y+4,r+4,darken(TEAL,.42)); s.circle(x,y,r,darken(col,.25)); s.circle(x-1,y-3,r-2,col); s.path(f'M{f1(x-r*.55)} {f1(y-r*.4)}a{f1(r*.6)} {f1(r*.6)} 0 0 1 {f1(r*.5)} {f1(-r*.38)}',stroke=lighten(col,.65),sw=r*.22)
def slider(x,v,col): s.rect(x-5,924,10,54,darken(TEAL,.5),r=5); y=930+40*v; s.rect(x-15,y-7,30,18,darken(col,.28),r=5); s.rect(x-15,y-9,30,15,col,r=5)
s.circle(102,953,38,darken(TEAL,.5)); s.circle(100,950,37,TL); s.circle(100,950,31,'#10394a'); s.circle(100,950,20,'none',stroke='#2f9f94',sw=3); s.circle(100,950,8,'#2f9f94'); s.poly([(100,950),(131,950),(122,928)],'#7ff0cf',opacity=.55); s.line(100,950,122,928,'#a6f5df',4); s.circle(86,936,4.5,YEL); s.circle(114,964,4.5,c.a)
for k,q in enumerate((c.a,YEL,'#fff5e6',MINT,'#ff8f4a')): button(176+k*46,951,15,q)
for k,(v,q) in enumerate(((.7,'#fff5e6'),(.25,YEL),(.5,'#fff5e6'),(.1,c.a))): slider(428+k*42,v,q)
for k,q in enumerate((YEL,'#fff5e6',c.a)): button(1240+k*46,951,15,q)
s.rect(1378,920,170,62,darken(TEAL,.3),r=12); s.raw('<g fill="%s">'%darken(TEAL,.62)+''.join(f'<circle cx="{1394+i*17.2:.1f}" cy="{934+j*17}" r="5"/>' for i in range(9) for j in range(3))+'</g>')
# ---------- on the desk: a mug, field glasses, a prickly friend
s.ellipse(138,889,52,8,NIGHT,opacity=.25); s.path('M152 838c30 -6 34 34 0 32',stroke='#c22038',sw=9); s.path('M88 826H152V876q0 12 -12 12H100q-12 0 -12 -12Z',c.a); s.path('M132 826H152V876q0 12 -12 12H122Q134 866 132 826Z',darken(c.a,.25)); s.ellipse(120,826,32,7,lighten(c.a,.35)); s.ellipse(120,827,26,4.6,'#4a2318'); s.rect(96,846,36,9,'#fff5e6',r=4)
for x in (110,128): s.path(f'M{x} 816q-7 -7 0 -14t0 -12',stroke='#fff5e6',sw=5,opacity=.75)
with s.at(-26,0):
    s.ellipse(268,889,70,8,NIGHT,opacity=.25)
    for x in (236,286): s.poly([(x-15,836),(x+15,836),(x+24,888),(x-24,888)],'#2b2150','#2b2150',6); s.poly([(x+5,836),(x+15,836),(x+24,888),(x+6,888)],'#1d1238'); s.rect(x-14,822,28,14,'#55418c',r=5); s.rect(x-25,874,50,9,YEL,r=3); s.path(f'M{x-10} 846L{x-14} 866',stroke='#8d7fd6',sw=5)
    s.rect(248,846,26,17,'#55418c',r=5); s.circle(261,846,8,YEL)
with s.at(-30,0):
    s.ellipse(382,889,40,7,NIGHT,opacity=.25); s.rect(364,800,34,58,'#3aa77f',r=17); s.path('M388 802a17 17 0 0 1 10 15V858H384Z','#2a7f66'); s.path('M398 842h14a9 9 0 0 0 9 -9v-13',stroke='#3aa77f',sw=13); s.path('M364 834h-10a8 8 0 0 1 -8 -8v-8',stroke='#3aa77f',sw=12)
    for x,y in ((374,814),(385,824),(375,834),(388,842)): s.path(f'M{x-4} {y-4}l4 4l4 -4',stroke='#d9ffe9',sw=3)
    s.circle(381,798,9,'#ff6f9c'); s.circle(379,796,4,'#ffd0de'); s.path('M352 852H410L402 889H360Z','#d2643f'); s.path('M390 852H410L402 889H386Z','#a0453a'); s.rect(348,846,66,12,'#ee8a5c',r=4)
# ---------- the AIs, each one a box; the area of each front follows the number of adjustable numbers in the paper
def box(x,y,w,col,on=False,dk=None):
    """an AI in a box: x = left, y = foot, w = width and height of the front"""
    d,e=w*.24,w*.15; dk,lt=dk or darken(col,.3),lighten(col,.4)
    s.poly([(x+6,y+4),(x+w+d+22,y+4),(x+w+d+30,y-e*.5),(x+w,y-e)],NIGHT,opacity=.25)
    s.poly([(x+w-8,y-w+4),(x+w-4,y-w+4),(x+w+d,y-w-e),(x+w+d,y-e),(x+w-8,y)],dk); s.poly([(x+5,y-w+4),(x+d+4,y-w-e),(x+w+d,y-w-e),(x+w-4,y-w+4)],lt)
    s.rect(x,y-w,w,w,col,r=w*.09); s.path(f'M{f1(x+w*.06)} {f1(y-w*.55)}V{f1(y-w*.94)}H{f1(x+w*.4)}',stroke=lt,sw=w*.035)
    s.rect(x+w*.11,y-w*.86,w*.78,w*.5,darken(col,.55),r=w*.07); s.rect(x+w*.15,y-w*.82,w*.7,w*.42,'#241a4a' if on else '#3a2f58',r=w*.04)
    for j in range(3): s.rect(x+w*.13,y-w*(.27-.075*j),w*.3,w*.034,darken(col,.35),r=2)
    return x+w*.15,y-w*.82,w*.7,w*.42
for bx,bw in ((688,157),(872,126)):                                                    # the bigger ones: switched off, plug pulled
    x,y,w,h=box(bx,888,bw,'#a48cc4'); s.poly([(x+w*.12,y+h),(x+w*.44,y),(x+w*.66,y),(x+w*.34,y+h)],'#ffffff',opacity=.12)
    s.circle(bx+bw*.62,888-bw*.18,bw*.055,'#6b5a88'); s.circle(bx+bw*.8,888-bw*.18,bw*.075,'#6b5a88'); s.line(bx+bw*.8,888-bw*.18,bx+bw*.8,888-bw*.235,'#cfc0e4',4)
x,y,w,h=box(1036,888,118,'#fff3df',True,'#dcb48e')                                             # the small one: awake, and wired to the pen
s.path(f'M{x+8} {y+h-10}L{x+30} {y+h-14}',stroke='#ffffff',sw=4); [s.circle(x+8+k*11,y+h-10-k*2,4,'#ffffff') for k in range(3)]
s.path(f'M{x+38} {y+h-16}Q{x+58} {y+h-20} {x+74} {y+12}',stroke=YEL,sw=6,dash='9 6',cap='butt')
s.circle(1036+72,888-24,7,'#37d67a'); s.circle(1036+94,888-24,9,c.a); s.line(1076,768,1068,734,INK,5); s.circle(1067,730,9,YEL)
for r in (18,29): s.path(f'M{1067-r*.8:.0f} {730-r*.6:.0f}A{r} {r} 0 0 1 {1067+r*.8:.0f} {730-r*.6:.0f}',stroke=YEL,sw=4.5)
for x0,x1,y1 in ((700,646,934),(884,972,938)):                                       # cords hang loose over the edge of the desk
    s.path(f'M{x0} 880C{x0-16 if x1<x0 else x0+30} 900 {x1} 884 {x1} {y1}',stroke='#2a1840',sw=7)
    for d in (-6,6): s.rect(x1+d-2.5,y1+22,5,14,'#ffd98c',r=1.5)
    s.path(f'M{x1-13} {y1+24}V{y1+6}q0 -9 9 -9h8q9 0 9 9V{y1+24}Z','#2a1840'); s.rect(x1-9,y1+4,5,13,'#6b5a88',r=2)
# ================================================================== Chip draws; the stopwatch ticks
CX,CY,CS=1372,654,290; COL='#ffb52e'
hx,hy=1262,452; tx,ty=1372,334; an=math.atan2(ty-hy,tx-hx); q=lambda u,v:(tx-u*cos(an)-v*sin(an),ty-u*sin(an)+v*cos(an))
bz=lambda p,u:tuple((1-u)**3*a+3*u*(1-u)**2*b_+3*u*u*(1-u)*d+u**3*e for a,b_,d,e in zip(*p)); B=(q(196,0),(1150,560),(1096,640),(1140,760))
pts=[(lambda v,w:(v[0]+13*cos(w),v[1]+13*sin(w)))(bz(B,k/220),k*.68) for k in range(221)]                # curly cord
s.path(pd(pts,False),stroke='#8a5a10',sw=9); s.path(pd(pts,False),stroke=YEL,sw=5.5)
s.ellipse(1140,771,20,5,'#d9b48e'); s.rect(1125,752,30,18,'#2a1840',r=5); s.rect(1130,756,6,10,'#6b5a88',r=2)      # socket on the small AI
s.arm(CX-.47*CS,CY+.09*CS,1176,600,hx,hy,CS,COL); s.arm(CX+.47*CS,CY+.09*CS,1604,700,1552,790,CS,COL)
s.ellipse(CX,892,120,9,NIGHT,opacity=.22)
s.chip(CX,CY,CS,arms=False,color=COL,shoes='#e3203f',hat='headset',shadow=False,look=(-4,-6))
for r,o in ((44,.22),(26,.42)): s.circle(tx,ty,r,'#fff6c0',opacity=o)
s.poly([q(2,0),q(26,-9),q(26,9)],YEL,YEL,2); s.poly([q(24,-9),q(24,9),q(48,16),q(48,-16)],'#b9a8e6'); s.poly([q(24,2),q(24,9),q(48,16),q(48,5)],'#8f7cc8')
s.poly([q(46,-16),q(46,16),q(190,16),q(190,-16)],'#ffffff'); s.poly([q(46,5),q(46,16),q(190,16),q(190,5)],'#d5cbee'); s.poly([q(48,-18),q(48,18),q(66,18),q(66,-18)],c.a); s.poly([q(176,-18),q(176,18),q(196,18),q(196,-18)],c.a,c.a,4)
for a in (0,45,90,180,225,270,315): s.line(tx+30*cos(rad(a+10)),ty+30*sin(rad(a+10)),tx+(46 if a%90 else 54)*cos(rad(a+10)),ty+(46 if a%90 else 54)*sin(rad(a+10)),'#fff6c0',5)
s.glove(hx,hy,CS)
for k in range(4): a,b=q(122+k*13,-17),q(125+k*13,13); s.line(*a,*b,'#d9d3ee',15.5); s.line(*a,*b,'#ffffff',11.5)      # fingers round the pen
s.glove(1550,784,CS); s.prop('stopwatch',1540,742,112,rotate=8); s.line(1566,792,1545,780,'#d9d3ee',21); s.line(1567,790,1546,778,'#ffffff',17)
s.tag(232,737,'Last 3 seconds',fill='#ffffff',size=34); s.tag(800,316,'Next 5 seconds',fill=YEL,size=42); s.tag(836,640,'Nearby cars',fill=MINT,size=34)
def plate(x,t,col): 
    w=text_w(t,34,700)+74; s.rect(x-w/2+3,929,w,50,darken(TEAL,.5),r=12); s.rect(x-w/2,924,w,50,col,r=12); s.label(x,949,t,size=34,color=INK)
    for d in (-1,1): s.circle(x+d*(w/2-16),949,5,darken(col,.35))
plate(810,'Bigger AIs','#dccff0'); plate(1098,'Small AI','#fff3df')
s.save('/home/user/sky-book/art/wyoming-katariya-1.svg')
