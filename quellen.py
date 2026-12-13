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
    "Börse": [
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
    "Börse": ["DAX", "Aktie", "stock", "Nasdaq", "S&P", "Zins", "Fed", "EZB", "Inflation",
              "Nvidia", "Tesla", "SpaceX", "Bitcoin", "earnings", "Quartal", "IPO", "Börsengang"],
    "Sport": ["Bayern", "Champions League", "Nationalmannschaft", "DFB-Team", "DFB-Elf",
              "Nagelsmann", "Weltrekord", "world record", "Rekord"],
    "Welt": ["Trump", "Musk", "China", "USA", "Bundesregierung", "Merz", "Ukraine", "EU"],
}

# Sport nur, wenn mindestens eines dieser Wörter vorkommt (sonst fliegt die Meldung raus)
SPORT_NUR_MIT = INTERESSEN["Sport"]

# Wie viele Meldungen pro Rubrik auf die Startseite kommen
PRO_RUBRIK = {"Raumfahrt": 4, "KI": 4, "Börse": 4, "Sport": 2, "Welt": 3}

# Personen und Firmen, auf die besonders geachtet wird.
# Meldungen, die eines dieser Wörter enthalten, bekommen ein Fähnchen „Im Blick“.
IM_BLICK = ["Musk", "SpaceX", "Starship", "Trump", "Nvidia", "Huang", "Tesla"]

# Kurszeile oben (Kürzel bei Yahoo Finance -> Anzeigename)
KURSE = {"^GDAXI": "DAX", "^IXIC": "Nasdaq", "BTC-USD": "Bitcoin"}

# Wetter für Graben-Neudorf
ORT = {"name": "Graben-Neudorf", "lat": 49.17, "lon": 8.49}
