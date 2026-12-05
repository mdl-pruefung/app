// Anderes Fenster antwortet nicht (ältere Version): Hinweis erscheint, nach dem Schließen geht es automatisch weiter.
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path"), http = require("http");
const [SITE, PORT] = [path.resolve(process.argv[2]), Number(process.argv[3] || 8792)];
const srv = http.createServer((req, res) => { let p = decodeURIComponent(req.url.split("?")[0]); if (p.endsWith("/")) p += "index.html"; const f = path.join(SITE, p);
  if (!fs.existsSync(f)) { res.writeHead(200, { "Content-Type": "text/html" }); return res.end("<p>leer</p>"); }
  res.writeHead(200, { "Content-Type": p.endsWith(".html") ? "text/html; charset=utf-8" : "text/javascript" }); fs.createReadStream(f).pipe(res); }).listen(PORT);
(async () => {
  const browser = await chromium.launch(); const ctx = await browser.newContext();
  const old = await ctx.newPage(); await old.goto(`http://localhost:${PORT}/leer.html`);
  await old.evaluate(() => { navigator.locks.request("muendlichePruefungEnglisch.tab", () => new Promise(() => {})); });
  const b = await ctx.newPage(); await b.goto(`http://localhost:${PORT}/kollegium/sek1/`);
  await b.waitForSelector("#tab-dlg[open]", { timeout: 4000 });
  const t = await b.textContent("#tab-dlg"); console.log(t.includes("Schon in einem anderen Tab") ? "OK   Hinweis bei stummem Fenster" : "FAIL " + t);
  await old.close(); await b.waitForSelector("#app .card", { timeout: 4000 });
  console.log((await b.$("#tab-dlg[open]")) ? "FAIL Hinweis bleibt" : "OK   nach dem Schließen geht es weiter");
  await browser.close(); srv.close();
})();
