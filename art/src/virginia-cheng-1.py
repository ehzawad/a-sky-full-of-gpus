import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import re
# Deep Colorization. The landscape is drawn ONCE. The gray photo is the very same drawing with every color turned into its lightness,
# so shapes, light and shade match exactly on both sides and the see-through sheet that Chip pulls along adds color and nothing else.
s=Scene('virginia-cheng-1','aurora',title='A balloon that pulls a sheet of color over a gray photo',
 desc='A giant hot-air balloon, stitched from color photos, drifts over a valley at a balloon festival. The valley is a gray photo. Chip stands in the basket and pulls a huge see-through sheet of color behind the balloon. Under the sheet the sky is blue and the grass is green. Ahead of it a gray balloon wears a big question mark, because it could be any color.')
c=s.c; INK=c.ink; R=random.Random(11); cos,sin,rad=math.cos,math.sin,math.radians
PINK,YEL,VIO='#ff6ec7','#ffe14d','#8a6bff'
f0=lambda v:'%d'%round(v)

# ================================================================== helpers
def smooth(P,close=False,k=1.0,start='M'):
    """a smooth curve through points (Catmull-Rom as Bezier)"""
    n=len(P); g=(lambda i:P[i%n]) if close else (lambda i:P[max(0,min(n-1,i))]); d=f'{start}{f1(P[0][0])} {f1(P[0][1])}'
    for i in range(n if close else n-1):
        a,b,e,h=g(i-1),g(i),g(i+1),g(i+2)
        d+=f'C{f1(b[0]+(e[0]-a[0])*k/6)} {f1(b[1]+(e[1]-a[1])*k/6)} {f1(e[0]-(h[0]-b[0])*k/6)} {f1(e[1]-(h[1]-b[1])*k/6)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if close else '')
def curve(P,n=60):
    """points on that same curve"""
    out=[]; m=len(P); g=lambda i:P[max(0,min(m-1,i))]
    for i in range(m-1):
        a,b,e,h=g(i-1),g(i),g(i+1),g(i+2); p,q=(b[0]+(e[0]-a[0])/6,b[1]+(e[1]-a[1])/6),(e[0]-(h[0]-b[0])/6,e[1]-(h[1]-b[1])/6)
        for k in range(n): t=k/n; w=1-t; out.append(tuple(w**3*b[j]+3*w*w*t*p[j]+3*w*t*t*q[j]+t**3*e[j] for j in (0,1)))
    return out+[P[-1]]
@contextlib.contextmanager
def clipped(shape):
    s.raw(f'<g clip-path="{s.clip(shape if shape[0]=="<" else chr(60)+"path d="+chr(34)+shape+chr(34)+"/>")}">'); yield; s.raw('</g>')
def glow(col,o0,mid=.5):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o0*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def ps(pts): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+'Z'

# ================================================================== balloons: a surface of revolution seen from the height of Chip's eyes
EYE=655; PH0=rad(132); SL=.782; TOT=PH0+SL
def prof(v):
    """v 0 (top) .. 1 (mouth): radius and height for a balloon of radius 1"""
    a=v*TOT
    if a<=PH0: return sin(a),-cos(a)
    e=a-PH0; return sin(PH0)+cos(PH0)*e,-cos(PH0)+sin(PH0)*e
def on(B,v,th):
    X,Y,r0=B; r,y=prof(v); yy=Y+y*r0; k=max(-.3,min(.34,(EYE-yy)/2100)); return (X+r*r0*sin(rad(th)),yy-k*r*r0*cos(rad(th)))
def strip(B,t0,t1,v0=0,v1=1,n=12):
    a=[on(B,v0+(v1-v0)*k/n,t0) for k in range(n+1)]; m=max(2,int(abs(t1-t0)/(6 if B[2]>200 else 14))); b=[on(B,v1,t0+(t1-t0)*k/m) for k in range(1,m)]
    d=[on(B,v1-(v1-v0)*k/n,t1) for k in range(n+1)]; e=[on(B,v0,t1+(t0-t1)*k/m) for k in range(1,m)] if v0>0 else []
    return ps(a+b+d+e)
_SIL={}
def sil(B,th):
    """v on the line th where the surface turns away from us: a balloon in the sky is seen from below, so its very top is hidden"""
    if abs(th)>=89.9: return math.pi/2/TOT
    q=(B,round(th,3))
    if q not in _SIL:
        def turn(v,h=1e-4): (xa,ya),(xb,yb),(xc,yc),(xd,yd)=on(B,v+h,th),on(B,v-h,th),on(B,v,th+.01),on(B,v,th-.01); return (xa-xb)*(yc-yd)-(xc-xd)*(ya-yb)
        lo,hi=1e-3,math.pi/2/TOT
        for _ in range(40): m=(lo+hi)/2; lo,hi=(m,hi) if turn(m)>0 else (lo,m)
        _SIL[q]=(lo+hi)/2
    return _SIL[q]
def gore(B,t0,t1,v0=0,v1=1,n=12):
    """like strip, but only the part that can be seen: it ends in a smooth outline at the top"""
    lo=lambda th:max(v0,sil(B,th)); hi=lambda th:max(v1,lo(th)); m=max(3,int(abs(t1-t0)/6)); u0,u1=(math.asin(max(-1,min(1,z/90)))*2/math.pi for z in (t0,t1)); q=max(6,int(abs(u1-u0)*44)); top=[90*sin(math.pi/2*(u1+(u0-u1)*k/q)) for k in range(1,q)]      # the outline turns fastest at the shoulders
    a=[on(B,lo(t0)+(hi(t0)-lo(t0))*k/n,t0) for k in range(n+1)]; b=[on(B,hi(t0+(t1-t0)*k/m),t0+(t1-t0)*k/m) for k in range(1,m)]
    d=[on(B,hi(t1)+(lo(t1)-hi(t1))*k/n,t1) for k in range(n+1)]; e=[on(B,lo(z),z) for z in top]
    return ps(a+b+d+e)
