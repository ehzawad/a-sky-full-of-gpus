import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import re
# The tank stands for a photo. A computer teacher in a room with no window knows only written notes: which thing is where.
# From them it writes quiz cards. A tube carries the cards through the wall to Chip, the student, who looks at the real tank.
s=Scene('wisconsin-lee-1','glacier',title='A teacher that never saw the tank writes the quiz cards',
  desc='An aquarium building cut open from the side. On the left, in a warm study full of books and without a window, a computer teacher reads a sheet of notes with only the words fish, turtle and coral on it and writes quiz cards. A glass tube carries the cards through a thick wall. On the right Chip reads a card that asks Who is above the coral, and points at a big sea turtle in a giant blue tank.')
c=s.c; INK=c.ink; cos,sin,pi,rad=math.cos,math.sin,math.pi,math.radians

# ================================================================== helpers
def num(v):
    a='%.1f'%v; a=a[:-2] if a.endswith('.0') else a; a='0' if a=='-0' else a; return a.replace('0.','.',1) if a.startswith(('0.','-0.')) else a
def mini(d):
    """rewrite a path with short relative numbers, to keep the file small"""
    o=''; x=y=X=Y=0.0; first=True
    for cm,ar in re.findall(r'([A-Za-z])([^A-Za-z]*)',d):
        v=[float(q) for q in re.findall(r'-?(?:\d+\.?\d*|\.\d+)',ar)]; low=cm.lower(); rel=cm==low
        if low=='z': o+='z'; x,y=X,Y; continue
        step=dict(m=2,l=2,h=1,v=1,c=6,s=4,q=4,t=2,a=7)[low]; body=[]
        for k in range(0,len(v),step):
            g=v[k:k+step]; fix=g[:5] if low=='a' else []; e=g[5:] if low=='a' else g
            if low=='h': n=[round(e[0]-(0 if rel else x),1)]; x+=n[0]
            elif low=='v': n=[round(e[0]-(0 if rel else y),1)]; y+=n[0]
            else: n=[round(q-(0 if rel else (x,y)[i%2]),1) for i,q in enumerate(e)]; x,y=round(x+n[-2],1),round(y+n[-1],1); n=fix+n
            body+=n
            if low=='m' and k==0: X,Y=x,y
        st=''
        for q in body: w=num(q); st+=w if (not st or w[0]=='-' or (w[0]=='.' and '.' in re.split(r'[ -]',st)[-1])) else ' '+w
        o+=('M' if first else low)+st; first=False
    return o
_path=s.path
s.path=lambda d,*a,**k:_path(mini(d),*a,**k)
def fmt(p): return f'{f1(p[0])} {f1(p[1])}'
def _st(stops): return ''.join(f'<stop offset="{o:.3g}" stop-color="{q}"'+(f' stop-opacity="{a:.3g}"' if a<1 else '')+'/>' for o,q,a in stops)
def lin(stops,x1,y1,x2,y2):
    i=s._id('l'); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}">{_st(stops)}</linearGradient>'); return f'url(#{i})'
def radg(stops,x,y,r):
    i=s._id('r'); s.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}">{_st(stops)}</radialGradient>'); return f'url(#{i})'
@contextlib.contextmanager
def within(shape):
    """draw only inside a shape (path data or an svg element)"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{mini(shape)}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def curve(pts,close=True,k=.36):
    """smooth curve through points; a third value 0 makes that point a sharp corner"""
    n=len(pts); P=[(p[0],p[1]) for p in pts]; S=[len(p)>2 and p[2]==0 for p in pts]
    def tan(i):
        if S[i]: return 0,0
        if not close and i in (0,n-1): a,b=(P[0],P[1]) if i==0 else (P[-2],P[-1])
        else: a,b=P[(i-1)%n],P[(i+1)%n]
        L=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; return (b[0]-a[0])/L,(b[1]-a[1])/L
    T=[tan(i) for i in range(n)]; d=f'M{fmt(P[0])}'
    for i in range(n if close else n-1):
        j=(i+1)%n; L=math.hypot(P[j][0]-P[i][0],P[j][1]-P[i][1])*k; d+=f'C{f1(P[i][0]+T[i][0]*L)} {f1(P[i][1]+T[i][1]*L)} {f1(P[j][0]-T[j][0]*L)} {f1(P[j][1]-T[j][1]*L)} {fmt(P[j])}'
    return d+('Z' if close else '')
def smooth(p):
    """soft closed curve through the middles of a polygon's edges"""
    m=[((a[0]+b[0])/2,(a[1]+b[1])/2) for a,b in zip(p,p[1:]+p[:1])]; return f'M{fmt(m[-1])}'+''.join(f'Q{fmt(a)} {fmt(b)}' for a,b in zip(p,m))+'Z'
def rounded(p,r=.22):
    """polygon with softened corners"""
    o=''; n=len(p)
    for i in range(n):
        a,b,q=p[i-1],p[i],p[(i+1)%n]; p0=(b[0]+(a[0]-b[0])*r,b[1]+(a[1]-b[1])*r); p1=(b[0]+(q[0]-b[0])*r,b[1]+(q[1]-b[1])*r); o+=('M' if i==0 else 'L')+fmt(p0)+f'Q{fmt(b)} {fmt(p1)}'
    return o+'Z'
def voronoi(pts,box,gap,near=1e9):
    """cells round points, each drawn in by gap/2"""
    x0,y0,x1,y1=box; out=[]
    for i,(a,b) in enumerate(pts):
        pol=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        for j,(g,h) in enumerate(pts):
            D=math.hypot(g-a,h-b)
            if i==j or D>near or not pol: continue
            nx,ny=(g-a)/D,(h-b)/D; lim=D/2-gap/2; f=lambda p:(p[0]-a)*nx+(p[1]-b)*ny-lim; new=[]
            for k in range(len(pol)):
                A,C=pol[k],pol[(k+1)%len(pol)]; fa,fc=f(A),f(C)
                if fa<=0: new.append(A)
                if fa*fc<0: u=fa/(fa-fc); new.append((A[0]+(C[0]-A[0])*u,A[1]+(C[1]-A[1])*u))
            pol=new
        if len(pol)>2: out.append((a,b,pol))
    return out
def scatter(box,r,q,tries=2500):
    """random points that keep their distance; r = spacing, a number or f(x,y)"""
    x0,y0,x1,y1=box; P=[]; f=r if callable(r) else (lambda x,y:r)
    for _ in range(tries):
        x,y=q.uniform(x0,x1),q.uniform(y0,y1); d=f(x,y)
        if all(math.hypot(x-a,y-b)>d for a,b in P): P.append((x,y))
    return P

WL,WR,TB,PB=556,650,806,858      # wall from WL to WR, foot of the glass, foot of the plinth

# ================================================================== the giant tank
s.rect(WR-2,-2,956,TB+6,lin([(0,'#b5f0ff',1),(.2,'#5cc6f8',1),(.55,'#2a8ae6',1),(1,'#1a55c2',1)],900,0,1060,TB))
s.circle(860,-80,620,radg([(0,'#ffffff',.95),(.35,'#d6f8ff',.5),(1,'#8be0ff',0)],860,-80,620))
for x,w,dx,h,o in ((690,60,70,640,.34),(800,110,190,760,.36),(960,70,330,740,.30),(1090,130,430,790,.30),(1290,80,420,700,.26),(1430,120,480,760,.24)):
    s.poly([(x,-6),(x+w,-6),(x+w*2+dx,h),(x+dx-w*.3,h)],lin([(0,'#ffffff',o),(1,'#ffffff',0)],0,0,0,h))
