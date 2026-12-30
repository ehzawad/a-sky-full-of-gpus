import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
from math import cos,sin,pi,radians as rad
KEY='central-florida-shang-2'
s=Scene(KEY,'firefly',title='Shrink a picture AI by studying its rough drafts',desc='A cutaway of a ruler maker\'s workshop at night. Pictures walk down a staircase whose side is a long ruler with countless fine marks: the first is random fuzz, the last a clear tiger. Under the stairs, Chip measures half-clear rough drafts and paints a few bold marks on a simple ruler.')
c=s.c
INK='#072a2f'; DEEP='#0b3a45'; CREAM='#fff6dc'
OR,ORd,ORl='#ff8a3d','#d4602a','#ffb27a'
PK,PKd,PKl='#ff5c8a','#c93469','#ff9ab6'
LB,LBd,LBl='#7fd8ff','#3f9fd0','#c9f0ff'
GO,GOd,GOl,GOdd='#ffc21f','#e0930f','#fff0a3','#a5640a'
def inside(shape,*draw):
    """draw (path, colour, opacity) clipped to a shape, so that shading never leaves it"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d in draw: s.path(d[0],d[1],opacity=d[2] if len(d)>2 else None)
    s.raw('</g>')
def ln(d,col,sw,**k): return s.path(d,stroke=col,sw=sw,**k)
def glow(x,y,rx,ry,col,o):
    """a light that fades out (a gradient, no blur)"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset=".55" stop-color="{col}" stop-opacity="{o*.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); s.ellipse(x,y,rx,ry,f'url(#{i})')

# ================================================================== the picture that is made: a tiger, 400 x 400
T1,T2,T3,TS='#ff9130','#e86a1c','#ffb768','#35152b'                # tiger orange, shade, light, stripes
def tiger():
    """the finished picture, 400 x 400"""
    s.rect(-2,-2,404,404,s.grad('#3fc3c0','#9be8c4','#eefbb8'))
    s.circle(200,168,150,'#fff6b0'); s.circle(200,168,120,'#fffbd6')
    def leaf(x,y,L,a,w,col,dk):
        with s.at(x,y,1,a):
            s.path(f'M0 0C{L*.25} {-w} {L*.8} {-w*.8} {L} 0C{L*.8} {w*.8} {L*.25} {w} 0 0Z',col); s.path(f'M0 0L{L} 0C{L*.8} {w*.8} {L*.25} {w} 0 0Z',dk)
    for a in ((-20,300,150,-74,34),(-14,330,170,-48,36),(420,300,150,-108,34),(414,332,170,-134,36)): leaf(*a,'#2f9e6b','#1d7d5a')
    # tail
    t='M318 392C384 398 392 330 356 306C334 290 336 262 358 258'
    ln(t,T2,40); ln(t,T1,30)
    ln(t,TS,40,cap='butt',dash='0 42 12 28 12 26 12 999')                      # three rings
    P=[(356,306),(334,290),(336,262),(358,258)]; Q_=[P[-1]]
    while len(P)>1: P=[(a[0]+(b[0]-a[0])*.44,a[1]+(b[1]-a[1])*.44) for a,b in zip(P,P[1:])]; Q_.insert(0,P[-1])
    ln('M%.1f %.1fC%.1f %.1f %.1f %.1f %.1f %.1f'%sum(Q_,()),TS,40)             # and a dark tip
    # body
    b='M112 236C70 290 62 350 60 410H330C330 350 326 290 288 236Z'
    s.path(b,T1); inside(b,('M262 230C300 290 300 350 292 420H340V230Z',T2),
        ('M56 316Q92 312 116 330Q90 334 58 334Z',TS),('M56 356Q92 350 120 368Q90 374 54 376Z',TS),('M74 276Q104 278 122 294Q100 296 70 292Z',TS),('M336 316Q300 312 276 330Q302 334 336 334Z',TS),('M336 356Q300 350 272 368Q302 374 336 376Z',TS),('M322 276Q292 278 274 294Q296 296 326 292Z',TS))
    s.path('M200 232C150 240 140 300 150 410H250C260 300 250 240 200 232Z','#fff6e6'); s.path('M214 236C232 290 232 350 226 410H250C260 300 250 240 214 236Z','#f0d9c4')
    for x in (150,250): s.path(f'M{x-38} 404C{x-40} 372 {x-20} 362 {x} 362C{x+20} 362 {x+40} 372 {x+38} 404Z',T1 if x<200 else T2); ln(f'M{x-12} 384v18M{x+12} 384v18',TS,5)
    # ears
    for q in (-1,1):
        with s.at(200,0,1,0,q>0): s.circle(-88,86,37,TS); s.circle(-86,90,31,T1 if q<0 else T2); s.circle(-82,95,18,'#ffd9b8')
    # fur on the cheeks
    f='M106 170L66 182L92 196L58 214L90 220L68 246L104 242L98 266L136 256L200 278L264 256L302 266L296 242L332 246L310 220L342 214L308 196L334 182L294 170Z'
    s.path(f,'#fff6e6'); inside(f,('M262 160L350 160V290H236Q262 250 258 220Z','#f0d9c4'))
    h='M94 164C90 98 138 66 200 66C262 66 310 98 306 164C304 214 262 246 200 246C138 246 96 214 94 164Z'
    s.path(h,T1); inside(h,('M262 60C296 120 286 200 226 250H320V60Z',T2))
    # stripes
    inside(h,*[(d,TS) for d in ('M200 52C212 76 211 106 200 126C189 106 188 76 200 52Z','M162 52C182 70 188 90 185 110C169 102 158 82 152 60Z','M238 52C218 70 212 90 215 110C231 102 242 82 248 60Z')])
    inside(h,*[(d,TS) for d in ('M88 120Q122 122 134 142Q108 146 88 138Z','M84 158Q118 156 130 172Q108 180 86 176Z','M90 196Q116 188 130 198Q114 210 94 212Z','M312 120Q278 122 266 142Q292 146 312 138Z','M316 158Q282 156 270 172Q292 180 314 176Z','M310 196Q284 188 270 198Q286 210 306 212Z')])
    # face
    for x in (156,244): s.ellipse(x,132,25,18,'#fff6e6')
    s.path('M200 186C158 184 134 204 136 228C138 252 168 262 200 258C232 262 262 252 264 228C266 204 242 184 200 186Z','#fff6e6'); s.path('M214 187C240 190 266 206 264 228C262 250 236 261 206 258.500C232 250 240 214 214 187Z','#f0d9c4')
    s.path('M178 150C182 176 180 190 176 200H224C220 190 218 176 222 150Z',T1)
    for x in (157,243): s.ellipse(x,163,21,23,TS); s.ellipse(x,163,17,19,'#ffd84a'); s.ellipse(x+1,164,11,14.5,'#1d1238'); s.circle(x-4,157,5,'#ffffff'); s.circle(x+5,171,2.4,'#ffffff')
    s.path('M176 196Q200 186 224 196Q222 212 200 219Q178 212 176 196Z','#ff6f91'); s.path('M182 197Q194 191 204 192',stroke='#ffc2d0',sw=5)
    ln('M200 219V230M200 230Q188 246 170 238M200 230Q212 246 230 238',TS,5.5); s.path('M186 240Q200 250 214 240Q210 256 200 256Q190 256 186 240Z','#c93469')
    for x,y in ((158,216),(150,228),(166,230),(242,216),(250,228),(234,230)): s.circle(x,y,2.8,TS)
    ln('M115 116Q126 98 146 88',T3,8)

