#!/usr/bin/env python3
"""Podmienia nagrania przewodnika na wygenerowane w ElevenLabs.
Wejście: zapisana odpowiedź creative_get_flow_run_status (JSON z generacjami i czasami słów).
Użycie: python3 tools/elevenlabs.py wynik.json            (podmienia nowe i zmienione punkty, tylko gdy są wszystkie)
        python3 tools/elevenlabs.py wynik.json --proba KATALOG   (pliki do katalogu, aplikacja bez zmian)"""
import array, hashlib, json, os, re, subprocess, sys, tempfile, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'index.html')
TRIAL = sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == '--proba' else None

html = open(PAGE, encoding='utf-8').read()
m = re.search(r'^const GAUDIO=(.*);$', html, re.M)
old = json.loads(m.group(1))

# Jak w nagraj.py i gSent()
def sentences(t):
    return [x.strip() for x in re.findall(r'[^.!?]+[.!?]+[”"]?\s*|[^.!?]+$', t) if x.strip()]
def spoken(t):
    return re.sub(r'\[\[.+?\|(.+?)\]\]', r'\1', t)
def norm(t):
    return re.sub(r'\W+', '', t).lower()

stops, cur = {}, None
for line in html.split('\n### PRZEWODNIK\n')[1].split('\n`;')[0].split('\n'):
    line = line.strip()
    if not line or line[0] in '#!=':
        continue
    if line.startswith('@ '):
        cur = line[2:].split('|')[0].strip(); stops[cur] = []
    else:
        stops[cur].append(sentences(line))
stops = {n: p for n, p in stops.items() if p}

# Dłuższe teksty wracają bez czasów słów: wtedy granice zdań to te pauzy w nagraniu,
# które najlepiej pasują do długości zdań (liczonej w znakach)
def from_pauses(mp3, flat):
    wav = mp3 + '.wav'
    subprocess.run(['afconvert', '-f', 'WAVE', '-d', 'LEI16@16000', '-c', '1', mp3, wav], check=True)
    b = open(wav, 'rb').read(); b = b[b.index(b'data') + 8:]
    a = array.array('h', b[:len(b) // 2 * 2])
    step = 160  # 10 ms
    quiet = [max(map(abs, a[i:i + step])) < 500 for i in range(0, len(a) - step, step)]
    gaps, i = [], 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j]:
            j += 1
        if j - i >= 12 and i > 0 and j < len(quiet):
            gaps.append((j / 100, (j - i) / 100))  # (początek mowy po pauzie, długość pauzy)
        i = max(j, i + 1)
    size = [len(x) + 6 for x in flat]; rate = len(a) / 16000 / sum(size)
    best = {0: (0, [0.0])}  # początek bieżącego zdania -> (koszt, początki)
    for k in range(1, len(flat)):
        new = {}
        for e, length in gaps:
            for st, (c, path) in best.items():
                if e > st:
                    want = size[k - 1] * rate
                    cost = c + ((e - st - want) / want) ** 2 - .8 * min(length, .8)
                    if e not in new or cost < new[e][0]:
                        new[e] = (cost, path + [e])
        best = new
    want = size[-1] * rate; end = len(a) / 16000
    return min(best.items(), key=lambda q: q[1][0] + ((end - q[0] - want) / want) ** 2)[1][1]

media = {}
for x in json.load(open(sys.argv[1], encoding='utf-8'))['media']:
    media[norm(x['prompt'])] = x   # przy powtórkach wygrywa ostatnia

res, missing = {}, []
for n, pars in stops.items():
    flat = [spoken(s) for p in pars for s in p]
    x = media.get(norm(''.join(flat)))
    h = hashlib.sha1(('Zosia' + json.dumps(pars)).encode()).hexdigest()[:10]  # ten sam skrót co w nagraj.py
    if not x:
        o = old.get(n)   # punkt bez zmian zostaje ze starym nagraniem
        if not TRIAL and o and o['h'] == h and os.path.exists(os.path.join(ROOT, o['f'])):
            res[n] = o
        else:
            missing.append(n)
        continue
    res[n] = {'f': f'audio/p{n}.m4a', 'd': round(x['duration_secs']), 'h': h, 'x': (x, flat)}

print('Brakuje punktów:', ', '.join(missing) or 'żadnego')
if missing and not TRIAL:
    sys.exit('Nie podmieniam, dopóki nie ma kompletu.')
with tempfile.TemporaryDirectory() as d:
    for n, r in res.items():
        if 'x' not in r:
            continue
        x, flat = r.pop('x')
        urllib.request.urlretrieve(x['url'], f'{d}/{n}.mp3')
        if x.get('words'):
            # początek zdania = początek słowa, na którym zaczyna się ono w ciągu liter
            pos, starts = 0, {}
            for w in x['words']:
                if w['type'] == 'word' and norm(w['text']):
                    starts[pos] = w['start']; pos += len(norm(w['text']))
            t, pos = [], 0
            for s in flat:
                t.append(round(starts[pos], 2)); pos += len(norm(s))
            if TRIAL:
                diff = [abs(p - q) for p, q in zip(t, from_pauses(f'{d}/{n}.mp3', flat))]
                print(f'p{n}: metoda pauz myli się najwyżej o {max(diff):.2f} s, błędnych zdań {sum(q > .4 for q in diff)}')
        else:
            t = [round(q, 2) for q in from_pauses(f'{d}/{n}.mp3', flat)]
            print(f'p{n}: brak czasów słów, zdania wyznaczone z pauz')
        r['t'] = t
        out = os.path.join(TRIAL or os.path.join(ROOT, 'audio'), f'p{n}.m4a')
        subprocess.run(['afconvert', '-f', 'm4af', '-d', 'aac', '-b', '64000', f'{d}/{n}.mp3', out], check=True)
        print(f'{r["f"]}: {len(r["t"])} zdań, {r["d"]} s, {os.path.getsize(out) // 1024} KB')
if TRIAL:
    json.dump(res, open(os.path.join(TRIAL, 'gaudio.json'), 'w'))
else:
    html = html[:m.start()] + 'const GAUDIO=' + json.dumps(res, separators=(',', ':')) + ';' + html[m.end():]
    open(PAGE, 'w', encoding='utf-8').write(html)
    print('Pamiętaj o nowej wersji CACHE w sw.js')
