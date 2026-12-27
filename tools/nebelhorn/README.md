# Nebelhorn (Signalton im Training)

`nebelhorn.mp3` ist der Ton am Ende jeder Übung. Er steckt als Base64 in `index.html` (`HORN_MP3`), damit er ohne Netz sofort da ist.

- **Austauschen** (höchstens 6 s): `ffmpeg -i neu.wav -ac 1 -ar 24000 -c:a libmp3lame -b:a 32k tools/nebelhorn/nebelhorn.mp3` und
  `ffmpeg -i neu.wav -ac 1 -ar 8000 -af alimiter=limit=0.98 -c:a pcm_u8 -f u8 tools/nebelhorn/nebelhorn-8k.u8`, dann `node tools/nebelhorn/einbetten.mjs`.
- **Zwei Fassungen:** MP3 für die offene App am Computer, unkomprimiert (`HORN_PCM`) für die Tonspur auf dem Handy (`buildSignalTrack`).
- **Rechte:** nur eigene Aufnahmen oder CC0. Kein Ton aus einem Stadion oder einer Fernsehübertragung.
- **Aktuell (Wahl des Nutzers, 26.12.2026):** „Cruise Ship Horn, 3x“ von Kinoton, Freesound 352374, CC0 (Kreuzfahrtschiff im Hamburger Hafen),
  gekürzt und für Handylautsprecher angehoben. Künstlich erzeugte Hörner hat er abgelehnt („klingen alle nicht nach Nebelhorn“).
  Bezogen über den Datensatz [FSD50K](https://huggingface.co/datasets/Fhrozen/FSD50k), dort steht auch die Lizenz je Aufnahme.
