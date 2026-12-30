import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
import re
# A street race a few seconds after the start. Everything on the road stands in one real perspective:
# 100 riders, exactly 6 robots out in front with piles of the same newspaper, and 94 people behind them.
s=Scene('indiana-menczer-1','peach-sky',title='Six robots lead a huge crowd of cyclists',
  desc='A sunny street race seconds after the start. Six blue robots on bicycles, loaded with tall piles of the same newspaper, ride out in front. Behind them a huge crowd of people streams out under a yellow start arch and catches the papers that blow back. Chip films the whole race with a big movie camera from the top of a ladder.')
c=s.c; cos,sin,pi,rad=math.cos,math.sin,math.pi,math.radians
INK='#2f1233'; Y,YD,YL='#ffd23f','#e39a1a','#fff0b0'; RED='#e8364f'
def num(v):
    a='%.1f'%v; a=a[:-2] if a.endswith('.0') else a; a='0' if a=='-0' else a; return a.replace('0.','.',1) if a.startswith(('0.','-0.')) else a
def mini(d):
    """the same path in short relative numbers, to keep the file small (hand-written lower-case paths pass unchanged)"""
    if re.search('[a-y]',d): return d
    o=''; x=y=X=Y0=0.0
    for cm,ar in re.findall('([A-Z])([^A-Z]*)',d):
        v=[float(q) for q in re.findall(r'-?\d*\.?\d+',ar)]
        if cm=='Z': o+='z'; x,y=X,Y0; continue
        for i in range(0,len(v),{'M':2,'L':2,'Q':4,'C':6,'A':7,'H':1,'V':1}[cm]):
            g=v[i:i+{'M':2,'L':2,'Q':4,'C':6,'A':7,'H':1,'V':1}[cm]]
            if cm=='H': n=[round(g[0]-x,1)]; x+=n[0]
            elif cm=='V': n=[round(g[0]-y,1)]; y+=n[0]
            else:
                e=g[5:] if cm=='A' else g; n=[round(q-(x,y)[j%2],1) for j,q in enumerate(e)]; x,y=round(x+n[-2],1),round(y+n[-1],1)
                if cm=='A': n=g[:5]+n
            st=''
            for q in n: w=num(q); st+=w if (not st or w[0]=='-') else ' '+w
            o+=('M' if (cm=='M' and not o) else cm.lower())+st
            if cm=='M' and i==0: X,Y0=x,y
    return o
def path(d,fill='none',stroke=None,sw=0,cap='round',dash=None,opacity=None):
    s.raw(f'<path d="{mini(d)}"'+('' if fill=='none' else f' fill="{fill}"')+(f' stroke="{stroke}" stroke-width="{num(sw)}"'+('' if cap=='round' else f' stroke-linecap="{cap}"') if stroke else '')+(f' stroke-dasharray="{dash}"' if dash else '')+(f' opacity="{opacity}"' if opacity is not None else '')+'/>'); return s
s.path=path; s.raw('<g fill="none" stroke-linecap="round" stroke-linejoin="round">')

# ------------------------------------------------------------------ camera: just above the heads, ahead of the race, looking back at it
PHI,F,PX,HY,H=rad(58),1300,800,272,3.65
FX,FZ,RX,RZ=-sin(PHI),cos(PHI),cos(PHI),sin(PHI)
def P(X,Y,Z): d=X*FX+Z*FZ; return PX+F*(X*RX+Z*RZ)/d, HY+F*(H-Y)/d
def K(X,Z): return F/(X*FX+Z*FZ)
def inv(x,y): d=F*H/(y-HY); r=(x-PX)*d/F; return r*RX+d*FX, r*RZ+d*FZ      # canvas point on the ground -> world
def fm(p): return f'{f1(p[0])} {f1(p[1])}'
def pl(p): return 'M'+'L'.join(map(fm,p))+'Z'
def quad(p,fill,**k): return s.path(pl([P(*q) for q in p]),fill,**k)
D1,D2=2.0,11.0                                   # near and far edge of the road
XA=-19.5                                         # the start arch stands here

# ------------------------------------------------------------------ one newspaper design, used for every copy in the picture
def page(i,base,line,tone):
    m=lambda q: mix(q,'#6a2a5c',tone)
    s.defs.append(f'<g id="{i}"><path d="M0 2Q50 -6 100 2V130Q50 138 0 130Z" fill="{base}"/><path d="M8 11H92V37H8Z" fill="{m(RED)}"/><path d="M15 26L24 18L32 30L41 17L50 30L59 18L68 30L77 19L85 26" fill="none" stroke="#fff" stroke-width="5"/>'
      f'<path d="M8 46H58V92H8Z" fill="{m("#3d2a78")}"/><circle cx="33" cy="69" r="17" fill="{m(Y)}"/><g fill="{m(YD)}"><circle cx="27" cy="63" r="5"/><circle cx="40" cy="67" r="4"/><circle cx="31" cy="77" r="4"/></g><path d="M66 50H92M66 62H92M66 74H92M66 86H84M8 102H92M8 113H92M8 123H64" fill="none" stroke="{line}" stroke-width="5"/></g>')
page('indmen1f','#fffdf6','#cfb3c0',0); page('indmen1g','#efd8d2','#b897a8',.28)
s.defs.append('<g id="indmen1b"><path d="M0 2Q50 -6 100 2V130Q50 138 0 130Z" fill="#fff6ea"/><path d="M8 14H92M8 25H70M8 40H44M8 51H44M8 62H44M8 73H44M8 112H92M8 123H80" fill="none" stroke="#cfb3c0" stroke-width="5"/><path d="M52 36H92V78H52Z" fill="#8fd8c4"/><path d="M8 84H92V104H8Z" fill="#ffb27a"/></g>')
def use(i,a,b,cc,d,e,f): s.raw(f'<use href="#{i}" transform="matrix({a:.3f} {b:.3f} {cc:.3f} {d:.3f} {f1(e)} {f1(f)})"/>')
def paper(x,y,w,rot_=0,sk=.12,i='indmen1f'):
    """one folded page, w wide, held or falling; x,y = the middle of its bottom edge"""
    a=rad(rot_); k=w/100; ux,uy=cos(a)*k,sin(a)*k; vx,vy=-sin(a+sk)*k,cos(a+sk)*k; use(i,ux,uy,vx,vy,x-50*ux-132*vx,y-50*uy-132*vy)
def flyer(x,y,w,yaw,pitch,roll,fold=.75):
    """an open newspaper gliding like a bird: two wings hinged at the fold"""
    def T(p):
        a,b,q=p; a,q=a*cos(yaw)+q*sin(yaw),-a*sin(yaw)+q*cos(yaw); b,q=b*cos(pitch)-q*sin(pitch),b*sin(pitch)+q*cos(pitch); return a*cos(roll)-b*sin(roll),a*sin(roll)+b*cos(roll)
    k=w/100; o=T((0,-66,0)); dn=T((0,66,0)); v=((dn[0]-o[0])/132*k,(dn[1]-o[1])/132*k)
    for sg,i in ((-1,'indmen1b'),(1,'indmen1f')):
        e=T((sg*100*cos(fold),-66,100*sin(fold))); u=((e[0]-o[0])/100*k,(e[1]-o[1])/100*k)
        if i=='indmen1b': use(i,-u[0],-u[1],*v,x+o[0]*k+100*u[0],y+o[1]*k+100*u[1])
        else: use('indmen1f' if u[0]>.25*k else 'indmen1g',*u,*v,x+o[0]*k,y+o[1]*k)
    s.path(f'M{f1(x+o[0]*k)} {f1(y+o[1]*k)}L{f1(x+dn[0]*k)} {f1(y+dn[1]*k)}',stroke='#b897a8',sw=round(max(1.2,w*.025),1))

# ------------------------------------------------------------------ riders: a small 3D skeleton, projected and drawn as flat shapes
class Body:
    """local frame of one rider: u forward, v up, w to the rider's left (away from us)"""
    def __init__(b,X,Z,sc=1,psi=0,roll=0): b.X,b.Z,b.sc,b.psi,b.roll=X,Z,sc,psi,roll; b.k=K(X,Z)*sc
    def W(b,u,v,w):
        r=b.roll; v,w=v*cos(r)-w*sin(r),v*sin(r)+w*cos(r); return b.X+b.sc*(u*cos(b.psi)-w*sin(b.psi)),b.sc*v,b.Z+b.sc*(u*sin(b.psi)+w*cos(b.psi))
    def __call__(b,u,v,w=0): return P(*b.W(u,v,w))
    def kk(b,u): x,y,z=b.W(u,0,0); return K(x,z)*b.sc
def ell(b,u,v,w,r):
    """a wheel: a circle in the plane of the bike, seen as an ellipse"""
    a,a2,o,e=b(u+r,v,w),b(u-r,v,w),b(u,v,w),b(u,v+r,w); A=((a[0]-a2[0])/2,(a[1]-a2[1])/2); B=(e[0]-o[0],e[1]-o[1]); C=((a[0]+a2[0])/2,(a[1]+a2[1])/2)
    p,q,t=A[0]**2+B[0]**2,A[0]*A[1]+B[0]*B[1],A[1]**2+B[1]**2; m,g=(p+t)/2,math.hypot((p-t)/2,q); R1,R2=math.sqrt(m+g),math.sqrt(max(.01,m-g)); an=math.atan2(q,(p-t)/2)/2; dx,dy=R1*cos(an),R1*sin(an); d=round(math.degrees(an))
    return f'M{f1(C[0]-dx)} {f1(C[1]-dy)}A{f1(R1)} {f1(R2)} {d} 1 0 {f1(C[0]+dx)} {f1(C[1]+dy)}A{f1(R1)} {f1(R2)} {d} 1 0 {f1(C[0]-dx)} {f1(C[1]-dy)}Z'
