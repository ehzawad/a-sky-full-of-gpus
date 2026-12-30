import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('purdue-yin-1','copper',title='One maze, two guides, two badges',
  desc='A garden maze at sunset, seen from above at a slant. A tall hedge of roses cuts it into two equal halves with the same fork. In each half a GPU guide in a sun helmet holds the same arrow sign, This way, to the same golden path. Chip, on the left, wears a badge that says Score 60%, and 2 of 8 visitors follow. The twin on the right wears one that says Score 95%, and 4 of 8 visitors follow. Farther back, both halves have the same board: Real score 80%.')
c=s.c; R=random.Random(1994); INK=c.ink; cos,sin,pi=math.cos,math.sin,math.pi

# =================================================================== camera: high above the front of the garden, looking down at a slant
# a point on the ground is given as X (left or right of the rose hedge) and v (its height in the picture)
YH,HC,SL=-900.,1900.,.62
K=lambda v:(v-YH)/HC
def P(X,v,h=0): k=K(v); return 800+X*k, v-h*k
def back(v,d): return YH+HC/(1/K(v)+d*SL/HC)                  # go d steps deeper into the garden
def pts(L): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in L)+'Z'
def quad(L,fill,**k): return s.path(pts([P(*p) for p in L]),fill,**k)
def sym(name,fn):
    keep,s.out=s.out,[]; fn(); body=''.join(s.out); s.out=keep; s.defs.append(f'<g id="yin1-{name}">{body}</g>')
def use(name,x,y,k=1,rot=0): s.raw(f'<use href="#yin1-{name}" transform="translate({f1(x)} {f1(y)})'+(f'rotate({rot:.0f})' if rot else '')+f'scale({k:.2f})"/>')
def st(d,col,sw,**k): return s.path(d,stroke=col,sw=sw,**k)

# =================================================================== colors
TOP,LIT,MID,DRK='#5cc070','#2ba57a','#17836c','#0f5d5b'
CLAY,GOLD='#ee9358','#ffd040'
CREAM='#fff4e4'

# =================================================================== sky, sun, far garden
s.rect(-2,-2,1604,330,s.grad('#a82c52','#e8505a','#ff8a48','#ffc465','#ffe9a8'))
s.sun(158,104,58,color='#fff3b8')
def longcloud(x,y,parts,col,lit):
    """a long evening cloud, lit from below"""
    for q,d in ((lit,7),(col,0)): s.raw(f'<g fill="{q}">'+''.join(f'<rect x="{f1(x+a)}" y="{f1(y+b+d)}" width="{f1(w)}" height="{h}" rx="{f1(h/2)}"/>' for a,b,w,h in parts if not d or b>=0)+'</g>')
longcloud(330,34,[(0,0,240,20),(80,-14,130,24),(140,14,214,18)],'#8c2851','#ff9a5c')
longcloud(960,34,[(0,0,230,20),(60,-14,120,24),(120,14,240,18)],'#8c2851','#ff9a5c')
longcloud(1330,84,[(0,0,240,18),(110,13,240,16)],'#b93a58','#ffc977')
for x,y,q in ((742,66,1),(800,46,.8),(846,78,.7)): st(f'M{f1(x-17*q)} {f1(y-5*q)}Q{f1(x-7*q)} {f1(y-12*q)} {x} {y}Q{f1(x+7*q)} {f1(y-12*q)} {f1(x+17*q)} {f1(y-5*q)}','#6d2348',f1(5*q))
def heartpath(x,y,w): return f'M{f1(x)} {f1(y+w*.52)}C{f1(x-w*.2)} {f1(y+w*.3)} {f1(x-w*.5)} {f1(y+w*.12)} {f1(x-w*.5)} {f1(y-w*.16)}C{f1(x-w*.5)} {f1(y-w*.46)} {f1(x-w*.12)} {f1(y-w*.5)} {f1(x)} {f1(y-w*.22)}C{f1(x+w*.12)} {f1(y-w*.5)} {f1(x+w*.5)} {f1(y-w*.46)} {f1(x+w*.5)} {f1(y-w*.16)}C{f1(x+w*.5)} {f1(y+w*.12)} {f1(x+w*.2)} {f1(y+w*.3)} {f1(x)} {f1(y+w*.52)}Z'
def balloon(x,y,w):
    cp=s.clip(f'<path d="{heartpath(x,y,w)}"/>'); st(f'M{x-6} {f1(y+w*.44)}L{x-8} {f1(y+w*.72)}M{x+6} {f1(y+w*.44)}L{x+8} {f1(y+w*.72)}','#6d2348',3)
    s.raw(f'<g clip-path="{cp}">'); s.rect(x-w/2,y-w/2,w,w*1.05,'#ffd34f')
    for a,b in ((-.34,-.13),(.1,.3)): s.path(f'M{f1(x)} {f1(y+w*.55)}Q{f1(x+w*a*1.5)} {f1(y)} {f1(x+w*a)} {f1(y-w*.5)}H{f1(x+w*b)}Q{f1(x+w*b*1.3)} {f1(y)} {f1(x)} {f1(y+w*.55)}Z','#17a3a3')
    s.path(f'M{f1(x+w*.3)} {f1(y-w*.5)}Q{f1(x+w*.42)} {f1(y)} {f1(x-w*.1)} {f1(y+w*.42)}L{f1(x)} {f1(y+w*.55)}L{f1(x+w*.6)} {f1(y)}V{f1(y-w*.5)}Z','#33170f',opacity=.2); s.raw('</g>')
    st(f'M{f1(x-w*.38)} {f1(y-w*.12)}Q{f1(x-w*.38)} {f1(y-w*.28)} {f1(x-w*.26)} {f1(y-w*.31)}',CREAM,5); s.rect(x-11,y+w*.7,22,15,'#a8582c',r=4); s.rect(x-12,y+w*.7,24,5,'#e0a05a',r=2)
