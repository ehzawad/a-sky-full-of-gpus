import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('virginia-hartvigsen-2','aurora',title='The star runner sits on the bench and the relay goes on without it',
  desc='Night in a stadium under aurora light. A giant robot in a gold star jersey, with a tower of books strapped to its back, sits on a sagging bench marked Language model, one hand at its cheek. In front of it a small orange runner, trailing a long paper tape of past numbers, hands the baton straight to Chip, who sprints for the arch marked Forecast. The scoreboard reads: training time on weather data, 3,003 minutes with the robot, about 2 minutes without.')
c=s.c; cos,sin,rad=math.cos,math.sin,math.radians
INK='#081a44'; CREAM='#fff3da'; PINK,PINKD='#ff6ec7','#d23f9b'; VIO,VIOD='#8a6bff','#6246cf'; GOLD,GOLDD='#ffd02e','#e79a12'; MINT,MINTD='#5fe6c0','#25ab93'
R=random.Random(11)
def inside(shape,*draw):
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d,q,o in draw: s.path(d,q,opacity=o)
    s.raw('</g>')
def soft(col,o0,o1=0):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".55" stop-color="{col}" stop-opacity="{o0*.5:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></radialGradient>'); return f'url(#{i})'
def fade(col,o0,o1,x1=0,y1=0,x2=0,y2=1,mid=None):
    i=s._id('f'); m=f'<stop offset="{mid[0]}" stop-color="{mid[1]}" stop-opacity="{mid[2]}"/>' if mid else ''
    s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/>{m}<stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def star5(x,y,r,col,rot=0,inner=.45):
    p=[(x+(r if k%2==0 else r*inner)*sin(rad(36*k+rot)),y-(r if k%2==0 else r*inner)*cos(rad(36*k+rot))) for k in range(10)]; return s.poly(p,col,col,r*.12)
def star4(x,y,z,col,op=None):
    e=z*.28; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)

# ------------------------------------------------------------------ camera for the ground plane
HY,FOC,CAM=598,700,.6
def P(x,z,y=0): return (800+FOC*x/z, HY+FOC*(CAM-y)/z)
XC,ZC=.08,5.0                          # centre of the bend
R0,R1=2.75,3.86                         # inner and outer edge of the track
def lane(r,n=70):
    """points of a lane line: straight from the left, round the bend, and back along the far side"""
    return [P(-3.2,ZC-r),P(-1.6,ZC-r)]+[P(XC+r*sin(rad(180*k/n)),ZC-r*cos(rad(180*k/n))) for k in range(n+1)]+[P(-9,ZC+r)]
def ring(ra,rb,fill,**k): s.poly(lane(ra)+lane(rb)[::-1],fill,**k)

# ------------------------------------------------------------------ night sky, aurora
s.rect(-2,-2,1604,1004,s.grad('#070f3c','#10237a','#0f6f9a','#1fb59b'))
for _ in range(90):
    x,y=R.uniform(0,1600),R.uniform(0,380); z=R.choice((2,2.4,3,3.4,5,7));
    if z<5: s.circle(x,y,z*.8,'#dff6ff',opacity=.8)
    else: star4(x,y,z,'#ffffff')
def curtain(f,h,col,o,top,seed=0):
    """aurora: folds of light with a bright lower edge that fade upward"""
    g=fade(top,0,o,mid=(.55,top,o*.35)); rr=random.Random(seed); xs=list(range(-20,1641,20))
    s.path('M'+'L'.join(f'{x} {f1(f(x))}' for x in xs)+'L'+'L'.join(f'{x} {f1(f(x)-h*(.8+.2*sin(x/70+seed)))}' for x in xs[::-1])+'Z',fade(col,0,o,mid=(.6,top,o*.4)))
    x=-20
    while x<1620:
        w=rr.uniform(10,30); hh=h*rr.uniform(.55,1.2); s.poly([(x,f(x)+2),(x+w,f(x+w)+2),(x+w,f(x+w)-hh),(x,f(x)-hh)],g); x+=w+rr.uniform(6,34)
    s.path('M'+'L'.join(f'{x} {f1(f(x))}' for x in xs),stroke=lighten(col,.4),sw=6,opacity=.75)
curtain(lambda x:176+52*sin(x/150+.4)+26*sin(x/61),220,'#5fe6c0',.62,'#2fd0d8',1)
curtain(lambda x:292+38*sin(x/120+2.2)+18*sin(x/47+1),170,'#ff7ad0',.55,'#8a6bff',4)

# ------------------------------------------------------------------ stands with a crowd
def bowl(t): return lambda x: 640-t*(225+((x-820)/800)**2*95) + ((x-820)/800)**2*8     # t=0 front row, t=1 top row
def strip(t0,t1,fill):
    a,b=bowl(t0),bowl(t1); xs=list(range(-10,1621,70)); s.poly([(x,a(x)) for x in xs]+[(x,b(x)) for x in xs[::-1]],fill)
