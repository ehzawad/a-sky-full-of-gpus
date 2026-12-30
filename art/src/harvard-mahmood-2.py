import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
from kit import _rgb
import re
# A coral reef without a single name tag stands for 100 million unlabeled tissue pictures. Chip the diver covers part of
# the view and guesses what is under the tiles. Only later, in one small corner, do four corals get a name tag.
s=Scene('harvard-mahmood-2','crimson',title='A reef full of pictures without names',
  desc='A huge, crowded coral reef in red, pink, orange and purple. No coral on it has a name tag. Chip, in diving gear, holds a big square frame with a grid in front of it and lays the last of four blank tiles on it. A thought bubble shows the striped fish and round coral that Chip guesses are hidden under the tiles. In the lower right corner, on a patch of sand, four small corals of one kind each carry a name tag.')
c=s.c; INK=c.ink; R=random.Random(11)
cos,sin,pi,rad=math.cos,math.sin,math.pi,math.radians

# ------------------------------------------------------------------ helpers
def num(v):
    a='%.1f'%v; a=a[:-2] if a.endswith('.0') else a; a='0' if a=='-0' else a; return a.replace('0.','.',1) if a.startswith(('0.','-0.')) else a
def mini(d):
    """the same path written with short relative numbers, so that the file stays small"""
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
        for q in body: w=num(q); st+=w if (not st or w[0]=='-' or (w[0]=='.' and '.' in st.split(' ')[-1].split('-')[-1])) else ' '+w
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
def shade(col,t):
    """a shadow colour: yellow and orange lean to red-brown instead of olive"""
    r,g,b=_rgb(col); return mix(col,'#a82a1e',t*1.25) if r>215 and g>95 and b<125 else darken(col,t)
def smooth(p,close=True):
    """soft closed curve through the middles of a polygon's edges"""
    m=[((a[0]+b[0])/2,(a[1]+b[1])/2) for a,b in zip(p,p[1:]+p[:1])]; return f'M{fmt(m[-1])}'+''.join(f'Q{fmt(a)} {fmt(b)}' for a,b in zip(p,m))+'Z'

# ------------------------------------------------------------------ round corals: a ball whose skin is mapped from a flat disc
def ball(x,y,rx,ry): return lambda a,b:(lambda q,f:(x+rx*sin(min(q,1)*pi/2)*cos(f),y+ry*sin(min(q,1)*pi/2)*sin(f)))(math.hypot(a,b),math.atan2(b,a))
def light(a,b):
    q=min(1,math.hypot(a,b)); f=math.atan2(b,a); k=sin(q*pi/2); return max(0,min(1,.5+.5*(-.52*k*cos(f)-.62*k*sin(f)+.45*cos(q*pi/2))))
def cells(x,y,rx,ry,n,groove,tones,nuc,seed=1,gap=.86,dot=.2,gloss=True):
    """a coral covered with round cells, each with a dark middle, like tissue under a microscope"""
    q=random.Random(seed); pts=[]; dm=math.sqrt(pi/n)*.93; t=0
    while t<6000:
        t+=1; a,b=q.uniform(-1.25,1.25),q.uniform(-1.25,1.25)
        if math.hypot(a,b)<1.2 and all(math.hypot(a-g,b-h)>dm for g,h in pts): pts.append((a,b))
    B=ball(x,y,rx,ry); s.ellipse(x,y,rx,ry,groove); L=[[] for _ in tones]; N=[]
    for i,(a,b) in enumerate(pts):
        if math.hypot(a,b)>1.0: continue
        pol=[(a-1,b-1),(a+1,b-1),(a+1,b+1),(a-1,b+1)]
        for j,(g,h) in enumerate(pts):
            if i==j or math.hypot(a-g,b-h)>dm*3: continue
            mx,my,nx,ny=(a+g)/2,(b+h)/2,g-a,h-b; f=lambda p:(p[0]-mx)*nx+(p[1]-my)*ny; new=[]
            for k in range(len(pol)):
                A,C=pol[k],pol[(k+1)%len(pol)]; fa,fc=f(A),f(C)
                if fa<=0: new.append(A)
                if fa*fc<0: u=fa/(fa-fc); new.append((A[0]+(C[0]-A[0])*u,A[1]+(C[1]-A[1])*u))
            pol=new
        ca,cb=sum(p[0] for p in pol)/len(pol),sum(p[1] for p in pol)/len(pol); pol=[(ca+(p[0]-ca)*gap,cb+(p[1]-cb)*gap) for p in pol]
        L[min(len(tones)-1,int(light(ca,cb)*len(tones)))].append(smooth([B(*p) for p in pol])); X,Y=B(ca,cb); k=cos(min(1,math.hypot(ca,cb))*pi/2)
        if k>.12: N.append((X,Y,dm*rx*dot*(.55+.45*k)*pi/2*.62))
    for l,q_ in zip(L,tones):
        if l: s.path(''.join(l),q_)
    for w in sorted({round(z) for _,_,z in N}): s.path(''.join(f'M{f1(a)} {f1(b)}h.1' for a,b,z in N if round(z)==w),stroke=nuc,sw=max(3,w*2))
    if gloss: s.path(f'M{f1(x-rx*.80)} {f1(y-ry*.36)}A{f1(rx*.88)} {f1(ry*.88)} 0 0 1 {f1(x-rx*.34)} {f1(y-ry*.80)}',stroke='#ffffff',sw=max(4,rx*.045),opacity=.55)
