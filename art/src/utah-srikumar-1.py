import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('utah-srikumar-1','canyon',title='The bus diary: trouble stands out',
  desc='A yellow school bus drives off through red canyons with its door shut while three children with backpacks are left behind, waving. A long paper strip of picture cards streams from the front of the bus: stop sign, open door, children, shut door, bus driving on, then stop sign, open door and a shut door that glows red. Chip looks up at the red card, rings a big bell and holds a board with two guesses, children and a clock.')
c=s.c; INK=c.ink; cos,sin,rad=math.cos,math.sin,math.radians

# ================================================================== helpers
def inside(shape,*draw):
    """paths (d, fill, opacity) clipped to a shape, so that shading never leaves it"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d in draw: s.path(d[0],d[1],opacity=d[2] if len(d)>2 else None)
    s.raw('</g>')
def ln(d,col,sw,**k): return s.path(d,stroke=col,sw=sw,**k)
def D(pts,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if close else '')
def soft(col,o0,o1=0):
    """radial glow that fades out (a gradient, no blur)"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".55" stop-color="{col}" stop-opacity="{o0*.5:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></radialGradient>'); return f'url(#{i})'
def across(x0,x1,stops):
    """left-to-right gradient in canvas units; stops: (0..1, colour)"""
    i=s._id('u'); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x0)}" y1="0" x2="{f1(x1)}" y2="0">'+''.join(f'<stop offset="{p:.3f}" stop-color="{q}"/>' for p,q in stops)+'</linearGradient>'); return f'url(#{i})'

# one camera for road, bus and paper strip: metres in, canvas units out
F,HZ,CX,EH=2160,492,800,1.9
AL=rad(24); CA,SA=cos(AL),sin(AL); L,LC=8.8,7.25; X0,Z0=1.34,13.2
def B(u,v,w=0):
    """u metres from the back bumper, v metres up, w metres away from us (0 = the door side of the bus)"""
    X,Z=X0+(u-L)*CA+w*SA, Z0-(u-L)*SA+w*CA; return (CX+F*X/Z, HZ-F*(v-EH)/Z)
def rr(u0,v0,u1,v1,r=.08,w=0,n=5):
    """a rounded rectangle on the side of the bus"""
    out=[]
    for (a,b,q) in ((u1-r,v1-r,0),(u0+r,v1-r,90),(u0+r,v0+r,180),(u1-r,v0+r,270)):
        for i in range(n+1): t=rad(q+90*i/n); out.append(B(a+r*cos(t),b+r*sin(t),w))
    return out
def disc(u,v,r,w=0,a0=0,a1=360,n=40): return [B(u+r*cos(rad(a0+(a1-a0)*i/n)),v+r*sin(rad(a0+(a1-a0)*i/n)),w) for i in range(n+(a1-a0<360))]

# ================================================================== sky and canyon
s.rect(-2,-2,1604,560,s.grad('#35267f','#6f3896','#d94f77','#ff8f5c','#ffc873'))
SX,SY=1010,404
s.ellipse(SX,SY+40,430,250,soft('#ffd98a',.8)); s.circle(SX,SY,152,'#ffd070',opacity=.5); s.circle(SX,SY,112,'#fff0ad')
def streak(x,y,w,col,o=1,h=20):
    """a long flat morning cloud"""
    s.raw(f'<g fill="{col}" opacity="{o}">'); s.rect(x,y,w,h,col,r=h/2); s.rect(x+w*.18,y-h*.72,w*.42,h,col,r=h/2); s.rect(x+w*.38,y+h*.68,w*.5,h*.8,col,r=h*.4); s.raw('</g>')
streak(390,38,250,'#a54f9e',.8); streak(700,20,150,'#a54f9e',.7,16); streak(1130,352,260,'#ffd9a0',.75,16); streak(1450,300,230,'#ffb98a',.8,18)
def mesa(x0,x1,base,top,col,seed=1,steps=5,shade=.40,strata=4,talus=.32,grow=.55):
    """a flat-topped rock: cliffs with cracks, bands of stone, a skirt of rubble; lit from the left"""
    r=random.Random(seed); w=x1-x0; h=base-top; ty=base-h*talus; sk=h*talus*grow*1.7; dk=darken(col,.30); lt=lighten(col,.24)
    L_=[(x0-sk,base),(x0-sk*.42,base-h*talus*.42),(x0,ty),(x0+w*.012,ty-h*.16),(x0+w*.04,ty-h*.19),(x0+w*.05,top+h*.10),(x0+w*.07,top+h*.09),(x0+w*.08,top)]
    T=[]
    for i in range(1,steps): a=x0+w*(.08+.84*i/steps); dy=r.choice([0,h*.04,h*.07,0]); T+=[(a-w*.012,T[-1][1] if T else top),(a,top+dy)]
    R_=[(x1-w*.08,T[-1][1] if T else top),(x1-w*.065,top+h*.10),(x1-w*.04,top+h*.11),(x1-w*.02,ty-h*.1),(x1,ty),(x1+sk*.42,base-h*talus*.42),(x1+sk,base)]
    out=D(L_+T+R_); s.path(out,col); cut=x0+w*(1-shade)
    P=[(f'M{f1(cut)} {f1(top-9)}L{f1(cut-w*.025)} {f1(top+h*.22)}L{f1(cut+w*.015)} {f1(top+h*.46)}L{f1(cut-w*.01)} {f1(ty)}L{f1(cut+sk*.25)} {f1(base+4)}H{f1(x1+sk+9)}V{f1(top-9)}Z',dk)]
    for k in range(strata): y=top+h*(.13+.46*k/strata); P.append((f'M{f1(x0-9)} {f1(y)}H{f1(x1+9)}V{f1(y+h*.04)}H{f1(x0-9)}Z',darken(col,.42),.30))
    for k in range(int(w/50)):
        a=x0+w*(.10+.80*r.random()); y=top+h*r.uniform(.04,.3); P.append((f'M{f1(a)} {f1(y)}L{f1(a+8)} {f1(y)}L{f1(a+4)} {f1(y+h*r.uniform(.14,.30))}Z',darken(col,.5),.45))
    P.append((f'M{f1(x0-sk-9)} {f1(base+4)}V{f1(ty+h*.02)}L{f1(x0-4)} {f1(ty)}H{f1(cut-w*.01)}L{f1(cut+sk*.25)} {f1(base+4)}Z',lt,.32))
    for k in range(3): a=x0+w*(.12+.17*k); P.append((f'M{f1(a)} {f1(ty+h*.03)}L{f1(a-sk*.30)} {f1(base+4)}H{f1(a-sk*.02)}Z',darken(col,.25),.35))
    inside(out,*P); s.path(D(L_[2:]+T[:2*max(1,int(steps*(1-shade)))-2],False),stroke=lt,sw=4)
mesa(-60,330,520,318,'#b4487a',3,steps=4); mesa(420,640,520,300,'#a8427c',5,steps=3); mesa(700,860,520,352,'#b4487a',9,steps=2)
mesa(930,1086,540,430,'#c9506a',12,steps=2,strata=3)
s.rect(-2,512,1604,300,s.grad('#e8744c','#f08c56'))
mesa(1470,1690,590,316,'#c04a52',4,steps=3); mesa(1172,1452,604,286,'#d9583f',7,steps=4,strata=5)
R=random.Random(4)
for x,y,k in ((1120,596,.55),(1186,632,.8),(1310,610,.6),(1560,622,.9),(1440,648,.8),(1080,560,.4)):
    for a in range(-60,61,20): ln(f'M{x} {y}q{f1(18*k*sin(rad(a)))} {f1(-20*k)} {f1(34*k*sin(rad(a)))} {f1(-34*k*cos(rad(a))-6*k)}','#7f9a5a' if a%40 else '#5f7f56',7*k)

