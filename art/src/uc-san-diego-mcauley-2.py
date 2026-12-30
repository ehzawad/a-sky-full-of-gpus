import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A map of style, drawn as a town. Things that shoppers buy together stand close together and are tied with rope, even though they look
# nothing alike. Chip reads only a photo of the new sneaker and the crane sets it on the empty lot near its best matches.
# The high heel is a shoe too, but it lives across the river, tied to the handbag. No rope crosses the water.
s=Scene('uc-san-diego-mcauley-2','lime-pop',title='Style Town',
  desc='A sunny town where giant clothes stand like buildings. Chip sits in the cab of a tall yellow crane, with a photo of a sneaker, and lowers a pink sneaker as big as a house onto an empty lot. Ropes tie the sneaker to giant blue jeans, a wristwatch tower and a striped T-shirt. Across a river, a red high heel and a yellow handbag are tied to each other.')
c=s.c
def sm(pts,closed=True,k=1/6):
    """smooth curve through points"""
    n=len(pts); g=(lambda i:pts[i%n]) if closed else (lambda i:pts[max(0,min(n-1,i))]); d=f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if closed else n-1):
        a,b,e,f=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(e[0]-a[0])*k)} {f1(b[1]+(e[1]-a[1])*k)} {f1(e[0]-(f[0]-b[0])*k)} {f1(e[1]-(f[1]-b[1])*k)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if closed else '')
@contextlib.contextmanager
def inside(d):
    cp=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def extrude(d,dx,dy,col,n=8):
    """solid side of a flat shape: stacked copies"""
    i=s._id('x'); s.defs.append(f'<path id="{i}" d="{d}"/>'); s.raw(f'<g fill="{col}" stroke="{col}" stroke-width="1.5" stroke-linejoin="round">'+''.join(f'<use href="#{i}" x="{f1(dx*j/n)}" y="{f1(dy*j/n)}"/>' for j in range(n,0,-1))+'</g>')
WIN,WIN2='#ffe27a','#fff6c8'
def pane(x,y,w,h,frame,lit=WIN,sill=None):
    """a small town window"""
    s.rect(x-w/2-4,y-h/2-4,w+8,h+8,frame,r=4); s.rect(x-w/2,y-h/2,w,h,lit,r=2); s.poly([(x-w/2,y-h/2),(x+w*.1,y-h/2),(x-w/2,y+h*.2)],WIN2)
    s.line(x,y-h/2,x,y+h/2,frame,3); s.line(x-w/2,y,x+w/2,y,frame,3)
    if sill: s.rect(x-w/2-8,y+h/2+3,w+16,7,sill,r=3)
def door(x,y,w,h,col,frame,awn=None):
    """arched door standing on y"""
    s.path(f'M{x-w/2-5} {y}V{y-h+w/2}a{w/2+5} {w/2+5} 0 0 1 {w+10} 0V{y}Z',frame); s.path(f'M{x-w/2} {y}V{y-h+w/2}a{w/2} {w/2} 0 0 1 {w} 0V{y}Z',col); s.path(f'M{x} {y}V{y-h+1}a{w/2} {w/2} 0 0 1 {w/2} {w/2}V{y}Z',darken(col,.2)); s.circle(x+w*.24,y-h*.4,3.4,'#ffe9a8'); s.path(f'M{x-w*.3} {y-h*.56}a{w*.3} {w*.3} 0 0 1 {w*.6} 0Z',WIN)
    if awn:
        n=5; W=w+34
        for j in range(n): q=awn if j%2==0 else '#fff6df'; a=x-W/2+j*W/n; s.path(f'M{a:.1f} {y-h-2}V{y-h+13}a{W/n/2:.1f} {W/n/2:.1f} 0 0 0 {W/n:.1f} 0V{y-h-2}L{x+(a+W/n-x)*.84:.1f} {y-h-18}H{x+(a-x)*.84:.1f}Z',q)

