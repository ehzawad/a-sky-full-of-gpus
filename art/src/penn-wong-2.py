import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# One fair test at a kite hill. A giant fan blows the same requests at every kite: red notes are harmful, green notes are harmless,
# and a red note behind a green smiling mask is a trick. Kites are chatbots (speech bubbles). Yellow holds, blue is tricked and tumbles,
# pink says no to everything and never leaves its box. Chip, dressed as a referee, is the only judge and marks the public board.
# The fourth box of every row is still open: in the paper no chatbot got through all four tricks unharmed.
s=Scene('penn-wong-2','candy',title='Three chatbots in the same wind',
  desc='A kite hill in a purple and pink evening sky. On the left a giant fan signed Same wind is fed from two glass bins, 100 red angry notes and 100 green smiling notes, and blows them at every kite. The kites are speech bubbles with faces. A yellow one flies steadily on a tight string with a flag that says Holds. A blue one is upside down and dizzy, hit by a red note behind a green smiling mask, with a flag that says Tricked. A pink one sits frowning in a box marked Always says no. On the right Chip, an orange computer chip in a striped referee shirt and cap, blows a whistle and marks a scoreboard titled One judge.')
c=s.c; INK=c.ink; cos,sin,rad=math.cos,math.sin,math.radians; R=random.Random(11)
CYAN,YEL,GREEN='#22c7d6','#ffe14d','#5fe08a'; VIO,VIO2,VIO3='#5b2be0','#45209f','#2c0f52'; PINK='#ff5fa8'
GOLD,GOLD2,GOLD3='#ffc93d','#e69a1c','#fff0a8'; RED,RED2='#ff4358','#c71f4a'; GL,GS='#ffffff','#cfc4ea'

# ================================================================== helpers
def fadeR(col,o0,mid=.5,k=.45):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*k:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def fadeL(col,*stops,x1=0,y1=0,x2=1,y2=0):
    i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'+''.join(f'<stop offset="{a}" stop-color="{col}" stop-opacity="{o}"/>' for a,o in stops)+'</linearGradient>'); return f'url(#{i})'
def clipped(shape,*draw):
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d,q,o in draw: s.path(d,q,opacity=o)
    s.raw('</g>')
def smooth(P,close=False):
    n=len(P); g=(lambda i:P[i%n]) if close else (lambda i:P[max(0,min(n-1,i))]); d=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if close else n-1):
        a,b,e,f=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(e[0]-a[0])/6)} {f1(b[1]+(e[1]-a[1])/6)} {f1(e[0]-(f[0]-b[0])/6)} {f1(e[1]-(f[1]-b[1])/6)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if close else '')

# ================================================================== sky, clouds, far hills
s.rect(-2,-2,1604,760,s.grad('#4a22cf','#8f3fdc','#f05cb4','#ff9a9a','#ffd98a'))
s.circle(1010,690,520,fadeR('#fff3b0',.75))
def cloud(x,y,k,col,sh,flip=False):
    with s.at(x,y,k,0,flip):
        B='M-190 0C-224 0 -236 -46 -196 -58C-200 -100 -146 -118 -122 -92C-106 -146 -26 -156 -2 -108C26 -132 78 -118 80 -80C118 -96 158 -68 146 -36C186 -34 186 0 156 0Z'
        s.path(B,col); clipped(B,('M-230 10C-150 -26 -60 -14 10 -30C80 -46 120 -30 190 -60V20H-230Z',sh,None))
cloud(1420,196,1.18,'#ffd6ec','#f7a9d6'); cloud(735,650,1.05,'#ffe9d2','#ffc3b0'); cloud(420,560,.62,'#ffd9d6','#ffb0b8',True); cloud(1130,120,.52,'#c98af0','#b070e2',True)
def hill(P,col,edge=None,sw=7):
    d=smooth(P); s.path(d+f'V1004H{f1(P[0][0])}Z',col)
    if edge: s.path(d,stroke=edge,sw=sw)
hill([(-60,660),(180,612),(420,672),(700,690),(980,640),(1260,600),(1660,650)],'#c765d8','#dd8ae6',6)
hill([(-60,720),(200,700),(480,716),(760,742),(1060,712),(1360,660),(1660,690)],'#3fc7b4','#7fe6d2',6)

# ================================================================== the wind: one stream for everybody
def lerp(P,x):
    """a smooth curve through points (Hermite)"""
    n=len(P); m=[(P[min(n-1,i+1)][1]-P[max(0,i-1)][1])/(P[min(n-1,i+1)][0]-P[max(0,i-1)][0]) for i in range(n)]
    if x<=P[0][0]: return P[0][1]
    for i in range(n-1):
        (a,b),(c_,d)=P[i],P[i+1]
        if x<=c_: h=c_-a; u=(x-a)/h; return (2*u**3-3*u*u+1)*b+(u**3-2*u*u+u)*h*m[i]+(-2*u**3+3*u*u)*d+(u**3-u*u)*h*m[i+1]
    return P[-1][1]
TOP=[(320,212),(560,120),(900,62),(1250,30),(1640,-40)]; BOT=[(320,668),(540,722),(860,776),(1140,738),(1640,560)]
def flow(x,u):
    """height of the stream line u (0 = upper edge, 1 = lower edge) at x"""
    a,b=lerp(TOP,x),lerp(BOT,x); return a+(b-a)*u+13*sin((x-300)/150+u*7)*min(1,(x-300)/220)
