import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import re
s=Scene('primer-chatbot','cobalt',title='A chatbot guesses the next word, again and again',
        desc='Chip works a crane that lowers a big car marked mat, very likely, into the empty slot at the end of a train that reads The cat sat on the, while a smaller car, sofa, maybe, and a tiny one, moon, not likely, stay behind.')
INK,CREAM,GOLD='#0b1b57','#fff6e2','#ffc928'
RED,ORANGE,YELLOW,GREEN,AQUA,VIOLET,PINK='#ff4d4d','#ff9230','#ffd52e','#2fd08c','#2ccbe6','#a98aff','#ff6db0'
STEEL,DARK='#232a6b','#141a4d'
YEL,YDK='#ffd02a','#e29a0c'

# ------------------------------------------------ a real camera: the yard is a 3D floor, u = along the track, v = up, w = away from us
SC,F,YH,H,TH,X0=1.125,2200.,342.,468.,math.radians(29),379
CT,ST=math.cos(TH),math.sin(TH)
UP=296                                    # height of the raised yard behind the train
def K(u,w=0): return SC*F/(F-u*ST+w*CT)
def P(u,v,w=0):
    k=K(u,w); return 800+(X0+u*CT+w*ST)*k, YH+(H-v)*k
def U_at(x,w=0):                          # which u is seen at picture column x
    a,b=-4000.,1500.
    for _ in range(60):
        m=(a+b)/2
        if P(m,0,w)[0]<x: a=m
        else: b=m
    return a
class Box:
    """Local drawing space for one vehicle: d-strings in (u right, v up) are projected into the picture."""
    def __init__(b,u0,w0=0,sc=1,lift=0): b.u0,b.w0,b.sc,b.lift=u0,w0,sc,lift
    def pt(b,u,v,w=0): return P(b.u0+u*b.sc,b.lift+v*b.sc,b.w0+w*b.sc)
    def k(b,u=0,w=0): return K(b.u0+u*b.sc,b.w0+w*b.sc)*b.sc
    def path(b,d,fill='none',w=0,stroke=None,sw=0,**kw):
        out='';q=[]
        for t in re.findall(r'[MLCQZ]|-?\d+\.?\d*',d):
            if t.isalpha(): out+=t
            else:
                q.append(float(t))
                if len(q)==2: x,y=b.pt(q[0],q[1],w); out+=f'{f1(x)} {f1(y)} '; q=[]
        return s.path(out,fill,stroke,round(sw*b.k(100,w),1) if sw else 0,**kw)
    def quad(b,pts,fill,**kw): return s.poly([b.pt(*p) for p in pts],fill,**kw)
    def word(b,t,u,v,size,color,w=0,weight=900):
        x,y=b.pt(u,v,w); x1,y1=b.pt(u+1,v,w); x2,y2=b.pt(u,v-1,w)
        s.raw(f'<g transform="matrix({x1-x:.4f} {y1-y:.4f} {x2-x:.4f} {y2-y:.4f} {x:.1f} {y:.1f})" stroke="{color}" stroke-width="1.5" stroke-linejoin="round">'); s.label(0,0,t,size=size,color=color,weight=weight); s.raw('</g>')   # the hairline closes seams inside the letters
def circ(u,v,r):
    k=.5523*r; return f'M{u-r} {v}C{u-r} {v+k} {u-k} {v+r} {u} {v+r}C{u+k} {v+r} {u+r} {v+k} {u+r} {v}C{u+r} {v-k} {u+k} {v-r} {u} {v-r}C{u-k} {v-r} {u-r} {v-k} {u-r} {v}Z'
def rr(u,v,w,h,r):
    k=r*.45; a,b=u+w,v+h
    return f'M{u+r} {v}L{a-r} {v}C{a-k} {v} {a} {v+k} {a} {v+r}L{a} {b-r}C{a} {b-k} {a-k} {b} {a-r} {b}L{u+r} {b}C{u+k} {b} {u} {b-k} {u} {b-r}L{u} {v+r}C{u} {v+k} {u+k} {v} {u+r} {v}Z'
def rc(u,v,w,h): return f'M{u} {v}L{u+w} {v}L{u+w} {v+h}L{u} {v+h}Z'