def ik(h,a,L1,L2):
    dx,dy=a[0]-h[0],a[1]-h[1]; d=min(math.hypot(dx,dy),(L1+L2)*.998); an=math.atan2(dy,dx); q=(L1*L1+d*d-L2*L2)/(2*L1*d); t=math.acos(max(-1,min(1,q))); return max((h[0]+L1*cos(an+z),h[1]+L1*sin(an+z)) for z in (t,-t))
def wheel(b,u,lod,hub=Y):
    d=ell(b,u,.34,0,.33); k=b.kk(u)
    if lod>0: s.path(d,'#ffe9dc',opacity=.22)
    if lod>1: s.path(''.join(f'M{fm(b(u+.3*cos(t),.34+.3*sin(t)))}L{fm(b(u-.3*cos(t),.34-.3*sin(t)))}' for t in ((.2,.72,1.25,1.77,2.3,2.8) if lod>2 else (.3,1.08,1.87,2.65))),stroke='#ead0dc',sw=round(max(1,.011*k),1))
    s.path(d,stroke=INK,sw=round(max(1.8,.055*k),1))
    if lod>1: s.path(ell(b,u,.34,0,.29),stroke='#c9a9c6',sw=round(.018*k,1)); s.circle(*b(u,.34,0),.05*k,hub)
def disc(X,Z,ru,rw,turn=0):
    """an ellipse lying on the ground"""
    f=lambda a:P(X+ru*cos(a)*cos(turn)-rw*sin(a)*sin(turn),0,Z+ru*cos(a)*sin(turn)+rw*sin(a)*cos(turn)); o=f(0),f(pi); q=f(pi/2),f(-pi/2)
    A=((o[0][0]-o[1][0])/2,(o[0][1]-o[1][1])/2); B=((q[0][0]-q[1][0])/2,(q[0][1]-q[1][1])/2); C=((o[0][0]+o[1][0]+q[0][0]+q[1][0])/4,(o[0][1]+o[1][1]+q[0][1]+q[1][1])/4)
    p,r,t=A[0]**2+B[0]**2,A[0]*A[1]+B[0]*B[1],A[1]**2+B[1]**2; m,g=(p+t)/2,math.hypot((p-t)/2,r); R1,R2=math.sqrt(m+g),math.sqrt(max(.01,m-g)); an=math.atan2(r,(p-t)/2)/2; dx,dy=R1*cos(an),R1*sin(an); d=round(math.degrees(an))
    return f'M{f1(C[0]-dx)} {f1(C[1]-dy)}A{f1(R1)} {f1(R2)} {d} 1 0 {f1(C[0]+dx)} {f1(C[1]+dy)}A{f1(R1)} {f1(R2)} {d} 1 0 {f1(C[0]-dx)} {f1(C[1]-dy)}Z'
SK=['#8d5a3b','#f1c19b','#c68642','#5c3a26','#e0a47c','#ffd9b8','#a86b43','#73452e']
def person(b,shirt,shorts,skin,bike,hat,hair,ped,style='short',face='smile',arm=None,load=None,beard=False,glasses=False,stripe=None,lod=2,Q=None):
    k=b.k; sd=mix(skin,'#7a1f3a',.26); W=lambda v:round(v*k,1)
    def limb(pts,w,col):
        w*=k; d='M'+'L'.join(map(fm,pts))
        if lod<1: s.path(d,stroke=col,sw=round(w,1)); return
        s.path(d,stroke=darken(col,.27),sw=round(w,1)); s.path('M'+'L'.join(fm((p[0]-w*.12,p[1]-w*.1)) for p in pts),stroke=col,sw=round(w*.74,1))
    wheel(b,-.47,lod)
    BB=(0,.30); hip=(-.17,1.0); cr=.17
    def leg(side,ang):
        far=side>0; px,py=BB[0]+cr*cos(ang),BB[1]+cr*sin(ang); an=(px-.03,py+.12); kn=ik(hip,an,.46,.46); w=.10*side; q=darken(shorts,.18) if far else shorts; sc=mix(skin,'#7a1f3a',.30) if far else skin
        limb([b(*kn,w*1.15),b(*an,w)],.105,sc); limb([b(*hip,w*.8),b(*kn,w*1.15)],.165,q)
        s.path(f'M{fm(b(px-.10,py+.04,w))}L{fm(b(px+.13,py+.035,w))}',stroke='#e2d2e6' if far else '#ffffff',sw=W(.085))
    if lod>0: leg(1,ped+pi)
    d=f'M{fm(b(-.47,.34))}L{fm(b(-.15,.80))}L{fm(b(.40,.84))}L{fm(b(0,.30))}L{fm(b(-.47,.34))}M{fm(b(0,.30))}L{fm(b(-.17,.90))}'
    if lod>1: s.path(d,stroke=darken(bike,.3),sw=W(.062)); s.path(d,stroke=bike,sw=W(.036))
    elif lod>0: s.path(d,stroke=bike,sw=W(.055))
    # shirt
    hw=.14; T=[b(-.17,1.02,-.07),b(-.17,1.02,.07),b(.12,1.42,hw),b(.12,1.42,-hw)]; o=.028*k
    if lod<1: s.path(pl(T),shirt,stroke=shirt,sw=W(.25))
    else:
        s.path(pl(T),darken(shirt,.27),stroke=darken(shirt,.27),sw=W(.25)); s.path(pl([(p[0]-o,p[1]-o) for p in T]),shirt,stroke=shirt,sw=W(.185))
        if stripe:
            for t in (.22,.52,.82): u,v=-.17+.29*t,1.02+.40*t; s.path(f'M{fm(b(u+.07,v-.07,-.20-.02*t))}L{fm(b(u+.115,v-.08,0))}L{fm(b(u+.07,v-.07,.16))}',stroke=stripe,sw=W(.055),cap='butt')
    leg(-1,ped)
    wheel(b,.55,lod)
    if lod>0:
        s.path(f'M{fm(b(.55,.34,.05))}L{fm(b(.42,.86,.03))}',stroke=darken(bike,.3),sw=W(.045)); s.path(f'M{fm(b(.55,.34,-.05))}L{fm(b(.42,.86,-.03))}L{fm(b(.40,1.0))}',stroke=darken(bike,.1),sw=W(.05))
        s.path(f'M{fm(b(.30,1.04,-.27))}L{fm(b(.42,1.0,-.12))}L{fm(b(.42,1.0,.12))}L{fm(b(.30,1.04,.27))}',stroke=INK,sw=W(.05))
    if load: basket(b,load,lod)
    # arms; arm=-1 or 1 lifts the near or far hand
    top=[]
    for side in (1,-1):
        far=side>0; q=darken(shirt,.14) if far else shirt; z=sd if far else skin; sh=b(.12,1.40,.17*side)
        if arm==side: el,ha=b(.15,1.68,.40*side),b(.19,2.02,.36*side); top.append(ha)
        else: el,ha=b(.18,1.14,.33*side),b(.32,1.06,.26*side)
        if arm==side: paper(ha[0]+.02*k,ha[1]+.05*k,.36*k,Q.uniform(-22,22),Q.uniform(-.15,.15))
        limb([el,ha],.085,z); limb([sh,(sh[0]*.25+el[0]*.75,sh[1]*.25+el[1]*.75)],.125,q); s.circle(*ha,.062*k,z)
    # head, turned a little towards us
    C=(.20,1.67); RR=.215; hx,hy,hz=b.W(*C,0); dl=(math.atan2(-hz,-hx)-b.psi+pi)%(2*pi)-pi; g=.5; yaw=b.psi+dl*g; A=abs(math.degrees(dl*(1-g))); sg=math.copysign(1,dl)
    def HP(a,e,rf=1.0): a,e=rad(a),rad(e); t=yaw+sg*a; q=RR*rf*b.sc; return P(hx+q*cos(e)*cos(t),hy+q*sin(e),hz+q*cos(e)*sin(t))
    o=P(hx,hy,hz); r=RR*K(hx,hz)*b.sc
    def cap(f,rf,fill,shade=True):
        """the part of the head above a line whose height is f(azimuth): hair or a helmet"""
        p=[HP(A-90+180*i/8,f(A-90+180*i/8),rf) for i in range(9)]; d=f'M{fm(p[0])}'
        for i in range(1,8): d+=f'Q{fm(p[i])} {fm(p[8] if i==7 else ((p[i][0]+p[i+1][0])/2,(p[i][1]+p[i+1][1])/2))}'
        rr=r*rf; a,z=p[0],p[8]; rt=z if z[0]>a[0] else a; s.path(d+f'A{f1(rr)} {f1(rr)} 0 0 {0 if z[0]>a[0] else 1} {fm(a)}Z',fill)
        if shade: t=(o[0]+rr*.30,o[1]-rr*.95); m=((a[0]+z[0])/2,(a[1]+z[1])/2); s.path(f'M{fm(t)}A{f1(rr)} {f1(rr)} 0 0 1 {fm(rt)}L{fm((rt[0]*.7+m[0]*.3,rt[1]*.7+m[1]*.3))}Q{fm((o[0]+rr*.70,o[1]-rr*.48))} {fm(t)}Z',darken(fill,.24))
    x,y=o
    if style=='long': s.path(f'M{fm((x-r*1.02,y-r*.3))}Q{fm((x-r*1.35,y+r*.8))} {fm((x-r*2.0,y+r*1.05))}Q{fm((x-r*.7,y+r*1.75))} {fm((x+r*.5,y+r*1.05))}L{fm((x+r*1.0,y))}Z',hair)
    if style=='pony': s.path(f'M{fm((x-r*.7,y-r*.5))}Q{fm((x-r*1.9,y-r*.9))} {fm((x-r*2.3,y+r*.35))}Q{fm((x-r*1.5,y+r*.1))} {fm((x-r*.6,y+r*.4))}Z',hair)
    if style=='puffs': s.circle(x-r*1.05,y+r*.05,r*.5,hair); s.circle(x+r*.98,y+r*.02,r*.42,darken(hair,.2))
    if style=='bun': s.circle(x-r*.95,y+r*.25,r*.42,hair)
    s.path(f'M{fm(b(.12,1.44))}L{fm((x,y+r*.6))}',stroke=sd,sw=W(.13))
    s.circle(x,y,r,sd)
    if lod>0: s.circle(x-r*.07,y-r*.05,r*.92,skin)
    else: s.circle(x-r*.1,y,r*.86,skin)
    if lod>1: e=HP(94,-4); s.circle(*e,r*.2,skin); s.circle(e[0]+r*.03,e[1]+r*.02,r*.1,sd)
    fo=lambda a:max(.35,cos(rad(a-A)))
    if beard:
        p=[HP(a,e,1.03) for a,e in ((82,4),(70,-26),(48,-52),(10,-66),(-26,-52),(-44,-24),(-24,-14),(2,-12),(30,-14),(58,-4))]; s.path(f'M{fm(p[0])}Q{fm(p[1])} {fm(p[2])}Q{fm(p[3])} {fm(p[4])}Q{fm(p[5])} {fm(p[6])}L{fm(p[7])}L{fm(p[8])}Q{fm(p[9])} {fm(p[0])}Z',hair)
    ey=[(HP(-21,6),-21),(HP(23,6),23)]
    for (u,v),a in ey:
        s.ellipse(u,v,r*.12*fo(a),r*.17,INK)
        if lod>1: s.circle(u-r*.035,v-r*.065,r*.05,'#ffffff')
    if lod>1:
        for a in (-21,23): p,q,z=HP(a-11,23),HP(a,28),HP(a+11,23); s.path(f'M{fm(p)}Q{fm(q)} {fm(z)}',stroke=darken(hair,.12),sw=round(r*.09,1))
        s.ellipse(*HP(1,-7,1.06),r*.1,r*.08,sd)
        for a in (-38,42):
            if A-a<66: s.ellipse(*HP(a,-16,.98),r*.15*fo(a),r*.105,'#ff7f8f',opacity=.6)
        if glasses:
            for (u,v),a in ey: s.raw(f'<ellipse cx="{f1(u)}" cy="{f1(v)}" rx="{f1(r*.27*fo(a))}" ry="{f1(r*.27)}" fill="none" stroke="{RED}" stroke-width="{f1(r*.08)}"/>')
    mc='#7a1f3a'
    if face=='open': p,q,z,m=HP(-22,-19),HP(1,-64),HP(24,-19),HP(1,-24); s.path(f'M{fm(p)}Q{fm(m)} {fm(z)}Q{fm(q)} {fm(p)}Z',mc)
    else: p,q,z=HP(-19,-23),HP(1,-47),HP(21,-23); s.path(f'M{fm(p)}Q{fm(q)} {fm(z)}',stroke=INK if not beard else '#ffd9d0',sw=round(max(1.3,r*.1),1))
    if style!='bald' and (lod>0 or not hat): cap(lambda a:-8+30*cos(rad(a)) if style!='long' else -28+48*cos(rad(a)),1.05,hair,False)
    if hat:
        cap(lambda a:4+26*cos(rad(a)),1.16,hat,lod>0)
        if lod>1:
            for a in (-34,0,34): s.path(f'M{fm(HP(a,46,1.13))}L{fm(HP(a,68,1.15))}',stroke=darken(hat,.34),sw=round(r*.13,1))
            s.path(f'M{fm(HP(62,16,1.05))}L{fm(HP(48,-40))}',stroke=INK,sw=round(max(1,r*.05),1))
        elif lod>0: s.path(f'M{fm(HP(8,44,1.13))}L{fm(HP(8,70,1.15))}',stroke=darken(hat,.3),sw=round(r*.2,1))