# ================================================================== turtle
def turtle(x,y,k=1,rot=0,flip=False):
    """sea turtle seen a little from above; drawn facing right, shell about 340 long. The shell is a real dome, mapped to the page."""
    A,B,H,e=172,132,60,rad(41); LX=.5 if flip else -.5
    hw=lambda u: B*math.sqrt(max(0,1-u*u))*(.93+.15*u)*(1-.30*max(0,-u)**2.4)
    zz=lambda u,v: H*(max(0,(1-u*u)*(1-v*v)))**.62
    P3=lambda u,v:(A*u,v*hw(u),zz(u,v))
    def PR(u,v): X,Y,Z=P3(u,v); return X,Y*sin(e)-Z*cos(e)
    def light(u,v):
        h=.02; a,b=P3(min(.97,u+h),v),P3(max(-.97,u-h),v); g,d=P3(u,min(.97,v+h)),P3(u,max(-.97,v-h)); T1=[p-q for p,q in zip(a,b)]; T2=[p-q for p,q in zip(g,d)]
        N=(T1[1]*T2[2]-T1[2]*T2[1],T1[2]*T2[0]-T1[0]*T2[2],T1[0]*T2[1]-T1[1]*T2[0]); L=math.sqrt(sum(n*n for n in N)) or 1; N=[n/L*(1 if N[2]>0 else -1) for n in N]
        dn,tv=N[1]*sin(e)-N[2]*cos(e),N[1]*cos(e)+N[2]*sin(e); return max(0,min(1,.18+.62*(LX*N[0]-.62*dn+.52*tv)))
    SK,SKD,SKL,PAT='#a4e67e','#55b765','#dcfaae','#1f8f5e'
    def limb(pts,r0,r1,ax,far=0,seed=1):
        """flipper: pale skin with dark patches that get smaller towards the tip"""
        d=curve(pts); xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; box=(min(xs)-12,min(ys)-12,max(xs)+12,max(ys)+12); s.path(d,mix(SK,'#1f6fae',far))
        (ax0,ay0),(ax1,ay1)=ax; L=math.hypot(ax1-ax0,ay1-ay0); sp=lambda X,Y: r0+(r1-r0)*max(0,min(1,((X-ax0)*(ax1-ax0)+(Y-ay0)*(ay1-ay0))/L/L))
        with within(d): s.path(''.join(smooth(pol) for a,b,pol in voronoi(scatter(box,sp,random.Random(seed)),box,5.5,near=r0*3)),mix(PAT,'#1c5fa8',far))
        s.path(d,stroke=mix(SKL,'#5fb4e6',far),sw=5)
    with s.at(x,y,k,rot,flip):
        limb([(120,-60),(84,-72),(44,-104),(-8,-150),(-52,-182),(-58,-196),(-34,-198),(30,-174),(96,-128),(140,-80)],23,12,((108,-72),(-50,-190)),.40,seed=3)
        limb([(-118,-36),(-150,-58),(-196,-84),(-222,-88),(-226,-76),(-206,-50),(-170,-26),(-132,-14)],17,11,((-120,-30),(-220,-84)),.40,seed=5)
        d=curve([(118,-34),(158,-52),(196,-72),(236,-76),(270,-58),(288,-32),(286,-14),(264,4),(226,16),(188,20),(150,22),(120,24)]); s.path(d,SK)
        with within(d):
            s.path('M110 14C160 8 200 12 236 8C262 2 280 -8 300 -20V60H110Z',SKD); s.path('M190 22C216 10 252 8 290 -16V40H190Z','#f6f3b4')
            s.path(''.join(smooth(pol) for a,b,pol in voronoi([(128,-6),(134,-30),(154,-12),(168,-40),(190,-18),(204,-56),(232,-70),(262,-58),(176,8),(150,14),(214,-28),(246,-34),(284,-30),(222,2),(260,-6)],(108,-84,300,30),6) if (a<200 and b<10) or b<-50),PAT)
        s.path('M287 -18C272 0 246 6 222 -2',stroke='#1c6b45',sw=5.5); s.path('M284 -36l-7 -3',stroke='#1c6b45',sw=5)
        s.circle(240,-32,19,'#ffffff'); s.circle(245,-31,13.5,NIGHT); s.circle(240,-37,5,'#ffffff'); s.ellipse(216,-10,9,6,'#ff9fb8',opacity=.8)
        limb([(134,20),(148,48),(144,86),(112,128),(52,162),(-14,182),(-44,182),(-46,168),(-6,142),(30,104),(52,62),(80,30)],27,13,((112,40),(-40,178)),0,seed=8)
        limb([(-104,40),(-122,62),(-160,92),(-198,106),(-212,98),(-206,80),(-178,48),(-146,22)],18,11,((-120,40),(-208,100)),0,seed=9)
        s.path('M-166 6L-206 2L-170 -14Z',SK)
        N=60; out=[PR(-1+2*i/N,1) for i in range(N+1)]+[PR(1-2*i/N,-1) for i in range(N+1)]; e2=lambda f,dy=0: 'M'+'L'.join(f'{f1(a*f)} {f1(b*f+dy)}' for a,b in out)+'Z'
        s.path(e2(1.03,13),'#ffe3a0'); s.path(e2(1.03,8),'#a24d14'); s.path(e2(1.03,0),'#8a3a12'); TONE=['#c25a14','#e07a1c','#f59a2c','#ffb846','#ffd06a']
        E=[(PR(u,0)[0],min(PR(u,-1+m/30)[1] for m in range(31))) for u in (-.995+1.99*n/50 for n in range(51))]; s.path('M'+'L'.join(fmt(p) for p in E+[(120,20),(-120,20)])+'Z','#8a3a12')      # the far edge of the dome
        def plate(pol,g=.91):
            cu,cv=sum(p[0] for p in pol)/len(pol),sum(p[1] for p in pol)/len(pol); pr=[PR(*p) for p in pol]; cx,cy=sum(p[0] for p in pr)/len(pr),sum(p[1] for p in pr)/len(pr)
            sh=lambda f:[(cx+(a-cx)*f,cy+(b-cy)*f) for a,b in pr]; i=min(4,int(light(cu,cv)*5)); s.path(rounded(sh(g),.2),TONE[i]); return sh,i
        U=[.93,.62,.27,-.10,-.46,-.80]; aw,bw=[.16,.17,.18,.17,.15,.10],[.36,.37,.36,.33,.25]; md=[(a+b)/2 for a,b in zip(U,U[1:])]; big=[]; mu=[-.985+1.97*i/13 for i in range(14)]
        for g in (-1,1):
            for a,b in zip(mu,mu[1:]): plate([(a,g*.83),(b,g*.83),(b,g),(a,g)],.86)
            for i in range(4): big.append([(md[i],g*bw[i]),(U[i+1],g*aw[i+1]),(md[i+1],g*bw[i+1]),(md[i+1],g*.80),(md[i],g*.80)])
            big+=[[(U[0],g*aw[0]),(md[0],g*bw[0]),(md[0],g*.80),(.965,g*.80)],[(U[5],g*aw[5]),(md[4],g*bw[4]),(md[4],g*.80),(-.95,g*.80)]]
        for i in range(5): big.append([(U[i],-aw[i]),(U[i],aw[i]),(md[i],bw[i]),(U[i+1],aw[i+1]),(U[i+1],-aw[i+1]),(md[i],-bw[i])])
        for pol in big: sh,i=plate(pol); s.path(rounded(sh(.56),.24),lighten(TONE[i],.24)); s.path(rounded(sh(.24),.3),mix(TONE[i],'#8a3a12',.45))
        s.path('M'+'L'.join(fmt(p) for p in E),stroke='#8a3a12',sw=8)
# ================================================================== reef and fish
def taper(p0,p1,p2,w0,w1,cap=True):
    """a soft limb that gets thinner: quadratic curve p0 p1 p2, width w0 to w1"""
    def nrm(a,b): L=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; return (b[1]-a[1])/L,-(b[0]-a[0])/L
    n0,n1,n2=nrm(p0,p1),nrm(p0,p2),nrm(p1,p2); f=lambda p,n,w:(p[0]+n[0]*w/2,p[1]+n[1]*w/2); wm=(w0+w1)/2
    end=f'A{f1(w1/2)} {f1(w1/2)} 0 0 1 {fmt(f(p2,n2,-w1))}' if cap else f'L{fmt(f(p2,n2,-w1))}'
    return f'M{fmt(f(p0,n0,w0))}Q{fmt(f(p1,n1,wm))} {fmt(f(p2,n2,w1))}{end}Q{fmt(f(p1,n1,-wm))} {fmt(f(p0,n0,-w0))}Z'
