import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('primer-gpu','papaya',title='A GPU is a kitchen with thousands of cooks',desc='In a kitchen cut in two, one chef on the left slices a single carrot in front of a wobbling mountain of carrots, while on the right endless rows of small smiling computer chips in chef hats all slice carrots at the same moment, each with a full bowl.')
c=s.c; R=random.Random(11)
LAV,LAV2='#dcd6f0','#bfb6e2'; GOLD,GOLD2='#ffc24a','#ffe39a'

# ------------------------------------------------------------ reusable parts
def symbol(draw,*a,**k):
    n=len(s.out); draw(*a,**k); body=''.join(s.out[n:]); del s.out[n:]
    i=s._id('s'); s.defs.append(f'<g id="{i}">{body}</g>'); return i
def use(i,x,y,k=1,rot=0,flip=False):
    t=f'translate({f1(x)} {f1(y)})'+(f' rotate({f1(rot)})' if rot else '')+(f' scale({-k if flip else k:.3f} {k:.3f})' if (k!=1 or flip) else '')
    s.raw(f'<use href="#{i}" transform="{t}"/>')
def carrot(col='#ff8a24',leaf=True,shadow=True,cut=False):
    """points right: shoulder x=-50, tip x=62. cut=True: the tip end is already sliced off at x=20"""
    g1,g2='#2fa84f','#63cf4b'; dk=mix(col,'#b62a0c',.42); ln=mix(col,'#8a1f10',.55)
    if cut: body='M-42 -20C-53 -17 -54 17 -42 20C-22 22 0 19.5 20 16V-16C0 -19.5 -22 -22 -42 -20Z'; low='M-50.5 4C-28 9 -4 7 20 4V16C0 19.5 -22 22 -42 20C-47 18.5 -50 12 -50.5 4Z'
    else: body='M-42 -20C-53 -17 -54 17 -42 20C-10 23 32 12 59 4Q64 0 59 -4C32 -12 -10 -23 -42 -20Z'; low='M-50.5 4C-20 12 22 7 61.5 1Q61 3 59 4C32 12 -10 23 -42 20C-47 18.5 -50 12 -50.5 4Z'
    if shadow: s.raw(f'<path d="{body}" transform="translate(1 7)" '+('fill="#b8400c"/>' if shadow=='solid' else 'fill="#7c1606" opacity=".42"/>'))
    if leaf:
        s.path('M-46 -2C-58 -24 -76 -30 -92 -25C-86 -18 -84 -14 -84 -11C-72 -10 -58 -6 -46 2Z',g1); s.path('M-46 2C-58 24 -76 29 -92 24C-86 17 -84 13 -84 10C-72 10 -58 6 -46 -2Z',darken(g1,.2))
        s.path('M-44 -5C-62 -12 -84 -14 -104 -2C-86 10 -62 12 -44 5Z',g2); s.path('M-52 -1L-88 -2',stroke=darken(g2,.2),sw=3)
    s.path(body,col); s.path(low,dk); s.path('M-41 -10C-30 -14 -12 -13 '+('8 -10.5' if cut else '4 -10'),stroke=lighten(col,.5),sw=5)
    s.path('M-26 -18q3 5 1 9M-8 18q-3 -5 -1 -9'+('' if cut else 'M24 9q-3 -4 -1 -7'),stroke=ln,sw=3.5)
    if cut: s.ellipse(20,0,5.5,16,'#ffb45e'); s.ellipse(20.5,0,2.6,8,'#ffd99a')
def slice_(x,y,r=17,tilt=.78,rot=0):
    with s.at(x,y,1,rot):
        s.ellipse(1.5,r*.3,r,r*tilt,'#c9490a'); s.ellipse(0,0,r,r*tilt,'#ff8a24'); s.ellipse(0,0,r*.74,r*tilt*.72,'#ffa94d'); s.ellipse(-r*.05,-r*.05,r*.34,r*tilt*.34,'#ffd99a')
