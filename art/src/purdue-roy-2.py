import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A rocky shore on a bright morning, cut open at the front. Five waves in a row carry the same photo of a fox. The first one pours into the top
# pool. Water that tops a pool's stone rim spills into the next pool; water that leaks through the drain sinks into the sand and is gone.
# Chip floats in the third pool and tunes both knobs: one more stone on the rim, and a plug on a chain for the leak.
s=Scene('purdue-roy-2','copper',title='Five waves, four tide pools and one fox',
 desc='A sunny rocky shore, cut open at the front. Five waves in a row carry the same photo of a fox toward four tide pools set like steps. Water that tops the stones on a pool rim spills into the next pool. A small leak in each floor drains water into the sand. Chip floats in the third pool on a swim ring, adds a stone to its rim and holds the chain of its drain plug. At the end a crab says: It is a fox!')
c=s.c; cos,sin,rad=math.cos,math.sin,math.radians

# ================================================================ helpers
def bez(p,first='M'):
    q=[p[0]]+list(p)+[p[-1]]; d=f'{first}{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(1,len(q)-2):
        a,b,e,g=q[i-1:i+3]; d+=f'C{f1(b[0]+(e[0]-a[0])/6)} {f1(b[1]+(e[1]-a[1])/6)} {f1(e[0]-(g[0]-b[0])/6)} {f1(e[1]-(g[1]-b[1])/6)} {f1(e[0])} {f1(e[1])}'
    return d
def lin(p,first='M'): return first+'L'.join(f'{f1(x)} {f1(y)}' for x,y in p)
def agrad(stops,kind='radial',geo='cx=".5" cy=".5" r=".5"'):
    i=s._id('a'); s.defs.append(f'<{kind}Gradient id="{i}" {geo}>'+''.join(f'<stop offset="{f1(o*100)}%" stop-color="{k}" stop-opacity="{q}"/>' for o,k,q in stops)+f'</{kind}Gradient>'); return f'url(#{i})'
def symbol(name,draw):
    keep=s.out; s.out=[]; draw(); g=''.join(s.out); s.out=keep; s.defs.append(f'<g id="purdueroy2{name}">{g}</g>')
def use(name,x,y,k=1,rot=0,flip=False,opacity=None): s.raw(f'<use href="#purdueroy2{name}" transform="translate({f1(x)} {f1(y)}) rotate({f1(rot)}) scale({"-" if flip else ""}{k:.3f} {k:.3f})"'+(f' opacity="{opacity}"' if opacity else '')+'/>')
FOAM,FOAM2='#fffaf0','#c9efe6'; HZ=288

# ================================================================ sky, sun, headland
s.rect(-2,-2,1604,320,s.grad('#137487','#2c98a5','#5cbab5','#9ed6bf','#d5e0b8','#ffdf9f','#ffcd82','#ffb765'))
SX,SY=1226,222; sky=s.clip(f'<rect x="-2" y="-2" width="1604" height="{HZ+4}"/>'); s.raw(f'<g clip-path="{sky}">'); s.rays(SX,SY,'#fff3d0',n=22,opacity=.20)
for r,o in ((150,.22),(104,.34)): s.circle(SX,SY,r,'#fff0b8',opacity=o)
s.circle(SX,SY,64,'#fff3b0'); s.raw('</g>')
for x,y,w,q in ((1052,108,150,'#fff0d2'),(1430,96,230,'#ffe9c4'),(440,58,170,'#eaf6e6')): s.cloud(x,y,w,color=q,shade=False); s.rect(x-w*.42,y+10,w*.6,8,q,r=4,opacity=.8)
s.path('M1262 292L1280 214Q1286 186 1322 182L1420 170Q1470 150 1530 146L1612 140V340H1262Z','#d9793f'); s.path('M1262 292L1280 214Q1286 186 1322 182L1360 178L1372 230L1352 300H1262Z','#f2a05c'); s.path('M1440 164L1456 232L1440 330H1612V140L1530 146Z','#b4552f')
s.path('M1300 300V262Q1304 226 1330 226Q1356 226 1360 262V300Z','#ffcf8f'); s.path('M1300 300V262Q1304 226 1330 226L1322 246Q1314 254 1314 270V300Z','#a34c2b')
s.path('M1276 222Q1286 178 1322 174L1420 162Q1470 140 1530 136L1612 130V156Q1560 154 1530 166T1440 180T1340 194T1276 222Z','#5fae6a'); s.path('M1276 222Q1286 178 1322 174L1420 162Q1470 140 1530 136L1612 130',stroke='#a6dc84',sw=6)
for x,h in ((1486,56),(1520,74),(1560,60),(1592,84)): s.tree(x,150-(x-1486)*.05,h,color='#2f8f74')
for x,y,k in ((880,176,1),(934,150,.7),(1172,66,.8)): s.path(f'M{x-22*k} {y-8*k}Q{x-10*k} {y-16*k} {x} {y}Q{x+10*k} {y-16*k} {x+22*k} {y-8*k}',stroke='#ffffff',sw=6*k)

with s.at(102,100,.95,-8):
    s.path('M-8 4C-34 -26 -58 -36 -92 -30C-70 -22 -56 -10 -44 6Z','#c9dbe6'); s.path('M-92 -30C-84 -34 -76 -35 -68 -34L-62 -24C-72 -26 -82 -28 -92 -30Z','#3b4a63')
    s.path('M-46 4C-40 -10 -12 -14 12 -10C22 -22 42 -20 44 -6C46 6 30 14 10 16C-14 18 -36 14 -62 16Z','#ffffff'); s.path('M-62 16C-36 14 -14 18 10 16C28 14 42 8 44 -4C36 6 18 8 0 8C-20 8 -40 8 -62 16Z','#d7e6ee')
    s.path('M4 -2C-2 -38 8 -62 40 -78C36 -56 40 -36 26 -4Z','#eaf3f7'); s.path('M40 -78C36 -72 32 -68 28 -58L35 -54C36 -62 38 -70 40 -78Z','#3b4a63'); s.circle(33,-9,3.4,NIGHT); s.path('M43 -8L60 -3L43 1Z','#ff9a2e')