# ================================================================== the road
s.poly([B(-40,0,6.2),B(19,0,6.2),B(19,0,-1.1),B(-40,0,-1.1)],'#8e4a72')
s.poly([B(-40,0,5.7),B(19,0,5.7),B(19,0,-.75),B(-40,0,-.75)],s.grad('#5a3480','#4b2a70'))
for k in range(9): s.poly([B(9.2+k*1.5,0,2.72),B(10.0+k*1.5,0,2.72),B(10.0+k*1.5,0,2.52),B(9.2+k*1.5,0,2.52)],'#ffd23f')
s.poly([B(-40,0,-.42),B(19,0,-.42),B(19,0,-.54),B(-40,0,-.54)],'#f3e2ff')
near=[B(-40,0,-.95),B(19,0,-.95)]
s.poly([near[0],near[1],(1700,1010),(-100,1010)],s.grad('#ffae6b','#f58f58','#ee7d4e'))
s.poly([B(-40,.10,-.95),B(19,.10,-.95),B(19,0,-.95),B(-40,0,-.95)],'#ffe0b0')

# ================================================================== the bus
Y0,Y1,Y2,Y3,Y4='#fff0a0','#ffd83a','#ffc31f','#f0a012','#c9760c'; BK='#2a1338'; GL='#2f2a80'
s.poly([B(-1,0,-.35),B(L+.35,0,-.35),B(L+.6,0,3.6),B(-1,0,3.6)],'#2c134a')
s.poly([B(-1,.32,.35),B(L-.1,.32,.35),B(L-.1,.8,.35),B(-1,.8,.35)],BK)
for u in (1.6,8.15): s.poly(disc(u,.5,.5,1.95),'#180b26')
# front of the cabin, windshield, nose
prof=[(0,2.5),(.02,2.66),(.09,2.82),(.2,2.94),(.38,3.03),(.62,3.08),(.9,3.1)]; FU=lambda v:LC-(v-2.5)*.33
s.poly([B(FU(v),v,w) for w,v in prof]+[B(FU(v),v,2.4-w) for w,v in prof[::-1]]+[B(LC+.3,1.7,2.4),B(LC+.3,1.7,0)],Y3)
s.poly([B(LC+.02,2.47,.12),B(LC+.29,1.8,.12),B(LC+.29,1.8,2.3),B(LC+.02,2.47,2.3)],s.grad('#4d3fae','#2a2470',angle=60))
ws=D([B(LC+.02,2.47,.12),B(LC+.29,1.8,.12),B(LC+.29,1.8,2.3),B(LC+.02,2.47,2.3)]); cp=s.clip(f'<path d="{ws}"/>'); s.raw(f'<g clip-path="{cp}">')
with s.at(916,462,1,0):                                          # the driver looks ahead and has not noticed a thing
    s.path('M-34 60C-34 30 -18 22 -2 22S28 30 30 60Z','#17a38f'); s.path('M8 60Q26 46 34 48',stroke='#c68642',sw=9); s.path('M34 28Q44 46 36 66',stroke=BK,sw=5)
    s.circle(-15,4,5,'#a5632f'); s.ellipse(0,2,17,19,'#c68642'); s.path('M10 -14C20 4 14 16 -8 20Q12 24 18 6Z','#a5632f'); s.path('M-17 8C-22 -4 -18 -14 -10 -16L-8 -4Z','#3a1d12'); s.path('M-18 -8C-18 -28 14 -28 16 -9Z','#e8303f'); s.path('M4 -12Q26 -14 30 -7Q18 -5 4 -7Z','#a5162f')
    for x in (3,11): s.ellipse(x,1,2.300,3.600,NIGHT)
    s.path('M2 11q5 4 10 -1',stroke=NIGHT,sw=2.400)
s.poly([B(LC+.02,2.47,.3),B(LC+.29,1.8,.75),B(LC+.29,1.8,1.05),B(LC+.02,2.47,.6)],'#8f86ea',opacity=.75); s.poly([B(LC+.02,2.47,1.75),B(LC+.29,1.8,2.2),B(LC+.29,1.8,2.3),B(LC+.02,2.47,1.9)],'#ffffff',opacity=.25); s.raw('</g>')
s.poly([B(LC+.3,1.74,-.01),B(L-.35,1.62,-.01),B(L-.12,1.54,-.01),B(L-.02,1.36,-.01),B(L-.02,1.36,2.3),B(L-.12,1.6,2.25),B(L-.35,1.66,2.3),B(LC+.3,1.78,2.4)],Y1)
s.poly([B(L,.55,0),B(L,1.36,0),B(L-.12,1.6,.06),B(L-.12,1.6,2.25),B(L,1.36,2.32),B(L,.55,2.32)],Y3)
s.poly([B(L+.01,.86,.66),B(L+.01,1.40,.66),B(L+.01,1.40,1.68),B(L+.01,.86,1.68)],BK)
for v in (.95,1.08,1.21,1.34): ln(D([B(L+.02,v,.68),B(L+.02,v,1.66)],False),'#a99bd0',3.5)
def nose(v,w,r,col): s.poly([B(L+.02,v+r*sin(rad(a)),w+r*cos(rad(a))) for a in range(0,360,15)],col)
for w in (.34,2.0): nose(1.14,w,.21,BK); nose(1.14,w,.165,'#fff6cf'); nose(1.18,w-.03,.08,'#ffffff')
nose(.80,.34,.08,'#ff8a2a')
s.poly([B(L,.40,-.03),B(L+.2,.40,-.03),B(L+.2,.40,2.35),B(L+.2,.68,2.35),B(L+.2,.68,-.03),B(L,.68,-.03)],BK); ln(D([B(L+.2,.64,0),B(L+.2,.64,2.3)],False),'#6a5a8c',4)
# door side: body, hood, roof edge
body=[B(-1,.55),B(-1,2.5),B(LC,2.5),B(LC+.3,1.78),B(LC+.3,.55)]
s.poly(body,s.grad(Y1,Y2,'#fbb51a')); s.poly([B(LC+.3,.55),B(LC+.3,1.78),B(L-.35,1.66),B(L-.12,1.58),B(L,1.36),B(L,.55)],s.grad(Y1,Y2,'#f4a916'))
roof=[B(-1,v,w) for w,v in prof]+[B(FU(v),v,w) for w,v in prof[::-1]]
s.poly(roof,s.grad(Y0,'#ffe05a',Y1)); ln(D([B(-1,3.06,.62),B(FU(3.06)-.05,3.06,.62)],False),'#fff8cf',5)
ln(D([B(-1,2.5),B(LC,2.5)],False),Y3,5)
for k in range(5): s.poly(rr(.62+k*1.55,2.60,.86+k*1.55,2.68,.035,.02),'#ff7a1f')
for v in (1.60,1.17,.76):
    s.poly([B(-1,v),B(6.02,v),B(6.02,v-.065),B(-1,v-.065)],BK); ln(D([B(-1,v-.085),B(6.02,v-.085)],False),Y3,3)
ln(D([B(LC+.36,1.62),B(L-.3,1.52)],False),Y0,6); ln(D([B(LC+.38,1.36),B(LC+1.0,1.33)],False),Y3,4)
ln(D([B(LC+.3,1.76),B(LC+.3,1.05)],False),Y3,4)
# windows; the children of the first stop sit inside
def small_head(x,y,k,skin,hair,style,look=0,mood='smile'):
    with s.at(x,y,k):
        s.path('M-30 70C-30 34 -16 28 0 28S30 34 30 70Z',{'puff':'#ff5f8f','short':'#7ddc6b','bob':'#2ec4d6'}[style])
        if style=='puff': s.circle(-24,-18,14,hair); s.circle(24,-18,14,hair)
        if style=='bob': s.path('M-28 -6C-30 -40 30 -40 28 -6V22H-28Z',hair)
        s.ellipse(0,2,24,26,skin); s.path('M-25 -2C-28 -36 28 -36 25 -2C16 -14 -4 -20 -25 -2Z',hair)
        for q in (-1,1): s.ellipse(q*8+look,4,3.2,5,NIGHT)
        if mood=='smile': ln('M-7 14q7 7 14 0',NIGHT,3)
        else: s.ellipse(look*.6,16,4.5,6,'#7a1f3a')
