import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# One rainbow fire hose is the protein. Three crews study it at the same time: as a row of letters, as a flat map of which parts sit close, and as a 3D shape.
# The tiles on the map are worked out from the coil that is really drawn on the ground floor, so the three floors agree with each other.
s=Scene('washington-baker-1','royal',title='A fire station cut open: three crews, one hose, notes going up and down',
 desc='A red fire station cut open to show three floors. On each floor a crew studies the same rainbow-colored hose: on top as a straight row of letters, in the middle as a square map of tiles that is mirrored along a bright diagonal, and below as a coiled 3D shape. Chip slides down the pole with a note while a basket on a rope carries other notes up.')
c=s.c; INK=c.ink; cos,sin,rad=math.cos,math.sin,math.radians
RB=['#ff4557','#ff7a35','#ffa61c','#ffd52e','#b9e234','#4fcf5a','#17c3a2','#27b4f0','#3d74ff','#6d50f2','#ab4cec','#f757b4']
SEQ='MKLTGVDYFRSP'
PA,PB=2,8                       # the pair that all three crews talk about (counted from 0): orange and blue
# the folded hose, 5 steps per stretch, seen from the front: x right, y up, z toward the reader
FOLD=[(-140,34.5,-11),(-121.7,32,-3),(-103.4,29.6,4),(-84.9,27.6,12),(-66.3,25.9,19),(-47.4,24.7,26),(-28.4,23.9,32),(-9.3,23.8,38),(10,24.6,43),(29.4,27,47),(48.3,31.8,50),(66.4,39.5,53),(83,50.2,54),(98,63.1,56),(111.4,77.7,58),(122.6,94,60),(130.6,111.8,60),(133.9,130.7,58),(131.7,149.4,55),(124.3,166.5,49),(113.1,181.1,42),(99.2,193.1,35),(83.7,202.6,27),(67.1,209.8,19),(49.8,214.9,10),(32.2,218,1),(14.5,219.2,-8),(-3.1,218.5,-17),(-20.2,215.7,-27),(-36.5,210.5,-37),(-51,202.2,-47),(-62.4,190.1,-57),(-68.8,174.3,-65),(-68.9,156.3,-70),(-62.8,138.6,-70),(-52.1,123.4,-66),(-39,111.6,-58),(-24.9,102.8,-47),(-10.7,96.2,-35),(3.1,91,-21),(16,86.9,-7),(27.4,83.7,9),(36.9,80.9,27),(44.1,77.9,45),(48.9,73.9,64),(50.8,68.2,83),(49.1,61,101),(42.5,53.5,117),(30.3,47.7,130),(13.8,45.6,139),(-4.8,47.9,143),(-23.2,54.1,143),(-40.5,63.3,140),(-56.5,74.6,137),(-71.2,87.3,132),(-84.8,101.2,128),(-97.5,115.9,123),(-109.4,131.4,118),(-120.8,147.3,114),(-131.7,163.6,110),(-142.3,180.1,106)]
# distance between any two stretches of that coil, in hose widths
NEAR=[[0,0,1.84,3.48,3.91,3.49,2.36,1.76,1.76,2.28,2.24,2.45],[0,0,0,1.82,3.06,3.59,2.5,1.49,.85,.93,1.93,2.45],[1.84,0,0,0,1.69,3.07,3.34,1.6,.77,.84,2.02,3.14],[3.48,1.82,0,0,0,1.83,3.52,2.35,1.41,1.46,2.98,4.07],[3.91,3.06,1.69,0,0,0,1.83,2.46,2.31,2.5,3.84,3.76],[3.49,3.59,3.07,1.83,0,0,0,1.56,2.46,3.18,3.77,3.33],[2.36,2.5,3.34,3.52,1.83,0,0,0,1.83,3.53,3.68,3.33],[1.76,1.49,1.6,2.35,2.46,1.56,0,0,0,1.82,2.93,3.13],[1.76,.85,.77,1.41,2.31,2.46,1.83,0,0,0,1.61,2.74],[2.28,.93,.84,1.46,2.5,3.18,3.53,1.82,0,0,0,1.82],[2.24,1.93,2.02,2.98,3.84,3.77,3.68,2.93,1.61,0,0,0],[2.45,2.45,3.14,4.07,3.76,3.33,3.33,3.13,2.74,1.82,0,0]]

pd=lambda P,z='': 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in P)+z
def soft(col,o0,mid=.5):
    """radial glow that fades out"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o0*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def fade(col,o0,o1,x2=0,y2=1):
    i=s._id('f'); s.defs.append(f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def spark(x,y,z,col='#fff6c9',op=None):
    e=z*.26; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)

# ================================================================== the hose: 12 stretches with brass couplings
def order(S,Z,W,K):
    """painter's order of the stretches: who hides whom where they cross"""
    n=12; w=[[0]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1,n):
            v=0
            for a in range(K):
                for b in range(K):
                    if j==i+1 and (K-1-a)+b<3: continue
                    p,q=S[i*K+a],S[j*K+b]; d=math.hypot(p[0]-q[0],p[1]-q[1])
                    if d<W*.9: dz=Z[j*K+b]-Z[i*K+a]; v+=(W-d)*(1 if dz>0 else -1)*min(1,abs(dz)/12)
            if v>0: w[i][j]=v
            else: w[j][i]=-v
    left=set(range(n)); out=[]
    while left:
        k=min(left,key=lambda k:(sum(w[m][k] for m in left if m!=k),sum(Z[k*K:(k+1)*K+1]))); out.append(k); left.remove(k)
    return out
def ring(C,t,n,h,sg,k=1):
    g=lambda u,v:(C[0]+t[0]*u*k+n[0]*v,C[1]+t[1]*u*k+n[1]*v)
    s.poly([g(-9,-h-3.2),g(9,-h-3.2),g(9,h+3.2),g(-9,h+3.2)],INK); s.poly([g(-6,-h),g(6,-h),g(6,h),g(-6,h)],'#ffcf4a')
    s.poly([g(-6,sg*h*.12),g(6,sg*h*.12),g(6,sg*h),g(-6,sg*h)],'#c98a12'); s.poly([g(-6,-sg*h*.78),g(6,-sg*h*.78),g(6,-sg*h*.42),g(-6,-sg*h*.42)],'#fff3c4')
def curve(P,a,b):
    """smooth path through P[a]..P[b]"""
    d=f'M{f1(P[a][0])} {f1(P[a][1])}'; n=len(P)-1
    for i in range(a,b):
        p0,p1,p2,p3=P[max(0,i-1)],P[i],P[i+1],P[min(n,i+2)]; d+='C'+' '.join(f1(v) for v in (p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6,p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6,p2[0],p2[1]))
    return d
def tube(P3,W,out=4.2):
    """draws the hose through points (x,y,z): outline, colour, shade below, light above, couplings"""
    K=(len(P3)-1)//12; S=[(p[0],p[1]) for p in P3]; Z=[p[2] for p in P3]; T=[]
    for i in range(len(S)):
        a,b=S[max(0,i-1)],S[min(len(S)-1,i+1)]; L=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; T.append(((b[0]-a[0])/L,(b[1]-a[1])/L))
    N_=[(-t[1],t[0]) for t in T]; dp=[n[0]*.5+n[1]*.866 for n in N_]; off=lambda q:[(p[0]+n[0]*d*W*q,p[1]+n[1]*d*W*q) for p,n,d in zip(S,N_,dp)]; SH,HI=off(.275),off(-.27); done=set()
    for j in order(S,Z,W,K):
        a,b=j*K,(j+1)*K; col=RB[j]; s.path(curve(S,a,b),stroke=INK,sw=f1(W+2*out),cap='butt'); s.path(curve(S,a,b),stroke=col,sw=f1(W),cap='butt')
        s.path(curve(SH,a,b),stroke=darken(col,.25),sw=f1(W*.43),cap='butt'); s.path(curve(HI,a,b),stroke=lighten(col,.58),sw=f1(W*.10),cap='butt'); done.add(j)
        for q in (j,j+1):
            if 0<q<12 and q-1 in done and q in done: ring(S[q*K],T[q*K],N_[q*K],W/2+4,1 if dp[q*K]>0 else -1)
    return S,T,N_
