"""Schickt die Push-Nachricht über ntfy.sh aufs Handy.
Läuft im Workflow erst, nachdem die neue Ausgabe online ist."""

import json
import urllib.request

from quellen import NTFY_THEMA, SEITE

nachricht = json.load(open("push.json", encoding="utf-8"))
anfrage = urllib.request.Request(
    f"https://ntfy.sh/{NTFY_THEMA}",
    data=nachricht["text"].encode("utf-8"),
    method="POST",
    headers={
        "Title": nachricht["titel"].encode("ascii", "ignore").decode(),  # Titel nur ohne Umlaute
        "Click": SEITE,          # Antippen öffnet die Zeitung
        "Tags": "newspaper",     # kleines Zeitungs-Symbol
    },
)
urllib.request.urlopen(anfrage, timeout=20)
print("Push gesendet.")