W=[(.02+k*1.0,.02+k*1.0+.84) for k in range(6)]
for k,(a,b) in enumerate(W):
    s.poly(rr(a-.05,1.70,b+.05,2.44,.10),BK); q=rr(a,1.75,b,2.39,.07); cp=s.clip(f'<path d="{D(q)}"/>'); s.poly(q,s.grad('#4a3fae','#352b88'))
    s.raw(f'<g clip-path="{cp}">'); m=B((a+b)/2,1.75); sc=(B(b,1.75)[0]-B(a,1.75)[0])/84
    s.poly(rr(a+.06,1.5,b-.06,1.98,.10),'#5f3f8c')
    if k==5: small_head(m[0],m[1]-34*sc,sc*1.02,'#8d5a3b','#2b1338','puff',-2)
    if k==4: small_head(m[0]-2,m[1]-34*sc,sc*1.05,'#f1c19b','#c4552a','short',-6,'oh')
    if k==2: small_head(m[0]+2,m[1]-33*sc,sc*1.05,'#c68642','#1d1238','bob',-3)
    s.poly([B(a+.10,2.45),B(a+.30,2.45),B(a+.06,1.7),B(a-.14,1.7)],'#ffffff',opacity=.16); s.poly([B(a+.40,2.45),B(a+.47,2.45),B(a+.23,1.7),B(a+.16,1.7)],'#ffffff',opacity=.16)
    s.raw('</g>'); ln(D([B(a,2.17),B(b,2.17)],False),BK,5)
# the door, shut
s.poly(rr(6.13,.50,7.12,2.46,.07),BK)
for a,b in ((6.18,6.60),(6.65,7.07)):
    s.poly(rr(a,.55,b,2.41,.05),Y1); s.poly([B(b-.07,.6),B(b,.6),B(b,2.36),B(b-.07,2.36)],Y3)
    for v0,v1 in ((1.50,2.31),(.72,1.38)):
        s.poly(rr(a+.06,v0,b-.08,v1,.05),BK); q=rr(a+.08,v0+.025,b-.10,v1-.025,.04); s.poly(q,s.grad('#7fe3ee','#2ea6cf'))
        cp=s.clip(f'<path d="{D(q)}"/>'); s.raw(f'<g clip-path="{cp}">'); s.poly([B(a+.05,v1),B(a+.2,v1),B(a+.05,v0+.1)],'#ffffff',opacity=.55); s.raw('</g>')
ln(D([B(6.625,.55),B(6.625,2.41)],False),BK,6); s.poly(rr(6.74,1.40,6.80,1.62,.02,-.01),BK)
s.poly([B(6.08,.42,-.02),B(7.18,.42,-.02),B(7.18,.52,-.02),B(6.08,.52,-.02)],BK)
# wheels
def wheel(u,spin=0):
    s.poly(disc(u,.55,.66,0,0,180)+[B(u-.66,.50),B(u+.66,.50)][::1],BK)
    s.poly(disc(u,.5,.52,.0),'#1d0e2c'); s.poly(disc(u,.5,.50,-.02),'#3a2352'); s.poly(disc(u,.5,.42,-.02),'#1d0e2c'); s.poly(disc(u,.5,.30,-.03),'#efe6ff'); s.poly(disc(u,.5,.30,-.03,-62,118),'#bfaee0'); s.poly(disc(u,.5,.22,-.03),'#d9ccf5'); s.poly(disc(u,.5,.10,-.04),'#ffce3a')
    for k in range(6): s.poly(disc(u+.17*cos(rad(k*60+spin)),.5+.17*sin(rad(k*60+spin)),.028,-.04,n=10),BK)
    ln(D(disc(u,.5,.46,-.02,112,168),False),'#8a6fb0',5)
wheel(1.55,12); wheel(8.15,30)
# mirror on its arm
ln(D([B(LC+.2,2.30,-.02),B(LC+.62,2.34,-.12)],False),BK,8); ln(D([B(LC+.3,1.80,-.02),B(LC+.62,1.98,-.12)],False),BK,6)
q=rr(LC+.46,1.90,LC+.80,2.46,.08,-.14); s.poly(q,BK); s.poly(rr(LC+.50,1.95,LC+.76,2.41,.06,-.15),'#a99bd0'); s.poly(rr(LC+.50,1.95,LC+.62,2.41,.06,-.15),'#d9ccf5')

# ================================================================== the bus diary: a paper strip, one picture per event, newest on the right
WS,PH=-.55,1.2                                                  # how far in front of the bus it flies; its width
def u_at(x,w=WS): q=(x-CX)/F; return L+(q*(Z0+w*CA)-X0-w*SA)/(CA+q*SA)
UA,UB=u_at(24),u_at(1424); PT=(UB-UA)/8
VB=lambda u: 3.36+(3.12-3.36)*(u-UA)/(UB-UA)+.065*sin((u-UA)*1.02+2.2)
SW=lambda u: WS+.045*sin((u-UA)*1.5+.6)
def S(u,z): return B(u,VB(u)+z,SW(u))                            # z = 0 bottom edge, PH top edge
# the way back to the bus: turn at the right, then a twist down to a slot above the windshield
UC=UB+.34; band=[]
def edge(u,v,w,phi): n=PH/2; return (u,v-n*sin(phi),w-n*cos(phi)),(u,v+n*sin(phi),w+n*cos(phi))
vc=VB(UC)+PH/2
for i in range(0,33): th=rad(90-180*i/32); band.append(edge(UC+.40*cos(th),vc,-.10+.44*sin(th),rad(90)))
def slot():
    """the little writing machine above the windshield"""
    f,g=LC-.10,LC+.16
    s.poly([B(f,2.62,.28),B(g,2.60,.28),B(g,2.98,.28),B(f,3.02,.28)],'#8f6bff'); s.poly([B(g,2.60,.28),B(g,2.98,.28),B(g,2.98,2.12),B(g,2.60,2.12)],'#5a37c8'); s.poly([B(g+.01,2.74,.42),B(g+.01,2.85,.42),B(g+.01,2.85,1.98),B(g+.01,2.74,1.98)],BK); s.poly([B(g+.02,2.66+.035*sin(rad(q)),.62+.09*cos(rad(q))) for q in range(0,360,30)],'#8dff7a')
