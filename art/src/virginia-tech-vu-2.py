import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('virginia-tech-vu-2','spring',title='A locked pinball table and its launcher',
  desc='In a neon arcade, Chip holds a card with an old setting and turns one of six number wheels at the launcher of a giant pinball table. The table lies under a glass lid with a big padlock. A dashed trail leads to an old target that is lit, and a bright trail with a steel ball leads to a new target beside it.')
R=random.Random(5)
# ---------- arcade at night
s.rect(-2,-2,1604,1004,s.grad('#1c0f52','#4a1f96','#8b2fa8'))
for x,cc,sc in ((-20,'#ff6392','#38c6e8'),(172,'#1fb6c9','#ffc51f'),(1216,'#ffc51f','#ff6392'),(1404,'#7b5cf5','#5fe08a')):
    with s.at(x,60):
        s.rect(0,0,178,560,darken(cc,.25),r=16); s.rect(0,0,150,560,cc,r=16); s.rect(12,16,126,58,'#2a1457',r=8); s.rect(12,16,126,58,'none',r=8,stroke='#fff3b0',sw=5)
        for k in range(5): s.circle(28+k*24,45,8,('#ffc51f','#ff6392','#5fe08a','#38c6e8','#ffffff')[k])
        s.rect(14,92,122,132,'#1a0d40',r=8); s.rect(22,100,106,116,sc,r=5); s.path('M22 190q28 -46 54 -18t52 -24V211q0 5 -5 5H27q-5 0 -5 -5Z',darken(sc,.35)); s.circle(50,128,11,'#ffffff',opacity=.85)
        s.poly([(-8,250),(158,250),(170,300),(-20,300)],darken(cc,.35)); s.circle(34,276,12,'#ffc51f'); s.line(96,272,96,246,'#ffffff',6); s.circle(96,242,11,'#ff6392')
