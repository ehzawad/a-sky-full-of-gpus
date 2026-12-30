import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import re
# Stars are items, links join stars that are alike. Two natural groups, a bear and a hare, hang together by two thin links.
# The good cut breaks only those two. The bad cut would break the many strong links inside the bear.
s=Scene('georgia-tech-vempala-2','mint-morning',title='Where to cut a web of stars',
  desc='Night sky over an observatory. Golden stars with many thick links form a big bear, pink stars with many thick links form a hare. Only two thin links join the two. Chip stands on the observatory dome with giant scissors around the two thin links: the good cut. A red dashed line through the middle of the bear marks a bad cut, which would break many thick links. Two friends and a dog watch from a blanket on the hill.')
c=s.c; INK=c.ink; R=random.Random(4)
cos,sin,pi,rad,hyp=math.cos,math.sin,math.pi,math.radians,math.hypot

# ================================================================== helpers
def num(v):
    a='%.1f'%v; a=a[:-2] if a.endswith('.0') else a; a='0' if a=='-0' else a; return a.replace('0.','.',1) if a.startswith(('0.','-0.')) else a
def mini(d):
    """the same path in short relative numbers, so that the file stays small"""
    o=''; x=y=X=Y=0.0; first=True
    for cm,ar in re.findall(r'([A-Za-z])([^A-Za-z]*)',d):
        v=[float(q) for q in re.findall(r'-?(?:\d+\.?\d*|\.\d+)',ar)]; low=cm.lower(); rel=cm==low
        if low=='z': o+='z'; x,y=X,Y; continue
        step=dict(m=2,l=2,h=1,v=1,c=6,s=4,q=4,t=2,a=7)[low]; body=[]
        for k in range(0,len(v),step):
            g=v[k:k+step]; fix=g[:5] if low=='a' else []; e=g[5:] if low=='a' else g
            if low=='h': n=[round(e[0]-(0 if rel else x),1)]; x+=n[0]
            elif low=='v': n=[round(e[0]-(0 if rel else y),1)]; y+=n[0]
            else: n=[round(q-(0 if rel else (x,y)[i%2]),1) for i,q in enumerate(e)]; x,y=round(x+n[-2],1),round(y+n[-1],1); n=fix+n
            body+=n
            if low=='m' and k==0: X,Y=x,y
        st=''
        for q in body: w=num(q); st+=w if (not st or w[0]=='-' or (w[0]=='.' and '.' in st.split(' ')[-1].split('-')[-1])) else ' '+w
        o+=('M' if first else low)+st; first=False
    return o
_path=s.path
s.path=lambda d,*a,**k:_path(mini(d),*a,**k)
def curve(P,closed=True,k=1/6):
    """a soft line through the points; a third value 0 makes that point a sharp corner"""
    P=[(p[0],p[1],p[2] if len(p)>2 else 1) for p in P]; n=len(P); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if closed else n-1):
        a=P[(i-1)%n] if closed or i else P[0]; p=P[i]; q=P[(i+1)%n]; b=P[(i+2)%n] if closed or i+2<n else P[-1]
        d+=f'C{f1(p[0]+(q[0]-a[0])*k*p[2])} {f1(p[1]+(q[1]-a[1])*k*p[2])} {f1(q[0]-(b[0]-p[0])*k*q[2])} {f1(q[1]-(b[1]-p[1])*k*q[2])} {f1(q[0])} {f1(q[1])}'
    return d+('Z' if closed else '')
@contextlib.contextmanager
def inside(d):
    cp=s.clip(d if d[0]=='<' else f'<path d="{mini(d)}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def lin(stops,x1,y1,x2,y2):
    """gradient in canvas units; stops = (place, color, opacity)"""
    i=s._id('l'); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}">'+''.join(f'<stop offset="{o:.3g}" stop-color="{q}"'+(f' stop-opacity="{a:.3g}"' if a<1 else '')+'/>' for o,q,a in stops)+'</linearGradient>'); return f'url(#{i})'
def halo(col,op):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset=".45" stop-color="{col}" stop-opacity="{op*.38:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def star(x,y,r,rot=0,inner=.56):
    P=[(x+(r if j%2==0 else r*inner)*sin(rad(rot)+pi*j/5),y-(r if j%2==0 else r*inner)*cos(rad(rot)+pi*j/5),.55) for j in range(10)]; return curve(P)

