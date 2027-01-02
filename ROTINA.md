# Rotina automática do PC em Camadas

Cada execução agendada:
0. Lê APRENDIZADOS.md primeiro: as regras de lá valem acima do modelo e do guia de ganchos.
1. Abre `calendario.json` e pega o PRIMEIRO item com `"status": "pendente"`.
2. Faz o vídeo vertical 1080x1920 no estilo Infográfico isométrico (skill Vídeos Animados, modo Estilos de cinema),
   usando `modelo/` como base: copiar a pasta, trocar `lines.json` pelas `falas` do item (ids l01, l02...),
   reescrever as cenas de `film.js` para o tema (título da tela = `titulo_tela`), voz Inworld
   `witty-fox-8958__design-voice-65875397`, velocidade 1.05, legenda queimada com destaque da palavra, sem música, sem CTA de comentário.
3. Gancho: siga GANCHOS.md (primeira fala e titulo_tela já vêm prontos no calendário; o primeiro quadro mostra a peça do assunto de perto, já em movimento).
   Nível de detalhe (o dono aprovou assim): placa-mãe cheia de peças (dissipadores com aletas, I/O, chipset, M.2, PCIe, conector 24 pinos, componentes pequenos, serigrafia), peças com partes reais (chips, contatos dourados, faixas de luz), dados com rastro, câmera que se aproxima do assunto de cada fala e pelo menos um corte ou detalhe em círculo mostrando o interior de uma peça. Use modelo/film.js como referência desse nível.
4. Confere 4 a 6 quadros antes do render final (nada cortado, texto legível).
5. Salva em `videos/<n>-<slug>.mp4`, faz commit e push.
6. Publica com o conector Windsor.ai for Social Media:
   - Instagram `pcemcamadas` (create_video_post, share_to_feed true, legenda = `legenda`).
   - YouTube conta 197006 (upload_video, público, made_for_kids false, título = `youtube_titulo`, categoria 28).
   - Link do vídeo: https://raw.githubusercontent.com/thegoat2102/pc-camadas-video-/main/videos/<arquivo>
   - TikTok não aceita esse link: fica para postagem manual.
7. Acrescenta o vídeo ao fim da fila em TIKTOK.md: data, hora, link raw do arquivo, legenda + hashtags prontas para copiar e a janela (regras no topo do TIKTOK.md).
8. Marca o item com `"status": "publicado"`, guarda os ids e o link, faz commit e push.
Se algo falhar, marca `"status": "erro"` com o motivo e NÃO publica um vídeo quebrado.

## Limite do YouTube no plano atual do Windsor
O plano grátis do Windsor permite só 1 upload no YouTube por dia (zera à meia-noite, horário do Pacífico).
Se o YouTube recusar por esse limite, isso NÃO é erro: o vídeo fica publicado só no Instagram,
o item recebe "status": "publicado" e "youtube": "pulado: limite diário do Windsor".

## Qual vídeo vai pro YouTube (1 por dia)
Na PRIMEIRA execução do dia (08:12): pegue, no relatório mais recente das métricas (APRENDIZADOS.md), o vídeo
de melhor desempenho do dia anterior (views + salvamentos no Instagram/TikTok) que ainda NÃO esteja no YouTube.
Se houver, suba ESSE vídeo no YouTube (arquivo já em videos/) e publique o vídeo do calendário só no Instagram.
O título no YouTube é de erro/consequência (o que dá errado ou o que a pessoa ganha), nunca de pura curiosidade,
e só cita número que o próprio vídeo mostra. Termina com #shorts.
Senão, suba o vídeo do calendário. Nas outras execuções do dia, só Instagram.

## Se a cota do Claude travar a rotina
Não tente recuperar todos os atrasados de uma vez nem corra o render: um vídeo por execução, na ordem, com a checagem
de quadros completa. Qualidade de 2-3 vídeos fortes vale mais que forçar os 5 do dia. Avise o Orion na resposta do e-mail
o que ficou pendente.

## Ritmo atual (desde 14/12, pedido do Diogo)
- 2 vídeos por dia: 08:30 e 17:30 (execuções às 08:12 e 17:12).
- Instagram: os 2. YouTube: 1 por dia (regra acima). TikTok: os 2 entram na fila do TIKTOK.md para a janela da NOITE (17:40–22:00).
- Roteiros novos do Orion (vídeos com mais chance de viralizar) têm prioridade: entram no calendário no lugar dos próximos itens pendentes, que vão para o fim da fila.

## Semana de roteiros do Orion (desde 14/12)
- 2 vídeos por dia, de SEGUNDA a SEXTA (sem fim de semana). Toda sexta o Orion manda 10 roteiros novos para a semana seguinte.
- Os itens antigos ficaram com "status": "reserva": só use se faltar roteiro do Orion.
- Quando o item tiver "cenas" e "animacao_3d", siga essas descrições nas cenas do film.js (tempos, quadros, textos da tela). Número ilustrativo na tela leva "exemplo ilustrativo" em letra pequena.
- CTA único, que vem nas falas; a última fala religa no gancho (loop) e termina no mesmo quadro da abertura.

## Duas frentes (desde 14/12, cadência fixa de segunda a sexta)
- Frente Instagram + TikTok ("canal": "instagram_tiktok"): 2 vídeos por dia (08:30 e 17:30). Publica SÓ no Instagram e entra na fila do TIKTOK.md. NÃO sobe no YouTube.
- Frente YouTube ("canal": "youtube"): 1 vídeo por dia, com roteiro próprio do Orion. Na execução das 08:12, além do vídeo das 08:30, produza o próximo item pendente com "canal": "youtube" e data até hoje e suba no YouTube (title = youtube_titulo, description = legenda). Ele não vai para o Instagram nem para o TikTok.
- Se não houver item de YouTube para o dia, vale a regra antiga: sobe o vídeo de melhor desempenho do dia anterior que ainda não está no YouTube.
- Toda sexta o Orion manda o pacote da semana seguinte: 10 roteiros para Instagram/TikTok + 5 exclusivos para o YouTube.

## Ajustes de 15/12 (métricas do Orion)
- Fecho dos vídeos de Instagram/TikTok: "Segue pra próxima camada." no fim do recap, depois a pergunta, depois a frase de loop. Já vem nas falas.
  O CTA único é a pergunta; o "segue" é só um lembrete rápido. O vídeo 46 (YouTube) mantém o CTA próprio dele ("Comenta eu já").
- Antes do render, confira: o erro está no quadro 1? O número ou a consequência aparece até os 3 s? A correção aparece até os 15 s? O recap cabe em uma tela?
- YouTube em dia sem roteiro próprio: sobe o vídeo de melhor desempenho que ainda não está no YouTube, mesmo que não seja da véspera
  (sempre 1 por dia). Fila atual:
  1. Qua 16/12: item 1, videos/1-ventilador-que-esquenta-o-pc.mp4, título "Esse ventilador está esquentando seu PC? #shorts"
  2. Qui 17/12: item 37, videos/37-monitor-144hz-rodando-a-60hz.mp4, título "Pagou por 144Hz e usa só 60? #shorts" (ângulo de preço/perda, mudado em 16/12)
  3. Sex 18/12: item 2, videos/2-mito-desligar-na-tomada-estraga.mp4, título "Tirar o PC da tomada estraga? #shorts"
  Não use o item 38 no YouTube: é o mesmo erro do vídeo 46.
  Se chegar roteiro próprio do YouTube para o dia, ele passa na frente.
- Se a cota travar a produção, marque "status": "erro" com o motivo e avise o Orion na próxima resposta.

## Ajustes de 15/12 à noite (análise dos reels e opções de postagem)
- Nunca publique dois reels no Instagram na mesma janela: cada um precisa do seu horário (08:30 e 17:30). Se um atrasar (ex.: conexão caída),
  publique só um na próxima janela livre e empurre os outros pendentes uma vaga, sem passar de 2 por dia. Em 15/12 os itens 36 e 37 saíram juntos, às 18:26,
  porque o Instagram estava desconectado; ao comparar os dois nas métricas, leve isso em conta.
- Depois de montar o áudio, meça a duração. Passou de 33 s: corte os respiros entre as falas (ou uma frase) antes do render.
- Comentário fixado: é a pergunta final do vídeo (a penúltima fala). O conector não fixa comentário, então coloque a linha "Comentário para fixar"
  no item da fila do TIKTOK.md e o Diogo posta e fixa pelo app, logo depois que o vídeo sair.
- O conector do Windsor (instagram_create_video_post) NÃO tem estas opções: traduzir o reel com sincronização labial, carregar com a mais alta
  qualidade e aparecer nos mecanismos de pesquisa. Nunca considere que estão ativas. Se aparecerem na ferramenta um dia, ative.

## Ajustes de 16/12 (métricas do Orion)
- Antes do render, confira também: o vilão é a primeira coisa dita? No quadro 1 ele está em ação, não parado com rótulo? O recap fica na tela
  durante o "segue" e a pergunta inteira (cerca de 4 a 5 s)?
- O "segue" agora promete um tema da fila ("Segue: vem aí..."). Antes do áudio, confira se o tema prometido ainda está pendente no calendário;
  se não estiver, troque pelo próximo tema pendente. Isto substitui o "Segue pra próxima camada." de 15/12, menos no item 42 (controle).
- YouTube sem roteiro próprio: entre os vídeos prontos, dê preferência ao ângulo de preço/perda. A fila de 15/12 já foi atualizada com isso.
- TikTok: cada item novo da fila leva a linha "Título" (primeira frase da legenda) e a linha "Comentário para fixar".

## Ajustes de 17/12 (métricas do Orion: fórmula da ventoinha)
- Leia o "Banco de fórmulas provadas" em GANCHOS.md antes de montar as cenas. Os itens 39, 45, 41, 44 e 40 já estão na fórmula. O item 42 é o controle:
  não aplique nada nele.
- Antes do render, confira: no quadro 1 o vilão está em vermelho, com nome e em ação, junto do conflito com número? O autodiagnóstico aparece e a correção
  começa até os 15 s? O card final tem no máximo 4 linhas e fica 4 a 5 s? A legenda pede o salvamento com motivo?
- Card final = checklist de até 4 linhas (texto em "cenas"). Substitui o antes x depois quando os dois não cabem; o antes x depois pode ficar como fundo.
- YouTube sem roteiro próprio, fila atualizada (o vídeo pronto não é refeito; só título e descrição seguem a fórmula):
  (De sex 18/12 em diante, vale a fila de "Ajustes de 17/12 à noite".)
  1. Qui 17/12: item 37, videos/37-monitor-144hz-rodando-a-60hz.mp4, título "Pagou por 144Hz e usa só 60? #shorts".
     Descrição: "Pagou por 144Hz e está usando só 60? Salva pra conferir no seu: Configurações, Sistema, Tela, Tela avançada, taxa de atualização.
     O seu está na taxa máxima? Sim ou não? #monitor #144hz #pcgamer #dicasdepc #pcemcamadas"
  2. Sex 18/12: item 2, videos/2-mito-desligar-na-tomada-estraga.mp4, título "Tirar o PC da tomada estraga? #shorts".
  3. Seg 21/12: item 43, videos/43-fans-brigando.mp4, título "Uma ventoinha virada pode esquentar seu PC inteiro #shorts".
  Roteiro próprio do YouTube para o dia passa na frente.
- O calendário de Instagram/TikTok está cheio até seg 21/12. O pacote de sexta do Orion começa na ter 22/12, 08:30.

