// node render.cjs in.svg out.png [scale]  -> renders, and prints a lint report on every text element
const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const [,,src,out,scale]=process.argv;const svg=fs.readFileSync(src,'utf8');const [,W,H]=svg.match(/viewBox="0 0 (\d+) (\d+)"/).map(Number);
const b=await chromium.launch();const p=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:+scale||1});
await p.setContent(`<body style="margin:0"><div id=h style="width:${W}px;height:${H}px">${svg}</div>`);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(80);
await p.screenshot({path:out});
const t=await p.evaluate(()=>[...document.querySelectorAll('text')].map(e=>{const r=e.getBoundingClientRect();const m=e.getScreenCTM();const s=Math.hypot(m.a,m.b);return{t:e.textContent,x:r.x,y:r.y,w:r.width,h:r.height,fs:parseFloat(e.getAttribute('font-size'))*s,fill:e.getAttribute('fill'),halo:e.getAttribute('stroke')}}));
await p.evaluate(()=>document.querySelectorAll('text').forEach(e=>e.style.visibility='hidden'));const nt=out.replace(/\.png$/,'.notext.png');await p.screenshot({path:nt});
fs.writeFileSync(out.replace(/\.png$/,'.json'),JSON.stringify({W,H,scale:+scale||1,t}));await b.close()})()
