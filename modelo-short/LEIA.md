# modelo-short: Shorts do YouTube em formato livre (roteiros do Orion), visual bancada
Montar a pasta de trabalho: copiar modelo-quiz/{engine.js,common.js,main.js,mix.py,index.html,fonts,logo.png}, modelo/bancada.js e os 3 arquivos daqui.
Por item: lines.json (falas com "legenda"), spec.json (tag, tela por fala, virada, pergunta, final, câmera por fala) e film.js (cena 3D do item; ver exemplo-104).
Render: `KW="palavras chave" bash render_short.sh <pasta> <saida.mp4> < /dev/null` (voz Inworld, 3D, legenda Remotion em y=1720, mix).
O cartão final (pergunta + faixa "ULTRA DIFÍCIL: EPISÓDIO DAS 19H") entra na fala marcada em "pergunta".

## Com o Bob (personagem 2D na cena 3D), desde 01/01/2027
Exemplo completo: exemplo-bob/ (film.js, spec.json, lines.json, placa.json). O render_short.sh põe o Bob sozinho quando o spec tem "pisos".
Campos do spec para o Bob:
- "pisos": [[z, x0, x1, y0, y1]] onde ele pode pisar (placa: z = -0.22; mesa: z = -0.4).
- "pe": {fala: [x, y, z]} ponto do pé em cada fala. O film.js da placa TRAVA o render se o pé ficar a menos de 0,7 de uma peça.
- "alvos": {fala: [x, y, z]} peça que ele aponta.
- "teleporte": [fala] ele estala o dedo e reaparece no "pe" dessa fala (máx. 1, além da entrada pelo teleporte da câmera). Som: eventos "snap" e "zap".
- "aparece": [fala] fala em que a câmera teletransportou: ele já está no ponto, sem andar.
- "placa": "placa.json" e "placa_falas": [falas dentro da placa]: as peças da frente cobrem o Bob.
- "cosmico": true (brilho no contorno). "altura_mundo": 1.9 dentro da placa, 3.0 na mesa. "legenda_y": 1500. "pe_y": 1340, "pe_max": 1380.
- "cam": {fala: [x, y, z, k, tilt, zoom]}: tilt 0,5 e zoom 0,03 (a câmera se aproxima devagar). Dentro da placa, k de 140 a 165 e persp 11 ("bancada": {"persp": 11}).
- placa.json: peças da placa ATX com medidas reais (PLACA-REFERENCIA.md); "hl" acende a peça na fala certa (film.js, tabela HL).