# ------------------------------------------------------------------ boxes fixed to a rider: heads, crates, piles of papers
class Box:
    """centre c (u,v,w), half sizes, own yaw, forward lean, taper of the bottom"""
    def __init__(q,b,cc,hu,hv,hw,yaw=0,lean=0,taper=1): q.b,q.c,q.h,q.yaw,q.lean,q.taper=b,cc,(hu,hv,hw),yaw,lean,taper
    def __call__(q,a,t,e):
        hu,hv,hw=q.h; tp=q.taper+(1-q.taper)*(t+1)/2; A,E=a*hu*tp,e*hw*tp; u,w=A*cos(q.yaw)-E*sin(q.yaw),A*sin(q.yaw)+E*cos(q.yaw); v=t*hv; return q.b(q.c[0]+u*cos(q.lean)+v*sin(q.lean),q.c[1]-u*sin(q.lean)+v*cos(q.lean),q.c[2]+w)
    def face(q,name,fill,r=0):
        p=[q(*a) for a in {'front':[(1,-1,-1),(1,-1,1),(1,1,1),(1,1,-1)],'near':[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1)],'top':[(-1,1,-1),(1,1,-1),(1,1,1),(-1,1,1)]}[name]]
        if not r: return s.path(pl(p),fill)
        n=[]
        for i in range(4):
            a,z,o=p[i],p[(i+1)%4],p[i-1]; la,lo=math.hypot(z[0]-a[0],z[1]-a[1]) or 1,math.hypot(o[0]-a[0],o[1]-a[1]) or 1; ra,ro=min(r,la*.45),min(r,lo*.45); n.append((a[0]+(z[0]-a[0])/la*ra+(o[0]-a[0])/lo*ro,a[1]+(z[1]-a[1])/la*ra+(o[1]-a[1])/lo*ro))
        return s.path(pl(n),fill,stroke=fill,sw=round(2*r,1))
    def mat(q,name):
        """matrix from a face (-100..100 both ways, y down) to the canvas"""
        A,B,T,D=(q(1,0,-1),q(1,0,1),q(1,1,0),q(1,-1,0)) if name=='front' else (q(-1,0,-1),q(1,0,-1),q(0,1,-1),q(0,-1,-1))
        return (B[0]-A[0])/200,(B[1]-A[1])/200,(D[0]-T[0])/200,(D[1]-T[1])/200,(A[0]+B[0])/2,(A[1]+B[1])/2
def basket(b,load,lod):
    k=b.k; q=Box(b,(.68,.97,0),.16,.12,.20,taper=.82)
    if load=='rolls':
        for w0,rr in ((.10,0),(-.02,.02),(-.13,-.01)):
            a,z=b(.66+rr,1.0,w0),b(.64+rr,1.29+abs(rr),w0*1.25); at=lambda t:(a[0]+(z[0]-a[0])*t,a[1]+(z[1]-a[1])*t); o=.015*k
            s.path(f'M{fm(a)}L{fm(z)}',stroke='#e6c9bd',sw=round(.105*k,1),cap='butt'); s.path(f'M{fm((a[0]-o,a[1]))}L{fm((z[0]-o,z[1]))}',stroke='#fff8ec',sw=round(.074*k,1),cap='butt'); s.path(f'M{fm(at(.52))}L{fm(at(.74))}',stroke=RED,sw=round(.105*k,1),cap='butt'); s.ellipse(*z,.052*k,.022*k,'#fffdf6')
    if load=='page': p=b(.62,1.02,0); paper(p[0],p[1],.34*k,8)
    if load=='flowers':
        for u,v,w,q_ in ((.6,1.20,-.1,'#ff9ecb'),(.7,1.26,.05,Y),(.66,1.18,.16,'#ffffff'),(.72,1.15,-.14,'#ff7a59')): x,y=b(u,v,w); s.circle(x,y,.075*k,q_); s.circle(x,y,.028*k,YD)
    q.face('near','#ffd98a',.012*k); q.face('front','#e9a93a',.012*k)
    if lod>1:
        for t in (-.4,.3): s.path(f'M{fm(q(-1,t,-1))}L{fm(q(1,t,-1))}L{fm(q(1,t,1))}',stroke='#b9721a',sw=round(.016*k,1))
        s.path(''.join(f'M{fm(q(1,-1,e))}L{fm(q(1,1,e))}M{fm(q(e,-1,-1))}L{fm(q(e,1,-1))}' for e in (-.6,0,.6)),stroke='#b9721a',sw=round(.013*k,1))
    s.path(f'M{fm(q(-1,1,-1))}L{fm(q(1,1,-1))}L{fm(q(1,1,1))}',stroke='#fff0c4',sw=round(.028*k,1))

