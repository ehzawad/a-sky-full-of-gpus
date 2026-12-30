import sys, math; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *

# ---------- curve helpers
def P(v): return f1(v)
def cr(pts, closed=True, k=1/6):
    """Smooth path through points. A point (x,y,1) is a sharp corner."""
    n=len(pts); q=[(p[0],p[1],(p[2] if len(p)>2 else 0)) for p in pts]
    g=lambda i:q[i%n] if closed else q[max(0,min(n-1,i))]
    d=f'M{P(q[0][0])} {P(q[0][1])}'
    for i in range(n if closed else n-1):
        a,b,c,e=g(i-1),g(i),g(i+1),g(i+2)
        t1=(0,0) if b[2] else ((c[0]-a[0])*k,(c[1]-a[1])*k)
        t2=(0,0) if c[2] else ((e[0]-b[0])*k,(e[1]-b[1])*k)
        d+=f'C{P(b[0]+t1[0])} {P(b[1]+t1[1])} {P(c[0]-t2[0])} {P(c[1]-t2[1])} {P(c[0])} {P(c[1])}'
    return d+('Z' if closed else '')
def spl(pts, m=10):
    """sample a Catmull-Rom spline through tuples of any length"""
    out=[]; n=len(pts)
    for i in range(n-1):
        a,b,c,e=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(n-1,i+2)]
        for j in range(m):
            t=j/m; out.append(tuple(.5*((2*q)+(-p+r)*t+(2*p-5*q+4*r-s_)*t*t+(-p+3*q-3*r+s_)*t**3) for p,q,r,s_ in zip(a,b,c,e)))
    out.append(tuple(pts[-1])); return out
def limb(pts, m=6, cap=True):
    """variable-width limb: pts = (x,y,halfwidth)"""
    S=spl(pts,m); L=[]; R=[]
    for i,(x,y,w) in enumerate(S):
        x0,y0,_=S[max(0,i-1)]; x1,y1,_=S[min(len(S)-1,i+1)]; dx,dy=x1-x0,y1-y0; l=math.hypot(dx,dy) or 1
        nx,ny=-dy/l,dx/l; L.append((x+nx*w,y+ny*w)); R.append((x-nx*w,y-ny*w))
    d='M'+'L'.join(f'{P(a)} {P(b)}' for a,b in L)
    w=S[-1][2]; d+=(f'A{P(w)} {P(w)} 0 0 0 ' if cap else 'L')+f'{P(R[-1][0])} {P(R[-1][1])}'
    d+='L'+'L'.join(f'{P(a)} {P(b)}' for a,b in reversed(R[:-1])); w=S[0][2]
    d+=(f'A{P(w)} {P(w)} 0 0 0 {P(L[0][0])} {P(L[0][1])}' if cap else '')+'Z'
    return d
def leafy(x0,y0,cx,cy,x1,y1,w,w0=0):
    """a tapered stripe from p0 (half-width w0) through control c to a point at p1; widest (w) a third of the way"""
    pts=[]
    for i in range(9):
        t=i/8; x=(1-t)**2*x0+2*t*(1-t)*cx+t*t*x1; y=(1-t)**2*y0+2*t*(1-t)*cy+t*t*y1
        ww=(w0+(w-w0)*min(1,t/.34)) if t<.34 else w*(1-((t-.34)/.66)**1.7)
        pts.append((x,y,max(.4,ww)))
    return limb(pts,3,cap=False)
# Leaves are drawn once in local units, tip up from (0,0); colour comes from the <use fill>, shading is black/white on top.
def monstera():
    """heart leaf, 200 long, notched edge"""
    W=lambda t:98*math.sin(math.pi*min(1,max(0,t))**.62)**.9
    side=[]; ny=[.20,.36,.52,.68,.82]
    def pt(t,f=1): return (W(t)*f, 34-(234)*t)
    R=[(0,-6,1),(26,24),(62,30)]
    edges=[.16]+ny+[1]
    for i in range(len(edges)-1):
        a,b=edges[i],edges[i+1]
        for q in (.12,.5,.86):
            t=a+(b-a)*q; R.append((*pt(t), 0))
        if i<len(edges)-2:
            t=b; R.append((W(t)*.30, pt(t)[1]+16, 1))
    R.append((0,-206,1))
    L=[(-p[0],p[1],(p[2] if len(p)>2 else 0)) for p in reversed(R[1:-1])]
    d=cr(R+L)
    half=cr(R)
    veins=''.join(f'M0 {P(-10-i*33)}Q{P(26*s_)} {P(-26-i*33)} {P(s_*(58-i*7))} {P(-44-i*31)}' for i in range(5) for s_ in(-1,1))
    return f'<path d="{d}"/><path d="{half}" fill="#00313a" opacity=".22"/><path d="M0 40L0 -196" stroke="#fff" stroke-width="5" opacity=".28" stroke-linecap="round"/><path d="{veins}" fill="none" stroke="#fff" stroke-width="3" opacity=".16" stroke-linecap="round"/>'
def banana(col,col2,n=6):
    """a clump of banana leaves; colours are fixed"""
    A=[(-64,.62,col2),(58,.66,col2),(-36,.86,col),(34,.9,col2),(-8,1.02,col),(14,.8,col)][:n]
    return ''.join(f'<g transform="rotate({a}) scale({k})" fill="{q}">{bent()}</g>' for a,k,q in A)
def bent(L=230,w=46):
    """one banana leaf that bows to the right at the tip"""
    mid=[(0,0),(2,-L*.35),(16,-L*.68),(46,-L*.93)]
    S=spl(mid,8); n=len(S); R=[]; Q=[]
    for i,(x,y) in enumerate(S):
        t=i/(n-1); x0,y0=S[max(0,i-1)]; x1,y1=S[min(n-1,i+1)]; l=math.hypot(x1-x0,y1-y0) or 1; nx,ny=-(y1-y0)/l,(x1-x0)/l; ww=w*math.sin(math.pi*min(1,(t*.93+.07))**.75)**.8 if i<n-1 else 0
        if i in (7,12,17): ww*=.72
        R.append((x+nx*ww,y+ny*ww)); Q.append((x-nx*ww,y-ny*ww))
    full='M'+'L'.join(f'{P(a)} {P(b)}' for a,b in R+Q[::-1])+'Z'; half='M'+'L'.join(f'{P(a)} {P(b)}' for a,b in R+[(p[0],p[1]) for p in S[::-1]])+'Z'
    return f'<path d="{full}"/><path d="{half}" fill="#00313a" opacity=".2"/><path d="M'+'L'.join(f'{P(a)} {P(b)}' for a,b in S)+'" fill="none" stroke="#fff" stroke-width="4.5" opacity=".28" stroke-linecap="round"/>'