# ================================================================== night sky, first light at the horizon
s.rect(-2,-2,1604,1004,lin([(0,'#031c2b',1),(.42,'#053c49',1),(.60,'#0a6467',1),(.70,'#239b86',1),(.775,'#8fe0b6',1),(.82,'#fff0b4',1)],0,0,0,1000))
def dust(n,y1,avoid):
    """faint stars far behind; they stay away from the words and the web"""
    out=[]
    while len(out)<n:
        x,y=R.uniform(8,1592),R.uniform(8,y1)
        if not any(a<x<a+w and b<y<b+h for a,b,w,h in avoid) and all(hyp(x-u,y-v)>26 for u,v in out): out.append((x,y))
    return ''.join(f'M{f1(x)} {f1(y)}h.1' for x,y in out)
AV=[(46,50,262,84),(1424,86,150,112),(1062,270,132,116),(860,120,230,400),(60,110,800,600),(1180,30,390,440),(306,0,222,108),(828,20,260,106)]
s.path(dust(70,600,AV),stroke='#8fdccf',sw=3.4,opacity=.6); s.path(dust(26,540,AV),stroke='#ffffff',sw=5,opacity=.65)

def streak(x,y,w,h,col,seed):
    """a long flat night cloud"""
    r_=random.Random(seed); n=5; top=[(x-w/2+w*i/n,y-h*r_.uniform(.45,1)*sin(pi*(i+.5)/(n+1))) for i in range(1,n)]; s.path(curve([(x-w/2,y,.3)]+top+[(x+w/2,y,.3),(x+w*.2,y+h*.10),(x-w*.2,y+h*.10)]),col)
for a in ((930,628,520,34,'#0c6e6d',2),(1420,560,420,30,'#0a5a60',3),(60,600,360,30,'#0a5a60',4),(760,700,620,30,'#2c9d8a',5),(1330,716,520,28,'#35a690',7),(180,722,440,26,'#35a690',8)): streak(*a)

# ================================================================== the two animals in the sky, very quiet
BEAR=curve([(74,312),(104,222),(186,160),(300,140),(404,128),(492,98),(566,104),(612,130),(626,92),(658,68),(694,82),(702,122),(732,146),(764,196),(806,224),(836,238),(846,264),(828,288),(788,306),(742,322),(702,342),(670,376),(652,440),(648,520),(652,600),(662,648),(696,668),(700,700,.6),(640,708),(568,706,.6),(554,656),(550,590),(536,528),(468,508),(380,502),(300,514),(286,560),(272,612),(282,650),(312,668),(314,700,.6),(252,708),(180,706,.6),(166,650),(148,580),(106,500),(74,400)])
BFAR=curve([(330,480),(360,560),(352,640),(384,666),(392,692,.6),(300,696,.6),(286,640),(300,560)])+curve([(430,480),(470,560),(478,640),(508,666),(514,692,.6),(424,696,.6),(410,640),(404,560)])
s.path(BFAR,'#0b4b54')
s.path(BEAR,lin([(0,'#1d7f7d',1),(1,'#0e535b',1)],300,90,420,710),stroke=lin([(0,'#6fe3cf',1),(.55,'#2f938b',1),(1,'#1a6a6c',1)],200,80,420,710),sw=3)
HARE=curve([(1262,176),(1262,120),(1280,58),(1306,30),(1326,50),(1328,120),(1326,166),(1346,112),(1376,66),(1404,56),(1410,90),(1388,150),(1362,196),(1390,222),(1452,230),(1520,268),(1556,330),(1562,396),(1540,436),(1500,456),(1420,460),(1330,460,.6),(1322,438),(1340,420),(1300,418),(1290,440),(1292,460,.6),(1206,462,.6),(1200,440),(1222,410),(1232,360),(1228,318),(1236,292),(1204,272),(1182,248),(1186,224),(1210,200),(1236,184)])
s.path(HARE,lin([(0,'#227f80',1),(1,'#0f565e',1)],1300,30,1420,460),stroke=lin([(0,'#6fe3cf',1),(.55,'#2f938b',1),(1,'#1a6a6c',1)],1240,30,1420,460),sw=3); s.path('M826 236C838 232 850 242 849 254C842 264 826 262 820 252C818 244 820 238 826 236Z','#062a36')

# ================================================================== the web: stars, strong links, two weak links
B=dict(rump=(104,304,18),back1=(204,196,19),back2=(322,166,18),hump=(496,134,20),neck=(606,186,17),ear=(662,106,14),brow=(724,180,17),nose=(806,254,17),jaw=(706,304,16),throat=(628,376,19),front=(528,462,18),
       l1=(336,254,16),loin=(300,344,20),l2=(330,424,15),belly=(290,492,17),r1=(478,218,16),mid=(514,302,20),r2=(470,384,16),mid2=(608,282,16),flank=(214,292,17),hip=(186,402,21),
       knee=(148,508,16),knee2=(232,560,14),paw=(192,682,16),paw2=(276,684,14),shin=(178,602,14),elbow=(636,494,16),elbow2=(578,560,14),wrist=(632,602,14),hand=(588,684,15),hand2=(670,682,14))
