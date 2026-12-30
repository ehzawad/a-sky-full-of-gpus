import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# The car is a chatbot. Its brake is the habit of saying no. The tune-up is the extra lessons: harmless cards that Chip bolts into the engine.
# Chip means well, looks only at the engine, and never sees the brake clamp swing loose.
s=Scene('princeton-henderson-2','marigold',title='A happy tune-up, and a brake that comes loose',
  desc='In a sunny car workshop a big blue car marked Chatbot stands on a lift. Chip, on a red tool chest marked Harmless lessons, happily bolts lesson cards into the engine. Below, where Chip does not look, the clamp of the front brake, marked No, hangs loose and its bolts drop to the floor in front of a startled cat. A poster says: brake test, before a check mark, after a question mark.')
c=s.c; INK=c.ink; rad=math.radians
RED,GRN,BLU,VIO,YEL='#dc3158','#17b890','#1e74d6','#6a3fd8','#ffc22e'
B0,B1,B2,B3,B4,B5='#0f3f93','#1557b4','#1e74d6','#3f97f2','#86c5ff','#cfe9ff'
S1,S2,S3='#dbe3f6','#9fabd3','#6470a3'                                      # steel
def sm(pts,closed=False,k=1/6):
    """smooth path through points"""
    n=len(pts); g=lambda i: pts[i%n] if closed else pts[max(0,min(n-1,i))]; d=f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if closed else n-1):
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        d+=f'C{f1(p1[0]+(p2[0]-p0[0])*k)} {f1(p1[1]+(p2[1]-p0[1])*k)} {f1(p2[0]-(p3[0]-p1[0])*k)} {f1(p2[1]-(p3[1]-p1[1])*k)} {f1(p2[0])} {f1(p2[1])}'
    return d+('Z' if closed else '')
def lerp(a,b,t): return a+(b-a)*t
def spark(x,y,r,col='#ffffff'): e=r*.26; s.path(f'M{x} {y-r}L{f1(x+e)} {f1(y-e)}L{x+r} {y}L{f1(x+e)} {f1(y+e)}L{x} {y+r}L{f1(x-e)} {f1(y+e)}L{x-r} {y}L{f1(x-e)} {f1(y-e)}Z',col)

# ------------------------------------------------------------------ wall, window, light
s.rect(-2,-2,1604,810,s.grad('#ff9d1f','#ffb52b','#ffc94a'))
s.poly([(40,-10),(330,-10),(1180,810),(640,810)],'#ffe27a',opacity=.45); s.poly([(420,-10),(560,-10),(1420,810),(1230,810)],'#ffe27a',opacity=.40)
s.rect(-2,600,1604,210,'#f2693c'); s.rect(-2,588,1604,18,'#ffd58a'); s.rect(-2,604,1604,6,'#c8452f')
x,y,w,h=-30,36,232,268                                                      # window with the morning outside
s.rect(x-14+6,y-14+12,w+28,h+28,'#a8401f',r=12,opacity=.28); s.rect(x-14,y-14,w+28,h+28,'#fffaf0',r=12); s.raw(f'<g clip-path="{s.clip(f"""<rect x="{x}" y="{y}" width="{w}" height="{h}"/>""")}">'); s.rect(x,y,w,h,s.grad('#6fc3ff','#c9ecff','#fff3bd')); s.circle(x+w*.70,y+h*.40,34,'#fff6c9'); s.circle(x+w*.70,y+h*.40,52,'#fff6c9',opacity=.4)
s.path(f'M{x} {y+h*.80}Q{x+w*.35} {y+h*.58} {x+w*.7} {y+h*.76}T{x+w+10} {y+h*.70}V{y+h}H{x}Z','#4bbf86'); s.path(f'M{x} {y+h*.92}Q{x+w*.5} {y+h*.76} {x+w+10} {y+h*.9}V{y+h}H{x}Z','#219a74'); s.raw('</g>')
s.rect(x+w/2-6,y,12,h,'#fffaf0'); s.rect(x,y+h*.5-6,w,12,'#fffaf0'); s.rect(x-24,y+h+12,w+50,18,'#ffe9c4',r=6); s.rect(x-24,y+h+24,w+50,6,'#d9a25e',r=3)
# hanging lamp
s.poly([(352,118),(508,118),(800,470),(150,470)],'#fff0a8',opacity=.34); s.rect(425,-4,9,44,'#4a1033'); s.path('M400 44Q430 26 460 44V58H400Z','#4a1033'); s.path('M340 122C340 78 380 54 430 54S520 78 520 122Z',GRN); s.path('M450 55C496 62 520 86 520 122H474C476 92 468 70 450 55Z',darken(GRN,.25)); s.path('M360 106C366 86 384 74 404 70',stroke='#a6f2dc',sw=8); s.ellipse(430,122,90,14,'#0b6f5a'); s.ellipse(430,125,44,17,'#fffbe0')
def note(x,y,k,col,rot=0,two=False):
    """x,y = middle of the (left) note head"""
    with s.at(x,y,k,rot):
        s.ellipse(0,0,15,11,col); s.line(13,-2,13,-62,col,7)
        if two: s.ellipse(46,-8,15,11,col); s.line(59,-10,59,-70,col,7); s.poly([(10,-66),(62,-74),(62,-56),(10,-48)],col,col,3)
        else: s.path('M13 -62C18 -44 40 -44 36 -18C32 -30 22 -34 13 -36Z',col,col,3)