def frond(L=260,n=13,drop=70,wl=78):
    """arching palm frond: spine from (0,0) to the right, leaflets hanging on both sides"""
    d=''; sp=lambda t:(L*t, -drop*1.5*math.sin(math.pi*t*.62)+drop*1.25*t*t)
    for i in range(1,n+1):
        t=i/(n+.2); x,y=sp(t); x2,y2=sp(min(1,t+.02)); a=math.atan2(y2-y,x2-x); l=wl*math.sin(math.pi*(t*.86+.12))**.7+14
        for sg,sl in ((1,.62),(-1,.62)):
            b=a+sg*(1.02-.5*t); tx,ty=x+l*math.cos(b),y+l*math.sin(b)+l*.10; nx,ny=-math.sin(b)*7.5,math.cos(b)*7.5; mx,my=(x+tx)/2,(y+ty)/2
            d+=f'M{P(x)} {P(y)}Q{P(mx+nx)} {P(my+ny)} {P(tx)} {P(ty)}Q{P(mx-nx)} {P(my-ny)} {P(x)} {P(y)}Z'
    S=[sp(i/12) for i in range(13)]
    return f'<path d="{d}"/><path d="M'+'L'.join(f'{P(a)} {P(b)}' for a,b in S)+'" fill="none" stroke="#fff" stroke-width="4.5" opacity=".28" stroke-linecap="round"/>'
def tuft(): return '<path d="M-26 0Q-30 -26 -44 -40Q-18 -32 -12 -8Q-14 -40 -20 -62Q2 -44 2 -8Q8 -40 24 -54Q20 -26 14 -6Q26 -26 44 -30Q30 -16 26 0Z"/>'
def hibiscus(a='#ff5577',b='#ff8fb0',c_='#ffd23f'):
    p='M0 0C-34 -14 -38 -56 -14 -66C-6 -70 6 -70 14 -66C38 -56 34 -14 0 0Z'
    return ''.join(f'<path d="{p}" fill="{a if k%2 else mix(a,b,.55)}" transform="rotate({k*72})"/>' for k in range(5))+''.join(f'<path d="M0 -12Q4 -34 0 -50" stroke="{darken(a,.25)}" stroke-width="3.5" fill="none" stroke-linecap="round" transform="rotate({k*72})"/>' for k in range(5))+f'<circle r="15" fill="{darken(a,.32)}"/><path d="M0 0Q14 -10 24 -30" stroke="{c_}" stroke-width="7" fill="none" stroke-linecap="round"/><circle cx="25" cy="-32" r="6" fill="#fff3c4"/><circle cx="17" cy="-32" r="4.5" fill="#fff3c4"/><circle cx="30" cy="-23" r="4.5" fill="#fff3c4"/>'
KEY='carnegie-mellon-zhu-2'
s=Scene(KEY,'teal-pink',title='A picture rides a water slide past the same plan again and again',desc='A water park with a big orange slide that winds through three pools. After every pool stands the same plan of sky, tree and grass, and Chip repaints the picture to match it, until it is a finished photo. On an old gray slide behind, the plan stands only at the top, and that picture fades to gray.')
c=s.c; INK='#10363f'; R=random.Random(11)
D=lambda i,g:s.defs.append(f'<g id="z2{i}">{g}</g>')
for i,g in (('mo',monstera()),('fr',frond()),('hi',hibiscus()),('hp',hibiscus('#ff8fb0','#ffc6d9')),('ha',hibiscus('#ffb71f','#ffe08a','#ff5577')),('tu',tuft())): D(i,g)
def use(i,x,y,k=1,r=0,f=None,flip=False): s.raw(f'<use href="#z2{i}" transform="translate({P(x)} {P(y)}) rotate({P(r)}) scale({"-" if flip else ""}{k} {k})"'+(f' fill="{f}"' if f else '')+'/>')
# ================================================================ the plan and the picture, both in a 400 x 300 box
SKY,TREE,GRASS='#4aa3ff','#0b6b4f','#a9e34b'
CROWN=[(62,122),(70,84),(98,56),(134,34),(176,34),(212,54),(238,86),(244,124),(226,156),(192,172),(150,176),(108,172),(76,154)]
TRUNK='M134 150C140 190 136 222 118 246H196C178 222 174 190 182 150Z'
HOR='M0 206C80 192 150 214 230 204C300 196 350 202 400 192V300H0Z'
CP=spl(CROWN+[CROWN[0]],6)
def inside(x,y,Q=CP):
    r=False; j=len(Q)-1
    for i in range(len(Q)):
        (xi,yi),(xj,yj)=Q[i],Q[j]
        if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi: r=not r
        j=i
    return r
def what(x,y):
    if inside(x,y) or (134<x<182 and 150<y<240): return 'tree'
    return 'grass' if y>204-6*math.sin(x/60) else 'sky'
def flat(mixto=None,t=0):
    f=lambda q:mix(q,mixto,t) if mixto else q
    s.rect(0,0,400,300,f(SKY)); s.path(HOR,f(GRASS)); s.path(TRUNK,f(TREE)); s.path(cr(CROWN),f(TREE))
def mosaic(n,m,wash=0,gray='#d5d2e4',seed=1,x0=0,x1=400,jit=.10):
    q=random.Random(seed); u,v=400/n,300/m; g={}
    for j in range(m):
        for i in range(n):
            X,Y=(i+.5)*u,(j+.5)*v; k=what(X,Y)
            base={'sky':mix('#3f97f7','#bfe4ff',Y/230),'tree':mix('#1c8a5c','#075040',min(1,max(0,(Y-30)/170))),'grass':mix('#a9e34b','#5fb53a',(Y-190)/110)}[k]
            col=lighten(base,q.uniform(0,jit*2.2)) if q.random()<.5 else darken(base,q.uniform(0,jit*2)); col=mix(col,gray,wash)
            if x0<=X<=x1: g.setdefault(col,[]).append(f'M{P(i*u)} {P(j*v)}h{P(u+.7)}v{P(v+.7)}h{P(-u-.7)}Z')
    for col,d in g.items(): s.path(''.join(d),col)
def speckle(n=16,m=12):
    q=random.Random(3); g={}
    for j in range(m):
        for i in range(n): g.setdefault(q.choice(['#f4f1fb','#c9c5da','#9b97b4','#6d6990','#e2deee','#8480a4','#b4afca']),[]).append(f'M{P(i*400/n)} {P(j*300/m)}h{P(400/n+.7)}v{P(300/m+.7)}h{P(-400/n-.7)}Z')
    for col,d in g.items(): s.path(''.join(d),col)
