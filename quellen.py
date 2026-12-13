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

PRO_RUBRIK = {"Raumfahrt": 6, "KI": 6, "Finanzen": 6, "Sport": 3, "Welt": 5}

# Unterthemen: steht klein auf jeder Karte. Erstes passendes Stichwort gewinnt.
UNTERTHEMEN = {
    "Raumfahrt": {"SpaceX": ["SpaceX", "Starship", "Falcon", "Starlink", "Musk"],
                  "NASA": ["NASA", "Artemis", "ISS"], "Weltall": ["Stern", "star", "galaxy", "Mars", "Mond", "Moon"]},
    "KI": {"Modelle": ["GPT", "Claude", "Gemini", "Grok", "Modell", "model"],
           "Firmen": ["OpenAI", "Anthropic", "Google", "Meta", "Microsoft", "Nvidia", "Apple", "xAI"]},
    "Finanzen": {"Märkte": ["DAX", "Nasdaq", "S&P", "Index", "Börse", "market", "stocks"],
                 "Zinsen": ["Zins", "Fed", "EZB", "Inflation", "rate"],
                 "Krypto": ["Bitcoin", "Krypto", "crypto"],
                 "Unternehmen": ["Aktie", "earnings", "Quartal", "CEO", "IPO", "Börsengang"]},
    "Sport": {"FC Bayern": ["Bayern"], "Nationalmannschaft": ["Nationalmannschaft", "DFB"],
              "Champions League": ["Champions League"]},
    "Welt": {"USA": ["Trump", "USA", "Washington"], "Deutschland": ["Bundes", "Merz", "Deutschland"],
             "Europa": ["EU", "Ukraine", "Europa"]},
}

# Bilder nur, wo sie helfen: in diesen Rubriken immer, sonst nur bei Videos und
# bei der ersten Karte eines Themas (die auch auf der Kachel erscheint).
BILDER_IMMER = ["Raumfahrt", "KI"]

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