def hose_end(C,ang,W,kind):
    """brass coupling at the start of the hose, or the nozzle at its end; ang = direction away from the hose"""
    with s.at(C[0],C[1],W/54,ang):
        if kind=='nozzle':
            s.path('M-4 -34H14V-24L62 -17V17L14 24V34H-4Z',INK,stroke=INK,sw=8); s.rect(-4,-32,18,64,'#ffcf4a',r=4); s.rect(-4,2,18,30,'#c98a12',r=4); s.path('M14 -23L60 -16V16L14 23Z','#ff5a6a'); s.path('M14 1L60 1V16L14 23Z','#c4344f'); s.path('M20 -14L54 -9',stroke='#ffb9bd',sw=5); s.rect(56,-21,13,42,'#ffcf4a',r=4); s.rect(56,2,13,19,'#c98a12',r=4)
        else:
            s.path('M-4 -34H22V34H-4Z',INK,stroke=INK,sw=8); s.rect(-4,-33,26,66,'#ffcf4a',r=5); s.rect(-4,2,26,31,'#c98a12',r=5); s.rect(-2,-24,22,9,'#fff3c4',r=4)
            for u in (3,10,17): s.line(u,-31,u,31,'#a66f0a',2.6)

# ================================================================== firefighters (a small puppet kit)
COAT,COATD,COATL,BAND,BOOT='#3d2db8','#2a1c86','#6d5cf0','#ffd23f','#22104f'
def warm(q,k=.24): return mix(q,'#8a2336',k)
def Q(p0,p1,p2,t): return tuple((1-t)**2*a+2*(1-t)*t*b+t*t*c_ for a,b,c_ in zip(p0,p1,p2))
def sub(p0,p1,p2,a,b,n=6): return [Q(p0,p1,p2,a+(b-a)*k/n) for k in range(n+1)]
def cuff(p0,p1,p2,t,w,l,col='#ffd23f',mid='#ffffff'):
    a,b=Q(p0,p1,p2,t-.03),Q(p0,p1,p2,t+.03); L=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; u=((b[0]-a[0])/L,(b[1]-a[1])/L); m=Q(p0,p1,p2,t)
    s.path(pd([(m[0]-u[0]*l/2,m[1]-u[1]*l/2),(m[0]+u[0]*l/2,m[1]+u[1]*l/2)]),stroke=col,sw=f1(w*1.04),cap='butt'); s.path(pd([(m[0]-u[0]*l*.16,m[1]-u[1]*l*.16),(m[0]+u[0]*l*.16,m[1]+u[1]*l*.16)]),stroke=mid,sw=f1(w*1.04),cap='butt')
def sleeve(sh,el,wr,w,col=COAT,dk=COATD):
    P=sub(sh,el,wr,0,1,12); s.path(pd(P),stroke=col,sw=f1(w)); s.path(pd([(x+w*.2,y+w*.2) for x,y in P[1:]]),stroke=dk,sw=f1(w*.42),cap='butt'); cuff(sh,el,wr,.80,w,w*.42)
def hand(x,y,a,skin,k=1,thumb=1):
    """mitten hand; a = direction the fingers point (degrees)"""
    with s.at(x,y,k,a): s.path('M-7 -8H6a8.5 8.5 0 0 1 0 17H-7Z',skin); s.path('M-7 3H12a8.5 8.5 0 0 1 -6 6H-7Z',warm(skin)); s.line(-3,-7*thumb,5,-12*thumb,skin,7)
def fingers(x,y,skin,k=1,rot=0,h=18):
    """fingers of a hand that reaches over an edge from behind"""
    with s.at(x,y,k,rot):
        for i in range(4): s.rect((i-2)*7+.4,-7+abs(i-1.4)*1.3,6.4,h-abs(i-1.2)*2,skin if i<3 else warm(skin,.16),r=3.2)
def helmet(cx,cy,k,f,col,rot=0):
    dk,lt=darken(col,.26),lighten(col,.5)
    with s.at(cx,cy,k,rot,f<0), s.at(0,-5):
        if abs(f)<.5:
            s.path('M-46 -13C-42 -24 -30 -27 0 -27S42 -24 46 -13C32 -6 16 -5 0 -5S-32 -6 -46 -13Z',dk)
            s.path('M-29 -20C-31 -52 -17 -62 0 -62S31 -52 29 -20C10 -26 -10 -26 -29 -20Z',col); s.path('M9 -61C24 -58 31 -48 29 -20C24 -22 19 -23 14 -24C18 -40 16 -52 9 -61Z',dk)
            s.path('M-46 -13C-42 -26 -30 -28 0 -28S42 -26 46 -13C30 -19 16 -20 0 -20S-30 -19 -46 -13Z',col); s.path('M-5 -61.500C-4 -66 4 -66 5 -61.500L6.500 -28H-6.500Z',lighten(col,.18)); s.path('M-21 -34C-21 -46 -17 -52 -12 -55',stroke=lt,sw=5)
            s.path('M-10 -47H10V-34C10 -26 4 -23 0 -21C-4 -23 -10 -26 -10 -34Z','#c98a12'); s.path('M-8 -45H8V-34C8 -27 3 -25 0 -23.5C-3 -25 -8 -27 -8 -34Z','#ffe08a'); s.circle(0,-36,4.6,'#ff5a6a')
        else:
            s.path('M34 -17C40 -14 42 -10 38 -8C20 -4 -6 -4 -24 -2C-38 0 -48 0 -55 6C-57 -2 -50 -12 -36 -18Z',dk)
            s.path('M-31 -16C-36 -48 -20 -62 -1 -62C18 -62 31 -48 30 -20C10 -26 -14 -24 -31 -16Z',col); s.path('M-31 -16C-34 -34 -31 -46 -24 -53C-26 -40 -22 -28 -16 -20C-22 -19 -27 -18 -31 -16Z',dk)
            s.path('M40 -11C38 -20 22 -27 2 -26C-20 -25 -44 -18 -55 6C-44 -6 -26 -12 -8 -14C10 -16 28 -15 40 -11Z',col)
            s.path('M4 -66C12 -66 25 -56 27 -42L21 -40C18 -50 8 -58 -2 -58C-14 -58 -22 -52 -26 -44L-29 -50C-22 -62 -8 -66 4 -66Z',lighten(col,.18)); s.path('M-10 -44C-6 -50 0 -52 6 -52',stroke=lt,sw=5)
            s.path('M13 -46L30 -43C32 -34 30 -26 26 -21C20 -22 14 -28 13 -33Z','#c98a12'); s.path('M15 -44L28.5 -41.5C30 -34 28 -28 25.5 -24C20 -25 16 -29 15 -33Z','#ffe08a'); s.circle(22.5,-34.5,4.3,'#ff5a6a')
