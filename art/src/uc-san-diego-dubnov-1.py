import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# An evening ice rink in the woods. Every sound skates hand in hand with its own sentence. Chip sends the bell to its card and holds
# the rain cloud back. A puppy with a new bark skates in and follows a dotted path to the dog's sentence.
s=Scene('uc-san-diego-dubnov-1','lime-pop',title='Every sound skates with its own sentence',
  desc='On an evening ice rink under green northern lights, a bell, a dog and a rain cloud each skate with a card that says what they are, while Chip pushes the bell to its card and holds the rain cloud back.')
c=s.c; R=random.Random(11); rad=math.radians; ID='ucd1-'
PINK,BLUE,AMBER,VIO,LIME='#ff4f79','#2b7fff','#ffb000','#8b5cf6','#c4f53c'
CREAM,INK='#fffdf0',c.ink
FUR,FURD,FURL,EAR='#eda75a','#c9803a','#ffe9c4','#8a4a2a'

# ------------------------------------------------------------------ helpers
@contextlib.contextmanager
def symbol(name):
    """collect a drawing under an id, so that it can be placed twice: once as itself, once as its reflection in the ice"""
    keep=s.out; s.out=[]; yield; body=''.join(s.out); s.out=keep; s.defs.append(f'<g id="{ID}{name}">{body}</g>')
def use(name,x,y,sx=1,sy=None,rot=0,op=None):
    s.raw(f'<use href="#{ID}{name}" transform="translate({f1(x)} {f1(y)})'+(f' rotate({rot})' if rot else '')+f' scale({sx} {sx if sy is None else sy})"'+(f' opacity="{op}"' if op else '')+'/>')
def smooth(pts,close=False):
    """a soft curve through points"""
    n=len(pts); g=lambda i: pts[i%n] if close else pts[max(0,min(n-1,i))]; d=f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if close else n-1):
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        d+=f'C{f1(p1[0]+(p2[0]-p0[0])/6)} {f1(p1[1]+(p2[1]-p0[1])/6)} {f1(p2[0]-(p3[0]-p1[0])/6)} {f1(p2[1]-(p3[1]-p1[1])/6)} {f1(p2[0])} {f1(p2[1])}'
    return d+('Z' if close else '')
def arc(x,y,r,a0,a1,col,sw,ry=None):
    ry=ry or r; p=(x+r*math.cos(rad(a0)),y+ry*math.sin(rad(a0))); q=(x+r*math.cos(rad(a1)),y+ry*math.sin(rad(a1)))
    s.path(f'M{f1(p[0])} {f1(p[1])}A{f1(r)} {f1(ry)} 0 {1 if abs(a1-a0)>180 else 0} {1 if a1>a0 else 0} {f1(q[0])} {f1(q[1])}',stroke=col,sw=sw)
def waves(x,y,mid,col,r0=60,step=24,n=3,half=26,sw=8):
    """sound waves that leave a point in the direction mid (degrees)"""
    for i in range(n): arc(x,y,r0+i*step,mid-half,mid+half,col,sw-i*.8)
def eye(x,y,rx=10,ry=14,look=(0,0)): s.ellipse(x+look[0],y+look[1],rx,ry,NIGHT); s.circle(x+look[0]-rx*.3,y+look[1]-ry*.4,rx*.4,'#ffffff')
def mitt(x,y,col,k=1,rot=0):
    """a mitten; thumb up when rot is 0"""
    with s.at(x,y,k,rot): s.ellipse(-4,-13,8,11,darken(col,.12)); s.circle(0,0,17,col); s.path('M-7 15a17 17 0 0 0 23 -14',stroke=darken(col,.2),sw=5)
def limb(d,col,sw=18): s.path(d,stroke=col,sw=sw)
def skate(x,y,k=1,rot=0,d=1,trim=PINK):
    """a white figure skate. x,y = ankle, toe right (d=1) or left (d=-1). The blade ends 45*k below the ankle"""
    with s.at(x,y,k,rot,flip=d<0):
        s.path('M-13 24V38M25 24V38',stroke='#6f86b5',sw=8); s.path('M-27 42H36Q51 42 52 28',stroke='#4c62a0',sw=9); s.path('M-28 40H36Q49 40 50 28',stroke='#eaf3ff',sw=6)
        s.path('M-19 -30H15Q14 -12 25 -5Q47 1 47 17V24H-23V-8Z','#ffffff'); s.path('M15 -30Q14 -12 25 -5Q47 1 47 17V24H25Q29 7 9 -1Q2 -14 4 -30Z','#d5dcf4')
        s.path('M-1 -13l16 -4M3 -2l15 -6M13 6l12 -8',stroke=trim,sw=4.5); s.rect(-25,16,74,10,trim,r=5); s.rect(-24,-39,44,15,lighten(trim,.25),r=7.5)

