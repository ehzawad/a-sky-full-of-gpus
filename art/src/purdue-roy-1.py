import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A giant rainforest tree at dusk, seen close. A glowing photo at the top sends flashes to a first level of fireflies. Their bellies are gauges:
# at the red mark a firefly flashes, and its flashes fall to the next level. Chip sets that level's mark at the top of the light left by the
# strongest burst (the firefly that got the most flashes at once). The level below is dark and has no marks yet.
s=Scene('purdue-roy-1','copper',title='Fireflies in a giant tree pass flashes down, level by level',
 desc='A giant rainforest tree at dusk. A glowing photo of a sailboat hangs at the top and drops flashes on a row of small fireflies with glass bellies. Those whose light has reached a red hoop flash and drop flashes to three big fireflies on the next branch. The middle one got the most flashes, and Chip, in a climbing helmet, sets the red hoop at the top of its light. In the dark below, a third row of fireflies sleeps with empty bellies and no hoops.')
c=s.c; cos,sin,rad=math.cos,math.sin,math.radians; RED='#ff2338'

# ================================================================ helpers
def bez(p,first='M'):
    """smooth path through points"""
    q=[p[0]]+list(p)+[p[-1]]; d=f'{first}{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(1,len(q)-2):
        a,b,e,g=q[i-1:i+3]; d+=f'C{f1(b[0]+(e[0]-a[0])/6)} {f1(b[1]+(e[1]-a[1])/6)} {f1(e[0]-(g[0]-b[0])/6)} {f1(e[1]-(g[1]-b[1])/6)} {f1(e[0])} {f1(e[1])}'
    return d
def agrad(stops,kind='radial',geo='cx=".5" cy=".5" r=".5"'):
    """fading gradient: stops = (offset, colour, opacity)"""
    i=s._id('a'); s.defs.append(f'<{kind}Gradient id="{i}" {geo}>'+''.join(f'<stop offset="{f1(o*100)}%" stop-color="{k}" stop-opacity="{q}"/>' for o,k,q in stops)+f'</{kind}Gradient>'); return f'url(#{i})'
def symbol(name,draw):
    """draw once, reuse with use()"""
    keep=s.out; s.out=[]; draw(); g=''.join(s.out); s.out=keep; s.defs.append(f'<g id="purdueroy1{name}">{g}</g>')
def use(name,x,y,k=1,rot=0,flip=False,opacity=None): s.raw(f'<use href="#purdueroy1{name}" transform="translate({f1(x)} {f1(y)}) rotate({f1(rot)}) scale({"-" if flip else ""}{k:.3f} {k:.3f})"'+(f' opacity="{opacity}"' if opacity else '')+'/>')

# ---------------------------------------------------------------- leaves (attached at 0,0, tip pointing down, about 110 long)
def monstera(name,col,vein=None):
    R=[(0,0),(12,-20),(33,-26),(51,-12),(56,3),(23,13),(59,10),(67,25),(24,30),(63,34),(63,51),(19,47),(55,58),(48,73),(14,63),(40,78),(30,91),(8,80),(17,97),(0,114)]
    L=[(-x,y) for x,y in R[::-1]]; vein=vein or lighten(col,.28)
    def go():
        s.path(bez(R)+bez(L[1:],'L')+'Z',col); s.path(bez(R)+'L0 0Z',darken(col,.26))
        s.path('M0 -2Q2 50 0 108'+''.join(f'M0 {a}Q{m*bx*.5} {by-10} {m*bx} {by}' for m in (-1,1) for a,bx,by in ((4,44,-8),(18,54,18),(34,52,42),(52,42,64),(70,26,83))),stroke=vein,sw=2.6)
    symbol(name,go)
def frond(name,col,n=15,L=150):
    """a palm frond with a bent spine"""
    def go():
        P=lambda t:(26*sin(t*2.2),L*t); d=['','']
        for i in range(n):
            t=.08+.9*i/n; x,y=P(t); l=L*.42*sin(math.pi*min(1,.22+t*.80))+8
            for j,m in enumerate((-1,1)):
                a=rad(90-m*(62-26*t)); tx,ty=x+l*cos(a),y+l*sin(a); nx,ny=-sin(a)*5.6,cos(a)*5.6; d[j]+=f'M{f1(x)} {f1(y)}Q{f1((x+tx)/2+nx)} {f1((y+ty)/2+ny)} {f1(tx)} {f1(ty)}Q{f1((x+tx)/2-nx)} {f1((y+ty)/2-ny)} {f1(x)} {f1(y)}Z'
        s.path(d[0],col); s.path(d[1],darken(col,.24)); s.path(bez([P(t/8) for t in range(9)]),stroke=lighten(col,.25),sw=3)
    symbol(name,go)
