import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A canal junction. The big toll gate on the left guards the town that is hit hardest: thick smoke, a jam of boats, a water tank that is almost empty.
# Chip, the lock keeper, hoists a third coin onto its toll board. Most of the new paper boats, each with a question, turn to the two clearer towns.
s=Scene('rit-li-2','papaya',title='A toll that steers boats away from the town in trouble',
  desc='A sunny canal junction. On the left stands a giant open wooden gate. Behind it lies a town with thick dark smoke, many paper boats and a glass water tank that is almost empty. A price tag on the gate says Cheap power, and a sad child holds an empty bucket. Chip, a small computer chip in a lock keeper cap, turns a big wheel and lifts a third coin onto the toll board. On the right, two other canals with small gates and one coin each lead to towns with little smoke and fuller tanks, and most of the new paper boats with question marks turn that way, where another child waves a flag.')
c=s.c; INK=c.ink; cos,sin,rad=math.cos,math.sin,math.radians; R=random.Random(7)
WOOD,WOODD,WOODL,WOODX='#e0813f','#a84f2f','#ffb673','#6e2c2c'
CREAM,GOLD,GOLDD='#fff3dc','#ffd21f','#e39a12'
TEAL,TEALD,TEALL='#12a9b4','#0b7f92','#7fe3dc'
VIO,VIOD,VIOL='#7d4be0','#5630ad','#b79bff'
CRIM,CORAL='#d8344f','#ff7f50'

# ================================================================== helpers
def sm(pts,closed=True,k=1/6):
    """a soft curve through the points"""
    n=len(pts); g=(lambda i:pts[i%n]) if closed else (lambda i:pts[max(0,min(n-1,i))]); d=f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if closed else n-1):
        a,b,e,f=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(e[0]-a[0])*k)} {f1(b[1]+(e[1]-a[1])*k)} {f1(e[0]-(f[0]-b[0])*k)} {f1(e[1]-(f[1]-b[1])*k)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if closed else '')
def sm2(L,Q): return sm(L,False)+'L'+sm(Q[::-1],False)[1:]+'Z'          # a band between two soft edges
@contextlib.contextmanager
def inside(d):
    cp=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def box(x,y,w,h): return f'M{f1(x)} {f1(y)}h{f1(w)}v{f1(h)}h{f1(-w)}Z'
def fadeR(col,o0,mid=.5,om=.45):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*om:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def dull(q,t): return mix(q,'#6a2748',t)           # colors under the smoke

# ================================================================== things that every town has
def coin(x,y,r):
    s.circle(x+r*.07,y+r*.10,r,GOLDD); s.circle(x,y,r,GOLD); s.circle(x,y,r*.76,GOLDD); s.circle(x+r*.03,y+r*.04,r*.70,'#ffdf55')
    s.path(f'M{f1(x-r*.52)} {f1(y-r*.12)}A{f1(r*.54)} {f1(r*.54)} 0 0 1 {f1(x-r*.05)} {f1(y-r*.53)}',stroke='#fff8cf',sw=f1(r*.12))
    if r>30: k=r/50; s.poly([(x+a*k,y+b*k) for a,b in ((0,-20),(6,-6),(20,-5),(9,5),(13,19),(0,11),(-13,19),(-9,5),(-20,-5),(-6,-6))],GOLDD,stroke=GOLDD,sw=f1(4*k))
def slot(x,y,r,col='#c99a6a'): s.path(f'M{f1(x-r)} {f1(y)}a{f1(r)} {f1(r)} 0 1 0 {f1(2*r)} 0a{f1(r)} {f1(r)} 0 1 0 {f1(-2*r)} 0Z',stroke=col,sw=max(3,r*.1),dash=f'{f1(r*.38)} {f1(r*.3)}',cap='butt')
def qmark(x,y,h,col,sw=None):
    k=h/60; s.path(f'M{f1(x-15*k)} {f1(y-16*k)}C{f1(x-15*k)} {f1(y-36*k)} {f1(x+17*k)} {f1(y-36*k)} {f1(x+16*k)} {f1(y-14*k)}C{f1(x+15*k)} {f1(y-2*k)} {f1(x)} {f1(y-3*k)} {f1(x)} {f1(y+11*k)}',stroke=col,sw=f1((sw or 11)*k)); s.circle(x,y+27*k,7*k,col)
PAPER={'cream':('#fff8e6','#ecd2b4','#d9b592'),'yellow':('#ffe36b','#f0b93a','#d99a20'),'pink':('#ffb9c9','#ef8ba4','#d56a88'),'mint':('#d3f7dc','#9cd9b6','#74bd97'),'sky':('#c4ecff','#8fcaee','#66aad6')}
def boat(x,y,k,col='cream',flip=False,q=True,tilt=0,t=0,water=None):
    """a folded paper boat, x,y = middle of its waterline; t dulls it under the smoke"""
    A,B,D=[dull(z,t) for z in PAPER[col]]; W=water or TEALD
    with s.at(x,y,k,0,flip):
        s.path('M-92 10Q0 62 92 10Q60 24 0 24T-92 10Z',W,opacity=.7); s.path('M-70 14Q0 44 70 14Z',mix(W,B,.35))
        s.raw(f'<g transform="rotate({tilt})">')
        s.poly([(-104,-50),(0,-20),(104,-50),(50,-4),(-50,-4)],D)
        s.poly([(0,-150),(-62,-16),(0,-12)],A); s.poly([(0,-150),(62,-16),(0,-12)],B)
        s.poly([(-104,-50),(-50,-16),(50,-16),(104,-50),(64,14),(-64,14)],A); s.poly([(104,-50),(64,14),(6,14),(50,-16)],B); s.path('M-50 -16L-64 14',stroke=B,sw=3)
        s.raw('</g>')
        s.path('M-86 13q11 -9 22 0t22 0t22 0t22 0t22 0t22 0t22 0t22 0',stroke=TEALL if not t else dull(TEALL,t),sw=5)
    if q:
        a=rad(tilt); px,py=(0,-58); X=px*cos(a)-py*sin(a); Y=px*sin(a)+py*cos(a); qmark(x+(-X if flip else X)*k,y+Y*k,66*k,dull(CRIM,t*.6),12)