H=dict(tip1=(1302,62,15),tip2=(1384,90,14),base=(1322,176,16),eye=(1258,206,15),nose=(1202,240,16),cheek=(1284,280,15),nape=(1384,238,15),back=(1472,266,17),rump=(1536,352,17),haunch=(1430,352,19),chest=(1274,362,16),paw=(1232,440,16),foot=(1354,440,15),tail=(1500,438,16))
def delaunay(P):
    """pairs of neighbors: every triangle whose circle holds no other star"""
    K=list(P); E=set()
    for i in range(len(K)):
        for j in range(i+1,len(K)):
            for m in range(j+1,len(K)):
                (ax,ay),(bx,by),(cx,cy)=P[K[i]][:2],P[K[j]][:2],P[K[m]][:2]; D=2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by))
                if abs(D)<1e-6: continue
                ux=((ax*ax+ay*ay)*(by-cy)+(bx*bx+by*by)*(cy-ay)+(cx*cx+cy*cy)*(ay-by))/D; uy=((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy*cy)*(bx-ax))/D; r=hyp(ax-ux,ay-uy)
                if all(q in (i,j,m) or hyp(P[K[q]][0]-ux,P[K[q]][1]-uy)>r-1e-6 for q in range(len(K))): E|={(K[i],K[j]),(K[j],K[m]),(K[i],K[m])}
    return E
def links(P,far,drop=(),add=()): return sorted({tuple(sorted(e)) for e in delaunay(P) if e not in drop and e[::-1] not in drop and hyp(P[e[0]][0]-P[e[1]][0],P[e[0]][1]-P[e[1]][1])<far}|{tuple(sorted(e)) for e in add})
EB=links(B,190,drop=[('belly','paw2'),('front','hand'),('knee','paw')],add=[('l2','front'),('belly','front')]); EH=links(H,176)
def web(P,E,outer,mid,core,wd,op=.32):
    d=''.join(f'M{P[a][0]} {P[a][1]}L{P[b][0]} {P[b][1]}' for a,b in E); s.path(d,stroke=outer,sw=wd*1.9,opacity=op); s.path(d,stroke=mid,sw=wd); s.path(d,stroke=core,sw=wd*.32)
def shine(P,glow,edge,body,light,seed):
    r_=random.Random(seed); g=halo(glow,.75)
    for x,y,r in P.values(): s.circle(x,y,r*2.7,g)
    for x,y,r in P.values():
        a=r_.uniform(-16,16); s.path(star(x+1.5,y+2.5,r*1.24,a),edge,stroke=edge,sw=4); s.path(star(x,y,r*1.2,a),body); s.path(star(x-r*.12,y-r*.14,r*.62,a),light)
GOLD,PINK,MINTY='#ffb52e','#ff6f91','#c9fbea'
A1,A2,B1_,B2_=B['nose'],H['nose'],B['jaw'],H['paw']

# ---------- scissors in local units: pivot at 0,0, tips up; one half has its tip on the left (m=1), the other on the right (m=-1)
SCX,SCY,SCT,OPEN=1032,494,-10,13; RED,HOT,HOTD,HOTL='#ff3850','#ff5f8a','#c22a5c','#ffb6c9'
def half(m):
    with s.at(SCX,SCY,1,SCT):
        s.raw(f'<g transform="scale({m} 1) rotate({-OPEN})">')
        BL='M-19 14C-30 -40 -34 -170 -22 -262C-16 -304 -6 -334 5 -352C12 -300 15 -180 15 -60L15 14Z'
        s.raw('<g transform="translate(5 6)">'); s.path(BL,'#02141f',opacity=.45); s.raw('</g>')
        s.path(BL,'#dff3ff'); s.path('M-19 14C-30 -40 -34 -170 -22 -262C-16 -304 -6 -334 5 -352C-2 -300 -8 -180 -6 14Z','#8fb9d6' if m>0 else '#a9cde4'); s.path('M4 -330C9 -280 11 -180 11 -70',stroke='#ffffff',sw=4); s.path('M-16 -20C-20 -90 -20 -170 -13 -240',stroke='#c9e4f4',sw=5)
        OUT='M-23 -6C-24 40 -12 66 4 84C-28 106 -34 160 -8 196C18 232 74 230 92 192C108 154 92 104 48 86C32 70 24 40 21 -6Q0 8 -23 -6Z'; HOLE='M16 112C-2 126 -4 158 12 178C28 198 56 194 64 172C72 148 60 120 40 112C32 108 24 107 16 112Z'
        with s.at(4,6): s.raw(f'<path d="{mini(OUT+HOLE)}" fill="{HOTD}" fill-rule="evenodd"/>')
        s.raw(f'<path d="{mini(OUT+HOLE)}" fill="{HOT}" fill-rule="evenodd"/>'); s.path('M-13 14C-13 42 -4 62 10 80M-14 128C-20 154 -10 182 8 200',stroke=HOTL,sw=7); s.raw('</g>')