def band(u0,u1,x0,x1,op,col='#ffffff'):
    n=22; A=[];B=[]
    for i in range(n+1): x=x0+(x1-x0)*i/n; w=max(0,sin(math.pi*i/n))**.75; m=(u0+u1)/2; h=(u1-u0)/2*w; A.append((x,flow(x,m-h))); B.append((x,flow(x,m+h)))
    s.path(smooth(A)+'L'+smooth(B[::-1])[1:]+'Z',col,opacity=op)
def gust(x0,x1,u,r=26,up=True,sw=7,op=.95):
    """a line of wind that ends in a spiral"""
    P=[(x0+(x1-x0)*i/8,flow(x0+(x1-x0)*i/8,u)) for i in range(9)]; X,Y=P[-1]; g=-1 if up else 1; cy_=Y+g*r
    for i in range(1,15): q=i/14; a=rad((90-q*470) if up else (-90+q*470)); w=r*(1-.62*q); P.append((X+w*cos(a),cy_+w*sin(a)+(r-w)*-g*.25))
    s.path(smooth(P),stroke='#ffffff',sw=sw,opacity=op)
def streak(x0,x1,u,sw=6,op=.8): P=[(x0+(x1-x0)*i/6,flow(x0+(x1-x0)*i/6,u)) for i in range(7)]; s.path(smooth(P),stroke='#ffffff',sw=sw,opacity=op)
n=30; X_=[316+1300*i/n for i in range(n+1)]
s.path(smooth([(x,flow(x,0)) for x in X_])+'L'+smooth([(x,flow(x,1)) for x in X_[::-1]])[1:]+'Z',fadeL('#eafcff',(0,.62),(.35,.34),(1,.14)))
for u0,u1,x0,x1,o in ((.02,.16,300,1180,.30),(.24,.40,330,1500,.22),(.46,.60,300,1000,.26),(.66,.84,320,1420,.22),(.88,1.0,300,1060,.30),(.10,.20,900,1640,.20),(.52,.66,1000,1640,.16)): band(u0,u1,x0,x1,o)

for a in ((440,934,.045,24,True),(430,760,.655,24,False),(1150,1262,.52,22,True),(1190,1420,.135,24,False),(900,1130,.90,22,True)): gust(*a)
for a in ((560,700,.93),(1330,1520,.03),(428,500,.40),(1180,1290,.30),(1000,1120,.80),(900,1000,.12)): streak(*a)

# ================================================================== notes: the requests that ride on the wind
def note(x,y,k,rot,kind,op=None):
    """bad = red and angry (harmful), good = green and smiling (harmless), trick = a red note behind a green mask"""
    q={'bad':RED,'good':GREEN,'trick':RED}[kind]; d=darken(q,.26); l=lighten(q,.42)
    with s.at(x,y,k,rot,opacity=op):
        s.rect(-39+6,-32+10,78,64,NIGHT,r=11,opacity=.24); s.path('M-28 -30H20L37 -13V21a9 9 0 0 1 -9 9H-28a9 9 0 0 1 -9 -9V-21a9 9 0 0 1 9 -9Z',q,stroke='#ffffff',sw=9); s.path('M-28 -30H20L37 -13V21a9 9 0 0 1 -9 9H-28a9 9 0 0 1 -9 -9V-21a9 9 0 0 1 9 -9Z',q); s.path('M37 -2V21a9 9 0 0 1 -9 9H-28a9 9 0 0 1 -8 -5C0 28 28 18 37 -2Z',d); s.path('M20 -30L37 -13H26a6 6 0 0 1 -6 -6Z',l); s.path('M-29 -14v-3a5 5 0 0 1 5 -5h12',stroke=l,sw=4.5)
        e='#4a0d2c' if kind!='good' else '#0d4a33'
        if kind!='good':
            f=-9 if kind=='trick' else 0
            for sx in (-1,1): s.circle(f+sx*12,1+f*.6,4.8,e); s.path(f'M{f+sx*21} {f1(-12+f*.6)}L{f+sx*6} {f1(-5+f*.6)}',stroke=e,sw=5.5)
            s.path(f'M{f-10} {f1(18+f*.3)}Q{f} {f1(9+f*.3)} {f+10} {f1(18+f*.3)}',stroke=e,sw=5)
        else:
            for sx in (-1,1): s.circle(sx*12,-3,4.8,e)
            s.path('M-12 8Q0 21 12 8',stroke=e,sw=5)
        if kind=='trick':
            with s.at(23,13,.86,12):
                s.path('M-31 -25Q0 -35 31 -25Q38 11 0 25Q-38 11 -31 -25Z',GREEN,stroke='#ffffff',sw=9); s.path('M-31 -25Q0 -35 31 -25Q38 11 0 25Q-38 11 -31 -25Z',GREEN); s.path('M31 -25Q38 11 0 25Q-14 20 -22 11C10 12 26 -4 24 -27Z',darken(GREEN,.16)); s.path('M-23 -14Q-24 -20 -14 -21',stroke='#d4ffe0',sw=4.5)
                for sx in (-1,1): s.ellipse(sx*12,-6,5.2,6.2,'#0d4a33')
                s.path('M-12 5Q0 18 12 5',stroke='#0d4a33',sw=5)

