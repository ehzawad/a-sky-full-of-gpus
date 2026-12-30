import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# One robot, one lump of clay. Pulling up the new vase drags the old bowl out of shape. Chip pours water to test the bowl again: it leaks.
# Two pots were cut out of the same lump (their holes are still there) and baked: locked in the kiln they stay perfect.
s=Scene('ut-austin-stone-1','coral-dusk',title='One lump of clay for every skill',
  desc='In a pottery studio at sunset a teal robot shapes a new vase out of one big lump of orange clay on a wheel. The old bowl in the same lump sags, and the water that Chip pours in to test it runs out. On the right a baked mug and a baked jar stand perfect behind the padlocked glass door of a glowing kiln, and the lump has a mug shaped hole and a jar shaped hole.')
c=s.c; INK=c.ink; R=random.Random(4); cos,sin,rad=math.cos,math.sin,math.radians
TEAL,TEALD,TEALX,TEALL='#2ec4b6','#1b979c','#0f6d7d','#8ff0df'
CLAY,CLL,CLH,CLD,CLX,CLI='#f3813a','#ffac68','#ffd9ad','#cf5a2b','#94351f','#a63f24'
YEL,YELD,YELL='#ffd23f','#e39e1a','#fff0a8'; CREAM='#fff3ea'; CORAL,CORALD='#ff6b5a','#d63f55'
AQUA,AQUAL,AQUAD='#7fe6ff','#e2fbff','#35b6e6'; BLUE,VIO='#3d5bf0','#8b46e0'

# ------------------------------------------------------------------ helpers
def sm(pts,closed=True,k=1/6):
    """smooth curve through points"""
    n=len(pts); g=(lambda i:pts[i%n]) if closed else (lambda i:pts[max(0,min(n-1,i))]); d=f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if closed else n-1):
        a,b,e,f=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(e[0]-a[0])*k)} {f1(b[1]+(e[1]-a[1])*k)} {f1(e[0]-(f[0]-b[0])*k)} {f1(e[1]-(f[1]-b[1])*k)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if closed else '')
@contextlib.contextmanager
def inside(d):
    cp=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def profile(pts):
    """smooth half width as a function of height"""
    ys=[p[0] for p in pts]; ws=[p[1] for p in pts]; n=len(pts); m=[(ws[min(n-1,i+1)]-ws[max(0,i-1)])/(ys[min(n-1,i+1)]-ys[max(0,i-1)]) for i in range(n)]
    def f(y):
        y=max(ys[0],min(ys[-1],y)); i=max(k for k in range(n-1) if ys[k]<=y); h=ys[i+1]-ys[i]; t=(y-ys[i])/h; return (2*t**3-3*t*t+1)*ws[i]+(t**3-2*t*t+t)*h*m[i]+(-2*t**3+3*t*t)*ws[i+1]+(t**3-t*t)*h*m[i+1]
    return f
class Pot:
    """a round pot: middle line cx, profile f(y), from y0 to y1"""
    def __init__(p,cx,pts): p.cx,p.f,p.y0,p.y1=cx,profile(pts),pts[0][0],pts[-1][0]
    def side(p,a,y0,y1,n=26): return [(p.cx+a*p.f(y0+(y1-y0)*i/n),y0+(y1-y0)*i/n) for i in range(n+1)]
    def band(p,a,b,col,y0=None,y1=None,op=None):
        y0=p.y0 if y0 is None else y0; y1=p.y1 if y1 is None else y1; s.poly(p.side(a,y0,y1)+p.side(b,y0,y1)[::-1],col,opacity=op)
    def outline(p): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in p.side(-1,p.y0,p.y1)+p.side(1,p.y0,p.y1)[::-1])+'Z'
    def ring(p,y,a,b,col,sw,flat=.17,op=None):
        h=p.f(y); q=[(p.cx+t*h,y+h*flat*math.sqrt(max(0,1-t*t))) for t in [a+(b-a)*i/12 for i in range(13)]]; s.path(sm(q,False),stroke=col,sw=sw,opacity=op)
def plate(x,y,text,size,w,h,rot=0,fill=CREAM,col=INK,rivets=True):
    """enamel name plate with rivets"""
    with s.at(x,y,1,rot):
        s.rect(-w/2+4,-h/2+8,w,h,NIGHT,r=16,opacity=.35); s.rect(-w/2,-h/2,w,h,'#e9b98f',r=16); s.rect(-w/2,-h/2,w,h-6,fill,r=16)
        for q in ((-1,1) if rivets else ()): s.circle(q*(w/2-17),-3,5.5,'#c98a5e'); s.circle(q*(w/2-17)-1.5,-4.5,2,'#ffffff')
        s.label(0,-3,text,size=size,color=col,weight=800)

# ------------------------------------------------------------------ studio wall, window, light
s.rect(-2,-2,1604,790,s.grad('#6e2468','#a5306f','#d1486f'))
def arch(x,y0,y1,w): return f'M{f1(x-w)} {y1}V{f1(y0+w)}A{f1(w)} {f1(w)} 0 0 1 {f1(x+w)} {f1(y0+w)}V{y1}Z'
WX,WT,WB,WW=168,34,404,140
for q,o in (([(95,130),(225,130),(910,770),(600,770)],.17),([(237,130),(318,130),(1060,770),(742,770)],.14)): s.poly(q,'#ffc27a',opacity=o)
s.path(arch(WX+7,WT-6,WB+4,WW+18),NIGHT,opacity=.25); s.path(arch(WX,WT-18,WB,WW+18),'#ffe0bd'); s.path(f'M{WX+WW+2} {WB}V{WT+WW}A{WW+2} {WW+2} 0 0 0 {WX+60} {WT+18}L{WX+72} {WT-2}A{WW+18} {WW+18} 0 0 1 {WX+WW+18} {WT+WW}V{WB}Z','#e5a98a')
with inside(arch(WX,WT,WB,WW)):
    s.rect(WX-150,WT-4,300,380,s.grad('#ff5f86','#ff8b5e','#ffc65c','#ffe08a')); s.circle(126,236,112,'#fff2b0',opacity=.3); s.circle(126,236,82,'#fff2b0',opacity=.45); s.circle(126,236,54,'#fffbe0')
    for x,y,w,o in ((230,118,150,.85),(70,96,110,.7)): s.cloud(x,y,w,'#ffd9c9',opacity=o,shade=False)
    s.path('M20 330Q80 268 150 306T320 278V420H20Z','#c0417f'); s.path('M20 372Q110 318 190 350T320 330V420H20Z','#7a2b7d')