def head(cx,cy,k,f,skin,hair,style='short',mood='smile',rot=0,helm=None,look=(0,0),beard=False):
    sd=warm(skin,.22); hd=darken(hair,.3); q=abs(f)*9; g=1 if f>=0 else -1
    with s.at(cx,cy,k,rot,f<0):
        if style=='pony': s.path('M-20 -14C-44 -14 -56 4 -50 34C-48 44 -42 50 -36 52C-34 36 -30 22 -18 12Z',hair); s.path('M-24 0C-34 8 -40 28 -38 48L-36 52C-34 36 -30 22 -18 12Z',hd); s.circle(-29,-4,6,'#ff6b9a')
        if style=='bob': s.path('M-31 -20C-37 6 -36 22 -31 32C-18 38 18 38 31 32C36 22 37 6 31 -20Z',hair); s.path('M31 -20C37 6 36 22 31 32C24 35 16 36 8 36L20 -10Z',hd)
        if style=='puffs':
            for sx in (-1,1): s.circle(sx*33-q*.6,12,15,hair if sx<0 else hd)
        if style=='bun': s.circle(-30-q*.4,14,13,hair); s.path('M-24 6a13 13 0 0 1 -12 20',stroke=hd,sw=4)
        if style=='long': s.path('M-30 -18C-40 10 -40 40 -32 60C-16 62 -8 54 -4 40V-10Z',hair); s.path('M-18 10C-14 30 -18 50 -26 60C-16 62 -8 54 -4 40V-10Z',hd)
        s.circle(-26-q*.1,3,7,skin)
        if q<5: s.circle(26,3,7,sd)
        s.path('M-27 -14C-28 10 -24 30 0 31C24 30 28 10 27 -14C22 -32 -22 -32 -27 -14Z',skin); s.path('M27 -14C28 10 24 30 0 31C-6 31 -10 30 -14 27C8 26 18 8 18 -20C22 -20 26 -18 27 -14Z',sd,opacity=.62)
        if style!='puffs': s.path('M-28 -18C-29 -8 -28 0 -25 4C-22 -2 -22 -8 -20 -14Z',hair)
        if style in ('short','bob') and q<5: s.path('M28 -18C29 -8 28 0 25 4C22 -2 22 -8 20 -14Z',hd)
        if beard: s.path('M-27 2C-27 22 -20 40 2 40C22 39 29 22 27 2C23 12 14 13 4 11C-8 13 -20 12 -27 2Z',hair); s.path('M27 2C29 22 22 39 2 40C-3 40 -7 39 -11 37C10 34 18 20 20 9C23 8 25 6 27 2Z',hd)
        for sx in (-1,1):
            X=q+sx*11.5*(1 if sx<0 or q<5 else .82)+look[0]*g; Y=0+look[1]
            if mood=='joy': s.path(f'M{f1(X-5)} {f1(Y+1)}q5 -8 10 0',stroke=INK,sw=3.6)
            else: s.ellipse(X,Y,4.1,5.8,INK); s.circle(X-1.3,Y-2,1.6,'#ffffff')
            s.path(f'M{f1(q+sx*11.5-5)} -11q5 -3.5 10 -.5',stroke=hd,sw=3.2)
        s.path(f'M{f1(q+1)} 5q4 4 -1 6',stroke=warm(skin,.45),sw=2.8)
        for sx in (-1,1): s.ellipse(q*.8+sx*17,10.5,5,3.4,'#ff7f9d',opacity=.62)
        mx=q*.95
        if mood=='smile': s.path(f'M{f1(mx-8)} 16q8 8 16 -1',stroke='#7a1f3a',sw=3.6)
        if mood in ('open','joy'): s.path(f'M{f1(mx-9)} 15H{f1(mx+9)}q-1 11 -9 11t-9 -11Z','#7a1f3a'); s.path(f'M{f1(mx-7)} 15H{f1(mx+7)}v3h-14Z','#ffffff')
        if mood=='o': s.ellipse(mx,19,4.6,5.6,'#7a1f3a')
        if mood=='focus': s.path(f'M{f1(mx-6)} 18q6 2 12 -1',stroke='#7a1f3a',sw=3.6)
        if style=='mustache': s.path(f'M{f1(mx)} 12C{f1(mx-6)} 7 {f1(mx-15)} 11 {f1(mx-17)} 18C{f1(mx-9)} 19 {f1(mx-3)} 18 {f1(mx)} 15C{f1(mx+3)} 18 {f1(mx+9)} 19 {f1(mx+17)} 18C{f1(mx+15)} 11 {f1(mx+6)} 7 {f1(mx)} 12Z',hair)
    if helm: helmet(cx,cy,k,f,helm,rot)
def torso(x,y,k,f=0,lean=0):
    with s.at(x,y,k,lean,f<0):
        s.path('M-26 -62C-33 -58 -34 -40 -35 -20L-37 12Q0 20 37 12L35 -20C34 -40 33 -58 26 -62Q0 -70 -26 -62Z',COAT); s.path('M37 12L35 -20C34 -40 33 -58 26 -62L12 -65C20 -40 18 -10 6 16Q22 16 37 12Z',COATD); s.path('M-28 -52C-31 -44 -31.5 -34 -32 -26',stroke=COATL,sw=5)
        for y0,w0,w1 in ((-38,34.2,34.6),(-3,36.2,36.6)):
            s.path(f'M{-w0} {y0}Q0 {y0+7} {w0} {y0}L{w1} {y0+11}Q0 {y0+18} {-w1} {y0+11}Z',BAND); s.path(f'M{-w0} {y0+3.6}Q0 {y0+10.6} {w0} {y0+3.6}L{w1} {y0+7.4}Q0 {f1(y0+14.4)} {-w1} {y0+7.4}Z','#ffffff'); s.path(f'M{w0} {y0}Q18 {f1(y0+3.8)} 14 {y0+5.5}L10 {y0+16}Q24 {y0+14.5} {w1} {y0+11}Z','#c98a12',opacity=.55)
        u=8*(1 if abs(f)>.5 else 0); s.path(f'M{u} -62C{u+2} -40 {u+2} -10 {u} 15.5',stroke=mix(COATD,INK,.35),sw=3.4)
        s.path('M-17 -66Q0 -56 17 -66L20 -56Q0 -44 -20 -56Z',COATD); s.path('M-17 -66Q0 -56 17 -66',stroke=COATL,sw=3.4)
def leg(hx,hy,kx,ky,ax,ay,k,d):
    col,dk=mix(COAT,INK,.18),mix(COATD,INK,.25); w=25*k; P=sub((hx,hy),(kx,ky),(ax,ay),0,1,10); s.path(pd(P),stroke=col,sw=f1(w),cap='butt'); s.path(pd([(x+w*.22,y) for x,y in P]),stroke=dk,sw=f1(w*.5),cap='butt'); s.path(pd(sub((hx,hy),(kx,ky),(ax,ay),.70,.88,3)),stroke=BAND,sw=f1(w*1.02),cap='butt')
    with s.at(ax,ay,k,0,d<0): s.path('M-13.5 -5H12.5V4C24 5 29 9 29 16H-13.5Z',BOOT); s.path('M4 4H12.5C24 5 29 9 29 16H14C14 10 10 7 4 4Z','#120833'); s.rect(-14.5,13,44,5,'#ffc22e',r=2); s.path('M-8 -1v8',stroke='#5b45a8',sw=4)
def person(x,y,k,f,skin,hair,helm,style='short',mood='smile',lean=0,headrot=0,look=(0,0),arms=(),feet=((-15,0),(15,0)),knees=((0,0),(0,0)),hip=None,beard=False,legs=True,shade=True):
    """x,y = ground point between the feet; arms: (side, hand x, hand y, elbow dx, elbow dy, layer[, draw the hand]) in canvas units; layer 0 = behind the body"""
    hx,hy=x,(hip if hip is not None else y-50*k); a=rad(lean); rx=lambda u,v:(hx+(u*cos(a)-v*sin(a))*k,hy+(u*sin(a)+v*cos(a))*k); SH={-1:rx(-25,-52),1:rx(25,-52)}
    def doarm(A):
        sd,px,py,ex,ey,lay=A[:6]; sh=SH[sd]; m=((sh[0]+px)/2+ex*k,(sh[1]+py)/2+ey*k); ang=math.degrees(math.atan2(py-m[1],px-m[0])); wr=(px-cos(rad(ang))*8*k,py-sin(rad(ang))*8*k)
        sleeve(sh,m,wr,21*k,mix(COAT,COATD,.35) if lay==0 else COAT)
        if len(A)<7 or A[6]: hand(px,py,ang,skin if lay else warm(skin,.12),k,thumb=A[7] if len(A)>7 else 1)
    if legs and shade: s.ellipse(x+5*k,y+1,46*k,7*k,NIGHT,opacity=.24)
    for A in arms:
        if A[5]==0: doarm(A)
    if legs:
        for i,((fx,fy),(kx,ky)) in enumerate(zip(feet,knees)):
            h=rx(-13 if i==0 else 13,4); ax,ay=x+fx*k,y+fy*k-16*k; leg(*h,(h[0]+ax)/2+kx*k,(h[1]+ay)/2+ky*k,ax,ay,k,1 if f>=0 else -1)
    torso(hx,hy,k,f,lean); s.path(pd([rx(-9,-72),rx(9,-72),rx(9,-60),rx(-9,-60)],'Z'),warm(skin,.3)); head(*rx(f*3,-94),k,f,skin,hair,style,mood,lean*.4+headrot,helm,look,beard)
    for A in arms:
        if A[5]==1: doarm(A)