def tower(x,y,k,level,t=0,text=None):
    """a glass water tank on legs; level 0..1 shows how much water is left"""
    q=lambda h:dull(h,t)
    with s.at(x,y,k):
        s.ellipse(8,2,74,10,NIGHT,opacity=.22)
        for a,b,cc in ((-34,-48,WOODD),(34,48,WOODX)): s.line(a*.7,-128,b*.7,-4,q(darken(cc,.1)),8)
        s.path('M-36 -128L44 -66M36 -128L-44 -66M-44 -66L50 -4M44 -66L-50 -4',stroke=q(WOODD),sw=6)
        for a,b,cc in ((-46,-60,WOOD),(46,60,WOODD)): s.line(a,-128,b,0,q(cc),13)
        s.rect(-74,-142,148,16,q(WOOD),r=5); s.rect(-74,-131,148,6,q(WOODD),r=3)
        d='M-64 -252V-150Q0 -132 64 -150V-252Z'; s.path(d,q('#e4fbff'))
        with inside(d):
            yy=-146-104*level; s.path(f'M-70 {f1(yy)}Q0 {f1(yy+15)} 70 {f1(yy)}V-120H-70Z',q('#1aa6e0')); s.path(f'M-70 {f1(yy)}Q0 {f1(yy-15)} 70 {f1(yy)}Q0 {f1(yy+15)} -70 {f1(yy)}Z',q('#8be4ff'))
            s.rect(34,-260,40,130,q('#0f4f86'),opacity=.18); s.rect(-54,-244,9,86,'#ffffff',r=4.5,opacity=.8 if not t else .55)
        for j in range(5): s.line(64,-160-j*22,64-(20 if j%2==0 else 12),-160-j*22+ (3),q(INK),4)
        s.path('M-64 -252V-150Q0 -132 64 -150V-252',stroke=q('#ffffff'),sw=5)
        s.path('M-78 -250Q0 -232 78 -250L6 -304Q0 -309 -6 -304Z',q(CRIM)); s.path('M6 -304Q0 -309 -2 -307L22 -242Q52 -243 78 -250Z',q(darken(CRIM,.25))); s.circle(0,-308,7,q(GOLD))
        if text: s.label(-4,-204,text,size=34/k*1.0,color=INK,weight=800,lh=1.0)
