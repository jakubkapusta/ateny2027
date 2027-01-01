#!/usr/bin/env python3
"""Nagrywa opisy z sekcji PRZEWODNIK (index.html) do audio/pN.m4a głosem systemowym macOS
i wpisuje do index.html czasy początku zdań (const GAUDIO). Nagrywa tylko zmienione punkty.
Użycie: python3 tools/nagraj.py [głos]      (domyślnie Zosia; lista: say -v '?' | grep pl_PL)"""
import hashlib, json, os, re, subprocess, sys, tempfile, wave
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'index.html')
VOICE = sys.argv[1] if len(sys.argv) > 1 else 'Zosia'
RATE, GAP, GAP_PAR = 22050, .3, .8  # Hz, pauza po zdaniu i po akapicie w sekundach

html = open(PAGE, encoding='utf-8').read()
m = re.search(r'^const GAUDIO=(.*);$', html, re.M)
old = json.loads(m.group(1))

# Podział na zdania musi być identyczny jak gSent() w index.html
def sentences(t):
    return [x.strip() for x in re.findall(r'[^.!?]+[.!?]+[”"]?\s*|[^.!?]+$', t) if x.strip()]

stops, cur = {}, None
for line in html.split('\n### PRZEWODNIK\n')[1].split('\n`;')[0].split('\n'):
    line = line.strip()
    if not line or line[0] in '#!=':
        continue
    if line.startswith('@ '):
        cur = line[2:].split('|')[0].strip(); stops[cur] = []
    else:
        stops[cur].append(sentences(line))

def say(text, out):
    text = re.sub(r'\[\[.+?\|(.+?)\]\]', r'\1', text)  # [[tekst|wymowa]]
    subprocess.run(['say', '-v', VOICE, '-o', out, f'--data-format=LEI16@{RATE}', text], check=True)
    with wave.open(out) as w:
        return w.readframes(w.getnframes())

res = {}
for n, pars in stops.items():
    if not pars:
        continue
    h = hashlib.sha1((VOICE + json.dumps(pars)).encode()).hexdigest()[:10]
    f = f'audio/p{n}.m4a'
    if old.get(n, {}).get('h') == h and os.path.exists(os.path.join(ROOT, f)):
        res[n] = old[n]; continue
    with tempfile.TemporaryDirectory() as d:
        flat = [(s, GAP_PAR if i == len(p) - 1 else GAP) for p in pars for i, s in enumerate(p)]
        with ThreadPoolExecutor(4) as x:
            pcm = list(x.map(lambda a: say(a[1][0], f'{d}/{a[0]}.wav'), enumerate(flat)))
        buf, t = bytearray(), []
        for (_, gap), b in zip(flat, pcm):
            t.append(round(len(buf) / 2 / RATE, 2))
            buf += b + bytes(2 * int(gap * RATE))
        with wave.open(f'{d}/all.wav', 'w') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(bytes(buf))
        subprocess.run(['afconvert', '-f', 'm4af', '-d', 'aac', '-b', '48000', f'{d}/all.wav', os.path.join(ROOT, f)], check=True)
    res[n] = {'f': f, 'd': round(len(buf) / 2 / RATE), 'h': h, 't': t}
    print(f'{f}: {len(t)} zdań, {res[n]["d"]} s, {os.path.getsize(os.path.join(ROOT, f)) // 1024} KB')

html = html[:m.start()] + 'const GAUDIO=' + json.dumps(res, separators=(',', ':')) + ';' + html[m.end():]
open(PAGE, 'w', encoding='utf-8').write(html)
print('Pamiętaj: pliki audio w CORE i nowa wersja CACHE w sw.js')