# ================================================================== morning sky and town
X0,X1=118,1478                               # inside of the station
F1T,F1B,F2T,F2B,F3T,F3B=58,252,272,590,610,930   # top, middle and ground floor: ceiling and floor line
SX0,SX1=690,1080                             # the open shaft that joins the floors
s.sky('#4a24d6','#8a55f2','#ffa9cf','#ffd9b0'); s.rays(30,120,'#ffffff',n=22,opacity=.13)
s.circle(30,120,118,'#ffe9a8',opacity=.28); s.circle(30,120,86,'#ffe9a8',opacity=.45); s.circle(30,120,58,'#ffdf5e')
s.cloud(30,332,190,'#ffffff'); s.cloud(1580,120,230,'#ffffff'); s.cloud(1590,420,170,'#ffe6f1')
for x,w,h,q in ((-6,70,250,'#a877ee'),(52,60,170,'#c493f2'),(1498,60,230,'#c493f2'),(1552,80,330,'#a877ee')):
    s.rect(x,930-h,w,h,q); s.rect(x+w*.66,930-h,w*.34,h,darken(q,.14))
    for i in range(2):
        for j in range(int(h/46)): s.rect(x+w*(.14+i*.42),930-h+16+j*42,w*.22,22,'#ffe9a8' if (i+j+int(x))%3 else darken(q,.25),r=3)
# street
s.rect(-2,930,1604,74,'#b79af7'); s.rect(-2,930,1604,8,'#e2d2ff'); s.rect(-2,972,1604,32,'#7d57e0'); s.rect(-2,968,1604,7,'#d9c6ff')
for x in range(-40,1600,150): s.line(x+34,938,x,968,'#9a78e6',4)

def hydrant(x,y,k):
    q,d,l='#ffc22e','#cf8a0e','#ffe89a'
    with s.at(x,y,k):
        s.ellipse(6,1,46,8,NIGHT,opacity=.3); s.rect(-32,-14,64,14,q,r=4); s.rect(4,-14,28,14,d,r=4); s.rect(-24,-78,48,66,q,r=5); s.rect(8,-78,16,66,d,r=4); s.rect(-19,-70,6,50,l,r=3)
        s.rect(-42,-62,20,22,d,r=4); s.rect(-46,-65,8,28,q,r=3); s.rect(22,-62,20,22,d,r=4); s.rect(38,-65,8,28,d,r=3); s.circle(0,-50,13,d); s.circle(-1,-51,8.5,q); s.rect(-30,-86,60,11,q,r=4); s.rect(8,-86,22,11,d,r=4)
        s.path('M-24 -86C-24 -110 24 -110 24 -86Z',q); s.path('M8 -103C20 -100 24 -94 24 -86H10Z',d); s.path('M-15 -90C-14 -97 -9 -100 -4 -101',stroke=l,sw=5); s.rect(-6,-114,12,12,d,r=3)
# ================================================================== the three rooms
X1=1500
s.rect(X0,F1T,X1-X0,F1B-F1T,s.grad('#ff9fc6','#ffc4da')); s.rect(X0,F2T,X1-X0,F2B-F2T,s.grad('#ffc74a','#ffdc84')); s.rect(X0,F3T,X1-X0,F3B-F3T,s.grad('#6fe0cb','#a6f2df'))
s.rect(X0,F1T,X1-X0,13,'#f07fae'); s.rect(X0,F2T,X1-X0,12,'#eba42a'); s.rect(X0,F3T,X1-X0,12,'#3fbfa8')
FL2,FL3=558,874                               # where wall meets floor
s.rect(X0,FL2,X1-X0,F2B-FL2,s.grad('#f08a4e','#ff9f60')); s.rect(X0,FL2-9,X1-X0,10,'#fff0c4'); s.rect(X0,FL3,X1-X0,F3B-FL3,s.grad('#8d6df0','#a78bfa')); s.rect(X0,FL3-10,X1-X0,11,'#e9fff7')
for x in range(140,1480,74): s.line(800+(x-800)*.97,FL2+2,x,F2B,'#d8713a',3)
for x in range(60,1560,120): s.poly([(800+(x-800)*.94,FL3+1),(800+(x+60-800)*.94,FL3+1),(x+62,F3B),(x,F3B)],'#9a7cf6')

# ------------------------------------------------------------------ the shaft: the notes' own street, one lane down and one lane up
s.rect(SX0,-2,SX1-SX0,F3B+2,s.grad('#3a22ae','#2f1a92','#2a1483')); s.rect(SX0,-2,16,F3B+2,'#1d0d63'); s.rect(SX1-12,-2,12,F3B+2,'#5a41d6')
LD,LU=800,1004
for y in range(-20,800,104):
    s.poly([(LD-52,y-20),(LD,y+18),(LD+52,y-20),(LD+52,y+6),(LD,y+44),(LD-52,y+6)],'#5b2ea6'); y+=40
    s.poly([(LU-46,y+20),(LU,y-16),(LU+46,y+20),(LU+46,y-5),(LU,y-41),(LU-46,y-5)],'#2f5cb4')
s.raw(f'<g clip-path="{s.clip(f"<rect x=\'{SX0+16}\' y=\'0\' width=\'{SX1-SX0-28}\' height=\'{FL3-4}\'/>")}">'); s.ellipse(840,560,330,400,soft('#a27bff',.75,.45)); s.raw('</g>')
s.poly([(SX0+16,FL3+4),(SX1-12,FL3+4),(SX1,F3B),(SX0,F3B)],'#8d6df0'); s.rect(SX0+16,FL3-6,SX1-SX0-28,10,'#cbbcff')

# ------------------------------------------------------------------ back walls, painted in quiet tones
def win(x,y,w,h):
    s.path(f'M{x-9} {y+h+9}V{y+w/2}a{w/2+9} {w/2+9} 0 0 1 {w+18} 0V{y+h+9}Z','#fff1e6'); s.path(f'M{x} {y+h}V{y+w/2}a{w/2} {w/2} 0 0 1 {w} 0V{y+h}Z',s.grad('#8a55f2','#ffb3d1','#ffe3a8'))
    s.path(f'M{x} {y+h}V{y+h*.70}Q{x+w*.3} {y+h*.56} {x+w*.55} {y+h*.72}T{x+w} {y+h*.66}V{y+h}Z','#a066ea'); s.rect(x+w/2-3.5,y,7,h,'#fff1e6'); s.rect(x,y+h*.52,w,7,'#fff1e6')
win(452,84,92,120); win(1196,84,92,120)

def lockers(x,y,n,w,h,q):
    for j in range(n): s.rect(x+j*w,y,w-5,h,q,r=4); s.rect(x+j*w+w-14,y,9,h,darken(q,.14),r=3); [s.rect(x+j*w+10,y+14+v*9,w-34,4,darken(q,.2),r=2) for v in range(3)]; s.circle(x+j*w+w-22,y+h*.52,4,darken(q,.3))
lockers(1284,300,3,62,262,'#f2b13a')
s.circle(203,406,37,NIGHT,opacity=.2); s.rect(190,366,16,14,'#c98a12',r=3); s.circle(198,400,34,'#b51c3d'); s.circle(196,397,31,'#f0323f'); s.path('M174 392a24 24 0 0 1 18 -19',stroke='#ff9aa0',sw=6); s.circle(197,399,11,'#fff6e0'); s.circle(197,399,5,'#b51c3d'); s.line(214,424,226,438,INK,7); s.circle(227,440,8,INK)
hydrant(46,962,1.0)
def shelf_(x,y,w): s.rect(x+5,y+9,w,10,NIGHT,r=3,opacity=.18); s.rect(x,y,w,11,'#2fa892',r=3); s.rect(x,y,w,4,'#7fe8d5',r=2)