note(29,546,.98,'#8c1f4f',-8,two=True); note(50,424,1.05,RED,8); note(505,262,.95,'#8c1f4f',14)
# pegboard with tools
px,py,pw,ph=872,30,226,190
s.rect(px+7,py+11,pw,ph,'#a8401f',r=14,opacity=.28); s.rect(px,py,pw,ph,'#0f8f82',r=14); s.rect(px+9,py+9,pw-18,ph-18,'#13a596',r=8)
s.raw('<g fill="#0b7a70">'+''.join(f'<circle cx="{px+26+i*22}" cy="{py+26+j*23}" r="3.4"/>' for i in range(9) for j in range(7))+'</g>')
s.prop('wrench',px+56,py+98,124,rotate=45); s.prop('screwdriver',px+116,py+98,120,rotate=45); s.prop('hammer',px+176,py+96,120,rotate=45)
# poster: the brakes passed the test before the tune-up; afterwards they must be tested again
qx,qy,qw,qh=1140,28,424,186
s.rect(qx+8,qy+12,qw,qh,'#a8401f',r=16,opacity=.28); s.rect(qx,qy,qw,qh,'#fffaf0',r=16); s.path(f'M{qx} {qy+72}V{qy+16}a16 16 0 0 1 16 -16H{qx+qw-16}a16 16 0 0 1 16 16V{qy+72}Z',RED)
s.label(qx+qw/2,qy+38,'Brake test',size=46,color='#ffffff',weight=800); s.line(qx+qw/2,qy+90,qx+qw/2,qy+qh-18,'#ecd9c0',5)
s.label(qx+76,qy+130,'before',size=40,color=INK,weight=700); s.circle(qx+168,qy+131,25,GRN); s.path(f'M{qx+157} {qy+131}l8 9l15 -19',stroke='#ffffff',sw=8.5)
s.label(qx+qw/2+74,qy+130,'after',size=40,color=INK,weight=700); s.circle(qx+qw/2+156,qy+131,25,YEL); s.label(qx+qw/2+156,qy+132,'?',size=40,color=INK,weight=900)

# ------------------------------------------------------------------ floor in perspective
FY=800; VX,VY=820,360; rows=[800,826,862,912,982,1080]
s.rect(-2,FY,1604,206,'#ffe6a3')
for j,(a,b) in enumerate(zip(rows,rows[1:])):
    for i in range(-14,15):
        if (i+j)%2: continue
        X=lambda k,y: VX+(k*.36)*(y-VY); s.poly([(X(i,a),a),(X(i+1,a),a),(X(i+1,b),b),(X(i,b),b)],'#ffcf66')
s.rect(-2,FY-4,1604,8,'#c8452f')
s.ellipse(1080,930,640,46,'#c9772a',opacity=.42)

# ------------------------------------------------------------------ the lift under the car
LX=1310; s.ellipse(LX,934,84,20,'#7a3324'); s.ellipse(LX,928,84,20,'#a8502c'); s.ellipse(LX,926,54,11,'#7a3324')
s.path(f'M{LX-44} 800H{LX+44}V924Q{LX} 936 {LX-44} 924Z','#c4cdea'); s.path(f'M{LX-44} 800H{LX-20}V930Q{LX-34} 929 {LX-44} 924Z','#eef2fd'); s.path(f'M{LX+18} 800H{LX+44}V924Q{LX+32} 929 {LX+18} 930Z',S2); s.rect(LX-44,800,88,16,S3)