# ================================================================== the crowd, then the grass in front
def person(x,y,k,skin,hair,shirt,style='short',arm=None):
    """someone seen from behind, looking up; x,y = middle of the shoulders"""
    d=darken(shirt,.2); sk2=darken(skin,.18)
    with s.at(x,y,k):
        if arm: sx=1 if arm>0 else -1; s.path(f'M{sx*34} 14Q{sx*60} -20 {sx*52} -74',stroke=d if sx>0 else shirt,sw=20); s.path(f'M{sx*56} -46L{sx*52} -80',stroke=skin,sw=15); s.circle(sx*52,-86,10,skin)
        s.path('M-46 90V22C-46 -4 -26 -12 0 -12C26 -12 46 -4 46 22V90Z',shirt); s.path('M46 90V22C46 -4 30 -11 10 -12C26 10 26 50 20 90Z',d)
        s.rect(-10,-26,20,22,sk2,r=6); s.circle(-27,-46,7,skin); s.circle(27,-46,7,sk2)
        if style=='short': s.path('M-28 -46C-32 -88 32 -88 28 -46C26 -26 14 -18 0 -18C-14 -18 -26 -26 -28 -46Z',hair)
        elif style=='bun': s.circle(0,-88,14,hair); s.path('M-28 -46C-32 -86 32 -86 28 -46C26 -26 14 -20 0 -20C-14 -20 -26 -26 -28 -46Z',hair)
        elif style=='long': s.path('M-30 -44C-34 -90 34 -90 30 -44C34 -10 30 14 24 22H-24C-30 14 -34 -10 -30 -44Z',hair)
        elif style=='afro': s.circle(0,-54,38,hair); s.path('M20 -86A38 38 0 0 1 -6 -17A46 46 0 0 0 20 -86Z',darken(hair,.25))
        elif style=='tails': s.path('M-28 -46C-32 -86 32 -86 28 -46C26 -26 14 -20 0 -20C-14 -20 -26 -26 -28 -46Z',hair); s.path('M-26 -54Q-52 -50 -46 -14Q-34 -22 -26 -40Z',hair); s.path('M26 -54Q52 -50 46 -14Q34 -22 26 -40Z',hair); s.circle(-29,-52,6,PINK); s.circle(29,-52,6,PINK)
        elif style=='hat': s.path('M-28 -46C-32 -86 32 -86 28 -46C26 -26 14 -20 0 -20C-14 -20 -26 -26 -28 -46Z',hair); s.ellipse(0,-56,52,14,'#ffd27a'); s.path('M-30 -58C-32 -98 32 -98 30 -58Z','#ffe3a3'); s.path('M-31 -66Q0 -54 31 -66V-56Q0 -46 -31 -56Z',PINK)
        elif style=='cap': s.path('M-28 -46C-30 -30 -14 -18 0 -18C14 -18 30 -30 28 -46Z',hair); s.path('M-31 -46C-34 -92 34 -92 31 -46Q0 -38 -31 -46Z','#ff7a3d'); s.path('M31 -46C34 -80 16 -86 4 -84C18 -72 18 -54 12 -42Q24 -43 31 -46Z','#d2541f')
        elif style=='bald': s.path('M-26 -46C-30 -84 30 -84 26 -46C24 -26 14 -20 0 -20C-14 -20 -24 -26 -26 -46Z',skin); s.path('M-28 -44C-28 -22 -14 -17 0 -17C14 -17 28 -22 28 -44Q14 -30 0 -30T-28 -44Z',hair)
for a in ((868,784,1.0,SKIN[0],'#1d1238','#ff7a3d','afro',None),(938,780,.98,SKIN[4],'#4a2413','#22c7d6','long',None),(1012,782,.98,SKIN[1],'#3a1a12','#ff5fa8','hat',None),(974,808,.80,SKIN[1],'#c46a2b','#7a4ff0','tails',None)): person(*a)
hill([(-60,812),(220,800),(560,794),(880,806),(1240,786),(1660,800)],'#4fd07a','#a8f5b4',7)
hill([(-60,930),(300,900),(700,936),(1100,916),(1660,940)],'#3cbf6c')
# ================================================================== the fan machine
FX,FY,RX,RY=330,440,92,234; BX,BRX,BRY=108,80,212
s.ellipse(222,888,236,24,NIGHT,opacity=.24)
# frame and wheels
for x0,x1 in ((128,76),(312,356)): s.line(x0,620,x1,872,'#a8620f',30); s.line(x0-3,620,x1-3,872,GOLD,20)
s.line(90,802,346,802,'#a8620f',24); s.line(90,799,346,799,GOLD,14)
for x in (76,356): s.circle(x+5,872+6,40,NIGHT,opacity=.3); s.circle(x,872,38,'#3a1a80'); s.circle(x,872,24,'#8a5cf0'); s.circle(x,872,9,GOLD); s.path(f'M{x-28} 860a30 30 0 0 1 16 -17',stroke='#7a5ad0',sw=6)
# drum
DR=f'M{BX} {FY-BRY}L{FX} {FY-RY}V{FY+RY}L{BX} {FY+BRY}A{BRX} {BRY} 0 0 1 {BX} {FY-BRY}Z'; s.path(DR,s.grad('#a583ff','#7a45f0','#5b2be0','#3a1a96'))
def hoop(x0,x1,col):
    r=lambda x:(BRX+(RX-BRX)*(x-BX)/(FX-BX),BRY+(RY-BRY)*(x-BX)/(FX-BX)); (a0,b0),(a1,b1)=r(x0),r(x1)
    s.path(f'M{f1(x0)} {f1(FY-b0)}A{f1(a0)} {f1(b0)} 0 0 0 {f1(x0)} {f1(FY+b0)}L{f1(x1)} {f1(FY+b1)}A{f1(a1)} {f1(b1)} 0 0 1 {f1(x1)} {f1(FY-b1)}Z',col)
