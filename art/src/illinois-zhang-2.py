import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('illinois-zhang-2','harbor',title='A bookshop with a bug in it',
  desc='A two-floor bookshop at night with an open front, a striped awning and a sign that says One big program. A small purple robot with a backpack and a map, labeled Roaming agent, has left a long trail of footprints along both floors and over two ladders. At the front counter Chip, a green computer chip with round glasses, holds a magnifying glass over a ladybug that sits on a glowing red line in a giant open book, and writes on a slip of paper with a pencil. Beside Chip stand piles of slips labeled 40 possible fixes, the tallest with a green check mark. Three arrow-shaped boards on the counter say 1 Find, 2 Fix, 3 Check.')
c=s.c; INK=c.ink; cos,sin,rad=math.cos,math.sin,math.radians
CORAL,YEL,MINT,NAVY,PEACH=c.a,c.b,c.d,'#12305e',c.sky[2]
VIO,VIO2,VIO3='#8a63f0','#6a45d0','#4a2fa8'              # the roaming agent and its footprints

# ================================================================== helpers
def line_(P): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in P)
def fadeR(col,o0,mid=.5):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def fadeL(col,o0,o1,x1=0,y1=0,x2=0,y2=1):
    i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def clipped(shape,*draw):
    """paths (d, colour, opacity) that never leave the shape"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d,q,o in draw: s.path(d,q,opacity=o)
    s.raw('</g>')

# ================================================================== the shop: two floors of shelves
GY0,GY1,GY2=280,344,361       # gallery: back of the floor, front of the floor, bottom of its edge
FY0,FY1=505,600               # ground floor: back and front
s.rect(-2,-2,1604,610,s.grad('#2f63a6','#25508c'))
BOOKS=['#ff5a4d','#ffcf4a','#2fc2a0','#ffb98f','#7cc0f5','#f6ead2','#a184f0','#ff8fae','#ff9440','#1f9a9a','#d63c52','#5b8ff0']
def shelf_row(x0,x1,base,h,seed,tone=.12,gaps=()):
    """one row of books on a board; gaps: (x0, x1) kept free"""
    r=random.Random(seed); D={}; add=lambda q,x,y,w,hh: D.setdefault(q,[]).append(f'M{f1(x)} {f1(y)}h{f1(w)}v{f1(hh)}h{f1(-w)}z'); last=None
    s.rect(x0,base-h,x1-x0,h,'#183a6b'); x=x0+5
    while x<x1-14:
        w=r.uniform(13,29); g=[b for a,b in gaps if a-w<x<b]
        if g: x=g[0]+3; continue
        w=min(w,x1-5-x); hh=h*r.uniform(.60,.90); q=r.choice([k for k in BOOKS if k!=last]); last=q; q=mix(q,'#1f4580',tone); y=base-hh
        add(q,x,y,w,hh); add(darken(q,.24),x+w*.74,y,w*.26,hh)
        t=r.random(); lt=lighten(q,.55) if lum(q)<.45 else darken(q,.30)
        if t<.4: add(lt,x+w*.16,y+hh*.16,w*.5,4.5); add(lt,x+w*.16,y+hh*.76,w*.5,4.5)
        elif t<.7: add(lt,x+w*.18,y+hh*.20,w*.46,hh*.26)
        elif t<.85: add(lt,x,y+hh*.12,w*.74,3.5); add(lt,x,y+hh*.22,w*.74,3.5)
        x+=w+(0 if r.random()<.86 else r.uniform(4,10))
    for q,d in D.items(): s.path(''.join(d),q)
    s.rect(x0,base-h,x1-x0,9,NIGHT,opacity=.28); s.rect(x0-2,base,x1-x0+4,10,'#6ea6e2'); s.rect(x0-2,base+7,x1-x0+4,4,'#3f75b5')
def post(x,y0,y1,w=16): s.rect(x-w/2,y0,w,y1-y0,'#5b95d6'); s.rect(x+w*.12,y0,w*.38,y1-y0,'#3f75b5')
for i,(a,b) in enumerate(((36,330),(330,628),(920,1238),(1238,1566))):
    shelf_row(a,b,190,84,f'g{i}'); shelf_row(a,b,GY0-10,80,f'h{i}')
for i,(a,b) in enumerate(((36,300),(300,566),(566,850),(850,1130),(1130,1432))):
    shelf_row(a,b,431,72,f'e{i}',.08); shelf_row(a,b,FY0-10,64,f'f{i}',.08)
for x in (36,330,628,920,1238,1566): post(x,100,GY0)
for x in (300,566,850,1130,1432): post(x,GY2,FY0)

# night window in the gallery: the moon over the roofs of a small town
wx,wy,ww,wh=648,122,252,GY0-122
def house(x,w,h,rh,wall,wins,base=284):
    """a small house at night; wins: (x, y from the eaves, lit)"""
    y=base-h; dk=darken(wall,.30); s.rect(x,y,w,h,wall); s.rect(x+w*.68,y,w*.32,h,dk); s.poly([(x-6,y),(x+w/2,y-rh),(x+w+6,y)],darken(wall,.52)); s.poly([(x-6,y),(x+w/2,y-rh),(x+w*.60,y-rh*.80),(x+8,y)],darken(wall,.38))
    for a,b,on in wins: s.rect(x+a,y+b,10,13,'#ffd75a' if on else '#23306f',r=1.5)
def star(x,y,r): s.path(f'M{x} {y-r}Q{x+r*.18:.1f} {y-r*.18:.1f} {x+r} {y}Q{x+r*.18:.1f} {y+r*.18:.1f} {x} {y+r}Q{x-r*.18:.1f} {y+r*.18:.1f} {x-r} {y}Q{x-r*.18:.1f} {y-r*.18:.1f} {x} {y-r}Z','#fff6d2')
ARCH=f'M{wx} {GY0}V{wy+90}A{ww/2} 90 0 0 1 {wx+ww} {wy+90}V{GY0}Z'; s.path(f'M{wx-14} {GY0}V{wy+90}A{ww/2+14} 104 0 0 1 {wx+ww+14} {wy+90}V{GY0}Z','#fff1dc'); cp=s.clip(f'<path d="{ARCH}"/>'); s.raw(f'<g clip-path="{cp}">')
s.rect(wx,wy-4,ww,wh+6,s.grad('#17226a','#34449f','#7a74cf')); s.circle(wx+64,188,52,'#fff3c4',opacity=.16); s.circle(wx+64,188,33,'#fff3c4')
for x,y,r in ((-12,-9,7),(8,11,9),(11,-13,4.5),(-9,14,4)): s.circle(wx+64+x,188+y,r,'#f3dc98')
for x,y,r in ((150,176,8),(184,158,5),(206,186,7),(228,166,4.5),(24,226,5),(112,160,5),(166,196,4)): star(wx+x,y,r)
house(wx-8,58,44,28,'#b8557f',((12,10,1),(30,10,0))); house(wx+60,52,30,24,'#2f93a0',((9,9,1),(27,9,1)))
s.rect(wx+116,250,6,30,'#4a2f5e'); s.circle(wx+119,240,19,'#1f7a78'); s.circle(wx+114,234,11,'#2f9c8c')
house(wx+138,42,68,34,'#e07a54',((8,10,1),(23,10,1),(8,32,0),(23,32,1))); house(wx+184,74,42,30,'#7a5fd0',((10,10,1),(28,10,1),(50,10,0)))
s.raw('</g>'); s.rect(wx+ww/2-5,wy-4,10,wh+4,'#fff1dc'); s.rect(wx,202,ww,9,'#fff1dc'); s.rect(wx-24,GY0-10,ww+48,12,'#ffe2bf',r=4)

# door to the street, with a lamp outside
dx=1452
s.rect(dx-14,GY2,142,FY0-GY2+4,'#fff1dc',r=6); cp=s.clip(f'<rect x="{dx}" y="{GY2+12}" width="114" height="{FY0-GY2-8}"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(dx,GY2+12,114,FY0-GY2-8,s.grad('#22307c','#5a62bb'))
house(dx-10,50,48,26,'#2f93a0',((16,10,1),(32,10,1)),base=462); house(dx+44,36,34,20,'#b8557f',((22,8,1),),base=462)
s.rect(dx,460,114,60,'#3a3f86'); s.rect(dx,460,114,5,'#6f76c6'); s.poly([(dx+64,466),(dx+114,466),(dx+114,520),(dx+42,520)],'#565cab')
s.circle(dx+92,401,34,'#ffe28a',opacity=.20); s.circle(dx+92,401,21,'#ffe28a',opacity=.28); s.line(dx+92,410,dx+92,486,'#141d4d',5); s.rect(dx+84,390,16,20,'#ffe9a8',r=3); s.path(f'M{dx+81} 391L{dx+92} 381L{dx+103} 391Z','#141d4d'); s.rect(dx+83,409,18,4,'#141d4d',r=2); s.raw('</g>')
s.rect(dx+52,GY2+10,9,FY0-GY2-6,'#fff1dc'); s.rect(dx,430,114,8,'#fff1dc'); s.circle(dx+46,462,5,YEL); s.circle(dx+68,462,5,YEL)

# floors
s.rect(-2,GY0,1604,GY1-GY0,s.grad('#ffc894','#ffdcb4')); s.rect(-2,FY0,1604,FY1-FY0+20,s.grad('#ffbf88','#ffd6a8'))
for (y0,y1) in ((GY0,GY1),(FY0,FY1)):
    for k in range(-2,30): x=800+(k-14)*66; s.path(f'M{f1(x)} {y0}L{f1(800+(x-800)*1.12)} {y1}',stroke='#f0a36a',sw=3,cap='butt')
    s.rect(-2,y0,1604,7,NIGHT,opacity=.16)
s.rect(-2,GY1,1604,GY2-GY1,'#c26f3c'); s.rect(-2,GY1,1604,5,'#fff0da'); s.rect(-2,GY2,1604,16,NIGHT,opacity=.22)
for k in range(27): s.rect(14+k*60,GY1+8,30,5,'#e79a5e',r=2.5)

# ================================================================== the long way round: ladders and footprints
def ladder(xb,yb,xt,yt,w=54,n=8):
    ux,uy=xt-xb,yt-yb
    for i in range(n): t=(i+.7)/n; x,y=xb+ux*t,yb+uy*t; s.line(x,y+3,x+w,y+3,'#8a4a28',9); s.line(x,y,x+w,y,'#f3b169',7)
    for d in (0,w): s.line(xb+d+3,yb+2,xt+d+3,yt+2,'#8a4a28',11); s.line(xb+d,yb,xt+d,yt,'#ffc98a',9)
    return [(xb+ux*(i+.7)/n,yb+uy*(i+.7)/n) for i in range(n)]
s.defs.append(f'<g id="iz2p"><path d="M-4 -8.5C6 -12 22 -11 22 0S6 12 -4 8.5Z"/><rect x="-21" y="-8" width="13" height="16" rx="5"/></g>')
def trail(P,stride=52,off=11.5,start=0,sq=.56):
    """robot footprints along a path over the floor, left and right in turn"""
    seg=[(a,b,math.hypot(b[0]-a[0],(b[1]-a[1])/sq)) for a,b in zip(P,P[1:])]; L=sum(z for _,_,z in seg); t=stride*.5; k=start; n=0
    while t<L:
        w=t
        for a,b,z in seg:
            if w<=z: break
            w-=z
        x,y=a[0]+(b[0]-a[0])*w/z,a[1]+(b[1]-a[1])*w/z; an=math.degrees(math.atan2((b[1]-a[1])/sq,b[0]-a[0])); o=off*(1 if k%2 else -1); q=rad(an+90)
        s.raw(f'<use href="#iz2p" fill="{VIO2}" transform="translate({f1(x+cos(q)*o)} {f1(y+sin(q)*o*sq)}) scale(1.2 {sq*1.2:.2f}) rotate({f1(an)})"/>'); t+=stride; k+=1; n+=1
    return n
def arc(cx,cy,rx,ry,a0,a1,n=9): return [(cx+rx*cos(rad(a0+(a1-a0)*i/n)),cy+ry*sin(rad(a0+(a1-a0)*i/n))) for i in range(n+1)]
n=0
n+=trail([(1506,524),(1420,540),(1300,556),(1100,552),(930,546),(890,540)])                                   # in by the door
n+=trail([(918,327),(1000,328),(1200,329),(1470,328)]+arc(1510,312,38,16,90,-90)+[(1440,296),(1200,297),(900,298),(560,298),(300,297),(130,297)]+arc(88,312,38,16,270,90)+[(140,328),(330,329),(540,327)])
n+=trail([(606,532),(670,524),(760,523)]+arc(784,542,42,19,-90,90)+[(700,563),(560,566),(420,557),(300,541),(222,548)])
print('footprints',n)
la=ladder(556,566,582,302); lb=ladder(842,566,872,302)
for L in (la,lb):
    for i,(x,y) in enumerate(L): s.rect(x+(9 if i%2 else 30),y-8.5,21,10.5,VIO2,r=5)

# awning, sign, pillars
def lamp(x,y0,y,k=1):
    s.circle(x,y+34*k,120*k,fadeR('#ffd98a',.36)); s.line(x,y0,x,y,'#0f2a52',4); s.path(f'M{x-34*k} {y+30*k}Q{x-30*k} {y} {x} {y-6*k}Q{x+30*k} {y} {x+34*k} {y+30*k}Z',YEL); s.path(f'M{x+6*k} {y-5*k}Q{x+30*k} {y} {x+34*k} {y+30*k}H{x+16*k}Q{x+18*k} {y+8*k} {x+6*k} {y-5*k}Z','#e59a26'); s.ellipse(x,y+30*k,34*k,7*k,'#fff6d2')
for x in (182,480,1080,1402): lamp(x,100,140)

# ================================================================== the roaming agent
def robot(x,y,k=1):
    """a small explorer; x,y = the ground between its feet"""
    with s.at(x,y,k):
        s.ellipse(4,2,74,10,NIGHT,opacity=.22)
        s.rect(-98,-138,66,96,'#c2662f',r=18); s.rect(-98,-138,22,96,'#e58a45',r=11); s.rect(-94,-100,52,40,'#a5522a',r=9); s.rect(-74,-104,12,16,YEL,r=3)      # backpack
        s.rect(-104,-158,78,26,MINT,r=13); s.circle(-38,-145,13,'#1f9a86'); s.circle(-38,-145,6,'#8fe6d2')
        for sx in (-1,1): s.line(sx*20,-46,sx*22,-12,VIO3,15); s.path(f'M{sx*22-20} 0v-8a13 13 0 0 1 13 -13h16a14 14 0 0 1 14 14v7Z',VIO2 if sx<0 else VIO3)
        s.rect(-48,-122,96,82,VIO,r=26); clipped('<rect x="-48" y="-122" width="96" height="82" rx="26"/>',('M50 -122V-38H-30C14 -44 40 -76 36 -122Z',VIO2,None)); s.path('M-38 -98a16 16 0 0 1 14 -15',stroke='#c0a8ff',sw=5)
        s.path('M-30 -120L-34 -44',stroke='#e58a45',sw=9)
        s.path('M42 -102Q84 -104 106 -74',stroke=VIO3,sw=15); s.circle(109,-70,12.5,'#ffd2b0'); s.line(112,-66,127,-50,'#ffd2b0',9.5); s.line(104,-60,108,-54,'#f0b48c',5)
        s.rect(-62,-206,124,92,VIO,r=34); clipped('<rect x="-62" y="-206" width="124" height="92" rx="34"/>',('M64 -206V-112H-40C20 -118 52 -156 46 -206Z',VIO2,None))
        s.rect(-46,-186,92,56,NIGHT,r=24); s.path('M-34 -168a14 14 0 0 1 12 -11',stroke='#5b4a9a',sw=5)
        s.circle(-12,-160,10,'#7ff5df'); s.circle(24,-160,10,'#7ff5df'); s.path('M-4 -143q10 8 20 0',stroke='#7ff5df',sw=5)
        s.rect(-74,-172,14,30,'#ffb98f',r=6); s.rect(60,-172,14,30,'#e58a45',r=6)
        with s.at(8,-66,1,-7):                           # a map with a tangled route
            s.poly([(-36,-24),(-12,-30),(12,-24),(36,-30),(36,22),(12,28),(-12,22),(-36,28)],'#fff6e3'); s.poly([(-12,-30),(12,-24),(12,28),(-12,22)],'#efdcb8'); s.path('M-28 14C-20 -14 -4 -8 -8 8S14 14 8 -8S24 -18 24 0',stroke=VIO2,sw=4,dash='6 6',cap='butt'); s.circle(25,6,5,CORAL)
        s.path('M-42 -100Q-62 -74 -34 -62',stroke=VIO3,sw=15); s.circle(-30,-60,12.5,'#ffd2b0')
        s.path('M88 -180q-13 19 0 26q13 -7 0 -26Z','#a9e6ff')
        s.ellipse(0,-200,84,13,'#c9a066'); s.path('M-50 -202C-50 -252 50 -252 50 -202Z','#ecc98e'); s.path('M12 -238C40 -234 50 -220 50 -202H22Z','#c9a066'); s.rect(-50,-214,100,12,CORAL,r=4)      # safari hat
robot(120,568,1.04)

# ================================================================== the counter, seen from above
s.rect(-2,592,1604,262,s.grad('#c9713f','#b85f34')); s.rect(-2,586,1604,10,'#f0a869'); s.rect(-2,596,1604,8,'#7d3a1e',opacity=.35)
for y,o in ((640,.5),(700,.5),(768,.5)): s.line(-2,y,1602,y,'#a04f2a',4,opacity=o)

# ---------- the giant book
SX0,YB,YF=520,602,836
def pg(side,u,v,lift=1):
    hw=336+88*v; y=YB+(YF-YB)*v; return (SX0+side*hw*u,y-lift*(40+12*v)*(1-math.exp(-u*5.2))*(1-.60*u))
U=[0,.02,.045,.075,.11,.15,.2,.26,.33,.41,.5,.6,.7,.8,.9,1]
s.poly([(SX0-392,YB+4),(SX0+392,YB+4),(SX0+478,YF+34),(SX0-478,YF+34)],NIGHT,opacity=.22)
s.poly([(SX0-362,YB-6),(SX0+362,YB-6),(SX0+446,YF+16),(SX0-446,YF+16)],'#2f6fc4'); s.poly([(SX0-446,YF+16),(SX0+446,YF+16),(SX0+446,YF+25),(SX0-446,YF+25)],'#1d4a8c')
for sx in (-1,1):                                        # page block and page
    top=[pg(sx,u,1) for u in U]; low=[(SX0+sx*424*u,YF+13) for u in U]; s.poly(top+low[::-1],'#ecd9b6')
    for q in (.25,.5,.75): s.path(line_([(a[0],a[1]+(b[1]-a[1])*q) for a,b in zip(top,low)]),stroke='#cbb28a',sw=2.5)
    s.poly([pg(sx,1,v) for v in (0,.5,1)]+[(SX0+sx*(424+5),YF+13),(SX0+sx*(336+5),YB+6)],'#d9c39c')
    s.poly([pg(sx,u,0) for u in U]+[pg(sx,1,v) for v in (.33,.66)]+[pg(sx,u,1) for u in U[::-1]]+[pg(sx,0,v) for v in (.66,.33)],'#fffaf0' if sx<0 else '#fff5e2')
    for k in range(9):                                   # the page darkens as it dips into the spine
        u0,u1=k*.019,(k+1)*.019+.002; s.poly([pg(sx,u0,0),pg(sx,u1,0),pg(sx,u1,1),pg(sx,u0,1)],mix('#b8925c' if sx<0 else '#a98250','#fffaf0' if sx<0 else '#fff5e2',((k+.5)/9)**.62))
with s.at(52,702,.94):
    s.ellipse(10,50,56,14,NIGHT,opacity=.25); s.path('M34 -22C74 -30 74 26 32 22',stroke='#d99a1c',sw=12); s.path('M-40 -40H40L34 38Q32 50 18 50H-18Q-32 50 -34 38Z',YEL); s.path('M14 -40H40L34 38Q32 50 18 50H0C14 30 18 0 14 -40Z','#e59a26'); s.ellipse(0,-40,40,11,'#fff1c4'); s.ellipse(0,-39,32,7.5,'#7d3a1e')
    s.path('M-7 28C-40 6 -32 -20 -18 -20Q-10 -20 -7 -10Q-4 -20 4 -20C18 -20 26 6 -7 28Z',CORAL); s.path('M-25 -5a11 11 0 0 1 6 -8',stroke='#ffb3a6',sw=4)
    s.path('M-12 -62q-12 -14 0 -28t0 -26M10 -62q-12 -14 0 -28t0 -26',stroke='#ffffff',sw=6,opacity=.75)
CODE=['#4a86d8','#2fae90','#9270f0','#f0913c','#9fb4d2']
def bar(side,t0,t1,v,col,w=1,op=None,n=6):
    """a line of code: t runs from the left edge of the page (0) to the right (1)"""
    P=[pg(side,(1-t) if side<0 else t,v) for t in [t0+(t1-t0)*i/n for i in range(n+1)]]; s.path(line_(P),stroke=col,sw=f1((8.5+3*v)*w),opacity=op)
rows_l=[(.10,[(.0,.20,3),(.23,.52,0)]),(.21,[(.06,.30,1),(.33,.66,4)]),(.32,[(.12,.40,0),(.43,.58,2),(.61,.74,4)]),(.43,[(.12,.28,2),(.31,.70,4)]),(.54,[(.06,.24,3),(.27,.48,0)]),(.66,[(.0,.18,1),(.21,.60,4)]),(.78,[(.06,.36,0),(.39,.52,3),(.55,.72,1)]),(.90,[(.06,.26,2),(.29,.62,4)])]
rows_r=[(.24,[(.0,.22,1),(.25,.64,4)]),(.36,[(.06,.34,2),(.37,.52,3),(.55,.70,0)]),(.48,[(.12,.44,4),(.47,.72,1)]),(.80,[(.12,.30,3),(.33,.74,0)]),(.92,[(.06,.42,4),(.45,.66,2)])]
for side,rows in ((-1,rows_l),(1,rows_r)):
    for v,L in rows:
        for a,b,q in L: bar(side,.10+a,.10+b,v,CODE[q])
bar(1,.10,.60,.10,YEL,2.6); bar(1,.13,.42,.10,'#8a5a10',1)
RV=.66                                                   # the wrong line, glowing red
for w,o in ((5.6,.16),(3.8,.28),(2.5,.40)): bar(1,.10,.93,RV,'#ff5a4d',w,o)
bar(1,.10,.93,RV,'#ff2f2a',1.55); bar(1,.11,.92,RV-.008,'#ffb3a6',.36)

# ================================================================== Chip behind the counter
CX,CY,CS,LEAN=1106,462,340,-5; K=CS/200; ARM=darken(MINT,.12)
W=lambda u,v: (CX+K*(u*cos(rad(LEAN))-v*sin(rad(LEAN))),CY+K*(u*sin(rad(LEAN))+v*cos(rad(LEAN))))
def arm(p,b,q): s.path(f'M{f1(p[0])} {f1(p[1])}Q{f1(b[0])} {f1(b[1])} {f1(q[0])} {f1(q[1])}',stroke=ARM,sw=17*K)
H1,H2=(914,672),(1184,694)
arm(W(-84,22),(842,560),H1); arm(W(82,30),(1340,694),(1164,732))
cp=s.clip('<rect x="800" y="100" width="700" height="489"/>'); s.raw(f'<g clip-path="{cp}">')
s.chip(CX,CY,CS,pose='stand',mood='happy',arms=False,rotate=LEAN,shadow=False,look=(-6,7),color=MINT); s.raw('</g>')
with s.at(CX,CY,K,LEAN):                                 # reading glasses
    for x in (-23,24): s.circle(x-2,-11,25,'none',stroke='#1f3f7a',sw=6)
    s.path('M-1 -13q2 -5 4 0',stroke='#1f3f7a',sw=6); s.path('M-50 -14L-58 -20M47 -14L57 -20',stroke='#1f3f7a',sw=6)

# ---------- magnifier over the bug
LX,LY,LR=718,729,106
hx,hy=H1; a=math.atan2(hy-LY,hx-LX); s.ellipse(LX+14,LY+24,LR+8,LR*.96,NIGHT,opacity=.18)
x0,y0=LX+cos(a)*(LR+4),LY+sin(a)*(LR+4); x1,y1=hx+cos(a)*46,hy+sin(a)*46; s.line(x0,y0,x1,y1,'#8a4a20',30); s.line(x0-1,y0-4,x1-1,y1-4,'#e79a4e',18); s.line(x0,y0,x0+cos(a)*20,y0+sin(a)*20,'#d99a1c',34)
cp=s.clip(f'<circle cx="{LX}" cy="{LY}" r="{LR}"/>'); s.raw(f'<g clip-path="{cp}">'); s.circle(LX,LY,LR,'#f3fbff')
for x,y,w,q in ((LX-118,LY-78,86,4),(LX-18,LY-80,120,1),(LX-110,LY+84,66,3),(LX-30,LY+82,120,0)): s.rect(x,y,w,17,mix(CODE[q],'#f3fbff',.35),r=8.5)
for w,o in ((78,.16),(58,.26)): s.rect(LX-130,LY+36-w/2,260,w,'#ff5a4d',r=w/2,opacity=o)
s.rect(LX-130,LY+22,260,28,'#ff2f2a'); s.rect(LX-130,LY+26,260,6,'#ffb3a6')
s.raw('</g>')
def ladybug(x,y,k=1,flip=False):
    with s.at(x,y,k,0,flip):
        for a_,b_ in ((-32,-44),(-2,-4),(30,42)): s.path(f'M{a_} 12L{b_} 34',stroke=NIGHT,sw=8)
        s.path('M-66 -22Q-74 -46 -90 -48M-50 -22Q-50 -48 -64 -60',stroke=NIGHT,sw=5.5); s.circle(-91,-48,6,NIGHT); s.circle(-65,-61,6,NIGHT)
        B='M-56 20C-62 -30 -30 -62 8 -62C50 -62 72 -24 64 20Z'; s.path(B,'#ff4238'); clipped(B,('M70 -66V24H-40C16 16 48 -14 40 -66Z','#cf2340',None),('M4 -64C-10 -34 -12 -6 -6 24L0 24C-6 -6 -2 -34 12 -64Z',NIGHT,None),('M-44 -14a10 10 0 1 0 20 0a10 10 0 1 0 -20 0M14 -34a11 11 0 1 0 22 0a11 11 0 1 0 -22 0M34 0a10 10 0 1 0 20 0a10 10 0 1 0 -20 0M6 4a9 9 0 1 0 18 0a9 9 0 1 0 -18 0M-28 12a8 8 0 1 0 16 0a8 8 0 1 0 -16 0',NIGHT,None)); s.path('M-40 -30C-32 -42 -20 -50 -8 -52',stroke='#ff9f93',sw=6)
        s.circle(-62,0,27,NIGHT); s.path('M-82 -8a22 22 0 0 1 14 -14',stroke='#5b4a9a',sw=5)
        for ex in (-72,-51): s.circle(ex,-4,9.5,'#ffffff'); s.circle(ex-2,-6,4.8,NIGHT)
        s.path('M-72 13q9 7 18 0',stroke='#ffffff',sw=4.5)
ladybug(LX-6,LY+5,.90,flip=True)
s.circle(LX,LY,LR,'#bfe9ff',opacity=.16); s.circle(LX,LY,LR,'none',stroke='#d99a1c',sw=20); s.circle(LX,LY,LR+1,'none',stroke=YEL,sw=12); s.path(f'M{LX-78} {LY-34}A{LR*.75} {LR*.75} 0 0 1 {LX-28} {LY-82}',stroke='#ffffff',sw=11); s.path(f'M{LX-10} {LY-88}h2',stroke='#ffffff',sw=11)

# ---------- fixes: one being written, 39 in the piles (15 and the winner, 11, 8, 4)
def diff(x,y,k=1):
    """a small edit: one line out, one line in"""
def slip(pts,col): s.poly([(x+5,y+7) for x,y in pts],NIGHT,opacity=.2); s.poly(pts,col)
slip([(1026,764),(1128,758),(1160,826),(1036,834)],'#fffaf0'); s.path('M1042 780L1106 776',stroke='#ff5a4d',sw=10); s.path('M1046 802L1090 799',stroke='#22a884',sw=10)
def pile(x,n,col,base=790,w=86,h=7.4):
    r=random.Random(n); dk,lt=darken(col,.26),lighten(col,.25); s.poly([(x-w/2-20,base-16),(x+w/2+14,base+8),(x-w/2,base+8)],NIGHT,opacity=.2)
    s.rect(x-w/2-1.5,base-n*h,w+3,n*h,dk)
    for i in range(n):
        o=r.uniform(-1.8,1.8); y=base-(i+1)*h; s.rect(x-w/2+o,y,w,h,col if i%2 else lt); s.rect(x-w/2+o,y+h-1.8,w,1.8,dk)
    y=base-n*h; L=x-w/2-2; s.poly([(L,base),(L,y),(L-13,y-19),(L-13,base-19)],dk); s.path(''.join(f'M{f1(L)} {f1(base-i*h)}l-13 -19' for i in range(1,n)),stroke=mix(dk,col,.55),sw=1.6,cap='butt'); s.poly([(L,y),(L,y+1),(x+w/2+2,y+1),(x+w/2+2,y)],dk); o=0; s.poly([(L,y),(L-13,y-19),(x+w/2-17,y-19),(x+w/2+2,y)],'#fffaf0'); return y
pile(1450,11,'#ffcf4a'); pile(1543,4,'#ff9aa8'); pile(1262,8,'#7cc0f5'); y=pile(1356,15,'#46cfae')
s.rect(1318,y-26,72,18,'#7d3a1e',r=4); s.rect(1318,y-26,72,6,'#d98a4a',r=3)
with s.at(1357,y-86,1,4):
    s.rect(-47,-66,102,132,NIGHT,r=8,opacity=.2); s.rect(-52,-72,104,134,'#fffaf0',r=8); s.rect(-52,-72,104,14,'#46cfae',r=6); s.line(-34,-36,22,-36,'#ff5a4d',9); s.line(-34,-14,34,-14,'#22a884',9)
    s.circle(14,32,34,'#15936c'); s.circle(12,29,34,'#22b586'); s.path('M-4 30l11 12l21 -26',stroke='#ffffff',sw=10)

# ---------- hands and pencil
def fist(p,an,k=K):
    with s.at(p[0],p[1],k,an):
        s.circle(1,2,18.5,'#ffffff'); s.path('M-14 14a18.5 18.5 0 0 0 30 0',stroke='#d9d3ee',sw=5)
        for x in (-13,-4.5,4,12.5): s.rect(x-4.6,-19,9.2,24,'#ffffff',r=4.6)
        for x in (-8.7,-.2,8.3): s.line(x,-15,x,-1,'#cfc6ea',2.6)
fist(H1,math.degrees(a))
def pencil(x,y,ang,L=190,w=24,col='#ff8a3d'):
    with s.at(x,y,1,ang):
        s.poly([(0,0),(36,-w/2),(36,w/2)],'#ffe3bd'); s.poly([(0,0),(14,-w*.2),(14,w*.2)],INK); s.rect(34,-w/2,L-64,w,col); s.rect(34,-w/2,L-64,w*.34,lighten(col,.4)); s.rect(34,w*.2,L-64,w*.3,darken(col,.25)); s.rect(L-32,-w/2-1,14,w+2,'#d5cbee'); s.path(f'M{L-19} {-w/2}h9a9 9 0 0 1 9 9v{w-18}a9 9 0 0 1 -9 9h-9Z','#ff6f91')
pencil(1092,800,-52,L=206); fist((1150,726),-52)

# ================================================================== the front of the counter: three painted boards, always in this order
s.rect(-2,850,1604,16,'#f0a869'); s.rect(-2,864,1604,140,'#3f82c8')
for k in range(20): x=18+k*84; s.rect(x,864,5,140,'#3070b4'); s.rect(x+5,864,3,140,'#5d9bdb')
s.rect(-2,864,1604,13,NIGHT,opacity=.26)
def board(x0,x1,col,n,t,first=False,tx=None,tilt=0,seed=1):
    """an arrow-shaped plank, painted, nailed to the counter"""
    y0,y1,h=886,970,32; ym=(y0+y1)/2; dk,lt=darken(col,.26),lighten(col,.35)
    with s.at((x0+x1)/2,ym,1,tilt):
        a,b,u,v=(x0-x1)/2,(x1-x0)/2,y0-ym,y1-ym
        P=f'M{a+6} {u}H{b-h-5}Q{b-h} {u} {b-h+4} {u+5}L{b-3} -4Q{b} 0 {b-3} 4L{b-h+4} {v-5}Q{b-h} {v} {b-h-5} {v}H{a+6}Q{a} {v} {a+(0 if first else 3)} {v-7}'+('V' if first else f'L{a+h-2} 3Q{a+h} 0 {a+h-2} -3L{a+3} ')+f'{u+7}Q{a} {u} {a+6} {u}Z'
        s.raw('<g transform="translate(5 14)">'); s.path(P,NIGHT,opacity=.28); s.raw('</g><g transform="translate(0 8)">'); s.path(P,dk); s.raw('</g>'); s.path(P,col)
        r=random.Random(seed); g=''; mid=(tx or (x0+x1)/2)-(x0+x1)/2; half=text_w(t,58,800)/2+52
        for k in range(int((b-a)/50)):                   # grain in the paint, never under the words
            x=a+40+k*50+r.uniform(-8,8); w=r.uniform(18,36); y=r.choice((u+15,v-10,v-18,u+22))
            if (x+w<mid-half or x>mid+half) and x+w<b-h: g+=f'M{f1(x)} {f1(y)}h{f1(w)}'
        s.path(g,stroke=darken(col,.13),sw=4); s.path(f'M{a+(12 if first else 26)} {u+7}H{b-h-14}',stroke=lt,sw=5)
        for x in (a+(16 if first else h+16),b-h-8): s.circle(x,2,6.5,dk); s.circle(x-1.5,.5,4.5,'#fff0da')
    tx=tx or (x0+x1)/2; w=text_w(t,58,800); X=tx-(w+64)/2; s.circle(X+24,ym+3,31,darken(col,.3)); s.circle(X+24,ym,31,'#ffffff'); s.label(X+24,ym,str(n),size=50,color=INK,weight=900); s.label(X+70,ym,t,size=58,color=INK,weight=800,anchor='start')
board(30,884,CORAL,1,'Find',True,tx=196,seed=4); board(872,1216,YEL,2,'Fix',tilt=.5,seed=2); board(1204,1572,MINT,3,'Check',tilt=-.4,seed=3)
def card(x,rot):
    """a small paper card pinned to the first board"""
    s.raw(f'<g transform="translate({x} 929) rotate({rot})">'); s.rect(-62+4,-36+7,124,70,NIGHT,r=8,opacity=.28); s.rect(-62,-36,124,70,'#fffaf0',r=8)
def pin(): s.circle(1.5,-35,6.5,darken(VIO,.35)); s.circle(0,-37,6.5,VIO); s.circle(-2,-39,2.2,'#ffffff'); s.raw('</g>')
card(402,-2)
for k,(h,q) in enumerate(((40,'#5b8ff0'),(45,MINT),(38,'#a184f0'),(43,YEL),(41,'#ff9440'),(36,'#7cc0f5'))): X=-50+k*17; Y=26-h-(8 if k==3 else 0); s.rect(X,Y,15,h,q,r=2); s.rect(X+11,Y,4,h,darken(q,.25),r=1)
s.rect(-52,26,104,4,'#c9b08a',r=2); pin()
card(580,1.5); s.rect(-46,-24,92,16,YEL,r=5); s.rect(-39,-18.5,48,5,'#8a5a10',r=2.5)
for k,w_ in enumerate((66,46,74)): s.rect(-39,1+k*10,w_,5.5,'#9fb4d2',r=2.7)
pin()
card(758,-1.5); s.rect(-48,-9,96,18,'#ffb3ac',r=9); s.rect(-50,-5.5,100,11,'#ff2f2a',r=5.5)
for y_,w_ in ((-23,58),(17,68)): s.rect(-39,y_,w_,5.5,'#9fb4d2',r=2.7)
pin()
for x_ in (491,669): s.path(f'M{x_-8} 911L{x_+9} 927L{x_-8} 943',stroke=INK,sw=11)

# ================================================================== awning and sign
for k in range(21): x=-10+k*80; s.path(f'M{x} 90V108a40 32 0 0 0 80 0V90Z',NIGHT,opacity=.26)
for k in range(21):
    x=-10+k*80; q=CORAL if k%2 else '#fff1dc'; s.path(f'M{x} -4H{x+80}V92a40 30 0 0 1 -80 0Z',q); s.path(f'M{x} 78V92a40 30 0 0 0 80 0V78a40 30 0 0 1 -80 0Z',darken(q,.16))
s.rect(-2,-4,1604,18,NIGHT,opacity=.14)
s.rect(514,16,572,92,NIGHT,r=20,opacity=.28); s.rect(508,8,572,92,'#a5522a',r=20); s.rect(516,14,556,78,NAVY,r=14); s.label(794,53,'One big program',size=58,color='#ffe28a',weight=800)

# ================================================================== labels
s.tag(394,424,'Roaming agent',fill=VIO2,color='#ffffff',size=38)
s.poly([(1250,846),(1560,846),(1580,854),(1262,854)],NIGHT,opacity=.28); s.poly([(1262,792),(1540,792),(1548,846),(1254,846)],'#d9c7a6'); s.poly([(1258,797),(1544,797),(1556,848),(1246,848)],'#fffaf0'); s.poly([(1258,797),(1544,797),(1545,802),(1257,802)],'#ffffff'); s.poly([(1247,843),(1555,843),(1556,848),(1246,848)],'#e6d5b4'); s.label(1401,822,'40 possible fixes',size=35,color=INK)
s.save('/home/user/sky-book/art/illinois-zhang-2.svg')