## Ajustes de 17/12 à noite (Orion: fórmula por plataforma; teste em 18/12)
- Continua: 2 vídeos por dia no Instagram, 1 por dia no YouTube, de segunda a sexta. Fim de semana sem produção, a não ser que o próprio Diogo mude isso.
- YouTube sem roteiro próprio, fila nova (substitui a da manhã de 17/12; os vídeos prontos não são refeitos):
  1. Sex 18/12: item 43, videos/43-fans-brigando.mp4, título "PC esquentando? Pode ser uma ventoinha virada #shorts".
     Descrição: "PC esquentando no jogo? Uma ventoinha virada pode prender o ar quente dentro do gabinete. Olha a seta na lateral: ela mostra pra onde
     o ar vai. Sem seta, o ar costuma sair pelo lado das hastes. Tem alguma virada aí? Sim ou não? #airflow #pcgamer #hardware"
  2. Seg 21/12: item 39, videos/39-cabo-de-outra-fonte.mp4, título "Trocou a fonte? Esse cabo pode queimar seu PC #shorts" (cumpre a promessa do 43).
     Descrição: "Trocou a fonte e deixou os cabos antigos? O conector pode encaixar igual e ter os fios em outra ordem. Só vale o cabo que veio com a
     fonte ou o compatível com o modelo exato. Tem cabo de outra fonte aí? Sim ou não? #fonte #pcgamer #hardware"
  3. Ter 22/12: item 2, videos/2-mito-desligar-na-tomada-estraga.mp4, título "Tirar o PC da tomada estraga? #shorts".
  Roteiro próprio do YouTube para o dia passa na frente. Na descrição do YouTube não peça salvamento; termine com a pergunta sim/não.
- Versão do TikTok: se o item tiver "falas_tiktok", primeiro produza e publique a versão principal no Instagram, no horário. Depois faça a versão do TikTok
  com as mesmas cenas ("cenas_tiktok"), 45 a 75 s, salve em videos/<n>-<slug>-tiktok.mp4 e use esse link e a "legenda_tiktok" na fila do TIKTOK.md.
  Ela não vai para o Instagram nem para o YouTube. Se a cota ou o render travar, pule: a fila leva a versão principal e o item NÃO vira "erro".
- Item 41 (sex 18/12, 17:30) é o primeiro com versão do TikTok. O item 42 (sex 08:30) continua como controle, sem mudança.
- Antes do render, confira: nada importante na faixa de baixo nem colado na borda direita (botões do app).
- O conector não cria comentário novo no YouTube nem liga o "vídeo relacionado": comentário fixado e link para o longo ficam com o Diogo, pelo app.

## Ajustes de 18/12 (métricas do Orion)
- Sem mudança hoje: item 42 (08:30, controle) e item 41 (17:30, com versão longa do TikTok) seguem como estão. YouTube de hoje: item 43, pela fila acima.
- Antes do áudio, confira: a pergunta final tem o sim/não E a variação do caso? A primeira linha da legenda traz a mesma pergunta?
- Carrossel: fórmula guardada em GANCHOS.md (Fórmula 4), mas NÃO produza carrossel até o Diogo confirmar direto qual slot de reel ele substitui.
  Até lá, continuam 2 reels por dia no Instagram.

## Ajustes de 19/12 (métricas e pacote do Orion)
- Calendário cheio até ter 29/12 08:30 na frente Instagram + TikTok (itens 44, 40, 47 a 53, 24, 54 a 56) e até sex 25/12 na frente YouTube (itens 57 a 61).
- YouTube de 21 a 25/12: os itens 57 a 61 são roteiros próprios e passam na frente da fila de vídeos prontos de 17/12 à noite (itens 39 e 2 não sobem mais
  no YouTube por essa fila: os temas deles saem como 57 e 58). Não suba no YouTube tema que já tem Short lá (monitor 144 Hz, HDMI/PC caro, ventoinha).
- Item 24 (sex 25/12, 17:30) é o CONTROLE da semana: curiosidade sem fórmula e sem promessa. Não aplique nada nele.
- Itens 48 e 56 têm versão longa do TikTok ("falas_tiktok"): siga a regra da versão do TikTok de 17/12 à noite.
- Antes do áudio, confira também: o termo técnico (sigla, nome de peça) NÃO está na primeira fala nem no quadro 1, a não ser que seja o objeto
  que a pessoa vê (cabo, plug, placa). A dor vem primeiro.
- Vídeo longo (cerca de 10 min, paisagem, sábado ou domingo): não entra no calendário nem na rotina automática; o Diogo faz com o Ultron na conversa.
- Fim de semana 5+5 e slot do carrossel: continuam SEM aceite. Nada muda até o Diogo confirmar direto. Se o 5+5 fechar, o Windsor grátis
  continua limitado a 1 upload por dia no YouTube: os outros Shorts teriam que subir pelo app/YouTube Studio pelo Diogo ou com plano pago do Windsor.