s.path('M1294 540L944 316L966 560Z',lin([(0,'#fff3c4',.5),(.5,'#fff3c4',.2),(1,'#fff3c4',0)],1290,540,972,492))
half(-1)
for a,b in ((A1,A2),(B1_,B2_)): s.line(a[0],a[1],b[0],b[1],'#04202c',10,opacity=.55); s.line(a[0],a[1],b[0],b[1],MINTY,4.4)
web(B,EB,'#ff8a1c',GOLD,'#fff0b8',11); web(H,EH,'#ff3f74',PINK,'#ffdbe4',10)
shine(B,'#ffc84a','#a85a08','#ffd447','#fff7d0',3); shine(H,'#ff8fb0','#a11c4c','#ff9dbb','#ffffff',6)

# ================================================================== two cuts
def cross(p,q,a,b):
    """where the lines p-q and a-b meet, or None"""
    d=(q[0]-p[0])*(b[1]-a[1])-(q[1]-p[1])*(b[0]-a[0])
    if abs(d)<1e-9: return None
    u=((a[0]-p[0])*(b[1]-a[1])-(a[1]-p[1])*(b[0]-a[0]))/d; v=((a[0]-p[0])*(q[1]-p[1])-(a[1]-p[1])*(q[0]-p[0]))/d
    return (p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u) if 0<=u<=1 and 0<=v<=1 else None
CUT=[(418,64),(408,240),(397,420),(386,596)]
s.path(curve(CUT,False),stroke='#04202c',sw=20); s.path(curve(CUT,False),stroke=RED,sw=11,dash='26 16',cap='butt')
HITS=[z for a,b in EB for i in range(3) for z in [cross(B[a],B[b],CUT[i],CUT[i+1])] if z]; print('bad cut breaks',len(HITS))
for x,y in HITS: s.circle(x,y,17,'#04202c'); s.circle(x,y,12.5,RED); s.circle(x,y,6.5,'#ffffff')
ax=lambda v:(SCX+v*sin(rad(SCT)),SCY-v*cos(rad(SCT)))
GREEN='#4dee9a'; g0,g1=ax(84),ax(400); s.line(*g0,*g1,'#04202c',16,opacity=.8); s.path(f'M{f1(g1[0])} {f1(g1[1])}L{f1(g0[0])} {f1(g0[1])}',stroke=GREEN,sw=9,dash='20 14',cap='butt')
for a,b in ((A1,A2),(B1_,B2_)): x,y=cross(a,b,ax(0),ax(500)); s.circle(x,y,17,'#04202c'); s.circle(x,y,12.5,GREEN); s.circle(x,y,6.5,'#ffffff')
half(1)
with s.at(SCX,SCY,1,SCT): s.circle(2,3,19,'#8a4a06'); s.circle(0,0,18,'#ffcf4a'); s.path('M-10 -4A11 11 0 0 1 2 -11',stroke='#fff6cf',sw=5); s.line(-7,7,7,-7,'#a86a10',4)

# ================================================================== hills and the observatory
s.path(curve([(-20,786),(160,758),(360,788),(560,768),(800,802),(1040,776),(1300,796),(1620,764)],False)+'V1010H-20Z','#2a9a86')
def house(x,y,k,wall,roof):
    with s.at(x,y,k): s.rect(-16,-22,32,24,wall); s.path('M-21 -21L0 -42L21 -21Z',roof); s.rect(-9,-14,8,9,'#ffe07a'); s.rect(3,-14,8,9,'#ffe07a')
