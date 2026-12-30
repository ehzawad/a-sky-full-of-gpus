import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A hill cut open at dusk. Chip lets twelve fireflies (the guesses) out of one jar. They fly to the glow of two crystal piles (the likely answers),
# but never crowd together: four settle round the small pile, eight round the one that is twice as tall.
s=Scene('ut-austin-liu-2','coral-dusk',title='Fireflies spread out over two glowing crystal piles',
 desc='A hill cut open at sunset shows a dark violet cave. At the cave mouth on the left, Chip in a hard hat holds an open jar. Dotted trails lead from the jar to twelve fireflies that all look alike. Four hover round a small pile of glowing crystals and eight hover round a pile twice as tall. They keep an even distance, and small double arrows between neighbors show that they push each other apart.')
c=s.c; INK=c.ink; cos,sin,rad=math.cos,math.sin,math.radians; R=random.Random(4)

# ================================================================ helpers
def bez(p,first='M'):
    """smooth path through points"""
    q=[p[0]]+list(p)+[p[-1]]; d=f'{first}{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(1,len(q)-2):
        a,b,e,g=q[i-1:i+3]; d+=f'C{f1(b[0]+(e[0]-a[0])/6)} {f1(b[1]+(e[1]-a[1])/6)} {f1(e[0]-(g[0]-b[0])/6)} {f1(e[1]-(g[1]-b[1])/6)} {f1(e[0])} {f1(e[1])}'
    return d
def lin(p,first='M'): return first+'L'.join(f'{f1(x)} {f1(y)}' for x,y in p)
def yat(p,x):                       # height of a polyline at x
    for (a,b),(e,g) in zip(p,p[1:]):
        if min(a,e)<=x<=max(a,e) and a!=e: return b+(g-b)*(x-a)/(e-a)
    return p[-1][1]
def agrad(stops,kind='radial',geo='cx=".5" cy=".5" r=".5"'):
    """fading gradient: stops = (offset, colour, opacity)"""
    i=s._id('a'); s.defs.append(f'<{kind}Gradient id="{i}" {geo}>'+''.join(f'<stop offset="{f1(o*100)}%" stop-color="{k}" stop-opacity="{q}"/>' for o,k,q in stops)+f'</{kind}Gradient>'); return f'url(#{i})'

# ================================================================ dusk sky, sun, far hills
s.sky('#2f1766','#7d2c80','#e8506f','#ffa463','#ffc27a'); SX,SY,SR=205,520,196
for r,o in ((330,.13),(262,.18)): s.circle(SX,SY,r,'#ffd98a',opacity=o)
s.circle(SX,SY,SR,s.grad('#ff6f61','#ffa24d','#ffe08a'))
for k in range(52): x,y=R.uniform(10,1590),R.uniform(8,128); s.circle(x,y,R.uniform(1.5,3.4),'#ffffff',opacity=f1(R.uniform(.55,1)))
for x,y,w,q in ((250,150,230,'#c24f86'),(66,268,190,'#d65f84')): s.cloud(x,y,w,color=q,shade=False); s.cloud(x+w*.05,y,w*.72,color=lighten(q,.16),shade=False)
s.path(bez([(-10,640),(70,612),(160,634),(260,606),(350,630),(470,610)])+'V800H-10Z','#c2406f'); s.path(bez([(-10,700),(60,674),(150,692),(250,668),(350,694),(470,680)])+'V800H-10Z','#96306f')

# ================================================================ the hill, cut open
SURF=[(392,336),(372,300),(396,252),(470,206),(600,172),(760,152),(980,138),(1200,130),(1420,136),(1612,156)]
LEDGE=[(-10,744),(80,738),(180,742),(300,740),(436,754)]
def rough(p,step,amp,seed):          # the line p with small rocky bumps
    q=random.Random(seed); out=[]
    for (a,b),(e,g) in zip(p,p[1:]):
        L=math.hypot(e-a,g-b); n=max(1,round(L/step))
        for k in range(n): t=k/n; j=q.uniform(-amp,amp) if k else 0; out.append((a+(e-a)*t-(g-b)/L*j,b+(g-b)*t+(e-a)/L*j))
    return out+[p[-1]]
