import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
# Attention over a list of picks, as a giant board game at night. The path runs from the first pick (guitar) to the newest (boot).
# Chip rides in the boot with a lamp that has five barrels: wide open for picks that matter now, almost shut for the rest.
# Nothing is lit past the newest square: the next pick is a hidden card.
s=Scene('uc-san-diego-mcauley-1','lime-pop',title='Which old picks light up?',
  desc='A giant board game at night, seen from above. Seven big squares lie on a curved path. Chip rides in a hiking boot on the newest square and holds up a lamp with five barrels. Wide bright beams light a tent and a canoe. Thin faint beams touch a guitar, a teddy bear and a cupcake. The next square stays dark and holds a card with a question mark.')
c=s.c; cos,sin,rad=math.cos,math.sin,math.radians; R=random.Random(7)
# object drawings for picture 1 (developed here, then pasted into the picture's own script)
DK='#150d4a'
def sm(pts,closed=True,k=1/6):
    n=len(pts); g=(lambda i:pts[i%n]) if closed else (lambda i:pts[max(0,min(n-1,i))]); d=f'M{f1(pts[0][0])} {f1(pts[0][1])}'
    for i in range(n if closed else n-1):
        a,b,e,f=g(i-1),g(i),g(i+1),g(i+2); d+=f'C{f1(b[0]+(e[0]-a[0])*k)} {f1(b[1]+(e[1]-a[1])*k)} {f1(e[0]-(f[0]-b[0])*k)} {f1(e[1]-(f[1]-b[1])*k)} {f1(e[0])} {f1(e[1])}'
    return d+('Z' if closed else '')
@contextlib.contextmanager
def inside(d):
    cp=s.clip(f'<path d="{d}"/>'); s.raw(f'<g clip-path="{cp}">'); yield; s.raw('</g>')
def extrude(d,dx,dy,col,n=8):
    """solid side of a flat shape: stacked copies"""
    i=s._id('x'); s.defs.append(f'<path id="{i}" d="{d}"/>'); s.raw(f'<g fill="{col}" stroke="{col}" stroke-width="1.5" stroke-linejoin="round">'+''.join(f'<use href="#{i}" x="{f1(dx*j/n)}" y="{f1(dy*j/n)}"/>' for j in range(n,0,-1))+'</g>')
def toner(dim): return lambda v: mix(v,DK,dim)

def guitar(x,y,k=1,dim=0,rot=14):
    q=toner(dim)
    B='M-6 0C-54 2 -78 -30 -76 -66C-74 -96 -46 -100 -44 -118C-42 -134 -62 -142 -66 -166C-68 -184 -50 -196 -34 -184C-26 -178 -22 -168 -10 -168H12C24 -168 30 -182 42 -182C56 -180 58 -164 52 -150C46 -136 40 -130 42 -116C44 -98 74 -94 76 -62C78 -26 48 -2 -6 0Z'
    with s.at(x,y,k,rot):
        s.path('M-52 -40L-96 26M40 -46L92 20',stroke=q('#3a2a4d'),sw=11)           # stand
        extrude(B,15,-6,q('#17338f'),8)
        s.path(B,q('#2f6bff'))
        with inside(B): s.path('M30 -190C40 -120 90 -110 60 -40C40 -6 0 6 -30 10H100V-190Z',q('#1f4fd0')); s.path('M-62 -72C-62 -90 -50 -98 -44 -104',stroke=q('#8fb6ff'),sw=8); s.path('M-54 -168C-52 -176 -46 -178 -42 -176',stroke=q('#8fb6ff'),sw=7)
        # pickguard, pickups, bridge
        s.path('M-32 -124C-30 -146 -22 -150 -8 -150H18C30 -150 32 -136 30 -122C28 -104 54 -88 54 -62C54 -38 30 -30 20 -44C12 -56 6 -58 -4 -58H-20C-36 -58 -34 -100 -32 -124Z',q('#fff6e0')); s.path('M30 -122C28 -104 54 -88 54 -62C54 -38 30 -30 20 -44C24 -70 10 -90 18 -150C30 -150 32 -136 30 -122Z',q('#e6d8c0'))
        for yy in (-118,-86): s.rect(-22,yy-7,40,14,q('#2b2150'),r=5); s.rect(-17,yy-3,30,4,q('#8d7fd6'),r=2)
        s.rect(-24,-56,44,14,q('#c9c3e6'),r=4); s.circle(44,-54,7,q('#ffb000')); s.circle(30,-36,7,q('#ffb000'))
        # neck and head
        s.rect(-11,-330,24,182,q('#8f4a2a'),r=3); s.rect(-11,-330,17,182,q('#c97a42'),r=3)
        for j in range(9): s.rect(-11,-170-j*17.5,24,3.4,q('#ffe9b8'))
        for j in (1,3,5,7): s.circle(-2,-161.5-j*17.5,3.2,q('#fff6e0'))
        s.path('M-14 -326C-22 -350 -24 -372 -10 -382C6 -392 28 -388 34 -374C38 -362 22 -350 17 -326Z',q('#2f6bff')); s.path('M12 -387C28 -386 32 -380 34 -374C38 -362 22 -350 17 -326H6C8 -350 18 -364 12 -387Z',q('#1f4fd0'))
        for j,(a,b) in enumerate(((-19,-342),(-21,-358),(-17,-374))): s.circle(a-6,b,6.5,q('#ffd95e')); s.line(a-2,b,a+8,b,q('#ffd95e'),4)
        for j in range(4): s.line(-8+j*5.4,-50,-7+j*4.4,-372+j*6,q('#fffdf0'),1.7)