def balloon(X,Y,w,cols,pat='stripe',mark=None,n=12,crew=((-1,'#ff8a5c','#5c3a26','#2a1a3a'),(1,'#7fe07a','#f1c19b','#a5551f'))):
    """a festival balloon: X,Y = centre of the round part, w = width"""
    r0=w/2; B=(X,Y,r0); G=9; n=24 if w>=150 else 16; T=[-90+20*i for i in range(G+1)]; q=len(cols)
    out=gore(B,-90,90,0,1,n)
    ym=Y+prof(1)[1]*r0; rm=prof(1)[0]*r0; bw=w*.17; by=ym+w*.24
    for sx in (-1,-.4,.4,1): s.path(f'M{f1(X+sx*rm)} {f1(ym)}L{f1(X+sx*bw*.5)} {f1(by)}',stroke=darken(cols[0],.5),sw=max(1.6,w*.009))
    s.path(out,cols[0])
    if pat in('stripe','zig','belt'):
        for i in range(G): s.path(gore(B,T[i],T[i+1],0,1,n),cols[i%(2 if pat!='stripe' else q)])
    else:
        rows=[.05,.16,.28,.40,.51,.62,.73,.85,1]
        for i in range(G):
            for j in range(len(rows)-1):
                f=(i+j)%q if pat=='swirl' else ((i+j)%2 if pat=='check' else 0); s.path(gore(B,T[i],T[i+1],rows[j],rows[j+1],4),cols[f])
    s.raw(f'<g clip-path="{s.clip(chr(60)+"path d="+chr(34)+out+chr(34)+"/>")}">'); wide=lambda P:[(X+(x-X)*(1.05 if k in(0,18) else 1),y) for k,(x,y) in enumerate(P)]
    if pat=='zig':
        up=[on(B,(.44 if k%2 else .36),-90+10*k) for k in range(19)]; dn=[on(B,(.66 if k%2 else .58),90-10*k) for k in range(19)]; s.path(ps(wide(up)+wide(dn)),cols[2]); up=[on(B,(.50 if k%2 else .42),-90+10*k) for k in range(19)]; dn=[on(B,(.60 if k%2 else .52),90-10*k) for k in range(19)]; s.path(ps(wide(up)+wide(dn)),cols[3%q])
    if pat=='belt':
        s.path(gore(B,-90,90,.40,.63,4),cols[2])
        for k in range(-4,5):
            x,y=on(B,.515,k*20); z=w*.055*max(.35,cos(rad(k*20))); s.ellipse(x,y,z,w*.055,cols[3%q])
    s.path(gore(B,28,90,0,1,n),NIGHT,opacity=.13); s.path(gore(B,56,90,0,1,n),NIGHT,opacity=.17); s.path(gore(B,-66,-52,.24,.54,8),'#ffffff',opacity=.42); s.raw('</g>')
    if mark: mark(B)
    # skirt, basket and two travellers
    s.poly([(X-rm*1.02,ym-1),(X-rm*.6,ym-w*.022),(X+rm*.6,ym-w*.022),(X+rm*1.02,ym-1),(X+rm*.86,ym+w*.055),(X-rm*.86,ym+w*.055)],darken(cols[1%q],.16)); s.poly([(X+rm*.3,ym-w*.022),(X+rm*.6,ym-w*.022),(X+rm*1.02,ym-1),(X+rm*.86,ym+w*.055),(X+rm*.26,ym+w*.055)],darken(cols[1%q],.36))
    if w>=100:
        for sx,sh,sk,ha in crew: hx=X+sx*bw*.26; s.ellipse(hx,by+bw*.06,bw*.19,bw*.2,sh); s.circle(hx,by-bw*.18,bw*.17,sk); s.path(f'M{f1(hx-bw*.18)} {f1(by-bw*.17)}a{f1(bw*.18)} {f1(bw*.19)} 0 0 1 {f1(bw*.36)} 0Z',ha)
    s.poly([(X-bw*.52,by),(X+bw*.52,by),(X+bw*.44,by+bw*.68),(X-bw*.44,by+bw*.68)],'#b8703a'); s.poly([(X+bw*.12,by),(X+bw*.52,by),(X+bw*.44,by+bw*.68),(X+bw*.1,by+bw*.68)],'#8a4c26'); s.rect(X-bw*.57,by-bw*.07,bw*1.14,bw*.17,'#e5a257',r=bw*.08)

# ================================================================== the landscape (drawn once, used twice)
def cloud(x,y,w,op=1):
    u=w/10; B=[(-3.4,-1.1,1.25),(-1.6,-1.9,1.75),(.7,-2.5,2.2),(2.7,-1.5,1.6),(4,-.8,1)]
    d=''.join(f'M{f1(x+a*u-r*u)} {f1(y+b*u)}a{f1(r*u)} {f1(r*u)} 0 1 1 {f1(2*r*u)} 0a{f1(r*u)} {f1(r*u)} 0 1 1 {f1(-2*r*u)} 0Z' for a,b,r in B)+f'M{f1(x-3.9*u)} {f1(y-1.6*u)}H{f1(x+4.4*u)}V{f1(y)}H{f1(x-3.9*u)}Z'
    with clipped(f'<rect x="{f1(x-5.4*u)}" y="{f1(y-6*u)}" width="{f1(11*u)}" height="{f1(6*u)}" rx="{f1(1.1*u)}"/>'):
        s.path(d,'#ffffff',opacity=op); s.path(''.join(f'M{f1(x+(a+.5)*u-r*u*.86)} {f1(y+(b+1.1)*u)}a{f1(r*u*.86)} {f1(r*u*.86)} 0 1 1 {f1(2*r*u*.86)} 0a{f1(r*u*.86)} {f1(r*u*.86)} 0 1 1 {f1(-2*r*u*.86)} 0Z' for a,b,r in B),'#cfe6fb',opacity=op)
def pine(x,y,h,q='#12705c'):
    w=h*.46; s.rect(x-h*.035,y-h*.14,h*.07,h*.15,'#5a3a2a')
    L='';D=''
    for a,b,k in ((.10,.50,1),(.32,.74,.8),(.56,1,.58)): L+=f'M{f1(x-w*k/2)} {f1(y-h*a)}L{f1(x)} {f1(y-h*b)}L{f1(x+w*k/2)} {f1(y-h*a)}Z'; D+=f'M{f1(x)} {f1(y-h*b)}L{f1(x+w*k/2)} {f1(y-h*a)}H{f1(x+w*k*.06)}Z'
    s.path(L,q); s.path(D,darken(q,.3))
def house(x,y,w,wall,roof,door='#5a3a6e'):
    h=w*.62; s.poly([(x-w/2,y),(x-w/2,y-h),(x+w*.12,y-h),(x+w*.12,y)],wall); s.poly([(x+w*.12,y),(x+w*.12,y-h),(x+w/2,y-h),(x+w/2,y)],darken(wall,.2)); s.poly([(x-w*.6,y-h+2),(x-w*.44,y-h*1.62),(x+w*.02,y-h*1.62),(x+w*.17,y-h+2)],roof); s.poly([(x+w*.02,y-h*1.62),(x+w*.17,y-h+2),(x+w*.56,y-h+2)],darken(roof,.28)); s.rect(x-w*.3,y-h*.55,w*.16,h*.55,door); s.rect(x-w*.06,y-h*.68,w*.12,h*.26,'#fff1b0'); s.rect(x+w*.24,y-h*.68,w*.13,h*.26,'#ffe28a')
def sail(x,y,h,q1,q2):
    s.ellipse(x,y+h*.10,h*.5,h*.05,'#0d5fa8',opacity=.5); s.path(f'M{f1(x-h*.36)} {f1(y-h*.06)}H{f1(x+h*.4)}L{f1(x+h*.26)} {f1(y+h*.1)}H{f1(x-h*.24)}Z','#ffffff'); s.path(f'M{f1(x+h*.05)} {f1(y-h*.06)}H{f1(x+h*.4)}L{f1(x+h*.26)} {f1(y+h*.1)}H{f1(x+h*.02)}Z','#c9d4ee'); s.path(f'M{f1(x-h*.02)} {f1(y-h*.12)}V{f1(y-h)}Q{f1(x-h*.38)} {f1(y-h*.45)} {f1(x-h*.36)} {f1(y-h*.12)}Z',q1); s.path(f'M{f1(x+h*.05)} {f1(y-h*.12)}V{f1(y-h*.86)}Q{f1(x+h*.36)} {f1(y-h*.4)} {f1(x+h*.36)} {f1(y-h*.12)}Z',q2)
