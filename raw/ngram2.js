const fs=require('fs');
const ids=JSON.parse(fs.readFileSync('raw/unique_ids.json','utf8'));
function decode(s){return s.replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&laquo;/g,'«').replace(/&raquo;/g,'»').replace(/&nbsp;/g,' ').replace(/&mdash;/g,'—').replace(/&ndash;/g,'–').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>');}
function toLines(seg){
  let s=seg.replace(/<(br|\/p|\/li|\/h[1-6]|\/div)[^>]*>/gi,'\n');
  s=s.replace(/<[^>]*>/g,' ');
  s=decode(s);
  return s.split('\n').map(x=>x.replace(/\s+/g,' ').trim()).filter(x=>x);
}
const reqRe=/(требован|ждем от|ждём от|что для нас важно|что важно|важно для|ожида|навык|квалификац|что нужно|для этого нужно|какие детали|от кандидата|для успеха|портрет|мы ищем|кандидат должен)/i;
const otherRe=/(предлаг|услови|преимуществ|бонус|мы даем|мы даём|о компании|о нас|о команде|плюсы|что вы получите)/i;
const docs=[]; let noReq=0;
for(const id of ids){
  const h=fs.readFileSync('raw/details/'+id+'.html','utf8');
  let i=h.indexOf('vacancy-description__text'); if(i<0) continue; i=h.indexOf('>',i)+1;
  let seg=h.slice(i); const end=seg.indexOf('</article>'); if(end>0) seg=seg.slice(0,end);
  const lines=toLines(seg);
  let cur='other'; const req=[];
  for(const L of lines){
    const isHeading = L.length<90 && (/[:：]$/.test(L) || (L.length<70 && (reqRe.test(L)||otherRe.test(L))));
    if(isHeading){ cur = reqRe.test(L) ? 'req' : (otherRe.test(L)?'offer':'other'); continue; }
    if(cur==='req' && L.length>15) req.push(L);
  }
  if(!req.length) noReq++;
  const txt=req.join(' ');
  const t=txt.toLowerCase().replace(/ё/g,'е').replace(/[^a-zа-я0-9+#/\s]/g,' ').replace(/\s+/g,' ').trim();
  docs.push({id,hasReq:req.length>0,tokens:t.split(' ').filter(Boolean)});
}
console.log('docs',docs.length,'without requirement section',noReq);
const gram=new Map();
for(const d of docs.filter(x=>x.hasReq)){
  const seen=new Set();
  for(let n=2;n<=5;n++) for(let i=0;i+n<=d.tokens.length;i++){const g=d.tokens.slice(i,i+n).join(' '); if(g.length>=12) seen.add(g);}
  for(const g of seen) gram.set(g,(gram.get(g)||0)+1);
}
const list=[...gram.entries()].filter(x=>x[1]>=2).sort((a,b)=>b[1]-a[1]);
const keep=list.filter(([g,c])=>!list.some(([g2,c2])=>g2!==g&&g2.length>g.length&&c2>=c&&g2.includes(g)));
console.log('maximal grams >=2:',keep.length);
keep.slice(0,70).forEach(([g,c])=>console.log(c,'|',g));
fs.writeFileSync('raw/req_ngrams.json',JSON.stringify(keep,null,1),'utf8');