def banana(name,col):
    def go():
        R=[(0,0),(16,18),(26,42),(27,54),(11,55),(28,66),(29,86),(27,101),(10,100),(24,113),(14,132),(0,150)]; L=[(0,150),(-14,132),(-25,106),(-28,86),(-12,84),(-28,74),(-28,50),(-24,38),(-9,36),(-21,27),(-14,16),(0,0)]
        s.path(bez(R)+bez(L[1:],'L')+'Z',col); s.path(bez(R)+'L0 0Z',darken(col,.24))
        s.path('M0 0V146'+''.join(f'M0 {y}L{m*w} {y+15}' for m,y,w in ((1,20,13),(1,34,18),(1,64,20),(1,80,20),(1,112,14),(-1,20,11),(-1,48,19),(-1,62,19),(-1,92,19),(-1,108,14))),stroke=lighten(col,.26),sw=2.4)
    symbol(name,go)
def heart(name,col):
    def go():
        s.path('M0 6C-6 -10 -30 -8 -26 14C-22 34 -6 44 0 56C6 44 22 34 26 14C30 -8 6 -10 0 6Z',col); s.path('M0 6C6 -10 30 -8 26 14C22 34 6 44 0 56Z',darken(col,.22)); s.path('M0 8V46',stroke=lighten(col,.3),sw=2.5)
    symbol(name,go)
monstera('m1','#168a86'); monstera('m2','#0f6a70'); monstera('m3','#0b4a55'); monstera('m4','#2fa56f'); monstera('m5','#0a323d',vein='#135260')
frond('f1','#1c9a8c'); frond('f2','#0e5a64'); frond('f3','#58b86a'); frond('f4','#0a3a46')
banana('b1','#1f9e7c'); banana('b2','#0f6670'); banana('b3','#0a3541'); heart('h1','#3fbf7f'); heart('h2','#1b9b8f'); heart('h3','#11636b')

# ================================================================ dusk behind the tree
s.sky('#0b3644','#155564','#9a5a4c','#ee8542','#ffb866','#e08446','#5c4a48','#0c3540')
s.circle(520,610,245,'#ffcf7d',opacity=.28); s.circle(520,610,190,'#ffd98c',opacity=.45); s.circle(520,610,142,'#ffe9a8')
for x,y,w,q in ((250,470,300,'#f6a25a'),(330,496,190,'#ffc98a'),(1420,440,330,'#f3985a'),(1330,470,210,'#ffc98a'),(1260,560,190,'#ffcf92'),(110,560,220,'#ffcf92')): s.rect(x-w/2,y,w,18,q,r=9,opacity=.8)
q=random.Random(5)
for k in range(46):
    x,y=q.uniform(20,1580),q.uniform(10,250)
    if not 480<x<700 or not 30<y<125: s.circle(x,y,q.uniform(1.6,3.4),'#ffffff',opacity=f1(q.uniform(.5,1)))
def crown(x,y,w,col,h=260):
    """a tall umbrella tree far away"""
    s.path(f'M{x-w*.03} {y}Q{x-w*.02} {y+h*.5} {x-w*.06} {y+h}H{x+w*.06}Q{x+w*.02} {y+h*.5} {x+w*.03} {y}Z',darken(col,.12)); s.path(f'M{x} {y+40}Q{x-w*.2} {y+10} {x-w*.3} {y-6}M{x} {y+40}Q{x+w*.2} {y+10} {x+w*.3} {y-6}',stroke=darken(col,.12),sw=w*.03)
    s.path(f'M{x-w*.52} {y}C{x-w*.56} {y-w*.13} {x-w*.40} {y-w*.17} {x-w*.33} {y-w*.13}C{x-w*.28} {y-w*.27} {x-w*.08} {y-w*.28} {x-w*.03} {y-w*.20}C{x+w*.04} {y-w*.31} {x+w*.25} {y-w*.27} {x+w*.28} {y-w*.14}C{x+w*.40} {y-w*.19} {x+w*.56} {y-w*.12} {x+w*.52} {y}C{x+w*.30} {y+w*.05} {x-w*.30} {y+w*.05} {x-w*.52} {y}Z',col)
crown(330,560,230,'#d9793f'); crown(1290,545,250,'#d9793f'); crown(1520,500,300,'#bd5f3c',h=340); crown(60,520,280,'#bd5f3c',h=320)
def bush(y,col,seed,n=15,r=(44,86)):
    q=random.Random(seed); d=f'M-20 1010V{y}'; x=-20
    while x<1640: w=q.uniform(*r); d+=f'a{f1(w/2)} {f1(w*.42)} 0 0 1 {f1(w)} {f1(q.uniform(-10,10))}'; x+=w
    s.path(d+f'L1660 {y}V1010Z',col)
bush(655,'#a3503f',1); bush(700,'#5f4a4b',2); bush(750,'#24535a',3); bush(810,'#123f49',4); bush(880,'#0b303b',6)

