const https = require('https'), fs = require('fs');
const urls = {
  bi1: 'https://career.habr.com/vacancies?q=BI%20%D0%B0%D0%BD%D0%B0%D0%BB%D0%B8%D1%82%D0%B8%D0%BA',
  bi2: 'https://career.habr.com/vacancies?q=BI%20%D0%B0%D0%BD%D0%B0%D0%BB%D0%B8%D1%82%D0%B8%D0%BA&page=2',
  bi3: 'https://career.habr.com/vacancies?q=BI%20%D0%B0%D0%BD%D0%B0%D0%BB%D0%B8%D1%82%D0%B8%D0%BA&page=3',
  pa1: 'https://career.habr.com/vacancies?q=%D0%BF%D1%80%D0%BE%D0%B4%D1%83%D0%BA%D1%82%D0%BE%D0%B2%D1%8B%D0%B9%20%D0%B0%D0%BD%D0%B0%D0%BB%D0%B8%D1%82%D0%B8%D0%BA',
  pa2: 'https://career.habr.com/vacancies?q=%D0%BF%D1%80%D0%BE%D0%B4%D1%83%D0%BA%D1%82%D0%BE%D0%B2%D1%8B%D0%B9%20%D0%B0%D0%BD%D0%B0%D0%BB%D0%B8%D1%82%D0%B8%D0%BA&page=2'
};
const get = (u) => new Promise((res, rej) => {
  https.get(u, { headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36', 'Accept-Language': 'ru-RU,ru;q=0.9' } }, r => {
    if (r.statusCode !== 200) { rej(new Error('status ' + r.statusCode)); return; }
    const chunks = []; r.on('data', c => chunks.push(c)); r.on('end', () => res(Buffer.concat(chunks).toString('utf8')));
  }).on('error', rej);
});
(async () => {
  for (const [k, u] of Object.entries(urls)) {
    try { const html = await get(u); fs.writeFileSync('raw/' + k + '.html', html, 'utf8'); console.log('OK', k, html.length); }
    catch (e) { console.log('FAIL', k, e.message); }
  }
})();
