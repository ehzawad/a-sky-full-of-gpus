import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A sound studio. A dog, an alarm clock and a tap are recorded, and the giant screen shows their sounds as one picture under a grid.
# On the next two screens every four squares have merged into one. The lime window never changes its size, so it takes in more and more.
s=Scene('uc-san-diego-dubnov-2','lime-pop',title='One small window, three screens',
  desc='In a green sound studio, a dog, an alarm clock and a tap make sounds. A giant screen shows the sounds as one picture made of squares, and two smaller screens show it in fewer squares. Chip holds a small lime window. It covers a small part of the giant picture, a quarter of the next one and all of the last one.')
c=s.c; R=random.Random(7); rad=math.radians; ID='ucd2-'
PINK,BLUE,AMBER,VIO,LIME='#ff4f79','#2b7fff','#ffb000','#8b5cf6','#c4f53c'
CREAM,DEEP='#fffdf0','#0d1140'
FUR,FURD,FURL,EAR='#eda75a','#c9803a','#ffe9c4','#8a4a2a'

# ------------------------------------------------------------------ helpers
@contextlib.contextmanager
def symbol(name):
    """collect a drawing under an id, so that it can be placed several times"""
    keep=s.out; s.out=[]; yield; body=''.join(s.out); s.out=keep; s.defs.append(f'<g id="{ID}{name}">{body}</g>')
def use(name,x,y,k=1): s.raw(f'<use href="#{ID}{name}" transform="translate({f1(x)} {f1(y)}) scale({k})"/>')
def batch(items,cap='round'):
    """many short strokes, grouped by colour and width. items: (colour, width, path)"""
    g={}
    for col,w,d in items: g.setdefault((col,w),[]).append(d)
    for (col,w),L in g.items(): s.path(''.join(L),stroke=col,sw=w,cap=cap)
def arc(x,y,r,a0,a1,col,sw):
    p=(x+r*math.cos(rad(a0)),y+r*math.sin(rad(a0))); q=(x+r*math.cos(rad(a1)),y+r*math.sin(rad(a1)))
    s.path(f'M{f1(p[0])} {f1(p[1])}A{f1(r)} {f1(r)} 0 {1 if abs(a1-a0)>180 else 0} {1 if a1>a0 else 0} {f1(q[0])} {f1(q[1])}',stroke=col,sw=sw)
def waves(x,y,mid,col,r0=60,step=24,n=3,half=26,sw=8):
    for i in range(n): arc(x,y,r0+i*step,mid-half,mid+half,col,sw-i*.6)
def eye(x,y,rx=10,ry=14,look=(0,0)): s.ellipse(x+look[0],y+look[1],rx,ry,NIGHT); s.circle(x+look[0]-rx*.3,y+look[1]-ry*.4,rx*.4,'#ffffff')