# ================================================================ sea
s.rect(-2,HZ,1604,200,s.grad('#7fd6c8','#2fb3b1','#128c98'))
for y,w,o in ((294,170,.9),(304,130,.8),(316,150,.7),(330,104,.6)): s.rect(SX-w/2,y,w,6,'#fff3c0',r=3,opacity=o)
q=random.Random(3)
for k in range(46):
    y=HZ+8+140*(k/46)**1.4; w=q.uniform(26,60)*(1+(y-HZ)/90); x=q.uniform(380,1500); s.rect(x,y,w,3+(y-HZ)/45,'#c9f3ea',r=2,opacity=.7)
def foxphoto():
    s.rect(-54,-40,118,96,NIGHT,r=8,opacity=.22); s.rect(-60,-48,120,96,'#fffdf6',r=8); cp=s.clip('<rect x="-52" y="-40" width="104" height="80" rx="4"/>'); s.raw(f'<g clip-path="{cp}">')
    s.rect(-52,-40,104,80,'#8fdcf0'); s.path('M-52 16Q-20 -4 10 12T52 6V40H-52Z','#6cc06a'); s.path('M-40 44C-36 20 36 20 40 44Z','#f0762c'); s.prop('fox',0,2,72); s.raw('</g>')
symbol('fox',foxphoto)
# a breaker that rolls to the left; base on y=0, about 230 wide and 122 high
WB='M-104 0C-76 -3 -46 -14 -34 -40C-25 -64 -36 -84 -56 -81C-69 -78 -77 -67 -80 -50C-96 -80 -76 -114 -36 -120C8 -125 36 -98 54 -66C72 -34 98 -10 136 0Z'
def breaker():
    cp=s.clip(f'<path d="{WB}"/>'); s.path(WB,s.grad('#9beedd','#37bcb9','#0f8291')); s.raw(f'<g clip-path="{cp}">')
    s.path('M-120 6C-70 0 -40 -14 -30 -42C-22 -66 -34 -88 -58 -84L-52 -100C-18 -100 0 -70 -8 -38C-16 -10 -40 4 -60 10Z','#0c6f80',opacity=.55)      # the hollow
    for d,q in (('M-40 -112C0 -108 14 -72 20 -40Q26 -14 44 4','#c9f7ec'),('M-14 -118C22 -104 34 -70 46 -44Q60 -14 88 4','#1b98a2'),('M-50 -100C-18 -98 -2 -70 -4 -44Q-6 -12 4 4','#1b98a2'),('M14 -112C40 -92 50 -66 64 -44Q82 -16 112 0','#c9f7ec')): s.path(d,stroke=q,sw=4,opacity=.85)
    s.raw('</g>')
    # foam: bumps outside, fingers inside
    top=[(46,-84),(28,-104),(4,-118),(-24,-124),(-52,-120),(-74,-104),(-86,-82),(-86,-58)]
    d=f'M{top[0][0]} {top[0][1]}'
    for (a,b),(e,g) in zip(top,top[1:]): r=math.hypot(e-a,g-b)*.56; d+=f'A{f1(r)} {f1(r)} 0 0 0 {e} {g}'
    d+='Q-90 -40 -82 -30Q-74 -34 -74 -48Q-74 -60 -66 -58Q-60 -56 -62 -46Q-56 -44 -54 -58Q-52 -74 -42 -72Q-34 -68 -38 -58Q-30 -56 -28 -72Q-28 -86 -16 -84Q-8 -80 -12 -68Q-2 -68 0 -82Q2 -94 12 -90Q20 -84 14 -72Q26 -74 26 -86Q34 -80 46 -84Z'
    s.raw('<g transform="translate(3 6)">'); s.path(d,FOAM2); s.raw('</g>'); s.path(d,FOAM)
    for x,y,r in ((-100,-62,5),(-98,-40,7),(-108,-28,4),(-88,-18,5),(-62,-132,4),(-88,-112,4)): s.circle(x,y,r,FOAM)
    d=''
    for x,r in ((-112,9),(-97,11),(-79,8),(-66,10),(-48,8),(-20,7),(6,8),(22,6),(52,7),(66,9),(84,7),(100,9),(118,7)): d+=f'M{x} 4a{r} {r*.8:.1f} 0 0 1 {2*r} 0Z'
    s.path(d,FOAM)
symbol('wave',breaker)
def wave(x,base,k,n,pk,rot,R):
    use('fox',x+4*k,base-122*k-33*pk,pk,rot); use('wave',x,base,k)
    bx,by=x+38*k,base-35.5*k; s.circle(bx+R*.06,by+R*.12,R,NIGHT,opacity=.25); s.circle(bx,by,R,'#ffd34f'); s.circle(bx,by,R*.86,'none',stroke='#fff0a8',sw=f1(max(2,R*.07))); s.label(bx,by,str(n),size=max(30,R*1.45),color=c.ink,weight=900)
for a in ((1090,310,.60,5,.46,7,20),(946,326,.82,4,.62,-5,24),(768,350,1.10,3,.84,6,31),(538,388,1.52,2,1.14,-5,41),(268,428,2.02,1,1.40,6,48)): wave(*a)

# ================================================================ the beach at the back
SH=[(360,470),(520,474),(700,452),(900,416),(1100,380),(1300,350),(1460,334),(1612,326)]
s.path(bez([(x,y-9) for x,y in SH])+'V800H360Z','#fffaf0'); s.path(bez(SH)+'V1000H360Z',s.grad('#ffe7b8','#ffd595','#f7bb74'))
for d in ('M980 470q60 -16 120 0t120 0t120 0t120 0t160 -8','M1130 520q70 14 140 0t140 0t200 6','M880 520q30 -8 60 0t60 0'): s.path(d,stroke='#f2b469',sw=6)

