import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# Two giant windows meet in the corner of a hall. Every pane is one photo, and both windows hold the same mix of photos.
# The left one (71 people with depression) is only a touch bluer, grayer and darker. Chip holds one day of photos: whose is it?
s=Scene('vermont-danforth-2','evergreen',title='Two windows made of photos',desc='Chip, in a purple beret, stands in a corner between two tall arched windows that look almost alike. Each one is built from more than a hundred small photos: pets, faces, food, streets, beaches. A sign under the left one says 71 people with depression. A sign under the right one says 95 people without depression. Chip holds a strip of three photos, a breakfast, a duck and a tent, with the tag One day of photos, and wonders: which window?')
c=s.c; INK=c.ink; cos,sin,pi,rad=math.cos,math.sin,math.pi,math.radians
LEAD='#0b2b33'

# ================================================================== helpers
def lg(stops,x1,y1,x2,y2):
    """linear gradient in canvas units; stops = [(offset, colour[, opacity])]"""
    i=s._id('s'); st=''.join(f'<stop offset="{q[0]}" stop-color="{q[1]}"'+(f' stop-opacity="{q[2]}"' if len(q)>2 else '')+'/>' for q in stops)
    s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>'); return f'url(#{i})'
def rg(col,o0,mid=.5,om=.45):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*om:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def solve(A,b):
    n=len(b); M=[r[:]+[v] for r,v in zip(A,b)]
    for i in range(n):
        p=max(range(i,n),key=lambda r:abs(M[r][i])); M[i],M[p]=M[p],M[i]
        for r in range(n):
            if r!=i: f=M[r][i]/M[i][i]; M[r]=[a-f*q for a,q in zip(M[r],M[i])]
    return [M[i][n]/M[i][i] for i in range(n)]
def homography(src,dst):
    A,b=[],[]
    for (u,v),(x,y) in zip(src,dst): A+= [[u,v,1,0,0,0,-u*x,-v*x],[0,0,0,u,v,1,-u*y,-v*y]]; b+=[x,y]
    h=solve(A,b)
    return lambda u,v:((h[0]*u+h[1]*v+h[2])/(h[6]*u+h[7]*v+1),(h[3]*u+h[4]*v+h[5])/(h[6]*u+h[7]*v+1))
# ================================================================== the photos: little scenes in a box of 100 by 100
PH=[]
def sub(name,x,y,size,rot=0,flip=False):
    """a kit prop as part of a photo"""
    k=size/32; b=PROPS[name]; i=s._id('q'); b=b.replace('id="',f'id="{i}').replace('url(#',f'url(#{i}').replace('href="#',f'href="#{i}')
    return f'<g transform="translate({x} {y})'+(f' rotate({rot})' if rot else '')+f' scale({"-" if flip else ""}{k:.3f} {k:.3f}) translate(-16 -16)">{b}</g>'
R_=lambda x,y,w,h,q,r=0: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{q}"'+(f' rx="{r}"' if r else '')+'/>'
C_=lambda x,y,r,q: f'<circle cx="{x}" cy="{y}" r="{r}" fill="{q}"/>'
P_=lambda d,q,st=None,sw=0: f'<path d="{d}" fill="{q}"'+(f' stroke="{st}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"' if st else '')+'/>'
B_=lambda q: R_(-3,-3,106,106,q)
def photo(name,*g): s.defs.append(f'<g id="vd2{name}">{"".join(g)}</g>'); PH.append(name)
def face(x,y,r,skin,hair,kind,top,smile=True):
    sd=mix(skin,'#7a2a3a',.24); g=''
    k=r/22; yb=round((103-y)/k,1)                          # the shirt ends with the photo
    g+=f'<g transform="translate({x} {y}) scale({k:.2f})">'
    if kind=='long': g+=P_('M-27 -4C-31 26 -30 44 -22 50H22C30 44 31 26 27 -4Z',hair)
    if kind=='afro': g+=C_(0,-8,33,hair)
    if kind=='bun': g+=C_(0,-31,12,hair)
    g+=P_(f'M-44 {yb}C-44 40 -24 34 0 34S44 40 44 {yb}Z',top)+R_(-8,16,16,22,sd)+C_(0,0,22,skin)+P_('M8 -20.5A22 22 0 0 1 8 20.5C16 8 16 -8 8 -20.5Z',sd)
    if kind in('long','bun','short'): g+=P_('M-24 0C-27 -32 27 -32 24 0C18 -10 8 -14 -4 -13S-20 -8 -24 0Z',hair)
    if kind=='afro': g+=P_('M-23 -3C-20 -26 20 -26 23 -3C14 -13 -14 -13 -23 -3Z',hair)
    if kind=='beard': g+=P_('M-24 -1C-27 -32 27 -32 24 -1C18 -11 8 -14 -4 -13S-20 -9 -24 -1Z',hair)+P_('M-22 2C-22 28 -8 32 0 32S22 28 22 2C16 10 8 11 0 9S-16 10 -22 2Z',hair)
    if kind=='grey': g+=P_('M-24 0C-32 -10 -24 -30 -10 -27C0 -34 20 -30 24 -20C31 -12 28 -2 24 0C18 -10 8 -14 -4 -13S-20 -8 -24 0Z',hair)
    g+=C_(-8,1,3.2,NIGHT)+C_(8,1,3.2,NIGHT)+(P_('M-8 9h16q-1 9 -8 9t-8 -9Z','#ffffff') if smile else P_('M-6 11q6 4 12 0','none','#5a1f35',3))+'</g>'
    return g
photo('dog',B_('#ffc94d'),C_(50,56,46,'#ffdf8a'),sub('dog-face',50,55,78))
photo('cat',B_('#ff7fa6'),P_('M-3 70H103V103H-3Z','#d94f86'),sub('cat-face',50,52,76))
photo('beach',B_('#a6ecf7'),R_(-3,40,106,30,'#1fa3d8'),R_(-3,46,106,4,'#8fe0f2'),P_('M-3 66Q40 58 103 68V103H-3Z','#ffe0a0'),P_('M52 88L62 34','none','#8a4f2c',4),P_('M24 48C30 18 72 10 92 40Z','#ff4f5e'),P_('M44 44C46 26 58 20 66 22L74 41Z','#ffffff'),C_(20,16,9,'#ffd23f'),R_(22,82,34,8,'#ff8a3d',3))
photo('cake',B_('#7a4ff0'),C_(50,50,44,'#9a75ff'),sub('birthday-cake',50,52,74))
photo('street',B_('#ffe2a6'),C_(50,40,15,'#fff6d0'),P_('M-3 -3H30L38 30V60L-3 84Z','#e2643f'),P_('M103 -3H70L62 30V60L103 84Z','#2f7fa8'),P_('M4 14h9v14h-9ZM19 18h8v11h-8ZM4 40h9v14h-9ZM19 39h8v11h-8Z','#ffe28a'),P_('M96 14h-9v14h9ZM81 18h-8v11h8ZM96 40h-9v14h9ZM81 39h-8v11h8Z','#bff0ff'),P_('M-3 103L42 58H58L103 103Z','#5a5f80'),P_('M50 62V68M50 75V84M50 91V103','none','#ffffff',4))
photo('sunset',B_('#ff9a4f'),R_(-3,-3,106,26,'#f2576a'),R_(-3,42,106,22,'#ffc861'),C_(52,60,21,'#fff2ae'),R_(-3,62,106,41,'#5b3a96'),R_(34,68,36,4,'#ffc861',2),R_(40,77,26,4,'#ff9a4f',2),R_(44,86,18,4,'#ff9a4f',2))
photo('peak',B_('#74c6f7'),P_('M-10 74L34 18L70 74Z','#4c69b3'),P_('M34 18L18 38L28 36L34 44L42 35L49 41Z','#ffffff'),P_('M34 74L74 30L112 74Z','#36508f'),P_('M74 30L60 45L70 44L76 51L88 46Z','#e8f3ff'),R_(-3,72,106,31,'#2f9f8c'),R_(-3,80,106,23,'#3f9be0'),R_(18,86,30,4,'#bfe6ff',2))
photo('coffee',B_('#c4824a'),P_('M-3 30H103M-3 66H103','none','#a5642f',4),C_(48,52,39,'#fff6ea'),C_(48,52,29,'#ead8c6'),C_(48,52,25,'#6b3a22'),P_('M48 67C24 50 38 36 48 45C58 36 72 50 48 67Z','#f3d9b0'),R_(83,44,16,14,'#fff6ea',6))
photo('pizza',B_('#1aa08c'),C_(50,52,44,'#ffffff'),sub('pizza',52,52,66))
photo('sunflower',B_('#3d86f0'),P_('M-3 78H103V103H-3Z','#4fb35a'),sub('sunflower',50,50,86))
photo('tulip',B_('#a7e26a'),sub('tulip',50,52,84))
photo('bike',B_('#ffe6a0'),R_(-3,76,106,27,'#e08a5a'),sub('bicycle',50,56,84))
photo('house',B_('#8fdcff'),R_(-3,76,106,27,'#5fc06a'),sub('house-with-garden',50,50,82))
photo('city',B_('#1f2a6b'),C_(76,22,11,'#fff0b8'),P_('M-3 46H20V103H-3Z','#3b479f'),P_('M20 28H50V103H20Z','#4d5bbd'),P_('M50 56H74V103H50Z','#364296'),P_('M74 40H103V103H74Z','#4553b0'),P_('M26 36h6v7h-6ZM38 36h6v7h-6ZM26 52h6v7h-6ZM38 68h6v7h-6ZM26 84h6v7h-6ZM56 64h5v6h-5ZM65 64h5v6h-5ZM56 80h5v6h-5ZM80 50h6v7h-6ZM91 66h6v7h-6ZM80 82h6v7h-6ZM4 56h6v7h-6ZM10 74h6v7h-6Z','#ffd95e'))
photo('bridge',sub('bridge-at-night',50,50,124))
photo('moon',B_('#22307c'),C_(20,24,2.6,'#ffffff'),C_(84,34,2.2,'#ffffff'),C_(74,82,2.6,'#ffffff'),C_(16,76,2.2,'#ffffff'),C_(50,14,2,'#ffffff'),sub('full-moon',50,50,58))
photo('tree',B_('#c9f2d0'),R_(-3,72,106,31,'#5fbf62'),C_(82,20,10,'#ffe27a'),sub('deciduous-tree',46,46,84))
photo('leaf',B_('#ffd49a'),sub('maple-leaf',50,52,80,-14))
photo('boat',B_('#7fd8f5'),R_(-3,70,106,33,'#1f8fd0'),C_(20,20,10,'#fff0a8'),sub('sailboat',52,48,84))
photo('fish',B_('#0d74b8'),C_(84,20,5,'#7fd0f5'),C_(76,34,3,'#7fd0f5'),C_(88,42,3.6,'#7fd0f5'),P_('M-3 88Q26 78 50 88T103 86V103H-3Z','#ffd99a'),sub('tropical-fish',46,50,70))
photo('burger',B_('#ff6a55'),C_(50,52,43,'#ffe0b8'),sub('hamburger',50,52,70))
photo('cone',B_('#7fe6d2'),sub('soft-ice-cream',50,52,88))
photo('guitar',B_('#f7b733'),R_(-3,82,106,21,'#c97a2a'),sub('guitar',50,50,84))
photo('book',B_('#c49cff'),sub('open-book',50,52,82))
photo('her',B_('#19a3a0'),face(50,44,24,'#8d5a3b','#2a1a2e','afro','#ffd23f'))
photo('him',B_('#ffb84d'),face(50,46,25,'#f1c19b','#a8542a','beard','#2f7fd0'))
photo('gran',B_('#e88ab8'),face(50,48,25,'#e0a47c','#e9e6f2','grey','#7a4ff0'))
photo('friends',B_('#8fd46a'),face(30,46,19,'#5c3a26','#1f1420','short','#ff7043',True),face(68,50,19,'#f1c19b','#5a2f22','long','#3f8cf0'))
photo('teen',B_('#6f86d6'),face(50,48,25,'#c68642','#2a1a2e','long','#ff5f8a',False))
photo('balloon',B_('#8bdcff'),P_('M-3 84Q30 70 60 82T103 78V103H-3Z','#5fbf7a'),P_('M50 10C76 10 82 34 72 48L58 66H42L28 48C18 34 24 10 50 10Z','#ff5a5f'),P_('M50 10C62 10 64 34 58 66H42C36 34 38 10 50 10Z','#ffd23f'),R_(43,72,14,11,'#8a4f2c',2),P_('M42 66L44 73M58 66L56 73','none','#5a2f1a',2))
photo('cactus',B_('#ffb09a'),R_(-3,80,106,23,'#e8825a'),sub('cactus',50,48,84))
photo('shoe',B_('#ffe04d'),sub('running-shoe',50,52,82))
photo('ball',B_('#48b05c'),P_('M-3 30H103M50 30V103','none','#a9e6a2',4),sub('soccer-ball',50,58,56))
photo('chick',B_('#a9e2ff'),R_(-3,80,106,23,'#7fd06a'),sub('baby-chick',50,50,74))
photo('road',B_('#c3ecf5'),C_(74,24,11,'#ffe27a'),P_('M-3 56Q26 36 54 52T103 46V103H-3Z','#6cc48a'),P_('M-3 70Q40 52 103 66V103H-3Z','#3f9f6e'),P_('M22 103L48 58H54L84 103Z','#5f6480'),P_('M51 64V70M52 77V84M53 91V101','none','#fff',3.4))
photo('snowman',B_('#b9d6f7'),P_('M-3 80Q50 66 103 80V103H-3Z','#ffffff'),sub('snowman',50,48,82))
photo('party',B_('#ff8fc0'),sub('balloon',36,44,60,-8),sub('balloon',66,52,56,10,True))
photo('soup',B_('#a83a45'),sub('steaming-bowl',50,50,78))
photo('tram',B_('#cbe8dc'),R_(-3,82,106,21,'#7f8aa5'),sub('tram',50,48,80))
photo('umbrella',B_('#8fa3c9'),R_(-3,80,106,23,'#6d80a8'),sub('umbrella',50,50,82))
photo('plant',B_('#f7e3c4'),R_(-3,78,106,25,'#d8a26a'),sub('potted-plant',50,48,80))
photo('fly',B_('#d9f08a'),sub('butterfly',50,50,80))
photo('mist',B_('#c4d2dd'),P_('M-3 44L26 24L56 46L78 32L103 48V103H-3Z','#a3b7c8'),P_('M-3 62L20 50L48 66L76 50L103 64V103H-3Z','#7f97ad'),P_('M-3 80Q30 66 58 80T103 78V103H-3Z','#5d7790'))
photo('fire',B_('#2c1d66'),*(P_('M'+'M'.join(f'{x+4*cos(rad(a))*z:.0f} {y+4*sin(rad(a))*z:.0f}L{x+13*cos(rad(a))*z:.0f} {y+13*sin(rad(a))*z:.0f}' for a in range(0,360,36)),'none',q,4) for x,y,z,q in ((34,36,1.9,'#ff6fa3'),(72,58,1.6,'#ffd23f'),(40,80,1.1,'#5fe3d0'))))
photo('berry',B_('#fff0dc'),sub('strawberry',50,52,74))
photo('avocado',B_('#ff9f7a'),sub('avocado',50,52,78))
photo('rose',B_('#23546e'),sub('rose',50,52,84))
photo('parrot',B_('#66c98f'),sub('parrot',50,52,84))
photo('car',B_('#b7e3f2'),R_(-3,66,106,37,'#8d93ad'),sub('automobile',50,52,86))
photo('wheel',B_('#5b3fb8'),R_(-3,86,106,17,'#3a2489'),sub('ferris-wheel',50,48,86))
photo('desk',B_('#e9d4ff'),sub('headphone',50,50,72))
print(len(PH),'photos')
# ================================================================== the two walls: u runs along the wall, v up; unit = one small pane
WU,SP,AR=14,10,7                                          # window: 14 panes wide, 10 up to the spring of the arch, radius 7
XO,XI=36,602; YO0,YO1,YI0,YI1=806,300,698,360            # outer and inner edge on the canvas
PL=homography([(0,0),(0,SP),(WU,SP),(WU,0)],[(XO,YO0),(XO,YO1),(XI,YI1),(XI,YI0)])
PR=homography([(0,0),(0,SP),(WU,SP),(WU,0)],[(1600-XI,YI0),(1600-XI,YI1),(1600-XO,YO1),(1600-XO,YO0)])
def pth(P,pts,close=True): q=[P(*a) for a in pts]; return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in q)+('Z' if close else '')
def arch(P,g=0,n=64):
    """outline of the window, grown by g panes"""
    return pth(P,[(-g,-g),(-g,SP)]+[(AR+(AR+g)*-cos(pi*i/n),SP+(AR+g)*sin(pi*i/n)) for i in range(1,n)]+[(WU+g,SP),(WU+g,-g)])