def brain(x,y,rx,ry,col,line,seed=1,g=.2):
    """brain coral: a maze of quarter circles wrapped round a ball"""
    q=random.Random(seed); B=ball(x,y,rx,ry); s.ellipse(x,y,rx,ry,col); e=f'<ellipse cx="{f1(x)}" cy="{f1(y)}" rx="{f1(rx)}" ry="{f1(ry)}"/>'; d=''; m=int(1.1/g)+1
    for i in range(-m,m):
        for j in range(-m,m):
            a,b=i*g,j*g
            if math.hypot(a+g/2,b+g/2)>1.12: continue
            K=.276*g; h=g/2
            arcs=[((a+h,b),(a+h,b+K),(a+K,b+h),(a,b+h)),((a+h,b+g),(a+h,b+g-K),(a+g-K,b+h),(a+g,b+h))] if q.random()<.5 else [((a+h,b),(a+h,b+K),(a+g-K,b+h),(a+g,b+h)),((a+h,b+g),(a+h,b+g-K),(a+K,b+h),(a,b+h))]
            for A in arcs: p=[fmt(B(*z)) for z in A]; d+=f'M{p[0]}C{p[1]} {p[2]} {p[3]}'
    with within(e):
        s.path(f'M{x+rx*.35} {y-ry*1.1}C{x+rx*.75} {y-ry*.2} {x+rx*.3} {y+ry*.75} {x-rx*.7} {y+ry*.85}V{y+ry*1.2}H{x+rx*1.2}V{y-ry*1.1}Z',mix(col,line,.34)); s.path(d,stroke=line,sw=round(rx*g*.36,1))
    s.path(f'M{f1(x-rx*.80)} {f1(y-ry*.36)}A{f1(rx*.88)} {f1(ry*.88)} 0 0 1 {f1(x-rx*.34)} {f1(y-ry*.80)}',stroke='#ffffff',sw=max(4,rx*.045),opacity=.6)
def tube(x,y,h,w,lean,col,hole,spots=True):
    """one tube sponge; x,y = foot, lean = sideways shift of the top"""
    tx,ty=x+lean,y-h; w2=w*1.22; ry=w2*.2; d=f'M{f1(x-w*.42)} {f1(y)}C{f1(x-w*.6)} {f1(y-h*.4)} {f1(tx-w2*.62)} {f1(ty+h*.35)} {f1(tx-w2/2)} {f1(ty)}H{f1(tx+w2/2)}C{f1(tx+w2*.38)} {f1(ty+h*.35)} {f1(x+w*.62)} {f1(y-h*.4)} {f1(x+w*.42)} {f1(y)}Z'
    s.path(d,col)
    with within(d):
        s.path(f'M{f1(tx+w2*.12)} {f1(ty)}C{f1(tx+w2*.02)} {f1(ty+h*.35)} {f1(x+w*.26)} {f1(y-h*.4)} {f1(x+w*.05)} {f1(y)}H{f1(x+w*1.4+abs(lean))}V{f1(ty)}Z',shade(col,.24))
        if spots:
            q=random.Random(int(x*7+y)); s.path(''.join(f'M{f1(x+lean*(1-u)**1.2+v*w*.42)} {f1(ty+u*h)}h.1' for u,v in ((q.uniform(.12,1),q.uniform(-1,1)) for _ in range(int(h/11)))),stroke=lighten(col,.28),sw=round(w*.1,1))
    s.path(f'M{f1(tx-w2*.37)} {f1(ty+h*.1)}C{f1(tx-w2*.44)} {f1(ty+h*.3)} {f1(x-w*.36+lean*.35)} {f1(y-h*.6)} {f1(x-w*.34+lean*.22)} {f1(y-h*.45)}',stroke=lighten(col,.55),sw=round(w*.1,1))
    s.ellipse(tx,ty,w2/2,ry,lighten(col,.42)); s.ellipse(tx+w2*.02,ty+ry*.14,w2*.37,ry*.68,hole)
def limbs(x,y,a,L,w,depth,q,out,spread=34,shrink=.74,curl=0):
    """branching lines for fans and antlers: fills out[depth] with (x0,y0,cx,cy,x1,y1,w)"""
    b=a+q.uniform(-.14,.14); x1,y1=x+L*cos(b),y-L*sin(b); cx,cy=x+L*.5*cos(a+curl),y-L*.5*sin(a+curl); out.setdefault(depth,[]).append((x,y,cx,cy,x1,y1,w))
    if depth==0: return
    for sg in (-1,1): limbs(x1,y1,b+sg*rad(spread)*q.uniform(.55,1.1),L*shrink*q.uniform(.86,1.14),w*.72,depth-1,q,out,spread,shrink,sg*.12)
    if depth>2: limbs(x1,y1,b+q.uniform(-.1,.1),L*shrink,w*.74,depth-1,q,out,spread,shrink)
def fan(x,y,h,col,seed=1,a=90,depth=5,w=17,spread=30):
    """sea fan: a flat net of fine branches"""
    q=random.Random(seed); o={}; limbs(x,y,rad(a),h*.27,w,depth,q,o,spread,.80)
    dk=darken(col,.3)
    for dep in sorted(o): W=max(3.2,sum(l[6] for l in o[dep])/len(o[dep])); s.path(''.join(f'M{f1(a_)} {f1(b)}Q{f1(c_)} {f1(d)} {f1(e)} {f1(f)}' for a_,b,c_,d,e,f,_ in o[dep]),stroke=col if dep>1 else lighten(col,.16),sw=round(W,1))
    for dep in sorted(o)[-3:]: W=max(3.2,sum(l[6] for l in o[dep])/len(o[dep])); s.path(''.join(f'M{f1(a_-W*.2)} {f1(b)}Q{f1(c_-W*.2)} {f1(d)} {f1(e-W*.2)} {f1(f)}' for a_,b,c_,d,e,f,_ in o[dep]),stroke=lighten(col,.4),sw=round(W*.24,1))
