import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import numpy as np, re

s=Scene('princeton-narasimhan-1','marigold',title='A railway that splits like a tree',
  desc='Seen from above, one railway track splits at three forks like a tree. Red signals and striped barriers mark the dead ends. Chip drives a steam engine that pulls cars numbered 4, 9, 10 and 13, and looks through a telescope along one glowing track to a station marked 24.')
c=s.c; R=random.Random(7)
INK='#3a0c2a'; CREAM='#fff6dc'; GREEN='#12b886'; REDD='#e0264b'
GOLD='#ffd21f'; WINE='#7a1a48'; DEEP='#4a1033'

# =================================================================== camera: looking down on a big plain
CX,YH,HC=800.,-620.,1620.; F=HC*1.0
def P(X,Z,h=0): k=F/Z; return CX+X*k, YH+(HC-h)*k
def K(y): return (y-YH)/HC                       # size of one ground unit at picture row y
def U(x,y): k=K(y); return (x-CX)/k, F/k         # picture point -> ground

def smooth(pts,n=26):
    """Catmull-Rom curve through picture points"""
    p=[np.array(q,float) for q in pts]; p=[2*p[0]-p[1]]+p+[2*p[-1]-p[-2]]; out=[]
    for a,b,d,e in zip(p,p[1:],p[2:],p[3:]):
        for t in np.linspace(0,1,n,endpoint=False): out.append(.5*((2*b)+(-a+d)*t+(2*a-5*b+4*d-e)*t*t+(-a+3*b-3*d+e)*t**3))
    out.append(p[-2]); return out
class Line:
    """a track centre line on the ground, evenly spaced"""
    def __init__(l,pts,step=9,ground=False):
        g=np.array(pts if ground else [U(*q) for q in smooth(pts)]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(g,axis=0).T))]; n=max(8,int(d[-1]/step)); t=np.linspace(0,d[-1],n)
        l.p=np.c_[np.interp(t,d,g[:,0]),np.interp(t,d,g[:,1])]; l.d=t; l.L=d[-1]; v=np.gradient(l.p,axis=0); l.t=v/np.hypot(*v.T)[:,None]; l.n=np.c_[-l.t[:,1],l.t[:,0]]
    def at(l,u,off=0):
        u=max(0,min(l.L,u)); x=np.interp(u,l.d,l.p[:,0]),np.interp(u,l.d,l.p[:,1]); t=np.array((np.interp(u,l.d,l.t[:,0]),np.interp(u,l.d,l.t[:,1]))); t/=np.hypot(*t); n=np.array((-t[1],t[0])); return np.array(x)+n*off,t,n
    def near(l,x,y): q=np.array(U(x,y)); return l.d[np.argmin(np.hypot(*(l.p-q).T))]
    def band(l,a,b,u0=0,u1=None,h=0,taper=0):
        """strip between two offsets, as a picture path; taper: length over which it grows from a point"""
        u1=l.L if u1 is None else u1; m=(l.d>=u0-1e-6)&(l.d<=u1+1e-6); q=l.p[m]; n=l.n[m]
        if taper: n=n*(.45+.55*np.sin(np.clip((l.d[m]-u0)/taper,0,1)*math.pi/2))[:,None]
        A=[P(*z,h) for z in q+n*a]; B=[P(*z,h) for z in q+n*b]; return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in A+B[::-1])+'Z'
def ground_path(pts,close=True):
    """smooth closed outline on the ground, given as picture points"""
    m=[((u[0]+v[0])/2,(u[1]+v[1])/2) for u,v in zip(pts,pts[1:]+pts[:1])]
    return f'M{f1(m[-1][0])} {f1(m[-1][1])}'+''.join(f'Q{f1(u[0])} {f1(u[1])} {f1(v[0])} {f1(v[1])}' for u,v in zip(pts,m))+'Z'

# =================================================================== numbers as solid blocks
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
_f=instantiateVariableFont(TTFont('/home/user/sky-book/fonts/Gabarito.ttf'),{'wght':900}); _gs=_f.getGlyphSet(); _cm=_f.getBestCmap()
def contours(t):
    """closed outlines of a word as points (1000 units per em, y up), and its width"""
    X=0; out=[]
    for ch in t:
        g=_gs[_cm[ord(ch)]]; pen=DecomposingRecordingPen(_gs); g.draw(pen); cur=[]
        for op,p in pen.value:
            if op=='moveTo': cur=[p[0]]
            elif op=='lineTo': cur.append(p[0])
            elif op=='qCurveTo':
                for q,e in decomposeQuadraticSegment(p):
                    b=cur[-1]; cur+=[((1-u)**2*b[0]+2*u*(1-u)*q[0]+u*u*e[0],(1-u)**2*b[1]+2*u*(1-u)*q[1]+u*u*e[1]) for u in (.2,.4,.6,.8,1)]
            elif op=='curveTo':
                b,(q,r,e)=cur[-1],p; cur+=[tuple((1-u)**3*b[m]+3*u*(1-u)**2*q[m]+3*u*u*(1-u)*r[m]+u**3*e[m] for m in (0,1)) for u in (.125,.25,.375,.5,.625,.75,.875,1)]
            elif op in('closePath','endPath'):
                if cur[0]==cur[-1]: cur=cur[:-1]
                out.append([(x+X,y) for x,y in cur])
        X+=g.width
    return out,X
def number(t,x,y,size,col,top,side,ex=(5,-13)):
    """a big number standing at x (middle), y (foot); its thickness goes back and up, with a lit top and a shaded side"""
    cs,w=contours(t); k=size/1000; S=[[(x-w*k/2+a*k,y-b*k) for a,b in c_] for c_ in cs]; vx,vy=ex; faces=[]
    for c_ in S:
        for (x0,y0),(x1,y1) in zip(c_,c_[1:]+c_[:1]):
            dx,dy=x1-x0,y1-y0; L=math.hypot(dx,dy)
            if L<1e-6: continue
            nx,ny=dy/L,-dx/L                                           # points out of the letter
            if nx*vx+ny*vy>0: faces.append(((x0+x1)*vx+(y0+y1)*vy,top if -ny>abs(nx)*.9 else side,[(x0,y0),(x1,y1),(x1+vx,y1+vy),(x0+vx,y0+vy)]))
    run=[]
    def flush():
        if run: s.path(''.join('M'+'L'.join(f'{f1(p)} {f1(q)}' for p,q in z)+'Z' for z in run[1]),run[0],run[0],.7)
    for _,q,z in sorted(faces,key=lambda f:f[0]):
        ar=sum(a0*b1-a1*b0 for (a0,b0),(a1,b1) in zip(z,z[1:]+z[:1])); z=z if ar>0 else z[::-1]
        if run and run[0]==q: run[1].append(z)
        else: flush(); run[:]=[q,[z]]
    flush(); s.path(''.join('M'+'L'.join(f'{f1(p)} {f1(q)}' for p,q in c_)+'Z' for c_ in S),col); return w*k