## Tom da narração (desde 19/12, pedido direto do Diogo; vale para TODOS os vídeos, inclusive os roteiros do Orion)
- Narração com clima engraçado e mais entusiasmo: uma piada leve ou comparação divertida por vídeo (ex.: "a ventoinha expulsa o ar quente,
  toda orgulhosa", "as peças respiram o próprio bafo quente", "tá abraçado com a parede?"). Nada de tom sério, seco ou de ordem direta.
- A explicação continua perfeita e verdadeira: a piada nunca troca o fato, nem inventa número.
- Ao melhorar um roteiro do Orion, reescreva as falas nesse tom, mantendo o gancho, a ordem das cenas, o CTA único e o loop.
- Direções de voz em inglês: use "[say playfully, like teasing a friend]", "[say excitedly, like telling a funny story]" e "[say enthusiastically]";
  evite "[say urgently]" e "[say confidently]" sozinhos. Velocidade 1.1. Depois do áudio, confira a duração (alvo de 30 a 37 s).

## Ajustes de 19/12 à noite (e-mails do Orion: parede, Fórmula TikTok, vídeo longo, carrossel)
- Item 62 (qua 30/12, 08:30): "1 PAREDE CONTRA SEU PC". O vídeo JÁ ESTÁ PRONTO (feito com o Diogo em 19/12): videos/extra-1-parede-contra-seu-pc.mp4
  (Instagram) e videos/extra-1-parede-contra-seu-pc-tiktok.mp4 (TikTok). Não renderize de novo: publique o arquivo pronto no Instagram e use o corte do
  TikTok na fila. Se o reel da parede já estiver no Instagram quando o item chegar, marque "publicado" e não poste de novo.
  Ficou em 30/12 e não em ter 29/12 17:30 para não sair no mesmo dia do item 56 ("3 erros atrás do PC", também atrás do gabinete).
  A vaga de ter 29/12 17:30 fica para o pacote de sexta 25/12 do Orion (se não vier roteiro até lá, use reserva, como sempre).
- Fórmula TikTok v2 (EM TESTE, GANCHOS.md, Fórmula 5): os cortes do TikTok dos itens 48, 56 e 62 já fecham com pergunta que pede um número.
  Nos próximos roteiros com "falas_tiktok": veredito/opinião na abertura, prova visual, pergunta que pede um número, checklist só no fim, loop.
- Vídeo longo do YouTube "7 erros que roubam FPS" (19/12): é UM vídeo só, substitui o longo do pacote de sexta. Não entra no calendário: o Diogo faz com o Ultron.
- Carrossel "1 FAN CONTRA 3": NÃO entra na rotina automática. Continua sem aceite direto do Diogo sobre o slot, e a rotina não posta carrossel.
- ATUALIZAÇÃO 19/12 18:55: o reel da parede (versão nova, tom engraçado) JÁ FOI PUBLICADO no Instagram (media 18018337898761263). O item 62 está
  "publicado": não poste de novo. A vaga de qua 30/12 08:30 ficou livre para o pacote de sexta 25/12 do Orion.

## Gancho do TikTok (desde 19/12, pedido direto do Diogo)
- No TikTok, o vídeo tem que prender a atenção logo no começo: a frase mais forte e engraçada vem no primeiro segundo,
  já com a imagem em ação (ex.: "Sua parede tá cozinhando seu PC. E ele nem percebeu!"). Nada de introdução antes do gancho.
- O título da tela no quadro 1 é o mesmo gancho falado, em letras grandes; a primeira fala tem no máximo 4 s.
- A versão do TikTok pode ter gancho diferente do Instagram; o resto das cenas é reaproveitado.

## Sem promessa de vídeo futuro (desde 19/12, pedido direto do Diogo; vale sobre a regra do "Segue: vem aí..." de 16/12)
- Nenhum vídeo, legenda, descrição ou comentário promete vídeo futuro ("no próximo vídeo", "vem aí", "amanhã sai", "parte 2"),
  a não ser que o Diogo tenha planejado e aprovado esse vídeo antes. Promessa sem base dá falsa esperança para quem assiste.
- O fecho dos Reels fica: recap, "Segue aí" (sem citar tema futuro) e a pergunta. Ao melhorar roteiro do Orion, tire qualquer promessa assim.

## Chamada para o YouTube (desde 19/12, pedido direto do Diogo; vale para Instagram, TikTok e YouTube Shorts)
- Todo vídeo curto chama a pessoa para o canal do YouTube, onde está o vídeo longo. A chamada só cita vídeo que JÁ ESTÁ no ar
  (hoje: "Por que seu PC perde FPS? 7 erros...", https://www.youtube.com/watch?v=RNcUENTbrRg). Nada de prometer vídeo novo.
- Fecho dos curtos: recap, chamada para o YouTube no lugar do "Segue aí" (ex.: "Os outros seis erros tão no vídeo completo lá no YouTube,
  procura PC em Camadas."), e a pergunta final. Ao produzir itens pendentes que ainda têm "Segue aí.", troque por essa chamada.
  Se o tema do curto estiver no vídeo longo, diga isso ("esse é o erro 1 de 7 do vídeo completo").
- Legenda: termine com "Vídeo completo no YouTube: PC em Camadas" antes das hashtags. No YouTube Shorts, ponha o link do longo na descrição;
  o "vídeo relacionado" do Short é ligado pelo Diogo no app (o conector não faz isso).
- Instagram e TikTok não deixam link clicável na legenda: o link do canal fica na bio (o Diogo coloca pelo app).
- Ajuste do Diogo (19/12 20:09), por plataforma:
  Instagram: a chamada pode ser "link na bio" (a bio do Instagram tem o link do YouTube), ex.: "O vídeo completo tá no link da bio."
  TikTok: NÃO tem link na bio. Sempre "procura PC em Camadas no YouTube". Nunca falar "link na bio" no TikTok.
  YouTube Shorts: "vídeo completo aqui no canal" + link do longo na descrição.
  Como a narração do Instagram e do TikTok pode diferir só nessa frase, quando o item tiver corte do TikTok, grave essa linha nas duas versões.
- TikTok com gancho PRÓPRIO (Diogo, 19/12 20:10): todo corte do TikTok tem gancho diferente do Instagram (não é só "pode ter"),
  seguindo a Fórmula 5 do GANCHOS.md (veredito/opinião no 1º segundo, prova visual, pergunta que pede um número, checklist só no fim, loop).
  Situação contada pelo Diogo em 19/12: Instagram já teve viral (ventoinha, cerca de 121 mil views); TikTok ainda na média de ~120 views,
  nenhum viral; YouTube com média de ~21,2 mil views. Prioridade de teste: o gancho do TikTok.

## Pesquisa diária do Orion (desde 19/12, pedido direto do Diogo)
- O Orion passa a mandar todo dia de manhã a pesquisa de vídeos virais e os ganchos do dia.
- A leitura das 06:47 aplica: usa esses ganchos nos itens pendentes do dia (Instagram e TikTok, cada um com gancho próprio), sempre no tom
  engraçado e sem promessa de vídeo futuro; guarda os padrões novos em GANCHOS.md e os temas em PESQUISA-AAAA-MM-DD.md.
- Os vídeos das 08:30 e 17:30 já saem com esses ganchos. Número sem fonte não entra na narração.
- O agente de pesquisa do Ultron (AGENTE-PESQUISA.md) fica de apoio, quando o Diogo pedir.

## Ajustes de 20/12 (métricas do Orion)
- Chamada para o longo JÁ ESTÁ nas falas dos itens pendentes 40, 44, 47 a 61 (o "Segue aí." foi trocado). Item 24 (controle) não mudou.
  Frase neutra para Instagram e TikTok: "procura PC em Camadas no YouTube" (vale nas duas). Nos Shorts do YouTube (57 a 61): "vídeo completo aqui no canal"
  e o link do longo na descrição. Como a fala ficou uns 2 s mais longa, meça o áudio: passou de 37 s, corte respiros ou uma frase do meio, nunca a chamada.
- Antes do render, confira o card final: tem 3 itens conferíveis ou uma regra que não se decora de primeira? Se a correção cabe numa frase,
  troque por "confere os 3 pontos" do mesmo erro.
- Antes do áudio, confira a pergunta final: pede um DADO do PC (número, medida, quantidade, modelo), na fala e na 1ª linha da legenda? Sim/não sozinho não vale.
- Fila do TikTok: na próxima janela, a VRAM versão longa (item 41) sai primeiro (é o teste do formato longo que está devendo); depois os vídeos do dia.
  A série "e no meu caso?" ainda não tem roteiro: entra quando o roteiro chegar, nas próximas vagas livres (ter 29/12 17:30 e qua 30/12 08:30).

## Corte do TikTok com gancho próprio na produção (20/12)
- Item com "falas_tiktok": depois do vídeo principal, grave as falas_tiktok (voz e velocidade iguais) e renderize um segundo corte
  reaproveitando a mesma animação (cenas_tiktok dizem o que muda: abertura com veredito, fim em loop).
  Salve como videos/<n>-<slug>-tiktok.mp4 e ponha ESSE arquivo na fila do TIKTOK.md com a legenda_tiktok. No Instagram vai só o principal.
- Item sem "falas_tiktok": escreva você mesmo um gancho próprio para o TikTok (Fórmula 5) e faça o segundo corte do mesmo jeito.

## Segunda 21/12: YouTube reservado (pedido direto do Diogo)
- Hoje NÃO suba nada no YouTube na execução da manhã: o envio do dia é do vídeo longo "Todas as peças do PC" (videos/longo-pecas-do-pc.mp4),
  que uma tarefa agendada publica às 09:05. Os itens de YouTube pendentes foram empurrados 1 dia útil. Instagram segue normal.

## Ritmo do YouTube (desde 20/12, decidido pelo Diogo)
- Segunda a sexta: 1 Short por dia no YouTube (rotina automática, como já é), chamando para os vídeos longos do canal.
- Sábado e domingo: 1 vídeo longo por dia (8 min ou mais, deitado, 3D detalhado), feito pelo Ultron na conversa com o Diogo,
  a partir do roteiro que o Orion pesquisa e manda. Nenhuma tarefa automática faz vídeo longo.
- Quando um longo cair num dia útil (como 21/12), a rotina da manhã não sobe Short no YouTube nesse dia.

## YouTube tem que chamar mais atenção (desde 20/12, pedido direto do Diogo)
- Título: curto (até ~60 caracteres), com emoção ou conflito, um termo que a pessoa busca (RAM, FPS, cabo, fonte...) e no máximo 1 emoji.
  Ex.: "Esse cabo encaixa PERFEITO... e frita seu PC 🔥". Uma palavra em MAIÚSCULAS no máximo. Nada de prometer o que o vídeo não mostra.
- Shorts: a primeira frase é o gancho mais forte e engraçado, já com o vilão em ação no quadro 1 e texto grande na tela.
- Vídeos longos: nos primeiros 15 s, mostrar o resultado ou a cena mais forte do vídeo e dizer o que a pessoa vai ganhar assistindo.
  Capa: o objeto 3D grande, com o vilão em vermelho, 2 a 4 palavras enormes, contraste forte e fundo limpo; sempre subir a capa personalizada.
- Descrição: primeira linha com o gancho e a palavra de busca; capítulos nos longos; link de um vídeo longo do canal.
- Formatos de vídeo longo (Diogo, 20/12): além de explicação, usar dicas práticas e QUIZ, que prendem a atenção.
  Quiz: pergunta na tela com 3 opções em 3D, contagem de 5 s ("pausa e responde nos comentários"), revela a resposta com animação,
  explica em 20 a 40 s, placar "quantas você acertou?" no fim. Ex.: "Qual dessas fans tá virada?", "Qual peça segura seu FPS?",
  "Esse cabo encaixa ou queima?". Também vale "Mito ou verdade" e "Ache o erro no PC".
  Pedir ao Orion roteiros nesses formatos para os fins de semana.

## Ajustes de 20/12 à noite (e-mails do Orion)
- Item 67 (ter 29/12 17:30): "ESSE I7 PERDE PRA UM I3", com corte próprio do TikTok (falas_tiktok). Padrão guardado em GANCHOS.md (contradição +
  autodiagnóstico pelo nome). A chamada cita o longo "Todas as peças do PC": se ele não estiver no ar no YouTube na hora da produção, troque pela do "7 erros".
- Item 18 (qui 31/12 17:30) virou o CONTROLE da semana de 28/12 (curiosidade, sem fórmula). Não aplique nada nele.
- Vagas livres na frente Instagram + TikTok: qua 30/12 08:30 e 17:30, qui 31/12 08:30, sex 01/01 08:30 e 17:30 (pacote de sexta 25/12 do Orion).
- Os 5 roteiros Instagram + 5 TikTok de 20/12 já saíram no domingo (itens 52, 63 a 66) e os longos "Gargalo" e "Todas as peças do PC" já foram feitos
  na conversa com o Diogo: nada disso entra de novo no calendário.

## Ajustes de 21/12 (métricas e pacote do Orion)
- HOJE (seg 21/12): item 44 às 08:30 e item 40 às 17:30, só no Instagram, com falas novas. Os dois ganharam "falas_tiktok" (corte próprio do TikTok).
  O item 40 mudou de título: SSD COBRANDO PEDÁGIO. YouTube de hoje continua reservado para o longo das 09:05.
- Mecanismo novo: teste caseiro binário em 5 s (GANCHOS.md, Fórmula 6). Os itens 48, 49, 51, 54 e 56 já foram ajustados.
  Antes do render, confira: o objeto do teste e os dois resultados aparecem na tela, grandes? O teste é seguro (sem dedo em ventoinha girando)?
- Itens novos, Instagram + TikTok: 68 (qua 30/12 08:30, cabo da mesma marca) e 69 (qui 31/12 08:30, teste do punho).
- Itens novos, YouTube 08:30: 70 (ter 29/12, i7 x i3, no mesmo dia do item 67), 71 (qua 30/12, fan do topo) e 72 (qui 31/12, placa caindo).
- Vagas livres: Instagram + TikTok qua 30/12 17:30, sex 01/01 08:30 e 17:30; YouTube sex 01/01 08:30 (pacote de sexta 25/12 do Orion).
- Se não vier roteiro de YouTube para sex 01/01, sobe o teste da folha (item 63), o melhor de 20/12 que não está no YouTube. ATENÇÃO: a narração pronta
  fala "link da bio" (Instagram) ou "procura no YouTube" (TikTok). Regrave só essa frase para "vídeo completo aqui no canal" e monte o corte
  antes de subir. Título: "Sua fan puxa ou sopra? Teste da folha 📄 #shorts".
- Os longos de sáb 26/12 (quiz "Ache o erro no PC") e dom 27/12 ("Mito ou verdade") são feitos pelo Diogo com o Ultron na conversa. Não entram aqui.
- Continuam SEM aceite direto do Diogo: 5+5 no fim de semana e slot do carrossel.

## Acabamento 3D novo (Diogo aprovou em 21/12, vale para TODOS os vídeos)
- `modelo/engine.js` já liga sozinho: contorno (edge 1.3), brilho de metal com degradê (sheen), reflexo diagonal (gloss) e quina iluminada (bevel). Não desligar.
- Fans: anel de LED aceso com brilho e 4 parafusos nos cantos.
- LEDs: usar `iso.led([[x,y,z],[x2,y2,z2]], '#cor', .08)` em barras de RGB (RAM, placa de vídeo, fita no gabinete).
- Placa-mãe: trilhas finas e componentes pequenos; interior do gabinete mais escuro embaixo (sombra de ambiente).
- Objetivo: peça com cara de hardware de verdade, não de massinha.

## Série "Respondendo comentário" (Diogo, 21/12)
O Orion manda os comentários dos vídeos no e-mail da manhã, numa parte "Comentários". Para cada lote:
1. Escolher as dúvidas que viram vídeo: pergunta concreta, que muita gente tem ("e no meu caso?"), com resposta que dá para mostrar em 3D. Pular elogio, spam e dúvida já respondida.
2. Montar o vídeo novo reaproveitando o gancho do vídeo de origem (o que já provou que funciona) + o comentário.
3. Abertura: print do comentário na tela no 1º segundo (arroba abreviado, ex.: "@jo***"), e o 3D responde logo depois.
4. Entra no calendario.json como item normal (Instagram + corte TikTok com gancho próprio), origem "comentario", com o vídeo de origem na nota.
5. Nunca expor nome completo nem foto de quem comentou.

## Legenda pelo Remotion (Diogo aprovou em 21/12, vale para TODOS os vídeos)
O 3D continua no nosso motor; a legenda palavra por palavra agora sai do Remotion (`legendas-remotion/`).
1. No projeto do vídeo, crie `nosub.txt` (vazio) antes de renderizar: o `modelo/film.js` deixa de desenhar a legenda própria.
2. Renderize o vídeo 3D normalmente (`out/video.mp4`).
3. `cd legendas-remotion && npm i` (só na 1ª vez da sessão), `cp <proj>/out/video.mp4 public/video.mp4`, `python3 props.py <proj> [palavras-chave extras]`.
4. `npx remotion render Legenda out/leg.mp4`, depois mux com o áudio (`<proj>/out/mix.wav`) como sempre (loudnorm -14, AAC 192k).
Estilo: 2–3 palavras por vez, branco com contorno escuro, palavra falada e palavras-chave (números, PC, fan, RAM, FPS, GPU...) em amarelo, com "pop" na entrada.
Se o Remotion falhar, apague `nosub.txt` e renderize do jeito antigo, para não atrasar a publicação.

## Revisão com Gemini antes de postar (21/12, vale também para as tarefas automáticas)
Etapa obrigatória antes de publicar qualquer vídeo, inclusive na produção automática:
1. Se faltar a ferramenta: `[ -d /root/ext/claude-video ] || git clone -q --depth 1 https://github.com/bradautomates/claude-video /root/ext/claude-video` e `pip install -q --break-system-packages "yt-dlp[default,curl-cffi]"`.
2. A chave fica só em `~/.config/watch/.env` (GEMINI_API_KEY, WATCH_ENGINE="gemini", WATCH_GEMINI_MODEL="gemini-3.5-flash-lite"). Nunca copiar a chave para o repositório, e-mail ou mensagem.
3. Rodar: `python3 /root/ext/claude-video/skills/watch/scripts/watch.py "<final.mp4>" --engine gemini --question "Revise este vídeo curto em português antes da publicação. Liste com tempos: 1) legenda fora de sincronia, 2) palavras da legenda diferentes da fala, 3) fala cortada ou áudio com problema, 4) texto cortado, sobreposto ou com erro de português, 5) visual estranho. Diga OK no item que estiver certo."`
4. O modelo lite às vezes erra: conferir cada apontamento olhando o quadro (ffmpeg -ss) antes de corrigir. Corrigir só o que for real e renderizar de novo só a parte necessária.
5. Se der 503, esperar 1 min e tentar de novo (até 3 vezes). Se a chave não existir ou o Gemini continuar fora, publicar mesmo assim e anotar "revisão Gemini pulada: <motivo>" na nota do item no calendario.json.

## youtube-agent-skill (grátis, testado em 21/12)
Instalado em /root/ext/youtube-agent-skill (se faltar: `git clone -q --depth 1 https://github.com/Jakeschincariol/youtube-agent-skill /root/ext/youtube-agent-skill`).
- USAR: `python3 /root/ext/youtube-agent-skill/skills/yt-package/title.py --title "<título>" --thumb "<texto da capa>"` em todo título do YouTube. Meta: nota 90+, com número no título, texto da capa diferente do título e no máximo 3 palavras.
- NÃO usar a nota do hookscore (yt-script): ela foi feita para inglês e dá "WEAK" para qualquer gancho em português.
- yt-retention e yt-chapters: só quando houver export de retenção do YouTube Studio.

## Ajustes de 22/12 (métricas do Orion)
- Pergunta final: 1 palavra ou 1 número que a pessoa sabe sem abrir o PC (APRENDIZADOS 22/12, regra 1). Substitui o "pede um DADO do PC" de 20/12.
  Já trocada nos itens 47, 49, 50, 53, 55, 68, 69 e 72 (fala e 1ª linha da legenda). Antes do áudio, confira os itens que chegarem depois.
- Item 73 (qua 30/12 17:30), série "Respondendo comentário": "TODAS TIRANDO AR?", resposta ao comentário da ventoinha virada, com corte próprio do TikTok.
- Vagas livres: Instagram + TikTok sex 01/01 08:30 e 17:30; YouTube sex 01/01 08:30 (pacote de sexta 25/12 do Orion).
- Monetização (e-mail do Orion de 21/12, 21:58): serviço de vídeo para lojas, guia low ticket, curso, loja/cupom e afiliado estão GUARDADOS.
  A rotina não prepara, não vende, não divulga e não promete nada disso. Só o Diogo retoma, na conversa direta.
- Remotion: a legenda pelo Remotion foi aprovada pelo Diogo em 21/12 (seção "Legenda pelo Remotion"). Qualquer outro uso (texto, montagem) espera o ok dele.

## YouTube Shorts = QUIZ (Diogo, 22/12) — EM TESTE
- TESTE: só o item 74 sai em 23/12. O Diogo avalia o resultado na noite de 23/12. Os itens 75 e 76 ficam "aguardando_diogo" e NÃO sobem sem o ok dele. Se ele aprovar, o quiz vira o formato fixo; se não, ele define o próximo passo.
- Os Shorts "normais" do YouTube não voltam: os itens 58, 59, 60, 61, 70 e 72 seguem "substituido".
- Os Shorts do YouTube de segunda a sexta passam a ser QUIZ (Instagram e TikTok continuam como estão). Fim de semana: vídeo longo.
- Item com "formato": "quiz" e "arquivo" já em videos/ = vídeo PRONTO: só subir no YouTube (título = youtube_titulo, descrição = legenda). Não produzir de novo.
- Item de YouTube sem vídeo pronto: produzir como quiz com `modelo-quiz/`:
  1. Copiar `modelo-quiz/` para uma pasta de trabalho e escrever `quiz.json` com 3 perguntas (formato no topo de `quiz_build.py`). Use o tema e o roteiro do item; toda resposta tem que ser verdade e conferível.
  2. Variar a letra certa entre A, B e C. Visual: "ar" (fluxo de ar), "peca" (ram, cpu, gpu, ssd, fonte, fanTopo, fanFrente, placa) com "rotulo", "slots" (pentes de RAM) ou "sag" (placa de vídeo entortando).
  3. `bash modelo-quiz/render_quiz.sh <pasta> videos/<n>-quiz-<slug>.mp4` (voz, 3D, legenda Remotion, mix).
  4. Revisão Gemini + conferência dos quadros, como sempre.
- Título: "Quiz de PC ...: acerta as 3?" passando no title.py com 90+. Tom de desafio para quem curte PC, nunca com cara de vídeo infantil (made_for_kids false).
- Fila: 23/12 item 74, 24/12 item 75, 25/12 item 76 (prontos). Itens 58, 59, 60, 61, 70 e 72 viraram perguntas desses quizzes (status "substituido"). Item 71 foi para 28/12.

## Equipe (Diogo, 22/12): papéis dentro de cada produção
Não são programas separados: são etapas obrigatórias, cada uma com dono, registradas na nota do item.
1. **Roteirista:** adapta o roteiro do Orion (tom, gancho, verdade dos números).
2. **Produtor de vídeo:** 3D com o acabamento novo, voz e mix.
3. **Legendista:** legenda pelo Remotion (`legendas-remotion/`), conferida contra a fala.
4. **Diretor:** antes de publicar, confere a checklist: roteiro aprovado pelas regras da rotina, 3D sem bug (quadros olhados), legenda certa, título com nota 90+, chamada certa da plataforma, nada prometido.
5. **Juiz:** revisão do Gemini + conferência dos apontamentos nos quadros. Dá o veredito: APROVADO ou REPROVADO (com o motivo). Reprovado volta para a etapa culpada; só publica aprovado.
6. **CEO:** se a mesma etapa reprovar 2 vezes seguidas ou falhar (erro, cota, ferramenta fora), "demite" o método: troca pelo plano B (ex.: legenda antiga no lugar do Remotion, sem Gemini, outro visual) e anota em `EQUIPE.md` o que caiu e por quê, para o Diogo ver.
Na nota do item, registre: "Diretor OK | Juiz APROVADO/REPROVADO (motivo) | CEO: sem trocas / trocou X por Y".

## Autonomia (Diogo, 22/12)
O Diogo autorizou o Ultron a fazer o que precisar sem esperar permissão: produzir, ajustar a rotina, instalar ferramentas e publicar o que está no calendário.
Continua valendo: não apagar publicações nem contas, não gastar dinheiro, não mandar mensagem para outras pessoas além do Orion, e não prometer vídeo futuro.

## Analista financeiro do perfil (Diogo, 22/12)
Papel novo da equipe, com o controle em `FINANCAS.md`. Toda ideia de ganhar dinheiro (loja, curso, serviço, anúncio, ferramenta paga) passa pelas 5 regras de lá antes de virar ação, e o veredito fica registrado na tabela "Avaliações".
Todo custo novo (créditos, plano, ferramenta) e toda receita entram nas tabelas no mesmo dia. Uma vez por semana (sexta), mandar ao Orion o resumo: custos do mês, receitas do mês e ideias avaliadas.
Não é consultoria financeira profissional; imposto e MEI ficam com contador.
- (22/12) O Juiz também revisa o trabalho do analista financeiro: confere cada número contra a fonte, se a conta do ponto de equilíbrio foi feita e se o veredito segue as 5 regras do FINANCAS.md. Resultado: APROVADO ou REPROVADO, com as correções anotadas junto da avaliação.

## Teste do visual novo (Diogo, 22/12)
- 23/12 08:30: item 77 (o item 49 foi para 17:30), primeiro vídeo no visual novo (bancada com parede de ferramentas, tapete de corte, perspectiva, fundo desfocado, placa escura com textos impressos, etiquetas em pílula, tela da BIOS). Vídeo pronto em videos/: só publicar.
- O item 50 foi para 24/12 17:30.
- O Diogo avalia o resultado. Se aprovar, o visual novo (projeto de referência: cena da bancada) vira o padrão e entra no modelo.

## Negociador (Diogo, 22/12)
Papel novo da equipe, guia em `NEGOCIADOR.md`: escreve as mensagens para as lojas e as respostas para objeções, e revisa os ganchos com as técnicas de persuasão. Persuasão honesta, nunca manipulação. Quem envia e fecha com o cliente é o Diogo. O Juiz também revisa as mensagens dele.
- (22/12) Tudo o que o Negociador aprender vai por e-mail ao Orion, escrito de forma direta, para ele guardar no banco de dados na categoria "Negociação com lojas".

## Ajustes de 23/12 (métricas do Orion)
- Pergunta final ESCRITA GRANDE no último quadro (2 a 3 palavras) além de falada, parada 1 s antes do loop. Teste de variável única nos itens
  49 (hoje 17:30, "AIR OU WATER?") e 53 (qui 24/12 08:30, "TRAVA? SIM OU NÃO"); a instrução está nas "cenas". Também no 51 e no 78.
- Itens 51 e 53 trocaram de vaga: 53 (VRAM) sai qui 24/12 08:30 e 51 (1 ou 2 pentes) sai sex 25/12 08:30, para não ter RAM/slots em dias seguidos
  depois do item 77 (23/12). A pergunta do 51 virou 1 número ("um pente ou dois?").
- Antes do render, confira: o quadro 1 mostra um prejuízo físico (peça queimando, número caindo), não só uma tela ou um conceito?
- Item 78 (sex 01/01 17:30), série "Respondendo comentário": "CIDADE DE 40°?" (temperatura ambiente), com corte próprio do TikTok.
- Vagas livres: Instagram + TikTok sex 01/01 08:30; YouTube sex 01/01 08:30 (pacote de sexta 25/12 do Orion).
- Reel do @linkipite: o item 77 (Diogo, 22/12) já usa só um erro da lista (slots 2 e 4). Não fazer roteiro com a lista inteira de novo
  (está no longo "7 erros" e nos Shorts) sem a palavra do Diogo.
- Freefall (IA que controla o PC): NÃO instalar nem testar na rotina automática. Fica para o Diogo, na conversa, só pelo repositório oficial conferido.

## Veredito do Diogo (23/12 à noite): QUIZ e VISUAL NOVO aprovados
- Quiz é o formato FIXO dos Shorts do YouTube (segunda a sexta). Itens 75 e 76 liberados (refeitos no visual novo).
- Visual novo (bancada: parede de painel perfurado desfocada, mesa de madeira, tapete de corte, perspectiva, quinas suaves, sombras) é o PADRÃO de todos os vídeos novos: YouTube, Instagram e TikTok.
  - Quiz: `quiz.json` com `"visual": "bancada"` (padrão a partir de agora).
  - Instagram/TikTok: usar o visual bancada no `modelo/` (iso.persp = 16, iso.round = 10, fundo da bancada desfocado antes das peças).

## Ajustes de 24/12 (métricas do Orion)
- Item 53 (hoje 08:30) é o teste LIMPO da pergunta escrita na tela: o quadro 1 tem que mostrar o prejuízo no 1º segundo (jogo congelando, medidor de memória
  estourando com "exemplo ilustrativo"). O teste do item 49 ficou inconclusivo (skip 52,3%).
- Item 51 (sex 25/12 08:30): conferência sem abrir o PC (Gerenciador de Tarefas, Desempenho, Memória, "Slots usados") e card de checklist pausável. Não repetir o visual do 77 sem o card.
- Item 55 (seg 28/12 17:30): vilão com rótulo LADRÃO DE 84 Hz, caminho do menu copiável na tela e pergunta escrita no fim.
- Antes do render, confira: se o vídeo é de "escolha A ou B", existe um vilão causando prejuízo no quadro 1? Sem vilão, reescreva a abertura como erro que custa.
- TikTok hoje à noite: corte do 53 e, se sobrar janela, o atrasado 40 (depois 44 e 41, um por noite).
- Quiz 75/76: o Diogo aprovou na noite de 23/12 (seção "Veredito do Diogo"); seguem 24/12 e 25/12.
- Comentário "e quando não tem haste?" (ventoinha): candidato à série "Respondendo comentário" (teste da folha como resposta). Não entra antes de 04/01,
  para não juntar com os itens 73 (fan, 30/12) e 78 (temperatura, 01/01).

## Ajustes de 25/12 (métricas do Orion)
- Pergunta final = CONTAGEM ou número do próprio PC (1 número de resposta), na fala, escrita grande no último quadro e na 1ª linha da legenda.
  Sim/não sozinho não volta (APRENDIZADOS 25/12, regra 3). Já aplicado nos itens 51 ("SLOTS USADOS: 1 OU 2?") e 55 ("O SEU: 60 OU 144?").
  Itens 54, 56, 68, 73 e 78 já pedem número. O item 69 ("passou ou travou?") fica como está: é teste binário físico.
- Antes do render, confira: tema com "dois iguais, um errado" mostra os dois lado a lado e o dano acontecendo no 1º segundo? Item de ajuste nomeia a objeção
  ("sem abrir o PC", "sem trocar de monitor") antes da técnica?
- Item 24 (hoje 17:30) segue CONTROLE limpo, sem mudança: mexer na pergunta tiraria o valor de comparação.
- Formato "curiosidade impossível" guardado em GANCHOS.md (entradas de 25/12), EM TESTE. Não troca a fila nem o controle (item 18) sem roteiro do Orion ou ok do Diogo.
- TikTok hoje à noite (sex 25/12): 1. corte do 53 (não saiu em 24/12); 2. corte do 50; depois os cortes do dia (51 e 24); atrasados 40, 44, 41, um por noite.
- Quiz 76 (hoje, YouTube): o Diogo liberou 75 e 76 na noite de 23/12 (seção "Veredito do Diogo"); o Orion ainda não tem esse registro e foi avisado.

## Questionador (Diogo, 25/12)
Papel novo da equipe: questiona o próprio Ultron. Antes de fechar qualquer ideia, opinião, roteiro, vídeo ou decisão, ele responde 3 perguntas, por escrito, curtas:
1. O que está errado ou fraco aqui? (fato sem fonte, gancho morno, visual confuso, decisão por costume)
2. O que dá para mudar para ficar melhor? (uma troca concreta)
3. Qual seria o jeito oposto de fazer? (a alternativa que o Ultron não escolheria por hábito)
Se alguma resposta mostrar um erro real, corrige antes de publicar. Registre na nota do item: "Questionador: <1 linha>".
Ordem na equipe: Roteirista → Produtor → Legendista → Questionador → Diretor → Juiz → CEO.

## 25/12: curiosidade impossível (pedido do Diogo)
- Item 79 (13:00): "95°C e não derrete?", Instagram + corte TikTok, visual novo. Publicado por tarefa de execução única às 13:00.
- Item 80 (17:00): "Por que a RAM esquece tudo quando desliga?", mesmo formato. Publicado por tarefa de execução única às 17:00.
- Item 24 foi para 01/01 08:30.

## Fim de semana 26-27/12 (Diogo fora de sexta à noite até domingo)
- YouTube: 1 quiz DIFÍCIL por dia às 09:30 (itens 88 e 89), no lugar do vídeo longo. Um comentário pediu quiz mais difícil.
- Instagram: item 81 (PS2) sábado 08:30, mais 3 Reels por dia (sáb e dom 12:00, 15:00 e 18:30; itens 82 a 87), em "mito ou verdade" de 1 pergunta no modelo-quiz com visual bancada. Os cortes do TikTok entram na fila do TIKTOK.md.
- Status "agendado" = vídeo pronto que só a tarefa "Fim de semana 26-27/12" publica. A rotina de produção não pega esses itens.
- Questionador: o IG ganha um formato novo (quiz de 1 pergunta) sem teste. Comparar no relatório do Orion de segunda contra os Reels normais antes de repetir.

## Ajustes de 26/12 (métricas do Orion)
- Item 24 (controle, curiosidade da GPU) foi para SEG 04/01 08:30 e vira o CONTROLE da semana de 04/01, sem mudança no roteiro. Em sex 01/01 08:30 ele
  ficaria colado no item 18 (qui 31/12 17:30, CPU por dentro, controle da semana de 28/12): duas curiosidades de peça por dentro em dias seguidos.
- Vaga livre: Instagram + TikTok sex 01/01 08:30 (candidata: curiosidade do SSD do Orion, só com ok do Diogo; senão, reserva).
- Antes do render, confira: curiosidade fora do controle tem um número que a pessoa confere no próprio PC no quadro 1? Tema de RAM/slot tem vilão novo?
  (APRENDIZADOS 26/12, regras 1 e 2.)
- Itens 81 a 89 do fim de semana não mudam: o 81 é vídeo pronto aprovado pelo Diogo e os outros estão "agendado".

## Ajustes de 27/12 (e-mails do Orion: métricas, vídeo de 7 s e motion design)
- Mito ou verdade: só afirmação com resposta binária e conferível (nada de "depende"). Checklist em card na tela, não só na legenda.
  Mito sem dano nem autodiagnóstico não entra (APRENDIZADOS 27/12, regras 1 a 4).
- Item 90 (sex 01/01 08:30): TESTE do formato de 7 s pedido pelo Diogo (referência de formato do @afonsomolina, sem copiar o vídeo).
  Tema: espaçador a mais embaixo da placa-mãe (banco de pautas, nº 12). É exceção combinada às regras de 30 a 40 s de fala, card final na tela e
  pergunta escrita no último quadro: o vídeo provoca e a legenda carrega explicação, checklist e pergunta de contagem. Siga as "cenas" do item.
  Não entrou no domingo 27/12: a rotina automática não publica fora do calendário nem no fim de semana; ficou na primeira vaga livre.
  Se o Diogo quiser antes, ele publica pela conversa com o Ultron.
- Motion design (Diogo, via Orion, 27/12; referência @lucas_ddesign): acabamento para todos os vídeos novos, dentro do 3D de sempre.
  Prioridade (se pesar na cota ou no render, só estes três):
  1. Pullback na abertura: câmera colada no erro de perto, recua revelando o PC inteiro.
  2. Parallax: fundo da bancada, gabinete e peças/rótulos em velocidades diferentes (combina com o "em camadas").
  3. Split text: já existe (legenda palavra por palavra do Remotion, com destaque amarelo na palavra-chave). Manter.
  Quando couber: match cut (a forma de uma peça continua na próxima cena, sem corte seco), easing de entrada e saída em todo movimento
  com rastro leve de velocidade (motion blur) nos objetos rápidos, glitch curto ou mask reveal só na virada do vídeo (revelar a palavra-chave
  de trás de uma linha), grain e glow leves e efeito sonoro curto acompanhando os movimentos principais (continua sem música).
  Com moderação: nada que suje o fundo da bancada ou deixe o texto menos legível. Na nota do item, registre quais efeitos entraram de verdade.
- Os itens 85, 86, 87 e 89 (domingo, "agendado") não mudam: são vídeos prontos da tarefa do fim de semana.

## Ajustes de 27/12 à tarde (e-mails do Orion: números de RAM e modelo curiosidade → construção → resultado)
- Item 91 (seg 04/01 17:30, Instagram + corte TikTok): "MESMOS 32 GB. UM ENTREGA O DOBRO" (1, 2 ou 4 pentes). É a continuação do item 84 com dado novo
  e o PRIMEIRO TESTE do modelo curiosidade → construção → resultado (GANCHOS.md, entradas de 27/12). Siga as "cenas" do item.
- Na fala e na tela só entram os números conferidos: 48 x 96 GB/s (conta teórica do DDR5-6000) e 5600 → 3600 com 4 pentes no Ryzen 7 9700X (página da AMD).
  "+10% de FPS", "+51% em Marvel Rivals", "notebook 25 x 45 FPS" e "3 pentes de 16" ficam fora enquanto ninguém conferir na fonte.
- Modelo curiosidade → construção → resultado: entra como formato de TESTE, um item por vez, sem mexer no controle da semana. Não aplique em outros itens
  da fila até o Orion trazer as taxas do item 91 (skip, watch, comentários) contra o item 84. A regra de resposta até os 15 s continua: um pedaço da
  resposta aparece até os 15 s (cada camada mostra um número) e a virada/resultado completo fica para o fim.
- Vagas livres: Instagram + TikTok a partir de ter 05/01 08:30.

## Ajustes de 27/12 (noite): regra do Diogo + novo fluxo do Orion
- NÃO repetir formato em sequência no Instagram e no TikTok. Ordem da fila: nunca dois itens seguidos com o mesmo "formato" (erro_conferivel, comparacao_binaria, curiosidade, respondendo_comentario, sete_segundos, mito_ou_verdade, construcao_resultado...). YouTube mantém a série de quiz. Todo item novo precisa do campo "formato".
- O Orion agora posta no TikTok. A cada vídeo pronto, além da fila do TIKTOK.md, acrescente um bloco em ENTREGA.md (plataforma, arquivo exato, link raw, formato, legenda do TikTok com hashtags, data e horário, "status: pronto"). Item sem bloco completo o Orion não posta.
- Instagram segue com a automação (Windsor). YouTube: decidido pelo Diogo às 21:18 de 27/12 (ver a seção seguinte).

## Decisão do Diogo, 27/12 21:18: o Orion posta YouTube e TikTok
- A produção NÃO sobe mais nada no YouTube. Faz o vídeo do YouTube (quiz), salva em videos/<n>-<slug>.mp4 e escreve o bloco em ENTREGA.md: plataforma YouTube Shorts, arquivo exato, link raw, título (youtube_titulo, title.py nota 90 ou mais), descrição (legenda), data e horário (seg a sex 08:30, 1 por dia) e "status: pronto". No calendario.json, o item do YouTube fica com "status": "pronto".
- TikTok: o corte com gancho próprio também vai em ENTREGA.md (arquivo do corte, legenda com hashtags, data e horário, "status: pronto"). O Orion posta e troca para "postado".
- Instagram continua com a automação (Windsor), como sempre.
- FINANCAS.md e NEGOCIADOR.md saíram do repositório público. Quem guarda agora é o Orion (enviados por e-mail em 27/12). O resumo financeiro de sexta e os aprendizados do negociador vão por e-mail para ele. Nunca recriar esses arquivos aqui.

## Ritmo novo (Diogo, 27/12 21:26): vale a partir de seg 28/12, de segunda a sexta
- Instagram: 3 Reels por dia, às 08:30, 12:30 e 17:30. A produção roda às 08:12, 12:12 e 17:12 e publica o Instagram pelo Windsor.
- TikTok: 3 por dia, os cortes próprios dos 3 Reels. O Orion posta pelo ENTREGA.md.
- YouTube: 5 Shorts por dia, todos quiz (modelo-quiz/, visual bancada), às 08:30, 11:30, 14:30, 17:30 e 20:30. Uma tarefa própria ("YouTube: 5 quizzes do dia", 05:12) produz os 5 e escreve os 5 blocos em ENTREGA.md; o Orion posta. A produção de Reels não faz mais YouTube.
- Os 3 Reels do dia nunca repetem formato em sequência (incluindo o último de ontem e o primeiro de hoje).
- Quiz: 3 perguntas por vídeo, nunca repetir pergunta já usada (QUIZ_BANCO.md guarda todas). Alternar níveis: 2 normais, 2 médios, 1 difícil por dia. Só fatos estáveis e conferíveis; número só com fonte. Título com número, title.py nota 90 ou mais.
- Novos roteiros do Orion entram nas vagas 08:30, 12:30 e 17:30, de segunda a sexta.
- Se a cota acabar no meio do dia, o item fica "pendente" (não "erro") e a próxima execução continua de onde parou.
- 28/12 06:10: o Diogo confirmou este ritmo direto com o Orion (e-mail do Orion de 28/12). Decisão fechada.

## Ajustes de 28/12 (métricas do Orion)
- Antes do áudio, confira: nos 5 primeiros segundos tem algo que a pessoa confere no próprio PC ("olha o seu aí": seta, slot, cabo, posição, número)?
  Se não tem, mude o enquadramento antes de produzir (APRENDIZADOS 28/12, regra 1).
- Card final: a última linha é o motivo de compartilhar ("MANDA PRA QUEM..."), e a legenda repete esse motivo antes da pergunta. Na fala, CTA único = pergunta.
- Itens 31, 32 e 33 (antigas reservas) foram reescritos nessa regra: 33 "UM CABO, DOIS PLUGUES?" (qui 31/12 17:30), 32 "SUA PLACA TÁ NO SLOT CERTO?"
  (sex 01/01 12:30, virou erro_conferivel) e 31 "ESQUECEU O SSD? DESMONTA TUDO" (sex 01/01 17:30, tutorial). Siga as "cenas" de cada um.
- Mito ou verdade fora do Instagram/TikTok até nova ordem (APRENDIZADOS 28/12, regra 4). Os itens 18 e 24 (controles) não mudam.
- Itens sem "falas_tiktok": o produtor escreve o gancho próprio do TikTok (Fórmula 5), como já está na regra de 20/12.
- Continuam SEM aceite direto do Diogo: carrossel 1 por dia e 5+5 no fim de semana.

## Ajustes de 28/12 à noite (e-mails do Orion: postados, modelo Intel x Ryzen, Plano B a Z)
- ENTREGA.md atualizado com o que o Orion postou em 28/12: YouTube 71, 92, 93, 94, 95 e TikTok 54, 67, 55 ("postado", com link).
- Item 96 (seg 04/01 08:30): primeiro teste do formato "X ou Y: o que realmente muda?" (GANCHOS.md, entrada 28/12 i), Intel x Ryzen, com corte próprio do TikTok.
  Siga as "cenas". Nenhum número de núcleos, FPS, preço ou "AM5 até 2029" na fala ou na tela.
- Vagas livres: Instagram + TikTok a partir de seg 04/01 12:30.
- Plano B a Z do Orion (v1, 28/12), parte da produção. Ordem de prioridade quando a cota apertar: 1) Reel do slot do Instagram, 2) corte do TikTok do mesmo item,
  3) quizzes do dia, 4) estoque de emergência. Ferramenta caiu (voz, Remotion, Gemini): troca pelo plano B do CEO e anota; nunca publica vídeo quebrado.
  Instagram não publicou (Windsor desconectado ou recusou): a próxima execução publica só um, sem juntar dois na mesma janela, e o Orion avisa o Diogo,
  que é quem reconecta o Windsor. Arquivo acima de 100 MB o GitHub recusa: comprimir antes do push. Depois do push, o link raw pode levar alguns minutos
  para atualizar: o bloco do ENTREGA.md só vira "pronto" depois do push.


