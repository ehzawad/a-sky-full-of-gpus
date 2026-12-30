import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import numpy as np

s=Scene('wyoming-katariya-2','desert',title='One plan, three kites',
  desc='Three giant kites with the same frame fly over a red desert. Their sails show cars from above, walkers at a slant and walkers from above, all joined by lines. Wind full of example pictures lifts two of them. The third gets only three pictures and sags to the ground. Chip holds the one plan they were all built from.')
c=s.c; cos,sin,rad,pi=math.cos,math.sin,math.radians,math.pi; R=random.Random(9)
INK=c.ink; YEL='#ffd23f'; RED='#e3203f'; WHITE='#ffffff'; TEAL=c.d; CREAM='#fff5e6'
def pd(pts,close=False): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if close else '')
def curve(pts,n=24):
    """smooth line through points"""
    p=[np.array(q,float) for q in pts]; p=[2*p[0]-p[1]]+p+[2*p[-1]-p[-2]]; out=[]
    for a,b,d,e in zip(p,p[1:],p[2:],p[3:]):
        for t in np.linspace(0,1,n,endpoint=False): out.append(tuple(.5*((2*b)+(-a+d)*t+(2*a-5*b+4*d-e)*t*t+(-a+3*b-3*d+e)*t**3)))
    out.append(tuple(p[-2])); return out
def along(pts,step,start=0):
    """points every step units along a line, with their direction"""
    q=np.array(pts); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; out=[]; u=start
    while u<d[-1]: x,y=np.interp(u,d,q[:,0]),np.interp(u,d,q[:,1]); x2,y2=np.interp(u+2,d,q[:,0]),np.interp(u+2,d,q[:,1]); x1,y1=np.interp(max(0,u-2),d,q[:,0]),np.interp(max(0,u-2),d,q[:,1]); out.append((float(x),float(y),math.atan2(y2-y1,x2-x1))); u+=step
    return out

# ================================================================== a bright desert noon
s.rect(-2,-2,1604,900,s.grad('#1b66cc','#3b97e6','#7fcbf7','#cfc2f0','#ffc6a4','#ffbd78'))
sx,sy=64,56; d=''
for k in range(24): a0,a1=2*pi*(k+.2)/24,2*pi*(k+.7)/24; d+=pd([(sx,sy),(sx+2000*cos(a0),sy+2000*sin(a0)),(sx+2000*cos(a1),sy+2000*sin(a1))],True)
s.path(d,'#ffffff',opacity=.1)
for r,o in ((150,.25),(112,.4),(78,1)): s.circle(sx,sy,r,'#ffe88a' if o<1 else '#ffd93b',opacity=o)
s.cloud(1232,262,210,'#ffffff',.95); s.cloud(1500,170,300,'#ffffff',.95); s.cloud(668,60,170,'#ffffff',.9)

# ================================================================== the land behind
def butte(x,base,w,h,talus,col,n=6,seed=0,drop=0):
    """flat-topped rock: x = middle, w = top width, h = cliff height; lit on the left"""
    r=random.Random(seed); lt,dk=lighten(col,.3),darken(col,.3); top=base-talus-h; L=x-w/2; foot=base-talus
    f=[L+w*k/n+(r.uniform(-.22,.22)*w/n if 0<k<n else 0) for k in range(n+1)]
    s.path(f'M{f1(L-talus*1.7)} {base}Q{f1(L-talus*.5)} {f1(foot+talus*.45)} {f1(L-2)} {f1(foot-3)}H{f1(L+w+2)}Q{f1(L+w+talus*.5)} {f1(foot+talus*.45)} {f1(L+w+talus*1.7)} {base}Z',mix(col,lt,.4))
    s.path(f'M{f1(L+w*.6)} {f1(foot-3)}H{f1(L+w+2)}Q{f1(L+w+talus*.5)} {f1(foot+talus*.45)} {f1(L+w+talus*1.7)} {base}H{f1(L+w*.72)}Z',mix(col,dk,.4))
    for k in range(n):
        a,b=f[k],f[k+1]; q=b-a; sh=(k+.5)/n; ty=top+(drop if k>=n*.72 else 0)+r.choice((0,0,h*.035,h*.06)); fy=foot+r.uniform(-.02,.07)*h
        s.poly([(a-.6,ty),(b+.6,ty),(b+.6,fy),(a-.6,fy)],mix(mix(col,lt,.35),dk,max(0,sh-.25)))
        s.poly([(a,ty),(a+q*.42,ty),(a+q*.26,ty+(fy-ty)*.62),(a+q*.3,fy),(a,fy)],mix(lt,dk,max(0,sh-.4)*1.1))
        s.poly([(b-q*.24,ty),(b+.6,ty),(b+.6,fy),(b-q*.12,fy),(b-q*.2,ty+(fy-ty)*.5)],mix(col,dk,.35+.65*sh))
        s.rect(a-1,ty-2,q+2,max(4,h*.045),lighten(col,.46-.2*sh),r=2)
    for y,hh in ((.34,.045),(.66,.06)): s.rect(L,top+drop+(h-drop)*y,w,(h-drop)*hh,dk,opacity=.22)