for q in ((640,812,.9,'#d8566f','#7c2350'),(677,808,1.1,'#f2b45a','#a4452f'),(718,812,.85,'#4f83ff','#27408f'),(754,811,1.05,'#e98a5b','#8a2f4a'),(794,817,.8,'#5fd0b0','#1a6f6a')): house(*q)
s.path(curve([(-20,826),(220,802),(480,832),(760,814),(1040,846),(1340,818),(1620,840)],False)+'V1010H-20Z','#17756b')
s.path(curve([(-20,868),(200,846),(460,862),(760,872),(1000,900),(1300,890),(1620,860)],False)+'V1010H-20Z','#1f9a6f'); s.path(curve([(-20,868),(200,846),(460,862),(760,872),(1000,900),(1300,890),(1620,860)],False),stroke='#6fe0a4',sw=7)

def pine(x,y,h,col,lt):
    """a tall fir against the first light; x,y = its foot"""
    s.rect(x-h*.03,y-h*.12,h*.06,h*.13,'#0a2f3a'); n=5
    for j in range(n):
        u=j/n; w=h*(.27-.19*u); y0=y-h*(.08+.18*j); y1=y0-h*(.30-.05*u); s.path(curve([(x-w,y0,.2),(x-w*.35,y0-h*.10),(x,y1,0),(x+w*.35,y0-h*.10),(x+w,y0,.2),(x+w*.4,y0+h*.018),(x,y0-h*.012),(x-w*.4,y0+h*.018)]),col); s.path(curve([(x-w,y0,.2),(x-w*.35,y0-h*.10),(x,y1,0),(x-w*.10,y0-h*.08),(x-w*.4,y0+h*.004)]),lt)
pine(20,884,330,'#0c4a52','#167067'); pine(96,900,220,'#0a3f49','#125f5d'); pine(1580,880,260,'#0c4a52','#167067')

# ================================================================== the observatory: a white dome with its telescope out
DX,DY,DR=1306,1066,248
DOME=f'<circle cx="{DX}" cy="{DY}" r="{DR}"/>'
def tube(x0,y0,x1,y1,w0,w1,col,dk,lt):
    """a piece of telescope from x0,y0 to x1,y1"""
    l=hyp(x1-x0,y1-y0); nx,ny=-(y1-y0)/l,(x1-x0)/l; q=lambda x,y,w,u:(x+nx*w*u,y+ny*w*u); f=lambda a,b: [q(x0,y0,w0,a),q(x1,y1,w1,a),q(x1,y1,w1,b),q(x0,y0,w0,b)]
    s.poly(f(-.5,.5),col); s.poly(f(-.5,-.16),dk); s.poly(f(.26,.38),lt)
s.circle(DX+10,DY+4,DR+4,'#0a3f45',opacity=.45); s.circle(DX,DY,DR,'#dff7ee')
def ribs(us):
    for u in us: s.path(f'M{DX} {DY-DR}C{f1(DX+DR*u*.75)} {f1(DY-DR*.93)} {f1(DX+DR*u*1.08)} {f1(DY-DR*.5)} {f1(DX+DR*u*1.12)} {DY}',stroke='#8cc6ba',sw=5)
SL=f'M{DX-26} {DY-DR-8}C{DX-140} {DY-226} {DX-214} {DY-150} {DX-222} {DY-20}'; SRR=f'M{DX+6} {DY-DR-8}C{DX-50} {DY-206} {DX-78} {DY-126} {DX-80} {DY-20}'
with inside(DOME): s.path(SL+f'H{DX+4}V{DY-DR-8}Z','#0b3b45'); s.path(f'M{DX-226} {DY-20}C{DX-214} {DY-100} {DX-176} {DY-156} {DX-120} {DY-170}C{DX-98} {DY-150} {DX-70} {DY-90} {DX-66} {DY-20}Z','#8a5a2a'); s.path(f'M{DX-226} {DY-10}C{DX-214} {DY-70} {DX-182} {DY-118} {DX-130} {DY-130}C{DX-100} {DY-116} {DX-70} {DY-70} {DX-66} {DY-10}Z','#ffb84a'); s.path(SL,stroke='#ffffff',sw=9)
tube(1262,996,1046,860,96,96,'#4f83ff','#27469f','#b5cbff'); tube(1056,866,934,789,74,74,'#ffcf4a','#c98a14','#fff0b0'); tube(1066,873,1040,856,108,108,'#ffcf4a','#c98a14','#fff0b0'); tube(944,795,902,769,98,108,'#4f83ff','#27469f','#b5cbff'); tube(910,774,896,765,118,118,'#ffcf4a','#c98a14','#fff0b0')
with s.at(896,765,1,math.degrees(math.atan2(227,360))): s.ellipse(0,0,15,59,'#a86a10'); s.ellipse(-1,0,11,51,'#bff0ff'); s.path('M-7 -30Q-10 -8 -8 12',stroke='#ffffff',sw=5)
with inside(DOME):
    s.path(SRR+f'V{DY}H{DX+300}V{DY-300}Z','#dff7ee'); s.path(f'M{DX+10} {DY-DR-5}C{DX+170} {DY-190} {DX+190} {DY-90} {DX+180} {DY+20}H{DX+300}V{DY-300}Z','#a9d8cb'); ribs((.02,.40,.74)); s.path(SRR,stroke='#ffffff',sw=9); s.path(f'M{DX+13} {DY-DR-8}C{DX-41} {DY-206} {DX-69} {DY-126} {DX-71} {DY-20}',stroke='#8cc6ba',sw=5)