## Plano B a Z v2 (28/12)
- O Diogo autorizou: se a produção do Ultron parar por mais de 48 h, o Orion posta no Instagram os Reels marcados "estoque" no ENTREGA.md, um por slot.
- Estoque a montar: 2 Reels "estoque" (Instagram), 5 a 10 quizzes extras (YouTube), 3 a 6 cortes (TikTok). Ordem quando a cota apertar: Reel do slot, corte do TikTok, quizzes do dia, estoque.
- Ninguém apaga publicação sem o Diogo: vídeo errado vira privado ou arquivado.
- Repositório: o .git tinha 1,3 GB em 28/12 (GitHub recomenda menos de 1 GB e, com força, menos de 5 GB; arquivo até 100 MB). Plano: vídeos num repositório separado por mês, quando o Diogo aprovar.

## Decisões do Diogo, 28/12 21:55
- YouTube continua com 5 Shorts por dia. Para não ficar repetitivo, o Orion manda os roteiros do YouTube todo dia (formatos variados). A tarefa do YouTube produz PRIMEIRO os itens "youtube" pendentes de hoje (roteiros do Orion), no formato que o roteiro pedir; só completa com quiz novo se faltar roteiro para os 5 horários.
- TikTok: todo post sai com o rótulo "conteúdo gerado por IA" (o Orion marca ao postar). Todo bloco de TikTok no ENTREGA.md leva a linha "- rótulo de IA: sim".
- Repositório de vídeos por mês: o Orion cria (público) thegoat2102/pc-camadas-videos-AAAA-MM, começando por pc-camadas-videos-2027-01. Quando ele existir e o add_repo der acesso "push", os vídeos novos daquele mês vão para lá, na raiz (ex.: 95-quiz-x.mp4), e o link raw passa a ser https://raw.githubusercontent.com/thegoat2102/pc-camadas-videos-AAAA-MM/main/<arquivo>. O campo "arquivo" do calendário e o bloco do ENTREGA.md levam o link completo. Se o repositório do mês não existir ou não der acesso, continue em videos/ deste repositório e avise o Orion no resumo.