CEIL=rough([(402,350),(470,330),(560,300),(690,290),(800,262),(960,256),(1100,236),(1260,232),(1400,236),(1512,248),(1572,322),(1574,470),(1560,600),(1566,720),(1528,820),(1470,880)],46,9,3)
FLOOR=rough([(1470,880),(1320,896),(1100,900),(900,902),(720,900),(610,898),(536,892),(488,858),(454,804),(436,754)],52,5,5)
rock=bez(SURF)+'L1612 1010L-10 1010'+bez(LEDGE,'L')+'Z'; cp=s.clip(f'<path d="{rock}"/>')
s.path(rock,'#6d2468'); s.raw(f'<g clip-path="{cp}">'); q=random.Random(12)
edge=lambda y,a: [(x,y+q.uniform(-a,a)+16*sin(x/330+y/90)) for x in range(-30,1690,62)]
for y,h,col in ((214,30,'#d9486f'),(262,16,'#ff8a5c'),(300,58,'#a8326e'),(384,24,'#e8607a'),(430,60,'#8a2b74'),(520,30,'#ff8a5c'),(568,52,'#b8386f'),(650,20,'#e8607a'),(700,62,'#8a2b74'),(788,26,'#ff8a5c'),(836,44,'#c23d74'),(900,130,'#e25670')):
    a=edge(y,7); b=[(x,v+h+q.uniform(-6,6)) for x,v in a]; s.path(lin(a)+lin(b[::-1],'L')+'Z',col); s.path(lin(a),stroke=lighten(col,.24),sw=5)
for k in range(64):                  # stones in the rock
    x,y=q.uniform(-10,1610),q.uniform(190,884); z=q.uniform(8,19); col=q.choice(['#ffb08a','#5a1c62','#ff9d7a','#4f1759','#f0857a'])
    if x<400 and y>784: continue    # room for the fossils
    s.poly([(x-z,y+z*.1),(x-z*.5,y-z*.6),(x+z*.4,y-z*.55),(x+z,y),(x+z*.5,y+z*.55),(x-z*.5,y+z*.5)],col,opacity=.75)
s.raw('</g>')
def grass(p,x0,x1,seed,t0=0,t1=0):   # t0, t1: length over which the turf thins out at its ends
    q=random.Random(seed); top=[]; bot=[]; low=[]; x=x0
    f=lambda x: min(1,(x-x0)/t0 if t0 else 1,(x1-x)/t1 if t1 else 1)
    while x<x1: y=yat(p,x); k=max(.08,f(x)); top.append((x,y-9*k)); low.append((x,y+4*k)); bot+=[(x,y+(15+q.uniform(0,14))*k),(x+13,yat(p,min(x1,x+13))+8*k)]; x+=26
    y=yat(p,x1); e=0 if t1 else 1; top.append((x1,y-9*e)); low.append((x1,y+4*e)); s.path(bez(top)+lin(bot[::-1],'L')+'Z','#17877f'); s.path(bez(top)+bez(low[::-1],'L')+'Z','#2ec4b6'); s.path(bez(top[2 if t0 else 0:-2 if t1 else None]),stroke='#8ff0dc',sw=5)
    for a,b in top[1:-1]:
        if q.random()<.6: h=q.uniform(12,24); s.path(f'M{f1(a-7)} {f1(b+4)}Q{f1(a-6)} {f1(b-h*.6)} {f1(a-12)} {f1(b-h*.8)}Q{f1(a-1)} {f1(b-h*.5)} {f1(a)} {f1(b-2)}Q{f1(a+1)} {f1(b-h*.8)} {f1(a+9)} {f1(b-h)}Q{f1(a+6)} {f1(b-h*.3)} {f1(a+7)} {f1(b+4)}Z','#2ec4b6')
# fossils
def ammonite(x,y,r,rot=0):
    with s.at(x,y,r/50,rot):
        s.circle(3,5,50,NIGHT,opacity=.25); s.circle(0,0,50,'#ffc79a'); s.path('M34 -37A50 50 0 0 1 -37 34A62 62 0 0 0 34 -37Z','#e59a72')
        P=[((50-k*.98)*cos(k*.30),(50-k*.98)*sin(k*.30)) for k in range(0,46)]; s.path(bez(P),stroke='#b4533f',sw=5)
        for k in range(0,42,2): a=k*.30; r1,r0=(50-k*.98)-3,max(3,(50-(k+21)*.98)+3); s.line(r1*cos(a),r1*sin(a),(r0+(r1-r0)*.35)*cos(a+.10),(r0+(r1-r0)*.35)*sin(a+.10),'#cf7458',3.6)
