# Quellenliste für Elias' Morgenblatt
# Ein Dictionary: Rubrik -> Liste von Quellen.
# Jede Quelle ist ein kleines Dictionary mit Name, Feed-Adresse (RSS) und
# der Angabe, ob ihre Vorschaubilder gezeigt werden sollen.
#
# bilder: True  -> Bilder aus diesem Feed werden in die Zeitung übernommen
# bilder: False -> nur Text (Standard)
# (Von Elias am 13.12.2026 für alle Quellen eingeschaltet.)

QUELLEN = {
    "Raumfahrt": [
        {"name": "NASA", "feed": "https://www.nasa.gov/news-release/feed/", "bilder": True},
        {"name": "Spaceflight Now", "feed": "https://spaceflightnow.com/feed/", "bilder": True},
        {"name": "NASASpaceflight", "feed": "https://www.nasaspaceflight.com/feed/", "bilder": True},
        {"name": "Space.com", "feed": "https://www.space.com/feeds/all", "bilder": True},
    ],
    "KI": [
        {"name": "TechCrunch", "feed": "https://techcrunch.com/category/artificial-intelligence/feed/", "bilder": True},
        {"name": "The Verge", "feed": "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml", "bilder": True},
        {"name": "The Decoder", "feed": "https://the-decoder.de/feed/", "bilder": True},
    ],
    "Technik": [
        {"name": "Ars Technica", "feed": "https://feeds.arstechnica.com/arstechnica/index", "bilder": True},
        {"name": "MIT Technology Review", "feed": "https://www.technologyreview.com/feed/", "bilder": True},
        {"name": "heise online", "feed": "https://www.heise.de/rss/heise-atom.xml", "bilder": True},
    ],
    "Finanzen": [
        {"name": "CNBC", "feed": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114", "bilder": True},
        {"name": "tagesschau Wirtschaft", "feed": "https://www.tagesschau.de/wirtschaft/index~rss2.xml", "bilder": True},
    ],
    "Sport": [
        {"name": "Sportschau", "feed": "https://www.sportschau.de/index~rss2.xml", "bilder": True},
    ],
    "Welt": [
        {"name": "tagesschau", "feed": "https://www.tagesschau.de/index~rss2.xml", "bilder": True},
    ],
}

# Was mich interessiert: Stichwörter pro Rubrik. Jede Meldung bekommt Punkte,
# wenn diese Wörter vorkommen. Gezeigt werden die Meldungen mit den meisten Punkten.
INTERESSEN = {
    "Raumfahrt": ["SpaceX", "Starship", "Falcon", "Mars", "Mond", "Moon", "Artemis", "launch",
                  "Start", "Blue Origin", "ESA", "Raumstation", "ISS", "Rakete", "rocket"],
    "KI": ["OpenAI", "Anthropic", "Claude", "Gemini", "GPT", "Nvidia", "Modell", "model",
           "Agent", "Chip", "xAI", "Grok", "Meta", "Google", "Microsoft", "Apple"],
    "Technik": ["Durchbruch", "breakthrough", "Batterie", "battery", "Chip", "Quanten", "quantum",
                "Roboter", "robot", "Fusion", "Energie", "Prototyp", "Forschung", "research", "Tesla"],
    "Finanzen": ["DAX", "Aktie", "stock", "Nasdaq", "S&P", "Zins", "Fed", "EZB", "Inflation",
              "Nvidia", "Tesla", "SpaceX", "Bitcoin", "earnings", "Quartal", "IPO", "Börsengang"],
    "Sport": ["Bayern", "Champions League", "Nationalmannschaft", "DFB-Team", "DFB-Elf",
              "Nagelsmann", "Weltrekord", "world record", "Rekord"],
    "Welt": ["Trump", "Musk", "China", "USA", "Bundesregierung", "Merz", "Ukraine", "EU"],
}

# Sport nur, wenn mindestens eines dieser Wörter vorkommt (sonst fliegt die Meldung raus)
SPORT_NUR_MIT = INTERESSEN["Sport"]

# Wie viele Meldungen pro Rubrik auf die Startseite kommen
# Höchstens so viele Meldungen aus demselben Unterthema, damit nicht alles SpaceX ist
MAX_PRO_UNTERTHEMA = 2

PRO_RUBRIK = {"Raumfahrt": 4, "KI": 4, "Technik": 3, "Finanzen": 3, "Sport": 2, "Welt": 2}

# Technik, Innovation, Fortschritt sind mir am wichtigsten: diese Wörter geben Extrapunkte
INNOVATION = ["Durchbruch", "breakthrough", "erstmals", "first", "Rekord", "record", "Prototyp",
              "prototype", "Innovation", "Forschung", "research", "Erfindung", "invent", "launch",
              "neu vorgestellt", "unveil", "Start-up", "startup", "Patent", "Meilenstein", "milestone"]

# Unterthemen (höchstens 3 pro Thema): steht klein an jeder Meldung. Erstes passendes Stichwort gewinnt.
UNTERTHEMEN = {
    "Raumfahrt": {"SpaceX": ["SpaceX", "Starship", "Falcon", "Starlink", "Musk"],
                  "NASA & ESA": ["NASA", "Artemis", "ISS", "ESA"],
                  "Weltall": ["Stern", "star", "galaxy", "Mars", "Mond", "Moon", "Planet"]},
    "KI": {"Modelle": ["GPT", "Claude", "Gemini", "Grok", "Modell", "model"],
           "Firmen": ["OpenAI", "Anthropic", "Google", "Meta", "Microsoft", "Nvidia", "Apple", "xAI"]},
    "Technik": {"Chips & Computer": ["Chip", "Prozessor", "Quanten", "quantum", "Computer"],
                "Energie": ["Batterie", "battery", "Fusion", "Energie", "Solar", "Akku"],
                "Roboter & Autos": ["Roboter", "robot", "Tesla", "autonom", "Auto"]},
    "Finanzen": {"Märkte": ["DAX", "Nasdaq", "S&P", "Index", "Börse", "market", "stocks", "Zins", "Fed", "EZB"],
                 "Unternehmen": ["Aktie", "earnings", "Quartal", "CEO", "IPO", "Börsengang"],
                 "Krypto": ["Bitcoin", "Krypto", "crypto"]},
    "Sport": {"FC Bayern": ["Bayern"], "DFB-Team": ["Nationalmannschaft", "DFB"],
              "Champions League": ["Champions League"]},
    "Welt": {"USA": ["Trump", "USA", "Washington"], "Deutschland": ["Bundes", "Merz", "Deutschland"],
             "Europa": ["EU", "Ukraine", "Europa"]},
}

# Bilder nur, wo sie helfen: in diesen Rubriken immer, sonst nur bei Videos und
# bei der ersten Karte eines Themas (die auch auf der Kachel erscheint).
BILDER_IMMER = ["Raumfahrt", "KI", "Technik"]

# Push-Nachricht über die App ntfy (Thema = Kanal-Name in der App)
NTFY_THEMA = "morgenblatt-elias-7k3q9"
SEITE = "https://e7ias6.github.io/morgenblatt/"

# Personen und Firmen, auf die besonders geachtet wird.
# Meldungen, die eines dieser Wörter enthalten, bekommen ein Fähnchen „Im Blick“.
IM_BLICK = ["Musk", "SpaceX", "Starship", "Trump", "Nvidia", "Huang", "Tesla"]

# Kurszeile oben (Kürzel bei Yahoo Finance -> Anzeigename)
KURSE = {"^GDAXI": "DAX", "^GSPC": "SPX", "^IXIC": "NDQ", "BTC-USD": "BTC"}

# Wetter für Graben-Neudorf
ORT = {"name": "Graben-Neudorf", "lat": 49.17, "lon": 8.49}