def fan(x,y,h,shirt,hair,skin,arm=None,style='short',hat=None,stripe=None):
    """a spectator seen from behind: x,y = middle of the base line, h = head to base. arm: (side, elbow dx, dy, hand dx, dy) in units of h from the shoulder"""
    r=h*.155; hy=y-h+r; sh=y-h*.63; dk=darken(skin,.16)
    def limb(a):
        sx,ex,ey,hx,hyy=a; x0,y0=x+sx*h*.245,sh+h*.12; q=shirt if sx<0 else darken(shirt,.16); x1,y1=x0+hx*h,y0+hyy*h
        s.path(f'M{f1(x0)} {f1(y0)}Q{f1(x0+ex*h)} {f1(y0+ey*h)} {f1(x1)} {f1(y1)}',stroke=skin,sw=h*.085); mx,my=x0+(ex*1.0+hx*.25)*h*.62,y0+(ey*1.0+hyy*.25)*h*.62
        s.path(f'M{f1(x0)} {f1(y0)}Q{f1((x0+mx)/2+ex*h*.12)} {f1((y0+my)/2+ey*h*.10)} {f1(mx)} {f1(my)}',stroke=q,sw=h*.125); s.circle(x1,y1,h*.062,skin); aa=math.atan2(hyy-ey,hx-ex); s.path(f'M{f1(x1)} {f1(y1)}L{f1(x1+cos(aa)*h*.10)} {f1(y1+sin(aa)*h*.10)}',stroke=skin,sw=h*.038)
    for a in (arm or ()): limb(a)
    body=f'M{f1(x-h*.31)} {f1(y)}C{f1(x-h*.33)} {f1(sh+h*.08)} {f1(x-h*.25)} {f1(sh+h*.01)} {f1(x-h*.09)} {f1(sh-h*.005)}H{f1(x+h*.09)}C{f1(x+h*.25)} {f1(sh+h*.01)} {f1(x+h*.33)} {f1(sh+h*.08)} {f1(x+h*.31)} {f1(y)}Z'
    s.path(body,shirt)
    with clipped(body):
        if stripe: [s.rect(x-h*.4,sh+h*(.10+.13*k),h*.8,h*.055,stripe) for k in range(6)]
        s.path(f'M{f1(x+h*.10)} {f1(sh-h*.02)}Q{f1(x+h*.24)} {f1(sh+h*.26)} {f1(x+h*.13)} {f1(y)}H{f1(x+h*.4)}V{f1(sh-h*.02)}Z',NIGHT,opacity=.2)
    s.path(f'M{f1(x-h*.062)} {f1(hy+r*.5)}V{f1(sh+h*.02)}q{f1(h*.062)} {f1(h*.045)} {f1(h*.124)} 0V{f1(hy+r*.5)}Z',dk); s.circle(x-r*.99,hy+r*.18,r*.22,skin); s.circle(x+r*.99,hy+r*.18,r*.22,dk)
    H={'short':f'M{f1(x-r)} {f1(hy+r*.25)}C{f1(x-r*1.12)} {f1(hy-r*1.3)} {f1(x+r*1.12)} {f1(hy-r*1.3)} {f1(x+r)} {f1(hy+r*.25)}Q{f1(x+r*.8)} {f1(hy+r*.95)} {f1(x)} {f1(hy+r*.98)}T{f1(x-r)} {f1(hy+r*.25)}Z',
       'long':f'M{f1(x-r*1.05)} {f1(hy+r*.2)}C{f1(x-r*1.15)} {f1(hy-r*1.35)} {f1(x+r*1.15)} {f1(hy-r*1.35)} {f1(x+r*1.05)} {f1(hy+r*.2)}L{f1(x+r*1.2)} {f1(hy+r*2.2)}Q{f1(x)} {f1(hy+r*2.75)} {f1(x-r*1.2)} {f1(hy+r*2.2)}Z',
       'afro':f'M{f1(x-r*1.35)} {f1(hy-r*.1)}a{f1(r*1.35)} {f1(r*1.28)} 0 1 1 {f1(r*2.7)} 0Q{f1(x+r*1.3)} {f1(hy+r*.95)} {f1(x)} {f1(hy+r*1.02)}T{f1(x-r*1.35)} {f1(hy-r*.1)}Z'}
    H['bun']=H['tails']=H['short']
    if style=='bun': s.circle(x,hy-r*1.12,r*.5,hair); s.circle(x+r*.12,hy-r*1.05,r*.36,darken(hair,.3)); s.rect(x-r*.34,hy-r*.86,r*.68,r*.17,'#ffe14d',r=r*.08)
    if style=='tails':
        for sx in (-1,1): s.path(f'M{f1(x+sx*r*.85)} {f1(hy-r*.2)}Q{f1(x+sx*r*2.1)} {f1(hy-r*.1)} {f1(x+sx*r*1.7)} {f1(hy+r*1.7)}Q{f1(x+sx*r*1.1)} {f1(hy+r*1.2)} {f1(x+sx*r*.7)} {f1(hy+r*.5)}Z',hair if sx<0 else darken(hair,.25)); s.circle(x+sx*r*1.02,hy+r*.02,r*.2,'#ff5f8f')
    s.path(H[style],hair)
    with clipped(H[style]): s.path(f'M{f1(x+r*.35)} {f1(hy-r*1.6)}Q{f1(x+r*.95)} {f1(hy+r*.6)} {f1(x+r*.1)} {f1(hy+r*2.8)}H{f1(x+r*2)}V{f1(hy-r*1.6)}Z',NIGHT,opacity=.28)
    s.path(f'M{f1(x-r*.68)} {f1(hy-r*.12)}Q{f1(x-r*.6)} {f1(hy-r*.62)} {f1(x-r*.14)} {f1(hy-r*.76)}',stroke=lighten(hair,.3),sw=r*.15)
    if hat: d=f'M{f1(x-r*1.06)} {f1(hy-r*.05)}C{f1(x-r*1.1)} {f1(hy-r*1.45)} {f1(x+r*1.1)} {f1(hy-r*1.45)} {f1(x+r*1.06)} {f1(hy-r*.05)}Z'; s.path(d,hat); s.path(f'M{f1(x+r*.25)} {f1(hy-r*1.05)}C{f1(x+r*.8)} {f1(hy-r*.95)} {f1(x+r*1.08)} {f1(hy-r*.6)} {f1(x+r*1.06)} {f1(hy-r*.05)}H{f1(x+r*.5)}Z',darken(hat,.22)); s.path(f'M{f1(x-r*.3)} {f1(hy-r*.06)}a{f1(r*.3)} {f1(r*.3)} 0 0 1 {f1(r*.6)} 0Z',hair); s.rect(x-r*1.1,hy-r*.2,r*2.2,r*.2,darken(hat,.3),r=r*.08); s.circle(x,hy-r*1.1,r*.13,darken(hat,.3))
def flowers(P):
    for x,y,q,z in P:
        s.path(f'M{x} {y}q{f1(z*.3)} {f1(z*1.1)} 0 {f1(z*2.6)}',stroke='#148a4e',sw=z*.34); s.path(f'M{x} {f1(y+z*2)}q{f1(z*1.2)} {f1(-z*.9)} {f1(z*1.7)} {f1(-z*.2)}q{f1(-z*.8)} {f1(z*.8)} {f1(-z*1.7)} {f1(z*.2)}Z','#148a4e')
        s.raw(f'<g fill="{q}">'+''.join(f'<circle cx="{f1(x+z*.72*cos(a*1.2566-1.57))}" cy="{f1(y+z*.72*sin(a*1.2566-1.57))}" r="{f1(z*.52)}"/>' for a in range(5))+'</g>'); s.circle(x,y,z*.42,'#ffd02e' if q!='#ffe14d' else '#ff8a3d')

