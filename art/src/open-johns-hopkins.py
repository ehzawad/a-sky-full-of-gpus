import sys; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
u = uni('johns-hopkins')
s = Scene('open-johns-hopkins', u.palette, w=1700, h=2200, title='Johns Hopkins University under its GPU sky',
          desc='A fall evening in Baltimore: the white clock tower of Gilman Hall rises above the lawn, and below it in rocky Stony Run Chip holds up a jar of stream water while a great blue heron opens its wings on a fallen log.')
# top edge of the landscape, measured from a render: sycamore, far woods, clock tower, far woods, beech
SKY = [(0,976),(270,976),(300,1016),(400,1044),(436,1044),(442,1104),(500,1124),(518,1142),(536,1160),(544,1216),(906,1216),(908,1050),(950,1050),(952,962),(968,962),(970,893),
       (1026,893),(1028,950),(1052,950),(1054,1050),(1092,1050),(1094,1212),(1392,1212),(1396,1192),(1418,1178),(1432,1178),(1436,1120),(1456,1088),(1496,1080),(1512,1066),(1608,1066),(1614,1032),(1700,1032)]
edge = [(0,0,1700,15),(0,0,15,1400),(1685,0,15,1400),(50,24,text_w(str(u.rank),330,900)+78,410)]      # no star cut by the page edge or inside the big numeral
s.opener(u.rank, u.name, u.counts, skyline=SKY, sky=['#06164a','#0a3a86','#1b86c6'], avoid=edge)

def rp(segs,nd=1):
    """Path data from absolute segments [('M',x,y),('C',...),('Q',...),('L',x,y),'Z'], written relative and rounded so files stay small."""
    X=Y=0; o=''; r=(lambda v:round(v,nd)) if nd else round
    def num(v):
        q=f'{v:.{nd}f}'.rstrip('0').rstrip('.') if nd else str(v); return '0' if q in ('-0','') else q
    for g in segs:
        if g=='Z': o+='z'; continue
        V=[r(v) for v in g[1:]]
        if g[0]=='M': W=[num(v) for v in V]; o+='M'
        else: W=[num(v-(Y if i%2 else X)) for i,v in enumerate(V)]; o+=g[0].lower()
        o+=''.join(('' if i==0 or w[0]=='-' else ' ')+w for i,w in enumerate(W)); X,Y=V[-2],V[-1]
    return o

def sm(P,close=True,k=.1667,nd=1):
    """Smooth curve through points."""
    n=len(P); S=[('M',*P[0])]
    for i in range(n if close else n-1):
        g=lambda j: P[j%n] if close else P[max(0,min(n-1,j))]
        (ax,ay),(bx,by),(cx,cy),(ex,ey)=g(i-1),g(i),g(i+1),g(i+2)
        S.append(('C',bx+(cx-ax)*k,by+(cy-ay)*k,cx-(ex-bx)*k,cy-(ey-by)*k,cx,cy))
    return rp(S+(['Z'] if close else []),nd)

def spline(P,n=8):
    """Sampled Catmull-Rom points through P (open)."""
    out=[]
    for i in range(len(P)-1):
        g=lambda j: P[max(0,min(len(P)-1,j))]
        a,b,c,e=g(i-1),g(i),g(i+1),g(i+2)
        for q in range(n):
            t=q/n; f=lambda u:.5*(2*b[u]+(c[u]-a[u])*t+(2*a[u]-5*b[u]+4*c[u]-e[u])*t*t+(3*b[u]-a[u]-3*c[u]+e[u])*t**3)
            out.append((f(0),f(1)))
    return out+[P[-1]]

def taper(P,W,n=6):
    """Outline of a limb through points P with widths W (same length)."""
    Q=spline(P,n); m=len(Q)-1; L=[];Rr=[]
    for i,(x,y) in enumerate(Q):
        (x0,y0),(x1,y1)=Q[max(0,i-1)],Q[min(m,i+1)]; h=math.hypot(x1-x0,y1-y0) or 1; nx,ny=-(y1-y0)/h,(x1-x0)/h
        t=i/m*(len(W)-1); j=min(len(W)-2,int(t)); w=(W[j]+(W[j+1]-W[j])*(t-j))/2
        L.append((x+nx*w,y+ny*w)); Rr.append((x-nx*w,y-ny*w))
    return L+Rr[::-1]

def bone(s,P,W,col,r=True):
    """A leg with crisp joints: straight segments, round knees."""
    for (a,b),(w0,w1) in zip(zip(P,P[1:]),zip(W,W[1:])):
        h=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; nx,ny=-(b[1]-a[1])/h,(b[0]-a[0])/h
        s.poly([(a[0]+nx*w0/2,a[1]+ny*w0/2),(b[0]+nx*w1/2,b[1]+ny*w1/2),(b[0]-nx*w1/2,b[1]-ny*w1/2),(a[0]-nx*w0/2,a[1]-ny*w0/2)],col)
    if r:
        for (x,y),w in zip(P[1:-1],W[1:-1]): s.circle(x,y,w/2,col)

def feather(bx,by,ex,ey,w):
    L=math.hypot(ex-bx,ey-by) or 1; dx,dy=(ex-bx)/L,(ey-by)/L; nx,ny=-dy,dx
    p=lambda t,v:(bx+dx*L*t+nx*w*v,by+dy*L*t+ny*w*v)
    return rp([('M',*p(0,.3)),('Q',*p(.5,.62),*p(.86,.5)),('Q',*p(1,.42),*p(1,0)),('Q',*p(.97,-.5),*p(.8,-.52)),('Q',*p(.45,-.6),*p(0,-.3)),'Z'])

def heron(s,x,y,k,flip=False):
    """Great blue heron on both feet at x,y, wings open, bill to the left."""
    navy,slate,mid,lt,pale='#17356f','#2c5a9e','#5f93d6','#a9cdf5','#e4f1ff'
    with s.at(x,y,k,0,flip):
        def wing(S,Wr,T,B,m):          # shoulder, wrist, tip, trailing edge at the body; m = side
            ln=lambda a,b,t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
            # primaries fan out from the wrist, secondaries hang from the arm
            Mt=(Wr[0]+m*22,Wr[1]+178)
            prim=[]; sec=[]
            for i in range(9):
                t=i/8; q=((1-t)**2*T[0]+2*t*(1-t)*(T[0]-m*18)+t*t*Mt[0], (1-t)**2*T[1]+2*t*(1-t)*(T[1]+96)+t*t*Mt[1])
                b=(Wr[0]+m*(26-20*t),Wr[1]+14+t*18); prim.append((b,q))
            for i in range(7):
                t=i/6; q=((1-t)**2*Mt[0]+2*t*(1-t)*((Mt[0]+B[0])/2-m*4)+t*t*B[0]-m*5,(1-t)**2*Mt[1]+2*t*(1-t)*(max(Mt[1],B[1])+4)+t*t*B[1]+(5 if i%2 else -3)); b=ln((Wr[0]-m*8,Wr[1]+18),(S[0],S[1]+16),t); sec.append((b,q))
            arm=[(S[0]+(Wr[0]-S[0])*.45,S[1]+(Wr[1]-S[1])*.72),Wr]
            for (b,q) in prim: s.path(feather(*b,*q,34),navy); s.line(b[0]+(q[0]-b[0])*.3,b[1]+(q[1]-b[1])*.3,b[0]+(q[0]-b[0])*.9,b[1]+(q[1]-b[1])*.9,'#4a7cc4',2.6)
            for (b,q) in sec: s.path(feather(*b,*q,25),slate); s.path(f'M{f1(q[0]-9)} {f1(q[1]-7)}q9 11 18 0',stroke='#6fa0e2',sw=2.4); s.line(b[0]+(q[0]-b[0])*.35,b[1]+(q[1]-b[1])*.35,b[0]+(q[0]-b[0])*.9,b[1]+(q[1]-b[1])*.9,'#6fa0e2',2.4)
            for frac,col,w,ed in ((.60,mid,34,'#8fb9ee'),(.36,lt,30,'#cfe5ff')):
                for (b,q) in prim+sec[1:]:
                    e=ln(b,q,frac if (b,q) in sec else frac*.86); s.path(feather(*b,*e,w),col)
                    g=ln(b,e,.97); s.path(f'M{f1(g[0]-6)} {f1(g[1]-1)}q6 5 12 0',stroke=ed,sw=3)
            s.path(sm([(S[0]-m*10,S[1]+8),(arm[0][0],arm[0][1]-6),(Wr[0],Wr[1]-4),(Wr[0]+m*62,Wr[1]+22),(Wr[0]+m*52,Wr[1]+50),(Wr[0]+m*14,Wr[1]+62),(Wr[0]-m*14,Wr[1]+64),(Wr[0]-m*50,Wr[1]+74),(S[0]+m*26,S[1]+46),(S[0]-m*4,S[1]+44)]),lt)
            # leading edge
            s.path(sm(taper([(S[0]-m*6,S[1]+8),arm[0],Wr,(Wr[0]+(T[0]-Wr[0])*.42,Wr[1]+(T[1]-Wr[1])*.22),(T[0]-m*26,T[1]-6)],[40,34,34,22,5],5)),lt)
            s.path(sm([(S[0]+(Wr[0]-S[0])*.30,S[1]+(Wr[1]-S[1])*.58-10),(S[0]+(Wr[0]-S[0])*.62,S[1]+(Wr[1]-S[1])*.9-11),(Wr[0]+m*4,Wr[1]-13),(Wr[0]+(T[0]-Wr[0])*.34,Wr[1]+(T[1]-Wr[1])*.14-8)],False),stroke='#ffffff',sw=6)
        # legs behind the body
        for lx,kx,fx in ((-17,-24,-20),(18,26,20)):
            s.path(f'M{lx} -116L{kx} -60L{fx} -4',stroke='#b9772a',sw=11); s.path(f'M{lx-2} -116L{kx-2} -60L{fx-2} -4',stroke='#ffc04d',sw=6); s.circle(kx,-60,7,'#e79a35')
            for a,b in ((-26,5),(-12,10),(16,8)): s.path(f'M{fx} -4Q{fx+a*.5} {-6} {fx+a} {b}',stroke='#ffc04d',sw=6)
        wing((-26,-226),(-150,-322),(-352,-226),(-34,-138),-1)
        wing((26,-226),(158,-306),(346,-190),(34,-138),1)
        # tail, body, rusty thighs
        s.path('M-26 -160L-40 -92Q-20 -78 0 -84Q22 -78 40 -92L26 -160Z',navy); s.path('M-13 -150L-15 -90M4 -150V-90M18 -150L24 -92',stroke='#4a7cc4',sw=3)
        s.path('M-30 -146Q-30 -112 -17 -100Q-4 -112 -4 -146ZM4 -146Q4 -112 18 -100Q32 -112 32 -146Z','#d9694a')
        s.path('M-46 -226C-58 -186 -36 -140 0 -126C38 -140 58 -186 46 -226C30 -256 -30 -256 -46 -226Z',mid); s.path('M46 -226C58 -186 38 -140 0 -126C26 -160 34 -200 22 -246C34 -242 42 -236 46 -226Z',slate)
        # neck in an S, chest plumes, dark throat dashes
        N=[(2,-196),(24,-262),(17,-318),(-8,-352),(-6,-398)]
        s.path(sm(taper(N,[60,42,30,25,24],7)),lt); s.path(sm(taper([(a+7,b) for a,b in N],[26,18,13,10,9],7)),mid)
        for a,b,c,d,q in ((-24,-222,-31,-160,pale),(25,-222,33,-160,'#cfe3fb'),(-14,-216,-19,-138,'#ffffff'),(15,-216,21,-138,pale),(-4,-212,-6,-122,pale),(6,-212,8,-126,'#ffffff')): s.path(rp([('M',a,b-22),('Q',a-11,(b+d)/2-6,c,d),('Q',a+11,(b+d)/2-6,a,b-22),'Z']),q)
        for a,b in ((14,-280),(8,-300),(-2,-322),(-13,-340),(-15,-360),(4,-262),(-4,-244)): s.path(f'M{a} {b}q-5 7 -4 13',stroke=navy,sw=5)
        # head: white face, navy eyebrow running into two plumes, dagger bill
        s.path('M12 -416Q54 -414 84 -384Q46 -398 8 -400Z',navy); s.path('M10 -410Q48 -398 66 -364Q34 -392 6 -396Z',navy)
        s.path('M-52 -405L-172 -380L-50 -388Z','#ff9d1f'); s.path('M-50 -396L-172 -380L-46 -386Z','#ffd257')
        s.path('M16 -398C12 -382 -20 -376 -48 -385C-62 -390 -62 -404 -50 -410C-34 -424 -2 -428 12 -416C18 -410 18 -404 16 -398Z','#ffffff'); s.path('M16 -398C12 -382 -20 -376 -44 -384C-20 -386 2 -390 16 -404Z','#cfdcf2')
        s.path('M-40 -412C-24 -426 0 -428 14 -416C18 -410 16 -402 12 -400C2 -410 -18 -414 -40 -412Z',navy)
        s.circle(-32,-401,8,'#ffe066'); s.circle(-33,-401,4.4,NIGHT); s.circle(-35,-403,1.6,'#ffffff')