s.path('M1206 506L1420 498L1392 470L1226 476Z','#17a3a3'); s.path('M1206 506L1420 498L1418 504L1207 512Z','#0f7f8c')
for a in (0,1,2): s.poly([(1252+a*50,504.5-a*1.8),(1274+a*50,503.6-a*1.8),(1266+a*46,474.4-a*1.4),(1248+a*46,475-a*1.4)],'#fff4e4')
s.ellipse(1262,510,104,10,'#d9995a',opacity=.55); s.line(1262,372,1248,508,'#fff4e4',9); s.line(1266,372,1252,508,'#d9c3a6',4)
def back(x,y,k,skin,hair,top,kind=0):
    """someone who sits on the sand and watches the waves, seen from behind"""
    with s.at(x,y,k):
        s.path('M-30 0C-34 -34 -26 -52 0 -52C26 -52 34 -34 30 0Z',top); s.path('M10 -50C28 -46 34 -30 30 0H12C20 -20 20 -38 10 -50Z',darken(top,.2)); s.rect(-8,-62,16,16,darken(skin,.12)); s.circle(0,-78,23,skin)
        s.path('M-24 -72C-30 -108 30 -108 24 -72C24 -60 16 -54 0 -54C-16 -54 -24 -60 -24 -72Z',hair)
        if kind: s.circle(-18,-100,12,hair); s.circle(18,-100,12,darken(hair,.15))
back(1310,496,.72,'#8d5a3b','#2a1a1e','#e8486b'); back(1356,494,.54,'#f1c19b','#b4552f','#7a5cf0',1)
s.path('M1148 408C1160 330 1230 304 1270 306C1316 308 1376 344 1380 410Q1352 394 1326 410Q1296 392 1264 410Q1232 392 1204 410Q1176 394 1148 408Z','#fff4e4')
s.path('M1204 410Q1176 394 1148 408C1160 330 1230 304 1270 306Q1216 344 1204 410ZM1326 410Q1296 392 1264 410Q1262 344 1270 306Q1316 344 1326 410Z','#e8486b'); s.path('M1270 306C1316 308 1376 344 1380 410Q1352 394 1326 410Q1316 344 1270 306Z','#e9d3b8'); s.circle(1270,304,8,'#ffd34f')
s.ellipse(1178,494,26,5,'#d9995a',opacity=.6); s.circle(1176,472,22,'#ffd34f'); s.path('M1176 450Q1162 472 1176 494Q1196 490 1198 472Q1194 452 1176 450Z','#17a3a3'); s.path('M1176 450Q1190 472 1176 494Q1196 490 1198 472Q1194 452 1176 450Z','#ffffff')
def castle(x,y,k):
    with s.at(x,y,k):
        L,M,D='#ffcf83','#eba555','#c97f38'; s.ellipse(4,2,92,9,'#d9995a',opacity=.6)
        for a,w,h in ((-52,44,70),(52,44,78),(0,60,104)):
            s.rect(a-w/2,-h,w,h,M); s.rect(a+w*.12,-h,w*.38,h,D); s.rect(a-w/2,-h,w*.16,h,L)
            for b in (-1,0,1): s.rect(a+b*w*.36-w*.13,-h-12,w*.26,13,M if b<1 else D)
        s.rect(-62,-34,124,34,M); s.path('M-14 0V-22A14 14 0 0 1 14 -22V0Z','#8a4a22'); s.line(0,-114,0,-156,'#8a4a22',5); s.path('M2 -156L38 -144L2 -132Z','#7a5cf0')
        for a,b in ((-52,-48),(52,-54),(0,-78)): s.rect(a-5,b,10,15,'#8a4a22',r=5)
castle(1502,470,.82)

# ================================================================ pools: (left, right, rim top, water, floor)
RIM=dict(A=(368,425,453),B=(690,748,567),C=(1104,1166,673),D=(1376,1434,743))
POOL=[(64,368,436,692),(425,690,533,782),(748,1104,639,884),(1166,1376,692,927)]
# rocks behind the pools
def ledge(p,seed,col='#a04a2b',lit='#f0a067',low=60):
    q=random.Random(seed); pts=[]
    for (a,b),(e,g) in zip(p,p[1:]):
        n=max(1,round((e-a)/38))
        for j in range(n): pts.append((a+(e-a)*j/n+q.uniform(-8,8),b+(g-b)*j/n+q.uniform(-13,11)))
    pts.append(p[-1]); base=max(y for _,y in p)+low
    s.path(lin(pts)+f'L{p[-1][0]} {base}H{p[0][0]}Z',col)
    for i,((a,b),(e,g)) in enumerate(zip(pts,pts[1:])):
        if g<b+4: s.poly([(a,b),(e,g),(e+4,g+26),(a+10,b+34)],lit)
        else: s.poly([(a,b),(e,g),(e-6,g+36),(a+6,b+26)],darken(col,.18))
ledge([(360,500),(420,472),(560,486),(680,500),(722,540),(752,600)],2,low=60); ledge([(700,596),(760,586),(900,594),(1070,596),(1126,640),(1170,700)],5,low=60); ledge([(1120,668),(1180,644),(1330,652),(1396,690),(1440,770)],9,low=60)
def pool(i):
    x0,x1,y,fl=POOL[i]; X0,X1=x0-6,x1+6
    s.rect(X0,y-12,X1-X0,fl-y+26,s.grad('#38c4bf','#1b97a3','#0d6478'))
    q=random.Random(i+20)                         # dark rocks on the back wall
    d=f'M{X0} {fl+12}V{y+70}'; x=X0
    while x<X1: w=q.uniform(40,80); d+=f'q{f1(w*.5)} {f1(-q.uniform(20,60))} {f1(w)} {f1(q.uniform(-14,22))}'; x+=w
    s.path(d+f'V{fl+12}Z','#0f7486',opacity=.75)
    d=f'M{X0} {fl+12}V{fl-50}'; x=X0
    while x<X1: w=q.uniform(30,60); d+=f'q{f1(w*.5)} {f1(-q.uniform(16,40))} {f1(w)} {f1(q.uniform(-10,14))}'; x+=w
    s.path(d+f'V{fl+12}Z','#0b566b')
