# Übungsbibliothek

Hier liegen alle Übungen des Trainingspiloten als Daten, eine Datei je Altersstufe:

| Datei | Altersstufe |
|---|---|
| `jung.json` | G-Jugend (U6/U7) |
| `mittel.json` | F- und E-Jugend (U8–U11). Kategorien, die hier fehlen, kommen aus `jung.json`. Zusätzlich ergänzt die App jede Kategorie um die G-Jugend-Übungen. |
| `alt.json` | D-Jugend (U12/U13) |
| `c.json`, `b.json`, `a.json` | C-, B- und A-Jugend |

Die App liest diese Dateien **nicht** direkt. Eine Kopie ist in `index.html` eingebettet, damit die App als einzelne Datei funktioniert (offline, per WhatsApp geteilt).

## Ablauf bei Änderungen

```bash
# 1. JSON-Datei bearbeiten
# 2. In index.html einbetten
node tools/exercises.mjs build
# 3. Prüfen (läuft auch automatisch bei jedem Push/Pull Request)
node tools/exercises.mjs check
# 4. Bilder ansehen (Überdeckungen, Beschriftungen, Nummern = Ablauf)
NODE_PATH=$(npm root -g) node tools/uebungsbilder.mjs <id>,<id>
# 5. JSON-Datei UND index.html committen
```

In Claude Code übernimmt das der Agent `uebungs-autor` (`.claude/agents/uebungs-autor.md`).

Wird `index.html` von Hand oder anderswo bearbeitet, darf der Block zwischen `EXERCISE_DATA_START` und `EXERCISE_DATA_END` nicht angefasst werden. Er wird bei jedem `build` überschrieben.

## Aufbau einer Übung

```json
{
  "id": "dribbel-zoo",
  "title": "Dribbel-Zoo",
  "goal": "Ziel: Ballkontrolle, jedes Kind mit eigenem Ball in Bewegung",
  "desc": "Ablauf in ganzen Sätzen …",
  "coachTip": "Ein konkreter Tipp für die Trainer*in.",
  "materials": "{k} Bälle · {min(6, ceil(k/3))} Hütchen",
  "dims": "{fieldDims(10, 0.5, k)}",
  "diagram": {
    "fn": "diagramScatter",
    "args": ["=min(k, 16)", { "withBall": true, "cones": "=min(6, ceil(k/3))", "caption": "Freies Dribbeln zwischen Hütchen" }]
  }
}
```

| Feld | Bedeutung |
|---|---|
| `id` | Eindeutig je Altersstufe, nur `a-z`, `0-9`, `-`. Bleibt dauerhaft gleich. |
| `title` | Eindeutig je Kategorie. **Nicht umbenennen**, denn Bewertungen (👍/👎) und der Wiederholungsschutz hängen am Titel. |
| `goal` | Beginnt mit `Ziel: `. |
| `desc`, `coachTip` | Freitext. |
| `materials` | Textvorlage. Mehrere Gegenstände mit ` · ` trennen und jeden mit einer Menge beginnen, damit die Materialübersicht sie zusammenfassen kann. |
| `dims` | Textvorlage für Feldgröße oder Stationen. |
| `diagram` | Skizze, siehe unten. |
| `custom` | Optional `true`: Übung wurde von einer Trainer*in vorgeschlagen (Badge 👥). |
| `sources` | Internetseiten, von denen die Idee stammt (höchstens 5 https-Adressen). Die App zeigt am Ende der Übung den Namen, z. B. „DFB, für uns angepasst“ (Namen in `SOURCE_NAMES`, `index.html`). |
| `quelle` | Pflicht, wenn `sources` fehlt: `Eigene Übung`, `Bekanntes Kinderspiel`, `Aus dem Trainerteam`, `DFB` oder `NFV`. Verband nur eintragen, wenn die Herkunft belegt ist. |
| `halle` | Optional `true`: Übung funktioniert in der Sporthalle (kompaktes Feld, keine Flanken, langen oder hohen Bälle, kein Großfeld). Bei „Halle“ nimmt die App nur solche Übungen. |
| `minKinder` | Optional, ganze Zahl von 5 bis 14: So viele Kinder braucht die Übung, damit sie gut funktioniert (alle Rollen besetzt, Spiel mindestens 3 gegen 3, wo es ein Teamspiel ist). Bei weniger Kindern bietet die App sie nicht an, und „Anpassen“ tauscht sie im selben Thema. Fehlt das Feld, geht sie ab 4 Kindern. |
| `nurHalle` | Optional `true` (nur zusammen mit `halle`): Übung braucht Hallenwand oder Langbank, und der Text nennt keinen brauchbaren Ersatz für draußen. Auf dem Platz bietet die App sie nicht an. |
| `aufbau`, `ablauf`, `regeln` | Gegliederter Text (seit v5.182, Listen kurzer Sätze). `ablauf` sind die nummerierten Schritte, die Nummern müssen zu den Schritten im Bild passen. Mit `ablauf` entfällt `desc`. Nur `<b>…</b>` als Auszeichnung (z. B. für Rollen **A**, **V**). Keine Feldgrößen hineinschreiben, die stehen schon in `dims`. |
| `hilfe` | „Wenn es nicht klappt“: Frage mit dem typischen Problem, dann eine Lösung, die sofort geht (höchstens etwa 130 Zeichen). Nicht `leichter` wiederholen. Fehlt das Feld (noch D- bis A-Jugend), zeigt die App die allgemeine 💡-Hilfe. |
| `leichter`, `schwerer` | Je ein Satz, wie die Übung leichter bzw. schwerer wird. |

