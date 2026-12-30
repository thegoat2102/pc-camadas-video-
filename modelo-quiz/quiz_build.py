#!/usr/bin/env python3
"""Quiz de PC (YouTube Shorts).
  python3 quiz_build.py falas    -> gera lines.json a partir de quiz.json
  python3 quiz_build.py tempos   -> gera voices/L.json a partir de voices/dur.json (com 4,3 s de contagem por pergunta)
quiz.json: {"titulo"?, "subtitulo"?, "selo"?, "intro_falada"?, "fim_falado"?, "fim_tela"?: [l1, l2, l3?], "perguntas": [{"tela": ["LINHA 1", "LINHA 2"], "opcoes": ["A", "B", "C"], "certa": 0..2,
  "pergunta_falada": "...", "opcoes_faladas": ["...", "...", "..."] (opcional), "resposta_falada": "...",
  "visual": {"tipo": "ar"|"peca"|"slots"|"sag", "peca": "ram|cpu|gpu|ssd|fonte|fanTopo|fanFrente|placa", "rotulo": "TEXTO DO PINO"}}]}"""
import json, sys
ORD = ['Primeira', 'Segunda', 'Terceira', 'Quarta', 'Quinta']
D_TEASE = '[say playfully, like teasing a friend] '
def falas():
    QZ = json.load(open('quiz.json')); Q = QZ['perguntas']; n = len(Q)
    nums = {3: 'Três', 4: 'Quatro', 5: 'Cinco'}
    L = [{'id': 'l01', 'text': '[say excitedly, like challenging a friend] ' + QZ.get('intro_falada', f'{nums.get(n, n)} perguntas de PC. Acertou todas, você manja mesmo. Valendo!')}]
    for k, q in enumerate(Q):
        op = q.get('opcoes_faladas') or [o.lower() for o in q['opcoes']]
        ordw = 'Última' if k == n - 1 else ORD[k]
        pf = q['pergunta_falada'] if n > 1 else q['pergunta_falada'][:1].upper() + q['pergunta_falada'][1:]
        ask = (f"{ordw}: " if n > 1 else '') + f"{pf} A, {op[0]}. B, {op[1]}. Ou C, {op[2]}."
        L.append({'id': f'l{2 + 2 * k:02d}', 'text': D_TEASE + ask})
        L.append({'id': f'l{3 + 2 * k:02d}', 'text': '[say enthusiastically] ' + q['resposta_falada']})
    L.append({'id': f'l{2 + 2 * n:02d}', 'text': D_TEASE + QZ.get('fim_falado', 'E aí, quantas você acertou? Comenta o número e se inscreve. O nível ultra difícil só sai no episódio das sete da noite, aqui no canal.')})
    import re
    for l in L: l['legenda'] = re.sub(r'\[[^\]]*\]\s*', '', l['text'])
    json.dump(L, open('lines.json', 'w'), ensure_ascii=False, indent=1); print(len(L), 'falas')
def tempos():
    D = json.load(open('voices/dur.json')); n = (len(D) - 2) // 2; asks = {f'l{2 + 2 * k:02d}' for k in range(n)}
    t, L = .35, {}
    for k in sorted(D): L[k] = round(t, 3); t += D[k] + (4.3 if k in asks else .45)
    L['DUR'] = round(t + 1.2, 2); json.dump(L, open('voices/L.json', 'w')); print(L)
{'falas': falas, 'tempos': tempos}[sys.argv[1]]()