def scallop(C,P,cols,off=(5,9),every=2):
    """a bank of smoke: circles C and a filled shape P melt into one outline; short inner lines echo the bulges"""
    col,rim,hi=cols; dP=('<path d="M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in P)+'Z"/>') if P else ''
    for dx,dy,q in ((*off,rim),(0,0,col)): s.raw(f'<g transform="translate({dx} {dy})" fill="{q}">{dP}'+''.join(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}"/>' for x,y,r in C)+'</g>')
    d=''
    for i,(x,y,r) in enumerate(C):
        if i%every==0:
            q=r*.68; a0,a1=((18,96) if i%4 else (150,236)); d+=f'M{f1(x+q*cos(rad(a0)))} {f1(y+q*sin(rad(a0)))}A{f1(q)} {f1(q)} 0 0 1 {f1(x+q*cos(rad(a1)))} {f1(y+q*sin(rad(a1)))}'
    s.path(d,stroke=hi,sw=5)
def mass(edge,close,cols,r0,r1,seed,off=(5,9),every=2):
    """smoke on the far side of a scalloped edge; close = points that close the shape"""
    r_=random.Random(seed); C=[]; L=[math.dist(a,b) for a,b in zip(edge,edge[1:])]; T=sum(L); u=0
    while u<T:
        w=u; k=0
        while k<len(L)-1 and w>L[k]: w-=L[k]; k+=1
        a,b=edge[k],edge[k+1]; q=w/L[k]; r=r_.uniform(r0,r1); C.append((a[0]+(b[0]-a[0])*q+r_.uniform(-.2,.2)*r,a[1]+(b[1]-a[1])*q-r*.25,r)); u+=r*r_.uniform(.95,1.4)
    scallop(C,edge+close,cols,off,every)
def plume(P,cols,off=(4,7)): scallop(P,None,cols,off,every=1)
def puff(P,cols):
    """thin pale smoke"""
    for x,y,r in P: s.circle(x+r*.12,y+r*.16,r,cols[0])
    for x,y,r in P: s.circle(x,y,r,cols[1])
    for x,y,r in P: s.circle(x-r*.2,y-r*.22,r*.6,cols[2])
def chimney(x,y,w,h,t=0):
    q=lambda z:dull(z,t); s.poly([(x-w*.5,y),(x-w*.36,y-h),(x+w*.36,y-h),(x+w*.5,y)],q('#d9583f')); s.poly([(x+w*.1,y),(x+w*.08,y-h),(x+w*.36,y-h),(x+w*.5,y)],q('#a63a38'))
    for a,b in ((.62,.76),(.88,1)): s.poly([(x-w*(.5-.14*a),y-h*a),(x-w*(.5-.14*b),y-h*b),(x+w*(.5-.14*b),y-h*b),(x+w*(.5-.14*a),y-h*a)],q(CREAM)); s.poly([(x+w*.09,y-h*a),(x+w*.08,y-h*b),(x+w*(.5-.14*b),y-h*b),(x+w*(.5-.14*a),y-h*a)],q('#e0b99a'))
    s.rect(x-w*.44,y-h-w*.12,w*.88,w*.2,q('#a63a38'),r=w*.08)
def hall(x,y,w,h,t=0,cols=6,rows=2):
    """the data center: a long hall with racks of computers behind glass; x = middle, y = ground"""
    q=lambda z:dull(z,t); d=h*.22
    s.poly([(x-w/2,y-h),(x-w/2+d,y-h-d),(x+w/2+d,y-h-d),(x+w/2,y-h)],q('#a98bff')); s.poly([(x+w/2,y-h),(x+w/2+d,y-h-d),(x+w/2+d,y-d),(x+w/2,y)],q('#4526a0')); s.rect(x-w/2,y-h,w,h,q(VIO)); s.rect(x-w/2,y-h,w,h*.09,q(VIOL))
    u=(w-h*.2)/cols; hh=(h*.80)/rows
    for i in range(cols):
        for j in range(rows):
            X,Y=x-w/2+h*.1+i*u+u*.08,y-h+h*.15+j*hh; s.rect(X,Y,u*.84,hh*.86,q('#25125c'),r=u*.09)
            for m in range(3): s.rect(X+u*.12,Y+hh*(.14+.23*m),u*.32,hh*.09,q('#6f55c9'),r=1.5); s.circle(X+u*.66,Y+hh*(.18+.23*m),u*.075,(('#5ff0d0','#ffd23f','#ff7ab8')[(i+j+m)%3]))
def house(x,y,w,h,wall,roof,t=0):
    q=lambda z:dull(z,t); s.rect(x-w/2,y-h*.6,w,h*.6,q(wall)); s.rect(x+w*.2,y-h*.6,w*.3,h*.6,q(darken(wall,.16))); s.poly([(x-w*.62,y-h*.56),(x,y-h),(x+w*.62,y-h*.56)],q(roof)); s.poly([(x,y-h),(x+w*.62,y-h*.56),(x+w*.2,y-h*.56)],q(darken(roof,.22)))
    s.rect(x-w*.28,y-h*.42,w*.2,h*.2,q('#ffe28a'),r=2); s.rect(x+w*.02,y-h*.34,w*.18,h*.34,q(INK),r=2)
def bush(x,y,r,col): s.circle(x+r*.1,y-r*.8,r,darken(col,.22)); s.circle(x-r*.06,y-r*.9,r*.9,col); s.circle(x-r*.34,y-r*1.2,r*.32,lighten(col,.3))

# ================================================================== sky, sun, clean air on the right, smoke on the left
SX,SY=1486,112
s.rect(-2,-2,1604,620,s.grad('#ff6a3d','#ff9b54','#ffc877','#fff0b8')); 
d_=''
for k_ in range(20): a_,b_=2*math.pi*(k_+.27)/20,2*math.pi*(k_+.77)/20; d_+=f'M{SX} {SY}L{f1(SX+1600*cos(a_))} {f1(SY+1600*sin(a_))}L{f1(SX+1600*cos(b_))} {f1(SY+1600*sin(b_))}Z'
s.path(d_,'#fff3b0',opacity=.26)
s.circle(SX,SY,118,'#fff0a0',opacity=.45); s.circle(SX,SY,84,'#fff6c4',opacity=.7); s.circle(SX,SY,60,'#ffd000'); s.circle(SX-6,SY-6,50,'#ffdf3a')
for x,y,w in ((1172,104,176),): s.cloud(x,y,w,'#fff8ea')

# hills
s.path(sm([(560,430),(700,440),(860,396),(1010,420),(1180,384),(1360,418),(1500,380),(1640,404)],False)+'V700H560Z','#ffb35c')
s.path(sm([(560,480),(700,480),(900,440),(1060,462),(1250,430),(1420,462),(1640,430)],False)+'V900H560Z','#a5cf58')
s.path(sm([(560,520),(700,524),(900,484),(1060,498),(1260,470),(1420,496),(1640,474)],False)+'V900H560Z','#6fbb58')

# haze and smoke over the left half
i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5a1c48" stop-opacity=".92"/><stop offset=".55" stop-color="#7a2a4c" stop-opacity=".78"/><stop offset="1" stop-color="#b0504a" stop-opacity="0"/></linearGradient>'); s.rect(-2,-2,1000,900,f'url(#{i})')
S1,S2,S3=('#96495f','#7a3353','#b9697a'),('#713056','#54204a','#99506c'),('#51204a','#3a1438','#7d3c62')
mass([(1000,16),(930,80),(820,112),(700,120),(560,110),(400,112),(240,112),(100,130),(20,240),(-30,360)],[(-40,-40),(990,-40)],S1,34,54,4)
mass([(890,6),(820,56),(700,80),(560,66),(400,72),(250,64),(110,84),(10,170),(-40,280)],[(-40,-40),(890,-40)],S2,36,58,8)
mass([(770,-10),(712,58),(600,86),(420,84),(240,84),(90,88),(0,170),(-40,250)],[(-40,-40),(770,-40)],S3,30,46,12,every=99)
for x,y,r,a0,a1 in ((44,52,34,150,262),(104,34,22,150,262),(92,74,26,20,110),(604,40,34,150,262),(668,30,26,150,262),(640,66,28,10,100),(566,18,18,160,262)): s.path(f'M{f1(x+r*cos(rad(a0)))} {f1(y+r*sin(rad(a0)))}A{r} {r} 0 0 1 {f1(x+r*cos(rad(a1)))} {f1(y+r*sin(rad(a1)))}',stroke='#7d3c62',sw=5.5)

# ================================================================== land and the two other canals
LAND='#4fa653'
def band(L,Q,col): s.path(sm2(L,Q),col)
BL=[(1108,880),(1114,796),(1136,704),(1152,614),(1144,548)]; BR=[(1250,880),(1236,796),(1214,704),(1196,614),(1166,548)]
CL=[(1372,880),(1372,796),(1392,704),(1422,624),(1450,556)]; CR=[(1564,880),(1530,796),(1486,704),(1466,624),(1470,556)]
s.path(sm([(560,600),(820,560),(1000,540),(1260,540),(1640,560)],False)+'V880H560Z',LAND)
for L,Q in ((BL,BR),(CL,CR)):
    band([(x-13,y) for x,y in L],[(x+13,y) for x,y in Q],'#ffe3ae'); band([(x-13,y) for x,y in L],[(x-3,y) for x,y in L],'#d99a62'); band(L,Q,s.grad('#9deee0','#45c8c6',TEAL))
for x,y,w in ((1172,640,22),(1160,596,16),(1446,650,26),(1452,600,16)): s.rect(x-w/2,y,w,5,'#c9fbf0',r=2.5)

def cleartown(x,y,lv):
    chimney(x-94,y+4,30,132); puff([(x-90,y-156,15),(x-78,y-182,19),(x-58,y-210,15)],('#e9c4b2','#fff0e2','#ffffff'))
    for dx,w,h,wa,ro in ((-46,56,70,'#fff0cf','#ff6a4d'),(-2,52,84,'#ffe0b8','#d8344f')): house(x+dx,y+2,w,h,wa,ro)
    tower(x+82,y+20,.78,lv)
    hall(x-14,y+38,132,58,cols=5,rows=1)
cleartown(1150,520,.82); cleartown(1444,522,.74)
def poplar(x,y,h,col='#2f9d5f'):
    s.rect(x-h*.04,y-h*.2,h*.08,h*.2,WOODX); s.ellipse(x,y-h*.58,h*.17,h*.44,col); s.path(f'M{f1(x+h*.03)} {f1(y-h*1.02)}C{f1(x+h*.24)} {f1(y-h*.92)} {f1(x+h*.24)} {f1(y-h*.22)} {f1(x+h*.02)} {f1(y-h*.14)}C{f1(x+h*.12)} {f1(y-h*.4)} {f1(x+h*.12)} {f1(y-h*.8)} {f1(x+h*.03)} {f1(y-h*1.02)}Z',darken(col,.25)); s.ellipse(x-h*.06,y-h*.74,h*.035,h*.12,lighten(col,.3))
for x,y,h in ((1296,560,84),(1322,572,104),(1350,562,78),(1580,578,84),(1040,566,80)): poplar(x,y,h)
for x,y,r in ((1062,580,16),(1274,580,17),(1558,584,16),(1376,590,15)): bush(x,y,r,'#3aa866')

r_=random.Random(5)
def tuft(x,y,k,q):
    s.path(f'M{x} {y}q{-5*k:.1f} {-7*k:.1f} {-8*k:.1f} {-14*k:.1f}M{x} {y}q0 {-9*k:.1f} {1*k:.1f} {-18*k:.1f}M{x} {y}q{5*k:.1f} {-7*k:.1f} {9*k:.1f} {-13*k:.1f}',stroke='#2c8a50',sw=f1(3.2*k)); 
    for dx,dy in ((-8,-16),(1,-20),(9,-15)): s.circle(x+dx*k,y+dy*k,4.2*k,q); s.circle(x+dx*k,y+dy*k,1.7*k,GOLD if q!=GOLD else CRIM)
for x,y,k,q in ((1296,618,.8,'#ffffff'),(1586,700,1.2,'#ffffff'),(1584,790,1.5,GOLD),(1084,636,.9,'#ffffff')): tuft(x,y,k,q)

# ================================================================== the town that is hit hardest, seen through the gate
s.path(sm([(-30,540),(200,520),(520,540),(700,552),(800,592),(890,670),(990,790)],False)+'L1000 880H-30Z','#a04a48')
plume([(424,452,20),(436,424,28),(462,392,36),(500,356,44),(560,330,50)],S1); plume([(312,458,20),(296,430,28),(268,398,38),(226,366,46),(170,340,54),(100,372,46),(40,420,42)],S1)
plume([(368,438,22),(360,404,33),(376,366,44),(330,336,54),(420,330,52)],S2)
T1=.26
for x,h in ((312,140),(368,166),(424,146)): chimney(x,616,46,h,.14)
house(214,606,62,92,'#ffe0b8','#ff6a4d',T1); house(262,612,52,70,'#fff0cf','#d8344f',T1); house(478,614,50,74,'#fff0cf','#d8344f',T1)
hall(296,654,290,102,.10,cols=7,rows=2)
s.path('M-30 654H440L400 690L130 864H-30Z','#8a3b45'); s.path('M430 654H740C800 690 850 760 880 864H610L480 690Z','#7c3344')
LC=[(136,872),(206,786),(284,716),(334,676),(360,654)]; RC=[(614,872),(566,786),(506,716),(464,676),(440,654)]
s.path(sm2([(x-14,y) for x,y in LC],[(x+14,y) for x,y in RC]),'#e0a878'); s.path(sm2(LC,RC),s.grad('#3f8f97','#17909d',TEAL))
tower(534,700,1.0,.10,.08,'Water\nleft')
for x,y,k,q,f in ((404,680,.24,'cream',0),(372,696,.30,'pink',1),(444,702,.30,'yellow',0),(326,726,.38,'mint',0),(414,736,.40,'cream',1),(496,742,.38,'sky',1),(274,770,.48,'yellow',1),(372,786,.52,'pink',0),(474,788,.50,'cream',0)): boat(x,y,k,q,t=.10,tilt=(-3,3)[f])

# ================================================================== the basin in front: the current turns right
def wall(x0,x1,y):
    s.rect(x0,y,x1-x0,38,'#b56b48'); 
    for j in range(2):
        x=x0+2-(18 if j else 0); i=0
        while x<x1-6:
            a_,b_=max(x0+2,x),min(x1-2,x+34); s.rect(a_,y+4+j*17,max(4,b_-a_),14,('#dc9a6a','#c98055','#e7ad80')[(i+j)%3],r=3); x+=37; i+=1
    s.rect(x0-4,y-5,x1-x0+8,11,'#fff0cd',r=5)
s.path('M-30 850H140L640 872H1086L1640 866V1010H-30Z',TEAL); s.rect(-2,872,1604,140,s.grad(TEAL,'#0c8a9e'))
FLOW='#5ed8d0'
def flow(P,w,col=FLOW,tip=1.9):
    """a current on the water with an arrow head"""
    d=sm(P,False); s.path(d,stroke=col,sw=w,cap='butt'); (x0,y0),(x1,y1)=P[-2],P[-1]; a=math.atan2(y1-y0,x1-x0); h=w*tip
    s.poly([(x1+h*.95*cos(a),y1+h*.95*sin(a)),(x1+h*.62*cos(a+math.pi/2),y1+h*.62*sin(a+math.pi/2)),(x1+h*.62*cos(a-math.pi/2),y1+h*.62*sin(a-math.pi/2))],col)
flow([(-60,958),(300,960),(700,962),(1010,950),(1132,908),(1178,850),(1182,782)],40,tip=1.7); flow([(700,962),(1080,966),(1320,946),(1424,900),(1456,850),(1456,790)],40,tip=1.7)
flow([(120,958),(262,940),(332,896),(356,850)],14)
wall(1252,1372,868); wall(1566,1640,868)

# ================================================================== the giant gate: two leaves folded open, two posts, a roof, the toll board
P2=612                                   # left side of the right post
def leaf(x0,x1,yt0,yt1,yb0,yb1,lit):
    A,B=(WOOD,WOODD) if lit else (WOODD,WOODX); s.poly([(x0,yt0),(x1,yt1),(x1,yb1),(x0,yb0)],A)
    for i in range(1,4): u=i/4; s.line(x0+(x1-x0)*u,yt0+(yt1-yt0)*u,x0+(x1-x0)*u,yb0+(yb1-yb0)*u,B,4)
    for v in (.12,.5,.86): s.path(f'M{x0} {f1(yt0+(yb0-yt0)*v)}L{x1} {f1(yt1+(yb1-yt1)*v)}',stroke=B,sw=13,cap='butt')
    s.line(x0,yt0,x1,yt1,WOODL if lit else WOOD,9)
leaf(122,188,566,590,880,806,False); leaf(P2,556,566,590,880,806,True)
def post(x,w,y0,y1):
    s.rect(x,y0,w,y1-y0,WOOD); s.rect(x+w*.74,y0,w*.26,y1-y0,WOODD); s.rect(x,y0,9,y1-y0,WOODL)
    for yy,ln in ((y0+130,70),(y0+300,110),(y0+410,60),(y0+520,90)): s.path(f'M{x+26} {yy}v{ln}M{x+48} {yy+46}v{ln*.7}',stroke=WOODD,sw=4)
    for yy in (y0+236,y1-84): s.rect(x-5,yy,w+10,26,'#5a2140',r=4); s.rect(x-5,yy,w+10,7,'#8d4460',r=3.5); s.circle(x+14,yy+15,4,'#d99ab0'); s.circle(x+w-14,yy+15,4,'#d99ab0')
post(34,88,154,890); post(P2,88,154,870)
s.poly([(122,354),(122,434),(186,354)],WOODD); s.poly([(P2,354),(P2,434),(P2-64,354)],WOODX)
s.rect(6,150,722,34,WOOD,r=5); s.rect(6,172,722,12,WOODD,r=5); s.rect(6,150,722,8,WOODL,r=4)
RF='M-14 154L44 90H690L748 154Z'; s.path(RF,CRIM)
with inside(RF):
    for j in range(3):
        y=90+j*22; s.rect(-20,y+15,820,7,'#a8243f')
        for i in range(34): s.rect(-20+i*25+(12 if j%2 else 0),y,4,20,'#a8243f')
    s.rect(-20,86,820,9,'#ff7a86')
s.rect(-16,148,766,13,'#8f2037',r=5)
for x0,x1,y in ((26,130,888),(604,1074,922)):
    s.path(f'M{x0} {y}H{x1}'+f'q-14 22 -6 34H{x0+8}q8 -18 -8 -34Z','#0a7f92',opacity=.55)
s.path('M18 890q13 -10 26 0t26 0t26 0t26 0t20 -2',stroke=TEALL,sw=6)
# the board
BX,BY,BW,BH=128,178,474,186; bc=BX+BW/2-3
s.rect(BX+6,BY+9,BW,BH,NIGHT,r=16,opacity=.35); s.rect(BX,BY,BW,BH,WOODX,r=16); s.rect(BX,BY,BW,BH-8,'#b8573a',r=16); s.rect(BX+14,BY+12,BW-28,BH-32,CREAM,r=9); s.path(f'M{BX+24} {BY+60}V{BY+30}a8 8 0 0 1 8 -8H{BX+90}',stroke='#ffffff',sw=6)
CO=[bc-143,bc,bc+143]; CYY=BY+88; CR_=56
for x in CO: slot(x,CYY,CR_-5)
coin(CO[0],CYY,CR_); coin(CO[1],CYY,CR_)
CH=714
def chain(pts,sw=11): d='M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in pts); s.path(d,stroke='#4a1a33',sw=sw,cap='butt',dash='13 5'); s.path(d,stroke='#c98aa0',sw=f1(sw*.34),cap='butt',dash='13 5')
chain([(CO[2],BY+30),(CO[2],167)]); chain([(CO[2],167),(CH,167)]); chain([(CH,167),(CH,570)])
coin(CO[2],CYY+13,CR_); s.circle(CO[2],CYY-44,9,'none',stroke='#4a1a33',sw=7)
for x in (CO[2],CH): s.circle(x,167,17,'#4a1a33'); s.circle(x,167,8,GOLD)

# ================================================================== the pier, the wheel and Chip
PX0,PX1=604,1074
s.path(f'M{PX0} 846H{PX1}V912Q{PX1} 922 {PX1-10} 922H{PX0+10}Q{PX0} 922 {PX0} 912Z','#b56b48'); s.poly([(PX0+4,848),(PX0+24,768),(PX1-20,768),(PX1-2,848)],'#ffe0ac'); s.rect(PX0-4,843,PX1-PX0+8,14,'#fff0cd',r=5)
d=''.join(f'M{f1(PX0+24+(PX1-PX0-44)*u)} 768L{f1(PX0+4+(PX1-PX0-6)*u)} 846' for u in (.16,.33,.5,.67,.84))+f'M{PX0+15} 802H{PX1-12}'; s.path(d,stroke='#eec084',sw=4,cap='butt')
for j,y in enumerate((858,880,902)):
    for i in range(10):
        x=PX0+4+i*52+(-26 if j%2 else 0); x0,x1=max(PX0+3,x),min(PX1-3,x+48)
        if x1-x0>8: s.rect(x0,y+1,x1-x0,18,('#dc9a6a','#c98055','#e7ad80')[(i+j*2)%3],r=3)
CX,CY,CS=948,622,226; Kc=CS/200; COL='#8a55f0'
WX,WY,WR=734,612,70
def wheel(x,y,r,a0):
    for i in range(8):
        a=rad(a0+45*i); s.line(x+cos(a)*r*.2,y+sin(a)*r*.2,x+cos(a)*r*1.34,y+sin(a)*r*1.34,'#0a5f70',r*.17)
    for i in range(8):
        a=rad(a0+45*i); s.line(x+cos(a)*r*1.02,y+sin(a)*r*1.02,x+cos(a)*r*1.36,y+sin(a)*r*1.36,GOLD,r*.17)
    s.circle(x+4,y+6,r,'none',stroke='#08505f',sw=r*.24); s.circle(x,y,r,'none',stroke='#16b3bd',sw=r*.24); s.path(f'M{f1(x-r*.9)} {f1(y-r*.45)}A{r} {r} 0 0 1 {f1(x-r*.2)} {f1(y-r*.98)}',stroke='#9df0e6',sw=r*.08)
    s.circle(x+2,y+3,r*.28,'#08505f'); s.circle(x,y,r*.26,GOLD); s.circle(x,y,r*.12,GOLDD)
WA=8
s.rect(666,592,60,40,'#5a2140',r=8); s.circle(CH,602,30,'#4a1a33'); wheel(WX,WY,WR,WA)
s.ellipse(CX+14,CY+.82*CS+5,122,15,NIGHT,opacity=.25)
TILT=-5; ca,sa=cos(rad(TILT)),sin(rad(TILT)); W=lambda u,v:(CX+Kc*(u*ca-v*sa),CY+Kc*(u*sa+v*ca))
ARM=darken(COL,.12)
def arm(p,b_,q): s.path(f'M{f1(p[0])} {f1(p[1])}Q{f1(b_[0])} {f1(b_[1])} {f1(q[0])} {f1(q[1])}',stroke=ARM,sw=f1(17*Kc))
grip=lambda a_: (WX+cos(rad(a_))*WR*1.18,WY+sin(rad(a_))*WR*1.18)
G1,G2=grip(WA-45),grip(WA+45)
arm(W(-70,-14),(868,520),G1)
s.chip(CX,CY,CS,pose='stand',mood='joy',arms=False,color=COL,shoes='#ffcf1f',shadow=False,look=(-6,-6),rotate=TILT)
arm(W(-90,62),(866,752),G2)
def fist(x,y,k,rot=0):
    with s.at(x,y,k,rot):
        s.circle(1,2,18,'#ffffff'); s.path('M-13 14a18 18 0 0 0 29 1',stroke='#d9d3ee',sw=5)
        for v in (-12,-4,4,12): s.rect(-16,v-4.4,22,8.8,'#ffffff',r=4.4)
        for v in (-8,0,8): s.line(-13,v,1,v,'#cfc6ea',2.4)
fist(*G1,Kc,WA-45+90); fist(*G2,Kc,WA+45+90)
for r,a0,a1 in ((112,196,226),(112,148,176)): s.path(f'M{f1(WX+r*cos(rad(a0)))} {f1(WY+r*sin(rad(a0)))}A{r} {r} 0 0 1 {f1(WX+r*cos(rad(a1)))} {f1(WY+r*sin(rad(a1)))}',stroke='#fff0cd',sw=7)
with s.at(CX,CY,Kc,TILT):                # the lock keeper's cap
    s.path('M-90 -108C-122 -150 -100 -184 4 -188C106 -184 124 -148 92 -108Z','#12a9b4'); s.path('M30 -187C110 -178 124 -146 92 -108H40C66 -136 60 -168 30 -187Z','#0b7f92'); s.path('M-92 -140C-90 -164 -58 -174 -28 -177',stroke='#8fe9df',sw=7)
    s.rect(-90,-124,182,26,CREAM,r=6); s.rect(40,-124,52,26,'#e3cdb8',r=6); s.path('M-82 -100C-70 -76 -20 -72 20 -78C56 -82 84 -88 88 -100Z','#2b1250'); s.path('M-70 -95C-40 -84 0 -82 30 -86',stroke='#6a4ab8',sw=5)
    s.circle(0,-136,21,GOLDD); s.circle(-1,-137,18,GOLD); s.path('M-1 -148V-127M-10 -136C-10 -124 8 -124 8 -136M-6 -143H4',stroke='#8a4a12',sw=4)

# ================================================================== small gates with one coin
def gate(x,y,w,h):
    pw=w*.085
    for sx in (-1,1): X=x+sx*w/2; s.rect(X-pw/2,y-h,pw,h,WOOD); s.rect(X+pw*.15,y-h,pw*.35,h,WOODD)
    bh=h*.40; s.poly([(x-w*.62,y-h+2),(x-w*.50,y-h-h*.17),(x+w*.50,y-h-h*.17),(x+w*.62,y-h+2)],CRIM); s.rect(x-w*.62,y-h-3,w*1.24,7,'#8f2037',r=3)
    s.rect(x-w*.46,y-h+7,w*.92,bh,'#b8573a',r=7); s.rect(x-w*.46+5,y-h+12,w*.92-10,bh-10,CREAM,r=4); r=bh*.27
    for i in (-1,0,1): slot(x+i*w*.275,y-h+7+bh/2,r)
    coin(x-w*.275,y-h+7+bh/2,r*1.08)
boat(1164,596,.19,'pink'); boat(1444,588,.18,'mint')
gate(1180,846,164,196); gate(1456,850,206,208)

# ================================================================== two townspeople: one with an empty bucket, one who waves the boats in
def person(x,y,k,skin,skd,hair,top,topd,leg,act):
    with s.at(x,y,k):
        s.ellipse(4,0,34,6,NIGHT,opacity=.25)
        for sx in (-1,1): s.line(sx*10,-40,sx*12,-9,leg if sx<0 else darken(leg,.18),11); s.path(f'M{sx*12-11} 0a12 11 0 0 1 24 0Z','#4a1426')
        if act=='bucket':
            s.path('M-17 -80Q-40 -70 -22 -96',stroke=skd,sw=9)
            s.path('M-18 -88Q0 -94 18 -88L30 -32Q0 -26 -30 -32Z',top); s.path('M6 -90L18 -88L30 -32Q18 -29 10 -28.5Q18 -60 6 -90Z',topd); s.rect(-24,-44,48,6,CREAM,r=3)
            with s.at(47,-66,1,152):
                s.path('M-15 -13L-11 14H11L15 -13Z','#1aa6e0'); s.path('M3 -13L4 14H11L15 -13Z','#1177b4'); s.ellipse(0,-13,15,4.5,'#0b4d7a'); s.path('M-14 -13C-16 -36 16 -36 14 -13',stroke='#fff0cd',sw=3.4)
            s.path('M17 -82Q36 -84 47 -86',stroke=skin,sw=9); s.circle(47,-86,6.4,skin)
            s.path('M58 -42c5 7 6 13 0 14c-6 -1 -5 -7 0 -14Z','#35b4ff')
        else:
            s.line(36,-70,36,-196,'#fff0cd',5); s.circle(36,-197,4.5,GOLD); s.path('M34 -192C18 -202 4 -184 -22 -194L-14 -176L-22 -158C4 -148 18 -166 34 -156Z',GOLD); s.path('M34 -174C18 -184 4 -166 -16 -172L-22 -158C4 -148 18 -166 34 -156Z',GOLDD)
            s.path('M-16 -80Q-42 -88 -41 -122',stroke=top,sw=11); s.circle(-41,-126,7.4,skin); s.path('M16 -80Q38 -78 36 -104',stroke=topd,sw=11); s.circle(36,-108,7.4,skin)
            s.path('M-18 -88Q0 -94 18 -88L22 -34H-22Z',top); s.path('M4 -91Q12 -90 18 -88L22 -34H8Q14 -60 4 -91Z',topd); s.path('M-15 -66H15L20 -32H-20Z','#2f56d9'); s.path('M5 -66H15L20 -32H9Z','#2140a8'); s.path('M-13 -66L-11 -88M13 -66L11 -88',stroke='#2f56d9',sw=6); s.circle(-12,-64,2.6,GOLD); s.circle(12,-64,2.6,GOLD)
        s.rect(-6,-96,12,12,skd,r=3)
        if act=='bucket':
            for sx in (-1,1): s.circle(sx*22,-128,12.5,hair)
            s.circle(0,-113,25,hair); s.ellipse(0,-108,21,21,skin); s.path('M-22 -112C-20 -128 -8 -133 2 -132C14 -131 22 -122 22 -110C14 -122 6 -125 -2 -124C-8 -118 -14 -113 -22 -112Z',hair)
            for sx in (-1,1): s.ellipse(sx*8-3,-107,3.2,4.4,NIGHT)
            s.path('M-17 -116l9 -4M11 -116l-7 -4',stroke=hair,sw=3); s.path('M-9 -94q6 -6 11 0',stroke='#5a2130',sw=3); s.circle(-21,-98,6.4,skin)
        else:
            s.circle(0,-110,24,hair); s.ellipse(0,-107,20.5,21,skin); s.path('M-23 -108C-26 -136 26 -138 23 -108C16 -120 6 -124 -4 -122C-12 -120 -18 -114 -23 -108Z',hair)
            for sx in (-1,1): s.ellipse(sx*8,-107,3.2,4.4,NIGHT); s.ellipse(sx*13,-99,3.6,2.4,'#ff8f8f',opacity=.7)
            s.path('M-8 -99h16q-1 10 -8 10t-8 -10Z','#7a1f4a')
person(672,838,1.0,'#9a5f3e','#7b4730','#2a1230','#ff8fb0','#e0607f','#9a5f3e','bucket')
person(1308,812,.86,'#e0a47c','#c98a62','#6b3522','#ff6a4d','#d8344f','#2f56d9','flag')

# ================================================================== the new boats: one more for the smoky town, the rest turn right
def wake(x,y,k):
    for dx,dy,w in ((-150,2,46),(-138,16,30),(-168,16,22)): s.rect(x+dx*k-w/2*k,y+dy*k,w*k,7*k,'#c9fbf0',r=3.5*k)
boat(1184,858,.54,'yellow'); boat(1462,868,.60,'cream')
boat(360,900,.74,'pink',tilt=-3); 
for x,y,k,q,f,tl in ((556,950,.88,'cream',0,-3),(812,968,1.06,'mint',0,2),(1066,952,.90,'sky',0,-4),(1300,946,.80,'pink',0,-3)): wake(x,y,k); boat(x,y,k,q,bool(f),tilt=tl)

# ================================================================== words
def pill(x,y,t,fill,col,size=40):
    w=text_w(t,size,700)+52; h=size*1.66; s.rect(x-w/2+4,y-h/2+7,w,h,NIGHT,r=h/2,opacity=.3); s.rect(x-w/2,y-h/2,w,h,fill,r=h/2); s.label(x,y,t,size=size,color=col); return w,h
pill(214,956,'Questions','#ffffff',INK,38)
s.label(346,48,'Too much already',size=46,color='#fff3dc',weight=800)
# the toll goes up
s.arrow(762,470,762,212,color='#ffffff',sw=26,head=58); s.arrow(762,468,762,214,color=CRIM,sw=17,head=50)
s.label(894,300,'Toll up',size=62,color=INK,weight=800)
# room in the two clear towns
s.rect(1195,199,254,70,NIGHT,r=35,opacity=.25); s.poly([(1244,240),(1226,290),(1296,250)],'#ffffff'); s.poly([(1392,240),(1500,296),(1340,250)],'#ffffff'); s.rect(1191,191,254,70,'#ffffff',r=35); s.label(1318,226,'Room here',size=42,color='#1c7a4c')
# cheap power brings the boats in
with s.at(150,486,1,-6):
    d='M-98 -39H132a14 14 0 0 1 14 14V25a14 14 0 0 1 -14 14H-98L-134 10V-10Z'; s.raw('<g transform="translate(5 8)" opacity=".35">'); s.path(d,NIGHT); s.raw('</g>'); s.path(d,GOLD); s.path('M-134 6V10L-98 39H132a14 14 0 0 0 14 -14V19Q10 35 -134 6Z',GOLDD); s.circle(-107,0,9,'#5a2140'); s.label(23,-2,'Cheap power',size=36,color=INK,weight=800)
s.path('M45 497C22 470 38 422 66 403',stroke='#fff0cd',sw=5); s.circle(68,401,7,'#5a2140')
s.save('/home/user/sky-book/art/rit-li-2.svg')
