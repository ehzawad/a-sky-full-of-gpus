import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('chicago-li-2','orchid',title='Three coats cut from one shared pattern',desc='In a tailor shop hangs a huge paper pattern of a coat marked Shared pattern, one sleeve ruined by a red scribble. In front, a tall, a wide and a tiny phone wear coats of the same design in their own sizes. Chip measures the wide phone. A masked phone with a red marker tiptoes out of the door.')
c=s.c; INK=c.ink; R=random.Random(11)
CY,CYD,CYL='#27c7e8','#1291c4','#8fe6f7'            # the cloth
VI,VID,VIL='#6f269a','#4a1570','#e3c4f2'            # lapels, cuffs, pocket flaps
GOLD,GOLDD,RED,REDD='#ffd23f','#e39a0c','#ff2f4a','#c9143a'
def D(L,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in L)+('Z' if close else '')
def bez(p,q,r,t): return tuple((1-t)**2*a+2*t*(1-t)*b+t*t*c_ for a,b,c_ in zip(p,q,r))
def cub(p,q,r,u,t): return tuple((1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c_+t**3*d for a,b,c_,d in zip(p,q,r,u))
def smooth(P,close=False):
    """a soft curve through the points"""
    d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(len(P)-1):
        p0,p1,p2,p3=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
        d+=f'C{f1(p1[0]+(p2[0]-p0[0])/6)} {f1(p1[1]+(p2[1]-p0[1])/6)} {f1(p2[0]-(p3[0]-p1[0])/6)} {f1(p2[1]-(p3[1]-p1[1])/6)} {f1(p2[0])} {f1(p2[1])}'
    return d
def soft(col,o0):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def emblem(r=100,ring='#ffffff',line='#8f2b95'):
    """the sign of the shared AI: the same net of dots as in the picture of the sister paper"""
    k=r/100; s.circle(0,0,100*k,ring); pos=[[(-54,-30),(-54,30)],[(0,-54),(0,0),(0,54)],[(54,-30),(54,30)]]
    s.path(''.join(f'M{f1(a*k)} {f1(b*k)}L{f1(p*k)} {f1(q*k)}' for A,B in zip(pos,pos[1:]) for a,b in A for p,q in B),stroke=line,sw=round(7*k,1))
    for L,q in zip(pos,('#12a9d0','#ff7a1f','#e8348f')):
        for a,b in L: s.circle(a*k,b*k,17*k,q)

# ================================================================= the room
FL=790
s.rect(-2,-2,1604,FL+4,s.grad('#8a2596','#b33fb2','#c955c0'))
for x in range(0,1600,92): s.rect(x,0,46,FL,'#d873cf',opacity=.17)
s.rect(-2,668,1604,FL-668,'#7c2487'); s.rect(-2,656,1604,16,'#e08ada'); s.rect(-2,672,1604,6,'#5a1a6b')
for x in range(-60,1600,150): s.rect(x,694,122,76,'#6b1d78',r=8); s.rect(x+6,700,110,64,'#8a2f96',r=6)
s.rect(-2,FL,1604,214,s.grad('#e0803f','#f2a45c'))
VX,VY=800,430
for i in range(-14,15):
    x0=VX+i*92; k=(1004-VY)/(FL-VY); s.line(x0,FL,VX+(x0-VX)*k,1004,'#c4682f',4)
for j,y in enumerate((818,856,908,974)):
    for i in range(-14,14):
        if (i+j)%3==0: k=(y-VY)/(FL-VY); s.line(VX+i*92*k,y,VX+(i+1)*92*k,y,'#c4682f',4)
s.rect(-2,FL-4,1604,8,'#5a1a6b')

# ---- shelves with bolts of cloth, left
def bolt(x,y,w,h,col,pat,flip=False):
    """a roll of cloth seen from the side; x,y = left top"""
    dk=darken(col,.25); s.rect(x,y,w,h,dk,r=h*.42); s.rect(x,y,w,h*.76,col,r=h*.38); lt=lighten(col,.5)
    if pat=='dots':
        for i in range(int((w-h)/22)): s.circle(x+h*.9+i*22,y+h*(.28 if i%2 else .54),4.2,lt)
    if pat=='stripes':
        for i in range(int((w-h)/20)): s.rect(x+h*.85+i*20,y+1,8,h*.76-2,lt)
    if pat=='check':
        s.rect(x+h*.5,y+h*.30,w-h*.8,5,lt)
        for i in range(int((w-h)/26)): s.rect(x+h*.9+i*26,y+1,5,h*.76-2,lt)
    s.circle(x+h*.5,y+h*.5,h*.5,dk); s.circle(x+h*.5-1,y+h*.5-1,h*.43,lighten(col,.3)); s.path(f'M{f1(x+h*.5)} {f1(y+h*.5)}a{f1(h*.10)} {f1(h*.10)} 0 0 1 {f1(h*.2)} 0a{f1(h*.19)} {f1(h*.19)} 0 0 1 {f1(-h*.38)} 0a{f1(h*.28)} {f1(h*.28)} 0 0 1 {f1(h*.54)} {f1(-h*.05)}',stroke=dk,sw=3.4)
s.rect(-20,150,276,500,'#4d1560'); s.rect(-20,150,262,490,'#5f1d70')
BO=[('#ff8f3f','dots'),('#27c7e8','stripes'),('#6be08a','check'),('#ffd23f','stripes'),('#ff6fb5','dots'),('#8f6bf2','check'),('#ff5d73','stripes'),('#25b7a4','dots'),('#ffb0da','check')]
for r_ in range(4):
    yb=276+r_*122
    for j,(dx,dy) in enumerate(((4,36),(16,72))):
        q,p=BO[(r_*2+j)%9]; bolt(-8+dx,yb-dy-2,226-dx,36,mix(q,'#7c2487',.10),p)
    s.rect(-20,yb,276,14,'#d98a4a'); s.rect(-20,yb+10,276,6,'#9a5226')
s.rect(242,142,16,512,'#d98a4a'); s.rect(253,142,6,512,'#9a5226'); s.rect(-20,138,280,14,'#e79a58')

# ---- doorway with evening light, right
DX0,DX1,DT=1390,1586,444; arch=f'M{DX0} {FL+6}V{DT+98}A98 98 0 0 1 {DX1} {DT+98}V{FL+6}Z'
s.path(f'M{DX0-22} {FL+4}V{DT+98}A120 120 0 0 1 {DX1+22} {DT+98}V{FL+4}Z','#5a1a6b'); s.path(f'M{DX0-12} {FL+4}V{DT+98}A110 110 0 0 1 {DX1+12} {DT+98}V{FL+4}Z','#e08ada')
cp=s.clip(f'<path d="{arch}"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(DX0,DT-10,200,360,s.grad('#ff9a5c','#ffd36b','#fff0a8')); s.circle(1530,640,62,'#fff7cf')
for x,w,h,q in ((1384,40,110,'#f07f6a'),(1424,34,160,'#e86f74'),(1462,46,90,'#f07f6a'),(1512,38,140,'#e86f74'),(1552,44,100,'#f07f6a')):
    s.rect(x,FL-h,w,h+10,q)
    for i in range(2):
        for j in range(int(h/34)): s.rect(x+7+i*(w-22),FL-h+10+j*30,8,12,'#fff0a8')
s.raw('</g>')
s.poly([(DX0,FL),(DX1,FL),(1500,1004),(1180,1004)],'#fff0a8',opacity=.34)

# ---- shelf with spools, right top
def spool(x,y,w,h,col,wood='#e79a58'):
    """x = centre, y = foot"""
    dk=darken(col,.26); s.rect(x-w*.36,y-h*.88,w*.72,h*.76,col); s.rect(x+w*.10,y-h*.88,w*.26,h*.76,dk)
    for i in range(1,int(h*.76/7)): s.line(x-w*.36,y-h*.88+i*7,x+w*.36,y-h*.88+i*7-2,dk,2.2)
    for yy in (y-h,y-h*.14): s.rect(x-w*.5,yy,w,h*.14,wood,r=h*.05); s.rect(x+w*.12,yy,w*.38,h*.14,darken(wood,.22),r=h*.05)
SH_=[(1384,'#ff6fb5'),(1446,'#6be08a'),(1508,'#ffd23f'),(1570,'#27c7e8')]
for x,q in SH_: spool(x,186,54,74,q)
s.rect(1346,186,270,14,'#d98a4a'); s.rect(1346,196,270,6,'#9a5226')
for x in (1372,1580): s.path(f'M{x} 202V232Q{x} 236 {x+4} 232L{x+24} 202Z','#9a5226')
# button jar and folded cloth on a second shelf
for j,q in enumerate(('#ff8f3f','#8f6bf2','#ffb0da')): s.rect(1486,322-20*(j+1),104,18,q,r=8); s.rect(1540,322-20*(j+1),50,18,darken(q,.2),r=8); s.rect(1486,322-20*(j+1),104,5,lighten(q,.4),r=3)
s.rect(1366,240,84,82,'#e9d3f7',r=12); s.rect(1372,266,72,52,'#cfa9ea',r=8)
for x,y,q in ((1386,306,'#ffd23f'),(1406,308,'#ff6fb5'),(1427,305,'#27c7e8'),(1395,289,'#6be08a'),(1417,290,'#ff8f3f'),(1434,287,'#ffd23f')): s.circle(x,y,10,q); s.circle(x-3,y,1.9,INK); s.circle(x+3,y,1.9,INK)
s.rect(1360,232,96,16,'#ff8f3f',r=6); s.path('M1376 256V300',stroke='#ffffff',sw=6)
s.rect(1346,322,270,14,'#d98a4a'); s.rect(1346,332,270,6,'#9a5226')
for x in (1372,1580): s.path(f'M{x} 338V368Q{x} 372 {x+4} 368L{x+24} 338Z','#9a5226')

# ================================================================= the giant paper pattern
PX0,PX1=268,1312
paper=f'M{PX0} 40H{PX1}C{PX1+6} 240 {PX1-6} 430 {PX1+4} 618C1180 636 1060 604 930 622S640 640 500 618S330 610 {PX0-4} 628C{PX0+6} 430 {PX0-6} 230 {PX0} 40Z'
with s.at(16,20): s.path(paper,'#3d0f4d',opacity=.35)
s.path(paper,s.grad('#ffd9a0','#ffc67c',angle=60)); cp=s.clip(f'<path d="{paper}"/>'); s.raw(f'<g clip-path="{cp}">')
for x in range(PX0+22,PX1,44): s.line(x,0,x,660,'#f3b566',3)
for y in range(62,660,44): s.line(200,y,1400,y,'#f3b566',3)
s.path(f'M{PX1-40} 40C{PX1-20} 240 {PX1-40} 430 {PX1-28} 640H{PX1+40}V40Z','#eda24e',opacity=.55); s.raw('</g>')
s.rect(236,14,1108,20,'#9a5226',r=10); s.rect(236,12,1108,14,'#e79a58',r=7)
for x in (236,1344): s.circle(x,22,19,'#9a5226'); s.circle(x-2,20,16,GOLD); s.circle(x-7,15,4.5,'#fff3c4')
for x in (300,552,808,1064,1280): s.rect(x-15,4,30,62,VID,r=6); s.rect(x-15,4,20,62,VI,r=6); s.rect(x-15,26,30,8,GOLD)
class Coat:
    """one coat design; a = half the width of its owner, H = length from collar to hem"""
    def __init__(o,cx,y0,a,H): o.cx,o.y0,o.a,o.H=cx,y0,a,H
    def p(o,u,v): return o.cx+u*o.a, o.y0+v*o.H
    def q(o,*L): return ' '.join('%.1f %.1f'%o.p(u,v) for u,v in L)
    def body(o): q=o.q; return f'M{q((-.5,-.01))}C{q((-.85,0),(-1.05,.02),(-1.08,.13))}C{q((-1.08,.35),(-1.02,.55),(-1.24,1))}Q{q((0,1.07),(1.24,1))}C{q((1.02,.55),(1.08,.35),(1.08,.13))}C{q((1.05,.02),(.85,0),(.5,-.01))}Z'
    def lapel(o,g): q=o.q; return f'M{q((.46*g,-.04))}L{q((0,.42),(.84*g,.245),(.62*g,.170),(.95*g,.105),(.70*g,-.03))}Z'
    def vee(o): return f'M{o.q((-.5,-.05),(0,.42),(.5,-.05))}Z'
    def flap(o,g): return f'M{o.q((.52*g,.655),(.94*g,.640),(.95*g,.715),(.53*g,.735))}Z'
    BT=[(g,v) for v in (.50,.68,.86) for g in (-.30,.30)]
CO=Coat(808,88,186,560); INKP='#7a2a92'; LIT='#fff6e2'
for g in (-1,1):
    L=[(808+g*x,y) for x,y in ((186,112),(452,376),(372,456),(200,272))]; s.path(D(L),LIT,stroke=INKP,sw=8,dash='24 13'); (ax,ay),(bx,by),(gx,gy),(dx_,dy_)=L; t=.80
    s.path(D([(ax+(bx-ax)*t,ay+(by-ay)*t),(bx,by),(gx,gy),(dx_+(gx-dx_)*t,dy_+(gy-dy_)*t)]),VIL,stroke=INKP,sw=8.6)
s.path(CO.body(),LIT,stroke=INKP,sw=8,dash='24 13'); s.path(CO.vee(),'#ffd091')
for g in (-1,1): s.path(CO.lapel(g),VIL,stroke=INKP,sw=6); s.path(CO.flap(g),VIL,stroke=INKP,sw=6)
s.path(f'M{CO.q((0,.42))}L{CO.q((0,1.04))}',stroke=INKP,sw=6)
for u,v in Coat.BT: x,y=CO.p(u,v); s.circle(x,y,18,LIT,stroke=INKP,sw=6); s.line(x-7,y,x+7,y,INKP,4); s.line(x,y-7,x,y+7,INKP,4)
with s.at(*CO.p(-.66,.44)): emblem(30); s.circle(0,0,33,'none',stroke=INKP,sw=5)
s.label(398,142,'Shared\npattern',size=60,weight=900,color='#4a1066')

# ---- the scribble on the right sleeve, and the trail that leads to the culprit
def marker(P,w,step=6):
    """a felt-pen line that visibly crosses over itself"""
    L=[]
    for i in range(len(P)-1):
        p0,p1,p2,p3=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
        for k in range(12):
            u=k/12; L.append(tuple(.5*(2*b+(c_-a)*u+(2*a-5*b+4*c_-d)*u*u+(3*b-a-3*c_+d)*u**3) for a,b,c_,d in zip(p0,p1,p2,p3)))
    L.append(P[-1])
    s.circle(*L[0],w*.71,REDD)
    for i in range(0,len(L)-1,step): g=L[max(0,i-2):i+step+1]; s.path(D(g,False),stroke=REDD,sw=round(w*1.42,1),cap='butt'); s.path(D(g,False),stroke=RED,sw=w)
ax,ay,bx,by=1010,186,1222,404; L_=math.hypot(bx-ax,by-ay); tx,ty=(bx-ax)/L_,(by-ay)/L_; nx,ny=-ty,tx
SC=[(-.10,40),(.02,-84),(.12,66),(.24,-58),(.10,-30),(.26,92),(.42,-96),(.36,30),(.22,8),(.50,78),(.58,-52),(.44,-34),(.62,100),(.78,-88),(.68,34),(.54,12),(.84,70),(.94,-64),(.78,-24),(.98,86),(1.12,-50),(.96,-6),(.70,-66),(.40,52),(.16,16),(.46,-74),(.88,40),(1.14,34),(1.22,-34)]
Z=[(ax+tx*L_*a+nx*b,ay+ty*L_*a+ny*b) for a,b in SC]
MX,MY=1360,628                                       # tip of the marker
marker(Z+[(1318,352),(1350,412),(1322,474),(1352,536),(1332,590),(MX,MY)],15)

# ================================================================= light: a lamp at the top left
s.poly([(40,104),(168,104),(560,1004),(-120,1004)],'#fff0a8',opacity=.16)
s.line(104,-4,104,34,VID,9); s.path('M70 40H138L178 100H30Z','#ff8f3f'); s.path('M112 40H138L178 100H128Z','#d9622a'); s.rect(84,26,40,18,GOLD,r=6); s.path('M66 100a38 30 0 0 0 76 0Z','#fff7cf'); s.rect(24,96,160,10,GOLD,r=5)

# ================================================================= customers: phones that wear the coat
def tube(P,w,cuff=.78):
    """a sleeve through three points, with a cuff"""
    n=24; L=[bez(*P,t/n) for t in range(n+1)]; k=int(n*cuff); s.path(D(L[:k+2],False),stroke=CYD,sw=w,cap='round'); s.raw(f'<g transform="translate({f1(-w*.08)} {f1(-w*.09)})">'); s.path(D(L[:k+1],False),stroke=CY,sw=round(w*.80,1)); s.raw('</g>')
    s.path(D(L[k:],False),stroke=VID,sw=round(w*1.16,1),cap='butt'); s.raw(f'<g transform="translate({f1(-w*.07)} {f1(-w*.08)})">'); s.path(D(L[k:],False),stroke=VI,sw=round(w*.92,1),cap='butt'); s.raw('</g>'); return L
def coat(o,shirt='#ffe9a8',badge=True):
    a,H=o.a,o.H; q=o.q; s.path(o.body(),CY)
    s.path(f'M{q((.5,-.01))}C{q((.85,0),(1.05,.02),(1.08,.13))}C{q((1.08,.35),(1.02,.55),(1.24,1))}Q{q((.95,1.03),(.60,1.047))}C{q((.86,.62),(.88,.25),(.5,-.01))}Z',CYD)
    s.path(f'M{q((-.96,.14))}C{q((-.97,.35),(-.92,.55),(-1.09,.95))}',stroke=CYL,sw=round(max(3,a*.035),1))
    s.path(f'M{q((-.56,.0))}Q{q((0,-.26*a/H),(.56,.0))}Z','#dcc0ec'); s.path(f'M{q((-.42,.0))}L{q((0,.42),(.42,.0))}Z',shirt); s.path(f'M{q((0,.0))}L{q((0,.42),(.42,.0))}Z',mix(shirt,'#e39a0c',.32)); s.path(f'M{q((0,.42))}L{q((0,1.05))}',stroke=CYD,sw=round(max(3,a*.03),1))
    for g in (-1,1): s.path(o.lapel(g),VI if g<0 else VID); s.path(o.flap(g),VI if g<0 else VID)
    for g in (-1,1): s.path(f'M{q((.47*g,-.075))}L{q((.02*g,.055),(.17*g,.185),(.44*g,.055))}Z','#ffffff' if g<0 else '#e6dcf5')
    r=max(7,a*.075)
    for u,v in Coat.BT: x,y=o.p(u,v); s.circle(x+r*.2,y+r*.3,r,'#0d6f9c'); s.circle(x,y,r,GOLD); s.circle(x-r*.3,y,r*.18,'#a86a0c'); s.circle(x+r*.3,y,r*.18,'#a86a0c')
    if badge:
        with s.at(*o.p(-.64,.44)): emblem(max(9,a*.145))
def phone(cx,top,bot,a,col,shade):
    r=min(46,a*.42); i=max(7,a*.09); s.rect(cx-a+a*.10,top,2*a,bot-top,shade,r=r); s.rect(cx-a,top,2*a,bot-top,col,r=r); s.path(f'M{f1(cx-a+i*.45)} {f1(top+r*1.7)}V{f1(top+r)}a{f1(r-i*.45)} {f1(r-i*.45)} 0 0 1 {f1(r-i*.45)} {f1(-r+i*.45)}',stroke=lighten(col,.6),sw=round(max(2.4,i*.32),1))
    s.rect(cx-a+i*.8,top+i*.8,2*a-1.6*i,bot-top-1.6*i,'#2b1650',r=r*.8); s.rect(cx-a+i*1.35,top+i*1.35,2*a-2.7*i,bot-top-2.7*i,'#fff1fb',r=r*.66); s.rect(cx-a*.2,top+i*1.95,a*.4,max(6,i*.75),'#2b1650',r=5)
def face(cx,y,k,mood='happy',look=(0,0),gap=26):
    e=NIGHT
    with s.at(cx,y,k):
        for g in (-1,1):
            X=g*gap
            if mood=='shut': s.path(f'M{X-10} 0q10 11 20 0',stroke=e,sw=6)
            else: s.ellipse(X+look[0],look[1],10,14,e); s.circle(X+look[0]-3,look[1]-5,4,'#ffffff')
            s.path(f'M{X-10} {-23}q10 -7 20 {-1*g}',stroke=e,sw=4.6); s.ellipse(X+g*17,20,9,6.5,'#ff8fbd')
        if mood=='joy': s.path('M-17 17h34q-2 23 -17 23t-17 -23Z','#7a1f4a'); s.path('M-9 34q9 -7 18 0q-3 6 -9 6t-9 -6Z','#ff8fa8')
        elif mood=='tickled': s.path('M-20 18q20 -5 40 0q-4 23 -20 23t-20 -23Z','#7a1f4a'); s.path('M-10 36q10 -8 20 0q-4 5 -10 5t-10 -5Z','#ff8fa8')
        else: s.path('M-15 20q15 17 30 0',stroke=e,sw=6)
def shoes(cx,y0,y1,d,w,col,shoe):
    for g in (-1,1): s.line(cx+g*d,y0,cx+g*d,y1-w*.5,col,w); s.path(f'M{f1(cx+g*d-w*1.05+(w*.35 if g>0 else -w*.35))} {f1(y1)}a{f1(w*1.05)} {f1(w*.95)} 0 0 1 {f1(w*2.1)} 0Z',shoe); s.rect(cx+g*d-w*1.05+(w*.35 if g>0 else -w*.35),y1-w*.10,w*2.1,w*.22,darken(shoe,.3),r=w*.1)
def bow(x,y,k,col):
    with s.at(x,y,k): s.path('M0 0L-26 -15Q-32 0 -26 15Z',col); s.path('M0 0L26 -15Q32 0 26 15Z',darken(col,.2)); s.rect(-7,-9,14,18,darken(col,.32),r=5)
# ---- the tall one
TX=184; s.ellipse(TX+8,892,120,15,'#3d0f4d',opacity=.28)
shoes(TX,800,890,38,25,'#1e8f63','#ff7a1f'); phone(TX,322,820,78,'#6be08a','#33b87c'); T=Coat(TX,512,84,322)
coat(T); bow(TX,546,.92,'#ff6fb5'); face(TX,414,1.10,'shut',gap=26)
for g in (-1,1): s.circle(TX+g*28.6,415,23,'none',stroke=GOLDD,sw=5)
s.path(f'M{TX-6} 411q6 -5 12 0',stroke=GOLDD,sw=5)
tube(((TX-84,566),(TX-162,664),(TX-94,714)),46); s.glove(TX-80,722,200); tube(((TX+86,566),(TX+138,640),(TX+124,724)),46); s.glove(TX+123,734,200)
# ---- the wide one, on the tailor's round podium
s.ellipse(764,944,290,34,'#3d0f4d',opacity=.28)
s.ellipse(752,930,262,40,'#8a3a1c'); s.rect(490,900,524,30,'#8a3a1c'); s.path('M490 912A262 40 0 0 0 1014 912V922A262 40 0 0 1 490 922Z',GOLD); s.ellipse(752,900,262,40,'#ff9ad0'); s.ellipse(752,898,236,33,'#e8559f')
shoes(752,850,910,86,32,'#b53a7f','#ffd23f'); phone(752,452,860,172,'#ff6fb5','#cf3f8c'); W=Coat(752,632,180,238)
tube(((574,676),(486,722),(552,790)),62); coat(W); bow(752,669,1.5,'#6be08a'); face(752,541,1.62,'tickled',look=(4,3),gap=37); WG=(562,794)
s.path(f'M{W.q((.79,.36))}C{W.q((.77,.55),(.80,.75),(.90,.985))}',stroke='#ffffff',sw=4,dash='9 9')          # chalk line and pins: still being fitted
for u,v,q in ((.97,.41,GOLD),(.985,.53,'#ff6fb5'),(1.07,.86,'#ffffff')): x,y=W.p(u,v); s.line(x-20,y+7,x+4,y-1,'#e9e2fa',3.6); s.circle(x+7,y-2,6.4,q)
# ---- the tiny one
s.ellipse(424,950,72,10,'#3d0f4d',opacity=.28)
shoes(418,905,948,22,14,'#c98a12','#e8348f'); phone(418,738,915,48,'#ffd23f','#f29a1f'); Y=Coat(418,820,50,94); coat(Y); bow(418,832,.5,'#ff8f3f'); face(418,779,.62,'joy',gap=22)
tube(((370,838),(338,838),(340,790)),25); s.glove(340,778,128); tube(((466,838),(498,838),(496,790)),25); s.glove(496,778,128)

# ================================================================= Chip the tailor
S=246; CX,CYc=1146,744; K=S/200; TAPE='#ffe14d'
def tape(P,w=30,n=60):
    """a measuring tape along the points"""
    L=P; A,B=[],[]
    for i,(x,y) in enumerate(L): (xa,ya),(xb,yb)=L[max(0,i-1)],L[min(len(L)-1,i+1)]; q=math.hypot(xb-xa,yb-ya) or 1; A.append((x-(yb-ya)/q*w/2,y+(xb-xa)/q*w/2)); B.append((x+(yb-ya)/q*w/2,y-(xb-xa)/q*w/2))
    s.path(D(A+B[::-1]),TAPE,stroke='#c98a12',sw=3); acc,j=0,0
    for i in range(1,len(L)):
        acc+=math.hypot(L[i][0]-L[i-1][0],L[i][1]-L[i-1][1])
        if acc>=13: acc=0; j+=1; f=.62 if j%4==0 else .36; s.line(A[i][0],A[i][1],A[i][0]+(B[i][0]-A[i][0])*f,A[i][1]+(B[i][1]-A[i][1])*f,INK,3)
wl=[W.p(-1.09+2.18*t/40,.664+.016*math.sin(math.pi*t/40)) for t in range(41)]
s.chip(CX,CYc,S,arms=False,mood='happy',color=c.a,shoes='#27c7e8',look=(-6,3))
hx,hy=990,788
tape(wl+[(wl[-1][0]+(hx-wl[-1][0])*t/6,wl[-1][1]+(hy-wl[-1][1])*t/6) for t in range(1,7)]); tape([cub((hx,hy),(1012,860),(958,872),(976,936),t/24) for t in range(25)])
s.arm(CX-.48*S,CYc+.10*S,CX-.60*S,CYc+.32*S,hx,hy,S,color=c.a); s.glove(hx,hy,S); s.glove(*WG,236)
# wide phone's raised arm with the one bad stitch
tube(((932,676),(1010,640),(990,540)),62); s.glove(987,520,236)
s.path('M950 644l17 -21l5 27l17 -22l6 26l15 -20',stroke=REDD,sw=11); s.path('M950 643l17 -21l5 27l17 -22l6 26l15 -20',stroke=RED,sw=8)
# thimble hat (the pins stay in the pincushion: no sharp things in a mouth, not even Chip's)
with s.at(CX,CYc,K):
    s.path('M-50 -94L-40 -156Q-36 -174 0 -174T40 -156L50 -94Z','#dfe6fb'); s.path('M8 -174Q36 -172 40 -156L50 -94H16Q24 -140 8 -174Z','#aab6e2')
    for j,yy in enumerate((-156,-141,-126)):
        for i in range(-2,3): s.circle(i*15+(7 if j%2 else 0)-2,yy,3.6,'#93a0d2')
    s.rect(-58,-104,116,14,'#f6f8ff',r=7); s.rect(4,-104,54,14,'#b9c4ea',r=7)
# a pincushion on the other palm
gx,gy=CX+.70*S,CYc+.24*S
s.arm(CX+.48*S,CYc+.10*S,CX+.70*S,CYc+.52*S,gx,gy,S,color=c.a); s.glove(gx,gy,S)
with s.at(gx+2,gy-14):
    for x,y,a,q in ((-22,-34,-24,GOLD),(-6,-44,-6,'#27c7e8'),(12,-42,12,'#ffffff'),(28,-32,30,'#6be08a')): r_=math.radians(a-90); s.line(x,y,x+30*math.cos(r_),y+30*math.sin(r_),'#e9e2fa',3.6); s.circle(x+33*math.cos(r_),y+33*math.sin(r_),6.6,q)
    s.path('M-42 -14C-46 -46 -20 -52 0 -48C20 -52 46 -46 42 -14C38 6 -38 6 -42 -14Z','#ff5fa8'); s.path('M14 -49C38 -50 46 -40 42 -14C40 -2 16 2 0 1C22 -8 26 -30 14 -49Z','#d43a86'); s.path('M0 -47C-10 -34 -10 -10 0 0M-4 -47C-28 -40 -30 -14 -20 -3',stroke='#ffa3cd',sw=3.4); s.path('M-16 -48L-4 -54L0 -62L5 -54L18 -49L4 -44L0 -38L-4 -44Z','#3fc46f')

# ================================================================= the cheater sneaks out
QX,QY=1484,846; DK,DK2='#4b2a8c','#24114a'
s.ellipse(1490,892,104,13,'#3d0f4d',opacity=.34)
def shoe(x,y,a,col='#ff8f3f'):
    """x,y = tip of the toe on the floor"""
    with s.at(x,y,1.12,a): s.path('M-54 -2C-56 -18 -52 -26 -40 -27C-30 -28 -26 -22 -20 -17C-12 -11 2 -14 4 -4Z',col); s.rect(-55,-5,60,8,'#c9591d',r=4)
s.path('M1456 830Q1424 842 1424 862',stroke=DK2,sw=21); shoe(1462,890,30); s.path('M1520 838Q1546 844 1538 866',stroke=DK2,sw=21); shoe(1578,890,17)
s.path('M1546 752Q1610 762 1584 822',stroke=DK2,sw=21); s.glove(1580,832,200)
with s.at(QX,QY,1,7):
    phone(0,-290,0,76,DK,DK2)
    cp=s.clip('<rect x="-76" y="-116" width="152" height="116" rx="30"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(-80,-116,164,130,'#fff1fb')
    for j in range(4): s.rect(-80,-116+j*33,164,17,'#2b1650')
    s.rect(44,-116,40,130,'#1b0f5b',opacity=.28); s.raw('</g>')
    s.path('M-64 -230Q-40 -246 0 -236Q40 -246 64 -230L59 -186Q30 -176 0 -197Q-30 -176 -59 -186Z','#2b1650')
    for X in (-30,28): s.ellipse(X,-211,16,13,'#ffffff'); s.circle(X-8,-209,7.5,NIGHT)
    s.path('M-48 -252L-16 -241M46 -252L16 -241',stroke=NIGHT,sw=6.5); s.path('M-28 -158Q8 -136 34 -166',stroke=NIGHT,sw=7); s.path('M27 -172l13 5',stroke=NIGHT,sw=5.5)
with s.at(MX,MY,1.12,-38):                            # the red marker
    s.path('M-7 13L-3 -1H3L7 13Z',REDD); s.rect(-9,10,18,10,'#ffffff',r=3); s.rect(-14,17,28,74,RED,r=7); s.rect(3,17,11,74,REDD,r=6); s.rect(-14,50,28,10,'#ffffff')
hx2,hy2=MX+1.12*70*math.sin(math.radians(38)),MY+1.12*70*math.cos(math.radians(38))
s.path(f'M1414 738Q1380 760 {f1(hx2)} {f1(hy2)}',stroke=DK,sw=21); s.glove(hx2,hy2,200)
# ================================================================= foreground: cloth, shears, buttons
with s.at(252,918,1,0,True): bolt(0,0,320,92,CY,'dots')
def button(x,y,r,q):
    s.ellipse(x+3,y+5,r,r*.62,'#3d0f4d',opacity=.3); s.ellipse(x,y+4,r,r*.62,darken(q,.3)); s.ellipse(x,y,r,r*.62,q); s.ellipse(x,y,r*.70,r*.42,lighten(q,.25))
    for a,b in ((-.2,-.1),(.2,-.1),(-.2,.13),(.2,.13)): s.ellipse(x+a*r,y+b*r,r*.09,r*.07,INK)
for a in ((392,978,24,'#ff8f3f'),(1068,976,26,'#6be08a'),(1112,962,18,'#ff6fb5')): button(*a)
def shears(blade1,blade1d,blade2,blade2d,grip1,grip2,rivet=True):
    """big tailor's shears, open a little; drawn once in one flat color as their own shadow, then for real"""
    for g,q,qd,h in ((1,blade1,blade1d,grip2),(-1,blade2,blade2d,grip1)):
        with s.at(0,0,1,g*9): s.path(f'M{-9*g} 12L{-4*g} -128L{8*g} -106L{12*g} 12Z',q); s.path(f'M{4*g} 10L{4*g} -118L{8*g} -106L{12*g} 12Z',qd); s.path(f'M0 8L{g*-7} 36',stroke=h,sw=14); s.raw(f'<ellipse cx="{g*-19}" cy="66" rx="19" ry="31" fill="none" stroke="{h}" stroke-width="12"/>')
    if rivet: s.circle(0,0,8,GOLD); s.circle(-2,-2,3,'#fff3c4')
SHD='#cc936a'                                         # the lit floor in shadow
with s.at(1359,965,.84,-94): shears(*[SHD]*6,rivet=False)
with s.at(1352,955,.84,-94): shears('#cfd8f5','#93a0d2','#f6f8ff','#aab6e2','#ff8f3f','#d9622a')
# ================================================================= words
s.speech(437,550,'Same design,\nmy size!',tail=(-14,174),size=36,color=INK,pad=25)
s.tag(1489,497,'Cheater',fill='#ffffff',size=38,color=INK)
s.poly([(1064,512),(1092,512),(1014,622)],'#ffffff'); s.tag(1166,494,'One bad stitch',fill='#ffffff',size=36,color=INK)
s.save('/home/user/sky-book/art/chicago-li-2.svg')