# ================================================================== Chip, tongue out, both hands on the scissors
def fist(x,y,an,k):
    """a white glove closed round a bar that runs along an"""
    with s.at(x,y,k,an):
        s.circle(1.5,3,20,'#a9b6da'); s.circle(0,1.5,19,'#ffffff'); s.path('M-13 15a19 19 0 0 0 28 0',stroke='#d9d3ee',sw=5)
        for v in (-13.5,-4.5,4.5,13.5): s.rect(v-4.8,-20,9.6,25,'#ffffff',r=4.8)
        for v in (-9,0,9): s.line(v,-16,v,0,'#c9c0e6',2.6)
class Chip:
    """the book's guide in local units: the body is 200 wide around 0,0; pt() gives the place on the canvas"""
    def __init__(b,x,y,size,col,rot): b.x,b.y,b.k,b.col,b.rot,b.arm=x,y,size/200,col,rot,darken(col,.17)
    def pt(b,u,v): a=rad(b.rot); return b.x+b.k*(u*cos(a)-v*sin(a)),b.y+b.k*(u*sin(a)+v*cos(a))
    def limb(b,P): d=curve(P,False); s.path(d,stroke=b.arm,sw=f1(18*b.k)); s.raw('<g transform="translate(-2 -3)">'); s.path(d,stroke=lighten(b.col,.25),sw=f1(4.5*b.k)); s.raw('</g>')
    def body(b):
        col=b.col; dk,lt=darken(col,.25),lighten(col,.42)
        for v in (-58,-20,20,58): s.rect(v-9,-116,18,26,'#f3d27a',r=5); s.rect(v+2,-116,7,26,'#d9a83c',r=3)
        for v in (-52,52): s.rect(-116,v-9,24,18,'#f3d27a',r=5); s.rect(92,v-9,24,18,'#d9a83c',r=5)
        s.rect(-100,-100,200,200,col,r=42); s.path('M100 -20V58a42 42 0 0 1 -42 42H-58a42 42 0 0 1 -38 -24C-40 92 70 84 100 -20Z',dk,opacity=.75); s.path('M-84 -50a36 36 0 0 1 34 -36',stroke=lt,sw=9)
        for sx in (-1,1):
            for j in range(3): X,Y=(-88 if sx<0 else 62),-56+j*39; s.rect(X,Y,26,32,'#2b2150',r=6); s.rect(X+4,Y+5,18,5,'#7d6fc0',r=2.5); s.rect(X+4,Y+14,18,4,'#51458c',r=2)
        s.rect(-56,-68,112,136,'#efeaff',r=22); s.path('M56 -20V46a22 22 0 0 1 -22 22H-34a22 22 0 0 1 -20 -13C-10 66 44 40 56 -20Z','#d3c8f5'); s.path('M-46 -40a16 16 0 0 1 16 -17',stroke='#ffffff',sw=7)
BLU,ORG='#4a7dff','#ff9f1c'; CHX,CHY,CHS=1312,636,222; ch=Chip(CHX,CHY,CHS,BLU,-7)
for m in (-1,1):
    a=ch.pt(38*m,92); fx,fy=CHX+46*m,DY-DR-8; s.path(f'M{f1(a[0])} {f1(a[1])}Q{f1(fx+8*m)} {f1((a[1]+fy)/2)} {f1(fx)} {f1(fy)}',stroke=ch.arm,sw=19)
    with s.at(fx,fy,1.1): s.path(f'M{-22*m} 12a26 24 0 0 {1 if m>0 else 0} {54*m} 0Z',ORG); s.path(f'M{-6*m} -4a18 16 0 0 {1 if m>0 else 0} {16*m} -4',stroke='#ffd98f',sw=5); s.rect(min(-24*m,32*m),9,56,8,'#b45a0a',r=4)
