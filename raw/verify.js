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
const docs=[];
for(const id of ids){
  const h=fs.readFileSync('raw/details/'+id+'.html','utf8');
  let i=h.indexOf('vacancy-description__text'); if(i<0) continue; i=h.indexOf('>',i)+1;
  let seg=h.slice(i); const end=seg.indexOf('</article>'); if(end>0) seg=seg.slice(0,end);
  docs.push({id, text: toLines(seg).join('\n')});
}
const cands=[
 'уверенное владение SQL','опыт работы с BI','опыт работы системным аналитиком','знание SQL','понимание принципов',
 'высшее образование','оконные функции','аналитическое мышление','опыт работы с Python','отличное знание SQL',
 'сводные таблицы','Jira','Confluence','теория вероятностей','теории вероятностей','A/B','A/Б','умение работать с большими данными',
 'внимание к деталям','опыт построения','работа с заказчиками','Power BI','PowerBI','Tableau','Python','Excel','ETL','DWH','ClickHouse',
 'математическая статистика','математической статистики','продуктовое мышление','опыт работы от 3','опыт работы от 2','коммуникабельность','самостоятельность'
];
for(const c of cands){
  const re=new RegExp(c.replace(/[.*+?^${}()|[\]\\]/g,'\\$&').replace(/\s+/g,'\\s+'),'i');
  let n=0; const comps=new Set(); const forms=new Set();
  for(const d of docs){
    const m=d.text.match(re);
    if(m){ n++; forms.add(m[0]); const cc=byId[d.id]; if(cc) comps.add(cc.company); }
  }
  if(n>0) console.log(String(n).padStart(3),'docs | comps',comps.size,'|',c,'| forms:',[...forms].slice(0,3).join(' // '));
}
