import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('carnegie-mellon-watanabe-1','teal-pink',title='One big gear instead of many small ones',
  desc='In a clockmaker\'s shop, a child calls into the brass horn of a big round machine. Its open case holds one huge golden gear with a net of dots and lines inside, a neural network. Chip, a small computer chip, stands on an old dictionary and turns the gear with a wrench. A strip of paper comes out that says: what time is it? On a shelf stands the old machine, crammed with many small gears.')
c=s.c; INK=c.ink; cos,sin,rad,pi=math.cos,math.sin,math.radians,math.pi
GOLD,GOLD2,GOLD3,GOLDL='#ffb71f','#d98a0f','#9c5a0b','#ffe28a'
ROSE,ROSE2,ROSE3='#ef5f92','#c43a72','#7d2256'
WALL='#1b979b'

# ================================================================== helpers
def P(cx,cy,r,a,ry=None): return (cx+r*cos(rad(a)),cy+(ry if ry is not None else r)*sin(rad(a)))
def smooth(Q,closed=False,k=1/6):
    """a soft curve through the points"""
    n=len(Q); d=f'M{f1(Q[0][0])} {f1(Q[0][1])}'
    for i in range(n if closed else n-1):
        a=Q[(i-1)%n] if closed or i>0 else Q[0]; p=Q[i]; q=Q[(i+1)%n]; b=Q[(i+2)%n] if closed or i+2<n else Q[-1]
        d+=f'C{f1(p[0]+(q[0]-a[0])*k)} {f1(p[1]+(q[1]-a[1])*k)} {f1(q[0]-(b[0]-p[0])*k)} {f1(q[1]-(b[1]-p[1])*k)} {f1(q[0])} {f1(q[1])}'
    return d+('Z' if closed else '')