END='#f3e6f4'                                                   # paper colour where the front of the strip meets the turn
slot()
(ax,ay),(bx,by)=B(LC+.17,2.79,.50),B(LC+.17,2.79,1.90)
pd=f'M{f1(ax)} {f1(ay)}C{f1(ax+22)} {f1(ay-2)} {f1(ax+30)} {f1(ay-30)} {f1(ax+30)} 250H{f1(bx+44)}C{f1(bx+44)} {f1(by-34)} {f1(bx+30)} {f1(by-2)} {f1(bx)} {f1(by)}Z'
s.path(pd,s.grad('#e6daff','#cdbaf5','#8f78cf')); inside(pd,(f'M{f1(bx+10)} {f1(by+9)}C{f1(bx+20)} {f1(by-20)} {f1(bx+26)} {f1(by-50)} {f1(bx+26)} 240H{f1(bx+60)}V{f1(by+9)}Z','#a790e0',.5))
for q in (0,1,2,3): y=ay-16-q*19; s.circle(ax+(20,30,37,38)[q],y,3.4,'#6b54b4'); s.circle(bx+(16,30,36,37)[q]-3,y+8,3.4,'#6b54b4')
lo=[B(*e[0]) for e in band]; hi=[B(*e[1]) for e in band]; k=max(range(len(lo)),key=lambda i:lo[i][0])      # k = where the paper bends out of sight
tail=[B(UC-1.5*q,vc-PH/2+.13*q,.34) for q in (1,.8,.6,.4,.2)]; s.path(D(hi[:k+1]+lo[:k+1][::-1]+tail[::-1]),s.grad('#b9a3ea','#9a83d8',angle=0))
s.path(D(hi[k:]+lo[k:][::-1]),across(lo[-1][0],lo[k][0],[(0,END),(.30,'#fffaf2'),(.62,'#ecdcf3'),(.86,'#c9b3e6'),(1,'#a98fd6')]))
# the front of the strip
N=96; US=[u_at(-30)+(UC-u_at(-30))*i/N for i in range(N+1)]
sh=lambda u: .5+.5*cos((u-UA)*1.5+.6)                            # light on the ripples
(ex,ey),(fx,fy)=S(UC,PH),S(UC,0); s.path(D([S(u,PH) for u in US]+[(ex+4,ey),(fx+4,fy)]+[S(u,0) for u in US[::-1]]),across(S(US[0],0)[0],S(UC,0)[0],[(i/24,mix('#ecdcf3','#fffaf2',sh(US[i*4]))) for i in range(23)]+[(1,END)]))
s.path(D([S(u,.03) for u in US]+[(x,y-5.5) for x,y in lo[k:][::-1][3:]],False),stroke='#d8c2e6',sw=5)
def cell(k):
    """opens a drawing space of centimetres on card number k: 0,0 = middle, x right, y down"""
    u=UA+PT*(k+.5); (ax,ay),(bx,by)=S(u-.5,PH/2),S(u+.5,PH/2); (cx_,cy_),(dx,dy)=S(u,PH/2+.5),S(u,PH/2-.5); (mx,my)=S(u,PH/2)
    s.raw(f'<g transform="matrix({(bx-ax)/100:.4f} {(by-ay)/100:.4f} {(dx-cx_)/100:.4f} {(dy-cy_)/100:.4f} {mx:.1f} {my:.1f})">')
PW,PHH=PT*100-15,93                                              # card size in centimetres
EX=-(PW/2-7)                                                    # arrows of the shut door start here
def door(shut):
    s.rect(-35,-41,70,90,BK,r=5); s.rect(-31.5,-37.5,63,90,Y2,r=3)
    if shut:
        s.rect(-28,-32,56,84,BK)
        for x in (-26.5,1.5):
            s.rect(x,-30.5,25,84,Y1); s.rect(x+19.5,-30.5,5.5,84,Y3)
            for y,h in ((-26,34),(14,30)): s.rect(x+3,y,16.5,h,BK,r=3); s.rect(x+4.6,y+1.6,13.3,h-3.2,'#55cfe4',r=2); s.poly([(x+4.6,y+2),(x+12,y+2),(x+4.6,y+h*.6)],'#d6f7fb')
        for q in (-1,1): s.poly([(q*(EX+13),0),(q*(EX+4.6),-8.4),(q*(EX+4.6),-3.1),(q*(EX-2),-3.1),(q*(EX-2),3.1),(q*(EX+4.6),3.1),(q*(EX+4.6),8.4)],'#ffffff')
    else:
        s.rect(-28,-32,56,84,'#3a1b66'); s.poly([(-28,-32),(28,-32),(17,-18),(-17,-18)],'#54309a'); s.poly([(-17,20),(17,20),(20,30),(-20,30)],'#ffcf7a'); s.poly([(-20,30),(20,30),(24,41),(-24,41)],'#ffe7a8'); s.poly([(-24,41),(24,41),(28,52),(-28,52)],'#fff6d9'); s.poly([(-20,30),(20,30),(20.6,32.5),(-20.6,32.5)],'#d9953f'); s.poly([(-24,41),(24,41),(24.6,43.5),(-24.6,43.5)],'#e8b35e')
        for q in (-1,1):
            s.poly([(q*28,-32),(q*49,-42),(q*49,60),(q*28,50)],BK); s.poly([(q*29.5,-29.5),(q*47,-38),(q*47,60),(q*29.5,50)],Y1 if q<0 else '#ffcb2e')
            for a,b in ((0,.42),(.52,.92)):
                f=lambda x,z:(q*(32+12.5*x),(-26-5.5*x)+(74+9*x)*z); s.poly([f(0,a),f(1,a),f(1,b),f(0,b)],'#55cfe4',BK,1.8)
        for q in (-1,1): s.poly([(q*25,0),(q*12,-12),(q*12,-4.6),(q*3,-4.6),(q*3,4.6),(q*12,4.6),(q*12,12)],'#ffffff')
def pic_stop():
    o=lambda r:[(r*cos(rad(22.5+45*i)),r*sin(rad(22.5+45*i))+1) for i in range(8)]
    s.poly([(x+2,y+3) for x,y in o(43)],INK,opacity=.35); s.poly(o(43),'#ffffff'); s.poly(o(38),'#e8242f'); s.poly([o(38)[i] for i in (7,0,1,2,3)],'#c2142a')
    s.raw('<g fill="#ffffff">'); [s.rect(x,y,7.4,30,'#ffffff',r=3.7) for x,y in ((-15.5,-17),(-6.6,-23),(2.3,-22),(11.2,-15))]; s.path('M-15.5 -2H18.6V10C18.6 22 11 27 3 27C-5 27 -10 24 -15 15L-24.6 1.4C-27 -3 -21 -7.6 -17.6 -3.4L-13 3Z','#ffffff'); s.raw('</g>')
def face(x,y,k,skin,hair,style,top):
    with s.at(x,y,k):
        s.path('M-19 46C-20 24 -12 17 0 17S20 24 19 46Z',top); s.path('M4 17C14 18 20 26 19 46H9C10 34 9 24 4 17Z',darken(top,.25))
        if style=='puffs': s.circle(-15,-12,9,hair); s.circle(15,-12,9,hair)
        if style=='bob': s.path('M-18 -2C-20 -26 20 -26 18 -2V15H-18Z',hair)
        s.rect(-4,12,8,9,mix(skin,'#7a2436',.3)); s.ellipse(0,1,15.5,16.5,skin)
        s.path({'puffs':'M-16 0C-18 -23 18 -23 16 0C9 -10 -7 -11 -16 0Z','bob':'M-16.4 2C-18 -23 18 -23 16.4 2C15 -8 7 -8 -16.4 2Z','short':'M-16.4 -1C-20 -22 -8 -23 -2 -20C8 -25 20 -18 16.4 -1C13 -9 2 -8 -4 -10C-9 -9 -14 -6 -16.4 -1Z'}[style],hair)
        for q in (-1,1): s.ellipse(q*5.6,2,2.2,3.4,NIGHT)
        s.path('M-6 7.5h12q-1 6.5 -6 6.5t-6 -6.5Z','#7a1f3a')
def pic_kids():
    face(-37,4,1.1,'#8d5a3b','#2b1338','puffs','#ff5f8f'); face(37,4,1.1,'#c68642','#1d1238','bob','#2ec4d6'); face(0,-3,1.24,'#f1c19b','#c4552a','short','#8a5cf0')
