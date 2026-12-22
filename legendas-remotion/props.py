#!/usr/bin/env python3
"""Gera public/props.json para a legenda Remotion a partir de um projeto de vídeo.
Uso: python3 props.py <pasta_do_projeto> [palavra-chave ...]
Lê voices/legenda.json (palavras com tempos), voices/L.json ou o `export const L` do film.js, e DUR."""
import json, re, sys, os
P = sys.argv[1]; extra = {w.lower() for w in sys.argv[2:]}
KW = {'pc','fan','fans','ram','fps','gpu','cpu','ssd','hd','fonte','bios','xmp','placa','cabo','vram','temperatura','grau','graus','watts','driver','windows'} | extra
LEG = json.load(open(os.path.join(P, 'voices/legenda.json')))
lj = os.path.join(P, 'voices/L.json')
if os.path.exists(lj): L = json.load(open(lj)); DUR = L.pop('DUR', None)
else:
    src = open(os.path.join(P, 'film.js')).read()
    L = {k: float(v) for k, v in re.findall(r"(l\d+)\s*:\s*([\d.]+)", re.search(r"export const L = \{([^}]*)\}", src).group(1))}
    DUR = float(re.search(r"export const DUR = ([\d.]+)", src).group(1))
DURS = json.load(open(os.path.join(P, 'voices/dur.json'))) if os.path.exists(os.path.join(P, 'voices/dur.json')) else {}
def clean(s): return re.sub(r"[^\wÀ-ú%°]", "", s.lower())
groups = []
for lid in sorted(L, key=lambda k: L[k]):
    t0, cur = L[lid], []
    ws = LEG.get(lid, [])
    def push():
        if cur: groups.append({'id': lid, 'words': [{'s': w[0], 'a': t0 + w[1], 'b': t0 + w[2], 'kw': clean(w[0]) in KW or bool(re.search(r"\d", w[0]))} for w in cur]})
    for w in ws:
        n = len(' '.join(c[0] for c in cur))
        if cur and (len(cur) >= 3 or n + 1 + len(w[0]) > 16): push(); cur = []
        cur.append(w)
        if re.search(r"[.?!]$", w[0]): push(); cur = []
    push()
for i, g in enumerate(groups):
    g['t0'] = g['words'][0]['a'] - .05
    nx = groups[i + 1] if i + 1 < len(groups) else None
    end = L[g['id']] + DURS.get(g['id'], 0)
    g['t1'] = nx['words'][0]['a'] - .05 if nx and nx['id'] == g['id'] else max(g['words'][-1]['b'] + .3, end + .2)
last = max(L, key=lambda k: L[k])
for g in groups:
    if g['id'] == last and len(L) > 3: g['y'] = 1600  # cartão final: legenda mais baixa
out = {'dur': DUR, 'width': 1080, 'height': 1920, 'y': 1350, 'groups': groups}
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'public'), exist_ok=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'public/props.json'), 'w'), ensure_ascii=False)
print(len(groups), 'grupos,', DUR, 's')
