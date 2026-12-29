"""YouTube ueber Zernio (Buffer gratis postet nicht mehr automatisch auf YouTube). Braucht env ZERNIO_KEY.
Privater Test: python3 cloud/zernio.py <video-url> <beschreibung.txt>"""
import json, os, re, sys, time, urllib.error, urllib.request, uuid


def frage(pfad, daten=None, schluessel=None):
    kopf = {'Authorization': 'Bearer ' + os.environ['ZERNIO_KEY'], 'Content-Type': 'application/json', 'User-Agent': 'video-bot'}
    if schluessel: kopf['Idempotency-Key'] = schluessel      # gleiche Anfrage nochmal = kein doppelter Post
    req = urllib.request.Request('https://api.zernio.com/v2' + pfad, headers=kopf, data=json.dumps(daten).encode() if daten else None)
    for n in range(4):
        try:
            return json.load(urllib.request.urlopen(req, timeout=120))
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors='replace')[:500]
            if e.code not in (429, 500, 502, 503, 504) or n == 3: raise SystemExit(f'ZERNIO-FEHLER {e.code} {text}')
        except OSError as e:
            if n == 3: raise SystemExit(f'ZERNIO-FEHLER {e}')
        time.sleep(30)


def youtube(url, titel, text, wann=None, sichtbar='public'):
    """wann = Zeitpunkt in deutscher Zeit, None = sofort"""
    konten = [k for k in frage('/accounts?platform=youtube')['data'] if k['platform'] == 'youtube']
    if len(konten) != 1: raise SystemExit(f'ZERNIO-FEHLER {len(konten)} YouTube-Konten verbunden, es muss genau eins sein')
    post = {'content': text, 'mediaItems': [{'type': 'video', 'url': url}],
            'platforms': [{'platform': 'youtube', 'accountId': konten[0]['id'], 'platformOptions': {
                'title': titel, 'visibility': sichtbar, 'categoryId': '24', 'madeForKids': False, 'tags': re.findall(r'#(\w+)', text)}}]}
    post.update({'scheduledFor': wann.strftime('%Y-%m-%dT%H:%M:%S'), 'timezone': 'Europe/Berlin'} if wann else {'publishNow': True})
    r = frage('/posts', post, str(uuid.uuid4()))
    print('GEPLANT youtube', wann or 'sofort', sichtbar, json.dumps(r)[:600], flush=True)
    return r


if __name__ == '__main__':
    text = open(sys.argv[2], encoding='utf8').read().strip()
    r = youtube(sys.argv[1], text.split('\n')[0].strip()[:100], text, sichtbar='private')
    for _ in range(40):
        time.sleep(15); p = frage('/posts/' + r['id']); leg = p['platforms'][0]
        print(p.get('status'), leg.get('status'), leg.get('platformPostUrl'), flush=True)
        if leg.get('status') in ('published', 'failed', 'cancelled'):
            if leg['status'] != 'published': print(json.dumps(leg)[:1500])
            sys.exit(leg['status'] != 'published')
    sys.exit(1)
