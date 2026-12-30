import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('wisconsin-hu-2','glacier',title='A treehouse on two branches: a thin new language and its thick old relative',
  desc='High in a giant old tree above a glacier valley, a half-built treehouse rests on two branches: a thin bright green one marked Galician with ten leaves, and a thick old one marked Portuguese with 185 leaves. A sign on the trunk says 57 languages. Inside, Chip hammers a nail into the thin branch. A paper plane marked Axuda! flies in on the left, another marked Help! flies out on the right.')
c=s.c; INK=c.ink; sin,cos,rad=math.sin,math.cos,math.radians
OR,YE,VI='#ff6a3d','#ffc83d','#7a5cf0'; LIME,LIME2,LIME3='#b6ec3c','#e0ff8a','#74b21c'
G0,G1,G2,G3='#fff3b8','#ffd45a','#f2a530','#b56d18'; DK='#1b0f3b'

# ------------------------------------------------------------------ helpers
def ln(d,col,sw,**k): return s.path(d,stroke=col,sw=sw,**k)
def P(pts,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if close else '')
def inside(shape,*draw):
    """paths (d, fill[, options]) clipped to a shape, so that shading never leaves it"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d in draw: s.path(d[0],d[1],**(d[2] if len(d)>2 else {}))
    s.raw('</g>')
def lin(x1,y1,x2,y2,*stops):
    """linear gradient in canvas units; stops: (offset 0..1, colour[, opacity])"""
    i=s._id('u'); st=''.join(f'<stop offset="{o:.3f}" stop-color="{q[0]}"'+(f' stop-opacity="{q[1]}"' if len(q)>1 else '')+'/>' for o,*q in stops)
    s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}">{st}</linearGradient>'); return f'url(#{i})'
def glow(x,y,rx,ry,col,o):
    """soft light: a gradient that fades out, no blur"""
    i=s._id('s'); st=''.join(f'<stop offset="{q}" stop-color="{col}" stop-opacity="{o*v:.3f}"/>' for q,v in ((0,1),(.2,.74),(.4,.45),(.6,.22),(.8,.07),(1,0))); s.defs.append(f'<radialGradient id="{i}">{st}</radialGradient>'); s.ellipse(x,y,rx,ry,f'url(#{i})')
def bez(p,n=14): return [tuple((1-t)**3*p[0][i]+3*(1-t)**2*t*p[1][i]+3*(1-t)*t*t*p[2][i]+t**3*p[3][i] for i in (0,1)) for t in [k/n for k in range(n+1)]]
def curve(pts,start='M'):
    """a smooth line through all points"""
    d=f'{start}{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(len(pts)-1):
        a,b,c_,e=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
        d+=f'C{f1(b[0]+(c_[0]-a[0])/6)} {f1(b[1]+(c_[1]-a[1])/6)} {f1(c_[0]-(e[0]-b[0])/6)} {f1(c_[1]-(e[1]-b[1])/6)} {f1(c_[0])} {f1(c_[1])}'
    return d
def interp(tab,x):
    """smooth value of a small table [(x, value), ...] at x"""
    tab=sorted(tab)
    if x<=tab[0][0]: return tab[0][1]
    for (a,p),(b,q) in zip(tab,tab[1:]):
        if x<=b: t=(x-a)/(b-a); t=t*t*(3-2*t); return p+(q-p)*t
    return tab[-1][1]

# ================================================================== evening sky, glacier mountains, the valley far below
s.rect(-2,-2,1604,1004,lin(0,0,0,640,(0,'#1b56cc'),(.38,'#4f97ee'),(.62,'#9fcbf6'),(.80,'#ffd9b0'),(1,'#ffc07a')))
SX,SY=96,392
glow(SX,SY,640,500,'#ffe3d2',.95); glow(SX,SY,250,220,'#fff0b4',.95); s.circle(SX,SY,96,'#ffe9a0',opacity=.45); s.circle(SX,SY,66,'#fff6cf')
def streak(x,y,w,col,o=1):
    """a flat evening cloud"""
    with s.at(x,y,1,0,opacity=o): s.rect(-w*.5,-13,w,26,col,r=13); s.rect(-w*.30,-34,w*.52,26,col,r=13); s.rect(-w*.62,6,w*.6,20,col,r=10); s.rect(w*.02,8,w*.62,18,col,r=9)
ln(''.join(f'M{x-k*15} {y-k*5}q{k*9} {-k*9} {k*15} {k*4}q{k*6} {-k*13} {k*15} {-k*4}' for x,y,k in ((214,196,1.1),(262,176,.9),(300,206,.8),(176,222,.7))),'#23407f',4.5)
streak(250,120,250,'#ffffff',.92); streak(70,236,190,'#ffe0c4'); streak(1090,96,220,'#ffffff',.85); streak(1120,250,150,'#cfe4ff')
def peak(x,y,h,w,rock,snow='#fff1e2',cold='#bcd6fa',seed=1):
    """a mountain lit from the left"""
    r=random.Random(seed); L_=[(x-w,y),(x-w*.62,y-h*.34),(x-w*.38,y-h*.55),(x-w*.16,y-h*.84),(x,y-h)]; R_=[(x,y-h),(x+w*.2,y-h*.78),(x+w*.42,y-h*.52),(x+w*.7,y-h*.3),(x+w,y)]
    s.poly(L_+R_[1:],rock); s.poly([(x,y-h),(x+w*.2,y-h*.78),(x+w*.42,y-h*.52),(x+w*.7,y-h*.3),(x+w,y),(x+w*.10,y),(x+w*.16,y-h*.3),(x-w*.04,y-h*.52),(x+w*.05,y-h*.75)],darken(rock,.26))
    z=.46; s.poly([(x,y-h),(x-w*.16,y-h*.84),(x-w*.38,y-h*.55),(x-w*.44,y-h*.50),(x-w*.33,y-h*.44),(x-w*.27,y-h*.56),(x-w*.17,y-h*.40),(x-w*.10,y-h*.58),(x-w*.03,y-h*.48),(x+w*.05,y-h*.75)],snow)
    s.poly([(x,y-h),(x+w*.05,y-h*.75),(x-w*.03,y-h*.48),(x+w*.06,y-h*.44),(x+w*.13,y-h*.58),(x+w*.22,y-h*.42),(x+w*.30,y-h*.54),(x+w*.42,y-h*.52),(x+w*.2,y-h*.78)],cold)
peak(396,600,250,250,'#86aeea',seed=2); peak(1180,620,330,330,'#7ba6e6',seed=3); peak(20,600,150,170,'#8fb4ec',seed=5)
peak(236,612,286,262,'#5b87d6',seed=1); peak(960,625,330,290,'#5b87d6',seed=4)
# the valley floor, seen from high up: fields, a river from the glacier, a tiny town
s.rect(-2,596,1604,408,lin(0,596,0,1000,(0,'#7fc6b4'),(.22,'#4fa99a'),(.55,'#2c7f86'),(1,'#1c5a74')))
def patch(pts,col): s.path(curve(pts)+'Z',col)
for pts,col in (([(-40,612),(120,604),(330,612),(300,640),(90,636),(-40,646)],'#a9d88f'),([(330,618),(560,606),(760,622),(700,652),(420,650)],'#93cf9b'),([(900,612),(1130,602),(1290,622),(1240,660),(980,652)],'#a9d88f'),([(960,664),(1160,654),(1270,680),(1230,740),(1010,730)],'#6cbf8c'),([(-30,660),(80,652),(130,690),(60,740),(-40,730)],'#6cbf8c'),([(210,650),(360,648),(380,700),(230,720),(170,690)],'#e6d36a')): patch(pts,col)
s.path(curve([(262,596),(236,622),(300,648),(196,680),(150,716),(200,764)]),stroke='#d9f3ff',sw=13); s.path(curve([(262,596),(236,622),(300,648),(196,680),(150,716),(200,764)]),stroke='#8fd4f5',sw=7)
s.path(curve([(1010,700),(1060,676),(1150,672),(1230,690),(1210,722),(1110,734),(1030,724),(1010,700)])+'Z','#8fd4f5'); s.path('M1050 700H1130M1100 714H1180',stroke='#d9f3ff',sw=5)
def pine(x,y,h,q='#23786f'): s.poly([(x-h*.3,y),(x,y-h),(x+h*.3,y)],q); s.poly([(x,y-h),(x+h*.3,y),(x+h*.05,y)],darken(q,.28))
for x,y,h in ((1022,676,40),(1046,668,32),(1188,664,36),(1212,672,46),(352,640,30),(20,612,24),(38,618,30),(410,646,34),(434,656,40),(140,626,22),(330,700,44),(8,706,40)): pine(x,y,h)
def cottage(x,y,w,roof,lit=1):
    """a tiny house far below; x,y = foot"""
    h=w*.62; s.rect(x-w/2,y-h,w,h,'#fff0dc'); s.rect(x+w*.14,y-h,w*.36,h,'#e3bfa8'); s.poly([(x-w*.62,y-h),(x-w*.12,y-h-w*.52),(x+w*.30,y-h-w*.52),(x+w*.62,y-h)],roof); s.poly([(x-w*.12,y-h-w*.52),(x+w*.30,y-h-w*.52),(x+w*.62,y-h),(x+w*.14,y-h)],darken(roof,.22)); s.rect(x-w*.32,y-h*.66,w*.22,h*.36,'#ffb52e' if lit else '#7d8fc0')
s.poly([(214,560),(246,470),(262,470),(286,560),(300,600),(226,600)],'#d8f0ff'); s.poly([(256,470),(262,470),(286,560),(300,600),(268,600)],'#a9d3f7')        # the glacier
glow(60,640,360,120,'#ffe3a8',.45)
for x,y,w,q,l in ((42,668,30,'#ff6a3d',1),(84,660,28,'#7a5cf0',1),(120,672,32,'#ff6a3d',1),(66,694,36,'#ffc83d',1),(108,704,36,'#ff6a3d',0),(236,672,32,'#7a5cf0',1),(272,664,28,'#ff6a3d',1),(292,690,38,'#ffc83d',1),(244,700,38,'#ff6a3d',1)): cottage(x,y,w,q,l)
s.rect(176,628,18,48,'#fff0dc'); s.rect(186,628,8,48,'#e3bfa8'); s.poly([(171,629),(185,604),(199,629)],'#7a5cf0'); s.circle(185,641,5.5,'#ffb52e')          # the clock tower

# ================================================================== the giant old tree
BARK=['#f3b878','#e09a5e','#c98350','#b06d46','#97593d','#80493a','#6c3d39','#5a3439','#4a2b3a','#3d2338']
TOP=[(-30,704),(60,722),(180,748),(300,760),(430,757),(560,752),(690,756),(800,776),(900,792),(1000,798)]
BOT=[(-30,762),(60,790),(180,826),(300,852),(430,866),(560,876),(690,890),(800,906),(900,922),(1000,938)]
XS=[1000,900,800,690,560,430,300,180,60,-30]
def flow(t):
    """one line of growth: down the trunk, round the bend and out along the thick branch (t = 0 upper/left edge, 1 lower edge)"""
    d=40*math.exp(-7*t)                                          # the bark swells where the new thin branch sprouts
    return [(1290+190*t,-20),(1266+200*t,300),(1251+203*t,500),(1243+204*t,564),(1236+203*t-d*.72,602),(1233+202*t-d,626),(1231+200*t-d*.72,652),(1224+197*t,692+24*t),(1180+150*t,750+102*t),(1100+74*t,790+152*t)]+[(x,interp(TOP,x)*(1-t)+interp(BOT,x)*t) for x in XS]
def down(t):
    """one line of growth that stays in the trunk"""
    return [(1480+200*t,-20),(1466+200*t,300),(1451+205*t,540),(1430+200*t,730),(1392+225*t,880),(1336+265*t,1020)]
def dense(pts,m=10):
    o=[]
    for i in range(len(pts)-1):
        a,b,c_,e=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
        o+=bez([b,(b[0]+(c_[0]-a[0])/6,b[1]+(c_[1]-a[1])/6),(c_[0]-(e[0]-b[0])/6,c_[1]-(e[1]-b[1])/6),c_],m)[(1 if o else 0):]
    return o
Rb=random.Random(8)
def band(f,t0,t1,col): s.path(curve(f(t0))+curve(f(t1)[::-1],'L')+'Z',col,stroke=col,sw=1.5)
def lens(f,t,i0,i1,w,col,op=None):
    """a crack or ridge in the bark, thin at both ends"""
    q=dense(f(t))[i0:i1]; n=len(q)-1
    if n<3: return
    A,B=[],[]
    for i,(x,y) in enumerate(q):
        a,b=q[max(0,i-1)],q[min(n,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy) or 1; z=w*max(0,sin(math.pi*i/n))**.7; A.append((x+dy/L*z,y-dx/L*z)); B.append((x-dy/L*z,y+dx/L*z))
    s.path(curve(A[::2]+[q[-1]])+curve(B[::-2]+[q[0]],'L')+'Z',col,opacity=op)
def tree():
    for t0,t1,k in ((0,1,3),): band(flow,0,1,BARK[4])
    s.path(curve(down(-.16)[:4]+down(-.05)[4:5]+down(0)[5:])+f'L1700 1020V-20Z',BARK[6])
    T=[0,.075,.20,.36,.53,.70,.86,1]
    for k,(a,b) in enumerate(zip(T,T[1:])): band(flow,a,b,BARK[k])
    for k,(a,b) in enumerate(zip([0,.16,.36,.62],[.16,.36,.62,1.2])): band(down,a,b,BARK[6+k])
    for k in range(46):
        t=Rb.uniform(.04,.96); i0=Rb.randint(0,120); n=Rb.randint(14,40); q=int(min(6,t*7)); lens(flow,t,i0,i0+n,Rb.uniform(2.2,5),BARK[min(9,q+3)] if k%3 else BARK[max(0,q-1)],.85)
    for k in range(20):
        t=Rb.uniform(.03,.75); i0=Rb.randint(0,34); n=Rb.randint(10,22); q=int(6+t*3.4); lens(down,t,i0,i0+n,Rb.uniform(2.5,5.5),BARK[9] if k%3 else BARK[max(0,q-2)],.8)
# ---------- an upper limb (behind the trunk) and the crown
def clump(cx,cy,balls,col):
    """a mass of leaves: round shapes lit from the left"""
    sh=''.join(f'<circle cx="{f1(cx+a)}" cy="{f1(cy+b)}" r="{r}"/>' for a,b,r in balls); d_=darken(col,.30)
    s.raw(f'<g fill="{DK}" opacity=".20" transform="translate(7 13)">{sh}</g><g fill="{d_}">{sh}</g>')
    cp=s.clip(sh); s.raw(f'<g clip-path="{cp}">')
    for a,b,r in balls: s.circle(cx+a-r*.16,cy+b-r*.18,r*.90,col)
    for a,b,r in balls:
        s.circle(cx+a-r*.30,cy+b-r*.34,r*.56,mix(col,'#c8f07a',.26))
        for q in (0,1,2): X,Y=cx+a-r*.45+q*r*.26,cy+b-r*.30+(q%2)*r*.24; s.path(f'M{f1(X)} {f1(Y)}q{f1(r*.10)} {f1(-r*.13)} {f1(r*.22)} {f1(-r*.04)}',stroke=mix(col,'#ecffb0',.55),sw=5.5)
    s.raw('</g>')
def limb():
    limb_=[(1392,262),(1236,150),(1130,96),(1010,64),(880,6),(840,-30)]
    q=dense(limb_,8); n=len(q)-1
    for u0,u1,col in ((-1,1,BARK[6]),(-1,.45,BARK[4]),(-1,-.35,BARK[2]),(-1,-.72,BARK[0])):
        A,B=[],[]
        for i,(x,y) in enumerate(q):
            a,b=q[max(0,i-1)],q[min(n,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); w=44*(1-i/n)**.8+13; nxx,nyy=-dy/L,dx/L; A.append((x-nxx*w*u0*-1,y-nyy*w*u0*-1)); B.append((x-nxx*w*u1*-1,y-nyy*w*u1*-1))
        s.path(curve(A[::2])+curve(B[::-2],'L')+'Z',col)
def crown():
    clump(1010,-6,((-150,-20,58),(-84,6,64),(-10,18,72),(70,2,66),(-46,-40,60),(130,-30,60)),'#16937a'); clump(1250,-4,((-96,14,66),(-24,40,76),(60,30,78),(130,8,70),(20,-40,80)),'#27a981'); clump(1470,0,((-96,24,78),(-10,46,84),(84,30,84),(150,64,72),(150,-20,80),(30,-30,90)),'#16937a'); clump(1590,170,((0,-30,58),(30,20,62),(-34,24,44)),'#27a981')
limb(); tree(); crown()

# ================================================================== leaves: on the two branches that carry the house, one leaf stands for 1,000 sentences
N_GAL,N_POR=10,185                                               # 10,000 and 185,000 sentences
LF=[('#3fae5e','#7fd66a','#247a4c'),('#58bd55','#a5e36a','#2f8a48'),('#2f9c66','#6acb74','#1c6a50'),('#84c94a','#c9ee74','#4d9438'),(LIME,LIME2,LIME3)]
for i,(m_,l_,d_) in enumerate(LF):
    s.defs.append(f'<g id="whu2l{i}"><path d="M0 0C7 -15 29 -18 46 0C29 18 7 15 0 0Z" fill="{d_}"/><path d="M0 0C7 -13.500 28 -16 44 -.6C28 13 8 11.500 0 0Z" fill="{m_}"/><path d="M3 -1.500C10 -12 27 -14 42 -1.200Z" fill="{l_}"/><path d="M-5 0H36" stroke="{d_}" stroke-width="2.400" stroke-linecap="round"/></g>')
count={'gal':0,'por':0}
def leaf(x,y,ang,k,kind,who):
    count[who]+=1; s.raw(f'<use href="#whu2l{kind}" transform="translate({f1(x)} {f1(y)}) rotate({f1(ang)}) scale({k:.2f})"/>')
# ---------- the thin new branch
THIN=[(1207,621),(1160,652),(1112,702),(1062,748),(1004,766),(906,770),(826,775),(764,794),(724,834),(708,884)]
def thin():
    w=[17,15.5,14,13,12.5,12,11,9.5,7,3]; q=dense(THIN,6); n=len(q)-1; A,B=[],[]
    for i,(x,y) in enumerate(q):
        a,b=q[max(0,i-1)],q[min(n,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); f=i/n*(len(w)-1); j=min(len(w)-2,int(f)); z=w[j]+(w[j+1]-w[j])*(f-j); A.append((x+dy/L*z,y-dx/L*z)); B.append((x-dy/L*z,y+dx/L*z))
    M=lambda u: [(a[0]*(1-u)+b[0]*u,a[1]*(1-u)+b[1]*u) for a,b in zip(A,B)]
    fill=lambda u,v,col,**k_: s.path(curve(M(u)[::2])+curve(M(v)[::-2],'L')+'Z',col,**k_)
    s.ellipse(1199,627,11,25,BARK[6]); s.ellipse(1196,627,8,20,BARK[8]); s.path('M1218 600C1210 612 1210 640 1220 654M1234 590C1222 610 1222 646 1236 664',stroke=BARK[3],sw=4)
    s.raw('<g transform="translate(3 9)">'); fill(.02,1,DK,opacity=.28); s.raw('</g>')
    fill(0,1,LIME); fill(.62,1,LIME3) ; fill(.80,.30,LIME2) if B[0][1]<A[0][1] else fill(.10,.30,LIME2)
    for f_,sd,da,k in ((.045,1,50,.80),(.085,-1,52,.80),(.13,1,52,.80),(.17,-1,50,.80),(.21,1,54,.80),(.25,-1,54,.80),(.80,1,50,.80),(.86,-1,58,.80),(.93,1,46,.80),(1,0,0,.80)):
        i=min(n,int(f_*n)); x,y=q[i]; a,b=q[max(0,i-1)],q[min(n,i+1)]; dr=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])); z=interp([(0,15),(.6,11),(1,2)],f_)*.7
        leaf(x-sin(rad(dr))*z*sd,y+cos(rad(dr))*z*sd,dr+sd*da,k,4,'gal')
    s.path('M1194 599C1211 606 1215 642 1201 654C1218 656 1226 640 1224 622C1222 606 1210 597 1194 599Z',BARK[1]); s.path('M1194 599C1211 606 1215 642 1201 654',stroke=BARK[6],sw=4.5)
# ---------- 35 sprays on the thick branch carry the 185 leaves. The places were searched for by computer, so that at least
# 60 percent of every leaf can be seen: x, y, direction, length, bend, number of leaves, seed
SPRAYS=(
  (48.1,738.7,45.8,103.6,13.4,10,636482),(485.5,900.9,57.9,63.9,-18.7,5,311315),(108.3,748.9,42,102.9,-15.2,9,753098),
  (610.3,898.5,66.5,67.9,-17.4,5,462588),(505,894.5,104.9,41.9,8.9,3,20122),(563.4,831.3,112.9,70.3,-18.8,6,20859),
  (880.7,921.5,65.3,48.3,-31,4,173763),(371.4,843.6,75.1,103.5,7.2,9,980544),(321.1,820.8,76.1,133.6,12.7,12,932089),
  (288.1,862.5,85.4,85.4,21.7,7,108698),(44.4,776,86.4,142.7,0,12,646005),(1083.3,921.8,67.8,46,-17.1,4,761581),
  (590.7,919.6,111.3,35.2,-14.5,3,994441),(134.2,818.7,118.4,136.1,-27.9,10,378655),(679.1,925.8,51,51.8,-16,4,260364),
  (594.1,900.7,116,36,17.1,3,618670),(1010.9,918.1,46.5,38.6,-17.9,3,651533),(1044.6,924.7,58.9,42,-2.4,3,906785),
  (848.4,855.6,105.2,46.6,-2.4,4,777005),(197.7,831.2,72.6,119.6,-4.6,9,572494),(425.4,906.9,101.7,37.9,-0.2,3,217525),
  (749.9,922.9,76.4,36,-18.7,3,126955),(1000.5,919.6,92.5,36,-14.7,3,366630),(874.8,923.4,118.5,36,9.6,3,155351),(803.9,860,125.7,56.9,-6.2,5,480123),
  (668.7,913.1,82.8,36,-20.8,3,296754),(174.6,812.4,102.9,142.3,-0.5,11,321941),(929.4,921.3,50.6,36,-10.8,3,286597),
  (791.4,929.9,62.2,36,-17.3,3,295243),(769.1,920.3,50.2,40.3,-12.1,3,338793),(443.5,914.7,80.8,36,31.5,3,15321),
  (1165.7,919.7,82.8,39.9,-25,3,615781),(1163.3,906.8,103.9,37,24.2,3,795104),(242.7,780.5,85.1,96.5,-13,8,261102),
  (306.6,810.1,95.7,37.9,19.4,3,461299),
)
def spray(x,y,ang,length,bend,n,seed):
    Rs=random.Random(seed); a=rad(ang); m=12; pts=[(x,y)]
    for i in range(m): b=a+rad(bend)*i/m; pts.append((pts[-1][0]+cos(b)*length/m,pts[-1][1]+sin(b)*length/m))
    stem=pts[::3]; edge=(interp(BOT,x) if x<1000 else 938+(x-1000)*.09)-16
    if y>edge: stem=[(x-cos(a)*(y-edge)*.8,edge)]+stem                                # every twig grows out of the branch
    s.path(curve(stem),stroke=BARK[8],sw=6); s.path(curve(stem),stroke=BARK[4],sw=2.8)
    for i in range(n):
        f=1 if i==n-1 else (i+1.3)/n; j=min(m-1,int(f*m)); q=min(1,f*m-j); X=pts[j][0]+(pts[j+1][0]-pts[j][0])*q; Y=pts[j][1]+(pts[j+1][1]-pts[j][1])*q
        b=ang+bend*f+(Rs.uniform(-8,8) if i==n-1 else (1 if i%2 else -1)*Rs.uniform(42,64)); leaf(X,Y,b,Rs.uniform(.74,.82),(0,0,1,1,2,3)[(seed+i*5)%6],'por')
for q in SPRAYS: spray(*q)

# ================================================================== the half-built treehouse
FX0,FX1,FY,EY=318,1000,722,330                                   # front opening: left, right, floor, eaves
VPX,VPY,KB=659,450,.84
bk=lambda x,y: (VPX+(x-VPX)*KB,VPY+(y-VPY)*KB)                   # a point on the back wall
WD=['#ffd98f','#fbbf6a','#eb9c4c','#cf7a3a','#a65a30','#7a3f2b']
def back_wall():
    (x0,y0),(x1,y1)=bk(FX0,EY),bk(FX1,FY)
    n=13; w=(x1-x0)/n; gone=(9,11)
    s.rect(x0,y0-30,x1-x0,y1-y0+30,WD[4])
    for i in range(n):
        x=x0+i*w
        if i in gone: continue
        q=('#f4b765','#eeaa58','#f8c277')[i%3]; s.rect(x+1.5,y0-30,w-3,y1-y0+30,q); s.rect(x+w-9,y0-30,7.5,y1-y0+30,darken(q,.14)); s.line(x+w*.35,y0+40+i*17%90,x+w*.35,y0+120+i*23%120,darken(q,.12),3)
        for yy in (y0+22,y1-24): s.circle(x+w*.5,yy,3.2,WD[5])
    for i in gone: x=x0+i*w; s.rect(x+1.5,y0-30,w-3,y1-y0+30,lin(0,y0,0,y1,(0,'#6fb0f4'),(.45,'#b9d8f6'),(.62,'#ffd3a3'),(.72,'#6f97dc'),(1,'#4fa99a')))
    for yy in (y0+60,y1-96): s.rect(x0,yy,x1-x0,13,WD[3]); s.rect(x0,yy,x1-x0,4,WD[1])                                       # cross beams show where boards are missing

def rope(x,y0,y1,n=4,w=11):
    """a few turns of rope round a branch, seen from the front"""
    for i in range(n):
        X=x+i*(w+1.5); d=f'M{X} {y0}C{X-9} {y0+(y1-y0)*.35} {X-9} {y0+(y1-y0)*.7} {X+3} {y1}'; ln(d,'#8a5a34',w+3); ln(d,'#e9c793',w); 
        for q in range(int((y1-y0)/13)): yy=y0+8+q*13; s.path(f'M{X-11} {yy+4}L{X+1} {yy-3}',stroke='#b98a55',sw=3)
def house_back():
    s.path(P([(FX0,FY),(FX1,FY),bk(FX1,FY),bk(FX0,FY)]),lin(0,678,0,FY,(0,WD[3]),(1,WD[1])))
    back_wall()
    glow(560,430,300,250,'#fff1b0',.80)
    # floor boards run toward the back wall
    for i in range(15): x=FX0+i*(FX1-FX0)/14; X,Y=bk(x,FY); s.line(x,FY,X,Y,WD[4],2.6)
    x0,y0=bk(FX0,FY); s.path(P([bk(FX0,FY),bk(FX1,FY),(bk(FX1,FY)[0],y0+7),(bk(FX0,FY)[0],y0+7)]),WD[4],opacity=.5)
    # side walls: each has an opening for the messages
    for q in (0,1):
        X=(lambda x: x) if q==0 else (lambda x: 2*VPX-x); col=WD[2] if q==0 else WD[3]
        F=lambda f,y: (X(FX0+(bk(FX0,0)[0]-FX0)*f),VPY+(y-VPY)*(1-(1-KB)*f))
        s.path(P([F(0,EY),F(1,EY),F(1,FY),F(0,FY)]),col)
        for y in range(EY+40,FY,44): s.line(*F(0,y),*F(1,y),darken(col,.22),3)
        hole=[F(.12,448),F(1,448),F(1,600),F(.12,600)]; s.path(P(hole),'#8dbbf0' if q==0 else '#a9cdf6'); 
        inside(P(hole),(P([(X(300),610),(X(400),610),(X(400),540),(X(340),520),(X(300),545)]),'#5b87d6'))
        s.path(P([F(.0,440),F(1,440),F(1,450),F(.0,450)]),WD[0]); s.path(P([F(.0,598),F(1,598),F(1,612),F(.0,612)]),WD[0])
def house_front():
    # posts and the beam over the open front
    for x,l_,d_ in ((FX0-10,WD[1],WD[3]),(FX1-20,WD[1],WD[4])): s.rect(x,EY+6,30,FY-EY-6,d_); s.rect(x,EY+6,20,FY-EY-6,l_); s.rect(x+4,EY+30,5,FY-EY-60,WD[0],r=2.5)
    for x,q in ((FX0+20,1),(FX1-20,-1)): s.poly([(x,EY+96),(x,EY+66),(x+q*62,EY+22),(x+q*84,EY+22)],WD[3])                       # braces
    s.rect(FX0-34,EY+4,FX1-FX0+68,30,WD[3]); s.rect(FX0-34,EY+4,FX1-FX0+68,19,WD[1]); s.rect(FX0-26,EY+8,250,5,WD[0],r=2.5)
def platform():
    for x in (420,560,860,950): s.rect(x,FY+26,34,17,WD[5]); s.rect(x,FY+26,24,17,WD[4])
    s.rect(FX0-44,FY,FX1-FX0+88,30,WD[4]); s.rect(FX0-44,FY,FX1-FX0+88,22,WD[2]); s.rect(FX0-44,FY,FX1-FX0+88,6,WD[0])
    for i in range(1,8): x=FX0-44+i*96; s.line(x,FY+2,x,FY+21,WD[4],3)
    for i in range(8): x=FX0-44+i*96; s.circle(x+13,FY+13,3.4,WD[5]); s.circle(x+83,FY+13,3.4,WD[5])
RX0,RX1,RY0,RY1,TX0,TX1=236,1082,126,360,322,996                 # roof: eaves left/right, ridge y, eaves y, ridge left/right
def roof():
    side=lambda y,q: (RX0+(TX0-RX0)*(RY1-y)/(RY1-RY0)) if q==0 else (RX1+(TX1-RX1)*(RY1-y)/(RY1-RY0))
    # bare rafters and battens at the unfinished end
    for i in range(12):
        f=i/11; s.poly([(RX0+(RX1-RX0)*f-9,RY1-6),(RX0+(RX1-RX0)*f+9,RY1-6),(TX0+(TX1-TX0)*f+8,RY0),(TX0+(TX1-TX0)*f-8,RY0)],WD[4]); s.poly([(RX0+(RX1-RX0)*f-9,RY1-6),(RX0+(RX1-RX0)*f+2,RY1-6),(TX0+(TX1-TX0)*f+1,RY0),(TX0+(TX1-TX0)*f-8,RY0)],WD[2])
    rows=7; rh=(RY1-RY0)/rows
    for j in range(rows): y=RY0+j*rh+4; s.rect(side(y,0),y,side(y,1)-side(y,0),13,WD[4]); s.rect(side(y,0),y,side(y,1)-side(y,0),8,WD[1])
    done=[.36,.50,.60,.73,.86,.97,1.0]; w=54; cols=('#ff6a3d','#ff7f4f','#f25a30','#ff9361')
    Rr=random.Random(5)
    for j in range(rows-1,-1,-1):
        y=RY0+j*rh; a,b=side(y+rh,0),side(y+rh,1); lim=a+(b-a)*done[j]; n=int((b-a)/w)+3; xs_=[a+i*w+(w/2 if j%2 else 0) for i in range(-1,n)]; ends=[min(x+w,b+4) for x in xs_ if x+w<=lim+w*.4 and x>=a-w*.7]
        s.rect(a,y,max(ends)-a-2,rh+6,'#a93f22')
        for i in range(-1,n):
            x=a+i*w+(w/2 if j%2 else 0)
            if x+w>lim+w*.4 or x<a-w*.7: continue
            x=max(x,a-6); X1=min(x+w,b+6) if done[j]==1 else x+w
            if X1-x<16: continue
            q=Rr.choice(cols)
            d=f'M{f1(x+1)} {f1(y-3)}H{f1(X1-1)}V{f1(y+rh-4)}Q{f1(X1-1)} {f1(y+rh+13)} {f1((x+X1)/2)} {f1(y+rh+14)}Q{f1(x+1)} {f1(y+rh+13)} {f1(x+1)} {f1(y+rh-4)}Z'
            s.path(d,q); s.path(f'M{f1(x+3)} {f1(y+rh-3)}Q{f1(x+3)} {f1(y+rh+11)} {f1((x+X1)/2)} {f1(y+rh+12)}Q{f1(X1-3)} {f1(y+rh+11)} {f1(X1-3)} {f1(y+rh-3)}',stroke=darken(q,.30),sw=4.5); s.path(f'M{f1(x+9)} {f1(y+rh-6)}V{f1(y+9)}',stroke=lighten(q,.32),sw=4.5)
    # cut the slanted left edge clean with a board, and one on the right
    for q in (0,1):
        b0,b1=(RX0,TX0) if q==0 else (RX1,TX1); e=-1 if q==0 else 1
        s.poly([(b0+e*20,RY1+12),(b0-e*4,RY1+12),(b1-e*6,RY0-12),(b1+e*18,RY0-12)],WD[3]); s.poly([(b0+e*20,RY1+12),(b0+e*7,RY1+12),(b1+e*5,RY0-12),(b1+e*18,RY0-12)],WD[1])
    s.rect(TX0-16,RY0-16,TX1-TX0+32,18,WD[4]); s.rect(TX0-16,RY0-16,TX1-TX0+32,11,WD[1])

# ================================================================== messages: paper planes
def plane(x,y,k,rot,word,size=44):
    """x,y = tip of the nose; flies to the right"""
    with s.at(x,y,k,rot):
        s.poly([(0,0),(-312,-78),(-262,-104)],'#b9d2f7'); s.poly([(0,0),(-262,34),(-196,84),(-150,44)],'#7fa6e6'); s.poly([(0,0),(-262,34),(-214,52),(-150,44)],'#9dbdf0')
        s.poly([(0,0),(-312,-78),(-276,30)],'#ffffff'); s.poly([(0,0),(-276,30),(-281,14)],'#d5e4fb'); s.path('M-296 -64L-60 -10',stroke='#ffffff',sw=4)
        with s.at(-206,-17,1,3.5): s.label(0,0,word,size=size,color=INK,weight=800)
def trail(pts): d=curve(pts); s.path(d,stroke='#ffffff',sw=7,dash='16 15',cap='butt')

# ================================================================== lantern, plan on the wall, tools
def lantern(x,y):
    glow(x,y+58,190,170,'#fff4b8',.9)
    s.line(x,y-10,x,y+16,'#4a2b3a',5); s.path(f'M{x-20} {y+30}Q{x} {y+2} {x+20} {y+30}',stroke='#4a2b3a',sw=5)
    s.rect(x-25,y+28,50,12,'#33507f',r=4); s.rect(x-21,y+40,42,46,'#ffe48a',r=4); s.path(f'M{x} {y+48}C{x+12} {y+60} {x+11} {y+80} {x} {y+80}C{x-11} {y+80} {x-12} {y+62} {x} {y+48}Z','#ff9a3d'); s.path(f'M{x} {y+60}C{x+6} {y+67} {x+5} {y+78} {x} {y+78}C{x-5} {y+78} {x-6} {y+68} {x} {y+60}Z','#fff6cf')
    for q in (-21,0,21): s.line(x+q,y+40,x+q,y+86,'#33507f',4) if q else None
    s.rect(x-27,y+84,54,13,'#33507f',r=4); s.rect(x-23,y+86,26,4,'#7f9fd4',r=2)
def plan(x,y,r):
    """the building plan: a little house on two branches"""
    with s.at(x,y,1,r):
        s.rect(-56,-46,118,98,DK,r=5,opacity=.22); s.rect(-60,-52,118,98,'#2f6fe0',r=5); s.path('M-44 18Q0 6 46 22',stroke='#ffffff',sw=6); s.path('M46 -2Q24 10 -8 12',stroke=LIME,sw=4)
        s.path('M-26 8V-18H18V6M-34 -16L-4 -38L26 -16',stroke='#ffffff',sw=4.5); s.circle(0,-52,6,OR)
def bucket(x,y):
    s.ellipse(x+5,y+2,42,9,DK,opacity=.28)
    for a,b in ((-16,-14),(-6,8),(6,-8),(15,12),(0,0)): s.line(x+a,y-50,x+a+b*.5,y-84,'#7f93bd',5); s.line(x+a+b*.5-6,y-84,x+a+b*.5+6,y-85,'#cfd8f5',5)
    s.path(f'M{x-34} {y-54}H{x+34}L{x+26} {y}H{x-26}Z','#22a6a0'); s.path(f'M{x+8} {y-54}H{x+34}L{x+26} {y}H{x+10}Z','#147a80'); s.rect(x-37,y-60,74,12,'#5fd6c4',r=5); s.path(f'M{x-22} {y-42}L{x-18} {y-10}',stroke='#8ff0de',sw=5)
def planks(x,y):
    s.ellipse(x+70,y+3,86,9,DK,opacity=.26)
    for i,(dx,w,q) in enumerate(((0,150,WD[2]),(12,140,WD[1]),(-6,144,WD[2]))): yy=y-15-i*15; s.rect(x+dx,yy,w,14,darken(q,.20),r=2); s.rect(x+dx,yy,w,9,q,r=2); s.ellipse(x+dx+w-4,yy+7,5,6,WD[0])

# ================================================================== Chip nails the floor to the thin new branch
CX,CS=728,226; CY=FY-6-130*CS/200; CC=VI; BKX=548
def chip_hammer():
    k=CS/200; s.ellipse(CX+8,FY-4,150,10,DK,opacity=.28)
    nx,ny=880,FY-6
    s.chip(CX,CY,CS,pose='sit',mood='joy',color=CC,shoes=OR,hat='hardhat',shadow=False,arms=False,look=(5,6))
    # nail
    s.line(nx,ny,nx,ny-74,'#6f82ad',11); s.line(nx-2,ny,nx-2,ny-74,'#dfe7fb',5); s.rect(nx-17,ny-82,34,10,'#8fa2cb',r=4); s.rect(nx-17,ny-82,34,5,'#eef3ff',r=2.5)
    for a,b,c_,d in ((-30,-88,-46,-94),(-30,-72,-46,-68),(30,-88,46,-94),(30,-72,46,-68)): s.line(nx+a,ny+b,nx+c_,ny+d,'#fff6cf',5)
    # left hand picks the next nail out of the bucket
    lx,ly=BKX+30,FY-74; s.arm(CX-.46*CS,CY+.12*CS,CX-.70*CS,CY+.10*CS,lx,ly,CS,CC); s.glove(lx,ly,CS)
    # right arm swings the hammer
    hx,hy=CX+.86*CS,CY-.18*CS; s.arm(CX+.46*CS,CY+.10*CS,CX+.86*CS,CY+.30*CS,hx,hy,CS,CC)
    with s.at(hx,hy,1,-14):
        s.rect(-9,-118,20,150,'#7a3f2b',r=9); s.rect(-9,-118,11,150,'#c9713c',r=6)
        s.path('M-46 -146H30Q44 -146 50 -132L44 -112H-46Z','#7f93bd'); s.path('M-46 -146H30Q44 -146 50 -132H-46Z','#cfdcf7'); s.rect(-60,-151,20,44,'#9fb2d9',r=5); s.rect(-60,-151,9,44,'#eef3ff',r=4)
    s.glove(hx,hy,CS)
house_back(); lantern(470,372); plan(560,470,-4); planks(376,FY-16); bucket(BKX,FY-10)
IX,IY=436,520
trail([(186,598),(172,560),(110,566),(76,540),(118,508)])
plane(IX,IY,.98,3,'Axuda!'); house_front(); thin(); platform(); roof()
s.rect(FX0-10,EY+44,20,FY-EY-44,WD[1]); s.rect(FX0-6,EY+50,5,FY-EY-80,WD[0],r=2.5)
chip_hammer()
trail([(1012,498),(1036,484),(1046,452)]); plane(1338,330,.98,-27,'Help!')
rope(436,FY+14,FY+150,5); rope(600,FY+14,FY+158,5); rope(884,FY+14,FY+68,3,9)

# ================================================================== an owl at home
def hollow(x,y):
    s.ellipse(x+3,y+4,78,98,BARK[9]); s.ellipse(x-2,y,74,94,BARK[4]); s.ellipse(x-4,y-3,70,88,BARK[2]); s.ellipse(x+2,y+2,60,78,'#1d1030')
    cp=s.clip(f'<path d="M{x-58} {y+2}A60 78 0 0 0 {x+62} {y+2}V{y-120}H{x-58}Z"/>'); s.raw(f'<g clip-path="{cp}">')
    B0,B1,B2='#8a6cf0','#6a4bd6','#c9b8ff'
    s.path(f'M{x-46} {y+90}C{x-56} {y+10} {x-44} {y-40} {x+2} {y-42}C{x+48} {y-40} {x+60} {y+10} {x+50} {y+90}Z',B0); s.path(f'M{x+18} {y-40}C{x+54} {y-30} {x+60} {y+10} {x+50} {y+90}H{x+16}C{x+34} {y+40} {x+36} {y} {x+18} {y-40}Z',B1)
    s.poly([(x-40,y-18),(x-46,y-58),(x-12,y-38)],B0); s.poly([(x+44,y-18),(x+50,y-58),(x+16,y-38)],B1)
    s.ellipse(x+2,y+58,30,36,B2)
    for j in range(3): ln(''.join(f'M{x-16+i*14} {y+42+j*15}q7 8 14 0' for i in range(3)),'#9a80f0',4)
    for q in (-1,1): s.circle(x+2+q*20,y-6,22,'#fff6e2'); s.circle(x+2+q*20-6,y-4,11.5,NIGHT); s.circle(x+2+q*20-10,y-9,4,'#ffffff')
    s.path(f'M{x-6} {y+6}H{x+10}L{x+1} {y+24}Z',YE); s.raw('</g>')
    s.path(f'M{x-58} {y+30}A60 78 0 0 0 {x+58} {y+40}',stroke=BARK[1],sw=9)
hollow(1470,694)
def board57(x,y,r):
    with s.at(x,y,1,r):
        s.rect(-138+8,-90+13,276,180,DK,r=15,opacity=.34); s.rect(-138,-90,276,180,WD[4],r=15); s.rect(-138,-90,276,169,WD[1],r=15); s.rect(-126,-78,252,145,WD[0],r=9)
        for yy in (-30,18): s.line(-122,yy,122,yy,WD[1],3.5)
        for a,b in ((-111,-63),(111,-63),(-111,52),(111,52)): s.circle(a,b,7,'#5f73a6'); s.circle(a-1.5,b-2,3,'#dfe7fb')
        s.label(0,-34,'57',size=92,color=INK,weight=900); s.label(0,30,'languages',size=44,color=INK,weight=800)
board57(1450,474,-3)

# ================================================================== wind, and the words
for d in ('M400 74H604C650 74 652 26 616 24C592 23 590 50 612 52','M470 44H546C574 44 576 14 554 13C540 12 538 27 550 29','M30 338H-10'): ln(d,'#ffffff',6,opacity=.9) if 'C' in d else None
s.tag(1114,548,'Galician',fill=LIME,size=42,color=INK); s.tag(1011,867,'Portuguese',fill='#ffffff',size=42,color=INK)
def key(x,y,w):
    s.rect(x-w/2+4,y-29+7,w,58,DK,r=29,opacity=.3); s.rect(x-w/2,y-29,w,58,'#ffffff',r=29); s.raw(f'<use href="#whu2l1" transform="translate({f1(x-w/2+24)} {y+4}) rotate(-14) scale(1.12)"/>'); s.label(x-w/2+88,y,'= 1,000 sentences',size=33,color=INK,anchor='start')
key(1398,942,372)
print(count)
s.save('/home/user/sky-book/art/wisconsin-hu-2.svg')
