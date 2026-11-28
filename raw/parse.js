const fs = require('fs');
function decode(s){return s.replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&laquo;/g,'«').replace(/&raquo;/g,'»').replace(/&nbsp;/g,' ').replace(/&mdash;/g,'—').replace(/&ndash;/g,'–').replace(/&mdash;/g,'—').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&middot;/g,'·').replace(/&#x2F;/g,'/');}
function stripTags(s){return decode(s.replace(/<[^>]*>/g,' ').replace(/\s+/g,' ').trim());}
const files = [['bi1','BI','1'],['bi2','BI','2'],['bi3','BI','3'],['pa1','PA','1'],['pa2','PA','2']];
const all = [];
for (const [f,q,pg] of files){
  const html = fs.readFileSync('raw/'+f+'.html','utf8');
  const parts = html.split(/<div class="vacancy-card(?: vacancy-card--bp)?">/);
  console.log(f, 'cards=', parts.length-1);
  for (let i=1;i<parts.length;i++){
    const c = parts[i];
    const idm = c.match(/vacancy-card__backdrop-link" href="\/vacancies\/(\d+)"/);
    const tm = c.match(/vacancy-card__title-link" href="\/vacancies\/(\d+)">([^<]*)</);
    const cm = c.match(/vacancy-card__company"><a [^>]*>([^<]*)</);
    const dm = c.match(/vacancy-card__date"><time[^>]*datetime="([^"]+)"/);
    if(!idm||!tm) continue;
    let grade='', format=[], cities=[];
    const chips = [...c.matchAll(/<use xlink:href="[^"]*#([a-z-]+)"><\/use><\/svg><\/div><div class="chip-with-icon__text">([^<]*)</g)];
    for(const ch of chips){
      const icon=ch[1], txt=decode(ch[2]).trim();
      if(icon==='grade') grade=txt;
      else if(icon==='format') format.push(txt);
      else if(icon==='placemark') cities.push(txt);
    }
    let salary=null, predicted=null;
    const sm = c.match(/<div class="vacancy-card__salary">([\s\S]*?)<div class="vacancy-card__meta/);
    if(sm){
      const raw = stripTags(sm[1]);
      if(/Зарплата не указана/.test(raw)) { const p=raw.match(/Похожие специалисты получают ([^ ]+ [^ ]+ - [^ ]+ [^ ]+ ₽)/); predicted = p?p[1]:null; }
      else salary = raw;
    }
    const tags=[];
    for(const m of c.matchAll(/vacancy-card__skills-chip" href="([^"]+)"><div class="basic-chip__text">([^<]*)</g)) tags.push({href:m[1], name:decode(m[2]).trim()});
    all.push({q, page:pg, file:f, id:idm[1], title:decode(tm[2]).trim(), company:cm?decode(cm[1]).trim():'', date:dm?dm[1]:'', grade, format, cities, salary, predicted, tags});
  }
}
fs.writeFileSync('raw/cards.json', JSON.stringify(all,null,1),'utf8');
const uniq = new Map(); all.forEach(x=>{ if(!uniq.has(x.id)) uniq.set(x.id,x); });
console.log('total cards', all.length, 'BI', all.filter(x=>x.q==='BI').length, 'PA', all.filter(x=>x.q==='PA').length);
console.log('unique ids', uniq.size);
const dupAcross = all.filter(x=>all.filter(y=>y.id===x.id).length>1);
console.log('in both queries', new Set(dupAcross.map(x=>x.id)).size);
console.log('no tags', all.filter(x=>x.tags.length===0).length);
console.log('salary specified', all.filter(x=>x.salary).length);
console.log('grades', JSON.stringify(all.reduce((a,x)=>{a[x.grade||'(none)']=(a[x.grade||'(none)']||0)+1;return a;},{})));
console.log('formats', JSON.stringify(all.reduce((a,x)=>{const k=[...new Set(x.format)].join('|')||'(none)';a[k]=(a[k]||0)+1;return a;},{})));
fs.writeFileSync('raw/unique_ids.json', JSON.stringify([...uniq.keys()]),'utf8');