# ---------------------------------------------------------------- the sneaker
def sneaker(x,y,k=1,rot=0,house=True):
    PK,PKD,PKL='#ff4f79','#d42a5e','#ff9ab2'; BL,BLD='#2b7fff','#1b56c8'
    with s.at(x,y,k,rot):
        # tongue and inside of the collar
        s.path('M-222 -262C-196 -286 -120 -286 -66 -262L-40 -210H-214Z','#8f1f4c')
        s.path('M-92 -200C-88 -250 -76 -300 -58 -318C-40 -332 2 -326 8 -304C14 -276 -8 -240 0 -196Z','#ffd23f'); s.path('M-22 -326C0 -324 8 -314 8 -304C14 -276 -8 -240 0 -196H-36C-30 -240 -12 -290 -22 -326Z','#e39a0c'); s.rect(-58,-306,44,26,'#ffffff',r=6); s.path('M-46 -293h20',stroke=PK,sw=6)
        U='M-240 -40C-254 -110 -252 -180 -236 -232C-234 -258 -228 -274 -218 -272C-208 -270 -210 -256 -200 -248C-164 -222 -116 -220 -74 -246C-64 -254 -54 -250 -46 -238C-14 -196 30 -160 84 -138C140 -124 206 -126 236 -92C246 -80 248 -66 248 -40Z'
        s.path(U,s.grad('#ff6d8f',PK))
        with inside(U):
            s.path('M250 -120C236 -78 120 -60 -20 -64C-140 -66 -230 -84 -260 -120V0H260Z',PKD,opacity=.65)
            # heel panel, eyelet panel, toe
            s.path('M-270 -250C-216 -230 -176 -180 -170 -40H-270Z',BL); s.path('M-270 -110C-230 -100 -196 -84 -171 -70V-40H-270Z',BLD); s.path('M-262 -248C-214 -228 -176 -180 -170 -40',stroke='#a9d0ff',sw=5,dash='11 8',cap='butt')
            s.path('M-90 -262C-60 -210 0 -150 96 -124L66 -90C-20 -112 -84 -164 -122 -238Z','#ffffff'); s.path('M96 -124L66 -90C-20 -112 -84 -164 -122 -238L-112 -242C-70 -172 -10 -124 76 -102Z','#d8d0f0')
            s.path('M150 -140C128 -110 130 -70 148 -40H270V-140Z','#ffffff'); s.path('M250 -92C250 -70 200 -62 140 -62L148 -40H270Z','#d8d0f0'); s.path('M150 -140C128 -110 130 -70 148 -40',stroke=PKL,sw=5,dash='11 8',cap='butt')
            s.path('M172 -112C196 -112 216 -104 228 -92',stroke='#ffffff',sw=8)
            s.path('M-238 -222C-246 -180 -248 -140 -244 -104',stroke='#8fc0ff',sw=8)
            for r in (8,16,24): s.circle(196,-74,2.6,'#b9aede') if r==8 else s.circle(196+r-4,-74+(r-16)*.5,2.6,'#b9aede')
        s.path('M-200 -248C-164 -222 -116 -220 -74 -246',stroke=PKL,sw=9)
        # laces
        for j in range(5):
            a,b=-96+j*36,-222+j*25+j*j*.6; s.path(f'M{a} {b+14}C{a+16} {b-4} {a+36} {b-14} {a+50} {b-8}',stroke=BLD if j%2 else BL,sw=12); s.circle(a-2,b+16,7,'#ffb000'); s.circle(a-2,b+16,3,'#7a4a00')
        with s.at(-44,-252,1.05,16): s.path('M0 0C-30 -34 -70 -14 -46 8C-32 18 -10 8 0 0C26 -38 66 -22 50 4C38 18 12 10 0 0M0 0C-8 22 -22 34 -36 42M0 0C12 16 22 24 38 30',stroke=BL,sw=10); s.circle(0,0,10,BLD)
        if house:
            for j,(a,b) in enumerate(((-122,-128),(-62,-104),(2,-86+2))): s.circle(a+2,b+3,25,PKD); s.circle(a,b,24,'#ffffff'); s.circle(a,b,17.5,WIN); s.path(f'M{a-17.5} {b}a17.5 17.5 0 0 1 17.5 -17.5L{a-8} {b+4}Z',WIN2); s.line(a-17,b,a+17,b,'#ffffff',4); s.line(a,b-17,a,b+17,'#ffffff',4)
            door(-212,-58,32,62,'#ffb000','#ffffff')
        # sole
        S='M-244 -62C-160 -48 140 -48 246 -64C266 -62 270 -30 258 -12C252 -2 242 0 230 0H-216C-250 0 -268 -28 -244 -62Z'
        s.path(S,'#ffffff')
        with inside(S): s.path('M-270 -30C-160 -20 160 -20 270 -34V10H-270Z',BL); s.path('M-270 -14C-160 -6 160 -6 270 -18V10H-270Z',BLD); s.path('M120 -70C140 -40 130 -10 100 10H280V-70Z',NIGHT,opacity=.13)
        for v in range(-190,230,42): s.path(f'M{v} 0V9a4 4 0 0 0 4 4h16a4 4 0 0 0 4 -4V0Z','#16327e')
        s.path('M-236 -50C-220 -46 -190 -43 -160 -41',stroke='#ffffff',sw=6)

# ---------------------------------------------------------------- jeans as a twin tower
def jeans(x,y,k=1):
    DN,DND,DNL,ST='#3a6cf0','#2347b4','#7fa6ff','#ffb93f'
    with s.at(x,y,k):
        O='M-96 -408H96C100 -372 112 -330 116 -284L122 0H18L4 -214Q0 -226 -4 -214L-18 0H-122L-116 -284C-112 -330 -100 -372 -96 -408Z'
        extrude(O,24,-9,'#17307f',10); s.path(O,s.grad(DN,'#2f5ad6'))
        s.ellipse(0,-408,96,15,'#14286b'); 
        with inside(O):
            s.path('M60 -400C84 -330 84 -120 72 0H130V-400Z',DND,opacity=.6); s.path('M-4 -226C-22 -170 -36 -90 -38 0H0V-226Z',DND,opacity=.6)
            s.rect(-110,-408,220,36,DND); s.rect(-110,-377,220,5,ST)
            s.path('M-106 -330C-82 -330 -58 -344 -54 -374M106 -330C82 -330 58 -344 54 -374',stroke=ST,sw=4.5); s.path('M-106 -322C-76 -322 -50 -340 -45 -374M106 -322C76 -322 50 -340 45 -374',stroke=ST,sw=3,dash='9 6',cap='butt')
            s.path('M0 -374V-222M20 -374C22 -320 20 -286 0 -270',stroke=ST,sw=4,dash='10 6',cap='butt')
            s.path('M-108 -300C-112 -200 -114 -100 -112 -60',stroke=DNL,sw=8)
        for v in (-70,-34,38,72): s.rect(v-6,-412,12,42,DN,r=3); s.rect(v+2,-412,4,42,DND)
        s.circle(0,-391,10,'#ffd95e'); s.circle(0,-391,4.5,'#b87a10')
        for v in (-48,48): s.circle(v,-368,4,'#ffd95e'); s.circle(v*1.9,-330,4,'#ffd95e')
        for sx in (-1,1):
            for j in range(3):
                for i in (-1,1): pane(sx*67+i*22,-262+j*60,22,30,'#dfeaff',WIN if (i+j+sx)%4 else '#ffc04a')
            s.path(f'M{sx*70-55} -50H{sx*70+55}V0H{sx*70-55}Z'.replace('.0',''),'#9fc0ff'); s.rect(sx*70+30,-50,25,50,'#7da2ee'); s.path(f'M{sx*70-55} -42H{sx*70+55}',stroke='#ffffff',sw=3,dash='9 7',cap='butt')
            door(sx*70-4,0,28,42,'#ff4f79','#ffffff')

# ---------------------------------------------------------------- T-shirt house
def tshirt(x,y,k=1):
    CR,OR,ORD='#fff6df','#ff8a2b','#d9601a'
    with s.at(x,y,k):
        O='M-50 -262C-30 -238 30 -238 50 -262L98 -248C128 -238 150 -200 176 -150L124 -118L104 -148V0H-104V-148L-124 -118L-176 -150C-150 -200 -128 -238 -98 -248Z'
        extrude(O,22,-9,'#a8441a',30); s.path('M-50 -262C-30 -282 30 -282 50 -262C30 -238 -30 -238 -50 -262Z','#8a3514'); s.path(O,CR)
        with inside(O):
            for yy in (-216,-168,-120,-72,-24): s.rect(-110,yy,220,23,OR)
            s.path('M-98 -250L-104 -148L-124 -116L-180 -150C-150 -200 -128 -238 -98 -250ZM98 -250L104 -148L124 -116L180 -150C150 -200 128 -238 98 -250Z',OR); s.path('M150 -200L176 -150L124 -118L104 -148L100 -190Z',ORD); s.path('M-172 -142L-122 -110L-114 -124L-166 -156ZM172 -142L122 -110L114 -124L166 -156Z',CR)
            s.path('M58 -250C80 -170 78 -80 66 0H110V-250Z',NIGHT,opacity=.15); s.path('M-98 -236L-102 -152',stroke=ORD,sw=4); s.path('M98 -236L102 -152',stroke=ORD,sw=4)
        s.path('M-50 -262C-30 -238 30 -238 50 -262',stroke=OR,sw=15); s.path('M-50 -262C-30 -238 30 -238 50 -262',stroke='#ffc08a',sw=4,dash='3 7',cap='butt')
        for j,yy in enumerate((-180,-108)):
            for i in (-1,0,1): pane(i*56,yy,30,38,'#8a3514',WIN if (i+j)%3 else '#ffc04a','#ff4f79')
        door(0,0,38,62,'#2b7fff','#8a3514','#ff4f79')

