import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import numpy as np
# Wonder3D: a fan of six stained glass windows. Every owl is the same 3D model, really turned to six angles; the rainbow panes take
# each piece's color from the direction that the piece truly faces (violet = front, pink and teal = the two sides, green = back).
s=Scene('texas-am-wang-2','sunflower',title='One photo, six windows, one solid owl',
  desc='In a stained glass workshop, a half circle of six windows shows one owl from six angles, each time in full color and in rainbow colors. At the center Chip carves a solid owl from a block of wood, next to the one photo that started it.')
c=s.c; INK=c.ink; rad=math.radians
RASP,GREEN,VIOLET,GOLD,CREAM='#e8446a','#1fa67a','#7a53e0','#ffc933','#fffbe6'
LEAD='#2a1240'

# ================================================================== outlines from pixel masks (marching squares, then simplified)
SEG={1:'LT',2:'TR',3:'LR',4:'RB',5:'LTRB',6:'TB',7:'LB',8:'BL',9:'BT',10:'TRBL',11:'BR',12:'RL',13:'RT',14:'TL'}
def blur(f,n):
    for _ in range(n):
        f=(np.roll(f,1,0)+2*f+np.roll(f,-1,0))/4; f=(np.roll(f,1,1)+2*f+np.roll(f,-1,1))/4
    return f
def trace(f,lev=.5):
    b=f>=lev; k=b[:-1,:-1]*1+b[:-1,1:]*2+b[1:,1:]*4+b[1:,:-1]*8; ys,xs=np.nonzero((k>0)&(k<15)); nxt={}
    for y,x in zip(ys.tolist(),xs.tolist()):
        E={'T':(0,y,x),'R':(1,y,x+1),'B':(0,y+1,x),'L':(1,y,x)}; q=SEG[int(k[y,x])]
        for i in range(0,len(q),2): nxt[E[q[i]]]=E[q[i+1]]
    def pt(e):
        k_,y,x=e; a=f[y,x]; d=(f[y,x+1] if k_==0 else f[y+1,x])-a; t=(lev-a)/d if d else .5; return (x+t,y) if k_==0 else (x,y+t)
    out=[]
    while nxt:
        s0,e=nxt.popitem(); L=[pt(s0)]
        while e!=s0:
            L.append(pt(e)); e=nxt.pop(e,s0)
        out.append(np.array(L))
    return out
def rdp(P,tol):
    n=len(P)
    if n<5: return P
    i1=int(np.argmax(((P-P[0])**2).sum(1))); keep={0,i1}; st=[(0,i1),(i1,n)]; Q=np.vstack([P,P[:1]])
    while st:
        a,b=st.pop()
        if b-a<2: continue
        A,d=Q[a],Q[b]-Q[a]; L=math.hypot(*d); R_=Q[a+1:b]-A
        h=np.abs(R_[:,0]*d[1]-R_[:,1]*d[0])/L if L>1e-9 else np.hypot(R_[:,0],R_[:,1]); j=int(np.argmax(h))
        if h[j]>tol: m=a+1+j; keep.add(m); st+=[(a,m),(m,b)]
    return P[sorted(i for i in keep if i<n)]
def outline(mask,k,ox,oy,tol=.3,n=2,minarea=25,pad=8):
    """svg path of a pixel mask; k = canvas units per pixel; pixel ox,oy becomes 0,0"""
    ys,xs=np.nonzero(mask)
    if len(ys)<8: return ''
    y0,x0=ys.min()-pad,xs.min()-pad; g=np.zeros((ys.max()+pad+1-y0,xs.max()+pad+1-x0)); g[ys-y0,xs-x0]=1; d=''
    for L in trace(blur(g,n)):
        x,y=L[:,0],L[:,1]
        if .5*abs((x*np.roll(y,-1)-y*np.roll(x,-1)).sum())<minarea: continue
        d+='M'+'L'.join(f'{f1((a+x0-ox)*k)} {f1((b+y0-oy)*k)}' for a,b in rdp(L,tol/k))+'Z'
    return d