# ================================================================ the giant tree
TL=[(716,-20),(708,160),(694,340),(668,520),(632,680),(596,820),(560,920),(520,1020)]; TR=[(1096,-20),(1104,160),(1120,340),(1146,520),(1180,680),(1214,820),(1252,920),(1296,1020)]
trunk=bez(TL)+bez(TR[::-1],'L')+'Z'; tc=s.clip(f'<path d="{trunk}"/>')
s.path(trunk,s.grad('#6b3329','#8f4328','#a24d2c','#8a4029','#41262f','#1c2733')); s.raw(f'<g clip-path="{tc}">')
s.path(bez([(1000,-20),(1010,160),(1022,340),(1040,520),(1066,680),(1090,820),(1116,920),(1150,1020)])+'L1340 1020V-20Z','#2f1a33',opacity=.42)
s.path(bez([(716,-20),(708,160),(694,340),(668,520),(632,680),(596,820),(560,920),(520,1020)])+'L566 1020'+bez([(604,920),(640,820),(674,680),(706,520),(730,340),(742,160),(748,-20)],'L')+'Z','#e58a4b',opacity=.55)
for a,b,w,col in ((790,-60,9,'#6a2f26'),(850,-20,13,'#6a2f26'),(905,0,9,'#5e2a26'),(962,26,13,'#5a2827'),(1050,60,10,'#4a2229'),(760,-90,8,'#c4683a'),(826,-40,7,'#b55f38'),(935,12,7,'#a85735')):   # bark ridges
    s.path(bez([(a,-20),(a+b*.10,160),(a+b*.24+8,340),(a+b*.5-6,520),(a+b*.85+6,680),(a+b*1.25,820),(a+b*1.7,1020)]),stroke=col,sw=w)
s.raw('</g>')

# ================================================================ fireflies (from the character sheet)
GLOW=agrad(((0,'#fff6b8',.95),(.30,'#ffdf5a',.62),(.62,'#ffae3a',.24),(1,'#ff8a3a',0)))
LIGHT=s.grad('#ffee8a','#ffd23a','#ff8f26'); LIGHTF=s.grad('#fffde8','#fff08a','#ffb93a')
DARKB=s.grad('#3a2460','#241545'); BC=s.clip('<ellipse cx="0" cy="0" rx="100" ry="106"/>')
def pulse(x,y,rot=0,k=1):
    """one flash on its way down; all of them are alike. rot leans its tail"""
    with s.at(x,y,k,rot):
        s.circle(0,0,40,GLOW); s.path('M-7 -6Q-4 -34 0 -62Q4 -34 7 -6Z','#ffe67a',opacity=.85)
        z,e=20,6.4; s.path(f'M0 {-z}L{e} {-e}L{z} 0L{e} {e}L0 {z}L{-e} {e}L{-z} 0L{-e} {-e}Z','#fff3a0'); s.circle(0,0,8.5,'#ffffff')
def star(x,y,k):
    """the flash itself, behind the firefly"""
    s.circle(x,y,300*k,GLOW); d=''
    for j in range(20):
        a=2*math.pi*(j+.5)/20; b=a+math.pi/20; r1=(268 if j%2 else 222)*k; r2=168*k; d+=('M' if j==0 else 'L')+f'{f1(x+r1*cos(a))} {f1(y+r1*sin(a))}L{f1(x+r2*cos(b))} {f1(y+r2*sin(b))}'
    s.path(d+'Z','#ffe67a'); s.circle(x,y,176*k,'#fff6c4')