_keep=s.out; s.out=[]; tiger(); s.defs.append('<g id="cfs2Tiger">'+''.join(s.out)+'</g>'); s.out=_keep
# the same tiger as 16 x 16 pixels, one hex digit per colour channel
PX="4cb4cb4cb4cb4cb4cb5cb7cb7cb5cb4cb4cb4cb4cb4cb4cb5cb5cb5cb5cb6cbcebfeafeafeafeaceb6cb5cb5cb5cb5cb5cb5cb5cb676a63b96edaec9ec9dcab86a426765cb5cb5cb6cb6cb7dbb63fb8f94a53743743a53f83fb8a527db6cb6cb7db7dbbebca7e94fa5fb7b63b63fb7fa5e73c97beb7db7db7db7dbeebeda743db9dcaf94f94dcadb9732edaeeb7db7db6b98dbfeadca853c83765e83e83875b73842dcafea7db6ca2868dbfebfecb63e83c96f96f85c96e83b52edbfeb7ca2862859dbbdadecda8fb7fedfabfabedbe96c97dcbdeb8da2963867c9396cdbfedfededcbaab9adbbecbedbbca476897396396396286cc8fb8fa6fecfedfddfdbfa6ea7aa73135235a73962868c9975c73f93fedfeefeeedbf93a52975c637533863969dabdab63f83f94feefeefeeedcf94e73a63b96e83884cebcebcc8b63d83f94feefeefeeedcf94c73a52ceba74953dfbdfb997743c73f94fc9fedfedea7e83a53622cb8f93e94efbefbeb6f93f93d73d73fc9eb8c62c62e72e62d73953ec8"
PX=['#'+''.join(ch*2 for ch in PX[i:i+3]) for i in range(0,768,3)]
FZ=['#ff5c8a','#ff8a3d','#ffd84a','#7fd8ff','#ffffff','#1f8f7a','#0e3b43','#7d55e8','#c8f06a']
def stage(x,y,w,t,seed,N=16):
    """the tiger with noise t: 1 = nothing but random squares, 0 = finished; x,y = top left"""
    R=random.Random(seed); u=w/N; cp=s.clip(f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{f1(w)}" rx="4"/>'); s.raw(f'<g clip-path="{cp}">')
    if t<.45: s.raw(f'<use href="#cfs2Tiger" transform="translate({f1(x)} {f1(y)}) scale({w/400:.4f})"/>')
    G={}
    for j in range(N):
        for i in range(N):
            if t<=0: continue
            n=R.choice(FZ); a=1
            if t>=.45: col=mix(PX[j*N+i],n,min(1,max(0,t+R.uniform(-.48,.48)*(1-t))))
            else:
                if R.random()>min(1,t*2.2): continue
                col=n; a=round(min(.85,.2+t*1.3*R.uniform(.55,1.35)),1)
            G.setdefault((col,a),[]).append((i,j))
    for (col,a),L in G.items(): s.path(''.join(f'M{f1(x+i*u-.2)} {f1(y+j*u-.2)}h{f1(u+.4)}v{f1(u+.4)}h-{f1(u+.4)}z' for i,j in L),col,opacity=a if a<1 else None)
    s.raw('</g>')

# ================================================================== the room
s.rect(-2,-2,1604,1004,s.grad('#0f4247','#17595a','#1f6e64'))
R=random.Random(3)
for j in range(12):                                              # wallpaper: small leaves
    for i in range(24):
        x,y=i*72+(36 if j%2 else 0),14+j*62
        s.path(f'M{x} {y+13}C{x-13} {y+2} {x-9} {y-11} {x} {y-17}C{x+9} {y-11} {x+13} {y+2} {x} {y+13}Z','#1a5f5d'); ln(f'M{x} {y+15}V{y-6}','#134e50',2.5)

# window with the evening outside
WX,WY,WW,WH=1216,34,330,470
arch=lambda g: f'M{WX-g} {WY+WH}V{WY+165}a{WW/2+g} {165+g} 0 0 1 {WW+2*g} 0V{WY+WH}Z'
glow(WX+WW/2,WY+230,380,330,'#f2e26b',.38)
s.path(arch(22),'#d98d50'); s.path(arch(13),'#f3bd7c')
view=arch(0); cp=s.clip(f'<path d="{view}"/>'); s.raw(f'<g clip-path="{cp}">')
s.rect(WX-5,WY-5,WW+10,WH+10,s.grad('#1d6a62','#6fb765','#f2e26b','#ffd27a'))
s.circle(WX+216,WY+150,62,'#fffbd6',opacity=.35); s.circle(WX+216,WY+150,44,'#fffbd6')
s.path(f'M{WX-5} {WY+300}Q{WX+90} {WY+236} {WX+190} {WY+292}T{WX+WW+5} {WY+262}V{WY+WH}H{WX-5}Z','#3a8f5a')
def tree(x,y,h,col):
    s.rect(x-4,y-h*.6,8,h*.6,'#0e3b43')
    for a,b,r in ((-.2,.5,.2),(.2,.52,.2),(0,.74,.25)): s.circle(x+a*h,y-b*h,r*h,col)
for x,h,q in ((1236,150,'#1f6250'),(1330,120,'#25735a'),(1500,170,'#1f6250')): tree(x,WY+400,h,q)
R=random.Random(12)
for _ in range(17):                                              # fireflies
    x,y=R.uniform(WX+20,WX+WW-20),R.uniform(WY+190,WY+390); z=R.choice([4,5,6]); s.circle(x,y,z*2.6,'#fff27a',opacity=.35); s.circle(x,y,z,'#fffbd0')
s.raw('</g>')
for d in (f'M{WX+WW/2} {WY}V{WY+WH}',f'M{WX} {WY+165}H{WX+WW}',f'M{WX} {WY+318}H{WX+WW}'): ln(d,'#d98d50',15,cap='butt'); ln(d,'#f3bd7c',8,cap='butt')

# ================================================================== the stairs, cut open: the side board is the old, fine ruler
X=[-34,206,436,672,914,1162,1400,1650]; Y=[250,340,430,520,610,700,790]
DX,DY=46,-26                                                     # depth: back edges lie up and to the right
SL=(Y[1]-Y[0])/(X[2]-X[1]); ang=math.degrees(math.atan(.3855)); bt=lambda x: 340+(x-206)*.3855+16        # top edge of the ruler board
BH=92
# the nook under the stairs
s.poly([(-2,bt(-2)+20),(1420,bt(1420)+20),(1420,1004),(-2,1004)],'#6b2a35')
glow(610,790,640,350,'#ff9a4a',.95)
JX,JY=850,786; glow(JX,JY-20,330,230,'#fff27a',.85)
for d in range(0,1300,86): s.poly([(d,bt(d)+30),(d+4,bt(d+4)+30),(d+4,1004),(d,1004)],'#5a2030',opacity=.5)
# steps: back to front
WOOD,WOODd,WOODl='#c9733c','#8f4a2c','#f0b26a'
for i in range(6):
    xa,xb,y=X[i],X[i+1],Y[i]; yn=y+90
    s.poly([(xa,y),(xb,y),(xb+DX,y+DY),(xa+DX,y+DY)],WOODl)                                              # tread
    s.poly([(xb,y),(xb+DX,y+DY),(xb+DX,yn+DY),(xb,yn)],WOODd)                                            # riser
    a,b=.16,.84; P=lambda x,yy,q:(x+DX*q,yy+DY*q)
    s.poly([P(xa,y,a),P(xb,y,a),P(xb,y,b),P(xa,y,b)],PK); s.poly([P(xb,y,a),P(xb,y,b),P(xb,yn,b),P(xb,yn,a)],PKd)      # carpet
    for q in (a+.06,b-.06): (x0,y0),(x1,y1),(x2,y2)=P(xa,y,q),P(xb,y,q),P(xb,yn,q); ln(f'M{f1(x0)} {f1(y0)}L{f1(x1)} {f1(y1)}L{f1(x2)} {f1(y2)}',GO,2.4,cap='butt')
zig=f'M{X[0]} {Y[0]}'+''.join(f'H{X[i+1]}V{Y[i]+90}' for i in range(6)); side=zig+f'V{f1(bt(X[6])+20)}L{X[0]} {f1(bt(X[0])+20)}Z'
s.path(side,WOOD)
for i in range(6): s.rect(X[i],Y[i],X[i+1]-X[i]+7,13,WOODl,r=4); s.rect(X[i],Y[i]+13,X[i+1]-X[i],7,WOODd)
for i in range(1,6):                                            # panels in the side of the stairs
    xa,xb,y=X[i]+58,X[i+1]-20,Y[i]+37; yb=bt(xb)-17; s.poly([(xa,y),(xb,y),(xb,yb)],'#a9592c'); s.poly([(xa+16,y+7),(xb,y+7),(xb,yb)],'#b9652f'); ln(f'M{f1(xa)} {y}L{xb} {f1(yb)}V{y}','#e39a5a',3)
# the ruler board
with s.at(0,bt(0),1,ang):
    L=1560; s.rect(-60,BH-4,L+60,24,'#3d1522',opacity=.55); s.rect(-60,0,L+60,BH,'#f6dd86'); s.rect(-60,BH-12,L+60,12,'#c99a45'); s.rect(-60,0,L+60,5,'#fff3bd')
    for m,h,w in ((0,17,2),(1,26,2.4),(2,36,3)):
        s.path(''.join(f'M{f1(-58+k*4.6)} 3v{h}' for k in range(int((L+50)/4.6)) if (0 if k%5 else 1 if k%10 else 2)==m),stroke='#5b2f16',sw=w,cap='butt')

with s.at(0,bt(0),1,ang): s.label(1004,63,'Fine: 32 bits',size=40,color='#4a230f',weight=800)

# ================================================================== the picture walks down the stairs and loses its fuzz
def boot(x,y,col,k=1,rot=0):
    with s.at(x,y,k,rot): s.path('M-11 -20H9V-9C24 -9 30 -2 30 5H-11Z',col); s.path('M-11 -20H-1V5H-11Z',lighten(col,.25)); s.rect(-13,2,45,6,darken(col,.4),r=3)
def walker(x,y,w,t,seed,fc,bc,rot=0,lift=0,f=10):
    """a framed picture on two legs; x = centre, y = the tread"""
    leg=29; h=w/2+f
    for q,up in ((-1,0),(1,lift)):
        lx=x+q*w*.22; ln(f'M{f1(lx)} {f1(y-leg-8)}V{f1(y-15-up)}','#0b3a45',10); boot(lx,y-6-up,bc,1,-14 if up else 0)
    with s.at(x,y-leg-h,1,rot):
        d=11; s.poly([(-h,-h),(-h+d,-h-d*.6),(h+d,-h-d*.6),(h,-h)],lighten(fc,.45)); s.poly([(h,-h),(h+d,-h-d*.6),(h+d,h-d*.6),(h,h)],darken(fc,.36))
        s.rect(-h,-h,2*h,2*h,fc,r=3); s.path(f'M{f1(-h+3)} {f1(h-6)}V{f1(-h+3)}H{f1(h-6)}',stroke=lighten(fc,.55),sw=4,cap='butt'); s.rect(-w/2-2,-w/2-2,w+4,w+4,darken(fc,.45))
        stage(-w/2,-w/2,w,t,seed)
S=[(108,164,1,'#fff6dc','#ff8a3d',-3,0),(340,174,.78,'#7fd8ff','#ffd23f',3,9),(574,188,.49,'#ff9ab6','#7fd8ff',-2,0),(814,202,.34,'#ffd23f','#ff5c8a',2,9),(1058,216,.17,'#8fe0a8','#ff8a3d',-2,0)]
for i,(x,w,t_,fc,bc,r_,l_) in enumerate(S):                      # shadows on the wall and on the carpet
    h=w/2+10
    with s.at(x+26,Y[i]+DY*.42-29-h+12,1,r_): s.rect(-h,-h,2*h+4,2*h+16,'#06262e',r=4,opacity=.34)
for i,(x,w,t_,fc,bc,r_,l_) in enumerate(S): s.ellipse(x+8,Y[i]+DY*.42-1,w*.42,6,'#5e1a3f',opacity=.5); walker(x,Y[i]+DY*.42,w,t_,40+i,fc,bc,r_,l_)
# fuzz that fell off
R=random.Random(21)
for i,n in enumerate((13,12,9,6,3)):
    for k in range(n):
        x=R.uniform(X[i]+8,X[i+1]+18); z=R.uniform(7,13); y=Y[i]-R.uniform(0,20)-z*.4
        if k%3==0 and i<4: x=X[i+1]+R.uniform(8,34); y=Y[i]+R.uniform(-46,62)
        s.raw(f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(z)}" height="{f1(z)}" fill="{R.choice(FZ[:6]+FZ[7:])}" transform="rotate({R.randint(-40,40)} {f1(x+z/2)} {f1(y+z/2)})"/>')

# ================================================================== the finished picture
TX,TW,TT=1376,358,500                                            # centre, width of the picture, top
s.rect(1150,872,460,140,'#2f8f7c'); s.rect(1150,872,460,10,'#5fc0a0')
for x in range(1160,1640,92): ln(f'M{x+40} 880L{x} 1004','#257a6c',4)
s.ellipse(TX+8,968,222,34,'#1c6257')
s.path(f'M{TX-206} 896V950A206 30 0 0 0 {TX+206} 950V896Z',PK); s.path(f'M{TX+112} 896V975A206 30 0 0 0 {TX+206} 950V896Z',PKd); s.path(f'M{TX-206} 944A206 30 0 0 0 {TX+206} 944V952A206 30 0 0 1 {TX-206} 952Z',GO)
s.ellipse(TX,896,206,28,PKl); s.ellipse(TX,894,206,28,'#ffd0dc'); s.ellipse(TX+14,896,176,20,'#ff9ab6')
f=18; h=TW/2+f; cy=TT+h
s.rect(TX-h+20,cy-h+4,2*h+26,2*h-10,'#06262e',r=6,opacity=.3)
d=20; s.poly([(TX-h,cy-h),(TX-h+d,cy-h-d*.6),(TX+h+d,cy-h-d*.6),(TX+h,cy-h)],GOl); s.poly([(TX+h,cy-h),(TX+h+d,cy-h-d*.6),(TX+h+d,cy+h-d*.6),(TX+h,cy+h)],GOdd)
s.rect(TX-h,cy-h,2*h,2*h,GO,r=4); s.path(f'M{TX+h} {cy-h}V{cy+h}H{TX-h}L{TX-h+f} {cy+h-f}H{TX+h-f}V{cy-h+f}Z',GOd); ln(f'M{TX-h+5} {cy+h-8}V{cy-h+5}H{TX+h-8}',GOl,6,cap='butt'); s.rect(TX-TW/2-3,cy-TW/2-3,TW+6,TW+6,GOdd)
stage(TX-TW/2,cy-TW/2,TW,0,1)
for qx in (-1,1):
    for qy in (-1,1): s.circle(TX+qx*(h-9),cy+qy*(h-9),5.5,GOl)
def spark(x,y,z,col='#fffbd0'):
    e=z*.24; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col)
