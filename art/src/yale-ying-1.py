import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# GraphSAGE as an ant nest. Rooms are items, tunnels are links. Nobody knows what the new room in the middle is for. A few rooms are
# picked at random, at most two tunnels away; ants carry samples inward, far rooms to near rooms, near rooms to the new one.
# Chip reads the mix and guesses. The rooms that were not picked stay dark.
s=Scene('yale-ying-1','cobalt',title='What is the new room for?',
  desc='An ant nest cut open under a meadow, a web of round rooms joined by tunnels. In the middle is a big, bare new room where Chip, wearing springy ant feelers, holds a wooden bowl and lifts up a striped seed. A few rooms and tunnels around it glow gold. Along them red ants carry samples inward, mostly seeds, plus a petal and leaves. The other rooms are dark blue, and an ant sleeps in one. Chip says: My guess: a seed store.')
c=s.c; R=random.Random(11); INK=c.ink
cos,sin,rad=math.cos,math.sin,math.radians

# ================================================================== helpers
def smooth(P,closed=False,k=1.0):
    n=len(P); g=(lambda i:P[i%n]) if closed else (lambda i:P[max(0,min(n-1,i))]); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        d+=f'C{f1(p1[0]+(p2[0]-p0[0])*k/6)} {f1(p1[1]+(p2[1]-p0[1])*k/6)} {f1(p2[0]-(p3[0]-p1[0])*k/6)} {f1(p2[1]-(p3[1]-p1[1])*k/6)} {f1(p2[0])} {f1(p2[1])}'
    return d+('Z' if closed else '')
