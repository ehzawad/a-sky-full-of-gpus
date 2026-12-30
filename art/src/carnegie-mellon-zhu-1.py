import sys, math; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *

# ---------- curve helpers
def P(v): return f1(v)
def cr(pts, closed=True, k=1/6):
    """Smooth path through points. A point (x,y,1) is a sharp corner."""
    n=len(pts); q=[(p[0],p[1],(p[2] if len(p)>2 else 0)) for p in pts]
    g=lambda i:q[i%n] if closed else q[max(0,min(n-1,i))]
    d=f'M{P(q[0][0])} {P(q[0][1])}'
    for i in range(n if closed else n-1):
        a,b,c,e=g(i-1),g(i),g(i+1),g(i+2)
        t1=(0,0) if b[2] else ((c[0]-a[0])*k,(c[1]-a[1])*k)
        t2=(0,0) if c[2] else ((e[0]-b[0])*k,(e[1]-b[1])*k)
        d+=f'C{P(b[0]+t1[0])} {P(b[1]+t1[1])} {P(c[0]-t2[0])} {P(c[1]-t2[1])} {P(c[0])} {P(c[1])}'
    return d+('Z' if closed else '')
def spl(pts, m=10):
    """sample a Catmull-Rom spline through tuples of any length"""
    out=[]; n=len(pts)
    for i in range(n-1):
        a,b,c,e=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(n-1,i+2)]
        for j in range(m):
            t=j/m; out.append(tuple(.5*((2*q)+(-p+r)*t+(2*p-5*q+4*r-s_)*t*t+(-p+3*q-3*r+s_)*t**3) for p,q,r,s_ in zip(a,b,c,e)))
    out.append(tuple(pts[-1])); return out
def limb(pts, m=6, cap=True):
    """variable-width limb: pts = (x,y,halfwidth)"""
    S=spl(pts,m); L=[]; R=[]
    for i,(x,y,w) in enumerate(S):
        x0,y0,_=S[max(0,i-1)]; x1,y1,_=S[min(len(S)-1,i+1)]; dx,dy=x1-x0,y1-y0; l=math.hypot(dx,dy) or 1
        nx,ny=-dy/l,dx/l; L.append((x+nx*w,y+ny*w)); R.append((x-nx*w,y-ny*w))
    d='M'+'L'.join(f'{P(a)} {P(b)}' for a,b in L)
    w=S[-1][2]; d+=(f'A{P(w)} {P(w)} 0 0 0 ' if cap else 'L')+f'{P(R[-1][0])} {P(R[-1][1])}'
    d+='L'+'L'.join(f'{P(a)} {P(b)}' for a,b in reversed(R[:-1])); w=S[0][2]
    d+=(f'A{P(w)} {P(w)} 0 0 0 {P(L[0][0])} {P(L[0][1])}' if cap else '')+'Z'
    return d
def leafy(x0,y0,cx,cy,x1,y1,w,w0=0):
    """a tapered stripe from p0 (half-width w0) through control c to a point at p1; widest (w) a third of the way"""
    pts=[]
    for i in range(9):
        t=i/8; x=(1-t)**2*x0+2*t*(1-t)*cx+t*t*x1; y=(1-t)**2*y0+2*t*(1-t)*cy+t*t*y1
        ww=(w0+(w-w0)*min(1,t/.34)) if t<.34 else w*(1-((t-.34)/.66)**1.7)
        pts.append((x,y,max(.4,ww)))
    return limb(pts,3,cap=False)
# ---------------------------------------------------------------- the animal: facing right, feet on y=0
BODY=[(-156,-205),(-158,-238),(-140,-272),(-104,-288),(-60,-282),(-14,-272),(30,-276),(62,-294),(92,-330),(116,-372),(140,-404),(170,-414),(196,-396),(216,-368),(240,-336),(254,-314),(252,-294),(234,-284),(208,-290),(186,-300),(168,-292),(160,-268),(152,-232),(145,-198),(132,-168),(112,-148),(70,-140),(16,-136),(-38,-136),(-84,-146),(-118,-160),(-146,-178)]
NEAR_F=[(92,-190,40),(104,-150,29),(122,-108,18),(134,-86,16.5),(138,-50,12.5),(143,-26,13),(150,-14,14)]
FAR_F=[(70,-180,30),(62,-140,22),(50,-96,15.5),(44,-76,15),(26,-46,11.5),(12,-28,12),(8,-16,13)]
NEAR_H=[(-108,-212,50),(-112,-172,42),(-130,-130,27),(-155,-98,17),(-153,-64,12.5),(-152,-34,12.5),(-144,-14,14)]
FAR_H=[(-84,-190,38),(-62,-152,31),(-56,-116,20),(-72,-88,15.5),(-58,-56,12),(-52,-32,12),(-44,-14,13.5)]
HOOF=lambda x,y,a=0:f'<g transform="translate({P(x)} {P(y)}) rotate({a})"><path d="M-15 -4L15 -4L23 15H-17Z" fill="HC"/><path d="M4 -4L15 -4L23 15H8Z" fill="HD"/></g>'
def hoofs(which,HC,HD):
    q={'nf':(152,-14,0),'ff':(4,-14,18),'nh':(-142,-14,0),'fh':(-42,-14,0)}
    return ''.join(HOOF(*q[k]).replace('HC',HC).replace('HD',HD) for k in which)