# ------------------------------------------------------------------ robots
def hose(pts,w,c1,c2,curve=True):
    d=f'M{fm(pts[0])}'+(f'Q{fm(pts[1])} {fm(pts[2])}' if curve else ''.join('L'+fm(p) for p in pts[1:])); s.path(d,stroke=c1,sw=round(w,1)); s.path(d,stroke=c2,sw=round(w*.72,1),dash=f'{f1(w*.2)} {f1(w*.2)}',cap='butt')
BLUE=dict(base='#2a9df4',light='#74c6ff',top='#b5e2ff',dark='#1a6fc4',deep='#174b96')
SKY=dict(base='#35b4f0',light='#86dcff',top='#c4f0ff',dark='#1c86c6',deep='#185a9c')
ROY=dict(base='#3f83f8',light='#86b4ff',top='#bfd6ff',dark='#2a5fd0',deep='#1f3f96')
def robot(b,head='box',eyes='round',ped=.6,layers=12,arm=None,col=BLUE,load=None,seed=1,turn=.36,tilt=0):
    k=b.k; Q=random.Random(seed); base,light,topc,dark,deep=[col[i] for i in ('base','light','top','dark','deep')]; W=lambda v:round(v*k,1)
    wheel(b,-.47,3)
    s.path(f'M{fm(b(-.47,.34,-.05))}L{fm(b(-.62,.84,-.12))}M{fm(b(-.47,.34,-.05))}L{fm(b(-.34,.84,-.12))}',stroke='#8a7a9c',sw=W(.028))
    q=Box(b,(-.66,.86,0),.27,.018,.27); q.face('near','#5b4a68'); q.face('front','#43334f')
    h=.088; L=[]
    for j in range(layers):
        q=Box(b,(-.66+Q.uniform(-.022,.022),.885+h*(j+.5),Q.uniform(-.02,.02)),.225,h/2,.25,yaw=Q.uniform(-.09,.09)); L.append(q); q.face('near','#fff0dc'); q.face('front','#e6c5ba')
        s.path(f'M{fm(q(-1,-.9,-1))}L{fm(q(1,-.9,-1))}L{fm(q(1,-.9,1))}',stroke='#bf9199',sw=round(max(1,.013*k),1)); s.path(f'M{fm(q(-.98,.15,-1))}L{fm(q(.6,.15,-1))}',stroke='#ecd0c0',sw=round(max(1,.011*k),1))
    q=L[-1]; q.face('top','#fffdf6')
    def top(a0,a1,e0,e1,f): s.path(pl([q(a,1,e) for a,e in ((a0,e0),(a1,e0),(a1,e1),(a0,e1))]),f)
    top(-.86,-.45,-.86,.86,RED); top(-.25,.8,-.86,-.05,'#3d2a78'); top(-.2,-.05,.1,.86,'#c9aebc'); top(.15,.3,.1,.86,'#c9aebc'); top(.5,.65,.1,.86,'#c9aebc')
    # the front page, tied to the side of the pile
    m=(layers-1)//2; n0,n1=L[max(0,m-3)],L[min(layers-1,m+3)]; A,B,D=n1(-.8,1,-1.05),n1(.8,1,-1.05),n0(-.8,-1,-1.05); use('indmen1f',(B[0]-A[0])/100,(B[1]-A[1])/100,(D[0]-A[0])/132,(D[1]-A[1])/132,*A)
    for i in (0 if layers>9 else 0,layers-1):
        z=L[1] if i==0 else L[-2]; s.path(pl([z(-1,-.6,-1.03),z(1,-.6,-1.03),z(1,.6,-1.03),z(-1,.6,-1.03)]),'#ff7a59'); s.path(pl([z(1,-.6,-1),z(1,-.6,1),z(1,.6,1),z(1,.6,-1)]),'#d1493f')
    BB=(0,.30); hip=(-.15,1.04); cr=.17
    def leg(side,ang):
        far=side>0; px,py=BB[0]+cr*cos(ang),BB[1]+cr*sin(ang); an=(px-.03,py+.13); kn=ik(hip,an,.46,.46); w=.12*side; c1,c2=(deep,mix(dark,base,.4)) if far else (dark,light)
        s.path(f'M{fm(b(*BB,w*.6))}L{fm(b(px,py,w*.7))}',stroke='#5b4a68',sw=W(.045)); hose([b(*hip,w*.9),b(*kn,w*1.2),b(*an,w)],.105*k,c1,c2,False); p=b(*kn,w*1.25); s.circle(*p,.075*k,YD if far else Y)
        if not far: s.circle(p[0]-.022*k,p[1]-.022*k,.026*k,YL)
        f=Box(b,(px+.02,py+.075,w),.14,.055,.065); f.face('near',darken(deep,.1) if far else deep,.02*k); f.face('front',INK if far else darken(deep,.25),.02*k)
    leg(1,ped+pi)
    d=f'M{fm(b(-.47,.34))}L{fm(b(-.15,.82))}L{fm(b(.40,.86))}L{fm(b(0,.30))}L{fm(b(-.47,.34))}M{fm(b(0,.30))}L{fm(b(-.17,.92))}'; s.path(d,stroke='#a48fc4',sw=W(.065)); s.path(d,stroke='#f3ecff',sw=W(.038))
    tz=Box(b,(-.03,1.26,0),.155,.25,.235,lean=.45,taper=.86); r=.05*k; s.circle(*b(-.15,1.03,0),.15*k,deep); tz.face('near',light,r); tz.face('front',base,r); s.path(f'M{fm(tz(-.55,.72,-1))}L{fm(tz(-.55,-.2,-1))}',stroke='#d6f0ff',sw=W(.03))
    g=tz.mat('front'); s.raw(f'<g transform="matrix({g[0]:.4f} {g[1]:.4f} {g[2]:.4f} {g[3]:.4f} {f1(g[4])} {f1(g[5])})">'); s.rect(-66,-62,132,104,dark,r=22); s.rect(-66,-62,132,96,'#eef8ff',r=22)
    s.path('M-34 -4V-14a18 18 0 0 1 18 -18H22M34 -24V-14a18 18 0 0 1 -18 18H-22',stroke=RED,sw=13,cap='butt'); s.path('M14 -54l28 22l-28 22zM-14 -18l-28 22l28 22z',RED)
    for i,z in enumerate(('#ff5f7e',Y,'#1fbf9c')): s.circle(-34+i*34,66,11,z)
    s.raw('</g>'); leg(-1,ped); wheel(b,.55,3)
    s.path(f'M{fm(b(.55,.34,.05))}L{fm(b(.42,.88,.03))}',stroke='#a48fc4',sw=W(.045)); s.path(f'M{fm(b(.55,.34,-.05))}L{fm(b(.42,.88,-.03))}L{fm(b(.40,1.02))}',stroke='#f3ecff',sw=W(.05)); s.path(f'M{fm(b(.30,1.06,-.30))}L{fm(b(.42,1.02,-.13))}L{fm(b(.42,1.02,.13))}L{fm(b(.30,1.06,.30))}',stroke=INK,sw=W(.055))
    if load: basket(b,load,2)
    def hand(p,far):
        s.circle(*p,.075*k,YD if far else Y)
        if not far: s.path(f'M{f1(p[0]-.045*k)} {f1(p[1]-.02*k)}A{f1(.05*k)} {f1(.05*k)} 0 0 1 {f1(p[0]-.005*k)} {f1(p[1]-.055*k)}',stroke=YL,sw=W(.022))
    for side in (1,-1):
        far=side>0; sh=b(.10,1.44,.25*side); c1,c2=(deep,mix(dark,base,.5)) if far else (dark,light)
        if arm==side: el,ha=(b(-.10,1.70,.75),b(-.18,2.22,.52)) if far else (b(-.42,1.50,-.62),b(-.52,2.14,-.50)); paper(ha[0]-.03*k,ha[1]+.05*k,.42*k,-16 if not far else 14)
        else: el,ha=b(.16,1.02,.50*side),b(.31,1.10,.28*side)
        hose([sh,el,ha],.092*k,c1,c2); hand(ha,far); s.circle(*sh,.082*k,YD if far else Y)
    # head
    C=(.17,1.86); x0,y0,z0=b.W(*C,0); dl=(math.atan2(-z0,-x0)-b.psi+pi)%(2*pi)-pi; yw=dl*turn; hw=.265 if head!='tv' else .31; hv=.205 if head!='tv' else .19
    s.path(f'M{fm(b(.07,1.50))}L{fm(b(.14,1.70))}',stroke=INK,sw=W(.15)); s.path(f'M{fm(b(.07,1.50))}L{fm(b(.14,1.70))}',stroke='#8a7a9c',sw=W(.15),dash=f'{f1(.02*k)} {f1(.025*k)}',cap='butt')
    hb=Box(b,(*C,0),.21,hv,hw,yaw=yw,taper={'wedge':.72}.get(head,1)); r=.075*k; G='#9dfcff'
    def ant(p,z,q=.055): s.path(f'M{fm(p)}L{fm(z)}',stroke=deep,sw=W(.03)); s.circle(*z,q*k,'#ff5f7e'); s.circle(z[0]-.016*k,z[1]-.018*k,.018*k,'#ffd3da')
    def ears():
        e=hb(-.05,-.05,-1.0); s.ellipse(e[0]-.02*k,e[1],.055*k,.095*k,YD); s.ellipse(e[0]-.045*k,e[1],.045*k,.08*k,Y)
    def visor(fx):
        """the face, drawn on a flat 200 x 200 plate"""
        s.raw(f'<g transform="matrix({fx[0]:.4f} {fx[1]:.4f} {fx[2]:.4f} {fx[3]:.4f} {f1(fx[4])} {f1(fx[5])})">'); s.rect(-78,-64,156,124,INK,r=40); s.path('M-58 -30Q-54 -50 -34 -50',stroke='#7a5a9c',sw=9)
        if eyes=='round': s.ellipse(-32,-10,17,24,G); s.ellipse(32,-10,17,24,G)
        if eyes=='bar': s.rect(-52,-24,36,24,G,r=8); s.rect(16,-24,36,24,G,r=8)
        if eyes=='happy': s.path('M-54 0Q-34 -34 -14 0M14 0Q34 -34 54 0',stroke=G,sw=13)
        s.path('M-24 32Q0 46 24 32',stroke=G,sw=10); s.raw('</g>')
    if head in ('box','tv','wedge'):
        t=hb(0,1,0)
        if head=='tv': ant(hb(0,1,-.1),b(C[0]-.05,C[1]+.44,-.24),.045); ant(hb(0,1,.1),b(C[0]-.05,C[1]+.42,.22),.045)
        else: ant(t,b(C[0]-.04,C[1]+.42,0))
        hb.face('top',topc,r); hb.face('near',light,r); hb.face('front',base,r); p,q=hb(-.62,.62,-1),hb(-.62,-.05,-1); s.path(f'M{fm(p)}L{fm(q)}',stroke='#e6f7ff',sw=W(.032)); ears(); visor(hb.mat('front'))
    else:
        # round heads: a dome, an egg or a can. Their outline does not change as they turn; the face slides round
        o=P(x0,y0,z0); u=K(x0,z0)*b.sc; R0={'dome':.27,'egg':.285,'can':.255}[head]*u; hh={'dome':.21,'egg':.26,'can':.215}[head]*u; el=.2; ah=(1-turn)*abs(dl); x,y=o
        if head=='can': ant((x,y-hh),(x-.03*u,y-hh-.23*u)); d=f'M{f1(x-R0)} {f1(y-hh)}V{f1(y+hh)}A{f1(R0)} {f1(R0*el)} 0 0 0 {f1(x+R0)} {f1(y+hh)}V{f1(y-hh)}Z'; dk=f'M{f1(x+R0*.42)} {f1(y-hh)}H{f1(x+R0)}V{f1(y+hh)}A{f1(R0)} {f1(R0*el)} 0 0 1 {f1(x+R0*.42)} {f1(y+hh+R0*el*.9)}Z'
        if head=='dome': ant((x,y-hh*.2-R0*.96),(x-.03*u,y-hh*.2-R0-.2*u)); d=f'M{f1(x-R0)} {f1(y+hh)}V{f1(y-hh*.2)}A{f1(R0)} {f1(R0)} 0 0 1 {f1(x+R0)} {f1(y-hh*.2)}V{f1(y+hh)}A{f1(R0)} {f1(R0*el)} 0 0 1 {f1(x-R0)} {f1(y+hh)}Z'; dk=f'M{f1(x+R0*.35)} {f1(y-hh*.2-R0*.935)}A{f1(R0)} {f1(R0)} 0 0 1 {f1(x+R0)} {f1(y-hh*.2)}V{f1(y+hh)}A{f1(R0)} {f1(R0*el)} 0 0 1 {f1(x+R0*.42)} {f1(y+hh+R0*el*.9)}Q{f1(x+R0*.86)} {f1(y-hh*.2)} {f1(x+R0*.35)} {f1(y-hh*.2-R0*.935)}Z'
        if head=='egg': ant((x,y-hh*.98),(x-.03*u,y-hh-.21*u)); d=f'M{f1(x-R0)} {f1(y)}A{f1(R0)} {f1(hh)} 0 1 1 {f1(x+R0)} {f1(y)}A{f1(R0)} {f1(hh)} 0 1 1 {f1(x-R0)} {f1(y)}Z'; dk=f'M{f1(x+R0*.35)} {f1(y-hh*.935)}A{f1(R0)} {f1(hh)} 0 0 1 {f1(x+R0*.2)} {f1(y+hh*.98)}Q{f1(x+R0*1.12)} {f1(y+hh*.1)} {f1(x+R0*.35)} {f1(y-hh*.935)}Z'
        s.path(d,light if head!='can' else light); s.path(dk,base)
        if head=='can': s.ellipse(x,y-hh,R0,R0*el,topc); s.path(f'M{f1(x-R0)} {f1(y+hh*.72)}A{f1(R0)} {f1(R0*el)} 0 0 0 {f1(x+R0)} {f1(y+hh*.72)}',stroke=dark,sw=W(.035),cap='butt')
        s.path(f'M{f1(x-R0*.72)} {f1(y+hh*.15)}Q{f1(x-R0*.8)} {f1(y-hh*.45)} {f1(x-R0*.42)} {f1(y-hh*(.86 if head!="can" else .5))}',stroke='#e6f7ff',sw=W(.035))
        fx=x+R0*sin(ah)*.80; w=.0082*u*{'dome':1,'egg':1.05,'can':.98}[head]; sq=(cos(ah)+1)/2*.92; fy=y+R0*el*cos(ah)*.75*(.6 if head=='egg' else 1); q0=x-R0*cos(ah)*.80
        s.ellipse(x-R0*1.0,y+hh*.05,.05*u,.095*u,YD); s.ellipse(x-R0*1.0-.025*u,y+hh*.05,.042*u,.08*u,Y); visor((w*sq*.285,0,0,w*.262,x+R0*sin(ah)*{'can':.5,'dome':.43,'egg':.45}[head],fy))