def stag(x,y,L,w,a,depth,seed,col,tip,spread=54,far=0):
    """one stem of branching coral; x,y = foot"""
    q=random.Random(seed); G=[]; T=[]
    def go(x,y,a,L,w,dep):
        b=a+q.uniform(-.16,.16); p0,p1,p2=(x,y),(x+L*.5*cos(a),y-L*.5*sin(a)),(x+L*cos(b),y-L*sin(b)); w1=w*.80; G.append((p0,p1,p2,w,w1))
        if dep==0: T.append((p2,w1)); return
        n=3 if (dep==depth or q.random()<.28) else 2
        for i in range(n):
            g=b+(i-(n-1)/2)*rad(spread)*q.uniform(.75,1.15); g+=(pi/2-g)*.24; go(*p2,g,L*q.uniform(.66,.84)*(1.08 if n==3 and i==1 else 1),w1,dep-1)
    go(x,y,rad(a),L,w,depth); cc=lambda k: mix(k,'#7a3fd8',far); dk=cc(mix(col,'#7a1f6e',.42))
    d=''.join(taper(*g) for g in G); s.path(d,dk,stroke=dk,sw=7); s.path(d,cc(col)); sh=lambda p,k:(p[0]+k,p[1]+k*.35)
    s.path(''.join(taper(sh(a_,w_*.23),sh(b_,w_*.23),sh(c_,v*.23),w_*.42,v*.42) for a_,b_,c_,w_,v in G),cc(mix(col,'#7a1f6e',.22)))
    s.path(''.join(taper(sh(a_,-w_*.25),sh(b_,-w_*.25),sh(c_,-v*.25),w_*.15,v*.15) for a_,b_,c_,w_,v in G),cc(lighten(col,.5)))
    dots=''
    for a_,b_,c_,w_,v in G:
        for k in range(2): t_=q.uniform(.15,.9); X=(1-t_)**2*a_[0]+2*t_*(1-t_)*b_[0]+t_*t_*c_[0]; Y=(1-t_)**2*a_[1]+2*t_*(1-t_)*b_[1]+t_*t_*c_[1]; dots+=f'M{f1(X+q.uniform(-.1,.22)*w_)} {f1(Y+q.uniform(-.1,.2)*w_)}h.1'
    s.path(dots,stroke=cc(lighten(col,.42)),sw=round(w*.17,1))
    for p,w_ in T: s.circle(*p,w_*.60,cc(tip)); s.circle(p[0]-w_*.17,p[1]-w_*.2,w_*.17,'#ffffff')
def maze(n,period,seed):
    """a labyrinth pattern, grown from noise as in brain coral, as closed lines in the unit square"""
    import numpy as np
    z=np.random.default_rng(seed).standard_normal((n,n)); f=np.fft.fftfreq(n)*n; r=np.hypot(*np.meshgrid(f,f)); band=np.exp(-((r-n/period)/(n/period*.24))**2)
    for _ in range(26): z=np.tanh(2.6*(lambda v:v/v.std())(np.real(np.fft.ifft2(np.fft.fft2(z)*band))))
    z=np.pad(z[:n-1,:n-1],1,constant_values=-1); E={}; m=z.shape[0]
    for i in range(m-1):
        for j in range(m-1):
            q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]; v=[z[a] for a in q]; X=[]
            for k in range(4):
                a,b=q[k],q[(k+1)%4]; va,vb=v[k],v[(k+1)%4]
                if (va>0)!=(vb>0): u=va/(va-vb); X.append(((min(a,b),max(a,b)),(a[1]+(b[1]-a[1])*u,a[0]+(b[0]-a[0])*u),va>0))
            if len(X)==4 and sum(v)<=0: X=X[1:]+X[:1]
            for g,h in zip(X[::2],X[1::2]): E.setdefault(g[0],[]).append((h[0],g[1],h[1])); E.setdefault(h[0],[]).append((g[0],h[1],g[1]))
    out=[]; seen=set()
    for k0 in list(E):
        if k0 in seen: continue
        k=k0; prev=None; line=[]
        while k not in seen:
            seen.add(k); nx=[t for t in E[k] if t[0]!=prev] or E[k]; line.append(nx[0][1]); prev,k=k,nx[0][0]
        if len(line)>6: out.append([(a/m,b/m) for a,b in line[::3]])
    return out
def ballpt(x,y,rx,ry):
    def f(a,b):
        r=math.hypot(a,b); g=math.atan2(b,a); k=sin(min(r,1)*pi/2); return x+rx*k*cos(g),y+ry*k*sin(g)
    return f
MAZE=maze(120,13,5)
def brain(x,y,rx,ry,col,groove,far=0):
    """brain coral: the labyrinth wrapped round a ball"""
    cc=lambda k: mix(k,'#2f5fd0',far); B=ballpt(x,y,rx,ry); e=f'<ellipse cx="{f1(x)}" cy="{f1(y)}" rx="{f1(rx)}" ry="{f1(ry)}"/>'; s.ellipse(x,y,rx,ry,cc(groove))
    with within(e):
        d=''.join(smooth([B((a-.5)*2.5,(b-.5)*2.5) for a,b in L]) for L in MAZE); s.raw(f'<path d="{mini(d)}" fill="{cc(col)}" fill-rule="evenodd"/>')
        s.path(f'M{f1(x+rx*.45)} {f1(y-ry*1.1)}C{f1(x+rx*.8)} {f1(y-ry*.1)} {f1(x+rx*.2)} {f1(y+ry*.75)} {f1(x-rx*.8)} {f1(y+ry*.75)}V{f1(y+ry*1.2)}H{f1(x+rx*1.2)}V{f1(y-ry*1.1)}Z',NIGHT,opacity=.22)
    s.path(f'M{f1(x-rx*.78)} {f1(y-ry*.36)}A{f1(rx*.88)} {f1(ry*.88)} 0 0 1 {f1(x-rx*.34)} {f1(y-ry*.78)}',stroke='#ffffff',sw=max(5,rx*.06),opacity=.7)
def barrel(x,y,w,h,col,far=0):
    """barrel sponge: a ribbed vase; x,y = middle of the foot"""
    cc=lambda k: mix(k,'#2f5fd0',far); t=y-h; ry=w*.15; W=lambda u: w/2*(.62+.52*sin(pi*(.16+.62*u))) # u: 0 top .. 1 foot
    body='M'+'L'.join(f'{f1(x-W(k/14))} {f1(t+h*k/14)}' for k in range(15))+'L'+'L'.join(f'{f1(x+W(k/14))} {f1(t+h*k/14)}' for k in range(14,-1,-1))+'Z'; s.path(body,cc(col))
    with within(body):
        n=9
        for j in range(n):
            a,b=-1+2*j/n,-1+2*(j+.52)/n; sx=lambda v: sin(v*pi/2); q=mix(col,'#ffffff',.30) if j<2 else (mix(col,'#ffffff',.12) if j<5 else mix(col,NIGHT,.22 if j<7 else .36))
            s.path('M'+'L'.join(f'{f1(x+W(k/10)*sx(a))} {f1(t+h*k/10)}' for k in range(11))+'L'+'L'.join(f'{f1(x+W(k/10)*sx(b))} {f1(t+h*k/10)}' for k in range(10,-1,-1))+'Z',cc(q))
    s.ellipse(x,t,W(0)*1.10,ry*1.12,cc(lighten(col,.5))); s.ellipse(x+1,t+2,W(0)*.86,ry*.80,cc(mix(col,'#2a0f45',.72)))
def shelfcoral(x,y,w,n,col,far=0,seed=1):
    """stacked wavy plates; x,y = foot"""
    cc=lambda k: mix(k,'#2f5fd0',far); q=random.Random(seed); s.path(taper((x,y),(x,y-n*w*.09),(x,y-n*w*.18),w*.34,w*.2),cc(mix(col,'#5a1f5e',.55)))
    for k in range(n):
        W=w*(1-.17*k)*(1 if k%2 else .94); X=x+(-1)**k*w*.05; Y=y-w*.14-k*w*.235; m=60; ph=q.uniform(0,6)
        ed=lambda f,dy: 'M'+'L'.join(f'{f1(X+cos(2*pi*i/m)*W/2*f*(1+.035*sin(9*2*pi*i/m+ph)))} {f1(Y+dy+sin(2*pi*i/m)*W*.13*f*(1+.18*sin(9*2*pi*i/m+ph)))}' for i in range(m))+'Z'
        s.path(ed(1,W*.075),cc(mix(col,'#5a1f5e',.5))); s.path(ed(1,0),cc(lighten(col,.42))); s.path(ed(.90,0),cc(col)); s.path(ed(.55,-W*.012),cc(mix(col,'#5a1f5e',.16))); s.path(ed(.26,-W*.015),cc(mix(col,'#5a1f5e',.34)))