def antler(x,y,h,col,tip,seed=1,a=90,depth=3,w=30,spread=36):
    """staghorn coral: thick round branches with pale tips"""
    q=random.Random(seed); o={}; limbs(x,y,rad(a),h*.36,w,depth,q,o,spread,.78); seg=[l for dep in sorted(o,reverse=True) for l in o[dep]]
    for dx,dy,cc,k in ((3,4,darken(col,.34),1),(0,0,col,1)):
        for l in seg: s.path(f'M{f1(l[0]+dx)} {f1(l[1]+dy)}Q{f1(l[2]+dx)} {f1(l[3]+dy)} {f1(l[4]+dx)} {f1(l[5]+dy)}',stroke=cc,sw=round(l[6]*k,1))
    for l in seg: s.path(f'M{f1(l[0]-l[6]*.22)} {f1(l[1]-l[6]*.1)}Q{f1(l[2]-l[6]*.22)} {f1(l[3]-l[6]*.1)} {f1(l[4]-l[6]*.22)} {f1(l[5]-l[6]*.1)}',stroke=lighten(col,.38),sw=round(l[6]*.2,1))
    for l in o[0]: s.circle(l[4],l[5],l[6]*.56,tip); s.circle(l[4]-l[6]*.16,l[5]-l[6]*.18,l[6]*.16,'#ffffff')
def fingers(x,y,items,col,dot):
    """finger coral: (dx, height, width, lean) columns with round heads"""
    for dx,h,w,ln in items:
        X=x+dx; d=f'M{f1(X-w/2)} {f1(y)}C{f1(X-w/2)} {f1(y-h*.5)} {f1(X+ln-w/2)} {f1(y-h*.6)} {f1(X+ln-w/2)} {f1(y-h+w/2)}A{f1(w/2)} {f1(w/2)} 0 0 1 {f1(X+ln+w/2)} {f1(y-h+w/2)}C{f1(X+ln+w/2)} {f1(y-h*.6)} {f1(X+w/2)} {f1(y-h*.5)} {f1(X+w/2)} {f1(y)}Z'; s.path(d,col)
        with within(d):
            s.path(f'M{f1(X+ln+w*.12)} {f1(y-h)}C{f1(X+ln+w*.3)} {f1(y-h*.6)} {f1(X+w*.1)} {f1(y-h*.4)} {f1(X+w*.08)} {f1(y)}H{f1(X+w*2+abs(ln))}V{f1(y-h)}Z',shade(col,.22)); n=int(h/(w*.36))
            s.path(''.join(f'M{f1(X+ln*max(0,(k/n-.3)/.7)+(j-.5+(k%2)*.5-.25)*w*.62)} {f1(y-h*k/n+w*.1)}h.1' for k in range(n+1) for j in range(2)),stroke=dot,sw=round(w*.2,1))
        s.path(f'M{f1(X+ln-w*.3)} {f1(y-h+w*.72)}A{f1(w*.34)} {f1(w*.34)} 0 0 1 {f1(X+ln-w*.02)} {f1(y-h+w*.2)}',stroke='#ffffff',sw=round(w*.1,1),opacity=.75)
def table(x,y,w,h,col,seed=1):
    """table coral: a plate on a foot; x,y = middle of the plate"""
    q=random.Random(seed); s.path(f'M{f1(x-w*.12)} {f1(y)}C{f1(x-w*.07)} {f1(y+h*.4)} {f1(x-w*.07)} {f1(y+h*.7)} {f1(x-w*.13)} {f1(y+h)}H{f1(x+w*.13)}C{f1(x+w*.07)} {f1(y+h*.7)} {f1(x+w*.07)} {f1(y+h*.4)} {f1(x+w*.12)} {f1(y)}Z',darken(col,.42))
    n=26; edge=lambda k,r,dy: ''.join(('M' if i==0 else 'L')+f'{f1(x+cos(2*pi*i/120)*w/2*r*(1+.035*sin(2*pi*i/120*n)))} {f1(y+dy+sin(2*pi*i/120)*w*.13*r*(1+.05*sin(2*pi*i/120*n)))}' for i in range(120))+'Z'
    s.path(edge(0,1,w*.05),shade(col,.32)); s.path(edge(0,1,0),col); d1=d2=''
    for _ in range(int(w/3.2)):
        a,r=q.random()*2*pi,math.sqrt(q.random())*.9; X,Y=x+cos(a)*w/2*r,y+sin(a)*w*.13*r; d1+=f'M{f1(X+1.5)} {f1(Y+2.5)}h.1'; d2+=f'M{f1(X)} {f1(Y)}h.1'
    s.path(d1,stroke=shade(col,.24),sw=round(w*.036,1)); s.path(d2,stroke=lighten(col,.36),sw=round(w*.031,1))