balloon(1190,58,88)

# =================================================================== hedges
def leaves(area,n,col,r=10):
    """n small leaves scattered over a four-sided face (corner points on the ground plan)"""
    A,B,C,D=[P(*p) for p in area]; k0,k1,k2,k3=[K(p[1]) for p in area]; d=''
    for _ in range(n):
        a,b=R.uniform(.03,.97),R.uniform(.06,.94); f=lambda p,q,r_,t:(p*(1-a)+q*a)*(1-b)+(t*(1-a)+r_*a)*b
        x,y,q=f(A[0],B[0],C[0],D[0]),f(A[1],B[1],C[1],D[1]),r*f(k0,k1,k2,k3); t=R.choice((-.6,.5,2.4,3.7)); ex,ey=q*cos(t),q*sin(t); nx,ny=-sin(t)*q*.42,cos(t)*q*.42
        d+=f'M{x:.0f} {y:.0f}q{f1(ex/2+nx)} {f1(ey/2+ny)} {f1(ex)} {f1(ey)}q{f1(-ex/2-nx)} {f1(-ey/2-ny)} {f1(-ex)} {f1(-ey)}'
    if d: s.path(d,col)
def bumps(X0,v0,X1,v1,h,col,r=11,step=17):
    """a leafy edge: a row of round tufts along a line"""
    if v0==v1: n=max(2,int(abs(X1-X0)/step)); L=[(X0+(X1-X0)*(i+.5)/n,v0) for i in range(n)]
    else: z0,z1=1/K(v0),1/K(v1); n=max(2,int(abs(z1-z0)*HC/SL/step)); L=[(X0+(X1-X0)*(i+.5)/n,YH+HC/(z0+(z1-z0)*(i+.5)/n)) for i in range(n)]
    G={}
    for X,v in L: x,y=P(X,v,h); w=round(r*K(v)*R.uniform(.8,1.25))*2; G[w]=G.get(w,'')+f'M{x:.0f} {y:.0f}h.1'
    s.raw(f'<g stroke="{col}" stroke-linecap="round" fill="none">'+''.join(f'<path stroke-width="{w}" d="{d}"/>' for w,d in G.items())+'</g>')
def hedge(X0,X1,v0,v1,h,dens=1.,cols=(TOP,LIT,MID,DRK),haze=0):
    if haze: cols=[mix(q,'#ffb46a',haze) for q in cols]
    top,lit,mid,drk=cols; Ln=(1/K(v1)-1/K(v0))*HC/SL
    if X1<=0: side=[(X1,v0,0),(X1,v1,0),(X1,v1,h),(X1,v0,h)]; sc=drk
    elif X0>=0: side=[(X0,v0,0),(X0,v1,0),(X0,v1,h),(X0,v0,h)]; sc=lit
    else: side=None
    if side: quad(side,sc); n=int(Ln*h/3600*dens) if min(abs(X0),abs(X1))>300 else 0; leaves(side,n,lighten(sc,.18)); leaves(side,n,darken(sc,.22))
    front=[(X0,v0,0),(X1,v0,0),(X1,v0,h),(X0,v0,h)]
    quad(front,mid); n=int((X1-X0)*h/3600*dens); leaves(front,n,lighten(mid,.18)); leaves(front,n,darken(mid,.22))
    face=[(X0,v0,h),(X1,v0,h),(X1,v1,h),(X0,v1,h)]
    bumps(X0,v1,X1,v1,h,top); bumps(X0,v0,X0,v1,h,top); bumps(X1,v0,X1,v1,h,top); quad(face,top); bumps(X0,v0,X1,v0,h,top)
    n=int((X1-X0)*Ln/3300*dens); leaves(face,n,lighten(top,.32)); leaves(face,n,darken(top,.17))
SHD=[]
def shade(L):                                                 # flat shadows on the ground, collected and drawn as one shape
    q=[P(*p) for p in L]; a=sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(q,q[1:]+q[:1])); SHD.append(pts(q if a>0 else q[::-1]))

# =================================================================== the two halves: the same plan, drawn twice
SH=828; HALF=(0,SH)                                           # the right half is the left half, moved over by SH
def paving(X0,X1,v0,v1,base,tones,w=66,d=44,p=.42):
    quad([(X0,v0,0),(X1,v0,0),(X1,v1,0),(X0,v1,0)],base); v=v0; j=0; D={t:'' for t in tones}
    while v>v1+4:
        v2=max(v1,back(v,d)); X=X0-(w/2 if j%2 else 0)
        while X<X1:
            a,b=max(X0,X)+3,min(X1,X+w)-3
            if b-a>10 and R.random()<p: D[R.choice(tones)]+=pts([P(a,back(v,3)),P(b,back(v,3)),P(b,back(v,d-3)),P(a,back(v,d-3))])
            X+=w
        v=v2; j+=1
    for t in tones: s.path(D[t],t)

