import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# The map room. An X-ray is a map of the chest: the doctor points at the cloudy patch in a lung, but Chip only studies the metal tag in the corner.
# The same round tag hangs on the first hospital's bin, where one roll in three wears a red ribbon for pneumonia. That is the shortcut the paper found.
s=Scene('nyu-oermann-1','violet-gold',title='A chest X-ray as a map, and the tag that gives the hospital away',
 desc='In a grand map room a doctor points a long stick at a cloudy patch in the lungs of a huge glowing chest X-ray, while Chip, up on a ladder, studies only the small round metal tag in its corner. Below stand three hospital bins of rolled X-rays: one with many red ribbons and the same round tag, one with a single ribbon, and one still sealed.')
c=s.c; INK=c.ink; R=random.Random(7); cos,sin,rad=math.cos,math.sin,math.radians

def soft(col,o0,mid=.55):
    """radial glow that fades out"""
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o0*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'
def inside(shape,*draw):
    """draw paths (d, colour, opacity) clipped to a shape, so that shading never leaves it"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d,q,o in draw: s.path(d,q,opacity=o)
    s.raw('</g>')

def rim(shape,*strokes):
    """light along an edge: thick strokes (d, colour, width) that are cut off at the outline"""
    s.raw(f'<g clip-path="{s.clip(f"<path d=\'{shape}\'/>")}">')
    for d,q,w in strokes: s.path(d,stroke=q,sw=w)
    s.raw('</g>')

# ================================================================== the room: violet wall, brass rail, shelves full of rolled maps
s.rect(-2,-2,1604,1004,s.grad('#35106b','#5a219f','#7d38c8'))
s.ellipse(760,430,760,620,soft('#7fb4ff',.62))                                # the X-ray lights up the wall
i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="#ffd257" stop-opacity="1"/><stop offset=".22" stop-color="#ff9d3e" stop-opacity=".95"/><stop offset=".55" stop-color="#f0569a" stop-opacity=".55"/><stop offset="1" stop-color="#c040c8" stop-opacity="0"/></radialGradient>'); s.ellipse(42,92,430,400,f'url(#{i})')      # and so does the lamp
def rolls_end(i,cols):
    """one pigeonhole: the round ends of rolled maps"""
    g=''
    for (x,y,r),q in zip(((22,88,21),(64,90,19),(98,93,16),(42,53,20),(82,56,19),(60,22,15)),cols):
        g+=f'<circle cx="{x}" cy="{y}" r="{r}" fill="{q}"/><path d="M{x-r*.62:.1f} {y}a{r*.62:.1f} {r*.62:.1f} 0 1 1 {r*.62:.1f} {r*.62:.1f}a{r*.4:.1f} {r*.4:.1f} 0 1 1 {r*.36:.1f} {-r*.5:.1f}" fill="none" stroke="{darken(q,.34)}" stroke-width="3.4" stroke-linecap="round"/>'
    s.defs.append(f'<g id="nyuo1-r{i}">{g}</g>')
rolls_end(0,['#9a68c8','#c0588f','#7a4fbe','#b98ce0','#4f86c9','#8a56c4']); rolls_end(1,['#3f93b0','#8c5ac8','#b07ad8','#6470d0','#c4649a','#9a68c8']); rolls_end(2,['#8a5ccc','#b4588e','#a87ad6','#4a8fc0','#b98ce0','#6f66d0'])
def shelf(x0,x1,y0,ys,nx):
    w=(x1-x0)/nx; h=114
    s.rect(x0-14,y0-14,x1-x0+28,ys*h+40,'#1d0940',opacity=.35); s.rect(x0-12,y0-12,x1-x0+24,ys*h+22,'#6a32a8')
    for j in range(ys):
        for i in range(nx):
            X,Y=x0+i*w,y0+j*h; s.rect(X+5,Y+3,w-10,h-9,'#2b0f58'); s.rect(X+5,Y+3,w-10,12,'#1d0940')
            k=(i*2+j*3+(1 if x0>800 else 0))%4
            if k<3: s.raw(f'<use href="#nyuo1-r{k}" transform="translate({f1(X+w/2-58)} {f1(Y+h-119+3)}) scale(1 1)"/>')
            else:
                for q,(bx,bw,bh) in zip(('#ff6f9c','#8f6fe0','#2ad4c0','#d070e0'),((12,20,74),(34,17,62),(53,23,80),(78,18,68))): s.rect(X+bx,Y+h-6-bh,bw,bh,mix(q,'#3d1673',.5),r=2); s.rect(X+bx+3,Y+h-bh+4,bw-6,5,mix(q,'#5a2a96',.2))
        s.rect(x0-12,y0+j*h+h-8,x1-x0+24,10,'#8a4fce'); s.rect(x0-12,y0+j*h+h-8,x1-x0+24,4,'#a977e4')
    for i in range(nx+1): s.rect(x0+i*w-6,y0-8,12,ys*h+10,'#7a3fbc'); s.rect(x0+i*w-6,y0-8,4,ys*h+10,'#9a63d8')
shelf(-20,364,250,5,3); shelf(1136,1610,86,6,4)
# crown moulding and the brass rail for the ladder
s.rect(-2,-2,1604,22,'#ffb93a'); s.rect(-2,16,1604,7,'#c97a16'); s.rect(-2,-2,1604,5,'#ffe08a')
s.rect(1124,52,480,12,'#c97a16',r=6); s.rect(1124,50,480,8,'#ffd15c',r=4)
# the lamp and its light
s.poly([(0,104),(84,104),(404,600),(404,808),(-4,808),(-4,112)],'#ff9a3c',opacity=.13)
s.path('M42 22V52',stroke='#c97a16',sw=9); s.path('M-22 104C-20 64 10 48 42 48S104 64 106 104Z','#ff5f8f'); s.path('M56 49C86 54 104 74 106 104H72C78 82 72 62 56 49Z','#d43c76'); s.path('M-4 90C0 74 12 64 26 61',stroke='#ffc0d4',sw=7); s.rect(27,38,30,14,'#ffc23e',r=5); s.rect(-28,100,140,12,'#ffc23e',r=6); s.path('M15 112a27 21 0 0 0 54 0Z','#fff6cf')
# golden parquet
FL=806
s.rect(-2,FL,1604,200,s.grad('#e8962e','#ffbe55')); s.rect(-2,FL-8,1604,10,'#2a0f55')
for i in range(-14,15):
    a,b=800+i*92,800+i*92*1.62
    if i%2: s.poly([(a,FL),(a+92,FL),(b+92*1.62,1004),(b,1004)],'#f7a83e',opacity=.75)
for y in (838,884,944): s.line(-4,y,1604,y,'#c9741c',4,opacity=.45)

# ================================================================== the X-ray map
CX0,CY0,CW,CH=404,56,712,738             # paper
FX,FY,FW,FH=438,90,644,670               # film
def xray():
    X0=322
    def both(f): f(); s.raw(f'<g transform="translate({2*X0} 0) scale(-1 1)">'); f(); s.raw('</g>')
    s.rect(0,0,FW,FH,s.grad('#050a33','#0a1558','#0c1c6c'))
    body='M256 -10C256 46 244 74 194 92C132 114 66 112 28 152C-4 186 -12 260 -12 350V740H64C62 640 66 560 74 470C80 400 82 350 92 312C96 352 92 400 90 470V740H554V470C552 400 548 352 552 312C562 350 564 400 570 470C578 560 582 640 580 740H656V350C656 260 648 186 616 152C578 112 512 114 450 92C400 74 388 46 388 -10Z'
    s.path(body,s.grad('#1746b4','#2566d8','#3f8eee'))
    both(lambda: s.path('M256 -10C256 46 244 74 194 92C132 114 66 112 28 152C-4 186 -12 260 -12 350',stroke='#5aa4f7',sw=6,opacity=.7))
    def arm():
        s.path('M64 112C58 180 70 252 112 336C122 350 136 344 140 330C154 262 168 214 182 168C142 146 100 122 64 112Z','#4c93ec',opacity=.5)
        s.path('M30 150C14 240 2 330 -8 460',stroke='#a5d5ff',sw=42,opacity=.75); s.path('M24 196C12 270 2 350 -6 460',stroke='#2c6cd6',sw=13,opacity=.7)
        s.circle(40,144,35,'#b7e0ff',opacity=.9); s.path('M20 128a28 28 0 0 1 20 -14',stroke='#eaf7ff',sw=6)
    both(arm)
    s.path('M84 590C116 520 220 500 296 540H420C470 510 530 540 560 590C566 640 574 690 578 740H66C70 690 78 640 84 590Z',s.grad('#69b2f8','#3f86e6'))
    LR='M240 106C196 104 152 160 126 238C100 316 88 420 84 512C82 548 84 574 92 588C110 560 140 536 180 526C218 516 250 522 276 540C284 470 284 380 280 300C278 220 282 160 270 128C264 112 254 106 240 106Z'
    LL='M404 106C448 104 492 160 518 238C544 316 556 420 560 512C562 548 560 574 552 590C536 566 508 548 470 540C486 520 500 500 494 470C484 410 452 360 420 322C392 290 372 250 366 200C364 160 368 128 378 116C386 108 394 106 404 106Z'
    lung=s.grad('#081049','#0c1c6e','#12308f')
    for d in (LR,LL): s.path(d,lung)
    cp=s.clip(f'<path d="{LR}"/><path d="{LL}"/>'); s.raw(f'<g clip-path="{cp}">')
    def ves():                                                                  # airways and blood vessels
        for d,w in (('M280 300C250 292 214 262 186 204',9),('M280 312C230 318 176 316 120 292',9),('M280 326C230 350 170 380 104 398',10),('M282 340C240 392 190 450 130 496',10),('M284 350C262 410 236 470 214 530',9),('M232 326C206 318 188 290 172 262',5),('M196 372C176 410 146 430 108 446',5),('M214 420C196 450 186 480 176 516',5),('M206 236C196 206 200 170 220 140',5)): s.path(d,stroke='#2a5cc8',sw=w,opacity=.75)
    both(ves); s.raw('</g>')
    for k in range(17):                                                         # spine
        y=-8+k*44; w=54+min(18,k*1.6); s.rect(X0-w/2,y,w,37,'#8ec8fd',r=11,opacity=.8); s.rect(X0-w/2+7,y+6,w*.4,6,'#d8f0ff',r=3,opacity=.8)
        if k>2: s.rect(X0-w/2-15,y+9,14,14,'#6fb2f6',r=6,opacity=.7); s.rect(X0+w/2+1,y+9,14,14,'#6fb2f6',r=6,opacity=.7)
    s.path('M322 -10V196M322 196C310 226 292 244 262 256M322 196C334 224 354 240 388 250',stroke='#12309a',sw=20,opacity=.75)
    heart='M286 236C268 262 262 306 262 352C256 400 258 470 282 520C300 546 340 556 386 556C430 556 470 548 490 528C508 508 506 478 494 446C482 412 456 376 428 342C410 318 398 292 396 262C398 240 396 214 378 206C358 198 346 210 340 226C322 218 300 220 286 236Z'
    s.path(heart,s.grad('#a6dbff','#69b3fa',angle=65),opacity=.88)              # it leans to the patient's left, our right
    inside(heart,('M392 190C404 260 416 330 452 392C480 442 474 500 420 520C370 536 310 530 262 506V580H540V190Z','#4a94ee',.55),('M262 352C264 310 270 276 290 246L300 250C286 290 280 340 276 400C270 440 274 480 282 500L262 520Z','#e6f6ff',.75))
    wall=[(60,60),(106,96),(150,150),(200,190),(260,214),(330,232),(420,240),(600,240),(800,240)]
    lat=lambda y: next((a+(b-a)*(y-y0)/(y1-y0) for (y0,a),(y1,b) in zip(wall,wall[1:]) if y0<=y<=y1),236)
    def ribs():
        for i in range(8):
            y0=118+i*51; ye=y0+34+i*8; L=lat(ye); xe=X0-L; w=19-i*.35; ya=ye+64+i*7; La=lat(ye+40); xa=X0-La
            back=f'M{X0-34} {y0}C{X0-70} {f1(y0-30-i*1.5)} {f1(xe+L*.34)} {f1(y0-34-i*1.2)} {f1(xe)} {ye}'
            if i<7: s.path(f'M{f1(xe)} {ye}C{f1(xa-6)} {ye+34} {f1(xa+18)} {ya-6} {f1(xa+La*.52)} {ya+26}',stroke='#4f97ee',sw=f1(w*.86),opacity=.55)
            s.path(back,stroke='#7fc0fc',sw=f1(w),opacity=.8); s.path(back,stroke='#d2ecff',sw=4,opacity=.75)
    both(ribs)
    both(lambda:(s.path('M306 132C262 92 206 122 152 106C116 96 84 94 52 108',stroke='#a9d8ff',sw=25),s.path('M300 122C258 86 206 114 152 98C118 90 88 88 60 100',stroke='#eaf7ff',sw=7)))
    # the cloudy patch: what pneumonia can look like
    s.raw(f'<g clip-path="{cp}">'); s.ellipse(170,424,150,140,soft('#e4f6ff',.95)); s.raw('</g>')
    s.path('M98 456C80 436 88 404 112 398C108 366 138 344 166 354C182 330 222 334 232 362C262 364 276 396 260 420C274 446 254 474 226 472C212 500 170 502 154 480C130 492 102 482 98 456Z','#cdeaff',opacity=.72)
    s.path('M116 448C104 432 112 410 132 408C130 382 154 368 174 376C190 358 218 364 224 386C244 390 250 412 238 426C244 446 226 460 208 456C196 476 166 476 156 458C142 466 122 462 116 448Z','#f4fbff',opacity=.94)
# paper with a map border, hung from two cords
for x in (560,960): s.line(x,20,x,50,'#c97a16',7)
s.rect(CX0+12,CY0+18,CW,CH,NIGHT,opacity=.4)
s.rect(CX0,CY0,CW,CH,'#fff1cf'); s.rect(CX0+7,CY0+7,CW-14,CH-14,INK); s.rect(CX0+10,CY0+10,CW-20,CH-20,'#ffc83d')
d='';n=18
for k in range(n):
    if k%2==0:
        u=(CW-20)/n; d+=f'M{f1(CX0+10+k*u)} {CY0+10}h{f1(u)}v14h{f1(-u)}Z'
for k in range(20):
    if k%2:
        v=(CH-20)/20; d+=f'M{CX0+10} {f1(CY0+10+k*v)}h14v{f1(v)}h-14ZM{CX0+CW-24} {f1(CY0+10+k*v)}h14v{f1(v)}h-14Z'
s.path(d,'#5a219f'); s.rect(FX-6,FY-6,FW+12,FH+12,INK)
s.raw(f'<g clip-path="{s.clip(f"<rect x=\'{FX}\' y=\'{FY}\' width=\'{FW}\' height=\'{FH}\'/>")}">')
with s.at(FX,FY): xray()
s.raw('</g>')
# rods
def rod(y):
    s.rect(CX0-26,y+7,CW+52,20,NIGHT,r=10,opacity=.35); s.rect(CX0-22,y,CW+44,20,'#c97a16',r=8); s.rect(CX0-22,y,CW+44,12,'#ffc23e',r=6); s.rect(CX0-10,y+2,CW*.5,4,'#ffeaa6',r=2)
    for sx in (CX0-26,CX0+CW+26): s.circle(sx,y+10,17,'#c97a16'); s.circle(sx-2,y+8,14,'#ffc23e'); s.circle(sx-6,y+3,4.5,'#fff0b8')
rod(42); rod(CY0+CH-8)
for x in (110,250,394,534): s.path(f'M{FX+x} {FY}Q{f1(FX+322+(x-322)*1.12)} {FY+335} {FX+x} {FY+FH}',stroke='#8fd0ff',sw=3,opacity=.28)
for y in (152,300,448,596): s.path(f'M{FX} {FY+y}Q{FX+322} {FY+y-16} {FX+FW} {FY+y}',stroke='#8fd0ff',sw=3,opacity=.28)
# compass rose in the empty corner of the film
def rose(x,y,r):
    s.circle(x,y,r*.74,'none',stroke='#ffc83d',sw=4)
    for k in range(8):
        a=rad(k*45-90); q=r if k%2==0 else r*.62; b=.17 if k%2==0 else .15
        tip=(x+q*cos(a),y+q*sin(a)); l=(x+r*b*1.4*cos(a-.785),y+r*b*1.4*sin(a-.785)); e=(x+r*b*1.4*cos(a+.785),y+r*b*1.4*sin(a+.785))
        s.poly([(x,y),l,tip],'#fff1cf'); s.poly([(x,y),e,tip],'#ff8f2e')
rose(FX+62,FY+52,41)

# ================================================================== tags
def ell(x,y,k,col):
    """a bold letter L, drawn"""
    s.path(f'M{f1(x-15*k)} {f1(y-24*k)}h{f1(12*k)}v{f1(36*k)}h{f1(21*k)}v{f1(12*k)}h{f1(-33*k)}Z',col)
def tag_round(x,y,r):
    s.circle(x+r*.06,y+r*.1,r,NIGHT,opacity=.35); s.circle(x,y,r,'#b8730f'); s.circle(x,y,r*.95,s.grad('#ffe9a0','#ffc232','#e8951a',angle=55)); s.circle(x,y,r*.76,'none',stroke='#a8650c',sw=f1(r*.06)); ell(x+r*.02,y+r*.06,r/47,'#3a1040')
def tag_square(x,y,r):
    s.rect(x-r*.9+3,y-r*.9+5,r*1.8,r*1.8,NIGHT,r=r*.22,opacity=.35); s.rect(x-r*.92,y-r*.92,r*1.84,r*1.84,'#5f7fc0',r=r*.24); s.rect(x-r*.86,y-r*.86,r*1.72,r*1.72,s.grad('#f2f8ff','#c4d8f7','#93b2e6',angle=55),r=r*.2)
    s.path(f'M{f1(x-r*.42)} {f1(y-r*.48)}V{f1(y+r*.48)}H{f1(x+r*.44)}',stroke='#27386e',sw=f1(r*.17))
def tag_blank(x,y,r):
    pts=[(x+r*cos(rad(a)),y+r*sin(rad(a))) for a in range(30,390,60)]; s.poly([(a+3,b+5) for a,b in pts],NIGHT,opacity=.35); s.poly(pts,'#ffffff',stroke='#cbb8ee',sw=5); s.label(x,y+1,'?',size=r*1.35,color=INK,weight=900)

# ================================================================== the doctor
def doctor(x,y,k):
    SK,SD='#8d5a3b','#6d4030'; HR,HL='#2a1230','#5f3f86'; CO,CS,CD='#ffffff','#dccff6','#b7a3e4'; RIM='#8fe0ff'
    with s.at(x,y,k):
        # the waving arm, behind the coat
        s.path('M-84 74C-110 104 -126 124 -140 116C-152 106 -152 60 -152 22',stroke=CS,sw=50); s.path('M-90 66C-112 94 -126 108 -136 100C-144 90 -142 56 -142 22',stroke=CO,sw=22); s.rect(-180,2,56,22,CD,r=9)
        s.raw('<g transform="translate(-152 -20) rotate(-7)">')
        for x0,a,L in ((-15,-15,37),(-5,-5,44),(6,5,42),(16,15,33)): s.line(x0,-12,x0+sin(rad(a))*L,-12-cos(rad(a))*L,SK,10.5)
        s.path('M12 12C24 6 30 -4 35 -16',stroke=SK,sw=12.5); s.rect(-21,-22,43,48,SK,r=15)
        for x0 in (-10.5,.5,11): s.line(x0,-24,x0,-17,SD,2.6)
        s.path('M-12 2Q1 11 15 1',stroke=SD,sw=3.6); s.raw('</g>')
        # coat
        T='M-36 -8C-62 6 -98 12 -110 48C-124 98 -120 210 -128 380H118C116 220 118 110 104 50C96 16 62 6 36 -8Z'
        s.path(T,CO); inside(T,('M40 -20C74 60 70 220 60 390H140V-20Z',CS,None),('M84 40C100 120 100 260 96 390H140V20Z',CD,.7))
        s.path('M-30 -10L4 128L34 -10Z','#ff5f8f'); s.path('M8 112L34 -10H14Z','#d93f74')
        s.path('M-36 -10L-62 34L-40 50L-54 68L4 190V128Z',CO); s.path('M-36 -10L-62 34L-40 50L-54 68L4 190',stroke=CD,sw=5); s.path('M36 -10L60 34L40 50L54 68L4 190V128Z',CS); s.path('M36 -10L60 34L40 50L54 68L4 190V380',stroke=CD,sw=5)
        rim(T,('M36 -8C62 6 96 16 104 50C116 104 116 180 117 300',RIM,14),('M-36 -8C-62 6 -98 12 -110 48C-122 96 -119 150 -122 260',"#ffdf9a",13))
        s.rect(-96,132,52,58,CS,r=6); s.rect(-96,132,52,10,CD,r=4); s.rect(-86,112,9,36,'#2ad4c0',r=4); s.rect(-70,106,9,42,'#ffb000',r=4)
        # stethoscope
        s.path('M-40 2C-54 56 -42 96 -24 116M40 2C56 56 48 92 36 116',stroke='#1fa79a',sw=9); s.circle(35,126,15,'#dfe9ff'); s.circle(35,126,8,'#8aa2d8'); s.path('M-24 116C-34 124 -36 132 -36 142M-24 116C-14 122 -12 130 -12 140',stroke='#1fa79a',sw=7); s.circle(-36,144,6,'#14506b'); s.circle(-12,142,6,'#14506b')
        # neck and head, tipped up toward the ladder
        s.path('M-24 -34H26V-4Q2 22 -24 -4Z',SD)
        with s.at(4,-66,1,-9):
            s.circle(-30,-62,40,HR); s.path('M-58 -70a34 34 0 0 1 24 -24',stroke=HL,sw=8)
            s.path('M-60 6C-72 -62 -30 -78 6 -74C44 -70 62 -40 56 -2L44 20H-52Z',HR)
            F='M-42 -34C-20 -54 34 -52 46 -26C52 -10 52 10 48 26C42 52 20 62 2 60C-24 58 -44 38 -46 8Z'
            s.path(F,SK); inside(F,('M58 -40C60 14 34 44 -46 26C-50 60 -10 90 20 90H80V-40Z',SD,.5))
            rim(F,('M46 -26C52 -10 52 10 48 26C42 52 20 62 2 60',RIM,9))
            s.path('M-50 -12C-34 -30 -26 -44 -22 -56C6 -40 36 -36 52 -18C52 -44 34 -70 4 -72C-34 -74 -60 -44 -50 -12Z',HR); s.path('M-36 -46a50 50 0 0 1 34 -18',stroke=HL,sw=7)
            s.circle(-46,8,12,SK); s.path('M-50 8a6 6 0 0 1 8 -5',stroke=SD,sw=4)
            for ex in (0,36): s.circle(ex,-2,16.5,'#ffffff',opacity=.92); s.circle(ex+5,-6,7.2,NIGHT); s.circle(ex+3,-9,2.4,'#ffffff'); s.circle(ex,-2,16.5,'none',stroke='#ffb000',sw=4.5)
            s.path('M-17 -3L-42 2',stroke='#ffb000',sw=4.5); s.path('M-14 -28q12 -10 26 -5M26 -33q12 -4 20 4',stroke=HR,sw=6); s.path('M20 6q8 8 -2 12',stroke=SD,sw=4.5)
            s.path('M4 32C14 28 28 28 36 28C36 46 26 52 18 51C9 50 4 42 4 32Z','#5a1230'); s.path('M11 45q8 -7 17 0q-4 6 -9 6t-8 -6Z','#ff8fa8'); s.path('M7 32q14 -4 27 -3l-1 6q-13 -1 -25 3Z','#ffffff')
            s.ellipse(-14,24,9,6,'#e0705a',opacity=.6)
def pointing_arm(x,y,k,tip):
    SK,SD='#8d5a3b','#6d4030'; CO,CS,CD='#ffffff','#dccff6','#b7a3e4'
    hx,hy=x+k*200,y+k*116; L=math.hypot(tip[0]-hx,tip[1]-hy); ux,uy=(tip[0]-hx)/L,(tip[1]-hy)/L
    with s.at(x,y,k):
        s.path('M82 62C98 118 122 158 146 160C160 160 170 148 180 136',stroke=CD,sw=56); s.path('M80 58C96 112 122 151 146 153C158 153 168 142 176 132',stroke=CO,sw=46); s.path('M96 100C108 130 124 150 142 152',stroke=CS,sw=9)
        s.raw('<g transform="translate(176 133) rotate(-38)">'); s.rect(-9,-31,21,62,CD,r=8); s.rect(-9,-31,21,44,CS,r=8); s.raw('</g>')
        s.circle(196,120,20,SK)
    s.line(hx-74*ux,hy-74*uy+4,tip[0],tip[1]+4,'#7a3a10',13); s.line(hx-74*ux,hy-74*uy,tip[0],tip[1],'#ffc23e',10); s.line(hx-74*ux,hy-74*uy-3,tip[0]-20*ux,tip[1]-20*uy-3,'#fff0b8',3)
    s.circle(tip[0]+2,tip[1]+3,15,'#a8123c'); s.circle(*tip,14,'#ff2f5c'); s.circle(tip[0]-5,tip[1]-5,4.5,'#ffd0d8')
    a=math.degrees(math.atan2(uy,ux))
    with s.at(hx,hy,k,a):                               # fingers close round the stick
        for j,(dx,l) in enumerate(((-21,15),(-8,17),(5,17),(18,14))): s.line(dx,-l+3,dx+1,l-2,SD if j%2 else SD,15); s.line(dx-1,-l+2,dx,l-4,SK,12)
        s.line(-20,-15,8,-20,SK,13)
doctor(200,440,1.0)

# ================================================================== the three hospital bins
def roll(x,y,w,L,ang,rib=False):
    """a rolled X-ray standing in a bin; x,y = its foot"""
    with s.at(x,y,1,ang):
        h=w/2; e=h*.42
        s.path(f'M{-h} 0V{-L}H{h}V0Z','#fff0cc'); s.path(f'M{h*.25} 0V{-L}H{h}V0Z','#eac27e'); s.path(f'M{-h+5} 0V{-L+8}',stroke='#fffbee',sw=5); s.path(f'M{h-1} 0V{-L}',stroke='#b98040',sw=2.5)
        s.ellipse(0,-L,h,e,'#ffe2a4'); s.ellipse(0,-L,h*.78,e*.76,'#2f62cf'); s.path(f'M{-h*.42} {-L}a{f1(h*.42)} {f1(e*.42)} 0 1 1 {f1(h*.42)} {f1(e*.42)}',stroke='#a9d6ff',sw=4)
        if rib:
            yb=-L+24; s.path(f'M{-h-2} {yb}Q0 {yb+h*.5} {h+2} {yb}V{yb+17}Q0 {yb+17+h*.5} {-h-2} {yb+17}Z','#ff2f5c'); s.path(f'M{h*.3} {yb+h*.2}Q{h*.8} {yb+h*.14} {h+2} {yb}V{yb+17}Q{h*.8} {yb+17+h*.14} {h*.3} {yb+17+h*.2}Z','#c3123f')
            bow(0,yb+16,.6)
def bow(x,y,k,rot=0):
    with s.at(x,y,k,rot):
        s.path('M-6 4L-26 46L-12 42L-4 52L4 8ZM6 4L28 42L14 42L8 54L-2 8Z','#d9153f')
        for m in (-1,1): s.path(f'M0 0C{m*14} -26 {m*46} -34 {m*50} -12C{m*54} 14 {m*40} 26 0 4Z','#ff2f5c'); s.path(f'M{m*10} -2C{m*22} -12 {m*36} -16 {m*40} -8C{m*42} 4 {m*28} 8 {m*10} 4Z','#b30f38')
        s.rect(-10,-10,20,22,'#ff6a88',r=7); s.path('M-5 -5h8',stroke='#ffc0cc',sw=4)
def hospital(cx,col,tagf,text,ribs=(),closed=False,w=300,top=742,base=956):
    x0=cx-w/2; dk,lt=darken(col,.28),lighten(col,.35); dx,dy=30,-20; h=base-top
    s.poly([(x0+6,base),(x0+30,base+20),(x0+w+70,base+20),(x0+w+dx+30,base+dy+6),(x0+w,base)],NIGHT,opacity=.3)
    if not closed:
        s.poly([(x0,top),(x0+dx,top+dy),(x0+w+dx,top+dy),(x0+w,top)],darken(col,.72))
        R2=random.Random(cx)
        for row in (0,1):
            L_=[]
            for j in range(6):
                k=row*6+j; r_=k in ribs; x=x0+(44 if row==0 else 26)+j*(w-52)/5.6+(6 if row==0 else 0); L=(158 if row==0 else 118)+(R2.uniform(-10,8) if not r_ else (6 if row==0 else 12)); L_.append((r_,x,L,R2.uniform(-5,5)+(j-2.5)*2))
            for r_,x,L,a in sorted(L_,key=lambda q:q[0]): roll(x,top+(6 if row==0 else 30),43,L,a,r_)
    s.poly([(x0+w,top),(x0+w+dx,top+dy),(x0+w+dx,base+dy),(x0+w,base)],dk); s.rect(x0,top,w,h,col); s.rect(x0,top,w,18,lt); s.poly([(x0+w,top),(x0+w+dx,top+dy),(x0+w+dx,top+dy+18),(x0+w,top+18)],lighten(dk,.12)); s.rect(x0,top+18,w,7,dk)
    for sx in (-1,1):
        for i in (0,1):
            for j in (0,1):
                wx,wy=cx+sx*(82+i*42)-15,top+38+j*52; s.rect(wx-3,wy-3,36,44,dk,r=5); s.rect(wx,wy,30,38,'#ffe69a' if not closed else darken(col,.5),r=3); s.rect(wx+13,wy,4,38,dk); s.rect(wx,wy+16,30,4,dk)
    if closed:
        s.poly([(x0-16,top+2),(x0+46,top-74),(x0+w-20,top-74),(x0+w+18,top+2)],lighten(col,.12)); s.poly([(x0+w+18,top+2),(x0+w-20,top-74),(x0+w+8,top-92),(x0+w+50,top-20)],dk); s.poly([(x0+46,top-74),(x0+74,top-92),(x0+w+8,top-92),(x0+w-20,top-74)],lighten(col,.45)); s.rect(x0-16,top-4,w+34,16,lt,r=4)
        for f,sh in ((.26,12),(.74,-14)):
            X=x0+w*f; A=[(X-8,base),(X-8,top+12),(X-8,top+2),(X+sh-7,top-74),(X+sh+21,top-92),(X+sh+34,top-92),(X+sh+7,top-74),(X+8,top+2),(X+8,base)]
            s.poly(A,'#ffc766'); s.poly([(X+2,base),(X+2,top+2),(X+sh+2,top-74),(X+sh+29,top-92),(X+sh+34,top-92),(X+sh+7,top-74),(X+8,top+2),(X+8,base)],'#b8690f')
    tagf(cx,top+72,50)
    y=base-80; s.rect(cx-w/2-13+6,y+8,w+26,62,NIGHT,r=12,opacity=.28); s.rect(cx-w/2-13,y,w+26,62,'#fff6dc',r=12); s.rect(cx-w/2-7,y+6,w+14,50,'none',r=8,stroke='#ffc23e',sw=4); s.label(cx,y+31,text,size=35,color=INK)
hospital(206,'#17b3a6',tag_round,'lots of pneumonia',ribs=(1,4,6,9))
hospital(592,'#ff6f9c',tag_square,'very little',ribs=(8,))
hospital(976,'#8f63f0',tag_blank,'new hospital',closed=True)
pointing_arm(200,440,1.0,(FX+134,FY+430))
def cat(x,y,k):
    D,DD,RI,E='#2c1160','#1c0944','#8fe0ff','#ffd23f'
    with s.at(x,y,k):
        s.path('M34 -10C66 -8 82 8 78 34C74 60 56 70 60 92C62 104 74 108 84 102',stroke=DD,sw=17); s.path('M36 -13C68 -12 84 6 80 32',stroke=RI,sw=3.5)
        B='M-50 2C-60 -34 -46 -78 -28 -104H22C44 -80 64 -42 54 2Z'; s.path(B,D); rim(B,('M-50 2C-60 -34 -46 -78 -28 -104',RI,8),('M22 -104C44 -80 64 -42 54 2',RI,6)); s.path('M20 2C20 -20 34 -34 50 -34',stroke=DD,sw=7)
        H='M-46 -186L-17 -163Q-3 -168 11 -163L35 -186L33 -148C41 -128 36 -108 19 -97C2 -87 -24 -87 -39 -93C-52 -92 -63 -98 -64 -107C-69 -111 -68 -121 -60 -123C-56 -133 -53 -143 -48 -151Z'
        for a,b in (((-54,-111),(-96,-121)),((-54,-107),(-98,-107)),((-53,-103),(-93,-93))): s.line(*a,*b,D,3.4)
        s.path(H,D); rim(H,('M-39 -93C-52 -92 -63 -98 -64 -107C-69 -111 -68 -121 -60 -123C-56 -133 -53 -143 -48 -151L-46 -186',RI,8)); s.poly([(-41,-153),(-42,-174),(-25,-160)],'#c0588f')
        s.path('M-50 -131C-44 -143 -30 -144 -22 -134C-30 -125 -44 -124 -50 -131Z',E); s.ellipse(-41,-134,4,6.4,NIGHT); s.circle(-42.5,-137,1.6,'#ffffff'); s.path('M-68 -121q8 -4 11 1q-3 6 -8 5q-4 -2 -3 -6Z','#ff8fb4'); s.path('M-58 -105Q-51 -99 -43 -103',stroke='#8a63d8',sw=3)
cat(972,664,1.0)

# ================================================================== the ladder, Chip and the lens
LX,CH_=1338,264; CY=338
def ladder():
    for (xa,xb) in ((1262,1238),(1414,1440)):
        s.line(xa+8,46,xb+8,934,NIGHT,22,opacity=.3); s.line(xa,42,xb,930,'#a85a14',24); s.line(xa-3,42,xb-3,930,'#f0a63c',15); s.line(xa-7,60,xb-7,900,'#ffd68a',4)
    for j in range(7):
        y=560+(j-4)*122
        if y<70: continue
        a=1262-(y-42)*24/888; b=1414+(y-42)*26/888; s.rect(a-6,y+7,b-a+12,16,'#8a430c',r=4); s.rect(a-10,y,b-a+20,13,'#ffc766',r=4)
    for x in (1262,1414): s.path(f'M{x} 74V46a13 13 0 0 1 26 0',stroke='#ffe08a',sw=9)
    for x in (1238,1440): s.circle(x,938,17,'#3a1040'); s.circle(x,938,7,'#ffc23e')
ladder()
TEAL='#2ad4c0'; LEAN=-7; K=CH_/200; to=lambda u,v:(LX+K*(u*cos(rad(LEAN))-v*sin(rad(LEAN))),CY+K*(u*sin(rad(LEAN))+v*cos(rad(LEAN))))
for m in (-1,1):                                         # legs stand straight although the body leans
    (ax,ay),(bx,by)=to(38*m,92),(LX+46*m,560); s.path(f'M{f1(ax)} {f1(ay)}Q{f1(bx+6*m)} {f1((ay+by)/2)} {f1(bx)} {f1(by-22)}',stroke=darken(TEAL,.12),sw=f1(17*K))
    with s.at(bx,by-22,K): s.path(f'M{-20*m} 12a24 22 0 0 {1 if m>0 else 0} {48*m} 0Z','#ff5f8f'); s.rect(min(-22*m,30*m),9,52,8,darken('#ff5f8f',.3),r=4)
n0=len(s.out); s.chip(LX,CY,CH_,pose='stand',mood='joy',color=TEAL,shoes='#ff5f8f',hat='detective',arms=False,shadow=False,rotate=LEAN,look=(-13,-8)); del s.out[n0+1:n0+7]      # keep the kit's body, drop its legs
LNX,LNY,LR_=1012,166,112
# lens: only the tag, enlarged
s.circle(LNX+10,LNY+16,LR_+16,NIGHT,opacity=.35)
ha=rad(33); gx,gy=LNX+cos(ha)*(LR_+76),LNY+sin(ha)*(LR_+76)
s.line(LNX+cos(ha)*(LR_+6),LNY+sin(ha)*(LR_+6),gx+cos(ha)*46,gy+sin(ha)*46,'#7a3a10',34); s.line(LNX+cos(ha)*(LR_+6),LNY+sin(ha)*(LR_+6)-2,gx+cos(ha)*46,gy+sin(ha)*46-2,'#ff5f8f',24)
s.circle(LNX,LNY,LR_,s.rgrad('#3f8bf0','#1746b4','#0a1a5e',cx=.4,cy=.35,r=.75)); tag_round(LNX,LNY,72)
s.path(f'M{LNX-84} {LNY-26}A88 88 0 0 1 {LNX-20} {LNY-86}',stroke='#ffffff',sw=13,opacity=.85); s.circle(LNX,LNY,LR_+4,'none',stroke='#b8690f',sw=24); s.circle(LNX,LNY,LR_+3,'none',stroke='#ffc63e',sw=15); s.path(f'M{LNX-LR_*.86} {LNY-LR_*.62}A{LR_+6} {LR_+6} 0 0 1 {LNX-LR_*.1} {LNY-LR_*1.04}',stroke='#fff0b8',sw=6)
s.arm(*to(-94,24),LX-.92*CH_,CY+44,gx+8,gy+4,CH_,color=TEAL); s.glove(gx+8,gy+4,CH_)
rx,ry=1518,330
s.arm(*to(94,24),LX+.72*CH_,CY+46,rx,ry+6,CH_,color=TEAL); bow(rx,ry-4,1.3,9); s.glove(rx,ry,CH_*.92)

# ================================================================== globe in the corner
gx_,gy_,gr=1532,806,104
s.ellipse(gx_+14,976,96,16,NIGHT,opacity=.3); s.path(f'M{gx_} {gy_+gr}V952',stroke='#8a430c',sw=24); s.path(f'M{gx_-3} {gy_+gr}V952',stroke='#d98a2c',sw=14); s.circle(gx_,936,14,'#b8690f'); s.circle(gx_-2,934,11,'#ffc766'); s.path(f'M{gx_-72} 976C{gx_-66} 948 {gx_-30} 942 {gx_} 942S{gx_+66} 948 {gx_+72} 976Z','#b8690f'); s.path(f'M{gx_-72} 976C{gx_-66} 948 {gx_-30} 942 {gx_} 942C{gx_+10} 942 {gx_+20} 943 {gx_+28} 945C{gx_+14} 952 {gx_+6} 962 {gx_+6} 976Z','#f0a63c')
s.circle(gx_,gy_,gr,'#2f8fe8'); G=f'<circle cx="{gx_}" cy="{gy_}" r="{gr}"/>'
with s.at(gx_,gy_,gr/112): inside('<circle cx="0" cy="0" r="112"/>',('M-104 -40C-90 -84 -44 -106 -20 -92C4 -80 -8 -56 -30 -46C-22 -26 -44 -6 -58 8C-72 0 -92 -10 -104 -40Z','#ffc83d',None),('M-6 6C16 -10 52 -4 60 18C70 40 46 62 34 88C16 80 14 60 0 44C-10 32 -18 18 -6 6Z','#ffc83d',None),('M42 -96C72 -84 104 -50 110 -20C86 -22 74 -40 56 -48C40 -56 30 -80 42 -96Z','#ff8fb4',None),('M-84 58C-60 50 -40 66 -30 84L-60 104Z','#ff8fb4',None),('M60 -100C96 -20 70 70 -10 116H130V-100Z','#1b2f8a',.42))
s.path(f'M{gx_-70} {gy_-58}a92 92 0 0 1 40 -34',stroke='#d6f0ff',sw=9)
ring=f'M{f1(gx_-gr*1.17*cos(rad(68)))} {f1(gy_-gr*1.17*sin(rad(68)))}A{f1(gr*1.17)} {f1(gr*1.17)} 0 0 0 {f1(gx_+gr*1.17*cos(rad(72)))} {f1(gy_+gr*1.17*sin(rad(72)))}'
s.path(ring,stroke='#b8690f',sw=17); s.path(ring,stroke='#ffd15c',sw=9)
for a in (248,72): s.circle(gx_+gr*1.1*cos(rad(a)),gy_+gr*1.1*sin(rad(a)),9,'#ffc23e')

# ================================================================== words
s.speech(246,166,'Look here!',tail=(32,196),size=46,color=INK)
s.speech(1508,130,'Easy\nclue!',tail=(-78,96),size=46,color=INK,pad=26)
s.save('/home/user/sky-book/art/nyu-oermann-1.svg')