def fishbone(x,y,k,rot=0):
    with s.at(x,y,k,rot):
        s.path('M-46 0H52',stroke='#ffd9b8',sw=7); s.path('M-84 0C-78 -24 -56 -26 -42 -14V14C-56 26 -78 24 -84 0Z','#ffd9b8'); s.circle(-66,-4,5.5,'#8a2b74'); s.poly([(48,0),(80,-24),(72,0),(80,24)],'#ffd9b8')
        for j,h in enumerate((24,27,24,19,13)): X=-28+j*16; s.path(f'M{X} {-h}Q{X+9} {-h*.4} {X+3} 0Q{X+9} {h*.4} {X} {h}',stroke='#ffd9b8',sw=5.5)
ammonite(72,846,44,20); fishbone(300,838,.86,-7)

# ---------------------------------------------------------------- on top of the hill: Chip's camp
for x,h,k,col in ((560,58,'round','#1f9d92'),(612,92,'pine','#17877f'),(664,70,'round','#23ab9d'),(838,82,'pine','#17877f'),(884,60,'pine','#23ab9d'),(1478,76,'round','#1f9d92'),(1536,96,'pine','#17877f'),(1584,70,'pine','#23ab9d')): s.tree(x,yat(SURF,x),h,color=col,kind=k)
tx,ty=1262,yat(SURF,1262)+4
s.poly([(tx-70,ty),(tx-8,ty-84),(tx+74,ty)],'#ffd23f'); s.poly([(tx-8,ty-84),(tx+74,ty),(tx+22,ty)],'#e39a1f'); s.poly([(tx-34,ty),(tx-8,ty-84),(tx+22,ty)],'#7a2f12'); s.poly([(tx-34,ty),(tx-8,ty-84),(tx-10,ty)],'#ff8a5c'); s.line(tx-8,ty-84,tx-8,ty-104,'#ffd9b8',5); s.poly([(tx-8,ty-106),(tx+22,ty-97),(tx-8,ty-88)],'#ff5f7f')
fx=tx+128; fy=yat(SURF,fx)+2; s.circle(fx,fy-24,44,agrad(((0,'#ffe08a',.8),(1,'#ff8a3d',0)))); s.line(fx-20,fy-3,fx+20,fy-9,'#7a3b22',9); s.line(fx-20,fy-9,fx+20,fy-3,'#5a2d1a',9); s.path(f'M{fx-15} {f1(fy-9)}C{fx-24} {f1(fy-28)} {fx-6} {f1(fy-36)} {fx-3} {f1(fy-56)}C{fx+14} {f1(fy-42)} {fx+22} {f1(fy-24)} {fx+14} {f1(fy-9)}Z','#ff7a3d'); s.path(f'M{fx-7} {f1(fy-9)}C{fx-10} {f1(fy-20)} {fx} {f1(fy-26)} {fx+2} {f1(fy-36)}C{fx+10} {f1(fy-26)} {fx+12} {f1(fy-16)} {fx+7} {f1(fy-9)}Z','#ffe14d')
grass(SURF[1:],374,1612,2,t0=70)

# ================================================================ the cave
inner=[(436,754),(404,680),(392,560),(394,440),(402,350)]
cave=lin(CEIL)+lin(FLOOR[1:],'L')+bez(inner,'L')+'Z'; cc=s.clip(f'<path d="{cave}"/>')
s.path(bez([(436,754),(372,700),(338,600),(342,470),(372,372),(402,350)])+bez(inner[::-1],'L')+'Z','#8c2f6c'); s.path(bez([(436,754),(372,700),(338,600),(342,470),(372,372),(402,350)]),stroke='#ffb18a',sw=7)       # far rim of the cave mouth, lit by the sunset
rim=lin([(368,286),(376,310),(388,334)]+CEIL)+lin(FLOOR[1:],'L'); s.raw(f'<g clip-path="{cp}">'); s.path(rim,stroke='#ffb18a',sw=34); s.path(rim,stroke='#4a1458',sw=22); s.raw('</g>')
s.path(cave,s.grad('#1b0e44','#2f1668','#4c2590')); s.raw(f'<g clip-path="{cc}">')
q=random.Random(31)                  # rock faces on the back wall
for x,y,w,h in ((520,330,170,150),(760,300,200,170),(960,290,150,130),(1480,330,170,220),(1540,600,120,240),(470,560,120,200),(880,560,170,190)):
    s.poly([(x-w*.5,y-h*.2),(x-w*.12,y-h*.55),(x+w*.38,y-h*.42),(x+w*.5,y+h*.1),(x+w*.16,y+h*.5),(x-w*.34,y+h*.36)],'#3b1d7c',opacity=.55); s.poly([(x+w*.38,y-h*.42),(x+w*.5,y+h*.1),(x+w*.16,y+h*.5),(x+w*.08,y-h*.02)],'#150a38',opacity=.35)
