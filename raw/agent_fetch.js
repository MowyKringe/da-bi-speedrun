const url = process.argv[2];
const fs = require("fs");
(async () => {
  try {
    const r = await fetch(url, {
      headers: {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "identity"
      }
    });
    const t = await r.text();
    fs.writeFileSync(process.argv[3], t, "utf8");
    console.log("status=" + r.status + " len=" + t.length);
  } catch (e) { console.log("ERR " + e.message + " | " + (e.cause ? e.cause.message : "")); }
})();