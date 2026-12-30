import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('purdue-yin-2','copper',title='The same four reasons, a bicycle and a rocket engine',
  desc='A workshop at night. In the middle Chip, in a mechanic\'s cap, holds up a fan of four big cards: Top clue, Clue push, Look-alike and What if. On the left, under a sign that says You know this, two visitors stand by a red bicycle. They nod and smile, and light bulbs glow above their heads. On the right, under a sign that says New to you, a boy and a woman look at the same cards beside a giant copper rocket engine wrapped in pipes. They look puzzled, with question marks above their heads.')
c=s.c; R=random.Random(782561); INK=c.ink; cos,sin,pi,rad=math.cos,math.sin,math.pi,math.radians
CREAM='#fff4e4'; BLK='#2a1420'
def st(d,col,sw,**k): return s.path(d,stroke=col,sw=sw,**k)
def inside(shape,*draw):
    """paths (d, fill) clipped to a shape, so that shading never leaves it"""
    cp=s.clip(f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d,q in draw: s.path(d,q)
    s.raw('</g>')
def glow(x,y,rx,ry,col,o):
    """soft light: a gradient that fades out, no blur"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o*.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); s.ellipse(x,y,rx,ry,f'url(#{i})')
def star(x,y,z,col): e=z*.24; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col)

# =================================================================== the hall: brick wall, tiled floor
FL=708
s.rect(-2,-2,1604,FL+4,s.grad('#0e3743','#15505e','#1b6570'))
d1=d2=''
for j in range(20):
    for i in range(20):
        x,y=i*88-(44 if j%2 else 0)-20,j*36-6; q=R.random()
        if q<.2: d1+=f'M{x+3} {y+3}h82v30h-82Z'
        elif q<.38: d2+=f'M{x+3} {y+3}h82v30h-82Z'
s.path(d1,'#1d6470',opacity=.6); s.path(d2,'#0c323d',opacity=.6)
s.rect(-2,FL,1604,300,s.grad('#c96a35','#e58d4e','#ee9d5c'))
VX,VY=800,452; ys=[FL,734,768,814,878,966,1090]; dt=''
for j,(a,b) in enumerate(zip(ys,ys[1:])):
    for i in range(-16,16):
        if (i+j)%2==0: p=lambda i,y:(VX+i*112*(y-VY)/(FL-VY),y); dt+='M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in (p(i,a),p(i+1,a),p(i+1,b),p(i,b)))+'Z'
s.path(dt,'#c4652f',opacity=.55)
s.rect(-2,FL-16,1604,20,'#0c323d'); s.rect(-2,FL-16,1604,6,'#2b7d86')

# =================================================================== two open bays with the night outside
def bay(cx,w,top,seed,moon=False):
    y0=top+w; q=random.Random(seed); arch=lambda g: f'M{cx-w-g} {FL}V{y0}A{w+g} {w+g} 0 0 1 {cx+w+g} {y0}V{FL}Z'
    s.path(arch(40),'#7d3420'); n=15
    for k in range(n):                                          # copper bricks round the arch
        a0,a1=pi+pi*k/n+.012,pi+pi*(k+1)/n-.012; r0,r1=w+3,w+36; c1,s1=cos(a0),sin(a0); c2,s2=cos(a1),sin(a1)
        s.path(f'M{f1(cx+r0*c1)} {f1(y0+r0*s1)}L{f1(cx+r1*c1)} {f1(y0+r1*s1)}A{r1} {r1} 0 0 1 {f1(cx+r1*c2)} {f1(y0+r1*s2)}L{f1(cx+r0*c2)} {f1(y0+r0*s2)}A{r0} {r0} 0 0 0 {f1(cx+r0*c1)} {f1(y0+r0*s1)}Z',['#e0803f','#d06f35','#ea9450'][k%3])
    for k in range(int((FL-y0)/34)+1):
        for q_ in (-1,1): y=y0+4+k*34; s.rect(cx+q_*(w+19.5)-16.5,y,33,min(30,FL-y),['#d06f35','#e0803f','#c4652f'][(k+(q_>0))%3],r=3)
    cp=s.clip(f'<path d="{arch(0)}"/>'); s.raw(f'<g clip-path="{cp}">')
    s.rect(cx-w,top-4,2*w,FL-top+8,s.grad('#141b4d','#2a2a6e','#5b3a86','#c2527c','#ff9a5c'))
    for _ in range(46):
        x,y,z=q.uniform(cx-w,cx+w),q.uniform(top,y0+120),q.choice((3,3.5,4,5.5,8)); star(x,y,z,q.choice(('#ffffff','#ffe9b0','#ffc9dc')))
    if moon: x,y=cx+moon[0],top+moon[1]; s.circle(x,y,52,'#fff3c4',opacity=.13); s.path(f'M{x-8} {y-32}A32 32 0 1 0 {x+28} {y+18}A27 27 0 0 1 {x-8} {y-32}Z','#fff3c4')
    for k in range(9):                                          # sleeping town
        x=cx-w-10+k*52; h=q.uniform(46,96); wd=q.uniform(48,60); y=FL-52; col=['#33306e','#3f3479','#2b2a63'][k%3]
        s.poly([(x-5,y-h),(x+wd/2,y-h-q.uniform(18,34)),(x+wd+5,y-h)],darken(col,.25)); s.rect(x,y-h,wd,h+60,col)
        for a in range(2):
            for b in range(2):
                if q.random()<.62: s.rect(x+10+a*24,y-h+13+b*28,11,14,'#ffd873',r=2)
    s.path(f'M{cx-w-4} {FL-34}Q{cx-w*.4:.0f} {FL-62} {cx} {FL-38}T{cx+w+4} {FL-46}V{FL+4}H{cx-w-4}Z','#1f4f63')
    s.raw('</g>'); s.path(f'M{cx-w} {FL}V{y0}A{w} {w} 0 0 1 {cx+w} {y0}',stroke='#5a2418',sw=7); s.rect(cx-w-44,FL-8,88+2*w,14,'#8f4326'); s.rect(cx-w-44,FL-8,88+2*w,5,'#e8a066')
bay(236,192,214,5,(4,74)); bay(1352,206,206,9)

# tools on the wall between the bays
def wrench(x,y,L,rot,col):
    with s.at(x,y,1,rot):
        d=f'M-9 {-L/2+20}C-30 {-L/2+8} -30 {-L/2-22} -14 {-L/2-32}V{-L/2-8}L0 {-L/2}L14 {-L/2-8}V{-L/2-32}C30 {-L/2-22} 30 {-L/2+8} 9 {-L/2+20}L9 {L/2-20}A20 20 0 1 1 -9 {L/2-20}Z'
        s.raw('<g transform="translate(5 7)">'); s.path(d,'#08242d',opacity=.6); s.raw('</g>'); s.path(d,col); st(f'M-4 {-L/2+30}V{L/2-28}',lighten(col,.35),4); s.circle(0,L/2-2,8,'#0f3f4b')
def blueprint(x,y,rot):
    """a drawing of a rocket, with its engine circled"""
    with s.at(x,y,1,rot):
        s.rect(-83,-51,176,118,'#08242d',r=5,opacity=.55); s.rect(-90,-60,176,118,'#2c62ba',r=5); st(''.join(f'M{v} -54V52' for v in range(-68,80,22))+''.join(f'M-84 {v}H80' for v in range(-38,50,22)),'#4a82d6',1.8)
        s.path('M-34 -7C-42 -9 -53 -15 -60 -21V21C-53 15 -42 9 -34 7Z','#ff9d55'); st('M-51 -14V14M-43 -10V10','#b9592b',3); s.path('M-28 -15L-42 -40L-22 -40L6 -15ZM-28 15L-42 40L-22 40L6 15Z','#e8486b')
        s.path('M-36 -16H30C52 -15 66 -7 74 0C66 7 52 15 30 16H-36Z','#ffffff'); s.path('M-36 4H72C64 9 50 15 30 16H-36Z','#c3d6f5'); s.rect(-20,-16,11,32,'#e8486b'); s.circle(26,-1,8.5,'#2c62ba'); s.circle(24.5,-2.5,3,'#ffffff')
        s.raw('<circle cx="-46" cy="0" r="31" fill="none" stroke="#ffd34f" stroke-width="5.5"/>')
        for q in (-82,78): s.circle(q+1,-51,6,'#8c2348'); s.circle(q,-53,5.5,'#ff8fa6')
def clock(x,y,r):
    s.circle(x+5,y+8,r+9,'#08242d',opacity=.55); s.circle(x,y,r+9,'#8f4326'); s.circle(x-1,y-2,r+6,'#d9773a'); s.circle(x,y,r-2,'#ffe9c9')
    for k in range(12): a=pi*k/6; q=.66 if k%3==0 else .76; st(f'M{f1(x+r*q*cos(a))} {f1(y+r*q*sin(a))}L{f1(x+r*.86*cos(a))} {f1(y+r*.86*sin(a))}',INK,5 if k%3==0 else 3)
    st(f'M{x} {y}L{f1(x-r*.46)} {f1(y-r*.06)}',INK,6.5); st(f'M{x} {y}L{f1(x+r*.34)} {f1(y-r*.56)}',INK,4.5); s.circle(x,y,5,'#e8486b')
blueprint(1046,82,3); clock(566,88,42)
wrench(568,604,116,0,'#e08a4c'); s.rect(536,520,64,13,'#8f4326',r=5); s.rect(536,520,64,5,'#e8a066',r=2.5)

# =================================================================== light from the lamp in the middle
i=s._id('g'); s.defs.append(f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff0c4" stop-opacity=".60"/><stop offset=".55" stop-color="#ffd9a0" stop-opacity=".22"/><stop offset="1" stop-color="#ffc98a" stop-opacity=".10"/></linearGradient>')
s.poly([(712,92),(888,92),(1220,930),(380,930)],f'url(#{i})'); s.ellipse(800,930,424,58,'#ffd98a',opacity=.45)
s.line(800,-10,800,34,'#08242d',9)
s.path('M700 98C704 44 756 24 800 24C844 24 896 44 900 98Z','#e8486b'); s.path('M830 26C872 36 896 60 900 98H852C856 70 850 44 830 26Z','#b52f52'); st('M722 82C730 58 752 44 776 40','#ff9db0',8); s.ellipse(800,98,100,16,'#8c2348'); s.ellipse(800,99,86,11,'#fff3b8')

# =================================================================== pipes, dials and wheels
def rounded(P,r):
    """path through points with round bends"""
    d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for a,b,e in zip(P,P[1:],P[2:]):
        u=math.hypot(a[0]-b[0],a[1]-b[1]); v=math.hypot(e[0]-b[0],e[1]-b[1]); q=min(r,u/2,v/2)
        d+=f'L{f1(b[0]+(a[0]-b[0])*q/u)} {f1(b[1]+(a[1]-b[1])*q/u)}Q{f1(b[0])} {f1(b[1])} {f1(b[0]+(e[0]-b[0])*q/v)} {f1(b[1]+(e[1]-b[1])*q/v)}'
    return d+f'L{f1(P[-1][0])} {f1(P[-1][1])}'
def tube(d,w,col,cap='butt'):
    """a shiny pipe along a path"""
    s.raw('<g transform="translate(5 7)">'); st(d,NIGHT,w,cap=cap,opacity=.28); s.raw('</g>'); st(d,darken(col,.34),w,cap=cap)
    for q,z,cc in ((.07,.84,col),(.22,.15,lighten(col,.5))): s.raw(f'<g transform="translate({f1(-w*q)} {f1(-w*q)})">'); st(d,cc,f1(w*z),cap=cap); s.raw('</g>')
def flange(x,y,w,t=16,col='#c9d3e6',ang=0,bolts=True):
    """a bolted joint across a pipe; ang 0 = the pipe runs up and down"""
    with s.at(x,y,1,ang):
        s.rect(-w/2,-t/2,w,t,darken(col,.3),r=4); s.rect(-w/2,-t/2,w*.92,t*.8,col,r=4); s.rect(-w/2+3,-t/2+2,w*.5,t*.2,lighten(col,.6),r=1.5)
        if bolts:
            for k in (-1,1): s.circle(k*w*.38,0,t*.17,darken(col,.5))
def dial(x,y,r,a,col='#e8486b'):
    s.circle(x+4,y+6,r,NIGHT,opacity=.3); s.circle(x,y,r,'#33203f'); s.circle(x-1,y-1.5,r*.9,'#ffd34f'); s.circle(x,y,r*.72,'#fff8ea')
    for k in range(7): t=rad(150+k*40); st(f'M{f1(x+r*.52*cos(t))} {f1(y+r*.52*sin(t))}L{f1(x+r*.64*cos(t))} {f1(y+r*.64*sin(t))}','#33203f',f1(max(2,r*.07)))
    t=rad(a); st(f'M{x} {y}L{f1(x+r*.5*cos(t))} {f1(y+r*.5*sin(t))}',col,f1(max(3,r*.12))); s.circle(x,y,r*.12,'#33203f')
def handwheel(x,y,r,col='#e8486b'):
    s.circle(x+4,y+6,r,'none',stroke=NIGHT,sw=f1(r*.26),opacity=.3)
    for k in range(5): t=2*pi*k/5+.3; st(f'M{f1(x)} {f1(y)}L{f1(x+r*.95*cos(t))} {f1(y+r*.95*sin(t))}',darken(col,.25),f1(r*.2))
    s.circle(x,y,r,'none',stroke=darken(col,.3),sw=f1(r*.28)); s.circle(x-1.2,y-1.6,r,'none',stroke=col,sw=f1(r*.2)); st(f'M{f1(x-r*.9)} {f1(y-r*.4)}A{r} {r} 0 0 1 {f1(x-r*.35)} {f1(y-r*.93)}',lighten(col,.6),f1(r*.1)); s.circle(x,y,r*.28,'#ffd34f'); s.circle(x-r*.06,y-r*.07,r*.13,'#fff0b8')

# =================================================================== the rocket engine: bell below, chamber and pumps above, wrapped in pipes
COP,COD,CODD='#ef9650','#b9592b','#7d3420'
def engine(cx,dy):
    with s.at(cx,dy):
        tube(rounded([(-186,240),(-186,146),(-20,146)],34),40,'#7f93c9'); tube(rounded([(196,260),(196,118),(90,118),(90,150),(20,150)],26),34,'#e8486b')   # far pipes
        tube(rounded([(200,292),(262,292),(262,520),(120,640)],46),46,'#8b5cf6'); flange(262,424,66)
        s.ellipse(14,914,270,24,'#5a2418',opacity=.45)                                                                                                      # stand
        for q,x0,x1 in ((-1,-172,-226),(1,172,226)):
            k='#33256a' if q<0 else '#241a4d'; s.poly([(x0-17,800),(x0+17,800),(x1+17,912),(x1-17,912)],k); s.rect(x1-36,902,72,16,k,r=6); s.rect(x1-36,902,72,5,'#7d6cc0',r=2.5)
        s.poly([(-20,820),(20,820),(24,930),(-24,930)],'#3f3180'); s.rect(-42,920,84,18,'#3f3180',r=6); s.rect(-42,920,84,5,'#8d7cd6',r=2.5)
        bz=lambda t,a,b,e,d: a*(1-t)**3+3*b*t*(1-t)**2+3*e*t*t*(1-t)+d*t**3                                                                                # bell
        shape='M-46 452C-132 526 -206 642 -216 812Q0 872 216 812C206 642 132 526 46 452Z'; line=lambda q: f'M{f1(46*q)} 452C{f1(132*q)} 526 {f1(206*q)} 642 {f1(216*q)} 812'
        cp=s.clip(f'<path d="{shape}"/>'); s.path(shape,s.grad(COD,COP,'#ffc27c',COP,COD,CODD,angle=0)); s.raw(f'<g clip-path="{cp}">')
        for q in (-.94,-.83,-.70,-.55,-.39,-.22,-.05,.12,.29,.45,.60,.74,.86,.95): st(line(q),'#a84f28' if q>-.3 else '#c9682f',5.5,opacity=.75)
        for q in (-.60,-.46,-.31): st(line(q),'#ffe2b8',6,opacity=.8)
        s.raw('</g>')
        for t in (.24,.42,.60,.78):
            w,y=bz(t,46,132,206,216),bz(t,452,526,642,812); b=60*w/216; st(f'M{f1(-w-3)} {f1(y)}Q0 {f1(y+b)} {f1(w+3)} {f1(y)}',CODD,17); st(f'M{f1(-w-3)} {f1(y-2)}Q0 {f1(y+b-2)} {f1(w+3)} {f1(y-2)}','#d9773a',12); st(f'M{f1(-w*.86)} {f1(y-1)}Q{f1(-w*.5)} {f1(y+b*.42)} {f1(-w*.18)} {f1(y+b*.48-3)}','#ffdcae',4.5)
        st('M-219 808Q0 870 219 808',CODD,30); st('M-219 805Q0 867 219 805','#f0a05a',22); st('M-196 806Q-110 832 -20 835','#ffe6c2',6)
        s.path('M-84 250H84V356C84 398 52 420 46 456H-46C-52 420 -84 398 -84 356Z',s.grad(COD,'#ffbf78',COP,COD,CODD,angle=0))                              # chamber
        for y,w in ((280,88),(306,88),(332,88),(358,87)): s.rect(-w,y,2*w,13,CODD,r=6); s.rect(-w,y,2*w,9,'#f3a35d',r=4.5); s.rect(-w+14,y+1.5,w*.6,3,'#ffe6c2',r=1.5)
        s.rect(-34,122,68,58,'#5a6aa0',r=9); s.rect(-34,122,60,54,'#93a4d0',r=9); s.rect(-26,128,36,6,'#e6ecfa',r=3)                                         # dome with a bolted ring
        s.path('M-90 236C-90 150 90 150 90 236Z',s.grad('#dfe7f6','#ffffff','#b9c7e2','#8497c4',angle=0)); st('M-66 214Q-54 190 -32 180','#ffffff',7)
        s.rect(-108,230,216,30,'#5a6aa0',r=8); s.rect(-108,228,216,23,'#c3cfe8',r=8); s.rect(-98,231,110,5,'#ffffff',r=2.5)
        for k in range(8): x=-91+k*26; s.circle(x,241,6.5,'#5a6aa0'); s.circle(x-1,240,4.6,'#ffd34f')
        tube(rounded([(-186,300),(-186,460),(-50,460)],36),34,'#17a3a3'); flange(-186,406,54)                                                                # left pump: a snail shell of metal
        tube(rounded([(196,366),(196,410),(120,410),(120,462),(50,462)],26),28,'#ffd34f'); flange(196,380,56,16)
        s.rect(-74,446,148,32,'#0a5a62',r=16); s.rect(-74,444,148,27,'#17a3a3',r=13.5); s.rect(-58,449,64,6,'#9be8e0',r=3)
        s.circle(-182,318,71,NIGHT,opacity=.25); s.circle(-190,308,70,'#b07a18'); s.circle(-193,304,66,'#ffd34f'); st('M-237 304a44 44 0 1 1 44 44','#d9a02a',13); st('M-215 308a22 22 0 1 1 24 18','#d9a02a',11); s.circle(-193,304,17,'#8a5a10'); s.circle(-195,301,12,'#fff0b8'); st('M-246 282a58 58 0 0 1 36 -34','#fff3c4',8)
        s.rect(-224,206,76,36,'#6a7bb8',r=9); s.rect(-224,204,70,30,'#c3cfe8',r=9); s.rect(-216,209,34,5,'#ffffff',r=2.5)
        s.rect(152,238,92,132,'#0a5a62',r=20); s.rect(152,238,82,124,'#17a3a3',r=20); s.rect(162,250,10,74,'#8fe3da',r=5)                                    # right pump
        for k in range(4): s.rect(148,268+k*24,96,11,'#0d747a',r=5); s.rect(148,268+k*24,84,7,'#4cc4bd',r=3.5)
        flange(196,240,84,20)
        tube(rounded([(-128,346),(-112,346),(-112,392),(20,392),(20,318),(152,318)],22),22,'#e8486b'); flange(-125,346,38,16,ang=90,bolts=False); flange(-40,392,36,14,ang=90,bolts=False); flange(98,318,36,14,ang=90,bolts=False)
        tube('M80 216C116 216 104 178 126 178S122 218 144 218S146 186 186 208',12,'#8fe3da','round')
        dial(-104,268,31,-60); dial(150,446,27,-140,'#17a3a3'); handwheel(-186,440,29)

# =================================================================== the bicycle
BR,BRD,BRL='#f0363f','#b01c33','#ff8d86'
def bike(x,y,k):
    """a big red bicycle, seen from its right side; x,y = ground under the pedals"""
    A,B,BB,S,H1,H2=(-172,-140),(182,-140),(0,-132),(-58,-322),(114,-346),(126,-304)
    with s.at(x,y,k):
        s.ellipse(20,2,330,17,'#5a2418',opacity=.45)
        def bar(p,q,w=21,col=BR,dk=BRD,lt=BRL):
            (a,b),(e,d)=p,q; L=math.hypot(e-a,d-b); nx,ny=(d-b)/L,-(e-a)/L
            if ny>0 or (ny==0 and nx>0): nx,ny=-nx,-ny
            st(f'M{f1(a)} {f1(b)}L{f1(e)} {f1(d)}',dk,w); st(f'M{f1(a+nx*w*.1)} {f1(b+ny*w*.1)}L{f1(e+nx*w*.1)} {f1(d+ny*w*.1)}',col,f1(w*.74)); u=.12; st(f'M{f1(a+(e-a)*u+nx*w*.22)} {f1(b+(d-b)*u+ny*w*.22)}L{f1(e-(e-a)*u+nx*w*.22)} {f1(d-(d-b)*u+ny*w*.22)}',lt,f1(w*.17))
        def wheel(cx,cy):
            d=''
            for i in range(18): t=2*pi*i/18+.08; u=t+(.35 if i%2 else -.35); d+=f'M{f1(cx+11*cos(u))} {f1(cy+11*sin(u))}L{f1(cx+113*cos(t))} {f1(cy+113*sin(t))}'
            st(d,'#e9eefb',3.2); s.circle(cx,cy,130,'none',stroke='#2a1a33',sw=20); s.circle(cx,cy,118.5,'none',stroke='#fff0d8',sw=8); s.circle(cx,cy,111,'none',stroke='#9fb0d6',sw=7); st(f'M{f1(cx-122)} {f1(cy-52)}A132.6 132.6 0 0 1 {f1(cx-52)} {f1(cy-122)}','#7a6590',5)
            s.circle(cx,cy,13,'#5a6aa0'); s.circle(cx-1.5,cy-2,9,'#dfe7f6')
        wheel(*A); wheel(*B); bar(A,S,14); bar(A,(0,-128),15)
        for (cx,cy),a0,a1 in ((A,150,318),(B,206,318)):
            p=[(cx+150*cos(rad(a)),cy+150*sin(rad(a))) for a in (a0,a1)]; st(f'M{f1(p[0][0])} {f1(p[0][1])}A150 150 0 0 1 {f1(p[1][0])} {f1(p[1][1])}',BRD,15); st(f'M{f1(p[0][0])} {f1(p[0][1]-1.5)}A150 150 0 0 1 {f1(p[1][0])} {f1(p[1][1]-1.5)}',BR,10)
        st('M-172 -157L0 -168M-172 -123L0 -98','#33203f',9); st('M-172 -157L0 -168M-172 -123L0 -98','#c9b8dd',5,dash='6 6',cap='butt'); s.circle(*A,17,'#6a5a80'); s.circle(*A,10,'#c9d3e6')
        bar(H2,BB,23); bar(S,BB,21); bar((S[0]+4,S[1]+10),(H1[0]+2,H1[1]+14),21)
        st('M126 -304Q146 -220 182 -140',BRD,17); st('M124 -305Q143 -221 180 -142',BR,12); st('M124 -290Q134 -248 150 -212',BRL,3.5)
        st('M118 -300Q150 -276 190 -330','#8fa0c8',7); bar((108,-366),(128,-298),25)
        st('M0 -132L34 -74','#3a2d50',12); s.rect(18,-76,44,13,'#2a1a33',r=5); s.circle(0,-132,35,'#7a5410'); s.circle(-1.5,-134,33,'#ffd34f')
        for i in range(5): t=2*pi*i/5+.2; s.circle(-1.5+20*cos(t),-134+20*sin(t),6.4,'#b3202f')
        s.circle(-1,-133,9,'#fff0b8'); st('M0 -132L-34 -190','#c9d3e6',12); s.rect(-58,-200,46,13,'#2a1a33',r=5)
        st('M-58 -320L-68 -362','#c9d3e6',13); s.path('M-122 -386C-116 -398 -92 -398 -76 -392C-52 -384 -34 -384 -18 -378Q-10 -372 -22 -368C-44 -366 -54 -354 -72 -350C-104 -346 -128 -360 -122 -386Z','#6b3420'); s.path('M-122 -386C-116 -398 -92 -398 -76 -392C-52 -384 -34 -384 -18 -378Q-60 -372 -122 -380Z','#a8582c')
        st('M108 -364L100 -404','#c9d3e6',13); st('M100 -404C140 -418 134 -440 100 -438C78 -437 62 -430 44 -424','#8fa0c8',13); st('M100 -406C138 -419 132 -441 100 -440C78 -439 62 -432 44 -426','#dfe7f6',8); st('M52 -427L12 -414','#6b3420',19); st('M50 -431L14 -419','#a8582c',8)
        s.path('M66 -446a15 15 0 0 1 30 0Z','#ffd34f'); s.rect(62,-447,38,6,'#b07a18',r=3)
        with s.at(188,-376,1,3):                               # basket with flowers
            for a,b,cc in ((-34,-50,'#ffd34f'),(4,-58,'#ff8fa6'),(34,-46,'#ffffff')):
                st(f'M{a} -30L{a} {b}','#2f9d62',6)
                for i in range(6): t=2*pi*i/6; s.circle(a+10*cos(t),b+10*sin(t),7.6,cc)
                s.circle(a,b,6.5,'#e0803f')
            s.path('M-26 -34q-14 -20 -4 -30q14 10 12 30M18 -34q2 -24 16 -28q4 18 -4 30','#4fb86a'); s.path('M-58 -34H62L50 40Q0 50 -46 40Z','#b9743a'); s.path('M20 -34H62L50 40Q34 45 14 45Z','#96572a')
            for r in range(3): st(f'M{-54+r*3} {-14+r*20}Q0 {-8+r*20} {58-r*3} {-14+r*20}','#e8ad68',5.5)
            for u in (-34,-12,12,34): st(f'M{u*1.1:.0f} -28L{u*.86:.0f} 38','#7d4520',4)
            s.rect(-64,-42,132,15,'#96572a',r=7); s.rect(-64,-42,124,9,'#efb873',r=4.5)
        s.circle(146,-314,19,'#8a5a10'); s.path('M142 -333A19 19 0 0 1 142 -295L166 -300V-328Z','#ffd34f'); s.ellipse(166,-314,6,15,'#fffbe0')

# =================================================================== people. Local units: feet at 0,0; an adult is about 440 tall. Heads look right; flip mirrors
FACE='M-43 -16C-45 -62 45 -64 48 -14C49 4 47 18 41 30C33 49 18 58 4 58C-20 58 -40 28 -43 -16Z'
def limb(d,w,col,m=1):
    """an arm; m = -1 when the figure is mirrored, so that the light still comes from the left"""
    st(d,darken(col,.24),w); s.raw(f'<g transform="translate({-w*.09*m:.1f} {-w*.06:.1f})">'); st(d,col,f1(w*.80)); s.raw('</g>')
def fist(x,y,skin,rot=0,thumb=False,point=False,k=1):
    sd=darken(skin,.22)
    with s.at(x,y,k,rot):
        if thumb: st('M-6 -10Q-8 -26 -4 -32',sd,15); st('M-7 -10Q-9 -26 -5 -32',skin,12)
        if point: st('M-11 -8V-42',sd,13.5); st('M-12 -8V-42',skin,11)
        s.rect(-18,-15,36,32,sd,r=13); s.rect(-18,-16,34,29,skin,r=12)
        for q in ((0,8) if point else (-7,2,10)): st(f'M{q} -8V5',sd,2.8)
        if point: st('M-13 7Q0 14 9 6',sd,10); st('M-13 6Q0 12 8 5',skin,7.5)
def palm(x,y,skin,rot=0,k=1):
    sd=darken(skin,.22)
    with s.at(x,y,k,rot):
        for a,l in ((-46,25),(-20,30),(4,30),(28,26)): t=rad(a-90); st(f'M0 -4L{f1(l*cos(t))} {f1(-4+l*sin(t))}',sd,12); st(f'M-1 -5L{f1(l*cos(t)-1)} {f1(-5+l*sin(t))}',skin,9.5)
        st('M8 4L25 0',sd,12); st('M8 3L25 -1',skin,9.5); s.ellipse(0,2,17,15,sd); s.ellipse(-1,1,15.5,13.5,skin)
def face(skin,mood,m=1,brow=BLK,look=(3.5,-3.5),lash=False,beard=None):
    sd,ln=darken(skin,.16),darken(skin,.42)
    s.ellipse(-42,8,11,14,sd); s.ellipse(-43,7,8.5,11.5,skin); st('M-46 3q8 -2 6 8',sd,3.2)
    s.path(FACE,skin); inside(FACE,('M52 -40C50 20 30 44 -26 44V70H60Z' if m>0 else 'M-50 -40C-40 26 0 50 34 46V70H-60Z',sd))
    s.ellipse(-20,21,11,7.5,'#ff6f61',opacity=.42); s.ellipse(38,19,8,7.5,'#ff6f61',opacity=.42)
    if beard: d='M-43 -8C-40 4 -34 12 -26 14C-12 14 -8 20 14 20C32 20 38 14 47 2C48 24 42 66 6 70C-26 68 -42 28 -43 -8Z'; s.path(d,beard); inside(d,('M52 -10C44 30 30 52 -26 54V80H60Z',darken(beard,.2)))
    if mood=='nod': st('M-15 -4q10 -12 21 0M22 -5q9 -11 18 0',BLK,6.5)
    else:
        for ex,rx in ((-4,11),(31,9.5)): s.ellipse(ex,-6,rx,13,'#ffffff'); s.circle(ex+look[0],-6+look[1],6.6,BLK); s.circle(ex+look[0]-2.2,-8.4+look[1],2.3,'#ffffff'); st(f'M{ex-rx} -11Q{ex} -22 {ex+rx} -11',ln,3.6)
        if lash: st('M-15 -12l-8 -4M40 -12l7 -4',BLK,3.4)
    st({'happy':'M-17 -29Q-5 -37 7 -31M23 -31Q32 -37 41 -29','nod':'M-20 -24Q-6 -34 8 -26M20 -27Q31 -34 41 -25','puzzled':'M-18 -35Q-6 -43 8 -36M21 -21L41 -28','puzzled2':'M-18 -26L6 -21M20 -35Q31 -43 42 -33'}[mood],brow,6.5)
    st('M17 0C25 9 27 17 15 18',ln,4.4)
    if mood=='happy': s.path('M-6 26Q14 34 34 24Q32 50 14 50Q-4 49 -6 26Z','#7a1f3a'); s.path('M-4 28Q14 36 33 26L32 32Q14 41 -3 35Z','#ffffff'); s.path('M4 45Q14 36 24 44Q20 50 14 50Q8 50 4 45Z','#ff7f92')
    if mood=='puzzled': st('M-2 38Q6 29 14 36T32 33','#7a1f3a',5.6)
    if mood=='puzzled2': s.ellipse(15,37,7,8.5,'#7a1f3a')
def torso(col,m=1,neck=None,over=()):
    d='M-60 -296C-80 -290 -84 -264 -82 -236L-72 -150Q0 -138 72 -150L82 -236C84 -264 80 -290 60 -296C40 -306 -40 -306 -60 -296Z'
    s.rect(-19,-330,38,46,darken(neck,.2),r=10); s.path(d,col); inside(d,*over,)
    i=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{i}">'); s.path('M34 -310H90V-130H20C48 -190 52 -250 34 -310Z' if m>0 else 'M-34 -310H-90V-130H-20C-48 -190 -52 -250 -34 -310Z','#2a1040',opacity=.2); s.raw('</g>')
def legs(col,shoe,m=1):
    for q in (-1,1): u=q*m<0; s.path(f'M{q*2} -168H{q*70}L{q*60} -20H{q*12}Z',col if u else darken(col,.2)); s.path(f'M{q*8} -8Q{q*8} -30 {q*34} -30Q{q*66} -30 {q*70} -8Z',shoe if u else darken(shoe,.2)); s.rect(min(q*6,q*72),-10,66,11,CREAM,r=5)
def owner(x,y,k):
    """woman with curls: got it! Her hand on the handlebar is drawn after the bike"""
    sk='#8d5a3b'; hc='#3a1a22'
    with s.at(x,y,k):
        legs('#2c5fb8','#ffd34f')
        with s.at(0,-374):
            for a,b,r in ((-46,-28,30),(-58,8,28),(-52,42,26),(-20,-62,32),(20,-66,30),(48,-38,24),(-30,60,22),(46,40,18),(54,8,18)): s.circle(a,b,r,hc)
        torso(CREAM,neck=sk,over=[(f'M-90 {v}Q0 {v+14} 90 {v}V{v+15}Q0 {v+29} -90 {v+15}Z','#17a3a3') for v in (-262,-226,-190)]); s.path('M-22 -302Q0 -270 22 -302L16 -306H-16Z',sk)
        with s.at(0,-374):
            face(sk,'happy',lash=True)
            for a,b,r in ((-38,-50,20),(-14,-62,21),(12,-64,20),(34,-54,16),(-47,-24,14)): s.circle(a,b,r,hc)
            for a,b in ((-44,-52),(-18,-74),(14,-76),(-62,0)): st(f'M{a-8} {b+4}a11 11 0 0 1 14 -10','#6d3540',5)
            s.circle(-44,28,6.5,'#ffd34f')
def grandpa(x,y,k):
    """man with a beard: nods, thumb up"""
    sk='#f1c19b'
    with s.at(x,y,k):
        legs('#4a3a7a','#8f4326'); limb('M66 -274Q104 -224 88 -176',34,'#ffb52e')
        torso('#ffb52e',neck=sk,over=[('M-52 -300L-40 -140H40L52 -300L30 -304L24 -232H-24L-30 -304Z','#c2602f')]); s.rect(-22,-212,44,34,'#e08a4c',r=6)
        for q in (-27,27): s.circle(q,-236,6,'#ffd34f')
        with s.at(0,-374):
            face(sk,'nod',beard='#fff4ea',brow='#e4d5c8'); s.path('M-12 24Q14 8 40 22Q30 32 14 27Q0 34 -12 24Z','#ffffff'); st('M-2 34Q14 46 30 33','#7a1f3a',5)
            for ex,rx in ((-4,17),(32,14.5)): s.raw(f'<ellipse cx="{ex}" cy="-5" rx="{rx}" ry="17.5" fill="none" stroke="#17637a" stroke-width="5"/>')
            st('M13 -8q3 -4 5 0M-21 -8L-40 -2','#17637a',5); s.path('M-46 -14C-50 -30 -48 -40 -40 -46L-30 -36Q-38 -24 -36 -6Q-42 2 -46 -14Z','#fff4ea')
            s.path('M-52 -34C-58 -78 -10 -86 14 -82C44 -80 56 -58 50 -40Q0 -56 -52 -34Z','#17a3a3'); s.path('M20 -82C46 -78 56 -58 50 -40Q38 -45 26 -47Q34 -64 20 -82Z','#0d747a'); s.path('M22 -48Q62 -52 72 -36Q46 -32 18 -38Z','#0d747a'); s.circle(4,-83,6,'#ffd34f')
        limb('M-66 -274Q-112 -214 -58 -226',34,'#ffb52e'); fist(-40,-232,sk,0,thumb=True)
def kid(x,y,k):
    """child who scratches the head and looks up to the left (mirrored)"""
    sk='#c68642'; hc='#1f1420'
    with s.at(x,y,k,flip=True):
        with s.at(0,0,.66): legs('#ffb52e',CREAM,m=-1); torso('#8b5cf6',m=-1,neck=sk); s.path('M-40 -304Q0 -262 40 -304L30 -310H-30Z','#6b3fd0')
        st('M-14 -188V-158M14 -188V-158',CREAM,4); limb('M44 -178Q80 -150 74 -108',24,'#8b5cf6',m=-1); palm(76,-92,sk,150,.72)
        with s.at(0,-262,1.06):
            face(sk,'puzzled',m=-1,look=(4,-5)); s.path('M-47 -4C-58 -76 -8 -86 14 -80C48 -80 60 -46 50 -14C44 -26 42 -38 38 -48Q18 -40 -4 -48Q-26 -50 -34 -16Q-40 -16 -47 -4Z',hc); s.path('M-4 -78Q2 -98 22 -94Q12 -86 18 -76Z',hc); st('M20 -68a40 40 0 0 1 20 16','#5a4060',6)
        limb('M-42 -178Q-122 -200 -80 -286',24,'#8b5cf6',m=-1); fist(-66,-304,sk,48,k=.86)
def thinker(x,y,k):
    """woman with a bun, hand on her chin, looks up to the left (mirrored)"""
    sk='#e0a47c'; hc='#8a3a1c'
    with s.at(x,y,k,flip=True):
        legs('#33405f','#e8486b',m=-1); limb('M66 -274Q100 -214 40 -196',34,'#17a3a3',m=-1)
        with s.at(0,-374): s.circle(-34,-72,26,darken(hc,.25)); s.circle(-32,-75,21,hc)
        torso('#17a3a3',m=-1,neck=sk); s.path('M-24 -302L0 -262L24 -302L16 -306H-16Z',sk); s.path('M-30 -304L0 -256L-10 -246L-44 -298Z','#0d747a'); s.path('M30 -304L0 -256L10 -246L44 -298Z','#5cc7c4')
        with s.at(0,-374):
            face(sk,'puzzled2',m=-1,lash=True,look=(4,-4)); s.path('M-47 4C-60 -80 -10 -86 10 -84C46 -82 60 -46 50 -14Q40 -36 16 -60Q-6 -42 -36 -34Q-40 -4 -47 4Z',hc); st('M14 -74a42 42 0 0 1 26 18',lighten(hc,.3),6); s.circle(-43,28,6,'#ffd34f')
        limb('M-66 -274Q-96 -196 -22 -186Q46 -196 28 -276',32,'#17a3a3',m=-1); fist(25,-304,sk,-12)
def bulb(x,y,r):
    glow(x,y,r*2.9,r*2.9,'#ffe27a',.85)
    for k in range(9): a=rad(150+k*30); st(f'M{f1(x+r*1.34*cos(a))} {f1(y-r*.1+r*1.34*sin(a))}L{f1(x+r*1.66*cos(a))} {f1(y-r*.1+r*1.66*sin(a))}','#ffe27a',f1(r*.15))
    s.path(f'M{f1(x-r*.42)} {f1(y+r*.95)}C{f1(x-r*.42)} {f1(y+r*.6)} {f1(x-r)} {f1(y+r*.45)} {f1(x-r)} {f1(y-r*.1)}A{r} {r} 0 0 1 {f1(x+r)} {f1(y-r*.1)}C{f1(x+r)} {f1(y+r*.45)} {f1(x+r*.42)} {f1(y+r*.6)} {f1(x+r*.42)} {f1(y+r*.95)}Z','#ffd93f'); s.path(f'M{f1(x+r*.36)} {f1(y-r*1.02)}A{r} {r} 0 0 1 {f1(x+r)} {f1(y-r*.1)}C{f1(x+r)} {f1(y+r*.45)} {f1(x+r*.42)} {f1(y+r*.6)} {f1(x+r*.42)} {f1(y+r*.95)}H{f1(x+r*.1)}C{f1(x+r*.2)} {f1(y+r*.5)} {f1(x+r*.8)} {f1(y)} {f1(x+r*.36)} {f1(y-r*1.02)}Z','#ffb52e')
    st(f'M{f1(x-r*.3)} {f1(y+r*.1)}L{f1(x-r*.12)} {f1(y+r*.34)}L{x} {f1(y+r*.08)}L{f1(x+r*.12)} {f1(y+r*.34)}L{f1(x+r*.3)} {f1(y+r*.1)}','#e0601f',f1(r*.11)); st(f'M{f1(x-r*.68)} {f1(y-r*.2)}A{f1(r*.7)} {f1(r*.7)} 0 0 1 {f1(x-r*.2)} {f1(y-r*.76)}','#fffbe0',f1(r*.17))
    s.rect(x-r*.42,y+r*.93,r*.84,r*.2,'#c9d3e6',r=3); s.rect(x-r*.36,y+r*1.15,r*.72,r*.18,'#93a4d0',r=3); s.rect(x-r*.2,y+r*1.34,r*.4,r*.13,'#5a6aa0',r=3)
def puzzle(x,y,r,dx):
    """a question mark in a thought bubble; dx points to the head"""
    for q,z in ((1.32,.24),(1.72,.15)): s.circle(x+dx*r*q*.5+3,y+r*q+4,r*z,NIGHT,opacity=.3); s.circle(x+dx*r*q*.5,y+r*q,r*z,'#ffffff')
    s.circle(x+4,y+7,r*1.02,NIGHT,opacity=.3); s.circle(x,y,r,'#ffffff'); st(f'M{f1(x-r*.33)} {f1(y-r*.24)}A{f1(r*.35)} {f1(r*.35)} 0 1 1 {f1(x+r*.13)} {f1(y+r*.02)}Q{f1(x)} {f1(y+r*.1)} {f1(x)} {f1(y+r*.27)}','#6b3fd0',f1(r*.23)); s.circle(x,y+r*.6,r*.145,'#6b3fd0')

# =================================================================== the four cards
CW,CH=172,238
def card(x,y,rot,col,label,fn):
    with s.at(x,y,1,rot):
        s.rect(-CW/2+7,-CH/2+12,CW,CH,NIGHT,r=20,opacity=.36); s.rect(-CW/2,-CH/2,CW,CH,'#e6cfb8',r=20); s.rect(-CW/2,-CH/2,CW,CH-6,'#fffaf0',r=20)
        s.rect(-CW/2+10,-CH/2+10,CW-20,160,col,r=13); inside(f'M{-CW/2+10} {-CH/2+23}a13 13 0 0 1 13 -13H{CW/2-23}a13 13 0 0 1 13 13V{-CH/2+157}a13 13 0 0 1 -13 13H{-CW/2+23}a13 13 0 0 1 -13 -13Z',(f'M{CW/2} {-CH/2+40}C40 -20 -20 30 -80 44V60H{CW/2}Z',darken(col,.18)))
        with s.at(0,-29): fn()
        s.label(0,CH/2-36,label,size=33,color=INK,weight=800)
def top_clue():                                               # a star under the magnifying glass
    st('M22 22L52 52',INK,24); st('M27 27L52 52','#ffd34f',13); s.circle(-9,-9,50,INK); s.circle(-9,-9,40,'#e2f7ff')
    p=[(-9+(33 if k%2==0 else 14.5)*sin(pi*k/5),-8-(33 if k%2==0 else 14.5)*cos(pi*k/5)) for k in range(10)]; s.poly([(x+2,y+4) for x,y in p],'#c9862a','#c9862a',5); s.poly(p,'#ffc21f','#ffc21f',5); st('M-39 -21a33 33 0 0 1 18 -20','#ffffff',6)
def push():                                                   # clues push the guess left or right, some harder than others
    for y,L in ((-50,56),(-17,-42),(16,28),(49,-15)):
        q=1 if L>0 else -1; col='#ffd34f' if q>0 else '#ff7f9a'; h=11; L=abs(L)
        for dx,dy,cc in ((2,4,darken(col,.4)),(0,0,col)): s.path(f'M{dx} {y-h+dy}H{q*(L-6)+dx}V{y-h-7+dy}L{q*(L+14)+dx} {y+dy}L{q*(L-6)+dx} {y+h+7+dy}V{y+h+dy}H{dx}Z',cc,cc,3)
    st('M0 -70V70','#ffffff',7)
def cat(x,y,k,col):
    dk=darken(col,.2)
    with s.at(x,y,k):
        s.path('M-36 -8L-33 -44Q-32 -49 -27 -46L-6 -31H6L27 -46Q32 -49 33 -44L36 -8C40 24 20 38 0 38C-20 38 -40 24 -36 -8Z',col); s.path('M33 -44L36 -8C40 24 20 38 0 38C22 24 30 0 18 -39L27 -46Q32 -49 33 -44Z',dk); s.path('M-29 -36L-27 -20L-14 -28ZM29 -36L27 -20L14 -28Z','#ff9fb0')
        st('M-7 -30V-19M0 -31V-15M7 -30V-19',dk,5); s.ellipse(-14,2,5.4,7.6,NIGHT); s.ellipse(14,2,5.4,7.6,NIGHT); s.circle(-15.8,-1,2,'#ffffff'); s.circle(12.2,-1,2,'#ffffff')
        s.path('M-5 12H5L0 17Z','#c23a56'); st('M0 17Q-5 25 -11 20M0 17Q5 25 11 20',NIGHT,3); st('M-22 14L-42 10M-22 19L-41 21M22 14L42 10M22 19L41 21','#ffffff',2.8)
def alike(): cat(30,-24,.98,'#ffbe6b'); cat(-28,24,.98,'#ffa03f')
def flip():                                                    # one change, and yes turns into no
    for x,y,col in ((-33,-34,'#0f8f7c'),(33,34,'#d92a55')): s.circle(x+2,y+5,31,'#8a4a10',opacity=.5); s.circle(x,y,31,'#ffffff'); s.circle(x,y,25,col)
    st('M-45 -33L-36 -24L-20 -44','#ffffff',8.5); st('M23 24L43 44M43 24L23 44','#ffffff',8.5)
    for q in (1,-1): st(f'M{q*8} {-q*56}Q{q*46} {-q*54} {q*47} {-q*20}',INK,9); s.poly([(q*47,q*2),(q*32,-q*20),(q*62,-q*20)],INK,INK,4)
def sign(x,y,text,fill,ink,edge):
    w=text_w(text,48,800)+88; h=84
    for q in (-1,1):
        for k in range(4): s.raw(f'<ellipse cx="{f1(x+q*w*.36)}" cy="{f1(y-h/2-6-k*13)}" rx="{4.5 if k%2 else 7}" ry="9" fill="none" stroke="#c9d3e6" stroke-width="4"/>')
    s.rect(x-w/2+8,y-h/2+12,w,h,NIGHT,r=18,opacity=.35); s.rect(x-w/2,y-h/2,w,h,edge,r=18); s.rect(x-w/2,y-h/2,w,h-7,lighten(edge,.2),r=18); s.rect(x-w/2+9,y-h/2+9,w-18,h-25,fill,r=11); st(f'M{f1(x-w/2+18)} {y-12}V{y-h/2+18}H{f1(x-w/2+32)}',lighten(fill,.55),5); s.label(x,y-3,text,size=48,color=ink,weight=800)

# =================================================================== left bay: the bicycle. Right bay: the rocket engine
glow(236,470,250,230,'#ffb45c',.42)
grandpa(124,882,1.07); owner(318,870,1.1); bulb(126,286,35); bulb(322,268,35)
for q,x,y in ((-1,57,462),(1,194,462)): st(f'M{x} {y}q{q*12} 16 0 32M{x+q*14} {y-6}q{q*17} 22 0 44',CREAM,5)       # he nods
limb('M250 582Q196 664 258 640Q296 622 338 574',36,CREAM); bike(322,914,.825); fist(345,567,'#8d5a3b',66,k=1.08)                                                         # her hand on the handlebar
glow(1352,470,330,330,'#c98bff',.38)
engine(1352,26)
sign(236,72,'You know this','#ffd34f',INK,'#8f4326'); sign(1352,72,'New to you','#6b3fd0','#ffffff','#8f4326')
kid(1082,966,1.08); thinker(1512,970,1.04); puzzle(1082,520,34,0); puzzle(1428,426,36,1.2)

def oilcan(x,y,k):
    with s.at(x,y,k):
        s.ellipse(8,0,58,9,'#5a2418',opacity=.45); st('M10 -62Q26 -80 40 -112','#0a5a62',9); st('M9 -63Q25 -81 39 -113','#5cc7c4',4); st('M-34 -20C-62 -26 -58 -66 -24 -58','#0a5a62',9)
        s.path('M-38 0V-22C-36 -46 -18 -52 -8 -62H12C20 -52 40 -46 42 -22V0Z','#17a3a3'); s.path('M12 -62C20 -52 40 -46 42 -22V0H16C28 -20 20 -44 4 -62Z','#0d747a'); s.rect(-12,-74,28,14,'#ffd34f',r=4); s.rect(4,-74,12,14,'#d9a02a',r=4); s.rect(-40,-9,84,9,'#0a5a62',r=4); st('M-26 -20C-26 -34 -18 -40 -10 -46','#8fe3da',6)
def nut(x,y,r,rot):
    h=lambda q,dx=0,dy=0: [(x+dx+q*cos(rad(rot+60*i)),y+dy+q*.62*sin(rad(rot+60*i))) for i in range(6)]
    s.poly(h(r,4,9),'#5a2418',opacity=.4); s.poly(h(r,0,6),'#5a6aa0'); s.poly(h(r),'#c9d3e6'); s.ellipse(x,y,r*.5,r*.31,'#4a3a6a'); s.ellipse(x+1,y+2,r*.44,r*.24,'#6a5a90')
nut(606,964,15,10); nut(950,962,17,25); nut(986,978,13,0)

# =================================================================== Chip holds the same four cards for both sides
X,Y,Z=800,712,262; k=Z/200
HL,HR=(640,430),(960,430)
for q,H in ((-1,HL),(1,HR)): s.arm(X+q*.44*Z,Y+.06*Z,X+q*.90*Z,Y-.26*Z,*H,Z,'#ffd34f')
s.chip(X,Y,Z,arms=False,mood='joy',color='#ffd34f',shoes='#6b3fd0')
with s.at(X,Y,k):                                              # cap and tool belt
    s.path('M-84 -92C-88 -166 88 -166 84 -92Q0 -112 -84 -92Z','#6b3fd0'); s.path('M22 -146C70 -138 86 -120 84 -92Q66 -97 46 -99Q54 -126 22 -146Z','#4d2aa3'); st('M-66 -108Q-60 -132 -34 -139','#a585f0',7); s.path('M-88 -94Q0 -116 88 -94Q96 -80 84 -76Q0 -98 -84 -76Q-96 -80 -88 -94Z','#4d2aa3'); s.circle(0,-122,17,'#ffd34f'); s.circle(0,-122,12,'#fff4e4')
    s.path('M-99 74Q0 88 99 74L95 94Q0 106 -95 94Z','#8f4326'); s.path('M-99 74Q0 88 99 74L98 80Q0 93 -98 80Z','#d9773a'); s.rect(-15,76,30,26,'#c9d3e6',r=5); s.rect(-8,83,16,12,'#8f4326',r=3)
    for a,cc in ((58,'#e8486b'),(76,'#17a3a3')): s.rect(a-6,56,12,40,cc,r=5); s.rect(a-6,56,5,30,lighten(cc,.4),r=2.5)
    s.rect(46,86,46,40,'#a8582c',r=8); s.rect(46,86,40,34,'#c97a45',r=8); st('M52 98H80','#fff0d8',3,dash='6 5',cap='butt')
oilcan(638,936,.88)
card(530,318,-14,'#e8486b','Top clue',top_clue); card(1070,318,14,'#ffb52e','What if?',flip); card(709,286,-4.7,'#6b3fd0','Clue push',push); card(891,286,4.7,'#17a3a3','Look-alike',alike)
for H in (HL,HR): s.glove(*H,Z)
s.save('/home/user/sky-book/art/purdue-yin-2.svg')
