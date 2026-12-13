"""Elias' Morgenblatt – Version 2

Ablauf (wie ein Rezept, von oben nach unten):
1. Für jede Quelle den RSS-Feed abrufen (try/except, falls eine Quelle ausfällt)
2. Meldungen auslesen: Titel, Link, Text, Datum, Bild, evtl. YouTube-Video
3. Jede Meldung bekommt Punkte nach meinen Interessen (quellen.py)
4. Pro Rubrik die besten Meldungen auswählen, Sport nur zu meinen Themen
5. Für die Auswahl fehlende Bilder auf der Artikelseite suchen
6. Startseite (Überschriften + Bilder) und je Artikel eine eigene Seite bauen

Nur Python-Standardbibliothek, keine Zusatzpakete.
"""

import html
import json
import re
import shutil
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from quellen import IM_BLICK, INTERESSEN, KURSE, ORT, PRO_RUBRIK, QUELLEN, SPORT_NUR_MIT

BERLIN = ZoneInfo("Europe/Berlin")
HIER = Path(__file__).parent
ORDNER = HIER / "docs"
MAX_ALTER = timedelta(hours=36)
NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "media": "http://search.yahoo.com/mrss/",
    "content": "http://purl.org/rss/1.0/modules/content/",
}
WOCHENTAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli",
          "August", "September", "Oktober", "November", "Dezember"]


# ---------- 1. Abrufen ----------

def abrufen(url, max_bytes=None):
    """Lädt eine Adresse und gibt den Inhalt als Bytes zurück."""
    anfrage = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36", "Accept-Language": "de,en;q=0.8"})
    with urllib.request.urlopen(anfrage, timeout=20) as antwort:
        return antwort.read(max_bytes) if max_bytes else antwort.read()


# ---------- 2. Auslesen ----------

def reiner_text(roh):
    """Entfernt HTML-Tags und doppelte Leerzeichen."""
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", roh or "")).split())


def kuerzen(text, laenge):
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


def bild_finden(eintrag, roh_html):
    """Sucht ein Bild: erst in den Feed-Feldern, dann im HTML-Text der Meldung."""
    for pfad in ("media:content", "media:thumbnail", "media:group/media:content"):
        knoten = eintrag.find(pfad, NS)
        if knoten is not None and knoten.get("url"):
            return knoten.get("url")
    huelle = eintrag.find("enclosure")
    if huelle is not None:
        url = huelle.get("url") or ""
        if "image" in (huelle.get("type") or "") or re.search(r"\.(jpe?g|png|webp)", url, re.I):
            return url
    treffer = re.search(r'<img[^>]+src="([^"]+)"', roh_html or "")
    return html.unescape(treffer.group(1)) if treffer else None


def youtube_id(text):
    """Findet eine YouTube-Video-ID in Link oder Text."""
    treffer = re.search(r"(?:youtube\.com/(?:watch\?v=|embed/)|youtu\.be/)([\w-]{11})", text or "")
    return treffer.group(1) if treffer else None


def meldungen_lesen(xml_bytes, quelle, rubrik):
    """Macht aus einem RSS- oder Atom-Feed eine Liste von Meldungen (Dictionaries)."""
    wurzel = ET.fromstring(xml_bytes)
    meldungen = []
    eintraege = wurzel.findall(".//item") or wurzel.findall(".//atom:entry", NS)
    for e in eintraege:
        titel = e.findtext("title") or e.findtext("atom:title", namespaces=NS) or ""
        link = e.findtext("link") or ""
        if not link:
            k = e.find("atom:link", NS)
            link = k.get("href") if k is not None else ""
        roh = (e.findtext("content:encoded", namespaces=NS) or e.findtext("description")
               or e.findtext("atom:content", namespaces=NS) or e.findtext("atom:summary", namespaces=NS) or "")
        text = reiner_text(e.findtext("description") or e.findtext("atom:summary", namespaces=NS) or roh)
        datum = datum_lesen(e.findtext("pubDate") or e.findtext("atom:updated", namespaces=NS)
                            or e.findtext("atom:published", namespaces=NS))
        meldungen.append({
            "titel": " ".join(titel.split()),
            "link": link.strip(),
            "kurz": kuerzen(text, 160),
            "lang": kuerzen(reiner_text(roh) or text, 900),
            "datum": datum,
            "quelle": quelle["name"],
            "rubrik": rubrik,
            "bilder_ok": quelle["bilder"],
            "bild": bild_finden(e, roh) if quelle["bilder"] else None,
            "video": youtube_id(link + " " + roh),
        })
    return meldungen


