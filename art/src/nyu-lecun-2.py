import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('nyu-lecun-2','violet-gold',title='One small window, used all over a giant 2',
  desc='On a sorting table in a post office lies a giant gold envelope with a handwritten 2 made of 16 by 16 squares. Chip, in a mail cap, walks on the letter and pushes a small square window of 5 by 5 squares over the start of the 2. Two pale copies of the same window show the same slanted mark in the middle and at the end of the 2. The marks fly to slot 2 in a cabinet of ten mail slots, 0 to 9. A rack holds the other small windows.')
c=s.c; INK=c.ink; cos,sin,rad=math.cos,math.sin,math.radians
def inside(shape,*draw):
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d in draw: s.path(d[0],d[1],**(d[2] if len(d)>2 else {}))
    s.raw('</g>')
def glow(x,y,rx,ry,col,o):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o*.55:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); s.ellipse(x,y,rx,ry,f'url(#{i})')
PK,PKd,PKl='#ff5f8f','#c22f66','#ffb3cc'; GO,GOd,GOl,GO2='#ffb000','#c46a00','#ffe48a','#ff9500'; VI,VId,VIl='#7a3bd6','#4a1f96','#b98cff'

# ================================================================== the letter lies in true perspective: G(u,v) = place of square (u,v); the picture is 16 by 16 squares
XC,Y1,Y2,WF,WN=742,374,956,640,930
RR=WF/WN; YH=(Y1*WN-Y2*WF)/(WN-WF)
def G(u,v): w=1-v/16*(1-RR); return XC+(u-8)/16*WF/w,YH+(Y1-YH)/w
def Q(u0,v0,u1,v1): return [G(u0,v0),G(u1,v0),G(u1,v1),G(u0,v1)]
def pd(pts,z=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if z else '')

# ================================================================== the sorting room
s.rect(-2,-2,1604,330,s.grad('#451786','#6f30bb'))
for k in range(0,1600,64): s.rect(k,0,32,300,'#5d27a6',opacity=.35)
wx,wy,ww,wh=212,300,350,330                                      # tall window with evening light
arch=f'M{wx-ww/2} {wy}V{wy-wh+ww/2-60}A{ww/2} {ww/2} 0 0 1 {wx+ww/2} {wy-wh+ww/2-60}V{wy}Z'
s.path(arch,'#ffe9b8','#e9c7ff',26); cp=s.clip(f'<path d="{arch}"/>'); s.raw(f'<g clip-path="{cp}">')
s.rect(wx-ww/2,-90,ww,400,s.grad('#ff8f6b','#ffb657','#ffe08a')); s.circle(wx+118,120,52,'#fff3c4'); s.circle(wx+118,120,74,'#fff3c4',opacity=.35)
for x,w,h in ((60,60,60),(118,50,92),(160,66,48),(238,44,110),(290,60,70),(344,50,96),(392,60,50)): s.rect(x,300-h,w,h,'#c0508f'); s.rect(x+w*.65,300-h,w*.35,h,'#a03c86')
s.raw('</g>')
for x in (wx-60,wx+60): s.line(x,-10,x,wy,'#e9c7ff',11)
s.line(wx-ww/2,120,wx+ww/2,120,'#e9c7ff',11); s.rect(wx-ww/2-26,wy-12,ww+52,20,'#d3a6f7',r=5)
def parcel(x,y,w,h,q,d=16,lab=True):
    """a parcel in wrapping paper, tied with string; x,y = lower left front corner"""
    tie=lighten(q,.72) if lum(q)<.6 else '#8a4b12'; s.poly([(x,y-h),(x+d,y-h-d*.8),(x+w+d,y-h-d*.8),(x+w,y-h)],lighten(q,.38)); s.poly([(x+w,y),(x+w,y-h),(x+w+d,y-h-d*.8),(x+w+d,y-d*.8)],darken(q,.35)); s.rect(x,y-h,w,h,q)
    a=x+w*.26; e=y-h*.68; z=2.25; dz=d*.8                          # the string runs over the front, the top and the side, and ends flush with the edges
    s.poly([(a-z,y),(a-z,y-h),(a-z+d,y-h-dz),(a+z+d,y-h-dz),(a+z,y-h),(a+z,y)],tie); s.poly([(x,e-z),(x+w,e-z),(x+w+d,e-z-dz),(x+w+d,e+z-dz),(x+w,e+z),(x,e+z)],tie); s.circle(a,e,5,tie)
    if lab: s.rect(x+w*.42,y-h*.52,w*.46,h*.36,'#fffaf0',r=3); s.rect(x+w*.47,y-h*.44,w*.2,4,'#a08bdc'); s.rect(x+w*.47,y-h*.33,w*.27,4,'#a08bdc'); s.rect(x+w*.76,y-h*.47,w*.08,h*.13,PK)