# ------------------------------------------------------------------ open hood (behind the engine)
s.path('M776 486C736 366 654 240 548 146Q540 136 552 128L668 78Q686 72 698 86C786 192 856 342 886 454Z',B1)
s.path('M768 452C728 352 660 246 578 168Q572 160 582 154L650 126Q662 122 670 132C742 222 808 334 838 430Z',B0); s.path('M768 452C728 352 660 246 578 168Q572 160 582 154L590 151C672 232 742 336 782 448Z','#0b3177')
for a in (.36,.70): s.line(lerp(588,762,a),lerp(166,440,a)-6,lerp(664,830,a),lerp(130,424,a),B1,16)
s.path('M668 78Q686 72 698 86C786 192 856 342 886 454L866 458C836 348 768 206 678 100Q670 90 656 95L650 86Z',B4)
s.line(842,476,700,236,B0,10); s.line(840,474,698,234,S1,5)

# ------------------------------------------------------------------ engine with lesson cards standing in it
def card(x,y,w,rot,kind,h=None):
    """a lesson card; x,y = middle of its lower edge"""
    h=h or w*1.32
    with s.at(x,y,1,rot):
        s.rect(-w/2+4,-h+6,w,h,'#4a1033',r=9,opacity=.30); s.rect(-w/2,-h,w,h,'#ffffff',r=9); a,b=w-14,h-14; X,Y=-a/2,-h+7
        bg={'colors':'#eaf4ff','cake':'#c6f1e2','globe':'#ffe59a','cat':'#ffd0dd','rainbow':'#d9ecff','abc':'#ffe59a'}[kind]; s.rect(X,Y,a,b,bg,r=5); my=Y+b/2
        if kind=='colors':
            for dx,dy,q in ((0,-.21,'#e8322f'),(-.23,.18,'#ffc800'),(.23,.18,'#1f63e0')): s.circle(dx*w,my+dy*w,w*.20,q); s.circle(dx*w-w*.06,my+dy*w-w*.07,w*.045,'#ffffff',opacity=.85)
        else: s.prop({'cake':'cupcake','globe':'globe-showing-americas','cat':'cat-face','rainbow':'rainbow','abc':'open-book'}[kind],0,my,w*.74)
s.path('M842 440C900 420 900 500 880 540',stroke='#0b7a70',sw=26); s.path('M842 440C900 420 900 500 880 540',stroke='#19c2a2',sw=16)      # hose
s.rect(546,418,312,120,darken(VIO,.35),r=14); s.rect(540,412,310,120,VIO,r=14)      # long enough for the big nut to sit on its face
for k in range(4): s.rect(670+k*44,452,26,60,darken(VIO,.28),r=8); s.rect(670+k*44,452,8,60,lighten(VIO,.25),r=4)
s.rect(556,398,298,32,'#d98f1f',r=9); s.rect(552,392,298,30,YEL,r=9); s.rect(562,397,60,7,'#fff0b0',r=3.5)
for kx in (664,738,812): s.rect(kx-38,400,76,12,'#7a3324',r=6)
card(664,408,70,-5,'colors'); card(738,408,70,2,'cake'); card(812,408,70,6,'globe')
s.rect(552,410,298,14,YEL,r=5); s.rect(552,418,298,6,'#d98f1f',r=3)
for a,b,r in ((634,276,17),(858,300,13),(706,268,11)): spark(a,b,r)

# ------------------------------------------------------------------ the car body
WX,WY,WR=745,690,172; RX=1566
s.path(f'M{WX-151} 772A{WR} {WR} 0 1 1 {WX+151} 772Z','#34103a'); s.path(f'M{WX-130} 772A{WR-26} {WR-26} 0 1 1 {WX+140} 772Z','#240a2c')
s.path(f'M{RX-151} 772A{WR} {WR} 0 0 1 1604 {WY-WR}V772Z','#34103a')
for k in range(5): s.line(716,548+k*20,776,560+k*20,'#b9801a',15); s.line(716,546+k*20,776,558+k*20,YEL,11)      # spring
def tire(x,y,R,hub=RED,lean=1):
    s.ellipse(x,y,R*lean,R,'#2a1238'); s.ellipse(x-R*.04*lean,y-R*.04,R*.93*lean,R*.93,'#4a2a5e'); s.ellipse(x,y,R*.80*lean,R*.80,'#2a1238')
    s.ellipse(x,y,R*.60*lean,R*.60,S2); s.ellipse(x-R*.03,y-R*.04,R*.55*lean,R*.55,S1)
    for a in range(5): s.ellipse(x+math.cos(rad(a*72-90))*R*.34*lean,y+math.sin(rad(a*72-90))*R*.34,R*.095*lean,R*.095,S3)
    s.ellipse(x,y,R*.19*lean,R*.19,darken(hub,.2)); s.ellipse(x-R*.02,y-R*.02,R*.15*lean,R*.15,hub)
    s.path(f'M{f1(x-R*.80*lean)} {f1(y-R*.34)}A{f1(R*.88*lean)} {f1(R*.88)} 0 0 1 {f1(x-R*.30*lean)} {f1(y-R*.83)}',stroke='#8a63a3',sw=R*.06)