s.poly([(-4,880),(-4,782),(60,776),(96,800),(210,802),(260,816),(470,816),(520,786),(640,782),(676,808),(840,812),(872,776),(1000,774),(1036,806),(1200,812),(1604,800),(1604,880)],'#c08ac8')
butte(946,874,150,120,40,'#d96a48',6,8,drop=26); butte(1110,868,44,70,26,'#d96a48',3,2); butte(706,868,80,64,28,'#dd7a58',4,3)
def dune(pts,col,edge=None):
    d=f'M{pts[0][0]} {pts[0][1]}'
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]): d+=f'C{f1((x0+x1)/2)} {y0} {f1((x0+x1)/2)} {y1} {x1} {y1}'
    s.path(d+'V1004H-4Z',col)
    if edge: s.path(d,stroke=edge,sw=6)
dune([(-4,846),(300,858),(700,850),(1100,866),(1604,842)],'#f5a868','#ffd7a2')

# ================================================================== the kite: always the same frame
SHAPE=[(0,-250),(236,-146),(204,146),(0,268),(-204,146),(-236,-146)]
def loose(sag):
    """the edge of the sail; sag bends every side inward, as cloth does without wind"""
    d=f'M{SHAPE[0][0]} {SHAPE[0][1]}'
    for (x0,y0),(x1,y1) in zip(SHAPE,SHAPE[1:]+SHAPE[:1]): mx,my=(x0+x1)/2,(y0+y1)/2; L=math.hypot(mx,my); d+=f'Q{f1(mx-mx/L*sag*2)} {f1(my-my/L*sag*2)} {x1} {y1}'
    return d+'Z'
def kite(cx,cy,rot,scene,label,mood='happy',sag=0):
    edge=loose(sag)
    with s.at(cx+8,cy+13,1,rot): s.path(edge,NIGHT,NIGHT,13,opacity=.16)
    with s.at(cx,cy,1,rot):
        cp=s.clip(f'<path d="{edge}"/>'); s.raw(f'<g clip-path="{cp}">')
        s.rect(-250,-260,500,120,RED); s.rect(-250,140,500,140,YEL); s.path('M-250 168L-130 280H-190L-250 224ZM250 168L130 280H190L250 224Z',RED)
        w=s.clip('<rect x="-250" y="-146" width="500" height="292"/>'); s.raw(f'<g clip-path="{w}">'); scene(); s.raw('</g>')
        s.poly([(0,-260),(250,-260),(250,290),(0,290)],NIGHT,opacity=.1)
        if sag:                                                                       # folds of a limp sail
            for q in ('M-236 -146Q-190 -60 -206 40Q-176 -50 -196 -146Z','M236 -146Q184 -70 200 30Q168 -60 192 -146Z','M0 268Q-30 216 -96 190Q-20 206 0 240Q20 206 96 190Q30 216 0 268Z'): s.path(q,NIGHT,opacity=.2)
        s.raw('</g>')
        for x,y in ((236,-146),(204,146)): s.line(-x,y,x,y,'#8a5a1e',15); s.line(-x,y-2,x,y-2,'#e8b56a',9)
        s.path(edge,stroke=WHITE,sw=13); s.path(edge,stroke='#ff9f2e',sw=5)
        for x,y in SHAPE: s.circle(x,y,11,RED); s.circle(x-3,y-3,4,'#ff9aa8')
        ok=mood=='happy'; dy=0 if ok else 7                                          # a face, so that we see how each one feels
        for sg in (-1,1): x=sg*33; s.ellipse(x,-193+dy,14,17,WHITE); s.ellipse(x+(3 if ok else -2),-190 if ok else -181,8,11,NIGHT); s.circle(x+(0 if ok else -5),-195 if ok else -186,3.4,WHITE)
        if ok: s.path('M-15 -169Q0 -155 15 -169',stroke=WHITE,sw=6)
        else: s.path('M-12 -157Q0 -167 12 -157',stroke=WHITE,sw=6); s.path('M-48 -202l17 -9M48 -202l-17 -9',stroke='#6b0f2a',sw=6); s.path('M66 -194q-11 17 0 23q11 -6 0 -23Z','#bfeeff')
        w=text_w(label,36,700)+56; s.poly([(-w/2-22,122),(-w/2+16,122),(-w/2+16,176),(-w/2-22,176),(-w/2-8,149)],'#c98a1e'); s.poly([(w/2+22,122),(w/2-16,122),(w/2-16,176),(w/2+22,176),(w/2+8,149)],'#c98a1e')
        s.rect(-w/2,114,w,56,CREAM,r=8); s.label(0,142,label,size=36,color=INK)
