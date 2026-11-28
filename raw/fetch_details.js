const https=require('https'), fs=require('fs');
const ids = JSON.parse(fs.readFileSync('raw/unique_ids.json','utf8'));
fs.mkdirSync('raw/details',{recursive:true});
const get=(u)=>new Promise((res,rej)=>{const r=https.get(u,{headers:{'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36','Accept-Language':'ru-RU,ru;q=0.9'}},resp=>{if(resp.statusCode!==200){resp.resume();rej(new Error('status '+resp.statusCode));return;}const ch=[];resp.on('data',d=>ch.push(d));resp.on('end',()=>res(Buffer.concat(ch).toString('utf8')));});r.on('error',rej);r.setTimeout(45000,()=>{r.destroy(new Error('timeout'));});});
(async()=>{
  let i=0, ok=0, fail=[];
  async function worker(){
    while(i<ids.length){
      const id=ids[i++];
      try{ const h=await get('https://career.habr.com/vacancies/'+id); fs.writeFileSync('raw/details/'+id+'.html',h,'utf8'); ok++; }
      catch(e){ fail.push(id+':'+e.message); }
    }
  }
  await Promise.all([worker(),worker(),worker(),worker()]);
  console.log('ok',ok,'fail',fail.length, JSON.stringify(fail));
})();