### Formeln

In Textvorlagen steht eine Formel in `{…}`. In Skizzen-Argumenten ist jeder String, der mit `=` beginnt, eine Formel. Alles andere wird wörtlich übernommen. `k` ist die Zahl der Kinder.

Erlaubt sind Zahlen, `'Text'`, `k`, `+ - * / %`, Vergleiche (`=== !== > < >= <=`), `a ? b : c`, Klammern, `.a`/`.b` (z. B. `teamSplit(k).a`) und diese Funktionen:

| Funktion | Ergebnis |
|---|---|
| `ceil`, `floor`, `round`, `min`, `max`, `abs`, `clamp(v, min, max)` | Rechnen |
| `parallelFields(k, kinderProFeld)` | Anzahl paralleler Felder (berücksichtigt die Trainerzahl) |
| `stationCount(k)` | Anzahl Stationen (1–4) |
| `stationLabel(n)`, `fieldLabel(n)` | „3 Stationen“, „2 Felder“ |
| `fieldDims(minSeite, proKind, k)`, `fieldWidthMeters(…)` | „ca. 18 × 13 m“ bzw. Meter |
| `pylonCountForBoundary(breite)` | Pilonen für die Feldmarkierung |
| `teamSplit(k)` | `{ a, b }` Teamgrößen |

Beliebiger JavaScript-Code ist bewusst nicht möglich.

### Skizzen

**Seit v5.182 (empfohlen): eigenes Bild in 3D-Perspektive** mit `{ "scene": { … } }`. Koordinaten in Metern, `x` = Länge (Spielrichtung links → rechts), `y` = Tiefe (vorne → hinten):

```json
{ "scene": { "w": 15, "l": 8, "caption": "A = Angreifer*in · V = Verteidiger*in",
  "lines": [{ "x1": 5, "y1": 8, "x2": 5, "y2": 0, "dash": true, "label": "1 Punkt" }],
  "zones": [{ "x": 0, "y": 0, "w": 3, "h": 8, "label": "ZONE" }],
  "items": [{ "t": "p", "x": 1, "y": 4, "team": "b", "label": "A" }, { "t": "ball", "x": 1.6, "y": 3.8 },
            { "t": "cone", "x": 5, "y": 0 }, { "t": "goal", "x": 15, "y": 4, "dir": "w" }],
  "moves": [{ "t": "dribble", "from": [1.8, 3.8], "to": [8, 2], "step": 1 }] } }
```

Figuren `p` (`team`: `b` blau, `r` rot, `y` Torhüter*in, `t` Trainer*in, `w` neutral; optional `label`, `say` = Sprechblase, `step`, `arms`, `tail`), `cone` (`tall`, `fallen`, `color`), `ball` (`z` = Höhe), `goal` (`dir` = Richtung der Öffnung `n`/`s`/`e`/`w`, optional `w`/`h`/`d` in Metern für Kleinfeldtore), `ladder` (`len`), `hoop` (Reifen, `r`), `bench` (Bank, `len`), `pole` (Stange von `x`/`y` bis `x2`/`y2`, Höhe `z`). Hütchen können eine Zahl tragen (`label`) oder ein Turm sein (`tower`). Wege `moves`: `pass` (gerade), `dribble` (Wellenlinie), `run` (gestrichelt, ohne Ball); optional `step` (gelbe Nummer), `at` (Position der Nummer 0–1), `bend`, `arc` (Flugbahn). Weitere Optionen: `noField`, `objScale`, `margin`, `frei` (`true` = Kinder ohne eigenen Pfeil laufen in der bewegten Großansicht frei durchs Feld, mit Ball, wenn einer bei ihnen liegt; für Fangspiele und freies Dribbeln).

Die Großansicht spielt die Übung aus diesen Angaben ab: Schritte in der Reihenfolge ihrer Nummern, Wege desselben Schritts gleichzeitig, außer ein Weg beginnt dort, wo ein anderer endet. Deshalb Wege genau dort beginnen lassen, wo Kind oder Ball gerade steht. Führt ein `run` oder `dribble` über Hütchen, läuft er im Slalom darum herum. Wichtig beim Zeichnen: Figuren vorne verdecken Dinge dahinter – Trainer*innen an den hinteren Rand stellen.