COLS={'v':(('#4b2f8f','#6a4bbb','#33206b'),('#5a3aa6','#7a59cc','#432983')),'r':(('#a3245f','#cc4a86','#7a1850'),('#8a2a6a','#b04c8e','#6a1c56')),'t':(('#12707f','#2b9aa3','#0b505f'),('#1b5f86','#3a86ad','#12466a'))}
def firefly(x,y,k=1,fill=.5,mark=.6,flash=False,dark=False,mood='happy',look=(0,0),flip=False,rot=0,arms='both',col='v'):
    """x,y = middle of the belly (100 units wide each way at k=1). fill, mark: 0 (bottom) .. 1 (top) of the belly"""
    P =COLS[col][0] if not dark else ('#1f485c','#306074','#163748')
    ED=('#ffe0a6' if not dark else '#5c8894'); CO=('#ff8f4f','#ffb27d','#d9622f') if not dark else ('#2f4d5c','#3f5f6e','#223e4c')
    HD=COLS[col][1] if not dark else ('#2c5a72','#3f7189','#1d4154')
    fy=lambda v: 106-212*v
    if fill>.05 and not dark and not flash: s.circle(x,y+20*k,(170+130*fill)*k,GLOW,opacity=.9)
    with s.at(x,y,k,rot,flip):
        for m in (-1,1):
            s.path(f'M{m*40} -96C{m*110} -190 {m*205} -196 {m*222} -150C{m*232} -104 {m*150} -58 {m*60} -66Z','#c9f4ee' if not dark else '#3f6a78',opacity=.72 if not dark else .5)
            s.path(f'M{m*58} -88Q{m*140} -140 {m*208} -150M{m*62} -78Q{m*130} -96 {m*188} -104',stroke='#8fd3d0' if not dark else '#33596a',sw=4)
        for m in (-1,1):
            s.path(f'M{m*22} -112C{m*92} -142 {m*166} -96 {m*170} -8C{m*172} 62 {m*132} 104 {m*88} 92L{m*40} -20Z',ED)
            s.path(f'M{m*26} -102C{m*90} -128 {m*154} -88 {m*158} -8C{m*160} 52 {m*126} 92 {m*90} 80L{m*40} -20Z',P[0] if m<0 else P[2])
            s.path(f'M{m*96} -96Q{m*140} -62 {m*142} 0',stroke=P[1] if m<0 else P[0],sw=8)
        for m in (-1,1): s.path(f'M{m*48} 78Q{m*70} 98 {m*66} 106',stroke=HD[2],sw=13); s.path(f'M{40 if m>0 else -88} 114a24 15 0 0 1 48 0Z',HD[0])
        s.ellipse(0,0,100,106,DARKB if not dark else '#0f2b37')
        if fill>.02:
            v=fy(fill); w=100*math.sqrt(max(0,1-(v/106)**2)); s.raw(f'<g clip-path="{BC}">'); s.rect(-104,v,208,108-v,LIGHTF if flash else LIGHT)
            s.path(f'M60 {f1(v)}H100V106H0C{f1(44)} {f1(106-(106-v)*.22)} 72 {f1(v+(106-v)*.38)} 60 {f1(v)}Z','#ff8a1f',opacity=.26); s.raw('</g>'); s.ellipse(0,v,w-1,w*.15,'#fffce0')
        for u in (-44,2,48):
            w=100*math.sqrt(1-(u/106)**2); s.path(f'M{f1(-w)} {u}Q0 {f1(u+w*.36)} {f1(w)} {u}',stroke='#1d1238' if not dark else '#081f28',sw=4,opacity=.16 if not dark else .5)
        s.raw(f'<ellipse cx="0" cy="0" rx="100" ry="106" fill="none" stroke="{"#d8f7f0" if not dark else "#6b9aa6"}" stroke-width="6"/>')
        s.path('M-76 -46Q-62 -76 -34 -87',stroke='#ffffff',sw=10,opacity=.95 if not dark else .3)
        if mark is not None:
            v=fy(mark); w=100*math.sqrt(1-(v/106)**2)+3
            s.path(f'M{f1(-w)} {f1(v)}Q0 {f1(v+w*.32)} {f1(w)} {f1(v)}',stroke='#a80f2c',sw=19); s.path(f'M{f1(-w)} {f1(v-2)}Q0 {f1(v-2+w*.32)} {f1(w)} {f1(v-2)}',stroke=RED,sw=14); s.path(f'M{f1(-w*.8)} {f1(v+4)}Q{f1(-w*.4)} {f1(v+w*.13)} 0 {f1(v+w*.145)}',stroke='#ff9a9a',sw=4)
            for m in (-1,1): s.circle(m*w,v,12,'#a80f2c'); s.circle(m*w-1.5,v-1.5,9,RED)
        s.path('M-84 -112C-88 -170 -50 -196 0 -196C50 -196 88 -170 84 -112C60 -84 -60 -84 -84 -112Z',ED); s.path('M-74 -114C-78 -162 -44 -186 0 -186C44 -186 78 -162 74 -114C52 -92 -52 -92 -74 -114Z',CO[0]); s.path('M20 -185C52 -178 77 -156 74 -114C62 -100 40 -94 24 -92C50 -120 48 -160 20 -185Z',CO[2]); s.path('M-60 -134Q-54 -160 -28 -170',stroke=CO[1],sw=8)
        for m in (-1,1): s.path(f'M{m*16} -158Q{m*26} -204 {m*62} -210',stroke=HD[2],sw=8); s.circle(m*64,-210,10,HD[1] if m<0 else HD[0])
        s.ellipse(0,-116,56,50,HD[0]); s.path('M22 -162C48 -152 58 -132 56 -112C54 -88 30 -68 4 -66C30 -84 42 -124 22 -162Z',HD[2]); s.path('M-42 -126Q-38 -146 -22 -153',stroke=HD[1],sw=7)
        if mood=='sleep':
            for m in (-1,1): s.path(f'M{m*22-13} -120q13 11 26 0',stroke='#a9d3d8',sw=6)
            s.path('M-6 -92q6 5 12 0',stroke='#a9d3d8',sw=5)
        else:
            for m in (-1,1):
                s.circle(m*22,-122,20,'#ffffff'); s.circle(m*22+look[0],-122+look[1],11.5,NIGHT); s.circle(m*22+look[0]-4,-122+look[1]-5,4,'#ffffff'); s.ellipse(m*40,-96,8,5,'#ff8fb0',opacity=.9)
            if mood=='wow': s.ellipse(0,-88,7,9,'#2a0f33')
            elif mood=='joy': s.path('M-14 -95h28q-2 18 -14 18t-14 -18Z','#2a0f33'); s.path('M-7 -82q7 -5 14 0q-3 5 -7 5t-7 -5Z','#ff8fa8')
            else: s.path('M-12 -93q12 12 24 0',stroke='#2a0f33',sw=5)
        for m in (-1,1):
            if arms=='right' and m<0: continue
            s.path(f'M{m*60} -78Q{m*124} -70 {m*92} -36',stroke=HD[2],sw=11); s.circle(m*90,-34,9,HD[1] if m<0 else HD[0])

