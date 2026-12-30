import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# Ten identical ducks go over one waterfall. Dice tumble in the water: luck. Five ducks carry flag A, five flag B, handed out at random.
# Each tall flag stands exactly at the average place of its five ducks (computed below). Chip measures the gap that luck made.
s=Scene('princeton-henderson-1','marigold',title='Ten identical ducks, one waterfall, and a lucky group',
  desc='A huge waterfall with tumbling dice drops into a blue canyon river. Ten matching yellow rubber ducks, five with flag A and five with flag B, float down the river. A tall flag marks the average place of each group, and flag B stands much farther along. Chip stretches a measuring tape between the two flags, and a sign on the tape says Just luck.')
c=s.c; INK=c.ink; rad=math.radians
RED,GRN,BLU,VIO='#dc3158','#17b890','#1e74d6','#7a3fd0'
W0,W1,W2,W3,W4,W5='#123f94','#175cbd','#1e74d6','#3f97ee','#7fc6fb','#cbeaff'
G0,G1,G2='#0b6f68','#12a383','#5fdcb4'

# ------------------------------------------------------------------ helpers
def sm(pts,closed=False,k=1/6):
    """smooth path through points"""
    n=len(pts); g=lambda i: pts[i%n] if closed else pts[max(0,min(n-1,i))]; d=f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if closed else n-1):
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        d+=f'C{f1(p1[0]+(p2[0]-p0[0])*k)} {f1(p1[1]+(p2[1]-p0[1])*k)} {f1(p2[0]-(p3[0]-p1[0])*k)} {f1(p2[1]-(p3[1]-p1[1])*k)} {f1(p2[0])} {f1(p2[1])}'
    return d+('Z' if closed else '')
def lerp(a,b,t): return a+(b-a)*t
def P(pts): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+'Z'
def rock(x,y,w,h,col='#c23548',seed=1):
    """a boulder standing on y"""
    r=random.Random(seed); j=lambda v: v*r.uniform(.88,1.12); a=[(x-w*.5,y),(x-w*.52,y-j(h*.42)),(x-w*.30,y-j(h*.86)),(x+w*.04,y-j(h)),(x+w*.34,y-j(h*.80)),(x+w*.52,y-j(h*.36)),(x+w*.5,y)]
    s.poly(a,col,col,8); s.poly([a[3],a[4],a[5],a[6],(x+w*.10,y),(x+w*.16,y-h*.48)],darken(col,.30),darken(col,.30),6); s.poly([a[1],a[2],a[3],(x+w*.16,y-h*.48),(x-w*.16,y-h*.52)],lighten(col,.24))
def agave(x,y,r,col=G1,n=9,seed=1):
    """a rosette of pointed leaves growing from x,y"""
    q=random.Random(seed); L=[(-168+156*i/(n-1)+q.uniform(-5,5),r*(1-.32*abs(2*i/(n-1)-1))*q.uniform(.9,1.08)) for i in range(n)]
    for i in sorted(range(n),key=lambda i:-abs(i-(n-1)/2)):
        a,l=L[i]; ux,uy=math.cos(rad(a)),math.sin(rad(a)); w=r*.13; tx,ty=x+ux*l,y+uy*l; bx,by=-uy*w,ux*w; m=(x+ux*l*.42,y+uy*l*.42); q1=col if i%2 else darken(col,.12)
        s.path(f'M{f1(x-bx*.5)} {f1(y-by*.5)}Q{f1(m[0]-bx*1.3)} {f1(m[1]-by*1.3)} {f1(tx)} {f1(ty)}Q{f1(m[0]+bx*1.3)} {f1(m[1]+by*1.3)} {f1(x+bx*.5)} {f1(y+by*.5)}Z',q1)
        s.path(f'M{f1(x)} {f1(y)}Q{f1(m[0]+bx*.1)} {f1(m[1]+by*.1)} {f1(tx)} {f1(ty)}Q{f1(m[0]+bx*1.3)} {f1(m[1]+by*1.3)} {f1(x+bx*.5)} {f1(y+by*.5)}Z',darken(q1,.24))
def bloom(x,y,r,col='#ff6fa0',mid='#ffd23f'):
    for a in range(5): s.circle(x+math.cos(rad(a*72-90))*r*.62,y+math.sin(rad(a*72-90))*r*.62,r*.5,col if a%2 else lighten(col,.18))
    s.circle(x,y,r*.34,mid)
def tufts(x0,x1,yf,col,step=26,h=(16,30),seed=1):
    q=random.Random(seed); x=x0; d=''
    while x<x1:
        y=yf(x); a=q.uniform(*h); w=q.uniform(8,13); k=q.uniform(-10,10); d+=f'M{f1(x-w)} {f1(y+4)}Q{f1(x-w*.4)} {f1(y-a*.6)} {f1(x+k)} {f1(y-a)}Q{f1(x+w*.6)} {f1(y-a*.5)} {f1(x+w)} {f1(y+4)}Z'; x+=step*q.uniform(.6,1.2)
    s.path(d,col)