s.label(TX-4,947,'Finished',size=42,color=INK,weight=800)

# ================================================================== Chip's workshop under the stairs
def draft(x,y,w,t,seed,rot,pin):
    with s.at(x,y,1,rot):
        s.rect(-w/2-8+4,-w/2-8+6,w+16,w+16,'#3d1522',r=3,opacity=.4); s.rect(-w/2-8,-w/2-8,w+16,w+16,'#fffbea',r=3); stage(-w/2,-w/2,w,t,seed)
        s.circle(1,-w/2-3+2,8,'#3d1522',opacity=.35); s.circle(0,-w/2-4,8,pin); s.circle(-2.5,-w/2-6.5,2.6,'#ffffff')
# pin board
bx,by,bw,bh=20,486,268,344
s.rect(bx+6,by+9,bw,bh,'#3d1522',r=12,opacity=.5); s.rect(bx,by,bw,bh,'#8f4a2c',r=12); s.rect(bx,by,bw,bh-5,'#d98d50',r=12); s.rect(bx+13,by+13,bw-26,bh-31,'#e9b877',r=5)
R=random.Random(5)
for _ in range(60): s.circle(R.uniform(bx+20,bx+bw-20),R.uniform(by+20,by+bh-28),R.uniform(1.6,3),'#c98f4d')
s.rect(bx+27,by+16,bw-54,50,CREAM,r=6); s.label(bx+bw/2,by+41,'Rough drafts',size=34,color=INK,weight=800)
draft(84,616,96,.58,61,-4,PK); draft(222,612,96,.32,62,3,LB); draft(88,744,96,.24,63,3,GO); draft(224,742,96,.17,64,-3,'#6fd08c')