def tent(x,y,k=1,dim=0,flip=False):
    q=toner(dim); A,B_,C_=(-70,-168),(-150,8),(4,34); E,F_=(104,-184),(168,-24)      # front apex, front feet, back apex, back foot
    P1,P2,CR,CR2='#ff4f79','#d92f61','#fff6df','#efd9b5'
    with s.at(x,y,k,0,flip):
        # roof side in stripes
        N=6
        for j in range(N):
            t0,t1=j/N,(j+1)/N; f=lambda p,r,t:(p[0]+(r[0]-p[0])*t,p[1]+(r[1]-p[1])*t)
            s.poly([f(A,E,t0),f(A,E,t1),f(C_,F_,t1),f(C_,F_,t0)],q(P2 if j%2 else CR2),q(P2 if j%2 else CR2),1)
        s.poly([(4,34),(168,-24),(171,-14),(6,45)],q('#a81d4c'))
        s.path('M96 -178L160 -26',stroke=q('#a81d4c'),sw=5,opacity=.5)
        # front
        s.poly([A,B_,C_],q(P1)); 
        s.poly([A,(-150,8),(-128,12)],q(CR)); s.poly([A,(-18,30),(4,34)],q('#d92f61'))
        O=[(-72,-128),(-112,14),(-34,27)]; s.poly(O,q('#5a1550')); s.poly([(-73,-104),(-92,17),(-54,23)],q('#ffb52e')); s.poly([(-73,-72),(-84,18),(-63,22)],q('#fff2a0'))
        s.path('M-72 -130C-78 -92 -96 -58 -124 13L-104 16C-96 -20 -82 -50 -72 -130Z',q(CR)); s.path('M-72 -130C-66 -90 -52 -40 -22 28L-44 25C-54 -10 -68 -50 -72 -130Z',q(CR2)); s.path('M-104 -30Q-98 -22 -90 -24M-54 -22Q-46 -18 -40 -24',stroke=q('#ffb000'),sw=6)
        s.path('M-70 -168L104 -184',stroke=q('#fffdf0'),sw=7)
        s.path('M-150 8L-70 -168',stroke=q('#ff9db5'),sw=6)
        s.line(-70,-166,-70,-222,q('#8a4b2a'),7); s.poly([(-68,-222),(-14,-206),(-68,-188)],q('#ffb000')); s.poly([(-68,-205),(-14,-206),(-68,-188)],q('#e08a00')); s.circle(-70,-224,6,q('#ffe28a'))

def teddy(x,y,k=1,dim=0,rot=0):
    q=toner(dim); a,b_,l,d='#e39a4a','#c07531','#ffdfa8','#9a5722'
    with s.at(x,y,k,rot):
        # ears
        for sx in (-1,1): s.circle(sx*56,-196,27,q(a if sx<0 else b_)); s.circle(sx*56,-194,15,q('#ffb3a0' if sx<0 else '#e88f86'))
        # body
        B='M-30 -118C-84 -96 -84 -8 0 -4C84 -8 84 -96 30 -118Z'; s.path(B,q(a))
        with inside(B): s.path('M24 -120C44 -70 40 -20 0 0H90V-120Z',q(b_))
        s.ellipse(-4,-54,40,42,q(l)); 
        # arms
        s.path('M-52 -104C-92 -98 -112 -72 -104 -52C-96 -38 -76 -42 -62 -62Z',q(a)); s.path('M52 -104C92 -98 112 -72 104 -52C96 -38 76 -42 62 -62Z',q(b_)); s.path('M-92 -84C-100 -76 -104 -68 -102 -60',stroke=q('#ffc67a'),sw=6)
        # legs
        s.ellipse(-52,-14,34,30,q(a)); s.ellipse(52,-14,34,30,q(b_)); s.ellipse(-55,-12,21,20,q(l)); s.ellipse(50,-12,21,20,q('#eec48a'))
        for sx,m in ((-55,1),(50,1)): s.ellipse(sx,-6,9,7,q(d)); [s.circle(sx+v,-19,3.6,q(d)) for v in (-9,0,9)]
        # head
        H='M0 -222C52 -222 78 -190 76 -156C74 -122 44 -100 0 -100C-44 -100 -74 -122 -76 -156C-78 -190 -52 -222 0 -222Z'; s.path(H,q(a))
        with inside(H): s.path('M34 -226C66 -190 60 -120 14 -96H90V-226Z',q(b_)); s.path('M-60 -176C-56 -192 -44 -204 -30 -210',stroke=q('#ffc67a'),sw=8)
        s.ellipse(-1,-134,31,24,q(l)); s.path('M-13 -147C-13 -155 11 -155 11 -147C11 -139 2 -135 -1 -135C-4 -135 -13 -139 -13 -147Z',q('#4a2314')); s.path('M-1 -136V-128M-12 -124Q-6 -118 -1 -127Q5 -118 11 -124',stroke=q('#4a2314'),sw=4.5)
        for sx in (-30,28): s.circle(sx,-162,8.5,q('#2b1330')); s.circle(sx-2.6,-165,3,q('#ffffff'))
        s.ellipse(-46,-143,10,6.5,q('#ff8f8a')); s.ellipse(44,-143,10,6.5,q('#f07f7c'))
        # bow tie
        s.path('M-3 -98C-22 -118 -44 -112 -44 -96C-44 -80 -22 -78 -3 -94Z',q('#ff4f79')); s.path('M-1 -98C18 -118 40 -112 40 -96C40 -80 18 -78 -1 -94Z',q('#c92a5c')); s.rect(-11,-106,18,20,q('#ff86a5'),r=7)

