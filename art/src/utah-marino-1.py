import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A TV quiz about one photo. The camera robot only looks (huge magnifying glass, giant cow eye) and says beef.
# Chip has the same photo and the same question, but also a giant book: the page about cows shows milk.
s=Scene('utah-marino-1','canyon',title='A photo quiz where looking is not enough',
  desc='On the stage of a TV quiz show hangs a giant photo of a cow in a green field under the question Which liquid does it make? On the left an orange robot with big camera eyes holds a huge magnifying glass to the photo and says beef: a red cross lights up. On the right Chip stands beside a giant open book, points at a bottle of milk on the page about cows and says milk: a green check lights up.')
c=s.c; INK=c.ink; R=random.Random(11); cos,sin,rad=math.cos,math.sin,math.radians
CREAM,YEL,CYAN,GRN='#fff3e6',c.b,c.a,c.d
CORAL,GOLD,ORA='#e8566b','#ffc36b','#ff8a3d'
NAVY='#241563'

# ------------------------------------------------------------------ helpers
def sm(pts,closed=True,k=1/6):
    """smooth curve through points"""
    n=len(pts); g=(lambda i:pts[i%n]) if closed else (lambda i:pts[max(0,min(n-1,i))]); d=f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if closed else n-1):
        a,b,e,f=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(e[0]-a[0])*k)} {f1(b[1]+(e[1]-a[1])*k)} {f1(e[0]-(f[0]-b[0])*k)} {f1(e[1]-(f[1]-b[1])*k)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if closed else '')