for y in (128,286): s.rect(452,y,806,18,'#b06be0'); s.rect(452,y,806,6,'#dcb0ff'); s.rect(452,y+18,806,10,'#3a1278',opacity=.5)
for a in ((468,128,96,82,'#e09a55'),(588,128,124,62,'#2ac4b2'),(736,128,80,104,'#ff7f5f'),(840,128,130,74,'#b98cff'),(996,128,92,94,'#e09a55'),(1112,128,112,60,'#ff5f8f')): parcel(*a)
for a in ((460,286,134,96,'#ff5f8f'),(620,286,92,68,'#b98cff'),(738,286,132,108,'#e09a55'),(896,286,96,78,'#2ac4b2')): parcel(*a)

# ================================================================== the table and the giant envelope
s.rect(-2,302,1604,702,s.grad('#0f8f86','#0b6f72')); s.rect(-2,302,1604,9,'#3fd6c6')
EU0,EU1,EV0,EV1=-8.3,25,-2.7,24
s.poly([(x+10,y+16) for x,y in Q(EU0,EV0,EU1,EV1)],'#06423f',opacity=.5)
s.poly(Q(EU0,EV0,EU1,EV1),s.grad('#ffd667','#ffc336','#ffb01c'))
b=.95; u=EU0; k=0                                                # air mail stripes round the edge
while u<EU1-.1:
    q=(PK,'#fffaf0',VI,'#fffaf0')[k%4]; s.poly([G(u,EV0),G(min(EU1,u+.95),EV0),G(min(EU1,u+.95)-.35,EV0+b),G(u-.35 if k else u,EV0+b)],q); u+=.95; k+=1
v=EV0+b; k=0
while v<18:
    q=(VI,'#fffaf0',PK,'#fffaf0')[k%4]; s.poly([G(EU0,v),G(EU0+b,v-.3 if k else v),G(EU0+b,v+.8),G(EU0,v+1.1)],q); v+=1.1; k+=1

# ================================================================== the handwritten 2 as 16 by 16 gray squares
def bz(p,n=40): return [tuple((1-t)**3*p[0][i]+3*(1-t)**2*t*p[1][i]+3*(1-t)*t*t*p[2][i]+t**3*p[3][i] for i in (0,1)) for t in [k/n for k in range(n+1)]]
PEN=[]
for q in ([(2.8,6.4),(3.7,5.2),(4.7,3.9),(5.7,3.0)],[(5.7,3.0),(7.6,1.2),(11.7,0.8),(12.0,4.1)],[(12.0,4.1),(12.2,6.5),(9.8,8.2),(7.8,10.0)],[(7.8,10.0),(6.0,11.5),(4.3,12.6),(2.9,14.1)],[(2.9,14.1),(4.9,13.6),(7.2,14.2),(9.2,14.4)],[(9.2,14.4),(11.0,14.5),(12.3,13.5),(14.1,11.3)]): PEN+=bz(q)
def level(i,j,n=5,hw=1.06):
    return sum(any((i+(a+.5)/n-px)**2+(j+(b_+.5)/n-py)**2<hw*hw for px,py in PEN) for a in range(n) for b_ in range(n))/n/n
