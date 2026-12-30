#!/usr/bin/env python3
"""python3 render.py art/KEY.svg [out.png]   Renders the SVG and lints it: text size, edges, overlaps, contrast, banned features."""
import sys,os,json,subprocess,re
from PIL import Image
src=sys.argv[1]; out=sys.argv[2] if len(sys.argv)>2 else '/tmp/sky-book/renders/'+os.path.basename(src).replace('.svg','.png')
os.makedirs(os.path.dirname(out),exist_ok=True); here=os.path.dirname(os.path.abspath(__file__))
r=subprocess.run(['node',here+'/render.cjs',src,out,'1'],capture_output=True,text=True)
if r.returncode: print('RENDER FAILED',r.stderr[-1500:]); sys.exit(1)
d=json.load(open(out[:-4]+'.json')); im=Image.open(out[:-4]+'.notext.png').convert('RGB'); T=d['t']; W,H=d['W'],d['H']; bad=[]
s=open(src,encoding='utf8').read()
for w in ('<filter','<image','<foreignObject','<script','<style','http://www.w3.org/1999/xlink'):
    if w in s: bad.append(f'BANNED feature {w}')
def lum(c):
    f=lambda v:v/12.92 if v<=.03928 else((v+.055)/1.055)**2.4; a=[f(v/255) for v in c]; return .2126*a[0]+.7152*a[1]+.0722*a[2]
hx=lambda h:tuple(int(h.lstrip('#')[i:i+2],16) for i in(0,2,4)) if len(h.lstrip('#'))==6 else tuple(int(c*2,16) for c in h.lstrip('#'))
cr=lambda a,b:(max(a,b)+.05)/(min(a,b)+.05)
for t in T:
    n=t['t'][:34]
    if t['fs']<25.5: bad.append(f'TOO SMALL {t["fs"]:.0f} (min 26): "{n}"')
    if t['x']<14 or t['y']<8 or t['x']+t['w']>W-14 or t['y']+t['h']>H-8: bad.append(f'OFF EDGE: "{n}" x={t["x"]:.0f}..{t["x"]+t["w"]:.0f} y={t["y"]:.0f}..{t["y"]+t["h"]:.0f}')
    if t['fill'] and t['fill'][0]=='#':
        L=lum(hx(t['fill'])); 
        if t['halo'] and t['halo'][0]=='#': c=cr(L,lum(hx(t['halo'])))
        else:
            v=[]; 
            for i in range(9):
                for j in range(3):
                    x=min(W-1,max(0,int(t['x']+t['w']*(i+.5)/9))); y=min(H-1,max(0,int(t['y']+t['h']*(.3+.2*j)))); v.append(cr(L,lum(im.getpixel((x,y)))))
            v.sort(); c=v[3]
        if c<4.0: bad.append(f'LOW CONTRAST {c:.1f} (need 4.5): "{n}" at {t["x"]:.0f},{t["y"]:.0f}')
for i,a in enumerate(T):
    for b in T[i+1:]:
        ox=min(a['x']+a['w'],b['x']+b['w'])-max(a['x'],b['x']); oy=min(a['y']+a['h']*.82,b['y']+b['h']*.82)-max(a['y']+a['h']*.18,b['y']+b['h']*.18)
        if ox>4 and oy>3: bad.append(f'TEXT OVERLAP: "{a["t"][:24]}" and "{b["t"][:24]}"')
words=sum(len(t['t'].split()) for t in T)
print(f'rendered {out} | {len(T)} text lines, {words} words | {os.path.getsize(src)/1024:.0f} KB')
if words>60: bad.append(f'WORDY: {words} words in the picture; aim for 40 or fewer')
print('LINT OK' if not bad else 'LINT PROBLEMS:\n - '+'\n - '.join(bad))
os.remove(out[:-4]+'.notext.png'); os.remove(out[:-4]+'.json')