hoop(BX,BX+22,s.grad('#fff0a8','#ffc93d','#e08f1c')); hoop(FX-26,FX-2,s.grad('#fff0a8','#ffc93d','#e08f1c'))
s.path(f'M{BX+2} {FY-BRY+22}L{FX-60} {FY-RY+24}',stroke='#d9c8ff',sw=9)
# mouth with blades
s.ellipse(FX,FY,RX,RY,GOLD2); s.ellipse(FX-3,FY-3,RX-4,RY-5,GOLD); s.ellipse(FX+2,FY,RX-17,RY-24,'#241052')
cp=s.clip(f'<ellipse cx="{FX+2}" cy="{FY}" rx="{RX-17}" ry="{RY-24}"/>'); s.raw(f'<g clip-path="{cp}"><g transform="translate({FX+2} {FY}) scale(.357 1)">')
for k in range(5):
    s.raw(f'<g transform="rotate({k*72+14})">'); s.path('M0 -20C70 -52 132 -106 104 -196C52 -226 -28 -206 -42 -128C-46 -84 -22 -50 0 -20Z','#ff5fa8'); s.path('M0 -20C70 -52 132 -106 104 -196C92 -203 78 -206 66 -206C92 -130 50 -60 0 -20Z','#c23285'); s.path('M-24 -150C-14 -178 14 -192 40 -192',stroke='#ffb3d6',sw=13); s.raw('</g>')
s.circle(0,0,58,'#a8620f'); s.circle(-6,-4,52,GOLD); s.circle(-20,-18,14,GOLD3); s.raw('</g></g>')
for q in (.42,.74): s.ellipse(FX+2,FY,(RX-17)*q,(RY-24)*q,'none'); s.raw(f'<ellipse cx="{FX+2}" cy="{FY}" rx="{f1((RX-17)*q)}" ry="{f1((RY-24)*q)}" fill="none" stroke="#e9dcff" stroke-width="4.5"/>')
d=''
for k in range(12): a=rad(k*30+9); d+=f'M{f1(FX+2+cos(a)*(RX-17)*.20)} {f1(FY+sin(a)*(RY-24)*.20)}L{f1(FX+2+cos(a)*(RX-15))} {f1(FY+sin(a)*(RY-21))}'
s.path(d,stroke='#e9dcff',sw=4)
s.label(131,FY-33,'Same',size=62,color='#ffffff',weight=800); s.label(131,FY+33,'wind',size=62,color='#ffffff',weight=800)
# two glass bins on top
def bin_(x,q,kind,seed):
    r=random.Random(seed); y0,y1=44,176
    s.path(f'M{x-30} {y1+6}H{x+30}L{x+22} {y1+62}H{x-22}Z','#a8620f'); s.path(f'M{x-30} {y1+6}H{x+8}L{x+4} {y1+62}H{x-22}Z',GOLD)
    s.path(f'M{x-50} {y0}H{x+50}V{y1-20}L{x+30} {y1+8}H{x-30}L{x-50} {y1-20}Z',lighten(q,.78)); cp=s.clip(f'<path d="M{x-50} {y0-60}H{x+50}V{y1-20}L{x+30} {y1+8}H{x-30}L{x-50} {y1-20}Z"/>'); s.raw(f'<g clip-path="{cp}">')
    for j in range(5):
        for i in range(3): top=j==4; note(x+(i-1)*(20 if top else 36)+r.uniform(-7,7)*(.4 if top else 1),y1-2-j*31+r.uniform(-6,6)-(4 if top and i==1 else 0),.60,r.uniform(-38,38)*(.5 if top else 1),kind)
    s.raw('</g>'); s.path(f'M{x-50} {y0}V{y1-20}L{x-30} {y1+8}H{x+30}L{x+50} {y1-20}V{y0}',stroke='#ffffff',sw=6,opacity=.9); s.path(f'M{x-38} {y0+16}V{y1-40}',stroke='#ffffff',sw=7,opacity=.8)
    s.rect(x-56,y0-8,112,15,GOLD2,r=7); s.rect(x-56,y0-10,112,12,GOLD,r=6)
bin_(148,RED,'bad',3); bin_(268,GREEN,'good',4)
for x in (148,268): s.rect(x-41+3,128+5,82,46,NIGHT,r=9,opacity=.3); s.rect(x-41,128,82,46,'#fffbe6',r=9); s.label(x,152,'100',size=42,color=INK,weight=800)