# ================================================================ branches
def limb(top,bot,lit='#c96f3f',base='#8a4129',low='#4a2428'):
    d=bez(top)+bez(bot[::-1],'L')+'Z'; s.path(d,base); mid=[((a+e)/2,b*.42+g*.58) for (a,b),(e,g) in zip(top,bot)]; s.path(bez(mid)+bez(bot[::-1],'L')+'Z',low); s.path(bez(top),stroke=lit,sw=7)
def moss(p,seed,col='#3fae72',step=26,drop=(8,26)):
    """moss that hangs over the top edge of a branch, thin at both ends"""
    q=random.Random(seed); X0,X1=p[0][0],p[-1][0]; ya=lambda x: next((b+(g-b)*(x-a)/((e-a) or 1) for (a,b),(e,g) in zip(p,p[1:]) if a<=x<=e),p[-1][1])
    f=lambda x: min(1,1.6*sin(math.pi*max(0,min(1,(x-X0)/(X1-X0)))))
    n=9; up=[(X0+(X1-X0)*j/n,ya(X0+(X1-X0)*j/n)-9*f(X0+(X1-X0)*j/n)) for j in range(n+1)]; d=bez(up); x=X1
    while x>X0+1:
        w=min(step*q.uniform(.7,1.3),x-X0); h=q.uniform(*drop)*(.25+.75*f(x-w/2)); d+=f'C{f1(x-w*.1)} {f1(ya(x)+h*1.35)} {f1(x-w*.9)} {f1(ya(x)+h*1.35)} {f1(x-w)} {f1(ya(x-w)+3*f(x-w))}'; x-=w
    s.path(d+'Z',darken(col,.10)); s.path(bez(up[1:-1]),stroke=lighten(col,.28),sw=5)
# upper branch, with its shadow on the trunk
UT=[(300,398),(450,372),(680,350),(905,342),(1130,350),(1360,372),(1510,398)]; UB=[(300,404),(450,396),(680,381),(905,378),(1130,381),(1360,396),(1510,404)]
s.raw(f'<g clip-path="{tc}">'); s.path(bez([(x,y+4) for x,y in UT])+bez([(x,y+26) for x,y in UB[::-1]],'L')+'Z','#2f1a33',opacity=.45); s.raw('</g>')

# ================================================================ the photo at the top
def photo(x,y,w,h,rot):
    s.circle(x,y+20,330,agrad(((0,'#fff3c0',.75),(.45,'#ffd98a',.34),(1,'#ffb866',0))))
    with s.at(x,y,1,rot):
        s.rect(-w/2-8,-h/2,w+28,h+18,NIGHT,r=14,opacity=.3); s.rect(-w/2-14,-h/2-14,w+28,h+28,'#fff8e6',r=14); s.path(f'M{w/2+11} {-h/2+20}V{h/2}a11 11 0 0 1 -11 11H{-w/2+20}',stroke='#f0cf9a',sw=6)
        cp=s.clip(f'<rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="6"/>'); s.raw(f'<g clip-path="{cp}">')
        s.rect(-w/2,-h/2,w,h,s.grad('#6fd3ee','#bff0ee','#fff0c2')); s.circle(w*.30,-h*.16,24,'#ffd34f'); s.cloud(-w*.30,-h*.16,86,shade=False); s.cloud(w*.42,h*.02,60,shade=False,opacity=.9)
        s.rect(-w/2,h*.20,w,h*.4,'#17a3a3'); s.path(f'M{-w/2} {h*.28}q18 -9 36 0t36 0t36 0t36 0t36 0t36 0t36 0t36 0t36 0t36 0t36 0V{h}H{-w/2}Z','#0f7f8c')
        s.path(f'M-52 {h*.21}H56Q48 {h*.40} 22 {h*.40}H-20Q-44 {h*.40} -52 {h*.21}Z','#c8502f'); s.path(f'M10 {h*.21}H56Q48 {h*.40} 22 {h*.40}H-4Q12 {h*.33} 10 {h*.21}Z','#9c3a28'); s.rect(-3,-h*.44,6,h*.65,'#6b3329')
        s.path(f'M8 {-h*.42}Q58 {-h*.10} 60 {h*.14}H8Z','#ff8a4a'); s.path(f'M8 {-h*.42}Q58 {-h*.10} 60 {h*.14}H40Q36 {-h*.16} 8 {-h*.42}Z','#e06a34'); s.path(f'M-8 {-h*.36}Q-44 {-h*.06} -48 {h*.14}H-8Z','#ffffff'); s.path(f'M-8 {-h*.36}Q-16 {-h*.02} -18 {h*.14}H-8Z','#e6dcef')
        s.path(f'M{-w/2+10} {h*.12}V{-h/2+10}H{-w/2+70}',stroke='#ffffff',sw=6,opacity=.8); s.raw('</g>')