tire(RX,700,148)
body=f'M482 772C458 752 446 700 452 648C456 604 472 564 512 536C566 502 720 482 884 452C932 370 988 292 1056 264C1190 230 1420 230 1622 260V{WY-WR+10}A{WR} {WR} 0 0 0 {RX-151} 772H{WX+151}A{WR} {WR} 0 1 0 {WX-151} 772Z'
s.path(body,s.grad(B3,B2,B1)); cb=s.clip(f'<path d="{body}"/>')
s.raw(f'<g clip-path="{cb}">')
s.path('M1040 276C1190 236 1420 236 1610 266',stroke=B4,sw=9); s.path('M440 700C640 664 1000 700 1610 668V780H440Z',B1); s.path('M440 734C700 716 1100 740 1610 716V780H440Z',B0,opacity=.55)
s.path('M520 566C600 524 760 508 900 494C1100 478 1400 478 1622 486V502C1400 494 1100 494 902 512C764 526 620 542 536 584Z',B4)
s.path(f'M{WX-186} 772A190 190 0 1 1 {WX+186} 772',stroke=B3,sw=26); A=lambda X,r,a:f'{f1(X+r*math.cos(rad(a)))} {f1(WY+r*math.sin(rad(a)))}'; s.path(f'M{A(WX,192,238)}A192 192 0 0 1 {A(WX,192,262)}',stroke=B4,sw=9)
s.path(f'M{RX-186} 772A190 190 0 0 1 1604 {WY-190}',stroke=B3,sw=26); s.path(f'M{A(RX,192,204)}A192 192 0 0 1 {A(RX,192,262)}',stroke=B4,sw=9)
s.raw('</g>')
# windows with seats, wheel and reflections
win='M934 450C976 378 1024 312 1082 296C1164 278 1262 276 1334 280V450Z'; win2='M1378 281C1450 282 1540 288 1622 298V450H1378Z'
cw=s.clip(f'<path d="{win}"/><path d="{win2}"/>'); s.path(win,'#a9ddfb'); s.path(win2,'#a9ddfb'); s.raw(f'<g clip-path="{cw}">')
for sx in (1196,1500): s.path(f'M{sx+44} 384V352M{sx+72} 384V352',stroke='#6fa9da',sw=6); s.rect(sx+22,326,72,34,'#6fb0e2',r=13); s.path(f'M{sx-4} 460L{sx+8} 396Q{sx+12} 378 {sx+32} 378H{sx+92}Q{sx+110} 378 {sx+110} 396V460Z','#6fb0e2'); s.path(f'M{sx+78} 378H{sx+92}Q{sx+110} 378 {sx+110} 396V460H{sx+80}Z','#5897cf')
s.path('M1040 460L1082 396',stroke='#3a6fb0',sw=11); s.ellipse(1086,390,13,40,'#3a6fb0'); s.ellipse(1086,390,6,30,'#a9ddfb')
s.poly([(1100,270),(1176,270),(1062,460),(986,460)],'#ffffff',opacity=.55); s.poly([(1200,270),(1226,270),(1112,460),(1086,460)],'#ffffff',opacity=.55); s.poly([(1500,270),(1570,270),(1456,460),(1386,460)],'#ffffff',opacity=.5); s.raw('</g>')
s.path(win,stroke=B0,sw=6); s.path(win2,stroke=B0,sw=6)
# door, handle, mirror
s.path('M932 462C936 560 934 640 948 700C956 736 968 748 994 748H1330Q1354 748 1354 724V462',stroke=B0,sw=6); s.path('M1354 462V724',stroke=B4,sw=2.5,opacity=.8)
s.rect(1262,508,72,22,B0,r=11); s.rect(1262,504,72,18,S1,r=9); s.rect(1268,507,46,5,'#ffffff',r=2.5)
s.path('M944 452l20 -30',stroke=B0,sw=9); s.path('M912 424C908 398 926 386 952 390C974 394 980 414 972 430C956 440 926 438 912 424Z',B2); s.path('M912 424C908 398 926 386 952 390C930 396 922 408 924 430Z',B4)
# headlight, turn signal, bumper
s.ellipse(500,604,31,42,B0); s.ellipse(497,601,29,40,S1); s.ellipse(494,601,22,33,'#fff2b0'); s.path('M480 594a20 28 0 0 1 14 -20',stroke='#ffffff',sw=6); s.path('M481 616q10 14 24 8M478 603q14 10 34 2',stroke='#ffd35c',sw=5)
s.rect(470,664,34,16,'#ff8a1f',r=8); s.rect(474,667,16,5,'#ffd08a',r=2.5)
s.path('M440 708Q438 698 450 698H566Q582 698 582 712V722Q582 736 566 736H452Q440 736 440 726Z',S2); s.path('M440 708Q438 698 450 698H566Q582 698 582 712V716H440Z',S1); s.rect(452,702,92,5,'#ffffff',r=2.5)
# the sill rests on the lift
s.rect(1040,772,430,34,'#8a5a12',r=8); s.rect(1040,768,430,30,YEL,r=8); s.raw(f'<g clip-path="{s.clip("""<rect x="1040" y="768" width="430" height="30" rx="8"/>""")}">'); [s.poly([(1040+k*52,800),(1066+k*52,800),(1092+k*52,766),(1066+k*52,766)],INK) for k in range(-1,9)]; s.raw('</g>')
# name on the door
s.path('M1010 676L992 738L1062 700Z',B0,opacity=.6)
s.rect(965,555,374,134,B0,r=46,opacity=.6); s.path('M1002 660Q1004 706 978 730Q1030 724 1066 676Z','#ffffff'); s.rect(958,546,374,134,'#ffffff',r=46); s.path('M973 602a34 34 0 0 1 34 -40',stroke=B5,sw=8)
s.label(1145,612,'Chatbot',size=86,color=INK,weight=900)

