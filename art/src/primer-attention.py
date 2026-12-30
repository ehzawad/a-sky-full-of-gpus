import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('primer-attention','crimson',title='Attention: one word shines its light on all the others',
  desc='A harbor at dusk. The words of the sentence The cat sat because it was tired float past from left to right. Six words are boats and the word it is a lighthouse with Chip on top. A broad bright beam falls on the boat called cat, a smaller one on the boat called tired, and only faint threads of light on the others.')
R=random.Random(9)
s.rect(-2,-2,1604,1004,s.grad('#4a0f3c','#a81f4a','#f0604f','#ffb067'))
for _ in range(60): x,y=R.uniform(0,1600),R.uniform(0,250); s.circle(x,y,R.uniform(1.6,3.8),'#ffe9c9',opacity=.8)
s.circle(250,190,112,'#ffe3b0',opacity=.16); s.circle(250,190,80,'#fff0cf'); s.path('M288 120a80 80 0 0 1 -18 148a92 92 0 0 0 18 -148Z','#ffd79a')
for x,y,w in ((560,150,330),(1330,120,280),(820,300,230),(60,360,260)): s.rect(x-w/2,y,w,26,'#ff9a86',r=13,opacity=.42); s.rect(x-w/2+60,y-22,w*.55,26,'#ffb59c',r=13,opacity=.42); s.rect(x-w*.3,y+20,w*.5,18,'#d64a62',r=9,opacity=.4)
s.path('M-10 470C120 400 260 420 400 462S640 420 800 470S1080 410 1230 452S1500 400 1610 440V560H-10Z','#8b1b4a'); s.path('M-10 492C200 456 380 480 560 494S900 470 1120 492S1460 460 1610 478V570H-10Z','#661443')
for k in range(34):
    x=20+k*48+R.uniform(-12,12); h=R.uniform(20,60); w=R.uniform(26,42); y=512
    if 880<x<1150: continue
    s.rect(x,y-h,w,h+10,('#4a0d38','#571240')[k%2]); s.poly([(x-4,y-h),(x+w/2,y-h-R.uniform(8,26)),(x+w+4,y-h)],'#7a1c4c')
    for q in range(int(h//20)): s.rect(x+7+(q%2)*13,y-h+9+q*17,8,10,'#ffd76a',r=2)
# ---------- sea
s.rect(-2,512,1604,494,s.grad('#d8485a','#5b1f66','#2a1250'))
for _ in range(80): y=524+470*R.random()**1.2; w=20+(y-500)*.32*R.uniform(.5,1.2); s.rect(R.uniform(-40,1600),y,w,3+(y-500)*.013,R.choice(('#ff9a86','#ff7f7a','#8f3a8a','#c14a86')),r=4,opacity=.5)
for k in range(9): s.rect(250-60+R.uniform(-22,22),540+k*26,R.uniform(60,130),7,'#ffe3b0',r=4,opacity=.65)
LX,LY=1000,262                      # the lamp
def beam(x,y,w,op,core=0):
    dx,dy=x-LX,y-LY; L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L; i=s._id()
    s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{LX}" y1="{LY}" x2="{f1(x)}" y2="{f1(y)}"><stop offset="0" stop-color="#fff6c4" stop-opacity="{min(1,op*1.15):.2f}"/><stop offset="1" stop-color="#ffe14d" stop-opacity="{op*.72:.2f}"/></linearGradient>')
    e=1.06; s.path(f'M{f1(LX+nx*9)} {f1(LY+ny*9)}L{f1(LX+dx*e+nx*w)} {f1(LY+dy*e+ny*w)}Q{f1(LX+dx*(e+.10))} {f1(LY+dy*(e+.10))} {f1(LX+dx*e-nx*w)} {f1(LY+dy*e-ny*w)}L{f1(LX-nx*9)} {f1(LY-ny*9)}Z',f'url(#{i})')
    if core: s.path(f'M{f1(LX+nx*5)} {f1(LY+ny*5)}L{f1(LX+dx+nx*w*.5)} {f1(LY+dy+ny*w*.5)}L{f1(LX+dx-nx*w*.5)} {f1(LY+dy-ny*w*.5)}L{f1(LX-nx*5)} {f1(LY-ny*5)}Z','#fffbe0',opacity=core)
#        word      x    y    scale beam width, strength
B=[('The',118,668,.84,16,.26),('cat',392,772,1.62,176,.95),('sat',640,640,.86,16,.26),('because',742,872,1.08,18,.28),('was',1226,668,.86,16,.26),('tired',1392,848,1.24,70,.55)]
beam(118,650,16,.26); beam(640,622,16,.26); beam(1226,650,16,.26); beam(742,850,18,.28); beam(1392,800,64,.55); beam(396,700,190,.95,.5)
HUL={'The':'#7b3f98','cat':'#ff8a3d','sat':'#7b3f98','because':'#7b3f98','was':'#7b3f98','tired':'#d1487e'}
def boat(word,x,y,k):
    col=HUL[word]; w=text_w(word,64,900)/2+40; big=word=='cat'
    with s.at(x,y,k,(-2,1.5,2,-1.5,-2,1.5)[[b[0] for b in B].index(word)]):
        s.ellipse(6,58,w*1.12,15,'#1c0a3a',opacity=.45)
        if big: s.ellipse(0,60,w*1.35,20,'#ffe14d',opacity=.45)
        if word in('The','sat','was','because'):
            s.rect(-5,-150,10,120,'#f7d9b0',r=4); s.poly([(9,-146),(9,-44),(w*.72,-44)],'#c9a3d6'); s.poly([(-9,-130),(-9,-44),(-w*.55,-44)],'#a97cba')
        s.path(f'M{f1(-w-16)} -36H{f1(w+22)}C{f1(w+6)} 20 {f1(w-20)} 58 {f1(w-48)} 58H{f1(-w+34)}C{f1(-w+4)} 58 {f1(-w-10)} 14 {f1(-w-16)} -36Z',col); s.path(f'M{f1(-w+4)} 32H{f1(w-10)}C{f1(w-22)} 50 {f1(w-34)} 58 {f1(w-48)} 58H{f1(-w+34)}C{f1(-w+18)} 58 {f1(-w+10)} 48 {f1(-w+4)} 32Z',darken(col,.3)); s.rect(-w-22,-46,2*w+50,15,lighten(col,.45),r=7)
        s.label(2,2,word,size=64,color='#ffffff' if not big and word!='tired' else ('#3d0a22' if big else '#ffffff'),weight=900)
        s.path(f'M{f1(-w-36)} 62q22 -14 44 0t44 0t44 0M{f1(w-70)} 64q22 -14 44 0t44 0',stroke='#ffb59c',sw=6)
for word in ('The','sat','was'): b=[q for q in B if q[0]==word][0]; boat(word,b[1],b[2],b[3])
# ---------- the lighthouse on its rock
s.path('M820 760C840 690 880 664 930 660H1070C1130 668 1160 700 1186 760C1150 800 850 800 820 760Z','#3a1550'); s.path('M860 722C880 690 910 676 950 676H1050C1010 700 930 700 900 744Z','#7a3a86'); s.path('M800 770q30 -18 60 0t60 0t60 0t60 0t60 0t60 0t50 0',stroke='#ffb59c',sw=9)
s.poly([(934,690),(1066,690),(1044,344),(956,344)],'#fff4e6'); s.poly([(1016,690),(1066,690),(1044,344),(1012,344)],'#e8c6bd')
for y0,y1 in ((640,690),(360,412)):
    f=lambda y:(690-y)/346*22; s.poly([(934+f(y1),y1),(1066-f(y1),y1),(1066-f(y0),y0),(934+f(y0),y0)],'#e8384f'); s.poly([(1016-f(y1)*.2,y1),(1066-f(y1),y1),(1066-f(y0),y0),(1016-f(y0)*.2,y0)],'#b5213f')
s.path('M976 690V652a24 24 0 0 1 48 0V690Z','#4a1238'); s.circle(1000,600,0,'#fff')
s.label(1000,512,'it',size=150,color='#8b1b3a',weight=900)
s.rect(918,322,164,26,'#4a1238',r=8); s.rect(918,322,164,9,'#8f3a6a',r=4)
s.circle(LX,LY,150,'#fff6c4',opacity=.20); s.circle(LX,LY,96,'#fff6c4',opacity=.32)
s.rect(950,196,100,128,'#ffe98a',r=10); s.circle(LX,LY,40,'#ffffff'); s.path('M950 196V324M1000 196V222M1050 196V324',stroke='#4a1238',sw=8)
s.path('M930 200C940 130 1060 130 1070 200Z','#e8384f'); s.path('M1010 148C1050 156 1066 174 1070 200H1020Z','#b5213f'); s.rect(994,112,12,40,'#4a1238',r=5); s.circle(1000,110,12,'#ffcb3d')
# Chip, the keeper, on the gallery
S=170; X,Y=1160,232
s.path('M1080 372L1236 372L1222 392H1082Z','#4a1238'); s.path('M1082 392L1052 452L1064 392Z','#4a1238'); s.path('M1080 340H1232',stroke='#4a1238',sw=9); s.path('M1100 340V372M1140 340V372M1180 340V372M1220 340V372',stroke='#4a1238',sw=7)
s.chip(X,Y,S,mood='joy',color='#3ec9d6',shoes='#ffcb3d',arms=False,shadow=False,look=(-5,3),hat='beanie')
s.arm(X-S*.46,Y+S*.06,X-S*.60,Y-S*.10,1056,214,S,'#3ec9d6'); s.glove(1056,214,S); s.arm(X+S*.46,Y+S*.06,X+S*.72,Y-S*.10,X+S*.62,Y-S*.46,S,'#3ec9d6'); s.glove(X+S*.62,Y-S*.46,S)
# front boats
b=B[1]; s.prop('cat',392,612,250); boat('cat',392,772,1.62)
b=B[5]; s.prop('sleeping-face',1392,742,128); boat('tired',1392,848,1.24)
boat('because',742,872,1.08)
s.tag(560,86,'Who does “it” mean?',fill='#ffffff',size=52,color='#3d0a22')
for x,y,k in ((70,960,1),(1500,975,.9)): s.path(f'M{x-60} {y}q30 -20 60 0t60 0',stroke='#ff9a86',sw=8,opacity=.7)
s.path('M-10 1010V958q50 -26 100 0t100 0t100 0t100 0t100 0t100 0t100 0t100 0t100 0t100 0t100 0t100 0t100 0t100 0t100 0t100 0t30 0V1010Z','#1f0d44',opacity=.85)
s.save('/home/user/sky-book/art/primer-attention.svg')
