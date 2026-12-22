# Análise de virais com a skill Watch (21/12)

Fonte: yt-dlp + quadros dos primeiros segundos. Números = views na data da coleta.

## TikTok (5 analisados)
| Views | Curtidas | Conta | Gancho (o que aparece no 1º segundo) |
|---|---|---|---|
| 3,7 mi | 382 mil | jaystechlife | "Turning on my pc that has 22 fans": PC branco apagado, 1 linha de texto com NÚMERO, em ~2 s acende tudo em RGB. Vídeo de 10 s (loop). |
| 483 mil | 38 mil | tosemkit | Print de COMENTÁRIO na tela ("monta um PC de 2000 mil pra 2025 pfv") e rosto. Responde com valor concreto (R$ 2.000). |
| 415 mil | 40 mil | carterpcs | Rosto bem perto + "Come fix my PC fans that don't spin". Legenda palavra por palavra com destaque amarelo. |
| 393 mil | 45 mil (11%) | tjgamingbr_ | "Nunca mais eu compro essa memória RAM 🥺": arrependimento ou perda, mostrando o PC aberto. |
| 122 mil | 11 mil | metapcsonline | "POV: WAY TOO MUCH RGB": humor, com o texto grande no topo. |

## YouTube longos (títulos que puxam)
- "AS FANS do seu PC podem estar INSTALADAS ERRADAS!! 🤔😱" (739 mil). Abertura fraca ("oi galera"); quem segura é o título com dúvida e a palavra ERRADAS.
- "Testar fonte queimada com CLIPS de papel" (804 mil). Mostra a peça e, em ~10 s, o objeto inusitado (clipe).
- "PC gamer completo SHOPEE vs MERCADO LIVRE" (1,7 mi). Formato BATALHA, com a caixa entrando na cena em 15 s.
- "Confiei no ChatGPT pra montar meu PC" (983 mil). Cortes rápidos e cinematográficos já no segundo 0.

## Padrões para o PC em Camadas
1. Revelação em 1–2 s: 3D apagado, depois acende ou explode (antes/depois). Número no texto do topo.
2. "Respondendo comentário": print do comentário na tela + resposta em 3D. Encaixa na série "e no meu caso?".
3. Legenda curta com a palavra-chave em amarelo.
4. Emoção de perda ou arrependimento no gancho ("nunca mais...", "joguei dinheiro fora").
5. Longos: BATALHA (A vs B), objeto inusitado e título com ERRADO ou dúvida + emoji 🤔😱.

## Limites
- Instagram: sem busca sem login. Só abre reel com link (o Orion manda os links).
- YouTube bloqueou depois de alguns vídeos ("confirm you're not a bot"). Dá para analisar poucos por vez.
- Vídeo sem legenda: só imagem, sem fala.

## Referência de 3D: @linkipite "Monter un PC gamer en 8 pièces" (8,2 mi views, 1m54s) — visto em 22/12
O que ele tem e o nosso ainda não:
1. Cenário de bancada: parede de painel perfurado com ferramentas, tapete de corte azul com grade e régua numerada, mesa de madeira.
2. Câmera em perspectiva que chega muito perto (macro): a peça enche a tela; cada passo é um close.
3. Hardware escuro e realista: placa-mãe preta com textos impressos (F_PANEL, SYS_FAN, USB 2, M.2 2280), logo na placa, "AMD RYZEN" no processador, parafusos com fenda em cruz, cabos trançados, slots numerados 1–4 com bolinhas.
4. Etiquetas em pílula colorida com linha (verde, roxa, vermelha), uma cor por tipo de informação.
5. Tela de BIOS recriada em 2D com número grande (4800 → 6000 MT/s) para mostrar o resultado.
6. Legenda em 1 linha, palavra-chave em amarelo (igual à nossa nova).
O motor deles é 3D em perspectiva (provavelmente Blender); o nosso é isométrico em código. Dá para trazer 1, 3, 4, 5 e parte do 2 (zoom alto e closes) sem trocar de motor.