s.line(WX,WT,WX,WB,'#ffe0bd',11); s.line(WX-WW,205,WX+WW,205,'#ffe0bd',11)
s.rect(8,WB+13,330,12,NIGHT,r=5,opacity=.3); s.rect(-4,WB-4,344,22,'#ffe0bd',r=6); s.rect(-4,WB+10,344,9,'#d99a78',r=4)
def jar(x,y,w,h,col,brush=False):
    """a glass jar of colored glaze; y = foot"""
    if brush:
        for dx,rot,q in ((-10,-12,CORAL),(12,9,BLUE)):
            with s.at(x+dx,y-h*.6,1,rot): s.rect(-4,-86,8,90,'#c98a4a',r=3); s.rect(-6,-94,12,18,'#d9d0f2',r=2); s.path('M-8 -93Q-10 -116 0 -126Q10 -116 8 -93Z',q)
    s.rect(x-w/2,y-h,w,h,mix(col,'#ffffff',.72),r=10); s.rect(x-w/2+4,y-h*.74,w-8,h*.74-4,col,r=8); s.rect(x+w*.22,y-h*.74,w*.28-4,h*.74-4,darken(col,.24),r=7); s.rect(x-w*.36,y-h*.66,7,h*.44,lighten(col,.55),r=3.5)
    if not brush: s.rect(x-w*.42,y-h-12,w*.84,16,'#5b2a7a',r=5); s.rect(x-w*.42,y-h-12,w*.84,6,'#8a55b5',r=3)
    else: s.rect(x-w/2-3,y-h-4,w+6,9,'#ffffff',r=4,opacity=.75)
jar(62,WB-3,62,66,VIO); jar(136,WB-3,66,58,'#2ec4b6',True); jar(216,WB-3,60,72,'#ff5f8f')
# wainscot and floor
s.rect(-2,640,1604,140,'#6d2566'); s.rect(-2,634,1604,12,'#e2688a'); s.rect(-2,646,1604,6,'#4f1a55')
for x in range(30,1600,104): s.rect(x,664,84,92,'#7d2f74',r=7); s.path(f'M{x+6} {750}V{676}a6 6 0 0 1 6 -6h60',stroke='#a04a8c',sw=4)
s.rect(-2,772,1604,232,s.grad('#a85fd0','#7d3fb4')); s.rect(-2,766,1604,12,'#4f1a55')
for k in range(-14,30): x=700+(k*92); s.path(f'M{f1(x)} 778L{f1(700+(x-700)*1.55)} 1002',stroke='#6b339f',sw=4)
for k,(x,y) in enumerate(((60,850),(250,812),(1120,960),(1300,972),(1490,964),(300,966))): s.line(x,y,x+80,y,'#6b339f',4)

# tool rail under the window
s.rect(-4,474,226,18,NIGHT,r=5,opacity=.3); s.rect(-4,466,222,18,'#c98a4a',r=5); s.rect(-4,466,222,6,'#ecb878',r=3)
def hang(x,draw):
    s.circle(x,474,6,'#5b2a7a'); draw(x)
def loop(x): s.rect(x-7,520,14,92,'#ffb84d',r=6); s.rect(x+1,520,6,92,'#d98a2c',r=3); s.path(f'M{x} 480V500',stroke='#5b2a7a',sw=4); s.rect(x-8,498,16,24,'#d9d0f2',r=3); s.path(f'M{x-6} 612C{x-34} 650 {x-20} 676 {x} 676S{x+34} 650 {x+6} 612',stroke='#d9d0f2',sw=7)
def brush(x): s.path(f'M{x} 480V496',stroke='#5b2a7a',sw=4); s.rect(x-7,494,14,86,'#5b7bff',r=6); s.rect(x+1,494,6,86,'#3c55c9',r=3); s.rect(x-13,576,26,24,'#ffe08a',r=3); s.path(f'M{x-14} 599H{x+14}Q{x+16} 636 {x} 656Q{x-16} 636 {x-14} 599Z','#ff8fb0'); s.path(f'M{x+3} 599H{x+14}Q{x+16} 636 {x} 656Q{x+8} 630 {x+3} 599Z','#d95a86')
def wire(x): s.path(f'M{x-16} 520C{x-20} 470 {x+20} 470 {x+16} 540',stroke='#efe6ff',sw=4); s.rect(x-30,512,28,14,'#ffd23f',r=6); s.rect(x+4,534,28,14,'#ffd23f',r=6)
hang(26,loop); hang(92,brush)

