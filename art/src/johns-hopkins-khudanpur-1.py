import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# An undersea library. An octopus reads a book aloud: its voice leaves the microphone as an orange ribbon, the book's text leaves the page as a white one.
# Both run side by side, word under word. A crab cuts them where the wave is flat. Halves that say the same stay together and go into an open chest.
# The reader said "arms" where the book says "arm", so Chip, who listens and reads at once, takes that pair out.
s=Scene('johns-hopkins-khudanpur-1','ocean-deep',title='An octopus reads aloud, a crab cuts, Chip checks',
  desc='In a library under the sea an octopus reads a book into a microphone. An orange ribbon with a sound wave and a white ribbon with print run side by side to the right. A crab cuts both where the wave is flat. The cut halves fit like puzzle pieces, but Chip pulls out a pair whose words, arms and arm, do not match.')
c=s.c; INK=c.ink; sin,cos,pi,rad=math.sin,math.cos,math.pi,math.radians
VOICE,VOICED=('#ff8a4a','#c9502a')                        # the voice
PAGE,PAGED,PRINT=('#fffaf0','#b9b2dc','#1c3a7a')           # the book
PINK,PINKD='#ff5f9f','#cf3a82'                             # octopus
RED,REDD,REDL='#f03a4e','#a91c42','#ff7a80'                # crab
YEL,GOLD,MINT,VIO='#ffd23f','#d79a14','#3ae0b0','#8a63f2'

# ================================================================== helpers
def P2(p): return f'{f1(p[0])} {f1(p[1])}'
def curve(pts,close=True,k=1/6):
    """smooth curve through points"""
    m=len(pts); g=(lambda i:pts[i%m]) if close else (lambda i:pts[max(0,min(m-1,i))]); d=f'M{P2(pts[0])}'
    for i in range(m if close else m-1):
        a,b,q,e=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(q[0]-a[0])*k)} {f1(b[1]+(q[1]-a[1])*k)} {f1(q[0]-(e[0]-b[0])*k)} {f1(q[1]-(e[1]-b[1])*k)} {P2(q)}'
    return d+('Z' if close else '')
def spline(pts,n=9):
    """points on a smooth open curve"""
    m=len(pts); g=lambda i: pts[i] if 0<=i<m else ((2*pts[0][0]-pts[1][0],2*pts[0][1]-pts[1][1]) if i<0 else (2*pts[-1][0]-pts[-2][0],2*pts[-1][1]-pts[-2][1])); out=[]
    for i in range(m-1):
        a,b,q,e=g(i-1),g(i),g(i+1),g(i+2)
        for k in range(n):
            t=k/n; out.append(tuple(.5*((2*b[j])+(-a[j]+q[j])*t+(2*a[j]-5*b[j]+4*q[j]-e[j])*t*t+(-a[j]+3*b[j]-3*q[j]+e[j])*t**3) for j in (0,1)))
    return out+[pts[-1]]
def pl(pts,close=True): return 'M'+'L'.join(P2(p) for p in pts)+('Z' if close else '')
def _st(stops): return ''.join(f'<stop offset="{o:.3g}" stop-color="{q}"'+(f' stop-opacity="{a:.3g}"' if a<1 else '')+'/>' for o,q,a in stops)
def lin(stops,x1,y1,x2,y2):
    i=s._id('l'); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}">{_st(stops)}</linearGradient>'); return f'url(#{i})'
def radg(stops,x,y,r):
    i=s._id('r'); s.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}">{_st(stops)}</radialGradient>'); return f'url(#{i})'