for d,cc in (('M-10 34H1610','#ff6392'),('M-10 20H1610','#5ff0e0')): s.path(d,stroke=cc,sw=18,opacity=.25); s.path(d,stroke=lighten(cc,.35),sw=6)
s.rect(-2,560,1604,444,s.grad('#3a1a86','#1d0f56'))
for k in range(-6,16): s.path(f'M{800+(k-5)*90} 560L{800+(k-5)*330} 1004',stroke='#6d3cc9',sw=4,opacity=.6)
for y in (590,634,700,800,930): s.path(f'M-10 {y}H1610',stroke='#6d3cc9',sw=4,opacity=.6)
# ---------- the table in perspective: u right, v away from us
def T(u,v): w=v/(v+1.05*(1-v)) if 0 else v; k=1-.36*v; return 610+(u-.5)*1060*k, 916-690*(v*(1-.13*v)/.87), k
def quad(u0,v0,u1,v1): return [T(u0,v0)[:2],T(u1,v0)[:2],T(u1,v1)[:2],T(u0,v1)[:2]]
a,b,cc,d=quad(0,0,1,1)
s.poly([(a[0]+20,a[1]+70),(b[0]+60,b[1]+60),(cc[0]+60,cc[1]+30),(a[0],a[1])],'#120833',opacity=.5)
s.poly([(a[0]-44,a[1]+18),(b[0]+44,b[1]+18),(b[0]+34,b[1]+92),(a[0]-34,a[1]+92)],'#c2316f'); s.poly([(a[0]-44,a[1]+18),(b[0]+44,b[1]+18),(b[0]+42,b[1]+34),(a[0]-42,a[1]+34)],'#ff8fb4')
s.poly([(b[0]+44,b[1]+18),(cc[0]+34,cc[1]-18),(cc[0]+34,cc[1]+20),(b[0]+34,b[1]+92)],'#8a1f56')
s.poly([(a[0]-44,a[1]+18),(b[0]+44,b[1]+18),(cc[0]+34,cc[1]-22),(d[0]-34,d[1]-22)],'#ff6392'); s.poly([a,b,cc,d],s.grad('#0f7f8c','#0a4f78'))
s.defs.append('<clipPath id="pbf"><path d="M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in (a,b,cc,d))+'Z"/></clipPath>')
s.raw('<g clip-path="url(#pbf)">')
def ring(u,v,r,col,op=None): x,y,k=T(u,v); s.ellipse(x,y,r*k,r*k*.66,col,opacity=op)
ring(.42,.60,420,'#17a0a8',.55); ring(.42,.60,300,'#0f8794',.7); ring(.42,.60,180,'#1fb6c9',.5)
for q in range(14): u,v=R.uniform(.05,.85),R.uniform(.08,.9); ring(u,v,9,('#ffe14d','#ff9ac2','#a6ffe6')[q%3],.9)
# launcher lane at the right
s.poly(quad(.885,0,1,1.0),'#0b2f55'); s.poly(quad(.885,0,.897,.86),'#ffc51f')
def curve(pts,col,sw,dash=None,op=None):
    P=[T(*q)[:2] for q in pts]; g=f'M{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(len(P)-1):
        a=P[i-1] if i else P[i]; b=P[i]; e=P[i+1]; h=P[i+2] if i+2<len(P) else e; g+=f'C{f1(b[0]+(e[0]-a[0])/6)} {f1(b[1]+(e[1]-a[1])/6)} {f1(e[0]-(h[0]-b[0])/6)} {f1(e[1]-(h[1]-b[1])/6)} {f1(e[0])} {f1(e[1])}'
    s.path(g,stroke=col,sw=sw,dash=dash,opacity=op)
def bumper(u,v,r,col):
    x,y,k=T(u,v); r*=k; s.ellipse(x+10,y+16,r*1.12,r*.74,'#04223f',opacity=.45); s.ellipse(x,y,r,r*.68,darken(col,.3)); s.ellipse(x,y-16*k,r*.92,r*.60,'#fff8e6'); s.ellipse(x,y-24*k,r*.74,r*.48,col); s.ellipse(x,y-28*k,r*.42,r*.27,lighten(col,.5))
# ramp and rails
curve([(.03,.12),(.05,.45),(.09,.75),(.22,.93)],'#083a5c',44); curve([(.03,.12),(.05,.45),(.09,.75),(.22,.93)],'#ff9f2e',28); curve([(.03,.12),(.05,.45),(.09,.75),(.22,.93)],'#ffd98a',6)
# trails
old=[(.94,.10),(.945,.55),(.90,.90),(.72,.95),(.50,.86),(.33,.72)]; new=[(.94,.10),(.95,.60),(.88,.94),(.70,.93),(.60,.74),(.585,.52)]
curve(old,'#ffffff',9,dash='4 24',op=.85); curve(new,'#ffe14d',30,op=.28); curve(new,'#ffe14d',14); curve(new,'#fffbe0',5)
bumper(.20,.50,74,'#7b5cf5'); bumper(.40,.46,66,'#ff6392'); bumper(.74,.56,66,'#5fe08a')
def target(u,v,r,lit):
    x,y,k=T(u,v); r*=k
    if lit: s.ellipse(x,y,r*1.5,r*1.02,'#ffe14d',opacity=.28)
    for q,col in ((1,'#ffffff'),(.78,'#ff5a4d' if lit else '#38c172'),(.54,'#ffffff'),(.30,'#ff5a4d' if lit else '#38c172')): s.ellipse(x,y,r*q,r*q*.68,col)
target(.29,.70,80,False); target(.575,.45,92,True)
x,y,_=T(.29,.70); s.path(f'M{x-22} {y-20}l16 18l30 -40',stroke='#113f2f',sw=13)
# slingshots and flippers
for m in (0,1):
    f=(lambda u: u) if not m else (lambda u:.88-u)
    p=[T(f(.14),.36),T(f(.14),.21),T(f(.27),.14)]; s.poly([(q[0]+8,q[1]+14) for q in p],'#04223f',opacity=.45); s.poly([q[:2] for q in p],'#ffc51f',stroke='#fff3b0',sw=9); s.poly([(sum(q[0] for q in p)/3+(q[0]-sum(w[0] for w in p)/3)*.45,sum(q[1] for q in p)/3+(q[1]-sum(w[1] for w in p)/3)*.45) for q in p],'#ff6392')
    g=T(f(.27),.085); h=T(f(.40),.035); s.path(f'M{f1(g[0]+5)} {f1(g[1]+12)}L{f1(h[0]+5)} {f1(h[1]+12)}',stroke='#04223f',sw=36,opacity=.45); s.path(f'M{f1(g[0])} {f1(g[1])}L{f1(h[0])} {f1(h[1])}',stroke='#ffffff',sw=34); s.path(f'M{f1(g[0])} {f1(g[1])}L{f1(h[0])} {f1(h[1])}',stroke='#ff5a4d',sw=20)
# steel ball on its way
x,y,_=T(.66,.875); s.ellipse(x+8,y+14,30,16,'#04223f',opacity=.4); s.circle(x,y-6,28,'#a9b4d6'); s.circle(x-4,y-10,22,'#d9e0f4'); s.circle(x-10,y-17,8,'#ffffff')
# glass over everything
s.poly([a,b,cc,d],'#c8f6ff',opacity=.10)
for u0,u1 in ((.02,.13),(.16,.20),(.56,.64)): s.poly([T(u0,0)[:2],T(u1,0)[:2],T(u1+.22,1)[:2],T(u0+.22,1)[:2]],'#ffffff',opacity=.13)
s.raw('</g>')
s.poly([a,b,cc,d],'none',stroke='#d8fbff',sw=8)
# back box
bx0,by=d[0]-34,d[1]-22
s.poly([(d[0]-20,by),(cc[0]+20,by),(cc[0]+44,by-176),(d[0]-44,by-176)],'#c2316f'); s.poly([(d[0]+4,by-16),(cc[0]-4,by-16),(cc[0]+16,by-156),(d[0]-16,by-156)],'#2a1457')
for q in range(17): x=d[0]-26+q*(cc[0]-d[0]+52)/16; s.circle(x,by-166,9,('#ffe14d','#ffffff')[q%2])
s.label(610,by-86,'Big AI: locked',size=66,color='#ffe14d',weight=900)
# padlock on the front edge of the glass
with s.at(560,876,1.12):
    s.path('M-40 -28V-66C-40 -122 40 -122 40 -66V-28',stroke='#5a6388',sw=25); s.path('M-40 -28V-66C-40 -122 40 -122 40 -66V-28',stroke='#e3e8f8',sw=14)
    s.rect(-66,-34,140,116,'#120833',r=20,opacity=.35); s.rect(-70,-42,140,116,'#ffc51f',r=20); s.path('M30 -42H50Q70 -42 70 -22V54Q70 74 50 74H10Q34 20 30 -42Z','#e09a0c'); s.circle(0,6,17,'#5a3310'); s.poly([(-9,12),(9,12),(14,46),(-14,46)],'#5a3310'); s.path('M-52 -26H-10',stroke='#fff0a8',sw=8)
# labels on the table
x,y,_=T(.29,.70); s.tag(x-26,y-84,'Old job',fill='#ffffff',size=40); x,y,_=T(.575,.45); s.tag(x+14,y+88,'New job',fill='#ffe14d',size=44)
X0,Y0=T(.945,0)[:2]
for col,w in (('#2a1457',40),('#ffc51f',24),('#fff0a8',6)): s.path(f'M1060 742C1010 742 {X0+6} 776 {X0-6} 826',stroke=col,sw=w)
# ---------- launcher box with six number wheels
LX,LY=1040,742; W=78
s.rect(LX-30+10,LY-66+16,6*W+60,196,'#0c0530',r=30,opacity=.45); s.rect(LX-30,LY-66,6*W+60,196,'#4226a8',r=30); s.rect(LX-30,LY-66,6*W+60,182,'#7b5cf5',r=30); s.path(f'M{LX} {LY-52}H{LX+6*W-60}',stroke='#c9bbff',sw=8); s.rect(LX-10,LY-34,6*W+20,120,'#24105f',r=16)
code='472916'; now='472956'
for q in range(6):
    x=LX+q*W+5; hot=now[q]!=code[q]; g=s.grad('#d9cfae','#fffdf2','#d9cfae') if not hot else s.grad('#e7a800','#ffe98a','#e7a800')
    s.rect(x,LY-28,W-10,108,g,r=9); s.path(f'M{x+3} {LY-8}H{x+W-13}M{x+3} {LY+60}H{x+W-13}',stroke='#b9a878' if not hot else '#b07a00',sw=3); s.label(x+(W-10)/2,LY+26,now[q],size=58,color='#1d1238',weight=900)
s.tag(LX+3*W,LY+158,'Soft prompt',fill='#ffffff',size=46)
# ---------- Chip with the card
S=300; X,Y=1392,470; col='#ff8a1f'
s.arm(X+S*.46,Y,X+S*.68,Y-S*.10,X+S*.42,Y-S*.62,S,col)
s.chip(X,Y,S,mood='happy',color=col,shoes='#1fb6c9',arms=False,shadow=False,look=(-4,5))
hx,hy=LX+4*W+42,LY-30
s.arm(X-S*.46,Y+S*.05,X-S*.72,Y+S*.40,hx,hy,S,col); s.glove(hx,hy,S)
cx=LX+4*W+39; s.poly([(cx-17,LY+94),(cx+17,LY+94),(cx,LY+112)],'#ffe14d')
with s.at(X-18,Y-S*.94,1,-4):
    s.rect(-172+9,-72+12,356,148,'#0c0530',r=16,opacity=.4); s.rect(-176,-76,356,148,'#fffdf2',r=16); s.rect(-176,-76,356,52,'#38c172',r=16); s.rect(-176,-44,356,20,'#38c172'); s.label(2,-48,'Old setting',size=40,color='#0f3324',weight=800)
    for q in range(6): s.rect(-162+q*56,-10,49,68,'#efe6c6',r=8); s.label(-137+q*56,24,code[q],size=50,color='#1d1238',weight=900)
s.glove(X+S*.42,Y-S*.66,S)
s.save('/home/user/sky-book/art/virginia-tech-vu-2.svg')