s.rect(-2,-2,1604,1004,'#0b3d3f')
UC=next(u/20 for u in range(WU*20,WU*60) if PL(u/20,0)[0]>=800)              # where the walls meet
# ================================================================== a window: blocks of 3x3, 2x2 and single panes between the thick bars
BARS_U,BARS_V=(5,9),(4,10)
def inside(u,v): return 0<=u<=WU and (0<=v<=SP or (v>SP and math.hypot(u-AR,v-SP)<=AR))
def layout(seed,big):
    """list of (u, v, size, photo); nothing crosses a thick bar"""
    r=random.Random(seed); used=set(); out=[]
    def fits(u,v,n):
        if u+n>WU or v+n>SP+AR or any((u+a,v+b) in used for a in range(n) for b in range(n)): return False
        if any(u<q<u+n for q in BARS_U) or any(v<q<v+n for q in BARS_V): return False
        return all(inside(u+a,v+b) for a in (0,n) for b in (0,n))
    def put(u,v,n,q): [used.add((u+a,v+b)) for a in range(n) for b in range(n)]; out.append((u,v,n,q))
    for u,v,n,q in big: assert fits(u,v,n),(u,v,n,q); put(u,v,n,q)
    pool=[p for p in PH if p not in [b[3] for b in big]]; r.shuffle(pool); names=(pool+r.sample(PH,len(PH))*4)
    k=0; tries=0
    while k<16 and tries<1200:
        tries+=1; u,v=r.randrange(WU),r.randrange(SP+AR)
        if fits(u,v,2): put(u,v,2,names[k]); k+=1
    near=lambda u,v,q: any(o[3]==q and abs(o[0]-u)<4 and abs(o[1]-v)<4 for o in out)
    for v in range(SP+AR):
        for u in range(WU):
            if (u,v) in used: continue
            if not any(inside(u+a,v+b) for a in (.12,.5,.88) for b in (.12,.5,.88)): continue
            i=next((i for i in range(k,len(names)) if not near(u,v,names[i])),k); q=names.pop(i); put(u,v,1,q)
    return out