def web(pts): s.path(''.join(f'M{f1(a[0])} {f1(a[1])}L{f1(b[0])} {f1(b[1])}' for i,a in enumerate(pts) for b in pts[i+1:]),stroke='#ffffff',sw=4.5,opacity=.85)
def node(x,y): s.circle(x,y,10.5,'#ffffff'); s.circle(x,y,7,'#ffb52e')
def ahead(pts,col=YEL):
    q=along(curve(pts,16),15,6)
    for x,y,a in q[:-1]: s.circle(x,y,4.8,col)
    x,y,a=q[-1]; s.poly([(x+11*cos(a),y+11*sin(a)),(x+9*cos(a+2.3),y+9*sin(a+2.3)),(x+9*cos(a-2.3),y+9*sin(a-2.3))],col,col,3)
# ---------- sail 1: cars from straight above
def topcar(x,y,ang,col):
    with s.at(x,y,1.06,ang):
        s.rect(-37,-14,80,40,NIGHT,r=13,opacity=.3); s.rect(-40,-20,80,40,col,r=13); s.path('M-40 8Q0 14 40 8a13 13 0 0 1 -14 12H-27a13 13 0 0 1 -13 -12Z',darken(col,.24))
        for u,v in ((34,-14),(34,9)): s.rect(u,v,6,6,'#fff3b0',r=2)
        for u,v in ((-40,-14),(-40,9)): s.rect(u,v,5,6,'#ff6a4a',r=2)
        s.rect(-25,-15,44,30,'#22305f',r=9); s.rect(-16,-14,24,28,lighten(col,.25),r=6); s.poly([(10,-13),(17,-11),(17,3),(10,4)],'#8fb4ea')
def sail1():
    s.rect(-250,-150,500,300,'#f08a4c'); s.path('M-250 -98Q0 -122 250 -98V108Q0 84 -250 108Z','#ffd29a'); s.path('M-250 -88Q0 -112 250 -88V98Q0 74 -250 98Z','#43306d')
    for y in (-25,36): s.path(f'M-250 {y+2}Q0 {y-22} 250 {y+2}',stroke=CREAM,sw=5,dash='26 20',cap='butt')
    for x,y,r in ((-190,-128,14),(-168,-131,10),(60,-134,13),(150,-126,12)): s.circle(x+3,y+4,r,'#a8443a',opacity=.4); s.circle(x,y,r,'#2f9c86'); s.circle(x-r*.3,y-r*.3,r*.45,'#6fcfae')
    p=[(-168,-62),(-152,58),(-34,-12),(52,-74),(92,44)]; web(p)
    ahead([(-120,-66),(-90,-67),(-58,-60)]); ahead([(-104,56),(-70,54),(-28,50)]); ahead([(14,-16),(60,-18),(116,-12)]); ahead([(100,-74),(136,-72),(186,-64)]); ahead([(140,44),(172,44),(198,46)])
    for (x,y),q,a in zip(p,('#ffcf33','#5fc8f0',RED,'#7fd8c4','#ff8f4a'),(3,-3,-5,2,0)): topcar(x,y,a,q)
    for q in p: node(*q)
