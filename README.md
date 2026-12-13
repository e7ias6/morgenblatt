# Elias' Morgenblatt

Eine persönliche Zeitung fürs Handy. Jeden Morgen sammelt ein Python-Skript
Meldungen aus festen Nachrichtenquellen (Raumfahrt, KI, Börse, Welt) und baut
daraus eine Zeitungsseite mit Archiv.

- `quellen.py` – welche Quellen, welche Personen „im Blick“, welche Kurse
- `morgenblatt.py` – das Skript: abrufen → auslesen → sortieren → Seite bauen
- `vorlage_start.html`, `vorlage_artikel.html`, `vorlage_archiv.html`, `stil.css` – das Layout
- `test/fake.py` – Test ohne Internet mit Beispiel-Feeds
- `.github/workflows/morgenblatt.yml` – startet das Skript jeden Morgen automatisch
- `docs/` – die fertigen Ausgaben (werden über GitHub Pages angezeigt)

Entstanden nach dem openHPI-Kurs „Python – schnell und intensiv“ (12/2026).
Nur Python-Standardbibliothek.
