import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('virginia-tech-yanardag-2','spring',title='A numbered rope on a jungle trail',
  desc='On a jungle trail at sunrise, Chip in an explorer hat pulls a long rope. Nine photos of the same brown and white dog hang on it, numbered 13 to 21, and number 21 is at the hand of Chip. Older photos lie behind in the grass. On a hill behind, old wooden signs count 19, 20, 21, 22, 23 into thick fog.')
c=s.c
# ---------- quadrupeds in a 100 x 100 frame, facing right; ph = gait phase
def legs(ph,hips,top,foot,w,near,far,paw=None,toes=None,sw=7.5,lift=5):
    """hips: (back x, front x). Far pair first, near pair second; returns two strings"""
    out=[]
    for k,(x,col,p) in enumerate(((hips[0]+6,far,ph+math.pi),(hips[1]+5,far,ph),(hips[0],near,ph),(hips[1],near,ph+math.pi))):
        dx=sw*math.sin(p); up=max(0,math.cos(p))*lift; fx,fy=x+dx,foot-up; kx=x+dx*.35+(1.5 if up else 0); ky=(top+fy)/2
        g=f'<path d="M{f1(x)} {f1(top)}Q{f1(kx)} {f1(ky)} {f1(fx)} {f1(fy)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
        g+=f'<ellipse cx="{f1(fx+1.6)}" cy="{f1(fy+w*.18)}" rx="{f1(w*.66)}" ry="{f1(w*.42)}" fill="{(paw or col) if k>1 else darken(paw or col,.18)}"/>'
        if toes and k>1: g+=''.join(f'<circle cx="{f1(fx+1.6+q)}" cy="{f1(fy+w*.38)}" r="1.1" fill="{toes}"/>' for q in (0.4,3,5.4))
        out.append(g)
    return ''.join(out[:2]),''.join(out[2:])
def P(d,f,extra=''): return f'<path d="{d}" fill="{f}"{extra}/>'
def dino(ph,body='#ff5f97',plate='#ffb21a',belly='#ffd0df',spot='#d93c7c'):
    w=5*math.sin(ph); b=1.2*math.sin(2*ph); dk=darken(body,.2)
    far,near=legs(ph,(38,63),58,81,11,body,darken(body,.3),toes='#fff3d6')
    o=far
    pl=[(17,45+w*.5,5,-18),(25,43+w*.15,7.5,-20),(34.5,38.5,10,-14),(46,35.5,11.5,-2),(57.5,36.2,10,8),(66.5,33,7.5,38),(70.6,24+b,6,62)]
    for x,y,z,r in pl: o+=f'<g transform="translate({f1(x)} {f1(y)}) rotate({r})"><path d="M{f1(-z*.62)} 3Q{f1(-z*.6)} {f1(-z*.6)} 0 {f1(-z*1.25)}Q{f1(z*.6)} {f1(-z*.6)} {f1(z*.62)} 3Z" fill="{plate}"/><path d="M0 {f1(-z*1.25)}Q{f1(z*.6)} {f1(-z*.6)} {f1(z*.62)} 3H{f1(z*.1)}Z" fill="{darken(plate,.2)}"/></g>'
    sil=(f'M5 {f1(43+w)}C13 {f1(50+w*.6)} 22 48 29 43.5C37 36.5 51 33.5 60 38C66 38 68.5 32 69.5 {f1(25+b)}C70.5 {f1(14+b)} 82 {f1(10.5+b)} 89 {f1(15.5+b)}C96 {f1(17+b)} 98 {f1(24+b)} 95.5 {f1(28.5+b)}'
         f'C93 {f1(33+b)} 87 {f1(33.5+b)} 83 {f1(34+b)}C80 40 80.5 47 77.5 55C73 67 60 70 49 69.5C39 69.5 31 66 27 60C19 58 9 {f1(53+w*.8)} 5 {f1(43+w)}Z')
    o+=P(sil,body)
    o+=P(f'M81.5 {f1(36+b)}C80 42 80.5 48 77.5 55C73 67 60 70 49 69.5C41 69.5 34 67.3 29.5 63C44 65 58 62 66 54C71 49 74 42 75.5 {f1(35+b)}C77.5 {f1(35.6+b)} 79.5 {f1(35.9+b)} 81.5 {f1(36+b)}Z',belly)
    for x,y,r in ((37,46,3),(46,43,3.6),(55,46.5,2.8),(41,54,2.2),(27,50,2),(51,52.5,1.8)): o+=f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{f1(r*.8)}" fill="{spot}"/>'
    o+=near
    o+=f'<circle cx="82.6" cy="{f1(20.6+b)}" r="4.3" fill="#fff"/><circle cx="83.6" cy="{f1(21+b)}" r="2.9" fill="{NIGHT}"/><circle cx="82.6" cy="{f1(19.8+b)}" r="1" fill="#fff"/>'
    o+=f'<path d="M95 {f1(27.6+b)}Q90.5 {f1(31.6+b)} 85.4 {f1(28.8+b)}" fill="none" stroke="{NIGHT}" stroke-width="1.7" stroke-linecap="round"/><circle cx="93.6" cy="{f1(20.4+b)}" r="1" fill="{NIGHT}"/><ellipse cx="80" cy="{f1(28+b)}" rx="2.7" ry="1.8" fill="{spot}" opacity=".55"/>'
    return o