def puff(x,y,w,col='#fff1f5',sh='#ffc4d6'):
    u=w/10; d=f'M{P(x-5*u)} {P(y)}a{P(1.5*u)} {P(1.5*u)} 0 0 1 {P(.5*u)} {P(-2.6*u)}a{P(2.2*u)} {P(2.2*u)} 0 0 1 {P(3.4*u)} {P(-1.5*u)}a{P(2.5*u)} {P(2.5*u)} 0 0 1 {P(4.2*u)} {P(1.1*u)}a{P(1.6*u)} {P(1.6*u)} 0 0 1 {P(1.9*u)} {P(3*u)}Z'
    s.path(d,col); cp=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); s.path(f'M{P(x-7*u)} {P(y-1.1*u)}Q{P(x-4.2*u)} {P(y-.5*u)} {P(x-3*u)} {P(y-1.2*u)}Q{P(x-1*u)} {P(y-.1*u)} {P(x+1.1*u)} {P(y-1.3*u)}Q{P(x+3.1*u)} {P(y-.6*u)} {P(x+4.4*u)} {P(y-1.9*u)}Q{P(x+5.6*u)} {P(y-1.6*u)} {P(x+8*u)} {P(y-2.6*u)}V{P(y+u)}H{P(x-7*u)}Z',sh); s.raw('</g>')
def scallop(x,y,r,n=9,seed=0,sq=.92):
    """a leafy blob with a bumpy edge"""
    q=random.Random(seed); A=[2*math.pi*(i+q.uniform(-.16,.16))/n for i in range(n)]; A.append(A[0]+2*math.pi); d=''
    pt=lambda a_,m:(x+r*m*math.cos(a_),y+r*m*sq*math.sin(a_))
    for i in range(n):
        p0,p1=pt(A[i],.86),pt(A[i+1],.86); am=(A[i]+A[i+1])/2; c0,c1=pt(A[i]+.10,1.22),pt(A[i+1]-.10,1.22)
        d+=(f'M{P(p0[0])} {P(p0[1])}' if i==0 else '')+f'C{P(c0[0])} {P(c0[1])} {P(c1[0])} {P(c1[1])} {P(p1[0])} {P(p1[1])}'
    return d+'Z'
def leafclumps(seed=5):
    """the crown as a photo sees it: heaps of leaves, lit from the top left"""
    q=random.Random(seed); s.path(cr(CROWN),'#0b4d3c')
    C=[(150,58,30),(108,72,28),(194,66,28),(84,104,26),(226,102,26),(134,98,32),(182,104,31),(98,138,27),(212,142,27),(150,142,31),(76,130,16),(240,128,14),(122,162,17),(184,164,18),(126,44,18),(178,44,17)]
    for i,(x,y,r) in enumerate(C):
        t=max(0,min(1,(x*.6+y-70)/220)); s.path(scallop(x,y,r*1.10,9,i),mix('#1f7f45','#0d5a42',t))
    for i,(x,y,r) in enumerate(C):
        t=max(0,min(1,(x*.6+y-70)/220)); s.path(scallop(x-r*.16,y-r*.20,r*.80,8,i+40),mix('#4fb14a','#1c7a4a',t))
    for i,(x,y,r) in enumerate(C):
        t=max(0,min(1,(x*.6+y-70)/220)); s.path(scallop(x-r*.30,y-r*.40,r*.46,7,i+80),mix('#a4dd55','#3b9a4c',t))
    g={}
    for _ in range(210):
        x,y=q.uniform(60,246),q.uniform(30,176)
        if inside(x,y):
            t=(x*.6+y-70)/220; col=q.choice(['#d3f07a','#8fd350'] if t<.42 and q.random()<.8 else ['#0b4d3c','#3b9a4c']); a_=q.uniform(-.9,.9); l=q.uniform(3.2,5.2); dx,dy=l*math.cos(a_),l*math.sin(a_)
            g.setdefault(col,[]).append(f'M{P(x-dx)} {P(y-dy)}Q{P(x+dy*.7)} {P(y-dx*.5)} {P(x+dx)} {P(y+dy)}Q{P(x-dy*.7)} {P(y+dx*.5)} {P(x-dx)} {P(y-dy)}Z')
    for col,d in g.items(): s.path(''.join(d),col)
def photo_full():
    s.rect(0,0,400,300,s.grad('#1f6fe0','#56aefb','#d9f3ff'))
    s.circle(338,44,64,'#fff6c9',opacity=.35); s.circle(338,44,42,'#fff6c9',opacity=.55); s.circle(338,44,25,'#fffbe6')
    puff(318,136,128,'#ffffff','#cfe6ff'); puff(30,66,96,'#f4faff','#c3dfff'); puff(382,182,84,'#eaf5ff','#c3dfff'); puff(22,176,74,'#e6f3ff','#c3dfff')
    s.path(HOR,s.grad('#c4ec5a','#7cc93f','#3f9a35')); q=random.Random(8)
    s.path('M96 252C140 232 260 236 330 258C290 280 170 286 110 274C90 268 84 258 96 252Z','#2f7f35',opacity=.55)
    s.path(TRUNK,'#7a4a2c'); s.path('M160 150C162 190 164 222 178 246H196C178 222 174 190 182 150Z','#53301f'); s.path('M146 176C147 200 142 224 132 242M156 170C157 200 156 226 154 244',stroke='#a06a42',sw=3)
    leafclumps()
    for col,n,h in (('#3f9a35',70,13),('#8edb4a',80,12),('#d9f57a',46,9)):
        d=''
        for _ in range(n):
            x=q.uniform(-4,404); y=q.uniform(214,302); k=h*(.5+(y-200)/90); d+=f'M{P(x-1.6)} {P(y)}Q{P(x-1)} {P(y-k*.6)} {P(x+q.uniform(-4,4))} {P(y-k)}Q{P(x+1.6)} {P(y-k*.5)} {P(x+1.8)} {P(y)}Z'
        s.path(d,col)
    for _ in range(26):
        x,y=q.uniform(6,394),q.uniform(222,294); r=1.6+(y-215)/34; s.circle(x,y,r,q.choice(['#ffffff','#ff8fb0','#ffd23f','#ffffff'])); s.circle(x,y,r*.4,'#ffb71f')
