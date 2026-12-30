import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('northwestern-liu-1','berry-ice',title='Cable cars that spell DNA, and one letter lost in a cloud',desc='A bright morning in the mountains. Seven places on one long cable spell a stretch of DNA: cabins with the letters C, T, T, then a white cloud with a question mark that hides a whole cabin, then C, A, G. Two birds pull banners that say Clues toward the cloud from both sides. On the deck of the station Chip, a small pink GPU character in a felt hat, leans out and holds up a yellow card: my guess, G. Cards with A, C and T still hang on the wall. In the green valley below a river and a path twist around each other like a DNA ladder, and two marmots watch the cloud.')
c=s.c; INK=c.ink; cos,sin,pi=math.cos,math.sin,math.pi; R=random.Random(11)
COL={'A':'#1fd1a0','C':'#47b5ff','G':'#ffc93c','T':'#ff5c8a'}          # one color per DNA letter, the same on both pages of this chapter

def sm(pts,close=False):                      # smooth curve through points
    n=len(pts); g=lambda i: pts[i%n] if close else pts[max(0,min(n-1,i))]; d=f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if close else n-1):
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        d+=f'C{f1(p1[0]+(p2[0]-p0[0])/6)} {f1(p1[1]+(p2[1]-p0[1])/6)} {f1(p2[0]-(p3[0]-p1[0])/6)} {f1(p2[1]-(p3[1]-p1[1])/6)} {f1(p2[0])} {f1(p2[1])}'
    return d+('Z' if close else '')
def pl(pts): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+'Z'
def lerp(a,b,t): return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)

# ================================================================== morning sky
s.rect(-2,-2,1604,660,s.grad('#4526d6','#6f4cf5','#a384ff','#ffbfe6','#ffe2c2'))
SX,SY=318,466
s.rays(SX,SY,'#ffffff',n=22,r=1500,opacity=.10)
s.circle(SX,SY,138,'#ffdf9a',opacity=.36); s.circle(SX,SY,98,'#ffe6a0',opacity=.6); s.circle(SX,SY,62,'#ffeb9c'); s.path(f'M{SX-44} {SY-8}a45 45 0 0 1 30 -35',stroke='#fffbe3',sw=8)

# ================================================================== peaks: lit plane left, shadow plane right, snow on both
def peak(x,y,base,wl,wr,lit,shade,snow='#ffffff',snow2='#c9c6ff',sf=.42,seed=1):
    r=random.Random(seed*977+x); H=base-y; T=(x,y); L=(x-wl,base); Q=(x+wr,base)
    ridge=[T,(x+.05*wr,y+.16*H),(x-.05*wl,y+.33*H),(x+.10*wr,y+.52*H),(x+.02*wr,y+.72*H),(x+.16*wr,base)]
    s.path(pl([L,T]+ridge[1:]),lit); s.path(pl([T,Q]+ridge[::-1][:-1]),shade)
    def at(t):                                # point on the ridge at height fraction t
        for a,b in zip(ridge,ridge[1:]):
            u,v=(a[1]-y)/H,(b[1]-y)/H
            if u<=t<=v: return lerp(a,b,(t-u)/((v-u) or 1))
        return ridge[-1]
    def zig(e,g,n):                           # ragged snow line from edge point e to ridge point g
        out=[]
        for k in range(1,n): p=lerp(e,g,k/n); out.append((p[0],p[1]+(H*.075 if k%2 else -H*.045)*r.uniform(.7,1.3)))
        return out
    e,g=lerp(T,L,sf),at(sf*1.12); s.path(pl([T,e]+zig(e,g,5)+[g]+[p for p in ridge[::-1] if y<p[1]<g[1]]),snow)
    e,g2=lerp(T,Q,sf*.92),g; s.path(pl([T,e]+zig(e,g2,5)+[g2]+[p for p in ridge[::-1] if y<p[1]<g2[1]]),snow2)
for a in ((70,470,640,260,230,1),(250,505,640,200,220,2),(520,492,640,190,210,3),(700,520,640,190,190,4),(905,474,640,220,240,5),(1110,505,640,200,220,6),(1290,455,640,240,260,7),(1500,480,640,220,230,8)):
    peak(*a[:5],'#d4beff','#b295f5','#fff6fd','#e6d6ff',.36,a[5])
for a in ((150,452,700,300,260,11),(585,486,700,210,200,12),(1010,440,700,280,270,14),(1330,470,700,240,260,15)):
    peak(*a[:5],'#9c7df4','#7253da','#ffffff','#c4c3ff',.46,a[5])

# ================================================================== the valley floor, in true perspective
VX,HY,CH=735,420,580
def G(X,Z): return (VX+1000*X/Z,HY+CH/Z)
s.rect(-2,600,1604,404,s.grad('#c8f9da','#6fe3b6','#37cba0','#22b593'))
A,LZ,Z0=.235,.5,.96                           # helix: half width, length of half a turn, first crossing
def hx(Z,sg): return sg*A*sin(pi*(Z-Z0)/LZ)
def strip(sg,hw,z0,z1,n=30):
    lf,rt=[],[]
    for k in range(n+1):
        Z=1/(1/z0+(1/z1-1/z0)*k/n); X=hx(Z,sg); m=sg*A*pi/LZ*cos(pi*(Z-Z0)/LZ); q=math.hypot(1,m); nx,nz=1/q,-m/q
        lf.append(G(X-nx*hw,Z-nz*hw)); rt.append(G(X+nx*hw,Z+nz*hw))
    return sm(lf)+'L'+sm(rt[::-1])[1:]+'Z'