# Chip behind the bench
CX,CY,CS=520,746,280; k=CS/200
RX,RY,RL,RH,GAP=404,842,736,100,64; MK=[RX+48+GAP*q for q in range(11)]; NOW=5            # the new ruler: eleven marks, five done; not eight, so that nobody reads '8 bits' as 'eight marks'
mx,my=MK[NOW]+1,RY+24; hx,hy=mx-24,my-90; gx,gy=346,742                                    # tip of the brush, right hand, hinge of the dividers
s.arm(CX+.46*CS,CY+.09*CS,CX+.67*CS,CY+.31*CS,hx,hy,CS,LB); s.arm(CX-.46*CS,CY+.11*CS,CX-.57*CS,CY+.34*CS,gx+10,gy+8,CS,LB)      # both arms start behind the body
s.chip(CX,CY,CS,arms=False,mood='happy',color=LB,shoes=OR,shadow=False,look=(-6,-1))
with s.at(CX,CY,k):                                              # round glasses
    for q in (-1,1): s.circle(q*23,-14,25,'none',stroke='#7a2f5a',sw=5.5)
    ln('M-2 -17q2 -4 4 0M-48 -18L-56 -22M48 -18L56 -22','#7a2f5a',5)

# paint pots
def pot(x,y,w,col,h=None):
    h=h or w*.86; dk=darken(col,.25); s.path(f'M{x-w/2} {y-h}L{x-w*.42} {y}Q{x} {y+w*.12} {x+w*.42} {y}L{x+w/2} {y-h}Z','#e8eef0'); s.path(f'M{x+w*.12} {y-h}L{x+w*.1} {y+w*.055}Q{x+w*.3} {y+w*.04} {x+w*.42} {y}L{x+w/2} {y-h}Z','#b4c6cc')
    s.path(f'M{x-w*.47} {y-h*.62}L{x-w*.44} {y-h*.24}Q{x} {y-h*.12} {x+w*.44} {y-h*.24}L{x+w*.47} {y-h*.62}Q{x} {y-h*.48} {x-w*.47} {y-h*.62}Z',col)
    s.ellipse(x,y-h,w/2,w*.15,'#f7fbfc'); s.ellipse(x,y-h+1,w*.43,w*.11,dk); s.ellipse(x,y-h+3,w*.42,w*.095,col)
    s.path(f'M{x-w*.4} {y-h+4}v{h*.34}a{w*.06} {w*.06} 0 0 0 {w*.12} 0v-{h*.2}a{w*.05} {w*.05} 0 0 1 {w*.1} 0v{h*.12}a{w*.05} {w*.05} 0 0 0 {w*.1} 0v-{h*.2}Z',col)
