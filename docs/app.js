// A Sky Full of GPUs: the web edition. All content comes from book.json; nothing here is fetched from other sites.
{
const $=(s,r=document)=>r.querySelector(s), esc=t=>String(t??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const rich=t=>esc(t).replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replace(/\*(.+?)\*/g,'<i>$1</i>'), num=n=>Number(n).toLocaleString('en-US');
const FAM=['H100','H200','GH200','B200','B300'], COL={H100:'#b9a7ea',H200:'#ffb300',GH200:'#12a594',B200:'#ff4f9a',B300:'#e5341f'};
let B=null, dl=null, newer=false, topic='', q='';
const tot=u=>FAM.reduce((s,f)=>s+(u.counts[f]||0),0), OLD=['H100','GH200'], cnt=u=>newer?FAM.reduce((s,f)=>s+(OLD.includes(f)?0:u.counts[f]||0),0):tot(u);   // a GH200 holds an H100 chip
const paras=L=>L.map(([h,t])=>`<section><h3>${esc(h)}</h3><p>${rich(t)}</p></section>`).join('');
const myth=(a,b,s1,s2)=>`<div class="myth"><div style="${s1}"><b>You might assume</b>${rich(a)}</div><div style="${s2}"><b>Actually</b>${rich(b)}</div></div>`;
const thumb=k=>{const [s,x,y]=B.papers[k].t;return`<span class="tn"><img loading="lazy" src="art/t-${s}.webp" alt="" style="transform:translate(${-50*x}%,${-50*y}%)"></span>`};
const save=k=>`<button data-svg="${k}">Save picture (SVG)</button><button data-png="${k}">Save picture (PNG, 4800 wide)</button>`;

function ranking(){
  const L=[...B.unis].sort((a,b)=>cnt(b)-cnt(a)||a.rank-b.rank), mx=cnt(L[0]);
  $('#rows').innerHTML=L.map((u,i)=>`<a class="rk" href="#${u.slug}"><span>${i+1}</span><span>${esc(u.short)}</span><span class="b">${FAM.filter(f=>u.counts[f]&&!(newer&&OLD.includes(f))).map(f=>`<i style="width:${(100*u.counts[f]/mx).toFixed(2)}%;background:${COL[f]}"></i>`).join('')}</span><span>${num(cnt(u))}</span></a>`).join('');
  $('#strict').hidden=!newer;
  document.querySelectorAll('.sw button').forEach(b=>b.setAttribute('aria-pressed',String((b.dataset.n==='1')===newer)));
}
function cards(){
  const w=q.toLowerCase().split(/\s+/).filter(Boolean);
  const L=B.order.filter(k=>{const p=B.papers[k];return(!topic||p.topic===topic)&&w.every(x=>p.hay.includes(x))});
  $('#cards').innerHTML=L.map(k=>{const p=B.papers[k];return`<a class="card" href="#${k}">${thumb(k)}<h3>${esc(p.headline)}</h3><p>${esc(p.prof)}, ${esc(p.uni)}, ${p.year}</p></a>`}).join('')||'<p>No paper matches. Try another word.</p>';
  $('#found').textContent=`${L.length} of ${B.order.length} papers`;
  document.querySelectorAll('.chips button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.t===topic)));
}
function home(){
  const F=B.front, T=[...new Set(B.order.map(k=>B.papers[k].topic))].sort();
  $('#rest').innerHTML=`
<section class="band map" id="map"><div class="in"><h2>${esc(F.map_head)}</h2><p class="lead">${rich(F.map_text)} Tap a disc to open its chapter.</p><div class="mapbox"><img src="art/map.svg" alt="Map of the United States with one disc of dots for each university">${B.spots.map(s=>`<button class="spot" data-go="${s.slug}" aria-label="${esc(s.name)}, ${num(s.n)} GPUs" style="left:${s.x}%;top:${s.y}%;width:${s.w}%"></button>`).join('')}</div><p class="tip" id="tip" aria-live="polite">${esc(F.map_hint)}</p></div></section>
<section class="band" id="ranking"><div class="in"><h2>${esc(F.rank_head)}</h2><p class="lead">${rich(F.rank_text)}</p><div class="sw"><button data-n="0">All modern GPUs</button><button data-n="1">H200, B200 and B300 only</button></div><p class="strict" id="strict" hidden>${rich(F.strict_note)}</p><div class="key">${FAM.map(f=>`<span><i style="background:${COL[f]}"></i>${f}</span>`).join('')}</div><div id="rows"></div></div></section>
<section class="band pr" id="primer"><div class="in"><h2>AI in eight pictures</h2><p class="lead">New to this? Open these first. Each one takes about a minute.</p>${B.primer.map(p=>`<details id="${p.key}"><summary><img loading="lazy" src="art/${p.key}.svg" alt="">${esc(p.headline)}</summary><div class="pbody"><img loading="lazy" src="art/${p.key}.svg" alt="${esc(p.alt)}"><p style="font-size:16px;margin-top:8px">${rich(p.caption)}</p>${p.table?`<table class="spec"><tr><th></th>${p.table.cols.map(c=>`<th>${esc(c)}</th>`).join('')}</tr>${p.table.rows.map(r=>`<tr>${r.map(c=>`<td>${esc(c)}</td>`).join('')}</tr>`).join('')}</table>`:''}<div class="cols"><div>${paras(p.left)}</div><div>${paras(p.right)}${myth(p.assume,p.actually,'background:#5b1a3a;color:#fff','background:#ffd23f')}<p style="margin-top:14px;font-size:16px">${rich(p.note)}</p></div></div></div></details>`).join('')}</div></section>
<section class="band" id="papers"><div class="in"><h2>All 120 papers</h2><div class="find"><input id="q" type="search" placeholder="Find a word, a professor or a university" aria-label="Find a paper"><div class="chips"><button data-t="">All topics</button>${T.map(t=>`<button data-t="${esc(t)}">${esc(t[0].toUpperCase()+t.slice(1))}</button>`).join('')}</div><p id="found" aria-live="polite" class="g" style="font-weight:700"></p></div><div class="grid" id="cards"></div></div></section>
<section class="band th" id="threads"><div class="in"><h2>What 120 papers add up to</h2><img loading="lazy" src="art/back-threads.svg" alt="A huge patchwork quilt with 120 patches, one for each paper. Three GPU characters tie far-apart patches together with pink, yellow and blue thread." style="border-radius:16px;margin-top:20px;width:100%"><p style="font-size:16px;margin-top:8px">${rich(F.patterns.caption)}</p><div class="ths">${F.patterns.threads.map(t=>`<div><h3>${esc(t.h)}</h3><p>${rich(t.t)}</p><ul>${t.keys.map(k=>`<li><a href="#${k}">${thumb(k)}<span>${esc(B.papers[k].headline)}</span></a></li>`).join('')}</ul></div>`).join('')}</div>
<h2 style="margin-top:56px" id="machines-used">${esc(F.patterns.compute_head)}</h2><p class="lead">${rich(F.patterns.compute_text)}</p><h3 style="margin-top:22px">Each dot is one paper, in the year it came out. Tap a dot to open it.</h3><div class="tlb">${F.patterns.svg}</div><p id="dot" aria-live="polite">Point at a dot to see which paper it is.</p><div class="cbs">${F.patterns.compute.map(([k,a,v])=>`<div><i style="background:${F.patterns.cat[k][0]};border-color:${F.patterns.cat[k][1]}"></i><b>${v}</b> ${esc(a)}</div>`).join('')}</div></div></section>
<section class="band askb" id="ask"><div class="in"><h2>${esc(F.ask.head)}</h2><p class="lead">${rich(F.ask.lead)}</p><div class="aqs">${F.ask.items.map(t=>`<div class="aq" style="background:${t.c}"><div class="ai">${t.svg}</div><div><h3>${esc(t.q)}</h3><p>${rich(t.a)}</p>${t.refs.map(([k,l])=>`<a href="#${k}">${esc(l)}</a>`).join('')}</div></div>`).join('')}</div></div></section>
<section class="band unk" id="unknowns"><div class="in"><h2>${esc(F.unk_head)}</h2><img loading="lazy" src="art/front-iceberg.svg" alt="${esc(F.unk_alt)}" style="border-radius:16px;margin-top:20px;width:100%"><div class="four">${F.unknowns.map(([h,L],i)=>`<div style="background:${['#ffffff','#ffcf33','#ff9d80','#3b1a78'][i]};color:${i===3?'#fff':'#1d1238'}"><h3>${esc(h)}</h3>${L.map(t=>`<p>${rich(t)}</p>`).join('')}</div>`).join('')}</div><div class="four"><div style="background:#0a5f63"><h3>Counted</h3>${F.counted.map(t=>`<p>${rich(t[0].toUpperCase()+t.slice(1))}.</p>`).join('')}</div><div style="background:#0a5f63"><h3>Not counted</h3>${F.not_counted.map(t=>`<p>${rich(t[0].toUpperCase()+t.slice(1))}.</p>`).join('')}</div></div></div></section>
<section class="band" id="words"><div class="in"><h2>Words worth knowing</h2><div class="words">${B.words.map(w=>`<p><b>${esc(w.term)}</b> ${rich(w.def)}</p>`).join('')}</div></div></section>
<section class="band srcs" id="sources" style="background:#f4f0fd"><div class="in"><h2>Where the GPU counts come from</h2><p class="lead">Every machine, how we got its number, and a page you can check. Read in December 2026.</p><div style="margin-top:18px">${B.unis.map(u=>`<details><summary>${u.rank}. ${esc(u.name)}: ${num(tot(u))}</summary><ul>${u.machines_src.map(m=>`<li><b>${esc(m.name)}, ${num(m.count)} ${esc(m.family)}</b> (${esc(m.how)}). <a href="${esc(m.url)}">${esc(m.url.replace(/^https?:\/\/(www\.)?/,''))}</a></li>`).join('')}${u.not_counted?`<li>Not counted: ${rich(u.not_counted)}</li>`:''}</ul></details>`).join('')}</div></div></section>`;
  ranking(); cards(); const tb=$('.tlb'); tb.scrollLeft=tb.scrollWidth;
}
function chapter(u){
  const p=u.v, i=B.unis.indexOf(u), pv=B.unis[i-1], nx=B.unis[i+1], el=$('#chapter');
  el.style.cssText=`--paper:${p.paper};--ink:${p.ink};--deep:${p.deep};--a:${p.a};--ona:${p.ona};--b:${p.b};--onb:${p.onb};--cap:${p.cap}`;
  const paper=k=>{const d=B.papers[k];return`<article class="paper" id="${k}"><figure><img src="art/${k}.svg" alt="${esc(d.alt)}"><figcaption><b>The picture.</b> ${rich(d.caption)}</figcaption></figure><div class="txt in"><h3 class="h">${esc(d.headline)}</h3><p class="by"><i>${esc(d.title.trim().replace(/([^.?!])$/,'$1.'))}</i> ${rich(d.authors_html.replace(/\.$/,''))}. ${esc(d.venue)}, ${d.year}. <b>${num(d.citations)} citations.</b></p><div class="cols"><div><section><h3>The problem</h3><p>${rich(d.problem)}</p></section><section><h3>The big idea</h3><p>${rich(d.idea)}</p></section><section><h3>How it works</h3><ol class="steps">${d.steps.map((s,j)=>`<li><b>${j+1}</b><span>${rich(s)}</span></li>`).join('')}</ol></section>${d.word&&d.word.term?`<section><p><b>New word, ${esc(d.word.term)}:</b> ${rich(d.word.def)}</p></section>`:''}</div><div><section><h3>What they found</h3><div class="fd">${d.found.map(x=>`<b>${esc(x.big)}</b><span>${rich(x.text)}</span>`).join('')}</div></section>${myth(d.assume,d.actually,'background:var(--deep);color:#fff','background:var(--b);color:var(--onb)')}<section style="margin-top:16px"><p><b>Left open:</b> ${rich(d.unknown)}</p></section><section style="margin-top:10px"><p style="font-size:15.5px"><b>Computer used:</b> ${rich(d.compute)}</p></section></div></div><div class="act"><a href="${esc(d.url)}">Read the real paper</a>${dl?save(k):''}</div></div></article>`};
  el.innerHTML=`<div class="top"><img src="art/open-${u.slug}.svg" alt="${esc(u.opener_alt)}"><div class="r"><h2>The machines</h2>${u.machines.map(m=>`<div class="mrow"><span class="n" style="color:${{H100:'#fff',H200:'#ffd23f',GH200:'#5ff0d0',B200:'#ff9ccb',B300:'#ff9a7a'}[m.model==='several kinds'?'':m.family]||'#d9ccff'}">${num(m.count)}</span><div><h4>${esc(m.name)}: ${esc(m.model)}</h4>${rich(m.note)}</div></div>`).join('')}${u.story.map(t=>`<p class="st">${rich(t)}</p>`).join('')}${u.pic?`<p class="st pic"><b>The picture.</b> ${rich(u.pic)}</p>`:''}${dl?`<div class="act">${save('open-'+u.slug).replaceAll('<button','<button style="box-shadow:inset 0 0 0 2px #fff"')}</div>`:''}</div></div>
<div class="band sure" style="padding-block:24px"><div class="in cols"><p><b class="g">What we are sure of.</b> ${rich(u.sure)}</p><p><b class="g">What we are not sure of.</b> ${rich(u.unsure)}</p></div></div>
${u.professors.map((f,j)=>`<div class="band"><div class="in prof"><div class="em" style="background:${j?p.d:p.a}">${f.svg}</div><div><h2>${esc(f.name)}</h2><p style="font-size:16px;margin-top:4px">${esc(f.role)}</p><p class="q">${esc(f.question)}</p><p>${rich(f.bio)}</p></div></div></div>${f.papers.map(paper).join('')}`).join('')}
<div class="nx">${pv?`<a href="#${pv.slug}" style="background:${pv.v.deep}"><small>Chapter ${pv.rank}</small>${esc(pv.short)}</a>`:'<a href="#ranking" style="background:#2c0f47"><small>Back to</small>the ranking</a>'}${nx?`<a href="#${nx.slug}" style="background:${nx.v.deep}"><small>Chapter ${nx.rank}</small>${esc(nx.short)}</a>`:'<a href="#unknowns" style="background:#0a5f63"><small>Last stop</small>What we do not know</a>'}</div>`;
}
let shown=null;
function route(first){
  const h=decodeURIComponent(location.hash.slice(1)); if(!B)return;
  const d=B.papers[h], u=B.unis.find(x=>x.slug===(d?d.slug:h));
  $('#home').hidden=$('#rest').hidden=!!u; $('#chapter').hidden=!u;
  if(u){ if(shown!==u){chapter(u);shown=u} document.title=`${u.short}: a sky full of GPUs`; const t=d&&document.getElementById(h); t?t.scrollIntoView({behavior:'instant'}):scrollTo({top:0,behavior:'instant'}) }
  else{ shown=null; $('#chapter').innerHTML=''; document.title='A sky full of GPUs'; const t=h&&h!=='top'&&document.getElementById(h); if(t){if(t.tagName==='DETAILS')t.open=true; t.scrollIntoView({behavior:first?'instant':'auto'})}else if(!first||h==='top')scrollTo(0,0) }
}
async function picture(k,png,btn){
  const old=btn.textContent; btn.textContent='Preparing…';
  try{ const t=await(await fetch(`art/${k}.svg`)).text();
    if(!png)await dl.save({filename:k+'.svg',data:new Blob([t],{type:'image/svg+xml'})});
    else{ const [,w,h]=t.match(/viewBox="0 0 (\d+) (\d+)"/).map(Number), W=4800, H=Math.round(4800*h/w), im=new Image(), url=URL.createObjectURL(new Blob([t.replace('<svg ',`<svg width="${W}" height="${H}" `)],{type:'image/svg+xml'}));
      await new Promise((ok,no)=>{im.onload=ok;im.onerror=no;im.src=url}); const c=document.createElement('canvas'); c.width=W;c.height=H; c.getContext('2d').drawImage(im,0,0,W,H); URL.revokeObjectURL(url);
      await dl.save({filename:k+'.png',data:await new Promise(r=>c.toBlob(r,'image/png'))}) }
    btn.textContent='Saved' }catch(e){btn.textContent='Not saved, try again'}
  setTimeout(()=>btn.textContent=old,2600);
}
document.addEventListener('click',e=>{const b=e.target.closest('button'); if(!b)return;
  if(b.dataset.n){newer=b.dataset.n==='1';ranking()} else if('t'in b.dataset){topic=b.dataset.t;cards()} else if(b.dataset.go)location.hash=b.dataset.go; else if(b.dataset.svg)picture(b.dataset.svg,false,b); else if(b.dataset.png)picture(b.dataset.png,true,b)});
document.addEventListener('input',e=>{if(e.target.id==='q'){q=e.target.value;cards()}});
const tip=e=>{const b=e.target.closest?.('.spot'); if(!b)return; const u=B.unis.find(x=>x.slug===b.dataset.go); $('#tip').innerHTML=`<b>${u.rank}. ${esc(u.name)}</b><br>${num(tot(u))} modern AI GPUs: ${FAM.filter(f=>u.counts[f]).map(f=>`${num(u.counts[f])} ${f}`).join(', ')}`};
const dot=e=>{const a=e.target.closest?.('.tlb a'); if(!a)return; const d=B.papers[a.dataset.k]; $('#dot').innerHTML=`<b>${esc(d.headline)}</b> ${esc(d.prof)}, ${d.year}. Computer used: ${rich(d.compute)}`};
document.addEventListener('mouseover',dot); document.addEventListener('focusin',dot);
document.addEventListener('mouseover',tip); document.addEventListener('focusin',tip);
document.addEventListener('keydown',e=>{if(!shown||e.target.matches('input')||e.altKey||e.metaKey||e.ctrlKey)return; const i=B.unis.indexOf(shown)+(e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0); if(B.unis[i]&&B.unis[i]!==shown)location.hash=B.unis[i].slug});
addEventListener('hashchange',()=>route(false));
(async()=>{ try{ B=await(await fetch('book.json')).json(); for(const k of B.order){const p=B.papers[k];p.hay=[p.headline,p.title,p.prof,p.uni,p.topic,p.problem,p.idea,p.authors_html].join(' ').toLowerCase()}
  $('#load').hidden=true; home(); const P=B.pdf;
  if(P){const a=$('#pdf'); a.href=P.url; a.target='_blank'; a.rel='noopener'; a.textContent='Open the print book (PDF)'}
  $('#foot').innerHTML=(P?`<p class="get"><a class="btn" href="${esc(P.url)}" target="_blank" rel="noopener">Open the print book</a><button class="btn two" id="save" hidden>Save it as a file</button><span>PDF, ${P.pages} pages, ${P.mb} MB</span></p>`:'')+B.front.colophon.map(t=>`<p style="margin-top:8px;max-width:90ch">${rich(t).replace(/(creativecommons\.org\/licenses\/by\/4\.0|github\.com\/ehzawad\/a-sky-full-of-gpus)/g,'<a href="https://$1" target="_blank" rel="noopener" style="color:inherit">$1</a>')}</p>`).join(''); route(true);
  if(window.claude?.use){dl=await claude.use('downloads');
    if(dl&&P){const s=$('#save'); s.hidden=false; s.onclick=async()=>{const t=s.textContent; s.textContent='Saving'; try{await dl.save({filename:'A Sky Full of GPUs.pdf',data:await(await fetch(P.url)).blob()}); s.textContent='Saved'}catch(e){s.textContent='Not saved. Use the other button'} setTimeout(()=>s.textContent=t,3000)}}
    if(dl&&shown){const y=scrollY; chapter(shown); scrollTo({top:y,behavior:'instant'})}}
 }catch(e){ $('#load').textContent='The book could not be opened. Please reload the page.'; console.error(e) } })();
}
