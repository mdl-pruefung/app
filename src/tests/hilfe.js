// Hilfe: Seitenleiste, Suche, „Zeigen“, Probeprüfung. node hilfe.js <site-ordner> <port> [bilder-ordner]
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path"), http = require("http");
const [SITE, PORT, SHOTS] = [path.resolve(process.argv[2]), Number(process.argv[3] || 8793), process.argv[4]];
let ok = 0, fail = 0;
const check = (n, c, i) => { if (c) { ok++; console.log("OK   " + n); } else { fail++; console.log("FAIL " + n + (i ? "  →  " + i : "")); } };
const srv = http.createServer((req, res) => {
  let p = decodeURIComponent(req.url.split("?")[0]); if (p.endsWith("/")) p += "index.html";
  const f = path.join(SITE, p);
  if (!f.startsWith(SITE) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "Content-Type": p.endsWith(".html") ? "text/html; charset=utf-8" : p.endsWith(".js") ? "text/javascript" : p.endsWith(".pdf") ? "application/pdf" : "application/octet-stream" });
  fs.createReadStream(f).pipe(res);
}).listen(PORT);
const shot = async (page, name) => { if (SHOTS) await page.screenshot({ path: path.join(SHOTS, name + ".png") }); };

(async () => {
  const browser = await chromium.launch(); const errs = [];
  for (const v of ["sek1", "ef", "q"]) {
    const ctx = await browser.newContext({ locale: "de-DE", viewport: { width: 1440, height: 900 } });
    const page = await ctx.newPage(); page.on("pageerror", e => errs.push(v + ": " + e));
    await page.goto(`http://localhost:${PORT}/kollegium/${v}/`); await page.waitForSelector("#app .card");
    await page.click("#help-btn");
    check(`${v}: Hilfe öffnet`, await page.isVisible("#help"));
    const h3 = await page.$$eval("#help-body h3", x => x.map(e => e.textContent));
    check(`${v}: Abschnitt zur Seite „Planung“ und „Allgemein“`, h3[0] === "Zu dieser Seite: Planung" && h3.includes("Allgemein"), h3.join(" | "));
    const mainRight = await page.$eval("main", m => m.getBoundingClientRect().right), helpLeft = await page.$eval("#help", m => m.getBoundingClientRect().left);
    check(`${v}: breiter Bildschirm – App rückt zur Seite`, mainRight <= helpLeft + 1, `${mainRight} / ${helpLeft}`);
    if (v === "sek1") await shot(page, "1_hilfe_planung");

    // Probeprüfung
    await page.click('.help-try [data-act="help-probe"]');
    const chip = await page.textContent("#exam-chip");
    check(`${v}: Probeprüfung angelegt`, chip.includes("Probeprüfung") && (await page.textContent("#app")).includes("11 Namen"), chip);
    const timed = await page.$$eval('input[data-gf$="|time"]', x => x.filter(i => i.value).length);
    check(`${v}: Probeprüfung hat Gruppen mit Zeiten`, timed === 4, String(timed));
    if (v === "sek1") await shot(page, "2_probepruefung");

    // Ansicht wechseln: Hilfe folgt
    await page.click("#t-run");
    check(`${v}: Hilfe folgt der Ansicht`, (await page.textContent("#help-body h3")) === "Zu dieser Seite: Prüfung");

    // Suche mit Umschreibung
    for (const [q, id] of [["ausdrucken", "papier"], ["krank", "fehlt"], ["Boegen drucken", "pdf"], ["Backup", "backup"], ["anderer Rechner", "umzug"], ["Tippfehler", "tippfehler"], ["Spanisch", "sprachen"]]) {
      await page.fill("#help-q", q);
      const ids = await page.$$eval("#help-body details", x => x.map(d => d.dataset.help));
      check(`${v}: Suche „${q}“ findet ${id}`, ids.slice(0, 3).includes(id), ids.join(","));
    }
    await page.fill("#help-q", "xyzabc");
    check(`${v}: Suche ohne Treffer sagt das`, (await page.textContent("#help-body")).includes("steht nichts in der Hilfe"));
    await page.fill("#help-q", "");

    // „Zeigen“ wechselt die Ansicht und markiert die Stelle
    await page.click('#help-body details[data-help="excel"] summary').catch(async () => { await page.fill("#help-q", "excel"); await page.click('#help-body details[data-help="excel"] summary'); });
    await page.click('#help-body details[data-help="excel"] [data-act="help-show"]');
    await page.waitForTimeout(300);
    check(`${v}: „Zeigen“ wechselt zu Ergebnisse und markiert den Knopf`, await page.evaluate(() => S.ui.view === "res" && document.querySelector('[data-act="export-xlsx"]').classList.contains("help-flash")));
    if (v === "sek1") await shot(page, "3_zeigen");
    await page.fill("#help-q", "tippfehler");
    await page.click('#help-body details[data-help="tippfehler"] summary');
    await page.click('#help-body details[data-help="tippfehler"] [data-act="help-show"]'); await page.waitForTimeout(300);
    check(`${v}: „Zeigen“ in der Planung (aufklappbarer Bereich)`, await page.evaluate(() => S.ui.view === "plan" && !!document.querySelector("summary.help-flash")));
    await page.fill("#help-q", "");

    // Esc schließt
    await page.click("#help-q"); await page.keyboard.press("Escape");
    check(`${v}: Esc schließt die Hilfe`, !(await page.isVisible("#help")) && await page.evaluate(() => !document.body.classList.contains("help-open")));
    if (v === "q") { const t = await page.evaluate(() => HELP.map(h => h.id)); check("q: keine Tendenz-Frage, kein Folgejahr", !t.includes("tendenz") && !t.includes("folgejahr")); }
    if (v === "sek1") { const t = await page.evaluate(() => HELP.map(h => h.id)); check("sek1: Folgejahr und Tendenz vorhanden", t.includes("tendenz") && t.includes("folgejahr")); }
    await ctx.close();
  }
  // iPad hochkant: Hilfe liegt über der App, „Zeigen“ schließt sie
  const ctx = await browser.newContext({ locale: "de-DE", viewport: { width: 820, height: 1180 }, hasTouch: true, isMobile: true });
  const page = await ctx.newPage(); page.on("pageerror", e => errs.push("ipad: " + e));
  await page.goto(`http://localhost:${PORT}/sek1/`); await page.waitForSelector("#app .card");
  await page.click("#help-btn"); await shot(page, "4_ipad_hilfe");
  check("iPad: Hilfe als Überlagerung, ohne Fokus auf der Suche", await page.evaluate(() => !document.body.style.paddingRight && document.activeElement.id !== "help-q" && getComputedStyle(document.body).paddingRight === "0px"));
  await page.click('#help-body details[data-help="backup"] summary'); await page.click('#help-body details[data-help="backup"] [data-act="help-show"]');
  await page.waitForTimeout(300);
  check("iPad: „Zeigen“ schließt die Hilfe und markiert", !(await page.isVisible("#help")) && await page.evaluate(() => document.querySelector("#quick-backup").classList.contains("help-flash")));
  await shot(page, "5_ipad_zeigen");
  check("Keine Skriptfehler", !errs.length, errs.join(" | "));
  console.log(`\n${ok} OK, ${fail} FAIL`);
  await browser.close(); srv.close(); process.exit(fail ? 1 : 0);
})();