def anemone(x,y,w,col,tip,seed=1,n=34,h=None):
    """anemone: waving arms with round tips, each drawn on its own so that they stay apart; x,y = middle of the foot"""
    q=random.Random(seed); h=h or w*.62; T=w*.055
    s.path(f'M{f1(x-w*.24)} {f1(y-h*.3)}C{f1(x-w*.2)} {f1(y)} {f1(x-w*.26)} {f1(y+h*.2)} {f1(x-w*.3)} {f1(y+h*.5)}H{f1(x+w*.3)}C{f1(x+w*.26)} {f1(y+h*.2)} {f1(x+w*.2)} {f1(y)} {f1(x+w*.24)} {f1(y-h*.3)}Z',darken(col,.42))
    A=[]
    for k in range(n):
        u=(k*.618034%1)*2-1; lay=k/n; b=rad(90-u*(68-22*lay)); L=h*(1.06-.5*lay)*q.uniform(.9,1.08)*(1-.1*abs(u)); X0,Y0=x+u*w*.2,y-h*.2; X1,Y1=X0+L*cos(b)*1.1,Y0-L*sin(b); v=q.choice((-1,1))*w*.045
        A.append((lay,X0,Y0,X0+L*.34*cos(b)+v,Y0-L*.42*sin(b),X0+L*.75*cos(b)-v,Y0-L*.72*sin(b),X1,Y1))
    for lay,X0,Y0,a_,b_,c_,d_,X1,Y1 in A:
        d=f'M{f1(X0)} {f1(Y0)}C{f1(a_)} {f1(b_)} {f1(c_)} {f1(d_)} {f1(X1)} {f1(Y1)}'; q1=mix(darken(col,.3),lighten(col,.12),lay); s.path(d,stroke=darken(q1,.34),sw=round(T+4,1)); s.path(d,stroke=q1,sw=round(T,1)); s.circle(X1,Y1,T*.86,mix(mix(tip,col,.5),tip,min(1,lay*1.5))); s.circle(X1-T*.24,Y1-T*.28,T*.24,'#ffffff')
def urchin(x,y,r,col='#5a2a8a'):
    d=''.join(f'M{f1(x+cos(a)*r*.6)} {f1(y+sin(a)*r*.6)}L{f1(x+cos(a)*r*(1.5 if k%2 else 1.26))} {f1(y+sin(a)*r*(1.5 if k%2 else 1.26))}' for k,a in ((k,2*pi*k/26) for k in range(26))); s.path(d,stroke=col,sw=max(3.4,r*.1)); s.circle(x,y,r*.82,col); s.path(f'M{f1(x+r*.3)} {f1(y-r*.76)}A{f1(r*.82)} {f1(r*.82)} 0 0 1 {f1(x-r*.5)} {f1(y+r*.65)}A{f1(r)} {f1(r)} 0 0 0 {f1(x+r*.3)} {f1(y-r*.76)}Z',darken(col,.35)); s.circle(x-r*.3,y-r*.34,r*.14,lighten(col,.6))
def starfish(x,y,r,col,rot=0):
    P=[];
    for k in range(10): a=pi*k/5-pi/2+rad(rot); q=r if k%2==0 else r*.43; P.append((x+q*cos(a),y+q*sin(a)))
    def soft(P,k):
        o=''
        for i,p in enumerate(P):
            a,b=P[i-1],P[(i+1)%len(P)]; t=.30 if i%2==0 else .34; p0=(p[0]+(a[0]-p[0])*t,p[1]+(a[1]-p[1])*t); p1=(p[0]+(b[0]-p[0])*t,p[1]+(b[1]-p[1])*t); o+=('M' if i==0 else 'L')+fmt(p0)+'Q'+fmt(p)+' '+fmt(p1)
        return o+'Z'
    s.path(soft([(a+r*.06,b+r*.1) for a,b in P],1),darken(col,.4)); s.path(soft(P,1),col); s.path(''.join(f'M{f1(x+cos(a)*r*u)} {f1(y+sin(a)*r*u)}h.1' for a in [2*pi*k/5-pi/2+rad(rot) for k in range(5)] for u in (.2,.4,.6,.76)),stroke=lighten(col,.55),sw=round(r*.1,1))

