import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import subprocess
from PIL import Image, ImageFilter      # only used to look up the colours of the blurred half; no bitmap ends up in the SVG
# A robot submarine, cut open. Its camera shows one reef. Chip repaints the raw picture (left) into a clear, colourful one (right).
s=Scene('florida-islam-1','lagoon',title='Repainting a murky camera picture inside a robot submarine',
 desc='A yellow robot submarine in cloudy green water, cut open. A giant screen fills the cabin. Its left part shows the raw camera view of a reef, green, dull and blurry. Chip, in a red beret, paints it with a wide brush of red paint, and the right part shows the same reef in bright colors with sharp edges. A thin frame marks a diver there; a second diver in the murky part is hard to see.')
c=s.c; INK='#1b1140'; cos,sin,rad=math.cos,math.sin,math.radians
SCR='/tmp/sky-book/renders/islam'

# ================================================================ helpers
def sm(p,closed=True,t=1/6,first='M'):
    """smooth path through points"""
    p=[tuple(a) for a in p]; n=len(p); g=(lambda i:p[i%n]) if closed else (lambda i:p[max(0,min(n-1,i))])
    d=f'{first}{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(n if closed else n-1):
        a,b,c_,e=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(c_[0]-a[0])*t)} {f1(b[1]+(c_[1]-a[1])*t)} {f1(c_[0]-(e[0]-b[0])*t)} {f1(c_[1]-(e[1]-b[1])*t)} {f1(c_[0])} {f1(c_[1])}'
    return d+('Z' if closed else '')
def inside(S,shape,*draw):
    """draw (d, colour, opacity) or a function, clipped to a shape, so that shading never leaves it"""
    cp=S.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); S.raw(f'<g clip-path="{cp}">')
    for a in draw:
        if callable(a): a()
        else: S.path(a[0],a[1],opacity=a[2] if len(a)>2 else None)
    S.raw('</g>')