# ------------------------------------------------------------------ the picture of the sound, 720 x 720: time runs right, pitch runs up, loud is bright
def painting():
    s.rect(0,0,720,720,s.grad('#2c1d7d','#1d2380','#141a5c')); L=[]
    for _ in range(210): x,y,w=R.uniform(-10,700),R.uniform(12,708),R.uniform(16,58); L.append((R.choice(['#322a90','#272f93','#3a2a94']),R.choice([7,11]),f'M{f1(x)} {f1(y)}h{f1(w)}'))
    batch(L)
    # three barks: each is a stack of short bent stripes
    loud=[.70,.86,1,1,.92,.74,.56,.42,.30]
    for xc,g in ((44,1),(116,.94),(186,.86)):
        s.path(f'M{xc-31} 722C{xc-42} 560 {xc-32} 330 {xc-9} {f1(150+60*(1-g)*4)}Q{xc} {f1(118+60*(1-g)*4)} {xc+11} {f1(152+60*(1-g)*4)}C{xc+34} 330 {xc+44} 560 {xc+33} 722Z','#7a1f7c'); s.path(f'M{xc-23} 722C{xc-30} 580 {xc-22} 430 {xc-6} 330Q{xc} 306 {xc+8} 332C{xc+24} 430 {xc+32} 580 {xc+25} 722Z','#a8207c')
        for k,l in enumerate(loud):
            l*=g; y=676-60*k; h=30-1.7*k; d=f'M{f1(xc-h)} {f1(y+13)}Q{f1(xc-2)} {f1(y-23)} {f1(xc+h)} {f1(y+15)}'
            s.path(d,stroke=mix('#a8207c','#ff4f8b',min(1,l+.15)),sw=round(12+20*l,1))
            if l>.4: s.path(f'M{f1(xc-h*.72)} {f1(y+6)}Q{f1(xc-2)} {f1(y-19)} {f1(xc+h*.72)} {f1(y+8)}',stroke=mix('#ff7fa6','#fff0f4',min(1,(l-.4)*1.8)),sw=round(4+9*l,1))
    # an alarm: the same few notes, beep after beep
    for y,l in ((92,.34),(212,.62),(332,1),(452,.86),(572,.60),(676,.40)):
        for x0,x1 in ((246,292),(312,358),(378,424)):
            j=R.uniform(-2,2); s.path(f'M{x0} {f1(y+j)}H{x1}',stroke=mix('#8a4a5a','#ffa400',l),sw=round(16+24*l,1)); 
            if l>.36: s.path(f'M{x0-2} {f1(y+j-3)}H{x1-6}',stroke=mix('#ffc23a','#fff6c2',l),sw=round(4+12*l,1))
    # running water: a wide hiss, all pitches at once
    s.path('M462 722C444 600 470 480 452 360C444 250 474 130 470 40Q520 14 580 34T724 20V722Z','#1d4fb8'); s.path('M480 722C468 620 494 520 484 420C480 330 520 270 560 262C620 252 660 280 724 262V722Z','#2263d8'); L=[]
    for _ in range(430):
        x=R.uniform(462,712); y=R.triangular(26,712,470); t=1-abs(y-470)/460; w=R.choice([7,10,14,18] if t>.45 else [6,8,11]); q=R.random()*(.35+.75*t)
        L.append((['#1a45a8','#2b7fff','#4c9bff','#7fc4ff','#bfe9ff','#ffffff'][min(5,int(q*6))],w,f'M{f1(x)} {f1(y)}h{f1(R.uniform(2,16)*(w/11))}'))
    for _ in range(70): x,y=R.uniform(478,712),R.uniform(44,250); L.append((R.choice(['#1a45a8','#2b7fff','#4c9bff']),R.choice([7,10]),f'M{f1(x)} {f1(y)}h{f1(R.uniform(3,16))}'))
    R.shuffle(L); batch(L)
def grid(x,y,n,u):
    """n by n squares of the same size on every screen"""
    d=''.join(f'M{f1(x+i*u)} {y}v{n*u}M{x} {f1(y+i*u)}h{n*u}' for i in range(1,n)); s.path(d,stroke='#0b0f45',sw=3.5,cap='butt'); s.path(''.join(f'M{f1(x+i*u+2)} {y}v{n*u}M{x} {f1(y+i*u+2)}h{n*u}' for i in range(1,n)),stroke='#6c7be6',sw=1.5,cap='butt')

# ------------------------------------------------------------------ the performers, each standing on y = 0
def doghead(rot=14,k=1):
    """a barking dog's head that looks left; origin = middle of the skull"""
    fur,furd,lt,ear=FUR,FURD,FURL,EAR
    with s.at(0,0,k,rot):
        s.path('M26 -50C50 -66 66 -46 60 -14L34 -10Z',darken(ear,.3)); s.circle(4,0,56,fur); s.path('M22 -53A56 56 0 0 1 -6 55C22 40 40 0 22 -53Z',furd,opacity=.6)
        s.path('M-84 22L-14 20L-12 60C-40 68 -70 56 -80 40Z','#7a1f3a'); s.path('M-74 46C-62 34 -34 34 -14 44L-12 60C-34 66 -58 60 -74 46Z','#ff7f9a'); s.path('M-84 38C-74 66 -38 78 -8 66L-4 44C-28 58 -64 54 -84 38Z',lt)
        s.path('M-30 -26C-62 -26 -106 -22 -116 0C-122 20 -102 28 -78 26C-54 24 -34 34 -10 30L4 -10Z',lt); s.path('M-116 4C-120 20 -102 28 -78 26C-54 24 -34 34 -10 30L-4 16C-40 22 -90 20 -116 4Z',darken(lt,.12))
        s.ellipse(-110,-8,16,12,NIGHT); s.ellipse(-115,-12,5,3.4,'#ffffff',opacity=.85); eye(-16,-20,9,13,(-2,0)); s.path('M-32 -44q12 -9 24 -2',stroke=darken(ear,.35),sw=5.5); s.ellipse(14,14,11,7,'#ff9fb8',opacity=.8)
        s.path('M12 -48C46 -62 84 -26 80 24C78 52 52 54 42 34C32 10 6 -6 12 -48Z',ear); s.path('M52 -42C76 -22 82 4 80 24C78 52 52 54 42 34C62 30 66 -10 52 -42Z',darken(ear,.25))
