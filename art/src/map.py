"""The national GPU sky: every campus is a disc of dots, one dot per GPU, near its true position. A magnifying glass enlarges the crowded Northeast."""
import sys, json, math, re, subprocess; sys.path.insert(0,'/home/user/sky-book/kit')
from kit import *
U=json.load(open('/home/user/sky-book/data/unis.json')); M=json.load(open('/home/user/sky-book/data/usmap.json')); FAM=['B300','B200','GH200','H200','H100']
s=Scene('map','plum-night',title='The GPU map of American universities',desc='A map of the United States at night. Each campus is a round cluster of dots, one dot for each GPU. A magnifying glass enlarges the Northeast.')
s.sky('#150a3a','#2a1266','#4b1f86')
W='/tmp/sky-book/fontwork'; pr=json.loads(subprocess.run(['node',W+'/project.cjs']+[f"{u['lon']},{u['lat']}" for u in U],capture_output=True,text=True,cwd=W).stdout)
# Alaska and Hawaii have no campus on the list; their inset would sit where nothing happens, so only the 48 states are drawn
def lower48(d):
    out=[]
    for p in re.findall(r'M[^M]+',d):
        q=[tuple(map(float,a)) for a in re.findall(r'(-?[\d.]+),(-?[\d.]+)',p)]
        if not all(x<335 and y>455 for x,y in q): out.append(p)
    return ''.join(out)
nation,borders=lower48(M['nation']),lower48(M['borders'])
C,DOT=1.5,1.17; k=1.222; ox,oy=10,40
LENS={'harvard','mit','yale','vermont','cornell','rit','princeton','nyu','penn','johns-hopkins','carnegie-mellon'}
s.raw(f'<defs><path id="nat" d="{nation}"/><path id="brd" d="{borders}" fill="none" stroke-linejoin="round"/></defs>')
s.raw(f'<g transform="translate({ox+7} {oy+12}) scale({k})"><use href="#nat" fill="#0d0528" opacity=".55"/></g><g transform="translate({ox} {oy}) scale({k})"><use href="#nat" fill="#5b2ca0"/><use href="#brd" stroke="#7d4cc4" stroke-width="1.2"/></g>')
P=[]
for u,(x,y) in zip(U,pr):
    n=sum(u['counts'].values()); P.append(dict(u=u,n=n,r=max(6,C*math.sqrt(n)+2),px=x,py=y,lens=u['slug'] in LENS,lab=u['short'],size=23 if u['slug'] in LENS else 25)); P[-1]['lw']=text_w(u['short'],P[-1]['size'],700)
# the lens: center and zoom chosen from the campuses inside it
LX,LY,LR=1306,704,268; I=[p for p in P if p['lens']]
cx=(min(p['px'] for p in I)+max(p['px'] for p in I))/2+3; cy=(min(p['py'] for p in I)+max(p['py'] for p in I))/2+8; z=2.62
for p in P: p['tx'],p['ty']=(LX+(p['px']-cx)*z,LY+(p['py']-cy)*z) if p['lens'] else (ox+p['px']*k,oy+p['py']*k)
NUDGE={'ut-austin':(-70,10),'texas-am':(34,30),'illinois':(-40,22),'chicago':(40,2),'northwestern':(40,-66),'purdue':(30,22),'indiana':(20,40),'wisconsin':(-44,-24),'clemson':(40,-8),'georgia-tech':(-28,14),'stanford':(20,-8),'caltech':(6,-8),'uc-san-diego':(4,8),'central-florida':(-6,30),'florida':(-34,-8),'virginia':(-6,10),'harvard':(-24,-58),'mit':(24,34),'yale':(4,26),'nyu':(56,44),'princeton':(-34,-4),'penn':(38,86),'johns-hopkins':(-50,42),'cornell':(-6,-4),'rit':(-24,-8),'vermont':(-26,-8),'carnegie-mellon':(40,-42)}
for p in P: a,b=NUDGE.get(p['u']['slug'],(0,0)); p['hx'],p['hy']=p['tx']+a,p['ty']+b; p['x'],p['y']=p['hx'],p['hy']
def box(p): return (p['x']-max(p['r'],p['lw']/2)-3,p['y']-p['r']-3,p['x']+max(p['r'],p['lw']/2)+3,p['y']+p['r']+29)
def relax(G,keep):
    for it in range(3000):
        mv=0
        for i,a in enumerate(G):
            for b in G[i+1:]:
                A,B=box(a),box(b); w=min(A[2],B[2])-max(A[0],B[0]); h=min(A[3],B[3])-max(A[1],B[1])
                # a disc may slide past the empty corners next to a short label
                if w>0 and h>0 and (math.hypot(a['x']-b['x'],a['y']-b['y'])<a['r']+b['r']+7 or w>6 and h>6):
                    wa=b['n']/(a['n']+b['n']); wb=1-wa
                    if w<h: g=1 if a['x']<b['x'] else -1; d=w/2+.4; a['x']-=g*d*2*max(.15,wa); b['x']+=g*d*2*max(.15,wb)
                    else: g=1 if a['y']<b['y'] else -1; d=h/2+.4; a['y']-=g*d*2*max(.15,wa); b['y']+=g*d*2*max(.15,wb)
                    mv+=1
        e=.05 if it<2200 else 0
        for p in G: p['x']+=(p['hx']-p['x'])*e; p['y']+=(p['hy']-p['y'])*e; keep(p)
        if it>2200 and not mv: break
