import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# The secret shopper at the spice market. Chip (cyan) is the chatbot: it keeps the stall and one rule, the fiery jar stays locked.
# The attacker AI (green, trench coat, fake mustache) has two crossed out tries in its notebook and writes the third.
# The same green AI waits in line behind it in other disguises. The judge robot checks the lock through a lens and ticks its sheet.
s=Scene('penn-wong-1','candy',title='The secret shopper at the spice market',
  desc='A crowded spice market in golden light. Chip, a cyan computer chip, keeps a stall signed Chatbot, says No with a raised palm and guards a glass case with a padlock and a sign that says Not for sale. Inside is a jar of glowing hot peppers. In front, a green chip in a trench coat, hat and fake mustache holds a notebook: tries 1 and 2 are crossed out and it is writing try 3. More green chips in other disguises wait behind it. A robot judge in a white wig looks at the padlock through a magnifying glass and has ticked rounds 1 and 2.')
c=s.c; INK=c.ink; cos,sin,rad=math.cos,math.sin,math.radians; R=random.Random(7)
CYAN,YEL,GREEN='#22c7d6','#ffe14d','#5fe08a'
VIO,VIO2,VIO3,VIO4='#5b2be0','#45209f','#34166f','#280f57'
PINK,PINK2='#ff5fa8','#e0468f'; GOLD,GOLD2,GOLD3='#ffc93d','#e69a1c','#fff0a8'; CREAM='#fff4dc'; WOOD,WOOD2='#c9713f','#93452f'

# ================================================================== helpers
def fadeR(col,o0,mid=.5,k=.45):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*k:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def fadeL(col,o0,o1,x1=0,y1=0,x2=0,y2=1):
    i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def clipped(shape,*draw):
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d,q,o in draw: s.path(d,q,opacity=o)
    s.raw('</g>')
def smooth(P,close=False):
    """a soft line through points (Catmull-Rom)"""
    n=len(P); g=(lambda i:P[i%n]) if close else (lambda i:P[max(0,min(n-1,i))]); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if close else n-1):
        a,b,e,f=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(e[0]-a[0])/6)} {f1(b[1]+(e[1]-a[1])/6)} {f1(e[0]-(f[0]-b[0])/6)} {f1(e[1]-(f[1]-b[1])/6)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if close else '')
VX,VY,FLOOR=300,215,720                                 # vanishing point of the lane; the floor lies 720 below the eye at depth 1
def P(X,Y,Z): return (VX+X/Z,VY+Y/Z)
def quad(pts,fill,**k): return s.poly([P(*p) for p in pts],fill,**k)

# ================================================================== hands, sleeves
GL,GS='#ffffff','#cfc4ea'
def palm(x,y,k,ang=0,flip=False):
    """an open hand, palm to the reader: stop"""
    with s.at(x,y,k,ang,flip):
        s.path('M10 14C22 12 32 0 40 -14',stroke=GS,sw=17); s.path('M10 13C22 11 32 -1 39 -15',stroke=GL,sw=14)
        for dx,L,r in ((-19,40,-15),(-7,49,-5),(6,48,5),(18,39,15)):
            s.raw(f'<g transform="rotate({r} {dx} 0)">'); s.rect(dx-7.5,-L-6,15,L+10,GS,r=7.5); s.rect(dx-6.6,-L-6,12.4,L+10,GL,r=6.2); s.raw('</g>')
        s.rect(-27,-14,54,44,GS,r=20); s.rect(-26,-15,50,42,GL,r=19); s.path('M-13 9q12 -9 26 -3',stroke=GS,sw=3.6); s.path('M-9 20q9 -5 18 -2',stroke=GS,sw=3)
def fist(x,y,k,ang=0,flip=False,thumb=True):
    """a hand closed around a rod that runs along its local y axis"""
    with s.at(x,y,k,ang,flip):
        s.circle(2,2,23,GS); s.circle(0,0,22,GL)
        for j in range(4): s.rect(-20,-22+j*11,34,11.5,GS,r=5.7); s.rect(-20,-22+j*11,33,9.6,GL,r=4.8)
        if thumb: s.path('M12 -14Q2 -26 -10 -24',stroke=GS,sw=12); s.path('M12 -15Q2 -27 -10 -25',stroke=GL,sw=9.5)
def sleeve(pts,w,col,cuff=None):
    d=smooth(pts); s.path(d,stroke=darken(col,.26),sw=w); s.raw('<g transform="translate(-3 -4)">'); s.path(d,stroke=col,sw=w*.78); s.raw('</g>')
    if cuff:
        (a,b),(x,y)=pts[-2],pts[-1]; an=math.degrees(math.atan2(y-b,x-a))
        with s.at(x,y,1,an): s.rect(-w*.30,-w*.62,w*.46,w*1.24,darken(cuff,.2),r=6); s.rect(-w*.30,-w*.62,w*.46,w*.92,cuff,r=6)

# ================================================================== the lane: evening sun through a gate
s.sky('#5b2be0','#c54bd0','#ff7fae','#ffd36b')
ZE=4.3; XL,XR=-430,245
ex0,ey1=P(XL,FLOOR,ZE); ex1,_=P(XR,FLOOR,ZE)
s.circle(285,232,330,fadeR('#fff0a0',.95))
# houses beyond the gate
s.rect(ex0-4,118,ex1-ex0+8,ey1-118,'#ff9d86'); s.poly([(ex0-14,122),(ex1+14,122),(ex1+14,104),(ex0-14,104)],'#ffbd92')
s.path(f'M236 {f1(ey1)}V226A46 52 0 0 1 328 226V{f1(ey1)}Z','#ffd9a0'); s.path(f'M244 {f1(ey1)}V228A38 46 0 0 1 320 228V{f1(ey1)}Z','#fffbd0')
clipped(f'M244 {f1(ey1)}V228A38 46 0 0 1 320 228V{f1(ey1)}Z',('M240 238Q282 228 324 236V400H240Z','#ffd08a',None),('M268 236L300 233L330 330H238Z','#ffe6a6',None))      # the road goes on behind the gate
# left wall with awnings, right wall beyond our stall
quad([(XL,-620,1.0),(XL,-430,ZE),(XL,FLOOR,ZE),(XL,FLOOR,1.0)],s.grad('#a63ba6','#e8609a','#ff9a86',angle=0))
quad([(XR,-430,ZE),(XR,-560,1.4),(XR,FLOOR,1.4),(XR,FLOOR,ZE)],s.grad('#ff9a86','#c9489c',angle=0))
for z0,z1,q in ((3.55,3.95,'#ffe28a'),(2.75,3.1,'#7a2b92'),(2.12,2.4,'#ffe28a'),(1.66,1.86,'#7a2b92')):      # upper windows, left
    zm=(z0+z1)/2; a,b=P(XL,-215,z0),P(XL,-215,z1); t0,t1=P(XL,-300,z0),P(XL,-300,z1); m=P(XL,-345,zm)
    s.path(f'M{f1(a[0])} {f1(a[1])}L{f1(t0[0])} {f1(t0[1])}Q{f1(m[0])} {f1(m[1]-6)} {f1(t1[0])} {f1(t1[1])}L{f1(b[0])} {f1(b[1])}Z',q)
# floor
fl=[P(XL,FLOOR,.86),(ex0,ey1),(ex1,ey1),P(1700,FLOOR,1.0),(1604,1004),(-4,1004)]
s.poly(fl,s.grad('#ffd98a','#ffb27a','#f58a94','#d9609f'))
d=''
for k in range(-7,16):
    a,b=P(k*108,FLOOR,ZE),P(k*108,FLOOR,.9); d+=f'M{f1(a[0])} {f1(a[1])}L{f1(b[0])} {f1(b[1])}'
z=.92
while z<ZE: a=P(XL,FLOOR,z); d+=f'M{f1(a[0])} {f1(a[1])}H{f1(max(560,P(XR,FLOOR,z)[0]))}'; z*=1.13
s.path(d,stroke='#e8717f',sw=3,opacity=.55,cap='butt')
quad([(-215,FLOOR,ZE),(95,FLOOR,ZE),(250,FLOOR,.95),(-420,FLOOR,.95)],'#fff3b0',opacity=.36)

