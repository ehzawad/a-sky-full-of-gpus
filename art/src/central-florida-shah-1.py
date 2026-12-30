import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# ================================================================== the quilt as a surface: u = 0..16 columns, v = 0..9 rows -> canvas
KEY='central-florida-shah-1'
s=Scene(KEY,'firefly',title='A quilt of 101 actions',desc='In a quilt workshop hangs a giant patchwork quilt with 101 patches, each showing people doing one thing. Border colors mark five kinds of action. Chip, a small GPU, stands on a spool of thread and sews on the last patch with a huge needle.')
c=s.c
TYPE={'sport':'#ff8a3d','thing':'#ff5c8a','body':'#6fd0ff','music':'#ffd23f','pair':'#a184ff'}
INK='#072a2f'
XL,XR,YH,KP=46,1252,430,.11
def Q3(u,v):
    a=1-u/16; k=1+KP*a; x=XR-(XR-XL)*(1+KP)*a/k; y=YH+(-338+720*v/9)/k
    w=v/9; y+=8*w*w*math.sin(2*math.pi*(u-.6)/3.7)+5*(1-w)**3*math.sin(math.pi*u/2)**2; x+=3.5*w*math.sin(2*math.pi*(u-.2)/3.7)
    return x,y
def curve(pts): return 'M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in pts)
def quad(u0,v0,u1,v1,n=1):
    P=[Q3(u0+(u1-u0)*i/n,v0) for i in range(n)]+[Q3(u1,v0+(v1-v0)*i/n) for i in range(n)]+[Q3(u1-(u1-u0)*i/n,v1) for i in range(n)]+[Q3(u0,v1-(v1-v0)*i/n) for i in range(n)]
    return curve(P)+'Z'