L,G,E,W=217,20,272,132            # car length, space between cars, engine length, car width
GAP=40                            # the missing car starts here; the last word car ends at u=-G
def wheel(b,u,r=28,hub=GOLD,w=0):
    b.path(circ(u,r,r),DARK,w); b.path(circ(u,r,r*.72),'#5b66b8',w); b.path(circ(u,r,r*.44),hub,w); b.path(circ(u,r,r*.16),DARK,w)
def car(u0,col,text,w0=0,sc=1,lift=0,W=W,big=128,room=34,rivets=(22,L-26)):
    b=Box(u0,w0,sc,lift)
    for u in (46,L-46): b.path(circ(u,28,28),'#0c1140',W-14)
    b.quad([(10,30,8),(L-10,30,8),(L-10,50,8),(10,50,8)],DARK); b.quad([(L-10,30,8),(L-10,30,W-8),(L-10,50,W-8),(L-10,50,8)],'#0c1140')
    b.quad([(L,48,0),(L,48,W),(L,230,W),(L,230,0)],darken(col,.36)); b.quad([(L,60,W*.28),(L,60,W*.74),(L,196,W*.74),(L,196,W*.28)],darken(col,.5))
    b.path(rc(0,48,L,182),col); b.path(rc(0,48,L,26),darken(col,.2)); b.path(rc(L-12,48,12,182),darken(col,.13))
    for u in rivets: b.path(circ(u,61,5),lighten(col,.5))
    b.path('M15 190L15 216L74 216',stroke=lighten(col,.6),sw=7)
    b.quad([(L+5,228,-6),(L+5,228,W+6),(L+5,246,W+6),(L+5,246,-6)],'#cdb88f')
    b.quad([(-5,246,-6),(L+5,246,-6),(L+5,246,W+6),(-5,246,W+6)],lighten(col,.62)); b.path(rc(-5,228,L+10,18),CREAM,-6); b.path(rc(-5,228,L+10,5),'#e6d3ae',-6)
    for u in (46,L-46): wheel(b,u)
    b.path(rc(46,23.5,L-92,9),'#9aa5ea'); b.path(circ(46,28,7),'#dfe5ff'); b.path(circ(L-46,28,7),'#dfe5ff')
    b.word(text,L/2-3,138,min(big,(L-room)/text_w(text,1,900)),ink_on(col,dark=INK))
    return b
def coupler(u0,w0=0,lift=0,g=G):
    b=Box(u0,w0,1,lift); b.path(rc(-12,35,g+24,10),DARK); b.path(circ(g/2,40,9.5),'#9aa5ea'); b.path(circ(g/2,40,4),DARK)

def engine(u0):
    b=Box(u0); red,dk=RED,darken(RED,.25)
    for u in (62,106,150,222): b.path(circ(u,24,24),'#0c1140',W-14)
    b.path('M-24 8L40 8L40 58L13 58Z',GOLD); b.path('M-7 8L24 58L34 58L10 8ZM20 8L38 38L38 8Z','#d9860f')
    b.path(rc(24,40,246,20),DARK)
    b.path(rr(28,70,150,112,30),red); b.path('M28 104C60 92 130 92 178 92L178 70L58 70C40 70 28 84 28 104Z',dk); b.path('M74 162L160 162',stroke=lighten(red,.5),sw=9)
    b.path('M28 100C28 84 40 70 58 70L70 70L70 182L58 182C40 182 28 168 28 152Z',STEEL); b.path('M36 150C38 164 46 172 58 172',stroke='#8f9ae0',sw=7)
    for u in (92,140): b.path(rc(u,70,9,112),GOLD)
    b.path('M52 178L46 232L34 246L34 258L98 258L98 246L86 232L80 178Z',STEEL); b.path('M66 178L66 246L98 246L86 232L80 178Z',DARK); b.path(rc(32,250,68,13),GOLD)
    b.path('M104 180C102 222 152 222 150 180Z',GOLD); b.path('M128 211C144 208 151 198 150 180L132 180Z','#e09a12')
    b.path(rr(10,140,30,38,8),STEEL); b.path(rr(3,146,18,26,8),'#fff2a8')
    b.quad([(270,58,0),(270,58,W),(270,234,W),(270,234,0)],darken(RED,.45))
    b.path(rc(168,58,102,176),red); b.path(rc(254,58,16,176),dk); b.path(rc(168,58,102,28),dk); b.path(rr(184,134,56,70,10),STEEL); b.path(rr(190,140,44,58,7),'#9fe0ff'); b.path('M198 152L220 188',stroke='#ffffff',sw=6)
    b.quad([(278,232,-8),(278,232,W+8),(278,252,W+8),(278,252,-8)],'#cdb88f')
    b.quad([(154,252,-8),(278,252,-8),(278,252,W+8),(154,252,W+8)],lighten(RED,.62)); b.path(rc(154,232,124,20),CREAM,-8); b.path(rc(154,232,124,6),'#e6d3ae',-8)
    for u in (58,102): wheel(b,u,22)
    for u in (160,232): wheel(b,u,38,hub=RED)
    b.path('M160 32L232 32',stroke='#dfe5ff',sw=11); b.path(circ(160,32,8),GOLD); b.path(circ(232,32,8),GOLD)
    return b