# =================================================================== the lines
F1,F2,F3=(908,690),(1074,514),(1016,396)
TRUNK=[(268,292),(212,344),(132,406),(80,498),(70,612),(114,730),(232,826),(414,872),(612,858),(776,796),F1]
S1=[(776,796),F1,(966,614),(1040,566),F2]
S2=[(1040,566),F2,(1072,464),(1034,430),F3]
S3=[(1034,430),F3,(1052,364),(1150,356),(1262,368),(1362,370),(1417,350),(1424,322),(1424,296)]
R1=[(776,796),F1,(976,634),(1076,640),(1190,708),(1310,788),(1436,834)]
R2=[(1040,566),F2,(1130,476),(1230,480),(1340,520),(1436,570),(1526,600)]
R3=[(1034,430),F3,(985,360),(910,338),(830,332),(764,340)]
MAIN=TRUNK[:-1]+S1[1:-1]+S2[1:-1]+S3[1:]            # trunk and golden line are one smooth curve
def relaxed(pts,sigma=26,step=6):
    """evenly spaced ground points with the sharpest bends ironed out"""
    p=Line(pts).p if step==9 else Line(pts,step).p; m=int(3*sigma/step); w=np.exp(-.5*(np.arange(-m,m+1)*step/sigma)**2); w/=w.sum()
    q=np.vstack([2*p[0]-p[m:0:-1],p,2*p[-1]-p[-2:-m-2:-1]]); return np.c_[np.convolve(q[:,0],w,'valid'),np.convolve(q[:,1],w,'valid')]
main=Line(relaxed(MAIN),ground=True)
def mk(pts,skip): return Line([U(*q) for q in smooth(pts)[26*skip:]],ground=True)
r1,r2,r3=[mk(q,1) for q in (R1,R2,R3)]
UF=main.near(*F1); trunk=Line(main.p[main.d<=UF+1],ground=True)
UE=trunk.near(640,852)                           # where the engine stands
gold=Line(main.p[main.d>UE+215],ground=True)

W=58                                             # half width of the stone bed
def ties(l,col,u0=0,u1=None,step=34,hw=46,w=13,h=0):
    u1=l.L if u1 is None else u1; d=''; u=u0+step*.4
    while u<u1-4:
        p,t,n=l.at(u); q=[p-n*hw-t*w/2,p-n*hw+t*w/2,p+n*hw+t*w/2,p+n*hw-t*w/2]; d+='M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in (P(*z,h) for z in q))+'Z'; u+=step
    s.path(d,col)
def rails(l,col,side,u0=0,u1=None,g=29,w=8,only=(1,-1)):
    for o in [g*q for q in only]: s.path(l.band(o-w/2-1,o+w/2+1,u0,u1,0),side); s.path(l.band(o-w/2,o+w/2,u0,u1,7),col)
# =================================================================== a small workshop for vehicles: u forward, w away from us, v up
class Veh:
    def __init__(b,line,u,h=0): b.o,b.t,b.n=line.at(u); b.h=h
    def p(b,u,w,v): q=b.o+b.t*u+b.n*w; return P(q[0],q[1],v+b.h)
    def k(b,u=0,w=0): q=b.o+b.t*u+b.n*w; return F/q[1]
    def face(b,pts,fill,stroke=None,sw=0): return s.poly([b.p(*q) for q in pts],fill,stroke,sw)
    def turned(b,pts):
        q=[b.p(*z) for z in pts]; return sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(q,q[1:]+q[:1]))
    def box(b,u0,u1,w0,w1,v0,v1,col,top=None,end=None,only=None):
        """draws the faces that we can see"""
        top=top or lighten(col,.3); end=end or darken(col,.28)
        for name,pts,q in (('far',[(u1,w1,v0),(u0,w1,v0),(u0,w1,v1),(u1,w1,v1)],col),('back',[(u0,w1,v0),(u0,w0,v0),(u0,w0,v1),(u0,w1,v1)],mix(col,end,.5)),('front',[(u1,w0,v0),(u1,w1,v0),(u1,w1,v1),(u1,w0,v1)],end),('near',[(u0,w0,v0),(u1,w0,v0),(u1,w0,v1),(u0,w0,v1)],col)):
            if b.turned(pts)<0 and (not only or name in only): b.face(pts,q)
        if not only or 'top' in only: b.face([(u0,w0,v1),(u1,w0,v1),(u1,w1,v1),(u0,w1,v1)],top)
    def tube(b,u0,u1,vc,r,col,wc=0,tones=None,n=40):
        """lying cylinder, painted in a few flat tones"""
        tones=tones or [darken(col,.42),darken(col,.24),col,lighten(col,.22),lighten(col,.5)]
        def tone(a): q=math.sin(a)*.86-math.cos(a)*.5; return 0 if q<-.62 else 1 if q<-.1 else 2 if q<.62 else 3 if q<.86 else 4 if q<.96 else 3
        runs=[]
        for i in range(n):
            a,z=2*math.pi*i/n,2*math.pi*(i+1)/n; q=[(u0,wc+r*math.cos(a),vc+r*math.sin(a)),(u1,wc+r*math.cos(a),vc+r*math.sin(a)),(u1,wc+r*math.cos(z),vc+r*math.sin(z)),(u0,wc+r*math.cos(z),vc+r*math.sin(z))]
            if b.turned(q)<=0: continue
            t=tone((a+z)/2)
            if runs and runs[-1][0]==t and abs(runs[-1][2]-a)<1e-6: runs[-1][2]=z
            else: runs.append([t,a,z])
        for t,a,z in runs:
            m=max(1,int(round((z-a)/(2*math.pi/n)))); A=[a+(z-a)*j/m for j in range(m+1)]; pts=[(u0,wc+r*math.cos(q),vc+r*math.sin(q)) for q in A]+[(u1,wc+r*math.cos(q),vc+r*math.sin(q)) for q in A[::-1]]; b.face(pts,tones[t],tones[t],1)
    def cap(b,u,vc,r,col,wc=0,n=32): b.face([(u,wc+r*math.cos(2*math.pi*i/n),vc+r*math.sin(2*math.pi*i/n)) for i in range(n)],col)
    def post(b,u,w,v0,v1,r0,r1,col,top=None,light=True):
        """standing cylinder or cone"""
        k=b.k(u,w); x0,y0=b.p(u,w,v0); x1,y1=b.p(u,w,v1); q=k*HC/F; a,z=r0*k,r1*k
        d=f'M{f1(x0-a)} {f1(y0)}A{f1(a)} {f1(a*q)} 0 0 0 {f1(x0+a)} {f1(y0)}L{f1(x1+z)} {f1(y1)}A{f1(z)} {f1(z*q)} 0 0 0 {f1(x1-z)} {f1(y1)}Z'; s.path(d,col)
        s.path(f'M{f1(x0+a*.25)} {f1(y0+a*q*.97)}A{f1(a)} {f1(a*q)} 0 0 0 {f1(x0+a)} {f1(y0)}L{f1(x1+z)} {f1(y1)}L{f1(x1+z*.25)} {f1(y1)}Z',darken(col,.28))
        if light: s.path(f'M{f1(x0-a*.6)} {f1(y0+a*q*.5-4)}L{f1(x1-z*.6)} {f1(y1+z*q*.8+4)}',stroke=lighten(col,.45),sw=max(3,a*.22))
        s.ellipse(x1,y1,z,z*q,top or lighten(col,.35))
    def disc(b,u,v,r,fill,w=0):
        x,y=b.p(u,w,v); a=b.p(u+1,w,v); d=b.p(u,w,v+1); s.raw(f'<circle r="{r}" fill="{fill}" transform="matrix({a[0]-x:.3f} {a[1]-y:.3f} {d[0]-x:.3f} {d[1]-y:.3f} {x:.1f} {y:.1f})"/>')
    def wheel(b,u,r,w,rim='#ffd21f',tyre='#241038',hub='#fff3c4',spokes=0):
        b.disc(u,r,r,tyre,w); b.disc(u,r,r*.78,rim,w); b.disc(u,r,r*.56,darken(rim,.55),w)
        for j in range(spokes): a=math.pi*j/spokes; b.face([(u+r*.6*math.cos(a+q),w,r+r*.6*math.sin(a+q)) for q in (-.13,.13,math.pi-.13,math.pi+.13)],rim)
        b.disc(u,r,r*.24,hub,w)