# ================================================================== the 96 small patches: tiny figures, one real UCF101 action each
# every scene lives in a 100 x 100 box; O collects its svg
OR,PK,LB,YE,VI='#ff8a3d','#ff5c8a','#7fd8ff','#ffd23f','#9a7bff'
RE,BL,GR,TE,PU,NV,WH,CR,BK,GY,BR='#e8394f','#3f7cf0','#2fae6a','#14998f','#7d4fe0','#27367d','#ffffff','#fff6dc','#1d1238','#9aa3ba','#a8622f'
S1,S2,S3,S4,S5='#5c3a26','#8d5a3b','#c68642','#e0a47c','#f1c19b'
H1,H2,H3,H4,H5,H6='#1d1238','#3a2018','#7a3f22','#e0a03a','#c2472c','#c9c4da'
WOOD,GRASS,SAND,WATER,ICE,SKY_,DUSK='#d9924f','#5dbb68','#f3d28a','#2596c4','#d9f2ff','#aee3ff','#ffd49a'
O=[]
def xy(p): return f'{f1(p[0])} {f1(p[1])}'
def R(x,y,w,h,c,r=0,rot=0,cx=None,cy=None): O.append(f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{f1(h)}"'+(f' rx="{f1(r)}"' if r else '')+f' fill="{c}"'+(f' transform="rotate({f1(rot)} {f1(x+w/2 if cx is None else cx)} {f1(y+h/2 if cy is None else cy)})"' if rot else '')+'/>')
def C(x,y,r,c): O.append(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}" fill="{c}"/>')
def E(x,y,a,b,c,rot=0): O.append(f'<ellipse cx="{f1(x)}" cy="{f1(y)}" rx="{f1(a)}" ry="{f1(b)}" fill="{c}"'+(f' transform="rotate({f1(rot)} {f1(x)} {f1(y)})"' if rot else '')+'/>')
def F(d,c): O.append(f'<path d="{d}" fill="{c}"/>')
def T(c,w,d,cap=''): O.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{f1(w)}"'+(f' stroke-linecap="{cap}"' if cap else '')+'/>')
def L(c,w,*p): T(c,w,'M'+'L'.join(map(xy,p)))
def Q(c,*p): F('M'+'L'.join(map(xy,p))+'Z',c)
def ring(x,y,r,c,w): O.append(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(r)}" fill="none" stroke="{c}" stroke-width="{f1(w)}"/>')
def lerp(a,b,t): return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
def along(a,b,c_,t):
    """the point a share t along the bent line a-b-c, and the line up to it"""
    u,v=math.dist(a,b),math.dist(b,c_); q=(u+v)*t
    return [a,lerp(a,b,q/u)] if q<=u else [a,b,lerp(b,c_,(q-u)/(v or 1))]
def dim(c_,t=.2): return mix(c_,'#1b0f3b',t)
RICH=[0]
def LL(c_,w,*p):
    """a limb: flat in the small patches, with a shaded lower right side in the big ones"""
    if not RICH[0]: return L(c_,w,*p)
    L(dim(c_,.24),w,*p); q=w*.1; L(c_,w*.78,*[(a-q,b-q) for a,b in p])
HAIR={
 'short':'M-10.8 3C-13 -15 11 -16 10.6 -3.5C5 -7 -1 -6 -4.5 -2C-5 2 -7 5 -10.8 3Z',
 'front':'M-10.9 1C-13 -16 13 -16 10.9 1C9 -3 7 -5.5 4 -6.5C0 -4.5 -5 -5 -7.5 -5.5C-9 -4 -10 -2 -10.9 1Z',
 'back':'M-10.9 4C-13 -16 13 -16 10.9 4C8 11 -8 11 -10.9 4Z'}
def head(x,y,s,h,hs='short',d=1,tilt=0,r=10.4,hc=None,eye=1,front=0):
    """one head, looking right (d=1) or left (d=-1); front=1 looks at us"""
    k=r/10.4; hd=dim(h,.3); hc=hc or RE
    O.append(f'<g transform="translate({f1(x)} {f1(y)})'+(f' rotate({f1(tilt)})' if tilt else '')+(f' scale({f1(k*d) if abs(k-round(k,1))<.01 else "%.2f"%(k*d)} {f1(k) if abs(k-round(k,1))<.01 else "%.2f"%k})' if (d!=1 or abs(k-1)>.01) else '')+'">')
    if hs=='long': F('M-10 -5C-16 4 -14 16 -15 21C-9 24 -2 22 0 17V-6Z' if not front else 'M-10 -6C-16 6 -14 16 -15 20C-9 23 -5 20 -4 14H4C5 20 9 23 15 20C14 16 16 6 10 -6Z',h)
    if hs=='pony': F('M-8 -5C-20 -7 -22 6 -18 15C-13 12 -12 4 -8 2Z',h)
    if hs=='bun': C(-7 if not front else 0,-11.5,5.2,h)
    if hs=='afro': C(-1,-3.5,13.6,h)
    if hs=='puffs': C(-11,-6,6,h); C(11 if front else -4,-6 if front else -11,6,h)
    C(0,0,10.4,s)
    if hs in ('short','long','pony','bun','puffs'): F(HAIR['front' if front else 'short'],h)
    if hs=='afro': F('M-11 2C-13 -14 12 -15 10.6 -3C6 -7 -2 -7 -6 -3Z',h)
    if hs=='back': F(HAIR['back'],h)
    if hs=='bald': F('M-10.6 2C-11 -3 -9 -6 -8 -6C-8 -2 -7 1 -8 5Z',h)
    if hs=='cap': F('M-10.8 -1C-12 -15 12 -15 10.8 -3.5Z',hc); F('M6 -7Q17 -7 18.5 -3Q12 -1.5 6 -3Z',dim(hc,.25)); F('M-10.8 -1C-11 3 -9 6 -8 6L-6 -2Z',h)
    if hs=='helm': F('M-11.6 2C-14 -17 14 -17 11.6 -3.5L-3 -2.5Q-5 3 -11.6 2Z',hc); T(lighten(hc,.5),2,'M-6 -8.5Q-3 -11 1 -11.5')
    if hs=='swim': F('M-10.8 1C-12 -15 12 -15 10.6 -4Q0 -6 -10.8 1Z',hc); T(BK,3,'M-4 -2.5L9.5 -3')
    if hs=='top': F(HAIR['short'],h); E(-4,-12,4.4,3,h)
    if hs=='chef': F(HAIR['short'],h); F('M-9 -7V-15A6 6 0 0 1 -6 -22A8 8 0 0 1 8 -22A6 6 0 0 1 10 -14V-7Z',WH); R(-9.5,-9.5,20,4.5,'#d8dcef',1.5)
    if hs=='brim': F(HAIR['short'],h); E(0,-6.5,16,3.4,hc); F('M-8.5 -7C-9 -18 9 -18 8.5 -7Z',hc)
    if hs=='shako': F(HAIR['short'],h); R(-9,-22,18.5,16,hc,2); R(-10,-8.5,22,3.6,BK,1.6); C(0,-15,3,YE); F('M-3 -22Q0 -32 4 -22Z',WH)
    if eye and front: C(-3.7,1.2,1.5,BK); C(3.7,1.2,1.5,BK); T(BK,1.4,'M-3 5.2Q0 7.6 3 5.2')
    elif eye: C(4.6,.4,1.55,BK); T(BK,1.4,'M4 5.6Q6.5 6.6 8 4.4')
    if RICH[0] and eye:
        if front: E(-6.4,4.6,2.4,1.6,'#ff7f9a'); E(6.4,4.6,2.4,1.6,'#ff7f9a'); T(hd,1.3,'M-6 -2.6q2.2 -1.6 4 -.6M2 -3.2q2.2 -1 4 .6')
        else: E(-.2,5,2.3,1.7,'#ff7f9a'); C(-3.4,1.8,2.7,s); T(dim(s,.25),1.1,'M-4.4 2.4q.4 -2.4 2.2 -2'); T(hd,1.3,'M2.4 -3.6q2 -1.6 4 -.6')
        if hs in ('short','long','pony','bun'): T(lighten(h,.3),1.7,'M-6.6 -6.4Q-3.4 -10 1 -10.2')
    O.append('</g>')
def man(hd,n,hp,a1=None,a2=None,l1=None,l2=None,t=RE,p=NV,s=S4,h=H2,hs='short',d=1,tilt=0,shoe=BK,slv=.45,leg='long',sh=0,hw=0,tw=15.5,aw=6.4,lw=7.8,toe=90,front=0,hc=None,eye=1,r=10.4,glove=None,far=.16):
    """hd head, n neck, hp hip; arms and legs are (joint, end). a1/l1 are on the far side. sh, hw = half widths of shoulders and hips (front view)"""
    S=lerp(n,hp,.1)
    def arm(a,q,o):
        if not a: return
        A=(S[0]+q*sh,S[1]); c1,c2=(dim(s,far),dim(t,far)) if o else (s,t)
        L(c1,aw,A,*a);
        if slv: L(c2,aw+2,*along(A,*a,slv))
        if glove: C(*a[1],aw*.95,dim(glove,far) if o else glove)
    def lg(a,q,o):
        if not a: return
        A=(hp[0]+q*hw,hp[1]); c1,c2,c3=(dim(s,far),dim(p,far),shoe and dim(shoe,far)) if o else (s,p,shoe)
        k,f=a; an=math.atan2(f[1]-k[1],f[0]-k[0])-math.radians(toe)*d; tip=(f[0]+5.5*math.cos(an),f[1]+5.5*math.sin(an))
        if leg!='long': LL(c1,lw-1,A,k,f)
        if leg=='long': LL(c2,lw,A,k,f)
        if leg=='shorts': LL(c2,lw+1.5,*along(A,k,f,.38))
        L(c3 if shoe else c1,lw-1.6 if shoe else lw-2.4,f,tip)
    arm(a1,-1,not front); lg(l1,-1,not front)
    if leg in ('shorts','long'): L(p,13.4 if sh else tw-1.6,(hp[0]-hw*.7,hp[1]),(hp[0]+hw*.7,hp[1]))
    lg(l2,1,0); e=lerp(n,hp,.8) if leg in ('shorts','long') else hp
    if sh: w=max(hw,sh*.62); O.append(f'<path d="M{xy((n[0]-sh,n[1]+3))}L{xy((n[0]+sh,n[1]+3))}L{xy((e[0]+w,e[1]))}L{xy((e[0]-w,e[1]))}Z" fill="{t}" stroke="{t}" stroke-width="7"/>')
    else: LL(t,tw,lerp(n,hp,.16),e)
    L(dim(s,.1),6.4,lerp(n,hp,.1),lerp(n,hd,.6)); head(*hd,s,h,hs,d,tilt,r,hc,eye,front); arm(a2,1,0)
BW=[100]
def bg(wall,floor=None,y=78):
    R(0,0,BW[0],100,wall)
    if floor: R(0,y,BW[0],100-y,floor)
def cloud(x,y,k=1,c_=WH): F(f'M{f1(x-12*k)} {f1(y)}a{f1(5*k)} {f1(5*k)} 0 0 1 {f1(3*k)} {f1(-9*k)}a{f1(8*k)} {f1(8*k)} 0 0 1 {f1(14*k)} 0a{f1(5*k)} {f1(5*k)} 0 0 1 {f1(5*k)} {f1(9*k)}Z',c_)
def tree(x,y,h,c_='#2f8f55'): R(x-1.6,y-h*.35,3.2,h*.35,'#7a4a2a'); C(x,y-h*.62,h*.36,c_)
def shade(x,y,w=16,c_='#1b0f3b'): O.append(f'<ellipse cx="{f1(x)}" cy="{f1(y)}" rx="{f1(w)}" ry="3" fill="{c_}" opacity=".22"/>')
def crowd(y0,y1,cols=('#3c4a8c','#5a3f86','#2f6a8a')):
    k=0
    for j,y in enumerate(range(int(y0),int(y1),8)):
        for i in range(12): k+=1; C(4+i*8.6+(4 if j%2 else 0),y,3.4,cols[(i*5+j*3)%len(cols)])
def ball(x,y,r=6.5): C(x,y,r,'#f0762a'); T(BK,1.1,f'M{f1(x-r)} {f1(y)}H{f1(x+r)}M{f1(x)} {f1(y-r)}V{f1(y+r)}')
def soccer(x,y,r=5): C(x,y,r,WH); C(x,y,r*.42,BK); C(x-r*.75,y-r*.3,r*.2,BK); C(x+r*.6,y-r*.55,r*.2,BK); C(x+r*.4,y+r*.75,r*.2,BK)
def plate(x,y,c_=RE): R(x-3,y-12,6,24,c_,2); R(x+3 if x<50 else x-6.6,y-8.5,3.6,17,dim(c_,.35),1.5)
def foam(y,seed=0,c_=WH):
    r=random.Random(seed); d=''
    for i in range(5): x=6+i*20+r.uniform(-5,5); z=r.uniform(6,11); d+=f'M{f1(x-z)} {f1(y+r.uniform(-4,5))}q{f1(z/2)} -4 {f1(z)} 0t{f1(z)} 0'
    T(c_,2.4,d)
def horse(x,y,k,c_,mane,run=1,d=1):
    """a horse seen from the side; x,y = middle of the back"""
    c2=dim(c_,.22); O.append(f'<g transform="translate({f1(x)} {f1(y)}) scale({f1(k*d)} {f1(k)})">')
    if run:
        L(c2,6,(-17,12),(-30,19),(-39,30)); L(c2,5.5,(17,12),(32,18),(43,13)); L(mane,5,(-24,2),(-36,1),(-44,7))
    else:
        L(c2,6,(-16,12),(-20,26),(-17,41)); L(c2,5.5,(15,12),(20,24),(14,36)); L(mane,5,(-24,3),(-31,12),(-30,26))
    F('M-25 4C-26 -5 -12 -4 0 -2C10 -3 14 -6 21 -17L29 -25L31 -31L35 -26C40 -20 45 -15 46 -11C46 -6 41 -5 38 -8L31 -10C29 -2 27 10 20 15C8 18 -10 15 -19 17C-25 15 -26 10 -25 4Z',c_)
    if run: L(c_,6.4,(-19,11),(-24,22),(-36,24)); L(c_,6,(18,11),(26,24),(38,25))
    else: L(c_,6.4,(-20,11),(-25,26),(-26,41)); L(c_,6,(17,11),(16,26),(18,41))
    T(mane,5,'M14 -10C18 -18 22 -24 29 -27'); C(37,-19,1.6,BK); O.append('</g>')
SC={}
def scene(name):
    def deco(f): SC[name]=f; return f
    return deco
# ------------------------------------------------------------------ sports (49, surfing is a big patch)
@scene('archery')
def _():
    bg(SKY_,GRASS,74); tree(10,76,30); tree(66,75,22,'#3f9f5a'); L(BR,3,(84,54),(76,88)); L(BR,3,(84,54),(92,88))
    for r_,q in ((15,WH),(11,RE),(7,WH),(3.2,RE)): C(84,46,r_,q)
    shade(32,89); man((32,27),(33,40),(32,61),((46,41),(59,41)),((17,38),(34,41)),((40,74),(42,88)),((26,74),(22,88)),t=PU,p=NV,s=S5,h=H5,hs='pony')
    T(BR,3.4,'M54 17Q73 41 54 65'); L(WH,1.2,(54,17),(35,41),(54,65)); L(BK,1.8,(35,41),(71,41))
@scene('balance beam')
def _():
    bg('#e4d8ff','#7fa8f5',84); R(0,14,100,8,'#d3c2fb'); R(4,70,92,8,BR,2); R(4,70,92,3,'#d9924f',1); L(GY,4,(20,78),(20,94)); L(GY,4,(80,78),(80,94))
    man((44,18),(44,30),(44,49),((31,29),(18,24)),((57,29),(70,24)),((60,45),(80,38)),((44,60),(44,68)),t=PK,p=PK,s=S2,h=H1,hs='bun',shoe=None,leg='bare',sh=5,hw=3,front=1,slv=.0,toe=15)
@scene('baseball pitch')
def _():
    bg(SKY_,'#d99a5a',78); R(0,62,100,16,GRASS); cloud(80,24,.9); shade(42,90)
    man((46,22),(46,34),(46,55),((60,36),(66,44)),((30,30),(20,20)),((64,52),(66,69)),((43,71),(41,89)),t=RE,p=CR,s=S4,h=H2,hs='cap',hc=RE); C(68,43,6.5,BR); C(17,16,4.4,WH)
@scene('basketball shot')
def _():
    bg('#ffe2c4',WOOD,80); R(84,8,5,30,WH); R(83,8,2,30,GY); L(RE,3.4,(66,32),(84,32)); T(WH,1.6,'M67 34L70 46M74 34V47M82 34L78 46M69 40H80'); shade(34,91)
    man((30,36),(31,48),(31,66),((44,42),(50,25)),((45,50),(45,29)),((37,78),(35,91)),((26,78),(23,91)),t=BL,p=BL,s=S1,h=H1,leg='shorts',shoe=WH,tilt=-14); ball(57,14,8)
@scene('basketball dunk')
def _():
    bg('#27367d',WOOD,86); crowd(8,60); R(86,4,6,32,WH); L(RE,3.6,(66,30),(86,30)); T(WH,1.6,'M67 32L70 44M75 32V45M84 32L80 44M69 38H82')
    man((42,38),(41,50),(33,66),((29,45),(20,36)),((56,37),(64,23)),((22,72),(10,80)),((47,73),(38,86)),t=YE,p=YE,s=S2,h=H1,leg='shorts',shoe=RE); ball(67,17,8)
@scene('bench press')
def _():
    bg('#cdeede','#33457f',82); R(60,10,30,24,'#b4e0cc',2); L(BK,4,(30,70),(30,90)); L(BK,4,(66,70),(66,90)); R(18,65,56,7,RE,3)
    man((22,56),(33,59),(60,60),((38,44),(38,30)),((52,46),(52,30)),((75,60),(78,88)),((73,58),(72,88)),t=CR,p=NV,s=S3,h=H2,tilt=-78,shoe=WH,tw=14); L(GY,3.4,(8,28),(84,28)); plate(12,28,BL); plate(80,28,BL)
@scene('biking')
def _():
    bg(SKY_,'#8f98ad',82); F('M0 58Q30 36 60 56T100 48V82H0Z',GRASS); F('M0 70Q40 56 100 68V84H0Z','#3f9f5a')
    for x in (26,74): ring(x,72,14,BK,3.4); C(x,72,2.4,GY)
    L(RE,3.4,(26,72),(46,73),(64,52),(40,51),(46,73)); L(RE,3.4,(39,50),(26,72)); L(RE,3.4,(61,43),(74,72)); L(BK,3.4,(61,43),(68,42)); L(BK,4.4,(34,48),(44,48))
    man((63,20),(56,31),(39,46),None,((62,43),(67,42)),((52,60),(42,66)),((54,55),(48,76)),t=YE,p=BK,s=S5,h=H3,hs='helm',hc=BL,leg='shorts',shoe=WH,tilt=14)
@scene('billiards')
def _():
    bg('#6b2f55'); F('M30 0H70L78 14H22Z',YE); R(0,18,100,40,'#7f3b66'); man((40,36),(46,46),(66,58),((60,60),(70,66)),None,t=TE,p=NV,s=S4,h=H1,tilt=20)
    Q('#8a4a2a',(6,58),(94,58),(104,96),(-4,96)); Q('#23a066',(12,62),(88,62),(96,90),(4,90))
    for x,y,q in ((62,72,RE),(72,76,YE),(80,70,BL),(70,84,PK),(56,82,VI),(82,82,OR)): C(x,y,4,q); C(x-1.2,y-1.4,1.1,WH)
    L('#f3d9a4',2.8,(78,46),(26,76)); L(S4,6.2,(48,49),(38,58),(44,66)); C(21,79,4,WH)
@scene('bowling')
def _():
    bg('#3d3a86','#e8b26a',70); R(0,12,100,18,'#524fa6'); T('#c98a42',1.6,'M60 100L78 70M100 88L88 70M20 100L68 70')
    for x in (74,82,90): F(f'M{x-3.4} 70C{x-6} 60 {x-2.4} 57 {x-2.4} 52a2.8 2.8 0 0 1 4.8 0C{x+2.4} 57 {x+6} 60 {x+3.4} 70Z',WH); R(x-2.6,54,5.2,2,RE)
    shade(32,91); man((36,29),(37,41),(29,59),((24,44),(12,38)),((47,51),(52,64)),((17,72),(4,84)),((46,67),(43,89)),t=OR,p=BK,s=S5,h=H4); C(56,72,8.6,PK); C(53,69,1.4,BK); C(56.4,67.6,1.4,BK)
@scene('punching bag')
def _():
    bg('#c2465a','#6b2546',82); L(GY,2.6,(78,0),(78,16)); R(66,16,24,50,'#2f2350',9); R(70,20,4,34,'#5a4a8a',2); shade(28,92)
    man((28,28),(30,41),(28,61),((44,50),(43,36)),((46,41),(60,38)),((38,74),(42,90)),((20,74),(14,90)),t=CR,p=BL,s=S2,h=H1,leg='shorts',shoe=WH,glove=YE,slv=.2,aw=7); C(61,38,6.8,YE)
@scene('speed bag')
def _():
    bg('#2f8f86'); R(0,0,100,10,'#1f6b66'); E(66,13,27,5.4,'#e8a45c'); F('M64 14H68C70 25 79 31 79 41A13 12 0 0 1 53 41C53 31 62 25 64 14Z',RE); T('#ff9aa5',2.8,'M59 39Q60 33 63 29'); T('#bfeee6',2.4,'M86 24Q94 34 89 48M46 26Q41 32 42 40')
    man((27,42),(26,60),(24,110),((44,78),(50,54)),((40,92),(60,64)),t=YE,p=BK,s=S2,h=H1,r=14.5,tw=34,aw=10,slv=.3); C(50,52,7.6,CR); C(61,62,8.2,WH)
@scene('breaststroke')
def _():
    bg('#1f86ba'); R(0,0,100,16,'#8fdcf2'); T(WH,4,'M0 24H100'); O.append('<path d="M4 24H100" fill="none" stroke="#e8394f" stroke-width="4" stroke-dasharray="8 12"/>')
    F('M8 66Q24 40 50 44T92 66Q70 82 50 80T8 66Z','#4fb6dd'); L(S4,9,(41,62),(25,68),(13,56)); L(S4,9,(59,62),(75,68),(87,56)); E(50,66,17,10,S4); head(50,48,S4,H2,'swim',1,0,13,YE,1,1); T(BK,3.4,'M43 47H57'); T(WH,3,'M6 78q8 -6 16 0t16 0M62 80q8 -6 16 0t16 0M34 88q8 -5 16 0t16 0'); C(26,54,2.4,WH); C(74,52,2,WH)
@scene('clean and jerk')
def _():
    bg('#fff0bd',WOOD,84); R(8,34,84,36,'#ffe08a',3); shade(50,92,22)
    man((50,34),(50,46),(50,64),((36,36),(33,18)),((64,36),(67,18)),((37,74),(35,90)),((63,74),(65,90)),t=RE,p=BK,s=S5,h=H1,leg='shorts',shoe=WH,sh=8,hw=5,front=1); L(GY,3.6,(6,16),(94,16)); plate(11,16,GR); plate(89,16,GR)
@scene('cliff diving')
def _():
    bg('#ffbf7a'); C(76,58,13,'#fff0a8'); R(0,70,100,30,WATER); T('#ffe9a0',2.6,'M64 76H90M58 82H84M70 88H94'); Q('#9a5a44',(0,14),(22,18),(27,34),(20,52),(29,74),(24,100),(0,100)); Q('#7a4038',(12,16),(22,18),(27,34),(20,52),(29,74),(24,100),(12,100),(16,60)); E(8,14,14,4,'#5dbb68')
    man((70,43),(62,37),(47,29),((68,26),(76,16)),((56,48),(52,60)),((37,24),(25,20)),((37,26),(24,25)),t=S3,p=RE,s=S3,h=H1,leg='shorts',shoe=None,slv=0,toe=5,tilt=40)
@scene('cricket bowling')
def _():
    bg(SKY_,GRASS,66); F('M20 100L44 66H64L88 100Z','#ecd29a'); L(CR,3,(80,54),(80,82)); L(CR,3,(86,54),(86,82)); L(CR,3,(92,54),(92,82)); L(CR,2.4,(79,53),(93,53)); shade(38,91)
    man((40,31),(40,43),(35,62),((27,49),(19,41)),((49,29),(53,13)),((23,73),(9,80)),((50,68),(55,88)),t=BL,p=BL,s=S2,h=H1,shoe=WH); C(55,8,4.2,RE)
@scene('cricket shot')
def _():
    bg('#ffe9b0',GRASS,68); tree(84,69,28); tree(68,69,20,'#3f9f5a'); [L(CR,2.8,(x,56),(x,84)) for x in (8,14,20)]; shade(42,91)
    R(55,56,9,38,'#f0cf8a',3,-52,59,52); man((42,29),(43,41),(41,61),((54,46),(60,53)),((52,52),(60,54)),((50,73),(52,90)),((36,74),(32,90)),t=GR,p=CR,s=S3,h=H1,hs='helm',hc=NV,shoe=WH,lw=9); C(94,46,3.8,RE); T(WH,2,'M80 58L89 50')
@scene('diving')
def _():
    bg('#bdeaf7','#2aa6d6',78); R(6,34,9,60,GY); R(0,26,40,6,WH,2); R(0,31.6,38,2.6,'#7fb0c8'); T(WH,2.6,'M8 90q5 -4 10 0t10 0t10 0M56 94q5 -4 10 0t10 0t10 0'); cloud(80,20,.8); T(WH,2.4,'M66 82q8 -8 16 0t14 0')
    man((66,48),(60,40),(50,25),((72,48),(80,62)),((68,52),(77,65)),((44,16),(38,6)),((46,14),(41,4)),t=RE,p=RE,s=S4,h=H1,leg='bare',shoe=None,slv=0,toe=5,tilt=60)
@scene('fencing')
def _():
    bg('#2b2566','#8a93b8',84); F('M34 0H66L92 84H8Z','#3f388a'); shade(26,93); shade(76,93)
    for d_,q in ((1,0),(-1,100)):
        X=lambda v:q+d_*v; man((X(22),32),(X(23),44),(X(21),62),((X(12),40),(X(7),30)),((X(35),47),(X(45),42)),((X(12),76),(X(5),91)),((X(36),72),(X(37),91)),t=WH,p='#eef0ff',s=WH,h=WH,hs='x',d=d_,shoe='#cfd4ee',eye=0); F(f'M{X(23)} 23Q{X(35)} 25 {X(33)} 36Q{X(28)} 42 {X(21)} 41Z',GY)
    L('#ffe9a0',1.8,(45,42),(70,33)); L('#ffe9a0',1.8,(55,42),(30,34)); C(45,42,2.8,YE); C(55,42,2.8,YE)
@scene('field hockey')
def _():
    bg('#2fa07a'); R(0,0,100,22,'#1c6f68'); T(WH,3,'M62 64V24H104'); T('#a8e6d4',1.2,'M70 26V62M78 26V62M86 26V62M94 26V62M62 34H100M62 44H100M62 54H100'); T(WH,2.4,'M0 94H100'); shade(30,90)
    man((36,34),(35,46),(25,61),((44,58),(47,68)),((40,60),(45,72)),((14,72),(8,88)),((36,72),(33,89)),t=OR,p=WH,s=S4,h=H4,hs='pony',leg='shorts',shoe=BK,tilt=18); T('#f3d28a',4,'M43 62L56 87Q60 91 64 86'); C(72,87,4,WH)
@scene('floor gymnastics')
def _():
    bg('#ffd6e0','#3f7cf0',78); R(0,64,100,14,'#7fb0ff'); shade(50,90,28); T(OR,3,'M66 14Q84 4 88 18T74 30T90 38')
    man((50,22),(50,33),(50,50),((38,24),(29,13)),((61,24),(68,13)),((30,53),(9,49)),((70,53),(91,49)),t=VI,p=VI,s=S1,h=H1,hs='bun',leg='bare',shoe=None,slv=.3,sh=5,hw=2,front=1,toe=5)
@scene('frisbee catch')
def _():
    bg(SKY_,GRASS,74); cloud(24,20,.9); tree(90,75,32); shade(34,92)
    man((44,34),(43,46),(35,62),((29,48),(18,54)),((57,37),(68,24)),((22,68),(9,74)),((46,74),(37,86)),t=GR,p=CR,s=S5,h=H5,leg='shorts',shoe=RE); E(75,18,13,4.6,PK,-14); E(74,16.8,8,2.2,'#ffb0c6',-14); T(WH,2,'M88 28L96 24M86 34L94 32')
@scene('front crawl')
def _():
    bg('#1f86ba'); R(0,0,100,20,'#7fd3ee'); T(WH,2.6,'M8 34q6 -4 12 0t12 0M70 26q6 -4 12 0t12 0'); L(S5,12,(48,60),(8,66)); L(RE,12,(24,64),(14,65)); head(62,54,S5,H2,'swim',1,20,12,RE); L(S5,9,(46,58),(56,33),(80,45)); F('M0 66q10 -6 20 0t20 0t20 0t20 0t24 0V100H0Z','#3fa9d6'); T(WH,3,'M66 72q6 -6 12 0t12 0M6 78q6 -5 12 0t12 0M40 86q6 -5 12 0t12 0'); C(84,52,2.4,WH); C(88,44,2,WH); C(76,56,2.6,WH)
@scene('golf swing')
def _():
    bg('#c8f0ff',GRASS,64); F('M0 66Q30 52 62 64T100 60V70H0Z','#3f9f5a'); E(82,74,13,3.6,'#8fe08a'); L(WH,2.4,(84,38),(84,74)); Q(RE,(84,38),(98,43),(84,49)); shade(38,92)
    L(GY,2.6,(56,22),(24,10)); L(GY,5.4,(24,10),(18,14)); man((35,33),(36,45),(38,64),((52,40),(56,24)),((50,46),(57,27)),((32,77),(30,91)),((46,76),(48,91)),t=PK,p=CR,s=S3,h=H2,hs='cap',hc=NV,shoe=BK); C(64,90,2.8,WH)
@scene('hammer throw')
def _():
    bg('#ffe0a8',GRASS,76); T('#d9b06a',1.6,'M6 0V76M20 0V76M34 0V76M48 0V76M62 0V76M76 0V76M90 0V76M0 18H100M0 36H100M0 54H100'); E(40,91,30,6,'#d9a86a')
    T(WH,3,'M22 16Q56 -4 86 14'); man((36,31),(38,43),(40,63),((54,43),(67,38)),((52,48),(67,40)),((32,76),(24,89)),((52,74),(54,89)),t=RE,p=NV,s=S4,h=H1,leg='shorts',shoe=WH); L(BK,1.8,(67,39),(86,29)); C(89,27,7,BK); C(87,25,1.8,GY)
@scene('high jump')
def _():
    bg('#ffcf9a','#e0684a',86); R(40,66,62,24,'#3f7cf0',4); R(40,66,62,7,'#7fb0ff',3); L(GY,3.4,(24,46),(24,94)); L(GY,3.4,(92,46),(92,94)); L(WH,3.2,(22,47),(94,47))
    man((80,34),(72,30),(54,33),((80,22),(90,18)),((76,40),(86,44)),((42,40),(33,57)),((41,38),(29,52)),t=TE,p=TE,s=S2,h=H1,hs='bun',leg='bare',shoe=WH,slv=0,tilt=-62)
@scene('horse race')
def _():
    bg('#a5dcf5','#4fae5d',62); T(WH,3,'M0 60H100M12 60V72M42 60V72M72 60V72'); horse(66,50,.62,'#e6c08a',CR); horse(44,66,.86,'#8a4a2a',H1); man((52,30),(46,38),(33,48),None,((52,48),(60,50)),None,((45,56),(36,64)),t=PK,p=WH,s=S5,h=H2,hs='helm',hc=PK,shoe=BK,tilt=16,r=9); T('#fff0c0',2.6,'M4 90L14 84M0 78L8 74M12 96L20 92')
@scene('horse riding')
def _():
    bg('#ffe1a8','#8fd06a',74); F('M0 66Q26 44 54 62T100 54V76H0Z','#5dbb68'); C(84,20,9,'#fff3b8'); horse(46,54,.88,'#c9783c','#5a2f1a',0); man((47,16),(45,28),(42,46),None,((56,38),(64,42)),None,((50,58),(48,74)),t=BL,p=CR,s=S3,h=H3,hs='brim',hc=BR,shoe=BK); L(BK,1.6,(64,42),(80,42))
@scene('ice dancing')
def _():
    bg('#3a2f7d','#d9f2ff',74); crowd(8,60,('#5145a0','#6a4fae','#3f5fa8')); T('#a9d8ee',2,'M8 90Q40 80 94 92')
    man((34,28),(35,40),(37,59),((26,50),(20,58)),((49,40),(58,41)),((29,74),(20,87)),((43,74),(46,89)),t=NV,p=BK,s=S5,h=H3,shoe=WH); man((66,30),(63,41),(59,57),None,((76,33),(88,24)),((75,60),(93,54)),((57,74),(56,89)),t=PK,p=PK,s=S4,h=H1,hs='bun',d=-1,leg='bare',shoe=WH,toe=60); F('M53 52L68 50L76 66Q62 72 48 66Z',PK)
@scene('javelin')
def _():
    bg('#bfe9ff','#e0684a',74); T('#ffd9c9',2.4,'M0 86H100'); R(0,66,100,8,GRASS); shade(40,92); L(YE,3.2,(2,42),(78,6)); L(BK,3.2,(24,31.6),(34,27))
    man((46,31),(45,43),(40,62),((58,40),(70,35)),((33,39),(28,30)),((28,74),(15,84)),((55,70),(60,89)),t=VI,p=BK,s=S2,h=H1,leg='shorts',shoe=WH)
@scene('kayaking')
def _():
    bg('#8fdcf2','#1f86ba',52); F('M0 54L16 34L30 48L46 30L62 50L80 36L100 54Z','#3f9f7a'); man((50,30),(50,42),(50,66),((36,50),(32,42)),((64,54),(68,58)),t=YE,p=NV,s=S3,h=H1,hs='helm',hc=RE,sh=6,hw=4,front=1); L(BK,3,(18,34),(82,66)); E(16,33,8.5,4.4,YE,27); E(84,67,8.5,4.4,YE,27)
    F('M2 64Q30 72 50 71T98 63Q84 84 50 84T2 64Z',OR); T('#ffc08a',2.4,'M12 70Q34 76 58 75'); foam(92,3)
@scene('long jump')
def _():
    bg('#ffe0a8','#f6d68e',74); R(0,74,24,26,'#e0684a'); T(WH,3,'M24 74V100'); R(0,62,100,12,GRASS); shade(56,91,20); C(60,88,2,'#d9a860'); C(74,90,2.4,'#d9a860'); T('#fff6dc',2.6,'M6 36H20M2 46H16M8 56H18')
    man((46,28),(46,40),(40,55),((58,33),(68,22)),((58,42),(71,38)),((58,53),(76,57)),((56,61),(72,68)),t=RE,p=WH,s=S1,h=H1,leg='shorts',shoe=YE)
@scene('parallel bars')
def _():
    bg('#dcd2ff','#3f7cf0',86); R(60,8,30,30,'#c6b6fb',2); L(GY,4,(24,56),(24,94)); L(GY,4,(80,56),(80,94)); L('#c9783c',4,(12,50),(90,50))
    man((38,21),(39,33),(42,51),((38,44),(38,55)),None,((62,48),(86,43)),((62,50),(87,47)),t=RE,p=NV,s=S5,h=H4,shoe=None,slv=0,toe=5); L(S5,6.4,(40,37),(45,46),(46,55)); L('#e8a45c',4.6,(6,58),(94,58))
@scene('pole vault')
def _():
    bg('#9ed9f7','#e0684a',88); cloud(22,26,1); R(58,72,44,18,RE,4); L(GY,3,(62,24),(62,90)); L(GY,3,(97,24),(97,90)); L(YE,3,(60,26),(99,26)); T(WH,3.6,'M20 92Q18 56 47 38')
    man((44,50),(49,42),(58,28),((42,42),(38,44)),((54,46),(46,39)),((68,20),(82,14)),((66,16),(80,8)),t=NV,p=OR,s=S4,h=H2,leg='shorts',shoe=WH,slv=.2,tilt=-120,toe=20)
@scene('pommel horse')
def _():
    bg('#cdeede','#3f7cf0',88); L(GY,5,(34,66),(28,94)); L(GY,5,(66,66),(72,94)); R(22,56,56,16,BR,7); R(22,56,56,6,'#d08a4a',3); T(CR,3.4,'M40 57q0 -8 6 -8t6 8M56 57q0 -8 6 -8t6 8')
    man((32,26),(37,35),(54,41),((42,40),(45,50)),None,((74,38),(95,32)),((74,41),(96,37)),t=RE,p=WH,s=S3,h=H1,shoe=None,slv=0,toe=5,tilt=-16); L(S3,6.4,(40,37),(56,42),(60,50))
@scene('punch')
def _():
    bg('#2f2a72','#a9d8f5',80); crowd(6,30,('#443c92','#5a4fae','#3a5a9a')); [L(q,3,(0,y),(100,y)) for y,q in ((38,RE),(52,WH),(66,RE))]; R(2,32,6,54,YE); R(92,32,6,54,YE)
    man((30,34),(31,46),(29,65),((40,55),(43,46)),((46,46),(57,41)),((20,78),(15,91)),((37,77),(40,91)),t=S2,p=YE,s=S2,h=H1,hs='bald',leg='shorts',shoe=WH,glove=RE,aw=7); man((73,33),(72,45),(73,65),((62,54),(63,45)),((64,58),(58,54)),((64,78),(61,91)),((83,78),(86,91)),t=S5,p=RE,s=S5,h=H3,leg='shorts',d=-1,shoe=WH,glove=BL,aw=7); C(59,40,6.4,RE)
@scene('rafting')
def _():
    bg('#5fc4e6'); F('M0 0H100V26Q70 36 48 26T0 32Z','#3f9f6a'); F('M0 44q12 -10 24 0t24 0t24 0t28 0V100H0Z','#2596c4')
    for x,q,z,d_ in ((28,YE,S2,1),(50,OR,S5,1),(72,PK,S3,1)): man((x,36),(x-1,48),(x-2,66),None,((x+7,56),(x+11,60)),t=NV,p=NV,s=z,h=H1,hs='helm',hc=q,r=9.4); L(CR,2.6,(x+7,50),(x+16,78)); E(x+17,81,3.6,6.4,YE,-18)
    F('M8 58Q4 72 16 78H84Q98 74 94 56Q86 66 78 66H22Q12 66 8 58Z',RE); T('#ff9aa5',3,'M18 71H82'); F('M0 82q8 -9 16 0t16 0t16 0t16 0t16 0t20 0V100H0Z',WH); F('M0 88q10 -7 20 0t20 0t20 0t20 0t22 0V100H0Z','#bfeaf7')
@scene('rowing')
def _():
    bg('#ffe1a8','#4fb6dd',50); F('M0 50V38Q14 28 26 38T52 36T78 38T100 34V50Z','#2f8f55'); T('#8fd8ee',2.6,'M6 60H30M66 58H94M40 94H70'); L(BR,3,(52,60),(88,86)); E(90,87,8,4,RE,36)
    man((33,36),(34,48),(40,68),((44,58),(52,60)),((46,62),(54,61)),((56,60),(68,69)),((56,63),(67,71)),t=RE,p=NV,s=S5,h=H4,hs='pony',leg='shorts',shoe=WH,tilt=-8); F('M2 70H98Q84 78 50 78T2 70Z',WH); T(BL,2.4,'M8 73.6H90')
@scene('shot put')
def _():
    bg('#ffd9a0',GRASS,72); E(42,90,32,6,'#e6c08a'); T(WH,2.4,'M14 92Q42 100 70 92'); man((42,31),(41,43),(40,63),((57,38),(71,30)),((26,46),(30,35)),((52,74),(58,90)),((30,74),(24,89)),t=TE,p=BK,s=S4,h=H3,leg='shorts',shoe=WH,tw=19,aw=7.6); C(28,28,7.4,BK); C(25.6,25.6,2,GY)
@scene('skiing')
def _():
    bg('#7cc6f2'); F('M0 40L22 14L44 40L62 20L100 52V100H0Z','#b7e0f7'); Q(WH,(0,46),(100,86),(100,100),(0,100)); Q('#dbeffb',(0,64),(100,98),(100,100),(0,100)); L(RE,3.6,(14,66),(66,89)); L(RE,3.6,(66,89),(72,87)); tree(88,82,30,'#1f7a5a'); L(BK,2,(60,49),(38,75)); L(BK,2,(50,50),(24,64))
    man((50,28),(47,39),(35,53),None,((55,52),(60,48)),((49,60),(41,72)),((51,60),(46,76)),t=OR,p=NV,s=S5,h=H2,hs='helm',hc=VI,shoe=BK,slv=.95,glove=WH); T(BK,3,'M52 27.5H60')
@scene('jet ski')
def _():
    bg('#aee3ff','#1f86ba',56); F('M0 56Q24 44 50 54T100 48V58H0Z','#3f9f7a'); F('M0 60Q2 38 16 34Q12 48 22 58Q14 70 0 82Z',WH); T('#dff5ff',3,'M4 40Q12 26 24 24M10 88Q18 80 28 82')
    man((46,24),(45,36),(37,57),None,((56,46),(64,48)),None,((50,64),(44,74)),t=YE,p=BK,s=S3,h=H1,leg='shorts',shoe=None,slv=.2); F('M16 66L50 62L66 54L78 62L95 68Q86 84 62 85H28Q16 82 16 66Z',PK); F('M20 75H92Q84 85 62 85H28Q21 83 20 75Z',dim(PK,.25)); L(BK,3.4,(64,56),(63,48),(68,46)); F('M0 88q10 -7 20 0t20 0t20 0t20 0t22 0V100H0Z','#7fd3ee')
@scene('sky diving')
def _():
    bg('#5fb8f0'); cloud(20,94,1.5); cloud(82,20,1.1); cloud(88,92,1.1,'#dff3ff'); man((50,37),(50,46),(50,64),((30,46),(23,30)),((70,46),(77,30)),((34,72),(27,88)),((66,72),(73,88)),t=OR,p=OR,s=S4,h=H2,hs='helm',hc=NV,shoe=BK,sh=9,hw=5,front=1,slv=.9,glove=WH,aw=7.6,lw=8.6); T(BK,2.4,'M43 52L47 66M57 52L53 66'); R(43,34.5,14,5,'#bfe9ff',2.5)
@scene('soccer penalty')
def _():
    bg('#3a5aa8','#4fae5d',58); crowd(6,30); T(WH,3.4,'M42 62V24H96V62'); T('#b9c6ee',1,'M50 26V60M58 26V60M66 26V60M74 26V60M82 26V60M90 26V60M44 32H94M44 40H94M44 48H94M44 56H94')
    man((82,40),(77,45),(66,52),((86,34),(91,28)),((84,46),(92,42)),((58,56),(50,54)),((60,58),(52,62)),t=YE,p=BK,s=S5,h=H2,r=6.4,tw=9,aw=4.4,lw=5,tilt=30); shade(24,92); man((24,42),(24,53),(22,70),((34,60),(40,54)),((14,60),(8,54)),((12,80),(3,86)),((34,78),(43,84)),t=RE,p=WH,s=S2,h=H1,leg='shorts',shoe=BK,r=9.6); soccer(60,76,5.4); T(WH,2,'M46 84L52 80')
@scene('still rings')
def _():
    bg('#ffe2c4','#3f7cf0',90); R(0,0,100,6,BR); L(CR,2.6,(26,4),(26,32)); L(CR,2.6,(74,4),(74,32)); ring(26,38,6,BR,3.2); ring(74,38,6,BR,3.2)
    man((50,29),(50,41),(50,60),((38,43),(27,42)),((62,43),(73,42)),((48,72),(48,86)),((52,72),(52,86)),t=BL,p=WH,s=S4,h=H1,shoe=None,slv=0,sh=8,hw=3,front=1,toe=5)
@scene('sumo')
def _():
    bg('#a8562f','#f0cf8a',62); R(0,0,100,14,'#7a2f45'); E(50,86,46,10,'none'); T(CR,4,'M4 88Q50 104 96 88')
    for d_,q,z in ((1,0,S4),(-1,100,S5)):
        X=lambda v:q+d_*v; L(dim(z,.18),13,(X(20),70),(X(13),88)); L(z,14,(X(29),68),(X(35),89)); E(X(27),54,16,19,z); F(f'M{X(12)} 60Q{X(27)} 72 {X(42)} 58L{X(41)} 67Q{X(27)} 77 {X(13)} 69Z',NV if d_>0 else RE); L(z,8.6,(X(30),46),(X(46),46),(X(54),53)); head(X(35),32,z,H1,'top',d_,16,10.6)
@scene('table tennis')
def _():
    bg('#5a2f7d'); R(0,60,100,40,'#7a3f8f'); man((32,30),(33,42),(31,63),((22,52),(16,46)),((46,46),(54,36)),((26,78),(24,92)),((38,78),(40,92)),t=OR,p=BK,s=S5,h=H1); C(58,31,6.6,RE); L('#f3d28a',3,(54,37),(56,34)); Q('#1f7fc4',(24,64),(92,64),(100,78),(16,78)); R(16,78,84,4,'#155a94'); T(WH,1.8,'M20 71H96'); Q('#dfeaff',(64,54),(66,54),(68,78),(66,78)); L(BK,4,(28,82),(28,98)); L(BK,4,(88,82),(88,98)); C(80,34,3.6,WH); T('#c9a8f0',2,'M70 34H74')
@scene('tennis')
def _():
    bg('#bfe9ff','#3f9fd0',66); R(0,56,100,12,'#2f8f55'); T(WH,2.6,'M0 90H100M14 90L30 66'); T(WH,2,'M76 56V84M84 56V84M92 56V84M72 60H100M72 68H100M72 76H100'); T(WH,3.4,'M72 54H100'); shade(34,92)
    ring(62,17,8.6,YE,3); T('#fff0a8',1,'M56 14L68 20M56 20L68 14M62 9V25'); L(BK,3.2,(54,29),(57,24)); man((34,32),(35,44),(32,63),((22,50),(14,42)),((47,40),(54,29)),((22,75),(12,88)),((43,74),(44,90)),t=WH,p=PK,s=S1,h=H1,hs='pony',leg='shorts',shoe=WH); C(80,30,4.4,'#d7f04a')
@scene('discus')
def _():
    bg('#ffe9b0',GRASS,74); E(46,91,34,6,'#e6c08a'); T(WH,3,'M8 34Q30 12 62 16'); man((48,33),(47,45),(46,64),((62,42),(75,34)),((30,48),(15,52)),((34,72),(28,89)),((60,72),(57,90)),t=RE,p=NV,s=S3,h=H2,leg='shorts',shoe=WH,tw=17,aw=7.2); E(12,53,8.4,5,NV,-20); E(11,52,3,1.8,GY,-20)
@scene('uneven bars')
def _():
    bg('#ffd6e0','#3f7cf0',90); L(GY,3.4,(12,16),(12,96)); L(GY,3.4,(62,16),(62,96)); L(GY,3.4,(54,60),(54,96)); L(GY,3.4,(96,60),(96,96)); L('#e8a45c',4,(8,16),(66,16)); L('#c9783c',4,(50,60),(100,60))
    man((42,31),(45,39),(56,52),((38,28),(36,17)),((44,28),(43,17)),((68,46),(84,34)),((70,48),(87,37)),t=TE,p=TE,s=S5,h=H4,hs='pony',leg='bare',shoe=None,slv=0,toe=5,tilt=-30)
@scene('volleyball')
def _():
    bg('#ffe2c4','#e8a45c',84); L(GY,4,(94,18),(94,92)); R(66,20,34,24,'#fff6dc'); T('#c79a6a',1.2,'M66 26H100M66 32H100M66 38H100M73 20V44M80 20V44M87 20V44'); T(WH,3,'M66 20H100'); shade(34,93)
    man((38,38),(37,50),(30,66),((26,48),(18,38)),((50,36),(56,21)),((18,70),(8,80)),((40,76),(30,88)),t=BL,p=BK,s=S4,h=H3,hs='pony',leg='shorts',shoe=WH); C(60,12,7.4,WH); T(BL,1.6,'M53.4 10Q60 14 66 8M58 19Q62 12 58 5')
# ------------------------------------------------------------------ with things (19, juggling is a big patch)
def portrait(s,h,hs,t,x=50,y=48,r=25,sh=1):
    """a big face looking at us, for the close-up clips"""
    if hs=='long': F(f'M{x-r} {y-8}C{x-r-10} {y+20} {x-r-6} {y+36} {x-r-6} 100H{x+r+6}C{x+r+6} {y+36} {x+r+10} {y+20} {x+r} {y-8}Z',h)
    if hs=='afro': C(x,y-9,r+9,h)
    if hs=='bun': C(x,y-r-7,11,h)
    F(f'M{x-34} 104C{x-34} 84 {x-16} 82 {x} 82S{x+34} 84 {x+34} 104Z',t); R(x-8,y+r-8,16,20,dim(s,.14),5); C(x,y,r,s)
    k=r/10.9; O.append(f'<g transform="translate({f1(x)} {f1(y)}) scale({k:.2f})">'); F(HAIR['front'] if hs!='bald' else 'M0 0Z',h); O.append('</g>')
def eyes(x,y,dx=9,r=3,shut=0):
    for i,q in enumerate((-1,1)):
        if shut and (shut==2 or i==0): T(BK,2.4,f'M{x+q*dx-4} {y}q4 3.4 8 0')
        else: C(x+q*dx,y,r,BK); C(x+q*dx-1,y-1.2,r*.36,WH)
def blush(x,y,dx=15): E(x-dx,y,4.4,3,'#ff8fa8'); E(x+dx,y,4.4,3,'#ff8fa8')
@scene('eye makeup')
def _():
    bg('#e4d8ff'); C(12,16,22,'#d1c0fb'); portrait(S4,H1,'long',PK); eyes(50,49,10,3.2,1); T(VI,3.6,'M36 44q4 -4 8 0'); T('#c2305a',3,'M44 63q6 5 12 0'); blush(50,58); L(BK,3.6,(39,47),(12,66)); L(YE,4.4,(26,56.5),(10,68)); C(17,65,7.4,S4); L(S4,10,(15,68),(8,100))
@scene('lipstick')
def _():
    bg('#a9e6d8'); R(66,0,34,40,'#7fd0bf'); portrait(S1,H1,'afro',YE,46,50,23); eyes(46,48,9,3.1); T('#ff3f6a',4.6,'M39 61q7 6 14 0'); blush(46,56,14); L('#ffcf4a',6.4,(62,68),(74,76)); L('#ff3f6a',5,(56,64),(61,67.4)); C(74,76,7.4,S1); L(S1,10,(76,78),(90,104)); ring(88,36,13,PK,4); C(88,36,11,'#e8fbff'); L(PK,5,(88,50),(88,66)); C(88,64,6,S1)
@scene('blow dry hair')
def _():
    bg('#ffd3bd'); F('M44 26C20 14 8 24 -4 20V34C6 32 10 40 -4 44V58C10 54 18 62 30 60L50 50Z',H4); T('#fbe0a0',2.6,'M8 28Q22 24 36 34M8 50Q22 44 34 48'); F('M20 104C20 84 36 80 46 80S74 86 74 104Z',TE); R(40,66,14,20,dim(S5,.14),5); C(48,50,22,S5); F('M27 52C20 22 60 16 68 36C58 34 50 36 44 42C38 46 34 50 27 52Z',H4); C(58,50,3,BK); T('#c2305a',2.8,'M54 62q6 4 11 -1'); E(50,58,4.4,3,'#ff8fa8')
    L(S5,9,(70,100),(86,66)); F('M72 20H92A9 9 0 0 1 92 40H72Z',PK); F('M66 23H73V37H66Z',BK); R(84,38,9,24,dim(PK,.3),4); C(88,58,7.4,S5); T(WH,2.6,'M62 24Q50 20 42 24M62 34Q56 34 50 32')
@scene('brushing teeth')
def _():
    bg('#a9dcf5'); T('#8cc8e8',1.8,'M0 25H100M0 50H100M0 75H100M25 0V100M50 0V100M75 0V100'); portrait(S3,H2,'short',GR); eyes(50,46,10,3.2); E(50,63,10,6.4,WH); C(42,68,3.4,WH); C(59,69,3,WH); L(PK,4.6,(52,63),(88,58)); R(44,58,12,5,'#7fd8ff',1.4); C(84,59,7.4,S3); L(S3,10,(86,62),(96,100)); T(H2,2.6,'M36 38q4 -3 8 -1M56 37q4 -2 8 1')
@scene('cutting')
def _():
    bg('#fff0bd'); R(0,8,100,20,'#f2c98a'); R(6,12,20,12,GR,2); R(74,12,20,12,RE,2); man((50,26),(50,40),(50,74),((32,58),(36,72)),((66,56),(64,70)),t=OR,p=NV,s=S2,h=H1,front=1,sh=13,hw=12,aw=8,r=12.6); F('M40 48H60L62 76H38Z',WH)
    R(0,74,100,26,'#c9783c'); R(16,72,68,9,'#f0cf9a',3); L('#1f8f4e',11,(24,70),(42,70)); T('#5fce7a',2,'M22 67H40'); [(E(x,70.4,2.8,6,'#1f8f4e'),E(x+.9,70.4,2.1,4.8,'#d9f7a8')) for x in (52,59,66)]; F('M43 55H74V61H52Q45 61 43 55Z','#dfe6f7'); T('#9aa3ba',1.6,'M50 60.4H74'); R(72,53,16,7,BK,3); C(34,64,5.4,S2); C(79,57,6,S2)
@scene('hammering')
def _():
    bg('#cfeee0','#b9713a',82); Q('#ecc48a',(54,70),(98,70),(98,82),(54,82)); Q('#c99658',(54,78),(98,78),(98,84),(54,84)); L(GY,2.8,(76,60),(76,72)); L(GY,3.4,(72,59.4),(80,59.4)); T(YE,2.8,'M66 54L61 49M76 50V43M86 54L91 49')
    man((34,30),(34,43),(29,64),((46,56),(60,66)),((38,34),(52,24)),((42,72),(44,88)),((20,74),(16,88)),t=BL,p='#5a6a9a',s=S5,h=H5,hs='cap',hc=YE,shoe=BR,tw=18); L('#b9713a',4,(48,28),(66,16)); O.append('<g transform="rotate(-34 66 16)">'); R(60,8,9,18,'#5a6080',2); O.append('</g>'); C(52,25,4.4,S5)
@scene('hula hoop')
def _():
    bg('#ffe9a8','#8fd06a',76); C(14,18,9,'#ffc23a'); T(PK,5,'M12 57A38 10 0 0 1 88 57'); man((50,24),(50,36),(50,58),((34,34),(26,20)),((66,34),(74,20)),((46,72),(42,88)),((54,72),(58,88)),t=TE,p=VI,s=S2,h=H1,hs='puffs',front=1,sh=7,hw=5); T(PK,5,'M12 57A38 10 0 0 0 88 57'); T('#ffc0d2',1.8,'M20 63A34 8 0 0 0 60 66.6')
@scene('jump rope')
def _():
    bg('#bfe9ff','#e6a45c',80); R(0,62,100,18,'#9fd6f5'); T(RE,3,'M24 54C-6 -14 106 -14 76 54'); shade(50,91,14); man((50,27),(50,39),(50,59),((37,48),(27,54)),((63,48),(73,54)),((45,69),(41,80)),((55,69),(59,80)),t=OR,p=NV,s=S5,h=H5,hs='puffs',front=1,sh=7,hw=5,leg='shorts',shoe=WH); L(YE,5,(27,50),(24,58)); L(YE,5,(73,50),(76,58))
@scene('knitting')
def _():
    bg('#ffd9c9','#9a4f6a',84); F('M12 92V46Q12 22 34 22H66Q88 22 88 46V92Z',TE); R(6,56,20,34,'#0f7a72',9); R(74,56,20,34,'#0f7a72',9); man((50,32),(50,46),(50,72),((34,60),(42,66)),((66,60),(58,66)),t=VI,p=VI,s=S5,h=H6,hs='bun',front=1,sh=9,hw=9,slv=.8); T(BK,1.8,'M41 29.5a5 5 0 1 0 10 0a5 5 0 1 0 -10 0M49 29.5a5 5 0 1 0 10 0a5 5 0 1 0 -10 0')
    L(GY,2.4,(30,56),(56,70)); L(GY,2.4,(70,56),(44,70)); F('M36 68H64L68 92Q50 98 32 92Z',PK); T('#ffc0d2',2.2,'M38 75H63M37 82H65M36 89H66'); C(42,67,4.6,S5); C(58,67,4.6,S5); C(82,92,8,PK); T('#ffc0d2',1.8,'M76 90Q82 86 88 92M77 95Q83 91 88 96'); T(PK,2,'M66 90Q72 98 76 95')
@scene('mixing batter')
def _():
    bg('#ffcfdc'); R(10,8,26,20,'#8fdcf2',2); L(WH,2.4,(23,8),(23,28)); R(62,20,34,3,'#c9783c'); C(70,15,5,GR); R(80,10,9,10,YE,1); man((46,28),(46,42),(46,78),((30,58),(34,70)),((62,54),(64,62)),t=RE,p=RE,s=S4,h=H2,hs='bun',front=1,sh=12,hw=12,aw=8,r=12.4); F('M37 48H55L57 80H35Z',CR)
    R(0,80,100,20,'#c9783c'); R(0,80,100,4,'#e8a45c'); F('M26 64H78Q78 86 60 86H44Q26 86 26 64Z','#5ab8e8'); E(52,64,26,5,'#ffeab0'); L(GY,3.4,(66,48),(56,62)); T(GY,2,'M56 62q-6 0 -7 5M56 62q0 4 -3 6M56 62q4 2 3 5'); C(66,50,5.4,S4); C(29,66,5,S4)
@scene('mopping')
def _():
    bg('#d8f3b8','#9fd6ee',70); R(64,8,26,30,'#7fc8f0',2); L(WH,2.4,(77,8),(77,38)); T(WH,3,'M60 82H86M66 90H80'); man((36,28),(37,41),(32,62),((48,52),(56,56)),((50,44),(62,42)),((22,75),(14,89)),((41,75),(45,90)),t=PK,p=BL,s=S3,h=H1,hs='pony',shoe=BK); L(YE,3.6,(66,34),(52,84)); F('M42 84Q52 78 62 84L66 93Q52 90 38 95Z',WH); T('#cdd8ee',2,'M46 86L43 93M52 85V91M58 86L61 91'); F('M78 66H98L95 88H81Z',RE); E(88,66,10,2.6,'#8c1f34')
@scene('nunchucks')
def _():
    bg('#5a3f9a','#e0a86a',82); C(50,40,34,'#6f52b5'); T(YE,3,'M20 30A34 34 0 0 1 58 10'); T(YE,3,'M88 54A34 34 0 0 1 74 74'); man((48,28),(48,40),(48,61),((34,46),(22,40)),((62,40),(72,31)),((34,72),(22,89)),((60,72),(72,89)),t=WH,p=WH,s=S5,h=H1,shoe=None,front=1,sh=7,hw=5,slv=.75); T(BK,4,'M40 57H56M50 57L54 67'); T(RE,3,'M38.5 24Q48 21 58 24'); T(GY,2,'M75 22Q84 10 90 20'); L(OR,5,(75,23),(69,38)); L(OR,5,(90,21),(94,34))
@scene('pizza tossing')
def _():
    bg('#ffb58a','#7a2f45',86); R(4,30,28,36,'#d9694a',3); F('M8 62V46a10 10 0 0 1 20 0V62Z','#7a2f45'); F('M10 62Q18 42 26 62Z',YE); man((54,43),(54,56),(54,77),((41,48),(37,30)),((67,48),(71,30)),((48,86),(48,97)),((60,86),(60,97)),t=RE,p=NV,s=S5,h=H2,hs='chef',front=1,sh=8,hw=6,r=10); F('M47 58H61L64 84H44Z',WH); E(54,13,28,7.4,'#ffe3ae'); E(54,11.2,21,4.2,'#fff3d2'); T(WH,2.4,'M20 8Q24 2 32 2M88 8Q84 2 76 2')
@scene('shaving')
def _():
    bg('#8fd6c4'); T('#78c2b0',1.8,'M0 25H100M0 50H100M0 75H100M20 0V100M40 0V100M60 0V100M80 0V100'); portrait(S2,H1,'short',WH); F('M27 54C28 74 40 80 50 80S72 74 73 54C68 60 60 58 50 58S32 60 27 54Z',WH); E(50,66,6,2.6,'#b03a4a'); eyes(50,46,10,3.2); T(H1,3,'M35 38q5 -4 10 -1M55 37q5 -3 10 1'); F('M62 52L76 60L72 78L60 68Z',S2); L(BL,5,(70,64),(90,76)); L(GY,5,(67,58),(74,69)); C(86,74,7.4,S2); L(S2,10,(88,78),(94,104))
@scene('skateboarding')
def _():
    bg('#ffc98a'); C(20,24,12,'#fff0a8'); F('M0 48Q34 52 48 78Q66 96 100 92V100H0Z','#7d4fe0'); T('#b79bff',4,'M0 48Q34 52 48 78Q66 96 100 92'); man((58,28),(56,40),(51,58),((70,48),(82,44)),((42,44),(31,38)),((64,64),(66,79)),((44,66),(48,78)),t=GR,p=NV,s=S2,h=H1,hs='cap',hc=RE,shoe=WH); L(RE,4.6,(38,74),(44,79),(70,86),(78,83)); C(48,85,3.4,BK); C(67,90,3.4,BK)
@scene('soccer juggling')
def _():
    bg('#c8f0ff',GRASS,72); tree(14,74,34); tree(90,74,26,'#3f9f5a'); shade(42,92); man((42,28),(42,40),(40,61),((28,48),(20,42)),((55,46),(64,40)),((38,76),(38,90)),((58,62),(58,78)),t=RE,p=WH,s=S4,h=H3,hs='pony',leg='shorts',shoe=BL); soccer(68,51,6.4); T(WH,2,'M68 40V32M60 41L57 35M76 41L79 35')
@scene('typing')
def _():
    bg('#2f3f86'); R(40,12,56,40,BK,3); R(43,15,50,34,'#8fe6ff',1.6); T(WH,3,'M49 23H76M49 31H86M49 39H70'); R(63,52,10,16,GY); R(52,66,32,4,GY,2); R(0,70,100,30,'#c9783c'); R(0,70,100,4,'#e8a45c'); Q('#e6eaff',(42,78),(88,78),(94,90),(36,90)); T('#9aa3ba',2.2,'M44 82H86M42 86H90')
    man((20,34),(19,50),(15,112),((36,72),(50,79)),((38,82),(56,84)),t=YE,p=NV,s=S3,h=H1,hs='bun',r=13.4,tw=25,aw=8.6,slv=.55)
@scene('writing on board')
def _():
    bg('#ffe2c4','#8a5a9a',88); R(22,10,74,58,'#8a4a2a',3); R(26,14,66,50,'#1f6b58',1); T(WH,2.8,'M34 26Q40 18 46 26T58 26M34 38H64'); T(YE,2.8,'M72 22L84 34M84 22L72 34'); ring(80,50,7,PK,2.6); man((26,40),(26,53),(24,74),((40,56),(52,50)),((38,54),(58,50)),((20,84),(18,97)),((30,84),(31,97)),t=BL,p=BK,s=S4,h=H6,slv=.85); L(WH,3.4,(59,49),(65,45))
@scene('yo-yo')
def _():
    bg('#2f2a72','#5a3f9a',84); F('M50 -10L86 84H14Z','#443c92'); E(50,88,32,5,'#7d5fc0'); man((44,28),(44,40),(42,61),((32,50),(28,60)),((58,46),(68,36)),((34,74),(32,89)),((49,74),(53,89)),t=OR,p=CR,s=S5,h=H1,shoe=RE); T(WH,1.6,'M68 36L76 70'); C(77,74,8,RE); C(77,74,5,'#ff9aa5'); C(77,74,2,WH); T(YE,2.2,'M88 66Q92 74 88 82')
# ------------------------------------------------------------------ body moves (15, squats are a big patch)
@scene('baby crawling')
def _():
    bg('#fff0bd','#8fc8f5',74); R(8,14,22,26,'#ffb0c6',2); R(12,18,14,18,WH,1); L(WH,3.6,(60,20),(60,74)); L(WH,3.6,(74,20),(74,74)); L(WH,3.6,(88,20),(88,74)); L(WH,4.6,(52,20),(100,20)); shade(44,92,30); L(dim(S5),9,(28,68),(26,86),(12,88)); L(dim(S5),8,(54,66),(60,86)); L(PK,24,(30,62),(54,60)); C(26,66,14,WH); L(S5,10,(30,74),(36,87),(22,90)); L(S5,8.6,(52,68),(54,88)); head(68,46,S5,H3,'x',1,0,17); T(H3,2.6,'M64 30q4 -8 8 -2')
@scene('blowing candles')
def _():
    bg('#7a2f6a'); C(80,46,34,'#a2456f'); C(80,46,22,'#d9694a'); R(0,82,100,18,'#4a2358'); F('M4 104C4 82 18 78 28 78S52 84 52 104Z',LB); R(24,64,12,18,dim(S2,.14),5); C(32,48,21,S2); C(20,40,12,H1); C(28,30,12,H1); C(40,30,9,H1); C(14,52,9,H1); C(40,46,2.8,BK); C(53,57,3,'#7a1f3a'); E(38,56,4.4,3,'#ff8fa8'); T(WH,2.6,'M60 55H68M60 60L67 63'); R(64,66,34,18,'#ffd6e0',3); F('M64 70V66H98V70q-4 6 -8 0t-8 0t-9 0t-9 0Z',WH); [(L(q,3,(x,56),(x,66)),F(f'M{x} 44Q{x+4} 51 {x} 54Q{x-4} 51 {x} 44Z',YE)) for x,q in ((72,GR),(81,BL),(90,PK))]
@scene('handstand push-ups')
def _():
    bg('#d8f3e3','#c9783c',84); R(76,0,24,84,'#a5dcc0'); L('#7fc0a0',2.4,(76,0),(76,84)); shade(50,92,22); man((58,74),(59,63),(62,42),((44,72),(46,87)),((76,72),(72,87)),((66,26),(68,8)),((72,26),(74,9)),t=OR,p=BK,s=S4,h=H1,shoe=WH,tilt=180,d=-1,toe=60,slv=.3)
@scene('handstand walking')
def _():
    bg('#ffe2c4','#d98a4a',80); R(8,16,24,30,'#9fd6f5',2); L(WH,2.4,(20,16),(20,46)); L('#c97a3c',2,(0,90),(100,90)); shade(54,93,18); man((52,70),(52,58),(52,40),((40,72),(34,88)),((64,74),(70,88)),((36,28),(24,16)),((66,26),(84,24)),t=PK,p=TE,s=S5,h=H4,hs='pony',shoe=None,tilt=180,toe=20,slv=.3); T(PU,2.6,'M80 60H92M84 68H96')
@scene('jumping jack')
def _():
    bg('#a9e4ff',GRASS,82); R(0,58,100,24,'#e8c08a'); T('#c99658',2,'M14 58V82M28 58V82M42 58V82M56 58V82M70 58V82M84 58V82'); shade(50,95,20); man((50,28),(50,40),(50,60),((34,30),(24,14)),((66,30),(76,14)),((38,72),(26,86)),((62,72),(74,86)),t=RE,p=NV,s=S1,h=H1,front=1,sh=7,hw=5,leg='shorts',shoe=WH)
@scene('lunges')
def _():
    bg('#dcd2ff','#6a5ab0',80); R(66,14,28,36,'#c6b6fb',2); L('#a994ee',2.4,(80,14),(80,50)); shade(48,92,34); man((46,24),(46,36),(43,58),((38,48),(46,56)),((40,48),(48,58)),((30,74),(10,87)),((66,60),(66,87)),t=GR,p=BK,s=S3,h=H1,hs='bun',shoe=WH,leg='shorts')
@scene('pull-ups')
def _():
    bg('#8a4a3a','#4a2340',88); T('#9c5a48',1.8,'M0 20H100M0 40H100M0 60H100M0 80H100M20 0V20M60 0V20M40 20V40M80 20V40M20 40V60M60 40V60M40 60V80M80 60V80'); L(GY,4.4,(8,16),(92,16)); L(GY,4.4,(8,16),(8,100)); L(GY,4.4,(92,16),(92,100)); man((50,26),(50,38),(50,58),((32,32),(34,17)),((68,32),(66,17)),((46,72),(44,84)),((54,72),(56,84)),t=YE,p=BL,s=S2,h=H1,hs='back',eye=0,front=1,sh=8,hw=5,leg='shorts',shoe=WH,slv=.3)
@scene('push-ups')
def _():
    bg('#bfe9ff',GRASS,70); C(84,18,9,'#fff0a8'); tree(16,71,30); shade(50,92,38); man((79,46),(68,53),(41,64),((66,70),(68,87)),((74,68),(76,88)),((26,74),(10,85)),((27,76),(12,88)),t=RE,p=BK,s=S4,h=H2,shoe=WH,leg='shorts',tilt=30,toe=100,slv=.3)
@scene('rock climbing')
def _():
    bg('#b9a4e8'); Q('#a48cdc',(0,0),(40,0),(24,46),(0,60)); Q('#a48cdc',(100,30),(100,100),(60,100),(72,60)); [(E(x,y,5.4,4,q)) for x,y,q in ((16,18,RE),(34,30,YE),(70,14,GR),(86,40,PK),(22,56,BL),(80,66,YE),(30,84,GR),(62,90,RE),(12,80,OR),(92,88,BL),(54,8,OR))]; L(CR,1.8,(50,0),(50,60)); man((52,32),(52,44),(50,63),((38,40),(34,30)),((64,30),(70,15)),((34,68),(30,83)),((64,72),(62,89)),t=TE,p=NV,s=S5,h=H5,hs='back',eye=0,front=1,sh=7,hw=5,shoe=BK); T(YE,3,'M42 64H58')
@scene('rope climbing')
def _():
    bg('#ffe2c4','#3f7cf0',88); R(0,10,100,8,BR); T('#e6c08a',5,'M54 12V98'); T('#c99658',1.4,'M52 22l4 3M52 32l4 3M52 84l4 3M52 92l4 3'); man((38,36),(41,48),(42,65),((56,40),(54,26)),((52,52),(54,40)),((64,66),(56,82)),((60,64),(52,78)),t=PK,p=TE,s=S2,h=H1,hs='pony',shoe=None,tilt=-14,toe=30)
@scene('swing')
def _():
    bg('#a9e4ff',GRASS,82); tree(12,84,40); L(BR,4.4,(24,8),(96,8)); L(BR,4.4,(90,8),(98,92)); L(CR,2.2,(48,8),(36,68)); L(CR,2.2,(60,8),(52,72)); shade(52,95,18); man((38,34),(39,46),(42,66),((50,50),(54,46)),((46,52),(42,44)),((60,64),(74,54)),((60,68),(76,60)),t=YE,p=RE,s=S5,h=H4,hs='pony',shoe=WH,tilt=-14); L(BR,4.4,(32,70),(54,74)); T(WH,2.6,'M20 86Q12 72 16 60')
@scene('tai chi')
def _():
    bg('#ffd49a','#8fd06a',74); C(72,30,16,'#fff0a8'); F('M0 74L22 46L40 74Z','#5dbb68'); F('M60 74L84 50L104 74Z','#3f9f5a'); shade(48,92,32); man((46,28),(46,40),(46,60),((62,42),(78,36)),((32,50),(20,58)),((60,68),(64,89)),((26,74),(10,89)),t=PK,p=PK,s=S4,h=H1,hs='bun',shoe=BK,slv=.85,tw=17,lw=9.6)
@scene('trampoline')
def _():
    bg('#a9e4ff',GRASS,74); cloud(18,24,.9); L(NV,4,(18,80),(14,96)); L(NV,4,(82,80),(86,96)); E(50,79,42,9,BL); E(50,77.6,34,6,BK); man((50,22),(50,34),(50,50),((34,28),(26,14)),((66,28),(74,14)),((36,56),(30,68)),((64,56),(70,68)),t=OR,p=NV,s=S5,h=H5,front=1,sh=7,hw=5,shoe=WH,leg='shorts',r=11); T(WH,2.6,'M42 62V68M50 60V70M58 62V68')
@scene('walking the dog')
def _():
    bg('#ffd49a','#d99a6a',78); tree(88,79,44); tree(12,79,30,'#3f9f5a'); man((32,28),(32,40),(31,61),((42,50),(48,56)),((22,50),(16,58)),((20,74),(12,89)),((40,74),(44,90)),t=VI,p=NV,s=S1,h=H1,hs='afro',shoe=WH); T(RE,2.2,'M48 56Q58 54 68 66')
    D='#c9783c'; L(D,4.4,(62,76),(58,90)); L(D,4.4,(80,76),(84,90)); L(dim(D),4.4,(66,76),(68,90)); L(dim(D),4.4,(78,76),(76,90)); L(D,13,(65,74),(80,73)); C(86,64,8,D); L(D,6,(90,66),(95,67)); C(96,65.4,2,BK); F('M80 58Q74 60 76 70Q82 70 83 62Z',dim(D,.35)); C(88,62,1.6,BK); T(D,4,'M59 72Q54 66 57 60')
@scene('wall push-ups')
def _():
    bg('#a5dcc0','#e8c08a',84); R(74,0,26,84,'#e0684a'); T('#c2503a',1.8,'M74 16H100M74 32H100M74 48H100M74 64H100M86 0V16M94 16V32M84 32V48M94 48V64M86 64V84'); shade(38,93,28); man((56,28),(51,39),(38,58),((62,48),(73,44)),((62,42),(73,38)),((29,74),(18,90)),((32,74),(23,91)),t=BL,p=BK,s=S4,h=H2,shoe=WH,tilt=20,slv=.4)
# ------------------------------------------------------------------ music (9, guitar is a big patch)
@scene('drumming')
def _():
    bg('#d9476a','#5a1f52',84); C(50,40,36,'#e8607e'); man((50,28),(50,40),(50,64),((34,44),(28,30)),((66,44),(72,30)),t=BK,p=BK,s=S5,h=H4,front=1,sh=9,hw=7); L('#ffe9bd',2.6,(28,31),(18,12)); L('#ffe9bd',2.6,(72,31),(82,12)); C(50,74,20,CR); ring(50,74,20,BL,4.4); C(50,74,6,'#ffe08a'); R(18,58,20,14,BL,2); R(17,56,22,4,CR,2); R(62,58,20,14,BL,2); R(61,56,22,4,CR,2); L(GY,2.4,(10,44),(8,96)); L(GY,2.4,(90,44),(92,96)); E(11,42,14,3.4,YE,-10); E(89,42,14,3.4,YE,10)
@scene('cello')
def _():
    bg('#3a2f7d','#8a4a2a',84); F('M34 0H66L88 84H12Z','#4f41a0'); man((42,24),(42,37),(42,64),((58,48),(62,34)),None,((22,70),(20,92)),((62,68),(64,92)),t=RE,p=BK,s=S4,h=H1,hs='long',front=1,sh=9,hw=6)
    F('M52 46C44 46 43 54 47 58C40 62 40 70 40 76C41 88 66 88 67 76C67 70 67 62 60 58C64 54 62 46 54 46Z','#d9762f'); F('M58 50C62 50 62 54 60 58C67 62 67 70 67 76C66 86 56 86 52 85C64 76 62 62 56 58Z','#a8521f'); L(BK,3.4,(53,20),(53,72)); C(53,18,3.4,'#a8521f'); L(BK,1.6,(53,86),(53,96)); L('#ffe9bd',2.2,(28,64),(74,72)); L(S4,6.4,(34,42),(24,54),(31,64)); C(54,34,3.4,S4)
@scene('frame drum')
def _():
    bg('#9fd6a0','#6b2546',92); man((34,32),(34,48),(34,130),((16,66),(26,82)),((58,54),(70,42)),t=PU,p=PU,s=S3,h=H1,front=1,sh=13,hw=11,aw=8.6,r=13.4,slv=.72); C(62,62,27,'#8a4a2a'); C(62,62,23,'#ffe6bd'); C(57,56,13,'#fff6dc'); E(71,43,5.4,6.6,S3,30); L(S3,8,(22,78),(36,76)); E(40,75,6,4.6,S3,-20); T(WH,2.6,'M88 26L94 18M93 36L101 31M80 20L83 11')
@scene('dhol')
def _():
    bg('#ffd23f','#d9694a',82); shade(48,92,24); man((46,24),(46,37),(46,62),((30,50),(20,60)),((62,46),(74,52)),((38,76),(34,90)),((54,76),(58,90)),t=RE,p=CR,s=S2,h=H1,front=1,sh=8,hw=6,slv=.8); T(NV,3,'M38 40L56 60'); F('M26 52Q46 44 68 52V74Q46 82 26 74Z','#c9783c'); T(CR,1.8,'M32 51L40 76L47 49L54 76L62 51'); E(26,63,5,11.4,'#ffeccd'); E(68,63,5,11.4,'#ffeccd'); L('#8a4a2a',3,(18,60),(24,70)); L('#8a4a2a',3,(76,50),(71,60)); C(19,59,4.4,S2); C(75,51,4.4,S2)
@scene('flute')
def _():
    bg('#a9dcf5'); R(0,0,30,100,'#8cc8e8'); R(5,16,20,30,WH,2); T(BL,2,'M9 24H21M9 30H21M9 36H17'); man((38,40),(38,56),(35,130),((62,66),(68,48)),((54,72),(82,50)),t=OR,p=OR,s=S4,h=H1,hs='pony',r=15,tw=27,aw=8.6); L(GY,5,(49,46),(98,42)); L(WH,1.8,(50,45),(97,41)); [C(x,y,1.5,BK) for x,y in ((66,44.6),(72,44.1),(78,43.6),(84,43.1))]; C(69,48,4.6,S4); C(82,47,4.6,S4)
@scene('piano')
def _():
    bg('#5a2f7d','#8a4a2a',84); C(74,20,14,'#ffe08a'); man((24,30),(25,43),(23,66),((38,56),(48,58)),((38,58),(50,62)),((40,70),(42,90)),((40,72),(44,92)),t=CR,p=BK,s=S5,h=H6,slv=.9); R(12,72,22,5,RE,2); L(BK,3,(16,76),(14,94)); L(BK,3,(30,76),(32,94)); F('M56 58V30Q60 10 80 16Q98 22 98 34V58Z',BK); T('#4a3f86',2.6,'M62 52V32Q66 18 80 22'); R(46,58,54,14,BK,2); R(46,60,20,4,WH); T(BK,1.4,'M50 60V64M54 60V64M58 60V64M62 60V64'); L(BK,4.4,(58,72),(58,96)); L(BK,4.4,(94,72),(94,96))
@scene('sitar')
def _():
    bg('#ff9a6a','#8a2f5c',78); E(50,90,44,8,'#d9476a'); man((42,28),(42,41),(42,72),((58,50),(62,38)),None,t=YE,p=WH,s=S2,h=H1,front=1,sh=8,hw=8,slv=.7); L(CR,10.5,(34,78),(14,86),(40,90)); L(CR,10.5,(54,78),(74,86),(46,90)); L('#a8521f',6.4,(34,74),(86,14)); T(CR,1.2,'M36 70L84 14'); [C(x,y,1.8,YE) for x,y in ((80,14),(74,20),(68,27),(62,34))]; C(31,76,11.4,'#d9762f'); C(28,73,3.4,'#ffc08a'); C(86,14,4.4,'#a8521f'); L(S2,6.4,(34,47),(22,60),(34,68)); C(61,41,4,S2)
@scene('tabla')
def _():
    bg('#14998f','#c9356a',78); F('M8 0H92L100 40Q50 58 0 40Z','#1fb3a6'); E(50,92,46,8,'#e8607e'); man((50,26),(50,39),(50,68),((32,54),(32,66)),((68,54),(68,66)),t=WH,p=WH,s=S4,h=H1,front=1,sh=9,hw=9,slv=.7); L('#ffe08a',11,(36,72),(12,84),(34,88)); L('#ffe08a',11,(64,72),(88,84),(66,88)); F('M20 70H44L42 90Q32 95 22 90Z',GY); E(32,70,12,4.4,'#fff6dc'); E(32,70,5,2,BK); F('M56 68H80L84 90Q68 96 53 90Z','#b9713a'); E(68,68,12,4.4,'#fff6dc'); E(68,68,5,2,BK); C(30,66,4.4,S4); C(70,64,4.4,S4)
@scene('violin')
def _():
    bg('#ffe2a0'); C(88,10,30,'#ffd06a'); man((40,38),(40,55),(40,130),((62,70),(76,48)),None,t=NV,p=NV,s=S5,h=H3,front=1,sh=13,hw=12,aw=8.6,r=14.6,slv=.8); O.append('<g transform="translate(58 52) rotate(-16)">'); F('M-13 0C-13 -8 -4 -9 -1 -5C2 -10 13 -9 13 0S2 10 -1 5C-4 9 -13 8 -13 0Z','#d9762f'); F('M-12 3C-9 8 -4 8 -1 5C2 10 13 9 13 0C9 5 -6 5 -12 3Z','#a8521f'); L(BK,3,(2,0),(33,0)); C(34,0,3,'#a8521f'); O.append('</g>'); L('#ffe9bd',2.2,(50,20),(72,78)); L(NV,9.6,(28,62),(24,86),(50,84)); L(S5,8,(50,84),(69,74)); C(70,73,4.6,S5); C(80,46,4.4,S5)
# ------------------------------------------------------------------ together (4, haircut is a big patch)
@scene('marching band')
def _():
    bg('#a9e4ff','#9aa3ba',76); tree(10,77,36); tree(92,77,30,'#3f9f5a'); T(WH,2.4,'M0 94H100')
    for i,x in enumerate((20,49,78)): shade(x+2,92,12); man((x,36),(x,46),(x-1,62),((x+9,54),(x+14,50)),((x+7,52),(x+13,56)),((x-6,74),(x-10,88)),((x+8,68),(x+10,82)),t=RE,p=WH,s=(S1,S5,S3)[i],h=H1,hs='shako',hc=NV,shoe=BK,r=8.4,tw=12.5,aw=5,lw=6,slv=.9)
    C(35,60,8,CR); ring(35,60,8,BL,2.6); L(YE,3,(54,41),(68,45)); F('M66 40L74 38V52L66 49Z',YE); C(93,60,7,CR); ring(93,60,7,OR,2.6)
@scene('head massage')
def _():
    bg('#bfe6c8','#8a5a9a',86); R(8,14,18,26,'#8fd0a0',2); man((50,24),(50,37),(50,66),None,None,t=TE,p=TE,s=S2,h=H1,front=1,sh=12,hw=9,r=11); F('M26 100V72Q26 54 50 54T74 72V100Z',OR); man((50,56),(50,74),(50,104),None,None,t=LB,p=LB,s=S5,h=H6,hs='short',front=1,sh=13,hw=12,r=13,eye=0); T(BK,2,'M42 57q3 2.6 6 0M52 57q3 2.6 6 0'); T('#c2305a',2.2,'M46 64q4 3 8 0'); L(TE,9,(37,41),(26,50),(33,53)); L(TE,9,(63,41),(74,50),(67,53)); L(S2,7,(34,52),(41,47)); L(S2,7,(66,52),(59,47)); T(YE,2.4,'M24 34L18 30M76 34L82 30M20 44H12M80 44H88')
@scene('military parade')
def _():
    bg('#ffd49a','#b9a08a',78); R(0,52,100,26,'#e8b27a'); T('#d19a62',2,'M10 52V78M34 52V78M58 52V78M82 52V78')
    for i,x in enumerate((82,55,28)): shade(x,92,12); man((x,30),(x,40),(x-1,60),((x+8,48),(x+9,57)),((x-7,49),(x-13,54)),((x-3,74),(x-4,90)),((x+9,68),(x+20,78)),t='#2f7a5a',p='#2f7a5a',s=(S4,S2,S5)[i],h=H1,hs='cap',hc='#1f5a44',shoe=BK,r=8.6,tw=12.5,aw=5.4,lw=6.4,slv=.95,glove=WH); L(YE,2.2,(x-6,55),(x+6,55))
@scene('salsa')
def _():
    bg('#4a1f6a','#c2458a',82); C(20,16,9,'#ff9ccb'); C(80,12,7,YE); C(54,20,5,LB); E(52,90,42,7,'#e06aa8'); man((32,30),(33,42),(33,62),((46,36),(56,18)),((22,52),(26,62)),((26,76),(20,90)),((41,76),(46,90)),t=BK,p=BK,s=S3,h=H1,shoe=WH,slv=.8); man((68,34),(66,45),(63,62),((62,30),(57,18)),((80,48),(92,42)),((56,76),(54,90)),((70,76),(76,89)),t=RE,p=RE,s=S1,h=H1,hs='bun',d=-1,leg='bare',shoe=YE,toe=60); F('M56 56L72 54Q90 64 92 78Q78 74 66 80Q54 82 44 72Q54 68 56 56Z',RE); F('M70 56Q88 64 92 78Q82 75 74 77Z',dim(RE))
KIND={'sport':'archery|balance beam|baseball pitch|basketball shot|basketball dunk|bench press|biking|billiards|bowling|punching bag|speed bag|breaststroke|clean and jerk|cliff diving|cricket bowling|cricket shot|diving|fencing|field hockey|floor gymnastics|frisbee catch|front crawl|golf swing|hammer throw|high jump|horse race|horse riding|ice dancing|javelin|kayaking|long jump|parallel bars|pole vault|pommel horse|punch|rafting|rowing|shot put|skiing|jet ski|sky diving|soccer penalty|still rings|sumo|table tennis|tennis|discus|uneven bars|volleyball'.split('|'),
 'thing':'eye makeup|lipstick|blow dry hair|brushing teeth|cutting|hammering|hula hoop|jump rope|knitting|mixing batter|mopping|nunchucks|pizza tossing|shaving|skateboarding|soccer juggling|typing|writing on board|yo-yo'.split('|'),
 'body':'baby crawling|blowing candles|handstand push-ups|handstand walking|jumping jack|lunges|pull-ups|push-ups|rock climbing|rope climbing|swing|tai chi|trampoline|walking the dog|wall push-ups'.split('|'),
 'music':'drumming|cello|frame drum|dhol|flute|piano|sitar|tabla|violin'.split('|'),
 'pair':'marching band|head massage|military parade|salsa'.split('|')}
assert {k:len(v) for k,v in KIND.items()}=={'sport':49,'thing':19,'body':15,'music':9,'pair':4} and sorted(sum(KIND.values(),[]))==sorted(SC)
# ================================================================== the five big patches (box 110 x 90, surf 141 x 90)
def note(x,y,c_,k=1): T(c_,2.2*k,f'M{f1(x+3*k)} {f1(y)}V{f1(y-12*k)}Q{f1(x+8*k)} {f1(y-10*k)} {f1(x+8*k)} {f1(y-5*k)}'); E(x,y,3.6*k,2.7*k,c_,-20)
def big_surf():
    bg('#9fe0ff'); C(26,22,22,'#c4eeff'); C(26,22,14,'#ffe98a'); F('M0 60Q12 47 28 53Q42 58 56 62V70H0Z','#3f9f7a')
    F('M0 62Q30 56 60 62Q72 65 84 70V90H0Z','#2a9fcf')
    F('M141 0H112C92 0 74 8 66 24C62 34 64 42 70 47C74 34 88 27 100 32C116 40 114 58 96 66C72 76 34 66 0 74V90H141Z','#1c86c4')
    F('M100 32C116 40 114 58 96 66C84 71 70 71 58 70C78 66 92 58 94 46C95 39 90 33 84 31C89 29.6 95 30 100 32Z','#0f5f96')
    T('#5cc0ea',2.6,'M124 6C132 28 126 58 100 74M137 14C142 42 132 68 104 82M108 8C120 16 126 30 122 44M20 80Q56 74 84 78')
    F('M112 0C92 0 74 8 66 24C62 34 64 42 70 47C70 41 73 37 77 34C73 34 72 30 75 27C72 24 76 19 80 20C79 15 86 11 90 13C92 7 104 5 110 7C113 3 121 .5 131 -1Z',WH)
    for x,y,r_ in ((60,38,2.4),(56,30,1.8),(63,49,2),(57,45,1.4),(70,53,2.4),(76,50,1.6)): C(x,y,r_,WH)
    F('M78 91C75 80 85 75 91 79C92 69 104 67 108 74C111 64 125 64 128 72C133 67 141 69 143 74V91Z',WH); F('M84 91C84 85 91 83 95 86C98 79 107 79 110 84C114 77 124 78 127 83C132 79 139 81 143 85V91Z','#c9ecfb')
    O.append('<g transform="rotate(-7 52 80)">'); E(52,81,35,5,'#ff8a3d'); E(50,79.4,31,2.8,'#ffd23f'); L(WH,1.6,(24,79.4),(76,79.4)); O.append('</g>')
    man((47,25),(49,38),(56,56),((36,40),(24,33)),((62,46),(76,40)),((41,62),(41,79)),((69,62),(65,76)),t='#ff5c8a',p='#7d4fe0',s=S2,h=H1,hs='short',d=-1,shoe=None,leg='shorts',slv=0,tw=16,aw=6.8,lw=8.4,tilt=-6,r=11)
    T(WH,2.4,'M8 82q6 -5 12 0t12 0M100 84q6 -4 11 0')
def big_haircut():
    bg('#2f9f92','#7a3f8f',72); T('#3fb3a5',5,'M8 0V72M26 0V72M84 0V72M102 0V72')
    R(8,8,42,48,'#ffd23f',5); R(11.5,11.5,35,41,'#d9f7ff',3); T(WH,3,'M16 26L28 15M16 36L36 17'); [C(x,y,2.5,'#fff6c8') for x,y in ((8,12),(8,24),(8,36),(8,48),(50,12),(50,24))]
    R(4,60,40,4,BR,1); R(8,49,6,11,PK,1.6); R(9.4,45,3.2,4,BK); R(17,52,7,8,LB,1.6); R(27,47,5,13,YE,1.6); R(28.4,44,2.2,3,RE)
    R(35,44,34,52,'#e8394f',9); R(39,48,26,40,'#b92a45',6)
    F('M52 46C38 50 26 62 22 92H84C80 62 66 50 52 46Z','#eafcff'); F('M52 46C56 60 60 76 60 92H84C80 62 66 50 52 46Z','#c5e6f3'); T(PK,3.4,'M44 51C36 62 33 76 32 92M52 49C51 62 51 76 51 92M60 51C67 62 70 76 71 92')
    F('M36 30C28 40 32 56 38 60C42 56 44 50 43 42L42 28Z',H5); C(52,33,14,S5); F('M38 32C34 12 66 10 66 30C62 24 58 21 52 21C47 23 41 26 38 32Z',H5); T('#ec8a6a',2.2,'M42 21Q47 16 54 16'); T('#ec8a6a',2,'M37 40Q35 48 37 54')
    C(47,35,2,BK); C(57,35,2,BK); T(BK,1.7,'M47 41.6q5 4 10 0'); E(42.6,39.6,3,2.1,'#ff8fa8'); E(61.4,39.6,3,2.1,'#ff8fa8'); T(dim(H5),1.7,'M44 30.4q3 -2 5 -.6M55 29.8q3 -1.4 5 .6')
    man((88,24),(89,38),(91,72),((74,44),(70,30)),((74,56),(66,46)),None,None,t='#ffd23f',p=NV,s=S1,h=H1,hs='bun',d=-1,tw=22,aw=7.6,r=12.4,slv=.5)
    F('M80 46H98L101 92H77Z','#ff8a3d'); F('M91 46H98L101 92H93Z','#d96a24'); L('#ffd23f',7,(88,42),(89,50)); LL(S1,7.4,(80,50),(73,52),(66,46)); L(S1,7.4,(84,49),(80,51)); L('#ffd23f',9.4,(86,46),(80,50.6))
    L('#dfe6f7',2.8,(69,27),(56,17)); L('#dfe6f7',2.8,(68,31),(53,24)); ring(72,26,3,RE,2.2); ring(72,33,3,RE,2.2); F('M54 47L68 41L70 45L56 51Z',BK); T(BK,1.4,'M56 51l1 3M59 49.6l1 3M62 48.4l1 3M65 47l1 3')
    [T(H5,2,f'M{x} {y}q2 -3 4 -1') for x,y in ((28,70),(40,78),(57,66),(66,80),(48,62))]; T(H5,2.4,'M8 82q3 -4 6 -1M90 86q2 -3 5 -1M16 88q3 -3 5 0')
def big_guitar():
    bg('#5b3aa0','#c9476f',74); T(BK,1.4,'M0 7Q28 19 55 8T110 8'); [C(x,y,3.2,q) for x,y,q in ((8,11,YE),(23,15,PK),(38,14,LB),(68,8,YE),(84,11,OR),(100,11,LB))]
    R(5,24,21,26,'#ff8a3d',1.6); C(15.5,36,7,'#ffe98a'); R(83,22,22,18,'#7fd8ff',1.6); F('M83 40L90 30L96 36L100 32L105 40Z',GR); R(0,50,110,30,'#7fd8ff',9); R(0,50,110,8,'#a9e8ff',4); F('M0 72H110V90H0Z','#4aa9d8'); T('#2f86b8',2,'M56 58V72')
    L('#e8394f',9,(4,66),(16,58)); F('M88 52L108 46L110 64L94 70Z',YE); T('#e09a1a',2,'M92 55L106 51M94 61L108 57')
    man((52,23),(52,37),(50,68),None,None,None,None,t='#2fae6a',p=NV,s=S3,h=H2,hs='afro',front=1,sh=11,hw=10,tw=22,r=12); LL(NV,12,(41,70),(22,76),(48,84)); LL(NV,12,(59,70),(84,76),(58,84)); L(WH,6,(50,84),(58,87)); L(WH,6,(54,83),(46,87))
    O.append('<g transform="translate(60 63) rotate(-24)">'); F('M-10 -13C0 -13 1 -9.6 8 -9.6C16 -9.6 19 -5 19 0S16 9.6 8 9.6C1 9.6 0 13 -10 13C-20 13 -24 7 -24 0S-20 -13 -10 -13Z','#d9762f'); F('M-24 1C-24 8 -20 13 -10 13C0 13 1 9.6 8 9.6C16 9.6 19 5 19 0C14 5 4 4 -4 7S-20 8 -24 1Z','#a8521f'); T('#ffd9a0',1.4,'M-20 -6Q-17 -10.6 -10 -11'); C(2,0,5,BK); R(-14,-4,3,8,BK,1); R(6,-2.3,42,4.6,'#6b3520',1); [L('#ffe9bd',1,(x,-2),(x,2)) for x in (24,30,36,42)]; R(47,-3.6,11,7.2,'#a8521f',2); [C(x,y,1.3,YE) for x,y in ((50,-4.6),(55,-4.6),(50,4.6),(55,4.6))]; T(CR,.9,'M-12 -1.4H47M-12 1.4H47'); O.append('</g>')
    LL(S3,7,(41,44),(26,58),(52,66)); LL('#2fae6a',9.4,(41,43),(33,51)); C(54,65.4,4.4,S3); LL(S3,7,(63,44),(86,60),(91,51)); LL('#2fae6a',9.4,(63,43),(74,52)); C(91,49.6,4.4,S3); T(dim(S3,.25),1.2,'M89 47.6L93.6 49.2M88.6 50.4L93 52')
    note(77,20,'#7fd8ff',1.1); note(98,64,WH,.9)
def big_juggle():
    bg('#ffb45e','#8a4a7a',76); R(4,18,30,4,BR); R(4,42,26,4,BR); R(6,6,8,12,RE,1); R(15,4,6,14,TE,1); R(22,8,8,10,BL,1); R(7,30,12,12,YE,1); R(21,34,7,8,PK,1); F('M80 30H106V76H80Z','#ffe1a8'); R(83,33,20,16,'#7fd8ff',1); L(WH,2,(93,33),(93,49)); R(76,57,34,3,BR,1)
    F('M88 57C84 48 92 46 90 40C98 44 98 50 95 57Z',GR); R(86,52,12,6,'#e8394f',1); C(10,58,5.4,LB); F('M14 62L20 47L27 61Z',PK); L('#7d4fe0',4,(4,60),(1,50)); Q('#d9924f',(0,61),(30,61),(28,84),(0,84)); Q('#b9713a',(0,61),(30,61),(29.4,66),(0,66)); Q('#ecb876',(30,61),(36,67),(33,69),(29,64))
    shade(56,86,24); man((56,33),(56,46),(56,63),((38,54),(33,45)),((74,54),(79,45)),((48,74),(45,85)),((64,74),(67,85)),t='#7d4fe0',p='#27367d',s=S5,h=H4,hs='bun',front=1,sh=9,hw=6,tw=19,r=12,aw=7,lw=8.6,shoe=RE); T(YE,2.4,'M47 56H65M47.6 62H64.4')
    T('#fff0c8',2,'M33 36C36 14 48 6 57 6S76 14 79 34'); 
    for x,y,q in ((33,37,RE),(37,18,LB),(56,8,PK),(75,18,GR),(79,37,YE)): C(x,y,6,dim(q,.22)); C(x-.7,y-.7,5.2,q); C(x-2.4,y-2.6,1.6,WH)
    C(33,46,4.6,S5); C(79,46,4.6,S5)
def big_squat():
    bg('#fff0b8','#d9764a',72); R(64,8,36,30,WH,2); R(67,11,30,24,'#7fd8ff',1); F('M67 35V27Q76 20 84 28T97 25V35Z',GR); L(WH,2.4,(82,11),(82,35)); L('#c2603a',2,(0,80),(110,80)); L('#c2603a',2,(0,87),(110,87))
    R(78,46,40,30,'#17a398',8); R(74,56,40,22,'#1fc0b0',7); F('M96 48L110 46V60L98 60Z','#ff5c8a'); R(12,46,12,26,'#ff8a3d',2); F('M18 46C4 40 8 28 6 22C16 26 17 34 18 46C20 30 28 28 32 26C31 36 26 42 18 46Z',GR); T(dim(GR),1.6,'M18 46Q14 34 9 26M18 46Q24 36 30 28')
    E(50,83,34,5,'#7d4fe0'); E(50,82,30,3.6,'#a78bff')
    man((49,21),(51,34),(63,55),((38,41),(24,41)),((40,43),(25,44)),((42,55),(47,79)),((38,57),(41,81)),t='#e8394f',p='#27367d',s=S4,h=H1,hs='short',d=-1,leg='shorts',shoe=WH,tw=18,aw=7,lw=9.4,r=12,slv=.32,tilt=-4); T(YE,3.2,'M40.6 15.6Q49 11.6 60 17.6')
    D='#8a5a4a'; L(D,5,(84,72),(85,82)); L(dim(D),5,(92,74),(94,82)); E(90,68,10,11,D); E(83,54,8,7.4,D); F('M78 50L75 41L84 47Z',D); F('M86 47L92 40L91 52Z',dim(D)); C(80,53.6,1.7,BK); C(86,53.6,1.7,BK); C(83,56.8,1.5,'#ff8fa8'); T(CR,1.1,'M77 57L70 55.4M77 58.6L70.6 59.4M89 57L96 55.4M89 58.6L95.4 59.4'); T(YE,2.4,'M77.6 48.4Q84 45.4 90 48.8'); T(D,4.4,'M99 74Q108 70 104 60')
BIG={'surf':(big_surf,141),'haircut':(big_haircut,110),'guitar':(big_guitar,110),'juggle':(big_juggle,110),'squat':(big_squat,110)}
GL,GS='#ffffff','#cfc4ea'
def fade(col,o=.5):
    i=s._id('f'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0%" stop-color="{col}" stop-opacity="{o}"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
s.defs.append('<clipPath id="cfsq"><rect width="100" height="100"/></clipPath><clipPath id="cfsq3"><rect width="110" height="90"/></clipPath><clipPath id="cfsq4"><rect width="141" height="90"/></clipPath>')

# ------------------------------------------------------------------ which patch goes where (exact counts: 50 + 20 + 16 + 10 + 5 = 101)
def region(u,v):
    if u<=6 and v<=6 or u<=5: return 'sport'
    if v<=2: return 'music' if u<=12 else 'pair'
    if v==3 and u>=12: return 'pair'
    if v<=6: return 'thing' if u<=11 else 'body'
    return 'thing' if u<=9 else 'body'
BIGAT={'surf':(1,2,4,3,'sport','Sports'),'guitar':(8,0,3,3,'music','Music'),'haircut':(13,0,3,3,'pair','Together'),'juggle':(8,4,3,3,'thing','With things'),'squat':(13,4,3,3,'body','Body moves')}
taken={(u+i,v+j) for u,v,w,h,_,_ in BIGAT.values() for i in range(w) for j in range(h)}
cells={k:[] for k in TYPE}
for v in range(9):
    for u in range(16):
        if (u,v) not in taken: cells[region(u,v)].append((u,v))
assert {k:len(a) for k,a in cells.items()}=={'sport':49,'thing':19,'body':15,'music':9,'pair':4}
order={k:list(KIND[k]) for k in KIND}
for k in order: random.Random('q'+k+'7').shuffle(order[k])

# ------------------------------------------------------------------ the room
s.rect(-2,-2,1604,1004,s.grad('#0b2f38','#14514f','#1d6a58',angle=20))
for x in range(-40,1640,118): s.rect(x,-2,5,870,'#0b2b33',opacity=.55); s.rect(x+5,-2,3,870,'#2b7a68',opacity=.35)
s.circle(1440,470,470,fade('#f2e26b',.42))

# ------------------------------------------------------------------ rail, tabs, binding
def rail(u): x,y=Q3(u,0); return x,y-58/(1+KP*(1-u/16))
a,b=rail(-1.4),rail(16.62)
s.line(a[0],a[1]+13,b[0],b[1]+13,'#06222a',30,opacity=.45)
s.line(*a,*b,'#8a4a28',27); s.line(a[0],a[1]-3,b[0],b[1]-3,'#c97f42',19); s.line(a[0],a[1]-8,b[0],b[1]-8,'#f0b36a',5)
s.circle(b[0]+8,b[1],23,'#8a4a28'); s.circle(b[0]+5,b[1]-3,20,'#ffd23f'); s.circle(b[0]-1,b[1]-9,6,'#fff3c0')
s.path(quad(-.34,-.34,16.34,9.34,24),'#06222a',opacity=.5) if 0 else s.raw(f'<g transform="translate(16 24)" opacity=".5"><path d="{quad(-.34,-.34,16.34,9.34,24)}" fill="#041a20"/></g>')
for i,u in enumerate((.35,2.4,4.5,6.6,8.7,10.8,12.95,15.5)):
    (x0,y0),(x1,y1)=Q3(u-.27,-.1),Q3(u+.27,-.1); rx,ry=rail(u); w=(x1-x0)/2; an=math.atan2(y1-y0,x1-x0)
    s.path(f'M{f1(x0)} {f1(y0)}V{f1(ry-10)}Q{f1(x0)} {f1(ry-19)} {f1(x0+9)} {f1(ry-19)}H{f1(x1-9)}Q{f1(x1)} {f1(ry-19)} {f1(x1)} {f1(ry-10)}V{f1(y1)}Z','#ffe6ac'); s.path(f'M{f1(x1-w*.55)} {f1(ry-19)}H{f1(x1-9)}Q{f1(x1)} {f1(ry-19)} {f1(x1)} {f1(ry-10)}V{f1(y1)}H{f1(x1-w*.55)}Z','#e0b970')
s.path(quad(-.34,-.34,16.34,9.34,24),'#fff1c9'); s.path(quad(-.34,-.34,16.34,9.34,24),stroke='#d9a85c',sw=3)
d=''
def tri(p,q,r): return f'M{f1(p[0])} {f1(p[1])}L{f1(q[0])} {f1(q[1])}L{f1(r[0])} {f1(r[1])}Z'
for i in range(32):
    u=i/2
    for v0,v1 in ((-.03,-.27),(9.27,9.03)): d+=tri(Q3(u+.02,v0),Q3(u+.48,v0),Q3(u+.25,v1))
for i in range(18):
    v=i/2
    for u0,u1 in ((-.03,-.27),(16.27,16.03)): d+=tri(Q3(u0,v+.02),Q3(u0,v+.48),Q3(u1,v+.25))
s.path(d,'#1f8a76')
for i,u in enumerate((.35,2.4,4.5,6.6,8.7,10.8,12.95,15.5)):
    x,y=Q3(u,-.12); y-=7; q=['#f23d5e','#6fd0ff','#ff8a3d','#2fae9a'][i%4]; s.circle(x+1.5,y+3,12.5,darken(q,.4)); s.circle(x,y,12.5,q); s.circle(x,y,8.6,darken(q,.15)); [s.circle(x+a,y+b,1.7,'#231747') for a,b in ((-3,-3),(3,-3),(-3,3),(3,3))]

# ------------------------------------------------------------------ the small patches
M=.085
def mat(u0,v0,u1,v1,w,h,f=lambda p:p):
    A,B,D=f(Q3(u0,v0)),f(Q3(u1,v0)),f(Q3(u0,v1)); g=lambda z:('%.3f'%z).rstrip('0').rstrip('.')
    return f'matrix({g((B[0]-A[0])/w)} {g((B[1]-A[1])/w)} {g((D[0]-A[0])/h)} {g((D[1]-A[1])/h)} {f1(A[0])} {f1(A[1])})'
for k,col in TYPE.items():
    L_=cells[k]; s.path(''.join(quad(u-.006,v-.006,u+1.006,v+1.006,2) for u,v in L_),col)
    s.path(''.join(quad(u,v,u+1,v+1,2) for u,v in L_),stroke=darken(col,.26),sw=2.4)
s.raw('<g stroke-linecap="round" stroke-linejoin="round">')
where={}
for k in TYPE:
    for (u,v),n in zip(cells[k],order[k]):
        O.clear(); SC[n](); where[n]=(u,v); s.raw(f'<g transform="{mat(u+M,v+M,u+1-M,v+1-M,100,100)}"><g id="cfs{len(where)}" clip-path="url(#cfsq)">{"".join(O)}</g></g>')
s.raw('</g>')
ST={'sport':'#fff0d0','thing':'#ffe3ea','body':'#ffffff','music':'#b56a10','pair':'#efe8ff'}
for k,col in TYPE.items():
    s.path(''.join(quad(u+M,v+M,u+1-M,v+1-M) for u,v in cells[k]),stroke=darken(col,.42),sw=2.2)

# ------------------------------------------------------------------ the five big patches
def patch(n,f=lambda p:p):
    u,v,w,h,k,lab=BIGAT[n]; col=TYPE[k]; fn,bw=BIG[n]; m=.15; mb=.66
    P=lambda q: curve([f(z) for z in q])+'Z'
    edge=[Q3(u+w*i/6,v) for i in range(6)]+[Q3(u+w,v+h*i/6) for i in range(6)]+[Q3(u+w-w*i/6,v+h) for i in range(6)]+[Q3(u,v+h-h*i/6) for i in range(6)]
    s.path(P(edge),col); s.path(P(edge),stroke=darken(col,.3),sw=3)
    RICH[0]=1; BW[0]=bw; O.clear(); fn(); RICH[0]=0; BW[0]=100
    s.raw(f'<g transform="{mat(u+m,v+m,u+w-m,v+h-mb,bw,90,f)}" clip-path="url(#cfsq{"4" if bw>120 else "3"})" stroke-linecap="round" stroke-linejoin="round">{"".join(O)}</g>')
    A,B,C_,D=[f(Q3(*z)) for z in ((u+m,v+m),(u+w-m,v+m),(u+w-m,v+h-mb),(u+m,v+h-mb))]
    s.poly([A,B,C_,D],'none',stroke=darken(col,.42),sw=3)
    e=.065; E4=[f(Q3(*z)) for z in ((u+e,v+e),(u+w-e,v+e),(u+w-e,v+h-e),(u+e,v+h-e))]; s.path(curve(E4)+'Z',stroke=ST[k],sw=2.6,dash='9 7')
def patchlabel(n,f=lambda p:p):
    u,v,w,h,k,lab=BIGAT[n]; mb=.40                                  # the tails of p, g and y stay clear of the stitches
    a_,b_=f(Q3(u+.5,v+h-mb)),f(Q3(u+w-.5,v+h-mb)); x,y=(a_[0]+b_[0])/2,(a_[1]+b_[1])/2; an=math.degrees(math.atan2(b_[1]-a_[1],b_[0]-a_[0]))
    with s.at(x,y,1,an): s.label(0,0,lab,size=37,color=INK,weight=800)
for n in ('surf','guitar','haircut','juggle'): patch(n)

# soft folds of the cloth
for u0 in (1.0,4.7,8.4,12.1,15.8):
    a=[Q3(u0+.05*math.sin(j),-.34+9.68*j/12) for j in range(13)]; b=[Q3(min(16.34,u0+.62+.16*(j/12)),-.34+9.68*j/12) for j in range(13)]; s.path(curve(a+b[::-1])+'Z','#1b0f3b',opacity=.09)
    if u0>2: a=[Q3(u0-1.5,-.34+9.68*j/12) for j in range(13)]; b=[Q3(u0-.85-.14*(j/12),-.34+9.68*j/12) for j in range(13)]; s.path(curve(a+b[::-1])+'Z','#ffffff',opacity=.07)

for n in ('surf','guitar','haircut','juggle'): patchlabel(n)
# ------------------------------------------------------------------ the last patch, half sewn on
s.path(quad(13,4,16,7,6),'#06242b'); s.path(quad(13.09,4.09,15.91,6.91,6),stroke='#8fd6c4',sw=3,dash='10 9')
cx,cy=Q3(14.5,5.5); LA=math.radians(3.6); LK=.955
def lift(p): x,y=(p[0]-cx)*LK,(p[1]-cy)*LK; return cx+x*math.cos(LA)-y*math.sin(LA)+21,cy+x*math.sin(LA)+y*math.cos(LA)+8
sh=[lift(Q3(*z)) for z in ((13,4),(16,4),(16,7),(13,7))]; s.poly([(a+10,b+15) for a,b in sh],'#041a20',opacity=.42)
patch('squat',lift); patchlabel('squat',lift)
TH,THD='#f23d5e','#b81f45'
def zig(p0,p1,q0,q1,n,part=1):
    """big stitches across the gap: from the quilt edge p to the patch edge q"""
    pts=[]
    for i in range(int(n*part)+1): t=i/n; pts+= [lerp(p0,p1,t),lerp(q0,q1,min(1,t+.5/n))]
    s.path(curve(pts),stroke='#6d1030',sw=8,opacity=.35); s.path(curve(pts),stroke=TH,sw=5.4)
    for x,y in pts: s.circle(x,y,3.4,THD)
zig(Q3(12.90,6.8),Q3(12.90,4.1),lift(Q3(13.10,6.85)),lift(Q3(13.10,4.15)),6)
zig(Q3(13.15,3.90),Q3(15.9,3.90),lift(Q3(13.2,4.10)),lift(Q3(15.95,4.10)),7,.62)

# ------------------------------------------------------------------ the hoop with the number, on the wall
hx,hy=1447,146
s.path(f'M{hx-60} -4L{hx} {hy-122}L{hx+60} -4',stroke='#e8c08a',sw=5)
s.circle(hx+12,hy+17,121,'#041a20',opacity=.45); s.circle(hx,hy,121,'#8a4a28'); s.circle(hx-2,hy-3,117,'#e0a05a'); s.path(f'M{hx-104} {hy-30}A108 108 0 0 1 {hx-20} {hy-107}',stroke='#ffd9a0',sw=6); s.circle(hx,hy,101,'#a8622f'); s.circle(hx,hy,98,'#fff8e4')
s.rect(hx-15,hy-139,30,24,'#ffd23f',r=5); s.rect(hx+3,hy-139,12,24,'#d99a1a',r=4)
s.circle(hx,hy,89,'none',stroke='#1f8a76',sw=4); s.raw(s.out.pop().replace('/>',' stroke-dasharray="11 8" stroke-linecap="round"/>'))
s.label(hx,hy-17,'101',size=94,color='#c8234f',weight=900); s.label(hx,hy+39,'actions',size=37,color=INK,weight=800)

# ------------------------------------------------------------------ the workbench
TY=866
s.rect(-2,TY-16,1604,20,'#06222a',opacity=.5)
s.rect(-2,TY,1604,140,s.grad('#e8a25c','#cf8242')); s.rect(-2,TY,1604,9,'#ffd09a')
s.path('M0 902H250M330 890H610M700 905H1010M1120 893H1330M40 948H300M1180 958H1420M820 982H1180M0 986H200M1450 915H1600',stroke='#b96c30',sw=4,opacity=.7)
# cutting mat
s.poly([(372,884),(1128,884),(1196,1004),(300,1004)],'#0f5f58',opacity=.35); s.poly([(378,878),(1120,878),(1182,1004),(312,1004)],'#23a08a')
d=''.join(f'M{f1(378+742*i/14)} 878L{f1(312+870*i/14)} 1004' for i in range(1,14))+''.join(f'M{f1(378-66*q)} {f1(878+126*q)}H{f1(1120+62*q)}' for q in (.2,.45,.74)); s.path(d,stroke='#7fdcc4',sw=2.2,opacity=.55); s.path('M378 878H1120',stroke='#8ff0d6',sw=5)

# film: raw clips spill out of the basket and wait for the scissors
def smooth(P,n=14):
    out=[]; P=[P[0]]+P+[P[-1]]
    for i in range(1,len(P)-2):
        a,b,c_,e=P[i-1:i+3]
        for j in range(n):
            q=j/n; out.append(tuple(.5*(2*b[k]+(c_[k]-a[k])*q+(2*a[k]-5*b[k]+4*c_[k]-e[k])*q*q+(3*b[k]-a[k]-3*c_[k]+e[k])*q**3) for k in (0,1)))
    return out+[P[-2]]
def walk(P,step):
    """points every step units along the line: (x, y, angle)"""
    out=[]; need=0
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        d_=math.dist((x0,y0),(x1,y1)); a_=math.atan2(y1-y0,x1-x0)
        while need<=d_: out.append((x0+(x1-x0)*need/d_,y0+(y1-y0)*need/d_,a_)); need+=step
        need-=d_
    return out
def film(P,names,w=84,start=46,gap=70,shadow=(8,14)):
    W=walk(P,4); D_=lambda o: curve([(x-math.sin(a)*o,y+math.cos(a)*o) for x,y,a in W])
    s.raw(f'<g transform="translate({shadow[0]} {shadow[1]})">'); s.path(D_(0),stroke='#0a3a36',sw=w,cap='butt',opacity=.35); s.raw('</g>')
    s.path(D_(0),stroke='#231747',sw=w,cap='butt'); s.path(D_(-w*.42),stroke='#fff1c9',sw=7,cap='butt',dash='9 9'); s.path(D_(w*.42),stroke='#fff1c9',sw=7,cap='butt',dash='9 9')
    for i,n in enumerate(names):
        j=int((start+i*gap)/4)
        if j>=len(W): break
        x,y,a=W[j]; z=.56; tl,dk_=((9,0),(-8,.34),(0,0),(-12,0),(7,.28),(-6,0),(10,0))[i%7]
        s.raw(f'<g transform="translate({f1(x)} {f1(y)}) rotate({f1(math.degrees(a))}) scale({z}) translate(-50 -50)"><g clip-path="url(#cfsq)"><g transform="rotate({tl} 50 50) translate(-9 -9) scale(1.18)"><use href="#cfs{ID[n]}"/></g>'+(f'<rect width="100" height="100" fill="#120a30" opacity="{dk_}"/>' if dk_ else '')+'</g></g>')
ID={n:i+1 for i,n in enumerate(where)}
# scraps standing in the basket
def scrap(x,y,rot,n,z=.56,dk_=0,tl=0):
    with s.at(x,y,z,rot):
        s.rect(-52,-66,122,140,'#041a20',r=4,opacity=.35); s.rect(-61,-74,122,142,'#231747',r=4); s.path('M-53 -68V64M53 -68V64',stroke='#fff1c9',sw=8,cap='butt',dash='10 10')
        s.raw(f'<g transform="translate(-42 -58) scale(.84)"><g clip-path="url(#cfsq)"><g transform="rotate({tl} 50 50) translate(-9 -9) scale(1.18)"><use href="#cfs{ID[n]}"/></g>'+(f'<rect width="100" height="100" fill="#120a30" opacity="{dk_}"/>' if dk_ else '')+'</g></g>'); s.rect(-42,34,84,34,'#5a4a8a')
scrap(82,834,-19,'sky diving',.6,0,8); scrap(228,830,17,'brushing teeth',.6,.3,-9); scrap(154,822,-3,'swing',.62,0,-10)
film(smooth([(236,916),(246,850),(296,822),(348,850),(374,914),(436,950),(514,930),(592,902),(670,914),(738,936),(806,930)]),['walking the dog','skateboarding','baby crawling','horse riding','drumming','cliff diving','pizza tossing','mopping'],start=166,gap=69)
# basket
B_='M36 852L60 972Q63 988 80 988H252Q269 988 272 972L296 852Z'
s.ellipse(176,988,140,13,'#5a2a14',opacity=.4); s.path(B_,'#a8622f'); cp=s.clip(f'<path d="{B_}"/>'); s.raw(f'<g clip-path="{cp}">')
for r_ in range(6):
    for q in range(-1,8): s.rect(30+q*42+(21 if r_%2 else 0),856+r_*23,37,18,['#e8ad66','#d9934a'][(q+r_)%2],r=8); s.rect(36+q*42+(21 if r_%2 else 0),859+r_*23,24,4,'#ffd9a0',r=2)
s.path('M236 850H300V990H214Z','#5a2a14',opacity=.28); s.raw('</g>')
s.rect(24,836,284,28,'#8a4a28',r=14); s.rect(24,833,284,25,'#e8ad66',r=12); s.path(''.join(f'M{34+i*20} 855l12 -19' for i in range(14)),stroke='#b9743a',sw=5)

# scissors about to cut the film, lying flat on the mat
def scissors(x,y,rot,k=1,open_=13,sq=.7):
    for dx,dy,op in ((6,12,1),(0,0,0)):
        s.raw(f'<g transform="translate({x+dx} {y+dy}) scale({k} {k*sq:.3f}) rotate({rot})"'+(' opacity=".36"' if op else '')+'>')
        for sg in (1,-1):
            s.raw(f'<g transform="rotate({sg*open_})">'); q=(lambda c_:'#0a3a36') if op else (lambda c_:c_)
            s.path(f'M-196 {sg*2}L-20 {-sg*20}L30 {-sg*6}L34 {sg*14}L-24 {sg*9}Z',q('#eef3ff')); s.path(f'M-196 {sg*2}L-24 {-sg*2}L32 {sg*6}L34 {sg*14}L-24 {sg*9}Z',q('#9fb0d6'))
            if not op: s.raw('<g transform="translate(0 9)">'); s.path(f'M24 {sg*2}C70 {sg*6} 84 {sg*6} 104 {sg*20}',stroke='#a3214d',sw=25); s.path(f'M104 {sg*20}C150 {-sg*4} 206 {sg*6} 208 {sg*42}C210 {sg*80} 150 {sg*88} 118 {sg*64}C98 {sg*50} 94 {sg*32} 104 {sg*20}Z',stroke='#a3214d',sw=23); s.raw('</g>')
            s.path(f'M24 {sg*2}C70 {sg*6} 84 {sg*6} 104 {sg*20}',stroke=q('#e8447a'),sw=25); s.path(f'M104 {sg*20}C150 {-sg*4} 206 {sg*6} 208 {sg*42}C210 {sg*80} 150 {sg*88} 118 {sg*64}C98 {sg*50} 94 {sg*32} 104 {sg*20}Z',stroke=q('#e8447a'),sw=23)
            if not op: s.path(f'M112 {sg*16}C150 {-sg*4} 196 {sg*2} 204 {sg*28}',stroke='#ff9ab8',sw=7)
            s.raw('</g>')
        if not op: s.circle(0,0,13,'#5a6a98'); s.circle(-2,-2,10,'#cfd9f2'); s.line(-7,-4,3,1,'#5a6a98',3)
        s.raw('</g>')
scissors(902,938,1.5,.88,14.5,.64)

# one clip already cut out, flat on the bench
s.raw('<g transform="matrix(1.02 -.10 -.22 .80 1158 936)">'); s.rect(-36,-28,88,82,'#0a3a36',opacity=.35); s.rect(-46,-44,88,82,'#fff1c9',r=3); s.raw(f'<g transform="translate(-40 -38) scale(.76 .70)"><use href="#cfs{ID["hula hoop"]}"/></g></g>')
def button(x,y,r,col,sq=.62,rot=0):
    with s.at(x,y,1,rot):
        s.ellipse(4,r*.24,r,r*sq,'#5a2a14',opacity=.4); s.ellipse(0,r*.12,r,r*sq,darken(col,.32)); s.ellipse(0,0,r,r*sq,col); s.ellipse(0,0,r*.74,r*sq*.72,darken(col,.14)); s.path(f'M{f1(-r*.8)} {f1(-r*sq*.25)}A{f1(r*.84)} {f1(r*sq*.84)} 0 0 1 {f1(-r*.1)} {f1(-r*sq*.83)}',stroke=lighten(col,.55),sw=r*.11)
        for a_,b_ in ((-.24,-.2),(.24,-.2),(-.24,.26),(.24,.26)): s.ellipse(a_*r,b_*r*sq,r*.115,r*sq*.12,'#231747')
button(1256,902,35,'#6fd0ff'); button(1232,968,27,'#ffd23f',rot=8); button(1288,960,29,'#ff8a3d',rot=-6)

# ------------------------------------------------------------------ Chip on the giant spool
SX,ST=1447,772
s.ellipse(SX+12,972,168,17,'#5a2a14',opacity=.42)
s.path(f'M{SX-146} 930V950A146 20 0 0 0 {SX+146} 950V930Z','#a8622f'); s.path(f'M{SX+60} 930V967.6A146 20 0 0 0 {SX+146} 950V930Z','#8a4a28'); s.ellipse(SX,930,146,20,'#e8ad66')
BD=f'M{SX-112} {ST+14}V926A112 17 0 0 0 {SX+112} 926V{ST+14}Z'; s.path(BD,TH); cp=s.clip(f'<path d="{BD}"/>'); s.raw(f'<g clip-path="{cp}">'); s.rect(SX+50,ST,80,180,THD); s.rect(SX-92,ST,20,180,'#ff8fa5',opacity=.75)
s.path(''.join(f'M{SX-116} {ST+26+i*13}Q{SX} {ST+58+i*13} {SX+116} {ST+24+i*13}' for i in range(-2,11)),stroke='#8f1236',sw=3,opacity=.55); s.raw('</g>')
s.path(f'M{SX-140} {ST}V{ST+22}A140 23 0 0 0 {SX+140} {ST+22}V{ST}Z','#b9743a'); s.path(f'M{SX+56} {ST}V{ST+43}A140 23 0 0 0 {SX+140} {ST+22}V{ST}Z','#8a4a28'); s.ellipse(SX,ST,140,23,'#ffcf94'); s.ellipse(SX,ST,112,17,'#f2b873')
# geometry of Chip
CS,CX,CY,CR_=250,1449,566,-7; CC='#ffcb2e'; ca,sa=math.cos(math.radians(CR_)),math.sin(math.radians(CR_)); ck=CS/200
def BP(x,y): return CX+ck*(x*ca-y*sa),CY+ck*(x*sa+y*ca)
F1,F2=(1286,392),(1499,315); NA=math.degrees(math.atan2(F2[1]-F1[1],F2[0]-F1[0]))
arm_=darken(CC,.14)
# thread from the spool to the eye of the needle
for q_,w_ in ((THD,9),(TH,5.4)): s.path('M1560 296C1592 330 1560 400 1540 470C1510 580 1500 660 1528 716S1566 800 1548 842',stroke=q_,sw=w_)
s.ellipse(SX-2,ST+2,92,13,'#8a4a28',opacity=.5)
for sg,fx in ((-1,1396),(1,1492)):
    a_=BP(sg*40,92); s.path(f'M{f1(a_[0])} {f1(a_[1])}Q{f1((a_[0]+fx)/2+sg*9)} {f1((a_[1]+ST)/2-8)} {fx} {ST-16}',stroke=arm_,sw=21)
    s.path(f'M{fx-31} {ST+2}C{fx-34} {ST-30} {fx+4} {ST-36} {fx+17} {ST-22}C{fx+30} {ST-20} {fx+34} {ST-10} {fx+34} {ST+2}Z' if sg>0 else f'M{fx+31} {ST+2}C{fx+34} {ST-30} {fx-4} {ST-36} {fx-17} {ST-22}C{fx-30} {ST-20} {fx-34} {ST-10} {fx-34} {ST+2}Z','#ff5c8a'); s.rect(fx-36,ST-4,72,9,'#b8325a',r=4)
a_,b_=BP(-94,20),BP(94,20)
s.path(f'M{f1(a_[0])} {f1(a_[1])}C{f1(a_[0]-52)} {f1(a_[1]-30)} {F1[0]-22} {F1[1]+90} {F1[0]+2} {F1[1]+6}',stroke=arm_,sw=21); s.path(f'M{f1(b_[0])} {f1(b_[1])}C{f1(b_[0]+30)} {f1(b_[1]-66)} {F2[0]+74} {F2[1]+116} {F2[0]+4} {F2[1]+8}',stroke=arm_,sw=21)
n=len(s.out); s.chip(CX,CY,CS,pose='stand',mood='joy',color=CC,shadow=False,rotate=CR_,arms=False,look=(-5,-3)); del s.out[n+1:n+7]
# thimble hat
with s.at(CX,CY,ck,CR_):
    H_='M-42 -98L-34 -141Q-33 -150 -24 -150H24Q33 -150 34 -141L42 -98Z'; s.path(H_,'#cfdaf3'); s.path('M8 -150H24Q33 -150 34 -141L42 -98H16Z','#93a5cf'); s.path('M-27 -138L-31 -110',stroke='#ffffff',sw=6)
    for j,y in enumerate((-138,-126,-114)):
        for i in range(4): s.circle(-14+i*12+(5 if j%2 else 0),y,2.6,'#7587b8')
    s.rect(-50,-106,100,13,'#eef3ff',r=6); s.rect(10,-106,40,13,'#aab9dd',r=6)
# loose thread from the last stitch to the eye of the needle
for q_,w_ in ((THD,9),(TH,5.4)): s.path('M1193 437C1213 409 1240 390 1262 369C1288 345 1322 351 1362 338C1412 322 1442 296 1484 284C1516 275 1540 280 1545 299',stroke=q_,sw=w_)
# the huge needle
tip=(1158,438); NL=math.dist(tip,F2)+72
with s.at(tip[0],tip[1],1,NA):
    N_=f'M0 0L70 -6.5L{f1(NL-60)} -10Q{f1(NL)} -11 {f1(NL)} 0Q{f1(NL)} 11 {f1(NL-60)} 10L70 6.5Z'
    s.raw('<g transform="translate(5 12)" opacity=".35">'); s.path(N_,'#041a20'); s.raw('</g>')
    s.path(N_,'#f4f8ff',stroke='#33457f',sw=4); s.path(f'M0 0H{f1(NL)}Q{f1(NL)} 11 {f1(NL-60)} 10L70 6.5Z','#9db0d8'); s.path(f'M80 -2.6L{f1(NL-70)} -4.6',stroke='#ffffff',sw=4)
    s.rect(NL-44,-3.6,32,7.6,'#1b0f3b',r=3.8)
ex,ey=tip[0]+(NL-26)*math.cos(math.radians(NA)),tip[1]+(NL-26)*math.sin(math.radians(NA)); s.path(f'M{f1(ex)} {f1(ey+2)}Q{f1(ex+18)} {f1(ey-16)} {f1(ex+34)} {f1(ey+3)}',stroke=TH,sw=5.4)
def fist(x,y,k,ang,flip=1):
    """a white glove closed around a rod that runs along ang"""
    with s.at(x,y,k,ang):
        s.ellipse(2,7*flip,22,20,GS); s.ellipse(0,5*flip,21,18.5,GL)
        for i in range(4): s.rect(-22.5+i*11,-17,12,32,GS,r=6); s.rect(-22+i*11,-18,10.4,31,GL,r=5.2)
        s.path(f'M-20 {13*flip}Q-4 {23*flip} 12 {17*flip}',stroke=GS,sw=10); s.path(f'M-20 {11.5*flip}Q-4 {21*flip} 12 {15.5*flip}',stroke=GL,sw=8.4)
fist(*F1,1.1,NA); fist(*F2,1.1,NA)
s.save('/home/user/sky-book/art/'+KEY+'.svg')