def saguaro(x,y,h,col='#17a57f'):
    dk=darken(col,.3); w=h*.17
    for sx,a,b in ((-1,.42,.70),(1,.30,.80)):
        X=x+sx*h*.26; s.path(f'M{f1(x)} {f1(y-h*a)}H{f1(X)}V{f1(y-h*b)}',stroke=col if sx<0 else dk,sw=w*.74)
    s.rect(x-w/2,y-h,w,h,col,r=w/2); s.path(f'M{f1(x+w*.10)} {f1(y-h+w*.08)}Q{f1(x+w/2)} {f1(y-h+w*.1)} {f1(x+w/2)} {f1(y-h+w*.6)}V{f1(y)}H{f1(x+w*.10)}Z',dk)
    for k in (.24,.40,.56,.72,.88): s.line(x-w*.20,y-h*k,x-w*.20,y-h*k+h*.06,lighten(col,.5),max(3,w*.09))
    bloom(x-w*.06,y-h-w*.05,w*.38)

# ------------------------------------------------------------------ sky
s.rect(-2,-2,1604,700,s.grad('#ff8a00','#ffa81a','#ffc93f','#ffe88a','#fff3bd'))
SX,SY=722,150
s.rays(SX,SY,'#fff3ae',n=24,r=1500,opacity=.30)
s.circle(SX,SY,118,'#fff0a0',opacity=.35); s.circle(SX,SY,88,'#fff3b5',opacity=.6); s.circle(SX,SY,60,'#fffbe0')
s.cloud(1080,376,190,'#fff4d0',shade=False,opacity=.85); s.cloud(1492,232,280,'#fff4d0',shade=False,opacity=.95)
def bird(x,y,k,rot=0):
    with s.at(x,y,k,rot): s.path('M-70 -12C-46 -34 -20 -26 -4 -4C14 -30 44 -36 72 -18C50 -20 30 -8 14 8C8 16 -6 16 -12 8C-28 -10 -48 -16 -70 -12Z','#8c1f4f'); s.path('M72 -18C50 -20 30 -8 14 8L4 2C20 -16 46 -26 72 -18Z','#5f1240'); s.path('M10 4L26 14L10 14Z','#ffc21f')
bird(826,352,.60,-8); bird(1412,98,.62,8); bird(1500,64,.42,-6)