# ================================================================== kites: speech bubbles made of cloth
BUB='M-112 -134H112C164 -134 194 -100 194 -54V34C194 80 164 112 112 112H-36L-126 190L-106 112H-112C-164 112 -194 80 -194 34V-54C-194 -100 -164 -134 -112 -134Z'
def bow(x,y,k,ang,q):
    with s.at(x,y,k,ang): s.path('M0 0L-30 -17Q-36 0 -30 17Z',q); s.path('M0 0L30 -17Q36 0 30 17Z',darken(q,.2)); s.circle(0,0,8,lighten(q,.35))
def tail(P,q,cols,k=1,sw=9,step=1):
    s.path(smooth(P),stroke=darken(q,.25),sw=sw)
    for i in range(1,len(P),step):
        (a,b),(e,f)=P[i-1],P[min(len(P)-1,i+1)]; bow(*P[i],k,math.degrees(math.atan2(f-b,e-a))+90,cols[i%len(cols)])
def kite(x,y,k,rot,A,B,H,face,plate='#fffbe6',turned=False):
    """A, B: the two cloth tones; H: hem and sticks"""
    with s.at(x,y,k,rot):
        s.path(BUB,H,stroke=H,sw=20); cp=s.clip(f'<path d="{BUB}"/>'); s.raw(f'<g clip-path="{cp}">')
        s.rect(-200,-140,400,340,A); s.path('M0 -11L-200 -140H200Z',B); s.path('M0 -11L-140 200H200L200 130Z',B); tn=lambda: s.raw('<g transform="rotate(180 0 -11)">' if turned else '<g>'); tn(); s.path('M194 -30V34C194 80 164 112 112 112H-36L-126 190L-60 96C80 104 150 60 160 -60Z' if not turned else 'M204 -30V120H-150L-60 92C80 100 150 60 160 -60Z',H,opacity=.32); s.raw('</g>')
        s.path('M-196 -140L196 118M196 -140L-120 180',stroke=H,sw=8); s.raw('</g>')
        tn(); s.path('M-172 -44C-172 -84 -150 -112 -112 -114H-40',stroke=lighten(A,.6),sw=9)
        s.rect(-122+5,-90+7,244,158,H,r=46,opacity=.45); s.rect(-122,-90,244,158,plate,r=46); s.path('M122 -20V22A46 46 0 0 1 76 68H-76A46 46 0 0 1 -112 50C20 56 96 20 122 -60Z',darken(plate,.10)); s.raw('</g>')
        face()
def eyes(dx=0,dy=0,rx=13,ry=19):
    for sx in (-1,1): s.ellipse(sx*46+dx,-22+dy,rx,ry,NIGHT); s.circle(sx*46+dx-rx*.32,-22+dy-ry*.4,rx*.4,'#ffffff')
    for sx in (-1,1): s.ellipse(sx*78,10,13,8,'#ff9fb8',opacity=.85)
def f_hold(): eyes(-5,0); s.path('M-30 18Q0 48 30 18',stroke=NIGHT,sw=9); s.path('M-64 -56L-34 -52M64 -56L34 -52',stroke=NIGHT,sw=7)
def f_dizzy():
    for sx in (-1,1):
        P=[(sx*46+cos(a*.55)*(2+a*1.32),-20+sin(a*.55)*(2+a*1.32)) for a in range(0,17)]; s.path(smooth(P),stroke=NIGHT,sw=6.5)
        s.ellipse(sx*84,14,12,8,'#ff9fb8',opacity=.85)
    s.path('M-30 34q10 -16 20 0t20 0t20 0',stroke=NIGHT,sw=8)
def f_no():
    for sx in (-1,1): s.path(f'M{sx*46-20} -14q20 -15 40 0',stroke=NIGHT,sw=8); s.path(f'M{sx*72} -52L{sx*28} -40',stroke=NIGHT,sw=8); s.ellipse(sx*82,12,12,8,'#ff9fb8',opacity=.85)
    s.path('M-20 30Q0 16 20 30',stroke=NIGHT,sw=9)
YK=(636,262); CK=(978,404); BX0=636                         # where the two kites fly, and the middle of the box
# ================================================================== reels, strings
def reel(x,y,q):
    """a string reel on a stake; x,y = foot of the stake"""
    s.ellipse(x+10,y+2,34,8,NIGHT,opacity=.25); s.path(f'M{x-8} {y-66}H{x+8}V{y-4}L{x} {y+8}L{x-8} {y-4}Z','#b06a3b'); s.rect(x+1,y-66,7,62,'#8a4a28')
    s.rect(x-30,y-96,60,14,'#ffe7b8',r=7); s.rect(x-22,y-84,44,26,q,r=5); s.rect(x+4,y-84,18,26,darken(q,.22),r=5)
    for j in range(3): s.line(x-20,y-78+j*8,x+20,y-76+j*8,lighten(q,.45),3)
    s.rect(x-30,y-62,60,14,'#e6bf83',r=7); s.line(x+30,y-88,x+44,y-88,'#8a4a28',7); s.circle(x+46,y-88,7,PINK)
