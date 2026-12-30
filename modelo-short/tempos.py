#!/usr/bin/env python3
# voices/dur.json -> voices/L.json (falas em sequência, respiro curto; o cartão final fica 1,6 s no fim)
import json, sys
D = json.load(open('voices/dur.json')); gap = float(sys.argv[1]) if len(sys.argv) > 1 else .35
t, L = .3, {}
for k in sorted(D): L[k] = round(t, 3); t += D[k] + gap
L['DUR'] = round(t - gap + 1.6, 2); json.dump(L, open('voices/L.json', 'w')); print(L)