# ---------- 3. + 4. Bewerten und auswählen ----------

def enthaelt(m, woerter):
    inhalt = (m["titel"] + " " + m["kurz"]).lower()
    return sum(1 for w in woerter if w.lower() in inhalt)


def punkte(m, jetzt):
    p = enthaelt(m, INTERESSEN.get(m["rubrik"], []))
    p += 2 * enthaelt(m, IM_BLICK)
    p += 1 if m["bild"] else 0
    stunden = (jetzt - m["datum"]).total_seconds() / 3600
    p += max(0, 2 - stunden / 12)  # frische Meldungen bekommen bis zu 2 Extrapunkte
    return p


def auswaehlen(liste, rubrik, jetzt):
    frisch = [m for m in liste if m["datum"] and m["titel"] and jetzt - m["datum"] < MAX_ALTER]
    if rubrik == "Sport":
        frisch = [m for m in frisch if enthaelt(m, SPORT_NUR_MIT)]
    else:  # Sport taucht sonst auch unter "Welt" auf
        frisch = [m for m in frisch if "sportschau.de" not in m["link"] and "/sport/" not in m["link"]]
    for m in frisch:
        m["punkte"] = punkte(m, jetzt)
        m["im_blick"] = enthaelt(m, IM_BLICK) > 0
    frisch.sort(key=lambda m: m["punkte"], reverse=True)
    gewaehlt, gesehen = [], set()
    for m in frisch:
        schluessel = m["titel"].lower()[:60]
        if schluessel not in gesehen:
            gesehen.add(schluessel)
            gewaehlt.append(m)
    return gewaehlt[:PRO_RUBRIK.get(rubrik, 3)]


def alle_meldungen():
    """Holt alle Quellen und wählt pro Rubrik aus. Fällt eine Quelle aus, geht es weiter."""
    jetzt = datetime.now(timezone.utc)
    nach_rubrik, fehler = {}, []
    for rubrik, quellen in QUELLEN.items():
        liste = []
        for quelle in quellen:
            try:
                liste += meldungen_lesen(abrufen(quelle["feed"]), quelle, rubrik)
            except Exception as e:
                fehler.append(f"{quelle['name']}: {type(e).__name__}")
        nach_rubrik[rubrik] = auswaehlen(liste, rubrik, jetzt)
    return nach_rubrik, fehler


# ---------- 5. Fehlende Bilder ----------

DIAGNOSE = []  # merkt sich, wo kein Bild gefunden wurde (landet in docs/diagnose.json)


def seitenbild(url):
    """Holt das Vorschaubild (og:image oder twitter:image), das fast jede Nachrichtenseite angibt."""
    try:
        seite = abrufen(url, max_bytes=500_000).decode("utf-8", "ignore")
    except Exception as fehler:
        DIAGNOSE.append([url, type(fehler).__name__])
        return None
    for meta in re.findall(r"<meta[^>]+>", seite):
        if re.search(r"""(?:property|name)=["'](?:og:image|twitter:image)["']""", meta):
            inhalt = re.search(r"""content=["']([^"']+)["']""", meta)
            if inhalt:
                return html.unescape(inhalt.group(1))
    DIAGNOSE.append([url, "kein og:image"])
    return None


def bilder_ergaenzen(nach_rubrik):
    for liste in nach_rubrik.values():
        for m in liste:
            if m["video"] and not m["bild"]:
                m["bild"] = f"https://img.youtube.com/vi/{m['video']}/hqdefault.jpg"
            if not m["bild"] and m["bilder_ok"]:
                m["bild"] = seitenbild(m["link"])


# ---------- Wetter und Kurse ----------

