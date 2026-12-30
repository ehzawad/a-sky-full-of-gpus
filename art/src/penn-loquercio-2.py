import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# Night in a radio studio, seen from the height of the switches. The giant mixing desk is the trained AI, every lit switch is one of its parts.
# The same speckled photo goes in twenty times. Each time Chip knocks over a few other switches, the answers (steering arrows) disagree, and the doubt meter leans to "not sure".
s=Scene('penn-loquercio-2','candy',title='A doubt meter for a trained AI',
 desc='A radio studio at night, seen from the top of a giant mixing desk. Rows of glowing switches as tall as Chip fill the desk. Chip, in headphones, pushes two of them over, so their lamps go dark. A small screen on the left feeds the desk a dark, speckled photo of a road that forks. Cards on a line show the answers of take 1, take 2 and take 20: steering arrows that point left, ahead and right. On the right the needle of a huge round meter leans toward not sure.')
c=s.c; INK=c.ink; sin,cos,rad=math.sin,math.cos,math.radians
DEEP='#1c0f45'; CYA,YEL,MIN,PIN,ORA,VIO='#22c7d6','#ffe03a','#5fe08a','#ff5fa8','#ff9d3c','#9a6bff'

# ================================================================== helpers
def fadeR(col,o0,mid=.5,m=.45):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*m:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def fadeL(col,o0,o1,x1=0,y1=0,x2=0,y2=1):
    i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def P(pts,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if close else '')
def smooth(Q,closed=False,k=1/6):
    n=len(Q); d=f'M{f1(Q[0][0])} {f1(Q[0][1])}'
    for i in range(n if closed else n-1):
        a=Q[(i-1)%n] if closed or i>0 else Q[0]; p=Q[i]; q=Q[(i+1)%n]; b=Q[(i+2)%n] if closed or i+2<n else Q[-1]
        d+=f'C{f1(p[0]+(q[0]-a[0])*k)} {f1(p[1]+(q[1]-a[1])*k)} {f1(q[0]-(b[0]-p[0])*k)} {f1(q[1]-(b[1]-p[1])*k)} {f1(q[0])} {f1(q[1])}'
    return d+('Z' if closed else '')
def dense(Q,n=24):
    L=[]; m=len(Q); g=lambda i:Q[max(0,min(m-1,i))]
    for i in range(m-1):
        a,b,e,h=g(i-1),g(i),g(i+1),g(i+2); p,q=(b[0]+(e[0]-a[0])/6,b[1]+(e[1]-a[1])/6),(e[0]-(h[0]-b[0])/6,e[1]-(h[1]-b[1])/6)
        for k in range(n): t=k/n; w=1-t; L.append(tuple(w**3*b[j]+3*w*w*t*p[j]+3*w*t*t*q[j]+t**3*e[j] for j in (0,1)))
    return L+[Q[-1]]
def dense(Q,n=24):
    L=[]; m=len(Q); g=lambda i:Q[max(0,min(m-1,i))]
    for i in range(m-1):
        a,b,e,h=g(i-1),g(i),g(i+1),g(i+2); p,q=(b[0]+(e[0]-a[0])/6,b[1]+(e[1]-a[1])/6),(e[0]-(h[0]-b[0])/6,e[1]-(h[1]-b[1])/6)
        for k in range(n): t=k/n; w=1-t; L.append(tuple(w**3*b[j]+3*w*w*t*p[j]+3*w*t*t*q[j]+t**3*e[j] for j in (0,1)))
    return L+[Q[-1]]
def clipped(d): s.raw(f'<g clip-path="{s.clip(d if d[0]=="<" else chr(60)+"path d="+chr(34)+d+chr(34)+"/>")}">')
def inside(d,*draw):
    clipped(d)
    for q,col,o in draw: s.path(q,col,opacity=o)
    s.raw('</g>')

# ================================================================== the studio wall: foam pyramids
s.rect(-2,-2,1604,640,'#4a249e')
FT=76
s.defs.append(f'<g id="lq2foam"><path d="M0 0H{FT}L{FT/2} {FT/2}Z" fill="#6b3fd0"/><path d="M0 0V{FT}L{FT/2} {FT/2}Z" fill="#5a30b8"/><path d="M{FT} 0V{FT}L{FT/2} {FT/2}Z" fill="#43209a"/><path d="M0 {FT}H{FT}L{FT/2} {FT/2}Z" fill="#371884"/></g>')
s.raw(''.join(f'<use href="#lq2foam" x="{i*FT-20}" y="{j*FT-30}"/>' for i in range(22) for j in range(9)))
MX,MY,MR=1262,338,276                                          # the meter
s.circle(MX,MY,640,fadeR('#ffb45c',.62,.5,.5)); s.rect(-2,-2,1604,200,fadeL('#1c0f45',.55,0))

