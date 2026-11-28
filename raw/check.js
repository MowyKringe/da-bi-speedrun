const cards = require('./cards.json');
const byFile = {};
for (const c of cards) (byFile[c.page] ||= []).push(c);
for (const [f, arr] of Object.entries(byFile)) {
  const ids = arr.map(x=>x.id);
  const dup = ids.filter((x,i)=>ids.indexOf(x)!==i);
  console.log(f, 'n='+arr.length, 'dupIds='+JSON.stringify(dup));
  console.log('  ', arr.map(x=>x.id+':'+x.title.slice(0,26)).join(' | '));
}