def knife(x,y,k=1,rot=-40):
    """tip at x,y; the handle goes up to the right"""
    with s.at(x,y,k,rot):
        s.path('M0 2C26 -24 58 -37 100 -39H168V8H46Q16 9 0 2Z','#bcb2e2'); s.path('M0 2C10 -8 20 -15 32 -21C60 -10 110 -8 168 -8V8H46Q16 9 0 2Z','#ffffff'); s.path('M60 -31C76 -35 90 -36 104 -36H150',stroke='#9488cc',sw=5)
        s.rect(163,-41,15,51,'#9f96c9',r=3); s.path('M176 -37H250Q268 -36 268 -21Q268 -5 254 -3Q214 1 176 -3Z','#3a1b52'); s.path('M176 -18H267Q266 -5 254 -3Q214 1 176 -3Z','#27103b'); s.circle(196,-20,5,'#ffd000'); s.circle(252,-20,5,'#ffd000')
def grip(x,y,k,rot,lx=222,ly=-20):
    a=math.radians(rot); return x+k*(lx*math.cos(a)-ly*math.sin(a)),y+k*(lx*math.sin(a)+ly*math.cos(a))
def cutting_board(x0,x1,y0,y1,sk=10,th=9):
    s.poly([(x0-sk+6,y1+th+6),(x1+sk+10,y1+th+6),(x1+12,y0+8),(x0+6,y0+8)],mix(GOLD,NIGHT,.2)); s.poly([(x0,y0),(x1,y0),(x1+sk,y1),(x0-sk,y1)],'#fff3d6'); s.rect(x0-sk,y1-.5,x1-x0+2*sk,th,'#c98f4e',r=2); s.path(f'M{x0+16} {y0+7}H{x1-30}',stroke='#ffffff',sw=5)
def bowl(x,y,w,col,few=False,heap=1,lite=False):
    """y = foot. Heaped with slices, or nearly empty (few). lite: simpler heap for distant rows"""
    h=w*.52; T=y-h; q=random.Random(5); s.ellipse(x+w*.05,y+1,w*.4,w*.07,mix(GOLD,NIGHT,.25)); s.ellipse(x,T,w/2,w*.14,darken(col,.35))
    if few:
        for dx,dy in ((-.2,.02),(.04,.05),(.24,.0)): slice_(x+dx*w,T+dy*w,w*.14,.5)
    elif lite:
        s.path(f'M{f1(x-w*.5)} {f1(T+w*.06)}Q{f1(x-w*.46)} {f1(T-w*.16)} {f1(x-w*.24)} {f1(T-w*.28)}Q{f1(x)} {f1(T-w*.56)} {f1(x+w*.24)} {f1(T-w*.28)}Q{f1(x+w*.46)} {f1(T-w*.16)} {f1(x+w*.5)} {f1(T+w*.06)}Z','#f27a16')
        s.path(''.join(f'M{f1(x+a*w)} {f1(T+b*w)}h.1' for a,b in ((-.33,-.03),(-.11,-.02),(.11,-.02),(.33,-.03),(-.22,-.15),(0,-.15),(.22,-.15),(-.1,-.28),(.1,-.28))),stroke='#ffb45e',sw=round(w*.15,1))
    else:
        for m,up in ((2,.32),(3,.22),(4,.11),(5,0)):
            for j in range(m): slice_(x+(j-(m-1)/2)*w*.195+q.uniform(-.02,.02)*w,T-up*w*heap+q.uniform(-.01,.02)*w,w*.135,.72,rot=q.uniform(-22,22))
    F=f1
    s.path(f'M{F(x-w/2)} {F(T)}Q{F(x-w*.46)} {F(y-h*.12)} {F(x-w*.2)} {F(y)}H{F(x+w*.2)}Q{F(x+w*.46)} {F(y-h*.12)} {F(x+w/2)} {F(T)}Q{F(x)} {F(T+w*.24)} {F(x-w/2)} {F(T)}Z',col)
    s.path(f'M{F(x+w*.22)} {F(T+w*.1)}Q{F(x+w*.24)} {F(y-h*.2)} {F(x+w*.02)} {F(y)}H{F(x+w*.2)}Q{F(x+w*.46)} {F(y-h*.12)} {F(x+w/2)} {F(T)}Q{F(x+w*.38)} {F(T+w*.08)} {F(x+w*.22)} {F(T+w*.1)}Z',darken(col,.26))
    s.path(f'M{F(x-w*.47)} {F(T+w*.035)}Q{F(x)} {F(T+w*.255)} {F(x+w*.47)} {F(T+w*.035)}',stroke=lighten(col,.45),sw=w*.045)