def window(P,tiles,seed,tints,veil,vo):
    r=random.Random(seed); s.path(arch(P,0),LEAD); cp=s.clip(f'<path d="{arch(P,0)}"/>'); s.raw(f'<g clip-path="{cp}">'); over={}; edges=''; shine=''
    for u,v,n,q in sorted(tiles,key=lambda o:o[2]):                                  # small panes first: the large ones are clipped to their place
        a,b,e,d=P(u,v+n),P(u+n,v+n),P(u+n,v),P(u,v)                                   # top left, top right, bottom right, bottom left
        cx,cy=sum(p[0] for p in (a,b,e,d))/4,sum(p[1] for p in (a,b,e,d))/4; X=((b[0]-a[0]+e[0]-d[0])/200,(b[1]-a[1]+e[1]-d[1])/200); V=((d[0]-a[0]+e[0]-b[0])/200,(d[1]-a[1]+e[1]-b[1])/200)
        big=n>1; Q=f'M{f1(a[0])} {f1(a[1])}L{f1(b[0])} {f1(b[1])} {f1(e[0])} {f1(e[1])} {f1(d[0])} {f1(d[1])}Z'
        if big: X,V=(X[0]*1.04,X[1]*1.04),(V[0]*1.04,V[1]*1.04); s.raw(f'<g clip-path="{s.clip(f"<path d={chr(34)}{Q}{chr(34)}/>")}">')
        s.raw(f'<use href="#vd2{q}" transform="matrix({X[0]:.3f} {X[1]:.3f} {V[0]:.3f} {V[1]:.3f} {f1(cx-50*X[0]-50*V[0])} {f1(cy-50*X[1]-50*V[1])})"/>'+('</g>' if big else '')); edges+=Q
        t=r.random(); acc=0
        for col,o,w in tints:
            acc+=w
            if t<acc: over.setdefault((col,round(o*(.5 if big else 1),3)),[]).append(Q); break
        if r.random()<.42: m=.34+.3*r.random(); shine+=f'M{f1(a[0])} {f1(a[1])}L{f1(a[0]+(b[0]-a[0])*m)} {f1(a[1]+(b[1]-a[1])*m)} {f1(a[0]+(d[0]-a[0])*m)} {f1(a[1]+(d[1]-a[1])*m)}Z'
    for (col,o),Q in over.items(): s.path(''.join(Q),col,opacity=o)
    s.path(shine,'#ffffff',opacity=.22)
    for col,o in veil: s.path(arch(P,0),col,opacity=o)
    s.path(edges,stroke=LEAD,sw=4.6)
    def bar(p,q,w): s.line(*p,*q,LEAD,w); s.line(p[0]-w*.18,p[1]-w*.18,q[0]-w*.18,q[1]-w*.18,'#3f7f86',round(w*.2,1))
    for u in BARS_U: bar(P(u,0),P(u,SP+math.sqrt(AR*AR-(u-AR)**2)),12)
    for v in BARS_V: bar(P(0,v),P(WU,v),12)
    s.raw('</g>')
