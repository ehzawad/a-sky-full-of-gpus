// node thumbs.cjs jobs.json : draws the four pictures of each chapter on one 1280 x 800 sheet (lossless PNG, turned into lossless WebP by web.py)
const fs=require('fs'),{chromium}=require('playwright');(async()=>{const J=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:800}});
for(const j of J){await p.setContent('<style>*{margin:0}body{display:grid;grid-template-columns:640px 640px;grid-auto-rows:400px;background:#e9e2fa}svg{width:640px;height:400px;display:block}</style>'+j.svg.map(f=>f?`<div>${fs.readFileSync(f,'utf8')}</div>`:'<div></div>').join(''));await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:j.out})}
await b.close()})()