# ------------------------------------------------------------------ far mesas
def mesa(x0,x1,yt,yb,col,seed=1,talus=.42,sp=70):
    r=random.Random(seed); h=yb-yt; ym=yt+h*(1-talus); dk=mix(col,'#b03050',.32); lt=lighten(col,.35)
    top=[(x0,yt+r.uniform(0,8)),(lerp(x0,x1,.3),yt),(lerp(x0,x1,.32),yt+7),(lerp(x0,x1,.66),yt+5),(lerp(x0,x1,.68),yt+13),(x1,yt+14)]
    body=[(x0-sp,yb),(x0-14,ym)]+[(x0-3,yt+22)]+top+[(x1+4,yt+30),(x1+14,ym),(x1+sp,yb)]
    cp=s.clip(f'<path d="{P(body)}"/>'); s.poly(body,col); s.raw(f'<g clip-path="{cp}">')
    for k,(f,t) in enumerate(((.13,.05),(.27,.09),(.43,.04))): s.rect(x0-sp,yt+h*f,x1-x0+2*sp,h*t,mix(col,'#d8452f',.22 if k%2==0 else .12))
    xs=lerp(x0,x1,.62); s.poly([(xs,yt),(x1+60,yt),(x1+sp+20,yb),(lerp(x0,x1,.80),yb),(lerp(x0,x1,.72),ym),(xs+6,yt+h*.3)],dk,opacity=.55)
    for f in (.16,.42,.52): x=lerp(x0,x1,f); s.poly([(x-4,yt+h*.1),(x+5,yt+h*.1),(x+2,ym-6)],dk,opacity=.6)
    s.raw('</g>'); s.path('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in top),stroke=lt,sw=5)
mesa(1035,1130,470,625,'#ffb455',3); mesa(1190,1290,440,625,'#ffb04e',4); mesa(1500,1640,430,625,'#ffb04e',5)
mesa(845,985,420,625,'#fb9146',6); mesa(1325,1480,398,640,'#f98a42',8)

s.rect(790,606,820,90,s.grad('#ffd98a','#ffb551',angle=90))

# ------------------------------------------------------------------ the main cliff
STR=[(0,'#fb9a52'),(34,'#f67d44'),(92,'#ee6440'),(150,'#f4793f'),(182,'#e2503f'),(262,'#d43e46'),(330,'#e2553f'),(364,'#c23548'),(440,'#a92a4b'),(520,'#8f2350')]
def wall(pts,y0,seed,shades=()):
    """canyon wall with bands of colored rock"""
    r=random.Random(seed); cp=s.clip(f'<path d="{P(pts)}"/>'); xa=min(p[0] for p in pts)-10; xb=max(p[0] for p in pts)+10
    s.raw(f'<g clip-path="{cp}">'); s.rect(xa,y0-60,xb-xa,900,STR[0][1])
    for k,(dy,col) in enumerate(STR[1:]):
        n=max(4,int((xb-xa)/46)); e=[(lerp(xa,xb,i/n),y0+dy+r.uniform(-7,7)) for i in range(n+1)]; s.path(sm(e)+f'V1000H{f1(xa)}Z',col)
        if k%3==1: s.path(sm([(x,y+3) for x,y in e]),stroke=lighten(col,.28),sw=5)
    for q in shades: s.poly(q,'#5d1140',opacity=.34)
    s.raw('</g>')
s.tree(34,166,136,'#0f9a7a',kind='round'); s.tree(84,168,96,'#19b48f',kind='round'); s.tree(604,172,92,'#19b48f',kind='round')
s.path('M-10 178C30 152 80 134 140 128H520C574 130 616 146 644 178L524 192H140Z',G1); s.path('M-10 178C30 152 80 134 140 128M520 128C574 130 612 145 636 170',stroke=G2,sw=7)
left=[(-20,174),(160,188),(160,700),(-20,700)]
right=[(500,192),(640,176),(650,228),(688,236),(698,322),(744,330),(754,424),(806,436),(818,544),(872,560),(894,700),(500,700)]
wall(left,172,2,shades=[[(104,160),(170,160),(170,700),(74,700)],[(20,196),(40,214),(30,330),(44,470),(22,600),(14,440),(24,320)]])
wall(right,176,5,shades=[[(500,170),(556,170),(590,700),(500,700)],[(612,170),(650,170),(660,234),(670,700),(628,700)],[(668,230),(704,230),(718,700),(682,700)],[(716,322),(758,322),(772,700),(730,700)],[(780,428),(822,428),(838,700),(796,700)],[(848,552),(900,552),(900,700),(860,700)]])
for a,b,y,y2 in ((524,640,190,177),(652,688,229,236),(700,744,323,331),(756,806,425,436),(820,872,545,560)): s.line(a,y,b,y2,'#ffbf7a',8)
s.line(-10,175,140,187,'#ffbf7a',8)
s.prop('lizard',622,452,88,rotate=-24); agave(672,232,30,G1,7,2); agave(724,326,36,'#19b48f',7,3); agave(786,431,34,G1,7,4); agave(848,552,40,'#19b48f',7,5)

# ------------------------------------------------------------------ the waterfall
FY0,FY1=186,668                                                            # lip and foot
fl=lambda y: lerp(142,92,(y-FY0)/(FY1-FY0)); fr=lambda y: lerp(522,592,(y-FY0)/(FY1-FY0)); fx=lambda t,y: lerp(fl(y),fr(y),t)
s.poly([(256,128),(430,128),(524,194),(140,194)],s.grad('#5eb2f8',W3))      # the stream above the lip
for a,b,y,w in ((300,372,142,5),(268,330,157,6),(366,448,153,6),(206,292,174,8),(356,452,171,8)): s.line(a,y,b,y,W5,w)
fall=[(140,186),(132,300),(118,420),(104,560),(88,690)]+[(596,690),(580,560),(560,420),(542,300),(524,186)]
s.path(sm(fall[:5])+'L'+sm(fall[5:])[1:]+'Z',s.grad(W2,W2,W3))
def ribbon(t,y0,y1,w0,w1,col):
    """a tongue of water with round (or pointed) ends"""
    xa,xb=fx(t,y0+w0),fx(t,y1-w1); a=f'A{f1(w1)} {f1(w1)} 0 0 0 {f1(xb+w1)} {f1(y1-w1)}'; b=f'A{f1(w0)} {f1(w0)} 0 0 0 {f1(xa-w0)} {f1(y0+w0)}' if w0 else ''
    s.path(f'M{f1(xa-w0)} {f1(y0+w0)}L{f1(xb-w1)} {f1(y1-w1)}{a}L{f1(xa+w0)} {f1(y0+w0)}{b}Z',col)
for t,y0,y1,w0,w1,col in (
  (.05,186,600,9,17,W1),(.20,186,520,10,20,W1),(.36,186,640,8,18,W1),(.53,186,470,11,20,W1),(.70,186,600,8,18,W1),(.86,186,540,10,18,W1),(.965,186,650,6,12,W1),
  (.05,190,440,3,7,W0),(.36,190,400,3,8,W0),(.70,190,420,3,8,W0),
  (.12,190,470,6,12,W3),(.28,190,450,6,13,W3),(.445,190,560,6,13,W3),(.615,190,520,6,12,W3),(.78,190,470,6,13,W3),(.92,190,500,5,10,W3),
  (.12,190,330,4,7,W4),(.28,190,270,4,8,W4),(.445,190,390,4,8,W4),(.615,190,340,4,7,W4),(.78,190,350,4,8,W4),(.92,190,320,3,6,W4),
  (.20,540,690,0,15,W4),(.09,610,690,0,16,W5),(.30,560,690,0,18,W5),(.42,600,690,0,20,W4),(.53,500,690,0,16,W4),(.62,560,690,0,20,W5),(.76,520,690,0,16,W4),(.86,580,690,0,18,W5),(.95,600,690,0,12,W4)): ribbon(t,y0,y1,w0,w1,col)
def strand(t,y0,y1,w,col):
    """a slim lens of falling water"""
    xa,xm,xb=fx(t,y0),fx(t,(y0+y1)/2),fx(t,y1); m=(y0+y1)/2; s.path(f'M{f1(xa)} {y0}Q{f1(xm+w)} {f1(m)} {f1(xb)} {y1}Q{f1(xm-w)} {f1(m)} {f1(xa)} {y0}Z',col)
for t_,y0,y1,w,col in ((.025,214,430,9,W5),(.085,206,330,9,'#ffffff'),(.17,204,300,8,W5),(.235,210,286,8,'#ffffff'),(.33,206,420,10,W5),(.40,204,330,9,'#ffffff'),(.485,208,480,10,W5),(.565,204,372,10,'#ffffff'),(.65,208,400,9,W5),(.74,204,350,10,'#ffffff'),(.83,208,440,10,W5),(.90,206,390,9,'#ffffff'),(.975,212,470,8,W5),
  (.06,470,612,9,'#ffffff'),(.16,480,600,9,W5),(.26,500,620,9,'#ffffff'),(.40,560,640,9,'#ffffff'),(.90,480,610,9,'#ffffff'),(.965,520,640,8,W5)): strand(t_,y0,y1,w,col)
s.path('M135 187C196 180 262 194 330 188S480 180 529 187C534 192 532 200 528 206C508 226 494 212 470 220S430 210 404 223S356 210 330 225S286 210 262 222S222 212 196 225S158 220 134 206C131 198 131 192 135 187Z',W4)
s.path('M136 186C196 177 262 191 330 185S480 177 528 186C531 190 530 196 527 199C508 214 494 202 470 210S430 200 404 212S356 200 330 214S286 199 262 211S222 202 196 214S156 208 136 199C133 195 133 190 136 186Z',W5)
s.path('M137 185C196 176 262 190 330 184S480 176 527 185C528 188 527 190 525 192C480 187 430 200 330 194S196 187 139 193C136 191 136 187 137 185Z','#ffffff')

# ------------------------------------------------------------------ dice: the luck in the water
PIPS={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(1,1),(-1,1),(1,-1)],5:[(-1,-1),(1,1),(-1,1),(1,-1),(0,0)],6:[(-1,-1),(-1,0),(-1,1),(1,-1),(1,0),(1,1)]}
def die(x,y,size,ax,ay,az,vals=(1,2,3),cols=('#ffffff','#e3ecff','#b9cdf6'),pip='#2a1240',sh=True):
    """a cube turned by three angles (degrees); its three visible faces show vals, brightest face first"""
    cx,sx,cy,sy,cz,sz=math.cos(rad(ax)),math.sin(rad(ax)),math.cos(rad(ay)),math.sin(rad(ay)),math.cos(rad(az)),math.sin(rad(az))
    def rot(v):
        X,Y,Z=v; Y,Z=Y*cx-Z*sx,Y*sx+Z*cx; X,Z=X*cy+Z*sy,-X*sy+Z*cy; X,Y=X*cz-Y*sz,X*sz+Y*cz; return X,Y,Z
    F=[]
    for n,u,v in (((0,0,1),(1,0,0),(0,1,0)),((0,0,-1),(-1,0,0),(0,1,0)),((1,0,0),(0,0,-1),(0,1,0)),((-1,0,0),(0,0,1),(0,1,0)),((0,1,0),(1,0,0),(0,0,-1)),((0,-1,0),(1,0,0),(0,0,1))):
        N=rot(n)
        if N[2]>.04: F.append((N,rot(u),rot(v)))
    h=size/2; light=lambda N: -.45*N[0]-.75*N[1]+.35*N[2]; F.sort(key=lambda f:-light(f[0])); q=[]
    for (N,u,v) in F:
        for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)): q.append((x+h*(N[0]+a*u[0]+b*v[0])*.93,y+h*(N[1]+a*u[1]+b*v[1])*.93))
    q=sorted(set((round(a,1),round(b,1)) for a,b in q)); cr=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); H=[]      # outline = hull
    for seq in (q,q[::-1]):
        k=[]
        for p_ in seq:
            while len(k)>1 and cr(k[-2],k[-1],p_)<=0: k.pop()
            k.append(p_)
        H+=k[:-1]
    if sh: s.poly([(a+size*.05,b+size*.08) for a,b in H],W0,W0,size*.12,opacity=.35)
    s.poly(H,'#93aee8','#93aee8',size*.10)
    for (N,u,v),col,val in zip(F,cols,vals):
        m=f'matrix({u[0]*h:.3f} {u[1]*h:.3f} {v[0]*h:.3f} {v[1]*h:.3f} {x+N[0]*h:.1f} {y+N[1]*h:.1f})'
        s.raw(f'<g transform="{m}"><rect x="-.97" y="-.97" width="1.94" height="1.94" rx=".26" fill="{col}"/><g fill="{pip}">'+''.join(f'<circle cx="{a*.52}" cy="{b*.52}" r="{.27 if val==1 else .185}"/>' for a,b in PIPS[val])+'</g></g>')