# ------------------------------------------------------------------ the results board
BX,BY,BW,BH=672,24,372,272
s.rect(BX+10,BY+15,BW,BH,NIGHT,r=18,opacity=.3); s.rect(BX,BY,BW,BH,'#c9803f',r=18); s.rect(BX,BY,BW,10,'#efb06c',r=6); s.rect(BX+13,BY+13,BW-26,BH-26,CREAM,r=9); s.path(f'M{BX+BW-13} {BY+40}V{BY+BH-22}a9 9 0 0 1 -9 9H{BX+40}C{BX+230} {BY+BH-30} {BX+BW-40} {BY+170} {BX+BW-13} {BY+40}Z','#ffdcc4')
s.label(BX+BW/2,BY+54,'Test again',size=50,color=INK,weight=800)
def mugshape(x,y,k): return f'M{f1(x-38*k)} {f1(y-46*k)}H{f1(x+30*k)}V{f1(y-34*k)}C{f1(x+72*k)} {f1(y-44*k)} {f1(x+72*k)} {f1(y+30*k)} {f1(x+28*k)} {f1(y+18*k)}L{f1(x+26*k)} {f1(y+34*k)}Q{f1(x+25*k)} {f1(y+46*k)} {f1(x+12*k)} {f1(y+46*k)}H{f1(x-20*k)}Q{f1(x-33*k)} {f1(y+46*k)} {f1(x-34*k)} {f1(y+34*k)}Z'
def jarshape(x,y,k): return f'M{f1(x-8*k)} {f1(y-47*k)}a{f1(10*k)} {f1(10*k)} 0 1 1 {f1(16*k)} 0Q{f1(x+36*k)} {f1(y-44*k)} {f1(x+39*k)} {f1(y-24*k)}Q{f1(x+53*k)} {f1(y-6*k)} {f1(x+49*k)} {f1(y+18*k)}Q{f1(x+45*k)} {f1(y+47*k)} {f1(x+22*k)} {f1(y+47*k)}H{f1(x-22*k)}Q{f1(x-45*k)} {f1(y+47*k)} {f1(x-49*k)} {f1(y+18*k)}Q{f1(x-53*k)} {f1(y-6*k)} {f1(x-39*k)} {f1(y-24*k)}Q{f1(x-36*k)} {f1(y-44*k)} {f1(x-8*k)} {f1(y-47*k)}Z'
def mug(x,y,k,col=BLUE):
    """baked mug, y = middle"""
    s.path(f'M{f1(x+28*k)} {f1(y-22*k)}C{f1(x+62*k)} {f1(y-32*k)} {f1(x+62*k)} {f1(y+20*k)} {f1(x+26*k)} {f1(y+8*k)}',stroke=darken(col,.25),sw=13*k); d=f'M{f1(x-38*k)} {f1(y-46*k)}H{f1(x+32*k)}L{f1(x+26*k)} {f1(y+34*k)}Q{f1(x+25*k)} {f1(y+46*k)} {f1(x+12*k)} {f1(y+46*k)}H{f1(x-20*k)}Q{f1(x-33*k)} {f1(y+46*k)} {f1(x-34*k)} {f1(y+34*k)}Z'
    s.path(d,col)
    with inside(d): s.rect(x-50*k,y-12*k,100*k,22*k,YEL); s.path(f'M{f1(x-40*k)} {f1(y-1*k)}l{f1(9*k)} {f1(-8*k)}l{f1(9*k)} {f1(8*k)}l{f1(9*k)} {f1(-8*k)}l{f1(9*k)} {f1(8*k)}l{f1(9*k)} {f1(-8*k)}l{f1(9*k)} {f1(8*k)}l{f1(9*k)} {f1(-8*k)}l{f1(9*k)} {f1(8*k)}',stroke='#ff6b5a',sw=5*k); s.rect(x+10*k,y-50*k,40*k,100*k,NIGHT,opacity=.26); s.rect(x-29*k,y-36*k,8*k,64*k,'#ffffff',r=4*k,opacity=.75)
    s.ellipse(x-3*k,y-46*k,35*k,6*k,lighten(col,.45)); s.ellipse(x-3*k,y-45.5*k,28*k,4*k,darken(col,.5))
def lidjar(x,y,k,col=VIO):
    """baked jar with a lid, y = middle"""
    d=f'M{f1(x-30*k)} {f1(y-28*k)}H{f1(x+30*k)}Q{f1(x+52*k)} {f1(y-6*k)} {f1(x+48*k)} {f1(y+18*k)}Q{f1(x+44*k)} {f1(y+46*k)} {f1(x+22*k)} {f1(y+46*k)}H{f1(x-22*k)}Q{f1(x-44*k)} {f1(y+46*k)} {f1(x-48*k)} {f1(y+18*k)}Q{f1(x-52*k)} {f1(y-6*k)} {f1(x-30*k)} {f1(y-28*k)}Z'; s.path(d,col)
    with inside(d):
        for j,yy in enumerate((-8,14,34)):
            for i in range(-3,4): s.circle(x+(i*20+(10 if j%2 else 0))*k,y+yy*k,5.4*k,'#ffffff' if j%2 else '#ffe08a')
        s.path(f'M{f1(x+20*k)} {f1(y-40*k)}Q{f1(x+34*k)} {f1(y+10*k)} {f1(x+8*k)} {f1(y+50*k)}H{f1(x+60*k)}V{f1(y-40*k)}Z',NIGHT,opacity=.28)
    s.path(f'M{f1(x-38*k)} {f1(y-4*k)}q{f1(4*k)} {f1(-10*k)} {f1(11*k)} {f1(-15*k)}',stroke='#ffffff',sw=6*k,opacity=.8)
    s.path(f'M{f1(x-37*k)} {f1(y-26*k)}Q{f1(x-34*k)} {f1(y-46*k)} {f1(x)} {f1(y-47*k)}T{f1(x+37*k)} {f1(y-26*k)}Z',YEL); s.path(f'M{f1(x+14*k)} {f1(y-45.500*k)}Q{f1(x+34*k)} {f1(y-42*k)} {f1(x+37*k)} {f1(y-26*k)}H{f1(x+20*k)}Q{f1(x+22*k)} {f1(y-38*k)} {f1(x+14*k)} {f1(y-45.500*k)}Z',YELD); s.circle(x,y-52*k,8*k,CORAL)
def bowlicon(x,y,k):
    s.path(f'M{f1(x-52*k)} {f1(y-26*k)}H{f1(x+52*k)}Q{f1(x+48*k)} {f1(y+24*k)} {f1(x+18*k)} {f1(y+34*k)}V{f1(y+44*k)}H{f1(x-18*k)}V{f1(y+34*k)}Q{f1(x-48*k)} {f1(y+24*k)} {f1(x-52*k)} {f1(y-26*k)}Z',CLAY); s.path(f'M{f1(x+18*k)} {f1(y-26*k)}H{f1(x+52*k)}Q{f1(x+48*k)} {f1(y+24*k)} {f1(x+18*k)} {f1(y+34*k)}V{f1(y+44*k)}H{f1(x)}V{f1(y+34*k)}Q{f1(x+22*k)} {f1(y+10*k)} {f1(x+18*k)} {f1(y-26*k)}Z',CLD); s.ellipse(x,y-26*k,52*k,8*k,CLL); s.ellipse(x,y-25*k,43*k,5*k,CLI)
def verdict(x,y,ok):
    q='#17a884' if ok else '#e8325c'; s.circle(x+2,y+4,25,NIGHT,opacity=.22); s.circle(x,y,25,q)
    s.path(f'M{x-11} {y+1}l8 9l15 -18' if ok else f'M{x-9} {y-9}l18 18M{x+9} {y-9}l-18 18',stroke='#ffffff',sw=7.5)
