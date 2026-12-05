// Fensterwechsel: das zuletzt geöffnete Fenster übernimmt, das bisherige speichert und zeigt einen Hinweis.
// node fenster.js <site-ordner> <port>
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path"), http = require("http");
const [SITE, PORT] = [path.resolve(process.argv[2]), Number(process.argv[3] || 8791)];
let ok = 0, fail = 0;
const check = (n, c, i) => { if (c) { ok++; console.log("OK   " + n); } else { fail++; console.log("FAIL " + n + (i ? "  →  " + i : "")); } };
const srv = http.createServer((req, res) => {
  let p = decodeURIComponent(req.url.split("?")[0]); if (p.endsWith("/")) p += "index.html";
  const f = path.join(SITE, p);
  if (!f.startsWith(SITE) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "Content-Type": p.endsWith(".html") ? "text/html; charset=utf-8" : p.endsWith(".js") ? "text/javascript" : "application/octet-stream" });
  fs.createReadStream(f).pipe(res);
}).listen(PORT);

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ locale: "de-DE", viewport: { width: 1280, height: 850 } });
  const url = `http://localhost:${PORT}/kollegium/sek1/`;
  const a = await ctx.newPage(); const errs = []; a.on("pageerror", e => errs.push(String(e)));
  await a.goto(url); await a.waitForSelector("#app .card");
  await a.fill("#imp-paste", "Becker, Ida\nAdler, Tom"); await a.click('[data-act="imp-add"]');
  // Eingabe ohne Wartezeit – das alte Fenster muss sie beim Übergeben noch speichern
  await a.click("details summary"); await a.click('details [data-act="add-student"]'); await a.fill("[data-edit=last]:focus", "Zuletzt");

  const b = await ctx.newPage(); b.on("pageerror", e => errs.push(String(e)));
  await b.goto(url); await b.waitForSelector("#app .card", { timeout: 5000 });
  check("Neues Fenster startet sofort", true);
  check("Neues Fenster zeigt den letzten Stand", (await b.textContent("#app")).includes("3 Namen") && await b.$eval('[data-edit=last][value="Zuletzt"]', () => true).catch(() => false));
  await a.waitForSelector("#tab-dlg[open]", { timeout: 3000 });
  check("Altes Fenster: Hinweis „In einem anderen Fenster geöffnet“", (await a.textContent("#tab-dlg")).includes("In einem anderen Fenster geöffnet"));
  check("Neues Fenster ohne Hinweis", !(await b.$("#tab-dlg[open]")));

  // im neuen Fenster ändern; das alte darf nichts mehr überschreiben
  await b.click('[data-act="imp-open"]'); await b.fill("#imp-paste", "Neu, Nora"); await b.click('[data-act="imp-add"]'); await b.waitForTimeout(500);
  await a.evaluate(() => { try { touch(); saveNow(); } catch (e) {} });
  await b.waitForTimeout(400);

  // „Hier weiterarbeiten“ im alten Fenster holt die App zurück
  await a.click("#tab-here"); await a.waitForSelector("#app .card"); await a.waitForTimeout(300);
  check("Zurückgeholt: altes Fenster zeigt den Stand aus dem neuen", (await a.textContent("#app")).includes("4 Namen"));
  await b.waitForSelector("#tab-dlg[open]", { timeout: 3000 });
  check("Jetzt zeigt das andere Fenster den Hinweis", (await b.textContent("#tab-dlg")).includes("In einem anderen Fenster geöffnet"));

  // drei Fenster: das neueste gewinnt, keines bleibt hängen
  const c = await ctx.newPage(); await c.goto(url); await c.waitForSelector("#app .card", { timeout: 5000 });
  await a.waitForSelector("#tab-dlg[open]", { timeout: 3000 });
  check("Drittes Fenster übernimmt", !(await c.$("#tab-dlg[open]")));
  check("Keine Skriptfehler", !errs.length, errs.join(" | "));
  console.log(`\n${ok} OK, ${fail} FAIL`);
  await browser.close(); srv.close(); process.exit(fail ? 1 : 0);
})();