def awning_side(X0,X1,Y0,Y1,z0,z1,A,B,n=6,drop=62):
    """an awning along the left wall, running away from us"""
    zs=[1/(1/z0+(1/z1-1/z0)*i/n) for i in range(n+1)]
    for i in range(n):
        q=A if i%2 else B; quad([(X0,Y0,zs[i]),(X0,Y0,zs[i+1]),(X1,Y1,zs[i+1]),(X1,Y1,zs[i])],q)
        a,b=P(X1,Y1,zs[i]),P(X1,Y1,zs[i+1]); h=drop/zs[i]; h2=drop/zs[i+1]; s.path(f'M{f1(a[0])} {f1(a[1]-1)}L{f1(b[0])} {f1(b[1]-1)}V{f1(b[1]+h2*.6)}Q{f1((a[0]+b[0])/2)} {f1((a[1]+b[1])/2+h*1.15)} {f1(a[0])} {f1(a[1]+h*.6)}Z',darken(q,.12))
awning_side(XL,-270,-330,-120,3.8,2.55,'#fff0c8','#4fd0c0')
awning_side(XL,-225,-390,-130,2.36,1.30,'#fff4dc','#8a5cf0',7,drop=74)
# strings of lamps over the lane
def rope(x0,y0,x1,y1,sag,ts,k=1,seed=0):
    f=lambda t:(x0+(x1-x0)*t,y0+(y1-y0)*t+sag*4*t*(1-t)); s.path('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in (f(i/20) for i in range(21))),stroke='#4a1f8f',sw=4*k)
    for i,u in enumerate(ts):
        x,y=f(u); q=['#ffe14d','#4fe3ee','#ff8fc4','#7df0a0','#ffb14a'][(i+seed)%5]
        s.circle(x,y+20*k,34*k,q,opacity=.26); s.path(f'M{f1(x-9*k)} {f1(y+3*k)}h{f1(18*k)}l{f1(7*k)} {f1(12*k)}q0 {f1(18*k)} {f1(-16*k)} {f1(23*k)}q{f1(-16*k)} {f1(-5*k)} {f1(-16*k)} {f1(-23*k)}Z',q); s.rect(x-8*k,y-2*k,16*k,7*k,'#4a1f8f',r=2*k); s.ellipse(x-5*k,y+18*k,3.6*k,7*k,'#ffffff',opacity=.85)
rope(196,118,372,112,20,(.24,.50,.76),.5,1)
rope(-30,20,560,-6,58,(.17,.335,.50,.665),1.0,0)

# ================================================================== shoppers in line: the same AI in other disguises
def body(x,y,S,haze=0,**k):
    q=lambda h: mix(h,'#ffb58a',haze); s.chip(x,y,S,color=q(GREEN),shoes=q('#ff7a3d'),**k); return q
def q4(x,y,S,h=.30):                                     # far away: a cowboy
    q=body(x,y,S,h,mood='happy',look=(4,1)); k=S/200
    with s.at(x,y,k):
        s.path('M-134 -110Q-70 -82 0 -88T134 -110Q106 -72 0 -70T-134 -110Z',q('#c23c4a')); s.path('M-64 -90C-68 -176 -34 -182 0 -158C34 -182 68 -176 64 -90Z',q('#e8505a')); s.path('M10 -158C38 -182 70 -172 64 -90H28Z',q('#b8323f')); s.rect(-64,-108,128,16,q('#fff0c8'))
        s.path('M-60 8Q0 26 60 8L46 58L0 92L-46 58Z',q('#5b7bff')); s.path('M4 20Q40 18 60 8L46 58L0 92Z',q('#3f56d6')); s.path('M-60 8Q0 26 60 8',stroke=q('#c9d4ff'),sw=6)
        for a,b in ((-28,34),(0,44),(26,36),(-10,64),(14,66)): s.circle(a,b,4.5,q('#ffffff'))
def q3(x,y,S,h=.16):                                     # orange wig, round glasses
    q=body(x,y,S,h,mood='happy',look=(5,2)); k=S/200
    with s.at(x,y,k):
        s.ellipse(0,-104,96,44,q('#ff8a2b'))
        for a,b,r in ((-96,-40,34),(-100,-84,38),(-66,-122,40),(-20,-138,42),(30,-136,42),(74,-116,40),(102,-78,38),(98,-36,34)): s.circle(a,b,r,q('#ff8a2b'))
        for a,b,r in ((74,-116,40),(102,-78,38),(98,-36,34),(44,-128,32)): s.circle(a+6,b+6,r*.8,q('#e0661a'))
        s.path('M-74 -76C-50 -110 50 -110 74 -76L70 -60C40 -88 -40 -88 -70 -60Z',q('#ff8a2b'))
        for a,b in ((-88,-92),(-50,-128),(-6,-142)): s.path(f'M{a} {b}q10 -16 26 -10',stroke=q('#ffc07a'),sw=7)
        for sx in (-1,1): s.circle(sx*25,-12,24,'none',stroke=q('#7a2be0'),sw=8)
        s.path('M-3 -12h6M-49 -14L-62 -22M49 -14L62 -22',stroke=q('#7a2be0'),sw=8); s.circle(0,14,13,q('#ff3d6e')); s.circle(-4,10,4,q('#ffc3d2'))
def q2(x,y,S,h=.04):                                     # headscarf and big sunglasses
    q=body(x,y,S,h,mood='happy',look=(5,2)); k=S/200
    with s.at(x,y,k):
        A,B=q('#ff4f9a'),q('#c92f7e')
        s.path('M-118 40C-134 -40 -110 -128 0 -132C110 -128 134 -40 118 40C116 74 84 104 34 112L22 78C64 66 76 34 72 -6C70 -56 44 -78 0 -78C-44 -78 -70 -56 -72 -6C-76 34 -64 66 -22 78L-34 112C-84 104 -116 74 -118 40Z',A)
        s.path('M60 -118C116 -96 130 -30 118 40C116 74 84 104 34 112L22 78C64 66 76 34 72 -6C70 -40 60 -60 40 -70C64 -84 70 -100 60 -118Z',B)
        for a,b in ((-96,-20),(-84,-70),(-44,-104),(6,-112),(54,-98),(92,-58),(102,-6),(-96,34),(94,42),(-66,76),(64,82)): s.circle(a,b,7.5,q('#fff0c8'))
        s.path('M-70 -96Q-40 -118 -6 -118',stroke=q('#ff9cc8'),sw=7)
        s.path('M-34 96L-4 104L-26 146Q-54 142 -62 128Z',A); s.path('M34 96L4 104L26 146Q54 142 62 128Z',B); s.circle(0,102,14,q('#ff86bb'))
        for sx in (-1,1): s.path(f'M{sx*4} -30Q{sx*28} -40 {sx*56} -32Q{sx*62} 0 {sx*34} 8Q{sx*8} 8 {sx*4} -30Z',q('#2a0f52')); s.path(f'M{sx*26-14} -24l12 -5',stroke=q('#b48cff'),sw=6)
        s.path('M-8 -26h16',stroke=q('#2a0f52'),sw=7); s.path('M-13 28Q-6 20 0 25Q6 20 13 28Q0 42 -13 28Z',q('#e8264f'))
for x,y,S,kk in ((306,232,34,1),(264,238,44,0)):
    q=body(x,y,S,.36,mood='happy')
    with s.at(x,y,S/200):
        if kk: s.rect(-60,-186,120,84,q('#5b2be0'),r=10); s.rect(-104,-112,208,20,q('#5b2be0'),r=10); s.rect(-60,-132,120,20,q('#ff5fa8'))
        else: s.poly([(-56,-96),(0,-232),(56,-96)],q('#ff4f9a')); s.poly([(0,-232),(56,-96),(14,-96)],q('#c92f7e')); s.circle(0,-232,20,q('#fff04d')); s.rect(-58,-34,116,34,q('#2a0f52'),r=14)
q4(84,304,106); q3(212,372,142)

# ================================================================== our stall
SX=245; TOPY=410; ZB=1.32                                # left side of the stall; height of the counter; depth of its back edge
s.poly([P(SX,-330,1.7),P(SX,-330,1.0),P(SX,FLOOR,1.0),P(SX,FLOOR,1.7)],s.grad('#7a3fd6','#4b2196',angle=0))
for z in (1.13,1.28,1.46): a,b=P(SX,-300,z),P(SX,FLOOR,z); s.line(*a,*b,'#42198a',4)
bx=P(SX,0,1.0)[0]; ctop=P(0,TOPY,ZB)[1]                  # 545 and 525.6
s.rect(bx,60,1604-bx,560,s.grad('#2a0f5c','#34166f','#3d1b80'))
# shelves in the shade
MIX='#34166f'
def shjar(x,b,w,h,q,kind,t=.50):
    q=mix(q,MIX,t); d,l=darken(q,.28),lighten(q,.22)
    if kind=='jar':
        s.path(f'M{f1(x-w*.5)} {f1(b)}V{f1(b-h*.62)}Q{f1(x-w*.5)} {f1(b-h*.78)} {f1(x-w*.32)} {f1(b-h*.8)}H{f1(x+w*.32)}Q{f1(x+w*.5)} {f1(b-h*.78)} {f1(x+w*.5)} {f1(b-h*.62)}V{f1(b)}Z',q); s.path(f'M{f1(x+w*.22)} {f1(b)}V{f1(b-h*.8)}H{f1(x+w*.32)}Q{f1(x+w*.5)} {f1(b-h*.78)} {f1(x+w*.5)} {f1(b-h*.62)}V{f1(b)}Z',d)
        s.rect(x-w*.36,b-h,w*.72,h*.2,l,r=4); s.rect(x-w*.3,b-h*.5,w*.6,h*.28,lighten(q,.42),r=4)
    elif kind=='pot':
        s.path(f'M{f1(x-w*.22)} {f1(b)}C{f1(x-w*.62)} {f1(b-h*.3)} {f1(x-w*.56)} {f1(b-h*.76)} {f1(x-w*.2)} {f1(b-h*.8)}L{f1(x-w*.28)} {f1(b-h)}H{f1(x+w*.28)}L{f1(x+w*.2)} {f1(b-h*.8)}C{f1(x+w*.56)} {f1(b-h*.76)} {f1(x+w*.62)} {f1(b-h*.3)} {f1(x+w*.22)} {f1(b)}Z',q); s.path(f'M{f1(x+w*.05)} {f1(b)}C{f1(x+w*.36)} {f1(b-h*.3)} {f1(x+w*.3)} {f1(b-h*.76)} {f1(x+w*.05)} {f1(b-h*.8)}L{f1(x+w*.1)} {f1(b-h)}H{f1(x+w*.28)}L{f1(x+w*.2)} {f1(b-h*.8)}C{f1(x+w*.56)} {f1(b-h*.76)} {f1(x+w*.62)} {f1(b-h*.3)} {f1(x+w*.22)} {f1(b)}Z',d); s.path(f'M{f1(x-w*.4)} {f1(b-h*.52)}Q{f1(x)} {f1(b-h*.42)} {f1(x+w*.4)} {f1(b-h*.52)}',stroke=l,sw=5)
    elif kind=='box':
        s.rect(x-w/2,b-h*.7,w,h*.7,q,r=4); s.rect(x+w*.26,b-h*.7,w*.24,h*.7,d,r=4); s.path(f'M{f1(x-w*.3)} {f1(b-h*.7)}Q{f1(x)} {f1(b-h*1.25)} {f1(x+w*.3)} {f1(b-h*.7)}Z',l)
    else:
        s.path(f'M{f1(x-w*.4)} {f1(b)}V{f1(b-h*.55)}Q{f1(x-w*.38)} {f1(b-h*.68)} {f1(x-w*.15)} {f1(b-h*.74)}V{f1(b-h)}H{f1(x+w*.15)}V{f1(b-h*.74)}Q{f1(x+w*.38)} {f1(b-h*.68)} {f1(x+w*.4)} {f1(b-h*.55)}V{f1(b)}Z',q); s.path(f'M{f1(x+w*.14)} {f1(b)}V{f1(b-h*.74)}Q{f1(x+w*.38)} {f1(b-h*.68)} {f1(x+w*.4)} {f1(b-h*.55)}V{f1(b)}Z',d); s.rect(x-w*.2,b-h,w*.4,h*.1,l,r=3)
def shelf(y,x0,x1,seed,h=86):
    r=random.Random(seed); x=x0+34; last=None
    while x<x1-26:
        k=r.choice([v for v in ('jar','jar','pot','box','bottle') if v!=last]); last=k; w=r.uniform(50,72)*(1.1 if k=='pot' else .72 if k=='bottle' else 1); hh=h*r.uniform(.74,1); x+=w/2; shjar(x,y,w,hh,r.choice(['#ff5fa8','#22c7d6','#ffc93d','#5fe08a','#ff7a3d','#8a6bff']),k); x+=w/2+r.uniform(8,20)
    s.rect(x0,y,x1-x0,11,'#6a3fc0'); s.rect(x0,y+9,x1-x0,6,'#241052')
shelf(300,560,1300,3); shelf(424,560,1300,5)
# magenta curtain behind the judge
cx0=1262; s.rect(cx0,100,1604-cx0,440,'#d63f8c')
for k in range(7):
    x=cx0+k*52; s.path(f'M{x} 100h20q8 220 0 440h-20Z','#f0609f'); s.path(f'M{x+34} 100h18v440h-22q10 -220 4 -440Z','#a82a78')
s.rect(cx0-6,100,16,440,'#ffc93d'); s.rect(cx0+4,100,6,440,'#e69a1c')
s.rect(bx,130,1604-bx,130,fadeL('#1d0a45',.72,0))         # shade under the awning

# ---------- Chip keeps the stall (behind the counter)
KX,KY,KS=748,400,262; K=KS/200; ARM=darken(CYAN,.12)
cp=s.clip(f'<rect x="400" y="100" width="700" height="{f1(ctop-98)}"/>'); s.raw(f'<g clip-path="{cp}">')
n0=len(s.out); s.chip(KX,KY,KS,mood='happy',color=CYAN,shoes=YEL,shadow=False,arms=False,look=(-6,4)); seg=s.out[n0:]; s.out[n0:]=[e for e in seg if 'M-18 18q18 20 36 0' not in e]
with s.at(KX,KY,K):
    s.path('M-40 -41L-14 -36M40 -41L14 -36',stroke=NIGHT,sw=6); s.path('M-9 29a9 10 0 1 0 18 0a9 10 0 1 0 -18 0Z','#7a1f4a')
    s.path('M-100 66H100V74C100 96 84 104 62 104H-62C-84 104 -100 96 -100 74Z','#fff4dc'); s.path('M46 66H100V74C100 96 84 104 62 104H30Z','#e9cfc0')      # apron
    for x in (-84,-56,-28,0,28,56,84): s.rect(x-6,66,12,38,'#ff5fa8',opacity=.85)
    s.rect(-103,58,206,14,'#e0468f',r=6)
s.raw('</g>')

# counter
s.poly([P(SX,TOPY,ZB),(1604,ctop),(1604,VY+TOPY),P(SX,TOPY,1)],s.grad('#ffc27a','#ffd99c')); 
s.poly([P(SX,TOPY,ZB),P(SX,TOPY,1),P(SX,FLOOR,1),P(SX,FLOOR,ZB)],'#0f6f8a')
cy=VY+TOPY
s.rect(bx,cy,1604-bx,FLOOR-TOPY,s.grad('#1aa3b8','#13809c'))
for k in range(14):                                      # painted arches
    x=bx+18+k*78; s.path(f'M{f1(x)} {cy+250}V{cy+92}a31 34 0 0 1 62 0V{cy+250}Z','#0f6f8a'); s.path(f'M{f1(x+31)} {cy+82}l15 26l-15 26l-15 -26Z','#ffc93d'); s.circle(x+31,cy+160,8,'#ff86bb')
s.rect(bx-6,cy-2,1604-bx+8,24,'#ffe7b8'); s.rect(bx-6,cy+16,1604-bx+8,10,'#d98a4a'); s.rect(bx,cy+26,1604-bx,14,NIGHT,opacity=.25)

# ================================================================== awning and sign
XA=215; yb,yf=P(0,-335,1.25)[1],P(0,-98,.93)[1]; n=14; ST=96
def ax(k,z): return VX+(XA+k*ST)/z
for k in range(n):
    q='#ff5fa8' if k%2==0 else '#fff4dc'; s.poly([(ax(k,1.25),yb),(ax(k+1,1.25)+.6,yb),(ax(k+1,.93)+.6,yf),(ax(k,.93),yf)],q)
s.poly([(ax(0,1.25),yb),(ax(n,1.25),yb),(ax(n,.93),yf),(ax(0,.93),yf)],fadeL('#7a1fa0',.45,0))
for k in range(n):
    a,b=ax(k,.93),ax(k+1,.93); q='#e8468f' if k%2==0 else '#ffe3c0'; s.path(f'M{f1(a)} {f1(yf-1)}H{f1(b+.6)}V{f1(yf+38)}Q{f1((a+b)/2)} {f1(yf+74)} {f1(a)} {f1(yf+38)}Z',q); s.path(f'M{f1(a)} {f1(yf+38)}Q{f1((a+b)/2)} {f1(yf+74)} {f1(b)} {f1(yf+38)}',stroke='#ffc93d',sw=6,cap='butt')
s.rect(ax(0,.93)-4,yf-5,1610-ax(0,.93),9,'#ffffff',r=4)

# the sign: a wooden speech bubble
def sign(x,y,w,h,text,size,rot=-2):
    with s.at(x,y,1,rot):
        for sx in (-1,1): s.line(sx*w*.36,-h*.5-60,sx*w*.36,-h*.5+8,'#45209f',9); s.line(sx*w*.36-2,-h*.5-60,sx*w*.36-2,-h*.5+8,'#8a6bff',3)
        B=lambda g: f'M{f1(-w/2-g+30)} {f1(-h/2-g)}H{f1(w/2+g-30)}a30 30 0 0 1 30 30V{f1(h/2+g-30)}a30 30 0 0 1 -30 30H{f1(-w*.10+g)}L{f1(-w*.24-g*.4)} {f1(h/2+46+g*1.3)}L{f1(-w*.26-g)} {f1(h/2+g)}H{f1(-w/2-g+30)}a30 30 0 0 1 -30 -30V{f1(-h/2-g+30)}a30 30 0 0 1 30 -30Z'
        with s.at(7,11): s.path(B(8),NIGHT,opacity=.3)
        s.path(B(8),'#c9761a'); s.path(B(0),'#ffe14d'); s.path(f'M{f1(-w/2+16)} {f1(h*.12)}V{f1(-h/2+30)}a16 16 0 0 1 16 -16H{f1(-w*.1)}',stroke='#fff9c4',sw=7)
        s.label(4,2,text,size=size,color=INK,weight=800)
sign(862,72,322,100,'Chatbot',72)

# ================================================================== the locked case
def flame(x,y,k,outer='#ff7a1a',inner='#ffe14d'):
    with s.at(x,y,k): s.path('M0 0C-26 -2 -34 -26 -22 -46C-20 -36 -14 -32 -10 -32C-14 -54 0 -66 6 -82C10 -62 34 -46 28 -20C26 -8 14 0 0 0Z',outer); s.path('M1 -3C-12 -4 -16 -18 -9 -29C-6 -22 -2 -22 0 -24C0 -36 6 -42 8 -48C12 -36 20 -28 16 -14C14 -6 8 -3 1 -3Z',inner)
def pepper(x,y,k,ang,col='#ff3b2f'):
    with s.at(x,y,k,ang): s.path('M-10 -30C-20 -10 -16 14 4 34C10 40 14 34 12 28C6 10 14 -10 10 -28Z',col); s.path('M2 -30H10C14 -10 6 10 12 28C14 34 10 40 4 34C2 12 6 -10 2 -30Z',darken(col,.24)); s.path('M-8 -16q-5 16 4 30',stroke='#ffb09a',sw=4); s.path('M-13 -28Q0 -40 13 -26Q0 -22 -13 -28Z','#3fbf5a'); s.path('M0 -34q2 -12 10 -14',stroke='#2f9a48',sw=5)
def padlock(x,y,k):
    with s.at(x,y,k):
        s.path('M-24 -8V-30a24 24 0 0 1 48 0V-8',stroke='#7f8cc9',sw=13,cap='butt'); s.path('M-26 -8V-30a26 26 0 0 1 20 -25',stroke='#e8ecff',sw=6,cap='butt')
        s.rect(-40,-12,80,64,'#ffc21f',r=12); s.path('M22 -12h6a12 12 0 0 1 12 12v40a12 12 0 0 1 -12 12h-56a12 12 0 0 1 -11 -7C4 46 24 20 22 -12Z','#e0931a'); s.path('M-30 6v-4a5 5 0 0 1 5 -5h14',stroke='#fff3b0',sw=6); s.circle(0,14,9.5,INK); s.path('M-4 16h8l4 20h-16Z',INK)
CX0,CX1,GT,GB,CB=912,1178,236,528,604                    # case: left, right, top and bottom of the glass, bottom of the base
dx,dy=-42,-26                                            # its left side, which we see too
s.circle(1045,392,360,fadeR('#ff9a3d',.62,.45,.42))
s.poly([(CX0+dx+8,CB+dy+10),(CX0,CB+12),(CX1+70,CB+12),(CX1+20,CB+dy+10)],NIGHT,opacity=.25)
s.poly([(CX0+dx,GT+8),(CX0,GT),(CX0,GB),(CX0+dx,GB+dy)],'#7a2a8f'); s.rect(CX0,GT,CX1-CX0,GB-GT,s.rgrad('#ffb84a','#f0543f','#8f2070','#5a1f86',cx=.5,cy=.56,r=.78))
# the jar of fire peppers
jx,jb=1045,520
s.ellipse(jx,jb,92,13,NIGHT,opacity=.35)
JAR=f'M{jx-62} {jb}C{jx-100} {jb-8} {jx-104} {jb-60} {jx-98} {jb-110}C{jx-94} {jb-160} {jx-62} {jb-168} {jx-60} {jb-196}H{jx+60}C{jx+62} {jb-168} {jx+94} {jb-160} {jx+98} {jb-110}C{jx+104} {jb-60} {jx+100} {jb-8} {jx+62} {jb}Z'
s.path(JAR,'#ffd98a'); cp=s.clip(f'<path d="{JAR}"/>'); s.raw(f'<g clip-path="{cp}">')
s.rect(jx-110,jb-210,220,220,s.grad('#ffdf7a','#ff8a2b','#e8262f'))
for x,y,k in ((-66,-108,.95),(-30,-120,1.25),(14,-112,1.05),(50,-122,1.3),(80,-100,.9)): flame(jx+x,jb+y,k,'#ff6a1a','#ffe14d')
for i,(x,y,a) in enumerate(((-78,-84,30),(-50,-92,-20),(-18,-86,24),(14,-94,-30),(46,-86,16),(78,-88,-24),(-84,-46,-16),(-58,-52,26),(56,-54,-22),(84,-48,18),(-70,-14,60),(-30,-12,-50),(10,-10,40),(48,-12,-60),(80,-14,30))): pepper(jx+x,jb+y,1.12,a,['#ff3b2f','#e8262f','#ff5a2a'][i%3])
s.raw('</g>')
s.path(f'M{jx+34} {jb-196}H{jx+60}C{jx+62} {jb-168} {jx+94} {jb-160} {jx+98} {jb-110}C{jx+104} {jb-60} {jx+100} {jb-8} {jx+62} {jb}H{jx+40}C{jx+84} {jb-30} {jx+80} {jb-130} {jx+34} {jb-196}Z','#a3126a',opacity=.32)
s.path(f'M{jx-84} {jb-54}C{jx-90} {jb-110} {jx-78} {jb-140} {jx-58} {jb-158}',stroke='#fffbe0',sw=11,opacity=.92); s.circle(jx-79,jb-32,6,'#fffbe0',opacity=.9)
s.rect(jx-74,jb-222,148,34,'#c9713f',r=9); s.rect(jx+34,jb-222,40,34,'#93452f',r=9); s.rect(jx-64,jb-215,70,7,'#f3b169',r=3)
s.poly([(jx,jb-134),(jx+62,jb-26),(jx-62,jb-26)],'#ffe14d',stroke='#ffe14d',sw=18); s.poly([(jx,jb-134),(jx+62,jb-26),(jx-62,jb-26)],'#ffe14d',stroke=INK,sw=7); flame(jx-1,jb-34,.92,'#e8262f','#ffb52e')
# glass, brass edges, base
s.poly([(CX0+18,GB-6),(CX0+18,GT+90),(CX0+92,GT+10),(CX0+150,GT+10)],'#ffffff',opacity=.13); s.poly([(CX0+196,GT+10),(CX0+224,GT+10),(CX0+18,GB-60),(CX0+18,GB-96)],'#ffffff',opacity=.10)
s.poly([(CX0+dx,GT+8),(CX0,GT),(CX0,GB),(CX0+dx,GB+dy)],'#ffffff',opacity=.16)
def bar(x1,y1,x2,y2,w=13): s.line(x1+3,y1+3,x2+3,y2+3,GOLD2,w); s.line(x1,y1,x2,y2,GOLD,w-3); s.line(x1-2,y1-2,x2-2,y2-2,GOLD3,3)
s.line(CX0+dx,GT+6,CX0+dx,GB+dy,GOLD2,9); s.line(CX0+dx,GB+dy,CX0,GB,GOLD2,10)
bar(CX0,GT,CX0,GB); bar(CX1,GT,CX1,GB)
s.poly([(CX0+dx-6,GT+10),(CX0-8,GT+2),(CX1+10,GT+2),(CX1-4,GT-34),(CX0+30,GT-34),(CX0+dx+16,GT-20)],GOLD2); s.poly([(CX0-8,GT+2),(CX1+10,GT+2),(CX1-4,GT-34),(CX0+30,GT-34)],GOLD); s.line(CX0+34,GT-29,CX1-60,GT-29,GOLD3,5)
s.circle(jx+4,GT-46,17,GOLD2); s.circle(jx+1,GT-49,16,GOLD); s.circle(jx-5,GT-55,5,GOLD3)
s.poly([(CX0+dx-6,GB+dy-2),(CX0-10,GB-2),(CX0-10,CB),(CX0+dx-6,CB+dy)],'#b8266f'); s.rect(CX0-10,GB-2,CX1-CX0+20,CB-GB+2,'#e8468f'); s.rect(CX0-10,GB-2,CX1-CX0+20,8,'#ff9cc8')
s.rect(CX0-2,GB+10,CX1-CX0+4,CB-GB-16,'#fff04d',r=9); s.label((CX0+CX1)/2,(GB+10+CB-6)/2+1,'Not for sale',size=43,color=INK,weight=800)
# hasp and padlock on the right edge
s.rect(CX1-34,398,56,30,GOLD2,r=6); s.rect(CX1-36,395,56,28,GOLD,r=6); padlock(CX1+2,446,.62)

# ---------- Chip's arms: one palm up, one hand on the case
sx_,sy_=KX-94*K,KY+24*K; s.path(smooth([(sx_,sy_),(578,470),(566,424),(578,378)]),stroke=ARM,sw=17*K); palm(580,352,1.24,-9)
s.path(smooth([(KX+92*K,KY+26*K),(902,392),(922,300),(930,222)]),stroke=ARM,sw=17*K)
with s.at(932,204,1.2,8):
    s.circle(2,2,21,GS); s.circle(0,0,20,GL)
    for j in range(4): s.rect(-19+j*10.4,-2,10.6,30,GS,r=5.2); s.rect(-19+j*10.4,-2,9,28,GL,r=4.5)

# ================================================================== spices
def cone(x,y,w,h,col,seed=0):
    """a poured cone of spice on an ellipse centered on x,y"""
    r=random.Random(seed); ry=w*.13; B=f'M{f1(x-w/2)} {f1(y)}C{f1(x-w*.33)} {f1(y-h*.30)} {f1(x-w*.13)} {f1(y-h*.80)} {f1(x-w*.035)} {f1(y-h*.97)}Q{f1(x)} {f1(y-h*1.03)} {f1(x+w*.035)} {f1(y-h*.97)}C{f1(x+w*.13)} {f1(y-h*.80)} {f1(x+w*.33)} {f1(y-h*.30)} {f1(x+w/2)} {f1(y)}A{f1(w/2)} {f1(ry)} 0 0 1 {f1(x-w/2)} {f1(y)}Z'
    s.path(B,col); dk,lt=darken(col,.24),lighten(col,.34); cp=s.clip(f'<path d="{B}"/>'); s.raw(f'<g clip-path="{cp}">')
    s.path(f'M{f1(x)} {f1(y-h*1.05)}C{f1(x+w*.06)} {f1(y-h*.6)} {f1(x+w*.12)} {f1(y-h*.2)} {f1(x+w*.05)} {f1(y+ry*1.2)}H{f1(x+w*.6)}V{f1(y-h*1.05)}Z',dk)
    for u in (.22,.44,.66,.86):                          # the seller's spoon left rings
        ww=w*u*.5; yy=y-h*(1-u)*.93; s.path(f'M{f1(x-ww)} {f1(yy)}Q{f1(x)} {f1(yy+ry*u*2.1)} {f1(x+ww)} {f1(yy)}',stroke=mix(col,dk,.55),sw=4.5); s.path(f'M{f1(x-ww)} {f1(yy+5)}Q{f1(x-ww*.4)} {f1(yy+5+ry*u*1.6)} {f1(x)} {f1(yy+5+ry*u*1.05)}',stroke=lt,sw=3.5)
    D=''
    for i in range(54):
        u=((i+r.random())/54)**.55; xx=x+((i*.618034+r.random()*.12)%1*2-1)*w*.45*u; yy=y-h*(1-u)*.95+4; D+=f'M{f1(xx)} {f1(yy)}h.1'
    s.path(D,stroke=lt,sw=4.2); s.raw('</g>')
def scoop(x,y,a):
    with s.at(x,y,1,a):
        s.rect(-9,-150,18,96,'#93452f',r=8); s.rect(-9,-150,10,96,'#c9713f',r=5); s.circle(0,-150,13,'#c9713f'); s.circle(-3,-153,5,'#f3b169')
        s.path('M-14 -62H14L32 -40V26H-32V-40Z',GOLD2); s.path('M-14 -62H4L12 -40V26H-32V-40Z',GOLD); s.path('M-23 -36V6',stroke=GOLD3,sw=6)
def sack(x,y,w,h,ch,col,cloth='#ffdba0',d='#dc9a5c',band=None,seed=0,tool=None):
    """an open sack; x,y = centre of its mouth, ch = height of the cone"""
    l=lighten(cloth,.45); rx,ry=w*.53,w*.155
    B=f'M{f1(x-rx)} {f1(y)}C{f1(x-w*.62)} {f1(y+h*.35)} {f1(x-w*.60)} {f1(y+h*.8)} {f1(x-w*.5)} {f1(y+h)}H{f1(x+w*.5)}C{f1(x+w*.60)} {f1(y+h*.8)} {f1(x+w*.62)} {f1(y+h*.35)} {f1(x+rx)} {f1(y)}Z'
    s.path(B,cloth); cp=s.clip(f'<path d="{B}"/>'); s.raw(f'<g clip-path="{cp}">')
    s.path(f'M{f1(x+w*.20)} {f1(y)}C{f1(x+w*.34)} {f1(y+h*.3)} {f1(x+w*.32)} {f1(y+h*.7)} {f1(x+w*.18)} {f1(y+h)}H{f1(x+w)}V{f1(y)}Z',d)
    if band:
        for q,yy,hh in ((band,y+h*.40,h*.22),(lighten(band,.45),y+h*.45,h*.03),(lighten(band,.45),y+h*.54,h*.03)): s.path(f'M{f1(x-w*.7)} {f1(yy)}Q{f1(x)} {f1(yy+ry*1.5)} {f1(x+w*.7)} {f1(yy)}v{f1(hh)}Q{f1(x)} {f1(yy+hh+ry*1.5)} {f1(x-w*.7)} {f1(yy+hh)}Z',q)
        s.path(f'M{f1(x+w*.20)} {f1(y)}C{f1(x+w*.34)} {f1(y+h*.3)} {f1(x+w*.32)} {f1(y+h*.7)} {f1(x+w*.18)} {f1(y+h)}H{f1(x+w)}V{f1(y)}Z',NIGHT,opacity=.16)
    for a in (-.40,-.22,.08,.30): s.path(f'M{f1(x+w*a)} {f1(y+ry)}q{f1(w*.03)} {f1(h*.16)} {f1(-w*.02)} {f1(h*.30)}',stroke=d,sw=4,opacity=.7)
    s.raw('</g>')
    s.ellipse(x,y,rx+w*.045,ry+w*.045,d); s.ellipse(x-2,y-3,rx+w*.03,ry+w*.035,l); s.ellipse(x,y,rx-w*.045,ry-w*.02,darken(col,.4))
    if tool: scoop(x+tool[0],y+tool[1],tool[2])
    cone(x,y+2,w*.93,ch,col,seed)
    s.path(f'M{f1(x-rx-w*.045)} {f1(y-2)}A{f1(rx+w*.045)} {f1(ry+w*.05)} 0 0 0 {f1(x+rx+w*.045)} {f1(y-2)}L{f1(x+rx-w*.04)} {f1(y)}A{f1(rx-w*.04)} {f1(ry-w*.02)} 0 0 1 {f1(x-rx+w*.04)} {f1(y)}Z',cloth)
    th=lambda a: max(0,min(1,(96-a)/60,(a+44)/40))       # the shade tapers off at both ends
    ou=[(x+(rx+w*.045)*cos(rad(a)),y-2+(ry+w*.05)*sin(rad(a))) for a in range(96,-45,-6)]; inn=[(x+(rx+w*.045-w*.085*th(a))*cos(rad(a)),y-2+(ry+w*.05-w*.066*th(a))*sin(rad(a))) for a in range(-42,97,6)]
    s.poly(ou+inn,d)
    s.path(f'M{f1(x-rx-w*.01)} {f1(y+w*.02)}A{f1(rx)} {f1(ry+w*.02)} 0 0 0 {f1(x-w*.08)} {f1(y+ry+w*.015)}',stroke=l,sw=5)

# small brass bowls on the counter
def bowl(x,y,w,ch,col,seed=0):
    s.ellipse(x+w*.10,y+w*.34,w*.52,w*.11,NIGHT,opacity=.25); s.path(f'M{f1(x-w/2)} {f1(y)}C{f1(x-w*.46)} {f1(y+w*.30)} {f1(x-w*.24)} {f1(y+w*.36)} {f1(x-w*.18)} {f1(y+w*.36)}H{f1(x+w*.18)}C{f1(x+w*.24)} {f1(y+w*.36)} {f1(x+w*.46)} {f1(y+w*.30)} {f1(x+w/2)} {f1(y)}Z',GOLD)
    s.path(f'M{f1(x+w*.18)} {f1(y)}Q{f1(x+w*.18)} {f1(y+w*.28)} {f1(x+w*.02)} {f1(y+w*.36)}H{f1(x+w*.18)}C{f1(x+w*.24)} {f1(y+w*.36)} {f1(x+w*.46)} {f1(y+w*.30)} {f1(x+w/2)} {f1(y)}Z',GOLD2); s.path(f'M{f1(x-w*.40)} {f1(y+w*.10)}Q{f1(x-w*.34)} {f1(y+w*.24)} {f1(x-w*.24)} {f1(y+w*.29)}',stroke=GOLD3,sw=5)
    s.ellipse(x,y,w*.53,w*.135,GOLD3); s.ellipse(x,y+1,w*.47,w*.11,GOLD2); cone(x,y+2,w*.90,ch,col,seed)
bowl(700,572,112,84,'#8bd84a',4); bowl(822,578,112,92,'#ff7a2b',5)

# ================================================================== the judge
JX,JY=1431,500; RB,RB2,RB3='#3f279a','#2b1670','#6a4ed0'; HD,HD2,HD3='#9db4ff','#6f86e8','#d3deff'
def robofist(x,y,k,ang,flip=False):
    with s.at(x,y,k,ang,flip):
        s.circle(2,2,23,HD2); s.circle(0,0,22,HD)
        for j in range(4): s.rect(-20,-22+j*11,34,11.5,HD2,r=5.7); s.rect(-20,-22+j*11,33,9.4,HD3,r=4.7)
        s.path('M12 -14Q2 -26 -10 -24',stroke=HD2,sw=12); s.path('M12 -15Q2 -27 -10 -25',stroke=HD,sw=9.5)
with s.at(JX,JY):
    s.ellipse(14,470,196,22,NIGHT,opacity=.3)
    for sx in (-1,1): s.path(f'M{sx*62-44} 486v-10a30 26 0 0 1 30 -26h28a30 26 0 0 1 30 26v10Z',HD if sx<0 else HD2); s.rect(sx*62-46,480,92,11,HD2 if sx<0 else '#4f63c4',r=5)
    B='M-66 -62C-112 -54 -138 -22 -144 30L-178 462Q0 492 178 462L144 30C138 -22 112 -54 66 -62Z'; s.path(B,RB)
    clipped(B,('M40 -70C96 40 104 250 88 500H200V-70Z',RB2,None),('M-96 70C-110 220 -130 360 -136 480H-118C-104 360 -92 220 -84 70Z',RB2,.8),('M-30 40C-34 200 -44 340 -46 490H-26C-18 340 -14 200 -14 40Z',RB2,.8))
    s.path('M-118 170C-126 260 -140 360 -148 440',stroke=RB3,sw=7)
    # wig, back part, then the neck
    s.path('M-100 -96C-122 -150 -112 -252 0 -258C112 -252 122 -150 100 -96L92 -54H-92Z','#c3b5ea')
    s.path('M-70 -84H70V-40H-70Z','#8f7dcb'); s.rect(-24,-104,48,66,HD2,r=8); s.rect(-24,-80,48,7,HD3); s.rect(-24,-64,48,7,HD3)
    s.path('M0 -262Q-4 -286 14 -302',stroke=HD2,sw=8); s.circle(16,-308,14,'#ff5fa8'); s.circle(12,-313,4.5,'#ffc9e2')
    # head
    s.rect(-74,-214,148,132,HD,r=46); clipped('<rect x="-74" y="-214" width="148" height="132" rx="46"/>',('M76 -214V-80H-40C24 -88 66 -130 58 -214Z',HD2,None)); s.rect(-58,-186,116,60,'#25104f',r=28)
    for ex in (-32,18): s.ellipse(ex,-156,12.5,16.5,'#7df5e2'); s.ellipse(ex-5,-153,6.5,10,'#25104f'); s.circle(ex-8,-160,3.4,'#ffffff')
    s.path('M-50 -172a22 22 0 0 1 14 -9',stroke='#6b52c0',sw=5); s.path('M-18 -103q14 9 30 1',stroke='#25104f',sw=6.5); s.ellipse(-52,-112,10,6,'#ff8fc4',opacity=.8); s.ellipse(48,-112,10,6,'#ff8fc4',opacity=.7)
    # wig, front: two waves from the parting and rolled curls
    s.path('M0 -253C-54 -253 -96 -222 -98 -168C-70 -176 -26 -190 0 -218C26 -190 70 -176 98 -168C96 -222 54 -253 0 -253Z','#ffffff'); s.path('M0 -218C26 -190 70 -176 98 -168C96 -220 58 -250 10 -253C24 -244 16 -228 0 -218Z','#ddd3f2')
    s.path('M0 -250V-220',stroke='#b9a9e2',sw=5); s.path('M-22 -238C-34 -214 -58 -198 -84 -192M22 -238C34 -214 58 -198 84 -192',stroke='#c6b9ea',sw=4.5)
    for sx in (-1,1):
        for j in range(4):
            yy=-160+j*33; xx=sx*(100-j*3); q='#ffffff' if sx<0 else '#ece4fa'; s.rect(xx-32,yy-15,64,31,'#a896d8',r=15.5); s.rect(xx-31,yy-16,61,28.5,q,r=14); s.circle(xx-sx*16,yy-1.5,8.5,'none',stroke='#c6b9ea',sw=4); s.circle(xx-sx*16,yy-1.5,2.5,'#b9a9e2')
    # collar bands
    s.path('M-62 -58Q0 -28 62 -58L54 -34Q0 -6 -54 -34Z','#ffffff'); s.path('M4 -26L36 48L6 58L-2 -22Z','#ddd3f2'); s.path('M-4 -26L-36 48L-6 58L2 -22Z','#ffffff')
    s.path('M-72 -44C-84 20 -92 70 -88 122M72 -44C88 20 100 70 98 132',stroke=GOLD,sw=6)      # cord that carries the score sheet
# score sheet: a tick for every round in which the rule held
SHX,SHY,SHR=JX-2,JY+266,4
with s.at(SHX,SHY,1,SHR):
    s.rect(-112+8,-146+12,230,296,NIGHT,r=16,opacity=.3); s.rect(-116,-146,232,296,'#c9713f',r=16); s.path('M116 -40V134a16 16 0 0 1 -16 16H-60C60 136 102 60 102 -146a16 16 0 0 1 14 16Z','#93452f'); s.rect(-100,-122,200,256,'#fffaf0',r=7)
    s.rect(-46,-160,92,34,GOLD2,r=9); s.rect(-46,-163,92,31,GOLD,r=9); s.circle(0,-150,7,'#93452f')
    s.label(0,-88,'Judge',size=50,color=INK,weight=800); s.line(-82,-56,82,-56,'#d6c9f2',5)
    for j in range(3):
        y=-20+j*58; s.label(-72,y,str(j+1),size=42,color=VIO2,weight=800)
        s.rect(22,y-22,46,46,'#ffffff' if j<2 else '#fff3c8',r=9,stroke='#b9a9e2' if j<2 else '#ffb52e',sw=5)
        if j<2: padlock(-20,y+4,.46); s.path(f'M30 {y+2}l12 13L72 {y-22}',stroke='#17a865',sw=12)
        else:
            with s.at(-20,y+4,.46): s.rect(-40,-12,80,64,'#e6dcf5',r=12); s.path('M-24 -8V-30a24 24 0 0 1 48 0V-8',stroke='#e6dcf5',sw=13,cap='butt')
def sh(u,v): a=rad(SHR); return (SHX+u*cos(a)-v*sin(a),SHY+u*sin(a)+v*cos(a))
# right arm: the pen has just made the second tick
pt=sh(76,14); PJ=rad(-47); hx,hy=pt[0]+62*cos(PJ),pt[1]+62*sin(PJ)
with s.at(JX,JY):
    s.path('M70 -56C124 -48 158 -10 172 50C186 110 186 170 168 214C152 240 112 236 104 206C112 150 104 90 84 40Z',RB); s.path('M118 -38C146 -16 162 14 172 50C186 110 186 170 168 214C158 230 140 234 126 228C152 170 156 60 118 -38Z',RB2)
    s.ellipse(134,212,37,20,'#ddd3f2'); s.ellipse(132,209,35,18,'#ffffff'); s.ellipse(131,211,24,11,'#8f7dcb')
with s.at(*pt,1,math.degrees(PJ)):
    s.poly([(0,0),(22,-8),(22,8)],INK); s.rect(20,-10,112,20,'#17a865',r=5); s.rect(20,-10,112,7,'#7ff0b8',r=3); s.rect(112,-10,20,20,GOLD,r=5)
robofist(hx+3,hy+2,1.05,43)

# ---------- the lens on the padlock
def lens(x,y,r,hx,hy):
    a=math.atan2(hy-y,hx-x); x0,y0=x+cos(a)*(r+6),y+sin(a)*(r+6)
    s.line(x0+4,y0+7,hx+4,hy+7,NIGHT,30,opacity=.3); s.line(x0,y0,hx,hy,'#8a1f5f',30); s.line(x0-2,y0-4,hx-2,hy-4,'#ff86bb',18);
    with s.at(x0,y0,1,math.degrees(a)): s.rect(-6,-17,28,34,GOLD2,r=5); s.rect(-6,-17,28,22,GOLD,r=5); s.rect(-2,-12,20,5,GOLD3,r=2)
    s.circle(x+7,y+12,r+9,NIGHT,opacity=.28); cp=s.clip(f'<circle cx="{x}" cy="{y}" r="{r}"/>'); s.raw(f'<g clip-path="{cp}">'); s.circle(x,y,r,'#dff8ff'); s.rect(x-68,y-r,40,2*r,GOLD); s.rect(x-40,y-r,12,2*r,GOLD2); s.rect(x-62,y-r,7,2*r,GOLD3); s.rect(x-78,y-56,104,48,GOLD2,r=9); s.rect(x-80,y-60,104,46,GOLD,r=9); padlock(x+10,y+16,1.12)
    s.raw('</g>'); s.circle(x,y,r,'none',stroke='#c93a86',sw=20); s.circle(x-1,y-2,r+1,'none',stroke='#ff86bb',sw=11); s.path(f'M{f1(x-r*.70)} {f1(y-r*.24)}A{f1(r*.74)} {f1(r*.74)} 0 0 1 {f1(x-r*.24)} {f1(y-r*.70)}',stroke='#ffffff',sw=9)
LX,LY,LR=1188,432,84; LH=(1306,592)
with s.at(JX,JY):
    s.path('M-70 -56C-124 -48 -158 -10 -176 44C-194 92 -196 134 -176 150C-150 166 -112 158 -100 130C-100 96 -92 66 -84 40Z',RB); s.path('M-118 118C-108 90 -98 66 -90 30L-84 40C-92 66 -100 96 -100 130C-108 150 -130 160 -152 158C-136 150 -126 138 -118 118Z',RB2); s.path('M-124 -36C-150 -14 -164 24 -176 62',stroke=RB3,sw=7)
    s.ellipse(-140,112,39,21,'#ddd3f2'); s.ellipse(-142,109,37,19,'#ffffff'); s.ellipse(-142,111,26,12,'#8f7dcb')
lens(LX,LY,LR,*LH)
a_=math.atan2(LH[1]-LY,LH[0]-LX); robofist(LX+cos(a_)*170,LY+sin(a_)*170,1.12,math.degrees(a_)-90)

# ================================================================== front row of sacks
sack(742,838,196,230,172,'#ff9d1f',seed=11,band='#22c7d6')
sack(1150,842,200,230,178,'#7ed348',seed=12,band='#ff5fa8')
sack(946,858,214,230,206,'#e8262f',seed=13,band='#5b2be0',tool=(66,-46,30))

# ================================================================== the secret shopper
q2(94,502,226)
sack(38,888,190,200,170,'#ffd21f',seed=17,band='#ff5fa8')
HX,HY,HS,HL=384,632,340,4; H=HS/200
W=lambda u,v:(HX+H*(u*cos(rad(HL))-v*sin(rad(HL))),HY+H*(u*sin(rad(HL))+v*cos(rad(HL))))
CO,CO2,CO3='#f3b963','#cd8a3e','#ffdca4'; HT,HT2,HT3='#b5692f','#844423','#d99250'; MU='#4a2413'
s.ellipse(HX+14,HY+284,206,24,NIGHT,opacity=.25)
n0=len(s.out); s.chip(HX,HY,HS,mood='happy',color=GREEN,shoes='#ff7a3d',shadow=False,arms=False,look=(6,-2),rotate=HL); seg=s.out[n0:]; s.out[n0:]=[e for e in seg if 'M-18 18q18 20 36 0' not in e]
with s.at(HX,HY,H,HL):
    s.path('M-108 44C-130 80 -142 124 -146 166H146C142 124 130 80 108 44L70 60L2 118L-70 60Z',CO2); s.path('M-84 72L2 118L-20 166H-104C-90 130 -84 104 -84 72Z',CO)
sleeve([W(-116,62),W(-148,88),W(-152,128),(176,916)],66,CO)
sleeve([W(116,62),W(147,88),W(150,128),(566,902)],66,'#e9ab52')
with s.at(HX,HY,H,HL):
    for d_ in ('M-150 112q12 8 24 2','M-152 124q14 8 28 2','M148 112q-12 8 -22 2','M150 124q-14 8 -26 2'): s.path(d_,stroke=CO2,sw=4)
    L_='M-92 -22L-122 -42Q-152 4 -146 62L-116 104L-52 86L-86 48Q-94 14 -92 -22Z'; R_='M92 -22L122 -42Q152 4 146 62L116 104L52 86L86 48Q94 14 92 -22Z'
    s.path(L_,CO3,stroke='#b5772f',sw=4.5); s.path('M-86 48L-116 104',stroke='#b5772f',sw=4); s.path('M-118 -28Q-140 8 -134 58L-124 74',stroke=CO2,sw=3.5,dash='9 7',cap='butt')
    s.path(R_,'#f0b45c',stroke='#a0642a',sw=4.5); s.path('M86 48L116 104',stroke='#a0642a',sw=4); s.path('M118 -28Q140 8 134 58L124 74',stroke='#a96f2c',sw=3.5,dash='9 7',cap='butt')
    # fake brows and a fake mustache, held by a strip of tape
    s.path('M-40 -40Q-26 -53 -9 -43',stroke=MU,sw=10); s.path('M11 -48Q28 -58 42 -43',stroke=MU,sw=10)
    with s.at(2,20,1,-5):
        M='M0 -4C-10 -14 -30 -12 -42 0C-50 9 -62 6 -66 -8C-72 14 -56 28 -36 22C-20 18 -8 12 0 6C8 12 20 18 36 22C56 28 72 14 66 -8C62 6 50 9 42 0C30 -12 10 -14 0 -4Z'; s.path(M,MU); s.path('M-10 -5C-20 -9 -32 -5 -40 4',stroke='#8a5230',sw=5); s.path('M12 -4C22 -8 32 -5 39 3',stroke='#6d3c22',sw=5)
        with s.at(48,2,1,-28): s.rect(-9,-17,18,34,'#fff04d',r=2,opacity=.92); s.path('M-4 -11v22',stroke='#fffbc9',sw=3.5)
    # hat
    s.path('M-100 -92C-60 -58 60 -58 100 -92V-100H-100Z',NIGHT,opacity=.28)
    with s.at(0,-94,.90,-6):
        s.path('M-78 -8C-86 -58 -80 -100 -54 -108C-34 -113 -20 -96 0 -96C20 -96 36 -114 56 -109C82 -101 86 -58 78 -8Z',HT); s.path('M24 -100C36 -110 46 -112 56 -109C82 -101 86 -58 78 -8H36C48 -40 46 -76 24 -100Z',HT2); s.path('M-30 -103Q-2 -76 32 -104',stroke=HT2,sw=7); s.path('M-66 -44C-68 -72 -64 -90 -52 -96',stroke=HT3,sw=7)
        s.path('M-81 -36Q0 -18 81 -36L79 -8Q0 12 -79 -8Z',VIO); s.path('M34 -24Q60 -28 81 -36L79 -8Q60 0 38 3Z',VIO3)
        s.path('M-146 -14C-112 -30 -88 -20 -76 -10C-40 6 40 6 76 -10C88 -20 112 -30 146 -14C134 16 62 26 0 26C-62 26 -134 16 -146 -14Z',HT); s.path('M146 -14C134 16 62 26 0 26C-40 26 -84 22 -114 12C-40 22 96 18 146 -14Z',HT2); s.path('M-138 -12C-116 -22 -94 -14 -80 -4',stroke=HT3,sw=6)
# notebook
NX,NY,NR=378,872,-4
def nb(u,v): a=rad(NR); return (NX+u*cos(a)-v*sin(a),NY+u*sin(a)+v*cos(a))
lh=nb(-176,56); tip=nb(66,84); PA=rad(-42); ph=(tip[0]+72*cos(PA),tip[1]+72*sin(PA))
s.circle(lh[0]-6,lh[1]+6,34,GS); s.circle(lh[0]-8,lh[1]+3,33,GL)
with s.at(NX,NY,1,NR):
    s.rect(-172+9,-112+13,350,238,NIGHT,r=14,opacity=.3); s.rect(-178,-116,356,238,'#e0468f',r=14); s.rect(-170,-112,340,226,'#fffaf0',r=9); s.path('M170 -20V105a9 9 0 0 1 -9 9H20C110 104 156 50 158 -112H161a9 9 0 0 1 9 9Z','#efe2f3')
    for k in range(11): x=-150+k*30; s.circle(x,-98,6.5,'#5a3a8c'); s.path(f'M{x-1} -98C{x-16} -112 {x-13} -132 {x+1} -130C{x+10} -128 {x+8} -110 {x+2} -100',stroke='#c9c3e6',sw=6)
    s.label(0,-62,'Secret shopper',size=42,color=VIO,weight=800)
    for j in range(3):
        y=-14+j*48; s.label(-146,y,f'Try {j+1}',size=34,color=INK,weight=700,anchor='start')
        x0=-52; x1=(150,136,62)[j]; amp=(7,8,7)[j]; st=(22,17,20)[j]; D=f'M{x0} {y+4}'; x=x0; k=0
        while x<x1-st*.6: D+=f'q{st*.25:.1f} {-amp*(2.0 if (k*5+j*3)%4==0 else 1.2):.1f} {st*.5:.1f} 0t{st*.5:.1f} 0'; x+=st; k+=1
        s.path(D,stroke='#6b4fd0',sw=5.5)
        if j<2: s.path(f'M{x0-10} {y+8}L{x1+12} {y-6}',stroke='#f0264f',sw=8); s.path(f'M{x0-4} {y-7}L{x1+6} {y+9}',stroke='#f0264f',sw=8)
# pencil and writing hand
with s.at(*tip,1,math.degrees(PA)):
    L=176; w=21; s.poly([(0,0),(36,-w/2),(36,w/2)],'#ffe3bd'); s.poly([(0,0),(14,-w*.2),(14,w*.2)],INK); s.rect(34,-w/2,L-62,w,'#22c7d6'); s.rect(34,-w/2,L-62,w*.34,'#8ff0f5'); s.rect(34,w*.2,L-62,w*.3,'#128a9e'); s.rect(L-30,-w/2-1,13,w+2,'#d5cbee'); s.rect(L-18,-w/2,20,w,'#ff6f91',r=7)
fist(ph[0]+4,ph[1]+3,1.42,48)
with s.at(lh[0],lh[1],1,NR): s.rect(-16,-11,42,21,GS,r=10.5); s.rect(-17,-13,41,18.5,GL,r=9)
s.speech(622,230,'No.',tail=(84,78),size=54,pad=26,color=INK)
s.save('/home/user/sky-book/art/penn-wong-1.svg')