a=ch.pt(-70,56); ch.limb([a,(1130,742),(1040,752),(998,712)])
with s.at(CHX,CHY,ch.k,-7):
    ch.body()
    for x in (-24,22): s.ellipse(x-7,-18,12,17,NIGHT); s.circle(x-12,-25,4.8,'#ffffff'); s.circle(x-4,-11,2.4,'#ffffff')
    s.path('M-44 -42q14 -9 28 -3M8 -46q14 -8 28 1',stroke=NIGHT,sw=5.5); s.path('M-22 22Q-2 34 20 20',stroke=NIGHT,sw=6); s.path('M4 28q14 -4 15 -8q9 12 0 19q-11 4 -15 -11Z','#ff7f9d'); s.ellipse(-43,8,9,6,'#ff9fb8',opacity=.85); s.ellipse(42,8,9,6,'#ff9fb8',opacity=.85)
    s.path('M-101 -74Q0 -92 101 -74V-54Q0 -72 -101 -54Z','#ff9f1c')
    with inside('M-101 -74Q0 -92 101 -74V-54Q0 -72 -101 -54Z'): s.rect(46,-100,60,60,'#d97a0c'); s.path('M-101 -72Q0 -90 101 -72',stroke='#ffd08a',sw=5)
    s.rect(-30,-104,50,46,'#7d2f12',r=12); s.circle(-9,-82,21,'#fff6d0'); s.circle(-9,-82,21,'none',stroke='#ffcf4a',sw=7); s.path('M-20 -88a13 13 0 0 1 9 -8',stroke='#ffffff',sw=5)
fist(998,712,-22,1.12)
a=ch.pt(-94,28); ch.limb([a,(1180,704),(1160,712),(1146,686)]); fist(1146,684,-8,1.12)
s.tag(420,50,'Bad cut',fill='#d6203f',size=42,color='#ffffff'); s.tag(957,74,'Good cut',fill=GREEN,size=42,color='#04202c')
s.label(176,88,'Tight group',size=42,color='#ffd97a'); s.label(1494,140,'Tight\ngroup',size=42,color='#ffb3c6'); s.label(1126,326,'Weak\nlinks',size=40,color=MINTY)

# ================================================================== on the hill: two friends and a dog look up
def tuft(x,y,k,col): s.path(f'M{f1(x-14*k)} {y}Q{f1(x-12*k)} {f1(y-16*k)} {f1(x-20*k)} {f1(y-26*k)}Q{f1(x-6*k)} {f1(y-16*k)} {f1(x-4*k)} {f1(y-4*k)}Q{f1(x-2*k)} {f1(y-24*k)} {f1(x+3*k)} {f1(y-36*k)}Q{f1(x+6*k)} {f1(y-18*k)} {f1(x+6*k)} {f1(y-4*k)}Q{f1(x+12*k)} {f1(y-16*k)} {f1(x+22*k)} {f1(y-22*k)}Q{f1(x+14*k)} {f1(y-10*k)} {f1(x+14*k)} {y}Z',col)
r_=random.Random(8)
for x,y,k in ((180,912,.9),(300,896,.7),(236,972,1.1),(352,956,.8),(842,930,.8),(900,968,1.1),(812,986,.9),(1000,960,.9),(40,960,1.1),(130,984,1),(960,920,.6),(1560,930,.9)): tuft(x,y,k,'#57d39a' if r_.random()<.6 else '#127a5c')
def daisy(x,y,r,col,mid='#ffd447'):
    s.line(x,y,x-2,y+r*2.3,'#0f6a4f',4); s.path(''.join(f'M{f1(x)} {f1(y)}L{f1(x+r*cos(2*pi*j/6))} {f1(y+r*.9*sin(2*pi*j/6))}' for j in range(6)),stroke=col,sw=f1(r*.72)); s.circle(x,y,r*.42,mid)
for x,y,r,q in ((92,930,13,'#ffffff'),(268,938,11,'#ffb3c6'),(330,984,14,'#ffffff'),(862,966,13,'#ffb3c6'),(944,984,12,'#ffffff'),(1034,936,10,'#ffb3c6'),(186,962,10,'#ffb3c6')): daisy(x,y,r,q)
s.poly([(392,944),(726,934),(806,990),(812,1004),(340,1004),(346,992)],'#0f6a4f',opacity=.6)
Q=[(400,936),(722,926),(798,984),(352,996)]; s.poly(Q,'#ffe9ef')
with inside('M'+'L'.join(f'{a} {b}' for a,b in Q)+'Z'):
    for j in range(0,9,2): a,b=j/9,(j+1)/9; f=lambda u,v:(Q[0][0]+(Q[1][0]-Q[0][0])*u+((Q[3][0]+(Q[2][0]-Q[3][0])*u)-(Q[0][0]+(Q[1][0]-Q[0][0])*u))*v,Q[0][1]+(Q[1][1]-Q[0][1])*u+((Q[3][1]+(Q[2][1]-Q[3][1])*u)-(Q[0][1]+(Q[1][1]-Q[0][1])*u))*v); s.poly([f(a,0),f(b,0),f(b,1),f(a,1)],'#ff7f9d')
    for v in (.32,.72): p0,p1=f(0,v),f(1,v); s.line(*p0,*p1,'#ffffff',9,opacity=.45)