def fade(col,o0,mid=.45,o1=0,at=.55):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{at}" stop-color="{col}" stop-opacity="{o0*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></radialGradient>'); return f'url(#{i})'
@contextlib.contextmanager
def clipped(shape):
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
@contextlib.contextmanager
def symbol(name):
    keep=s.out; s.out=[]; yield; s.defs.append(f'<g id="yy1{name}">{"".join(s.out)}</g>'); s.out=keep
def use(name,x,y,k=1,rot=0,flip=False,op=None):
    s.raw(f'<use href="#yy1{name}" transform="translate({f1(x)} {f1(y)})'+(f' rotate({f1(rot)})' if rot else '')+f' scale({-k if flip else k:.3f} {k:.3f})"'+(f' opacity="{op}"' if op else '')+'/>')
def bezt(d,t):
    """point and direction at t on a path M..C.."""
    v=[float(q) for q in d[1:].replace('C',' ').split()]; P=[(v[i],v[i+1]) for i in (0,2,4,6)]
    x,y=[(1-t)**3*P[0][i]+3*(1-t)**2*t*P[1][i]+3*(1-t)*t*t*P[2][i]+t**3*P[3][i] for i in (0,1)]
    dx,dy=[3*(1-t)**2*(P[1][i]-P[0][i])+6*(1-t)*t*(P[2][i]-P[1][i])+3*t*t*(P[3][i]-P[2][i]) for i in (0,1)]; return x,y,dx,dy

# ================================================================== the samples: seed, petal, leaf, egg (about 80 wide), in color and in the dark
SEED='M-41 0C-36 -21 -8 -28 14 -23C30 -19 40 -9 43 0C40 9 30 19 14 23C-8 28 -36 21 -41 0Z'
PETAL='M-2 38C-14 32 -37 9 -36 -12C-35 -30 -19 -38 -3 -37C2 -37 6 -33 10 -35C24 -37 36 -27 36 -10C36 10 13 32 4 38Q1 40 -2 38Z'
LEAF='M-40 3C-26 -27 14 -33 50 -5C20 25 -20 29 -40 3Z'
def samples(sfx,col):
    a,b,l=col('#3a2c6e'),col('#241a4c'),col('#fff3cf')
    with symbol('seed'+sfx):
        s.path(SEED,a)
        with clipped(SEED): s.path('M-44 8C-10 34 30 26 46 -4V34H-44Z',b); s.path('M-40 -2C-20 -17 12 -19 42 -3',stroke=l,sw=6.5); s.path('M-38 7C-16 19 14 18 40 5',stroke=l,sw=6.5); s.path('M-22 -20Q4 -30 26 -18',stroke=l,sw=4)
    a,b,l=col('#ff5fa2'),col('#d83a80'),col('#ffa9cd')
    with symbol('petal'+sfx):
        s.path(PETAL,b)
        with clipped(PETAL): s.path('M-6 34C-18 24 -38 8 -37 -12C-36 -30 -19 -39 -3 -38C2 -38 6 -34 10 -36C22 -38 31 -28 30 -12C28 10 8 24 -6 34Z',a); s.path('M-8 14C-22 6 -31 -4 -29 -16C-27 -28 -14 -31 -4 -30C6 -30 20 -29 21 -14C21 0 6 10 -8 14Z',l,opacity=.7); s.path('M1 38Q-2 14 -4 -12M1 36Q-10 16 -20 -2M2 36Q9 16 12 -4',stroke=b,sw=3.6)
    a,b,l=col('#2fc886'),col('#159468'),col('#b6f7d2')
    with symbol('leaf'+sfx):
        s.path('M-36 3L-56 10',stroke=b,sw=7); s.path(LEAF,a); s.path('M-40 3C-20 29 20 25 50 -5C22 4 -10 8 -40 3Z',b)
        s.path('M-38 3Q4 6 42 -5M-14 5L-2 -14M8 4L22 -13M-16 6L-4 17M8 4L20 11',stroke=l,sw=4)
    a,b,l=col('#ffffff'),col('#cbbdf7'),col('#ffffff')
    with symbol('egg'+sfx):
        s.path('M-30 4C-30 -18 -12 -26 6 -25C24 -23 34 -10 33 4C32 19 18 26 0 26S-30 20 -30 4Z',a); s.path('M33 4C32 19 18 26 0 26S-28 20 -30 6C-14 18 20 18 32 -4Z',b); s.path('M-20 -6Q-15 -16 -4 -18',stroke=l,sw=5)
samples('',lambda q:q)
samples('D',lambda q:mix('#2a59cf',mix(q,'#5f8cf0',.55),.20+.42*lum(q)))

# ================================================================== a red ant, facing right, feet on 0; about 215 long, 6 legs
RED=dict(a='#ee3a50',d='#b01d49',l='#ff9a90',n='#c9254b',f='#8c1743',t='#ffd23a',ck='#ff9fb8',e='#1d1238')
DIM=dict(a='#5f90f6',d='#3a69d8',l='#b4cfff',n='#4c7eea',f='#2f5cc9',t='#b4cfff',ck='#8fb4ff',e='#0b1f63')
def leg(pts,col,w=10): s.path('M'+'L'.join(f'{a} {b}' for a,b in pts),stroke=col,sw=w); a,b=pts[-1]; s.path(f'M{a-7} {b}h17',stroke=col,sw=w)
GAS='M-108 -70C-104 -100 -74 -112 -46 -102C-22 -94 -14 -72 -22 -56C-34 -34 -70 -28 -92 -40C-104 -47 -110 -58 -108 -70Z'
THO='M-10 -66C-8 -84 12 -90 30 -86C46 -82 50 -66 40 -54C28 -42 2 -44 -6 -54C-9 -58 -11 -62 -10 -66Z'
HEAD='M34 -92C32 -118 52 -132 76 -131C102 -130 117 -112 115 -90C113 -68 96 -56 74 -56C52 -56 36 -68 34 -92Z'
def ant_body(front='walk',q=RED,legs=True):
    if legs:
        leg([(4,-58),(-14,-80),(-22,-4)],q['f']); leg([(24,-58),(22,-36),(28,-4)],q['f'])
        if front=='walk': leg([(34,-60),(62,-60),(70,-4)],q['f'])
    s.path(GAS,q['a'])
    with clipped(GAS): s.path('M-20 -110C-20 -60 -50 -48 -112 -52V-20H-10V-110Z',q['d']); s.path('M-78 -112Q-66 -76 -82 -34M-50 -108Q-38 -72 -54 -30',stroke=q['d'],sw=7)
    s.path('M-94 -76Q-90 -92 -74 -98',stroke=q['l'],sw=8)
    s.circle(-14,-62,11,q['d']); s.path(THO,q['a'])
    with clipped(THO): s.path('M48 -90C44 -62 20 -56 -14 -58V-36H54Z',q['d'])
    s.path('M4 -76Q12 -81 22 -80',stroke=q['l'],sw=6)
    if legs:
        leg([(0,-56),(-30,-76),(-44,-3)],q['n']); leg([(14,-52),(8,-32),(4,-3)],q['n'])
        if front=='walk': leg([(28,-54),(52,-50),(50,-3)],q['n'])
def ant_head(q=RED,sleep=False,look=(4,2)):
    s.path('M60 -126C58 -146 66 -158 84 -160',stroke=q['f'],sw=7); s.circle(88,-160,8,q['t']); s.path('M80 -128C82 -150 96 -160 116 -154',stroke=q['n'],sw=7); s.circle(120,-152,8,q['t'])
    s.path(HEAD,q['a'])
    with clipped(HEAD): s.path('M112 -130C112 -84 84 -68 36 -72V-50H124V-130Z',q['d'])
    s.path('M45 -98Q46 -116 62 -122',stroke=q['l'],sw=8)
    if sleep: s.path('M64 -94Q76 -84 88 -94M97 -94Q104 -86 111 -95',stroke=q['e'],sw=6); s.ellipse(92,-74,6,7,q['e'])
    else:
        for x,rx,ry,px in ((76,13,17,look[0]),(103,9,15,look[0]*.7)): s.ellipse(x,-98,rx,ry,'#ffffff'); s.ellipse(x+px,-98+look[1],rx*.62,ry*.66,q['e']); s.circle(x+px-2.5,-103+look[1],rx*.24,'#ffffff')
        s.path('M80 -74Q92 -64 104 -76',stroke=q['e'],sw=5.5)
    s.ellipse(66,-75,8,5.5,q['ck'])
GOLD,GOLDd,GOLDl='#ffd23a','#e79a17','#fff0a6'      # one tunnel away
ORG,ORGd,ORGl='#ff9d3c','#d96a1e','#ffd29a'         # two tunnels away
for k in ('seed','petal','leaf'):                    # far ants: one sample on the back, held by the front legs
    with symbol('far_'+k):
        ant_body('hold'); s.path('M32 -78Q40 -108 24 -128',stroke=RED['f'],sw=10)
        use(k,*{'seed':(-34,-126,1.16,-8),'petal':(-36,-124,1.02,-30),'leaf':(-32,-126,1.12,-10)}[k]); s.path('M26 -78Q22 -106 0 -113',stroke=RED['n'],sw=10); ant_head()
def basket(x,y,items,k=1):
    """a small woven basket, x,y = centre of the rim, 124 wide"""
    with s.at(x,y,k):
        s.ellipse(0,0,62,15,'#8a4a24')
        for n,a,b,r in items: use(n,a,b,.66,r)
        B='M-62 0C-58 40 -44 58 0 58S58 40 62 0C40 18 -40 18 -62 0Z'; s.path(B,'#e59a4c')
        with clipped(B):
            s.path('M66 -4C56 44 20 54 -50 56V66H70Z','#b9662d',opacity=.8)
            for j in range(3): s.path(f'M-70 {12+j*15}Q0 {32+j*15} 70 {12+j*15}',stroke='#8a4a24',sw=4)
            for j in range(7): s.path(f'M{-54+j*18} -4L{-40+j*13.5} 62',stroke='#8a4a24',sw=3.5)
        s.path('M-62 0C-40 18 40 18 62 0',stroke='#ffcb8a',sw=9)
MIX={'A':[('seed',-28,-10,-30),('petal',22,-20,15),('seed',4,-6,20)],'B':[('seed',28,-10,30),('leaf',-20,-16,-150),('seed',-2,-6,-18)],'C':[('leaf',-22,-14,-160),('seed',22,-12,24),('seed',2,-5,-10)]}
for k in 'AB':                                       # near ants: a basket with the mix
    with symbol('near_'+k):
        ant_body('hold'); s.path('M34 -78Q52 -116 40 -146',stroke=RED['f'],sw=10); basket(-6,-172,MIX[k],1.02); s.path('M24 -80Q12 -110 -14 -126',stroke=RED['n'],sw=10); s.circle(-16,-126,8,RED['n']); ant_head()
with symbol('walker'): ant_body(); ant_head()
with symbol('sleeper'):                              # curled up on the floor
    with s.at(0,34):
        ant_body(q=DIM,legs=False); s.path('M-2 -46Q-20 -32 -34 -36M16 -44Q10 -32 -4 -34M30 -48Q34 -36 48 -36',stroke=DIM['n'],sw=10)
        with s.at(-6,12,1,8): ant_head(DIM,sleep=True)

# ================================================================== the plan of the nest
FL=762                                             # the floor of the new room
rooms=dict(                                        # cx, cy, r, kind, how many tunnels away (0: not asked)
  A=(248,665,113,'seed',1), A1=(102,420,86,'seed',2), A2=(104,892,86,'petal',2),
  B=(1352,665,113,'seed',1), B1=(1500,412,86,'seed',2), B2=(1496,890,86,'leaf',2),
  C=(662,222,87,'leaf',1), C1=(420,216,79,'seed',2), C2=(906,216,79,'seed',2),
  D=(588,914,76,'none',0), E=(262,330,66,'petal',0), F=(1240,920,64,'egg',0), G=(372,944,44,'leaf',0))
U=[(-.60,.84),(0,.87),(.60,.84),(.92,.60),(1.03,.10),(.88,-.48),(.47,-.88),(0,-1.0),(-.47,-.88),(-.88,-.48),(-1.03,.10),(-.92,.60)]
def blob(cx,cy,r,seed):
    q=random.Random(seed); return smooth([(cx+r*x*(1+q.uniform(-.03,.03)),cy+r*y*(1+(q.uniform(-.03,.03) if y<.8 else 0))) for x,y in U],True)
shape={k:blob(*v[:3],k) for k,v in rooms.items()}
NEW=f'M500 {FL}C470 {FL} 461 738 463 706C468 552 502 440 602 374C684 320 896 312 992 362C1104 424 1138 560 1141 704C1142 740 1132 {FL} 1104 {FL}Z'
def tun(a,b,c1=None,c2=None):
    c1=c1 or a; c2=c2 or b; return f'M{a[0]} {a[1]}C{c1[0]} {c1[1]} {c2[0]} {c2[1]} {b[0]} {b[1]}'
NW,FW,DW=106,90,56                                 # tunnel widths: near, far, not asked
NY=FL-NW/2
near=[tun((290,NY),(560,NY)),tun((1310,NY),(1040,NY)),tun((662,250),(662,430))]
far=[tun((102,420),(248,665),(110,545),(182,556)),tun((104,892),(248,665),(112,772),(174,750)),
     tun((1500,412),(1352,665),(1492,540),(1418,556)),tun((1496,890),(1352,665),(1488,772),(1426,750)),
     tun((420,228),(662,228),(510,250),(580,216)),tun((906,226),(662,230),(820,208),(750,250))]
dark=[tun((262,330),(560,490),(360,430),(430,420)),tun((588,914),(604,740)),                                  # the two tunnels of the new room that nobody uses
      tun((262,330),(102,420),(200,360),(170,410)),tun((588,914),(372,944),(510,958),(450,932)),tun((372,944),(104,892),(290,974),(210,952)),
      tun((588,914),(1240,920),(760,966),(1050,966)),tun((1240,920),(1496,890),(1330,964),(1410,938)),tun((906,214),(1500,412),(1120,130),(1380,160)),
      tun((248,665),(-60,652),(160,692),(60,642)),tun((1352,665),(1660,642),(1430,692),(1540,632)),tun((262,330),(206,110),(212,250),(212,190))]

# ================================================================== earth
s.rect(-2,-2,1604,1004,s.grad('#2b63e0','#1c47b8','#17399c','#1b46b4','#2f68e2'))
for a in range(4):                                 # layers of soil
    y=300+a*190; P=[(x,y+26*sin(x/210+a*1.7)+a*4) for x in range(-40,1700,120)]
    s.path(smooth(P)+'V1010H-40Z',('#1a43ae','#1b47b8','#1f4fc6','#2d64de')[a],opacity=.55)
# light of the rooms and tunnels that were asked, falling on the blue soil
LUM=fade('#7ab8ff',.9,.55)
for x,y,rx,ry in [(v[0],v[1],v[2]*1.8,v[2]*1.75) for v in rooms.values() if v[4]]+[(415,706,190,140),(1190,706,190,140),(545,230,150,130),(780,230,150,130),(145,545,130,130),(150,775,130,130),(1455,540,130,130),(1450,775,130,130)]: s.ellipse(x,y,rx,ry,LUM)
s.ellipse(800,570,540,410,fade('#8cc4ff',.95,.6))

# stones and a few lost things, kept away from rooms, tunnels and words
walls=[(bezt(d,j/24)[:2],FW/2+12) for d in far for j in range(25)]+[(bezt(d,j/24)[:2],NW/2+12) for d in near for j in range(25)]+[(bezt(d,j/24)[:2],DW/2+10) for d in dark for j in range(25)]+[((v[0],v[1]),v[2]+14) for v in rooms.values()]
boxes=[(440,310,720,480),(600,770,120,130),(1036,215,390,320),(180,800,340,110),(700,770,330,200),(1060,835,110,80),(330,560,90,60),(0,0,1600,190)]
def free(x,y,r): return all(math.hypot(x-a,y-b)>q+r for (a,b),q in walls) and not any(a-r<x<a+w+r and b-r<y<b+h+r for a,b,w,h in boxes)
stones=[]
for _ in range(6000):
    r=R.choice((6,8,11,15,20,27)); x,y=R.uniform(0,1600),R.uniform(140,1000)
    if len(stones)<34 and free(x,y,r) and all(math.hypot(x-a,y-b)>r+q+26 for a,b,q in stones): stones.append((x,y,r))
for x,y,r in stones:
    w=[R.uniform(.86,1.1) for _ in range(7)]; P=[(x+r*1.18*w[j]*cos(j*math.pi/3.5),y+r*.84*w[j]*sin(j*math.pi/3.5)) for j in range(7)]
    s.path(smooth(P,True),'#1a3d9f'); s.path(smooth([(x+(a-x)*.9-r*.07,y+(b-y)*.86-r*.11) for a,b in P],True),'#3f74e4'); s.path(smooth([(x-r*.2+(a-x)*.5,y-r*.28+(b-y)*.42) for a,b in P],True),'#6a9af6')
with s.at(1112,872,1,-24):                         # a key somebody lost long ago
    for dx,dy,q in ((4,6,'#1a3d9f'),(0,0,'#5f92f5')):
        with s.at(dx,dy): s.circle(-34,0,17,'none',stroke=q,sw=10); s.path('M-17 0H42M26 0V17M40 0V14',stroke=q,sw=10)
    s.path('M-46 -8a14 14 0 0 1 10 -6',stroke='#a9c8ff',sw=4)
with s.at(398,592,1,12): s.circle(3,5,17,'#1a3d9f'); s.circle(0,0,17,'#5f92f5'); s.circle(0,0,11,'#4479e8'); [s.circle(a,b,2.6,'#1a3d9f') for a,b in ((-4,-4),(4,-4),(-4,4),(4,4))]

# rims, then holes, then light: three passes, so that every tunnel opens into its rooms
RIM,RIMd='#b9d6ff','#3f78ea'
for d in dark: s.path(d,stroke=RIMd,sw=DW+12)
for k,v in rooms.items():
    if not v[4]: s.path(shape[k],RIMd,RIMd,12)
for d in dark: s.path(d,stroke='#0e2670',sw=DW); s.raw('<g transform="translate(3 5)">'); s.path(d,stroke='#143289',sw=DW-9); s.raw('</g>')
for d,w in [(d,FW) for d in far]+[(d,NW) for d in near]: s.path(d,stroke=RIM,sw=w+15)
for k,v in rooms.items():
    if v[4]: s.path(shape[k],RIM,RIM,15)
s.path(NEW,RIM,RIM,15)
for d in far: s.path(d,stroke=ORGd,sw=FW)
for d in near: s.path(d,stroke=GOLDd,sw=NW)
for k,v in rooms.items(): s.path(shape[k],{'seed':'#d98212','petal':'#d8447f','leaf':'#16875f'}[v[3]] if v[4] else '#0e2670')
s.path(NEW,'#e2a94e')
for d in far: s.raw('<g transform="translate(3 5)">'); s.path(d,stroke=ORG,sw=FW-10); s.path(d,stroke=ORGl,sw=FW-56,opacity=.5); s.raw('</g>')
for d in near: s.raw('<g transform="translate(3 6)">'); s.path(d,stroke=GOLD,sw=NW-12); s.path(d,stroke=GOLDl,sw=NW-60,opacity=.7); s.raw('</g>')
FLOOR,FLOORl='#efb552','#fff0b4'
for x0,x1 in ((270,520),(1080,1330)): s.rect(x0,FL-34,x1-x0,34,FLOOR); s.rect(x0,FL-34,x1-x0,7,FLOORl)     # one level floor, from room to room
WALL={'seed':('#fff3b0','#ffb833'),'petal':('#ffeaf3','#ff9cc6'),'leaf':('#e2ffea','#55dba6')}
def heap(kind,cx,fl,w,h,sfx='',k=.44):
    """a pile standing on fl, back rows first"""
    q=random.Random(f'{kind}{cx}'); pts=[]; rows=max(2,round(h/(k*38)))
    for j in range(rows):
        y=fl-h*(1-(j+.55)/rows); half=w/2*math.sqrt((j+.7)/rows); m=max(1,round(2*half/(k*64)))
        pts+=[(cx-half+2*half*(i+.5)/m+q.uniform(-4,4),y+q.uniform(-3,3)) for i in range(m)]
    s.path(f'M{f1(cx-w*.40)} {f1(fl)}C{f1(cx-w*.34)} {f1(fl-h*.6)} {f1(cx-w*.14)} {f1(fl-h*.86)} {f1(cx)} {f1(fl-h*.86)}S{f1(cx+w*.34)} {f1(fl-h*.6)} {f1(cx+w*.40)} {f1(fl)}Z',{'seed':'#241a4c','petal':'#c22d74','leaf':'#0f7a55'}.get(kind) if not sfx else '#1d49b4')
    for x,y in pts: use(kind+sfx,x,y,k*q.uniform(.94,1.12),(q.uniform(-34,34) if kind=='petal' else q.choice((0,180))+q.uniform(-30,30)))
for k,(x,y,r,kind,lit) in rooms.items():
    a,b=WALL[kind] if lit else ('#2453c4','#183c9c')
    with clipped(shape[k]):
        s.raw('<g transform="translate(7 9)">'); s.path(shape[k],s.rgrad(a,b,cx=.45,cy=.42,r=.62)); s.raw('</g>')
        s.rect(x-r*1.2,FL-34 if k in 'AB' else y+r*.62,r*2.4,r*.5,FLOOR if k in 'AB' else darken(b,.13) if lit else '#13318a')
        if k in 'AB': s.rect(x-r*1.2,FL-34,r*2.4,7,FLOORl)
        if kind!='none' and k not in 'AB': heap(kind,x+(10 if k=='A' else -10 if k=='B' else 0),FL-10 if k in 'AB' else y+r*.80,r*(1.22 if r>100 else 1.36),r*.82,'' if lit else 'D',.60 if r>100 else .54 if r>70 else .44)
use('sleeper',588,972,.52)                          # nobody asked this one
s.path('M640 896h13l-13 15h13M657 868h17l-17 20h17M676 834h21l-21 25h21',stroke='#8db4ff',sw=5.5)

# ================================================================== the new room: bare walls, marks of digging, one seed on the floor
with clipped(NEW):
    s.raw('<g transform="translate(9 11)">'); s.path(NEW,s.rgrad('#fffdf0','#fff0c0','#ffd884',cx=.48,cy=.45,r=.62)); s.raw('</g>')
    for x,y,a in ((560,474,-40),(530,560,-26),(716,404,-8),(1040,516,36),(1084,600,24),(918,388,16)):   # marks of digging
        for j in range(3):
            with s.at(x+j*19*cos(rad(a)),y+j*19*sin(rad(a))+j%2*8,1,a+R.uniform(-8,8)): s.path('M-6 -13C5 -9 5 9 -6 13C0 6 0 -6 -6 -13Z','#f8d58c')
s.rect(250,FL-34,1100,34,FLOOR); s.rect(250,FL-34,1100,7,FLOORl)      # one unbroken floor, from room to room
for _ in range(26): x=R.uniform(470,1130); s.ellipse(x,R.uniform(FL-22,FL-5),R.uniform(3,7),R.uniform(2,4),'#d6943a')
for k,dx in (('A',10),('B',-10)): heap('seed',rooms[k][0]+dx,FL-10,113*1.22,113*.82,'',.60)
FY=FL-18                                            # where feet stand
def chev(x,y,d,k=1,col='#fffbe6'):
    with s.at(x,y,k,0,d<0): s.path('M-36 -17L-19 0L-36 17M-9 -17L8 0L-9 17M18 -17L35 0L18 17',stroke=col,sw=10)
chev(410,690,1); chev(1192,690,-1)

# ================================================================== the third basket comes down on a rope: a small lift in the shaft
s.path('M655 384V508L626 536M655 508L684 536',stroke='#8a4a24',sw=5.5); basket(655,538,MIX['C'],.58)
s.rect(604,371,118,13,'#8a4a24',r=5); s.rect(604,368,118,11,'#d9843f',r=5); s.circle(655,389,14,'#5a3520'); s.circle(655,389,8.5,'#ffd23a')
use('walker',664,369,.46)

# ================================================================== who is in the new room
CX,CS=816,228; CY=FY-.825*CS
BWL='M-98 0C-92 52 -58 82 0 82S92 52 98 0C60 20 -60 20 -98 0Z'
with symbol('bowl'):                                # x,y = middle of the rim; 196 wide
    s.ellipse(0,0,98,24,'#6e3a20')
    for n,a,b,r,k in (('leaf',-66,-30,-122,.86),('petal',-32,-42,-8,.84),('seed',-58,-10,-30,.86),('seed',46,-13,26,.86),('seed',10,-22,-10,.88),('seed',-26,-12,14,.86),('seed',-46,3,8,.86),('seed',44,4,-8,.86),('seed',0,6,4,.9)): use(n,a,b,k,r)
    s.path(BWL,'#d9843f')
    with clipped(BWL): s.path('M104 -6C96 60 30 74 -84 62V90H110Z','#a9562a',opacity=.85); s.path('M-90 26C-40 48 40 48 92 26',stroke='#ffd23a',sw=9); s.path('M-90 26C-40 48 40 48 92 26',stroke='#ef4d5c',sw=9,dash='12 14',cap='butt')
    s.path('M-98 0C-60 20 60 20 98 0',stroke='#ffc284',sw=11)
s.ellipse(544,FY+3,84,9,'#cf9238'); s.ellipse(1066,FY+3,84,9,'#cf9238'); s.ellipse(CX,FY+4,128,11,'#cf9238'); s.ellipse(956,FY+7,34,6,'#cf9238')
use('seed',955,FY-6,.76,-8)
use('near_A',540,FY,.77); use('near_B',1066,FY,.77,0,True)

# Chip, with springy feelers so as to fit in
MINT=c.d
s.chip(CX,CY,CS,arms=False,mood='joy',color=MINT,shoes='#ff5d5d',shadow=False,look=(5,-5))
def spring(x,y,lean,h=46):
    d=f'M{x} {y}'; n=5
    for j in range(n):
        a0=y-h*j/n; b0=y-h*(j+1)/n; xa,xb=x+lean*j/n,x+lean*(j+1)/n; d+=f'C{f1(xa+17)} {f1(a0-1)} {f1(xb+17)} {f1(b0+3)} {f1(xb)} {f1(b0+4)}S{f1(xb-13)} {f1(b0+7)} {f1(xb)} {f1(b0)}'
    s.path(d,stroke='#5a4aa8',sw=5); X,Y=x+lean,y-h-12; s.circle(X,Y,17,'#ff5d5d'); s.path(f'M{f1(X+16)} {f1(Y-4)}A17 17 0 0 1 {f1(X-13)} {f1(Y+11)}Q{f1(X+8)} {f1(Y+11)} {f1(X+16)} {f1(Y-4)}Z','#b92345'); s.circle(X-6,Y-6,4.8,'#ffd0c8')
spring(CX-46,CY-122,-14); spring(CX+46,CY-122,14)
s.path(f'M{CX-113} {CY-66}C{CX-104} {CY-136} {CX+104} {CY-136} {CX+113} {CY-66}',stroke='#b92345',sw=15); s.path(f'M{CX-113} {CY-68}C{CX-104} {CY-138} {CX+104} {CY-138} {CX+113} {CY-68}',stroke='#ff5d5d',sw=9)
s.arm(CX+111,CY+20,CX+206,CY+8,CX+172,CY-86,CS,MINT)                                                           # right arm up with a seed, left arm around the bowl
use('seed',CX+180,CY-124,1.22,-62); s.glove(CX+172,CY-86,CS)
use('bowl',CX-68,CY+106,1)
s.arm(CX-111,CY+22,CX-196,CY+50,CX-150,CY+146,CS,MINT); s.glove(CX-148,CY+146,CS)

# ================================================================== far ants, one sample each
for d,t_,kind in zip(far,(.47,.42,.47,.42,.52,.50),('seed','petal','seed','leaf','seed','seed')):
    x,y,dx,dy=bezt(d,t_); a=math.degrees(math.atan2(dy,dx)); fl=dx<0
    if fl: a=(a+360)%360-180
    use('far_'+kind,x-sin(rad(a))*(FW/2-6),y+cos(rad(a))*(FW/2-6),.50,a,fl)

# ================================================================== the meadow on top of the hill
gy=lambda x: 88+74*((x-800)/800)**2+5*sin(x/90)
G1,G2,G3=c.d,'#149c80','#7ff0c4'
top=[(x,gy(x)) for x in range(-40,1681,40)]; sky='M-10 -10H1610V'+f1(gy(1610))+''.join(f'L{f1(x)} {f1(y)}' for x,y in reversed(top))+'V-10Z'
s.path(sky,s.grad('#5bb6ff','#c9eeff'))
with clipped(sky):
    s.circle(1176,48,122,'#ffffff',opacity=.28); s.circle(1176,48,86,'#ffffff',opacity=.42); s.circle(1176,48,54,'#ffd83d')
    for x,w in ((560,250),(935,210),(1345,230),(360,170)): s.cloud(x,gy(x)+22,w,shade=False)
# flowers: where seeds, petals and leaves come from
def stalk(x,y,x2,y2,col=G2): s.path(f'M{x} {y}Q{x} {(y+y2)/2} {x2} {y2}',stroke=col,sw=8)
PT='M0 0C-15 -12 -15 -34 0 -46C15 -34 15 -12 0 0Z'
with symbol('sunfl'):                                # radius about 60
    for q,off,l in (('#f09a12',11.25,1.0),('#ffd23a',0,.94)):
        s.raw(f'<g fill="{q}">'+''.join(f'<path d="{PT}" transform="rotate({f1(a*22.5+off)}) translate(0 -16) scale({l})"/>' for a in range(16))+'</g>')
    s.circle(0,0,30,'#8a4a24'); s.circle(2,3,26,'#5a2d1a'); s.raw('<g fill="#c98246">'+''.join(f'<circle cx="{f1(q*cos(a*2.4))}" cy="{f1(q*sin(a*2.4))}" r="2.6"/>' for a in range(1,34) for q in (4.0*math.sqrt(a),))+'</g>')
with symbol('pinkf'):                                # five petals, radius about 40
    for a in range(5):
        with s.at(0,0,1,a*72): use('petal',0,-30,.62)
    s.circle(0,0,12,'#ffd23a'); s.path('M11 -2A12 12 0 0 1 -9 8Q6 8 11 -2Z','#e79a17')
for x,y,k,n in ((70,84,1.02,'sunfl'),(1534,92,1.06,'sunfl'),(1432,96,.74,'sunfl')): stalk(x,gy(x)+20,x+4,y); use(n,x+4,y,k,8)
for x,y,k in ((140,98,.80),(452,62,.60),(1290,70,.66),(1482,128,.62),(700,58,.46)): stalk(x,gy(x)+20,x-3,y); use('pinkf',x-3,y,k,12)
for x,a,k in ((100,-60,.8),(48,-120,.7),(1500,-125,.8),(1562,-55,.8),(1405,-130,.6),(1460,-50,.6),(165,-50,.55),(432,-125,.5),(1306,-55,.5)): use('leaf',x+28*cos(rad(a)),gy(x)+2+28*sin(rad(a)),k,a)
under=[(x,gy(x)+24+9*abs(sin(x/31))) for x in range(1680,-41,-14)]; bl={G1:'',G2:'',G3:''}
for x in range(-10,1610,8):
    if 170<x<256: continue
    h=R.uniform(16,38); y=gy(x)+8; l=R.uniform(-9,9); q=R.choice((G1,G1,G2,G3)); bl[q]+=f'M{x} {f1(y)}Q{f1(x+l*.2)} {f1(y-h*.6)} {f1(x+l)} {f1(y-h)}Q{f1(x+4+l*.4)} {f1(y-h*.5)} {x+9} {f1(y)}Z'
for q in (G2,G3): s.path(bl[q],q)
s.path('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in top+under)+'Z',G2); s.path('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in top+[(x,y-13) for x,y in under])+'Z',G1); s.path(bl[G1],G1)
# the way in: a crater of blue crumbs, and one ant coming home
s.path('M150 152C168 118 186 92 200 94Q213 104 227 92C242 92 262 118 280 146Z','#2a5bd0'); s.path('M185 186C185 152 188 126 194 112Q213 122 232 110C238 126 240 152 242 186Z','#143289'); s.path('M194 112Q213 122 232 110C235 118 237 126 238 134Q212 146 190 134Z','#0e2670'); s.path('M185 186C185 152 188 126 194 112L200 116C194 140 194 160 195 186Z','#0e2670')
s.path('M132 160C152 128 176 94 197 93C204 97 192 116 188 136L187 162Z','#4a83f0'); s.path('M298 148C276 120 252 92 230 91C223 95 235 114 239 132L241 160Z','#3f74e4')
s.path('M140 152C158 126 178 101 194 97',stroke='#9cc0ff',sw=5); s.path('M233 95C250 98 268 116 284 138',stroke='#8db4ff',sw=5)
for x,y,r,q in ((158,146,7,2),(172,130,5,1),(176,150,8,0),(150,160,6,1),(262,126,6,2),(254,146,8,0),(272,144,5,1),(290,150,7,2),(246,120,4,1),(130,164,5,2),(304,152,4,0)): s.circle(x,y,r,('#2f62d4','#7ba8fb','#5f92f5')[q])
use('walker',366,gy(366)+6,.42,-8,True)

# ================================================================== words
WOOD,WOODd='#f0b266','#b8702f'
s.path('M756 770L760 822M956 770L952 816',stroke='#8a4a24',sw=7)
with s.at(856,846,1,-1.5):
    s.rect(-142,-27,288,70,NIGHT,r=12,opacity=.28); s.rect(-146,-34,292,72,WOODd,r=12); s.rect(-146,-34,292,64,WOOD,r=12); s.path('M-132 -23H-40',stroke='#ffd9a0',sw=6); [s.circle(a,-2,6,'#7a4020') for a in (-128,128)]
    s.label(0,-2,'New room',size=46,color='#3a1a10',weight=800)
def ptag(x,y,t,fill,tip,col=INK,size=36):
    """a tag with a small point toward the thing it names"""
    w=text_w(t,size,700)+44; h=size*1.62; a=math.atan2(tip[1]-y,tip[0]-x); bx=max(x-w/2+h/2,min(x+w/2-h/2,tip[0])); u=(-sin(a)*15,cos(a)*15)
    P=[(bx+u[0],y+u[1]),tip,(bx-u[0],y-u[1])]; s.poly([(p+4,q+7) for p,q in P],NIGHT,opacity=.25); s.rect(x-w/2+3,y-h/2+6,w,h,NIGHT,r=h/2,opacity=.25); s.poly(P,fill,fill,5); s.rect(x-w/2,y-h/2,w,h,fill,r=h/2); s.label(x,y,t,size=size,color=col)
ptag(1262,478,'1 tunnel away',GOLD,(1318,540)); ptag(368,850,'2 tunnels away',ORG,(200,872)); ptag(792,930,'Not asked','#0b1e5c',(676,922),'#b5d0ff',34)
def bubble(x,y,w,h,tx,ty):
    d=f'M{x-w/2+34} {y-h/2}H{x+w/2-34}q34 0 34 34V{y+h/2-34}q0 34 -34 34H{x-w/2+92}Q{x-w/2+50} {y+h/2+34} {tx} {ty}Q{x-w/2+18} {y+h/2+22} {x-w/2+30} {y+h/2}q-30 -4 -30 -34V{y-h/2+34}q0 -34 34 -34Z'
    s.raw('<g transform="translate(6 10)">'); s.path(d,NIGHT,opacity=.26); s.raw('</g>'); s.path(d,'#ffffff')
bubble(1232,300,348,136,1048,430)
s.label(1232,268,'My guess:',size=40,color=INK,weight=600); s.label(1232,326,'a seed store',size=52,color='#c21f45',weight=800)
s.save('/home/user/sky-book/art/yale-ying-1.svg')