def wolf(ph,fur='#8f9ab8',back='#5f6a8c',light='#f1f3fa'):
    w=4*math.sin(ph); b=1.2*math.sin(2*ph)
    far,near=legs(ph,(35,65),56,82,6.4,fur,darken(fur,.32),paw=light)
    o=P(f'M33 43C25 36 14 {f1(38+w)} 4 {f1(49+w)}C6 {f1(55+w)} 16 {f1(58+w*.7)} 24 56C30 55 34 52 35 48Z',back)+P(f'M4 {f1(49+w)}C6 {f1(55+w)} 10 {f1(56.6+w)} 15 {f1(56.9+w)}L12.5 {f1(51+w)}L16 {f1(46+w)}L10.5 {f1(43.6+w)}C8 {f1(45+w)} 6 {f1(47+w)} 4 {f1(49+w)}Z',light)
    o+=far
    o+=P(f'M73 {f1(17+b)}L72.5 {f1(5+b)}L81 {f1(13+b)}Z',darken(back,.25))
    sil=(f'M28 47C31 38 46 38 56 37.5C63 37 67 31 69 {f1(24+b)}C70.5 {f1(16+b)} 78 {f1(12.5+b)} 84 {f1(15.5+b)}C88 {f1(18+b)} 95 {f1(21.5+b)} 98 {f1(24+b)}C99 {f1(27.5+b)} 95 {f1(31+b)} 88 {f1(32+b)}C83 {f1(34+b)} 80 38 79 43'
         f'L80 50L75.5 52L75 59L69.5 58C65 63.5 57 61 51 59.5C44 58 40 61 36 63C29 61 26 54 28 47Z')
    o+=P(sil,fur)
    o+=P(f'M28 47C31 38 46 38 56 37.5C63 37 67 31 69 {f1(24+b)}C70.5 {f1(16+b)} 78 {f1(12.5+b)} 84 {f1(15.5+b)}C80 {f1(17+b)} 76.5 {f1(20+b)} 75.5 {f1(25+b)}C73 34 68 41 61 43L56 42L52 45.5L45 43.5L40 47.5L34 46L28.3 52C27.6 50.6 27.6 48.6 28 47Z',back)
    o+=P(f'M98 {f1(24+b)}C99 {f1(27.5+b)} 95 {f1(31+b)} 88 {f1(32+b)}C83 {f1(34+b)} 80 38 79 43L80 50L75.5 52L75 59L69.5 58L68 52L72 49L71 43.5L75 40.5L74.5 {f1(34+b)}L78.5 {f1(29+b)}C83 {f1(28+b)} 92 {f1(28.6+b)} 98 {f1(24+b)}Z',light)
    o+=near
    o+=P(f'M78 {f1(16+b)}L80.5 {f1(3+b)}L88 {f1(16.5+b)}Z',back)+P(f'M80.4 {f1(14.5+b)}L81.4 {f1(7.5+b)}L85.4 {f1(15+b)}Z','#e9a5b8')
    o+=f'<circle cx="85.4" cy="{f1(21.6+b)}" r="2.5" fill="{NIGHT}"/><circle cx="84.6" cy="{f1(20.7+b)}" r=".9" fill="#fff"/><ellipse cx="97.4" cy="{f1(23.8+b)}" rx="2.5" ry="2" fill="{NIGHT}"/><path d="M95.6 {f1(28+b)}Q91.5 {f1(30.4+b)} 87.5 {f1(28.4+b)}" fill="none" stroke="{NIGHT}" stroke-width="1.4" stroke-linecap="round"/>'
    return o
