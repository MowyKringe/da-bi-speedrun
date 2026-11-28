const fs=require('fs');
const cards=require('./cards.json');
const head=['query','page','vacancy_id','date','title','company','grade','format','cities','salary','tags'];
const esc=v=>{v=String(v==null?'':v); return /[",;\n]/.test(v)?'"'+v.replace(/"/g,'""')+'"':v;};
const rows=[head.join(';')];
for(const c of cards){
  rows.push([c.q==='BI'?'BI аналитик':'продуктовый аналитик',c.page,c.id,c.date.slice(0,10),c.title,c.company,c.grade||'не указан',[...new Set(c.format)].join(' / ')||'-',c.cities.join(' / ')||'-',c.salary||'не указана',c.tags.map(t=>t.name).join(', ')].map(esc).join(';'));
}
fs.mkdirSync('data',{recursive:true});
fs.writeFileSync('data/habr_career_analytics_vacancies_2026-11-23.csv','\ufeff'+rows.join('\r\n'),'utf8');
console.log('rows',rows.length-1);
// metrics csv
const m=[['metric','value','note']];
console.log('done');