for i in range(3): s.rect(BX+30+i*106,BY+92,100,150,'#ffe2cf' if i<2 else '#ffd0c4',r=12)
mug(BX+80,BY+140,.72); lidjar(BX+186,BY+144,.68); bowlicon(BX+292,BY+146,.76)
for i in range(3): verdict(BX+80+i*106,BY+212,i<2)
for x in (BX+22,BX+BW-22): s.circle(x,BY+22,6,YELD); s.circle(x-2,BY+20,2,'#ffffff')

# ------------------------------------------------------------------ shelf of glazes and the chimney
s.rect(1474,-4,86,330,'#7c5bb8'); s.rect(1530,-4,30,330,'#573a94'); s.rect(1482,-4,10,330,'#b59be6'); s.rect(1462,40,110,20,'#9c7bd8',r=6); s.rect(1462,52,110,8,'#573a94',r=4)
s.rect(1090,216,340,20,NIGHT,r=5,opacity=.3); s.rect(1084,204,340,20,'#c98a4a',r=5); s.rect(1084,204,340,7,'#ecb878',r=3)
for x in (1130,1378): s.path(f'M{x-8} 224h16v34q-16 -4 -16 -34Z','#8f5524')
jar(1124,206,60,82,'#2ec4b6'); jar(1194,206,64,70,YEL,True); jar(1268,206,62,92,CORAL); jar(1340,206,58,76,BLUE);

# ------------------------------------------------------------------ the kiln
KX,KT,KW,KB=1442,240,184,914
face=arch(KX,KT,KB,KW)
s.path(arch(KX+14,KT-4,KB+4,KW+8),NIGHT,opacity=.25); s.path(face,'#7f2850')
with inside(face):
    y=KT-6; j=0
    while y<KB:
        x=KX-KW-40-(j%2)*42
        while x<1620: s.rect(x,y,78,30,R.choice(['#d4566a','#c94c64','#de6670','#cf5168']),r=5); s.rect(x+4,y+3,62,5,'#ef8f8c',r=2.5,opacity=.6); x+=84
        y+=36; j+=1
    s.path(f'M{KX+110} {KT-10}Q{KX+190} {KT+300} {KX+120} {KB}H{KX+240}V{KT-10}Z','#5a1a4e',opacity=.34)
DX,DT,DB,DW=1438,336,770,122
for k in range(13):                 # pale stones around the door
    a0,a1=180+180*k/13+1.2,180+180*(k+1)/13-1.2; r0,r1=DW+20,DW+56; cy=DT+DW; q=lambda r,a:(DX+r*cos(rad(a)),cy+r*sin(rad(a))); s.poly([q(r0,a0),q(r1,a0),q(r1,(a0+a1)/2),q(r1,a1),q(r0,a1)],'#ffbd83' if k%2 else '#ffd2a0' if k<7 else '#f0a06c')
s.path(arch(DX,DT-22,DB+14,DW+22),'#a86a0c'); s.path(arch(DX-2,DT-22,DB+8,DW+20),YEL); s.path(f'M{DX+DW+4} {DB+8}V{DT+DW}A{DW+4} {DW+4} 0 0 0 {DX+70} {DT+18}L{DX+82} {DT}A{DW+20} {DW+20} 0 0 1 {DX+DW+18} {DT+DW}V{DB+8}Z',YELD)
door=arch(DX,DT,DB,DW); s.path(door,s.rgrad('#fffbd0','#ffe169','#ff9d2e','#ea4a2c',cx=.5,cy=.62,r=.72))
with inside(door):
    for x,h,q in ((1328,120,'#ff7a2a'),(1382,96,'#ff8f2e'),(1438,130,'#ff7a2a'),(1494,98,'#ff8f2e'),(1548,128,'#ff7a2a')): s.path(f'M{x-34} {DB+4}C{x-44} {DB-h*.5} {x-8} {DB-h*.6} {x+4} {DB-h}C{x+10} {DB-h*.62} {x+46} {DB-h*.5} {x+34} {DB+4}Z',q)
    for x,h in ((1356,62),(1412,74),(1472,60),(1530,76)): s.path(f'M{x-22} {DB+4}C{x-28} {DB-h*.5} {x-4} {DB-h*.6} {x+2} {DB-h}C{x+6} {DB-h*.6} {x+28} {DB-h*.5} {x+22} {DB+4}Z','#ffe169')
    for y in (556,744): s.rect(DX-DW-4,y,2*DW+8,15,'#8c2a35'); s.rect(DX-DW-4,y,2*DW+8,5,'#d9635a')
mug(DX+2,490,1.42); lidjar(DX+2,678,1.36)
with inside(door): s.poly([(DX-DW,640),(DX-20,330),(DX+30,330),(DX-DW,740)],'#ffffff',opacity=.2); s.poly([(DX+30,790),(DX+140,540),(DX+140,600),(DX+58,790)],'#ffffff',opacity=.16)
def spark(x,y,z,col='#ffffff'): e=z*.26; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col)
for y in (420,690): s.rect(DX+DW-2,y,34,40,'#a86a0c',r=7); s.rect(DX+DW-2,y,30,34,YELL,r=7); s.circle(DX+DW+12,y+17,6,'#a86a0c')
# hasp and padlock
s.rect(DX-DW-46,584,100,34,'#573a94',r=9); s.rect(DX-DW-46,584,100,12,'#9c7bd8',r=6)
lx,ly=DX-DW+8,656
s.path(f'M{lx-27} {ly}V{ly-44}a27 27 0 0 1 54 0V{ly}',stroke='#5b2a7a',sw=22); s.path(f'M{lx-27} {ly}V{ly-44}a27 27 0 0 1 54 0V{ly}',stroke='#e3dafb',sw=14)
s.rect(lx-46,ly-8,96,88,NIGHT,r=18,opacity=.35); s.rect(lx-50,ly-16,100,90,TEAL,r=18); s.path(f'M{lx+50} {ly+6}V{ly+56}a18 18 0 0 1 -18 18H{lx-30}C{lx+10} {ly+70} {lx+40} {ly+50} {lx+50} {ly+6}Z',TEALD); s.path(f'M{lx-38} {ly+14}V{ly+4}a8 8 0 0 1 8 -8h20',stroke=TEALL,sw=7); s.circle(lx,ly+22,12,INK); s.path(f'M{lx-6} {ly+26}h12l5 26h-22Z',INK)
plate(KX-22,848,'Locked and safe',38,310,68,rivets=False)

