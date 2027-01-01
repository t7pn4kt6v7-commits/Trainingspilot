# Trainingspilot – Hinweise für die Weiterentwicklung

## Bei jeder neuen Funktion oder Änderung für Nutzer*innen
1. **„Über Trainingspilot & Funktionen“** (`#about-panel` in `index.html`) inhaltlich anpassen:
   neue Funktionen als Zeile ergänzen, überholte Zeilen ändern oder entfernen.
   Die Zahl der Übungen wird automatisch beim Laden gezählt (`fillAboutCounts`) – keine
   Zahlen fest in den Text schreiben.
2. **Version erhöhen**: `APP_VERSION`, `<title>`, Versions-Badge und Kopfkommentar `Version:`.
3. **Changelog** im Kopfkommentar und **`USER_CHANGELOG`** (erscheint im Update-Hinweis) ergänzen.
   Punkt 2 und 3 in einem Schritt: `node tools/release.mjs bump --log "…" --neu "…"`; den ganzen Ablauf bis
   Test und Produktiv beschreibt der Skill `/freigabe` (`.claude/skills/freigabe/SKILL.md`).
   `node tools/release.mjs check` läuft auch in GitHub Actions und blockiert unstimmige Versionen.
   `USER_CHANGELOG` höchstens 4–6 kurze Punkte, die wichtigsten zuerst, Älteres löschen: Bereits geöffnete Apps
   älterer Versionen lesen die *ganze* Liste aus der Live-Seite und zeigen sie im Update-Fenster (v5.197: unscrollbar, App unbenutzbar).

## Abläufe
- Änderungen gehen per Pull Request gegen `test` (Testumgebung `/test/`), erst nach Freigabe
  per PR `test` → `main` (Produktivumgebung). Details: `UMGEBUNGEN.md`.
- Übungen liegen in `data/exercises/*.json`; nach Änderungen `node tools/exercises.mjs build`
  und `node tools/exercises.mjs check`.
- Übungsdarstellung (seit v5.182): eigenes 3D-Bild (`diagram.scene`) und gegliederter Text
  (`aufbau`, `ablauf`, `regeln`, `leichter`, `schwerer`), Aufbau siehe `data/exercises/README.md`.
  Alle Übungen sind umgestellt; neue Übungen bitte direkt in diesem Format anlegen.
  Begrüßung/Abschluss (`sceneSitzkreis`) und Abschlussspiel (`sceneGameFormat`) nutzen ebenfalls den 3D-Zeichner.
  Nach dem Umstellen alle Bilder ansehen (Überdeckungen, abgeschnittene Beschriftungen).
  Neue oder überarbeitete Übungen über den Agenten `uebungs-autor` (`.claude/agents/uebungs-autor.md`);
  Prüfbilder: `NODE_PATH=$(npm root -g) node tools/uebungsbilder.mjs <id>,<id> --film`.
- **Figuren im Standbild (seit v5.257):** Kinder, Hütchen und Ball sind gerenderte Bilder
  (`data/figuren.json`, Werkstatt `tools/figuren/README.md`), von `exercises.mjs build` ans **Ende** von `index.html` gesetzt (`figuren-data`), ihre Maße als `FIGUREN_MASS` in
  den Übungs-Code. Sie müssen am Ende bleiben: Die Update-Prüfung bricht den Abruf davor ab (`textOhneBilder`) und spart so gut 1 MB mobile Daten je Prüfung.
  Bilder verweisen nur auf die Figuren (`<use href="#sp-…">`); wer ein Übungsbild anzeigt, ruft vorher `figurenLaden(svg)` auf (macht `sceneWrapHtml`), sonst fehlen die Kinder.
  Pfeile führen von selbst um Hütchen herum (`szeneWeg`).
  Ältere gespeicherte Pläne bekommen beim Lesen die neuen Bilder (`neueBilder`).
- **„Ablauf ansehen“ (seit v5.258, Wunsch des Nutzers: Abspielknopf am Bild, Trainer*in entscheidet selbst):** Runder Abspielknopf oben rechts im Übungsbild, auf allen Geräten und im Übungskatalog gleich klein und ohne Text (Wunsch des Nutzers),
  Bild antippen zeigt es nur groß. Im Film ist der laufende Schritt im Text hervorgehoben, Schritte sind antippbar.
  Nutzer (01.01.2027): Der Film muss flüssig sein und genau zum Text passen, das ist das Alleinstellungsmerkmal der App. Aus Pfeilen geraten (v5.257) war er oft falsch.
  Deshalb hat **jede Übung ein eigenes Drehbuch** (`diagram.scene.film`, Sprache in `data/exercises/README.md`, Abschnitt „Film“). Ändert sich `ablauf`, das Drehbuch mitändern
  und mit `uebungsbilder.mjs <id> --film` ansehen. `check` findet fehlende Schritte und unmögliche Bälle, aber nicht, ob der Inhalt stimmt.
  Technik: `regie` (Drehbuch → Bewegung), `buehne` (WebGL, 3D-Figuren aus `data/modelle.json`), `filmStart`. Ohne WebGL bleibt das Standbild mit Hinweis.
