// Schreibt tools/nebelhorn/nebelhorn.mp3 als Base64 in index.html (HORN_MP3).
import fs from 'node:fs';
const seite = new URL('../../index.html', import.meta.url);
const mp3 = fs.readFileSync(new URL('./nebelhorn.mp3', import.meta.url));
// Die Tonspur fürs Handy setzt gleich große, voneinander unabhängige Blöcke voraus (buildSignalTrack)
for (let i = 0; i < mp3.length; i += 96) {
  if (mp3.length % 96 || mp3.readUInt16BE(i) !== 0xfff3 || mp3[i + 4] !== 0) { console.error('Falsches Format, siehe README.md'); process.exit(1); }
}
const ton = mp3.toString('base64');
const html = fs.readFileSync(seite, 'utf8');
const muster = /var HORN_MP3 = '[^']*';/;
if (!muster.test(html)) { console.error('HORN_MP3 nicht gefunden'); process.exit(1); }
fs.writeFileSync(seite, html.replace(muster, () => `var HORN_MP3 = '${ton}';`));
console.log(`Nebelhorn eingebettet (${Math.round(ton.length / 1024)} KB)`);