# ---------------------------------------------------------------- watch as the clock tower
def watch(x,y,k=1):
    V,VD,VL,G,GD='#8a4bea','#5c27b8','#c3a1ff','#ffc21f','#c98412'
    with s.at(x,y,k):
        L='M-48 0L-44 -190H44L48 0Z'; U_='M-44 -350L-36 -486Q-34 -496 -24 -496H24Q34 -496 36 -486L44 -350Z'
        extrude(L,18,-7,'#3a1585',8); extrude(U_,18,-7,'#3a1585',8); s.path(U_,V); s.path(L,V)
        for d in (L,U_):
            with inside(d): s.path('M16 -500C28 -330 28 -150 18 0H60V-500Z',VD,opacity=.75); s.path('M-37 -478C-42 -330 -40 -120 -41 0',stroke=VL,sw=5,dash='11 8',cap='butt')
        s.path('M-46 -482H46V-520Q46 -528 38 -528H-38Q-46 -528 -46 -520Z','none',G,11); s.line(0,-528,0,-478,G,9)
        for yy in (-374,-404,-434): s.ellipse(0,yy,7,8,'#3a1585')
        # case
        s.circle(9,-274,98,'#8a5a0c'); s.rect(92,-288,24,28,GD,r=6); s.rect(92,-288,24,9,'#ffe28a',r=4)
        s.circle(0,-274,96,G); s.path('M58 -350A96 96 0 0 1 -50 -192A118 118 0 0 0 58 -350Z',GD); s.path('M-82 -300A84 84 0 0 1 -30 -354',stroke='#fff0b0',sw=9)
        s.circle(0,-274,76,'#fffdf0'); s.path('M44 -336A76 76 0 0 1 -44 -212A96 96 0 0 0 44 -336Z','#e6def8')
        for j in range(12): a=math.pi*j/6; r0,r1=(56,68) if j%3 else (50,68); s.line(r0*math.sin(a),-274-r0*math.cos(a),r1*math.sin(a),-274-r1*math.cos(a),'#ff4f79' if j%3==0 else '#8d7fd6',7 if j%3==0 else 4.5)
        s.line(0,-274,-29,-300,NIGHT,10); s.line(0,-274,38,-312,NIGHT,7); s.circle(0,-274,8.5,'#ff4f79')
        for yy in (-158,-118): s.circle(0,yy,19,'#fffdf0'); s.circle(0,yy,13.5,WIN); s.path(f'M-13.5 {yy}a13.5 13.5 0 0 1 13.5 -13.5L-6 {yy+3}Z',WIN2)
        door(0,0,36,66,'#ffb000','#fffdf0')

# ---------------------------------------------------------------- the other side: high heel and handbag
def heel(x,y,k=1,flip=False):
    RD,RDD,RDL='#e3213f','#a80f33','#ff8a8f'
    with s.at(x,y,k,0,flip):
        IN='M-64 -82C-14 -62 74 -138 128 -256C100 -268 74 -262 52 -242C14 -200 -30 -138 -64 -84Z'; s.path(IN,'#6e0a2a'); s.path('M-52 -84C6 -84 74 -156 118 -250C78 -238 34 -200 6 -160Z','#ffd9a0')
        O='M-176 -16C-160 -52 -112 -66 -64 -84C-20 -76 60 -146 122 -262C142 -262 156 -240 154 -212C150 -170 138 -140 134 -108L126 -2Q125 4 119 4H109Q104 4 103 -2L98 -60C94 -104 74 -112 46 -84C14 -52 -14 -10 -56 -2C-96 4 -140 4 -166 2C-178 0 -180 -8 -176 -16Z'
        extrude(O,16,-6,'#6e0a2a',7); s.path(O,s.grad('#f43b52',RD))
        with inside(O):
            s.path('M160 -262C140 -180 120 -120 96 -106C70 -118 40 -84 10 -48C-20 -14 -90 -8 -180 -10V20H170Z',RDD,opacity=.62); s.path('M-150 -30C-124 -50 -96 -58 -66 -68',stroke=RDL,sw=9); s.path('M66 -156C88 -180 106 -210 120 -238',stroke=RDL,sw=8)
        s.path('M-64 -84C-20 -76 60 -146 122 -262',stroke='#ffc21f',sw=8)
        for (a,b) in ((118,-190),(92,-148),(58,-112)): s.circle(a,b,13.5,'#fff3d0'); s.circle(a,b,9,WIN)
        door(-96,-2,24,42,'#ffb000','#fff3d0')
        for j in range(4): s.line(104+j*1.5,-18-j*22,127+j*1.4,-22-j*22,'#ffb8b0',4)
        with s.at(-64,-86,1): s.path('M0 0C-24 -26 -44 -12 -36 2C-28 14 -10 8 0 0C14 -28 38 -22 34 -4C30 10 12 8 0 0Z','#ffc21f'); s.circle(0,0,7,'#c98412')
