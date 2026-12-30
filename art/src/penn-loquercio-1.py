import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# We stand in the real forest and look through the open gate of a toy factory, which is the simulation. The drone bursts out toward us.
# Its one camera is the big round eye: it holds no colors of things, only distance, near = orange, far = purple.
s=Scene('penn-loquercio-1','candy',title='A drone leaves a toy world for the real forest',
 desc='Seen from a dark forest, the open gate of a pink toy factory glows. Inside, Chip stands on a ladder and draws three safe, green paths on a full map of the toy trees and blocks. A big white four-rotor drone flies out toward us. Its single round camera shows trees only as distances, near ones orange and far ones purple. Three dotted paths lie ahead of it, one of them runs into a real tree and the green one leads clear of it.')
c=s.c; INK=c.ink; sin,cos,rad=math.sin,math.cos,math.radians; R=random.Random(11)
WHITE,LIL,LIL2,DEEP='#ffffff','#d9cdf7','#a892e0','#1c0f45'
CY,CY2,CY3='#22c7d6','#1597ae','#8ff0f2'
YE,YE2='#ffd83a','#e89a1c'
SAFE,PB,PC='#5fe08a','#ffb52e','#ff86bd'                      # the AI's three paths in the forest: safest, middle, worst

# ================================================================== helpers
def fadeR(col,o0,mid=.5,m=.45):
    """radial glow that fades to nothing"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="{mid}" stop-color="{col}" stop-opacity="{o0*m:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def fadeL(col,o0,o1,x1=0,y1=0,x2=0,y2=1):
    i=s._id('s'); s.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></linearGradient>'); return f'url(#{i})'
def P(pts,close=True): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+('Z' if close else '')
def smooth(Q,closed=False,k=1/6):
    """a soft curve through the points"""
    n=len(Q); d=f'M{f1(Q[0][0])} {f1(Q[0][1])}'
    for i in range(n if closed else n-1):
        a=Q[(i-1)%n] if closed or i>0 else Q[0]; p=Q[i]; q=Q[(i+1)%n]; b=Q[(i+2)%n] if closed or i+2<n else Q[-1]
        d+=f'C{f1(p[0]+(q[0]-a[0])*k)} {f1(p[1]+(q[1]-a[1])*k)} {f1(q[0]-(b[0]-p[0])*k)} {f1(q[1]-(b[1]-p[1])*k)} {f1(q[0])} {f1(q[1])}'
    return d+('Z' if closed else '')
def dense(Q,n=24):
    """points on that curve"""
    L=[]; m=len(Q); g=lambda i:Q[max(0,min(m-1,i))]
    for i in range(m-1):
        a,b,e,h=g(i-1),g(i),g(i+1),g(i+2); p,q=(b[0]+(e[0]-a[0])/6,b[1]+(e[1]-a[1])/6),(e[0]-(h[0]-b[0])/6,e[1]-(h[1]-b[1])/6)
        for k in range(n): t=k/n; w=1-t; L.append(tuple(w**3*b[j]+3*w*w*t*p[j]+3*w*t*t*q[j]+t**3*e[j] for j in (0,1)))
    return L+[Q[-1]]
def clipped(d): s.raw(f'<g clip-path="{s.clip(d if d[0]=="<" else chr(60)+"path d="+chr(34)+d+chr(34)+"/>")}">')
def inside(d,*draw):
    """paint (path, color, opacity) clipped to a shape, so shading never leaves it"""
    clipped(d)
    for q,col,o in draw: s.path(q,col,opacity=o)
    s.raw('</g>')
def dots(Q,r0,r1,gap,col,edge=None):
    """a dotted flight path: dots grow from r0 to r1"""
    D=dense(Q); L=[0]
    for a,b in zip(D,D[1:]): L.append(L[-1]+math.dist(a,b))
    z=0; i=0; T=L[-1]; out=[]
    while z<=T:
        while i<len(D)-2 and L[i+1]<z: i+=1
        t=(z-L[i])/((L[i+1]-L[i]) or 1); r=r0+(r1-r0)*z/T; out.append((D[i][0]+(D[i+1][0]-D[i][0])*t,D[i][1]+(D[i+1][1]-D[i][1])*t,r)); z+=r*gap
    if edge: s.raw(f'<g fill="{edge}">'+''.join(f'<ellipse cx="{f1(x+r*.25)}" cy="{f1(y+r*.38)}" rx="{f1(r*1.08)}" ry="{f1(r*.92)}"/>' for x,y,r in out)+'</g>')
    s.raw(f'<g fill="{col}">'+''.join(f'<ellipse cx="{f1(x)}" cy="{f1(y)}" rx="{f1(r)}" ry="{f1(r*.86)}"/>' for x,y,r in out)+'</g>'); return out

# ================================================================== the real forest behind, on the right
s.rect(-2,-2,1604,1004,s.grad('#0e2f4f','#14505f','#2f8a80','#a6dc9a'))
s.circle(1420,470,330,fadeR('#d9ffbe',.62))
def trunk(x,w,y1,col,lean=0,br=()):
    """a plain trunk in the mist; br = branches (height, side, length)"""
    y0=-10; s.path(f'M{f1(x-w*.40+lean)} {y0}H{f1(x+w*.40+lean)}Q{f1(x+w*.42)} {f1(y1-w*2.6)} {f1(x+w*.55)} {f1(y1-w)}Q{f1(x+w*.72)} {f1(y1-w*.2)} {f1(x+w*1.3)} {y1+6}H{f1(x-w*1.3)}Q{f1(x-w*.72)} {f1(y1-w*.2)} {f1(x-w*.55)} {f1(y1-w)}Q{f1(x-w*.42)} {f1(y1-w*2.6)} {f1(x-w*.40+lean)} {y0}Z',col)
    for h,m,l in br: s.path(f'M{f1(x)} {h}Q{f1(x+m*l*.55)} {h-l*.10:.1f} {f1(x+m*l)} {h-l*.72:.1f}',stroke=col,sw=max(5,w*.34)); s.path(f'M{f1(x+m*l*.5)} {h-l*.16:.1f}L{f1(x+m*l*1.12)} {h-l*.18:.1f}',stroke=col,sw=max(4,w*.2))
for x,w,l,br in ((1286,13,3,[(330,1,40)]),(1328,11,-4,[(250,-1,34)]),(1364,14,5,[(410,1,44)]),(1412,12,-3,[(300,-1,40)]),(1452,15,2,[(360,-1,36)]),(1500,12,3,[])): trunk(x,w,740,'#4f9f92',l,br)
for x,w,l,br in ((1306,24,5,[(420,1,64),(250,-1,50)]),(1392,30,-8,[(350,-1,66),(470,1,60)]),(1466,26,4,[(290,-1,54)])): trunk(x,w,744,'#236a6e',l,br)
s.poly([(1610,-10),(1500,-10),(1250,760),(1420,760)],'#eaffd2',opacity=.15); s.poly([(1450,-10),(1410,-10),(1180,760),(1240,760)],'#eaffd2',opacity=.13)

# ================================================================== the factory front
GX0,GX1,GY0,GY1=72,1180,112,742                                # the gate opening
s.rect(-2,-2,1254,760,s.grad('#6a35ea','#4a20c0','#34139a',angle=70)); s.poly([(1252,-2),(1276,-2),(1276,752),(1252,758)],'#220a6c')
for x in range(-40,1240,150): s.rect(x,-2,6,120,'#3f1ab0')
s.rect(-2,96,1254,8,'#8c62ff')

# ------------------------------------------------------------------ inside: a box in one-point perspective
VX,VY=770,372; ZB=1.55
def q(z): return 1/(1+z)
def room(x,y,z): k=q(z); return (VX+(x-VX)*k,VY+(y-VY)*k)
OPEN=f'<rect x="{GX0}" y="{GY0}" width="{GX1-GX0}" height="{GY1-GY0}"/>'
clipped(OPEN)
B=[room(GX0,GY0,ZB),room(GX1,GY0,ZB),room(GX1,GY1,ZB),room(GX0,GY1,ZB)]; F=[(GX0,GY0),(GX1,GY0),(GX1,GY1),(GX0,GY1)]
s.poly([F[0],F[1],B[1],B[0]],s.grad('#c23390','#e8559f'))      # ceiling
s.poly([F[0],B[0],B[3],F[3]],s.grad('#ff5fa8','#ff8fc0',angle=0)); s.poly([F[1],B[1],B[2],F[2]],s.grad('#ff86ba','#d63c92',angle=0))
s.poly([F[3],B[3],B[2],F[2]],s.grad('#ffd980','#ffb05c','#ff8d5c'))
s.poly(B,s.grad('#ffa3cd','#ffd9a8'))
G='#ffffff'                                                    # the thin grid of a computer-made world
for i in range(1,16): x=GX0+(GX1-GX0)*i/16; a,b=room(x,GY1,0),room(x,GY1,ZB); s.line(*a,*b,G,3.2,opacity=.5)
for i in range(1,8):  x=GX0+(GX1-GX0)*i/8; a,b=room(x,GY0,0),room(x,GY0,ZB); s.line(*a,*b,G,3,opacity=.2)
z=.0
for k in range(11):
    z=k*.155
    if z>ZB: break
    a,b=room(GX0,GY1,z),room(GX1,GY1,z); s.line(*a,*b,G,3.2*q(z)+.8,opacity=.5); e,f=room(GX0,GY0,z),room(GX1,GY0,z); s.path(P([a,e,f,b],False),stroke=G,sw=2.6*q(z)+.6,opacity=.24)
for j in range(1,6): y=GY0+(GY1-GY0)*j/6; a,b,e,f=room(GX0,y,0),room(GX0,y,ZB),room(GX1,y,ZB),room(GX1,y,0); s.path(P([a,b,e,f],False),stroke=G,sw=2.6,opacity=.24)
s.circle(780,400,430,fadeR('#fff3b0',.95))

def toytree(x,y,h,col,key=1,kind='cone',shadow=True):
    """a wooden toy tree on a round foot, with a wind-up key. kind: cone | ball"""
    dk,lt=darken(col,.27),lighten(col,.45)
    with s.at(x,y,h/100):
        if shadow: s.ellipse(7,2,40,9,'#7a2a6a',opacity=.30)
        s.ellipse(0,0,24,7.2,'#b9662f'); s.ellipse(0,-4,24,7.2,'#ffc57d'); s.ellipse(0,-4.6,16,4.3,'#f2a95c')
        s.rect(-5,-30,10,26,'#c9763a'); s.rect(1.2,-30,3.8,26,'#96502c')
        if key:                                          # key = 1 on the right, -1 on the left
            u=key; s.path(f'M{4*u} -14H{19*u}',stroke='#8a92b8',sw=3.8)
            for m in (-1,1): s.ellipse(27*u,-14+m*7.6,8.2,7.4,'#dfe5f7' if m<0 else '#b7bfe0'); s.circle(27*u,-14+m*7.6,3.1,'#7a83b4')
            s.rect(18.5*u if u>0 else -23.5,-19,5,10,'#dfe5f7',r=2)
        if kind=='ball':
            s.circle(0,-66,33,col); inside('<circle cx="0" cy="-66" r="33"/>',('M8 -102C36 -84 30 -46 -14 -34H40V-102Z',dk,None),('M-36 -72Q0 -58 36 -74V-86Q0 -70 -36 -84Z',lt,.55)); s.path('M-24 -76A26 26 0 0 1 -8 -91',stroke='#ffffff',sw=4.4,opacity=.85)
        else:
            for w,a,b in ((30,-22,-62),(24.5,-43,-80),(18.5,-63,-100)):
                t=f'M{-w} {a}C{-w-2.4} {a+3.4} {-w*.6:.1f} {a+8} 0 {a+8}C{w*.6:.1f} {a+8} {w+2.4} {a+3.4} {w} {a}L{4.6} {b+3}Q0 {b-3.4} -4.6 {b+3}Z'
                s.path(t,col); inside(t,(f'M{-w-4} {a-4}Q0 {a+6} {w+4} {a-4}V{a+12}H{-w-4}Z',lt,.62),(f'M{w*.16:.1f} {b-6}Q{w*.36:.1f} {a-8} {w*.05:.1f} {a+12}H{w+9}V{b-6}Z',dk,.88))
                s.path(f'M{-w+6:.1f} {a-8}L{-5.4} {b+10}',stroke=lt,sw=2.8)
def cube(x,y,w,col,mark='star',turn=.34):
    """a toy block, x,y = lower front left corner"""
    dx,dy=w*turn,w*.24; dk,lt=darken(col,.30),lighten(col,.40)
    s.poly([(x-6,y+3),(x+w,y+4),(x+w+dx+w*.16,y-dy+6),(x+w+dx,y-dy-2)],'#7a2a6a',opacity=.30)
    s.poly([(x,y-w),(x+dx,y-w-dy),(x+w+dx,y-w-dy),(x+w,y-w)],lt,lt,5); s.poly([(x+w,y-w),(x+w+dx,y-w-dy),(x+w+dx,y-dy),(x+w,y)],dk,dk,5); s.rect(x-2.5,y-w-2.5,w+5,w+5,col,r=6)
    s.rect(x+w*.11,y-w*.89,w*.78,w*.78,lighten(col,.72),r=8); m=(x+w/2,y-w/2)
    if mark=='star': s.poly([(m[0]+w*(.32 if i%2==0 else .145)*sin(math.pi*i/5),m[1]+w*.02-w*(.32 if i%2==0 else .145)*cos(math.pi*i/5)) for i in range(10)],col)
    else: s.circle(*m,w*.26,col)
def cylinder(x,y,r,h,col,col2='#ffffff',n=4):
    s.ellipse(x+10,y+4,r*1.2,r*.34,'#7a2a6a',opacity=.30); b=f'M{f1(x-r)} {f1(y-h)}V{f1(y)}A{f1(r)} {f1(r*.27)} 0 0 0 {f1(x+r)} {f1(y)}V{f1(y-h)}Z'
    s.path(b,col); u=h/n; inside(b,*[(f'M{f1(x-r)} {f1(y-h+u*k)}A{f1(r)} {f1(r*.27)} 0 0 0 {f1(x+r)} {f1(y-h+u*k)}V{f1(y-h+u*(k+.5))}A{f1(r)} {f1(r*.27)} 0 0 1 {f1(x-r)} {f1(y-h+u*(k+.5))}Z',col2,None) for k in range(n+1)],(f'M{f1(x+r*.38)} {f1(y-h-9)}H{f1(x+r+4)}V{f1(y+r*.3)}H{f1(x+r*.38)}Z',darken(col,.45),.45))
    s.ellipse(x,y-h,r,r*.27,lighten(col,.45)); s.line(x-r*.72,y-h+r*.42,x-r*.72,y-r*.1,'#ffffff',max(4,r*.09),opacity=.6)

# back wall: a belt brings new toy trees
bx0,bx1=B[0][0],B[1][0]
s.rect(bx0,476,bx1-bx0,16,'#8a2f9a'); s.rect(bx0,476,bx1-bx0,5,'#c65fd0')
for i in range(12): s.circle(bx0+20+i*38,492,6,'#5a1a86')
for i,(col,kd) in enumerate((('#7a4ff0','cone'),('#22c7d6','ball'),('#35cf96','cone'),('#ff9a3c','ball'),('#7a4ff0','cone'),('#22c7d6','ball'))): toytree(bx0+34+i*80,474,66,col,0,kd)
s.poly([B[0],B[1],B[2],B[3]],'#ffd9c0',opacity=.35)

toytree(712,592,330,'#8a5cf5')
toytree(1100,694,440,'#9ddb45',0)
# the key to the drone's view hangs from the ceiling, next to the teacher's map
KX,KY,KW,KH=722,128,384,116
for x in (KX+54,KX+KW-54): s.rect(x-8,GY0-4,16,KY-GY0+8,'#4a22b8'); s.rect(x+1,GY0-4,7,KY-GY0+8,'#33108e')
s.rect(KX-12+9,KY-12+12,KW+24,KH+24,'#7a1f6a',r=20,opacity=.35); s.rect(KX-12,KY-12,KW+24,KH+24,DEEP,r=20); s.rect(KX-12,KY-12,KW+24,KH+18,'#4a2f9c',r=19); s.rect(KX,KY,KW,KH,'#5b2be0',r=10)
s.label(KX+KW/2,KY+30,'Drone sees distance',size=38,color='#ffffff')
s.rect(KX+16,KY+56,KW-32,48,s.grad('#ff9d33','#ff9d33','#ff6f7c','#d24bbd','#6a30dc','#4417b0','#4417b0',angle=0),r=24); s.rect(KX+16,KY+56,KW-32,48,'none',r=24,stroke='#ffffff',sw=5)
s.label(KX+76,KY+80,'Near',size=34,color=DEEP); s.label(KX+KW-68,KY+80,'Far',size=34,color='#ffffff')
cylinder(556,664,40,132,'#7a4ff0','#ffd6f0',4)
toytree(424,722,300,'#35cf96',-1)

# ------------------------------------------------------------------ Chip, the teacher, at the full map
MX,MY,MW,MH=306,124,344,268
def ladder(x,y0,y1,w0,w1):
    """stepladder: y0 = top, y1 = floor"""
    s.ellipse(x+10,y1+2,w1*.68,11,'#7a2a6a',opacity=.32)
    for m in (-1,1): s.line(x+m*w0*.30,y0+8,x+m*w1*.36+12,y1-14,'#a8561e',11)
    n=4
    for i in range(1,n+1):
        t=i/(n+.55); y=y0+(y1-y0)*t; w=w0+(w1-w0)*t; s.rect(x-w/2,y-7,w,17,'#ffb648',r=4); s.rect(x-w/2,y+5,w,6,'#c9721f',r=3)
    for m in (-1,1): s.line(x+m*w0*.5,y0+6,x+m*w1*.5,y1,'#ff9a2e' if m<0 else '#e07d1c',15)
    s.rect(x-w0*.5-14,y0-6,w0+28,19,'#ffc65c',r=6); s.rect(x-w0*.5-14,y0+6,w0+28,8,'#d98324',r=4)
CX,CY_,CS=186,318,186
for x0,x1 in ((MX+38,MX+14),(MX+MW-38,MX+MW-6)): s.line(x0,MY+MH-6,x1,712,'#a8561e',13); s.line(x0-3,MY+MH-6,x1-3,712,'#ffb648',6)
s.rect(MX-13+9,MY-13+12,MW+26,MH+26,'#7a1f6a',r=14,opacity=.35); s.rect(MX-13,MY-13,MW+26,MH+26,'#c9721f',r=14); s.rect(MX-13,MY-13,MW+20,MH+20,'#ffb648',r=13)
s.rect(MX,MY,MW,MH,'#fffbe9',r=4)
for k in range(1,12): s.line(MX+k*MW/12,MY+58,MX+k*MW/12,MY+MH-2,'#bfe6f0',2.6)
for k in range(1,8): s.line(MX+2,MY+58+k*30,MX+MW-2,MY+58+k*30,'#bfe6f0',2.6)
s.path(f'M{MX+4} {MY}H{MX+MW-4}Q{MX+MW} {MY} {MX+MW} {MY+4}V{MY+58}H{MX}V{MY+4}Q{MX} {MY} {MX+4} {MY}Z','#5b2be0'); s.label(MX+MW/2,MY+30,'Teacher sees all',size=38,color='#ffffff')
def mtree(x,y,r): s.circle(x+3,y+4,r,'#8fb9b4',opacity=.6); s.circle(x,y,r,'#8a5cf5'); s.circle(x,y,r*.62,'#c9b3ff'); s.circle(x,y,r*.24,'#8a5cf5')
def mbox(x,y,w,a,col):
    with s.at(x,y,1,a): s.rect(-w/2+3,-w/2+4,w,w,'#8fb9b4',r=4,opacity=.6); s.rect(-w/2,-w/2,w,w,col,r=4); s.rect(-w*.28,-w*.28,w*.56,w*.56,lighten(col,.55),r=3)
mp=lambda x,y:(MX+x,MY+y)
for x,y,r in ((97,106,18),(173,101,15),(233,152,20),(150,164,20),(208,222,18),(302,160,17),(92,216,16)): mtree(*mp(x,y),r)
for x,y,w,a,col in ((38,122,27,12,'#22c7d6'),(304,230,31,-12,'#22c7d6'),(233,97,21,18,'#ff9a3c')): mbox(*mp(x,y),w,a,col)
s.rect(MX-2,MY+232,12,35,'#ff5fa8'); [s.poly([(MX-2,MY+238+12*i),(MX+10,MY+232+12*i),(MX+10,MY+238+12*i),(MX-2,MY+244+12*i)],'#fff04d') for i in range(3)]
# three safe paths, from the drone to the gate; Chip is drawing the last one
ST=mp(306,87)
W1=[ST,mp(264,117),mp(207,126),mp(189,164),mp(174,198),mp(138,212),mp(112,240),mp(26,248)]; W2=[ST,mp(286,122),mp(267,152),mp(263,200),mp(242,242),mp(192,256),mp(120,259),mp(26,256)]; W3=[ST,mp(262,72),mp(216,70),mp(172,74),mp(142,88),mp(131,120),mp(110,140),mp(76,156)]
for w in (W2,W3,W1): s.path(smooth(w),stroke='#fffbe9',sw=12); s.path(smooth(w),stroke='#12a85e',sw=7)          # all three are safe, so all three are green; in the forest only the safest one is
with s.at(*ST,.5,-20):
    s.line(-26,-20,26,20,DEEP,9); s.line(-26,20,26,-20,DEEP,9)
    for a in (-1,1):
        for b in (-1,1): s.circle(a*26,b*20,15,'#ffffff',stroke=DEEP,sw=6)
    s.circle(0,0,14,CY,stroke=DEEP,sw=6)
ladder(CX+4,474,716,120,176)
s.chip(CX,CY_,CS,mood='happy',color='#ffd23f',shoes='#22c7d6',shadow=False,arms=False,look=(5,1),hat='grad')
K=CS/200; ARM='#ffd23f'
HX,HY=MX+29,MY+191                                             # the hand with the marker
s.arm(CX+96*K,CY_+18*K,CX+128*K,CY_+74*K,HX,HY,CS,ARM); s.arm(CX-96*K,CY_+18*K,CX-138*K,CY_+72*K,CX-88*K,474-8,CS,ARM); s.glove(CX-88*K,474-10,CS)
with s.at(HX,HY,1,-38): s.rect(-14,-9,58,18,'#1fbf6e',r=6); s.rect(-14,2,58,7,'#0f8a4c',r=3); s.poly([(44,-7),(58,-2),(58,3),(44,8)],DEEP); s.rect(-34,-9,22,18,'#0f8a4c',r=6)
s.glove(HX,HY,CS)
s.raw('</g>')

# ------------------------------------------------------------------ gate frame and the sign
def stripes(x,y,w,h,horiz):
    s.rect(x,y,w,h,'#fff04d'); cp=s.clip(f'<rect x="{x}" y="{y}" width="{w}" height="{h}"/>'); s.raw(f'<g clip-path="{cp}">')
    if horiz:
        for k in range(int(w//64)+3): xx=x-60+k*64; s.poly([(xx,y),(xx+32,y),(xx+32-h,y+h),(xx-h,y+h)],'#ff5fa8')
        s.rect(x,y+h*.72,w,h*.3,'#7a1f6a',opacity=.35); s.rect(x,y,w,5,'#ffffff',opacity=.8)
    else:
        for k in range(int(h//64)+3): yy=y-60+k*64; s.poly([(x,yy),(x+w,yy+w),(x+w,yy+w+32),(x,yy+32)],'#ff5fa8')
        s.rect(x+w*.68,y,w*.32,h,'#7a1f6a',opacity=.35); s.rect(x,y,5,h,'#ffffff',opacity=.8)
    s.raw('</g>')
stripes(GX1,GY0-34,40,664,False); stripes(GX0-40,GY0-34,40,664,False); stripes(GX0-40,GY0-36,GX1-GX0+80,36,True)

# sign on the roof edge
s.rect(410,17,444,84,NIGHT,r=16,opacity=.35)
for x in (456,796): s.rect(x-7,-4,14,30,'#8c62ff')
s.rect(404,8,444,84,'#fff04d',r=16); s.rect(412,16,428,68,'none',r=11,stroke='#ff5fa8',sw=5); s.label(626,51,'Practice world',size=54,color=INK,weight=800)

# ================================================================== the forest floor
s.path('M-4 742H1220V736H1604V1004H-4Z',s.grad('#2a8a62','#17655a','#0e4a4c'))
s.ellipse(620,744,740,150,fadeR('#ffe27a',.95,.45,.6))
s.poly([(72,742),(1180,742),(1290,1004),(-120,1004)],fadeL('#ffc37a',.42,0))
s.rect(GX0-40,734,GX1-GX0+80,17,'#8c62ff'); s.rect(GX0-40,734,GX1-GX0+80,5,'#c9b0ff'); s.rect(GX0-40,747,GX1-GX0+80,5,'#33139a')
s.path('M1180 742H1604V1004H1040Z',fadeL('#0b3b42',0,.85,0,0,.55,0))
def tuft(x,y,h,col,n=5,sp=.9):
    """a tuft of grass"""
    d=''
    for i in range(n):
        a=(i-(n-1)/2)/max(1,(n-1)/2)*sp*.55+R.uniform(-.08,.08); hh=h*R.uniform(.72,1.1); w=h*.10; tx,ty=x+hh*sin(a)*1.15,y-hh*cos(a); bx=x+(i-(n-1)/2)*w*.9
        d+=f'M{f1(bx-w*.6)} {f1(y+2)}Q{f1(bx-w*.5+hh*sin(a)*.35)} {f1(y-hh*.55)} {f1(tx)} {f1(ty)}Q{f1(bx+w*.7+hh*sin(a)*.35)} {f1(y-hh*.45)} {f1(bx+w*.6)} {f1(y+2)}Z'
    s.path(d,col)
for k in range(17): tuft(1250+k*16+R.uniform(-5,5),752+R.uniform(0,3),R.uniform(44,86),R.choice(['#1c5f62','#2a7f74','#17504f','#3f9a80']),6,1.2)
s.path('M1190 756Q1300 738 1380 746T1604 740V850H1150Z',fadeL('#14504f',1,0))
for k in range(46): x=20+k*28.5+R.uniform(-9,9); tuft(x,754+R.uniform(0,8),R.uniform(20,34),R.choice(['#3fa06a','#54b46c','#7cc66a','#2f8f63']),4)

# ================================================================== the drone, built in 3D: x right, y up, z toward us, nose pitched down
TH,DD=rad(27),1500
def p3(x,y,z):
    y1=y*cos(TH)-z*sin(TH); z1=y*sin(TH)+z*cos(TH); f=DD/(DD-z1); return (x*f,-y1*f)
def circ(cx,cy,cz,r,a0=0,a1=360,n=16): return [p3(cx+r*cos(rad(a0+(a1-a0)*i/n)),cy,cz+r*sin(rad(a0+(a1-a0)*i/n))) for i in range(n+(0 if a1-a0==360 else 1))]
def cyl(cx,cz,y0,y1,r,col,dk,top):
    """upright cylinder"""
    b,t=circ(cx,y0,cz,r,n=44),circ(cx,y1,cz,r,n=44); lb,rb=min(b),max(b); lt,rt=min(t),max(t)
    low=sorted([p for p in b if p[1]>=(lb[1]+rb[1])/2],key=lambda p:p[0]); s.path(P([lt]+low+[rt]),col)
    m=[p for p in low if p[0]>low[0][0]+(low[-1][0]-low[0][0])*.55]; s.path(P([(m[0][0],lt[1])]+m+[rt]),dk); s.path(smooth(t[::4],True),top)
def beam(a,b,w0,w1,th,top,side):
    """arm between two points (x,z) at height 0"""
    (x0,z0),(x1,z1)=a,b; L=math.hypot(x1-x0,z1-z0); nx,nz=-(z1-z0)/L,(x1-x0)/L
    T,B=[[p3(x0+nx*w0,y,z0+nz*w0),p3(x1+nx*w1,y,z1+nz*w1),p3(x1-nx*w1,y,z1-nz*w1),p3(x0-nx*w0,y,z0-nz*w0)] for y in (0,-th)]
    e=[B[0],B[1],T[1],T[0]] if (B[0][1]+B[1][1])>(B[2][1]+B[3][1]) else [B[3],B[2],T[2],T[3]]
    s.poly(e,side,side,5); s.poly(T,top,top,5)
    m=lambda u,v:(T[0][0]*(1-u)*(1-v)+T[1][0]*u*(1-v)+T[2][0]*u*v+T[3][0]*(1-u)*v,T[0][1]*(1-u)*(1-v)+T[1][1]*u*(1-v)+T[2][1]*u*v+T[3][1]*(1-u)*v)
    s.poly([m(.50,-.03),m(.64,-.03),m(.64,1.03),m(.50,1.03)],CY); s.poly([m(.67,-.03),m(.70,-.03),m(.70,1.03),m(.67,1.03)],CY)
W,L_,RR=306,204,138
def rotor(sx,sz,spin,a0):
    """spinning two-blade propeller with its blur"""
    cx,cz,H=sx*W,sz*L_,54; s.path(smooth(circ(cx,H,cz,RR),True),'#ffffff',opacity=.26)
    for b in (0,180):
        for w in (96,62,30): A=a0+b; B_=A-spin*w; s.path(P([p3(cx,H,cz)]+circ(cx,H,cz,RR*.985,min(A,B_),max(A,B_),16)),'#ffffff',opacity=.20)
    s.path(smooth(circ(cx,H,cz,RR),True),stroke='#ffffff',sw=5,opacity=.9)
    for q0,a1 in ((.80,20),(.62,205)): s.path(smooth(circ(cx,H,cz,RR*q0,a0+a1,a0+a1+56,6)),stroke='#ffffff',sw=4,opacity=.65)
    for b in (0,180):
        A=rad(a0+b); u=(cos(A),sin(A)); v=(-u[1]*spin,u[0]*spin); lead=[(.05,.030),(.20,.075),(.42,.10),(.70,.085),(.90,.055),(.985,.02)]; trail_=[(r,-w*.62) for r,w in lead][::-1]
        q_=lambda r,w:p3(cx+RR*(r*u[0]+w*v[0]),H,cz+RR*(r*u[1]+w*v[1]))
        s.path(smooth([q_(*t) for t in lead+trail_],True),'#4a22b8'); s.path(smooth([q_(r,w) for r,w in lead]+[q_(r,w*.15) for r,w in lead[::-1]],True),'#7d55ea'); s.path(smooth([q_(.86,.066),q_(.985,.02),q_(.985,-.012),q_(.86,-.043)],True),YE)
    cyl(cx,cz,H-6,H+10,17,YE,YE2,'#fff2a6')
def motor(sx,sz):
    cx,cz=sx*W,sz*L_
    s.path(P([p3(cx-7,-20,cz),p3(cx+7,-20,cz),p3(cx+5,-92,cz),p3(cx-5,-92,cz)]),DEEP,DEEP,6); x,y=p3(cx,-96,cz); s.ellipse(x,y,13,9,YE)
    cyl(cx,cz,-26,4,31,'#38207e',DEEP,'#5a3bb0'); cyl(cx,cz,4,44,28,YE,YE2,'#ffef9a')
LX,LY,LR=0,16,108
def eye():
    """what the one camera gives: only distance. Near is orange, far is purple"""
    s.circle(LX+5,LY+9,LR+34,DEEP,opacity=.35)
    s.circle(LX,LY,LR+31,DEEP); s.circle(LX,LY,LR+24,s.grad(CY3,CY,CY2,angle=60)); s.circle(LX,LY,LR+11,DEEP)
    for k in range(12): a=rad(15+30*k); s.circle(LX+(LR+17.5)*cos(a),LY+(LR+17.5)*sin(a),3.2,DEEP,opacity=.6)
    s.raw(f'<g clip-path="{s.clip(f'<circle cx="{LX}" cy="{LY}" r="{LR}"/>')}">')
    s.rect(LX-LR,LY-LR,2*LR,2*LR,'#4417b0'); s.ellipse(LX,LY-LR*.95,LR*1.1,LR*.55,'#33108e'); HZ=LY+8
    for dy,col in ((0,'#6a30dc'),(9,'#9a3fd8'),(21,'#d24bbd'),(36,'#ff5f9c'),(54,'#ff7f5e'),(74,'#ff9d33')): s.path(f'M{LX-LR-4} {f1(HZ+dy+10)}Q{LX} {f1(HZ+dy-9)} {LX+LR+4} {f1(HZ+dy+10)}V{LY+LR+6}H{LX-LR-4}Z',col)
    def tr(x,w,foot,col,lean=0,br=()):
        X=LX+x; F_=HZ+foot; T=LY-LR-8
        s.path(f'M{f1(X-w*1.35)} {f1(F_+w*.22)}Q{f1(X-w*.5)} {f1(F_-w*.2)} {f1(X-w*.5)} {f1(F_-w*1.2)}L{f1(X-w*.38+lean)} {T}H{f1(X+w*.38+lean)}L{f1(X+w*.5)} {f1(F_-w*1.2)}Q{f1(X+w*.5)} {f1(F_-w*.2)} {f1(X+w*1.35)} {f1(F_+w*.22)}Q{f1(X)} {f1(F_+w*.42)} {f1(X-w*1.35)} {f1(F_+w*.22)}Z',col)
        for bx,by,ln,bw in br: s.path(f'M{f1(X)} {f1(LY+by+12)}Q{f1(X+bx*.5)} {f1(LY+by+4)} {f1(X+bx)} {f1(LY+by-ln)}',stroke=col,sw=bw)
    tr(-90,9,8,'#6a30dc'); tr(-22,8,7,'#6a30dc',2); tr(26,9,8,'#6a30dc',-2); tr(6,6,3,'#5c25cc')
    tr(-46,14,20,'#b246cf',-4,[(-20,-40,20,6),(18,-58,16,5)]); tr(2,11,16,'#9a3fd8',3,[(16,-46,16,4)])
    tr(-80,27,48,'#ff6f7c',-6,[(34,-36,22,9)]); tr(62,46,80,'#ff9d33',6,[(-56,-34,26,13),(-34,2,14,8)])
    r=random.Random(3)
    for _ in range(26): a,b=r.uniform(-1,1)*LR*.9,r.uniform(-.9,.9)*LR; z=r.choice((5,6,7)); s.rect(LX+a,LY+b,z,z,r.choice(('#33108e','#33108e','#ffb95c','#d24bbd')),opacity=.75)
    s.raw('</g>')
    s.path(f'M{f1(LX-LR*.84)} {f1(LY-LR*.20)}A{f1(LR*.86)} {f1(LR*.86)} 0 0 1 {f1(LX-LR*.36)} {f1(LY-LR*.78)}',stroke='#ffffff',sw=11); s.circle(LX-LR*.14,LY-LR*.86,6,'#ffffff')
    s.path(f'M{f1(LX+LR*.42)} {f1(LY+LR*.76)}A{f1(LR*.87)} {f1(LR*.87)} 0 0 0 {f1(LX+LR*.76)} {f1(LY+LR*.42)}',stroke='#ffffff',sw=6,opacity=.7)
def drone(x,y,k,roll):
    with s.at(x,y,k,roll):
        for m in (-1,1): s.path(f'M{m*62} -128Q{m*78} -190 {m*108} -206',stroke=DEEP,sw=9); s.circle(m*110,-208,13,YE); s.circle(m*110-4,-212,4,'#fff6c0')
        for sx in (-1,1): beam((sx*60,-40),(sx*W,-L_),21,15,20,WHITE,LIL2)
        for sx in (-1,1): motor(sx,-1)
        rotor(-1,-1,1,18); rotor(1,-1,-1,-28)
        for sx in (-1,1): beam((sx*70,30),(sx*W,L_),25,17,24,WHITE,LIL2)
        for m in (-1,1): s.path(f'M{m*84} 118Q{m*92} 164 {m*124} 180',stroke=DEEP,sw=13); s.path(f'M{m*98} 184H{m*152}',stroke=YE,sw=15)
        s.rect(-74,128,148,42,DEEP,r=12); s.rect(-74,128,148,14,'#4a2f9c',r=7); s.rect(-52,128,22,42,YE); s.rect(30,128,22,42,YE)
        s.poly([(-86,-142),(86,-142),(70,-188),(-70,-188)],'#17907a','#17907a',6); s.poly([(-86,-142),(86,-142),(86,-132),(-86,-132)],'#0d5f5a','#0d5f5a',6)
        s.poly([(-40,-150),(40,-150),(34,-180),(-34,-180)],DEEP,DEEP,5); s.poly([(-24,-155),(24,-155),(21,-175),(-21,-175)],'#cfc2f7')
        for z in range(5): s.rect(-78+z*7,-150,4,8,YE); s.rect(46+z*7,-150,4,8,YE)
        shell='M-174 6C-176 -104 -106 -154 0 -154C106 -154 176 -104 174 6C172 104 108 152 0 152C-108 152 -172 104 -174 6Z'
        s.path(shell,WHITE)
        inside(shell,('M80 -160C150 -60 150 80 40 160H200V-160Z',LIL,None),('M-200 100C-90 152 90 152 200 88V172H-200Z',LIL,None),('M-200 126C-80 162 90 160 200 120V172H-200Z',LIL2,.8),('M-220 -4C-120 -66 -60 -90 0 -90C60 -90 120 -66 220 -4V-170H-220Z',CY,None),('M70 -170C130 -124 158 -80 164 -30L220 -4V-170Z',CY2,None),('M-15 -160H15V-60H-15Z',YE,None),('M5 -160H15V-60H5Z',YE2,None))
        s.path('M-153 -50C-146 -104 -100 -134 -46 -140',stroke=CY3,sw=10)
        for m in (-1,1): s.circle(m*160,44,15,DEEP); s.circle(m*160,44,10,'#ff5a7a' if m<0 else '#5fe08a'); s.circle(m*160-3,41,3.4,'#ffffff')
        eye()
        for sx in (-1,1): motor(sx,1)
        rotor(-1,1,-1,-12); rotor(1,1,1,30)

# three short paths ahead: the bright one is the least risky, the pink one runs into the trunk
s.ellipse(850,842,290,24,'#0a3338',opacity=.42)
dots([(918,748),(1000,806),(1120,840),(1240,846),(1338,836)],6,10,3.0,PC,'#0a3338')
dots([(888,752),(896,830),(890,900),(876,966)],6,11,3.0,PB,'#0a3338')
SP=[(856,752),(806,822),(734,882),(646,926),(578,948)]
s.path(smooth(SP),stroke=SAFE,sw=44,opacity=.20); dots(SP[:-1]+[(590,944)],8,16,2.7,SAFE,'#0a3338')
for dx,dy,col in ((5,8,'#0a3338'),(0,0,SAFE)):
    with s.at(556+dx,955+dy,1,163): s.poly([(66,0),(-2,-40),(-2,36)],col,col,8)
drone(884,546,.98,-13)

# ================================================================== in front: the near trunk, the owl, the forest sign, ferns and leaves
def leafdef(i,col,dk): s.defs.append(f'<g id="{i}"><path d="M0 0C-11 -8 -13 -26 0 -42C13 -26 11 -8 0 0Z" fill="{col}"/><path d="M0 0C11 -8 13 -26 0 -42C2 -28 2 -12 0 0Z" fill="{dk}"/></g>')
for i,(a,b) in enumerate((('#0f4f4f','#0b3c42'),('#1a7560','#125a52'),('#35a56f','#23805f'),('#7fcf6c','#4fa862'),('#ffc27a','#e8906a'))): leafdef(f'lq1f{i}',a,b)
def leaf(x,y,k,a,i): s.raw(f'<use href="#lq1f{i}" transform="translate({f1(x)} {f1(y)}) rotate({a:.0f}) scale({k:.2f})"/>')
def twig(Q,n,k,tones,sw=6,col='#3a2147',sp=52,seed=1):
    """a branch with leaves on both sides"""
    r=random.Random(seed); D=dense(Q,20); s.path(smooth(Q),stroke=col,sw=sw)
    for j in range(n):
        u=(j+.6)/n*(len(D)-2); i=int(u); (x0,y0),(x1,y1)=D[i],D[i+1]; a=math.degrees(math.atan2(y1-y0,x1-x0))+90; m=1 if j%2 else -1; leaf(x0,y0,k*r.uniform(.78,1.12)*(1-.25*j/n),a+m*(sp+r.uniform(-14,14)),r.choice(tones))
    x0,y0=D[-1]; a=math.degrees(math.atan2(D[-1][1]-D[-3][1],D[-1][0]-D[-3][0]))+90; leaf(x0,y0,k*.8,a,r.choice(tones))
# trunk
TR='M1486 -10C1470 90 1492 190 1484 300C1478 400 1484 480 1474 580C1466 670 1442 756 1392 820C1346 872 1292 892 1224 912C1290 924 1356 916 1412 896C1404 936 1382 976 1350 1004H1604V-10Z'
s.path(TR,s.grad('#7d4a66','#54305a','#34194a',angle=8))
clipped(TR)
for d,col in (('M1530 -10C1516 130 1540 260 1528 420C1520 560 1500 700 1452 800C1512 720 1552 560 1552 420C1556 260 1544 120 1552 -10Z','#8f5a70'),('M1572 -10C1562 180 1584 360 1570 540C1560 700 1520 840 1470 930C1550 860 1604 700 1604 540V-10Z','#3f2150'),('M1500 60C1492 160 1512 220 1506 320C1500 420 1504 480 1494 560C1516 480 1518 420 1522 320C1524 220 1508 150 1512 60Z','#4a2856'),('M1440 846C1400 880 1350 898 1290 908C1360 906 1420 890 1468 850Z','#4a2856'),('M1494 880C1480 930 1450 976 1420 1010H1470C1500 960 1516 920 1520 876Z','#3f2150')): s.path(d,col)
for x,y,a,b in ((1540,330,17,27),(1512,620,12,20)): s.ellipse(x,y,a,b,'#3a1d4a'); s.ellipse(x+1,y+2,a*.62,b*.66,'#1f0f38'); s.path(f'M{x-a} {y+b*.3:.1f}A{a} {b} 0 0 0 {x+a*.7:.1f} {y+b*.75:.1f}',stroke='#9a667a',sw=4)
s.path('M1486 -10C1470 90 1492 190 1484 300C1478 400 1484 480 1474 580C1466 670 1442 756 1392 820C1346 872 1292 892 1224 912',stroke='#ffb18a',sw=17); s.path('M1486 -10C1470 90 1492 190 1484 300C1478 400 1484 480 1474 580C1466 670 1442 756 1392 820',stroke='#ffe0a8',sw=6)
s.path('M1300 893C1340 880 1390 846 1420 796C1440 800 1470 820 1452 846C1430 872 1400 868 1380 884C1356 902 1322 900 1300 893Z','#3fa86a'); s.path('M1330 884C1366 868 1396 840 1418 806C1430 806 1440 816 1434 826C1408 838 1392 862 1366 872C1352 880 1340 886 1330 884Z','#8fd86e')
s.raw('</g>')
s.burst(1376,832,34,PC,n=9,inner=.55); s.burst(1376,832,17,'#ffffff',n=9,inner=.6)
# branch, sign on ropes, owl. The branch grows out of the trunk; both ropes are wound round it, clear of the trunk
BR='M1246 146L1252 136C1284 152 1312 150 1346 160C1392 174 1430 164 1458 153C1473 147 1482 134 1484 96L1522 150V264H1484C1486 226 1470 204 1446 198C1408 190 1384 192 1340 178C1306 166 1276 166 1246 146Z'
s.path(BR,s.grad('#5e3559','#5e3559','#5e3559','#5e3559','#5e3559','#5a3357','#4d2a55','#482854',angle=0)); inside(BR,('M1490 270C1490 230 1472 210 1446 203C1408 195 1384 198 1340 184C1306 172 1276 172 1246 152V270Z','#3f2150',.8)); s.path('M1482 94C1481 134 1473 148 1458 155C1430 167 1392 177 1346 163C1312 153 1284 155 1252 139',stroke='#ffb18a',sw=5)
s.path('M1316 160Q1300 138 1302 112',stroke='#5e3559',sw=9); s.path('M1300 116Q1296 126 1299 136',stroke='#ffb18a',sw=3.5)
with s.at(1398,292,1,-3):
    for x,y in ((-62,-116),(62,-92)): s.path(f'M{x} -28V{y}',stroke='#c98a4a',sw=8); s.path(f'M{x-2} -28V{y}',stroke='#ffe0a8',sw=4)
    s.rect(-140+6,-36+9,280,78,NIGHT,r=12,opacity=.35); s.rect(-140,-36,280,78,'#b9662f',r=12); s.rect(-140,-36,280,70,'#f7b469',r=12); s.path('M-126 -24H126M-126 22H126',stroke='#e39a4c',sw=4)
    for x in (-62,62): s.circle(x,-26,7,'#8a4a1f')
    s.label(0,2,'Real forest',size=48,color='#3a1430',weight=800)
for x,yt,yb in ((1330,155,176),(1455,153,202)):                                    # three turns of rope round the branch
    for col,w,o in (('#c98a4a',7.5,1.5),('#ffe0a8',5,0)): s.path(''.join(f'M{x-9+q*8+o} {yt-1}L{x-5+q*8+o} {yb+1}' for q in range(3)),stroke=col,sw=w)
def owl(x,y,k):
    """a real owl, very surprised; it looks down at the drone"""
    with s.at(x,y,k):
        bd='M-46 -62C-58 -20 -44 34 0 38C44 34 58 -20 46 -62C50 -84 46 -96 44 -108C30 -100 18 -98 0 -98C-18 -98 -30 -100 -44 -108C-46 -96 -50 -84 -46 -62Z'
        s.path(bd,'#a8683f'); inside(bd,('M12 -110C44 -60 40 10 -6 44H70V-110Z','#7d4a35',None),('M-30 -34C-34 10 -18 36 0 36C18 36 34 10 30 -34Z','#ffdfae',None),('M8 -34C16 0 12 26 0 36C18 36 34 10 30 -34Z','#f0bd86',None))
        s.path('M-16 -10l6 7l6 -7M4 -10l6 7l6 -7M-6 8l6 7l6 -7',stroke='#c98a52',sw=4.5)
        s.path('M-50 -40C-74 -30 -80 0 -66 24C-52 14 -44 -6 -44 -30Z','#8a5238'); s.path('M50 -40C72 -26 74 2 60 24C48 12 42 -8 44 -30Z','#5e3630')
        for m in (-1,1): s.circle(m*21,-66,25,'#ffdfae'); s.circle(m*21,-66,18.5,'#ffd23f'); s.circle(m*21-4,-61,10.5,NIGHT); s.circle(m*21-8,-65,3.6,'#ffffff')
        s.path('M-7 -56L0 -40L7 -56Q0 -61 -7 -56Z','#ff8a3c')
        for m in (-1,1): s.path(f'M{m*14-8} 36q-1 10 0 13M{m*14} 36v14M{m*14+8} 36q1 10 0 13',stroke='#ff8a3c',sw=5.5)
owl(1398,124,.92)
for Q,n,k,sd in (([(1604,40),(1566,72),(1520,78),(1488,108)],8,.92,2),([(1300,-6),(1330,26),(1322,64)],7,.8,3),([(1604,-4),(1560,14),(1510,8),(1478,30)],9,.95,4),([(1252,140),(1236,150),(1226,172)],5,.7,5),([(1302,112),(1290,92),(1268,84)],5,.7,6)): twig(Q,n,k,(1,1,2,2,3),6,seed=sd)
for Q,n,k,sd in (([(-6,20),(60,40),(120,34),(176,58)],13,.95,7),([(-6,70),(40,96),(58,136)],8,.9,8),([(90,-6),(140,14),(210,8)],9,.85,9)): twig(Q,n,k,(1,1,2,2,3),6,seed=sd)

# front hump of moss, ferns, mushrooms and a hedgehog
FR=smooth([(1130,1020),(1210,962),(1330,944),(1470,952),(1620,916)])+'V1010H1130Z'
s.path(FR,s.grad('#1f7a5e','#0f4a48','#0f4a48')); s.path(smooth([(1130,1020),(1210,962),(1330,944),(1470,952),(1620,916)]),stroke='#3fae72',sw=8)
FLP=[(-20,862),(70,850),(170,890),(280,938),(350,1020)]; FL=smooth(FLP)+'H-20Z'
s.path(FL,s.grad('#1f7a5e','#0f4a48','#0f4a48')); s.path(smooth(FLP),stroke='#3fae72',sw=8)
def frond(x,y,L,a,curl,cl,cd,n=13):
    """a fern leaf that bends; one light half and one dark half"""
    pts=[(x,y)]; ang=[a]; st=L/n
    for i in range(n): aa=rad(a+curl*(i+1)/n); pts.append((pts[-1][0]+st*sin(aa),pts[-1][1]-st*cos(aa))); ang.append(a+curl*(i+1)/n)
    d={-1:'',1:''}
    for i in range(1,n+1):
        u=i/n; l=L*.36*(1-u)**.75*min(1,.45+u*2.4)+L*.03; (px,py)=pts[i]
        for m in (-1,1):
            b=rad(ang[i]+m*(66-18*u)); tx,ty=px+l*sin(b),py-l*cos(b); w=st*.46; ux,uy=sin(rad(ang[i])),-cos(rad(ang[i]))
            d[m]+=f'M{f1(px-ux*w)} {f1(py-uy*w)}Q{f1(px+l*.55*sin(b)-ux*w*1.1)} {f1(py-l*.55*cos(b)-uy*w*1.1)} {f1(tx)} {f1(ty)}Q{f1(px+l*.5*sin(b)+ux*w*.7)} {f1(py-l*.5*cos(b)+uy*w*.7)} {f1(px+ux*w)} {f1(py+uy*w)}Z'
    s.path(d[-1],cl); s.path(d[1],cd); s.path(smooth(pts),stroke=cd,sw=max(3,L*.018))
def fern(x,y,L,specs):
    for a,cu,q,(cl,cd) in specs: frond(x,y,L*q,a,cu,cl,cd)
F1,F2,F3=('#2f9a6a','#1f7a5c'),('#5cc46c','#3a9c60'),('#1c7a62','#14605a')
fern(60,1010,250,((-52,-40,.8,F3),(48,42,.95,F3),(-20,-30,1.0,F1),(22,34,1.05,F1),(2,18,.86,F2)))
fern(1552,1010,240,((-50,-44,.95,F3),(-24,-30,1.05,F1),(16,30,.9,F1),(-4,-22,.86,F2)))
for x,y,k,a,i in ((352,842,.62,70,4),(300,800,.5,-30,4),(470,868,.5,150,3),(610,880,.55,40,4),(1010,900,.6,-60,4),(1080,950,.5,110,3),(980,968,.62,20,4),(740,966,.55,-110,4),(1428,640,.6,50,4),(1330,664,.52,-40,3),(1442,560,.5,120,4),(1150,914,.5,75,4),(330,880,.45,10,3),(700,820,.4,95,3),(1210,790,.5,-20,4),(1300,770,.42,65,3)): leaf(x,y,k*1.3,a,i)
def mush(x,y,h,col,tilt=0):
    dk=darken(col,.26)
    with s.at(x,y,h/100,tilt):
        s.path('M-13 0C-10 -20 -10 -40 -12 -54H12C10 -40 10 -20 15 0Z','#fff0d2'); s.path('M3 0C5 -20 5 -40 4 -54H12C10 -40 10 -20 15 0Z','#e3c79a')
        s.path('M-40 -50Q0 -38 40 -50Q0 -62 -40 -50Z','#e3c79a'); cap='M-44 -50C-44 -84 -22 -100 0 -100S44 -84 44 -50Q0 -64 -44 -50Z'; s.path(cap,col); inside(cap,('M14 -104C34 -88 34 -66 22 -48H50V-104Z',dk,None),*[(f'M{a-r} {b}a{r} {r*.8:.1f} 0 1 0 {2*r} 0a{r} {r*.8:.1f} 0 1 0 {-2*r} 0Z','#fff0d2',None) for a,b,r in ((-20,-76,9),(8,-86,7),(-2,-64,6),(28,-68,7),(-36,-58,5))])
mush(1254,984,92,'#ff4f6d',-6); mush(1322,974,60,'#ff4f6d',8); mush(1200,994,46,'#ff8a3c',-10)
def hedgehog(x,y,k):
    """looks up at the drone"""
    with s.at(x,y,k):
        s.ellipse(4,2,66,9,'#07292e',opacity=.45)
        sp=[(-20,-70)]
        for i in range(12): a=rad(-62-i*15.2); r0,r1=52,66; cx,cy=-8,-38; sp+=[(cx+r1*cos(a-.06),cy+r1*sin(a-.06)*.86),(cx+r0*cos(a-.13),cy+r0*sin(a-.13)*.86)]
        s.path(P([(26,-78)]+sp[1:]+[(-40,0),(20,0)]),'#5a3550'); sp2=[]
        for i in range(8): a=rad(-70-i*17); cx,cy=-4,-34; sp2+=[(cx+44*cos(a),cy+44*sin(a)*.86),(cx+33*cos(a-.15),cy+33*sin(a-.15)*.86)]
        s.path(P([(20,-62)]+sp2+[(-26,-4),(10,-8)]),'#80506a')
        s.path('M14 -72C34 -80 44 -74 54 -78C64 -84 72 -86 78 -84C80 -76 72 -66 62 -58C58 -34 48 -8 22 0H-22C-30 -14 -16 -34 -2 -40C-6 -54 2 -68 14 -72Z','#ffd7a6'); s.path('M62 -58C58 -34 48 -8 22 0H2C26 -10 42 -32 48 -54Z','#eab27c')
        s.circle(78,-85,7,NIGHT); s.circle(76,-87.5,2.2,'#ffffff'); s.circle(12,-68,10,'#eab27c'); s.circle(12,-68,5.5,'#c97f62')
        s.circle(38,-62,9.5,'#ffffff'); s.circle(41,-65,6,NIGHT); s.circle(43,-67.5,2,'#ffffff'); s.path('M52 -61C56 -63 61 -64 64 -62C64 -55 58 -50 53 -53C51 -55 51 -59 52 -61Z','#7a1f4a'); s.ellipse(27,-48,7,4.5,'#ff9fb8',opacity=.8)
        for a in (-16,18): s.ellipse(a,-1,12,6.5,'#c97f62')
        s.path('M22 -26Q36 -20 46 -31',stroke='#ffd7a6',sw=9.5); s.path('M22 -21.5Q36 -15.5 47 -27',stroke='#d99a68',sw=2.5)
hedgehog(214,966,1.15)
mush(118,962,66,'#ff4f6d',-8); mush(78,980,44,'#ff8a3c',8)
s.save('/home/user/sky-book/art/penn-loquercio-1.svg')