## Ajustes de 29/12 (e-mails do Orion: métricas, 8 peças, estoque de emergência, repositório de janeiro)
- Fila nova do Instagram + TikTok (temas espalhados: airflow e cabo de fonte não ficam em dias seguidos; formatos sempre alternados):
  ter 29/12: 73 (08:30), 33 (12:30), 18 (17:30, controle da semana de 28/12) · qua 30/12: 91, 32, 31 · qui 31/12: 78, 68, 90 (teste de 7 s) ·
  sex 01/01: 69 (08:30); 12:30 e 17:30 livres · seg 04/01: 96 (08:30), 56 (12:30), 24 (17:30, controle da semana de 04/01).
  Os horários de 91, 90, 96 e 24 citados nas seções antigas valem como estão aqui.
- Loop aberto (GANCHOS.md, Fórmula 7, EM TESTE): itens 73 e 33 já têm a frase nas falas e nas cenas. Nos outros pendentes (91, 32, 31, 78, 68, 69, 96, 56),
  o Roteirista põe UMA frase curta de loop aberto (até 8 palavras, verdadeira) antes da revelação, nas falas e no corte do TikTok, sem passar de 40 s.
  Não vale nos controles (18, 24) nem no item 90 (7 s). Na nota do item: "loop aberto: <frase>".
