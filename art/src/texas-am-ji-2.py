import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('texas-am-ji-2','sunflower',title='A web of lamps that shrinks and grows back on a U-shaped ride',desc='At a fairground at dusk a giant U-shaped coaster carries round webs of lamps joined by strings. Nine lamps ride at the top left, five on the way down, three at the bottom beside Chip, five on the way up, and all nine are back in their old places at the top right. Two straight cables carry photos of the webs across from left to right.')
c=s.c; INK='#2b1758'; R=random.Random(7)
ROSE,ROSEL,ROSED='#e8446a','#ff7f9c','#a92352'; GOLD,GOLDL,GOLDD='#ffc21f','#ffe58a','#c97a0a'; GRN,GRNL,GRND='#1fa67a','#5fd6a4','#117055'; VIO,VIOL,VIOD='#7a53e0','#a68bff','#4d2fa8'

# ------------------------------------------------------------------ helpers
def soft(col,o0=.9,mid=.45):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o0*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def star4(x,y,z,col,op=None): e=z*.28; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)
def bez(p0,p1,p2,p3,n=26): return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c_+t**3*d for a,b,c_,d in zip(p0,p1,p2,p3)) for t in (k/n for k in range(n+1))]

# ------------------------------------------------------------------ dusk
SX,SY=800,770
s.rect(-2,-2,1604,1004,s.grad('#16267a','#2f37a6','#6a45cf','#d8488f','#ff7f56','#ffb83d'))
for x,y,z in ((470,60,9),(560,30,6),(640,86,5),(735,44,7),(880,70,6),(975,34,9),(1060,84,5),(1150,52,7),(1190,22,5),(410,24,5),(520,196,5),(1100,200,6),(30,30,6),(1572,28,7),(455,300,5),(1196,262,5)): star4(x,y,z,'#cfd6ff' if z<7 else '#ffffff')
s.circle(SX,SY,620,soft('#ffd76a',.75)); s.circle(SX,SY,262,'#ffd257'); s.circle(SX,SY,232,'#ffe27a')
for x,y,w,q,o in ((566,436,270,'#f07fa8',.62),(1052,412,250,'#e277b8',.62),(70,640,300,'#ff8f8a',.6),(1540,640,320,'#ff8f8a',.6)): s.cloud(x,y,w,q,opacity=o,shade=False)
s.hills(850,'#8a3fa8',amp=26,n=5,edge=False); s.hills(905,'#6d37ab',amp=14,n=4,seed=2,edge=False)
s.rect(-2,952,1604,52,'#5a35a8')

# ------------------------------------------------------------------ the U-shaped track
half=[(-30,476),(236,476)]+bez((236,476),(330,476),(356,520),(372,610))[1:]+bez((372,610),(402,786),(462,934),(640,934),44)[1:]+[(800,934)]
raw_=half+[(1600-x,y) for x,y in reversed(half[:-1])]
def resample(pts,step):
    out=[]; carry=0
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        L=math.hypot(x1-x0,y1-y0); d=carry
        while d<L: t=d/L; out.append((x0+(x1-x0)*t,y0+(y1-y0)*t,math.atan2(y1-y0,x1-x0))); d+=step
        carry=d-L
    return out
TR=resample(raw_,6)
off=lambda p,o:(p[0]+o*math.sin(p[2]),p[1]-o*math.cos(p[2]))             # positive = toward the inside of the U
line_=lambda o,st=2:'M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in (off(p,o) for p in TR[::st]))
def column(x,top,w=22,base=966,col='#5a35ad'):
    s.rect(x-w/2,top,w,base-top,col); s.rect(x-w/2,top,w*.3,base-top,lighten(col,.25)); s.rect(x+w*.18,top,w*.32,base-top,darken(col,.3)); s.rect(x-w*.9,base-10,w*1.8,14,darken(col,.35),r=4)
ytop=lambda x:min((p for p in TR if p[1]>470),key=lambda p:abs(p[0]-x))[1]
for sx in (0,1):
    m=lambda x:1600-x if sx else x
    for a,ya,b_,yb in ((30,560,172,730),(172,560,30,730),(30,750,172,920),(172,750,30,920),(172,560,310,730),(310,560,172,730),(172,750,310,920),(310,750,172,920)): s.line(m(a),ya,m(b_),yb,'#5a2f9c',10)
    for x in (30,172,310,414,520): column(m(x),ytop(x)+4)