def tint(i,op=.09):
    x0,x1,y,fl=POOL[i]; s.rect(x0-6,y,x1-x0+12,fl-y+14,'#2fc0bd',opacity=op)
    for k in range(3): a=x0+(x1-x0)*(.16+.32*k); s.poly([(a,y+4),(a+34,y+4),(a-10,fl),(a-70,fl)],'#d9fff5',opacity=.10)
def top(i):
    x0,x1,y,fl=POOL[i]; s.poly([(x0-4,y),(x0-4,y-24),(x1-16,y-24),(x1+4,y)],'#9ff0e2'); s.path(f'M{x0+26} {y-13}h{(x1-x0)*.24}M{x0+(x1-x0)*.5} {y-17}h{(x1-x0)*.16}M{x0+(x1-x0)*.62} {y-8}h{(x1-x0)*.24}',stroke='#ffffff',sw=4.5)
def edge(i): x0,x1,y,fl=POOL[i]; s.line(x0-4,y,x1+4,y,'#e9fffa',5)
def surface(i): tint(i); top(i); edge(i)

# ---------------------------------------------------------------- life in the pools
def anemone(x,y,k,col):
    with s.at(x,y,k):
        L,D=lighten(col,.35),darken(col,.25); s.path('M-24 0C-20 -26 -22 -34 -30 -44H30C22 -34 20 -26 24 0Z',D); s.path('M-24 0C-20 -26 -22 -34 -30 -44H-2C-4 -28 -6 -14 -6 0Z',col)
        for j,a in enumerate((-64,-44,-26,-9,9,26,44,64)): s.path(f'M{f1(a*.36)} -42Q{f1(a*.5)} {-74-(j%2)*8} {f1(a*.9)} {-84-(j%3)*7}',stroke=L if j%2 else col,sw=9)
        s.ellipse(0,-44,29,8,D)
def starfish(x,y,r,rot,col):
    with s.at(x,y,r/50,rot):
        P=[]
        for j in range(10): a=math.pi*j/5-math.pi/2; q_=50 if j%2==0 else 23; P.append((q_*cos(a),q_*sin(a)))
        d='M'+f'{f1((P[0][0]+P[9][0])/2)} {f1((P[0][1]+P[9][1])/2)}'
        for j in range(10): a,b=P[j],P[(j+1)%10]; d+=f'Q{f1(a[0]*1.06)} {f1(a[1]*1.06)} {f1((a[0]+b[0])/2)} {f1((a[1]+b[1])/2)}'
        s.raw('<g transform="translate(4 6)">'); s.path(d+'Z',NIGHT,opacity=.22); s.raw('</g>'); s.path(d+'Z',col,stroke=col,sw=7); L=lighten(col,.5)
        for j in range(5):
            a=2*math.pi*j/5-math.pi/2
            for u in (12,24,35): s.circle(u*cos(a),u*sin(a),3.4,L)
def urchin(x,y,r,col='#5b3f9e'):
    d=''.join(f'M{f1(x)} {f1(y)}L{f1(x+r*1.65*cos(rad(a)))} {f1(y+r*1.65*sin(rad(a)))}' for a in range(-180,1,18)); s.path(d,stroke=darken(col,.15),sw=5); s.path(''.join(f'M{f1(x)} {f1(y)}L{f1(x+r*1.45*cos(rad(a)))} {f1(y+r*1.45*sin(rad(a)))}' for a in range(-171,1,18)),stroke=lighten(col,.25),sw=4)
    s.path(f'M{x-r} {y}A{r} {r} 0 0 1 {x+r} {y}Z',col); s.path(f'M{f1(x-r*.6)} {f1(y-r*.3)}Q{f1(x-r*.4)} {f1(y-r*.7)} {x} {f1(y-r*.75)}',stroke=lighten(col,.4),sw=4)
def fish(x,y,k,col,stripe,flip=False,rot=0):
    with s.at(x,y,k,rot,flip):
        s.path('M-24 0L-46 -17Q-40 0 -46 17Z',darken(col,.2)); s.path('M-4 -16Q6 -32 16 -14Z',darken(col,.2)); s.path('M-28 0Q-6 -28 24 -10Q36 0 24 10Q-6 28 -28 0Z',col); s.path('M-28 0Q-6 28 24 10Q36 0 34 -1Q8 16 -28 0Z',darken(col,.16)); s.path('M-6 -17Q2 0 -6 17L4 17Q12 0 4 -17Z',stripe); s.circle(21,-4,5,'#ffffff'); s.circle(22,-4,3,NIGHT); s.path('M26 5q3 1 6 -1',stroke=NIGHT,sw=2)
def kelp(x,y,h,col,n=5,lean=0):
    pts=[(x+lean*j/n+9*sin(j*1.9),y-h*j/n) for j in range(n+1)]; s.path(bez(pts),stroke=darken(col,.2),sw=6)
    for j,(a,b) in enumerate(pts[1:]):
        m=1 if j%2 else -1; s.path(f'M{f1(a)} {f1(b+12)}Q{f1(a+m*10)} {f1(b-14)} {f1(a+m*40)} {f1(b-18)}Q{f1(a+m*28)} {f1(b+10)} {f1(a)} {f1(b+12)}Z',col if m<0 else darken(col,.15))