LV=[[level(i,j) for i in range(16)] for j in range(16)]
s.poly([(x+9,y+15) for x,y in Q(-.45,-.45,16.45,16.45)],'#7a3f00',opacity=.35); s.poly(Q(-.45,-.45,16.45,16.45),'#fffaf0','#fffaf0',6); s.poly(Q(0,0,16,16),'#bfa3f0')
WIN=[(2,2),(6,6),(10,10)]                                        # the same 5 by 5 window at three spots, a whole number of 2-square steps apart
def cell(i,j,bg,ink,gap,g=.05):
    """one square; the thin gap round it darkens with the ink, so that the pen stroke stays one solid shape"""
    v=round(LV[j][i]*6)/6
    if v>.3: s.poly(Q(i,j,i+1,j+1),mix('#bfa3f0',gap,min(1,v*1.1)))
    s.poly(Q(i+g,j+g,i+1-g,j+1-g),mix(bg,ink,v))
for j in range(16):
    for i in range(16):
        if any(a<=i<a+5 and b_<=j<b_+5 for a,b_ in WIN): cell(i,j,'#f8f2ff',GO2,'#e27a00')      # inside a window the ink lights up gold
        else: cell(i,j,'#e8dcff',INK,'#472473')
def frame(a,b_,col,dk,sw,up=8):
    q=Q(a-.1,b_-.1,a+5.1,b_+5.1); s.path(pd([(x+5,y+up+5) for x,y in q]),stroke=NIGHT,sw=sw,opacity=.25); s.path(pd([(x,y+up) for x,y in q]),stroke=dk,sw=sw); s.path(pd(q),stroke=col,sw=sw)
for a,b_ in WIN[:0:-1]: frame(a,b_,'#ffb0ca','#e0809f',13,4)
frame(*WIN[0],PK,PKd,19,12)
q=Q(WIN[0][0]-.1,WIN[0][1]-.1,WIN[0][0]+5.1,WIN[0][1]+5.1); s.path(f'M{f1(q[3][0]+7)} {f1(q[3][1]-26)}L{f1(q[0][0]+1)} {f1(q[0][1]-3)}H{f1(q[0][0]+110)}',stroke=PKl,sw=5)

# ================================================================== the stamp, in the corner of the letter
SU0,SU1,SV0,SV1=17.5,22.6,-1.35,4.3
s.poly([(x+4,y+7) for x,y in Q(SU0,SV0,SU1,SV1)],'#7a3f00',opacity=.3); s.poly(Q(SU0,SV0,SU1,SV1),'#fffaf0')
nt=[]
for k in range(12):
    f=(k+.5)/12; nt+=[(SU0+(SU1-SU0)*f,SV0),(SU0+(SU1-SU0)*f,SV1),(SU0,SV0+(SV1-SV0)*f)]
for a,b_ in nt: x,y=G(a,b_); s.ellipse(x,y,5.4,4.2,'#ffc941')
iq=Q(SU0+.5,SV0+.5,SU1-.5,SV1-.55); sc_=s.clip(f'<path d="{pd(iq)}"/>'); s.raw(f'<g clip-path="{sc_}">'); s.poly(iq,'#2ad4c0'); x,y=G(19.25,1.55)
s.path(f'M{f1(x+4)} {f1(y+20)}Q{f1(x+10)} {f1(y+50)} {f1(x+18)} {f1(y+80)}',stroke='#0d7f78',sw=9); s.path(f'M{f1(x+11)} {f1(y+54)}q28 -22 44 -8q-18 18 -44 8Z','#0d7f78')
for k in range(6): a=rad(k*60+12); s.raw(f'<ellipse cx="{f1(x+25*cos(a))}" cy="{f1(y+21*sin(a))}" rx="19" ry="15" fill="{PK if k%2 else PKl}"/>')
s.ellipse(x,y,14,12,GO); s.raw('</g>')