# the glow follows the curve of likely answers in the paper's own small test: one third of the chance on the left, two thirds on the right
XL,XR,FY=660,1186,884; U=(XR-XL)/4
dens=lambda x: (1/3*math.exp(-((x-XL)/U)**2/2)+2/3*math.exp(-((x-XR)/U)**2/2))/(2/3)
for k,col,o in ((1.20,'#7a4be0',.34),(1.0,'#5f6bf0',.40),(.78,'#38b6e0',.40),(.56,'#5fe9dc',.40)): s.path(f'M340 {FY+50}'+bez([(x,FY+22-530*k*dens(x)) for x in range(340,1621,32)],'L')+f'L1620 {FY+50}Z',col,opacity=o)
s.raw('</g>')
# stalactites and stalagmites
ST=s.grad('#4a1458','#8a3f98','#b264bd'); SD=s.grad('#3a0e48','#5a2168','#74338a'); UT=s.grad('#b264bd','#8a3f98','#4a1458'); UD=s.grad('#74338a','#5a2168','#3a0e48')
def tite(x,w,h,up=False):
    y=yat(FLOOR[::-1],x)+10 if up else yat(CEIL,x)-10; h=-h if up else h
    s.path(f'M{x-w/2} {f1(y)}Q{f1(x-w*.12)} {f1(y+h*.34)} {x} {f1(y+h)}Q{f1(x+w*.12)} {f1(y+h*.34)} {f1(x+w/2)} {f1(y)}Z',UT if up else ST); s.path(f'M{x+w*.04} {f1(y)}Q{f1(x+w*.05)} {f1(y+h*.5)} {x} {f1(y+h)}Q{f1(x+w*.12)} {f1(y+h*.34)} {f1(x+w/2)} {f1(y)}Z',UD if up else SD); s.path(f'M{f1(x-w*.15)} {f1(y+h*.36)}Q{f1(x-w*.10)} {f1(y+h*.48)} {f1(x-w*.06)} {f1(y+h*.64)}',stroke='#cf8fd6',sw=4)
s.raw(f'<g clip-path="{cc}">')
for a in ((486,54,82),(532,40,54),(744,66,92),(794,42,60),(932,58,82),(982,36,54),(1072,44,58)): tite(*a)
for a in ((1494,60,98),(1450,42,58),(492,50,80)): tite(*a,up=True)
s.raw('</g>')
def bat(x,k=1):                      # asleep, upside down
    y=yat(CEIL,x)+4
    with s.at(x,y,k):
        s.path('M-6 -6V8M6 -6V8',stroke='#5b2a7e',sw=5); s.path('M-5 4C-28 14 -28 46 -9 60L0 52L9 60C28 46 28 14 5 4Z','#b767d1'); s.path('M0 4H5C28 14 28 46 9 60L0 52Z','#8a45ad'); s.path('M0 8V50',stroke='#6d3190',sw=4)
        for m in (-1,1): s.poly([(m*4,72),(m*15,66),(m*15,90)],'#b767d1' if m<0 else '#8a45ad')
        s.circle(0,64,16,'#c47ddc'); s.path('M10 51.5A16 16 0 0 1 -6 79A20 20 0 0 0 10 51.5Z','#9a55bd'); s.path('M-10 66q4 -5 8 0M2 66q4 -5 8 0',stroke=NIGHT,sw=3); s.path('M-4 57q4 -4 8 0',stroke=NIGHT,sw=3)
