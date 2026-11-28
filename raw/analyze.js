const fs=require('fs');
const cards=require('./cards.json');
const ids=JSON.parse(fs.readFileSync('raw/unique_ids.json','utf8'));
function decode(s){return s.replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&laquo;/g,'«').replace(/&raquo;/g,'»').replace(/&nbsp;/g,' ').replace(/&mdash;/g,'—').replace(/&ndash;/g,'–').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&middot;/g,'·');}
function stripTags(s){return decode(s.replace(/<[^>]*>/g,' ').replace(/\s+/g,' ').trim());}
const QUERIES=['BI','PA'];
// tags
const tagStats={};
for(const q of QUERIES){ const m=new Map(); cards.filter(c=>c.q===q).forEach(c=>c.tags.forEach(t=>m.set(t.name,(m.get(t.name)||0)+1))); tagStats[q]=[...m.entries()].sort((a,b)=>b[1]-a[1]); }
const overall=new Map(); cards.forEach(c=>c.tags.forEach(t=>overall.set(t.name,(overall.get(t.name)||0)+1)));
const overallSorted=[...overall.entries()].sort((a,b)=>b[1]-a[1]);
console.log('=== TAG TOP 20 OVERALL (n=125) ===');
overallSorted.slice(0,20).forEach(([k,v])=>console.log(v, (v/125*100).toFixed(1)+'%', k));
for(const q of QUERIES){ const n=cards.filter(c=>c.q===q).length; console.log('=== TAG TOP15 '+q+' (n='+n+') ==='); tagStats[q].slice(0,15).forEach(([k,v])=>console.log(v,(v/n*100).toFixed(1)+'%',k)); }
// grades
for(const q of [...QUERIES,'ALL']){ const arr=q==='ALL'?cards:cards.filter(c=>c.q===q); const g={}; arr.forEach(c=>{const k=c.grade||'не указан'; g[k]=(g[k]||0)+1;}); console.log('GRADES',q,JSON.stringify(g),'n='+arr.length); }
// remote
for(const q of [...QUERIES,'ALL']){ const arr=q==='ALL'?cards:cards.filter(c=>c.q===q); console.log('REMOTE',q,arr.filter(c=>c.format.includes('Можно удалённо')).length,'/',arr.length); }
// formats other
const fmt=new Map(); cards.forEach(c=>[...new Set(c.format)].forEach(f=>fmt.set(f,(fmt.get(f)||0)+1))); console.log('FORMATS',JSON.stringify([...fmt]));
// salaries
const sal=[];
for(const c of cards){ if(!c.salary) continue; const nums=(c.salary.match(/[\d\s\u00a0]{2,}/g)||[]).map(s=>+s.replace(/[\s\u00a0]/g,'')); if(nums.length){ sal.push({id:c.id,q:c.q,raw:c.salary,min:Math.min(...nums),max:Math.max(...nums)}); } }
console.log('=== SALARY (specified) n='+sal.length+' ===');
sal.forEach(s=>console.log(s.q,s.id,s.raw));
const mins=sal.map(s=>s.min).sort((a,b)=>a-b), maxs=sal.map(s=>s.max).sort((a,b)=>a-b), mids=sal.map(s=>Math.round((s.min+s.max)/2)).sort((a,b)=>a-b);
const med=a=>a.length%2?a[(a.length-1)/2]:Math.round((a[a.length/2-1]+a[a.length/2])/2);
console.log('min of mins',mins[0],'max of maxs',maxs[maxs.length-1],'median of midpoints',med(mids));
// phrase extraction
const stop=new Set(['Подробнее','Откликнуться']);
const counts=new Map();
for(const id of ids){
  const h=fs.readFileSync('raw/details/'+id+'.html','utf8');
  const i=h.indexOf('vacancy-description__text'); if(i<0) continue;
  let seg=h.slice(i); const end=seg.indexOf('</article>'); if(end>0) seg=seg.slice(0,end);
  // split by list items and paragraphs
  const units=[...seg.matchAll(/<li>([\s\S]*?)<\/li>/g)].map(m=>m[1]).concat([...seg.matchAll(/<p>([\s\S]*?)<\/p>/g)].map(m=>m[1]));
  const seen=new Set();
  for(let u of units){
    let t=stripTags(u).replace(/^[-–•·\s]+/,'').trim();
    t=t.replace(/\s+/g,' ');
    if(t.length<18||t.length>150) continue;
    if(/^[A-ZА-ЯЁ0-9 ,.:()\/-]+$/.test(t) && t.split(' ').length<4) continue;
    const key=t.toLowerCase();
    if(seen.has(key)) continue; seen.add(key);
    counts.set(t,(counts.get(t)||0)+1);
  }
}
const phrases=[...counts.entries()].sort((a,b)=>b[1]-a[1]).filter(x=>x[1]>=3);
console.log('=== PHRASES repeated >=3 (unique vacancies in which they occur) ===');
phrases.slice(0,60).forEach(([k,v])=>console.log(v,'|',k));
fs.writeFileSync('raw/phrases.json',JSON.stringify([...counts.entries()].sort((a,b)=>b[1]-a[1]),null,1),'utf8');