- **Gesprochene Erklärung zum Ablauf (v5.260, Versuch mit drei Übungen, Wunsch des Nutzers):** Beim Abspielen erklärt die Stimme aus dem Erklärvideo, wer wann was macht;
  der Film richtet sich nach dem Ton (`diagram.scene.ton`, `filmTon`, Dateien in `video/ton/`, Werkstatt `tools/figuren/ton/README.md`). Drin sind „Von Hütchen zu Hütchen“, „Pass-Karussell“
  und „Kombination über die dritte Person“. Im laufenden Training immer stumm. Weitere Übungen erst, wenn der Nutzer den Versuch gut findet.
- **Erklärvideo** (Werkstatt `tools/video/`, Anleitung `tools/video/README.md`): Das Video entsteht aus `drehbuch.json` + der echten App.
  Agent `video-produzent` (`.claude/agents/video-produzent.md`, Skill `/erklaervideo`) hält es aktuell; `node tools/video/pruefung.mjs [--technik]`
  zeigt, was veraltet ist (läuft bei PRs auch als Action „Video-Aktualität“). **Bei Änderungen an Knöpfen, Beschriftungen oder neuen
  Funktionen** den Hinweis der Prüfung beachten (Drehbuch anpassen oder „bewusst nicht“ eintragen). 
  **In der App (seit v5.235):** Knopf „Video“ neben „Infos & App einrichten“ (Wunsch des Nutzers, `openVideoV2`), Vollbild mit antippbaren Themen.
  Austauschen ohne neue Version: `video/erklaervideo.mp4`, `video/start.jpg` und `video/kapitel.json` (Startzeit `ab` in Sekunden, `titel`) ersetzen.
  Dieser Film stammt nicht aus `tools/video/`, sondern aus den Projektdateien (`erklaervideo/entwurf-8/`). `pages.yml` läuft immer in der Fassung von `main`.
- **Es gibt nur noch eine Oberfläche (seit v5.252, Entscheidung des Nutzers):** Die frühere Oberfläche und die Schalter `UI_V2`/`UI_V3` sind entfernt, ebenso
  ihre längst unsichtbaren Teile (Bewerten/Kommentieren an der Übung, Taschenmodus, bunte Zeitleiste, Fenster „Zeiten anpassen“, Wischen zum Auslassen).
  Zurück geht es nur über den Git-Verlauf (v5.251). Die Klassen `.ui-v2`/`.ui-v3` an `<html>` bleiben: An ihnen hängt die gesamte Gestaltung.
- **Prozesshaus** (`haus.html`, …/Trainingspilot/haus.html): Überblick über Systeme, Abläufe und Konten mit Links.
  Kommen Systeme, Workflows, Konten oder Bereiche hinzu oder fallen weg, dort mitpflegen.
- **Übungskatalog** (`uebungen.html`, …/Trainingspilot/uebungen.html bzw. /test/uebungen.html): alle Übungen mit Bild, Aufbau, Ablauf und
  Material zum Durchgehen, Filter Altersstufe, Schwerpunkt, Halle, neu. Liest `index.html` derselben Umgebung, muss also nicht gepflegt werden.
  Zum Prüfen neuer Übungen durch Menschen (Link im Prozesshaus).
- Auf kleinen Handys prüfen (iPhone SE 320 px, iPhone 13 mini 375 px) und auf dem iPad: keine abgeschnittenen
  Beschriftungen, kein waagerechtes Scrollen. Dafür gibt es den Agenten `mobil-pruefer` bzw.
  `NODE_PATH=$(npm root -g) node tools/mobilpruefung.mjs` (Bericht und Fotos je Gerät und Ansicht).
  Dieselbe Prüfung läuft bei jedem Pull Request als GitHub Action „Mobil-Prüfung“ (Fotos als Download).

