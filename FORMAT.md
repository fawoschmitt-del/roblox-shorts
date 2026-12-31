# Geschichten-Format (story.json)

Jedes Video ist ein Ordner `videos/<id>/` mit einer `story.json`. Daraus macht `machen.ps1` das fertige Video.
Sprache der Texte: Englisch (Kanal ist englisch). Länge: über 1 Minute, siehe unten.
Szene-Felder: `size` überschreibt Größen in dieser Szene (`{"chad": 0.35, "crowd": 0.35}`), z. B. wenn jemand in einer früheren Szene geschrumpft ist (Zustände gelten nur innerhalb einer Szene).

```json
{
  "id": "2026-12-14_kurzname",
  "title": "Every Lie Makes You Taller",
  "description": "Kurze Beschreibung fürs Hochladen.",
  "hook": "HE LIED ONCE",
  "hashtags": ["#roblox", "#robloxstory", "#robloxanimation", "#funny", "#trend", "#shorts"],
  "narrator": {"voice": "am_puck", "speed": 1.15},
  "cast": {
    "inch": {"name": "Inch", "voice": "af_bella", "speed": 1.15, "pitch": 1.15,
             "look": {"skin": "yellow", "shirt": "red", "pants": "grey", "shoes": "white",
                      "hair": "teal", "style": "messy", "scale": 0.5, "head": 1.2, "face": "flat",
                      "extras": ["hood"], "hold": null}},
    "mayor": {"name": "Mayor", "voice": "am_onyx", "speed": 1.1,
              "look": {"skin": "tan", "shirt": "purple", "pants": "darkpurple", "hair": "black",
                       "style": "tophat", "scale": 1.0, "extras": ["sash"]}}
  },
  "scenes": [
    {"place": "strasse", "time": "tag", "mood": "froh", "cast": ["inch", "mayor"], "extras": 4,
     "pos": {"mayor": "back"},
     "beats": [
       {"say": "narrator", "text": "In this town, every lie makes you taller!", "shot": "wide"},
       {"say": "mayor", "text": "The dam is perfectly safe!", "shot": "low:mayor",
        "act": {"mayor": "wave", "crowd": "cheer"}, "then": {"mayor": "grow"}, "sfx": []}
     ]}
  ]
}
```

## Felder
- **say**: `narrator` oder ein Schlüssel aus `cast`. Spricht eine Figur, bewegt sich ihr Mund automatisch, alle anderen schauen sie an.
- **shot** (Kamera): `wide` (alle), `two:a,b`, `medium:a` (ganze Figur), `close:a` (Gesicht), `low:a` (von unten, wirkt groß), `top` (von oben), `ots:a,b` (über die Schulter von b auf a, gut für Gespräche). Den genauen Winkel sucht `engine/film.py` selbst, so dass alle Gesichter frei sind. Ohne Angabe: spricht eine Figur → `close`, sonst `wide`. Abwechseln! Jeder Beat ist ein eigener Schnitt.
- **Dinge sichtbar machen:** Was im Text vorkommt (Kuh, Pizza, Leiter, Hai, Drachen ...), wird automatisch neben die Bühne gestellt. Beim ersten Nennen zeigt die Kamera zuerst das Ding und danach die Reaktion. Bis zu 4 Dinge pro Szene. Von Figuren gehaltene Dinge (`hold`) und Vergleiche ("like a statue") zählen nicht. Selbst festlegen geht mit `"props": ["cow", "kite"]` an der Szene oder mit `"shot": "see:cow"` am Beat. Die erlaubten Namen stehen in `engine/dinge.py` unter `DINGE`. `cloud/pruefen.py` zeigt pro Szene, was erkannt wurde.
- **act**: Aktionen während des Satzes. `crowd` = alle Statisten.
- **then**: Aktionen direkt nach dem Satz (mit kurzer Pause, gut für Pointen: Lügner wächst, alle erschrecken).
- **hold**: zusätzliche Pause in Sekunden nach dem Beat.
- **sfx**: Geräusche am Beat-Anfang: `pop grow shrink boing hit crash glass ding click whoosh magic error bell coin drop creak laser zap door`. `grow`, `shrink`, `jump`, `fall` machen ihr Geräusch automatisch.