Ältere Übungen nutzen noch die Standard-Bausteine: `"fn"` ist einer der Standard-Bausteine `diagramScatter`, `diagramCircle`, `diagramStations`, `diagramGame` oder `diagramParcours`. Die Optionen stehen bei der jeweiligen Funktion in `index.html`. Frei gezeichnete Skizzen (`{ "custom": "<id>" }`) liegen als Code in `CUSTOM_DIAGRAMS` in `index.html`. Sie sind Einzelfälle, neue Übungen nutzen die Standard-Bausteine.

### Film: was nach „Ablauf ansehen“ zu sehen ist (`scene.film`, seit v5.258, Pflicht)

Ein kurzes Drehbuch in einer Zeile, geschrieben nach dem Text in `ablauf`, nicht nach den Pfeilen. `check` prüft, dass jeder Schritt vorkommt,
alle Namen bekannt sind, der Ball dort ist, wo er gebraucht wird, und der Film 3 bis 25 Sekunden dauert.

`1: A>B; 2: A~8,3#sprint|V~7,4; B>A; 3: A!g1|TW\14,4` bedeutet: 1. A passt zu B. 2. A sprintet nach 8,3, V läuft mit, B passt zu A. 3. A schießt aufs Tor, TW hechtet.

- `;` trennt Takte nacheinander, `|` läuft gleichzeitig im selben Takt. `N:` am Anfang eines Takts = Schritt N im Text wird hervorgehoben (gilt weiter bis zur nächsten Nummer).
- **Personen:** ihr `label`, wenn es nur einmal vorkommt, sonst Team und Nummer in der Reihenfolge der `items` (`b1`, `r2`, `w1`, `y1`, `t1`). Mehrere: `A&b2&b3`, alle Kinder: `alle`.
- **Orte:** `x,y` in Metern, `oN` Ball, `hN` Hütchen, `gN` Tor (Reihenfolge der `items`) oder eine Person. Umwege mit `/`: `A~4,2/8,2`.
- **Ball:** `A>B` Pass, `A^B` hoher Ball, `A!g1` Schuss, `A@B` Wurf (`#fuss` = landet am Fuß), `A_B` Rollen, `A*B` Kopfball, `A?o2` holt den Ball (`#hand` = in die Hand), `V<A` nimmt den Ball ab, `o1>B` Ball prallt ohne Kind weiter (Wand, Bank).
- **Wege:** `A~` laufen, `A+` dribbeln, `A-` gehen, `A%` Seitschritte, `A=` laufen mit Ball in der Hand. Anhängen: `#sprint #langsam #huepf #knie #kriech #balance`.
- **Sonst:** `TW\x,y` Hechtsprung, `A"Text"` Zuruf, `A#sohle` Bewegung am Ort (`sohle`, `jubel`, `bueck`, `hampel`, `hocke`, `sitz`, `balance`, `steh`, wahlweise mit Dauer `#jubel2`), `w1.5` Pause.
- Läuft jemand in einen Pass, zuerst den Lauf und dann den Pass nennen (`B~9,3|A>B`), dann kommen beide gleichzeitig an.
- Wer nicht genannt ist, steht, bewegt sich bei `"frei": true` frei im Feld und verschiebt in Spielen mit zwei Teams mit dem Ball.

Ansehen: `NODE_PATH=$(npm root -g) node tools/uebungsbilder.mjs <id> --film` zeigt Bild, Film in sechs Bildern und Text nebeneinander.

### Gesprochene Erklärung (`scene.ton`, seit v5.260, Versuch mit drei Übungen)

`"ton": { "datei": "video/ton/<stufe>-<id>.mp3", "marken": [[5.5, 1, 0], [6.6, 1, 0.3], …] }` – beim Abspielen spricht eine Stimme, und der Film folgt dem Ton.
Jede Marke heißt: bei Sekunde 5,5 im Ton steht der Film in Schritt 1 ganz am Anfang (0 = Anfang, 1 = Ende des Schritts). Dazwischen läuft er gleichmäßig,
bei zwei Marken mit derselben Filmstelle wartet er, bis weitergesprochen wird. Nach der Erklärung läuft der Film ohne Ton weiter, im laufenden Training bleibt er immer stumm.

- Der Text beschreibt in einfachen Sätzen, wer wann was macht und wohin, nicht nur den Wortlaut von `ablauf`. Zuerst die Ausgangslage, am Ende der häufigste Fehler.
- Ändert sich `ablauf` oder `film`, müssen Sprechtext und Marken mitgeändert werden. `check` prüft nur Datei und Reihenfolge.
- Stimme, Texte und Anleitung: `tools/figuren/ton/README.md`. Die Dateien liegen in `video/ton/`, weil `pages.yml` diesen Ordner mitveröffentlicht.