def deer(s,x,y,k,flip=False):
    """White-tailed buck stepping to the right; x,y = ground between the feet."""
    c,d,l,w,h='#d08a55','#99583f','#efb880','#fff3df','#3a2140'
    def hoof(q): s.path(f'M{q[0]-6} {q[1]-9}h12l6 10h-21Z',h)
    with s.at(x,y,k,0,flip):
        for P in ([(-58,-104),(-40,-62),(-58,-40),(-50,0)],[(58,-100),(66,-54),(84,-30),(72,-10)]): bone(s,P,[34,14,10,9] if P[0][0]<0 else [24,13,9,9],d); hoof(P[-1])
        s.path('M-84 -140C-108 -146 -118 -170 -106 -194C-94 -186 -82 -164 -76 -146Z',w); s.path('M-84 -142C-100 -150 -108 -166 -105 -184C-96 -172 -86 -158 -78 -148Z',c)
        s.path(sm([(-88,-132),(-66,-158),(-18,-152),(32,-156),(58,-178),(76,-214),(100,-224),(108,-198),(98,-158),(84,-118),(56,-94),(6,-90),(-38,-88),(-72,-92)]),c)
        s.path(sm([(-60,-93),(-38,-89),(8,-91),(52,-95),(62,-102),(48,-108),(0,-104),(-48,-104)]),d)
        s.path('M94 -200C106 -184 102 -150 84 -120C78 -142 80 -176 94 -200Z',w); s.path('M-54 -148C-28 -144 8 -144 32 -150',stroke=l,sw=8)
        s.path(sm([(-90,-132),(-62,-146),(-36,-122),(-38,-88),(-52,-64),(-66,-66),(-82,-92)]),c)
        for P in ([(-60,-90),(-54,-70),(-80,-44),(-74,0)],[(62,-124),(58,-56),(56,-14),(56,0)]): bone(s,P,[36,20,12,10] if P[0][0]<0 else [38,16,11,10],c); hoof(P[-1])
        s.path('M-50 -120Q-38 -96 -50 -74',stroke=d,sw=4)
        s.path('M80 -224C60 -240 48 -236 42 -226C52 -212 70 -210 84 -214Z',c); s.path('M76 -223C64 -232 55 -231 49 -226C57 -218 70 -216 80 -218Z','#f7b9a0')
        s.path(sm([(80,-208),(84,-232),(104,-240),(122,-228),(144,-212),(151,-201),(143,-192),(120,-190),(98,-190)]),c)
        s.path('M120 -193C132 -190 144 -190 149 -198C144 -206 134 -206 122 -204Z',w); s.path('M143 -212q10 2 9 11q-6 4 -11 -2Z',h); s.ellipse(108,-219,6,7,'#2a1430'); s.circle(106,-221,2.2,'#ffffff')
        for ox,cc,dy in ((14,'#d9b27c',-2),(0,'#ffe9bd',0)):
            s.path(f'M{90+ox} {-238+dy}C{74+ox} {-256+dy} {66+ox} {-282+dy} {88+ox} {-306+dy}Q{100+ox} {-316+dy} {118+ox} {-312+dy}M{76+ox} {-262+dy}Q{64+ox} {-270+dy} {60+ox} {-290+dy}M{76+ox} {-284+dy}Q{68+ox} {-300+dy} {74+ox} {-322+dy}M{92+ox} {-308+dy}Q{94+ox} {-324+dy} {102+ox} {-334+dy}',stroke=cc,sw=8)

def fox(s,x,y,k,flip=False):
    """Red fox trotting to the right; x,y = ground under the body."""
    c,d,l,w,b='#ff7d3b','#d4502c','#ffb070','#fff4e4','#3a1f45'
    with s.at(x,y,k,0,flip):
        s.ellipse(0,3,118,10,NIGHT,opacity=.3)
        for P,W in (([(-52,-70),(-34,-40),(-52,-22),(-40,-2)],[26,13,9,9]),([(48,-68),(66,-40),(84,-26),(92,-10)],[22,12,9,8])): bone(s,P,W,b)
        s.path(sm([(-62,-88),(-104,-84),(-150,-66),(-198,-64),(-212,-50),(-178,-34),(-128,-34),(-84,-54)]),c); s.path(sm([(-198,-64),(-212,-50),(-178,-34),(-160,-34),(-168,-46),(-160,-64)]),w); s.path('M-84 -56C-110 -38 -140 -32 -166 -35C-140 -48 -112 -54 -84 -68Z',d); s.path('M-160 -60C-138 -66 -118 -76 -92 -80',stroke=l,sw=6)
        s.path(sm([(-88,-88),(-60,-100),(-34,-84),(-42,-56),(-56,-46),(-74,-62)]),c); s.path(sm([(-76,-84),(-52,-108),(-4,-104),(44,-110),(74,-128),(94,-114),(84,-82),(58,-58),(2,-58),(-50,-54),(-76,-64)]),c); s.path(sm([(-56,-60),(-46,-56),(2,-59),(48,-60),(56,-68),(30,-73),(-30,-71)]),d); s.path('M-48 -99C-22 -98 12 -95 42 -101',stroke=l,sw=8)
        for P,W,q in (([(-60,-80),(-52,-46),(-82,-26),(-80,-2)],[44,16,11,10],0),([(56,-80),(52,-42),(46,-20),(50,-2)],[36,15,11,10],0)): m=(P[1][0]+(P[2][0]-P[1][0])*.4,P[1][1]+(P[2][1]-P[1][1])*.4); bone(s,[m]+P[2:],[W[1]*.8]+W[2:],b); bone(s,[P[0],P[1],m],[W[0],W[1],W[1]*.86],c); s.circle(*m,W[1]*.43,c)
        for q in ((-80,-2),(50,-2),(-40,-2),(94,-8)): s.ellipse(q[0]+6,q[1]-2,10,5.5,b)
        s.path('M74 -148L70 -192L100 -164Z',b); s.path('M82 -150L75 -185L102 -160Z',c); s.path('M104 -154L114 -198L132 -158Z',c); s.path('M109 -158L115 -187L125 -160Z',b)
        s.path(sm([(74,-122),(76,-150),(98,-166),(126,-160),(144,-138),(172,-124),(170,-115),(140,-112),(108,-104),(84,-106)]),c); s.path('M86 -152Q98 -162 116 -159',stroke=l,sw=5)
        s.path('M172 -124C160 -120 146 -126 134 -134C124 -122 104 -118 82 -116C92 -100 112 -102 140 -111L170 -115Z',w); s.path('M84 -114C94 -96 92 -82 80 -70C68 -84 66 -98 70 -114Z',w)
        s.circle(172,-120,6,b); s.ellipse(124,-141,5.5,7,b); s.circle(122,-143,2,'#ffffff')

def cardinal(s,x,y,k,flip=False):
    """Perched cardinal facing right; x,y = its feet."""
    c,d,l='#f0304a','#a9172f','#ff8a90'
    with s.at(x,y,k,0,flip):
        s.path('M-24 -34L-58 34Q-52 42 -42 40L-4 -14Z',d); s.path('M-18 -30L-48 40L-42 40L-4 -14Z',c)
        s.path('M4 -10V5M15 -12V5',stroke='#7a4a3a',sw=5)
        s.path(sm([(-32,-30),(-22,-62),(4,-84),(30,-76),(35,-50),(25,-20),(2,-5),(-18,-12)]),c); s.path(sm([(-31,-34),(-18,-54),(4,-50),(9,-30),(-6,-12),(-32,8)]),d); s.path('M-20 -38Q-6 -32 -2 -19M-26 -26Q-14 -20 -12 -9',stroke=c,sw=4)
        s.path('M-6 -76C-8 -96 -12 -110 -18 -126C0 -120 14 -112 24 -102L32 -84Z',c); s.path(sm([(-8,-78),(2,-102),(24,-104),(38,-88),(32,-70),(10,-66)]),c); s.path('M-10 -114L-2 -94',stroke=l,sw=5)
        s.path('M30 -96Q42 -94 42 -82Q38 -70 26 -72Q22 -84 30 -96Z',NIGHT); s.path('M36 -93L62 -82L36 -73Q32 -83 36 -93Z','#ff9d1f'); s.path('M36 -82L62 -82L36 -73Z','#e07a12'); s.circle(20,-90,5,NIGHT); s.circle(18.5,-91.5,1.8,'#ffffff')