def canoe(x,y,k=1,dim=0,rot=0,paddle=True):
    q=toner(dim)
    with s.at(x,y,k,rot):
        HULL='M-214 -104C-206 -112 -194 -108 -188 -96C-170 -66 -120 -44 0 -42C120 -44 170 -66 188 -96C194 -108 206 -112 214 -104C216 -52 168 8 92 20C40 28 -40 28 -92 20C-168 8 -216 -52 -214 -104Z'
        INN='M-196 -96C-150 -98 -80 -104 0 -104C80 -104 150 -98 196 -96C172 -62 120 -40 0 -40C-120 -40 -172 -62 -196 -96Z'
        s.path(INN,q('#6b3318'))
        with inside(INN):
            s.path('M-200 -100C-130 -110 -60 -112 0 -112C60 -112 130 -110 200 -100V-92C140 -86 70 -80 0 -80C-70 -80 -140 -86 -200 -92Z',q('#dd9a52'))
            for v in range(-154,155,28): s.path(f'M{v} -108Q{v*1.04:.0f} -76 {v*.93:.0f} -40',stroke=q('#a9622f'),sw=6)
            for v,w in ((-104,22),(-6,26),(98,22)): s.poly([(v-w/2,-98),(v+w/2,-98),(v+w/2+2,-46),(v-w/2-2,-46)],q('#ffd18a')); s.poly([(v-w/2-2,-54),(v+w/2+2,-54),(v+w/2+2,-42),(v-w/2-2,-42)],q('#c98442'))
        s.path(HULL,q('#ff4646'))
        with inside(HULL):
            s.path('M-220 -40C-150 14 -70 16 0 16C70 16 150 14 220 -40V60H-220Z',q('#b81f47')); s.path('M-220 -78C-160 -26 -80 -18 0 -18C80 -18 160 -26 220 -78',stroke=q('#fff6df'),sw=15)
            s.path('M222 -120C214 -40 150 -8 40 30H230Z',q('#7a1038'),opacity=.24)
            s.path('M-196 -78C-172 -46 -136 -28 -84 -20',stroke=q('#ff9b8f'),sw=6)
        s.path('M-214 -104C-206 -112 -194 -108 -188 -96C-170 -66 -120 -44 0 -42C120 -44 170 -66 188 -96C194 -108 206 -112 214 -104',stroke=q('#ffd18a'),sw=9)
        if paddle:
            with s.at(40,-74,1,-30): s.rect(-120,-6,216,12,q('#a85a26'),r=6); s.rect(-120,-6,216,5,q('#f0b36a'),r=3); s.path('M88 -8C108 -26 160 -26 170 0C160 26 108 26 88 8Z',q('#ffb000')); s.path('M92 0H170C160 26 108 26 88 8Z',q('#df8a00')); s.rect(-130,-14,14,28,q('#ffb000'),r=6)

def cupcake(x,y,k=1,dim=0,rot=0):
    q=toner(dim)
    with s.at(x,y,k,rot):
        CUP='M-74 -92H74L54 -4C52 6 40 10 0 10C-40 10 -52 6 -54 -4Z'; s.path(CUP,q('#2b7fff'))
        with inside(CUP):
            for j in range(-3,4): s.poly([(j*24-8,-94),(j*24+5,-94),(j*18+4,12),(j*18-6,12)],q('#a9d0ff' if j<1 else '#7fb0f0'))
            s.path('M30 -94C40 -50 30 -10 14 12H90V-94Z',q('#143fa0'),opacity=.32)
        F1_='M-88 -92C-98 -124 -78 -140 -60 -140C-66 -166 -42 -182 -28 -180C-26 -204 -6 -222 10 -236C12 -220 38 -204 32 -180C52 -180 68 -164 62 -142C84 -140 98 -120 88 -92C70 -78 -70 -78 -88 -92Z'; s.path(F1_,q('#ff7ab8'))
        with inside(F1_):
            s.path('M24 -240C50 -200 40 -180 34 -178C74 -170 60 -146 50 -140C100 -130 70 -92 40 -80H110V-240Z',q('#e84a96'))
            s.path('M-60 -140C-20 -122 40 -122 62 -142',stroke=q('#d93d8c'),sw=9); s.path('M-28 -180C-6 -168 22 -168 32 -180',stroke=q('#d93d8c'),sw=8)
            s.path('M-78 -112C-76 -122 -70 -128 -62 -129M-50 -154C-48 -164 -42 -169 -36 -170M-20 -194C-16 -204 -10 -211 -4 -216',stroke=q('#ffd0e6'),sw=8)
        for i,(a,b,r) in enumerate(((-44,-112,30),(-10,-104,-40),(26,-112,60),(60,-108,10),(-24,-150,70),(14,-150,-20),(38,-156,40),(4,-192,20),(-66,-98,80),(44,-92,-30))): 
            with s.at(a,b,1,r): s.rect(-8,-3,16,6,q(('#ffe14d','#2b7fff','#ffffff','#8dff6a')[i%4]),r=3)
        s.circle(8,-240,17,q('#ff3548')); s.path('M12 -256A17 17 0 0 1 12 -224A24 24 0 0 0 12 -256Z',q('#b8142f')); s.circle(2,-246,4.5,q('#ffb0b0')); s.path('M8 -256C8 -274 20 -282 30 -284',stroke=q('#4fae3b'),sw=5)

def boot_back(x,y,k=1):
    """inside of the collar and the tongue: goes behind the rider"""
    with s.at(x,y,k):
        s.ellipse(-68,-212,122,34,'#4a2140'); s.path('M-190 -212A122 34 0 0 1 54 -212L46 -206A114 26 0 0 0 -182 -206Z','#ffcf6b')
        s.path('M20 -120C34 -176 42 -220 60 -246C74 -260 100 -250 98 -230C95 -198 104 -166 112 -120Z','#c96a2a'); s.path('M78 -253C94 -254 100 -242 98 -230C95 -198 104 -166 112 -120H88C84 -166 92 -218 78 -253Z','#8f431b'); s.path('M52 -196C56 -214 60 -226 68 -236',stroke='#f0a05a',sw=7)
