import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
s=Scene('virginia-hartvigsen-1','aurora',title='Thirteen homes, one robot writer and a filter that must read every letter',
  desc='A tall house is cut open like a dollhouse. In the attic a robot with a head like a speech bubble writes two letters at once, one with a heart and one with a thundercloud. Thirteen colorful homes fill the wings. In the mailroom Chip pulls one letter of each kind out of two matching yellow envelopes, on top of two equal towers of envelopes in the same colors.')
c=s.c; cos,sin,rad=math.cos,math.sin,math.radians
INK='#081a44'; CREAM='#fff3da'; CREAMD='#e3c795'; PINK,PINKD='#ff6ec7','#d23f9b'; VIO,VIOD='#8a6bff','#6246cf'
R=random.Random(7)

# ================================================================== small helpers
def inside(shape,*draw):
    """draw paths (d, colour, opacity) clipped to a shape"""
    cp=s.clip(shape if shape[0]=='<' else f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    for d,q,o in draw: s.path(d,q,opacity=o)
    s.raw('</g>')
def soft(col,o0,o1=0):
    i=s._id('s'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o0}"/><stop offset=".55" stop-color="{col}" stop-opacity="{o0*.5:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="{o1}"/></radialGradient>'); return f'url(#{i})'
def heart(x,y,k,col='#ff3f6e',rot=0,hl=True):
    with s.at(x,y,k,rot):
        s.path('M0 40C-24 22 -46 6 -46 -16C-46 -34 -32 -42 -20 -42C-10 -42 -3 -36 0 -28C3 -36 10 -42 20 -42C32 -42 46 -34 46 -16C46 6 24 22 0 40Z',col)
        s.path('M0 40C24 22 46 6 46 -16C46 -30 38 -39 28 -41C36 -14 18 16 -8 34Z',darken(col,.2))
        if hl: s.path('M-33 -14a14 14 0 0 1 11 -15',stroke='#ffffff',sw=7)
def storm(x,y,k,col='#4b3f8f',rot=0,bolt='#ffd21f'):
    with s.at(x,y,k,rot):
        s.poly([(-2,6),(20,6),(8,24),(22,24),(-12,56),(-4,32),(-18,32)],darken(bolt,.12)); s.poly([(-4,4),(18,4),(6,22),(18,22),(-13,54),(-6,31),(-20,31)],bolt)
        s.path('M-40 14C-56 14 -60 -8 -44 -14C-46 -34 -18 -42 -10 -28C0 -46 32 -40 32 -18C52 -20 58 12 38 14Z',col); s.path('M-40 14C-52 14 -57 4 -53 -6C-30 4 10 6 53 -4C54 6 48 14 38 14Z',darken(col,.28)); s.path('M-38 -12a14 14 0 0 1 14 -14',stroke=lighten(col,.35),sw=6)
def house_glyph(x,y,k,col):
    with s.at(x,y,k): s.path('M-13 0L0 -13L13 0H9V12H-9V0Z',col); s.rect(-3,3,6,9,'#ffffff')

# ================================================================== the thirteen homes and their colours
SKY_,RED,YEL,VIOLET,GREEN,ORANGE,LAV,TEAL,ROSE,BLUE,LIME,BROWN,MAG='#4cc7f4','#ea3b52','#ffd52e','#9b62f2','#2fb35f','#ff8b2c','#cdbcff','#12a99b','#ff9ac8','#2f6ae6','#a9dd3f','#a9583a','#d23fc0'
ORDER=[YEL,BLUE,RED,LIME,VIOLET,ORANGE,SKY_,MAG,GREEN,ROSE,BROWN,TEAL,LAV]       # one envelope per home, the same order in both towers

# ================================================================== envelopes
def flat(x,y,w,h,col,rot=0):
    """an envelope lying in a pile, seen from low down"""
    with s.at(x,y,1,rot):
        s.rect(-w/2,-h,w,h,darken(col,.26),r=4); s.rect(-w/2,-h,w,h-3.5,col,r=4)
        s.path(f'M{f1(-w/2+3)} {f1(-h+1.5)}H{f1(w/2-3)}L4 {f1(-h*.30)}Q0 {f1(-h*.2)} -4 {f1(-h*.30)}Z',lighten(col,.32)); s.path(f'M{f1(-w/2+3)} {f1(-h+2)}L-4 {f1(-h*.30)}Q0 {f1(-h*.2)} 4 {f1(-h*.30)}L{f1(w/2-3)} {f1(-h+2)}',stroke=darken(col,.3),sw=2)
def env(x,y,w,col,rot=0,sh=True):
    """a closed envelope, seen from the front, with a house stamp"""
    h=w*.66
    with s.at(x,y,1,rot):
        if sh: s.rect(-w/2+w*.03,-h/2+w*.06,w,h,NIGHT,r=w*.06,opacity=.25)
        s.rect(-w/2,-h/2,w,h,col,r=w*.06); s.path(f'M{f1(w/2)} {f1(-h*.1)}V{f1(h/2-w*.06)}a{f1(w*.06)} {f1(w*.06)} 0 0 1 {f1(-w*.06)} {f1(w*.06)}H{f1(-w*.3)}Z',darken(col,.17))
        s.rect(w*.16,-h*.36,w*.24,w*.24,'#ffffff',r=w*.02); house_glyph(w*.28,-h*.36+w*.125,w*.0068,darken(col,.12))
        for j,q in ((0,.42),(1,.3)): s.rect(-w*.38,h*.06+j*h*.17,w*q,h*.07,darken(col,.34),r=h*.03)

# ================================================================== people: small paper figures. Every home holds a mix of people, so that no home looks like one group
def fig(x,y,k,skin,top,hair,style='short',arms=((-26,-8),(26,-8)),legs=None,pants='#2c3a86',shoe='#1d1238',lean=0,flip=False,look=0,mouth='smile',glasses=None,extra=None,bend=None,sleeve=.55):
    """origin = middle of the waist. arms: where the hands go. legs: stand | sit | None"""
    sd=mix(skin,'#7a2038',.25); td=darken(top,.24); hd=lighten(hair,.22)
    with s.at(x,y,k,lean,flip):
        if style=='long': s.path('M-21 -58C-23 -84 23 -84 21 -58L23 -30Q0 -22 -23 -30Z',hair)
        if style=='afro': s.circle(0,-65,25,hair)
        if style=='pony': s.path('M12 -68C34 -74 36 -48 28 -36C28 -48 22 -54 12 -56Z',hair)
        if legs=='stand':
            for v in (-1,1): s.line(v*8,-2,v*9,36,pants if v<0 else darken(pants,.2),12); s.path(f'M{v*9-7-(3 if v<0 else 0)} 42h17v-4a8 8 0 0 0 -8 -7h-9Z',shoe)
        if legs=='jump':
            for v in (-1,1): s.path(f'M{v*7} -2L{v*19} 12L{v*8} 25',stroke=pants if v<0 else darken(pants,.2),sw=11.5); s.path(f'M{v*8-9} 32h18v-4a8 8 0 0 0 -8 -7h-9Z',shoe)
        if legs=='sit':
            for v in (-1,1): s.path(f'M{v*8} -2Q{v*15} 2 {v*14} 12V32',stroke=pants if v<0 else darken(pants,.2),sw=12); s.path(f'M{v*14-9} 40h18v-4a8 8 0 0 0 -8 -7h-9Z',shoe)
        s.path('M-16 3C-18 -12 -20 -24 -18 -31Q-15 -37 -6 -38H6Q15 -37 18 -31C20 -24 18 -12 16 3Z',top); s.path('M18 -31C20 -24 18 -12 16 3H2C10 -8 14 -22 11 -37Q17 -36 18 -31Z',td)
        s.path('M-6 -46H6V-37Q0 -31 -6 -37Z',sd)
        s.circle(0,-57,17.5,skin); s.path('M6 -73.5A17.5 17.5 0 0 1 2 -39.6A21 21 0 0 0 6 -73.5Z',sd,opacity=.55)
        if style in('short','bun','long','pony','bald','beard','party','cap'):
            for v in(-1,1): s.circle(v*17.5,-55,4,skin if v<0 else sd)
        if style in('short','beard'): s.path('M-19 -55C-24 -84 22 -86 19 -55C15 -60 14 -66 10 -68C2 -63 -8 -64 -13 -67C-15 -63 -16 -59 -19 -55Z',hair)
        if style=='long': s.path('M-20 -52C-22 -80 20 -82 20 -52C17 -58 13 -66 3 -70C-4 -64 -16 -62 -20 -52Z',hair)
        if style in('bun','pony'):
            if style=='bun': s.circle(0,-80,8.5,hair)
            s.path('M-19 -56C-21 -80 21 -80 19 -56C13 -64 7 -68 0 -68C-7 -68 -13 -64 -19 -56Z',hair)
        if style=='afro': s.path('M-18 -58C-17 -72 -8 -72 0 -71C8 -72 17 -72 18 -58C22 -82 -22 -82 -18 -58Z',hair)
        if style=='curly':
            for a in range(-200,21,22): s.circle(17*cos(rad(a)),-60+17*sin(rad(a)),7.5,hair)
        if style=='party': s.path('M-18 -58C-20 -76 20 -76 18 -58C10 -68 -10 -68 -18 -58Z',hair); s.poly([(-13,-70),(1,-104),(13,-70)],PINK); s.poly([(1,-104),(13,-70),(4,-70)],PINKD); s.circle(1,-104,5,'#ffe14d')
        if style=='cap': s.path('M-19 -60C-20 -82 20 -82 19 -60Z',hair); s.path('M12 -63Q36 -64 37 -58Q24 -55 12 -58Z',darken(hair,.2))
        if style=='beard': s.path('M-17 -54C-17 -30 17 -30 17 -54C12 -47 6 -48 0 -48S-12 -47 -17 -54Z',hair)
        ey=-57
        for v in(-1,1):
            s.circle(v*6.5+look,ey,2.4,NIGHT)
            if glasses: s.circle(v*6.8+look*.6,ey,5.4,'none',stroke=glasses,sw=2.2)
        m={'smile':('M-5.5 -49.5q5.5 5.5 11 0',0),'open':('M-6 -51h12q-1 8 -6 8t-6 -8Z',1),'o':('M-3 -47a3 3.6 0 1 0 6 0a3 3.6 0 1 0 -6 0Z',1)}[mouth]
        s.path(m[0],'#7a1f3a' if m[1] else 'none',NIGHT if not m[1] else None,2.3)
        for v in(-1,1): s.circle(v*11.5+look*.4,-50.5,3,'#ff6f8f',opacity=.5)
        if extra: extra()
        for i,(hx,hy) in enumerate(arms or ()):
            v=-1 if i==0 else 1; sx,sy=v*15.5,-30; bx,by=(bend[i] if bend else (v*28,(sy+hy)/2+4)); mx,my=(sx+2*bx+hx)/4,(sy+2*by+hy)/4
            s.path(f'M{f1(sx)} {sy}Q{f1(bx)} {f1(by)} {f1(hx)} {f1(hy)}',stroke=skin,sw=7.5); s.path(f'M{f1(sx)} {sy}Q{f1((sx+bx)/2)} {f1((sy+by)/2)} {f1(mx)} {f1(my)}',stroke=top if v<0 else td,sw=10); s.circle(hx,hy,5.4,skin)

# ================================================================== morning sky
s.rect(-2,-2,1604,1004,s.grad('#0a8f9c','#3cc9ac','#a8f2b4','#f6fbc0'))
for k in range(18):
    a,b=rad(k*20+4),rad(k*20+13); s.poly([(96,60),(96+1900*cos(a),60+1900*sin(a)),(96+1900*cos(b),60+1900*sin(b))],'#fff6b0',opacity=.15)
s.sun(96,60,54,'#ffe14d'); s.path('M62 52a36 36 0 0 1 24 -28',stroke='#fffbd6',sw=8)
s.cloud(424,84,210,'#ffffff'); s.cloud(1136,92,170,'#ffffff'); s.cloud(1530,104,230,'#ffffff')
for x,y,k in ((598,62,1),(640,40,.7),(1262,58,.9)): s.path(f'M{x-20*k} {y-6*k}Q{x-9*k} {y-14*k} {x} {y}Q{x+9*k} {y-14*k} {x+20*k} {y-6*k}',stroke=INK,sw=5*k)
s.path('M-4 560C10 520 40 540 60 560V960H-4Z','#2fae86'); s.path('M1604 540C1590 500 1560 520 1540 560V960H1604Z','#2fae86'); s.path('M-4 760C14 700 40 730 60 760V960H-4Z','#1f8f78'); s.path('M1604 740C1586 690 1560 710 1540 760V960H1604Z','#1f8f78')

# ================================================================== the house: section faces, roofs
AX,AY=800,10; EY=262; SL=(EY-AY)/404
roofy=lambda x,off=0: AY+off+abs(x-AX)*SL
s.poly([(26,244),(412,244),(412,EY-6),(AX,AY+22),(1188,EY-6),(1200,262),(1574,262),(1574,964),(26,964)],CREAM)
# left wing: flat roof with cornice. right wing: a gable of its own
s.rect(14,236,404,30,VIO,r=6); s.rect(14,236,404,9,lighten(VIO,.4),r=4); s.rect(14,259,404,7,VIOD,r=3)
for x in range(32,400,24): s.circle(x,252,5,VIOD); s.circle(x-.6,251.4,4.2,'#ffe14d')
GX,GY=1386,92; GS=(268-GY)/206
s.poly([(1196,262),(GX,GY+16),(1574,262),(1574,280),(1196,280)],CREAM)

def cell(x0,y0,x1,y1,col,side,pat=None,floor=None,sw=20,fl=24):
    """one cut-open room: back wall, one side wall, floor and the shade under the ceiling"""
    dk=darken(col,.16); f=floor or mix(darken(col,.36),'#7a3a26',.42)
    s.rect(x0,y0,x1-x0,y1-y0,col); yb=y1-fl
    if pat=='stripe': s.path(''.join(f'M{x} {y0}h12V{yb}h-12Z' for x in range(int(x0)+30,int(x1),30)),lighten(col,.14))
    if pat=='dot': s.path(''.join(f'M{x+(13 if j%2 else 0)-3} {y0+22+j*21}a3 3 0 1 0 6 0a3 3 0 1 0 -6 0Z' for j in range(int((yb-y0-20)//21)+1) for x in range(int(x0)+30,int(x1)-14,26)),lighten(col,.3))
    if pat=='tile': s.path(''.join(f'M{x} {y0}V{yb}' for x in range(int(x0)+26,int(x1),26))+''.join(f'M{x0} {y}H{x1}' for y in range(int(y0)+24,int(yb),26)),stroke=lighten(col,.4),sw=2.5)
    if pat=='diamond': s.path(''.join(f'M{x+(18 if j%2 else 0)} {y0+16+j*18}l6 8l-6 8l-6 -8Z' for j in range(int((yb-y0-24)//18)+1) for x in range(int(x0)+34,int(x1)-22,36)),darken(col,.1))
    s.poly([(x0,y1),(x0+(sw if side=='L' else 0),yb),(x1-(sw if side=='R' else 0),yb),(x1,y1)],f)
    s.rect(x0,yb-7,x1-x0,7,lighten(col,.45))
    if side=='L': s.poly([(x0,y0),(x0+sw,y0),(x0+sw,yb),(x0,y1)],dk); s.poly([(x0,y1-9),(x0+sw,yb-7),(x0+sw,yb),(x0,y1)],lighten(dk,.3))
    else: s.poly([(x1,y0),(x1-sw,y0),(x1-sw,yb),(x1,y1)],lighten(col,.18)); s.poly([(x1,y1-9),(x1-sw,yb-7),(x1-sw,yb),(x1,y1)],lighten(col,.6))
    s.rect(x0,y0,x1-x0,9,NIGHT,opacity=.20)
def lip(x0,y0,x1,y1):
    """the bright front edge under each room and the thin shade at its left"""
    s.rect(x0,y0,5,y1-y0,NIGHT,opacity=.10)

ROW=[(266,422),(434,590),(602,758),(770,946)]
LA,LB,LW=(42,213),(227,398),(42,398); RA,RB,RW=(1202,1373),(1387,1558),(1202,1558)

# ---------------------------------------------------------------- left wing
def home_bath(x0,y0,x1,y1):
    cell(x0,y0,x1,y1,SKY_,'L','tile',floor='#2b7fb8')
    s.rect(x0+30,y0+30,62,6,CREAM,r=3)
    for i,q in enumerate(('#ff9ac8','#ffd52e','#ffffff')): s.rect(x0+36+i*19,y0+13,13,17,q,r=4); s.rect(x0+39+i*19,y0+9,7,5,VIOD,r=2)
    s.ellipse(x0+108,y1-10,56,7,'#ff9ac8'); s.ellipse(x0+108,y1-10.5,42,4.4,'#ffc9e2')
    fig(x0+32,y1-46,.82,'#5c3a26','#ffd52e','#1d1238','short',arms=((-16,-2),(17,-40)),legs='stand',pants='#ea3b52',look=2,mouth='o')
    s.prop('person-taking-bath-medium-light',x0+108,y1-62,124)
    s.line(x0+46,y1-79,x0+56,y1-94,'#ff6ec7',3.5); s.circle(x0+59,y1-99,6,'none',stroke='#ff6ec7',sw=3)
    for x,y,r in ((76,-104,9),(98,-92,6),(94,-116,5),(116,-108,7),(70,-86,4)): X,Y=x0+x,y1+y; s.circle(X,Y,r,'#ffffff',opacity=.6); s.circle(X-r*.3,Y-r*.3,r*.28,'#ffffff')
def home_kitchen(x0,y0,x1,y1):
    cell(x0,y0,x1,y1,RED,'L','dot'); m=(x0+x1)/2-4
    s.rect(x0+28,y0+40,40,6,CREAM,r=3); s.rect(x0+32,y0+22,14,18,'#ffd52e',r=4); s.rect(x0+34,y0+18,10,5,CREAM,r=2); s.rect(x0+50,y0+22,14,18,'#4cc7f4',r=4); s.rect(x0+52,y0+18,10,5,CREAM,r=2)
    fig(x0+42,y1-46,.78,'#f1c19b','#4cc7f4','#a8431f','short',arms=None,look=3,mouth='open')
    fig(m,y1-52,1.08,'#c68642','#ffffff','#2a1230','bun',arms=((-20,-2),(33,-20)),look=2,mouth='open')
    s.line(m+34,y1-74,m+50,y1-77,'#241a44',5); s.path(f'M{m+46} {y1-84}h38v8a6 6 0 0 1 -6 6h-26a6 6 0 0 1 -6 -6Z','#3a2a5c'); s.rect(m+46,y1-84,38,4,'#6a55a0',r=2); s.circle(m+35.6,y1-73.6,5.8,'#a8662c')
    s.ellipse(m+64,y0+38,20,8,'#c97a26'); s.ellipse(m+64,y0+34,20,8,'#ffc66b'); s.path(f'M{m+56} {y0+50}q-4 7 0 13M{m+76} {y0+50}q4 7 0 13',stroke='#ffffff',sw=3.5,opacity=.85)
    s.rect(x0+28,y1-54,x1-x0-36,46,CREAM,r=5); s.rect(x0+28,y1-54,x1-x0-36,8,'#ffffff',r=3); s.rect(x0+28,y1-14,x1-x0-36,6,CREAMD,r=2)
    for i in range(2): s.rect(x0+38+i*58,y1-39,48,22,'#f2dcb0',r=4); s.circle(x0+62+i*58,y1-28,3.6,RED)
def home_living(x0,y0,x1,y1):
    cell(x0,y0,x1,y1,YEL,'L','stripe',floor='#b8702a'); fy=y1-8
    s.ellipse(x0+190,y1-12,140,10,'#ff6f8f'); s.ellipse(x0+190,y1-12,108,7,'#ffb0c4')
    for i,(q,p) in enumerate((('#4cc7f4','sailboat'),('#ff9ac8','red-apple'))): s.rect(x0+128+i*66,y0+20,46,38,'#ffffff',r=4); s.rect(x0+133+i*66,y0+25,36,28,q,r=2); s.prop(p,x0+151+i*66,y0+40,24)
    sx=x0+84; s.rect(sx,y1-86,212,62,VIO,r=20); s.rect(sx+6,y1-82,200,10,lighten(VIO,.3),r=5)
    fig(sx+56,y1-46,1.02,'#8d5a3b','#ff6ec7','#2a1230','afro',arms=((-20,-8),(26,-12)),legs='sit',pants='#12406e',look=2)
    fig(sx+158,y1-46,1.02,'#f1c19b','#2fb35f','#b5b9c9','beard',arms=((-26,-12),(20,-8)),legs='sit',pants='#6a3a26',look=-2,glasses='#1d1238')
    s.prop('open-book',sx+107,y1-62,54); s.circle(sx+81,y1-59,5.6,'#8d5a3b'); s.circle(sx+133,y1-59,5.6,'#f1c19b')
    s.rect(sx-12,y1-60,28,42,darken(VIO,.12),r=12); s.rect(sx+196,y1-60,28,42,darken(VIO,.25),r=12)
    lx=x0+52; s.line(lx,y1-12,lx,y0+60,'#7a3a26',5); s.ellipse(lx,y1-12,18,5,'#7a3a26'); s.poly([(lx-13,y0+32),(lx+13,y0+32),(lx+24,y0+66),(lx-24,y0+66)],'#ff7a59'); s.poly([(lx+5,y0+32),(lx+13,y0+32),(lx+24,y0+66),(lx+9,y0+66)],'#d95540')
    s.prop('potted-plant',x1-34,y1-54,82); s.prop('dog',x1-86,y1-27,52,flip=True)
def home_music(x0,y0,x1,y1):
    cell(x0,y0,x1,y1,VIOLET,'L','diamond',floor='#4a2a86'); m=(x0+x1)/2
    s.prop('chair',m-6,y1-44,84)
    fig(m-4,y1-50,1.05,'#e0a47c','#ffd52e','#6b2f1a','curly',arms=((-30,2),(18,-20)),legs='sit',look=-1)
    with s.at(m+4,y1-60,1,14): s.prop('guitar',0,0,92,rotate=-8)
    s.circle(m+20,y1-74,5.4,'#e0a47c')
    for x,y,k in ((x0+44,y0+44,1),(x1-26,y0+38,1.2),(x1-44,y0+66,.8)):
        with s.at(x,y,k): s.ellipse(0,0,6,4.6,CREAM); s.line(5,-1,5,-22,CREAM,3); s.path('M5 -22q9 2 8 12',stroke=CREAM,sw=3)
    s.prop('cat',x0+36,y1-24,42)
    fig(x1-25,y1-34,.68,'#5c3a26','#4cc7f4','#1d1238','afro',arms=((-9,-20),(7,-20)),legs='sit',pants='#ff8b2c',look=-3,mouth='open')
def home_plants(x0,y0,x1,y1):
    cell(x0,y0,x1,y1,GREEN,'L','stripe',floor='#7a4a26'); m=(x0+x1)/2-10
    for x,L in ((x0+38,1),(x1-26,1.1),(x1-66,.8)):
        s.line(x,y0+2,x,y0+20,CREAM,2.5); s.path(f'M{x-14} {y0+19}h28l-5 16h-18Z','#ff8b2c'); s.path(f'M{x+3} {y0+19}h11l-5 16h-8Z','#d96a1a')
        for a in (-1,0,1): s.path(f'M{x+a*8} {y0+20}q{a*15} {14*L:.0f} {a*13} {34*L:.0f}',stroke='#c4f27a' if a<1 else '#8fd94a',sw=5.5)
    s.prop('potted-plant',x1-34,y1-50,90)
    fig(x0+35,y1-46,.8,'#f1c19b','#ffd52e','#6b2f1a','pony',arms=((-13,-7),(13,-7)),legs='stand',pants='#ea3b52',look=2)
    s.prop('cactus',x0+36,y1-69,25); s.path(f'M{x0+26} {y1-58}h20l-3 14h-14Z','#ff8b2c'); s.path(f'M{x0+38} {y1-58}h8l-3 14h-8Z','#d96a1a'); s.circle(x0+25,y1-50,4.4,'#f1c19b'); s.circle(x0+46,y1-50,4.4,'#f1c19b')
    fig(m,y1-48,1.02,'#5c3a26','#ff9ac8','#1d1238','short',arms=((-16,-4),(34,-14)),legs='stand',pants='#3f57c9',look=2)
    s.path(f'M{m+28} {y1-74}h25v23h-25Z','#4cc7f4'); s.path(f'M{m+46} {y1-74}h7v23h-7Z','#2b8fc4'); s.path(f'M{m+52} {y1-62}l15 -13',stroke='#4cc7f4',sw=5); s.path(f'M{m+32} {y1-74}q8 -14 16 0',stroke='#2b8fc4',sw=4); s.circle(m+34,y1-62,5.6,'#5c3a26')
    for a in range(3): s.path(f'M{m+68+a*4} {y1-72+a*4}q5 6 5 14',stroke='#c9f1ff',sw=2.6)
def home_dinner(x0,y0,x1,y1):
    cell(x0,y0,x1,y1,ORANGE,'L','dot',floor='#8c3f2a'); m=(x0+x1)/2+6
    s.line(m-4,y0+2,m-4,y0+10,'#7a2f2a',4); s.poly([(m-34,y0+34),(m+26,y0+34),(m+108,y1-68),(m-116,y1-68)],'#fff3a0',opacity=.28); s.path(f'M{m-36} {y0+34}C{m-34} {y0+2} {m+26} {y0+2} {m+28} {y0+34}Z',TEAL); s.path(f'M{m+6} {y0+11}C{m+20} {y0+14} {m+28} {y0+22} {m+28} {y0+34}H{m+10}C{m+12} {y0+24} {m+10} {y0+16} {m+6} {y0+11}Z',darken(TEAL,.25)); s.ellipse(m-4,y0+34,32,5,'#fff6b0')
    for (dx,sk,tp,hr,st,k,gl) in ((-96,'#8d5a3b','#2f6ae6','#2a1230','bun',1.05,None),(-34,'#f1c19b','#a9dd3f','#d98a34','pony',.86,None),(32,'#c68642','#d23fc0','#1d1238','short',1.05,None),(96,'#5c3a26','#ffd52e','#8f8fa8','curly',1.05,'#ffffff')):
        fig(m+dx,y1-56,k,sk,tp,hr,st,arms=((-17,-2),(17,-2)),look=(2 if dx<0 else -2),mouth='open' if abs(dx)<50 else 'smile',glasses=gl)
    s.rect(m-140,y1-64,280,14,'#7a3a26',r=6); s.rect(m-140,y1-64,280,5,'#b5673c',r=3)
    for v in (-118,118): s.rect(m+v-6,y1-50,12,42,'#6a2f22',r=3)
    for dx,q in ((-96,'#ffffff'),(-34,'#8ff0dc'),(32,'#ffffff'),(96,'#8ff0dc')): s.ellipse(m+dx,y1-78,15,5,'#ffe39a'); s.path(f'M{m+dx-17} {y1-78}h34a17 15 0 0 1 -34 0Z',q); s.path(f'M{m+dx+5} {y1-78}h12a17 15 0 0 1 -17 14.4q6 -5 5 -14.4Z',darken(q,.16)); s.path(f'M{m+dx-5} {y1-85}q-3 -4 0 -8M{m+dx+5} {y1-85}q-3 -4 0 -8',stroke='#ffffff',sw=2.6)
    s.prop('black-cat',m-52,y1-26,40)
home_bath(*(LA[0],ROW[0][0],LA[1],ROW[0][1])); home_kitchen(LB[0],ROW[0][0],LB[1],ROW[0][1]); home_living(LW[0],ROW[1][0],LW[1],ROW[1][1])
home_music(LA[0],ROW[2][0],LA[1],ROW[2][1]); home_plants(LB[0],ROW[2][0],LB[1],ROW[2][1]); home_dinner(LW[0],ROW[3][0],LW[1],ROW[3][1])

# ---------------------------------------------------------------- right wing
def home_attic():
    yb=252; ap=GY+38; hw=(yb-ap)/((268-GY)/206); shape=f'M{GX} {ap}L{f1(GX+hw)} {yb}H{f1(GX-hw)}Z'
    s.path(shape,LAV); cp=s.clip(f'<path d="{shape}"/>'); s.raw(f'<g clip-path="{cp}">')
    s.rect(GX-170,yb-20,340,24,'#6a56b8'); s.rect(GX-170,yb-26,340,6,'#efe9ff')
    for x,y,z in ((-14,158,6),(-46,180,7),(30,168,5),(74,196,7),(-86,214,5),(-34,206,4)): e=z*.3; X=GX+x; s.path(f'M{X} {y-z}L{X+e:.1f} {y-e:.1f}L{X+z} {y}L{X+e:.1f} {y+e:.1f}L{X} {y+z}L{X-e:.1f} {y+e:.1f}L{X-z} {y}L{X-e:.1f} {y-e:.1f}Z','#ffffff')
    s.raw('</g>')
    s.prop('telescope',GX+42,yb-36,68,flip=True); fig(GX-12,yb-34,.8,'#8d5a3b','#ff6b5a','#2a1230','short',arms=((-18,-2),(24,-30)),legs='stand',look=3,mouth='o',lean=7); fig(GX-58,yb-25,.58,'#f1c19b','#17c4a0','#a8431f','bun',arms=((-16,-4),(24,-40)),legs='sit',pants='#2f6ae6',look=2,mouth='open'); s.prop('teddy-bear',GX-98,yb-17,33)
def home_pingpong(x0,y0,x1,y1):
    cell(x0,y0,x1,y1,TEAL,'R','stripe',floor='#0b5f6b'); m=(x0+x1)/2-4
    fig(m-128,y1-52,1.08,'#5c3a26','#ffd52e','#1d1238','afro',arms=((-20,-4),(26,-24)),legs='stand',pants='#ff6b5a',look=2,lean=6,mouth='open')
    fig(m+122,y1-52,1.08,'#f1c19b','#ff6ec7','#c7cbd9','bun',arms=((-28,-24),(22,-4)),legs='stand',pants='#3a2a7a',look=-2,lean=-6,glasses='#1d1238')
    for x,v in ((m-96,1),(m+88,-1)): s.line(x,y1-78,x+v*8,y1-94,'#a9583a',6); s.circle(x+v*13,y1-103,12,'#ea3b52'); s.circle(x+v*10,y1-106,4,'#ff9aa8')
    s.poly([(m-84,y1-52),(m+78,y1-52),(m+90,y1-40),(m-96,y1-40)],'#2f6ae6'); s.rect(m-96,y1-41,186,7,'#1a3f9c',r=2); s.line(m-90,y1-46,m+84,y1-46,'#ffffff',2.5); s.poly([(m-6,y1-60),(m+1,y1-57),(m+1,y1-34),(m-6,y1-38)],'#ffffff')
    for v in (-76,70): s.rect(m+v-4,y1-34,8,26,'#143273',r=2)
    s.path(f'M{m-70} {y1-92}Q{m-32} {y1-122} {m+10} {y1-88}',stroke='#ffffff',sw=4,dash='3 9'); s.circle(m+18,y1-80,7.5,'#ffffff')
    s.rect(m-50,y0+36,100,6,CREAM,r=3)
    for i,p in enumerate(('trophy','sports-medal','trophy')): s.prop(p,m-32+i*32,y0+23,27)
def home_knit(x0,y0,x1,y1):
    cell(x0,y0,x1,y1,ROSE,'R','dot',floor='#b0447e'); m=(x0+x1)/2-4
    s.path(f'M{m-40} {y1-10}Q{m} {y1+2} {m+44} {y1-12}',stroke='#7a3a26',sw=6); s.path(f'M{m-28} {y1-96}L{m-18} {y1-34}H{m+28}M{m-22} {y1-34}L{m-30} {y1-8}M{m+26} {y1-34}L{m+32} {y1-10}',stroke='#8c4a2a',sw=6)
    fig(m+2,y1-42,1.05,'#8d5a3b','#2f6ae6','#dfe2ee','bun',arms=((-12,-10),(16,-10)),legs='sit',pants='#4a2a86',glasses='#ffffff')
    s.line(m-20,y1-40,m+4,y1-60,'#ffe14d',3); s.line(m+22,y1-40,m-2,y1-62,'#ffe14d',3)
    s.path(f'M{m-8} {y1-52}h18v14C{m+12} {y1-20} {m+40} {y1-26} {m+44} {y1-10}h-14C{m+24} {y1-18} {m-8} {y1-16} {m-8} {y1-40}Z','#17c4a0')
    s.prop('cat',x0+27,y1-25,44,flip=True)
    fig(x1-32,y1-33,.68,'#f1c19b','#a9dd3f','#a8431f','short',arms=((-12,-9),(11,-9)),legs='sit',pants='#8a6bff',look=-3)
    s.prop('yarn',x1-33,y1-40,25)
    s.circle(x0+36,y0+38,19,'#ffffff'); s.circle(x0+36,y0+38,19,'none',stroke=VIO,sw=5); s.line(x0+36,y0+38,x0+36,y0+27,INK,3.4); s.line(x0+36,y0+38,x0+43,y0+42,INK,3.4)
    s.rect(x1-50,y0+22,30,40,'#ffffff',r=4); s.rect(x1-46,y0+26,22,32,'#8ff0dc',r=2); heart(x1-35,y0+42,.2,hl=False)
def home_bed(x0,y0,x1,y1):
    cell(x0,y0,x1,y1,BLUE,'R',None,floor='#1a3a8c')
    for x,y in ((20,18),(58,40),(96,16),(134,50),(28,74),(120,86)): z=5; X,Y=x0+x,y0+y; s.path(f'M{X} {Y-z}L{X+1.5} {Y-1.5}L{X+z} {Y}L{X+1.5} {Y+1.5}L{X} {Y+z}L{X-1.5} {Y+1.5}L{X-z} {Y}L{X-1.5} {Y-1.5}Z','#8fb8ff')
    m=(x0+x1)/2-6
    s.rect(m-70,y1-62,14,52,'#ff8b2c',r=5); s.rect(m+58,y1-44,14,34,'#d96a1a',r=5); s.rect(m-62,y1-35,126,21,'#ffffff',r=6); s.path(f'M{m-20} {y1-36}Q{m+8} {y1-26} {m+34} {y1-36}H{m+64}V{y1-14}H{m-20}Z','#ff6ec7'); s.path(f'M{m-20} {y1-22}H{m+64}V{y1-14}H{m-20}Z',PINKD); s.rect(m-56,y1-45,32,13,'#ffe9a8',r=6)
    fig(m+34,y0+80,.84,'#f1c19b','#ffd52e','#a8431f','pony',arms=((-28,-42),(29,-46)),legs='jump',pants='#17c4a0',mouth='open',bend=((-30,-24),(30,-26)))
    fig(m-24,y0+90,.84,'#5c3a26','#ff8b2c','#1d1238','curly',arms=((-29,-46),(28,-42)),legs='jump',pants='#ffffff',mouth='open',bend=((-30,-26),(30,-24)),look=2)
    s.path(f'M{m+22} {y1-38}q3 -6 0 -12M{m+34} {y1-36}v-11M{m+46} {y1-38}q-3 -6 0 -12',stroke='#ffffff',sw=3.2)
def home_bike(x0,y0,x1,y1):
    cell(x0,y0,x1,y1,LIME,'R','diamond',floor='#5a7a2a'); m=(x0+x1)/2-6
    s.rect(m-84,y0+16,156,44,'#8c5a34',r=5); s.rect(m-84,y0+16,156,6,'#b98050',r=3)
    for i,p in enumerate(('wrench','hammer','screwdriver','wrench','hammer')): s.prop(p,m-64+i*29,y0+41,30)
    s.rect(m+2,y1-80,8,70,'#3a4a86',r=3); s.rect(m-26,y1-14,64,7,'#3a4a86',r=3.5); s.prop('bicycle',m-4,y1-62,108)
    fig(m-112,y1-52,1.06,'#8d5a3b','#2f6ae6','#2a1230','pony',arms=((-18,-2),(38,-10)),legs='stand',pants='#d23fc0',look=2,mouth='smile')
    s.prop('wrench',m-66,y1-68,34,rotate=90); s.circle(m-72,y1-62.6,5.8,'#8d5a3b')
    fig(m+112,y1-52,1.08,'#f1c19b','#ea3b52','#3a2418','beard',arms=((-30,-22),(20,-2)),legs='stand',pants='#2b4fa8',look=-2,mouth='smile')
    s.circle(m+70,y1-92,21,'none',stroke='#241a44',sw=6); s.circle(m+70,y1-92,16.5,'none',stroke='#ffffff',sw=2.5); s.path(''.join(f'M{f1(m+70+15*cos(rad(a)))} {f1(y1-92+15*sin(rad(a)))}L{f1(m+70-15*cos(rad(a)))} {f1(y1-92-15*sin(rad(a)))}' for a in (10,55,100,145)),stroke='#dfe6fb',sw=2); s.circle(m+79,y1-75,5.8,'#f1c19b')
    s.prop('toolbox',x1-34,y1-20,38)
def home_reading(x0,y0,x1,y1):
    cell(x0,y0,x1,y1,BROWN,'R','stripe',floor='#5e2d1e'); m=(x0+x1)/2
    for j in range(2):
        yy=y0+44+j*38; s.rect(x0+14,yy,66,6,'#ffd9a0',r=2); xx=x0+17
        for q in range(6): w,h=R.choice((8,10,11)),R.randint(20,29); s.rect(xx,yy-h,w-1,h,R.choice(['#ffd52e','#17c4a0','#ff6ec7','#4cc7f4','#ea3b52','#fff3da']),r=1.5); xx+=w
    s.rect(m-22,y1-88,86,66,'#17a398',r=18); s.rect(m-30,y1-56,22,40,'#0f8078',r=9); s.rect(m+50,y1-56,22,40,'#0b6a66',r=9)
    fig(m+20,y1-46,1.02,'#c68642','#ffd52e','#2a1230','long',arms=((-13,-10),(13,-10)),legs='sit',pants='#3a3a8c')
    s.prop('open-book',m+20,y1-58,46); s.prop('black-cat',m+57,y1-101,31)
    fig(x0+36,y1-34,.7,'#5c3a26','#ff6ec7','#1d1238','afro',arms=((-13,-9),(13,-9)),legs='sit',pants='#4cc7f4',look=0)
    s.prop('orange-book',x0+36,y1-43,25)
def home_party(x0,y0,x1,y1):
    cell(x0,y0,x1,y1,MAG,'R','dot',floor='#7a1f78'); m=(x0+x1)/2-8
    s.path(f'M{x0} {y0+10}Q{m} {y0+34} {x1-18} {y0+10}',stroke=CREAM,sw=3)
    for i in range(7):
        t_=(i+.55)/7; x=x0+(x1-18-x0)*t_; y=y0+10+48*t_*(1-t_); s.poly([(x-8,y),(x+8,y),(x,y+15)],['#ffe14d','#4cc7f4','#a9dd3f'][i%3])
    s.prop('balloon',x1-36,y0+72,54); s.prop('balloon',x0+20,y0+64,46,flip=True)
    fig(m-32,y1-54,1,'#5c3a26','#17c4a0','#1d1238','party',arms=((-25,-38),(18,-6)),legs='stand',pants='#2c3a86',mouth='open',look=2)
    fig(m+42,y1-50,.9,'#f1c19b','#ffd52e','#a8431f','party',arms=((-20,-6),(26,-36)),legs='stand',pants='#2c3a86',mouth='open',look=-2)
    s.path(f'M{m-28} {y1-46}h66v38h-66Z','#8a6bff'); s.path(f'M{m-28} {y1-46}h66v10a8.25 7 0 0 1 -16.5 0a8.25 7 0 0 1 -16.5 0a8.25 7 0 0 1 -16.5 0a8.25 7 0 0 1 -16.5 0Z',CREAM); s.prop('birthday-cake',m+5,y1-63,48)
home_attic(); home_pingpong(RW[0],ROW[0][0],RW[1],ROW[0][1]); home_knit(RA[0],ROW[1][0],RA[1],ROW[1][1]); home_bed(RB[0],ROW[1][0],RB[1],ROW[1][1])
home_bike(RW[0],ROW[2][0],RW[1],ROW[2][1]); home_reading(RA[0],ROW[3][0],RA[1],ROW[3][1]); home_party(RB[0],ROW[3][0],RB[1],ROW[3][1])

# ================================================================== the attic studio
SX0,SX1=428,1172; SF=398
st=f'M{SX0} {SF}V{f1(roofy(SX0,34))}L{AX} {AY+34}L{SX1} {f1(roofy(SX1,34))}V{SF}Z'; cp=s.clip(f'<path d="{st}"/>')
s.raw(f'<g clip-path="{cp}">'); s.rect(SX0,0,SX1-SX0,SF,s.grad('#e9784a','#c9503f'))
s.path(''.join(f'M{x} 0V{SF}' for x in range(SX0+20,SX1,46)),stroke='#a83c3c',sw=4)
s.ellipse(AX,205,350,240,soft('#ffe58a',.95))
s.poly([(SX0,SF),(SX0+60,350),(SX1-60,350),(SX1,SF)],'#7a3040'); s.poly([(SX0,348),(SX0,SF),(SX0+60,350)],'#b5483f'); s.poly([(SX1,348),(SX1,SF),(SX1-60,350)],'#d9684a'); s.rect(SX0+58,342,SX1-SX0-116,9,'#ffc98a')
s.raw('</g>')
# two strings, each with five sample letters of one kind
def card(x,y,kind,rot=0,w=46,h=55):
    with s.at(x,y,1,rot):
        s.rect(-w/2+3,5,w,h,NIGHT,r=4,opacity=.25); s.rect(-w/2,0,w,h,'#ffffff',r=4); s.path(f'M{w/2} {h*.5}V{h-4}a4 4 0 0 1 -4 4H{-w*.2}Z','#e9e2fb')
        (heart if kind=='h' else storm)(0,h*.42 if kind=='h' else h*.36,.40)
        for j in range(2): s.rect(-w*.32,h*.74+j*7,w*(.64 if j==0 else .42),3.6,'#b9a9dc',r=1.8)
        s.rect(-3.5,-7,7,14,'#ffb02e',r=2)
for sx in (-1,1):
    x0,y0,x1,y1=AX+sx*352,roofy(AX+352,50),AX+sx*100,roofy(AX+100,50); mx,my=(x0+x1)/2,(y0+y1)/2+13
    s.path(f'M{f1(x0)} {f1(y0)}Q{f1(mx)} {f1(my)} {f1(x1)} {f1(y1)}',stroke='#5e2433',sw=4)
    s.circle(x1,y1,5.5,'#5e2433'); s.circle(x1-1,y1-1,4,'#ffe14d')
    for i in range(5):
        u=.075+i*.202; x=(1-u)**2*x0+2*u*(1-u)*mx+u*u*x1; y=(1-u)**2*y0+2*u*(1-u)*my+u*u*y1; card(x,y,'h' if sx<0 else 'c',(-3,4,-2,3,-4)[i]*sx)
# books on the floor: this writer has read a lot
def bookpile(x,y,sizes,cols):
    for (ww,hh,dx),q in zip(sizes,cols):
        y-=hh; s.rect(x-ww/2+dx,y,ww,hh,q,r=3); s.rect(x-ww/2+dx,y+hh-4,ww,4,NIGHT,r=2,opacity=.22); s.rect(x-ww/2+dx+8,y+2.5,5,hh-6,'#fff3da',r=1); s.rect(x+ww/2+dx-14,y+2.5,5,hh-6,'#fff3da',r=1)
bookpile(474,392,((76,16,0),(68,14,3),(72,15,-3)),('#2f6ae6','#ffd52e','#17c4a0')); bookpile(1126,392,((76,15,0),(70,16,-4),(64,13,2)),('#ea3b52','#8a6bff','#ffd52e'))

# ---------- the robot writer
def robot_head(look=((-12,12),(12,12)),lids=(-18,-18),tongue=False):
    """a head shaped like a speech bubble, drawn around (0,0), about 330 x 236 plus the tail"""
    M,MD,ML='#5fe6c0','#25ab93','#c6fbe6'
    hd='M-70 -118H70A95 95 0 0 1 165 -23V23A95 95 0 0 1 70 118H-24L-104 172Q-96 140 -92 115A95 95 0 0 1 -165 23V-23A95 95 0 0 1 -70 -118Z'
    s.path('M0 -114Q-4 -146 10 -164',stroke=MD,sw=13); s.circle(12,-172,19,'#ffe14d'); s.circle(6,-179,6,'#fffbd6')
    for v in (-1,1): s.rect(v*166-20,-42,40,84,PINK if v<0 else PINKD,r=17); s.rect(v*166-9,-22,18,44,'#ffc2ea' if v<0 else '#ff8fd6',r=9)
    s.path(hd,M); inside(hd,('M190 -120V140H-20C70 118 150 40 128 -120Z',MD,.75)); s.path('M-142 -30A72 72 0 0 1 -88 -94',stroke=ML,sw=13)
    for i,v in enumerate((-1,1)):
        ex,ey=v*60,-14; s.ellipse(ex,ey,45,50,'#ffffff'); s.circle(ex+look[i][0],ey+look[i][1],22,INK); s.circle(ex+look[i][0]-7,ey+look[i][1]-8,7,'#ffffff')
        h=lids[i]; w=45*math.sqrt(max(0,1-(h/50)**2)); s.path(f'M{f1(ex-w)} {f1(ey+h)}A45 50 0 0 1 {f1(ex+w)} {f1(ey+h)}Q{ex} {f1(ey+h+9)} {f1(ex-w)} {f1(ey+h)}Z',MD); s.path(f'M{f1(ex-w)} {f1(ey+h)}Q{ex} {f1(ey+h+9)} {f1(ex+w)} {f1(ey+h)}',stroke='#0f6f66',sw=6)
    for v in (-1,1): s.ellipse(v*122,42,21,13,'#ff8fc4',opacity=.85)
    if tongue: s.path('M8 74q2 30 18 26q14 -5 8 -30Z','#ff6f9f'); s.path('M-34 66Q0 88 38 62',stroke=INK,sw=9)
    else: s.path('M-34 62Q0 92 34 62',stroke=INK,sw=9)
def hose(d,col=VIO,sw=26): s.path(d,stroke=darken(col,.35),sw=sw+5); s.path(d,stroke=col,sw=sw); s.path(d,stroke=lighten(col,.25),sw=sw,dash='4 11',cap='butt')
RX,RY=800,172
with s.at(RX,0):       # body behind the desk
    s.rect(-20,218,40,30,'#c7b6ff'); s.rect(-20,226,40,5,'#8f77e0'); s.rect(-20,238,40,5,'#8f77e0')
    b='M-88 330V276Q-88 240 -50 240H50Q88 240 88 276V330Z'; s.path(b,VIO); inside(b,('M100 230V340H10C60 320 74 280 60 236Z',VIOD,1)); s.path('M-74 286V276Q-74 256 -56 254',stroke='#c9baff',sw=6)
# desk
s.poly([(566,292),(1034,292),(1092,352),(508,352)],'#1fa79a'); s.poly([(566,292),(1034,292),(1038,297),(562,297)],'#7fe8cf')
s.rect(508,352,584,46,'#0f6f78',r=3); s.rect(508,352,584,8,'#5fd9c4',r=3); s.poly([(508,398),(1092,398),(1092,390),(508,390)],'#0a4f60')
def sheet(x,y,w,kind,skew):
    """a letter lying on the sloping desk"""
    h=w*.37; a,b=skew*10,skew*22
    s.poly([(x-w/2+a+4,y-h/2+6),(x+w/2+a+4,y-h/2+6),(x+w/2+b+8,y+h/2+6),(x-w/2+b,y+h/2+6)],NIGHT,opacity=.25); s.poly([(x-w/2+a,y-h/2),(x+w/2+a,y-h/2),(x+w/2+b+2,y+h/2),(x-w/2+b-2,y+h/2)],'#ffffff')
    s.raw(f'<g transform="matrix(1 0 {skew*.22:.2f} .64 {f1(x+skew*2)} {f1(y)})">'); (heart if kind=='h' else storm)(0,3 if kind=='h' else -6,.66); s.raw('</g>')
sheet(662,322,138,'h',-1); sheet(938,322,138,'c',1)
def writer_arm(sx,col):
    """arm, pen and gripping hand. sx=-1: left in the picture"""
    X=lambda v: AX+sx*v
    tip=(X(180),323); a=rad(-124 if sx<0 else -56); ux,uy=cos(a),sin(a); hx,hy=tip[0]+36*ux,tip[1]+36*uy
    hose(f'M{X(74)} 275C{X(100)} 238 {X(206)} 226 {f1(hx+sx*3)} {f1(hy-14)}',sw=21)
    s.circle(X(76),276,17,'#4b34a8'); s.circle(X(76)-1,275,14.5,'#a48cff'); s.circle(X(76)-1,275,6,'#ffe14d')
    with s.at(tip[0],tip[1],1,math.degrees(a)):
        s.poly([(0,0),(15,-6.5),(15,6.5)],'#ffe3bd'); s.poly([(0,0),(6,-2.8),(6,2.8)],col); s.rect(14,-6.5,58,13,col); s.rect(14,-6.5,58,4.5,lighten(col,.4)); s.rect(68,-7.5,12,15,'#fff3da',r=4)
        s.circle(38,sx*4,16.5,'#d98f1f'); s.circle(37,sx*3,15.5,'#ffc93d')
        for j in (-1,0,1): s.line(37+j*9,sx*10,37+j*9,-sx*9,'#d98f1f',10.5); s.line(36.4+j*9,sx*9,36.4+j*9,-sx*8.4,'#ffdc6b',8)
def slide(x,y,w,col,rot):
    s.raw(f'<g transform="matrix(1 0 {-rot*.02:.2f} .62 {x} {y})">'); env(0,0,w,col,rot,sh=False); s.raw('</g>')
slide(775,322,46,BLUE,-14); slide(826,320,46,ROSE,12); slide(801,338,50,YEL,-4)
writer_arm(-1,'#ff3f6e'); writer_arm(1,'#4b3f8f')
with s.at(RX,RY,.52): robot_head(look=((-19,19),(19,19)),lids=(-14,-14),tongue=True)
s.tag(604,376,'AI writes',fill=CREAM,size=32,color=INK,r=8,shadow=3)      # the two signs read as one line: AI writes practice mail
s.tag(984,376,'practice mail',fill=CREAM,size=32,color=INK,r=8,shadow=3)

# ================================================================== the mailroom
MX0,MX1,MY0,MY1=428,1172,430,946
s.rect(MX0,MY0,MX1-MX0,MY1-MY0,'#0c3e66')
s.poly([(MX0,MY0),(MX0+36,MY0),(MX0+36,MY1),(MX0,MY1)],'#082c50'); s.poly([(MX1,MY0),(MX1-36,MY0),(MX1-36,MY1),(MX1,MY1)],'#155a86')
for i in range(10):
    for j in range(7): x=MX0+42+i*66.4; y=MY0+14+j*62; s.rect(x,y,60,54,'#08305a',r=4); s.rect(x,y+47,60,7,'#1d6a94',r=3); s.rect(x,y,60,8,'#05244a',r=3)
cp=s.clip(f'<rect x="{MX0}" y="{MY0}" width="{MX1-MX0}" height="{MY1-MY0}"/>'); s.raw(f'<g clip-path="{cp}">'); s.ellipse(AX,690,360,300,soft('#37d0c8',.8)); s.raw('</g>')
s.rect(MX0,MY0,MX1-MX0,12,NIGHT,opacity=.35)
# glass chute from the writing desk to the mailroom
s.rect(AX-38,372,76,92,'#7fe8f0',opacity=.35)
for x,y,q,r_ in ((791,412,RED,-24),(809,440,LIME,18)): env(x,y,46,q,r_,sh=False)
s.path(f'M{AX-38} 380V452',stroke='#d6fbff',sw=5); s.path(f'M{AX+38} 380V452',stroke='#8fd3e6',sw=5); s.rect(AX-28,394,8,50,'#ffffff',r=4,opacity=.7)
s.path(f'M{AX-60} 350H{AX+60}L{AX+40} 392H{AX-40}Z','#ffc42e'); s.path(f'M{AX+14} 350H{AX+60}L{AX+40} 392H{AX+4}Z','#d98f1f'); s.ellipse(AX,350,60,10,'#fff0a8'); s.ellipse(AX,351,50,7,'#a8620f')
s.path(f'M{AX-40} 448H{AX+40}L{AX+56} 474H{AX-56}Z','#ffc42e'); s.path(f'M{AX+8} 448H{AX+40}L{AX+56} 474H{AX+14}Z','#d98f1f'); s.rect(AX-58,470,116,10,'#ffe48a',r=5); s.rect(AX+10,470,48,10,'#ffc42e',r=5)
# towers of envelopes: the same colours in the same order
CT=858; EH=15; TW=176; TX=258
for sx in (-1,1):
    X=AX+sx*TX; y=CT-9; s.rect(X-TW/2-8,CT-14,TW+16,9,'#ffc42e',r=4); L=ORDER[1:]
    for j,q in enumerate(reversed(L)): flat(X+(0,3,-2,4,-3,1,-4,2,3,-2,1,-1)[j],y,TW,EH,q,(0,.6,-.5,.4,-.6,.3,.5,-.4,.6,-.3,.4,0)[j]); y-=EH
TT=CT-9-12*EH
def letter(x,y,kind,w=146,h=166,rot=0):
    with s.at(x,y,1,rot):
        s.rect(-w/2+6,-h/2+8,w,h,NIGHT,r=8,opacity=.3); s.rect(-w/2,-h/2,w,h,'#ffffff',r=8); s.path(f'M{w/2} {-h*.2}V{h/2}H{-w*.2}Z','#ece5fc')
        (heart if kind=='h' else storm)(0,-h*.2 if kind=='h' else -h*.24,1)
        for j in range(3): s.rect(-w*.34,h*.13+j*15,w*(.68,.68,.46)[j],7,'#b9a9dc',r=3.5)
def open_env(x,y,w,col,kind,lift):
    h=88
    s.path(f'M{x-w/2} {y-h+6}L{x-10} {y-h-56}Q{x} {y-h-64} {x+10} {y-h-56}L{x+w/2} {y-h+6}Z',darken(col,.3)); s.rect(x-w/2,y-h,w,h,darken(col,.42),r=6)
    letter(x,y-h-lift,kind)
    s.path(f'M{x-w/2} {y-h+2}L{x-8} {y-h+46}Q{x} {y-h+52} {x+8} {y-h+46}L{x+w/2} {y-h+2}V{y-6}a6 6 0 0 1 -6 6H{x-w/2+6}a6 6 0 0 1 -6 -6Z',col); s.path(f'M{x+w/2} {y-h+2}V{y-6}a6 6 0 0 1 -6 6H{x-w/2+6}Q{x-w/2+2} {y} {x-w/2+1} {y-3}L{x} {y-40}Z',darken(col,.12)); s.path(f'M{x-w/2+3} {y-4}L{x} {y-42}L{x+w/2-3} {y-4}',stroke=darken(col,.3),sw=3)
    s.circle(x,y-32,19,'#ffffff'); house_glyph(x,y-32,.92,darken(col,.32))
for sx in (-1,1): open_env(AX+sx*TX,TT,TW,YEL,'h' if sx<0 else 'c',14)

# ---------- Chip, the filter
CX,CY,CS=800,752,272; COL=PINK; K=CS/200
s.ellipse(CX,CT-4,150,14,NIGHT,opacity=.3)
for sx in (-1,1): s.arm(CX+sx*.44*CS,CY+.09*CS,CX+sx*.69*CS,CY-.14*CS,AX+sx*(TX-70),572,CS,COL)
s.chip(CX,CY,CS,mood='think',color=COL,arms=False,shadow=False,look=(-6,-4))
with s.at(CX,CY,K):    # a mail cap
    s.path('M-86 -92C-102 -146 -58 -160 0 -160C58 -160 102 -146 86 -92Z','#3f66f0'); s.path('M26 -158C76 -154 98 -138 86 -92H48C62 -116 52 -142 26 -158Z','#2a46bd'); s.path('M-78 -122a40 30 0 0 1 30 -26',stroke='#a9c0ff',sw=7); s.rect(-90,-112,180,19,'#ffe14d',r=6); s.path('M-90 -94Q0 -111 90 -94L98 -77Q0 -99 -98 -77Z','#10205f')
    s.circle(0,-126,20,'#ffffff'); s.rect(-12,-134,24,16,'#ff6ec7',r=2); s.path('M-12 -133L0 -124L12 -133',stroke='#a31f6f',sw=2.5)
def grip(x,y,k,sx):
    """a white glove that pinches the edge of a letter; the fingers point away from Chip"""
    with s.at(x,y,k,sx*-8,flip=sx>0):
        s.circle(4,0,17,'#ffffff'); s.path('M-2 16.5a17 17 0 0 0 22.5 -14',stroke='#d9d3ee',sw=5)
        for v in (-11,0,11): s.line(0,v,-19,v*1.05,'#cfc6ea',12.5)
        for v in (-11,0,11): s.line(0,v-.8,-18.4,v*1.05-.8,'#ffffff',10.4)
for sx in (-1,1):
    grip(AX+sx*(TX-72),566,K*.98,sx)
env(806,512,58,TEAL,-14)       # one more letter lands on the cap
# counter
s.rect(MX0,CT,MX1-MX0,MY1-CT,'#5a3fd0'); s.rect(MX0,CT-8,MX1-MX0,16,'#a68dff',r=4); s.rect(MX0,CT+8,MX1-MX0,7,'#3f2a9e'); s.rect(MX0,MY1-10,MX1-MX0,10,'#3f2a9e')
for x,y,q,r_ in ((712,848,SKY_,-8),(888,848,MAG,7),(764,842,ORANGE,10),(838,841,GREEN,-12),(800,850,VIOLET,2)): env(x,y,70,q,r_)
for x,w_ in ((AX-TX,'Harmless'),(AX,'Filter'),(AX+TX,'Hateful')):
    w=s.tag(x,908,w_,fill=CREAM,size=40,color=INK,r=10,shadow=4)

# ================================================================== roofs
def slope(x0,y0,x1,y1,col,th=32,step=26):
    """a tiled roof seen from its cut end: band along the slope with rounded tiles"""
    L=math.hypot(x1-x0,y1-y0); a=math.degrees(math.atan2(y1-y0,x1-x0)); dk,lt=darken(col,.24),lighten(col,.35)
    with s.at(x0,y0,1,a):
        s.rect(0,0,L,th,dk); n=round(L/step); w=L/n
        s.path(''.join(f'M{f1(j*w+1.5)} 4H{f1((j+1)*w-1.5)}V{th-14}a{f1(w/2-1.5)} 11 0 0 1 {f1(-(w-3))} 0Z' for j in range(n)),col); s.rect(0,0,L,7,lt,r=3)
# chimney with smoke behind the big roof
for x,y,r in ((1046,52,15),(1072,34,20),(1104,22,24)): s.circle(x,y,r,'#ffffff',opacity=.9)
s.rect(1012,74,46,100,'#ff9ac8'); s.rect(1042,74,16,100,'#d9689f'); s.path('M1012 96h46M1012 118h46M1030 74v22M1046 96v22M1024 96v22',stroke='#d9689f',sw=3); s.rect(1005,64,60,14,CREAM,r=4); s.rect(1040,64,25,14,CREAMD,r=4)
slope(388,EY+2,AX+2,AY-6,PINK); slope(AX-2,AY-6,1212,EY+2,PINKD)
slope(1178,264,GX+2,GY-6,VIO,30,24); slope(GX-2,GY-6,1594,264,VIOD,30,24)
for x,y,q in ((AX,AY+4,'#ffe14d'),(GX,GY+2,'#ffe14d')): s.circle(x,y,13,darken(q,.2)); s.circle(x-1.5,y-1.5,11.5,q)
# roof sign
for x in (90,206,322): s.line(x,206,x,238,'#3f2a9e',9)
s.rect(44+6,128+9,324,86,NIGHT,r=22,opacity=.25); s.rect(44,128,324,86,'#ffe14d',r=22); s.path('M368 150V192a22 22 0 0 1 -22 22H66Q356 206 368 150Z','#e0a92a'); s.rect(53,137,306,68,INK,r=15)
s.label(206,171,'13 groups',size=56,color='#ffe14d',weight=800)
s.prop('blackbird',344,112,44,flip=True)

# ================================================================== garden
s.rect(-2,944,1604,20,'#c9a878'); s.rect(-2,944,1604,5,'#f2dcb0'); s.rect(-2,962,1604,42,'#4fc98a'); s.rect(-2,962,1604,6,'#a8f0b0')
g=random.Random(21); x=44
while x<1560:
    if g.random()<.55: k=g.uniform(.8,1.25); s.path(f'M{x-24*k:.0f} 1002c-4 {-18*k:.0f} 6 {-26*k:.0f} {15*k:.0f} {-24*k:.0f}c4 {-12*k:.0f} {22*k:.0f} {-10*k:.0f} {24*k:.0f} 0c10 -2 {17*k:.0f} 10 {13*k:.0f} {24*k:.0f}Z',g.choice(('#2f9f78','#27906c','#38ad84')))
    x+=g.randint(44,70)
x=62; k=0
while x<1550:
    q=('#ff6ec7','#ffe14d','#ffffff','#ff8b2c','#8a6bff')[k%5]; y=g.randint(970,984); k+=1
    if not 1160<x<1250:
        s.line(x,1002,x,y+8,'#1f7f5f',4)
        if g.random()<.6: s.path(f'M{x-8.5} {y-7}l4.2 4l4.3 -6.5l4.3 6.5l4.2 -4v9.5a8.5 8.5 0 0 1 -17 0Z',q); s.path(f'M{x+3} {y-6}l1.3 2.5l4.2 -4v9.5a8.5 8.5 0 0 1 -8 8.5q4 -6 2.5 -16.500Z',darken(q,.16))
        else:
            for a in range(0,360,60): s.circle(x+6.4*cos(rad(a)),y+6.4*sin(rad(a)),4.6,q)
            s.circle(x,y,4.4,'#ff8b2c' if q!='#ff8b2c' else '#ffffff')
        s.path(f'M{x} {y+20}q-9 -2 -11 -11q10 0 11 11Z','#1f7f5f')
    x+=g.randint(26,52)
def leafy(x,y0,y1,sx,seed):
    rr=random.Random(seed); y=y0; pts=[(x,y0)]
    while y>y1: y-=26; pts.append((x+rr.uniform(-6,6),y))
    s.path('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in pts),stroke='#146b52',sw=5)
    for k,(a,b) in enumerate(pts[1:]):
        for v in (-1,1):
            if rr.random()<.9:
                q=rr.choice(('#2fae6b','#1f8f5a','#4fd08a')); r=rr.uniform(9,13)*(1-.35*k/len(pts))
                with s.at(a+v*r*.75,b+rr.uniform(-6,6),r/10,v*rr.uniform(20,60)): s.path('M0 11C-12 4 -11 -8 0 -12C11 -8 12 4 0 11Z',q); s.path('M0 11C12 4 11 -8 0 -12Z',darken(q,.2))
leafy(33,950,640,-1,3); leafy(1567,950,560,1,8)
for x,y,r,q in ((8,968,34,'#2fae6b'),(40,980,26,'#4fd08a'),(1594,962,38,'#2fae6b'),(1560,980,27,'#4fd08a')): s.circle(x,y,r,q); s.path(f'M{x-r*.6:.0f} {y-r*.25:.0f}a{r*.65:.0f} {r*.65:.0f} 0 0 1 {r*.4:.0f} {-r*.45:.0f}',stroke=lighten(q,.4),sw=5)
for x,y,q in ((14,956,PINK),(36,972,'#ffe14d'),(2,982,'#ffffff'),(1588,950,'#ffe14d'),(1566,972,PINK),(1594,980,'#ffffff')):
    for a in range(0,360,72): s.circle(x+5*cos(rad(a)),y+5*sin(rad(a)),4.4,q)
    s.circle(x,y,3.6,'#ff8b2c')
s.prop('snail',1204,972,58); env(1214,950,34,'#ffd52e',-8)
s.save('/home/user/sky-book/art/virginia-hartvigsen-1.svg')
