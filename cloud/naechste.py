"""Nimmt die naechste Geschichte aus vorrat/ und legt arbeit/story.json an.
   python cloud/naechste.py           -> arbeit/ vorbereiten, Ausgabe fuer GitHub
   python cloud/naechste.py fertig    -> Geschichte nach fertig/ schieben, verlauf.json ergaenzen"""
import json, os, sys, glob, shutil, datetime, zoneinfo
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try: heute = datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Berlin')).strftime('%Y-%m-%d')
except Exception: heute = datetime.date.today().isoformat()
AR = os.path.join(R, 'arbeit')

if len(sys.argv) > 1 and sys.argv[1] == 'fertig':
    info = json.load(open(os.path.join(AR, 'quelle.json'), encoding='utf8'))
    ST = json.load(open(os.path.join(AR, 'story.json'), encoding='utf8'))
    os.makedirs(os.path.join(R, 'fertig'), exist_ok=True)
    shutil.move(os.path.join(R, 'vorrat', info['datei']), os.path.join(R, 'fertig', info['datei']))
    vp = os.path.join(R, 'verlauf.json'); v = json.load(open(vp, encoding='utf8'))
    v.append(dict(datum=heute, id=ST['id'], titel=ST['title'], regel=ST.get('description', ''),
                  orte=sorted({s['place'] for s in ST['scenes']}), hochgeladen=False))
    with open(vp, 'w', encoding='utf8') as f:
        f.write('[\n' + ',\n'.join('  ' + json.dumps(e, ensure_ascii=False) for e in v) + '\n]\n')
    print('VERLAUF', ST['id']); sys.exit()

liste = sorted(os.path.basename(p) for p in glob.glob(os.path.join(R, 'vorrat', '*.json')))
if not liste: print('VORRAT LEER'); sys.exit(1)
datei = liste[0]; ST = json.load(open(os.path.join(R, 'vorrat', datei), encoding='utf8'))
name = os.path.splitext(datei)[0].split('_', 1)[-1]
ST['id'] = f'{heute}_{name}'
os.makedirs(AR, exist_ok=True)
json.dump(ST, open(os.path.join(AR, 'story.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
json.dump(dict(datei=datei, rest=len(liste) - 1), open(os.path.join(AR, 'quelle.json'), 'w', encoding='utf8'))
print('GESCHICHTE', datei, ST['title'], '| noch', len(liste) - 1, 'im Vorrat')
out = os.environ.get('GITHUB_OUTPUT')
if out:
    with open(out, 'a') as f: f.write(f'id={ST["id"]}\nszenen={len(ST["scenes"])}\n')