strip(-.05,1.13,'#0d1f5e'); strip(1.05,1.16,'#3f62d8'); strip(1.13,1.16,'#9db8ff')
crowd=['#2a4fb0','#1f7f9c','#5b46b8','#24608f','#7a4fc0','#1c8f8a','#3b3f9e']
bright=['#ff8fd0','#ffe07a','#8ff0dc','#ff9f6b','#bfa9ff']
for i,q in enumerate(crowd+bright):
    q=mix(q,'#14296f',.42 if i<7 else .3); sk=mix(('#c68642','#8d5a3b','#f1c19b','#5c3a26','#e0a47c')[i%5],'#16306e',.55 if i<7 else .3); hr=mix(('#1d1238','#5a2f1a','#1d1238','#a8431f')[i%4],'#16306e',.45)
    arms='<path d="M-11 6Q-17 -10 -12 -24M11 6Q17 -10 12 -24" fill="none" stroke="%s" stroke-width="6" stroke-linecap="round"/>'%sk if i%3==1 or i>=7 else ''
    s.defs.append(f'<g id="vh2c{i}">{arms}<path d="M-15 24V10Q-15 2 -6 1H6Q15 2 15 10V24Z" fill="{q}"/><circle cx="0" cy="-7" r="9.6" fill="{sk}"/><path d="M-10 -8A10 10 0 0 1 10 -8Q4 -13 -1 -12Q-6 -12 -10 -8Z" fill="{hr}"/></g>')
rows=9
for j in range(rows-1,-1,-1):
    t=(j+.55)/rows*1.02; f=bowl(t); k=.92+.03*(rows-j); x=-20+R.uniform(0,20)
    while x<1625:
        if x>470 or x<60: q=R.randrange(7) if R.random()<.84 else 7+R.randrange(5); s.raw(f'<use href="#vh2c{q}" transform="translate({f1(x)} {f1(f(x)+R.uniform(-3,3))}) scale({k:.2f})"/>')
        x+=31*k+R.uniform(-3,3)
strip(-.10,.02,'#f2f6ff'); strip(-.10,-.03,'#9db8ff')

# ------------------------------------------------------------------ field and track
s.rect(-2,646,1604,360,'#1fa67f')
for k in range(-14,16,2):               # mowing stripes run to the horizon
    s.poly([P(k*.9,2.2),P((k+1)*.9,2.2),P((k+1)*.9,9),P(k*.9,9)],'#33c48f')
ring(R0-.07,R1+.07,'#ffffff'); ring(R0,R1,'#2a57d6')
for i,q in enumerate(('#2f62e6','#2a57d6','#2f62e6')): ring(R0+(R1-R0)*i/3,R0+(R1-R0)*(i+1)/3,q)
for i in (1,2): ring(R0+(R1-R0)*i/3-.012,R0+(R1-R0)*i/3+.012,'#e8f0ff')

# ------------------------------------------------------------------ floodlights
def mast(x,y,w,h,nx,ny,rot,foot):
    s.path(f'M{x-9} {y}L{x-14} {foot}H{x+14}L{x+9} {y}Z','#3f62d8'); s.path(f'M{x+2} {y}L{x+4} {foot}H{x+14}L{x+9} {y}Z','#24439c')
    s.circle(x,y,w*1.05,soft('#e9fbff',.55))
    with s.at(x,y,1,rot):
        s.rect(-w/2-8,-h/2-8,w+16,h+16,'#24439c',r=14); s.rect(-w/2-8,-h/2-8,w+16,8,'#6f90ff',r=4)
        for i in range(nx):
            for j in range(ny): a,b=-w/2+w*(i+.5)/nx,-h/2+h*(j+.5)/ny; q=min(w/nx,h/ny)*.42; s.circle(a,b,q,'#bfefff'); s.circle(a,b,q*.72,'#ffffff')
def beam(x0,y0,w0,pts,o):
    i=s._id('b'); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{x0}" y1="{y0}" x2="{(pts[0][0]+pts[1][0])/2}" y2="{(pts[0][1]+pts[1][1])/2}"><stop offset="0" stop-color="#eafcff" stop-opacity="{o}"/><stop offset="1" stop-color="#eafcff" stop-opacity="{o*.35:.2f}"/></linearGradient>')
    s.poly([(x0-w0,y0-w0*.4),(x0+w0,y0+w0*.4),pts[1],pts[0]],f'url(#{i})')
beam(1446,120,74,((560,880),(1130,970)),.36)
mast(1452,104,176,104,5,3,-10,bowl(1.12)(1452)); mast(684,96,92,62,3,2,8,bowl(1.12)(684))

# ------------------------------------------------------------------ scoreboard
def bot_icon(x,y,k):
    with s.at(x,y,k):
        s.path('M-70 -118H70A95 95 0 0 1 165 -23V23A95 95 0 0 1 70 118H-24L-104 172Q-96 140 -92 115A95 95 0 0 1 -165 23V-23A95 95 0 0 1 -70 -118Z',MINT)
        for v in (-1,1): s.ellipse(v*60,-14,40,46,'#ffffff'); s.circle(v*60+10,-4,22,INK)
        s.path('M-34 66Q0 92 34 66',stroke=INK,sw=14)
def chip_icon(x,y,k,col=PINK):
    with s.at(x,y,k):
        for v in (-52,0,52): s.rect(-122,v-10,244,20,'#f3d27a',r=5); s.rect(v-10,-122,20,244,'#f3d27a',r=5)
        s.rect(-100,-100,200,200,col,r=40); s.rect(-58,-68,116,136,'#efeaff',r=22)
        for v in (-1,1): s.ellipse(v*24,-14,13,18,INK)
        s.path('M-20 20q20 22 40 0',stroke=INK,sw=9)
