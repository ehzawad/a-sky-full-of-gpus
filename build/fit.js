// Shared by the page checker and the final build: picks the largest type size that fits each paper page, then evens out the gaps.
window.fitPages=()=>[...document.querySelectorAll('.page')].map(g=>{
  const o={id:g.id,cls:g.className,over:0,free:0,fs:0,where:''};
  if(g.classList.contains('paper')){
    const cs=[...g.querySelectorAll('.col')],body=g.querySelector('.body');let G=7;
    const use=c=>[...c.children].reduce((s,x)=>s+x.getBoundingClientRect().height,0)+G*(c.children.length-1);
    const avail=()=>body.getBoundingClientRect().bottom-cs[0].getBoundingClientRect().top;
    const size=()=>{for(let f=g.classList.contains('primer')?16.6:14.6;f>=12.85;f-=.1){g.style.setProperty('--fs',f.toFixed(1)+'px');const m=Math.max(...cs.map(use));
      if(m<=avail()||f<=12.95){o.fs=+f.toFixed(1);o.over=Math.max(0,Math.ceil(m-avail()));o.free=Math.max(0,Math.floor(avail()-m));o.where=use(cs[0])>use(cs[1])?'left':'right';break}}};
    size();for(const g2 of [5.5,4])if(o.over){G=g2;size()}          // a line too many: tighten the gaps a little before giving up
    cs.forEach(c=>{const s=(avail()-use(c))/(c.children.length-1);c.style.gap=(G+Math.max(0,Math.min(s,15)))+'px'});
    o.slack=cs.map(c=>Math.round(avail()-use(c)));
  }else if(g.classList.contains('people')){
    const ar=g.querySelector('.profs'),ps=[...g.querySelectorAll('.prof')];ar.style.alignItems='start';
    const need=()=>Math.max(...ps.map(x=>x.getBoundingClientRect().height)),have=()=>ar.getBoundingClientRect().height;
    for(let f=17.6;f>=13.2;f-=.2){g.style.setProperty('--pf',f.toFixed(1)+'px');o.fs=+f.toFixed(1);if(need()<=have()-(f>15.6?26:0))break}
    o.over=Math.ceil(need()-have());o.free=-o.over;
  }else{
    const lim=g.getBoundingClientRect().bottom-(g.querySelector('.foot')?34:0);let m=0;
    for(const e of g.querySelectorAll('[data-fit]'))m=Math.max(m,e.getBoundingClientRect().bottom,e.scrollHeight>e.clientHeight+1?lim+e.scrollHeight-e.clientHeight:0);
    if(m)o.over=Math.ceil(m-lim);
    for(const e of g.querySelectorAll('[data-fit],[data-fit]>*'))if(e.scrollWidth>e.clientWidth+2){o.over=Math.max(o.over,e.scrollWidth-e.clientWidth);o.where='sideways'}
  }
  return o});