def fade(S,stops,x1=0,y1=0,x2=0,y2=1):
    i=S._id('f'); S.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'+''.join(f'<stop offset="{f1(o*100)}%" stop-color="{k}" stop-opacity="{q}"/>' for o,k,q in stops)+'</linearGradient>'); return f'url(#{i})'
def glow(S,col,o0=.9):
    i=S._id('w'); S.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o0*.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def rr(x,y,w,h,r): return f'M{f1(x+r)} {f1(y)}H{f1(x+w-r)}a{r} {r} 0 0 1 {r} {r}V{f1(y+h-r)}a{r} {r} 0 0 1 {-r} {r}H{f1(x+r)}a{r} {r} 0 0 1 {-r} {-r}V{f1(y+r)}a{r} {r} 0 0 1 {r} {-r}Z'

# ================================================================ the reef: ONE drawing, used sharp on the right and out of focus on the left
RW,RH=1060,630
def branches(x,y,ang,L,w,depth,R,spread=30,kids=(2,3),shrink=.78,thin=.74,bend=16):
    a=rad(ang); x2,y2=x+L*cos(a),y+L*sin(a); b=rad(ang+R.uniform(-bend,bend)); out=[(x,y,x+L*.55*cos(b),y+L*.55*sin(b),x2,y2,w)]
    if depth>0:
        n=R.choice(kids)
        for k in range(n):
            u=0 if n==1 else (k/(n-1)-.5)*2; out+=branches(x2,y2,ang+u*spread+R.uniform(-7,7),L*shrink*R.uniform(.86,1.12),w*thin,depth-1,R,spread*.92,kids,shrink,thin,bend)
    return out
def coral(S,segs,col,lt=.42,dk=.24):
    by={}
    for g in segs: by.setdefault(round(g[6]),[]).append(g)
    P=lambda L,dx=0,dy=0:''.join(f'M{f1(a+dx)} {f1(b+dy)}Q{f1(p+dx)} {f1(q+dy)} {f1(e+dx)} {f1(f+dy)}' for a,b,p,q,e,f,_ in L)
    for w,L in sorted(by.items(),reverse=True): S.path(P(L,w*.13,w*.13),stroke=darken(col,dk),sw=w)
    for w,L in sorted(by.items(),reverse=True): S.path(P(L,-w*.04,-w*.04),stroke=col,sw=f1(w*.80))
    for w,L in sorted(by.items(),reverse=True): S.path(P(L,-w*.2,-w*.16),stroke=lighten(col,lt),sw=f1(max(2,w*.2)))
def dome(S,x,y,rx,ry,col,rows=5):
    """brain coral: a round dome with winding grooves"""
    sh=f'M{f1(x-rx)} {f1(y)}C{f1(x-rx*1.02)} {f1(y-ry*.72)} {f1(x-rx*.56)} {f1(y-ry)} {f1(x)} {f1(y-ry)}C{f1(x+rx*.56)} {f1(y-ry)} {f1(x+rx*1.02)} {f1(y-ry*.72)} {f1(x+rx)} {f1(y)}Q{f1(x)} {f1(y+ry*.22)} {f1(x-rx)} {f1(y)}Z'
    S.path(sh,col)
    def lines():
        S.path(f'M{f1(x+rx*.25)} {f1(y-ry*1.1)}C{f1(x+rx*.7)} {f1(y-ry*.5)} {f1(x+rx*.5)} {f1(y)} {f1(x-rx*.6)} {f1(y+ry*.2)}H{f1(x+rx*1.2)}V{f1(y-ry*1.1)}Z',darken(col,.24))
        for j in range(rows):
            f=.16+.80*j/(rows-1); pts=[]
            for k in range(10):
                a=math.pi*(1-k/9); z=(1 if k%2 else -1)*ry*.055; pts.append((x+rx*f*1.02*cos(a)*(1+.02*z),y-ry*f*sin(a)+z+ry*.04))
            S.path(sm(pts,False),stroke=darken(col,.40),sw=f1(rx*.05))
        S.path(f'M{f1(x-rx*.84)} {f1(y-ry*.30)}C{f1(x-rx*.80)} {f1(y-ry*.62)} {f1(x-rx*.52)} {f1(y-ry*.86)} {f1(x-rx*.14)} {f1(y-ry*.92)}',stroke=lighten(col,.5),sw=f1(rx*.075))
    inside(S,sh,lines)
def tubes(S,x,y,col,spec):
    """tube sponges. spec: (dx, height, width, lean)"""
    for dx,h,w,l in spec:
        X=x+dx; tx=X+l; ty=y-h
        sh=f'M{f1(X-w*.40)} {f1(y+6)}C{f1(X-w*.44)} {f1(y-h*.4)} {f1(tx-w*.58)} {f1(ty+h*.35)} {f1(tx-w*.5)} {f1(ty)}H{f1(tx+w*.5)}C{f1(tx+w*.58)} {f1(ty+h*.35)} {f1(X+w*.44)} {f1(y-h*.4)} {f1(X+w*.40)} {f1(y+6)}Z'
        S.path(sh,col); inside(S,sh,(f'M{f1(tx+w*.12)} {f1(ty-9)}C{f1(tx+w*.2)} {f1(ty+h*.4)} {f1(X+w*.12)} {f1(y-h*.4)} {f1(X+w*.06)} {f1(y+9)}H{f1(max(X,tx)+w)}V{f1(ty-9)}Z',darken(col,.24)))
        S.path(f'M{f1(tx-w*.36)} {f1(ty+w*.5)}C{f1(tx-w*.40)} {f1(ty+h*.4)} {f1(X-w*.28)} {f1(y-h*.4)} {f1(X-w*.24)} {f1(y-h*.2)}',stroke=lighten(col,.5),sw=f1(w*.11))
        S.ellipse(tx,ty,w*.54,w*.21,lighten(col,.35)); S.ellipse(tx,ty+w*.02,w*.38,w*.135,darken(col,.55))
def anemone(S,x,y,k,col,n=15,seed=3):
    R=random.Random(seed); T=[]
    for i in range(n):
        u=i/(n-1)*2-1; a=rad(-90+u*72+R.uniform(-5,5)); L=k*R.uniform(74,104)*(1-.18*abs(u)); bx=x+u*k*36; T.append((bx,y-6,bx+L*.6*cos(a)+R.uniform(-9,9)*k,y-L*.6,bx+L*cos(a),y-4+L*sin(a)*.96))
    S.path(f'M{f1(x-62*k)} {f1(y+8)}C{f1(x-58*k)} {f1(y-34*k)} {f1(x+58*k)} {f1(y-34*k)} {f1(x+62*k)} {f1(y+8)}Q{f1(x)} {f1(y+24*k)} {f1(x-62*k)} {f1(y+8)}Z',darken(col,.40))
    for m,(a,b,p,q,e,f) in enumerate(sorted(T,key=lambda t:T.index(t)%2)):
        front=m>=n//2; S.path(f'M{f1(a)} {f1(b)}Q{f1(p)} {f1(q)} {f1(e)} {f1(f)}',stroke=col if front else darken(col,.17),sw=f1(12*k)); S.circle(e,f,8.4*k,lighten(col,.55 if front else .3))
def clownfish(S,x,y,k=1,flip=False,rot=0,O='#ff8420'):
    OD,OL,W,WD,E=mix(O,'#c2230a',.46),mix(O,'#ffd35c',.62),'#fffaf2','#cfdcf2','#2a1238'
    with S.at(x,y,k,rot,flip):
        fin=lambda d,q=O: S.path(d,q,stroke=E,sw=7)
        TL='M-126 -26C-150 -40 -176 -74 -204 -82C-222 -84 -228 -66 -222 -48C-216 -30 -214 -14 -214 0C-214 16 -216 34 -222 52C-228 70 -220 86 -202 84C-176 76 -150 42 -126 28Z'
        fin(TL); inside(S,TL,('M-126 2C-160 14 -190 40 -230 66V100H-120Z',OD,.9))
        for a in (-1,0,1): S.path(f'M-142 {a*10}C-164 {a*20} -184 {a*36} -202 {a*50}',stroke=OD if a<1 else darken(OD,.2),sw=5)
        D='M92 -80C84 -118 62 -136 40 -130C24 -126 8 -132 -8 -126C-22 -120 -34 -118 -46 -124C-64 -132 -86 -120 -94 -98C-98 -86 -100 -72 -104 -58Z'
        fin(D); inside(S,D,('M110 -84C40 -108 -40 -104 -110 -54V-20H110Z',OD,.75)); S.path('M66 -104L60 -124M34 -106L30 -124M2 -104L-2 -122M-34 -100L-40 -116M-66 -88L-72 -110',stroke=OD,sw=5)
        A='M0 86C-6 112 -24 128 -46 126C-68 122 -84 102 -92 62Z'; fin(A,OD)
        B='M178 6C176 -30 142 -68 98 -86C52 -104 -10 -104 -58 -82C-92 -66 -116 -44 -136 -28C-141 -10 -141 12 -136 28C-114 46 -88 68 -54 82C-8 102 54 102 100 86C146 68 176 40 178 6Z'
        S.path(B,O)
        def body():
            S.path('M190 20C140 74 40 80 -40 50C-90 34 -120 10 -150 4V120H200Z',OD,opacity=.85); S.path('M150 -52C104 -84 30 -98 -30 -84',stroke=OL,sw=13)
            for d,sh in (('M72 -100C92 -66 98 -40 96 0C95 36 86 66 70 100H112C126 66 134 36 134 2C134 -36 126 -68 112 -100Z','M96 24C94 52 84 74 70 100H112C124 72 131 48 133 24C122 36 108 36 96 24Z'),('M-54 -104C-32 -72 -18 -48 -16 -24C-14 -8 -14 10 -18 26C-22 52 -36 74 -54 100H-2C16 72 26 48 28 22C30 2 28 -14 24 -32C18 -60 10 -78 -2 -104Z','M-19 24C-22 52 -36 74 -54 100H-2C14 74 26 48 28 22C14 34 -4 34 -19 24Z'),('M-118 -70C-104 -44 -100 -22 -100 0C-100 24 -104 44 -116 70H-88C-80 46 -76 24 -76 0C-76 -24 -80 -48 -90 -76Z','M-100 14C-102 34 -106 50 -116 70H-88C-82 50 -78 32 -76 14Z')):
                S.path(d,W,stroke=E,sw=8); S.path(sh,WD)
        inside(S,B,body)
        S.path('M172 24C160 34 148 36 138 30',stroke=E,sw=6); S.path('M137 24q-3 5 1 9',stroke=E,sw=5); S.ellipse(132,16,12,7,'#ff5c6c',opacity=.7)
        S.circle(148,-22,21,'#ffffff'); S.circle(151,-21,15.5,E); S.circle(145,-28,6,'#ffffff'); S.circle(156,-14,2.8,'#ffffff')
        P='M56 12C36 -6 4 -6 -16 12C-32 28 -30 50 -12 60C10 70 44 58 58 38C64 28 62 18 56 12Z'; fin(P); inside(S,P,('M66 30C44 44 6 48 -40 32V80H66Z',OD,.9)); S.path('M40 20C22 16 4 20 -10 30M42 32C26 34 12 38 2 48',stroke=OD,sw=4.5)
        V='M70 90C70 112 58 130 42 134C28 126 26 106 32 94Z'; fin(V,OD)
def diver(S,x,y,k=1,flip=False,rot=0,suit='#2c2f8f',side='#ff6a4a',tank='#ffcf33',fin='#ffcf33',skin='#8d5a3b',arm='wave'):
    """a scuba diver swimming to the right"""
    sd=darken(suit,.36)
    with S.at(x,y,k,rot,flip):
        def limb(p,w0,w1,q):
            (x0,y0),(cx_,cy_),(x1,y1)=p; L=[]; Q=[]
            for i in range(10):
                t=i/9; X=(1-t)**2*x0+2*t*(1-t)*cx_+t*t*x1; Y=(1-t)**2*y0+2*t*(1-t)*cy_+t*t*y1; dx=2*(1-t)*(cx_-x0)+2*t*(x1-cx_); dy=2*(1-t)*(cy_-y0)+2*t*(y1-cy_); m=math.hypot(dx,dy) or 1; w=(w0+(w1-w0)*t)/2; L.append((X-dy/m*w,Y+dx/m*w)); Q.append((X+dy/m*w,Y-dx/m*w))
            S.path(sm(L,False)+sm(Q[::-1],False,first='L')+'Z',q); S.circle(x0,y0,w0/2,q); S.circle(x1,y1,w1/2,q)
        def flipper(x0,y0,a,q,L=92):
            with S.at(x0,y0,1,a):
                sh=f'M14 -12C-10 -17 -30 -16 -52 -22L{-L-6} -29C{-L-16} -10 {-L-14} 12 {-L-2} 28L-50 18C-28 14 -8 16 14 12Z'; S.path(sh,q); inside(S,sh,(f'M20 2L{-L-20} 4V40H20Z',darken(q,.24))); S.path(f'M-40 -8L{-L} -13M-40 5L{-L} 8',stroke=darken(q,.42),sw=4)
        limb(((36,10),(70,40),(106,34)),22,15,sd); S.circle(111,32,9.5,darken(side,.25))
        limb(((-44,8),(-92,40),(-140,22)),30,18,sd); flipper(-146,21,-10,darken(fin,.22))
        limb(((-40,-2),(-96,4),(-150,-22)),36,20,suit); flipper(-156,-24,16,fin); S.path('M-52 -14C-86 -10 -114 -18 -138 -28',stroke=side,sw=6)
        S.rect(-46,-60,96,32,tank,r=15); S.path('M-46 -44H50C50 -34 44 -28 35 -28H-31C-40 -28 -46 -34 -46 -44Z',darken(tank,.24)); S.path('M-32 -53H22',stroke=lighten(tank,.6),sw=5); S.rect(50,-52,13,16,'#dfe6f5',r=4); S.rect(59,-56,9,24,'#aeb9d6',r=4)
        BD='M-52 -18C-24 -34 14 -36 42 -28C58 -22 62 -4 56 12C48 28 18 32 -14 26C-36 22 -52 18 -58 8C-62 -2 -60 -12 -52 -18Z'; S.path(BD,suit); inside(S,BD,('M70 6C40 18 -20 16 -70 0V50H70Z',sd),('M-70 -14C-30 -6 20 -8 70 -20V-10C20 2 -30 4 -70 -4Z',side))
        S.path('M-22 -34C-16 -14 -16 8 -22 26M24 -34C30 -12 28 10 20 28',stroke=INK,sw=8)
        S.path('M44 -30C38 -58 58 -74 82 -72C106 -70 116 -50 112 -30C110 -12 96 0 78 0C60 0 48 -12 44 -30Z',suit); S.path('M92 -4C74 4 52 -6 45 -28C60 -16 80 -14 96 -22Z',sd)
        S.path('M78 -60C96 -64 112 -52 112 -34C112 -18 102 -8 88 -8C76 -10 70 -22 70 -36C70 -48 72 -56 78 -60Z',skin)
        S.path('M46 -44C60 -50 74 -50 84 -48',stroke=INK,sw=8)
        S.path('M80 -62C92 -66 114 -62 118 -50C121 -40 118 -31 110 -30C98 -29 84 -30 79 -36C74 -44 74 -58 80 -62Z',side); S.path('M84 -57C94 -60 109 -57 112 -49C114 -42 112 -37 107 -36C98 -35 88 -36 84 -40C80 -46 80 -54 84 -57Z','#c9f4ff'); S.ellipse(103,-47,4.2,6.4,INK); S.path('M88 -53q5 -2 9 -1',stroke='#ffffff',sw=4)
        S.path('M100 -20C96 4 40 10 34 -30',stroke=INK,sw=6.5); S.rect(94,-26,24,17,'#e9eef9',r=7); S.path('M95 -17h22v2a6 6 0 0 1 -6 6h-10a6 6 0 0 1 -6 -6Z','#aeb9d6')
        if arm=='wave': limb(((34,-4),(58,34),(96,26)),27,20,suit); limb(((96,26),(122,18),(134,-8)),20,15,suit); S.path('M44 8C60 24 78 27 94 22',stroke=side,sw=5); S.circle(137,-15,12,side); S.path('M132 -24L128 -34M138 -26L139 -38M145 -22L151 -32',stroke=side,sw=7)
        else: limb(((34,-6),(66,22),(118,18)),27,17,suit); S.circle(124,17,11,side); S.path('M44 -4C62 14 84 20 104 19',stroke=side,sw=5)
def bubbles(S,L,col='#ffffff',o=.30):
    for x,y,r in L: S.circle(x,y,r,col,opacity=o); S.circle(x,y,r,'none',stroke=col,sw=f1(max(2,r*.16)),opacity=.85); S.path(f'M{f1(x-r*.55)} {f1(y-r*.1)}A{f1(r*.58)} {f1(r*.58)} 0 0 1 {f1(x-r*.05)} {f1(y-r*.56)}',stroke='#ffffff',sw=f1(max(2,r*.2)))
def smallfish(S,x,y,k,col,flip=False,rot=0,stripe=None):
    with S.at(x,y,k,rot,flip):
        S.path('M-22 0L-44 -17C-39 -6 -39 6 -44 17Z',darken(col,.2)); S.path('M-6 -18C2 -30 14 -30 18 -20Z',darken(col,.2)); B='M34 2C24 -18 0 -25 -26 -3C-28 -1 -28 3 -26 5C0 25 24 20 34 2Z'; S.path(B,col); inside(S,B,('M40 6C20 14 -10 14 -40 0V30H40Z',darken(col,.22)),*([('M-4 -30Q6 0 -4 30H6Q16 0 6 -30Z',stripe)] if stripe else [])); S.circle(20,-4,5,'#ffffff'); S.circle(21,-4,3.2,INK)
def star(S,x,y,r,col,rot=0):
    pts=[]
    for i in range(10): a=rad(-90+rot+i*36); q=r if i%2==0 else r*.52; pts.append((x+q*cos(a),y+q*sin(a)*.86))
    S.path(sm([(a+3,b+7) for a,b in pts],True,.13),'#b98645',opacity=.55); d=sm(pts,True,.13); S.path(d,col,stroke=col,sw=7)
    for i in range(5): a=rad(-90+rot+i*72); S.line(x+r*.16*cos(a),y+r*.16*sin(a),x+r*.66*cos(a),y+r*.58*sin(a),lighten(col,.45),4,dash='1 9')
def reef(S):
    """the whole underwater picture, 1060 x 630"""
    S.rect(-80,-80,RW+160,RH+160,S.grad('#8ff0ee','#33cbe6','#129bdc','#0b66bd'))
    S.ellipse(720,-60,520,330,glow(S,'#f4fff0',.95))
    for x0,w0,x1,w1,o in ((60,46,-150,130,.33),(230,70,60,190,.39),(420,40,300,120,.33),(560,84,500,220,.44),(740,44,760,130,.39),(880,76,1010,210,.39),(1040,40,1240,120,.31)): S.poly([(x0,-80),(x0+w0,-80),(x1+w1,560),(x1,560)],fade(S,((0,'#ffffff',o),(1,'#ffffff',0))))
    S.path(sm([(-90,470),(-20,380),(50,350),(110,396),(180,372),(240,430),(330,452),(420,424),(500,462),(600,440),(690,452),(770,404),(850,420),(910,372),(990,350),(1060,384),(1150,360),(1160,760),(-90,760)],True,.13),'#1aa0dc')
    S.path(sm([(-90,520),(-10,452),(60,440),(130,470),(220,456),(320,512),(440,490),(560,520),(660,500),(760,476),(860,486),(960,440),(1050,452),(1160,430),(1160,760),(-90,760)],True,.13),'#0f7fca')
    S.path(sm([(-90,560),(40,532),(200,548),(380,536),(560,552),(740,534),(900,548),(1160,528)],False)+'V760H-90Z','#ffdf9a')
    S.path(sm([(-90,600),(60,574),(240,592),(420,578),(600,598),(800,576),(1000,592),(1160,574)],False)+'V760H-90Z','#ffcf7d')
    S.path('M80 604q34 -10 70 0M250 616q40 -12 84 0M470 606q34 -10 70 0M610 622q36 -10 72 0M760 602q30 -10 62 0',stroke='#eaaa52',sw=6)
    # left: rock, sponges, brain coral, the second diver
    RK=sm([(-90,720),(-90,350),(-40,330),(4,352),(34,408),(70,438),(96,486),(140,520),(150,600),(140,720)],True,.14); S.path(RK,'#7a5fc9'); inside(S,RK,('M-20 320C30 410 30 520 90 720H200V320Z','#553fa0'))
    diver(S,212,238,.84,False,-9,suit='#2f6f96',side='#e8a03a',tank='#d8653f',fin='#d8653f',skin='#c68642',arm='fwd')
    tubes(S,196,574,'#ffb02e',((-26,120,42,-22),(30,96,38,26),(2,166,46,4)))
    dome(S,74,592,96,96,'#ff6fa0',5)
    # the red coral on the line between the two halves
    coral(S,branches(378,592,-92,96,36,4,random.Random(21),30,(2,2),.80,.78,12),'#f7323f',.45,.30)
    S.path(sm([(316,602),(338,570),(376,558),(418,570),(442,602)],True,.16),'#8a6a5e'); S.path('M336 584C346 570 362 566 380 566',stroke='#b79a8c',sw=6)
    # right: branching coral, sponges, brain coral, anemone, starfish
    coral(S,branches(1000,576,-100,94,34,4,random.Random(8),32,(2,3),.78,.74),'#ff5a3c')
    tubes(S,902,582,'#ffc22e',((-40,132,44,-22),(36,118,42,20),(-4,186,50,2)))
    dome(S,794,592,104,112,'#9a5cf2',6)
    anemone(S,966,604,.9,'#ff5fa8')
    star(S,700,592,30,'#ff4f5e',12)
    for x,y,k in ((826,56,.62),(880,86,.74),(800,96,.54),(922,46,.56)): smallfish(S,x,y,k,'#ffe14d',True,4,'#ff8a2a')
    for x,y,k in ((196,92,.8),(250,64,.66),(178,58,.56)): smallfish(S,x,y,k,'#ff8a3d',False,-4)
    diver(S,838,238,.76,True,6)
    bubbles(S,((736,166,8),(728,140,12),(742,112,7),(318,190,9),(308,164,7),(322,138,11)))
    clownfish(S,520,134,.93,False,-5)
def look_up(draw,w,h,pad):
    """render a drawing once, only to read its colours"""
    S=Scene('islam-lookup','lagoon',w=w+2*pad,h=h+2*pad)
    with S.at(pad,pad): draw(S)
    os.makedirs(SCR,exist_ok=True); p=SCR+'/lookup'; S.save(p+'.svg'); subprocess.run(['node',HERE+'/render.cjs',p+'.svg',p+'.png','1'],check=True); return Image.open(p+'.png').convert('RGB')
from kit import HERE
def raw_view(x1=560,rows=180,blur=6.2,pad=60):
    """the reef as the camera sees it: out of focus, low contrast, and with hardly any red. Thin bands, each one a smooth run of colour: pure vector, no filter."""
    im=look_up(reef,RW,RH,pad).filter(ImageFilter.GaussianBlur(blur)); h=RH/rows; px=im.load(); M=((.24,.27,.03,-2),(.11,.72,.05,15),(.01,.47,.28,6)); H0,H1=(126,204,160),(50,112,96); t=.40
    def col(x,y):
        q=px[int(x+pad),int(y+pad)]; v=y/RH; return [(a+(b_-a)*v)*t+(m[0]*q[0]+m[1]*q[1]+m[2]*q[2]+m[3])*(1-t) for a,b_,m in zip(H0,H1,M)]
    s.rect(0,0,RW,RH,s.grad('#6fcfae','#58b09c','#44907f','#3f8778','#5aa57e'))      # backing in the same greens
    for j in range(rows):
        C=[col(i*4,(j+.5)*h) for i in range(x1//4+1)]; keep=[0]; i=0
        while i<len(C)-1:                      # as few colour stops as possible: stretch every run until the error shows
            k=min(len(C)-1,i+2)
            while k<len(C)-1 and k-i<40:
                n=k+1-i
                if any(abs(C[i][u]+(C[k+1][u]-C[i][u])*m/n-C[i+m][u])> 2.5 for m in range(1,n) for u in (0,1,2)): break
                k+=1
            keep.append(k); i=k
        i_=f'flis1r{j}'; s.defs.append(f'<linearGradient id="{i_}">'+''.join('<stop offset="%s" stop-color="#%02x%02x%02x"/>'%(('%.3f'%(k/(len(C)-1))).strip('0').rstrip('.') or '0',*[max(0,min(255,round(v))) for v in C[k]]) for k in keep)+'</linearGradient>')
        s.raw(f'<path d="M0 {f1(j*h)}H{x1}v{f1(h*2.2)}H0Z" fill="url(#{i_})"/>')       # generous overlap: no seams at any size

# ================================================================ outside: cloudy green sea
s.rect(-2,-2,1604,1004,s.grad('#8fd3a8','#4fa58c','#2a7f78','#1d6a6a'))
for x0,w0,x1,w1 in ((120,70,-160,200),(420,60,260,170),(1000,80,1080,220),(1330,60,1540,200)): s.poly([(x0,-5),(x0+w0,-5),(x1+w1,1000),(x1,1000)],fade(s,((0,'#e6ffd9',.34),(1,'#e6ffd9',0))))
s.path(sm([(-60,1100),(-60,760),(20,730),(90,770),(150,850),(260,900),(420,930),(700,950),(1000,944),(1260,926),(1400,880),(1500,800),(1580,760),(1680,780),(1680,1100)],True,.14),'#3c9080')
s.path(sm([(-60,1100),(-60,900),(60,880),(180,930),(400,960),(800,966),(1200,958),(1420,930),(1540,890),(1680,900),(1680,1100)],True,.14),'#56a98b')
def kelp(x,y,h,col,w=22,seed=1,lean=0):
    R=random.Random(seed); n=int(h/34); P=[(x+lean*(k/n)**1.4+13*sin(k*1.1+seed),y-h*k/n) for k in range(n+1)]; s.path(sm(P,False),stroke=darken(col,.16),sw=w*.34)
    for k in range(1,n):
        (a,b),z=P[k],(1 if k%2 else -1); L=w*2.2*(1-.45*k/n); s.path(f'M{f1(a)} {f1(b)}C{f1(a+z*L*.3)} {f1(b-L*.55)} {f1(a+z*L*.9)} {f1(b-L*.62)} {f1(a+z*L*1.1)} {f1(b-L*.9)}C{f1(a+z*L*1.0)} {f1(b-L*.2)} {f1(a+z*L*.5)} {f1(b+4)} {f1(a)} {f1(b)}Z',col if z<0 else darken(col,.12))
kelp(1560,950,330,'#2f8573',26,5,-14); kelp(1496,976,170,'#38907b',20,9,10)
for x,y,rx,ry in ((352,1010,84,54),(1330,1010,70,42)): dome(s,x,y,rx,ry,'#58a88d',4)
coral(s,branches(246,1014,-92,38,15,3,random.Random(6),32,(2,3),.80,.78),'#4b9a80',.18,.16); coral(s,branches(1452,1010,-84,34,13,3,random.Random(9),32,(2,3),.80,.78),'#4b9a80',.18,.16)
R=random.Random(5)
for _ in range(90): x,y,z=R.uniform(0,1600),R.uniform(0,980),R.choice([2,2.5,3,4,5]); s.circle(x,y,z,'#dff7d6',opacity=round(R.uniform(.25,.6),2))
for x,y,k,f in ((60,60,1.05,True),(140,120,.8,True),(1540,96,1.2,True),(1462,50,.85,True)): smallfish(s,x,y,k,'#3f9382',f,-5)
s.poly([(236,112),(222,136),(-40,250),(-40,20)],fade(s,((0,'#fff6b8',0),(.45,'#fff6b8',.30),(1,'#fffbd6',.72)),0,0,1,0))

# ================================================================ the robot submarine
Y0,Y1,Y2,Y3='#ffe68a','#ffcf33','#f0a51a','#c97a12'; HULL='M34 512C34 250 190 74 470 72H1150C1370 72 1490 190 1540 372V652C1490 834 1370 950 1150 950H470C190 948 34 774 34 512Z'
OX,OY,OW,OH,OR=170,138,1234,754,150
# propeller
s.ellipse(1577,398,25,126,'#c4452f'); s.ellipse(1571,396,20,122,'#ff7a59'); s.ellipse(1577,630,25,126,'#c4452f'); s.ellipse(1571,628,20,122,'#ff7a59'); s.path('M1562 304C1556 340 1555 400 1560 450',stroke='#ffb39c',sw=7); s.path('M1562 540C1556 576 1555 636 1560 686',stroke='#ffb39c',sw=7)
s.rect(1538,470,50,86,'#5a6a92',r=16); s.rect(1538,478,44,18,'#8fa0c8',r=9)
# tower with periscope
s.path('M1052 90V44Q1052 26 1034 26H1010',stroke='#4d5c86',sw=26,cap='butt'); s.path('M1048 90V44Q1048 24 1030 24H1010',stroke='#8fa0c8',sw=12,cap='butt'); s.rect(992,8,24,37,'#4d5c86',r=7); s.ellipse(993,26,7,14,'#c9f4ff')
s.path('M604 84C612 40 640 16 690 14H900C950 16 980 40 990 84Z',Y1); s.path('M840 14H900C950 16 980 40 990 84H880C884 50 870 26 840 14Z',Y2); s.path('M634 62C644 42 662 34 690 32',stroke=Y0,sw=9); s.rect(676,2,240,20,'#ff7a59',r=10); s.rect(676,13,240,9,'#c4452f',r=4.5)
# hull
s.path(HULL,Y1)
inside(s,HULL,('M-10 640C200 900 500 902 800 902S1420 900 1600 560V1000H-10Z',Y2),('M-10 800C200 940 500 934 800 934S1420 940 1600 700V1000H-10Z',Y3,.55),('M1462 60H1510V980H1462Z','#ff7a59'),('M1462 640H1510V980H1462Z','#d4553c'))
s.path('M78 400C104 236 232 106 460 98H560',stroke=Y0,sw=12); s.rect(1526,372,28,280,Y3,r=10); s.rect(1526,378,28,70,Y2,r=10)
s.rect(200,92,44,50,'#4d5c86',r=10); s.rect(200,92,44,14,'#8fa0c8',r=7); s.poly([(204,96),(204,138),(188,146),(188,88)],'#6f7fae'); s.ellipse(188,117,8,29,'#fff6b8')
# the opening in the side
s.path(rr(OX-16,OY-16,OW+32,OH+32,OR+16),Y3); s.path(rr(OX-16,OY-16,OW+30,OH+28,OR+16),'#fff0b0'); s.path(rr(OX-2,OY-2,OW+4,OH+4,OR+2),'#a8620f')
ROOM=rr(OX,OY,OW,OH,OR)
def room():
    s.rect(OX,OY,OW,OH,s.grad('#3b3fae','#262a7e')); s.rect(OX,815,OW,90,'#5b62d6'); s.rect(OX,815,OW,8,'#8b92f2')
    for x in range(120,1500,118): s.line(x,824,x-(780-x)*.12-20,900,'#474dbb',6)
inside(s,ROOM,room)
def wall():                                                          # pipes and a gauge on the cabin wall
    s.pipe([(203,900),(203,660),(203,240),(300,150)],'#23b9c9',18); s.pipe([(1374,900),(1374,250),(1300,150)],'#ff8a5c',18)
    for y in (330,620): s.rect(190,y,27,16,'#8fe6ec',r=5); s.rect(1361,y+40,27,16,'#ffc4a3',r=5)
    s.circle(1373,500,27,'#e9eef9'); s.circle(1373,500,27,'none',stroke='#4d5c86',sw=6); s.path('M1373 500L1384 485',stroke='#e0344a',sw=5); s.circle(1373,500,4.5,INK)
inside(s,ROOM,wall)
EX,EY=97,508
s.path(f'M{EX+40} {EY+6}C{EX+70} {EY+10} {EX+78} {EY+40} {EX+104} {EY+42}S{EX+128} {EY+30} {EX+146} {EY+30}',stroke='#b3392a',sw=17); s.path(f'M{EX+40} {EY+3}C{EX+70} {EY+7} {EX+78} {EY+37} {EX+104} {EY+39}S{EX+128} {EY+27} {EX+146} {EY+27}',stroke='#ff7a59',sw=10)
s.circle(EX+3,EY+6,57,Y3); s.circle(EX,EY,56,'#e6503a'); s.circle(EX-1,EY-1,51,'#ff7a59'); s.circle(EX,EY,40,'#ffffff'); s.circle(EX,EY,34,INK); s.circle(EX,EY,23,s.rgrad('#7be3ff','#2a7fe0','#23348f',cx=.4,cy=.4,r=.7)); s.circle(EX,EY,10,INK); s.circle(EX-12,EY-13,8,'#ffffff'); s.circle(EX+11,EY+12,3.6,'#ffffff')
s.path(f'M{EX-41} {EY-18}A45 45 0 0 1 {EX-14} {EY-43}',stroke='#ffc4b3',sw=6)
for k in range(3): s.rect(1428,430+k*34,22,16,Y3,r=8); s.rect(1428,430+k*34,22,8,'#8a5410',r=4)
# robot arm with a claw
def seg(x0,y0,x1,y1,w): s.line(x0,y0,x1,y1,'#4d5c86',w+4); s.line(x0-1,y0-2,x1-1,y1-2,'#8fa0c8',w-3); s.line(x0-w*.16,y0-w*.2,x1-w*.16,y1-w*.2,'#cfdaf5',w*.18)
seg(142,792,52,820,26); seg(52,820,84,908,22)
with s.at(84,908,1,14):
    s.path('M-6 8C-44 14 -50 52 -26 78C-22 58 -18 44 4 34Z','#e6503a'); s.path('M-6 8C-36 16 -42 46 -28 68C-26 50 -18 38 2 28Z','#ff7a59'); s.path('M6 8C44 14 50 52 26 78C22 58 18 44 -4 34Z','#c9452f'); s.rect(-20,-6,40,22,'#4d5c86',r=8); s.rect(-20,-6,40,9,'#8fa0c8',r=4)
for x,y,q in ((142,792,24),(52,820,20)): s.circle(x+2,y+3,q,'#b3392a'); s.circle(x,y,q,'#ff7a59'); s.circle(x,y,q*.42,'#ffe0d2'); s.path(f'M{f1(x-q*.72)} {f1(y-q*.2)}A{f1(q*.76)} {f1(q*.76)} 0 0 1 {f1(x-q*.1)} {f1(y-q*.74)}',stroke='#ffc4b3',sw=4)
# rivets
for x,y in ((250,118),(330,106),(1290,118),(1370,150),(196,170),(150,238),(134,320),(1424,236),(1440,330),(134,690),(270,914),(360,922),(1300,914),(1376,876),(1424,790),(1440,700)): s.circle(x+1,y+2,6.5,Y3); s.circle(x,y,6,Y0)

# ================================================================ the giant screen
SX,SY=258,164
s.rect(SX-24+6,SY-22+10,RW+48,RH+44,'#171a55',r=66); s.rect(SX-24,SY-22,RW+48,RH+44,'#8a5cff',r=66); s.path(f'M{SX-24} 500V{SY+RH-40}a62 62 0 0 0 62 62H{SX+RW-38}a62 62 0 0 0 62 -62V500Z','#6a3fdc'); s.path(f'M{SX-15} 400V{SY+42}a54 54 0 0 1 54 -54H640',stroke='#c4abff',sw=6); s.rect(SX-8,SY-8,RW+16,RH+16,INK,r=54)
SCREEN=f'<rect x="0" y="0" width="{RW}" height="{RH}" rx="46"/>'
s.raw(f'<g transform="translate({SX} {SY})"><g clip-path="{s.clip(SCREEN)}">')
raw_view()
# the painted part: wide brush strokes that run in from the right, each with a bristly end
R=random.Random(12); TX,TY=344,322                                   # where Chip's brush is at work
STROKES=[(-30,60,470),(22,72,418),(84,66,462),(140,74,424),(204,68,466),(262,56,404),(TY-38,76,TX),(TY+32,62,402),(TY+84,72,428),(TY+146,66,374),(TY+202,72,430),(TY+264,72,392)]
def stroke_d(y,h,xe,n=5,dx=0,dy=0):
    """one stroke: a flat band with a round, bristly left end"""
    r=random.Random(f'{y}{xe}'); cut=[0]+sorted(max(.1,min(.9,(k+1)/n+r.uniform(-.06,.06))) for k in range(n-1))+[1]; d=f'M{RW+90} {f1(y+dy)}L{f1(xe+h*.7+dx)} {f1(y+dy)}'; deep=r.randrange(1,n-1)
    for k in range(n):
        a,b=y+h*cut[k],y+h*cut[k+1]; u=((a+b)/2-y)/h*2-1; tip=xe+h*.52*(1-math.sqrt(1-min(.97,u*u)))+r.uniform(-5,5); v=tip+((r.uniform(46,74) if k==deep-1 else r.uniform(13,24)) if k<n-1 else h*.6); L=max(12,v-tip)
        d+=f'C{f1(tip+L*.42+dx)} {f1(a+.6+dy)} {f1(tip+dx)} {f1(a+(b-a)*.06+dy)} {f1(tip+dx)} {f1((a+b)/2+dy)}C{f1(tip+dx)} {f1(b-(b-a)*.06+dy)} {f1(tip+L*.42+dx)} {f1(b-.6+dy)} {f1(v+dx)} {f1(b+dy)}'
    return d+f'L{RW+90} {f1(y+h+dy)}Z'
s.path(''.join(stroke_d(*q,dx=-5,dy=2) for q in STROKES),'#dffbe9',opacity=.6)
s.raw(f'<g clip-path="{s.clip("".join(f"{chr(60)}path d={chr(34)}{stroke_d(*q)}{chr(34)}/>" for q in STROKES))}">'); reef(s); s.raw('</g>')
# camera marks on the raw side, and the thin frame round the diver
s.path('M34 118V72a38 38 0 0 1 38 -38H118',stroke='#d9ffe9',sw=6); s.path('M34 512V558a38 38 0 0 0 38 38H118',stroke='#d9ffe9',sw=6); s.circle(84,84,13,'#ff4a4a')
FX,FY,FW,FH=716,168,322,144
s.rect(FX,FY,FW,FH,'none',r=6,stroke=INK,sw=9,opacity=.35); s.rect(FX,FY,FW,FH,'none',r=6,stroke='#ffe14d',sw=5)
s.raw('</g></g>')
s.rect(SX+FX+FW-104,SY+FY-45,107,48,'#ffe14d',r=6); s.label(SX+FX+FW-50,SY+FY-21,'Diver',size=36,color=INK)

# ================================================================ sign plates on the screen
def plate(x,y,text,fill,col,size=40):
    w=text_w(text,size)+84; s.rect(x-w/2+4,y-31+8,w,62,INK,r=16,opacity=.45); s.rect(x-w/2,y-31,w,62,darken(fill,.28),r=16); s.rect(x-w/2,y-31,w,55,fill,r=16); s.path(f'M{f1(x-w/2+9)} {y-6}V{y-12}a11 11 0 0 1 11 -11H{f1(x-w/2+46)}',stroke=lighten(fill,.55),sw=4)
    for k in (-1,1): s.circle(x+k*(w/2-20),y-3,6,darken(fill,.4)); s.line(x+k*(w/2-20)-3,y-6,x+k*(w/2-20)+3,y,lighten(fill,.3),2.5)
    s.label(x,y-3,text,size=size,color=col)
plate(462,146,'Camera view','#2f7f70','#ffffff'); plate(1118,146,'Repainted','#ff6a4a',INK)

# ================================================================ in the cabin: paint cans, counter, step
def can(x,yb,w,h,col,drips=((-.30,.42),(.06,.24),(.26,.56))):
    e=w*.15; s.ellipse(x+6,yb+2,w*.56,e*.9,INK,opacity=.35); B=f'M{f1(x-w/2)} {f1(yb-h)}V{f1(yb-e*.5)}Q{f1(x)} {f1(yb+e*1.3)} {f1(x+w/2)} {f1(yb-e*.5)}V{f1(yb-h)}Z'
    s.path(B,'#dfe7fb'); inside(s,B,(f'M{f1(x-w)} {f1(yb-h*.74)}Q{f1(x)} {f1(yb-h*.74+e*1.7)} {f1(x+w)} {f1(yb-h*.74)}V{f1(yb-h*.18)}Q{f1(x)} {f1(yb-h*.18+e*1.7)} {f1(x-w)} {f1(yb-h*.18)}Z',col),(f'M{f1(x+w*.20)} {f1(yb-h-20)}H{f1(x+w)}V{f1(yb+30)}H{f1(x+w*.20)}Z','#231a5a',.26),(f'M{f1(x-w*.40)} {f1(yb-h)}h{f1(w*.09)}V{f1(yb+20)}h{f1(-w*.09)}Z','#ffffff',.55))
    s.ellipse(x,yb-h,w*.53,e*1.12,'#f4f7ff'); s.ellipse(x,yb-h+1.5,w*.44,e*.80,darken(col,.18)); s.ellipse(x-w*.02,yb-h+3,w*.38,e*.60,col)
    for a,l in drips: s.path(f'M{f1(x+a*w)} {f1(yb-h+e*.7)}v{f1(h*l)}',stroke=col,sw=f1(w*.105)); s.path(f'M{f1(x+a*w-w*.022)} {f1(yb-h+e*.9)}v{f1(h*l*.6)}',stroke=lighten(col,.5),sw=f1(w*.028))
can(352,868,92,84,'#ff9a1f'); can(560,866,86,78,'#8a5cff',((-.2,.5),(.2,.3))); can(454,884,108,98,'#ffd23f')
# picture counter on the corner of the screen: a pile of finished pictures and the speed
CX0,CY0,CW,CH=1064,740,292,114
s.rect(CX0+6,CY0+10,CW-16,CH,INK,r=22,opacity=.45); s.rect(CX0,CY0,CW,CH,'#c9452f',r=20); s.rect(CX0,CY0,CW,CH-9,'#ff7a59',r=20); s.path(f'M{CX0+9} {CY0+40}V{CY0+24}a15 15 0 0 1 15 -15H{CX0+80}',stroke='#ffc4b3',sw=5); s.rect(CX0+14,CY0+13,CW-28,CH-35,INK,r=10)
s.label(CX0+79,CY0+52,'25.4',size=55,color='#ffe14d',weight=800); s.label(CX0+203,CY0+51,'pictures\na second',size=31,color='#ffffff',lh=1.06)

# ================================================================ Chip at work
KX,KY,KS=880,660,232; PINK='#ff5fa2'; k=KS/200
s.ellipse(890,884,128,9,INK,opacity=.35); s.rect(774,850,216,34,'#8a4b23',r=6); s.rect(774,850,216,15,'#e59a55',r=6); s.path('M790 857H920',stroke='#ffd09a',sw=4)
s.chip(KX,KY,KS,pose='stand',mood='joy',color=PINK,shoes='#ffcf33',hat='beret',arms=False,look=(-6,-4),shadow=False)
# right hand: a bucket of red paint
H2=(1010,746); s.arm(KX+96*k,KY+18*k,1046,702,*H2,KS,PINK)
def bucket(x,y,w,h,col):
    s.path(f'M{x-w*.46} {y+4}C{x-w*.40} {y-h*.62} {x+w*.40} {y-h*.62} {x+w*.46} {y+4}',stroke='#5a6a92',sw=6); B=f'M{x-w/2} {y}L{x-w*.38} {y+h-6}Q{x} {y+h+9} {x+w*.38} {y+h-6}L{x+w/2} {y}Z'; s.path(B,'#3f8cff'); inside(s,B,(f'M{x+w*.12} {y-10}H{x+w}V{y+h+20}H{x+w*.08}Z','#2462cf'),(f'M{x-w*.40} {y}L{x-w*.31} {y+h}h{w*.08}L{x-w*.30} {y}Z','#a9d0ff'))
    s.ellipse(x,y,w*.52,w*.13,'#b9d6ff'); s.ellipse(x,y+2,w*.44,w*.095,'#c4202f'); s.ellipse(x-2,y+4,w*.38,w*.07,col); s.path(f'M{x-w*.12} {y+7}v{h*.40}M{x+w*.10} {y+7}v{h*.24}',stroke=col,sw=9); s.path(f'M{x-w*.14} {y+12}v{h*.24}',stroke='#ff9a94',sw=3)
bucket(1008,784,96,76,'#ff3347'); s.glove(*H2,KS)
# left hand: the wide brush, loaded with red
H1=(SX+TX+92,SY+TY+128); th=math.degrees(math.atan2(H1[1]-(SY+TY),H1[0]-(SX+TX)))
s.path(f'M{SX+TX+26} {SY+TY-22}C{SX+TX+60} {SY+TY-30} {SX+TX+110} {SY+TY-24} {SX+TX+150} {SY+TY-34}',stroke='#ff3347',sw=0)
s.arm(KX-96*k,KY+18*k,KX-96*k-54,KY+18*k+62,*H1,KS,PINK)
with s.at(SX+TX,SY+TY,1,th-90):                                       # local: tip at 0,0, handle runs down (+y)
    s.path('M-15 108C-13 150 -19 190 -13 232Q0 246 13 232C19 190 13 150 15 108Z','#ffb03a'); s.path('M3 108H15C13 150 19 190 13 232Q8 240 0 240C8 190 6 150 3 108Z','#d9801a'); s.circle(0,222,5,'#7a3d10'); s.path('M-8 120C-7 150 -11 180 -8 206',stroke='#ffe0a0',sw=4)
    s.rect(-42,66,84,46,'#dfe7fb',r=6); s.rect(10,66,32,46,'#9fb0d8',r=6); s.path('M-42 78H42M-42 100H42',stroke='#7f90bd',sw=4); s.rect(-34,70,8,38,'#ffffff',r=3)
    BR='M-41 68C-46 44 -50 24 -46 2C-38 -6 -36 6 -30 -4C-24 -14 -20 2 -14 -6C-8 -16 -4 0 2 -8C8 -16 12 0 18 -7C24 -14 28 2 33 -3C40 -8 46 0 47 8C50 28 45 48 41 68Z'
    s.path(BR,'#ff3347'); inside(s,BR,('M12 -30C20 10 16 40 10 70H60V-30Z','#c4202f'),('M-60 50Q0 62 60 50V80H-60Z','#5a2a1c')); s.path('M-32 14C-34 28 -32 40 -30 48M-18 10V40',stroke='#ff9a94',sw=5)
s.glove(*H1,KS)
def drop(x,y,z,col='#ff3347'): s.path(f'M{f1(x)} {f1(y-z*1.5)}C{f1(x+z*.3)} {f1(y-z*.8)} {f1(x+z)} {f1(y-z*.2)} {f1(x+z)} {f1(y+z*.25)}A{f1(z)} {f1(z)} 0 0 1 {f1(x-z)} {f1(y+z*.25)}C{f1(x-z)} {f1(y-z*.2)} {f1(x-z*.3)} {f1(y-z*.8)} {f1(x)} {f1(y-z*1.5)}Z',col); s.ellipse(x-z*.35,y+z*.2,z*.22,z*.34,'#ffb3b0')
drop(578,566,9); drop(590,612,7); drop(571,662,5.5)
for x,y,rx,q in ((684,872,17,'#ff3347'),(706,866,6,'#ff3347'),(652,850,8,'#ffd23f')): s.ellipse(x,y,rx,rx*.36,q); s.ellipse(x-rx*.3,y-rx*.1,rx*.3,rx*.09,lighten(q,.5))
s.save('/home/user/sky-book/art/florida-islam-1.svg')