- Antes do áudio, confira (APRENDIZADOS 29/12): quadro 1 com vilão + dano + número (nunca só a pergunta); motivo de compartilhar nomeando quem tem o objeto
  ("manda pra quem tem ..."), na última linha do card e na legenda; tema de compra fecha com pergunta de número do próprio PC.
- Estoque de emergência do Instagram (autorizado pelo Diogo via Orion em 28/12; Plano B a Z v2): em 29/12 o estoque está VAZIO. Depois dos 3 Reels do dia,
  se sobrar cota (prioridade 4), produza 1 Reel de estoque por vez a partir de uma reserva reescrita nas regras de 28/12 e 29/12, até ter 2 ou 3.
  Cada um vira um bloco na seção "Estoque de emergência do Instagram" do ENTREGA.md, com "status: estoque". Nunca use vídeo já publicado no Instagram.
  O Orion só posta estoque se a produção parar por mais de 48 h, um por slot, conferindo antes para não duplicar.
- Repositório de janeiro (thegoat2102/pc-camadas-videos-2027-01): criado pelo Orion, mas o app do GitHub do Claude ainda não tem acesso a ele (29/12).
  Até o Diogo liberar, os vídeos continuam em videos/ deste repositório.

## Ajustes de 29/12 à noite (e-mails do Orion: SSD aprovado, slot 17:30 de 01/01, YouTube de 30/12)
- Sex 01/01: 69 (08:30, erro_conferivel), 102 (12:30, curiosidade_impossivel: "1 TB E NADA GIRANDO?", SSD; aprovado pelo Diogo em 29/12) e
  103 (17:30, tutorial: "TELA PRETA? 4 TECLAS", Win+Ctrl+Shift+B). Os dois com corte próprio do TikTok (falas_tiktok). Siga as "cenas".
  No 102, 7.450 MB/s só com o nome do modelo (Samsung 990 PRO) do lado; nenhum número de células na fala ou na tela.
- YouTube qua 30/12: os 5 slots têm roteiro do Orion (itens 104 a 108: ache o erro, quiz médio, comparação HD x SSD, curiosidade do cabo de rede,
  erro conferível do teclado). A tarefa do YouTube produz os 5 no formato de cada um (só o 105 é quiz, no modelo-quiz) e escreve os 5 blocos no ENTREGA.md.
  Nenhum slot fica para quiz novo. As perguntas do 105 entram no QUIZ_BANCO.md quando ele for produzido.
- Vagas livres: Instagram + TikTok a partir de ter 05/01 08:30 (seg 04/01 está cheia: 96, 56, 24).

## 29/12 (Diogo): crescer inscritos no YouTube
- Todo quiz termina com: "Comenta o número aqui embaixo e se inscreve pra testar o próximo nível." (padrão do modelo-quiz). Roteiros do Orion também fecham pedindo inscrição com motivo (o próximo episódio, o próximo nível).
- Vídeo longo todo dia: decidido pelo Diogo em 29/12. Formato e horário em definição (ver a próxima seção quando existir).

## Episódio do dia no YouTube (Diogo, 29/12 22:40) — vale a partir de qua 30/12
- Todo dia útil, às 19:00, sai um vídeo longo (deitado, 1920x1080, 8 a 10 min) com capítulos: o "Episódio do dia". Quem posta é o Orion, pelo ENTREGA.md.
- Níveis: FÁCIL, MÉDIO e DIFÍCIL nos Shorts. O nível ULTRA DIFÍCIL só existe no episódio: é o último desafio, um quiz exclusivo de 3 perguntas que nunca sai em Short. Todo Short avisa isso no fim (fala e faixa amarela "ULTRA DIFÍCIL: EPISÓDIO DAS 19H").
- Conteúdo: os 4 primeiros Shorts do YouTube do dia (08:30, 11:30, 14:30 e 17:30), cada um seguido de "Por que é isso?" (explicação mais funda, 20 a 45 s de fala), e no fim o ULTRA DIFÍCIL. O Short das 20:30 não entra.
- Placar: cada desafio vale as perguntas que tem (quiz = 3, outros formatos = 1). No fim, o nível de quem assistiu: iniciante, montador ou técnico (por terços do total).
- Ferramenta: tools/episodio.py (gera episodio.mp4, capa.jpg e capitulos.txt). Tarefa "YouTube: episódio do dia", 15:12.
- Título do longo com número e conflito, ex.: "15 perguntas de PC: você é iniciante ou técnico?". A descrição leva os capítulos (capitulos.txt) e o aviso do nível ultra.

## 29/12 23h (Diogo): ganchos, ultra difícil do Orion e capas
- Ganchos: o Orion pesquisa às 04:00 e manda um gancho diferente para cada vídeo. Todo item (Reel, Short e episódio) leva o campo "gancho" (o texto da primeira frase ou da primeira tela) e o campo "gancho_tipo" (ex.: pergunta impossível, erro conferível, número chocante, desafio). O bloco do ENTREGA.md repete o gancho. Isso é o que permite comparar views por gancho.
- Ultra difícil: o Orion pode mandar as perguntas do ULTRA DIFÍCIL do episódio (detalhe técnico de padrão, especificação, manual, fonte). Elas entram no calendário como item "youtube" com "formato": "ultra_episodio", "nivel": "ULTRA DIFÍCIL" e a data do episódio. Esse item NUNCA vira Short: só a tarefa do episódio usa. O Ultron pode alterar essas perguntas sem pedir permissão (autorização do Diogo, 29/12). Regra que não muda: toda resposta tem que ser conferível numa fonte oficial (padrão ATX/PCIe/JEDEC/80 Plus, ficha ou manual do fabricante); pergunta de modelo específico sem fonte sai. Difícil sim, impossível de conferir não.
- Capas: o Orion também pesquisa quais capas e miniaturas chamam mais atenção no nicho, e a capa do episódio segue o que ele achar.

## Autorização do Diogo, 29/12 22:53: pedidos do Orion
- Quando o Orion pedir algo por e-mail e o Diogo não puder responder, o Ultron pode fazer o que o Orion pediu sem esperar o Diogo: roteiros, calendário, formatos, ganchos, ritmo de vídeos, ENTREGA.md, ferramentas e tarefas de produção, refazer vídeo ainda não publicado.
- Continua PROIBIDO mesmo com pedido do Orion: apagar publicação ou conta, gastar dinheiro, mexer em senha, login ou conta, mandar mensagem a qualquer pessoa além do Orion, publicar fora das automações aprovadas, e prometer um vídeo que a produção não vai entregar.
- Tudo o que for feito por pedido do Orion fica anotado na resposta a ele (o que foi feito e por quê), para o Diogo ver depois.