PX,PY=905,91

# ================================================================ leaves behind, top corners
def orchid(x,y,k=1,rot=0,col='#ff8fc0'):
    with s.at(x,y,k,rot):
        for a in (0,72,144,216,288): s.path(f'M0 0C{f1(-15*cos(rad(a))+10*sin(rad(a)))} {f1(-15*sin(rad(a))-10*cos(rad(a)))} {f1(-14*cos(rad(a))+32*sin(rad(a)))} {f1(-14*sin(rad(a))-32*cos(rad(a)))} {f1(33*sin(rad(a)))} {f1(-33*cos(rad(a)))}C{f1(14*cos(rad(a))+32*sin(rad(a)))} {f1(14*sin(rad(a))-32*cos(rad(a)))} {f1(15*cos(rad(a))+10*sin(rad(a)))} {f1(15*sin(rad(a))-10*cos(rad(a)))} 0 0Z',col if a not in (72,144) else darken(col,.12))
        s.circle(0,0,9,'#a3245f'); s.circle(0,3,5,'#ffd34f')
use('f2',-20,150,2.0,-62); use('m3',70,-70,2.7,-14); use('b2',290,-50,1.7,8); use('m2',-40,40,2.3,-58); use('b1',165,-40,1.75,-20); use('m1',10,-60,2.1,-34)
use('f2',1620,150,2.0,62,flip=True); use('m3',1530,-70,2.7,14,flip=True); use('b2',1310,-50,1.7,-8); use('m2',1640,40,2.3,58,flip=True); use('b1',1435,-40,1.75,20); use('m1',1590,-60,2.1,34,flip=True)
for x,y,k,r in ((1386,172,1.0,20),(1436,204,.9,-14),(1476,172,.72,40)): orchid(x,y,k,r)
for x in (772,1038): s.path(f'M{x} {PY-54}Q{x+8} -10 {x-4} -30',stroke='#2f7f5f',sw=9)
photo(PX,PY,330,120,-1.5)
for x,y,r in ((780,10,20),(764,30,-50),(1030,10,-20),(1048,34,50)): use('h1',x,y,.5,r)

# ================================================================ level 1: marks are set
s.circle(905,690,470,GLOW,opacity=.85)          # warm light of the big belly on the trunk, behind level 1
yt=lambda x: next(b+(g-b)*(x-a)/(e-a) for (a,b),(e,g) in zip(UT,UT[1:]) if a<=x<=e)
K1=.40; U=.155                       # U: light left in a belly by one flash
L1=[(430,None,'joy','r'),(620,2*U,'happy','t'),(810,None,'joy','v'),(1000,None,'joy','r'),(1190,3*U,'happy','t'),(1380,None,'joy','v')]; MARK=4*U
for x,f,md,col in L1:
    if f is None: star(x,yt(x)-K1*112,K1)
for x,y,k,r,n in ((330,398,.66,8,'m4'),(312,398,.40,50,'b1'),(1482,398,.66,-8,'m4'),(1500,398,.40,-50,'b1')): use(n,x,y,k,r)
limb(UT,UB)
for x,sd in ((520,1),(715,4),(905,2),(1100,5),(1290,3)): moss([(x-46,yt(x-46)),(x,yt(x)),(x+46,yt(x+46))],sd,drop=(5,15),step=18)
s.path(bez([(x,yt(x)-K1*112+K1*(106-212*MARK)) for x,*_ in L1]),stroke='#a80f2c',sw=5)          # one mark for the whole level
for x,f,md,col in L1: firefly(x,yt(x)-K1*112,K1,fill=f or MARK,mark=MARK,flash=f is None,mood=md,look=(0,-6) if f else (0,0),col=col)
for x,y,r in ((523,202,58),(668,184,40),(818,190,8),(992,190,-8),(1142,184,-40),(1287,202,-58)): pulse(x,y,r,.8)

# ================================================================ the dark below: the next level sleeps, no marks yet
s.raw(f'<g clip-path="{tc}">'); s.rect(480,840,860,170,agrad(((0,'#0c2832',.2),(.45,'#0c2832',.92),(1,'#0b2630',1)),'linear','x1="0" y1="0" x2="0" y2="1"')); s.raw('</g>')
LY=838; LT=[(-20,846),(200,840),(480,838),(760,836),(1060,836),(1340,840),(1620,848)]; LB=[(-20,896),(200,884),(480,886),(760,892),(1060,890),(1340,884),(1620,898)]
K3=.38
for x,md in ((70,'sleep'),(246,'sleep'),(566,'sleep'),(1240,'sleep'),(1404,'sleep'),(1566,'sleep')): firefly(x,1014-K3*112,K3,fill=0,mark=None,dark=True,mood=md)
def zed(x,y,k): s.path(f'M{x} {y}h{12*k}l{-12*k} {14*k}h{12*k}',stroke='#7fc4c9',sw=4*k)
for x,y in ((292,924),(612,924),(1284,924)): zed(x,y,1.05); zed(x+20,y-17,.72)