def woods(sky='#d4f7ea',far='#a8e6cf',mid='#6fcfa8',trunk='#3f9f86',g1='#7ddb6a',g2='#49b858'):
    o=f'<rect width="100" height="100" fill="{sky}"/><circle cx="20" cy="22" r="10" fill="#fff6bf"/>'
    o+=P('M-4 60Q8 46 20 55T46 50T74 54T104 46V80H-4Z',far)
    for x,w,h in ((8,5,64),(31,3.6,60),(56,4.4,62),(90,6,66)): o+=f'<rect x="{x}" y="-2" width="{w}" height="{h+8}" fill="{trunk}"/><rect x="{x+w*.6}" y="-2" width="{w*.4}" height="{h+8}" fill="{darken(trunk,.2)}"/>'
    o+=P('M-4 -4H104V8Q98 17 90 11Q83 20 74 11Q66 18 58 9Q50 19 41 10Q33 19 25 10Q17 18 9 11Q2 15 -4 8Z',mid)+P('M-4 -4H104V2Q95 10 86 4Q74 11 62 3Q50 10 38 4Q24 11 12 4Q4 8 -4 3Z',darken(mid,.16))
    o+=P('M-4 71Q24 64 52 69T104 67V104H-4Z',g1)+P('M-4 86Q30 80 60 85T104 82V104H-4Z',g2)
    return o

def dog(ph):
    b=1.2*math.sin(2*ph); w=6*math.sin(ph*2); fur='#fff4e2'; br='#b9693a'; dk='#7d4224'
    far,near=legs(ph,(35,64),58,83,8.4,fur,'#d2b79a',paw='#ffffff')
    o=f'<path d="M33 47C24 {f1(42+w*.3)} 17 {f1(34+w)} 13 {f1(24+w)}" fill="none" stroke="{br}" stroke-width="8" stroke-linecap="round"/><circle cx="13" cy="{f1(23+w)}" r="4" fill="{fur}"/>'+far
    o+=P(f'M28 50C30 41 44 40 56 40C64 39 67 33 68 {f1(27+b)}L84 {f1(33+b)}C82 42 82 50 78 57C70 66 58 66 50 64C42 63 38 66 33 64C28 61 27 55 28 50Z',fur)
    o+=P('M28 50C30 41 44 40 53 40C57 47 55 55 48 57C42 59 36 56 33 63C28 60 27 55 28 50Z',br)
    o+=P('M57 44C62 40 68 43 68 49C67 54 60 55 57 51C55 49 55 46 57 44Z',br)
    o+=near
    o+=P(f'M64 {f1(24+b)}C63 {f1(11+b)} 78 {f1(6+b)} 87 {f1(12+b)}C91 {f1(16+b)} 92 {f1(20+b)} 97 {f1(22+b)}C101 {f1(26+b)} 98 {f1(33+b)} 90 {f1(34+b)}C80 {f1(38+b)} 65 {f1(37+b)} 64 {f1(24+b)}Z',fur)
    o+=P(f'M64 {f1(24+b)}C63 {f1(11+b)} 76 {f1(7+b)} 83 {f1(10+b)}C80 {f1(16+b)} 84 {f1(23+b)} 80 {f1(28+b)}C75 {f1(33+b)} 66 {f1(33+b)} 64 {f1(24+b)}Z',br)
    o+=P(f'M66 {f1(13+b)}C58 {f1(12+b)} 54 {f1(24+b)} 57 {f1(35+b)}C61 {f1(39+b)} 68 {f1(36+b)} 70 {f1(28+b)}C71 {f1(20+b)} 71 {f1(15+b)} 66 {f1(13+b)}Z',dk)
    o+=f'<path d="M69 40Q77 44 83 {f1(37+b)}" fill="none" stroke="#e8384f" stroke-width="4.6" stroke-linecap="round"/><circle cx="77.6" cy="45" r="2.8" fill="#ffc51f"/>'
    o+=f'<circle cx="82.4" cy="{f1(19.5+b)}" r="3" fill="{NIGHT}"/><circle cx="81.4" cy="{f1(18.4+b)}" r="1.1" fill="#fff"/><ellipse cx="96.6" cy="{f1(23.6+b)}" rx="3.3" ry="2.7" fill="{NIGHT}"/><path d="M95 {f1(28.4+b)}Q90 {f1(32.6+b)} 84.6 {f1(29.4+b)}" fill="none" stroke="{NIGHT}" stroke-width="1.6" stroke-linecap="round"/>'
    o+=P(f'M88.4 {f1(31+b)}C88 {f1(37+b)} 93 {f1(37.6+b)} 93.4 {f1(30+b)}Z','#ff7b93')
    return o