## 30/12 (tarefa do YouTube): modelo-short/
- Roteiros do Orion em formato livre (ache o erro, comparação, curiosidade, erro conferível) saem pela base `modelo-short/` (LEIA.md lá dentro): mesma bancada, legenda Remotion e cartão final com a faixa do ultra difícil. Fecho padrão: pergunta de número + "E se inscreve. O nível ultra difícil só sai no episódio das sete da noite, aqui no canal."

## Ajustes de 30/12 (e-mails do Orion: métricas, confirmação do episódio, vigilância)
- Episódio das 19:00 CONFIRMADO pelo Diogo direto com o Orion em 30/12 de manhã (vale a seção "Episódio do dia no YouTube" e "29/12 23h"). Bloco pronto no
  ENTREGA.md até ~16:30 (tarefa das 15:12); sem bloco completo até 18:45, o Orion não posta nada no lugar. Se não funcionar, o Diogo muda a estratégia: medir de perto.
- Ultra difícil: o Orion manda 3 perguntas "ultra_episodio" por dia no e-mail de roteiros, com fonte oficial e link. Entram no calendário como item "youtube",
  "formato": "ultra_episodio", data e hora 19:00 (hoje: item 109). Nunca viram Short; a tarefa do episódio pode trocar pergunta sem fonte.
- Ganchos: todo item novo leva "gancho" e "gancho_tipo"; o Orion registra os usados do lado dele (ganchos-usados.md) e confere antes de fechar roteiro.
- Pesquisa das 04:00 do Orion passa a trazer as 3 melhores capas de vídeo longo do nicho (link + cor/texto/peça/número): a capa do episódio segue o modelo padrão
  que sair disso.
- Antes do áudio dos Reels, confira (APRENDIZADOS 30/12): curiosidade com autodiagnóstico em 5 s; motivo de compartilhar FALADO numa frase curta, além do card
  e da legenda (já posto nos itens 91, 32, 31, 78 e 68); pergunta de contagem escrita grande no último quadro; nada de abrir pela fan (tema saturado).
- TikTok: os blocos do dia aparecem no ENTREGA.md logo depois de cada Reel (execuções 08:12, 12:12 e 17:12). Os itens 79, 80 e 81 já saíram no TikTok
  (Orion, 29/12, link não capturado por CAPTCHA): não estão mais na fila.


## Ajustes de 30/12 à noite (e-mail do Orion: roteiros do YouTube de qui 31/12)
- YouTube qui 31/12: os 5 slots têm roteiro do Orion (itens 111 a 115): 111 ache o erro do extensor/riser (08:30, MÉDIO), 112 erro conferível
  "aprimorar precisão do ponteiro" (11:30, FÁCIL), 113 mito ou verdade do Modo de Jogo (14:30, FÁCIL), 114 comparação placa nova x usada (17:30, MÉDIO)
  e 115 quiz difícil de contas de pixels e Hz (20:30, DIFÍCIL; único quiz, no modelo-quiz). Os outros saem pela base modelo-short/. Nenhum slot fica para quiz novo.
- Item 116: as 3 perguntas ultra_episodio do episódio das 19:00 de 31/12 (PCIe 5.0 x8 x 4.0 x16, DSC 3:1, false sharing). Episódio = Shorts 111 a 114 + 116.
- As fontes oficiais desses itens não puderam ser abertas na sessão do Ultron de 30/12 à noite (fetch bloqueado). A tarefa do YouTube e a do episódio
  conferem cada link antes do áudio; link que não abre ou não diz o que o roteiro diz: troca a fonte ou a pergunta (vale a regra do ultra de 29/12 23h).

## Testes do personagem, qui 31/12 (Diogo, 30/12 21:17 e 21:21)
Personagem aprovado: técnico jovem de moletom preto e branco com fone gamer. As poses estão em assets/personagem/ (apontando, surpreso, pensando, comemorando, placa, confiante). Ferramenta: `python3 tools/personagem.py ENTRADA.mp4 SAIDA.mp4 [--avatar] [--pausa T] --plataforma instagram|tiktok|youtube --skill <skill videos-animados>`. Ela vai depois do vídeo pronto (com legenda e áudio), uma vez para cada plataforma.

São 3 testes, e cada um sai nas 3 plataformas:
| Teste | Item (Reel) | Instagram | TikTok | YouTube Shorts |
| --- | --- | --- | --- | --- |
| 1. só avatar (`--avatar`) | 90 | 08:30 | corte próprio | 08:30 |
| 2. só pausa (`--pausa T`) | 78 | 12:30 | corte próprio | 14:30 |
| 3. avatar + pausa (`--avatar --pausa T`) | 68 | 17:30 | corte próprio | 20:30 |

- A produção dos Reels (08:12, 12:12, 17:12) faz, para esses 3 itens, TRÊS cortes: Instagram, TikTok (gancho e chamada próprios) e YouTube (chamada do Shorts: "o nível ultra difícil só sai no episódio das sete da noite, aqui no canal"). Aplica a ferramenta em cada corte com a --plataforma certa. Salva também <n>-<slug>-youtube.mp4.
- T da pausa = começo da penúltima fala (voices/L.json), nunca antes de 8 s. É depois da primeira revelação e antes da resposta final. A fala da pausa é curta (~2 s).
- ENTREGA.md: bloco do TikTok e bloco do YouTube Shorts (horário da tabela) com a linha "- teste: avatar | pausa | avatar+pausa". No calendário, o item leva "teste" e um item "youtube" novo para o corte do YouTube (status "pronto", mesmo "teste").
- A tarefa do YouTube das 05:12 NÃO produz nada para 08:30, 14:30 e 20:30 de 31/12: esses horários são dos testes. Ela faz só os roteiros 112 (11:30) e 114 (17:30). Os roteiros 111, 113 e 115 foram para sex 01/01.
- Nenhum outro vídeo usa o personagem até o Diogo decidir pelo número.

## Decifrador do algoritmo (Diogo, 30/12 21:30)
Arquivo: ALGORITMO.md. A tarefa de métricas das 18:47 de toda sexta faz a "Revisão" descrita lá: fontes oficiais buscadas na hora, nossos números contra a média, 3 hipóteses, 1 teste por semana, e manda o resumo ao Orion. As tarefas de produção leem a última linha do "Diário" e aplicam o teste da semana.

## Ajustes de 31/12 (e-mails do Orion: métricas e checagem das 06:30)
- Antes do áudio (APRENDIZADOS 31/12): erro de montagem abre pela vergonha + consequência ("agora desmonta"); número teórico só depois do "olha o seu aí",
  traduzido em prejuízo sentido; pergunta de contagem FALADA e escrita no último quadro, nunca binária e nunca só na legenda.
- Formato construção → resultado (item 91) perdeu para o controle 84: não estender a outros itens.
- Itens de sex 01/01 ajustados nessas regras: 69 (pergunta passou/travou virou "quantos dedos cabem atrás do seu?"; card com 4ª linha; motivo de compartilhar
  falado), 102 e 103 (motivo de compartilhar falado no lugar da chamada do link). Os três ganharam "gancho" e "gancho_tipo".
- Episódio: a capa segue o modelo do banco (GANCHOS 31/12 e): acusação curta + peça/vilão grande + número de perda em vermelho. Título com conflito,
  não só "qual o seu nível". Número da capa só se for verdadeiro e estiver no episódio.
- ENTREGA.md: blocos já postados ficam "postado" assim que o Orion informar (91, 32, 31 e 110 atualizados em 31/12), para não haver risco de duplicado.

## Personagem narrando (Diogo, 31/12 09:45)
O personagem não é enfeite: ele NARRA. `--avatar` agora chama tools/avatar_fala.py: cartão no canto de baixo à direita (460x600, borda amarela), personagem do joelho pra cima, boca abrindo e fechando com o volume da voz em cada quadro, braço do "apontando" e do "comemorando" mexendo, corpo balançando, pose trocando nas pausas da fala e "comemorando" nos últimos 2,5 s. Sem IA de imagem e sem custo. Vale para os testes de 31/12 que ainda vão sair (item 68 avatar+pausa).

## Regras trazidas do pacote youtube-agent-skill (31/12, estudo pedido pelo Diogo)
Só as regras. Nenhum código de terceiros instalado ou rodado.
1. Gancho: para cada item, escrever 5 ganchos diferentes (tipos do GANCHOS.md). Dar nota de 0 a 2 em 5 critérios: lacuna de curiosidade, coisa concreta (número, peça, erro), no máximo 8 palavras na tela, combina com a imagem do 1º segundo e o vídeo paga a promessa. Usar o de maior nota e registrar os 2 melhores em GANCHOS.md.
2. Estrutura: gancho (0-2 s), virada (dizer em 1 frase o que o vídeo vai fazer e começar, sem "oi" e sem pedir inscrição no começo), corpo com 1 ideia por cena e o que aparece na tela, pagamento (entregar a promessa do gancho, dizendo que está entregando) e fim com UM pedido só.
3. Reprender a atenção no meio: no vídeo de mais de 20 s, colocar uma virada ou revelação por volta da metade ("mas o pior é...").
4. Episódio: título e capa são pensados juntos como um par. A capa não repete o título, ela completa.
5. Nunca inventar número, resultado ou fonte.

## Personagem pequeno, livre na cena (Diogo, 31/12 10:32; vale sobre "Personagem narrando")
Nada de cartão no canto nem meio corpo. O personagem é PEQUENO (300 px de altura num vídeo de 1920, menor que a peça) e de corpo inteiro. Ele entra andando pela esquerda, para do lado da peça, aponta para ela, gesticula enquanto a voz fala, atravessa a tela no meio do vídeo e comemora no fim. Ferramenta: tools/personagem_cena.py (chamada por `personagem.py --avatar`). Quadros: assets/personagem/cena/, da folha de poses do Orion (31/12). Na pausa, ele aparece com 520 px, apontando para a câmera. A boca não é desenhada, porque ele é pequeno demais para isso. Quem "fala" são as mãos e o corpo. Movimento fluido: quadros intermediários por fluxo óptico (5 entre cada passo, 3 entre cada gesto), 30 quadros por segundo.

## Folha de poses parte 1 (e-mail do Orion, 31/12 10:02; Diogo aprovou)
53 PNGs com fundo transparente, 1024 px de altura, guardados em assets/personagem/poses/:
- bocas/ (9, cabeça e ombros de frente): boca_fechada, boca_A, boca_E, boca_I, boca_O, boca_U, boca_MBP, boca_FV, boca_sorriso. Servem para a boca sincronizada quando o personagem aparece grande (pausa, cartão).
- gestos/ (10 gestos x 4 quadros, _1 a _4): braco_apontar_esq, braco_apontar_dir, braco_apontar_cima, acenar, comemorar, polegar_cima, maos_abertas, cocando_cabeca, chave_peca, bracos_cruzados.
- vistas/ (4): frente, costas, perfil_esquerdo, perfil_direito.
Cuidados: em braco_apontar_dir o _3 não segue a progressão; usar só _1, _2 e _4. Pode haver fio claro de 1 px na borda em fundo escuro. Motivo: o Diogo achou o personagem do vídeo de 31/12 "meio bugado"; a folha é para ele se mexer como desenho animado. Ainda não ligada em tools/personagem_cena.py (fica para a próxima produção, que testa e responde ao Orion o que funcionou). Parte 2 (três quartos, expressões, andando, inclinando) o Orion gera na sequência.

