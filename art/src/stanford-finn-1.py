import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A grand dance hall at night, seen from above. The long painted trail is practice; it ends at a gold ring from which each of three new dances is only three steps away.
s=Scene('stanford-finn-1','tangerine',title='A good starting spot on the dance floor',
 desc='A grand dance hall at night, seen from above. One long winding trail of blue footprints comes from a far door and ends at a gold ring, where Chip, a small blue GPU character, balances on one foot, ready to go. From the ring three short trails of three footprints each lead to three spotlights: a waltzing couple, a breakdancer and a ballerina.')
c=s.c; INK=c.ink; R=random.Random(5); cos,sin,rad=math.cos,math.sin,math.radians

# ---- helpers -------------------------------------------------------------
def smooth(pts,closed=True,k=.17):
    """soft outline through points (Catmull-Rom as Bezier curves)"""
    n=len(pts); g=(lambda i: pts[i%n]) if closed else (lambda i: pts[max(0,min(n-1,i))])
    d=f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if closed else n-1):
        a,b,e,h=g(i-1),g(i),g(i+1),g(i+2)
        d+=f'C{f1(b[0]+(e[0]-a[0])*k)} {f1(b[1]+(e[1]-a[1])*k)} {f1(e[0]-(h[0]-b[0])*k)} {f1(e[1]-(h[1]-b[1])*k)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if closed else '')