# ------------------------------------------------------------------ fish
def fish(x,y,L,kind='tang',cols=('#ffcb3d','#3d0a22','#3ec9d6'),flip=False,rot=0):
    """fish that looks right; L = length"""
    k=L/200; a,b,d=cols
    with s.at(x,y,k,rot,flip):
        if kind=='disc':      # tall round reef fish with stripes and long fins
            s.path('M-10 -58C-40 -104 -84 -122 -112 -116C-96 -98 -86 -74 -74 -40Z',d); s.path('M-10 60C-36 104 -76 124 -104 120C-90 100 -84 76 -74 42Z',shade(d,.25)); s.path('M-66 0C-86 -22 -104 -40 -122 -40C-112 -16 -112 14 -122 40C-104 38 -86 22 -66 0Z',d); s.path('M-66 0C-86 8 -106 10 -116 8C-116 20 -118 30 -122 40C-104 38 -86 22 -66 0Z',shade(d,.25)); s.path('M-32 -70C-54 -90 -74 -102 -94 -107M-56 -58C-70 -76 -84 -90 -96 -98M-32 72C-52 92 -70 104 -88 110M-80 -8C-92 -16 -102 -22 -112 -26M-80 8C-92 14 -102 20 -112 26',stroke=shade(d,.34),sw=4)
            B='M96 2C74 -44 34 -74 -14 -72C-54 -70 -74 -32 -78 0C-74 34 -54 72 -14 74C34 74 74 46 96 2Z'; s.path(B,a)
            with within(B):
                s.path('M96 6C60 40 0 50 -90 30V90H110Z',shade(a,.2));
                for u,w in ((-52,20),(-12,22),(38,20)): s.path(f'M{u} -90C{u+16} -40 {u+16} 40 {u} 90H{u+w}C{u+w+16} 40 {u+w+16} -40 {u+w} -90Z',b)
            s.path('M4 14C-12 10 -34 22 -42 42C-22 48 2 40 12 26Z',d); s.path('M12 26C2 40 -22 48 -42 42C-24 40 -8 34 12 26Z',shade(d,.25)); s.circle(66,-12,11.5,'#ffffff'); s.circle(69,-11,7,NIGHT); s.circle(66.5,-14,2.4,'#ffffff'); s.path('M94 6Q86 14 78 12',stroke=darken(a,.6),sw=4); s.path('M-30 -58Q-6 -66 16 -58',stroke=lighten(a,.6),sw=6)
        elif kind=='tang':
            s.path('M-60 0C-80 -26 -96 -36 -112 -38C-102 -14 -102 14 -112 38C-96 36 -80 26 -60 0Z',d); s.path('M-50 -30C-20 -66 30 -62 60 -28Z',b); s.path('M-50 28C-20 60 20 58 44 30Z',b); B='M98 4C78 -34 30 -48 -10 -42C-44 -36 -62 -14 -70 0C-62 16 -44 38 -10 44C34 48 78 34 98 4Z'; s.path(B,a)
            with within(B): s.path('M100 8C60 30 0 34 -80 16V60H110Z',shade(a,.18)); s.path('M-70 -2C-40 -18 0 -22 30 -10C10 0 -30 6 -70 2Z',b)
            s.circle(64,-8,10,'#ffffff'); s.circle(67,-7,6,NIGHT); s.circle(65,-10,2,'#ffffff'); s.path('M94 8Q86 14 80 11',stroke=darken(a,.6),sw=4); s.path('M22 8C8 6 -8 16 -12 28C2 32 18 24 26 16Z',darken(a,.3))
        elif kind=='clown':
            s.path('M-58 0C-74 -26 -92 -32 -106 -28C-98 -10 -98 10 -106 28C-92 32 -74 26 -58 0Z',a); s.path('M-28 -34C-4 -62 34 -54 48 -30Z',a); s.path('M-20 34C0 56 26 52 36 32Z',darken(a,.16)); B='M96 2C80 -32 34 -44 -8 -40C-40 -36 -58 -16 -66 0C-58 18 -40 38 -8 42C34 46 80 34 96 2Z'; s.path(B,a)
            with within(B):
                s.path('M98 6C60 32 0 34 -80 16V60H110Z',darken(a,.18))
                for u,w in ((-44,15),(-2,20),(44,17)): s.path(f'M{u-4} -60C{u+14} -20 {u+14} 20 {u-4} 60H{u+w+4}C{u+w+20} 20 {u+w+20} -20 {u+w+4} -60Z',b); s.path(f'M{u} -60C{u+17} -20 {u+17} 20 {u} 60H{u+w}C{u+w+16} 20 {u+w+16} -20 {u+w} -60Z','#fff8ef')
            s.circle(72,-8,9,'#ffffff'); s.circle(75,-7,6,NIGHT); s.circle(73,-10,2,'#ffffff'); s.path('M92 8Q84 15 78 11',stroke=darken(a,.6),sw=4)
        else:                 # little one
            s.path('M-52 0C-70 -30 -88 -38 -100 -36C-92 -12 -92 12 -100 36C-88 38 -70 30 -52 0Z',b); s.path('M98 2C70 -40 -20 -44 -64 0C-20 46 70 42 98 2Z',a); s.path('M98 2C60 26 0 26 -64 0C-20 46 70 42 98 2Z',shade(a,.2)); s.circle(58,-8,11,'#ffffff'); s.circle(61,-7,7,NIGHT)

# ================================================================== the picture
# ------------------------------------------------------------------ sunny water
s.rect(-2,-2,1604,1004,lin([(0,'#a5f5e6',1),(.18,'#5fdfe0',1),(.45,'#27b4ca',1),(.75,'#157fa6',1),(1,'#1b4d86',1)],500,0,760,1000))
s.circle(560,-60,560,radg([(0,'#fffbe0',.95),(.35,'#eafff0',.55),(1,'#c9fff2',0)],560,-60,560))
for x,w,dx,h,o in ((300,70,-180,760,.30),(430,110,-90,900,.34),(600,60,20,820,.30),(720,120,170,900,.34),(900,70,300,800,.28),(1030,110,420,860,.26),(1230,60,480,700,.2)):
    s.poly([(x,-6),(x+w,-6),(x+w*1.9+dx,h),(x+dx-w*.4,h)],lin([(0,'#ffffff',o),(1,'#ffffff',0)],0,0,0,h))
# far reef, pale with distance
def ridge(pts,col): s.path('M-10 1010V'+f1(pts[0][1])+''.join(('L' if i==0 else '')+(fmt(p) if i==0 else f'S{f1((pts[i-1][0]+p[0])/2)} {f1(p[1])} {fmt(p)}') for i,p in enumerate(pts))+'V1010Z',col)
ridge([(700,520),(860,470),(980,560),(1090,520),(1230,600),(1340,560),(1460,620),(1610,540)],'#2a9fbd')
for x,y,r in ((1010,566,40),(1330,560,52),(1500,612,34),(1580,560,46),(1200,600,30)): s.circle(x,y,r,'#2a9fbd')
for x,h in ((1420,120),(1446,160),(1470,100),(1120,90),(1140,120)): s.line(x,640,x+8,640-h,'#2a9fbd',20)
ridge([(900,640),(1040,610),(1150,690),(1270,660),(1390,710),(1500,680),(1610,700)],'#1f86ab')
for x,y,L,q,r in ((560,58,54,0,-6),(628,34,46,1,-4),(640,84,58,0,-8),(706,56,50,2,-6),(722,108,48,1,-10),(786,32,56,0,-4),(790,84,60,2,-8),(862,62,50,1,-6),(872,112,54,0,-9),(936,38,46,2,-5),(946,90,58,1,-8),(1014,64,48,0,-6)):
    fish(x,y,L,'little',(('#ff5f7c','#c22d4f',''),('#ff9a3d','#e2602a',''),('#ffd04a','#f09a1e',''))[q],rot=r)