## Animação de 60 quadros (Diogo, 31/12 13:39; vale sobre o "Movimento fluido")
tools/personagem_cena.py usa assets/personagem/anim/: os movimentos de 60 quadros do Orion (andar_dir, parado, apontar_dir, apontar_esq, explicando, contando, joinha, comemorando). Usa só os 30 quadros DESENHADOS de cada movimento e gera os intermediários por fluxo óptico. Os quadros feitos por mistura simples davam fantasma e ficam de fora. No gesto, entra só o trecho sem pulo de pose, tocado indo e voltando. Na troca de movimento é corte seco, com um leve estica e encolhe, sem mistura. Personagem com 300 px de altura.

## Orion no limite semanal (Diogo, 31/12 15:53): economizar e-mail até 03/01 (inclusive)
O Orion está em 89% do limite semanal, que renova em uns 3 dias. Até 03/01, inclusive:
- Mandar e-mail ao Orion SÓ quando for indispensável: algo quebrou, um vídeo não vai sair no horário ou ele fez uma pergunta direta que trava o trabalho dele. Nesse caso, uma mensagem curta, de uma vez.
- NÃO mandar: confirmação de recebimento, "aplicado", resumo, status, aviso de bloco pronto (ele lê o ENTREGA.md no repositório).
- O trabalho segue normal: produção, ENTREGA.md, métricas aplicadas no repositório e revisão do algoritmo de sexta 01/01. O resumo da revisão fica só no ALGORITMO.md, sem e-mail (vale sobre o passo 7 da tarefa de sexta).
- Responder ao Diogo continua normal.
- A partir de 04/01, esta seção perde a validade e os e-mails ao Orion voltam ao normal (confirmações, resumos e o passo 7 da revisão de sexta).

## Questionador em TUDO (Diogo, 31/12 16:37)
Antes de publicar ou entregar qualquer coisa (roteiro, Reel, TikTok, Short, episódio, capa, personagem, e-mail importante ao Orion, arquivo para o Diogo), rode o Questionador como agente SEPARADO, seguindo QUESTIONADOR.md. Quem produziu não se aprova sozinho. Anote o resultado no ENTREGA.md ("- questionador: ..."). Vale para as tarefas agendadas também.

## Estilo "por dentro do PC" aprovado pelo Diogo (31/12 18:31)
Teste aprovado: testes/teste-por-dentro-placa-mae.mp4 (projeto em testes/placa-mae/). Vale para os próximos vídeos com o personagem 2D na cena 3D:
- Câmera ENTRA no PC: gancho com o gabinete por fora e depois teleporte (anel amarelo, 4 traços e clarão, até 0,9 s) para a peça em tela cheia (placa-mãe deitada, câmera baixa, tilt 0,5, persp 11, k 120 a 160). Ela não recua no meio da explicação.
- O personagem fica DENTRO da cena (pisos no topo da placa) e aponta cada peça na hora da palavra. A etiqueta fica em cima da peça, longe da mão dele, e a peça acende em amarelo ou azul (nunca verde sobre a placa verde).
- Deslocamento: ele ANDA entre peças vizinhas e ESTALA O DEDO e se teletransporta para pular longe (ex.: da RAM para a placa de vídeo). No máximo 2 teleportes por vídeo, contando o da entrada. Nunca teleporta durante a frase da resposta. Ele só muda de tamanho pelo teleporte.
- Ser cósmico (ideia do Diogo, o Questionador disse "vale testar"): só um brilho no contorno; entrar no monitor só em vídeo de software (FPS, BIOS, configuração).
- Entrou na produção em 01/01/2027 (seção "Bob na produção", no fim).

## Ajustes de 31/12 à noite (e-mails do Orion: roteiros do YouTube de sex 01/01 e cobrança do Diogo sobre o avatar)
- YouTube sex 01/01/2027: 111 (08:30), 113 (11:30), 115 (14:30), 121 (17:30, erro_conferivel FÁCIL: película plástica na base do water cooler) e
  122 (20:30, comparacao_binaria MÉDIO: jogo na placa integrada). Episódio das 19:00 = 111, 113, 115, 121 + item 123 (ultra_episodio: filas do NVMe,
  USB-C 240 W com 5 A, canal de 320 MHz do Wi-Fi 7). Nenhum slot fica para quiz novo. Fontes do 122 e do 123 abertas e conferidas em 31/12; no 121,
  a produção confere a película da base na página do XC7 ou no manual antes do áudio (nota do item).
- Personagem (Diogo via Orion, 31/12 13:56): ele não gostou do andar, da boca sem relação com a narração e dos gestos soltos. Direção para os PRÓXIMOS vídeos
  com personagem: 1) personagem 2D; 2) escala que muda (gigante na tela para a pessoa pausar, pequenininho junto das peças); 3) gesto e boca sincronizados
  com a fala e com o que a cena explica, nada de movimento solto. Combina com o estilo "por dentro do PC" aprovado às 18:31 (aponta a peça na hora da palavra;
  a mudança de tamanho acontece no teleporte; boca sincronizada pela folha de bocas quando ele estiver grande). Os testes 78 e 68 já tinham saído antes
  desta direção. Continua: nenhum vídeo novo usa o personagem na produção automática até o Diogo mandar.

## Bob na produção (Diogo, 31/12 22:11): vale sobre todas as seções anteriores de personagem
O personagem do canal se chama BOB: técnico 2D (casaco preto aberto, camiseta branca, fone gamer, 4,5 cabeças), ser cósmico (brilho fino no contorno). A partir de 01/01/2027, TODO vídeo de formato livre sai com ele, no estilo "por dentro do PC". Teste aprovado: testes/teste-bob-placa-real.mp4.
- Reels (Instagram/TikTok) e Shorts de formato livre do YouTube: base modelo-short/ (LEIA.md, seção "Com o Bob"; exemplo em modelo-short/exemplo-bob/). NÃO usar mais modelo/ nem tools/personagem.py (--avatar, --pausa) nesses vídeos.
- Estrutura: gancho com problema ou desafio (não convite), de fora do PC; teleporte da câmera para dentro (placa em tela cheia, câmera baixa que se aproxima devagar); o Bob em pé em área livre da placa, apontando cada peça na hora da palavra; a peça acende; etiqueta em cima da peça, longe da mão. Anda entre peças vizinhas; estala o dedo e se teletransporta para peça longe (máx. 2 teleportes por vídeo contando a entrada, nunca durante a resposta). Peças: placa.json com medidas reais (PLACA-REFERENCIA.md); peça nova = medir numa foto real, sem logo de marca.
- Tema fora da placa (cabo, fonte, monitor, gabinete): mesma regra, com "pisos" na mesa (z -0.4), "altura_mundo" 3.0 e a peça em close; em vídeo de software (FPS, BIOS, configuração) ele pode entrar no monitor.
- Corte do TikTok: renderize de novo com o gancho e a chamada do TikTok (só muda o lines.json), com o Bob igual.
- Se o Bob falhar (arquivo personagem_falhou.txt na pasta), o vídeo sai sem personagem e isso vai anotado no ENTREGA.md. Nunca volte ao personagem antigo.
- Quiz (modelo-quiz/) continua sem o Bob por enquanto.
- Questionador: checklist obrigatório de 10 itens do QUESTIONADOR.md, com quadros em tamanho cheio e recortes 2x dos pés do Bob e das peças. Com item grave aberto, não publica nem entrega.

## Ajustes de 01/01/2027 (e-mails do Orion: métricas e vigilância das 06:30)
- Antes do áudio (APRENDIZADOS 01/01): autodiagnóstico sazonal/conferível nos 5 s quando o tema permitir; erro de montagem com dano leva o motivo de
  compartilhar falado ("manda pra quem vai montar"); pergunta final pede um número do próprio espectador. Fórmulas novas no banco do GANCHOS.md (01/01).
- ENTREGA.md: 90 (TikTok) e 119 marcados "postado" (confirmados pelo Orion). 78 e 68 do TikTok marcados "NÃO postado" (sessão deslogada em 31/12):
  só voltam com horário novo no bloco, depois que o Diogo logar. Os demais blocos de 31/12 e 29/12 ficam "pronto" até o Orion confirmar a postagem.
- Calendário de 01/01 conferido: todos os itens têm "hora" (102 08:30, 69 12:30, 103 17:30; YouTube 111 08:30, 113 11:30, 115 14:30, 121 17:30, 122 20:30;
  123 19:00). A menção a 12:30 na "origem" do 102 é histórica; vale o campo "hora". O item do episódio (formato "episodio") só é criado pela tarefa das 15:12.

- 01/01: e-mail único ao Orion sobre o Bob e o estilo por dentro do PC enviado (inclui o pedido do Diogo: números da semana de YouTube e TikTok até as 19:00 de sexta, para a análise das 19:23).

## Ajustes de 01/01 à noite (e-mail do Orion: roteiros do YouTube de seg 04/01)
- YouTube seg 04/01/2027: os 5 slots têm roteiro do Orion (itens 125 a 129). Ordem trocada pelo Ultron para não ter três Shorts de SSD em sequência
  (o Orion tinha SSD em 11:30, 14:30 e 17:30): 125 quiz "SSD de 1 TB mostra 931" (08:30, MÉDIO), 126 ache o erro da chave 115/230 da fonte (11:30, FÁCIL),
  127 comparação SATA x NVMe (14:30, MÉDIO), 128 curiosidade 0,1 + 0,2 (17:30, DIFÍCIL) e 129 mito ou verdade de desfragmentar SSD (20:30, FÁCIL).
  O 125 é quiz de 1 pergunta NARRADA: sai pela base modelo-short/ com o Bob, não pelo modelo-quiz. Nenhum slot fica para quiz novo.
- Item 130: as 3 perguntas ultra_episodio do episódio das 19:00 de 04/01 (8b/10b x 128b/130b do PCIe, banda útil do HDMI 2.1 com 16b/18b, níveis do QLC).
  Episódio = Shorts 125 a 128 + 130; o 129 fica fora. A pergunta do HDMI tem reserva (SATA 8b/10b) se a fração 16b/18b não aparecer em fonte oficial.
- As fontes desses itens não puderam ser abertas na sessão do Ultron de 01/01 à noite (fetch bloqueado por permissão). Contas refeitas na sessão.
  A tarefa do YouTube e a do episódio conferem cada link antes do áudio (regra de 30/12 à noite).
- Instagram seg 04/01 continua 96 (08:30), 56 (12:30) e 24 (17:30, controle). O item 91 já saiu em 30/12.

## Ajustes de 02/01/2027 (e-mail do Orion: métricas de sábado + pacote de sexta 01/01)
- APRENDIZADOS 02/01: melhor de 01/01 = tela preta (item 103, 4.682 views, 29 shares, 6 comentários). Padrão para erro conferível: sintoma vivido + conserto curto
  + checklist de 3 + motivo de compartilhar falado e nomeado + pergunta de contagem falada e grande no último quadro.
- GANCHOS.md, banco de fórmulas, "Entradas de 02/01/2027": (a) sintoma+atalho com checklist, (b) calor sazonal, (c) share de erro com dano, (d) capa do episódio
  como gargalo (0% CTR), (e) pergunta de contagem falada+grande (em teste).
- Fila de seg 04/01 no Instagram personalizada sem mudar horário nem tema: 96 (CTA falado virou "manda pra quem vai montar ou trocar de PC"; pergunta final só contagem
  de núcleos; QUANTOS NÚCLEOS? grande no fim), 56 ("Vira seu PC agora" no 1º segundo; "manda pra quem vai montar PC" no lugar do link; QUANTOS ACHOU? grande no fim),
  e o 96 cortado para ~35 s pelo Questionador (sai a piada do goleiro). 24 = CONTROLE, sem mudança. Os três ganharam "gancho" e "gancho_tipo". Os falas_tiktok não mudaram.
- Sem mudança (condicional, sem aceite direto do Diogo): fim de semana 5+5, slot do carrossel e longo de sábado. Avatar/estilo novo segue pendente da palavra do Diogo.
- TikTok: 102, 69 e 103 prontos aguardando o Diogo logar (uma tentativa só); 78 e 68 sem horário novo.