def pines(L,col,lit=None):
    """small fir trees: (x, foot y, height); left half lit, right half in shade"""
    d=e=''
    for x,y,h in L:
        for a,b,w in ((0,.52,.30),(.26,.78,.235),(.52,1,.17)):
            d+=f'M{f1(x-w*h)} {f1(y-a*h)}L{f1(x)} {f1(y-b*h)}L{f1(x+w*h)} {f1(y-a*h)}Z'; e+=f'M{f1(x)} {f1(y-b*h)}L{f1(x+w*h)} {f1(y-a*h)}L{f1(x+.03*h)} {f1(y-a*h)}Z'
    s.path(d,col); s.path(e,darken(col,.26))
def ridge(pts,col,trees=None,h=22,step=15,tcol=None,edge=True,seed=3):
    """a hill whose top line runs through pts, with a row of firs along it"""
    r=random.Random(seed); xs=[p[0] for p in pts]
    if trees:
        L=[]; x=trees[0]
        while x<trees[1]:
            i=max(j for j in range(len(pts)-1) if pts[j][0]<=x); u=(x-pts[i][0])/(pts[i+1][0]-pts[i][0]); u=u*u*(3-2*u)*.4+u*.6
            q=.62+.5*sin(x*.021+seed)+.28*sin(x*.053+2*seed)
            if q>.12: L.append((x,pts[i][1]+(pts[i+1][1]-pts[i][1])*u+h*.16,h*(.62+.62*min(1,q))*r.uniform(.85,1.15)))
            x+=step*r.uniform(.6,1.2)
        pines(L,tcol or darken(col,.2))
    s.path(sm(pts)+f'L{f1(pts[-1][0])} 1010L{f1(pts[0][0])} 1010Z',col)
    if edge: s.path(sm(pts),stroke=lighten(col,.35),sw=5)

ridge([(-20,566),(110,584),(260,602),(420,596),(560,606),(690,618),(780,618),(900,600),(1050,594),(1210,600),(1390,582),(1500,574),(1620,560)],'#56d3b4',(-10,1615),26,11,'#2fa79a',edge=False)
s.path(sm([(-20,640),(180,628),(420,622),(640,612),(735,610),(840,612),(1060,622),(1330,632),(1620,640)])+'V1010H-20Z',s.grad('#c4f7d2','#7fe8ba','#41d0a2','#25b793'))
# meadows
for q,col in (([(330,700),(420,676),(560,672),(610,690),(560,716),(430,730)],'#a5f0b9'),([(870,668),(960,656),(1120,668),(1150,700),(1010,716),(900,700)],'#a5f0b9'),([(400,800),(480,770),(560,790),(540,850),(470,880),(390,850)],'#5bdcab'),([(960,770),(1040,750),(1120,790),(1090,850),(1010,850)],'#5bdcab')): s.path(sm(q,True),col)
ZF=2.98
s.path(strip(1,.064,.8,ZF),'#1fa98b'); s.path(strip(1,.050,.8,ZF),'#3a86ff'); s.path(strip(1,.028,.8,ZF),'#66b1ff')
s.path(strip(-1,.045,.8,ZF),'#1fa98b')
# flower rows between river and path: they are the rungs of the ladder. Colors come in the true pairs, A with T and C with G,
# and from near to far they spell the end of the example in the paper's Figure 1b
SEQ='GCTATCATGCTTGCAG'; PAIR={'A':'T','T':'A','C':'G','G':'C'}; rows=[]
for j,fr in enumerate(((.17,.33,.5,.67,.84),(.2,.4,.6,.8),(.22,.41,.59,.78),(.26,.5,.74))):
    for f in fr: rows.append(Z0+(j+f)*LZ)
for Z,ch in list(zip(rows,SEQ))[::-1]:
    w=abs(hx(Z,1))-.074; sd=1 if hx(Z,1)>0 else -1
    if w<.02: continue
    dz=.021
    for a0,a1,q in ((-w,-.004,COL[ch]),(.004,w,COL[PAIR[ch]])):
        s.path(pl([G(a0,Z-dz),G(a1,Z-dz),G(a1,Z+dz),G(a0,Z+dz)]),'#159a7f')
        n=max(2,int((a1-a0)*Z/.0185/Z)); r=9.4/Z
        for m in range(n): x,y=G(a0+(a1-a0)*(m+.5)/n,Z); s.circle(x,y-r*.55,r,darken(q,.12)); s.circle(x-r*.16,y-r*.75,r*.72,lighten(q,.14))
for z0,z1,o in ((1.06,1.12,.012),(1.16,1.20,-.016),(1.26,1.33,.010),(1.38,1.41,-.010),(1.54,1.60,.008),(1.68,1.74,-.010),(1.83,1.88,.008),(2.08,2.16,0),(2.24,2.31,.006),(2.60,2.70,0)):
    ps=[G(hx(z0+(z1-z0)*k/6,1)+o,z0+(z1-z0)*k/6) for k in range(7)]; s.path(sm(ps),stroke='#d8efff',sw=7.5/z0)
