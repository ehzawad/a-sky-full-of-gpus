import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A small airfield by the sea in the morning, seen from as high as the control tower. A pear-shaped green airship (the gallbladder) is held by two hoses (its two tubes).
# Chip in the tower is the first AI: it watches a camera picture and calls orders in plain words. The yellow robot below is the second AI: it turns words into moves.
# The left hose is done: three clips, then a cut between the upper two. On the right hose the clip is a little too far to the right, so the tower calls a fix. A person only hands over clips.
s=Scene('johns-hopkins-krieger-2','ocean-deep',title='A control tower that talks a robot through its job',
 desc='A small airfield by the sea in the morning. In the glass cabin of a control tower Chip watches a screen and calls into a microphone: Move right arm to the left! Below, a yellow robot with two long arms holds a green airship by its neck. One hose is already closed with three clips and cut. The robot holds an open clip a little too far to the right of the second hose, and an arrow points left. A woman in an orange vest holds out a spare clip.')
c=s.c; INK=c.ink; cos,sin,pi,rad,hyp=math.cos,math.sin,math.pi,math.radians,math.hypot
R=random.Random(5)

# ------------------------------------------------------------------ helpers
def smooth(P,closed=False,k=1/6):
    """soft curve through points"""
    n=len(P); g=(lambda i:P[i%n]) if closed else (lambda i:P[max(0,min(n-1,i))]); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        a,b,e,h=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(e[0]-a[0])*k)} {f1(b[1]+(e[1]-a[1])*k)} {f1(e[0]-(h[0]-b[0])*k)} {f1(e[1]-(h[1]-b[1])*k)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if closed else '')