# one chopping station for a Chip of size 250. Origin: middle of Chip, back edge of the counter
KN=(-14,50,.5,-30)
def helper_back(col,mood='happy',lite=False):
    """the kit's Chip without arms (drawn later, in front of the counter) and without the legs the counter hides"""
    rim='fill="#a03c3c"' if lite else 'fill="#4a0c2c" opacity=".32"'
    s.raw(f'<g {rim} transform="translate(2.5 -58.5) scale(1.25)"><circle cx="-44" cy="-156" r="38.5"/><circle cx="44" cy="-156" r="38.5"/><circle cx="0" cy="-172" r="46.5"/><rect x="-60" y="-140" width="120" height="46"/><rect x="-104" y="-104" width="208" height="170" rx="44"/></g>')
    n=len(s.out); s.chip(0,-62,250,pose='carry',mood=mood,color=col,hat='chef',shadow=False); e=s.out[n:]
    keep=[q for q in e[7:-7] if not (lite and any(w in q for w in ('width="18" height="5"','width="18" height="4"','width="7"')))]
    # see-through tints on flat color become solid colors (same look, much lighter PDF)
    keep=[q.replace(darken(col,.25),mix(col,darken(col,.25),.75)).replace(' opacity="0.75"','') if 'opacity="0.75"' in q else q.replace('#ff9fb8',mix('#efeaff','#ff9fb8',.8)).replace(' opacity="0.8"','') for q in keep]
    for x0 in (-23,23):                                                                       # eyes look down at the carrot
        for a,b,dx,dy in ((f1(x0),'-14',-5,5),(f1(x0-3.52),'-20.4',-5,5)): keep=[q.replace(f'cx="{a}" cy="{b}"',f'cx="{f1(float(a)+dx)}" cy="{f1(float(b)+dy)}"') for q in keep]
    s.out[n:]=[e[0],*keep,e[-1]]
def helper_front(col,bcol,lite=False):
    cutting_board(-112,84,12,56)
    if lite: s.path('M78 30h.1M62 36h.1M46 40h.1',stroke='#e8650f',sw=31); s.path('M76 28h.1M60 34h.1M44 38h.1',stroke='#ffb45e',sw=20)
    else:
        for a,b in ((78,30),(62,36),(46,40)): slice_(a,b,16,.8,rot=-8)
    s.raw('<g transform="translate(-36 34) scale(1.12)">'); carrot(cut=True,shadow=not lite); s.raw('</g>')
    arm='#d99a00' if col==c.b else darken(col,.12); (rx,ry)=grip(*KN)
    s.path('M-118 -34Q-176 14 -88 28',stroke=arm,sw=21); s.path(f'M118 -34Q184 18 {f1(rx)} {f1(ry)}',stroke=arm,sw=21)
    knife(*KN); s.glove(-88,28,250); s.glove(rx,ry,250); bowl(156,66,98,bcol,lite=lite)

# ------------------------------------------------------------ RIGHT: the big kitchen
TX,BX=656,536                                   # the slanted cut between the two kitchens
ex=lambda y: TX+(BX-TX)*y/1000
HAZE='#ffd98f'
cp=s.clip(f'<path d="M{TX} -2H1602V1002H{BX}Z"/>')
s.raw(f'<g clip-path="{cp}">')
YH,YF,VX,GAP=108,775,1092,350                   # horizon, front counter, vanishing point, spacing in the front row
KS=[1,.54,.325,.2,.125,.079,.05,.032,.0205,.0135]
s.rect(500,-2,1104,YH+6,s.grad('#6b1a3c','#b8333f','#ff8a4a',HAZE)); s.rect(500,YH,1104,900,s.grad(HAZE,'#f07a4a','#b8384a','#7a2140'))
# endless ceiling lamps that mirror the endless helpers
def lamp(cord=True):
    if cord: s.rect(-2.5,-300,5,240,'#3a1226'); s.rect(-9,-66,18,14,'#3a1226',r=3)
    s.path('M-46 0C-46 -34 -26 -56 0 -56S46 -34 46 0Z','#ffd000'); s.path('M8 -55.500C30 -52 46 -32 46 0H20C22 -24 18 -42 8 -55.500Z','#e79a00'); s.ellipse(0,0,46,9,'#fff6d2')
