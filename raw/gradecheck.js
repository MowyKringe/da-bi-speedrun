const fs=require('fs');
const cards=require('./cards.json');
for(const f of ['bi1','bi2','bi3','pa1','pa2']){
  const h=fs.readFileSync('raw/'+f+'.html','utf8');
  const g=(h.match(/icon-grade/g)||[]).length;
  const parsed=cards.filter(c=>c.file===f).length;
  const withGrade=cards.filter(c=>c.file===f&&c.grade).length;
  // also count grade-ish chip texts without icon
  const plain=(h.match(/chip-without-icon__text">(Intern|Junior|Middle|Senior|Lead)</g)||[]).length;
  console.log(f,'icon-grade='+g,'cards='+parsed,'parsedGrade='+withGrade,'plainGradeChips='+plain);
}