def landscape(vis):
    """vis(x0,x1): is this part of the picture needed in this copy?"""
    s.rect(-2,-2,1604,640,s.grad('#1b5fd4','#2f97ee','#74d0f6','#c9f5e4'))
    if vis(0,300): s.circle(96,86,150,'#ffffff',opacity=.12); s.circle(96,86,104,'#ffffff',opacity=.2); s.circle(96,86,64,'#fff3b8')
    for x,y,w,o in ((330,140,250,.95),(60,250,190,.85),(1150,165,250,.95),(1545,250,250,.95),(1060,520,170,.9),(420,430,230,.9),(1390,545,250,.85)):
        if vis(x-w*.6,x+w*.6): cloud(x,y,w,o)
    # far mountains
    for P,q in (([(-60,560),(70,452),(150,520),(262,418),(372,540),(500,430),(640,560),(760,452),(880,540),(1010,424),(1130,545),(1236,440),(1330,515),(1450,398),(1560,520),(1660,440)],'#7f9cf0'),):
        for (x0,y0),(xp,yp),(x1,y1) in zip(P[0::2],P[1::2],P[2::2]):
            s.poly([(x0-90,650),(x0,y0),(xp,yp),(x1,y1),(x1+70,650)],q); s.poly([(xp,yp),(x1,y1),(x1+70,650),(xp+34,650),(xp+14,yp+70),(xp-16,yp+44)],darken(q,.3))
            h=y0-yp; s.poly([(xp,yp),(xp-(xp-x0)*.42,yp+(y0-yp)*.42),(xp-22,yp+h*.28),(xp-8,yp+h*.52),(xp+10,yp+h*.30),(xp+24,yp+h*.48),(xp+(x1-xp)*.40,yp+(y1-yp)*.40)],'#ffffff'); s.poly([(xp,yp),(xp+10,yp+h*.30),(xp+24,yp+h*.48),(xp+(x1-xp)*.40,yp+(y1-yp)*.40)],'#cfdcfb')
    # rolling fields behind the lake
    A=[(-40,600),(150,560),(360,606),(600,566),(840,604),(1060,558),(1300,600),(1480,560),(1640,590)]; d=smooth(A)+'V760H-40Z'
    s.path(d,'#8fdc7c')
    with clipped(d):
        s.path('M-40 640Q90 560 250 600L330 760H-40Z','#6ccf74'); s.path('M560 580Q700 560 860 620L900 760H520Z','#ffe066'); [s.path(f'M{590+k*46} {f0(560+k*3)}Q{560+k*52} 660 {540+k*62} 770',stroke='#f4b92e',sw=8) for k in range(7)]
        s.path('M1010 575Q1130 545 1270 610L1320 760H960Z','#b691f7'); [s.path(f'M{1050+k*40} {f0(556+k*7)}Q{1022+k*48} 660 {985+k*56} 770',stroke='#8a5be0',sw=9) for k in range(7)]
        s.path('M1330 600Q1470 545 1640 590V760H1300Z','#5fcf6e'); s.path('M250 602Q400 590 520 592L540 760H300Z','#a8e487'); [s.path(f'M{270+k*44} 600Q{262+k*50} 680 {270+k*54} 770',stroke='#7fcf62',sw=8) for k in range(6)]
    s.path(smooth(A),stroke='#c8f5a6',sw=6)
    B2=[(-40,655),(130,640),(330,668),(560,640),(800,668),(1000,650),(1240,668),(1440,640),(1640,660)]; s.path(smooth(B2)+'V800H-40Z','#3fb866'); s.path(smooth(B2),stroke='#8fe58a',sw=5)
    # woods and a village on the far shore
    for x,y,h in [(x,690+((x*7)%13),74+((x*13)%46)) for x in list(range(4,330,25))]:
        if vis(x-30,x+30): pine(x,y,h,'#157a5e' if x%2 else '#0f6655')
    for x,y,h in [(x,690+((x*7)%11),66+((x*17)%50)) for x in list(range(1392,1620,24))+[930,954,976,1335,1356]]:
        if vis(x-30,x+30): pine(x,y,h,'#157a5e' if x%2 else '#0f6655')
    for x,y,w,a,b in ((1040,690,64,'#ffb07a','#c8323f'),(1112,698,58,'#fff0c9','#e8663a'),(1186,688,70,'#ffd35c','#8b3fc0'),(1262,698,60,'#ff9fb8','#3a66d8'),(1320,690,46,'#ffffff','#d8323f')):
        if vis(x-50,x+50): house(x,y,w,a,b)
    # the lake
    L=[(180,742),(330,706),(560,712),(820,700),(1100,712),(1360,702),(1660,712)]; Lb=[(1660,850),(1400,850),(1130,860),(880,860),(640,860),(420,840),(250,790)]; dl=smooth(L)+smooth(Lb,start='L')+'Z'
    s.path(dl,s.grad('#7fdcf7','#2aa0ea','#1877d6'))
    with clipped(dl):
        for x,q in ((1040,'#ffb07a'),(1186,'#ffd35c'),(1262,'#ff9fb8')): s.path(f'M{x-20} 700h40l-6 40h-26Z',q,opacity=.45)
        for k in range(34):
            x,y=R.uniform(230,1600),R.uniform(716,808); w=R.uniform(26,92)*(.5+(y-700)/140)
            if vis(x,x+w): s.rect(x,y,w,5,'#d8f8ff',r=2.5,opacity=.75)
    s.path(smooth(L),stroke='#e9fbd0',sw=5)
    for x,y,h,a,b in ((332,777,54,'#ffffff','#ffc22e'),(1010,762,84,'#ff5f8f','#ffffff'),(1300,752,70,'#ffe14d','#ff8a3d'),(1478,782,96,'#ffffff','#8a6bff')):
        if vis(x-50,x+50): sail(x,y,h,a,b)
    # near meadow
    N=[(-40,800),(120,776),(320,806),(560,832),(800,816),(1040,838),(1290,812),(1480,828),(1640,800)]; dn=smooth(N)+'V1004H-40Z'
    s.path(dn,s.grad('#4fd06a','#2bb35f','#1c9c5a'))
    with clipped(dn):
        for k in range(9): x=-60+k*200; s.path(f'M{x} 1010Q{x+60} 900 {x+190} 800H{x+260}Q{x+140} 900 {x+110} 1010Z','#6fe07a',opacity=.5)
    s.path(smooth(N),stroke='#a9f08a',sw=7)

def gray(t):
    """the same drawing without its colors: each color becomes its lightness (luma), and every id gets a twin"""
    def g(m):
        h=m.group(0)[1:]; h=h if len(h)==6 else ''.join(z*2 for z in h); y=sum(w*int(h[i:i+2],16) for w,i in ((.299,0),(.587,2),(.114,4)))
        return '#%02x%02x%02x'%tuple(min(255,round(y*k)) for k in (.985,.992,1.02))
    t=re.sub(r'#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9A-Za-z_])',g,t); return re.sub(r'(id="|url\(#|href="#)([A-Za-z0-9_]+)',r'\1\2y',t)
def grab(fn,*a):
    o,d=s.out,s.defs; s.out,s.defs=[],[]; fn(*a); r=(''.join(s.out),''.join(s.defs)); s.out,s.defs=o,d; return r