def octopus(x,y,k,col='#e8486b'):
    with s.at(x,y,k):
        D,L=darken(col,.24),lighten(col,.3)
        for p_ in ('M-34 -20C-60 -14 -66 6 -88 -8','M34 -20C60 -14 64 8 86 -12','M-20 -14C-30 6 -52 4 -56 -2','M20 -14C30 6 52 4 58 -2','M0 -12C-4 4 -16 6 -22 2'): s.path(p_,stroke=D if '6 -88' in p_ or '86' in p_ else col,sw=17)
        s.path('M-46 -34C-56 -100 -30 -122 0 -122C30 -122 56 -100 46 -34C36 -10 -36 -10 -46 -34Z',col); s.path('M18 -119C46 -110 54 -84 46 -34C40 -20 20 -16 6 -16C32 -40 40 -84 18 -119Z',D); s.path('M-36 -72Q-36 -98 -16 -108',stroke=L,sw=8)
        for m in (-1,1): s.circle(m*18,-58,14,'#ffffff'); s.circle(m*18+3,-62,8,NIGHT); s.circle(m*18+1,-65,3,'#ffffff')
        s.path('M-9 -34q9 9 18 0',stroke=NIGHT,sw=4.5); s.ellipse(-32,-42,7,4.5,L); s.ellipse(32,-42,7,4.5,L)
def bubbles(x,y,h,n,seed):
    q=random.Random(seed)
    for _ in range(n): a,b,r=x+q.uniform(-22,22),y-q.uniform(0,h),q.uniform(3,8); s.circle(a,b,r,'#e9fffa',opacity=.55); s.circle(a-r*.3,b-r*.3,r*.3,'#ffffff')

pool(0); anemone(300,690,.78,'#ff7fa6'); anemone(246,694,.58,'#ffb04a'); starfish(334,560,26,18,'#ffb04a'); urchin(96,664,17)
for a,b,k,r in ((168,560,.72,-6),(222,602,.66,4),(238,528,.58,-4)): fish(a,b,k,'#ffd34f','#ffffff',True,r)
bubbles(130,560,110,9,1)
pool(1); anemone(636,782,.92,'#9be36a'); fish(596,662,.80,'#ff7a3d','#ffffff',False,-6); urchin(568,782,21); starfish(662,618,24,-10,'#e8486b'); fish(546,612,.52,'#ff7a3d','#ffffff',False,4); bubbles(470,650,90,8,2)
pool(2); kelp(1062,884,170,'#3f9f63'); kelp(1034,886,110,'#57b86c',4); urchin(770,850,15); anemone(968,886,.60,'#c58bff'); fish(890,832,.74,'#3f6fe0','#ffd34f',True,8); starfish(1078,712,20,30,'#ffb04a')
pool(3); octopus(1306,924,.86); kelp(1196,926,120,'#3f9f63',4); bubbles(1330,800,70,6,4)
for i in (0,1,3): surface(i)

# ---------------------------------------------------------------- Chip floats in the third pool
CS=200; CX,CY=958,543; CC='#e8486b'; WY=639; RY=WY-8
# legs in rubber boots, under water
for m in (-1,1):
    lx=CX+m*36; fx=CX+m*50; s.path(f'M{lx} 640Q{lx+m*8} 690 {fx} 724',stroke=darken(CC,.12),sw=19)
    s.path(f'M{fx-19} 704L{fx+19} 700L{fx+23} 752Q{fx+44} 756 {fx+44} 774H{fx-21}Z' if m>0 else f'M{fx+19} 704L{fx-19} 700L{fx-23} 752Q{fx-44} 756 {fx-44} 774H{fx+21}Z','#ffc62e'); s.path(f'M{fx+6} 703L{fx+19} {700 if m>0 else 704}L{fx+(23 if m>0 else 21)} {752 if m>0 else 774}{"Q%d 756 %d 774"%(fx+44,fx+44) if m>0 else ""}H{fx+4}Q{fx+12} 740 {fx+6} 703Z','#e0a01c'); s.path(f'M{fx-11} 716V744',stroke='#fff0a8',sw=5); s.path(f'M{fx+m*44} 774H{fx-m*21}V782H{fx+m*42}Z','#c98a17'); s.line(fx-19,706,fx+19,702,'#fff0a8',8)
top(2)
def ring(front):
    A,B='#ffffff','#ffd34f'; RX,RR=134,42
    if not front:
        s.ellipse(CX,RY,RX,RR,darken(B,.12)); s.ellipse(CX,RY-13,88,17,'#7a2a4a'); return
    d=f'M{CX-RX} {RY}A{RX} {RR} 0 0 0 {CX+RX} {RY}C{CX+RX} {RY-22} {CX+104} {RY-30} {CX+88} {RY-13}A88 17 0 0 1 {CX-88} {RY-13}C{CX-104} {RY-30} {CX-RX} {RY-22} {CX-RX} {RY}Z'
    cp=s.clip(f'<path d="{d}"/>'); s.path(d,B); s.raw(f'<g clip-path="{cp}">')
    for u in (-112,-38,38,112): s.poly([(CX+u*.80-17,RY-34),(CX+u*.80+17,RY-34),(CX+u+21,RY+48),(CX+u-21,RY+48)],A)
    s.path(f'M{CX-RX} {RY+8}A{RX} {RR} 0 0 0 {CX+RX} {RY+8}V{RY+60}H{CX-RX}Z','#c9792a',opacity=.28); s.path(f'M{CX-116} {RY-2}Q{CX-104} {RY+14} {CX-70} {RY+20}',stroke='#ffffff',sw=7,opacity=.9); s.raw('</g>')
