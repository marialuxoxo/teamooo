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

Die Teamooo-Kuh liegt in [`maskottchen/`](maskottchen/), jeweils als SVG (skaliert ohne Qualitätsverlust) und als PNG mit transparentem Hintergrund (1024 px breit):

| Datei | Pose |
|---|---|
| `kuh` | Grundpose |
| `kuh-winkt` | winkt |
| `kuh-muuh-schild` | hält ein „Muuh!“-Schild |
| `kuh-augen-zu` | Augen zu, z. B. für „Feierabend“ oder den Dunkelmodus |
| `kuh-kopf` | nur der Kopf, für Logo und Profilbild |

Farben: Beige `#f6f0e6`, Apricot `#f59e3b`, Petrol `#2a7fa0`, Braun `#5b4433`.
Die Schrift auf dem Schild ist [Pacifico](https://fonts.google.com/specimen/Pacifico) – in der PNG-Datei ist sie schon eingebettet, für die SVG-Datei muss sie installiert sein.
