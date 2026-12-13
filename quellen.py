# Quellenliste für Elias' Morgenblatt
# Ein Dictionary: Rubrik -> Liste von Quellen.
# Jede Quelle ist ein kleines Dictionary mit Name, Feed-Adresse (RSS) und
# der Angabe, ob ihre Vorschaubilder gezeigt werden sollen.
#
# bilder: True  -> Bilder aus diesem Feed werden in die Zeitung übernommen
# bilder: False -> nur Text (Standard)
# Nur bei NASA steht es auf True, weil NASA-Bilder frei nutzbar sind.
# Willst du bei anderen Quellen Bilder sehen, stell es selbst auf True.

QUELLEN = {
    "Raumfahrt": [
        {"name": "NASA", "feed": "https://www.nasa.gov/news-release/feed/", "bilder": True},
        {"name": "Spaceflight Now", "feed": "https://spaceflightnow.com/feed/", "bilder": False},
        {"name": "NASASpaceflight", "feed": "https://www.nasaspaceflight.com/feed/", "bilder": False},
        {"name": "Space.com", "feed": "https://www.space.com/feeds/all", "bilder": False},
    ],
    "KI": [
        {"name": "TechCrunch", "feed": "https://techcrunch.com/category/artificial-intelligence/feed/", "bilder": False},
        {"name": "The Verge", "feed": "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml", "bilder": False},
        {"name": "The Decoder", "feed": "https://the-decoder.de/feed/", "bilder": False},
    ],
    "Börse": [
        {"name": "CNBC", "feed": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114", "bilder": False},
        {"name": "tagesschau Wirtschaft", "feed": "https://www.tagesschau.de/wirtschaft/index~rss2.xml", "bilder": False},
    ],
    "Welt": [
        {"name": "tagesschau", "feed": "https://www.tagesschau.de/index~rss2.xml", "bilder": False},
    ],
}

# Personen und Firmen, auf die besonders geachtet wird.
# Meldungen, die eines dieser Wörter enthalten, bekommen ein Fähnchen „Im Blick“.
IM_BLICK = ["Musk", "SpaceX", "Starship", "Trump", "Nvidia", "Huang", "Tesla"]

# Kurszeile oben (Kürzel bei Yahoo Finance -> Anzeigename)
KURSE = {"^GDAXI": "DAX", "^IXIC": "Nasdaq", "BTC-USD": "Bitcoin"}

# Wetter für Graben-Neudorf
ORT = {"name": "Graben-Neudorf", "lat": 49.17, "lon": 8.49}