def fadeR(col,o0,mid=.5):
    """radial glow that fades to nothing"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def fadeL(col,o0,o1,x1=0,y1=0,x2=0,y2=1):
    i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def star4(x,y,z,col='#ffffff',op=None):
    e=z*.24; s.path(f'M{f1(x)} {f1(y-z)}L{f1(x+e)} {f1(y-e)}L{f1(x+z)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+z)}L{f1(x-e)} {f1(y+e)}L{f1(x-z)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',col,opacity=op)
def arc(cx,cy,r,a0,a1,col,sw,op=None):
    (x0,y0),(x1,y1)=P(cx,cy,r,a0),P(cx,cy,r,a1); s.path(f'M{f1(x0)} {f1(y0)}A{f1(r)} {f1(r)} 0 {1 if abs(a1-a0)>180 else 0} {1 if a1>a0 else 0} {f1(x1)} {f1(y1)}',stroke=col,sw=sw,opacity=op)
def cogline(r,n,root=.85,rot=0,cx=0,cy=0):
    """outline of a gear with n teeth"""
    st=360/n; q=[]
    for t in range(n):
        for f,m in ((-.29,root),(-.17,1),(.17,1),(.29,root)): q.append(P(cx,cy,r*m,rot+(t+f)*st))
    return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in q)+'Z'
def disc(cx,cy,r): return f'M{f1(cx-r)} {f1(cy)}a{f1(r)} {f1(r)} 0 1 0 {f1(2*r)} 0a{f1(r)} {f1(r)} 0 1 0 {f1(-2*r)} 0Z'
def eo(d,fill,stroke=None,sw=0,op=None): s.raw(f'<path d="{d}" fill="{fill}" fill-rule="evenodd"'+(f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else '')+(f' opacity="{op}"' if op else '')+'/>')

# ================================================================== wall
s.rect(-2,-2,1604,760,s.grad('#05626f','#0f8089','#1f9c9e','#3ab8ae'))
s.defs.append('<g id="cw1fl"><path d="M0 -15C6 -8 6 -5 0 -2C-6 -5 -6 -8 0 -15ZM0 15C6 8 6 5 0 2C-6 5 -6 8 0 15ZM-15 0C-8 6 -5 6 -2 0C-5 -6 -8 -6 -15 0ZM15 0C8 6 5 6 2 0C5 -6 8 -6 15 0Z"/><circle cx="0" cy="-33" r="2.6"/></g>')
s.raw('<g fill="#7df0dd" opacity=".17">'+''.join(f'<use href="#cw1fl" x="{i*66+(33 if j%2 else 0)}" y="{18+j*56}"/>' for j in range(13) for i in range(25))+'</g>')
s.ellipse(850,400,640,560,fadeR('#a6fff0',.50,.62))

# ================================================================== wall clocks, each with its own idea of the time
FAR=lambda q,t=.16: mix(q,WALL,t)
def dial(x,y,r,h,m,face='#fff6e4',ink='#2b2150',rim=None,hands=None):
    if rim: s.circle(x+r*.07,y+r*.10,r*1.24,FAR('#053f49',.05),opacity=.45); s.circle(x,y,r*1.22,rim); arc(x,y,r*1.12,185,285,lighten(rim,.45),r*.07)
    s.circle(x,y,r,face); s.path(f'M{f1(x+r*.5)} {f1(y-r*.866)}A{f1(r)} {f1(r)} 0 0 1 {f1(x-r*.6)} {f1(y+r*.8)}A{f1(r*1.25)} {f1(r*1.25)} 0 0 0 {f1(x+r*.5)} {f1(y-r*.866)}Z',darken(face,.13))
    for k in range(12): (a,b),(e,f)=P(x,y,r*(.74 if k%3 else .66),k*30),P(x,y,r*.86,k*30); s.line(a,b,e,f,ink,r*(.05 if k%3 else .09))
    hq=hands or ink; a=-90+30*(h+m/60); b=-90+6*m; p,q=P(x,y,r*.46,a),P(x,y,r*.70,b); s.line(x,y,*p,hq,r*.13); s.line(x,y,*q,hq,r*.085); s.circle(x,y,r*.10,c.d)
def shadow(d,x,y): s.raw(f'<g transform="translate({x} {y})" opacity=".34">'); s.path(d,'#04414c'); s.raw('</g>')
def cuckoo(x,y,k):
    with s.at(x,y,k):
        roof='M-104 -34L0 -128L104 -34L88 -14L0 -92L-88 -14Z'; body='M-72 -40L0 -100L72 -40V84Q0 110 -72 84Z'; w,wd,l=FAR('#c9713f'),FAR('#97482f'),FAR('#e79a5c')
        shadow(body+roof,10,14)
        for q,z,hh in ((-30,0,0),(30,34,0)):                       # chains and pine-cone weights
            s.line(q,80,q,150+z,FAR('#ffd977'),4); s.path(f'M{q} {146+z}C{q+22} {152+z} {q+18} {188+z} {q} {200+z}C{q-18} {188+z} {q-22} {152+z} {q} {146+z}Z',FAR('#8a4a2c')); s.path(f'M{q-12} {160+z}L{q+10} {168+z}M{q-13} {172+z}L{q+9} {181+z}',stroke=FAR('#c9713f'),sw=4)
        s.path(body,w); s.path('M0 -100L72 -40V84Q52 92 30 96C44 40 40 -40 0 -100Z',wd)
        s.path('M-30 -44Q0 -84 30 -44V-14H-30Z',FAR('#3a1f3c')); s.line(-8,-24,40,-30,FAR('#ffd977'),6)
        s.path(roof,l); s.path('M0 -128L104 -34L88 -14L0 -92Z',w)
        for a,b,r in ((-62,-66,-42),(62,-66,42),(-34,-96,-42),(34,-96,42)):
            with s.at(a,b,1,r): s.path('M-26 4C-16 -18 16 -18 26 4C12 12 -12 12 -26 4Z',FAR('#4fc98f')); s.line(-18,2,18,2,FAR('#219b74'),3)
        dial(0,42,36,10,8,rim=l)
        s.line(-6,-20,52,-34,FAR('#ffd977'),6)
        with s.at(66,-40,1.25): s.path('M-24 0C-26 -22 6 -30 14 -11C16 12 -16 20 -24 0Z',FAR(c.d,.06)); s.path('M-24 0L-38 -8L-34 6Z',FAR('#c22f55')); s.path('M13 -14L33 -6L13 1Z',FAR(GOLD,.05)); s.circle(4,-10,4,NIGHT); s.path('M-15 -1Q-7 12 5 4',stroke=FAR('#c22f55'),sw=5)
def sunburst(x,y,r,h,m):
    d=''
    for k in range(24): (a,b),(e,f),(g,i)=P(x,y,r*.60,k*15-5),P(x,y,r*(1.0 if k%2 else 1.32),k*15),P(x,y,r*.60,k*15+5); d+=f'M{f1(a)} {f1(b)}L{f1(e)} {f1(f)}L{f1(g)} {f1(i)}Z'
    shadow(d,7,10); s.path(d,FAR(GOLD)); 
    d2=''
    for k in range(24): (a,b),(e,f),(g,i)=P(x,y,r*.60,k*15),P(x,y,r*(1.0 if k%2 else 1.32),k*15),P(x,y,r*.60,k*15+5); d2+=f'M{f1(a)} {f1(b)}L{f1(e)} {f1(f)}L{f1(g)} {f1(i)}Z'
    s.path(d2,FAR(GOLD2)); dial(x,y,r*.54,h,m,rim=FAR('#ffcf55'))
def regulator(x,y,k,h,m,col='#4b5cf0'):
    q,dk,l=FAR(col),FAR(darken(col,.35)),FAR(lighten(col,.35)); body='M-58 -100Q0 -160 58 -100V150H-58Z'
    with s.at(x,y,k):
        shadow(body,10,14); s.path('M0 -172L26 -112H-26Z',l); s.path('M0 -172L26 -112H6Z',dk); s.circle(0,-172,6,FAR(GOLD)); s.path(body,q); s.path('M58 -100V150H36V-116Z',dk); s.path('M-58 150H58L40 176H-40Z',dk); s.rect(-66,142,132,14,l,r=5)
        s.rect(-40,-22,80,152,FAR('#16244f'),r=8); s.line(0,-22,-17,84,FAR('#ffd977'),6); s.circle(-18,92,19,FAR(GOLD)); s.circle(-23,87,6,FAR(GOLDL)); s.path('M22 -14V118',stroke=FAR('#5f7be8'),sw=6); dial(0,-68,40,h,m,rim=FAR('#ffcf55'))
def owl(x,y,k,h,m):
    b,bd,bl=FAR('#ff8fb0'),FAR('#d9567f'),FAR('#ffc6d9'); body='M-62 -72L-74 -122L-36 -98Q0 -110 36 -98L74 -122L62 -72C82 -20 78 72 0 88C-78 72 -82 -20 -62 -72Z'
    with s.at(x,y,k):
        shadow(body,9,12); s.path(body,b); s.path('M74 -122L62 -72C82 -20 78 72 0 88C44 58 62 -20 36 -98Z',bd)
        for sx in (-1,1): s.circle(sx*27,-58,25,FAR('#fff6e4')); s.circle(sx*27+6,-54,12,NIGHT); s.circle(sx*27+2,-59,4.5,'#ffffff')
        s.path('M0 -48L11 -32L0 -20L-11 -32Z',FAR(GOLD)); s.path('M-18 86v18M-32 84v14M18 86v18M32 84v14',stroke=FAR(GOLD),sw=8); dial(0,28,38,h,m,rim=bl)
cuckoo(128,150,1.0); sunburst(342,122,78,4,50); regulator(520,186,.98,7,22); owl(1138,98,.74,1,35)

# ================================================================== the listening machine: one shape for the new and the old one
HB=(-450,78)                                             # centre of the horn's mouth, seen from the middle of the case
def horn(lines=True):
    """a brass gramophone horn; both machines have the very same one"""
    x,y=HB; g,gd,gl=GOLD,GOLD2,GOLDL
    s.path(f'M{x} {y-132}C{x+52} {y-104} {x+88} {y-34} {x+168} {y-18}V{y+42}C{x+88} {y+52} {x+52} {y+112} {x} {y+136}Z',s.grad('#ffd45e','#ffb71f','#c67a10'))
    s.path(f'M{x} {y+136}C{x+52} {y+112} {x+88} {y+52} {x+168} {y+42}V{y+30}C{x+92} {y+34} {x+60} {y+70} {x+38} {y+92}Z',GOLD3)
    for a in (-40,-20,0,20,38):
        p=P(x,y,52,a,142); s.path(f'M{f1(p[0])} {f1(p[1])}Q{x+76} {f1(y+10+(p[1]-y)*.36)} {x+168} {f1(y+12+(p[1]-y)*.17)}',stroke=gd,sw=5.5)
    s.path(f'M{x+50} {y-92}C{x+74} {y-50} {x+104} {y-26} {x+150} {y-13}',stroke='#fff0c0',sw=7)
    s.rect(x+150,y-26,26,78,GOLD3,r=8); s.rect(x+150,y-26,18,78,gl,r=8)
    rim=[P(x,y,(54 if k%2 else 47),k*15,(150 if k%2 else 137)) for k in range(24)]
    s.path(smooth([(a+7,b+5) for a,b in rim],True),GOLD3); s.path(smooth(rim,True),s.grad('#fff0b8','#ffc83d','#e79a16'))
    s.ellipse(x+1,y,39,125,s.rgrad('#3a1236','#7d2256','#c9437b','#e76a97',cx=.72,cy=.5,r=.62))
    for a in (-120,-90,-62,-150,150,120,90,62): p=P(x+1,y,37,a,121); s.path(f'M{f1(p[0])} {f1(p[1])}Q{f1((p[0]+x+16)/2+4)} {f1((p[1]+y)/2)} {x+17} {f1(y+(p[1]-y)*.10)}',stroke='#a83468',sw=4)
def case(q,qd,qdd,ql,gold=True):
    """the round case on its foot; q, qd, qdd, ql: base colour, shade, deep shade, light"""
    G,G2,GL=(GOLD,GOLD2,GOLDL) if gold else ('#d9b36a','#a97f3c','#f3dba6')
    # handle and top
    s.path('M-62 -306C-66 -372 66 -372 62 -306',stroke=G2,sw=24); s.path('M-62 -308C-66 -372 66 -372 62 -308',stroke=G,sw=16); s.path('M-56 -326C-44 -352 -20 -358 4 -358',stroke=GL,sw=5); s.rect(-84,-322,48,26,G2,r=8); s.rect(36,-322,48,26,G2,r=8)
    # pedestal
    ped='M-222 214C-226 282 -262 312 -322 326H322C262 312 226 282 222 214Z'; s.path(ped,s.grad(qd,qdd)); 
    for sx in (-1,1):
        s.path(f'M{sx*214} 300C{sx*240} 300 {sx*250} 268 {sx*226} 262C{sx*206} 260 {sx*204} 286 {sx*222} 285',stroke=G,sw=7); s.path(f'M{sx*214} 300C{sx*170} 306 {sx*140} 314 {sx*96} 314',stroke=G,sw=7)
    # drum: side, front ring
    s.circle(26,12,320,qdd); s.circle(0,0,320,s.grad(ql,q,qd,angle=52)); arc(0,0,307,186,262,lighten(ql,.45),8); s.circle(0,0,284,qdd)
    for k in range(12): x,y=P(0,0,301,k*30); s.circle(x+2,y+3,10,qdd); s.circle(x,y,10,G); s.circle(x-3,y-3,3.6,GL)
    s.circle(2,3,281,G2); s.circle(0,0,280,G); arc(0,0,278,190,290,GL,5); s.circle(0,0,271,G2); s.circle(0,0,267,s.rgrad('#4356d8','#2b3399','#1a1d5c','#14164a',cx=.5,cy=.5,r=.56))
def foot(q,qd,qdd,ql,gold=True):
    G,G2,GL=(GOLD,GOLD2,GOLDL) if gold else ('#d9b36a','#a97f3c','#f3dba6')
    for x in (-286,286): s.circle(x+3,452,22,G2); s.circle(x,449,20,G); s.circle(x-6,443,6,GL)
    s.poly([(334,330),(362,318),(362,430),(334,446)],qdd); s.rect(-334,328,668,118,s.grad(q,qd),r=4); s.poly([(-346,328),(-318,312),(374,312),(346,328)],ql); s.poly([(346,328),(374,312),(374,328),(346,346)],qdd)
    s.rect(-346,326,692,20,ql,r=5); s.rect(-346,340,692,7,G2); s.rect(-350,424,700,28,qdd,r=6); s.rect(-350,424,700,8,G,r=4); s.poly([(350,424),(376,412),(376,438),(350,452)],darken(qdd,.3))

# ================================================================== the one big gear, whose spokes are a net
def biggear():
    R,n=258,30; out=cogline(R,n,.875,3); hole=disc(0,0,178)
    q=s.clip(f'<path d="{disc(0,0,267)}"/>'); s.raw(f'<g clip-path="{q}"><g transform="translate(12 20)">'); eo(out+hole,'#101238','#101238',8); s.raw('</g></g>')
    s.raw('<g transform="translate(6 10)">'); eo(out+hole,GOLD3,GOLD3,8); s.raw('</g>')
    N1=[P(0,0,82,k*360/7-90) for k in range(7)]; N2=[P(0,0,141,k*360/14-90) for k in range(14)]; N3=[P(0,0,190,k*360/28-90) for k in range(28)]
    L=[((0,0),p) for p in N1]+[(N1[i],N2[(2*i+j)%14]) for i in range(7) for j in (-2,-1,0,1,2)]+[(N2[i],N3[(2*i+j)%28]) for i in range(14) for j in (-2,0,2)]
    d=''.join(f'M{f1(a)} {f1(b)}L{f1(e)} {f1(f)}' for (a,b),(e,f) in L)
    s.raw('<g transform="translate(3 6)">'); s.path(d,stroke='#8a4d10',sw=7); s.raw('</g>'); s.path(d,stroke='#ffcf5c',sw=6)
    eo(out+hole,s.grad('#ffe68f','#ffc234','#ffb71f','#f39c12',angle=52),'#ffbe2b',5)
    s.circle(0,0,218,'none',stroke='#e8960f',sw=5); s.circle(-1,-2,218,'none',stroke='#ffe9a6',sw=2.5); s.circle(0,0,181,'none',stroke='#ffe59a',sw=7); s.circle(0,1,176,'none',stroke=GOLD3,sw=4)
    arc(0,0,204,195,268,'#fff6d6',9); arc(0,0,204,278,287,'#fff6d6',9)
    col=lambda x: mix('#ff5c93','#fff6e4',max(0,min(1,(x+150)/300)))
    def node(x,y,r):
        q=col(x); s.circle(x+2,y+5,r+1,'#7a3a12'); s.circle(x,y,r,q); s.path(f'M{f1(x+r*.5)} {f1(y-r*.866)}A{r} {r} 0 0 1 {f1(x-r*.6)} {f1(y+r*.8)}A{f1(r*1.25)} {f1(r*1.25)} 0 0 0 {f1(x+r*.5)} {f1(y-r*.866)}Z',darken(q,.2)); s.circle(x-r*.35,y-r*.38,r*.26,'#ffffff')
    for x,y in N2: node(x,y,18)
    for x,y in N1: node(x,y,22)
    s.circle(3,7,50,'#8a4d10'); s.circle(0,0,48,s.grad('#ffe68f','#ffb71f',angle=52)); s.circle(0,0,40,'none',stroke='#d98a0f',sw=4)
def nut(r=28):
    hx=[P(0,0,r,k*60+31) for k in range(6)]; s.poly([(x+3,y+6) for x,y in hx],'#53618f','#53618f',5); s.poly(hx,s.grad('#ffffff','#b9c6e6',angle=52),'#cfd9f0',5); s.circle(0,0,r*.45,'#7f8dbb'); s.circle(1.5,2.5,r*.34,'#53618f')

# ================================================================== the old machine on the wall, crammed with small gears
def cog(x,y,r,n,col,style=0,rot=0):
    root=.80; o=cogline(r,n,root,rot,x,y); dk=darken(col,.38); h=''
    if style==0: h=''.join(disc(*P(x,y,r*.48,rot+k*72),r*.13) for k in range(5))
    if style==1:
        for k in range(4):
            a=rot+k*90; q=[P(x,y,r*.62,a+14),P(x,y,r*.62,a+45),P(x,y,r*.62,a+76),P(x,y,r*.30,a+60),P(x,y,r*.30,a+30)]; h+='M'+'L'.join(f'{f1(u)} {f1(v)}' for u,v in q)+'Z'
    if style==2: h=disc(x,y,r*.34)
    s.raw('<g transform="translate(5 9)">'); eo(o+h,dk,dk,5); s.raw('</g>'); eo(o+h,col,col,5)
    s.circle(x,y,r*.70,'none',stroke=lighten(col,.35),sw=max(3,r*.05)); arc(x,y,r*.70,190,280,lighten(col,.7),max(5,r*.09))
    if style!=2: s.circle(x+1,y+2,r*.17,dk); s.circle(x,y,r*.14,lighten(col,.6))
def oldgears():
    cp=s.clip('<circle cx="0" cy="0" r="267"/>'); s.raw(f'<g clip-path="{cp}">')
    for a in (( -196,-146,66,11,'#7a86c9',2,5),(196,-150,70,12,'#b98a5e',0,0),(-206,150,70,12,'#b98a5e',1,8),(206,160,70,11,'#7a86c9',2,3),(0,-225,52,9,'#8f7bd0',2,0),(4,226,56,10,'#8f7bd0',0,0)): cog(*a)
    for a in ((-84,-150,78,13,'#ff8a5c',1,4),(78,-148,70,11,'#5fd4c4',0,9),(-176,-18,74,12,'#ffcf4a',0,2),(172,-22,80,14,'#ff6f9c',1,6),(-98,132,82,14,'#6f82ff',1,3),(92,144,78,12,'#ffb347',2,0)): cog(*a)
    for a in ((-24,-34,72,12,'#fff0cf',0,6),(66,38,60,10,'#ff5577',2,0),(-62,54,46,9,'#35c2b2',2,8),(12,120,34,8,'#ffe28a',2,0),(146,72,36,8,'#c9a5ff',2,4),(-150,-104,36,8,'#ffffff',2,0)): cog(*a)
    s.raw('</g>')
OX,OY,OK=1396,176,.45
VI,VI2,VI3='#8c86d8','#6660b4','#3b3678'
SY0=OY+215
s.rect(OX-184+8,SY0+9,368,58,'#04414c',r=10,opacity=.38); s.poly([(OX-184,SY0),(OX-162,SY0-17),(OX+206,SY0-17),(OX+184,SY0)],'#ffe0a8'); s.poly([(OX+184,SY0),(OX+206,SY0-17),(OX+206,SY0+42),(OX+184,SY0+58)],'#a0650c')
s.rect(OX-184,SY0,368,58,GOLD,r=5); s.rect(OX-177,SY0+7,354,44,'#fff3dc',r=5); s.ellipse(OX+8,SY0-6,176,7,'#c9862c',opacity=.55)
with s.at(OX,OY,OK): horn(); case(VI,VI2,VI3,'#b9b4f2',True); oldgears(); foot(VI,VI2,VI3,'#b9b4f2',True)

s.label(OX,SY0+29,'Old way: many parts',size=36)

# ================================================================== the customer: a child who has to stretch to reach the horn
def child(x,y,k):
    SK,SK2,HA,BL,BL2=('#a86a42','#8a4f30','#2d1a33','#4b5cf0','#3441bd')
    with s.at(x,y,k):
        # coat
        s.path('M-190 330C-190 236 -150 184 -70 166L30 170C92 182 128 236 138 330Z',BL); s.path('M20 168C92 182 128 236 138 330H84C82 262 62 206 20 168Z',BL2); s.path('M-176 300C-172 246 -146 208 -104 188',stroke='#8e9bff',sw=8)
        for yy in (232,282): s.circle(44,yy,10,GOLD); s.circle(41,yy-3,3.5,GOLDL)
        # neck and scarf
        s.path('M-72 60L-60 180H18L30 104L0 60Z',SK2)
        s.path('M-92 122C-60 154 10 160 58 128C70 138 70 160 60 172C10 204 -70 200 -104 164C-108 146 -104 130 -92 122Z',GOLD); s.path('M58 128C70 138 70 160 60 172C24 194 -20 198 -58 190C-10 186 40 168 58 128Z',GOLD2)
        s.path('M-70 140L-84 184M-34 152L-42 196M6 152L4 197M38 142L46 182',stroke='#fff3d0',sw=9,cap='butt')
        s.path('M-96 160C-128 196 -140 240 -132 292L-86 296C-92 250 -80 214 -52 190Z',GOLD); s.path('M-124 236L-88 242M-129 264L-88 270',stroke='#fff3d0',sw=9,cap='butt'); s.path('M-130 292v14M-118 293v14M-106 294v14M-94 295v14',stroke=GOLD2,sw=6)
        with s.at(0,0,1,-7):
            # hair behind
            for a,b,r in ((-96,10,34),(-104,44,34),(-86,78,34),(-58,98,30)): s.circle(a,b,r,HA)
            face='M-8 -100C44 -104 82 -78 87 -38C89 -26 87 -18 90 -10C96 0 116 8 115 20C114 30 102 32 95 33C95 39 103 43 101 50C99 56 92 57 86 57L60 62L80 92C88 90 95 94 92 101C91 107 85 108 83 111C84 124 74 136 54 136C24 138 -2 124 -16 104C-62 100 -100 60 -100 0C-100 -60 -60 -100 -8 -100Z'
            s.path(face,SK); s.path('M54 136C24 138 -2 124 -16 104C-30 102 -44 97 -56 88C-20 108 30 122 82 104C88 124 74 136 54 136Z',SK2)
            s.path('M90 57L46 58C42 76 58 98 80 100C86 94 84 90 80 92L90 57Z','#5a1230'); s.path('M82 98C66 98 54 88 50 76C64 74 78 80 86 92Z','#ff6f86'); s.path('M89 57L50 58L54 66L87 66Z','#ffffff')
            s.path('M100 50C98 56 92 57 86 57H50',stroke=SK2,sw=4)
            # eye, brow, cheek, ear
            s.ellipse(58,-2,10,15,NIGHT); s.circle(61,-8,4.2,'#ffffff'); s.path('M42 -26Q56 -38 74 -30',stroke=HA,sw=7); s.ellipse(34,38,17,11,'#ff7f7a',opacity=.6); s.path('M90 14Q96 24 104 22',stroke=SK2,sw=4)
            for a,b,r in ((70,-50,15),(48,-52,17),(22,-46,17),(-4,-34,18),(-20,-10,16)): s.circle(a,b,r,HA)
            s.ellipse(-22,22,18,24,SK); s.path('M-28 12C-14 8 -12 28 -24 32',stroke=SK2,sw=5); s.circle(-20,48,5.5,GOLD)
            # woolly hat
            s.path('M92 -66C100 -160 -10 -204 -84 -140C-126 -102 -128 -48 -110 -4C-52 -62 36 -86 92 -66Z',c.d); s.path('M-84 -140C-126 -102 -128 -48 -110 -4C-92 -22 -74 -36 -54 -46C-84 -76 -92 -110 -84 -140Z','#d43a63')
            for q in ('M52 -78C52 -128 14 -164 -26 -172','M8 -74C-2 -118 -30 -148 -56 -160','M-34 -58C-54 -88 -70 -112 -84 -124'): s.path(q,stroke='#ff91ab',sw=6)
            band='M98 -70C40 -96 -52 -70 -116 -10C-124 0 -114 28 -100 24C-46 -28 38 -50 92 -34C104 -36 108 -62 98 -70Z'; s.path(band,'#fff3e4'); s.path('M-116 -10C-124 0 -114 28 -100 24C-80 4 -56 -10 -32 -20L-46 -50C-74 -40 -98 -24 -116 -10Z','#e6cdc6')
            for q in ('M74 -76L72 -42','M46 -82L42 -46','M16 -79L12 -43','M-14 -69L-18 -34','M-42 -54L-44 -20','M-68 -38L-66 -5','M-92 -18L-84 12'): s.path(q,stroke='#dcbdb8',sw=5)
            for a in range(0,360,36): s.circle(-46+25*cos(rad(a)),-180+25*sin(rad(a)),13,'#ffffff' if 150<a<330 else '#f0d9d4')
            s.circle(-46,-180,26,'#ffffff'); s.path('M-58 -188l8 8M-44 -192l1 10M-52 -168l9 1',stroke='#e6cdc6',sw=4)
CX_,CY_,CK_=112,470,1.04
child(CX_,CY_,CK_)

# ================================================================== the workbench
BT=752
s.rect(-2,BT,1604,252,s.grad('#e58f4a','#f3a862','#ffc183'))
for y,o in ((BT+34,.5),(BT+82,.6),(BT+146,.7)): s.rect(-2,y,1604,4,'#cf7a3a',opacity=o); s.rect(-2,y+4,1604,3,'#ffd7a6',opacity=o)
for x,y,w in ((60,802,150),(300,770,190),(470,918,220),(760,934,260),(1130,950,150),(1420,776,130),(1240,800,90),(40,926,120)): s.path(f'M{x} {y}q{w*.3} -7 {w*.5} 0t{w*.5} -2',stroke='#d9853f',sw=4,opacity=.55)
s.rect(-2,BT,1604,7,'#ffcf98'); s.rect(-2,976,1604,28,'#c2683a'); s.rect(-2,970,1604,9,'#ffdcb0')
# the child's hand holds on to the edge
with s.at(CX_,CY_,CK_):
    s.path('M-60 226C-20 262 30 276 92 276',stroke='#3441bd',sw=74); s.path('M-62 218C-20 254 30 268 92 268',stroke='#5b6cff',sw=62); s.path('M-70 204C-34 236 10 250 60 252',stroke='#8e9bff',sw=7)
    s.rect(92,232,24,74,'#fff3e4',r=10); s.rect(106,238,10,64,'#e6cdc6',r=5)
    s.path('M112 246C150 238 176 248 182 264C186 280 180 296 164 298C140 302 122 300 112 296Z','#a86a42')
    for a in (262,276,289): s.path(f'M150 {a}H{190-(a-276)**2*.03:.0f}',stroke='#8a4f30',sw=13); s.path(f'M150 {a-1.5}H{189-(a-276)**2*.03:.0f}',stroke='#a86a42',sw=10)
    s.path('M126 250C138 236 160 232 168 240',stroke='#a86a42',sw=14)

MX,MY=850,392
s.poly([(520,838),(1230,838),(1330,884),(1290,900),(560,900)],'#8f3f33',opacity=.38)
with s.at(MX,MY): horn(); case(ROSE,ROSE2,ROSE3,'#ff93b8'); biggear(); nut(); foot(ROSE,ROSE2,ROSE3,'#ff93b8')


# ================================================================== the voice: a wavy ribbon, no letters in it
def wave(x0,y0,x1,y1,A,n,env,N=90):
    Q=[]
    for i in range(N+1): u=i/N; Q.append((x0+(x1-x0)*u,y0+(y1-y0)*u+A*env(u)*sin(2*pi*n*u)))
    return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in Q)
EV=lambda u: min(1,.16+2.2*u)*min(1,(1-u)*2.6+.05)
v=wave(238,508,421,472,66,2.5,EV)
s.raw('<g transform="translate(3 7)">'); s.path(v,stroke='#8c1f50',sw=30); s.raw('</g>'); s.path(v,stroke='#ff5c93',sw=30); s.path(v,stroke='#ffffff',sw=15)
for dy,A,o in ((-84,26,1),(80,26,1)):
    q=wave(276,494+dy,340,488+dy*1.02,A*.5,1.5,lambda u: sin(pi*u)**.5); s.path(q,stroke='#ffd3e2',sw=8)

s.ellipse(424,470,17,52,fadeR('#3a1236',.95,.6))
# ================================================================== signs on the machine
s.rect(550,752,346,76,'#5e173f',r=12); s.rect(546,746,346,76,GOLD,r=12); s.rect(554,754,330,60,'#fff3dc',r=8)
s.label(719,783,'One network',size=46)
for x in (565,873): s.circle(x+1,785,6,'#a0650c'); s.circle(x,784,5.5,GOLDL); s.line(x-3,781,x+3,787,'#a0650c',2.5)
def arrowsign(x,y,w,h,text,size,fill='#fff3dc',edge=GOLD2):
    d=lambda dx,dy: f'M{x+dx+10} {y+dy}H{x+dx+w-h*.42}L{x+dx+w} {y+dy+h/2}L{x+dx+w-h*.42} {y+dy+h}H{x+dx+10}Q{x+dx} {y+dy+h} {x+dx} {y+dy+h-10}V{y+dy+10}Q{x+dx} {y+dy} {x+dx+10} {y+dy}Z'
    s.path(d(5,8),'#04414c',opacity=.4); s.path(d(0,0),fill,fill,4); s.path(f'M{x+12} {y+8}H{f1(x+w-h*.42-3)}L{x+w-11} {y+h/2}L{f1(x+w-h*.42-3)} {y+h-8}H{x+12}Q{x+8} {y+h-8} {x+8} {y+h-12}V{y+12}Q{x+8} {y+8} {x+12} {y+8}Z',stroke=edge,sw=3.5)
    s.label(x+(w-h*.30)/2+2,y+h/2,text,size=size)
s.line(392,606,392,640,'#ffe28a',5); s.line(486,520,486,640,'#ffe28a',5)
arrowsign(336,636,214,66,'Sound in',40)

# ================================================================== the old dictionary of sounds is now only a step to stand on
def dictionary(x0,x1,y0,y1):
    B1,B2,B3='#5b6cff','#3a48cc','#27309a'
    s.poly([(x0+8,y1),(x1+16,y1-14),(x1+70,y1+6),(x1+20,y1+18),(x0+30,y1+18)],'#8f3f33',opacity=.38)
    s.poly([(x1-4,y0+8),(x1+20,y0-8),(x1+20,y1-20),(x1-4,y1-6)],'#ffeecb')
    for k in range(5): yy=y0+20+k*14; s.line(x1,yy,x1+19,yy-13,'#dcbf94',3)
    s.poly([(x0+6,y0+8),(x0+34,y0-16),(x1+26,y0-16),(x1,y0+8)],'#8593ff'); s.poly([(x1,y0+8),(x1+26,y0-16),(x1+26,y0-6),(x1,y0+18)],B3); s.poly([(x1,y1),(x1+26,y1-18),(x1+26,y1-28),(x1,y1-10)],B3)
    s.path(f'M{x0+14} {y0}H{x1}V{y1}H{x0+14}Q{x0-6} {(y0+y1)/2} {x0+14} {y0}Z',s.grad(B1,B2)); s.rect(x0+12,y1-12,x1-x0-12,12,B3)
    for x in (x0+30,x0+44,x1-40,x1-26): s.rect(x,y0,7,y1-y0,GOLD); s.rect(x,y1-12,7,12,GOLD2)
    mx,my=(x0+x1)/2-10,y0+36                     # lips and sound waves: a book about how words sound
    s.path(f'M{mx-34} {my}C{mx-22} {my-18} {mx-8} {my-24} {mx} {my-15}C{mx+8} {my-24} {mx+22} {my-18} {mx+34} {my}C{mx+20} {my+26} {mx-20} {my+26} {mx-34} {my}Z','#ff5577'); s.path(f'M{mx-34} {my}C{mx-14} {my-6} {mx+14} {my-6} {mx+34} {my}C{mx+16} {my+12} {mx-16} {my+12} {mx-34} {my}Z','#5a1230'); s.path(f'M{mx-20} {my-2}Q{mx} {my-7} {mx+20} {my-2}L{mx+15} {my+3}H{mx-15}Z','#ffffff')
    for k in (0,1): arc(mx+22,my,28+k*16,-34,34,GOLDL,6)
DX0,DX1,DY0,DY1=1180,1420,768,862
dictionary(DX0,DX1,DY0,DY1)

# ================================================================== Chip turns the nut
CX,CY,CS,LEAN=1300,590,214,5; K=CS/200; CC=c.a; ARM=darken(CC,.12)
W=lambda u,v: (CX+K*(u*cos(rad(LEAN))-v*sin(rad(LEAN))),CY+K*(u*sin(rad(LEAN))+v*cos(rad(LEAN))))
WA=math.degrees(math.atan2(166,278)); at=lambda q,o=0:(MX+cos(rad(WA))*q-sin(rad(WA))*o,MY+sin(rad(WA))*q+cos(rad(WA))*o)
def limb(p,b,q): s.path(f'M{f1(p[0])} {f1(p[1])}Q{f1(b[0])} {f1(b[1])} {f1(q[0])} {f1(q[1])}',stroke=ARM,sw=17*K)
def fist(p,k,a):
    """a white glove closed round a bar that lies at angle a"""
    with s.at(p[0],p[1],k,a):
        s.circle(1,2,18.5,'#ffffff'); s.path('M-14 14a18.5 18.5 0 0 0 30 0',stroke='#d9d3ee',sw=5)
        for x in (-13,-4.5,4,12.5): s.rect(x-4.6,-19,9.2,24,'#ffffff',r=4.6)
        for x in (-8.7,-.2,8.3): s.line(x,-15,x,-1,'#cfc6ea',2.6)
def wrench():
    J='M74 -18C62 -20 54 -30 42 -46C30 -62 8 -70 -14 -68L-50 -58L-58 -27H12L28 0L12 27H-58L-50 58L-14 68C8 70 30 62 42 46C54 30 62 20 74 18H352A26 26 0 0 0 352 -18Z'
    with s.at(MX+7,MY+13,1,WA): s.path(J,'#1a1140',opacity=.42)
    with s.at(MX,MY,1,WA):
        s.path(J,s.grad('#f7faff','#ccd8f3')); s.path('M74 18H352A26 26 0 0 0 360 10H80C62 12 50 22 38 40C28 54 8 62 -12 60L-52 50L-50 58L-14 68C8 70 30 62 42 46C54 30 62 20 74 18Z','#8fa0cd')
        s.rect(96,-8,150,13,'#aab8dd',r=6); s.rect(96,-8,150,5,'#8797c4',r=2.5); s.path('M-48 -52L-14 -61C6 -62 24 -54 34 -42',stroke='#ffffff',sw=5); s.circle(352,0,9,'#8797c4')
limb(W(-88,-2),(1142,536),at(262))
s.chip(CX,CY,CS,pose='stand',mood='happy',arms=False,rotate=LEAN,shadow=False,look=(-5,1),shoes=c.d,color=CC)
with s.at(CX,CY,K,LEAN):
    # work apron with a pocket
    s.path('M-94 74Q0 92 94 74L98 120Q0 144 -98 120Z','#17a39b'); s.path('M94 74L98 120Q64 131 30 133Q70 114 68 79Z','#0d7a80'); s.path('M-102 64Q0 86 102 64V78Q0 100 -102 78Z','#fff3e4'); s.path('M102 64V78Q74 84.5 40 87.3V73.3Q74 70.5 102 64Z','#e6cdc6')
    s.path('M-20 112h11v-24h-11Z','#ff5577'); s.path('M-18 88h7v-12h-7Z','#c9d4ee'); s.path('M4 112V88L10 76L16 88V112Z',GOLDL); s.path('M7 82L10 76L13 82Z',NIGHT)
    s.path('M-38 102H38V116Q38 128 0 128T-38 116Z','#5fe0d2'); s.path('M-33 108H33',stroke='#0d7a80',sw=3.5,dash='8 6')
    # a clockmaker's magnifier in front of one eye
    s.path('M-102 -84Q0 -98 102 -84V-70Q0 -84 -102 -70Z','#7d2256'); s.path('M-40 -84L-32 -46',stroke='#a0650c',sw=8); s.circle(-24,-11,30,'#a0650c'); s.circle(-26,-14,30,GOLD); s.circle(-26,-14,23,'#dff8ff'); s.ellipse(-30,-13,15,20,NIGHT); s.circle(-35,-21,6,'#ffffff'); s.path('M-44 -20a20 20 0 0 1 9 -12',stroke='#ffffff',sw=4)
wrench()
for x,y,z in ((706,214,30),(1010,268,20),(664,300,13),(948,612,16)): star4(x,y,z)
limb(W(-90,20),(1156,602),at(322))
fist(at(262),K,WA); fist(at(322),K,WA)

# ================================================================== the open kit, and the plan that comes with it
s.poly([(470,896),(866,886),(898,960),(452,966)],'#8f3f33',opacity=.30)
s.raw('<g transform="matrix(1 .0 -.16 .40 480 878)">')
s.rect(0,0,392,196,'#e9f0ff',r=4); s.rect(7,9,378,178,'#3f50e0'); s.path(''.join(f'M{x} 9V187' for x in range(35,384,29))+''.join(f'M7 {y}H385' for y in range(38,186,30)),stroke='#5f70f2',sw=2.5)
s.path('M40 58C64 82 84 92 118 94V108C84 110 64 124 40 146ZM40 58C30 84 30 120 40 146',stroke='#ffffff',sw=6)
s.circle(190,101,68,'none',stroke='#ffffff',sw=6); s.path(cogline(56,18,.84,0,190,101),stroke='#ffffff',sw=5); s.circle(190,101,14,'none',stroke='#ffffff',sw=5); s.path(''.join('M{:.0f} {:.0f}L{:.0f} {:.0f}'.format(*P(190,101,14,k*60),*P(190,101,42,k*60)) for k in range(6)),stroke='#ffffff',sw=5); [s.circle(*P(190,101,38,k*60),8,'#ffffff') for k in range(6)]
s.path('M262 84H352V126H262ZM276 98H338M276 112H322',stroke='#ffffff',sw=6)
s.raw('</g>')
s.path('M868 879C884 876 890 884 884 892L856 956C848 962 838 960 834 956L862 884Z','#c5d1fb'); s.path('M868 879C884 876 890 884 884 892C878 886 872 884 862 884Z','#ffffff')
def tote(x,y,w,h):
    d,e=44,28; q,q2,q3='#dd2f5d','#b81f4f','#7d1541'
    s.poly([(x+10,y+h),(x+w,y+h),(x+w+d,y+h-e),(x+w+d+46,y+h-6),(x+w+22,y+h+12),(x+30,y+h+10)],'#8f3f33',opacity=.38)
    s.poly([(x,y),(x+d,y-e),(x+w+d,y-e),(x+w,y)],'#4a1236')
    s.poly([(x+d*.25,y-e*.25),(x+d*.75,y-e*.75),(x+d*.62,y-78),(x+d*.40,y-72)],q2); s.poly([(x+w+d*.25,y-e*.25),(x+w+d*.75,y-e*.75),(x+w+d*.62,y-78),(x+w+d*.40,y-72)],q2)
    # what is in it
    with s.at(x+58,y-22,1,-7): s.rect(-6,-6,12,60,'#c9d4ee'); s.rect(-14,-44,28,44,GOLD,r=9); s.rect(5,-42,7,40,GOLD2,r=3); s.rect(-9,-38,5,30,GOLDL,r=2.5)
    with s.at(x+142,y-10,1,-4): s.path('M-16 30C-24 0 -18 -18 -6 -30M16 30C24 0 18 -18 6 -30',stroke='#25bfb1',sw=12); s.path('M-10 -26C-14 -42 -6 -52 0 -56C6 -52 14 -42 10 -26Z','#c9d4ee'); s.line(0,-54,0,-30,'#6d7db0',3); s.circle(0,-24,8,'#8fa0cd')
    with s.at(x+w-12,y-60,1,9): s.rect(-8,-68,16,158,'#f0b277',r=5); s.rect(2,-68,6,158,'#cf8a4c',r=3); s.path('M-22 -62H18C34 -62 42 -52 46 -36C38 -42 28 -40 20 -34H-22Z','#8fa0cd'); s.rect(-36,-67,20,37,'#c9d4ee',r=5); s.rect(-16,-62,34,8,'#dfe7fa')
    with s.at(x+w-68,y-52,1,10): s.rect(-20,-62,40,130,'#5b6cff'); s.rect(6,-62,14,130,'#3441bd'); s.ellipse(0,-62,20,8,'#dfe6ff'); s.path('M-9 -62a9 3.6 0 1 1 14 2.6',stroke='#5b6cff',sw=3.5); s.rect(-21,-34,42,11,'#fff3dc')
    s.line(x+d*.5-4,y-64,x+w+d*.5+4,y-64,'#a0562f',19); s.line(x+d*.5-4,y-66,x+w+d*.5+4,y-66,'#f7c48c',13); s.line(x+d*.5+6,y-69,x+w+d*.5-14,y-69,'#ffe6c4',4)
    s.poly([(x+w,y),(x+w+d,y-e),(x+w+d,y+h-e),(x+w,y+h)],q3); s.rect(x,y,w,h,s.grad(q,q2),r=5); s.rect(x,y,w,9,'#ff91a6',r=4); s.rect(x,y+h-9,w,9,q3,r=4)
    for a,b in ((12,20),(w-12,20),(12,h-20),(w-12,h-20)): s.circle(x+a+1,y+b+1,5.5,q3); s.circle(x+a,y+b,5,GOLDL)
    s.label(x+w/2,y+h/2+1,'Open kit',size=54,color='#ffffff',weight=800)
tote(98,866,300,98)

# ================================================================== the printer and its strip of text
DYP=22
s.raw(f'<g transform="translate(0 {DYP})">')
s.poly([(896,900),(1090,900),(1130,884),(1160,908),(1120,924),(930,924)],'#8f3f33',opacity=.38)
TE,TE2,TE3='#25bfb1','#128f8e','#0a5f69'
s.poly([(1086,790),(1116,772),(1116,882),(1086,902)],TE3); s.poly([(1091,806),(1112,793),(1112,886),(1091,899)],'#062f38')
s.poly([(896,790),(926,772),(1116,772),(1086,790)],'#8ff0e2'); s.rect(896,788,190,114,s.grad(TE,TE2),r=6); s.rect(896,894,190,8,TE3,r=4)
s.rect(930,750,158,30,'#1a1d5c',r=8); s.rect(930,750,158,10,'#5b6cff',r=5)
for x in (920,1088): s.rect(x-4,747,15,37,GOLD2,r=5); s.rect(x-4,747,10,34,GOLD,r=5)
arrowsign(908,806,172,64,'Text out',34)
s.raw('</g>')
SY=lambda x: 7*sin((x-1100)/58)
X0,X1,SH=1098,1534,80; xs=[X0+(X1-X0)*i/44 for i in range(45)]; TOP=848
s.poly([(x+6,TOP+SH+SY(x)-4) for x in xs]+[(1600,TOP+SH+4),(1580,TOP+SH+24)]+[(x+26,TOP+SH+SY(x)+22) for x in xs[::-1]],'#8f3f33',opacity=.38)
s.poly([(x,TOP+SY(x)) for x in xs]+[(x,TOP+SH+SY(x)) for x in xs[::-1]],s.grad('#e4cfc0','#fffaf0','#fffaf0','#f3e4d6','#fffaf0','#fffaf0','#eedccd','#fffaf0',angle=0))
s.raw('<g fill="#d8bfae">'+''.join(f'<circle cx="{f1(x)}" cy="{f1(TOP+SY(x)+yy)}" r="2.8"/>' for x in range(1126,1530,22) for yy in (9,SH-9))+'</g>')
s.poly([(1086,790+DYP),(1093,786+DYP),(1093,898+DYP),(1086,902+DYP)],TE3)
s.path(f'M{X1-4} {f1(TOP+SY(X1))}C{X1+20} {TOP+6} {X1+48} {TOP-2} {X1+46} {TOP-12}V{TOP+SH-14}C{X1+46} {TOP+SH-2} {X1+20} {TOP+SH+8} {X1-4} {f1(TOP+SH+SY(X1))}Z','#e6d2c2')
s.path(f'M{X1+46} {TOP-12}C{X1+44} {TOP-28} {X1-2} {TOP-28} {X1-4} {TOP-14}V{TOP+4}C{X1+4} {TOP-4} {X1+40} {TOP-4} {X1+46} {TOP-12}Z','#fffaf0'); s.path(f'M{X1+36} {TOP-13}C{X1+32} {TOP-20} {X1+8} {TOP-20} {X1+8} {TOP-13}C{X1+10} {TOP-9} {X1+24} {TOP-9} {X1+26} {TOP-13}',stroke='#c9ae9c',sw=4)
x=1124
for w_ in ('what','time','is','it?'):
    z=56; ww=text_w(w_,z); m=x+ww/2; a=math.degrees(math.atan2(SY(m+30)-SY(m-30),60))
    with s.at(m,TOP+SH/2+SY(m),1,a): s.label(0,-1,w_,size=z,weight=800)
    x+=ww+13

# ================================================================== an alarm clock
def alarm(x,y,k):
    with s.at(x,y,k):
        s.ellipse(24,92,100,14,'#8f3f33',opacity=.38)
        for sx in (-1,1): s.path(f'M{sx*44} 58L{sx*62} 92',stroke=GOLD2,sw=13)
        s.path('M0 -84V-108',stroke=GOLD2,sw=8); s.rect(-14,-116,28,14,GOLD,r=6)
        for sx in (-1,1):
            with s.at(sx*48,-74,1,sx*34): s.path('M-34 6C-34 -34 34 -34 34 6Z',GOLD); s.path('M8 -23C28 -18 34 -6 34 6H14C18 -6 16 -16 8 -23Z',GOLD2); s.path('M-24 -4C-22 -16 -14 -21 -6 -22',stroke=GOLDL,sw=5); s.circle(0,-26,6,GOLD2)
        s.circle(5,7,80,'#a11f48'); dial(0,0,64,2,20,rim=c.d)
alarm(1510,706,.82)

s.save('/home/user/sky-book/art/carnegie-mellon-watanabe-1.svg')