BIG1=[(1,6,3,'gran'),(5,11,3,'balloon'),(6,6,3,'dog'),(10,0,3,'sunset'),(1,0,3,'desk')]
BIG2=[(5,5,3,'beach'),(6,11,3,'cat'),(10,6,3,'her'),(1,0,3,'cake'),(10,1,3,'ball')]
COOL=[('#3f86e0',.26,.22),('#12284f',.22,.17),('#8a9aad',.30,.13),('#ffb54a',.18,.12),('#ffffff',.16,.10)]
WARM=[('#3f86e0',.22,.13),('#12284f',.20,.10),('#8a9aad',.24,.06),('#ffb54a',.20,.20),('#ffffff',.18,.16)]

# ================================================================== the hall: striped walls, a rail, light around the windows
def walls():
    for P,L,(q0,q1) in ((PL,True,('#1f7a66','#0f4d4d')),(PR,False,('#0c4348','#186555'))):
        s.path(pth(P,[(-3,-9),(UC,-9),(UC,24),(-3,24)] if L else [(WU-UC,-9),(WU+3,-9),(WU+3,24),(WU-UC,24)]),lg([(0,q0),(1,q1)],0 if L else 800,0,800 if L else 1600,0))
        for k in range(-2,20,2):
            u=k if L else WU-k-1; s.path(pth(P,[(u,-1.6),(u+1,-1.6),(u+1,24),(u,24)]),'#ffffff' if L else '#ffffff',opacity=.045)
        a,b=(-3,UC) if L else (WU-UC,WU+3)
        s.path(pth(P,[(a,-9),(b,-9),(b,-1.5),(a,-1.5)]),'#0a3338' if not L else '#0f4144')
        s.path(pth(P,[(a,-1.75),(b,-1.75),(b,-1.2),(a,-1.2)]),'#d99a35' if L else '#b87a22'); s.path(pth(P,[(a,-1.35),(b,-1.35),(b,-1.2),(a,-1.2)]),'#ffd06a' if L else '#e0a040')
        for k in range(-3,20,4):
            u=k if L else WU-k-4; s.path(pth(P,[(u+.4,-6),(u+3.6,-6),(u+3.6,-2.4),(u+.4,-2.4)]),'#ffffff',opacity=.05)
    s.path(pth(PL,[(UC,-9),(UC,24)],False),stroke='#072a30',sw=6)