BX,BY,BW,BH=782,42,430,236
for x in (BX+70,BX+BW-70): y1=bowl(1.14)(x); s.rect(x-9,BY+BH-4,18,y1-BY-BH+6,'#3f62d8'); s.rect(x+2,BY+BH-4,7,y1-BY-BH+6,'#24439c'); s.rect(x-20,y1-4,40,12,'#9db8ff',r=5)
s.rect(BX-16+8,BY-16+12,BW+32,BH+32,NIGHT,r=26,opacity=.4); s.rect(BX-16,BY-16,BW+32,BH+32,'#4f7bff',r=26); s.path(f'M{BX+BW+16} {BY+20}V{BY+BH-10}a26 26 0 0 1 -26 26H{BX}Q{BX+BW-10} {BY+BH} {BX+BW+16} {BY+20}Z','#2b4fd0'); s.rect(BX,BY,BW,BH,'#0a1240',r=14)
s.dots(BX+10,BY+12,BW-20,BH-24,'#2a3f9c',step=15,r=1.8,opacity=.8)
s.label(BX+BW/2-34,BY+42,'Training time',size=40,color='#cfe0ff',weight=700); s.prop('sun-behind-cloud',BX+BW/2+138,BY+38,58)      # the times are for the weather data, the same badge as on the arch
s.rect(BX+24,BY+76,BW-48,4,'#4f7bff',r=2)
bot_icon(BX+56,BY+118,.18); s.label(BX+104,BY+120,'3,003 minutes',size=46,color='#ffe14d',weight=800,anchor='start')
chip_icon(BX+56,BY+190,.24); s.label(BX+104,BY+190,'about 2 minutes',size=42,color='#7df5d4',weight=800,anchor='start')

# ------------------------------------------------------------------ finish arch on the bend
def onbend(a,r,y=0): return P(XC+r*sin(rad(a)),ZC-r*cos(rad(a)),y)
A=66; HA,HB=2.12,1.56
Lb,Rb=onbend(A,R0-.1),onbend(A,R1+.12); Lt,Rt=onbend(A,R0-.1,HA),onbend(A,R1+.12,HA); Lm,Rm=onbend(A,R0-.1,HB),onbend(A,R1+.12,HB)
s.poly([onbend(A-1.6,R0),onbend(A-1.6,R1),onbend(A+1.6,R1),onbend(A+1.6,R0)],'#ffffff')
for (bx,by),(tx,ty),w in ((Lb,Lt,30),(Rb,Rt,38)):
    s.ellipse(bx+20,by+2,w*1.2,9,NIGHT,opacity=.3); s.rect(bx-w/2,ty,w,by-ty,'#ffffff',r=5)
    n=9; hh=(by-ty)/n
    for k in range(0,n,2): s.rect(bx-w/2,ty+k*hh,w,hh,'#17c4a0')
    s.rect(bx+w*.16,ty,w*.34,by-ty,NIGHT,opacity=.2); s.rect(bx-w*.8,by-12,w*1.6,14,'#24439c',r=5)
q=lambda u,v:(Lm[0]+(Rm[0]-Lm[0])*u,(Lm[1]+(Rm[1]-Lm[1])*u)*(1-v)+(Lt[1]+(Rt[1]-Lt[1])*u)*v)
rl,rr_=onbend(A,R0-.1,.52),onbend(A,R1+.12,.52)      # the forecast: the same paper tape, but its line is still dotted
tp=lambda u:(rl[0]+(rr_[0]-rl[0])*u,rl[1]+(rr_[1]-rl[1])*u+30*u*(1-u)); th=lambda u:19+5*u
U=[k/20 for k in range(21)]; a_=[(tp(u)[0],tp(u)[1]-th(u)) for u in U]; b_=[(tp(u)[0],tp(u)[1]+th(u)) for u in U]
s.poly([(x+3,y+9) for x,y in a_+b_[::-1]],NIGHT,opacity=.3); s.poly(a_+b_[::-1],CREAM); s.poly([(x,y-4) for x,y in b_]+b_[::-1],'#e3c795'); s.poly(a_+[(x,y+3) for x,y in a_[::-1]],'#ffffff')
FW=(.2,-.55,.1,-.35,.6,-.2,.45,-.6,.0); fz=[(tp(.10+.10*k)[0],tp(.10+.10*k)[1]+FW[k]*th(.1+.1*k)*.8) for k in range(9)]
for (x0,y0),(x1,y1) in zip(fz,fz[1:]):
    for m in (.32,.5,.68): s.circle(x0+(x1-x0)*m,y0+(y1-y0)*m,2.6,'#2a57d6')
for x,y in fz: s.circle(x,y,6,PINKD); s.circle(x,y,3,CREAM)
s.poly([(x+7,y+12) for x,y in (q(-.09,-.05),q(1.05,-.05),q(1.05,1.12),q(-.09,1.12))],NIGHT,opacity=.3)
s.poly([q(-.09,-.05),q(1.05,-.05),q(1.05,1.12),q(-.09,1.12)],'#ffd02e'); s.poly([q(-.065,.05),q(1.03,.05),q(1.03,1.02),q(-.065,1.02)],'#8a1f7c')
for u,p_ in ((.13,'oncoming-automobile'),(.47,'face-with-thermometer'),(.82,'sun-behind-cloud')):
    bx,by=q(u,1.12); r=35+5*u; s.rect(bx-5,by-8,10,14,GOLDD); s.circle(bx+3,by-r-1,r,NIGHT,opacity=.3); s.circle(bx,by-r-4,r,GOLD); s.circle(bx,by-r-4,r-6,'#dff4ff'); s.prop(p_,bx,by-r-4,(r-6)*1.5)
ang=math.degrees(math.atan2(Rm[1]-Lm[1],Rm[0]-Lm[0])); mx,my=q(.5,.535)
s.raw(f'<g transform="translate({f1(mx)} {f1(my)}) skewY({ang:.2f})">'); s.label(0,0,'Forecast',size=64,color='#ffffff',weight=900); s.raw('</g>')