## Wann und mit wem: `aktion:ziel@wann`
- `@wort` = genau bei diesem Wort des Satzes (klein, ohne Satzzeichen), `@now#2` = beim zweiten „now“, `@1.2` = Sekunden nach Satzbeginn. Ohne Angabe: ab Satzbeginn. Mehrere nacheinander: `"max": "shrug laugh@inside"`.
- `:ziel` = eine andere Figur der Szene: `point:max@you`, `push:max`, `tap:max`, `hug:nina`, `give:max`, `put:max`, `to:max`.
- **hand** (Ding in der Hand): `"hand": {"mom": "coat@coats"}`, loslassen mit `"@good"` oder `""`. **auf** (fällt auf den Kopf oder den Eisblock): `"auf": {"max": "bird@pigeon"}`. Erlaubt ist jedes Ding aus `DINGE`. Beides gilt bis Szenenende.
- **Regel: Was gesagt wird, sieht man beim gleichen Wort.** Pro Satz 1–2 Aktionen, jede Szene mindestens eine Berührung oder ein Ding in der Hand, erstes Bild mitten in der Bewegung.

## Aktionen
Kurz (nur während des Beats): `idle talk jump cheer panic shock sad angry point wave look_up laugh dance think eat cry scared spin nod shake shrug hips crossed clap brag carry`
Gehen: `enter` (kommt herein), `exit`, `to:figur`, `back`, `away`. Anfassen: `push tap hug give put point` (mit Ziel)
Bleibend (gelten bis Szenenende): `grow` (+Beine), `shrink`, `walk` / `run` (läuft nach vorne), `fall` (liegt), `hide`, `show`, `turn` (dreht sich um), `big` (Figur x1.6), `small` (x0.6)

## Orte (`place`)
`strasse` (Stadtstraße), `park`, `klasse` (Klassenzimmer), `flur` (Schulflur mit Spinden), `zimmer` (Wohnzimmer), `kueche`, `court` (Basketballplatz), `strand`, `laden` (Supermarkt)
`time`: `tag`, `abend`, `nacht`. `mood` (Musik): `froh frech spannung ruhig chaos`.
`pos`: `front` (Standard), `back` (hinten, für Riesen), `left`, `right`.

## Aussehen (`look`)
- **Grün trägt nur Max. In einer Szene haben nie zwei Figuren die gleiche Hemdfarbe** (`cloud/pruefen.py` prüft das). Mama ist lila.
- Farben: Hex (`"e8323c"`) oder Name: `yellow white black red blue green pink purple orange grey brown teal gold tan darkpurple beige navy`; Haut: `yellow light tan brown dark`.
- **style** (Haare/Kopf): `messy slab bun cap long tophat bald crown`
- **extras**: `hood glasses sash cape apron mustache crown`
- **hold** (in der Hand): `broccoli ball phone book cake icecream trophy gift wand`
- **scale**: Größe (Kind 0.5–0.7, Erwachsener 1.0), **head**: Kopfgröße, **face**: `smile` oder `flat`

## Stimmen (Kokoro)
Erzähler fest: `am_puck`, speed 1.15 (Pausen zwischen Sätzen macht stimmen.py).
Männer: `am_michael am_fenrir am_eric am_liam am_onyx am_echo bm_george bm_lewis`
Frauen: `af_heart af_bella af_nicole af_sarah af_sky bf_emma bf_isabella`
Kinder: Frauenstimme mit `"pitch": 1.15`–`1.25` (höher und schneller).

