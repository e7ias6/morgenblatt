"""Elias' Morgenblatt – baut jeden Morgen eine Zeitungsseite aus Nachrichtenquellen.

Ablauf (wie ein Rezept, von oben nach unten):
1. Für jede Quelle den RSS-Feed abrufen (try/except, falls eine Quelle ausfällt)
2. Meldungen auslesen: Titel, Link, Kurztext, Datum, evtl. Bild
3. Nur Meldungen der letzten 36 Stunden behalten, doppelte entfernen
4. Wetter und Kurse holen
5. Zeitungsseite als HTML bauen und im Ordner docs/ speichern (+ Archiv)

Nur Python-Standardbibliothek, keine Zusatzpakete.
"""

import html
import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from quellen import IM_BLICK, KURSE, ORT, QUELLEN

BERLIN = ZoneInfo("Europe/Berlin")
ORDNER = Path(__file__).parent / "docs"
MAX_ALTER = timedelta(hours=36)
NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "media": "http://search.yahoo.com/mrss/",
}
WOCHENTAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli",
          "August", "September", "Oktober", "November", "Dezember"]


# ---------- 1. Abrufen ----------

def abrufen(url):
    """Lädt eine Adresse und gibt den Inhalt als Bytes zurück."""
    anfrage = urllib.request.Request(url, headers={"User-Agent": "Morgenblatt/1.0"})
    with urllib.request.urlopen(anfrage, timeout=20) as antwort:
        return antwort.read()


# ---------- 2. Auslesen ----------

def kurztext(roh, laenge=220):
    """Entfernt HTML-Tags und kürzt den Text auf ganze Wörter."""
    text = html.unescape(re.sub(r"<[^>]+>", " ", roh or ""))
    text = " ".join(text.split())
    if len(text) <= laenge:
        return text
    return text[:laenge].rsplit(" ", 1)[0] + " …"


def datum_lesen(text):
    """Versteht beide Datumsformate (RSS und Atom). Gibt None zurück, wenn es nicht klappt."""
    if not text:
        return None
    try:
        return parsedate_to_datetime(text)
    except (TypeError, ValueError):
        pass
    try:
        return datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    except ValueError:
        return None


def bild_finden(eintrag):
    """Sucht ein Vorschaubild im Feed-Eintrag (media:content, media:thumbnail, enclosure)."""
    for pfad in ("media:content", "media:thumbnail", "media:group/media:content"):
        knoten = eintrag.find(pfad, NS)
        if knoten is not None and knoten.get("url"):
            return knoten.get("url")
    huelle = eintrag.find("enclosure")
    if huelle is not None and "image" in (huelle.get("type") or ""):
        return huelle.get("url")
    return None


def meldungen_lesen(xml_bytes, quelle, rubrik):
    """Macht aus einem RSS- oder Atom-Feed eine Liste von Meldungen (Dictionaries)."""
    wurzel = ET.fromstring(xml_bytes)
    meldungen = []
    eintraege = wurzel.findall(".//item") or wurzel.findall(".//atom:entry", NS)
    for e in eintraege:
        titel = e.findtext("title") or e.findtext("atom:title", namespaces=NS) or ""
        link = e.findtext("link") or ""
        if not link:
            link_knoten = e.find("atom:link", NS)
            link = link_knoten.get("href") if link_knoten is not None else ""
        text = (e.findtext("description") or e.findtext("atom:summary", namespaces=NS)
                or e.findtext("atom:content", namespaces=NS) or "")
        datum = datum_lesen(e.findtext("pubDate") or e.findtext("atom:updated", namespaces=NS)
                            or e.findtext("atom:published", namespaces=NS))
        meldungen.append({
            "titel": " ".join(titel.split()),
            "link": link.strip(),
            "text": kurztext(text),
            "datum": datum,
            "quelle": quelle["name"],
            "rubrik": rubrik,
            "bild": bild_finden(e) if quelle["bilder"] else None,
        })
    return meldungen