s.path(line_(-6),stroke=ROSED,sw=42); s.path(line_(-4),stroke=ROSE,sw=34); s.path(line_(8),stroke=ROSEL,sw=6)
for p in TR[3::7]: a,b_=off(p,14),off(p,24); s.line(*a,*b_,'#8c2350',11)
for p in TR[8::16]:
    q=lambda f,n: (p[0]+f*math.cos(p[2])+(n-5)*math.sin(p[2]),p[1]+f*math.sin(p[2])-(n-5)*math.cos(p[2])); a,b_,d=q(-6,11),q(5,0),q(-6,-11); s.path(f'M{f1(a[0])} {f1(a[1])}L{f1(b_[0])} {f1(b_[1])}L{f1(d[0])} {f1(d[1])}',stroke='#fff0c2',sw=6)
s.path(line_(23),stroke=GOLDD,sw=17); s.path(line_(24),stroke=GOLD,sw=12); s.path(line_(26),stroke=GOLDL,sw=4)

# ------------------------------------------------------------------ webs of lamps
POS=dict(A=(0,-.76),B=(.62,-.48),C=(-.60,-.46),D=(.03,-.08),E=(.78,.14),F=(-.78,.10),G=(.47,.63),H=(-.46,.60),I=(.02,.56))
COL=dict(A='#ffd93b',B='#b79bff',C='#4fe0c8',D='#6be36f',E='#ff5f86',F='#58c8ff',G='#d8f04a',H='#f07be6',I='#ff9238')
L9=['AB','AC','AD','CF','CD','BE','BD','DI','FH','HI','IG','GE']; L5=['AD','AE','AF','DE','DF','DI','EI','FI']; L3=['AE','AF','EF']
TOP5='ADEFI'; TOP3='AEF'; DISC='#1d1250'
def lamp(x,y,r,col,state='on'):
    if state=='hole': s.circle(x,y,r*.62,'none',stroke='#6a55b8',sw=3.5); return
    if state=='dim': q=mix(col,'#3a2a98',.42); s.circle(x,y,r,darken(q,.32)); s.circle(x-r*.08,y-r*.08,r*.84,q); s.path(f'M{f1(x-r*.52)} {f1(y-r*.1)}a{f1(r*.5)} {f1(r*.5)} 0 0 1 {f1(r*.4)} {f1(-r*.42)}',stroke=lighten(q,.45),sw=r*.17); return
    s.circle(x,y,r*2.3,GLOW[col]);
    if state=='back':                                   # an empty lamp that is being filled up again
        s.circle(x,y,r*1.16,'#ffffff'); s.circle(x,y,r,mix(col,'#ffffff',.72)); a=math.asin(.16); X,Y=r*math.cos(a),r*math.sin(a)
        s.path(f'M{f1(x-X)} {f1(y+Y)}Q{f1(x-X*.5)} {f1(y+Y-r*.26)} {f1(x)} {f1(y+Y)}T{f1(x+X)} {f1(y+Y)}A{f1(r)} {f1(r)} 0 0 1 {f1(x-X)} {f1(y+Y)}Z',col); s.path(f'M{f1(x-r*.55)} {f1(y-r*.1)}a{f1(r*.56)} {f1(r*.56)} 0 0 1 {f1(r*.45)} {f1(-r*.45)}',stroke='#ffffff',sw=r*.2); star4(x+r*1.12,y-r*1.05,r*.62,'#ffffff'); star4(x+r*1.55,y-r*.3,r*.3,'#ffffff'); return
    s.circle(x,y,r,darken(col,.22)); s.circle(x-r*.09,y-r*.09,r*.86,col); s.circle(x-r*.16,y-r*.16,r*.55,lighten(col,.35)); s.path(f'M{f1(x-r*.55)} {f1(y-r*.1)}a{f1(r*.56)} {f1(r*.56)} 0 0 1 {f1(r*.45)} {f1(-r*.45)}',stroke='#ffffff',sw=r*.2)
GLOW={q:soft(q,.85,.32) for q in COL.values()}
def web(x,y,q,links,state,r,sw):
    """the same places every time: x,y = middle, q = size; state(name) tells how a lamp is drawn"""
    P={k:(x+q*u,y+q*v) for k,(u,v) in POS.items()}
    for a,b_ in links: s.line(*P[a],*P[b_],'#8a78d8',sw+3); s.line(*P[a],*P[b_],'#fff0c2',sw)
    for k,p in P.items():
        st=state(k)
        if st: lamp(*p,r*(1.12 if k in TOP3 else 1 if k in TOP5 else .8),COL[k],st)