def anemone(x,y,w,col,tip,seed=1,n=30):
    q=random.Random(seed); h=w*.72; s.path(curve([(x-w*.27,y-h*.34,0),(x-w*.23,y-h*.1),(x-w*.32,y+h*.06,0),(x+w*.32,y+h*.06,0),(x+w*.23,y-h*.1),(x+w*.27,y-h*.34,0)]),mix(col,'#3a1a80',.5)); A=[]
    for k in range(n):
        u=(k*.618034%1)*2-1; lay=k/n; b=rad(90-u*(74-20*lay)); L=h*(1.02-.42*lay)*q.uniform(.88,1.08); X0,Y0=x+u*w*.23,y-h*.26; X1,Y1=X0+L*cos(b),Y0-L*sin(b); v=q.choice((-1,1))*w*.10; A.append((lay,(X0,Y0),((X0+X1)/2+v*sin(b),(Y0+Y1)/2+v*cos(b)),(X1,Y1)))
    for lay,a,b,e in A:
        q1=mix(mix(col,'#3a1a80',.34),lighten(col,.14),lay); d=taper(a,b,e,w*.085,w*.058); s.path(d,mix(q1,'#3a1a80',.45),stroke=mix(q1,'#3a1a80',.45),sw=4.5); s.path(d,q1); s.circle(*e,w*.045,mix(col,tip,.45+.55*lay)); s.circle(e[0]-w*.014,e[1]-w*.016,w*.013,'#ffffff')
def kelp(x,y,h,w,col,seed=1,sway=30):
    """a tall wavy leaf plant"""
    q=random.Random(seed); n=int(h/46); pt=lambda u:(x+sway*sin(u*4.2+seed)*u,y-h*u); pts=[pt(k/10) for k in range(11)]; s.path(curve(pts,False),stroke=mix(col,NIGHT,.3),sw=w*.13)
    for k in range(n):
        for g in (-1,1):
            u=(k+.5+(.25 if g>0 else 0))/n; a,b=pt(u); L=w*(1.05-.5*u)*q.uniform(.85,1.1); dx,dy=g*L*.86,-L*.52; q1=col if g<0 else mix(col,NIGHT,.18)
            s.path(f'M{f1(a)} {f1(b)}Q{f1(a+dx*.35-dy*.0)} {f1(b+dy*1.15)} {f1(a+dx)} {f1(b+dy)}Q{f1(a+dx*.72)} {f1(b+dy*.12)} {f1(a)} {f1(b)}Z',q1)
def starfish(x,y,r,col,rot=0):
    P=[(x+(r if k%2==0 else r*.46)*cos(pi*k/5-pi/2+rad(rot)),y+(r if k%2==0 else r*.46)*sin(pi*k/5-pi/2+rad(rot))*.8) for k in range(10)]
    s.path(rounded([(a+r*.05,b+r*.13) for a,b in P],.3),mix(col,'#5a1f5e',.5)); s.path(rounded(P,.3),col); s.path(''.join(f'M{f1(x+cos(a)*r*u)} {f1(y+sin(a)*r*u*.8)}h.1' for a in [2*pi*k/5-pi/2+rad(rot) for k in range(5)] for u in (.2,.42,.62)),stroke=lighten(col,.6),sw=round(r*.12,1))
def fish(x,y,L,kind,cols,flip=False,rot=0):
    """fish that looks right; L = length"""
    a,b,d=cols; dk=lambda q,t=.24: mix(q,'#cf3a18',t*1.35) if int(q[1:3],16)>225 and int(q[5:7],16)<150 else mix(q,'#24439f',t)
    with s.at(x,y,L/200,rot,flip):
        if kind=='tang':       # round, with one long fin above and below
            s.path(curve([(-58,0),(-84,-34,0),(-108,-44),(-98,0),(-108,44),(-84,34,0)]),b); s.path(curve([(-62,-14,0),(-40,-62),(6,-78),(44,-62),(66,-30,0)]),b); s.path(curve([(-62,14,0),(-40,58),(0,72),(34,60),(56,34,0)]),dk(b)); B=curve([(98,4,0),(66,-34),(14,-54),(-38,-42),(-72,0),(-38,44),(14,54),(66,36)]); s.path(B,a)
            with within(B): s.path('M110 6C60 30 -10 34 -90 14V80H110Z',dk(a,.18)); s.path('M-90 -10h34v20h-34z',d); s.path('M30 -70C48 -30 48 30 30 70H42C62 30 62 -30 42 -70Z',d)
            s.path(curve([(26,6,0),(2,4),(-18,22),(-10,34),(12,26)]),dk(a,.3)); s.path('M-34 -34Q0 -50 34 -38',stroke=lighten(a,.65),sw=7); s.circle(64,-10,13,'#ffffff'); s.circle(67,-9,8.5,NIGHT); s.circle(64,-13,3,'#ffffff'); s.path('M95 7Q86 14 78 11',stroke=dk(a,.6),sw=5)
        elif kind=='angel':    # tall, with stripes and long trailing fins
            s.path(curve([(-30,-52,0),(-50,-110),(-96,-140,0),(-22,-128),(34,-60,0)]),b); s.path(curve([(-30,52,0),(-50,110),(-96,140,0),(-22,128),(34,60,0)]),dk(b)); s.path(curve([(-66,0),(-94,-30,0),(-112,-36),(-102,0),(-112,36),(-94,30,0)]),b); B=curve([(94,6,0),(58,-48),(4,-74),(-48,-50),(-76,0),(-48,50),(4,74),(58,50)]); s.path(B,a)
            with within(B):
                for u,w in ((-58,20),(-10,24),(40,18)): s.path(f'M{u} -90C{u+16} -40 {u+16} 40 {u} 90H{u+w}C{u+w+16} 40 {u+w+16} -40 {u+w} -90Z',d)
                s.path('M110 8C60 44 0 52 -90 26V90H110Z',NIGHT,opacity=.16)
            s.path(curve([(22,14,0),(0,12),(-22,34),(-12,46),(10,36)]),dk(b)); s.circle(62,-10,13,'#ffffff'); s.circle(65,-9,8.5,NIGHT); s.circle(62,-13,3,'#ffffff'); s.path('M90 9Q82 16 74 13',stroke=dk(a,.6),sw=5)
        else:                  # clown
            s.path(curve([(-56,0),(-80,-30,0),(-104,-34),(-94,0),(-104,34),(-80,30,0)]),a); s.path(curve([(-46,-28,0),(-22,-58),(6,-46),(28,-60),(52,-30,0)]),a); s.path(curve([(-24,34,0),(-8,58),(22,54),(36,32,0)]),dk(a,.2)); B=curve([(96,4,0),(66,-32),(14,-44),(-38,-34),(-68,0),(-38,36),(14,46),(66,34)]); s.path(B,a)
            with within(B):
                s.path('M110 8C60 34 0 34 -90 16V70H110Z',dk(a,.18))
                for u,w in ((-52,16),(-6,22),(42,18)): s.path(f'M{u-5} -60C{u+13} -20 {u+13} 20 {u-5} 60H{u+w+5}C{u+w+21} 20 {u+w+21} -20 {u+w+5} -60Z',d); s.path(f'M{u} -60C{u+17} -20 {u+17} 20 {u} 60H{u+w}C{u+w+16} 20 {u+w+16} -20 {u+w} -60Z','#ffffff')
            s.path(curve([(22,8,0),(2,6),(-14,22),(-6,32),(12,26)]),dk(a,.3)); s.circle(72,-8,12,'#ffffff'); s.circle(75,-7,8,NIGHT); s.circle(72,-11,3,'#ffffff'); s.path('M93 8Q85 15 77 11',stroke=dk(a,.6),sw=5)