def define(i,svg): s.defs.append(f'<g id="{i}">{svg}</g>')
s.defs.append('<clipPath id="rpc"><rect width="100" height="100" rx="4"/></clipPath>')
for i in range(6): define(f'rpd{i}','<g clip-path="url(#rpc)">'+woods('#ffeebd','#ffd48a','#79cf8a','#4f9e6a','#8fdc62','#54b84c')+'<g transform="translate(0 6)">'+dog(2*math.pi*i/6)+'</g></g>')
R=random.Random(4)
# ---------- sunrise, hills, far jungle
s.rect(-2,-2,1604,1004,s.grad('#ff8fa8','#ffc27a','#fff0a8'))
s.rays(1180,352,'#ffffff',n=20,opacity=.22); s.circle(1180,352,118,'#fff6c9'); s.circle(1180,352,86,'#ffe14d')
s.path('M-10 400C160 300 320 330 470 390S800 330 980 392S1330 300 1610 380V700H-10Z','#b7a2ea'); s.path('M-10 440C200 370 380 420 560 440S960 400 1180 448S1470 390 1610 430V760H-10Z','#7cc7a4')
s.path('M-10 500C240 440 480 500 700 492S1240 470 1610 505V1010H-10Z','#54b86b')
def leaf(x,y,L,rot,col):
    with s.at(x,y,L/100,rot): s.path('M0 0C20 -34 66 -40 104 -6C70 22 24 26 0 0Z',col); s.path('M0 0C30 -4 70 -8 104 -6C70 22 24 26 0 0Z',darken(col,.18)); s.path('M4 -1Q50 -8 92 -6',stroke=lighten(col,.35),sw=3)
def palm(x,y,h,lean=30,k=1):
    s.path(f'M{f1(x-15*k)} {f1(y)}Q{f1(x+lean*.2)} {f1(y-h*.5)} {f1(x+lean-8*k)} {f1(y-h)}L{f1(x+lean+10*k)} {f1(y-h)}Q{f1(x+lean*.4+20*k)} {f1(y-h*.5)} {f1(x+19*k)} {f1(y)}Z','#a8623a')
    for q in range(1,9): t=q/9; s.path(f'M{f1(x-13*k+lean*t*t)} {f1(y-h*t)}q{f1(14*k)} {f1(9*k)} {f1(28*k)} 0',stroke='#7c4226',sw=4*k)
    for r,cc in ((-168,'#1f8a4c'),(-135,'#2fa857'),(-15,'#1f8a4c'),(-45,'#2fa857'),(20,'#27994f'),(160,'#27994f'),(-90,'#43bf60')): leaf(x+lean,y-h,150*k,r,cc)
