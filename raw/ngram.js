const fs=require('fs');
const ids=JSON.parse(fs.readFileSync('raw/unique_ids.json','utf8'));
function decode(s){return s.replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&laquo;/g,'«').replace(/&raquo;/g,'»').replace(/&nbsp;/g,' ').replace(/&mdash;/g,'—').replace(/&ndash;/g,'–').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&middot;/g,'·');}
function stripTags(s){return decode(s.replace(/<[^>]*>/g,' ').replace(/\s+/g,' ').trim());}
const docs=[];
for(const id of ids){
  const h=fs.readFileSync('raw/details/'+id+'.html','utf8');
  let i=h.indexOf('vacancy-description__text'); if(i<0) continue; i=h.indexOf('>',i)+1;
  let seg=h.slice(i); const end=seg.indexOf('</article>'); if(end>0) seg=seg.slice(0,end);
  let t=stripTags(seg).toLowerCase().replace(/ё/g,'е').replace(/[^a-zа-я0-9+#/\s]/g,' ').replace(/\s+/g,' ').trim();
  docs.push({id,tokens:t.split(' ')});
}
const gram=new Map();
for(const d of docs){
  const seen=new Set();
  for(let n=3;n<=6;n++) for(let i=0;i+n<=d.tokens.length;i++){const g=d.tokens.slice(i,i+n).join(' '); if(g.length>=16) seen.add(g);}
  for(const g of seen) gram.set(g,(gram.get(g)||0)+1);
}
const list=[...gram.entries()].filter(x=>x[1]>=4).sort((a,b)=>b[1]-a[1]);
const keep=list.filter(([g,c])=>!list.some(([g2,c2])=>g2!==g&&g2.length>g.length&&c2>=c&&g2.includes(g)));
console.log('docs',docs.length,'candidates>=4',list.length,'maximal',keep.length);
keep.slice(0,80).forEach(([g,c])=>console.log(c,'|',g));
fs.writeFileSync('raw/ngrams.json',JSON.stringify(keep,null,1),'utf8');