TANKCLIP=f'<rect x="{WR}" y="0" width="{1602-WR}" height="{TB}"/>'
def ridge(pts,col): s.path(curve([(pts[0][0],1000,0),(pts[0][0],pts[0][1],0)]+pts[1:-1]+[(pts[-1][0],pts[-1][1],0),(pts[-1][0],1000,0)]),col)
with within(TANKCLIP):
    # far away: pale shapes in the blue
    ridge([(640,560),(720,520),(800,560),(900,610),(1040,570),(1130,600),(1240,560),(1420,590),(1520,520),(1610,560)],'#2f8de6')
    for x,h,k in ((690,250,3),(742,190,5),(1552,330,2),(1590,260,7)): kelp(x,640,h,46,'#2a7fdc',seed=k)
    ridge([(640,640),(740,610),(880,680),(1060,650),(1180,690),(1330,640),(1480,670),(1610,620)],'#2270d2')
    for x,y,r in ((1080,660,44),(1130,672,30),(1502,650,40),(690,622,34)): s.circle(x,y,r,'#2270d2')
    # reef hill and sand
    kelp(1578,770,380,74,'#23b08a',seed=4,sway=26); kelp(700,780,260,60,'#23b08a',seed=6,sway=20)
    ridge([(640,700),(730,690),(860,730),(1010,740),(1120,700),(1240,680),(1400,676),(1500,640),(1610,610)],'#4a36b4'); ridge([(640,752),(800,742),(960,770),(1100,752),(1250,734),(1430,744),(1610,700)],'#35258f')
    barrel(1540,752,116,206,'#a06bff'); barrel(1462,752,70,104,'#a06bff')
    shelfcoral(1112,764,138,3,'#ffb52e',seed=3)
    stag(1320,762,80,33,112,3,21,'#ff5d86','#ffc3bd',far=.22); stag(1404,764,78,31,68,3,8,'#ff5d86','#ffc3bd',far=.22); stag(1362,774,92,39,90,3,14,'#ff5d86','#ffd2c4')
    brain(1268,772,54,48,'#3fd6bd','#12806f'); brain(1596,752,72,64,'#ff8a4a','#b8401e')
    s.path(curve([(640,820,0),(640,776,0),(760,768),(900,788),(1080,784),(1200,790),(1290,768),(1410,764),(1510,782),(1610,770,0),(1610,820,0)]),'#ffdf9e'); s.path(curve([(640,820,0),(640,794,0),(800,790),(980,802),(1200,800),(1400,796),(1610,790,0),(1610,820,0)]),'#f2bd6f')
    anemone(1184,792,128,'#ff9ae0','#fff2ff',seed=4); fish(1192,672,70,'clown',('#ff8a2e','#ff8a2e',NIGHT),flip=True,rot=8)
    anemone(1482,796,96,'#ffd24a','#fffbe0',seed=7); starfish(1402,788,24,'#ff6a3d',14); starfish(1030,790,20,'#ff7fb0',-8)
    for i,(x,y,L,r) in enumerate(((716,92,82,8),(822,74,72,2),(930,98,84,-4),(700,186,66,10),(792,170,96,4),(906,190,86,-2),(742,268,82,6),(858,278,76,0),(958,282,62,-6))): fish(x,y,L,'tang',(('#ffd23f','#ff9a2e','#ff6a3d'),('#ffb52e','#ff7a3d','#fff3c4'))[i%3==1],rot=r)
    turtle(1330,240,1.12,6,True)
    fish(722,566,104,'angel',('#fff6ea','#ff8a3d','#7a5cf0'),rot=14)
    for x,y,r in ((1004,356,11),(1018,330,8),(1006,310,6),(1216,500,9),(1230,474,6),(1520,500,9),(1508,474,6)): s.circle(x,y,r,'#ffffff',opacity=.3); s.circle(x,y,r,'none',stroke='#ffffff',sw=2.6,opacity=.9); s.circle(x-r*.32,y-r*.36,r*.26,'#ffffff')
    # the water's surface and the glass
    s.path('M640 -10V20Q680 34 720 20T800 20T880 20T960 20T1040 20T1120 20T1200 20T1280 20T1360 20T1440 20T1520 20T1610 20V-10Z','#eafcff'); s.path('M640 24Q680 38 720 24T800 24T880 24T960 24T1040 24T1120 24T1200 24T1280 24T1360 24T1440 24T1520 24T1610 24',stroke='#8be0ff',sw=7)
    s.poly([(1610,40),(1610,330),(1210,812),(1090,812)],'#ffffff',opacity=.07); s.poly([(1610,380),(1610,440),(1300,812),(1250,812)],'#ffffff',opacity=.08)


# ================================================================== the hall: plinth and shining floor
s.rect(WR,PB,952,150,lin([(0,'#3a86e2',1),(1,'#8ed4ff',1)],0,PB,0,1000))
q=random.Random(6); pts=scatter((560,0,1700,300),66,q); d=''
for a,b,pol in voronoi(pts,(540,-20,1720,320),9,near=200): d+=smooth([(1125+(X-1125)*(.62+Y*.0024),PB+4+Y*.50) for X,Y in pol])      # light from the water, dancing on the floor
with within(f'M{WR} {PB}H1602V1002H{WR}Z'): s.rect(WR,PB,952,150,lin([(0,'#4f9cec',1),(1,'#a5defe',1)],0,PB,0,1000)); s.path(d,lin([(0,'#3a86e2',1),(1,'#82cbfb',1)],0,PB,0,1000))
s.rect(WR,TB,952,PB-TB,'#5a43c8'); s.rect(WR,TB,952,11,'#b9a8ff'); s.rect(WR,PB-11,952,11,'#38278f')
for x in range(690,1600,62): s.circle(x,TB+28,5,'#8a75ea')

# ================================================================== the study: warm, full of books, and without a window
def glyph(ch,x,y,size,fill,w=900):
    """a letter as a shape; x,y = its middle"""
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.boundsPen import BoundsPen
    f=glyph.__dict__.setdefault('f',{}); f[w]=f.get(w) or instantiateVariableFont(TTFont(HERE+'/../fonts/Gabarito.ttf'),{'wght':w}); f=f[w]; g=f.getGlyphSet(); n=f.getBestCmap()[ord(ch)]; P=SVGPathPen(g); g[n].draw(P); B=BoundsPen(g); g[n].draw(B); k=size/f['head'].unitsPerEm; b=B.bounds
    s.raw(f'<path transform="translate({f1(x-(b[0]+b[2])/2*k)} {f1(y+(b[1]+b[3])/2*k)}) scale({k:.4f} {-k:.4f})" fill="{fill}" d="{P.getCommands()}"/>')
from kit import HERE
SW=542                                                              # the room's right inner wall starts here
s.rect(-2,-2,WL+4,PB+4,radg([(0,'#ffc469',1),(.6,'#f98f45',1),(1,'#dc5f38',1)],300,360,560))
WOOD,WOODL,WOODD,BACK='#b9562f','#e08a4c','#8a3826','#7a2f2b'
s.rect(4,150,SW-10,600,WOODD); s.rect(18,166,SW-38,590,BACK)
q=random.Random(8); COLS=['#7a5cf0','#3f8ff0','#ffc83d','#ff7a4d','#efe6ff','#2bb8a6','#e8507f','#5a3fc0','#ff9f5a','#9fd8ff']
def books(x0,x1,base,H,last=[None]):
    x=x0
    while x<x1-12:
        w=q.uniform(15,33); w=min(w,x1-x); h=H*q.uniform(.66,.95); col=q.choice([k for k in COLS if k!=last[0]]); last[0]=col; m=mix(col,'#9a3a2c',.26); top=base-h
        if w>=12:
            s.rect(x+1,top,w-2,h,m,r=3); s.rect(x+w*.66,top+2,w*.30,h-2,mix(m,'#4a1530',.32),r=2); e=mix(m,'#fff3d0',.6); k=q.randrange(3)
            if k==0: s.rect(x+4,top+10,w-8,4.5,e); s.rect(x+4,base-16,w-8,4.5,e)
            elif k==1: s.rect(x+w*.3,top+h*.22,w*.32,h*.34,e,r=2)
            else: s.rect(x+4,top+h*.18,w-8,9,e); s.rect(x+4,top+h*.18+14,w-8,3.5,e)
        x+=w