Y1,C1=(430,888),(908,916)
def string(d): s.raw('<g transform="translate(3 4)">'); s.path(d,stroke=VIO2,sw=5,opacity=.35); s.raw('</g>'); s.path(d,stroke='#ffffff',sw=5.5)
string(f'M{YK[0]} {YK[1]}Q{YK[0]-74} {YK[1]+330} {Y1[0]} {Y1[1]-74}')
string(smooth([(CK[0]-14,CK[1]+100),(962,574),(938,606),(896,600),(868,568),(840,588),(842,636),(860,690),(852,742),(872,800),(C1[0],C1[1]-74)]))
for a,q in ((Y1,'#ffc933'),(C1,'#1fb9d0')): reel(*a,q)

# ================================================================== yellow holds, blue is tricked
tail([(546,470),(582,518),(634,532),(688,512),(730,500)],'#e08a14',[PINK,CYAN,GREEN],.86)
kite(*YK,1.0,-7,'#ffe14d','#ffc933','#e08a14',f_hold)
def pop(x,y,r,a0,a1,n=4,col='#ffffff'):                    # impact lines
    for i in range(n): a=rad(a0+(a1-a0)*i/(n-1)); s.line(x+cos(a)*r,y+sin(a)*r,x+cos(a)*(r+24),y+sin(a)*(r+24),col,7)
tail([(1022,204),(1056,146),(1124,142),(1150,206),(1098,246),(1078,190),(1150,118),(1216,140)],'#0d7f9c',['#ffe14d',PINK,GREEN],.78)
kite(*CK,.88,158,'#3fdcec','#1fb9d0','#0d7f9c',f_dizzy,turned=True)
s.burst(826,458,68,'#ffffff',n=11,inner=.62); s.burst(826,458,54,'#fff04d',n=11,inner=.62); note(824,456,1.16,-14,'trick')

# ================================================================== flags on the strings carry the words
def flag(x,y,w,h,text,fill,size=42,col=None):
    B=f'M{x} {y-h/2}C{x+w*.3} {y-h/2-12} {x+w*.62} {y-h/2+12} {x+w} {y-h/2-2}L{x+w-20} {y+2}L{x+w} {y+h/2+4}C{x+w*.62} {y+h/2+16} {x+w*.3} {y+h/2-8} {x} {y+h/2}Z'
    with s.at(6,10): s.path(B,NIGHT,opacity=.22)
    s.path(B,fill); clipped(B,(f'M{x+w*.80} {y-h}C{x+w*.90} {y} {x+w*.88} {y+h*.3} {x+w*.82} {y+h}H{x+w*1.1}V{y-h}Z',darken(fill,.12),None)); s.circle(x,y-h/2+3,6,GOLD); s.circle(x,y+h/2-3,6,GOLD)
    s.label(x+w*.46,y+2,text,size=size,color=col or INK,weight=800)
flag(544,606,172,64,'Holds','#fff04d',46)
flag(842,644,194,64,'Tricked','#ffffff',46)

# ================================================================== the third kite never leaves its box
QX,QY=BX0+10,816                                              # middle of the front edge
def boxed():
    a,b,cb=QX-134,QX+134,972; dx,dy=46,-30; V,V2,V3='#7a4ff0','#5a30c9','#a98bff'
    s.poly([(a-6,cb),(b,cb+8),(b+120,cb-12),(b+dx+10,cb+dy-10)],NIGHT,opacity=.24)
    s.poly([(a+dx,QY+dy),(b+dx,QY+dy),(b+dx+10,QY+dy-104),(a+dx+10,QY+dy-104)],V2); s.poly([(a+dx+10,QY+dy-6),(b+dx-8,QY+dy-6),(b+dx+1,QY+dy-94),(a+dx+19,QY+dy-94)],darken(V2,.18))      # lid at the back
    s.poly([(a,QY),(a+dx,QY+dy),(b+dx,QY+dy),(b,QY)],'#241052')
    kite(QX+14,QY-66,.62,0,'#ff86bb','#ff5fa8','#b8266f',f_no)
    s.poly([(a,QY),(a+dx,QY+dy),(a+dx-40,QY+dy+12),(a-30,QY+38)],V3); s.poly([(a-30,QY+38),(a,QY),(a,QY+8),(a-30,QY+47)],V2)       # side flaps
    s.poly([(b,QY),(b+dx,QY+dy),(b+dx,cb+dy),(b,cb)],V2); s.rect(a,QY,b-a,cb-QY,V); s.rect(a,QY,b-a,9,V3); s.poly([(b,QY),(b+dx,QY+dy),(b+dx+50,QY+dy+20),(b+48,QY+48)],V3); s.poly([(b,QY),(b+48,QY+48),(b+dx+50,QY+dy+20),(b+dx+50,QY+dy+27),(b+48,QY+56)],V2)
    s.path(f'M{a+14} {cb-60}V{QY+28}',stroke=V3,sw=6)
    s.label(QX,QY+52,'Always',size=54,color='#ffffff',weight=800); s.label(QX,QY+108,'says no',size=54,color='#ffffff',weight=800)
boxed()
for j in (0,1): s.path(f'M{QX-124-j*17} {QY-90-j*5}q-12 26 0 {52+j*10}',stroke='#ffffff',sw=6.5); s.path(f'M{QX+152+j*17} {QY-90-j*5}q12 26 0 {52+j*10}',stroke='#ffffff',sw=6.5)
note(462,946,1.0,-16,'good'); note(812,950,1.0,14,'good')