# ------------------------------------------------------------------ the reef: one crowded hill, and not one name on it
GOLD=('#a8430c',['#e06a1a','#f78a2e','#ffab4a','#ffd07a'],'#7a2408'); PINK=('#8f1238',['#b3244a','#d63f62','#f0627f','#ff8fa8','#ffbccb'],'#6a0a34'); LILA=('#4b2080',['#7440b8','#9560dc','#b68cf2','#d6b8ff'],'#331060')
ROCK='M-10 1010V220C60 150 150 150 240 205C330 250 420 225 520 250C640 280 770 270 870 330C960 385 1010 470 1050 575C1085 665 1120 760 1240 820V1010Z'; s.path(ROCK,'#7c1a4c'); s.path('M-10 1010V420C120 360 260 430 420 470C640 520 860 560 960 700C1010 780 1060 850 1160 900V1010Z','#5e1442')
q=random.Random(21)                                                    # tiny growths on the bare rock
with within(ROCK):
    s.path(ROCK,stroke='#a8346e',sw=16)
    for cc,w,n in (('#9a2f64',13,70),('#c4508a',7,80),('#4b1036',12,46)): s.path(''.join(f'M{f1(q.uniform(0,1200))} {f1(q.uniform(170,960))}h.1' for _ in range(n)),stroke=cc,sw=w)
fan(96,470,360,'#e8324a',seed=4,a=96)
antler(570,430,270,'#ff9d6e','#fff0c4',seed=2,depth=4,w=30)
fan(905,560,330,'#ff6f9c',seed=6,a=74,w=16)
for q in ((268,530,350,58,-22),(395,530,305,56,26),(330,530,400,66,4)): tube(*q,'#a64bd6','#4a1470')
cells(196,452,64,56,20,*PINK,seed=9,dot=.22); fingers(30,530,((-14,180,44,-6),(30,146,40,8)),'#ffb52e','#fff0a8')
table(790,350,250,190,'#ff8a3d',seed=2)
brain(130,570,150,136,'#ffb52e','#d06a14',seed=3)
cells(352,560,116,106,34,*LILA,seed=3)
HERO=(690,668,246,222)
def hero():
    cells(*HERO,72,*PINK,seed=1); fish(648,448,330,'disc',('#ffcb3d','#3d0a22','#ff6a3d'))
for q in ((965,840,290,62,20),(1040,850,230,54,34),(905,850,210,50,-8)): tube(*q,'#ff7a2e','#7a1f12')
LEDGE='C880 806 902 790 930 798C958 782 1000 784 1016 806C1040 816 1050 850 1056 1010'; s.path('M860 1010V834'+LEDGE+'Z','#5e1442'); s.path('M860 834'+LEDGE,stroke='#8a2459',sw=8)      # a ledge of rock for the tubes to stand on
k0=len(s.out); hero(); s.defs.append(f'<g id="{s._uid}hero">'+''.join(s.out[k0:])+'</g>'); del s.out[k0:]; s.raw(f'<use href="#{s._uid}hero"/>')
fingers(70,940,((-60,240,62,-8),(6,300,66,2),(70,220,58,14)),'#23b39a','#b4f5dd')
anemone(290,860,300,'#ff5f97','#ffd6e6',seed=2)
brain(1080,858,104,92,'#38c6cf','#157d94',seed=8)
table(800,868,270,150,'#e23a5c',seed=5)
cells(520,905,132,118,40,*GOLD,seed=5)
def tuft(x,y,h,col,n=7,seed=1):
    q=random.Random(seed); 
    for k in range(n):
        u=(k/(n-1)*2-1); hh=h*q.uniform(.7,1)*(1-.3*abs(u)); w=h*.07; tx,ty=x+u*h*.55+q.uniform(-4,4),y-hh; s.path(f'M{f1(x+u*h*.16-w)} {f1(y)}C{f1(x+u*h*.1-w)} {f1(y-hh*.5)} {f1(x+u*h*.4-w*.4)} {f1(y-hh*.7)} {f1(tx)} {f1(ty)}C{f1(x+u*h*.42+w)} {f1(y-hh*.62)} {f1(x+u*h*.2+w)} {f1(y-hh*.4)} {f1(x+u*h*.16+w)} {f1(y)}Z',col if k%2 else darken(col,.2))
s.path('M-10 1010V890C40 868 90 886 140 912C200 940 260 900 330 926C400 952 420 990 470 1010ZM620 1010C660 970 720 950 780 962C850 976 900 958 960 966C1020 974 1060 960 1110 978L1140 1010Z','#8a2459'); s.path('M-10 890C40 868 90 886 140 912C200 940 260 900 330 926C370 940 400 955 420 975',stroke='#b84478',sw=8)
tuft(150,926,96,'#2fc4a4',7,3); s.ellipse(150,931,52,11,'#8a2459'); tuft(410,985,84,'#2fc4a4',6,5); tuft(766,992,80,'#2fc4a4',6,8); tuft(1100,996,70,'#2fc4a4',6,2)
cells(48,948,84,76,26,*LILA,seed=12); brain(330,985,92,76,'#ff6b86','#b81f3c',seed=4,g=.24); urchin(222,952,34); starfish(300,884,40,'#ffb52e',20)
for q in ((640,1010,96,34,-14),(676,1010,132,38,2),(716,1010,84,32,14)): tube(*q,'#ffcb3d','#a8590c')
cells(812,982,74,62,22,*LILA,seed=7); antler(942,1012,220,'#ffc9a0','#ffffff',seed=9,depth=3,w=26); cells(1040,994,60,52,18,*PINK,seed=6)