def hoop(x,y,q,rim=GOLD,n=22):
    s.circle(x+7,y+11,q,NIGHT,opacity=.3); s.circle(x,y,q,darken(rim,.35)); s.circle(x-1.5,y-2,q-4,rim); w=q*.15
    s.circle(x,y,q-w,darken(rim,.45)); s.circle(x,y,q-w-4,s.rgrad('#3a2790','#24155f',DISC,cx=.45,cy=.4,r=.62))
    for k in range(n): a=2*math.pi*k/n; X,Y=x+(q-w*.52)*math.cos(a),y+(q-w*.52)*math.sin(a); s.circle(X,Y,w*.27,'#fffbe0' if k%2 else ROSE)
def car(x,y,w,ang=0,col=GRN,h=58,text=None):
    """a coaster car, nose to the right; x,y = the point on the rail under its middle"""
    dk,lt=darken(col,.3),lighten(col,.35)
    with s.at(x,y,1,ang):
        for a in (-w*.30,w*.30): s.circle(a,-13,14,INK); s.circle(a,-13,6,'#cfc4f5')
        s.path(f'M{-w/2} {-20}V{-h+6}Q{-w/2} {-h-8} {-w/2+16} {-h-8}H{w*.26}C{w*.42} {-h-8} {w*.56} {-34} {w*.56} {-20}Z',dk)
        s.path(f'M{-w/2} {-28}V{-h+6}Q{-w/2} {-h-8} {-w/2+16} {-h-8}H{w*.26}C{w*.40} {-h-8} {w*.52} {-42} {w*.55} {-28}Z',col); s.path(f'M{-w/2+8} {-36}V{-h+8}Q{-w/2+8} {-h} {-w/2+18} {-h}H{-w*.1}',stroke=lt,sw=5)
        if text: s.label(-w*.03,-h*.55-8,text,size=39,color='#ffffff')
# straight cables carry the saved copies
def cable(x0,x1,y):
    s.line(x0,y,x1,y,'#ffd76a',18,opacity=.28); s.line(x0,y,x1,y,'#fff3a8',8);
def photo(x,y,w,ang,links,state,r,text=None):
    """a photo hanging from a cable; x,y = the pulley"""
    h=w*(1.12 if text else 1.06); pw=w*.88
    s.circle(x,y,15,INK); s.circle(x,y,6,GOLD)
    with s.at(x,y+18,1,ang):
        s.rect(-9,-12,18,26,GOLDD,r=4); s.rect(-w/2+7,14,w,h,NIGHT,r=10,opacity=.32); s.rect(-w/2,4,w,h,'#ffffff',r=8); s.path(f'M{w/2-10} 4H{w/2-8}Q{w/2} 4 {w/2} 12V{h-4}Q{w/2} {h+4} {w/2-8} {h+4}H{-w/2+20}Z','#ece4ff')
        s.rect(-pw/2,4+w*.06,pw,pw*.96,s.grad('#3a2790','#1d1250'),r=5); web(0,4+w*.06+pw*.48,pw*.43,links,state,r,3.6)
        if text: s.label(0,4+w*.06+pw*.96+(h-w*.06-pw*.96)/2,text,size=36,color=INK)

def sign(x,y,lines,size,pad=24,fill='#fff6d6',edge=ROSE,col=INK,hang=None):
    w=max(text_w(l,size,800) for l in lines)+pad*2; h=len(lines)*size*1.08+pad*1.05+(14 if len(lines)>1 else 0)
    if hang:
        for dx in (-w*.34,w*.34): s.line(x+dx,hang,x+dx,y-h/2+4,INK,7)
    s.rect(x-w/2+6,y-h/2+9,w,h,NIGHT,r=16,opacity=.32); s.rect(x-w/2,y-h/2,w,h,darken(edge,.25),r=16); s.rect(x-w/2,y-h/2,w,h-5,edge,r=16); s.rect(x-w/2+8,y-h/2+8,w-16,h-21,fill,r=9)
    s.label(x,y-3,'\n'.join(lines),size=size,color=col,weight=800,lh=1.08); return w,h