def drops(x,y,r,angs,col='#ffffff'):
    for a,d,q in angs: s.circle(x+math.cos(rad(a))*(r+d),y+math.sin(rad(a))*(r+d),q,col)
D1,D2=(238,366,108),(436,478,116)
for x,y,z in (D1,D2):                                                       # streaks: the dice are falling
    for dx,h,w in ((-z*.44,44,8),(-z*.06,58,10),(z*.32,40,8)): X=x+dx; Y=y-z*.70; s.path(f'M{f1(X-w/2)} {f1(Y)}L{f1(X)} {f1(Y-h)}L{f1(X+w/2)} {f1(Y)}A{w/2} {w/2} 0 0 1 {f1(X-w/2)} {f1(Y)}Z','#ffffff')
die(*D1,-28,34,-14,(5,3,1)); drops(D1[0],D1[1],86,((200,4,8),(222,12,5),(-20,6,8),(-42,14,5),(168,10,5)))
die(*D2,-34,-38,18,(6,2,4)); drops(D2[0],D2[1],92,((196,8,7),(172,4,5),(-12,4,8),(12,12,5),(-36,16,5)))

# ------------------------------------------------------------------ river
FB=lambda x: 640+(x-600)*.03; NB=lambda x: 905+x*.03                        # far and near water's edge
X0,SH=230,40                                                               # foot of the fall = 0 on the ruler; tilt of a line straight across the river
RV=lambda u,v: (X0+u-SH*v, lerp(FB(X0+u),NB(X0+u),v))
s.path(sm([(-10,652),(300,656),(880,650),(1240,660),(1610,672)])+'V1004H-10Z',s.grad('#1a66cb',W2,'#2482e4'))
s.path(sm([(600,652),(880,650),(1240,660),(1610,672)])+'V702C1300 692 1000 678 600 692Z',W1)
def lens(x,y,w,h,col): s.path(f'M{f1(x-w/2)} {f1(y-w*.015)}Q{f1(x)} {f1(y-h)} {f1(x+w/2)} {f1(y+w*.015)}Q{f1(x)} {f1(y+h*.35)} {f1(x-w/2)} {f1(y-w*.015)}Z',col)