NAVY='#1b2566'; BLUE='#1e74d6'
def car(u,t,col,size=150):
    """a flat wagon that carries one big number"""
    b=Veh(trunk,u); L,B=66,50
    s.path(ground_path([b.p(*q) for q in ((-L,-B-4,0),(-L+20,-B-14,0),(L-10,-B-14,0),(L+12,-B,0),(L+14,B-20,0),(L-20,B-6,0),(-L,B-6,0),(-L-10,0,0))]),NIGHT,opacity=.34)
    for w in (B-4,-B+2):
        for uu in (-38,38): b.wheel(uu,19,w)
    b.box(-L+4,L-4,-B+8,B-8,20,34,'#241038')
    b.box(-L,L,-B,B,32,50,col,top=lighten(col,.42),end=darken(col,.3))
    x,y=b.p(0,-8,50); k=b.k()
    s.ellipse(x+7*k,y-1,text_w(t,size*k,900)*.52,13*k,darken(col,.45),opacity=.5)
    number(t,x,y+4*k,size*k,'#ffffff',mix(col,'#ffffff',.12),darken(col,.42),ex=(11*k,-22*k))
    return b
def link(u0,u1):
    a,b_=trunk.at(u0)[0],trunk.at(u1)[0]; x0,y0=P(*a,30); x1,y1=P(*b_,30); s.line(x0,y0,x1,y1,'#241038',9); s.line(x0,y0-2,x1,y1-2,'#8d7fd6',3)

def engine(u):
    """everything under and behind the boiler"""
    b=Veh(trunk,u)
    s.path(ground_path([b.p(*z) for z in ((-250,-30,0),(-262,-58,0),(-200,-70,0),(-60,-70,0),(90,-70,0),(200,-62,0),(262,-24,0),(270,12,0),(200,50,0),(-200,50,0))]),NIGHT,opacity=.36)
    for uu,r in ((-190,32),(-36,46),(66,46),(150,27)): b.wheel(uu,r,56)
    b.box(-262,196,-46,46,24,52,'#241038')
    # the cow catcher: a wedge of slats
    A,B=(-54,54); n0,n1=196,256
    b.face([(n0,B,6),(n1,0,4),(n1,0,14),(n0+4,B,58)],'#c4650a'); b.face([(n0,A,6),(n1,0,4),(n1,0,14),(n0+4,A,58)],'#ffb01f'); b.face([(n0+4,A,58),(n1,0,14),(n0+4,B,58)],'#ffd76a')
    for z in (.2,.42,.64,.84):
        lo=lambda q:(n0+(n1-n0)*q,A+(0-A)*q,5); hi=lambda q:(n0+4+(n1-n0-4)*q,A+(0-A)*q,58-44*q); b.face([lo(z-.035),lo(z+.035),hi(z+.035),hi(z-.035)],'#c4650a')
    b.box(-262,200,-62,62,52,64,'#ffb01f',top='#ffd76a',end='#d9780c')
    return b
def boiler(b):
    b.tube(-54,150,122,54,BLUE)
    for uu in (-6,60,126): b.tube(uu,uu+10,122,56.5,'#ffb01f')
    b.tube(150,190,122,58,NAVY); b.cap(190,122,58,lighten(NAVY,.16)); b.cap(191,122,40,NAVY)
    # lamp on the nose
    b.box(170,184,-7,7,176,188,'#120a30'); b.tube(158,196,200,15,'#ffb01f'); b.cap(196,200,15,'#fff8d0')
    # chimney, dome
    b.post(140,0,170,200,18,16,NAVY); b.post(140,0,196,216,18,30,NAVY,top='#120a30'); b.post(140,0,212,223,32,32,'#ffb01f',top='#120a30',light=False)
    x,y=b.p(52,0,172); k=b.k(52); b.post(52,0,168,184,31,31,'#ffb01f',light=False)
    s.path(f'M{f1(x-29*k)} {f1(y-11*k)}C{f1(x-29*k)} {f1(y-56*k)} {f1(x+29*k)} {f1(y-56*k)} {f1(x+29*k)} {f1(y-11*k)}A{f1(29*k)} {f1(22*k)} 0 0 1 {f1(x-29*k)} {f1(y-11*k)}Z','#ffc93c')
    s.path(f'M{f1(x+6*k)} {f1(y-44*k)}C{f1(x+24*k)} {f1(y-41*k)} {f1(x+29*k)} {f1(y-25*k)} {f1(x+29*k)} {f1(y-11*k)}A{f1(29*k)} {f1(22*k)} 0 0 1 {f1(x+4*k)} {f1(y+10*k)}Q{f1(x+19*k)} {f1(y-16*k)} {f1(x+6*k)} {f1(y-44*k)}Z','#e08a10'); s.path(f'M{f1(x-18*k)} {f1(y-20*k)}Q{f1(x-16*k)} {f1(y-36*k)} {f1(x-5*k)} {f1(y-38*k)}',stroke='#fff0b8',sw=6*k)
    # wheels and rods on our side
    for uu,r in ((-190,32),(150,27)): b.wheel(uu,r,-54)
    for uu in (-36,66): b.wheel(uu,46,-54,rim='#ff8a1f',spokes=4)
    b.face([(-42,-58,24),(72,-58,24),(72,-58,36),(-42,-58,36)],'#e9e4ff'); b.face([(-42,-58,24),(72,-58,24),(72,-58,28),(-42,-58,28)],'#a99be0')
    for uu in (-36,66): b.disc(uu,30,9,'#ffd21f',-59)

# =================================================================== small things that grow, float and stand
TEAL,TEAL2='#17b890','#0f9377'
def tree(x,y,h,col=TEAL,kind=0):
    """x,y = foot of the trunk"""
    dk,lt=darken(col,.26),lighten(col,.32); s.ellipse(x+h*.24,y+h*.02,h*.42,h*.09,NIGHT,opacity=.24)
    if kind==0:
        s.rect(x-h*.05,y-h*.34,h*.1,h*.35,'#6b2a3a',r=2); q=[(-.2,-.46,.23),(.2,-.46,.23),(0,-.7,.27)]
        s.raw(f'<g fill="{dk}">'+''.join(f'<circle cx="{f1(x+a*h)}" cy="{f1(y+b*h)}" r="{f1(r*h)}"/>' for a,b,r in q)+'</g><g fill="'+col+'">'+''.join(f'<circle cx="{f1(x+a*h-h*.035)}" cy="{f1(y+b*h-h*.045)}" r="{f1(r*h*.9)}"/>' for a,b,r in q)+'</g>')
        s.path(f'M{f1(x-h*.17)} {f1(y-h*.72)}a{f1(h*.19)} {f1(h*.19)} 0 0 1 {f1(h*.12)} {f1(-h*.14)}',stroke=lt,sw=max(3,h*.05))
    else:
        s.rect(x-h*.04,y-h*.2,h*.08,h*.21,'#6b2a3a',r=2)
        s.path(f'M{f1(x-h*.2)} {f1(y-h*.16)}C{f1(x-h*.26)} {f1(y-h*.5)} {f1(x-h*.1)} {f1(y-h*.86)} {f1(x)} {f1(y-h)}C{f1(x+h*.1)} {f1(y-h*.86)} {f1(x+h*.26)} {f1(y-h*.5)} {f1(x+h*.2)} {f1(y-h*.16)}Z',col)
        s.path(f'M{f1(x)} {f1(y-h)}C{f1(x+h*.1)} {f1(y-h*.86)} {f1(x+h*.26)} {f1(y-h*.5)} {f1(x+h*.2)} {f1(y-h*.16)}H{f1(x+h*.04)}C{f1(x+h*.12)} {f1(y-h*.5)} {f1(x+h*.06)} {f1(y-h*.8)} {f1(x)} {f1(y-h)}Z',dk)