@contextlib.contextmanager
def inside(d):
    """draw clipped to a path (or to any SVG shape)"""
    cp=s.clip(d if d[0]=='<' else f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def fade(col,o0,o1,angle=90):
    i=s._id('f'); a=rad(angle); dx,dy=cos(a)/2,sin(a)/2
    s.defs.append(f'<linearGradient id="{i}" x1="{.5-dx:.3f}" y1="{.5-dy:.3f}" x2="{.5+dx:.3f}" y2="{.5+dy:.3f}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def glow(col,o):
    i=s._id('g'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o*.5:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def capture(fn):
    """collect what fn draws as a string instead of drawing it"""
    n=len(s.out); fn(); seg=''.join(s.out[n:]); del s.out[n:]; return seg

# ================================================================== the photo: a cow in a field (origin = between the eyes)
W0,W1,W2='#ffffff','#e4daf7','#c9bbea'          # white hair, its shade, its deep shade
B0,B1,B2='#3a2262','#2a1650','#6a4fa6'          # dark patches, shade, sheen
PK,PKD,PKL='#ffb0ba','#f0859c','#ffd8dc'
def cow_eye(x,side):
    """a calm, half closed eye that looks toward the magnifying glass; drawn with detail, because the lens enlarges it"""
    lidc,lidd=(B2,B1) if side<0 else ('#d8cbf2','#a996d8')
    s.ellipse(x,1,33,36,lidd); s.ellipse(x,2,29,32,'#fffdf8')
    cp=s.clip(f'<ellipse cx="{x}" cy="2" rx="29" ry="32"/>'); s.raw(f'<g clip-path="{cp}">')
    ix,iy=x-5,7; s.circle(ix,iy,23,'#5a2413'); s.circle(ix,iy,20.5,'#a04a1e'); s.circle(ix+2,iy+3,15.5,'#c96f2e')
    s.path(''.join(f'M{f1(ix+12*cos(rad(a)))} {f1(iy+12*sin(rad(a)))}L{f1(ix+19*cos(rad(a)))} {f1(iy+19*sin(rad(a)))}' for a in range(0,360,20)),stroke='#b25a24',sw=2)
    s.circle(ix,iy,13.5,NIGHT); s.circle(ix-8,iy-9,6.5,'#ffffff'); s.circle(ix+8,iy+8,3,'#ffffff')
    s.path(f'M{x-40} -40H{x+40}V{-9 if side<0 else -7}Q{x} -20 {x-40} {-7 if side<0 else -9}Z',lidc); s.path(f'M{x-32} {-7 if side<0 else -8}Q{x} -19 {x+32} {-8 if side<0 else -7}',stroke=lidd,sw=5)
    s.path(f'M{x-20} 27Q{x} 37 {x+20} 27',stroke=PKD,sw=4); s.raw('</g>')
    for a,b,e,f in ((-29,-10,-43,-19),(-24,-17,-37,-30),(-15,-23,-24,-39)) if side<0 else ((29,-10,43,-19),(24,-17,37,-30),(15,-23,24,-39)): s.path(f'M{x+a} {b}Q{f1(x+(a+e)/2+2*side)} {f1((b+f)/2+4)} {x+e} {f}',stroke=NIGHT,sw=5.5)
def cow():
    # body: neck, chest and back
    body='M-90 60C-160 130 -196 210 -196 420H640V-26C560 -48 480 -54 400 -42C310 -30 210 0 100 0Z'; s.path(body,W1)
    with inside(body):
        s.path('M-90 60C-160 130 -196 210 -196 420H-110C-130 300 -110 200 -70 110Z',W0); s.path('M90 -30C200 -30 300 -50 400 -56C480 -64 560 -60 640 -40V24C520 -10 340 -10 150 60Z',W0)
        s.path('M262 -60C246 -10 262 34 308 38C348 42 356 78 404 74C458 68 482 10 466 -70Z',B0); s.path('M320 38C348 42 356 78 404 74C458 68 482 10 466 -70H436C452 0 420 46 362 40Z',B1)
        s.path('M166 140C146 200 186 256 246 246C296 236 316 180 282 144C246 112 182 104 166 140Z',B0); s.path('M520 100C500 160 540 210 640 200V90C590 60 540 66 520 100Z',B0)
        s.path('M-196 262C-150 248 -124 280 -134 336C-142 384 -170 404 -200 404Z',B0)
        s.path('M-96 150C-90 250 -40 290 10 292S130 262 150 150C160 220 150 300 150 420H-60C-90 320 -100 230 -96 150Z',W2)
    # ears
    with s.at(-100,-72,1,-8):
        e='M10 -14C-24 -52 -92 -66 -146 -34C-142 14 -72 44 6 26Z'; s.path(e,B0)
        with inside(e): s.path('M-150 -20C-120 24 -50 36 20 14V50H-150Z',B1); s.path('M-112 -46C-82 -56 -50 -50 -28 -38',stroke=B2,sw=7)
        s.path('M-12 0C-40 -26 -84 -34 -120 -22C-108 6 -58 20 -14 14Z',PKD); s.path('M-18 4C-44 -12 -80 -18 -110 -13C-92 8 -54 16 -18 13Z',PK)
    with s.at(100,-72,1,8,True):
        e='M10 -14C-24 -52 -92 -66 -146 -34C-142 14 -72 44 6 26Z'; s.path(e,W0)
        with inside(e): s.path('M-150 -24C-120 22 -50 34 20 12V50H-150Z',W2); s.path('M-150 -60H-108C-96 -40 -104 0 -120 20H-150Z',B0)
        s.path('M-12 0C-40 -26 -84 -34 -120 -22C-108 6 -58 20 -14 14Z',PKD); s.path('M-18 4C-44 -12 -80 -18 -110 -13C-92 8 -54 16 -18 13Z',PK)
    with s.at(184,-74,1,12): s.rect(-19+3,-6+5,42,48,NIGHT,r=8,opacity=.25); s.rect(-21,-6,42,48,YEL,r=8); s.rect(8,-6,13,48,'#e8b81e',r=6); s.circle(-3,6,5.5,'#b98312')
    # horns
    for sx in (-1,1):
        with s.at(0,0,1,0,sx>0): s.path('M-80 -104C-102 -118 -114 -144 -104 -172C-92 -154 -70 -140 -46 -130Z','#ffe7b5'); s.path('M-104 -172C-92 -154 -70 -140 -46 -130L-58 -122C-84 -132 -100 -150 -104 -172Z','#e2b06c'); s.path('M-104 -172C-109 -158 -109 -148 -107 -140C-100 -146 -96 -152 -95 -160Z','#8c5a4a')
    # head
    H='M0 -140C48 -142 92 -130 110 -98C126 -66 124 -24 117 18C110 52 106 84 114 124H-114C-106 84 -110 52 -117 18C-124 -24 -126 -66 -110 -98C-92 -130 -48 -142 0 -140Z'
    s.path(H,W0)
    with inside(H):
        s.path('M96 -130C104 -60 92 40 62 130H140V-130Z',W1); s.path('M112 -120C122 -60 112 40 92 130H140V-130Z',W2)
        P='M-8 -146C6 -112 -2 -84 -10 -58C-18 -28 -8 14 -28 40C-48 66 -86 76 -130 70V-146Z'; s.path(P,B0)
        with inside(P): s.path('M-8 -146C6 -112 -2 -84 -10 -58C-18 -28 -8 14 -28 40C-48 66 -86 76 -130 70V48C-90 56 -58 46 -44 24C-28 -6 -40 -34 -30 -66C-22 -92 -18 -116 -30 -146Z',B1); s.path('M-104 -84C-98 -104 -84 -116 -66 -122',stroke=B2,sw=9)
        s.path('M130 44C104 40 86 58 88 82C90 104 112 112 130 108Z',B0)
    cow_eye(-63,-1); cow_eye(63,1)
    s.path('M84 -44q-20 -14 -42 -4',stroke=W2,sw=7)
    # muzzle
    M='M-128 144C-140 98 -86 82 0 82S140 98 128 144C140 200 92 242 0 242S-140 200 -128 144Z'
    s.path(M,PK)
    with inside(M):
        s.path('M140 100V250H-100C-40 262 70 236 104 180C120 152 122 120 108 90Z',PKD); s.path('M-110 134C-108 114 -84 102 -52 99',stroke=PKL,sw=11)
        s.path('M-150 150Q-70 218 0 214T150 140V270H-150Z',mix(PKD,'#d85f82',.3))
        for x,y,r in ((-16,112,4),(12,106,3.5),(34,116,4),(-34,122,3),(4,126,3.5)): s.circle(x,y,r,PKD)
    for sx in (-1,1):
        with s.at(sx*56,136,1,sx*24): s.ellipse(0,0,23,15,'#c2507a'); s.ellipse(2*-sx,3,17,10,'#5c1f4c')
    s.path('M-94 186Q-50 216 0 214T96 180',stroke='#8a2f5c',sw=8); s.path('M-104 178q4 10 14 12',stroke='#8a2f5c',sw=7)
    # a daisy to chew on
    s.path('M-86 192C-112 214 -142 210 -166 184',stroke='#2f8a3a',sw=8); s.path('M-120 208C-132 230 -154 232 -168 224C-156 208 -138 202 -120 208Z','#8ee87a')
    for a in range(0,360,40):
        with s.at(-174,172,1,a): s.ellipse(0,-18,8.5,13,'#ffffff' if not 80<a<220 else '#e6dbf8')
    s.circle(-174,172,12,YEL); s.circle(-177,168,4,'#fff6b8')
    # fringe
    F='M-54 -132C-60 -160 -26 -176 -4 -160C16 -178 58 -166 56 -134C52 -112 46 -96 34 -76C28 -92 22 -102 14 -108C12 -88 2 -68 -10 -52C-14 -78 -20 -94 -30 -104C-34 -92 -42 -82 -54 -74C-50 -94 -56 -112 -54 -132Z'
    s.path(F,'#ffb552')
    with inside(F): s.path('M56 -170V-60H20C40 -96 44 -130 30 -170Z','#e5872e'); s.path('M-14 -48C-20 -84 -26 -104 -34 -116L-18 -122C-6 -100 -6 -76 -6 -50Z','#e5872e'); s.path('M-40 -128C-38 -146 -24 -154 -10 -150M10 -146C22 -154 34 -152 42 -142',stroke='#ffdf9a',sw=6)
CK,CX0,CY0=1.13,62,-20                          # cow scale and place inside the photo
def grass(x,y,k,q): s.path(f'M{f1(x-15*k)} {f1(y)}Q{f1(x-13*k)} {f1(y-16*k)} {f1(x-20*k)} {f1(y-27*k)}Q{f1(x-7*k)} {f1(y-17*k)} {f1(x-4*k)} {f1(y-4*k)}Q{f1(x-3*k)} {f1(y-26*k)} {f1(x+3*k)} {f1(y-38*k)}Q{f1(x+6*k)} {f1(y-19*k)} {f1(x+6*k)} {f1(y-4*k)}Q{f1(x+10*k)} {f1(y-16*k)} {f1(x+20*k)} {f1(y-24*k)}Q{f1(x+14*k)} {f1(y-10*k)} {f1(x+15*k)} {f1(y)}Z',q)
def daisy(x,y,k,q='#ffffff'):
    for a in range(0,360,60): s.circle(x+9*k*cos(rad(a)),y+9*k*sin(rad(a)),6.2*k,q)
    s.circle(x,y,5.4*k,YEL)
def field():
    s.rect(-440,-250,880,320,s.grad('#2fb2ee','#7fd6f6','#d8f6f0')); s.circle(-356,-160,38,'#fff3a8'); s.circle(-356,-160,58,'#fff3a8',opacity=.35)
    for x,y,w in ((-210,-104,190),(330,-120,210)):
        u=w/10; s.path(f'M{f1(x-5*u)} {y}a{f1(1.6*u)} {f1(1.6*u)} 0 0 1 {f1(.6*u)} {f1(-2.6*u)}a{f1(2.3*u)} {f1(2.3*u)} 0 0 1 {f1(3.6*u)} {f1(-1.4*u)}a{f1(2.4*u)} {f1(2.4*u)} 0 0 1 {f1(4*u)} {f1(1.2*u)}a{f1(1.5*u)} {f1(1.5*u)} 0 0 1 {f1(1.8*u)} {f1(2.8*u)}Z','#ffffff'); s.path(f'M{f1(x-4.9*u)} {y}Q{f1(x-5.4*u)} {f1(y-.5*u)} {f1(x-5.3*u)} {f1(y-1.1*u)}Q{f1(x-3.4*u)} {f1(y-.2*u)} {f1(x-1.6*u)} {f1(y-1.2*u)}Q{f1(x+.8*u)} {f1(y-.1*u)} {f1(x+2.6*u)} {f1(y-1.3*u)}Q{f1(x+4.2*u)} {f1(y-.4*u)} {f1(x+5.5*u)} {f1(y-1.6*u)}Q{f1(x+5.6*u)} {f1(y-.2*u)} {f1(x+5*u)} {y}Z','#c9ebf8')
    s.path('M-440 0Q-300 -64 -150 -8T160 -30T440 -10V120H-440Z','#a5e383'); s.path('M-440 44Q-260 -8 -80 40T300 20T440 40V340H-440Z','#66c95b'); s.path('M-440 120Q-240 70 -20 120T440 100V340H-440Z','#3fae55')
    # red barn on the hill, white fence
    with s.at(-330,18,.92): s.poly([(-50,40),(-50,-24),(0,-62),(50,-24),(50,40)],'#e4434f'); s.poly([(50,-24),(50,40),(82,30),(82,-26)],'#a92a45'); s.poly([(0,-62),(50,-24),(82,-26),(34,-62)],'#7a2450'); s.poly([(-58,-20),(0,-66),(58,-20),(50,-14),(0,-54),(-50,-14)],'#ffffff'); s.rect(-20,-2,40,42,'#ffffff'); s.rect(-15,3,30,37,'#b52d47'); s.path('M-15 3L15 40M15 3L-15 40',stroke='#ffffff',sw=4)
    for y in (78,104): s.rect(-440,y,880,10,'#ffffff'); s.rect(-440,y+7,880,4,'#bfd9e8')
    for x in range(-420,440,86): s.path(f'M{x-9} 132V68L{x} 58L{x+9} 68V132Z','#ffffff'); s.path(f'M{x+3} 61L{x+9} 68V132H{x+3}Z','#c9dcee')
    for x,y,k,q in ((-392,190,1,'#7ddc6b'),(-300,232,1.2,'#8ee87a'),(-210,176,.9,'#7ddc6b'),(-350,300,1.4,'#7ddc6b'),(-180,298,1.4,'#8ee87a'),(-60,310,1.2,'#7ddc6b'),(-262,150,.8,'#66c95b')): grass(x,y,k,q)
    for x,y,k,q in ((-372,232,1.15,'#ffffff'),(-250,204,1,'#ffffff'),(-330,164,.85,'#ffd0e2'),(-228,276,1.25,'#ffffff'),(-300,284,1.1,'#ffd0e2'),(-404,284,1.1,'#ffffff'),(-150,236,1,'#ffd0e2')): daisy(x,y,k,q)
def photo():
    field()
    with s.at(CX0,CY0,CK): cow()
PID='um1photo'; s.defs.append(f'<g id="{PID}">'+capture(photo)+'</g>')

# ================================================================== the studio
HOR=748                                         # where the floor meets the backdrop
FX,FY,FR=735,392,-1.5                           # the photo frame
def G(x,y): return FX+x*cos(rad(FR))-y*sin(rad(FR)),FY+x*sin(rad(FR))+y*cos(rad(FR))
left='M-4 -4H770L700 760H-4Z'; right='M766 -4H1604V760H696Z'
s.path(left,s.grad('#25176c','#3f2b9c','#5a3fb6')); s.path(right,s.grad('#b92a5c','#e4536a','#ff8f5e'))
def rays(d,col,op,n=30,off=0):
    with inside(d):
        q=''
        for k in range(n): a,b=2*math.pi*(k+off)/n,2*math.pi*(k+.5+off)/n; q+=f'M735 392L{f1(735+1300*cos(a))} {f1(392+1300*sin(a))}L{f1(735+1300*cos(b))} {f1(392+1300*sin(b))}Z'
        s.path(q,col,opacity=op)
rays(left,'#6a4fd0',.42); rays(right,'#ff9c80',.42)
for k in range(-4,5):                           # chains of bulbs that run outward behind the players
    for sx in (-1,1):
        a=rad(k*12)
        for j in range(12):
            r=470+j*42+(21 if k%2 else 0); x,y=735+sx*r*cos(a),392+r*sin(a)*.98
            if 8<x<1592 and 8<y<HOR-16 and not (x>1190 and y<205): q=4.2+j*.42; s.circle(x,y,q*1.9,'#ffe9a0',opacity=.16); s.circle(x,y,q,'#ffe27a' if (j+k)%3 else '#ffffff')
s.rect(-2,HOR,1604,260,s.grad('#33218a','#5b2f98','#a53672','#c9455f',angle=0)); s.rect(-2,HOR-5,1604,10,'#ffcf6b'); s.rect(-2,HOR+4,1604,5,'#7a2450')
s.path('M330 757H1140L1090 900H380Z',fade('#ffcf6b',.62,0))
for rx,ry,q,w in ((520,150,'#ffc36b',7),(390,104,'#ff9c80',5)): s.raw(f'<ellipse cx="700" cy="858" rx="{rx}" ry="{ry}" fill="none" stroke="{q}" stroke-width="{w}" opacity=".55"/>')
for a in range(0,360,9): x,y=700+520*cos(rad(a)),858+150*sin(rad(a)); s.circle(x,y,6,'#fff0b0')

s.poly([(-10,-10),(120,-10),(560,HOR),(60,HOR)],fade('#ffffff',.20,0))
s.poly([(1522,70),(1572,92),(1590,HOR),(1240,HOR)],fade('#fff3b8',.42,0)); s.poly([(1236,88),(1290,72),(1500,HOR),(1160,HOR)],fade('#fff3b8',.36,0))
s.rect(-4,-8,1608,14,'#160a3c'); s.rect(-4,26,1608,10,'#160a3c'); s.path('M-10 4'+''.join(f'L{f1(-10+(k+1)*33)} {30 if k%2==0 else 4}' for k in range(50)),stroke='#160a3c',sw=7); s.rect(-4,2,1608,4,'#6a54c8'); s.rect(-4,26,1608,3.5,'#6a54c8')
def spot(x,y,ang,q):
    s.line(x,28,x,y-6,'#160a3c',11); s.path(f'M{x-29} {y+14}V{y-2}a10 10 0 0 1 10 -10h38a10 10 0 0 1 10 10v16',stroke='#160a3c',sw=8)
    with s.at(x,y+16,1,ang): s.rect(-23,-30,46,54,'#241563',r=13); s.rect(-23,-30,19,54,'#5b45c0',r=9); s.poly([(-25,20),(25,20),(36,46),(-36,46)],'#241563'); s.poly([(-25,20),(-8,20),(-12,46),(-36,46)],'#5b45c0'); s.ellipse(0,46,36,10,q); s.ellipse(0,46,25,6,'#ffffff')
spot(1262,56,-14,'#ffe98a'); spot(1546,56,16,'#ffe98a')
def paper(x,y,w,h,q,a):
    with s.at(x,y,1,a): s.path(f'M{f1(-w/2)} {f1(-h/2)}Q0 {f1(-h*.95)} {f1(w/2)} {f1(-h/2)}V{f1(h/2)}Q0 {f1(h*.05)} {f1(-w/2)} {f1(h/2)}Z',q); s.path(f'M{f1(w*.12)} {f1(-h*.70)}Q{f1(w*.3)} {f1(-h*.66)} {f1(w/2)} {f1(-h/2)}V{f1(h/2)}Q{f1(w*.3)} {f1(h*.34)} {f1(w*.12)} {f1(h*.3)}Z',darken(q,.16))
for i,(x,y,a,k) in enumerate(((1216,150,20,1.3),(1252,250,-30,1.1),(1232,338,36,1),(1334,150,-22,1.2),(1398,92,24,1.35),(1462,158,-34,1.05),(1356,58,44,1),(1588,196,-24,1.2),(1588,306,30,1.1),(1476,64,-14,1.1),(1300,352,14,1.05),(1592,430,-20,1),(1412,166,12,.9))): paper(x,y,25*k,17*k,[YEL,CYAN,GRN,'#ffffff','#7a5cf0'][i%5],a)
# ------------------------------------------------------------------ frame, question, photo
with s.at(FX,FY,1,FR):
    s.rect(-450+16,-358+22,900,716,'#160a3c',r=34,opacity=.42)
    s.rect(-450,-358,900,716,'#a8590c',r=34); s.rect(-450,-358,900,706,'#ffc22e',r=34)
    s.path('M450 -324V314a34 34 0 0 1 -34 34H-416a34 34 0 0 1 -28 -14L-420 318H410V-332L436 -352A34 34 0 0 1 450 -324Z','#e8961a'); s.path('M-438 -180V-316a30 30 0 0 1 30 -30H-120',stroke='#fff0a8',sw=6)
    s.rect(-422,-330,844,660,'#7a2450',r=12)
    s.rect(-416,-324,832,100,'#2a1148',r=10); s.path('M-404 -262V-304a10 10 0 0 1 10 -10H-250',stroke='#5e3a86',sw=5)
    s.label(0,-274,'Which liquid does it make?',size=66,color=YEL,weight=800)
    s.rect(-416,-214,832,538,'#ffffff',r=6); cp=s.clip('<rect x="-404" y="-202" width="808" height="514" rx="3"/>')
    s.raw(f'<g clip-path="{cp}"><use href="#{PID}"/>'); s.poly([(-404,40),(-404,-202),(-250,-202)],'#ffffff',opacity=.14); s.poly([(-404,110),(-404,66),(-224,-202),(-196,-202)],'#ffffff',opacity=.14); s.raw('</g>')
    for i in range(40):                         # marquee bulbs round the frame
        d=(i+.5)*(2*(872+688))/40
        x,y=(-436+d,-344) if d<872 else (436,-344+d-872) if d<872+688 else (436-(d-1560),344-10) if d<872*2+688 else (-436,344-(d-2432))
        s.circle(x,y,12,'#fff3b8',opacity=.4); s.circle(x,y,7.5,'#fffbe0' if i%2 else '#ff7a5c')

# ------------------------------------------------------------------ podiums
def cross(x,y,r):
    s.circle(x+3,y+5,r+7,'#160a3c',opacity=.4); s.circle(x,y,r+7,'#ffffff'); s.circle(x,y,r,'#e3203f'); u=r*.42; s.path(f'M{f1(x-u)} {f1(y-u)}L{f1(x+u)} {f1(y+u)}M{f1(x+u)} {f1(y-u)}L{f1(x-u)} {f1(y+u)}',stroke='#ffffff',sw=r*.3)
def check(x,y,r):
    s.circle(x,y,r*1.9,glow('#c8ffb0',.75)); s.circle(x+3,y+5,r+7,'#160a3c',opacity=.4); s.circle(x,y,r+7,'#ffffff'); s.circle(x,y,r,'#17a35a'); s.path(f'M{f1(x-r*.48)} {f1(y+r*.04)}L{f1(x-r*.12)} {f1(y+r*.4)}L{f1(x+r*.52)} {f1(y-r*.36)}',stroke='#ffffff',sw=r*.3)
def plate(x,y,w,h,text,size):
    s.rect(x-w/2+5,y-h/2+9,w,h,'#160a3c',r=18,opacity=.35); s.rect(x-w/2,y-h/2,w,h,'#e6b98a',r=18); s.rect(x-w/2,y-h/2,w,h-7,CREAM,r=18); s.label(x,y-3,text,size=size,color=INK,weight=800)
# left: coral
s.poly([(428,1004),(446,806),(486,776),(474,1004)],'#8a2148'); s.poly([(-6,806),(446,806),(486,776),(-6,776)],'#ffab9a'); s.poly([(-6,806),(446,806),(428,1004),(-6,1004)],s.grad('#f0586a','#c93458')); s.poly([(-6,802),(447,802),(445,820),(-6,820)],YEL); s.poly([(-6,814),(446,814),(445,821),(-6,821)],'#e0a21a'); s.poly([(447,802),(486,772),(485,788),(445,820)],'#c98412')
for x in range(18,440,42): s.circle(x,811,5.5,'#b8690f')
# right: violet
s.poly([(934,776),(972,806),(990,1004),(944,1004)],'#8a74e8'); s.poly([(934,776),(1604,776),(1604,806),(972,806)],'#b9a8ff'); s.poly([(972,806),(1604,806),(1604,1004),(990,1004)],s.grad('#5a42c8','#3a2794')); s.poly([(971,802),(1604,802),(1604,820),(973,820)],YEL); s.poly([(972,814),(1604,814),(1604,821),(973,821)],'#e0a21a'); s.poly([(934,772),(971,802),(973,820),(935,788)],'#fff0a8')
for x in range(996,1600,42): s.circle(x,811,12,'#fff6c0',opacity=.35); s.circle(x,811,6,'#fffbe0')
plate(262,908,292,92,'Only looks',54); cross(66,906,36)
plate(1330,908,308,92,'Looks it up',54); check(1118,906,36)

# ------------------------------------------------------------------ the camera robot
O0,O1,O2,O3='#ff8a3d','#dd5f2a','#a83a22','#ffc189'
VI0,VI1,VI2='#4b36b4','#2c1c74','#8a74f0'
H0,H1,H2='#ffe14d','#dc9c1c','#fff6b8'          # gloves
BX,BY=206,792
LX,LY=G(-44,-12); LR=126
hd=rad(141); ux,uy=cos(hd),sin(hd)              # handle of the magnifying glass
def hose(pts,w=40,flip=False):
    d=f'M{f1(pts[0][0])} {f1(pts[0][1])}C'+' '.join(f'{f1(x)} {f1(y)}' for x,y in pts[1:])
    s.path(d,stroke=O2,sw=w+7); s.path(d,stroke=O3,sw=w); s.path(d,stroke='#ef8a4a',sw=w,cap='butt',dash='7 12')
def grip(x,y,ang,k=1,n=3,below=1):
    """a robot glove closed round a rod that runs along ang; below=1: the palm is under the rod"""
    with s.at(x,y,k,ang):
        w=23; X0=-n*w/2; s.ellipse(0,24*below,46,29,H1); s.ellipse(-3,20*below,42,26,H0)
        for i in range(n): s.rect(X0+i*w-1.5,-29,w+3,60,H1,r=12)
        for i in range(n): s.rect(X0+i*w+1,-27,w-2,54,H0,r=10.5); s.rect(X0+i*w+5,-20,5,13,H2,r=2.5)
s.ellipse(BX+6,BY,150,10,'#7a1c40',opacity=.45)
with s.at(BX,BY):
    for x0,x1 in ((-44,-54),(44,56)):
        s.line(x0,-110,x1,-30,O2,41); s.line(x0,-110,x1,-30,O3,34); s.path(f'M{x0} -110L{x1} -30',stroke='#ef8a4a',sw=34,cap='butt',dash='7 12')
        s.path(f'M{x1-46} 0C{x1-50} -44 {x1-22} -52 {x1+2} -50C{x1+34} -48 {x1+56} -34 {x1+56} 0Z',VI0); s.path(f'M{x1+10} -50C{x1+38} -46 {x1+56} -32 {x1+56} 0H{x1+14}C{x1+28} -14 {x1+26} -36 {x1+10} -50Z',VI1); s.rect(x1-50,-11,110,13,H0,r=6); s.path(f'M{x1-32} -28q4 -12 18 -14',stroke=VI2,sw=6)
    T='M-96 -322H96a34 34 0 0 1 34 36L116 -118a38 38 0 0 1 -38 34H-78a38 38 0 0 1 -38 -34L-130 -286a34 34 0 0 1 34 -36Z'
    s.path(T,O0)
    with inside(T): s.path('M52 -330H140V-70H-60C30 -84 84 -180 52 -330Z',O1); s.path('M-112 -210L-116 -280a18 18 0 0 1 18 -22H-60',stroke=O3,sw=9); s.rect(-140,-118,290,14,O2,opacity=.55)
    s.rect(-46,-372,92,60,'#8f83c4',r=10); s.rect(-46,-358,92,9,'#d9d3ee'); s.rect(-46,-338,92,9,'#d9d3ee')
    # badge: an eye, this robot's only tool
    s.circle(4,-204,59,O2); s.circle(0,-208,58,H0); s.circle(0,-208,47,'#fff8e4'); e='M-37 -208Q0 -250 37 -208Q0 -166 -37 -208Z'; s.path(e,'#ffffff',INK,6)
    with inside(e): s.circle(3,-208,19,CYAN); s.circle(3,-208,10,NIGHT); s.circle(-2,-213,4,'#ffffff')
    s.path(e,stroke=INK,sw=6)

# head: a camera with two big lenses
with s.at(BX+34,BY-474,1,5):
    s.rect(-172,-34,40,86,H1,r=15); s.rect(-172,-34,28,86,H0,r=14)
    s.path('M-104 -120V-140a10 10 0 0 1 10 -10H-52a10 10 0 0 1 10 10V-120Z','#e8364f'); s.path('M-62 -150h10a10 10 0 0 1 10 10V-120H-62Z','#a92448')
    s.rect(18,-162,104,50,VI1,r=12); s.rect(18,-162,104,42,VI0,r=12); s.rect(28,-154,84,28,'#fff6c8',r=6); s.path('M38 -128L58 -152M56 -128L76 -152',stroke='#ffffff',sw=6)
    HD='M-108 -118H108a48 48 0 0 1 48 48V68a50 50 0 0 1 -50 50H-106a50 50 0 0 1 -50 -50V-70a48 48 0 0 1 48 -48Z'
    s.path(HD,O0)
    with inside(HD):
        s.path('M170 -20V130H-90C40 108 120 60 128 -130H170Z',O1); s.rect(-170,-130,340,50,'#ffb06a'); s.path('M116 -130H170V-80H124Z',O0); s.rect(-170,-84,340,7,O2,opacity=.6)
    s.path('M-138 -50V-66a34 34 0 0 1 34 -34H-60',stroke='#ffe0bd',sw=9)
    def lens(x,y,r,lid):
        for q in range(5): s.circle(x+q*4,y+q*1.4,r,INK)
        X,Y=x+18,y+6; s.circle(X,Y,r,'#3a2a86'); s.circle(X,Y,r-5,H0); s.path(f'M{f1(X+(r-5)*.5)} {f1(Y-(r-5)*.866)}A{r-5} {r-5} 0 0 1 {f1(X-(r-5)*.5)} {f1(Y+(r-5)*.866)}L{f1(X-(r-13)*.5)} {f1(Y+(r-13)*.866)}A{r-13} {r-13} 0 0 0 {f1(X+(r-13)*.5)} {f1(Y-(r-13)*.866)}Z',H1)
        s.circle(X,Y,r-14,INK); q=r-18; s.circle(X,Y,q,'#ffffff')
        with inside(f'<circle cx="{f1(X)}" cy="{f1(Y)}" r="{q}"/>'):
            ex,ey=X+q*.30,Y-q*.02; s.circle(ex,ey,q*.66,'#11819c'); s.circle(ex,ey,q*.58,CYAN); s.circle(ex+q*.04,ey+q*.08,q*.42,'#8ff0f5'); s.circle(ex,ey,q*.36,NIGHT); s.circle(ex-q*.2,ey-q*.22,q*.17,'#ffffff'); s.circle(ex+q*.2,ey+q*.2,q*.08,'#ffffff')
            s.path(f'M{f1(X-q*1.2)} {f1(Y-q*1.2)}H{f1(X+q*1.2)}V{f1(Y-q*(.50-lid))}Q{f1(X)} {f1(Y-q*.78)} {f1(X-q*1.2)} {f1(Y-q*(.50+lid))}Z',O1); s.path(f'M{f1(X-q*1.1)} {f1(Y-q*(.50+lid))}Q{f1(X)} {f1(Y-q*.78)} {f1(X+q*1.1)} {f1(Y-q*(.50-lid))}',stroke=O2,sw=5)
    lens(-58,-12,66,.10); lens(74,-8,55,-.06)
    s.path('M-22 70Q42 86 112 62C116 96 86 112 42 112C4 112 -22 100 -22 70Z','#5a1436'); s.path('M-14 73Q42 86 104 66L103 77Q42 94 -12 82Z','#ffffff'); s.path('M8 104Q36 84 74 103Q60 112 42 112Q22 112 8 104Z','#ff8fa8')
    s.ellipse(-92,76,20,11,'#ff6f8a',opacity=.75)

# ------------------------------------------------------------------ the huge magnifying glass
sx0,sy0,sx1,sy1=LX+ux*(LR+8),LY+uy*(LR+8),LX+ux*(LR+232),LY+uy*(LR+232)
s.line(sx0+8,sy0+14,sx1+8,sy1+14,'#160a3c',36,opacity=.28)
hose([(BX+118,BY-276),(BX+190,BY-190),(BX+232,BY-190),(LX+ux*(LR+92)+4,LY+uy*(LR+92)+20)])
s.line(sx0,sy0,LX+ux*(LR+40),LY+uy*(LR+40),'#a8590c',26); s.line(sx0,sy0,LX+ux*(LR+40),LY+uy*(LR+40),H0,17)
s.line(LX+ux*(LR+46),LY+uy*(LR+46),sx1,sy1,'#1d1049',40); s.line(LX+ux*(LR+46)-2,LY+uy*(LR+46)-3,sx1-2,sy1-3,VI0,30); s.line(LX+ux*(LR+50)-8,LY+uy*(LR+50)-11,sx1-8,sy1-11,VI2,6)
s.circle(LX+9,LY+15,LR+14,'#160a3c',opacity=.3)
with s.at(FX,FY,1,FR):
    cp=s.clip(f'<circle cx="-44" cy="-12" r="{LR}"/>'); m=1.95; ex,ey=CX0-63*CK+3,CY0+4*CK
    s.raw(f'<g clip-path="{cp}">'); s.rect(-180,-150,270,270,'#66c95b'); s.raw(f'<use href="#{PID}" transform="translate(-44 -12) scale({m}) translate({f1(-ex)} {f1(-ey)})"/>'); s.circle(-44,-12,LR,'#bff4ff',opacity=.05); s.path(f'M{-44-LR*1.05} -40L{-44-LR*.1} {-12-LR*1.05}H{-44+LR*.22}L{-44-LR*1.05} 28Z','#ffffff',opacity=.13); s.raw('</g>')
s.circle(LX,LY,LR+2,'none',stroke='#7a1838',sw=30); s.circle(LX,LY,LR+2,'none',stroke='#f0475c',sw=22)
s.path(f'M{f1(LX+(LR+2)*cos(rad(-35)))} {f1(LY+(LR+2)*sin(rad(-35)))}A{LR+2} {LR+2} 0 0 1 {f1(LX+(LR+2)*cos(rad(130)))} {f1(LY+(LR+2)*sin(rad(130)))}',stroke='#c22a4e',sw=22,cap='butt')
s.path(f'M{f1(LX+(LR+5)*cos(rad(188)))} {f1(LY+(LR+5)*sin(rad(188)))}A{LR+5} {LR+5} 0 0 1 {f1(LX+(LR+5)*cos(rad(262)))} {f1(LY+(LR+5)*sin(rad(262)))}',stroke='#ffb3b3',sw=6)
q=LR*.885; s.path(f'M{f1(LX+q*cos(rad(196)))} {f1(LY+q*sin(rad(196)))}A{f1(q)} {f1(q)} 0 0 1 {f1(LX+q*cos(rad(238)))} {f1(LY+q*sin(rad(238)))}M{f1(LX+q*cos(rad(248)))} {f1(LY+q*sin(rad(248)))}A{f1(q)} {f1(q)} 0 0 1 {f1(LX+q*cos(rad(254)))} {f1(LY+q*sin(rad(254)))}',stroke='#ffffff',sw=9)
s.circle(BX+116,BY-274,26,O2); s.circle(BX+113,BY-277,24,O1); s.circle(BX+113,BY-277,11,H1)
grip(LX+ux*(LR+92),LY+uy*(LR+92),math.degrees(hd)-180,.98)
hose([(BX-118,BY-280),(BX-196,BY-150),(BX+60,BY-30),(LX+ux*(LR+176)-2,LY+uy*(LR+176)+22)])
s.circle(BX-118+2,BY-280+4,31,O2); s.circle(BX-118,BY-280,29,O0); s.circle(BX-118,BY-280,13,H0)
grip(LX+ux*(LR+176),LY+uy*(LR+176),math.degrees(hd)-180,.98)

# ------------------------------------------------------------------ the giant book
BK,BT,BB=1182,424,784                            # spine, its top and bottom
def page(sx,w=246): # one page: the outer edge is nearer to us, so it is a little taller
    return f'M{BK} {BT+4}C{BK+sx*40} {BT-20} {BK+sx*110} {BT-22} {BK+sx*w} {BT-14}V{BB+12}C{BK+sx*110} {BB+2} {BK+sx*40} {BB+2} {BK} {BB-4}Z'
s.raw('<g transform="translate(9 10)">'); s.path(f'M{BK-262} {BT-30}Q{BK-120} {BT-34} {BK} {BT-6}Q{BK+120} {BT-34} {BK+262} {BT-30}V{BB+6}H{BK-262}Z','#160a3c',opacity=.35); s.raw('</g>')
s.path(f'M{BK-262} {BT-30}Q{BK-120} {BT-34} {BK} {BT-6}Q{BK+120} {BT-34} {BK+262} {BT-30}V{BB+14}Q{BK+120} {BB+8} {BK} {BB+6}Q{BK-120} {BB+8} {BK-262} {BB+14}Z','#2f7fe0'); s.path(f'M{BK} {BT-6}Q{BK+120} {BT-34} {BK+262} {BT-30}V{BB+14}Q{BK+120} {BB+8} {BK} {BB+6}Z','#1f5cb8')
for sx in (-1,1):
    for j,q in ((2,'#d8bfa8'),(1,'#f5e0c8')): s.path(page(sx,246+j*4),q)
s.path(page(-1),'#fffaf0'); s.path(page(1),'#fff1df')
s.path(f'M{BK} {BT+4}C{BK-20} {BT-8} {BK-36} {BT-14} {BK-56} {BT-17}V{BB}C{BK-36} {BB-1} {BK-20} {BB-1} {BK} {BB-4}Z',fade('#d9b58f',0,.55,0)); s.path(f'M{BK} {BT+4}C{BK+24} {BT-10} {BK+44} {BT-16} {BK+70} {BT-18}V{BB}C{BK+44} {BB-1} {BK+24} {BB-1} {BK} {BB-4}Z',fade('#c99b74',.62,0,0))
def bookcow(x,y,k):
    """the same cow from the side, with her udder; y = ground"""
    with s.at(x,y,k):
        s.path('M76 -92C92 -88 94 -62 88 -38',stroke='#cdbdf0',sw=5); s.path('M81 -42Q88 -48 95 -40Q98 -24 88 -16Q78 -26 81 -42Z',B0)
        for lx in (-32,42): s.path(f'M{lx-7} -50H{lx+8}L{lx+6} 0H{lx-6}Z','#b9a7e4'); s.rect(lx-7,-9,14,9,B1,r=2)
        s.path('M2 -46C-2 -22 10 -10 26 -10S54 -22 50 -46Z','#ff8fa5'); s.path('M32 -46C38 -30 34 -16 26 -10Q54 -14 50 -46Z','#e8667f'); s.rect(9,-15,9,14,'#ff8fa5',r=4.5); s.rect(28,-15,9,14,'#e8667f',r=4.5)
        for lx in (-54,64): s.path(f'M{lx-9} -56H{lx+10}L{lx+7} 0H{lx-7}Z','#ffffff'); s.path(f'M{lx+3} -56H{lx+10}L{lx+7} 0H{lx+2}Z','#d5c8f2'); s.rect(lx-8,-10,16,10,B0,r=2)
        d='M-64 -100C-40 -108 44 -110 64 -103C82 -96 86 -70 80 -48C75 -35 60 -34 46 -36C20 -31 -20 -31 -46 -37C-68 -43 -76 -88 -64 -100Z'; s.path(d,'#ffffff')
        with inside(d):
            s.path('M-80 -52C-40 -40 40 -40 90 -66V-20H-80Z','#d5c8f2'); s.path('M-34 -112C-40 -84 -22 -72 -2 -76C14 -80 18 -62 32 -66C48 -72 46 -98 40 -112Z',B0); s.path('M60 -72C52 -56 60 -44 74 -44C90 -46 92 -70 80 -76C72 -80 64 -80 60 -72Z',B0); s.path('M-70 -62C-60 -70 -46 -62 -48 -50C-50 -40 -62 -38 -72 -42Z',B0)
        s.path('M-44 -128C-30 -138 -18 -132 -14 -122C-24 -114 -36 -114 -46 -120Z',B0); s.path('M-40 -125C-32 -131 -24 -129 -20 -123C-28 -119 -34 -119 -41 -121Z',PKD)
        h='M-74 -140C-58 -146 -40 -134 -40 -114C-40 -98 -56 -90 -70 -86C-86 -80 -106 -80 -110 -94C-112 -106 -98 -110 -90 -116C-86 -128 -84 -136 -74 -140Z'; s.path(h,'#ffffff')
        with inside(h): s.path('M-76 -146C-82 -122 -66 -112 -58 -100C-52 -92 -40 -92 -34 -96V-150Z',B0); s.path('M-90 -120C-86 -104 -88 -90 -80 -76H-120V-118Z',PK); s.path('M-118 -88C-100 -84 -84 -88 -78 -96V-70H-120Z',PKD)
        s.ellipse(-103,-100,3.2,4.4,'#8a2f5c'); s.ellipse(-74,-114,6.5,7.5,'#ffffff'); s.circle(-76,-113,4.4,NIGHT); s.path('M-98 -86Q-90 -84 -84 -89',stroke='#8a2f5c',sw=3)
        s.path('M-82 -138C-80 -152 -62 -154 -52 -142C-58 -134 -62 -132 -66 -124C-72 -132 -78 -132 -82 -138Z','#ffb552'); s.path('M-56 -142C-54 -152 -48 -156 -44 -158C-44 -148 -46 -142 -50 -138Z','#ffe7b5')
def panel(x,y,w,h):
    d=f'M{x+12} {y}H{x+w-12}a12 12 0 0 1 12 12V{y+h-12}a12 12 0 0 1 -12 12H{x+12}a12 12 0 0 1 -12 -12V{y+12}a12 12 0 0 1 12 -12Z'; s.path(d,s.grad('#8fdcf5','#d6f5f2'))
    with inside(d): s.path(f'M{x-4} {y+h*.70}Q{x+w*.4} {y+h*.60} {x+w+4} {y+h*.72}V{y+h+4}H{x-4}Z','#8ed96f'); s.path(f'M{x-4} {y+h*.88}Q{x+w*.5} {y+h*.80} {x+w+4} {y+h*.90}V{y+h+4}H{x-4}Z','#6cc75c'); s.circle(x+w-34,y+30,15,'#fff3a8')
s.rect(BK-222,BT+20,120,15,'#e8566b',r=7)
panel(BK-226,BT+50,198,166); bookcow(BK-122,BT+202,.88)
for j,w in enumerate((182,166,186,120)): s.rect(BK-222,BT+246+j*24,w,10,'#d7bda6',r=5)
def bottle(x,y,k):
    """milk bottle, y = foot"""
    with s.at(x,y,k):
        d='M-22 -196H22V-150C22 -132 44 -124 44 -96V-16a16 16 0 0 1 -16 16H-28a16 16 0 0 1 -16 -16V-96C-44 -124 -22 -132 -22 -150Z'
        s.ellipse(6,0,56,9,'#c99b74',opacity=.55); s.path(d,'#9fdcf5')
        with inside(d): s.path('M-50 -138H50V10H-50Z','#ffffff'); s.path('M10 -200H60V10H-10C24 -10 32 -100 10 -130Z','#cfd9f5'); s.path('M-32 -92V-30',stroke='#ffffff',sw=9)
        s.path(d,stroke='#3f7fd0',sw=6); s.rect(-27,-216,54,26,'#f0475c',r=6); s.rect(8,-216,19,26,'#b82a4c',r=6); s.path('M-32 -88V-34',stroke='#dff3ff',sw=7)
s.circle(BK+82,BT+128,92,'#ffe08a',opacity=.55); bottle(BK+82,BT+216,1.0)
for col,w,h in (('#fffaf0',23,46),('#e8364f',12,34)):
    if w>20: s.path(f'M{BK-70} {BT+190}Q{BK-26} {BT+202} {BK+10} {BT+166}',stroke=col,sw=w); s.poly([(BK+36,BT+140),(BK+24,BT+182),(BK-4,BT+152)],col,col,12)
    else: s.arrow(BK-70,BT+190,BK+34,BT+142,color=col,sw=w,curve=-30,head=h)
s.rect(BK+30,BT+238,190,24,'#ffe14d',r=8)
for j,w in enumerate((176,160,184,110)): s.rect(BK+36,BT+245+j*24,w,10,'#c9a88c' if j else '#a86a3c',r=5)
s.path(f'M{BK-7} {BB-2}H{BK+9}Q{BK+17} {BB+30} {BK+9} {BB+64}L{BK-1} {BB+52}L{BK-10} {BB+62}Q{BK-1} {BB+30} {BK-7} {BB-2}Z','#e8364f'); s.path(f'M{BK+3} {BB-2}H{BK+9}Q{BK+17} {BB+30} {BK+9} {BB+64}L{BK+3} {BB+57}Q{BK+9} {BB+28} {BK+3} {BB-2}Z','#a92448')

# ------------------------------------------------------------------ Chip: looked it up
CX,CY,CS=1426,599,236; K=CS/200          # the raised hand stays well inside the trimmed edge of the page
s.ellipse(CX+2,793,122,9,'#1d1049',opacity=.35)
def finger(x,y,ang,k,flip=False):
    """a white glove whose index finger points along ang (0 = right; with flip 0 = left)"""
    with s.at(x,y,k,ang,flip):
        for col,g in (('#2b1f6a',2.4),('#ffffff',0)):
            s.rect(4-g,-14-g,46+2*g,13.5+2*g,col,r=6.700+g); s.circle(0,0,18.5+g,col); s.raw('<g transform="rotate(-66 -4 -10)">'); s.rect(-4-g,-16-g,30+2*g,12.500+2*g,col,r=6.200+g); s.raw('</g>')
        s.path('M13 1Q22 4 16 11M9 9Q16 13 8 17',stroke='#c4bbe6',sw=3.2)
s.arm(CX+92,CY+44,CX+158,CY+18,CX+127,CY-84,CS,CYAN); s.arm(CX-92,CY+24,CX-184,CY+90,CX-116,CY-2,CS,CYAN)
s.chip(CX,CY,CS,pose='stand',mood='joy',color=CYAN,shoes=YEL,shadow=False,arms=False,look=(-5,1))
finger(CX+125,CY-98,-84,K); finger(CX-116,CY-10,8,K,True)

# ------------------------------------------------------------------ foreground: the TV camera and its operator, from behind
SK,SKD='#8d5a3b','#6e3f2f'
def camera(x,y):
    s.poly([(x-30,y+50),(x+30,y+50),(x+42,1010),(x-42,1010)],'#1d1049'); s.poly([(x-30,y+50),(x-12,y+50),(x-20,1010),(x-42,1010)],'#4b36b4')
    s.path(f'M{x-70} {y-52}L{x-54} {y-92}H{x+66}L{x+82} {y-52}Z','#1d1049'); s.rect(x-52,y-90,112,10,'#5b45c0',r=4)          # hood of the lens, pointing to the stage
    s.rect(x-112+7,y-60+10,232,122,'#160a3c',r=22,opacity=.35); s.rect(x-112,y-60,232,122,'#1d1049',r=22); s.rect(x-112,y-60,224,114,'#3a2794',r=20); s.path(f'M{x-100} {y-14}V{y-30}a18 18 0 0 1 18 -18h40',stroke='#8a74f0',sw=6)
    s.rect(x-88,y-42,132,84,'#120a30',r=10); cp=s.clip(f'<rect x="{x-81}" y="{y-35}" width="118" height="70" rx="5"/>'); s.raw(f'<g clip-path="{cp}"><use href="#{PID}" transform="translate({x-24} {y-8}) scale(.147) translate(0 -20)"/></g>')
    for j,q in enumerate(('#ff5a5a',YEL,GRN)): s.circle(x+72,y-28+j*28,8.5,q)
    s.rect(x+90,y-36,12,72,'#1d1049',r=5)
    s.rect(x-26,y-122,20,34,'#1d1049',r=5); s.circle(x-16,y-128,27,glow('#ff5a5a',.8)); s.path(f'M{x-30} {y-116}v-12a14 14 0 0 1 28 0v12Z','#ff3b4e'); s.path(f'M{x-23} {y-122}v-6a7 7 0 0 1 5 -6',stroke='#ffd0d0',sw=4)
def operator(x,y,k):
    T='M-126 260C-128 120 -104 84 -36 70H36C104 84 128 120 126 260Z'
    with s.at(x,y,k):
        s.path(T,GRN)
        with inside(T): s.path('M44 60C76 110 88 190 72 270H140V60Z','#4aa84f'); s.path('M-100 150C-98 118 -84 104 -60 98',stroke='#c2f5b0',sw=9)
        s.path('M-46 84Q0 112 46 84L38 64H-38Z','#fff3e6'); s.path('M-24 20H24V74Q0 92 -24 74Z',SKD)
        s.circle(-60,6,14,SK); s.circle(60,6,14,SKD)
        hd='M-60 4C-68 -78 68 -78 60 4C58 40 34 58 0 58S-58 40 -60 4Z'; s.path(hd,'#2a1238')
        for bx in (0,):                          # a big bun
            s.circle(0,-86,40,'#2a1238'); s.path('M10 -124A40 40 0 0 1 14 -48C36 -66 34 -108 10 -124Z','#1a0a28'); s.path('M-24 -96a26 26 0 0 1 16 -16',stroke='#6b3f86',sw=7)
        with inside(hd): s.path('M26 -70C54 -30 54 30 20 62H80V-70Z','#1a0a28')
        s.path('M-28 -58Q0 -44 28 -58',stroke='#ff6fa0',sw=13); s.path('M-42 -28a46 46 0 0 1 18 -20',stroke='#6b3f86',sw=8)
        s.path('M-68 -2C-72 -58 -46 -72 -34 -76M68 -2C72 -58 46 -72 34 -76',stroke=YEL,sw=12)
        for sx in (-1,1): s.rect(sx*70-15,-22,30,56,YEL if sx<0 else '#d99a1f',r=14); s.rect(sx*70-15+(3 if sx<0 else 18),-10,9,32,'#2a1238',r=4)
        s.path('M-72 34Q-78 54 -58 58',stroke='#d99a1f',sw=6)
camera(612,880)
s.path('M716 938Q742 956 790 962',stroke='#160a3c',sw=15); s.path('M716 934Q742 952 786 958',stroke='#5b45c0',sw=6)
operator(872,874,.98)
s.path('M752 1012C742 992 748 978 762 968',stroke='#4aa84f',sw=52); s.path('M750 1012C740 992 746 978 760 968',stroke=GRN,sw=46); s.path('M740 962L774 974',stroke='#4aa84f',sw=7)
s.path('M758 960L762 950',stroke=SK,sw=27)
s.circle(763,945,20,SK)
for j in range(4): s.line(749+j*9.5,948-j*.6,752+j*9.5,928+j*1.2,SKD,11.5); s.line(749+j*9.5,947-j*.6,752+j*9.5,928+j*1.2,SK,8.5)

# ------------------------------------------------------------------ the answers
def bubble(x,y,w,h,tip,base,text,size,prop,ps,col):
    for dx,dy,q,o in ((6,11,'#160a3c',.35),(0,0,'#ffffff',None)):
        s.raw(f'<g transform="translate({dx} {dy})"'+(f' opacity="{o}"' if o else '')+'>'); s.poly([(base-24,y+h/2-8),(base+26,y+h/2-8),tip],q,q,6); s.rect(x-w/2,y-h/2,w,h,q,r=38); s.raw('</g>')
    tw=text_w(text,size,800); g=16; x0=x-(tw+g+ps)/2; s.label(x0+tw/2,y,text,size=size,color=col,weight=800); (prop(x0+tw+g+ps/2,y) if callable(prop) else s.prop(prop,x0+tw+g+ps/2,y,ps))
bubble(160,90,268,112,(238,218),222,'Beef!',58,'cut-of-meat',76,'#a8183f')
bubble(1424,262,286,118,(1436,440),1424,'Milk!',68,lambda x,y: bottle(x,y+47,.45),50,'#0b5f8a')
s.save('/home/user/sky-book/art/utah-marino-1.svg')