ring(False)
n=len(s.out); s.chip(CX,CY,CS,pose='stand',mood='happy',color=CC,arms=False,look=(6,4),shadow=False); del s.out[n+1:n+7]          # the kit's own legs are not needed here
ring(True)
with s.at(CX,CY,CS/200):          # diving mask, pushed up, and a snorkel
    s.path('M104 -40Q128 -60 122 -104L118 -150',stroke='#c95a1c',sw=17); s.path('M102 -42Q126 -62 120 -106L116 -150',stroke='#ff8a3d',sw=11); s.line(117.5,-132,118.8,-118,'#ffffff',11)
    s.path('M-88 -90Q0 -108 88 -90',stroke='#2b2150',sw=15)
    s.rect(-66,-138,132,58,'#c98a17',r=26); s.rect(-66,-142,132,58,'#ffc62e',r=26); s.rect(-54,-132,108,38,'#6fd8f0',r=18); s.path('M10 -132H36A18 18 0 0 1 54 -114V-112A18 18 0 0 1 36 -94H-6Z','#3fb4dc'); s.path('M-40 -118L-26 -128M-28 -108L-6 -126',stroke='#ffffff',sw=6)
tint(2); edge(2)
s.path(f'M{CX-168} {WY-3}q12 9 24 0t24 0M{CX+120} {WY-3}q12 9 24 0t24 0',stroke='#ffffff',sw=6)
# ================================================================ the rock, cut open at the front
ROCK='M-10 372L28 366Q58 370 62 402L66 620C68 672 90 690 140 692L300 692C350 690 366 668 366 620L368 474Q370 454 388 453L408 453Q424 454 425 474L430 712C432 762 452 780 500 782L624 782C668 780 686 762 688 712L690 588Q692 568 710 567L730 567Q747 568 748 588L752 812C754 862 776 882 824 884L1036 884C1082 882 1100 862 1102 812L1104 694Q1106 674 1124 673L1146 673Q1164 674 1166 694L1170 860C1172 908 1190 926 1234 927L1320 927C1360 926 1374 908 1375 860L1376 764Q1378 744 1396 743L1416 743Q1432 744 1434 764L1444 940V1010H-10Z'
rc=s.clip(f'<path d="{ROCK}"/>'); s.path(ROCK,'#b4572f'); s.raw(f'<g clip-path="{rc}">'); q=random.Random(12)
for y,h,col in ((470,40,'#cf7038'),(540,30,'#94412a'),(610,52,'#cf7038'),(690,26,'#f0a35f'),(724,54,'#94412a'),(792,44,'#cf7038'),(846,22,'#f0a35f'),(876,60,'#8a3b28')):
    a=[(x,y+x*.035+q.uniform(-8,8)+12*sin(x/210+y/70)) for x in range(-30,1690,66)]; b=[(x,v+h+q.uniform(-6,6)) for x,v in a]; s.path(lin(a)+lin(b[::-1],'L')+'Z',col); s.path(lin(a),stroke=lighten(col,.22),sw=4)
for k in range(46):
    x,y=q.uniform(-10,1440),q.uniform(480,930); z=q.uniform(7,16); s.poly([(x-z,y+z*.1),(x-z*.5,y-z*.6),(x+z*.4,y-z*.55),(x+z,y),(x+z*.5,y+z*.55),(x-z*.5,y+z*.5)],q.choice(['#ffc48c','#7a3324','#ffd9a8','#6b2c22']),opacity=.7)
def ammonite(x,y,r,rot):
    with s.at(x,y,r/50,rot):
        s.circle(3,5,50,'#4a1e16',opacity=.35); s.circle(0,0,50,'#ffd9a8'); s.path('M34 -37A50 50 0 0 1 -37 34A62 62 0 0 0 34 -37Z','#e0a068')
        P=[((50-j*.98)*cos(j*.30),(50-j*.98)*sin(j*.30)) for j in range(46)]; s.path(bez(P),stroke='#a5522f',sw=5)
        for j in range(0,40,2): g=j*.30; r1,r0=(50-j*.98)-4,max(3,(50-(j+21)*.98)+4); s.line(r1*cos(g),r1*sin(g),(r0+(r1-r0)*.35)*cos(g+.1),(r0+(r1-r0)*.35)*sin(g+.1),'#c77a4a',3.6)
ammonite(640,868,33,15); ammonite(318,762,20,120)
s.raw('</g>'); s.path(ROCK.replace('V1010H-10Z',''),stroke='#ffd09a',sw=7)

# ================================================================ sand in front
s.path(bez([(-10,944),(140,930),(330,940),(520,930),(720,944),(940,934),(1160,946),(1340,936),(1480,930),(1612,922)])+'V1010H-10Z','#ffd591'); s.path(bez([(-10,944),(140,930),(330,940),(520,930),(720,944),(940,934),(1160,946),(1340,936),(1480,930),(1612,922)]),stroke='#fff0cc',sw=7)

def scallop(x,y,r,rot,col):
    with s.at(x,y,r/40,rot):
        s.ellipse(3,8,40,12,NIGHT,opacity=.18); s.path('M-10 10L-14 20H14L10 10Z',darken(col,.2)); d='M0 14'; A=[-78,-52,-26,0,26,52,78]; P=[(42*sin(rad(a)),10-42*cos(rad(a))) for a in A]; d+=f'L{f1(P[0][0])} {f1(P[0][1])}'
        for (a,b),(e,g) in zip(P,P[1:]): d+=f'Q{f1((a+e)*.58)} {f1(10+((b+g)/2-10)*1.18)} {f1(e)} {f1(g)}'
        s.path(d+'Z',col); s.path(''.join(f'M0 12L{f1(a*.86)} {f1(10+(b-10)*.86)}' for a,b in P[1:-1]),stroke=lighten(col,.5),sw=4.5)