s.path(strip(-1,.032,.8,ZF),'#fff0cd')
for j in range(1,4):                          # wooden bridges where the path crosses the river
    z=Z0+j*LZ; s.path(strip(-1,.044,z-.062,z+.062,14),'#9a4a2f'); s.path(strip(-1,.034,z-.062,z+.062,14),'#ef9f5c')

def boat(x,y,w):
    with s.at(x,y,w/50): s.ellipse(2,3,30,5,'#2a62d8'); s.path('M-26 -10H26C22 2 14 6 0 6S-22 2 -26 -10Z','#ff5c8a'); s.path('M4 6C16 5 22 2 26 -10H12C12 -2 10 4 4 6Z','#c93f72'); s.rect(-3,-54,4,46,'#7a452c'); s.path('M3 -54C22 -40 26 -26 25 -15H3Z','#ffffff'); s.path('M-5 -48C-18 -36 -22 -26 -22 -15H-5Z','#ffc93c')
def bus(x,y,w,rot=0):
    with s.at(x,y,w/60,rot): s.ellipse(2,2,34,5,'#cbb48a'); s.rect(-30,-30,60,28,'#ffc93c',r=7); s.path('M30 -14V-9a7 7 0 0 1 -7 7H-23a7 7 0 0 1 -6 -4C6 -4 24 -6 30 -14Z','#dfa229'); [s.rect(-25+j*13.500,-25,11,10,'#3a2389',r=2) for j in range(4)]; [(s.circle(q,-1,6.500,INK),s.circle(q,-1,2.600,'#ffffff')) for q in (-16,17)]
def chalet(x,y,w,roof,flip=False):
    """tiny house: gable front, side wall, big roof"""
    with s.at(x,y,w/60,0,flip):
        s.ellipse(8,1,44,7,'#127f70',opacity=.5); s.rect(-24,-30,30,30,'#fff3dc'); s.rect(6,-30,30,30,'#e2c9d8'); s.poly([(-24,-30),(-9,-48),(6,-30)],'#fff3dc')
        s.poly([(-9,-54),(24,-54),(42,-28),(8,-28)],roof); s.poly([(-9,-54),(-30,-28),(-24,-26),(-9,-45),(8,-26),(10,-29)],darken(roof,.25)); s.rect(-15,-18,11,18,'#8a4a35',r=2); s.rect(14,-21,14,11,'#ffd76b',r=2); s.circle(-9,-33,4,'#5b3df0')
def cow(x,y,w,flip=False):
    with s.at(x,y,w/40,0,flip):
        for v in (-11,-5,8,13): s.rect(v-1.800,-9,3.600,10,'#8a5a48')
        s.path('M-16 -20Q-17 -8 -11 -7H12Q18 -9 16 -20Q0 -24 -16 -20Z','#fff8ee'); s.path('M-8 -21.500Q-4 -10 4 -13Q9 -17 8 -21.500Z','#8a4a35'); s.path('M14 -20L20 -27L27 -23L29 -16L22 -14L15 -15Z','#8a4a35'); s.rect(24,-20,7,7,'#ffb3a8',r=3)
for q in ((262,682,40,'#7d5cf5'),(498,662,30,'#ff5c8a'),(548,676,34,'#7d5cf5'),(468,690,42,'#ff8a4a'),(545,712,46,'#ff5c8a'),(940,664,30,'#ff8a4a'),(936,756,44,'#7d5cf5'),(1040,812,50,'#ff5c8a'),(972,812,60,'#ff8a4a')): chalet(*q)
pines([(214,680,40),(232,692,48),(300,688,44),(316,680,32),(442,676,34),(594,690,34),(577,662,26),(612,668,24),(503,720,46),(604,734,46),(905,664,28),(985,664,34),(1008,670,30),(906,772,40),(1082,804,48),(1010,846,56),(926,828,52),(972,760,34)],'#17a08a')
for q in ((350,722,31),(414,706,30,True),(520,776,42,True),(484,836,50)): cow(*q)

boat(938,898,52); bus(553,884,54,0)

# ================================================================== the cable, sagging across the whole valley
def yc(x): u=(x-740)/790; return 166-(96 if x<740 else 116)*u*u
top=[(x,yc(x)-2.6-(x/1600)*1.6) for x in range(-20,1640,40)]; bot=[(x,yc(x)+2.6+(x/1600)*1.6) for x in range(-20,1640,40)]
CABLE=pl(top+bot[::-1]); CABLIT=sm([(x,yc(x)-2.4-(x/1600)*1.2) for x in range(-20,1640,60)])