def track(w0,u0,u1,sleeper,rail='#e6edff',v=0,gauge=(10,122),step=56,bal=None,edge=None):
    if bal:
        s.poly([P(u0,v,w0-58),P(u1,v,w0-58),P(u1,v,w0+205),P(u0,v,w0+205)],bal); s.poly([P(u0,v,w0-58),P(u1,v,w0-58),P(u1,v-16,w0-70),P(u0,v-16,w0-70)],edge)
    d='';u=u0
    while u<u1:
        q=[P(u,v,w0-30),P(u+24,v,w0-30),P(u+24,v,w0+180),P(u,v,w0+180)]; d+='M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in q)+'Z'; u+=step
    s.path(d,sleeper)
    for g in reversed(gauge):
        s.poly([P(u0,v,w0+g),P(u1,v,w0+g),P(u1,v-6,w0+g),P(u0,v-6,w0+g)],darken(rail,.6)); s.poly([P(u0,v,w0+g),P(u1,v,w0+g),P(u1,v+7,w0+g),P(u0,v+7,w0+g)],rail)
UL,UR=-2500,760

# ------------------------------------------------ sky, sun rays, mountains, hills
s.rect(-2,-2,1604,560,s.grad('#1130a6','#2f6bff','#9ccbff'))
RX,RY=1405,320
d=''
for i in range(22):
    a,b_=2*math.pi*(i+.23)/22,2*math.pi*(i+.73)/22; d+=f'M{RX} {RY}L{f1(RX+1700*math.cos(a))} {f1(RY+1700*math.sin(a))}L{f1(RX+1700*math.cos(b_))} {f1(RY+1700*math.sin(b_))}Z'
s.path(d,'#ffffff',opacity=.12)
def peak(x,y,h,w):                        # quiet blue mountains, so that the white signs stay on top
    s.poly([(x-w,y),(x,y-h),(x+w,y)],'#6ea3ff'); s.poly([(x,y-h),(x+w,y),(x+w*.16,y),(x+w*.10,y-h*.45),(x-w*.05,y-h*.62)],'#4f86f0')
    s.poly([(x,y-h),(x-w*.27,y-h*.73),(x-w*.14,y-h*.78),(x-w*.05,y-h*.68),(x+w*.04,y-h*.79),(x+w*.13,y-h*.69),(x+w*.27,y-h*.73)],'#b9d4ff')
peak(545,520,190,235); peak(1190,520,235,250); peak(1560,520,200,240)
s.hills(474,'#8ce9c9',amp=16,n=5); s.hills(500,'#45cfa3',amp=8,n=4,seed=4)

# ------------------------------------------------ the raised yard and its stone wall
YW=225                                    # the wall stands this far behind the front rail
WT=YW+75                                  # its track
s.poly([P(UL,UP,YW),P(UR,UP,YW),P(UR,UP,900),P(UL,UP,900)],'#45cfa3')
track(WT,UL,UR,'#1d8f74',v=UP,rail='#dfe8ff')
s.poly([P(UL,UP,YW),P(UR,UP,YW),P(UR,-10,YW),P(UL,-10,YW)],'#2a2f8f')
d=''
for j,v in enumerate((240,190,140,90,40)):
    a,b_=P(UL,v,YW),P(UR,v,YW); d+=f'M{f1(a[0])} {f1(a[1])}L{f1(b_[0])} {f1(b_[1])}'
    u=-2200+(55 if j%2 else 0)
    while u<600: a,b_=P(u,v,YW),P(u,v+50,YW); d+=f'M{f1(a[0])} {f1(a[1])}L{f1(b_[0])} {f1(b_[1])}'; u+=110
