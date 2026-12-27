// Prüft das Signal im Training: Nebelhorn am Übungsende, Ruhe nach dem Verlassen, richtiger Stand bei der Rückkehr.
// Aufruf: NODE_PATH=$(npm root -g) node tools/signalpruefung.mjs [--foto datei.png]
import { createRequire } from 'node:module';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const foto = process.argv.includes('--foto') ? process.argv[process.argv.indexOf('--foto') + 1] : null;
const srv = http.createServer((q, r) => fs.readFile(path.join(root, decodeURIComponent(q.url.split(/[?#]/)[0]).replace(/^\/test\//, '/')), (e, b) => {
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
  window.__stopp = 0; const e0 = AudioBufferSourceNode.prototype.stop;
  AudioBufferSourceNode.prototype.stop = function (...a) { window.__stopp++; return e0.apply(this, a); };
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
const st = await p.evaluate(() => window.__stopp); await p.click('#tm-signal-text'); await w(300);
pruefe('Tipp beendet das laufende Horn', await p.evaluate(() => window.__stopp) === st + 1);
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
await ctx.close();

// ---- Handy: gesperrt in der Tasche muss das Horn kommen, nach dem Beenden nicht
const h = await br.newContext({ viewport: { width: 375, height: 812 }, isMobile: true, hasTouch: true,
  userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.6 Mobile/15E148 Safari/604.1' });
await h.addInitScript(() => {
  sessionStorage.setItem('trainingspilot:startflug', '1');
  const echt = Date.now.bind(Date), D = Date; let vor = 0; const jetzt = () => echt() + vor;
  window.Date = class extends D { constructor(...a) { if (a.length) super(...a); else super(jetzt()); } static now() { return jetzt(); } };
  window.__vor = ms => { vor += ms; };
  let versteckt = false;
  Object.defineProperty(document, 'hidden', { get: () => versteckt });
  Object.defineProperty(document, 'visibilityState', { get: () => versteckt ? 'hidden' : 'visible' });
  window.__weg = v => { versteckt = v; document.dispatchEvent(new Event('visibilitychange')); };
  window.__horn = 0; const s0 = AudioBufferSourceNode.prototype.start;
  AudioBufferSourceNode.prototype.start = function (...a) { window.__horn++; return s0.apply(this, a); };
  const u0 = URL.createObjectURL; URL.createObjectURL = b => { if (b.type === 'audio/wav') window.__spur = b; return u0.call(URL, b); };
  // Beginn jedes Horns in der Spur (Sekunden): erster Ton nach mindestens 1 s Stille
  window.__hoerner = async () => {
    const b = new Uint8Array(await window.__spur.arrayBuffer()).subarray(44), r = []; let still = 1e6;
    for (let i = 0; i < b.length; i++) { if (Math.abs(b[i] - 128) > 8) { if (still > 8000) r.push(+(i / 8000).toFixed(1)); still = 0; } else still++; }
    return r;
  };
  // Lautstärke in einem Ausschnitt der Spur, wirklich dekodiert
  window.__laut = async (von, bis) => {
    const c = new OfflineAudioContext(1, 1, 8000);
    const d = (await c.decodeAudioData(await window.__spur.arrayBuffer())).getChannelData(0).subarray(von * 8000, bis * 8000);
    return +Math.sqrt(d.reduce((x, y) => x + y * y, 0) / d.length).toFixed(3);
  };
});
const q = await h.newPage(); q.on('pageerror', e => js.push(e.message)); const wq = ms => q.waitForTimeout(ms);
const lh = () => q.evaluate(() => ({ spielt: [...document.querySelectorAll('audio')].filter(a => !a.paused).map(a => Math.round(a.currentTime)), einzeln: window.__horn,
  uhr: document.getElementById('tm-countdown')?.textContent, hinweis: document.getElementById('tmv2-hint')?.textContent, text: document.getElementById('tm-signal-text')?.textContent }));
await q.goto(`http://localhost:${srv.address().port}/index.html`); await wq(1200);
await q.$eval('#v2-firststart-go', x => x.click()).catch(() => {});
await q.$eval('#generate-btn', x => x.click()); await wq(1200);
await q.$eval('#quick-start-btn', x => x.scrollIntoView({ block: 'center' })); await q.tap('#quick-start-btn'); await wq(1500);
let m = await lh(); if (foto) await q.screenshot({ path: foto.replace('.png', '-handy.png') });
pruefe('Handy: Tonspur läuft, Hinweis nennt das Einstecken', m.spielt.length === 1 && /einsteckst/.test(m.hinweis), m);
let hz = await q.evaluate(() => window.__hoerner());
pruefe('Handy: drei Hörner zum Ende der ersten Übung', Math.abs(hz[0] - 300) < 2 && Math.abs(hz[1] - hz[0] - 10) < 0.2 && Math.abs(hz[2] - hz[0] - 20) < 0.2, hz);
const laut = await q.evaluate(async t => [await window.__laut(t - 4, t - 1), await window.__laut(t, t + 4)], hz[0]);
pruefe('Handy: vorher still, dann laut', laut[0] < 0.001 && laut[1] > 0.1, laut);
await q.evaluate(() => window.__weg(true)); const a0 = (await lh()).spielt[0]; await wq(3000); m = await lh();
pruefe('Handy gesperrt: Tonspur läuft weiter', m.spielt[0] >= a0 + 2, m.spielt);
await q.evaluate(() => { window.__vor(420000); window.__weg(false); }); await wq(1500); m = await lh();
const hz2 = await q.evaluate(() => window.__hoerner());
pruefe('Handy nach 7 Min. entsperrt: Hinweis aktuell, nächste Hörner richtig, kein Doppelton', /ist seit/.test(m.text) && m.einzeln === 0 && hz2.length < hz.length && Math.abs(hz2[0] - (hz[3] - 424)) < 5, [m.text, hz2.slice(0, 3), hz.slice(3, 5)]);
await q.tap('#tm-signal-next-btn'); await wq(1000); m = await lh();
await q.evaluate(r => window.__vor(r * 1000 - 2500), sek(m.uhr)); await wq(200); await q.evaluate(() => window.__weg(false)); await wq(3500);
const vorTipp = await q.evaluate(() => window.__hoerner());
await q.tap('#tm-signal-text'); await wq(800); const nachTipp = await q.evaluate(() => window.__hoerner());
pruefe('Tipp während des Horns: Ruhe, spätere Hörner bleiben am Platz', vorTipp[0] < 2.6 && nachTipp[0] > 30 && Math.abs(vorTipp.find(x => x > 30) - nachTipp[0] - 4.5) < 2, [vorTipp.slice(0, 4), nachTipp.slice(0, 2)]);
await q.tap('#tm-signal-next-btn'); await wq(1000);
await q.tap('#tmv2-menu-btn'); await q.tap('#tm-pause-btn'); await wq(1000); pruefe('Handy: Pause hält die Tonspur an', !(await lh()).spielt.length);
await q.tap('#tmv2-menu-btn'); await q.tap('#tm-pause-btn'); await wq(1000); pruefe('Handy: Fortsetzen startet sie wieder', (await lh()).spielt.length === 1);
await q.evaluate(() => { window.__weg(true); window.dispatchEvent(new Event('pagehide')); }); await wq(500); pruefe('Handy: Sperren mit pagehide hält die Spur nicht an', (await lh()).spielt.length === 1);
await q.evaluate(() => window.__weg(false)); await wq(1200);
await q.tap('#tmv2-menu-btn'); await q.tap('#tm-end-btn'); await q.tap('#tm-end-btn'); await wq(1200); pruefe('Handy: Training beendet, Ruhe', !(await lh()).spielt.length);
// „Signal testen“ (nur Testumgebung), auch bei angehaltenem Training: erst Stille, Ergebnis nach dem Entsperren
await q.goto(`http://localhost:${srv.address().port}/test/index.html`); await wq(1200);
await q.$eval('#v2-firststart-go', x => x.click()).catch(() => {});
await q.$eval('#generate-btn', x => x.click()); await wq(1200);
await q.$eval('#quick-start-btn', x => x.scrollIntoView({ block: 'center' })); await q.tap('#quick-start-btn'); await wq(800);
if (await q.$('#tmv2-menu-btn') === null) { await q.tap('#quick-start-btn'); } await wq(1200);
await q.tap('#tmv2-menu-btn'); await q.tap('#tm-pause-btn'); await wq(800);
await q.tap('#tmv2-menu-btn'); await q.tap('#tmv2-signaltest-btn'); await wq(2000);
const box = () => q.$eval('#signaltest-box', x => x.textContent).catch(() => '');
const b1 = await box(); if (foto) await q.screenshot({ path: foto.replace('.png', '-test.png') });
pruefe('Signaltest bei Pause: kein Horn sofort, Spur läuft', /Jetzt sperren/.test(b1) && (await lh()).einzeln === 0 && (await lh()).spielt.length === 1, b1);
await q.evaluate(() => window.__weg(true)); await wq(16000); await q.evaluate(() => window.__weg(false)); await wq(600);
const b2 = await box(); pruefe('Signaltest: Ergebnis nach dem Entsperren', /Gesperrt 1[67] s, Ton lief 1[5-7] s weiter/.test(b2), b2);
await q.evaluate(() => { window.__vor(45000); document.querySelectorAll('audio').forEach(a => { if (!a.paused) a.currentTime = a.duration - 0.5; }); }); await wq(2500); pruefe('Signaltest vorbei: Training bleibt angehalten', !(await lh()).spielt.length && /Pausiert/.test((await lh()).hinweis), (await lh()).hinweis);
pruefe('Handy: keine JavaScript-Fehler', !js.length, js);
await br.close(); srv.close();
process.exit(fehler ? 1 : 0);