def wren(s,x,y,k,flip=False):
    """Carolina wren singing to the right, tail cocked; x,y = its feet."""
    c,d,l='#cd7840','#86452f','#ffe2ac'
    with s.at(x,y+4,k,0,flip):
        s.path('M4 -10V-3M14 -10V-3',stroke='#8a5a3a',sw=5)
        s.path('M-26 -30L-60 -80Q-54 -90 -44 -88L-10 -42Z',d); s.path('M-20 -34L-51 -86L-44 -88L-10 -42Z',c); s.path('M-48 -72l10 -5M-41 -60l10 -5M-34 -49l10 -5',stroke=d,sw=4)
        s.path(sm([(-34,-34),(-18,-58),(8,-72),(34,-60),(38,-36),(22,-12),(-4,-4),(-26,-14)]),c); s.path(sm([(38,-40),(30,-14),(0,-4),(-20,-10),(8,-22),(22,-44)]),l)
        s.path(sm([(-30,-32),(-12,-46),(8,-40),(8,-24),(-10,-16),(-34,-16)]),d); s.path('M-22 -32l8 14M-10 -36l8 16',stroke=c,sw=4)
        s.path(sm([(2,-66),(10,-90),(32,-96),(48,-82),(42,-62),(22,-54)]),c); s.path('M8 -82Q28 -93 46 -83',stroke='#ffffff',sw=6); s.path('M46 -85Q64 -95 78 -92Q64 -84 48 -76Z','#5a3a3a'); s.path('M48 -76Q62 -74 70 -64Q56 -62 46 -68Z','#5a3a3a'); s.path('M20 -56Q34 -56 42 -66Q34 -48 24 -42Z','#ffffff'); s.circle(32,-77,5,NIGHT); s.circle(30.5,-78.5,1.8,'#ffffff')

BR,BRd,BRl='#d5553f','#a43a3d','#ee7a5c'          # brick
W0,W1,W2='#fffaf0','#cbd9f1','#93a9d6'             # painted trim: lit, shade, deep shade
RF,RFl,RFd='#6f8bc6','#9db5e6','#4c66a4'            # slate roof
CU,CUl,CUd='#43c3ab','#a5f3da','#23898b'           # copper dome
LIT,GLS='#ffe08a','#2b4f92'

def gilman(s,x,y,k):
    """Gilman Hall seen from the quad; x = clock tower axis, y = foot of the steps. Measured from a photo: 1440 wide, 1265 tall."""
    rnd=random.Random(5)
    with s.at(x,y,k):
        # roof with hipped ends, slate courses, chimneys
        for cx,w,top,h in ((-268,30,-590,60),(262,30,-588,60)): s.rect(cx-w/2,top,w,h,BRd); s.rect(cx-w/2-4,top-7,w+8,10,W1)
        s.rect(700,-612,44,240,BR); s.rect(724,-612,20,240,BRd); s.rect(694,-624,56,14,W0)
        s.poly([(-516,-542),(516,-542),(734,-392),(-734,-392)],RF); s.poly([(516,-542),(734,-392),(430,-392)],RFd); s.poly([(-516,-542),(-734,-392),(-660,-392),(-486,-542)],RFl)
        s.rect(-518,-548,1036,9,RFl)
        s.path(''.join(f'M{f1(-516-(q+1)*36)} {f1(-542+(q+1)*25)}H{f1(516+(q+1)*36)}' for q in range(5)),stroke=RFd,sw=2.6,opacity=.55)
        # brick wings, stone base, belt course, white cornice
        s.rect(-712,-372,1424,372,BR); s.rect(560,-372,152,372,BRd); s.rect(-712,-372,1424,26,BRd,opacity=.6)
        d=''.join(f'M{f1(rnd.uniform(-700,540))} {f1(-338+q*11.5)}h{f1(rnd.uniform(14,34))}' for q in range(26) for _ in range(5)); s.path(d,stroke=BRl,sw=3.4,cap='butt',opacity=.75)
        s.rect(-716,-46,1432,46,W1); s.rect(-716,-50,1432,12,W0); s.rect(-712,-258,1424,8,W1)
        s.rect(-734,-398,1468,30,W1); s.rect(-740,-404,1480,14,W0); s.path(''.join(f'M{q} -386v12' for q in range(-722,724,17)),stroke=W2,sw=6,cap='butt')
        # two rows of white framed windows
        for sx in (-1,1):
            for j,cx in enumerate((230,346,462,578,672)):
                X=sx*cx
                for yt,hh in ((-350,88),(-196,108)):
                    lit=(j*3+(yt<-300)*2+(sx>0))%4!=0; q=LIT if lit else GLS; w=56 if cx<600 else 40
                    s.rect(X-w/2-7,yt-6,w+14,hh+16,W0 if X<560 else W1); s.rect(X-w/2,yt,w,hh,q); s.path(f'M{X} {yt}v{hh}M{X-w/2} {yt+hh/3:.0f}h{w}M{X-w/2} {yt+hh*2/3:.0f}h{w}',stroke=W0 if X<560 else W1,sw=4.5,cap='butt'); s.rect(X-w/2-10,yt+hh+6,w+20,8,W1)
                    s.poly([(X-9,yt-20),(X+9,yt-20),(X+6,yt-4),(X-6,yt-4)],W0 if X<560 else W1)
        # arched dormers
        for cx in (-574,-402,-232,232,402,574):
            s.path(f'M{cx-26} -398V-436a26 26 0 0 1 52 0V-398Z',W0); s.path(f'M{cx+6} -461a26 26 0 0 1 20 25V-398h-10Z',W1); s.path(f'M{cx-16} -400V-434a16 16 0 0 1 32 0V-400Z',LIT if cx not in (-402,574) else GLS); s.path(f'M{cx} -450v50M{cx-16} -426h32',stroke=W0,sw=4)
        # ---- tower, from the brick stage up
        def post(px,py,h=34): s.rect(px-8,py-h,16,h,W0); s.rect(px+2,py-h,6,h,W1); s.path(f'M{px-7} {py-h}q0 -12 7 -18q7 6 7 18Z',W0); s.circle(px,py-h-20,4,W1)
        def rail(x0,x1,y0,h,n):
            s.rect(x0,y0-h,x1-x0,7,W0); s.rect(x0,y0-7,x1-x0,7,W0); st=(x1-x0)/n; s.path(''.join(f'M{f1(x0+st*(q+.5))} {f1(y0-h+7)}v{f1(h-14)}' for q in range(n)),stroke=W0,sw=st*.5,cap='butt')
        s.rect(-140,-642,280,250,BR); s.rect(66,-642,74,250,BRd); d=''.join(f'M{f1(rnd.uniform(-134,30))} {f1(-616+q*12)}h{f1(rnd.uniform(14,30))}' for q in range(13) for _ in range(2)); s.path(d,stroke=BRl,sw=3.4,cap='butt',opacity=.75)
        s.rect(-34,-612,68,110,W0); s.rect(18,-612,16,110,W1); s.rect(-24,-602,48,92,LIT); s.path('M0 -602v92M-24 -571h48M-24 -541h48',stroke=W0,sw=5,cap='butt'); s.poly([(-9,-628),(9,-628),(6,-610),(-6,-610)],W0)
        s.poly([(-150,-636),(150,-636),(160,-664),(-160,-664)],W1); s.rect(-166,-674,332,13,W0); s.path(''.join(f'M{q} -652v14' for q in range(-140,146,16)),stroke=W2,sw=6,cap='butt')
        # clock stage behind its balustrade
        s.rect(-101,-884,202,212,W0); s.rect(44,-884,57,212,W1); s.rect(-101,-884,22,212,W1); s.rect(-97,-884,14,212,W0); s.rect(79,-884,8,212,W2)
        s.circle(4,-812,56,W2,opacity=.55); s.circle(0,-816,56,W0); s.circle(0,-816,48,CUd); s.circle(0,-816,41,'#fff3c9')
        s.path(''.join(f'M{f1(33*math.sin(a))} {f1(-816-33*math.cos(a))}L{f1(38*math.sin(a))} {f1(-816-38*math.cos(a))}' for a in [math.pi*q/6 for q in range(12)]),stroke=NIGHT,sw=4)
        s.path('M0 -816L-16 -800M0 -816L10 -845',stroke=NIGHT,sw=7); s.circle(0,-816,5,NIGHT)
        s.rect(-48,-748,96,9,W1); s.rect(44,-748,4,9,W2)
        s.rect(-101,-722,202,50,W1); s.rect(44,-722,57,50,W2)
        rail(-140,140,-674,46,17); [post(q,-674,50) for q in (-136,136)]
        s.poly([(-104,-884),(104,-884),(114,-906),(-114,-906)],W1); s.rect(-120,-914,240,11,W0)
        # stepped base of the belfry behind the upper balustrade
        s.rect(-72,-972,144,60,W0); s.rect(26,-972,46,60,W1); s.rect(-72,-950,144,38,W1); s.rect(26,-950,46,38,W2); s.rect(-72,-972,144,10,W1); s.rect(-78,-978,156,9,W0); s.rect(-64,-1000,128,23,W0); s.rect(24,-1000,40,23,W1); s.rect(-64,-1000,128,7,W2); s.rect(-70,-1006,140,9,W0)
        rail(-104,104,-914,34,15); [post(q,-914,38) for q in (-100,100)]
        # octagonal belfry, lit inside
        s.rect(-59,-1088,118,83,W0); s.rect(26,-1088,33,83,W1)
        s.path('M-17 -1004V-1054a17 17 0 0 1 34 0V-1004Z','#ffc84a'); s.path('M-17 -1004V-1054a17 17 0 0 1 17 -17V-1004Z','#ffe59a')
        for q in (-1,1): s.path(f'M{q*42-7} -1004V-1056q0 -13 7 -13q7 0 7 13V-1004Z','#ffc84a')
        s.path('M-28 -1088V-1002M28 -1088V-1002',stroke=W2,sw=4,cap='butt')
        s.poly([(-60,-1086),(60,-1086),(70,-1102),(-70,-1102)],W1); s.rect(-74,-1108,148,8,W0)
        # bell-shaped copper dome, neck and arrow vane
        s.path('M-74 -1108C-52 -1114 -52 -1136 -44 -1150C-34 -1168 -16 -1176 -12 -1186H12C16 -1176 34 -1168 44 -1150C52 -1136 52 -1114 74 -1108Z',CU)
        s.path('M8 -1186H12C16 -1176 34 -1168 44 -1150C52 -1136 52 -1114 74 -1108H26C34 -1140 22 -1170 8 -1186Z',CUd); s.path('M-46 -1118C-42 -1138 -36 -1152 -20 -1164',stroke=CUl,sw=7); s.path('M-6 -1112C-10 -1140 -8 -1164 -3 -1180',stroke=CUd,sw=3)
        s.rect(-11,-1214,22,30,CU); s.rect(3,-1214,8,30,CUd); s.path('M-17 -1212Q0 -1228 17 -1212Z',CUd)
        s.path('M0 -1220V-1250',stroke='#e6ad55',sw=5); s.circle(0,-1232,6,'#e6ad55'); s.path('M-44 -1252L-24 -1262V-1255H14L34 -1266L28 -1252L34 -1238L14 -1249H-24V-1242Z','#e6ad55')
        # ---- portico: shadowed porch, door, balcony, four columns, pediment
        s.rect(-172,-392,344,392,BRd); s.rect(-172,-392,344,46,'#7d2a3c')
        s.rect(-44,-350,88,104,W1); s.rect(-34,-342,68,96,LIT); s.path('M0 -342v96M-34 -310h68M-34 -278h68',stroke=W0,sw=5,cap='butt')
        s.rect(-62,-250,124,14,W0); rail(-56,56,-250,22,12)
        s.path('M-52 -62V-160a52 52 0 0 1 104 0V-62Z',W0); s.path('M-38 -62V-158a38 38 0 0 1 76 0V-62Z','#7a3b2b'); s.path('M-38 -150V-158a38 38 0 0 1 76 0V-150Z','#ffd35e'); s.path('M0 -196V-150M-27 -184L0 -152L27 -184',stroke=W0,sw=4); s.path('M0 -146V-62',stroke='#4c2130',sw=5); s.circle(-8,-104,4,LIT); s.circle(8,-104,4,LIT)
        for q in (-110,110): s.rect(q-19,-206,38,84,W0); s.rect(q-13,-200,26,72,LIT); s.path(f'M{q} -200v72M{q-13} -164h26',stroke=W0,sw=4,cap='butt')
        for q in (-158,-60,60,158):
            s.poly([(q-16,-62),(q-13,-346),(q+13,-346),(q+16,-62)],W0); s.poly([(q+4,-62),(q+4,-346),(q+13,-346),(q+16,-62)],W1); s.path(f'M{q-7} -74V-336',stroke='#ffffff',sw=4); s.rect(q-20,-356,40,12,W0); s.rect(q-21,-72,42,12,W0)
        s.rect(-182,-398,364,44,W0); s.rect(-182,-366,364,8,W1); s.poly([(-200,-398),(0,-506),(200,-398)],W0); s.poly([(-156,-406),(0,-490),(156,-406)],W1); s.poly([(-156,-406),(0,-490),(18,-480),(-112,-406)],W2); s.rect(-202,-404,404,10,W0)
        s.circle(6,-434,17,W0); s.circle(6,-434,10,W2)
        # steps and low hedges
        for q in range(6): s.poly([(-186-q*9,-62+q*11),(186+q*9,-62+q*11),(190+q*9,-51+q*11),(-190-q*9,-51+q*11)],'#fff1dc' if q%2==0 else '#dfd0d8')
        s.rect(-330,2,660,14,'#f3e4d4'); s.rect(-330,12,660,7,'#c3b3cb')