def boot_front(x,y,k=1):
    with s.at(x,y,k):
        # sole
        s.path('M-196 -38H216C222 -20 220 -6 212 0H196L188 10H164L156 0H132L124 10H100L92 0H68L60 10H36L28 0H-20L-28 10H-52L-60 0H-84L-92 10H-116L-124 0H-148L-156 10H-180L-190 0C-200 -8 -200 -24 -196 -38Z','#2f1a52'); s.path('M-196 -46H214C220 -40 221 -32 219 -24H-198C-200 -32 -199 -40 -196 -46Z','#fff2cf'); s.path('M60 -46H214C220 -40 221 -32 219 -24H36Z','#e9cf9c')
        U='M-190 -212C-184 -166 -176 -120 -190 -76C-194 -62 -194 -52 -192 -42H212C214 -78 196 -104 160 -112C132 -118 112 -128 98 -152C86 -172 74 -190 54 -212C24 -170 -160 -170 -190 -212Z'
        s.path(U,s.grad('#f0993c','#d5762a'))
        with inside(U):
            s.path('M150 -120C170 -90 160 -60 120 -36H230V-130Z','#a34e1f',opacity=.55)                                     # shade under the toe
            s.path('M110 -130C96 -104 92 -70 104 -36H230V-130Z','#9c4a1e'); s.path('M110 -130C96 -104 92 -70 104 -36',stroke='#ffc67a',sw=4,dash='10 8',cap='butt')      # toe cap
            s.path('M150 -100C176 -96 190 -82 196 -66',stroke='#d98a4a',sw=9)
            s.path('M-210 -128C-150 -122 -118 -96 -112 -36H-210Z','#9c4a1e'); s.path('M-210 -128C-150 -122 -118 -96 -112 -36',stroke='#ffc67a',sw=4,dash='10 8',cap='butt')     # heel cap
            s.path('M-200 -214C-160 -170 24 -170 60 -214V-190C20 -146 -160 -146 -200 -190Z','#8a3f1a')                       # padded collar
            for v in (-140,-96,-50,-4): s.path(f'M{v} -184Q{v+3} -170 {v} -156',stroke='#6b2d14',sw=5)
            s.path('M-184 -200C-176 -160 -170 -130 -180 -90',stroke='#ffc07a',sw=8)
        s.path('M-190 -212C-160 -170 24 -170 54 -212',stroke='#ffcf6b',sw=11)
        # badge
        s.circle(-42,-96,31,'#ffd95e'); s.circle(-42,-96,25,'#1f8a4c'); s.poly([(-62,-84),(-46,-110),(-36,-94),(-31,-101),(-20,-84)],'#ffffff'); s.poly([(-46,-110),(-36,-94),(-31,-101),(-20,-84),(-40,-84)],'#cfe8dc')
        # laces
        LC='M-60 -230H40L62 -214C80 -194 96 -172 106 -152C114 -138 124 -130 136 -126V-60H-60Z'
        with inside(LC):
            for j in range(5): a,b=62+j*13-(4-j)*3,-196+j*17; s.path(f'M{a-52+j*3} {b+16}Q{a-20} {b+4} {a+30} {b-12}',stroke='#0fa3a0' if j%2 else '#2fe0cf',sw=10)
        for j in range(5): a,b=62+j*13-(4-j)*3,-196+j*17; s.circle(a-54+j*3,b+17,7.5,'#ffe9a8'); s.circle(a-54+j*3,b+17,3.5,'#8a5a1c')
        with s.at(40,-196,1,6): s.path('M0 0C-34 -34 -66 -8 -44 10C-30 20 -8 8 0 0C30 -36 66 -14 46 8C32 20 10 8 0 0M0 0C-12 24 -26 34 -34 44M0 0C8 20 14 34 24 42',stroke='#2fe0cf',sw=9); s.circle(0,0,9,'#0fa3a0')

def card(x,y,w=214,h=300,rot=-6):
    """a playing card that stands with its back to us"""
    with s.at(x,y,1,rot):
        s.rect(-w/2+11,-h-3,w,h,'#c9b06a',r=26); s.rect(-w/2,-h,w,h,'#fff6df',r=26)
        d=f'M{-w/2+13} {-h+13}h{w-26}a16 16 0 0 1 16 16v{h-58}a16 16 0 0 1 -16 16h{-(w-26)}a16 16 0 0 1 -16 -16v{-(h-58)}a16 16 0 0 1 16 -16Z'.replace(f'M{-w/2+13}',f'M{-w/2+29}').replace(f'h{w-26}',f'h{w-58}').replace(f'h{-(w-26)}',f'h{-(w-58)}')
        s.path(d,s.grad('#6a3df2','#3a1ba8'))
        with inside(d):
            st=36
            for i in range(-1,int(w/st)+2):
                for j in range(-1,int(h/st)*1+2):
                    a,b=-w/2+4+i*st+(st/2 if j%2 else 0),-h+6+j*st*.86; s.poly([(a,b-13),(a+13,b),(a,b+13),(a-13,b)],'#7c52ff' if (i+j)%2 else '#532fd0')
            s.path(f'M{w/2-60} {-h}C{w/2-20} {-h*.6} {w/2-70} {-h*.2} {-w/2+30} 0H{w/2}V{-h}Z','#1d0d5a',opacity=.32)
        s.rect(-w/2+24,-h+24,w-48,h-48,'none',r=12,stroke='#ffb000',sw=5)
        s.burst(0,-h/2,82,'#ff4f79',n=16,inner=.86); s.circle(0,-h/2,60,'#fff6df'); s.path('M42 %f A60 60 0 0 1 -34 %f A70 70 0 0 0 42 %f Z'%(-h/2-43,-h/2+49,-h/2-43),'#eadfb8')
        s.label(0,-h/2+2,'?',size=104,color='#3a1ba8',weight=900)
        for sx in (-1,1):
            for sy in (0,1): a,b=sx*(w/2-42),(-42 if sy else -h+42); s.path(f'M{a} {b-14}L{a+4} {b-4}L{a+14} {b}L{a+4} {b+4}L{a} {b+14}L{a-4} {b+4}L{a-14} {b}L{a-4} {b-4}Z','#ffe14d')
        with inside(d): s.poly([(-w/2+20,-h+4),(-w/2+70,-h+4),(-w/2-10,-h+190),(-w/2-60,-h+190)],'#ffffff',opacity=.20)