LAMP,FAR=symbol(lamp),symbol(lamp,cord=False)
for j,k in enumerate((.034,.046,.062,.084,.114,.155,.21,.285,.39,.54)):
    y=YH-158*k; off=.5 if j%2 else 0; n=int(700/(GAP*k))+2
    for m in range(-n,n+1):
        x=VX+(m+off)*GAP*k
        if ex(y)-60*k<x<1600+60*k:
            if k>.3: s.circle(x,y+3,66*k*1.25,'#ffe9a6',opacity=.16)
            use(LAMP if k>.1 else FAR,x,y,k*1.25)
cols=[(c.a,c.b,'joy'),(c.d,'#ff7ab8','wink'),('#2fc98b',c.d,'happy'),(c.b,c.a,'joy')]
S=[(symbol(helper_back,a,m),symbol(helper_front,a,b)) for a,b,m in cols]                                    # full detail for the near rows
D=[(symbol(helper_back,a,m,lite=True),symbol(helper_front,a,b,lite=True)) for a,b,m in cols]                # fewer tiny shapes for distant rows
def mini(col,bcol):
    s.rect(-125,-187,250,262,col,r=50); s.rect(-70,-147,140,170,'#efeaff',r=26); s.path('M-29 -98v36M29 -98v36',stroke=NIGHT,sw=26)
    s.path('M-70 -174V-216C-114 -222 -114 -302 -56 -298C-44 -344 44 -344 56 -298C114 -302 114 -222 70 -216V-174Z','#ffffff')
def mini_front(col,bcol):
    s.rect(-120,14,215,44,'#fff3d6'); s.rect(-96,16,92,38,'#ff8a24',r=18); s.path('M108 40Q110 -26 156 -26T204 40Z','#ff9a3a'); s.path('M106 20H206Q196 66 156 66T106 20Z',bcol); s.path('M-88 28v.1M82 -8v.1',stroke='#ffffff',sw=42)
M=[(symbol(mini,a,b),symbol(mini_front,a,b)) for a,b,m in cols]
prev=None
layout=[]
for i,k in enumerate(KS):
    g=GAP*k; best=(-1,0)
    def bump(xs):                                          # white gloves of this row against the white hats in front
        if i!=1: return 0
        n=0
        for x in xs:
            for gx,gy in ((x-88*k,YH+(YF-YH)*k+28*k),(x+grip(*KN)[0]*k,YH+(YF-YH)*k+grip(*KN)[1]*k)):
                d=min(math.hypot(gx-hx-a*1.25,gy-(YF-62+b*1.25))-r*1.25 for hx,_ in prev for a,b,r in ((-44,-156,34),(44,-156,34),(0,-172,42)))
                n+=max(0,1-abs(d)/(21*k+5))
        return n
    for o in ([0] if i==0 else [q/40 for q in range(40)]):
        xs=[VX+(n+o)*g for n in range(int(-640/g)-1,int(560/g)+2)]; v=0
        for x in xs:
            lo,hi=x-60*k,x+60*k; hid=sum(max(0,min(hi,h+hw)-max(lo,h-hw)) for h,hw in (prev or [])); v+=max(0,1-hid/(hi-lo))**1.5
        v=v/len(xs)-.09*bump(xs)
        if v>best[0]+1e-6: best=(v,o)
    xs=[(n,VX+(n+best[1])*g) for n in range(int(-640/g)-1,int(560/g)+2)]; prev=[(x,78*k) for _,x in xs]; layout.append((k,xs))
front=[3,0,1]
for i in reversed(range(len(KS))):
    k,xs=layout[i]; Y=YH+(YF-YH)*k; Yf=Y+75*k; hc=150*k; xs=[(n,x) for n,x in xs if ex(Y)-GAP*k*.7<x<1600+GAP*k*.7 and (i or x>700)]
    pick=lambda n:S[front[(n+1)%3]] if i==0 else (S if k>.3 else D if k>.07 else M)[(n+i*2+(i>2))%4]
    xs.sort(key=lambda q:(pick(q[0])[0],q[0]))              # same colors one after another: the PDF compresses far better
    if i: s.rect(500,Yf+hc-1,1104,16*k+1,NIGHT,opacity=.28)
    for n,x in xs: use(pick(n)[0],x,Y,k)
    s.rect(500,Y,1104,Yf-Y+1,GOLD); s.rect(500,Yf-6*k,1104,7*k+.5,GOLD2); s.rect(500,Yf,1104,hc if i else 200,'#d8503f' if i else '#45248a'); s.rect(500,Yf,1104,10*k,'#a5323f' if i else '#331a68')
    if i in (1,2):                                          # cabinet doors with little gold knobs
        for n,x in xs:
            for q in (-.25,.25):
                w=GAP*k*.42; dx=x+q*GAP*k-w/2; s.rect(dx,Yf+24*k,w,hc-40*k,'none',r=8*k,stroke='#bd4133',sw=round(6*k,1)); s.circle(dx+(w-20*k if q<0 else 20*k),Yf+70*k,8*k,GOLD)
    for n,x in xs: use(pick(n)[1],x,Y,k)
    if i>1: s.rect(500,YH-6,1104,Yf+hc-YH+20*k+6,HAZE,opacity=.13)