# distance down the river (u), row (v), group. The averages A and B are computed from these, never placed by eye
DU=[(420,.23,'A'),(592,.15,'A'),(551,.63,'A'),(901,.19,'A'),(911,.68,'A'),(753,.40,'B'),(754,.90,'B'),(1078,.28,'B'),(1149,.77,'B'),(1266,.24,'B')]
UA=sum(u for u,_,g in DU if g=='A')/5; UB=sum(u for u,_,g in DU if g=='B')/5; print('average A',UA,'average B',UB,'ratio',round(UB/UA,2)); assert len(DU)==10
r=random.Random(4)
for u,v,g in DU:                                                            # every duck took its own wobbly way
    x1,y1=RV(u,v); x0=r.uniform(330,470); y0=r.uniform(730,800); n=5+int(u/260); pts=[(x0,y0)]
    for i in range(1,n): f=i/n; pts.append((lerp(x0,x1,f),lerp(y0,y1+8,f)+r.choice((-1,1))*r.uniform(14,34)*(1-abs(2*f-1)*.5)))
    s.path(sm(pts+[(x1-40,y1+8)]),stroke=W3,sw=9)
for _ in range(46):
    x=r.uniform(30,1600); y=lerp(FB(x)+26,NB(x)+30,r.random())
    if x<700 and y<800: continue
    lens(x,y,r.uniform(50,150),r.uniform(5,9),r.choice((W4,W3,W1,W4)))

# ------------------------------------------------------------------ boulders and foam at the foot of the fall
rock(846,676,92,62,'#b32f4d',2); rock(716,682,120,92,'#c23548',3); rock(788,690,86,52,'#d43e46',4)
def puffs(xs,y,rr,col,seed):
    q=random.Random(seed); d=''
    for x in xs: a=q.uniform(*rr); yy=y+q.uniform(-10,10); d+=f'M{f1(x-a)} {f1(yy)}a{f1(a)} {f1(a)} 0 1 0 {f1(2*a)} 0a{f1(a)} {f1(a)} 0 1 0 {f1(-2*a)} 0Z'
    s.path(d,col)
s.path(sm([(668,690),(716,682),(770,694),(830,682),(892,686),(884,700),(820,704),(760,708),(690,706)],closed=True),W5)
puffs(range(70,640,46),640,(34,52),W4,1); puffs(range(50,660,44),668,(34,50),W5,2)
s.path(sm([(-30,700),(-20,752),(40,776),(110,768),(170,800),(250,790),(320,820),(400,796),(480,808),(556,770),(640,772),(706,734),(670,696)],closed=True),W5)
s.path(sm([(-30,690),(-20,728),(60,752),(140,744),(196,774),(268,764),(338,792),(410,766),(480,778),(552,744),(624,742),(664,714),(640,690)],closed=True),'#ffffff')
puffs(range(52,650,50),694,(28,46),'#ffffff',3)
for x,y,w in ((92,712,40),(180,734,52),(268,706,44),(348,742,60),(440,716,46),(516,734,40),(590,706,36)): s.path(f'M{x-w} {y}q{w*.5} {w*.42} {w} 0q{w*.5} {w*.42} {w} 0',stroke='#bfe2fd',sw=7)
for x,y,a in ((-6,800,30),(86,806,22),(470,838,24),(690,776,20),(738,752,12),(410,836,12),(612,800,13)): s.ellipse(x,y,a*1.7,a*.62,W5); s.ellipse(x-a*.1,y-a*.1,a*1.2,a*.36,'#ffffff')
for x,y,q in ((56,574,8),(84,548,5),(150,566,6),(196,540,5),(262,568,7),(330,546,5),(388,572,7),(512,560,8),(560,536,5),(606,566,7),(640,590,5),(28,606,6)): s.circle(x,y,q,'#ffffff')      # spray
# one die has landed in the pool
PX,PY=590,872
s.ellipse(PX,PY+6,108,30,W1); s.path(f'M{PX-114} {PY+2}Q{PX-92} {PY-14} {PX-66} {PY}T{PX-10} {PY}T{PX+48} {PY}T{PX+112} {PY-4}',stroke=W4,sw=6)
wave=f'M{PX-100} {PY+2}Q{PX-80} {PY-10} {PX-56} {PY}T{PX-2} {PY+3}T{PX+52} {PY+1}T{PX+100} {PY-4}'
s.raw(f'<g clip-path="{s.clip(f"""<path d="{wave}V600H{PX-100}Z"/>""")}">'); die(PX-2,PY-32,108,-30,-30,-16,(4,1,2),sh=False); s.raw('</g>')
s.path(wave,stroke='#ffffff',sw=7); s.path(f'M{PX-40} {PY+20}H{PX+30}M{PX-10} {PY+29}H{PX+52}',stroke='#b9cdf6',sw=5,opacity=.8)
drops(PX,PY-46,70,((200,10,7),(222,18,5),(-24,12,8),(-46,20,5),(180,16,4),(-6,20,5)))