def friend(x,y,k,coat,hair,skin,arm=None,hat=None):
    """someone sitting on the blanket, seen from behind"""
    dk=darken(coat,.25)
    with s.at(x,y,k):
        s.ellipse(8,4,66,10,'#8c2a50',opacity=.35)
        s.path(curve([(-40,-34),(-66,-30),(-80,-12),(-74,8),(-40,12),(40,12),(74,8),(80,-12),(66,-30),(40,-34)]),'#27469f'); s.path('M-70 -14Q-64 -26 -52 -26M70 -14Q64 -26 52 -26',stroke='#5b86f0',sw=5)
        if arm: s.path(curve([(30,-74),(52,-104),arm],False),stroke=dk,sw=24); s.path(curve([(29,-76),(50,-106),(arm[0]-2,arm[1]-2)],False),stroke=coat,sw=17); s.line(arm[0]+6,arm[1]-14,arm[0]+13,arm[1]-27,skin,8.5); s.circle(arm[0]+3,arm[1]-9,12,skin); s.path(f'M{arm[0]-5} {arm[1]-8}q7 5 14 -1',stroke=darken(skin,.25),sw=3)
        s.path('M-50 6C-54 -40 -44 -84 -22 -90H22C44 -84 54 -40 50 6Z',coat); s.path('M50 6C54 -40 44 -84 22 -90H8C24 -60 26 -26 18 6Z',dk,opacity=.7)
        s.path('M-36 -62C-46 -40 -48 -20 -44 0',stroke=dk,sw=5)
        if not arm: s.path('M36 -62C46 -40 48 -20 44 0',stroke=darken(coat,.4),sw=5)
        s.rect(-11,-100,22,18,darken(skin,.2),r=7); hair()
def curls(col):
    def f():
        for a,b,r in ((-24,-116,19),(24,-116,19),(-28,-136,19),(28,-136,19),(-16,-154,19),(16,-154,19),(0,-160,18),(0,-128,30)): s.circle(a,b,r,col)
        s.path('M-34 -140A34 34 0 0 1 -10 -166',stroke=lighten(col,.25),sw=5)
    return f
def beanie(col,hr):
    def f():
        s.path('M-30 -128C-32 -104 -26 -92 0 -92S32 -104 30 -128Z',hr); s.path('M-34 -124C-38 -176 38 -176 34 -124Z',col); s.path('M10 -162C32 -156 36 -140 34 -124H14C20 -138 20 -152 10 -162Z',darken(col,.22)); s.rect(-38,-134,76,18,lighten(col,.35),r=9); s.circle(0,-168,11,'#ffffff')
    return f
friend(478,968,1.0,'#ff9f1c',curls('#2a1630'),'#7a4a30',arm=(78,-150)); friend(596,962,1.0,'#7b5cf0',beanie('#ffd447','#8a3f1c'),'#f1c19b')
with s.at(700,966,1.0):                                             # the dog sits too, one ear up
    s.ellipse(6,3,40,7,'#8c2a50',opacity=.35); s.path('M26 -6C52 -8 60 -28 50 -44',stroke='#a9632c',sw=12); s.path('M-30 2C-36 -36 -20 -62 0 -62S36 -36 30 2Z','#d98a45'); s.path('M30 2C36 -36 20 -62 0 -62C16 -44 18 -20 10 2Z','#a9632c',opacity=.75); s.circle(0,-74,23,'#d98a45'); s.path('M-20 -80C-34 -98 -30 -116 -24 -120C-12 -112 -6 -100 -6 -92Z','#8a4a20'); s.path('M8 -94C18 -108 32 -104 40 -92C36 -80 28 -74 20 -78Z','#8a4a20'); s.path('M-20 -54Q0 -44 20 -54',stroke='#ff3850',sw=8)
g=halo('#fff3a0',.9)
for x,y in ((250,846),(330,872),(880,884),(824,862),(1008,884),(420,886),(60,872),(772,868)): s.circle(x,y,15,g); s.circle(x,y,3.6,'#fffbd6')
s.save('/home/user/sky-book/art/georgia-tech-vempala-2.svg')