# ------------------------------------------------------------------ the star runner on its bench
def hose(d,w,col):
    """a ribbed arm or leg along path d"""
    s.path(d,stroke=darken(col,.42),sw=w+7); s.path(d,stroke=col,sw=w)
    s.raw(f'<g transform="translate({f1(w*.13)} {f1(w*.15)})">'); s.path(d,stroke=darken(col,.17),sw=f1(w*.56)); s.raw('</g>')
    s.raw(f'<g transform="translate({f1(-w*.17)} {f1(-w*.19)})">'); s.path(d,stroke=lighten(col,.38),sw=f1(w*.17)); s.raw('</g>')
    s.path(d,stroke=darken(col,.36),sw=w,dash=f'{f1(max(4,w*.09))} {f1(w*.36)}',cap='butt')
def sneaker(x,y,k,rot=0,far=False):
    """a big running shoe pointing right; x,y = ankle"""
    u,ud,sole=('#ffffff','#cfc6f2','#ffffff') if not far else ('#dcd6f5','#b3a8e0','#dcd6f5')
    with s.at(x,y,k,rot):
        s.path('M-50 20V-30Q-50 -46 -34 -46H22Q34 -46 42 -34L66 -10Q98 -4 122 4Q138 10 136 24Z',u); s.path('M-50 20V6Q0 20 60 8Q100 4 134 14L136 24Z',ud); s.path('M92 -3Q138 0 136 24H84Q80 6 92 -3Z',PINK if not far else '#e052a9')
        s.path('M-50 -14Q-10 -18 10 6L-8 20H-50Z',PINK if not far else '#e052a9')
        s.path('M-54 16H138Q142 40 122 42H-42Q-58 42 -54 16Z',sole); s.path('M-54 30H139Q134 42 122 42H-42Q-54 42 -54 30Z',GOLD if not far else GOLDD)
        for j in range(3): s.line(24+j*15,-30+j*11,44+j*14,-38+j*12,VIO,7)
def sock(x0,y0,x1,y1,w,far=False):
    a=math.atan2(y1-y0,x1-x0); L=math.hypot(x1-x0,y1-y0); f=PINK if not far else '#e052a9'
    with s.at(x0,y0,1,math.degrees(a)-90):
        s.rect(-w/2,0,w,L,f,r=8); s.rect(w*.12,0,w*.38,L,darken(f,.2),r=8)
        for j in (.14,.38): s.rect(-w/2,L*j,w,L*.12,'#ffffff')