# the leading edge of the color sheet, top to bottom
ANC=[(1012,-60),(988,108),(960,256),(916,396),(842,650),(806,800),(690,1050)]      # where rings, hand and basket hold it
BOW=[20,20,20,34,17,34]
hem=[];WD=[]
for (x0,y0),(x1,y1),bw in zip(ANC,ANC[1:],BOW):       # between two holds the edge bows back
    L=math.hypot(x1-x0,y1-y0); nx,ny=(y1-y0)/L,-(x1-x0)/L; qx,qy=(x0+x1)/2+nx*bw*2,(y0+y1)/2+ny*bw*2; m=max(8,int(L/11))
    for k in range(m): u=k/m; hem.append(((1-u)**2*x0+2*u*(1-u)*qx+u*u*x1,(1-u)**2*y0+2*u*(1-u)*qy+u*u*y1)); WD.append(13+(9+bw*.35)*sin(math.pi*u)**.8)
hem.append(ANC[-1]); WD.append(13)
def qmark(B):
    """a question mark painted on the balloon"""
    X,Y,r0=B; x,y=on(B,.50,-4); s.label(x,y+r0*.14,'?',size=r0*1.42,color='#ffffff',weight=900)
def extras(vis):
    for a in ((1276,106,196,['#ff5f8f','#ffe14d','#8a6bff'],'swirl'),(1448,262,214,['#ffffff','#ff6a3d','#1fbfa8','#ffe14d'],'zig'),(1546,66,118,['#ffcf33','#ff5f8f'],'stripe'),(1335,480,104,['#8a6bff','#ffffff','#ff6ec7','#ffe14d'],'belt'),(1150,478,78,['#ff7a3d','#ffe9b0'],'stripe'),(1540,545,70,['#ff5f8f','#ffffff'],'stripe'),
              (190,318,238,['#c8323f','#a51f38'],'stripe',qmark),(40,520,84,['#ffe14d','#3a66f2'],'stripe')):
        if vis(a[0]-a[2]/2,a[0]+a[2]/2): balloon(*a)
    FL=['#ff5fa8','#ffffff','#ffe14d','#b68bff','#ff7a4d']
    P=[(62,850),(150,872),(258,846),(352,832),(476,842),(500,880),(462,886),(74,884),(560,866),(530,836),(850,976),(900,944),(948,984),(990,942),(1022,986),(1100,960),(1180,985),(1296,846),(1500,850),(1440,846)]
    flowers([(x,y,FL[k%5],(6.5 if y<900 else 10.5)) for k,(x,y) in enumerate(P) if vis(x-20,x+20)])
    # the crowd, seen from behind
    for x,y,h,sh,ha,sk,arm,st,hat,stp in (
        (112,940,150,'#ff8a3d','#3a2418','#c68642',((-1,-.10,-.20,-.05,-.50),),'short',None,None),(208,950,190,'#8a6bff','#1d1238','#5c3a26',None,'afro',None,None),(306,934,122,'#ffe14d','#a5551f','#f1c19b',((-1,-.10,-.2,-.08,-.46),(1,.12,-.2,.14,-.46)),'tails',None,None),(404,948,178,'#2ec4b6','#5a3420','#e0a47c',((1,.20,-.10,.26,-.42),),'short','#ff5f8f','#ffffff'),
        (1266,1012,172,'#ff5f8f','#5a3420','#f1c19b',((-1,-.05,-.24,-.03,-.62),),'long',None,None),(1470,1012,146,'#ffe14d','#1d1238','#8d5a3b',((1,.10,-.22,.05,-.50),(-1,-.10,-.22,-.05,-.50)),'bun',None,None),(1368,1012,206,'#3a66f2','#a5551f','#f1c19b',None,'short','#ffcf33','#8fc6ff'),
        (1566,1012,194,'#ff7a3d','#1d1238','#5c3a26',((-1,-.13,-.16,-.12,-.5),),'afro',None,None)):
        if vis(x-h*.6,x+h*.6): fan(x,y,h,sh,ha,sk,arm,st,hat,stp)
everything=lambda f:(landscape(f),extras(f))
b1,d1=grab(everything,lambda a,b:a<1010); b2,d2=grab(everything,lambda a,b:b>690)
s.defs.append(gray(d1)); s.raw(gray(b1))
# the white border of the old photo: only the gray side still has it
def deckle(x0,y0,x1,y1,n,amp,ph=0):
    return [(x0+(x1-x0)*k/n+(amp*(k%2) if x0==x1 else 0),y0+(y1-y0)*k/n+(amp*(k%2) if y0==y1 else 0)) for k in range(n+1)]
FR='M-4 -4H1100V26H34V900H1100V1004H-4Z'
s.path(FR,'#f4f3f7'); s.path('M34 900V26H1100',stroke='#6e6e7a',sw=4,opacity=.55,cap='butt')
for fy in (0,1):
    s.raw('<g transform="translate(0 1000) scale(1 -1)">' if fy else '<g>'); s.path('M-4 -4H92L-4 92Z','#3a2a86'); s.path('M-4 -4H92L78 10H10V78L-4 92Z','#5b45c4'); s.path('M80 14L14 80',stroke='#8f7bf0',sw=4,dash='9 7'); s.raw('</g>')
s.label(286,952,'gray photo',size=52,color='#33333f',weight=800)
SHEET=ps(hem+[(1700,1040),(1700,-40)])
s.defs.append(d2); s.raw(f'<g clip-path="{s.clip(chr(60)+"path d="+chr(34)+SHEET+chr(34)+"/>")}">'+b2)
# folds fan out from every place where the sheet is held, so that it looks like thin see-through film
for nm,q in (('w','#ffffff'),('n','#0b2f7a')):
    s.defs.append(f'<linearGradient id="vc1f{nm}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{q}" stop-opacity="1"/><stop offset=".45" stop-color="{q}" stop-opacity=".55"/><stop offset="1" stop-color="{q}" stop-opacity="0"/></linearGradient><path id="vc1{nm}" d="M0 0Q50 -2 100 -10V10Q50 6 0 0Z" fill="url(#vc1f{nm})"/>')
def wedge(x,y,ang,L,w,q,o): s.raw(f'<use href="#vc1{"n" if q==NIGHT else "w"}" transform="translate({f1(x)} {f1(y)}) rotate({f1(ang)}) scale({L/100:.2f} {w/20:.2f})" opacity="{o:.2f}"/>')
for (x,y),F in zip(ANC[1:6],(((-40,230,40,.5),(-8,360,46,.42),(24,260,40,.5),(54,190,30,.42)),((-36,220,36,.46),(2,330,46,.4),(34,230,38,.5)),((-42,210,36,.46),(-4,300,42,.4),(34,240,38,.46),(62,200,30,.42)),((-52,210,34,.5),(-20,280,42,.44),(14,300,44,.44),(44,240,38,.5)),((-30,190,30,.42),(8,270,40,.38),(44,240,36,.46)))):
    for g,L,w,o in F: wedge(x,y,g,L,w,'#ffffff',o); wedge(x+2,y+3,g+8,L*.8,w*.55,NIGHT,o*.7)
for off,w,o in ((330,40,.08),(480,64,.07)): s.path(ps([(x+off+30*sin(y/170),y) for x,y in hem[::3]]+[(x+off+w+30*sin(y/150+.5),y) for x,y in hem[::3]][::-1]),'#ffffff',opacity=o)
s.raw('</g>')

