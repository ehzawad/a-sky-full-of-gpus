import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('chicago-li-1','orchid',title='A fleet on stretchy ropes around one shared AI',desc='Seen from high above, five sailboats with phones as sailors fan out from a giant orange buoy marked Shared AI. Each is tied to it by a springy rope. Chip stands on the buoy and blows a horn, and every boat flies a green check flag, even the slow one that is still close to the buoy.')
c=s.c; INK=c.ink; R=random.Random(7)
CREAM,GOLD='#fff1dc','#ffc21f'
OR,ORD,ORL='#ff7a1f','#d24a16','#ffa552'
# ================================================================= camera: verticals stay vertical, the horizon is at HOR
HOR,F,HC,CX0=150,1150,2.75,800
def P(X,Z,h=0): return (CX0+F*X/Z, HOR+F*(HC-h)/Z)
def world(sx,sy): Z=F*HC/(sy-HOR); return (sx-CX0)*Z/F, Z
def D(L,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in L)+('Z' if close else '')
def bez(p,q,r,t): return tuple((1-t)**2*a+2*t*(1-t)*b+t*t*c_ for a,b,c_ in zip(p,q,r))
def cub(p,q,r,u,t): return tuple((1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c_+t**3*d for a,b,c_,d in zip(p,q,r,u))
def taper(L,mid,p=.7):
    """ribbon along the points L, thin at both ends"""
    n=len(L); A,B=[],[]
    for i,(x,y) in enumerate(L):
        (xa,ya),(xb,yb)=L[max(0,i-1)],L[min(n-1,i+1)]; q=math.hypot(xb-xa,yb-ya) or 1; nx,ny=-(yb-ya)/q,(xb-xa)/q; w=mid*math.sin(math.pi*(.03+.94*i/(n-1)))**p
        A.append((x+nx*w,y+ny*w)); B.append((x-nx*w,y-ny*w))
    return D(A+B[::-1])

# ================================================================= sky and far shore
s.rect(-2,-2,1604,HOR+30,s.grad('#6d1798','#b534bd','#f07fd6','#ffc9e6'))
SX,SY=112,80
cl=s.clip(f'<rect x="-2" y="-2" width="1604" height="{HOR+4}"/>'); d=''
for k in range(22):
    a,b=2*math.pi*(k+.21)/22,2*math.pi*(k+.71)/22; d+=f'M{SX} {SY}L{f1(SX+1700*math.cos(a))} {f1(SY+1700*math.sin(a))}L{f1(SX+1700*math.cos(b))} {f1(SY+1700*math.sin(b))}Z'
s.raw(f'<path d="{d}" fill="#ffe9b0" opacity=".17" clip-path="{cl}"/>')
s.circle(SX,SY,96,'#ffd98a',opacity=.25); s.circle(SX,SY,72,'#ffd98a',opacity=.38); s.circle(SX,SY,50,'#ffe9a8')
def bars_cloud(x,y,k,col,sh):
    for dx,dy,w,q in ((14,22,150,sh),(-40,11,200,col),(26,0,120,col)): s.rect(x+dx*k-w*k/2,y+dy*k,w*k,12*k,q,r=6*k)
for x,y,k,a,b in ((262,34,.8,'#ffc4e6','#d667c9'),(700,22,.8,'#ffc4e6','#d667c9'),(1240,30,1.15,'#ffc4e6','#c95ac2'),(1420,78,.75,'#ffd6ee','#e07ed2')): bars_cloud(x,y,k,a,b)

# ================================================================= the sea: paper-cut layers from pink sunset to turquoise
STOP=[(150,'#ffb0de'),(215,'#e88be0'),(330,'#b765e4'),(480,'#7b5ce8'),(640,'#4a6eea'),(800,'#2e93ea'),(1000,'#27c0ea')]
def seacol(y):
    for (a,p),(b,q) in zip(STOP,STOP[1:]):
        if y<=b: return mix(p,q,max(0,(y-a)/(b-a)))
    return STOP[-1][1]
s.rect(-2,HOR,1604,60,seacol(155))
E_=[166,186,211,242,280,326,381,446,522,610,712,830,960]
for i,y in enumerate(E_):
    A=1.8+(y-150)*.017; Lw=30+(y-150)*.30; x=-R.uniform(0,Lw); d=f'M{f1(x)} {f1(y)}'
    while x<1604:
        w=Lw*R.uniform(.8,1.2); d+=f'Q{f1(x+w/2)} {f1(y+A*2.1)} {f1(x+w)} {f1(y)}'; x+=w
    q=seacol(y+((E_+[1010])[i+1]-y)*.5); s.path(d+'V1004H-260Z',q); s.path(d,stroke=lighten(q,.30),sw=round(2.2+(y-150)*.0058,1))
def crest(x,y,w,q):                                   # one small wave
    h=w*.17; s.path(f'M{f1(x-w/2)} {f1(y)}Q{f1(x)} {f1(y-h*1.9)} {f1(x+w/2)} {f1(y)}Q{f1(x)} {f1(y-h*.75)} {f1(x-w/2)} {f1(y)}Z',q)
y=172
while y<1000:
    w=14+(y-150)*.085; x=R.uniform(0,w*5)
    while x<1600: crest(x,y+R.uniform(-.3,.3)*w,w*R.uniform(.75,1.25),mix(seacol(y),'#ffffff',R.choice((.24,.34,.42)))); x+=w*R.uniform(4.5,9)
    y+=9+(y-150)*.062
for j in range(28):                                   # sun glitter
    y=158+j*7+j*j*.16; w=(100-j*2.2)*R.uniform(.45,1); s.rect(SX-w/2+R.uniform(-1,1)*(14+j*1.4),y,w,3.4+j*.15,R.choice(('#fff0c2','#ffe3b0','#ffd3dd')),r=2.5)
# headlands, a village and a lighthouse
def land(xs,ys,col,edge): d=D(list(zip(xs,ys)),False); s.path(d+f'V{HOR+8}H{xs[0]}Z',col); s.path(d,stroke=edge,sw=4)
def smooth(a,b,n,f): xs=[a+(b-a)*i/n for i in range(n+1)]; return xs,[f((x-a)/(b-a)) for x in xs]
xs,ys=smooth(-10,600,40,lambda t:HOR+8-(43*(1-t)**.8+10*math.sin(t*9)*(1-t)+6*math.sin(t*23)*(1-t))); land(xs,ys,'#c456c4','#df86d8')
hill=lambda t:HOR+8-(79*t**.75+12*math.sin(t*7+1)*t+6*math.sin(t*19)*t)
xs,ys=smooth(1060,1610,44,hill); land(xs,ys,'#b346b8','#d67bd0')
hill2=lambda t:HOR+8-(37*t**.6+7*math.sin(t*11)*t)
xs,ys=smooth(1130,1610,40,hill2); land(xs,ys,'#8f2b95','#b95abb')
def house(x,w,h,q,roof):
    y=HOR+9-26*max(0,(x-1130)/480)**.6; s.rect(x,y-h,w,h+6,q); s.rect(x+w*.68,y-h,w*.32,h+6,darken(q,.2)); s.poly([(x-3,y-h+1),(x+w/2,y-h-w*.5),(x+w+3,y-h+1)],roof)
    s.rect(x+w*.16,y-h+6,w*.2,7,'#ffe28a',r=1); s.rect(x+w*.46,y-h+6,w*.2,7,'#ffe28a',r=1)
for a in ((1226,26,20,'#fff1dc','#ff7a1f'),(1256,22,30,'#6be08a','#27808f'),(1282,30,22,'#ffd0e8','#e8348f'),(1316,24,34,'#27c7e8','#3d0f4d'),(1344,30,24,'#ffe28a','#d24a16'),(1378,24,32,'#fff1dc','#e8348f'),(1406,32,22,'#ff9a7a','#8a1fa8')): house(*a)
lx,ly=1518,116
s.poly([(lx-19,ly+22),(lx-12,ly-70),(lx+12,ly-70),(lx+19,ly+22)],'#fff6f0'); s.poly([(lx+4,ly-70),(lx+12,ly-70),(lx+19,ly+22),(lx+6,ly+22)],'#d9c2dc')
for a,b in ((-52,-32),(-12,8)):
    f=lambda y:12+7*(y+70)/92
    s.poly([(lx-f(a),ly+a),(lx+f(a),ly+a),(lx+f(b),ly+b),(lx-f(b),ly+b)],'#ff5a5f'); s.poly([(lx+f(a)*.34,ly+a),(lx+f(a),ly+a),(lx+f(b),ly+b),(lx+f(b)*.34,ly+b)],'#c43458')
s.rect(lx-17,ly-76,34,7,INK,r=3); s.rect(lx-9,ly-92,18,17,'#ffe28a'); s.poly([(lx-14,ly-91),(lx,ly-103),(lx+14,ly-91)],'#ff5a5f')

# ================================================================= the sign of the shared AI: a little net of dots
def emblem(r=100,ring='#ffffff'):
    k=r/100; s.circle(0,0,100*k,ring); pos=[[(-54,-30),(-54,30)],[(0,-54),(0,0),(0,54)],[(54,-30),(54,30)]]
    s.path(''.join(f'M{f1(a*k)} {f1(b*k)}L{f1(p*k)} {f1(q*k)}' for A,B in zip(pos,pos[1:]) for a,b in A for p,q in B),stroke='#8f2b95',sw=round(7*k,1))
    for L,q in zip(pos,('#12a9d0','#ff7a1f','#e8348f')):
        for a,b in L: s.circle(a*k,b*k,17*k,q)

# ================================================================= ropes: a springy coil. The slack rope of the slow boat gets fewer turns, so that each one can be seen
def coil(p0,p1,r0,r1,sag,w0,w1,turns=12,col='#ffe14d',back='#e8901c',edge='#7a2a12'):
    """p0 at the buoy, p1 at the boat; r = coil radius and w = cord width at both ends"""
    (x0,y0),(x1,y1)=p0,p1; L=math.hypot(x1-x0,y1-y0); tx,ty=(x1-x0)/L,(y1-y0)/L; nx,ny=(-ty,tx)
    if ny>0: nx,ny=-nx,-ny
    u=24; n=turns*u; Q=[]
    for i in range(n+1):
        t=i/n; r=(r0+(r1-r0)*t)*min(1,10*t,10*(1-t)); a=2*math.pi*turns*t; bx,by=x0+(x1-x0)*t,y0+(y1-y0)*t+sag*4*t*(1-t)
        Q.append((bx+nx*r*math.cos(a)+tx*r*.62*math.sin(a),by+ny*r*math.cos(a)+ty*r*.62*math.sin(a)))
    z=lambda i:w0+(w1-w0)*i/n; h=u//2
    for j in range(turns): s.path(D(Q[j*u:j*u+u+1],False),stroke=edge,sw=round(z(j*u+h)*1.85,1))          # the dark edge of the whole coil
    for j in range(turns): i=j*u+h; s.path(D(Q[i:i+h+1],False),stroke=back,sw=round(z(i),1))              # far half of each turn
    for j in range(turns): i=j*u; s.path(D(Q[i+3:i+h-2],False),stroke=edge,sw=round(z(i)*1.85,1),cap='butt'); s.path(D(Q[i:i+h+1],False),stroke=col,sw=round(z(i),1))   # near half
    for (x,y),w in ((p0,w0),(p1,w1)): s.circle(x,y,w*1.25,edge); s.circle(x,y,w*.75,'#ffe9a8')

# ================================================================= one boat
def phone(x,y,H,col,shade,fl,mood):
    """a phone with a face that puffs at its own sail; x,y = bottom centre"""
    with s.at(x,y,H/110,3,fl):
        s.rect(-35,-110,62,110,shade,r=14); s.rect(-29,-110,62,110,col,r=14); s.path('M-23 -84V-94a10 10 0 0 1 10 -10',stroke=lighten(col,.6),sw=3); s.rect(-24,-105,52,100,'#2b1650',r=10); s.rect(-21,-102,46,94,'#fff1fb',r=8); s.path('M25 -60V-16a8 8 0 0 1 -8 8H-13a8 8 0 0 1 -7 -4C4 -10 21 -28 25 -60Z','#e9cdf0'); s.rect(-7,-98,18,5.5,'#2b1650',r=2.7)
        e=NIGHT
        if mood=='slow':
            for cx in (-4,17): s.ellipse(cx,-65,5.4,7.6,e); s.circle(cx-1.2,-62,1.9,'#ffffff'); s.path(f'M{cx-7.5} -65.5a7.5 9 0 0 1 15 0Z','#dcb8ea'); s.line(cx-7,-65.5,cx+7,-65.5,e,2.8)
            s.rect(-17,-90,20,10,'#2b1650',r=2.5); s.rect(3.5,-87.4,2.6,4.8,'#2b1650',r=1); s.rect(-15,-88,5,6,'#ff3b5c',r=1)
        elif mood=='shut': s.path('M-11 -66q7 8 14 0M10 -66q7 8 13 0',stroke=e,sw=3.4); s.path('M-10 -79q6 -4 11 -1M11 -80q6 -3 11 1',stroke=e,sw=2.6)
        else:
            for cx in (-4,17): s.ellipse(cx,-66,5.6,8.4,e); s.circle(cx-1,-69.4,2.3,'#ffffff')
            s.path('M-11 -80q6 -5 12 -2M11 -82q6 -3 12 2' if mood=='wide' else 'M-11 -81l12 4M23 -81l-11 4',stroke=e,sw=2.8)
        s.circle(-6,-45,8.6,'#ff8fbd'); s.circle(21,-45,7,'#ff8fbd'); s.path('M-11 -48a6 6 0 0 1 5 -3.4M17 -48a5.6 5.6 0 0 1 4.2 -2.8',stroke='#ffd6e8',sw=2.4); s.ellipse(9.4,-43,4.6,5.6,'#7a1f4a')
def snail(x,y,z,fl):
    with s.at(x,y,z/100,0,fl):
        s.ellipse(2,1,56,6,'#1b0f5b',opacity=.25)
        s.path('M-54 0C-40 -14 -20 -16 0 -14C14 -16 20 -30 26 -46C30 -58 50 -58 52 -42C54 -20 46 -2 28 0Z','#ffd9a0'); s.path('M52 -42C54 -20 46 -2 28 0H-54C-20 -4 34 2 44 -44Z','#f0b06a')
        s.line(34,-52,30,-74,'#ffd9a0',6); s.line(45,-52,50,-74,'#ffd9a0',6); s.circle(30,-76,7,'#ffffff'); s.circle(50,-76,7,'#ffffff'); s.circle(32,-76,3.6,NIGHT); s.circle(52,-76,3.6,NIGHT)
        s.path('M38 -36q6 5 12 0',stroke='#7a3a1e',sw=3.4); s.circle(35,-40,3.6,'#ff8fbd')
        s.circle(-10,-36,34,'#8a4be0'); s.path('M22 -48A34 34 0 1 1 -42 -24C-24 -2 14 -10 22 -48Z','#6530b0'); s.path('M-10 -36a7 7 0 0 1 14 2a13 13 0 0 1 -26 2a20 20 0 0 1 38 -6',stroke='#ffe14d',sw=5)
def boat(sx,sy,th,col,shade,data,m=1.0,mood='wide'):
    slow=mood=='slow'
    X0,Z0=world(sx,sy); a=math.radians(th); dx,dz=math.cos(a),math.sin(a); nx,nz=-dz,dx; k=F/Z0*m; fl=dx<0
    B=lambda x,y,h: P(X0+(x*dx+y*nx)*m, Z0+(x*dz+y*nz)*m, h*m)
    near=-1 if nz>0 else 1; T_=[j/16 for j in range(17)]; water=seacol(sy)
    deck=lambda sg:[B(*cub((-.74,.19*sg,.33),(-.36,.32*sg,.26),(.25,.32*sg,.26),(.84,0,.45),t)) for t in T_]
    wl=lambda sg,g=1,o=(0,0):[B(*[v+w for v,w in zip(cub((-.64*g,.15*sg*g,0),(-.32*g,.25*sg*g,0),(.24*g,.25*sg*g,0),(.64*g,0,0),t),(o[0],o[1],0))]) for t in T_]
    dn,df,wn,wf=deck(near),deck(-near),wl(near),wl(-near); blend=lambda A,C,q:[(x+(u-x)*q,y+(v-y)*q) for (x,y),(u,v) in zip(A,C)]
    ox=-.05 if fl else .05; s.path(D(wl(near,1.16,(ox,near*.10))+wl(-near,1.1,(ox,0))[::-1]),mix(water,'#1b0f5b',.42))      # shadow to the right, away from the sun, then foam
    s.path(D(wl(near,1.12)+wl(-near,1.12)[::-1]),mix(water,'#ffffff',.72))
    s.path(D(df+wf[::-1]),ORD); s.path(D(dn+wn[::-1]),OR); s.path(D(blend(dn,wn,.30)+blend(dn,wn,.56)[::-1]),CREAM); s.path(D(blend(dn,wn,.80)+wn[::-1]),ORD)
    if dz>0: tr=[dn[0],df[0],wf[0],wn[0]]; q=lambda A,C,t:(A[0]+(C[0]-A[0])*t,A[1]+(C[1]-A[1])*t); s.path(D(tr),ORD); s.path(D([q(tr[0],tr[3],.30),q(tr[1],tr[2],.30),q(tr[1],tr[2],.56),q(tr[0],tr[3],.56)]),'#e8cfae')
    s.path(D(dn+df[::-1]),'#ffe0ad')
    for q in (.25,.5,.75): s.path(D(blend(dn,df,q)[1:-1],False),stroke='#f2bf7d',sw=round(max(1.6,.012*k),1))
    s.path(D(df,False),stroke='#fff6e4',sw=round(.03*k,1)); s.path(D(dn,False),stroke='#ffc98a',sw=round(.03*k,1))
    hole=lambda sg:[B(-.45+.27*math.cos(math.pi*(1-t)),.155*sg*math.sin(math.pi*t),.29) for t in T_]
    s.path(D(hole(near)+hole(-near)[::-1]),'#8a3a1c')
    hn=hole(near); x,y=B(-.47,0,.17); cp=s.clip(f'<path d="{D([(hn[0][0]-(.2*k if hn[0][0]<hn[-1][0] else -.2*k),hn[0][1])]+hn+[(hn[-1][0]+(.2*k if hn[0][0]<hn[-1][0] else -.2*k),hn[-1][1]),(hn[-1][0]+(.2*k if hn[0][0]<hn[-1][0] else -.2*k),y-2*k),(hn[0][0]-(.2*k if hn[0][0]<hn[-1][0] else -.2*k),y-2*k)])}"/>'); s.raw(f'<g clip-path="{cp}">'); phone(x,y,.84*k,col,shade,fl,mood); s.raw('</g>'); s.path(D(hn,False),stroke='#ffb765',sw=round(.055*k,1))
    # mast and sail; the slow boat has its sail only part of the way up
    top=1.72 if not slow else 1.52; mx=.08; q0=B(mx,0,.27); q1=B(mx,0,top); s.line(*q0,*q1,'#7a3a1e',round(.05*k,1)); s.line(q0[0]-.012*k,q0[1],q1[0]-.012*k,q1[1],'#c47a42',round(.018*k,1))
    hz=1.60 if not slow else 1.14; e=(hz-.56)/1.04; w_=1 if not slow else .86; Hh=(mx+.02,0,hz)
    luff=lambda u,n=20:[B(*cub(Hh,(mx+.02+(.30+.25*u)*w_,0,.56+1.00*e),(mx+.02+(.30+.68*u)*w_,0,.56+.46*e),(mx+.02+.70*u*w_,0,.56),t/n)) for t in range(n+1)]
    s.path(D(luff(0)+luff(1)[::-1]),col); s.path(D(luff(.80)+luff(1)[::-1]),shade); s.path(D(luff(0)+luff(.12)[::-1]),lighten(col,.45))
    G=[luff(u/8) for u in range(9)]
    for t in (3,17): s.path(D([g[t] for g in G],False),stroke=shade,sw=round(max(1.8,.014*k),1))
    ex,eh=mx+.02+.46*w_,.56+.46*e; o=B(ex,0,eh); u=B(ex+.01,0,eh); v=B(ex,0,eh-.01); g=.0021 if not slow else .0017; sg=-1 if fl else 1
    s.raw(f'<g transform="matrix({(u[0]-o[0])*100*g*sg:.4f} {(u[1]-o[1])*100*g*sg:.4f} {(v[0]-o[0])*100*g:.4f} {(v[1]-o[1])*100*g:.4f} {o[0]:.1f} {o[1]:.1f})">'); emblem(100); s.raw('</g>')
    if slow: s.line(*B(mx,0,hz),*B(mx,0,top-.04),'#fff6e4',round(.018*k,1))
    # check flag at the masthead
    x,y=B(mx,0,top); z=max(k,158)
    with s.at(x,y,z/100,0,fl):
        s.circle(0,0,4.6,GOLD); fd='M2 -1C12 -8 24 6 40 -2V24C24 32 12 18 2 25Z'; s.path(fd,'#ffffff',stroke='#ffffff',sw=5); s.path(fd,'#12a356'); s.path('M40 -2V24C32 28 26 27 20 25C32 20 36 10 36 -.6Z','#0b7f42')
    fx=x+(-1 if fl else 1)*z*.21; s.path(f'M{f1(fx-z*.085)} {f1(y+z*.115)}L{f1(fx-z*.02)} {f1(y+z*.175)}L{f1(fx+z*.095)} {f1(y+z*.045)}',stroke='#ffffff',sw=round(z*.048,1))
    # wind made of the phone's own data
    def gust(p,q,r,u,rad,up,w):
        L=[cub(p,q,r,u,t/16) for t in range(17)]; ax,ay=u[0]-r[0],u[1]-r[1]; a0=math.atan2(ay,ax); sg=1 if up else -1; cx_,cy_=u[0]-math.sin(a0)*rad*sg,u[1]+math.cos(a0)*rad*sg
        for j in range(1,18): a=a0-math.pi/2*sg+sg*j/17*math.pi*1.55; rr=rad*(1-.42*j/17); L.append((cx_+rr*math.cos(a),cy_+rr*math.sin(a)))
        s.path(taper([B(x,0,h) for x,h in L],w*k,.55),'#ffffff')
    if not slow: gust((-.19,.60),(-.13,.92),(.0,1.24),(.20,1.22),.055,False,.022); gust((-.17,.54),(.0,.62),(.12,.84),(.31,.86),.05,True,.022); gust((-.18,.47),(-.04,.44),(.10,.46),(.25,.58),.045,True,.018)
    else: gust((-.18,.56),(-.08,.78),(.02,.98),(.17,.96),.045,False,.018); gust((-.17,.50),(-.02,.52),(.10,.66),(.24,.68),.04,True,.018)
    for (px,ph,z,rot),t in zip(((-.09,1.00,.22,-12),(.15,1.04,.23,10),(.03,.66,.23,-6)) if not slow else ((-.08,.86,.20,-10),(.12,.74,.21,8)),data):
        x,y=B(px,0,ph); z*=k
        with s.at(x,y,1,rot*sg): s.rect(-z*.5+z*.05,-z*.5+z*.09,z,z,'#2b1060',r=z*.16,opacity=.3); s.rect(-z*.5,-z*.5,z,z,'#ffffff',r=z*.16); s.prop(t,0,0,z*.82)
    if slow: x,y=B(.46,near*.03,.31); snail(x,y,.50*k,fl)
    else:
        for px,ph,r in ((.80,.07,.030),(.88,.15,.022),(.76,.17,.016),(.93,.05,.018)): x,y=B(px,near*.03,ph); s.circle(x,y,r*k,'#ffffff')
    return dict(stern=B(-.72,0,.30),k=k,B=B)

# ================================================================= the giant buoy
BX,BY=838,785; Xb,Zb=world(BX,BY); kb=F/Zb
def ell(r,h): x,y=P(Xb,Zb,h); return x,y,r*kb,r*(HC-h)*F/Zb/Zb
def disc(r,h,col): x,y,a,b=ell(r,h); s.ellipse(x,y,a,b,col)
def frus(r1,h1,r2,h2,col,f0=-1,f1_=1):
    """front of a cone between two heights, from fraction f0 to f1_ of the width"""
    x,y1,a1,b1=ell(r1,h1); x,y2,a2,b2=ell(r2,h2); g=lambda f:math.sqrt(max(0,1-f*f)); p=lambda f,a,b,y:(x+f*a,y+g(f)*b)
    A,B_,C_,D_=p(f0,a1,b1,y1),p(f1_,a1,b1,y1),p(f1_,a2,b2,y2),p(f0,a2,b2,y2)
    s.path(f'M{f1(A[0])} {f1(A[1])}A{f1(a1)} {f1(b1)} 0 0 0 {f1(B_[0])} {f1(B_[1])}L{f1(C_[0])} {f1(C_[1])}A{f1(a2)} {f1(b2)} 0 0 1 {f1(D_[0])} {f1(D_[1])}Z',col)
def tie(b,sx,sy,sag,r0,r1,ang=None,turns=12):
    X,Z=world(sx,sy); a=math.atan2(Z-Zb,X-Xb) if ang is None else math.radians(ang); p=P(Xb+.86*math.cos(a),Zb+.86*math.sin(a),.40); g0,g1=P(Xb+1.0*math.cos(a),Zb+1.0*math.sin(a),0),b['B'](-.74,0,0); ang is None and s.path(f'M{f1(g0[0])} {f1(g0[1])}Q{f1((g0[0]+g1[0])/2)} {f1((g0[1]+g1[1])/2+sag*.5)} {f1(g1[0])} {f1(g1[1])}',stroke='#1b0f5b',sw=round(.05*b['k'],1),opacity=.20); coil(p,b['stern'],r0,r1,sag,7.5,max(3.8,b['k']*.030),turns)
    return p
# far boats first, their ropes run behind the buoy
for a in ((1150,452,28,'#27c7e8','#168fc4',('pizza','hamburger','birthday-cake'),1.28,'wide'),(408,460,152,'#6be08a','#33b87c',('musical-note','musical-notes','musical-note'),1.28,'shut'),(1440,505,8,'#ff5a5f','#cf3560',('basketball','soccer-ball','soccer-ball'),1.25,'brave')):
    b=boat(*a); tie(b,a[0],a[1],5,10,7.5)
x,y,a_,b_=ell(1.0,0); s.ellipse(x+34,y+16,a_*1.07,b_*1.05,mix(seacol(840),'#1b0f5b',.45)); s.ellipse(x,y+6,a_*1.06,b_*1.08,mix(seacol(860),'#ffffff',.75)); s.ellipse(x,y+2,a_*1.02,b_*1.03,mix(seacol(860),'#1b0f5b',.2))
SH=.50
frus(.97,0,1.0,.30,OR); frus(.97,0,1.0,.30,ORD,.34,1); frus(.97,.0,.97,.07,'#a83410'); frus(.98,.12,.99,.20,CREAM); frus(.98,.12,.99,.20,'#e3bfa4',.34,1); disc(1.0,.30,ORL); disc(.92,.30,'#ff8f36')
x,y,a_,b_=ell(.86,.32); s.ellipse(x,y,a_,b_,'#3d0f4d'); x,y,a_,b_=ell(.86,.36); s.ellipse(x,y,a_,b_,'#7b3fa0'); x,y,a_,b_=ell(.82,.36); s.ellipse(x,y,a_,b_,'#c4501a')
frus(.80,.32,.55,1.30,OR); frus(.80,.32,.55,1.30,ORD,SH,1); frus(.774,.424,.59,1.145,CREAM); frus(.774,.424,.59,1.145,'#e9c9b4',SH,1); frus(.80,.36,.774,.424,'#ffb066',-.95,-.80); frus(.59,1.145,.55,1.30,'#ffb066',-.95,-.80); frus(.774,.424,.59,1.145,'#ffffff',-.95,-.86)
for f in (-.8,-.55,-.25,.08,.4,.68,.88):
    for r,h in ((.79,.385),(.575,1.2)): x,y,a_,b_=ell(r,h); s.circle(x+f*a_,y+math.sqrt(1-f*f)*b_,5.5,'#ffd9a8' if f<SH else '#ff9a45')
frus(.68,1.30,.68,1.38,ORD); disc(.68,1.38,ORL); disc(.61,1.38,'#ffc98a')
s.label(BX,703,'Shared AI',size=66,weight=900,color=INK)
with s.at(BX,616): emblem(47)
x,y,a_,b_=ell(.66,1.38)                               # railing at the back of the platform
for f in (-.97,-.72,.72,.97): px,py=x+f*a_,y-math.sqrt(1-f*f)*b_; s.line(px,py,px,py-50,'#8f2b95',9); s.line(px-2,py,px-2,py-50,'#c96ac9',3)
s.path(f'M{f1(x-a_*.97)} {f1(y-50-.24*b_)}A{f1(a_)} {f1(b_)} 0 0 1 {f1(x+a_*.97)} {f1(y-50-.24*b_)}',stroke='#8f2b95',sw=12); s.path(f'M{f1(x-a_*.97)} {f1(y-52-.24*b_)}A{f1(a_)} {f1(b_)} 0 0 1 {f1(x+a_*.97)} {f1(y-52-.24*b_)}',stroke='#d98ad8',sw=5)

# ================================================================= Chip on top, horn at the mouth, stopwatch in the other hand
S=230; CX,CYf=P(Xb,Zb,1.38); CY=CYf+6-.825*S; K=S/200; TEAL='#27c7e8'
s.chip(CX,CY,S,arms=False,mood='wow',color=TEAL,shoes=GOLD,look=(-5,1))
with s.at(CX,CY,K):
    s.circle(-41,16,14,'#ff8fbd'); s.circle(41,16,14,'#ff8fbd'); s.path('M-50 11a10 10 0 0 1 8 -6M32 11a10 10 0 0 1 8 -6',stroke='#ffd6e8',sw=4)
    # captain's cap
    s.path('M-88 -116C-112 -176 -50 -186 0 -186S112 -176 88 -116Z','#ffffff'); s.path('M34 -184C96 -180 106 -160 88 -116H50C70 -140 66 -168 34 -184Z','#dccdf0'); s.rect(-86,-124,172,28,'#3d0f4d',r=6); s.rect(-86,-116,172,7,GOLD); s.path('M-84 -99Q0 -124 84 -99Q70 -74 0 -74T-84 -99Z','#5a1a6b'); s.path('M-60 -97Q0 -112 50 -100',stroke='#a565bd',sw=5); s.circle(0,-124,19,GOLD); s.circle(0,-124,12,'#fff3c4'); s.circle(0,-124,6,'#e8348f')
s.arm(CX-.48*S,CY+.10*S,CX-1.02*S,CY+.58*S,CX-.62*S,CY+.03*S,S,color=TEAL)
s.arm(CX+.48*S,CY+.10*S,CX+.98*S,CY+.22*S,CX+.87*S,CY-.31*S,S,color=TEAL)
HA=197                                               # the horn points left and up
with s.at(CX-3,CY+30*K,1.0,HA):
    s.path('M0 -9H150C196 -10 226 -30 252 -70V70C226 30 196 10 150 9H0Z','#ffc21f'); s.path('M0 -9H150C196 -10 226 -30 252 -70V-8C226 -4 196 -2 150 -2H0Z','#dd930c'); s.path('M20 5H150C190 6 216 18 238 44',stroke='#fff0ae',sw=6)
    s.ellipse(252,0,20,72,'#ffe28a'); s.ellipse(255,0,14,62,'#8a4a08'); s.ellipse(260,0,8,40,'#5a2606'); s.rect(-8,-14,20,28,'#ffe28a',r=7); s.rect(82,-15,14,30,'#ffe28a',r=5)
s.glove(CX-.62*S,CY+.03*S,S)
wx,wy=CX+.88*S,CY-.60*S                              # stopwatch: the hand is back at the top
s.rect(wx-9,wy-82,18,22,'#e8348f',r=5); s.rect(wx-16,wy-90,32,14,'#ff6fb5',r=6); s.circle(wx,wy,62,GOLD); s.path(f'M{wx+30} {f1(wy-54.3)}A62 62 0 0 1 {f1(wx-30)} {f1(wy+54.3)}A72 72 0 0 0 {wx+30} {f1(wy-54.3)}Z','#dd930c'); s.circle(wx,wy,48,'#ffffff'); s.circle(wx,wy,41,'#ff8fc0')
for j in range(12): a=math.pi*j/6; s.line(wx+38*math.cos(a),wy+38*math.sin(a),wx+45*math.cos(a),wy+45*math.sin(a),INK,4)
s.line(wx,wy,wx,wy-34,INK,7); s.circle(wx,wy,8,INK); s.glove(CX+.87*S,CY-.325*S,S)
for a,b in ((-52,1),(-22,1.12),(8,1)): q=math.radians(a-14); s.line(wx+78*math.cos(q),wy+78*math.sin(q),wx+(78+22*b)*math.cos(q),wy+(78+22*b)*math.sin(q),'#ffffff',7)
bx,by=CX-3+252*math.cos(math.radians(HA)),CY+30*K+252*math.sin(math.radians(HA))      # sound waves
for r in (58,92,126):
    a0,a1=math.radians(HA-24),math.radians(HA+24); ox,oy=bx+30,by+9; s.path(f'M{f1(ox+(r+20)*math.cos(a0))} {f1(oy+(r+20)*math.sin(a0))}A{r+20} {r+20} 0 0 1 {f1(ox+(r+20)*math.cos(a1))} {f1(oy+(r+20)*math.sin(a1))}',stroke='#ffffff',sw=10)

def gull(x,y,z,fl=False,rot=0):
    with s.at(x,y,z/100,rot,fl):
        s.path('M6 -4C12 -34 34 -54 66 -60C56 -38 40 -14 16 4Z','#d3c3ee'); s.path('M66 -60C61 -48 54 -37 46 -27L38 -40C46 -49 55 -56 66 -60Z','#5a1a6b')
        s.path('M-48 0C-44 -14 -30 -16 -20 -10C-4 -12 12 -8 26 0L52 -4L46 6L54 14L24 12C8 20 -18 18 -34 9Z','#ffffff'); s.path('M-34 9C-14 10 8 8 26 0L52 -4L46 6L54 14L24 12C8 20 -18 18 -34 9Z','#dccdf0')
        s.path('M-8 -4C-14 -36 -38 -58 -70 -62C-62 -36 -44 -8 -12 8C-4 10 0 2 -8 -4Z','#ffffff'); s.path('M-70 -62C-66 -49 -60 -37 -52 -26L-43 -38C-50 -49 -59 -57 -70 -62Z','#5a1a6b')
        s.path('M-46 -3L-62 2L-46 5Z',GOLD); s.circle(-36,-5,2.8,NIGHT)
def seal(x,y,z):
    """a seal pops up and covers its ears"""
    A,B_,C_='#8f7fe6','#6d5bcb','#c9beff'
    with s.at(x,y,z/100):
        s.ellipse(0,3,82,15,mix(seacol(940),'#ffffff',.55)); s.ellipse(0,4,70,11,mix(seacol(940),'#1b0f5b',.30))
        s.path('M-36 5C-44 -30 -38 -86 0 -86S44 -30 36 5Q0 15 -36 5Z',A); s.path('M10 -84.5C40 -76 42 -28 36 5Q24 10 10 11.5C30 -10 32 -60 10 -84.5Z',B_); s.path('M-22 -62a22 22 0 0 1 14 -14',stroke=lighten(A,.5),sw=5)
        s.ellipse(-8,-32,12,9.5,C_); s.ellipse(8,-32,12,9.5,C_); s.path('M-7.5 -43h15q-1 9 -7.5 9t-7.5 -9Z',NIGHT); s.path('M-6 -20q6 -5 12 0',stroke=NIGHT,sw=3.6)
        s.path('M-24 -60l11 5.5l-11 5.5M24 -60l-11 5.5l11 5.5',stroke=NIGHT,sw=4.8); s.path('M-15 -33l-15 -3M-15 -28l-15 3M15 -33l15 -3M15 -28l15 3',stroke='#ffffff',sw=2.6)
        for sg,q in ((-1,A),(1,B_)): s.path(f'M{53*sg} -4Q{80*sg} -36 {37*sg} -57',stroke='#4b3a9c',sw=25); s.path(f'M{53*sg} -4Q{80*sg} -36 {37*sg} -57',stroke=q,sw=19)
        s.path('M-72 5q20 11 42 5M30 10q22 6 42 -5',stroke=mix(seacol(940),'#ffffff',.72),sw=6.5)
gull(577,398,80,False,-8); gull(1510,664,104,True,6); seal(516,946,100)

# ================================================================= near boats in front
b=boat(222,858,175,'#ffd23f','#f29a1f',('cat-face','dog-face','sunflower'),m=1.0); tie(b,222,858,8,14,12)
b=boat(1252,892,-9,'#ee62da','#b53bc4',('red-heart','love-letter'),m=.88,mood='slow'); tie(b,1252,892,44,19,17,ang=-54,turns=7)

# ================================================================= words
s.speech(446,72,'Time is up!',tail=(120,84),size=54,color=INK)
s.tag(222,958,'One phone’s copy',fill='#ffffff',size=42,color=INK)
s.tag(1262,957,'Slow, but it counts',fill='#ffffff',size=42,color=INK)
s.poly([(318,556),(352,556),(262,602)],'#ffffff'); s.tag(390,536,'Its own data',fill='#ffffff',size=40,color=INK)
s.save('/home/user/sky-book/art/chicago-li-1.svg')