def pic_go():
    with s.at(5,-6,.96):
        s.path('M-41 23V-18a9 9 0 0 1 9 -9H22a6 6 0 0 1 6 5L31 -2H39a7 7 0 0 1 7 7V23Z',Y1); s.path('M-41 10H46V23H-41Z',Y3); s.rect(-41,6,87,4,BK)
        for x in (-35,-21,-7): s.rect(x,-19,11,14,BK,r=2.5); s.rect(x+1.4,-17.6,8.2,11.2,'#6d5fd8',r=1.6)
        s.rect(8,-20,12,36,BK,r=2); s.rect(9.6,-18,8.8,30,'#55cfe4',r=1.5); s.line(14,-18,14,14,BK,1.8); s.poly([(22.5,-19),(25,-19),(28.4,-3),(22.5,-3)],'#4d3fae')
        for x in (-24,30): s.circle(x,23,9.6,BK); s.circle(x,23,4.4,'#e6dbff')
        s.circle(44,9,3.4,'#fff6cf')
    for y,a,b in ((-21,-52,-41),(-9,-54,-42),(3,-50,-41)): s.line(a,y,b,y,'#ffffff',4.4)
    s.raw('<g fill="#ffffff" opacity=".9"><circle cx="-44" cy="21" r="6"/><circle cx="-52" cy="18" r="4"/><circle cx="-36" cy="24" r="4"/></g>')
def pic_clock():
    for q in (-1,1): s.path(f'M{q*12} -38A15 15 0 0 {1 if q>0 else 0} {q*36} -20Z','#ffcf3a' if q<0 else '#eda31b'); s.line(q*20,28,q*27,38,BK,7)
    s.circle(2,4,35,INK,opacity=.3); s.circle(0,1,35,'#ff5f8f'); s.path('M26 -22A35 35 0 0 1 -18 31A44 44 0 0 0 26 -22Z','#d63a72'); s.circle(0,1,26.5,'#ffffff')
    for i in range(12): a=rad(i*30); s.circle(21.5*cos(a),1+21.5*sin(a),2.4 if i%3==0 else 1.4,INK)
    s.line(0,1,0,-15,INK,5.2); s.line(0,1,12,8,INK,5.2); s.circle(0,1,3.8,'#e8242f')
PIC={'stop':(pic_stop,'#35b9dc'),'open':(lambda:door(False),'#5fcf6a'),'kids':(pic_kids,'#ffab3d'),'shut':(lambda:door(True),'#8a5cf0'),'go':(pic_go,'#ff6fa8'),'clock':(pic_clock,'#4fd0c4')}
def card(name,w,h,bg=None,r=9):
    f,q=PIC[name]; q=bg or q; cp=s.clip(f'<rect x="{f1(-w/2)}" y="{f1(-h/2)}" width="{f1(w)}" height="{f1(h)}" rx="{r}"/>')
    s.raw(f'<g clip-path="{cp}">'); s.rect(-w/2,-h/2,w,h,q); s.path(f'M{f1(w*.1)} {f1(-h/2)}H{f1(w/2)}V{f1(h/2)}H{f1(-w*.18)}Z',darken(q,.16),opacity=.55); f(); s.raw('</g>')
def tick(x,y,ok=True,r=13.5):
    s.circle(x+1.5,y+2.5,r+3,INK,opacity=.3); s.circle(x,y,r+3,'#ffffff'); s.circle(x,y,r,'#1fa463' if ok else '#e8242f')
    if ok: s.path(f'M{x-6.5} {y+.5}l4.6 5L{x+7} {y-5.5}',stroke='#ffffff',sw=4.4)
    else: s.path(f'M{x-5} {y-5}l10 10M{x+5} {y-5}l-10 10',stroke='#ffffff',sw=4.4)
SEQ=['stop','open','kids','shut','go','stop','open','shut']
for k in range(1,8): (xa,ya),(xb,yb)=S(UA+PT*k,PH-.03),S(UA+PT*k,.05); s.line(xa,ya,xb,yb,'#bfa3d1',3.4,dash='11 9')
for k,nm in enumerate(SEQ):
    cell(k); bad=k==7
    for j in range(4):
        for y in (-53.2,53.2): s.circle(-PT*50+PT*100*(j+.5)/4,y,3.1,'#bfa3d1')
    if bad:
        s.ellipse(0,0,PW*.86,PHH*.92,soft('#ff3b4a',.75)); s.rect(-PW/2-5,-PHH/2-5,PW+10,PHH+10,'#e8242f',r=13)
        for q,x in ((-40,-49),(-20,-27),(0,0),(20,27),(40,49)): y=-PHH/2-9; s.line(x,y,x+15*sin(rad(q)),y-15*cos(rad(q)),'#ff3b4a',6)
    card(nm,PW if not bad else PW-4,PHH if not bad else PHH-4,'#ff4a4a' if bad else None); s.raw('</g>')
for k in range(7): cell(k); tick(0,PHH/2+4,True,12.5); s.raw('</g>')
s.label(44,62,'Bus diary',size=60,color='#ffffff',anchor='start',weight=800)

# ================================================================== the bus stop and the children
def busstop(x,y):
    s.ellipse(x+6,y+2,34,8,INK,opacity=.3); s.rect(x-7,y-470,14,470,'#8f7ad0'); s.rect(x-7,y-470,6,470,'#d9ccf5'); s.rect(x-18,y-14,36,14,'#6a55ae',r=4)
    Y=y-446; s.circle(x+4,Y+7,58,INK,opacity=.35); s.circle(x,Y,58,'#ffffff'); s.circle(x,Y,50,'#1d8fb8'); inside(f'<circle cx="{x}" cy="{Y}" r="50"/>',(f'M{x+14} {Y-60}Q{x+44} {Y+10} {x-20} {Y+60}H{x+60}V{Y-60}Z','#156f96'))
    s.rect(x-29,Y-26,58,44,'#ffffff',r=8); s.rect(x-24,Y-20,48,20,'#1d8fb8',r=4); s.rect(x-3,Y-20,6,20,'#ffffff')
    for q in (-16,16): s.circle(x+q,Y+8,4.5,'#1d8fb8'); s.rect(x+q-6,Y+16,12,12,'#ffffff',r=3)
busstop(72,914)
def dust(x,y,k,col='#ffd9ae'):
    with s.at(x,y,k): s.raw(f'<g fill="{darken(col,.10)}"><circle cx="4" cy="6" r="22"/><circle cx="-26" cy="10" r="16"/><circle cx="26" cy="12" r="13"/></g><g fill="{col}"><circle cx="0" cy="0" r="22"/><circle cx="-29" cy="6" r="16"/><circle cx="24" cy="8" r="12"/></g>')
dust(812,776,.92); dust(778,792,.50)
R=random.Random(11)
for _ in range(26):
    x,y=R.uniform(0,1600),R.uniform(880,990); w=R.uniform(26,90); s.path(f'M{f1(x)} {f1(y)}q{f1(w/2)} {f1(R.uniform(-9,-4))} {f1(w)} 0',stroke='#d96a42',sw=4.5,opacity=.55)