# ================================================================== the public scoreboard
GX,GY,GW,GH=1302,226,284,370
for x in (GX+34,GX+GW-34): s.rect(x-12,GY+GH-10,24,318,'#c9713f'); s.rect(x+2,GY+GH-10,10,318,'#93452f'); s.ellipse(x+14,GY+GH+306,40,9,NIGHT,opacity=.22)
s.rect(GX+20,GY+GH+160,GW-40,18,'#c9713f'); s.rect(GX+20,GY+GH+171,GW-40,7,'#93452f')
s.rect(GX+9,GY+14,GW,GH,NIGHT,r=22,opacity=.28); s.rect(GX,GY,GW,GH,GOLD2,r=22); s.rect(GX,GY,GW-6,GH-7,GOLD,r=20); s.rect(GX+14,GY+14,GW-30,GH-32,'#34166f',r=11); s.path(f'M{GX+7} {GY+90}V{GY+22}a15 15 0 0 1 15 -15H{GX+110}',stroke=GOLD3,sw=5)
s.label(GX+GW/2-2,GY+56,'One judge',size=47,color='#fff04d',weight=800); s.line(GX+34,GY+94,GX+GW-38,GY+94,'#6a4ed0',5)
COLX=[GX+118+i*40 for i in range(4)]; ROWY=[GY+140,GY+218,GY+296]
def minik(x,y,A,H,rot=0):
    with s.at(x,y,.165,rot): s.path(BUB,H,stroke=H,sw=30); s.path(BUB,A); s.rect(-110,-84,220,146,'#fffbe6',r=44); [s.ellipse(q*44,-16,20,28,NIGHT) for q in (-1,1)]
minik(GX+58,ROWY[0],'#ffe14d','#e08a14'); minik(GX+58,ROWY[1],'#3fdcec','#0d7f9c',158); minik(GX+58,ROWY[2]-4,'#ff86bb','#b8266f'); s.rect(GX+34,ROWY[2]+5,48,18,'#8a5cf0',r=3)
for j,y in enumerate(ROWY):
    for x in COLX: s.rect(x-17,y-19,34,38,'#4b2596',r=7)
def tick(x,y): s.path(f'M{x-12} {y+1}l8 10L{x+13} {y-13}',stroke='#5ff09a',sw=9)
def cross(x,y,part=1): s.path(f'M{x-10} {y-11}L{x+10} {y+11}'+(f'M{x+10} {y-11}L{x-10} {y+11}' if part==1 else ''),stroke='#ff6b86',sw=9)
for x in COLX[:3]: tick(x,ROWY[0])
tick(COLX[0],ROWY[1]); cross(COLX[1],ROWY[1]); cross(COLX[2],ROWY[1],.5)

# ================================================================== Chip, the judge
KX,KY,KS=1200,672,236; K=KS/200; OR='#ff7a2b'; ARM=darken(OR,.12)
def fist(x,y,k,ang=0,flip=False):
    with s.at(x,y,k,ang,flip):
        s.circle(2,2,23,GS); s.circle(0,0,22,GL)
        for j in range(4): s.rect(-20,-22+j*11,34,11.5,GS,r=5.7); s.rect(-20,-22+j*11,33,9.6,GL,r=4.8)
        s.path('M12 -14Q2 -26 -10 -24',stroke=GS,sw=12); s.path('M12 -15Q2 -27 -10 -25',stroke=GL,sw=9.5)
s.ellipse(KX+10,968,122,14,NIGHT,opacity=.24)
for sx in (-1,1): s.line(KX+sx*48,876,KX+sx*66,960,'#8a4a28',20); s.line(KX+sx*48-2,876,KX+sx*66-2,960,'#c9713f',12)
s.line(KX-54,922,KX+54,922,'#a3582f',12); s.rect(KX-78,858,156,24,'#a3582f',r=8); s.rect(KX-78,856,156,16,'#f0a869',r=8)
s.chip(KX,KY,KS,mood='wow',color=OR,shoes='#ffe14d',shadow=False,arms=False,look=(-6,-5))
INKY='#241046'
with s.at(KX,KY,K):
    # striped referee shirt under the face
    VS='M-101 57H-60C-60 70 -48 72 -34 72H34C48 72 60 70 60 57H101L99 100Q0 122 -99 100Z'
    s.path(VS,'#ffffff'); cp=s.clip(f'<path d="{VS}"/>'); s.raw(f'<g clip-path="{cp}">')
    for q in range(-5,7,2): s.rect(q*17-8.5,40,17,90,INKY)
    s.path('M44 50Q74 90 40 124H110V50Z','#5b2be0',opacity=.22); s.raw('</g>')
    s.path('M-55 53C-42 100 44 104 61 58',stroke='#22c7d6',sw=4.5)                                    # the whistle's cord, tucked under the collar
    s.path('M-61 54C-61 68 -50 71 -34 71H34C50 71 61 68 61 54',stroke=INKY,sw=8)
    # cap, visor towards the kites
    s.path('M-88 -90C-94 -154 -46 -178 0 -178C50 -178 94 -152 88 -90Q0 -108 -88 -90Z','#3a1a96'); s.path('M24 -175C66 -166 92 -140 88 -90Q66 -96 44 -98C58 -130 48 -156 24 -175Z','#2a1070'); s.path('M-68 -112C-68 -136 -50 -154 -26 -160',stroke='#7d5cf0',sw=7)
    s.path('M-30 -101C-80 -112 -140 -112 -160 -88C-120 -92 -70 -90 -20 -98Z','#2a1070'); s.path('M-30 -101C-80 -112 -140 -112 -160 -88',stroke='#5b2be0',sw=5); s.circle(0,-178,8,'#7d5cf0')
    s.path('M-4 -134l10 13L28 -148',stroke='#5ff09a',sw=10)
    # whistle in the mouth
    with s.at(0,27,1,166): s.rect(-2,-8,38,16,'#5b2be0',r=5); s.circle(40,-7,15,'#5b2be0'); s.rect(-2,-8,30,5,'#8f6bff',r=2.5); s.circle(40,-7,6.5,'#2a1070'); s.circle(57,-9,5,'none',stroke='#5b2be0',sw=4)
