"""Plant das fertige Video in Buffer ein (YouTube + TikTok).
python3 cloud/buffer.py <video-url> <beschreibung.txt>
Braucht env BUFFER_KEY, YT_KANAL, TT_KANAL, optional UHRZEIT (HH:MM, deutsche Zeit, Standard 14:30)."""
import datetime as dt, json, os, re, sys, time, urllib.request
from zoneinfo import ZoneInfo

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


LETZTE = '''query L($i: PostsInput!) { posts(first: 10, input: $i) { edges { node { via sentAt dueAt } } } }'''


def frage(query, variablen):
    req = urllib.request.Request('https://api.buffer.com', method='POST',
                                 data=json.dumps({'query': query, 'variables': variablen}).encode(),
                                 headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + KEY})
    antwort = json.load(urllib.request.urlopen(req, timeout=60))
    if antwort.get('errors'):
        raise SystemExit('BUFFER-FEHLER ' + json.dumps(antwort['errors']))
    return antwort['data']


def yt_ziel(kanal):
    """Buffer gratis: 1 YouTube-Post pro 24 h, geprueft erst beim Absenden. Also fruehestens 24 h + 2 min nach dem letzten."""
    try:
        d = frage(LETZTE, {'i': {'organizationId': '6b07ead9dd55bfceaae3d5bf', 'sort': [{'field': 'dueAt', 'direction': 'desc'}],
                                 'filter': {'status': ['sent', 'scheduled'], 'channelIds': [kanal]}}})
        zeiten = [dt.datetime.fromisoformat((e['node']['sentAt'] or e['node']['dueAt']).replace('Z', '+00:00')) for e in d['posts']['edges'] if e['node']['via'] != 'network']   # network = im Browser hochgeladen, zaehlt bei Buffer nicht
        ziel = max([ZIEL] + [z + dt.timedelta(hours=24, minutes=2) for z in zeiten])
    except (Exception, SystemExit) as e:              # lieber mit Abstand posten als gar nicht
        print('LETZTER POST UNBEKANNT', e, flush=True); ziel = ZIEL + dt.timedelta(minutes=15)
    print('YOUTUBE-ZIEL', ziel.isoformat(), flush=True); return ziel


def posten(kanal, meta, spaeter=0):
    due = (ZEIT + dt.timedelta(minutes=spaeter)).astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    eingabe = dict(text=TEXT if meta else TT_TEXT, channelId=kanal, schedulingType='automatic', mode='customScheduled',
                   dueAt=due, needsApproval=False, assets=[{'video': {'url': URL}}])
    if meta:
        eingabe['metadata'] = meta
    r = frage(MUT, {'input': eingabe})['createPost']
    if 'post' not in r:
        raise SystemExit('BUFFER-FEHLER ' + r.get('message', str(r)))
    print('GEPLANT', kanal, r['post']['dueAt'])


def versuchen(kanal, meta):
    """Frische Videos kann Buffer manchmal noch nicht lesen (warten); Tageslimit gilt pro 24 h (etwas spaeter posten)."""
    spaeter = 0
    for n in range(6):
        try:
            posten(kanal, meta, spaeter); return True
        except SystemExit as e:
            print(e, flush=True); m = str(e)
        if 'could not be read' in m: time.sleep(60)
        elif 'Limit reached' in m: spaeter += 15
        else: return False                             # andere Fehler nicht wiederholen (sonst doppelte Posts)
    return False


time.sleep(45)
ZEIT = yt_ziel(os.environ['YT_KANAL']) if os.environ.get('YT_KANAL') else ZIEL   # TikTok zur gleichen Zeit wie YouTube
fehler = [k for k, meta in [(os.environ['YT_KANAL'], {'youtube': {'title': TITEL, 'categoryId': '24', 'type': 'short'}}),
                            (os.environ['TT_KANAL'], {})] if k and not versuchen(k, meta)]
sys.exit(1 if fehler else 0)
