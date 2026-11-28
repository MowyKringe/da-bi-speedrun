const fs=require('fs');
const ids=JSON.parse(fs.readFileSync('raw/unique_ids.json','utf8'));
const cards=require('./cards.json');
const byId={}; cards.forEach(c=>{if(!byId[c.id])byId[c.id]=c;});
function decode(s){return s.replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&laquo;/g,'«').replace(/&raquo;/g,'»').replace(/&nbsp;/g,' ').replace(/&mdash;/g,'—').replace(/&ndash;/g,'–').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>');}
function toLines(seg){
  let s=seg.replace(/<(br|\/p|\/li|\/h[1-6]|\/div)[^>]*>/gi,'\n');
  s=decode(s.replace(/<[^>]*>/g,' '));
  return s.split('\n').map(x=>x.replace(/\s+/g,' ').trim()).filter(Boolean);
}
const reqRe=/(требован|ждем от|ждём от|что для нас важно|что важно|важно для|ожида|навык|квалификац|что нужно|для этого нужно|какие детали|от кандидата|для успеха|портрет)/i;
const otherRe=/(предлаг|услови|преимуществ|бонус|мы даем|мы даём|о компании|о нас|о команде|плюсы|что вы получите)/i;
const stat=new Map(); let docsWithReq=0;
for(const id of ids){
  const h=fs.readFileSync('raw/details/'+id+'.html','utf8');
  let i=h.indexOf('vacancy-description__text'); if(i<0) continue; i=h.indexOf('>',i)+1;
  let seg=h.slice(i); const end=seg.indexOf('</article>'); if(end>0) seg=seg.slice(0,end);
  const lines=toLines(seg);
  let cur='other'; const req=[];
  for(const L of lines){
    const isHeading = L.length<90 && (/[:：]$/.test(L) || (L.length<70 && (reqRe.test(L)||otherRe.test(L))));
    if(isHeading){ cur = reqRe.test(L)?'req':(otherRe.test(L)?'offer':'other'); continue; }
    if(cur==='req') req.push(L);
  }
  if(!req.length) continue; docsWithReq++;
  const clauses=new Set();
  for(const L of req){
    for(let cl of L.split(/[;,.]/)){
      cl=cl.replace(/^[-–—•·\s]+/,'').replace(/\s+/g,' ').trim();
      if(cl.length<10||cl.length>120) continue;
      const key=cl.toLowerCase().replace(/ё/g,'е').replace(/\s+/g,' ');
      if(!/^[а-яa-z0-9"«(]/.test(key)) continue;
      clauses.add(key);
    }
  }
  for(const c of clauses){
    if(!stat.has(c)) stat.set(c,{n:0,shown:new Set(),comps:new Set()});
    const e=stat.get(c); e.n++; e.shown.add(id); const cc=byId[id]; if(cc) e.comps.add(cc.company);
  }
}
console.log('docs with requirement section',docsWithReq);
const arr=[...stat.entries()].map(([k,v])=>({k,n:v.n,comps:[...v.comps]})).sort((a,b)=>b.n-a.n);
arr.slice(0,60).forEach(x=>console.log(x.n,'|',x.k,'| comps:',x.comps.length,x.comps.slice(0,2).join('; ')));
fs.writeFileSync('raw/clauses.json',JSON.stringify(arr,null,1),'utf8');