# ---------- sail 2: walkers at a slant, as a camera on a lamp post sees them
def walker(x,y,k,dr,skin,hair,top,legs,long=False,bag=None):
    """a person seen from a little above; x,y = feet; dr = 1 walks right, -1 left"""
    with s.at(x,y,k,0,dr<0):
        s.path('M-8 2L10 -4L44 12Q50 20 38 20Z',NIGHT,opacity=.32)
        s.path('M-3 -30L-12 -4',stroke=darken(legs,.25),sw=11); s.path('M4 -30L13 -3',stroke=legs,sw=11); s.path('M-16 -1h10',stroke='#2b1838',sw=8); s.path('M11 0h11',stroke='#2b1838',sw=8)
        s.path('M9 -60L20 -42L25 -34',stroke=darken(top,.25),sw=9); s.circle(25,-33,4.8,darken(skin,.12))
        s.path('M-16 -62Q-17 -72 -5 -73H7Q18 -72 17 -61L13 -27Q0 -22 -13 -27Z',top); s.path('M17 -61L13 -27Q6 -24 0 -24Q8 -44 5 -73H7Q18 -72 17 -61Z',darken(top,.2))
        if bag: s.rect(-27,-66,16,31,bag,r=6); s.rect(-27,-52,16,5,darken(bag,.25))
        s.path('M-11 -60L-20 -42L-15 -33',stroke=top,sw=9); s.circle(-15,-32,4.8,skin)
        if long: s.path('M-20 -84Q-24 -62 -14 -56Q0 -52 8 -58V-84Z',hair)
        s.circle(1,-85,16.5,skin); s.path('M-16 -84C-20 -108 16 -112 17 -90C10 -97 0 -97 -4 -90C-6 -84 -11 -80 -16 -84Z',hair); s.circle(7,-84,2.2,NIGHT); s.circle(13.5,-84,2,NIGHT); s.path('M8 -77q4 3 7 0',stroke='#8a3a34',sw=2.4)
def sail2():
    s.rect(-250,-150,500,300,'#2a9aa8'); vx,vy=-10,-470
    for j,(y0,y1) in enumerate(((-150,-118),(-118,-78),(-78,-28),(-28,34),(34,112),(112,210))):
        for i in range(-7,8):
            if (i+j)%2: q=lambda u,y: vx+(u-vx)*(y-vy)/(112-vy); s.poly([(q(i*86,y0),y0),(q(i*86+86,y0),y0),(q(i*86+86,y1),y1),(q(i*86,y1),y1)],'#2387a0')
    s.path('M-250 -150H250V-126Q0 -138 -250 -122Z','#ffd29a'); s.path('M-250 -122Q0 -138 250 -126',stroke='#c98a5a',sw=5)
    s.ellipse(80,-94,28,8,NIGHT,opacity=.3); s.rect(56,-120,9,26,'#7a3f2a'); s.circle(60,-128,25,'#3aa77f'); s.circle(52,-134,11,'#7fd8a0')
    W=[(-168,44,1.2,1,SKIN[0],'#22132e','#f7f2ff','#5a3a8a',True,None),(-62,-24,.98,1,SKIN[1],'#d9772e','#ffcf33','#4b4fae',True,None),(180,-2,1.08,-1,SKIN[3],'#2a1230','#ff7ab8','#3a2a6e',False,None),(-2,103,1.24,1,SKIN[4],'#4a2a1e',RED,'#2b3f8f',False,'#ffcf33')]
    p=[(x,y-46*k) for x,y,k,*_ in W]; web(p)
    ahead([(-128,48),(-98,50),(-56,44)]); ahead([(-32,-22),(6,-26),(52,-20)]); ahead([(148,4),(122,12),(76,12)]); ahead([(40,100),(80,98),(130,92)])
    for w in sorted(W,key=lambda w:w[1]): walker(*w)
    for q in p: node(*q)
# ---------- sail 3: walkers from straight above
def topwalker(x,y,ang,skin,hair,top,extra=None):
    with s.at(x,y,1.3,ang):                     # faces right before turning
        s.ellipse(6,9,26,25,NIGHT,opacity=.3); s.rect(4,-14,24,10,'#2b1838',r=5); s.rect(-26,5,22,10,'#2b1838',r=5)
        s.path('M0 -24Q12 -30 20 -24',stroke=darken(top,.2),sw=10); s.circle(21,-23,5,skin); s.path('M0 24Q-10 30 -18 25',stroke=darken(top,.2),sw=10); s.circle(-19,25,5,skin)
        s.rect(-13,-29,26,58,top,r=13); s.path('M-13 6V16a13 13 0 0 0 26 0V6Q0 14 -13 6Z',darken(top,.22))
        if extra=='bag': s.rect(-27,-15,18,30,'#ffcf33',r=6); s.rect(-27,-3,18,6,'#c98a1e')
        if extra=='hat': s.path('M4 -13Q28 -14 30 0Q28 14 4 13Z','#a5162f'); s.circle(0,0,16,RED); s.path('M-13 9A16 16 0 0 0 15 4Q4 12 -13 9Z','#a5162f'); s.path('M-9 -8a11 11 0 0 1 9 -4',stroke='#ff9aa8',sw=4)
        else: s.circle(9,0,8,skin); s.circle(0,0,15,hair); s.path('M-7 -8a10 10 0 0 1 8 -3',stroke=lighten(hair,.35),sw=4)
