# Gesprochene Erklärung zu den Übungsfilmen

Versuch seit v5.260 mit drei Übungen. Alles läuft kostenlos auf dem eigenen Rechner, Zwischendateien liegen in `/tmp/ton`.

1. Modelle laden: `Qwen/Qwen3-TTS-12Hz-1.7B-Base` nach `/tmp/qbase`, `Systran/faster-whisper-small` nach `/tmp/whisper` (`HF_HUB_DISABLE_XET=1 hf download …`),
   dazu `pip install qwen-tts soundfile faster-whisper`. Stimmvorlage ist Stimme A des Erklärvideos: `erklaervideo/entwurf-2/werkstatt/k3_t1.wav` in den Projektdateien, nach `/tmp/ton/` kopieren.
2. `python sprechen.py 11 [<stufe>-<id> …]` spricht jeden Text zweimal (rund 3 bis 5 Minuten je Übung, ohne Grafikkarte). Die Texte stehen im Skript.
3. `python straffen.py <anfang des Namens>` kürzt Pausen und schreibt zu jedem Wort die Zeit. Dabei prüfen, ob jedes Wort richtig erkannt wurde, und die bessere Fassung nehmen.
4. In `marken.json` zu jeder Übung `[Datei, [[Sekunde im Ton, Sekunde im Film], …]]` eintragen. Filmzeiten so wählen, dass beim Warten niemand mitten im Lauf stehen bleibt.
   `python marken.py` rechnet sie in Schritt und Anteil um, schreibt `video/ton/*.mp3` und `scene.ton`. Danach `exercises.mjs build` und `check`.
5. Ansehen und anhören, auf dem Handy auch Anhalten, Schritt antippen und Schließen.