# ---------------------------------------------------------------- foliage
def leafy(x,y,rx,ry,n,rnd,pt=.16):
    """Closed clump outline whose edge is a row of pointed leaves."""
    a0=rnd.uniform(0,6.28); A=[a0+2*math.pi*(i+rnd.uniform(-.22,.22))/n for i in range(n)]; Q=[rnd.uniform(.86,1.02) for _ in range(n)]
    at=lambda a,q:(x+rx*q*math.cos(a),y+ry*q*math.sin(a)); S=[('M',*at(A[0],Q[0]))]
    for i in range(n):
        a,b=A[i],A[(i+1)%n]+(2*math.pi if i==n-1 else 0); q,r=Q[i],Q[(i+1)%n]; w=b-a; tq=max(q,r)+pt*rnd.uniform(.7,1.25)*min(1.3,w*n/6.28); ta=a+w*rnd.uniform(.5,.78)
        S+=[('Q',*at(a+w*.12,(q+tq)/2+.035),*at(ta,tq)),('Q',*at(ta+(b-ta)*.72,(r+tq)/2+.01),*at(b,r))]
    return rp(S+['Z'],0)

def dab(x,y,z,a):
    """Tiny leaf as path data."""
    c,k=math.cos(a)*z,math.sin(a)*z; return rp([('M',x,y),('Q',x+c*.5+k*.42,y+k*.5-c*.42,x+c,y+k),('Q',x+c*.5-k*.42,y+k*.5+c*.42,x,y),'Z'],0 if z>11 else 1)

def crown(s,C,cols,seed=1,dabs=7,flat=.88,z=13):
    """Tree crown from clumps C=[(x,y,r)], drawn back to front; light falls from the top left. cols = dark, mid, light, high light. z = leaf size."""
    rnd=random.Random(seed); dk,md,lt,hi=cols
    for x,y,r in C:
        n=max(9,int(2*math.pi*r/(z*2.1))); g=rnd.getstate(); s.path(leafy(x+r*.05,y+r*.09,r,r*flat,n,rnd),dk); rnd.setstate(g)
        s.path(leafy(x-r*.02,y-r*.02,r*.97,r*flat*.95,n,rnd),lt)
        s.path(leafy(x+r*.12,y+r*.16,r*.83,r*flat*.80,max(8,int(n*.8)),rnd),md)
        d=e=''
        for _ in range(dabs):
            a,q=rnd.uniform(2.9,5.0),rnd.uniform(.35,.80); d+=dab(x+r*q*math.cos(a),y+r*q*flat*math.sin(a),z*rnd.uniform(.9,1.5),rnd.uniform(-.9,.5))
        for _ in range(dabs):
            a,q=rnd.uniform(-.5,1.9),rnd.uniform(.25,.8); e+=dab(x+r*(.1+q*math.cos(a)),y+r*(.12+q*flat*math.sin(a)),z*rnd.uniform(.9,1.5),rnd.uniform(-.9,.5))
        s.path(e,dk); s.path(d,hi)

HALF={ # right half outlines, tip to stem; True = smooth
 'sycamore':([(0,-50),(6,-27),(15,-33),(22,-14),(41,-20),(37,0),(52,6),(38,17),(44,29),(20,33),(0,38)],False),
 'maple':([(0,-52),(9,-22),(18,-27),(21,-10),(44,-16),(35,5),(46,15),(20,24),(22,36),(0,34)],False),
 'tulip':([(0,-34),(14,-38),(30,-46),(27,-26),(21,-8),(30,4),(47,10),(38,28),(22,38),(0,42)],False),
 'oak':([(0,-52),(13,-44),(17,-30),(11,-21),(27,-22),(31,-8),(18,-1),(33,4),(32,16),(15,18),(25,26),(20,35),(8,37),(0,50)],True),
 'beech':([(0,-50),(14,-32),(23,-8),(23,14),(13,34),(0,48)],True)}
def leaf(s,kind,x,y,z,rot,col,vein=None,sq=1):
    """One crisp leaf, z = size across; right half darker, veins and stem; sq squashes it so that it lies on the ground."""
    P,smooth=HALF[kind]; k=z/100; Lf=[(-a,b) for a,b in P[1:-1]][::-1]
    lin=lambda V: rp([('M',*V[0])]+[('L',*p) for p in V[1:]]+['Z'],0)
    full=sm(P+Lf,nd=0) if smooth else lin(P+Lf); half=sm(P,False,nd=0)+'z' if smooth else lin(P)
    v=vein or lighten(col,.45)
    s.raw(f'<g transform="translate({f1(x)} {f1(y)}) scale({k:.3f} {k*sq:.3f}) rotate({f1(rot)})">'); s.path(full,col); s.path(half,darken(col,.18))
    s.path({'oak':'M0 66V-40M0 30L20 12M0 30L-20 12M0 8L22 -10M0 8L-22 -10','beech':'M0 66V-40M0 28L14 14M0 28L-14 14M0 8L17 -8M0 8L-17 -8M0 -12L10 -26M0 -12L-10 -26','tulip':'M0 66V-24M0 34L30 12M0 34L-30 12M0 14L18 -28M0 14L-18 -28'}.get(kind,'M0 64V-34M0 32L34 6M0 32L-34 6M0 10L22 -10M0 10L-22 -10'),stroke=v,sw=4)
    s.raw('</g>')

def fern(s,x,y,h,cols,seed=1,n=6,spread=1.15,m=9):
    """Fern clump rooted at x,y."""
    rnd=random.Random(seed); order=sorted(range(n),key=lambda i:-abs(i-(n-1)/2))
    for i in order:
        a=(i-(n-1)/2)/(n-1)*2*spread; L=h*rnd.uniform(.82,1.05)*(1-.18*abs(a)); tx,ty=x+math.sin(a)*L*.95,y-math.cos(a)*L*.86+abs(a)*L*.10; cx,cy=x+math.sin(a)*L*.34,y-L*(.80-.12*abs(a))
        pt=lambda t:((1-t)**2*x+2*t*(1-t)*cx+t*t*tx,(1-t)**2*y+2*t*(1-t)*cy+t*t*ty); d=''
        for j in range(1,m):
            t=.12+.86*j/m; (px,py),(qx,qy)=pt(t),pt(min(1,t+.02)); g=math.atan2(qy-py,qx-px); w=L*.27*(1-t)**.72*min(1,t*3.4)
            for sd in (-1,1):
                b=g+sd*1.08; ex,ey=px+math.cos(b)*w,py+math.sin(b)*w; mx,my=(px+ex)/2,(py+ey)/2; o=w*.26; d+=rp([('M',px,py),('Q',mx-math.sin(b)*o,my+math.cos(b)*o,ex,ey),('Q',mx+math.sin(b)*o,my-math.cos(b)*o,px,py),'Z'])
        c=cols[(i+seed)%len(cols)]; s.path(d,c); s.path(f'M{f1(x)} {f1(y)}Q{f1(cx)} {f1(cy)} {f1(tx)} {f1(ty)}',stroke=lighten(c,.25),sw=max(2.5,round(h*.018,1)))