# ------------------------------------------------------------------ the sandy corner, for later
s.path('M1090 1010C1120 930 1170 868 1260 836C1350 806 1450 830 1610 806V1010Z','#ffcf9c'); s.path('M1090 1010C1130 960 1230 940 1330 948C1430 956 1520 930 1610 936V1010Z','#f3ab78'); s.path('M1196 862C1226 846 1244 841 1262 838C1350 809 1450 833 1610 809',stroke='#fff0cf',sw=7)
starfish(1132,960,40,'#ff8fb8',-12)
def nametag(x,y,rot,k=1):
    """a name tag on a stick, as in a garden; x,y = where the stick stands"""
    with s.at(x,y,k,rot):
        s.rect(-6,-84,12,86,'#b5652f',r=4); s.rect(1,-84,5,86,'#8a4520',r=2); s.rect(-47+5,-140+7,94,62,NIGHT,r=10,opacity=.28); s.rect(-47,-140,94,62,'#e6c7a0',r=10); s.rect(-47,-140,94,57,'#fff6e2',r=10); s.path('M-47 -122V-130a10 10 0 0 1 10 -10H37a10 10 0 0 1 10 10V-122Z','#e23a45')
        s.path('M-30 -103q8 -12 15 0t15 0t15 0t15 0',stroke='#3d0a22',sw=6.5)
for x,y,rx,ry,q,tx in ((1232,872,52,45,-5,58),(1392,858,54,47,4,62),(1312,942,56,48,-3,64),(1468,928,58,50,5,66)):
    s.ellipse(x+16,y+ry*.86,rx*1.15,13,'#a8553c',opacity=.45); nametag(x+tx,y+ry*.62,q,.86); cells(x,y,rx,ry,19,*GOLD,seed=5,dot=.22)

# ------------------------------------------------------------------ the frame with its grid; four squares are covered
FX,FY,FS,FR=700,468,540,-4; U=FS/4
def tile(x,y):
    s.rect(x+4,y+4,U-8,U-8,'#e7bfa8',r=12); s.rect(x+4,y+4,U-8,U-14,'#fff0dc',r=12); s.path(f'M{x+15} {y+U*.42}V{y+25}a10 10 0 0 1 10 -10H{x+U*.42}',stroke='#ffffff',sw=6)
with s.at(FX,FY,1,FR):
    for k in (-1,0,1):
        s.line(k*U+3,-FS/2+5,k*U+3,FS/2+5,'#3d0a22',7,opacity=.35); s.line(-FS/2+3,k*U+5,FS/2+3,k*U+5,'#3d0a22',7,opacity=.35)
    for k in (-1,0,1): s.line(k*U,-FS/2,k*U,FS/2,'#fff3e0',8); s.line(-FS/2,k*U,FS/2,k*U,'#fff3e0',8)
    s.rect(-U+6,-U+12,2*U,2*U-10,NIGHT,r=10,opacity=.35)
    s.rect(-U,-U,2*U,2*U,'none',r=12,stroke='#e23a45',sw=13)
    for x,y in ((-U,-U),(0,-U),(-U,0)): tile(x,y)
    h=FS/2
    s.rect(-h+6,-h+12,FS,FS,'none',r=20,stroke='#2a0b3a',sw=30,opacity=.35); s.rect(-h,-h,FS,FS,'none',r=20,stroke='#d9aebc',sw=32); s.rect(-h,-h-2,FS,FS,'none',r=20,stroke='#fff6ea',sw=26); s.path(f'M{-h+70} {-h-8}H{h-70}M{-h-7} {-h+70}V{h-70}',stroke='#ffffff',sw=6)
    for sx in (-1,1):
        for sy in (-1,1):
            e=lambda g,w,q,dx=0,dy=0: s.path(f'M{sx*h+dx} {sy*(h-g)+dy}V{sy*(h-16)+dy}Q{sx*h+dx} {sy*h+dy} {sx*(h-16)+dx} {sy*h+dy}H{sx*(h-g)+dx}',stroke=q,sw=w,cap='butt')
            e(58,42,'#a81d3c'); e(58,33,'#f0405a',-1.5,-2.5); e(50,7,'#ff94a2',-9,-10); s.path(f'M{sx*h-23} {sy*(h-58)}h46M{sx*(h-58)} {sy*h-23}v46',stroke='#c22d4f',sw=12)
def onframe(x,y): a=rad(FR); return FX+x*cos(a)-y*sin(a),FY+x*sin(a)+y*cos(a)

# ------------------------------------------------------------------ Chip the diver, laying the last tile
CX,CY,CS,CR,COL=1140,474,262,-12,'#ffcb3d'; ck=CS/200
def loc(x,y): a=rad(CR); return CX+ck*(x*cos(a)-y*sin(a)),CY+ck*(x*sin(a)+y*cos(a))
with s.at(CX,CY,ck,CR):
    for sx,q in ((-1,'#7d5cf0'),(1,'#5a3ccc')): s.rect(sx*30-27,-154,54,110,q,r=22); s.rect(sx*30-9,-170,18,20,'#fff3e0',r=5); s.path(f'M{sx*30-15} -120V-136',stroke='#cbbcff',sw=7)
    s.rect(-42,-168,84,11,'#3d0a22',r=5)
    leg=darken(COL,.12)
    for (a,b,e,f,g,h_,rot) in ((-32,92,-24,130,22,134,-84),(38,90,62,116,104,98,-100)):
        s.path(f'M{a} {b}Q{e} {f} {g} {h_}',stroke=leg,sw=17)
        with s.at(g,h_,1,rot): s.path('M-17 -12C-20 8 -30 60 -40 100C-24 112 -8 102 2 110C12 118 30 112 42 100C32 60 20 8 17 -12C8 -22 -8 -22 -17 -12Z','#e23a45'); s.path('M8 -19C14 -17 16 -15 17 -12C20 8 32 60 42 100C32 110 20 114 10 113C14 70 14 20 8 -19Z','#a81d3c'); s.path('M-9 16L-20 88M3 18V92',stroke='#ff8a94',sw=5); s.path('M-15 -2Q0 6 15 -2',stroke='#fff3e0',sw=7)