pot(966,856,92,PK); pot(1072,858,74,'#6fd08c')
ln('M1086 800L1112 748',OR,9); s.path('M1078 812l12 -22 9 5 -8 22Z','#0b3a45')

# bench
BY=884
s.rect(-2,BY,1172,64,'#d98d50'); s.rect(-2,BY,1172,7,'#f3bd7c')
for x,w in ((250,110),(20,60),(1010,150)): ln(f'M{x} {BY+50}h{w}','#bd763f',4)
s.rect(-2,BY+64,1172,60,'#8f4a2c'); s.rect(-2,BY+64,1172,9,'#6d3522')
for x in (34,418,802): s.rect(x,BY+82,336,60,'#7a3d24',r=6); s.rect(x+5,BY+87,326,60,'#a5582f',r=4); s.rect(x+5,BY+87,326,4,'#c9733c',r=2); s.circle(x+168,BY+107,10,'#5a2716'); s.circle(x+167,BY+105,9,GO); s.circle(x+164,BY+102,3,GOl)

# the new ruler: few marks, always the same distance apart
s.poly([(RX+6,RY+RH-2),(RX+RL+4,RY+RH-2),(RX+RL+28,RY+RH-22),(RX+RL,RY+RH-24)],'#7d3f24',opacity=.6)
s.poly([(RX,RY),(RX+16,RY-10),(RX+RL+16,RY-10),(RX+RL,RY)],'#fffef2'); s.poly([(RX+RL,RY),(RX+RL+16,RY-10),(RX+RL+16,RY+RH-10),(RX+RL,RY+RH)],'#c9a868')
s.rect(RX,RY,RL,RH,CREAM); s.rect(RX,RY+RH-10,RL,10,'#e6cf9a'); s.rect(RX,RY,RL,5,'#ffffff')
s.circle(RX+RL-24,RY+RH-30,9,'#c9a868'); s.circle(RX+RL-23,RY+RH-29,7,'#7d3f24')
for q,x in enumerate(MK):
    if q<NOW: s.path(f'M{x-9} {RY}h18v33a9 9 0 0 1 -18 0Z',PK); s.path(f'M{x+3} {RY}h6v33a9 9 0 0 1 -6 8.5Z',PKd)
    else: s.path(f'M{x-9} {RY+4}v29a9 9 0 0 0 18 0v-29',stroke='#c9a868',sw=3.5,dash='7 6',cap='butt')
    if q==NOW: s.path(f'M{x-10.5} {RY}h21v15q-3 6 -8 3q-6 -3 -13 3Z',PK)
