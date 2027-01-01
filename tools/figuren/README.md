# Figuren-Werkstatt (seit v5.257)

Die Kinder, Hütchen und Bälle in den Übungsbildern sind mit Blender gerenderte Bilder. Fertig verpackt liegen sie in
`data/figuren.json` (Name → Ausschnitt x, y, Breite, Höhe, WebP als Base64). `node tools/exercises.mjs build` bettet sie in
`index.html` ein. Seit v5.258 gilt das nur für das Standbild; in „Ablauf ansehen“ bewegen sich echte 3D-Figuren (unten). Für neue Übungen braucht man diese Werkstatt nicht, nur für andere Figuren, Haltungen oder Trikots.

Namen: `<team><variante>-<haltung>-<richtung>`, z. B. `b1-run3-45`. Teams b, r, w, y (Torhüter*in), t (Trainer*in);
Richtung in Grad (0 = rechts, 90 = nach hinten), 135/180/225 entstehen durch Spiegeln. Aus dem Laufzyklus `run0` bis `run7` werden nur `run0` und `run4` gebraucht, die übrigen vor dem Packen weglassen.

## Neu rendern (Linux, ohne Grafikkarte, etwa 7 Minuten)
1. `python3.13 -m venv /tmp/bv && /tmp/bv/bin/pip install bpy pillow`
2. MPFB2 (`github.com/makehumancommunity/mpfb2`) nach `/tmp/mh/mpfb2`, die Haare, Schuhe, Augen und Brauen aus
   `github.com/simgine/simgine` (Ordner `characters/visuals/make_human/items`) nach `/tmp/mh/sim`.
3. Diese Dateien nach `/tmp/werk` kopieren und dort arbeiten: `bash satz.sh` (Figuren nach `sx/`),
   `/tmp/bv/bin/python requis.py sp` (Hütchen, Ball nach `sp/`).
4. `/tmp/bv/bin/python packen.py <Projekt>/data/figuren.json 240 70` (Kantenlänge, Qualität), dann `node tools/exercises.mjs build`.
   `packen.py` packt alles, was in `sx/` liegt; nie gebrauchte Haltungen (b/w `abwehr`, y/t `jubel`) vorher aus `data/figuren.json` nehmen.

## Bewegte 3D-Figuren (`data/modelle.json`)
`modell.py` macht aus denselben Personen drei kleine Gitter mit Knochen (Kind kurze Haare, Kind Zopf, Trainer*in) und speichert dazu alle Bewegungen
aus `bewegung.py` (laufen, dribbeln, passen, schießen, werfen, fangen, hechten …) als Knochendrehungen, zusammen rund 370 KB:
`/tmp/bv/bin/python modell.py modelle.json` (etwa 2 Minuten), Datei nach `data/` kopieren, dann `node tools/exercises.mjs build`.
Gezeichnet werden sie in der App mit WebGL (`buehne`, `filmStart` in `index.html`), die Bewegung kommt aus dem Drehbuch der Übung (`regie`).

## Herkunft
Körper: MakeHuman/MPFB2, erzeugte Figuren sind CC0 (gemeinfrei). Haare, Schuhe, Augen und Brauen: MakeHuman-Systemassets, seit
September 2020 ausdrücklich als CC0 freigegeben; einzelne Material-Dateien tragen noch den alten AGPL-Vermerk. Ins Projekt übernommen
sind die gerenderten Bilder und daraus abgeleitete, stark vereinfachte Gitter (`data/modelle.json`). Trikot, Hose, Stutzen, Hütchen, Ball und Rasen sind selbst gebaut.