walls()
for P in (PL,PR):
    for g,o in ((2.3,.07),(1.7,.09),(1.15,.13)): s.path(arch(P,g),'#fff0b8',opacity=o)
    s.path(arch(P,.62),'#6b3d10'); s.path(arch(P,.50),'#ffc552'); s.path(arch(P,.34),'#e8a02e'); s.path(arch(P,.13),'#8a5214')
window(PL,layout(3,BIG1),1,COOL,(('#5f86ad',.09),('#0d2740',.06)),0)
window(PR,layout(8,BIG2),2,WARM,(('#ffe2a0',.05),),0)
# light that falls through each window: a touch cooler on the left, a touch warmer on the right
s.poly([(602,360),(602,698),(36,806),(150,1010),(760,1010)],lg([(0,'#cfe6f5',.26),(1,'#cfe6f5',.02)],500,420,520,1000)); s.poly([(998,360),(998,698),(1564,806),(1450,1010),(840,1010)],lg([(0,'#ffeebc',.30),(1,'#ffeebc',.03)],1100,420,1080,1000))
# ================================================================== the thought
s.speech(792,112,'Which window?',tail=(168,186),size=52,maxw=470,think=True)
# ================================================================== Chip, puzzled, looks at the left window
CX,CY,S_,LEAN=800,566,340,-3; K=S_/200; BODY='#ffd23f'; ARM='#f0b32a'
W=lambda u,v:(CX+K*(u*cos(rad(LEAN))-v*sin(rad(LEAN))),CY+K*(u*sin(rad(LEAN))+v*cos(rad(LEAN))))
s.chip(CX,CY,S_,pose='stand',mood='think',arms=False,shadow=False,look=(-7,-3),color=BODY,shoes='#a36bff',rotate=LEAN)
n_=next(k for k in range(len(s.out)-1,0,-1) if 'M-12 26q12 -7 24 -2' in s.out[k]); s.out[n_]=s.out[n_].replace('M-12 26q12 -7 24 -2','M-17 27q7 -9 14 -2t14 -3q3 -2 5 -5')      # not sad, just not sure
with s.at(CX,CY,K,LEAN):                                 # a glassmaker's beret
    s.path('M-70 -92Q0 -78 72 -92V-108H-70Z','#4a2496'); s.path('M-104 -112C-120 -168 10 -196 84 -146C108 -128 96 -98 66 -98C20 -96 -44 -94 -84 -98C-96 -100 -102 -104 -104 -112Z','#8d55f2'); s.path('M22 -168C78 -160 112 -126 66 -98C48 -97 30 -96 12 -96C52 -112 54 -146 22 -168Z','#6a35cc'); s.path('M-84 -124C-78 -142 -58 -154 -32 -158',stroke='#c5a5ff',sw=8); s.path('M-6 -170Q0 -186 12 -186',stroke='#4a2496',sw=10)
