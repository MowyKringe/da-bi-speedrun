const fs=require('fs');
const cards=require('./cards.json');
const want=['SQL','Python','Анализ данных','Бизнес аналитика','Системный анализ','PowerBI','REST','UML','BPMN','SOAP','Анализ требований','1C: ERP','Базы данных','Описание бизнес-процессов','DWH','LLM','Tableau','ClickHouse','Oracle','Apache Superset','Git','A/B тестирование','Математическая статистика','Визуализация','ETL','Microsoft Excel','Apache Airflow','PostgreSQL','Kafka','Apache Kafka','1C','Jira','Confluence'];
for(const t of want){
  const bi=cards.filter(c=>c.q==='BI'&&c.tags.some(x=>x.name===t)).length;
  const pa=cards.filter(c=>c.q==='PA'&&c.tags.some(x=>x.name===t)).length;
  if(bi+pa>0) console.log(t,'| total',bi+pa,'| BI',bi+'/75','| PA',pa+'/50');
}
const sal=[]; const uids=new Set();
for(const c of cards){ if(!c.salary) continue; const nums=(c.salary.match(/[\d\s\u00a0]{2,}/g)||[]).map(s=>+s.replace(/[\s\u00a0]/g,'')); if(nums.length){ sal.push({id:c.id,min:Math.min(...nums),max:Math.max(...nums),raw:c.salary}); uids.add(c.id); } }
const low=sal.map(s=>s.min).sort((a,b)=>a-b), up=sal.map(s=>s.max).sort((a,b)=>a-b), mid=sal.map(s=>(s.min+s.max)/2).sort((a,b)=>a-b);
const med=a=>a.length%2?a[(a.length-1)/2]:(a[a.length/2-1]+a[a.length/2])/2;
console.log('SAL cards',sal.length,'unique vacancies',uids.size,'lowmin',low[0],'upmax',up[up.length-1],'median mid',med(mid),'median low',med(low),'median high',med(up));
const dates=cards.map(c=>c.date).filter(Boolean).sort();
console.log('date range',dates[0],'..',dates[dates.length-1],'n dated',dates.length);
const comps=new Set(cards.map(c=>c.company)); console.log('companies',comps.size);
const ucomps=new Set([...new Set(cards.map(c=>c.id))].map(id=>cards.find(c=>c.id===id).company)); console.log('unique companies (86 vacancies)',ucomps.size);
console.log('tagged cards', cards.filter(c=>c.tags.length>0).length);
console.log('cards with 0 tags per query', cards.filter(c=>c.tags.length===0).map(c=>c.id));
console.log('avg tags/card', (cards.reduce((a,c)=>a+c.tags.length,0)/cards.length).toFixed(2));
// salary cards list
console.log(sal.map(s=>s.raw+' ('+s.id+')').join(' ; '));
