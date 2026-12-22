# Teamooo 🐄

Ein kleines Team-Cockpit für Personal- und Projektverwaltung – mit einer HR-Kuh als Maskottchen.

## Funktionen

- **Übersicht** mit persönlicher Begrüßung, „Meine Aufgaben“, Ankündigungen, Geburtstagen und Teamkalender
- **Urlaub & Abwesenheiten** mit Feiertagen je Bundesland, Urlaubskonto und Freigabe durch Vorgesetzte
- **Zeiterfassung** mit Wochenansicht, optionaler Stempeluhr und Monatsexport (CSV)
- **Projekte** mit Budget und gebuchten Stunden
- **Dateien** als gemeinsame Ablage, verknüpft mit Tickets
- **Tickets & Freigaben**: Dateien zur Freigabe schicken, kommentieren, „Änderungen nötig“, neue Version, freigeben
- **Benachrichtigungen** über die Glocke
- **Team**: Mitarbeiterprofile, Personalunterlagen und Organigramm („Wen frage ich wegen …?“)
- Heller und dunkler Modus

## Technik

Die ganze App steckt in einer einzigen Datei: `index.html` (HTML, CSS und JavaScript, ohne Build-Schritt).

Sie läuft als Artefakt auf claude.ai und nutzt dessen Schnittstellen über `window.claude.use(...)`:

- `db` – gemeinsame Daten
- `user` – Anmeldung und Namen
- `assets` – Datei-Uploads
- `downloads` – CSV-Export

Öffnet man `index.html` direkt im Browser, erscheint die Oberfläche. Speichern, Anmelden und Hochladen funktionieren dort aber nicht.

## Maskottchen

Die Teamooo-Kuh ist ein 3D-Modell aus [Blender](https://www.blender.org/). Die Bilder liegen in [`maskottchen/`](maskottchen/), als PNG mit transparentem Hintergrund (1024 px breit):

| Datei | Inhalt |
|---|---|
| `kuh.png` | Grundpose |
| `kuh-winkt.png` | winkt |
| `kuh-augen-zu.png` | Augen zu, z. B. für „Feierabend“ |
| `kuh-kopf.png` | nur der Kopf, für Logo und Profilbild |
| `kuh-animation.mp4` / `.gif` / `.webm` | 2 Sekunden in Schleife: hüpft, wackelt mit den Ohren, winkt, blinzelt (die WebM-Datei hat einen transparenten Hintergrund) |

Die App nutzt verkleinerte Fassungen aus [`img/`](img/).

Farben: Beige `#f6f0e6`, Apricot `#f59e3b`, Petrol `#2a7fa0`, Braun `#5b4433`.

### Neu rendern

`maskottchen/kuh_blender.py` baut die Kuh und rendert sie mit Cycles. Es läuft mit Blender oder mit dem Python-Paket `bpy`:

```bash
python kuh_blender.py -- ausgabe.png still 128 1024 1
```

Die Werte sind: Ausgabedatei, Pose (`still`, `wave`, `blink` oder `anim`), Samples, Breite in Pixeln und bei `anim` das Einzelbild (1–48).