# trees on the horizon and a small pavilion
def cypress(x,y,h,col):
    w=h*.17; s.path(f'M{x} {y-h}C{f1(x+w*1.1)} {f1(y-h*.6)} {f1(x+w*1.2)} {f1(y-h*.2)} {f1(x+w*.6)} {y}H{f1(x-w*.6)}C{f1(x-w*1.2)} {f1(y-h*.2)} {f1(x-w*1.1)} {f1(y-h*.6)} {x} {y-h}Z',col)
    s.path(f'M{x} {y-h}C{f1(x+w*1.1)} {f1(y-h*.6)} {f1(x+w*1.2)} {f1(y-h*.2)} {f1(x+w*.6)} {y}H{f1(x+w*.05)}C{f1(x+w*.5)} {f1(y-h*.4)} {f1(x+w*.3)} {f1(y-h*.7)} {x} {y-h}Z',darken(col,.28))
def crowns(y,r0,r1,step,col,seed):
    q=random.Random(seed); x=-20; d=''
    while x<1640: r=q.uniform(r0,r1); d+=f'<circle cx="{x:.0f}" cy="{y}" r="{r:.0f}"/>'; x+=step*q.uniform(.7,1.25)
    s.raw(f'<g fill="{col}">{d}<rect x="-2" y="{y}" width="1604" height="60"/></g>')
crowns(168,26,42,50,'#c4525a',3); crowns(188,24,44,54,'#8f3a58',8)
for x,h in ((36,92),(92,70),(262,84),(306,108),(356,78),(1246,86),(1292,112),(1344,80),(1506,96),(1562,72)): cypress(x,206,h,'#2a7f74')

# ground
s.rect(-2,214,1604,790,s.grad('#ffc078','#f3a061',CLAY))
paving(-1900,1900,1010,300,CLAY,('#f5a772','#e3824a'),w=96,d=64,p=.36)
for q in HALF: paving(-262+q,-50+q,1010,330,GOLD,('#ffe27a','#f7bd2c'),p=.5)

# rows of hedge at the back, far to near
def row(v,gaps,h,haze,X0=-1420,X1=1420):
    xs=[X0]+[g for a in sorted(gaps) for g in a]+[X1]
    for a,b in sorted(zip(xs[::2],xs[1::2]),key=lambda t:-abs(t[0]+t[1])): hedge(a,b,v,back(v,60),h,.6,haze=haze)
row(248,[(-900,-760),(-300,-190),(420,540),(1000,1120)],120,.24)
row(272,[(-620,-500),(180,300),(760,880)],130,.15)
row(297,[(-760,-640),(-180,-70),(330,440),(1080,1200)],140,.07)
# more maze outside the two halves
for q in (-1,1):
    for a,b,v0,v1 in ((1290,1350,520,310),(1120,1180,700,360),(970,1030,760,420)):
        x0,x1=(a,b) if q>0 else (-b,-a); hedge(x0,x1,v0,v1,150)
    for a,b,v in ((1030,1290,310),(830,970,420),(1030,1120,520),(1180,1290,430)):
        x0,x1=(a,b) if q>0 else (-b,-a); hedge(x0,x1,v,back(v,60),150)
# shadows fall to the right and to the front
WB=322
for q in HALF:
    shade([(-775+q,1010,0),(-712+q,1010,0),(-712+q,WB+26,0),(-775+q,WB+26,0)]); shade([(-712+q,WB+26,0),(-58+q,WB+26,0),(-58+q,WB,0),(-712+q,WB,0)])
    shade([(-255+q,886,0),(-214+q,886,0),(-214+q,420,0),(-255+q,392,0)]); shade([(-545+q,872,0),(-255+q,872,0),(-214+q,898,0),(-512+q,898,0)])
shade([(58,1010,0),(150,1010,0),(150,WB+26,0),(58,WB+26,0)])
s.path(''.join(SHD),'#7a2440',opacity=.27)
# the walls
for q in HALF: hedge(-775+q,-470+q,WB,back(WB,60),150); hedge(-335+q,-58+q,WB,back(WB,60),150)
hedge(-838,-775,1012,back(WB,60),150); hedge(770,832,1012,back(WB,60),150)