WETTERCODES = {0: "klar", 1: "heiter", 2: "wolkig", 3: "bedeckt", 45: "Nebel", 48: "Nebel",
               51: "Niesel", 53: "Niesel", 61: "Regen", 63: "Regen", 65: "starker Regen",
               71: "Schnee", 73: "Schnee", 75: "starker Schnee", 80: "Schauer", 95: "Gewitter"}


def wetter():
    try:
        url = (f"https://api.open-meteo.com/v1/forecast?latitude={ORT['lat']}"
               f"&longitude={ORT['lon']}&current=temperature_2m,weather_code&timezone=Europe%2FBerlin")
        daten = json.loads(abrufen(url))["current"]
        return f"{round(daten['temperature_2m'])} °C, {WETTERCODES.get(daten['weather_code'], '')}".strip(", ")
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
            ergebnis.append((name, (schluss[-1] - schluss[-2]) / schluss[-2] * 100))
        except Exception:
            pass  # Kurs fehlt dann einfach in der Zeile
    return ergebnis


# ---------- 6. Seiten bauen ----------

def e(text):
    """Macht Text sicher für HTML (z. B. < und &)."""
    return html.escape(text or "", quote=True)


def chat_link(m):
    frage = (f"Erklär mir kurz und einfach diese Meldung und warum sie wichtig ist: "
             f"{m['titel']} ({m['link']})")
    return "https://claude.ai/new?q=" + urllib.parse.quote(frage)


def zeit(m):
    return f"{m['datum'].astimezone(BERLIN):%H:%M}"


def bild_html(m, klasse):
    if not m["bild"]:
        return f'<div class="{klasse} leer">{e(m["rubrik"][:1])}</div>'
    play = '<span class="play">▶</span>' if m["video"] else ""
    return f'<div class="{klasse}"><img src="{e(m["bild"])}" alt="" loading="lazy">{play}</div>'


def karte(m, gross=False):
    fahne = '<span class="fahne">Im Blick</span>' if m.get("im_blick") else ""
    if gross:
        return (f'<a class="aufmacher" href="{m["datei"]}">{bild_html(m, "bild-gross")}'
                f'<div class="rubrikname">{e(m["rubrik"])} {fahne}</div><h2>{e(m["titel"])}</h2>'
                f'<p>{e(m["kurz"])}</p><div class="meta">{e(m["quelle"])} · {zeit(m)}</div></a>')
    return (f'<a class="karte" href="{m["datei"]}"><div class="text">{fahne}<h3>{e(m["titel"])}</h3>'
            f'<div class="meta">{e(m["quelle"])} · {zeit(m)}</div></div>{bild_html(m, "bild-klein")}</a>')


def datum_deutsch(tag):
    return f"{WOCHENTAGE[tag.weekday()]}, {tag.day}. {MONATE[tag.month - 1]} {tag.year}"


def vorlage(name):
    return (HIER / name).read_text(encoding="utf-8")


def startseite(nach_rubrik, aufmacher, wetter_text, kurs_liste, nummer, fehler):
    kurszeile = "".join(
        f'<span>{e(n)} <b class="{"plus" if w >= 0 else "minus"}">{w:+.1f} %</b></span>'
        for n, w in kurs_liste)
    rubriken = ""
    for rubrik, liste in nach_rubrik.items():
        liste = [m for m in liste if m is not aufmacher]
        if liste:
            rubriken += (f'<section><h2 class="rubrik">{e(rubrik)}</h2>'
                         + "".join(karte(m) for m in liste) + "</section>")
    hinweis = f'<p class="hinweis">Nicht erreicht: {e(", ".join(fehler))}</p>' if fehler else ""
    return (vorlage("vorlage_start.html")
            .replace("{{DATUM}}", datum_deutsch(datetime.now(BERLIN)))
            .replace("{{NUMMER}}", str(nummer))
            .replace("{{WETTER}}", e(wetter_text))
            .replace("{{KURSE}}", kurszeile)
            .replace("{{AUFMACHER}}", karte(aufmacher, gross=True) if aufmacher else
                     '<p class="hinweis">Heute keine neuen Meldungen gefunden.</p>')
            .replace("{{RUBRIKEN}}", rubriken)
            .replace("{{HINWEIS}}", hinweis))