def alle_meldungen():
    """Holt alle Quellen. Fällt eine aus, geht es mit den anderen weiter."""
    jetzt = datetime.now(timezone.utc)
    nach_rubrik = {}
    fehler = []
    for rubrik, quellen in QUELLEN.items():
        liste = []
        for quelle in quellen:
            try:
                liste += meldungen_lesen(abrufen(quelle["feed"]), quelle, rubrik)
            except Exception as e:
                fehler.append(f"{quelle['name']}: {type(e).__name__}")
        # nur frische Meldungen, neueste zuerst, keine doppelten Titel
        frisch = [m for m in liste if m["datum"] and jetzt - m["datum"] < MAX_ALTER and m["titel"]]
        frisch.sort(key=lambda m: m["datum"], reverse=True)
        gesehen = set()
        nach_rubrik[rubrik] = []
        for m in frisch:
            if m["titel"].lower() not in gesehen:
                gesehen.add(m["titel"].lower())
                nach_rubrik[rubrik].append(m)
    return nach_rubrik, fehler


# ---------- 4. Wetter und Kurse ----------

WETTERCODES = {0: "klar", 1: "heiter", 2: "wolkig", 3: "bedeckt", 45: "Nebel", 48: "Nebel",
               51: "Niesel", 61: "Regen", 63: "Regen", 65: "starker Regen",
               71: "Schnee", 73: "Schnee", 80: "Schauer", 95: "Gewitter"}


def wetter():
    try:
        url = (f"https://api.open-meteo.com/v1/forecast?latitude={ORT['lat']}"
               f"&longitude={ORT['lon']}&current=temperature_2m,weather_code&timezone=Europe%2FBerlin")
        daten = json.loads(abrufen(url))["current"]
        art = WETTERCODES.get(daten["weather_code"], "")
        return f"{round(daten['temperature_2m'])} °C, {art}".strip(", ")
    except Exception:
        return ""


def kurse():
    """Holt die letzten Tagesschlusskurse von Yahoo Finance und rechnet die Veränderung aus."""
    ergebnis = []
    for kuerzel, name in KURSE.items():
        try:
            url = ("https://query1.finance.yahoo.com/v8/finance/chart/"
                   f"{urllib.parse.quote(kuerzel)}?range=5d&interval=1d")
            daten = json.loads(abrufen(url))["chart"]["result"][0]
            schluss = [k for k in daten["indicators"]["quote"][0]["close"] if k is not None]
            vorher, heute = schluss[-2], schluss[-1]
            ergebnis.append((name, (heute - vorher) / vorher * 100))
        except Exception:
            pass  # Kurs fehlt dann einfach in der Zeile
    return ergebnis


# ---------- 5. Seite bauen ----------

def e(text):
    """Macht Text sicher für HTML (z. B. < und &)."""
    return html.escape(text or "", quote=True)


def chat_link(m):
    frage = f"Erklär mir diese Meldung kurz und warum sie wichtig ist: {m['titel']} ({m['link']})"
    return "https://claude.ai/new?q=" + urllib.parse.quote(frage)


def im_blick(m):
    return any(wort.lower() in (m["titel"] + " " + m["text"]).lower() for wort in IM_BLICK)


def meldung_html(m, gross=False):
    fahne = '<span class="fahne">Im Blick</span> ' if im_blick(m) else ""
    bild = ""
    if m["bild"]:
        bild = (f'<figure><img src="{e(m["bild"])}" alt="" loading="lazy">'
                f'<figcaption><a href="{e(m["link"])}">Bild: {e(m["quelle"])} ↗</a></figcaption></figure>')
    klasse = "aufmacher" if gross else "meldung"
    return (f'<article class="{klasse}">{fahne}<h3><a href="{e(m["link"])}">{e(m["titel"])}</a></h3>'
            f'{bild}<p>{e(m["text"])}</p>'
            f'<div class="fuss">{e(m["quelle"])} · {m["datum"].astimezone(BERLIN):%H:%M}'
            f'<a class="chat" href="{chat_link(m)}" title="Mit Claude nachfragen">💬</a></div></article>')


def datum_deutsch(tag):
    return f"{WOCHENTAGE[tag.weekday()]}, {tag.day}. {MONATE[tag.month - 1]} {tag.year}"