s.path(d,stroke='#3d45b0',sw=5)
s.poly([P(UL,UP,YW-14),P(UR,UP,YW-14),P(UR,UP,YW+12),P(UL,UP,YW+12)],'#ffffff'); s.poly([P(UL,UP,YW-14),P(UR,UP,YW-14),P(UR,UP-22,YW-14),P(UL,UP-22,YW-14)],CREAM); s.poly([P(UL,UP-22,YW-14),P(UR,UP-22,YW-14),P(UR,UP-32,YW-14),P(UL,UP-32,YW-14)],'#1c206b')

# ------------------------------------------------ Chip's crane, a wagon on the raised track
LIFT=352
hx,hy=P(GAP+L/2-4,246+LIFT,75)
DU=U_at(150,WT); DL=U_at(726,WT)-DU; D=Box(DU,WT,1,UP)
def deck(x): return P(U_at(x,WT),UP+82,WT)[1]          # y of the deck top at column x
for u in (58,136,DL-190,DL-112): D.path(circ(u,24,24),'#0c1140',120)
# boom
TX,TY=hx,38; px,py=650,282; ang=math.degrees(math.atan2(TY-py,TX-px)); BL=math.hypot(TX-px,TY-py)
DX,DR=226,deck(226)-74                    # winch drum
s.line(DX+20,DR+47,600,deck(600)-22,'#dfe8ff',6)
with s.at(px,py,1,ang):
    d='';n=13;w0=26
    for i in range(n):
        a=46+i*(BL-92)/n; b_=46+(i+1)*(BL-92)/n; d+=f'M{f1(a)} {w0 if i%2 else -w0}L{f1(b_)} {-w0 if i%2 else w0}'
    s.path(d,stroke=YDK,sw=10)
    s.path(f'M0 8L46 {w0}H{f1(BL-46)}L{f1(BL)} 6',stroke=YDK,sw=16); s.path(f'M0 -8L46 {-w0}H{f1(BL-46)}L{f1(BL)} -6',stroke=YEL,sw=16)
ty=deck(px)
s.poly([(px-28,282),(px+28,282),(px+64,ty+6),(px-52,ty+4)],YEL); s.poly([(px+4,282),(px+28,282),(px+64,ty+6),(px+20,ty+5)],YDK)
s.circle(px,py,31,STEEL); s.circle(px,py,14,GOLD); s.circle(TX,TY,24,STEEL); s.circle(TX,TY,10,GOLD)
# winch drum: its cable runs along the deck into the tower
s.circle(DX,DR,54,STEEL); s.circle(DX,DR,45,'#dfe8ff')
for q in (38,30,22): s.circle(DX,DR,q,'none',stroke='#93a6ea',sw=4)
s.poly([(DX-46,deck(DX-46)+4),(DX-13,DR-4),(DX+13,DR-4),(DX+46,deck(DX+46)+4)],YEL); s.poly([(DX+2,DR-4),(DX+13,DR-4),(DX+46,deck(DX+46)+4),(DX+18,deck(DX)+4)],YDK); s.circle(DX,DR,17,STEEL); s.circle(DX,DR,7,GOLD)
# deck with hazard stripes
D.quad([(DL,38,0),(DL,38,62),(DL,82,62),(DL,82,0)],'#a8690a'); D.path(rc(0,38,DL,44),YEL); uu=-10; d=''
while uu<DL-14: a=max(0,uu); d+=f'M{a} 38L{uu+25} 68L{min(DL,uu+47)} 68L{uu+22} 38Z'; uu+=44
D.path(d,INK); D.path(rc(0,76,DL,6),'#fff0a8')
for u in (58,136,DL-150,DL-62): wheel(D,u,24)