i=s._id('s'); s.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="158" cy="104" r="900"><stop offset="0" stop-color="#ffe27a" stop-opacity=".42"/><stop offset=".4" stop-color="#ffcf5e" stop-opacity=".13"/><stop offset="1" stop-color="#ffc04a" stop-opacity="0"/></radialGradient>'); s.rect(-2,-2,1604,1004,f'url(#{i})')

# ------------------------------------------------------------------ boards with the real score
def board(X,v=352):
    x,y=P(X,v); w,h=214,136; T=y-172
    for q in (-1,1): s.rect(x+q*78-7,T+20,14,150,'#7a3a22'); s.rect(x+q*78+1,T+20,6,150,'#5a2718')
    s.rect(x-w/2+7,T+11,w,h,NIGHT,r=12,opacity=.28); s.rect(x-w/2,T,w,h,'#8f4326',r=12); s.rect(x-w/2,T,w,h-7,'#d9773a',r=12); s.rect(x-w/2+10,T+10,w-20,h-27,CREAM,r=6)
    s.poly([(x-w/2-16,T+8),(x,T-34),(x+w/2+16,T+8),(x+w/2+16,T+20),(x,T-20),(x-w/2-16,T+20)],'#8f4326'); s.poly([(x-w/2-16,T+6),(x,T-36),(x+w/2+16,T+6),(x+w/2+10,T+13),(x,T-25),(x-w/2-10,T+13)],'#e8486b')
    s.label(x,T+36,'Real score',size=36,color=INK,weight=700); s.label(x,T+86,'80%',size=64,color='#0b6a70',weight=900)
for q in HALF: board(-400+q)

# ------------------------------------------------------------------ islands with a heart of flowers on top: the path forks in front of them
for name,q in (('w','#fff6ea'),('p1','#ffc2cd'),('p2','#ff8ba3'),('r1','#f2557a'),('r2','#d92a55')):
    def fl(q=q):
        s.path(''.join(f'M{f1(5.6*cos(a)-4.6)} {f1(5.6*sin(a))}a4.6 4.6 0 1 0 9.2 0a4.6 4.6 0 1 0 -9.2 0Z' for a in [pi*2*i/5-pi/2 for i in range(5)]),q); s.circle(.6,.8,3.1,darken('#ffb52e',.12)); s.circle(0,0,2.7,'#ffd34f')
    sym('f-'+name,fl)
def heart(X,q,v0=632,v1=412,h=92,a=134):
    """a heart on top of the island; q = size of the ring"""
    z0,z1=1/K(v0),1/K(v1); L=[]
    for i in range(120):
        t=2*pi*i/120+pi; u=sin(t)**3; w=(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t)+17)/29; u,w=u*q,.6+(w-.6)*q; L.append(P(X+u*a,YH+HC/(z0+(z1-z0)*w),h))
    return L
def even(L,step):
    """evenly spaced points along a closed line"""
    L=L+L[:1]; d=[0]
    for p,q in zip(L,L[1:]): d.append(d[-1]+math.hypot(q[0]-p[0],q[1]-p[1]))
    n=max(1,round(d[-1]/step)); out=[]; j=0
    for i in range(n):
        t=d[-1]*i/n
        while d[j+1]<t: j+=1
        u=(t-d[j])/((d[j+1]-d[j]) or 1); out.append((L[j][0]+(L[j+1][0]-L[j][0])*u,L[j][1]+(L[j+1][1]-L[j][1])*u))
    return out
for q in HALF:
    hedge(-545+q,-255+q,872,392,92); X=-400+q
    s.path(pts([(x+4,y+5) for x,y in heart(X,1.10)]),darken(TOP,.35)); s.path(pts(heart(X,1.10)),'#8c2348')
    for r,name in ((1.0,'w'),(.82,'p1'),(.64,'p2'),(.46,'r1'),(.28,'r2'),(.10,'r2')):
        for x,y in even(heart(X,r),19): use('f-'+name,x,y,1.12*K(y+60),R.randint(0,71))

# ------------------------------------------------------------------ the rose hedge between the halves: taller than everybody
for name,q in (('a','#ff6f8c'),('b','#e02a4f'),('c','#fff0dc')):
    def ro(q=q):
        s.path('M-6 7q-10 2 -13 -5q9 -4 13 5ZM6 8q9 5 14 -1q-7 -7 -14 1Z','#9be07a'); d,l=darken(q,.24),lighten(q,.42) if q!='#fff0dc' else '#ffffff'
        s.circle(0,0,11.5,q); s.path('M8.6 -7.6A11.5 11.5 0 0 1 -7.6 8.6Q5 7 8.6 -7.6Z',d); st('M-2.6 1.8a3.2 3.2 0 1 1 5 .6M5.4 -2.4a6 6 0 0 1 -7.6 8M-6.6 -3.4a7.4 7.4 0 0 1 8.4 -3.6',l if q!='#fff0dc' else '#f0b9a0',1.9)
    sym('rose-'+name,ro)