def aufmacher_waehlen(nach_rubrik):
    """Neueste Meldung mit Bild, sonst neueste aus Raumfahrt, sonst irgendeine."""
    alle = [m for liste in nach_rubrik.values() for m in liste]
    mit_bild = [m for m in alle if m["bild"]]
    kandidaten = mit_bild or nach_rubrik.get("Raumfahrt") or alle
    return kandidaten[0] if kandidaten else None


def seite_bauen(nach_rubrik, wetter_text, kurs_liste, nummer, archiv, fehler):
    heute = datetime.now(BERLIN)
    alle = [m for liste in nach_rubrik.values() for m in liste]
    aufmacher = aufmacher_waehlen(nach_rubrik)

    kurszeile = " ".join(
        f'<span>{e(n)} <b class="{"plus" if w >= 0 else "minus"}">{w:+.1f} %</b></span>'
        for n, w in kurs_liste)

    rubriken_html = ""
    rest = []
    for rubrik, liste in nach_rubrik.items():
        liste = [m for m in liste if m is not aufmacher]
        oben, unten = liste[:3], liste[3:6]
        rest += unten
        if oben:
            rubriken_html += (f'<section class="rubrik"><h2>{e(rubrik)}</h2>'
                              + "".join(meldung_html(m) for m in oben) + "</section>")

    kuerze = "".join(f'<li><a href="{e(m["link"])}">{e(m["titel"])}</a> <span>{e(m["quelle"])}</span></li>'
                     for m in rest)
    archiv_html = "".join(f'<li><a href="archiv/{d}.html">{e(d)}</a> <i>{e(t)}</i></li>'
                          for d, t in archiv[:14])
    hinweis = f'<p class="hinweis">Nicht erreicht: {e(", ".join(fehler))}</p>' if fehler else ""
    leer = "" if alle else '<p class="hinweis">Heute keine neuen Meldungen gefunden.</p>'

    vorlage = (Path(__file__).parent / "vorlage.html").read_text(encoding="utf-8")
    return (vorlage
            .replace("{{DATUM}}", datum_deutsch(heute))
            .replace("{{NUMMER}}", str(nummer))
            .replace("{{WETTER}}", e(wetter_text) + (f"<br>{e(ORT['name'])}" if wetter_text else ""))
            .replace("{{KURSE}}", kurszeile)
            .replace("{{AUFMACHER}}", meldung_html(aufmacher, gross=True) if aufmacher else leer)
            .replace("{{RUBRIKEN}}", rubriken_html)
            .replace("{{KUERZE}}", kuerze)
            .replace("{{ARCHIV}}", archiv_html)
            .replace("{{HINWEIS}}", hinweis))


# ---------- Hauptprogramm ----------

def archiv_lesen():
    datei = ORDNER / "archiv.json"
    return json.loads(datei.read_text(encoding="utf-8")) if datei.exists() else []


def main():
    nach_rubrik, fehler = alle_meldungen()
    archiv = archiv_lesen()
    heute = datetime.now(BERLIN).strftime("%Y-%m-%d")
    archiv = [eintrag for eintrag in archiv if eintrag[0] != heute]  # heute neu setzen
    aufmacher = aufmacher_waehlen(nach_rubrik)
    schlagzeile = aufmacher["titel"] if aufmacher else ""
    alle = [m for liste in nach_rubrik.values() for m in liste]

    seite = seite_bauen(nach_rubrik, wetter(), kurse(), len(archiv) + 1, archiv, fehler)

    (ORDNER / "archiv").mkdir(parents=True, exist_ok=True)
    (ORDNER / "index.html").write_text(seite, encoding="utf-8")
    (ORDNER / "archiv" / f"{heute}.html").write_text(
        seite.replace('href="archiv/', 'href="'), encoding="utf-8")
    archiv.insert(0, [heute, schlagzeile])
    (ORDNER / "archiv.json").write_text(json.dumps(archiv, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Fertig: {len(alle)} Meldungen, {len(fehler)} Quellen nicht erreicht.")


if __name__ == "__main__":
    main()
