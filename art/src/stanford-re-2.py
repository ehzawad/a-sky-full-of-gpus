import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('stanford-re-2','tangerine',title='A path puzzle on a ski slope at night',
  desc='A violet ski slope on a starry night fills the picture like a page. Trails of footprints wind all over it, between a small hut at the top left and a big hut at the bottom right. Chip skis across it row by row. A headlamp lights one small patch of snow, and Chip draws the slope so far on a one-page notepad.')
c=s.c; cos,sin,pi,rad=math.cos,math.sin,math.pi,math.radians
INK=c.ink; R=random.Random(4)

# ================================================================== helpers
def spline(pts,n=22,close=False):
    p=([pts[-1]]+pts+pts[:2]) if close else ([pts[0]]+pts+[pts[-1]]); out=[]
    for i in range(1,len(p)-2):
        a,b,c_,d=p[i-1],p[i],p[i+1],p[i+2]
        for k in range(n):
            t=k/n; out.append(tuple(.5*((2*b[j])+(-a[j]+c_[j])*t+(2*a[j]-5*b[j]+4*c_[j]-d[j])*t*t+(-a[j]+3*b[j]-3*c_[j]+d[j])*t**3) for j in (0,1)))
    return out if close else out+[pts[-1]]
def dd(pts,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if close else '')
def bezc(p):
    """smooth curve through points, without its starting M"""
    n=len(p); g=lambda i:p[max(0,min(n-1,i))]; d=''
    for i in range(n-1): a,b,c_,e=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(c_[0]-a[0])/6)} {f1(b[1]+(c_[1]-a[1])/6)} {f1(c_[0]-(e[0]-b[0])/6)} {f1(c_[1]-(e[1]-b[1])/6)} {f1(c_[0])} {f1(c_[1])}'
    return d
def bez(p): return f'M{f1(p[0][0])} {f1(p[0][1])}'+bezc(p)
def hull(pts):
    pts=sorted(set(pts)); cr=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); out=[]
    for seq in (pts,pts[::-1]):
        h=[]
        for p in seq:
            while len(h)>1 and cr(h[-2],h[-1],p)<=0: h.pop()
            h.append(p)
        out+=h[:-1]
    return out
def sym(name,draw):
    n=len(s.out); draw(); s.defs.append(f'<g id="{name}">'+''.join(s.out[n:])+'</g>'); del s.out[n:]
def use(name,x,y,k=1,flip=False,rot=0): s.raw(f'<use href="#{name}" transform="translate({f1(x)} {f1(y)})'+(f' rotate({f1(rot)})' if rot else '')+f' scale({-k if flip else k:.3f} {k:.3f})"/>')
size=lambda y: .50+.70*(y-200)/750                                 # things get bigger towards the reader

# ================================================================== night sky with the last glow of the sunset
s.rect(-2,-2,1604,262,s.grad('#240c48','#5b1a66','#b82a62','#f2553f','#ffa04f'))
for _ in range(90):
    x,y=R.uniform(0,1600),R.uniform(4,150); 
    if 440<x<1270 and 34<y<146: continue
    q=R.uniform(1.6,3.6); s.circle(x,y,q,'#ffe9f0' if R.random()<.7 else '#ffd98a',opacity=f1(.45+.55*(1-y/170)))
for x,y,r in ((95,62,13),(505,24,9),(1320,44,12),(1548,40,10),(1420,120,8)): s.path(f'M{x} {y-r}Q{x} {y} {x+r} {y}Q{x} {y} {x} {y+r}Q{x} {y} {x-r} {y}Q{x} {y} {x} {y-r}Z','#fff3d6')
s.circle(330,84,74,'#ffe9b0',opacity=.12); s.circle(330,84,58,'#ffe9b0',opacity=.18); s.moon(330,84,43,'#fff1c4')
# far mountains
def peak(pts,col,lit):
    s.poly(pts+[(pts[-1][0],420),(pts[0][0],420)],col)
    for a,b in zip(pts,pts[1:]):
        if b[1]<a[1]: s.poly([a,b,(b[0]-(b[0]-a[0])*.10,b[1]+(a[1]-b[1])*.62),(b[0]-(b[0]-a[0])*.34,b[1]+(a[1]-b[1])*.52)],lit)
