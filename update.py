import json, os, re, urllib.request, urllib.error, datetime

token = os.environ['BRAWL_TOKEN'].strip().strip('"\'')
tags = sorted(set(re.findall(r'brawltime\.ninja/profile/([0289PYLQGRJCUV]+)', open('index.html', encoding='utf-8').read())))
try:
    players = json.load(open('players.json', encoding='utf-8'))['players']
except (OSError, ValueError, KeyError):
    players = {}
ok = 0
for tag in tags:
    req = urllib.request.Request('https://bsproxy.royaleapi.dev/v1/players/%23' + tag,
                                 headers={'Authorization': 'Bearer ' + token, 'User-Agent': 'bscyberscrims'})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=20))
    except urllib.error.HTTPError as e:
        print(tag, e, e.read().decode(errors='replace')[:300])
        continue
    except Exception as e:
        print(tag, e)
        continue
    players[tag] = {'name': d.get('name'), 'record': d.get('highestTrophies'), 'level': d.get('expLevel'),
                    'wins3': d.get('3vs3Victories'), 'solo': d.get('soloVictories'), 'duo': d.get('duoVictories'),
                    'club': (d.get('club') or {}).get('name'), 'brawlers': len(d.get('brawlers', []))}
    ok += 1
if not ok:
    raise SystemExit('Ни один игрок не обновился: проверь ключ и IP')
json.dump({'updated': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'players': players},
          open('players.json', 'w', encoding='utf-8'), ensure_ascii=False)