# === SCENE
def soft(col,o0,o1=0,mid=.55):
    """radial glow that fades out"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*.5:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></radialGradient>'); return f'url(#{i})'
# ------------------------------------------------------------------ sky
s.rect(-2,-2,1604,700,s.grad('#ff6f74','#ff9a80','#ffcfa6','#fff0cf'))
s.rays(40,20,'#fff0b8',n=22,r=1900,opacity=.17); s.circle(40,20,420,soft('#fff3b0',.75))
for x,y,w,o in ((900,110,300,.85),(1190,58,210,.7),(1462,196,470,.95),(1160,214,260,.7)): s.cloud(x,y,w,'#fff3e6',opacity=o)

# ------------------------------------------------------------------ the far side of the street: a row of town houses in the same perspective
ZH=18; R=random.Random(11)
HC=['#ffcf94','#ff9f80','#a6e0cc','#ffc36b','#f59aa6','#fff0d6','#dcabe6','#ffb27a','#a6e0cc','#ffd27a','#f7a3b4','#fff0d6']
def house(x0,x1,h,col,roof,kind,i):
    far=min(.55,max(0,(-x1-6)/100)); hz=lambda q: mix(q,'#ffd9b4',far); col,roof=hz(col),hz(roof); q=lambda a,y,z=ZH:P(x0+(x1-x0)*a,y,z); dk=mix(col,'#8a2f6a',.30); cr=hz('#fff8ea'); k=K((x0+x1)/2,ZH); ac=hz(['#1fbf9c','#c94a72','#8a5cc8','#1fbf9c','#e8536a'][i%5])
    if kind=='gable':
        g=h+(x1-x0)*.42; s.path(pl([q(.5,g),q(1.04,h-.15),q(1.04,h-.15,ZH+3.5),q(.5,g,ZH+3.5)]),mix(roof,'#5b1f5a',.32)); s.path(pl([q(1,0),q(1,h),q(1,h,ZH+3.5),q(1,0,ZH+3.5)]),dk); s.path(pl([q(0,0),q(0,h),q(.5,g),q(1,h),q(1,0)]),col)
        s.path(f'M{fm(q(-.04,h-.15))}L{fm(q(.5,g+.12))}L{fm(q(1.04,h-.15))}',stroke=roof,sw=.34*k); y=q(.5,h+.6); s.circle(*y,.44*k,cr); s.circle(*y,.29*k,hz('#8d4a90'))
    else:
        s.path(pl([q(1,0),q(1,h+.5),q(1,h+.5,ZH+3.5),q(1,0,ZH+3.5)]),dk); s.path(pl([q(0,0),q(0,h+.5),q(1,h+.5),q(1,0)]),col); s.path(pl([q(-.03,h+.35),q(-.03,h+.8),q(1.03,h+.8),q(1.03,h+.35)]),roof); s.path(pl([q(1.03,h+.35),q(1.03,h+.8),q(1.03,h+.8,ZH+3.5),q(1.03,h+.35,ZH+3.5)]),mix(roof,'#5b1f5a',.32))
        if kind=='step': s.path(pl([q(.25,h+.8),q(.25,h+1.6),q(.75,h+1.6),q(.75,h+.8)]),col); s.path(pl([q(.22,h+1.5),q(.22,h+1.85),q(.78,h+1.85),q(.78,h+1.5)]),roof)
    wd=x1-x0; n=2 if wd<5 else 3; bx=lambda a0,a1,y0,y1,f:s.path(pl([q(a0,y0),q(a0,y1),q(a1,y1),q(a1,y0)]),f)
    for f,(ya,yb) in enumerate(((h-1.75,h-.55),(h-3.9,h-2.6),(.3,2.4))):
        if ya<0: continue
        for j in range(n):
            a=(j+.5)/n; e=.40/wd; sh_=.30/wd; lit=(i+j+f)%4==0; gl=hz('#ffd86b' if lit else '#a05a96')
            if k>24: bx(a-e-sh_-.012,a-e-.012,ya,yb,ac); bx(a+e+.012,a+e+sh_+.012,ya,yb,mix(ac,'#5b1f5a',.2))
            bx(a-e-.012,a+e+.012,ya-.08,yb+.08,cr); bx(a-e,a+e,ya,yb,gl)
            if k>30: s.path(pl([q(a-e,ya+(yb-ya)*.45),q(a-e,yb),q(a+e*.3,yb)]),lighten(gl,.3)); s.path(f'M{fm(q(a,ya))}L{fm(q(a,yb))}M{fm(q(a-e,(ya+yb)/2))}L{fm(q(a+e,(ya+yb)/2))}',stroke=cr,sw=.05*k,cap='butt')
            if f==1 and k>30:
                bx(a-e-.03,a+e+.03,ya-.34,ya-.08,hz('#c9663f'))
                for u in (-.8,-.3,.25,.75): y=q(a+e*u,ya+.02); s.circle(*y,.12*k,hz(['#ff5f7e','#fff6ea','#ffd23f'][(j+int(u*4))%3]))
    aw=hz(['#e8364f','#1fbf9c','#ffb629','#ff7a59'][i%4]); s.path(pl([q(.02,2.75,ZH-.05),q(.98,2.75,ZH-.05),q(1.0,2.1,ZH-1.2),q(0,2.1,ZH-1.2)]),aw); m_=9 if k>40 else 0
    for j in range(0,m_,2): a0,a1=j/m_,(j+1)/m_; s.path(pl([q(.02+.96*a0,2.75,ZH-.05),q(.02+.96*a1,2.75,ZH-.05),q(a1,2.1,ZH-1.2),q(a1,1.88,ZH-1.2),q(a0,1.88,ZH-1.2),q(a0,2.1,ZH-1.2)]),cr)
    for j in range(1,m_,2): a0,a1=j/m_,(j+1)/m_; s.path(pl([q(a0,2.1,ZH-1.2),q(a1,2.1,ZH-1.2),q(a1,1.88,ZH-1.2),q(a0,1.88,ZH-1.2)]),mix(aw,'#5b1f5a',.18))
hs=[(-11.6,-5.0,2.75,'#ffcf94','#c94a72','flat',0),(-16.2,-11.7,3.05,'#fff0d6','#1c9c86','flat',2),(-21.6,-16.3,2.8,'#f59aa6','#8d3a68','flat',1)]; x=-21.8; i=4
while x>-100: w=R.choice([4.6,5.4,6.0,5.6]); hs.append((x-w,x,R.uniform(4.9,6.4),HC[i%len(HC)],['#b8395f','#8d3a68','#1c9c86','#e8536a'][i%4],['flat','gable','step','gable','flat'][i%5],i)); x-=w+.15; i+=1
for x0,w,h,kd in ((1010,92,150,'t'),(1120,120,96,'f'),(1262,150,120,'d'),(1405,84,176,'t'),(1500,130,110,'f')):      # pale far skyline
    y0=HY+30; T=y0-h; q='#ffb79a'
    if kd=='t': s.path(f'M{x0} {y0}V{T+40}L{x0+w/2} {T-14}L{x0+w} {T+40}V{y0}Z',q)
    if kd=='f': s.path(f'M{x0} {y0}V{T}H{x0+w*.6}V{T+22}H{x0+w}V{y0}Z',q)
    if kd=='d': s.path(f'M{x0} {y0}V{T+62}H{x0+18}A{w/2-18} {w/2-18} 0 0 1 {x0+w-18} {T+62}H{x0+w}V{y0}Z',q)
s.rect(-2,HY-10,1604,400,'#f3a084')
for a in hs[::-1]: house(*a)
quad([(-110,0,D2),(4,0,D2),(4,0,ZH),(-110,0,ZH)],'#ffd3a3'); quad([(-110,0,D2),(4,0,D2),(4,0,D2+.35),(-110,0,D2+.35)],'#fff0d6')
def tree(X,Z,h=3.4,col='#1fae8c'):
    k=K(X,Z); far=min(.45,max(0,(-X-8)/90)); col=mix(col,'#ffd9b4',far); a,b_=P(X,0,Z),P(X,h*.62,Z); s.path(f'M{fm(a)}L{fm(b_)}',stroke=mix('#8a4a5c','#ffd9b4',far),sw=round(.24*k,1),cap='butt'); x,y=P(X,h*.86,Z)
    for dx,dy,r_ in ((-.75,.25,.85),(.75,.3,.8),(0,-.45,1.05),(0,.45,.8)): s.circle(x+dx*k+.05*k,y+dy*k+.08*k,r_*k,darken(col,.22))
    for dx,dy,r_ in ((-.80,.18,.78),(.60,.18,.66),(-.08,-.52,.92),(-.1,.3,.7)): s.circle(x+dx*k,y+dy*k,r_*k,col)
    for dx,dy,r_ in ((-.9,-.1,.26),(-.35,-.95,.3)): s.circle(x+dx*k,y+dy*k,r_*k,lighten(col,.28))
for X in (-88,-74,-62,-52,-44,-37,-31,-25.5,-20.8,-16.2): tree(X,14.6,3.2+.25*((X*7)%3-1),['#1fae8c','#3cc29a','#17997f'][int(-X)%3])
for j in range(46,-3,-1):                         # barrier along the far kerb
    X=-2.05*j; far=min(.4,max(0,(-X-8)/90)); q=mix(['#ff7a59','#ffd23f','#fff6ea'][j%3],'#ffd9b4',far); quad([(X+.06,.12,D2+.5),(X+1.94,.12,D2+.5),(X+1.94,1.08,D2+.5),(X+.06,1.08,D2+.5)],q); quad([(X+.06,.12,D2+.5),(X+1.94,.12,D2+.5),(X+1.94,.34,D2+.5),(X+.06,.34,D2+.5)],mix(q,'#8a2f6a',.24))

# ------------------------------------------------------------------ road
i=s._id(); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="0" y1="{HY+20}" x2="0" y2="1000"><stop offset="0" stop-color="#f0a09c"/><stop offset=".35" stop-color="#dd8090"/><stop offset="1" stop-color="#cf6f8b"/></linearGradient>')
XN=inv(700,1100)[0]
s.path(pl([P(-110,0,D1),P(-110,0,D2),P(4,0,D2),(1700,1100),(400,1100)]),f'url(#{i})')
s.path(pl([P(-110,0,D1),P(-110,0,D1-60),(-900,1000),(-20,1010),P(-5.4,0,D1)]),'#ffd3a3')
for z in (1.1,.2,-.8): s.path(f'M{fm(P(-60,0,z))}L{fm(P(-6.2+.6*(z-1.1),0,z))}',stroke='#f3b98c',sw=4)
for j in range(16): X=-6.6-1.25*j; s.path(f'M{fm(P(X,0,D1-.22))}L{fm(P(X-.2,0,-1.6))}',stroke='#f3b98c',sw=4 if j<6 else 2.5)
quad([(-110,0,D1),(-5.4,0,D1),(-5.4,0,D1-.24),(-110,0,D1-.24)],'#fff0d6')
def fallen(X,Z,a,w=.42):
    """a page lying flat on the ground"""
    o,u,v=P(X,.01,Z),P(X+w*cos(a),.01,Z+w*sin(a)),P(X+w*1.32*sin(a),.01,Z-w*1.32*cos(a)); s.path(pl([(o[0]+3,o[1]+5),(u[0]+3,u[1]+5),(u[0]+v[0]-o[0]+3,u[1]+v[1]-o[1]+5),(v[0]+3,v[1]+5)]),'#7a2f5a',opacity=.3); use('indmen1f',(u[0]-o[0])/100,(u[1]-o[1])/100,(v[0]-o[0])/132,(v[1]-o[1])/132,*o)
for z,w in ((D2-.35,.16),(D1+.3,.16)): quad([(-110,0,z),(-4.9 if z<5 else 2,0,z),(-4.9 if z<5 else 2,0,z+w),(-110,0,z+w)],'#ffe9dc')
for j in range(34): X=-3.1*j+1; (quad([(X,0,6.42),(X+1.7,0,6.42),(X+1.7,0,6.6),(X,0,6.6)],'#ffe9dc') if X<-3.8 else None)
for a in range(2):                                # chequered start line under the arch
    for j in range(18): quad([(XA+.9+a*.55,0,D1+j*.5),(XA+1.45+a*.55,0,D1+j*.5),(XA+1.45+a*.55,0,D1+.5+j*.5),(XA+.9+a*.55,0,D1+.5+j*.5)],'#fff6ea' if (a+j)%2 else '#5b2a6b')

# ------------------------------------------------------------------ who rides where
rows=[]; Q=random.Random(42); J=random.Random(50)      # J: a scatter in which all 94 faces can be seen
for r_ in range(11):
    n=9 if r_%2==0 else 8
    for j in range(n): z=D1+.75+(D2-D1-1.5)*((j+.5)/9 if n==9 else (j+1)/9); rows.append((-9.2-2.08*r_+J.uniform(-.42,.42)-.10*abs(j-4)*(r_==0),z+J.uniform(-.14,.14),r_,j))
assert len(rows)==94
SH=['#ffd23f','#ffffff','#1fbf9c','#8a5cf0','#ff8a3d','#ff9ecb','#fff0b0','#ff5f7e','#7bd36b','#c48bff']; SO=['#5b2a8a','#3c2a6e','#7a2f5e','#1c7f74','#4a2a5a','#8a3b2f']; HT=['#ff5f7e','#ffffff','#ffd23f','#1fbf9c','#ff8a3d','#8a5cf0','#ffe9a8','#e8364f']; HR=['#2a1230','#7a3a1e','#c9762b','#efe3ee','#3d2340','#a3461f','#f0c04a']
STY=['short','pony','long','puffs','short','bun','short','long']
folk=[]; prev=None; deck=[]
for n_,(X,Z,r_,j) in enumerate(rows):
    if not deck: deck=SK[:]; Q.shuffle(deck)
    sk=deck.pop(); hr=Q.choice(HR[:5] if sk in (SK[0],SK[3],SK[7]) else HR); sh_=Q.choice([q for q in SH if q!=prev]); prev=sh_; ht=Q.choice([q for q in HT if q!=sh_])
    folk.append((X,Z,dict(shirt=sh_,shorts=Q.choice(SO),skin=sk,bike=Q.choice(['#ffd23f','#1fbf9c','#ff7a59','#ffffff','#c48bff']),hat=ht if Q.random()<.9 else None,hair=hr,ped=Q.uniform(0,6.28),style=Q.choice(STY),face=Q.choice(['open','smile','open']),arm=[None,-1,None,None,1 if r_<5 else None,None,None,None][(n_*3+r_)%8],load=Q.choice([None,None,None,None,'page','flowers']),beard=Q.random()<.16,glasses=Q.random()<.16,stripe=Q.choice([None,None,'#ffffff','#5b2a8a']) ,Q=Q)))
BOTS=[(588,926,'box','round',BLUE,12,None,'rolls',.5),(1070,955,'tv','happy',ROY,10,None,None,2.3),(1408,938,'egg','round',SKY,11,None,'rolls',3.7),(842,802,'can','bar',SKY,12,-1,None,1.3),(1190,772,'wedge','round',BLUE,11,1,None,4.6),(1500,770,'dome','happy',ROY,12,None,None,.2)]
bots=[]
for i,(x,y,h,e,cc,n,arm,ld,pd) in enumerate(BOTS): X,Z=inv(x,y); bots.append((X,Z,dict(head=h,eyes=e,col=cc,layers=n,arm=arm,load=ld,ped=pd,seed=i+3)))

def arch():
    k=.66; zs=(1.15,11.85); top_=6.35; X=XA
    def outline(o):
        """the tube, moved o metres outward from its centre line"""
        a,b_,t=zs[0]-o,zs[1]+o,top_+o; rr=1.5+o; p=[(a,0),(a,t-rr)]+[(a+rr-rr*cos(q*pi/16),t-rr+rr*sin(q*pi/16)) for q in range(1,8)]+[(a+rr,t),(b_-rr,t)]+[(b_-rr+rr*sin(q*pi/16),t-rr+rr*cos(q*pi/16)) for q in range(1,8)]+[(b_,t-rr),(b_,0)]; return [P(X,y,z) for z,y in p]
    A=lambda o0,o1,f: s.path(pl(outline(o0)+outline(o1)[::-1]),f)
    A(k,-k,'#ffc727'); A(-.18,-k,'#e8961c'); A(-.5,-k,'#c9741a'); A(.42,.22,'#ffe88a')
    for z in zs: quad([(X,0,z-.8),(X,.42,z-.8),(X,.42,z+.8),(X,0,z+.8)],'#8d3a68'); quad([(X,.34,z-.8),(X,.42,z-.8),(X,.42,z+.8),(X,.34,z+.8)],'#c2608a')
    q=lambda z,y:P(X+.35,y,z); z0,z1,y0,y1=2.05,10.95,4.12,5.72      # banner
    s.path(pl([q(z0,y0),q(z0,y1),q(z1,y1),q(z1,y0)]),'#fff8ec'); s.path(pl([q(z0,y0),q(z0,y0+.14),q(z1,y0+.14),q(z1,y0)]),'#e6bfae')
    for sd_ in (0,1):
        for a in range(3):
            for b_ in range(4):
                if (a+b_)%2==0: z=z0+a*.4 if sd_==0 else z1-(a+1)*.4; y=y0+b_*.4; s.path(pl([q(z,y),q(z,y+.4),q(z+.4,y+.4),q(z+.4,y)]),'#5b2a6b')
    a,b_=q(3.4,4.92),q(9.6,4.92); sl=(b_[1]-a[1])/(b_[0]-a[0]); m=q(6.35,4.9)
    s.raw(f'<g transform="matrix(1 {sl:.4f} 0 1 {f1(m[0])} {f1(m[1])})">'); s.label(0,0,'Start',size=94,weight=900,color='#4b1c42'); s.raw('</g>')
# ------------------------------------------------------------------ Chip films the whole race from the top of a tall ladder
CX,CY,CS=1448,212,190; TOP=CY+.825*CS+4
def ladder():
    W1,W2,W3='#fffaf0','#e3bfc4','#b98a9c'
    for xa,xb in ((1262,1290),(1486,1470)): s.path(f'M{xa} {TOP}L{xb} 628',stroke=W3,sw=13)
    s.path(f'M1286 520H1474',stroke=W3,sw=9)
    for j in range(5):
        y=TOP+48+j*52; g=(y-TOP)/280; x0,x1=1240-38*g,1508+38*g; s.path(f'M{f1(x0)} {f1(y)}H{f1(x1)}',stroke=W2,sw=19,cap='butt'); s.path(f'M{f1(x0)} {f1(y-5)}H{f1(x1)}',stroke=W1,sw=10,cap='butt')
    for xa,xb in ((1240,1200),(1508,1548)): s.path(f'M{xa} {TOP}L{xb} 656',stroke=W2,sw=22); s.path(f'M{xa-3} {TOP}L{xb-3} 656',stroke=W1,sw=13)
    s.rect(1206,TOP+2,338,24,'#8d3a68',r=8); s.rect(1206,TOP-6,338,20,'#ff7a59',r=8); s.rect(1214,TOP-3,320,5,'#ffb9a0',r=2.5)
def moviecam(x,y,a,k=1):
    with s.at(x,y,k,a):
        s.path('M70 -36H108V36H70',stroke='#2f1650',sw=20); s.path('M70 -40H106V32',stroke='#7d5cb0',sw=7)
        for cx_,cy_,r_,q,qd in ((62,-104,47,'#ff5f7e','#c23a62'),(-34,-112,56,Y,YD)):
            s.circle(cx_+3,cy_+4,r_,'#2f1650'); s.circle(cx_,cy_,r_,qd); s.circle(cx_-2.5,cy_-3,r_*.93,q)
            for h in range(5): t_=h*2*pi/5+.5; s.circle(cx_-2+r_*.56*cos(t_),cy_-2+r_*.56*sin(t_),r_*.2,'#4a2a6e')
            s.circle(cx_-2,cy_-2,r_*.17,'#fff6ea')
        s.path('M-128 -40L-166 -62V62L-128 40Z','#2f1650'); s.path('M-128 -40L-166 -62V-36L-128 -22Z','#6a4a9a'); s.ellipse(-166,0,9,60,'#1d0f38'); s.ellipse(-167,0,6,44,'#8fe3ff'); s.ellipse(-168,-16,3,17,'#ffffff')
        s.rect(-132,-34,40,68,'#6a4a9a',r=6); s.rect(-132,10,40,24,'#4a2a6e',r=6); s.rect(-98,-26,30,52,'#3d2160',r=4)
        s.rect(-76,-60,166,122,'#3d2160',r=20); s.rect(-76,-60,162,112,'#5b3a8c',r=20); s.path('M-62 -36a14 14 0 0 1 14 -14H20',stroke='#9b78d0',sw=7)
        s.rect(-52,-24,72,56,'#3d2160',r=12); s.circle(-16,4,19,'#ffd23f'); s.circle(-16,4,8,'#e39a1a'); s.circle(48,-28,10,'#ff3f5a'); s.circle(45,-31,3.4,'#ffc2cc'); s.path('M36 0H66M36 14H66M36 28H56',stroke='#9b78d0',sw=6)
ladder(); s.path(f'M1200 280L1236 {TOP-8}',stroke='#3d2160',sw=26); s.path(f'M1212 {TOP-6}H1266',stroke='#3d2160',sw=18); s.path(f'M1200 292L1230 {TOP-14}',stroke='#7d5cb0',sw=7)
s.chip(CX,CY,CS,pose='push',mood='joy',color='#1fbf9c',shoes=Y,flip=True,hat='beret',look=(-5,4),shadow=False)
moviecam(1190,226,-10,.88)
for h in s.hands(CX,CY,CS,'push',True): s.glove(*h,CS)
for x,y,a,w in ((348,872,.35,.44),(262,640,-.2,.44)): X,Z=inv(x,y); fallen(X,Z,a,w)
for X,Z,a in bots:
    for dz,x0,x1,w in ((-.12,.85,2.3,.05),(.10,.95,1.8,.04),(-.42,1.2,2.7,.04)): s.path(pl([P(X-x0,.02,Z+dz-w),P(X-x0,.02,Z+dz+w),P(X-x1,.02,Z+dz)]),'#ffe3d3')
D=lambda X,Z:X*FX+Z*FZ
for X,Z,a in folk+bots: s.path(disc(X+.15,Z-.22,1.0 if 'head' in a else .85,.42),'#8f3a66',opacity=.46)
ev=[(-D(X,Z),0,(X,Z,a)) for X,Z,a in folk]+[(-D(X,Z),1,(X,Z,a)) for X,Z,a in bots]; ev.sort(key=lambda t:t[0]); done=False; who=[]
for d,rb,(X,Z,a) in ev:
    if not done and X>XA: arch(); done=True
    kid=Q.random()<.2 and not rb and X>-17.5
    b=Body(X,Z,(.80 if kid else Q.uniform(.95,1.04)) if not rb else 1.0,0,Q.uniform(-.05,.05)); i0=len(s.out)
    if rb: robot(b,**a)
    else: l=2 if b.k>84 else 1 if b.k>52 else 0; person(b,lod=l,**a); who.append((i0,len(s.out),X,Z,l,b.k))
assert len(who)==94 and len(bots)==6
# ------------------------------------------------------------------ papers in the air
for x,y,w,a,b_,c_,f in ((1108,452,50,.35,.5,-.35,.7),(1000,392,44,-.4,.6,.3,.9),(1052,318,40,.2,-.5,.15,.6),(905,372,42,.5,.45,-.5,.85),(700,316,38,-.3,.5,.25,.7),(612,268,30,.3,-.55,-.2,.8),(322,292,24,.2,.5,.3,.7),(580,330,26,-.45,.4,-.3,.9)): flyer(x,y,w,a,b_,c_,f)
def hero(x,y,w,ro):
    """the front page of the shaky story, large enough to read"""
    k=w/100; s.raw(f'<g transform="translate({f1(x)} {f1(y)}) rotate({ro}) scale({k:.3f}) translate(-50 -68)">')
    s.path('M4 8Q54 0 105 8V137Q55 146 4 137Z','#5b1f4a',opacity=.28); s.path('M0 2Q50 -6 100 2V130Q50 138 0 130Z','#fffdf6'); s.path('M70 -.8Q85 0 100 2V130Q85 132.6 70 134Q82 60 70 -.8Z','#f3dfd6')
    s.path('M7 9Q50 2 93 9V59Q50 53 7 59Z','#cf1f42')
    s.raw(f'<text font-family="{DISPLAY}" font-size="23.5" font-weight="900" fill="#fff"><tspan x="18.5 33 47.5 60 72" y="26 28.5 25.5 29 26.5" rotate="-7 6 -6 7 -7">Shaky</tspan> <tspan x="23 34.5 45 58.5 67.5" y="50.5 47.5 51 48 50" rotate="6 -7 5 -7 8">story</tspan></text>')
    s.path('M8 66H57V110H8Z','#3d2a78'); s.circle(32,88,18.5,Y); s.path('M40 71.4a18.5 18.5 0 0 1 -6 35a24 24 0 0 0 6 -35Z',YD)
    for a,b_,r_ in ((25,81,5),(38,86,4.2),(29,97,4.6),(41,98,2.6),(33,75,2.4)): s.circle(a,b_,r_,'#c9851a')
    for a,b_ in ((13.5,72),(52,75),(13,103),(51.5,105)): s.circle(a,b_,1.3,'#ffffff')
    s.path('M65 69H92M65 79H92M65 89H92M65 99H92M65 109H84M8 119H92M8 127H66',stroke='#cfb3c0',sw=4.4); s.raw('</g>')

hero(890,168,176,-7)

# ------------------------------------------------------------------ the big race clock on the near pavement
def clock(x,y,r_):
    s.ellipse(x+34,y+r_+72,120,20,'#d98f76',opacity=.7); s.path(f'M{x} {y+r_}V{y+r_+66}',stroke='#8d3a68',sw=26); s.path(f'M{x-5} {y+r_}V{y+r_+62}',stroke='#c2608a',sw=9); s.rect(x-54,y+r_+56,108,22,'#8d3a68',r=9)
    s.rect(x-20,y-r_-34,40,36,YD,r=8); s.rect(x-30,y-r_-48,60,24,Y,r=9); s.path(f'M{x+r_*.62:.1f} {y-r_*.74:.1f}L{x+r_*.80:.1f} {y-r_*.95:.1f}',stroke=YD,sw=24)
    s.circle(x+5,y+7,r_+3,'#8d2f55'); s.circle(x,y,r_,'#ff5f6e'); s.circle(x,y,r_-15,'#c23a55'); s.circle(x,y,r_-20,'#fffaf0'); q=r_-20
    a=rad(40); s.path(f'M{x} {y}V{f1(y-q)}A{q} {q} 0 0 1 {f1(x+q*sin(a))} {f1(y-q*cos(a))}Z',Y)
    for m_ in range(12): t_=m_*pi/6; s.path(f'M{f1(x+q*.86*sin(t_))} {f1(y-q*.86*cos(t_))}L{f1(x+q*(.72 if m_%3==0 else .77)*sin(t_))} {f1(y-q*(.72 if m_%3==0 else .77)*cos(t_))}',stroke='#4b1c42',sw=8 if m_%3==0 else 5)
    s.path(f'M{x} {y}L{f1(x+q*.80*sin(a))} {f1(y-q*.80*cos(a))}',stroke=RED,sw=9); s.circle(x,y,12,'#4b1c42'); s.circle(x-3,y-3,4,'#ffffff'); s.path(f'M{f1(x-r_*.93+6)} {f1(y-r_*.1)}A{r_*.9:.1f} {r_*.9:.1f} 0 0 1 {f1(x-r_*.35)} {f1(y-r_*.86)}',stroke='#ffc0c4',sw=6)
clock(152,776,112)

# ------------------------------------------------------------------ words
def pin(x,y,t_,fill,size,tail):
    """a pill label with a small pointer"""
    w=text_w(t_,size)+48; h=size*1.62; tx,ty=tail; a=math.atan2(ty,tx); nx,ny=-sin(a)*17,cos(a)*17; e=h*.42 if abs(ty)>abs(tx) else w*.46; bx,by=x+cos(a)*e,y+sin(a)*e
    for dx,dy,f,o in ((3,7,NIGHT,.25),(0,0,fill,None)):
        if tx or ty: s.path(f'M{f1(bx+nx+dx)} {f1(by+ny+dy)}L{f1(x+tx+dx)} {f1(y+ty+dy)}L{f1(bx-nx+dx)} {f1(by-ny+dy)}Z',f,opacity=o)
        s.rect(x-w/2+dx,y-h/2+dy,w,h,f,r=h/2,opacity=o)
    s.label(x,y,t_,size=size,color='#4b1c42')
pin(455,280,'People','#ffffff',42,(-26,54)); pin(815,944,'Likely bots',Y,42,(18,-62)); pin(166,950,'First seconds','#ffffff',38,(0,0))
s.raw('</g>')

# ------------------------------------------------------------------ drop every shape that is completely hidden behind others (about a third), so that the file stays small
def cull():
    import subprocess,tempfile
    ids={}; o=[]; depth=[]; 
    for i,e in enumerate(s.out):
        if e.startswith('<g'): depth.append('opacity=' in e); o.append(re.sub(r' opacity="[^"]*"','',e)); continue
        if e.startswith('</g'): depth.pop(); o.append(e); continue
        if e.startswith('<text') or 'opacity=' in e or any(depth) or not re.match('<(path|circle|ellipse|rect|use)',e): continue
        if e.count('<')>1: continue
        q='#%06x'%((i+1)*37); ids[(i+1)*37]=i
        if e.startswith('<use'): e=re.sub('href="[^"]*"','d="M0 2Q50 -6 100 2V130Q50 138 0 130Z" fill="'+q+'"',e).replace('<use','<path')
        else: e=re.sub(r'(fill|stroke)="(#[0-9a-fA-F]+|url[^"]*)"',lambda m:f'{m[1]}="{q}"',e)
        o.append(e)
    d=tempfile.mkdtemp(); open(d+'/a.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1000" shape-rendering="crispEdges"><defs>{"".join(s.defs)}</defs>{"".join(o)}</svg>')
    r=subprocess.run(['node','/home/user/sky-book/kit/render.cjs',d+'/a.svg',d+'/a.png','3'],capture_output=True,text=True)
    if r.returncode: print('no culling:',r.stderr[-300:]); return
    from PIL import Image
    im=Image.open(d+'/a.png').convert('RGB'); seen={(a<<16)+(b<<8)+c_:n for n,(a,b,c_) in im.getcolors(1<<24)}; gone={i for v,i in ids.items() if seen.get(v,0)<2}
    if '--who' in sys.argv:
        vis=[(sum(seen.get((i+1)*37,0) for i in range(a,z))/9,a,X,Z,l,round(k)) for a,z,X,Z,l,k in who]; vis.sort(); print('people',len(vis),'least visible (area in square units, X, Z, detail, scale):'); [print('  ',round(v[0]),round(v[2],1),round(v[3],1),v[4],v[5],[round(q) for q in P(v[2]+.2,1.67,v[3])]) for v in vis[:22]]
    print('shapes',len(ids),'hidden',len(gone)); s.out=[e for i,e in enumerate(s.out) if i not in gone]
if '--full' not in sys.argv: cull()
s.save('/home/user/sky-book/art/indiana-menczer-1.svg')