def rock(s,x,y,w,h,col,seed=1,wet=True,moss=None):
    """Stream stone; x = centre, y = waterline."""
    rnd=random.Random(seed); j=lambda v:v*rnd.uniform(.86,1.12)
    if wet: s.ellipse(x+w*.03,y+h*.05,w*.60,h*.20,'#06305f',opacity=.45)
    T=[(-.5,.02),(-.47,-.34),(-.30,-.78),(-.02,-1.0),(.26,-.84),(.44,-.46),(.5,.02)]; P=[(x+a*w*rnd.uniform(.94,1.05),y+j(b*h) if b<0 else y+b*h) for a,b in T]
    s.path(sm(P[:1]+P[1:-1]+P[-1:]+[(x+w*.2,y+h*.09),(x-w*.22,y+h*.09)],True,.12),col)
    p2,p3,p4,p5,p6=P[2],P[3],P[4],P[5],P[6]
    s.path(f'M{f1(p4[0])} {f1(p4[1])}L{f1(p5[0])} {f1(p5[1])}Q{f1(p6[0]+2)} {f1(p6[1]-h*.1)} {f1(p6[0]-2)} {f1(y+h*.03)}Q{f1(x+w*.2)} {f1(y+h*.1)} {f1(x-w*.12)} {f1(y+h*.08)}Q{f1(x+w*.16)} {f1(y-h*.28)} {f1(p4[0])} {f1(p4[1])}Z',darken(col,.27))
    s.path(sm([(p2[0]+w*.03,p2[1]+h*.03),(p3[0],p3[1]+h*.05),(p4[0]-w*.02,p4[1]+h*.05),(x+w*.10,y-h*.62),(x-w*.20,y-h*.52),(x-w*.34,y-h*.42)],True,.14),lighten(col,.36))
    if moss: s.path(sm([(p2[0]+w*.08,p2[1]+h*.05),(p3[0]+w*.02,p3[1]+h*.015),(p4[0]+w*.02,p4[1]+h*.06),(x+w*.20,y-h*.56),(x+w*.09,y-h*.60),(x-w*.02,y-h*.44),(x-w*.12,y-h*.62)],True,.16),moss)
    if wet: s.path(f'M{f1(x-w*.56)} {f1(y-h*.01)}Q{f1(x-w*.44)} {f1(y+h*.16)} {f1(x-w*.10)} {f1(y+h*.15)}M{f1(x+w*.08)} {f1(y+h*.17)}Q{f1(x+w*.40)} {f1(y+h*.17)} {f1(x+w*.55)} {f1(y+h*.01)}',stroke='#dff8ff',sw=max(3,min(6,w*.03))); s.path(f'M{f1(x-w*.34)} {f1(y+h*.30)}Q{f1(x)} {f1(y+h*.38)} {f1(x+w*.30)} {f1(y+h*.29)}',stroke='#a5e6fb',sw=max(2.5,min(4,w*.02)),opacity=.8)

def chip_gear(s,x,y,size,col):
    """Rubber boots and rain hat over a standing Chip."""
    k=size/200; Y,Yd,Yl='#ffd23f','#e09a1a','#fff0a0'
    with s.at(x,y,k):
        for d in (-1,1):
            p=lambda v:f1(d*v); q=d*41
            s.path(f'M{p(26)} 108H{p(56)}V134C{p(58)} 143 {p(77)} 144 {p(77)} 160V167H{p(18)}V157C{p(18)} 149 {p(26)} 148 {p(26)} 136Z',Y)
            s.path('M46 112H56V134C58 143 77 144 77 160V167H54C54 152 46 148 46 136Z' if d>0 else 'M-36 112H-26V136C-26 148 -18 149 -18 157V167H-40C-38 152 -36 148 -36 136Z',Yd)
            s.rect(min(d*17,d*79),162,62,10,'#8a4b1c',r=5); s.rect(q-19,103,38,12,Yl,r=6); s.path(f'M{q-8} 122V138',stroke=Yl,sw=4.5)
        # rain hat
        s.path('M-66 -100C-74 -150 -44 -172 2 -172C46 -172 74 -150 66 -100Z',Y); s.path('M14 -171C52 -168 74 -148 66 -100H34C42 -130 34 -156 14 -171Z',Yd); s.path('M-50 -122C-50 -142 -38 -154 -20 -158',stroke=Yl,sw=8)
        s.path('M-106 -88C-92 -106 -72 -116 -60 -118Q0 -104 60 -118C74 -114 94 -104 106 -88Q0 -112 -106 -88Z',Y); s.path('M60 -118C74 -114 94 -104 106 -88Q74 -98 38 -101Q52 -108 60 -118Z',Yd); s.path('M-62 -121Q0 -106 62 -121',stroke='#ff6b8a',sw=9)

def jar(s,x,y,w):
    """Glass sample jar with stream water and a small fish; x,y = centre."""
    k=w/100
    with s.at(x,y,k):
        s.path('M-46 -44Q-46 -60 -34 -64H34Q46 -60 46 -44V50Q46 66 30 66H-30Q-46 66 -46 50Z','#e8fbff',opacity=.55)
        s.path('M-40 -22Q-20 -30 0 -22T40 -22V48Q40 60 28 60H-28Q-40 60 -40 48Z','#5fd8f2'); s.path('M16 -26Q30 -28 40 -22V48Q40 60 28 60H6Q22 40 16 -26Z','#2fa9d8')
        s.path('M-40 -22Q-20 -30 0 -22T40 -22',stroke='#ffffff',sw=5)
        s.path('M-22 16C-12 0 10 0 20 14L34 4V30L20 20C10 34 -12 34 -22 16Z','#ff8552'); s.path('M-4 27C6 27 14 24 20 20L34 30V17H-22C-18 23 -12 27 -4 27Z','#ffd9a0'); s.circle(-12,13,3.6,NIGHT)
        s.circle(-26,-2,3,'#ffffff'); s.circle(-30,-10,2.2,'#ffffff')
        s.rect(-40,-78,80,17,'#ff5c8a',r=6); s.rect(12,-78,28,17,'#c93468',r=6); s.path('M-32 -46V34',stroke='#ffffff',sw=7,opacity=.9)

def staff(s,x,y0,y1,w=17):
    """Striped wading rod for measuring depth."""
    n=9; h=(y1-y0)/n
    for i in range(n): c='#ffffff' if i%2 else '#f0304a'; s.rect(x-w/2,y0+i*h,w,h+.6,c); s.rect(x+w*.12,y0+i*h,w*.38,h+.6,darken(c,.2))
    s.path(''.join(f'M{f1(x-w/2)} {f1(y0+(i+.5)*h)}h{f1(w*.5)}' for i in range(n)),stroke=NIGHT,sw=3,cap='butt'); s.rect(x-w*.7,y0-7,w*1.4,11,'#ffd23f',r=5)

def squirrel(s,x,y,k,flip=False):
    """Grey squirrel sitting up with an acorn, facing left; x,y = its seat."""
    c,d,l,w='#cdb7ad','#9a8092','#efe0da','#fff7ee'
    with s.at(x,y,k,0,flip):
        s.path('M12 -8C58 0 78 -48 60 -90C48 -116 14 -116 13 -92C13 -76 36 -74 33 -52C31 -36 20 -26 8 -28Z',d); s.path('M16 -12C52 -8 68 -48 53 -84C44 -102 22 -104 20 -92C22 -80 44 -76 41 -50C38 -32 26 -20 14 -18Z',l)
        s.path(sm([(-20,-2),(-24,-34),(-14,-60),(6,-66),(22,-46),(30,-18),(20,-1)]),c); s.path(sm([(-19,-6),(-22,-34),(-13,-52),(-5,-38),(-6,-10)]),w); s.path('M2 -4C-4 -24 12 -38 26 -26C32 -14 28 -4 20 -1Z',d); s.path('M-26 0q14 -9 34 0Z',d)
        s.path('M-6 -94L4 -116L12 -90Z',c); s.path('M-1 -96L4 -110L8 -92Z','#f2a8a0'); s.path(sm([(-10,-58),(-32,-64),(-41,-74),(-30,-92),(-10,-99),(8,-88),(8,-66)]),c); s.path('M-41 -74C-34 -62 -20 -58 -6 -60C-16 -68 -28 -72 -41 -74Z',w); s.circle(-41,-75,3.6,NIGHT); s.ellipse(-20,-82,5,6,NIGHT); s.circle(-22,-84,1.9,'#ffffff')
        s.path('M-46 -50q0 -13 12 -13q12 0 12 13q-3 15 -12 17q-9 -2 -12 -17Z','#e8963a'); s.path('M-48 -50q0 -15 14 -15q14 0 14 15Z','#7a4a3a'); s.path('M-4 -48L-28 -44M-8 -38L-30 -36',stroke=c,sw=8)

def acorn(s,x,y,z,rot):
    with s.at(x,y,z/40,rot): s.path('M-16 0q0 24 16 32q16 -8 16 -32Z','#e39a42'); s.path('M4 0h12q0 24 -16 32q8 -16 4 -32Z','#b46a2c'); s.path('M-10 4q0 10 5 17',stroke='#ffd08a',sw=4); s.path('M-20 2q-2 -20 20 -20q22 0 20 20Z','#8a5a4a'); s.path('M6 -17q16 3 14 19h-12Z','#623a3f'); s.path('M0 -18q0 -8 5 -12',stroke='#623a3f',sw=5)

def bracket(s,x,y,w,ph=0):
    """Turkey-tail fungus on the side of a log, ruffled bands."""
    s.path(f'M{f1(x-w*.52)} {f1(y-3)}Q{f1(x)} {f1(y-w*.16)} {f1(x+w*.52)} {f1(y-3)}V{f1(y+3)}H{f1(x-w*.52)}Z','#3d2650')
    for f,c in ((1,'#fff0d0'),(.86,'#e0a05c'),(.70,'#b8543f'),(.54,'#f2c98c'),(.38,'#7f8fc4'),(.22,'#5b3350')):
        s.path(sm([(x+math.cos(q)*w/2*f*(1+.055*math.cos(6*q+ph)),y+math.sin(q)*w*.46*f*(1+.075*math.cos(6*q+ph))) for q in [math.pi*i/12 for i in range(13)]],False)+'z',c)