def dog():
    """sitting, barking to the left"""
    s.path('M58 -26C100 -20 118 -60 104 -98',stroke=FURD,sw=22); s.path('M105 -86L103 -102',stroke=FURL,sw=22)
    s.ellipse(44,-38,44,40,FURD); s.path('M-30 -166C-56 -120 -50 -52 -36 -8H48C82 -16 74 -84 44 -124C30 -146 10 -164 -4 -172Z',FUR); s.path('M44 -124C74 -84 82 -16 48 -8H10C46 -30 44 -92 14 -160Z',FURD,opacity=.75)
    s.ellipse(46,-32,34,32,FUR); s.path('M58 -62A34 32 0 0 1 60 -4C46 -14 44 -46 58 -62Z',FURD); s.ellipse(36,-8,30,11,FURL)
    s.ellipse(-28,-92,16,40,FURL)
    for x,f in ((-6,mix(FUR,FURD,.5)),(-34,lighten(FUR,.12))): s.path(f'M{x} -84L{x-4} -14',stroke=f,sw=25); s.ellipse(x-9,-8,20,10,FURL)
    with s.at(-20,-204): doghead(18,.96)
    s.path('M-50 -158Q-16 -138 24 -160',stroke=PINK,sw=19); s.circle(-20,-138,12,AMBER); s.circle(-24,-142,4,'#fff1b8')
def clock():
    A,D,DD,L='#ffb000','#e28a00','#a85a00','#ffd766'
    for d in (-1,1): s.line(d*44,-40,d*62,-10,DD,17); s.circle(d*63,-10,12,D)
    s.path('M-30 -196Q0 -232 30 -196',stroke=DD,sw=11); s.rect(-7,-216,14,36,DD,r=4); s.circle(0,-222,14,PINK); s.circle(-4,-226,4.500,'#ffd0dc')
    for d in (-1,1):
        with s.at(d*56,-184,1,d*32): s.path('M-42 14A42 40 0 0 1 42 14Z',A); s.path('M10 -25A42 40 0 0 1 42 14H20Q24 -8 10 -25Z',D); s.path('M-30 2A30 28 0 0 1 -12 -18',stroke='#fff1b8',sw=7); s.rect(-46,10,92,11,DD,r=5)
    s.circle(4,-98,90,DD); s.circle(0,-102,90,A); s.path('M44 -180A90 90 0 0 1 8 -12.500C64 -44 76 -120 44 -180Z',D); s.path('M-74 -124A78 78 0 0 1 -30 -174',stroke='#fff1b8',sw=9)
    s.circle(0,-102,69,CREAM); s.path('M30 -164A69 69 0 0 1 6 -33.300C46 -56 56 -116 30 -164Z','#f3dfb4')
    s.path(''.join(f'M{f1(57*math.cos(rad(a)))} {f1(-102+57*math.sin(rad(a)))}L{f1((50 if a%90 else 45)*math.cos(rad(a)))} {f1(-102+(50 if a%90 else 45)*math.sin(rad(a)))}' for a in range(0,360,30)),stroke=DD,sw=6)
    eye(-21,-116,9,13); eye(23,-116,9,13); s.path('M-31 -137q9 -9 19 -6M14 -143q10 -3 19 6',stroke=NIGHT,sw=5); s.path('M-22 -88H24Q22 -58 1 -58T-22 -88Z','#7a1f3a'); s.path('M-11 -66Q1 -78 14 -66Q8 -58 1 -58T-11 -66Z','#ff8fa8'); s.ellipse(-40,-96,8,6,'#ff9f7a',opacity=.9); s.ellipse(42,-96,8,6,'#ff9f7a',opacity=.9)
def tap():
    M,MD,ML='#c3d2f2','#8197cf','#ffffff'
    s.rect(52,-226,24,222,M,r=6); s.rect(66,-226,10,222,MD,r=5); s.ellipse(64,-4,42,11,MD); s.ellipse(62,-7,40,10,M)
    s.path('M64 -196H-4A28 28 0 0 0 -32 -168V-150',stroke=MD,sw=36,cap='butt'); s.path('M66 -200H-4A30 30 0 0 0 -34 -170V-152',stroke=M,sw=27,cap='butt'); s.path('M50 -208H-4A36 36 0 0 0 -30 -196',stroke=ML,sw=6); s.rect(-54,-158,42,17,MD,r=5); s.rect(-54,-160,38,12,M,r=5)
    s.rect(14,-240,14,32,MD); s.rect(-14,-256,70,20,'#d98200',r=10); s.rect(-14,-256,52,20,AMBER,r=10); s.rect(-6,-252,30,5,'#fff1b8',r=2.5)
    s.path('M-46 -142H-20L-18 -66H-48Z','#8fd0ff'); s.path('M-40 -140V-70',stroke='#e6f6ff',sw=6); s.path('M-28 -138V-72',stroke='#4c9bff',sw=5)
    B,BD=BLUE,'#1a50bd'
    s.path('M-98 -80H32L18 -10Q17 -2 6 -2H-72Q-83 -2 -84 -10Z',B); s.path('M32 -80L18 -10Q17 -2 6 -2H-22C6 -20 12 -54 10 -80Z',BD); s.ellipse(-33,-80,65,14,'#0f3f9e'); s.ellipse(-33,-77,57,10,'#8fd0ff'); s.ellipse(-33,-78,28,6,'#ffffff')
    s.path('M-98 -80A65 14 0 0 0 32 -80',stroke='#7fb2ff',sw=8); s.path('M-84 -58L-76 -16',stroke='#a9ccff',sw=8)
    for x,y,r in ((-72,-104,7),(-88,-122,5),(4,-106,7),(20,-126,5),(-62,-124,4.500),(-6,-128,4)): s.circle(x,y,r,'#a9dcff')
    s.path('M-60 -86Q-72 -112 -94 -104M-8 -86Q6 -112 28 -104',stroke='#a9dcff',sw=6)
