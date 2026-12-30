import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A juice bar on the beach at dusk. Every word is a bottle of color. Chip pours them one after another into ONE giant bowl, the memory, and stirs.
# The bowl never grows: old colors fade into the mix, yet the yellow of "beach" still shows. From that mix rise guesses for the next word; the bigger the bubble, the likelier.
# The old cash register in front shows only the last four words, never sees the beach, and guesses "door".
s=Scene('johns-hopkins-khudanpur-2','ocean-deep',title='Words stirred into one bowl of memory',
  desc='At a beach juice bar at dusk Chip pours a bottle of color with the word blue into a giant glass bowl and stirs with an oar. Seven emptied bottles in front read At the beach we opened a big. In the swirl a yellow streak still says beach. A large bubble with an umbrella rises from the bowl, with a small one for door and a tiny one for soup. An old cash register shows only the last four words.')
c=s.c; INK=c.ink; sin,cos,pi,rad=math.sin,math.cos,math.pi,math.radians
YEL,GOLD,GOLDD='#ffd23f','#e0a021','#a9700f'
CREAM,NAVY='#fff8ea','#12285c'
WORDS=[('At','#ff86bd'),('the','#b592ff'),('beach','#ffd83a'),('we','#37d9a8'),('opened','#ff8a4a'),('a','#f0506a'),('big','#43c6f3'),('blue','#2f6bff')]
COL=dict(WORDS)

# ================================================================== helpers
def P2(p): return f'{f1(p[0])} {f1(p[1])}'
def curve(pts,close=True,k=1/6):
    m=len(pts); g=(lambda i:pts[i%m]) if close else (lambda i:pts[max(0,min(m-1,i))]); d=f'M{P2(pts[0])}'
    for i in range(m if close else m-1):
        a,b,q,e=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(q[0]-a[0])*k)} {f1(b[1]+(q[1]-a[1])*k)} {f1(q[0]-(e[0]-b[0])*k)} {f1(q[1]-(e[1]-b[1])*k)} {P2(q)}'
    return d+('Z' if close else '')
def pl(pts,close=True): return 'M'+'L'.join(P2(p) for p in pts)+('Z' if close else '')
def _st(stops): return ''.join(f'<stop offset="{o:.3g}" stop-color="{q}"'+(f' stop-opacity="{a:.3g}"' if a<1 else '')+'/>' for o,q,a in stops)
def lin(stops,x1,y1,x2,y2):
    i=s._id('l'); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}">{_st(stops)}</linearGradient>'); return f'url(#{i})'
def radg(stops,x,y,r):
    i=s._id('r'); s.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}">{_st(stops)}</radialGradient>'); return f'url(#{i})'