def sail3():
    s.rect(-250,-150,500,300,'#7a55c0')
    for j in range(8):
        for i in range(8): s.rect(-252+i*68+(34 if j%2 else 0),-150+j*40,64,36,'#8a68cf' if (i*3+j)%4 else '#6d49b4',r=5)
    s.circle(4,-128,30,'#3aa77f'); s.circle(-4,-138,14,'#7fd8a0'); s.rect(-250,92,500,60,'#e6d8ff'); s.rect(-250,88,500,6,'#b9a0ea')
    p=[(-158,-66),(-126,46),(52,10),(146,-72)]; web(p)
    ahead([(-112,-72),(-84,-80),(-46,-84)]); ahead([(-80,50),(-48,52),(-4,60)]); ahead([(92,26),(120,40),(160,66)]); ahead([(104,-60),(76,-54),(40,-56)])
    topwalker(*p[0],-8,SKIN[1],'#5a2a1e','#ff8f4a'); topwalker(*p[1],8,SKIN[3],'#22132e','#7ff0cf','bag'); topwalker(*p[2],26,SKIN[2],'#3a2038','#5fc8f0','hat'); topwalker(*p[3],166,SKIN[4],'#d9772e','#ff7ab8')
    for q in p: node(*q)

# ================================================================== wind, made of example pictures
def breeze(pts,sw,op=.8,curl=0,turn=1.35):
    """one line of wind; curl = radius of the loop at its end, positive winds upward"""
    q=curve(pts); x,y=q[-1]; g=math.atan2(q[-1][1]-q[-3][1],q[-1][0]-q[-3][0]); d=pd(q)
    if curl:
        sg=1 if curl>0 else -1; r0=abs(curl); cx,cy=x+sg*r0*sin(g),y-sg*r0*cos(g); a0=math.atan2(y-cy,x-cx)
        for k in range(1,44): u=k/43; r=r0*(1-.62*u); a=a0-sg*2*pi*turn*u; d+=f'L{f1(cx+r*cos(a)+(1-r/r0)*0)} {f1(cy+r*sin(a))}'
    s.path(d,stroke='#ffffff',sw=sw,opacity=op)
K='wykat2'
s.defs.append(f'<g id="{K}cf"><rect x="-27" y="-21" width="60" height="48" rx="7" fill="{NIGHT}" opacity=".22"/><rect x="-30" y="-24" width="60" height="48" rx="7" fill="#ffffff"/></g>')
def symbol(name,draw):
    n=len(s.out); draw(); body=''.join(s.out[n:]); del s.out[n:]; s.defs.append(f'<g id="{K}{name}"><use href="#{K}cf"/>{body}</g>')
def carcard(col): s.rect(-25,-19,50,38,'#f08a4c',r=4); s.rect(-25,-13,50,26,'#43306d'); s.rect(-15,-9,31,18,col,r=6); s.rect(-9,-7,16,14,'#22305f',r=4); s.rect(-6,-6.5,8,13,lighten(col,.3),r=3)
def mancard(skin,top): s.rect(-25,-19,50,38,'#2a9aa8',r=4); s.path('M-3 6L-6 16M3 6L7 16',stroke='#2b1838',sw=5); s.rect(-8,-7,16,16,top,r=6); s.circle(0,-11,6.5,skin); s.path('M-7 -11a7 7 0 0 1 14 -1q-7 -4 -14 1Z','#3a2038')
def topcard(hair,top): s.rect(-25,-19,50,38,'#7a55c0',r=4); s.rect(-6,-15,13,30,top,r=6.5); s.circle(1,0,8,hair)
for i,q in enumerate(('#ffcf33','#5fc8f0',RED)): symbol(f'c{i}',lambda q=q: carcard(q))
for i,(a,b) in enumerate(((SKIN[1],RED),(SKIN[3],YEL),(SKIN[2],'#ffffff'))): symbol(f'm{i}',lambda a=a,b=b: mancard(a,b))
for i,(a,b) in enumerate((('#22132e','#ff8f4a'),('#5a2a1e','#7ff0cf'),('#d9772e',YEL))): symbol(f't{i}',lambda a=a,b=b: topcard(a,b))
def cards(pts,wide,n,kind,k0,k1,seed,u0=.04,u1=.92,keep=()):
    """n example pictures riding on a curve"""
    q=along(curve(pts),2); m=len(q); r=random.Random(seed); put=[]; tries=0
    while len(put)<n and tries<9000:
        tries+=1; u=r.uniform(u0,u1); x,y,g=q[int(u*(m-1))]; o=r.uniform(-.5,.5)*wide*(1-.35*u); x,y=x-sin(g)*o,y+cos(g)*o; k=k0+(k1-k0)*u
        if any(a<x<a+w and b<y<b+h for a,b,w,h in keep): continue                       # places left free for words
        if all(math.hypot(x-a,y-b)>47*(k+z)/2*1.16 for a,b,z in put):
            put.append((x,y,k)); s.raw(f'<use href="#{K}{kind}{len(put)%3}" transform="translate({f1(x)} {f1(y)}) rotate({f1(math.degrees(g)*.4+r.uniform(-24,24))}) scale({k:.2f})"/>')
    print(kind,len(put))