# ------------------------------------------------------------------ camera: a real perspective view of the table
PH=rad(42); F=1420; CX,CY=800,452
def P(X,Y,Z=0):
    d=F+Y*cos(PH)-Z*sin(PH); v=Y*sin(PH)+Z*cos(PH); k=F/d; return CX+X*k, CY-v*k
def G(x,y):
    """screen point back to the ground"""
    q=CY-y; Y=q*F/(F*sin(PH)-q*cos(PH)); return (x-CX)*(F+Y*cos(PH))/F, Y
def K(Y): return F/(F+Y*cos(PH))
def pl(pts,Z=0): return [P(x,y,Z) for x,y in pts]
def hull(pts):
    pts=sorted(set((round(a,2),round(b,2)) for a,b in pts))
    def half(q):
        o=[]
        for p in q:
            while len(o)>1 and (o[-1][0]-o[-2][0])*(p[1]-o[-2][1])-(o[-1][1]-o[-2][1])*(p[0]-o[-2][0])<=0: o.pop()
            o.append(p)
        return o[:-1]
    return half(pts)+half(pts[::-1])
def rsq(cx,cy,w,h,r,a=0,n=9):
    """rounded square on the ground, turned by a degrees"""
    o=[]; ca,sa=cos(rad(a)),sin(rad(a))
    for sx,sy,t0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for i in range(n+1):
            t=rad(t0+90*i/n); x=sx*(w/2-r)+r*cos(t); y=sy*(h/2-r)+r*sin(t); o.append((cx+x*ca-y*sa,cy+x*sa+y*ca))
    return o
def D(pts): return 'M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pts)+'Z'
def ring(x,y,r,Z=0,n=80): return [P(x+r*cos(2*math.pi*t/n),y+r*sin(2*math.pi*t/n),Z) for t in range(n)]
def ugrad(x1,y1,x2,y2,*st):
    """gradient along a line on the page; st = (offset, colour, opacity)"""
    i=s._id('u'); s.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}">'+''.join(f'<stop offset="{o}" stop-color="{q}" stop-opacity="{a}"/>' for o,q,a in st)+'</linearGradient>'); return f'url(#{i})'
def glow(col,o,mid=.45):
    i=s._id('g'); s.defs.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset=".5" stop-color="{col}" stop-opacity="{o*mid:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'); return f'url(#{i})'

# ------------------------------------------------------------------ places: tile centres on the screen, in the order of the picks
T=288; TH=46
SP={1:(1404,338),2:(1072,226),3:(566,222),4:(236,384),5:(276,748),6:(800,806),7:(1318,764)}
ROT={1:-15,2:-5,3:6,4:19,5:-17,6:0,7:12}
TG={k:G(*v) for k,v in SP.items()}
COL={1:'#e8464f',2:'#a8e63a',3:'#9a55f5',4:'#19c3dc',5:'#ffb000',6:'#2266ea',7:'#dd2d68'}
DTILE={1:.13,2:0,3:.22,4:0,5:.12,6:0,7:.04}; DIM={1:.22,2:0,3:.22,4:0,5:.20}
LX,LY=768,376                                                   # the lamp

# ------------------------------------------------------------------ table and board
s.rect(-2,-2,1604,1004,s.grad('#8a1a62','#d62c6c','#ff5a86'))
for k in range(-14,15): s.poly([P(k*150-34,-900),P(k*150+34,-900),P(k*150+34,1100),P(k*150-34,1100)],'#ff7aa0',opacity=.13)
for k in range(-6,8): s.poly([P(-2400,k*150-30),P(2400,k*150-30),P(2400,k*150+34),P(-2400,k*150+34)],'#ff7aa0',opacity=.13)
def pawn(x,y,h,q):
    w=h*.30; s.ellipse(x+6,y,w*1.25,w*.42,'#5a0f45',opacity=.45); s.path(f'M{x-w} {y-h*.05}C{x-w*.9} {y-h*.3} {x-w*.35} {y-h*.38} {x-w*.32} {y-h*.62}H{x+w*.32}C{x+w*.35} {y-h*.38} {x+w*.9} {y-h*.3} {x+w} {y-h*.05}A{w} {w*.34} 0 0 1 {x-w} {y-h*.05}Z',q)
    s.path(f'M{x+w*.10} {y-h*.62}H{x+w*.32}C{x+w*.35} {y-h*.38} {x+w*.9} {y-h*.3} {x+w} {y-h*.05}A{w} {w*.34} 0 0 1 {x+w*.3} {y+w*.28}C{x+w*.5} {y-h*.2} {x+w*.12} {y-h*.36} {x+w*.10} {y-h*.62}Z',darken(q,.3)); s.ellipse(x,y-h*.62,w*.55,w*.17,lighten(q,.2)); s.circle(x,y-h*.80,h*.19,q); s.path(f'M{x+h*.06} {y-h*.98}A{h*.19} {h*.19} 0 0 1 {x-h*.05} {y-h*.62}A{h*.26} {h*.26} 0 0 0 {x+h*.06} {y-h*.98}Z',darken(q,.3)); s.circle(x-h*.07,y-h*.87,h*.045,'#ffffff')