@contextlib.contextmanager
def within(d):
    cp=s.clip(d if d[0]=='<' else f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')

# ================================================================== dusk over the sea
HOR=476
s.rect(-2,-2,1604,HOR+4,lin([(0,'#071e54',1),(.34,'#0f4f9c',1),(.62,'#2f97cf',1),(.82,'#8fdbe6',1),(.93,'#ffd9ab',1),(1,'#ff9f86',1)],0,0,0,HOR))
R=random.Random(4)
s.raw('<g fill="#ffffff">'+''.join(f'<circle cx="{f1(R.uniform(0,1600))}" cy="{f1(R.uniform(50,230))}" r="{f1(R.uniform(1.3,3.2))}" opacity="{f1(R.uniform(.5,1))}"/>' for _ in range(60))+'</g>')
MX,MY=196,214
s.circle(MX,MY,150,radg([(0,'#fff3c4',.55),(1,'#fff3c4',0)],MX,MY,150)); s.circle(MX,MY,62,'#fff4cf'); s.path(f'M{MX+20} {MY-58.7}A62 62 0 0 1 {MX-30} {MY+54.3}A78 78 0 0 0 {MX+20} {MY-58.7}Z','#f3dc9c'); s.circle(MX-22,MY-10,11,'#f1dca2'); s.circle(MX+8,MY+24,7,'#ead08c'); s.circle(MX-4,MY-34,6,'#f1dca2')
s.rect(-2,HOR,1604,260,lin([(0,'#2a9cc9',1),(.25,'#157ab4',1),(1,'#0b4a8c',1)],0,HOR,0,700))
d=''; w=''
for k in range(70):
    y=HOR+6+190*(k/70)**1.25; L=R.uniform(20,90)*(.5+k/70); x=R.uniform(0,1600); d+=f'M{f1(x)} {f1(y)}h{f1(L)}'
s.path(d,stroke='#7fd3ea',sw=4,opacity=.5)
for k in range(15):
    y=HOR+8+k*11; L=(26+k*7)*R.uniform(.7,1.1); w+=f'M{f1(MX-L/2+R.uniform(-8,8))} {f1(y)}h{f1(L)}'
s.path(w,stroke='#ffe9b8',sw=6,opacity=.9)
# sand
s.path('M-2 640C200 612 420 640 700 622S1300 610 1604 640V1004H-2Z','#d9a06c'); s.path('M-2 640C200 612 420 640 700 622S1300 610 1604 640',stroke='#bfeaf2',sw=8); s.path('M-2 668C240 640 460 672 760 652S1340 644 1604 668V1004H-2Z','#eebf87')

# ================================================================== the bowl: one mix, seen from above and through the glass
CX,CY,RX,RY=640,404,286,60; DEP=360
Wv=lambda v: 92+(RX-92)*math.sqrt(max(0,1-v**2.5))
Yv=lambda v: CY+DEP*v
Ev=lambda v: RY/RX*(1+.10*v)
def body(v,phi): W=Wv(v); return CX+W*sin(phi),Yv(v)+W*Ev(v)*cos(phi)          # phi 0 = front, positive = right
def surf(r,phi): return CX+RX*r*sin(phi),CY+RY*r*cos(phi)
BASE='#6d56e8'
# arms of the whirl: (color, width in degrees). The newest word is strongest, older ones are pale; only "beach" still stands out
ARMS=[('#2f6bff',46),('#4a63f4',11),('#47c1f4',26),(BASE,9),('#d768c6',11),(lighten(BASE,.12),9),('#f0a3b8',16),(BASE,13),('#ffd83a',31),(BASE,13),('#7fd3d6',17),(lighten(BASE,.10),13),('#b9a6ff',16),(BASE,12),('#e6b3f3',13),(lighten(BASE,.07),30),(BASE,22),(lighten(BASE,.09),28),(BASE,24)]
TW,TS=rad(232),rad(300)
def arms(off):
    a=off; out=[]
    for q,w in ARMS: out.append((q,rad(a),rad(a+w))); a+=w
    return out
def draw_body(off):
    n=70; H=pi/2
    for q,a,b in arms(off):
        for turn_ in range(-2,3):
            run=[]
            for i in range(n+1):
                v=1-(1-i/n)**1.8; tw=-TW*v**.92; p0,p1=a+tw+turn_*2*pi,b+tw+turn_*2*pi; vis=p1>-H and p0<H
                if vis: run.append((v,max(-H,p0),min(H,p1)))
                if (not vis or i==n) and len(run)>1:
                    pts=[body(v_,x) for v_,x,_ in run]+[body(v_,y) for v_,_,y in run[::-1]]; s.path(pl(pts),q,q,1.2)
                if not vis: run=[]
def draw_surface(off):
    n=34
    for q,a,b in arms(off):
        L=[surf((1-i/n)**1.25,a+TS*(1-(1-i/n)**1.25)**.8) for i in range(n+1)]; M=[surf((1-i/n)**1.25,b+TS*(1-(1-i/n)**1.25)**.8) for i in range(n+1)]
        rim=[surf(1,b+(a-b)*k/8) for k in range(9)]; q2=lighten(q,.16); s.path(curve(L,False)+'L'+curve(M[::-1],False)[1:]+'L'+curve(rim,False)[1:]+'Z',q2,q2,1.2)
OFF=-20

glow=radg([(0,'#c9b2ff',.85),(.55,'#8f7bff',.38),(1,'#8f7bff',0)],CX,560,470); s.circle(CX,560,470,glow)
def boat(x,y,k):
    with s.at(x,y,k):
        s.path('M-60 26h120',stroke='#7fd3ea',sw=5,opacity=.7); s.path('M-46 0H50L34 22H-32Z','#ff8552'); s.path('M8 0H50L34 22H2Z','#c9582a'); s.line(0,0,0,-92,'#fff3dc',5); s.path('M-5 -90V-8H-50Q-16 -40 -5 -90Z','#fff8ea'); s.path('M6 -82Q40 -44 44 -8H6Z','#ffd83a')
boat(1040,512,.86)
# ================================================================== people on the beach open the umbrella that the sentence is about
def parasol(x,y,k,a,pole=215):
    with s.at(x,y,k,a):
        s.line(0,-128,0,pole,'#fff3dc',11); s.line(3,-10,3,pole,'#d9b98c',4)
        xs=(-150,-75,0,75,150); top=(0,-134)
        s.path('M-150 0Q-140 -122 0 -134Q140 -122 150 0Q112 -24 75 0Q37 -24 0 0Q-37 -24 -75 0Q-112 -24 -150 0Z','#2f6bff')
        s.path('M-75 0Q-62 -100 0 -134Q0 -60 0 0Q-37 -24 -75 0Z','#f2f8ff'); s.path('M75 0Q62 -100 0 -134Q134 -118 150 0Q112 -24 75 0Z','#d5e4ff')
        s.path('M0 0Q0 -60 0 -134Q62 -100 75 0Q37 -24 0 0Z','#1f4fd0'); s.path('M-132 -34Q-112 -92 -58 -114',stroke='#8fb4ff',sw=7); s.circle(0,-138,8,YEL)
def person(x,y,k,skin,hair,top,low,pose,flip=False,bun=False):
    """a small figure; x,y = feet"""
    sk2=darken(skin,.2)
    with s.at(x,y,k,0,flip):
        s.ellipse(4,2,34,7,NIGHT,opacity=.22)
        for q in (-11,11): s.rect(q-8,-58,16,58,skin if q<0 else sk2,r=8); s.ellipse(q+3,-3,13,6,'#ff8552')
        s.path('M-24 -84H24L28 -46Q0 -38 -28 -46Z',low); s.path('M6 -84H24L28 -46Q18 -42 8 -41Z',darken(low,.22))
        s.path('M-25 -146Q0 -158 25 -146L23 -78H-23Z',top); s.path('M8 -152Q18 -151 25 -146L23 -78H6Z',darken(top,.2)); s.rect(-7,-164,14,18,sk2)
        if bun: s.circle(-20,-212,14,hair)
        s.circle(0,-186,27,hair); s.circle(3,-181,23,skin); s.path('M-22 -186Q-14 -212 8 -206Q26 -200 26 -184Q8 -186 0 -198Q-8 -186 -22 -186Z',hair)
        s.circle(9,-181,3.4,NIGHT); s.circle(-6,-181,3.4,NIGHT); s.path('M-5 -172q7 8 14 0',stroke='#7a1240',sw=3.4)
        for (ax,ay,bx,by) in pose: s.path(f'M{ax} -138Q{(ax+bx)/2+(12 if bx>ax else -12)} {(-138+by)/2+16} {bx} {by}',stroke=skin if ax<0 else sk2,sw=13); s.circle(bx,by,8.5,skin)
parasol(182,520,1.02,-7)
person(118,742,.96,'#8d5a3b','#2b1a24','#ffd23f','#e8446a',((21,0,73,-176),(-21,0,79,-121)),bun=True)
person(272,744,.72,'#e0a47c','#7a3b1e','#3ae0b0','#ff8552',((-22,0,-46,-212),(22,0,46,-214)))

# ================================================================== the hut
def bamboo(x,y0,y1,w,col='#d9a04e'):
    s.rect(x,y0,w,y1-y0,col); s.rect(x+w*.62,y0,w*.38,y1-y0,darken(col,.24)); s.rect(x+w*.16,y0,w*.12,y1-y0,lighten(col,.38))
    for y in range(int(y0)+70,int(y1),150): s.rect(x-3,y,w+6,9,darken(col,.34),r=4); s.rect(x-3,y-4,w+6,6,lighten(col,.25),r=3)
bamboo(-8,-10,760,38); bamboo(1568,-10,760,40)
def thatch(y,h,col,seed,step=17):
    r=random.Random(seed); d=''; x=-20
    while x<1620: k=h*r.uniform(.62,1); w=step*r.uniform(1.2,2.0); d+=f'M{f1(x)} -10L{f1(x+w)} -10L{f1(x+w*.5+r.uniform(-7,7))} {f1(y+k)}Z'; x+=step*.62
    s.path(d,col)
thatch(24,58,'#a86b2c',1); thatch(8,50,'#d3933f',2); thatch(-6,42,'#f2c06a',3)

# ================================================================== Chip behind the bowl
KX,KY,KS=640,216,230; CHIP='#ff8552'
def straw_hat(x,y,z):
    with s.at(x,y,z/200,-3):
        s.ellipse(0,-94,158,27,'#c98a3a'); s.ellipse(0,-99,158,26,'#ffdf94'); s.path('M-80 -100C-84 -182 84 -182 80 -100Q0 -82 -80 -100Z','#ffdf94'); s.path('M28 -160C64 -150 82 -130 80 -100Q58 -94 30 -92C46 -112 46 -140 28 -160Z','#e8b45e')
        s.path('M-81 -112Q0 -92 81 -112L80 -98Q0 -78 -80 -98Z','#e8446a'); s.path('M-128 -108Q-60 -122 -84 -122',stroke='#fff2c8',sw=6); s.path('M-58 -128C-54 -146 -40 -154 -22 -158',stroke='#fff6d8',sw=8)
        for k in range(5): a=rad(72*k-90); s.circle(-56+13*cos(a),-102+13*sin(a),11,'#ffffff')
        s.circle(-56,-102,8,YEL)
def oar():
    s.line(395,44,572,408,'#8a5426',19); s.line(392,44,569,408,'#f3bd77',13); s.path('M392 44L569 408',stroke='#ffe0ac',sw=3)
    with s.at(394,46,1,-26): s.rect(-28,-12,56,20,'#8a5426',r=10); s.rect(-28,-15,56,18,'#f3bd77',r=9)
def fingers(x,y,a,k=1.0,n=4,L=36,thumb=0):
    """gloved fingers closed round something; they lie along the local x axis, side by side along y"""
    with s.at(x,y,k,a):
        u=lambda i:(i-(n-1)/2)*11.4
        if thumb: s.raw(f'<g transform="translate({-L*.16*thumb} {u(0)-6}) rotate({-6*thumb})">'); s.rect(-6,-22,14,34,'#c4bae4',r=7); s.rect(-7.5,-23,14,34,'#ffffff',r=7); s.raw('</g>')
        for i in range(n): s.rect(-L/2+2,u(i)-4.6,L,12.6,'#c4bae4',r=6.3)
        for i in range(n): s.rect(-L/2,u(i)-6.6,L,12.6,'#ffffff',r=6.3)
        s.path(''.join(f'M{f1(-L/2+5)} {f1(u(i)+5.7)}H{f1(L/2-6)}' for i in range(n-1)),stroke='#c4bae4',sw=2.6)
def bottle_path(w,h,kind=0):
    W=w/2; n=max(12,w*.15) if kind!=1 else max(12,w*.13); sh,nk=(-.62*h,-.80*h) if kind==0 else ((-.42*h,-.76*h) if kind==1 else (-.66*h,-.76*h))
    if kind==1: return f'M{f1(-W*.62)} 0H{f1(W*.62)}C{f1(W*1.12)} {f1(-.10*h)} {f1(W*1.16)} {f1(-.50*h)} {f1(W*.62)} {f1(-.62*h)}Q{f1(n)} {f1(-.67*h)} {f1(n)} {f1(nk)}V{f1(-h)}H{f1(-n)}V{f1(nk)}Q{f1(-n)} {f1(-.67*h)} {f1(-W*.62)} {f1(-.62*h)}C{f1(-W*1.16)} {f1(-.50*h)} {f1(-W*1.12)} {f1(-.10*h)} {f1(-W*.62)} 0Z',n
    r=12 if kind==0 else 7
    return f'M{f1(-W)} {-r}Q{f1(-W)} 0 {f1(-W+r)} 0H{f1(W-r)}Q{f1(W)} 0 {f1(W)} {-r}V{f1(sh)}C{f1(W)} {f1(sh-.12*h)} {f1(n)} {f1(nk+.08*h)} {f1(n)} {f1(nk)}V{f1(-h)}H{f1(-n)}V{f1(nk)}C{f1(-n)} {f1(nk+.08*h)} {f1(-W)} {f1(sh-.12*h)} {f1(-W)} {f1(sh)}Z',n
def bottle(x,y,w,h,t,kind=0,size=40):
    """an emptied bottle: tinted glass, a last bit of color, a label"""
    col=COL[t]; d,n=bottle_path(w,h,kind); W=w/2
    s.ellipse(x+5,y+1,W*1.08,9,NIGHT,opacity=.28)
    with s.at(x,y):
        s.path(d,mix(col,'#ffffff',.45),opacity=.55)
        with within(d):
            s.rect(-W-4,-h*.15,w+8,h*.2,col); s.ellipse(0,-h*.15,W*1.02,6,lighten(col,.35)); s.rect(W*.50,-h,W*.7,h,darken(col,.35),opacity=.28); s.rect(-W*.80,-h*.95,W*.20,h*.9,'#ffffff',opacity=.55)
        s.path(d,stroke=lighten(col,.25),sw=4.5); s.rect(-n-5,-h-5,2*n+10,12,lighten(col,.3),r=5)
        lh=size*1.36; ly=-h*.36; lw=w*(1.0 if kind!=1 else 1.06); s.rect(-lw/2,ly-lh/2,lw,lh,CREAM,r=5); s.rect(-lw/2,ly+lh/2-8,lw,8,col,r=3); s.rect(lw/2-lw*.13,ly-lh/2,lw*.13,lh,'#d8cfe4',opacity=.6)
        s.label(0,ly-2,t,size=size,color=NAVY,weight=800)
def pour(x,y,L,w,a=-30):
    """the last bottle, tipped: mouth at x,y; axis runs up to the right"""
    d,n=bottle_path(w,L,0); W=w/2; col=COL['blue']
    with s.at(x,y,1,-90+a):                         # local origin: the mouth; bottle hangs from there
        s.raw(f'<g transform="translate(0 {L})">'); s.path(d,'#a9c4ff')
        with within(d):
            s.raw(f'<g transform="translate(0 {-L}) rotate({90-a})">'); s.rect(-60,-58,400,300,col); s.rect(-60,-58,400,9,lighten(col,.4)); s.raw('</g>')
            s.rect(-W,-L,W*.42,L,'#0d2f9c',opacity=.35); s.rect(W*.62,-L*.95,W*.2,L*.9,'#ffffff',opacity=.55)
        s.path(d,stroke='#d6e4ff',sw=4.5); s.rect(-n-5,-L-6,2*n+10,12,'#d6e4ff',r=5)
        s.raw(f'<g transform="translate(0 {f1(-L*.34)}) rotate(90)">'); s.rect(-54,-31,108,62,CREAM,r=6); s.rect(-54,22,108,9,col,r=3); s.label(0,-3,'blue',size=46,color=NAVY,weight=800); s.raw('</g></g>')
# string of bulbs under the roof
def bulbs(x0,y0,x1,y1,sag,n,seed=0):
    f=lambda u:(x0+(x1-x0)*u,y0+(y1-y0)*u+sag*4*u*(1-u)); s.path(pl([f(i/30) for i in range(31)],False),stroke='#0a1c46',sw=4)
    for i in range(n):
        x,y=f((i+.5)/n); q=['#ffd83a','#ff86bd','#5fe6c0','#ff9a5c','#8fd8ff'][(i+seed)%5]; s.circle(x,y+17,25,q,opacity=.20); s.rect(x-5,y-1,10,9,'#0a1c46',r=2); s.ellipse(x,y+18,9.5,12,q); s.ellipse(x-3,y+14,2.6,4.5,'#ffffff',opacity=.85)
bulbs(20,66,520,58,26,7); bulbs(760,58,1580,66,24,11,2)
s.chip(KX,KY,KS,pose='stand',mood='joy',color=CHIP,arms=False,shadow=False,look=(5,-4))
s.arm(KX-.47*KS,KY+.10*KS,462,336,484,232,KS,CHIP); s.arm(KX+.47*KS,KY+.04*KS,822,132,897,158,KS,CHIP)
straw_hat(KX,KY,KS)

# ================================================================== the counter
TOP=748
s.rect(-2,TOP,1604,260,lin([(0,'#f0a867',1),(.5,'#d9824a',1),(1,'#c26a3a',1)],0,TOP,0,910)); s.rect(-2,TOP,1604,7,'#ffd09a'); s.path('M-2 800H1604M-2 858H1604',stroke='#b8623a',sw=4)
s.ellipse(CX,806,430,52,radg([(0,'#ffe3b8',.9),(1,'#ffe3b8',0)],CX,806,430))
s.rect(-2,912,1604,90,'#8a4428'); s.rect(-2,912,1604,16,'#ffc78a'); s.rect(-2,928,1604,8,'#6b3020')
for i in range(27): x=-6+i*60; s.rect(x+2,936,56,70,'#d79a4c' if i%2 else '#c98a40',r=4); s.rect(x+40,936,18,70,'#a86c2c',r=4); s.rect(x+10,940,7,60,'#f3c887',r=3)

def flower(x,y,r,col,mid=YEL):
    for k in range(5): a=rad(72*k-90); s.circle(x+r*.62*cos(a),y+r*.62*sin(a),r*.50,col)
    s.circle(x,y,r*.34,mid)
def leaf(x,y,L,a,col='#1fa67c'):
    with s.at(x,y,1,a): s.path(f'M0 0Q{f1(L*.5)} {f1(-L*.34)} {L} 0Q{f1(L*.5)} {f1(L*.34)} 0 0Z',col); s.path(f'M3 0H{f1(L*.8)}',stroke=lighten(col,.35),sw=2.5)
def garland(x0,x1,y,sag,n,cols):
    f=lambda u:(x0+(x1-x0)*u,y+sag*4*u*(1-u)); s.path(pl([f(i/20) for i in range(21)],False),stroke='#12805f',sw=5)
    for i in range(1,n): x_,y_=f(i/n); leaf(x_,y_,24,-150+i*20); leaf(x_,y_,24,30-i*12); 
    for i in range(1,n): x_,y_=f(i/n); flower(x_,y_,15 if i%2 else 12,cols[i%len(cols)],YEL if cols[i%len(cols)]!='#ffd83a' else '#e8446a')
for i in range(4): garland(-10+i*405,395+i*405,934,30,9,['#ffffff','#ff86bd','#ffd83a','#ff8a4a'])

# ================================================================== the glass
s.ellipse(CX+10,806,190,20,NIGHT,opacity=.30)
s.path(f'M{CX-70} 770Q{CX-60} 792 {CX-128} 800Q{CX-134} 812 {CX} 814Q{CX+134} 812 {CX+128} 800Q{CX+60} 792 {CX+70} 770Z','#bcd0ff'); s.path(f'M{CX+10} 770H{CX+70}Q{CX+60} 792 {CX+128} 800Q{CX+134} 812 {CX} 814Q{CX+60} 800 {CX+10} 770Z','#8fa6ee')
def low(x): return max(Yv(v)+Wv(v)*Ev(v)*math.sqrt(max(0,1-(x/Wv(v))**2)) for v in (.5+i/240 for i in range(121)) if Wv(v)>=abs(x))
SIDE=[(CX-Wv(v),Yv(v)) for v in (i/20 for i in range(11))]; X5=Wv(.5); SIL=SIDE+[(CX+x,low(x)) for x in (X5*q for q in (-.985,-.95,-.88,-.8,-.7,-.6,-.48,-.35,-.2,0,.2,.35,.48,.6,.7,.8,.88,.95,.985))]+[(2*CX-x,y) for x,y in SIDE[::-1]]
def grow(P,d):
    out=[]
    for i,(x,y) in enumerate(P): a,b=P[max(0,i-1)],P[min(len(P)-1,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; q=math.hypot(dx,dy) or 1; out.append((x-dy/q*d,y+dx/q*d))
    return out
OUT=[(CX-RX-14,372)]+grow(SIL,13)[1:-1]+[(CX+RX+14,372)]
s.path(curve(OUT,False)+f'A{RX+14} 62 0 0 1 {CX-RX-14} 372Z','#dfe9ff',opacity=.30)
INNER=curve(SIL,False)
s.path(f'M{CX-RX-14} 372A{RX+14} 62 0 0 1 {CX+RX+14} 372L{CX+RX} {CY}A{RX} {RY} 0 0 0 {CX-RX} {CY}Z','#e6efff',opacity=.30); s.path(f'M{CX-RX-14} 372A{RX+14} 62 0 0 1 {CX+RX+14} 372',stroke='#eaf2ff',sw=6,opacity=.95)
with within(INNER+f'A{RX} {RY} 0 0 0 {CX-RX} {CY}Z'):
    s.rect(300,340,680,500,BASE); draw_body(OFF)
    s.path(f'M{CX+RX+20} 380V800H{CX+30}C{CX+150} 740 {CX+232} 600 {CX+240} 440Z','#2a1a8a',opacity=.22)
draw_surface(OFF); s.path(f'M{CX-RX} {CY}A{RX} {RY} 0 0 0 {CX+RX} {CY}',stroke='#d9ccff',sw=5,opacity=.9)
# stirring: the oar stands in the mix, ripples run round it
s.path('M520 408a50 13 0 0 0 100 2',stroke='#ffffff',sw=5,opacity=.8); s.circle(482,233,22,'#ffffff'); oar(); fingers(485,229,-26,1.05,4,36,1)
# pouring: the last word goes in
PX,PY=822,284
s.path(f'M{PX-12} {PY-6}C{PX-26} {PY+24} {PX-20} {PY+60} {PX-18} 392H{PX+6}C{PX+4} {PY+60} {PX+2} {PY+30} {PX+12} {PY+8}Z','#2f6bff'); s.path(f'M{PX-10} {PY+8}C{PX-16} {PY+34} {PX-13} {PY+66} {PX-12} 388',stroke='#9dbcff',sw=5)
s.ellipse(PX-6,392,42,10,'#8fb0ff'); s.ellipse(PX-6,392,27,6.5,'#2f6bff')
for x,y,r in ((PX-50,372,6),(PX+34,366,7),(PX-30,352,4)): s.circle(x,y,r,'#5f8dff')
s.circle(890,152,23,'#ffffff'); pour(PX,PY,196,90,-38); fingers(897,162,52,1.05,4,27)
s.path(curve(OUT,False),stroke='#eaf2ff',sw=6,opacity=.95)
s.path(f'M{CX-RX-14} 372A{RX+14} 62 0 0 0 {CX+RX+14} 372',stroke='#f4f8ff',sw=9)
s.path(f'M{CX-262} 478C{CX-256} 566 {CX-224} 652 {CX-178} 706',stroke='#ffffff',sw=15,opacity=.75); s.path(f'M{CX-150} 730l12 8',stroke='#ffffff',sw=15,opacity=.75)

def slice_(x,y,r,a):
    with s.at(x,y,1,a):
        s.circle(3,5,r,'#c9582a'); s.circle(0,0,r,'#ff8a3a'); s.circle(0,0,r*.86,'#fff0cf'); d=''
        for k in range(8): a0,a1=rad(45*k+4),rad(45*k+41); d+=f'M{f1(r*.12*cos((a0+a1)/2))} {f1(r*.12*sin((a0+a1)/2))}L{f1(r*.76*cos(a0))} {f1(r*.76*sin(a0))}A{f1(r*.76)} {f1(r*.76)} 0 0 1 {f1(r*.76*cos(a1))} {f1(r*.76*sin(a1))}Z'
        s.path(d,'#ffa94d','#ffa94d',3); s.path(f'M{f1(-r*.9)} {f1(-r*.2)}A{f1(r*.93)} {f1(r*.93)} 0 0 1 {f1(-r*.35)} {f1(-r*.86)}',stroke='#ffd0a0',sw=4)
slice_(934,398,47,14)
# the word that still shows: find where the yellow arm crosses the front
_o=OFF; 
for q,w in ARMS:
    if q==COL['beach']: break
    _o+=w
_f=rad(_o+15.5); vb=[]
for k in range(-2,3):
    x=(_f+2*pi*k)/TW
    if x>0:
        v=x**(1/.92)
        if v<1: vb.append(v)
vb=max(vb); g=lambda v: body(v,_f-TW*v**.92+2*pi*round((TW*vb**.92-_f)/(2*pi))); vb-=.035; q0,q1,q2=g(vb-.035),g(vb),g(vb+.035); ab=math.degrees(math.atan2(q0[1]-q2[1],q0[0]-q2[0]))
s.raw(f'<g transform="translate({f1(q1[0])} {f1(q1[1])}) rotate({f1(ab)})">'); s.label(0,-3,'beach',size=43,color=NAVY,weight=800,halo=COL['beach']); s.raw('</g>')
def spark(x,y,r,col='#ffffff'): e=r*.24; s.path(f'M{f1(x)} {f1(y-r)}L{f1(x+e)} {f1(y-e)}L{f1(x+r)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+r)}L{f1(x-e)} {f1(y+e)}L{f1(x-r)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col)
spark(770,602,17); spark(585,692,13); spark(747,583,8)
# name on the glass
with s.at(500,528,1,-9): s.rect(-136+4,-34+7,272,68,NIGHT,r=12,opacity=.25); s.rect(-136,-34,272,68,CREAM,r=12); s.rect(-129,-27,258,54,'none',r=8,stroke='#ff8a4a',sw=4); s.label(0,0,'One memory',size=42,color=NAVY,weight=800)

# ================================================================== guesses for the next word: the bigger, the likelier
def bubble(x,y,r):
    s.circle(x,y,r*1.10,'#dff2ff',opacity=.18); s.circle(x,y,r,radg([(0,'#f6fcff',1),(.62,'#dff3ff',1),(.88,'#a9dcfb',1),(1,'#7cc3f2',1)],x-r*.12,y-r*.14,r*1.16)); s.circle(x,y,r,'none',stroke='#ffffff',sw=max(4,r*.045))
    s.path(f'M{f1(x-r*.80)} {f1(y-r*.12)}A{f1(r*.81)} {f1(r*.81)} 0 0 1 {f1(x-r*.30)} {f1(y-r*.75)}',stroke='#ffffff',sw=max(4,r*.09)); s.circle(x-r*.10,y-r*.82,max(3,r*.045),'#ffffff'); s.path(f'M{f1(x+r*.66)} {f1(y+r*.46)}A{f1(r*.81)} {f1(r*.81)} 0 0 1 {f1(x+r*.34)} {f1(y+r*.73)}',stroke='#ffffff',sw=max(3,r*.06),opacity=.8)
for x,y,r in ((884,342,9),(928,318,14),(972,282,11),(1004,322,19)): bubble(x,y,r)
UX,UY,UR=1180,240,148
bubble(UX,UY,UR); parasol(UX-3,UY+2,.66,9,74); s.label(UX,UY+88,'umbrella',size=50,color=NAVY,weight=800)
DX,DY,DR=1402,158,84
bubble(DX,DY,DR)
with s.at(DX,DY-16): s.rect(-25,-44,50,78,'#1c3f9c',r=5); s.rect(-20,-39,40,73,'#2f6bff',r=3); s.rect(-14,-32,28,24,'#7fa6ff',r=3); s.rect(-14,-2,28,28,'#7fa6ff',r=3); s.circle(13,-4,4,YEL); s.rect(-31,32,62,7,'#1c3f9c',r=3)
s.label(DX,DY+45,'door',size=37,color=NAVY,weight=800)
SX,SY,SR=1490,306,58
bubble(SX,SY,SR); s.path(f'M{SX-26} {SY-14}H{SX+26}Q{SX+24} {SY+10} {SX+8} {SY+10}H{SX-8}Q{SX-24} {SY+10} {SX-26} {SY-14}Z','#2f6bff'); s.ellipse(SX,SY-14,26,6,'#8fb4ff'); s.path(f'M{SX-8} {SY-24}q-6 -7 0 -14M{SX+8} {SY-24}q-6 -7 0 -14',stroke='#5f8dff',sw=4)
s.label(SX,SY+26,'soup',size=31,color=NAVY,weight=800)
with s.at(1130,96,1,-5): s.tag(0,0,'Next word?',fill='#ffd83a',size=42,color=NAVY)

# ================================================================== the old counting machine
def register(x,y):
    RC,RD,RL='#d8344f','#98203f','#ff8791'
    s.ellipse(x+8,y+2,226,16,NIGHT,opacity=.32)
    with s.at(x,y):
        # crank
        s.rect(160,-214,62,18,GOLD,r=6); s.rect(208,-276,18,80,GOLD,r=7); s.rect(217,-276,9,80,GOLDD,r=4); s.circle(217,-284,19,'#3a2030'); s.circle(211,-290,6,'#8a5a72')
        # its own guess
        with s.at(138,-446,1,7): s.path('M-62 60V-44l12.4 -10l12.4 10l12.4 -10l12.4 10l12.4 -10l12.4 10l12.4 -10l12.4 10l12.4 -10l12.4 10V60Z','#d8cfe4'); s.path('M-66 60V-48l12.4 -10l12.4 10l12.4 -10l12.4 10l12.4 -10l12.4 10l12.4 -10l12.4 10l12.4 -10l12.4 10V60Z','#fffdf6'); s.label(-4,-10,'door?',size=42,color='#b3142c',weight=800)
        # body
        s.path('M-186 -84C-186 -180 -176 -260 -160 -306Q-154 -330 -134 -330H134Q154 -330 160 -306C176 -260 186 -180 186 -84Z',RC); s.path('M84 -330H134Q154 -330 160 -306C176 -260 186 -180 186 -84H112C122 -180 112 -262 84 -330Z',RD); s.path('M-166 -112C-164 -190 -156 -250 -144 -292',stroke=RL,sw=9)
        s.path('M-134 -282H134L150 -112H-150Z','#7a1834'); s.path('M-134 -282H134L136 -268H-136Z','#5a1028')
        for j in range(3):
            for i in range(5):
                u=(i-2)*(50+j*3.4); v=-246+j*54; k=1+j*.07; s.ellipse(u+3,v+9,20*k,17*k,'#3f0a1e'); s.ellipse(u,v+4,20*k,17*k,GOLDD); s.ellipse(u,v,20*k,17*k,GOLD); s.ellipse(u,v-1,15.5*k,12.5*k,['#fff8ea','#ffe08a','#bfe9ff'][(i*2+j)%3])
        # window with the only four words it can see
        s.rect(-212+5,-432+9,424,112,NIGHT,r=20,opacity=.28); s.rect(-212,-432,424,112,GOLD,r=20); s.path('M212 -412V-340a20 20 0 0 1 -20 20H-192a20 20 0 0 1 -18 -12H186a10 10 0 0 0 10 -10V-430a20 20 0 0 1 16 18Z',GOLDD); s.rect(-198,-418,396,84,'#0c1f52',r=11)
        ws=['opened','a','big','blue']; z=36; W=[text_w(q,z,800)+22 for q in ws]; g=(396-sum(W)-14)/3; u=-191
        for q,w in zip(ws,W):
            s.rect(u+3,-407+5,w,62,'#050f30',r=7); s.rect(u,-407,w,62,CREAM,r=7); s.rect(u,-357,w,12,COL[q],r=5); s.label(u+w/2,-381,q,size=z,color=NAVY,weight=800); u+=w+g
        s.path('M-186 -414H60',stroke='#5b78c8',sw=4)
        # drawer
        s.rect(-208,-92,416,92,'#6e1530',r=12); s.rect(-198,-84,396,72,RD,r=8); s.rect(-198,-84,396,7,RC,r=3); s.rect(-186,-72,372,50,CREAM,r=8); s.rect(-186,-30,372,8,'#e4d5c4',r=4); s.label(0,-48,'Old way: last 4 words',size=35,color='#8a1230',weight=800)
register(1340,900)

# ================================================================== the sentence so far: seven emptied bottles
ROW=[('At',100,172,0),('the',110,190,2),('beach',134,178,1),('we',104,192,0),('opened',168,172,2),('a',78,194,0),('big',112,178,1)]
x=40
for q,w,h,k in ROW: ww=w*(1.16 if k==1 else 1); bottle(x+ww/2,898,w,h,q,k); x+=ww+19
gx=x+46; d,_=bottle_path(92,182,0)
with s.at(gx,898):
    s.path(d,'#ffffff',opacity=.14); s.path(d,stroke='#ffffff',sw=5,dash='12 11'); s.rect(-46,-93,92,54,CREAM,r=5); s.rect(-46,-47,92,8,COL['blue'],r=3); s.label(0,-68,'blue',size=40,color=NAVY,weight=800)

s.save('/home/user/sky-book/art/johns-hopkins-khudanpur-2.svg')