G1=[(-80,640),(30,560),(150,440),(300,330)]; G2=[(712,900),(690,800),(730,680),(850,500)]
for q,w,cu in (([(-20,300),(70,296),(150,270)],11,0),([(-20,392),(80,380),(200,330)],13,0),([(-20,520),(90,470),(220,380)],14,0),([(-20,640),(100,590),(250,470)],13,0),([(-20,716),(120,690),(262,610),(330,560)],11,26)): breeze(q,w,.75,cu)
cards(G1,250,25,'c',.98,.8,3)
for q,w,cu in (([(652,930),(628,810),(676,680),(800,540)],14,0),([(716,940),(700,830),(760,700),(880,560)],15,0),([(800,940),(790,850),(824,760),(872,716)],13,-20),([(640,900),(618,780),(640,640)],11,-22)): breeze(q,w,.8,cu)
cards(G2,200,17,'m',1.05,.84,16,.02,.86,((794,566,330,170),(590,640,58,300),(600,848,330,120)))
breeze([(936,900),(1006,816),(1082,752)],9,.85,-17)

# ================================================================== tails, strings, kites
def bow(x,y,a,col,k=1.):
    with s.at(x,y,k,math.degrees(a)): s.path('M0 0L-9 -21Q0 -27 9 -21ZM0 0L-9 21Q0 27 9 21Z',col); s.path('M0 0L-9 21Q0 27 9 21Z',darken(col,.22)); s.circle(0,0,5.5,'#ffffff')
def tail(pts,n=7):
    q=curve(pts); s.path(pd(q),stroke='#ffffff',sw=6); L=sum(math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(q,q[1:]))
    for k,(x,y,a) in enumerate(along(q,L/(n+.3),L/(n+.3)*.75)): bow(x,y,a,(RED,YEL,TEAL)[k%3],1.05)
def tip(cx,cy,rot): return cx-268*sin(rad(rot)),cy+268*cos(rad(rot))
K1,K2,K3=(398,284,7),(932,268,10),(1326,628,-17); t1,t2,t3=tip(*K1),tip(*K2),tip(*K3)
PX,PY,PR=452,784,3; eye=lambda u: (PX+u*cos(rad(PR))+112*sin(rad(PR)),PY+u*sin(rad(PR))-112*cos(rad(PR)))     # rings along the top edge of the plan
def string(pts,sw=4.5): q=curve(pts); s.path(pd(q),stroke='#ffe9c8',sw=sw+4,opacity=.6); s.path(pd(q),stroke='#8c1a3c',sw=sw)
string([eye(-112),((eye(-112)[0]+t1[0])/2-3,(eye(-112)[1]+t1[1])/2),t1]); string([eye(118),((eye(118)[0]+t2[0])/2,(eye(118)[1]+t2[1])/2+4),t2])
tail([t1,(414,608),(494,590),(548,632),(618,596)],6); tail([t2,(922,592),(972,566),(1014,592)],3)
kite(*K1,sail1,'Cars from above'); kite(*K2,sail2,'Walkers at a slant')
for k,(x,y,r) in enumerate(((968,850,-14),(1012,788,8),(1066,730,-6))): s.raw(f'<use href="#{K}t{k}" transform="translate({x} {y}) rotate({r}) scale(1.08)"/>')

# ================================================================== the hill
dune([(-4,905),(330,912),(760,930),(1130,904),(1604,918)],'#e8763f','#ffad6c')
ring=(PX+138*cos(rad(PR))-58*sin(rad(PR)),PY+138*sin(rad(PR))+58*cos(rad(PR)))
string([ring,(616,906),(684,948),(840,956),(1040,952),(1230,942),(1340,914),t3])
kite(*K3,sail3,'Walkers from above',mood='sad',sag=9)
tail([t3,(1430,924),(1478,916),(1508,942),(1464,968),(1408,962),(1352,974)],5)
dune([(-4,962),(420,968),(900,984),(1604,990)],'#cf5a3c','#f08f5e')