# window over the city
WX,WY,WW,WH=22,-14,322,292
s.rect(WX-20,WY-20,WW+40,WH+40,'#c9b6ff',r=12); s.rect(WX-20,WY+WH+6,WW+40,14,'#8f77d9',r=6); s.rect(WX,WY,WW,WH,s.grad('#160b4a','#3a1f9c','#b13fb4','#ff8a9a'))
clipped(f'<rect x="{WX}" y="{WY}" width="{WW}" height="{WH}"/>')
r=random.Random(8)
for _ in range(34):
    a,b,q=r.uniform(WX,WX+WW),r.uniform(0,150),r.uniform(1.4,3.2)
    if not (a>326 and 14<b<50): s.circle(a,b,q,'#ffffff',opacity=.9)          # no star right beside the pin of the card line
s.circle(262,60,70,fadeR('#fff3c4',.6)); s.moon(262,60,34)
for x,w,h,col in ((20,46,120,'#4a249e'),(62,40,164,'#54289f'),(104,54,96,'#4a249e'),(160,42,186,'#5c2ea8'),(204,58,128,'#4a249e'),(262,44,152,'#54289f'),(304,50,104,'#4a249e')): s.rect(x,WY+WH-h,w,h,col)
for x,w,h in ((14,60,70),(78,46,112),(128,62,60),(186,50,92),(240,40,64),(284,64,84)):
    s.rect(x,WY+WH-h,w,h,'#22104f')
    for i in range(int(w//15)):
        for j in range(int(h//19)):
            if r.random()<.62: s.rect(x+6+i*15,WY+WH-h+8+j*19,8,10,r.choice(('#ffe03a','#ffe03a','#ff9ccb','#7ff0f5')))
s.poly([(WX+60,WY),(WX+120,WY),(WX-10,WY+WH),(WX-70,WY+WH)],'#ffffff',opacity=.12); s.raw('</g>')
s.rect(WX+WW/2-7,WY,14,WH,'#c9b6ff'); s.rect(WX,WY+150,WW,12,'#c9b6ff')

# ================================================================== the giant doubt meter
def meter(x,y,q):
    s.circle(x,y,q+40,fadeR('#ffe98a',.9,.8,.6)); s.circle(x+10,y+16,q,NIGHT,opacity=.35)
    s.circle(x,y,q,'#a3246f'); s.circle(x-3,y-4,q-5,s.grad('#ff9ccb','#ff5fa8','#c8327f',angle=60)); s.circle(x,y,q-30,'#7a1f5e'); s.circle(x,y,q-37,s.rgrad('#fffbe0','#fff3b8','#ffd977',cx=.42,cy=.34,r=.75))
    for a in range(0,360,45): bx,by=x+(q-17)*sin(rad(a+22)),y-(q-17)*cos(rad(a+22)); s.circle(bx,by,7,'#7a1f5e'); s.circle(bx-1.5,by-2,4,'#ffd0e6')
    px,py=x,y+64; r1,r0=210,156
    cols=['#1fae7a','#4fcf7e','#a8dd55','#ffe03a','#ffbd2e','#ff8f3c','#ff5f6a','#e0317a']; n=len(cols); A0,A1=-66,66
    for i,col in enumerate(cols):
        a,b=A0+(A1-A0)*i/n+.7,A0+(A1-A0)*(i+1)/n-.7; p=lambda r,t:(px+r*sin(rad(t)),py-r*cos(rad(t))); (x0,y0),(x1,y1),(x2,y2),(x3,y3)=p(r1,a),p(r1,b),p(r0,b),p(r0,a)
        s.path(f'M{f1(x0)} {f1(y0)}A{r1} {r1} 0 0 1 {f1(x1)} {f1(y1)}L{f1(x2)} {f1(y2)}A{r0} {r0} 0 0 0 {f1(x3)} {f1(y3)}Z',col)
    for k in range(17):
        a=A0+(A1-A0)*k/16; l=20 if k%4==0 else 11; s.line(px+(r0-8)*sin(rad(a)),py-(r0-8)*cos(rad(a)),px+(r0-8-l)*sin(rad(a)),py-(r0-8-l)*cos(rad(a)),'#5a2a7a',6 if k%4==0 else 4)
    for a,o in ((8,.10),(20,.16),(31,.24)):
        with s.at(px,py,1,a): s.poly([(-11,24),(11,24),(3,-196),(-3,-196)],'#4a1f8f',opacity=o)
    with s.at(px+7,py+10,1,44): s.poly([(-12,30),(12,30),(3,-200),(-3,-200)],NIGHT,NIGHT,4,opacity=.22)
    with s.at(px,py,1,44): s.poly([(-12,30),(0,30),(0,-202),(-3,-202)],'#6a35ea','#6a35ea',4); s.poly([(0,30),(12,30),(3,-202),(0,-202)],'#33139a','#33139a',4)
    s.circle(px+3,py+5,30,NIGHT,opacity=.25); s.circle(px,py,29,'#33139a'); s.circle(px-2,py-3,22,'#7d55ea'); s.circle(px-8,py-10,6,'#ffffff',opacity=.8)
    s.label(x-124,y+110,'Sure',size=45,color='#0b6b4a',weight=800); s.label(x+112,y+110,'Not sure',size=45,color='#b01559',weight=800)
    s.path(f'M{f1(x-(q-58)*.94)} {f1(y-(q-58)*.30)}A{q-58} {q-58} 0 0 1 {f1(x-(q-58)*.42)} {f1(y-(q-58)*.9)}',stroke='#ffffff',sw=16,opacity=.8)

# back ledge of the desk, with level lights
def ledge():
    s.rect(-2,566,1604,60,'#b02a78'); s.rect(-2,566,1604,14,'#ff86bd'); s.rect(-2,612,1604,16,'#7a1f5e')
    for x0,n in ((452,7),(596,5),(738,8),(880,6)):
        s.rect(x0-8,585,124,22,'#5a1550',r=6)
        for i in range(9): q=('#5fe08a' if i<5 else '#ffe03a' if i<7 else '#ff5a5a'); s.rect(x0+i*12.4,589,9,14,q if i<n else '#8a3a78',r=2)
s.defs.append(''.join(f'<g id="lq2l{i}"><path d="M0 2C-17 -4 -20 -24 -9 -33C-5 -36 -1 -34 0 -30C1 -34 5 -36 9 -33C20 -24 17 -4 0 2Z" transform="rotate(180)" fill="{a}"/><path d="M0 -2C17 4 20 24 9 33C5 36 1 34 0 30Z" fill="{b}"/></g>' for i,(a,b) in enumerate((('#1fae7a','#168a66'),('#5fe08a','#35b873'),('#12806a','#0d6257')))))
def plant(x,y):
    """a hanging pot with long trailing stems; x,y = middle of the rim"""
    r=random.Random(9)
    for m in (-1,0,1): s.path(f'M{x+m*50} {y+4}L{x+m*14} -10',stroke='#ffd9a0',sw=5)
    s.path(f'M{x-56} {y}H{x+56}C{x+56} {y+44} {x+34} {y+66} {x} {y+66}S{x-56} {y+44} {x-56} {y}Z','#ff9d3c'); s.path(f'M{x+14} {y}H{x+56}C{x+56} {y+44} {x+34} {y+66} {x} {y+66}C{x+18} {y+48} {x+18} {y+22} {x+14} {y}Z','#d9702a'); s.path(f'M{x-44} {y+22}l14 12l14 -12l14 12l14 -12l14 12l14 -12l10 8',stroke='#ffe9a8',sw=6)
    s.rect(x-62,y-10,124,20,'#ffb95c',r=10); s.rect(x+10,y-10,52,20,'#e08838',r=10)
    for Q,n in (([(x-50,y-6),(x-78,y+28),(x-70,y+92),(x-84,y+140)],7),([(x-24,y-8),(x-40,y+50),(x-22,y+120),(x-34,y+196)],9),([(x+16,y-8),(x+20,y+60),(x+4,y+150),(x+16,y+262)],12),([(x+46,y-6),(x+62,y+50),(x+48,y+130),(x+58,y+210)],10)):
        D=dense(Q,20); s.path(smooth(Q),stroke='#0d6257',sw=5)
        for j in range(n):
            u=(j+.4)/n*(len(D)-2); (ax,ay),(bx,by)=D[int(u)],D[int(u)+1]; tn=math.degrees(math.atan2(by-ay,bx-ax))-90; s.raw(f'<use href="#lq2l{r.choice((0,0,1,1,2))}" transform="translate({f1(ax)} {f1(ay)}) rotate({tn+(-1 if j%2 else 1)*r.uniform(38,64):.0f}) scale({r.uniform(.82,1.12)*(1-.3*j/n):.2f})"/>')
    for k in range(9): s.raw(f'<use href="#lq2l{r.choice((0,1,2))}" transform="translate({f1(x-48+k*12)} {f1(y-6)}) rotate({(k-4)*24+180:.0f}) scale({r.uniform(.8,1.05):.2f})"/>')
def mic(x,y,h):
    """studio microphone on its foot, with a red light: recording; x,y = foot"""
    s.circle(x,y-157*h/250,170,fadeR('#ff3b52',.75))
    with s.at(x,y,h/250):
        s.ellipse(6,2,62,10,NIGHT,opacity=.3); s.path('M-52 0C-52 -14 -30 -20 0 -20S52 -14 52 0Z','#38207e'); s.path('M8 -20C34 -19 52 -13 52 0H20Z','#22104f'); s.rect(-7,-62,14,46,'#a99be6'); s.rect(1,-62,6,46,'#6d5bb8')
        s.path('M-66 -178V-112C-66 -76 -40 -62 0 -62S66 -76 66 -112V-178',stroke='#a99be6',sw=11); s.path('M66 -178V-112C66 -76 40 -62 0 -62',stroke='#6d5bb8',sw=11,cap='butt')
        for m in (-1,1): s.circle(m*66,-172,11,'#38207e'); s.circle(m*66,-174,5,'#a99be6')
        b='M-46 -204A46 46 0 0 1 46 -204V-118A46 46 0 0 1 -46 -118Z'; s.path(b,'#e4dcff')
        inside(b,('M12 -260H60V-60H4C22 -110 24 -190 12 -260Z','#b3a3ea',None),*[(f'M-50 {yy}H50v9H-50Z','#4a2f9c',None) for yy in range(-238,-172,19)],('M-50 -169H50V-145H-50Z','#ff4a52',None),('M18 -169H50V-145H18Z','#d1243f',None),('M-38 -164H-12V-158H-38Z','#ffd0c8',None),*[(f'M-50 {yy}H50v9H-50Z','#4a2f9c',None) for yy in range(-138,-70,19)])
        s.path('M-34 -206A34 34 0 0 1 -16 -236',stroke='#ffffff',sw=8)
meter(MX,MY,MR); plant(1524,46); ledge(); mic(896,570,222)

# ================================================================== the photo that goes in, always the same one
SX,SY,SW,SH=46,312,346,226
def screen_():
    s.rect(SX-20+10,SY-20+14,SW+40,SH+40,NIGHT,r=20,opacity=.4); s.rect(SX-20,SY-20,SW+40,SH+40,'#38207e',r=20); s.rect(SX-20,SY-20,SW+34,SH+34,'#6a48c8',r=19); s.rect(SX-6,SY-6,SW+12,SH+12,DEEP,r=8)
    clipped(f'<rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" rx="4"/>')
    s.rect(SX,SY,SW,SH,s.grad('#0a0f38','#1a2560','#2c3a78')); s.circle(SX+262,SY+30,15,'#c9d2f2',opacity=.75)
    with s.at(SX,SY,SW/334):
        s.path('M-4 74Q40 50 92 62T190 56T340 66V230H-4Z','#0f1746'); s.ellipse(167,240,190,96,fadeR('#ffe9a8',.55))
        s.path('M44 222C96 168 116 138 100 110C88 88 46 78 -6 74V58C76 60 146 82 167 126C188 82 258 60 340 58V74C288 78 246 88 234 110C218 138 238 168 290 222Z','#5b659e')
        s.path('M44 222C96 168 116 138 100 110C88 88 46 78 -6 74M290 222C238 168 218 138 234 110C246 88 288 78 340 74M-6 58C76 60 146 82 167 126C188 82 258 60 340 58',stroke='#b9c3ea',sw=3.6)
        for d in ('M167 218V194','M167 180V162','M160 146Q152 122 136 107','M122 96Q100 83 76 77','M58 72Q36 68 14 66.5','M174 146Q182 122 198 107','M212 96Q234 83 258 77','M276 72Q298 68 320 66.5'): s.path(d,stroke='#ffe98a',sw=5.4)
        for x,y,h in ((20,120,84),(56,150,58),(306,128,92),(276,160,54),(150,70,34),(184,68,30)): s.path(f'M{x-4} {y}L{x-2} {y-h}H{x+2}L{x+4} {y}ZM{x} {y-h*.38:.0f}L{x-h*.24:.0f} {y-h*.72:.0f}M{x} {y-h*.24:.0f}L{x+h*.24:.0f} {y-h*.62:.0f}','#070a2a','#070a2a',5)
    r=random.Random(12)
    for _ in range(150): z=r.choice((4,5,6)); s.rect(r.uniform(SX,SX+SW-z),r.uniform(SY,SY+SH-z),z,z,r.choice(SPK),opacity=.9)
    s.raw('</g>'); s.path(f'M{SX+12} {SY+66}V{SY+14}H{SX+92}',stroke='#ffffff',sw=6,opacity=.45)
SPK=('#ffffff','#7ff0f5','#ff86bd','#ffe03a','#5fe08a','#9a6bff')
def pipe_():
    """a glass pipe: the photo pours into the desk, specks and all"""
    x,y0,y1,w=219,540,672,46
    s.ellipse(x,y1+4,w+34,22,NIGHT,opacity=.6); s.ellipse(x,y1-2,w+28,20,'#e89a1c'); s.ellipse(x,y1-9,w+28,20,YEL); s.ellipse(x,y1-10,w+8,14,'#5a1550')
    s.path(f'M{x-w} {y0}V{y1-8}A{w} 12 0 0 0 {x+w} {y1-8}V{y0}Z','#9fe9f2',opacity=.42); r=random.Random(4)
    for k in range(46): z=r.choice((7,8,9,10)); xx,yy=x+r.uniform(-w+8,w-14),r.uniform(y0+4,y1-14); s.raw(f'<rect x="{f1(xx)}" y="{f1(yy)}" width="{z}" height="{z}" fill="{r.choice(SPK)}" transform="rotate({r.randint(0,60)} {f1(xx+4)} {f1(yy+4)})"/>')
    s.path(f'M{x-w} {y0}V{y1-8}M{x+w} {y0}V{y1-8}',stroke='#d8fbff',sw=5,opacity=.9); s.line(x-w+15,y0+14,x-w+15,y1-34,'#ffffff',8,opacity=.75)

# ================================================================== the desk, a plane that runs to the horizon
HY=300; k_=lambda y:(y-HY)/700
s.rect(-2,626,1604,380,s.grad('#3a1a86','#2a1264','#23105a'))
s.ellipse(MX-60,630,620,110,fadeR('#ff9a7a',.5))
for y in (664,742,842,972): s.rect(-2,y,1604,3+5*k_(y),'#4a2a9c',opacity=.7)
for u in (-1900,-1300,-760,-260,240,740,1240,1800): s.line(800+u*k_(630),630,800+u*k_(1010),1010,'#3f228f',4)
ROWY=(676,752,850,985)
ON=[(0,500,2),(0,992,4),(0,1138,0),(0,1312,3),(0,1492,1),(1,54,5),(1,404,1),(1,1072,3),(1,1226,2),(1,1404,5),(1,1592,4),(2,108,0),(2,332,3),(2,1318,1),(3,16,4),(3,1212,0)]    # row, x of the lamp, color
OFF=[(2,1552),(3,338)]; CHX=((2,540),(2,1062))                 # row, x of the foot: knocked over, and the two in Chip's hands
FEET=[(i,x-22*k_(ROWY[i]),q) for i,x,q in ON]+[(i,x,None) for i,x in OFF+list(CHX)]
def sw_on(i,col):
    lt,dk=lighten(col,.6),darken(col,.25); s.defs.append(f'<radialGradient id="{i}h"><stop offset="0" stop-color="{col}" stop-opacity=".8"/><stop offset=".45" stop-color="{col}" stop-opacity=".34"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient><radialGradient id="{i}b" cx=".36" cy=".32" r=".8"><stop offset="0" stop-color="#ffffff"/><stop offset=".34" stop-color="{lt}"/><stop offset=".72" stop-color="{col}"/><stop offset="1" stop-color="{dk}"/></radialGradient>')
    s.defs.append(f'<g id="{i}"><ellipse rx="96" ry="36" fill="{col}" opacity=".30"/><ellipse cy="4" rx="62" ry="25" fill="{NIGHT}"/><ellipse cy="-2" rx="58" ry="23" fill="{dk}"/><ellipse cy="-5" rx="50" ry="19" fill="{lt}"/><path d="M-32 -8V-40H32V-8A32 13 0 0 1 -32 -8Z" fill="#a99be6"/><path d="M8 5A32 13 0 0 0 32 -8V-40H8Z" fill="#6d5bb8"/><ellipse cy="-40" rx="32" ry="12" fill="#e4dcff"/><ellipse cy="-40" rx="20" ry="7" fill="#4a2f9c"/><g transform="rotate(5 0 -40)"><path d="M-10 -38L-15 -232H15L10 -38Q0 -34 -10 -38Z" fill="#e4dcff"/><path d="M1 -36L2 -232H15L10 -38Q6 -36 1 -36Z" fill="#9a88d8"/><circle cy="-262" r="128" fill="url(#{i}h)"/><circle cy="-262" r="54" fill="url(#{i}b)"/><path d="M-34 -274A36 36 0 0 1 -12 -296" stroke="#ffffff" stroke-width="10" stroke-linecap="round" fill="none"/></g></g>')
def off_parts(a):
    """a switch that is knocked over: dark lamp. a = tilt to the left"""
    s.ellipse(0,4,62,25,NIGHT); s.ellipse(0,-2,58,23,'#4a3590'); s.ellipse(0,-5,50,19,'#2c1a66')
    s.path('M-32 -8V-40H32V-8A32 13 0 0 1 -32 -8Z','#8576c4'); s.path('M8 5A32 13 0 0 0 32 -8V-40H8Z','#54449c'); s.ellipse(0,-40,32,12,'#b8abe6'); s.ellipse(0,-40,20,7,'#2c1a66')
    with s.at(0,-40,1,-a): s.path('M-10 2L-15 -192H15L10 2Q0 6 -10 2Z','#c4b8ee'); s.path('M1 4L2 -192H15L10 2Q6 4 1 4Z','#7a69bd')
    with s.at(-222*sin(rad(a)),-40-222*cos(rad(a))):
        s.circle(0,0,54,'#4f3e9c'); inside('<circle cx="0" cy="0" r="54"/>',('M22 -58C60 -18 44 34 -30 56H70V-58Z','#35256f',None)); s.path('M-34 -12A36 36 0 0 1 -12 -34',stroke='#a093e0',sw=10); s.path('M46 20A50 50 0 0 1 -14 48',stroke='#6d59c4',sw=6)
COLS=[CYA,YEL,MIN,PIN,ORA,VIO]
for i,col in enumerate(COLS): sw_on(f'lq2s{i}',col)
# glowing links between the switches: the network inside the desk. A link goes dark with its switch
def link(x,y,x2,y2,q): s.line(x,y,x2,y2,'#4a34a4' if q is None else COLS[q],4+6*(k_(y)+k_(y2))/2,opacity=None if q is None else .8)
for i,x,q in FEET:
    if i==0: link(x,676,MX+(x-MX)*.25,620,q)
    for j,x2,q2 in sorted([f for f in FEET if f[0]==i+1 and abs(f[1]-x)<300],key=lambda f:abs(f[1]-x))[:2]: link(x,ROWY[i],x2,ROWY[i+1],None if q2 is None else q)
    if i>=2: u=(x-800)/k_(ROWY[i]); link(x,ROWY[i],800+(u-150)*1.02,1014,q); link(x,ROWY[i],800+(u+150)*1.02,1014,q)
for i,x,q in FEET:
    if x<520 and i in (0,1,2): link(219,668,x,ROWY[i],q)
def put(i,x,q):
    y=ROWY[i]; k=k_(y); s.raw(f'<use href="#lq2s{q}" transform="translate({f1(x-22*k)} {f1(y)}) scale({k:.3f})"/>')
def put_off(i,x):
    with s.at(x,ROWY[i],k_(ROWY[i])): off_parts(64)
pipe_(); screen_(); s.tag(SX+SW/2,SY-24,'Same noisy photo',fill='#ffffff',size=34,color=INK)
for row in (0,1):
    for i,x,q in ON:
        if i==row: put(i,x,q)

# ================================================================== the answers, one card for each take
def card(x,y,t,a,off,rot):
    w,h=184,274
    with s.at(x,y,1,rot):
        s.rect(-w/2+8,10,w,h,NIGHT,r=16,opacity=.35); s.rect(-w/2,0,w,h,'#fff8e4',r=16); s.path(f'M{-w/2} 16a16 16 0 0 1 16 -16H{w/2-16}a16 16 0 0 1 16 16V70H{-w/2}Z',YEL); s.label(0,43,t,size=42,color=INK,weight=800)
        with s.at(-24*sin(rad(a))/.7,186,1,a):
            s.path('M0 0L-36 -98A104 104 0 0 1 36 -98Z',PIN,opacity=.30); r=random.Random(t)
            for _ in range(20): q=r.uniform(42,98); b=r.uniform(-18,18); z=r.choice((5,6,7)); s.rect(q*sin(rad(b))-z/2,-q*cos(rad(b))-z/2,z,z,r.choice(('#22c7d6','#9a6bff','#ff5fa8','#ffb52e')))
            s.path('M0 -10V-62',stroke='#c2185b',sw=20); s.poly([(0,-102),(-30,-60),(30,-60)],'#c2185b','#c2185b',8)
            s.circle(0,0,27,'#fff8e4',stroke='#38207e',sw=10); s.path('M-24 -4H24M0 0V24',stroke='#38207e',sw=9); s.circle(0,0,8,'#38207e')
        for q in range(12): i,j=divmod(q,6); s.circle(-67.5+j*27,229+i*24,9.4,'#4b3a94' if q in off else COLS[(i*2+j*5)%6])
def peg(x,y): s.rect(x-9+3,y-22+4,18,42,NIGHT,r=4,opacity=.3); s.rect(x-9,y-22,18,42,'#b9662f',r=4); s.rect(x-9,y-22,9,42,'#ffc57d',r=4); s.rect(x-10,y-3,20,5,'#8a4a1f')
LINE=[(350,30),(480,46),(690,56),(880,48),(1060,20),(1160,-14)]
s.path(smooth(LINE),stroke=DEEP,sw=13); s.path(smooth(LINE),stroke='#c9b6ff',sw=6)
s.circle(355,33,11,NIGHT,opacity=.3); s.circle(353,30,11,'#c9721f'); s.circle(352,28.5,8.5,'#ffc93d'); s.circle(349.5,26,2.6,'#fff3b8')      # brass pin that holds the line
card(476,48,'Take 1',-42,(2,9),-3); peg(476,44); card(676,58,'Take 2',6,(4,6,11),2); peg(676,54)
for k in range(3): s.circle(784+k*17,196,6.5,'#ffffff')
card(916,50,'Take 20',44,(0,7),-2); peg(916,46)

# ================================================================== Chip on the desk, two switches at a time
for i,x,q in ON:
    if i==2: put(i,x,q)
CX,CY,CS=704,660,300; K=CS/200; AL,AR=42,36; (il,xl),(ir,xr)=CHX; yl=yr=850; kl=kr=k_(850)
with s.at(xl,yl,kl): off_parts(AL)
with s.at(xr,yr,kr): off_parts(AR)
put_off(*OFF[0])
bl=(xl-222*kl*sin(rad(AL)),yl-40*kl-222*kl*cos(rad(AL))); br=(xr-222*kr*sin(rad(AR)),yr-40*kr-222*kr*cos(rad(AR)))
s.ellipse(CX,CY+.82*CS,CS*.62,24,NIGHT,opacity=.45)
s.chip(CX,CY,CS,mood='think',color=CYA,shoes=YEL,arms=False,shadow=False,hat='headset',look=(-5,3),rotate=-5)
hl=(bl[0]+46,bl[1]+8); hr=(br[0]-44,br[1]+14)
s.arm(CX-92*K,CY+26*K,(CX-92*K+hl[0])/2,CY+90*K,*hl,CS,CYA); s.arm(CX+97*K,CY+8*K,CX+124*K,CY+70*K,*hr,CS,CYA); s.glove(*hl,CS); s.glove(*hr,CS)
for i,x,q in ON:
    if i==3: put(i,x,q)
put_off(*OFF[1])
# padded front edge of the desk
s.rect(-2,922,1604,20,fadeL('#120638',0,.6)); s.rect(-2,934,1604,70,s.grad('#ff74b4','#ff5fa8','#d13c88')); s.rect(-2,934,1604,12,'#ffc2de'); s.line(-10,970,1610,970,'#ffd9ea',5,dash='22 16')
s.save('/home/user/sky-book/art/penn-loquercio-2.svg')