SK=['#8d5a3b','#f1c19b','#c68642','#5c3a26','#e0a47c']
def head(x,y,skin,kind,hair,look=1,k=1,hat=None,mouth='o'):
    """a passenger behind the glass, eyes turned toward the cloud"""
    with s.at(x,y,k):
        s.path('M-34 62C-34 34 -20 26 0 26S34 34 34 62Z',hat or '#5b3df0'); s.rect(-8,14,16,18,darken(skin,.18),r=6)
        if kind=='puffs': s.circle(-25,-17,15,hair); s.circle(25,-17,15,hair)
        if kind=='long': s.path('M-29 4C-34 -36 34 -36 29 4L33 36H-33Z',hair)
        if kind=='curly': [s.circle(24*cos(a),-6+24*sin(a),13,hair) for a in [pi*(.92+j*.232) for j in range(6)]]
        if kind=='bun': s.circle(3,-36,12,hair)
        s.ellipse(0,0,25,26,skin)
        if kind in('short','bun','puffs','curly'): s.path('M-26.500 1C-29 -39 29 -39 26.500 1C20 -8 14 -14 2 -14S-20 -8 -26.500 1Z',hair)
        if kind=='long': s.path('M-27 6C-30 -36 30 -36 27 6C22 -12 6 -16 -6 -18C-10 -8 -20 -2 -27 6Z',hair)
        if kind=='beanie': s.path('M-28 -6C-30 -44 30 -44 28 -6Z',hair); s.rect(-31,-13,62,13,lighten(hair,.5),r=6.5); s.circle(0,-39,9,lighten(hair,.5))
        for sx in (-1,1): s.circle(sx*9+look*4,1,4.6,NIGHT); s.circle(sx*9+look*4-1.5,-.8,1.6,'#ffffff')
        s.ellipse(-15+look*3,9,5,3.4,'#ff7d8f',opacity=.65); s.ellipse(15+look*3,9,5,3.4,'#ff7d8f',opacity=.65)
        if mouth=='o': s.ellipse(look*4,13,4.2,5,'#7a1f3f')
        else: s.path(f'M{look*4-7} 11q7 8 14 0',stroke=NIGHT,sw=3.4)

BODY='M-60 62H60C90 62 99 98 102 152C105 216 92 286 46 286H-46C-92 286 -105 216 -102 152C-99 98 -90 62 -60 62Z'
GLASS='M-80 90H80C87 108 91 130 92.500 150H-92.500C-91 130 -87 108 -80 90Z'
s.defs.append(f'<clipPath id="northwestern-liu-1-glass"><path d="{GLASS}"/></clipPath>')
def cabin(x,w,letter,who=(),tilt=0):
    k=w/204; q=COL[letter]; dk=darken(q,.2); lt=lighten(q,.42)
    with s.at(x,yc(x),k,tilt):
        s.path('M0 4C22 14 22 30 0 48',stroke=INK,sw=13); s.path('M-2 6C17 15 17 30 -4 46',stroke='#8f7df0',sw=3.500)         # hanger
        s.rect(-27,-7,54,17,INK,r=8); s.circle(-15,-8,9,'#6a52d8'); s.circle(15,-8,9,'#6a52d8'); s.circle(-15,-8,3.500,'#e6deff'); s.circle(15,-8,3.500,'#e6deff')
        s.path('M-70 74C-68 48 -46 42 0 42S68 48 70 74Z','#f7f2ff'); s.path('M10 42C50 43 68 49 70 74H34C34 58 28 46 10 42Z','#c9bcf5')          # roof
        s.path(BODY,q); s.path('M60 62C90 62 99 98 102 152C105 216 92 286 46 286H4C48 272 72 214 72 152C72 104 64 76 46 62Z',dk)
        s.path(GLASS,s.grad('#dff6ff','#9ad6ff'))
        s.raw('<g clip-path="url(#northwestern-liu-1-glass)">')
        for h in who: head(**h)
        s.path('M-76 80L-102 156H-80L-58 80Z','#ffffff',opacity=.45); s.path('M78 80L62 156H72L86 80Z','#ffffff',opacity=.45); s.raw('</g>')
        s.path(GLASS,stroke=darken(q,.34),sw=7)
        s.path('M-90 178C-88 214 -82 240 -70 256',stroke=lt,sw=9)
        s.rect(-52,280,104,15,INK,r=7.500)
        s.label(-3,216,letter,size=158,weight=900,color=INK)
H=lambda x,y,sk,kind,hair,look,**k: dict(x=x,y=y,skin=SK[sk],kind=kind,hair=hair,look=look,**k)
s.path(CABLE,INK); s.path(CABLIT,stroke='#9c8bff',sw=2.500)
cabin(93,140,'C',[H(-6,128,0,'puffs','#2a1838',1,hat='#ffc93c')],-2)
cabin(265,152,'T',[H(-38,130,1,'beanie','#5b3df0',1,hat='#1fd1a0'),H(36,132,3,'short','#1d1238',1,hat='#ffc93c',mouth='s')],1.500)
cabin(452,166,'T',[H(6,128,4,'long','#a8431f',1,hat='#47b5ff')],-1)
cabin(1014,186,'C',[H(-32,130,2,'bun','#2a1838',-1,hat='#ff5c8a',mouth='s'),H(38,128,1,'curly','#e08a2e',-1,hat='#1fd1a0')],1)
cabin(1229,202,'A',[H(-8,127,3,'curly','#1d1238',-1,hat='#ffc93c')],-1.500)
cabin(1462,218,'G',[H(-40,130,1,'short','#7a3d1a',-1,hat='#5b3df0',mouth='s'),H(34,128,0,'beanie','#19b39a',-1,hat='#ff5c8a')],1)