for x,y,h,q in ((806,92,80,'#c9f04e'),(752,102,86,'#2b7fff'),(864,104,86,'#ffb000')): pawn(x,y,h,q)
# plate of cookies
s.ellipse(62,92,128,78,'#5a0f45',opacity=.4); s.ellipse(56,80,126,76,'#e9f4d2'); s.ellipse(56,78,122,71,'#ffffff'); s.ellipse(56,80,96,54,'#d9ecc4')
for x,y,z in ((14,64,50),(100,58,52),(62,98,54)):
    s.ellipse(x+3,y+9,z,z*.66,'#8a4b22'); s.ellipse(x,y,z,z*.66,'#e0a05a'); s.path(f'M{x-z*.7} {y-z*.12}Q{x-z*.5} {y-z*.5} {x} {y-z*.52}',stroke='#ffd59a',sw=6)
    for a,b_ in ((-.4,-.1),(.1,-.35),(.45,.02),(-.1,.2),(.2,.36),(-.55,.2)): s.ellipse(x+a*z,y+b_*z*.9,z*.13,z*.10,'#5a2a18')
# the pile of other cards
def pile(cx,cy,w,h,rot,col):
    X,Y=G(cx,cy); o=lambda z,g=0: pl(rsq(X,Y,w-g,h-g,16,rot),z)
    s.poly([(x+10,y+12) for x,y in o(0)],'#5a0f45',opacity=.45); s.poly(hull(o(0)+o(46)),'#d8c58a')
    for z in (10,22,34): s.path(D(o(z)),stroke='#b49a5c',sw=2.5)
    s.poly(o(46),'#fff6df'); s.poly(o(46,24),col); s.path(D(o(46,46)),stroke='#ffb000',sw=4); cx2,cy2=P(X,Y,46); s.ellipse(cx2,cy2,25,17,'#ff4f79')
pile(1322,66,190,150,-14,'#5531d8')
YN=G(800,968)[1]; YF=G(800,118)[1]
def board(m,Z=0): return pl([(-905+m,YN+m),(905-m,YN+m),(870-m,YF-m),(-870+m,YF-m)],Z)
s.poly([(x+16,y+22) for x,y in board(0)],NIGHT,opacity=.35)
a,b,e,f=board(0,0); a2,b2=P(-905,YN,-26),P(905,YN,-26); s.poly([a,b,b2,a2],'#8fbf2a')
s.poly(board(0),'#c9f04e'); s.poly(board(13),'#8fcf34'); s.poly(board(20),'#c9f04e'); 
bd=board(46); s.poly(bd,'#0f5b43'); BD=D(bd)
with inside(BD):
    s.circle(LX,470,980,s.rgrad('#23a05c','#17784b','#0e5544','#0c4a45','#0c4a45'))
    # printed star around the middle of the board
    ox,oy=G(800,560)
    def star(r1,r2,n,col,off=0):
        p=[]
        for i in range(2*n): t=math.pi*i/n+off; q=r1 if i%2==0 else r2; p.append(P(ox+q*cos(t),oy+q*sin(t)))
        s.poly(p,col)
    star(335,140,8,'#1f9256',math.pi/8); star(470,120,4,'#2aa862')
    s.poly(ring(ox,oy,300),'none','#2aa862',6)
def printed(x,y,z,kind,q,q2):
    """flat ink on the board, squashed like the board itself"""
    k=K(G(x,y)[1])*z; s.raw(f'<g transform="matrix({k:.3f} 0 0 {k*.80:.3f} {x} {y})">')
    if kind=='pine':
        for a,b_,w in ((0,-34,30),(-20,-54,24),(-40,-76,18)): s.poly([(-w,a),(0,b_),(w,a)],q); s.poly([(0,b_),(w,a),(3,a)],q2)
        s.rect(-5,0,10,14,q2)
    else: s.poly([(-70,10),(-14,-70),(40,10)],q); s.poly([(-14,-70),(40,10),(6,10),(-4,-26)],q2); s.poly([(0,10),(44,-40),(86,10)],q); s.poly([(44,-40),(86,10),(56,10)],q2)
    s.raw('</g>')
with inside(BD):
    for x,y,z,kd in ((236,196,.9,'pine'),(284,176,1.0,'pine'),(330,204,.85,'pine'),(1296,176,.95,'pine'),(1342,196,.8,'pine'),(1530,476,1.0,'pine'),(1574,520,1.15,'pine'),(26,560,1.0,'pine'),(66,600,1.1,'pine'),(38,650,1.1,'pine'),(536,630,.95,'hill'),(1034,612,.95,'hill')): printed(x,y,z,kd,'#1f8f58','#157347')
def spline(ps,n=20):
    g=lambda i:ps[max(0,min(len(ps)-1,i))]; o=[]
    for i in range(len(ps)-1):
        a,b,e,f=g(i-1),g(i),g(i+1),g(i+2)
        for j in range(n):
            t=j/n; o.append(tuple(.5*((2*b[q])+(-a[q]+e[q])*t+(2*a[q]-5*b[q]+4*e[q]-f[q])*t*t+(-a[q]+3*b[q]-3*e[q]+f[q])*t**3) for q in (0,1)))
    return o+[ps[-1]]
def offs(ps,w):
    o=[]
    for i,(x,y) in enumerate(ps):
        (x0,y0),(x1,y1)=ps[max(0,i-1)],ps[min(len(ps)-1,i+1)]; m=math.hypot(x1-x0,y1-y0) or 1; o.append((x-(y1-y0)/m*w,y+(x1-x0)/m*w))
    return o