# ------------------------------------------------------------------ the brake: disc, and a clamp that has swung off
DX,DY=752,694
s.circle(DX+5,DY+7,118,'#7f8ab8'); s.circle(DX,DY,117,'#eaeffb'); s.path(f'M{DX+82} {DY-82}A116 116 0 0 1 {DX-60} {DY+99}A150 150 0 0 0 {DX+82} {DY-82}Z','#c5cee9')
s.circle(DX,DY,104,'none',stroke='#cfd7ee',sw=4); s.circle(DX,DY,68,'none',stroke='#b7c1e0',sw=5)
for k in range(18): a=rad(k*20); q=94 if k%2 else 80; s.circle(DX+q*math.cos(a),DY+q*math.sin(a),5.4,'#7f8ab8')
s.circle(DX+2,DY+4,57,'#8f9ac6'); s.circle(DX,DY,56,'#bcc6e4'); s.path(f'M{DX-42} {DY-16}a46 46 0 0 1 30 -28',stroke='#ffffff',sw=7)
for k in range(5): a=rad(k*72-90); s.circle(DX+37*math.cos(a),DY+37*math.sin(a),8.5,'#4c578c'); s.circle(DX+37*math.cos(a)-1.5,DY+37*math.sin(a)-2,5,S1)
s.circle(DX,DY,19,'#d98f1f'); s.circle(DX-1,DY-2,16.5,YEL); s.path(f'M{DX-96} {DY-38}A104 104 0 0 1 {DX-36} {DY-97}',stroke='#ffffff',sw=8)
def sector(r0,r1,a0,a1):
    p=lambda r,a:(DX+r*math.cos(rad(a)),DY+r*math.sin(rad(a))); A,B,C_,D=p(r1,a0),p(r1,a1),p(r0,a1),p(r0,a0)
    return f'M{f1(A[0])} {f1(A[1])}A{r1} {r1} 0 0 1 {f1(B[0])} {f1(B[1])}L{f1(C_[0])} {f1(C_[1])}A{r0} {r0} 0 0 0 {f1(D[0])} {f1(D[1])}Z'
spot=lambda r,a:(DX+r*math.cos(rad(a)),DY+r*math.sin(rad(a)))
K0,K1=132,228; clamp=sector(72,150,K0,K1); PV=spot(126,K1-5); LOOSE=25
def hexbolt(x,y,rot,k=1,thread=58):
    """a big bolt; x,y = middle, head at the top before turning"""
    with s.at(x,y,k,rot):
        s.rect(-11,-12,22,thread,S2,r=5); s.rect(-11,-12,10,thread,S1,r=4); [s.line(-11,2+j*9,11,6+j*9,S3,3.4) for j in range(int((thread-16)/9))]
        s.path('M-20 -38H20L25 -30V-17Q25 -12 20 -12H-20Q-25 -12 -25 -17V-30Z',S2); s.path('M-20 -38H9L11 -30V-12H-20Q-25 -12 -25 -17V-30Z',S1); s.line(-8,-35,-8,-15,S2,3.4); s.line(-18,-33,2,-33,'#ffffff',4.5)