# ================================================================== the cloud that hides one cabin
def puff(cs,dx,dy,col): s.raw(f'<g fill="{col}">'+''.join(f'<circle cx="{f1(x+dx)}" cy="{f1(y+dy)}" r="{f1(r)}"/>' for x,y,r in cs)+'</g>')
CX=736; k=1; s.path(f'M{CX} {yc(CX)+4}C{CX+20} {yc(CX)+14} {CX+20} {yc(CX)+30} {CX} {yc(CX)+48}',stroke=INK,sw=13); s.rect(CX-25,yc(CX)-7,50,16,INK,r=8)
for d in (-14,14): s.circle(CX+d,yc(CX)-8,8.5,'#6a52d8'); s.circle(CX+d,yc(CX)-8,3.3,'#e6deff')
CLD='M588 420C556 420 540 396 548 370C552 350 568 340 586 340C574 300 600 270 638 274C650 232 692 212 732 222C770 206 816 222 828 262C864 258 892 284 888 318C914 324 924 350 914 374C908 392 894 402 878 402C870 436 836 452 806 438C784 470 726 474 700 446C668 462 622 454 612 420Z'
s.raw(f'<g transform="translate(6 13)">'); s.path(CLD,'#a58cf5'); s.raw('</g>'); s.path(CLD,'#ffffff')
s.path('M588 420C556 420 540 396 548 370C552 392 574 404 598 396C604 428 654 440 690 418C716 448 782 446 806 412C836 428 868 412 874 380C894 380 912 368 917 350C920 360 918 368 914 374C908 392 894 402 878 402C870 436 836 452 806 438C784 470 726 474 700 446C668 462 622 454 612 420Z','#d9cbff')
s.path('M646 300C652 268 684 250 714 258M600 366C590 352 598 336 614 334M842 292C856 292 866 300 868 314',stroke='#e6dcff',sw=8)
s.label(733,336,'?',size=212,weight=900,color='#5b3df0')

# ================================================================== right: the slope, the station hut and its deck
SL=[(1625,690),(1500,694),(1390,712),(1282,752),(1180,820),(1108,905),(1050,1015)]
s.path(sm(SL)+'L1625 1015Z',s.grad('#17a493','#0f8783')); s.path(sm(SL),stroke='#6be0bd',sw=6)
def fir(x,y,h,lit='#1aa597',dk='#0c7a78',n=5,trunk='#7a452c'):
    """big fir: tiers with a ragged hem, lit from the left"""
    s.rect(x-h*.035,y-h*.16,h*.07,h*.16,trunk); s.rect(x,y-h*.16,h*.035,h*.16,darken(trunk,.3))
    for i in range(n-1,-1,-1):
        u=i/(n-1); ay,by,w=y-h*(1-.66*u*.98),y-h*(.72-.60*u),h*(.105+.165*u); m=3+i; hem=[]
        for j in range(m+1): hem.append((x-w+2*w*j/m,by+h*.012*(1-abs(2*j/m-1))*2.5)); 
        q=f'M{f1(x)} {f1(ay)}Q{f1(x-w*.34)} {f1(ay+(by-ay)*.62)} {f1(hem[0][0])} {f1(hem[0][1])}'
        for (x0,y0),(x1,y1) in zip(hem,hem[1:]): q+=f'Q{f1(x0+(x1-x0)*.18)} {f1(y0+h*.032)} {f1((x0+x1)/2)} {f1((y0+y1)/2-h*.006)}Q{f1(x1-(x1-x0)*.2)} {f1(y1+h*.034)} {f1(x1)} {f1(y1)}'
        s.path(q+f'Q{f1(x+w*.34)} {f1(ay+(by-ay)*.62)} {f1(x)} {f1(ay)}Z',lit)
        q=f'M{f1(x)} {f1(ay)}Q{f1(x+w*.10)} {f1(ay+(by-ay)*.7)} {f1(x-w*.05)} {f1(by+h*.024)}'
        hh=[(x+w*(2*j/m-1),by+h*.012*(1-abs(2*j/m-1))*2.5) for j in range(m+1)]; hh=[(x-w*.05,by+h*.024)]+[g for g in hh if g[0]>x+w*.04]
        for (x0,y0),(x1,y1) in zip(hh,hh[1:]): q+=f'Q{f1(x0+(x1-x0)*.18)} {f1(y0+h*.032)} {f1((x0+x1)/2)} {f1((y0+y1)/2-h*.006)}Q{f1(x1-(x1-x0)*.2)} {f1(y1+h*.034)} {f1(x1)} {f1(y1)}'
        s.path(q+f'Q{f1(x+w*.34)} {f1(ay+(by-ay)*.62)} {f1(x)} {f1(ay)}Z',dk)
fir(1352,800,200); fir(1300,836,130)
W1,W2='#d9804a','#b05a35'
s.rect(1396,540,220,340,W1)
for k in range(9): s.rect(1396,566+k*37,220,5,W2)
s.rect(1396,540,220,40,'#7d3a2c')                                                             # shade under the eave
s.poly([(1322,560),(1424,448),(1614,448),(1614,560)],'#d8407c'); d=''
for j,(yy,x0) in enumerate(((478,1396),(504,1372),(530,1349))):
    x=x0+(12 if j%2 else 0)
    while x<1614: d+=f'M{x} {yy}a13 15 0 0 0 26 0'; x+=26