def handbag(x,y,k=1):
    AM,AMD,AML,BR='#ffb52e','#e08e10','#ffe09a','#7a3a1c'
    with s.at(x,y,k):
        s.path('M-52 -152C-56 -270 56 -270 52 -152',stroke='#4f2110',sw=22); s.path('M-54 -152C-58 -266 54 -266 50 -152',stroke=BR,sw=15); s.path('M-48 -190C-42 -226 -20 -238 0 -238',stroke='#c9743f',sw=5)
        O='M-92 -160H92Q100 -160 101 -152L116 -12Q117 0 105 0H-105Q-117 0 -116 -12L-101 -152Q-100 -160 -92 -160Z'
        extrude(O,20,-8,'#8a4a10',8); s.path(O,s.grad('#ffc450',AM))
        with inside(O):
            s.path('M60 -160C84 -100 84 -40 70 0H130V-160Z',AMD,opacity=.6); s.rect(-130,-34,260,40,BR); s.rect(-130,-34,260,5,'#c9743f')
            s.path('M-110 -164H110C104 -112 60 -84 0 -84C-60 -84 -104 -112 -110 -164Z','#ff8a2b'); s.path('M-104 -150C-94 -112 -56 -94 0 -94C56 -94 94 -112 104 -150',stroke='#ffe09a',sw=4,dash='10 7',cap='butt'); s.path('M-94 -146V-60',stroke=AML,sw=6)
        for sx in (-1,1): s.rect(sx*52-15,-172,30,34,'#4f2110',r=6); s.circle(sx*52,-154,5.5,'#ffd95e')
        s.circle(0,-96,19,'#c98412'); s.circle(0,-98,18,'#ffd95e'); s.circle(0,-98,8,'#c98412')
        for a in (-62,62): pane(a,-58,28,28,'#4f2110',WIN)
        door(0,0,34,58,'#1fbf9c','#fff3d0')

# ---------------------------------------------------------------- crane parts
AMB,AMBD,AMBL='#ffb000','#c97a00','#ffe07a'
def truss(p0,p1,q0,q1,n,sw=13,back=(10,-9)):
    """lattice beam: upper edge p0-p1, lower edge q0-q1"""
    f=lambda a,b,t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t); bx,by=back
    for j in range(n): a,b=f(q0,q1,j/n),f(p0,p1,(j+.5)/n); e=f(q0,q1,(j+1)/n); s.path(f'M{f1(a[0]+bx)} {f1(a[1]+by)}L{f1(b[0])} {f1(b[1])}L{f1(e[0]+bx)} {f1(e[1]+by)}',stroke='#a86400',sw=sw*.5,cap='butt')
    s.line(q0[0]+bx,q0[1]+by,q1[0]+bx,q1[1]+by,AMBD,sw)
    for j in range(n): a,b=f(q0,q1,j/n),f(p0,p1,(j+.5)/n); e=f(q0,q1,(j+1)/n); s.path(f'M{f1(a[0])} {f1(a[1])}L{f1(b[0])} {f1(b[1])}L{f1(e[0])} {f1(e[1])}',stroke='#f09a00',sw=sw*.62)
    s.line(*q0,*q1,AMB,sw); s.line(*p0,*p1,AMB,sw); s.line(p0[0],p0[1]-sw*.25,p1[0],p1[1]-sw*.25,AMBL,sw*.28); s.line(q0[0],q0[1]-sw*.25,q1[0],q1[1]-sw*.25,AMBL,sw*.28)
def rope(pts,w=17,n=None):
    """thick twisted rope along a smooth line"""
    P_=[]; g=lambda i:pts[max(0,min(len(pts)-1,i))]
    for i in range(len(pts)-1):
        a,b,e,f=g(i-1),g(i),g(i+1),g(i+2)
        for j in range(24): t=j/24; P_.append(tuple(.5*((2*b[q])+(-a[q]+e[q])*t+(2*a[q]-5*b[q]+4*e[q]-f[q])*t*t+(-a[q]+3*b[q]-3*e[q]+f[q])*t**3) for q in (0,1)))
    P_.append(pts[-1]); d='M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in P_)
    s.path(d,stroke='#7a3a1c',sw=w+6); s.path(d,stroke='#fff3cf',sw=w)
    L=[0]
    for a,b in zip(P_,P_[1:]): L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    st=w*.95; k=0; m=''; pos=st*.5
    while pos<L[-1]-st*.3:
        while L[k+1]<pos: k+=1
        a,b=P_[k],P_[k+1]; u=(pos-L[k])/((L[k+1]-L[k]) or 1); x,y=a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u; t=math.atan2(b[1]-a[1],b[0]-a[0]); h=w*.46
        dx,dy=math.cos(t),math.sin(t); m+=f'M{f1(x-dx*h*.75-dy*-h)} {f1(y-dy*h*.75+dx*-h)}Q{f1(x)} {f1(y)} {f1(x+dx*h*.75-dy*h)} {f1(y+dy*h*.75+dx*h)}'; pos+=st
    s.path(m,stroke='#e8794a',sw=w*.30)
def knot(x,y,k=1,rot=0):
    with s.at(x,y,k,rot): s.path('M-4 0C-34 -26 -46 0 -30 10C-18 18 -6 8 0 0C14 -26 42 -22 34 0C28 14 10 10 0 0M-2 4C-8 20 -18 30 -26 34M4 4C10 20 18 28 28 30',stroke='#7a3a1c',sw=15); s.path('M-4 0C-34 -26 -46 0 -30 10C-18 18 -6 8 0 0C14 -26 42 -22 34 0C28 14 10 10 0 0M-2 4C-8 20 -18 30 -26 34M4 4C10 20 18 28 28 30',stroke='#fff3cf',sw=9.5); s.circle(0,1,11,'#7a3a1c'); s.circle(0,1,8,'#e8794a')