MANE=[(176,-412,1),(154,-438),(118,-430),(86,-404),(44,-398,1),(66,-380),(56,-360),(14,-346,1),(42,-336),(34,-314),(-8,-294,1),(26,-282),(66,-276),(98,-312),(116,-352),(140,-386)]
FORE=[(158,-418,1),(178,-430),(204,-416),(222,-384,1),(202,-392),(196,-374,1),(184,-396),(172,-404)]
TAIL=[(-146,-262),(-176,-282),(-214,-272),(-240,-236),(-244,-196),(-262,-164),(-296,-146,1),(-266,-134),(-232,-140),(-240,-116),(-262,-102,1),(-222,-100),(-194,-128),(-184,-168),(-186,-208),(-172,-230),(-150,-232)]
def animal(kind, uid):
    """svg markup for the horse or its striped twin: one outline, two coats"""
    horse = kind=='horse'
    base,shade,far,light,line = ('#b0603a','#8a4429','#7a3b25','#cf8152','#3a1a16') if horse else ('#fffaf6','#d8cdea','#b9abd6','#ffffff','#1d1238')
    hc,hd = ('#3b1f2b','#23101c')
    mane,mane2 = ('#46203a','#2d1226') if horse else ('#e9e1f6','#d8cdea')
    o=[]; a=o.append
    fp=lambda d,f,ex='':a(f'<path d="{d}" fill="{f}"{ex}/>')
    sp=lambda d,c,w:a(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
    cid=f'{uid}c{kind[0]}'; fid=f'{uid}f{kind[0]}'; mid=f'{uid}m{kind[0]}'; tid=f'{uid}t{kind[0]}'
    body=cr(BODY); nf,ff,nh,fh=limb(NEAR_F),limb(FAR_F),limb(NEAR_H),limb(FAR_H); tail=cr(TAIL); mn=cr(MANE)
    a(f'<clipPath id="{cid}"><path d="{body}"/><path d="{nf}"/><path d="{nh}"/></clipPath><clipPath id="{fid}"><path d="{ff}"/><path d="{fh}"/></clipPath><clipPath id="{mid}"><path d="{mn}"/></clipPath><clipPath id="{tid}"><path d="{tail}"/></clipPath>')
    # tail
    fp(tail,mane)
    if horse: sp('M-168 -262C-206 -262 -226 -232 -226 -196C-226 -168 -240 -152 -258 -146',lighten(mane,.18),8); sp('M-160 -246C-190 -240 -204 -214 -204 -180',mane2,7)
    else:
        a(f'<g clip-path="url(#{tid})">')
        for d in ('M-166 -290Q-160 -262 -164 -228','M-192 -292Q-184 -262 -184 -226','M-222 -284Q-204 -256 -180 -214','M-248 -250Q-222 -232 -180 -190','M-256 -212Q-226 -202 -180 -168'): sp(d,line,11.5)
        fp('M-310 -184Q-240 -182 -170 -148L-170 -80L-310 -80Z',line); a('</g>')
    # far legs
    fp(ff,far); fp(fh,far)
    if horse: 
        a(f'<g clip-path="url(#{fid})"><path d="M4 -56L52 -36L30 10L-16 10L-14 -30Z" fill="#cbbfe0"/></g>')
    else:
        a(f'<g clip-path="url(#{fid})">')
        for (x,y,w,r) in ((62,-128,60,12),(55,-104,60,14),(44,-80,60,20),(32,-56,60,30),(18,-36,60,30),(-62,-136,70,-14),(-64,-112,70,-8),(-72,-88,70,6),(-66,-64,70,14),(-58,-42,70,10)): a(f'<rect x="{-w/2}" y="-5.5" width="{w}" height="11" fill="{line}" transform="translate({x} {y}) rotate({r})"/>')
        a('</g>')
    a(hoofs(('ff','fh'),darken(hc,.2),hd))
    # near body and legs
    fp(body,base); fp(nf,base); fp(nh,base)
    a(f'<g clip-path="url(#{cid})">')
    # belly and leg shade, light on the back
    SH=''; shade0=shade; shade=mix(base,shade,.62)
    fp('M-70 -182C-50 -164 -20 -162 20 -162C62 -160 96 -174 122 -206L130 -150L70 -120H-84L-90 -140Z',shade,SH)
    fp('M190 -304C164 -292 152 -262 144 -232C136 -204 124 -186 104 -168L150 -150L206 -288Z',shade,SH)
    fp('M-66 -200Q-72 -160 -98 -136L-126 -112L-146 -92L-147 -50L-144 -8L-118 4L-126 -34L-134 -60L-128 -96L-76 -136Z',shade,SH)
    fp('M116 -200L108 -152L124 -112L135 -84L138 -46L142 -10L176 4L172 -30L158 -50L162 -96L150 -190Z',shade,SH); shade=shade0
    if horse:
        sp('M-138 -262C-104 -286 -60 -268 -14 -258C30 -254 60 -270 84 -300',light,11)
        # white socks and a white blaze: marks that must come back
        fp('M120 -46L166 -46L180 10L110 10Z','#fffaf6'); fp('M-166 -40L-120 -40L-110 10L-176 10Z','#fffaf6')
        fp('M178 -416C196 -404 214 -376 232 -350C244 -334 252 -324 250 -318L236 -326C224 -344 206 -366 190 -384Z','#fffaf6')
    else:
        S=[]
        # barrel: from the back down, and from the belly up, tapered
        for (x0,y0,cx,cy,x1,y1,w) in ((44,-300,64,-240,58,-176,10),(12,-290,34,-232,24,-166,10.5),(-20,-290,2,-230,-10,-164,10.5),(-50,-296,-30,-240,-44,-172,10),
              (42,-126,48,-160,42,-196,8),(8,-122,14,-158,8,-190,8),(-26,-122,-20,-156,-26,-190,8),(-60,-126,-52,-156,-56,-186,7),
              # shoulder and chest
              (80,-314,98,-250,90,-190,10.5),(132,-160,112,-190,112,-232,9),(166,-262,140,-264,112,-290,8),(160,-228,138,-232,118,-262,8),(148,-196,128,-206,112,-226,7),
              # neck
              (100,-346,122,-318,150,-300,9),(114,-374,140,-344,170,-326,9),(130,-398,152,-368,178,-352,7.5),
              # rump and thigh sweep
              (-78,-300,-62,-244,-78,-196,10),(-104,-300,-86,-236,-112,-184,10.5),(-130,-290,-108,-226,-142,-176,10.5),(-154,-262,-128,-214,-160,-170,9.5),
              (-166,-222,-146,-200,-168,-150,6)):
            fp(leafy(x0,y0,cx,cy,x1,y1,w,w*.8),line)
        for (x,y,w,r) in ((108,-138,80,18),(116,-114,70,18),(128,-90,60,12),(134,-68,60,6),(138,-48,60,4),(144,-29,60,8), (-122,-150,110,-26),(-132,-126,90,-22),(-144,-102,80,-14),(-148,-78,70,-2),(-146,-56,70,0),(-148,-34,70,-4)):
            a(f'<path d="M{-w/2} -6Q0 -1 {w/2} -6V5Q0 9 {-w/2} 5Z" fill="{line}" transform="translate({x} {y}) rotate({r})"/>')
        # face: thin stripes and a dark muzzle
        for (x0,y0,cx,cy,x1,y1,w) in ((196,-398,190,-372,176,-352,5),(210,-380,204,-360,190,-338,5),(224,-362,218,-344,206,-326,4.5),(172,-300,180,-318,188,-326,4.5)): fp(leafy(x0,y0,cx,cy,x1,y1,w,w*.8),line)
        fp('M232 -348C224 -326 222 -304 214 -284L262 -270L272 -330Z',line)
    a('</g>')
    # near foreleg edge against the chest, thigh edge
    if horse: sp('M66 -196C70 -168 84 -148 92 -128',darken(shade,.12),5); sp('M-66 -206C-66 -176 -84 -152 -102 -128',darken(shade,.12),5)
    a(hoofs(('nf','nh'),hc,hd))
    # ears
    fp(cr([(140,-402,1),(136,-436),(152,-458,1),(166,-436),(166,-408,1)]),shade if horse else '#b9abd6'); fp(cr([(158,-406,1),(158,-440),(178,-464,1),(188,-438),(182,-406,1)]),base); fp(cr([(166,-410,1),(166,-436),(177,-450,1),(182,-434),(177,-408,1)]),'#ff8fb0')
    if not horse: fp('M165 -446L178 -464L187 -444Z',line)
    # mane
    fp(mn,mane)
    if horse: sp('M150 -422C120 -404 100 -372 84 -344',lighten(mane,.18),8); sp('M118 -384C104 -352 84 -324 58 -300',mane2,7)
    else:
        a(f'<g clip-path="url(#{mid})">')
        for (x,y,r) in ((150,-420,-30),(124,-404,-42),(102,-376,-54),(82,-346,-52),(58,-318,-50),(34,-294,-40)): a(f'<rect x="-7" y="-46" width="14" height="92" fill="{line}" transform="translate({x} {y}) rotate({r})"/>')
        a('</g>')
    fp(cr(FORE),mane if horse else line)
    # face
    a(f'<ellipse cx="203" cy="-352" rx="11.5" ry="15" fill="#1d1238"/><circle cx="207" cy="-358" r="4.6" fill="#fff"/><circle cx="199" cy="-345" r="2.2" fill="#fff"/>')
    sp('M189 -368Q200 -379 215 -370',line,5)
    a(f'<ellipse cx="243" cy="-307" rx="4.4" ry="5.8" fill="{"#3a1a16" if horse else "#7a6aa6"}"/>'); sp('M251 -292Q236 -287 222 -299',"#5b2a1c" if horse else '#8f7fbd',5)
    if horse: a('<ellipse cx="192" cy="-322" rx="11.5" ry="8" fill="#ff8f7a" opacity=".55"/>')
    # a tiny rider on the rump: it gets the stripes too, as the page tells
    b0,b1,b2=('#ffd23f','#eda61a','#ff7a3d') if horse else ('#fffaf6','#d8cdea','#ff7a3d')
    a('<g transform="translate(-74 -284)">'); sp('M-6 0V-12M7 0V-12',b2,4.5)
    fp('M-24 -30L-46 -44L-42 -24Z',b1); fp('M-28 -30C-28 -54 -12 -70 6 -70C26 -70 36 -54 32 -36C28 -18 14 -8 -2 -8C-18 -8 -28 -18 -28 -30Z',b0); fp('M32 -36C28 -18 14 -8 -2 -8C-10 -8 -17 -11 -22 -16C0 -14 20 -24 32 -44Z',b1)
    if not horse: 
        for q in ('M-14 -62Q-6 -40 -14 -14','M2 -70Q10 -44 2 -10','M-24 -46Q-18 -34 -24 -22'): sp(q,line,5.5)
    fp('M28 -56L50 -48L30 -40Z',b2); a('<circle cx="17" cy="-52" r="5.5" fill="#1d1238"/><circle cx="19" cy="-54" r="2" fill="#fff"/>'); a('</g>')
    # halter and flower: they never change
    sp('M233 -345C222 -330 217 -312 217 -289',"#4b5cf0",9); sp('M220 -326C200 -318 178 -326 164 -392',"#4b5cf0",9); a('<circle cx="219" cy="-325" r="8" fill="#ffd23f"/><circle cx="219" cy="-325" r="3.2" fill="#4b5cf0"/>')
    a('<g transform="translate(150 -400)">'+''.join(f'<ellipse cx="0" cy="-13" rx="9" ry="12.5" fill="{"#ff5577" if k%2 else "#ff7f9b"}" transform="rotate({k*72})"/>' for k in range(5))+'<circle r="6.5" fill="#ffd23f"/></g>')
    return ''.join(o)
# Leaves are drawn once in local units, tip up from (0,0); colour comes from the <use fill>, shading is black/white on top.
def monstera():
    """heart leaf, 200 long, notched edge"""
    W=lambda t:98*math.sin(math.pi*min(1,max(0,t))**.62)**.9
    side=[]; ny=[.20,.36,.52,.68,.82]
    def pt(t,f=1): return (W(t)*f, 34-(234)*t)
    R=[(0,-6,1),(26,24),(62,30)]
    edges=[.16]+ny+[1]
    for i in range(len(edges)-1):
        a,b=edges[i],edges[i+1]
        for q in (.12,.5,.86):
            t=a+(b-a)*q; R.append((*pt(t), 0))
        if i<len(edges)-2:
            t=b; R.append((W(t)*.30, pt(t)[1]+16, 1))
    R.append((0,-206,1))
    L=[(-p[0],p[1],(p[2] if len(p)>2 else 0)) for p in reversed(R[1:-1])]
    d=cr(R+L)
    half=cr(R)
    veins=''.join(f'M0 {P(-10-i*33)}Q{P(26*s_)} {P(-26-i*33)} {P(s_*(58-i*7))} {P(-44-i*31)}' for i in range(5) for s_ in(-1,1))
    return f'<path d="{d}"/><path d="{half}" fill="#00313a" opacity=".22"/><path d="M0 40L0 -196" stroke="#fff" stroke-width="5" opacity=".28" stroke-linecap="round"/><path d="{veins}" fill="none" stroke="#fff" stroke-width="3" opacity=".16" stroke-linecap="round"/>'
def blade(L=240,w=44,cuts=5):
    """banana leaf: long, gently wavy, a few cuts"""
    R=[(0,0,1)]
    for i in range(1,cuts+1):
        t=i/(cuts+1); ww=w*math.sin(math.pi*t**.8); R.append((ww*1.02,-L*(t-.05))); 
        if i%2==0: R.append((ww*.62,-L*t-2,1)); R.append((ww*1.0,-L*(t+.02)))
    R.append((0,-L,1)); Lf=[(-p[0]*.96,p[1]+6,(p[2] if len(p)>2 else 0)) for p in reversed(R[1:-1])]
    return f'<path d="{cr(R+Lf)}"/><path d="{cr(R)}" fill="#00313a" opacity=".2"/><path d="M0 6L0 {P(-L*.96)}" stroke="#fff" stroke-width="5" opacity=".3" stroke-linecap="round"/>'
def banana(col,col2,n=6):
    """a clump of banana leaves; colours are fixed"""
    A=[(-64,.62,col2),(58,.66,col2),(-36,.86,col),(34,.9,col2),(-8,1.02,col),(14,.8,col)][:n]
    return ''.join(f'<g transform="rotate({a}) scale({k})" fill="{q}">{bent()}</g>' for a,k,q in A)
def bent(L=230,w=46):
    """one banana leaf that bows to the right at the tip"""
    mid=[(0,0),(2,-L*.35),(16,-L*.68),(46,-L*.93)]
    S=spl(mid,8); n=len(S); R=[]; Q=[]
    for i,(x,y) in enumerate(S):
        t=i/(n-1); x0,y0=S[max(0,i-1)]; x1,y1=S[min(n-1,i+1)]; l=math.hypot(x1-x0,y1-y0) or 1; nx,ny=-(y1-y0)/l,(x1-x0)/l; ww=w*math.sin(math.pi*min(1,(t*.93+.07))**.75)**.8 if i<n-1 else 0
        if i in (7,12,17): ww*=.72
        R.append((x+nx*ww,y+ny*ww)); Q.append((x-nx*ww,y-ny*ww))
    full='M'+'L'.join(f'{P(a)} {P(b)}' for a,b in R+Q[::-1])+'Z'; half='M'+'L'.join(f'{P(a)} {P(b)}' for a,b in R+[(p[0],p[1]) for p in S[::-1]])+'Z'
    return f'<path d="{full}"/><path d="{half}" fill="#00313a" opacity=".2"/><path d="M'+'L'.join(f'{P(a)} {P(b)}' for a,b in S)+'" fill="none" stroke="#fff" stroke-width="4.5" opacity=".28" stroke-linecap="round"/>'
def frond(L=260,n=13,drop=70,wl=78):
    """arching palm frond: spine from (0,0) to the right, leaflets hanging on both sides"""
    d=''; sp=lambda t:(L*t, -drop*1.5*math.sin(math.pi*t*.62)+drop*1.25*t*t)
    for i in range(1,n+1):
        t=i/(n+.2); x,y=sp(t); x2,y2=sp(min(1,t+.02)); a=math.atan2(y2-y,x2-x); l=wl*math.sin(math.pi*(t*.86+.12))**.7+14
        for sg,sl in ((1,.62),(-1,.62)):
            b=a+sg*(1.02-.5*t); tx,ty=x+l*math.cos(b),y+l*math.sin(b)+l*.10; nx,ny=-math.sin(b)*7.5,math.cos(b)*7.5; mx,my=(x+tx)/2,(y+ty)/2
            d+=f'M{P(x)} {P(y)}Q{P(mx+nx)} {P(my+ny)} {P(tx)} {P(ty)}Q{P(mx-nx)} {P(my-ny)} {P(x)} {P(y)}Z'
    S=[sp(i/12) for i in range(13)]
    return f'<path d="{d}"/><path d="M'+'L'.join(f'{P(a)} {P(b)}' for a,b in S)+'" fill="none" stroke="#fff" stroke-width="4.5" opacity=".28" stroke-linecap="round"/>'
def fern(L=150,n=9):
    d=''
    for i in range(n):
        t=(i+.6)/n; y=-L*t; l=46*math.sin(math.pi*(t*.8+.2))**.8+6
        for s_ in(-1,1): d+=f'M0 {P(y+7)}Q{P(s_*l*.6)} {P(y+1)} {P(s_*l)} {P(y-l*.42)}Q{P(s_*l*.4)} {P(y-l*.42)} 0 {P(y-7)}Z'
    return f'<path d="{d}M-4 0L0 {P(-L-8)}L4 0Z"/>'
def tuft(): return '<path d="M-26 0Q-30 -26 -44 -40Q-18 -32 -12 -8Q-14 -40 -20 -62Q2 -44 2 -8Q8 -40 24 -54Q20 -26 14 -6Q26 -26 44 -30Q30 -16 26 0Z"/>'
def hibiscus(a='#ff5577',b='#ff8fb0',c_='#ffd23f'):
    p='M0 0C-34 -14 -38 -56 -14 -66C-6 -70 6 -70 14 -66C38 -56 34 -14 0 0Z'
    return ''.join(f'<path d="{p}" fill="{a if k%2 else mix(a,b,.55)}" transform="rotate({k*72})"/>' for k in range(5))+''.join(f'<path d="M0 -12Q4 -34 0 -50" stroke="{darken(a,.25)}" stroke-width="3.5" fill="none" stroke-linecap="round" transform="rotate({k*72})"/>' for k in range(5))+f'<circle r="15" fill="{darken(a,.32)}"/><path d="M0 0Q14 -10 24 -30" stroke="{c_}" stroke-width="7" fill="none" stroke-linecap="round"/><circle cx="25" cy="-32" r="6" fill="#fff3c4"/><circle cx="17" cy="-32" r="4.5" fill="#fff3c4"/><circle cx="30" cy="-23" r="4.5" fill="#fff3c4"/>'
def flamingo():
    """side view, facing left, feet at (0,0), about 230 tall"""
    neck=limb([(18,-128,13),(-14,-134,12),(-34,-152,10.5),(-28,-178,9.5),(-6,-196,9),(2,-216,9),(-12,-232,11),(-28,-228,10)],6)
    body='M-22 -122C-20 -150 14 -160 44 -150C70 -142 92 -118 112 -104C92 -98 70 -86 42 -84C8 -82 -20 -96 -22 -122Z'
    return (f'<path d="M20 -92L18 -48L22 0" stroke="#d9567f" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M36 -92L44 -52L16 -44L30 -40" stroke="#d9567f" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M6 1L38 1" stroke="#d9567f" stroke-width="7" stroke-linecap="round"/>'
      f'<path d="{neck}" fill="#ff8fb0"/><path d="{body}" fill="#ff8fb0"/><path d="M0 -92C36 -84 70 -96 112 -104C92 -96 70 -86 42 -84C22 -83 8 -86 0 -92Z" fill="#d9567f"/><path d="M8 -124C22 -146 60 -138 100 -110C76 -108 58 -100 38 -102C20 -104 8 -110 8 -124Z" fill="#ff5577"/><path d="M20 -122C34 -132 58 -126 78 -114" stroke="#ffc6d9" stroke-width="5" fill="none" stroke-linecap="round"/>'
      f'<path d="M-24 -240C-40 -242 -50 -230 -50 -212L-46 -204C-40 -210 -34 -218 -22 -220Z" fill="#fff3ea"/><path d="M-50 -216L-46 -200C-40 -206 -38 -212 -36 -219Z" fill="#1d1238"/><circle cx="-13" cy="-234" r="4" fill="#1d1238"/><circle cx="-14.4" cy="-235.5" r="1.4" fill="#fff"/>')
def toucan():
    """perched, facing right, feet at (0,0), about 150 tall"""
    return ('<path d="M-30 -30L-74 34L-52 40L-14 -10Z" fill="#23205c"/><path d="M-44 -56C-48 -110 -8 -146 30 -136C54 -130 58 -104 48 -84C40 -44 18 -4 -8 -2C-32 -4 -42 -28 -44 -56Z" fill="#2f2a78"/><path d="M4 -132C38 -142 58 -124 52 -98C46 -74 22 -64 6 -72C-10 -86 -12 -118 4 -132Z" fill="#fff6ea"/>'
      '<path d="M44 -124C84 -146 132 -128 142 -84C122 -92 88 -88 48 -92Z" fill="#ffb71f"/><path d="M48 -92C88 -88 122 -92 142 -84C118 -70 78 -72 50 -82Z" fill="#ff7a3d"/><path d="M126 -110C138 -102 142 -92 142 -84C136 -86 128 -87 120 -88C126 -94 128 -102 126 -110Z" fill="#23205c"/>'
      '<circle cx="28" cy="-108" r="15" fill="#33c3b5"/><circle cx="29" cy="-108" r="8.5" fill="#1d1238"/><circle cx="32" cy="-111" r="3" fill="#fff"/><path d="M-42 -58C-34 -84 -10 -84 2 -60C8 -36 -4 -14 -18 -8C-34 -18 -42 -38 -42 -58Z" fill="#4b5cf0"/><path d="M-30 -52Q-16 -58 -6 -48M-28 -36Q-16 -42 -8 -32" stroke="#8f9bff" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M-10 -2V8M4 -4V8" stroke="#ff7a3d" stroke-width="8" stroke-linecap="round"/>')
def lily(r=60,flower=False):
    o=f'<path d="M0 0L{P(r*.94)} {P(-r*.16)}A{r} {P(r*.42)} 0 1 1 {P(r*.6)} {P(-r*.34)}Z" fill="#17a673"/><path d="M{P(-r)} 0A{r} {P(r*.42)} 0 0 0 {P(r*.94)} {P(r*.10)}L{P(r*.9)} {P(r*.2)}A{r} {P(r*.42)} 0 0 1 {P(-r)} {P(r*.06)}Z" fill="#0d7a5e"/><path d="M{P(-r*.7)} {P(-r*.06)}Q{P(-r*.3)} {P(-r*.26)} {P(r*.1)} {P(-r*.28)}" stroke="#7fe0a0" stroke-width="4" fill="none" stroke-linecap="round"/>'
    if flower:
        pet=lambda a,c_,k:f'<path d="M0 0C-13 -14 -11 -36 0 -46C11 -36 13 -14 0 0Z" fill="{c_}" transform="rotate({a}) scale({k})"/>'
        o+=f'<g transform="translate({P(-r*.1)} {P(-r*.08)})">'+''.join(pet(a,'#ff8fb0',1) for a in(-74,74,-46,46))+''.join(pet(a,'#ffc6d9',.98) for a in(-24,24))+pet(0,'#fff0f5',.92)+'<circle cy="-8" r="7" fill="#ffb71f"/></g>'
    return o
INK='#10363f'
def owl(s):
    """the judge: about 250 tall, sits on y=0, looks left. Wing tip that holds the photo is at about (-86,-92)"""
    fp=lambda d,f,op=None:s.path(d,f,opacity=op)
    base,dk,lt,cream='#c23d78','#8a2f5f','#e0689a','#ffe9ee'
    # tail and feet
    # body
    fp('M-78 -96C-86 -34 -44 4 0 4C44 4 86 -34 78 -96C78 -150 46 -178 0 -178C-46 -178 -78 -150 -78 -96Z',base)
    fp('M78 -96C78 -140 58 -166 28 -175C52 -140 60 -60 10 4C52 2 86 -36 78 -96Z',dk)
    # belly with scallops
    fp('M-50 -78C-52 -26 -24 -4 0 -4C24 -4 52 -26 50 -78C40 -112 -40 -112 -50 -78Z',cream)
    for y,xs in ((-74,(-28,0,28)),(-54,(-40,-14,14,40)),(-34,(-26,0,26)),(-16,(-10,12))):
        for x in xs: fp(f'M{x-13} {y}Q{x} {y+20} {x+13} {y}Q{x} {y+8} {x-13} {y}Z','#ff9dbb')
    # right wing at rest, on the hip
    fp('M70 -128C104 -108 112 -58 84 -22C74 -34 62 -60 60 -92Z',dk); s.path('M80 -100Q94 -74 84 -46M72 -84Q80 -66 76 -46',stroke=base,sw=6)
    # head
    fp('M-84 -170C-96 -210 -92 -238 -98 -262C-76 -252 -58 -248 -44 -246C-16 -254 16 -254 44 -246C58 -248 76 -252 98 -262C92 -238 96 -210 84 -170C74 -132 -74 -132 -84 -170Z',base)
    fp('M84 -170C96 -210 92 -238 98 -262C76 -252 58 -248 44 -246C60 -220 66 -170 40 -142C62 -146 80 -154 84 -170Z',dk)
    # judge's wig: rolls down both sides and over the crown
    wig,ws='#fffaf6','#d5cbea'
    fp('M-70 -228C-66 -276 -30 -288 0 -288C30 -288 66 -276 70 -228C40 -248 -40 -248 -70 -228Z',wig); fp('M20 -286C46 -280 66 -266 70 -228C62 -234 50 -240 38 -243C42 -262 36 -276 20 -286Z',ws)
    s.path('M-44 -252Q-40 -270 -28 -280M-14 -254Q-14 -272 -8 -286M16 -254Q16 -270 12 -284',stroke=ws,sw=5)
    for sx in (-1,1):
        for k,(x,y) in enumerate(((84,-222),(92,-192),(92,-162),(84,-134))):
            s.ellipse(sx*x,y,23,17,ws if sx>0 else wig); s.ellipse(sx*x+(-3 if sx<0 else -4),y-3,17,11.5,wig); s.path(f'M{sx*x-8} {y-1}a7.5 5.5 0 1 1 7 6',stroke=ws,sw=4)
    # eyes
    for x in (-36,36):
        s.circle(x,-192,37,'#ffb71f' if x<0 else '#f3a50c'); s.circle(x,-192,30,'#fffdf5'); s.circle(x-9,-189,17,'#1d1238'); s.circle(x-14,-196,6,'#ffffff'); s.circle(x-4,-182,3,'#ffffff')
    s.path('M-72 -226Q-48 -240 -14 -218',stroke='#5e1f45',sw=9); s.path('M72 -232Q46 -240 14 -218',stroke='#5e1f45',sw=9)
    fp('M-13 -178Q0 -190 13 -178Q8 -154 0 -146Q-8 -154 -13 -178Z','#ff8a2b'); fp('M0 -184Q8 -184 13 -178Q8 -154 0 -146Z','#e06a12')
    # feet
    for x in (-24,24):
        for d in (-11,0,11): s.ellipse(x+d,6,7,11,'#ff8a2b' if d<11 else '#e06a12')
def owl_wing(s):
    """drawn over the photo so that the feathers grip it"""
    s.path('M-60 -140C-92 -132 -112 -110 -118 -84C-108 -78 -100 -80 -94 -86C-94 -74 -86 -72 -78 -80C-74 -68 -64 -70 -58 -82C-48 -96 -46 -124 -60 -140Z','#d8548a'); s.path('M-70 -124Q-90 -112 -98 -94M-60 -112Q-74 -104 -80 -90',stroke='#ff9dbb',sw=5)
def stump(s,h=74):
    s.ellipse(8,h+6,128,20,'#063f49',opacity=.45)
    s.path(f'M-92 0L-100 {h-16}Q-122 {h-6} -134 {h+8}Q-96 {h+4} -78 {h+12}Q-40 {h+20} 0 {h+12}Q44 {h+22} 80 {h+10}Q104 {h+4} 134 {h+8}Q118 {h-6} 100 {h-16}L92 0Z','#a5582f'); s.path(f'M40 6L30 {h+14}Q60 {h+16} 80 {h+10}Q104 {h+4} 134 {h+8}Q118 {h-6} 100 {h-16}L92 0Z','#7f3f24')
    s.path(f'M-62 20V{h-12}M-30 28V{h}M4 24V{h-20}M66 22V{h-8}',stroke='#7f3f24',sw=6)
    s.ellipse(0,0,93,20,'#ffcf8f'); s.ellipse(0,0,93,20,'none'); s.path('M-93 0A93 20 0 0 0 93 0A93 24 0 0 1 -93 0Z','#e09a55'); s.ellipse(-4,-1,58,11,'#f0b06a'); s.ellipse(-6,-1,28,5,'#d98a45')
def photo(s,x,y,w,h,rot,inner,frame='#fffaf6'):
    with s.at(x,y,1,rot):
        s.rect(-w/2+5,-h/2+8,w,h,NIGHT,r=8,opacity=.25); s.rect(-w/2,-h/2,w,h,frame,r=8); s.path(f'M{-w/2+4} {h/2-3}H{w/2-4}',stroke='#d8cdea',sw=5)
        m=w*.065; cp=s.clip(f'<rect x="{P(-w/2+m)}" y="{P(-h/2+m)}" width="{P(w-2*m)}" height="{P(h-2*m)}" rx="4"/>')
        s.raw(f'<g clip-path="{cp}">'); inner(); s.raw('</g>')
def knob(s,x,y,r,c,a=0):
    s.circle(x+r*.12,y+r*.2,r*1.06,'#0b1b40',opacity=.35); s.circle(x,y,r,darken(c,.22)); s.circle(x,y,r*.8,c); s.path(f'M{P(x-r*.5)} {P(y-r*.2)}a{P(r*.55)} {P(r*.55)} 0 0 1 {P(r*.45)} {P(-r*.38)}',stroke=lighten(c,.6),sw=r*.16)
    t=math.radians(a); s.line(x+r*.1*math.cos(t),y+r*.1*math.sin(t),x+r*.62*math.cos(t),y+r*.62*math.sin(t),'#fff',r*.24)
def board(s,x,y,w,h,text,fill,col,size,rot=0):
    with s.at(x,y,1,rot):
        s.rect(-w/2+5,-h/2+9,w,h,NIGHT,r=16,opacity=.28); s.rect(-w/2,-h/2+6,w,h,darken(fill,.32),r=16); s.rect(-w/2,-h/2,w,h,fill,r=16); s.rect(-w/2+7,-h/2+7,w-14,h-14,'none',r=10,stroke=lighten(fill,.45),sw=4); s.label(0,1,text,size=size,color=col,weight=800)
DX,DY,W=128,-104,48          # gantry: depth step to the far foot, leg width along the trail
TY=-74                       # the top edge rises less than the ground does (a little perspective)
def arch_back(s,col,H=292,b=42):
    """far leg of the gantry. Origin: centre of the trail on the ground; near foot front-left, far foot back-right"""
    dk=darken(col,.34); x0=DX/2-W/2; yb=DY/2; yt=-DY/2-H+TY
    s.ellipse(DX/2+4,yb+3,W*.8,11,'#063f49',opacity=.4)
    s.rect(x0,yt,W,yb-yt,darken(col,.2)); s.poly([(x0+W,yt),(x0+W+11,yt-7),(x0+W+11,yb-9),(x0+W,yb)],dk); s.rect(x0-5,yb-20,W+10,22,darken(col,.42),r=6)
def arch_front(s,col,H=292,b=42,knobs=()):
    dk,lt=darken(col,.34),lighten(col,.35); xn=-DX/2-W/2; yb=-DY/2; yt=yb-H
    s.poly([(xn+W,yt),(xn+W+DX,yt+TY),(xn+W+DX,yt+TY+b*.86),(xn+W,yt+b)],dk); s.poly([(xn,yt),(xn+W,yt),(xn+W+DX,yt+TY),(xn+DX,yt+TY)],lt)
    s.line(xn+W,yt+b*.5,xn+W+DX,yt+TY+b*.43,darken(col,.12),7)
    s.ellipse(-DX/2+10,yb+4,W,14,'#063f49',opacity=.45)
    s.poly([(xn+W,yt+b),(xn+W+13,yt+b-9),(xn+W+13,yb-11),(xn+W,yb)],dk); s.rect(xn,yt,W,H,col); s.path(f'M{xn+7} {yb-36}V{yt+9}H{xn+W-14}',stroke=lighten(col,.6),sw=5)
    s.poly([(xn+W+6,yb-26),(xn+W+19,yb-37),(xn+W+19,yb-11),(xn+W+6,yb+2)],darken(col,.55)); s.rect(xn-6,yb-26,W+12,28,darken(col,.42),r=6)
    for k,(dy,c,a) in enumerate(knobs): knob(s,-DX/2,yt+dy,16,c,a)
def beam_pt(t,H=292,b=42):
    """a point on the lower edge of the beam's side; t=0 near, 1 far"""
    return (-DX/2+W/2+DX*t, -DY/2-H+b+(TY-b*.14)*t)
def brush(s,x,y,k=1):
    with s.at(x,y,k):
        s.rect(-4,-14,8,30,'#ffcf8f',r=3); s.rect(-10,14,20,13,'#e8ecff',r=3); s.rect(2,14,8,13,'#aab4e6',r=3); s.path('M-11 27H11C13 44 7 52 2 62C-6 54 -13 44 -11 27Z','#1d1238'); s.path('M-5 32Q-6 42 -2 50',stroke='#5b4a92',sw=3.5)
def shower(s,x,y,k=1,l=58):
    with s.at(x,y,k):
        for q in (-11,-4,4,11): s.line(q,16,q*1.7,16+l,'#c9f7ff',4.5,dash='14 9')
        s.poly([(-7,-6),(7,-6),(16,12),(-16,12)],'#e8ecff'); s.poly([(1,-6),(7,-6),(16,12),(5,12)],'#aab4e6'); s.rect(-17,10,34,7,'#8f9bdc',r=3)
KEY='carnegie-mellon-zhu-1'
s=Scene(KEY,'teal-pink',title='A horse makes a round trip through two networks',desc='A jungle trail makes a closed loop. A brown horse sets off, walks under a machine that adds stripes, is checked by an owl judge as a zebra, walks under a second machine that takes the stripes off, and comes back to Chip, who compares it with its first photo.')
c=s.c
D=lambda i,g:s.defs.append(f'<g id="z1{i}">{g}</g>')
D('h',animal('horse','z1a')); D('z',animal('zebra','z1b'))
for i,g in (('mo',monstera()),('bl',blade()),('fr',frond()),('fe',fern()),('tu',tuft()),('hi',hibiscus()),('hp',hibiscus('#ff8fb0','#ffc6d9')),('ha',hibiscus('#ffb71f','#ffe08a','#ff5577')),('fl',flamingo()),('to',toucan()),('li',lily()),('lf',lily(62,True))): D(i,g)
def use(i,x,y,k=1,r=0,f=None,flip=False): s.raw(f'<use href="#z1{i}" transform="translate({P(x)} {P(y)}) rotate({P(r)}) scale({"-" if flip else ""}{k} {k})"'+(f' fill="{f}"' if f else '')+'/>')
R=random.Random(7)
# ------------------------------------------------------------ sky and far jungle
s.rect(-2,-2,1604,420,s.grad('#ff86a8','#ffb3c0','#ffe3c4'))
s.rays(800,-40,'#fff6dc',n=26,r=900,opacity=.30)
def canopy(y,col,amp,n,seed):
    q=random.Random(seed); d=f'M-20 {y+260}V{y}'; x=-20; st=1660/n; e=f'M-20 {y}'
    for i in range(n):
        r=st*q.uniform(.52,.66); h=q.uniform(-amp,amp); g=f'Q{P(x+st*.1)} {P(y-r+h)} {P(x+st*.5)} {P(y-r*.95+h)}T{P(x+st)} {P(y+q.uniform(-8,8))}'; d+=g; e+=g; x+=st
    s.path(d+f'V{y+260}Z',col); s.path(e,stroke=lighten(col,.3),sw=5)
def palm(x,y,h,k,col,tcol,lean=20,seed=0):
    q=random.Random(seed); s.path(f'M{x-9*k} {y}Q{x+lean*.2} {y-h*.5} {x+lean-5*k} {y-h}H{x+lean+6*k}Q{x+lean*.3+14*k} {y-h*.5} {x+10*k} {y}Z',tcol)
    for a in (150,185,212,-32,-4,28,-88): 
        aa=a+q.uniform(-8,8); fl=abs(a)>90; use('fr',x+lean,y-h,k*.62,aa-180 if fl else aa,col,flip=fl)
canopy(168,'#ffb6b6',26,11,1)
for x,h,k,l,sd in ((486,190,.78,-16,1),(612,236,.88,14,2),(1118,205,.84,18,3),(60,215,.9,20,6),(1548,215,.9,-20,5)): palm(x,310,h,k,'#79cbb9','#8fb7a6',l,sd)
canopy(232,'#5fc3b0',22,14,2)
canopy(282,'#2fa999',20,17,3)
# ------------------------------------------------------------ hedge behind the trail
canopy(326,'#14857f',18,19,4)
s.rect(-2,340,1604,664,s.grad('#0f8580','#0b6f72','#0a5e68'))
D('b1',banana('#139a8b','#0e7776')); D('b2',banana('#0f7f7c','#0b6268',5)); D('b3',banana('#1fb39d','#128a80',4))
for i,x,y,k in (('b2',20,392,.86),('b1',118,398,.78),('b2',210,392,.62),('b1',470,384,.74),('b2',566,380,.92),('b1',668,376,.62),('b2',905,374,.8),('b1',1010,372,.7),('b2',1108,380,.92),('b1',1178,386,.70),('b2',1420,392,.78),('b1',1496,398,.84),('b2',1590,394,.9)): use(i,x,y,k,flip=(x//10)%2==0)
for x,y,k,r,f in ((170,388,.62,-38,'#149588'),(72,386,.7,30,'#0b6268'),(430,374,.55,-24,'#0f7f7c'),(520,372,.6,34,'#149588'),(628,366,.56,-40,'#0b6268'),(1064,366,.6,-30,'#149588'),(1150,372,.6,26,'#0b6268'),(1466,384,.66,-30,'#149588'),(1552,392,.7,26,'#0f7f7c')): use('mo',x,y,k,r,f)
for x,y,k,i in ((520,322,.46,'hi'),(562,336,.34,'hp'),(1128,330,.40,'hi'),(26,322,.5,'hp'),(66,350,.36,'hi'),(1560,322,.5,'hi'),(1524,352,.36,'hp')): use(i,x,y,k,R.uniform(-30,30))
for a_,b_,w1,w2,o in ((740,560,40,150,.13),(800,760,46,190,.15),(870,1010,40,160,.12)): s.poly([(a_-w1,-4),(a_+w1,-4),(b_+w2/2,352),(b_-w2/2,352)],'#fff6dc',opacity=o)
# ------------------------------------------------------------ the loop
CX,CY=800,658
def sup(cx,cy,rx,ry,n=3.0,m=96):
    pts=[]
    for i in range(m):
        t=2*math.pi*i/m; co,si=math.cos(t),math.sin(t); pts.append((cx+rx*math.copysign(abs(co)**(2/n),co), cy+ry*math.copysign(abs(si)**(2/n),si)))
    return pts
outer,inner=sup(CX,CY,738,306),sup(CX,CY-20,536,166)
s.raw('<g transform="translate(0 16)">'); s.path(cr(outer),'#0a4f58',opacity=.55); s.raw('</g>')
s.raw('<g transform="translate(0 9)">'); s.path(cr(outer),'#d9742b'); s.raw('</g>')
s.path(cr(outer),s.grad('#ffc25a','#ffae3a','#ff9d2e')); 
s.path(cr(sup(CX,CY-1,722,295)),stroke='#ffd98a',sw=6)
# clearing
s.path(cr(sup(CX,CY-14,544,170)),'#d9742b'); s.path(cr(inner),s.grad('#1fb39d','#159a8d')); s.path(cr(sup(CX,CY-17,526,160)),stroke='#4fd0b4',sw=5)
# hoof prints and painted arrows that show the way round
def hoofprint(x,y,a,k=1): s.raw(f'<path d="M-7 7C-12 -4 -7 -12 0 -12C7 -12 12 -4 7 7L3 6C6 -2 4 -7 0 -7C-4 -7 -6 -2 -3 6Z" fill="#d9742b" opacity=".75" transform="translate({P(x)} {P(y)}) scale({P(1.25*k)} {P(.8*k)}) rotate({a})"/>')
for x,y,a_ in ((92,742,-8),(118,716,-6),(88,690,0),(112,662,4),(1190,398,90),(1500,676,180),(1476,704,180),(1506,730,184),(700,866,-90),(726,930,-90),(980,872,-90),(1008,934,-90),(1050,880,-90),(1078,938,-90)): hoofprint(x,y,a_)
AR=dict(color='#fff3d6',sw=17,head=46)
s.arrow(100,618,196,474,curve=26,**AR); s.arrow(464,404,548,404,**AR); s.arrow(1400,452,1492,606,curve=30,**AR)
# pond
pond=[(420,640),(470,575),(620,540),(800,530),(980,532),(1130,560),(1196,622),(1160,690),(1010,742),(800,756),(590,742),(460,705)]
s.raw('<g transform="translate(0 -9)">'); s.path(cr(pond),'#0c7f80'); s.raw('</g>'); s.path(cr(pond),s.grad('#8ff0e4','#4fd9d6','#25b7c4'))
for x,y,w in ((560,588,90),(700,565,60),(900,560,120),(1060,590,70),(520,660,60),(640,700,110),(980,700,90),(1090,650,60),(760,610,70)): s.rect(x,y,w,7,'#e6fffa',r=3.5,opacity=.75)
# ------------------------------------------------------------ back of the loop
def an(x,y,k,kind=None,flip=False,cut=0,left='h',right='z',shadow=True):
    if shadow: s.ellipse(x+(10*k if flip else -10*k),y+4,205*k,15*k+3,'#8a3d1f',opacity=.32)
    with s.at(x,y,k,flip=flip):
        if kind: s.raw(f'<use href="#z1{kind}"/>')
        else:
            a=s.clip(f'<rect x="-330" y="-490" width="{330+cut}" height="520"/>'); b=s.clip(f'<rect x="{cut}" y="-490" width="{330-cut}" height="520"/>')
            s.raw(f'<g clip-path="{a}"><use href="#z1{left}"/></g><g clip-path="{b}"><use href="#z1{right}"/></g>')
KB=.53; YB=414
A1,A2=318,1296
with s.at(A1,YB-8): arch_back(s,'#ec2a66')
an(A1-14,YB,KB,cut=8)
with s.at(A1,YB-8):
    for t in (.10,.31,.52): brush(s,*beam_pt(t),1.06)
    for x,y,r in ((-25,-112,3.6),(-20,-84,3)): s.path(f'M{x} {y-r*2.6}Q{x+r*1.5} {y} {x} {y+r}Q{x-r*1.5} {y} {x} {y-r*2.6}Z','#1d1238')
    for x,y,w in ((18,20,15),(48,30,10),(70,14,8),(-20,34,9)): s.ellipse(x,y,w,w*.36,'#1d1238')
    arch_front(s,'#ec2a66',knobs=[(76,'#ffb71f',-60),(120,'#33c3b5',30),(164,'#4b5cf0',200)])
    board(s,20,-318,232,58,'add stripes','#fffaf6',INK,37)
with s.at(A2,YB-8): arch_back(s,'#4b5cf0')
an(A2-14,YB,KB,cut=8,left='z',right='h')
with s.at(A2,YB-8):
    for t in (.14,.36,.60,.84): shower(s,*beam_pt(t),1.0)
    s.path('M-52 28C-40 16 60 12 92 24C100 34 70 44 20 42C-20 44 -56 40 -52 28Z','#8ff0e4'); s.path('M-30 30Q0 24 26 32M34 26Q56 22 72 28',stroke='#1d1238',sw=4,opacity=.75)
    for x,y,r in ((-28,-146,13),(-10,-152,16),(12,-158,14),(30,-172,13),(-24,-130,9),(4,-140,10)): s.circle(x,y,r,'#ffffff'); s.path(f'M{x-r*.1} {y+r*.72}a{r*.75} {r*.75} 0 0 0 {r*.78} {-r*.6}',stroke='#cfe3ff',sw=3.5)
    arch_front(s,'#4b5cf0',knobs=[(76,'#ff5577',-120),(120,'#ffb71f',60),(164,'#33c3b5',-20)])
    board(s,20,-318,292,58,'take stripes off','#fffaf6',INK,37)
an(728,YB,KB,'z')
def bub(x,y,r): s.circle(x,y,r,'#e6fffa',opacity=.30); s.circle(x,y,r,'none',stroke='#ffffff',sw=max(2.6,r*.13)); s.path(f'M{P(x-r*.6)} {P(y-r*.1)}a{P(r*.6)} {P(r*.6)} 0 0 1 {P(r*.45)} {P(-r*.48)}',stroke='#ffffff',sw=max(3,r*.2))
for x,y,r in ((1436,170,15),(1462,212,21),(1440,262,11),(1492,166,11),(1474,300,13),(1186,196,14),(1164,160,9),(1510,250,8)): bub(x,y,r)
with s.at(1026,YB-70,.84):
    stump(s); owl(s)
    zp=PROPS['zebra'].replace('#d3d3d3','#fffaf6').replace('#636363','#1d1238').replace('#9b9b9b','#d8cdea')
    zeb=lambda bg,fl=True:(lambda:(s.rect(-60,-60,120,120,bg),s.path('M-60 26H60V60H-60Z',darken(bg,.12)),s.raw(f'<g transform="translate({6 if fl else -4} 4) scale({-2.3 if fl else 2.3} 2.3) translate(-16 -16)">{zp}</g>')))
    photo(s,-128,-104,110,92,-8,zeb('#ff8fb0'))
    owl_wing(s)
    photo(s,-116,62,88,74,-10,zeb('#ffd98a',False)); photo(s,112,60,88,74,9,zeb('#8ff0e4'))
s.speech(772,92,'real zebra?',tail=(188,46),size=42,color='#8a2f5f')
# ------------------------------------------------------------ front of the loop
def ripple(x,y,w): s.path(f'M{x-w} {y}q{w*.5} {w*.16} {w} {w*.16}t{w} {-w*.16}',stroke='#e6fffa',sw=5,opacity=.8)
use('fl',430,648,.68); ripple(447,650,27); use('fl',1290,612,.50)
use('lf',560,718,.72); use('li',478,684,.5); use('li',760,560,.4)
# start line, painted across the trail
qx=lambda u,v:(598+46*u-52*v+u*v*6, 812+146*v)
for i in range(2):
    for j in range(6): s.poly([qx(i/2,j/6),qx((i+1)/2,j/6),qx((i+1)/2,(j+1)/6),qx(i/2,(j+1)/6)],'#fffaf6' if (i+j)%2 else '#23205c')
KF=.74; YF=905
for x,y,k in ((322,560,.6),(360,520,.5),(1226,556,.6),(1310,640,.6),(700,512,.5),(1190,742,.6),(300,640,.6)): use('tu',x,y,k,0,'#5fd8b4')
for x,y,k,i in ((344,590,.2,'ha'),(1236,590,.2,'hp'),(1214,524,.17,'ha'),(660,506,.16,'hp')): use(i,x,y,k)
an(326,YF,KF,'h',flip=True)
# start sign
s.ellipse(630,812,34,9,'#0a4f58',opacity=.45); s.rect(621,650,18,162,'#8a4429',r=4); s.rect(632,650,7,162,'#6a3020',r=3)
with s.at(572,640,1,-3):
    sh='M-112 0L-74 -40H94a10 10 0 0 1 10 10V30a10 10 0 0 1 -10 10H-74Z'
    s.raw('<g transform="translate(4 9)">'); s.path(sh,'#7f3f24'); s.raw('</g>'); s.path(sh,'#f2a65a'); s.path('M-70 -30H60',stroke='#ffd09a',sw=5); s.path('M20 28H84M-60 30H-34',stroke='#d98a45',sw=5); s.circle(88,-2,5.5,'#7f3f24'); s.label(2,2,'start',size=50,color='#4a1f16',weight=800)
use('to',628,600,.6,flip=True)
an(1306,YF,KF,'h',flip=True)
# Chip compares the first photo with the horse that came back
CSX,CSY,CS=824,716,232
s.chip(CSX,CSY,CS,color='#ff5577',shoes='#4b5cf0',hat='explorer',mood='happy',look=(6,-2),arms=False)
s.arm(CSX-.48*CS,CSY+.10*CS,CSX-.90*CS,CSY+.26*CS,CSX-.49*CS,CSY+.41*CS,CS,'#ff5577'); s.glove(CSX-.485*CS,CSY+.40*CS,CS)
s.path(f'M{CSX+.055*CS} {CSY-.235*CS}q{.07*CS} {-.045*CS} {.135*CS} {-.005*CS}',stroke=NIGHT,sw=6)
def firstphoto():
    s.rect(-100,-100,200,130,'#ffd9e4'); s.rect(-100,30,200,100,'#ffb347'); s.rect(-100,30,200,7,'#ffd98a')
    with s.at(5,47,.232,flip=True): s.raw('<use href="#z1h"/>')
photo(s,1020,644,170,140,5,firstphoto)
hx,hy=1010,718
s.arm(CSX+.48*CS,CSY+.10*CS,CSX+.80*CS,CSY+.46*CS,hx,hy,CS,'#ff5577'); s.glove(hx,hy,CS)
s.speech(1034,492,'same horse?',tail=(-104,70),size=46,color='#8a2f5f')
# ------------------------------------------------------------ near leaves
for x,y,k,r,f in ((-20,1000,1.3,14,'#0a4f58'),(158,1050,.86,26,'#0a4f58'),(1620,1000,1.3,-14,'#0a4f58'),(1446,1050,.86,-28,'#0a4f58')): use('mo',x,y,k,r,f)
for x,y,k,r,f in ((66,1052,1.12,-20,'#139a8b'),(1536,1052,1.12,20,'#139a8b')): use('mo',x,y,k,r,f)
use('mo',-14,1030,.92,30,'#ff5577'); use('mo',1614,1032,.92,-30,'#ff5577')
for x,y,k,i in ((128,968,.60,'hp'),(20,968,.5,'ha'),(1478,968,.60,'hp'),(1584,968,.5,'ha')): use(i,x,y,k,R.uniform(-30,30))
for x in range(200,1440,62): use('tu',x+R.uniform(-14,14),1006,R.uniform(.7,1.05),0,R.choice(['#0a4f58','#0d6a6b','#0c5c62']))
for x,y,k,i in ((262,988,.3,'hi'),(700,990,.3,'hp'),(980,988,.32,'ha'),(1360,990,.3,'hi')): use(i,x,y,k,R.uniform(-30,30))
# leaves that hang into the top corners
for x,y,k,r,f in ((-46,-30,.92,62,'#0d6a6b'),(-34,40,.86,40,'#0a4f58'),(40,-54,.8,74,'#0a4f58')): use('fr',x,y,k,r,f)
for x,y,k,r,f in ((1660,-34,.84,-66,'#0d6a6b'),(1652,36,.80,-44,'#0a4f58'),(1600,-70,.72,-82,'#0a4f58')): use('fr',x,y,k,r,f,flip=True)
s.save('/home/user/sky-book/art/'+KEY+'.svg')