s.path(d,'none','#a42a62',5); s.rect(1312,552,304,18,'#8c2456',r=5); s.rect(1312,552,304,7,'#ff7fae',r=3)
s.path('M1404 476C1392 474 1392 458 1402 450L1414 438C1420 432 1428 430 1436 430H1614V478C1604 486 1594 484 1586 476C1576 490 1558 488 1550 476C1538 492 1518 490 1508 476C1498 488 1482 488 1472 476C1460 492 1442 490 1434 476C1426 484 1412 484 1404 476Z','#ffffff')
s.path('M1404 476C1398 475 1395 470 1395 465C1404 472 1424 472 1434 464C1442 476 1460 478 1472 464C1482 474 1498 474 1508 464C1518 478 1538 478 1550 464C1558 476 1576 476 1586 464C1594 472 1604 474 1614 466V478C1604 486 1594 484 1586 476C1576 490 1558 488 1550 476C1538 492 1518 490 1508 476C1498 488 1482 488 1472 476C1460 492 1442 490 1434 476C1426 484 1412 484 1404 476Z','#cfc6ff')
# four letter cards on hooks: Chip took the G
s.rect(1450,600,148,186,NIGHT,r=14,opacity=.28); s.rect(1444,592,148,186,'#6b4cf0',r=14); s.rect(1451,599,134,172,'#3a2389',r=9)
def card(x,y,w,h,ch,rot=0,size=None,head=None):
    with s.at(x,y,1,rot):
        s.rect(-w/2+5,-h/2+8,w,h,NIGHT,r=w*.12,opacity=.3); s.rect(-w/2,-h/2,w,h,'#ffffff',r=w*.12); s.rect(-w/2+w*.055,-h/2+w*.055,w*.89,h-w*.11,COL[ch],r=w*.08)
        s.path(f'M{f1(w*.445)} {f1(-h*.2)}V{f1(h/2-w*.135)}a{f1(w*.08)} {f1(w*.08)} 0 0 1 {f1(-w*.08)} {f1(w*.08)}H{f1(-w*.3)}C{f1(w*.1)} {f1(h*.4)} {f1(w*.36)} {f1(h*.16)} {f1(w*.445)} {f1(-h*.2)}Z',darken(COL[ch],.13))
        s.label(0,h*.03 if not head else h*.12,ch,size=size or w*.86,weight=900)
        if head: s.label(0,-h*.355,head,size=33,weight=700)
for x,y,ch,r in ((1484,641,'A',-3),(1551,643,'C',3),(1552,725,'T',-2)): card(x,y,55,69,ch,r); s.circle(x,y-35,5,'#ffe9a8')
s.path('M1458 692h52v66h-52Z',stroke='#8f7df0',sw=5,dash='10 9'); s.circle(1484,688,5,'#ffe9a8')
# deck
s.path('M1150 920L1256 1010H1282L1176 920ZM1370 920L1460 1010H1488L1396 920Z','#8a4630')
s.poly([(1118,866),(1614,866),(1614,898),(1096,898)],'#f6b475')
for k in range(8): s.line(1176+k*62,868,1162+k*64,896,'#cf7c46',4)
s.rect(1096,896,520,28,'#bd6539',r=5); s.rect(1096,896,520,8,'#ea9a58',r=4)
s.rect(1404,558,22,318,'#f0a562'); s.rect(1416,558,10,318,'#b05a35'); s.path('M1404 612L1346 562H1372L1404 590Z','#b05a35')
# geranium box
def flowers(x0,x1,y,n,seed,cols=('#ff5c8a','#ff8fb3','#ffffff','#ffc93c'),r0=10):
    r=random.Random(seed)
    for j,q in enumerate(('#0d8575','#1fb08f','#35d3a6')):
        d=''
        for k in range(n):
            x,yy,a=x0+(x1-x0)*(k+r.random())/n,y+r.uniform(2,12)-j*3,r.uniform(-2.7,-.45); L=r0*r.uniform(1.7,2.4); u,v=cos(a),sin(a); w=L*.3
            d+=f'M{f1(x)} {f1(yy)}Q{f1(x+u*L*.45-v*w)} {f1(yy+v*L*.45+u*w)} {f1(x+u*L)} {f1(yy+v*L)}Q{f1(x+u*L*.45+v*w)} {f1(yy+v*L*.45-u*w)} {f1(x)} {f1(yy)}Z'
        s.path(d,q)
    for k in range(n):
        x,yy,q=x0+(x1-x0)*(k+.5)/n+r.uniform(-4,4),y-r.uniform(4,24),cols[r.randrange(len(cols))]; z=r0*r.uniform(.8,1.15)
        for a in range(5): s.circle(x+z*.62*cos(a*1.257-.3),yy+z*.62*sin(a*1.257-.3),z*.56,q)
        s.circle(x,yy,z*.36,'#ffc93c' if q!='#ffc93c' else '#ff8a4a')
s.rect(1456,824,160,48,'#6b4cf0',r=6); s.rect(1456,824,160,12,'#8f7df0',r=6); s.rect(1456,858,160,14,'#4a30cf',r=6); flowers(1458,1614,822,10,5)
flowers(1110,1590,984,19,8,r0=11)

