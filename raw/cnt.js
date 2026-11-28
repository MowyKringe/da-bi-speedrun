const fs=require('fs');
for (const f of ['bi1','bi2','bi3','pa1','pa2']){
  const h=fs.readFileSync('raw/'+f+'.html','utf8');
  const tl=(h.match(/vacancy-card__title-link/g)||[]).length;
  const bd=(h.match(/vacancy-card__backdrop-link/g)||[]).length;
  const cardDivs=(h.match(/<div class="vacancy-card[^"]*"/g)||[]);
  const cls={}; cardDivs.forEach(x=>cls[x]=(cls[x]||0)+1);
  console.log(f,'titleLinks='+tl,'backdrops='+bd,'divs='+JSON.stringify(cls));
}