# ------------------------------------------------------------------ far bank
bank=[(862,626),(960,616),(1080,626),(1220,628),(1360,634),(1480,628),(1612,640)]
s.path(sm(bank)+'L1612 678L1240 666L880 656Z',G1); tufts(884,1610,lambda x: FB(x)-20,G1,seed=3)
s.path('M860 656L1240 666L1612 678V691L1240 677L860 665Z',G0); s.path(sm(bank),stroke=G2,sw=6)
s.path('M860 672L1240 684L1612 698',stroke=W4,sw=5)
saguaro(1553,646,122); agave(1500,648,40,'#19b48f',8,7); agave(974,628,40,G1,8,8); agave(1166,636,36,'#19b48f',8,9); bloom(1046,630,15); bloom(1086,640,12,'#ffffff'); bloom(1128,640,13,'#ffb0c8'); bloom(1010,642,11,'#ffffff')

# ------------------------------------------------------------------ the two tall flags, each at the average of its five ducks
def line_of_floats(u,col):
    N=11; pts=[RV(u,.05+1.05*i/N) for i in range(N+1)]; s.path(sm([(x+3,y+6) for x,y in pts]),stroke=W0,sw=7,opacity=.5); s.path(sm(pts),stroke='#ffffff',sw=6)
    for i,(a,b) in enumerate(pts):
        z=lerp(9.5,14,i/N); q=col if i%2==0 else '#ffffff'; s.ellipse(a+3,b+z*.75,z*1.15,z*.55,W0,opacity=.45); s.circle(a,b,z,darken(q,.22)); s.circle(a-z*.12,b-z*.14,z*.84,q); s.path(f'M{f1(a-z*.55)} {f1(b-z*.2)}a{f1(z*.6)} {f1(z*.6)} 0 0 1 {f1(z*.45)} {f1(-z*.42)}',stroke='#ffffff',sw=z*.24)
def flag(u,col,letter,ink='#ffffff',top=34):
    """a banner hung across the pole; its point aims at the exact spot"""
    x,y=RV(u,-.045); s.ellipse(x+10,y+3,30,8,'#07564f',opacity=.6)
    s.rect(x-8,top,16,y-top,'#fff6dc',r=6); s.rect(x+1,top,7,y-top,'#e0b98a',r=3); d=''
    for i in range(int((y-top)/56)): Y=top+20+i*56; d+=f'M{f1(x-8)} {f1(Y+16)}L{f1(x+8)} {f1(Y)}V{f1(Y+22)}L{f1(x-8)} {f1(Y+38)}Z'
    s.path(d,col); s.circle(x,top,15,'#ffc21f'); s.circle(x-4,top-4,5,'#fff3b5')
    w,Y0,Y1,Y2_=104,60,214,272; dd=f'M{f1(x-w)} {Y0}H{f1(x+w)}Q{f1(x+w-5)} {f1((Y0+Y1)/2)} {f1(x+w)} {Y1}L{f1(x)} {Y2_}L{f1(x-w)} {Y1}Q{f1(x-w+5)} {f1((Y0+Y1)/2)} {f1(x-w)} {Y0}Z'; cp=s.clip(f'<path d="{dd}"/>')
    s.raw('<g transform="translate(9 13)">'); s.path(dd,'#7a2a10',opacity=.24); s.raw('</g>'); s.path(dd,col)
    s.raw(f'<g clip-path="{cp}">'); s.path(f'M{f1(x+w*.46)} {Y0}Q{f1(x+w*.58)} {Y1-60} {f1(x+w*.42)} {Y2_}H{f1(x+w+10)}V{Y0}Z',darken(col,.14)); s.rect(x-w,Y0,12,Y1,lighten(col,.28)); s.rect(x-w,Y0,2*w,13,darken(col,.28)); s.raw('</g>')
    s.path(f'M{f1(x-w+20)} {Y1-14}L{f1(x)} {Y2_-24}L{f1(x+w-20)} {Y1-14}',stroke=lighten(col,.45) if ink=='#ffffff' else lighten(col,.6),sw=6)
    s.rect(x-w-14,Y0-13,2*w+28,15,'#a8502c',r=7); s.rect(x-w-14,Y0-13,2*w+28,5,'#d98a52',r=2.5)
    for sx in (-1,1): s.circle(x+sx*(w+16),Y0-6,11,'#ffc21f'); s.circle(x+sx*(w+16)-3,Y0-9,3.6,'#fff3b5')
    s.label(x,Y0+42,'Average',size=46,color=ink,weight=700); s.label(x,Y0+116,letter,size=118,color=ink,weight=900)
    return x,y
line_of_floats(UA,RED); line_of_floats(UB,GRN)
XA,_=flag(UA,RED,'A'); XB,_=flag(UB,GRN,'B',ink=INK)