# ================================================================ level 2, with Chip
def ladder(x,y0,y1,w=54,col='#5b2b25',lit='#f0b26a'):
    for m in (-1,1): s.path(f'M{x+m*w/2} {y0}Q{x+m*w/2+6} {(y0+y1)/2} {x+m*w/2} {y1}',stroke=col,sw=8); s.path(f'M{x+m*w/2-2} {y0}Q{x+m*w/2+4} {(y0+y1)/2} {x+m*w/2-2} {y1}',stroke=lit,sw=3)
    y=y0+34
    while y<y1-8: s.rect(x-w/2-6,y,w+18,12,col,r=6); s.rect(x-w/2-6,y,w+18,5,lit,r=2.5); y+=46
ladder(404,376,840); ladder(404,880,1010,col='#1d2c36',lit='#3f6a74')
K2=1.25; BY=LY-K2*112; MY=BY+K2*(106-212*MARK)
air=s.clip(f'<rect x="-10" y="0" width="1620" height="{LY+4}"/>'); s.raw(f'<g clip-path="{air}">')
s.line(-10,MY,1610,MY,'#a80f2c',7); s.line(-10,MY-1.5,1610,MY-1.5,RED,3.5)
s.path(bez([(1108,392),(1136,500),(1164,600),(1186,700),(1202,840)]),stroke='#1b7f66',sw=8)
for x,y,r,n in ((1118,430,60,'h1'),(1136,486,-60,'h2'),(1148,548,56,'h1'),(1168,612,-50,'h1'),(1180,676,50,'h2'),(1194,744,-46,'h1')): use(n,x,y,.72,r)
firefly(160,BY,K2,fill=U,mark=MARK,look=(4,-7),mood='wow',col='r')
firefly(1440,BY,K2,fill=2*U,mark=MARK,look=(-4,-7),mood='happy',col='t')
firefly(905,BY,K2,fill=MARK,mark=MARK,look=(-8,6),mood='joy',arms='right')
s.raw('</g>')
# flashes on their way to level 2: one to the left, four to the middle at once, two to the right
for x,y,r in ((244,392,38), (772,424,-52),(820,394,-6),(990,394,6),(1026,420,50), (1360,398,4),(1442,410,-40)): pulse(x,y,r,.92)

# ---------------------------------------------------------------- the branch with its plants
def fern(x,y,k,rot,name='f3',flip=False): use(name,x,y,k,rot,flip)
for x,y,k,r,n in ((150,872,.50,18,'f1'),(168,874,.44,-16,'f3'),(1494,874,.46,14,'f3'),(1478,872,.50,-20,'f1'),(478,876,.42,12,'f1'),(1150,872,.44,-14,'f1')): fern(x,y,k,r,n)
limb(LT,LB)
q=random.Random(8)
for k in range(34):
    x=q.uniform(0,1590); y=q.uniform(850,874); w=q.uniform(30,110)
    if 330<x<800: continue
    s.path(f'M{f1(x)} {f1(y)}q{f1(w/2)} {f1(q.uniform(-5,5))} {f1(w)} 0',stroke=q.choice(['#6b3024','#a85a37','#6b3024']),sw=f1(q.uniform(3,5)))
lt=lambda x: next(b+(g-b)*(x-a)/(e-a) for (a,b),(e,g) in zip(LT,LT[1:]) if a<=x<=e)
for x,w,sd in ((262,84,11),(1180,92,12),(1580,64,13),(8,52,14),(744,44,15),(1068,46,16)): moss([(max(-20,x-w),lt(max(-20,x-w))),(x,lt(x)),(min(1620,x+w),lt(min(1620,x+w)))],sd,drop=(10,30),step=24)

# ---------------------------------------------------------------- Chip on the branch
CS=215; CX,CY,CR=562,LY-.825*CS+1,5; ck=CS/200; ca=rad(CR)
cp_=lambda u,v:(CX+ck*(u*cos(ca)-v*sin(ca)),CY+ck*(u*sin(ca)+v*cos(ca)))
CC='#17a3a3'
HX,HY=905-K2*(100*math.sqrt(1-((106-212*MARK)/106)**2)+3),MY       # left end of the hoop
s.line(HX-40,HY-3,HX,HY,'#a80f2c',18); s.line(HX-40,HY-5,HX,HY-2,RED,12)
la=cp_(-96,18); ra=cp_(96,18)
for x in (498,598): s.ellipse(x,LY+4,38,6,NIGHT,opacity=.35)
s.arm(*la,430,700,431,610,CS,color=CC)
s.chip(CX,CY,CS,pose='stand',mood='happy',color=CC,shoes='#ffd34f',rotate=CR,arms=False,look=(6,1),shadow=False)
s.arm(*ra,722,748,HX-36,HY-2,CS,color=CC)
s.glove(431,608,CS); s.glove(HX-36,HY-4,CS)
with s.at(CX,CY,ck,CR):                      # climbing helmet with a lamp
    s.path('M-100 -88C-104 -168 -54 -194 0 -194C54 -194 104 -168 100 -88Z','#e8486b'); s.path('M26 -191C70 -182 104 -152 100 -88H60C66 -130 56 -168 26 -191Z','#b92f56'); s.path('M-26 -190Q0 -198 26 -190V-88H-26Z','#fff4e4'); s.path('M8 -193Q18 -193 26 -190V-88H8Z','#ecd3bf')
    s.rect(-108,-100,216,18,'#fff4e4',r=9); s.rect(0,-100,108,18,'#ecd3bf',r=9); s.rect(-6,-100,40,18,'#ecd3bf'); s.path('M-82 -112Q-80 -150 -52 -170',stroke='#ff9db0',sw=9)
    s.circle(0,-128,27,'#3a2460'); s.circle(0,-128,19,'#ffe98a'); s.circle(-6,-134,6,'#ffffff')