def tube(q,c0=.9,c1=.9):
    """tapered limb through (x, y, width) points, with round ends"""
    L,Rr=[],[]; n=len(q)
    for i,(x,y,w) in enumerate(q):
        a,b=q[max(0,i-1)],q[min(n-1,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dy) or 1; L.append((x+dy/l*w/2,y-dx/l*w/2)); Rr.append((x-dy/l*w/2,y+dx/l*w/2))
    def cap(p,o,k): l=math.hypot(p[0]-o[0],p[1]-o[1]) or 1; return (p[0]+(p[0]-o[0])/l*p[2]/2*k,p[1]+(p[1]-o[1])/l*p[2]/2*k)
    return smooth(([cap(q[0],q[1],c0)] if c0 else [])+L+([cap(q[-1],q[-2],c1)] if c1 else [])+Rr[::-1])
BIG='M-2000 -2000H4000V4000H-2000Z'
def solid(d,col,dx=6,dy=4,dk=None,lt=None,e=0):
    """a shape with a darker plane on its right and lower side and, if e, a light edge on the upper left"""
    s.path(d,col); g=f'<g clip-path="{s.clip(f"<path d=\'{d}\'/>")}">'
    if dx or dy: g+=f'<path d="{BIG}{d}" fill-rule="evenodd" fill="{dk or darken(col,.25)}" transform="translate({-dx} {-dy})"/>'
    if e: g+=f'<path d="{BIG}{d}" fill-rule="evenodd" fill="{lt or lighten(col,.4)}" transform="translate({e} {round(e*.8,1)})"/>'
    s.raw(g+'</g>')
def inside(d,*draw):
    """paths (d, fill) clipped to a shape"""
    s.raw(f'<g clip-path="{s.clip(f"<path d=\'{d}\'/>")}">')
    for a in draw: s.path(a[0],a[1],opacity=a[2] if len(a)>2 else None)
    s.raw('</g>')

# ---- the three new dances ------------------------------------------------
def waltz():
    """a couple in ballroom hold, about 400 tall; origin on the floor between them. He faces us, she has her back to us"""
    M1,M2='#8d5a3b','#6a3d2b'; W1,W2='#f1b98f','#d48f68'; TX,TXd,TXl='#3a1450','#270a3a','#6b3a86'; G,Gd,Gl='#8f4bea','#5f2ab8','#b98cff'
    # his far arm, reaching out to the right, then her arm along it
    solid(tube([(-8,-276,30),(60,-284,25),(118,-304,19)]),TX,5,4)
    s.path('M112 -302L128 -309',stroke='#ffffff',sw=17,cap='butt'); s.circle(140,-315,14,M1)
    # his legs and tails
    solid(tube([(-60,-190,46),(-80,-104,36),(-104,-22,25)],.4,0),TXd,0,0); s.path('M-118 -26h28l4 20q-4 8 -14 8h-42q-4 -14 14 -18Z','#16051f'); s.path('M-136 -4q10 -8 20 -10',stroke='#8a62a6',sw=4)
    s.path(smooth([(-82,-200),(-104,-150),(-112,-96),(-96,-92),(-70,-130),(-52,-190)]),TX)
    # his body
    B=smooth([(-92,-286),(-70,-300),(-34,-302),(-4,-290),(8,-262),(0,-220),(-6,-172),(-44,-164),(-82,-172),(-86,-226)]); solid(B,TX,8,0,TXd,TXl,4)
    s.path('M-52 -304L-34 -226L-10 -300Z','#ffffff'); s.path('M-34 -226L-10 -300L-20 -302Z','#d9cbee'); s.path('M-54 -302L-62 -272L-50 -266L-56 -256L-34 -214L-46 -262Z',TXl); s.path('M-10 -300L-2 -270L-14 -264L-8 -254L-32 -214L-20 -262Z',mix(TX,TXl,.5))
    # his head
    s.path('M-50 -326H-18V-304Q-34 -290 -50 -304Z',M2)
    with s.at(-34,-352,1,7):
        s.circle(-27,2,8,M2); F='M-26 -26C-30 10 -22 34 4 36C26 34 34 12 30 -26Z'; s.path(F,M1); inside(F,('M16 -30C22 4 14 30 -14 38H40V-30Z',M2,.7))
        s.path('M-31 4C-38 -24 -30 -46 -2 -48C26 -50 40 -34 33 -8C30 -18 26 -24 18 -26C2 -18 -14 -20 -22 -22C-26 -14 -27 -6 -31 4Z','#1f0d24'); s.path('M-18 -39q10 -6 22 -4',stroke='#5b3a62',sw=5)
        for x in (-4,18): s.ellipse(x,-3,3.6,5,NIGHT)
        s.path('M-11 -14q6 -5 12 -2M13 -16q6 -3 11 1',stroke='#1f0d24',sw=4); s.path('M8 2q6 6 -1 8',stroke=M2,sw=3.5); s.path('M-6 16Q8 28 22 14Q8 18 -6 16Z','#ffffff'); s.path('M-6 16Q8 28 22 14',stroke='#5a1f22',sw=3.5); s.ellipse(-13,10,6,4,'#d8664a',opacity=.6)
    s.path('M-48 -306L-34 -298L-48 -288ZM-20 -306L-34 -298L-20 -288Z','#ff5f9c'); s.circle(-34,-297,5,'#d43c76')
    # her gown: a great bell that swings to the right
    GW='M22 -186C-6 -140 -58 -74 -92 -18C-96 -4 -80 -2 -66 -8C-52 6 -30 8 -16 -2C4 14 34 14 50 0C72 14 104 10 118 -8C140 2 172 -8 196 -36C206 -52 196 -62 184 -66C138 -88 92 -134 70 -186Z'
    solid(GW,G,0,0); inside(GW,('M46 -190C52 -120 70 -40 118 40H230V-60C160 -90 110 -130 78 -190Z',Gd,.62),('M30 -186C16 -120 -14 -50 -44 20H-14C6 -50 34 -120 42 -186Z',Gl,.75),('M60 -186C74 -130 118 -70 176 -30L196 -60C140 -90 96 -130 74 -186Z',Gl,.55),('M22 -186C-6 -140 -58 -74 -92 -18L-76 -4C-44 -70 0 -130 30 -186Z','#d3b3ff',.55))
    s.path('M-88 -14C-80 -2 -74 -4 -66 -8C-52 6 -30 8 -16 -2C4 14 34 14 50 0C72 14 104 10 118 -8C140 2 172 -8 196 -36',stroke='#ffd9f2',sw=8)
    for x,y,r in ((-34,-62,4),(6,-46,5),(0,-104,4),(44,-60,4),(84,-40,5),(76,-92,4),(120,-52,4),(148,-34,5),(-52,-30,4),(22,-20,4),(100,-100,3),(20,-140,4)): s.poly([(x,y-r*1.7),(x+r*.5,y-r*.5),(x+r*1.7,y),(x+r*.5,y+r*.5),(x,y+r*1.7),(x-r*.5,y+r*.5),(x-r*1.7,y),(x-r*.5,y-r*.5)],'#fff3c9')
    # her back, an open dress, and the arm that lies along his
    solid(tube([(74,-252,25),(112,-272,20),(140,-314,15)]),W1,4,3,W2); 
    TOR=smooth([(10,-256),(26,-268),(62,-268),(82,-256),(80,-226),(70,-186),(46,-180),(22,-186),(12,-224)]); solid(TOR,W1,7,0,W2)
    DR='M10 -238C16 -222 28 -200 46 -196C64 -200 76 -218 82 -240L80 -222L72 -180Q46 -170 20 -180L12 -222Z'; solid(DR,G,7,0,Gd); s.path('M20 -186Q46 -176 72 -186',stroke='#ffe14d',sw=7)
    s.path('M44 -258Q41 -230 45 -204',stroke=W2,sw=3.5)
    # her head, turned to him
    s.path('M34 -290H60V-262Q46 -254 34 -262Z',W2)
    with s.at(42,-314,1,-8):
        s.path('M-24 -26C-30 -18 -30 -8 -34 2C-38 6 -36 9 -31 10C-32 16 -32 18 -29 20C-30 30 -20 34 -6 30C16 26 26 6 24 -14L6 -34Z',W1); s.path('M-31 17q7 3 11 -3',stroke='#b03050',sw=4); s.path('M-25 -5q6 5 11 -1M-25 -2l-6 2',stroke=NIGHT,sw=3.6); s.path('M-28 -15q7 -5 13 -1',stroke='#7a3417',sw=3.6); s.ellipse(-14,9,6,4,'#ff7f8f',opacity=.7)
        H=smooth([(-27,-24),(-14,-40),(10,-42),(28,-28),(32,-4),(24,18),(10,22),(6,4),(-4,-14),(-20,-20)]); solid(H,'#b5442c',5,3,'#8c2f24','#e0774a',4); solid(smooth([(20,0),(36,-6),(46,8),(42,24),(26,28),(15,16)]),'#b5442c',5,4,'#8c2f24','#e0774a',3); s.circle(2,9,5.5,W1)
        for a in range(5): s.circle(16+9*cos(a*1.257),-4+9*sin(a*1.257),6,'#ffe14d')
        s.circle(16,-4,5,'#ff7a3d'); s.circle(1,18,4,'#ffe14d')
    # his arm round her back, then her arm resting on his shoulder
    solid(tube([(-84,-276,34),(-92,-226,29),(-40,-218,22)],.7,0),TX,4,6,TXd,TXl,4); s.path('M-44 -219L-30 -219',stroke='#ffffff',sw=20,cap='butt'); s.circle(-20,-219,12,M1)
    for k in range(4): s.path(f'M{-18} {-226+k*5}L{4-k*2} {-231+k*7}',stroke=M1 if k%2==0 else mix(M1,M2,.4),sw=7.5)
    solid(tube([(16,-254,24),(-24,-258,19),(-60,-277,14)]),W1,3,5,W2)
    for k,(u,v) in enumerate(((-86,-279),(-87,-271),(-83,-264))): s.path(f'M-66 {-278+k*4}L{u} {v}',stroke=W1 if k!=1 else mix(W1,W2,.35),sw=7.5)

def breaker():
    """a one-hand freeze, about 330 tall; origin = the hand on the floor"""
    S1,S2='#c68642','#9a5f2a'; H1,H2,H3='#ffe14d','#e0a81f','#fff6b0'; P1,P2,P3='#4b3fd1','#2f2596','#8f86ff'
    def shoe(x,y,rot,flip=False,k=1):
        with s.at(x,y,k,rot,flip):      # sole down, toe to the right
            s.path('M-20 -30H8C12 -20 26 -14 38 -8C44 -4 44 4 40 6H-22Z','#ff4f79'); s.path('M8 -30C12 -20 26 -14 38 -8C44 -4 44 4 40 6H14C20 -6 6 -14 0 -30Z','#c92f5c'); s.rect(-25,4,69,11,'#ffffff',r=5); s.rect(14,4,30,11,'#d9d3ee',r=5); s.path('M2 -20l12 -5M8 -13l12 -6',stroke='#ffffff',sw=4.5); s.circle(-9,-13,6,'#ffffff')
    # far leg, stretched to the upper right
    solid(tube([(70,-196,56),(124,-232,50),(184,-272,38)],.4,.2),P2,6,6,darken(P2,.25)); shoe(212,-294,236)
    # free arm
    solid(tube([(-10,-128,36),(-60,-150,31),(-92,-186,25)],.6,0),H2,3,6,'#b98312'); s.path('M-90 -183L-98 -194',stroke='#b98312',sw=27,cap='butt'); s.circle(-106,-206,15,S1)
    for a in (-128,-100): s.line(-106,-206,-106+30*cos(rad(a)),-206+30*sin(rad(a)),S1,9)
    s.line(-114,-202,-122,-192,S2,8)
    # head, upside down
    with s.at(-52,-72,1,196):
        s.rect(-9,20,22,24,S2,r=8); s.circle(-30,4,8,S2); F='M-30 -20C-32 14 -20 36 2 36C24 34 32 12 28 -20Z'; s.path(F,S1); inside(F,('M-34 -30C-30 10 -26 30 6 40H-40Z',S2,.7))
        for x in (-6,18): s.ellipse(x,2,4,5.6,NIGHT); s.circle(x-1.4,-.4,1.5,'#ffffff')
        s.path('M-13 -10q7 -5 13 -1M13 -11q6 -4 12 1',stroke='#3a1a1a',sw=4.5); s.path('M-7 17Q8 34 22 15Q8 19 -7 17Z','#ffffff',stroke='#6b1f2c',sw=3.5); s.ellipse(-16,14,6,4,'#e0603a',opacity=.6); inside(F,('M19 13a6 4 0 1 0 12 0a6 4 0 1 0 -12 0Z','#e0603a',.6))
        s.path('M-33 -12C-38 -46 34 -48 31 -12Q0 -22 -33 -12Z','#24b6d9'); s.path('M8 -39C28 -34 33 -26 31 -12Q20 -16 10 -17Z','#1a86a8'); s.path('M-31 -16Q-62 -14 -66 -4Q-46 0 -30 -8Z','#1a86a8'); s.circle(0,-40,5,'#ffffff')
    # body, hood and the arm that carries everything
    solid(tube([(8,-92,30),(16,-52,25),(4,-16,19)],0,.2),S1,5,0,S2)
    s.path('M-20 -2C-14 -16 2 -20 14 -14L24 -4Q26 4 16 4H-14Q-24 4 -20 -2Z',S1); s.path('M-8 -4v6M2 -5v7M12 -4v6',stroke=S2,sw=3)
    BD=tube([(-10,-112,66),(26,-150,70),(74,-206,58)],.55,.3); solid(BD,H1,9,8,H2,H3,5)
    solid(tube([(-2,-112,42),(14,-82,36),(16,-62,33)],.4,0),H1,7,2,H2); s.path('M0 -64L34 -60',stroke=H2,sw=11)
    solid(smooth([(-40,-128),(-24,-146),(4,-146),(20,-124),(6,-104),(-22,-100)]),H1,6,6,H2,H3,4); s.path('M-22 -112Q-8 -122 6 -112',stroke=H2,sw=6)
    s.path('M50 -230L100 -186',stroke='#ffffff',sw=9)
    # near leg, bent
    solid(tube([(66,-208,58),(18,-262,52),(-34,-234,36)],.5,.1),P1,6,9,P2,P3,4); s.path('M60 -226Q22 -272 -30 -246',stroke='#ffffff',sw=6); shoe(-62,-218,62,True)

def ballerina():
    """a pirouette, about 400 tall; origin = the toe she stands on"""
    S1,S2='#e8ad7c','#c4825a'; T1,T2='#ff8fb8','#e0609a'; HR='#2a1230'
    # raised leg behind the tutu, then the standing leg
    solid(tube([(8,-176,40),(74,-140,30),(22,-84,17)],.4,.6),T1,4,6,T2); s.path('M34 -96L4 -74Q-2 -66 8 -66Q24 -70 38 -84Z','#ff5f9c')
    solid(tube([(0,-180,40),(-1,-104,28),(0,-40,16),(0,-8,10)],.3,.5),T1,6,0,T2); s.path('M-9 -36H9L7 -4Q0 8 -7 -4Z','#ff5f9c'); s.path('M2 -36H9L7 -4Q4 4 0 3Z','#d63a7c'); s.path('M-10 -40L10 -54M10 -40L-10 -54',stroke='#ff5f9c',sw=5)
    # arms in a ring over her head (far side)
    for m in (-1,1): solid(tube([(m*20,-252,18),(m*62,-300,15),(m*50,-352,12),(m*18,-374,10)],.5,0),S1,4 if m>0 else 2,2,S2); s.path(f'M{m*20} -374Q{m*8} -386 {m*3} -382',stroke=S1,sw=8)
    # tutu
    for rx,ry,y,q,q2 in ((112,30,-176,'#ffb3d1','#f58db6'),(104,26,-184,'#ffd3e6','#ffb9d4'),(92,21,-191,'#ffffff','#ffe3ef')):
        d=smooth([(rx*(1 if k%2 else .93)*cos(2*math.pi*k/36),y+ry*(1 if k%2 else .93)*sin(2*math.pi*k/36)) for k in range(36)]); s.path(d,q); inside(d,('M6 -196H130V-130H0Z',q2))
    for k in range(9): a=rad(20+k*17.5); s.line(26*cos(a),-196+5*sin(a),84*cos(a),-191+18*sin(a),'#ffc4dc',3.5)
    # bodice, neck, head
    BOD='M-24 -262Q-12 -250 0 -256Q12 -250 24 -262L18 -196Q0 -186 -18 -196Z'; s.path('M-26 -262Q0 -274 26 -262L22 -240H-22Z',S1); solid(BOD,'#ff4f8f',7,0,'#c92f6c','#ff9cc0',3); s.path('M-18 -200Q0 -190 18 -200',stroke='#ffe14d',sw=6)
    s.path('M-9 -286H9V-262Q0 -254 -9 -262Z',S2)
    with s.at(0,-310,1,-4):
        s.circle(0,-40,17,HR); s.path('M-9 -46q7 -8 15 -5',stroke='#6b4a78',sw=4); s.path('M-15 -30Q0 -24 15 -30',stroke='#ffe14d',sw=6)
        s.ellipse(0,-6,27,29,HR); F='M-23 -8C-24 16 -14 30 0 31C14 30 24 16 23 -8C16 -20 6 -26 0 -26C-6 -26 -16 -20 -23 -8Z'; s.path(F,S1); inside(F,('M12 -30C20 0 12 24 -8 34H30V-30Z',S2,.6))
        s.path('M-16 0q6 6 12 0M4 0q6 6 12 0',stroke=NIGHT,sw=4); s.path('M-17 -10q6 -4 12 -1M5 -11q6 -3 12 1',stroke=HR,sw=3.2); s.path('M-7 14q7 8 14 0',stroke='#a02048',sw=4.5); s.ellipse(-15,9,5,3.6,'#ff6f7d',opacity=.65); s.ellipse(15,9,5,3.6,'#ff6f7d',opacity=.65)

# ================================================================== a high camera over the floor: X = sideways, D = depth behind the front edge
VX,VY,HH,FF=800,-700,1700,2361; BACK=215
def P(X,D): z=1+D/FF; return (VX+X/z,VY+HH/z)
def inv(x,y): z=HH/(y-VY); return ((x-VX)*z,(z-1)*FF)
def flat(X,D,r,n=72,a0=0,a1=360): return [P(X+r*cos(rad(a0+(a1-a0)*k/n)),D+r*sin(rad(a0+(a1-a0)*k/n))) for k in range(n if a1-a0>=360 else n+1)]
def pd(pts): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+'Z'
def glow(col,o,mid=.5):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def fade(col,o0,o1,x1=0,y1=0,x2=0,y2=1,units=''):
    i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{units}><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
USER=' gradientUnits="userSpaceOnUse"'

RING=(0,inv(800,730)[1]); RR=178
SPOTS=[('new dance 1',(205,850),197,129,'#ffd3e4','#ff5f9c',(60,26)),('new dance 2',(1395,850),197,129,'#c9ffe3','#16b87f',(1548,30)),('new dance 3',(1200,520),150,82,'#e7daff','#8f4bea',(1330,20))]

# ================================================================== the wall: tall windows on the night, gold pillars, one open door
s.rect(-2,-2,1604,BACK+4,s.grad('#5a1546','#8e1f52','#b52a55'))
XS=[130,415,700,985,1270,1555]
def bay(x,door=False):
    w=94; top=-40; arch=lambda g,b: f'M{x-w-g} {b}V40A{w+g} {w+g} 0 0 1 {x+w+g} 40V{b}Z'
    if door:
        s.path(arch(13,BACK),'#ffb743'); s.path(arch(0,BACK),s.grad('#ffd36a','#fff1b8','#fffbe6'))
        for m in (-1,1): s.poly([(x+m*w,20),(x+m*(w-36),34),(x+m*(w-36),BACK+13),(x+m*w,BACK)],'#c8562c' if m<0 else '#9a3a2c'); s.circle(x+m*(w-30),128,5,'#ffe14d'); s.poly([(x+m*(w-7),52),(x+m*(w-29),60),(x+m*(w-29),112),(x+m*(w-7),108)],'#e8803f' if m<0 else '#c05a34'); s.poly([(x+m*(w-7),134),(x+m*(w-29),140),(x+m*(w-29),200),(x+m*(w-7),190)],'#e8803f' if m<0 else '#c05a34')
        return
    s.path(arch(13,166),'#ffb743'); s.path(arch(0,156),s.grad('#170a48','#3b1f8f','#8a45c8'))
    for k in range(9): s.circle(x+R.uniform(-80,80),R.uniform(4,120),R.uniform(1.6,3.4),'#fff6d8')
    if x<300: s.moon(x+4,46,30)
    for v in (-31,31): s.rect(x+v-3,0,6,156,'#ffb743')
    s.rect(x-w,84,2*w,6,'#ffb743'); s.rect(x-w-22,156,2*w+44,14,'#ffd98a',r=4); s.rect(x-w-22,164,2*w+44,7,'#c97a2c',r=3)
    for m in (-1,1):                                  # curtains tied back
        s.path(f'M{x+m*(w+20)} -6H{x+m*20}C{x+m*36} 50 {x+m*70} 84 {x+m*(w-4)} 98C{x+m*(w-14)} 122 {x+m*(w-20)} 140 {x+m*(w-24)} 166H{x+m*(w+20)}Z','#e23a5e' if m<0 else '#b8234f'); s.path(f'M{x+m*(w+2)} -6C{x+m*(w-4)} 40 {x+m*(w-4)} 70 {x+m*(w+2)} 96M{x+m*62} -6C{x+m*66} 30 {x+m*80} 66 {x+m*(w-2)} 90',stroke='#ff6f7f' if m<0 else '#d63a5e',sw=5); s.rect(x+m*(w+3)-17,90,34,14,'#ffe14d',r=6)
for x in XS: bay(x,x==985)
for x in [XS[0]-142]+[a+142 for a in XS]:            # pillars
    s.rect(x-21,-2,42,BACK+2,'#ffc56e'); s.rect(x+5,-2,16,BACK+2,'#d98240'); s.rect(x-13,-2,6,BACK,'#ffe6ae'); s.rect(x-28,186,56,30,'#ffd98a',r=4); s.rect(x+6,186,22,30,'#d98240',r=4)
s.rect(-2,BACK-5,1604,9,'#4a1040')

# ================================================================== the floor: herringbone oak under a warm shine
s.rect(-2,BACK,1604,790,s.grad('#8c2350','#c93f45','#f06c2f','#ff9641'))
for x in XS:                                          # the windows and the door, mirrored in the varnish
    if x!=985: s.path(f'M{x-90} {BACK+4}V300A90 74 0 0 0 {x+90} 300V{BACK+4}Z',fade('#a45be8',.6,.05)); s.rect(x-34,BACK+4,6,150,fade('#ffb743',.5,0)); s.rect(x+28,BACK+4,6,150,fade('#ffb743',.5,0))
A=['','']; W=190; ST=92
for i in range(-9,9):
    for j in range(-3,24):
        x0,x1=i*W,(i+1)*W; d0=j*ST; up=W*.62 if i%2 else 0; dn=0 if i%2 else W*.62; q=[(a,min(2026,max(-60,b))) for a,b in ((x0,d0+up),(x1,d0+dn),(x1,d0+dn+ST-7),(x0,d0+up+ST-7))]
        t=(j+i*2)%3
        if t<2 and not (q[0][1]==q[3][1] and q[1][1]==q[2][1]): A[t]+=pd([P(*p) for p in q])
s.path(A[0],'#ffc06a',opacity=.14); s.path(A[1],'#6b1c44',opacity=.14)
s.ellipse(800,720,780,420,glow('#ffd27a',.66))
s.poly([(891,BACK+3),(1079,BACK+3),(1190,420),(740,420)],fade('#fff0b0',.9,0))

# ================================================================== the long trail
def dense(pts,n=26):
    out=[]
    for i in range(len(pts)-1):
        a,b,e,h=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
        for k in range(n):
            t=k/n; out.append(tuple(.5*((2*b[m])+(e[m]-a[m])*t+(2*a[m]-5*b[m]+4*e[m]-h[m])*t*t+(3*b[m]-a[m]-3*e[m]+h[m])*t**3) for m in (0,1)))
    return out+[pts[-1]]
def walk(pts,step,first=0,last=0):
    """points at equal steps along a floor path, with the walking direction"""
    L=[0]
    for a,b in zip(pts,pts[1:]): L.append(L[-1]+math.dist(a,b))
    T=L[-1]-last; n=round((T-first)/step); out=[]
    for k in range(n+1):
        t=first+(T-first)*k/n; i=max(1,next((q for q,v in enumerate(L) if v>=t),len(L)-1)); u=(t-L[i-1])/((L[i]-L[i-1]) or 1); a,b=pts[i-1],pts[i]; e,h=pts[max(0,i-4)],pts[min(len(pts)-1,i+3)]
        out.append((a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,math.atan2(h[1]-e[1],h[0]-e[0])))
    return out
SOLE=[(54,1),(50,14),(37,21),(18,20),(3,14),(-8,10),(-11,-2),(-8,-11),(5,-14),(22,-17),(38,-15),(49,-9)]; HEEL=[(-18,10),(-19,-11),(-32,-14),(-45,-10),(-50,0),(-45,11),(-32,14)]
def foot(X,D,a,side,k=1):
    """one shoe print on the floor, as a path"""
    return ''.join(smooth([P(X+k*(u*cos(a)-v*side*sin(a)),D+k*(u*sin(a)+v*side*cos(a))) for u,v in sh]) for sh in (SOLE,HEEL))
def prints(w,gap=30,k=1):
    return ''.join(foot(x-(g:=gap*(1 if i%2 else -1))*sin(a),y+g*cos(a),a,-1 if i%2 else 1,k) for i,(x,y,a) in enumerate(w))
SCR=[(1010,176),(985,214),(948,248),(800,284),(560,286),(320,290),(140,318),(78,374),(170,432),(360,440),(530,450),(618,492),(600,552),(520,596),(490,648),(566,700),(690,722),(800,730)]
TR=dense([inv(*p) for p in SCR])
def band(half,dy=0):
    l,r=[],[]
    for i in range(0,len(TR),3):
        (a,b),(e,h)=TR[max(0,i-2)],TR[min(len(TR)-1,i+2)]; dx,dy_=e-a,h-b; n=math.hypot(dx,dy_); x,y=TR[i]; l.append(P(x-dy_/n*half,y+dx/n*half)); r.append(P(x+dy_/n*half,y-dx/n*half))
    return smooth([(x,y+dy) for x,y in l+r[::-1]],k=.12)

# a hall full of other dances: dim figures along the wall
def dim(col,k=.42): return mix(col,'#4a1450',k)
def pair(c1,c2,s1,s2,h1,h2):
    a,b,p,q=dim(c1),dim(c2),dim(s1,.3),dim(s2,.3); s.path(tube([(-12,-60,18),(-20,-30,13),(-24,-4,10)],.3,.2),darken(a,.2)); s.path(tube([(-10,-98,30),(-12,-76,28),(-13,-54,22)],.5,.3),a)
    s.path(tube([(-14,-104,11),(18,-116,9),(44,-122,7)],.5,0),darken(a,.12)); s.circle(-9,-124,12.5,p); s.path('M-22 -122C-26 -142 6 -144 4 -124Q-6 -132 -22 -122Z',dim(h1,.2))
    s.path(smooth([(14,-62),(-4,-26),(-14,-4),(12,2),(40,-1),(62,-12),(44,-34),(30,-62)]),b); s.path(smooth([(24,-62),(34,-26),(44,0),(62,-12),(44,-34),(30,-62)]),darken(b,.22)); s.path(tube([(21,-92,20),(22,-76,18),(22,-60,17)],.5,.2),b)
    s.path(tube([(24,-98,8),(36,-104,7),(46,-122,6)],.5,.8),q); s.path(tube([(17,-96,8),(0,-96,7),(-14,-101,6)],.5,.8),q); s.circle(20,-116,11.5,q); s.path('M12 -122C14 -136 36 -132 33 -112C31 -104 26 -108 26 -114Q22 -122 12 -122Z',dim(h2,.2)); s.circle(33,-108,6,dim(h2,.2))
def solo(c1,c2,sk,hr,hat=False):
    a,b,p,h=dim(c1),dim(c2),dim(sk,.3),dim(hr,.2); s.path(tube([(4,-60,17),(24,-40,13),(12,-18,9)],.3,.8),darken(b,.22)); s.path(tube([(-4,-60,18),(-6,-32,13),(-4,-4,9)],.3,.2),b)
    for m,(e,f) in ((-1,((-30,-112),(-24,-142))),(1,((32,-104),(46,-130)))): s.path(tube([(m*10,-98,11),(*e,9),(*f,7)],.5,0),a if m<0 else darken(a,.15)); s.circle(f[0],f[1]-4,6,p)
    s.path(tube([(0,-96,29),(0,-78,25),(0,-58,23)],.5,.3),a); s.circle(1,-120,12.5,p); s.path('M-12 -118C-16 -138 18 -140 14 -118Q2 -128 -12 -118Z',h)
    if hat: s.path('M-20 -127H22V-122H-20ZM-11 -147H13V-126H-11Z',dim('#2a1230',.2))
for f,x,y,k,m in ((lambda:pair('#3a66f2','#ffb02e','#f1c19b','#8d5a3b','#5a2a1a','#2a1230'),250,254,.98,1),(lambda:solo('#ff5f7a','#24b6d9','#8d5a3b','#2a1230',True),452,250,.98,1),(lambda:pair('#18a08a','#ff5f9c','#c68642','#f1c19b','#2a1230','#b5442c'),622,252,.98,-1),(lambda:solo('#ffcf4a','#7a53e0','#f1c19b','#7a3417'),58,262,1.02,-1)):
    s.ellipse(x+6*m,y+1,34*k,7*k,NIGHT,opacity=.25); s.raw(f'<g transform="translate({x} {y}) scale({m*k} {k})">'); f(); s.raw('</g>')

# mirror ball light: soft rays and colored dots on wall and floor
BX,BY,BR=800,66,86
near=lambda X,D: min(math.dist((X,D),p) for p in TR[::4])
dots=[]; WALLDOTS=[(34,190),(196,192),(272,40),(300,190),(420,186),(556,60),(560,186),(604,30),(660,188),(836,176),(862,120),(1124,60),(1128,150),(1236,188),(1410,120),(1416,40),(1540,190)]
for k,(r,n) in enumerate(((330,9),(640,15),(980,21),(1330,27),(1700,33))):
    for j in range(n):
        a=rad(360*(j+.5*(k%2))/n+7*k); X,D=r*cos(a),1080+r*1.05*sin(a)
        if not 20<D<1960: continue
        x,y=P(X,D)
        if -30<x<1630 and near(X,D)>128 and math.dist((X,D),RING)>260 and all(((x-q[0])/(rx*1.28))**2+((y-q[1])/(ry*1.35))**2>1 for _,q,rx,ry,*_ in SPOTS): dots.append((x,y,X,D,k+j))
for i,(x,y,X,D,q) in enumerate(dots):
    if i%3==0: s.poly([(BX-5,BY),(BX+5,BY),(x+22,y),(x-22,y)],fade('#fff3c4',.34,.02,BX,BY,f1(x),f1(y),USER))
for x,y,X,D,q in dots:
    col=['#fff3b8','#c9f6ff','#ffd3e6','#e6d8ff'][q%4]; e=f'{f1(x)} {f1(y)}'; r=20*(y-VY)/HH; s.ellipse(x,y,r*1.55,r*.95,col,opacity=.22); s.ellipse(x,y,r*.95,r*.56,col,opacity=.9)
for x,y in WALLDOTS: s.circle(x,y,9,'#fff3b8',opacity=.2); s.circle(x,y,5.5,'#fff3b8',opacity=.9)

s.ellipse(800,734,250,150,glow('#fff3b0',.95,.6))
s.raw(f'<g clip-path="{s.clip(f"<rect x='-2' y='{BACK+4}' width='1604' height='800'/>")}">')
s.path(band(84,5),'#7a2140',opacity=.5); s.path(band(82),'#ffc23e'); s.path(band(71),'#431248')
s.path(prints(walk(TR,114,70,RR+66),29,1.08),'#66e8ff'); s.raw('</g>')

# ================================================================== three pools of light
def lower(x,y,rx,ry): return [(x-rx*cos(rad(a)),y+ry*sin(rad(a))) for a in range(0,181,12)]
for name,(x,y),rx,ry,col,edge,(lx,ly) in SPOTS:
    s.ellipse(x,y,rx*1.17,ry*1.19,mix(col,'#ff9a5a' if y>600 else '#d0607a',.5),opacity=.8); s.ellipse(x,y,rx,ry,col); s.ellipse(x-6,y-4,rx*.74,ry*.72,'#ffffff',opacity=.5)

# ================================================================== the gold ring, and three short trails that start there
def ringpath(r0,r1,dy=0): a=[(x,y+dy) for x,y in flat(*RING,r0)]; b=[(x,y+dy) for x,y in flat(*RING,r1)]; return pd(a)+pd(b[::-1])
s.path(pd([(x,y+12) for x,y in flat(*RING,RR+34)]),'#6b1c44',opacity=.5)
s.path(pd(flat(*RING,RR)),s.rgrad('#ffffff','#fff8d6','#ffe08a'))
for k in range(16):                                   # a star inlaid in the wood: the best spot in the hall
    a=k*22.5; r=RR*.84 if k%2==0 else RR*.5; tip=(RING[0]+r*cos(rad(a)),RING[1]+r*sin(rad(a))); l,e=[(RING[0]+RR*.26*cos(rad(a+m)),RING[1]+RR*.26*sin(rad(a+m))) for m in (-11,11)]
    s.poly([P(*RING),P(*l),P(*tip)],'#ffd76a'); s.poly([P(*RING),P(*e),P(*tip)],'#f3a53c')
s.path(ringpath(RR+34,RR-10,9),'#a8520f'); s.path(ringpath(RR+34,RR-10),s.grad('#fff0a0','#ffc926','#f09a18')); s.path(ringpath(RR-4,RR-10),'#d98516')
s.path(pd(flat(*RING,RR+27,40,96,262)+flat(*RING,RR+15,40,96,262)[::-1]),'#fffbe0'); s.path(pd(flat(*RING,RR+27,8,300,322)+flat(*RING,RR+15,8,300,322)[::-1]),'#ffe98a')
for name,(x,y),rx,ry,col,edge,_ in SPOTS:
    X,D=inv(x,y); a=math.atan2(D-RING[1],X-RING[0]); L=math.dist((X,D),RING); f0=RR+86; f1_=L-rx*HH/(y-VY)-(24 if y<600 else 2); w=[(RING[0]+t*cos(a),RING[1]+t*sin(a),a) for t in (f0,(f0+f1_)/2,f1_)]
    d=prints(w,34,1.2); s.raw('<g transform="translate(3 7)">'); s.path(d,'#7a1f3c',stroke='#7a1f3c',sw=9); s.raw('</g>'); s.path(d,edge,stroke=edge,sw=10); s.path(d,'#ffffff')

# ================================================================== light from three lamps
for name,(x,y),rx,ry,col,edge,(lx,ly) in SPOTS:
    s.poly([(lx-16,ly),(lx+16,ly)]+lower(x,y,rx,ry)[::-1],fade(col,.52,.1,lx,ly,x,y,USER))
def lamp(x,y,ang,col):
    with s.at(x,y,1,ang):                             # the light leaves downward
        s.path('M-26 -58H26L32 -8H-32Z','#3a1450'); s.path('M6 -58H26L32 -8H14Z','#230a34'); s.path('M-36 -8H36L44 14H-44Z','#5f2a78'); s.path('M10 -8H36L44 14H16Z','#3a1450'); s.ellipse(0,14,38,9,col); s.ellipse(0,14,24,5,'#ffffff'); s.path('M-18 -50L-22 -16',stroke='#8a54a6',sw=5)
for name,(x,y),rx,ry,col,edge,(lx,ly) in SPOTS: lamp(lx,ly-10,-math.degrees(math.atan2(x-lx,y-ly)),col)

# ================================================================== the mirror ball
s.line(BX,-4,BX,BY-BR,'#ffd98a',5)
s.circle(BX,BY,BR*1.9,glow('#ffffff',.55,.35)); s.circle(BX,BY,BR,'#5a2f9a')
N=11; cell={}
for i in range(N):
    t0,t1=math.pi*i/N,math.pi*(i+1)/N; m=max(4,round(24*sin((t0+t1)/2)))
    for j in range(m//2+1):
        p0,p1=-math.pi/2+2*math.pi*j/m,-math.pi/2+2*math.pi*(j+1)/m
        if p0>=math.pi/2-.01: continue
        p1=min(p1,math.pi/2); g=.035
        q=[(BX+BR*sin(t)*sin(p),BY-BR*cos(t)) for t,p in ((t0+g,p0+g),(t0+g,p1-g),(t1-g,p1-g),(t1-g,p0+g))]
        cx,cy=sum(a for a,_ in q)/4-BX,sum(b for _,b in q)/4-BY; v=1-math.hypot(cx+BR*.42,cy+BR*.42)/(BR*1.5)+R.uniform(-.16,.16)
        col='#ffffff' if v>.72 else '#cfeaff' if v>.55 else '#8fd6f5' if v>.42 else '#a98cf0' if v>.28 else '#7a55cf' if v>.14 else '#56359f'
        if R.random()<.09: col=R.choice(['#ffe14d','#ff8fc0','#7fffd0','#ffb36b'])
        cell[col]=cell.get(col,'')+pd(q)
for q,d in cell.items(): s.path(d,q)
def spark(x,y,r,col='#ffffff'): s.path(f'M{x} {y-r}Q{x} {y} {x+r} {y}Q{x} {y} {x} {y+r}Q{x} {y} {x-r} {y}Q{x} {y} {x} {y-r}Z',col)
spark(BX-40,BY-26,30); spark(BX+34,BY+22,18); spark(BX+58,BY-40,14,'#ffe9a0')

# ================================================================== a gramophone plays
def gramophone():
    s.ellipse(16,78,132,26,NIGHT,opacity=.25)
    solid('M-104 0C-104 34 -112 58 -120 72Q-100 88 -80 74Q-58 92 -36 78Q-14 96 10 80Q34 94 56 78Q80 90 98 72Q110 82 120 68C112 50 104 30 104 0Z','#5b3fd6',16,0,'#3d27a6','#8f7bff',4); s.ellipse(0,0,105,28,'#7a5ff0'); s.path('M-104 2Q0 60 104 2',stroke='#ffe14d',sw=6)
    s.poly([(-70,-50),(52,-50),(52,6),(-70,6)],'#c8662e'); s.poly([(52,-50),(84,-66),(84,-12),(52,6)],'#8a3d22'); s.poly([(-70,-50),(-38,-66),(84,-66),(52,-50)],'#f0a052'); s.rect(-58,-38,98,32,'#e8863c',r=5); s.circle(-9,-22,9,'#ffe14d'); s.path('M84 -36H100V-14',stroke='#ffe14d',sw=7); s.circle(100,-10,8,'#ff5f9c')
    s.ellipse(8,-59,50,9.5,'#24102e'); s.ellipse(8,-59.500,30,5.6,'none'); s.ellipse(8,-60,16,3.4,'#ff5f9c')
    solid('M66 -62C96 -84 96 -134 62 -156L18 -186L-14 -130C24 -128 44 -110 46 -62Z','#ffc23e',9,3,'#c97a1c','#fff0a8',4)
    n=11; B=[]
    for k in range(n*2): a=2*math.pi*k/(n*2); r=1.06 if k%2 else .93; B.append((-26+92*r*cos(a),-178+84*r*sin(a)))
    d=smooth(B); s.raw('<g transform="rotate(-24 -26 -178)">'); s.path(d,'#c97a1c'); s.raw('<g transform="translate(-4 -3)">'); s.path(d,'#ffd23f'); s.raw('</g>'); 
    for k in range(n): a0,a1=2*math.pi*(k-.5)/n,2*math.pi*(k+.5)/n; s.path(f'M-22 -172L{f1(-28+82*cos(a0))} {f1(-180+74*sin(a0))}Q{f1(-28+98*cos((a0+a1)/2))} {f1(-180+89*sin((a0+a1)/2))} {f1(-28+82*cos(a1))} {f1(-180+74*sin(a1))}Z','#ff5f9c' if k%2 else '#ff86b4')
    s.ellipse(-22,-172,42,37,'#c92f6c'); s.ellipse(-18,-168,25,22,'#6b1c44'); s.raw('</g>')
stand=lambda f,x,y,k,sh=90:(s.ellipse(x+14,y+3,sh*k,sh*.3*k,NIGHT,opacity=.2),s.raw(f'<g transform="translate({x} {y}) scale({k})">'),f(),s.raw('</g>'))
s.raw('<g transform="translate(1474 452) scale(1.0)">'); gramophone(); s.raw('</g>')
def note(x,y,k,col,rot=0,two=False):
    with s.at(x,y,k,rot):
        if two: s.path('M-14 14V-26L20 -34V6',stroke=col,sw=7); s.path('M-14 -20L20 -28',stroke=col,sw=11,cap='butt'); s.ellipse(-22,15,12,9,col); s.ellipse(12,7,12,9,col)
        else: s.path('M8 16V-28Q26 -22 26 -4',stroke=col,sw=7); s.ellipse(-1,17,12,9,col)
note(1322,330,1,'#ffe14d',-10,True); note(1300,236,.85,'#7fe9ff',12); note(1352,214,.7,'#ffd3e6',-8)

# ================================================================== dancers and Chip
stand(ballerina,1200,524,.80,60)
CH=280; K=CH/200; CX,CY=800,490
s.ellipse(814,734,92,30,'#7a2a10',opacity=.35)
COL=c.a; ARM=darken(COL,.12); LEAN=-5; to=lambda u,v:(CX+K*(u*cos(rad(LEAN))-v*sin(rad(LEAN))),CY+K*(u*sin(rad(LEAN))+v*cos(rad(LEAN))))
def shoe(x,y,rot,flip=False,k=K):
    with s.at(x,y,k,rot,flip): s.path('M-20 0a24 22 0 0 1 48 0Z',c.d); s.path('M14 -20a24 22 0 0 1 14 20H4Q14 -8 14 -20Z',darken(c.d,.2)); s.rect(-22,-3,52,8,darken(c.d,.35),r=4); s.path('M-8 -13q6 -7 14 -6',stroke=lighten(c.d,.45),sw=4)
def warmer(p,q,w):
    """a striped leg warmer between two points of a leg"""
    n=5
    for i in range(n): a=[p[m]+(q[m]-p[m])*i/n for m in (0,1)]; b=[p[m]+(q[m]-p[m])*(i+1)/n for m in (0,1)]; s.path(f'M{f1(a[0])} {f1(a[1])}L{f1(b[0])} {f1(b[1])}',stroke=['#ff5f9c','#ffe14d'][i%2],sw=w,cap='butt')
# the leg she stands on, and the lifted one, foot against the knee
hip=to(-24,88); s.path(f'M{f1(hip[0])} {f1(hip[1])}Q{f1(hip[0]+2)} 690 786 716',stroke=ARM,sw=f1(19*K)); warmer((hip[0]+4,664),(784,702),38); shoe(782,730,0)
hp=to(40,86); kn=(950,672); an=(842,694); s.path(f'M{f1(hp[0])} {f1(hp[1])}C{f1(hp[0]+60)} {f1(hp[1]+18)} {kn[0]+26} {kn[1]-14} {kn[0]-22} {kn[1]+8}L{an[0]} {an[1]}',stroke=ARM,sw=f1(19*K)); warmer((900,687),(858,696),38); shoe(826,697,82,False)
for (a,b,q) in (((-94,14),(-150,30),(-196,-34)),((94,14),(150,44),(196,2))):      # arms out wide, like a tightrope walker
    p0,p1,p2=to(*a),to(*b),to(*q); s.arm(*p0,*p1,*p2,CH,color=COL); s.glove(*p2,CH)
n0=len(s.out); s.chip(CX,CY,CH,mood='joy',color=COL,arms=False,shadow=False,rotate=LEAN,look=(-1,-11)); del s.out[n0+1:n0+7]
with s.at(CX,CY,K,LEAN):
    cp=s.clip('<rect x="-100" y="-100" width="200" height="200" rx="42"/>'); s.raw(f'<g clip-path="{cp}">'); s.path('M-104 -96Q0 -112 104 -96V-70Q0 -86 -104 -70Z','#ff5f9c'); s.path('M-104 -88Q0 -104 104 -88V-79Q0 -95 -104 -79Z','#ffe14d'); s.path('M66 -106Q86 -101 104 -96V-70Q80 -77 58 -80Z','#421030',opacity=.2); s.raw('</g>')
stand(waltz,186,858,.96,130)
stand(breaker,1366,882,.93,80)
for x,y,r in ((640,664,20),(972,792,24),(934,836,13),(618,772,12)): spark(x,y,r,'#fffbe0')
# words
s.tag(322,366,'long practice',fill='#66e8ff',size=40,color=INK)
s.tag(800,884,'start here',fill='#ffe14d',size=46,color=INK)
s.tag(205,948,'new dance 1',fill='#fff4ea',size=36,color=INK); s.tag(1395,948,'new dance 2',fill='#fff4ea',size=36,color=INK); s.tag(1256,600,'new dance 3',fill='#fff4ea',size=34,color=INK)
s.save('/home/user/sky-book/art/stanford-finn-1.svg')