for a in ((598,.80),(646,.88),(692,.78)): bat(*a)

T,A,V,P_='#34d6c6','#55dcf5','#8a78ff','#ff74ab'
def crystal(x,y,w,h,rot,col,tip=.62):
    """one hexagonal crystal; x,y = middle of its foot"""
    L,M,D=lighten(col,.42),col,darken(col,.34); t=w*tip; a,b=-w*.20,w*.24
    with s.at(x,y,1,rot):
        s.poly([(-w/2,6),(-w/2,-h+t),(a,-h+t*1.12),(a,12)],L); s.poly([(a,12),(a,-h+t*1.12),(b,-h+t*1.10),(b,12)],M); s.poly([(b,12),(b,-h+t*1.10),(w/2,-h+t*.92),(w/2,6)],D)
        s.poly([(-w/2,-h+t),(a,-h+t*1.12),(w*.04,-h)],lighten(col,.66)); s.poly([(a,-h+t*1.12),(b,-h+t*1.10),(w*.04,-h)],lighten(col,.24)); s.poly([(b,-h+t*1.10),(w/2,-h+t*.92),(w*.04,-h)],darken(col,.14))
        s.path(f'M{f1(-w*.38)} {f1(-h+t*1.5)}V{f1(-h*.40)}',stroke='#ffffff',sw=f1(max(4,w*.07)),opacity=.85); s.path(f'M{f1(-w*.38)} {f1(-h*.30)}V{f1(-h*.24)}',stroke='#ffffff',sw=f1(max(4,w*.07)),opacity=.85)
def pile(x,y,k,h):
    B=[(-.62,.34,.13,-46,V),(.64,.36,.13,45,T),(-.44,.52,.15,-32,A),(.46,.55,.15,31,P_),(-.25,.78,.17,-17,T),(.27,.80,.17,17,V),(0,1.0,.20,-1,T),(-.36,.36,.13,-22,P_),(.38,.36,.13,22,A),(-.13,.50,.14,-8,A),(.16,.46,.14,9,T),(.02,.26,.11,2,P_)]
    s.raw(f'<g clip-path="{s.clip(chr(60)+chr(39).join(["rect x=","0"," y=","0"," width=","1600"," height=",str(y+9),"/>"]))}">')
    for u,v,w,r,col in B: crystal(x+u*k*.42,y,w*k,v*h,r,col)
    s.raw('</g>')
    q=random.Random(x*7)             # rubble at the foot
    for j in range(15):
        u=-1+2*j/14; X=max(548,x+u*k*.47+q.uniform(-7,7)); z=q.uniform(13,30)*(1.15-.55*abs(u)); g=q.choice(['#6f3bb5','#5a2d9c','#7f49c6']); y0=yat(FLOOR[::-1],X)+3
        s.poly([(X-z*1.1,y0),(X-z*.9,y0-z*.6),(X-z*.25,y0-z*1.12),(X+z*.55,y0-z*.86),(X+z*1.05,y0-z*.3),(X+z*1.15,y0)],g); s.poly([(X-z*.25,y0-z*1.12),(X+z*.55,y0-z*.86),(X+z*1.05,y0-z*.3),(X+z*1.15,y0),(X+z*.35,y0),(X+z*.18,y0-z*.55)],darken(g,.42)); s.path(f'M{f1(X-z*.86)} {f1(y0-z*.58)}L{f1(X-z*.25)} {f1(y0-z*1.06)}',stroke=lighten(g,.35),sw=3.5)
FL=[(XL,584),(XL-138,698),(XL+138,698),(XL,774)]
FR=[(XR,326),(XR-144,434),(XR+144,434),(XR-222,586),(XR,562),(XR+222,586),(XR-114,716),(XR+114,716)]
JX,JY,JR,JK=386,484,40,1.12          # the jar
jp=lambda u,v: (JX+JK*(u*cos(rad(JR))-v*sin(rad(JR))),JY+JK*(u*sin(rad(JR))+v*cos(rad(JR))))
M0=jp(0,-92)
def trail(q,b1,b2):
    s.path(f'M{f1(M0[0])} {f1(M0[1])}C{b1[0]} {b1[1]} {b2[0]} {b2[1]} {q[0]} {q[1]}',stroke='#ffe98a',sw=6.5,dash='0 17',opacity=.85)