def shroom(s,x,y,h,cap='#ff6b57'):
    with s.at(x,y,h/100): s.path('M-13 0C-9 -30 -10 -50 -12 -64H12C10 -50 10 -30 15 0Z','#fff0d8'); s.path('M3 0C5 -30 4 -50 3 -64H12C10 -50 10 -30 15 0Z','#d9bfc0'); s.path('M-44 -58Q0 -40 44 -58Q0 -74 -44 -58Z','#f3cfae'); s.path('M-46 -58C-44 -104 44 -104 46 -58Q0 -70 -46 -58Z',cap); s.path('M14 -91C36 -86 46 -74 46 -58Q34 -62 20 -64Q26 -80 14 -91Z',darken(cap,.24)); s.path('M-34 -72Q-28 -84 -14 -88',stroke=lighten(cap,.5),sw=6)

def tuft(s,x,y,h,cols,rnd,n=6):
    for i in range(n): a=(i-(n-1)/2)*.24+rnd.uniform(-.1,.1); L=h*rnd.uniform(.65,1.05); s.path(rp([('M',x-4+i*2,y),('Q',x+math.sin(a)*L*.35-3,y-L*.7,x+math.sin(a)*L,y-math.cos(a)*L),('Q',x+math.sin(a)*L*.35+5,y-L*.6,x+5+i*2,y),'Z']),cols[i%len(cols)])

def ivy(s,x,y,z,rnd,cols=('#2fb98a','#55d79b','#1c8f7a')):
    """Trailing leaves along the slope of the log."""
    for i in range(6): c=cols[i%3]; px,py=x+(i-2.5)*z*.78,y-(i-2.5)*z*.78*.226-rnd.uniform(0,z*.35); s.path(dab(px,py,z*rnd.uniform(.95,1.3),rnd.choice([-1.9,-1.2,-.5,-2.6])),c)

# ================================================================ the page
R=random.Random(11); P=s.path
AMB=('#c9582b','#f28a1f','#ffb637','#ffe27c'); RUS=('#8c2150','#d3324b','#ff6548','#ffb46c'); LEM=('#c98a1c','#f4bd2c','#ffe05a','#fff5b0'); ORA=('#b23c3a','#f26b2f','#ff9a3d','#ffd27a')
LIM=('#4f8a36','#93c23c','#c9e254','#f1f7a4'); TEA=('#07304f','#0d5273','#14708c','#2a9bab'); GRN=('#0d5a5c','#17807a','#2aa88d','#74dcae')

# soft paper bands of dusk light, slipped in behind the stars
i0=len(s.out)
for y,amp,q,o in ((760,46,'#1d6fc0',.13),(930,54,'#2289cf',.15),(1090,44,'#2ba3d8',.17)):
    P(sm([(-80,y+amp),(180,y-amp*.5),(520,y+amp*.6),(860,y-amp*.7),(1200,y+amp*.5),(1520,y-amp),(1790,y+amp*.4)],False)+'V1500H-80Z',q,opacity=o)
bands=s.out[i0:]; del s.out[i0:]; s.out[1:1]=bands

def treeline(T,base,col,lit=None,seed=1):
    """Paper row of tree tops T=[(x,width,height)] with leafy edges."""
    r=random.Random(seed); d=e=''
    for x,w,h in T:
        n=max(5,int(w/15)); S=[('M',x-w/2,base)]; A=[math.pi+math.pi*i/n for i in range(n+1)]
        for a,b in zip(A,A[1:]):
            q=r.uniform(1.07,1.16); m=a+(b-a)*r.uniform(.5,.75); f=lambda t,q:(x+math.cos(t)*w/2*q,base+math.sin(t)*h*q); S+=[('Q',*f(a+(b-a)*.12,1.06),*f(m,q)),('Q',*f(m+(b-m)*.7,1.04),*f(b,1))]
        d+=rp(S+[('L',x+w/2,base+110),('L',x-w/2,base+110),'Z'],0)
        for _ in range(6 if lit else 0): q,v=r.uniform(3.35,4.9),r.uniform(.45,.84); e+=dab(x+math.cos(q)*w/2*v,base+math.sin(q)*h*v,r.uniform(11,17),r.uniform(-.9,.3))
    P(d,col); 
    if lit: P(e,lit)
r=random.Random(4)
s.rect(470,1400,1240,220,'#0f6480')
treeline([(500+i*74+r.uniform(-14,14),r.uniform(96,140),r.uniform(60,92)) for i in range(13)],1322,'#1f74ad','#2f8cc4',3)
treeline([(540,120,70),(640,128,84),(770,104,58),(1170,112,64),(1290,120,76),(1390,130,72)],1340,'#138095','#23a0ab',5)
treeline([(776,88,58),(858,74,50),(1108,84,54),(1222,92,62)],1336,'#c4615a','#e98a62',6)

for x,w,q in ((1488,14,'#2d8bb0'),(1530,22,'#17769a'),(1574,14,'#5fa9cc')): P(f'M{x-w*.5} 1400L{x-w*.7} 1600H{x+w*.7}L{x+w*.5} 1400Z',q); P(f'M{x+w*.1} 1400V1600H{x+w*.7}L{x+w*.5} 1400Z',darken(q,.3))
crown(s,[(1470,1578,34),(1586,1576,38),(1528,1588,36)],('#0a3f5c','#0d5273','#14708c','#2a9bab'),33,4,.8,12)

# ---- lawn on the plateau with mown stripes
hx,hy=1000,1600
LAWN='M430 1700C500 1640 560 1606 640 1596L1702 1590V1880H430Z'
cp=s.clip(f'<path d="{LAWN}"/>'); P(LAWN,s.grad('#49c47a','#2aa06c'))
s.raw(f'<g clip-path="{cp}">')
VX,VY,F=1000,1478,340
pj=lambda X,Z:(VX+X*F/Z,VY+F/Z)
for q in range(-14,14,2): s.poly([pj(q*.34,2.9),pj((q+1)*.34,2.9),pj((q+1)*.34,.9),pj(q*.34,.9)],'#6cdc88',opacity=.55)
def brickpath(W,w,step=.066,edge=0):
    """Brick path on the ground plane through points (X, distance)."""
    Q=spline(W,12); m=len(Q)-1; Lf=[];Rt=[];L=[0]
    for i,(X,Z) in enumerate(Q):
        (a,b),(c,d)=Q[max(0,i-1)],Q[min(m,i+1)]; h=math.hypot(c-a,d-b) or 1; nx,nz=-(d-b)/h,(c-a)/h; Lf.append((X+nx*w/2,Z+nz*w/2)); Rt.append((X-nx*w/2,Z-nz*w/2))
        if i: L.append(L[-1]+math.hypot(X-Q[i-1][0],Z-Q[i-1][1]))
    o=[pj(*p) for p in Lf]+[pj(*p) for p in Rt[::-1]]
    if edge: s.poly(o,'#eeb096','#eeb096',8); return
    s.poly(o,'#cf4c3c')
    def at(t,v):
        i=max(0,min(m-1,next((k for k in range(m) if L[k+1]>=t),m-1))); f=(t-L[i])/((L[i+1]-L[i]) or 1); g=lambda E,c:E[i][c]+(E[i+1][c]-E[i][c])*f
        return pj(g(Lf,0)+(g(Rt,0)-g(Lf,0))*v,g(Lf,1)+(g(Rt,1)-g(Lf,1))*v)
    S=[]; j=0; pos=step
    while pos<L[-1]:
        S+=[('M',*at(pos,0)),('L',*at(pos,1))]
        for v in ((.25,.75) if j%2 else (.5,)): S+=[('M',*at(pos,v)),('L',*at(min(L[-1],pos+step),v))]
        pos+=step; j+=1
    P(rp(S),stroke='#f08a6c',sw=2.2,cap='butt')
WAYS=(([(-.30,1.72),(.30,1.36),(.80,1.0)],.23),([(0,2.84),(0,2.45),(-.03,2.1),(-.16,1.72)],.27),([(6.4,2.62),(3.6,2.62),(1.9,2.5),(.75,2.12),(-.1,1.60),(-.62,1.0)],.23))
for e in (1,0):
    for W,w in WAYS: brickpath(W,w,edge=e)
s.raw('</g>')

gilman(s,hx,hy,.551)
# clipped hedges along the foot of the hall
for a,b in ((596,868),(1132,1404)): s.rect(a,1580,b-a,26,'#17805f',r=11); s.rect(a+4,1580,b-a-8,9,'#3fbf85',r=5)

def lamp(x,y,h):
    s.circle(x,y-h*.9,h*.30,'#ffe9a0',opacity=.28); s.line(x,y,x,y-h*.8,'#0b2347',max(4,h*.055)); s.rect(x-h*.05,y-h*.06,h*.1,h*.07,'#0b2347',r=2)
    s.poly([(x-h*.075,y-h*.8),(x+h*.075,y-h*.8),(x+h*.11,y-h*.97),(x-h*.11,y-h*.97)],'#fff3c0'); s.poly([(x-h*.13,y-h*.96),(x,y-h*1.06),(x+h*.13,y-h*.96)],'#0b2347')
def person(x,y,h,skin,coat,legs,hair,pack=None,step=1,flip=False):
    with s.at(x,y,h/100,0,flip):
        s.ellipse(8,0,26,5,NIGHT,opacity=.25)
        P(f'M-3 -40L{-12*step} -2M4 -40L{13*step} -2',stroke=legs,sw=11); P('M-14 -72Q0 -84 14 -72L15 -36H-14Z',coat); P('M4 -78Q12 -77 14 -72L15 -36H5Z',darken(coat,.2))
        if pack: s.rect(-24,-73,14,32,pack,r=6)
        P('M8 -68L18 -48',stroke=darken(coat,.1),sw=8); s.circle(2,-88,11,skin); P('M-10 -86C-14 -106 14 -106 12 -92C4 -96 0 -94 -3 -82Z',hair)
for x,h in ((905,78),(1095,78)): lamp(x,1622,h)

# lawn trees
def tree(x,y,C,cols,seed,tw,th,bark='#5b3a5e'):
    s.ellipse(x+tw*1.4,y+2,tw*3.6,tw*.6,'#0c5a4a',opacity=.4); P(sm([(x-tw*.9,y+3),(x-tw*.42,y-th*.25),(x-tw*.36,y-th),(x+tw*.36,y-th),(x+tw*.42,y-th*.25),(x+tw*.9,y+3)],True,.08),bark); P(f'M{f1(x+tw*.1)} {f1(y)}V{f1(y-th)}',stroke=darken(bark,.35),sw=tw*.4,cap='butt')
    crown(s,C,cols,seed,5,.9,12)