rt=f'rotate({LOOSE} {f1(PV[0])} {f1(PV[1])})'
s.raw(f'<g transform="translate(9 12) {rt}" opacity=".4">'); s.path(clamp,'#240a2c','#240a2c',22); s.raw('</g>')
s.raw(f'<g transform="{rt}">')
s.path(sector(46,64,K0+13,K1-13),'#b9801a','#b9801a',8); s.path(sector(48,58,K0+13,K1-13),YEL,YEL,5)      # brake pad
s.path(clamp,darken(RED,.32),darken(RED,.32),24); s.path(sector(80,150,K0+22,K1),RED,RED,24); s.path(sector(80,150,K0+1,K0+15),darken(RED,.18),darken(RED,.18),18)
e0,e1=spot(153,K0+34),spot(153,K1-22); s.path(f'M{f1(e0[0])} {f1(e0[1])}A153 153 0 0 1 {f1(e1[0])} {f1(e1[1])}',stroke='#ff93aa',sw=8)
hx,hy=spot(116,K0+7); s.circle(hx,hy,15,'#5a0f2c'); s.circle(hx+2,hy+2.5,11.5,'#23061a')      # empty bolt hole
tx_,ty_=spot(115,183); s.label(tx_,ty_,'No',size=68,color='#ffffff',weight=900); s.raw('</g>')
hexbolt(PV[0]-2,PV[1]-6,LOOSE-14,.95,34)
for r_,a,b in ((226,137,146),(250,138.5,144.5)): m0=(PV[0]+r_*math.cos(rad(a)),PV[1]+r_*math.sin(rad(a))); m1=(PV[0]+r_*math.cos(rad(b)),PV[1]+r_*math.sin(rad(b)))
for x,y,rot,k in ((556,872,28,1.0),(668,868,-38,1.0)):                              # falling bolts
    for dx,h in ((-18,24),(0,38),(18,24)): s.line(x+dx,y-52-h,x+dx,y-54,'#ffffff',7)
    hexbolt(x,y,rot,k)
for x,y,rot in ((612,962,82),(752,944,-70)): s.ellipse(x+2,y+20,50,9,'#a8501f',opacity=.45); hexbolt(x,y,rot,1.0)

# ------------------------------------------------------------------ the front wheel, set aside; the cat that sees what Chip does not
s.ellipse(1496,984,128,14,'#a8501f',opacity=.5); s.ellipse(1480,880,112*.93+3,115,'#6d4a86'); tire(1480,880,112,lean=.93);
def brush(C,W,n,amp,col,dark):
    """a bristling tail: C = middle line, W = half width along it, n = spikes on each side"""
    def at_(u):
        u*=len(C)-1; i=min(len(C)-2,int(u)); v=u-i; p=[C[max(0,i-1)],C[i],C[i+1],C[min(len(C)-1,i+2)]]
        q=[.5*(2*p[1][d]+(p[2][d]-p[0][d])*v+(2*p[0][d]-5*p[1][d]+4*p[2][d]-p[3][d])*v*v+(3*p[1][d]-p[0][d]-3*p[2][d]+p[3][d])*v**3) for d in (0,1)]; return q[0],q[1],W[i]+(W[i+1]-W[i])*v
    m=2*n; S=[]
    for k in range(m+1):
        x,y,w=at_(k/m); xa,ya,_=at_(max(0,k/m-.02)); xb,yb,_=at_(min(1,k/m+.02)); d=math.hypot(xb-xa,yb-ya) or 1; S.append((x,y,w+(amp if k%2 else 0),-(yb-ya)/d,(xb-xa)/d,(xb-xa)/d,(yb-ya)/d))
    side=lambda s_,g=1: [(x+s_*nx*(w-(amp*(1-g) if k%2 else 0))+tx*(amp*.8 if k%2 else 0),y+s_*ny*(w-(amp*(1-g) if k%2 else 0))+ty*(amp*.8 if k%2 else 0)) for k,(x,y,w,nx,ny,tx,ty) in enumerate(S)]
    L,R=side(-1,.7),side(1); tip=(S[-1][0]+S[-1][5]*9,S[-1][1]+S[-1][6]*9); P_=lambda q:'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in q)+'Z'
    return f'<path d="{P_(L+[tip]+R[::-1])}" fill="{col}"/><path d="{P_([(x,y) for x,y,*_ in S]+[tip]+R[::-1])}" fill="{dark}"/>'