s.raw('</g>')

# ------------------------------------------------------------ LEFT: one great chef
cl=s.clip(f'<path d="M-2 -2H{TX}L{BX} 1002H-2Z"/>'); s.raw(f'<g clip-path="{cl}">')
s.rect(-2,-2,700,1004,s.grad('#086a79','#0e97a5'))
for j in range(8):
    for i in range(7): s.rect(-70+i*116+(58 if j%2 else 0),6+j*66,108,58,'#ffffff',r=7,opacity=f'{.06+.05*R.random():.2f}')
# two shelves: she can cook anything
for yy,dish,sz in ((128,'birthday-cake',104),(284,'sushi',108)):
    s.rect(478,yy+9,170,15,NIGHT,r=5,opacity=.25); s.prop(dish,546,yy-sz*.44+1,sz); s.rect(472,yy,180,16,'#b06a3b',r=5); s.rect(472,yy,180,5,'#d99a62',r=3)
# mountain of carrots, lit from the left
TONE=('#ffa23c','#ff8b24','#ff7b17','#f26a10')
SY=[symbol(carrot,q) for q in TONE]; SN=[symbol(carrot,q,leaf=False) for q in TONE]                    # see-through shadow: for the outline
HY=[symbol(carrot,q,shadow='solid') for q in TONE]; HN=[symbol(carrot,q,leaf=False,shadow='solid') for q in TONE]  # inside the heap
P=[(-20,440),(26,340),(76,232),(124,150),(170,172),(236,226),(300,276),(380,326),(470,368),(560,404),(700,452)]
def top(x):
    if x<=P[0][0]: return P[0][1]
    for (a,b),(c_,d) in zip(P,P[1:]):
        if a<=x<=c_: u=(x-a)/(c_-a); u=u*u*(3-2*u)*.5+u*.5; return b+(d-b)*u
    return P[-1][1]
def slope(x): return math.degrees(math.atan2(top(x+30)-top(x-30),60))
s.poly([(x,top(x)+44) for x in range(-10,690,8)]+[(690,900),(-10,900)],'#a83510')
size=lambda y: .82+.92*max(0,min(1,(y-150)/560))          # small and far at the summit, big and near at the counter
use(SY[1],121,124,.98,rot=-82,flip=True)                    # the summit carrot stands up and wobbles
s.path('M84 40Q72 58 74 82M64 52Q54 66 56 82M170 40Q182 58 180 82M190 52Q200 66 198 82',stroke='#ffffff',sw=6,opacity=.9)
for x in (108,92,78,62,44,24,4,-14,150,182,214,392,430,474,520,566,612):
    yy=top(x)+20; k=size(yy); use((SN if x%4 else SY)[0 if x<200 else 2],x+(10 if x<120 else -6),yy,k,rot=max(-48,min(34,slope(x)))+R.uniform(-9,9),flip=x<120 and x%3>0)
y=168; j=0
while y<850:
    k=size(y); step=74*k; x=-50+(step/2 if j%2 else 0)
    while x<665:
        X,Y=x+R.uniform(-9,9)*k,y+R.uniform(-5,5)*k; d=Y-top(X)
        if d>9*k and X<ex(Y)+70:
            tilt=max(-30,min(30,slope(max(0,min(640,X)))))*max(.1,.9-d/300)+R.uniform(-21,21)
            tone=min(3,max(0,int(R.choice((0,0,1,1,2,2,3))*.8+(X/330 if X>330 else 0)+R.uniform(-.3,.4))))
            use(((SY if d<34*k else HY) if R.random()<(.6 if d<34*k else .3) else (SN if d<34*k else HN))[tone],X,Y,k*R.uniform(.94,1.06),rot=tilt,flip=R.random()<.5)
        x+=step
    y+=27*k; j+=1
