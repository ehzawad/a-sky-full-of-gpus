import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# A supermarket of molecules. Chip leans out from a shelf ladder and scans the jar that glows on the diabetes shelf;
# the best jars ride the checkout belt to a scientist, who does the lab test. Through the arch: 107 million more jars.
s=Scene('mit-barzilay-1','raspberry',title='The antibiotic on the wrong shelf',
  desc='In a bright supermarket whose shelves run off the top of the page, every jar holds one molecule made of balls and sticks. Chip, a small teal GPU character, leans out from a shelf ladder and scans a glowing golden jar labeled Halicin under a sign that reads Diabetes research; the needle of the score dial swings high. On the right two chosen jars ride a checkout belt marked Lab test, where a scientist drips a sample onto a dish of germs. Behind, an arch opens onto endless shelves: 107 million more.')
c=s.c; R=random.Random(4); cos,sin,rad=math.cos,math.sin,math.radians
PLUM,PLUM2,RASP,HOT,PINK,PALE='#4c0d47','#7c1656','#b0225f','#d81e6b','#ff9ec4','#fff0f6'
GOLD,TEAL,BLUE,INK=c.a,c.b,c.d,c.ink
VX,VY=1200,392                                       # vanishing point = the scientist's eye level
def P(x,y,z=1): return (VX+(x-VX)/z,VY+(y-VY)/z)     # a canvas point of the front plane, pushed back to depth z

# ------------------------------------------------------------------ reusable parts
def symbol(draw,*a,**k):
    n=len(s.out); draw(*a,**k); body=''.join(s.out[n:]); del s.out[n:]
    i=s._id('s'); s.defs.append(f'<g id="{i}">{body}</g>'); return i
def use(i,x,y,k=1,rot=0,flip=False):
    t=f'translate({f1(x)} {f1(y)})'+(f' rotate({f1(rot)})' if rot else '')+(f' scale({-k if flip else k:.3f} {k:.3f})' if (k!=1 or flip) else '')
    s.raw(f'<use href="#{i}" transform="{t}"/>')
def fade(col,stops,x1,y1,x2,y2,radial=False):
    """gradient that fades to nothing; stops = [(offset, opacity)] in user space"""
    i=s._id('f'); st=''.join(f'<stop offset="{o}" stop-color="{col}" stop-opacity="{a}"/>' for o,a in stops)
    if radial: s.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{x1}" cy="{y1}" r="{x2}">{st}</radialGradient>')
    else: s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>')
    return f'url(#{i})'