SH=(268,384,500,616,732)
for i,y in enumerate(SH): books(24,SW-24,y,98 if i else 88)
for y in SH[:-1]: s.rect(18,y,SW-38,13,WOOD); s.rect(18,y,SW-38,4,WOODL); s.rect(18,y+13,SW-38,8,'#4a1530',opacity=.35)
s.rect(-4,140,SW+2,20,WOOD,r=5); s.rect(-4,140,SW+2,6,WOODL,r=3); s.rect(4,158,14,600,WOOD); s.rect(SW-20,158,14,600,'#a04a2b')
s.rect(-2,-2,WL+4,PB+4,radg([(0,'#ffe0a0',.72),(.45,'#ffb866',.34),(1,'#ff8f45',0)],318,420,330))         # lamp glow, so that the teacher stands out
s.poly([(SW,-2),(WL,-2),(WL,1002),(SW,PB)],'#c24f30')                  # the blank inner side of the thick wall
s.poly([(-2,PB),(SW,PB),(WL,1002),(-2,1002)],lin([(0,'#a5432c',1),(1,'#d9693c',1)],0,PB,0,1000))
for x in (478,520): s.line(x,PB,x+(x-300)*.12,1002,'#8f3626',4)

def hand(x,y,ang,k=1,pose='point',th=1,ink='#c9bff0',fill='#ffffff'):
    """a white glove; fingers run along ang (degrees, 0 = right). th = side of the thumb"""
    F={'point':[(6,-10*th,50,-10*th,13.5),(4,1*th,18,1*th,12),(2,11*th,14,11*th,11),(-6,-12*th,8,-25*th,12)],'fist':[(5,-11,17,-11,12),(6,0,20,0,12),(5,11,17,11,12)],'open':[(6,-12,30,-17,11),(8,-3,36,-4,11),(7,7,33,10,11),(0,-12*th,4,-31*th,12)]}[pose]
    with s.at(x,y,k,ang):
        for col,g in ((ink,5),(fill,0)):
            s.circle(0,0,17+g/2,col)
            for a,b,e,f,w in F: s.line(a,b,e,f,col,w+g)
        if pose=='point': s.path(f'M9 {6*th}H17M7 {-4*th}H20',stroke=ink,sw=2.6)
        if pose=='fist': s.path('M9 -5.5H20M9 5.5H20',stroke=ink,sw=2.6)
def card(x,y,w,h,rot,text=None,skew=None,tick=False):
    """a quiz card: orange top with a question mark"""
    with s.at(x,y,1,rot):
        if skew: s.raw(f'<g transform="{skew}">')
        r=w*.07; s.rect(-w/2+w*.03,-h/2+w*.05,w,h,NIGHT,r=r,opacity=.28); s.rect(-w/2,-h/2,w,h,'#ffffff',r=r); t_=h*.25 if text else h*.30
        s.path(f'M{f1(-w/2)} {f1(-h/2+t_)}V{f1(-h/2+r)}a{f1(r)} {f1(r)} 0 0 1 {f1(r)} {f1(-r)}H{f1(w/2-r)}a{f1(r)} {f1(r)} 0 0 1 {f1(r)} {f1(r)}V{f1(-h/2+t_)}Z',c.a)
        if text: glyph('?',0,-h/2+t_/2,t_*.98,'#ffffff'); s.label(0,-h/2+t_+(h-t_)/2-1,text,size=39,color=INK,weight=800,lh=1.08)
        elif tick: s.path(f'M{f1(-w*.2)} {f1(h*.14)}l{f1(w*.15)} {f1(h*.15)}l{f1(w*.27)} {f1(-h*.32)}',stroke='#1fae7a',sw=w*.12); s.circle(-w*.30,-h/2+t_/2,t_*.2,'#ffffff'); s.rect(-w*.15,-h/2+t_*.36,w*.5,t_*.28,'#ffffff',r=2)
        else: glyph('?',0,h*.14,h*.62,c.d); s.rect(-w*.34,-h/2+t_*.36,w*.68,t_*.28,'#ffd9c9',r=2)
        if skew: s.raw('</g>')

# the sign over the room
for x in (110,446): s.line(x,-6,x,58,'#8a3826',7)
s.rect(56,56,446,84,NIGHT,r=16,opacity=.28); s.rect(50,46,446,84,'#d98a1e',r=16); s.rect(50,46,446,78,c.b,r=16); s.rect(59,55,428,60,'#fff8e4',r=10)
for x in (110,446): s.circle(x,50,7,'#8a3826')
s.label(273,85,'Never saw the tank',size=45,color=INK,weight=800)

# ------------------------------------------------------------------ the teacher
TX,TY=322,424
def teacher():
    V,VD,VL='#7a5cf0','#5a3fcc','#a590ff'; CR,CRD,CRL='#fff0cd','#dcb985','#ffffff'
    s.path(curve([(222,760,0),(212,690),(226,604),(262,560),(322,546),(382,560),(420,604),(434,690),(426,760,0)]),V)                # cardigan
    with within(curve([(222,760,0),(212,690),(226,604),(262,560),(322,546),(382,560),(420,604),(434,690),(426,760,0)])):
        s.path('M396 540C420 620 400 700 372 770H450V540Z',VD); s.path('M290 540L322 640L354 540Z','#ffffff'); s.path('M322 640V770',stroke=VD,sw=6)
        for y in (668,706): s.circle(334,y,7,c.b)
    s.path('M222 700C216 650 228 606 262 576',stroke=VL,sw=7)
    s.rect(298,506,48,40,'#c79f6a'); s.rect(298,506,48,14,'#8f6a45')
    s.poly([(322,574),(286,554),(286,596)],c.a); s.poly([(322,574),(358,554),(358,596)],mix(c.a,'#7a1f3e',.25)); s.circle(322,574,10,mix(c.a,'#ffffff',.25))
    # monitor head
    x,y,w,h=TX-122,TY-98,244,196
    s.rect(x+14,y+12,w,h,CRD,r=34); s.rect(x,y,w,h,CR,r=34); s.path(f'M{x+12} {y+76}V{y+40}a28 28 0 0 1 28 -28h52',stroke='#ffffff',sw=9)
    s.rect(x+20,y+20,w-40,h-58,'#c8a06c',r=24); s.rect(x+24,y+26,w-48,h-66,'#12225f',r=21)
    with within(f'<rect x="{x+24}" y="{y+26}" width="{w-48}" height="{h-66}" rx="21"/>'):
        s.rect(x+20,y+26,w-40,h-60,lin([(0,'#23419c',1),(1,'#101c52',1)],x,y,x+60,y+h)); s.poly([(x+30,y+20),(x+88,y+20),(x+30,y+110),(x+10,y+110)],'#ffffff',opacity=.10)
    for ex in (-43,43):                                              # eyes look down at the notes, through round glasses
        X,Y=TX+ex,TY-13; s.circle(X,Y,31,'#eafcff'); s.circle(X-11,Y+11,14.5,NIGHT); s.circle(X-15.5,Y+5,5,'#ffffff')
        with within(f'<circle cx="{X}" cy="{Y}" r="31.5"/>'): s.path(f'M{X-40} {Y-40}H{X+40}V{Y-9}Q{X} {Y-19} {X-40} {Y-3}Z','#8fb4ff')
        s.circle(X,Y,34,'none',stroke='#e09a12',sw=11); s.circle(X-1,Y-1.5,34,'none',stroke=c.b,sw=7)
    s.path(f'M{TX-9} {TY-18}Q{TX} {TY-26} {TX+9} {TY-18}',stroke=c.b,sw=8); s.path(f'M{TX-16} {TY+37}Q{TX-2} {TY+48} {TX+16} {TY+33}',stroke='#9fe8ff',sw=6); s.ellipse(TX-72,TY+30,10,6,'#ff8fb0',opacity=.85); s.ellipse(TX+72,TY+30,10,6,'#ff8fb0',opacity=.85)
    s.rect(TX-84,TY+74,86,8,'#c8a06c',r=4); s.circle(TX+62,TY+78,6,'#2bb8a6'); s.circle(TX+84,TY+78,6,c.a)
    # square cap
    X,Y=TX+4,TY-104; s.path(f'M{X-60} {Y-6}V{Y-34}H{X+60}V{Y-6}Q{X} {Y+14} {X-60} {Y-6}Z','#2b1f6e'); s.poly([(X-128,Y-46),(X-4,Y-88),(X+128,Y-50),(X+6,Y-8)],'#20165a'); s.poly([(X-128,Y-52),(X-4,Y-94),(X+128,Y-56),(X+6,Y-14)],'#4a38ad'); s.poly([(X-128,Y-52),(X-4,Y-94),(X+18,Y-90),(X-98,Y-45)],'#6a55d6')
    s.path(f'M{X} {Y-54}Q{X+70} {Y-50} {X+104} {Y-42}V{Y+6}',stroke=c.b,sw=6); s.circle(X,Y-54,8,c.b); s.path(f'M{X+94} {Y+4}h20l4 34h-28Z',c.b); s.path(f'M{X+100} {Y+14}v22M{X+108} {Y+14}v22',stroke='#e09a12',sw=3)
