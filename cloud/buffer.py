"""Plant das fertige Video in Buffer ein (YouTube + TikTok).
python3 cloud/buffer.py <video-url> <beschreibung.txt>
Braucht env BUFFER_KEY, YT_KANAL, TT_KANAL, optional UHRZEIT (HH:MM, deutsche Zeit, Standard 14:30)."""
import datetime as dt, json, os, sys, urllib.request
from zoneinfo import ZoneInfo

URL, BESCHR = sys.argv[1], sys.argv[2]
KEY = os.environ['BUFFER_KEY']
zeilen = open(BESCHR, encoding='utf8').read().strip().split('\n')
TITEL = zeilen[0].strip()[:100]
TEXT = '\n'.join(zeilen).strip()

# Zeitpunkt: heute UHRZEIT deutscher Zeit, aber mindestens 10 Minuten in der Zukunft
h, m = map(int, os.environ.get('UHRZEIT', '14:30').split(':'))
berlin = ZoneInfo('Europe/Berlin')
jetzt = dt.datetime.now(berlin)
ziel = max(jetzt.replace(hour=h, minute=m, second=0, microsecond=0), jetzt + dt.timedelta(minutes=10))
DUE = ziel.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')

MUT = """mutation P($input: CreatePostInput!) {
  createPost(input: $input) {
    ... on PostActionSuccess { post { id dueAt } }
    ... on MutationError { message }
  }
}"""


def posten(kanal, meta):
    eingabe = dict(text=TEXT, channelId=kanal, schedulingType='automatic', mode='customScheduled',
                   dueAt=DUE, needsApproval=False, assets=[{'video': {'url': URL}}])
    if meta:
        eingabe['metadata'] = meta
    req = urllib.request.Request('https://api.buffer.com', method='POST',
                                 data=json.dumps({'query': MUT, 'variables': {'input': eingabe}}).encode(),
                                 headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + KEY})
    antwort = json.load(urllib.request.urlopen(req, timeout=60))
    if antwort.get('errors'):
        raise SystemExit('BUFFER-FEHLER ' + json.dumps(antwort['errors']))
    r = antwort['data']['createPost']
    if 'post' not in r:
        raise SystemExit('BUFFER-FEHLER ' + r.get('message', str(r)))
    print('GEPLANT', kanal, r['post']['dueAt'])


fehler = []
for kanal, meta in [(os.environ['YT_KANAL'], {'youtube': {'title': TITEL, 'categoryId': '24', 'type': 'short'}}),
                    (os.environ['TT_KANAL'], {})]:
    try:
        posten(kanal, meta)
    except SystemExit as e:
        print(e); fehler.append(kanal)
sys.exit(1 if fehler else 0)