s.label(RX+RL/2,RY+66,'Simple: 8 bits',size=40,color=INK,weight=800)

# right hand with the brush
ux,uy=(mx-hx),(my-hy); m=math.hypot(ux,uy); ux/=m; uy/=m; Q=lambda a,b:(mx-ux*a-uy*b,my-uy*a+ux*b)
s.poly([Q(40,-7),Q(40,7),Q(178,4),Q(178,-4)],OR); s.poly([Q(40,0),Q(40,7),Q(178,4),Q(178,0)],ORd); s.poly([Q(30,-10),Q(30,10),Q(56,8),Q(56,-8)],'#cfd9dc'); v=lambda a,b: '%.1f %.1f'%Q(a,b)
hair=f'M{v(32,-11)}Q{v(12,-15)} {v(-4,0)}Q{v(12,15)} {v(32,11)}Z'; s.path(hair,'#6b2f22'); inside(hair,(f'M{v(18,-20)}Q{v(12,-8)} {v(17,-3)}Q{v(23,3)} {v(16,8)}L{v(18,20)}L{v(-20,20)}L{v(-20,-20)}Z',PK),(f'M{v(18,4)}L{v(18,20)}L{v(-20,20)}L{v(-4,0)}Z',PKd,.7))
def fist(x,y,k,ang):
    """a white glove closed around a rod that runs along ang"""
    with s.at(x,y,k,ang):
        s.ellipse(2,7,22,20,'#cfc4ea'); s.ellipse(0,5,21,18.5,'#ffffff')
        for i in range(4): s.rect(-22.5+i*11,-17,12,32,'#cfc4ea',r=6); s.rect(-22+i*11,-18,10.4,31,'#ffffff',r=5.2)
        ln('M-20 13Q-4 23 12 17','#cfc4ea',10); ln('M-20 11.5Q-4 21 12 15.5','#ffffff',8.4)