def sage(x,y,k,col='#2f9c86'):
    s.ellipse(x+10*k,y+3*k,34*k,8*k,'#7a2f2a',opacity=.35); d=''
    for a,b,q in ((-20,-10,13),(-6,-20,16),(11,-15,14),(23,-7,10),(0,-7,15)): d+=f'M{f1(x+(a-q)*k)} {f1(y+b*k)}a{f1(q*k)} {f1(q*k)} 0 1 0 {f1(2*q*k)} 0a{f1(q*k)} {f1(q*k)} 0 1 0 {f1(-2*q*k)} 0Z'
    s.path(d,darken(col,.18)); d=''
    for a,b,q in ((-21,-13,9),(-8,-24,11),(9,-19,9),(21,-10,6)): d+=f'M{f1(x+(a-q)*k)} {f1(y+b*k)}a{f1(q*k)} {f1(q*k)} 0 1 0 {f1(2*q*k)} 0a{f1(q*k)} {f1(q*k)} 0 1 0 {f1(-2*q*k)} 0Z'
    s.path(d,lighten(col,.18))
def rock(x,y,k,col='#b34a3a'):
    s.ellipse(x+12*k,y+2*k,40*k,8*k,'#7a2f2a',opacity=.35); s.poly([(x-34*k,y),(x-26*k,y-26*k),(x-4*k,y-38*k),(x+18*k,y-30*k),(x+36*k,y)],col); s.poly([(x-34*k,y),(x-26*k,y-26*k),(x-4*k,y-38*k),(x-2*k,y-14*k),(x-12*k,y)],lighten(col,.32)); s.poly([(x+36*k,y),(x+18*k,y-30*k),(x-4*k,y-38*k),(x+6*k,y-12*k),(x+12*k,y)],darken(col,.25))
def pear(x,y,k,flip=False):
    """prickly pear in flower"""
    with s.at(x,y,k,0,flip):
        s.ellipse(14,2,52,9,'#7a2f2a',opacity=.35)
        for cx,cy,rx,ry,a,col in ((0,-30,25,33,0,'#2a9a78'),(-31,-66,20,27,-28,'#36b089'),(28,-68,21,29,24,'#2a9a78'),(-4,-92,19,26,-4,'#3dbd93'),(52,-104,15,20,30,'#36b089')):
            with s.at(cx,cy,1,a): s.ellipse(0,0,rx,ry,col); s.path(f'M{rx*.35:.1f} {-ry*.93:.1f}A{rx} {ry} 0 0 1 {-rx*.3:.1f} {ry*.95:.1f}A{rx*1.5:.1f} {ry*1.4:.1f} 0 0 0 {rx*.35:.1f} {-ry*.93:.1f}Z',darken(col,.2)); s.path(f'M{-rx*.4:.1f} {-ry*.4:.1f}l-4 -5M{rx*.05:.1f} {-ry*.05:.1f}l-4 -5M{-rx*.35:.1f} {ry*.3:.1f}l-4 -5M{rx*.3:.1f} {-ry*.5:.1f}l-4 -5',stroke='#d9ffe9',sw=3)
        for fx,fy in ((-42,-92),(-6,-120),(42,-96),(62,-124)): s.circle(fx-5,fy,7,'#ff6f9c'); s.circle(fx+5,fy,7,'#e8508a'); s.circle(fx,fy-6,7,'#ff9abb'); s.circle(fx,fy-1,3.6,YEL)