for x,y,rx in ((60,972,9),(98,984,6),(250,982,8),(420,970,6),(735,980,9),(760,988,6),(1010,980,7),(1130,972,9),(1322,980,7),(1396,966,6)): s.ellipse(x,y,rx,rx*.55,q.choice(['#d9a05c','#b98552','#fff4e4']))
starfish(338,972,25,12,'#e8486b'); scallop(618,968,25,-14,'#f58aa8'); scallop(664,980,16,20,'#8a6fd8'); scallop(1078,972,22,10,'#ffb04a'); starfish(930,978,17,40,'#ffb04a'); scallop(1370,978,18,-10,'#f58aa8'); starfish(44,985,17,-8,'#ffb04a')

# ================================================================ leaks: through the drain, down a crack, into the sand
def leak(x,y,w,pts):
    p=[(x,y+12)]+pts; s.path(bez(p),stroke='#5a2418',sw=w+14); s.poly([(x-25,y-5),(x+25,y-5),(x+w*.5+7,y+18),(x-w*.5-7,y+18)],'#5a2418'); s.poly([(x-17,y-5),(x+17,y-5),(x+w*.5,y+18),(x-w*.5,y+18)],'#7fe6d9')
    s.path(bez(p),stroke='#7fe6d9',sw=w); s.path(f'M{f1(x-9)} {y-3}Q{f1(x-w*.3)} {y+8} {f1(x-w*.2)} {y+16}'+bez([(u-w*.2,v) for u,v in p],'L'),stroke='#e9fffa',sw=f1(max(2,w*.28)))
    for m in (-1,1): s.path(f'M{x+m*46} {y-13}Q{x+m*24} {y-15} {x+m*15} {y-2}',stroke='#bff5ea',sw=4); s.circle(x+m*25,y-5,3.5,'#ffd09a')
    u,v=pts[-1]; s.ellipse(u+2,v+7,48,9,'#d9a05c'); s.ellipse(u+2,v+4,22,4.5,'#9adfce')
leak(150,692,9,[(142,760),(158,826),(146,884),(154,940)]); leak(500,782,12,[(508,826),(494,880),(502,936)]); leak(822,884,15,[(818,906),(824,938)]); leak(1240,927,13,[(1240,942)])
def plug(x,y,hook,rot=10,bend=0):
    """a bath plug on a bead chain"""
    hx,hy=hook; tx,ty=x+rot*.5,y-32; d=f'M{f1(tx)} {f1(ty)}Q{f1((tx+hx)/2+bend)} {f1((ty+hy)/2)} {hx} {hy}'
    s.path(d,stroke='#a8743a',sw=3.5); s.path(d,stroke='#fff0b8',sw=7.5,dash='0 11')
    with s.at(x,y-8,1,rot): s.poly([(-20,-16),(20,-16),(14,10),(-14,10)],'#7a5cf0'); s.poly([(4,-16),(20,-16),(14,10),(6,10)],'#5a3fc4'); s.rect(-23,-21,46,9,'#a993ff',r=4); s.raw('<circle cx="0" cy="-25" r="6" fill="none" stroke="#fff0b8" stroke-width="4"/>')
def hook(x,y): s.circle(x,y,9,'#7a4a24'); s.circle(x-1,y-1,6,'#ffe0a0')
plug(154,668,(74,428),14,-10); hook(74,428); plug(505,756,(438,524),16,-10); hook(438,524); plug(1245,900,(1178,684),16,-12); hook(1178,684)
HL=(830,588); plug(832,852,HL,16,-6)

# ================================================================ rim stones and spills
STC=['#8a6fd8','#fff0d2','#f58aa8','#5fa3c9']
def stone(x,y,col,rx=31,ry=10.5,rot=0):
    with s.at(x,y,1,rot): s.ellipse(0,2,rx,ry,darken(col,.32)); s.ellipse(0,-1.5,rx,ry-1,col); s.path(f'M{-rx*.62} {-ry*.35}Q0 {-ry*.95} {rx*.35} {-ry*.6}',stroke=lighten(col,.6),sw=3.5)
stone(397,444,STC[2]); stone(719,558,STC[3]); stone(719,541,STC[1],28); stone(1135,664,STC[3]); stone(1135,647,STC[1],28)
stone(1405,734,STC[2]); stone(1405,717,STC[3],28); stone(1405,701,STC[1],25)
def spill(x0,x1,y,yn,t,seed,splash=True):
    """a sheet of water over the rim that falls into the next pool"""
    k=t*.55; X=x1+12+t*.62; d=f'M{x0-46} {y+1}C{x0-14} {f1(y-5-k*.8)} {x0+14} {f1(y-11-k)} {(x0+x1)/2} {f1(y-11-k)}C{x1-2} {f1(y-11-k)} {f1(X+t*.42)} {f1(y-6-k)} {f1(X+t*.5)} {y+24}L{f1(X+t*.58)} {yn}H{f1(X-t*.58)}L{f1(X-t*.5)} {y+32}C{x1+4} {y+4} {x1-12} {y-5} {(x0+x1)/2} {y-6}C{x0+8} {y-6} {x0-10} {y+3} {x0-46} {y+1}Z'
    s.path(d,'#8fe9da'); s.path(f'M{x0-16} {f1(y-5)}C{x0+2} {f1(y-9-k*.6)} {x0+20} {f1(y-9-k*.7)} {(x0+x1)/2+4} {f1(y-9-k*.7)}C{x1} {f1(y-8-k*.7)} {f1(X+t*.2)} {f1(y-2)} {f1(X+t*.24)} {y+28}L{f1(X+t*.3)} {yn-4}',stroke='#ffffff',sw=f1(max(2.6,t*.20)))
    if t>14: s.path(f'M{f1(X-t*.18)} {y+38}L{f1(X-t*.2)} {yn-10}',stroke='#37b8b8',sw=f1(t*.14))
    q=random.Random(seed)
    if splash:
        for j in range(9): a=-1+2*j/8; r=(.62-.28*abs(a))*max(t,11); s.circle(max(x1+r*.9,X+a*max(t,11)*1.5),yn-r*.3,r,FOAM)
        for _ in range(6): s.circle(max(x1+6,X+q.uniform(-1.5,2)*max(t,11)),yn-q.uniform(.9,2)*max(t,11),q.uniform(2.5,5),FOAM)
