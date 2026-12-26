// Prüft das Signal im Training: Nebelhorn am Übungsende, Ruhe nach dem Verlassen, richtiger Stand bei der Rückkehr.
// Aufruf: NODE_PATH=$(npm root -g) node tools/signalpruefung.mjs [--foto datei.png]
import { createRequire } from 'node:module';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const foto = process.argv.includes('--foto') ? process.argv[process.argv.indexOf('--foto') + 1] : null;
const srv = http.createServer((q, r) => fs.readFile(path.join(root, decodeURIComponent(q.url.split(/[?#]/)[0])), (e, b) => {
  if (e) { r.statusCode = 404; r.end(); return; }
  r.setHeader('content-type', q.url.includes('.html') ? 'text/html' : 'application/octet-stream'); r.end(b);
})).listen(0);
await new Promise(ok => srv.once('listening', ok));
const br = await chromium.launch();
let fehler = 0;
const pruefe = (name, ok, info) => { if (!ok) fehler++; console.log((ok ? 'ok     ' : 'FEHLER ') + name + (info === undefined ? '' : ' – ' + JSON.stringify(info))); };

const ctx = await br.newContext({ viewport: { width: 375, height: 812 }, hasTouch: true });
await ctx.addInitScript(() => {
  sessionStorage.setItem('trainingspilot:startflug', '1');
  // Zeit vorspulen, Hörner und Kontexte mitzählen, Sichtbarkeit und Wake Lock steuern
  const echt = Date.now.bind(Date), D = Date; let vor = 0; const jetzt = () => echt() + vor;
  window.Date = class extends D { constructor(...a) { if (a.length) super(...a); else super(jetzt()); } static now() { return jetzt(); } };
  window.__vor = ms => { vor += ms; };
  window.__horn = 0; window.__ctx = [];
  const s0 = AudioBufferSourceNode.prototype.start;
  AudioBufferSourceNode.prototype.start = function (...a) { window.__horn++; return s0.apply(this, a); };
  const AC = AudioContext; window.AudioContext = class extends AC { constructor(...a) { super(...a); window.__ctx.push(this); } };
  let versteckt = false;
  Object.defineProperty(document, 'hidden', { get: () => versteckt });
  Object.defineProperty(document, 'visibilityState', { get: () => versteckt ? 'hidden' : 'visible' });
  window.__weg = v => { versteckt = v; document.dispatchEvent(new Event('visibilitychange')); };
  window.__sperren = 0;
  Object.defineProperty(navigator, 'wakeLock', { value: { request: async () => {
    const w = new EventTarget(); w.released = false; window.__sperren++;
    w.release = async () => { if (!w.released) { w.released = true; window.__sperren--; w.dispatchEvent(new Event('release')); } };
    document.addEventListener('visibilitychange', () => { if (versteckt) w.release(); }); return w;
  } } });
});
const p = await ctx.newPage(); const js = []; p.on('pageerror', e => js.push(e.message));
const w = ms => p.waitForTimeout(ms);
const lage = () => p.evaluate(() => ({ horn: window.__horn, ton: window.__ctx.map(c => c.state), wach: window.__sperren, uhr: document.getElementById('tm-countdown')?.textContent,
  hinweis: document.getElementById('tmv2-hint')?.textContent, banner: document.getElementById('tm-signal-banner')?.hidden === false,
  text: document.getElementById('tm-signal-text')?.textContent, audio: [...document.querySelectorAll('audio')].filter(a => !a.paused).length }));
const sek = t => { const [m, s] = t.split(':').map(Number); return m * 60 + s; };

await p.goto(`http://localhost:${srv.address().port}/index.html`); await w(1200);
await p.$eval('#v2-firststart-go', x => x.click()).catch(() => {});
await p.$eval('#generate-btn', x => x.click()); await w(1200);
await p.$eval('#quick-start-btn', x => x.scrollIntoView({ block: 'center' })); await p.click('#quick-start-btn'); await w(1500);
let l = await lage();
pruefe('Training läuft, Ton bereit, Bildschirm bleibt an', l.ton.join() === 'running' && l.wach === 1 && /Nebelhorn/.test(l.hinweis), l);
if (foto) await p.screenshot({ path: foto });

await p.evaluate(r => window.__vor(r * 1000 - 1500), sek(l.uhr)); await w(3500); l = await lage();
pruefe('Übungsende: genau ein Horn und Hinweis', l.horn === 1 && l.banner, l);
await w(10500); l = await lage(); pruefe('Wiederholung nach 10 s', l.horn === 2, l.horn);
await p.evaluate(() => window.__weg(true)); await w(11000); l = await lage();
pruefe('App verlassen: sofort still, keine Wiederholung', l.horn === 2 && l.ton.join() === 'suspended' && l.audio === 0 && l.wach === 0, l);
await p.evaluate(() => { window.__vor(120000); window.__weg(false); }); await w(1200); l = await lage();
pruefe('Rückkehr: Ton bereit, kein verspätetes Horn, Hinweis aktuell', l.horn === 2 && l.ton.join() === 'running' && l.wach === 1 && /ist seit 2 Min/.test(l.text), l);
await p.click('#tm-signal-next-btn'); await w(1200); l = await lage(); const vorher = sek(l.uhr);
await p.evaluate(() => { window.__weg(true); window.__vor(60000); }); await w(500); await p.evaluate(() => window.__weg(false)); await w(1200); l = await lage();
pruefe('Eine Minute weg: Uhr ist eine Minute weiter', vorher - sek(l.uhr) >= 60 && vorher - sek(l.uhr) <= 66, [vorher, sek(l.uhr)]);
await p.evaluate(() => window.__weg(true)); await p.evaluate(r => window.__vor(r * 1000 + 60000), sek(l.uhr)); await w(2500); l = await lage();
pruefe('Übung endet, während die App weg ist: kein Ton', l.horn === 2 && l.ton.join() === 'suspended', l.horn);
await p.evaluate(() => window.__weg(false)); await w(1500); l = await lage();
pruefe('Danach zurück: Hinweis ohne Ton', l.horn === 2 && l.banner && /ist seit/.test(l.text), l.text);
await p.click('#tm-signal-next-btn'); await w(1000);
await p.click('#tmv2-menu-btn'); await p.click('#tm-pause-btn'); await w(1000); l = await lage();
pruefe('Pause: Hinweis sagt, dass das Signal aus ist', /Pausiert/.test(l.hinweis), l.hinweis);
await p.click('#tmv2-menu-btn'); await p.click('#tm-pause-btn'); await w(1000);
await p.click('#tmv2-menu-btn'); const end = await p.$('#tm-end-btn'); await end.click(); await end.click(); await w(1200); l = await lage();
pruefe('Training beendet: Bildschirm darf ausgehen, nichts spielt', l.wach === 0 && l.audio === 0 && l.uhr === undefined, l);
pruefe('Nur ein AudioContext', l.ton.length === 1, l.ton.length);
pruefe('Keine JavaScript-Fehler', !js.length, js);
await br.close(); srv.close();
process.exit(fehler ? 1 : 0);