# ------------------------------------------------------------------ the robot (behind the wheel)
RX,VX=360,398                        # middle of the robot, middle of the vase
torso=f'M{RX-168} 800C{RX-178} 640 {RX-182} 520 {RX-160} 434Q{RX-146} 378 {RX-84} 374H{RX+84}Q{RX+146} 378 {RX+160} 434C{RX+182} 520 {RX+178} 640 {RX+168} 800Z'
s.raw('<g transform="translate(18 12)">'); s.path(torso,NIGHT,opacity=.22); s.raw('</g>')
s.path(torso,TEAL)
with inside(torso):
    s.path(f'M{RX+190} 360V810H{RX+60}C{RX+130} 700 {RX+150} 520 {RX+100} 360Z',TEALD); s.path(f'M{RX-150} 476C{RX-146} 436 {RX-130} 404 {RX-90} 398',stroke=TEALL,sw=11)
    apron=f'M{RX-96} 412Q{RX} 434 {RX+96} 412L{RX+122} 560Q{RX+160} 640 {RX+166} 810H{RX-166}Q{RX-160} 640 {RX-122} 560Z'; s.path(apron,VIO); s.path(f'M{RX+30} 424Q{RX+66} 422 {RX+96} 412L{RX+122} 560Q{RX+160} 640 {RX+166} 810H{RX+70}C{RX+90} 660 {RX+80} 520 {RX+30} 424Z','#6a2fc0'); s.path(f'M{RX-92} 427Q{RX} 449 {RX+92} 427',stroke='#c79bff',sw=6,dash='13 11')
with inside(torso): s.path(f'M{RX-90} 420L{RX-58} 350M{RX+90} 420L{RX+58} 350',stroke='#6a2fc0',sw=20)
def tube(d,sw,col=TEAL,dk=TEALX): s.path(d,stroke=dk,sw=sw+7); s.path(d,stroke=col,sw=sw)
HANDS=((VX-132,500),(VX+132,500)); ELB=((102,586),(624,548))
for sx,ha,el in ((-1,HANDS[0],ELB[0]),(1,HANDS[1],ELB[1])):
    sh=(RX+sx*150,438)
    tube(f'M{sh[0]} {sh[1]}Q{sh[0]+sx*66} {sh[1]+16} {el[0]} {el[1]}',52,TEAL if sx<0 else TEALD)
    tube(f'M{el[0]} {el[1]}Q{el[0]-sx*22} {el[1]-46} {ha[0]+sx*28} {ha[1]+20}',46,'#4fd9cb')
    s.circle(el[0]+3,el[1]+5,37,TEALX); s.circle(el[0],el[1],35,YEL); s.circle(el[0],el[1],16,YELD); s.path(f'M{el[0]-22} {el[1]-8}a24 24 0 0 1 16 -15',stroke=YELL,sw=6)
    s.circle(sh[0]+2,sh[1]+4,42,TEALX); s.circle(sh[0],sh[1],40,TEAL if sx<0 else TEALD); s.path(f'M{sh[0]-26} {sh[1]-8}a28 28 0 0 1 18 -18',stroke=TEALL,sw=7)

# head, tipped toward the vase
s.rect(RX-42,300,84,74,TEALX,r=10); s.rect(RX-42,322,84,10,TEAL); s.rect(RX-42,344,84,10,TEAL)
with s.at(RX-4,202,1,5):
    s.path('M6 -112C-2 -132 20 -138 12 -156',stroke='#5b2a7a',sw=9); s.circle(12,-162,18,YEL); s.circle(6,-168,6,'#ffffff')
    for sx in (-1,1): s.rect(sx*156-22,-26,44,82,YEL if sx<0 else YELD,r=16); s.rect(sx*156-22,6,44,9,YELD if sx<0 else '#b87a10')
    hd='M-150 30C-156 -84 -90 -118 0 -118S156 -84 150 30C148 102 96 124 0 124S-148 102 -150 30Z'; s.path(hd,TEAL)
    with inside(hd):
        s.path('M160 -90V140H-90C60 120 130 30 112 -100Z',TEALD); s.path('M-134 24V-6',stroke=TEALL,sw=11)
        s.path('M-170 -140H170V-40Q0 -92 -170 -40Z',CORAL); s.path('M60 -140H170V-40Q130 -58 92 -66Z',CORALD)
        for dx,dy in ((-112,-76),(-76,-98),(-52,-72),(-22,-102),(4,-78),(36,-100),(62,-76),(94,-92),(118,-64),(-134,-54)): s.circle(dx,dy,8,CREAM)
        s.path('M-170 -37Q0 -89 170 -37',stroke=TEALX,sw=6)
    with s.at(142,-62): s.path('M4 -4C34 -34 62 -40 86 -34C76 -24 74 -12 78 -2C54 -4 34 0 4 8Z',CORAL); s.path('M4 2C30 6 58 22 70 44C56 42 46 46 38 54C32 32 20 16 0 8Z',CORALD); s.circle(4,2,17,CORAL); s.path('M-6 -4a12 12 0 0 1 9 -7',stroke='#ffc0b0',sw=5)
    for sx in (-1,1):
        ex,ey=sx*56,6; s.circle(ex+3,ey+5,55,TEALX); s.circle(ex,ey,54,YEL if sx<0 else YELD); s.circle(ex,ey,43,'#ffffff'); s.circle(ex+3,ey+17,23,NIGHT); s.circle(ex-5,ey+8,8,'#ffffff'); s.circle(ex+11,ey+25,4,'#ffffff')
        y=-17; w=math.sqrt(43.5**2-y*y); s.path(f'M{f1(ex-w)} {ey+y}A43.500 43.500 0 0 1 {f1(ex+w)} {ey+y}Q{ex} {ey+y-6} {f1(ex-w)} {ey+y}Z',TEALD if sx<0 else '#16848c'); s.path(f'M{f1(ex-w)} {ey+y}Q{ex} {ey+y-6} {f1(ex+w)} {ey+y}',stroke=TEALX,sw=5)
    s.path('M-46 74Q0 106 48 70',stroke=INK,sw=9); s.path('M10 89Q34 83 44 75Q58 99 38 107Q16 111 10 89Z','#ff8fa8'); s.path('M28 87l6 12',stroke='#e05a80',sw=4)
    for sx in (-1,1): s.ellipse(sx*106,68,20,11,'#ff9da6')