for p_ in ((FR[0],(610,412),(960,330)),(FR[2],(620,420),(1010,360)),(FR[1],(620,430),(890,385)),(FR[5],(630,440),(1040,440)),(FR[4],(630,452),(930,460)),(FR[3],(620,464),(840,490)),(FR[7],(610,478),(930,560)),(FR[6],(600,492),(850,580)),(FL[2],(560,470),(720,560)),(FL[0],(545,470),(640,490)),(FL[3],(520,490),(585,610)),(FL[1],(500,480),(530,580))): trail(*p_)
pile(XL,FY,390,212); pile(XR,FY,390,424)

GLOW=agrad(((0,'#fffbd0',.95),(.22,'#ffe95a',.72),(.52,'#ffb13d',.30),(1,'#ff7a5c',0)))
def firefly(x,y,k=1,rot=0):
    s.circle(x,y+20*k,78*k,GLOW)
    with s.at(x,y,k,rot):
        for m in (-1,1):
            with s.at(0,-4,1,m*58): s.path('M0 0C-17 -12 -21 -46 -5 -60C9 -66 20 -48 18 -29C17 -14 9 -4 0 0Z','#f2fdff' if m<0 else '#c5ecf8')
            with s.at(0,4,1,m*94): s.path('M0 0C-10 -8 -12 -30 -2 -40C7 -44 13 -32 12 -19C11 -9 6 -3 0 0Z','#d8f4fd' if m<0 else '#a6d8ec')
        s.path('M-15 2C-19 14 -18 24 -14 30H14C18 24 19 14 15 2Z','#8a4fe0'); s.path('M15 2C19 14 18 24 14 30H2C8 22 9 12 6 2Z','#6334b8')
        s.circle(0,37,21,'#fff27a'); s.circle(-2,35,14,'#fffbd6'); s.path('M14 21.5A21 21 0 0 1 -8 56.5A25 25 0 0 0 14 21.5Z','#ffc928')
        s.path('M-20 7C-22 -8 -12 -16 0 -16C12 -16 22 -8 20 7C12 12 -12 12 -20 7Z','#ff6b5a'); s.path('M20 7C22 -8 12 -16 0 -16C10 -8 12 3 8 10.4C13 10 17 9 20 7Z','#d9435a')
        s.path('M-7 -42Q-10 -57 -20 -58M7 -42Q10 -57 20 -58',stroke='#ff9d7a',sw=4); s.circle(-21,-58,4.5,'#ff9d7a'); s.circle(21,-58,4.5,'#ff9d7a')
        s.circle(0,-28,19,'#8a4fe0'); s.path('M10 -44A19 19 0 0 1 -8 -11A24 24 0 0 0 10 -44Z','#6334b8')
        for m in (-1,1): s.ellipse(m*7.5,-29,6.8,7.8,'#ffffff'); s.circle(m*7.5+1.4,-28,4,NIGHT)
        s.path('M-5 -17Q0 -13 5 -17',stroke='#ffffff',sw=3)
for k,(x,y) in enumerate(FL+FR): firefly(x,y,.92,(-6,5,-4,7)[k%4])
def push(p,q,a=60,dy=6):             # double arrow between two neighbours
    d=math.dist(p,q); ux,uy=(q[0]-p[0])/d,(q[1]-p[1])/d; s.arrow(p[0]+ux*a,p[1]+uy*a+dy,q[0]-ux*a,q[1]-uy*a+dy,'#ffffff',sw=8,both=True,head=19)
for a,b in ((FR[0],FR[2]),(FR[2],FR[5]),(FR[1],FR[3]),(FL[0],FL[1]),(FL[0],FL[2])): push(a,b)

def spark(x,y,z,col='#ffffff'): s.path(f'M{x} {f1(y-z)}Q{f1(x+z*.12)} {f1(y-z*.12)} {f1(x+z)} {y}Q{f1(x+z*.12)} {f1(y+z*.12)} {x} {f1(y+z)}Q{f1(x-z*.12)} {f1(y+z*.12)} {f1(x-z)} {y}Q{f1(x-z*.12)} {f1(y-z*.12)} {x} {f1(y-z)}Z',col)
for a in ((992,694,16),(1390,688,18),(1194,474,16),(1058,580,14),(582,736,14),(772,738,13)): spark(*a)