# Chip drives the crane, leaning into the lever
CS=208; k=CS/200; CX=380; CY=deck(CX)-162*k; LEAN=5; lc,ls=math.cos(math.radians(LEAN)),math.sin(math.radians(LEAN))
def chip_pt(x,y): return CX+(x*lc-y*ls)*k,CY+(x*ls+y*lc)*k
h1,h2=chip_pt(190,30),chip_pt(204,-8)     # Chip's two gloves in the push pose
def lever(q): return h1[0]+(h2[0]-h1[0])*q,h1[1]+(h2[1]-h1[1])*q
foot=lever(-3.05); knob=lever(2.05)
s.rect(foot[0]-34,deck(foot[0])-20,68,24,STEEL,r=9)
s.chip(CX,CY,CS,pose='push',mood='joy',color='#ff5d5d',shoes='#23d3a3',shadow=False,rotate=LEAN)
for ex in (-23,23): s.ellipse(*chip_pt(ex,-14),13*k,18*k,'#efeaff')
for ex in (-16,29): s.ellipse(*chip_pt(ex,-17),11*k,16*k,NIGHT); s.circle(*chip_pt(ex+1.5,-24),4.4*k,'#ffffff')
s.line(*foot,*knob,'#e8edff',17); s.circle(*knob,23,PINK); s.circle(knob[0]-6,knob[1]-7,7,'#ffe0ee')
for h in (h1,h2): s.glove(*h,CS)
with s.at(CX,CY,k,LEAN):                  # engine driver's striped cap
    cap='M-84 -92C-104 -146 -64 -180 0 -180C64 -180 104 -146 84 -92Z'; cp=s.clip(f'<path d="{cap}"/>')
    s.path(cap,'#ffffff'); s.raw(f'<g clip-path="{cp}">')
    for i in range(-4,5): s.path(f'M{i*24} -92Q{i*28} -140 {i*17} -186',stroke='#2f6bff',sw=9)
    s.path('M40 -190C80 -170 90 -130 70 -92H110V-190Z',INK,opacity=.18); s.raw('</g>')
    s.rect(-88,-108,176,20,INK,r=8); s.path('M10 -98C60 -106 124 -100 146 -78C116 -70 60 -76 10 -86Z',INK); s.circle(0,-98,12,GOLD)

# the less likely words wait on the raised track
def waiting(x,text,sc,tagtext,tagcol):
    b=car(U_at(x,WT),PINK,text,w0=WT,sc=sc,lift=UP,W=112); a,z=b.pt(L/2,246,0); s.tag(a+16,z-40,tagtext,fill=tagcol,size=34,color=INK)
waiting(772,'moon',.56,'not likely','#fffdf4'); waiting(950,'sofa',.78,'maybe','#ffefad')

# ------------------------------------------------ main track and the train of chosen words
s.poly([P(UL,0,YW),P(UR,0,YW),(1604,1004),(-4,1004)],'#2fbf92')
track(0,UL,UR,'#33307a',bal='#8fabf9',edge='#5470d6')
U0=-(E+G+5*(L+G))
s.poly([P(U0,0,10),P(-G,0,10),P(-G+44,0,176),P(U0,0,176)],NIGHT,opacity=.35)
# steam rises straight up: the train is waiting for its next car
cx,cy=Box(U0).pt(66,262)
puffs=[(4,-28,26),(-10,-72,38),(20,-128,50),(-16,-194,62),(26,-270,74),(-22,-356,86),(36,-446,96)]
for dx,dy,r in puffs: s.circle(cx+dx+9,cy+dy+11,r,'#8fb3fb')
for dx,dy,r in puffs: s.circle(cx+dx,cy+dy,r,'#d5e4ff')
for dx,dy,r in puffs: s.circle(cx+dx-r*.13,cy+dy-r*.13,r*.80,'#f4f8ff')
for dx,dy,r in puffs[1:]: s.path(f'M{f1(cx+dx+r*.62)} {f1(cy+dy+r*.1)}A{f1(r*.62)} {f1(r*.62)} 0 0 1 {f1(cx+dx-r*.1)} {f1(cy+dy+r*.62)}',stroke='#b4ceff',sw=round(r*.11,1))
engine(U0)
u=U0+E
for t,col in (('The',ORANGE),('cat',YELLOW),('sat',GREEN),('on',AQUA),('the',VIOLET)):
    u+=G; car(u,col,t,rivets=(22,) if t=='the' else (22,L-26)); u+=L
