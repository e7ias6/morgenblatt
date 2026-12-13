# Test ohne Internet: ersetzt abrufen() durch Beispiel-Feeds
import sys, datetime as dt; sys.path.insert(0, "..")
import morgenblatt as mb
jetzt = dt.datetime.now(dt.timezone.utc)
def rss(n):
    items = "".join(f"""<item><title>{n}: Meldung {i} über {'Starship' if i%2 else 'Bayern Champions League' if 'sport' in n else 'Wetter'}</title>
<link>https://example.org/{n}/{i}</link><description>&lt;p&gt;Kurzer Text {i}. &lt;img src="https://img.example/{i}.jpg"&gt;&lt;/p&gt;</description>
<pubDate>{(jetzt-dt.timedelta(hours=i*2)).strftime('%a, %d %b %Y %H:%M:%S +0000')}</pubDate></item>""" for i in range(1,8))
    return f'<rss><channel>{items}</channel></rss>'.encode()
def fake(url, max_bytes=None):
    if "open-meteo" in url: return (b'{"hourly":{"temperature_2m":' + str([i/2 for i in range(24)]).encode()
                + b',"weather_code":' + str([3]*12+[61]*12).encode()
                + b',"precipitation_probability":' + str([10]*12+[70]*12).encode() + b'}}')
    if "yahoo" in url: return b'{"chart":{"result":[{"indicators":{"quote":[{"close":[100,101.2]}]}}]}}'
    if "example.org" in url: return b'<meta property="og:image" content="https://og.example/x.jpg">'
    return rss(url.split("/")[2])
mb.abrufen = fake
mb.main()