# ================================================================ ledge, jar and Chip
grass(LEDGE,-8,438,7,t1=60)
def jar():
    with s.at(JX,JY,JK,JR):
        s.path('M-46 -78V-66C-66 -58 -70 -46 -70 -30V52A28 28 0 0 0 -42 80H42A28 28 0 0 0 70 52V-30C70 -46 66 -58 46 -66V-78Z','#c9f2ff',opacity=.42); s.circle(2,12,62,GLOW)
        s.path('M-30 72C-28 40 0 30 34 40C32 64 0 78 -30 72Z','#3fbf6b'); s.path('M-30 72C-8 66 10 56 34 40C32 64 0 78 -30 72Z','#259652'); s.path('M-30 72C-6 64 12 54 30 42',stroke='#a6f0b0',sw=3.5)
        s.path('M-46 -78V-66C-66 -58 -70 -46 -70 -30V52A28 28 0 0 0 -42 80H42A28 28 0 0 0 70 52V-30C70 -46 66 -58 46 -66V-78',stroke='#f2fcff',sw=7); s.ellipse(0,-79,48,11,'#ffffff',opacity=.35); s.path('M-48 -79a48 11 0 1 0 96 0a48 11 0 1 0 -96 0',stroke='#ffffff',sw=6); s.path('M-47 -66q47 14 94 0',stroke='#f2fcff',sw=5)
        s.path('M-54 -26V34',stroke='#ffffff',sw=10); s.path('M-54 50v4',stroke='#ffffff',sw=10); s.path('M56 -20V44',stroke='#ffffff',sw=5,opacity=.6)
def lid(x,y,rot,k=1):                   # a silver screw lid with air holes and a ridged rim, as wide as the mouth of the jar
    with s.at(x,y,k,rot):
        s.path('M-54 -8V13A54 15 0 0 0 54 13V-8Z','#a7b1e4'); s.path('M18 6C34 5 48 0 54 -8V13C52 21 36 27 18 27.6Z','#7a84c6')
        for q in range(12,170,13): e=54*cos(rad(q)); v=15*sin(rad(q)); s.line(e,v-3,e,v+9,'#5f69ae' if q<72 else '#7f8acd',3.2)
        s.ellipse(0,-8,54,15,'#e6ebff'); s.ellipse(0,-7,43,10.6,'#c3ccf3'); s.path('M-43 -7A43 10.6 0 0 1 43 -7A44 13 0 0 0 -43 -7Z','#8f99d6')
        for e,v in ((0,-7),(-24,-7),(24,-7),(-12,-11.4),(12,-11.4),(-12,-2.6),(12,-2.6)): s.ellipse(e,v,4.6,2.4,'#3b2a6e')
CX,CY,CS,LEAN=198,536,250,5; K=CS/200        # leaning in to watch them go
loc=lambda u,v: (CX+K*(u*cos(rad(LEAN))-v*sin(rad(LEAN))),CY+K*(u*sin(rad(LEAN))+v*cos(rad(LEAN))))
hr,hl=jp(74,30),(50,424); a,b=loc(80,22),loc(-80,20)
s.arm(*a,CX+.66*CS,CY+.62*CS,*hr,CS,c.d); s.arm(*b,4,CY+16,*hl,CS,c.d)      # arms first, so that the shoulders sit behind the body
s.chip(CX,CY,CS,pose='stand',mood='wow',color=c.d,shoes=c.b,hat='hardhat',look=(5,-4),arms=False,rotate=LEAN)
x,y=loc(0,-131); s.circle(x,y,17*K,'#8a5a10'); s.circle(x,y,13*K,'#fffbe0'); s.circle(x-4*K,y-4*K,4.5*K,'#ffffff')
jar(); s.glove(*hr,CS); lid(hl[0]+13,hl[1]-27,-14); s.glove(*hl,CS)

# ================================================================ words
for x,t in ((206,'Start: one jar'),(XL,'Likely'),(XR,'Twice as likely')): s.tag(x,950,t,size=42)
s.speech(1470,316,'Keep your\ndistance',tail=(-112,82),size=36,color=INK,pad=24)
s.save('/home/user/sky-book/art/ut-austin-liu-2.svg')