fist(hx,hy,1.12,math.degrees(math.atan2(my-hy,mx-hx)))
# left hand with a pair of dividers on a draft: the same step as on the ruler
for q in (-1,1):
    s.poly([(gx+4,gy+q*4-6),(gx+4,gy+q*4+6),(286,gy+q*GAP*.36+5),(286,gy+q*GAP*.36-5)],GO if q<0 else GOd); s.poly([(289,gy+q*GAP*.345-5),(289,gy+q*GAP*.345+5),(256,gy+q*GAP/2)],'#dfe9ec' if q<0 else '#a9bcc2')
s.rect(gx+8,gy-6,34,12,GOdd,r=5); s.circle(gx,gy,15,GOdd); s.circle(gx-1,gy-1,12,GO); s.circle(gx-1,gy-1,4.5,GOdd)
fist(gx+25,gy+1,1.06,0)

# a firefly lights the work
with s.at(JX,JY,.92,-14):
    s.circle(48,20,46,'#f4ff9a',opacity=.45)
    for a_ in range(-60,121,30): u,v=cos(rad(a_)),sin(rad(a_)); ln(f'M{f1(48+u*42)} {f1(20+v*36)}L{f1(48+u*58)} {f1(20+v*50)}','#f9ffb0',5)
    for a_,l_ in ((-68,70),(-96,76)):
        with s.at(4,-10,1,a_+90): s.path(f'M0 0C-24 -20 -22 {-l_} 2 {-l_}C22 {-l_} 20 -20 0 0Z','#d8f6ff',opacity=.92); ln(f'M0 -8L1 {-l_*.74}','#8fd0e6',3)
    s.path('M20 -14C44 -20 78 -4 78 20C78 42 48 48 20 36Z','#eaff5c'); s.path('M22 37C52 46 78 40 78 20C70 32 48 34 22 26Z','#b9d92e'); ln('M34 -6Q56 -8 66 8','#fdffd8',5)
    s.path('M-14 -20C12 -26 34 -20 36 8C38 34 16 44 -10 34Z','#12636b'); s.path('M-6 36C18 42 38 32 36 8C30 22 14 28 -8 24Z','#0b3a45'); ln('M6 -18Q18 8 6 34',OR,5)
    s.circle(-20,4,29,'#17808a'); s.path('M7 -8a29 29 0 0 1 -41 37A46 46 0 0 0 7 -8Z','#0f5f69'); ln('M-41 -8a22 22 0 0 1 12 -14','#6fd0cf',5)
    ln('M-34 -22Q-42 -42 -57 -43M-16 -27Q-16 -46 -27 -56','#0b3a45',5); s.circle(-58,-43,6,PK); s.circle(-28,-57,6,PK)
    for x in (-34,-13): s.ellipse(x,-1,7.5,10,'#ffffff'); s.circle(x-1.5,2,5,'#1d1238'); s.circle(x-3,0,1.8,'#ffffff')
    ln('M-30 17q7 7 14 0','#fff6dc',4)