## Gespeicherte Pläne, Abschlussspiel, Zeiten (seit v5.230)
- **Speichern:** höchstens `SAVED_PLANS_MAX` (10) Pläne; `trimSavedPlans` entfernt nur vergangene Trainings, nie kommende, laufende oder gerade gespeicherte.
- **Abschlussspiel:** Das Format `adapted` ist kein offizielles Format, es wird immer aus der Kinderzahl neu gebildet (`selectGameFormatForAttendance`).
  „Anpassen“ rechnet es mit; ein von Hand gewähltes Format bleibt, solange genug Kinder da sind.
- **„Anpassen“ tauscht Unpassendes (seit v5.239, Wahl des Nutzers):** Ändert sich die Kinderzahl, tauscht `recalcPlanForAttendance` Übungen, deren
  `minKinder` darüber liegt, im selben Thema (`fittingExerciseForCount`): keine Dopplung im Plan, in der Halle nur Hallenübungen, nie im laufenden Training.
  Gibt es nichts Passendes, bleibt die Übung. `swappedFrom` merkt sich die ursprüngliche; passt sie später wieder, kommt sie zurück. Das Feld geht nicht in geteilte Links.
- **Nur passende Übungen (seit v5.243, Wunsch des Nutzers: gilt immer):** Jede Auswahl (neuer Plan, automatisch ergänztes Thema, „Wechseln“, „Anpassen“) läuft über
  `getSuitableExercises`: Kinderzahl (`minKinder`), Ort (`halle`, `nurHalle`), Material (`UNCONFIRMED_MATERIALS`). Neue Auswahlstellen nie direkt über `getExercisePool` bauen.
  Hat ein gewähltes Thema nichts Passendes, nimmt ein neuer Plan die Übung mit der kleinsten Mindestzahl, und der Plan weist darauf hin (`tooFewKidsNotes`).
- **Eigene Zeiten:** Jede Stelle, die eine Dauer von Hand ändert, ruft `markManualDuration` auf, sonst verteilt `recomputeVisibleDurations` sie neu.
- **Auslassen (seit v5.249):** Begrüßung und Abschlusskreis behalten ihre Zeit; frei werdende Minuten gehen nur an Übungen und Abschlussspiel (Wunsch des Nutzers).
  Nur wenn keine Übung und kein Abschlussspiel mehr im Plan ist, werden sie mit verteilt.
- Gleiche Titel in `jung` und `mittel` (z. B. „Torjäger-Duell“) sind Absicht: Die Fassung in `mittel` ersetzt dort die aus `jung`.

## Kein Vereinsbezug (seit v5.250, Entscheidung des Nutzers)
- Die App gehört zu keinem Verein. In App, Übungen, Link-Vorschau, Video, Begleitseiten und Impressum steht nirgends ein Vereinsname oder Wappen.
  Die gemeinsamen Rufe sprechen das Team an („Auf geht’s, Team!“, `CLUB_NAME`). `neutralizeClub` stellt ältere gespeicherte Pläne beim Lesen um,
  Vereinsnamen aus geteilten Links werden nicht übernommen.

## Datenschutz und Impressum (seit v5.251)
- Link „Impressum & Datenschutz“ unter der Startseite öffnet `openPrivacy`. Der Text muss zu dem passen, was die App wirklich tut: Kommt ein Dienst, ein Speicherort
  oder ein Sende-Weg dazu, dort mitändern. Er verspricht, dass E-Mails nach Erledigung gelöscht werden.
  „Deine Rechte“ bleibt kurz und sachlich (Wunsch des Nutzers, v5.255), aber drin: Der Hinweis ist vorgeschrieben (Art. 13 DSGVO).
  Die E-Mail-Adresse dort ist eine verborgene Adresse von iCloud+ (Wunsch des Nutzers): keine echte Adresse in die App schreiben.
- **Impressum seit v5.254 bewusst ohne Anschrift** (Entscheidung des Nutzers, 27.12.2026, Hinweis auf das Restrisiko ist gegeben): nur Name und
  verborgene E-Mail-Adresse. Private Anschrift nie eintragen und nicht erneut danach fragen.