def artikelseite(m):
    knoepfe = f'<a class="knopf" href="{e(m["link"])}">Ganzen Artikel bei {e(m["quelle"])} lesen ↗</a>'
    if m["video"]:
        knoepfe = (f'<a class="knopf video" href="https://www.youtube.com/watch?v={m["video"]}">▶ Video ansehen</a>'
                   + knoepfe)
    knoepfe += f'<a class="knopf chat" href="{chat_link(m)}">💬 Claude dazu fragen</a>'
    return (vorlage("vorlage_artikel.html")
            .replace("{{TITEL}}", e(m["titel"]))
            .replace("{{RUBRIK}}", e(m["rubrik"]))
            .replace("{{META}}", f"{e(m['quelle'])} · {zeit(m)} Uhr")
            .replace("{{BILD}}", bild_html(m, "bild-gross") if m["bild"] else "")
            .replace("{{TEXT}}", e(m["lang"]))
            .replace("{{KNOEPFE}}", knoepfe))


def archivseite(archiv):
    zeilen = ""
    for eintrag in archiv:
        datum, schlagzeile = eintrag[0], eintrag[1]
        ziel = eintrag[2] if len(eintrag) > 2 else f"archiv/{datum}.html"  # alte Ausgaben (Version 1)
        tag = datetime.strptime(datum, "%Y-%m-%d")
        zeilen += (f'<a class="karte" href="{e(ziel)}"><div class="text"><div class="meta">'
                   f'{e(datum_deutsch(tag))}</div><h3>{e(schlagzeile)}</h3></div></a>')
    return vorlage("vorlage_archiv.html").replace("{{LISTE}}", zeilen)


# ---------- Hauptprogramm ----------

def main():
    nach_rubrik, fehler = alle_meldungen()
    bilder_ergaenzen(nach_rubrik)

    alle = [m for liste in nach_rubrik.values() for m in liste]
    mit_bild = [m for m in alle if m["bild"]]
    aufmacher = max(mit_bild or alle, key=lambda m: m["punkte"]) if alle else None

    heute = datetime.now(BERLIN).strftime("%Y-%m-%d")
    ausgabe = ORDNER / "ausgaben" / heute
    if ausgabe.exists():
        shutil.rmtree(ausgabe)          # heute neu setzen, falls das Skript zweimal läuft
    ausgabe.mkdir(parents=True)

    for nr, m in enumerate(alle, start=1):
        m["datei"] = f"a{nr}.html"
        (ausgabe / m["datei"]).write_text(artikelseite(m), encoding="utf-8")

    archiv_datei = ORDNER / "archiv.json"
    archiv = json.loads(archiv_datei.read_text(encoding="utf-8")) if archiv_datei.exists() else []
    archiv = [a for a in archiv if a[0] != heute]
    nummer = len(archiv) + 1

    (ausgabe / "index.html").write_text(
        startseite(nach_rubrik, aufmacher, wetter(), kurse(), nummer, fehler), encoding="utf-8")

    archiv.insert(0, [heute, aufmacher["titel"] if aufmacher else "", f"ausgaben/{heute}/"])
    archiv_datei.write_text(json.dumps(archiv, ensure_ascii=False, indent=1), encoding="utf-8")
    (ORDNER / "archiv.html").write_text(archivseite(archiv), encoding="utf-8")
    shutil.copy(HIER / "stil.css", ORDNER / "stil.css")
    # Die Startadresse leitet immer auf die neueste Ausgabe weiter
    (ORDNER / "index.html").write_text(
        f'<!DOCTYPE html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=ausgaben/{heute}/">'
        f'<title>Elias\' Morgenblatt</title><a href="ausgaben/{heute}/">Zur heutigen Ausgabe</a>',
        encoding="utf-8")
    (ORDNER / "diagnose.json").write_text(json.dumps(DIAGNOSE, indent=1), encoding="utf-8")
    print(f"Fertig: {len(alle)} Meldungen, {len(mit_bild)} mit Bild, {len(fehler)} Quellen nicht erreicht.")


if __name__ == "__main__":
    main()