for i in range(5): coupler(U0+E+i*(L+G))
# the gap: a dashed car with a question mark
g=Box(GAP)
g.path(rc(0,48,L,198),'#0d1450',opacity=.55)
cs=[g.pt(0,48),g.pt(L,48),g.pt(L,246),g.pt(0,246)]
for i in range(4):
    (x0,y0),(x1,y1)=cs[i],cs[(i+1)%4]; ln=math.hypot(x1-x0,y1-y0); n=round(ln/46); q=ln/(n+.58); s.line(x0,y0,x1,y1,'#ffffff',9,dash=f'{q*.58:.2f} {q*.42:.2f}')
for u in (46,L-46):
    q=2*math.pi*28*g.k(u)*(1+CT)/2/8; g.path(circ(u,28,28),'#0d1450',stroke='#ffffff',sw=7,dash=f'{q*.55:.2f} {q*.45:.2f}')
g.word('?',L/2,146,190,'#ffffff')

# the chosen car on the hook
s.line(TX,TY+20,hx,hy-96,'#dfe8ff',7)
m=Box(GAP,0,1,LIFT)
for a in ((10,246,140),(L-10,246,140)): s.line(hx,hy-88,*m.pt(*a),'#a9c2ff',6)
car(GAP,PINK,'mat',lift=LIFT,big=150)
for a in ((10,246,4),(L-10,246,4)): s.line(hx,hy-88,*m.pt(*a),'#eef3ff',7)
s.circle(hx,hy-94,20,'#ff5d5d'); s.circle(hx,hy-94,8,CREAM)
s.tag(hx,hy-34,'very likely',fill='#ffd83d',size=36,color=INK)

ax,ay0=P(GAP+L/2,LIFT-14,0); ay1=g.pt(L/2,246)[1]-26
s.arrow(ax,ay0,ax,ay1,color=INK,sw=34,head=58); s.arrow(ax,ay0+2,ax,ay1-6,color=YEL,sw=20,head=42)

# ------------------------------------------------ meadow in front, flowers, and a cat that is waiting for its mat
R=random.Random(5); d=''
for i in range(24):
    x=26+i*66+R.uniform(-18,18); y=P(U_at(x,-70),-16,-70)[1]+R.uniform(22,42); q=R.uniform(.85,1.3)
    for tx,ty_,bw in ((-17,-17,3.4),(1,-28,4),(18,-19,3.4)): d+=f'M{f1(x-bw*q+tx*.12*q)} {f1(y)}Q{f1(x+(tx*.35-bw*.6)*q)} {f1(y+ty_*.6*q)} {f1(x+tx*q)} {f1(y+ty_*q)}Q{f1(x+(tx*.45+bw)*q)} {f1(y+ty_*.42*q)} {f1(x+bw*q+tx*.12*q)} {f1(y)}Z'
s.path(d,'#1c9675')
s.path('M-4 838C160 806 330 838 520 880C760 934 1100 938 1604 972V1004H-4Z','#12806f'); s.path('M-4 838C160 806 330 838 520 880C760 934 1100 938 1604 972',stroke='#3fd0a4',sw=7)
def meadow(x):                            # top line of the front meadow
    q=[(0,838),(160,822),(330,838),(520,880),(760,921),(1000,940),(1300,954),(1604,972)]
    for (a,ya),(b,yb) in zip(q,q[1:]):
        if a<=x<=b: return ya+(yb-ya)*(x-a)/(b-a)
    return 838
for col,lo,hi,sd in (('#0e6d61',.62,.92,3),('#19937c',.34,.62,8)):
    R=random.Random(sd); d=''
    for i in range(44):
        x=i*37+R.uniform(-15,15); h=R.uniform(lo,hi)*(1000-meadow(max(0,min(1600,x)))); b_=R.uniform(-22,22); d+=f'M{f1(x-7)} 1006Q{f1(x-5+b_*.2)} {f1(1000-h*.6)} {f1(x+b_)} {f1(1000-h)}Q{f1(x+7+b_*.3)} {f1(1000-h*.5)} {f1(x+7)} 1006Z'
    s.path(d,col)