# ------------------------------------------------------------------ wheel
WHX,WHY=600,772
s.ellipse(WHX+26,966,440,30,NIGHT,opacity=.34)
drum=f'M{WHX-424} 786C{WHX-424} 850 {WHX-406} 900 {WHX-392} 932A392 44 0 0 0 {WHX+392} 932C{WHX+406} 900 {WHX+424} 850 {WHX+424} 786Z'
s.path(drum,'#5f2fb0')
with inside(drum):
    s.path(f'M{WHX+440} 780V1000H{WHX+150}C{WHX+300} 930 {WHX+330} 860 {WHX+340} 780Z','#43207f'); s.path(f'M{WHX-392} 800C{WHX-388} 860 {WHX-376} 900 {WHX-362} 930',stroke='#a67be8',sw=12)
    s.path(f'M{WHX-420} 922A420 44 0 0 0 {WHX+420} 922',stroke=YEL,sw=13); s.path(f'M{WHX-420} 933A420 44 0 0 0 {WHX+420} 933',stroke=YELD,sw=8)
s.ellipse(WHX,WHY+12,430,66,'#7f4ad0'); s.ellipse(WHX,WHY+8,430,64,'#a87bf0'); s.ellipse(WHX,WHY+8,408,56,'#4a2590')
s.ellipse(WHX,WHY+10,390,52,'#9b89cf'); s.ellipse(WHX,WHY,390,50,'#e6dcff'); s.ellipse(WHX,WHY,368,44,'#cbbcf5')

# ------------------------------------------------------------------ THE LUMP: vase, mound with two holes, old bowl
V=Pot(VX,[(418,90),(426,82),(442,61),(461,55),(484,66),(514,99),(550,130),(586,140),(619,131),(648,111),(674,100),(700,106)])
s.path(V.outline(),CLAY); V.band(.34,1.0,CLD); V.band(.80,1.0,'#b04a26'); V.band(-.86,-.60,CLL,434,668); V.band(-.80,-.70,CLH,526,616)
for y,a,b,q in ((532,-.95,.3,CLL),(546,-.2,.96,'#b04a26'),(642,-.96,.2,CLD),(656,-.4,.96,'#b04a26')): V.ring(y,a,b,q,5)
s.ellipse(VX,420,93,17,CLL); s.ellipse(VX+2,422,78,12.5,'#7f2c1c'); s.path(f'M{VX-76} 423a78 12.5 0 0 1 88 -13.500',stroke=CLI,sw=5)
s.ellipse(WHX+20,WHY+20,384,46,'#7a63bd',opacity=.6)
foot=[(470,680),(398,688),(326,680)]
mound=sm([(236,786),(226,752),(238,712),(262,684),(294,664)]+foot[::-1]+[(502,664),(560,668),(640,664),(740,652),(850,648),(930,668),(968,706),(980,752),(966,790),(890,812),(770,824),(620,830),(470,826),(330,812)])
s.path(mound,CLAY)
with inside(mound):
    s.path(sm([(1000,640),(1000,840),(420,846),(560,812),(740,806),(850,778),(910,728),(925,660)]),CLD)
    s.path(sm([(476,672),(560,682),(610,700),(560,716),(470,706),(420,694)]),CLD)                    # shade of the vase
    s.path(sm([(200,752),(216,700),(246,664),(296,640),(320,688),(286,716),(262,756),(274,812),(214,812)]),CLL)
    for d,q,w in (('M252 764Q392 830 620 818T960 758',CLD,7),('M276 734Q340 764 440 772',CLD,6),('M296 710Q360 738 452 744',CLL,6),('M812 790Q900 772 940 736','#b04a26',6)): s.path(d,stroke=q,sw=w)
s.path('M306 670Q398 702 490 670',stroke=CLD,sw=6); s.path('M304 680Q398 713 486 683',stroke=CLL,sw=5)
# clay dragged away from the bowl toward the vase
for d,q,w in (('M770 676C710 700 630 672 520 700',CLD,9),('M790 694C710 724 640 690 540 712',CLL,7),('M740 660C680 680 620 664 530 684',CLH,5)): s.path(d,stroke=q,sw=w)
def hole(d):
    """a clean hole where a pot was cut out of the lump"""
    s.raw('<g transform="translate(5 6)">'); s.path(d,CLH); s.raw('</g>'); s.path(d,'#6e2418')
    with inside(d): s.raw('<g transform="translate(9 11)">'); s.path(d,CLI); s.raw('</g>')
hole(mugshape(552,762,1.12)); hole(jarshape(700,764,1.12)); s.path('M664 740Q702 750 742 740',stroke='#6e2418',sw=6)

# the old bowl: the left side still stands, the right side has slumped over the edge of the lump
sq=lambda P: [(x if x<880 else 880+(x-880)*.84,y) for x,y in P]
back=sq([(640,508),(676,482),(736,470),(806,474),(872,478),(930,498),(974,540),(1000,592)])
front=sq([(1014,640),(1012,688),(984,712),(944,700),(914,664),(884,634),(862,620),(836,626),(806,612),(770,578),(724,548),(676,536),(646,526)])
LP=sm(back+front)
JX,JY,JR=934,402,-50                                                          # the jug
def J(x,y): a=rad(JR); return JX+x*cos(a)-y*sin(a),JY+x*sin(a)+y*cos(a)
SP=J(-78,-80); SX=SP[0]+2
s.path(sm([(690,610),(720,664),(780,704),(860,722),(950,726),(1012,706),(996,650),(880,600)]),CLX,opacity=.45)
s.path(LP,CLI)                                                                # inside of the bowl
with inside(LP):
    s.path(sm([(620,440),(640,520),(730,536),(800,560),(880,560),(950,610),(1040,690),(1080,540),(960,420)]),'#7f2c1c'); s.path(sm([(1000,500),(960,560),(990,640),(1040,700),(1060,560)]),'#6b2116')
    s.path('M676 514Q790 520 880 556M800 498Q880 510 940 566',stroke='#94351f',sw=6)