# ================================================================== signs and tools on the wall
def plate(x,y,w,text,size=40,h=62):
    s.rect(x-w/2+4,y-h/2+7,w,h,NIGHT,r=14,opacity=.35); s.rect(x-w/2,y-h/2,w,h,CREAM,r=14); s.rect(x-w/2+6,y-h/2+6,w-12,h-12,'none',r=9,stroke=OR,sw=4); s.label(x,y+1,text,size=size,color=INK,weight=800)
for x in (700,930): ln(f'M{x} -4V72','#c99a5a',6); ln(f'M{x-1} -4V72','#fff0cf',2.5)
plate(815,98,372,'Up to 4,000 steps')
ln('M196 20Q218 60 246 48','#c99a5a',6); ln('M196 19Q218 58 246 46','#fff0cf',2.5)
with s.at(362,50,1,-2):
    tg='M-126 0L-100 -32H132a11 11 0 0 1 11 11V21a11 11 0 0 1 -11 11H-100Z'; s.raw('<g transform="translate(4 7)" opacity=".35">'); s.path(tg,NIGHT); s.raw('</g>'); s.path(tg,CREAM); s.circle(-103,0,7,'#8f4a2c'); s.label(21,1,'Random fuzz',size=38,color=INK,weight=800)
# tools on pegs
def peg(x,y): s.circle(x+2,y+4,8,NIGHT,opacity=.4); s.circle(x,y,8,'#f3bd7c'); s.circle(x-2,y-2,3,'#fff3d9')
s.raw('<g opacity=".32" transform="translate(6 9)">'); s.path('M1072 40V166H1170Z',NIGHT); s.raw('</g>')
s.path('M1072 40V166H1170ZM1090 98V148H1129Z',OR); s.path('M1072 40V166H1170L1160 153H1086V58Z',ORd); s.path('M1090 98V148H1129L1123 141H1097V107Z','#9a4320')
for q in range(6): ln(f'M{1074} {78+q*14}h8',CREAM,3,cap='butt')
peg(1079,44)
s.path('M1034 296a66 66 0 0 1 132 0Z',NIGHT,opacity=.32); 
s.path('M1028 288a66 66 0 0 1 132 0ZM1062 276h64a32 32 0 0 0 -64 0Z',LB); s.path('M1028 288h132v-12h-132Z',LBd)
for q in range(13): a_=pi*q/12; r0=54 if q%3 else 48; ln(f'M{f1(1094+62*cos(a_))} {f1(282-60*sin(a_))}L{f1(1094+r0*cos(a_))} {f1(282-r0*sin(a_))}','#1d6f94',3,cap='butt')
peg(1094,230)
# things on the bench
with s.at(140,922,1,-4): s.poly([(-88,-9),(70,-9),(70,9),(-88,9)],GO); s.poly([(-88,2),(70,2),(70,9),(-88,9)],GOd); s.poly([(70,-9),(98,0),(70,9)],'#f7d9b0'); s.poly([(89,-3),(98,0),(89,3)],INK); s.rect(-104,-9,16,18,PK,r=5); s.rect(-90,-9,8,18,'#cfd9dc')
R=random.Random(8)
for k in range(9): x,y,z=R.uniform(20,380),R.uniform(888,936),R.uniform(9,13); s.raw(f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(z)}" height="{f1(z)}" fill="{FZ[k%6 if k%6!=5 else 7]}" transform="rotate({R.randint(-40,40)} {f1(x)} {f1(y)})"/>')
# a clean picture shines
for x,y,z in ((1218,456,20),(1252,428,10),(1580,458,19),(1552,432,9)): spark(x,y,z)
s.save('/home/user/sky-book/art/'+KEY+'.svg')
