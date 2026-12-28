import base64, datetime, json, os, re, urllib.error, urllib.request

API = 'https://bsproxy.royaleapi.dev/v1/players/%23'

# убираем случайные пробелы, переносы, кавычки и слово Bearer
token = ''.join(os.environ.get('BRAWL_TOKEN', '').split()).strip('"\'')
if token.startswith('Bearer'):
    token = token[6:]

# показываем права и IP ключа (сам ключ не печатается)
try:
    part = token.split('.')[1]
    info = json.loads(base64.urlsafe_b64decode(part + '=' * (-len(part) % 4)))
    print('scopes:', info.get('scopes'))
    print('limits:', info.get('limits'))
except (IndexError, ValueError, AttributeError):
    raise SystemExit('В секрете BRAWL_TOKEN не ключ или только его часть (длина %d)' % len(token))

with open('index.html', encoding='utf-8') as f:
    tags = sorted(set(re.findall(r'brawltime\.ninja/profile/([0289PYLQGRJCUV]+)', f.read())))
if not tags:
    raise SystemExit('В index.html не найдено ни одного тега')

try:
    with open('players.json', encoding='utf-8') as f:
        players = json.load(f)['players']
except (OSError, ValueError, KeyError):
    players = {}

ok = 0
for tag in tags:
    req = urllib.request.Request(API + tag, headers={'Authorization': 'Bearer ' + token,
                                                     'User-Agent': 'bscyberscrims'})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:
        print(tag, e.code, e.read().decode('utf-8', 'replace'))
        continue
    except Exception as e:
        print(tag, e)
        continue
    players[tag] = {'name': d.get('name'), 'record': d.get('highestTrophies'), 'level': d.get('expLevel'),
                    'wins3': d.get('3vs3Victories'), 'solo': d.get('soloVictories'), 'duo': d.get('duoVictories'),
                    'club': (d.get('club') or {}).get('name'), 'brawlers': len(d.get('brawlers', []))}
    ok += 1

print('Обновлено игроков: %d из %d' % (ok, len(tags)))
if not ok:
    raise SystemExit('Ни один игрок не обновился: смотри ошибки выше')

with open('players.json', 'w', encoding='utf-8') as f:
    json.dump({'updated': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'players': players},
              f, ensure_ascii=False)