def spark(x,y,r,col='#fffbe0'):
    e=r*.24; s.path(f'M{f1(x)} {f1(y-r)}L{f1(x+e)} {f1(y-e)}L{f1(x+r)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+r)}L{f1(x-e)} {f1(y+e)}L{f1(x-r)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col)
ATOM={}
def atom(x,y,r,col):
    if col not in ATOM:
        def d():
            s.circle(0,0,10,col); s.path('M7.1 -7.1A10 10 0 0 1 -7.1 7.1A13.5 13.5 0 0 0 7.1 -7.1Z',darken(col,.3))
            s.raw('<ellipse cx="-3.6" cy="-4.2" rx="3.1" ry="2.1" fill="#ffffff" opacity=".9" transform="rotate(-38 -3.6 -4.2)"/>')
        ATOM[col]=symbol(d)
    use(ATOM[col],x,y,r/10)

# ------------------------------------------------------------------ molecules: atoms (x, y, kind) in bond lengths, and which atoms are joined
def ringpts(n,cx,cy,a0):
    q=.5/sin(math.pi/n); return [(cx+q*cos(rad(a0+360*i/n)),cy+q*sin(rad(a0+360*i/n))) for i in range(n)]
def out(p,cen,L=1): d=math.hypot(p[0]-cen[0],p[1]-cen[1]); return (p[0]+(p[0]-cen[0])/d*L,p[1]+(p[1]-cen[1])/d*L)
def step(p,a,L=1): return (p[0]+L*cos(rad(a)),p[1]+L*sin(rad(a)))
def M_ring():                                        # six-ring with two side branches
    h=ringpts(6,0,0,90); a=[(*p,0) for p in h]; b=[(i,(i+1)%6) for i in range(6)]
    a[1]=(*h[1],1); q=out(h[3],(0,0)); a.append((*q,2)); b.append((3,6)); q=out(h[0],(0,0)); a.append((*q,0)); b.append((0,7)); a.append((*step(q,30),3)); b.append((7,8)); return a,b
def M_two():                                         # two fused six-rings
    a=[];b=[];idx={}
    for cx in (-.866,.866):
        h=ringpts(6,cx,0,90); k=[]
        for p in h:
            key=(round(p[0],2),round(p[1],2))
            if key not in idx: idx[key]=len(a); a.append((*p,0))
            k.append(idx[key])
        b+=[tuple(sorted((k[i],k[(i+1)%6]))) for i in range(6)]
    b=list(dict.fromkeys(b)); a[2]=(*a[2][:2],1); n=len(a); a.append((*out(a[3][:2],(-.866,0)),2)); b.append((3,n)); return a,b
def M_five():                                        # five-ring with a tail
    h=ringpts(5,0,0,90); a=[(*p,0) for p in h]; a[2]=(*h[2],1); b=[(i,(i+1)%5) for i in range(5)]; q=out(h[0],(0,0)); a.append((*q,0)); b.append((0,5)); q2=step(q,30); a.append((*q2,3)); b.append((5,6)); a.append((*out(h[3],(0,0)),2)); b.append((3,7)); return a,b
def M_chain():                                       # branched zigzag
    p=[(0,0)]
    for k in range(4): p.append(step(p[-1],-60 if k%2 else -120))
    a=[(*q,0) for q in p]; b=[(i,i+1) for i in range(4)]; a[2]=(*p[2],1); a.append((*step(p[1],180),3)); b.append((1,5)); a.append((*step(p[3],180),2)); b.append((3,6)); a.append((*step(p[2],0),0)); b.append((2,7)); return a,b
def M_star():
    a=[(0,0,1)]; b=[]
    for k in range(3): q=step((0,0),90+120*k); a.append((*q,0)); b.append((0,len(a)-1)); a.append((*step(q,90+120*k+60),2 if k==1 else 3 if k==2 else 0)); b.append((len(a)-2,len(a)-1))
    return a,b
def M_link():                                        # two rings on one bond, for tall jars
    h=ringpts(6,0,0,90); a=[(*p,0) for p in h]; b=[(i,(i+1)%6) for i in range(6)]; q=out(h[0],(0,0)); g=ringpts(5,q[0],q[1]+.8507,-90); a+=[(*p,0) for p in g]; b+=[(0,6)]+[(6+i,6+(i+1)%5) for i in range(5)]; a[3]=(*h[3],2); a[8]=(*g[2],1); a[2]=(*h[2],3); return a,b
def M_halicin():
    """the real map of halicin: two five-rings joined by one sulfur, NO2 on one end, NH2 on the other. Kinds: 0 C, 1 N, 2 O, 3 S"""
    a=[(0,0,3)]; b=[]
    for sg in (-1,1):
        d=-90+sg*52; cen=step((0,0),d,1.8507); ang=lambda k: d+180+sg*72*k        # C2, then S, C5, (C4 or N), N around the ring
        kinds=[0,3,0,0 if sg<0 else 1,1]; n=len(a)
        for k in range(5): a.append((*step(cen,ang(k),.8507),kinds[k]))
        b+=[(0,n)]+[(n+k,n+(k+1)%5) for k in range(5)]; e=step(cen,ang(2),1.8507); a.append((*e,1)); b.append((n+2,n+5)); m=len(a)-1
        if sg<0:
            for t in (-60,60): a.append((*step(e,ang(2)+t,.95),2)); b.append((m,len(a)-1))
    return a,b
def molecule(t,cx,cy,W,H,cols,stick,rot=0,rr=.36,ww=.2):
    """draws template t inside a W x H box centered on cx,cy"""
    a,b=t(); ca,sa=cos(rad(rot)),sin(rad(rot)); q=[(x*ca-y*sa,x*sa+y*ca,k) for x,y,k in a]; x0,x1=min(p[0] for p in q),max(p[0] for p in q); y0,y1=min(p[1] for p in q),max(p[1] for p in q)
    k=min(W/(x1-x0+2*rr),H/(y1-y0+2*rr)); X=lambda x: cx+(x-(x0+x1)/2)*k; Y=lambda y: cy+(y-(y0+y1)/2)*k
    d=''.join(f'M{f1(X(q[i][0]))} {f1(Y(q[i][1]))}L{f1(X(q[j][0]))} {f1(Y(q[j][1]))}' for i,j in b); s.path(d,stroke=stick,sw=f1(k*ww))
    for x,y,z in q: atom(X(x),Y(y),k*rr,cols[z%len(cols)])

# ------------------------------------------------------------------ jars
def outline(l,r,nl,nr,top,sh,rb,bot,kind):
    """glass outline: l, r = half widths to the left and right, nl, nr = half widths of the neck"""
    if kind=='round': return f'M{f1(-nl)} {f1(top)}C{f1(-l*1.36)} {f1(top+sh*.5)} {f1(-l*1.3)} {f1(bot)} {f1(-l*.5)} {f1(bot)}H{f1(r*.5)}C{f1(r*1.3)} {f1(bot)} {f1(r*1.36)} {f1(top+sh*.5)} {f1(nr)} {f1(top)}Z'
    if kind=='facet': return f'M{f1(-nl)} {f1(top)}L{f1(-l)} {f1(top+sh)}V{f1(bot-rb)}L{f1(-l+rb)} {f1(bot)}H{f1(r-rb)}L{f1(r)} {f1(bot-rb)}V{f1(top+sh)}L{f1(nr)} {f1(top)}Z'
    return f'M{f1(-nl)} {f1(top)}C{f1(-nl)} {f1(top+sh*.55)} {f1(-l)} {f1(top+sh*.3)} {f1(-l)} {f1(top+sh)}V{f1(bot-rb)}Q{f1(-l)} {f1(bot)} {f1(-l+rb)} {f1(bot)}H{f1(r-rb)}Q{f1(r)} {f1(bot)} {f1(r)} {f1(bot-rb)}V{f1(top+sh)}C{f1(r)} {f1(top+sh*.3)} {f1(nr)} {f1(top+sh*.55)} {f1(nr)} {f1(top)}Z'
SHAPE={'classic':(.74,.13,.17,.16),'round':(.50,.12,.20,.2),'square':(.62,.12,.10,.08),'slim':(.46,.10,.26,.14),'facet':(.60,.12,.14,.10)}      # neck width, lid height, shoulder height, corner radius
MC=['#fff3f8','#ffd75e','#ff7fb4','#7ff0e2']
def jar(x,y,w,h,col,kind='classic',lid='#ffd98a',mol=None,cols=MC,stick='#ffe3ee',rot=0,lit=0,sh=True,glass=None,side=None,box=(.76,.9),up=0):
    """x,y = middle of the foot. lit: -1 or 1 = golden light on the left or right side"""
    nw,lh,shd,rb=SHAPE[kind]; nw*=w; lh*=h; shd*=h; rb*=w; top=-h+lh; t=w*.045; dk=side or darken(col,.34); gl=glass or mix(col,'#ffffff',.5)
    with s.at(x,y):
        if sh: s.ellipse(w*.10,1,w*.54,w*.075,'#2a0630',opacity=.42)
        s.path(outline(w/2,w/2,nw/2,nw/2,top,shd,rb,0,kind),gl); s.path(outline(w/2-t,w/2-t,nw/2-t,nw/2-t,top+2,shd,rb*.8,-t*1.5,kind),dk); s.path(outline(w/2-t,w/2-t-w*.15,nw/2-t,nw/2-t-w*.09,top+2,shd,rb*.8,-t*1.5,kind),col)
        if glass: s.circle(-w*.04,-h*.40,w*.40,fade('#fffdf0',[(0,1),(.45,.75),(1,0)],f1(-w*.04),f1(-h*.40),f1(w*.40),0,radial=True))
        yl=top+shd*.9
        if mol: molecule(mol,-w*.015,(yl-t*1.5)/2+h*.01-up,w*box[0],(-t*1.5-yl)*box[1],cols,stick,rot)
        s.path(f'M{f1(-w*.5+t*2.5)} {f1(yl+h*.06)}V{f1(-rb-h*.18)}M{f1(-w*.5+t*2.5)} {f1(-rb-h*.09)}v{f1(h*.02)}' if kind!='round' else f'M{f1(-w*.44)} {f1(-h*.36)}C{f1(-w*.47)} {f1(-h*.52)} {f1(-w*.42)} {f1(-h*.66)} {f1(-w*.31)} {f1(-h*.74)}',stroke='#ffffff',sw=f1(w*.042),opacity=.75)
        if lit: q=w/2-t*.45; s.path(f'M{f1(lit*nw/2)} {f1(top+shd*.35)}C{f1(lit*nw*.52)} {f1(top+shd*.62)} {f1(lit*q)} {f1(top+shd*.42)} {f1(lit*q)} {f1(top+shd)}V{f1(-rb)}Q{f1(lit*q)} {f1(-rb*.4)} {f1(lit*(q-rb*.3))} {f1(-rb*.2)}',stroke='#ffe07a',sw=f1(t*.95))
        if lid=='cork': s.poly([(-nw*.46,-h),(nw*.46,-h),(nw*.38,top+6),(-nw*.38,top+6)],'#d9965a'); s.poly([(nw*.14,-h),(nw*.46,-h),(nw*.38,top+6),(nw*.12,top+6)],'#a9663a'); s.rect(-nw/2-3,top-5,nw+6,11,gl,r=5)
        elif lid=='ball': s.rect(-nw/2-3,top-7,nw+6,13,gl,r=6); s.circle(0,top-lh*.62,lh*.58,gl); s.circle(-lh*.18,top-lh*.8,lh*.16,'#ffffff')
        else:
            lw=nw*1.12; s.rect(-lw/2,-h,lw,lh+7,lid,r=min(9,lh*.3)); s.path(f'M{f1(lw*.2)} {f1(-h)}H{f1(lw/2-6)}a6 6 0 0 1 6 6V{f1(top+1)}a6 6 0 0 1 -6 6H{f1(lw*.2)}Z',darken(lid,.24)); s.path(f'M{f1(-lw/2+9)} {f1(-h+lh*.32)}H{f1(lw*.12)}',stroke=lighten(lid,.65),sw=f1(max(4,lh*.16)))

SC=['#ef2f63','#ff7f4d','#ffc93c','#9ad64c','#1fb890']                              # score colors, low to high
def gauge(x,y,r,v,sw,needle=INK):
    """half-round score gauge; v from 0 (low) to 1 (high)"""
    pt=lambda a,q: (x+q*cos(rad(a)),y+q*sin(rad(a)))
    for k,q in enumerate(SC):
        a,b=180+36*k+1.6,180+36*(k+1)-1.6; (x0,y0),(x1,y1)=pt(a,r),pt(b,r); s.path(f'M{f1(x0)} {f1(y0)}A{f1(r)} {f1(r)} 0 0 1 {f1(x1)} {f1(y1)}',stroke=q,sw=f1(sw),cap='butt')
    nx,ny=pt(180+180*v,r*.98); s.line(x,y,nx,ny,needle,f1(sw*.34)); s.circle(x,y,sw*.36,needle)
def tag(x,y,v,w=88,h=60,fill='#fff6ea'):
    s.rect(x-w/2+3,y-h/2+6,w,h,NIGHT,r=9,opacity=.35); s.rect(x-w/2,y-h/2,w,h,fill,r=9); gauge(x,y+h*.30,w*.32,v,w*.14)

# ================================================================== back wall, arch, endless shelves
ZB=2.3; YB=P(0,950,ZB)[1]
s.rect(980,-2,624,YB+4,s.grad('#c81a68','#f0508e'))
for k in range(8): s.rect(1010+k*82,-2,41,YB+4,'#ff86b4',opacity=.18)
AX,AY,AR=1268,352,186                                # arch: center, spring line, radius
def archd(g,foot=YB): return f'M{f1(AX-AR-g)} {f1(foot)}V{AY}A{AR+g} {AR+g} 0 0 1 {AX+AR+g} {AY}V{f1(foot)}Z'
s.path(archd(34),'#8f1450'); s.path(archd(28),GOLD); s.path(f'M{AX+AR} {f1(YB)}V{AY}A{AR} {AR} 0 0 0 {AX} {AY-AR}V{AY-AR-28}A{AR+28} {AR+28} 0 0 1 {AX+AR+28} {AY}V{f1(YB)}Z','#e08a1a')
for k in range(15):
    a=rad(180+180*k/14); x,y=AX+(AR+14)*cos(a),AY+(AR+14)*sin(a); s.circle(x,y,7.5,'#fff6d0')
for sg in (-1,1):
    for k in range(1,6): s.circle(AX+sg*(AR+14),AY+k*46,7.5,'#fff6d0')
cp=s.clip(f'<path d="{archd(0)}"/>'); s.raw(f'<g clip-path="{cp}">')
s.rect(AX-AR-2,AY-AR-2,2*AR+4,YB-AY+AR+6,s.grad('#1c0a45','#3a1478','#5b23a0'))
XL,XR=(AX-AR-VX)*ZB,(AX+AR-VX)*ZB                    # side walls of the corridor, measured from the vanishing point
W3=lambda X,Y,z: (VX+X/z,VY+Y/z)
s.poly([W3(XL,558,ZB),W3(XR,558,ZB),W3(XR,558,60),W3(XL,558,60)],'#ff7fb4'); s.poly([W3(XL+190,558,ZB),W3(XR-190,558,ZB),W3(XR-190,558,60),W3(XL+190,558,60)],'#ffb6d3')
def minijar(col):
    s.rect(-50,-128,100,128,mix(col,'#ffffff',.35),r=20); s.path('M-42 -100V-18a12 12 0 0 0 12 12H12V-118H-24a18 18 0 0 0 -18 18Z',col); s.rect(12,-118,30,112,darken(col,.35),r=12); s.rect(-42,-152,84,28,'#ffe3b0',r=8); s.rect(10,-152,32,28,'#d9a05a',r=8)
    s.path('M-20 -84L8 -58L-14 -34',stroke='#ffe9f2',sw=9); s.path('M-20 -84h.1M8 -58h.1M-14 -34h.1',stroke='#ffffff',sw=25)
MINI=[symbol(minijar,q) for q in ('#1fa39a','#3f63ea','#7a45d8','#e0357e','#2fae72','#f07a3a')]
LV=[548-172*k for k in range(8)]
for Y in LV:
    for X0,X1 in ((XL,XL+130),(XR,XR-130)): s.poly([W3(X0,Y,ZB*.98),W3(X1,Y,ZB*.98),W3(X1,Y,60),W3(X0,Y,60)],'#b52b8f' if Y>0 else '#5a1a7a'); a=W3(X1,Y,ZB*.98); b=W3(X1,Y,9); s.line(*a,*b,'#ff9ec4',3)
zs=[ZB*1.03*1.105**j for j in range(24)]
for j in range(len(zs)-1,-1,-1):
    z=zs[j]
    for i,Y in enumerate(LV):
        for sg,X in ((-1,XL+66),(1,XR-66)):
            x,y=W3(X,Y,z)
            if y>AY-AR-60: use(MINI[(i*5+j*3+(sg>0)*2+(j*i)%3)%6],x,y,1/z)
s.circle(VX,VY,150,fade('#fff3b0',[(0,1),(.18,.95),(.5,.35),(1,0)],VX,VY,150,0,radial=True))
s.raw('</g>')
# sign over the arch, and a no-germs badge on the wall
SX=1290; s.path(f'M{SX-160} -4V44M{SX+160} -4V44',stroke='#ffd98a',sw=6); s.rect(SX-214,41,440,84,NIGHT,r=20,opacity=.3); s.rect(SX-220,32,440,84,GOLD,r=20); s.rect(SX-212,40,424,68,INK,r=14); s.label(SX,74,'107 million more',size=50,color='#fff3c4',weight=800)
s.circle(1541,200,47,NIGHT,opacity=.25); s.circle(1537,194,46,'#fff6ea'); s.prop('microbe',1537,194,64); s.circle(1537,194,41,'none',stroke='#ef2f63',sw=11); s.line(1509,166,1565,222,'#ef2f63',11)

# floor tiles, light pink, running to the vanishing point
s.rect(-2,948,1604,54,'#ffb3d1'); s.poly([(1000,950),(1000,YB-1),(1602,YB-1),(1602,1002),(-2,1002),(-2,950)],s.grad('#ff8dbb','#ffc2da')); d=''
T=150
for j in range(14):
    z0,z1=.8+j*.115,.8+(j+1)*.115
    for i in range(-8,8):
        if (i+j)%2 or z0>ZB: continue
        q=[P(VX+i*T,950,z0),P(VX+(i+1)*T,950,z0),P(VX+(i+1)*T,950,min(z1,ZB)),P(VX+i*T,950,min(z1,ZB))]
        d+='M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in q)+'Z'
s.path(d,'#ff7fb4',opacity=.55)

# ================================================================== the tall shelf
ZS=1.2; XE=1030; B1,B2,B3=245,628,905; BH=52          # board tops at the front, board height
s.poly([(XE,-2),P(XE,-400,ZS),P(XE,950,ZS),(XE,950)],s.grad('#8a1a5a','#5c1050',angle=0))               # end panel
s.rect(-2,-2,XE+2,954,s.grad('#6a1258','#4c0d47'))
s.rect(-2,B2+BH,XE,B3-B2-BH,'#430a40'); s.rect(-2,B3+44,XE,4,INK)
GX,GY=366,470                                        # middle of the glow
gc=s.clip(f'<rect x="-2" y="{B1+BH}" width="{XE-22}" height="{B2-B1-BH}"/>'); s.raw(f'<g clip-path="{gc}">')
for q,col in ((430,'#841a5b'),(345,'#ab265c'),(268,'#db4a58'),(204,'#ff8a45'),(158,'#ffc545')): s.circle(GX,GY,q,col)
d=''
for k in range(22):
    a=rad(360*k/22+5); w=rad(4.2 if k%2 else 6.5); L=430 if k%2 else 520; d+=f'M{GX} {GY}L{f1(GX+L*cos(a-w))} {f1(GY+L*sin(a-w))}L{f1(GX+L*cos(a+w))} {f1(GY+L*sin(a+w))}Z'
s.path(d,'#ffb14a',opacity=.38); s.raw('</g>')
def board(y):
    """shelf board seen from above (below eye level) or from below"""
    if y>VY: s.poly([(-2,y),(XE,y),P(XE,y,ZS),(-2,P(0,y,ZS)[1])],s.grad('#a32262','#c8306f'))
    else: a=y+BH; s.poly([(-2,a),(XE,a),P(XE,a,ZS),(-2,P(0,a,ZS)[1])],'#350736')
def edge(y,h=BH): s.rect(-2,y,XE+2,h,'#ff4f93'); s.rect(-2,y,XE+2,9,'#ff9cc4'); s.rect(-2,y+h-9,XE+2,9,'#c4246a')
JC=['#168f97','#3a5be0','#7440cf','#d42a72','#1f9e6b','#2a86d8']
base=lambda y,z: P(0,y,z)[1]
def backjars(y,xs,hs,z=1.18):                        # darker jars waiting behind
    for i,x in enumerate(xs):
        w=118; h=hs[i%len(hs)]
        with s.at(x,base(y,z)): s.path(outline(w/2,w/2,w*.36,w*.36,-h*.87,h*.17,16,0,'classic'),'#571353'); s.rect(-w*.41,-h,w*.82,h*.15,'#741d62',r=6)
board(B1); board(B2); board(B3)
backjars(B1,(125,284,441,602,765,915),(196,210,186)); backjars(B3,(110,254,398,541,682,818,945),(122,130,116))
s.ellipse(GX,B2-16,310,18,'#ffb545',opacity=.75); s.ellipse(GX,B2-16,200,13,'#ffe58a',opacity=.9)

# top row (runs off the page)
y=base(B1,1.1)
for (x,w,h,col,kind,lid,m,rot) in ((44,146,226,JC[2],'classic','#7ff0e2',M_two,60),(204,140,206,JC[0],'round','ball',M_star,0),(362,138,232,JC[3],'square','cork',M_five,-20),(520,150,222,JC[1],'classic','#ffd98a',M_ring,20),(684,146,206,JC[4],'facet','#ff8fc0',M_chain,0),(846,146,230,JC[2],'square','#ffd98a',M_link,0),(984,120,210,JC[0],'classic','#ff8fc0',M_star,40)): jar(x,y,w,h,col,kind,lid,m,rot=rot,up=11,box=(.76,.82))
edge(B1); s.rect(-2,-2,XE+2,14,'#c4246a'); s.rect(-2,12,XE+2,6,INK,opacity=.5)
for x,v in ((684,.22),(846,.08),(984,.3)): tag(x,B1+24,v)
# bottom row
y=base(B3,1.1)
for (x,w,h,col,kind,lid,m,rot) in ((38,132,172,JC[1],'facet','#ffd98a',M_star,20),(182,132,160,JC[4],'round','ball',M_chain,0),(326,130,172,JC[0],'classic','#ff8fc0',M_two,90),(470,122,160,JC[3],'square','cork',M_star,60),(612,132,172,JC[2],'classic','#7ff0e2',M_five,40),(752,126,154,JC[5],'round','ball',M_star,30),(884,124,170,JC[4],'square','#ffd98a',M_ring,90),(1000,104,160,JC[3],'classic','#ffd98a',M_star,0)): jar(x,y,w,h,col,kind,lid,m,rot=rot,box=(.84,1.02) if kind=='round' else (.76,.9))
edge(B3,46)
for x,v in ((38,.2),(182,.05),(326,.36),(470,.12),(612,.27),(752,.16),(884,.1),(1000,.3)): tag(x,B3+20,v,80,52)
# middle row: ordinary neighbors, a gap where chosen jars stood, and the one that glows
y=base(B2,1.1)
jar(44,y,150,236,JC[0],'classic','#ff8fc0',M_ring,rot=-20,lit=1); jar(172,y,86,262,JC[2],'slim','#ffd98a',M_link,lit=1,box=(.80,.9))
jar(944,y,146,232,JC[3],'square','cork',M_two,rot=60)
for x in (604,712): s.ellipse(x,y-4,48,8,'#7a1450',opacity=.55)
edge(B2); tag(44,B2+24,.3)
s.rect(-2,-2,XE+2,954,fade('#2c0238',[(0,0),(.42,0),(1,.50)],GX,GY,800,0,radial=True))        # light falls off with distance

# ------------------------------------------------------------------ sign and glowing jar
s.rect(66,242,544,76,NIGHT,r=16,opacity=.35); s.poly([(332,300),(400,300),(366,334)],BLUE,BLUE,4); s.rect(58,230,544,78,BLUE,r=16); s.rect(66,238,528,62,'#3f5df0',r=11); s.path('M100 244C112 262 122 272 122 283a21 21 0 0 1 -42 0C80 272 90 262 100 244Z','#ff5a78'); s.path('M92 284a11 11 0 0 0 8 10',stroke='#ffd0da',sw=5); s.label(356,269,'Diabetes research',size=50,color='#ffffff',weight=800)
jar(GX,y,258,272,'#ffd040','classic',GOLD,glass='#fffbe0',side='#ffb02e')
LX,LY=566,524                                        # the beam: through the glass and behind the atoms, so that they stay crisp
s.poly([(LX,LY-19),(LX,LY+19),(484,592),(484,418)],fade('#e6fdff',[(0,.95),(1,.6)],LX,0,484,0)); s.poly([(484,418),(484,592),(262,584),(262,402)],fade('#ffffff',[(0,.6),(1,0)],484,0,290,0))
molecule(M_halicin,GX+3,503,220,172,['#5a1250','#3f5df0','#ef2f55','#12a796'],'#8a1d5e',ww=.22)
for x,y_,r in ((234,350,19),(512,362,15),(226,574,11),(522,586,17)): spark(x,y_,r)
s.rect(224,B2-12,302,86,NIGHT,r=14,opacity=.35); s.rect(218,B2-20,302,86,'#fff6ea',r=14); s.label(314,B2+23,'Halicin',size=50,color=INK,weight=800); gauge(458,B2+41,38,.93,16)

# ================================================================== the ladder and Chip
LAD,LADd='#ffcf70','#d98f2c'
def lad(y): t=(y+20)/1000; return 796-20*t,1002+20*t
s.ellipse(905,978,150,13,NIGHT,opacity=.25)
for y in range(40,960,85): a,b=lad(y); s.rect(a,y,b-a,18,LAD); s.rect(a,y+11,b-a,7,LADd)
for i in (0,1):
    a,b=lad(-10)[i],lad(972)[i]; s.poly([(a-11,-10),(a+11,-10),(b+11,972),(b-11,972)],LAD); s.poly([(a+3,-10),(a+11,-10),(b+11,972),(b+3,972)],LADd); s.circle(b,974,15,INK); s.circle(b,974,6,'#ffcf70')
CX,CY,CS,LEAN=868,502,266,-9; K=CS/200; COL=TEAL; ARM=darken(COL,.12)
loc=lambda x,y: (CX+K*(x*cos(rad(LEAN))-y*sin(rad(LEAN))),CY+K*(x*sin(rad(LEAN))+y*cos(rad(LEAN))))
SHOE='#ff5f8f'                                       # one shoe on the rung, one swinging
def shoe(x,y,rot,d=1):
    with s.at(x,y,K,rot,flip=d<0): s.path('M-20 12a24 22 0 0 1 48 0Z',SHOE); s.rect(-22,9,52,8,darken(SHOE,.3),r=4)
a=loc(38,94); s.path(f'M{f1(a[0])} {f1(a[1])}Q{f1(a[0]+16)} {f1(a[1]+40)} {f1(a[0]+2)} {f1(702)}',stroke=ARM,sw=17*K); shoe(a[0]+2,698,0)
a=loc(-36,94); s.path(f'M{f1(a[0])} {f1(a[1])}Q{f1(a[0]-6)} {f1(a[1]+44)} {f1(a[0]-52)} {f1(a[1]+62)}',stroke=ARM,sw=17*K); shoe(a[0]-58,a[1]+62,28,-1)
n=len(s.out); s.chip(CX,CY,CS,pose='stand',mood='joy',color=COL,shadow=False,rotate=LEAN,arms=False,look=(-6,2)); s.out[n+1:n+7]=[]
with s.at(CX,CY,K,LEAN):                             # shop assistant's cap, bill toward us
    s.path('M-76 -92C-80 -150 -46 -172 0 -172C46 -172 80 -150 76 -92Z','#fff6ea'); s.path('M20 -170C58 -162 80 -142 76 -92H38C44 -124 40 -150 20 -170Z','#e0cfe8'); s.path('M-62 -118C-60 -138 -50 -150 -36 -156',stroke='#ffffff',sw=7); s.circle(0,-172,8,'#ff4f93')
    s.circle(0,-134,23,BLUE); s.path('M-9 -140L8 -136L0 -122',stroke='#ffffff',sw=4.5); s.path('M-9 -140h.1M8 -136h.1M0 -122h.1',stroke='#ffffff',sw=12)
    s.path('M-86 -92C-62 -120 62 -120 86 -92C70 -64 -70 -64 -86 -92Z','#c4246a'); s.path('M-86 -92C-62 -120 62 -120 86 -92C68 -76 -68 -76 -86 -92Z','#ff4f93'); s.path('M-58 -98Q-30 -106 4 -106',stroke='#ffa3c8',sw=5)
hx,hy=lad(400)[1],400; a=loc(96,18); s.arm(*a,a[0]+66,a[1]-20,hx,hy,CS,COL); s.glove(hx,hy,CS)          # right hand on the rail
# scanner with the score dial
gx,gy=676,606
s.poly([(650,540),(690,536),(704,640),(662,648)],'#2c3fb8'); s.poly([(650,540),(676,537),(690,642),(662,648)],BLUE)
s.path('M572 492H700a22 22 0 0 1 22 22v14a30 30 0 0 1 -30 30H572Z',BLUE); s.path('M572 536H721a30 30 0 0 1 -29 22H572Z','#2c3fb8'); s.path('M590 503H690',stroke=lighten(BLUE,.6),sw=7)
s.rect(556,486,24,78,'#fff6ea',r=9); s.rect(569,486,11,78,'#d8c6e0',r=5); s.ellipse(557,LY,9,27,'#8ff3ff'); s.ellipse(555,LY-8,4,9,'#ffffff')
DX,DY,DR=636,414,84
s.circle(DX+6,DY+11,DR+9,NIGHT,opacity=.35); s.circle(DX,DY,DR+9,INK); s.circle(DX,DY,DR,'#fff6ea'); s.path(f'M{f1(DX+DR*.72)} {f1(DY-DR*.69)}A{DR} {DR} 0 0 1 {f1(DX-DR*.72)} {f1(DY+DR*.69)}A{f1(DR*1.35)} {f1(DR*1.35)} 0 0 0 {f1(DX+DR*.72)} {f1(DY-DR*.69)}Z','#ffe2cf')
gauge(DX,DY+8,58,.93,24); s.label(DX,DY+46,'Score',size=40,color=INK,weight=800)
a=loc(-96,18); s.arm(*a,a[0]-34,a[1]+70,gx,gy,CS,COL); s.glove(gx,gy,CS)

# ================================================================== the scientist
SK,SKd='#8f573a','#6e3f2b'; HAIR,HAIRl='#241031','#4a2a5c'; GLV,GLVd='#c79bff','#8d5bdc'; COAT,COATd,COATe='#ffffff','#ddd3ee','#bfaedd'
with s.at(1490,402):
    for x,y,q in ((0,-52,78),(-58,-34,46),(58,-34,46),(-66,14,34),(66,14,34),(-30,-98,40),(34,-96,40)): s.circle(x,y,q,HAIR)
    s.path('M-66 -76a70 70 0 0 1 34 -40',stroke=HAIRl,sw=9)
    s.path('M-36 96C-84 104 -112 114 -120 150L-134 300H160L126 160C118 118 84 106 36 96Z',COAT); s.path('M36 96C84 106 118 118 126 160L160 300H40C66 230 70 160 36 96Z',COATd)
    s.poly([(-36,94),(36,94),(4,206)],TEAL); s.poly([(6,94),(36,94),(4,206)],darken(TEAL,.2)); s.rect(-21,52,42,54,SKd,r=14); s.path('M-21 98Q0 120 21 98Z',SKd)
    s.path('M-38 90L-66 126L-36 140L4 214L-30 108Z','#efe6f8'); s.path('M38 90L66 126L36 140L4 214L30 108Z',COATe)
    s.ellipse(-62,6,13,18,SK); s.ellipse(62,6,13,18,SKd); s.ellipse(0,0,62,72,SK); s.path('M46 -48A62 72 0 0 1 14 70A90 90 0 0 0 46 -48Z',SKd)
    s.path('M-60 -14C-58 -66 -20 -78 6 -76C44 -74 62 -48 60 -10C52 -40 34 -52 10 -54C-20 -56 -46 -44 -60 -14Z',HAIR)
    s.path('M-38 -33q12 -9 24 -3M4 -37q14 -6 26 4',stroke=HAIR,sw=6)
    s.rect(-58,-24,106,46,'#7fb9c6',r=21)
    for x in (-31,15): s.ellipse(x,-1,13.5,15.5,'#ffffff'); s.circle(x-4,4,8,NIGHT); s.circle(x-6.5,1,2.8,'#ffffff')
    s.rect(-58,-24,106,46,'none',r=21,stroke=GOLD,sw=8); s.path('M48 -4L63 -8M-58 -4L-63 -6',stroke=GOLD,sw=9); s.path('M-47 6L-37 -14',stroke='#ffffff',sw=5,opacity=.8)
    s.path('M-14 26q-8 9 4 11',stroke=SKd,sw=5); s.path('M-34 43Q-10 51 14 39Q8 63 -12 63Q-28 61 -34 43Z','#7a1f4a'); s.path('M-30 45Q-10 52 11 42L9 48Q-10 57 -27 51Z','#ffffff'); s.ellipse(-45,32,9,6,'#d9704f',opacity=.6); s.ellipse(36,32,9,6,'#d9704f',opacity=.6)
s.path('M1398 524C1376 540 1370 584 1370 640H1420C1416 600 1418 570 1430 540Z',COAT); s.path('M1430 540C1420 566 1414 600 1420 640H1432C1428 600 1430 570 1438 548Z',COATe); s.circle(1420,606,27,GLV); s.path('M1444 596A27 27 0 0 1 1412 632A34 34 0 0 0 1444 596Z',GLVd)

# ================================================================== checkout counter
CL,CT=1064,706; zc=.93; zb=1.22
back=lambda x: (VX+(x-VX)*zc/zb,VY+(CT-VY)*zc/zb)
s.poly([(CL-8,985),(1602,985),(1602,1002),(CL-22,1002)],NIGHT,opacity=.22)
s.poly([(CL,CT),back(CL),(1602,back(0)[1]),(1602,CT)],s.grad('#a7b6ff','#c3cdff'))
s.poly([(CL+4,CT),back(CL+4),back(1304),(1304,CT)],'#3a1460')                                              # belt, with chevrons that run toward the lab
for k in range(5):
    q=lambda u,v: tuple(p0+(p1-p0)*v for p0,p1 in zip((CL+24+k*46+u,CT),back(CL+24+k*46+u))); s.path('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in (q(0,.1),q(20,.5),q(0,.9))),stroke='#8a5bd0',sw=7)
s.rect(CL,CT,1602-CL,282,s.grad('#5b7bff','#3a51d6')); s.rect(CL,CT,1602-CL,18,'#dfe6ff'); s.rect(CL,CT+18,1602-CL,9,'#2c3fb8'); s.rect(CL,CT-2,246,42,'#3a1460',r=17); s.rect(CL+14,CT+4,218,6,'#7d4fb8',r=3)
for x in (1170,1279,1292): s.path(f'M{x} {CT+13}l9 10l-9 10',stroke='#ffd75e',sw=6)
s.rect(CL,962,1602-CL,26,'#2c3fb8')
s.rect(1124,772,440,122,NIGHT,r=24,opacity=.3); s.rect(1116,762,440,122,'#fff6ea',r=24); s.rect(1124,770,424,106,TEAL,r=18); s.label(1384,824,'Lab test',size=74,color=INK,weight=900)
s.path('M1172 784H1204V804L1226 850Q1230 862 1216 862H1160Q1146 862 1150 850L1172 804Z','#eafffb'); s.path('M1163 822H1213L1226 850Q1230 862 1216 862H1160Q1146 862 1150 850Z','#ef2f63'); s.rect(1165,778,46,10,INK,r=5); s.circle(1178,846,6,'#ffd0da'); s.circle(1196,835,4.5,'#ffd0da')
for k in range(12): x=1090+k*46; q=[GOLD,'#ff8fc0',TEAL,'#b8a2ff','#9ad64c'][k%5]; s.rect(x-9,908,18,60,'#eaf0ff',r=9); s.path(f'M{x-9} 930H{x+9}V959a9 9 0 0 1 -18 0Z',q); s.rect(x-12,903,24,9,'#ffffff',r=4)
s.rect(CL,936,1602-CL,14,'#a9baff')
y=VY+(CT-VY)*zc/1.06                                 # chosen jars on the belt
jar(1122,y,106,142,JC[4],'classic','#ffd98a',M_star,rot=10); jar(1230,y,106,142,JC[2],'facet','#ff8fc0',M_five,rot=40)
for x in (1122,1230): tag(x,CT+12,.9,82,52)

# ------------------------------------------------------------------ germs, dishes, dropper
def germs(cx,cy,rx,ry,r0,n,L,sw,col,seed,gap):
    """rod-shaped germs over a dish, none closer to its middle than r0 (share of the radius)"""
    q=random.Random(seed); P_=[]; d=''
    for _ in range(6000):
        a,r=q.uniform(0,2*math.pi),math.sqrt(q.uniform(r0*r0,1)); x,y=r*cos(a),r*sin(a)
        if all(math.hypot((x-u)*rx,(y-v)*rx)>gap for u,v in P_): P_.append((x,y)); t=q.uniform(0,math.pi); X,Y=cx+x*rx,cy+y*ry; d+=f'M{f1(X-L*cos(t))} {f1(Y-L*sin(t)*ry/rx)}L{f1(X+L*cos(t))} {f1(Y+L*sin(t)*ry/rx)}'
        if len(P_)>=n: break
    s.path(d,stroke=col,sw=sw)
def flat(x,y,ok):
    s.ellipse(x+5,y+7,55,20,'#3a51d6',opacity=.45); s.ellipse(x,y+4,55,20,'#8fd9e6'); s.ellipse(x,y,55,20,'#d5fbff'); s.ellipse(x,y,47,15,'#4a2fa8'); germs(x,y,42,12,.62 if ok else 0,40,3.5,4.8,'#b6f04a',3,9)
    X,Y=x+48,y-12; s.circle(X,Y,16,'#1fb890' if ok else '#ef2f63'); s.path(f'M{X-7} {Y}l5 6l9 -11' if ok else f'M{X-6} {Y-6}l12 12M{X+6} {Y-6}l-12 12',stroke='#ffffff',sw=5)
flat(1452,678,False)
DXX,DYY=1352,558; AG,AGl,GERM='#4a2fa8','#8f78f0','#b6f04a'
s.ellipse(DXX+7,DYY+10,83,77,NIGHT,opacity=.3); s.ellipse(DXX,DYY+4,83,77,'#8fd9e6'); s.ellipse(DXX,DYY,83,77,'#dcfcff'); s.ellipse(DXX,DYY,71,65,AG); s.ellipse(DXX,DYY,39,36,AGl); germs(DXX,DYY,65,59,.62,90,5,6.6,GERM,9,10.8)
s.ellipse(DXX,DYY+2,13,12,'#d98200'); s.ellipse(DXX,DYY,13,12,'#ffc22e'); s.ellipse(DXX-4,DYY-4,4,3,'#fff3b0'); s.path(f'M{DXX-76} {DYY-22}A77 71 0 0 1 {DXX-34} {DYY-66}',stroke='#ffffff',sw=7)
s.path('M1427 612L1405 581',stroke=GLVd,sw=23); s.path('M1425 610L1404 581',stroke=GLV,sw=18)                 # thumb over the rim
# other arm: elbow on the counter, dropper in the fist
s.ellipse(1592,672,52,10,'#3a51d6',opacity=.4)
s.path('M1556 508C1610 520 1640 580 1632 645C1626 678 1590 678 1566 656L1520 602L1550 550L1586 586C1584 556 1572 528 1556 508Z',COAT); s.path('M1632 645C1626 678 1590 678 1566 656L1520 602L1528 588L1582 643C1602 654 1622 640 1628 604Q1634 622 1632 645Z',COATd)
s.path('M1500 566L1530 574',stroke=GLV,sw=36); s.path('M1523 603L1553 552',stroke=COATe,sw=13,cap='butt')
with s.at(1365,556,1,-5):
    s.poly([(0,0),(24,-5),(24,5)],'#eefcff'); s.rect(22,-7,100,14,'#d5f6ff',r=5); s.rect(22,1,100,6,'#8fd3e6',r=3); s.rect(24,-3.5,40,7,'#ffb02e',r=3); s.rect(140,-11,14,22,INK,r=4); s.path('M152 -10C162 -21 194 -21 208 -8Q215 0 208 8C194 21 162 21 152 10Z','#ff4f7e'); s.path('M152 2H212Q212 6 208 8C194 21 162 21 152 10Z','#c4246a')
    s.rect(100,-2,52,36,GLV,r=15); s.path('M126 20L96 9',stroke=GLVd,sw=16); s.path('M127 18L97 7',stroke=GLV,sw=13)
    for k in range(4): s.rect(103+k*12.4,-17,12.6,35,GLV,r=6.2)
    s.path('M115.6 -11V13M128 -11V13M140.4 -11V13',stroke=GLVd,sw=2.8)
s.save('/home/user/sky-book/art/mit-barzilay-1.svg')
