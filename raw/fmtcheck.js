const fs=require('fs'); const cards=require('./cards.json');
let tot=0; for(const f of ['bi1','bi2','bi3','pa1','pa2']){const h=fs.readFileSync('raw/'+f+'.html','utf8');const n=(h.match(/icon-format/g)||[]).length;tot+=n;console.log(f,'icon-format='+n);}
console.log('format icons total',tot,'parsed remote cards',cards.filter(c=>c.format.includes('Можно удалённо')).length);
console.log('salary divs total',['bi1','bi2','bi3','pa1','pa2'].reduce((a,f)=>a+(fs.readFileSync('raw/'+f+'.html','utf8').match(/vacancy-card__salary/g)||[]).length,0));
