import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('virginia-tech-yanardag-1','spring',title='Shuffling video frames between boards',
  desc='Seen from above, a wooden table holds three game boards. Each has nine picture tiles of one pink dinosaur walking in the same green woods. Chip lifts a tile from two of the boards to swap them. A film strip of a gray wolf runs along the top.')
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

def define(i,svg): s.defs.append(f'<g id="{i}">{svg}</g>')
def use(i): s.raw(f'<use href="#{i}"/>')
s.defs.append('<clipPath id="rvc"><rect width="100" height="100" rx="7"/></clipPath>')
for i in range(9):
    ph=2*math.pi*i/9
    define(f'rvd{i}','<g clip-path="url(#rvc)">'+woods()+'<g transform="translate(0 6)">'+dino(ph)+'</g></g>')
for i in range(5):
    define(f'rvw{i}','<g clip-path="url(#rvc)">'+woods('#dfe6ee','#c3cfdb','#9fb1c4','#7d8fa6','#c6d3c4','#a3b8a8')+'<g transform="translate(0 6)">'+wolf(2*math.pi*i*2/9)+'</g></g>')
R=random.Random(7)
# a little fuzz is left: round 45 of 50
fz=[]
for v in range(3):
    fz.append(''.join(f'<rect x="{R.randint(2,94)}" y="{R.randint(2,94)}" width="4" height="4" fill="{R.choice(["#ffffff","#ffd23f","#7b5cf5","#38c6e8","#ff6392","#123f33"])}"/>' for _ in range(17))); define(f'rvf{v}',fz[-1])
# ---------- wooden table from above
s.rect(-2,-2,1604,1004,s.grad('#d98a45','#b9662f',angle=60))
for k in range(8):
    y=k*128-20; s.rect(-2,y,1604,122,('#dc9049','#cf803c','#e09a54','#c97a38')[k%4],opacity=.75); s.rect(-2,y+120,1604,7,'#8a4520',opacity=.55); s.rect(-2,y,1604,4,'#f3b877',opacity=.6)
    for _ in range(5): x=R.uniform(-60,1500); w=R.uniform(120,320); q=y+R.uniform(22,100); s.path(f'M{f1(x)} {f1(q)}q{f1(w/2)} {f1(R.uniform(-13,13))} {f1(w)} 0',stroke='#a9592a',sw=4,opacity=.35)
    x=((k*611)%1500)+60; s.rect(x,y,6,120,'#8a4520',opacity=.5)
s.path('M-10 -10H760L300 1010H-10Z','#ffe7a8',opacity=.17)
# ---------- the old video: a film strip with frames in order
with s.at(-30,26,1,-1.1):
    s.rect(6,16,1680,196,'#3a1c12',opacity=.35); s.rect(0,0,1680,196,'#241a45'); s.rect(0,0,1680,6,'#4b3b82')
    for k in range(42): s.rect(14+k*40,11,20,15,'#f3dcae',r=4); s.rect(14+k*40,170,20,15,'#f3dcae',r=4)
    for k in range(12):
        with s.at(12+k*138,33,1.29): use(f'rvw{k%5}')
s.tag(196,206,'The old video',fill='#ffffff',size=40)
# ---------- three boards of nine tiles
order=list(range(1,28)); R.shuffle(order); T=126; G=9; hole={0:8,2:6}; held=[]
def tile(n,x,y,k=1.26,rot=0,lift=0):
    with s.at(x,y,1,rot):
        h=k*50
        if lift: s.rect(-h+16,-h+26,2*h+12,2*h+12,'#2c1023',r=14,opacity=.35)
        s.rect(-h-6,-h-6,2*h+12,2*h+12,'#fffdf2',r=14); s.rect(-h-6,h+1,2*h+12,6,'#d8cdb0',r=3)
        with s.at(-h,-h,k): use(f'rvd{n%9}'); use(f'rvf{n%3}')
        s.circle(-h+22,-h+22,23,'#fffdf2'); s.label(-h+22,-h+22,str(n),size=27,color='#113f2f',weight=800)