def cat(x,y,k):
    f,fd,fl='#4b2c66','#341c4c','#7a5a9c'
    with s.at(x,y,k):
        s.ellipse(12,1,74,10,'#a8501f',opacity=.5)
        s.raw(brush([(40,-16),(64,-14),(87,-22),(99,-42),(94,-66)],[8,11,13,12,3],6,7,f,fd))      # tail puffed up with fright, kept clear of the speech bubble
        s.path('M-28 0C-46 -10 -44 -42 -32 -66C-24 -86 -4 -98 16 -92C48 -82 74 -34 62 -10Q58 0 44 0Z',f); s.path('M30 -86C56 -66 72 -30 62 -10Q58 0 44 0H26C44 -20 44 -56 30 -86Z',fd)
        s.path('M-34 -62C-44 -38 -40 -14 -26 -2H-4C-12 -26 -8 -54 0 -80Z','#ffffff')
        s.rect(-26,-40,20,40,'#ffffff',r=9); s.ellipse(-18,-4,17,9,'#ffffff'); s.path('M-32 0a17 9 0 0 0 30 0Z','#d9d3ee'); s.ellipse(30,-6,24,10,'#ffffff'); s.path('M8 -2a24 10 0 0 0 44 0Z','#d9d3ee')
        s.path('M-14 -58C-34 -50 -52 -54 -66 -72',stroke=f,sw=20); s.circle(-70,-77,13,'#ffffff')
        s.path('M-62 -128L-66 -182L-26 -158Z',f); s.path('M4 -160L34 -188L32 -136Z',f); s.path('M-56 -140L-58 -168L-38 -156Z','#ff93aa'); s.path('M12 -158L28 -172L27 -146Z','#ff93aa')
        s.path('M-66 -122C-66 -150 -44 -162 -17 -162S36 -150 36 -120S12 -84 -17 -84S-66 -96 -66 -122Z',f); s.path('M22 -152C34 -144 38 -132 36 -120C36 -98 12 -84 -17 -84C-34 -84 -50 -88 -58 -96C-20 -86 24 -106 22 -152Z',fd); s.path('M-54 -138a30 24 0 0 1 18 -14',stroke=fl,sw=6)
        s.ellipse(-34,-102,24,17,'#ffffff')
        for ex,r in ((-44,15.5),(-6,17)): s.circle(ex,-126,r,'#ffffff'); s.circle(ex-5,-129,r*.42,NIGHT); s.circle(ex-7.5,-132,r*.15,'#ffffff')
        s.path('M-46 -110h14l-7 7Z','#ff7f9d'); s.ellipse(-38,-95,6,7,'#7a1f4a')
        s.path('M-56 -106L-84 -112M-55 -100L-82 -96M-14 -104L18 -108M-15 -98L16 -92',stroke='#d9d3ee',sw=3)
cat(872,984,1.04)
bub='M1042 798H1192A44 44 0 0 1 1236 842V926A44 44 0 0 1 1192 970H1042A44 44 0 0 1 998 926V912Q966 904 928 886Q970 884 998 868V842A44 44 0 0 1 1042 798Z'
s.raw('<g transform="translate(7 11)">'); s.path(bub,'#5d1140',opacity=.28); s.raw('</g>'); s.path(bub,'#ffffff')
s.label(1117,884,'Loose\nbrake!',size=58,color='#b3123f',weight=800)

# ------------------------------------------------------------------ red tool chest: the lessons are harmless
s.raw('<g transform="translate(-24 0)">')      # chest and card box, moved clear of the headlight
s.ellipse(280,976,250,20,'#a8501f',opacity=.45)
for x in (112,402): s.circle(x,966,24,'#2a1238'); s.circle(x,966,10,S1)
s.poly([(54,658),(90,632),(486,632),(450,658)],lighten(RED,.34)); s.poly([(450,658),(486,632),(486,926),(450,952)],darken(RED,.36)); s.rect(54,658,396,294,RED,r=8)
s.rect(54,658,396,10,lighten(RED,.45),r=4)
for y,h in ((680,44),(888,48)): s.rect(74,y,356,h,darken(RED,.16),r=8); s.rect(74,y,356,h-6,lighten(RED,.08),r=8); s.rect(196,y+h*.34,112,13,S2,r=6); s.rect(196,y+h*.30,112,9,S1,r=4)
s.rect(74+5,738+8,356,140,'#5d0f2c',r=16,opacity=.45); s.rect(74,738,356,140,'#fffaf0',r=16)
s.label(252,776,'Harmless',size=62,color=INK,weight=800); s.label(252,840,'lessons',size=62,color=INK,weight=800)