## Quelle je Übung (seit v5.234)
- Am Ende jeder geöffneten Übung steht „Quelle: …“, abgeleitet aus `sources` oder `quelle` (`exerciseSourceLabel`, `exerciseSourceFor`). `exercises.mjs check` verlangt eins von beiden.
- Ohne Beleg nie nachträglich einen Verband eintragen. 149 ältere Übungen hatten keine Quelle und tragen „Eigene Übung“ oder „Bekanntes Kinderspiel“.
- **Quellenlage beim Ausbau v5.245 (135 neue Übungen, Reihenfolge des Nutzers: DFB, Landesverbände, Sportschulen, Vereine):** ergiebig waren die DFB-Trainingseinheiten (`…-te.pdf`),
  SBFV, FSA, BFV (dort liegen DFB-Einheiten), Magglingen/mobilesport.ch, HSV und SC Freiburg. Beim NFV und bei deutschen Sportschulen (Hennef, Kaiserau, Wedau, Barsinghausen) waren
  keine frei zugänglichen, beschriebenen Übungen zu finden. Mindestzahlen sind eingeschätzt, nicht von Trainer*innen geprüft.
- Adressen unter `training-service.fussball.de` leiten nur noch auf eine Startseite um; dieselbe Datei liegt unter `www.dfb.de/fileadmin/…`.

## Sicherheit
- **Fremde Eingaben:** Alles aus einem geteilten Link (`#p=…`, `#plan=…`) läuft durch `sanitizeSkeleton` (Zahlen begrenzt, Texte ohne
  HTML-Zeichen, Muster für Datum/Kennung, Stufe aus fester Liste), bevor es angezeigt wird. Neue Felder im Link dort aufnehmen.
  Prüfung: `NODE_PATH=$(npm root -g) node tools/linkpruefung.mjs` (läuft auch in der Action „Mobil-Prüfung“).
- **Content-Security-Policy** (Meta-Tag in `index.html`): nur die eigene Adresse; die Schriften (Anton, Work Sans) sind als Base64 in `index.html` eingebettet, es gibt keine Anfrage an Google. Kommt ein neuer externer Dienst
  (Skript, Schrift, Bild, Abruf) dazu, muss er dort eingetragen werden – sonst blockiert der Browser ihn.
- Kopieren lässt sich eine öffentlich ausgelieferte Seite nicht verhindern (siehe Rückfrage zum Kopierschutz): Schutz nur rechtlich: `LICENSE` (alle Rechte vorbehalten, Rechteinhaber „Hennes Liethmann“) und Urheberhinweis im Info-Panel, seit v5.232 zusätzlich als
  ruhige Zeile unter der Startseite (`.start-copyright`; bewusst nicht unter dem Plan, dort stehen schon zwei Hinweise).
  Wortlaut in der App überall nur „© 2026 Hennes Liethmann. Alle Rechte vorbehalten.“ – kein Verbot der Weitergabe: Die App darf jede*r gern weitergeben, die Rechte bleiben allein bei Hennes Liethmann.
  Das Kopieren der App bleibt verboten; beides steht ausdrücklich in `LICENSE`.

## Gestaltung (seit v5.177)
- **Symbole:** Linien-Symbole aus Lucide (ISC-Lizenz), eingebettet in `V3_ICONS`. Neue Knöpfe dürfen
  ein Emoji am Textanfang haben – `v3Decorate` ersetzt es über `V3_LEAD` durch das passende Symbol;
  neue Emojis dort eintragen (für Zeilen im Info-Panel in `V3_FEAT`). In `<option>`-Texten keine Emojis (dort sind keine Symbole möglich).
- **Schwerpunkte:** Symbol und Farbe je Kategorie in `V3_CAT` bzw. `--c-…` (CSS). Ein neuer
  Schwerpunkt braucht dort einen Eintrag.
- **Logo „Ball auf Kurs“ (seit v5.236, Wahl des Nutzers):** Fußball mit gelbem Kurspfeil, statt des TSV-Wappens. Quellen in `logo/`
  (welche Datei wofür: `logo/README.md`). In App-Symbol und Kopf immer ohne Flugzeug, weil es klein nicht erkennbar ist.
  Eine Änderung am Logo betrifft: beide `icon`-Links und `.club-logo` in `index.html`, `#startflug`, `pwa/icon-*.png`, `pwa/share-preview.png`.
  Auch auf der Fahne im Startfoto (`.hero-photo`, seit v5.241, Wahl des Nutzers: mit gelbem Pfeil). Das Foto ist sonst unverändert.
- **Startflug (`#startflug`, seit v5.236):** Beim Öffnen fliegt das Flugzeug einmal um den Ball (knapp 3 s, Tipp überspringt). Entfällt bei
  geteilten Plänen, laufendem Training, reduzierter Bewegung und beim Neuladen im selben Fenster (`sessionStorage`
  `trainingspilot:startflug`; Prüfwerkzeuge setzen den Wert vorab). Er darf den Weg zurück ins laufende Training nie verzögern.