def person(x,y,h,skin,top,legs,pose='up',hat='#ffb000',vest=None,hair=None,flip=False,bag=None):
    """a tiny figure, feet at x,y. pose: up both arms raised, pull leaning back, point, stand"""
    k=h/100
    with s.at(x,y,k,0,flip):
        s.ellipse(0,1,26,6,NIGHT,opacity=.25); lean=-9 if pose=='pull' else 0
        if pose=='pull': s.path('M-2 -40L16 -2M-6 -40L-20 -2',stroke=legs,sw=12)
        else: s.path('M-7 -38L-9 -2M7 -38L9 -2',stroke=legs,sw=12)
        for a in ((16,-20) if pose=='pull' else (-9,9)): s.rect(a-8,-6,17,8,'#2b2150',r=4)
        with s.at(0,0,1,lean):
            A={'up':('M-14 -64L-30 -92L-24 -112','M14 -64L30 -92L24 -112',((-24,-114),(24,-114))),'pull':('M12 -64L34 -60L50 -66','M12 -58L36 -52L58 -62',((51,-66),(59,-63))),'point':('M-14 -64L-24 -44L-18 -32','M14 -64L36 -72L54 -80',((-18,-31),(56,-81))),'stand':('M-14 -64L-24 -46L-22 -30','M14 -64L24 -46L22 -30',((-22,-29),(22,-29)))}[pose]
            s.path(A[0],stroke=darken(top,.12),sw=11); s.path(A[1],stroke=darken(top,.12),sw=11)
            s.path('M-17 -36V-62Q-17 -74 -6 -74H6Q17 -74 17 -62V-36Z',top)
            if vest: s.path('M-17 -36V-62Q-17 -74 -8 -74L-3 -36ZM17 -36V-62Q17 -74 8 -74L3 -36Z',vest); s.rect(-17,-52,34,5,'#fff6c8')
            for (a,b) in A[2]: s.circle(a,b,6.5,skin)
            if hair: s.circle(0,-90,17,hair); s.path('M-17 -92V-76H17V-92Z',hair)
            s.circle(0,-86,14,skin); s.circle(-5,-87,1.9,NIGHT); s.circle(5,-87,1.9,NIGHT); s.path('M-5 -81q5 5 10 0',stroke=NIGHT,sw=2.2)
            if hat: s.path('M-16 -90C-16 -112 16 -112 16 -90Z',hat); s.rect(-20,-93,40,6,lighten(hat,.35),r=3)
            elif hair: s.path('M-15 -88C-16 -108 16 -108 15 -88C8 -97 -4 -98 -15 -88Z',hair)
            if bag: a,b=A[2][0]; s.path(f'M{a-7} {b+10}Q{a} {b-6} {a+7} {b+10}',stroke='#ffffff',sw=3); s.rect(a-13,b+8,26,28,bag,r=3); s.rect(a+4,b+8,9,28,darken(bag,.2),r=2)