teacher()

# ------------------------------------------------------------------ desk
s.poly([(-20,738),(452,738),(470,806),(-20,806)],'#e8894a'); s.poly([(-20,738),(452,738),(454,745),(-20,745)],'#ffb06e'); s.rect(-20,806,490,16,'#ffb06e'); s.rect(-20,820,482,190,'#b04c2c'); s.rect(436,820,26,190,'#8a3826')
for x,w in ((-16,200),(200,222)): s.rect(x,842,w,86,'#8f3a27',r=9); s.rect(x,842,w,80,'#c9603a',r=9); s.rect(x+w/2-26,874,52,13,c.b,r=6); s.rect(x+w/2-26,882,52,5,'#c98a12',r=3)

# ------------------------------------------------------------------ the notes: only words, each where the thing is
s.poly([(120,742),(176,742),(168,470),(132,470)],'#8a3826'); s.circle(281,622,27,'#c9bff0'); s.circle(281,622,24.5,'#ffffff'); s.path('M296 606q9 5 9 14M299 622q6 6 3 13',stroke='#c9bff0',sw=3)
with s.at(150,606,1,-3):
    s.rect(-126+7,-130+10,252,262,NIGHT,r=10,opacity=.28); s.rect(-126,-130,252,262,'#fffdf0',r=10); s.path('M-126 -92V-120a10 10 0 0 1 10 -10H116a10 10 0 0 1 10 10V-92Z','#ffe08a')
    s.path('M-42 -86V120M42 -86V120M-120 -18H120M-120 52H120',stroke='#e6def8',sw=4)
    s.rect(-134,126,268,16,WOOD,r=5); s.rect(-134,126,268,5,WOODL,r=3)
    s.rect(-34,-146,68,28,'#8d7fd6',r=7); s.rect(-34,-146,68,10,'#cfc6ff',r=5); s.circle(0,-132,5,'#4a38ad')
def word(x,y,t,w):
    with s.at(150,606,1,-3): s.rect(x-w/2,y-27,w,54,'#efe9ff',r=9,stroke=c.d,sw=5); s.label(x,y-1,t,size=37,color=INK,weight=700)
word(-66,-36,'fish',92); word(54,-48,'turtle',118); word(52,84,'coral',112)
# the teacher's hands: one holds the sheet, one writes
s.line(284,616,254,611,'#c9bff0',25); s.line(284,616,254,611,'#ffffff',20)
def sleeve(pts,w,col,dk):
    d=curve(pts,False); s.path(d,stroke=dk,sw=w); s.raw('<g transform="translate(-3 -3)">'); s.path(d,stroke=col,sw=w-7); s.raw('</g>')
with s.at(386,776,1,-4): s.raw('<g transform="skewX(-14) scale(1 .62)">'); s.rect(-66+4,-52+9,132,104,NIGHT,r=8,opacity=.28); s.rect(-66,-52,132,104,'#ffffff',r=8); s.path('M-66 -22V-44a8 8 0 0 1 8 -8H58a8 8 0 0 1 8 8V-22Z',c.a); glyph('?',-30,16,56,c.d); s.path('M-4 2H30M-4 20H16',stroke='#b9aee6',sw=9); s.raw('</g>')
sleeve([(404,600),(446,650),(462,706),(436,742)],44,'#7a5cf0','#4c33ba'); s.line(449,722,425,748,'#ffffff',30)
with s.at(408,760,1,128):
    s.rect(-58,-8,70,16,'#ffc83d'); s.rect(-58,1,70,7,'#e09a12'); s.rect(-72,-8,16,16,'#ff8fb0',r=4); s.rect(-60,-8,7,16,'#cfd8f5'); s.poly([(12,-8),(12,8),(33,0)],'#ffe3b8'); s.poly([(26,-2.7),(26,2.7),(33,0)],NIGHT)
hand(418,752,150,1.05,'fist')

# ------------------------------------------------------------------ the thick wall, cut through
s.rect(WL,-2,WR-WL,1004,'#7b66e2'); q=random.Random(3); y=-8; r_=0
while y<1000:
    for a,b in (((WL,WL+58),(WL+64,WR)) if r_%2 else ((WL,WL+26),(WL+32,WR))):
        m=q.choice(['#5a43c8','#5139bd','#6450d2']); s.rect(a,y,b-a,37,m); s.rect(a,y,b-a,5,lighten(m,.22)); s.rect(a,y+32,b-a,5,darken(m,.22))
    y+=43; r_+=1
s.rect(WL-2,-2,7,1004,'#3c2a9c'); s.rect(WR-7,-2,9,1004,'#d9f3ff'); s.rect(WR-7,-2,3,1004,'#8d7ae6')

# ------------------------------------------------------------------ the glass tube that carries the cards
TUBE='M506 676V834A66 66 0 0 0 572 900H704'; BR,BRD,BRL='#ffc83d','#c98a12','#ffe9a6'
def minicard(x,y,w,rot): card(x,y,w,w*.82,rot)
s.ellipse(690,938,66,9,NIGHT,opacity=.22)
s.path(TUBE,stroke='#e6f8ff',sw=76,cap='butt'); s.path(TUBE,stroke='#2f56b8',sw=62,cap='butt'); s.path(TUBE,stroke='#4f86de',sw=30,cap='butt',opacity=.55)
for x,y,r in ((507,716,12),(506,792,-14),(541,876,-46),(610,899,84),(676,900,98)): minicard(x,y,48,r)
s.path('M484 682V834A88 88 0 0 0 572 922H700',stroke='#ffffff',sw=6,cap='butt',opacity=.42); s.path('M526 682V834A46 46 0 0 0 572 880H700',stroke='#ffffff',sw=9,cap='butt',opacity=.8)
def ring(x,y,vert):
    if vert: s.rect(x-10,y-46,22,92,BRD,r=6); s.rect(x-10,y-46,15,92,BR,r=6); s.rect(x-7,y-38,5,50,BRL,r=2)
    else: s.rect(x-46,y-10,92,22,BRD,r=6); s.rect(x-46,y-10,92,15,BR,r=6); s.rect(x-38,y-7,50,5,BRL,r=2)
ring(506,752,False); ring(WL-6,900,True); ring(WR+6,900,True)
minicard(507,634,56,-16)                                               # a card drops into the brass mouth
s.path('M454 652C462 684 474 690 474 706H538C538 690 550 684 558 652Z',BRD); s.path('M454 652C462 684 474 690 474 706H520C514 690 522 678 524 652Z',BR); s.path('M446 652a60 12 0 0 0 120 0Z',BR); s.path('M446 652a60 12 0 0 0 120 0',stroke=BRL,sw=5); s.path('M470 670C474 684 484 690 484 700',stroke=BRL,sw=6)
s.path('M700 860C724 860 730 846 748 838V962C730 954 724 940 700 940Z',BRD); s.path('M700 860C724 860 730 846 748 838V922C730 916 724 912 700 912Z',BR); s.ellipse(748,900,15,63,BRD); s.ellipse(748,900,9,53,'#2b1f6e'); s.path('M706 868C722 868 730 860 740 852',stroke=BRL,sw=6)