s.ellipse(340,762,330,18,NIGHT,opacity=.30)
s.raw('<g transform="translate(0 -28)">')
# ---- tower of books on its back
bk=random.Random(5); cols=['#ff5f7a','#2fb9ff','#ffd02e','#8a6bff','#ff8b3d','#17c4a0','#ff6ec7','#3f66f0','#a9dd3f']
with s.at(168,668,1,-5):
    y=0; j=0; tops=[]
    while y>-720:
        h=bk.choice((34,38,42,46,52)); w=bk.randint(176,214); dx=bk.randint(-9,9); q=cols[(j*4+j//9)%9]; x=-w/2+dx; y-=h
        s.rect(x,y,w,h,'#fff3da',r=6) if j%5==3 else None
        if j%5==3:                       # this one shows its pages
            s.rect(x,y,w,7,q,r=3); s.rect(x,y+h-7,w,7,q,r=3); s.path(''.join(f'M{f1(x+10)} {f1(y+12+m*6)}H{f1(x+w-8)}' for m in range(int((h-18)//6)+1)),stroke='#dcc79a',sw=2.4)
        else:
            s.rect(x,y,w,h,q,r=6); s.rect(x,y+h-9,w,9,darken(q,.3),r=4); s.rect(x+4,y+3,w-8,5,lighten(q,.45),r=2.5)
            for u in (16,w-32): s.rect(x+u,y,14,h,mix(q,'#fff3da',.72))
            s.rect(x+w*.3,y+h*.32,w*.4,h*.24,mix(q,'#fff3da',.6),r=3)
        j+=1
    for yy in (-196,-452): s.rect(-112,yy,226,24,PINKD,r=8); s.rect(-112,yy,226,9,PINK,r=4); s.rect(-20,yy-5,40,34,GOLD,r=7); s.rect(-9,yy+5,18,14,PINKD,r=3)
# ---- bench
s.poly([(80,676),(108,676),(92,790),(58,790)],'#5a6db8'); s.poly([(96,676),(108,676),(92,790),(78,790)],'#3a4a8c'); s.poly([(546,668),(574,668),(606,790),(572,790)],'#5a6db8'); s.poly([(562,668),(574,668),(606,790),(590,790)],'#3a4a8c')
s.path('M34 636Q300 770 622 628L604 612Q300 740 54 620Z','#ffc98a'); s.path('M34 636Q300 770 622 628V662Q300 812 34 672Z','#e08a4a'); s.path('M34 660Q300 798 622 650V662Q300 812 34 672Z','#b8622b')
s.path('M186 696l9 11l-8 8l11 15M196 707l12 3M187 715l-11 3',stroke='#7a3a16',sw=4.5)
s.rect(12,718,36,72,'#4cc7f4',r=9); s.rect(32,718,16,72,'#2b8fc4',r=7); s.rect(12,738,36,16,'#ffffff'); s.rect(17,704,26,16,PINK,r=4); s.line(30,704,30,692,'#ffffff',7)
# ---- far leg and far arm (behind the body)
hose('M400 652L640 596L652 706',62,VIOD); sock(650,672,656,744,66,True); sneaker(654,744,1.02,0,True)
s.path('M330 604Q470 590 552 580Q584 598 574 644Q470 668 350 672Z','#dcd6f5'); s.circle(640,598,42,'#a8307c'); s.circle(639,597,38,PINKD); s.circle(639,597,22,'#f08fd0')
FAR='M476 452C520 520 590 566 644 562C690 556 654 460 578 392'
hose(FAR,46,VIOD)
# ---- body in a gold jersey
body='M326 394C272 398 236 424 230 478C222 548 208 620 212 694L330 690L496 640C522 590 520 520 494 446C482 412 456 396 416 394Z'
s.path(body,GOLD); inside(body,('M470 380C500 470 480 620 330 720H560V380Z',GOLDD,.9),('M206 640Q330 664 520 610V720H200Z','#ffffff',None))
s.path('M318 396Q372 440 426 396',stroke='#ffffff',sw=15); s.path('M262 470Q268 436 296 426',stroke='#fff3b0',sw=10)
star5(366,552,74,'#ffffff',-4); star5(366,552,60,INK,-4)
s.path('M306 398C270 440 248 500 240 588',stroke=PINKD,sw=30); s.path('M302 398C266 440 244 500 236 588',stroke=PINK,sw=20)
s.path('M440 398C464 430 480 470 488 524',stroke=PINKD,sw=26); s.path('M437 398C461 430 477 470 485 524',stroke=PINK,sw=16)
s.rect(336,346,76,64,'#c7b6ff'); s.rect(336,366,76,8,'#8f77e0'); s.rect(336,384,76,8,'#8f77e0')
# ---- head: a speech bubble with a face and a headband
def giant_head():
    hd='M-70 -118H70A95 95 0 0 1 165 -23V23A95 95 0 0 1 70 118H-24L-104 172Q-96 140 -92 115A95 95 0 0 1 -165 23V-23A95 95 0 0 1 -70 -118Z'
    s.path('M0 -114Q-4 -146 10 -164',stroke=MINTD,sw=13); s.circle(12,-172,19,GOLD); s.circle(6,-179,6,'#fffbd6')
    for v in (-1,1): s.rect(v*166-20,-42,40,84,PINK if v<0 else PINKD,r=17)
    s.path('M-160 -62C-196 -70 -214 -50 -236 -56C-226 -40 -238 -26 -250 -20C-222 -14 -196 -20 -160 -42Z',GOLDD); s.path('M-160 -58C-190 -48 -196 -20 -218 -8C-196 0 -170 -16 -152 -36Z',GOLD)
    s.path(hd,MINT); inside(hd,('M190 -120V140H-20C70 118 150 40 128 -120Z',MINTD,.75),('M-180 -78Q0 -112 180 -78V-34Q0 -68 -180 -34Z',GOLD,None),('M112 -92L180 -78V-34L122 -46Q124 -70 112 -92Z',GOLDD,None),('M-180 -62Q0 -96 180 -62V-54Q0 -88 -180 -54Z','#ffffff',None))
    star5(8,-76,31,'#ffffff'); star5(8,-76,23,PINKD)
    s.path('M-140 -6A72 72 0 0 0 -138 24',stroke='#c6fbe6',sw=12)
    for v,lid in ((-1,-20),(1,-12)):
        ex,ey=v*60+8,6; s.ellipse(ex,ey,43,46,'#ffffff'); s.circle(ex+16,ey+16,21,INK); s.circle(ex+9,ey+8,6.5,'#ffffff')
        w=43*math.sqrt(1-(lid/46)**2); s.path(f'M{f1(ex-w)} {f1(ey+lid)}A43 46 0 0 1 {f1(ex+w)} {f1(ey+lid)}Q{ex} {f1(ey+lid+6)} {f1(ex-w)} {f1(ey+lid)}Z',MINTD); s.path(f'M{f1(ex-w-3)} {f1(ey+lid)}Q{ex} {f1(ey+lid+6)} {f1(ex+w+3)} {f1(ey+lid)}',stroke='#0f6f66',sw=7)
    s.ellipse(-110,58,20,12,'#ff8fc4',opacity=.85)
    s.path('M-22 80Q10 66 40 78',stroke=INK,sw=9)
with s.at(404,252,1,5): giant_head()
# far hand: the cheek rests in it
with s.at(556,374,1,0):
    s.rect(-24,14,62,26,'#c7b6ff',r=9); s.rect(-24,24,62,6,'#8f77e0')
    FN=((-27,2,-137,47),(-17,-11,-126,58),(-2,-18,-115,60),(14,-18,-104,50))
    for bx,by,a,L in FN: s.line(bx+2.5,by+3.5,bx+2.5+L*cos(rad(a)),by+3.5+L*sin(rad(a)),GOLDD,21)
    s.circle(3,5,36,GOLDD); s.circle(0,0,35.5,GOLD)
    for bx,by,a,L in FN: s.line(bx,by,bx+L*cos(rad(a)),by+L*sin(rad(a)),GOLDD,20.5); s.line(bx+.6,by+1,bx+L*cos(rad(a))+.6,by+L*sin(rad(a))+1,'#ffdf66',16.5)
    s.path('M-20 14a26 26 0 0 0 32 12',stroke=GOLDD,sw=6); s.line(-22,16,-52,6,GOLDD,20); s.line(-22,14.5,-51,4.6,'#ffdf66',16)
# ---- near leg and near arm
hose('M290 672L556 612L566 726',72,VIO); s.path('M214 640Q300 612 440 590Q478 612 462 676Q340 716 226 724Q204 690 214 640Z','#ffffff'); s.path('M462 676Q340 716 226 724Q212 706 210 686Q340 676 470 640Q470 660 462 676Z','#d8d0f2'); s.path('M446 592Q476 618 462 676',stroke=PINK,sw=12)
s.circle(556,614,52,'#a8307c'); s.circle(554,611,49,PINK); s.circle(554,611,29,'#ffc2ea'); s.path('M518 596a40 40 0 0 1 22 -22',stroke='#ffe3f6',sw=8)
sock(564,692,570,768,76); sneaker(568,768,1.16)
hose('M232 520C160 580 158 660 226 676C270 686 308 676 340 656',46,VIO)
s.path('M262 424C214 440 186 492 186 540Q186 556 202 558L252 566Q266 566 268 552C272 516 288 490 300 470Z',darken(GOLD,.1)); s.path('M262 420C214 436 184 488 184 536L262 552C266 512 284 486 298 466Z',GOLD); s.path('M184 534L263 551',stroke='#ffffff',sw=15); s.path('M212 474Q224 448 250 436',stroke='#fff3b0',sw=9)
with s.at(362,646,1,8):
    s.circle(2,4,30,GOLDD); s.circle(0,0,29,GOLD)
    for i,(a,L) in enumerate(((-28,46),(-6,54),(16,50))): x,y=L*cos(rad(a)),L*sin(rad(a)); s.line(10*cos(rad(a)),10*sin(rad(a))+2,x,y+2,GOLDD,22); s.line(10*cos(rad(a)),10*sin(rad(a)),x,y,'#ffdf66',18)
    s.line(-4,-20,16,-34,GOLDD,20); s.line(-4,-21,15,-35,'#ffdf66',16)
# name plate on the bench
for x in (150,416): s.line(x,712,x,742,'#5a6db8',6)
s.rect(98+6,738+8,370,68,NIGHT,r=12,opacity=.3); s.rect(98,738,370,68,'#e3c795',r=12); s.rect(98,738,370,58,CREAM,r=12); s.label(283,768,'Language model',size=42,color=INK,weight=800)
for x in (113,453): s.circle(x,767,5,'#c9a462')

s.raw('</g>')

# ------------------------------------------------------------------ the pass: small runner, baton with its tape, Chip
def zig(pts,col,sw,dots=0):
    s.path('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts),stroke=col,sw=sw)
    if dots: [s.circle(x,y,dots,col) for x,y in pts]
RXX,RYY=600,856
BA,BB=(684,842),(912,803)              # the two ends of the baton
# paper tape of past numbers, streaming from the baton to the left edge
def tape_y(x): return 912+24*sin(x/118+.6)-(max(0,x-400)/300)**2*88
def tape_w(x): return 35-20*(max(0,min(1,(x-380)/330)))**1.2
xs=list(range(-20,695,10)); up=[(x,tape_y(x)-tape_w(x)) for x in xs]; dn=[(x,tape_y(x)+tape_w(x)) for x in xs]
s.poly([(x+4,y+22) for x,y in up]+[(x+4,y+22) for x,y in dn[::-1]],NIGHT,opacity=.28)
s.poly(up+dn[::-1],CREAM); s.poly([(x,y-6) for x,y in dn]+dn[::-1],'#e3c795'); s.poly(up+[(x,y+4) for x,y in up[::-1]],'#ffffff')
WAVE=(.1,-.5,.35,-.1,.7,.1,-.62,-.2,.45,-.35,.6,-.7,.05,.5,-.3)
zz=[(352+k*21,tape_y(352+k*21)+WAVE[k]*tape_w(352+k*21)*.78) for k in range(15)]
s.path('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in zz),stroke='#2a57d6',sw=7)
for x,y in zz[::1]: s.circle(x,y,5.6 if x<560 else 4.4,PINKD)
s.raw(f'<g transform="translate(186 {f1(tape_y(186)-2)}) rotate(-5.4)">'); s.label(0,0,'Past numbers',size=44,color=INK,weight=800); s.raw('</g>')

def strokes(d,w,col,dk=None):
    s.path(d,stroke=dk or darken(col,.3),sw=w+5); s.path(d,stroke=col,sw=w)
def shoe(x,y,rot,col,k=1):
    """a small running shoe, toe to the right"""
    up='M-15 5V-11Q-15 -18 -8 -18H5Q11 -18 14 -12L22 -5Q36 -3 38 5Z'; dim=col!='#ffffff'
    with s.at(x,y,k,rot):
        s.path(up,col); inside(up,('M-16 -20H-4Q2 -6 -8 6H-16Z',PINK if not dim else '#e052a9',None),('M26 -8H40V6H22Q22 -2 26 -8Z',PINK if not dim else '#e052a9',None))
        s.path('M5 -14L11 -8M11 -9L17 -3',stroke=VIO,sw=3.6); s.rect(-17,3,57,10,'#ffffff',r=5); s.rect(-17,8.5,57,4.5,GOLD if not dim else GOLDD,r=2.2)
def small_runner(x,y,k):
    """the first runner: a little orange robot in the team colours, leaning into the pass"""
    O,OD,OL='#ff8a3d','#d3601c','#ffc79a'
    with s.at(x,y,k,9):
        # far arm and far leg
        strokes('M-12 -58Q-50 -46 -58 -20Q-66 -2 -90 -16',15,'#e07427'); s.circle(-93,-18,12,'#e4def5')
        strokes('M-8 -4Q-22 34 -40 40Q-66 44 -92 22',17,'#e07427'); shoe(-100,14,118,'#e4def5',1)
        # near leg reaching forward
        strokes('M8 -2Q44 -8 58 14Q64 28 58 50',18,O); shoe(60,58,-6,'#ffffff',1.08)
        # body
        b='M-34 -62Q-34 -88 -8 -88H12Q38 -88 38 -62V-10Q38 14 12 14H-8Q-34 14 -34 -10Z'; s.path(b,O); inside(b,('M40 -90V20H-30C20 10 34 -40 22 -90Z',OD,.8),('M-40 -14H44V20H-40Z',GOLD,None),('M12 -14H44V20H-6Q10 6 12 -14Z',GOLDD,None),('M-40 -18H44V-12H-40Z','#ffffff',None))
        s.path('M10 0Q30 -4 42 4L38 24Q22 20 8 18Z',GOLD); s.path('M-10 2Q-24 8 -28 22L-14 28Q-2 20 4 10Z',GOLDD)
        s.rect(-22,-72,46,44,'#fff3da',r=9); s.path('M-16 -45L-7 -56L0 -43L8 -62L18 -49',stroke='#2a57d6',sw=5.5)
        # head
        s.rect(-8,-100,20,16,OD); h='M-24 -196H34A42 42 0 0 1 76 -154V-138A42 42 0 0 1 34 -96H-24A42 42 0 0 1 -66 -138V-154A42 42 0 0 1 -24 -196Z'
        s.path('M-62 -176C-84 -190 -104 -176 -122 -186C-118 -174 -126 -166 -136 -160C-114 -152 -90 -164 -62 -162Z',GOLD); s.path('M-64 -170C-80 -160 -86 -146 -104 -140C-90 -134 -72 -146 -60 -162Z',GOLDD)
        s.path(h,O); s.rect(-20,-164,86,56,'#fff3da',r=24); inside(h,('M80 -200V-90H-34C40 -98 70 -140 60 -200Z',OD,.35),('M-70 -186Q4 -200 80 -186V-168Q4 -182 -70 -168Z',GOLD,None),('M50 -192L80 -186V-168L54 -173Z',GOLDD,None),('M-70 -179Q4 -193 80 -179V-175Q4 -189 -70 -175Z','#ffffff',None))
        for v in (6,42): s.ellipse(v+2,-141,7.5,11,NIGHT); s.circle(v-.6,-145.5,3,'#ffffff')
        s.path('M12 -125h26q-1 13 -13 13t-13 -13Z','#7a1f4a'); s.ellipse(-8,-124,7,4.6,'#ff8fa8',opacity=.9); s.ellipse(57,-125,6,4.4,'#ff8fa8',opacity=.9); s.path('M-54 -150a28 28 0 0 1 8 -14',stroke=OL,sw=6)
def baton(front=False):
    (ax,ay),(bx,by)=BA,BB; L=math.hypot(bx-ax,by-ay); a=math.degrees(math.atan2(by-ay,bx-ax))
    with s.at(ax,ay,1,a):
        s.rect(3,-16,L,44,NIGHT,r=21,opacity=.28); s.rect(0,-22,L,44,'#ffffff',r=20); s.path(f'M0 6H{f1(L)}V2a20 20 0 0 1 -20 20H20a20 20 0 0 1 -20 -20Z','#e3c795')
        for x in (0,L-26): s.rect(x,-22,26,44,GOLD,r=9); s.rect(x,6,26,16,GOLDD,r=7)
        W=(.1,-.6,.3,-.2,.7,-.5,.2,.6,-.3); s.path('M'+'L'.join(f'{f1(44+j*(L-88)/8)} {f1(v*13-1)}' for j,v in enumerate(W)),stroke='#2a57d6',sw=7)
        for j,v in enumerate(W): s.circle(44+j*(L-88)/8,v*13-1,5.2,PINKD)
def on_baton(u): return BA[0]+(BB[0]-BA[0])*u,BA[1]+(BB[1]-BA[1])*u

# light on the pass
MXX,MYY=on_baton(.5)
s.ellipse(MXX,MYY,190,150,soft('#fff6b8',.85))
for k in range(12):
    a=rad(k*30+8); 
    if abs(sin(a))>.35: s.line(MXX+72*cos(a),MYY+58*sin(a),MXX+112*cos(a),MYY+92*sin(a),'#ffe14d',9)
# speed lines and dust
for x,y,w in ((436,806,70),(452,830,46),(944,640,70),(924,668,46),(936,700,60)): s.rect(x,y,w,8,'#ffffff',r=4,opacity=.8)
for x,y,r in ((506,934,18),(482,922,12),(528,942,11),(872,936,20),(844,924,13),(898,944,12)): s.circle(x,y,r,'#cfe0ff',opacity=.9)
s.ellipse(RXX+24,944,104,11,NIGHT,opacity=.32)
small_runner(RXX,RYY,1.12)

# ---------- Chip
CX,CY,CS,LEAN=1104,728,284,8; K=CS/200; COL=PINK; ARM=darken(COL,.12)
def loc(x,y): return CX+K*(x*cos(rad(LEAN))-y*sin(rad(LEAN))),CY+K*(x*sin(rad(LEAN))+y*cos(rad(LEAN)))
s.ellipse(CX+10,940,190,14,NIGHT,opacity=.32)
h1=on_baton(.8); sx,sy=loc(-92,24)
s.path(f'M{f1(sx)} {f1(sy)}Q{f1(sx-52)} {f1(sy+44)} {f1(h1[0])} {f1(h1[1])}',stroke=ARM,sw=17*K)
with s.at(CX,CY,K,LEAN):
    s.path('M90 26Q152 62 160 22Q163 0 150 -22',stroke=ARM,sw=17)
    # back leg pushes off, front knee lifts; gold running shorts
    s.path('M-36 88Q-52 116 -74 126Q-92 134 -108 140',stroke=darken(COL,.24),sw=18); shoe(-117,141,46,'#e4def5',1.18)
    s.path('M-36 88Q-46 108 -60 116',stroke=GOLDD,sw=34)
    s.path('M36 88Q88 76 106 88Q118 98 106 118',stroke=ARM,sw=18); shoe(107,127,-18,'#ffffff',1.2)
    s.path('M34 90Q66 80 86 82',stroke=GOLD,sw=36)
n=len(s.out); s.chip(CX,CY,CS,pose='stand',mood='joy',color=COL,arms=False,shadow=False,rotate=LEAN,look=(6,1)); seg=s.out[n:]; del s.out[n:]; s.out+=[seg[0]]+seg[7:]      # the kit's own legs are left out
with s.at(CX,CY,K,LEAN):
    bd='M-58 -100H58A42 42 0 0 1 100 -58V58A42 42 0 0 1 58 100H-58A42 42 0 0 1 -100 58V-58A42 42 0 0 1 -58 -100Z'
    inside(bd,('M-110 74Q0 82 110 74V110H-110Z',GOLD,None),('M10 78Q70 78 110 74V110H-20Q14 100 10 78Z',GOLDD,None),('M-110 70Q0 78 110 70V78Q0 86 -110 78Z','#ffffff',None),('M-110 -98Q0 -106 110 -98V-74Q0 -82 -110 -74Z',GOLD,None),('M60 -102L110 -98V-74L66 -79Z',GOLDD,None),('M-110 -90Q0 -98 110 -90V-84Q0 -92 -110 -84Z','#ffffff',None))
    s.path('M-98 -88C-126 -104 -148 -88 -172 -100C-166 -86 -178 -76 -190 -70C-160 -60 -128 -74 -98 -74Z',GOLD); s.path('M-98 -82C-120 -72 -128 -52 -152 -46C-132 -38 -108 -52 -94 -70Z',GOLDD)
    star5(0,-88,17,'#ffffff'); star5(0,-88,12,PINKD)
s.glove(*loc(149,-26),CS)
with s.at(*loc(149,-26),1,LEAN-14): s.path('M-16 -10q16 -8 31 1M-18 2q18 -8 34 1',stroke='#cfc8ea',sw=4.4)      # bent fingers, like the hands on the baton
baton()
# hands on the baton
def fist(x,y,k,ang,col='#ffffff',dk='#d3cbec'):
    with s.at(x,y,k,ang):
        s.circle(1,3,19,dk); s.circle(0,0,18,col)
        for v in (-10,0,10): s.line(v,-13,v,12,dk,11); s.line(v-.6,-13.5,v-.6,10.5,col,9)
hx,hy=on_baton(.2); r0=(RXX+1.12*(16*cos(rad(9))+58*sin(rad(9))),RYY+1.12*(16*sin(rad(9))-58*cos(rad(9))))
strokes(f'M{f1(r0[0])} {f1(r0[1])}Q{f1(r0[0]+34)} {f1(r0[1]+58)} {f1(hx)} {f1(hy)}',18,'#ff8a3d')
fist(hx,hy,1.12,-9); fist(*h1,1.32,-9)

# ------------------------------------------------------------------ two fans in the front row
def fan(x,y,k,skin,hair,top,style,up):
    """a spectator from behind; x,y = neck"""
    sd=mix(skin,'#4a1040',.35)
    with s.at(x,y,k):
        for sx in up: s.path(f'M{sx*62} 60Q{sx*96} 0 {sx*84} -84',stroke=sd if sx>0 else skin,sw=30); s.path(f'M{sx*62} 60Q{sx*82} 34 {sx*90} -8',stroke=darken(top,.12),sw=40); s.circle(sx*83,-94,20,sd if sx>0 else skin)
        s.path('M-92 220V96Q-92 34 -34 26H34Q92 34 92 96V220Z',top); inside('M-92 220V96Q-92 34 -34 26H34Q92 34 92 96V220Z',('M100 20V230H20C60 170 70 90 40 20Z',darken(top,.25),None))
        s.rect(-17,-4,34,38,sd,r=10)
        for sx in (-1,1): s.circle(sx*46,-44,11,skin if sx<0 else sd)
        if style=='bun': s.circle(0,-112,24,hair); s.ellipse(0,-50,47,52,hair); s.path('M-40 -70a44 44 0 0 1 26 -26',stroke=lighten(hair,.25),sw=7); s.path('M-13 -98Q0 -90 13 -98',stroke=PINK,sw=9)
        if style=='afro': s.circle(0,-60,66,hair); s.path('M-48 -84a54 54 0 0 1 30 -28',stroke=lighten(hair,.25),sw=8)
        if style=='cap': s.ellipse(0,-46,46,48,hair); s.path('M-48 -50C-52 -108 52 -108 48 -50Q0 -38 -48 -50Z',GOLD); s.path('M20 -92C44 -84 50 -66 48 -50Q36 -46 22 -45C34 -62 32 -80 20 -92Z',GOLDD); s.path('M-17 -47a17 14 0 0 1 34 0Z',hair); s.rect(-19,-51,38,7,GOLDD,r=3) 
fan(1422,978,.92,'#8d5a3b','#2a1230','#17c4a0','afro',(-1,))
fan(1564,958,.98,'#f1c19b','#a8431f','#8a6bff','cap',())
with s.at(1346,890,1,-14): s.line(0,8,0,-86,'#a9583a',8); s.poly([(3,-86),(92,-62),(3,-34)],GOLD); s.poly([(3,-48),(52,-53),(3,-34)],GOLDD); star5(30,-61,13,PINKD)
s.circle(1346,891,18.4,'#8d5a3b')

s.save('/home/user/sky-book/art/virginia-hartvigsen-2.svg')
