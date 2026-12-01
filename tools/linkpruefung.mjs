#!/usr/bin/env node
// Sicherheitsprüfung für geteilte Plan-Links: Ein manipulierter Link (#p=…) darf nie Skript in der App ausführen.
// Setzt in jedes Feld des Links (Altersklasse, Jahrgänge, Kinder, Trainer*innen, Dauer, Datum, Verein, Kennung, Stufe,
// Übungstitel, Übungsdauer) ein <img onerror=…> und prüft in Chromium, dass nichts ausgeführt oder eingefügt wird.
//   NODE_PATH=$(npm root -g) node tools/linkpruefung.mjs      Ausgang 1, wenn ein Feld durchkommt
import { createRequire } from 'node:module'; const require = createRequire(import.meta.url);
const { chromium } = require('playwright'); import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import { fileURLToPath } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const srv = http.createServer((q, r) => { let f = decodeURIComponent(q.url.split('?')[0]); if (f.endsWith('/')) f += 'index.html'; f = path.join(ROOT, f); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { f = path.join(ROOT, 'pwa', path.basename(f)); } if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': f.endsWith('.html') ? 'text/html; charset=utf-8' : f.endsWith('.json') ? 'application/json' : 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
await new Promise(r => srv.listen(0, '127.0.0.1', r)); const base = `http://127.0.0.1:${srv.address().port}/index.html`;
const P = '<img src=x onerror="window.__xss=1">';
const mk = (o) => { const a = [2, 's1', 'mittel', 'U8 (F-Jugend)', '2018/2019', 14, 2, 60, '2026-11-30', [['g', 5], ['c', 5]]]; Object.assign(a, o); return a; };
const cases = {
  altersklasse: mk({ 3: P }), jahrgaenge: mk({ 4: P }), kinder: mk({ 5: P }), trainer: mk({ 6: P }), dauer: mk({ 7: P }), datum: mk({ 8: P }), verein: mk({ 10: P }), shareId: mk({ 1: P }),
  tier: mk({ 2: P }), phaseTitel: mk({ 9: [['g', 5], ['~aufwaermen|' + P, 10], ['c', 5]] }), phaseDauer: mk({ 9: [['g', P], ['c', 5]] }),
};
const br = await chromium.launch(); const out = {};
for (const [k, arr] of Object.entries(cases)) {
  const pg = await br.newPage(); await pg.addInitScript(() => { navigator.share = async () => {}; });
  const b64 = Buffer.from(JSON.stringify(arr)).toString('base64url');
  await pg.goto(base + '#p=r' + b64); await pg.waitForTimeout(2500);
  const hit = await pg.evaluate(() => window.__xss === 1);
  const img = await pg.evaluate(() => document.querySelectorAll('img[src="x"]').length);
  out[k] = { script: hit, injiziertesImg: img }; await pg.close();
}
await br.close(); srv.close();
const bad = Object.entries(out).filter(([, v]) => v.script || v.injiziertesImg);
for (const [k, v] of Object.entries(out)) console.log((v.script || v.injiziertesImg ? '✗ ' : '✓ ') + 'Feld ' + k);
if (bad.length) { console.error('FEHLER: manipulierte Links führen Code aus (' + bad.map(b => b[0]).join(', ') + ') – siehe sanitizeSkeleton in index.html.'); process.exit(1); }
console.log('Alle Felder sicher.');