tree(590,1630,[(590,1418,56),(546,1464,54),(638,1462,56),(592,1500,60)],LIM,21,22,140)
tree(1396,1640,[(1396,1446,60),(1350,1492,58),(1450,1490,62),(1398,1530,66)],LEM,22,24,140)
person(968,1668,62,SKIN[0],'#ffd23f','#1b3a7a','#2a1430','#ff5c8a'); person(1026,1652,55,SKIN[1],'#3ae0b0','#3a2a6b','#7a3b2b',None,-1); person(1068,1716,74,SKIN[2],'#ff5c8a','#0b2347','#1d1238','#ffe066',1,True)

# ---- the wooded valley on the left
P(sm([(-60,1330),(120,1320),(330,1340),(480,1420),(560,1560),(590,1690),(620,1800)],False)+'V1960H-60Z','#0f5c7a')
for x,w,q,ln in ((204,16,'#2d8bb0',-10),(262,30,'#176a90',8),(338,15,'#7cc0dc',-14),(420,34,'#1a7196',10),(498,18,'#3a9cbd',18)):
    P(f'M{x-w*.5+ln} 1330L{x-w*.8} 1800H{x+w*.8}L{x+w*.5+ln} 1330Z',q); P(f'M{x+w*.1+ln} 1330L{x+w*.16} 1800H{x+w*.8}L{x+w*.5+ln} 1330Z',darken(q,.3))
crown(s,[(330,1350,66),(440,1362,64),(530,1420,58),(420,1400,48)],('#0a3f5c','#0f6480','#17809a','#35a9b4'),37,4,.8,14)
P(sm([(-60,1690),(140,1700),(300,1716),(430,1722),(540,1752),(600,1790)],False)+'V1960H-60Z','#0a4460')
crown(s,[(196,1688,62),(424,1700,54),(500,1728,48),(330,1706,44)],TEA,31,4,.8,13)
d=''.join(dab(R.uniform(150,560),R.uniform(1742,1800),R.uniform(9,15),R.uniform(-.6,.6)) for _ in range(26)); P(d,'#d9693f'); P(''.join(dab(R.uniform(150,560),R.uniform(1742,1800),R.uniform(9,14),R.uniform(-.6,.6)) for _ in range(18)),'#f0a63c')

# ---- stream
WATER='M452 1722C410 1746 330 1776 262 1826C200 1880 210 1960 250 2040L300 2204H1702V1828C1500 1836 1240 1834 1010 1826C820 1820 660 1812 560 1784C500 1764 480 1744 500 1722Z'
P(WATER,s.grad('#36b4e2','#1787cb','#0c5ba8'))
wc=s.clip(f'<path d="{WATER}"/>'); s.raw(f'<g clip-path="{wc}">')
P(sm([(560,1790),(760,1830),(1000,1846),(1300,1858),(1702,1850),(1702,1800),(560,1770)]),'#0b4f98',opacity=.55)
def lens(n,x0,x1,y0,y1,col,o,wmin=40,wmax=150,pw=1):
    S=[]
    for _ in range(n):
        f=R.random()**pw; y=y0+(y1-y0)*f; g=.5+.9*f; x=R.uniform(x0,x1); w=R.uniform(wmin,wmax)*g; h=4.5*g; S+=[('M',x,y),('Q',x+w/2,y-h,x+w,y),('Q',x+w/2,y+h,x,y),'Z']
    P(rp(S),col,opacity=o)
for q in ('#ffb637','#ff8f3d','#ffd86b','#f2643d'): lens(12,860,1690,1846,1960,q,.75,70,200,1.5)      # the golden bank, mirrored
lens(26,250,900,1830,2170,'#0a4a94',.5); lens(60,250,1700,1800,2190,'#8fe6fb',.75); lens(34,250,1700,1820,2190,'#ffffff',.85,24,80)
s.raw('</g>')

# ---- bank: a dark lip under the lawn, shrubs in front of the path, gold on the right
P(sm([(566,1752),(700,1776),(860,1786),(1020,1782),(1200,1764),(1420,1742),(1720,1730),(1720,1846),(1400,1852),(1180,1846),(960,1838),(760,1824),(600,1798)],True,.12),'#5a2f5e'); P(sm([(566,1752),(700,1776),(860,1786),(1020,1782),(1200,1764),(1420,1742),(1720,1730)],False),stroke='#7fe08e',sw=9)
P(''.join(dab(R.uniform(640,1250),R.uniform(1796,1828),R.uniform(10,16),R.uniform(-.5,.5)) for _ in range(30)),'#ff8f3d'); P(''.join(dab(R.uniform(640,1250),R.uniform(1796,1828),R.uniform(9,14),R.uniform(-.5,.5)) for _ in range(20)),'#ffd24a')
crown(s,[(1500,1716,64),(1620,1700,72),(1400,1732,58),(1690,1748,60)],RUS,41,5,.86,12)
crown(s,[(1300,1752,54),(1210,1770,46),(1460,1770,56),(1130,1792,38),(1560,1762,60),(1660,1790,56)],ORA,42,5,.84,12)
crown(s,[(1370,1796,44),(1260,1806,38),(1500,1806,44),(1610,1812,42)],AMB,43,5,.8,11)
crown(s,[(764,1782,36),(832,1776,42),(720,1792,28),(900,1794,32)],GRN,44,4,.84,11); crown(s,[(958,1796,30),(1070,1808,30),(1014,1802,34)],LEM,45,4,.84,11)
for x,y,h in ((690,1806,44),(934,1818,40),(1110,1826,46),(1180,1832,40),(868,1822,36)): tuft(s,x,y,h,['#ffd24a','#c9e254','#f0a63c'],R)

# ---- big beech at the right edge
P(sm([(1580,1916),(1612,1780),(1608,1560),(1560,1400),(1590,1392),(1640,1480),(1668,1380),(1702,1370),(1720,1916)],True,.1),'#7a6aa6'); P(sm([(1664,1916),(1674,1700),(1664,1500),(1676,1400),(1720,1370),(1720,1916)],True,.1),'#51478a'); P('M1626 1860C1640 1760 1636 1640 1626 1540',stroke='#b0a3d8',sw=8)
P('M1638 1566h22M1632 1602h16M1652 1640h20M1640 1690h26M1630 1738h18M1650 1776h22M1640 1826h26',stroke='#5f5196',sw=5); s.ellipse(1654,1668,13,17,'#5f5196'); s.ellipse(1656,1670,7,10,'#3a3068')
crown(s,[(1560,1190,110),(1690,1150,110),(1470,1290,96),(1610,1300,120),(1720,1290,100),(1440,1396,70),(1540,1400,84),(1660,1420,92)],RUS,51,8,.88,16)

# ---- stream stones; the deer steps along the far edge
SL,VI,RO,TN='#7d93c9','#a394cc','#b08fa0','#8aa2d6'
for i,(x,y,w,h,c,m) in enumerate(((566,1818,74,30,TN,0),(668,1838,100,42,SL,1),(476,1790,52,20,VI,0),(782,1846,66,26,RO,0),(902,1850,104,40,TN,0),(1006,1862,60,24,VI,0),(1090,1868,80,30,SL,1),(1192,1886,62,24,RO,0),(1430,1872,92,34,TN,0),(420,1850,70,28,SL,0),(300,1892,62,26,VI,1),(1066,1928,54,20,TN,0),(808,1908,56,22,SL,0),(890,1946,112,46,VI,0),(780,1984,92,38,TN,1),(980,1976,70,28,RO,0),(292,1994,54,24,TN,0),(846,2046,128,52,SL,0),(960,2030,64,26,TN,0))): rock(s,x,y,w,h,c,i+1,moss='#55cf8e' if m else None)
def riffle(S): P(rp([q for x,y,w in S for q in (('M',x,y),('Q',x+w*.25,y+w*.12,x+w*.5,y+w*.03),('Q',x+w*.75,y-w*.05,x+w,y+w*.05))]),stroke='#ffffff',sw=4.5,opacity=.95)
riffle([(700,1874,60),(836,1892,50),(934,1902,64),(1016,1900,48),(720,1930,46),(836,1968,42),(930,1996,52),(700,2010,50),(1030,1998,60),(1096,1960,44),(300,1930,40),(380,1886,40),(904,2070,50),(786,2078,40),(1130,1906,50)])

for kd,x,y,z,a,c in (('tulip',866,1988,38,-30,'#ffe05a'),('maple',1118,1996,38,40,'#ff5a4a'),('sycamore',1196,1938,40,-60,'#ffb637')):
    s.ellipse(x+4,y+6,z*.62,z*.2,'#0a4a94',opacity=.6); leaf(s,kd,x,y,z,a,c,sq=.55)

# ---- left bank and the sycamore
LB=[(-60,1800),(60,1806),(170,1826),(244,1858),(262,1912),(244,1972),(256,2040),(292,2104),(340,2160)]; P(sm(LB,False)+'H-60Z',s.grad('#14667a','#0e4a66')); P(sm(LB,False),stroke='#35aaa0',sw=7)
P(''.join(dab(R.uniform(150,236),R.uniform(1850,1960),R.uniform(10,15),R.uniform(-.5,.5)) for _ in range(9)),'#ff9a3d')
deer(s,214,1846,.64)
TP=[(-10,2090),(26,1980),(44,1800),(40,1600),(58,1440),(30,1330),(70,1310),(104,1400),(128,1330),(230,1262),(330,1236),(336,1258),(250,1296),(178,1370),(160,1480),(158,1640),(168,1800),(188,1950),(216,2056),(180,2090),(100,2060)]
T=sm(TP,True,.12); tc=s.clip(f'<path d="{T}"/>'); P(T,'#f6f3e6'); s.raw(f'<g clip-path="{tc}">')
P(sm([(120,1330),(330,1236),(336,1270),(190,1370),(166,1480),(164,1640),(174,1800),(198,1950),(250,2100),(120,2100),(118,1900),(112,1700),(116,1500)],True,.12),'#b2c2e2')
def flake(x,y,a,b,c): P(sm([(x+a*R.uniform(.6,1.1)*math.cos(t),y+b*R.uniform(.6,1.1)*math.sin(t)) for t in [math.tau*i/7+.2 for i in range(7)]],nd=0),c)
for i in range(40): x,y=R.uniform(20,190),1320+i*13.5+R.uniform(-8,8); flake(x,y,R.uniform(12,28),R.uniform(16,40),R.choice(['#cfc793','#a5b596','#c4b48f','#e0dab6']) if x<112 else R.choice(['#8fa0ba','#7f95a6','#9babb4']))
for i in range(64): x,y=R.uniform(4,232),1866+(i/64)**.8*220; flake(x,y,R.uniform(9,17),R.uniform(12,24),R.choice(['#a98a78','#8d6f6e','#c4a68a']) if x<118 else R.choice(['#7f6a80','#6b5a78','#94809a']))
P('M20 1664Q100 1684 200 1660V1674Q100 1698 20 1678Z','#35544a')
s.raw('</g>')
with s.at(98,1672):
    s.rect(-20,-27,50,64,NIGHT,r=10,opacity=.25); s.rect(-26,-32,50,64,'#7fa065',r=10); P('M8 -32H14a10 10 0 0 1 10 10V22a10 10 0 0 1 -10 10H8Z','#587a55'); P('M-20 -16a10 10 0 0 1 8 -10',stroke='#c3dda0',sw=4)
    s.rect(-18,-22,34,26,'#22304a',r=7); s.circle(-1,-9,9.5,'#0b1730'); s.circle(-1,-9,6,'#2f7fd0'); s.circle(-4,-12,2.4,'#ffffff'); P('M-11 12h20a10 9 0 0 1 -20 0Z','#eef3d8'); s.circle(-17,21,2.6,'#ff5c5c')