# ------------------------------------------------------------------ floors (cut) and the pole
def slab(xa,xb,y0,y1):
    s.rect(xa,y0,xb-xa,y1-y0,'#43249e'); s.rect(xa,y0,xb-xa,6,'#ffe9bf'); s.rect(xa,y1-4,xb-xa,4,'#2a1475')
    for x in range(int(xa)+18,int(xb)-8,34): s.circle(x,(y0+y1)/2+1,3.4,'#7a55d8')
for a,b in ((F1B,F2T),(F2B,F3T)):
    slab(X0,SX0,a,b); slab(SX1,X1,a,b); s.rect(SX0-10,a-2,12,b-a+4,'#ffc22e',r=3); s.rect(SX0-3,a-2,5,b-a+4,'#c98a12',r=2); s.rect(SX1-2,a-2,12,b-a+4,'#ffc22e',r=3)
PX=908
s.ellipse(PX,F3B-24,58,14,NIGHT,opacity=.35); s.ellipse(PX,F3B-30,50,13,'#ff5a6a'); s.ellipse(PX,F3B-34,50,12,'#ff8f98'); s.ellipse(PX,F3B-35,20,5,'#c4344f')
s.rect(PX-11,-2,22,F3B-32,'#cfc6ff'); s.rect(PX+3,-2,8,F3B-32,'#8f80d6'); s.rect(PX-7,-2,5,F3B-32,'#ffffff')
# pulley and rope
RX,RX2,PY=1004,1058,40

# ------------------------------------------------------------------ outer walls: red brick, broken open
R=random.Random(5); BR=['#ff6b6b','#f55f63','#ff7a74','#ea5259']
def bricks(x,side,y0,y1,lo,hi):
    """what is left of the front wall: a toothed edge of bricks. side 1 = grows to the right"""
    H=22; n=int((y1-y0)/H+.5); W=[lo+(hi-lo)*R.random() for _ in range(n)]
    for i in range(1,n): W[i]=W[i] if abs(W[i]-W[i-1])>12 else W[i-1]+(16 if i%2 else -16)
    s.path('M'+'L'.join(f'{f1(x+side*(w+9))} {f1(y0+i*H+7)}L{f1(x+side*(w+9))} {f1(y0+(i+1)*H+7)}' for i,w in enumerate(W))+f'L{x} {y0+n*H+7}L{x} {y0+7}Z',NIGHT,opacity=.28)
    for i,w in enumerate(W):
        y=y0+i*H; s.rect(min(x,x+side*w),y,w,H+.5,'#b8324f')
        a=0; off=22 if i%2 else 0; k=0
        while a<w-3:
            b=min(w,(off if a==0 and off else a+44)); q=BR[R.randrange(4)]; xa=x+a if side>0 else x-b
            s.rect(xa+1.2,y+1.2,b-a-2.4,H-3,q,r=2); s.rect(xa+3,y+3,max(0,b-a-6),3,lighten(q,.32),r=1.5); a=b
bricks(92,1,58,930,30,74); bricks(1504,-1,58,630,18,58)
# roof
for a,b in ((72,SX0-22),(SX1+22,1524)):
    s.rect(a,30,b-a,30,'#fff0d4'); s.rect(a,50,b-a,10,'#e8c79c'); s.rect(a-6,22,b-a+12,10,'#ff8a80',r=4)
    for x in range(int(a)+10,int(b)-12,28): s.rect(x,50,13,16,'#fff0d4'); s.rect(x+9,50,4,16,'#d9b487')
for x,sd in ((SX0-24,1),(SX1,1)):
    for i in range(3): s.rect(x,-2+i*22,24,22,'#b8324f'); s.rect(x+1,-1+i*22,22,19,BR[(i+(x>800))%4],r=2)

# ================================================================== signs and notes
def sign(x,y,text,col,size=42):
    w=text_w(text,size,800)+58; h=60; s.rect(x-w/2+5,y-h/2+8,w,h,NIGHT,r=13,opacity=.34); s.rect(x-w/2,y-h/2,w,h,darken(col,.22),r=13); s.rect(x-w/2,y-h/2,w,h-5,col,r=13); s.rect(x-w/2+7,y-h/2+7,w-14,h-19,'#fff6e0',r=8)
    s.label(x,y-2,text,size=size,weight=800,color=INK)
def bit(x,y,L,W,col,a=0):
    """a short piece of hose, for the notes"""
    with s.at(x,y,1,a): s.rect(-L/2-2.5,-W/2-2.5,L+5,W+5,INK,r=6); s.rect(-L/2,-W/2,L,W,col,r=4); s.rect(-L/2,W*.08,L,W*.42,darken(col,.25),r=4); s.rect(-L/2+4,-W*.34,L-8,W*.16,lighten(col,.6),r=2)
def note(x,y,w,h,rot,what='pair',k=1):
    with s.at(x,y,k,rot):
        s.rect(-w/2+4,-h/2+7,w,h,NIGHT,r=6,opacity=.35); s.path(f'M{-w/2} {-h/2}H{w/2-16}L{w/2} {-h/2+16}V{h/2}H{-w/2}Z','#ffffff'); s.path(f'M{w/2-16} {-h/2}V{-h/2+16}H{w/2}Z','#cfc3f7')
        if what=='pair': bit(-3,-9,44,19,RB[PA],0); bit(-3,13,44,19,RB[PB],0); spark(27,2,11,'#ffb300')
        if what=='pair2': bit(-10,0,40,17,RB[1],90); bit(10,0,40,17,RB[9],90)
        if what=='tiles':
            for i in range(3):
                for j in range(3): s.rect(-19+i*13,-19+j*13,11.5,11.5,'#ffd93b' if (i+j==2) else '#4a2fc0',r=2)

# ================================================================== top floor: the row of letters
HY,HW,HX,HL=197,54,182,101
def person1(*a,**k): person(*a,**k)
A1,B1,D1,C1=362,640,1132,1330
sk=dict(a='#8d5a3b',b='#f1c19b',c='#5c3a26',d='#e0a47c',e='#c68642')
RED,TEAL,GOLD='#ff4d5e','#14b096','#ffc22e'
kp=.86
person(A1,F1B,kp,1,sk['a'],'#2a1230',RED,'short','smile',arms=((-1,A1-62,HY-30,-10,-4,0,0),(1,A1+62,HY-30,10,-4,0,0)))
person(B1,F1B,kp,-1,sk['b'],'#c2602f',RED,'pony','open',arms=((-1,B1-54,HY-30,-8,-2,0,0),(1,B1+50,HY-30,8,-2,0,0)))
person(D1,F1B,kp,-1,sk['c'],'#1a0f1f',RED,'puffs','joy',arms=((1,D1+52,HY-30,8,-2,0,0),))
person(C1,F1B,kp,0,sk['d'],'#3a1d12',RED,'mustache','smile',arms=((-1,C1-58,HY-30,-8,-2,0,0),(1,C1+58,HY-30,8,-2,0,0)))
sleeve((D1-22,184),(D1-34,222),(1072,247),21*kp)
# pulley and rope
s.rect(SX0+10,8,SX1-SX0-20,15,'#6a4fe0'); s.rect(SX0+10,8,SX1-SX0-20,5,'#9a84ff')
s.rect(1027,18,8,26,'#c98a12'); s.line(1004,46,1004,286,'#f7d9a0',7); s.line(1058,46,1058,800,'#f7d9a0',7); s.line(1060.5,46,1060.5,800,'#c99a55',2.5); s.line(1006.5,46,1006.5,286,'#c99a55',2.5)
s.circle(1031,46,30,INK); s.circle(1031,46,27,'#ffc22e'); s.path('M1031 19a27 27 0 0 1 0 54a40 40 0 0 0 0 -54Z','#c98a12'); s.circle(1031,46,10,'#fff3c4'); s.circle(1031,46,4.5,INK)
TOP=[(HX+i*HL/5,HY+3.5*sin(i/60*math.pi*5),0) for i in range(61)]
S_,T_,N_=tube(TOP,HW)
hose_end((HX,TOP[0][1]),180,HW,'coupling'); hose_end((HX+12*HL,TOP[-1][1]),0,HW,'nozzle')
for j,ch in enumerate(SEQ):
    x,y=(S_[j*5+2][0]+S_[j*5+3][0])/2,(S_[j*5+2][1]+S_[j*5+3][1])/2; j==3 or s.label(x,y,ch,size=45,weight=900,color='#ffffff',halo=INK)