peak([(-40,210),(60,128),(120,170),(210,104),(300,190),(420,150),(520,205)],'#8f2a72','#e0566a')
peak([(1010,205),(1130,138),(1190,176),(1300,86),(1372,150),(1440,112),(1540,176),(1640,120)],'#8f2a72','#e0566a')
peak([(1120,215),(1230,158),(1290,192),(1392,140),(1490,200),(1570,160),(1660,210)],'#6a2378','#b83a72')

# ================================================================== the slope
TOP=[(-60,356),(40,288),(150,238),(280,204),(430,182),(600,170),(780,172),(960,180),(1130,198),(1290,230),(1430,276),(1550,332),(1680,410)]; RIDGE=spline(TOP)
def ridge(x): return next(q[1] for q in RIDGE if q[0]>=x)
s.path(bez(TOP)+'V1010H-60Z',s.grad('#8259e2','#6440c4','#4a28a2','#361a80'))
W_=random.Random(12)
def edge(t,b_,amp=1):
    """a wavering line from the ridge down to the reader"""
    y0=ridge(t)+3; return [(t+(b_-t)*v**1.15+W_.uniform(-1,1)*(8+46*v)*amp*(0<v<1),y0+(1012-y0)*v) for v in (0,.14,.30,.48,.68,.86,1)]
def rib(a,b,col): s.path(bez(a)+f'L{f1(b[-1][0])} {f1(b[-1][1])}'+bezc(b[::-1])+'Z',col)
def tone(q,k): return s.grad(mix('#8259e2',q,k),mix('#6440c4',q,k),mix('#4a28a2',q,k*.85),mix('#361a80',q,k*.7))
LIGHT,DARK_=tone('#b9a0ff',.13),tone('#1d0c5c',.17)
for t0,t1,t2,b0,b1,b2 in ((60,128,178,-400,-230,-90),(300,410,468,20,250,380),(560,690,722,470,690,760),(850,985,1040,900,1130,1230),(1150,1262,1330,1390,1640,1800)):
    m=edge(t1,b1); rib(edge(t0,b0),m,LIGHT); rib(m,edge(t2,b2),DARK_)
s.path(bez(TOP),stroke='#ffd2b8',sw=6)

