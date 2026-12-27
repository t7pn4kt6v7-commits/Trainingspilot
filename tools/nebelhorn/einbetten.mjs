// Schreibt nebelhorn.mp3 (HORN_MP3) und nebelhorn-8k.u8 (HORN_PCM) als Base64 in index.html.
import fs from 'node:fs';
const seite = new URL('../../index.html', import.meta.url);
const mp3 = fs.readFileSync(new URL('./nebelhorn.mp3', import.meta.url));
// Tonspur fürs Handy: dieselbe Aufnahme unkomprimiert (8 kHz, 8 Bit, mono, ohne Kopf)
const pcm = fs.readFileSync(new URL('./nebelhorn-8k.u8', import.meta.url)).toString('base64');
const ton = mp3.toString('base64');
const html = fs.readFileSync(seite, 'utf8');
const mp3Muster = /var HORN_MP3 = '[^']*';/, pcmMuster = /var HORN_PCM = '[^']*';/;
if (!mp3Muster.test(html) || !pcmMuster.test(html)) { console.error('HORN_MP3 oder HORN_PCM nicht gefunden'); process.exit(1); }
fs.writeFileSync(seite, html.replace(mp3Muster, () => `var HORN_MP3 = '${ton}';`).replace(pcmMuster, () => `var HORN_PCM = '${pcm}';`));
console.log(`Nebelhorn eingebettet (${Math.round(ton.length / 1024)} KB)`);