def scallop(r,n,q=.36):
    """outline of a ruffled blossom"""
    d=''
    for i in range(n+1):
        a=2*math.pi*i/n; x,y=r*math.cos(a),r*math.sin(a); d+=f'M{f1(x)} {f1(y)}' if not i else f'A{f1(r*q)} {f1(r*q)} 0 0 1 {f1(x)} {f1(y)}'
    return d+'Z'
def blossom(i,tones):
    """a marigold head, 100 units across, kept in defs"""
    s.defs.append(f'<g id="{i}"><path d="{scallop(42,11)}" fill="{tones[0]}"/><path d="{scallop(31,9)}" fill="{tones[1]}" transform="rotate(14) translate(-2 -3)"/><path d="{scallop(19,7,.42)}" fill="{tones[2]}" transform="translate(-3 -5)"/><circle cx="-4" cy="-6" r="8" fill="{tones[3]}"/></g>')
blossom('pnaO',('#e85d00','#ff8a00','#ffb52a','#fff0a8')); blossom('pnaY',('#f29200','#ffbe1f','#ffe05a','#fff8c9'))
def bloom(x,y,r,which='O',rot=0,shade=True):
    if shade: s.ellipse(x+r*.12,y+r*.3,r*.98,r*.8,NIGHT,opacity=.2)
    s.raw(f'<use href="#pna{which}" transform="translate({f1(x)} {f1(y)}) rotate({rot}) scale({r/50:.3f})"/>')
def leaf(x,y,L,a,col=TEAL):
    with s.at(x,y,1,a): s.path(f'M0 0C{f1(L*.25)} {f1(-L*.3)} {f1(L*.75)} {f1(-L*.28)} {f1(L)} 0C{f1(L*.75)} {f1(L*.2)} {f1(L*.25)} {f1(L*.22)} 0 0Z',col); s.path(f'M0 0C{f1(L*.25)} {f1(L*.22)} {f1(L*.75)} {f1(L*.2)} {f1(L)} 0Z',darken(col,.24)); s.path(f'M{f1(L*.08)} 0H{f1(L*.8)}',stroke=lighten(col,.35),sw=max(3,L*.035))
def region(d): return s.clip(f'<path d="{d}"/>')
def field(pts,col,stripe,ang,gap=44,w=15,flowers=None,seed=1):
    """a field on the plain: furrows, or rows of marigolds, drawn in true perspective"""
    d=ground_path(pts); xs,ys=[q[0] for q in pts],[q[1] for q in pts]; s.path(d,col); s.raw(f'<g clip-path="{region(d)}">')
    g=[U(x,y) for x in (min(xs),max(xs)) for y in (min(ys),max(ys))]; mx,mz=np.mean([q[0] for q in g]),np.mean([q[1] for q in g]); D=max(math.hypot(q[0]-mx,q[1]-mz) for q in g)
    a=math.radians(ang); t,n=np.array((math.cos(a),math.sin(a))),np.array((-math.sin(a),math.cos(a))); dd=''; z=-D
    while z<D:
        l=[np.array((mx,mz))+n*(z+o)+t*u for o,u in ((-w/2,-D),(-w/2,D),(w/2,D),(w/2,-D))]
        if all(q[1]>700 for q in l): dd+='M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in (P(*q) for q in l))+'Z'
        z+=gap
    s.path(dd,stripe)
    s.raw('</g>')

def station(x,y):
    """the goal: a station hall with a round 24 on top. x,y = middle of the gate on the ground"""
    wall,wd,roof,rd,ring='#fff1d6','#ecc9b4','#1e74d6','#15529c','#ffb01f'
    s.path(f'M{x-160} {y+4}H{x+170}V{y+16}H{x-160}Z','#8c1f4f')
    for sx in (-1,1):                                                # wings
        a=x-150 if sx<0 else x+84; s.rect(a,y-74,66,78,wall); s.rect(a+48,y-74,18,78,wd); s.poly([(a-8,y-72),(a+8,y-110),(a+58,y-110),(a+74,y-72)],roof); s.poly([(a+36,y-110),(a+58,y-110),(a+74,y-72),(a+44,y-72)],rd)
        for k in (0,1): X=a+9+k*27; s.path(f'M{X} {y-14}V{y-42}a10 10 0 0 1 20 0V{y-14}Z','#3a7fe0'); s.path(f'M{X+3} {y-30}V{y-42}a7 7 0 0 1 5 -6',stroke='#bfe6ff',sw=4)
        s.line(a+33,y-110,a+33,y-160,'#7a3b1e',5); s.path(f'M{a+35} {y-160}q16 -7 34 3q-14 6 -5 14q-14 -5 -29 1Z','#e8478b' if sx<0 else '#17b890')
    s.path(f'M{x-90} {y+4}V{y-90}A90 90 0 0 1 {x+90} {y-90}V{y+4}Z',wall); s.path(f'M{x+52} {y+4}V{y-90}C{x+52} {y-130} {x+40} {y-160} {x+16} {y-178}A90 90 0 0 1 {x+90} {y-90}V{y+4}Z',wd)
    s.path(f'M{x-90} {y-90}A90 90 0 0 1 {x+90} {y-90}',stroke=roof,sw=15); s.rect(x-98,y-94,16,98,roof); s.rect(x+82,y-94,16,98,rd)
    s.path(f'M{x-68} {y+4}V{y-88}A68 68 0 0 1 {x+68} {y-88}V{y+4}Z',ring); s.path(f'M{x-59} {y+4}V{y-88}A59 59 0 0 1 {x+59} {y-88}V{y+4}Z',s.grad('#ffffff','#fff3a0','#ffd21f'))
    for a in (30,60,90,120,150): q=math.radians(a); s.line(x+22*math.cos(q),y-88-22*math.sin(q),x+59*math.cos(q),y-88-59*math.sin(q),'#ff9a1f',6)
    s.path(f'M{x-22} {y-88}A22 22 0 0 1 {x+22} {y-88}',stroke='#ff9a1f',sw=6); s.line(x-59,y-88,x+59,y-88,'#ff9a1f',7)
def goal(x,y,r):
    """the round sign with the target number"""
    s.burst(x,y,r*1.42,'#ffffff',n=20,inner=.86); s.circle(x+4,y+8,r+4,NIGHT,opacity=.3); s.circle(x,y,r+4,'#c4650a'); s.circle(x,y,r,'#ffb01f'); s.circle(x,y,r-15,BLUE); s.path(f'M{f1(x-r*.62)} {f1(y+r*.36)}A{f1(r*.72)} {f1(r*.72)} 0 0 0 {f1(x+r*.7)} {f1(y-r*.2)}A{f1(r*.95)} {f1(r*.95)} 0 0 1 {f1(x-r*.62)} {f1(y+r*.36)}Z','#15529c')
    for a in range(0,360,24): q=math.radians(a); s.circle(x+(r-7)*math.cos(q),y+(r-7)*math.sin(q),4.6,'#fff8d0')
    s.label(x,y+1,'24',size=r*1.14,color='#ffffff',weight=900)