## Feste Hauptperson (Pflicht)
Hauptperson ist immer **Max** (Profilbild-Figur): Schlüssel `max`, Aussehen genau wie in den Dateien in `vorrat/` (gelb, grüner Hoodie, braune Stachelhaare; nur `hold` darf wechseln).
`"narrator": {"voice": "am_puck", "speed": 1.15, "held": "max"}`: Max und der Erzähler haben dieselbe Stimme. Auf GitHub spricht ihn Chatterbox (`cloud/max_stimme.py`, höher und ruhiger gemacht, jeder Satz mit Whisper geprüft); `am_puck` ist nur der Ersatz, falls das nicht klappt. Andere Figuren: Kokoro. Der Erzähler ist Max, also Ich-Form. Max ist in jeder Szene dabei.
Erster Satz: `"say": "max"` (oder `narrator`, falls Max gerade stumm oder eingefroren ist). Keine andere Figur heißt Max, hat grünen Hoodie mit braunen Stachelhaaren oder die Stimme `am_puck`.

## Aufhänger und Startzustand
- **hook** (Pflicht, höchstens 26 Zeichen): steht oben im gelben Kasten, solange der erste Satz läuft, z. B. `"THIS BALL IS JAKE"`.
- **start** an der Szene: Zustand schon ab dem ersten Bild, z. B. `"start": {"jake": "ball"}` oder `"start": {"max": "fly", "crowd": "sleep"}`.
- **size** ist die Größe zu Beginn der Szene.

## Sichtbare Gags (engine/effekte.py)
Nicht nur erzählen, sondern ZEIGEN. Alle bleiben bis Szenenende oder bis zur Gegenaktion:
`fly`/`land` (schwebt, jedes `fly` etwa 1 m höher), `sleep`/`wake` (kippt um, Zzz, Schnarchblase), `freeze`/`melt` (Eisblock), `ball`/`unball` (Basketball mit Gesicht),
`baby`/`unbaby` (klein, Schnuller, Lätzchen, Windel), `old`/`young` (Bart, graue Haare, Stock), `mute`/`unmute` (Stumm-Zeichen und Klebeband), `ghost`/`unghost` (nur noch die Schuhe sichtbar), `confetti` (platzt in Konfetti, `show` holt zurück).
Kurz: `slip` (rutscht aus, Sterne), `snore`, `wobble`, `flap` (rudert mit den Armen), `facepalm`. Mehrere zugleich: `"max": "run panic"`.
Automatisch: Schweißtropfen bei `panic`/`scared`, Dampf bei `angry`, Tränen bei `cry`, Schritte bei `enter`/`exit`/`to`, Eissplitter bei `melt`, Ausrufezeichen bei `shock`, Wackelkamera bei `crash`/`hit`.

## Gute Geschichten
- **Erstes Bild = der Gag läuft schon.** Erster Satz höchstens 12 Wörter und von Max, z. B. „This basketball is my friend Jake.“ Die Regel kommt erst im zweiten Satz.
- Danach alle 2 Sätze ein Witz: Übertreibung mit genauer Zahl („eleven minutes“), trockene Antwort, falsche Logik. Die Figur meint alles ernst.
- Dreimal steigern, jede Szene muss verrückter sein als die davor.
- **Letzter Satz = Pointe**, die der Titel nicht verrät: Die Regel trifft jemand Unerwarteten, oder ein früherer Witz kommt zurück. Keine Moral, kein „Would you survive ...“. Die Frage an die Zuschauer steht in `description`.
- Nicht immer größer/kleiner. Ein Effekt soll frühestens nach 5 Videos wiederkommen.
- 23–27 Beats, 165–230 Wörter, 4 Szenen, höchstens 22 Wörter pro Satz. `stimmen.py` verlängert die Pausen, falls das Video unter 64 Sekunden bleibt, und bricht unter 61 Sekunden ab.
- `python cloud/pruefen.py` muss bei jeder Datei OK zeigen.