# ================================================================== cabinet with ten mail slots, 0 to 9; slot 2 is lit
CXL,CW,CH,GX,GY,CY0=1304,136,124,15,20,16
s.poly([(1262,-4),(1290,-4),(1290,800),(1262,770)],'#4d1f80'); s.poly([(1290,800),(1262,770),(1240,800),(1250,824),(1604,824),(1604,800)],'#7a3f00',opacity=.32)
s.rect(1290,-4,330,804,'#b95cdc'); s.rect(1290,-4,7,804,'#e3a4f7'); s.rect(1290,768,330,32,'#8f3fb8'); s.rect(1290,768,330,6,'#e3a4f7')
glow(CXL+CW/2,CY0+CH+GY+CH/2,235,200,'#ffab3d',.95)
R=random.Random(4)
for n in range(10):
    x,y=CXL+(n%2)*(CW+GX),CY0+(n//2)*(CH+GY); lit=n==2
    s.rect(x-5,y-5,CW+10,CH+12,'#e3a4f7' if not lit else '#fff3c0',r=13); s.rect(x,y,CW,CH,'#2f0d5e' if not lit else GO,r=9); cp=s.clip(f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="9"/>'); s.raw(f'<g clip-path="{cp}">')
    if lit:
        for k in range(12): a=rad(k*30+8); s.poly([(x+CW/2,y+CH/2),(x+CW/2+130*cos(a),y+CH/2+130*sin(a)),(x+CW/2+130*cos(a+.26),y+CH/2+130*sin(a+.26))],'#ffd84d')
        s.circle(x+CW/2,y+CH/2,50,'#fff3b8')
    elif n==7:                                                   # the post office cat
        s.rect(x,y,CW,16,'#1f0745'); f,fd='#ff9f4a','#d8702a'; q_,z_=x+93,y+86
        s.ellipse(q_,z_+52,42,44,fd); s.poly([(q_-42,z_-8),(q_-38,z_-54),(q_-6,z_-34)],f,f,5); s.poly([(q_+42,z_-8),(q_+38,z_-54),(q_+6,z_-34)],fd,fd,5); s.poly([(q_-34,z_-20),(q_-32,z_-42),(q_-15,z_-32)],PKl); s.poly([(q_+34,z_-20),(q_+32,z_-42),(q_+15,z_-32)],PKl)
        s.ellipse(q_,z_,46,38,f); s.path(f'M{q_} {z_-37}v17M{q_-13} {z_-34}v12M{q_+13} {z_-34}v12',stroke=fd,sw=6); s.ellipse(q_,z_+15,21,15,'#fff3e0')
        for w in (-1,1): s.ellipse(q_+w*18,z_-3,7.5,9.5,NIGHT); s.circle(q_+w*18-4,z_-7,3,'#ffffff'); s.path(f'M{q_+w*27} {z_+12}l{w*20} -4M{q_+w*27} {z_+18}l{w*19} 4',stroke='#fff3e0',sw=3)
        s.path(f'M{q_-6} {z_+7}h12l-6 7Z',PK,PK,3); s.path(f'M{q_-9} {z_+21}q5 5 9 -1q4 6 9 1',stroke=NIGHT,sw=3.5)
        for w in (-1,1): s.rect(q_+w*26-14,z_+27,28,30,f,r=12); s.path(f'M{q_+w*26-4} {z_+32}v8M{q_+w*26+4} {z_+32}v8',stroke=fd,sw=3)
    else:
        s.rect(x,y,CW,16,'#1f0745')
        for k in range(R.choice((2,3,3))):
            q=R.choice((PK,'#2ad4c0','#ffd047','#fffaf0','#b98cff')); h=R.uniform(62,92); X=x+48+k*27
            with s.at(X+20,y+CH,1,R.uniform(-7,9)): s.rect(-17,-h,50,h+20,darken(q,.28),r=3); s.rect(-20,-h,47,h+20,q,r=3); s.rect(-13,-h+10,18,5,darken(q,.35),r=2); s.rect(-13,-h+21,26,5,darken(q,.35),r=2)
    s.raw('</g>')
    r=33 if lit else 29; X,Y=x+32,y+CH-28; s.circle(X+3,Y+5,r,NIGHT,opacity=.35); s.circle(X,Y,r,'#ffffff' if lit else '#fff3d6'); s.circle(X,Y,r-3,'none',stroke=PK if lit else '#d9a441',sw=5 if lit else 4); s.label(X,Y,str(n),size=50 if lit else 44,weight=900,color=INK)

# ================================================================== the marks fly to slot 2
PX=((0,3,1),(1,2,1),(2,1,1),(3,0,1),(1,3,.45),(2,2,.55),(3,1,.45),(0,2,.3),(1,1,.35),(2,0,.3))                # the slanted mark, as squares
def sprite(x,y,u_):
    """the mark in flight: gold squares with a white edge"""
    for w,q in ((9,'#ffffff'),(0,None)):
        for i,j,a in PX:
            if w and a<.5: continue
            if a>=.4: s.rect(x+(i-2)*u_-w/2,y+(j-2)*u_-w/2,u_-1.5+w,u_-1.5+w,q or mix('#fff3cf',GO2,a),r=2+w/3)
P=bz([(1092,664),(1040,480),(1010,214),(1300,212)],60); R=random.Random(9)
for k in range(4,57,2):                                          # golden dust along the way
    x,y=P[k]; z=R.uniform(6,11); x+=R.uniform(-9,9); y+=R.uniform(-9,9); s.rect(x-z/2-2,y-z/2-2,z+4,z+4,'#ffffff',r=2); s.rect(x-z/2,y-z/2,z,z,R.choice((GO2,GO,'#ffc93d')),r=1)
for u_,z in ((.20,14),(.48,16),(.77,18)): x,y=P[int(u_*60)]; glow(x,y,78,78,'#ffc23d',.85); sprite(x,y,z)

# ================================================================== a rack for the twelve small windows
rx,ry,rw,rh=18,672,282,292
WO,WOd,WOl='#a3562c','#6e3218','#d98a52'
s.poly([(rx+6,ry+rh+8),(rx+rw-6,ry+rh+8),(rx+rw+38,ry+rh-16),(rx+rw,ry+rh-40)],'#7a3f00',opacity=.38)
for x in (rx+22,rx+rw-46): s.rect(x,ry+20,24,rh-10,WOd,r=5); s.rect(x-14,ry+rh+2,54,17,WO,r=7); s.rect(x-14,ry+rh+2,54,6,WOl,r=3)
s.rect(rx+6,ry+58,rw-12,rh-72,WOd,r=12); s.rect(rx+6,ry+58,rw-18,rh-80,'#4a1f96',r=10)
s.rect(rx-8,ry+5,rw+16,56,WOd,r=14); s.rect(rx-8,ry,rw+16,54,WO,r=14); s.rect(rx+4,ry+5,rw-60,6,WOl,r=3)
s.label(rx+rw/2,ry+29,'12 small windows',size=34,weight=800,color='#ffffff')
MK=[None,'00000 00000 11111 00000 00000','00100 00100 00100 00100 00100','10000 01000 00100 00010 00001','10000 10000 10000 10000 11111','11111 00001 00001 00001 00001','00000 01110 01110 01110 00000','00011 00100 01000 00100 00011','11000 00100 00010 00100 11000','00100 01010 10001 00000 00000','00000 00000 10001 01010 00100','11111 00100 00100 00100 00100']
for n in range(12):
    x,y=rx+15+(n%4)*65,ry+77+(n//4)*66
    if n==0: s.rect(x+3,y+5,46,46,'none',r=6,stroke='#8f6fd6',sw=4); s.circle(x+26,y-1,6.5,GOd); s.circle(x+25,y-2,5.5,GO); continue      # this one is in use
    s.rect(x+4,y+7,52,52,'#1f0745',r=7,opacity=.7); s.rect(x,y,52,52,PKd,r=7); s.rect(x,y,52,46,PK,r=7); s.rect(x+5,y+5,42,41,'#bfa3f0',r=3)
    for b_,row in enumerate(MK[n].split()):
        for a,v in enumerate(row): s.rect(x+5.6+a*8.3,y+5.6+b_*8.1,7.8,7.6,GO2 if v=='1' else '#f4ecff')
    s.circle(x+26,y-1,6.5,GOd); s.circle(x+25,y-2,5.5,GO)

# ================================================================== Chip pushes the window
CX,CY,CS,ROT=186,392,268,5; K=CS/200; TE='#2ad4c0'
lo=lambda x,y:(CX+K*(x*cos(rad(ROT))-y*sin(rad(ROT))),CY+K*(x*sin(rad(ROT))+y*cos(rad(ROT))))
s.ellipse(CX+18,CY+.83*CS,150,20,'#7a3f00',opacity=.35)
jx,jy=G(WIN[0][0]-.15,WIN[0][1]+2.4); tx,ty=338,286; pl=lambda t:(jx+(tx-jx)*t,jy+(ty-jy)*t)
s.line(jx,jy+14,CX+120,CY+.83*CS,'#7a3f00',12,opacity=.3)
s.chip(CX,CY,CS,pose='stand',mood='happy',color=TE,shoes=VI,shadow=False,arms=False,look=(6,4),rotate=ROT)
with s.at(CX,CY,K,ROT):                                          # the mail carrier's cap
    s.path('M-82 -98C-88 -132 -100 -146 -108 -152Q-104 -190 0 -192Q104 -190 108 -152C100 -146 88 -132 82 -98Z',VI); s.path('M36 -190Q104 -184 108 -152C100 -146 88 -132 82 -98H38C52 -130 52 -166 36 -190Z',VId); s.path('M-96 -156Q-88 -178 -40 -182',stroke=VIl,sw=8)
    s.path('M-84 -120Q0 -104 84 -120L82 -94Q0 -78 -82 -94Z',GO); s.path('M30 -110Q60 -113 84 -120L82 -94Q58 -86 34 -84Z','#d98a10'); s.path('M-84 -96Q0 -80 84 -96Q92 -70 60 -66Q0 -52 -60 -66Q-92 -70 -84 -96Z','#2b1150'); s.path('M-66 -80Q-30 -70 10 -70',stroke='#8a6bd0',sw=6)
    s.rect(-27,-160,54,38,'#fffaf0',r=6); s.path('M-24 -156L0 -138L24 -156',stroke=PK,sw=6); s.rect(-27,-160,54,38,'none',r=6,stroke=GO,sw=5)
s.line(jx,jy,tx,ty,VId,21); s.line(jx-1,jy-3,tx-1,ty-2,VIl,11); s.circle(tx,ty,14,GO); s.circle(tx-3,ty-4,5,GOl); s.circle(jx,jy,15,'#8a4b12'); s.circle(jx-1,jy-2,12,GO)
h1,h2=pl(.36),pl(.74); sh=lo(96,18)
s.arm(*sh,sh[0]+44,sh[1]+66,*h1,CS,TE); s.arm(*sh,sh[0]+52,sh[1]+6,*h2,CS,TE); s.glove(*h1,CS); s.glove(*h2,CS)

# ================================================================== words
s.label(1412,891,'Same window\neverywhere',size=54,weight=800,color=INK)
s.arrow(1254,936,1166,886,color=PKd,sw=13,curve=26)
s.save('/home/user/sky-book/art/nyu-lecun-2.svg')