way=spline([TG[k] for k in range(1,8)]); past=way[:101]; todo=way[100:]
s.poly(pl(offs(past,86)+offs(past,-86)[::-1]),'#0c4a45'); s.poly(pl(offs(past,72)+offs(past,-72)[::-1]),'#3fbf5e'); 
for m in (60,-60): s.path('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pl(offs(past,m))),stroke='#b6f07a',sw=5)
for m in (66,-66): s.path('M'+'L'.join(f'{f1(x)} {f1(y)}' for x,y in pl(offs(todo,m))),stroke='#b6f07a',sw=6,dash='4 20')
def chev(ps,i,col,w=34,l=20):
    (x0,y0),(x1,y1)=ps[i-1],ps[i+1]; m=math.hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/m,(y1-y0)/m; x,y=ps[i]; g=lambda a,b:P(x+ux*a-uy*b,y+uy*a+ux*b)
    s.poly([g(l,0),g(-l*.4,w),g(-l*1.3,w),g(-l*.1,0),g(-l*1.3,-w),g(-l*.4,-w)],col)
for i in (10,30,50,70,90): 
    for q in (-2.2,0,2.2): chev(way,int(i+q),'#eaffb0')
for q in (-2,0,2): chev(way,int(110+q),'#ffffff')

# ------------------------------------------------------------------ chunky squares
def loc(k,u,v,Z=TH):
    """a point of square k: u to its right, v away from us"""
    ca,sa=cos(rad(ROT[k])),sin(rad(ROT[k])); x,y=TG[k]; return P(x+u*ca-v*sa,y+u*sa+v*ca,Z)
def slab(k):
    col=toner(DTILE[k])(COL[k]); x,y=TG[k]; h=TH; o=rsq(x,y,T,T,46,ROT[k]); n=len(o)
    s.poly(pl(rsq(x+(12 if x>0 else -12),y-14,T+12,T+12,46,ROT[k])),'#06302f',opacity=.55)
    for i in range(n):
        a,b=o[i],o[(i+1)%n]; nx,ny=(b[1]-a[1]),-(b[0]-a[0]); m=math.hypot(nx,ny) or 1; nx/=m; ny/=m
        if (nx*(0-a[0])+ny*(-F*cos(PH)-a[1]))>0: q=darken(col,.32+.12*nx); s.poly([P(*a,h),P(*b,h),P(*b,0),P(*a,0)],q,q,1.2)
    s.poly(pl(o,h),col)
    inn=pl(rsq(x,y,T-34,T-34,32,ROT[k]),h); s.poly(inn,lighten(col,.10))
    if k in (1,6,7):                                             # a frame that stops for the words
        f_=rsq(0,0,T-34,T-34,32,0); lo=[p for p in f_ if p[1]>-60]; lo.sort(key=lambda p:math.atan2(p[0],-p[1]-60)); cut=sorted([p for p in f_ if p[1]>-1],key=lambda p:math.atan2(p[1],p[0])); half=(T-34)/2
        s.path('M'+'L'.join(f'{f1(a)} {f1(b)}' for a,b in [loc(k,half,-58)]+[loc(k,*p) for p in cut]+[loc(k,-half,-58)]),stroke=lighten(col,.42),sw=4.5)
    else: s.path(D(inn),stroke=lighten(col,.42),sw=4.5)
    return D(pl(o,h))
TOP={}
for k in (3,1,7,6,5): TOP[k]=slab(k)

# ------------------------------------------------------------------ light: five beams, two wide and bright, three thin and faint
s.circle(LX,LY,360,glow('#fff3a0',.60,.35))
BEAM={1:(26,48,0),2:(92,190,1),3:(26,48,0),4:(100,196,1),5:(26,50,0)}; AIM={}
def beam(k):
    w,r,on=BEAM[k]; x,y=TG[k]; tx,ty=P(x,y,TH); a=math.atan2(ty-LY,tx-LX); mx,my=LX+96*cos(a),LY+96*sin(a); AIM[k]=a
    end=lambda u:[(mx-w*u*sin(a),my+w*u*cos(a)),(mx+w*u*sin(a),my-w*u*cos(a))]
    if not on: s.poly(hull(end(.5)+ring(x,y,r,TH)),ugrad(mx,my,tx,ty,(0,'#f6ffb0',.62),(1,'#e3ff9a',.32))); return
    big,core=hull(end(.5)+ring(x,y,r,TH)),hull(end(.30)+ring(x,y,r*.66,TH))
    s.poly(big,ugrad(mx,my,tx,ty,(0,'#fffab8',.98),(.6,'#fff27a',.95),(1,'#fbf27c',.93))); s.poly(core,ugrad(mx,my,tx,ty,(0,'#ffffff',.85),(1,'#fff9c0',.45)))
    TOP[k]=slab(k)
    with inside(TOP[k]):
        s.poly(big,'#fff6a0',opacity=.42); s.poly(core,'#fffde0',opacity=.45)
    if k==4:
        for j,(u,v) in enumerate(((-96,-92),(-8,-104),(82,-86),(-104,70),(96,60),(10,104))):
            p=[loc(4,u+i*13-26,v+(7 if i%2 else -7)) for i in range(5)]; s.path(sm(p,False),stroke='#0a8fae',sw=6)
for k in (1,3,5,2,4): beam(k)

# ------------------------------------------------------------------ what is on the squares
def shade(k,w,h,dx=0,dy=0,op=.3): x,y=P(*TG[k],TH); s.ellipse(x+dx,y+dy,w,h,'#1b0f3b',opacity=op)
x,y=P(*TG[3],TH); shade(3,92,20,-10,24); teddy(x,y+30,.84,DIM[3])
x,y=P(*TG[2],TH); 
with inside(TOP[2]): s.poly([(x-70,y+26),(x+4,y+58),(x+176,y+2),(x+140,y-30)],'#1b0f3b',opacity=.28)
tent(x-2,y+30,.79)
x,y=P(*TG[1],TH); shade(1,80,17,14,-12); guitar(x-6,y-8,.70,DIM[1])
x,y=P(*TG[4],TH); 
with inside(TOP[4]): s.path(f'M{x-170} {y+20}Q{x-50} {y+78} {x+130} {y+16}Q{x+40} {y} {x-20} {y+10}T{x-170} {y+20}Z','#1b0f3b',opacity=.30)
canoe(x+6,y+38,.80,0,-9)
x,y=P(*TG[5],TH); shade(5,88,22,-20,28); cupcake(x,y+30,1.02,DIM[5])
x,y=P(*TG[7],TH); shade(7,132,24,12,20)
s.poly([(x-104,y-4),(x+104,y-26),(x+116,y-8),(x-92,y+14)],'#8a4b2a'); card(x+4,y+8)                     # the holder: back half, card, front half
s.poly([(x-98,y+4),(x+110,y-18),(x+112,y+14),(x-96,y+36)],'#b8683a'); s.poly([(x-98,y+4),(x+110,y-18),(x+110,y-9),(x-98,y+13)],'#e8a467'); s.poly([(x+84,y-6),(x+110,y-9),(x+112,y+14),(x+86,y+17)],'#8a4b2a')
x,y=P(*TG[6],TH); shade(6,200,26,10,46)
bx,by,bk=x+6,y+48,.90
boot_back(bx,by,bk); CHX,CHY=bx-68*bk,by-266*bk; CS=188
s.chip(CHX,CHY,CS,pose='hold',mood='think',look=(5,2),shadow=False)
boot_front(bx,by,bk)

def spark(x,y,r,q='#ffffff'): e=r*.2; s.path(f'M{f1(x)} {f1(y-r)}L{f1(x+e)} {f1(y-e)}L{f1(x+r)} {f1(y)}L{f1(x+e)} {f1(y+e)}L{f1(x)} {f1(y+r)}L{f1(x-e)} {f1(y+e)}L{f1(x-r)} {f1(y)}L{f1(x-e)} {f1(y-e)}Z',q)
for x,y,r in ((100,276,17),(404,250,15),(60,428,12),(940,150,16),(1216,120,18),(1196,262,12),(436,318,9),(906,226,9)): spark(x,y,r,'#fffbd0')

# ------------------------------------------------------------------ the lamp with five barrels
def barrel(k,front):
    w,r,on=BEAM[k]; a=AIM[k]; b0=28 if on else 22; b1=w/2+(0 if on else 1); L0,L1=20,(98 if on else 116)
    with s.at(LX,LY,1,math.degrees(a)):
        lens='#fffbe0' if on else '#e8f79a'
        if not front: s.ellipse(L1,0,b1*.34,b1,lens)
        m,dk,hi,rim=('#ffb000','#cf7c00','#ffe28a','#ffd95e') if on else ('#7b5cf0','#4a30b8','#b9a6ff','#cfc2ff')
        s.poly([(L0,-b0),(L1,-b1),(L1,b1),(L0,b0)],m); up=-1 if cos(a)>0 else 1
        s.poly([(L0,b0*.25*-up),(L1,b1*.25*-up),(L1,b1*-up),(L0,b0*-up)],dk)
        s.poly([(L0,b0*.62*up),(L1,b1*.62*up),(L1,b1*.8*up),(L0,b0*.8*up)],hi)
        s.line(L1,-b1,L1,b1,rim,11 if on else 9)
        if front: s.ellipse(L1,0,b1*.34,b1,lens)
for k in (2,4,1,3): barrel(k,False)
barrel(5,True)
BY=s.hands(CHX,CHY,CS,'hold')[0][1]; s.poly([(LX-30,BY-4),(LX+30,BY-4),(LX+20,LY+40),(LX-20,LY+40)],'#8a4b00'); s.rect(CHX-116,BY-10,232,20,'#2b2150',r=10); s.rect(CHX-106,BY-7,212,6,'#6a54b0',r=3)
s.circle(LX+4,LY+6,56,'#8a4b00'); s.circle(LX,LY,56,'#ffb000'); s.path(f'M{LX+40} {LY-40}A56 56 0 0 1 {LX-30} {LY+47}A70 70 0 0 0 {LX+40} {LY-40}Z','#cf7c00'); s.circle(LX,LY,40,s.rgrad('#ffffff','#fff7b0','#ffe14d')); s.path(f'M{LX-26} {LY-8}A28 28 0 0 1 {LX-6} {LY-27}',stroke='#ffffff',sw=7)
s.path(f'M{LX-16} {LY-54}a16 16 0 0 1 32 0',stroke='#8a4b00',sw=9)
for h in s.hands(CHX,CHY,CS,'hold'): s.glove(*h,CS)

# ------------------------------------------------------------------ words, painted on the squares and on the light
def painted(k,u,v,t,size,col,tall=12):
    (x0,y0),(x1,y1),(x2,y2)=loc(k,u,v),loc(k,u+10,v),loc(k,u,v+tall)                                      # tall letters, like words painted on a road
    s.raw(f'<g transform="matrix({(x1-x0)/10:.4f} {(y1-y0)/10:.4f} {-(x2-x0)/10:.4f} {-(y2-y0)/10:.4f} {x0:.1f} {y0:.1f})">'); s.label(0,0,t,size=size,color=col,weight=800); s.raw('</g>')
painted(6,0,-101,'Newest pick',42,'#ffffff'); painted(7,0,-101,'Next pick?',45,'#ffffff'); painted(1,3,-101,'First pick',43,'#ffffff',16)
with s.at(LX+243*cos(AIM[4]),LY+243*sin(AIM[4])+3,1,math.degrees(AIM[4])-180): s.label(0,0,'Counts a lot',size=45,color='#3a2a00',weight=800)
with s.at(LX+300*cos(AIM[1])-58*sin(AIM[1]),LY+300*sin(AIM[1])+58*cos(AIM[1]),1,math.degrees(AIM[1])): s.label(0,0,'Counts a little',size=38,color='#eaffb0',halo='#0f4f42')
s.save('/home/user/sky-book/art/uc-san-diego-mcauley-1.svg')