# ================================================================== the table: coloured light lies on it, a touch cooler on the left
TB=846
s.rect(-2,TB,1604,160,s.grad('#cf7a3c','#a9572a'))
for x in range(-1200,2900,230): s.line(800+(x-800)*.62,TB+4,x,958,'#94491f',4)
def pool(q,cols,seed,o):
    """the window, thrown on the table: a skewed mosaic of its colours"""
    H=homography([(0,0),(9,0),(9,3),(0,3)],q); r=random.Random(seed); by={}
    for i in range(9):
        for j in range(3): g=.035; by.setdefault(r.choice(cols),[]).append(pth(H,[(i+g,j+g),(i+1-g,j+g),(i+1-g,j+1-g),(i+g,j+1-g)]))
    for col,d in by.items(): s.path(''.join(d),col,opacity=o)
pool([(110,TB+16),(640,TB+16),(560,952),(-20,952)],['#8fb8ea','#8fd3cf','#f4b56a','#a894ea','#7fa8dc','#ef8f8f','#b9c6e8'],4,.80)
pool([(960,TB+16),(1490,TB+16),(1620,952),(1040,952)],['#ffc65a','#ffe09a','#86cfe0','#ff9f5f','#9fd69a','#ff8a98','#c39bf0'],5,.80)
s.rect(-2,TB,1604,9,'#f3b373')
s.rect(-2,956,1604,50,'#7a3a1c'); s.rect(-2,956,1604,9,'#e2954f')
# ================================================================== one day of photos: a strip of three panes. None of them hangs in either window.
photo('egg',B_('#ff9d6b'),P_('M-3 22H103M-3 50H103M-3 78H103M22 -3V103M50 -3V103M78 -3V103','none','#ffb98f',9),C_(47,52,38,'#ffffff'),C_(47,52,30,'#f0f4fa'),R_(24,30,30,26,'#c9793a',7),R_(27,33,24,20,'#f3c37c',5),P_('M44 50C58 40 76 48 74 62C72 78 52 78 42 70C34 64 36 54 44 50Z','#ffffff'),C_(58,61,8.5,'#ffc21f'),C_(55.5,58.5,2.6,'#fff0b0'),C_(90,14,15,'#2f7fd0'),C_(90,14,11,'#6b3a22'),P_('M8 26V44M12 26V44M10 44V78','none','#6f7ea8',3.4))
photo('duck',B_('#8fdcf0'),C_(82,16,9,'#fff0a8'),P_('M-3 34Q20 20 46 32T103 28V60H-3Z','#5fbf7a'),R_(-3,46,106,57,'#2f9fcf'),R_(8,58,24,4,'#8fd8f2',2),R_(66,54,28,4,'#8fd8f2',2),R_(60,90,32,4,'#8fd8f2',2),P_('M22 74C20 60 34 58 44 62C52 64 60 60 66 50C76 60 76 82 56 84H36C28 84 23 80 22 74Z','#ffffff'),P_('M38 70C46 64 58 66 62 72C56 80 44 80 38 70Z','#d5e2f2'),P_('M22 74C10 66 18 58 24 62Z','#ffffff'),C_(64,44,12,'#1f8f6a'),R_(56,54,15,5,'#ffffff',2),P_('M74 42Q86 40 88 46Q82 51 74 49Z','#ffb02e'),C_(67,41,2.4,NIGHT),P_('M20 88Q44 80 72 88',"none",'#8fd8f2',3.4),P_('M8 60V26M14 62V34','none','#2f7f4f',3),R_(5.5,20,5,14,'#8a4f2c',2.5),R_(11.5,28,5,13,'#8a4f2c',2.5))
photo('tent',B_('#2b2f86'),R_(-3,40,106,30,'#3f3f9f'),C_(22,18,2.2,'#fff'),C_(44,10,1.8,'#fff'),C_(62,24,2.4,'#fff'),C_(10,36,1.8,'#fff'),P_('M90 10A14 14 0 1 0 98 32A12 12 0 0 1 90 10Z','#ffe9a8'),P_('M-3 72L10 40L20 62L28 46L40 74ZM66 74L78 42L88 60L96 46L106 74Z','#17335f'),R_(-3,70,106,33,'#1f6f5c'),P_('M12 88L46 40L84 88Z','#ff8a3d'),P_('M46 40L84 88H60Z','#d9602a'),P_('M46 50L36 88H58Z','#ffe08a'),P_('M46 50L50 88H58Z','#ffc64a'))
def strip(x,y,rot):
    pw=164; n=3; W_=pw*3+16*4; H_=pw+32
    with s.at(x,y,1,rot):
        s.rect(-W_/2+8,-H_/2+14,W_,H_,NIGHT,r=16,opacity=.35); s.rect(-W_/2,-H_/2,W_,H_,'#e8a02e',r=16); s.rect(-W_/2+5,-H_/2+1,W_-10,6,'#ffe09a',r=3); s.rect(-W_/2+7,-H_/2+7,W_-14,H_-14,LEAD,r=11)
        for i,q in enumerate(('egg','duck','tent')):
            X=-W_/2+16+i*(pw+16); cp=s.clip(f'<rect x="{f1(X)}" y="{-pw/2}" width="{pw}" height="{pw}" rx="4"/>'); s.raw(f'<g clip-path="{cp}"><use href="#vd2{q}" transform="translate({f1(X)} {-pw/2}) scale({pw/100})"/>'); s.poly([(X+20,-pw/2),(X+58,-pw/2),(X-20,pw/2),(X-58,pw/2)],'#ffffff',opacity=.20); s.poly([(X+72,-pw/2),(X+86,-pw/2),(X+8,pw/2),(X-6,pw/2)],'#ffffff',opacity=.20); s.raw('</g>')
