# modelo-short: Shorts do YouTube em formato livre (roteiros do Orion), visual bancada
Montar a pasta de trabalho: copiar modelo-quiz/{engine.js,common.js,main.js,mix.py,index.html,fonts,logo.png}, modelo/bancada.js e os 3 arquivos daqui.
Por item: lines.json (falas com "legenda"), spec.json (tag, tela por fala, virada, pergunta, final, câmera por fala) e film.js (cena 3D do item; ver exemplo-104).
Render: `KW="palavras chave" bash render_short.sh <pasta> <saida.mp4> < /dev/null` (voz Inworld, 3D, legenda Remotion em y=1720, mix).
O cartão final (pergunta + faixa "ULTRA DIFÍCIL: EPISÓDIO DAS 19H") entra na fala marcada em "pergunta".