def glow(col,o,mid=.45):
    i=s._id('g'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
R=random.Random(4)
SX,SY,SK,SR=822,706,1.12,-4                                      # the sneaker
def sp(u,v):
    """point of the sneaker on the page"""
    a=math.radians(SR); return SX+SK*(u*math.cos(a)-v*math.sin(a)),SY+SK*(u*math.sin(a)+v*math.cos(a))
# ================================================================== sky
s.rect(-2,-2,1604,470,s.grad('#0a8a63','#2fae55','#93dc50','#e6f58a','#fbfcc0'))
s.rays(SX,470,'#fdffd0',n=26,r=1300,opacity=.17)
s.circle(SX,440,318,'#fdffc8',opacity=.35); s.circle(SX,440,252,'#fffde0',opacity=.78)
for x,y,w in ((1440,196,240),(1150,226,150),(604,228,104)): s.cloud(x,y,w,'#fbffe6')
for x,y,z in ((1236,150,17),(1276,132,13),(1300,164,11)): s.path(f'M{x-z*1.5} {y-z*.5}Q{x-z*.7} {y-z} {x} {y}Q{x+z*.7} {y-z} {x+z*1.5} {y-z*.5}',stroke='#0f5b43',sw=5)
# hills, far to near
def hill(pts,col,edge=None):
    d=sm(pts,False)+f'V1004H{pts[0][0]}Z'; s.path(d,col)
    if edge: s.path(sm(pts,False),stroke=edge,sw=6)
hill([(-20,430),(200,405),(420,440),(700,420),(960,446),(1200,392),(1400,352),(1620,372)],'#a6dc62','#c9ee84')
# town name stands on the hill
with s.at(1380,318,1,1.5):
    for v in range(-150,151,43): s.line(v,18,v,54,'#7a4a2a',7)
    s.label(0,0,'Style Town',size=72,color='#ffffff',weight=900,halo='#0f5b43')
hill([(1130,420),(1260,392),(1400,360),(1620,382)],'#a6dc62','#c9ee84')
CREST=[(-20,470),(240,452),(480,478),(760,456),(1010,480),(1260,440),(1620,424)]; hill(CREST,'#7fcf52','#a5e070')
def cottage(x,y,z,wall,roof):
    s.rect(x-z*.5,y-z*.62,z,z*.62,wall); s.rect(x+z*.2,y-z*.62,z*.3,z*.62,darken(wall,.16)); s.poly([(x-z*.62,y-z*.58),(x,y-z*1.12),(x+z*.62,y-z*.58)],roof); s.poly([(x,y-z*1.12),(x+z*.62,y-z*.58),(x+z*.16,y-z*.58)],darken(roof,.22)); s.rect(x-z*.32,y-z*.46,z*.2,z*.2,WIN); s.rect(x-z*.02,y-z*.34,z*.18,z*.34,'#7a3a1c')
def bush(x,y,r,col='#2f9e4a'): s.circle(x,y-r*.75,r,col); s.path(f'M{f1(x)} {f1(y-r*1.75)}a{f1(r)} {f1(r)} 0 0 1 0 {f1(2*r)}a{f1(r*1.4)} {f1(r*1.4)} 0 0 0 0 {f1(-2*r)}Z',darken(col,.2)); s.circle(x-r*.35,y-r*1.1,r*.18,lighten(col,.35))
def tree(x,y,h,col='#2f9e4a',shadow=False):
    if shadow: s.ellipse(x+h*.1,y,h*.34,h*.07,NIGHT,opacity=.2)
    s.rect(x-h*.05,y-h*.4,h*.1,h*.4,'#7a4a2a'); bush(x,y-h*.32,h*.34,col)
for x,y,z,w_,rf in ((590,480,34,'#fff6df','#ff6b5a'),(1290,460,32,'#fff6df','#2b7fff'),(1392,452,38,'#fff6df','#8a4bea'),(1452,450,32,'#ffe3b0','#ff6b5a'),(1562,446,38,'#ffe3b0','#1fbf9c')): cottage(x,y,z,w_,rf)
for x,y,h in ((628,484,42),(1520,448,46),(1592,448,40)): tree(x,y,h,'#3fae4c')
# lawns
hill([(-20,520),(260,498),(560,528),(900,506),(1230,512),(1620,470)],'#62c34b','#8bd96a')
hill([(-20,690),(300,660),(620,684),(980,660),(1300,680),(1620,640)],'#4bb543','#74cf62')
# the street of this side: neighbours share it
s.path('M-20 962C160 950 330 942 440 920C520 900 470 800 560 760C680 712 980 716 1070 706C1140 696 1150 660 1140 640',stroke='#2f8f3c',sw=62); s.path('M-20 962C160 950 330 942 440 920C520 900 470 800 560 760C680 712 980 716 1070 706C1140 696 1150 660 1140 640',stroke='#ffe9b8',sw=50); s.path('M-20 962C160 950 330 942 440 920C520 900 470 800 560 760C680 712 980 716 1070 706C1140 696 1150 660 1140 640',stroke='#ffffff',sw=5,dash='22 20')
# ================================================================== the river, and the far bank
LB=[(1352,410),(1338,436),(1312,470),(1262,520),(1270,590),(1226,676),(1160,756),(1160,850),(1096,1010)]; RB=[(1360,410),(1351,436),(1338,470),(1318,520),(1350,590),(1326,676),(1284,756),(1304,850),(1290,1010)]
E_=[2,3,5,8,9,9,9,9,9]                                             # width of the pale bank: thin far away
FB=[(1340,470)]+RB[3:]; far=sm(FB,False)+'H1620V466L1340 470Z'; s.path(far,s.grad('#3fb96a','#2aa060','#1f8a58'))
d=sm(LB,False)+'L'+sm(RB[::-1],False)[1:]+'Z'; db=sm([(x-e,y) for (x,y),e in zip(LB,E_)],False)+'L'+sm([(x+e,y) for (x,y),e in zip(RB,E_)][::-1],False)[1:]+'Z'
with inside(sm(CREST,False)+'V1004H-20Z'): s.path(db,'#e9f7a0'); s.path(d,s.grad('#c3ecff','#58acff','#2b7fff','#1b5fd8'))
with inside(d):
    for x,y,w in ((1290,540,30),(1312,604,40),(1276,650,46),(1214,730,50),(1246,776,60),(1190,836,60),(1270,868,50),(1180,905,70),(1240,948,70),(1140,985,60)): s.rect(x-w/2,y,w,6,'#dff3ff',r=3,opacity=.8)
# ================================================================== the empty lot
LOT=[(612,790),(1016,790),(1094,940),(520,940)]
s.poly([(a,b+16) for a,b in LOT],'#8a4b1f'); s.poly(LOT,'#e39d58'); s.poly([(605,802),(1022,802),(1016,790),(612,790)],'#f0b878')
for x,y,z in ((590,918,16),(1000,816,12),(1040,914,18),(660,820,11),(700,926,13),(930,922,12)): s.ellipse(x,y,z,z*.34,'#cf8542')
s.path('M618 866C612 820 716 814 800 822C884 830 1006 818 1024 858C1040 902 964 918 872 908C798 900 626 922 618 866Z','none','#fff6df',7,dash='22 16')
s.ellipse(822,868,190,27,'#5a2a3a',opacity=.45)
# ================================================================== ropes with loops and knots
def wrap_(x0,x1,y,w=15,dip=9): rope([(x0,y-dip*.3),((x0+x1)/2,y+dip),(x1,y-dip*.3)],w)
# ================================================================== the neighbours
tree(432,664,84,'#2f9e4a',True); s.ellipse(496,692,70,12,NIGHT,opacity=.25); watch(490,694,.86)
with inside('M455 290H541V350H455Z'): rope([(440,318),(490,330),(552,316)],13)
s.ellipse(1130,634,120,13,NIGHT,opacity=.25); tshirt(1104,634,.88)
with inside('M1011 560H1216V625H1011Z'): rope([(1000,584),(1090,600),(1170,594),(1232,574)],14)
bush(150,828,34,'#2a9150'); bush(112,846,26,'#2a9150'); s.ellipse(284,918,160,18,NIGHT,opacity=.25); jeans(272,916,.99)
with inside('M280 690H420V810H280Z'): rope([(262,740),(340,756),(404,744),(440,726)],15)
# across the river
s.ellipse(1484,640,120,12,NIGHT,opacity=.25); handbag(1474,640,.84); bush(1590,744,34,'#1b8a58'); bush(1562,756,22,'#1b8a58'); s.ellipse(1462,808,146,13,NIGHT,opacity=.25); heel(1454,806,.77)
rope([(1424,512),(1380,592),(1376,680),(1404,740)],15); knot(1426,510,.8,20); knot(1405,740,.8,-10)
# ================================================================== crane: mast, jib
truss((-14,1004),(-14,120),(58,1004),(58,120),11,12,(12,-6))
s.path('M20 -40L520 50M20 -40L980 62',stroke='#a86400',sw=7)
truss((-20,26),(1262,62),(-20,112),(1262,102),17,14)
s.rect(1254,56,16,52,'#c97a00',r=5); s.circle(1262,46,9,'#ff4f79')
# trolley and cables
s.rect(SX-52,108,104,24,'#2b2150',r=8); s.circle(SX-32,111,12,'#6a54b0'); s.circle(SX+32,111,12,'#6a54b0'); s.circle(SX-32,111,4,'#cfc2ff'); s.circle(SX+32,111,4,'#cfc2ff')
for dx in (-18,18): s.line(SX+dx,130,SX+dx*.7,196,'#2b2150',5)
# slings behind the shoe, the shoe, slings in front
hx,hy=SX,284; a,b=sp(-160,-226),sp(78,-132)
for (px,py) in (a,b): s.line(hx,hy,hx+(px+16-hx)*1.16,hy+(py-12-hy)*1.16,'#7d9c1c',9)
sneaker(SX,SY,SK,SR)
def band(u,v0,v1):
    p=[sp(u-10,v0),sp(u+10,v0),sp(u+10,v1),sp(u-10,v1)]; s.poly(p,'#c9f04e'); s.poly([sp(u+3,v0),sp(u+10,v0),sp(u+10,v1),sp(u+3,v1)],'#93bd26'); s.line(*sp(u-3,v0+6),*sp(u-3,v1-4),'#f4ffcf',3,dash='9 7')
band(-160,-228,12); band(78,-136,12)
for (px,py) in (a,b): s.line(hx,hy,px,py,'#c9f04e',12); s.line(hx-3,hy,px-3,py,'#f0ffb8',3)
# hook block
s.rect(SX-36,192,72,56,'#ffb000',r=10); s.rect(SX+14,192,22,56,'#c97a00',r=8); s.circle(SX,220,16,'#2b2150'); s.circle(SX,220,6,'#ffb000')
s.path(f'M{SX} 248V258C{SX+30} 262 {SX+30} 302 {SX} 302C{SX-18} 302 {SX-24} 288 {SX-20} 278',stroke='#2b2150',sw=12)
# ================================================================== ropes: bought together
def eye(u,v): x,y=sp(u,v); s.circle(x,y,13,'#8a5a0c'); s.circle(x,y,11,'#ffd23f'); s.circle(x,y,5,'#8a5a0c'); return x,y
e1=sp(-224,-256); rope([(528,322),(572,356),e1],13); knot(526,322,.75,0); eye(-224,-256)
e2=sp(-246,-30); rope([(398,746),(444,798),(500,772),e2],16); knot(398,746,.9,10); eye(-246,-30)
e3=sp(244,-30); rope([e3,(1112,716),(1158,712),(1164,594)],15); knot(1164,592,.8,0); eye(244,-30)
# ================================================================== the cab
X0,Y0,W0,H0=84,141,304,322; dx,dy=26,-16
s.rect(X0+44,104,26,30,'#8a4b00'); s.rect(X0+W0-70,104,26,30,'#8a4b00')
s.poly([(X0+W0,Y0),(X0+W0+dx,Y0+dy),(X0+W0+dx,Y0+H0+dy),(X0+W0,Y0+H0)],AMBD); s.poly([(X0+W0+6,Y0+34),(X0+W0+dx-6,Y0+24),(X0+W0+dx-6,Y0+206),(X0+W0+6,Y0+216)],'#8fe0cc')
s.poly([(X0-10,Y0),(X0-10+dx,Y0+dy),(X0+W0+dx+8,Y0+dy),(X0+W0+8,Y0)],'#ff8aa6'); s.rect(X0-10,Y0-2,W0+18,20,'#ff4f79',r=4); s.poly([(X0+W0+8,Y0-2),(X0+W0+dx+8,Y0+dy),(X0+W0+dx+8,Y0+dy+18),(X0+W0+8,Y0+18)],'#c02a58')
s.rect(X0,Y0+16,W0,H0-16,s.grad('#ffc93c','#ffb000')); s.line(X0+8,Y0+40,X0+8,Y0+H0-60,'#fff0b0',7)
WX,WY,WW,WH=X0+24,Y0+30,W0-48,212
WN=f'M{WX+20} {WY}h{WW-40}a20 20 0 0 1 20 20v{WH-20}h{-WW}v{-(WH-20)}a20 20 0 0 1 20 -20Z'
s.path(WN,s.grad('#eafcd6','#a9e8d4'))
CX,CY,CS=X0+142,Y0+180,184
with inside(WN):
    s.rect(CX-74,CY-104,148,190,'#7a3f8f',r=34); s.rect(CX-60,CY-92,120,170,'#9a55b5',r=26)
    s.chip(CX,CY,CS,pose='sit',mood='joy',color=c.b,hat='hardhat',look=(6,4),shadow=False,arms=False)
    s.poly([(WX+18,WY-10),(WX+66,WY-10),(WX-30,WY+WH),(WX-78,WY+WH)],'#ffffff',opacity=.22)
s.path(WN,'none','#8a4b00',10)
# dashboard, lever, photo
s.poly([(X0+12,Y0+232),(X0+W0-12,Y0+232),(X0+W0-2,Y0+278),(X0+2,Y0+278)],'#2b2150'); s.rect(X0+12,Y0+230,W0-24,8,'#6a54b0',r=4)
for j,q in enumerate(('#ff4f79','#ffd23f','#7ed348','#ff4f79')): s.circle(X0+118+j*27,Y0+258,8.5,q); s.circle(X0+115+j*27,Y0+255,2.6,'#ffffff')
s.circle(X0+262,Y0+256,17,'#ffffff'); s.path(f'M{X0+262} {Y0+256}L{X0+272} {Y0+246}',stroke='#ff4f79',sw=4)
with inside(f'M{X0} {Y0+H0-26}h{W0}v26h{-W0}Z'):
    for j in range(11): a=X0+j*32-14; s.poly([(a,Y0+H0-27),(a+17,Y0+H0-27),(a+3,Y0+H0+1),(a-14,Y0+H0+1)],'#2b2150')
s.ellipse(X0+66,Y0+252,22,8,'#0d0a26'); s.line(X0+66,Y0+250,X0+50,Y0+196,'#cfc2ff',11)
s.arm(CX-.48*CS,CY+.10*CS,X0+22,Y0+236,X0+54,Y0+212,CS,color=c.b); s.circle(X0+47,Y0+186,17,'#ff4f79'); s.circle(X0+42,Y0+180,5,'#ffc0cf'); s.glove(X0+54,Y0+210,CS)
s.arm(CX+.48*CS,CY+.09*CS,CX+.66*CS,CY+.34*CS,X0+214,Y0+212,CS,color=c.b)
with s.at(X0+250,Y0+176,1,9):
    s.rect(-42,-50,92,108,NIGHT,r=8,opacity=.3); s.rect(-46,-56,92,108,'#ffe6a3',r=7); s.rect(-46,46,92,6,'#e9c46f',r=3); s.rect(-38,-48,76,72,'#a8e63a',r=4); sneaker(-1,12,.138,0,False); s.rect(-18,34,48,7,'#d9ab52',r=3)
s.glove(X0+214,Y0+212,CS)
# ================================================================== words
def tag_(x,y,rot,lines,size,fill):
    """a shop price tag on a string"""
    w=max(text_w(t,size,800) for t in lines)+44; h=len(lines)*size*1.08+30
    with s.at(x,y,1,rot):
        p=f'M0 0L{w/2} 34V{34+h-12}a12 12 0 0 1 -12 12H{-w/2+12}a12 12 0 0 1 -12 -12V34Z'
        s.raw(f'<g transform="translate(6 10)">'); s.path(p,NIGHT,opacity=.28); s.raw('</g>'); s.path(p,fill,fill,8); s.path(f'M{-w/2+4} {34+h-6}H{w/2-4}',stroke=darken(fill,.14),sw=7); s.circle(0,25,8,'#0f5b43')
        for j,t in enumerate(lines): s.label(0,34+h/2+(j-(len(lines)-1)/2)*size*1.08-3,t,size=size,color=ink_on(fill),weight=800)
    return w,h
def board_(x,y,lines,size,fill,ink,post=60,rot=0,w=None):
    """a wooden sign on two posts; x,y = middle of the board"""
    w=w or max(text_w(t,size,800) for t in lines)+48; h=len(lines)*size*1.12+24
    with s.at(x,y,1,rot):
        for sx in (-1,1): s.rect(sx*w*.32-7,h/2-6,14,post,'#7a4a2a'); s.rect(sx*w*.32+2,h/2-6,5,post,'#57311a')
        s.rect(-w/2+6,-h/2+9,w,h,NIGHT,r=10,opacity=.25); s.rect(-w/2,-h/2+6,w,h,darken(fill,.3),r=10); s.rect(-w/2,-h/2,w,h,fill,r=10); s.rect(-w/2+10,-h/2+7,w*.4,5,lighten(fill,.6),r=2.5)
        for j,t in enumerate(lines): s.label(0,(j-(len(lines)-1)/2)*size*1.12+1,t,size=size,color=ink,weight=800)
s.line(494,772,494,806,'#7a3a1c',5); tag_(494,790,-4,['Bought','together'],36,'#fff6df')
# ================================================================== garden, tools, tiny builders and shoppers
def flower(x,y,r,q,m='#ffd23f'):
    s.line(x,y,x,y+r*2.3,'#1f7a3a',max(2.5,r*.32)); s.raw(f'<g fill="{q}">'+''.join(f'<circle cx="{f1(x+r*.72*math.cos(a))}" cy="{f1(y+r*.72*math.sin(a))}" r="{f1(r*.52)}"/>' for a in [2*math.pi*k/5-1.57 for k in range(5)])+'</g>'); s.circle(x,y,r*.42,m)
def tuft(x,y,k=1,q='#2f8f3c'): s.path(f'M{x-9*k} {y}Q{x-9*k} {y-10*k} {x-15*k} {y-17*k}M{x} {y}V{y-23*k}M{x+9*k} {y}Q{x+9*k} {y-10*k} {x+15*k} {y-16*k}',stroke=q,sw=5*k)
def lamp(x,y,h): s.ellipse(x,y,h*.12,h*.03,NIGHT,opacity=.25); s.rect(x-h*.025,y-h*.8,h*.05,h*.8,'#2b2150',r=2); s.circle(x,y-h*.86,h*.17,glow('#fff3a0',.8)); s.circle(x,y-h*.86,h*.09,'#fff3b0'); s.rect(x-h*.07,y-h*.98,h*.14,h*.04,'#2b2150',r=2)
def cone(x,y,h): s.ellipse(x,y,h*.42,h*.10,NIGHT,opacity=.25); s.rect(x-h*.36,y-h*.10,h*.72,h*.11,'#d9501a',r=3); s.poly([(x-h*.24,y-h*.09),(x-h*.05,y-h),(x+h*.05,y-h),(x+h*.24,y-h*.09)],'#ff7a2f'); s.poly([(x-h*.17,y-h*.42),(x-h*.11,y-h*.68),(x+h*.11,y-h*.68),(x+h*.17,y-h*.42)],'#ffffff'); s.poly([(x+h*.02,y-h),(x+h*.05,y-h),(x+h*.24,y-h*.09),(x+h*.09,y-h*.09)],NIGHT,opacity=.16)
def stake(x,y,h=52): s.rect(x-4,y-h,8,h,'#7a4a2a'); s.poly([(x+3,y-h+4),(x+30,y-h+12),(x+3,y-h+22)],'#ff4f79')
def barrow(x,y,k=1):
    with s.at(x,y,k): s.ellipse(4,2,58,8,NIGHT,opacity=.25); s.path('M-10 -30L-22 0M-14 -44L-76 -54',stroke='#57311a',sw=7); s.path('M-34 -62H58L38 -24H-14Z','#e3213f'); s.path('M20 -62H58L38 -24H14Z','#a80f33'); s.path('M-26 -62Q10 -94 50 -62Z','#8a4b1f'); s.circle(46,-14,15,'#2b2150'); s.circle(46,-14,6,'#cfc2ff')
def sail(x,y,k=1):
    with s.at(x,y,k): s.ellipse(0,6,52,7,'#1b56c8',opacity=.5); s.path('M-42 -10H42Q34 8 18 8H-18Q-34 8 -42 -10Z','#ff7a2f'); s.path('M-42 -10H42L40 -4H-39Z','#fff6df'); s.rect(-2.5,-84,5,76,'#7a4a2a'); s.path('M5 -84Q38 -52 40 -18H5Z','#ffffff'); s.path('M5 -52Q26 -46 38 -30L40 -18H5Z','#ff4f79'); s.path('M-6 -72Q-26 -44 -30 -18H-6Z','#ffe9b8')
sail(1222,820,.92)
for x,y in LOT[:2]: stake(x,y+4,44)
stake(LOT[2][0]-6,LOT[2][1]+6,60)
person(660,900,96,SKIN[0],'#ff8a2b','#1b56c8','up','#ffffff','#ffd23f')
person(1030,884,96,SKIN[1],'#ff8a2b','#5b2c8f','up','#ff4f79','#ffd23f')
barrow(752,922,.86)
person(112,972,104,SKIN[2],'#ff4f79','#2b2150','stand',None,None,'#3a1c12',False,'#2b7fff')
person(1503,812,66,SKIN[3],'#8a4bea','#2b2150','stand',None,None,'#1d1238',True,'#ffb000')
cone(1082,968,56); cone(1040,982,48)
board_(918,926,['Empty lot'],36,'#ffd23f','#4a1c00',post=40)
board_(1474,908,['Other side','of town'],37,'#ffd9ea','#5a0f3a',post=62)
for x,y,k in ((86,690,1),(1128,764,.8),(1136,826,.9),(250,986,1.1),(560,988,1.1),(660,984,1),(1336,948,1),(360,996,1.1)): tuft(x,y,k,'#2f8f3c' if x<1200 else '#13704a')
for x,y,r,q in ((172,962,13,'#ffffff'),(206,978,12,'#ff4f79'),(470,966,14,'#ffffff'),(506,960,15,'#ff4f79'),(618,972,13,'#ffd9ea'),(706,972,14,'#ffb000'),(744,980,12,'#ffffff'),(1118,944,13,'#ff4f79'),(1318,884,12,'#ffffff'),(1338,906,12,'#ff4f79'),(1316,962,13,'#ffffff'),(1346,976,13,'#ffb000'),(1078,762,10,'#ffffff'),(1104,776,10,'#ff4f79'),(1132,900,10,'#ffffff')):
    flower(x,y,r,q,'#ffffff' if q=='#ffb000' else '#ffd23f')
s.save('/home/user/sky-book/art/uc-san-diego-mcauley-2.svg')