# ------------------------------------------------------------------ the characters, each standing on y = 0
def bell():
    A,D,DD,L,LL=AMBER,'#ea8f00','#b96200','#ffcf4d','#fff1b8'
    s.circle(6,-80,27,DD); s.circle(2,-84,24,'#d57c00'); s.path('M-13 -76a16 16 0 0 1 4 -11',stroke=L,sw=6)
    limb('M-46 -100Q-54 -76 -80 -56',D,19); skate(-84,-50,.98,20,trim=A); limb('M50 -100Q72 -78 64 -52',D,19); skate(64,-45,.98,trim=A)
    s.circle(0,-352,24,'none',stroke=DD,sw=15); s.circle(-2,-354,24,'none',stroke=L,sw=9)
    body='M0 -336C-62 -336 -92 -302 -96 -246C-99 -198 -108 -160 -138 -132Q-150 -118 -140 -104Q-134 -96 -118 -96H118Q134 -96 140 -104Q150 -118 138 -132C108 -160 99 -198 96 -246C92 -302 62 -336 0 -336Z'
    s.path(body,s.grad('#ffd04a','#ffb000','#ffa200',angle=20)); s.path('M34 -331C72 -319 93 -290 96 -246C99 -198 108 -160 138 -132Q150 -118 140 -104Q134 -96 118 -96H52C78 -150 80 -262 34 -331Z',D)
    s.path('M-138 -132Q-150 -118 -140 -104Q-134 -96 -118 -96H118Q134 -96 140 -104Q150 -118 138 -132Q0 -104 -138 -132Z',DD,opacity=.55)
    s.path('M-111 -160Q0 -132 111 -160',stroke=LL,sw=9); s.path('M-85 -290Q0 -266 85 -290',stroke=LL,sw=7)
    s.path('M-74 -262Q-78 -214 -92 -182',stroke='#fff7d6',sw=11); s.path('M-60 -308Q-46 -318 -30 -321',stroke='#fff7d6',sw=9)
    eye(-28,-228,11,15,(3,0)); eye(30,-228,11,15,(3,0)); s.path('M-26 -196H32Q30 -160 3 -160T-26 -196Z','#7a1f3a'); s.path('M-14 -170Q3 -184 22 -170Q14 -160 3 -160T-14 -170Z','#ff8fa8'); s.ellipse(-52,-200,12,8,'#ff8a5c',opacity=.8); s.ellipse(56,-200,12,8,'#ff7a4c',opacity=.8)
def card(w,h,col,legs=((-.26,-14,0),(.26,14,0)),look=(-3,0),mouth='smile',lines=2):
    """a sentence card; its words are added later, so that the mirror image in the ice stays free of text"""
    D=darken(col,.2); b=-88; t=b-h
    for (fx,dx,rot) in legs: x=fx*w; limb(f'M{f1(x)} {b-4}Q{f1(x+dx*1.4)} {b+18} {f1(x+dx)} -52',D,19); skate(x+dx,-45,.98,rot,trim=col)
    s.rect(-w/2+10,t+10,w,h,darken(col,.42),r=28); s.rect(-w/2,t,w,h,col,r=28); s.path(f'M{-w/2+9} {t+h*.44}V{t+30}a21 21 0 0 1 21 -21H{w*.05}',stroke=lighten(col,.6),sw=6)
    f=w*.17; s.path(f'M{-w/2+30} {t+16}H{w/2-16-f}L{w/2-16} {t+16+f}V{b-30}a14 14 0 0 1 -14 14H{-w/2+30}a14 14 0 0 1 -14 -14V{t+30}a14 14 0 0 1 14 -14Z',CREAM)
    s.path(f'M{w/2-16-f} {t+16}V{t+16+f-10}a10 10 0 0 0 10 10H{w/2-16}Z',mix(col,'#ffffff',.55)); s.path(f'M{w/2-16} {t+h*.45}V{b-30}a14 14 0 0 1 -14 14H{-w*.1}C{w*.22} {b-30} {w*.42} {t+h*.68} {w/2-16} {t+h*.45}Z',mix(col,CREAM,.80))
    y=t+h*.235; k=w/250
    eye(-24*k-6*k,y,9.5*k,13*k,look); eye(24*k-6*k,y,9.5*k,13*k,look); s.path(f'M{f1(-15*k-6*k)} {f1(y+22*k)}q{f1(15*k)} {f1(15*k)} {f1(30*k)} 0',stroke=NIGHT,sw=6*k); s.ellipse(-48*k-6*k,y+17*k,9*k,6*k,'#ff9fb8',opacity=.9); s.ellipse(48*k-6*k,y+17*k,9*k,6*k,'#ff9fb8',opacity=.9)
    for i in range(lines): yy=t+h*(.69+.25*i); s.line(-w*.36,yy,w*.36,yy,mix(col,CREAM,.5),4)
def cardtext(x,y,k,w,h,l1,l2,size,rot=0):
    t=-88-h
    with s.at(x,y,1,rot): s.label(0,k*(t+h*.565),l1,size=size,color=NIGHT,weight=800); s.label(0,k*(t+h*.815),l2,size=size,color=NIGHT,weight=800)
def drop(x,y,k=1,col=BLUE): s.path(f'M{f1(x)} {f1(y-17*k)}C{f1(x+9*k)} {f1(y-4*k)} {f1(x+11*k)} {f1(y+1*k)} {f1(x+11*k)} {f1(y+6*k)}A{f1(11*k)} {f1(11*k)} 0 1 1 {f1(x-11*k)} {f1(y+6*k)}C{f1(x-11*k)} {f1(y+1*k)} {f1(x-9*k)} {f1(y-4*k)} {f1(x)} {f1(y-17*k)}Z',col); s.ellipse(x-4*k,y+5*k,2.6*k,4.4*k,'#d6e9ff')
def cloud():
    D='#1f63d6'
    limb('M-34 -128Q-46 -92 -50 -56',D,18); skate(-50,-45,.98,-3,trim=BLUE); limb('M38 -128Q56 -96 50 -56',D,18); skate(50,-45,.98,3,trim=BLUE)
    for x,y,k in ((-96,-98,1),(-76,-52,.9),(-14,-96,1),(4,-46,.95),(92,-100,1)): drop(x,y,k)
    s.path('M-104 -122C-150 -122 -154 -184 -108 -192C-114 -246 -54 -268 -24 -242C-2 -290 76 -284 82 -230C132 -232 148 -178 122 -148C116 -130 102 -122 86 -122Z',s.grad('#ffffff','#cfe5ff','#8fc0ff'))
    s.path('M-104 -122C-134 -122 -146 -148 -138 -168C-92 -136 62 -132 128 -190C136 -172 132 -158 122 -148C116 -130 102 -122 86 -122Z','#5b9dff'); s.path('M-92 -206Q-88 -232 -62 -236M4 -254Q18 -264 36 -260',stroke='#ffffff',sw=9)
    eye(-20,-196,10,14,(5,1)); eye(34,-196,10,14,(5,1)); s.path('M-36 -222q12 -9 24 -3M24 -225q12 -6 24 3',stroke=NIGHT,sw=5); s.ellipse(9,-165,9,11,'#7a1f3a'); s.ellipse(-44,-172,11,7,'#ff9fb8',opacity=.9); s.ellipse(60,-172,11,7,'#ff9fb8',opacity=.9)