# ================================================================== the owl: one 3D model made of rounded solids (x right, y up, z toward us)
def rotx(a): q,w=math.cos(rad(a)),math.sin(rad(a)); return np.array([[1,0,0],[0,q,-w],[0,w,q]])
def roty(a): q,w=math.cos(rad(a)),math.sin(rad(a)); return np.array([[q,0,w],[0,1,0],[-w,0,q]])
def rotz(a): q,w=math.cos(rad(a)),math.sin(rad(a)); return np.array([[q,-w,0],[w,q,0],[0,0,1]])
hx=lambda h: np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
hexc=lambda v: '#%02x%02x%02x'%tuple(int(max(0,min(255,round(q)))) for q in v)
PARTS=[]
def ell(q,r,M=None): return ('e',np.array(q,float),np.array(r,float),np.eye(3) if M is None else M)
def pl(n,h): n=np.array(n,float); return ('p',n/np.linalg.norm(n),h)
def part(name,*prims,keep=None): PARTS.append((name,prims,keep))
def wingtip(q): z,y=q[...,2],q[...,1]; return z<1.02-1.45*np.clip((-.05-y)/.95,0,1)**1.35      # the front edge sweeps back to a point
part('body',ell((0,-.30,0),(.71,.82,.58))); part('head',ell((0,.54,.01),(.75,.54,.57)))
for sx in (-1,1):
    n='L' if sx<0 else 'R'; E=rotz(-sx*30); off=E@np.array([.17,0,0]); q=np.array((sx*.50,.98,.06))
    part('wing'+n,ell((sx*.54,-.27,-.10),(.27,.80,.52),rotx(15)@rotz(sx*5)),keep=wingtip)
    part('ear'+n,ell(q+off,(.335,.40,.15),E),ell(q-off,(.335,.40,.15),E))
    part('disc'+n,ell((sx*.305,.56,.34),(.37,.38,.25),roty(sx*8))); part('eye'+n,ell((sx*.285,.585,.485),(.225,.225,.155),roty(sx*10)))
    for t in (-1,0,1): part('toe'+n,ell((sx*.26+t*.115,-1.09,.36-abs(t)*.03),(.066,.075,.20),roty(t*14)))
part('beak',ell((0,.40,.60),(.10,.20,.14),rotx(-16))); part('tail',ell((0,-.98,-.46),(.27,.40,.09),rotx(32)))
BLOCK=('block',(pl((1,.08,.16),1.00),pl((.10,.10,1),.44),pl((0,-1,0),1.165),pl((-.16,1,.10),-.62),pl((-1,0,-.1),-.53),pl((0,0,-1),.62),pl((.72,.70,.12),.22),pl((.62,.10,.78),.76),pl((.30,.74,.60),-.12)),None)
def view(yaw,pitch=0,W=440,H=560,scale=200,yc=-.02,block=False):
    """look at the owl from the side given by yaw (0 = front, 180 = back); returns part numbers, normals, local points, depth"""
    u,v=np.meshgrid((np.arange(W)+.5-W/2)/scale,-(np.arange(H)+.5-H/2)/scale+yc)
    R=roty(yaw)@rotx(-pitch); right,up,tow=R@np.array([1,0,0]),R@np.array([0,1,0]),R@np.array([0,0,1])
    o=u[...,None]*right+v[...,None]*up+4*tow; d=-tow; best=np.full((H,W),1e9); ID=np.full((H,W),-1); N=np.zeros((H,W,3)); Lp=np.zeros((H,W,3))
    for k,(name,prims,keep) in enumerate(PARTS+([BLOCK] if block else [])):
        tin=np.full((H,W),-1e9); tout=np.full((H,W),1e9); nn=np.zeros((H,W,3)); lp=np.zeros((H,W,3))
        for j,pr in enumerate(prims):
            if pr[0]=='e':
                _,q,r,M=pr; oo=((o-q)@M)/r; dd=(M.T@d)/r; A=dd@dd; B=oo@dd; C=(oo*oo).sum(-1)-1; D=B*B-A*C; ok=D>0; w=np.sqrt(np.maximum(D,0))
                a=np.where(ok,(-B-w)/A,1e9); b=np.where(ok,(-B+w)/A,-1e9); pt=oo+a[...,None]*dd; nv=(pt/r)@M.T; nv/=np.linalg.norm(nv,axis=-1,keepdims=True)+1e-9
            else:
                _,n,h=pr; den=n@d; b0=h-o@n; pt=np.full((H,W,3),float(j)); nv=np.broadcast_to(n,(H,W,3))
                a,b=(b0/den,np.full((H,W),1e9)) if den<0 else (np.full((H,W),-1e9),b0/den if den>0 else np.where(b0>=0,1e9,-1e9))
            m=a>tin; tin=np.where(m,a,tin); nn[m]=nv[m]; lp[m]=pt[m]; tout=np.minimum(tout,b)
        if len(prims)==2: lp=((o+np.clip(tin,-9,9)[...,None]*d)-(prims[0][1]+prims[1][1])/2)@prims[0][3]
        hit=tin<tout
        if keep is not None: hit&=keep(lp)
        m=hit&(tin<best); best=np.where(m,tin,best); ID=np.where(m,k,ID); N[m]=nn[m]; Lp[m]=lp[m]
    return ID,N,Lp,best,(right,up,tow)
def scallop(a,t,deep=.60,flat=.5):
    """roof-tile feathers: row, column, and height above the feather's lower rim"""
    row=np.full(a.shape,-99); col=np.zeros(a.shape,int); rim=np.zeros(a.shape)
    for j in range(int(np.floor(t.min()))-2,int(np.ceil(t.max()))+2):
        q=np.round(a-(j%2)*.5); ds=a-(j%2)*.5-q; reach=j+flat+deep*np.sqrt(np.maximum(0,1-(2*ds)**2))
        m=(row==-99)&(t<reach); row=np.where(m,j,row); col=np.where(m,q.astype(int),col); rim=np.where(m,reach-t,rim)
    return row,col,rim