for _ in range(20): x,y=R.uniform(0,1600),R.uniform(870,992); r=R.uniform(3,8); s.ellipse(x+1.5,y+2,r*1.3,r*.8,'#c25a3c'); s.ellipse(x,y,r*1.2,r*.75,'#ffd0a0')
def pear(x,y,k,flip=False):
    """prickly pear with pink flowers"""
    with s.at(x,y,k,0,flip):
        s.ellipse(10,4,104,14,INK,opacity=.28)
        def pad(px,py,rx,ry,rot,col):
            with s.at(px,py,1,rot):
                s.ellipse(3,3,rx+1,ry+1,darken(col,.35)); s.ellipse(0,0,rx,ry,col); inside(f'<ellipse cx="0" cy="0" rx="{rx}" ry="{ry}"/>',(f'M{rx*.25} {-ry-5}Q{rx*.75} 0 {-rx*.2} {ry+5}H{rx+9}V{-ry-5}Z',darken(col,.20)))
                for a,b in ((-.45,-.35),(.1,-.55),(-.1,0),(.45,-.1),(-.42,.35),(.2,.42)): s.path(f'M{f1(a*rx-4)} {f1(b*ry-3)}l4 5l4 -5',stroke='#fff3c4',sw=2.8)
        def flower(px,py,r=11):
            for q in range(5): s.circle(px+r*.8*cos(rad(q*72-90)),py+r*.8*sin(rad(q*72-90)),r*.62,'#ff5fa8')
            s.circle(px,py,r*.5,'#ffe14d')
        pad(-62,-48,34,44,-28,'#2f9e6a'); pad(66,-42,32,42,30,'#2b9163'); pad(0,-46,42,50,2,'#3fb878'); pad(-34,-112,28,36,-16,'#4cc987'); pad(28,-114,30,38,14,'#3fb878'); pad(-92,-92,22,28,-40,'#4cc987'); pad(94,-84,20,27,38,'#3fb878')
        flower(-42,-150,12); flower(38,-154,13); flower(-112,-114,10); flower(10,-140,8); flower(110,-106,10); flower(-74,-92,8)
pear(1010,964,.98)
def prairie_dog(x,y,k):
    """a small neighbor, startled by the bell"""
    with s.at(x,y,k):
        s.ellipse(4,2,52,12,'#a8452f'); s.ellipse(0,-2,44,9,'#5a2030')
        G='M-30 0C-36 -40 -32 -66 -26 -80C-32 -112 28 -114 26 -80C32 -64 36 -40 30 0Q0 9 -30 0Z'; s.circle(-22,-96,8,'#b9763d'); s.circle(22,-96,8,'#a5632f'); s.path(G,'#d9995c'); inside(G,('M10 -120C36 -80 26 -40 22 10H50V-120Z','#b9763d'),('M-14 2C-20 -30 -16 -56 0 -58C16 -56 20 -30 14 2Z','#ffe3b8'))
        for q in (-1,1): s.ellipse(q*11,-86,4.6,6.6,NIGHT); s.circle(q*11-1.6,-88.6,1.7,'#ffffff')
        s.ellipse(0,-75,5,3.6,'#5a2030'); s.ellipse(0,-65,4,5.4,'#7a1f3a')
        for q in (-1,1): s.path(f'M{q*28} -44Q{q*34} -62 {q*17} -66',stroke='#c98547',sw=11); s.circle(q*16,-66,6.5,'#ffe3b8')
prairie_dog(846,962,1.0)
# ================================================================== the three children who are left behind
warm=lambda q,k=.30: mix(q,'#8a2336',k)                          # skin shadows lean to red, so faces stay lively
def limb(pts,w0,w1,col):
    """a tapered limb through points, with round ends"""
    (x0,y0),(xb,yb),(x1,y1)=pts; A=[];Bq=[]; n=14
    for i in range(n+1):
        t=i/n; x=(1-t)**2*x0+2*(1-t)*t*xb+t*t*x1; y=(1-t)**2*y0+2*(1-t)*t*yb+t*t*y1; dx=2*(1-t)*(xb-x0)+2*t*(x1-xb); dy=2*(1-t)*(yb-y0)+2*t*(y1-yb); m=math.hypot(dx,dy) or 1; w=(w0+(w1-w0)*t)/2
        A.append((x-dy/m*w,y+dx/m*w)); Bq.append((x+dy/m*w,y-dx/m*w))
    s.path(D(A+Bq[::-1]),col); s.circle(x0,y0,w0/2,col); s.circle(x1,y1,w1/2,col)
def palm(x,y,rot,skin,k=1,flip=False):
    """an open waving hand; rot 0 = fingers up"""
    sd=warm(skin,.28)
    with s.at(x,y,k,rot,flip):
        for q,l in ((-20,24),(-6,29),(8,28),(22,22)): e=rad(q); s.line(q*.52,-9,q*.52+sin(e)*l,-9-cos(e)*l,skin,9.5)
        s.line(-9,7,-23,-6,skin,10); s.rect(-15,-14,30,33,skin,r=12); s.path('M-7 6Q0 0 8 5',stroke=sd,sw=3.2); s.path('M-5 -11V-6M3 -11V-6M10 -9V-5',stroke=sd,sw=2.6)
def fist2(x,y,rot,skin,k=1):
    sd=warm(skin,.28)
    with s.at(x,y,k,rot): s.rect(-13,-13,27,26,skin,r=11); s.path('M-3 -9V6M4 -10V7M10 -7V6',stroke=sd,sw=2.6)
def shoe(x,y,rot,col,sole='#ffffff',k=1):
    """a sneaker; x,y = ankle, toes to the right"""
    with s.at(x,y,k,rot):
        s.path('M-15 -9Q-18 8 -17 17H40Q42 4 26 0Q16 -3 12 -11Z',col); s.path('M12 -11Q16 -3 26 0Q42 4 40 17H10Q20 6 4 -10Z',darken(col,.22)); s.rect(-19,13,61,9,sole,r=4.5); s.path('M8 -3L17 -8M14 2L23 -3',stroke=sole,sw=3.4)
def face34(skin,mood='shout'):
    """a child's face in three-quarter view, looking right; the origin is the middle of the head"""
    sd=warm(skin)
    F='M-47 -6C-50 -54 42 -58 48 -16C49 -8 53 0 50 9C52 36 32 52 6 52C-26 52 -45 28 -47 -6Z'
    s.path(F,skin); inside(F,('M60 -20C52 30 20 46 -40 26V70H70Z',sd,.55))
    for x,y in ((13,-1),(37,-2)): s.ellipse(x,y,6.2,9.4,NIGHT); s.circle(x-2.2,y-3.6,2.3,'#ffffff')
    s.ellipse(1,18,9.5,6.2,'#ff6f7d',opacity=.6); s.ellipse(45,15,5,5.4,'#ff6f7d',opacity=.5)
    s.path('M27 8q6 3 1 7',stroke=sd,sw=3.8)
    if mood=='shout': s.path('M18 21Q27 15 36 20Q42 35 33.500 41Q27 44 20 41Q11 36 18 21Z','#6e1730'); s.path('M17 36Q27 28 37 35Q35 42 27 43Q19 42 17 36Z','#ff7d8f'); s.path('M19.5 21.500Q27 17 34.500 20.500L35 24Q27 21 19 25Z','#ffffff')
    if mood=='wow': s.ellipse(27,34,8.5,11.5,'#6e1730'); s.ellipse(27,40,5.8,4.6,'#ff7d8f')
def brows(col,sw=5): s.path('M3 -16Q11 -25 21 -25M32 -26Q41 -25 47 -17',stroke=col,sw=sw)
def ear(skin): s.circle(-22,8,11.5,skin); s.path('M-27 9a7 7 0 0 1 9 -7',stroke=warm(skin),sw=3.6)