# the old way: a side path whose signs march into fog
s.path('M-10 640C240 560 520 566 760 560C940 555 1040 540 1100 520L1130 536C1060 570 960 590 780 600C520 616 260 620 -10 712Z','#e9b26a'); s.path('M-10 690C260 604 520 602 780 588C960 578 1060 560 1130 536C1060 570 960 590 780 600C520 616 260 620 -10 712Z','#c98a48')
def sign(x,y,k,n,op=1):
    with s.at(x,y,k,(-4,3,-2,5,-5)[n%5],opacity=op if op<1 else None):
        s.rect(-9,-40,18,140,'#8a5230',r=4); s.rect(2,-40,7,140,'#6b3c22',r=3); s.poly([(-68,-104),(70,-110),(74,-26),(-64,-20)],'#d9955a'); s.poly([(-64,-34),(74,-40),(74,-26),(-64,-20)],'#a9683a'); s.label(4,-68,str(n),size=66,color='#4a2412',weight=900)
sign(196,500,1.12,19); sign(400,478,1.04,20); sign(592,464,.98,21)
photo=lambda i,k: s.raw(f'<g transform="scale({k})"><use href="#rpd{i}"/></g>')
def card(x,y,z,i,rot=0,old=0):
    with s.at(x,y,1,rot):
        s.rect(-z/2-7+8,-z/2-7+11,z+14,z+26,'#123f2c',r=8,opacity=.3); s.rect(-z/2-7,-z/2-7,z+14,z+26,'#fffdf2' if not old else '#efe3c2',r=8)
        with s.at(-z/2,-z/2): photo(i,z/100)
        if old: s.rect(-z/2,-z/2,z,z,'#d9b877',r=5,opacity=.38)
sign(766,462,.92,22); sign(920,458,.84,23)
s.defs.append('<linearGradient id="rpfog" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#fff7e6" stop-opacity="0"/><stop offset=".3" stop-color="#fff7e6" stop-opacity=".62"/><stop offset="1" stop-color="#fff7e6" stop-opacity=".95"/></linearGradient>')
def puffs(L,o): s.path(''.join(f'M{x-r} {y}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0Z' for x,y,r in L),'#fff7ea',opacity=o)
puffs(((700,520,46),(745,450,58),(800,390,64),(860,430,80),(800,490,80),(900,350,70),(900,500,80),(980,400,70),(1000,480,80),(1050,520,50)),.55)
puffs(((880,470,56),(900,400,58),(950,352,58),(1000,400,60),(960,440,80),(1045,460,56),(1010,510,60),(930,520,56)),.72)
# jungle walls
palm(1490,640,400,-46,1.25); palm(1255,600,250,26,.8); palm(-6,640,330,20,1.0)
for x,y,L,r,q in ((1610,130,330,170,'#1f8a4c'),(1620,30,360,196,'#2fa857'),(1610,250,280,150,'#166b3c'),(-10,60,330,14,'#1f8a4c'),(-10,-10,360,30,'#2fa857'),(-10,170,260,-6,'#166b3c'),(300,-20,240,60,'#27994f'),(1290,-20,250,115,'#27994f')): leaf(x,y,L,r,q)
s.prop('parrot',1120,150,150); s.path('M1030 214Q1180 246 1470 170',stroke='#8a5230',sw=15); s.path('M1030 211Q1180 242 1400 184',stroke='#b87a48',sw=5)
# ---------- the main trail
s.path('M-10 760C300 700 700 720 1000 706S1420 690 1610 650V1010H-10Z','#3fa14b'); s.path('M-10 850C300 790 700 800 1000 780S1440 740 1610 716V930C1300 950 800 980 -10 1010Z','#f3c079'); s.path('M-10 990C500 960 1200 950 1610 900V930C1300 950 800 980 -10 1010Z','#cf9450')
for _ in range(26): x=R.uniform(0,1600); s.ellipse(x,890+R.uniform(-60,50)-x*.03,R.uniform(9,22),R.uniform(4,8),'#d9a25c',opacity=.8)
s.path('M-10 1010V966C400 960 1100 950 1610 936V1010Z','#2f8f44')
# dropped photos
card(66,906,104,1,-24,1); card(186,936,110,3,12,1); card(306,914,104,5,-9,1)
# the moving rope
N=9; pts=[]
for q in range(N): t=q/(N-1); pts.append((178+t*956,590+26*math.sin(t*math.pi)-t*26,1.02+.42*t))
hx,hy=1236,556
rope=[(96,640)]+[(x,y) for x,y,_ in pts]+[(hx,hy)]
def smooth(p):
    d=f'M{f1(p[0][0])} {f1(p[0][1])}'
    for i in range(len(p)-1):
        a=p[i-1] if i else p[i]; b=p[i]; e=p[i+1]; g=p[i+2] if i+2<len(p) else e; d+=f'C{f1(b[0]+(e[0]-a[0])/6)} {f1(b[1]+(e[1]-a[1])/6)} {f1(e[0]-(g[0]-b[0])/6)} {f1(e[1]-(g[1]-b[1])/6)} {f1(e[0])} {f1(e[1])}'
    return d