# ================================================================== Chip leans out over the valley and holds up the guess
X,Y,Z_,RT=1212,690,250,-13; K=Z_/200; PK='#ff5c8a'; PKD=darken(PK,.12); a_=math.radians(RT)
def loc(u,v): return (X+K*(u*cos(a_)-v*sin(a_)),Y+K*(u*sin(a_)+v*cos(a_)))
def shoe(x,y,rot,flip,col='#ffc93c'):
    with s.at(x,y,K,rot,flip): s.path('M-20 0a24 22 0 0 1 48 0Z',col); s.rect(-22,-3,52,8,darken(col,.3),r=4)
s.ellipse(1206,886,92,11,NIGHT,opacity=.22)
hl,hr=loc(-38,92),loc(38,92)
s.path(f'M{f1(hr[0])} {f1(hr[1])}Q{f1(hr[0]+16)} {f1(hr[1]+38)} {f1(hr[0]+58)} {f1(hr[1]+40)}',stroke=PKD,sw=17*K); shoe(hr[0]+74,hr[1]+28,-72,False)
s.path(f'M{f1(hl[0])} {f1(hl[1])}Q{f1(hl[0]-10)} {f1(hl[1]+30)} {f1(hl[0]-6)} {f1(884-20)}',stroke=PKD,sw=17*K); shoe(hl[0]-8,882,0,True)
sl,sr=loc(-92,18),loc(92,18); HL,HR=(988,698),(1415,634)
s.arm(*sr,1376,712,*HR,Z_,PK); s.arm(*sl,1034,786,*HL,Z_,PK)
s.raw(f'<g clip-path="{s.clip(chr(60)+"path d="+chr(34)+pl([loc(-400,101),loc(400,101),loc(400,-400),loc(-400,-400)])+chr(34)+"/>")}">')
s.chip(X,Y,Z_,pose='stand',mood='joy',color=PK,arms=False,rotate=RT,look=(-6,-1),shadow=False); s.raw('</g>')
with s.at(X,Y,K,RT):                          # felt hat with a feather
    s.path('M40 -132C70 -158 104 -166 132 -156C122 -132 88 -112 50 -116Z','#1fd1a0'); s.path('M48 -122C78 -142 102 -152 124 -153',stroke='#eafff6',sw=4); s.path('M92 -158l-2 13M74 -151l0 14M104 -133l-12 -8M86 -124l-12 -8',stroke='#0fa37d',sw=4)
    s.path('M-64 -102C-64 -142 -48 -170 -24 -167C-10 -156 8 -154 22 -167C48 -170 64 -140 66 -102Z','#5b3df0'); s.path('M22 -167C48 -170 64 -140 66 -102H30C42 -126 40 -150 22 -167Z','#3f27bd')
    s.path('M-63 -115C-28 -104 28 -104 65 -115L66 -97C28 -88 -28 -88 -64 -97Z','#ffc93c'); s.path('M-98 -103C-62 -80 62 -80 100 -105C106 -96 98 -85 84 -81C44 -70 -44 -70 -82 -81C-97 -85 -104 -94 -98 -103Z','#7657ff'); s.path('M26 -87C62 -89 84 -96 100 -105C106 -96 98 -85 84 -81C66 -76 48 -73 26 -72Z','#4a30cf')
s.glove(*HR,Z_)
card(974,592,174,212,'G',-7,156,'My guess')
s.glove(*HL,Z_)

# ================================================================== left foreground: firs, and two marmots who watch the cloud too
FG=[(-20,776),(90,784),(210,822),(330,884),(410,950),(446,1015)]
s.path(sm(FG)+'L-20 1015Z',s.grad('#12988d','#0b6f73')); s.path(sm(FG),stroke='#5bd9b7',sw=6)
fir(116,900,230); fir(22,930,384)
M1,M2,M3,M4='#c07a42','#98592f','#f7d6a2','#7a452c'
with s.at(196,934,.84):                       # the small one points at the cloud
    s.ellipse(4,2,56,9,NIGHT,opacity=.25); s.path('M-44 0C-58 -36 -48 -78 -26 -96H26C48 -78 56 -36 44 0Z',M1); s.path('M26 -96C48 -78 56 -36 44 0H14C34 -26 36 -68 12 -96Z',M2); s.ellipse(0,-36,25,34,M3); s.ellipse(-20,0,20,9,M4); s.ellipse(20,0,20,9,M4)
    s.path('M-30 -78C-48 -62 -44 -42 -24 -38',stroke=M2,sw=13); s.circle(-22,-38,8.500,M4)
    s.circle(-34,-150,11,M4); s.circle(34,-150,11,M4); s.path('M-46 -116C-46 -148 -24 -160 0 -160S46 -148 46 -116C46 -90 26 -80 0 -80S-46 -90 -46 -116Z',M1); s.path('M30 -152C42 -144 46 -132 46 -116C46 -90 26 -80 0 -80C-10 -80 -20 -82 -28 -86C20 -86 38 -112 30 -152Z',M2)
    s.ellipse(4,-100,24,17,M3); s.ellipse(6,-110,8,6,NIGHT); s.path('M-6 -100H18C17 -86 12 -82 6 -82S-5 -86 -6 -100Z','#7a1f3f'); s.rect(0,-101,12,8,'#ffffff',r=2)
    for x in (-17,25): s.ellipse(x,-124,9,11.500,'#ffffff'); s.circle(x+3,-127,6,NIGHT); s.circle(x+1,-130,2.200,'#ffffff')
    s.path('M34 -76C56 -80 66 -98 72 -124',stroke=M1,sw=14); s.circle(73,-130,9.500,M4); s.line(75,-132,80,-147,M4,7)