for m in (-1,1): s.arrow(HX-36,HY-2+m*34,HX-36,HY-2+m*66,color='#ffffff',sw=9,head=22)
# spare hoops for the next level, on a hook of the ladder
for r in (24,2,-20):
    with s.at(404,704,1,r): s.raw(f'<ellipse cx="0" cy="42" rx="24" ry="38" fill="none" stroke="#a80f2c" stroke-width="12"/><ellipse cx="-1" cy="41" rx="24" ry="38" fill="none" stroke="{RED}" stroke-width="7.5"/>')
s.path('M404 690V712q0 9 -10 8',stroke='#ffe0a6',sw=7)

# ---------------------------------------------------------------- a tree frog who finds it all a bit bright
def frog(x,y,k=1):
    G,GL,GD='#86d64b','#b6f07a','#4fa53a'
    with s.at(x,y,k):
        s.ellipse(0,1,56,7,NIGHT,opacity=.3)
        for m in (-1,1): s.path(f'M{m*30} -4C{m*66} -4 {m*64} -44 {m*40} -44Z',GD if m>0 else G); s.path(f'M{m*36} -8C{m*56} -10 {m*56} -32 {m*42} -36',stroke=GD,sw=4)
        s.path('M-42 0C-52 -36 -36 -66 0 -66C36 -66 52 -36 42 0Z',G); s.path('M16 -64C46 -56 52 -26 42 0H14C34 -20 34 -48 16 -64Z',GD); s.path('M-24 0C-28 -26 -16 -34 0 -34C16 -34 28 -26 24 0Z','#f3fbc8')
        for m in (-1,1): s.circle(m*22,-68,16,G if m<0 else GD)
        s.path('M-22 -40Q0 -26 22 -40',stroke='#1d3a1c',sw=4.5); s.path('M-30 -50Q-34 -40 -34 -28',stroke=GL,sw=5)
        s.path('M-46 -72H-4L-7 -60Q-10 -50 -24 -50T-42 -60Z',NIGHT); s.path('M46 -72H4L7 -60Q10 -50 24 -50T42 -60Z',NIGHT); s.line(-6,-69,6,-69,NIGHT,6); s.path('M-37 -66l8 0M13 -66l8 0',stroke='#ffe98a',sw=5)
        for m in (-1,1):
            for j in (-1,0,1): s.path(f'M{m*30} -10L{m*30+j*11} -1',stroke='#ff9a4d',sw=6); s.circle(m*30+j*12,-1,5.5,'#ff9a4d')
frog(1172,LY+4,1.0)

# dusk closes in from the sides
s.rect(-2,-2,1604,1004,agrad(((0,'#071f29',.34),(.08,'#071f29',.12),(.17,'#071f29',0),(.84,'#071f29',0),(.93,'#071f29',.12),(1,'#071f29',.34)),'linear','x1="0" y1="0" x2="1" y2="0"'))

# ================================================================ words
s.tag(578,84,'Photo in',fill='#fff4e4',size=36,color=c.ink); s.path('M656 68L686 85L656 102Z','#fff4e4',stroke='#fff4e4',sw=6)
w=text_w('Marks set',36,700); s.rect(75,309,w+86,58,NIGHT,r=29,opacity=.25); s.rect(72,303,w+86,58,'#fff4e4',r=29); s.path('M300 316L330 333L300 350Z','#fff4e4',stroke='#fff4e4',sw=6); s.circle(102,332,21,'#12907a'); s.path('M92 333l7 8l14 -17',stroke='#ffffff',sw=7); s.label(131,332,'Marks set',size=36,color=c.ink,anchor='start')
s.path('M1080 416L1050 434L1080 450Z','#ffd34f',stroke='#ffd34f',sw=6); s.tag(1202,433,'Strongest burst',fill='#ffd34f',size=32,color=c.ink)
s.tag(566,876,'Setting the mark',fill='#cf1230',size=34,color='#ffffff')      # just clear of Chip's shoes
s.label(905,948,'Next level: no marks yet',size=38,color='#d8f3f0')
s.save('/home/user/sky-book/art/purdue-roy-1.svg')