i=0
for b,(X,Y,rot,col) in enumerate(((278,494,-3.5,'#7b5cf5'),(800,470,1.6,'#ffc51f'),(1322,494,3.2,'#1fb6c9'))):
    with s.at(X,Y,1,rot):
        w=3*T+4*G+62; s.rect(-w/2+14,-w/2+22,w,w,'#3a1c12',r=34,opacity=.4); s.rect(-w/2,-w/2,w,w,darken(col,.3),r=34); s.rect(-w/2,-w/2,w,w-13,col,r=34); s.path(f'M{-w/2+34} {-w/2+12}H{w/2-60}',stroke=lighten(col,.55),sw=8)
        s.rect(-w/2+22,-w/2+22,w-44,w-48,darken(col,.45),r=20)
        for j in range(9):
            n=order[i]; i+=1; x=(j%3-1)*(T+G); y=(j//3-1)*(T+G)-1
            if hole.get(b)==j: held.append(n); s.rect(x-T/2,y-T/2,T,T,darken(col,.62),r=12); s.rect(x-T/2+8,y-T/2+8,T-16,T-16,'none',r=9,stroke=lighten(col,.3),sw=4)
            else: tile(n,x,y,1.18)
# ---------- foreground: word card, pencil, round counter, cookies
with s.at(196,868,1,-7):
    s.rect(-160,-72,336,166,'#3a1c12',r=16,opacity=.35); s.rect(-170,-84,336,166,'#fffdf2',r=16); s.rect(-170,-84,336,44,'#ff6392',r=16); s.rect(-170,-58,336,18,'#ff6392')
    for q in range(5): s.circle(-138+q*68,-62,9,'#ffffff')
    s.label(-2,20,'a dinosaur',size=56,color='#113f2f',weight=800); s.path('M-128 58H118',stroke='#ffc51f',sw=8)
s.prop('pencil',402,908,170,rotate=20,shadow=False)
with s.at(1392,872):
    s.circle(10,16,124,'#3a1c12',opacity=.35); s.circle(0,0,122,'#5a3fd0'); s.circle(0,-3,112,'#7b5cf5'); s.circle(0,-3,93,'#fffdf2')
    import math as _m
    a0=-_m.pi/2; a1=a0+2*_m.pi*.9; s.path(f'M{f1(93*_m.cos(a0))} {f1(-3+93*_m.sin(a0))}A93 93 0 1 1 {f1(93*_m.cos(a1))} {f1(-3+93*_m.sin(a1))}',stroke='#ffc51f',sw=19,cap='butt')
    s.label(0,-20,'Round 45',size=36,color='#113f2f',weight=800); s.label(0,24,'of 50',size=36,color='#113f2f',weight=800)
s.prop('cookie',1548,936,130); s.prop('cookie',1540,812,86,rotate=40)
# ---------- Chip leans in over the near edge and swaps two tiles
S=300; X,Y=800,930; col='#38c172'
hl,hr=(548,800),(1052,800)
s.ellipse(806,990,200,60,'#3a1c12',opacity=.3)
for sx,(hx,hy),bx in ((-1,hl,610),(1,hr,990)): s.arm(X+sx*S*.46,Y+S*.02,bx,900,hx+sx*-20,hy+66,S,col)
s.chip(X,Y,S,mood='joy',color=col,arms=False,shadow=False,look=(0,-4))
tile(held[0],hl[0],hl[1],1.42,-9,1); tile(held[1],hr[0],hr[1],1.42,9,1)
for x,y in ((hl[0]+48,hl[1]+72),(hr[0]-48,hr[1]+72)): s.glove(x,y,S)
s.arrow(632,752,968,752,color='#ff6392',sw=17,curve=62); s.arrow(968,786,632,786,color='#ffffff',sw=17,curve=-40)
s.tag(800,706,'Shuffle!',fill='#ffffff',size=46)
s.save('/home/user/sky-book/art/virginia-tech-yanardag-1.svg')
