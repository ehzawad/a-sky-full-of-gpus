import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import numpy as np
# A race on a playroom floor: shapes made of skin and heart-muscle blocks all left from the same start line.
# The one that got farthest stands in front, huge. Chip clicks a red block into it. The living copy crawls in a glass dish.
s=Scene('northwestern-kriegman-1','berry-ice',title='A puzzle body, and its living copy',
  desc='In a violet playroom, block creatures have raced along a pink mat. Most still lie at the start line. The one that got farthest stands huge in front: teal skin blocks on top, red heart muscle blocks with hearts below, on two stubby legs. Chip, a yellow GPU character on a puzzle box, pushes in the last red block. In a glass dish beside it crawls a soft brown living copy of the same shape, glowing red where the muscle is.')
c=s.c; INK=c.ink; R=random.Random(11)
sin,cos,pi,rad=math.sin,math.cos,math.pi,math.radians
TEAL,RED,YEL,PINK,CREAM='#19c9b5','#f0334f',c.b,c.a,'#fff8f0'

# ================================================================== one-point perspective: x across, h up from the floor, d away from us
VX,VY,FL,F=1480,118,720,1400
def Z(d): return 1+d/F
def W(x,h=0,d=0): z=Z(d); return (VX+(x-VX)/z, VY+(FL-h)/z)
def pl(pts): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+'Z'
def quad(p,fill,**k): return s.poly([W(*q) for q in p],fill,**k)
def fade(col,o0,o1,x1=0,y1=0,x2=0,y2=1):
    i=s._id('f'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'

# ================================================================== blocks that lock together like a jigsaw
ARCN=15
def tab(p,q,sg):
    """the edge p to q without q; sg = +1 or -1 bulges to one side, 0 = straight. A knob is kept as one item: ('a', end, sg, points on the way)"""
    if not sg: return [p]
    (x0,y0),(x1,y1)=p,q; dx,dy=x1-x0,y1-y0; nx,ny=-dy*sg,dx*sg
    at=lambda t,n:(x0+dx*t+nx*n,y0+dy*t+ny*n); arc=[at(.5+.112*sin(rad(a)),.125+.112*cos(rad(a))) for a in np.linspace(-145,145,ARCN)]
    return [p,at(.44,0),arc[0],('a',arc[-1],sg,arc[1:]),at(.56,0)]
def flat(o): return [u for it in o for u in (it[3] if it[0]=='a' else [it])]
def front(o,f,r):
    """an outline that faces us, with true round knobs; f maps to the canvas, r = size of a block there"""
    return 'M'+' '.join(map(f1,f(o[0])))+''.join(f'A{f1(.112*r)} {f1(.112*r)} 0 1 {1 if it[2]>0 else 0} '+' '.join(map(f1,f(it[1]))) if it[0]=='a' else 'L'+' '.join(map(f1,f(it))) for it in o[1:])+'Z'
SEAM={('f0','v',1,2):-1,('f0','h',0,3):1,('f0','h',0,2):-1}
def piece(a,b,cells,key):
    """outline of cell (a,b) in a flat layer of cells; neighbours share the same curvy seam"""
    sg=lambda ax,i,j: SEAM.get((key,ax,i,j)) or (1 if random.Random(f'{key}{ax}{i},{j}').random()<.5 else -1)
    bot=sg('h',a,b) if (a,b-1) in cells else 0; top=sg('h',a,b+1) if (a,b+1) in cells else 0
    lef=sg('v',a,b) if (a-1,b) in cells else 0; rig=sg('v',a+1,b) if (a+1,b) in cells else 0
    return tab((a,b),(a+1,b),bot)+tab((a+1,b),(a+1,b+1),rig)+tab((a+1,b+1),(a,b+1),-top)+tab((a,b+1),(a,b),-lef)
HEART='M0 .30C-.46 .02 -.32 -.34 0 -.12C.32 -.34 .46 .02 0 .30Z'
s.defs.append(f'<g id="nk1h"><path d="{HEART}" fill="#a3123a" opacity=".55"/><path d="{HEART}" fill="#ffb9c3" transform="translate(-.035 -.05)"/></g>')
def heart(x,y,b): s.raw(f'<use href="#nk1h" transform="translate({f1(x)} {f1(y)}) scale({f1(b*.62)})"/>')
def tint(col,key): t=random.Random(str(key)).uniform(-.07,.07); return lighten(col,t) if t>0 else darken(col,-t)
def creature(cells,x0,h0,d0,B,fancy=True,ghost=(),light=0):
    """cells: {(i,j,k): colour}, i across, j up, k away. Painted from the back to the front. ghost: places left open, seams included"""
    K=set(cells); G=set(ghost)
    fr={k:{(i,j) for (i,j,q) in K|G if q==k and (i,j,k-1) not in K} for k in {q[2] for q in K}}
    to={j:{(i,k) for (i,q,k) in K if q==j and (i,j+1,k) not in K} for j in {q[1] for q in K}}
    ri={i:{(k,j) for (q,j,k) in K if q==i and (i+1,j,k) not in K} for i in {q[0] for q in K}}
    P=lambda i,j,k: W(x0+i*B,h0+j*B,d0+k*B)
    last=None
    for (i,j,k) in sorted(K,key=lambda q:(-q[2],q[1],q[0])):
        if k!=last:
            for (a,b,e) in G:
                if e==k:
                    for u,v,w,h in ((a+1.125,b+.5,.07,.13),(a+.5,b-.125,.13,.07),(a+.5,b+1.125,.13,.07)):
                        (m,n),r=P(u,v,k),B/Z(d0+k*B); s.circle(m,n,r*.118,'#5f0f2c'); (m,n)=P(u-(.09 if w<.1 else 0),v-(.09 if v>b+1 else -.09 if v<b else 0),k); s.rect(m-r*w/2-1,n-r*h/2-1,r*w+2,r*h+2,'#5f0f2c')
        last=k
        g=light*((4-j)/4*.6+i/5*.5-.42); col=tint(cells[i,j,k],(i,j,k)); col=darken(col,g) if g>0 else lighten(col,-g); sw=round(B*.022/Z(d0+k*B),1)
        if (i,k) in to[j]:
            q=[P(u,j+1,v) for u,v in (flat(piece(i,k,to[j],f't{j}')) if fancy else [(i,k),(i+1,k),(i+1,k+1),(i,k+1)])]
            s.path(pl(q),lighten(col,.46),stroke=lighten(col,.08),sw=sw)
        if (k,j) in ri[i]:
            q=[P(i+1,v,u) for u,v in (flat(piece(k,j,ri[i],f'r{i}')) if fancy else [(k,j),(k+1,j),(k+1,j+1),(k,j+1)])]
            s.path(pl(q),darken(col,.40),stroke=darken(col,.58),sw=sw)
        if (i,j) in fr[k]:
            s.path(front(piece(i,j,fr[k],f'f{k}') if fancy else [(i,j),(i+1,j),(i+1,j+1),(i,j+1)],lambda q:P(q[0],q[1],k),B/Z(d0+k*B)),col,stroke=darken(col,.34),sw=sw)
            (ax,ay),(bx,by)=P(i,j+1,k),P(i+1,j,k); b=bx-ax
            if fancy:
                s.path(f'M{f1(ax+b*.10)} {f1(ay+b*.34)}V{f1(ay+b*.17)}q0 {f1(-b*.07)} {f1(b*.07)} {f1(-b*.07)}H{f1(ax+b*.34)}',stroke=lighten(col,.5),sw=round(b*.045,1))
            if cells[i,j,k]==RED and b>26: heart(ax+b*.5,ay+b*.54,b)
def loose(x,h,d,B,col,o,kn=.17):
    """one free piece: o = outline of its front (unit square plus knobs and holes)"""
    f=lambda p,k: W(x+p[0]*B,h+p[1]*B,d+k*B); up,si=lighten(col,.46),darken(col,.40)
    s.path(pl([f((0,1),0),f((1,1),0),f((1,1),1),f((0,1),1)]),up,stroke=lighten(col,.08),sw=2); s.path(pl([f((1,0),0),f((1,1),0),f((1,1),1),f((1,0),1)]),si,stroke=darken(col,.58),sw=2)
    s.path(pl([f(p,0) for p in ((0,0),(1,0),(1,1),(0,1))]),darken(col,.5))
    e=flat(o)
    for p,q in zip(e,e[1:]+e[:1]):                                    # the knobs have a little thickness
        nx,ny=q[1]-p[1],-(q[0]-p[0])
        if (nx>1e-6 or ny>1e-6) and max(p[0],q[0],p[1],q[1])>1.001: u=max(0,ny/math.hypot(nx,ny)); g=mix(si,up,u); s.path(pl([f(p,0),f(q,0),f(q,kn),f(p,kn)]),g,stroke=g,sw=1)
    s.path(front(o,lambda q:f(q,0),B/Z(d)),col,stroke=darken(col,.34),sw=round(B*.022/Z(d),1))
    (ax,ay),(bx,by)=f((0,1),0),f((1,0),0); b=bx-ax
    s.path(f'M{f1(ax+b*.10)} {f1(ay+b*.34)}V{f1(ay+b*.17)}q0 {f1(-b*.07)} {f1(b*.07)} {f1(-b*.07)}H{f1(ax+b*.34)}',stroke=lighten(col,.5),sw=round(b*.045,1))
    if col==RED: heart(ax+b*.5,ay+b*.54,b)
KNOBS=lambda b=0,r=0,t=0,l=0: tab((0,0),(1,0),-b)+tab((1,0),(1,1),-r)+tab((1,1),(0,1),-t)+tab((0,1),(0,0),-l)      # +1 knob, -1 hole

# ================================================================== soft shapes made of cells
def blur(a,g):
    r=int(3*g)+1; k=np.exp(-np.arange(-r,r+1)**2/(2*g*g)); k/=k.sum(); f=lambda v:np.convolve(v,k,'same')
    return np.apply_along_axis(f,1,np.apply_along_axis(f,0,a))
def contour(f,lv):
    """closed outlines [(x,y),...] of f=lv"""
    nxt={}
    def pt(k):
        t,r,q=k; a=f[r,q]; b=f[r,q+1] if t=='h' else f[r+1,q]; u=(lv-a)/(b-a); return (q+u,r) if t=='h' else (q,r+u)
    I=f>lv
    for r,q in np.argwhere((I[:-1,:-1]!=I[1:,1:])|(I[:-1,1:]!=I[1:,:-1])|(I[:-1,:-1]!=I[:-1,1:])):
        r,q=int(r),int(q); A,B_,D,E=I[r,q],I[r,q+1],I[r+1,q+1],I[r+1,q]
        ed=[(e,a) for a,b,e in ((A,B_,('h',r,q)),(B_,D,('v',r,q+1)),(D,E,('h',r+1,q)),(E,A,('v',r,q))) if a!=b]
        for x in range(len(ed)):
            if ed[x][1]: nxt[ed[x][0]]=ed[x-1][0]
    out=[]
    while nxt:
        k=next(iter(nxt)); loop=[]
        while k in nxt: loop.append(pt(k)); k=nxt.pop(k)
        out.append(loop)
    return out
def smooth(p,step=1):
    """closed Catmull-Rom curve through every step-th point"""
    p=p[::step]; n=len(p); d=f'M{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n):
        a,b,e,g=p[i-1],p[i],p[(i+1)%n],p[(i+2)%n]
        d+=f'C{f1(b[0]+(e[0]-a[0])/6)} {f1(b[1]+(e[1]-a[1])/6)} {f1(e[0]-(g[0]-b[0])/6)} {f1(e[1]-(g[1]-b[1])/6)} {f1(e[0])} {f1(e[1])}'
    return d+'Z'
def hcut(poly,nx,ny,k):
    out=[]
    for (x0,y0),(x1,y1) in zip(poly,poly[1:]+poly[:1]):
        a,b=nx*x0+ny*y0-k,nx*x1+ny*y1-k
        if a<=0: out.append((x0,y0))
        if a*b<0: t=a/(a-b); out.append((x0+(x1-x0)*t,y0+(y1-y0)*t))
    return out
def mosaic(pts,r,gap):
    """the Voronoi cell of every point, with an even gap between cells"""
    out=[]
    for i,(x,y) in enumerate(pts):
        poly=[(x+r*cos(pi*k/4+.4),y+r*sin(pi*k/4+.4)) for k in range(8)]
        for j,(u,v) in enumerate(pts):
            if j!=i and abs(u-x)<2*r and abs(v-y)<2*r and poly: poly=hcut(poly,u-x,v-y,((u*u+v*v)-(x*x+y*y))/2-gap/2*math.hypot(u-x,v-y))
        out.append(poly)
    return out
ROWS={4:'TTTT..',3:'TTTTTT',2:'RRTTRR',1:'RR..RR',0:'RR...R'}          # the design, seen from the front: T skin, R heart muscle
def living(cx,base,b,seed=3,rc=.165):
    """the same outline gone soft and alive: cx = centre, base = floor line, b = size of one old block"""
    G=16; pad=2; n,m=(5+2*pad)*G,(6+2*pad)*G; body=np.zeros((n,m)); mus=np.zeros((n,m))
    for j,r in ROWS.items():
        for i,ch in enumerate(r):
            if ch=='.': continue
            y=(4-j+pad)*G; x=(i+pad)*G; body[y:y+G,x:x+G]=1
            if ch=='R': mus[y:y+G,x:x+G]=1
    S=blur(body,G*.42); H=blur(body,G*.62); M=blur(mus,G*.42)/np.maximum(blur(body,G*.42),1e-3)
    gy,gx=np.gradient(H); mx=max(np.abs(gx).max(),np.abs(gy).max()); gx/=mx; gy/=mx
    toC=lambda x,y:(cx+(x/G-pad-3)*b,base+(y/G-pad-5)*b)
    d=smooth([toC(x,y) for x,y in max(contour(S,.47),key=len)],6)
    s.path(d,'#8a4430',stroke='#7a3526',sw=round(b*.07,1)); cp=s.clip(f'<path d="{d}"/>')
    s.raw(f'<g clip-path="{cp}">'); s.path(''.join(smooth([toC(x,y) for x,y in lp],5) for lp in contour(blur(mus,G*.42),.4) if len(lp)>20),'#8d1a38'); s.raw('</g>')
    RR=random.Random(seed); pts=[]; rr=b*rc
    for t in range(26000):
        x,y=RR.uniform(pad*G-6,m-pad*G+6),RR.uniform(pad*G-6,n-pad*G+6)
        if S[int(y),int(x)]<.3: continue
        X,Y=toC(x,y)
        if all((X-a)**2+(Y-e)**2>(rr*1.55)**2 for a,e,_,_ in pts): pts.append((X,Y,x,y))
    sw=b*.05; s.raw(f'<g clip-path="{cp}" stroke-linejoin="round" stroke-width="{f1(sw)}">')
    for (X,Y,x,y),q in zip(pts,mosaic([(p[0],p[1]) for p in pts],rr*1.7,sw+b*.012)):
        if len(q)<3: continue
        i,j=int(y),int(x); w=max(0,min(1,(float(M[i,j])-.3)/.42)); lig=float(gx[i,j]*.5+gy[i,j]*.8)
        br=RR.choice(['#d79a5e','#cc8b50','#c07c44','#dba56c','#b56f3b','#d2915a']); rd=RR.choice(['#ff4152','#ff5a5f','#f42f49','#ff6a63','#ff4d58'])
        if lig>0: br=mix(br,'#ffe6bd',min(.62,lig*.85)); rd=mix(rd,'#ffc0a6',min(.62,lig*.8))
        else: br=mix(br,'#6b2f22',min(.62,-lig*.9)); rd=mix(rd,'#8f0f3a',min(.7,-lig*.95))
        col=mix(br,rd,w); s.raw('<path d="M'+'L'.join(f'{f1(u)} {f1(v)}' for u,v in q)+f'Z" fill="{col}" stroke="{col}"/>')
    k=0
    for X,Y,x,y in RR.sample(pts,len(pts)):
        if M[int(y),int(x)]<.3 and k<26: s.circle(X,Y,b*.05,'#5a2a1c',opacity=.7); k+=1
    s.raw('</g>'); return d

# ================================================================== the playroom
BACK=3640; yb=W(0,0,BACK)[1]
s.rect(-2,-2,1604,yb+4,s.grad('#4f33dd','#7a59f0','#a98dff'))
def shape(r,n):
    """a random body plan of n blocks, as (cells, how many of them are muscle)"""
    cs=[(0,0)]
    while len(cs)<n:
        i,j=r.choice(cs); a,b=r.choice([(1,0),(-1,0),(0,1),(0,-1)]); q=(i+a,j+b)
        if q not in cs and 0<=q[0]<4 and -2<=q[1]<2: cs.append(q)
    return cs
dA=dB=''
for j in range(4):                                                    # wallpaper: shape after shape after shape
    for i in range(18):
        x,y=i*94+(47 if j%2 else 0)-20,34+j*78; cs=shape(R,R.randint(5,8)); cy=sum(q[1] for q in cs)/len(cs); cx=sum(q[0] for q in cs)/len(cs)
        for a,b in cs:
            q=f'M{f1(x+(a-cx)*14)} {f1(y+(b-cy)*14)}h12v12h-12Z'
            if b<=cy: dA+=q
            else: dB+=q
s.path(dA,'#8d72ff',opacity=.55); s.path(dB,'#4a2cc9',opacity=.5)
s.rect(-2,yb-30,1604,32,'#cbb7ff'); s.rect(-2,yb-30,1604,7,'#e9dfff'); s.rect(-2,yb-3,1604,6,'#3a2389')
s.rect(-2,yb,1604,1004-yb,s.grad('#6a47d6','#4d2db5'))
for x in range(-7000,9000,330): quad([(x-7,0,-400),(x+7,0,-400),(x+7,0,BACK),(x-7,0,BACK)],'#43259f')
# window, upper left
def window(x,y,w,h):
    s.rect(x-20+7,y-20+11,w+40,h+40,NIGHT,r=16,opacity=.22); s.rect(x-20,y-20,w+40,h+40,'#ffffff',r=16); cp=s.clip(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5"/>')
    s.raw(f'<g clip-path="{cp}">'); s.rect(x,y,w,h,s.grad('#ff7fb0','#ffb6a8','#ffe6a3')); s.circle(x+w*.34,y+h*.62,86,'#fff3c4',opacity=.45); s.circle(x+w*.34,y+h*.62,54,'#fff6d8')
    s.cloud(x+w*.78,y+h*.40,150,'#fff0f6',shade=False); s.path(f'M{x} {y+h*.80}Q{x+w*.28} {y+h*.60} {x+w*.55} {y+h*.80}T{x+w} {y+h*.74}V{y+h}H{x}Z','#19a99f'); s.path(f'M{x} {y+h*.92}Q{x+w*.4} {y+h*.78} {x+w} {y+h*.93}V{y+h}H{x}Z','#0f8088'); s.raw('</g>')
    s.rect(x+w/2-7,y,14,h,'#ffffff'); s.rect(x,y+h*.47,w,13,'#ffffff'); s.rect(x-34,y+h+14,w+68,24,'#efe6ff',r=7); s.rect(x-34,y+h+30,w+68,8,'#c3b0f2',r=4)
s.poly([(94,-10),(424,-10),(1030,760),(440,760)],fade('#fff3d6',.30,0)); window(74,-60,330,268)
# bunting
def bunting(x0,y0,x1,y1,sag,n,cols):
    f=lambda t:(x0+(x1-x0)*t,y0+(y1-y0)*t+sag*4*t*(1-t)); s.path('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in (f(i/24) for i in range(25))),stroke='#ffffff',sw=5)
    for i in range(n):
        (a,b),(e,g)=f((i+.14)/n),f((i+.86)/n); mx,my=(a+e)/2,(b+g)/2; q=cols[i%len(cols)]; s.poly([(a,b),(e,g),(mx,my+(e-a)*1.05)],q); s.poly([(mx,my),(e,g),(mx,my+(e-a)*1.05)],darken(q,.16))
bunting(430,-6,1010,-14,52,8,[PINK,YEL,'#ffffff',TEAL]); bunting(1010,-14,1640,6,54,8,[YEL,PINK,TEAL,'#ffffff'])

# ================================================================== the race mat
L=[-1700,-1000,-300,400,1175,1950,2700,3450]; NEAR,FAR=-330,3100
for i,(a,b) in enumerate(zip(L,L[1:])): quad([(a,0,NEAR),(b,0,NEAR),(b,0,FAR),(a,0,FAR)],'#ffb2de' if i%2==0 else '#ffcdee')
quad([(L[0]-46,0,NEAR),(L[0],0,NEAR),(L[0],0,FAR+60),(L[0]-46,0,FAR+60)],PINK); quad([(L[0]-46,0,FAR),(L[-1],0,FAR),(L[-1],0,FAR+60),(L[0]-46,0,FAR+60)],PINK)
for x in L[1:]: quad([(x-10,0,NEAR),(x+10,0,NEAR),(x+10,0,FAR),(x-10,0,FAR)],'#ffffff')
for d in (-190,330,850,1370):                                         # arrows on the mat: this way
    for x0,x1 in zip(L[3:],L[4:]):
        m=(x0+x1)/2; w=170
        if W(m,0,d)[0]<1700: quad([(m-w,0,d+150),(m,0,d),(m+w,0,d+150),(m+w,0,d+240),(m,0,d+90),(m-w,0,d+240)],'#ff93cf' if L.index(x0)%2==0 else '#ffb0df')
SL=2060
for r in range(2):                                                    # the chequered start line
    for k in range(-14,29):
        x=k*122; d=SL+r*122; quad([(x,0,d),(x+122,0,d),(x+122,0,d+122),(x,0,d+122)],INK if (k+r)%2 else '#ffffff')
# shapes that never got going
def plan(rows,depth):
    """rows from top to bottom, one letter per block"""
    n=len(rows); return {(i,n-1-j,k):(TEAL if ch=='T' else RED) for j,r in enumerate(rows) for i,ch in enumerate(r) if ch!='.' for k in range(depth)}
def shadow(x0,x1,d0,d1,op=.2,dx=70): quad([(x0,0,d0),(x1,0,d0),(x1+dx,0,d0+40),(x1+dx,0,d1+40),(x0+dx,0,d1+40),(x0,0,d1)],'#6a1d7a',opacity=op)
def post(x,d,h,w=15): (a,b),(e,g)=W(x,0,d),W(x,h,d); s.ellipse(a+8,b+2,22,5,'#6a1d7a',opacity=.3); s.rect(a-w/2,g,w,b-g,'#ffffff',r=6); s.rect(a+w*.12,g,w*.38,b-g,'#cdbdf5',r=4); s.circle(a,g,12,YEL)
PB=2420; post(890,PB,560); post(1690,PB,560)
(fx0,fy0),(fx1,fy1)=W(890,520,PB),W(1690,380,PB); s.rect(fx0+4,fy0+8,fx1-fx0,fy1-fy0,NIGHT,r=6,opacity=.22); s.rect(fx0,fy0,fx1-fx0,fy1-fy0,PINK,r=6); s.rect(fx0,fy0,fx1-fx0,7,'#ff9dba',r=3)
s.label((fx0+fx1)/2,(fy0+fy1)/2+1,'Start',size=40,color='#ffffff' if contrast('#ffffff',PINK)>4.4 else INK,weight=800)
LOST=[(['RT','RR','RT'],2,-1440,2150),(['TT','RT'],2,1560,2330),(['TTR','.R.','RRR'],2,952,2210),(['T..','RRT'],2,1290,2110)]
for rows,dep,x,d in LOST: shadow(x,x+len(rows[0])*108,d,d+dep*108); creature(plan(rows,dep),x,0,d,108,fancy=False)

for d in range(760,2000,250):                                          # the winner's square footprints, all the way from the start
    for x0,x1 in ((478,694),(1018,1126)): quad([(x0,0,d),(x1,0,d),(x1,0,d+108),(x0,0,d+108)],'#f07cc0',opacity=.75)

# ================================================================== Chip's puzzle box (no picture on it)
bx0,bx1,bd0,bd1,bh=76,378,-40,190,74
quad([(bx0,0,bd0),(bx1,0,bd0),(bx1+80,0,bd0+60),(bx1+80,0,bd1+40),(bx0,0,bd1)],'#6a1d7a',opacity=.24)
quad([(bx0,bh,bd0),(bx1,bh,bd0),(bx1,bh,bd1),(bx0,bh,bd1)],'#b7a0ff'); quad([(bx1,0,bd0),(bx1,0,bd1),(bx1,bh,bd1),(bx1,bh,bd0)],'#2c1870'); quad([(bx0,0,bd0),(bx1,0,bd0),(bx1,bh,bd0),(bx0,bh,bd0)],'#5b3df0')
quad([(bx0+22,bh,bd0+22),(bx1-22,bh,bd0+22),(bx1-22,bh,bd1-22),(bx0+22,bh,bd1-22)],'#fff4fb')
quad([(bx0,bh-9,bd0),(bx1,bh-9,bd0),(bx1,bh,bd0),(bx0,bh,bd0)],'#8f75ff')
(qx0,qy0),(qx1,qy1)=W(bx0,bh,bd0),W(bx1,0,bd0); s.label((qx0+qx1)/2,(qy0+qy1)/2+5,'?   ?   ?',size=54,color=YEL,weight=900)
CX,CY,CS=198,564,240
s.ellipse(CX+14,CY+CS*.825+2,106,13,'#6a1d7a',opacity=.27)                # Chip's shadow on the lid

# ================================================================== the design that got farthest
B=108; X0=478
cells={(i,j,k):(TEAL if ch=='T' else RED) for k in range(5) for j,r in ROWS.items() for i,ch in enumerate(r) if ch!='.'}
del cells[0,2,0]
for i in range(4): cells.pop((i,4,0),None)
X1=X0+6*B
quad([(X0,0,0),(X1,0,0),(X1+92,0,70),(X1+92,0,560),(X0+92,0,610),(X0,0,540)],'#6a1d7a',opacity=.26)
creature(cells,X0,0,0,B,ghost=[(0,2,0)],light=.13)
(px,py)=W(640,540,300); ft=84; s.ellipse(px+5,py+2,20,7,'#0c7f78',opacity=.5); s.rect(px-7,ft-22,14,py-ft+22,'#ffffff',r=6); s.rect(px+1,ft-22,6,py-ft+22,'#cdbdf5',r=3); s.circle(px,ft-26,14,PINK)
fw=text_w('Farthest so far',44)+66; s.path(f'M{f1(px+7)} {ft}C{f1(px+fw*.3)} {ft-26} {f1(px+fw*.62)} {ft+24} {f1(px+fw)} {ft-2}L{f1(px+fw-26)} {ft+48}L{f1(px+fw)} {ft+98}C{f1(px+fw*.62)} {ft+122} {f1(px+fw*.3)} {ft+74} {f1(px+7)} {ft+100}Z',YEL)
s.path(f'M{f1(px+7)} {ft+82}C{f1(px+fw*.3)} {ft+56} {f1(px+fw*.62)} {ft+104} {f1(px+fw-8)} {ft+82}L{f1(px+fw)} {ft+98}C{f1(px+fw*.62)} {ft+122} {f1(px+fw*.3)} {ft+74} {f1(px+7)} {ft+100}Z','#e39a1c')
s.label(px+fw/2-6,ft+46,'Farthest so far',size=44,color=INK,weight=800)
BXL=X0-70; loose(BXL,2*B,0,B,RED,KNOBS(1,1,1,0))
ax,ay=W(BXL,2*B+B*.62,0); bx,by=W(BXL,2*B+B*.2,0)
s.arm(CX+CS*.40,CY+CS*.05,CX+CS*.80,CY-CS*.02,ax+4,ay,CS,YEL); s.arm(CX+CS*.40,CY+CS*.15,CX+CS*.78,CY+CS*.34,bx+4,by,CS,YEL)
s.chip(CX,CY,CS,pose='push',mood='joy',color=YEL,shoes=PINK,look=(5,2),arms=False,shadow=False,hat='cap')
s.glove(ax+4,ay,CS); s.glove(bx+4,by,CS)

# ================================================================== the living copy in its dish
DX,DY,RX,RY,GH=1332,850,242,108,46; DV=DY-864
half=lambda y,rx,ry,up: f'M{f1(DX-rx)} {f1(y)}A{f1(rx)} {f1(ry)} 0 0 {1 if up else 0} {f1(DX+rx)} {f1(y)}'
s.ellipse(DX+18,DY+10,RX+8,RY+8,'#6a1d7a',opacity=.26)
s.path(f'M{DX-RX} {DY-GH}A{RX} {RY} 0 0 1 {DX+RX} {DY-GH}V{DY}A{RX} {RY} 0 0 1 {DX-RX} {DY}Z','#c4f0fd')
s.ellipse(DX,DY-20,RX-6,RY-3,s.grad('#5cc9ec','#a4e9fb')); s.path(half(DY-GH,RX,RY,1),stroke='#ffffff',sw=7)
for (x,y,w) in ((1150,804,44),(1512,788,50),(1500,886,46),(1160,886,30)): s.rect(x-w/2,y+DV,w,6,'#ffffff',r=3,opacity=.8)
for x,w in ((1222,72),(1440,50)): s.ellipse(x+6,DY-6,w,17,'#3f9fce',opacity=.55)
body=living(DX-6,DY-2,50)
for x,w,h in ((1222,68,15),(1222,92,23),(1441,44,12),(1441,66,19)): s.path(f'M{x-w} {DY-14}A{w} {h} 0 0 0 {x+w} {DY-14}',stroke='#ffffff',sw=4,opacity=.9)
for x,sg in ((1152,-1),(1496,1)):
    for k in range(2): s.path(f'M{x+sg*k*17} {746+DV-k*9}q{sg*13} {19+k*9} 0 {38+k*18}',stroke='#ff4d6a',sw=7)
s.path(f'M{DX-RX} {DY-GH}A{RX} {RY} 0 0 0 {DX+RX} {DY-GH}V{DY}A{RX} {RY} 0 0 1 {DX-RX} {DY}Z','#dff8ff',opacity=.78)
s.path(f'M{DX-RX} {DY-GH}V{DY}A{RX} {RY} 0 0 0 {DX+RX} {DY}V{DY-GH}',stroke='#58b4d6',sw=5,cap='butt'); s.path(half(DY-GH,RX,RY,0),stroke='#ffffff',sw=9)
s.path(f'M{DX-206} {DY+32}Q{DX-184} {DY+50} {DX-150} {DY+64}',stroke='#ffffff',sw=8)

# ================================================================== words
def pointer(x,y,size,text,tx,ty,fill='#ffffff'):
    """a tag with a small pointer from its edge to (tx,ty)"""
    a=math.atan2(ty-y,tx-x); nx,ny=-sin(a)*13,cos(a)*13; w=text_w(text,size)+44; h=size*1.62
    s.rect(x-w/2+3,y-h/2+6,w,h,NIGHT,r=h/2,opacity=.25); s.poly([(x+nx,y+ny),(tx,ty),(x-nx,y-ny)],fill); s.tag(x,y,text,fill=fill,size=size,color=INK,shadow=0)
def sample(x,d,b,col,o,text):
    quad([(x,0,d),(x+b,0,d),(x+b+40,0,d+20),(x+b+40,0,d+b),(x,0,d+b)],'#6a1d7a',opacity=.24); loose(x,0,d,b,col,o); (u,v),(m,n)=W(x+b,b*.5,d),W(x+b,0,d); w=text_w(text,40)+44; s.tag(u+42,v+4,text,fill='#ffffff',size=40,color=INK,anchor='start')
sample(560,-222,70,TEAL,KNOBS(0,1,1,0),'Skin'); sample(780,-222,70,RED,KNOBS(0,1,1,0),'Heart muscle')
s.ellipse(190,956,150,13,'#6a1d7a',opacity=.26)
with s.at(180,924,1,-7):                                              # a crayon left on the mat
    s.path('M-140 -26H88V26H-140a10 10 0 0 1 -10 -10V-16a10 10 0 0 1 10 -10Z','#8a63f2'); s.path('M-150 4H88V26H-140a10 10 0 0 1 -10 -10Z','#6a43d6'); s.rect(-112,-26,176,52,'#5b3df0'); s.rect(-112,4,176,22,'#4428c4')
    for x in (-104,48): s.rect(x,-26,8,52,'#24145c')
    s.path('M-86 -2q12 -14 24 0t24 0t24 0t24 0t24 0',stroke='#cdbcff',sw=6); s.path('M88 -26L128 -9V9L88 26Z','#a98dff'); s.path('M88 4L128 1V9L88 26Z','#7f5cf0'); s.path('M128 -9L143 -4q5 4 0 8L128 9Z','#8a63f2'); s.rect(-136,-19,212,6,'#c5b2ff',r=3)
pointer(1398,470,34,'Went nowhere',1398,424)
s.tag(DX,955,'Living copy',fill='#ffffff',size=36,color=INK)
s.save('/home/user/sky-book/art/northwestern-kriegman-1.svg')
