// node pack.cjs job.json : splits long lists into pages exactly as the browser flows them. Prints the number of items on each page, for each list.
const fs=require('fs'),{chromium}=require('playwright');(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();const p=await b.newPage({viewport:{width:816,height:1056}});const all={};
for(const j of jobs){fs.writeFileSync(j.file,j.doc);await p.goto('file://'+j.file);await p.evaluate(()=>document.fonts.ready);
 all[j.name]=await p.evaluate(async({items,cls,first})=>{const box=document.querySelector('#box'),out=[];let i=0;box.className=cls;box.innerHTML=items.join('');box.offsetHeight;await document.fonts.ready;await new Promise(r=>setTimeout(r,150));   /* the fonts load only once text needs them */while(i<items.length){box.className=cls+(out.length?'':' '+first);box.innerHTML=items.slice(i).join('');const lim=box.getBoundingClientRect().left+box.clientWidth+1;let k=0;
  for(const e of box.children){if(Math.max(...[...e.getClientRects()].map(r=>r.right))>lim)break;k++}
  while(k>1&&i+k<items.length&&box.children[k-1].tagName==='H3')k--;          // a heading never stands alone at the end of a page
  k=Math.max(1,k);out.push(k);i+=k}return out},j)}
console.log(JSON.stringify(all));await b.close()})()