def tail(d): return d[d.index('C'):]
def tube(q,c0=.9,c1=.9):
    """tapered limb through (x, y, width) points"""
    L,Q=[],[]; n=len(q)
    for i,(x,y,w) in enumerate(q):
        a,b=q[max(0,i-1)],q[min(n-1,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; l=hyp(dx,dy) or 1; L.append((x+dy/l*w/2,y-dx/l*w/2)); Q.append((x-dy/l*w/2,y+dx/l*w/2))
    def cap(p,o,k): l=hyp(p[0]-o[0],p[1]-o[1]) or 1; return (p[0]+(p[0]-o[0])/l*p[2]/2*k,p[1]+(p[1]-o[1])/l*p[2]/2*k)
    return smooth(([cap(q[0],q[1],c0)] if c0 else [])+L+([cap(q[-1],q[-2],c1)] if c1 else [])+Q[::-1],True,.17)
FAR='M-2000 -2000H4000V4000H-2000Z'
def solid(d,col,dx=6,dy=4,dk=None,lt=None,e=0):
    """a shape with a darker plane on its right and lower side and, if e, a light edge on the upper left"""
    s.path(d,col); g=f'<g clip-path="{s.clip(f"<path d=\'{d}\'/>")}">'
    if dx or dy: g+=f'<path d="{FAR}{d}" fill-rule="evenodd" fill="{dk or darken(col,.25)}" transform="translate({-dx} {-dy})"/>'
    if e: g+=f'<path d="{FAR}{d}" fill-rule="evenodd" fill="{lt or lighten(col,.4)}" transform="translate({e} {round(e*.8,1)})"/>'
    s.raw(g+'</g>')
def inside(shape,*draw):
    """paint (d, colour, opacity) clipped to a shape"""
    s.raw(f'<g clip-path="{s.clip(shape if shape[0]=="<" else f"<path d=\'{shape}\'/>")}">')
    for a in draw: s.path(a[0],a[1],opacity=a[2] if len(a)>2 else None)
    s.raw('</g>')
def fade(col,a0,a1,x1=0,y1=0,x2=0,y2=1):
    i=s._id('f'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{a0}"/><stop offset="1" stop-color="{col}" stop-opacity="{a1}"/></linearGradient>'); return f'url(#{i})'
def glow(col,o,mid=.45):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'

# ------------------------------------------------------------------ one camera: 8 above the ground, horizon at y = 236
FL,HY,HC,X0=1250,236,8.0,800
def G(X,Z,Y=0): return X0+FL*X/Z, HY-FL*(Y-HC)/Z
def ground(P,fill,op=None): s.path('M'+'L'.join('%s %s'%tuple(f1(v) for v in G(*p)) for p in P)+'Z',fill,opacity=op)

# ================================================================== morning sky and sea
s.rect(-2,-2,1604,250,s.grad('#1676c8','#3fb4e6','#a5e8f3','#ffedbb'))
SX,SYH=664,HY
d=''
for k in range(30): a0,a1=rad(180+k*6.4),rad(180+(k+.5)*6.4); d+=f'M{SX} {SYH}L{f1(SX+1500*cos(a0))} {f1(SYH+1500*sin(a0))}L{f1(SX+1500*cos(a1))} {f1(SYH+1500*sin(a1))}Z'
s.path(d,'#ffffff',opacity=.13)
s.circle(SX,SYH,150,glow('#fff1b0',.95)); s.circle(SX,SYH,46,'#fff0a0')
s.rect(-2,HY,1604,260,s.grad('#0f78bf','#1490cf','#2fb6df','#5fd6ea'))
for k in range(15): w=70+k*13+R.uniform(-22,22); s.rect(SX-w/2+R.uniform(-14,14),HY+4+k*8.4,w,4.6,'#fff0a8',r=2.3,opacity=.85)
for k in range(46): y=HY+8+118*R.random()**1.2; w=R.uniform(16,46)*(.5+(y-HY)/110); s.rect(R.uniform(0,1600),y,w,3.6,'#bdf1fa',r=1.8,opacity=.75)

def sail(x,y,k,q):
    with s.at(x,y,k): s.ellipse(2,9,34,4,'#0c6aa8',opacity=.5); s.path('M-26 0H28L20 11H-18Z','#ffffff'); s.path('M4 11H20L28 0H10Z','#cfc3ea'); s.path('M-2 -4V-54L-24 -4Z',q); s.path('M3 -4V-46L22 -4Z','#ffffff')
sail(778,262,.6,'#ff6fa8'); sail(560,300,.95,'#8f7bff'); sail(742,330,.8,'#ff8552')

for x,y,q in ((912,34,1),(962,58,.72),(1010,22,.6)): s.path(f'M{f1(x-26*q)} {f1(y-8*q)}Q{f1(x-12*q)} {f1(y-16*q)} {x} {y}Q{f1(x+12*q)} {f1(y-16*q)} {f1(x+26*q)} {f1(y-8*q)}Q{f1(x+12*q)} {f1(y-9*q)} {x} {f1(y+8*q)}Q{f1(x-12*q)} {f1(y-9*q)} {f1(x-26*q)} {f1(y-8*q)}Z','#ffffff')

# ================================================================== the airfield
coast=lambda X:67+5*sin(X*.09+.6)+2*sin(X*.24)
XS=[-75+k*5 for k in range(42)]
ground([(X,coast(X)+3.4) for X in XS]+[(130,11),(-75,11)],'#ffffff'); ground([(X,coast(X)+1.2) for X in XS]+[(130,11),(-75,11)],'#ffe2a0'); ground([(X,coast(X)-6) for X in XS]+[(130,11),(-75,11)],'#35d8a8')
A,Bq=(-9.4,13.2),(-2.7,58); DL=hyp(Bq[0]-A[0],Bq[1]-A[1]); D=((Bq[0]-A[0])/DL,(Bq[1]-A[1])/DL)
def rw(u,v): return A[0]+D[0]*DL*u+D[1]*v, A[1]+D[1]*DL*u-D[0]*v                # along and across the runway
land='M'+'L'.join('%s %s'%tuple(f1(v) for v in G(X,coast(X)-6)) for X in XS)+'V1010H-10Z'
s.raw(f'<g clip-path="{s.clip(f"<path d=\'{land}\'/>")}">')
for k in range(-24,14):                                  # mown stripes beside the runway
    if k%2:
        P_=[]
        for v,ends in ((k*3.4,(0,1)),((k+1)*3.4,(1,0))):
            for e in ends: u=((12-A[1]+D[0]*v)/(D[1]*DL)) if e==0 else 1.9; P_.append(rw(u,v))
        ground(P_,'#24c69b')
s.raw('</g>')
ground([rw(-.1,-3.1),rw(1,-3.1),rw(1,3.1),rw(-.1,3.1)],'#e8f7ff'); ground([rw(-.1,-2.8),rw(.995,-2.8),rw(.995,2.8),rw(-.1,2.8)],'#2c4f9c')
for k in range(6): ground([rw(.945,-2.2+k*.8),rw(.985,-2.2+k*.8),rw(.985,-1.8+k*.8),rw(.945,-1.8+k*.8)],'#ffffff')
for k in range(12): u=.02+k*.078; ground([rw(u,-.16),rw(u+.04,-.16),rw(u+.04,.16),rw(u,.16)],'#ffffff')
AP='#4a86dc'
ground([rw(.33,2.8),rw(.33,8),rw(.50,8),rw(.50,2.8)],AP)                                # taxiway
ap=[(-4.0,11.5),(-3.1,17),(-2.55,22),(-1.9,25.0),(-.2,27.2),(3.5,28.2),(12,28.2),(60,28.2)]; ap2=[(-3.75,11.5),(-2.85,17),(-2.3,21.8),(-1.65,24.6),(-.05,26.6),(3.6,27.6),(12,27.6),(60,27.6)]
for P_,q in ((ap,'#8fc0fa'),(ap2,AP)): s.path(smooth([G(*p) for p in P_])+f'V1010H{f1(G(*P_[0])[0])}Z',q)
for k in range(-1,14): a,b=G(k*3.2,27.5),G(k*3.2,11.5); s.line(*a,*b,'#5f98e8',3.5) if k*3.2>-2 else None
for z in (14.6,17.6,21.4): a,b=G(-2.62+(z-17)*.125,z),G(60,z); s.line(*a,*b,'#5f98e8',3.5)

# the painted mooring circle under the airship
def disc(X,Z,a,b,sg=1,n=28): return smooth([G(X+a*cos(sg*2*pi*k/n),Z+b*sin(sg*2*pi*k/n)) for k in range(n)],True)
def ring_(X,Z,r0,r1,q): s.path(disc(X,Z,r1,r1)+disc(X,Z,r0,r0,-1),q)
ring_(1.75,18.3,4.05,4.45,'#ffe066'); ring_(1.75,18.3,3.5,3.68,'#bfe0ff')
# the shadow of the airship
def rings_in(shape):
    s.raw(f'<g clip-path="{s.clip(shape)}">'); ring_(1.75,18.3,4.05,4.45,'#e8b93f'); ring_(1.75,18.3,3.5,3.68,'#8fbdf2'); s.raw('</g>')
SHD=disc(7.2,19.8,7.0,2.7); s.path(SHD,'#1d4f9f',opacity=.42); rings_in(f'<path d="{SHD}"/>')

# ------------------------------------------------------------------ hangars, planes and trees on the far side of the apron
def hangar(X,Z,w,h,roof,door):
    (x0,y0),(x1,_)=G(X,Z),G(X+w,Z); W=x1-x0; H=h*FL/Z; m=(x0+x1)/2; dx=W*.16; dy=-H*.24
    s.path(f'M{f1(x0)} {f1(y0)}V{f1(y0-H*.45)}Q{f1(x0+W*.04)} {f1(y0-H)} {f1(m)} {f1(y0-H)}Q{f1(x1-W*.04)} {f1(y0-H)} {f1(x1)} {f1(y0-H*.45)}V{f1(y0)}Z',roof)
    s.path(f'M{f1(m)} {f1(y0-H)}L{f1(m+dx)} {f1(y0-H+dy)}Q{f1(x1+dx)} {f1(y0-H+dy)} {f1(x1+dx)} {f1(y0-H*.45+dy)}V{f1(y0+dy)}L{f1(x1)} {f1(y0)}V{f1(y0-H*.45)}Q{f1(x1-W*.04)} {f1(y0-H)} {f1(m)} {f1(y0-H)}Z',darken(roof,.24))
    a,b=x0+W*.09,x1-W*.09; s.path(f'M{f1(a)} {f1(y0)}V{f1(y0-H*.42)}Q{f1(a+W*.04)} {f1(y0-H*.82)} {f1(m)} {f1(y0-H*.82)}Q{f1(b-W*.04)} {f1(y0-H*.82)} {f1(b)} {f1(y0-H*.42)}V{f1(y0)}Z','#17407f')
    for q in range(1,4): s.line(a+(b-a)*q/4,y0-H*.72,a+(b-a)*q/4,y0,'#2a63b3',4)
    s.path(f'M{f1(x0+W*.03)} {f1(y0-H*.4)}Q{f1(x0+W*.07)} {f1(y0-H*.93)} {f1(m-W*.06)} {f1(y0-H*.95)}',stroke=lighten(roof,.45),sw=5)
def plane(x,y,k,body,trim,flip=False,rot=0):
    """a small propeller plane, seen from the side and a little from above"""
    s.ellipse(x+4,y+24*k,64*k,9*k,'#1d4f9f',opacity=.4)
    with s.at(x,y,k,rot,flip):
        s.path('M6 -14L-26 -44L-46 -42L-22 -10Z',darken(trim,.2)); s.path('M-84 -6L-98 -38L-82 -40L-60 -12Z',trim); s.path('M-90 -8C-60 -20 -20 -24 20 -22C52 -20 66 -10 68 0C66 12 40 16 10 16C-30 14 -70 4 -90 -8Z',body); s.path('M-90 -8C-60 2 -10 6 68 0C66 12 40 16 10 16C-30 14 -70 4 -90 -8Z',darken(body,.16)); s.path('M4 -22C12 -36 34 -34 44 -18Z','#0a3566'); s.path('M10 -23C16 -31 24 -31 28 -29L26 -21Z','#8fe3f5')
        s.path('M-14 2L-48 26L-22 30L26 6Z',trim); s.line(70,-20,70,20,'#0a3566',5); s.circle(70,0,6,'#ffe066'); s.circle(-4,24,6,'#0a3566'); s.circle(34,22,6,'#0a3566')
def pine(x,y,h,q='#0f8f74'):
    s.ellipse(x+h*.1,y,h*.3,h*.06,'#0f7f68',opacity=.5); s.tree(x,y,h,q)
for x,y,h in ((528,450,54),(562,440,42),(592,452,50)): pine(x,y,h)
hangar(13.9,31,7.4,3.9,'#ff6fa8','w')

# ------------------------------------------------------------------ a windsock and cones beside the apron
def windsock(x,y,h):
    s.ellipse(x+6,y+3,40,9,'#157a66',opacity=.55); s.ellipse(x,y,26,8,'#cfe0fb'); s.line(x+3,y-2,x+3,y-h,'#8d9fd0',11); s.line(x,y-2,x,y-h,'#ffffff',8); s.circle(x,y-h-6,8,'#ffe066')
    n=5; X=[x+8+k*31 for k in range(n+1)]; Yc=[y-h+18+k*k*1.5 for k in range(n+1)]; rr_=[29-2.9*k for k in range(n+1)]
    s.line(x,y-h+2,X[0],Yc[0]-rr_[0],'#ffffff',4); s.line(x,y-h+36,X[0],Yc[0]+rr_[0],'#ffffff',4)
    for k in range(n):
        q,qd=((CO,COD),(WH,WS))[k%2]; a,b=(X[k],Yc[k],rr_[k]),(X[k+1],Yc[k+1],rr_[k+1])
        d=f'M{a[0]} {a[1]-a[2]:.1f}L{b[0]} {b[1]-b[2]:.1f}Q{b[0]+9} {b[1]:.1f} {b[0]} {b[1]+b[2]:.1f}L{a[0]} {a[1]+a[2]:.1f}Q{a[0]+9} {a[1]:.1f} {a[0]} {a[1]-a[2]:.1f}Z'; s.path(d,q); inside(d,(f'M{a[0]-4} {a[1]+a[2]*.2:.1f}L{b[0]+12} {b[1]+b[2]*.2:.1f}V{b[1]+60:.1f}H{a[0]-4}Z',qd))
    s.ellipse(X[0],Yc[0],8,rr_[0],COD)
def cone(x,y,k=1):
    with s.at(x,y,k): s.ellipse(5,3,30,8,'#1d4f9f',opacity=.5); s.path('M-26 -4H26L22 5H-22Z',COD); s.path('M-6 -58H6L18 -4H-18Z',CO); s.path('M1 -58H6L18 -4H5Z',COD); s.path('M-11 -35H11L14 -21H-14Z','#ffffff'); s.path('M3 -35H11L14 -21H4Z',WS)
WH,WS,WD='#fff6ea','#d5c6ea','#a18fd0'; CO,COD='#ff8552','#c9552f'
windsock(420,958,262); cone(588,872,.86); cone(536,962,1.02)

# ================================================================== the control tower
WH,WS,WD='#fff6ea','#d5c6ea','#a18fd0'; CO,COD='#ff8552','#c9552f'; NV,NVD='#0f3f86','#082a62'
def clip_open(x,y,k,rot,open_=24,ghost=False,col='#7a4ff0'):
    """an open clip: two jaws on a hinge at (x, y), mouth to the left. ghost: only the place where it should be"""
    jaw=lambda sg:f'M6 {-13*sg}H-92C-104 {-13*sg} -108 {-2*sg} -100 {3*sg}L-84 {9*sg}H4Z'
    if ghost:                                            # dashes outside, one flat pale tone inside
        with s.at(x,y,k):
            for w_,q in ((16,NVD),(11,'#ffffff')):
                for sg in (1,-1): s.raw(f'<g transform="rotate({sg*open_})">'); s.path(jaw(sg),q,q,w_,cap='butt',dash='15 9' if w_==11 else None); s.raw('</g>')
            for sg in (1,-1): s.raw(f'<g transform="rotate({sg*open_})">'); s.path(jaw(sg),'#c7b5ff'); s.raw('</g>')
            s.circle(0,0,16,'#c7b5ff')
        return
    with s.at(x,y,k,rot):
        for sg in (1,-1):
            with s.at(0,0,1,sg*open_):
                solid(jaw(sg),col if sg<0 else darken(col,.12),0,6 if sg<0 else 5,darken(col,.38),lighten(col,.45),4)
                for q in range(5): s.path(f'M{-24-q*14} {8*sg}l-5 {7*sg}l-5 {-7*sg}Z',darken(col,.38))
        s.circle(2,2,19,darken(col,.38)); s.circle(0,0,17,col); s.circle(0,0,8,'#ffe066')
def camera_view(x,y,w,h):
    """what the tower's camera sees: the clip hangs to the right of the hose"""
    cp=s.clip(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(x,y,w,h,'#0b3a78')
    for k in range(1,6): s.rect(x+k*w/6-1,y,2,h,'#1d58a5'); s.rect(x,y+k*h/6-1,w,2,'#1d58a5')
    hx=x+w*.40; s.rect(hx-13,y-4,26,h+8,'#ff5f86'); s.rect(hx+3,y-4,10,h+8,'#c42f62'); s.rect(hx-9,y-4,5,h+8,'#ffb0c4')
    clip_open(x+w*.93,y+h*.60,.46,0); s.raw('</g>')
def tower():
    # shaft
    d='M124 560H326V1010H124Z'; s.path(d,WH); inside(d,('M262 540C276 700 276 860 262 1010H340V540Z',WS),('M306 540H340V1010H306Z',WD))
    for y in (676,840):
        q=f'M124 {y}Q225 {y+36} 326 {y}V{y+76}Q225 {y+112} 124 {y+76}Z'; s.path(q,CO); inside(q,(f'M262 {y-30}H340V{y+140}H262Z',COD),(f'M306 {y-30}H340V{y+140}H306Z',darken(COD,.2)))
    for y in (784,948): s.rect(196,y,40,52,NV,r=18); s.rect(202,y+6,28,42,'#ffe9a0',r=13)
    s.path('M138 690V1004',stroke='#ffffff',sw=9,opacity=.6)
    # flare under the cabin
    d='M22 540H428C410 588 344 596 326 664H124C106 596 40 588 22 540Z'; s.path(d,'#e9def5'); inside(d,('M250 540C256 600 262 640 258 670H440V540Z',WD),('M10 536H440V562H10Z','#8c7ac2'))
    q='M118 652Q225 684 332 652V672Q225 704 118 672Z'; s.path(q,NV); inside(q,('M262 640H340V710H262Z',NVD)); s.path('M126 660Q160 670 200 672',stroke='#4f8ade',sw=4)
    # inside of the cabin
    A_=[(-64,150),(40,136),(410,136),(514,150),(470,424),(388,440),(62,440),(-20,424)]; s.poly(A_,'#0c4a92')
    s.poly([(-50,176),(500,176),(486,300),(-36,300)],s.grad('#7fd9f3','#bff0f4','#ffeec0')); s.poly([(-37,292),(487,292),(484,306),(-34,306)],'#f0e6fa')
    for x in (96,225,354): s.poly([(x-5+(x-225)*.05,170),(x+5+(x-225)*.05,170),(x+5,300),(x-5,300)],'#0c4a92')
    s.poly([(-64,150),(40,136),(410,136),(514,150),(508,178),(-58,178)],'#083471')
    for x in (120,330): s.rect(x-44,158,88,12,'#fff3b8',r=6)
    # the camera picture
    s.rect(52,262,128,128,'#061d45',r=15); s.poly([(104,388),(130,388),(136,412),(98,412)],'#061d45'); s.path('M60 300V282a12 12 0 0 1 12 -12H96',stroke='#3f7fd0',sw=4); camera_view(62,272,108,108)
    s.arrow(156,302,112,302,color='#ffffff',sw=9,head=24)
def chip_in_tower():
    CX,CY,CZ=302,326,206; q=c.a
    n0=len(s.out); s.chip(CX,CY,CZ,mood='joy',color=q,arms=False,shadow=False,look=(-4,1),hat='headset'); s.out[n0:]=[o for o in s.out[n0:] if 'M-108 26Q-104 74 -52 64' not in o and 'cx="-48" cy="62"' not in o]
    with s.at(CX,CY,CZ/200): s.path('M-110 22C-108 62 -84 74 -48 58',stroke='#2b2150',sw=9); s.ellipse(-40,52,17,12,NVD); s.ellipse(-42,49,14,9,'#3ae0b0')
    # console
    s.poly([(46,402),(404,402),(392,446),(58,446)],'#1a55a8'); s.poly([(46,402),(404,402),(402,410),(48,410)],'#5fa3ee')
    for k,qq in enumerate(('#ffe066','#3ae0b0','#ff6fa8','#ffe066','#ffffff','#3ae0b0')): s.circle(84+k*26,426,8,darken(qq,.4)); s.circle(84+k*26,424,8,qq)
    s.ellipse(350,420,30,12,'#082a62'); s.ellipse(350,414,26,11,'#c93a7c'); s.ellipse(350,408,26,11,'#ff6fa8')
    # one hand holds the talk button down, the other points at the clip on the screen
    s.arm(CX+.47*CZ,CY+18,446,430,356,400,CZ,color=q); s.glove(354,396,CZ)
    s.arm(CX-.47*CZ,CY+18,182,424,186,372,CZ,color=q)
    with s.at(184,366,1.0,-28):
        s.line(-8,-6,-34,-8,'#cfc3ea',14); s.line(-8,-7,-34,-9,'#ffffff',11.5); s.path('M-14 -14C-16 -24 16 -24 18 -10C20 6 14 18 0 18C-14 18 -18 6 -14 -14Z','#cfc3ea'); s.path('M-14 -15C-16 -24 14 -24 15 -11C17 4 11 15 -1 15C-14 15 -17 5 -14 -15Z','#ffffff')
        for k in range(3): s.line(-10,2+k*7.5,-1,2.5+k*7.5,'#cfc3ea',3)
def tower_front():
    # glass on the slanted sides, window posts
    s.poly([(414,140),(514,152),(470,424),(392,438)],'#dff8ff',opacity=.26); s.poly([(440,146),(470,150),(440,428),(414,433)],'#ffffff',opacity=.30); s.poly([(36,140),(-64,152),(-20,424),(58,438)],'#dff8ff',opacity=.22)
    for a,b in (((40,138),(60,440)),((410,138),(390,440))): s.line(*a,*b,WS,17); s.line(a[0]-2,a[1],b[0]-2,b[1],WH,12)
    s.line(512,152,468,424,WS,13); s.line(510,152,466,424,WH,8)
    # sill, name band
    s.poly([(-36,414),(52,430),(398,430),(486,414),(492,452),(402,474),(48,474),(-42,452)],WH); s.poly([(398,430),(486,414),(492,452),(402,474)],WS); s.poly([(-42,440),(48,461),(402,461),(492,440),(492,452),(402,474),(48,474),(-42,452)],WD)
    s.poly([(-30,456),(56,474),(394,474),(480,456),(462,530),(384,550),(66,550),(-12,530)],NV); s.poly([(394,474),(480,456),(462,530),(384,550)],NVD); s.path('M70 488H200',stroke='#4f8ade',sw=5)
    s.label(225,513,'Tower AI',size=58,color='#ffffff',weight=800)
    # roof, radar and mast
    s.poly([(96,112),(134,84),(316,84),(354,112)],WH); s.poly([(250,84),(316,84),(354,112),(262,112)],WS)
    s.rect(300,40,12,48,WD); 
    with s.at(306,44,1,-32): s.path('M-46 -10C-40 30 40 30 46 -10Z','#3ae0b0'); s.path('M10 20C30 16 44 4 46 -10H26C24 2 18 14 10 20Z','#19a583'); s.ellipse(0,-10,46,11,'#c4ffe9'); s.line(0,-8,0,-40,NV,5); s.circle(0,-42,7,CO)
    s.rect(150,26,9,60,WD); s.circle(154,22,12,'#ff3d5a'); s.circle(150,18,4,'#ffffff'); s.circle(154,22,26,'#ff6f86',opacity=.3)
    s.poly([(-76,134),(34,110),(416,110),(526,134),(526,164),(416,146),(34,146),(-76,164)],CO); s.poly([(416,110),(526,134),(526,164),(416,146)],COD); s.poly([(-76,134),(34,110),(416,110),(526,134),(526,142),(416,119),(34,119),(-76,142)],'#ffb48f')

# ================================================================== the pear-shaped airship
NX,NY,TILT=846,300,-13.5                                 # the end of its neck
def on_ship(u,v): a=rad(TILT); return NX+u*cos(a)-v*sin(a),NY+u*sin(a)+v*cos(a)
PRO=[(0,43),(44,45),(104,58),(190,96),(300,146),(420,177),(530,178),(640,146),(712,90),(748,36),(757,0)]
def rad_at(u):
    for (a,p_),(b,q_) in zip(PRO,PRO[1:]):
        if a<=u<=b: return p_+(q_-p_)*(u-a)/(b-a)
    return 0
def airship():
    G0,G1,G2,G3,GL='#79da55','#4fbf49','#2f9f45','#1f7f45','#d6f9a6'
    with s.at(NX,NY,1,TILT):
        # tail fin behind the body
        s.path('M70 -46L196 -92L150 -198C138 -206 122 -204 112 -192L52 -116C52 -84 58 -60 70 -46Z',COD); s.path('M70 -46L196 -92L150 -198C142 -204 132 -204 124 -200L146 -112Z',CO); s.path('M131 -187L154 -116',stroke='#ffc4a4',sw=7)
        top=[(u,-r) for u,r in PRO]; bot=[(u,r) for u,r in PRO[::-1]]; d=smooth(top)+tail(smooth(bot))+'Z'; s.path(d,G0)
        cv=lambda f:[(u,f*r) for u,r in PRO]
        band=lambda f0,f1_:smooth(cv(f0))+'L'+smooth(cv(f1_)[::-1])[1:]+'Z'
        inside(d,(band(.34,1.05),G1),(band(.70,1.08),G2),(band(.90,1.1),G3),(band(-.10,.17),'#fff6ea'),(band(.05,.17),WS),(band(-.17,-.10),CO),(band(.17,.24),COD))
        for f in (-.86,-.52,.50,.80): s.path(smooth([(u,f*r) for u,r in PRO if u<713]),stroke=G2 if f<.4 else G3,sw=4,opacity=.75)
        inside(d,('M676 -240C704 -110 704 110 676 240H820V-240Z','#ffe066'),('M676 30C690 100 688 170 676 240H820V40C770 60 720 50 676 30Z','#e79f22')); s.path(f'M690 {-rad_at(690)}C706 -60 706 60 690 {rad_at(690)}',stroke='#b8761c',sw=4)
        for u in (250,470): s.path(f'M{u} {-rad_at(u)}C{u+26} {-rad_at(u)*.5:.0f} {u+26} {rad_at(u)*.5:.0f} {u} {rad_at(u)}',stroke=G2,sw=4,opacity=.75)
        s.path(smooth([(196+42*k,-rad_at(196+42*k)*(.78-.012*k)) for k in range(8)]),stroke=GL,sw=18); s.path(smooth([(560,-rad_at(560)*.68),(594,-rad_at(594)*.66)]),stroke=GL,sw=18)
        # side fin in front
        q='M58 -12C100 -26 150 -30 206 -22C196 8 150 40 92 58C74 54 62 30 58 -12Z'; s.raw('<g transform="translate(6 12)">'); s.path(q,G3,opacity=.55); s.raw('</g>'); s.path(q,CO); inside(q,('M50 20C110 24 160 6 210 -24V80H50Z',COD)); s.path('M72 -8C104 -16 140 -19 176 -17',stroke='#ffc4a4',sw=6)
        # cuff around the neck
        d='M-8 -45C-14 -20 -14 20 -8 45L46 48C40 20 40 -20 46 -48Z'; s.path(d,'#ffe066'); inside(d,('M-20 14C10 22 30 20 60 14V60H-20Z','#e79f22')); s.path('M4 -36C1 -20 1 -6 2 4',stroke='#fff6c8',sw=6)
        s.path('M-8 -45C-20 -20 -20 20 -8 45C0 20 0 -20 -8 -45Z',NV)
        # gondola with a small engine
        for x in (322,540): s.line(x,rad_at(x)-8,x+14,rad_at(x)+30,NV,9)
        d='M290 186H568C582 186 586 200 578 216C566 238 548 246 522 246H350C316 246 290 222 290 186Z'; s.path(d,'#ffffff'); inside(d,('M280 216H620V270H280Z',WS),('M520 180H620V270H492Z',WD,.55)); s.rect(290,184,284,10,CO,r=5)
        for k in range(5): s.rect(330+k*42,199,29,23,NV,r=8); s.path(f'M{336+k*42} 211v-3a5 5 0 0 1 5 -5h5',stroke='#8fe3f5',sw=4)
    x,y=on_ship(352,96); s.line(x+4,y-4,x+30,y-34,NVD,12); s.rect(x-34,y-15,84,32,NVD,r=16); s.rect(x-36,y-18,84,31,NV,r=15.5); s.rect(x-22,y-14,50,7,'#2f6fc0',r=3.5); s.ellipse(x-38,y-2,9,52,'#e9fbff',opacity=.7); s.path(f'M{x-38:.0f} {y-50:.0f}Q{x-30:.0f} {y-26:.0f} {x-38:.0f} {y-2:.0f}Q{x-46:.0f} {y+22:.0f} {x-38:.0f} {y+46:.0f}',stroke='#ffffff',sw=6); s.circle(x-38,y-2,9,'#ffe066')
airship()

# ================================================================== the two hoses
def along(P,n=60):
    """points and directions along a soft curve"""
    out=[]; m=len(P)
    for i in range(m-1):
        a,b,e,h=P[max(0,i-1)],P[i],P[i+1],P[min(m-1,i+2)]
        for k in range(n):
            u=k/n; q=lambda j:.5*(2*b[j]+(e[j]-a[j])*u+(2*a[j]-5*b[j]+4*e[j]-h[j])*u*u+(3*b[j]-a[j]-3*e[j]+h[j])*u**3); out.append((q(0),q(1)))
    out.append(P[-1]); L=[0]
    for (a,b),(e,h) in zip(out,out[1:]): L.append(L[-1]+hyp(e-a,h-b))
    def at(d):
        d=max(0,min(L[-1],d)); i=max(1,next((k for k,v in enumerate(L) if v>=d),len(L)-1)); f=(d-L[i-1])/((L[i]-L[i-1]) or 1); (a,b),(e,h)=out[i-1],out[i]; l=hyp(e-a,h-b) or 1; return a+(e-a)*f,b+(h-b)*f,(e-a)/l,(h-b)/l
    return at,L[-1]
def hose(P,w,col,dk,lt,step=17):
    at,L=along(P); d=smooth([at(L*k/22)[:2] for k in range(23)]); s.path(d,stroke=darken(dk,.25),sw=w+7,cap='butt'); s.path(d,stroke=col,sw=w,cap='butt')
    off=lambda q:smooth([(x-dy*q,y+dx*q) for x,y,dx,dy in (at(L*k/22) for k in range(23))])
    s.path(off(-w*.31),stroke=dk,sw=w*.38,cap='butt'); s.path(off(w*.27),stroke=lt,sw=w*.13,cap='butt')
    r=''
    for k in range(1,int(L/step)+1):
        x,y,dx,dy=at(k*step-4); nx,ny=-dy*w/2,dx*w/2; r+=f'M{f1(x+nx)} {f1(y+ny)}Q{f1(x+dx*7)} {f1(y+dy*7)} {f1(x-nx)} {f1(y-ny)}'
    s.path(r,stroke=darken(dk,.18),sw=3.4,opacity=.7,cap='butt'); return at,L
def clip_shut(x,y,rot,k=1,col='#7a4ff0'):
    """a closed clip across a hose"""
    dk=darken(col,.38); lt=lighten(col,.5)
    with s.at(x,y,k,rot):
        s.rect(-45,-14,98,36,'#082a62',r=13,opacity=.35); s.rect(-50,-18,100,17,col,r=8); s.rect(-50,-1,100,18,darken(col,.18),r=8); s.rect(-50,-3,100,5,dk); s.path('M-42 -12H20',stroke=lt,sw=4.5)
        s.path('M-50 -20C-64 -20 -64 19 -50 19',stroke=dk,sw=8); s.circle(50,0,17,dk); s.circle(49,-1,14,col); s.circle(49,-1,6,'#ffe066')
def socket(x,y):
    s.ellipse(x+5,y+9,56,17,'#1d4f9f',opacity=.5); s.ellipse(x,y+5,52,16,NVD); s.ellipse(x,y,52,16,'#2f6fc0'); s.ellipse(x,y-1,38,11,NV)
    for k in range(6): s.circle(x+45*cos(k*pi/3+.5),y+13*sin(k*pi/3+.5),3.6,'#bfe0ff')
def cut_end(x,y,dx,dy,w,col):
    a=math.degrees(math.atan2(dy,dx))
    with s.at(x,y,1,a): s.ellipse(0,0,w*.26,w*.57,darken(col,.45)); s.ellipse(0,0,w*.17,w*.44,'#1a0f38')
W1,W2=40,40; HG,HGD,HGL='#a6e84e','#5cae2c','#e6ffb0'; HR,HRD,HRL='#ff5f86','#c42f62','#ffb8c8'
socket(690,762); socket(1086,748)
# left hose: clipped three times and cut between the upper two
U1=[(838,303),(792,312),(750,350),(732,416),(734,478)]; D1=[(712,540),(714,600),(702,684),(690,760)]
s.path('M'+smooth(U1)[1:],stroke='#082a62',sw=4,opacity=0)
a1,l1=hose(U1,W1,HG,HGD,HGL); a2,l2=hose(D1,W1,HG,HGD,HGL)
x,y,dx,dy=a1(l1); cut_end(x,y,dx,dy,W1,HG); x,y,dx,dy=a2(0); cut_end(x,y,-dx,-dy,W1,HG)
for at,d in ((a1,l1-50),(a2,46),(a2,112)): x,y,dx,dy=at(d); clip_shut(x,y,math.degrees(math.atan2(dy,dx))-90,.92)
# right hose: still whole
vx,vy=on_ship(192,93); 
with s.at(vx,vy,1,TILT): s.rect(-30,-8,60,24,NV,r=8); s.rect(-24,-8,48,8,'#2f6fc0',r=4)
H2=[(vx+3,vy+14),(1064,440),(1056,530),(1068,650),(1086,746)]; a3,l3=hose(H2,W2,HR,HRD,HRL)

# ================================================================== the crew robot, seen from behind; it looks up to the tower
YE,YD,YL='#ffd84a','#e79f22','#fff2b0'
def link(x0,y0,x1,y1,w0,w1,col=WH,dk=WS,ln=CO):
    """one stiff arm part between two joints"""
    d=tube([(x0,y0,w0),((x0+x1)/2,(y0+y1)/2,(w0+w1)/2),(x1,y1,w1)],.8,.8); solid(d,col,8,6,dk,'#ffffff',4); l=hyp(x1-x0,y1-y0); ux,uy=(x1-x0)/l,(y1-y0)/l
    for f in (.36,.64): x,y=x0+(x1-x0)*f,y0+(y1-y0)*f; w=(w0+(w1-w0)*f)/2-1; s.path(f'M{f1(x-uy*w)} {f1(y+ux*w)}L{f1(x+uy*w)} {f1(y-ux*w)}',stroke=ln,sw=11,cap='butt')
def joint(x,y,r,col=CO): s.circle(x+3,y+5,r,NVD,opacity=.45); s.circle(x,y,r,NV); s.circle(x,y,r*.78,col); s.path(f'M{f1(x+r*.5)} {f1(y-r*.6)}A{f1(r*.78)} {f1(r*.78)} 0 0 1 {f1(x-r*.4)} {f1(y+r*.67)}A{f1(r)} {f1(r)} 0 0 0 {f1(x+r*.5)} {f1(y-r*.6)}Z',darken(col,.25)); s.circle(x,y,r*.32,NV); s.path(f'M{f1(x-r*.56)} {f1(y-r*.1)}a{f1(r*.56)} {f1(r*.56)} 0 0 1 {f1(r*.4)} {f1(-r*.42)}',stroke=lighten(col,.6),sw=r*.12)
RX,RY=916,942
def robot():
    # tracks
    s.ellipse(RX+14,RY+8,196,30,'#1d4f9f',opacity=.55); rings_in(f'<ellipse cx="{RX+14}" cy="{RY+8}" rx="196" ry="30"/>')
    s.rect(RX-150,RY-58,300,64,NVD,r=32); s.rect(RX-150,RY-62,300,60,NV,r=30); s.rect(RX-136,RY-60,272,8,'#2f6fc0',r=4)
    for k in range(5): x=RX-108+k*54; s.circle(x,RY-31,21,'#082a62'); s.circle(x,RY-32,15,YE); s.circle(x,RY-32,6,NV)
    d=f'M{RX-112} {RY-96}H{RX+112}L{RX+124} {RY-58}H{RX-124}Z'; s.path(d,'#ffe066'); inside(d,*[(f'M{RX-140+k*44} {RY-50}l26 -54h20l-26 54Z',NV) for k in range(7)])
    # body
    d=f'M{RX-126} {RY-214}C{RX-126} {RY-262} {RX+126} {RY-262} {RX+126} {RY-214}L{RX+98} {RY-92}H{RX-98}Z'; solid(d,YE,26,0,YD,YL,8)
    s.rect(RX-96,RY-190,192,80,NVD,r=17,opacity=.35); s.rect(RX-98,RY-196,192,80,'#ffffff',r=17); s.rect(RX-91,RY-189,178,66,'none',r=12,stroke=CO,sw=5); s.label(RX-2,RY-155,'Crew AI',size=45,color=INK,weight=800)
    for k in range(4): s.rect(RX-40+k*22,RY-228,13,20,YD,r=5)
    # neck and head
    for k in range(3): s.rect(RX-36,RY-262-k*13,72,11,('#2f6fc0','#17407f')[k%2],r=5)
def robot_head(x,y):
    with s.at(x,y,1,-7):
        s.line(62,-30,74,-98,NV,8); s.circle(75,-102,13,CO); s.circle(71,-106,4,'#ffffff')
        for r in (30,48): s.path(f'M{f1(75+r*cos(rad(-160)))} {f1(-102+r*sin(rad(-160)))}A{r} {r} 0 0 1 {f1(75+r*cos(rad(-100)))} {f1(-102+r*sin(rad(-100)))}',stroke='#ffffff',sw=7)
        d='M-46 -66H46C76 -66 90 -46 90 -16V18C90 46 74 62 46 62H-46C-74 62 -90 46 -90 18V-16C-90 -46 -74 -66 -46 -66Z'; solid(d,YE,20,8,YD,YL,7)
        d='M-54 -42H16C36 -42 44 -30 44 -12V12C44 30 36 40 16 40H-54C-74 40 -82 28 -82 10V-10C-82 -30 -74 -42 -54 -42Z'; s.path(d,NVD); s.path('M-70 -12C-70 -24 -64 -30 -54 -30H-30',stroke='#2f6fc0',sw=6)
        for ex,w,h in ((-46,15,18),(2,17,19)): s.ellipse(ex,-4,w,h,'#8ff5d8'); s.ellipse(ex-w*.34,-9,w*.55,h*.56,NVD); s.circle(ex-w*.5,-14,3.8,'#ffffff')
        s.path('M-34 24q6 -6 12 0t12 0',stroke='#8ff5d8',sw=5)
        s.path('M-62 -28q12 -9 26 -3M-12 -31q14 -7 28 3',stroke='#8ff5d8',sw=5)
        s.circle(62,2,30,NV); s.circle(62,2,23,CO); s.path('M76 -16A23 23 0 0 1 52 23A30 30 0 0 0 76 -16Z',COD); s.circle(62,2,9,NV)
def gripper(x,y,rot,k=1,open_=1):
    """two metal fingers that point up at rot 0"""
    with s.at(x,y,k,rot):
        for sg in (-1,1): s.path(f'M{sg*6} 0L{sg*(22+6*open_)} -20L{sg*(16+6*open_)} -54',stroke=NVD,sw=17); s.path(f'M{sg*6} 0L{sg*(22+6*open_)} -20L{sg*(16+6*open_)} -54',stroke='#9fc6f5',sw=10)
        s.rect(-22,-8,44,24,NV,r=9); s.rect(-22,-8,44,8,'#2f6fc0',r=4)
robot()
# left arm: holds the airship by a ring on its neck
hx,hy=on_ship(34,50); s.path(f'M{f1(hx-20)} {f1(hy-6)}C{f1(hx-26)} {f1(hy+44)} {f1(hx+30)} {f1(hy+44)} {f1(hx+22)} {f1(hy-14)}',stroke=NVD,sw=15); s.path(f'M{f1(hx-20)} {f1(hy-6)}C{f1(hx-26)} {f1(hy+44)} {f1(hx+30)} {f1(hy+44)} {f1(hx+22)} {f1(hy-14)}',stroke='#fff6ea',sw=8)
SL,EL,WL=(RX-112,RY-218),(836,568),(884,438)
gripper(WL[0]+4,WL[1]-18,12,1.0,-.2)
link(*SL,*EL,54,46); link(*EL,*WL,46,36); joint(*WL,21); joint(*EL,31); joint(*SL,41)
robot_head(908,598)

# right arm: the open clip is a little too far to the right of the hose; the dashed outline shows where it should be
CLY=524; HGX=1201; TGX=HGX-86
clip_open(TGX,CLY,1.0,0,ghost=True)
AX_=CLY-70; s.path(f'M{HGX-30} {AX_}H{TGX+16}',stroke=NVD,sw=30); s.poly([(TGX-20,AX_),(TGX+26,AX_-32),(TGX+26,AX_+32)],NVD,NVD,12); s.path(f'M{HGX-30} {AX_}H{TGX+16}',stroke='#ffffff',sw=18); s.poly([(TGX-20,AX_),(TGX+26,AX_-32),(TGX+26,AX_+32)],'#ffffff')
SR,ER,WR=(RX+112,RY-218),(1240,718),(1279,CLY+4)
link(*SR,*ER,54,46); link(*ER,*WR,46,36)
clip_open(HGX,CLY,1.0,0)
for sg in (-1,1): s.path(f'M{WR[0]-14} {CLY+sg*6}L{WR[0]-36} {CLY+sg*24}L{HGX+3} {CLY+sg*15}',stroke=NVD,sw=17); s.path(f'M{WR[0]-14} {CLY+sg*6}L{WR[0]-36} {CLY+sg*24}L{HGX+3} {CLY+sg*15}',stroke='#a9ccf7',sw=10)
s.rect(WR[0]-32,CLY-20,20,42,NV,r=8)
joint(*WR,25); joint(*ER,31); joint(*SR,41)
with s.at(WR[0]+6,CLY-50,1,-14): s.rect(-6,14,12,22,NVD); s.rect(-24,-18,56,36,NVD,r=10); s.rect(-24,-20,56,34,'#17509e',r=10); s.rect(-18,-16,40,6,'#5fa3ee',r=3); s.rect(-38,-13,18,24,NVD,r=5); s.ellipse(-39,-1,5.5,11,'#8fe3f5'); s.circle(20,2,5.5,'#ff3d5a')

# ================================================================== the helper with spare clips and the scissors
SK_,SKD,SKL='#d99a6c','#b06f48','#f0bd94'; HA,HAL='#24123a','#5a3f86'; VE,VED='#ff8552','#c9552f'; LIM='#eaff5a'
def person(x,y,k):
    with s.at(x,y,k):
        s.ellipse(20,304,120,16,'#1d4f9f',opacity=.55)
        # braid behind
        s.path(tube([(40,-62,34),(74,-20,34),(78,40,30),(64,92,22)],.8,.4),HA)
        for a,b in ((66,-14),(76,20),(74,56)): s.path(f'M{a-12} {b-6}q12 10 24 0',stroke=HAL,sw=4)
        s.line(60,84,74,90,'#ff6fa8',10)
        # legs
        solid(tube([(24,150,56),(36,220,48),(40,284,40)],.6,.2),'#1d4f9f',10,0,'#123a7c'); solid(tube([(-22,150,56),(-24,220,48),(-22,284,40)],.6,.2),'#2560b8',12,0,'#17478f')
        for a in (-24,40): s.path(f'M{a-30} 304C{a-34} 284 {a-18} 276 {a-4} 274H{a+20}V304Z','#ffc53d'); s.rect(a-32,298,54,9,'#7a4a1c',r=4)
        # far arm rests on the cart
        d=smooth([(-34,6),(-56,30),(-58,90),(-56,160),(56,160),(60,90),(58,30),(36,6)],True); solid(d,VE,16,0,VED,'#ffc09e',6)
        inside(d,('M-70 92H70V112H-70Z',LIM),('M-70 104H70V112H-70Z','#c6d934'),('M-38 -10H-20V170H-38Z',LIM),('M22 -10H40V170H22Z','#c6d934'),('M-70 160V142H70V160Z',VED))
        s.path('M-16 -2C-10 20 10 20 20 -4L14 -26H-12Z',SKD); s.path('M-24 2L0 32L26 0L34 12L4 48L-32 14Z','#ffffff')
        s.path(tube([(52,30,42),(76,86,36),(38,124,30)],.7,0),'#e3d6f2'); s.path(tube([(50,28,40),(73,84,33),(38,122,28)],.7,0),'#ffffff'); s.line(34,112,42,136,'#cfc3ea',8); solid(tube([(34,124,26),(4,122,24),(-18,118,26)],0,.9),SK_,4,5,SKD)
        for q in range(3): s.path(f'M{-27+q*2} {111+q*8}h14',stroke=SKD,sw=3)
        # near arm holds up a clip
        s.path(tube([(-46,30,44),(-96,52,38),(-116,4,32)],.7,0),'#cfc3ea'); s.path(tube([(-48,26,42),(-96,47,35),(-114,2,29)],.7,0),'#ffffff'); s.line(-132,8,-98,-4,'#cfc3ea',8)
        head_w(2,-82,.98,6)
        solid(tube([(-116,-4,26),(-122,-28,32),(-126,-48,34)],0,.8),SK_,6,3,SKD)
def head_w(x,y,k,rot):
    with s.at(x,y,k,rot):
        s.path(smooth([(40,-30),(56,6),(50,44),(30,54),(20,20)],True),HA)
        F=smooth([(46,-34),(50,8),(40,44),(12,62),(-18,60),(-42,38),(-52,8),(-50,-26),(-20,-48),(20,-48)],True); s.path(F,SK_); inside(F,('M60 -50C40 -4 36 40 -20 62L10 90H80V-50Z',SKD,.5),('M-70 -40C-20 -30 30 -30 70 -36V-70H-70Z',SKD,.55))
        s.path('M52 -30C44 -10 46 10 36 26C28 10 30 -20 24 -34Z',HA); s.circle(40,10,11,SK_); s.path('M37 6q8 0 6 9',stroke=SKD,sw=3.5); s.circle(40,26,5,'#3ae0b0')
        for ex,w,h in ((-30,11,15),(4,13.5,16.5)): s.ellipse(ex,0,w,h,'#ffffff'); s.ellipse(ex-w*.34,-4,w*.58,h*.62,NIGHT); s.circle(ex-w*.34-2.5,-8,3.6,'#ffffff')
        s.path('M-42 -18q8 -7 18 -3M-6 -21q12 -7 24 2',stroke=HA,sw=5); s.path('M-15 10q-11 5 -2 12',stroke=SKD,sw=5)
        s.path('M-38 27C-24 34 -8 34 6 28C4 44 -6 50 -18 50C-30 49 -37 40 -38 27Z','#7a1230'); s.path('M-35 29C-24 34 -8 34 3 30L1 36C-10 40 -24 40 -33 36Z','#ffffff'); s.ellipse(20,26,10,7,'#ff6a5a',opacity=.45); s.ellipse(-40,21,5,6,'#ff6a5a',opacity=.35)
        # hard hat
        s.path('M-56 -28C-60 -92 -20 -104 4 -102C38 -100 58 -72 54 -28C24 -42 -26 -42 -56 -28Z','#ffffff'); s.path('M14 -101C42 -94 58 -70 54 -28C46 -32 38 -34 28 -36C38 -62 34 -86 14 -101Z','#cfc3ea'); s.path('M-8 -103C-4 -104 4 -104 8 -102C12 -84 12 -60 8 -39C2 -40 -6 -40 -12 -39C-14 -60 -12 -86 -8 -103Z','#3ae0b0'); s.path('M-44 -44C-46 -66 -36 -80 -24 -86',stroke='#ffffff',sw=6)
        s.path('M-78 -22C-60 -44 24 -48 56 -30C60 -24 58 -20 52 -22C24 -34 -30 -34 -62 -14C-74 -8 -84 -14 -78 -22Z','#ffffff'); s.path('M-70 -12C-34 -34 24 -34 52 -22C58 -20 60 -24 56 -30C24 -42 -40 -38 -76 -16Z','#cfc3ea')
def cart(x,y):
    s.ellipse(x+10,y+8,112,15,'#1d4f9f',opacity=.55)
    # giant scissors lean in the box
    with s.at(x+34,y-166,1,16):
        for sg in (-1,1):
            with s.at(0,40,1,sg*9): s.path(f'M-7 0L{-sg*2} 90L9 0Z','#cfe0fb'); s.path(f'M{sg*7} -4C{sg*4} -22 {sg*10} -30 {sg*14} -34',stroke='#ff3d5a',sw=13); s.ellipse(sg*24,-56,18,25,'none') ; s.raw(f'<ellipse cx="{sg*24}" cy="-56" rx="17" ry="24" fill="none" stroke="#ff3d5a" stroke-width="12"/>')
        s.circle(0,42,7,NV)
    for a,b,r in ((-52,-96,-62),(-18,-112,-84),(8,-92,-112)): clip_shut(x+a,y+b,r,.62)
    d=f'M{x-88} {y-96}H{x+88}L{x+78} {y-22}H{x-78}Z'; s.path(d,'#19b98c'); inside(d,(f'M{x+34} {y-100}H{x+100}V{y}H{x+24}Z','#0f8f74')); s.rect(x-94,y-104,188,17,'#5cf5cb',r=7); s.rect(x+34,y-104,60,17,'#2fc79c',r=7); s.path(f'M{x-72} {y-74}L{x-68} {y-44}',stroke='#8ff5d8',sw=7)
    s.rect(x-92,y-26,184,14,NV,r=6)
    for a in (-60,60): s.circle(x+a,y-4,16,NVD); s.circle(x+a,y-5,8,'#9fc6f5')
person(1494,660,1.0); cart(1380,952)
clip_shut(1494-134,660-68,-20,.92)
with s.at(1494,660):
    for q in range(3): s.line(-135+q*12,-64-q*3,-129+q*12,-45-q*3,SKD,13); s.line(-136+q*12,-65-q*3,-130+q*12,-47-q*3,SK_,10)

tower(); chip_in_tower(); tower_front()

# ================================================================== words
s.speech(690,92,'Move right arm to the left!',tail=(-306,216),size=45,maxw=330,pad=27,fill='#ffffff',color=INK)
s.path('M604 556L700 518L640 598Z',NVD,opacity=.3); s.rect(468,540,182,108,NVD,r=22,opacity=.3); s.path('M600 550L701 508L634 594Z','#ffe066'); s.rect(464,532,182,108,'#ffe066',r=22); s.label(555,587,'3 clips,\nthen snip',size=36,color=INK,weight=800,lh=1.12)

s.save('/home/user/sky-book/art/johns-hopkins-krieger-2.svg')
