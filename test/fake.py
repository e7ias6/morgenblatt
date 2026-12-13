# Test ohne Internet: ersetzt abrufen() durch Beispiel-Feeds
import sys, datetime as dt; sys.path.insert(0, "..")
import morgenblatt as mb
jetzt = dt.datetime.now(dt.timezone.utc)
def rss(n, bild):
    items = "".join(f"""<item><title>Beispielmeldung {n} Nr. {i} &amp; mehr</title><link>https://example.org/{n}/{i}</link>
<description>&lt;p&gt;Kurzer Text zu Meldung {i}. Musk und Starship kommen vor.&lt;/p&gt; Noch ein Satz, damit es länger wird.</description>
<pubDate>{(jetzt-dt.timedelta(hours=i*3)).strftime('%a, %d %b %Y %H:%M:%S +0000')}</pubDate>
{'<media:content url="https://images.example.org/rakete.jpg"/>' if bild else ''}</item>""" for i in range(1,7))
    return f'<rss xmlns:media="http://search.yahoo.com/mrss/"><channel>{items}</channel></rss>'.encode()
atom = f'''<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Atom-Meldung</title><link href="https://example.org/a"/>
<summary>Atom Text</summary><updated>{jetzt.isoformat()}</updated></entry></feed>'''.encode()
def fake(url):
    if "heise" in url: return atom
    if "tagesschau.de/index" in url: raise TimeoutError
    if "open-meteo" in url: return b'{"current":{"temperature_2m":3.6,"weather_code":3}}'
    if "stooq" in url: return b"Date,Open,High,Low,Close,Volume\n2026-12-11,1,1,1,100,0\n2026-12-12,1,1,1,100.8,0\n"
    return rss(url[8:20], "nasa" in url)
mb.abrufen = fake
mb.main()