# ---- ski track: Chip has read these rows already
ROWS=[196,228,266,312,366,430,506,598,787]                         # the last row stops at Chip's skis: nothing beyond has been read
def row(i,x,u): return ROWS[i]+max(0,ridge(x)-172)*max(0,1-i/6.5)+u*.42*(ROWS[min(i+1,8)]-ROWS[i])
def limit(i): return (1330,1470,1500,1524,1490)[i//2] if i%2==0 else (250,96,110,120)[i//2]
for ski_ in (0,1):                                                 # two skis: the outer one of a turn is the inner one of the next
    x0=330; d=''; low=lambda i: 8.5*size(ROWS[i])*((i+ski_)%2)
    for i in range(len(ROWS)):
        last=i==len(ROWS)-1; x1=170 if last else limit(i); pts=[(x0+(x1-x0)*u/8,row(i,x0+(x1-x0)*u/8,u/8)+low(i)) for u in range(9)]
        d+=(f'M{f1(pts[0][0])} {f1(pts[0][1])}' if not d else '')+bezc(pts)
        if not last:
            y0,y1=pts[-1][1],row(i+1,x1,0)+low(i+1); h=(1 if i%2==0 else -1)*(y1-y0)*(.80 if i<7 else .62); d+=f'C{f1(x1+h)} {f1(y0+abs(h)*.06)} {f1(x1+h)} {f1(y1-abs(h)*.02)} {f1(x1)} {f1(y1)}'
        x0=x1
    s.path(d,stroke='#9874ee',sw=3.4)

# ================================================================== warm light from the huts, under the footprints
s.defs.append('<linearGradient id="stre2glow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd08a" stop-opacity=".95"/><stop offset="1" stop-color="#ff9a6b" stop-opacity="0"/></linearGradient>'
              '<radialGradient id="stre2halo"><stop offset="0" stop-color="#ff9a7a" stop-opacity=".70"/><stop offset=".55" stop-color="#e07ab0" stop-opacity=".34"/><stop offset="1" stop-color="#b070d8" stop-opacity="0"/></radialGradient>')
def warm(x,y,w):
    L=x-w/2; s.ellipse(x+w*.1,y+w*.02,w*1.15,w*.44,'url(#stre2halo)')
    s.poly([(L+w*.14,y),(L+w*.39,y),(L+w*.56,y+w*.26),(L-w*.10,y+w*.26)],'url(#stre2glow)'); s.poly([(L+w*.57,y),(L+w*.87,y),(L+w*1.10,y+w*.22),(L+w*.62,y+w*.22)],'url(#stre2glow)')
warm(176,300,118); warm(1420,925,206)

# ================================================================== footprints
sym('stre2p',lambda:(s.ellipse(4.5,0,8,5.4,'currentColor'),s.ellipse(-9,0,4.4,4,'currentColor')))
def walk(pts,step=31):
    """boot prints along a trail: list of (x,y,angle,scale)"""
    q=spline(pts,40); out=[]; run=0; nxt=10; side=1
    for a,b in zip(q,q[1:]):
        l=math.dist(a,b)
        while run+l>=nxt:
            t=(nxt-run)/l; x,y=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t; an=math.atan2(b[1]-a[1],b[0]-a[0]); z=size(y); o=side*6.4*z; out.append((x-sin(an)*o,y+cos(an)*o*.8,math.degrees(an),z)); side=-side; nxt+=step*z
        run+=l
    return out
def prints(L,col): s.raw(f'<g color="{col}">'+''.join(f'<use href="#stre2p" transform="translate({f1(x)} {f1(y)}) scale({z:.2f} {z*.84:.2f}) rotate({f1(a)})"/>' for x,y,a,z in L)+'</g>')
TRUE=[(150,314),(206,334),(276,330),(322,290),(352,240),(410,212),(500,205),(610,222),(730,258),(860,262),(990,236),(1130,234),(1260,264),(1345,326),(1330,396),(1230,430),(1110,420),(1040,456),(1080,510),(1190,522),(1290,552),(1290,616),(1190,650),(1080,656),(988,690),(898,742),(810,796),(778,860),(850,916),(970,920),(1080,884),(1186,902),(1282,946),(1358,944)]
DECOYS=[[(1610,432),(1536,420),(1466,440),(1452,492),(1476,540),(1424,566),(1404,600)],
        [(-10,880),(90,900),(190,868),(300,880),(400,926),(500,930),(566,912)],
        [(620,318),(710,350),(800,334),(890,350),(950,376)],
        [(118,326),(66,384),(100,452),(170,476),(236,452)],
        [(1610,650),(1530,640),(1470,680),(1390,690),(1330,680)]]
T=walk(TRUE); CREAM='#ffe9d4'
for D in DECOYS: prints(walk(D),CREAM)
prints(T,CREAM)
print(len(T),'prints on the true trail')


# ================================================================== pines and huts
def pine_(col,snow='#e9deff'):
    def d():
        s.rect(-4.500,-12,9,14,'#4a1a48')
        for yb,yt,w in ((-8,-54,66),(-30,-74,52),(-52,-91,37),(-71,-106,23)):
            h=yb-yt; bot=f'Q{f1(w*.38)} {yb-7} {f1(w*.25)} {yb+2}Q{f1(w*.13)} {yb-5} 0 {yb+3}'; R_=f'M0 {yt}C{f1(w*.10)} {f1(yt+h*.45)} {f1(w*.28)} {yb-7} {f1(w*.5)} {yb}'
            s.path(R_+bot+f'Q{f1(-w*.13)} {yb-5} {f1(-w*.25)} {yb+2}Q{f1(-w*.38)} {yb-7} {f1(-w*.5)} {yb}C{f1(-w*.28)} {yb-7} {f1(-w*.10)} {f1(yt+h*.45)} 0 {yt}Z',col); s.path(R_+bot+'Z',darken(col,.30))
            s.path(f'M0 {yt}C{f1(-w*.10)} {f1(yt+h*.45)} {f1(-w*.28)} {yb-7} {f1(-w*.5)} {yb}Q{f1(-w*.36)} {f1(yb-h*.10)} {f1(-w*.27)} {f1(yb-h*.16)}Q{f1(-w*.20)} {f1(yb-h*.12)} {f1(-w*.15)} {f1(yb-h*.34)}Q{f1(-w*.06)} {f1(yb-h*.30)} {f1(-w*.01)} {f1(yb-h*.52)}Q{f1(w*.06)} {f1(yb-h*.46)} {f1(w*.115)} {f1(yb-h*.50)}Q{f1(w*.05)} {f1(yt+h*.25)} 0 {yt}Z',snow)
    return d
sym('stre2t1',pine_('#1f8a8c')); sym('stre2t2',pine_('#27679a')); sym('stre2t3',pine_('#136b78'))
def pine(x,y,h,k=1): s.ellipse(x+h*.16,y+1,h*.34,h*.05,'#3a1c82',opacity=.55); use(f'stre2t{k}',x,y,h/106)

def hut(x,y,w,smoke=1):
    """log hut, x,y = middle of the front at snow level; returns the door step"""
    wall,side,roof,rs='#ff7440','#b23350','#f6efff','#c3aef0'; h=w*.50; ap=w*.44; dx,dy=w*.46,-w*.13; L,Rr,T_=x-w/2,x+w/2,y-h
    s.poly([(L-w*.05,y+2),(Rr+w*.02,y+2),(Rr+dx+w*.10,y+dy+w*.05),(Rr+dx,y+dy-4)],'#3a1c82',opacity=.6)
    s.poly([(Rr,y),(Rr+dx,y+dy),(Rr+dx,T_+dy),(Rr,T_)],side,side,1)
    for j in range(1,5): s.line(Rr,T_+h*j/5,Rr+dx,T_+dy+h*j/5,darken(side,.25),w*.014)
    s.poly([(Rr+dx*.30,T_+dy*.30+h*.26),(Rr+dx*.72,T_+dy*.72+h*.26),(Rr+dx*.72,T_+dy*.72+h*.68),(Rr+dx*.30,T_+dy*.30+h*.68)],'#ffe14d')
    # chimney with smoke
    cx,cy=x+dx*.62+w*.20,T_-ap*.74+dy*.5
    if smoke:
        for a,b,r in ((.02,-.20,.075),(.08,-.36,.10),(.19,-.53,.125),(.36,-.66,.10),(.52,-.72,.07)): s.circle(cx+a*w,cy+b*w,r*w,'#cdb8f2')
    s.rect(cx-w*.055,cy-w*.10,w*.11,w*.30,'#8f2a4a'); s.rect(cx+w*.012,cy-w*.10,w*.043,w*.30,'#6b1c44'); s.rect(cx-w*.075,cy-w*.135,w*.15,w*.05,roof,r=w*.02)
    # front with logs
    s.poly([(L,y),(Rr,y),(Rr,T_),(x,T_-ap),(L,T_)],wall)
    for j in range(1,5): s.line(L,T_+h*j/5,Rr,T_+h*j/5,'#d94f2f',w*.016)
    s.line(x-w*.32,T_-ap*.30,x+w*.32,T_-ap*.30,'#d94f2f',w*.016)
    # roof: right plane, then the snowy front edge
    s.poly([(x,T_-ap-w*.05),(x+dx,T_-ap-w*.05+dy),(Rr+dx+w*.10,T_+dy+w*.035),(Rr+w*.10,T_+w*.035)],rs); s.poly([(x,T_-ap-w*.05),(x+dx,T_-ap-w*.05+dy),(x+dx+w*.17,T_-ap+dy+w*.12),(x+w*.17,T_-ap+w*.12)],'#dccdfa')
    s.path(f'M{f1(L-w*.10)} {f1(T_+w*.035)}L{f1(x)} {f1(T_-ap-w*.03)}L{f1(Rr+w*.10)} {f1(T_+w*.035)}',stroke=roof,sw=f1(w*.085))
    for a,b in ((-.44,.10),(-.30,.07),(.30,.07),(.44,.10)): q=1-abs(a)*2; s.path(f'M{f1(x+a*w-w*.022)} {f1(T_-ap*q+w*.02)}l{f1(w*.022)} {f1(w*b)}l{f1(w*.022)} {f1(-w*b)}Z',roof)
    # door, windows
    s.rect(L+w*.14,y-h*.80,w*.25,h*.80,'#6b1c44',r=w*.02); s.rect(L+w*.17,y-h*.72,w*.19,h*.72,'#8f4bea',r=w*.015); s.circle(L+w*.265,y-h*.50,w*.048,'#ffe14d'); s.circle(L+w*.33,y-h*.28,w*.013,'#ffe14d')
    s.rect(L+w*.55,y-h*.74,w*.33,h*.44,'#6b1c44',r=w*.02); s.rect(L+w*.575,y-h*.69,w*.28,h*.34,'#ffe14d'); s.poly([(L+w*.575,y-h*.69),(L+w*.70,y-h*.69),(L+w*.62,y-h*.35),(L+w*.575,y-h*.35)],'#fff6bf')
    s.rect(L+w*.705,y-h*.70,w*.02,h*.36,'#6b1c44'); s.rect(L+w*.57,y-h*.53,w*.29,w*.018,'#6b1c44'); s.rect(L+w*.53,y-h*.32,w*.37,w*.045,roof,r=w*.02)
    s.circle(x,T_-ap*.42,w*.075,'#6b1c44'); s.circle(x,T_-ap*.42,w*.054,'#ffe14d')
    for a,r in ((-.52,.09),(-.44,.06),(.50,.07),(.43,.05)): s.ellipse(x+a*w,y,r*w,r*w*.55,roof if a<0 else '#dccdfa')
    return L+w*.265,y

for x,y,h,k in ((20,316,62,2),(62,286,54,1),(1474,322,54,2),(1526,352,66,1),(1580,392,80,3)): pine(x,y,h,k)
def pole(x,y):                                                     # piste marker
    z=size(y)*1.25; s.ellipse(x+9*z,y,13*z,3*z,'#341778',opacity=.6); s.rect(x-2.500*z,y-50*z,5*z,50*z,'#ffe9d4'); s.rect(x-2.500*z,y-50*z,5*z,15*z,'#ff4f6e'); s.circle(x,y-54*z,7*z,'#ff7440')
for x,y in ((1402,304),(1516,404),(52,566)): pole(x,y)
hut(176,300,118)
for x,y,h,k in ((20,436,110,3),(1590,560,140,1)): pine(x,y,h,k)
pine(1590,760,230,3); pine(1532,748,180,1)
hut(1420,925,206)

# ================================================================== the headlamp's beam and the one lit patch
CX,CY,CS=430,520,300; k_=CS/200; LEAN=5; loc=lambda a,b:(CX+k_*(a*cos(rad(LEAN))-b*sin(rad(LEAN))),CY+k_*(a*sin(rad(LEAN))+b*cos(rad(LEAN))))
PX,PY,PA,PB=902,742,130,53; lamp=loc(58,-100)
ell=lambda x,y,a,b,n=44:[(x+a*cos(2*pi*k/n),y+b*sin(2*pi*k/n)) for k in range(n)]
# ================================================================== Chip on skis
COL=c.a; ARM=darken(COL,.12); F1,F2=(318,794),(548,770)
def ribbon(pts,w,cols,band=9):
    q=spline(pts,18); L=[]; M_=[]; Rr=[]
    for i,(x,y) in enumerate(q):
        a,b=q[max(0,i-1)],q[min(len(q)-1,i+1)]; l=math.dist(a,b); nx,ny=-(b[1]-a[1])/l,(b[0]-a[0])/l; z=w*(1+.35*i/len(q)); L.append((x+nx*z/2,y+ny*z/2)); Rr.append((x-nx*z/2,y-ny*z/2)); M_.append((x+nx*z*.10,y+ny*z*.10))
    for j,i in enumerate(range(0,len(q)-1,band)):
        e=min(len(q)-1,i+band); col=cols[j%len(cols)]; s.poly(L[i:e+1]+Rr[i:e+1][::-1],col,col,.8); q_=darken(col,.17); s.poly(M_[i:e+1]+Rr[i:e+1][::-1],q_,q_,.8)
    for k in range(5): u=k/4; a=(L[-1][0]+(Rr[-1][0]-L[-1][0])*u,L[-1][1]+(Rr[-1][1]-L[-1][1])*u); d=(q[-1][0]-q[-3][0],q[-1][1]-q[-3][1]); l=math.hypot(*d); s.line(a[0],a[1],a[0]+d[0]/l*17,a[1]+d[1]/l*17+3,cols[(len(q)-2)//band%len(cols)],6)
ribbon([(330,632),(270,640),(214,612),(160,628),(112,596)],38,['#d8366c','#f3cdb4']); ribbon([(330,612),(268,600),(214,556),(158,560),(104,508)],42,['#ff5f8a','#ffe9d4'])
def ski(x,y,L,rot,col):
    with s.at(x,y,1,rot):
        s.ellipse(10,17,L*1.04,9,'#341778',opacity=.75)
        s.path(f'M{-L} -2Q{-L} -8 {-L+14} -8H{L-46}Q{L-6} -9 {L+14} -40Q{L+22} -46 {L+27} -38Q{L+10} 7 {L-40} 8H{-L+10}Q{-L} 7 {-L} -2Z',col); s.path(f'M{-L} 1Q{-L} 8 {-L+10} 8H{L-40}Q{L+10} 7 {L+27} -38Q{L+8} -4 {L-42} 0Z',darken(col,.24)); s.rect(-L+22,-6,L*.42,4,'#ffffff',r=2)
def boot(x,y):
    with s.at(x,y,1.500,4): s.path('M-17 -26H9L13 -10Q31 -8 33 4V10H-19Q-22 -8 -17 -26Z','#ff7440'); s.path('M2 -26H9L13 -10Q31 -8 33 4V10H14Q-2 -4 2 -26Z','#d94a35'); s.rect(-21,7,56,7,'#5a1a44',r=3); s.rect(-20,-28,32,8,'#ffe9d4',r=4); s.line(-13,-12,6,-13,'#ffe14d',4.500)
def leg(hx,hy,bx,by,x,y): s.path(f'M{f1(hx)} {f1(hy)}Q{bx} {by} {x} {y}',stroke=ARM,sw=17*k_)
def spray(x,y,k): 
    for a,b,r in ((0,0,16),(-22,-6,13),(-42,2,10),(-14,-20,9),(-36,-20,7),(-60,-8,6),(12,6,12)): s.circle(x+a*k,y+b*k,r*k,'#e9deff')
ski(540,780,180,5,'#ffe14d'); leg(*loc(40,90),556,700,F2[0]-6,F2[1]-34); boot(*F2)
ski(330,808,204,5,'#ffe14d'); leg(*loc(-40,90),318,706,F1[0]-6,F1[1]-34); boot(*F1)
spray(150,800,1.0); spray(372,772,.62)
n=len(s.out); s.chip(CX,CY,CS,arms=False,mood='happy',look=(6,4),shadow=False,rotate=LEAN); del s.out[n+1:n+7]              # the kit's body, without its standing legs
with s.at(CX,CY,k_,LEAN):                                          # knitted hat with a headlamp
    s.path('M-88 -92C-98 -184 98 -184 88 -92Z','#ff7440'); s.path('M34 -157C78 -146 92 -122 88 -92H52C62 -118 56 -142 34 -157Z','#d94a35')
    s.path('M-74 -128Q-50 -144 -26 -128T22 -128T72 -126',stroke='#ffe9d4',sw=9); s.path('M-60 -131Q-52 -146 -34 -153',stroke='#ffb08a',sw=7)
    s.circle(-2,-172,24,'#ffe9d4'); s.path('M10 -192a24 24 0 0 1 -14 43a30 30 0 0 0 14 -43Z','#e6c3b4'); s.rect(-96,-112,192,29,'#ffe9d4',r=13); s.path('M60 -112H83a13 13 0 0 1 13 13V-96a13 13 0 0 1 -13 13H40Q66 -92 60 -112Z','#e6c3b4')
    s.rect(-97,-104,194,12,'#3a1a52',r=5); s.rect(24,-125,58,46,'#5a4a8a',r=12); s.rect(24,-125,58,13,'#8d7fd6',r=6)

with s.at(CX,CY,k_,LEAN):                                          # scarf round Chip
    cl=s.clip('<path d="M-104 58Q0 92 104 58V88Q0 124 -104 88Z"/>'); s.raw(f'<g clip-path="{cl}">')
    for j in range(12): s.rect(-108+j*18.500,40,18.700,90,['#ff5f8a','#ffe9d4'][j%2])
    s.path('M-104 80Q0 114 104 80V100Q0 134 -104 100Z','#8a1f58',opacity=.22); s.raw('</g>')

# ---- the beam, in front of Chip
s.defs.append(f'<linearGradient id="stre2beam" gradientUnits="userSpaceOnUse" x1="{f1(lamp[0])}" y1="{f1(lamp[1])}" x2="{PX}" y2="{PY}"><stop offset="0" stop-color="#fff7c4" stop-opacity=".98"/><stop offset=".3" stop-color="#ffe9b4" stop-opacity=".72"/><stop offset="1" stop-color="#ffd3e4" stop-opacity=".46"/></linearGradient>')
s.poly(hull(ell(lamp[0]+3,lamp[1]+3,13,15,16)+ell(PX,PY,PA,PB)),'url(#stre2beam)')
s.ellipse(PX,PY,PA+17,PB+10,'#e6b6ee',opacity=.62); s.ellipse(PX,PY,PA,PB,'#fff4bf'); s.path(f'M{PX-PA*.93} {PY+PB*.36}A{PA} {PB} 0 0 0 {PX+PA*.93} {PY+PB*.36}A{PA*1.1} {PB*1.02} 0 0 1 {PX-PA*.93} {PY+PB*.36}Z','#ffdf8a')
prints([q for q in T if ((q[0]-PX)/PA)**2+((q[1]-PY)/PB)**2<.90],'#5a1f9a')
for x,y,r in ((PX+62,PY+16,9),(PX-78,PY-12,8),(PX+6,PY-34,6)): s.path(f'M{x} {y-r}Q{x} {y} {x+r} {y}Q{x} {y} {x} {y+r}Q{x} {y} {x-r} {y}Q{x} {y} {x} {y-r}Z','#ffffff')
with s.at(CX,CY,k_,LEAN): s.circle(58,-100,18,'#ffffff'); s.circle(58,-100,13,'#ffe14d'); s.circle(54,-104,5,'#fffbe0')

# ---- the notepad: always one page
MX,MY,MW,MH,MR=402,706,226,172,-5
with s.at(MX,MY,1,MR):
    s.rect(-MW/2+9,-MH/2+13,MW,MH,NIGHT,r=13,opacity=.30); s.rect(-MW/2,-MH/2,MW,MH,'#fff8ea',r=13); s.path(f'M{MW/2-50} {MH/2}Q{MW/2-10} {MH/2-6} {MW/2} {MH/2-46}V{MH/2-13}a13 13 0 0 1 -13 13Z','#ecd6c4')
    s.path(f'M{-MW/2} {-MH/2+28}V{-MH/2+13}a13 13 0 0 1 13 -13H{MW/2-13}a13 13 0 0 1 13 13V{-MH/2+28}Z','#ff5f8a')
    for q in range(9): x=-MW/2+19+q*23.500; s.circle(x,-MH/2+16,5.500,'#a02a58'); s.rect(x-3.500,-MH/2-12,7,26,'#e6e0fa',r=3)
    mp=lambda X,Y:(-MW/2+4+X/1600*224,-MH/2+34+(Y-190)*.172)
    m=[mp(*q) for q in ((400,200),(560,206),(860,262),(1120,232),(1330,310),(1290,420),(1050,440),(1080,515),(1290,560),(1270,640),(1080,672),(905,748))]
    hx,hy=mp(190,300); s.poly([(hx-17,hy+8),(hx-17,hy-7),(hx,hy-21),(hx+17,hy-7),(hx+17,hy+8)],'#ff7440'); s.path(f'M{f1(hx-22)} {f1(hy-5)}L{f1(hx)} {f1(hy-23)}L{f1(hx+22)} {f1(hy-5)}',stroke='#6b1c44',sw=6); s.rect(hx-5,hy-5,10,13,'#6b1c44')
    for st in ([(118,326),(66,384),(110,470),(236,452)],[(640,318),(760,344),(880,344),(950,376)],[(1560,424),(1466,440),(1460,500),(1410,590)]): s.path(bez([mp(*q) for q in st]),stroke='#c7a6f5',sw=4.500,dash='7 7')
    s.path(bez([(hx+18,hy-16)]+m),stroke='#6a2fc4',sw=6.500,dash='10 9')
s.label(*(lambda a,b:(MX+a*cos(rad(MR))-b*sin(rad(MR)),MY+a*sin(rad(MR))+b*cos(rad(MR))))(-50,38),'?',size=62,color='#8f4bea',weight=900)
rp=lambda a,b:(MX+a*cos(rad(MR))-b*sin(rad(MR)),MY+a*sin(rad(MR))+b*cos(rad(MR)))
tx,ty=rp(*m[-1]); pa=26; gx,gy=tx+58*cos(rad(pa)),ty+58*sin(rad(pa))
s.arm(*loc(96,20),672,742,gx+12,gy+8,CS)
with s.at(tx,ty,1,pa):                                             # pencil, tip at 0,0
    s.poly([(0,0),(24,-9),(24,9)],'#ffe3bd'); s.poly([(0,0),(9,-3.500),(9,3.500)],INK); s.rect(23,-9,92,18,'#ffb02e'); s.rect(23,-9,92,6,'#ffd36b'); s.rect(23,4,92,5,'#d98516'); s.rect(113,-10,11,20,'#d5cbee'); s.path('M124 -9h7a8 8 0 0 1 8 8v2a8 8 0 0 1 -8 8h-7Z','#ff6f91')
s.glove(gx,gy,CS); s.path(f'M{f1(gx-19)} {f1(gy-10)}l13 24',stroke='#ffffff',sw=15); s.path(f'M{f1(gx-5)} {f1(gy-20)}q15 9 12 26',stroke='#d9d3ee',sw=5)
ex,ey=rp(-MW/2+6,26); s.arm(*loc(-96,20),262,640,ex-6,ey-4,CS); s.glove(ex,ey,CS); s.path(f'M{f1(ex+4)} {f1(ey-14)}h16M{f1(ex+6)} {f1(ey-1)}h17M{f1(ex+4)} {f1(ey+12)}h15',stroke='#ffffff',sw=11); s.path(f'M{f1(ex+6)} {f1(ey-7)}h12M{f1(ex+7)} {f1(ey+6)}h12',stroke='#d9d3ee',sw=4)

# ================================================================== where the other trails stop, and the foreground
s.ellipse(646,938,62,10,'#341778',opacity=.7); s.prop('snowman-without-snow',636,880,128)
s.ellipse(1000,391,44,6,'#4a26a0',opacity=.8); s.prop('sled',994,362,72,flip=True); s.ellipse(1398,640,32,5,'#3f1f90',opacity=.8); s.prop('rabbit',1396,612,66)
pine(30,1022,236,1); pine(118,1046,196,3)

# ================================================================== words
s.label(842,92,'Does a trail join the huts?',size=60,color='#ffffff',weight=800)
def note(x,y,text,size_,fill,tail):
    L=text.split('\n'); w=max(text_w(l,size_,800) for l in L)+40; h=len(L)*size_*1.1+26; a=math.atan2(tail[1],tail[0]); nx,ny=-sin(a)*15,cos(a)*15
    for o,col,op in ((7,NIGHT,.28),(0,fill,None)): s.poly([(x+nx+o*.6,y+ny+o),(x+tail[0]+o*.6,y+tail[1]+o),(x-nx+o*.6,y-ny+o)],col,opacity=op); s.rect(x-w/2+o*.6,y-h/2+o,w,h,col,r=22,opacity=op)
    s.label(x,y,text,size=size_,color=INK,weight=800,lh=1.1)
note(1130,778,'One patch\nat a time',37,'#ffe14d',(-60,0))
note(140,716,'Notes: always\none page',34,'#fff4ea',(60,0))
s.save('/home/user/sky-book/art/stanford-re-2.svg')