def pdog(x,y,k,flip=False,point=False):
    """a prairie dog standing up to look"""
    q,d,l='#c98a52','#8f5a34','#ffe3b8'
    with s.at(x,y,k,0,flip):
        s.ellipse(10,1,36,7,'#7a2f2a',opacity=.35); s.path('M-16 -8Q-38 -4 -46 -22',stroke=d,sw=12); s.path('M-24 0C-32 -30 -22 -62 -6 -68H8C24 -62 30 -30 24 0Z',q); s.path('M24 0C30 -30 24 -62 8 -68Q16 -34 6 0Z',darken(q,.18)); s.path('M-10 -2C-14 -28 -8 -48 2 -50C12 -46 16 -26 12 -2Z',l)
        s.ellipse(-10,0,12,6,d); s.ellipse(14,0,12,6,d); s.circle(-13,-94,7,d); s.circle(13,-97,7,d); s.ellipse(2,-80,24,20,q); s.ellipse(14,-73,12,10,l); s.ellipse(2,-86,4.6,6,NIGHT); s.circle(1,-88,1.8,WHITE); s.ellipse(18,-86,4,5.6,NIGHT); s.circle(17,-88,1.6,WHITE); s.ellipse(17,-77,4.4,3.2,'#3a1f1a'); s.ellipse(15,-68,3.4,4,'#7a1f3a')
        s.path('M-12 -50Q-2 -36 8 -42',stroke=d,sw=8); s.path('M16 -50Q34 -60 40 -78',stroke=d,sw=8) if point else s.path('M16 -50Q16 -38 6 -36',stroke=d,sw=8)
for x,y,k in ((26,952,1.),(640,958,.8),(1150,936,.75),(1596,930,1.1)): sage(x,y,k,'#3aa77f')
for x,y,k in ((596,968,.8),(1118,966,.75)): rock(x,y,k)
s.path('M1168 968Q1190 946 1240 948T1330 968Z','#b34a3a'); s.ellipse(1250,960,34,9,'#4a1a2a')
pdog(1206,972,.92,point=True); pdog(1296,976,.82)
pear(948,990,.74); pear(1588,1012,1.08,True)
# ================================================================== Chip and the one plan
CX,CY,CS=196,792,250; COL=TEAL
s.path(f'M{PX-128} {PY-60}C{PX-132} {PY-182} {PX-92} {PY-200} {PX-62} {PY-136}',stroke=darken(COL,.12),sw=17*CS/200)
s.chip(CX,CY,CS,arms=False,mood='joy',color=COL,shoes=YEL,hat='cowboy',look=(4,-5))
with s.at(PX,PY,1,PR):
    s.rect(-140,-113,304,254,NIGHT,r=8,opacity=.25); s.rect(-152,-127,304,254,'#1c4fa8',r=6); s.rect(-142,-117,284,234,'none',stroke='#7fb4f7',sw=3)
    s.raw('<g stroke="#2a5fbe" stroke-width="2.5">'+''.join(f'<path d="M{x} -115V115"/>' for x in range(-114,130,28))+''.join(f'<path d="M-140 {y}H140"/>' for y in range(-90,112,28))+'</g>')
    with s.at(-22,25,.335): s.poly(SHAPE,'#2f6ad0',WHITE,16); s.path('M-236 -146H236M-204 146H204M0 -250V268',stroke=WHITE,sw=12); w=[(-120,-76),(-104,70),(100,-86),(94,66)]; s.path(''.join(f'M{a} {b}L{x} {y}' for i,(a,b) in enumerate(w) for x,y in w[i+1:]),stroke='#ffe14d',sw=11); [s.circle(x,y,22,'#ffe14d') for x,y in w]
    s.path('M-22 114C4 120 20 92 48 100S84 88 92 70',stroke=WHITE,sw=4.5)
    for x,y,a in ((14,104,-60),(48,100,20),(80,88,-50)):
        with s.at(x,y,.62,a): s.path('M0 0L-9 -21Q0 -27 9 -21ZM0 0L-9 21Q0 27 9 21Z','#ffe14d')
    s.label(10,-83,'One plan',size=42,color=WHITE,weight=800)
    s.poly([(152,127),(152,86),(112,127)],'#cfe0f7'); s.poly([(152,86),(112,127),(118,92)],'#8fb4e8')
for x,y in (eye(-112),eye(118),ring): s.circle(x,y,9,'#ffd98c'); s.circle(x,y,4.5,'#1c4fa8')
s.arm(CX-.47*CS,CY+.09*CS,96,932,PX-150,PY+84,CS,COL)
def fingers(x,y,a):
    s.glove(x,y,CS)
    for k in range(3): u=-12+k*12; p,q=(x+u*cos(a)-(-10)*sin(a),y+u*sin(a)+(-10)*cos(a)),(x+u*cos(a)-11*sin(a),y+u*sin(a)+11*cos(a)); s.line(*p,*q,'#d9d3ee',14); s.line(*p,*q,'#ffffff',10.5)
fingers(PX-62,PY-129,rad(PR)); fingers(PX-150,PY+84,rad(PR+90))
s.tag(774,900,'Many examples',fill=CREAM,size=34); s.tag(962,664,'Few examples',fill=CREAM,size=34)
s.save('/home/user/sky-book/art/wyoming-katariya-2.svg')