H1,H2,H4,H5=(206,246,190),(532,584,130),(1068,584,130),(1394,246,190)
cable(360,1240,140); cable(620,980,488)
for x in (452,540,628,972,1060,1148): s.path(f'M{x-9} 124L{x+9} 140L{x-9} 156',stroke='#ffffff',sw=9)
for x in (690,890): s.path(f'M{x-7} 475L{x+7} 488L{x-7} 501',stroke='#ffffff',sw=8)
st1=lambda k:'on' if k in TOP5 else 'dim'
for (x,y,q),a,(px,py) in ((H2,74,(384,656)),(H4,-74,(1216,656))): car(px,py,150,a)
hoop(*H1); web(H1[0],H1[1]-4,140,L9,st1,25,5.5); hoop(*H5); web(H5[0],H5[1]-4,140,L9,lambda k:'on' if k in TOP5 else 'back',25,5.5)
hoop(*H2,n=18); web(*H2[:2],93,L5,lambda k:'on' if k in TOP5 else 'hole',20,5); hoop(*H4,n=18); web(*H4[:2],93,L5,lambda k:'on' if k in TOP3 else 'back' if k in TOP5 else 'hole',20,5)
car(206,450,210); car(1394,450,210)
photo(800,140,236,-3,L9,st1,15,'Saved copy'); photo(788,488,114,3,L5,lambda k:'on' if k in TOP5 else None,9)
sign(170,556,['All the items'],42,hang=500); sign(1430,556,['Back in place'],42,hang=500)

# ------------------------------------------------------------------ the strength tester gives every lamp a score
def bulbs(pts,r=5.5):
    for k,(x,y) in enumerate(pts): s.circle(x,y,r,'#fffbe0' if k%2 else GOLD)
TX,TW,TY0,TY1=88,104,690,930
SCORE=dict(F=.965,A=.85,E=.735,D=.62,I=.505,C=.345,G=.245,B=.145,H=.045); CUT=.425; yy=lambda v:TY1-v*(TY1-TY0)
s.ellipse(TX+22,972,104,13,NIGHT,opacity=.35)
s.circle(TX+4,656,27,INK); s.circle(TX,653,25,GOLDD); s.circle(TX-1,651,22,GOLD); s.path(f'M{TX-14} 648a15 15 0 0 1 11 -12',stroke='#fff3b8',sw=5); s.circle(TX,653,6,GOLDD)
s.rect(TX-TW/2+8,TY0-14,TW,292,NIGHT,r=18,opacity=.3); s.rect(TX-TW/2,TY0-22,TW,300,ROSED,r=18); s.rect(TX-TW/2,TY0-22,TW-8,300,ROSE,r=18)
s.rect(TX-TW/2+15,TY0-10,TW-38,yy(CUT)-TY0+10,'#fff2b0',r=8); s.rect(TX-TW/2+15,yy(CUT),TW-38,TY1-yy(CUT)+12,'#8f7fd8',r=8)
bulbs([(TX-TW/2+8,TY0+k*23) for k in range(11)]+[(TX+TW/2-14,TY0+k*23) for k in range(11)],4)
s.line(TX-4,TY0-2,TX-4,yy(CUT),'#e0a92a',5); s.line(TX-4,yy(CUT)+4,TX-4,TY1,'#6a57bd',5)
for k,v in SCORE.items(): lamp(TX-4,yy(v),14.5 if v>CUT else 11.5,COL[k],'on' if v>CUT else 'dim')
s.rect(TX-TW/2-12,yy(CUT)-5.5,TW+18,11,INK,r=5)
s.rect(TX-70,952,140,18,INK,r=6); s.rect(TX-70,948,140,15,VIO,r=6)
bx=TX+TW/2+8; s.path(f'M{bx} {f1(yy(.99))}Q{bx+12} {f1(yy(.99))} {bx+12} {f1(yy(.99)+12)}V{f1(yy(CUT)-20)}Q{bx+12} {f1(yy(CUT)-8)} {bx} {f1(yy(CUT)-8)}',stroke='#fff6d6',sw=7)
sign(266,yy(.71),['Keep the','top scores'],35,pad=16)

