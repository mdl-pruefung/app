// Abwärtskompatibilität alt <-> neu (Q-Phase): Sicherung, Prüfungsplan, Zeitraster, gemeinsamer Speicher
const { chromium } = require("playwright"); const path = require("path"), fs = require("fs");
// node kompatibel.js <alte-Q-Datei.html> <neue-Q-Datei.html> <ausgabeordner>   (alte Datei z. B. aus git archive 7a7839c src + assemble.py)
const [OLD, NEW, OUT] = process.argv.slice(2).map(f => path.resolve(f)); fs.mkdirSync(OUT, { recursive: true });
const MOCK = path.join(__dirname, "picker_mock.js");
let ok = 0, fail = 0; const check = (n, c, i) => { if (c) { ok++; console.log("OK   " + n); } else { fail++; console.log("FAIL " + n + (i ? " → " + i : "")); } };
async function ctxNew(b) { const c = await b.newContext({ acceptDownloads: true, locale: "de-DE", viewport: { width: 1400, height: 900 } }); await c.addInitScript({ path: MOCK }); return c; }
async function open(c, f) { const p = await c.newPage(); p.errs = []; p.on("pageerror", e => p.errs.push(String(e))); await p.goto("file://" + f); await p.waitForSelector("#app .card"); return p; }
async function dl(p, fn, name) { const [d] = await Promise.all([p.waitForEvent("download", { timeout: 60000 }), fn()]); const f = path.join(OUT, name); await d.saveAs(f); await p.waitForTimeout(200); return f; }
async function table(p) { await p.click('.tab[data-view="res"]'); await p.waitForTimeout(200); return p.$eval("#app table", t => [...t.tBodies[0].rows].map(tr => [...tr.querySelectorAll("td")].slice(0, 8).map(td => td.textContent.trim()).join("|"))); }   // nur die Ergebnistabelle (ältere Fassungen hatten darunter noch eine Tendenz-Tabelle)
async function makeExam(p, klasse) {
  await p.fill("#imp-paste", "Adler, Frieda\nBerger, Konstantin\nCordes, Merle\nDąbrowski, Kacper\nEbert, Leni\nFalk, Vincent"); await p.click('[data-act="imp-add"]');
  await p.fill("#datum", "2026-11-20"); await p.dispatchEvent("#datum", "change");
  await p.click('[data-act="auto-groups"]'); await p.click('[data-act="suggest-times"]');
  await p.fill("#m-klasse", klasse); await p.dispatchEvent("#m-klasse", "input"); await p.dispatchEvent("#m-klasse", "change");
  await p.evaluate(() => { S.groups.forEach(g => g.status = "läuft"); S.students.forEach((st, i) => { for (const t of ["t1", "t2"]) { const v = (i * 3 + (t === "t2" ? 1 : 0)) % 4; Object.assign(st[t], { inhalt: 4 + (i % 6), ks: v === 0 ? 1 : v, au: 2, ws: 3, gr: i === 5 && t === "t2" ? null : 2, notes: "Notiz " + st.last + " " + t }); } }); touch(); render(); });
  await p.fill("#tpl-name", "Raster " + klasse); await p.click('[data-act="tpl-save"]');
}
(async () => {
  const b = await chromium.launch();
  // ---- alt → neu
  let c = await ctxNew(b); let p = await open(c, OLD);
  await makeExam(p, "Q1 GK alt");
  const tOld = await table(p);
  const bkOld = await dl(p, () => p.click("#quick-backup"), "alt_backup.json");
  await p.click('.tab[data-view="plan"]');
  const planOld = await dl(p, () => p.click('[data-act="plan-export"]'), "alt_plan.json");
  const tplOld = await dl(p, () => p.click('[data-act="tpl-file"]'), "alt_zeitraster.json");
  await p.close();   // nur ein Tab je Stufe darf schreiben
  // gleicher Browser, neue Datei (Chrome: gemeinsamer Speicher aller lokalen Dateien)
  let p2 = await open(c, NEW);
  check("Neue Datei im selben Browser zeigt die alte Prüfung direkt", JSON.stringify(await table(p2)) === JSON.stringify(tOld), (await table(p2)).slice(0, 2));
  check("…und die alte Zeitvorlage", (await p2.evaluate(() => slotTemplates().map(t => t.name))).includes("Raster Q1 GK alt"));
  check("Keine JS-Fehler (alt)", !p.errs.length && !p2.errs.length, p.errs.join("|"));
  await c.close();
  // frischer Browser: alte Sicherung, alten Plan, altes Zeitraster einlesen
  c = await ctxNew(b); p = await open(c, NEW);
  await p.setInputFiles("#restore-file", bkOld); await p.waitForTimeout(800);
  check("Neu liest alte Sicherung: Ergebnisse identisch", JSON.stringify(await table(p)) === JSON.stringify(tOld));
  check("Neu: Note der unvollständigen Person leer", (await table(p)).some(r => r.includes("Falk") && r.split("|")[5] === "–"));
  await p.click('.tab[data-view="plan"]');
  await p.setInputFiles("#plan-file", planOld); await p.waitForTimeout(600);
  check("Neu liest alten Prüfungsplan (zusätzliche Prüfung)", (await p.evaluate(() => readIndex().exams.length)) === 2, await p.evaluate(() => readIndex().exams.map(e => e.label).join(", ")));
  await p.setInputFiles("#tpl-upload", tplOld); await p.waitForTimeout(300);
  check("Neu liest alte Zeitraster-Datei", (await p.evaluate(() => slotTemplates().map(t => t.name))).includes("Raster Q1 GK alt"));
  // ---- neu → alt
  await p.evaluate(() => newExam("Q2 LK neu", "2026/27")); await p.waitForTimeout(200);
  await makeExam(p, "Q2 LK neu");
  const tNew = await table(p);
  const bkNew = await dl(p, () => p.click("#quick-backup"), "neu_backup.json");
  await p.click('.tab[data-view="plan"]');
  const planNew = await dl(p, () => p.click('[data-act="plan-export"]'), "neu_plan.json");
  const tplNew = await dl(p, () => p.click('[data-act="tpl-file"][data-i="1"]'), "neu_zeitraster.json");
  check("Keine JS-Fehler (neu)", !p.errs.length, p.errs.join("|"));
  console.log("Neue Dateinamen:", [bkNew, planNew, tplNew].map(f => path.basename(f)).join(", "), "| vorgeschlagen:", await p.evaluate(() => [backupName(), `Pruefungsplan${nameTag()}.json`].join(", ")));
  await c.close();
  c = await ctxNew(b); p = await open(c, OLD);
  await p.setInputFiles("#restore-file", bkNew); await p.waitForTimeout(800);
  const idx = await p.evaluate(() => readIndex().exams.map(e => e.label));
  check("Alt liest neue Sicherung (alle Prüfungen)", idx.length === 3, idx.join(", "));
  await p.evaluate(() => { const e = readIndex().exams.find(x => x.label.startsWith("Q2 LK neu")); switchExam(e.id); });
  check("Alt: Ergebnisse der neuen Prüfung identisch", JSON.stringify(await table(p)) === JSON.stringify(tNew));
  await p.click('.tab[data-view="plan"]');
  await p.setInputFiles("#plan-file", planNew); await p.waitForTimeout(600);
  check("Alt liest neuen Prüfungsplan", (await p.evaluate(() => readIndex().exams.length)) === 4);
  await p.setInputFiles("#tpl-upload", tplNew); await p.waitForTimeout(300);
  check("Alt liest neue Zeitraster-Datei", (await p.evaluate(() => slotTemplates().map(t => t.name))).includes("Raster Q2 LK neu"));
  check("Keine JS-Fehler (alt liest neu)", !p.errs.length, p.errs.join("|"));
  await b.close(); console.log(`\n${ok} OK, ${fail} FAIL`);
})().catch(e => { console.error(e); process.exit(2); });