def plant(i,seed,which):
    """a marigold bush seen from above, 100 units across, kept in defs"""
    r=random.Random(seed); q=[(r.uniform(-20,20),r.uniform(-14,14),r.uniform(24,31)) for _ in range(5)]
    cc=lambda dx,dy,f:''.join(f'<circle cx="{x+dx:.0f}" cy="{y+dy:.0f}" r="{z*f:.0f}"/>' for x,y,z in q)
    hd=[(-19,6,.40),(17,12,.43),(1,-15,.44)]; r.shuffle(hd)
    s.defs.append(f'<g id="{i}"><g fill="{NIGHT}" opacity=".25">{cc(9,14,1)}</g><g fill="#0c7a66">{cc(0,0,1)}</g><g fill="#17a085">{cc(-3,-5,.86)}</g>'+''.join(f'<use href="#pna{which[k%len(which)]}" transform="translate({x} {y}) rotate({r.randint(0,80)}) scale({z})"/>' for k,(x,y,z) in enumerate(hd))+'</g>')
for k,wh in enumerate(('OYO','YOY','OOY','OYO')): plant(f'pnaP{k}',k+3,wh)
def inside(p,poly):
    x,y=p; ok=False
    for (x0,y0),(x1,y1) in zip(poly,poly[1:]+poly[:1]):
        if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0: ok=not ok
    return ok
def flowerbed(pts,col,ang,gap=92,step=56,size=1.,seed=1,keep=()):
    """rows of marigold bushes on dark soil"""
    d=ground_path(pts); s.path(d,col); r=random.Random(seed); xs,ys=[q[0] for q in pts],[q[1] for q in pts]
    g=[U(x,y) for x in (min(xs),max(xs)) for y in (min(ys),max(ys))]; mx,mz=np.mean([q[0] for q in g]),np.mean([q[1] for q in g]); D=max(math.hypot(q[0]-mx,q[1]-mz) for q in g)
    a=math.radians(ang); t,n=np.array((math.cos(a),math.sin(a))),np.array((-math.sin(a),math.cos(a))); out=[]; m=[((u[0]+v[0])/2,(u[1]+v[1])/2) for u,v in zip(pts,pts[1:]+pts[:1])]; z=-D
    while z<D:
        u=-D+r.uniform(0,20)
        while u<D:
            q=np.array((mx,mz))+n*(z+r.uniform(-3,3))+t*u
            if q[1]>700:
                x,y=P(*q)
                if -40<x<1640 and y<1050 and inside((x,y),m) and not any(math.hypot(x-a_,y-b_)<c_ for a_,b_,c_ in keep): out.append((y,x,K(y)))
            u+=step
        z+=gap
    for y,x,k in sorted(out): s.raw(f'<use href="#pnaP{r.randrange(4)}" transform="translate({f1(x)} {f1(y)}) scale({k*size*r.uniform(.68,.8):.2f})"/>')

# =================================================================== sky, mountains, land
SX,SY=1424,318                                   # the gate of the station
s.sky('#ff8400','#ffb51f','#ffe98a','#fff4bd')

with s.at(SX,106,rotate=4): s.rays(0,0,'#fff6c4',n=26,r=1700,opacity=.40)
for x,y,w,q in ((-10,120,210,'#ffe9b5'),(452,86,220,'#fff3cf'),(790,164,170,'#ffe9b5'),(1100,84,236,'#fff3cf')): s.cloud(x,y,w,q)
s.mountains(256,'#f58f55',peaks=((300,96),(545,104),(760,84),(1040,112),(1290,96)),snow=False,width=1.6)
for x,h,w,q in ((420,158,1.22,'#d4476a'),(1168,164,1.3,'#d4476a'),(636,108,1.0,'#dd5570'),(905,134,1.38,'#dd5570')): s.mountains(262,q,peaks=((x,h),),width=w)
s.hills(218,'#f99a55',amp=14,n=6,seed=2,edge=False); s.hills(240,'#f47b4c',amp=10,n=5,seed=4,edge=False)
s.path('M-2 262Q400 240 800 252T1602 254V1002H-2Z',s.grad('#f4774a','#e85a4c','#d63f50','#bd2f52'))
# fields
field([(470,296),(560,268),(680,262),(760,284),(720,318),(600,330),(500,322)],'#d63f50','#c2334f',28,gap=40,w=16)
field([(860,262),(1010,256),(1060,290),(1000,322),(900,312),(840,290)],'#ff9d4a','#f5853f',-24,gap=40,w=16)
field([(590,400),(700,372),(800,372),(840,392),(740,400),(716,470),(640,480),(580,450)],'#cf3a55','#b92c50',62,gap=44,w=16)
field([(1160,404),(1330,392),(1500,400),(1640,420),(1640,560),(1540,560),(1440,520),(1300,452),(1180,440)],'#e0506e','#cd3d60',12,gap=46,w=18)
field([(1150,560),(1300,566),(1440,630),(1640,680),(1640,800),(1470,780),(1330,730),(1190,640)],'#f0704a','#e35a45',-22,gap=52,w=20)
flowerbed([(846,818),(960,752),(1060,742),(1160,776),(1300,872),(1420,940),(1660,948),(1660,1080),(640,1080),(720,930)],'#ea7438',62,gap=88,step=60,size=1.05)

# the lake inside the bend
LAKE=[(196,452),(236,398),(322,368),(420,362),(520,384),(572,428),(566,486),(506,528),(420,548),(330,560),(246,540),(200,500)]
def grow(pts,q): mx,my=np.mean([p[0] for p in pts]),np.mean([p[1] for p in pts]); return [(mx+(x-mx)*q,my+(y-my)*q) for x,y in pts]
s.path(ground_path(grow(LAKE,1.13)),'#c22f50'); s.path(ground_path(grow(LAKE,1.08)),'#ffd08a')
s.path(ground_path([(x,y-2) for x,y in LAKE]),'#0f57ad'); s.path(ground_path([(x,y+7) for x,y in grow(LAKE,.985)]),s.grad('#59b7ff','#2f8cf0','#1e74d6'))

# ripples, a boat, swans
for x,y,w in ((262,470,46),(290,526,56),(430,536,44),(470,440,44),(520,470,36),(360,404,50),(438,494,30)): s.path(f'M{x} {y}q{w*.25:.0f} -7 {w*.5:.0f} 0t{w*.5:.0f} 0',stroke='#bfe6ff',sw=5)
def boat(x,y,k):
    with s.at(x,y,k):
        s.path('M-62 14Q0 34 62 14L50 30Q0 44 -50 30Z','#1659b0'); s.path('M-6 -118L-6 -2L-66 -2Q-30 -50 -6 -118Z','#ffd21f'); s.path('M6 -130C54 -88 66 -40 58 -2H6Z','#ffffff'); s.path('M30 -104C56 -72 64 -36 58 -2H34C46 -36 44 -72 30 -104Z','#dfe4fb')
        s.rect(-4,-136,8,138,'#7a3b1e',r=3); s.path('M0 -136L30 -126L0 -116Z','#e0264b'); s.path('M-70 0H70L52 26Q0 36 -48 26Z','#e8478b'); s.path('M10 0H70L52 26Q24 32 4 32Z','#b92c66'); s.path('M-70 0H70L66 8H-65Z','#ffe3ef')
boat(338,476,.78)
for x,y,z,q in ((398,508,54,False),(500,440,40,True)): s.ellipse(x,y+z*.42,z*.56,z*.12,'#bfe6ff',opacity=.8); s.prop('swan',x,y,z,flip=q)