# ------------------------------------------------------------------ carousel
def carousel(cx,by,w=300):
    cols=['#fff3d6',ROSE]; top=by-318; y0=by-216
    s.ellipse(cx+16,by+6,w*.52,14,NIGHT,opacity=.35)
    s.rect(cx-30,y0,60,196,GOLD); s.rect(cx+8,y0,22,196,GOLDD); 
    for k in range(3): s.ellipse(cx-5,y0+44+k*52,15,20,'#bfe6ff'); s.path(f'M{cx-13} {y0+40+k*52}q2 -9 9 -12',stroke='#ffffff',sw=4)
    for dx,dy in ((-104,0),(104,-10),(0,18)): s.rect(cx+dx-3.6,y0,7.2,200,'#fcd53f'); s.prop('carousel-horse',cx+dx,by-104+dy,116)
    s.rect(cx-w*.5,by-26,w,30,VIOD,r=10); s.rect(cx-w*.5,by-28,w,22,VIO,r=10); bulbs([(cx-w*.5+16+k*(w-32)/11,by-17) for k in range(12)],4.5)
    n=8; X=lambda k:cx-w*.54+w*1.08*k/n
    s.path(f'M{X(0)} {y0-6}'+''.join(f'Q{f1((X(k)+X(k+1))/2)} {y0+46} {f1(X(k+1))} {y0-6}' for k in range(n))+'Z',INK,opacity=.35)
    for k in range(n): s.path(f'M{f1(X(k))} {y0-14}H{f1(X(k+1))}V{y0+4}Q{f1((X(k)+X(k+1))/2)} {y0+38} {f1(X(k))} {y0+4}Z',darken(cols[k%2],.10+.02*k)); 
    for k in range(n):
        c0,c1=X(k),X(k+1); q=lambda x: (cx+(x-cx)*.42); s.path(f'M{f1(c0)} {y0-12}Q{f1(q(c0))} {f1(y0-46)} {cx} {top}Q{f1(q(c1))} {f1(y0-46)} {f1(c1)} {y0-12}Z',cols[k%2] if k<5 else darken(cols[k%2],.16))
    s.rect(X(0)-4,y0-18,X(n)-X(0)+8,12,GOLD,r=6); s.circle(cx,top-4,13,GOLDD); s.circle(cx-1,top-6,11,GOLD)
carousel(1446,966)

# ------------------------------------------------------------------ the valley: the smallest web, and Chip with the map of all the places
hoop(698,776,92,n=14); web(698,776,65,L3,lambda k:'on' if k in TOP3 else 'hole',17,5)
CX,CY,CS=905,789,182; PUR='#8f6bff'; k_=CS/200
def hat():
    """a ringmaster's top hat, in Chip's own units"""
    s.path('M-49 -94C-45 -134 -49 -162 -52 -173Q0 -188 52 -173C49 -162 45 -134 49 -94Z',INK); s.path('M14 -180Q37 -180 52 -173C49 -162 45 -134 49 -94H18Q28 -136 14 -180Z','#170a38'); s.path('M-48 -110C-47 -117 -47 -124 -47 -130Q0 -117 47 -130C47 -124 47 -117 48 -110Q0 -96 -48 -110Z',ROSE); s.path('M-38 -144C-38 -152 -39 -158 -40 -165',stroke='#7a63c8',sw=8)
    s.path('M-96 -110C-90 -88 -48 -82 0 -82S90 -88 96 -110C78 -94 48 -96 0 -96S-78 -94 -96 -110Z','#4a2f92'); s.path('M-96 -110C-78 -94 -48 -96 0 -96S78 -94 96 -110C88 -99 56 -90 0 -90S-88 -99 -96 -110Z',INK)
clipc=s.clip('<rect x="600" y="500" width="600" height="380"/>'); s.raw(f'<g clip-path="{clipc}">')
hL,hR=(CX-95*k_,CY-104*k_),(CX+112,CY+46)
s.arm(CX-.42*CS,CY+.12*CS,CX-.86*CS,CY-.10*CS,*hL,CS,PUR); s.arm(CX+.42*CS,CY+.10*CS,CX+.56*CS,CY+.30*CS,*hR,CS,PUR)
s.chip(CX,CY,CS,pose='stand',mood='joy',color=PUR,shadow=False,arms=False,look=(4,-2))
with s.at(CX,CY,k_,-3): hat()
s.raw('</g>')
with s.at(hR[0]+57,hR[1]-34,1.04,6):                       # the map: every place is marked, the three lit ones are filled in
    s.rect(-56,-52,116,112,NIGHT,r=6,opacity=.3); s.path('M-60 -56L-22 -50L20 -58L58 -52V52L20 46L-22 54L-60 48Z','#fff6d6'); s.path('M-22 -50L20 -58V46L-22 54Z','#f1dfb0')
    Q={k:(u*45,v*41-1) for k,(u,v) in POS.items()}
    for a,b_ in L9: s.line(*Q[a],*Q[b_],'#c9a45c',3)
    for k,(u,v) in Q.items():
        if k in TOP3: s.circle(u,v,9.5,INK); s.circle(u,v,7.5,COL[k])
        else: s.circle(u,v,6.5,'#fff6d6',stroke=INK,sw=3)