d=smooth(rope); s.path(d,stroke='#5a3218',sw=22); s.path(d,stroke='#ffd98a',sw=14); s.path(d,stroke='#c98a3c',sw=14,dash='5 13',cap='butt')
s.path('M96 640q-26 10 -38 34M96 640q-12 22 -8 44M96 640q-34 -4 -54 8',stroke='#e8b45c',sw=6)
for q,(x,y,k) in enumerate(pts):
    z=92*k; new=q==N-1; cy=y+30+z/2
    s.line(x,y,x,y+30,'#5a3218',6); card(x,cy+2,z,(q*5+1)%6,(-3,2,-2,3)[q%4])
    s.circle(x+3,y+5,27*k,'#123f2c',opacity=.3); s.circle(x,y,27*k,'#ff6392' if new else '#7b5cf5'); s.circle(x,y,27*k,'none',stroke='#ffffff',sw=5); s.label(x,y,str(13+q),size=30*k,color='#1d1238' if new else '#ffffff',weight=900)
# dog on the trail, Chip pulling
with s.at(880,742,2.35): s.ellipse(52,86,36,5,NIGHT,opacity=.25); s.raw(dog(.9))
S=310; X,Y=1420,660; col='#ff8a1f'
s.ellipse(X+6,Y+S*.79,190,24,NIGHT,opacity=.25)
s.chip(X,Y,S,mood='joy',color=col,shoes='#7b5cf5',hat='explorer',arms=False,shadow=False,look=(-5,1),rotate=5)
g2=(1196,628)
tail=f'M{hx} {hy}C{hx+20} {hy+20} {hx+10} {hy+40} {g2[0]} {g2[1]}C{g2[0]-10} {g2[1]+90} {g2[0]+90} {g2[1]+130} {g2[0]+70} {g2[1]+250}q-6 40 -50 38'
s.path(tail,stroke='#5a3218',sw=22); s.path(tail,stroke='#ffd98a',sw=14); s.path(tail,stroke='#c98a3c',sw=14,dash='5 13',cap='butt')
s.arm(X+S*.46,Y+S*.12,X+S*.50,Y+S*.46,X+S*.12,Y+S*.42,S,col) if 0 else None
s.arm(X-S*.47,Y-S*.02,X-S*.60,Y-S*.22,hx+10,hy-2,S,col); s.arm(X-S*.44,Y+S*.22,X-S*.62,Y+S*.12,g2[0]+8,g2[1],S,col); s.glove(hx+8,hy-2,S); s.glove(g2[0]+6,g2[1],S)
card(X+96,Y-S*.70,104,0,12)
s.tag(X+70,Y-S*.70-100,'First',fill='#ffffff',size=40)
s.tag(1110,484,'Newest',fill='#ffffff',size=42); s.tag(176,812,'Dropped',fill='#ffffff',size=40)
s.tag(400,316,'Old way',fill='#ffffff',size=42); s.tag(560,846,'New way',fill='#ffc51f',size=46)
for x,y,L,r,q in ((40,1010,150,-60,'#1f8a4c'),(90,1015,130,-100,'#43bf60'),(560,1012,130,-70,'#1f8a4c'),(610,1015,120,-110,'#2fa857'),(1545,1010,170,-120,'#1f8a4c'),(1585,1012,170,-80,'#43bf60'),(860,1014,110,-80,'#27994f')): leaf(x,y,L,r,q)
for x,y,q in ((330,980,'hibiscus'),(1200,976,'hibiscus'),(1470,984,'butterfly')): s.prop(q,x,y,70)
s.save('/home/user/sky-book/art/virginia-tech-yanardag-2.svg')
