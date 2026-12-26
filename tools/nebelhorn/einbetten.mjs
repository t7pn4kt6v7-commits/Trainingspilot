// Schreibt tools/nebelhorn/nebelhorn.mp3 als Base64 in index.html (HORN_MP3).
import fs from 'node:fs';
const seite = new URL('../../index.html', import.meta.url);
const ton = fs.readFileSync(new URL('./nebelhorn.mp3', import.meta.url)).toString('base64');
const html = fs.readFileSync(seite, 'utf8');
const muster = /var HORN_MP3 = '[^']*';/;
if (!muster.test(html)) { console.error('HORN_MP3 nicht gefunden'); process.exit(1); }
fs.writeFileSync(seite, html.replace(muster, () => `var HORN_MP3 = '${ton}';`));
console.log(`Nebelhorn eingebettet (${Math.round(ton.length / 1024)} KB)`);
