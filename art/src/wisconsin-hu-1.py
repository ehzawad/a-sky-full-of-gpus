import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('wisconsin-hu-1','glacier',title='Practiced on the piano, tested on the rest of the orchestra',
  desc='On the stage of a blue concert hall stands a huge white grand piano. Behind it a glass tube marked English is filled with light up to 75.7 percent. A trumpet marked German, a kettledrum marked Hindi and a violin marked Arabic each have a tube of the same size with less light in it. Chip has left the piano stool and struggles with the violin, whose tube holds the least light, 49.0 percent.')
c=s.c; INK=c.ink; sin,cos,rad=math.sin,math.cos,math.radians
OR,YE,VI='#ff6a3d','#ffc83d','#7a5cf0'; MI,PI='#3fe0b5','#ff6fae'                    # the palette, plus mint and pink
G0,G1,G2,G3='#fff3b8','#ffd45a','#f2a530','#b56d18'                                   # gold, light to dark
WH,W2,W3,W4='#ffffff','#dbeaff','#b3cff8','#82aae8'                                   # white lacquer, light to dark
DK='#1b0f3b'

# ------------------------------------------------------------------ helpers
def ln(d,col,sw,**k): return s.path(d,stroke=col,sw=sw,**k)
def P(pts,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if close else '')
def inside(shape,*draw):
    """paths (d, fill[, options]) clipped to a shape, so that shading never leaves it"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d in draw: s.path(d[0],d[1],**(d[2] if len(d)>2 else {}))
    s.raw('</g>')
def lin(x1,y1,x2,y2,*stops):
    """linear gradient in canvas units; stops: (offset 0..1, colour[, opacity])"""
    i=s._id('u'); st=''.join(f'<stop offset="{o:.3f}" stop-color="{q[0]}"'+(f' stop-opacity="{q[1]}"' if len(q)>1 else '')+'/>' for o,*q in stops)
    s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}">{st}</linearGradient>'); return f'url(#{i})'
def glow(x,y,rx,ry,col,o):
    """soft light: a gradient that fades out, no blur"""
    i=s._id('s'); st=''.join(f'<stop offset="{q}" stop-color="{col}" stop-opacity="{o*v:.3f}"/>' for q,v in ((0,1),(.2,.74),(.4,.45),(.6,.22),(.8,.07),(1,0))); s.defs.append(f'<radialGradient id="{i}">{st}</radialGradient>'); s.ellipse(x,y,rx,ry,f'url(#{i})')
def bez(p,n=14): return [tuple((1-t)**3*p[0][i]+3*(1-t)**2*t*p[1][i]+3*(1-t)*t*t*p[2][i]+t**3*p[3][i] for i in (0,1)) for t in [k/n for k in range(n+1)]]
def curve(pts,start='M'):
    """a smooth line through all points"""
    d=f'{start}{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(len(pts)-1):
        a,b,c_,e=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
        d+=f'C{f1(b[0]+(c_[0]-a[0])/6)} {f1(b[1]+(c_[1]-a[1])/6)} {f1(c_[0]-(e[0]-b[0])/6)} {f1(c_[1]-(e[1]-b[1])/6)} {f1(c_[0])} {f1(c_[1])}'
    return d
class Cam:
    """a simple camera for the stage: x right, y up, z away from us. Upright lines stay upright."""
    def __init__(q,cx,cy,S,al,D): q.cx,q.cy,q.S,q.al,q.D=cx,cy,S,rad(al),D
    def k(q,Z): return q.D/(q.D+Z*cos(q.al))
    def __call__(q,X,Y,Z): k=q.k(Z); return (q.cx+q.S*X*k, q.cy-q.S*(Y*cos(q.al)+Z*sin(q.al))*k)
FRONT=868                                                        # front edge of the stage
cam=Cam(800,FRONT,335,20,9)
BASE,U=676,6.36                                                  # all four tubes start on this line, and one point of score is U units high on every tube
FL=692                                                           # where wall meets floor

# ================================================================== the hall: a wall of blue organ pipes
LIFT=28; s.rect(-2,-2,1604,1004,'#0f2472'); s.raw(f'<g transform="translate(0 {-LIFT})">')          # the whole stage sits a little higher, to leave room for the audience
s.rect(-2,LIFT-2,1604,FL+4-LIFT,s.grad('#0f2472','#17399c','#2a62d2'))
def pipe_(x,w,top,q,foot=FL-30):
    """one dim organ pipe with its mouth"""
    if top>0: s.ellipse(x+w/2,top,w/2,6,darken(q,.5))
    s.rect(x,top,w,foot-top,lin(x,0,x+w,0,(0,q),(.3,lighten(q,.16)),(.55,q),(1,darken(q,.40))))
    m=foot-70; s.path(f'M{f1(x+w*.16)} {f1(m-w*.66)}Q{f1(x+w*.5)} {f1(m-w*1.2)} {f1(x+w*.84)} {f1(m-w*.66)}V{f1(m)}H{f1(x+w*.16)}Z',lighten(q,.13)); s.rect(x+w*.16,m,w*.68,12,'#0b1a5a')
for i in range(37):
    x=i*44-14; q=abs(((i+1)%12)-6); pipe_(x,40,(-30 if q<2 else 26+q*34),('#2145ad','#1c3b99','#2850bf')[i%3])
s.rect(-2,FL-36,1604,40,'#122565'); s.rect(-2,FL-36,1604,6,'#3f6ad8')
glow(610,360,620,430,'#8fc4ff',.36); glow(1330,520,330,330,'#a9b8ff',.42)
for x0,x1,x2,o in ((560,250,900,.16),(1290,1120,1560,.15)): s.poly([(x0-22,-4),(x0+22,-4),(x2,FL+4),(x1,FL+4)],lin(0,0,0,FL,(0,'#ffffff',o*2.2),(1,'#ffffff',o*.5)))

# ---------- more instruments wait in the dim back row
D1,D2,D3='#3d64cf','#2c4eb4','#5b83ea'
def harp(x,y,k):
    with s.at(x,y,k):
        s.path('M-78 0H84V-16H-62Z',D2); s.path('M-70 -14L-54 -14L-54 -330Q-54 -352 -72 -352Z',D1)
        for i in range(13): a=-44+i*9.4; s.line(a,-300+i*8.4+abs(i-4)*3,a+2+i*2.2,-26-i*14,D3,2.6)
        s.path('M-46 -10L98 -250L74 -262L-66 -20Z',D1); s.path('M-72 -352C-40 -372 -20 -300 20 -292C54 -286 70 -300 98 -284L92 -246C60 -262 40 -254 8 -262C-30 -272 -46 -330 -66 -326Z',D3); s.circle(-70,-346,15,D3); s.circle(-70,-346,6,D2)
harp(64,FL+2,1.02)

# ================================================================== the stage floor
FLO,FLd='#f0964a','#c9652f'
s.rect(-2,FL,1604,FRONT-FL+2,s.grad('#cf6a34','#f09a4c'))
for j in range(-13,14):
    a,b=cam(j*.235,0,0),cam(j*.235,0,2.1); s.line(a[0],FRONT,b[0],FL,'#bd5f30',2.6)
Rf=random.Random(3)
for j in range(-13,13): z=Rf.uniform(.1,1.75); a,b=cam(j*.235,0,z),cam((j+1)*.235,0,z); s.line(*a,*b,'#bd5f30',2.6)
for j in range(-13,13):
    if Rf.random()<.34: z,w=Rf.uniform(0,.5),Rf.uniform(.5,1.3); s.poly([cam(j*.235,0,z),cam((j+1)*.235,0,z),cam((j+1)*.235,0,z+w),cam(j*.235,0,z+w)],'#ffb56a',opacity=.28)
s.rect(-2,FL,1604,16,'#8f3f22'); s.rect(-2,FL-4,1604,8,'#ffc27a')
glow(560,800,430,92,'#ffe3a0',.75); glow(1330,846,300,58,'#ffe3a0',.8)

# ================================================================== four glass tubes, one scale
TX={'English':186,'German':916,'Hindi':1082,'Arabic':1478}; TV={'English':75.7,'German':63.4,'Hindi':59.7,'Arabic':49.0}; TC={'English':OR,'German':YE,'Hindi':MI,'Arabic':PI}
def tube(cx,val,col,w=112):
    x=cx-w/2; y=BASE-val*U; T=BASE-100*U
    glow(cx,(y+BASE)/2,w*1.45,(BASE-y)*.66,col,.55)
    s.rect(cx-w*.42,FL+14,w*.84,96,lin(0,FL,0,FL+110,(0,col,.55),(1,col,0)))                                 # its shine on the floor
    s.rect(x,T,w,BASE-T,lin(x,0,x+w,0,(0,'#d6ecff',.55),(.2,'#a9d0ff',.22),(.7,'#a9d0ff',.16),(1,'#d6ecff',.42)))
    s.rect(x+5,y,w-10,BASE-y,lin(x,0,x+w,0,(0,darken(col,.10)),(.22,lighten(col,.34)),(.5,col),(1,darken(col,.20)))); s.rect(x+5,y,w-10,BASE-y,lin(0,y,0,BASE,(0,'#ffffff',.26),(.3,'#ffffff',0),(1,darken(col,.3),.26)))
    s.ellipse(cx,y,w/2-5,12,lighten(col,.78))
    rb=random.Random(int(val*10))
    for q in range(int(val/7)): s.circle(cx+rb.uniform(-34,34),rb.uniform(y+34,BASE-20),rb.uniform(3,7.5),'#ffffff',opacity=.42)
    s.path(''.join(f'M{f1(x+w-8)} {f1(BASE-k*10*U)}h-{24 if k%5 else 40}' for k in range(1,10)),stroke='#ffffff',sw=4,cap='butt',opacity=.72)
    s.rect(x+13,T+26,9,BASE-T-52,'#ffffff',r=4.5,opacity=.62); s.line(x,T,x,BASE,'#d8ecff',4,opacity=.9); s.line(x+w,T,x+w,BASE,'#d8ecff',4,opacity=.9)
    for yy,h,e in ((T-30,46,7),(BASE,20,11)): s.rect(x-e,yy,w+2*e,h,lin(x,0,x+w,0,(0,G2),(.25,G0),(.5,G1),(1,G3)),r=6); s.rect(x-e,yy+h-6,w+2*e,6,G3,r=3)
for n in TX: tube(TX[n],TV[n],TC[n])

# ================================================================== the tune: eight coloured notes, the same everywhere
TUNE=(6,4,2,3,5,7,3,1); TCOL=(OR,YE,'#22b58f',VI,PI,OR,'#2f8df0',VI)
# the tune floats up from the instruments: on the piano six of its eight notes are right, on the violin four
def tune(pts,hw,at_,wrong,fall,z=1,crumple=0):
    """a paper strip of music along pts; notes sit at the fractions at_; wrong ones have dropped off (fall: i -> x, y, turn)"""
    n=len(pts)-1; N=[]
    for i in range(n+1):
        a,b=pts[max(0,i-1)],pts[min(n,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; q=math.hypot(dx,dy) or 1; N.append((dy/q,-dx/q))
    W_=[hw*(1-crumple*abs(sin(i/n*math.pi*5.3+.6))**3) for i in range(n+1)]
    off=lambda i,u: (pts[i][0]+N[i][0]*W_[i]*u,pts[i][1]+N[i][1]*W_[i]*u); row=lambda u: [off(i,u) for i in range(n+1)]
    strip=lambda u,v,dx=0,dy=0: curve([(x+dx,y+dy) for x,y in row(u)])+curve([(x+dx,y+dy) for x,y in row(v)[::-1]],'L')+'Z'
    s.path(strip(-1,1,6,11),DK,opacity=.30); s.path(strip(-1,1),'#fffbea'); s.path(strip(-1,-.80),'#ecd9b4')
    for j in range(5): ln(curve(row(-.62+j*.31)),'#9385d8',2.8)
    for i,f in enumerate(at_):
        k=min(n,int(round(f*n))); u=(4-TUNE[i])*.155; x,y=off(k,u); a=math.degrees(math.atan2(N[k][0],-N[k][1])); g=TCOL[i]
        if i in wrong: x,y,a=fall[i]
        off_=i in wrong; q=INK if not off_ else '#ffffff'; dn=(u>0) and not off_
        with s.at(x,y,z,a):
            if dn: s.line(-11,3,-14,46,q,5.5); s.path('M-14 47Q5 38 0 20Q-2 32 -15 34Z',q)          # high notes hang their stem down, so that it stays on the paper
            else: s.line(11,-3,14,-46,q,5.5); s.path('M14 -47Q33 -38 27 -20Q25 -32 13 -34Z',q)
            with s.at(0,0,1,-18): s.ellipse(0,0,16 if off_ else 15,12.5 if off_ else 11.5,q); s.ellipse(-.6,-.6,12.4,9.2,g); s.ellipse(-4,-4,4.4,2.6,lighten(g,.65))
def smooth(seg,m=22):
    o=[]
    for q in seg: o+=bez(q,m)[(1 if o else 0):]
    return o

# ================================================================== the grand piano, computed from a small solid model
PH,TH=rad(26),rad(44); X0,Z0=-1.985,1.60; Wd,L=1.5,2.14; H0,H1,V0=.62,1.02,.44
def B(u,v,h):
    """a point of the piano: u from bass (far) to treble (near), v from the keys to the tail, h height"""
    return cam(X0+u*sin(PH)+v*cos(PH),h,Z0-u*cos(PH)+v*sin(PH))
def outline(o=0):
    """the harp shape seen from above, treble corner round the tail to the bass corner; o = inset"""
    a,b,z=Wd-o,L-o,o; e=L-1.95
    return [(a,0),(a,.62+e*.4)]+bez([(a,.62+e*.4),(a-.02,1.04+e*.6),(.98-o*.6,.98+e*.7-o*.3),(.84-o*.8,1.36+e*.9-o*.1)],30)[1:]+bez([(.84-o*.8,1.36+e*.9-o*.1),(.74-o*.8,1.66+e-o*.4),(.62-o*.4,b),(.36,b)],24)[1:]+bez([(.36,b),(.12+z*.5,b),(z,L-.13-o*.6),(z,L-.33-o*.5)],16)[1:]+[(z,0)]
flat=lambda pts,h:[B(u,v,h) for u,v in pts]
def cut(o,v0): q=outline(o); return [(q[0][0],v0)]+[p for p in q if p[1]>v0]+[(q[-1][0],v0)]
OB,IB=cut(0,V0),cut(.055,V0+.03)
def LB(u,v,d=0): return B(u*cos(TH)-d*sin(TH),v,H1+u*sin(TH)+d*cos(TH))      # the open lid, hinged along the bass side
def box(u0,u1,v0,v1,h0,h1,top,front,side):
    """a block on the stage, turned like the piano: top, the face toward the player, the face toward us"""
    s.path(P([B(u0,v0,h1),B(u1,v0,h1),B(u1,v1,h1),B(u0,v1,h1)]),top); s.path(P([B(u0,v0,h1),B(u1,v0,h1),B(u1,v0,h0),B(u0,v0,h0)]),front); s.path(P([B(u1,v0,h1),B(u1,v1,h1),B(u1,v1,h0),B(u1,v0,h0)]),side)
def leg(u,v):
    x,y=B(u,v,0); X,Y=B(u,v,H0+.06); k=30
    s.ellipse(x+8,y+3,k*1.3,k*.36,DK,opacity=.3); s.poly([(X-k*1.05,Y),(X+k*1.05,Y),(x+k*.56,y-k*.8),(x-k*.56,y-k*.8)],WH); s.poly([(X+k*.2,Y),(X+k*1.05,Y),(x+k*.56,y-k*.8),(x+k*.1,y-k*.8)],W3)
    s.rect(x-k*.72,y-k*1.04,k*1.44,k*.36,G2,r=4); s.rect(x-k*.72,y-k*1.04,k*.9,k*.14,G0,r=2); s.circle(x,y-k*.32,k*.48,G3); s.circle(x-k*.06,y-k*.38,k*.38,G1); s.circle(x-k*.18,y-k*.5,k*.11,G0)
def sheet(F,note=1):
    """two pages of music on a surface F(a,b), a and b from 0 to 1"""
    s.path(P([F(-.01,-.04),F(1.03,-.04),F(1.03,1.05),F(-.01,1.05)]),DK,opacity=.22)
    s.path(P([F(0,0),F(.5,.03),F(.5,1.03),F(0,1)]),'#fffdf3'); s.path(P([F(.5,.03),F(1,0),F(1,1),F(.5,1.03)]),'#fdf0d6')
    for r in (0,1):
        for j in range(5): b=.17+r*.42+j*.062; ln(P([F(.05,b),F(.46,b+.01)],False)+P([F(.54,b+.01),F(.95,b)],False),'#9a8fc4',1.8)
        for i in range(8):
            a=.10+(i%4)*.105+(.49 if i>3 else 0); b=.17+r*.42+TUNE[i]*.031; x,y=F(a,b); X,Y=F(a+.028,b-.24); ln(f'M{f1(x+4*note)} {f1(y)}L{f1(X)} {f1(Y)}',INK,2.6*note); s.ellipse(x,y,5.6*note,4.6*note,TCOL[i])
def piano():
    s.path(P([B(u*1.02+.10,v*1.0-.06,0) for u,v in outline()]),DK,opacity=.26)
    leg(.17,.40); leg(.36,L-.36)
    # the lid, with the golden strings mirrored in its lacquer
    lid=[(Wd+.02,V0)]+[(u*1.012-(.02 if u<.02 else 0),v+.008) for u,v in OB[1:-1]]+[(-.02,V0)]
    pI,pO=[LB(u,v) for u,v in lid],[LB(u,v,.05) for u,v in lid]; s.path(P(pO),W4,stroke=W4,sw=2); xs=[p[0] for p in pI]; ys=[p[1] for p in pI]
    s.path(P(pI),lin(min(xs),min(ys),max(xs),max(ys),(0,'#ffffff'),(.45,'#d3e5ff'),(1,'#9fc1f3')))
    refl=cut(.10,V0+.12)
    inside(P(pI),(P([LB(u*.62+.02,v) for u,v in refl]),lin(*LB(0,1.2),*LB(.95,1.2),(0,'#ffd98a',.95),(.55,'#ffe9b8',.55),(1,'#fff6df',0))),
      *[(P([LB(.10+j*.062,V0+.16),LB(.10+j*.062,min(L-.2,[v for u,v in refl if u>=.16+j*.1][-1]))],False),'none',dict(stroke='#ffffff',sw=2.2,opacity=round(.75-.05*j,2))) for j in range(11)],
      (P([LB(1.52,.62),LB(1.52,.86),LB(0,1.18),LB(0,.94)]),'#ffffff',dict(opacity=.55)),(P([LB(1.52,.93),LB(1.52,.99),LB(0,1.31),LB(0,1.25)]),'#ffffff',dict(opacity=.55)))
    # inside: wall, golden frame, strings
    s.path(P(flat(OB,H1)),W3,stroke=W3,sw=3); s.path(P(flat(IB,H1)),'#a5602a')
    hp=H1-.085; s.path(P(flat(IB,hp)),lin(*B(1.2,.5,1),*B(.3,L,1),(0,'#ffdf78'),(1,G2)))
    IC=cut(.15,V0+.30); end=lambda u: max(v for a,v in [(IC[i][0]+(IC[i+1][0]-IC[i][0])*q/8,IC[i][1]+(IC[i+1][1]-IC[i][1])*q/8) for i in range(len(IC)-1) for q in range(9)] if abs(a-u)<.04)
    s.path(P(flat(IC,hp-.02)),'#c9792c')                             # the wooden soundboard under the strings
    for u in (.33,.66,.98): s.path(P([B(u-.022,V0+.2,hp),B(u+.022,V0+.2,hp),B(u+.022,end(u)+.03,hp),B(u-.022,end(u)+.03,hp)]),'#ffe28a')
    ln(''.join(P([B(.17+j*.0465,V0+.22,hp+.02),B(.17+j*.0465,end(.17+j*.0465),hp+.02)],False) for j in range(26)),'#fff7d6',2.2)
    for j in range(24): u=.17+j*.0465; a=.80+.10*(1-u); s.path(P([B(u-.014,a,hp+.03),B(u+.014,a,hp+.03),B(u+.014,a+.13,hp+.03),B(u-.014,a+.13,hp+.03)]),'#2b2150')      # dampers
    s.path(P([B(.10,V0+.14,hp+.02),B(1.40,V0+.14,hp+.02),B(1.40,V0+.20,hp+.02),B(.10,V0+.20,hp+.02)]),'#e8446a')                      # red felt
    q0,q1=B(1.44,.98,H1),LB(1.18,.98); s.line(q0[0]+3,q0[1],q1[0]+3,q1[1],G3,13); s.line(*q0,*q1,G1,8)                                # the stick that holds the lid
    # pedals
    for u in (.62,.88): p0,p1=B(u,.52,H0),B(u,.52,.14); s.line(*p0,*p1,W4,11); s.line(p0[0]-2,p0[1],p1[0]-2,p1[1],WH,6)
    box(.50,1.0,.46,.60,.07,.18,WH,W2,W3)
    for u in (.60,.75,.90): p0,p1=B(u,.46,.11),B(u,.26,.05); s.line(p0[0],p0[1]+3,p1[0],p1[1]+3,G3,9); s.line(*p0,*p1,G1,7)
    leg(Wd-.15,.36)
    # near side of the case, with the floor mirrored low down
    k=max(range(len(OB)),key=lambda i:B(*OB[i],H1)[0]); side=[(Wd,V0-.03)]+OB[:k+1]; xa,xb=B(*side[0],0)[0],B(*side[-1],0)[0]
    SD=P(flat(side,H1)+flat(side[::-1],H0)); s.path(SD,lin(xa,0,xb,0,(0,'#e2edff'),(.3,W2),(.47,W3),(.60,'#76a0e2'),(.72,W3),(.9,'#eef5ff'),(1,W3)))
    inside(SD,(P(flat(side,H0+.10)+flat(side[::-1],H0-.02)),'#ff9f5a',dict(opacity=.30)),(P(flat(side,H1-.045)+flat(side[::-1],H1-.085)),'#ffffff',dict(opacity=.85)),(P([B(1.5,.62,H1),B(1.5,.80,H1),B(1.5,.72,H0),B(1.5,.54,H0)]),'#ffffff',dict(opacity=.65)),(P([B(1.5,.86,H1),B(1.5,.90,H1),B(1.5,.82,H0),B(1.5,.78,H0)]),'#ffffff',dict(opacity=.65)))
    s.path(P(flat(OB,H1))+P(flat(IB,H1)),WH); s.out[-1]=s.out[-1].replace('<path ','<path fill-rule="evenodd" ')
    # keyboard end: far cheek, fallboard, keys, front rail, near cheek
    prof=[(0,H0),(0,.80)]+bez([(0,.80),(.02,.86),(.10,.85),(.20,.86)],18)[1:]+bez([(.20,.86),(.32,.87),(.38,.94),(V0,H1)],20)[1:]+[(V0,H0)]; crest=prof[1:-1]
    cheek=lambda u0,u1: (s.path(P([B(u0,v,h) for v,h in crest]+[B(u1,v,h) for v,h in crest[::-1]]),WH), s.path(P([B(u0,0,.80),B(u1,0,.80),B(u1,0,H0),B(u0,0,H0)]),lin(*B(u0,0,.8),*B(u1,0,.8),(0,'#ffffff'),(1,'#d5e5ff'))))
    s.path(P([B(.09,v,h) for v,h in prof]),lin(*B(.09,0,.8),*B(.09,V0,.9),(0,'#b9d2f8'),(1,'#dfeaff')))
    s.path(P([B(0,V0,H1),B(Wd,V0,H1),B(Wd,V0,.74),B(0,V0,.74)]),W3)
    s.path(P([B(.07,.37,.97),B(Wd-.07,.37,.97),B(Wd-.07,.35,.76),B(.07,.35,.76)]),lin(*B(.07,.37,.97),*B(Wd-.07,.37,.76),(0,'#ffffff'),(1,W2))); s.path(P([B(.07,V0+.03,H1),B(Wd-.07,V0+.03,H1),B(Wd-.07,.37,.97),B(.07,.37,.97)]),WH)
    s.path(P([B(.09,.35,.775),B(Wd-.09,.35,.775),B(Wd-.09,.33,.76),B(.09,.33,.76)]),'#e8446a')
    nk=15; ua,ub=.10,Wd-.10; kw=(ub-ua)/nk; hk=.755
    s.path(P([B(ua,.03,hk-.05),B(ub,.03,hk-.05),B(ub,.34,hk-.05),B(ua,.34,hk-.05)]),'#33406e')
    for j in range(nk): a,b=ua+j*kw+.004,ua+(j+1)*kw-.004; s.path(P([B(a,.03,hk),B(b,.03,hk),B(b,.03,hk-.05),B(a,.03,hk-.05)]),'#c9d6f2'); s.path(P([B(a,.03,hk),B(b,.03,hk),B(b,.34,hk),B(a,.34,hk)]),'#ffffff')
    for j in range(nk-1):
        if j%7 in (2,6): continue
        m=ua+(j+1)*kw; a,b=m-kw*.30,m+kw*.30; hb=hk+.035
        s.path(P([B(a,.15,hb),B(b,.15,hb),B(b,.13,hk),B(a,.13,hk)]),'#4b4380'); s.path(P([B(b,.15,hb),B(b,.34,hb),B(b,.34,hk),B(b,.13,hk)]),'#0e0826'); s.path(P([B(a,.15,hb),B(b,.15,hb),B(b,.34,hb),B(a,.34,hb)]),'#1d1238')
    cheek(0,.09); s.path(P([B(.03,V0-.006,H1),B(.11,V0-.006,H1),B(.11,V0+.028,H1),B(.03,V0+.028,H1)]),WH)
    s.path(P([B(0,0,.72),B(Wd,0,.72),B(Wd,0,H0),B(0,0,H0)]),lin(*B(0,0,H0),*B(Wd,0,H0),(0,'#ffffff'),(1,'#e3eeff'))); s.path(P([B(.09,0,.72),B(Wd-.09,0,.72),B(Wd-.09,.03,.72),B(.09,.03,.72)]),W3)
    cheek(Wd-.09,Wd); d=P([B(Wd,v,h) for v,h in prof]); s.path(d,lin(*B(Wd,0,.8),*B(Wd,V0,.8),(0,'#cfe1fd'),(1,'#e2edff'))); inside(d,(P([B(Wd,-.1,H0+.10),B(Wd,.6,H0+.10),B(Wd,.6,H0-.05),B(Wd,-.1,H0-.05)]),'#ff9f5a',dict(opacity=.30)))
    # music desk with the tune
    MD=lambda u,h: B(u,.56+(h-H1)*.32,h)
    s.path(P([MD(.18,H1),MD(1.30,H1),MD(1.30,H1+.36),MD(.18,H1+.36)]),W4); s.path(P([MD(.17,H1+.01),MD(1.27,H1+.01),MD(1.27,H1+.37),MD(.17,H1+.37)]),lin(*MD(.17,H1+.37),*MD(1.27,H1),(0,'#ffffff'),(1,'#cfe1fd')))
    sheet(lambda a,b: MD(.36+.72*a,H1+.40-.38*b),.9)
def stool():
    """the empty stool, with a well-used practice book"""
    u0,u1,v0,v1=.42,1.10,-.72,-.30
    s.path(P([B(u0-.02,v0-.02,0),B(u1+.10,v0-.02,0),B(u1+.10,v1,0),B(u0-.02,v1,0)]),DK,opacity=.3)
    for u,v in ((u0+.05,v1-.05),(u1-.05,v1-.05),(u0+.05,v0+.05),(u1-.05,v0+.05)):
        a,b=B(u,v,0),B(u,v,.42); s.line(a[0]+3,a[1]-5,b[0]+3,b[1],W4,13); s.line(a[0],a[1]-5,b[0],b[1],WH,10); s.circle(a[0],a[1]-5,8,G1)
    box(u0,u1,v0,v1,.40,.50,VI,VI,darken(VI,.30)); box(u0+.01,u1-.01,v0+.01,v1-.01,.50,.53,lighten(VI,.30),lighten(VI,.12),darken(VI,.12))
    sheet(lambda a,b: B(u0+.10+a*.50,v1-.05-b*.33,.535),.8); p0,p1=B(u0+.18,v0+.10,.55),B(u0+.50,v0+.05,.55); s.line(*p0,*p1,'#b5401f',9); s.line(p0[0],p0[1]-1.5,p1[0],p1[1]-1.5,OR,5); s.line(p1[0]-3,p1[1]+1,p1[0]+6,p1[1]+4,'#ffe3b0',7)
    for j in range(6): a=B(u0+.06+j*(u1-u0-.12)/5,v0,.45); s.circle(*a,4,G1)
    for j in range(4): a=B(u1,v0+.05+j*.107,.45); s.circle(*a,4,G2)
tune(smooth([((470,310),(352,262),(352,92),(488,80)),((488,80),(600,72),(620,158),(712,152)),((712,152),(800,144),(796,44),(842,-40))]),36,(.30,.383,.466,.549,.632,.715,.785,.855),(3,6),{3:(664,222,34),6:(782,226,-26)},1.22)
tune(smooth([((1376,660),(1446,560),(1420,440),(1330,446)),((1330,446),(1212,456),(1172,392),(1230,350)),((1230,350),(1304,304),(1268,240),(1216,216)),((1216,216),(1164,190),(1200,70),(1296,-46))]),35,(.27,.36,.455,.545,.63,.72,.79,.86),(0,2,4,5),{0:(1207,511,-54),2:(1366,386,38),4:(1330,214,-62),5:(1352,96,28)},1.22,.5)
stool(); piano()

# ================================================================== trumpet and kettledrum, waiting for a player
def trumpet(x,y,k,rot):
    """side view; the mouthpiece is on the left, the bell on the right"""
    tube=lambda d,sw: (ln(d,G3,sw+5),ln(d,G2,sw),s.raw('<g transform="translate(-1 -2.5)">'),ln(d,G1,sw*.62),ln(d,G0,sw*.18),s.raw('</g>'))
    with s.at(x,y,k,rot):
        tube('M-92 -2H64C104 -2 104 62 64 62H-62C-102 62 -102 -2 -62 -2',13)
        tube('M-176 -2H30',11); tube('M34 62V40',10)
        s.path('M20 -11H70C112 -12 138 -26 158 -62L168 -60V58L158 58C138 20 112 7 70 7H20Z',G3); s.path('M20 -11H70C112 -12 138 -26 158 -62V48C138 12 112 1 70 0H20Z',lin(0,-60,0,56,(0,G0),(.35,G1),(.75,G2),(1,G3)))
        s.ellipse(162,-2,14,62,G3); s.ellipse(163,-2,10,56,'#a8611a'); s.ellipse(166,-2,6,40,'#7a3f10'); s.path('M154 -44A14 62 0 0 0 151 -18',stroke='#ffffff',sw=5)
        s.poly([(-196,-13),(-176,-8),(-176,4),(-196,9)],G2); s.ellipse(-197,-2,6,13,G1); s.ellipse(-198,-2,3.4,8,G3)
        for q in (-34,2,38):                                              # three valves
            s.rect(q-13,-38,26,112,G3,r=7); s.rect(q-13,-38,20,112,G2,r=7); s.rect(q-9,-32,7,98,G0,r=3.5); s.rect(q-15,-40,30,10,G1,r=5); s.rect(q-15,64,30,12,G1,r=6); s.rect(q-4,-56,8,18,'#cfd8f5'); s.rect(q-12,-63,24,10,'#ffffff',r=5); s.rect(q-12,-57,24,4,'#c9b8f0',r=2)
def trumpet_stand(x,y,h):
    s.ellipse(x+8,y+3,70,13,DK,opacity=.32); s.path(f'M{x-58} {y}Q{x-50} {y-18} {x} {y-24}Q{x+50} {y-18} {x+58} {y}Z','#23307a'); s.path(f'M{x-50} {y-6}Q{x-40} {y-17} {x-4} {y-21}',stroke='#6f86e0',sw=5); s.line(x,y-20,x,y-h,'#1a2566',15); s.line(x-2,y-20,x-2,y-h,'#5269d0',6)
def kettledrum(x,y,k):
    """copper bowl on a wheeled stand; x,y = centre of the skin"""
    C0,C1,C2,C3='#ffc79a','#ff8d55','#dc5a30','#9c3620'
    with s.at(x,y,k):
        s.ellipse(10,176,128,20,DK,opacity=.3)
        for q in (-1,1): s.path(f'M{q*98} 16Q{q*112} 90 {q*66} 160',stroke='#1a2566',sw=15); s.path(f'M{q*98-2} 16Q{q*112-2} 90 {q*66-2} 160',stroke='#5269d0',sw=6); s.circle(q*70,168,13,'#1a2566'); s.circle(q*70-2,166,6,'#8ea4f0')
        s.line(-58,156,58,156,'#1a2566',13); s.line(0,120,0,158,'#1a2566',16); s.poly([(-20,150),(20,150),(28,178),(-28,178)],'#23307a'); s.poly([(-20,150),(8,150),(6,178),(-28,178)],'#5269d0')
        bowl='M-112 6C-112 84 -60 134 0 134C60 134 112 84 112 6Z'; s.path(bowl,lin(-112,0,112,0,(0,C1),(.22,C0),(.45,C1),(.75,C2),(1,C3)))
        inside(bowl,('M-120 74C-40 120 60 110 120 34V150H-120Z',C3,dict(opacity=.38)),('M-88 20C-86 60 -68 92 -42 112L-26 118C-56 90 -66 60 -68 20Z','#fff0dc',dict(opacity=.75)),('M62 30Q56 78 30 108L38 108Q70 78 76 30Z','#ffd9a8',dict(opacity=.55)))
        s.path('M-118 0V14A118 31 0 0 0 118 14V0Z',G3); s.path('M-118 0V8A118 31 0 0 0 118 8V0Z',lin(-118,0,118,0,(0,G2),(.25,G0),(.55,G1),(1,G2)))
        s.ellipse(0,0,118,31,G2); s.ellipse(0,-1,110,27,'#fff7e6'); s.path('M-104 -10A110 27 0 0 0 60 21.6A118 24 0 0 1 -104 -10Z','#f1dcc0'); s.ellipse(14,3,46,10,'#f3e2cb')
        for q in range(7):
            b=math.pi*(q+.5)/7; px,py=-118*cos(b),31*sin(b); s.rect(px-4,py-6,8,34,'#5269d0',r=3); s.rect(px-13,py-12,26,9,'#cfd8f5',r=4.5)
        for (x0,y0,x1,y1) in ((-128,-52,8,2),(118,-62,-22,-6)): s.line(x0+4,y0+9,x1+4,y1+7,DK,8,opacity=.18); s.line(x0,y0,x1,y1,'#8a4a1f',10); s.line(x0,y0-2,x1,y1-2,'#e0a060',5); s.circle(x1,y1-2,15,'#c94a63'); s.circle(x1-2,y1-5,12,'#ff7a8f'); s.circle(x1-6,y1-9,4,'#ffc4cc')
trumpet_stand(916,776,130); trumpet(918,628,.88,-56)
kettledrum(1074,632,.93)

# ================================================================== Chip tries the violin
V0_,V1_,V2_,V3_='#ffb06a','#ef7434','#c64a20','#7f2a14'
def violin(strings=4):
    """lies along x: chin end at 0, scroll at 312"""
    body='M0 0C0 -36 20 -54 46 -52C60 -51 68 -45 76 -37L80 -40C82 -25 100 -23 106 -36L111 -32C116 -42 124 -45 134 -44C156 -42 170 -22 170 0C170 22 156 42 134 44C124 45 116 42 111 32L106 36C100 23 82 25 80 40L76 37C68 45 60 51 46 52C20 54 0 36 0 0Z'
    s.raw('<g transform="translate(-3 13)">'); s.path(body,V3_,stroke=V3_,sw=5); s.raw('</g>')
    s.path('M168 -9L262 -7V13L168 16Z',V3_); s.path(body,lin(0,-52,30,56,(0,V0_),(.45,V1_),(1,V2_)),stroke=V2_,sw=4)
    inside(body,('M10 60C60 34 120 30 176 8V70H0Z',V2_,dict(opacity=.55)),('M14 -18C18 -36 32 -44 50 -43','none',dict(stroke='#ffe0bd',sw=6)),('M118 -31C126 -36 138 -36 146 -28','none',dict(stroke='#ffe0bd',sw=5)))
    for q in (-1,1): s.path(f'M72 {q*22}C76 {q*32} 86 {q*30} 92 {q*24}C98 {q*18} 108 {q*17} 112 {q*26}',stroke=INK,sw=4.6); s.circle(73,q*21,4.4,INK); s.circle(111,q*27,4.4,INK)
    s.path('M4 -14L62 -8V8L4 14Q-3 0 4 -14Z','#23154d'); s.path('M8 -8L52 -4',stroke='#6b57b8',sw=4)
    s.path('M10 22C24 14 44 18 46 32C46 44 26 50 14 40Z','#23154d'); s.path('M18 28Q28 22 38 28',stroke='#6b57b8',sw=4)
    s.path('M122 -8L268 -6V6L122 10Q116 1 122 -8Z','#23154d'); s.path('M130 -4L262 -3',stroke='#6b57b8',sw=3.5)
    s.path('M262 -9L292 -11C312 -16 322 0 312 10C304 17 292 12 294 3',stroke=V3_,sw=12); s.path('M262 -9L292 -11C312 -16 322 0 312 10C304 17 292 12 294 3',stroke=V1_,sw=7)
    for a,b in ((272,-1),(284,-1),(277,1),(289,1)): s.line(a,b*7,a+1,b*20,'#23154d',5); s.circle(a+1,b*22,5,'#23154d'); 
    s.rect(84,-15,8,30,'#ffe3b0',r=3); s.rect(89,-15,3,30,'#d99a55',r=1.5)
    for q in range(strings): b=-5.4+q*3.6; s.line(58,b*.9,268,b*.8,'#fff3d0',1.8)
def bow(x0,y0,x1,y1,bend=16):
    """hand end x0,y0 to tip x1,y1"""
    a=math.atan2(y1-y0,x1-x0); L_=math.hypot(x1-x0,y1-y0)
    with s.at(x0,y0,1,math.degrees(a)):
        s.poly([(2,12),(L_-6,4),(L_-6,9),(2,20)],'#fffaf0'); s.poly([(2,17),(L_-6,7),(L_-6,9),(2,20)],'#d8cdee')
        s.path(f'M-26 -2Q{L_*.5} {bend} {L_} -8',stroke='#6b2a12',sw=9); s.path(f'M-26 -4Q{L_*.5} {bend-2} {L_} -10',stroke='#d9853f',sw=4); s.path(f'M{L_-8} -10L{L_+3} 10L{L_-10} 10Z','#fff3d0')
        s.path('M-14 -1H26L20 21H-10Z','#23154d'); s.circle(4,10,4.4,G1); s.rect(-34,-6,12,9,G2,r=3)
CX,CS=1256,252; CY=FRONT-6-.825*CS; CC=YE
def chip_violin():
    s.ellipse(CX+10,FRONT-8,150,19,DK,opacity=.30)
    s.chip(CX,CY,CS,mood='worried',color=CC,shoes=VI,shadow=False,arms=False,look=(5,5))
    k=CS/200
    for x,y,z,r in ((CX-156,CY-112,1.15,-40),(CX-140,CY-166,.8,-26)):
        with s.at(x,y,z,r): s.path('M0 -24C10 -8 16 0 16 9A16 16 0 0 1 -16 9C-16 0 -10 -8 0 -24Z','#ffffff'); s.path('M0 -18C8 -6 12 1 12 9A12 12 0 0 1 -12 9C-12 1 -8 -6 0 -18Z','#8fdcff'); s.path('M-6 9a7 7 0 0 0 5 6',stroke='#ffffff',sw=3.5)
    def tie():                                                            # concert bow tie, drawn after the bow arm
        with s.at(CX,CY+76*k,k): s.path('M0 0C-22 -20 -36 -16 -34 0C-36 16 -22 20 0 0C22 20 36 16 34 0C36 -16 22 -20 0 0Z',OR); s.path('M0 0C22 20 36 16 34 0C36 -16 22 -20 0 0Z',darken(OR,.25)); s.rect(-8,-9,16,18,lighten(OR,.25),r=6)
    VX,VY,VA=CX+58,CY+62,-17
    VK=.87; at=lambda u,v=0: (VX+(u*cos(rad(VA))-v*sin(rad(VA)))*VK,VY+(u*sin(rad(VA))+v*cos(rad(VA)))*VK)
    hx,hy=at(238,4)                                                       # the hand on the neck
    s.arm(CX+.46*CS,CY+.12*CS,CX+.80*CS,CY+.60*CS,hx-4,hy+10,CS,CC)
    with s.at(VX,VY,VK,VA): violin()
    s.glove(hx,hy+8,CS)
    q0=at(286,-10); s.path(f'M{f1(q0[0])} {f1(q0[1])}c-4 -40 26 -44 24 -18c-2 20 -30 10 -16 -18c10 -20 30 -22 34 -34',stroke='#fff3d0',sw=3.2)
    for q in range(3): u=at(224+q*12,-6+0); s.line(u[0],u[1],u[0]-6,u[1]+13,'#ffffff',9)
    bx,by=at(116,0); a=rad(-66); fx,fy=bx-cos(a)*132,by-sin(a)*132; bow(fx,fy,bx+cos(a)*190,by+sin(a)*190)
    # the bow arm crosses in front of the body, below the bow tie, with a flat shadow so that it stands out
    d=f'M{f1(CX-.44*CS)} {f1(CY+.12*CS)}Q{f1(CX-.46*CS)} {f1(CY+.60*CS)} {f1(fx-8)} {f1(fy+6)}'
    s.raw('<g transform="translate(1 7)">'); s.path(d,stroke=darken(CC,.55),sw=round(17*k,1),opacity=.34); s.raw('</g>'); s.path(d,stroke=darken(CC,.12),sw=round(17*k,1))
    tie(); s.glove(fx-2,fy+4,CS)
chip_violin()


# ================================================================== words: one tag per tube, two signs on the stage
def sign(x,y,w,text,ok,size=40,h=66):
    s.ellipse(x+10,y+4,w*.52,11,DK,opacity=.32)
    for q in (-1,1): s.poly([(x+q*w*.34-10,y-16),(x+q*w*.34+10,y-16),(x+q*w*.34+18,y+2),(x+q*w*.34-18,y+2)],G3)
    s.rect(x-w/2,y-h-8,w,h,'#081a44',r=16); s.rect(x-w/2,y-h-12,w,h,INK,r=16); s.path(f'M{f1(x-w/2+9)} {f1(y-h+16)}V{f1(y-h+6)}a10 10 0 0 1 10 -10H{f1(x-w*.2)}',stroke='#4a74c4',sw=4)
    X,Y=x-w/2+40,y-h/2-12; g=MI if ok else OR; s.circle(X,Y,21,g)
    if ok: s.path(f'M{X-10} {Y+1}L{X-3} {Y+8}L{X+10} {Y-7}',stroke=INK,sw=6.5)
    else: s.path(f'M{X-8} {Y-8}L{X+8} {Y+8}M{X+8} {Y-8}L{X-8} {Y+8}',stroke='#ffffff',sw=6.5)
    s.label(x-w/2+72,Y,text,size=size,color='#ffffff',anchor='start')
sign(618,852,256,'practiced',True,size=38)
sign(930,852,342,'never practiced',False,size=36)
for n,t_ in (('English','English 75.7%'),('German','German'),('Hindi','Hindi'),('Arabic','Arabic 49.0%')):
    s.tag({'Arabic':1440,'German':908,'Hindi':1086}.get(n,TX[n]),BASE-TV[n]*U-56,t_,fill='#ffffff',size=41,color=INK)

# ================================================================== the front of the stage and the audience
s.raw('</g>'); EDGE=FRONT-LIFT
s.rect(-2,EDGE,1604,1004-EDGE,s.grad('#6a3ad6','#45218f'))
for q in range(-1,17): s.rect(q*104+14,EDGE+26,82,190,'#5630b8',r=8); s.path(f'M{q*104+20} {EDGE+70}V{EDGE+40}a8 8 0 0 1 8 -8H{q*104+60}',stroke='#8f6bf0',sw=4)
s.rect(-2,EDGE-6,1604,16,G2); s.rect(-2,EDGE-6,1604,5,G0); s.rect(-2,EDGE+7,1604,4,G3)

warm=lambda q,k=.24: mix(q,'#8a2336',k)
def fan(x,y,k,hair,skin,top,style='short',flip=False,band=OR,ears=False):
    """someone in the front rows, seen from behind"""
    hd,hl,sd,td=darken(hair,.36),lighten(hair,.30),warm(skin),darken(top,.28)
    with s.at(x,y,k,0,flip):
        T='M-116 190C-118 112 -92 84 -34 72H34C92 84 118 112 116 190Z'; s.path(T,top); inside(T,('M36 60C70 96 84 140 74 200H130V60Z',td)); s.path('M-96 122Q-90 98 -60 88',stroke=lighten(top,.35),sw=7)
        s.path('M-23 30H23V74Q0 94 -23 74Z',sd)
        if style=='long': s.path('M-62 -6C-72 60 -78 100 -70 128C-30 142 30 142 70 128C78 100 72 60 62 -6Z',hair); inside('M-62 -6C-72 60 -78 100 -70 128C-30 142 30 142 70 128C78 100 72 60 62 -6Z',('M26 -10C30 60 24 110 40 150H90V-10Z',hd)); s.path('M-38 30Q-44 80 -36 122M-6 40Q-8 90 -2 128',stroke=hd,sw=5,opacity=.7)
        if style!='afro' and style!='long': s.circle(-57,10,13,skin); s.circle(57,10,13,sd)
        if style=='puffs':
            for q in (-1,1): s.circle(q*62,-48,37,hair); inside(f'<circle cx="{q*62}" cy="-48" r="37"/>',(f'M{q*62+8} -90C{q*62+34} -60 {q*62+30} -30 {q*62+4} -4H{q*62+60}V-90Z',hd)); s.path(f'M{q*62-22} -52a25 25 0 0 1 19 -20',stroke=hl,sw=7); s.circle(q*44,-40,11,band)
        s.path('M-54 -4C-54 44 -30 58 0 58S54 44 54 -4Z',sd)
        if style=='bald':
            H='M-57 0C-62 -84 62 -84 57 0C54 40 30 56 0 56S-54 40 -57 0Z'; s.path(H,skin); inside(H,('M20 -120C56 -70 58 20 16 80H140V-120Z',sd,dict(opacity=.6))); F='M-60 -4C-62 40 -40 56 0 58S62 40 60 -4C50 20 28 28 0 28S-50 20 -60 -4Z'; s.path(F,hair); inside(F,('M20 -40C40 0 40 40 16 80H140V-40Z',hd,dict(opacity=.8))); s.path('M-34 -38a40 40 0 0 1 24 -19',stroke=lighten(skin,.45),sw=8)
        elif style=='afro':
            Q=[(0,-14,72)]+[(66*cos(rad(q)),-14+64*sin(rad(q)),30) for q in range(-205,35,24)]; sh=''.join(f'<circle cx="{f1(a)}" cy="{f1(b)}" r="{r}"/>' for a,b,r in Q); s.raw(f'<g fill="{hair}">{sh}</g>'); inside(sh,('M30 -130C76 -70 76 30 22 80H150V-130Z',hd)); s.path('M-58 -44a62 62 0 0 1 32 -34M-30 -4a30 30 0 0 1 16 -20',stroke=hl,sw=8)
        else:
            H='M-60 2C-66 -84 66 -84 60 2C56 28 46 40 30 42C14 47 -14 47 -30 42C-46 40 -56 28 -60 2Z' if style not in ('bob','long') else 'M-61 4C-68 -84 68 -84 61 4C64 34 68 46 64 56C34 66 -34 66 -64 56C-68 46 -64 34 -61 4Z'
            s.path(H,hair); inside(H,('M20 -120C56 -70 58 20 16 80H140V-120Z',hd))
            if style=='bob': s.path('M-34 22Q-38 40 -34 58M-6 26Q-8 44 -4 62',stroke=hd,sw=5,opacity=.6)
            if style=='bun': s.circle(0,-74,31,hair); inside('<circle cx="0" cy="-74" r="31"/>',('M8 -110C30 -84 26 -60 6 -40H50V-110Z',hd)); s.path('M-18 -80a20 20 0 0 1 14 -13',stroke=hl,sw=6); s.path('M-24 -50Q0 -40 24 -50',stroke=band,sw=9)
            if style=='cap': C='M-63 2C-68 -90 68 -90 63 2Q0 -10 -63 2Z'; s.path(C,band); inside(C,('M20 -120C56 -70 58 20 16 80H140V-120Z',darken(band,.25))); s.path('M-23 -5C-23 -36 23 -36 23 -5Z',hair); s.path('M-30 -4Q0 -10 30 -4',stroke=darken(band,.25),sw=10); s.ellipse(0,-66,9,5,darken(band,.25))
            s.path('M-42 -24a46 46 0 0 1 22 -28',stroke=hl if style!='cap' else lighten(band,.45),sw=8)
            if style=='bow': s.path('M0 -46C-30 -76 -46 -66 -42 -46C-46 -24 -30 -18 0 -46Z',band); s.path('M0 -46C30 -76 46 -66 42 -46C46 -24 30 -18 0 -46Z',darken(band,.2)); s.circle(0,-46,10,lighten(band,.4))
        if ears:                                                   # hands over the ears
            for q in (-1,1):
                g=skin if q<0 else sd; s.path(f'M{q*104} 170Q{q*128} 80 {q*74} 26',stroke=lighten(top,.06) if q<0 else td,sw=32); s.path(f'M{q*92} 56L{q*70} 20',stroke=g,sw=24); s.ellipse(q*60,2,21,25,g)
                for j in range(3): s.path(f'M{q*66} {-12+j*11}L{q*40} {-17+j*11}',stroke=g,sw=11)
seats=((26,956,.90,'short','#3a1d12','#c68642','#ff6a3d',{}),(166,966,.86,'bun','#d9d3ee','#f1c19b','#ff6fae',dict(band=VI)),(306,950,.92,'cap','#2a1a14','#8d5a3b','#3fe0b5',dict(band=YE)),(452,972,.86,'long','#c04a2c','#f1c19b','#2f8df0',{}),
  (600,962,.92,'afro','#22142c','#5c3a26','#ffc83d',{}),(756,952,.88,'bald','#a9a6ba','#e0a47c','#ff6a3d',{}),(908,974,.88,'puffs','#2a1838','#8d5a3b','#ffffff',dict(band=OR)),(1050,954,.90,'bob','#f0a83a','#f1c19b','#3fe0b5',{}),
  (1206,948,.90,'short','#1f1430','#5c3a26','#ff6fae',dict(ears=True)),(1384,956,.90,'bow','#6b3a22','#e0a47c','#ffc83d',dict(band='#ff6fae',ears=True)),(1548,946,.94,'short','#e8894a','#f1c19b','#2f8df0',{}))
for x,y,k_,st,h,sk,tp,kw in seats: fan(x,y,k_,h,sk,tp,st,**kw)
s.save('/home/user/sky-book/art/wisconsin-hu-1.svg')