def girl(x,y,k):
    """runs, one arm up; her ponytail flies"""
    SK='#e8ae84'; HR='#6b2a3a'; HL='#a44a56'; HD='#48182c'; JK='#7a4ff0'; JD='#5530bd'; JL='#a88bff'; SKT='#ff4f8f'; BP='#17b38f'; BPD='#0d8a75'
    with s.at(x,y,k):
        s.ellipse(12,2,92,13,INK,opacity=.30)
        limb(((22,-204),(86,-196),(112,-262)),27,20,JD); limb(((108,-250),(114,-268),(118,-284)),17,15,warm(SK,.12)); s.line(101,-254,121,-248,JL,7); palm(121,-302,14,SK,1.02)
        limb(((-4,-116),(-12,-60),(-84,-43)),33,20,'#2b2f86'); shoe(-90,-44,74,'#ffffff','#ff4f8f')          # far leg, kicked back
        with s.at(-34,-168,1,9):                                  # backpack
            s.rect(-38,-54,66,104,BPD,r=24); s.rect(-42,-56,64,102,BP,r=24); s.rect(-46,-8,40,42,'#0f9c80',r=11); s.path('M-42 6H-12',stroke=BPD,sw=5); s.path('M-34 -34a16 16 0 0 1 14 -12',stroke='#8af0d2',sw=6); s.path('M-18 -56V-64Q-4 -74 8 -62V-54',stroke=BPD,sw=7); s.circle(-24,-22,6,'#ffd83a')
        limb(((8,-114),(78,-104),(60,-34)),35,20,'#3a41b0'); shoe(62,-26,-10,'#ffffff','#ff4f8f')                # near leg
        sk='M-26 -138L36 -132L60 -84Q18 -66 -38 -86Z'; s.path(sk,SKT); inside(sk,('M24 -140Q40 -100 34 -66H70V-140Z','#cf2f70'),('M-2 -140L-12 -70H-4L6 -140Z','#cf2f70',.6))
        TR='M-22 -206Q-14 -222 14 -220Q42 -216 44 -196L38 -126Q8 -116 -28 -130Z'; s.path(TR,JK); inside(TR,('M30 -224Q42 -170 20 -116H60V-224Z',JD),); s.path('M12 -218L14 -124',stroke=JD,sw=4); s.path('M-14 -208Q12 -190 32 -208',stroke=JL,sw=8)
        s.path('M-6 -216Q-26 -180 -14 -140',stroke=BPD,sw=10); s.path('M-7 -217Q-27 -180 -16 -146',stroke='#5fe3c0',sw=4)
        limb(((-6,-198),(-46,-162),(-10,-152)),28,21,JK); s.path('M-32 -168Q-26 -152 -10 -148',stroke=JD,sw=7); fist2(4,-155,10,SK)
        s.rect(0,-228,24,22,warm(SK,.4),r=8)
        with s.at(22,-270,1,5):
            T='M-40 -30C-72 -60 -106 -46 -130 -10C-111 -19 -104 -10 -118 12C-96 2 -88 10 -94 28C-74 20 -54 6 -40 -8Z'; s.path(T,HR); inside(T,('M-150 40C-110 -4 -76 -8 -36 -16V40Z',HD,.75)); s.path('M-58 -32C-80 -42 -98 -36 -114 -24',stroke=HL,sw=5)
            ear(SK); face34(SK);
            H='M49 -18C46 -66 -52 -72 -53 -6C-54 12 -46 24 -35 28C-36 10 -30 0 -20 -6C-6 -12 2 -20 6 -32C18 -22 34 -18 49 -18Z'; s.path(H,HR); inside(H,('M-56 0C-40 -20 -10 -20 8 -34L56 -10V-20C40 -14 20 -20 6 -28C0 -10 -30 -8 -34 30H-60Z',HD,.6)); s.path('M-38 -26C-32 -44 -12 -52 6 -52',stroke=HL,sw=6)
            s.ellipse(-46,-19,9,12,'#ffd83a'); brows(HD)
def boy(x,y,k,up=46):
    """jumps with both arms in the air"""
    SK='#7b4a31'; SD=warm(SK,.28); HR='#1f1030'; HL='#4b3170'; TS='#ffffff'; TD='#d5cdf2'; ST='#e8303f'; SH='#2f63e8'; SHD='#1f43b0'; BP='#ff7a2f'; BPD='#cf4f1c'
    with s.at(x,y,k):
        s.ellipse(4,2,74,11,INK,opacity=.30)
        with s.at(0,-up,1,0):
            with s.at(-22,-166,1,-5): s.rect(-40,-56,78,108,BPD,r=26); s.rect(-44,-58,74,106,BP,r=26); s.path('M-34 -36a16 16 0 0 1 14 -12',stroke='#ffc08a',sw=6); s.rect(-48,-6,34,40,BPD,r=10)
            limb(((14,-112),(52,-96),(32,-50)),33,21,warm(SK,.2)); limb(((14,-112),(40,-106),(50,-88)),37,34,SHD); s.line(31,-48,29,-38,'#ffffff',22); shoe(30,-30,38,'#ffd83a','#ffffff')     # far leg
            limb(((-12,-112),(-34,-74),(-58,-52)),34,22,SK); limb(((-12,-112),(-24,-94),(-32,-80)),40,37,SH); s.line(-58,-52,-66,-44,'#ffffff',22); shoe(-72,-40,52,'#ffd83a','#ffffff')    # near leg
            limb(((30,-206),(78,-212),(84,-262)),25,19,warm(SK,.22)); limb(((28,-206),(52,-212),(64,-218)),32,32,TD); palm(88,-284,14,warm(SK,.10),1.04)
            TR='M-34 -202Q-30 -220 0 -220Q32 -220 36 -200L34 -112Q2 -100 -34 -112Z'; s.path(TR,TS); inside(TR,*[(f'M-50 {q}Q0 {q+9} 50 {q}V{q+13}Q0 {q+22} -50 {q+13}Z',ST) for q in (-196,-170,-144,-118)],('M22 -224Q36 -160 18 -100H60V-224Z','#5a2a86',.28))
            s.path('M-24 -216Q-30 -170 -26 -124',stroke=BPD,sw=10); s.path('M-25 -216Q-31 -172 -28 -130',stroke='#ffb27a',sw=4); s.path('M24 -217Q30 -180 28 -150',stroke=BPD,sw=9)
            limb(((-30,-204),(-78,-206),(-88,-258)),26,20,SK); limb(((-28,-204),(-54,-208),(-66,-214)),34,33,TS); s.path('M-76 -200L-66 -232',stroke=ST,sw=8); palm(-94,-280,-14,SK,1.06,flip=True)
            s.path('M-16 -222Q0 -206 18 -222V-232H-16Z',SD)
            with s.at(3,-268,1,-4):
                for a,b,r in ((-46,-10,17),(-48,-34,18),(-32,-54,19),(-8,-62,20),(18,-60,19),(38,-44,17),(47,-24,12)): s.circle(a,b,r,HR)
                ear(SK); face34(SK)
                H='M49 -24C46 -66 -52 -72 -51 -8C-50 8 -46 16 -37 16C-37 2 -32 -10 -24 -18C-4 -36 28 -36 49 -24Z'; s.path(H,HR)
                for a,b in ((-34,-40),(-14,-50),(8,-48),(-40,-18)): s.path(f'M{a-6} {b+4}a8 8 0 1 1 11 4',stroke=HL,sw=4)
                brows(HR)
                for q in (12,38): s.circle(q,-1,15,'none',stroke='#ffd83a',sw=4.4)
                s.line(-2,-1,-20,2,'#ffd83a',4.4)