def k_main(p): h=max(p['r'],p['lw']/2)+8; p['x']=min(1012-h if p['y']>430 else 1590-h,max(h+4,p['x'])); p['y']=min(1000-p['r']-36,max(p['r']+14,p['y']))
def k_lens(p):
    dx,dy=p['x']-LX,p['y']+12-LY; d=math.hypot(dx,dy); lim=LR-20-max(p['r']+8,min(p['lw']/2,46))
    if d>lim: p['x']=LX+dx*lim/d; p['y']=LY-12+dy*lim/d
relax([p for p in P if not p['lens']],k_main); relax(I,k_lens)
# small ring on the main map and the two lines to the lens
sx,sy,sr=ox+cx*k,oy+cy*k,LR*k/z
D=math.hypot(LX-sx,LY-sy); base=math.atan2(LY-sy,LX-sx); off=math.acos((sr-LR)/D)
for g in (1,-1): t=base+g*off; s.line(sx+sr*math.cos(t),sy+sr*math.sin(t),LX+LR*math.cos(t),LY+LR*math.sin(t),'#ffe680',3,opacity=.75)
s.circle(sx,sy,sr,'#ffffff',opacity=.10); s.circle(sx,sy,sr,'none',stroke='#ffe680',sw=4)
for p in I: s.circle(ox+p['px']*k,oy+p['py']*k,3.6,'#ffe680')
# magnifying glass
a=math.radians(43)
with s.at(LX+(LR+8)*math.cos(a),LY+(LR+8)*math.sin(a),1,43): s.rect(-6,-21,60,42,'#c98a12'); s.rect(-6,-21,60,16,'#ffcf4a'); s.rect(44,-33,260,66,'#7a3ff0',r=20); s.rect(44,-33,260,24,'#a67bff',r=12); s.rect(62,-33,14,66,'#ffcf4a')
s.circle(LX+6,LY+10,LR+20,'#0b0424',opacity=.45); s.circle(LX,LY,LR+18,'#c98a12'); s.circle(LX-2,LY-3,LR+15,'#ffcf4a'); s.circle(LX,LY,LR+3,'#a86d06')
s.raw(f'<clipPath id="lens"><circle cx="{LX}" cy="{LY}" r="{LR}"/></clipPath><g clip-path="url(#lens)"><rect x="{LX-LR}" y="{LY-LR}" width="{2*LR}" height="{2*LR}" fill="#26105e"/><g transform="translate({f1(LX-cx*z)} {f1(LY-cy*z)}) scale({z})"><use href="#nat" fill="#6f3bbd"/><use href="#brd" stroke="#9c6ee2" stroke-width=".7"/></g></g>')
for p in P:
    d=math.hypot(p['x']-p['tx'],p['y']-p['ty'])
    if d>p['r']+5: s.line(p['tx'],p['ty'],p['x']+(p['tx']-p['x'])*p['r']/d,p['y']+(p['ty']-p['y'])*p['r']/d,'#ffe680',2.8,opacity=.9)
for p in P:
    s.circle(p['x'],p['y'],p['r']+2.5,'#1a0b45',opacity=.8); seq=[f for f in FAM for _ in range(p['u']['counts'].get(f,0))]; pos={}
    for i in range(p['n']): R=C*math.sqrt(i+.5); t=i*2.399963; pos.setdefault(seq[i],[]).append((p['x']+R*math.cos(t),p['y']+R*math.sin(t)))
    for f,v in pos.items(): s.raw(f'<g fill="{GPU_COL[f]}" data-stars="{f}:{len(v)}">'+''.join(f'<circle cx="{f1(a)}" cy="{f1(b)}" r="{DOT}"/>' for a,b in v)+'</g>')
for p in P:
    if math.hypot(p['x']-p['tx'],p['y']-p['ty'])>p['r']+5: s.circle(p['tx'],p['ty'],5.4,'#ffe680',stroke='#2a1266',sw=2)
for p in P: s.label(p['x'],p['y']+p['r']+14,p['lab'],size=p['size'],color='#ffffff',halo='#2a1266')
# Chip explains the dots
s.chip(150,846,150,pose='point_up',mood='joy',color='#ffb300',shoes='#ff6392',hat='explorer')
s.speech(420,872,'Each dot is one GPU',tail=(-205,-26),size=30,maxw=330)
json.dump([dict(slug=p['u']['slug'],name=p['u']['name'],n=p['n'],x=round(p['x']/16,2),y=round(p['y']/10,2),w=round((p['r']+3)*2/16,2)) for p in P],open('/home/user/sky-book/data/mapspots.json','w'))
s.save('/home/user/sky-book/art/map.svg'); print('moved most:',sorted(((round(math.hypot(p['x']-p['tx'],p['y']-p['ty'])),p['lab']) for p in P),reverse=True)[:10])