for _ in range(70):
    q=R.choice((-1,1)); X=q*(60+abs(R.gauss(0,48))); v=YH+HC/R.uniform(1/K(1000),1/K(350)); x,y=P(X,v); k=K(v)
    if abs(X)<225: s.raw(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{f1(5.5*k)}" ry="{f1(3.2*k)}" fill="{R.choice(["#ff6f8c","#ffc2cd","#e02a4f"])}" transform="rotate({R.randint(-60,60)} {x:.0f} {y:.0f})"/>')
hedge(-58,58,1012,300,205,cols=('#3aa566','#1f8458','#17714f','#0e4f49'))
L=[]
for i in range(900):                                            # roses, never two on the same spot
    v=YH+HC/R.uniform(1/K(1012),1/K(304)); X=R.uniform(-54,54); x,y=P(X,v,205)
    if all(math.hypot(x-a,y-b)>27*K(v) for a,b,_ in L): L.append((x,y,K(v)))
for i in range(300):
    x,y=R.uniform(752,848),R.uniform(818,992)
    if all(math.hypot(x-a,y-b)>31 for a,b,_ in L): L.append((x,y,1.08))
for x,y,k in sorted(L,key=lambda t:t[1]): use('rose-'+R.choice('aabbc'),x,y,1.18*k*R.uniform(.85,1.12),R.randint(-40,40))

# =================================================================== visitors, seen from behind. Local units: feet at 0,0, about 200 tall
def hd(skin,hair,hc,look,mood='smile'):
    if look<0: s.raw('<g transform="scale(-1 1)">'); hd(skin,hair,hc,1,mood); s.raw('</g>'); return
    sd=darken(skin,.2); hk=darken(hc,.3); hl=lighten(hc,.3); bk=look==0
    if hair=='afro' and not bk: s.circle(-5,-9,45,hc)
    if hair=='long' and not bk: s.path('M20 -26Q4 10 0 34Q2 52 -6 62Q-28 66 -40 54Q-38 10 -34 -4Z',hk)
    if hair=='pony' and not bk: s.path('M-20 -22Q-54 -22 -52 14Q-50 34 -40 44Q-44 18 -22 0Z',hk); s.circle(-25,-17,6,'#ff5d73')
    if hair=='bun': u=0 if bk else -14; s.circle(u,-40,15,hk); s.circle(u-3,-42,12,hc)
    if hair=='pig':
        for q in (-1,1): s.ellipse(q*37,12,13,17,hk if q>0 else hc); s.circle(q*30,-1,5.5,'#ffd34f')
    if bk: s.circle(-31,5,6.5,skin); s.circle(31,5,6.5,sd)
    s.circle(0,0,31,skin)
    if not bk:
        s.ellipse(31,4,6,5,skin); s.path('M-8 30Q18 38 28 14L10 4Z',skin); s.path('M10 31Q-14 33 -22 20Q0 24 16 16Z',sd,opacity=.55)
        s.ellipse(15,-3,4.2,6,NIGHT); s.circle(13.7,-5.2,1.6,'#ffffff'); s.ellipse(9,11,6.5,4.2,'#ff7f7f',opacity=.6)
        if mood=='smile': st('M12 16q8 7 14 -2','#5a1a2e',3.8)
        elif mood=='open': s.path('M11 14h15q0 11 -8 11t-7 -11Z','#5a1a2e')
        elif mood=='doubt': st('M13 19q6 -4 12 0','#5a1a2e',3.8); st('M8 -15q7 -6 14 -1',darken(hc,.2),3.4)
        s.circle(-10,5,6.8,sd); s.circle(-11,4,5,skin)
    if hair=='afro':
        if bk: s.circle(0,-9,43,hc); s.path('M10 -51A43 43 0 0 1 14 31Q36 -8 10 -51Z',hk)
        else: s.path('M28 -20Q18 -12 4 -14Q0 -6 -9 -5Q-14 0 -15 10L-22 26Q-46 16 -46 -12Q-40 -50 -2 -52Q34 -50 28 -20Z',hc)
        st('M-34 -24a34 34 0 0 1 17 -18',hl,6)
    elif hair=='bald':
        if bk: s.path('M-32 0Q-31 22 -17 27Q0 31 17 27Q31 22 32 0Q20 13 0 13Q-20 13 -32 0Z',hc); s.path('M12 29Q31 22 32 0Q27 7 18 10Q20 20 12 29Z',darken(hc,.15))
        else: s.path('M-31 0Q-33 20 -20 27L-15 10Q-14 2 -18 -4Q-26 -6 -31 0Z',hc)
        st('M-19 -15a24 24 0 0 1 12 -10',lighten(skin,.5),5)
    elif hair in ('bob','long'):
        e=(26,34) if hair=='bob' else (58,66)
        if bk: s.path(f'M-34 0A34 34 0 1 1 34 0L37 {e[0]}Q20 {e[1]} 0 {e[1]-1}Q-20 {e[1]} -37 {e[0]}Z',hc); s.path(f'M8 -33A34 34 0 0 1 34 0L37 {e[0]}Q24 {e[1]} 10 {e[1]-1}Q26 4 8 -33Z',hk)
        else: s.path('M27 -21Q16 -10 2 -14Q-1 6 -4 30Q-22 34 -36 26Q-38 6 -34 -4A34 34 0 0 1 27 -21Z' if hair=='bob' else 'M27 -21Q16 -10 2 -14Q-3 14 -9 34Q-12 52 -14 61Q-30 62 -39 54Q-38 10 -34 -4A34 34 0 0 1 27 -21Z',hc)
        st('M-21 -14a26 26 0 0 1 13 -11',hl,5.5)
    else:
        if bk: s.path('M-32.5 6A34 34 0 1 1 32.5 6Q31 20 20 25Q0 31 -20 25Q-31 20 -32.5 6Z',hc); s.path('M8 -35A34 34 0 0 1 32.5 6Q31 20 20 25Q12 28 2 28.6Q28 4 8 -35Z',hk)
        else: s.path('M25 -21Q18 -11 3 -14Q0 -4 -8 -5Q-16 -2 -16 8L-20 25Q-34 18 -33 0A33 33 0 0 1 25 -21Z',hc)
        st('M-21 -16a26 26 0 0 1 13 -11',hl,5.5)
        if hair=='pony' and bk: s.path('M-10 -12Q-19 24 0 56Q19 24 10 -12Z',hk); s.path('M-10 -12Q-19 24 0 56Q6 20 2 -12Z',hl); s.rect(-10,-17,20,10,'#ff5d73',r=4)
    if hair=='beanie': q='#e8486b'; s.raw(f'<g transform="translate({0 if bk else -3} {0 if bk else -11})">'); s.path('M-35 -4C-36 -48 36 -48 35 -4Z',q); s.path('M10 -36C30 -32 36 -18 35 -4H16Q22 -20 10 -36Z',darken(q,.25)); s.rect(-38,-12,76,16,lighten(q,.35),r=8); s.circle(0,-40,11,CREAM); s.raw('</g>')
    if hair=='sunhat': q='#ffe2a3'; s.ellipse(0,-7,57,18,darken(q,.22)); s.ellipse(0,-10,57,17,q); s.path('M-30 -12C-32 -50 32 -50 30 -12Q0 -2 -30 -12Z',q); s.path('M10 -39C28 -36 31 -26 30 -12Q22 -8 12 -7Q20 -24 10 -39Z',darken(q,.18)); s.path('M-31 -20Q0 -9 31 -20L30 -10Q0 0 -30 -10Z','#e8486b')
    if hair=='cap':
        q='#17a3a3'
        if bk: s.path('M-34 -2C-36 -48 36 -48 34 -2Q0 8 -34 -2Z',q); s.path('M10 -36C30 -32 36 -18 34 -2Q26 1 14 3Q22 -20 10 -36Z',darken(q,.25)); s.path('M-13 -2a13 11 0 0 1 26 0Z',hc); s.circle(0,-36,4.5,'#ffd34f')
        else: s.path('M-34 -4C-36 -48 32 -48 32 -8Q0 2 -34 -4Z',q); s.path('M20 -16Q46 -18 54 -6Q36 -2 18 -4Z',darken(q,.25)); s.circle(-1,-37,4.5,'#ffd34f')
def walker(x,y,H,skin,hair,hc,top,bot,shoe='#4a2238',look=0,kind='pants',arms=(0,0),acc=(),step=1,mood='smile',stripe=None):
    """arms, left and right: 0 swing, 1 raised, 2 on hip, 3 shrug. look: 0 back of the head, 1 or -1 face turned right or left"""
    k=H/200; sd=darken(skin,.2); td=darken(top,.26); bd=darken(bot,.26); s.ellipse(x+18*k,y+1*k,46*k,10*k,'#7a2440',opacity=.34)
    with s.at(x,y,round(k,3)):
        if 'chair' in acc:
            for q in (-1,1): s.rect(q*42-8,-84,16,84,'#3a1f38',r=8); s.rect(q*42-4,-78,8,72,'#8a6a88',r=4)
            s.rect(-38,-60,76,34,'#2c5fb8',r=8); s.rect(-30,-34,60,10,'#3a1f38',r=5)
            for q in (-1,1): s.circle(q*20,-8,8,'#3a1f38')
        else:
            a,b=(-1,1) if step>0 else (1,-1); leg,lgd=(bot,bd) if kind=='pants' else (skin,sd)
            s.path(f'M{a*2} -72L{a*24} -72L{a*22} -8H{a*4}Z',leg if a<0 else lgd); s.path(f'M{a*2} -4Q{a*2} -17 {a*13} -17Q{a*25} -17 {a*25} -4Q{a*25} 2 {a*13} 2Q{a*2} 2 {a*2} -4Z',shoe)
            s.path(f'M{b*2} -72L{b*24} -72L{b*23} -36Q{b*20} -28 {b*12} -28Q{b*4} -30 {b*3} -38Z',leg if b<0 else lgd); s.ellipse(b*13,-22,11,14,shoe); s.ellipse(b*13,-20,8,10.5,'#ffe9c9')
            if kind=='shorts': s.path('M-27 -80H27L27 -44H2L0 -56L-2 -44H-27Z',bot); s.path('M8 -80H27V-44H4Z',bd)
            if kind=='skirt': s.path('M-28 -84H28L41 -38Q0 -28 -41 -38Z',bot); s.path('M8 -84H28L41 -38Q28 -33 12 -32Z',bd)
            if kind=='dress': s.path('M-30 -90H30L43 -36Q0 -25 -43 -36Z',top); s.path('M8 -90H30L43 -36Q28 -31 12 -29Z',td)
        def arm(q,m):
            c1,c2=(top if q<0 else td),(skin if q<0 else sd)
            d,hx,hy={0:(f'M{q*30} -121Q{q*46} -100 {q*42} -76',q*42,-70),1:(f'M{q*28} -121Q{q*54} -128 {q*50} -160',q*50,-168),2:(f'M{q*30} -121Q{q*60} -94 {q*34} -78',q*31,-76),3:(f'M{q*30} -119Q{q*48} -84 {q*62} -108',q*66,-114)}[m]
            s.circle(hx,hy,9,c2); st(d,c1,17)
        for q in (1,-1):
            if arms[(q+1)//2]!=1: arm(q,arms[(q+1)//2])
        s.rect(-9,-146,18,18,sd,r=4)
        s.path('M-22 -136Q-37 -134 -37 -118L-31 -66H31L37 -118Q37 -134 22 -136Q0 -128 -22 -136Z',top); s.path('M12 -133Q18 -135 22 -136Q37 -134 37 -118L31 -66H10Q24 -98 12 -133Z',td)
        if stripe: s.path('M-35.5 -112H35.5L34.5 -102H-34.5ZM-33.5 -92H33.5L32.4 -82H-32.4Z',stripe)
        if 'back' in acc: s.rect(-25,-128,50,56,'#a8421f',r=14); s.rect(-25,-128,44,54,'#ff8f3f',r=14); s.rect(-16,-102,28,24,'#ffb56b',r=7); st('M-14 -120h20','#ffd9a8',5)
        if 'back2' in acc: s.rect(-23,-126,46,52,'#123c5c',r=14); s.rect(-23,-126,40,50,'#2f86d8',r=14); s.rect(-15,-102,25,22,'#7fc0f5',r=7)
        if 'scarf' in acc: s.path('M-26 -138Q0 -122 26 -138L28 -126Q0 -110 -28 -126Z','#ffd34f'); s.path('M8 -124L24 -128L28 -92L14 -90Z','#e0a02c')
        for q in (-1,1):
            if arms[(q+1)//2]==1: arm(q,1)
        if 'chair' in acc: s.path('M-38 -96H38V-52Q0 -44 -38 -52Z','#2c5fb8'); s.path('M12 -96H38V-52Q26 -49 12 -48Z','#1f468c'); s.line(-38,-98,-50,-100,'#3a1f38',9); s.line(38,-98,50,-100,'#3a1f38',9)
        if 'cane' in acc: st('M-40 -70Q-40 -86 -52 -84Q-62 -82 -60 -72V0','#7a3a1e',7)
        with s.at(0,-168): hd(skin,hair,hc,look,mood)

A,B_,C_,D_,E_=SKIN; BLK='#2a1420'
def butterfly(x,y,k,col,rot):
    with s.at(x,y,k,rot):
        for q in (-1,1): s.path(f'M0 0C{q*6} -16 {q*22} -18 {q*20} -6C{q*20} 2 {q*10} 5 0 3Z',col if q<0 else darken(col,.18)); s.path(f'M0 2C{q*8} 3 {q*16} 6 {q*13} 13C{q*10} 18 {q*2} 13 0 5Z',lighten(col,.35) if q<0 else col)
        st('M0 -4V9',INK,3.4)
butterfly(566,528,1.05,'#8b5cf6',18); butterfly(384,520,.95,'#ffffff',-20); butterfly(1046,566,1.0,'#ffd34f',14); butterfly(1212,500,.9,'#ff8fa6',-12)
LEFT_OTHER =[(-690,905,dict(skin=D_,hair='afro',hc=BLK,top='#ffffff',bot='#2f6fd0',stripe='#e8486b')),(-652,806,dict(skin=B_,hair='bald',hc='#f4eee6',top='#8b5cf6',bot='#33405f',look=1,acc=('cane',),mood='doubt')),
  (-732,726,dict(skin=C_,hair='pony',hc=BLK,top='#17a3a3',bot='#fff4e4',kind='dress',step=-1)),(-640,602,dict(skin=E_,hair='short',hc='#8a3a1c',top='#ffd34f',bot='#33405f',acc=('back2',),step=-1)),
  (-728,622,dict(skin=A,hair='sunhat',hc=BLK,top='#2f6fd0',bot='#ffffff',kind='dress')),(-640,482,dict(skin=B_,hair='beanie',hc='#6b3a1f',top='#fff4e4',bot='#4a3a7a',look=1,mood='doubt',step=-1))]
LEFT_GOLD  =[(-196,592,dict(skin=A,hair='bun',hc=BLK,top='#8b5cf6',bot='#e8486b',look=-1,kind='skirt')),(-112,508,dict(skin=E_,hair='cap',hc='#5a2a1a',top='#e8486b',bot='#2f6fd0',kind='shorts',arms=(1,0),step=-1))]
RIGHT_OTHER=[(128,900,dict(skin=E_,hair='long',hc='#b8552b',top='#fff4e4',bot='#17a3a3',kind='skirt')),(206,790,dict(skin=A,hair='short',hc='#1f1420',top='#ffd34f',bot='#4a3a7a',look=1,arms=(3,3),mood='doubt',step=-1)),
  (112,690,dict(skin=B_,hair='bob',hc='#d8d2dc',top='#2f6fd0',bot='#33405f')),(200,580,dict(skin=C_,hair='pig',hc=BLK,top='#ffffff',bot='#8b5cf6',kind='skirt',step=-1))]
RIGHT_GOLD =[(716,592,dict(skin=C_,hair='short',hc=BLK,top='#17a3a3',bot='#2c5fb8',look=-1,acc=('chair',),mood='open')),(622,552,dict(skin=B_,hair='pony',hc='#c9702a',top='#e8486b',bot='#33405f',acc=('back2',))),
  (724,470,dict(skin=D_,hair='bob',hc='#1f1420',top='#ffffff',bot='#8b5cf6',kind='dress')),(634,436,dict(skin=A,hair='afro',hc='#3a1a12',top='#2f6fd0',bot='#fff4e4',arms=(0,1)))]
assert len(LEFT_OTHER)+len(LEFT_GOLD)==8==len(RIGHT_OTHER)+len(RIGHT_GOLD) and (len(LEFT_GOLD),len(RIGHT_GOLD))==(2,4)
for X,v,k in sorted(LEFT_OTHER+LEFT_GOLD+RIGHT_OTHER+RIGHT_GOLD,key=lambda t:t[1]): x,y=P(X,v); walker(x,y,160*K(v),**k)

# =================================================================== the guides: the same pose, the same hat, the same sign. Only the badge differs
def badge(x,y,r,pct):
    a0=pi/2
    for q,col in ((-1,'#0d7d80'),(1,'#0a6268')): s.poly([(x+q*4,y+r*.5),(x+q*r*.74,y+r*.5),(x+q*r*.80,y+r*1.24),(x+q*r*.5,y+r*1.07),(x+q*r*.2,y+r*1.26)],col)
    s.circle(x+5,y+8,r*1.06,NIGHT,opacity=.25); n=18
    for i in range(n): a=2*pi*i/n; s.circle(x+r*.9*cos(a),y+r*.9*sin(a),r*.185,'#17a3a3' if i%2 else '#12898c')
    s.circle(x,y,r*.92,'#12898c'); s.circle(x,y,r*.82,'#ffffff'); q=r*.735; a=2*pi*pct/100
    s.circle(x,y,q,'none',stroke='#f3cdb0',sw=f1(r*.125)); s.path(f'M{f1(x)} {f1(y-q)}A{f1(q)} {f1(q)} 0 {int(a>pi)} 1 {f1(x+q*sin(a))} {f1(y-q*cos(a))}',stroke='#e8486b',sw=f1(r*.125))
    s.label(x,y-r*.325,'Score',size=r*.355,color=INK,weight=700); s.label(x,y+r*.155,f'{pct}%',size=r*.58,color=INK,weight=900)      # laid out like the boards behind: score, then number
def sign(x,y,k,rot):
    """arrow board on a stick; x,y = where the hand grips the stick"""
    with s.at(x,y,k,rot):
        s.rect(-7,-60,14,104,'#8a4a24',r=6); s.rect(-7,-60,5,104,'#c98348',r=3)
        d='M-62 -128H92V-150L160 -84L92 -18V-40H-62Q-72 -40 -72 -50V-118Q-72 -128 -62 -128Z'
        s.raw('<g transform="translate(7 11)">'); s.path(d,NIGHT,NIGHT,10,opacity=.25); s.raw('</g>'); s.path(d,CREAM,CREAM,14); s.path(d,'#0d7078'); s.path('M92 -18V-40H-62Q-72 -40 -72 -50V-56H92L104 -84H160Z','#0a5a62'); st('M-60 -106V-116H-20','#5cc7c4',6)
        s.label(26,-85,'This way',size=43,color='#ffffff',weight=800)
def helmet(x,y,z):
    with s.at(x,y,z/200):
        s.ellipse(0,-96,124,21,'#a8703a'); s.ellipse(0,-101,124,19,'#ecc584'); s.path('M40 -83A124 19 0 0 0 96 -89A124 19 0 0 0 124 -101Q100 -92 30 -88Z','#c99a58'); st('M-108 -106Q-88 -114 -72 -116','#fff0cf',5)
        s.path('M-70 -106C-76 -184 76 -184 70 -106Q0 -90 -70 -106Z','#ffe2ae'); s.path('M14 -164C60 -156 74 -132 70 -106Q52 -101 34 -99C46 -124 38 -148 14 -164Z','#dfb473'); st('M-3 -162Q-14 -140 -12 -114','#edc88b',4); st('M-52 -128Q-48 -148 -30 -156','#ffffff',7); s.rect(-9,-171,18,9,'#c99a58',r=4)
        s.path('M-71 -124Q0 -106 71 -124L70 -103Q0 -87 -70 -103Z','#17a3a3'); s.path('M36 -115Q56 -118 71 -124L70 -103Q52 -98 34 -96Z','#0d747a'); s.path('M-58 -112q-16 -12 -22 0q10 10 22 0ZM-34 -108q14 -14 22 -4q-8 12 -22 4Z','#8bd86a'); use('f-w',-45,-110,1.55)
def guide(x,y,z,col,shoe,pct):
    bx,by,r=x-.425*z,y+.455*z,.375*z; g=(bx-r*.95,by-r*.40); s.arm(x-.46*z,y+.08*z,x-.86*z,y+.10*z,*g,z,col)
    s.chip(x,y,z,arms=False,mood='joy',color=col,shoes=shoe,look=(3,0)); helmet(x,y,z); u,w=x+.79*z,y+.11*z
    badge(bx,by,r,pct); s.glove(*g,z); sign(u,w,.95*z/235,-13); s.arm(x+.46*z,y+.08*z,x+.60*z,y+.32*z,u,w,z,col); s.glove(u,w,z)
guide(396,752,235,'#ffd34f','#6b3fd0',60); guide(396+SH*K(960),752,235,'#e8486b','#6b3fd0',95)
s.save('/home/user/sky-book/art/purdue-yin-1.svg')