def small(x,y,k):
    """the smallest one stretches a hand toward the door"""
    SK='#c98a52'; SD=warm(SK,.3); HR='#241436'; TS='#2ec4d6'; TD='#1591ad'; OV='#e8303f'; OD='#b01c3c'; CP='#ffffff'; BP='#ff8fc0'; BPD='#d9558f'
    with s.at(x,y,k):
        s.ellipse(10,2,82,12,INK,opacity=.30)
        limb(((24,-150),(78,-140),(116,-170)),24,18,TD); limb(((104,-161),(118,-172),(126,-180)),16,15,SK); palm(139,-192,46,SK,1.0)
        limb(((8,-88),(70,-82),(54,-28)),32,19,OD); shoe(56,-22,-8,'#ffd83a','#ffffff')
        with s.at(-32,-124,1,8): s.rect(-34,-44,60,86,BPD,r=22); s.rect(-38,-46,58,84,BP,r=22); s.path('M-28 -26a14 14 0 0 1 12 -11',stroke='#ffd6e8',sw=6); s.path('M-32 -4H4',stroke=BPD,sw=5); s.circle(-14,14,8,'#ffd83a')
        limb(((-6,-88),(-12,-46),(-68,-36)),33,19,OV); shoe(-74,-38,78,'#ffd83a','#ffffff')
        TR='M-20 -154Q-16 -168 8 -168Q34 -167 36 -150L32 -84Q4 -74 -24 -86Z'; s.path(TR,TS); inside(TR,('M24 -170Q36 -120 18 -76H50V-170Z',TD))
        BB='M-12 -140H28L32 -82Q4 -72 -24 -84L-20 -112Z'; s.path(BB,OV); inside(BB,('M20 -142Q30 -110 16 -74H44V-142Z',OD)); s.path('M-10 -142L-14 -164M24 -142L22 -164',stroke=OV,sw=9); s.circle(-9,-138,4.6,'#ffd83a'); s.circle(24,-138,4.6,'#ffd83a')
        limb(((-8,-148),(-34,-136),(-62,-112)),25,18,TS); s.path('M-14 -138L-56 -108',stroke=TD,sw=5);
        with s.at(-74,-100,1,16):                                # lunch box
            s.path('M-12 4V-6Q0 -16 12 -6V4',stroke='#5530bd',sw=6); s.rect(-31,3,64,42,'#4b28ae',r=8); s.rect(-34,1,62,40,'#8a5cf0',r=8); s.rect(-34,15,62,6,'#5530bd'); s.rect(-8,12,12,12,'#ffd83a',r=3); s.path('M-28 9H-14',stroke='#c9b4ff',sw=4)
        fist2(-73,-103,30,SK,.95)
        s.rect(-2,-176,22,20,warm(SK,.42),r=7)
        with s.at(17,-216,.98,8):
            ear(SK); face34(SK,'wow')
            H='M-48 -16C-52 4 -48 18 -36 24C-34 8 -30 0 -24 -8H48L49 -20Z'; s.path(H,HR)
            C='M-52 -14C-58 -68 46 -72 49 -20Q0 -30 -52 -14Z'; s.path(C,CP); inside(C,('M20 -72C50 -56 52 -30 46 -10H70V-72Z','#cfc3ee'),('M-14 -80C-24 -56 -26 -40 -24 -10H-32C-34 -44 -28 -66 -22 -80Z','#e8303f'),('M4 -80C14 -56 14 -40 12 -10H20C22 -44 18 -66 12 -80Z','#e8303f'))
            s.path('M28 -26Q72 -36 88 -16Q60 -12 32 -16Z','#e8303f'); s.path('M34 -17Q62 -15 88 -16Q60 -9 34 -12Z','#a5162f'); s.circle(-2,-60,6,'#e8303f'); s.path('M5 -11Q12 -17 21 -17M33 -17Q40 -16 45 -11',stroke=HR,sw=4.6)

girl(134,936,.99); boy(398,930,1.0); small(618,938,1.05)

# ================================================================== Chip, the two guesses and the bell
def chip_side():
    CXX,CY,CS=1384,712,276
    # the post with the bell
    WD,WL,WS_='#c98a4b','#f0bf7c','#8a5530'
    s.ellipse(1580,946,60,12,INK,opacity=.3)
    s.rect(1556,322,40,624,WD); s.rect(1556,322,13,624,WL); s.rect(1588,322,12,624,WS_)
    for y in (470,620,790): s.path(f'M1574 {y}q6 26 0 52',stroke=WS_,sw=4)
    s.poly([(1556,462),(1556,428),(1500,366),(1470,366)],WS_); s.rect(1400,336,200,32,WD,r=6); s.rect(1400,336,200,11,WL,r=5); s.rect(1392,332,12,40,WS_,r=5)
    s.poly([(1548,322),(1576,300),(1604,322)],WL)
    bx,by=1462,368
    for r_,o in ((96,1),(122,.9)):
        for a0,a1 in ((150,196),): s.path(f'M{f1(bx+r_*cos(rad(a0)))} {f1(by+88+r_*.86*sin(rad(a0)))}A{r_} {r_*.86} 0 0 1 {f1(bx+r_*cos(rad(a1)))} {f1(by+88+r_*.86*sin(rad(a1)))}',stroke='#fff3b0',sw=8,opacity=o)
    with s.at(bx,by,1,13):
        s.path('M0 4V20',stroke=WS_,sw=14); s.line(0,8,66,2,WS_,9); s.circle(66,2,7,WL)
        s.line(4,120,-18,150,'#8f5408',10); s.circle(-20,154,14,'#8f5408'); s.circle(-23,151,10,'#c9820f')
        E_='M0 14C-34 14 -44 34 -47 66C-50 96 -56 116 -76 132Q-78 142 -70 144H70Q78 142 76 132C56 116 50 96 47 66C44 34 34 14 0 14Z'
        s.path(E_,'#ffc52b'); inside(E_,('M16 0C40 40 26 100 38 150H90V0Z','#e8951a'),('M-90 124H90V150H-90Z','#d9820f',.55),('M-90 60H90V68H-90Z','#e8951a',.8)); s.path('M-30 44C-33 66 -36 88 -44 106',stroke='#fff0a8',sw=10)
    # rope from the lever to the hand
    lx,ly=bx+66*cos(rad(13))-2*sin(rad(13)),by+66*sin(rad(13))+2*cos(rad(13)); hx,hy=1536,634
    s.path(f'M{f1(lx)} {f1(ly)}Q{f1(lx+14)} 520 {hx} {hy}Q{hx-4} {hy+60} {hx+10} {hy+92}',stroke='#8a5530',sw=11); s.path(f'M{f1(lx)} {f1(ly)}Q{f1(lx+14)} 520 {hx} {hy}Q{hx-4} {hy+60} {hx+10} {hy+92}',stroke='#ffe0ae',sw=6,dash='9 6')
    s.path(f'M{hx+10} {hy+88}l-9 28M{hx+10} {hy+88}l1 30M{hx+10} {hy+88}l11 26',stroke='#ffe0ae',sw=6)
    # Chip
    s.ellipse(CXX+8,CY+.80*CS,150,20,INK,opacity=.30)
    s.chip(CXX,CY,CS,pose='stand',mood='wow',color='#2ec4d6',shoes='#7ddc6b',shadow=False,arms=False,look=(-3,-7))
    s.arm(CXX+.48*CS,CY+.10*CS,CXX+.78*CS,CY+.02*CS,hx,hy,CS,color='#2ec4d6'); s.glove(hx,hy,CS)
    # the board with the guesses
    gx,gy=1212,648
    with s.at(1164,458,1,-5):
        s.rect(-9,92,18,150,WS_); s.rect(-9,92,8,150,WL)
        s.rect(-136+8,-104+12,272,208,INK,r=20,opacity=.35); s.rect(-136,-104,272,208,'#7a4ff0',r=20); s.rect(-127,-95,254,190,'#fff6e6',r=13)
        s.label(0,-64,"Chip's guesses",size=36,color=INK,weight=800)
        for q,nm in ((-1,'kids'),(1,'clock')):
            with s.at(q*61,26,1.02):
                s.rect(-PW/2+3,-PHH/2+5,PW-4,PHH,INK,r=9,opacity=.25); card(nm,PW-4,PHH)
    s.arm(CXX-.48*CS,CY+.10*CS,CXX-.80*CS,CY+.10*CS,gx-6,gy,CS,color='#2ec4d6'); s.glove(gx-6,gy,CS)
chip_side()
s.tag(1312,286,'Not expected!',fill='#d91c36',size=42,color='#ffffff')

s.save('/home/user/sky-book/art/utah-srikumar-1.svg')
