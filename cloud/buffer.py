"""Plant das fertige Video ein: TikTok ueber Buffer, YouTube ueber Zernio (zernio.py), beide zur gleichen Zeit.
python3 cloud/buffer.py <video-url> <beschreibung.txt>
Braucht env BUFFER_KEY, ZERNIO_KEY, TT_KANAL, optional UHRZEIT (HH:MM, deutsche Zeit, Standard 14:30)."""
import datetime as dt, json, os, re, sys, time, urllib.request
from zoneinfo import ZoneInfo
import zernio

URL, BESCHR = sys.argv[1], sys.argv[2]
KEY = os.environ['BUFFER_KEY']
zeilen = open(BESCHR, encoding='utf8').read().strip().split('\n')
TITEL = zeilen[0].strip()[:100]
TEXT = '\n'.join(zeilen).strip()
TT_TEXT = re.sub(r'(?m)^#.*$', '#roblox #robloxstory #funny #trend #fyp', TEXT)   # TikTok: hoechstens 5 Hashtags

# Zeitpunkt: heute UHRZEIT deutscher Zeit, aber mindestens 10 Minuten in der Zukunft
h, m = map(int, os.environ.get('UHRZEIT', '14:30').split(':'))
berlin = ZoneInfo('Europe/Berlin')
jetzt = dt.datetime.now(berlin)
ZIEL = max(jetzt.replace(hour=h, minute=m, second=0, microsecond=0), jetzt + dt.timedelta(minutes=10))

MUT = """mutation P($input: CreatePostInput!) {
  createPost(input: $input) {
    ... on PostActionSuccess { post { id dueAt } }
    ... on MutationError { message }
  }
}"""


def frage(query, variablen):
    req = urllib.request.Request('https://api.buffer.com', method='POST',
                                 data=json.dumps({'query': query, 'variables': variablen}).encode(),
                                 headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + KEY})
    antwort = json.load(urllib.request.urlopen(req, timeout=60))
    if antwort.get('errors'):
        raise SystemExit('BUFFER-FEHLER ' + json.dumps(antwort['errors']))
    return antwort['data']


def tiktok():
    eingabe = dict(text=TT_TEXT, channelId=os.environ['TT_KANAL'], schedulingType='automatic', mode='customScheduled',
                   dueAt=ZIEL.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z'), needsApproval=False, assets=[{'video': {'url': URL}}])
    r = frage(MUT, {'input': eingabe})['createPost']
    if 'post' not in r:
        raise SystemExit('BUFFER-FEHLER ' + r.get('message', str(r)))
    print('GEPLANT tiktok', r['post']['dueAt'], flush=True)


def versuchen(f):
    """Frische Videos sind manchmal noch nicht lesbar: warten. Andere Fehler nicht wiederholen (sonst doppelte Posts)."""
    for n in range(6):
        try:
            f(); return True
        except (Exception, SystemExit) as e:             # faellt ein Kanal aus, soll der andere trotzdem posten
            print(repr(e), flush=True)
            if 'could not be read' not in str(e): return False
        time.sleep(60)
    return False


time.sleep(45)
ok = [versuchen(tiktok), versuchen(lambda: zernio.youtube(URL, TITEL, TEXT, ZIEL))]
sys.exit(0 if all(ok) else 1)