with s.at(332,964,1.12):                      # the big one looks through a spyglass
    s.ellipse(8,2,66,10,NIGHT,opacity=.25); s.path('M34 -6C62 0 84 -14 84 -38C70 -50 46 -42 34 -24Z',M4)
    s.path('M30 -100C76 -84 96 -104 82 -166',stroke=M4,sw=15)
    s.path('M-46 0C-62 -40 -54 -92 -30 -114H30C52 -92 60 -40 46 0Z',M1); s.path('M30 -114C52 -92 60 -40 46 0H14C36 -30 40 -80 14 -114Z',M2); s.ellipse(-2,-44,27,42,M3)
    s.ellipse(-22,0,23,10,M4); s.ellipse(24,0,23,10,M4)
    with s.at(0,-138,1,-16):
        s.circle(-30,-28,11,M4); s.circle(-29,-27,5.500,'#e8a07a'); s.path('M-44 2C-46 -30 -20 -44 4 -42C28 -40 42 -26 45 -8C56 -4 62 6 58 16C50 32 26 36 2 36C-26 36 -42 26 -44 2Z',M1); s.path('M-28 26C-8 36 40 36 58 16C50 32 26 36 2 36C-12 36 -22 33 -28 26Z',M2)
        s.path('M12 4C30 -8 56 -6 59 8C60 26 40 34 16 34C2 32 0 14 12 4Z',M3); s.ellipse(55,2,8.500,7,NIGHT); s.path('M53 9Q48 20 32 19',stroke=NIGHT,sw=3.500); s.rect(38,18,11,11,'#ffffff',r=2); s.ellipse(4,16,8.500,6,'#ff8f9f',opacity=.8)
        s.path('M-14 -8q8 -8 17 0',stroke=NIGHT,sw=5)
        with s.at(24,-14,1,-9):
            s.rect(-8,-9,42,18,'#3f27bd',r=5); s.rect(28,-13,42,26,'#5b3df0',r=4); s.rect(28,2,42,11,'#4a30cf',r=4); s.path('M66 -17h32v34h-32Z','#6f52ff'); s.path('M66 4h32v13h-32Z','#5238d8'); s.rect(-12,-12,9,24,'#ffc93c',r=3); s.rect(28,-14,8,28,'#ffc93c',r=3); s.rect(64,-18,8,36,'#ffc93c',r=3); s.rect(92,-20,10,40,'#ffc93c',r=3); s.ellipse(103,0,6,18,'#c9f0ff')
    s.circle(83,-170,11,M4); s.path('M-32 -98C-58 -84 -62 -58 -44 -40',stroke=M2,sw=15); s.circle(-41,-37,10,M4)
flowers(14,262,984,11,3,r0=12); flowers(376,436,996,4,4,r0=10)

# ================================================================== the few words: clue banners pulled by birds toward the cloud
def bird(x,y,col,flip=False,k=1):
    with s.at(x,y,k,-6 if not flip else 6,flip):
        s.poly([(-34,4),(-66,-8),(-58,8),(-70,18),(-32,16)],darken(col,.28)); s.path('M-38 10C-24 -14 10 -22 32 -10C46 -2 42 18 22 24C0 30 -24 26 -38 10Z',col); s.path('M-20 20C-6 26 12 26 24 18C12 34 -10 34 -20 20Z','#ffffff')
        s.path('M-2 2C-22 -8 -36 -30 -34 -46C-10 -42 14 -24 18 0Z',darken(col,.22)); s.path('M4 4C-8 -8 -16 -28 -10 -42C10 -34 26 -16 24 2Z',lighten(col,.32)); s.poly([(38,-4),(56,4),(38,9)],'#ffc93c'); s.circle(28,-2,3.600,NIGHT)
def banner(x,y,w,flip,col):
    sg=-1 if flip else 1; xe=x+sg*w/2; bx=xe+sg*96
    s.path(f'M{f1(xe)} {y-22}L{f1(bx-sg*20)} {y-4}L{f1(xe)} {y+22}',stroke=INK,sw=3.500)
    a,b=x-w/2,x+w/2; tl=a if not flip else b; q=-sg*34
    s.path(f'M{f1(a)} {y-29}C{f1(a+w*.3)} {y-37} {f1(a+w*.7)} {y-21} {f1(b)} {y-29}V{y+29}C{f1(a+w*.7)} {y+37} {f1(a+w*.3)} {y+21} {f1(a)} {y+29}Z','#fffaf0')
    s.poly([(tl,y-29),(tl+q,y-31),(tl+q*.45,y),(tl+q,y+27),(tl,y+29)],'#ffd9e6')
    s.label(x,y+1,'Clues',size=42); bird(bx,y-4,col,flip)
banner(364,76,150,False,'#ffc93c'); banner(1100,72,150,True,'#ff9a5c')
s.tag(722,480,'Hidden letter',fill='#5b3df0',size=40,color='#ffffff',pad=24)
s.save('/home/user/sky-book/art/northwestern-liu-1.svg')