LX_,LY,LR=HX+3.5*HL-1,HY-2,39; ga=rad(-30)                    # one crew member reads a letter through a magnifying glass
s.line(LX_+cos(ga)*LR,LY+sin(ga)*LR,LX_+cos(ga)*(LR+48),LY+sin(ga)*(LR+48),INK,19); s.line(LX_+cos(ga)*LR,LY+sin(ga)*LR,LX_+cos(ga)*(LR+48),LY+sin(ga)*(LR+48),'#ff5a6a',11)
s.circle(LX_+4,LY+7,LR+6,NIGHT,opacity=.3); s.circle(LX_,LY,LR+7,INK); s.circle(LX_,LY,LR+3.5,'#fff0c2'); s.circle(LX_,LY,LR-3,lighten(RB[3],.25)); s.path(f'M{LX_-LR+3} {LY+4}a{LR-3} {LR-3} 0 0 0 {2*LR-6} 0Z',RB[3])
s.label(LX_,LY+1,SEQ[3],size=62,weight=900,color='#ffffff',halo=INK); s.path(f'M{f1(LX_-30)} {f1(LY+3)}a30 30 0 0 0 8 17',stroke='#ffffff',sw=5)
s.circle(LX_+cos(ga)*(LR+25),LY+sin(ga)*(LR+25),9.6,sk['b']); hand(LX_+cos(ga)*(LR+25)+3,LY+sin(ga)*(LR+25)+1,212,sk['b'],.95)
for j in (PA,PB): spark(HX+(j+.5)*HL+30,HY-15,14.5,INK); spark(HX+(j+.5)*HL+30,HY-15,9.5,'#fff6c9')
for x,q in ((A1-62,'a'),(A1+62,'a'),(B1+50,'b'),(D1+52,'c'),(C1-58,'d'),(C1+58,'d')): fingers(x,HY-HW/2-1,sk[q],.95)

# ================================================================== middle floor: the flat map
MX,MY,CE,ST=346,290,20,21
MS=12*CE+ST+20
def ramp(v):
    st=((0,'#35208f'),(.4,'#5930bd'),(.74,'#9d5cf0'),(.80,'#ffd93b'),(1,'#ffdf45'))
    for (a,p),(b,q) in zip(st,st[1:]):
        if v<=b: return mix(p,q,(v-a)/(b-a))
    return st[-1][1]
val=lambda i,j: 1 if abs(i-j)<=1 else max(0,min(1,(2.35-NEAR[i][j])/1.35))
def tile(x,y,q,z=CE-2):
    s.rect(x,y,z,z,q,r=3); s.rect(x+z*.62,y+2,z*.38-2,z-4,darken(q,.16),r=2); s.rect(x+3,y+3,z*.42,3,lighten(q,.45),r=1.5)
s.poly([(MX+14,MY+MS+14),(MX+MS-6,MY+MS+14),(MX+MS+26,MY+MS+2),(MX+40,MY+MS+2)],NIGHT,opacity=.3)
for x in (MX+34,MX+MS-52): s.rect(x,MY+MS-6,18,22,'#8a4b2a',r=3)
s.rect(MX,MY,MS,MS,'#c9742c',r=10); s.rect(MX,MY,MS-4,MS-5,'#ffb35c',r=10); s.rect(MX+8,MY+8,MS-16,MS-16,INK,r=5)
GX,GY=MX+10+ST,MY+10+ST
for j in range(12):
    q=RB[j]; s.rect(GX+j*CE,MY+11,CE-2,ST-4,q,r=3); s.rect(GX+j*CE,MY+11+(ST-4)*.55,CE-2,(ST-4)*.45,darken(q,.22),r=3); s.rect(MX+11,GY+j*CE,ST-4,CE-2,q,r=3); s.rect(MX+11+(ST-4)*.55,GY+j*CE,(ST-4)*.45,CE-2,darken(q,.22),r=3)
for i in range(12):
    for j in range(12):
        if (i,j) in ((PA,PB),(PB,PA)): continue
        tile(GX+i*CE,GY+j*CE,ramp(val(i,j)))

for j in (PA,PB):
    q=RB[j]
    s.rect(GX+j*CE-3.5,MY+4,CE+5,ST+7,INK,r=5); s.rect(GX+j*CE-1.5,MY+6,CE+1,ST+3,'#fff6c9',r=4); s.rect(GX+j*CE+1,MY+8.5,CE-4,ST-2,q,r=3); s.rect(GX+j*CE+1,MY+20,CE-4,ST-13.5,darken(q,.22),r=3)
    s.rect(MX+4,GY+j*CE-3.5,ST+7,CE+5,INK,r=5); s.rect(MX+6,GY+j*CE-1.5,ST+3,CE+1,'#fff6c9',r=4); s.rect(MX+8.5,GY+j*CE+1,ST-2,CE-4,q,r=3); s.rect(MX+20,GY+j*CE+1,ST-13.5,CE-4,darken(q,.22),r=3)
def slot(i,j): return GX+i*CE+CE/2-1,GY+j*CE+CE/2-1
for a,b in ((PA,PB),(PB,PA)):
    x,y=slot(a,b); s.rect(x-CE/2+2,y-CE/2+2,CE-4,CE-4,'none',r=3,stroke='#fff6c9',sw=2.6)
def bigtile(x,y,rot,q='#ffdf45',z=27):
    with s.at(x,y,1,rot): s.rect(-z/2-2+3,-z/2-2+5,z+4,z+4,NIGHT,r=5,opacity=.35); s.rect(-z/2-2,-z/2-2,z+4,z+4,INK,r=5); s.rect(-z/2,-z/2,z,z,q,r=4); s.rect(z*.12,-z/2+3,z*.30,z-6,darken(q,.16),r=2); s.rect(-z/2+4,-z/2+4,z*.42,4,lighten(q,.5),r=2)
# a step stool for the second mapper
s.path('M632 584L648 532M700 584L684 532',stroke='#8a4b2a',sw=8); s.rect(640,556,52,7,'#c9742c',r=2); s.rect(632,526,68,9,'#ffb35c',r=3); s.rect(632,532,68,4,'#c9742c',r=2)
kq=.86
bx,by=slot(PA,PB); tx,ty=slot(PB,PA)
person(292,582,kq,1,sk['e'],'#241040',TEAL,'long','smile',arms=((-1,262,540,-8,2,0),(1,bx-15,by-15,-2,-56,1)),look=(2,1))
bigtile(bx-7,by-1,-10); hand(bx-13,by-13,52,sk['e'],kq)
person(666,527,kq,-1,sk['c'],'#1a0f1f',TEAL,'short','open',beard=True,arms=((1,690,470,8,4,0),(-1,tx+28,ty+10,-2,14,1)))
bigtile(tx+12,ty+2,12); hand(tx+27,ty+9,200,sk['c'],kq,-1)

# the sorting table: bright tiles for "close", dark ones for "far"
def crate(x,y,w,h,text,q):
    R2=random.Random(text)
    for i in range(9): bigtile(x+16+i*(w-32)/8,y-4+R2.uniform(-9,5),R2.uniform(-28,28),q if i%3 else lighten(q,.12),25)
    s.rect(x+4,y+6,w,h,NIGHT,r=5,opacity=.3); s.rect(x,y,w,h,'#c9742c',r=5); s.rect(x,y,w,h*.47,'#ffb35c',r=4); s.rect(x,y+h*.52,w,h*.44,'#ffb35c',r=4)
    for v in (x+6,x+w-14): s.rect(v,y,8,h,'#e08b3c'); s.circle(v+4,y+12,2.6,'#8a4b2a'); s.circle(v+4,y+h-12,2.6,'#8a4b2a')
    s.rect(x+20,y+8,w-40,h-16,'#fff6e0',r=8); s.label(x+w/2,y+h/2,text,size=38,weight=800,color=INK)