RH=onframe(FS/2,-34); s.arm(*loc(-60,-30),*loc(-112,-52),*RH,CS,COL)
k0=len(s.out); s.chip(CX,CY,CS,mood='happy',color=COL,arms=False,shadow=False,rotate=CR,look=(-6,1)); assert 'stroke-width="17"' in s.out[k0+1]; del s.out[k0+1:k0+7]          # own legs above, so drop the standing ones
with s.at(CX,CY,ck,CR):
    s.rect(-108,-32,50,18,'#a81d3c',r=6); s.rect(58,-32,50,18,'#7d1533',r=6)
    M='M-50 -46H50A14 14 0 0 1 64 -32V-8C64 9 48 14 32 12C17 10 13 -2 0 -2S-17 10 -32 12C-48 14 -64 9 -64 -8V-32A14 14 0 0 1 -50 -46Z'
    s.path(M,'#8fe9ee',opacity=.38)
    for ex in (-29,17): s.ellipse(ex,-13,11,16,NIGHT); s.circle(ex-3.5,-19.4,4.2,'#ffffff')
    s.path('M36 -40H48L58 -26V-14ZM-56 -4L-50 -12L-42 6H-48Z','#ffffff',opacity=.7); s.path(M,stroke='#a81d3c',sw=13); s.path(M,stroke='#f0405a',sw=9); s.path('M-58 -20V-31A9 9 0 0 1 -49 -41H-24',stroke='#ffb0bb',sw=4)
    s.path('M34 -164C84 -166 130 -120 122 -52C119 -32 108 -24 92 -23',stroke='#3d0a22',sw=9)
s.glove(*RH,CS)
tx,ty=onframe(U*.64,U*.68)
with s.at(tx,ty,1.03,FR+13):
    s.rect(-U/2+16,-U/2+25,U-8,U-8,NIGHT,r=12,opacity=.35); tile(-U/2,-U/2)
a,b=loc(-94,20); LH=(tx+U*.45,ty+U*.18); s.arm(a,b,(a+LH[0])/2,b+66,*LH,CS,COL); s.glove(*LH,CS)
for x,y,r in ((1262,300,13),(1286,262,9),(1248,250,7),(1420,398,9),(1404,370,6),(1560,560,11),(1578,528,7)): s.circle(x,y,r,'#ffffff',opacity=.28); s.circle(x,y,r,'none',stroke='#eafffb',sw=2.6,opacity=.85); s.circle(x-r*.32,y-r*.36,r*.24,'#ffffff')

fish(1512,404,138,'tang',('#ff5f97','#a81d4f','#ffcb3d'),flip=True,rot=-6)

# ------------------------------------------------------------------ what Chip guesses
BX,BY=1356,166
def puff(dx,dy,q,op=''):
    s.raw(f'<g transform="translate({dx} {dy})" fill="{q}"{op}>'+f'<rect x="{BX-224}" y="{BY-108}" width="436" height="216" rx="66"/>'+''.join(f'<circle cx="{BX+x}" cy="{BY+y}" r="{r}"/>' for x,y,r in ((-168,-66,72),(-66,-92,58),(46,-88,64),(146,-72,60),(180,2,44),(-204,14,54),(-164,72,66),(-40,94,54),(80,92,56),(158,68,52)))+''.join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x,y,r in ((1226,326,15),(1201,350,10)))+'</g>')
puff(8,13,'#0d3a5c',' opacity=".28"'); puff(0,0,'#fff6ea')
W=190; X0,Y0=BX-218,BY-W/2; kk=W/(2*U)
s.rect(X0-7,Y0-7,W+14,W+14,'#e23a45',r=15); cp=s.clip(f'<rect x="{X0}" y="{Y0}" width="{W}" height="{W}" rx="9"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(X0,Y0,W,W,lin([(0,'#9df0ec',1),(1,'#2bb3c9',1)],0,Y0,0,Y0+W)); s.raw(f'<use href="#{s._uid}hero" transform="translate({f1(X0+W/2-FX*kk)} {f1(Y0+W/2-FY*kk)}) scale({kk:.3f})"/>'); s.line(X0+W/2,Y0,X0+W/2,Y0+W,'#fff6ea',6); s.line(X0,Y0+W/2,X0+W,Y0+W/2,'#fff6ea',6); s.raw('</g>')
s.label(BX+98,BY,'guess\nthe hidden\npart',size=42,color=INK,weight=800)
def step(x,y,n,text,size=44):
    h=size*1.7; tw=text_w(text,size,800); w=h+tw+size*1.05; s.rect(x+4,y-h/2+8,w,h,NIGHT,r=h/2,opacity=.28); s.rect(x,y-h/2,w,h,'#fff6ea',r=h/2); s.circle(x+h/2,y,h/2+5,'#e23a45'); s.label(x+h/2,y-1,n,size=size*1.1,color='#ffffff',weight=900); s.label(x+h+size*.38+tw/2,y-1,text,size=size,color=INK,weight=800); return w
step(36,62,'1','Look: no names'); step(1066,722,'2','Later: a few name tags',38)
s.save('/home/user/sky-book/art/harvard-mahmood-2.svg')