def doghead(rot=14,fur=FUR,furd=FURD,lt=FURL,ear=EAR,k=1,patch=None):
    """a barking dog's head that looks left; origin = middle of the skull"""
    with s.at(0,0,k,rot):
        s.path('M26 -50C50 -66 66 -46 60 -14L34 -10Z',darken(ear,.3))
        s.circle(4,0,56,fur); s.path('M22 -53A56 56 0 0 1 -6 55C22 40 40 0 22 -53Z',furd,opacity=.6)
        s.path('M-84 22L-14 20L-12 60C-40 68 -70 56 -80 40Z','#7a1f3a'); s.path('M-74 46C-62 34 -34 34 -14 44L-12 60C-34 66 -58 60 -74 46Z','#ff7f9a')
        s.path('M-84 38C-74 66 -38 78 -8 66L-4 44C-28 58 -64 54 -84 38Z',lt)
        s.path('M-30 -26C-62 -26 -106 -22 -116 0C-122 20 -102 28 -78 26C-54 24 -34 34 -10 30L4 -10Z',lt); s.path('M-116 4C-120 20 -102 28 -78 26C-54 24 -34 34 -10 30L-4 16C-40 22 -90 20 -116 4Z',darken(lt,.12))
        if patch: s.path('M-34 -36C-30 -58 0 -62 10 -44C20 -22 0 -4 -16 -8C-30 -12 -36 -22 -34 -36Z',patch)
        s.ellipse(-110,-8,16,12,NIGHT); s.ellipse(-115,-12,5,3.4,'#ffffff',opacity=.85)
        eye(-16,-20,9,13,(-2,0)); s.path('M-32 -44q12 -9 24 -2',stroke=darken(ear,.35),sw=5.5); s.ellipse(14,14,11,7,'#ff9fb8',opacity=.8)
        s.path('M12 -48C46 -62 84 -26 80 24C78 52 52 54 42 34C32 10 6 -6 12 -48Z',ear); s.path('M52 -42C76 -22 82 4 80 24C78 52 52 54 42 34C62 30 66 -10 52 -42Z',darken(ear,.25))
def dog():
    s.path('M50 -126C92 -132 112 -158 104 -192',stroke=FURD,sw=20); s.path('M104 -180V-196',stroke=FURL,sw=20)
    limb('M-22 -100Q-34 -78 -46 -56',FURD,22); skate(-48,-45,.98,-4,-1,trim=PINK); limb('M28 -100Q48 -80 46 -56',FURD,22); skate(46,-45,.98,4,-1,trim=PINK)
    s.path('M-44 -214C-70 -166 -68 -104 -38 -90H44C74 -104 74 -166 46 -214Z',PINK); s.path('M46 -214C74 -166 74 -104 44 -90H8C36 -120 40 -176 20 -214Z',darken(PINK,.22))
    s.path('M-59 -170Q0 -152 63 -170M-61 -134Q0 -116 66 -134',stroke='#ffd7e0',sw=11); s.path('M-42 -90H48',stroke=lighten(PINK,.35),sw=13)
    with s.at(-2,-250): doghead()
    s.path('M-38 -208Q4 -190 44 -208',stroke=lighten(PINK,.35),sw=20)
def puppy():
    W,WD,E='#fffaf0','#dccfe6','#a45a2c'
    limb('M-30 -70Q-52 -58 -78 -46',WD,17); skate(-82,-34,.62,-10,-1,trim=LIME); limb('M44 -72Q56 -56 52 -38',WD,17); skate(52,-28,.62,0,-1,trim=LIME)
    s.path('M66 -96C94 -104 104 -128 92 -152',stroke=W,sw=16); s.path('M94 -142L91 -154',stroke=E,sw=16)
    s.path('M-58 -112C-24 -126 44 -124 72 -100C92 -82 84 -50 58 -48H-34C-64 -50 -76 -90 -58 -112Z',W); s.path('M72 -100C92 -82 84 -50 58 -48H-34C-46 -49 -56 -56 -62 -66C-20 -52 50 -62 72 -100Z',WD); s.path('M10 -121C30 -122 52 -115 66 -104C54 -86 22 -88 10 -121Z',E)
    limb('M-40 -62Q-44 -48 -34 -36',W,18); skate(-34,-28,.62,0,-1,trim=LIME); limb('M62 -64Q84 -56 98 -40',W,18); skate(100,-32,.62,-24,-1,trim=LIME)
    with s.at(-74,-150): doghead(16,W,WD,'#ffffff',E,.86,patch=E)
    s.path('M-92 -104Q-66 -92 -40 -112',stroke='#7ac31a',sw=15)

# ================================================================== the place: a forest rink under northern lights
CX,CY,RX,RY=800,678,900,412
def ice_top(x): return CY-RY*math.sqrt(max(0,1-((x-CX)/RX)**2))
def ice_col(y):
    """colour of the ice at height y (far = pale lime, near = teal)"""
    st=((230,'#d9fbc0'),(430,'#92e9c4'),(720,'#4fcdb8'),(1000,'#1fa39c'))
    for (a,p),(b,q) in zip(st,st[1:]):
        if y<=b: return mix(p,q,max(0,(y-a)/(b-a)))
    return st[-1][1]
s.rect(-2,-2,1604,470,s.grad('#042b30','#05453f','#0d7450','#4dbb58','#b9e964','#e9fa93','#e9fa93'))
s.raw('<g fill="#f4ffe0">'+''.join(f'<circle cx="{f1(R.uniform(0,1600))}" cy="{f1(R.uniform(0,190))}" r="{f1(R.uniform(1.3,3.4))}"/>' for _ in range(110))+'</g>')
def fade(name,stops):
    s.defs.append(f'<linearGradient id="{ID}{name}" x1="0" y1="0" x2="0" y2="1">'+''.join(f'<stop offset="{o}" stop-color="{q}" stop-opacity="{a}"/>' for o,q,a in stops)+'</linearGradient>'); return f'url(#{ID}{name})'
