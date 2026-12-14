# Täglicher Ablauf (für Claude)

Ordner: `C:\Users\fawos\Tools\shorts`. Alles kostenlos und lokal: Kokoro (Stimmen), Blender (Bild), Kevin-MacLeod-Musik, Kenney-Geräusche.

1. `FORMAT.md` und `verlauf.json` lesen. Neue Idee ausdenken, die sich klar von allen bisherigen unterscheidet
   (andere verrückte Regel, andere Orte, andere Figuren). Stil wie YouTube @Gneef: starker Haken im ersten Satz,
   kleiner Held, Wendung, Pointe am Ende.
2. Ordner `videos\<JJJJ-MM-TT>_<kurzname>\` anlegen, `story.json` schreiben.
3. Vorschau: `powershell -File machen.ps1 videos\<id> -Vorschau` (ca. 2 min). `vorschau.png` ansehen:
   Figuren im Bild? Kamera sinnvoll? Nichts verdeckt? Falls nötig story.json (shot/pos/size) anpassen und wiederholen.
4. Ganzes Video: `powershell -File machen.ps1 videos\<id>` im Hintergrund (ca. 1 h). Fortschritt steht in `log.txt`.
5. `kontrolle.png` ansehen (Untertitel, Bilder). `video.mp4` und `beschreibung.txt` sind das Ergebnis.
6. Eintrag in `verlauf.json` ergänzen: `{"datum", "id", "titel", "regel", "orte", "hochgeladen"}`.
7. Hochladen über Buffer (YouTube "Hans peter" + TikTok "editor_73902"): Titel = `title`,
   Text = Inhalt von `beschreibung.txt` (die Musik-Namensnennung MUSS drin bleiben).
   Solange der Nutzer nicht ausdrücklich „ohne Nachfrage hochladen“ freigegeben hat: Video schicken und auf OK warten.
