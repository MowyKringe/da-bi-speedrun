const fs=require('fs');
const p=JSON.parse(fs.readFileSync('raw/phrases.json','utf8'));
const f=p.filter(x=>x[1]>=2);
console.log('phrases total',p.length,'>=2:',f.length);
f.slice(0,140).forEach(([k,v])=>console.log(v,'|',k));