AC=(('#5a49ff',.20),('#8a4dff',.20),('#d94fe0',.20),('#ff5fc0',.20),('#4fd6a8',.24),('#35dd8c',.26),('#55ec76',.30),('#86f65a',.34),('#b4fd55',.40),('#d8ff72',.46),('#f3ffab',.55))
def aurora(f,h,ph,k=1):
    """northern lights as layers of thin colored paper: violet and pink on top, lime below; each layer is a little lower and brighter"""
    X=list(range(-60,1700,88)); n=len(AC)
    for i,(col,op) in enumerate(AC):
        q=1-i/n; top=[(x,f(x)-h*q*(.80+.24*math.sin(x/118+ph+.12*i)+.13*math.sin(x/52+ph*2-.2*i))) for x in X]; low=[(x,f(x)+15*q-2) for x in reversed(X)]
        s.path(smooth(top)+'L'+smooth(low)[1:]+'Z',col,opacity=round(op*k,2))
aurora(lambda x:84+24*math.sin(x/150+1.0),88,2.2,.60)
aurora(lambda x:176-x*.024+42*math.sin(x/205-.4)+8*math.sin(x/84+2),158,.4)
def fir(x,y,h,col,snow=1,n=4):
    """a fir with scalloped branches; lit from the left; snow on every tier"""
    s.rect(x-h*.035,y-h*.12,h*.07,h*.13,'#5a3a2a'); dk=darken(col,.3)
    for i in range(n):
        t0=y-h*.09-(h*.91)*(i/n)*.98; yb=t0; yt=max(y-h,yb-h*(.40-.03*i)); w=h*.27*(1-i/(n+.55)); th=yb-yt; m=4
        L=f'M{f1(x)} {f1(yt)}Q{f1(x-w*.26)} {f1(yt+th*.62)} {f1(x-w)} {f1(yb)}'+''.join(f'q{f1(w/m)} {f1(th*.17)} {f1(2*w/m)} 0' for _ in range(m))+f'Q{f1(x+w*.26)} {f1(yt+th*.62)} {f1(x)} {f1(yt)}Z'
        s.path(L,col); s.path(f'M{f1(x)} {f1(yt)}L{f1(x)} {f1(yb)}'+''.join(f'q{f1(w/m)} {f1(th*.17)} {f1(2*w/m)} 0' for _ in range(m//2))+f'Q{f1(x+w*.26)} {f1(yt+th*.62)} {f1(x)} {f1(yt)}Z',dk)
        if snow:
            a=(x-w*.62,yt+th*.80); s.path(f'M{f1(x)} {f1(yt-2)}Q{f1(x-w*.20)} {f1(yt+th*.50)} {f1(a[0])} {f1(a[1])}q{f1(w*.13)} {f1(th*.13)} {f1(w*.27)} {f1(-th*.05)}q{f1(w*.10)} {f1(th*.16)} {f1(w*.25)} {f1(-th*.02)}q{f1(w*.12)} {f1(th*.08)} {f1(w*.22)} {f1(-th*.10)}q{f1(w*.10)} {f1(th*.02)} {f1(w*.20)} {f1(-th*.08)}Q{f1(x+w*.12)} {f1(yt+th*.36)} {f1(x)} {f1(yt-2)}Z','#eefdee' if snow==1 else snow)
for x,h in ((-10,250),(66,205),(150,236),(236,190),(318,216),(392,172),(470,190),(548,150),(1000,150),(1062,186),(1140,160),(1212,214),(1290,186),(1372,232),(1450,200),(1532,250),(1606,230)): fir(x,ice_top(max(4,min(1596,x)))+6,h,'#0d5a46',snow='#a9e3bf')
def cabin(x,y,k=1):
    with s.at(x,y,k):
        W,WD='#d8643c','#9c3a2c'
        s.rect(58,-150,26,44,'#7a4634'); s.rect(74,-150,10,44,'#5a3024'); s.path('M54 -150h34v-9q-17 -10 -34 0Z','#f4fff0')
        for i,(a,b,r) in enumerate(((74,-172,9),(86,-192,13),(80,-217,17),(98,-243,21))): s.circle(a,b,r,'#d4f5cf',opacity=.75-.12*i)
        s.poly([(40,-104),(136,-104),(136,2),(40,2)],WD); s.poly([(-92,2),(-92,-68),(-26,-132),(40,-68),(40,2)],W)
        for j in range(1,5): s.line(-92,2-j*17,40,2-j*17,darken(W,.24),3); s.line(40,2-j*17,136,2-j*17,darken(WD,.28),3)
        s.rect(-50,-58,36,60,PINK,r=3); s.rect(-24,-58,10,60,darken(PINK,.25)); s.circle(-20,-26,3.4,'#ffe08a')
        for a,b,ww in ((-2,-50,30),(62,-56,52)): s.rect(a-4,b-4,ww+8,40,'#5a2a20',r=3); s.rect(a,b,ww,32,'#ffe569'); s.line(a+ww/2,b,a+ww/2,b+32,'#5a2a20',4); s.line(a,b+16,a+ww,b+16,'#5a2a20',4)
        s.circle(-26,-88,12,'#5a2a20'); s.circle(-26,-88,8,'#ffe569')
        s.path('M-26 -148L52 -74q6 12 -6 12L-26 -128L-98 -62q-12 0 -6 -12Z','#f4fff0'); s.path('M-26 -148H70L150 -92q4 12 -8 12H46L52 -74Z','#c3ecd2'); s.path('M46 -80h96q12 0 8 -12l-6 -4q-20 12 -44 4t-52 6Z','#9fd9bd')
for x,h in ((604,150),(900,150),(955,176)): fir(x,ice_top(x)+4,h,'#0d5a46',snow='#a9e3bf')
cabin(742,ice_top(742)-34,1.12)
for x,h in ((20,330),(112,262),(206,286),(300,232),(500,214),(1096,220),(1262,246),(1420,300),(1514,270),(1590,340)): fir(x,ice_top(max(4,min(1596,x)))+16,h,'#0f7350')

# snow around the rink, then the ice
def ring(dr,bump=0,seed=0,n=60):
    r=random.Random(seed); return [(CX+(RX+dr*1.5)*math.cos(rad(a)),CY+(RY+dr+r.uniform(-bump,bump))*math.sin(rad(a))) for a in [180+180*i/n for i in range(n+1)]]
s.path(smooth(ring(40,9,5))+'V1004H-2Z','#f3ffe9'); s.path(smooth(ring(17,3,6))+'V1004H-2Z','#b4e8cb'); s.path(smooth(ring(6,0,6))+'V1004H-2Z','#168a80')
cp=s.clip(f'<ellipse cx="{CX}" cy="{CY}" rx="{RX}" ry="{RY}"/>'); s.raw(f'<g clip-path="{cp}">')
s.rect(-2,230,1604,774,s.grad('#d9fbc0','#92e9c4','#4fcdb8','#1fa39c'))
RF=fade('rf',((0,'#f2ffb0',.95),(1,'#c8ffd0',0))); 
for x0,x1,y1,sl in ((120,240,560,-60),(330,420,520,-30),(560,720,640,-20),(860,930,560,10),(1010,1150,640,40),(1300,1370,560,60),(1450,1520,520,70)): s.poly([(x0,232),(x1,232),(x1+sl+16,y1),(x0+sl-16,y1)],RF,opacity=.7)
BULB=[PINK,'#ffe95c',BLUE,'#ffffff','#ff8a3d',LIME]; P=[(-30,150),(436,58),(1056,58),(1634,150)]; SPANS=((0,1,46,8,0),(1,2,58,11,2),(2,3,50,10,1))
LIGHTS=[(P[i][0]+(P[j][0]-P[i][0])*(q+.5)/n,BULB[(q+o)%6]) for i,j,_,n,o in SPANS for q in range(n)]
def mark(x,y,rx,a0,a1,sw=4,col=None,op=None):
    ry=rx*.40; p=(x+rx*math.cos(rad(a0)),y+ry*math.sin(rad(a0))); q=(x+rx*math.cos(rad(a1)),y+ry*math.sin(rad(a1)))
    s.path(f'M{f1(p[0])} {f1(p[1])}A{f1(rx)} {f1(ry)} 0 {1 if abs(a1-a0)>180 else 0} {1 if a1>a0 else 0} {f1(q[0])} {f1(q[1])}',stroke=col or lighten(ice_col(y+ry*.5),.55),sw=sw)
for m in ((800,660,640,20,160,5),(800,650,600,200,345,4),(520,470,250,190,330,3),(860,420,300,20,150,3.5),(1080,700,420,-60,40,4),(300,860,330,-30,120,5),(620,930,420,170,275,5),(1240,900,300,60,200,5),(980,560,520,95,170,4),(200,760,260,250,330,4),(1500,700,240,100,230,4)): mark(*m)
# a compass rose under the ice: this rink is a map
with s.at(236,872):
    s.raw('<g transform="scale(1 .42)">'); a,b=lighten(ice_col(880),.42),darken(ice_col(880),.30)
    s.circle(0,0,150,'none',stroke=a,sw=9); s.circle(0,0,128,'none',stroke=b,sw=4)
    for R1,R2,off in ((92,24,45),(142,30,0)):
        for k in range(4):
            t=rad(off+90*k-90); u=t+math.pi/4; v=t-math.pi/4
            s.poly([(0,0),(R1*math.cos(t),R1*math.sin(t)),(R2*math.cos(v),R2*math.sin(v))],a); s.poly([(0,0),(R1*math.cos(t),R1*math.sin(t)),(R2*math.cos(u),R2*math.sin(u))],b)
    s.raw('</g>')
for x,q in LIGHTS: s.ellipse(x,ice_top(x)+44,8,30,q,opacity=.30); s.ellipse(x,ice_top(x)+40,3.5,20,lighten(q,.5),opacity=.6)
# every meaning has its own place on the map
def spot(x,y,r,col):
    q=ice_col(y); s.ellipse(x,y+5,r,r*.40,darken(q,.22)); s.ellipse(x,y,r,r*.40,mix(col,q,.12)); s.ellipse(x,y,r-13,r*.40-7,mix(col,'#ffffff',.86)); s.ellipse(x,y+2,r-22,r*.40-12,mix(col,'#ffffff',.52))
spot(192,676,210,BLUE); spot(1392,542,216,PINK); spot(1004,900,286,AMBER)
s.raw('</g>')

# strings of bulbs
def pole(x,y,h): s.rect(x-6,y-h,12,h,'#6b3f2c',r=4); s.rect(x+1,y-h,5,h,'#4a2a1e',r=2); s.ellipse(x,y,24,8,'#f3ffe9'); s.circle(x,y-h,10,AMBER)
def string(x0,y0,x1,y1,sag,n,off=0):
    f=lambda t:(x0+(x1-x0)*t,y0+(y1-y0)*t+sag*4*t*(1-t)); s.path('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in (f(i/28) for i in range(29))),stroke='#04261f',sw=5)
    for i in range(n):
        a,b=f((i+.5)/n); q=BULB[(i+off)%6]; s.circle(a,b+20,25,q,opacity=.26); s.rect(a-6,b-1,12,11,'#04261f',r=3); s.ellipse(a,b+23,12,15,q); s.ellipse(a-4,b+17,3.4,5.4,'#ffffff',opacity=.85)
for (x,yt) in P[1:3]: pole(x,ice_top(x)-6,ice_top(x)-6-yt)
for i,j,sag,n,o in SPANS: string(*P[i],*P[j],sag,n,o)

# ================================================================== the skaters
for n,f in (('bell',bell),('cloud',cloud),('dog',dog),('pup',puppy),('cbell',lambda:card(256,250,AMBER,((-.26,-16,-4),(.26,22,-10)))),('crain',lambda:card(204,196,BLUE,((-.25,-10,0),(.25,14,-4)),look=(4,0))),('cdog',lambda:card(214,200,PINK,((-.25,-14,0),(.25,14,0)),look=(4,-1)))):
    with symbol(n): f()
def shadow(x,y,r,col=None): s.ellipse(x,y,r,r*.17,darken(ice_col(y),.38) if col is None else col)
def mirror(name,x,y,k,rot=0): use(name,x,y+3,k,-k*.42,rot=-rot,op=.20)
def stand(name,x,y,k,sh=110,col=None,rot=0):
    """mirror image in the ice, flat shadow, then the skater"""
    mirror(name,x,y,k,rot); shadow(x+8*k,y,sh*k,col); use(name,x,y,k,rot=rot)
def hold(p0,b0,p1,b1,j,col,k=1):
    """two partners hold hands at j: arm from p0 bending at b0, arm from p1 bending at b1"""
    arm=darken(col,.14); m0,m1={PINK:('#a5174a','#c42a60'),BLUE:('#143f9e','#1f55c4'),AMBER:('#b04f00','#cf6a00')}[col]
    limb(f'M{p0[0]} {p0[1]}Q{b0[0]} {b0[1]} {j[0]} {j[1]}',arm,18*k); limb(f'M{p1[0]} {p1[1]}Q{b1[0]} {b1[1]} {j[0]+9*k} {j[1]-2*k}',arm,18*k)
    mitt(j[0]+10*k,j[1]-2*k,m1,1.0*k,24); mitt(j[0]-8*k,j[1]+4*k,m0,1.0*k,-24)
def hand(x,y,ang,k=1,spread=0):
    """a white glove; fingers point along ang (degrees, 0 = right)"""
    with s.at(x,y,k,ang):
        for col,g in (('#8fa3cf',2.4),('#ffffff',0)):
            s.raw('<g transform="rotate(34 0 -14)">'); s.ellipse(8,-18,14+g,7.5+g,col); s.raw('</g>')
            for i,dy in enumerate((-12,-3.5,5,13)): s.raw(f'<g transform="rotate({(i-1.5)*spread} 4 {dy})">'); s.rect(6-g,dy-5-g,[25,29,28,23][i]+2*g,10+2*g,col,r=5+g); s.raw('</g>')
            s.circle(0,0,18+g,col)
        s.path('M-7 16a17.500 17.500 0 0 0 20 -5',stroke='#d3d9f0',sw=5)

def far(prop,x,y,col,k=1,size=74,f=False):
    """a small pair in the distance"""
    s.ellipse(x+4*k,y,80*k,9*k,darken(ice_col(y),.26))
    with s.at(x,y,k):
        for dx in (-50,-26,22,50): skate(dx,-17,.38,0,trim=col)
        limb('M-12 -58Q0 -44 14 -56',darken(col,.2),8)
        limb('M-46 -44V-30M-22 -44V-30',darken(col,.2),8); s.prop(prop,-38,-30-size*.46,size,flip=f); s.rect(6,-104,66,72,darken(col,.35),r=10); s.rect(3,-107,66,72,col,r=10); s.rect(9,-101,54,60,CREAM,r=6)
        s.circle(27,-86,3.6,NIGHT); s.circle(45,-86,3.6,NIGHT); s.path('M30 -78q6 6 12 0',stroke=NIGHT,sw=3); s.path('M19 -63H53M19 -51H43',stroke=mix(NIGHT,CREAM,.25),sw=5)
far('rooster',966,338,'#ff7a3d',.80,80,True); far('drum',806,398,VIO,1.06,68)

# back right: the dog and its sentence
EX,EY,EK=1282,534,.84; DX,DY,DK=1492,538,.86; PS=darken(mix(PINK,'#ffffff',.45),.32)
waves(DX-84,DY-238,226,'#ffd0dc',r0=36,step=21,half=30,sw=9)
stand('cdog',EX,EY,EK,112,PS,-3); cardtext(EX,EY,EK,214,200,'A dog','barks.',44,-3)
stand('dog',DX,DY,DK,100,PS,2)
hold((EX+86,EY-138),(EX+100,EY-104),(DX-42,DY-150),(DX-70,DY-116),(EX+116,EY-98),PINK,.88)
# left: the rain and its sentence
GX,GY,GK=108,672,.84; FX,FY,FK=304,680,.82; PS=darken(mix(BLUE,'#ffffff',.45),.34)
stand('crain',GX,GY,GK,108,PS,3); cardtext(GX,GY,GK,204,196,'Rain','falls.',42,3)
stand('cloud',FX,FY,FK,112,PS,-9)
hold((GX+90,GY-118),(GX+100,GY-84),(FX-78,FY-94),(FX-92,FY-70),(FX-92,FY-54),BLUE,.88)

# front: Chip sends the bell to its sentence and holds the rain back
HX,HY,HK=1142,906,.96; BX,BY,BK=866,908,1.0; PS=darken(mix(AMBER,'#ffffff',.40),.30)
stand('cbell',HX,HY,HK,150,PS,-2); cardtext(HX,HY,HK,256,250,'A bell','rings.',60,-2)
KX,KY,K,LEAN=622,712,1.16,8                                      # Chip: middle of the body, scale, lean
def B(lx,ly): a=rad(LEAN); return KX+K*(lx*math.cos(a)-ly*math.sin(a)),KY+K*(lx*math.sin(a)+ly*math.cos(a))
def chipbody():
    col=VIO; dk=darken(col,.25); lt=lighten(col,.3); ar=darken(col,.12)
    a,b=B(-40,92),B(40,92)
    limb(f'M{f1(a[0])} {f1(a[1])}Q{f1(a[0]-26)} {f1(a[1]+22)} {f1(a[0]-56)} {f1(a[1]+38)}',ar,17*K); skate(a[0]-62,a[1]+42,1.12,24,trim=LIME)
    limb(f'M{f1(b[0])} {f1(b[1])}Q{f1(b[0]+24)} {f1(b[1]+22)} {f1(b[0]+18)} {f1(b[1]+42)}',ar,17*K); skate(b[0]+18,908-45*1.12,1.12,0,trim=LIME)
    with s.at(KX,KY,K,LEAN):
        for v in (-58,-20,20,58): s.rect(v-9,-116,18,26,'#f3d27a',r=5)
        for v in (-52,52): s.rect(-116,v-9,24,18,'#f3d27a',r=5); s.rect(92,v-9,24,18,'#d9a83c',r=5)
        s.rect(-100,-100,200,200,col,r=42); s.path('M100 -20V58a42 42 0 0 1 -42 42H-58a42 42 0 0 1 -38 -24C-40 92 70 84 100 -20Z',dk,opacity=.75)
        for sx in (-1,1):
            for j in range(3): X,Y=(-88 if sx<0 else 62),-56+j*39; s.rect(X,Y,26,32,'#2b2150',r=6); s.rect(X+4,Y+5,18,5,'#7d6fc0',r=2.5); s.rect(X+4,Y+14,18,4,'#51458c',r=2)
        s.rect(-56,-68,112,136,'#efeaff',r=22); s.path('M56 -20V46a22 22 0 0 1 -22 22H-34a22 22 0 0 1 -20 -13C-10 66 44 40 56 -20Z','#d3c8f5'); s.path('M-46 -40a16 16 0 0 1 16 -17',stroke='#ffffff',sw=7)
        eye(-20,-14,12,17,(3,0)); eye(27,-14,12,17,(3,0)); s.path('M-36 -42q13 -8 26 -2M16 -45q13 -6 25 3',stroke=NIGHT,sw=5)
        s.path('M-17 16H28Q26 44 5 44T-17 16Z','#7a1f4a'); s.path('M-7 36Q5 26 19 36Q13 44 5 44T-7 36Z','#ff8fa8'); s.ellipse(-39,12,9,6,'#ff9fb8',opacity=.85); s.ellipse(46,12,9,6,'#ff9fb8',opacity=.85)
        # knitted hat
        s.path('M-90 -84C-98 -196 98 -196 90 -84Z',LIME); s.path('M30 -162C78 -148 94 -124 90 -84H52C60 -112 54 -142 30 -162Z','#8fc91e')
        s.path('M-84 -120Q0 -146 84 -120M-66 -146Q0 -166 66 -146',stroke='#ffffff',sw=11); s.rect(-98,-104,196,32,'#ffffff',r=15); s.path('M40 -104H83a15 15 0 0 1 15 15v2a15 15 0 0 1 -15 15H34Q46 -88 40 -104Z','#cfd6f2')
        for v in range(-78,90,26): s.line(v,-97,v,-80,'#b9c2e6',5)
        s.circle(4,-176,27,'#cfd6f2'); s.circle(0,-179,25,'#ffffff')
        # scarf
        s.path('M-99 62Q0 100 99 62L99 84Q92 96 80 98Q0 122 -80 98Q-94 94 -98 84Z',PINK)
        for v in (-72,-24,24,72): s.path(f'M{v-10} {84-abs(v)*.10}L{v-6} {110-abs(v)*.16}L{v+10} {110-abs(v)*.16}L{v+8} {84-abs(v)*.10}Z','#ffd3dd')
def scarftail():
    x,y=B(-88,82); x,y=round(x),round(y); s.path(f'M{x} {y-14}C{x-40} {y-40} {x-66} {y+6} {x-118} {y-22}L{x-108} {y+12}C{x-66} {y+36} {x-34} {y-4} {x+6} {y+14}Z',PINK); s.path(f'M{x-30} {y-20}l-8 32 20 -2 6 -31ZM{x-78} {y-12}l-2 34 20 -8 4 -30Z','#ffd3dd')
    for i in range(4): s.line(x-114+i*3,y-18+i*9,x-134+i*2,y-22+i*10,PINK,5)
def spray(x,y,k=1,d=-1):
    """chips of ice thrown up by a skate"""
    for dx,dy,r in ((14,-6,5),(26,-20,7),(40,-8,6),(48,-28,4.5),(62,-14,5),(74,-26,3.5),(34,-36,3.5)): s.poly([(x+d*dx*k,y+dy*k-r*k),(x+d*dx*k+r*.8*k,y+dy*k),(x+d*dx*k,y+dy*k+r*k),(x+d*dx*k-r*.8*k,y+dy*k)],'#ffffff')
with symbol('chip'): chipbody()
s.raw(f'<use href="#{ID}chip" transform="translate(0 {911*1.42:.1f}) scale(1 -.42)" opacity=".2"/>')
s.ellipse(KX-6,908,150,24,darken(ice_col(908),.36))
stand('bell',BX,BY,BK,140,PS,3)
scarftail(); spray(478,912,1.05); ls=B(-92,-4); lh=(420,556); limb(f'M{f1(ls[0])} {f1(ls[1])}Q{f1(lh[0]+66)} {f1(ls[1]-48)} {f1(lh[0]+6)} {f1(lh[1]+6)}',darken(VIO,.12),17*K)
use('chip',0,0)
hand(lh[0],lh[1],-128,1.42,10)

rs=B(92,10); limb(f'M{f1(rs[0])} {f1(rs[1])}Q{f1(rs[0]+14)} {f1(rs[1]+40)} {BX-108} {BY-172}',darken(VIO,.12),17*K); hand(BX-104,BY-176,-14,1.2,4)
hold((BX+96,BY-206),(BX+128,BY-198),(HX-118,HY-176),(HX-132,HY-156),(BX+136,BY-166),AMBER)
waves(BX+8,BY-214,-122,'#e07f00',r0=142,step=19,half=11,sw=8); waves(BX+8,BY-214,-39,'#e07f00',r0=126,step=17,n=2,half=11,sw=7.5)

# front corners: snow, and the way in for a new sound
with s.at(70,866):
    W,WD='#ffffff','#cfd6f2'
    s.path('M-20 -22C-40 -58 -42 -96 -24 -100C-6 -100 -4 -58 -4 -26Z',W); s.path('M-19 -34C-31 -60 -32 -84 -24 -88C-14 -86 -12 -58 -11 -34Z','#ff9fb8'); s.path('M4 -26C2 -62 12 -98 30 -96C46 -90 34 -50 22 -22Z',WD); s.path('M12 -34C12 -60 20 -84 28 -84C36 -78 28 -52 20 -32Z','#ff8dab')
    s.ellipse(0,4,46,40,W); s.path('M20 -32C44 -20 52 8 40 26C30 42 6 46 -10 43C22 34 36 2 20 -32Z',WD); s.path('M-44 -4C-40 -52 40 -54 46 -6',stroke=BLUE,sw=9); s.ellipse(-44,6,12,17,BLUE); s.ellipse(-47,2,4,8,lighten(BLUE,.5)); s.ellipse(47,6,9,16,darken(BLUE,.2))
    eye(0,0,6,9,(2,0)); eye(28,0,6,9,(2,0)); s.ellipse(17,12,5,4,PINK); s.path('M17 16q-1 8 -9 8M17 16q1 8 9 8',stroke=NIGHT,sw=3.6); s.ellipse(-12,16,7,5,'#ff9fb8',opacity=.8); s.ellipse(37,14,6,5,'#ff9fb8',opacity=.8)
s.path(f'M-2 868Q40 878 78 902Q120 934 150 938Q220 956 262 1004H-2Z','#b7e3cf'); s.path(f'M-2 882Q36 890 70 916Q112 948 144 952Q206 966 240 1004H-2Z','#f3ffe9')
QX,QY,QK=1477,944,.90
mirror('pup',QX,QY,QK)
s.path('M1602 866Q1560 896 1536 924Q1500 958 1462 966Q1420 980 1400 1004H1602Z','#b7e3cf'); s.path('M1602 880Q1566 908 1546 936Q1506 970 1470 978Q1440 986 1424 1004H1602Z','#f3ffe9')
s.ellipse(QX+2,QY,112*QK,18,darken(ice_col(944),.34)); use('pup',QX,QY,QK)
def dots(pts,col,r=6.5,n=9):
    """a dotted path on the ice"""
    L=[]; m=60
    for i in range(m+1):
        u=i/m; a,b,cc,d=pts; v=1-u; L.append((v**3*a[0]+3*v*v*u*b[0]+3*v*u*u*cc[0]+u**3*d[0],v**3*a[1]+3*v*v*u*b[1]+3*v*u*u*cc[1]+u**3*d[1]))
    tot=[0]
    for a,b in zip(L,L[1:]): tot.append(tot[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    for i in range(n):
        q=tot[-1]*i/(n-1); j=max(k for k in range(len(tot)) if tot[k]<=q+1e-6); x,y=L[j]; s.ellipse(x,y,r+3.5,(r+3.5)*.78,'#ffffff'); s.ellipse(x,y,r,r*.78,col)
dots(((1318,736),(1352,692),(1292,668),(1292,606)),PINK,r=7.5,n=6)
with s.at(1292,574,1,-90):
    for q,e in (('#ffffff',9),(PINK,1)): s.poly([(21,0),(-13,-19),(-13,19)],q,q,e)
waves(1385,838,184,'#d9ff6a',r0=52,step=17,half=22,n=3,sw=7.5)
# paw prints in the snow, a hare that listens
for x,y,r in ((1552,974,-40),(1584,960,-30),(1512,990,-45),(1580,990,-35)):
    with s.at(x,y,.8,r): s.ellipse(0,3,8,6.5,'#9fd3bd'); s.circle(-9,-6,3.6,'#9fd3bd'); s.circle(-3,-10,3.6,'#9fd3bd'); s.circle(4,-10,3.6,'#9fd3bd'); s.circle(10,-5,3.6,'#9fd3bd')

# ------------------------------------------------------------------ words
def sign(x,y,text,fill,col,size=38,lh=1.08,pad=24):
    L=text.split('\n'); w=max(text_w(q,size,700) for q in L)+2*pad; h=len(L)*size*lh+pad*1.05; s.rect(x-w/2+4,y-h/2+8,w,h,NIGHT,r=24,opacity=.28); s.rect(x-w/2,y-h/2,w,h,fill,r=24); s.label(x,y,text,size=size,color=col,lh=lh)
def barrow(x0,x1,y,col,edge,sw=17):
    """a thick arrow on the ice from x0 to x1"""
    d=1 if x1>x0 else -1; h=27
    pts=[(x0,y-sw/2),(x1-d*30,y-sw/2),(x1-d*30,y-h),(x1,y),(x1-d*30,y+h),(x1-d*30,y+sw/2),(x0,y+sw/2)]
    s.poly([(a+3,b+7) for a,b in pts],NIGHT,NIGHT,9,opacity=.22); s.poly(pts,edge,edge,13); s.poly(pts,col,col,3)
sign(580,354,'Wrong pair:\napart',NIGHT,'#ffffff'); barrow(552,452,451,BLUE,NIGHT); barrow(608,708,451,AMBER,NIGHT)
sign(1010,424,'True pair:\ncloser',LIME,NIGHT); barrow(914,998,522,AMBER,NIGHT); barrow(1110,1026,522,AMBER,NIGHT)
s.tag(1464,692,'New sound',fill='#ffffff',size=37,color=NIGHT)
s.save('/home/user/sky-book/art/uc-san-diego-dubnov-1.svg')