- **Farben mit fester Rolle:** Orange nur für die Hauptaktion (einzige Ausnahme seit v5.247, Wahl des Nutzers: Rand und Abspielkreis am Knopf „Video“, nie ganz orange), Gelb für Auswahl/Hervorhebung,
  Grün für Flächen, Schwarz als Seitenhintergrund. Rundungen: 10 / 14 / 20 px und Pille.
- **Auf-/Zuklappen der Übungskarte (seit v5.233):** nur ein Pfeil ohne Text, oben im Kopf waagerecht mittig wie der Pfeil am Ende der Übung, ohne eigene Zeile
  (Wunsch des Nutzers). Bis 350 px Breite sitzt er etwas weiter rechts, weil „ABSCHLUSSSPIEL“ sonst anstößt.
- **Laufendes Training (seit v5.237):** Zeit links, „Weiter“ rechts, kein Uhrkreis: Die nächste Übung mit Bild muss ohne Scrollen sichtbar sein.
  Startfoto, Eingaben und gespeicherte Pläne sind so lange ausgeblendet (`.wrap:has(#result .tmv2)`). Der Signalhinweis steht nur bei der ersten Übung, Warnungen immer.
- **Trainingsende als Uhrzeit (seit v5.256, Wahl des Nutzers):** Oben im Training steht „Ende 18:10“ statt der Restzeit, damit ein späteres Ende nach „+5 Minuten“ auffällt.
- **„Wenn es nicht klappt“ (seit v5.256, Wahl des Nutzers):** eigener Satz je Übung (Feld `hilfe`) über leichter/schwerer, im Plan und im laufenden Training. Bisher `jung` und `mittel`;
  D- bis A-Jugend zeigen noch die allgemeine 💡-Blase, bis der Nutzer die ersten Sätze geprüft hat. Die Sätze sind nicht von Trainer*innen geprüft.
- **Signal im Training (v5.240, geändert v5.246, Entscheidung des Nutzers):** Nebelhorn (`tools/nebelhorn/README.md`). Zu unterscheiden sind „Handy nach dem Start
  in die Tasche stecken“ (Horn muss kommen) und „App schließen“ (Ruhe). Handy/Tablet (`SIGNAL_POCKET`): Tonspur aus dem Zeitplan (`refreshTrack`), sie läuft bei
  gesperrtem Bildschirm weiter und endet mit der App oder dem Training. Computer: keine Tonspur, beim Wegklicken sofort Ruhe (`silenceSignal`).
  Grenze: Sperren und „nur zum Home-Bildschirm wechseln“ kann eine Web-App nicht unterscheiden. Solange die App offen ist, bleibt der Bildschirm an (Wake Lock).
  Ein verpasster Wechsel steht ohne Ton da. Kurze Töne laufen über *einen* AudioContext (`sessionAudioCtx`), weil das iPhone einen neuen ohne Tipp stumm lässt.
  Die Spur ist unkomprimiertes WAV (`HORN_PCM`, seit v5.248), kein MP3: Mit der MP3-Spur aus v5.246 meldete der Nutzer am iPhone „Horn sofort, beim Sperren weg“
  (Ursache nicht eindeutig belegt). „Signal testen“ (nur Testumgebung) zeigt nach dem Entsperren, wie lange der Ton gesperrt weiterlief.
  Prüfung: `NODE_PATH=$(npm root -g) node tools/signalpruefung.mjs`.
- **Bildunterschriften (seit v5.237):** stehen als Text unter dem Übungsbild (`sceneWrapHtml`), in der Großansicht ebenso (seit v5.258).
- **Startfoto nicht beschneiden und nicht verzerren** (Wunsch des Nutzers, 26.12.2026).
- **Lesbarkeit:** Orange `--cone` ist `#C94814`, damit weiße Schrift darauf genug Kontrast hat (4,75:1); nicht wieder aufhellen. Text nicht unter 12,5 px.
- **Schrift:** Blockschrift (Anton) nur für „Trainingspilot“, sonst Work Sans in normaler Schreibung.