def framed(x,y,w,inner,rot=0,frame='#fffaf6',shadow=True):
    """a picture card, x,y = centre of its lower edge"""
    k=w/400; b=max(5,w*.034)
    with s.at(x,y,1,rot):
        if shadow: s.rect(-w/2-b+4,-300*k-b+6,w+2*b,300*k+2*b,NIGHT,r=b*.9,opacity=.22)
        s.rect(-w/2-b,-300*k-b,w+2*b,300*k+2*b,'#d3c7e6',r=b*.9); s.rect(-w/2-b,-300*k-b,w+2*b-b*.32,300*k+2*b-b*.32,frame,r=b*.8)
        cp=s.clip('<rect x="0" y="0" width="400" height="300" rx="5"/>')
        s.raw(f'<g transform="translate({P(-w/2)} {P(-300*k)}) scale({k:.4f})"><g clip-path="{cp}">'); inner(); s.raw('</g></g>')
# ================================================================ slide, pools, rafts
Q=.58
def lane(pts,k=1.0,off=0,dy=0,m=14,a=-1,b=1):
    """band between a and b (fractions of the half-width) of a channel lying on a slanted ground plane"""
    S=spl(pts,m); L=[];Rr=[]
    for i,(x,y,w) in enumerate(S):
        x0,y0,_=S[max(0,i-1)]; x1,y1,_=S[min(len(S)-1,i+1)]; dx,dv=x1-x0,(y1-y0)/Q; l=math.hypot(dx,dv) or 1; nx,ny=-dv/l,dx/l
        z=off*w+dy; L.append((x+nx*w*b*k,y+ny*w*b*k*Q+z)); Rr.append((x+nx*w*a*k,y+ny*w*a*k*Q+z))
    return 'M'+'L'.join(f'{P(p)} {P(q)}' for p,q in L+Rr[::-1])+'Z'
def edge(pts,f,off=0,m=14):
    S=spl(pts,m); o=[]
    for i,(x,y,w) in enumerate(S):
        x0,y0,_=S[max(0,i-1)]; x1,y1,_=S[min(len(S)-1,i+1)]; dx,dv=x1-x0,(y1-y0)/Q; l=math.hypot(dx,dv) or 1; o.append((x-dv/l*w*f,y+dx/l*w*f*Q+off*w))
    return 'M'+'L'.join(f'{P(p)} {P(q)}' for p,q in o)
OR=dict(wall='#dd5a1e',wall2='#b5431c',rim='#ffc451',far='#ff9d2e',near='#f07f22',water='#7ff0e6',deep='#35cfdc')
GY=dict(wall='#7d82a0',wall2='#666b8b',rim='#d3d6e4',far='#b1b5ca',near='#9ba0b9',water='#c5d3dc',deep='#a9bcc9')
def slide(pts,C,wall=True):
    if wall: s.path(lane(pts,off=.62),C['wall2']); s.path(lane(pts,off=.40),C['wall'])
    s.path(lane(pts),C['rim']); s.path(lane(pts,k=.93),C['far']); s.path(lane(pts,k=.93,a=.35,b=1),C['near'])
    s.path(lane(pts,k=.70,off=.09),C['deep']); s.path(lane(pts,k=.60,off=.10),C['water'])