P('M196 1300C232 1340 246 1404 284 1441Q296 1449 330 1447',stroke='#c9d3e6',sw=11); P('M250 1396Q280 1408 326 1402',stroke='#c9d3e6',sw=7)
crown(s,[(30,1110,130),(190,1096,118),(330,1130,104),(440,1200,82),(-20,1240,120),(120,1230,122),(262,1240,104),(384,1280,76),(480,1290,54),(30,1350,92),(-20,1450,70)],AMB,61,9,.88,17)
cardinal(s,288,1440,.78)
for kd,x,y,z,a,c in (('sycamore',462,1500,50,24,'#ffb637'),('tulip',236,1590,46,-38,'#ffe05a'),('maple',486,1590,42,70,'#ff5a4a'),('oak',418,1640,44,-60,'#ff8a3d'),('beech',196,1500,38,50,'#ff8a3d')): leaf(s,kd,x,y,z,a,c)

# ---- fallen log
LOG=sm([(900,2075),(1100,2024),(1300,1986),(1520,1936),(1720,1890),(1760,1970),(1720,2050),(1500,2094),(1250,2150),(1040,2184),(912,2192)],True,.13)
P(LOG,'#8a5b5c'); lc=s.clip(f'<path d="{LOG}"/>'); s.raw(f'<g clip-path="{lc}">')
P('M880 2150C1100 2110 1400 2050 1760 1970V2120L880 2240Z','#5b3a5e'); P('M890 2086C1080 2030 1400 1968 1760 1882V1920C1400 2000 1100 2064 890 2112Z','#d9a07a')
for i in range(34):
    x=R.uniform(930,1680); t=R.uniform(.10,.97); y=2075-(x-900)*.226+t*(118+(x-900)*.045); w=R.uniform(60,170); P(f'M{f1(x)} {f1(y)}q{f1(w*.3)} {f1(-w*.10)} {f1(w*.5)} {f1(-w*.11)}t{f1(w*.5)} {f1(-w*.12)}',stroke='#f3c79c' if t<.24 else ('#6e4560' if t<.62 else '#3d2650'),sw=round(R.uniform(4,7),1))
s.raw('</g>')
s.ellipse(908,2134,36,60,'#eec294'); s.ellipse(908,2134,27,46,'#d39a72'); s.ellipse(908,2134,18,31,'#f0c79a'); s.ellipse(909,2134,8,14,'#c98a66')
for x,y,z in ((1040,2046,22),(1186,2012,18),(1486,1950,22),(1570,1932,18)): ivy(s,x,y,z,R)
for x,y,w in ((1066,2090,44),(1008,2104,62),(1052,2126,52),(1470,2020,40),(1424,2032,54)): bracket(s,x,y,w,x)
squirrel(s,1634,1916,.9)
s.raw(f'<g clip-path="{lc}"><ellipse cx="1290" cy="1998" rx="60" ry="8" transform="rotate(-12 1290 1998)" fill="#5b3a5e" opacity=".45"/></g>'); heron(s,1280,1990,.85)

# ---- Chip on a flat stone, testing the water
CX,CY,CZ=560,1842,285; OR='#ff8552'
P(sm([(360,2122),(470,2176),(640,2184),(800,2140),(760,2090),(400,2090)]),'#06305f',opacity=.5)
P(sm([(384,2090),(430,2110),(560,2120),(700,2112),(766,2090),(778,2122),(728,2150),(600,2164),(460,2158),(384,2128)],True,.13),'#6379b8'); P(sm([(700,2112),(766,2090),(778,2122),(728,2150),(676,2158),(682,2132)],True,.12),'#46589a')
P(sm([(384,2090),(428,2064),(520,2050),(640,2052),(730,2066),(768,2090),(700,2113),(560,2121),(436,2112)],True,.13),'#b4c4ee'); P(sm([(640,2052),(730,2066),(768,2090),(700,2113),(640,2117),(668,2088)],True,.12),'#93a6da')
P('M470 2118L480 2140L472 2156M560 2121L552 2140M628 2117L640 2136',stroke='#4a5c9c',sw=5); P(sm([(384,2092),(414,2070),(452,2060),(476,2070),(458,2084),(440,2082),(430,2100),(404,2106)],True,.17),'#55cf8e'); P('M400 2126Q420 2140 446 2146',stroke='#93a6da',sw=6)
P('M380 2136Q388 2150 410 2158M738 2164Q784 2148 794 2114',stroke='#e9fbff',sw=7); P('M804 2154q22 -12 28 -32',stroke='#8fe6fb',sw=5)
s.ellipse(CX+8,2088,122,13,'#4f62a6',opacity=.6)
s.ellipse(724,2093,38,6,'#4f62a6',opacity=.6)
for x,q in ((702,'#ff5c8a'),(722,'#ffd23f'),(742,'#3ae0b0')): s.rect(x-7,2042,14,46,'#eefaff',r=7); s.rect(x-7,2058,14,30,q,r=7); s.rect(x+2,2058,5,29,darken(q,.2),r=2.5); s.rect(x-9,2038,18,7,'#ffffff',r=3)
s.rect(690,2062,64,7,'#c98a5a',r=3); s.rect(688,2082,68,12,'#c98a5a',r=4); s.rect(688,2089,68,5,'#8f5a48',r=2.5)
P('M314 2103q10 -5 20 -5M356 2099q14 2 20 8',stroke='#dff8ff',sw=4.5); staff(s,342,1588,2114,18); P('M306 2111q8 8 30 8M350 2119q20 0 28 -7',stroke='#ffffff',sw=4.5); P('M318 2128q22 7 46 0',stroke='#8fe6fb',sw=3.5)
s.chip(CX,CY,CZ,arms=False,mood='joy',look=(5,-4),color=OR,shoes='#ffd23f',shadow=False); chip_gear(s,CX,CY,CZ,OR)
s.arm(423,1868,372,1930,346,1850,CZ,OR); s.glove(344,1846,CZ)
s.arm(697,1868,782,1886,800,1758,CZ,OR); jar(s,816,1664,116); s.glove(804,1744,CZ)
wren(s,340,1577,.86)

# ---- near bank: leaf litter, ferns, mushrooms, acorns
NB=[(-60,1985),(40,1998),(150,2030),(240,2074),(310,2128),(400,2158),(560,2170),(760,2166),(960,2164),(1120,2142),(1300,2110),(1500,2080),(1760,2036)]
PB=[(x+R.uniform(-8,8),R.uniform(8,17)) for x in range(372,900,19)]; oval=lambda x,y,a,b:f'M{f1(x-a)} {f1(y)}a{f1(a)} {f1(b)} 0 1 1 {f1(2*a)} 0a{f1(a)} {f1(b)} 0 1 1 {f1(-2*a)} 0Z'
edge=lambda x: next(a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]) for a,b in zip(NB,NB[1:]) if a[0]<=x<=b[0])
for j,q in enumerate((SL,VI,RO,TN)):
    G=[(x,edge(x)-3+(i%3)*2,a) for i,(x,a) in enumerate(PB) if i%4==j]; P(''.join(oval(x,y,a,a*.62) for x,y,a in G),darken(q,.12)); P(''.join(oval(x-a*.14,y-a*.18,a*.7,a*.34) for x,y,a in G),lighten(q,.38))
P(sm(NB,False)+'V2260H-60Z',s.grad('#1b7384','#0c3a5e','#06204a')); P(sm(NB,False),stroke='#3fbdae',sw=7)
for q,n in (('#d9573f',34),('#f28a1f',34),('#ffc24a',26),('#a83a55',22)):       # small litter
    d=''
    for _ in range(n): x=R.uniform(0,1700); y=R.uniform(edge(x)+16,2205); d+=dab(x,y,R.uniform(12,20),R.uniform(-.7,.7))
    P(d,q)
fox(s,178,2104,.75)
FG,FM,FD=['#2fc4a0','#1fa58f','#55d79b'],['#1fa58f','#158477','#2fb98a'],['#3ae0b0','#2fc4a0','#1c8f7a']
fern(s,2,2216,150,FM,3); fern(s,800,2226,104,FG,5,n=5); fern(s,1690,2214,176,FM,8); fern(s,1512,2222,150,FD,11); fern(s,446,2224,92,FD,14,n=5)
for x,y,h,c in ((1392,2180,84,'#ff6b57'),(1344,2190,60,'#ff8f4a'),(1436,2194,50,'#ff6b57')): shroom(s,x,y,h,c)
for kd,x,y,z,a,c in (('sycamore',92,2150,92,-24,'#ffb637'),('maple',196,2166,72,30,'#f0304a'),('tulip',292,2184,78,-50,'#ffe05a'),('oak',372,2196,72,64,'#ff7a3a'),('maple',556,2198,66,-20,'#ff5a4a'),('sycamore',664,2198,84,34,'#ffb637'),('beech',716,2186,50,80,'#ff9a3d'),('tulip',906,2200,72,-16,'#ffe05a'),('oak',994,2188,72,40,'#e85a3a'),
    ('sycamore',1096,2182,92,-30,'#ffc24a'),('maple',1200,2176,74,22,'#f0304a'),('beech',1268,2192,56,-60,'#ff9a3d'),('tulip',1262,2146,64,48,'#ffe05a'),('oak',1586,2168,80,-34,'#ff7a3a'),('maple',1614,2204,70,40,'#ff5a4a')): leaf(s,kd,x,y,z,a,c,sq=.66)
acorn(s,1146,2204,34,-60); acorn(s,246,2204,34,70); acorn(s,1476,2150,30,-30)
s.save('/home/user/sky-book/art/open-johns-hopkins.svg')