# the hill with the tunnel
def mound(x0,x1,y,h,col):
    d=f'M{x0} {y}C{x0+(x1-x0)*.12:.0f} {y-h*.3:.0f} {x0+(x1-x0)*.2:.0f} {y-h} {x0+(x1-x0)*.45:.0f} {y-h}C{x0+(x1-x0)*.7:.0f} {y-h} {x0+(x1-x0)*.8:.0f} {y-h*.35:.0f} {x1} {y}Z'; s.path(d,col)
    s.path(f'M{x0+(x1-x0)*.45:.0f} {y-h}C{x0+(x1-x0)*.7:.0f} {y-h} {x0+(x1-x0)*.8:.0f} {y-h*.35:.0f} {x1} {y}H{x0+(x1-x0)*.62:.0f}C{x0+(x1-x0)*.66:.0f} {y-h*.5:.0f} {x0+(x1-x0)*.56:.0f} {y-h*.9:.0f} {x0+(x1-x0)*.45:.0f} {y-h}Z',darken(col,.18))
mound(-60,190,300,120,'#d9455a'); mound(110,470,304,150,'#e2505a')
for x,y,h,q,kd in ((40,262,70,TEAL2,0),(96,282,58,TEAL,1),(-2,292,80,TEAL,0),(222,176,54,TEAL2,1),(262,164,66,TEAL,0),(306,174,56,TEAL2,1),(384,270,66,TEAL,0),(424,296,76,TEAL2,1),(352,240,52,TEAL2,1)): tree(x,y,h,q,kd)
TXU,TYU=272,298
s.path(f'M{TXU-56} {TYU}V{TYU-40}A56 56 0 0 1 {TXU+56} {TYU-40}V{TYU}Z','#7a1a48'); s.path(f'M{TXU-56} {TYU-3}V{TYU-43}A56 56 0 0 1 {TXU+56} {TYU-43}V{TYU-3}Z','#ffd9b0')
for a in range(0,181,20): q=math.radians(a); s.line(TXU+38*math.cos(q),TYU-43-38*math.sin(q),TXU+56*math.cos(q),TYU-43-56*math.sin(q),'#c98a6a',4)
s.path(f'M{TXU-38} {TYU}V{TYU-43}A38 38 0 0 1 {TXU+38} {TYU-43}V{TYU}Z','#2a0d2e')

# a village with a windmill
def house(x,y,w,wall,roof):
    h=w*.62; s.ellipse(x+w*.3,y,w*.7,w*.1,NIGHT,opacity=.2); s.rect(x-w/2,y-h,w,h,wall); s.rect(x+w*.2,y-h,w*.3,h,darken(wall,.16)); s.poly([(x-w*.6,y-h+2),(x-w*.36,y-h*1.95),(x+w*.36,y-h*1.95),(x+w*.6,y-h+2)],roof); s.poly([(x+w*.12,y-h*1.95),(x+w*.36,y-h*1.95),(x+w*.6,y-h+2),(x+w*.22,y-h+2)],darken(roof,.22)); s.rect(x-w*.34,y-h*.72,w*.2,h*.36,'#7fd0ff',r=2); s.rect(x-w*.04,y-h*.62,w*.18,h*.62,'#8c1f4f',r=2)
def mill(x,y,h,rot=18):
    s.ellipse(x+h*.18,y,h*.34,h*.06,NIGHT,opacity=.22); s.poly([(x-h*.2,y),(x-h*.12,y-h*.66),(x+h*.12,y-h*.66),(x+h*.2,y)],'#fff3dc'); s.poly([(x+h*.04,y),(x+h*.03,y-h*.66),(x+h*.12,y-h*.66),(x+h*.2,y)],'#e3c9c0'); s.path(f'M{f1(x-h*.15)} {f1(y-h*.64)}Q{x} {f1(y-h*.98)} {f1(x+h*.15)} {f1(y-h*.64)}Z',BLUE); s.path(f'M{f1(x+h*.02)} {f1(y-h*.8)}Q{f1(x+h*.12)} {f1(y-h*.78)} {f1(x+h*.15)} {f1(y-h*.64)}H{f1(x+h*.05)}Z',darken(BLUE,.25)); s.rect(x-h*.05,y-h*.2,h*.1,h*.2,'#8c1f4f',r=2); s.rect(x-h*.035,y-h*.46,h*.07,h*.1,'#7fd0ff',r=2)
    for a in range(4):
        with s.at(x,y-h*.7,1,rot+a*90): s.rect(-h*.012,-h*.5,h*.03,h*.5,'#7a3b1e'); s.poly([(h*.02,-h*.5),(h*.13,-h*.46),(h*.13,-h*.12),(h*.02,-h*.09)],'#ffffff'); s.line(h*.02,-h*.3,h*.13,-h*.29,'#e8c9d0',2.5)
    s.circle(x,y-h*.7,h*.045,'#ffb01f')
for x,y,w,a,q in ((520,300,46,'#fff1d6','#1e74d6'),(572,288,40,'#ffd9b0','#8c1f4f'),(590,322,52,'#fff1d6','#e0264b')): house(x,y,w,a,q)
mill(660,346,132)
for x,y,h,q,kd in ((490,322,56,TEAL,0),(548,330,44,TEAL2,1),(716,300,60,TEAL2,0),(744,288,54,TEAL,1),(700,276,48,TEAL2,1),(728,352,64,TEAL,0),(786,300,58,TEAL,0),(816,290,48,TEAL2,1)): tree(x,y,h,q,kd)
for x,y,h,q,kd in ((602,410,66,TEAL2,0),(630,448,78,TEAL,1),(606,506,70,TEAL2,0),(178,560,66,TEAL,1),(214,590,84,TEAL2,0),(560,566,60,TEAL,1)): tree(x,y,h,q,kd)

for x,y,h,q,kd in ((1556,500,58,TEAL,1),(1592,512,74,TEAL2,0)): tree(x,y,h,q,kd)
def tuft(x,y,k,col): s.path(f'M{f1(x-9*k)} {f1(y)}Q{f1(x-9*k)} {f1(y-9*k)} {f1(x-13*k)} {f1(y-14*k)}Q{f1(x-4*k)} {f1(y-10*k)} {f1(x-2*k)} {f1(y-3*k)}Q{f1(x-2*k)} {f1(y-14*k)} {f1(x+1*k)} {f1(y-21*k)}Q{f1(x+4*k)} {f1(y-13*k)} {f1(x+3*k)} {f1(y-3*k)}Q{f1(x+6*k)} {f1(y-11*k)} {f1(x+14*k)} {f1(y-13*k)}Q{f1(x+9*k)} {f1(y-7*k)} {f1(x+9*k)} {f1(y)}Z',col)
for x,y in ((158,640),(246,664),(330,640),(206,730),(300,700),(620,650),(610,606),(860,560),(700,640),(1180,610),(1000,470),(1130,300),(1290,430),(1380,650),(1500,740),(1240,560),(1420,480),(900,430),(560,350),(440,330),(330,330),(30,420),(24,700),(60,840),(560,972),(620,988),(500,990),(690,952),(1560,930),(1480,900),(24,360),(840,360)): tuft(x,y,K(y)*1.05,mix('#a3264f','#c93a50',max(0,(700-y)/500)))

