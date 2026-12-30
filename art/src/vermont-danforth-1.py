import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# One average day of mood as a ski mountain. The crest line is the real hourly curve of the paper (Figure 10), drawn extra tall:
# top at 5 to 6 am, 70 percent of the drop gone by noon, then an easy run to the low at 10 to 11 pm.
# The mountain is cut open: it is made of nothing but word flakes. The night lift carries sleepers back up.
s=Scene('vermont-danforth-1','evergreen',title='A day of mood, shaped like a ski slope',
  desc="Chip, in a long striped cap, skis down a steep snowy mountain that has the shape of a day's mood. The peak stands in the sunrise (5 to 6 am, mood 6.10). The run drops steeply to a sign for noon, then slopes gently to a low point under the stars (10 to 11 pm, mood 6.02). Chip grabs a big gold snowflake that says laughter 8.50. A blue one says hate 2.34. Sleepy people ride a night lift back up. The mountain is cut open and is made of gold and blue snowflakes.")
c=s.c; INK=c.ink; R=random.Random(11)
cos,sin,pi,rad=math.cos,math.sin,math.pi,math.radians
GOLD,GOLD2,BLUE,BLUE2='#ffd23f','#e8961a','#3f9bff','#1f5fd0'

# ================================================================== helpers
def lg(stops,x1,y1,x2,y2):
    """linear gradient in canvas units; stops = [(offset, colour[, opacity])]"""
    i=s._id('s'); st=''.join(f'<stop offset="{q[0]}" stop-color="{q[1]}"'+(f' stop-opacity="{q[2]}"' if len(q)>2 else '')+'/>' for q in stops)
    s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>'); return f'url(#{i})'
def rg(col,o0,mid=.5,om=.45):
    """round glow that fades to nothing"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*om:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def smooth(P,closed=False,k=1/6):
    n=len(P); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        a=P[(i-1)%n] if closed or i>0 else P[0]; p=P[i]; q=P[(i+1)%n]; b=P[(i+2)%n] if closed or i+2<n else P[-1]
        d+=f'C{f1(p[0]+(q[0]-a[0])*k)} {f1(p[1]+(q[1]-a[1])*k)} {f1(q[0]-(b[0]-p[0])*k)} {f1(q[1]-(b[1]-p[1])*k)} {f1(q[0])} {f1(q[1])}'
    return d+('Z' if closed else '')
def star4(x,y,z,col='#ffffff',op=None):
    e=z*.26; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)

# ================================================================== the real curve: share of the drop used up at each hour (dots of Figure 10)
HR={1.5:.791,2.5:.605,3.5:.380,4.5:.140,5.5:0,6.5:.033,7.5:.128,8.5:.247,9.5:.383,10.5:.554,11.5:.671,12.5:.740,13.5:.776,14.5:.791,15.5:.798,16.5:.814,17.5:.821,18.5:.832,19.5:.867,20.5:.926,21.5:.967,22.5:1.0,23.5:.941,24.5:.829,25.5:.791,26.5:.605,27.5:.380}
X0,KX,Y0,HT=215,68,300,490
T=sorted(HR); XS=[X0+(t-5.5)*KX for t in T]; YS=[Y0+HR[t]*HT for t in T]
def slopes():
    """monotone cubic: the curve passes every dot and never overshoots, so the run never climbs before 11 pm"""
    n=len(XS); d=[(YS[i+1]-YS[i])/(XS[i+1]-XS[i]) for i in range(n-1)]; m=[d[0]]+[0 if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i]) for i in range(1,n-1)]+[d[-1]]; return m
MS=slopes()
def Y(x):
    x=max(XS[0],min(XS[-1],x)); i=max(0,min(len(XS)-2,int((x-XS[0])//KX))); h=XS[i+1]-XS[i]; u=(x-XS[i])/h
    return (2*u**3-3*u*u+1)*YS[i]+(u**3-2*u*u+u)*h*MS[i]+(-2*u**3+3*u*u)*YS[i+1]+(u**3-u*u)*h*MS[i+1]
def Xt(t): return X0+(t-5.5)*KX
def crest(dx=0,dy=0,i0=0,i1=None):
    """the curve as an exact path, moved by dx,dy"""
    i1=len(XS)-1 if i1 is None else i1; d=f'M{f1(XS[i0]+dx)} {f1(YS[i0]+dy)}'
    for i in range(i0,i1):
        h=(XS[i+1]-XS[i])/3; d+=f'C{f1(XS[i]+h+dx)} {f1(YS[i]+MS[i]*h+dy)} {f1(XS[i+1]-h+dx)} {f1(YS[i+1]-MS[i+1]*h+dy)} {f1(XS[i+1]+dx)} {f1(YS[i+1]+dy)}'
    return d
DX,DY=-64,96                                              # the depth of the run: its near edge lies down and to the left
def on(t,d=.5): x=Xt(t); return x+DX*d,Y(x)+DY*d           # a point on the snow: hour t, d=0 far edge .. 1 near edge
LOW=T.index(22.5); XL=XS[LOW]+DX; YL=YS[LOW]+DY
YARD=f'C{f1(XL+70)} {f1(YL)} {f1(XL+120)} {f1(YL-14)} {f1(XL+200)} {f1(YL-10)}S{f1(XL+330)} {f1(YL-2)} 1664 {f1(YL-4)}'
def near(x):
    if x<=XL: return Y(x-DX)+DY
    return YL-10*min(1,(x-XL)/140)
def ang(t): x=Xt(t); return math.degrees(math.atan2(Y(x+6)-Y(x-6),12))

# ================================================================== sky: from dawn on the left to night on the right
SKY=[(0,'#f9737a'),(.09,'#ff8f78'),(.20,'#ffbd86'),(.31,'#ffe2a4'),(.42,'#a9dfc0'),(.54,'#45b5aa'),(.66,'#167b8c'),(.79,'#0f4c70'),(.90,'#16305f'),(1,'#1b1c50')]
s.rect(-2,-2,1604,1004,lg(SKY,0,420,1600,180))
s.circle(215,300,520,rg('#ffe08f',.85)); RAY=rg('#fff6d8',.42,.45,.5); q=''
for k in range(20):
    a,b=2*pi*(k+.27)/20,2*pi*(k+.77)/20; q+=f'M215 300L{f1(215+900*cos(a))} {f1(300+900*sin(a))}L{f1(215+900*cos(b))} {f1(300+900*sin(b))}Z'
s.path(q,RAY)
s.circle(215,296,176,'#ffd36a',opacity=.45); s.circle(215,296,136,s.grad('#ffe27a','#ffb03a','#ff8a3c'))
r=random.Random(3)
for _ in range(120):
    x=1600-abs(r.gauss(0,1))*300; y=r.uniform(4,560); a=(x-900)/500
    if a>.05: s.circle(x,y,r.uniform(1.4,3.6),'#ffffff',opacity=f1(min(1,max(.25,a))*r.uniform(.6,1)))

# ================================================================== the shoulder behind the run: evergreen forest, warm on the left, blue on the right
def tod(x,L):
    """colour at x from a list of (x, colour) stops: the light of the hour"""
    for (a,p),(b,q) in zip(L,L[1:]):
        if x<=b: return mix(p,q,max(0,(x-a)/(b-a)))
    return L[-1][1]
CAB=lambda x: 176+(x-300)*.358                             # the cable of the lift
RIDGE=[(250,345),(330,352),(420,352),(520,372),(620,398),(720,440),(820,470),(930,505),(1040,545),(1150,580),(1270,622),(1390,668),(1500,706),(1640,740)]
FAR=[(300,350),(392,300),(470,330),(560,262),(640,318),(716,300),(790,352),(880,318),(960,392),(1050,372),(1130,440),(1230,404),(1320,476),(1420,448),(1510,520),(1640,470)]
s.path('M'+'L'.join(f'{x} {y}' for x,y in FAR)+'V800H300Z',lg([(0,'#ffd9a3'),(.25,'#a5d9b4'),(.5,'#3f9f9c'),(.75,'#1b5f7c'),(1,'#1f2f66')],300,0,1600,0))
for i in range(1,len(FAR)-1):                               # every far peak: lit left side, shaded right side, snow on top
    (a,b),(x,y),(e,g)=FAR[i-1:i+2]
    if y<b and y<g:
        s.poly([(x,y),(e,g),(e+10,g+170),(x+14,y+190),(x+24,y+96),(x-4,y+52)],tod(x,[(300,'#e9bd8f'),(620,'#7fbfa2'),(950,'#2f8a8e'),(1280,'#164f70'),(1640,'#18265a')]))
        sl=(b-y)/(x-a); sr=(g-y)/(e-x); u,v=34,30; hi=tod(x,[(300,'#fffaf0'),(900,'#d5f1ec'),(1600,'#a9b8ec')]); lo=tod(x,[(300,'#f3d9bd'),(900,'#92c9c9'),(1600,'#6d7fc4')])
        s.poly([(x,y),(x-u,y+u*sl),(x-u*.62,y+u*sl*.86+7),(x-u*.42,y+u*sl+15),(x-u*.12,y+22),(x+2,y+34)],hi); s.poly([(x,y),(x+2,y+34),(x+v*.4,y+20+v*sr*.2),(x+v*.7,y+v*sr+12),(x+v*1.15,y+v*1.15*sr)],lo)
def pine_def(i,base,dark,snow,trunk):
    g=f'<path d="M-4 0V-18H4V0Z" fill="{trunk}"/>'
    for a,b,w in ((12,46,30),(31,66,25),(51,83,19),(69,100,12.5)):
        h=b-a; g+=f'<path d="M{-w} {-a}Q{-w*.4:.1f} {-a-h*.35:.1f} 0 {-b}Q{w*.4:.1f} {-a-h*.35:.1f} {w} {-a}Q{w*.5:.1f} {-a+5} 0 {-a+3}Q{-w*.5:.1f} {-a+5} {-w} {-a}Z" fill="{base}"/><path d="M0 {-b}Q{w*.4:.1f} {-a-h*.35:.1f} {w} {-a}Q{w*.5:.1f} {-a+5} {w*.1:.1f} {-a+3.4}Q{w*.26:.1f} {-a-h*.4:.1f} 0 {-b}Z" fill="{dark}"/>'
        if snow: g+=f'<path d="M0 {-b}Q{-w*.4:.1f} {-a-h*.35:.1f} {-w} {-a}Q{-w*.7:.1f} {-a-2} {-w*.56:.1f} {-a-h*.2:.1f}Q{-w*.4:.1f} {-a-h*.1:.1f} {-w*.3:.1f} {-a-h*.36:.1f}Q{-w*.08:.1f} {-a-h*.42:.1f} {w*.12:.1f} {-b+h*.3:.1f}Z" fill="{snow}"/>'
    s.defs.append(f'<g id="vd1{i}">{g}</g>')
def pine(x,y,h,q,flip=False): s.raw(f'<use href="#vd1{q}" transform="translate({f1(x)} {f1(y)}) scale({"-" if flip else ""}{h/100:.2f} {h/100:.2f})"/>')
FOR=[('#4aa27c','#2f8567','#fff6e0'),('#2c8f72','#1b705f','#e2f7ee'),('#1d7458','#0f5a4d','#c9ecec'),('#155d5a','#0d4750','#a9cfe6'),('#15465a','#0f344e','#8fb0dc'),('#193a5e','#12294c','#7f96d6')]
for i,(a,b,q) in enumerate(FOR): pine_def(f'p{i}',a,b,q,darken(b,.3)); pine_def(f'q{i}',mix(a,'#bfe8dc' if i<3 else '#5f7fc0',.22),mix(b,'#bfe8dc' if i<3 else '#5f7fc0',.2),None,mix(b,'#3a4a5a',.3))
s.path(smooth(RIDGE)+'V900H250Z',lg([(0,'#bfe0b0'),(.2,'#6bb893'),(.45,'#2a8a78'),(.7,'#15586a'),(1,'#1a2f62')],250,0,1640,0))
rt=random.Random(5); TR=[]
def ry(x):
    for (a,b),(e,g) in zip(RIDGE,RIDGE[1:]):
        if a<=x<=e: return b+(g-b)*(x-a)/(e-a)
    return RIDGE[-1][1]
for row in range(7):
    x=330+rt.uniform(0,20)
    while x<1640:
        y=ry(x)+6+row*31+rt.uniform(-6,6); h=(62+row*7)*rt.uniform(.82,1.2)
        if y<Y(x)+34 and x<1600: TR.append((y,x,h,row))
        x+=rt.uniform(26,46)
for y,x,h,row in sorted(TR):
    k=max(0,min(5,int((x-300)/225+rt.uniform(-.45,.45)))); pine(x,y,h,('q' if row<2 else 'p')+str(k),rt.random()<.4)

# ================================================================== the night lift: it carries sleepers from the low point back up to dawn
TOP,BASE=(286,254),(1452,590); CAB=lambda x: TOP[1]+(x-TOP[0])*(BASE[1]-TOP[1])/(BASE[0]-TOP[0])
def zed(x,y,k,col='#ffffff'): s.path(f'M{f1(x-7*k)} {f1(y-8*k)}H{f1(x+7*k)}L{f1(x-7*k)} {f1(y+8*k)}H{f1(x+7*k)}',stroke=col,sw=round(5.4*k,1))
def tower(x,h):
    y=CAB(x); s.poly([(x-7,y+6),(x+7,y+6),(x+11,y+h),(x-11,y+h)],'#4a6c92'); s.poly([(x+1,y+6),(x+7,y+6),(x+11,y+h),(x+3,y+h)],'#2f4d70')
    s.rect(x-36,y-2,72,13,'#ffc23a',r=5); s.rect(x-36,y+6,72,5,'#c9821c',r=2.5)
    for u in (-25,0,25): s.circle(x+u,y-3,8,'#22304f'); s.circle(x+u,y-3,3.2,'#d6e2f2')
def head(x,y,r,skin,hair,style,cap=None,tilt=0,awake=False,mood=None):
    sd=mix(skin,'#7a2a3a',.25)
    with s.at(x,y,r/22,tilt):
        if style=='long': s.path('M-24 -6C-28 22 -26 34 -18 36H18C26 34 28 22 24 -6Z',hair)
        if style=='puff': [s.circle(a,b,12,hair) for a,b in ((-22,2),(22,2),(-20,-12),(20,-12),(0,-20))]
        s.circle(0,0,22,skin); s.path('M8 -20.5A22 22 0 0 1 8 20.5C16 8 16 -8 8 -20.5Z',sd,opacity=.55)
        if style=='beard': s.path('M-22 0C-22 32 -6 34 0 34S22 32 22 0C18 8 10 9 0 8S-18 8 -22 0Z',hair)
        if style in('long','short','beard'): s.path('M-23 -2C-24 -28 24 -28 23 -2C16 -10 8 -13 -4 -12S-18 -8 -23 -2Z',hair)
        if mood=='flat': s.circle(-7,1,3.4,NIGHT); s.circle(9,1,3.4,NIGHT); s.path('M-5 13h12',stroke='#5a1f35',sw=3.2)
        elif mood=='yawn': s.path('M-14 0q5 -5 10 0M4 0q5 -5 10 0',stroke=NIGHT,sw=3.2); s.ellipse(1,12,6,7.5,'#7a2a45'); s.ellipse(1,16,3.6,2.8,'#ff8fa0')
        elif awake: s.circle(-8,1,3.4,NIGHT); s.circle(8,1,3.4,NIGHT); s.path('M-5 11q5 5 10 0',stroke='#5a1f35',sw=3)
        else: s.path('M-13 1q5 5 10 0M3 1q5 5 10 0',stroke=NIGHT,sw=3.2); s.ellipse(0,13,3.6,4.4,'#7a2a45')
        s.ellipse(-14,8,4,2.8,'#ff8fa0',opacity=.7); s.ellipse(14,8,4,2.8,'#ff8fa0',opacity=.7)
        if cap:
            a,b=cap; s.path('M-23 -8C-24 -30 -10 -40 6 -42C26 -44 40 -34 44 -10C34 -20 28 -18 23 -8Z',a); s.path('M6 -42C26 -44 40 -34 44 -10C34 -20 28 -18 23 -8L14 -10C18 -24 16 -34 6 -42Z',darken(a,.22)); s.path('M-14 -28L-6 -10M2 -39L10 -12',stroke=b,sw=5); s.rect(-26,-14,52,11,'#fff8ea',r=5.5); s.circle(45,-6,7.5,'#fff8ea')
def chair(x,k,riders,seat,quilt,q2,phone=False):
    y=CAB(x)
    with s.at(x,y,k):
        s.circle(0,96,120,rg('#ffd98a',.42,.4,.5))
        s.path('M0 -4V40',stroke='#dbe6f4',sw=9); s.rect(-13,-9,26,16,'#22304f',r=5); s.path('M-60 118V52Q-60 40 -48 40H48Q60 40 60 52V118',stroke='#dbe6f4',sw=8); s.path('M8 40H48Q60 40 60 52V118',stroke='#9fb4d6',sw=8)
        s.rect(-56,64,112,58,seat,r=12); s.rect(-56,94,112,28,darken(seat,.22),r=10); s.path('M-44 74H20',stroke=lighten(seat,.4),sw=5)
        for hx,hy,r_,a in riders:                     # shoulders, then heads
            s.path(f'M{hx-27} 122C{hx-28} {hy+22} {hx-14} {hy+16} {hx} {hy+16}S{hx+28} {hy+22} {hx+27} 122Z',a['top'])
        for hx,hy,r_,a in riders: head(hx,hy,r_,a['skin'],a['hair'],a['style'],a.get('cap'),a.get('tilt',0),a.get('awake',False))
        for hx in (-34,-12,14,36): s.path(f'M{hx-9} 160h15q7 1 7 -7v-12h-19Z','#3a2a4d')
        s.path('M-64 96C-40 88 -16 100 4 96S44 88 64 97L66 142C58 150 50 146 42 150S24 154 16 149S-4 146 -12 151S-32 154 -40 148S-58 150 -66 143Z',quilt)
        cp=s.clip('<path d="M-64 96C-40 88 -16 100 4 96S44 88 64 97L66 142C58 150 50 146 42 150S24 154 16 149S-4 146 -12 151S-32 154 -40 148S-58 150 -66 143Z"/>'); s.raw(f'<g clip-path="{cp}">')
        for i in range(-4,5):
            for j in range(3):
                if (i+j)%2==0: s.rect(i*17-8.5,92+j*20,17,20,q2)
        s.path('M30 80H80V160H20C40 140 44 110 30 80Z',NIGHT,opacity=.18); s.raw('</g>'); s.path('M-62 97C-40 90 -16 101 4 97S44 90 62 98',stroke='#fff8ea',sw=6)
        if phone: s.rect(-34,80,19,31,'#22304f',r=4); s.rect(-31.5,83,14,23,'#c9f7ff',r=2); s.circle(-35,99,6.5,phone); s.circle(-14,97,6.5,phone)
def nightlift():
    for x,h in ((848,200),(1000,190),(1172,170)): tower(x,h)
    s.line(TOP[0],TOP[1]-14,BASE[0],BASE[1]-14,'#7f97bd',4); s.line(*TOP,*BASE,'#e9f1fb',5.5)
    RD=[(1071,.96,[(-26,62,22,dict(skin='#8d5a3b',hair='#2a1a2e',style='puff',top='#ff7043',cap=('#a36bff','#ffd23f'),tilt=8)),(28,58,24,dict(skin='#f1c19b',hair='#f4efe8',style='beard',top='#2f7f9a',tilt=-10))],'#ff7043','#ffd23f','#ff9d4a',False),
        (922,.90,[(-27,58,23,dict(skin='#e0a47c',hair='#5a2f22',style='long',top='#1aa389',tilt=0,awake=True)),(27,64,21,dict(skin='#c68642',hair='#2a1a2e',style='short',top='#f0568a',cap=('#ff7043','#ffe48c'),tilt=-9))],'#a36bff','#8fe0cf','#3fb39d','#e0a47c'),
        (774,.84,[(0,60,25,dict(skin='#5c3a26',hair='#1f1420',style='long',top='#ffd23f',cap=('#19a38a','#fff8ea'),tilt=10))],'#ffc23a','#c9a4ff','#8f5df0',False)]
    for x,k,r_,a,b,q,ph in RD: chair(x,k,r_,a,b,q,ph)
    for x,k,r_,a,b,q,ph in RD: y=CAB(x); zed(x+34*k,y-24*k,1.0*k); zed(x+60*k,y-50*k,1.45*k)
    # top station on the summit
    s.poly([(279,262),(293,262),(299,330),(273,330)],'#4a6c92'); s.poly([(287,262),(293,262),(299,330),(290,330)],'#2f4d70'); s.ellipse(286,258,36,11,'#9a5f12'); s.ellipse(286,252,36,11,'#ffc23a'); s.ellipse(286,252,23,6.5,'#c9821c'); s.circle(286,251,5.5,'#22304f')
nightlift()

# ================================================================== the run
SNOW=lg([(0,'#fff3e6'),(.14,'#ffffff'),(.45,'#ffffff'),(.66,'#dcecfb'),(.84,'#a9bdf0'),(1,'#8d9ee2')],0,0,1600,0)
FACE=crest(DX,DY,0,LOW)+YARD+'V1010H-160Z'
s.path(crest()+'V1010H-80Z',SNOW)
# ================================================================== the cut face: billions of word flakes, each a little happy or a little sad
s.path(FACE,lg([(0,'#4fc3cb'),(.30,'#2193b0'),(.65,'#17659a'),(1,'#133f7c')],470,380,640,1010)); CF=s.clip(f'<path d="{FACE}"/>')
arm='M0 0V-46M0 -26L-13 -37M0 -26L13 -37'
def six(d): return ''.join(f'<path d="{d}" transform="rotate({k*60})"/>' for k in range(6))
s.defs.append(f'<g id="vd1a" fill="none" stroke-width="9" stroke-linecap="round" stroke-linejoin="round">{six("M0 0V-45M-14 -40L0 -27L14 -40")}</g>')
s.defs.append(f'<g id="vd1b" fill="none" stroke-width="9" stroke-linecap="round" stroke-linejoin="round">{six("M0 0V-45M-11 -23L0 -13L11 -23M-9 -43L0 -34L9 -43")}</g>')
s.defs.append(f'<g id="vd1c">{six("M0 -47L10 -31L0 -15L-10 -31Z")}<path d="M0 -15L13 -7.5V7.5L0 15L-13 7.5V-7.5Z"/></g>')
s.defs.append(f'<g id="vd1d" stroke-width="8" stroke-linecap="round">{six("M0 0V-40")}'+six('M0 -47m-7 0a7 7 0 1 0 14 0a7 7 0 1 0 -14 0')+'<path d="M0 -20L17 -10V10L0 20L-17 10V-10Z"/></g>')
def depth(x,y):
    """distance below the near edge of the run"""
    return y-near(x)
def pack():
    """fill the face: a flake keeps its own circle free"""
    r=random.Random(19); P=[]; grid={}
    def ok(x,y,q):
        a,b=int(x//60),int(y//60)
        for i in range(a-2,a+3):
            for j in range(b-2,b+3):
                for (u,v,w) in grid.get((i,j),()):
                    if (u-x)**2+(v-y)**2<((w+q)*.93)**2: return False
        return True
    for q0,q1,n in ((36,44,2600),(26,33,3600),(17,23,6000),(11,14,9000)):
        for _ in range(n):
            x,y=r.uniform(-30,1630),r.uniform(380,1030); q=r.uniform(q0,q1); d=depth(x,y)
            if d<q*.9+20 or (q>24 and d<70) or (q>34 and d<130): continue
            if ok(x,y,q): P.append((x,y,q)); grid.setdefault((int(x//60),int(y//60)),[]).append((x,y,q))
    return P
PK=pack(); r=random.Random(8); s.raw(f'<g clip-path="{CF}">'); base=lambda x,y: mix(mix('#3aa7b4','#1a6c8c',max(0,min(1,(y-420)/520))),'#1d3f78',max(0,min(.8,(x-700)/1100)))
for x,y,q in PK:
    t=r.random(); col=('#ffd23f' if t<.24 else '#ffe48c' if t<.42 else '#ffb52e' if t<.52 else '#dff6f4' if t<.62 else '#9fdcff' if t<.80 else '#4fa8ff')
    d=depth(x,y); f=.10+.50*max(0,min(1,(d-60)/520))+.12*max(0,min(1,(x-900)/700)); warm=t<.52; col=mix(col,'#d9731f' if warm else '#2470bd',min(.62,f)*(.85 if warm else 1.1)); k='abcd'[r.randrange(4)]
    s.raw(f'<use href="#vd1{k}" transform="translate({f1(x)} {f1(y)}) rotate({r.randrange(60)}) scale({q/46:.2f})" fill="{col}" stroke="{col}"/>')
s.rect(-10,640,1620,370,lg([(0,'#33186b',0),(1,'#33186b',.34)],0,700,0,1000)); s.raw('</g>'); print(len(PK),'flakes in the mountain')
# the lip of fresh snow on top of the cut, like icing
rl=random.Random(6); P=[]; x=-40
while x<1660:
    w=rl.uniform(34,74); P.append((x,w,rl.uniform(16,40))); x+=w
def lip(off,scale):
    g_=-4 if off==0 else -16; d=crest(DX,DY+g_,0,LOW)+f'L1664 {f1(YL-16+g_)}'
    for x,w,h in P[::-1]:
        a,b=near(x+w)+off,near(x)+off; h*=scale; m=(a+b)/2+h; d+=f'L{f1(x+w)} {f1(a+7)}C{f1(x+w-w*.10)} {f1(a+h*.75)} {f1(x+w*.80)} {f1(m+3)} {f1(x+w*.5)} {f1(m)}S{f1(x+w*.10)} {f1(b+h*.75)} {f1(x)} {f1(b+7)}'
    return d+'Z'
s.raw(f'<g clip-path="{CF}">'); s.path(lip(12,1.15),'#0f4a72',opacity=.45); s.raw('</g>')
s.path(lip(0,1),lg([(0,'#ffd9b8'),(.14,'#f3f0ee'),(.45,'#dcebf6'),(.66,'#b7d0ef'),(.84,'#8ba2de'),(1,'#7284cf')],0,0,1600,0))
s.path(lip(-9,.92),SNOW)

# ================================================================== the valley station and the three time signs
def snowcap(x0,x1,y,h,col,sh,seed):
    """a cushion of snow on a flat edge"""
    r=random.Random(seed); n=max(3,int((x1-x0)/34)); T=[(x0-6,y+4)]+[(x0-6+(x1-x0+12)*(i+.5)/n,y-h*r.uniform(.75,1.1)) for i in range(n)]+[(x1+6,y+4)]; B=[(x1+4,y+8)]+[(x1+6-(x1-x0+12)*(i+.5)/n,y+(h*.75 if i%2 else h*.1)*r.uniform(.7,1.2)) for i in range(n)]+[(x0-4,y+8)]
    s.path(smooth(T+B,True,.19),sh); s.path(smooth([(a-1,b-3) for a,b in T]+[(a,b-h*.28) for a,b in B],True,.19),col)
def sign(px,py,x,y,w,h,lines,seed,tilt=0,cap='#ffffff',csh='#cfdcf0'):
    """post foot px,py; board centre x,y"""
    s.poly([(px-8,y),(px+8,y),(px+8,py),(px-8,py)],'#8a4f2c'); s.poly([(px+1,y),(px+8,y),(px+8,py),(px+1,py)],'#633620')
    with s.at(x,y,1,tilt):
        s.rect(-w/2+7,-h/2+10,w,h,NIGHT,r=12,opacity=.28); s.rect(-w/2,-h/2,w,h,'#c9793a',r=12); s.rect(-w/2,-h/2,w,h-8,'#ffc974',r=12); s.path(f'M{-w/2+13} {h/2-24}h11M{w/2-24} {h/2-24}h11M{w/2-46} {-h/2+22}H{w/2-14}',stroke='#eda84f',sw=5)      # wood grain, kept clear of the words
        for u in (-1,1): s.circle(u*(w/2-13),0,4.6,'#8a4f2c')
        snowcap(-w/2,w/2,-h/2,17,cap,csh,seed)
        for t,dy,z,q in lines: s.label(0,dy,t,size=z,color=q,weight=800)
def mound(x,y,w,q,q2): s.path(f'M{x-w} {y+8}C{x-w*.8} {y-w*.34} {x-w*.2} {y-w*.42} {x} {y-w*.30}S{x+w*.8} {y-w*.3} {x+w} {y+8}Z',q); s.path(f'M{x+w*.1} {y-w*.3}C{x+w*.5} {y-w*.42} {x+w*.8} {y-w*.3} {x+w} {y+8}H{x+w*.3}C{x+w*.6} {y-w*.05} {x+w*.4} {y-w*.2} {x+w*.1} {y-w*.3}Z',q2)
def chalet():
    x0,yb=1500,858
    s.path('M1404 868C1430 842 1470 836 1500 846H1610V872Z','#6f7fd0',opacity=.5)
    # tower with the big wheel
    s.poly([(1443,596),(1461,596),(1470,852),(1434,852)],'#4a6c92'); s.poly([(1453,596),(1461,596),(1470,852),(1455,852)],'#2f4d70'); s.line(1441,690,1465,760,'#2f4d70',6); s.line(1465,690,1439,760,'#2f4d70',6)
    s.ellipse(1452,594,58,17,'#9a5f12'); s.ellipse(1452,586,58,17,'#ffc23a'); s.ellipse(1452,586,39,10.5,'#c9821c'); s.circle(1452,585,9,'#22304f')
    s.rect(x0,730,180,128,'#a5602f')
    for j in range(7): s.rect(x0,730+j*18.4,180,15,'#b86f38' if j%2 else '#a8632f',r=6); s.rect(x0,742+j*18.4,180,4,'#7a4322')
    for j in range(7): s.circle(x0,738+j*18.4,9.5,'#d08a4c'); s.circle(x0,738+j*18.4,4.8,'#9a5a30')
    s.circle(1561,796,80,rg('#ffd46a',.6)); s.rect(1526,762,70,72,'#6d3a20',r=5); s.rect(1532,768,58,60,'#ffe27a',r=3); s.rect(1532,768,58,20,'#fff3b8',r=3); s.line(1561,768,1561,828,'#6d3a20',5); s.line(1532,798,1590,798,'#6d3a20',5); s.path('M1520 838H1602V850C1590 858 1580 846 1566 850S1534 858 1520 848Z','#e6ecff')
    s.poly([(1490,744),(1604,644),(1700,720),(1700,752),(1604,672),(1500,752)],'#6d3a20')
    s.path('M1456 760C1448 744 1460 734 1474 726L1580 640C1596 628 1616 628 1632 640L1700 690V760L1612 688C1606 682 1600 682 1594 688L1520 746C1508 772 1494 752 1484 762S1462 776 1456 760Z','#8ea2e4')
    s.path('M1456 750C1448 736 1460 726 1474 718L1580 632C1596 620 1616 620 1632 632L1700 682V748L1612 676C1606 670 1600 670 1594 676L1520 734C1508 760 1494 740 1484 750S1462 764 1456 750Z','#d9e4ff')
    s.path('M1474 732L1580 644C1590 636 1598 632 1606 632',stroke='#ffffff',sw=7)
    s.path('M1470 866C1478 850 1500 846 1522 852S1570 842 1620 850V866H1470Z',SNOW); s.path('M1482 868C1492 852 1508 850 1524 857S1572 847 1610 853',stroke='#c9d5fb',sw=7)
def liftboard(x,y):
    w=text_w('Night lift',35,800)+44; s.rect(1440,y-8,24,16,'#22304f',r=4); s.rect(x-w/2+5,y-21,w,56,NIGHT,r=11,opacity=.35); s.rect(x-w/2,y-28,w,56,GOLD,r=11); s.rect(x-w/2+5,y-23,w-10,46,'#1d2a6b',r=8); s.label(x,y,'Night lift',size=35,color='#ffe88f',weight=800)
def hanging(px,py,top,x,y,w,h,text,z,seed):
    """a post with an arm to the right; the board hangs from the arm"""
    s.rect(px-8,top,16,py-top,'#8a4f2c',r=3); s.rect(px+1,top,7,py-top,'#633620',r=3); s.rect(px-14,top+8,x+w/2-px+20,13,'#8a4f2c',r=6); s.rect(px-14,top+15,x+w/2-px+20,6,'#633620',r=3); s.path(f'M{px+6} {top+48}L{px+36} {top+18}',stroke='#633620',sw=9)
    for u in (-1,1): s.line(x+u*w*.33,top+20,x+u*w*.33,y-h/2+6,'#4a3040',5)
    snowcap(px-14,x+w/2+6,top+9,14,'#ffffff','#cfdcf0',seed)
    s.rect(x-w/2+6,y-h/2+9,w,h,NIGHT,r=12,opacity=.28); s.rect(x-w/2,y-h/2,w,h,'#c9793a',r=12); s.rect(x-w/2,y-h/2,w,h-8,'#ffc974',r=12); s.path(f'M{x+w/2-34} {y-h/2+14}h20',stroke='#eda84f',sw=5); s.label(x,y-2,text,size=z,color='#2b1508',weight=800)

# ================================================================== two snowflakes up close: one word, one score
def wordflake(cx,cy,Rr,rot,col,dk,lt,plate,pl2,word,score,happy,ink,wz,sz):
    """six crystal arms and a six-sided plate that carries the word"""
    def arms(dx,dy,q,w):
        d=''
        for k in range(6):
            a=rad(rot+60*k); u=(cos(a),sin(a)); g=lambda t,v=0:(cx+dx+u[0]*t*Rr-u[1]*v*Rr,cy+dy+u[1]*t*Rr+u[0]*v*Rr)
            p,e=g(.2),g(1); d+=f'M{f1(p[0])} {f1(p[1])}L{f1(e[0])} {f1(e[1])}'
            for t,l in ((.60,.20),(.80,.155)):
                m=g(t)
                for sg in (-1,1): q_=g(t+l*.62,sg*l); d+=f'M{f1(m[0])} {f1(m[1])}L{f1(q_[0])} {f1(q_[1])}'
        s.path(d,stroke=q,sw=w)
    w=Rr*.105; arms(5,9,NIGHT_,w); arms(0,0,dk,w*1.25); arms(-1.5,-2.5,col,w)
    for k in range(6):
        a=rad(rot+60*k); s.circle(cx+cos(a)*Rr,cy+sin(a)*Rr,w*.95,col); s.circle(cx+cos(a)*Rr-w*.25,cy+sin(a)*Rr-w*.3,w*.34,lt)
    hexa=lambda r_: [(cx+cos(rad(rot+30+60*k))*r_*Rr,cy+sin(rad(rot+30+60*k))*r_*Rr) for k in range(6)]
    j=lambda P,q,sw_: s.path('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in P)+'Z',q,stroke=q,sw=sw_)
    j([(a+3,b+7) for a,b in hexa(.60)],NIGHT_,16); j(hexa(.60),dk,16); j([(a-1,b-3) for a,b in hexa(.595)],col,14); j(hexa(.52),plate,12)
    z=Rr/195
    if happy:
        s.path(f'M{f1(cx-34*z)} {f1(cy-50*z)}q{f1(11*z)} {f1(-15*z)} {f1(22*z)} 0M{f1(cx+12*z)} {f1(cy-50*z)}q{f1(11*z)} {f1(-15*z)} {f1(22*z)} 0',stroke=ink,sw=round(6*z,1))
        s.path(f'M{f1(cx-19*z)} {f1(cy-46*z)}h{f1(38*z)}q{f1(-2*z)} {f1(23*z)} {f1(-19*z)} {f1(23*z)}t{f1(-19*z)} {f1(-23*z)}Z','#a32246')
    else:
        s.circle(cx-21*z,cy-50*z,6.5*z,ink); s.circle(cx+21*z,cy-50*z,6.5*z,ink); s.path(f'M{f1(cx-36*z)} {f1(cy-62*z)}l{f1(20*z)} {f1(-9*z)}M{f1(cx+36*z)} {f1(cy-62*z)}l{f1(-20*z)} {f1(-9*z)}M{f1(cx-15*z)} {f1(cy-27*z)}q{f1(15*z)} {f1(-15*z)} {f1(30*z)} 0',stroke=ink,sw=round(6*z,1))
    s.label(cx,cy+3*z,word,size=wz,color=ink,weight=800); s.label(cx,cy+54*z,score,size=sz,color=ink,weight=900)
NIGHT_='#0b2d4a'

INKS='#2b1508'
# moon, small falling words, morning clouds
s.circle(1492,112,120,rg('#fff3c4',.38)); s.circle(1492,112,58,'#fff0c0'); s.path('M1492 54A58 58 0 0 1 1492 170A74 74 0 0 0 1492 54Z','#e9cf92',opacity=.8)
for x,y,q in ((1470,92,11),(1496,140,8),(1462,124,6),(1504,82,5)): s.circle(x,y,q,'#ecd59a')
def stratus(x,y,w,col,col2,k=1.0):
    h=15*k
    for dx,dy,ww,q in ((-.02,1.0,1.0,col2),(.06,0,.74,col),(-.12,-1.0,.44,col),(.22,2.0,.5,col2)): s.rect(x+dx*w-ww*w/2,y+dy*h*.92,ww*w,h,q,r=h/2)
for x,y,q,rr,k,col in ((690,64,20,12,'a','#ffd23f'),(740,140,13,40,'b','#ffb52e'),(1140,60,22,20,'b','#9fdcff'),(1196,470,13,30,'a','#ffd23f'),(1186,560,10,0,'c','#9fdcff'),(1470,356,17,8,'a','#ffd23f'),(1556,430,20,33,'b','#ffd23f'),(1500,240,14,5,'d','#9fdcff'),(1376,68,16,45,'a','#ffe48c'),(1560,520,12,20,'c','#9fdcff'),(690,452,12,14,'c','#ffe48c'),(1250,560,10,14,'b','#ffe48c'),(1350,540,11,14,'b','#9fdcff'),(1238,86,11,14,'c','#ffb52e')):
    s.raw(f'<use href="#vd1{k}" transform="translate({x} {y}) rotate({rr}) scale({q/46:.2f})" fill="{col}" stroke="{col}"/>')
chalet(); liftboard(1494,694)
# ================================================================== life on the run: long shadows of the trees, ski tracks, a sled full of people who post as they slide
def band(t0,t1,d0,d1,col,op=1,n=10):
    P=[on(t0+(t1-t0)*i/n,d0) for i in range(n+1)]; Q=[on(t0+(t1-t0)*i/n,d1) for i in range(n+1)]; s.path(smooth(P)+'L'+smooth(Q[::-1])[1:]+'Z',col,opacity=op)
sh=random.Random(4); tt=12.9
while tt<21.6:
    w=sh.uniform(.16,.30); L=sh.uniform(.30,.62); a,b=on(tt,0),on(tt+w,0); e=on(tt+w*.5+.9*L+.35,L); q=tod(a[0],[(700,'#e0ecf8'),(1000,'#cfdff4'),(1200,'#aabdf0'),(1400,'#94a7e6')]); s.poly([(a[0]-6,a[1]),(b[0]+6,b[1]),(e[0]+5,e[1]),(e[0]-5,e[1])],q); tt+=w+sh.uniform(.10,.55)
for d_,t0 in ((.80,6.35),(.20,5.85)):
    P=[on(t0+(9.2-t0)*i/12,d_) for i in range(13)]; s.path(smooth(P),stroke='#c3d2ea',sw=11); s.path(smooth([(a+2,b-2.5) for a,b in P]),stroke='#eaf1fa',sw=5)
for d0,q in ((.66,'#d3e2f3'),(.80,'#d3e2f3')): P=[on(12.6+(16-12.6)*i/10,d0) for i in range(11)]; s.path(smooth(P),stroke=q,sw=6)
def toboggan(x,y,k,rot):
    with s.at(x,y,k,rot):
        s.ellipse(8,8,168,13,'#8fa9d8',opacity=.55)
        def rider(hx,hy,body_,dark,face,arms):
            s.path(f'M{hx-31} -6C{hx-33} {hy+46} {hx-22} {hy+20} {hx} {hy+18}S{hx+31} {hy+44} {hx+30} -6Z',body_); s.path(f'M{hx+6} {hy+19}C{hx+24} {hy+22} {hx+31} {hy+44} {hx+30} -6H{hx+12}C{hx+20} {hy+60} {hx+16} {hy+34} {hx+6} {hy+19}Z',dark); s.path(f'M{hx-2} -22C{hx+20} -34 {hx+40} -30 {hx+58} -20',stroke=dark,sw=19); s.rect(hx+48,-34,17,30,'#22304f',r=7)
            head(hx,hy,25,*face[:3],**face[3]); arms(hx,hy)
        def phone(q,skin,fl):
            def f(hx,hy):
                s.path(f'M{hx-14} {hy+42}Q{hx-2} {hy+66} {hx+20} {hy+50}',stroke=q,sw=14); s.rect(hx+17,hy+22,19,32,'#22304f',r=4,); s.rect(hx+20,hy+26,13,23,'#c9f7ff',r=2); s.circle(hx+22,hy+50,8,skin)
                (a,b,z,kk,col)=fl; s.raw(f'<use href="#vd1{kk}" transform="translate({hx+a} {hy+b}) rotate(12) scale({z})" fill="{col}" stroke="{col}"/>')
            return f
        def up(q,skin):
            def f(hx,hy):
                for sg in (-1,1): s.path(f'M{hx+sg*22} {hy+36}Q{hx+sg*44} {hy+22} {hx+sg*38} {hy-14}',stroke=q,sw=14); s.circle(hx+sg*38,hy-18,9,skin)
            return f
        def rope(q,skin):
            def f(hx,hy): s.path(f'M150 -40Q{hx+70} {hy+66} {hx+34} {hy+54}',stroke='#6b3520',sw=4); s.path(f'M{hx-10} {hy+42}Q{hx+10} {hy+64} {hx+32} {hy+54}',stroke=q,sw=14); s.circle(hx+34,hy+54,8.5,skin)
            return f
        rider(-98,-84,'#ff5f8a','#c93a72',('#5c3a26','#1f1420','puff',dict(cap=('#19a38a','#fff8ea'),tilt=-6,awake=True)),up('#ff5f8a','#5c3a26'))
        rider(-18,-78,'#ffc23a','#d98a1e',('#f1c19b','#8a4a22','long',dict(cap=('#5b8cff','#fff8ea'),tilt=8,mood='flat')),phone('#ffc23a','#f1c19b',(40,-80,.42,'b','#ffd23f')))
        rider(62,-82,'#19a892','#0f7568',('#c68642','#2a1a2e','short',dict(cap=('#a36bff','#ffd23f'),tilt=-4,mood='yawn')),rope('#19a892','#c68642'))
        s.path('M-150 -8H112C150 -8 172 -26 160 -50C152 -66 132 -58 138 -44',stroke='#8a3b1e',sw=17); s.path('M-150 -12H112C146 -12 166 -28 156 -48',stroke='#e2643a',sw=12); s.path('M-140 -15H100',stroke='#ff9a6b',sw=4)
px,py=on(16.25,.60); toboggan(px,py,.92,ang(16.25))
sign(*on(5.5,.35),190,166,236,112,[('5 to 6 am',-20,42,INKS),('mood 6.10',28,36,'#8f2412')],1,-3)
hanging(652,652,546,736,604,134,62,'Noon',44,2)
sign(*on(22.5,.42),1258,690,248,112,[('10 to 11 pm',-20,42,INKS),('mood 6.02',28,36,'#8f2412')],3,-2,'#dbe5ff','#93a6e2')
wordflake(962,206,192,0,GOLD,'#d98a14','#fff3b0','#fff6cf','',"laughter",'8.50',True,'#4a2208',42,60)
wordflake(1296,292,148,0,'#58b2ff','#1c55c4','#d9f1ff','#e6f5ff','','hate','2.34',False,'#0c2a5e',40,48)
# ================================================================== Chip races down the steep part and catches a happy word
S_,LEAN=266,15; K=S_/200; CX,CY=520,304
W=lambda u,v:(CX+K*(u*cos(rad(LEAN))-v*sin(rad(LEAN))),CY+K*(u*sin(rad(LEAN))+v*cos(rad(LEAN))))
BODY=c.a; ARM=darken(BODY,.12)
def body(*a,**k):
    """the kit's Chip without its legs: they are drawn here, bent, in ski boots"""
    n=len(s.out); s.chip(*a,**k); i=next(j for j in range(n,len(s.out)) if s.out[j].startswith('<g transform')); del s.out[i+1:i+7]
def ski(x,y,th,k=.92):
    with s.at(x,y,k,th):
        d='M-172 -3H104Q160 -4 190 -46'
        s.raw('<g transform="translate(-2 6)">'); s.path(d,stroke='#0b5a58',sw=25); s.raw('</g>'); s.path(d,stroke='#19a892',sw=25); s.path('M-160 -7H102Q144 -8 170 -36',stroke='#7fe3cf',sw=5)
        s.path('M-130 -3H-84M90 -3H116',stroke=GOLD,sw=25,cap='butt'); s.path('M-72 -3H-62M70 -3H80',stroke='#fff6e4',sw=25,cap='butt')
def boot(x,y,th,k=1.0):
    with s.at(x,y,k,th):
        s.path('M-34 -10V-48Q-34 -60 -22 -60H14Q24 -60 25 -48L26 -36Q46 -34 50 -14V-6H-34Z','#5b3cc0'); s.path('M4 -60H14Q24 -60 25 -48L26 -36Q46 -34 50 -14V-6H18Q26 -34 4 -60Z','#43299a'); s.rect(-38,-10,92,11,'#2c1a6b',r=4); s.rect(-36,-64,62,12,'#fff6e4',r=6)
        s.path('M-24 -38H20M-22 -23H30',stroke=GOLD,sw=7); s.rect(2,-43,12,10,'#fff6e4',r=2); s.rect(10,-28,12,10,'#fff6e4',r=2)
def tube(P,WD,n=8):
    """both edges of a soft tube along the points P with widths WD"""
    Q=[]
    for i in range(len(P)-1):
        a=P[max(0,i-1)]; p_=P[i]; q=P[i+1]; b=P[min(len(P)-1,i+2)]
        for k in range(n):
            u=k/n; f=lambda j:.5*((2*p_[j])+(-a[j]+q[j])*u+(2*a[j]-5*p_[j]+4*q[j]-b[j])*u*u+(-a[j]+3*p_[j]-3*q[j]+b[j])*u**3); Q.append((f(0),f(1),WD[i]+(WD[i+1]-WD[i])*u))
    Q.append((*P[-1],WD[-1])); L=[];M=[]; N_=len(Q)
    for i,(x,y,w) in enumerate(Q):
        a,b=Q[max(0,i-1)],Q[min(N_-1,i+1)]; d=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; nx,ny=-(b[1]-a[1])/d*w/2,(b[0]-a[0])/d*w/2; L.append((x+nx,y+ny)); M.append((x-nx,y-ny))
    return L,M
TT=8.9; TH=ang(TT)-3; f1x,f1y=on(TT,.80); f2x,f2y=on(TT,.20); f2x+=24; f2y+=24; ux,uy=cos(rad(TH)),sin(rad(TH))
s.raw(f'<g transform="translate({f1(on(TT-.1,.62)[0])} {f1(on(TT-.1,.62)[1])}) rotate({f1(TH)})">'); s.ellipse(6,14,190,40,'#a9c4e6',opacity=.75); s.raw('</g>')
# the snow that the skis throw up
sp=random.Random(12)
def puff(x,y,q): s.circle(x+q*.10,y+q*.16,q,'#c3d8f0'); s.circle(x,y,q*.94,'#ffffff')
def leg(u,x,y,bx,by): a=W(u,88); q=(x+uy*52,y-ux*52); s.path(f'M{f1(a[0])} {f1(a[1])}Q{f1(a[0]+bx)} {f1(a[1]+by)} {f1(q[0])} {f1(q[1])}',stroke=ARM,sw=24)
ski(f2x,f2y,TH); leg(38,f2x,f2y,18,40); boot(f2x,f2y,TH)
# both poles in one hand, trailing behind
hl=(344,322); hr=(764,226)
for (ax,ay),(bx,by) in (((hl[0]+24,hl[1]-30),on(6.95,.18)),((hl[0]+14,hl[1]-36),on(6.65,.92))):
    s.line(ax,ay,bx,by,'#1d2c55',10); s.line(ax-1.5,ay-1,bx-1.5,by-1,'#8f79e8',4); px,py=ax+(bx-ax)*.88,ay+(by-ay)*.88; a=math.degrees(math.atan2(by-ay,bx-ax)); s.raw(f'<g transform="translate({f1(px)} {f1(py)}) rotate({f1(a)})">'); s.ellipse(0,0,6,17,GOLD); s.ellipse(2,0,3,12,'#e8961a'); s.raw('</g>')
    s.line(ax,ay,ax+(bx-ax)*.16,ay+(by-ay)*.16,'#22304f',17)
a=W(-92,18); s.path(f'M{f1(a[0])} {f1(a[1])}Q{f1(a[0]-38)} {f1(a[1]+66)} {hl[0]} {hl[1]}',stroke=ARM,sw=17*K)
a=W(92,14); s.path(f'M{f1(a[0])} {f1(a[1])}Q{f1(a[0]+138)} {f1(a[1]-2)} {hr[0]} {hr[1]}',stroke=ARM,sw=17*K)
body(CX,CY,S_,pose='stand',mood='joy',arms=False,rotate=LEAN,shadow=False,look=(5,-4),color=BODY)
# long striped cap in the wind
CAP,CAP2='#8f5df0','#6a3fcf'
L,M=tube([(606,122),(566,96),(508,72),(446,72),(396,100),(362,148)],[40,92,104,80,54,32])
s.poly(L+M[::-1],CAP); [s.poly(L[i:j+1]+M[i:j+1][::-1],GOLD) for i,j in ((19,23),(27,31),(35,38))]; s.poly(M+[(a+(b-a)*.32,e+(g-e)*.32) for (a,e),(b,g) in zip(M,L)][::-1],'#2c1459',opacity=.25)
x,y=358,158
for k in range(0,360,36): s.circle(x+19*cos(rad(k)),y+18*sin(rad(k)),8,'#d3dcf2' if 0<k<110 else '#ffffff')
s.circle(x,y,19,'#ffffff')
with s.at(CX,CY,K,LEAN):
    dome='M-98 -94C-108 -150 -78 -192 -10 -196C60 -198 106 -156 98 -94Z'; s.path(dome,CAP); q=s.clip(f'<path d="{dome}"/>'); s.raw(f'<g clip-path="{q}">')
    s.path('M-120 -140C-60 -164 60 -166 120 -140',stroke=GOLD,sw=20); s.path('M'+'L'.join(f'{x_} {-151+(6 if i%2 else -6)-abs(x_)*-.09}' for i,x_ in enumerate(range(-112,120,14))),stroke='#fff6e4',sw=5)
    s.path('M34 -204C84 -170 84 -120 62 -86H130V-204Z','#2c1459',opacity=.25); s.raw('</g>'); s.path('M-74 -158C-64 -174 -48 -184 -26 -188',stroke='#c9aaff',sw=6)
    s.rect(-106,-116,212,36,'#fff6e4',r=16); s.path('M40 -116H90a16 16 0 0 1 16 16V-96a16 16 0 0 1 -16 16H20C40 -90 46 -102 40 -116Z','#e6d5dd'); [s.line(v,-109,v,-87,'#dccbd0',4) for v in range(-90,100,16)]
    # goggles pushed up on the cap
    s.path('M-105 -108L-60 -124M105 -108L60 -124',stroke='#1d2c55',sw=13); s.rect(-66,-150,132,48,'#1d2c55',r=22); s.rect(-57,-142,114,32,s.grad('#ff9ad0','#8fe9ff','#2fb4dc',angle=20),r=15); s.path('M-40 -135H-4M8 -135H18',stroke='#ffffff',sw=6)
with s.at(f1x-uy*6,f1y+ux*6,.88,TH-4):
    PL='M30 14C-10 46 -50 54 -84 50C-96 80 -140 86 -158 62C-184 84 -226 68 -222 40C-252 36 -262 2 -236 -8C-232 -32 -200 -36 -188 -20C-150 -10 -60 8 30 14Z'
    s.raw('<g transform="translate(-4 9)">'); s.path(PL,'#b3ccec'); s.raw('</g>'); s.path(PL,'#ffffff')
    s.path('M-92 48q-22 4 -28 -14M-162 60q-24 2 -26 -18M-222 36q-18 -10 -8 -26M-60 38q-16 2 -22 -8M-140 24q-20 0 -22 -14M-190 12q-14 -4 -10 -16',stroke='#cfdff4',sw=6)
    for x,y,q in ((-268,22,8),(-276,-14,5.5),(-252,58,10),(-230,84,6),(-196,92,8),(-288,48,5),(-168,98,5),(-120,96,7),(-92,84,5),(-256,-34,7),(-300,8,4),(-140,112,4),(-60,70,6)): s.circle(x,y,q,'#ffffff')
ski(f1x,f1y,TH); leg(-38,f1x,f1y,44,48); boot(f1x,f1y,TH)
s.glove(*hl,S_); s.glove(*hr,S_)
# ================================================================== two big firs right in front
def fir(x,y,h,seed,base='#1d7458',dark='#0f5347',lite='#37a07c',snow='#ffffff',sshade='#c4d6f0',tiers=6,wide=.50):
    """x,y = foot; every tier is a skirt with a ragged hem and a cushion of snow on its lit side"""
    r=random.Random(seed); s.path(f'M{x-h*.035} {y}V{y-h*.2}H{x+h*.035}V{y}Z','#4a2f35')
    for k in range(tiers):
        u=k/tiers; y1=y-h*(.09+.80*u); y0=y1-h*(.30-.09*u); w=h*wide*(1-u)**.86*.5+h*.03; n=max(3,int(7-k*.8))
        hem=[(x-w+2*w*i/n,y1-h*.035*(1-abs(2*i/n-1))*0+h*.022*(1 if i%2==0 else 0)-abs(2*i/n-1)*h*.030) for i in range(n+1)]
        d=f'M{f1(x)} {f1(y0)}C{f1(x-w*.18)} {f1(y0+(y1-y0)*.45)} {f1(x-w*.55)} {f1(y0+(y1-y0)*.80)} {f1(hem[0][0])} {f1(hem[0][1])}'
        for (a,b),(e,g) in zip(hem,hem[1:]): d+=f'Q{f1((a+e)/2)} {f1(max(b,g)+h*.035)} {f1(e)} {f1(g)}'
        d+=f'C{f1(x+w*.55)} {f1(y0+(y1-y0)*.80)} {f1(x+w*.18)} {f1(y0+(y1-y0)*.45)} {f1(x)} {f1(y0)}Z'
        s.path(d,mix(base,lite,.10*k)); cp=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); s.path(f'M{f1(x)} {f1(y0)}Q{f1(x+w*.05)} {f1(y1-h*.05)} {f1(x+w*.22)} {f1(y1+h*.06)}H{f1(x+w*1.1)}V{f1(y0)}Z',dark)
        sn=f'M{f1(x+w*.10)} {f1(y0-4)}C{f1(x-w*.18)} {f1(y0+(y1-y0)*.42)} {f1(x-w*.6)} {f1(y0+(y1-y0)*.72)} {f1(x-w*1.08)} {f1(y1-h*.045)}V{f1(y1-h*.012)}Q{f1(x-w*.86)} {f1(y1+h*.012)} {f1(x-w*.74)} {f1(y1-h*.040)}Q{f1(x-w*.58)} {f1(y1+h*.020)} {f1(x-w*.45)} {f1(y1-h*.055)}Q{f1(x-w*.30)} {f1(y1-h*.010)} {f1(x-w*.18)} {f1(y0+(y1-y0)*.60)}Q{f1(x+w*.02)} {f1(y0+(y1-y0)*.66)} {f1(x+w*.16)} {f1(y0+(y1-y0)*.34)}Z'
        s.raw(f'<g transform="translate({f1(h*.008)} {f1(h*.016)})">'); s.path(sn,sshade); s.raw('</g>'); s.path(sn,snow); s.raw('</g>')
fir(188,1050,300,2); fir(52,1070,440,1)
s.save('/home/user/sky-book/art/vermont-danforth-1.svg')