use(SY[0],40,200,.86,rot=-53,flip=True); s.path('M24 156L35 141M41 134L52 119',stroke='#ffffff',sw=6,opacity=.9)     # and one tumbles down

def star(x,y,r,col):
    s.poly([(x+(r if i%2==0 else r*.46)*math.cos(-math.pi/2+i*math.pi/5),y+(r if i%2==0 else r*.46)*math.sin(-math.pi/2+i*math.pi/5)) for i in range(10)],col,col,r*.16)
SKIN1,HAIR='#9c5f3c','#2a1526'; SD=mix(SKIN1,'#4a1426',.32)
def chef():
    s.circle(70,-268,33,HAIR); s.path('M54 -286q20 -8 32 8',stroke=lighten(HAIR,.22),sw=5)
    s.path('M-134 20L-140 -150Q-140 -212 -78 -230L-34 -246H34L78 -230Q140 -212 140 -150L134 20Z','#ffffff'); s.path('M84 -128Q118 -132 139 -110L134 20H88Q98 -60 84 -128Z',LAV)
    s.path('M-30 -290H30V-238Q0 -206 -30 -238Z',SD)
    s.path('M-66 -176L-44 -240M66 -176L44 -240',stroke=darken(c.d,.12),sw=17,cap='butt')
    s.path('M-76 -178Q0 -166 76 -178L88 -70Q122 -40 128 20H-128Q-122 -40 -88 -70Z',c.d); s.path('M52 -175L76 -178L88 -70Q122 -40 128 20H76Q82 -90 52 -175Z',darken(c.d,.24)); s.path('M-70 -170Q0 -158 70 -170',stroke=lighten(c.d,.35),sw=6)
    star(-2,-122,29,'#e0a400'); star(-4,-125,27,'#ffd000')
    s.path('M-54 -254Q0 -226 54 -254L50 -222Q0 -192 -50 -222Z','#ffd000'); s.path('M20 -238Q40 -244 54 -254L50 -222Q30 -208 8 -207Z','#e0a400'); s.path('M-8 -212L-32 -172L-4 -180L4 -204Z','#ffd000'); s.path('M6 -212L36 -176L8 -180L-2 -204Z','#e0a400'); s.circle(0,-211,13,'#ffdf4d')
    with s.at(0,-262,1,3):
        s.circle(-73,-62,17,SD); s.circle(74,-62,17,SD); s.circle(-75,-36,8,'#ffd000'); s.circle(76,-36,8,'#ffd000')
        s.path('M-76 -132C-82 -92 -80 -74 -72 -62L-64 -132ZM76 -132C82 -92 80 -74 72 -62L64 -132Z',HAIR)
        s.path('M-70 -138C-78 -48 -58 4 0 8C58 4 78 -48 70 -138Z',SKIN1); s.path('M44 -138C52 -50 38 -8 -8 7.5Q-4 8 0 8C58 4 78 -48 70 -138Z',SD,opacity=.55)
        s.path('M-63 -92Q-63 -70 -58 -50',stroke=mix(SKIN1,'#ffb072',.42),sw=7)
        for x in (-27,29):
            s.ellipse(x,-62,14,16,'#ffffff'); s.circle(x-3,-56,9,NIGHT); s.circle(x-6,-60,3,'#ffffff'); s.path(f'M{x-16} -64Q{x} -86 {x+16} -64',stroke=HAIR,sw=6)
        s.path('M-46 -90Q-30 -101 -13 -93M14 -100Q32 -112 48 -98',stroke=HAIR,sw=8); s.path('M-2 -52Q-13 -34 3 -32',stroke=SD,sw=6)
        s.path('M-24 -16Q2 10 30 -20Q4 -10 -24 -16Z','#ffffff',stroke='#6b1f2c',sw=5); s.ellipse(-46,-32,12,8,'#f0644a',opacity=.55); s.ellipse(48,-32,12,8,'#f0644a',opacity=.55)
        s.path('M-72 -152L-88 -284C-124 -306 -108 -362 -66 -356C-56 -394 -8 -400 8 -370C34 -402 90 -388 88 -348C120 -336 118 -292 88 -282L72 -152Q0 -132 -72 -152Z','#ffffff')
        s.path('M34 -144L47 -280C35 -314 59 -336 88 -348C120 -336 118 -292 88 -282L72 -152Q54 -146 34 -144Z',LAV)
        s.path('M-46 -150L-56 -274M-14 -150L-19 -288M20 -150L24 -288M50 -150L60 -274',stroke=LAV2,sw=6); s.path('M-81 -336Q-75 -352 -59 -350',stroke=LAV,sw=6)
        s.path('M-75 -166Q0 -146 75 -166L74 -124Q0 -102 -74 -124Z','#ffffff'); s.path('M30 -153Q54 -158 75 -166L74 -136Q52 -130 28 -127Z',LAV); s.path('M-74.500 -139Q0 -117 74.500 -139L74 -124Q0 -102 -74 -124Z',LAV2)