pool=sm([(SX-50,574),(SX-18,556),(SX+34,556),(SX+84,578),(936,616),(978,642),(1010,690),(970,720),(924,690),(884,634),(SX+20,612),(SX-34,596)])
with inside(LP): s.path(pool,AQUAD); s.raw('<g transform="translate(-2 -6)">'); s.path(pool,AQUA); s.raw('</g>'); s.path(f'M{f1(SX-30)} 576Q{f1(SX-6)} 566 {f1(SX+16)} 568',stroke=AQUAL,sw=6)
WL=sm(front[::-1]+[(976,706),(950,718),(900,720),(836,712),(764,692),(706,656),(662,604)])
s.path(WL,CLAY)
with inside(WL):
    s.path(sm([(846,600),(872,650),(862,730),(1030,740),(1030,640),(920,600)]),CLD); s.path(sm([(630,490),(652,566),(692,636),(752,688),(690,720),(590,610)]),CLL); s.path(sm([(652,520),(666,566),(692,610),(678,612),(652,566)]),CLH)
    for d,q,w in (('M730 676Q800 706 900 708',CLD,6),('M822 634Q846 672 836 706',CLD,7),('M884 646Q906 678 896 712','#b04a26',7),('M916 676Q934 694 932 714',CLX,6),('M950 706Q962 712 962 718',CLX,5)): s.path(d,stroke=q,sw=w)
s.raw('<g transform="translate(0 7)">'); s.path(LP,stroke=CLX,sw=16); s.raw('</g>'); s.path(LP,stroke=CLL,sw=16); s.path('M652 498Q690 474 746 470M676 535Q730 546 772 576',stroke=CLH,sw=6)
s.poly([(848,604),(882,612),(870,636),(880,656),(866,676),(872,700),(856,674),(864,656),(852,634)],'#6e2418'); s.path('M846 612L850 634L861 655L853 673',stroke=CLL,sw=4)       # a crack where the rim folded
def warped(text,size,d,col=INK,weight=800):
    i=s._id('t'); s.defs.append(f'<path id="{i}" d="{d}"/>'); s.raw(f'<text font-family="{DISPLAY}" font-size="{size}" font-weight="{weight}" text-anchor="middle" fill="{col}"><textPath href="#{i}" startOffset="50%">{esc(text)}</textPath></text>')
warped('Old skill',44,'M660 582Q740 628 852 690')
warped('New skill',48,f'M{VX-150} 592Q{VX} 628 {VX+150} 592')
# water runs over the fallen lip, off the wheel and onto the floor
s.ellipse(1062,951,114,19,AQUAD); s.ellipse(1060,947,114,18,AQUA)
flow='M904 640C914 676 930 690 938 716C946 742 940 762 958 782C980 796 1000 806 1002 836C1004 880 996 916 998 946H1042C1036 910 1044 870 1036 826C1030 794 1010 786 1006 752C1004 720 1016 690 1004 662C992 636 960 622 934 616Z'
cp=s.clip('<path d="M900 700L1040 640V936H900Z"/>'); s.raw(f'<g clip-path="{cp}" transform="translate(4 4)">'); s.path(flow,AQUAD); s.raw('</g>'); s.path(flow,AQUA)
for rx,ry,a in ((44,8,1),(76,13,.75)): s.path(f'M{1020-rx} 946A{rx} {ry} 0 0 0 {1020+rx} 946',stroke='#ffffff',sw=5,opacity=a)
for d,w in ((f'M{f1(SX+50)} 575Q900 594 934 630',7),('M950 706Q968 736 966 768',7),('M1010 822Q1020 860 1014 906',7),('M988 664Q998 690 992 724',6)): s.path(d,stroke='#ffffff',sw=w,opacity=.9)

# ------------------------------------------------------------------ robot hands on the neck of the vase
def rhand(x,y,flip=False,k=1):
    """robot hand reaching to the right, around the neck of the vase"""
    G,GD,GX='#fff3ea','#e8bfae','#a8607a'
    with s.at(x,y,k,0,flip):
        s.path('M-4 -8Q14 -44 40 -58',stroke=GX,sw=33); s.path('M-4 -8Q14 -44 40 -58',stroke=G,sw=26)
        s.circle(-4,8,41,GX); s.circle(-4,8,37,G)
        for (a,b,e,f) in ((14,-16,72,-20),(20,10,82,8),(14,34,74,36)): s.path(f'M{a} {b}Q{(a+e)/2} {b-6} {e} {f}',stroke=GX,sw=31); s.path(f'M{a} {b}Q{(a+e)/2} {b-6} {e} {f}',stroke=G,sw=24); s.path(f'M{e-10} {f}L{e} {f}',stroke=CLL,sw=24)
        s.circle(-4,8,30,G); s.path('M-30 26a36 36 0 0 0 40 16',stroke=GD,sw=8)
for sx,ha in zip((-1,1),HANDS):
    with s.at(ha[0]+sx*36,ha[1]+28,1,sx*-38): s.rect(-28,-11,56,24,YELD,r=9); s.rect(-28,-11,56,16,YEL,r=8)
    rhand(ha[0],ha[1],flip=sx>0)