# ------------------------------------------------------------------ tape measure from flag A to the reel in Chip's hand at flag B
T0,T1=(XA+4,430),(XB+8,456); TA=math.degrees(math.atan2(T1[1]-T0[1],T1[0]-T0[0])); TL=math.hypot(T1[0]-T0[0],T1[1]-T0[1])
with s.at(T0[0],T0[1],1,TA):
    s.rect(0,-13,TL,32,'#5d1140',opacity=.25); s.rect(0,-16,TL,32,'#fffdf2'); s.rect(0,9,TL,7,'#e6d7c4'); d=''; e=''
    for i in range(1,int(TL/11)): d,e=(d+f'M{i*11} -16V{-2 if i%5 else 5}',e) if i%5 else (d,e+f'M{i*11} -16V4')
    s.path(d,stroke=INK,sw=2.8,cap='butt'); s.path(e,stroke=RED,sw=4.6,cap='butt'); s.rect(-14,-23,20,46,'#a9b6dc',r=4); s.rect(-14,-23,8,46,'#e4eafc',r=3)
mx=(XA+XB)/2+2; my=lerp(T0[1],T1[1],(mx-T0[0])/(T1[0]-T0[0]))               # the sign on the tape: what made the gap
for sx in (-1,1): s.line(mx+sx*92,my+sx*4+16,mx+sx*92,my+46+sx*7,INK,5)
with s.at(mx,my+84,1,TA): s.rect(-136+6,-44+11,272,88,'#7a2a10',r=20,opacity=.28); s.rect(-136,-44,272,88,'#ffffff',r=20); s.rect(-129,-37,258,74,'none',r=15,stroke=VIO,sw=5)
s.label(mx,my+84,'Just luck!',size=52,color=INK,weight=800)

# ------------------------------------------------------------------ Chip, puzzled
CX,CY,CS=1424,462,212
s.ellipse(CX+10,CY+CS*.815,CS*.58,12,'#07564f',opacity=.55)
s.arm(CX+CS*.46,CY+20,CX+CS*.80,CY-2,CX+CS*.585,CY-CS*.44,CS,color=BLU)
s.chip(CX,CY,CS,pose='stand',arms=False,mood='think',color=BLU,shoes='#ffffff',hat='explorer',look=(-6,3),shadow=False)
s.glove(CX+CS*.57,CY-CS*.47,CS)
hx,hy=T1; s.circle(hx+4,hy+8,43,'#5d1140',opacity=.3); s.circle(hx,hy,43,VIO); s.path(f'M{f1(hx+19)} {f1(hy-38.6)}A43 43 0 0 1 {f1(hx-32)} {f1(hy+28.7)}A64 64 0 0 0 {f1(hx+19)} {f1(hy-38.6)}Z',darken(VIO,.3)); s.circle(hx,hy,21,'#fff0b0'); s.circle(hx,hy,8,VIO); s.path(f'M{f1(hx-31)} {f1(hy-11)}a33 33 0 0 1 18 -19',stroke='#c9a5ff',sw=6)
s.arm(CX-CS*.47,CY+22,CX-CS*.66,CY+76,hx+42,hy+20,CS,color=BLU); s.glove(hx+36,hy+14,CS)

# ------------------------------------------------------------------ ducks: one drawing, used ten times
Y1,Y2,Y3='#ffd91f','#f5ab00','#fff2a0'; wl='M-82 19Q-62 7 -44 17T-6 18T30 17T64 17T88 14'
s.defs.append(f"""<g id="ph1duck"><ellipse cx="4" cy="20" rx="86" ry="17" fill="{W1}"/>
<path d="M-24 -18L-30 -124" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>
<path d="M-64 -40C-58 -24 -40 -16 -16 -20C-4 -22 4 -28 8 -38L50 -34C62 -22 64 -2 56 12L46 28H-44C-62 14 -68 -8 -68 -26C-68 -34 -67 -38 -64 -40Z" fill="{Y1}"/>
<path d="M57 -20C62 -8 61 2 56 12L46 28H-44C-52 21 -58 12 -62 2C-30 16 36 14 57 -20Z" fill="{Y2}"/>
<circle cx="29" cy="-54" r="29" fill="{Y1}"/><path d="M57 -62A29 29 0 0 1 8 -34A40 40 0 0 0 57 -62Z" fill="{Y2}"/>
<path d="M-40 -8C-34 6 -8 12 10 1C16 -3 14 -11 8 -14C-8 -8 -24 -7 -40 -8Z" fill="{Y2}"/><path d="M-36 -8C-24 -5 -8 -6 7 -12" fill="none" stroke="{Y3}" stroke-width="4" stroke-linecap="round"/>
<path d="M52 -63C62 -67 76 -63 80 -56C80 -51 73 -50 68 -50L50 -48Z" fill="#ff7a1a"/><path d="M50 -49L68 -50C75 -49 76 -42 69 -40C60 -38 53 -41 49 -46Z" fill="#dd4f12"/>
<ellipse cx="38" cy="-60" rx="5.4" ry="7.4" fill="{NIGHT}"/><circle cx="36" cy="-63" r="2.4" fill="#fff"/><ellipse cx="30" cy="-46" rx="6" ry="4" fill="#ff9a4a"/>
<path d="M8 -60A22 22 0 0 1 22 -75" fill="none" stroke="{Y3}" stroke-width="6" stroke-linecap="round"/><path d="M-61 -30Q-58 -20 -50 -15" fill="none" stroke="{Y3}" stroke-width="5" stroke-linecap="round"/>
<path d="{wl}C70 44 -58 46 -82 19Z" fill="{W1}"/><path d="M-30 30H16M0 37H34" stroke="{Y2}" stroke-width="4.5" stroke-linecap="round" opacity=".75"/><path d="{wl}" fill="none" stroke="{W4}" stroke-width="5.5" stroke-linecap="round"/></g>""")
tilt=random.Random(8)
for u,v,g in sorted(DU,key=lambda d:d[1]):
    x,y=RV(u,v); k=lerp(.92,1.06,v); a=tilt.uniform(-6,6); col=RED if g=='A' else GRN
    with s.at(x,y,k,a):
        s.raw('<use href="#ph1duck"/>')
        s.path('M-30 -126C-14 -134 4 -116 32 -126L36 -83C8 -73 -10 -92 -27 -81Z',col); s.path('M14 -122Q22 -122 32 -126L36 -83Q26 -79 18 -79Z',darken(col,.18))
        s.label(1,-104,g,size=37,color='#ffffff' if g=='A' else INK,weight=900)

