# Rotina automática do PC em Camadas

Cada execução agendada:
1. Abre `calendario.json` e pega o PRIMEIRO item com `"status": "pendente"`.
2. Faz o vídeo vertical 1080x1920 no estilo Infográfico isométrico (skill Vídeos Animados, modo Estilos de cinema),
   usando `modelo/` como base: copiar a pasta, trocar `lines.json` pelas `falas` do item (ids l01, l02...),
   reescrever as cenas de `film.js` para o tema (título da tela = `titulo_tela`), voz Inworld
   `witty-fox-8958__design-voice-65875397`, velocidade 1.05, legenda queimada com destaque da palavra, sem música, sem CTA de comentário.
3. Confere 4 a 6 quadros antes do render final (nada cortado, texto legível).
4. Salva em `videos/<n>-<slug>.mp4`, faz commit e push.
5. Publica com o conector Windsor.ai for Social Media:
   - Instagram `pcemcamadas` (create_video_post, share_to_feed true, legenda = `legenda`).
   - YouTube conta 197006 (upload_video, público, made_for_kids false, título = `youtube_titulo`, categoria 28).
   - Link do vídeo: https://raw.githubusercontent.com/thegoat2102/pc-camadas-video-/main/videos/<arquivo>
   - TikTok não aceita esse link: fica para postagem manual.
6. Marca o item com `"status": "publicado"`, guarda os ids e o link, faz commit e push.
Se algo falhar, marca `"status": "erro"` com o motivo e NÃO publica um vídeo quebrado.