def mic(x,y,col,lean=0,floor=900):
    """a microphone on a stand; x,y = middle of its head"""
    bx=x+lean*.5; s.ellipse(bx+3,floor+2,34,9,'#2d1470',opacity=.5); s.line(bx,y+60,bx,floor-6,'#2b2150',9); s.line(bx-2,y+60,bx-2,floor-6,'#6a5bb5',3); s.ellipse(bx,floor-3,30,8,'#2b2150'); s.ellipse(bx-1,floor-6,27,6.5,'#4c3f86')
    with s.at(x,y,1,-math.degrees(math.atan2(lean*.5,72))):
        s.poly([(-13,14),(13,14),(8,76),(-7,76)],'#4c3f86'); s.poly([(3,14),(13,14),(8,76),(1,76)],'#2b2150'); s.rect(-20,14,40,13,col,r=5); s.rect(6,14,14,13,darken(col,.25),r=5); s.circle(0,-4,27,'#a29bdc'); s.path('M10 -29A27 27 0 0 1 4 23C19 10 21 -12 10 -29Z','#6a5fae')
        s.path('M-23 -14Q0 -7 23 -14M-26 0Q0 8 26 0M-9 -28Q-15 -4 -9 20M9 -28Q15 -4 9 20',stroke='#51479a',sw=3.4); s.path('M-17 -15a21 21 0 0 1 11 -8',stroke='#f1eeff',sw=6)