# =================================================================== the lines, drawn from the stones up
def bed(l,edge='#a3264f',core=WINE): s.path(l.band(-W-9,W+9),edge); s.path(l.band(-W,W),core)
station(SX,SY); goal(SX,106,68)
for l in (r1,r2,r3,trunk): bed(l)
for l in (r1,r2,r3,trunk): ties(l,'#f0a878' if l is trunk else '#c46a6a')
for l in (r1,r2,r3,trunk): rails(l,'#ffe9d2',DEEP)
CUT=s.clip('<path d="M-10 -10H1330V319H1610V1010H-10Z"/>'); s.raw(f'<g clip-path="{CUT}">')
for w_,q in ((110,'#f98f3d'),(91,'#ffb52a'),(74,'#ffe45c')): s.path(gold.band(-w_,w_,taper=230),q)
s.path(gold.band(-W,W),'#fff6b8'); ties(gold,'#ff9a1f')
def leaves(l,o,far=111):
    """where a side rail leaves the glow of the main line"""
    for u in l.d:
        p=l.at(u,o)[0]
        if np.min(np.hypot(*(gold.p-p).T))>far: return u
for l in (r1,r2,r3):                                                  # the points: side tracks leave the main line
    for q in (1,-1): rails(l,'#ffb9a0','#c4501a',0,leaves(l,29*q)+10,only=(q,))
rails(gold,'#ffffff','#e2611a'); s.raw('</g>')

def barrier(l,turn=0):
    """striped stop across the end of a dead track; turn swings it a little so that we see its stripes"""
    b=Veh(l,l.L-4); q=math.radians(turn); b.t,b.n=b.t*math.cos(q)+b.n*math.sin(q),b.n*math.cos(q)-b.t*math.sin(q)
    a,z,t0,t1,v0,v1=-70,70,-13,13,30,74; n=7
    s.poly([b.p(*q) for q in ((t0,a-6,0),(t1+34,a-6,0),(t1+34,z-6,0),(t0,z-6,0))],NIGHT,opacity=.3)
    for w in (40,-40): b.box(t0+6,t1-6,w-8,w+8,0,v0+4,DEEP)
    for f in (lambda w0,w1:[(t0,w1,v0),(t0,w0,v0),(t0,w0,v1),(t0,w1,v1)],lambda w0,w1:[(t1,w0,v0),(t1,w1,v0),(t1,w1,v1),(t1,w0,v1)]):
        if b.turned(f(a,z))<0:
            b.face(f(a,z),'#ffe9ec')
            for i in range(-1,n,2):                                 # slanting stripes
                w=lambda i:max(a,min(z,a+(z-a)*i/n)); q=f(w(i),w(i+1)); hi=f(w(i+1),w(i+2)); lo0,lo1=q[0],q[1]
                e=[(q[0][0],w(i),v0),(q[0][0],w(i+1),v0),(q[0][0],w(i+2),v1),(q[0][0],w(i+1),v1)]; b.face(e,REDD)
    for e in ([(t0,a,v0),(t1,a,v0),(t1,a,v1),(t0,a,v1)],[(t1,z,v0),(t0,z,v0),(t0,z,v1),(t1,z,v1)]):
        if b.turned(e)<0: b.face(e,darken(REDD,.35))
    b.face([(t0,a,v1),(t1,a,v1),(t1,z,v1),(t0,z,v1)],'#ff8fa0')
    for w in (z-12,a+12): x,y=b.p(0,w,v1+13); k=b.k(); s.circle(x,y,25*k,'#ff9fae',opacity=.5); s.circle(x,y,15*k,'#ff2f4f'); s.circle(x-5*k,y-5*k,4.6*k,'#ffffff')

def sign(x,y,post,foot,text,ok,size=44,side=1):
    """signal lamp with a board that hangs off it like a flag. x,y = lamp; post = where its pole stands"""
    col=GREEN if ok else REDD; tw=text_w(text,size,800); gap=size*.44; h=size*1.75; r=size*.98; w=r+9+gap+tw+gap+7      # the same air on both sides of the sum
    s.ellipse(post+12,foot,r*.62,r*.16,NIGHT,opacity=.3); s.rect(post-8,y,16,foot-y,DEEP); s.rect(post-8,y,6,foot-y,'#93406b')
    x0=x if side>0 else x-w
    s.rect(x0+7,y-h/2+10,w,h,NIGHT,r=16,opacity=.28); s.rect(x0,y-h/2,w,h,col,r=16); s.rect(x0+7,y-h/2+7,w-14,h-14,CREAM,r=10)
    s.label(x+side*(r+9+gap+tw/2),y,text,size=size,color=INK,weight=800)
    s.circle(x+4,y+8,r+9,NIGHT,opacity=.28); s.circle(x,y,r+9,DEEP); s.circle(x,y,r+3,'#ffffff'); s.circle(x,y,r-4,col); s.path(f'M{f1(x-r*.62)} {f1(y-r*.2)}A{f1(r*.66)} {f1(r*.66)} 0 0 1 {f1(x-r*.1)} {f1(y-r*.65)}',stroke=lighten(col,.45),sw=r*.12)
    q=r*.42
    if ok: s.path(f'M{f1(x-q)} {f1(y+q*.05)}L{f1(x-q*.2)} {f1(y+q*.8)}L{f1(x+q*1.05)} {f1(y-q*.75)}',stroke='#ffffff',sw=r*.26)
    else: s.path(f'M{f1(x-q*.8)} {f1(y-q*.8)}L{f1(x+q*.8)} {f1(y+q*.8)}M{f1(x+q*.8)} {f1(y-q*.8)}L{f1(x-q*.8)} {f1(y+q*.8)}',stroke='#ffffff',sw=r*.26)

def steam(q,shade='#ffd9b8',dx=-3,dy=-6,f=.93):
    s.raw(f'<g fill="{shade}">'+''.join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x,y,r in q)+'</g><g fill="#ffffff">'+''.join(f'<circle cx="{f1(x+dx*r/20)}" cy="{f1(y+dy*r/20)}" r="{f1(r*f*.94)}"/>' for x,y,r in q)+'</g>')
steam([(742,591,12),(724,585,15),(702,584,19),(674,575,23),(650,556,21),(636,574,20),(612,546,30),(584,520,26),(588,550,24),(556,508,24)])
for l,q in ((r3,40),(r2,-38),(r1,-38)): barrier(l,q)
def signal(x,y,foot,r,ok=False):
    """the same lamp without a board"""
    col=GREEN if ok else REDD; s.ellipse(x+9,foot,r*.6,r*.16,NIGHT,opacity=.3); s.rect(x-6,y,12,foot-y,DEEP); s.rect(x-6,y,5,foot-y,'#93406b'); s.circle(x+3,y+6,r+7,NIGHT,opacity=.28); s.circle(x,y,r+7,DEEP); s.circle(x,y,r+2.5,'#ffffff'); s.circle(x,y,r-3,col); s.path(f'M{f1(x-r*.62)} {f1(y-r*.2)}A{f1(r*.66)} {f1(r*.66)} 0 0 1 {f1(x-r*.1)} {f1(y-r*.65)}',stroke=lighten(col,.45),sw=r*.12)
    q=r*.42; s.path(f'M{f1(x-q*.8)} {f1(y-q*.8)}L{f1(x+q*.8)} {f1(y+q*.8)}M{f1(x+q*.8)} {f1(y-q*.8)}L{f1(x-q*.8)} {f1(y+q*.8)}',stroke='#ffffff',sw=r*.26)
signal(892,268,322,29)
sign(1008,280,1134,318,'4 × 6 = 24',True,38)
sign(985,424,926,492,'13 − 9 = 4',True,40,-1)
sign(1212,424,1356,486,'13 − 6 = 7',False,40)
sign(956,526,884,626,'10 − 4 = 6',True,44,-1)
sign(1094,592,1232,676,'4 + 9 = 13',False,44)