def flower(x,y,r,col,kind=0,lean=0):
    base=1010; s.path(f'M{f1(x+lean)} {base}Q{f1(x+lean*.3)} {f1((y+base)/2)} {f1(x)} {f1(y)}',stroke='#0b5a55',sw=round(r*.2,1))
    ly=y+r*1.9
    for q in (-1,1): s.path(f'M{f1(x+lean*.3)} {f1(ly+r*.5)}q{f1(q*r*.35)} {f1(-r*.95)} {f1(q*r*1.25)} {f1(-r*.75)}q{f1(-q*r*.2)} {f1(r*.95)} {f1(-q*r*1.25)} {f1(r*.75)}Z','#23a583' if q<0 else '#0f6b60')
    if kind==0:
        s.raw(f'<g transform="translate({f1(x)} {f1(y)})" fill="{col}">'+''.join(f'<ellipse cy="{f1(-r*.62)}" rx="{f1(r*.29)}" ry="{f1(r*.42)}" transform="rotate({a})"/>' for a in range(0,360,45))+'</g>')
        s.circle(x,y,r*.36,GOLD if col!=GOLD else '#ff7a2e'); s.circle(x-r*.1,y-r*.1,r*.13,'#fff3c0')
    else:
        with s.at(x,y,r/34): s.path('M-30 -36L-14 -12L0 -42L14 -12L30 -36V2C30 26 16 36 0 36S-30 26 -30 2Z',col); s.path('M14 -12L30 -36V2C30 26 16 36 0 36C12 22 16 6 14 -12Z',darken(col,.22)); s.path('M-20 -8V8',stroke=lighten(col,.6),sw=6)
for f in ((60,884,44,RED,1,-8),(150,866,40,'#ffffff',0,10),(238,900,46,GOLD,0,-6),(330,880,38,PINK,1,8),(414,928,42,'#ffffff',0,-10),(500,922,36,ORANGE,1,6),(590,950,36,PINK,0,-6),(686,944,30,GOLD,1,8),(770,966,30,'#ffffff',0,0),(864,962,26,RED,1,-6),(1368,952,32,PINK,1,6),(1446,962,31,'#ffffff',0,-4),(1524,950,33,GOLD,1,6)): flower(*f)
def cat(x,y,k):
    o,od,cr='#ff9d42','#e5761f','#ffe9c8'
    with s.at(x,y,k):
        s.ellipse(-6,2,112,13,NIGHT,opacity=.3)
        s.path('M-64 -14C-124 -4 -150 -48 -126 -82C-112 -100 -90 -90 -98 -70',stroke=od,sw=22)
        s.path('M-16 -152C-62 -128 -100 -80 -90 -32C-87 -10 -78 0 -60 0H50C66 0 66 -18 50 -19L42 -20C46 -52 66 -104 40 -154Z',o)
        s.path('M40 -150C62 -110 50 -66 43 -34C30 -56 20 -108 26 -148Z',cr)
        s.path('M-84 -32C-84 -74 -20 -78 -14 -32C-12 -12 -22 0 -34 0H-60C-76 0 -84 -12 -84 -32Z',mix(o,od,.4)); s.rect(-48,-16,60,16,o,r=8)
        s.path('M18 -64Q22 -30 20 -6',stroke=od,sw=5)
        for q in ('M-46 -130Q-34 -118 -16 -117','M-69 -104Q-54 -92 -34 -92','M-84 -74Q-70 -68 -56 -70'): s.path(q,stroke=od,sw=10)
        s.path('M-20 -146Q12 -128 44 -146',stroke=RED,sw=13); s.circle(30,-131,10,GOLD)
        with s.at(24,-186,1,-26):
            s.path('M12 -32L30 -68L48 -22Z',od); s.ellipse(0,0,50,43,o); s.path('M-42 -20L-34 -70L4 -40Z',o); s.path('M-33 -30L-29 -54L-10 -39Z','#ffb8a6')
            s.ellipse(35,13,24,17,cr); s.path('M46 -2h16q-2 12 -9 12t-7 -12Z','#e8446a'); s.path('M52 11q-4 12 -17 8',stroke='#7a3a10',sw=4)
            s.ellipse(17,-8,8,12,NIGHT); s.circle(19.5,-13,3.4,'#ffffff')
            for q in ('M-8 -41L-5 -24','M8 -41L8 -26'): s.path(q,stroke=od,sw=8)
            for q in ('M22 14L-12 18','M23 20L-8 32'): s.path(q,stroke='#ffffff',sw=3.5)
cat(1158,993,.86)
s.speech(746,92,'What comes next?',tail=(-198,92),size=40,maxw=460,fill='#ffffff',color=INK)
s.save('/home/user/sky-book/art/primer-chatbot.svg')