strip(800,776,-2)
# ================================================================== arms: one hand steadies the strip, the other is on the chin
a=W(-93,18); s.path(f'M{f1(a[0])} {f1(a[1])}C{f1(a[0]-60)} {f1(a[1]-6)} 540 610 566 676',stroke=ARM,sw=17*K)
def grip(x,y,k,rot):
    """a glove that folds over the edge of the frame"""
    with s.at(x,y,k,rot):
        s.circle(0,-6,21,'#ffffff')
        for dx in (-16.5,-5.5,5.5,16.5): s.rect(dx-6,-8,12,31-abs(dx)*.25,'#ffffff',r=6)
        for dx in (-11,0,11): s.line(dx,2,dx,16,'#cfc6ea',2.4)
        s.path('M20 -12a21 21 0 0 0 -8 -10',stroke='#d9d3ee',sw=4)
grip(570,692,1.45,-2)
a=W(93,18); s.path(f'M{f1(a[0])} {f1(a[1])}C{f1(a[0]+66)} {f1(a[1]-4)} 1096 610 1062 648S960 676 904 654',stroke=ARM,sw=17*K)
with s.at(893,648,1.5,-8):                                # a fist under the chin
    for q,w in (('#cfc6ea',2.2),('#ffffff',0)):
        s.circle(4,1,20+w,q)
        for k,y in enumerate((-14,-4.5,5,14)): s.rect(-22-w+(2 if k in(0,3) else 0),y-5.6-w,24+2*w,11.2+2*w,q,r=5.6+w)
    for y in (-9.3,.2,9.6): s.line(-15,y,-3,y,'#cfc6ea',2.4)
    s.path('M8 -17Q-4 -22 -12 -12',stroke='#cfc6ea',sw=12.5); s.path('M8 -17Q-4 -22 -12 -12',stroke='#ffffff',sw=8.5)