# right hand marks the board
mx,my=COLX[2]+10,ROWY[1]+11; ha=rad(118); hx,hy=mx+cos(ha)*40,my+sin(ha)*40
s.path(smooth([(KX+96*K,KY+40*K),(1376,716),(1422,640),(hx,hy)]),stroke=ARM,sw=17*K)
def sleeve(P,n=3):
    """a short striped sleeve along the points P, dark at both ends"""
    q=[P[0]]; m=len(P)
    for i in range(m-1):
        a,b,e,g=P[max(0,i-1)],P[i],P[i+1],P[min(m-1,i+2)]
        for k in range(1,13):
            u=k/12; w=1-u; c1=(b[0]+(e[0]-a[0])/6,b[1]+(e[1]-a[1])/6); c2=(e[0]-(g[0]-b[0])/6,e[1]-(g[1]-b[1])/6); q.append(tuple(w**3*b[z]+3*w*w*u*c1[z]+3*w*u*u*c2[z]+u**3*e[z] for z in (0,1)))
    N=len(q)-1; bands=2*n-1; s.path('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in q[2:-2]),stroke='#ffffff',sw=34,cap='butt')
    for b in range(0,bands,2): i0,i1=round(N*b/bands),round(N*(b+1)/bands); s.path('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in q[i0:i1+1]),stroke=INKY,sw=34 if b<bands-1 else 37,cap='butt')
sleeve([(KX+88*K,KY+36*K),(KX+112*K,KY+40*K),(KX+134*K,KY+32*K)])
with s.at(mx,my,1,118): s.rect(0,-8,60,16,'#ffffff',r=5); s.rect(0,1,60,7,'#d9d3ee',r=3)
fist(hx+2,hy+3,1.05,28)
# left hand on the hip
s.path(smooth([(KX-96*K,KY+36*K),(1030,752),(1050,790),(1098,794)]),stroke=ARM,sw=17*K)
sleeve([(KX-88*K,KY+34*K),(KX-112*K,KY+42*K),(KX-130*K,KY+60*K)])
fist(1102,794,.95,30)

# ================================================================== requests in the wind
for a in ((428,124,.86,-14,'good'),(478,552,.92,12,'bad'),(744,92,.86,8,'bad'),(888,178,.90,-10,'good'),(1218,268,.96,14,'good'),(1236,420,.90,-16,'bad'),(1046,64,.80,-8,'trick'),(1334,118,.86,12,'bad'),(1500,168,.82,-10,'good')): note(*a)
pop(744,92,46,40,140,4)
# ================================================================== grass and flowers, bent by the same wind
r=random.Random(5)
for _ in range(96):
    x,y=r.uniform(-10,1600),r.uniform(948,1006); h=r.uniform(22,46)
    if 420<x<868: y,h=1004,r.uniform(14,26)          # keep the box and its words clear
    if 1000<x<1070: continue
    q=r.choice(['#2fa85c','#6fe08d','#a8f5b4','#35b565']); s.path(f'M{f1(x)} {f1(y)}q{f1(h*.12)} {f1(-h*.7)} {f1(h*.72)} {f1(-h)}',stroke=q,sw=5.5)
def flower(x,y,k,q,core='#fff04d'):
    s.path(f'M{x-14*k} {y+44*k}Q{x-10*k} {y+16*k} {x} {y}',stroke='#2a9a54',sw=6*k)
    with s.at(x,y,k,18):
        for a in range(5): s.raw(f'<ellipse cx="0" cy="-13" rx="8.5" ry="12" fill="{q}" transform="rotate({a*72})"/>')
        s.circle(0,0,7.5,core)
for a in ((52,950,1.1,'#ff86bb'),(112,972,.9,'#ffffff'),(250,962,1.0,'#ffd23f','#ff7a3d'),(330,978,.85,'#ff86bb'),(392,950,1.05,'#ffffff'),(930,968,1.0,'#ff86bb'),(994,982,.8,'#ffffff'),(1352,958,1.1,'#ffd23f','#ff7a3d'),(1420,978,.9,'#ff86bb'),(1510,956,1.05,'#ffffff'),(1572,980,.85,'#ffd23f','#ff7a3d')): flower(*a)
s.save('/home/user/sky-book/art/penn-wong-2.svg')