# ------------------------------------------------------------------ cards that Chip has already studied
def pack(x,y,w,n,rot=0,col='#ffffff'):
    """a neat pile of cards seen a little from above; x,y = middle of the top card"""
    h=w*.52; k=w*.30
    with s.at(x,y,1,rot):
        P=lambda dy:[(-w/2,dy),(-w/2+k,-h/2+dy),(w/2+k*.35,-h/2+dy),(w/2-k*.65,dy+h*.10)]
        T=n*7; A,B,C,D=(-w/2,0),(w/2-k*.65,h*.12),(w/2+k*.35,-h/2),(-w/2+k*.8,-h/2-4)
        s.poly([(A[0]+4,A[1]+T+6),(B[0]+8,B[1]+T+9),(C[0]+14,C[1]+T+6),(C[0],C[1])],NIGHT,opacity=.25)
        s.poly([A,B,(B[0],B[1]+T),(A[0],A[1]+T)],'#dfe6fb'); s.poly([B,C,(C[0],C[1]+T),(B[0],B[1]+T)],'#a9b8ea')
        for j in range(1,n): s.line(A[0],A[1]+j*7,B[0],B[1]+j*7,'#a3b2e6',2.4); s.line(B[0],B[1]+j*7,C[0],C[1]+j*7,'#7d8fd2',2.4)
        s.poly([A,B,C,D],'#ffffff'); L=lambda a,b,u:(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u); s.poly([L(D,A,.30),L(C,B,.30),C,D],c.a)
        m=lambda u,v:L(L(D,C,u),L(A,B,u),v); s.path('M'+'L'.join(fmt(p_) for p_ in (m(.30,.62),m(.45,.84),m(.72,.44))),stroke='#1fae7a',sw=w*.085)
s.ellipse(1452,962,222,18,NIGHT,opacity=.18)
pack(1300,912,132,6,0); pack(1450,902,132,9,0); pack(1380,948,136,4,0); pack(1540,940,128,5,0)

# ------------------------------------------------------------------ Chip the student
CX,CY,CS=936,688,262; CK=CS/200
minicard(806,930,72,-16); minicard(884,956,64,10)
H=(1130,596); s.arm(CX+.44*CS,CY+.09*CS,1148,714,*H,CS)
s.chip(CX,CY,CS,mood='joy',arms=False,look=(5,-6),shoes=c.b)
with s.at(CX,CY,CK):                                                   # a school cap with a propeller
    CAP='M-84 -92C-86 -176 86 -176 84 -92Q0 -78 -84 -92Z'; s.path(CAP,c.d)
    with within(CAP): s.path('M-30 -80C-34 -130 -18 -156 0 -160C18 -156 34 -130 30 -80Z',c.b); s.path('M84 -90V-180H26C64 -150 60 -110 52 -80Z',mix(c.d,NIGHT,.26)); s.path('M30 -80C34 -130 18 -156 0 -160C10 -140 14 -110 12 -80Z','#e6a318')
    s.path('M-68 -112C-62 -136 -46 -148 -34 -152',stroke=lighten(c.d,.5),sw=7); s.path('M-90 -94Q0 -78 90 -94',stroke='#4c33ba',sw=11)
    s.raw('<g transform="translate(0 11) rotate(-7 0 -184)">'); s.rect(-4,-182,8,18,'#8a6a2a',r=3); s.path('M-2 -183C-30 -206 -62 -202 -72 -188C-56 -176 -24 -174 -2 -183Z','#ff5d86'); s.path('M2 -183C30 -206 62 -202 72 -188C56 -176 24 -174 2 -183Z','#38c6b4'); s.path('M-10 -188C-30 -200 -50 -199 -62 -191',stroke='#ffc0d0',sw=4); s.path('M12 -188C30 -198 46 -198 58 -192',stroke='#b6f3e8',sw=4); s.circle(0,-184,8,'#ffffff'); s.raw('</g>')
hand(*H,-63,1.32,'point',th=-1)
s.arm(CX-.42*CS,CY+.18*CS,768,936,856,858,CS); s.circle(856,850,24,'#c9bff0'); s.circle(856,850,21.5,'#ffffff'); s.path('M842 866q12 9 26 1',stroke='#c9bff0',sw=3)
card(768,738,212,218,-5,'Who is\nabove the\ncoral?')
s.line(860,850,856,820,'#c9bff0',24); s.line(860,850,856,820,'#ffffff',19)
s.speech(790,392,'A turtle!',tail=(44,166),size=50,color=INK)
s.tag(604,962,'Quiz cards',fill='#ffffff',size=40,color=INK)

# ------------------------------------------------------------------ in front of the desk: books, and a cat that never saw the tank either
def flatbook(x,y,w,h,col,dx=0):
    """a thick closed book lying down, its back to us; x,y = top left"""
    s.rect(x+dx+6,y+h-4,w,12,NIGHT,r=6,opacity=.22); s.rect(x+dx,y,w,h,col,r=8); s.rect(x+dx,y+h*.62,w,h*.38,mix(col,NIGHT,.24),r=8); s.rect(x+dx+8,y+5,w-16,5,lighten(col,.45),r=2)
    for u in (.09,.84): s.rect(x+dx+w*u,y,w*.055,h,mix(col,'#fff3d0',.65))
    s.rect(x+dx+w*.34,y+h*.36,w*.32,h*.24,mix(col,'#fff3d0',.75),r=3)
flatbook(6,956,300,50,'#2bb8a6'); flatbook(24,910,262,47,c.b); flatbook(12,868,256,43,'#e8507f')
def cat(x,y,k=1):
    """a cat asleep, curled up; x,y = middle of its bed"""
    W,O,OD,LN='#fff3e2','#ff9d4a','#e8782a','#5a2f4a'
    with s.at(x,y,k):
        B=curve([(-108,0,0),(-116,-34),(-88,-72),(-34,-90),(26,-84),(64,-58),(84,-20),(80,0,0)]); s.path(B,W)
        with within(B):
            s.path(curve([(-60,-100),(-20,-104),(0,-80),(-22,-56),(-52,-62)]),O); s.path(curve([(-130,-46),(-92,-66),(-76,-40),(-100,-10),(-130,0)]),O); s.path('M-120 6C-40 -8 40 -16 96 -46V20H-120Z','#ead2c8',opacity=.8)
        s.path('M-104 -10C-70 8 -10 6 24 -4',stroke=W,sw=26); s.path('M-104 -10C-88 0 -70 3 -52 4',stroke=O,sw=26); s.path('M-70 -13q22 6 44 6M-10 -8q16 -1 30 -4',stroke='#ead2c8',sw=4)
        s.path('M34 -66L30 -96L58 -80Z',O); s.path('M84 -78L112 -92L108 -58Z',W); s.path('M39 -73L37 -87L50 -79Z','#ff9fb8'); s.path('M93 -77L105 -84L103 -68Z','#ff9fb8')
        H_=curve([(72,-86),(108,-66),(114,-32),(82,-10),(40,-14),(22,-42),(38,-76)]); s.path(H_,W)
        with within(H_): s.path(curve([(20,-90),(66,-92),(70,-62),(44,-44),(14,-48)]),O)
        s.path('M42 -42q9 8 19 0M80 -42q9 8 19 0',stroke=LN,sw=5); s.path('M67 -31h9l-4.500 5Z','#ff7f9a',stroke='#ff7f9a',sw=3); s.path('M71 -26q-5 7 -11 3M71 -26q5 7 11 3',stroke=LN,sw=3.6)
        s.path('M34 -30L14 -33M35 -24L16 -20M106 -30L126 -34M105 -24L124 -20',stroke='#ffffff',sw=3)
        for a in (-46,-30,-14): s.path(f'M{a} -88q6 10 2 22',stroke=OD,sw=6)
cat(150,868,1.0)
s.save('/home/user/sky-book/art/wisconsin-lee-1.svg')