# ================================================================== labels
def card(x,y,w,h,a,b,rot):
    with s.at(x,y,1,rot):
        s.poly([(-w/2+10,h/2-4),(w/2-4,h/2-4),(w/2+26,h/2+14),(-w/2+34,h/2+14)],'#5a2a14',opacity=.45); s.rect(-w/2,-h/2+6,w,h,'#7a4a12',r=14); s.rect(-w/2,-h/2,w,h,'#ffc552',r=14); s.rect(-w/2+8,-h/2+8,w-16,h-16,'#0b4240',r=9); s.path(f'M{-w/2+20} {-h/2+34}V{-h/2+20}H{-w/2+48}',stroke='#2f7f78',sw=4)
        s.label(0,-20,a,size=50,color='#ffdc6a',weight=800); s.label(0,29,b,size=35,color='#ffffff',weight=700)
card(208,884,344,124,'71 people','with depression',-1.2); card(1388,884,356,124,'95 people','without depression',1.2)
def tag(x,y,t,size):
    w=text_w(t,size,800)+92; h=64
    with s.at(x,y,1,0):
        d=f'M{-w/2+26} {-h/2}H{w/2}V{h/2}H{-w/2+26}L{-w/2} {h/2-22}V{-h/2+22}Z'; s.raw('<g transform="translate(5 8)" opacity=".35">'); s.path(d,NIGHT); s.raw('</g>'); s.path(d,'#fff3d6'); s.path(f'M{-w/2+26} {h/2-7}H{w/2}V{h/2}H{-w/2+26}Z','#e3cfa6'); s.circle(-w/2+26,0,8,'#a9572a'); s.label(18,-2,t,size=size,color='#3d1a0a',weight=800)
tag(838,936,'One day of photos',40); s.path('M628 872C612 900 628 930 653 936',stroke='#fff3d6',sw=4.5)
s.save('/home/user/sky-book/art/vermont-danforth-2.svg')