TY=484
s.rect(1236,549,96,33,'#c9742c',r=4); s.rect(1236,549,96,14,'#ffb35c',r=4); s.rect(1236,565,96,14,'#f09a48',r=3); s.rect(1310,549,22,33,'#a85a1e',r=4,opacity=.5)
person(1281,551,.90,1,sk['d'],'#8a4b2a',TEAL,'bob','joy',arms=((-1,1236,398,-14,6,1),(1,1338,418,12,2,1)))
bigtile(1230,380,-10,z=30); hand(1236,396,-100,sk['d'],.9); bigtile(1344,400,14,'#4a2fc0',30); hand(1338,416,-70,sk['d'],.9,-1)
s.poly([(1096,584),(1460,584),(1484,570),(1120,570)],NIGHT,opacity=.25)
for x in (1112,1428): s.rect(x,TY+10,16,90,'#7a3fd0'); s.rect(x+9,TY+10,7,90,'#5a2ba6')
s.rect(1096,TY,364,20,'#8d5cf0',r=5); s.rect(1096,TY,364,7,'#b79af7',r=3)
crate(1106,418,142,66,'close','#ffdf45'); crate(1314,418,142,66,'far','#3f28a8')

# ================================================================== the basket: notes on their way up
BY=376
note(1050,283,62,72,13,'tiles'); hand(1067,254,118,sk['c'],kp,-1)
def basket(x,y):
    note(x-38,y-62,64,76,-14,'pair2',1); note(x+6,y-50,66,70,4,'pair',.86)
    s.path(f'M{x-62} {y-26}C{x-58} {y-104} {x+58} {y-104} {x+62} {y-26}',stroke=INK,sw=15); s.path(f'M{x-62} {y-26}C{x-58} {y-104} {x+58} {y-104} {x+62} {y-26}',stroke='#e08b3c',sw=8); s.path(f'M{x-61} {y-34}C{x-58} {y-66} {x-30} {y-85.5} {x} {y-85.5}',stroke='#ffc98a',sw=3)
    B=f'M{x-68} {y-30}H{x+68}L{x+52} {y+44}Q{x} {y+52} {x-52} {y+44}Z'; s.path(B,INK,stroke=INK,sw=8); s.path(B,'#ffa94f'); cp=s.clip(f'<path d="{B}"/>'); s.raw(f'<g clip-path="{cp}">')
    for j in range(5):
        for i in range(9):
            X=x-72+i*17+(8 if j%2 else 0); Y=y-28+j*15; s.rect(X,Y,15,13,'#ffbd72' if (i+j)%2 else '#f08d38',r=4)
    s.path(f'M{x+30} {y-34}Q{x+34} {y+10} {x+14} {y+52}H{x+80}V{y-34}Z','#a8501a',opacity=.35); s.raw('</g>'); s.rect(x-74,y-38,148,16,INK,r=8); s.rect(x-71,y-35,142,10,'#e08b3c',r=5); s.rect(x-68,y-34,90,4,'#ffc98a',r=2)
BY=376
basket(1004,BY)
s.circle(1004,BY-90,7,INK)

# ================================================================== ground floor: fire engine
def engine(x,y,k):
    RD,RDD,RDL='#f0323f','#b51c3d','#ff8188'
    with s.at(x,y,k):
        s.ellipse(236,4,262,13,NIGHT,opacity=.35)
        s.rect(6,-52,456,26,'#2a1a5e',r=6)
        for u in (92,374): s.circle(u,-38,44,'#180a45')
        # ladder on the roof
        s.rect(-6,-214,8,30,'#8f80d6'); s.rect(250,-214,8,30,'#8f80d6')
        for u in range(-24,300,26): s.rect(u,-236,7,30,'#e39a0c')
        s.rect(-34,-240,344,9,'#ffc22e',r=4); s.rect(-34,-212,344,9,'#ffc22e',r=4); s.rect(-34,-240,344,3,'#ffe89a',r=1.5)
        # body
        s.path('M8 -188H290V-46H8a8 8 0 0 1 -8 -8V-180a8 8 0 0 1 8 -8Z',RD); s.rect(0,-190,292,11,'#e7e0ff',r=4); s.rect(0,-182,292,4,'#a99be0')
        for u,w in ((14,86),(108,72)):
            s.rect(u,-168,w,82,'#a99be0',r=5)
            for v in range(8): s.rect(u+4,-164+v*9.6,w-8,7,'#e7e0ff' if v%2 else '#cfc4fb',r=2)
            s.rect(u+w/2-12,-92,24,5,'#5a41b0',r=2)
        s.rect(190,-168,90,104,'#3b2a86',r=6); s.rect(194,-164,82,96,'#4d3aa6',r=5)
        for (u,v),q in zip(((212,-146),(236,-146),(260,-146)),('#ffd93b','#2fd6b5','#ff7ab8')): s.circle(u,v,9.5,'#fff6e0'); s.path(f'M{u-6.5} {v+2}a7 7 0 0 1 13 0',stroke=q,sw=3.4); s.line(u,v,u+4,v-5,INK,2.4)
        for (u,q) in ((210,'#ff5a6a'),(235,'#ffc22e'),(260,'#27b4f0')): s.circle(u,-112,8.5,q); s.circle(u-2.5,-114.500,2.6,'#ffffff'); s.rect(u-9,-96,18,18,'#cfc4fb',r=9); s.circle(u,-87,5.5,'#2a1a5e')
        s.path('M0 -78H292V-46H8a8 8 0 0 1 -8 -8Z',RDD); s.rect(0,-80,292,12,'#ffe14d'); s.rect(0,-76,292,4,'#ffffff')
        # cab
        s.path('M298 -46V-206Q298 -224 316 -224H414Q430 -224 435 -210L458 -132Q466 -124 466 -112V-46Z',RD); s.path('M298 -78H466V-46H298Z',RDD); s.path('M440 -194L458 -132Q466 -124 466 -112V-78H446V-128Z',RDD); s.rect(298,-80,168,12,'#ffe14d'); s.rect(298,-76,168,4,'#ffffff'); s.rect(290,-206,9,160,'#2a1a5e')
        s.path('M312 -212H404',stroke=RDL,sw=6)
        s.rect(312,-200,58,68,'#2a1a5e',r=7); s.rect(316,-196,50,60,s.grad('#8fe3ff','#4fb0f5',angle=60),r=5); s.path('M384 -200H416Q422 -200 424 -194L442 -138Q443 -132 437 -132H384Q378 -132 378 -138V-194Q378 -200 384 -200Z','#2a1a5e'); s.path('M386 -196H414Q418 -196 420 -192L436 -140Q437 -136 433 -136H386Q382 -136 382 -140V-192Q382 -196 386 -196Z',s.grad('#8fe3ff','#4fb0f5',angle=60))
        s.path('M322 -150L346 -192H356L332 -150Z','#ffffff',opacity=.55)
        s.path('M372 -128V-84M304 -128V-84',stroke=RDD,sw=3); s.rect(352,-116,16,6,'#e7e0ff',r=3); s.rect(384,-116,16,6,'#e7e0ff',r=3)
        s.rect(326,-240,84,17,'#2a1a5e',r=6); s.rect(330,-238,36,12,'#ff5a6a',r=5); s.rect(370,-238,36,12,'#4fc4ff',r=5); s.rect(334,-236,14,4,'#ffd0d4',r=2); s.rect(374,-236,14,4,'#e0f6ff',r=2)
        s.circle(458,-98,9,'#fff6c9'); s.circle(458,-98,9,'none',stroke='#cfc4fb',sw=4); s.rect(444,-62,38,24,'#cfc4fb',r=6); s.rect(444,-50,38,12,'#8f80d6',r=6)
        for u in (92,374):
            s.circle(u,-36,37,'#2a1a5e'); s.circle(u,-36,31,'#3d2b85'); s.circle(u,-36,20,'#e7e0ff'); s.path(f'M{u} -56a20 20 0 0 1 0 40a30 30 0 0 0 0 -40Z','#a99be0'); s.circle(u,-36,8,'#ff5a6a')
            for v in range(6): s.circle(u+14*cos(rad(v*60)),-36+14*sin(rad(v*60)),2.3,'#5a41b0')