@contextlib.contextmanager
def within(d):
    cp=s.clip(d if d[0]=='<' else f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
@contextlib.contextmanager
def turn(a,x,y): s.raw(f'<g transform="rotate({f1(a)} {f1(x)} {f1(y)})">'); yield; s.raw('</g>')

# ================================================================== water and the library arcade
s.rect(-2,-2,1604,1004,lin([(0,'#7fe3f4',1),(.28,'#36b3e2',1),(.62,'#1673bd',1),(1,'#0b3f86',1)],120,-60,1180,980))
s.circle(230,-120,760,radg([(0,'#ffffff',.85),(.4,'#c8f7ff',.38),(1,'#8be8ff',0)],230,-120,760))
BOOKS=['#3fc3c9','#5a8df0','#7d73ea','#a77fe6','#56b4f0','#8fd6f5','#36a9a6','#cf86d0','#e8a0b4','#f0d59a']
def bookrow(x0,x1,y,h,seed):
    """books standing on a shelf whose top is at y"""
    r=random.Random(seed); x=x0
    while x<x1-8:
        w=min(r.uniform(14,28),x1-x); hh=h*r.uniform(.66,.97); q=mix(r.choice(BOOKS),'#1a62aa',.26)
        if r.random()<.07: x+=w*.8; continue
        s.rect(x,y-hh,w-1.6,hh,q,r=2.5); s.rect(x+w*.62,y-hh,w*.38-1.6,hh,darken(q,.16),r=2)
        if r.random()<.6: s.rect(x+2,y-hh*.80,w-6,4.5,lighten(q,.38))
        x+=w
def arch(xc,w,y0,y1,shelves,seed,nook=False):
    """an arched opening in the stone wall with book shelves inside; nook = a lit reading corner on top"""
    L,Rr=xc-w/2,xc+w/2; r=w/2; d=lambda g:f'M{f1(L-g)} {y1}V{f1(y0+r)}A{f1(r+g)} {f1(r+g)} 0 0 1 {f1(Rr+g)} {f1(y0+r)}V{y1}Z'
    s.path(d(22),'#5db4ea'); s.path(f'M{f1(xc)} {f1(y0-22)}A{f1(r+22)} {f1(r+22)} 0 0 1 {f1(Rr+22)} {f1(y0+r)}V{y1}H{f1(xc)}Z','#3f98d8')
    for k in range(1,9):
        a=pi*k/9; s.line(xc-cos(a)*(r+2),y0+r-sin(a)*(r+2),xc-cos(a)*(r+22),y0+r-sin(a)*(r+22),'#2a79bb',3)
    with within(d(0)):
        s.rect(L-2,y0-4,w+4,y1-y0+8,lin([(0,'#0f529a',1),(1,'#0c3d7c',1)],0,y0,0,y1))
        if nook: s.rect(L,y0-2,w,shelves[1][0]-y0+2,'#2a3f9c'); s.circle(xc,y0+56,150,radg([(0,'#ffe9a0',.95),(.35,'#ffc46b',.62),(1,'#ff9f6b',0)],xc,y0+56,150))
        for i,(ys,hs) in enumerate(shelves):
            if nook and i==0: continue
            if not (nook and i==1): bookrow(L+5,Rr-3,ys,hs,f'{seed}{i}')
            s.rect(L,ys,w,11,'#4a9fda'); s.rect(L,ys+11,w,6,'#0a3570')
        s.path(f'M{f1(L)} {y1}V{f1(y0+r)}A{f1(r)} {f1(r)} 0 0 1 {f1(xc)} {f1(y0)}V{f1(y0+16)}A{f1(r)} {f1(r)} 0 0 0 {f1(L+16)} {f1(y0+r+10)}V{y1}Z','#082f66',opacity=.45)
s.rect(-2,-2,1604,760,lin([(0,'#4fb6e6',.30),(.45,'#2a86cb',.8),(1,'#1a69ad',1)],0,0,900,300))
SH=((172,92),(284,92),(396,92),(508,92),(620,92))
for i,x in enumerate((-18,226,470,714,958,1202,1446)): arch(x,196,40,656,SH,f'a{i}',nook=i>4)
# plinth
s.rect(-2,656,1604,22,'#5db4ea'); s.rect(-2,678,1604,200,lin([(0,'#2d86c9',1),(1,'#1b62a6',1)],0,678,0,800)); s.rect(-2,678,1604,8,'#0f4a8e',opacity=.5)
s.path(''.join(f'M{x} 690V800' for x in range(60,1600,150)),stroke='#17579a',sw=5)
s.rect(-2,-2,1000,1004,lin([(0,'#c9f7ff',.62),(.5,'#8fe6fb',.22),(1,'#8be8ff',0)],0,0,620,420))

# ------------------------------------------------------------------ volunteers in the reading corners
def smallbook(k,col,col2):
    """an open book seen from outside, for a small reader"""
    with s.at(0,0,k):
        s.poly([(-58,-34),(0,-22),(58,-34),(56,-42),(0,-30),(-56,-42)],'#fff3d6'); s.poly([(-60,-34),(-2,-22),(-2,44),(-62,30)],col,col,5); s.poly([(60,-34),(2,-22),(2,44),(62,30)],col2,col2,5); s.path('M-48 -20L-14 -13V28L-49 20ZM48 -20L14 -13V28L49 20Z',stroke='#ffe9a8',sw=3)
def reader_kit(x,y,sg):
    """hanging lamp and small microphone"""
    s.line(x-sg*8,38,x-sg*8,66,'#0a3570',5); s.path(f'M{x-sg*8-30} 92Q{x-sg*8-24} 62 {x-sg*8} 62T{x-sg*8+30} 92Z','#ffc94a'); s.ellipse(x-sg*8,92,30,7,'#fff6cf')
    mx=x+sg*94; s.path(f'M{mx} {y+62}V{y+18}Q{mx} {y+4} {mx-sg*14} {y-6}',stroke='#0a2a5c',sw=6); s.rect(mx-16,y+58,32,8,'#0a2a5c',r=4)
    with s.at(mx-sg*18,y-16,1,-sg*38): s.rect(-11,-19,22,36,'#dfe9ff',r=11); s.path('M-7 -8h14M-7 2h14',stroke='#1c3a7a',sw=4)
def turtle(x,y):
    with s.at(x,y):
        s.ellipse(0,18,76,54,'#1f8f6e'); s.ellipse(0,12,70,50,'#35b98a'); s.path('M-40 -18L0 -34L40 -18M-62 8L-40 -18M62 8L40 -18M0 -34V-44',stroke='#1f8f6e',sw=5)
        s.ellipse(0,-42,36,34,'#a6e67e'); s.path('M36 -42A36 34 0 0 1 -14 -11C14 -14 26 -40 20 -70A36 34 0 0 1 36 -42Z','#6fc46b')
        for q in (-14,14): s.circle(q,-46,11,'#ffffff'); s.circle(q+1,-41,6,NIGHT); s.circle(q,-46,12,'none',stroke='#ff6f91',sw=4)
        s.path('M-7 -24q8 12 16 0Z','#7a1240'); s.path('M-26 -64q8 -8 18 -5',stroke='#3f9a58',sw=4)
        s.raw('<g transform="translate(0 36)">'); smallbook(.9,'#ff8a6b','#e2654f'); s.raw('</g>')
        for q in (-1,1): s.path(f'M{q*62} 10Q{q*78} 40 {q*50} 50',stroke='#a6e67e',sw=20)
def puffer(x,y):
    with s.at(x,y):
        d=''
        for k in range(20): a=2*pi*k/20; d+=f'M{f1(62*cos(a-.11))} {f1(-4+58*sin(a-.11))}L{f1(78*cos(a))} {f1(-4+73*sin(a))}L{f1(62*cos(a+.11))} {f1(-4+58*sin(a+.11))}Z'
        s.path(d,'#e79a1f','#e79a1f',3); s.ellipse(0,-4,65,61,'#ffc93c'); s.path('M65 -4A65 61 0 0 1 -30 51C24 50 58 10 44 -48A65 61 0 0 1 65 -4Z','#eba42a'); s.ellipse(-4,24,44,30,'#fff3cf')
        for a,b,r in ((-26,-48,6),(-6,-56,5),(16,-50,6)): s.circle(a,b,r,'#e08f1a')
        for q in (-25,25): s.circle(q,-22,17,'#ffffff'); s.circle(q+1,-16,9,NIGHT); s.circle(q-3,-20,3.2,'#ffffff')
        s.ellipse(0,4,9,7,'#7a1240'); s.ellipse(-42,0,9,6,'#ff9d7a'); s.ellipse(42,0,9,6,'#ff9d7a')
        s.raw('<g transform="translate(0 40)">'); smallbook(.86,'#7f8cff','#5a63dd'); s.raw('</g>')
        for q in (-1,1): s.path(f'M{q*60} 18Q{q*86} 26 {q*74} 46Q{q*60} 52 {q*44} 40Z','#ff9f3a')
turtle(1184,216); reader_kit(1184,216,1); puffer(1428,214); reader_kit(1428,214,1)

# ================================================================== the two ribbons: x runs to the right and towards us
CUT=868
def yc(x): return 392+(x-400)*.165-8*sin(2*pi*(x-985)/430)
def hh(x): return 76+(x-400)*.133
def tilt(x): return math.degrees(math.atan((yc(x+12)-yc(x-12))/24))
def knob(kind,h):
    """outline of a puzzle knob that points down: offsets from the joint line, left to right"""
    if kind=='round':
        r,n,cy=.185*h,.108*h,.205*h; q=math.asin(math.sqrt(1-(n/r)**2)); st,en=pi+q,-q
        return [(-n-.05*h,0),(-n,.02*h)]+[(r*cos(st+(en-st)*i/34),cy+r*sin(st+(en-st)*i/34)) for i in range(35)]+[(n,.02*h),(n+.05*h,0)]
    return [(-.13*h,0),(-.21*h,.33*h),(.21*h,.33*h),(.13*h,0)]
def edge(x0,x1,dy,ks=(),n=12):
    """points along the ribbon from x0 to x1 at height dy (in strip heights), with knobs"""
    out=[]; x=x0
    for xm,kd in list(ks)+[(None,None)]:
        k=[(xm+a,yc(xm+a)+dy*hh(xm)+b) for a,b in knob(kd,hh(xm))] if kd else []; stop=k[0][0] if kd else x1
        m=max(1,round((stop-x)/((x1-x0)/n))); out+=[(q,yc(q)+dy*hh(q)) for q in (x+(stop-x)*i/m for i in range(m+1))]; out+=k; x=k[-1][0] if kd else x
    return out
def slab(pts,face,side,thick,sh=.22,rd=7):
    """a cardboard shape: shadow, side, face"""
    a,b=thick
    if sh: s.path(pl([(x+a*2.6,y+b*2.4) for x,y in pts]),NIGHT,NIGHT,rd,opacity=sh)
    for f in (1,.5): s.path(pl([(x+a*f,y+b*f) for x,y in pts]),side,side,rd)
    s.path(pl(pts),face,face,rd)
def wave(x0,x1,words,dy=-.5,amp=.34,col='#ffffff',seed=0):
    """sound wave like a voice message: bars that stand where a word is spoken and shrink to dots in a pause"""
    r=random.Random(seed); x=x0; d={}
    while x<x1:
        h=hh(x); a=0
        for (p,q,v) in words:
            if p<=x<=q: a=v*(.30+.70*sin(pi*(x-p)/(q-p))**.8)*r.uniform(.45,1)
        y=yc(x)+dy*h; l=amp*h*a; sw=max(4.6,round(h*.054)); d[sw]=d.get(sw,'')+f'M{f1(x)} {f1(y-l-.2)}V{f1(y+l+.2)}'; x+=h*.098
    for sw,q in d.items(): s.path(q,stroke=col,sw=sw)
def word(x,dy,t,k,col=PRINT):
    """a printed word that follows the ribbon"""
    z=k*hh(x); y=yc(x)+dy*hh(x)
    with turn(tilt(x),x,y): s.label(x,y,t,size=z,color=col,weight=800)
def gap(x): return 26*max(0,(CUT-20-x)/(CUT-400))+2
def tab(x,t,dy,face,side,size=38):
    """an index tab on the ribbon's edge"""
    y=yc(x)+dy*hh(x)+(-gap(x)/2 if dy<0 else gap(x)/2); w=text_w(t,size,800)+44; h=54; up=dy<0
    with s.at(x,y,1,tilt(x)):
        d=(f'M{-w/2-8} 6L{-w/2+8} {-h+12}Q{-w/2+12} {-h} {-w/2+26} {-h}H{w/2-26}Q{w/2-12} {-h} {w/2-8} {-h+12}L{w/2+8} 6Z' if up else f'M{-w/2-8} -6L{-w/2+8} {h-12}Q{-w/2+12} {h} {-w/2+26} {h}H{w/2-26}Q{w/2-12} {h} {w/2-8} {h-12}L{w/2+8} -6Z')
        s.raw('<g transform="translate(5 9)">'); s.path(d,side); s.raw('</g>'); s.path(d,face); s.label(0,-h/2+2 if up else h/2+1,t,size=size,color=INK,weight=800)
def uncut():
    """the part that is not cut yet: voice and text come together, word under word"""
    ws=[]; x=486; spots=[]
    for q in ('All','was','calm.'):
        w=text_w(q,.44*hh(x+30),800); spots.append((x+w/2,q)); ws.append((x-2,x+w+2,.85 if q!='calm.' else 1)); x+=w+.17*hh(x)
    tab(523,'Voice',-1,VOICE,VOICED,36); tab(563,'Book',1,PAGE,PAGED,36)
    for sg,face,side,up in ((1,PAGE,PAGED,False),(-1,VOICE,VOICED,True)):
        j=edge(396,CUT,0,((640,'round'),),24)
        if not up: pts=j[1:]+edge(396,CUT,1)[::-1]+[(352,516),(337,506),(341,474),(349,446),(362,423),(380,407)]          # the page flows out of the book
        else: pts=edge(396,CUT,-1)+j[::-1]
        slab([(x,y+sg*gap(x)/2) for x,y in pts],face,side,(4,9))
    with s.at(0,-8): wave(462,CUT-3,ws,seed=1)
    with s.at(0,8):
        for x,q in spots: word(x,.55,q,.44)
def pair(x0,x1,kind,a=0,dy=0,heard=None,book=None,seed=0,at=.5):
    """one cut pair: the voice half (with a note of what was heard) and the book half"""
    xm=x0+(x1-x0)*at; cx=(x0+x1)/2; cy=yc(cx); h=hh(cx); th=(5+(x0-880)*.004,11+(x0-880)*.008)
    s.raw(f'<g transform="translate(0 {dy}) rotate({a} {f1(cx)} {f1(cy)})">')
    j=edge(x0,x1,0,[(xm,kind)],16); slab(j+edge(x0,x1,1)[::-1],PAGE,PAGED,th); slab(edge(x0,x1,-1)+j[::-1],VOICE,VOICED,(2,4),sh=0)
    wave(x0+.10*h,x1-.06*h,[(x0+.24*h,x1-.24*h,1)],dy=-.71,amp=.20,seed=seed)
    if heard:
        z=.34*h; w=text_w(heard,z,800)+.30*h; y=yc(cx)-.26*h
        with turn(tilt(cx),cx,y): s.rect(cx-w/2+3,y-z*.62+4,w,z*1.24,VOICED,r=6); s.rect(cx-w/2,y-z*.62,w,z*1.24,'#ffe98f',r=6); s.label(cx,y,heard,size=z,color=PRINT,weight=800)
    if book: word(cx,.66,book,.38)
    s.raw('</g>')

# ================================================================== the reader: an octopus on a pile of books
def tentacle(pts,w0,w1,under=1,col=PINK,p=.85,sh=True,base=.20,cap=True):
    """a tapering arm along points. under: 1 = suckers on the right-hand side of the direction of travel, -1 = left"""
    S=spline(pts,9); N=len(S); T,B,M,C=[],[],[],[]; L=0
    for i,(x,y) in enumerate(S):
        a,b=S[max(0,i-1)],S[min(N-1,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; q=math.hypot(dx,dy) or 1; nx,ny=-dy/q*under,dx/q*under; t=i/(N-1); w=(w0+(w1-w0)*t**p)/2
        if i: L+=math.hypot(x-S[i-1][0],y-S[i-1][1])
        u=1-.88*min(1,t/base)**.6; T.append((x-nx*w,y-ny*w)); B.append((x+nx*w,y+ny*w)); M.append((x+nx*w*u,y+ny*w*u)); C.append((x,y,nx,ny,w,L,t))
    x,y,nx,ny,w=C[-1][:5]; dx,dy=ny*under,-nx*under; tip=[(x-nx*w*cos(a)+dx*w*sin(a),y-ny*w*cos(a)+dy*w*sin(a)) for a in (pi*k/8 for k in range(1,8))]
    d=pl(T+tip+B[::-1]); dk,lt=darken(col,.24),lighten(col,.34)
    if sh: e=int(N*.12); s.path(pl([(x+5,y+9) for x,y in T[e:]+tip+B[e:][::-1]]),NIGHT,NIGHT,4,opacity=.20)
    s.path(d,col,col,2)
    if cap: s.circle(*S[0],w0/2,col)
    s.path(pl(M+[tip[4]]+B[::-1]),dk); nxt=L*base*.62
    for (x,y,nx,ny,w,l,t) in C:
        if l>=nxt and w>4: r=w*.34*min(1,.55+t*3); s.circle(x+nx*w*.56,y+ny*w*.56,r,'#ffd0e2'); s.circle(x+nx*w*.62,y+ny*w*.62,r*.45,'#f08db4'); nxt=l+w*1.02
    a,b=int(N*.12),int(N*.62); s.path(pl([(q[0]-q[2]*q[4]*.62,q[1]-q[3]*q[4]*.62) for q in C[a:b]],False),stroke=lt,sw=max(3,w0*.09))
def bookspine(x,y,w,h,col,rot=0,band='#ffe9a8',deco=0):
    """a thick book lying down, spine towards us"""
    with s.at(x,y,1,rot):
        s.rect(-w/2+6,-h/2+9,w,h,NIGHT,r=10,opacity=.25); s.rect(-w/2,-h/2,w,h,col,r=11); s.path(f'M{f1(-w/2)} {f1(h*.12)}H{f1(w/2)}V{f1(h/2-11)}a11 11 0 0 1 -11 11H{f1(-w/2+11)}a11 11 0 0 1 -11 -11Z',darken(col,.22))
        for q in (-.36,.36): s.rect(w*q-9,-h/2,18,h,band); s.rect(w*q-9,h*.12,18,h*.38,darken(band,.2))
        s.rect(-w/2+14,-h/2+8,w*.5,6,lighten(col,.4),r=3)
        if deco==1: s.rect(-w*.2,-h*.14,w*.4,h*.28,lighten(col,.55),r=5)
        if deco==2: [s.circle(q*26,0,7,band) for q in (-2,-1,0,1,2)]
def octopus_back():
    bookspine(196,956,420,78,'#7a5cf0',-1,deco=1); bookspine(214,884,372,70,'#16b99a',1.5,'#fff3c4',2); bookspine(190,816,396,70,'#ffb62e',-1.5,'#e8536a',1); bookspine(212,748,340,68,'#2f6fe8',1,'#ffe9a8',2)
    H=[(112,470),(70,400),(44,306),(56,204),(112,122),(200,84),(288,108),(340,184),(348,280),(334,372),(308,440),(322,560),(330,660),(214,704),(92,660),(98,560)]
    d=curve(H); s.raw('<g transform="translate(8 12)" opacity=".2">'); s.path(d,NIGHT); s.raw('</g>'); s.path(d,PINK)
    with within(d):
        s.path(curve([(352,120),(330,200),(326,300),(304,392),(262,452),(214,492),(196,560),(196,760),(380,760),(400,300)]),'#e84c91')
        s.path(curve([(352,150),(342,240),(338,340),(322,412),(296,462),(250,486),(214,520),(210,760),(380,760),(400,300)]),PINKD,opacity=.7)
        for x,y,rx,ry,a in ((112,196,26,17,-52),(158,140,18,12,-34),(86,262,13,18,8),(206,122,12,8,-10),(140,236,10,8,0),(250,132,9,6,20)):
            with s.at(x,y,1,a): s.ellipse(0,0,rx,ry,'#ff8dbb')
        s.path('M74 330C58 250 92 158 176 116',stroke='#ffc0da',sw=11)
def octopus_legs():
    tentacle([(150,664),(96,676),(34,700),(14,768),(52,822),(104,806),(98,768),(70,770)],70,13,-1)
    tentacle([(286,660),(356,676),(420,704),(446,768),(404,812),(362,784),(382,758)],68,13,1)
    tentacle([(222,664),(232,724),(196,790),(214,860),(276,866),(290,824),(258,812)],72,13,-1)
def octopus_face():
    s.path('M150 268Q176 244 206 254M268 246Q296 236 318 254',stroke='#a8286a',sw=10)
    s.path('M168 318L84 300',stroke=GOLD,sw=10)
    for x,y,r in ((208,322,47),(300,316,41)):
        s.circle(x,y,r,'#ffffff'); s.circle(x+13,y+15,r*.52,NIGHT); s.circle(x+6,y+6,r*.18,'#ffffff'); s.circle(x+21,y+24,r*.09,'#ffffff')
        s.path(f'M{x-r} {y-6}A{r} {r} 0 0 1 {x+r} {y-6}Q{x} {y-22} {x-r} {y-6}Z',PINK)
        s.circle(x,y,r,'none',stroke=YEL,sw=10); s.path(f'M{f1(x-r*.92)} {y+6}A{r} {r} 0 0 1 {f1(x-r*.55)} {f1(y-r*.82)}',stroke='#fff3b8',sw=5)
    s.path('M253 310q4 -7 8 0',stroke=YEL,sw=9)
    s.ellipse(166,386,22,14,'#ff8dbb'); s.path('M234 386Q286 404 326 378Q336 430 296 442Q250 444 234 386Z','#7a1240'); s.path('M254 424Q280 408 312 420Q300 440 284 442Q264 440 254 424Z','#ff7f96')
def storybook():
    """the book, open towards the reader: we see its covers"""
    L=[(326,506),(196,476),(186,650),(326,688)]; Q=[(346,506),(478,458),(492,632),(346,688)]
    s.poly([(x+8,y+14) for x,y in L+Q[::-1]],NIGHT,opacity=.22)
    s.poly([(204,470),(330,494),(340,494),(470,452),(476,476),(340,520),(196,494)],'#fff3d6'); s.path('M214 474L332 497M340 497L464 457M210 480L332 503M340 503L468 463',stroke='#d9c9a8',sw=2.5)
    s.poly(L,'#1fb79a',stroke='#1fb79a',sw=8); s.poly(Q,'#14957f',stroke='#14957f',sw=8); s.rect(324,504,24,186,'#0e7a69',r=5)
    s.poly([(312,520),(212,497),(204,636),(312,664)],'none',stroke='#ffe28a',sw=5); s.poly([(360,520),(464,482),(476,617),(360,664)],'none',stroke='#ffd35c',sw=5)
    with s.at(416,560,1.05,-17): s.path('M-40 4C-40 -26 -4 -34 18 -16C28 -8 34 -10 38 -24C42 -14 50 -14 56 -18C54 -2 44 6 34 10C20 30 -36 30 -40 4Z','#eaf8ff'); s.circle(-22,0,4.5,NIGHT); s.path('M-14 -30q-2 -14 -14 -16M-14 -30q2 -14 14 -16',stroke='#eaf8ff',sw=5)
def mic(x,y):
    """an old studio microphone on a cable"""
    s.path(f'M{x+26} -10V{y-96}',stroke='#0d3263',sw=9); s.path(f'M{x+23} -10V{y-96}',stroke='#7fb8ff',sw=2.5)
    with s.at(x,y,1,4):
        s.rect(-44+8,-66+12,88,136,NIGHT,r=44,opacity=.22)
        s.path('M-54 -8V-56Q-54 -96 24 -98Q54 -96 54 -56V-8',stroke=GOLD,sw=11); s.rect(12,-116,32,30,YEL,r=6)
        s.rect(-44,-66,88,136,'#dfe9ff',r=44); s.path('M12 -66A44 44 0 0 1 44 -22V26A44 44 0 0 1 -30 58C10 50 26 0 12 -66Z','#a9b8ea')
        for j in range(5): w=(30,37,38,37,30)[j]; s.rect(-w,-42+j*20,2*w,9,'#1c3a7a',r=4.5)
        s.rect(-48,52,96,14,YEL,r=7); s.path('M-32 -36A34 34 0 0 1 -14 -56',stroke='#ffffff',sw=6)
        for q in (-54,54): s.circle(q,-6,9,YEL)

# ================================================================== the crab that cuts
def claw(x,y,k,a,open_=0):
    """a pincer; drawn pointing down from its wrist"""
    with s.at(x,y,k,a):
        for sg,rot in ((-1,open_),(1,-open_)):
            s.raw(f'<g transform="rotate({rot} 0 40)">'); m=lambda v:f1(sg*v); q=RED if sg<0 else REDD
            s.path(f'M{m(52)} 14C{m(84)} 74 {m(70)} 140 {m(15)} 184C{m(30)} 142 {m(28)} 106 {m(-6)} 66Z',q,q,6)
            s.path(f'M{m(16)} 176C{m(32)} 140 {m(29)} 108 {m(-2)} 74C{m(18)} 82 {m(44)} 112 {m(16)} 176Z','#ffe9d8')
            if sg<0: s.path(f'M{m(60)} 44C{m(74)} 82 {m(66)} 116 {m(46)} 142',stroke=REDL,sw=8)
            s.raw('</g>')
        s.ellipse(0,26,55,46,RED); s.path('M55 26A55 46 0 0 1 -22 68C20 62 44 30 40 -7A55 46 0 0 1 55 26Z',REDD); s.path('M-40 12Q-32 -8 -10 -12',stroke=REDL,sw=8)
def crab(x,y):
    s.ellipse(x+6,y+90,150,14,NIGHT,opacity=.18)
    for sg in (-1,1):                                       # legs hold on to the ribbon's edge
        for i,(a,b,e,f) in enumerate(((92,34,158,40),(74,54,124,74),(48,64,84,92))):
            if sg>0: continue
            q=darken(RED,.10+.06*i); s.path(f'M{x+sg*a} {y+b}L{x+sg*e} {y+f-16}',stroke=q,sw=19-i); s.path(f'M{x+sg*e-8} {y+f-20}L{x+sg*e+8} {y+f-20}L{x+sg*(e+7)} {y+f+34}Z',q,q,5)
    for pts in ([(x-104,y+4),(x-178,y-2),(x-166,y-62)],[(x+100,y-8),(x+206,y-74),(CUT+16,y+14)]):
        s.path(pl(pts,False),stroke=REDD,sw=36); s.path(pl([(a-3,b-5) for a,b in pts],False),stroke=RED,sw=25)
    d=curve([(-132,-4),(-112,-56),(-52,-84),(0,-88),(52,-84),(112,-56),(132,-4),(106,46),(54,72),(0,76),(-54,72),(-106,46)])
    with s.at(x,y):
        s.path(d,RED)
        with within(d):
            s.path(curve([(150,-60),(96,10),(20,40),(-60,44),(-140,24),(-140,100),(150,100)]),REDD,opacity=.75)
            for a,b,r in ((-84,-34,9),(-58,-54,12),(-28,-62,7),(-100,-10,6),(30,-66,8),(56,-56,5)): s.circle(a,b,r,REDL)
            s.path('M-118 -18Q-104 -58 -56 -74',stroke='#ffb0ae',sw=8)
        for sg in (-1,1): s.path(f'M{sg*36} -78L{sg*42} -118',stroke=REDD if sg>0 else RED,sw=17)
        for sg in (-1,1):
            s.circle(sg*44,-134,31,'#ffffff'); s.circle(sg*44+13,-121,14.5,NIGHT); s.circle(sg*44+8,-127,5,'#ffffff')
            s.path(f'M{sg*44-32} -140A32 32 0 0 1 {sg*44+32} -140Q{sg*44} -156 {sg*44-32} -140Z',RED if sg<0 else REDD)
        s.path('M-34 14Q4 44 44 8',stroke='#6e1233',sw=8); s.path('M10 28q14 22 26 -8Z','#ff9aa8'); s.ellipse(-62,6,16,10,'#ff8f95'); s.ellipse(74,0,14,9,'#ff7f8a')
def stopwatch(x,y,r):
    s.rect(x-9,y-r-22,18,18,GOLD,r=4); s.rect(x-16,y-r-30,32,12,YEL,r=5); s.circle(x+4,y+7,r+7,NIGHT,opacity=.25); s.circle(x,y,r+7,YEL); s.path(f'M{f1(x+(r+7)*.7)} {f1(y-(r+7)*.7)}A{r+7} {r+7} 0 0 1 {f1(x-(r+7)*.7)} {f1(y+(r+7)*.7)}A{r*1.5} {r*1.5} 0 0 0 {f1(x+(r+7)*.7)} {f1(y-(r+7)*.7)}Z',GOLD)
    s.circle(x,y,r-2,'#fffaf0'); a=rad(210); s.path(f'M{x} {y}V{f1(y-r+7)}A{f1(r-7)} {f1(r-7)} 0 1 1 {f1(x+(r-7)*sin(a))} {f1(y-(r-7)*cos(a))}Z','#5fe0bd')   # 35 of 60 seconds
    d=''.join(f'M{f1(x+(r-10)*sin(rad(k*30)))} {f1(y-(r-10)*cos(rad(k*30)))}L{f1(x+(r-4)*sin(rad(k*30)))} {f1(y-(r-4)*cos(rad(k*30)))}' for k in range(12)); s.path(d,stroke=NIGHT,sw=3.5)
    s.line(x,y,x+(r-12)*sin(a),y-(r-12)*cos(a),'#d3263f',6); s.circle(x,y,6,NIGHT)

# ================================================================== Chip checks the pair that does not fit
CX,CY,CS=722,746,250
def thumb(x,y,a,k=1.0):
    with s.at(x,y,k,a): s.rect(-10,-33,25,50,'#c9c2e6',r=12.5); s.rect(-13,-36,25,50,'#ffffff',r=12.5)
def headphones(x,y,z):
    with s.at(x,y,z/200):
        s.path('M-108 -14C-122 -158 122 -158 108 -14',stroke='#5b3fc0',sw=17); s.path('M-108 -20C-120 -150 40 -160 78 -92',stroke=VIO,sw=9)
        for q,col in ((-1,VIO),(1,'#6f4bdc')): s.rect(q*113-19,-42,38,76,NIGHT,r=17,opacity=.25); s.rect(q*113-19,-46,38,76,col,r=17); s.rect(q*113-9,-34,8,30,lighten(col,.45),r=4)
def oddpair(x,y):
    """the voice half has an extra bump for the extra s, so it cannot go into the book half"""
    W,H=300,128
    def shape(up,ks):
        w=W/2; j=[]; x=-w
        for xm,kd,h in ks: j+=[(x,0)]+[(xm+a,b) for a,b in knob(kd,h)]; x=j[-1][0]
        j+=[(w,0)]; return ([(-w,-H),(w,-H)]+j[::-1]) if up else (j+[(w,H),(-w,H)])
    with s.at(x+8,y+56,1,4):
        slab(shape(False,((-40,'round',142),)),PAGE,PAGED,(5,11),rd=10); s.label(2,82,'arm',size=80,color=PRINT,weight=800)
    with s.at(x,y,1,-6):
        slab(shape(True,((-40,'round',142),(100,'round',92))),VOICE,VOICED,(5,11),rd=10)
        r=random.Random(5); d=''
        for i in range(25):
            u=-134+i*11.2; a=0 if i<3 or i>21 else sin(pi*(i-2)/20)**.7*r.uniform(.4,1); d+=f'M{f1(u)} {f1(-105-19*a)}V{f1(-104.6+19*a)}'
        s.path(d,stroke='#ffffff',sw=6)
        s.rect(-114+4,-80+5,232,72,VOICED,r=9); s.rect(-114,-80,232,72,'#ffe98f',r=9)
        s.raw(f'<text x="2" y="{f1(-44+68*.345)}" font-family="{DISPLAY}" font-size="68" font-weight="800" text-anchor="middle" fill="{PRINT}">arm<tspan fill="#d3202f">s</tspan></text>')
def badge(x,y,r,ok):
    s.circle(x+4,y+6,r,NIGHT,opacity=.25); s.circle(x,y,r,'#ffffff'); s.circle(x,y,r-5,'#12a873' if ok else '#e0263c'); q=r*.36
    s.path(f'M{f1(x-r*.42)} {f1(y+r*.02)}L{f1(x-r*.12)} {f1(y+r*.34)}L{f1(x+r*.44)} {f1(y-r*.32)}' if ok else f'M{f1(x-q)} {f1(y-q)}L{f1(x+q)} {f1(y+q)}M{f1(x+q)} {f1(y-q)}L{f1(x-q)} {f1(y+q)}',stroke='#ffffff',sw=r*.24)
def mini(x,y,k,a,kind='round'):
    """a small finished pair, for the chest"""
    w,h=48,40; j=[(-w,0)]+[(u,v) for u,v in knob(kind,62)]+[(w,0)]
    with s.at(x,y,k,a):
        s.path(pl(j+[(w,h),(-w,h)]),PAGED,PAGED,7); s.raw('<g transform="translate(-2 -3)">'); s.path(pl(j+[(w,h),(-w,h)]),PAGE,PAGE,6); s.path(pl([(-w,-h),(w,-h)]+j[::-1]),VOICE,VOICE,6)
        s.path(''.join(f'M{-36+i*9} {-20-q}V{-20+q}' for i,q in enumerate((0,4,9,13,7,11,5,3,0))),stroke='#ffffff',sw=4.4); s.path('M-34 29h22M16 29h20M-4 29h10',stroke=PRINT,sw=6); s.raw('</g>')
def chest(x,y):
    """an open chest without a lock, full of pairs that match"""
    s.ellipse(x+6,y+78,170,16,NIGHT,opacity=.25)
    s.path(f'M{x-140} {y-26}L{x-152} {y-104}Q{x-150} {y-150} {x-104} {y-156}H{x+108}Q{x+152} {y-150} {x+152} {y-104}L{x+140} {y-26}Z','#6b3420'); s.path(f'M{x-128} {y-30}L{x-137} {y-98}Q{x-136} {y-134} {x-98} {y-140}H{x+100}Q{x+137} {y-134} {x+137} {y-98}L{x+128} {y-30}Z','#8f4a2a')
    for q in (-72,72): s.path(f'M{x+q-12} {y-140}h24v112h-24Z','#b98118')
    for a in ((-84,-98,.98,-12,'sq'),(4,-108,1.0,3,'round'),(86,-98,.98,14,'round'),(-108,-52,.98,-98,'round'),(-34,-54,1.0,84,'sq'),(40,-52,1.0,-84,'round'),(112,-50,.96,99,'sq')): mini(x+a[0],y+a[1],*a[2:])
    s.path(f'M{x-150} {y-8}H{x+150}L{x+136} {y+78}H{x-136}Z','#c06a35'); s.path(f'M{x-148} {y+2}H{x+149}L{x+136} {y+78}H{x-136}L{x-140} {y+54}H{x+110}Z','#97482a')
    s.path(f'M{x-143} {y+36}H{x+143}',stroke='#8a4024',sw=5); s.rect(x-156,y-18,312,20,YEL,r=7); s.rect(x-156,y-6,312,8,GOLD,r=4)
    for q in (-92,92): s.poly([(x+q-13,y+2),(x+q+13,y+2),(x+q*.94+12,y+78),(x+q*.94-12,y+78)],YEL); s.poly([(x+q+3,y+2),(x+q+13,y+2),(x+q*.94+12,y+78),(x+q*.94+3,y+78)],GOLD); s.circle(x+q*.98,y+20,4,'#8a5a10'); s.circle(x+q*.95,y+62,4,'#8a5a10')
    s.rect(x-22,y-12,44,42,YEL,r=8); s.path(f'M{x+6} {y-12}h8a8 8 0 0 1 8 8v26a8 8 0 0 1 -8 8h-8Z',GOLD); s.circle(x,y+6,7,NIGHT); s.path(f'M{x} {y+6}v12',stroke=NIGHT,sw=6)
def bin_(x,y):
    """the bucket for pairs that do not match"""
    s.ellipse(x+4,y+78,86,12,NIGHT,opacity=.25)
    s.ellipse(x,y-86,86,20,'#123a78'); j=[(-60,0)]+knob('round',80)+[(60,0)]
    with s.at(x-26,y-104,.62,-24): s.path(pl([(-60,-52),(60,-52)]+j[::-1]),VOICED,VOICED,9); s.raw('<g transform="translate(-3 -5)">'); s.path(pl([(-60,-52),(60,-52)]+j[::-1]),VOICE,VOICE,8); s.path(''.join(f'M{-44+i*11} {-26-q}V{-26+q}' for i,q in enumerate((0,6,13,8,16,10,5,0))),stroke='#ffffff',sw=5); s.raw('</g>')
    with s.at(x+34,y-108,.62,20): s.rect(-52,-40,110,90,PAGED,r=8); s.rect(-56,-46,110,90,PAGE,r=8); s.path('M-38 -22h40M-38 0h64M-38 22h52',stroke=PRINT,sw=9)
    s.path(f'M{x-86} {y-86}A86 20 0 0 0 {x+86} {y-86}L{x+68} {y+68}Q{x} {y+88} {x-68} {y+68}Z','#8fb4ff'); s.path(f'M{x+86} {y-86}L{x+68} {y+68}Q{x+30} {y+79} {x-10} {y+79}C{x+30} {y+20} {x+40} {y-40} {x+38} {y-68}Q{x+70} {y-74} {x+86} {y-86}Z','#5f86e0')
    s.path(f'M{x-86} {y-86}A86 20 0 0 0 {x+86} {y-86}',stroke='#cfe0ff',sw=9); s.path(f'M{x-66} {y-48}L{x-56} {y+46}',stroke='#cfe0ff',sw=7)
    with s.at(x,y+2,1,-3): s.rect(-82+3,-28+5,164,56,NIGHT,r=9,opacity=.3); s.rect(-82,-28,164,56,'#fff3f0',r=9); s.rect(-77,-23,154,46,'none',r=6,stroke='#e0263c',sw=4); s.label(0,0,'No match',size=33,color='#b3142c',weight=800)

# ================================================================== sea floor, plants
def grass(x,y,h,col,n=5,seed=0,spread=16):
    r=random.Random(seed); d=''
    for i in range(n):
        a=(i-(n-1)/2)*spread; k=h*r.uniform(.62,1); b=r.uniform(-18,18); d+=f'M{f1(x+a*.45-6)} {y}C{f1(x+a-10)} {f1(y-k*.4)} {f1(x+a+b*1.2)} {f1(y-k*.66)} {f1(x+a*1.3+b)} {f1(y-k)}C{f1(x+a+b*1.2+12)} {f1(y-k*.6)} {f1(x+a+8)} {f1(y-k*.36)} {f1(x+a*.45+7)} {y}Z'
    s.path(d,col)
def tubes(x,y,k,col):
    dk,lt=darken(col,.25),lighten(col,.35)
    for dx,h,w,a in ((-34,96,30,-9),(30,124,34,8),(0,72,28,0)):
        with s.at(x+dx*k,y,k,a): s.path(f'M{-w*.38} 6L{-w/2} {-h}H{w/2}L{w*.38} 6Z',col); s.path(f'M{w*.10} 6V{-h}H{w/2}L{w*.38} 6Z',dk); s.ellipse(0,-h,w/2,7,lt); s.ellipse(0,-h,w*.32,4.2,darken(col,.5)); s.path(f'M{-w*.3} {-h+18}L{-w*.24} -20',stroke=lt,sw=4)
def fan(x,y,k,col,flip=1):
    """a branching coral"""
    r=random.Random(int(x)); segs=[]
    def grow(a,b,ang,L,w):
        e=(a+cos(ang)*L,b+sin(ang)*L); segs.append((a,b,*e,w))
        if w>4.4: grow(*e,ang-r.uniform(.28,.52),L*.80,w*.70); grow(*e,ang+r.uniform(.28,.52),L*.80,w*.70)
    grow(0,0,-pi/2,34,15)
    with s.at(x,y,k,0,flip<0):
        for (a,b,e,f,w) in segs: s.line(a,b,e,f,col,round(w,1))
        s.path('M-34 14Q-40 -6 -20 -8Q-12 -22 2 -16Q20 -20 24 -6Q42 -4 34 14Q0 26 -34 14Z','#2f86c4'); s.path('M34 14Q0 26 -34 14Q-37 6 -34 2Q0 16 36 2Q37 8 34 14Z','#1f66a4')
        for (a,b,e,f,w) in segs:
            if w<6: s.circle(e,f,5.6,lighten(col,.55))
def starfish(x,y,r,col,rot=0):
    pts=[]
    for i in range(10): a=rad(rot-90+36*i); q=r if i%2==0 else r*.46; pts.append((x+q*cos(a),y+q*sin(a)*.86))
    s.path(pl([(a+3,b+6) for a,b in pts]),NIGHT,NIGHT,9,opacity=.22); s.path(pl(pts),col,col,10)
    for i in range(5): a=rad(rot-90+72*i); [s.circle(x+r*q*cos(a),y+r*q*sin(a)*.86,3.4,lighten(col,.5)) for q in (.25,.5,.75)]
def fish(x,y,k,col,flip=False,rot=0):
    with s.at(x,y,k,rot,flip):
        dk=darken(col,.22); s.path('M-30 0L-58 -22Q-50 0 -58 22Z',dk); s.path('M-12 -20Q6 -40 24 -20Z',dk); s.path('M-36 0C-20 -34 26 -32 44 0C26 32 -20 34 -36 0Z',col); s.path('M44 0C26 32 -20 34 -36 0C-10 14 22 14 44 0Z',dk); s.path('M4 -22Q-6 0 4 22',stroke='#ffffff',sw=7); s.circle(24,-6,7,'#ffffff'); s.circle(26,-6,4,NIGHT); s.path('M-24 -8Q-10 -22 2 -22',stroke=lighten(col,.5),sw=4)
def bubbles(pts):
    for x,y,r in pts: s.circle(x,y,r,'#ffffff',opacity=.18); s.circle(x,y,r,'none',stroke='#ffffff',sw=max(2,r*.16),opacity=.75); s.path(f'M{f1(x-r*.55)} {f1(y-r*.1)}A{f1(r*.6)} {f1(r*.6)} 0 0 1 {f1(x-r*.05)} {f1(y-r*.6)}',stroke='#ffffff',sw=max(2,r*.2))

# ================================================================== put it together
for x,w in ((250,90),(520,130),(900,80),(1160,120)): s.poly([(x,-6),(x+w,-6),(x+w+430,820),(x+230,820)],lin([(0,'#ffffff',.22),(1,'#ffffff',0)],0,0,0,820))
fan(1081,150,.60,'#e58ac4'); fan(1326,156,.66,'#ff9a86',-1); fan(592,132,.46,'#c79af0'); fan(1572,150,.5,'#c79af0')
grass(452,830,150,'#1f8fb0',5,2); grass(1262,832,170,'#1f8fb0',6,3); tubes(1234,838,1.0,'#6f63d8'); grass(880,826,120,'#2399b4',5,4); tubes(478,840,.9,'#9a6fe0')
s.path('M-2 838C200 800 420 800 640 822S1180 806 1604 836V1004H-2Z','#e9c47c'); s.path('M-2 880C240 846 520 866 800 872S1300 852 1604 884V1004H-2Z','#f7d996')
s.path('M620 905q50 -14 104 0M850 975q60 -16 120 0M1200 958q40 -12 84 0M1130 846q44 -12 92 0',stroke='#dfb76a',sw=6)
octopus_back(); octopus_face(); uncut()
s.path(pl(edge(1086,1274,-1)+edge(1086,1274,1)[::-1]),'#0a3a78',stroke='#ffffff',sw=6,dash='16 14',opacity=.78)
def bigfish(x,y,k):
    with s.at(x,y,k,8):
        s.path('M-46 -4L-92 -40Q-78 -2 -90 36Z','#e0509a'); s.path('M-20 -34Q8 -76 40 -30Z','#e0509a'); s.path('M-10 34Q4 62 26 34Z','#c23a82')
        d='M-54 0C-34 -52 40 -54 70 -4C40 48 -32 50 -54 0Z'; s.path(d,'#ffd23f')
        with within(d): s.path('M-34 -60Q-14 0 -34 60H-14Q8 0 -14 -60ZM6 -60Q28 0 6 60H24Q48 0 24 -60Z','#ff7ab0'); s.path('M80 6C40 44 -20 40 -60 8V60H80Z','#d79a14',opacity=.45)
        s.circle(40,-10,14,'#ffffff'); s.circle(43,-6,8,NIGHT); s.circle(40,-9,3,'#ffffff'); s.path('M56 14q8 0 10 -6',stroke='#7a1240',sw=4); s.path('M-30 -24Q-6 -42 22 -34',stroke='#fff0b0',sw=5)
bigfish(1176,478,.80)
pair(900,1062,'square',a=1.5,heard='One',book='One',seed=4); pair(1298,1530,'round',a=1.5,heard='rose',book='rose',seed=8); pair(1552,1800,'square',a=-1,seed=9)
mic(413,326)
octopus_legs()
HOLD=lambda: tentacle([(268,640),(330,700),(412,736),(500,704),(526,636),(486,602),(452,614)],58,16,-1)
HOLD(); storybook()
with within('<rect x="424" y="560" width="200" height="220"/>'): HOLD()
tentacle([(128,586),(118,650),(172,676),(212,628),(246,606)],50,19,-1)
tentacle([(132,560),(44,574),(8,500),(16,420),(80,332)],62,15,-1)
crab(748,250); s.circle(876,228,22,RED); claw(CUT+1,254,.84,0,7); claw(582,186,.60,180,3); stopwatch(579,82,39)
s.path(f'M{CUT+6} 430V638',stroke='#0a2a5c',sw=6,dash='13 11')

with s.at(494,903,.93): bin_(0,0)
s.chip(CX,CY,CS,pose='think',mood='worried',color=YEL,shoes='#ff5f9f',arms=False,look=(5,2))
headphones(CX,CY,CS)
PX,PY=1104,786
s.path(f'M{CX+150} {CY+8}C{CX+200} {CY+30} 880 640 {PX-152} {PY-92}',stroke='#0a2a5c',sw=7); s.rect(PX-172,PY-102,26,18,YEL,r=5)
s.arm(CX+.505*CS,CY+.05*CS,CX+.68*CS,CY-.02*CS,936,748,CS,YEL); s.arm(CX+.50*CS,CY+.18*CS,CX+.63*CS,CY+.56*CS,940,892,CS,YEL)
s.circle(940,748,22,'#ffffff'); s.circle(944,892,22,'#ffffff')
oddpair(PX,PY); thumb(970,756,72); thumb(976,890,100)
badge(1270,812,33,False); badge(1050,326,24,True); badge(1512,400,30,True)
chest(1484,914)
starfish(1290,958,29,'#ff6f91',12)
fish(1010,176,.62,'#ffd25e',rot=-6); fish(1068,212,.5,'#5fe0bd',rot=-4)
bubbles([(364,250,9),(352,214,6),(372,190,12),(640,140,8),(628,112,5),(1300,300,7),(1564,250,12),(1572,214,7),(20,190,10),(30,152,6),(846,150,9)])
s.speech(970,84,'Cut at\nthe pause',tail=(-112,96),size=40,maxw=600)
s.save('/home/user/sky-book/art/johns-hopkins-khudanpur-1.svg')