# ================================================================== the hem of the sheet: the film rolls over, so its color is twice as strong here
i=s._id(); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="1000"><stop offset="0" stop-color="#1560e8"/><stop offset=".40" stop-color="#22a4f5"/><stop offset=".52" stop-color="#7f8df8"/><stop offset=".585" stop-color="#4fcf62"/><stop offset=".68" stop-color="#35bf5c"/><stop offset=".725" stop-color="#1e9cf0"/><stop offset=".80" stop-color="#1878e0"/><stop offset=".84" stop-color="#2fc25e"/><stop offset="1" stop-color="#17a356"/></linearGradient>'); HG=f'url(#{i})'
def norm(P):
    out=[]
    for k in range(len(P)): a,b=P[max(0,k-1)],P[min(len(P)-1,k+1)]; L=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; out.append(((b[1]-a[1])/L,-(b[0]-a[0])/L))
    return out
nn=norm(hem); side=lambda f:[(x+nx*w*f,y+ny*w*f) for (x,y),(nx,ny),w in zip(hem,nn,WD)]
s.path(ps(side(1)+[(x+nx*(w+12),y+ny*(w+12)) for (x,y),(nx,ny),w in zip(hem,nn,WD)][::-1]),NIGHT,opacity=.26)
s.path(ps(hem+side(1)[::-1]),HG); s.path(ps(side(.58)+side(1)[::-1]),NIGHT,opacity=.2); s.path(ps(side(.10)+side(.36)[::-1]),'#ffffff',opacity=.72)
s.path('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in hem),stroke='#0b3f7a',sw=3,opacity=.35)

# ================================================================== the hero: a balloon stitched from color photos
HB=(640,114,288); HX,HY,HR=HB; rm=prof(1)[0]*HR; MY=HY+prof(1)[1]*HR
GORE=['#ff4f7d','#ff8436','#ffb92e','#ffe04a','#62d978','#1fc3ae','#2f95ff','#7b5cf5','#e254d2']
def Cc(x,y,r,q,ry=None,n=12): return (q,[(x+r*cos(2*math.pi*k/n),y+(ry or r)*sin(2*math.pi*k/n)) for k in range(n)])
def Rr(x0,y0,x1,y1,q): return (q,[(x0,y0),((x0+x1)/2,y0),(x1,y0),(x1,y1),((x0+x1)/2,y1),(x0,y1)])
def Tr(x,y,w,h,q): return [(q,[(x-w/2,y),(x,y-h),(x+w/2,y)]),(darken(q,.25),[(x,y-h),(x+w/2,y),(x+w*.06,y)])]
SK='#4db5ff'
PH=dict(
 meadow=[Rr(0,0,1,1,SK),Cc(.68,.24,.13,'#ffffff',.08),Cc(.80,.27,.10,'#ffffff',.07),('#5ad164',[(0,.62),(.3,.54),(.6,.58),(1,.66),(1,1),(0,1)]),Rr(.29,.48,.37,.74,'#7a4a2a'),Cc(.33,.40,.19,'#1f9a4c')],
 beach=[Rr(0,0,1,1,'#7ad6ff'),Rr(0,.42,1,.68,'#1f8fe0'),('#ffe09a',[(0,.72),(.5,.62),(1,.66),(1,1),(0,1)]),Rr(.60,.40,.635,.84,'#ffffff'),('#ff4f6a',[(.38,.46),(.44,.32),(.62,.25),(.80,.32),(.86,.46)]),Cc(.18,.2,.11,'#fff3a8')],
 sunset=[Rr(0,0,1,1,'#ff7d4a'),Rr(0,.34,1,.66,'#ffb54d'),Cc(.5,.55,.2,'#fff2a8'),('#7a3f9e',[(0,.62),(.25,.54),(.5,.66),(.8,.56),(1,.62),(1,1),(0,1)])],
 forest=[Rr(0,0,1,1,'#9fe0ff'),Rr(0,.72,1,1,'#3fb55f')]+Tr(.24,.84,.42,.62,'#138a5a')+Tr(.74,.86,.44,.7,'#138a5a')+Tr(.5,.92,.4,.54,'#1fa468'),
 city=[Rr(0,0,1,1,'#7fcdff'),Rr(.08,.34,.34,1,'#ff8f6a'),Rr(.38,.18,.62,1,'#ffd166'),Rr(.66,.44,.94,1,'#c86fb0')]+[Rr(.13+.1*a,.42+.16*b,.18+.1*a,.51+.16*b,'#fff6cf') for a in (0,1) for b in (0,1,2)]+[Rr(.43+.1*a,.27+.16*b,.48+.1*a,.36+.16*b,'#ffffff') for a in (0,1) for b in (0,1,2,3)],
 peak=[Rr(0,0,1,1,SK),('#8390d8',[(.02,.8),(.46,.2),(.96,.8)]),('#5f6bb8',[(.46,.2),(.96,.8),(.54,.8)]),('#ffffff',[(.46,.2),(.32,.4),(.42,.38),(.48,.46),(.55,.37),(.62,.40)]),('#4cc46a',[(0,.76),(.5,.7),(1,.78),(1,1),(0,1)])],
 desert=[Rr(0,0,1,1,'#74d2ff'),('#ffb04d',[(0,.6),(.3,.48),(.62,.62),(1,.52),(1,1),(0,1)]),('#e8863a',[(0,.8),(.4,.66),(.62,.62),(.8,.76),(1,.7),(1,1),(0,1)]),Rr(.68,.30,.77,.72,'#2f9e5a'),Rr(.56,.42,.70,.49,'#2f9e5a'),Rr(.56,.34,.62,.46,'#2f9e5a')],
 lavender=[Rr(0,0,1,1,'#8ad8ff'),Rr(0,.44,1,1,'#a77cf0')]+[('#6f45cf',[(.42+.04*a,.44),(.48+.04*a,.44),(-.35+.42*a+.18,1),(-.35+.42*a,1)]) for a in range(5)]+[Cc(.78,.2,.1,'#fff3a8')],
 canola=[Rr(0,0,1,1,SK),Rr(0,.5,1,1,'#ffd02e'),('#f2a516',[(0,.72),(1,.62),(1,.70),(0,.82)]),Cc(.3,.22,.14,'#ffffff',.08),('#2f9e4f',[(0,.5),(.2,.44),(.5,.48),(.8,.43),(1,.5)])],
 sail=[Rr(0,0,1,1,'#9be1ff'),Rr(0,.56,1,1,'#1674cf'),('#ffffff',[(.48,.14),(.48,.62),(.16,.62)]),('#ff4f6a',[(.54,.22),(.54,.62),(.82,.62)]),('#ffffff',[(.12,.68),(.9,.68),(.76,.82),(.26,.82)])],
 barn=[Rr(0,0,1,1,'#63c1ff'),('#57c95f',[(0,.68),(.5,.62),(1,.70),(1,1),(0,1)]),Rr(.22,.44,.78,.82,'#e23b3b'),('#8c1f2f',[(.14,.46),(.28,.22),(.72,.22),(.86,.46)]),Rr(.41,.56,.59,.82,'#ffffff')],
 autumn=[Rr(0,0,1,1,'#a9e4ff'),Rr(0,.78,1,1,'#c98a3f'),Rr(.24,.6,.3,.84,'#6a3f22'),Rr(.7,.6,.76,.84,'#6a3f22'),Cc(.27,.44,.23,'#ff7a2e'),Cc(.73,.46,.22,'#e8452f'),Cc(.52,.62,.15,'#ffbe2e')],
 road=[Rr(0,0,1,1,'#6cc6ff'),Rr(0,.46,1,1,'#64c95f'),('#6b6f8a',[(.45,.46),(.55,.46),(.96,1),(.04,1)]),('#ffffff',[(.49,.54),(.51,.54),(.525,.64),(.475,.64)]),('#ffffff',[(.47,.74),(.53,.74),(.55,.92),(.45,.92)]),Cc(.82,.36,.12,'#1f9a4c')],
 flower=[Rr(0,0,1,1,'#2fae6a')]+[Cc(.5+.24*cos(a*1.2566-1.57),.48+.24*sin(a*1.2566-1.57),.17,'#ff5fa8') for a in range(5)]+[Cc(.5,.48,.15,'#ffe14d')],
 snow=[Rr(0,0,1,1,'#7fbcff'),('#f4fbff',[(0,.62),(.4,.54),(1,.68),(1,1),(0,1)])]+Tr(.32,.8,.36,.6,'#1c7a5f')+Tr(.7,.9,.38,.58,'#1c7a5f'),
 river=[Rr(0,0,1,1,'#84d6ff'),Rr(0,.4,1,1,'#4fc265'),('#1f8fe0',[(.52,.4),(.60,.4),(.50,.58),(.80,.76),(.62,1),(.18,1),(.50,.76),(.34,.58)]),Cc(.18,.4,.14,'#1f9a4c'),Cc(.86,.42,.14,'#1f9a4c')])
WALL=[['sail','meadow','city','flower','snow','autumn','canola','beach','forest'],
      ['forest','beach','lavender','barn','sail','sunset','autumn','meadow','desert'],
      ['meadow','peak','flower','river','sunset','barn','desert','canola','sail'],
      ['snow','road','forest','sail','autumn','meadow','city','lavender','peak']]
ROWS=[(.305,.402),(.409,.506),(.513,.606),(.708,.800)]
out=strip(HB,-90,90,0,1,26)
for sx in (-1,-.5,.5,1): s.path(f'M{f1(HX+sx*rm*.96)} {f1(MY)}L{f1(HX+sx*112)} 772',stroke='#ffe9b8' if sx<0 else '#e0bd80',sw=5.5)
for i in range(9): s.path(strip(HB,-90+20*i,-70+20*i,0,1,26),GORE[i])
for j,(va,vb) in enumerate(ROWS):
    for i in range(9):
        mp=lambda a,b:on(HB,va+(vb-va)*b,-90+20*i+20*a)
        def quad(m,n=4): return [mp(m+(1-2*m)*k/n,m) for k in range(n+1)]+[mp(1-m,1-m)]+[mp(1-m-(1-2*m)*k/n,1-m) for k in range(1,n+1)]
        s.path(ps(quad(.07)),'#ffffff')
        for q,P in PH[WALL[j][i]]: s.path(ps([mp(.15+.70*max(0,min(1,a)),.15+.70*max(0,min(1,b))) for a,b in P]),q)
for i in range(1,9): s.path('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in [on(HB,.05+.95*k/26,-90+20*i) for k in range(27)]),stroke='#ffffff',sw=2.6,dash='7 6',opacity=.75)
with clipped(out):
    s.path(strip(HB,34,92,0,1,26),NIGHT,opacity=.13); s.path(strip(HB,60,92,0,1,26),NIGHT,opacity=.18); s.path(strip(HB,-92,-80,0,1,26),'#ffffff',opacity=.18); s.path(strip(HB,-64,-55,.36,.59,12),'#ffffff',opacity=.30)
# the ribbon round its belly
BND='#14256b'; s.path(strip(HB,-90,90,.612,.702,6),BND); s.path(strip(HB,-90,90,.612,.622,6),YEL); s.path(strip(HB,-90,90,.692,.702,6),YEL); s.path(strip(HB,48,92,.612,.702,6),NIGHT,opacity=.35)
x,y=on(HB,.657,0); s.label(x,y+6,'2,688 color photos',size=50,color='#ffffff',weight=800)

# ropes and rings that tie the sheet to the balloon
def rope(x0,y0,x1,y1,sag=10):
    d=f'M{f1(x0)} {f1(y0)}Q{f1((x0+x1)/2)} {f1((y0+y1)/2+sag)} {f1(x1-9)} {f1(y1)}'; s.path(d,stroke='#a8661f',sw=9); s.path(d,stroke='#ffd766',sw=5.5); s.circle(x1+3,y1,10,'#0b3f7a'); s.circle(x1+3,y1,11,'none',stroke='#a8661f',sw=9); s.circle(x1+3,y1,11,'none',stroke='#ffe14d',sw=5.5)
for (x0,y0),(x1,y1) in ((on(HB,.49,86),ANC[1]),(on(HB,.60,86),ANC[2]),(on(HB,.72,86),ANC[3])): rope(x0,y0,x1,y1); s.circle(x0,y0,6.5,'#fff3c4')

# ================================================================== Chip the balloonist, with one hand on the sheet and the other on the chin
CX,CY,CS=640,690,190; CK=CS/200; CC='#ffc72e'
s.ellipse(HX,560,150,70,glow('#ffd35c',.75)); s.path(f'M{HX-26} 566C{HX-46} 534 {HX-14} 512 {HX} 484C{HX+14} 512 {HX+46} 534 {HX+26} 566Z','#ff8a2e'); s.path(f'M{HX-14} 566C{HX-26} 540 {HX-8} 526 {HX} 502C{HX+8} 526 {HX+26} 540 {HX+14} 566Z','#fff3b0')
s.path(f'M{f1(HX-rm-1)} {f1(MY-2)}Q{HX} {f1(MY-16)} {f1(HX+rm+1)} {f1(MY-2)}L{f1(HX+rm*.82)} {f1(MY+27)}Q{HX} {f1(MY+18)} {f1(HX-rm*.82)} {f1(MY+27)}Z',PINK); s.path(f'M{f1(HX+rm*.3)} {f1(MY-8)}L{f1(HX+rm+1)} {f1(MY-2)}L{f1(HX+rm*.82)} {f1(MY+27)}L{f1(HX+rm*.25)} {f1(MY+22.5)}Z',darken(PINK,.25)); s.path(f'M{f1(HX-rm*.86)} {f1(MY+5)}Q{f1(HX-rm*.3)} {f1(MY-4)} {f1(HX+rm*.2)} {f1(MY-3)}',stroke='#ffc4ea',sw=4)
s.chip(CX,CY,CS,arms=False,mood='think',color=CC,shoes=VIO,shadow=False,look=(-6,-4))
with s.at(CX,CY,CK):          # flying cap with goggles
    cap='M-104 -70C-112 -146 -60 -158 0 -158S112 -146 104 -70L84 -84Q0 -96 -84 -84Z'
    s.path('M-104 -78C-122 -40 -118 -6 -98 14C-84 2 -84 -40 -86 -86Z','#7a3f9e'); s.path('M104 -78C122 -40 118 -6 98 14C84 2 84 -40 86 -86Z','#4f2378')
    s.path(cap,'#8d4bb8')
    with clipped(cap): s.path('M30 -170C70 -140 74 -100 60 -70H130V-170Z','#5f2c86'); s.path('M0 -168V-86',stroke='#b57ae0',sw=5,dash='9 7')
    s.path('M-88 -128C-76 -140 -58 -146 -36 -148',stroke='#c79af0',sw=7); s.rect(-108,-122,216,17,'#2b1a55',r=8)
    for gx in (-36,36): s.circle(gx,-114,31,'#e8b23a'); s.circle(gx,-114,31,'none',stroke='#ffe08a',sw=4); s.circle(gx,-114,22,'#1c3c86'); s.path(f'M{gx-22} -114a22 22 0 0 1 36 -17L{gx-10} -96a22 22 0 0 1 -12 -18Z','#6fc8ff')
    s.rect(-8,-120,16,11,'#e8b23a',r=4)
# the basket
BT,BB,W0,W1=768,922,128,108; bk=f'M{CX-W0} {BT}H{CX+W0}L{CX+W1} {BB-14}Q{CX+W1-3} {BB} {CX+W1-18} {BB}H{CX-W1+18}Q{CX-W1+3} {BB} {CX-W1} {BB-14}Z'
s.ellipse(CX+10,BB+4,W1*.98,13,NIGHT,opacity=.28); s.path(bk,'#c47a3c')
with clipped(bk):
    a='';b=''
    for j in range(9):
        for i in range(-7,8):
            x,y=CX+i*19+(9.5 if j%2 else 0),BT+8+j*17; d=f'M{f1(x-8)} {f1(y)}q8 -5 16 0v10q-8 5 -16 0Z'
            if (i+j)%2: a+=d
            else: b+=d
    s.path(a,'#e6a55c'); s.path(b,'#a8602c'); s.path(f'M{CX+34} {BT}Q{CX+52} {BT+70} {CX+40} {BB}H{CX+W0+4}V{BT}Z',NIGHT,opacity=.22)
def sack(x,y,q='#fff0c9'):
    s.line(x,y-34,x,y-72,'#ffe9b8',5); s.path(f'M{x-13} {y-46}Q{x} {y-36} {x+13} {y-46}L{x+9} {y-32}H{x-9}Z',q); d=f'M{x-9} {y-32}H{x+9}Q{x+27} {y-24} {x+26} {y+4}V{y+22}Q{x+26} {y+34} {x+12} {y+34}H{x-12}Q{x-26} {y+34} {x-26} {y+22}V{y+4}Q{x-27} {y-24} {x-9} {y-32}Z'; s.path(d,q)
    with clipped(d): s.rect(x-30,y-4,60,11,PINK); s.rect(x-30,y+13,60,11,PINK); s.path(f'M{x+6} {y-34}Q{x+16} {y} {x+8} {y+36}H{x+30}V{y-34}Z',NIGHT,opacity=.2)
    s.rect(x-12,y-37,24,8,VIO,r=4)
sack(CX-88,866); sack(CX+88,866)
s.rect(CX-W0-12,BT-15,2*W0+24,32,'#8a6bff',r=16); s.rect(CX+30,BT-15,W0-18,32,'#6446d6',r=16); s.rect(CX-W0+4,BT-9,150,8,'#c3b0ff',r=4)
for x in (CX-W0+10,CX+W0-10): s.circle(x,BT+1,8,'#ffe14d')
# arms: right hand gathers the hem, left hand on the chin
HX2,HY2=852,652; rope(766,806,*ANC[5],sag=12)
s.arm(CX+.47*CS,CY+.10*CS,CX+.80*CS,CY+.12*CS,HX2,HY2,CS,CC); s.glove(HX2,HY2,CS*1.12)
s.path(f'M{HX2-4} {HY2-17}q16 -6 24 4M{HX2-2} {HY2-6}q17 -4 23 5M{HX2-2} {HY2+6}q14 0 19 6',stroke='#d9d3ee',sw=4)
s.arm(CX-.47*CS,CY+.10*CS,CX-.80*CS,CY+.56*CS,CX-.215*CS,CY+.262*CS,CS,CC); s.glove(CX-.215*CS,CY+.262*CS,CS*1.12); s.path(f'M{f1(CX-.20*CS)} {f1(CY+.24*CS)}q{f1(.05*CS)} {f1(-.03*CS)} {f1(.10*CS)} {f1(-.012*CS)}',stroke='#ffffff',sw=.075*CS)
# what Chip wonders
for dx,dy,q,o in ((6,10,NIGHT,.22),(0,0,'#ffffff',None)):
    s.raw(f'<g transform="translate({dx} {dy})"'+(f' opacity="{o}"' if o else '')+'>'); s.rect(252,556,276,146,q,r=40); s.path('M508 640Q530 664 556 668Q524 684 488 672Z',q); s.raw('</g>')
s.label(390,598,'any color?',size=44,color=INK,weight=800)
for k,q in enumerate(('#ff4a55','#ff9a2e','#ffd21f','#2fc46a','#2f8fff','#9a5cf5')):
    x=290+k*40; s.path(f'M{x-14} 646a14 14 0 1 1 28 0Q{x+13} 655 {x+5} 667H{x-5}Q{x-13} 655 {x-14} 646Z',q); s.path(f'M{x+3} 632.5a14 14 0 0 1 11 13.5Q{x+13} 655 {x+5} 667H{x}Q{x+8} 652 {x+3} 632.5Z',darken(q,.24)); s.path(f'M{x-8} 645q1 -6 6 -8',stroke='#ffffff',sw=3.5); s.rect(x-4.5,672,9,8,'#a8602c',r=2)
def slip(x,y,text,fill,tie,size=44,rot=0):
    """a luggage label on a string: names a thing and its color"""
    w=text_w(text,size,800)+92; h=78; d=f'M{f1(x+30)} {y-h/2}H{f1(x+w-14)}Q{f1(x+w)} {y-h/2} {f1(x+w)} {y-h/2+14}V{y+h/2-14}Q{f1(x+w)} {y+h/2} {f1(x+w-14)} {y+h/2}H{f1(x+30)}L{f1(x)} {y+14}V{y-14}Z'
    s.path(f'M{tie[0]} {tie[1]}Q{f1((tie[0]+x)/2)} {f1((tie[1]+y)/2+16)} {f1(x+24)} {y}',stroke='#ffe9b8',sw=5)
    s.raw(f'<g transform="rotate({rot} {f1(x+26)} {y})">')
    with s.at(6,9): s.path(d,NIGHT,opacity=.25)
    s.path(d,fill); s.path(f'M{f1(x+30)} {y+h/2}L{f1(x)} {y+14}V{y+4}L{f1(x+32)} {y+h/2-11}H{f1(x+w)}Q{f1(x+w)} {y+h/2} {f1(x+w-14)} {y+h/2}Z',darken(fill,.3)); s.path(f'M{f1(x+44)} {y-h/2+9}H{f1(x+w*.55)}',stroke=lighten(fill,.35),sw=5); s.circle(x+26,y,10,'#ffffff'); s.circle(x+26,y,5.5,darken(fill,.4)); s.label(x+w/2+14,y-2,text,size=size,color='#ffffff',weight=800); s.raw('</g>')
slip(986,362,'sky: blue','#1450c8',(ANC[3][0]+14,ANC[3][1]-4),rot=-3); slip(862,868,'grass: green','#0c7a48',(ANC[5][0]+14,ANC[5][1]+2),rot=3)
s.save('/home/user/sky-book/art/virginia-cheng-1.svg')