def dog(x,y,k,flip=False):
    """a Dalmatian's head, looking out of the cab"""
    with s.at(x,y,k,0,flip):
        s.path('M-16 34C-20 12 -18 0 0 0S20 12 18 34Z','#ffffff'); s.path('M4 2C18 4 20 16 18 34H8Z','#d9cffc'); s.rect(-19,20,38,9,'#ff5a6a',r=4); s.circle(0,28,5,'#ffd23f')
        s.path('M-24 -26C-26 -50 26 -50 24 -26C24 -10 16 2 0 2S-24 -10 -24 -26Z','#ffffff'); s.path('M10 -42C28 -38 26 -10 6 2C-2 3 -6 1 -9 0C8 -6 14 -24 10 -42Z','#d9cffc'); s.path('M-20 -40C-36 -42 -38 -20 -30 -8C-24 -10 -20 -22 -16 -34Z',INK); s.path('M20 -40C36 -42 38 -20 30 -8C24 -10 20 -22 16 -34Z',INK)
        for u,v,r in ((-7,-40,3.4),(6,-37,2.6),(-15,-10,2.8),(13,-6,2.4),(-6,10,3.4),(9,12,2.8)): s.circle(u,v,r,INK)
        s.ellipse(-8,-24,3.4,4.8,INK); s.ellipse(8,-24,3.4,4.8,INK); s.circle(-9,-26,1.3,'#ffffff'); s.circle(7,-26,1.3,'#ffffff'); s.ellipse(0,-13,5.6,4,INK); s.path('M-8 -7Q-4 -3 0 -7Q4 -3 8 -7',stroke=INK,sw=2.6); s.path('M-3.500 -4.500H3.500V1a3.500 3.500 0 0 1 -7 0Z','#ff7f9d')
EX,EK=1140,.945
s.rect(1386,612,130,30,NIGHT,r=6,opacity=.3); s.rect(1380,606,132,30,'#5a41d6',r=6); s.rect(1380,606,132,9,'#8d74f0',r=5)
for i in range(7): s.poly([(1382+i*19,634),(1391+i*19,634),(1385+i*19,641),(1376+i*19,641)] if i else [(1380,634),(1391,634),(1385,641),(1380,641)],'#ffd23f')
shelf_(1118,673,250)
for x,q,f in ((1158,'#ff4d5e',1),(1244,'#14b096',0),(1330,'#ffc22e',-1)): helmet(x,683,.86,f,q)
engine(EX,F3B-10,EK)
cp=s.clip(f'<path d="{"M386 -196H414Q418 -196 420 -192L436 -140Q437 -136 433 -136H386Q382 -136 382 -140V-192Q382 -196 386 -196Z"}" transform="translate({EX} {F3B-10}) scale({EK})"/>'); s.raw(f'<g clip-path="{cp}">'); dog(EX+409*EK,F3B-10-152*EK,.9); s.raw('</g>')

def extinguisher(x,y,k):
    with s.at(x,y,k):
        s.path('M-30 -44C-50 -20 -40 20 -26 40',stroke=INK,sw=8); s.rect(-20+5,-30+7,44,92,NIGHT,r=14,opacity=.22); s.rect(-22,-30,44,92,'#f0323f',r=14); s.path('M10 -30A14 14 0 0 1 22 -16V48a14 14 0 0 1 -14 14H-4C10 40 14 0 10 -30Z','#b51c3d'); s.path('M-13 -14V26',stroke='#ff9aa0',sw=6)
        s.rect(-13,-2,26,26,'#fff6e0',r=4); s.path('M0 1C7 8 9 12 6 18Q0 24 -6 18C-9 13 -3 10 0 1Z','#ff8a1f'); s.rect(-9,-46,18,18,'#cfc4fb',r=3); s.path('M-28 -48H12L22 -58',stroke=INK,sw=8); s.circle(-27,42,6,INK)
extinguisher(222,786,1.02)
# the crew member who pulls the rope
person(1122,F3B-18,.92,-1,sk['b'],'#e8a13a',GOLD,'short','open',lean=9,arms=((1,1066,803,16,12,1),(-1,1064,745,4,14,1)),feet=((-20,0),(22,0)))
s.path('M1058 806C1056 850 1046 884 1066 896C1096 908 1108 882 1084 880C1062 880 1066 904 1100 908',stroke='#c99a55',sw=8); s.path('M1058 806C1056 850 1046 884 1066 896C1096 908 1108 882 1084 880C1062 880 1066 904 1100 908',stroke='#f7d9a0',sw=5)

# ================================================================== ground floor: the 3D shape
OX,OY=464,F3B-11
s.ellipse(OX+4,OY-2,196,17,NIGHT,opacity=.30)
kg=.92
person(OX+26,OY-10,kg,1,sk['a'],'#2a1230',GOLD,'short','joy',arms=(),legs=False,hip=OY-62)
HO=[(OX+x,OY-y,z) for x,y,z in FOLD]
S3,T3,N3=tube(HO,54)
a0=math.degrees(math.atan2(-T3[0][1],-T3[0][0])); a1=math.degrees(math.atan2(T3[-1][1],T3[-1][0])); hose_end(S3[0],a0,54,'coupling'); hose_end(S3[-1],a1,54,'nozzle')

def meet(x,y,z): spark(x,y,z+7,INK); spark(x,y,z,'#fff6c9'); s.circle(x,y,z*.2,'#ffb300')
meet(OX+91,OY-62,21)
person(666,F3B-14,.80,-1,sk['e'],'#241040',GOLD,'bun','open',lean=-6,look=(-1,-3),arms=((1,705,760,16,10,1),(-1,606,846,-4,12,1)),feet=((-24,0),(20,0)))

# ================================================================== Chip slides down the pole with a note
CX,CY,CS,CR=812,566,214,-7; K_=CS/200
CG='#ffc22e'
def chippt(u,v): a=rad(CR); return CX+(u*cos(a)-v*sin(a))*K_,CY+(u*sin(a)+v*cos(a))*K_
for dx,y0,y1 in ((-96,360,440),(-52,330,424),(0,318,404),(52,336,420)): s.line(CX+dx+14,y0,CX+dx+14,y1,'#8d74f0',6)
shR=chippt(94,18); hR=(PX+2,CY-92)
s.chip(CX,CY,CS,pose='run',mood='joy',color=CG,shoes='#ff5a6a',shadow=False,arms=False,flip=True,rotate=CR,look=(3,4))
with s.at(CX,CY,K_,CR): helmet(0,-46,2.25,0,'#ff4557')
s.arm(*shR,shR[0]+46,CY-20,*hR,CS,color=CG); s.glove(*hR,CS)
shL=chippt(-94,18); hL=(690,CY+104)
note(hL[0]-30,hL[1]+30,108,80,-8,'pair',1.06)
s.arm(*shL,shL[0]-52,CY+42,*hL,CS,color=CG); s.glove(*hL,CS)

# ================================================================== words
sign(214,97,'Letters','#ff5a6a'); sign(224,314,'Flat map','#17b394'); sign(232,634,'3D shape','#ffb01f')

NX=844
s.rect(NX-138+6,34+9,276,112,NIGHT,r=14,opacity=.4); s.rect(NX-138,34,276,112,'#7a55e8',r=14); s.rect(NX-138,34,276,106,'#a98bff',r=14); s.rect(NX-131,41,262,92,'#fff6e0',r=9)
s.label(NX,87,'Notes go\nboth ways',size=39,weight=800,color=INK,lh=1.08)
for x,sg,q in ((NX-111,1,'#ff5a6a'),(NX+111,-1,'#14b096')): s.poly([(x-6,87-26*sg),(x+6,87-26*sg),(x+6,87+4*sg),(x+13,87+4*sg),(x,87+27*sg),(x-13,87+4*sg),(x-6,87+4*sg)],q,q,3)
s.save('/home/user/sky-book/art/washington-baker-1.svg')