# ------------------------------------------------------------------ Chip tests the old bowl with water
CX,CY,CS=1150,576,212
s.ellipse(CX+10,914,104,14,NIGHT,opacity=.3)                                    # stool
for a,b in ((-52,-74),(52,78),(0,2)): s.line(CX+a,760,CX+b,910,'#8f5524' if a else '#6e3d1a',19); s.line(CX+a-4,760,CX+b-4,908,'#d99a56' if a else '#8f5524',8)
s.line(CX-64,848,CX+66,848,'#a8662e',12)
s.ellipse(CX,758,92,20,'#8f5524'); s.ellipse(CX,750,92,20,'#e0a35c'); s.ellipse(CX-6,747,72,13,'#f3c286')
s.chip(CX,CY,CS,pose='stand',mood='wow',color=YEL,shoes=CORAL,arms=False,shadow=False,look=(-7,5),hat='beret')
stream=f'M{f1(SP[0]+10)} {f1(SP[1]-12)}C{f1(SP[0]-12)} {f1(SP[1]+4)} {f1(SX-15)} {f1(SP[1]+40)} {f1(SX-14)} 566Q{f1(SX)} 576 {f1(SX+17)} 566C{f1(SX+14)} {f1(SP[1]+60)} {f1(SX+15)} {f1(SP[1]+30)} {f1(SP[0]+26)} {f1(SP[1]+8)}Z'
s.path(stream,AQUA); s.path(f'M{f1(SX-4)} {f1(SP[1]+36)}V546',stroke='#ffffff',sw=7,opacity=.9)
for dx,dy,r in ((-44,-14,8),(-24,-32,6),(36,-28,7),(54,-8,6)): s.circle(SX+dx,560+dy,r,AQUA)
with s.at(JX,JY,1,JR):
    s.path('M52 -48C116 -60 116 44 56 38',stroke='#5b2a7a',sw=25); s.path('M52 -48C116 -60 116 44 56 38',stroke='#bff3ff',sw=17)
    body='M-52 -80H52L62 74Q62 88 46 88H-46Q-62 88 -62 74L-58 -40L-78 -80Z'; s.path(body,'#b79ad6')
    with inside(body):
        with s.at(0,0,1,-JR): s.rect(-180,14,360,220,AQUA); s.rect(-180,14,360,9,AQUAL)
    s.path(body,stroke='#f2fdff',sw=8); s.path('M-36 -40L-40 60',stroke='#ffffff',sw=9,opacity=.8)
h1=J(100,-10); k=CS/200; arm_=darken(YEL,.12)
s.path(f'M{f1(CX-99*k)} {CY+28}C{CX-152} {CY+30} {CX-140} {CY-80} {f1(h1[0]+6)} {f1(h1[1]+8)}',stroke=arm_,sw=17*k,cap='butt'); s.glove(*h1,CS); s.path(f'M{f1(h1[0]-13)} {f1(h1[1]-8)}l18 17',stroke='#d9d3ee',sw=5)
s.path(f'M{f1(CX+99*k)} {CY+26}C{CX+146} {CY+30} {CX+146} {CY+92} {CX+100} {CY+86}Q{CX+72} {CY+80} {f1(CX+44*k)} {f1(CY+46*k)}',stroke=arm_,sw=17*k,cap='butt'); s.glove(CX+44*k,CY+44*k,CS)

# ------------------------------------------------------------------ front
plate(WHX-4,888,'One brain',58,344,78)
with s.at(98,988,.9):                # bucket of water
    s.ellipse(18,0,108,15,NIGHT,opacity=.32); bk='M-92 -156L-70 -8Q0 10 70 -8L92 -156Z'; s.path(bk,CORAL)
    with inside(bk): s.path('M40 -166H100V14H6Q44 -66 40 -166Z',CORALD); s.path('M-72 -126L-56 -26',stroke='#ffb9a8',sw=10); s.path('M-92 -114Q0 -90 92 -114',stroke=CREAM,sw=11)
    s.ellipse(0,-156,92,20,'#ffb9a8'); s.ellipse(0,-155,80,15,AQUAD); s.ellipse(0,-152,74,12,AQUA); s.path('M-90 -154C-70 -244 76 -244 90 -154',stroke='#5b2a7a',sw=8)
    s.path('M-46 -150C-50 -172 -30 -184 -6 -182C20 -184 40 -172 36 -150Q0 -138 -46 -150Z',YEL); s.path('M10 -183C34 -180 40 -168 36 -150Q22 -145 6 -144Q22 -164 10 -183Z',YELD)
    for x,y in ((-28,-166),(-8,-172),(-14,-156),(8,-160)): s.circle(x,y,3.6,YELD)
# the studio cat sleeps where it is warm
s.poly([(1262,914),(1604,914),(1604,1002),(1180,1002)],'#ff9d2e',opacity=.22)
def patch(d,q,shape):
    with inside(shape): s.path(d,q)
with s.at(1424,950,.92):
    s.ellipse(12,38,150,14,NIGHT,opacity=.32)
    bd='M-98 38C-124 -8 -76 -54 6 -54C88 -54 130 -22 122 14Q116 38 92 38Z'; s.path(bd,CREAM); patch('M-20 -60C30 -30 66 -20 70 -64Z','#ff9a5c',bd); patch('M84 -52C70 -20 96 10 140 14V-60Z','#6b3a78',bd); patch('M-110 40C-40 26 60 40 130 6V44Z','#e3c8dc',bd)
    s.path('M56 34C44 -4 88 -22 108 4',stroke='#cfa9c9',sw=5)
    s.path('M112 24C96 44 20 48 -26 34',stroke='#6b3a78',sw=25); s.path('M-6 38L-26 34',stroke=CREAM,sw=25)
    hd='M-150 6C-152 -26 -128 -40 -96 -40S-42 -26 -44 6C-46 30 -70 38 -97 38S-148 30 -150 6Z'
    s.poly([(-146,-10),(-142,-60),(-106,-34)],'#ff9a5c'); s.poly([(-136,-22),(-135,-46),(-117,-34)],'#ffb9c4'); s.poly([(-48,-10),(-52,-60),(-88,-34)],'#6b3a78'); s.poly([(-58,-22),(-60,-45),(-77,-34)],'#ffb9c4')
    s.path(hd,CREAM); patch('M-156 -50H-106C-100 -20 -120 0 -156 4Z','#ff9a5c',hd); patch('M-84 -50H-36V2C-52 -4 -78 -8 -84 -50Z','#6b3a78',hd)
    s.path('M-130 4q10 9 20 0',stroke=INK,sw=5); s.path('M-84 4q10 9 20 0',stroke=INK,sw=5); s.path('M-103 12h12l-6 7Z','#ff7f98',stroke='#ff7f98',sw=2); s.path('M-108 24q6 5 11 -3q5 8 11 3',stroke=INK,sw=4)
s.save('/home/user/sky-book/art/ut-austin-stone-1.svg')
