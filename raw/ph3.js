const fs=require('fs');
const ids=JSON.parse(fs.readFileSync('raw/unique_ids.json','utf8'));
const cards=require('./cards.json');
const byId={}; cards.forEach(c=>{ if(!byId[c.id]) byId[c.id]=c; });
function decode(s){return s.replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&laquo;/g,'«').replace(/&raquo;/g,'»').replace(/&nbsp;/g,' ').replace(/&mdash;/g,'—').replace(/&ndash;/g,'–').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&middot;/g,'·');}
function stripTags(s){return decode(s.replace(/<[^>]*>/g,' ').replace(/\s+/g,' ').trim());}
const map=new Map(); // key -> {count, variants:Map, comps:Set, ids:Set}
for(const id of ids){
  const h=fs.readFileSync('raw/details/'+id+'.html','utf8');
  const i=h.indexOf('vacancy-description__text'); if(i<0) continue;
  let seg=h.slice(i); const end=seg.indexOf('</article>'); if(end>0) seg=seg.slice(0,end);
  const units=[...seg.matchAll(/<li>([\s\S]*?)<\/li>/g)].map(m=>m[1]).concat([...seg.matchAll(/<p>([\s\S]*?)<\/p>/g)].map(m=>m[1]));
  const seen=new Set();
  for(let u of units){
    let t=stripTags(u).replace(/^[-–—•·\s]+/,'').trim().replace(/\s+/g,' ');
    if(t.length<18||t.length>160) continue;
    const key=t.toLowerCase().replace(/[.;,:!]+$/,'').replace(/\s+/g,' ').replace(/ё/g,'е');
    if(seen.has(key)) continue; seen.add(key);
    if(!map.has(key)) map.set(key,{count:0,variants:new Map(),comps:new Set(),ids:new Set()});
    const e=map.get(key); e.count++; e.ids.add(id); e.variants.set(t,(e.variants.get(t)||0)+1);
    const c=byId[id]; if(c) e.comps.add(c.company);
  }
}
const arr=[...map.entries()].map(([k,v])=>({key:k,count:v.count,variants:[...v.variants.entries()].sort((a,b)=>b[1]-a[1]),comps:[...v.comps]})).sort((a,b)=>b.count-a.count);
fs.writeFileSync('raw/phrases2.json',JSON.stringify(arr,null,1),'utf8');
console.log('unique normalized units',arr.length,'count>=2:',arr.filter(x=>x.count>=2).length,'>=3:',arr.filter(x=>x.count>=3).length);
arr.filter(x=>x.count>=2).slice(0,45).forEach(x=>console.log(x.count,'|',x.variants[0][0],'| companies:',x.comps.length,x.comps.slice(0,3).join(', ')));