BR=['#a9562a','#8c421f','#c97238']; TE=['#17a596','#3ad3ba','#0e7f80']; GO=['#ffc933','#ffe59a','#f9a822']; RA=['#e8446a','#c22f57','#ff7d97']
WOOD=['#dba45f','#f0c483','#c58a48','#fbdca8','#d29a56','#c08544','#f6d093','#e2ae6a','#fbe3b6']
def pieces(ID,L,fine=False):
    """cut the owl into pieces of glass (or feathers); a piece number per pixel and a color per piece ('+' = pale rim of a feather)"""
    pid=np.full(ID.shape,-1); cols={}
    def put(m,key,colf):
        for u in np.unique(key[m]): k=len(cols); pid[m&(key==u)]=k; cols[k]=colf(int(u))
    def feathers(m,a,t,pal,shift=0):
        row,col,rim=scallop(a,t); key=(row+50)*200+(col+50)*2+((rim<.17) if fine else 0); put(m,key,lambda u: ('+' if u%2 else '')+pal[(u//200+(u%200)//2+shift)%len(pal)])
    for i,(n,_,_) in enumerate(PARTS+[BLOCK]):
        m=ID==i
        if not m.any(): continue
        x,y,z=L[...,0],L[...,1],L[...,2]; az=np.degrees(np.arctan2(x,z)); sx=-1 if n[-1]=='L' else 1; f=np.ones(ID.shape,int)
        if n=='body': fr=np.abs(az)<108; feathers(m&fr,az/36.,(.62-y)/.27,GO); feathers(m&~fr,az/36.,(.62-y)/.27,BR)
        elif n=='head':
            v=(z>.1)&(np.abs(x)<.10+.62*np.clip(y+.05,0,1)); top=y>.93; put(m&v,(x>0).astype(int),lambda u: RA[u]); put(m&~v&top,f,lambda u: BR[0]); feathers(m&~v&~top,az/45.,(1.02-y)/.42,BR,1)
        elif n[:4]=='disc': a=np.degrees(np.arctan2(y,x)); put(m,(np.floor((a+180+18)/36)%10).astype(int),lambda u: ['#fff3cb','#ffd86b'][u%2])
        elif n[:3]=='eye': q=np.hypot(x,y); put(m,np.where(q<.54,0,np.where(q<.86,1,2)),lambda u: ['#2a1248','#ff9a1f','#fffdf2'][u])
        elif n[:4]=='wing':
            w=(z+1)/.40; t=(.95-y)/.36; up=t<2.35+.5*np.sqrt(np.maximum(0,1-((w%1)*2-1)**2)); feathers(m&up,z*1.75,t,TE); put(m&~up,np.floor(w).astype(int),lambda u: [RA[0],TE[2],GO[0],TE[0],RA[1],TE[1]][u%6])
        elif n[:3]=='ear': put(m,(x*sx>0).astype(int),lambda u: RA[u])
        elif n[:3]=='toe': put(m,f,lambda u: '#ff8f2a')
        elif n=='beak': put(m,(x>.05).astype(int),lambda u: ['#ffa53a','#f07d18'][u])
        elif n=='tail': put(m,np.floor((x+1)/.67).astype(int),lambda u: RA[u%3])
        else: put(m,np.round(x).astype(int),lambda u: WOOD[u%9])
    return pid,cols
FACE=[((0,0,1),'#8f7dff'),((0,0,-1),'#a6c92e'),((1,0,0),'#ff6f93'),((-1,0,0),'#10b9ab'),((0,1,0),'#8dffa6'),((0,-1,0),'#7a1fa8')]      # color of each direction
def cube(n): return sum(max(0,float(n@np.array(a,float)))**2*hx(q) for a,q in FACE)
def lighting(ID,N,best,ax,scale):
    """toon light from the top left: brightness, and where one part throws a shadow on another"""
    l=np.array([-.52,.62,.59]); l/=np.linalg.norm(l); lam=np.stack([N@ax[0],N@ax[1],N@ax[2]],-1)@l; near=np.where(ID>=0,-best,-1e9); H,W=ID.shape; occ=np.zeros(ID.shape,bool); yy,xx=np.mgrid[0:H,0:W]
    for q in np.arange(3,90,2.5)*scale/360:
        X=np.clip(np.round(xx+l[0]*q).astype(int),0,W-1); Y=np.clip(np.round(yy-l[1]*q).astype(int),0,H-1); occ|=near[Y,X]>near+(l[2]*q+2.2)/scale
    return lam,occ&(ID>=0)
def solid(x,y,unit,yaw,pitch=9,scale=360,block=False,fine=True,tol=.3,W=760,H=960):
    """the owl as a solid thing with light and shadow; x,y = its middle, unit = canvas units per owl unit"""
    ID,N,L,z,ax=view(yaw,pitch,W,H,scale,0,block); pid,cols=pieces(ID,L,fine); lam,occ=lighting(ID,N,z,ax,scale); k=unit/scale; on=ID>=0; g={}
    O=lambda m,n=2,a=25,t=tol: outline(m,k,W/2,H/2,t,n,a)
    with s.at(x,y):
        s.path(O(on),'#8c421f')
        for j,q in cols.items(): g.setdefault(q,[]).append(O(pid==j))
        for q,ds in g.items():
            f=lighten(q[1:],.5) if q[0]=='+' else q; s.path(''.join(ds),f,stroke=f,sw=.8)
        s.path(O(((lam<.22)|occ)&on,6,120),'#5e1a70',opacity=.30); s.path(O((lam<-.12)&on,6,120),'#4a1466',opacity=.22); s.path(O((lam>.93)&~occ&on,6,90),'#ffffff',opacity=.30)
        R=roty(yaw)@rotx(-pitch)
        for sx in (-1,1):                        # a spark in each eye
            q=np.array((sx*.285,.585,.485))+roty(sx*10)@np.array((-.055,.075,.15)); X,Y=q@R[:,0]*unit,-(q@R[:,1])*unit; s.circle(X,Y,unit*.036,'#ffffff')

# ================================================================== the wall
s.rect(-2,-2,1604,1004,'#6b1742')
for j in range(12):
    for i in range(-1,18):
        x,y=i*96+(48 if j%2 else 0),j*46-6; q=['#8a2352','#952b5b','#7f1d4c','#8a2352'][(i*5+j*3)%4]
        if abs(((x+46-800)/760))**2+abs((y+20-925)/860)**2>1: s.rect(x,y,90,40,q,r=5); s.rect(x+5,y+4,60,4,lighten(q,.14),r=2)

# ================================================================== the fan of windows
CX,CY=800,925
RX=dict(A=817,B=793,C=585,D=561,E=368,F=348); RY=dict(A=905,B=881,C=649,D=625,E=419,F=399)
def P(k,a,g=None,f=0):
    """point on ring k (a letter) at angle a (0 = far left, 180 = far right); f moves it toward ring g"""
    rx,ry=RX[k],RY[k]
    if g: rx+=(RX[g]-rx)*f; ry+=(RY[g]-ry)*f
    return CX-rx*math.cos(rad(a)),CY-ry*math.sin(rad(a))
def arc(k,a0,a1,g=None,f=0,n=14): return [P(k,a0+(a1-a0)*i/n,g,f) for i in range(n+1)]
def ringline(k,col,sw,dr=0,op=None): s.path(f'M{CX-RX[k]-dr} {CY}A{RX[k]+dr} {RY[k]+dr} 0 0 1 {CX+RX[k]+dr} {CY}',stroke=col,sw=sw,cap='butt',opacity=op)
for i in range(38):                              # stone arch around the window
    a0,a1=i*180/38,(i+1)*180/38; p=lambda q,a: (CX-(RX['A']+q)*math.cos(rad(a)),CY-(RY['A']+q)*math.sin(rad(a))); s.poly([p(0,a0),p(0,a1),p(54,a1),p(54,a0)],['#f0a56b','#e2905a'][i%2],stroke='#6b1742',sw=5)
s.path(f'M{CX-818} {CY}A818 905 0 0 1 {CX+818} {CY}Z','#b8621b')
RNG=random.Random(11)
for w in range(6):                               # glass behind the owls, in quiet tints
    a0,a1=30*w,30*w+30
    for (o,i,cols,ln,na,nf) in (('B','C',['#7cd0ff','#8dd7ff','#6cc6fb','#9fdfff'],'#4aa3e0',4,2),('D','E',['#23135a','#2a186a','#1d0f4d','#271562'],'#43309a',3,2)):
        cuts=[a0]+[a0+30*(q+RNG.uniform(-.16,.16))/na for q in range(1,na)]+[a1]
        for q in range(na):
            b0,b1=cuts[q],cuts[q+1]; m=RNG.uniform(.36,.64); lv=[0,m,1]
            for r in range(nf): s.poly(arc(o,b0,b1,i,lv[r],4)+arc(o,b1,b0,i,lv[r+1],4),RNG.choice(cols),stroke=ln,sw=3)
s.path(f'M{CX-RX['F']} {CY}A{RX['F']} {RY['F']} 0 0 1 {CX+RX['F']} {CY}Z','#ffd23f')
HX,HY=800,742                                    # the evening sun in the center: glass rays behind the solid owl
cp=s.clip(f'<path d="M{CX-RX['F']} {CY}A{RX['F']} {RY['F']} 0 0 1 {CX+RX['F']} {CY}Z"/>'); s.raw(f'<g clip-path="{cp}">')
for i in range(30):
    a,b=rad(i*12),rad(i*12+12); s.poly([(HX,HY),(HX+640*math.cos(a),HY+640*math.sin(a)),(HX+640*math.cos(b),HY+640*math.sin(b))],'#ffb08a' if i%2 else '#ff9e78',stroke='#ec7f5c',sw=2.5)
s.circle(HX,HY,232,'#ffc29c'); s.circle(HX,HY,188,'#ffd2ae'); s.raw('</g>')

for (o,i,a,b,f0,f1_,op) in (('B','C',33,38,.04,.96,.30),('B','C',40.5,42.5,.04,.96,.30),('B','C',63,67,.04,.96,.26),('B','C',113,117,.04,.96,.30),('B','C',143,147,.04,.96,.26),('B','C',152,157,.04,.96,.28),('D','E',3,8,.05,.95,.10),('D','E',33,38,.05,.95,.10),('D','E',112,117,.05,.95,.10),('D','E',141,146,.05,.95,.10),('D','E',172,176,.05,.95,.10)):
    s.poly([P(o,a,i,f0),P(o,b,i,f0),P(o,b+3,i,f1_),P(o,a+3,i,f1_)],'#ffffff',opacity=op)

# ================================================================== six views, two panes each
YAW=(-90,-45,0,45,90,180); K=.40; OWL=[]
for i,yaw in enumerate(YAW):
    ID,N,L,_,_=view(yaw); pid,cols=pieces(ID,L); G=[]; ys,xs=np.nonzero(ID>=0); ox,oy=(xs.min()+xs.max()+1)/2,(ys.min()+ys.max()+1)/2
    sil=outline(ID>=0,K,ox,oy); s.defs.append(f'<path id="{s._uid}s{i}" d="{sil}"/>')
    for k,col in cols.items():
        m=pid==k; d=outline(m,K,ox,oy)
        if not d: continue
        n=N[m].mean(0); n/=np.linalg.norm(n); j=f'{s._uid}o{i}p{k}'; s.defs.append(f'<path id="{j}" d="{d}"/>'); G.append((j,col,hexc(cube(n)*.93+255*.07)))
    OWL.append(((ys.max()-ys.min()+1)*K,G))
def owl(i,x,y,h,mode):
    """window owl i, h units tall; mode 0 = full color, 1 = the way each piece faces"""
    H0,G=OWL[i]; k=h/H0
    with s.at(x,y,round(k,4)):
        glow='#7a63ea' if mode else '#e4f6ff'
        s.raw(f'<use href="#{s._uid}s{i}" fill="{glow}" stroke="{glow}" stroke-width="14" stroke-linejoin="round"/><use href="#{s._uid}s{i}" fill="{LEAD}" stroke="{LEAD}" stroke-width="6" stroke-linejoin="round"/><g stroke="{LEAD}" stroke-width="{2.3 if mode else 2.6}" stroke-linejoin="round">'+''.join(f'<use href="#{j}" fill="{(a,b)[mode]}"/>' for j,a,b in G)+'</g>')
        for sx in (-1,1):
            if YAW[i] in (0,45,-45) and not mode:
                R=roty(YAW[i]); q=np.array((sx*.285,.585,.485))+roty(sx*10)@np.array((-.05,.07,.15)); s.circle(q@R[:,0]*200*K,-(q@R[:,1])*200*K,3.4,'#ffffff')
OUT=((133,728),(273,423),(574,211),(1000,207),(1310,408),(1469,750)); IN=((344,768),(460,565),(649,436),(951,434),(1130,548),(1259,781))
for w in range(6): owl(w,*OUT[w],200,0); owl(w,*IN[w],170,1)

# ================================================================== golden wooden frame
def bar(p,q,sw=18):
    s.line(*p,*q,'#8f4a14',sw+6); s.line(*p,*q,'#ee9b1f',sw); nx,ny=q[1]-p[1],p[0]-q[0]; L=math.hypot(nx,ny); nx,ny=nx/L*sw*.28,ny/L*sw*.28
    if ny>0 or (ny==0 and nx>0): nx,ny=-nx,-ny
    s.line(p[0]+nx,p[1]+ny,q[0]+nx,q[1]+ny,'#ffd563',5)
for a in (30,60,90,120,150): bar(P('B',a),P('C',a)); bar(P('D',a),P('E',a),16)
for k,g,sw in (('A','B',22),('C','D',22),('E','F',18)):
    m=((RX[k]+RX[g])/2-RX[k]); ringline(k,'#8f4a14',sw+8,m); ringline(k,'#ee9b1f',sw,m); ringline(k,'#ffd563',5,m+sw*.27)
for a in (30,60,90,120,150):
    for k,g in (('A','B'),('C','D'),('E','F')): x,y=P(k,a,g,.5); s.circle(x+1.5,y+3,9,'#8f4a14'); s.circle(x,y,8,'#ffe08a'); s.circle(x-2,y-2.5,2.6,'#ffffff')

# ================================================================== bench
BY=884
s.rect(-2,BY,1604,50,s.grad('#ffcf85','#f0ab55')); s.rect(-2,BY,1604,5,'#ffe3b0')
for y,x0,x1 in ((900,40,420),(912,300,640),(907,1120,1560),(921,900,1330),(923,30,250)): s.line(x0,y,x1,y,'#dd9343',4)
s.rect(-2,932,1604,72,'#c9742c'); s.rect(-2,932,1604,9,'#ffd99a'); s.rect(-2,941,1604,8,'#a55a1e')
for x,w in ((-30,214),(206,214),(956,300),(1278,350)):                  # drawers
    s.rect(x,958,w,60,'#9a5118',r=8); s.rect(x+5,963,w-10,60,'#d98436',r=6); s.rect(x+5,963,w-10,6,'#f0a75c',r=3); s.ellipse(x+w/2+2,988,15,12,'#8f4a14'); s.circle(x+w/2,984,12,'#ffd563'); s.circle(x+w/2-4,980,4,'#ffffff')

# ================================================================== hanging glass lamps in the corners
def lamp(x,y,k,cols,flip=False):
    with s.at(x,y,k,0,flip):
        s.circle(0,40,150,'#ffd98a',opacity=.16); s.circle(0,40,112,'#ffe6a6',opacity=.20)
        s.line(0,-420,0,-84,'#3b1030',9); s.line(0,-420,0,-84,'#c98a2e',4)
        s.ellipse(0,64,40,18,'#fff7cc'); s.circle(0,66,21,'#ffffff')
        n=8; g=lambda t,f: ((-22+44*t)*(1-f)**1.0+(-106+212*t)*f+math.sin(math.pi*f)*(t-.5)*56, -74+122*f**1.18)      # t across, f down
        for r in range(3):
            for q in range(n):
                f0,f1_=r/3,(r+1)/3; a=[g((q)/n,f0+(f1_-f0)*z/4) for z in range(5)]; b=[g((q+1)/n,f0+(f1_-f0)*z/4) for z in range(5)]; col=cols[(q*2+r*3)%len(cols)]
                s.poly(a+b[::-1],lighten(col,.16) if q<3 else (col if q<6 else darken(col,.16)),stroke=LEAD,sw=3.5)
        for q in range(n): a,b=g(q/n,1),g((q+1)/n,1); s.path(f'M{f1(a[0])} {f1(a[1])}A{f1((b[0]-a[0])/2)} 15 0 0 0 {f1(b[0])} {f1(b[1])}Z',cols[(q*2+2)%len(cols)],stroke=LEAD,sw=3.5)
        s.path('M-30 -74C-28 -96 28 -96 30 -74Z','#c98a2e'); s.path('M4 -90C20 -90 29 -84 30 -74H10Z','#8f5a18'); s.circle(0,-96,8,'#ffd563'); s.path('M-70 -8Q-60 -34 -34 -50',stroke='#ffffff',sw=6,opacity=.55)
lamp(112,176,.92,['#ff7d97','#ffd23f','#3ad3ba','#8f7dff','#ffb03a']); lamp(1488,176,.92,['#3ad3ba','#ffd23f','#ff7d97','#a6c92e','#8f7dff'],True)

# ================================================================== glass, jar and tools on the bench
def slab(x,y,w,col,sk=22,h=9): s.poly([(x+sk,y-15),(x+w+sk,y-15),(x+w,y),(x,y)],lighten(col,.35)); s.rect(x,y,w,h,col); s.poly([(x+w,y),(x+w+sk,y-15),(x+w+sk,y-15+h),(x+w,y+h)],darken(col,.25)); s.line(x+26,y-5,x+58,y-5,'#ffffff',3,opacity=.8)
s.ellipse(112,925,116,9,'#a55a1e',opacity=.45)
for i,(x,w,q) in enumerate(((22,150,'#7a53e0'),(34,140,'#17a596'),(20,146,'#ffb52e'),(38,130,'#e8446a'))): slab(x,915-i*10,w,q)
def jar(x,y):
    s.ellipse(x+6,y,38,8,'#a55a1e',opacity=.45)
    for dx,top,col,kind in ((-15,-128,'#e8446a',0),(2,-146,'#1fa67a',1),(17,-120,'#ffb52e',2)):
        s.line(x+dx*.5,y-30,x+dx*1.5,y+top+26,'#e3b06a',8); X,Y=x+dx*1.6,y+top+22
        if kind==0: s.path(f'M{f1(X-8)} {Y+8}L{f1(X-3)} {Y-22}Q{f1(X+2)} {Y-34} {f1(X+6)} {Y-22}L{f1(X+8)} {Y+8}Z',col); s.rect(X-8,Y+4,16,12,'#d9d3ee')
        elif kind==1: s.rect(X-7,Y+6,14,12,'#c98a2e',r=3); s.poly([(X-9,Y+8),(X-9,Y-20),(X+9,Y-30),(X+9,Y+8)],'#dfe6f5'); s.poly([(X-9,Y-20),(X+9,Y-30),(X+9,Y-20),(X-9,Y-10)],'#ffffff')
        else: s.path(f'M{f1(X-9)} {Y+10}L{f1(X-9)} {Y-14}Q{f1(X)} {Y-34} {f1(X+9)} {Y-14}L{f1(X+9)} {Y+10}Z',col); s.rect(X-9,Y+4,18,12,'#d9d3ee')
    s.path(f'M{x-29} {y-60}V{y-6}a29 8 0 0 0 58 0V{y-60}Z','#1c86d1'); s.path(f'M{x+10} {y-60}V{y+1}q19 -1 19 -7V{y-60}Z','#125f9c'); s.ellipse(x,y-60,29,8,'#8ed2ff'); s.rect(x-29,y-38,58,13,'#ffd563')
jar(229,914)
def shard(x,y,w,h,q,seed):
    """an offcut of colored glass lying on the bench"""
    g=random.Random(seed); n=g.choice((3,4,4,5)); a0=g.uniform(0,6.28); P_=[(x+w*g.uniform(.82,1.1)*math.cos(a0+i*6.283/n),y+h*g.uniform(.82,1.1)*math.sin(a0+i*6.283/n)) for i in range(n)]
    s.poly([(u+3,v+6) for u,v in P_],'#8f4a14',opacity=.45); s.poly([(u,v+4) for u,v in P_],darken(q,.3),stroke=darken(q,.3),sw=2); s.poly(P_,q,stroke=lighten(q,.45),sw=2.5); m=[(x+(u-x)*.45-w*.12,y+(v-y)*.45-h*.12) for u,v in P_[:3]]; s.poly(m,'#ffffff',opacity=.45)
for i,(x,y,w,h,q) in enumerate(((290,920,25,9,'#10b9ab'),(322,901,22,8,'#ff7d97'),(352,921,26,9,'#8f7dff'),(384,902,21,8,'#a6c92e'),(412,922,23,8,'#ffb52e'),(1478,920,26,9,'#ff7d97'),(1512,902,21,8,'#10b9ab'),(1545,921,25,9,'#8f7dff'),(1578,903,20,8,'#ffb52e'))): shard(x,y,w,h,q,i+3)
# a mouse that is not sure about owls
with s.at(1373,912,.92):
    s.ellipse(4,1,44,8,'#a55a1e',opacity=.45); s.path('M34 -10C70 -4 74 -34 96 -26',stroke='#ff9fb8',sw=6); s.path('M-30 0C-40 -46 34 -58 40 0Z','#a9a3cf'); s.path('M14 -40C36 -34 40 -14 40 0H12C24 -14 24 -28 14 -40Z','#8781b4')
    s.circle(4,-50,17,'#a9a3cf'); s.circle(4,-50,10,'#ff9fb8'); s.path('M-46 -18C-44 -52 8 -58 12 -24C10 -6 -34 -4 -46 -18Z','#b9b4dc'); s.circle(-20,-54,18,'#b9b4dc'); s.circle(-20,-54,11,'#ffb3c6'); s.circle(-20,-31,7,NIGHT); s.circle(-22,-34,2.6,'#ffffff'); s.circle(-47,-19,5,'#ff7d97'); s.ellipse(-26,-2,9,5,'#ff9fb8'); s.path('M-24 -43q-8 -5 -13 0',stroke=NIGHT,sw=3)
# chisels and a pencil lying down, wood chips
def chisel(x,y,ang,L=150,col=RASP,k=1):
    """tip at x,y; ang = direction from the tip to the handle"""
    with s.at(x,y,k,ang):
        s.poly([(0,3),(16,-9),(L*.46,-7),(L*.46,8),(4,8)],'#dfe6f5'); s.poly([(0,3),(4,8),(L*.46,8),(L*.46,2),(10,2)],'#a9b4d6'); s.rect(L*.44,-9,12,19,'#ffd563',r=3); s.rect(L*.5,-12,L*.44,25,col,r=9); s.rect(L*.5,2,L*.44,11,darken(col,.25),r=5); s.line(L*.56,-6,L*.84,-6,lighten(col,.5),4); s.rect(L*.91,-13,13,27,'#ffd563',r=4)
s.ellipse(1236,926,92,6,'#a55a1e',opacity=.4); chisel(1150,922,-3,158,GREEN)
def curl(x,y,r,a=0,col='#f7cf8e'):
    with s.at(x,y,r/14,a): s.path('M-16 6C-18 -14 14 -18 14 0C14 12 -4 12 -3 1C-2 -6 7 -5 6 1',stroke=darken(col,.22),sw=7.5); s.path('M-16 5C-18 -15 14 -19 14 -1C14 11 -4 11 -3 0',stroke=col,sw=5)

# ================================================================== the one photo, held in a wooden block
def photo(x,y,w,h,rot):
    with s.at(x,y,1,rot):
        s.rect(-w/2+7,-h/2+9,w,h,'#8f4a14',r=8,opacity=.35); s.rect(-w/2,-h/2,w,h,'#ffffff',r=8); s.path(f'M{w/2-9} {-h/2}h1a8 8 0 0 1 8 8V{h/2-8}a8 8 0 0 1 -8 8H{-w/2+8}l0 -6H{w/2-9}Z','#d9d3ee'); a=w-22; b=h-44; X,Y=-a/2,-h/2+11
        cp=s.clip(f'<rect x="{f1(X)}" y="{f1(Y)}" width="{f1(a)}" height="{f1(b)}" rx="4"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(X,Y,a,b,s.grad('#8fe3d0','#c9f5e4')); s.rect(X,Y+b*.82,a,b*.2,'#3fae8b'); s.ellipse(6,Y+b*.90,40,8,'#1c7a5f',opacity=.6)
        solid(0,Y+b*.5,b*.88/2.52,0,2,200,fine=False,tol=.25,W=440,H=560); s.raw('</g>')
        s.poly([(X,Y),(X+a*.34,Y),(X,Y+b*.42)],'#ffffff',opacity=.28)
s.ellipse(565,908,78,9,'#a55a1e',opacity=.5)
photo(560,797,150,190,-5)
with s.at(60,0): s.poly([(444,880),(456,871),(562,871),(554,880)],'#f0c483'); s.rect(444,880,110,27,'#c0793a',r=3); s.poly([(554,880),(562,871),(562,897),(554,907)],'#8f4f1e'); s.rect(444,880,110,6,'#dba45f',r=2); s.path('M456 894h50',stroke='#a0602a',sw=3)

# ================================================================== the solid owl on a turntable
OX,OY,OU=800,698,154
s.ellipse(OX,906,196,18,'#a55a1e',opacity=.55)
s.path(f'M{OX-178} 887v9a178 21 0 0 0 356 0v-9Z','#4c2fa0'); s.ellipse(OX,887,178,21,'#7a53e0'); s.ellipse(OX,885,153,16,'#9a7bf2'); s.ellipse(OX+7,888,142,12,'#3b2486',opacity=.5)
solid(OX,OY,OU,24,block=True)
s.path(f'M{OX+40} 850q22 9 42 11M{OX+39} 871q20 8 42 9M{OX+91} 863q22 -2 40 -8M{OX+90} 881q24 -2 41 -8',stroke='#c58f4d',sw=3); s.path(f'M{OX+108} 847q9 -6 16 1q-7 8 -16 -1Z','#b87b3c')
for x,y,r,a in ((914,896,13,20),(950,900,10,120),(886,902,9,200),(668,902,9,140)): curl(x,y,r,a)

# ================================================================== Chip carves the last part
QX,QY,QS=1086,741,178; k=QS/200; ARM=darken(VIOLET,.12)
s.ellipse(QX,893,104,11,'#a55a1e',opacity=.5)
s.chip(QX,QY,QS,pose='stand',mood='happy',color=VIOLET,shoes=RASP,shadow=False,arms=False,look=(-6,3))
with s.at(QX,QY,k):                              # goggles on the forehead, work apron
    s.path('M-101 -72Q0 -98 101 -72',stroke='#3b1030',sw=13)
    for x in (-27,27): s.circle(x+2,-88,25,'#3b1030',opacity=.35); s.circle(x,-91,25,'#ffc933'); s.circle(x,-91,17,'#8ee3ff'); s.path(f'M{x-10} -93a11 11 0 0 1 8 -9',stroke='#ffffff',sw=5)
    s.path('M-100 66H100L104 84H-104Z','#0d6b4c'); s.path('M-88 82H88L98 138Q0 152 -98 138Z',GREEN); s.path('M40 82H88L98 138Q66 145 36 146Z','#157a59'); s.path('M-34 92H34V116a12 12 0 0 1 -12 12H-22a12 12 0 0 1 -12 -12Z','#5fd3a6'); s.path('M-34 100H34',stroke='#ffffff',sw=3.5,dash='7 6'); s.path('M-86 130Q0 143 86 130',stroke='#a6f0d2',sw=3.5,dash='9 7')
# chisel in one hand, mallet in the other
T=(934,766); CA=-36; hx_,hy_=T[0]+58*math.cos(rad(CA)),T[1]+58*math.sin(rad(CA))
s.path(f'M{QX-92*k:.0f} {QY+20:.0f}C{QX-126*k:.0f} {QY+66:.0f} {hx_+6:.0f} {hy_+58:.0f} {hx_:.0f} {hy_:.0f}',stroke=ARM,sw=17*k)
chisel(*T,CA,122,RASP); s.glove(hx_,hy_,QS)
MH=(1136,812)
s.path(f'M{QX+92*k:.0f} {QY+18:.0f}C{QX+132*k:.0f} {QY+40:.0f} {QX+126*k:.0f} {QY+92:.0f} {MH[0]} {MH[1]}',stroke=ARM,sw=17*k)
with s.at(*MH,.92,112):
    s.rect(-34,-7,104,14,'#e3b06a',r=6); s.rect(-34,1,104,6,'#b97b3d',r=3); s.rect(50,-36,50,72,'#1c86d1',r=11); s.rect(50,-36,50,20,'#6cc3f7',r=9); s.rect(82,-36,18,72,'#125f9c',r=9); s.rect(50,-18,50,9,'#ffffff'); s.rect(50,12,50,9,'#ffffff')
s.glove(*MH,QS)
for x,y,r,a in ((994,912,12,60),(1024,918,9,-20),(910,742,11,-30),(944,722,9,60),(888,768,8,10)): curl(x,y,r,a,'#fbe0b0')

# ================================================================== the few words
s.tag(800,172,'full color',fill=CREAM,size=40,color=INK)
s.panel(716,338,168,124,CREAM,r=28,shadow=7); s.label(800,400,'which way\neach bit\nfaces',size=31,color=INK)
s.tag(554,953,'one photo',fill=CREAM,size=34,color=INK); s.tag(800,953,'one solid owl',fill=CREAM,size=34,color=INK)
s.save('/home/user/sky-book/art/texas-am-wang-2.svg')