def streaks(pts,col='#ffffff'):
    for f,o,ds in ((-.36,.9,'60 46'),(.05,.8,'34 58'),(.42,.9,'76 40')): s.path(edge(pts,f,.10),stroke=col,sw=max(3,pts[len(pts)//2][2]*.055),dash=ds,opacity=o)
def pool(x,y,rx,C,stripes=True,h=None):
    ry=rx*Q*.84; h=h or rx*.34; b=rx*.12
    s.ellipse(x,y+h+ry*.35,rx*1.25,ry*1.05,'#7c2450',opacity=.18)
    a,bb=rx+b,ry+b*.8
    s.path(f'M{P(x-a)} {P(y)}A{P(a)} {P(bb)} 0 0 0 {P(x+a)} {P(y)}V{P(y+h)}A{P(a)} {P(bb)} 0 0 1 {P(x-a)} {P(y+h)}Z','#fffaf6' if stripes else C['wall'])
    if stripes:
        N=18
        for i in range(0,N,2):
            t0,t1=math.pi*i/N,math.pi*(i+1)/N; p=lambda t,dy:(x-a*math.cos(t),y+bb*math.sin(t)+dy)
            A_,B_,C_,D_=p(t0,0),p(t1,0),p(t1,h),p(t0,h); s.path(f'M{P(A_[0])} {P(A_[1])}Q{P((A_[0]+B_[0])/2)} {P((A_[1]+B_[1])/2+2)} {P(B_[0])} {P(B_[1])}L{P(C_[0])} {P(C_[1])}Q{P((C_[0]+D_[0])/2)} {P((C_[1]+D_[1])/2+2)} {P(D_[0])} {P(D_[1])}Z','#ff5577' if i<N*.62 else '#d9426a')
    s.ellipse(x,y,a,bb,'#ffd9e4' if stripes else C['rim']); s.path(f'M{P(x-a)} {P(y)}A{P(a)} {P(bb)} 0 0 0 {P(x+a)} {P(y)}A{P(a)} {P(bb*1.12)} 0 0 1 {P(x-a)} {P(y)}Z','#ff9dbb' if stripes else C['wall'])
    s.ellipse(x,y+b*.2,rx,ry,'#1396ab' if stripes else '#8295a8'); s.ellipse(x,y+b*.55,rx*.97,ry*.93,C['deep'])
def ring(x,y,w,c1='#ff5577',c2='#fffaf6'):
    """inflatable ring seen from slightly above. Returns the clip for whoever stands in its hole."""
    rx,ry=w/2,w*.175; t=w*.082; ix,iy,cy=rx-t*1.05,ry-t*.80,y-t*.36
    s.ellipse(x,y+t*.75,rx*1.08,ry*1.1,'#0c7f90',opacity=.35)
    s.ellipse(x,y,rx,ry,c1); cp=s.clip(f'<ellipse cx="{P(x)}" cy="{P(y)}" rx="{P(rx)}" ry="{P(ry)}"/>'); s.raw(f'<g clip-path="{cp}">')
    for i in range(8):
        t0=math.pi*(i/4)+.585; q=.40; s.poly([(x,cy)]+[(x+rx*1.5*math.cos(t0+q*j/3),cy+ry*1.9*math.sin(t0+q*j/3)) for j in range(4)],c2)
    s.path(f'M{P(x-rx)} {P(y)}A{P(rx)} {P(ry)} 0 0 0 {P(x+rx)} {P(y)}A{P(rx*1.0)} {P(ry*.70)} 0 0 1 {P(x-rx)} {P(y)}Z',NIGHT,opacity=.17); s.raw('</g>')
    s.ellipse(x,cy,ix,iy,'#0d8393'); s.path(f'M{P(x-ix)} {P(cy)}A{P(ix)} {P(iy)} 0 0 1 {P(x+ix)} {P(cy)}A{P(ix)} {P(iy*.62)} 0 0 0 {P(x-ix)} {P(cy)}Z',darken(c1,.42))
    s.path(f'M{P(x-rx*.90)} {P(y+ry*.10)}A{P(rx*.93)} {P(ry*.80)} 0 0 0 {P(x-rx*.28)} {P(y+ry*.74)}',stroke='#ffffff',sw=max(3,w*.017),opacity=.8)
    return s.clip(f'<path d="M{P(x-900)} {P(y-900)}H{P(x+900)}V{P(cy)}H{P(x+ix)}A{P(ix)} {P(iy)} 0 0 1 {P(x-ix)} {P(cy)}H{P(x-900)}Z"/>')
def planboard(x,y,w,text,post,size=34):
    """the plan on a post. x,y = centre of the board, post = y of its foot"""
    h=w*.75; b=w*.07; s.rect(x-w*.035,y+h*.4,w*.07,post-y-h*.4,'#fffaf6',r=3); s.rect(x+w*.005,y+h*.4,w*.03,post-y-h*.4,'#cfc6e2',r=2)
    s.rect(x-w/2-b+w*.03,y-h/2-b+w*.05,w+2*b,h+2*b,NIGHT,r=b*1.4,opacity=.24); s.rect(x-w/2-b,y-h/2-b,w+2*b,h+2*b,'#4b5cf0',r=b*1.4); s.path(f'M{P(x-w/2-b*.45)} {P(y+h*.2)}V{P(y-h/2-b*.45)}H{P(x+w*.1)}',stroke='#a3adff',sw=max(3,b*.3))
    cp=s.clip('<rect x="0" y="0" width="400" height="300" rx="8"/>'); s.raw(f'<g transform="translate({P(x-w/2)} {P(y-h/2)}) scale({w/400:.4f})"><g clip-path="{cp}">'); flat(); s.raw('</g></g>')
    if not text: return
    tw=text_w(text,size,800)+size*1.1; s.rect(x-tw/2+3,y-h/2-b-size*1.22+5,tw,size*1.5,NIGHT,r=size*.75,opacity=.22); s.rect(x-tw/2,y-h/2-b-size*1.22,tw,size*1.5,'#4b5cf0',r=size*.75); s.label(x,y-h/2-b-size*.47,text,size=size,color='#ffffff',weight=800)
def swirl(x,y,rx,cols,a0=0,turns=1.05,r0=.30,r1=.86,wd=.055):
    """paint coming off into the water: tapered spiral arms"""
    ry=rx*Q*.84
    for i,(col,o) in enumerate(cols):
        pts=[]
        for j in range(15):
            t=j/14; a_=a0+i*2*math.pi/len(cols)+t*turns*2*math.pi*.62; r=r0+(r1-r0)*t; pts.append((x+rx*r*math.cos(a_),y+ry*r*math.sin(a_),max(.6,rx*wd*math.sin(math.pi*min(1,t*.9+.1))**.8)))
        s.path(limb(pts,3,cap=False),col,opacity=o)
def ripples(x,y,rx,n=3):
    ry=rx*Q*.84
    for j in range(n):
        k=.42+.2*j; s.path(f'M{P(x-rx*k)} {P(y+ry*.05)}A{P(rx*k)} {P(ry*k)} 0 0 0 {P(x-rx*k*.2)} {P(y+ry*k*.98+ry*.05)}',stroke='#d8fffb',sw=max(3,rx*.022),opacity=.75); s.path(f'M{P(x+rx*k)} {P(y-ry*.02)}A{P(rx*k)} {P(ry*k)} 0 0 0 {P(x+rx*k*.35)} {P(y-ry*k*.93)}',stroke='#d8fffb',sw=max(3,rx*.022),opacity=.75)
def foam(P_,a0,a1,r,seed=1):
    """foam where a chute pours into pool P_, along its edge from angle a0 to a1 (degrees, clockwise from the right)"""
    q=random.Random(seed); x,y,rx=P_; ry=rx*Q*.84; n=max(5,int(math.radians(abs(a1-a0))*rx/(r*.95))); B=[]
    for i in range(n+1):
        t=i/n; g=math.radians(a0+(a1-a0)*t); z=r*(.55+.55*math.sin(math.pi*t))*q.uniform(.85,1.12); B.append((x+rx*.97*math.cos(g),y+ry*.97*math.sin(g),z,g))
    for X,Y,z,g in B: s.ellipse(X-z*.9*math.cos(g),Y-z*.55*math.sin(g)+z*.25,z*1.25,z*.85,'#b4f1f2')
    for X,Y,z,g in B: s.ellipse(X,Y,z,z*.76,'#ffffff')
    for X,Y,z,g in B[::2]: k=q.uniform(1.9,3.0); s.ellipse(X-z*k*math.cos(g),Y-z*k*.62*math.sin(g),z*.30,z*.22,'#ffffff')
def nowater(*pools):
    """clip: everything except the water of these pools"""
    d='M-50 -50H1650V1050H-50Z'
    for x,y,rx in pools:
        ry=rx*Q*.84; d+=f'M{P(x-rx)} {P(y+rx*.02)}A{P(rx)} {P(ry)} 0 1 0 {P(x+rx)} {P(y+rx*.02)}A{P(rx)} {P(ry)} 0 1 0 {P(x-rx)} {P(y+rx*.02)}Z'
    return s.clip(f'<path d="{d}" clip-rule="evenodd"/>')
def column(x,y0,y1,w=22,col='#fffaf6'):
    s.rect(x-w/2,y0,w,y1-y0,col); s.rect(x+w*.12,y0,w*.38,y1-y0,'#d3c7e6'); s.ellipse(x,y1,w*1.3,w*.42,'#c9457a',opacity=.35); s.rect(x-w*.8,y1-w*.5,w*1.6,w*.62,'#4b5cf0',r=w*.2)
def palmtree(x,y,h,k,lean,c1,c2,trunk='#b0603a',seed=1):
    q=random.Random(seed); X=x+lean; Y=y-h
    s.path(f'M{P(x-13*k)} {y}Q{P(x+lean*.12-4*k)} {P(y-h*.55)} {P(X-8*k)} {P(Y)}H{P(X+8*k)}Q{P(x+lean*.2+20*k)} {P(y-h*.5)} {P(x+17*k)} {y}Z',trunk)
    s.path(f'M{P(X+1*k)} {P(Y)}H{P(X+8*k)}Q{P(x+lean*.2+20*k)} {P(y-h*.5)} {P(x+17*k)} {y}H{P(x+5*k)}Q{P(x+lean*.2+9*k)} {P(y-h*.5)} {P(X+1*k)} {P(Y)}Z',darken(trunk,.22))
    for i in range(1,7): t=i/7.5; xx=x+lean*(t**1.7)*.98+2*k; s.path(f'M{P(xx-11*k*(1.1-t*.4))} {P(y-h*t)}q{P(11*k)} {P(6*k)} {P(22*k*(1.05-t*.35))} 0',stroke=darken(trunk,.3),sw=3.5*k)
    for a_,f in ((205,c2),(-25,c2),(160,c2),(18,c2),(232,c1),(-58,c1),(184,c1),(-4,c1),(-88,c1)):
        aa=a_+q.uniform(-7,7); fl=abs(aa)>90; use('fr',X,Y,k,aa-180 if fl else aa,f,flip=fl)
    for dx,dy in ((-10,8),(6,12),(16,4)): s.circle(X+dx*k,Y+dy*k,9*k,'#8a4429'); s.circle(X+dx*k-2.5*k,Y+dy*k-3*k,3*k,'#c98256')
def duck(x,y,k=1,flip=False):
    with s.at(x,y,k,flip=flip):
        s.ellipse(2,20,52,9,'#0c7f90',opacity=.35); s.path('M-46 -8C-58 -22 -58 -34 -50 -40C-40 -30 -26 -26 -10 -26H22C40 -26 48 -14 46 0C44 14 28 20 2 20C-28 20 -44 10 -46 -8Z','#ffd23f'); s.path('M46 0C44 14 28 20 2 20C-16 20 -30 16 -38 8C-10 14 26 10 44 -12Z','#eda61a'); s.circle(22,-40,25,'#ffd23f'); s.path('M42 -46L66 -40Q60 -30 40 -32Z','#ff7a3d'); s.circle(29,-46,5,'#1d1238'); s.circle(30.6,-47.8,1.8,'#ffffff'); s.path('M-28 -8Q-12 -20 6 -10Q0 6 -16 4Q-26 2 -28 -8Z','#eda61a'); s.path('M8 -56a18 18 0 0 1 8 -5',stroke='#fff3c4',sw=5)
# ================================================================ sky, sea and beach
s.rect(-2,-2,1604,480,s.grad('#078796','#2cbdb4','#8fe3d0','#ffe0dc'))
s.raw('<g transform="rotate(6 120 84)">'); s.rays(120,84,'#ffffff',n=20,r=1800,opacity=.10); s.raw('</g>')
s.circle(120,84,118,'#ffe9a8',opacity=.30); s.circle(120,84,88,'#ffe9a8',opacity=.45); s.circle(120,84,60,'#fff3c4')
for x,y,w in ((318,96,170),(1110,78,150),(300,226,110),(1500,66,120),(1150,196,84)): puff(x,y,w)
s.rect(-2,440,1604,44,s.grad('#19a9b8','#4fd3cf'))
for x,y,w in ((40,452,60),(170,462,40),(1230,450,70),(1330,462,46),(1010,456,50),(1480,452,60)): s.rect(x,y,w,4,'#d8fffb',r=2,opacity=.8)
s.path('M-2 474C200 462 420 484 700 472C1000 460 1300 486 1602 470V1004H-2Z',s.grad('#ffc3d2','#ff9dba','#f57ba3','#e8638f'))
# far beach life: umbrellas and small palms
def umbrella(x,y,k,c1,c2):
    with s.at(x,y,k):
        s.ellipse(20,2,60,8,'#c9457a',opacity=.35); s.rect(-3,-96,6,98,'#fffaf6'); s.path('M-62 -74C-54 -118 -26 -132 0 -132C26 -132 54 -118 62 -74Q48 -84 36 -74Q18 -84 0 -74Q-18 -84 -36 -74Q-48 -84 -62 -74Z',c1); s.path('M-36 -74C-34 -108 -18 -130 0 -132C18 -130 34 -108 36 -74Q18 -84 0 -74Q-18 -84 -36 -74Z',c2); s.path('M0 -132C26 -132 54 -118 62 -74Q48 -84 36 -74C34 -108 18 -130 0 -132Z',darken(c1,.2)); s.circle(0,-134,5,'#ffd23f')
palmtree(1268,492,150,.46,-22,'#0f9d8a','#0b7d78','#a5582f',4); palmtree(1000,486,110,.40,16,'#0f9d8a','#0b7d78','#a5582f',5)
umbrella(1330,512,.62,'#ff5577','#fffaf6'); umbrella(1010,520,.5,'#ffb71f','#fffaf6')
palmtree(66,600,330,1.0,-22,'#17b59c','#0b7d78','#a5582f',2)
def run(pts,C,clip=None,wall=True):
    if clip: s.raw(f'<g clip-path="{clip}">')
    slide(pts,C,wall); streaks(pts,'#ffffff' if C is OR else '#e6ebf2')
    if clip: s.raw('</g>')
# ================================================================ the old way: a thin gray chute, plan only at the top
G0=[(1212,130,24),(1290,170,27),(1352,216,30)]; G1=[(1352,216,30),(1394,268,34),(1430,322,37),(1462,372,40)]; G2=[(1462,372,40),(1500,440,44),(1536,548,48)]
PA,PB=(1352,222,56),(1462,378,66)
for x,y0,y1 in ((1198,170,470),(1292,190,480),(1404,290,500),(1522,470,560)): column(x,y0,y1,14,'#c9cddd')
s.ellipse(1542,556,78,19,'#8fa5b8'); s.ellipse(1542,553,70,15,'#b9cbd6'); s.path('M1492 553q24 9 52 9M1560 546q20 1 34 6',stroke='#e6f0f5',sw=4)
for q_,o_ in ((PA,.8),(PB,.42)): pool(*q_,GY,stripes=False); swirl(*q_,[('#3f97f7',o_),('#0f8a5c',o_),('#a9e34b',o_)],1.4,wd=.05); ripples(*q_,1)
run(G0,GY,nowater(PA)); run(G1,GY,nowater(PA,PB)); run(G2,GY,nowater(PB)); foam(PA,188,250,8,3); foam(PB,205,262,9,4)
def fade(t): return lambda: flat('#c7c3d4',t)
def ride(x,y,w,inner,c1='#ff5577',c2='#fffaf6',rot=0,rk=1.36):
    """a picture standing in an inflatable ring; x,y = the middle of the ring"""
    cp=ring(x,y,w*rk,c1,c2); s.raw(f'<g clip-path="{cp}">'); framed(x,y+w*.045,w,inner,rot); s.raw('</g>')
GR=('#8f94b4','#e3e5ee')
s.rect(1172,150,52,30,'#666b8b',r=4); s.rect(1172,142,52,12,'#d3d6e4',r=4); ride(1238,134,94,fade(0),*GR); planboard(1340,104,62,'',184,32)
ride(1410,306,100,fade(.58),*GR); ride(1512,480,108,fade(.95),*GR)
s.tag(1484,152,'old way',fill='#5d6284',size=38,color='#ffffff')
# ================================================================ the new way: a big orange slide
S1=[(444,103,36),(590,132,43),(730,162,48)]
S2=[(730,162,50),(890,188,57),(1050,236,66),(1118,322,76),(1040,398,83),(880,438,88)]
S3=[(880,438,88),(650,466,94),(400,506,102),(204,580,112),(126,690,122),(226,784,132),(400,830,138)]
S4=[(400,830,138),(690,866,146),(1000,904,152),(1340,940,160),(1700,980,166)]
P1,P2,P3=(730,166,92),(880,442,140),(400,832,214)
for x in (456,528): column(x,120,490,18)
for y in range(196,470,58): s.path(f'M456 {y}L528 {y+42}M528 {y}L456 {y+42}',stroke='#fffaf6',sw=6)
for x,y0,y1,w in ((986,250,560,20),(1140,400,600,24),(640,540,640,22),(330,590,700,22),(34,700,1010,28),(112,820,1010,28)): column(x,y0,y1,w)
PAINT=[('#3f97f7',.85),('#0f8a5c',.85),('#a9e34b',.95)]
pool(*P1,OR); swirl(*P1,[(q_[0],.7) for q_ in PAINT],.8); ripples(*P1,2)
pool(*P2,OR); swirl(*P2,PAINT,2.3); ripples(*P2)
pool(*P3,OR); swirl(*P3,PAINT,.9,r0=.34,r1=.9,wd=.07); ripples(*P3)
# one unbroken side wall for the whole slide, so that no gap shows under the pools, where two stretches meet
WALL=S1[:-1]+S2[:-1]+S3[:-1]+S4
s.raw(f'<g clip-path="{nowater(P1,P2,P3)}">'); s.path(lane(WALL,off=.62),OR['wall2']); s.path(lane(WALL,off=.40),OR['wall']); s.raw('</g>')
run(S1,OR,nowater(P1),False); run(S2,OR,nowater(P1,P2),False); run(S3,OR,nowater(P2,P3),False); run(S4,OR,nowater(P3),False)
foam(P1,182,236,9,5); foam(P2,-42,14,14,6); foam(P3,190,240,20,7)
# the start: a small deck with an awning, the slide comes out of it
s.path('M430 128H506V176L430 170Z','#3a48c4'); s.path('M430 120H510V134H430Z','#7d8bff'); s.rect(436,40,68,86,'#ffd9e4'); s.rect(486,40,18,86,'#ff9dbb'); s.circle(462,86,17,'#fffaf6'); s.circle(462,86,12.5,'#2f3aa8'); s.path('M454 84a9 9 0 0 1 6 -7',stroke='#a3adff',sw=4)
for i in range(5): s.path(f'M{424+i*18} 20H{442+i*18}V50a9 9 0 0 1 -18 0Z','#ff5577' if i%2==0 else '#fffaf6')
s.path('M424 20H514V29H424Z',NIGHT,opacity=.12)
def lounger(x,y,k,c1,flip=False):
    with s.at(x,y,k,flip=flip):
        s.ellipse(6,4,96,11,'#c9457a',opacity=.35); s.path('M-70 0L-62 -30M60 0L54 -30M4 0V-28',stroke='#fffaf6',sw=8); s.path('M-84 -34H48L92 -92L104 -84L58 -20H-84Z',c1); s.path('M48 -34L92 -92L104 -84L58 -20Z',darken(c1,.2)); s.path('M-84 -34H48L92 -92',stroke=lighten(c1,.5),sw=6); s.path('M-50 -27H-30M-14 -27H6M22 -27H40',stroke='#fffaf6',sw=10,cap='butt')
umbrella(1516,748,1.10,'#4b5cf0','#fffaf6'); lounger(1488,772,.84,'#ffb71f')
s.ellipse(1430,836,30,7,'#c9457a',opacity=.35)
with s.at(1424,812,.92):
    s.circle(0,0,26,'#fffaf6'); cb=s.clip('<circle cx="0" cy="0" r="26"/>'); s.raw(f'<g clip-path="{cb}">'); s.path('M0 0L-20 -32H4ZM0 0L34 -10V18ZM0 0L0 32L-28 22Z','#ff5577'); s.path('M0 0L12 -32H34V-12ZM0 0L-26 12V-14Z','#4b5cf0'); s.path('M26 -10A26 26 0 0 1 -20 18A40 40 0 0 0 26 -10Z',NIGHT,opacity=.18); s.raw('</g>')
# --- what rides on it, far to near
ride(566,126,94,speckle)
planboard(846,102,82,'plan',156,32); ride(978,214,128,lambda:mosaic(8,6))
planboard(724,320,116,'plan again',420,34)
# Chip in a doughnut float, between the plan and the picture
def fresh():
    mosaic(20,15,.70); s.raw(f'<g clip-path="{s.clip('<path d="M150 -5L166 22L144 50L164 82L140 114L162 148L142 180L164 212L140 244L160 276L148 305H405V-5Z"/>')}">'); mosaic(20,15,0,jit=.07); s.raw('</g>')
ride(272,518,250,fresh)
CX,CY,CS=538,404,194
def donut(x,y,w,back):
    rx,ry,t=w/2,w*.17,w*.10
    if back: s.ellipse(x,y+t*1.4,rx*1.05,ry*1.1,'#0c7f90',opacity=.35); s.ellipse(x,y,rx,ry,'#d9779c'); return
    d=lambda a_,b_:f'M{P(x-rx*a_)} {P(y)}A{P(rx*a_)} {P(ry*a_)} 0 0 0 {P(x+rx*a_)} {P(y)}C{P(x+rx*a_+t*.5)} {P(y-t*1.4)} {P(x+rx-t*1.8)} {P(y-t*1.6)} {P(x+rx-t*2.1)} {P(y-t*.2)}A{P(rx-t*2.1)} {P(ry-t*.9)} 0 0 1 {P(x-rx+t*2.1)} {P(y-t*.2)}C{P(x-rx+t*1.8)} {P(y-t*1.6)} {P(x-rx*a_-t*.5)} {P(y-t*1.4)} {P(x-rx*a_)} {P(y)}Z'
    s.path(d(1,0),'#e9a45c'); s.path(f'M{P(x-rx)} {P(y+t*.5)}A{P(rx)} {P(ry)} 0 0 0 {P(x+rx)} {P(y+t*.5)}L{P(x+rx)} {P(y)}A{P(rx)} {P(ry)} 0 0 1 {P(x-rx)} {P(y)}Z','#c97f3c')
    s.path(f'M{P(x-rx*.97)} {P(y-t*.4)}Q{P(x-rx*.95)} {P(y+ry*.42)} {P(x-rx*.72)} {P(y+ry*.40)}Q{P(x-rx*.62)} {P(y+ry*.84)} {P(x-rx*.42)} {P(y+ry*.62)}Q{P(x-rx*.24)} {P(y+ry*1.0)} {P(x-rx*.05)} {P(y+ry*.72)}Q{P(x+rx*.16)} {P(y+ry*1.0)} {P(x+rx*.34)} {P(y+ry*.66)}Q{P(x+rx*.54)} {P(y+ry*.86)} {P(x+rx*.68)} {P(y+ry*.44)}Q{P(x+rx*.92)} {P(y+ry*.5)} {P(x+rx*.97)} {P(y-t*.4)}C{P(x+rx*.96)} {P(y-t*1.5)} {P(x+rx-t*1.8)} {P(y-t*1.6)} {P(x+rx-t*2.1)} {P(y-t*.2)}A{P(rx-t*2.1)} {P(ry-t*.9)} 0 0 1 {P(x-rx+t*2.1)} {P(y-t*.2)}C{P(x-rx+t*1.8)} {P(y-t*1.6)} {P(x-rx*.96)} {P(y-t*1.5)} {P(x-rx*.97)} {P(y-t*.4)}Z','#ff8fb0')
    q=random.Random(4)
    for i in range(15):
        a_=math.pi*(.08+.84*i/14); k=q.uniform(.80,.88); X,Y=x+rx*k*math.cos(a_),y+ry*(k-.16)*math.sin(a_)-t*.25
        s.raw(f'<rect x="{P(X-6)}" y="{P(Y-2.4)}" width="12" height="4.8" rx="2.4" fill="{["#ffd23f","#4b5cf0","#fffaf6","#33c3b5"][i%4]}" transform="rotate({q.randint(-60,60)} {P(X)} {P(Y)})"/>')
donut(CX,CY+94,274,True)
s.raw(f'<g clip-path="{s.clip(f"<rect x='{CX-240}' y='{CY-260}' width='480' height='{260+108}'/>")}">'); s.chip(CX,CY,CS,color='#4b5cf0',hat='beret',mood='happy',look=(6,-4),arms=False,shadow=False); s.raw('</g>')
donut(CX,CY+94,274,False)
# brush in one hand, three pots of paint in the other
hx,hy=CX-.72*CS,CY+.10*CS
s.arm(CX-.48*CS,CY+.12*CS,CX-.66*CS,CY+.40*CS,hx,hy,CS,'#4b5cf0')
with s.at(hx,hy,1,-24): s.rect(-96,-7,150,14,'#a5582f',r=7); s.rect(-96,1,150,6,'#7f3f24',r=3); s.rect(-126,-10,34,20,'#cfd8f5',r=4); s.rect(-126,2,34,8,'#9aa8dc',r=3); s.path('M-126 -13C-148 -15 -160 -7 -174 3C-160 13 -146 15 -126 13Z','#a9e34b'); s.path('M-130 6C-146 10 -160 8 -174 3C-160 13 -146 15 -126 13Z','#78b82f')
s.glove(hx,hy,CS)
gx,gy=CX+.70*CS,CY+.30*CS
s.arm(CX+.48*CS,CY+.10*CS,CX+.74*CS,CY+.02*CS,gx,gy,CS,'#4b5cf0')
with s.at(gx+8,gy+12,1,-8):
    s.path('M-58 6C-62 -20 -20 -34 22 -30C62 -26 74 0 52 18C36 30 30 14 14 20C2 25 -4 34 -22 32C-44 30 -56 22 -58 6Z','#c97f3c'); s.path('M-58 0C-62 -24 -20 -38 22 -34C62 -30 74 -4 52 14C36 26 30 10 14 16C2 21 -4 30 -22 28C-44 26 -56 18 -58 0Z','#f2b877')
    for x,y,q_ in ((-34,-4,'#4aa3ff'),(-4,-20,'#0f8a5c'),(32,-18,'#a9e34b')): s.ellipse(x,y,14,9.5,q_); s.ellipse(x-4,y-3,4.5,2.6,'#ffffff',opacity=.7)
s.glove(gx-8,gy+39,CS)
# --- the picture being rinsed in the front pool
def rinsed():
    mosaic(20,15,.62); q=random.Random(21); g={}
    for i in range(34):
        x=6+i*11.8+q.uniform(-4,4); y0=q.uniform(10,215); k=what(x,y0); col={'sky':'#4aa3ff','tree':'#0f8a5c','grass':'#8fd63f'}[k]; w=q.uniform(3.2,7); y1=y0+q.uniform(50,150)
        g.setdefault(col,[]).append(f'M{P(x-w*.35)} {P(y0)}Q{P(x)} {P(y0-w)} {P(x+w*.35)} {P(y0)}L{P(x+w*.6)} {P(y1)}A{P(w)} {P(w*1.2)} 0 1 1 {P(x-w*.6)} {P(y1)}Z')
    for col,d in g.items(): s.path(''.join(d),mix(col,'#d5d2e4',.18))
ride(396,838,264,rinsed,rot=-3)
duck(640,884,.70)
s.tag(300,946,'rinse',fill='#4b5cf0',size=44,color='#ffffff')
# --- the last plan and the finished photo
planboard(712,674,176,'plan again',796,40)
ride(1136,908,462,photo_full,rk=1.34)
for x,y,z in ((1412,590,20),(1396,640,12),(1440,632,11)): e=z*.26; s.path(f'M{x} {y-z}L{P(x+e)} {P(y-e)}L{x+z} {y}L{P(x+e)} {P(y+e)}L{x} {y+z}L{P(x-e)} {P(y+e)}L{x-z} {y}L{P(x-e)} {P(y-e)}Z','#fff6d8')
s.tag(968,566,'photo!',fill='#ffd23f',size=50,color='#1d1238')
duck(1528,934,.9,flip=True)
for x,y,k,r,f in ((-24,1030,1.05,22,'#0b7d78'),(70,1050,.86,-16,'#17b59c')): use('mo',x,y,k,r,f)
use('hi',22,962,.56,-12); use('ha',92,984,.40,20)
s.save('/home/user/sky-book/art/'+KEY+'.svg')