# ------------------------------------------------------------------ the start gate above the fall
for x in (112,548): s.rect(x-9,28,18,164,'#a8502c',r=4); s.rect(x+1,28,8,164,'#7a3324',r=3); s.circle(x,26,15,'#ffc21f'); s.circle(x-4,22,5,'#fff3b5')
s.path('M118 52C240 72 420 72 542 52V136C420 156 240 156 118 136Z','#7a2a10',opacity=.25); s.path('M118 46C240 66 420 66 542 46V128C420 148 240 148 118 128Z','#fffdf2'); s.path('M118 118C240 138 420 138 542 118V128C420 148 240 148 118 128Z','#ecd9c0')
s.label(330,99,'Same start',size=62,color=INK,weight=800)

# ------------------------------------------------------------------ near bank
near=[(-10,900),(90,890),(230,900),(380,918),(520,946),(700,962),(900,970),(1120,972),(1320,966),(1460,944),(1610,926)]
s.path(sm(near)+'V1004H-10Z','#f7903a'); s.path(sm([(x,y+34) for x,y in near])+'V1004H-10Z','#e9693a'); s.path(sm(near),stroke='#ffd08a',sw=9)
agave(560,972,58,G1,9,11); agave(800,1006,54,'#19b48f',9,12); agave(1290,1008,58,G1,9,13); agave(676,1010,40,G0,7,21); agave(930,1008,44,G0,7,22); agave(1152,1012,46,G0,7,23); agave(1400,1008,46,'#19b48f',8,24)
for x,y,r_,q in ((632,982,9,'#ffd08a'),(724,992,7,'#ffd08a'),(882,994,8,'#ffd08a'),(1110,992,9,'#ffd08a'),(1222,990,8,'#ffd08a'),(1354,990,7,'#ffd08a')): s.ellipse(x+2,y+3,r_*1.5,r_*.8,'#a93c33'); s.ellipse(x,y,r_*1.4,r_*.8,q)
bloom(596,988,13,'#ffffff'); bloom(846,986,14); bloom(1254,984,13,'#ffffff'); bloom(28,972,16); bloom(462,980,14,'#ffffff')
s.ellipse(1046,972,46,7,'#4a1033',opacity=.3); s.prop('turtle',1040,942,92)
def pear(x,y,k,col='#17a57f'):
    """prickly pear cactus with pink flowers; x,y = foot"""
    with s.at(x,y,k):
        for px,py,rx,ry,a,q in ((58,-96,30,40,28,.16),(-52,-92,32,42,-26,.05),(4,-150,34,46,4,0),(0,-52,44,58,0,0),(66,-168,22,30,18,.12),(-70,-160,24,32,-14,0)):
            cc=darken(col,q); s.raw(f'<g transform="translate({px} {py}) rotate({a})">'); s.ellipse(0,0,rx,ry,cc); s.path(f'M{rx*.3} {-ry*.94}A{rx} {ry} 0 0 1 {rx*.1} {ry}A{rx*1.5} {ry*1.3} 0 0 0 {rx*.3} {-ry*.94}Z',darken(cc,.24))
            for u,v in ((-.45,-.35),(-.1,.05),(-.5,.25),(-.12,-.6),(-.2,.6)): s.circle(u*rx,v*ry,3.2,'#d9ffe9')
            s.raw('</g>')
        for px,py,r_ in ((6,-200,15),(72,-202,12),(-78,-196,13),(76,-134,11)): bloom(px,py,r_)
pear(1538,1012,.80)
# wooden sign
for x in (120,398): s.rect(x-11,900,22,104,'#a8502c'); s.rect(x+2,900,9,104,'#7a3324')
with s.at(258,900,1,-2.5):
    s.rect(-214+6,-48+11,428,96,'#4a1033',r=14,opacity=.3); s.rect(-214,-48,428,96,'#ffd99a',r=14); s.path('M-214 30V34a14 14 0 0 0 14 14H200a14 14 0 0 0 14 -14V30Z','#e39a4e'); s.path('M-196 -35H-84M108 -35H198',stroke='#f0b768',sw=5)
    for x,y in ((-196,-4),(196,-4)): s.circle(x,y,6,'#a8502c')
    s.label(0,-3,'10 identical ducks',size=46,color=INK,weight=800)
s.save('/home/user/sky-book/art/princeton-henderson-1.svg')