spill(368,425,436,530,30,1); spill(690,748,533,636,21,2); spill(1104,1166,639,690,13,3)

spill(1376,1434,692,868,7,4,False)
# wave 1 pours into the first pool
q=random.Random(6)
for x,r in ((84,15),(108,20),(140,17),(166,21),(200,15),(226,12),(252,15),(282,11),(306,13)): s.circle(x,418,r,FOAM2)
for x,r in ((84,14),(108,19),(140,16),(166,20),(200,14),(226,11),(252,14),(282,10),(306,12)): s.circle(x-2,414,r,FOAM)
s.rect(70,414,250,10,FOAM,r=5)

# ---------------------------------------------------------------- Chip's hands: chain on the left, one more stone on the right
s.arm(CX-.48*CS,CY+.09*CS,806,528,HL[0],HL[1]-2,CS,color=CC); s.circle(HL[0],HL[1]+20,9,'none',stroke='#fff0b8',sw=5); s.glove(HL[0],HL[1],CS)
stone(1130,623,'#8f74f5',30,10.5,-7); s.arm(CX+.48*CS,CY+.09*CS,1104,532,1122,602,CS,color=CC); s.glove(1122,606,CS)
s.arrow(1174,600,1174,560,color='#7a5cf0',sw=9,head=22); s.arrow(1174,590,1174,626,color='#7a5cf0',sw=9,head=22)
s.arrow(790,770,790,734,color='#d9ccff',sw=9,head=22); s.arrow(790,760,790,800,color='#d9ccff',sw=9,head=22)

# ================================================================ the crab at the end, with a bucket for the last spill
def bucket(x,y,k=1):
    with s.at(x,y,k):
        s.ellipse(4,2,34,7,NIGHT,opacity=.25); s.path('M-30 -58H30L22 0Q0 7 -22 0Z','#1e8fd0'); s.path('M8 -58H30L22 0Q14 4 4 4Z','#166ea6'); s.ellipse(0,-58,30,8,'#0f5580'); s.ellipse(0,-55,25,5.5,'#9ff0e2'); s.path('M-30 -58A30 8 0 0 0 30 -58',stroke='#7cc9f2',sw=5); s.path('M-22 -34L20 -34',stroke='#ffd34f',sw=6)
def crab(x,y,k=1,col='#ff6338'):
    D,L=darken(col,.24),lighten(col,.4)
    with s.at(x,y,k):
        s.ellipse(0,30,74,9,NIGHT,opacity=.25)
        for m in (-1,1):
            for j,(a,b) in enumerate(((74,6),(76,22),(62,34))): s.path(f'M{m*36} {j*8-4}Q{m*(a-8)} {b-26} {m*a} {b}',stroke=D,sw=9)
        s.path('M-46 -12Q-64 -14 -60 -30',stroke=D,sw=12); s.path('M46 -14Q66 -26 54 -62',stroke=D,sw=12)
        for m,cx,cy,r in ((-1,-62,-42,-24),(1,51,-78,4)):
            with s.at(cx,cy,1,r): s.path('M0 20C-26 18 -30 -14 -12 -30C-14 -14 -6 -8 0 -4C6 -10 14 -16 12 -32C30 -14 26 18 0 20Z',col if m<0 else D); s.path('M-17 8Q-22 -8 -14 -18',stroke=L,sw=5)
        for m in (-1,1): s.path(f'M{m*17} -34V-58',stroke=D,sw=8)
        s.path('M-54 -4C-58 -36 -32 -46 0 -46C32 -46 58 -36 54 -4C46 32 -46 32 -54 -4Z',col); s.path('M22 -44C48 -40 58 -26 54 -4C48 20 14 26 -10 24C24 14 40 -12 22 -44Z',D); s.path('M-42 -14Q-38 -32 -20 -36',stroke=L,sw=7)
        for m in (-1,1): s.circle(m*17,-64,14,'#ffffff'); s.circle(m*17-3,-64,7.5,NIGHT); s.circle(m*17-6,-67,2.8,'#ffffff')
        s.path('M-17 -14h34q-2 22 -17 22t-17 -22Z','#7a1f2e'); s.path('M-8 3q8 -7 16 0q-3 5 -8 5t-8 -5Z','#ff9fb0'); s.ellipse(-32,-10,7,4.5,'#ffb09a'); s.ellipse(32,-10,7,4.5,'#ffb09a')
bucket(1452,930,1.04); crab(1520,900,.96)

# ================================================================ words
s.tag(745,58,'5 waves, same photo',fill='#fff4e4',size=36,color=c.ink)
s.tag(1246,584,'Rim',fill='#7a5cf0',size=38,color='#ffffff')
s.arrow(270,846,184,846,color='#e2d8ff',sw=11,head=27); s.arrow(366,846,466,846,color='#e2d8ff',sw=11,head=27); s.tag(318,846,'Leak',fill='#7a5cf0',size=38,color='#ffffff')
for dx,dy,col,o in ((6,10,NIGHT,.2),(0,0,'#ffffff',1)): s.raw(f'<path d="M{1356+dx} {544+dy}H{1550+dx}a34 34 0 0 1 34 34V{612+dy}a34 34 0 0 1 -34 34H{1530+dx}Q{1540+dx} {712+dy} {1534+dx} {790+dy}Q{1508+dx} {716+dy} {1478+dx} {646+dy}H{1356+dx}a34 34 0 0 1 -34 -34V{578+dy}a34 34 0 0 1 34 -34Z" fill="{col}" opacity="{o}"/>')
s.label(1453,595,'It is a fox!',size=44,color=c.ink)
s.save('/home/user/sky-book/art/purdue-roy-2.svg')