s.glove(*hL,CS); s.glove(*hR,CS)
car(698,911,206,h=66); car(910,911,206,h=66)
s.rect(698-97,911-67,176,46,'#fff6d6',r=9); s.label(698-9,911-44,'Small web',size=36,color=INK,weight=800)

# ------------------------------------------------------------------ people look on: this ride is huge
def fig(x,y,k,skin,hair,top,bot,arms,style='short',skirt=False,flip=False):
    """a visitor seen from behind; feet at x,y. arms: two (elbow, hand) pairs, left and right"""
    sd=mix(skin,'#7a2350',.28); td=darken(top,.26)
    def limb(p,m,q,w,col): s.path(f'M{p[0]} {p[1]}L{m[0]} {m[1]}L{q[0]} {q[1]}',stroke=col,sw=w)
    with s.at(x,y,k,0,flip):
        s.ellipse(6,2,40,7,NIGHT,opacity=.35)
        for sx in (-1,1):
            limb((sx*9,-56),(sx*10,-30),(sx*11,-8),14,(sd if skirt else bot) if sx<0 else darken(sd if skirt else bot,.2)); s.path(f'M{sx*11-9} 1C{sx*11-9} -10 {sx*11+9} -10 {sx*11+9} 1Z',INK)
        if skirt: s.path('M-15 -64H15L27 -26Q0 -18 -27 -26Z',bot); s.path('M4 -64H15L27 -26Q18 -22 8 -21Z',darken(bot,.22))
        for (e,h),sx in zip(arms,(-1,1)): limb((sx*18,-88),e,h,11,td if sx>0 else top); s.circle(*h,7,skin if sx<0 else sd)
        s.path('M-21 -48C-23 -72 -24 -84 -20 -92Q-14 -100 0 -100T20 -92C24 -84 23 -72 21 -48Q0 -42 -21 -48Z',top); s.path('M6 -99.500Q15 -98 20 -92C24 -84 23 -72 21 -48Q14 -45 8 -45C14 -62 14 -84 6 -99.500Z',td)
        s.rect(-6,-107,12,12,sd,r=3); s.circle(-16,-118,4.500,skin); s.circle(16,-118,4.500,sd); s.circle(0,-120,17,sd)
        hd=darken(hair,.35)
        if style=='puffs': s.circle(-17,-133,11,hair); s.circle(17,-133,11,hd)
        if style=='bun': s.circle(0,-143,10,hair)
        if style=='long': s.path('M-18 -120C-20 -100 -20 -92 -16 -86H16C20 -92 20 -100 18 -120Z',hair); s.path('M6 -120C8 -100 8 -92 6 -86H16C20 -92 20 -100 18 -120Z',hd)
        s.path('M-18.500 -116C-21 -144 21 -144 18.500 -116C14 -106 6 -104 0 -104S-14 -106 -18.500 -116Z',hair); s.path('M7 -136C19 -132 20 -124 18.500 -116C15 -108 9 -105 4 -104.500C12 -114 12 -128 7 -136Z',hd); s.path('M-12 -123a13 13 0 0 1 7 -9',stroke=lighten(hair,.4),sw=4)
down=((-27,-68),(-24,-48)),((27,-68),(24,-48)); point=((-27,-68),(-24,-48)),((32,-106),(46,-130)); up=((-34,-108),(-32,-136)),((34,-108),(32,-136)); hip=((-34,-74),(-20,-58)),((27,-68),(24,-48))
fig(252,986,1.0,'#8d5a3b','#2a1838',GOLD,VIO,point,'puffs',skirt=True); fig(336,990,1.16,'#f1c19b','#7a3a1e',GRNL,'#33308f',hip,'short'); fig(430,988,.86,'#e0a47c','#c04a2c','#7fd0ff','#c9366a',up,'bun')
fig(1178,990,1.10,'#c68642','#2a1838','#ff9a5c','#33308f',hip,'long',flip=True); fig(1262,988,.86,'#5c3a26','#1d1238',ROSEL,GRN,point,'short',flip=True)
s.save('/home/user/sky-book/art/texas-am-ji-2.svg')