for x,y,h,q,kd in ((1584,664,92,TEAL2,0),(1540,700,78,TEAL,1),(1600,726,86,TEAL,0)): tree(x,y,h,q,kd)
s.ellipse(1544,888,66,12,NIGHT,opacity=.26); s.prop('cow',1538,833,114)
def spark(x,y,z,col='#ffffff'): e=z*.22; s.path(f'M{f1(x)} {f1(y-z)}Q{f1(x+e*.6)} {f1(y-e*.6)} {f1(x+z)} {f1(y)}Q{f1(x+e*.6)} {f1(y+e*.6)} {f1(x)} {f1(y+z)}Q{f1(x-e*.6)} {f1(y+e*.6)} {f1(x-z)} {f1(y)}Q{f1(x-e*.6)} {f1(y-e*.6)} {f1(x)} {f1(y-z)}Z',col)
for x,y,z in ((914,772,16),(1026,664,13),(1156,500,15),(1502,352,15),(868,676,12),(1100,438,11),(846,742,10)): spark(x,y,z)
for x,y,z in ((420,182,13),(456,196,10),(386,204,10)): s.path(f'M{x-z*1.5:.0f} {y}Q{x-z*.7:.0f} {y-z} {x} {y}Q{x+z*.7:.0f} {y-z} {x+z*1.5:.0f} {y}',stroke='#ffffff',sw=5)

for x,y,h,q,kd in ((214,398,60,TEAL,1),(186,428,72,TEAL2,0)): tree(x,y,h,q,kd)
# =================================================================== the train
cars=[(UE-372-k*182,t,q) for k,(t,q) in enumerate((('13','#e8478b'),('10','#8a5cf6'),('9','#ff8a1f'),('4','#17b890')))]
for u,t,q in cars[::-1]: link(u-92,u+96); car(u,t,q,140)
link(cars[0][0]+60,UE-262)
b=engine(UE)
b.face([(-54,58,64),(-262,58,64),(-262,58,150),(-54,58,150)],'#123a7c'); b.face([(-262,62,64),(-262,-62,64),(-262,-62,150),(-262,62,150)],'#1857a8')
boiler(b)
CS=190; LEAN=5; cx,cy=b.p(-156,0,200); YC='#ffc928'
with s.at(cx,cy,1,LEAN):
    s.chip(0,0,CS,pose='stand',mood='happy',color=YC,shoes=c.d,shadow=False,arms=False,look=(5,-4))
    with s.at(0,0,CS/200):                                          # a driver's cap
        s.path('M-78 -98L-98 -138C-104 -176 104 -176 98 -138L78 -98Z',NAVY); s.path('M20 -166C70 -166 104 -158 98 -138L78 -98H34C60 -120 56 -150 20 -166Z','#111a4a'); s.path('M-84 -140C-70 -152 -40 -156 -14 -157',stroke='#5f6fc9',sw=8)
        s.rect(-80,-114,160,22,'#ffb01f',r=6); s.path('M20 -114H74a6 6 0 0 1 6 6V-98a6 6 0 0 1 -6 6H20Z','#e08a10'); s.path('M-72 -94Q0 -66 72 -94Q84 -84 70 -76Q0 -50 -70 -76Q-84 -84 -72 -94Z','#120a30'); s.path('M-56 -80Q-20 -68 20 -70',stroke='#5b4a9c',sw=5)
        s.circle(0,-124,19,'#ffd76a'); s.circle(0,-124,13,'#ffffff'); s.path('M0 -114V-124',stroke='#7a3b1e',sw=4); s.circle(0,-127,7,TEAL)
b.face([(-262,-62,64),(-50,-62,64),(-50,-62,150),(-262,-62,150)],BLUE)
b.face([(-250,-63,76),(-62,-63,76),(-62,-63,140),(-250,-63,140)],'#3f93ee'); b.face([(-243,-64,82),(-69,-64,82),(-69,-64,134),(-243,-64,134)],BLUE)
b.disc(-156,107,31,'#ffb01f',-65); b.disc(-156,107,25,CREAM,-65)
b.face([(-160,-66,86),(-152,-66,86),(-153,-66,106),(-159,-66,106)],'#7a3b1e')
for u_,v_,r_ in ((-164,108,9),(-148,108,9),(-156,117,11)): b.disc(u_,v_,r_,TEAL2 if u_>-150 else TEAL,-66)
b.face([(-270,-68,150),(-42,-68,150),(-42,-68,161),(-270,-68,161)],'#ffb01f'); b.face([(-270,-68,161),(-42,-68,161),(-42,-54,161),(-270,-54,161)],'#ffd76a')
# arms and spyglass
rot=lambda x,y:(cx+x*math.cos(math.radians(LEAN))-y*math.sin(math.radians(LEAN)),cy+x*math.sin(math.radians(LEAN))+y*math.cos(math.radians(LEAN)))
ex,ey=rot(24*CS/200,-16*CS/200); AIM=-23; ca,sa=math.cos(math.radians(AIM)),math.sin(math.radians(AIM))
on=lambda u,v=0:(ex+u*ca-v*sa,ey+u*sa+v*ca)
sx_,sy_=rot(.47*CS,.10*CS); hx,hy=on(92,8); s.arm(sx_,sy_,sx_+58,sy_+6,hx,hy,CS,YC)
with s.at(ex,ey,1,AIM):
    def tube(x,w,h,col): s.rect(x,-h/2,w,h,col,r=4); s.rect(x,h*.12,w,h*.38,darken(col,.3),r=4); s.rect(x+4,-h*.34,w-8,h*.16,lighten(col,.5),r=2)
    tube(4,16,30,'#241038'); tube(18,46,22,'#ffb01f'); tube(60,48,29,'#e8478b'); tube(58,9,33,'#ffd76a'); tube(106,58,37,'#e8478b'); tube(103,10,41,'#ffd76a'); tube(160,16,46,'#ffb01f'); s.ellipse(176,0,6,21,'#cfeeff')
def fist(x,y,r,rot=0):
    with s.at(x,y,r/20,rot):
        s.path('M-19 -8C-22 14 -12 22 2 22C16 22 24 12 21 -6Z','#d9d3ee')
        for k in range(4): s.rect(-20+k*10.4,-17+(1.5 if k in (0,3) else 0),10.6,32-(3 if k in (0,3) else 0),'#ffffff',r=5.3)
        for k in (1,2,3): s.line(-20+k*10.4,-8,-20+k*10.4,8,'#cfc7e8',2.2)
fist(*on(92,10),20,AIM)
lx,ly=rot(-.47*CS,.10*CS); gx,gy=b.p(-262,-62,160); s.arm(lx,ly,lx-46,ly+44,gx+20,gy-2,CS,YC); fist(gx+22,gy-1,19,-14)
for x,y,L,a,q in ((30,960,120,-62,TEAL2),(70,990,130,-20,TEAL),(18,985,110,-96,TEAL),(150,1000,120,-38,TEAL2),(236,1006,110,-18,TEAL),(210,1004,96,-128,TEAL),(330,1010,90,-40,TEAL2)): leaf(x,y,L,a,q)
for x,y,r,wh,ro in ((40,950,58,'O',10),(142,978,48,'Y',30),(236,986,40,'O',50),(66,1012,40,'Y',5),(318,1004,32,'Y',20)): bloom(x,y,r,wh,ro)
s.save('/home/user/sky-book/art/princeton-narasimhan-1.svg')