# ================================================================== the studio
U=45; GX,GY=96,76; SX,SY=930,84; TX,TY=1366,264                    # one square; top left corners of the three screens
G2='#2aa05a'
def foam(x0,y0,x1,y1,q=80):
    """green sound foam: small pyramids, brighter where the light falls"""
    g={}
    for i in range(int(x0//q),int(x1//q)+1):
        for j in range(int(y0//q),int(y1//q)+1):
            x,y=i*q,j*q
            if 40<x and x+q<830 and 20<y and y+q<820: continue
            f=max(0,1-math.hypot(x+40-1200,(y+40-330)*1.15)/760); f=round(f*6)/6; b=mix('#157a4c','#6fd04e',f)
            for col,d in ((lighten(b,.16),f'M{x} {y}h{q}l{-q//2} {q//2}z'),(b,f'M{x} {y}l{q//2} {q//2}l{-q//2} {q//2}z'),(darken(b,.10),f'M{x+q} {y}v{q}l{-q//2} {-q//2}z'),(darken(b,.20),f'M{x} {y+q}h{q}l{-q//2} {-q//2}z')): g.setdefault(col,[]).append(d)
    for col,L in g.items(): s.path(''.join(L),col)
s.rect(-2,-2,1604,812,G2); foam(0,0,1600,790)
# floor
s.rect(-2,800,1604,204,s.grad('#f0a050','#d9743a','#b9532f')); 
for i in range(-14,16): x=800+i*108; s.line(x,806,800+(x-800)*1.55,1004,'#b85a2c',4)
s.rect(-2,790,1604,20,'#0f5b43'); s.rect(-2,790,1604,7,'#2f9d6c')

# one warm lamp over the last screen
def lamp(x,y,x0,x1,y1):
    s.poly([(x-58,y),(x+58,y),(x1,y1),(x0,y1)],'#f6ff9a',opacity=.30); s.poly([(x-40,y),(x+40,y),(x1-70,y1),(x0+70,y1)],'#ffffc8',opacity=.28)
    s.rect(x-4,-4,8,y-44,'#0b3b2b'); s.ellipse(x,y+4,26,15,'#fffbd0'); s.path(f'M{x-66} {y+3}C{x-62} {y-46} {x-26} {y-58} {x} {y-58}S{x+62} {y-46} {x+66} {y+3}Z',AMBER); s.path(f'M{x+14} {y-57}C{x+48} {y-52} {x+64} {y-34} {x+66} {y+3}H{x+30}C{x+32} {y-30} {x+28} {y-46} {x+14} {y-57}Z','#d98200'); s.rect(x-70,y-3,140,11,'#fff1b8',r=5); s.path(f'M{x-46} {y-12}Q{x-42} {y-36} {x-20} {y-44}',stroke='#fff1b8',sw=7); s.rect(x-12,y-70,24,16,'#0b3b2b',r=5)
lamp(1462,92,1236,1640,790)

# ------------------------------------------------------------------ the three screens
with symbol('spec'): painting()
def screen(x,y,n,k,bz=22,left=0,top=0):
    """a screen with n by n squares; every screen uses the same size of square"""
    w=n*U; X,Y,W,H=x-bz-left,y-bz-top,w+2*bz+left,w+2*bz+top
    s.rect(X+14,Y+20,W,H,'#06301f',r=26,opacity=.42); s.rect(X,Y,W,H,'#151a52',r=26); s.path(f'M{X+W-8} {Y+40}V{Y+H-26}a18 18 0 0 1 -18 18H{X+50}',stroke='#0f1342',sw=12); s.path(f'M{X+7} {Y+(H*.4 if not left else 74)}V{Y+27}a20 20 0 0 1 20 -20H{X+(W*.45 if not left else 46)}',stroke='#5a68d6',sw=6)
    s.rect(x-6,y-6,w+12,w+12,'#070a2b',r=6); cp=s.clip(f'<rect x="{x}" y="{y}" width="{w}" height="{w}"/>'); s.raw(f'<g clip-path="{cp}">'); use('spec',x,y,k); s.raw('</g>'); grid(x,y,n,U)
    d=''.join(f'M{x+i*4*U} {y}v{w}M{x} {y+i*4*U}h{w}' for i in range(1,n//4))      # the windows tile the whole picture: 16, then 4, then 1
    if d: s.path(d,stroke='#0b0f45',sw=8,cap='butt'); s.path(d,stroke=LIME,sw=3.6,cap='butt',dash='11 7')
screen(GX,GY,16,1,18,34,32); screen(SX,SY,8,.5); screen(TX,TY,4,.25)
def axis(x1,y1,x2,y2,col='#ffffff'): s.arrow(x1,y1,x2,y2,color=col,sw=9,head=26)
s.label(GX+54,GY-26,'Time',size=38,color='#ffffff'); axis(GX+108,GY-26,GX+708,GY-26)
with s.at(GX-27,GY+566,1,-90): s.label(0,0,'Pitch',size=38,color='#ffffff')
axis(GX-27,GY+508,GX-27,GY+18)

# the lime window: the same frame three times
N4=4*U
def window(x,y,shade=True):
    """a frame around 4 by 4 squares; x,y = top left inner corner"""
    b=17; o=lambda e: f'M{x-b-e} {y-b-e}h{N4+2*b+2*e}v{N4+2*b+2*e}h{-(N4+2*b+2*e)}Z'; i=f'M{x} {y}v{N4}h{N4}v{-N4}Z'
    if shade: s.raw(f'<path d="M{x-b+8} {y-b+13}h{N4+2*b}v{N4+2*b}h{-(N4+2*b)}ZM{x+8} {y+13}v{N4}h{N4}v{-N4}Z" fill="#05082a" opacity=".5" fill-rule="evenodd"/>')
    s.path(o(0)+i,LIME,'#0b3b2b',5); s.path(f'M{x+N4} {y}L{x+N4+b-2} {y-b+2}V{y+N4+b-2}H{x-b+2}L{x} {y+N4}H{x+N4}Z','#86c414'); s.path(f'M{x-b+6} {y+N4*.6}V{y-b+6}H{x+N4*.6}',stroke='#f3ffc9',sw=5)
    for a,q in ((x-b/2,y-b/2),(x+N4+b/2,y-b/2),(x-b/2,y+N4+b/2),(x+N4+b/2,y+N4+b/2)): s.circle(a,q,4,'#3f6a0a')
FX,FY=GX+8*U,GY+8*U
def compare(x,y,i=1,j=1):
    """inside the window, one square is compared with all the others, and with nothing outside"""
    s.rect(x,y,N4,N4,'#0d1140',opacity=.32); P=[(x+(k%4+.5)*U,y+(k//4+.5)*U) for k in range(16)]; o=P[j*4+i]; Q=[q for q in P if q!=o]
    d=''.join(f'M{f1(o[0])} {f1(o[1])}L{f1(q[0])} {f1(q[1])}' for q in Q); s.path(d,stroke='#0d1140',sw=7,opacity=.5); s.path(d,stroke='#eaff9a',sw=3.4)
    for q in Q: s.circle(q[0],q[1],8.5,'#0d1140'); s.circle(q[0],q[1],6,'#ffffff')
    s.rect(o[0]-U/2+2,o[1]-U/2+2,U-4,U-4,LIME,r=6,stroke='#0d1140',sw=4); s.circle(o[0],o[1],7,NIGHT)
# four squares melt into one on the next screen
def beam(bx,by,tx,ty):
    """bx,by = corner of a block of 2 by 2 squares; tx,ty = corner of the one square it becomes"""
    s.path(f'M{bx+2*U} {by}L{tx} {ty}V{ty+U}L{bx+2*U} {by+2*U}Z','#ffffff',opacity=.30); s.path(f'M{bx+2*U} {by}L{tx} {ty}M{bx+2*U} {by+2*U}L{tx} {ty+U}',stroke='#ffffff',sw=4)
    for x,y,n in ((bx,by,2),(tx,ty,1)):
        s.rect(x,y,n*U,n*U,'#ffffff',r=5,opacity=.26 if n==2 else .62); s.rect(x,y,n*U,n*U,'none',r=5,stroke='#ffffff',sw=6)
    s.path(f'M{bx+U} {by}v{2*U}M{bx} {by+U}h{2*U}',stroke='#ffffff',sw=4)
window(SX+4*U,SY+4*U); window(TX,TY,False)
beam(GX+14*U,GY+2*U,SX+7*U,SY+U); beam(SX+6*U,SY,TX+3*U,TY)

# ------------------------------------------------------------------ rug and performers
s.ellipse(430,908,448,88,'#06301f',opacity=.25)
for rx,ry,col in ((440,84,'#5a2fb0'),(424,78,'#7a4be0'),(372,66,'#ff7a9c'),(356,61,'#7a4be0'),(300,49,'#ffcf4d'),(288,45,'#6a3bd0')): s.ellipse(428,902,rx,ry,col)
for k in range(36):
    a=rad(k*10); s.ellipse(428+398*math.cos(a),902+72*math.sin(a),6,3.5,'#ffd766')
def stand(f,x,y,k,r,flip=False):
    s.ellipse(x+6,y,r,r*.15,'#2d1470',opacity=.55)
    with s.at(x,y,k,0,flip): f()
stand(dog,190,896,.92,100,True); stand(clock,444,898,.94,84); waves(444,742,-150,'#ffd23f',r0=108,step=18,n=2,half=17,sw=8); waves(444,742,-30,'#ffd23f',r0=108,step=18,n=2,half=17,sw=8); stand(tap,714,898,.86,90,True)
mic(330,784,PINK,14); mic(566,790,AMBER,12)

# ------------------------------------------------------------------ Chip holds the window against the giant picture
KX,KY,K,LEAN=962,652,1.20,-7
def B(lx,ly): a=rad(LEAN); return KX+K*(lx*math.cos(a)-ly*math.sin(a)),KY+K*(lx*math.sin(a)+ly*math.cos(a))
def hand(x,y,ang,k=1,spread=0):
    """a white glove; fingers point along ang (degrees, 0 = right)"""
    with s.at(x,y,k,ang):
        for col,g in (('#8fa3cf',2.4),('#ffffff',0)):
            s.raw('<g transform="rotate(34 0 -14)">'); s.ellipse(8,-18,14+g,7.5+g,col); s.raw('</g>')
            for i,dy in enumerate((-12,-3.5,5,13)): s.raw(f'<g transform="rotate({(i-1.5)*spread} 4 {dy})">'); s.rect(6-g,dy-5-g,[25,29,28,23][i]+2*g,10+2*g,col,r=5+g); s.raw('</g>')
            s.circle(0,0,18+g,col)
        s.path('M-7 16a17.500 17.500 0 0 0 20 -5',stroke='#d3d9f0',sw=5)
def shoe(x,y,rot,d,sh):
    with s.at(x,y,K,rot): s.path(f'M{-20*d} 0a24 22 0 0 {1 if d>0 else 0} {48*d} 0Z',sh); s.rect(-22 if d>0 else -30,-3,52,8,darken(sh,.3),r=4)
def chip(col,sh):
    dk,lt,ar=darken(col,.25),lighten(col,.3),darken(col,.12); a,b=B(-38,92),B(38,92); G=KY+.79*200*K
    s.ellipse(KX+4,G+8,124,18,'#7a3420',opacity=.45)
    s.path(f'M{f1(a[0])} {f1(a[1])}Q{f1(a[0]-14)} {f1(a[1]+30)} {f1(a[0]-12)} {f1(G-8)}',stroke=ar,sw=17*K); shoe(a[0]-8,G,0,-1,sh)
    s.path(f'M{f1(b[0])} {f1(b[1])}Q{f1(b[0]+14)} {f1(b[1]+30)} {f1(b[0]+16)} {f1(G-8)}',stroke=ar,sw=17*K); shoe(b[0]+12,G,0,1,sh)
    with s.at(KX,KY,K,LEAN):
        for v in (-58,-20,20,58): s.rect(v-9,-116,18,26,'#f3d27a',r=5); s.rect(v+2,-116,7,26,'#d9a83c',r=3)
        for v in (-52,52): s.rect(-116,v-9,24,18,'#f3d27a',r=5); s.rect(92,v-9,24,18,'#d9a83c',r=5)
        s.rect(-100,-100,200,200,col,r=42); s.path('M100 -20V58a42 42 0 0 1 -42 42H-58a42 42 0 0 1 -38 -24C-40 92 70 84 100 -20Z',dk,opacity=.75); s.path('M-84 -50a36 36 0 0 1 34 -36',stroke=lt,sw=9)
        for sx in (-1,1):
            for j in range(3): X,Y=(-88 if sx<0 else 62),-56+j*39; s.rect(X,Y,26,32,'#2b2150',r=6); s.rect(X+4,Y+5,18,5,'#7d6fc0',r=2.5); s.rect(X+4,Y+14,18,4,'#51458c',r=2)
        s.rect(-56,-68,112,136,'#efeaff',r=22); s.path('M56 -20V46a22 22 0 0 1 -22 22H-34a22 22 0 0 1 -20 -13C-10 66 44 40 56 -20Z','#d3c8f5'); s.path('M-46 -40a16 16 0 0 1 16 -17',stroke='#ffffff',sw=7)
        eye(-28,-14,12,17,(-3,-1)); eye(20,-14,12,17,(-3,-1)); s.path('M-46 -43q13 -8 25 -1M6 -44q13 -8 26 0',stroke=NIGHT,sw=5)
        s.path('M-26 18H18Q16 44 -4 44T-26 18Z','#7a1f4a'); s.path('M-16 36Q-4 27 9 36Q4 44 -4 44T-16 36Z','#ff8fa8'); s.ellipse(-44,12,8,6,'#ff9fb8',opacity=.85); s.ellipse(40,12,9,6,'#ff9fb8',opacity=.85)
        # headphones
        s.path('M-106 -26C-122 -158 122 -158 106 -26',stroke='#0f1d5c',sw=20); s.path('M-104 -34C-112 -146 40 -158 78 -108',stroke='#5b8dff',sw=6)
        s.rect(-130,-44,36,74,'#0f1d5c',r=16); s.rect(-134,-38,26,62,BLUE,r=13); s.rect(94,-44,36,74,'#0f1d5c',r=16); s.rect(108,-38,26,62,darken(BLUE,.2),r=13); s.rect(-129,-28,6,26,'#a9ccff',r=3)
def chiparm(p,b,q): s.path(f'M{f1(p[0])} {f1(p[1])}Q{f1(b[0])} {f1(b[1])} {f1(q[0])} {f1(q[1])}',stroke=darken(PINK,.12),sw=17*K)
compare(FX,FY); window(FX,FY); chiparm(B(-90,16),(760,640),(FX+N4+52,FY+38)); chiparm(B(-90,54),(776,726),(FX+N4+50,FY+N4-22)); chip(PINK,AMBER); hand(FX+N4+44,FY+34,-174,1.22,3); hand(FX+N4+43,FY+N4-26,-178,1.22,3)

# ------------------------------------------------------------------ mixing desk
def desk():
    x0,x1,y0,X0,X1,Y1=1130,1650,776,1060,1680,964; D='#2b2362'
    P=lambda u,v:(x0+(x1-x0)*u+((X0+(X1-X0)*u)-(x0+(x1-x0)*u))*v,y0+(Y1-y0)*v)
    s.poly([(X0-10,1004),(X0-10,Y1),(X1,Y1),(X1,1004)],'#5243b4'); s.poly([(x0,y0-92),(x1,y0-92),(x1,y0),(x0,y0)],'#1c1650'); s.rect(x0-6,y0-98,x1-x0+20,12,'#6d5fd0',r=5)
    s.poly([(x0,y0),(x1,y0),(X1,Y1),(X0,Y1)],D);     n=9; KC=[PINK,AMBER,LIME,'#ffffff','#38c8ff','#ff8a3d','#b98cff']; r=random.Random(4)
    for i in range(n):
        u=(i+.5)/n; col=KC[i%7]
        x=x0+(x1-x0)*u; s.rect(x-17,y0-80,34,72,'#0b0830',r=7); lv=r.randint(3,7)
        for j in range(8): s.rect(x-12,y0-18-j*8.6,24,6,(['#46e07a']*5+['#ffe14d']*2+['#ff4f5e'])[j] if j<lv else '#2a2466',r=2)
        a,b=P(i/n,0),P(i/n,1); s.line(*a,*b,'#1a1448',4) if i else None
        for v,q in ((.14,col),(.36,KC[(i+3)%7])):
            a,b=P(u,v); R1=17+5*v; s.ellipse(a+3,b+7,R1*1.08,R1*.74,'#120d38'); s.ellipse(a,b+3,R1,R1*.70,darken(q,.4)); s.ellipse(a,b-3,R1*.88,R1*.60,q); g=r.uniform(-140,-40); s.line(a,b-3,a+R1*.68*math.cos(rad(g)),b-3+R1*.46*math.sin(rad(g)),NIGHT if lum(q)>.3 else '#ffffff',4.5)
        a,b=P(u,.55),P(u,.92); s.line(*a,*b,'#0b0830',9); q=r.uniform(.58,.86); a=P(u,q); s.poly([(a[0]-17,a[1]-3),(a[0]+17,a[1]-3),(a[0]+19,a[1]+15),(a[0]-19,a[1]+15)],darken(col,.38)); s.poly([(a[0]-16,a[1]-9),(a[0]+16,a[1]-9),(a[0]+18,a[1]+7),(a[0]-18,a[1]+7)],col); s.line(a[0]-14,a[1]-1,a[0]+14,a[1]-1,NIGHT if lum(col)>.3 else '#ffffff',4)
desk(); s.poly([(1050,962),(1062,954),(1680,954),(1680,974),(1050,974)],'#7f70e4'); s.poly([(1050,962),(1062,954),(1680,954),(1680,959),(1056,959)],'#b3a7fa')

def cat(x,y,k=1):
    """a cat that sleeps through all the noise; x,y = middle of its underside"""
    W,WD,G='#fff8ec','#dccbe0','#8f7fb8'
    with s.at(x,y,k):
        s.path('M-58 0C-90 -44 -60 -78 -6 -80C56 -82 104 -48 98 0Z',W); s.path('M98 0C104 -48 56 -82 -6 -80C48 -66 66 -30 40 0Z',WD); s.path('M-34 -76C-22 -82 14 -84 28 -78C24 -50 -16 -44 -34 -76Z',G); s.path('M58 -66C80 -56 98 -36 98 -6C78 -16 62 -40 58 -66Z',darken(G,.15))
        s.path('M94 -8C70 6 10 4 -34 -4',stroke=G,sw=19); s.path('M-30 -5h-6',stroke=W,sw=19)
        s.poly([(-104,-46),(-108,-84),(-78,-66)],W); s.poly([(-100,-50),(-103,-74),(-84,-62)],'#ff9fb8'); s.poly([(-58,-66),(-34,-86),(-32,-50)],G); s.ellipse(-70,-34,42,34,W); s.path('M-70 -68C-44 -70 -28 -52 -28 -32C-44 -36 -62 -48 -70 -68Z',G)
        s.path('M-94 -34q8 7 16 0M-62 -34q8 7 16 0',stroke=NIGHT,sw=4.5); s.poly([(-75,-24),(-65,-24),(-70,-18)],PINK); s.path('M-70 -18q-1 6 -8 5M-70 -18q1 6 8 5',stroke=NIGHT,sw=3); s.ellipse(-96,-20,6,4,'#ff9fb8',opacity=.8); s.ellipse(-46,-20,6,4,'#ff9fb8',opacity=.8)
cat(1486,682,.86)

# ------------------------------------------------------------------ words
def tag2(x,y,text,fill,size=38):
    w=text_w(text,size,700)+48; s.rect(x-w/2+4,y-31+7,w,62,'#2d1470',r=18,opacity=.45); s.rect(x-w/2,y-31,w,62,fill,r=18); s.label(x,y,text,size=size,color=NIGHT if fill!=BLUE else '#ffffff')
tag2(190,951,'Dog',PINK); tag2(444,951,'Alarm',AMBER); tag2(714,951,'Water','#4fb0ff')
for x in (SX+6*U,TX+2*U): s.line(x,SY+8*U+16,x,512,'#0b3b2b',7); s.line(x,SY+8*U+16,x,512,'#eaffb0',3)
LX=1358; w=text_w('Same small window',42,700)+58; s.rect(LX-w/2+6,499+10,w,74,'#06301f',r=26,opacity=.40); s.rect(LX-w/2,499,w,74,LIME,r=26); s.label(LX,536,'Same small window',size=42,color=NIGHT)
s.save('/home/user/sky-book/art/uc-san-diego-dubnov-2.svg')