## Zurückgestellte Ideen (bewusst nicht umgesetzt, Stand v5.212)
Der aktuelle Stand reicht dem Nutzer. Nur auf ausdrücklichen Wunsch wieder aufgreifen.
- **Eigene Adresse statt `t7pn4kt6v7-commits.github.io`:** Die Adresse steht auch auf der WhatsApp-Vorschaukarte
  und wirkt für Erstnutzer wenig vertrauenswürdig. Wege: kostenlose GitHub-Organisation mit eigenem Namen
  (z. B. `trainingspilot.github.io`) oder gekaufte Domain (ca. 10–15 € im Jahr; der Verein hat keine eigene).
  Folgen: Die App zieht um, alte Links und Home-Bildschirm-Symbole müssen neu eingerichtet werden (an der alten
  Adresse Hinweis mit Weiterleitung vorsehen); `og:image`/`og:url` in `index.html` und `plan.html` anpassen.
  Stand Nov. 2026: Nutzer braucht weder eigene Adresse noch QR-Code zur App; der Link zur App wird über das Logo oben rechts (versteckter
  Teilen-Knopf, v5.217; bis v5.235 das Vereinswappen) weitergegeben.
- **Echter Kurzlink (`…/p/abc123`):** Geht nur mit einem kleinen Speicher/Server (z. B. kostenloses Konto bei
  Cloudflare). Abgelehnt, solange nichts Kosten oder Betriebsaufwand verursachen soll. Ohne Server bleibt der
  Plan im Link (rund 200 Zeichen, `encodeShareLink`).
- **Karte je Plan:** Datum/Dauer auf der Vorschaukarte gehen ohne Server nicht. Grob möglich wäre eine eigene
  Einstiegsseite je Altersklasse.
- **Kein Begleittext beim Teilen:** Mit Text zeigt WhatsApp unter der Karte den ganzen Link (v5.208 → v5.209
  zurückgenommen). Nicht wieder einbauen.
- **Erklärvideo, Vorgeschichte (Nov. 2026, inzwischen in der App, siehe Abläufe):** Mehrere Entwürfe gebaut, Qualität reichte dem
  Nutzer nicht für die App. Vorgaben: neutral (ohne Vereinsbezug), höchstens 3 Minuten, kostenlos, erst iPhone, dann
  Android; App-Einrichtung ausführlich (größte Hürde); DFB/NFV am Anfang nennen; Kapitel zum Überspringen.
  Erkenntnisse: Kostenlose KI-Stimmen (Piper, Chatterbox) klingen monoton oder nuscheln einzelne Wörter,
  Chatterbox hängt an kurze Sätze Kauderwelsch an. Zoom schneidet App-Ränder ab, Abdunkeln um das Tipp-Ziel
  wirkt besser. Aussichtsreichster Weg beim Wiederaufgreifen: Text von einem Menschen einsprechen lassen und das
  Bild an die Aufnahme anpassen. Kapitel-Seite (`video.html`, Sprungmarken, Direktlinks wie `#teilen`) war
  fertig und getestet, wurde wieder entfernt (Stand im Git-Verlauf, Commit 494637b).
  **Zweiter Anlauf, erneut zurückgestellt (30.11.2026):** Werkstatt `tools/video/` (Drehbuch, Aufnahme der echten App, Schnitt, Prüfung, Agent
  `video-produzent`) ist fertig und in `test`. Der Nutzer fand das Video weiterhin nicht gut. Einschätzung, warum:
  (1) Es liest die Oberfläche vor (zwölf Szenen „tippe hier“) und wirkt wie eine Bedienungsanleitung, es fehlt ein Moment, der neugierig macht
  (z. B. der fertige Plan in den ersten Sekunden); (2) die Stimme bleibt das schwächste Glied, kostenlose KI-Stimmen (Piper, Chatterbox, Thorsten-VITS)
  klingen monoton, und die Erkennungsrate sagt nichts über Klang – beurteilen kann das nur ein Mensch; (3) die Figur „Coach“ (SVG im Loriot-Stil,
  Sprechblasen) war Verpackung auf schwachem Grundgerüst und aus Code gezeichnet steif – eine Karikatur braucht eine Illustratorin; (4) drei Minuten
  mit Einrichtung zuerst sind für den ersten Eindruck zu lang. Wege beim Wiederaufgreifen: erst prüfen, wo neue Trainer*innen wirklich hängen bleiben
  (drei bis fünf Personen die App ohne Erklärung benutzen lassen); dann etwas Kleines und Echtes (30–60 s, mit dem Handy aufgenommen, von einem Menschen
  aus dem Verein gesprochen) oder eine Hilfe in der App selbst (Tipps beim ersten Start, Seite „So geht's“ mit Screenshots). Figur, Thorsten-Stimme und
  neues Layout liegen nur auf dem Branch `claude/trainingspilot-improvements-770bav` (nicht in `test`).