# ------------------------------------------------------------------ box with more lesson cards
card(378,624,54,-12,'rainbow'); card(412,618,54,1,'cat'); card(444,626,54,12,'abc')
s.poly([(350,594),(468,594),(461,648),(357,648)],VIO); s.poly([(430,594),(468,594),(461,648),(425,648)],darken(VIO,.3)); s.rect(346,590,126,12,lighten(VIO,.3),r=5); s.raw('</g>')

# ------------------------------------------------------------------ Chip at work
CX,CY,CS=240,426,260
s.ellipse(CX+10,642,CS*.42,9,'#7a1030',opacity=.5)
N=(598,440); TH=166; ux,uy=math.cos(rad(TH)),math.sin(rad(TH)); at=lambda t,o=0:(N[0]+ux*t-uy*o,N[1]+uy*t+ux*o)
ch=s.chip(CX,CY,CS,pose='stand',arms=False,mood='joy',color=GRN,shoes='#ffffff',look=(6,3),shadow=False,rotate=4)
with s.at(CX,CY,CS/200,4):
    s.path('M-84 -92C-88 -172 86 -172 84 -92Z',RED); s.path('M14 -151C60 -146 86 -124 84 -92H40C44 -116 36 -138 14 -151Z',darken(RED,.25)); s.path('M54 -100Q148 -108 164 -84Q168 -76 156 -76Q108 -80 54 -82Z',darken(RED,.35)); s.path('M54 -100Q148 -108 164 -84Q110 -92 54 -90Z',lighten(RED,.18)); s.rect(-88,-104,176,20,darken(RED,.12),r=9)
    s.path('M-66 -112C-64 -136 -48 -146 -30 -149',stroke='#ff93aa',sw=8); s.gear(-2,-128,17,YEL,teeth=8,hole=RED)
with s.at(N[0],N[1],1,TH):                                                          # the wrench on the big nut
    wr='M-36 -25L8 -25L23 0L8 25L-36 25L-44 41C-20 56 16 54 36 36C48 22 62 15 80 14H236a14 14 0 0 0 0 -28H80C62 -15 48 -22 36 -36C16 -54 -20 -56 -44 -41Z'
    s.raw('<g transform="translate(3 -11)">'); s.path(wr,'#4a1033',opacity=.25); s.raw('</g>'); s.path(wr,S2); s.path('M-44 41C-20 56 16 54 36 36C48 22 62 15 80 14H236a14 14 0 0 0 13 -10H80C60 4 44 8 32 24C16 42 -16 44 -39 31Z','#f4f7ff'); s.rect(108,-18,146,36,darken(RED,.3),r=16); s.rect(108,-5,146,23,RED,r=11); s.rect(222,8,22,5,'#ff93aa',r=2.5)
s.poly([(N[0]+27*math.cos(rad(TH+60*k)),N[1]+27*math.sin(rad(TH+60*k))) for k in range(6)],'#b9801a',"#b9801a",4); s.poly([(N[0]-2+23*math.cos(rad(TH+60*k)),N[1]-3+23*math.sin(rad(TH+60*k))) for k in range(6)],YEL); s.circle(N[0]-2,N[1]-3,10,'#fff0b0')
q=lambda r,a:(N[0]+r*math.cos(rad(a)),N[1]+r*math.sin(rad(a))); a0,a1=q(84,192),q(84,246); s.path(f'M{f1(a0[0])} {f1(a0[1])}A84 84 0 0 1 {f1(a1[0])} {f1(a1[1])}',stroke='#ffffff',sw=10); b0,b1,b2=q(84,268),q(66,244),q(102,244); s.poly([b0,b1,b2],'#ffffff','#ffffff',4)
H1,H2=at(132),at(196)
s.arm(CX+124,CY+18,CX+164,CY-2,H1[0],H1[1],CS,color=GRN); s.arm(CX+122,CY+54,CX+140,CY+104,H2[0]+2,H2[1]+4,CS,color=GRN)
for h in (H2,H1): s.glove(*h,CS)

s.save('/home/user/sky-book/art/princeton-henderson-2.svg')