def chef_arms(KC):
    gx,gy=grip(*KC)
    s.path('M-182 -84Q-172 -8 -104 16',stroke=SKIN1,sw=42); s.path('M-188 -54Q-180 -18 -146 0',stroke=mix(SKIN1,'#ffb072',.38),sw=7); s.path('M-113 -169Q-177 -143 -184 -96',stroke='#ffffff',sw=66); s.path('M-140 -146Q-158 -126 -152 -92L-168 -92Q-176 -122 -140 -146Z',LAV)
    s.path('M-216 -92Q-184 -72 -150 -86',stroke='#ffffff',sw=28); s.path('M-214 -80Q-184 -60 -150 -74',stroke=LAV2,sw=8)
    s.path(f'M196 -84Q206 -44 {f1(gx+6)} {f1(gy+4)}',stroke=SD,sw=42); s.path('M113 -169Q187 -149 196 -96',stroke='#ffffff',sw=66); s.path('M150 -188Q221 -166 229 -98L192 -92Q190 -146 150 -188Z',LAV)
    s.path('M162 -92Q196 -74 230 -92',stroke='#ffffff',sw=28); s.path('M164 -80Q196 -62 228 -80',stroke=LAV2,sw=8)
s.prop('rabbit-face',46,716,118)
CX,CY=308,775
with s.at(CX,CY): chef()
s.rect(-2,CY,700,75,GOLD); s.rect(-2,CY+69,700,8,GOLD2); s.rect(-2,CY+75,700,240,'#0a4f5c'); s.rect(-2,CY+75,700,10,'#073843')
use(SY[1],40,750,.66,rot=-6,flip=True); s.ellipse(46,732,6,4.5,'#d81e5b'); s.ellipse(20,777,15,11,'#cdc4d6'); s.ellipse(68,777,15,11,'#b9aec6')
s.path('M222 446C212 430 220 418 230 404C238 420 244 432 236 445Q229 453 222 446Z','#8be0ff'); s.path('M226 436Q223 428 228 420',stroke='#ffffff',sw=4)      # one drop of sweat
with s.at(CX,CY-9):
    cutting_board(-168,112,12,58)
    for a,b in ((84,30),(62,36),(40,42)): slice_(a,b,21,.8,rot=-8)
    s.raw('<g transform="translate(-54 34) scale(1.7)">'); carrot(cut=True); s.raw('</g>')
    KC=(-18,52,.82,-38); chef_arms(KC); knife(*KC); gx,gy=grip(*KC)
    # hands
    s.ellipse(-104,14,27,24,SKIN1)
    for q in range(4): s.path(f'M{-104+q*13} {4+q*1.5}q10 8 6 24',stroke=SKIN1 if q%2==0 else mix(SKIN1,SD,.35),sw=14)
    with s.at(gx,gy,1,-38):
        s.rect(-28,-20,56,42,SD,r=18)
        for q in range(4): s.rect(-27+q*14,-20,13,36,SKIN1,r=6.5)
    bowl(172,70,92,'#ff7ab8',few=True)
s.raw('</g>')
s.line(TX,-10,BX,1010,'#fff6ea',16)

# ------------------------------------------------------------ words, painted on the two counters
s.label(270,903,'CPU: one chef',size=60,color='#ffffff',weight=800); s.label(270,953,'one carrot at a time',size=36,color='#ffd000',weight=700)
s.label(1080,903,'GPU: thousands of helpers',size=60,color='#ffffff',weight=800); s.label(1080,953,'all at the same time',size=36,color='#ffd000',weight=700)
s.save('/home/user/sky-book/art/primer-gpu.svg')
