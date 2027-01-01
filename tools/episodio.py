#!/usr/bin/env python3
"""Episódio do dia (19h): junta os Shorts do dia e o chefão final exclusivo num vídeo longo deitado (1920x1080).

Uso:
  python3 tools/episodio.py episodio.json SAIDA_DIR [--skill CAMINHO_DA_SKILL_videos-animados]

episodio.json:
{
  "titulo_capa": ["QUIZ COMPLETO", "15 PERGUNTAS"],
  "intro_falada": "texto da abertura",
  "quizzes": [
    {"arquivo": "videos/97-quiz-x.mp4", "capitulo": "Quiz 1: Windows, pasta e monitor",
     "nivel": "FÁCIL | MÉDIO | DIFÍCIL | ULTRA DIFÍCIL (só o último, exclusivo do episódio)", "perguntas": 3, "pontos": ["frase curta 1", "frase curta 2", "frase curta 3"],
     "aprofundar_falada": "explicação mais funda das 3 respostas (20 a 45 s de fala)"}
  ],
  "fim_falado": "fechamento pedindo inscrição e avisando que amanhã às 19h tem mais",
  "aviso_fim": "opcional: faixa amarela do fim (padrão 'COMENTA SEU NÍVEL · AMANHÃ ÀS 19H TEM MAIS')"
}

Gera em SAIDA_DIR: episodio.mp4, capa.jpg (1280x720) e capitulos.txt (para a descrição do YouTube).
"""
import glob, json, os, subprocess, sys, wave
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'modelo-quiz', 'fonts', 'Inter-Bold.otf')
VOZ = 'witty-fox-8958__design-voice-65875397'
ENC = ['-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30',
       '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2']


def run(cmd):
    r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit('ERRO: ' + ' '.join(cmd[:6]) + '\n' + r.stderr[-1500:])
    return r.stdout


def dur(path):
    return float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]).strip())


def font(sz):
    return ImageFont.truetype(FONT, sz)


def fit(d, text, maxw, sz):
    while sz > 18 and d.textlength(text, font=font(sz)) > maxw:
        sz -= 2
    return font(sz)


def frame(video, t, out):
    run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-ss', str(t), '-i', video, '-frames:v', '1', out])
    return Image.open(out).convert('RGB')


def fundo(img, w=W, h=H):
    """Quadro vertical vira fundo deitado: cobre a tela, desfoca forte e escurece."""
    s = max(w / img.width, h / img.height)
    im = img.resize((int(img.width * s) + 1, int(img.height * s) + 1))
    x, y = (im.width - w) // 2, (im.height - h) // 2
    im = im.crop((x, y, x + w, y + h)).filter(ImageFilter.GaussianBlur(28))
    return Image.blend(im, Image.new('RGB', (w, h), (14, 17, 24)), .55)


def card(d, x, y, w, h, fill='#FFFDF7', r=28):
    d.rounded_rectangle((x, y, x + w, y + h), r, fill=fill)


NIVEIS = [('0 A 5', 'INICIANTE', '#9FB4D9'), ('6 A 10', 'MONTADOR', '#FFD21F'), ('11 A 15', 'TÉCNICO', '#2FD27A')]
ORDEM = {'FÁCIL': 0, 'MÉDIO': 1, 'DIFÍCIL': 2, 'ULTRA DIFÍCIL': 3}


def ass(words, path):
    """Legenda em grupos de 3 palavras, embaixo, com caixa escura."""
    ts = lambda x: '%d:%02d:%05.2f' % (int(x) // 3600, int(x) % 3600 // 60, x % 60)
    head = ('[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\n\n[V4+ Styles]\n'
            'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n'
            'Style: L,Inter,62,&H00FFFFFF,&H00FFFFFF,&H00271E1E,&H00271E1E,1,0,0,0,100,100,0,0,3,14,0,2,80,80,46,1\n\n[Events]\n'
            'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n')
    ev = []
    for k in range(0, len(words), 3):
        g = words[k:k + 3]; a = g[0][1]; b = words[k + 3][1] if k + 3 < len(words) else g[-1][2] + .3
        ev.append('Dialogue: 0,%s,%s,L,,0,0,0,,%s' % (ts(a), ts(b), ' '.join(w[0] for w in g).upper()))
    open(path, 'w').write(head + '\n'.join(ev) + '\n')


def barra(d, feitas, total):
    """Barra de progresso no topo: uma casa por pergunta."""
    w = (1600 - (total - 1) * 8) / total
    for k in range(total):
        x = 160 + k * (w + 8)
        d.rounded_rectangle((x, 40, x + w, 62), 8, fill='#FFD21F' if k < feitas else '#3A4150')


def escada(d, x, y, sz=40, gap=70):
    for k, (faixa, nome, cor) in enumerate(NIVEIS):
        d.text((x, y + k * gap), f'{faixa}: {nome}', font=font(sz), fill=cor, anchor='mm')


def still(png, audio, out, extra=0.8, words=None):
    d = dur(audio) + extra
    sub = ''
    if words:
        ass(words, out + '.ass')
        sub = ",subtitles='%s':fontsdir='%s'" % (out + '.ass', os.path.dirname(FONT))
    run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-framerate', '30', '-i', png, '-i', audio,
         '-filter_complex', '[0:v]format=yuv420p,loop=-1:1,trim=duration=%.3f%s[v];[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,apad,atrim=0:%.3f[a]' % (d, sub, d),
         '-map', '[v]', '-map', '[a]'] + ENC + [out + '.tmp.mp4'])
    os.replace(out + '.tmp.mp4', out)
    return d


def main():
    spec_path, outdir = sys.argv[1], sys.argv[2]
    skill = sys.argv[sys.argv.index('--skill') + 1] if '--skill' in sys.argv else (glob.glob('/root/.claude/skills/**/videos-animados', recursive=True) or [''])[0]
    E = json.load(open(spec_path)); Q = E['quizzes']; n = len(Q)
    NP = [int(q.get('perguntas', 3)) for q in Q]; P = sum(NP); ACC = [sum(NP[:k]) for k in range(n + 1)]
    a3, b3 = round(P / 3), round(2 * P / 3)
    global NIVEIS
    NIVEIS = [(f'0 A {a3}', 'INICIANTE', '#9FB4D9'), (f'{a3 + 1} A {b3}', 'MONTADOR', '#FFD21F'), (f'{b3 + 1} A {P}', 'TÉCNICO', '#2FD27A')]
    os.makedirs(outdir, exist_ok=True); tmp = os.path.join(outdir, 'tmp'); os.makedirs(tmp, exist_ok=True)

    # 1. vozes
    lines = [{'id': 'intro', 'text': '[say excitedly, like challenging a friend] ' + E['intro_falada']}]
    lines += [{'id': f'a{i + 1}', 'text': '[say enthusiastically, like explaining to a friend] ' + q['aprofundar_falada']} for i, q in enumerate(Q)]
    lines += [{'id': 'fim', 'text': '[say playfully, like teasing a friend] ' + E['fim_falado']}]
    json.dump(lines, open(os.path.join(tmp, 'lines.json'), 'w'), ensure_ascii=False)
    vdir = os.path.join(tmp, 'voices')
    if not os.path.exists(os.path.join(vdir, 'fim.wav')):
        run(['python3', os.path.join(skill, 'estilos', 'voz_eleven.py'), os.path.join(tmp, 'lines.json'), vdir, '--voz', VOZ, '--velocidade', '1.1'])

    frames = [frame(q['arquivo'], 1.0, os.path.join(tmp, f'f{i}.jpg')) for i, q in enumerate(Q)]
    W_ = json.load(open(os.path.join(vdir, 'words.json')))
    segs, caps, t = [], [], 0.0

    # 2. abertura: promessa + gancho da última pergunta
    bg = fundo(frames[0]); d = ImageDraw.Draw(bg)
    t1, t2 = E.get('titulo_capa', ['QUIZ COMPLETO', f'{P} PERGUNTAS'])
    d.text((560, 250), t2, font=fit(d, t2, 900, 140), fill='#FFD21F', anchor='mm')
    d.text((560, 390), t1, font=fit(d, t1, 900, 96), fill='#FFFFFF', anchor='mm')
    d.text((560, 520), 'NO FIM, VOCÊ DESCOBRE SEU NÍVEL', font=fit(d, 'x' * 31, 900, 48), fill='#9FB4D9', anchor='mm')
    escada(d, 560, 640, 46, 76)
    hook = frame(Q[-1]['arquivo'], 11.0, os.path.join(tmp, 'hook.jpg')).resize((470, 836))
    d.rounded_rectangle((1258, 24, 1258 + 470 + 24, 24 + 836 + 24), 24, fill='#FFD21F')
    bg.paste(hook, (1270, 36))
    d.rounded_rectangle((1180, 846, 1830, 910), 32, fill='#E0453A')  # selo sobre a base do card: fica acima da legenda
    d.text((1505, 878), 'NO FIM: NÍVEL ULTRA DIFÍCIL', font=fit(d, 'NO FIM: NÍVEL ULTRA DIFÍCIL', 600, 40), fill='#FFFFFF', anchor='mm')
    bg.save(os.path.join(tmp, 'intro.png'))
    segs.append(os.path.join(tmp, 's00.mp4')); caps.append((t, 'Abertura'))
    t += still(os.path.join(tmp, 'intro.png'), os.path.join(vdir, 'intro.wav'), segs[-1], words=W_['intro'])

    for i, q in enumerate(Q):
        # 3. o quiz, em pé no meio da tela
        bg = fundo(frames[i]); d = ImageDraw.Draw(bg)
        barra(d, ACC[i], P)
        chefe = q.get('nivel') == 'ULTRA DIFÍCIL'
        card(d, 70, 230, 520, 620, '#1E2127')
        d.text((330, 320), f'DESAFIO {i + 1}/{n}', font=fit(d, 'DESAFIO 5/5', 460, 70), fill='#FFD21F', anchor='mm')
        d.text((330, 410), 'ULTRA DIFÍCIL' if chefe else q.get('nivel', ''), font=fit(d, 'ULTRA DIFÍCIL', 460, 54), fill='#E0453A' if chefe else '#FFFFFF', anchor='mm')
        d.text((330, 520), (f'PERGUNTAS {ACC[i] + 1} A {ACC[i + 1]}' if NP[i] > 1 else f'PERGUNTA {ACC[i] + 1}'), font=fit(d, 'PERGUNTAS 13 A 15', 460, 44), fill='#9FB4D9', anchor='mm')
        d.text((330, 600), f'DE {P}', font=font(44), fill='#9FB4D9', anchor='mm')
        d.text((330, 730), 'ANOTA SEUS', font=font(46), fill='#FFFFFF', anchor='mm')
        d.text((330, 790), 'PONTOS', font=font(46), fill='#FFFFFF', anchor='mm')
        card(d, 1330, 230, 520, 620, '#1E2127')
        d.text((1590, 320), 'SEU NÍVEL', font=font(60), fill='#FFFFFF', anchor='mm')
        escada(d, 1590, 450, 40, 110)
        d.text((1590, 790), 'COMENTA NO FIM', font=fit(d, 'COMENTA NO FIM', 460, 40), fill='#9FB4D9', anchor='mm')
        bg.save(os.path.join(tmp, f'q{i}.png'))
        out = os.path.join(tmp, f's{i + 1:02d}a.mp4'); qd = dur(q['arquivo'])
        run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-loop', '1', '-framerate', '30', '-i', os.path.join(tmp, f'q{i}.png'), '-i', q['arquivo'],
             '-filter_complex', '[1:v]scale=608:1080,fps=30[q];[0:v][q]overlay=656:0:shortest=1,format=yuv420p[v];[1:a]aresample=48000[a]',
             '-map', '[v]', '-map', '[a]', '-t', '%.3f' % qd] + ENC + [out + '.tmp.mp4'])
        os.replace(out + '.tmp.mp4', out)
        segs.append(out); caps.append((t, q['capitulo'])); t += dur(out)

        # 4. aprofundando
        bg = fundo(frames[i]); d = ImageDraw.Draw(bg)
        barra(d, ACC[i + 1], P)
        d.text((W // 2, 150), f'POR QUE É ISSO? DESAFIO {i + 1}', font=font(80), fill='#FFD21F', anchor='mm')
        for k, p in enumerate(q['pontos'][:3]):
            y = 250 + k * 210
            card(d, 160, y, 1600, 180)
            d.ellipse((200, y + 40, 300, y + 140), fill='#1E2127')
            d.text((250, y + 90), str(k + 1), font=font(60), fill='#FFD21F', anchor='mm')
            d.text((340, y + 90), p, font=fit(d, p, 1380, 58), fill='#1E2127', anchor='lm')
        bg.save(os.path.join(tmp, f'a{i}.png'))
        out = os.path.join(tmp, f's{i + 1:02d}b.mp4')
        segs.append(out); caps.append((t, f'Por que é isso? Desafio {i + 1}'))
        t += still(os.path.join(tmp, f'a{i}.png'), os.path.join(vdir, f'a{i + 1}.wav'), out, words=W_[f'a{i + 1}'])

    # 5. fechamento: o nível
    bg = fundo(frames[-1]); d = ImageDraw.Draw(bg)
    barra(d, P, P)
    d.text((W // 2, 190), f'QUANTAS DE {P} VOCÊ ACERTOU?', font=fit(d, f'QUANTAS DE {P} VOCÊ ACERTOU?', 1600, 100), fill='#FFFFFF', anchor='mm')
    for k, (faixa, nome, cor) in enumerate(NIVEIS):
        x = 210 + k * 520
        card(d, x, 330, 460, 330, '#1E2127')
        d.text((x + 230, 430), faixa, font=font(64), fill='#FFFFFF', anchor='mm')
        d.text((x + 230, 550), nome, font=fit(d, nome, 420, 70), fill=cor, anchor='mm')
    card(d, 360, 730, 1200, 120, '#FFD21F', 60)
    AV = E.get('aviso_fim', 'COMENTA SEU NÍVEL · AMANHÃ ÀS 19H TEM MAIS')  # sexta: 'SEGUNDA ÀS 19H'
    d.text((W // 2, 790), AV, font=fit(d, AV, 1120, 54), fill='#1E2127', anchor='mm')
    bg.save(os.path.join(tmp, 'fim.png'))
    segs.append(os.path.join(tmp, 's99.mp4')); caps.append((t, 'Fechamento'))
    t += still(os.path.join(tmp, 'fim.png'), os.path.join(vdir, 'fim.wav'), segs[-1], 1.5, words=W_['fim'])

    # 6. junta (mesmos parâmetros em tudo: concat sem recodificar)
    lst = os.path.join(tmp, 'lista.txt')
    open(lst, 'w').write(''.join(f"file '{os.path.abspath(s)}'\n" for s in segs))
    final = os.path.join(outdir, 'episodio.mp4')
    run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', final + '.tmp.mp4'])
    os.replace(final + '.tmp.mp4', final)

    # 7. capítulos e capa
    fmt = lambda s: '%02d:%02d' % (int(s) // 60, int(s) % 60)
    open(os.path.join(outdir, 'capitulos.txt'), 'w').write('\n'.join(f'{fmt(s)} {c}' for s, c in caps) + '\n')
    cap = fundo(frames[-1], 1280, 720); d = ImageDraw.Draw(cap)
    q0 = frame(Q[-1]['arquivo'], 11.0, os.path.join(tmp, 'capa_q.jpg'))
    q0 = q0.resize((int(q0.width * 640 / q0.height), 640))
    d.rounded_rectangle((1280 - q0.width - 56, 24, 1280 - 32, 24 + 640 + 24), 20, fill='#FFD21F')
    cap.paste(q0, (1280 - q0.width - 44, 36))
    d.text((60, 170), t2.split()[0], font=font(230), fill='#FFD21F', anchor='lm')
    d.text((60, 330), ' '.join(t2.split()[1:]) or 'PERGUNTAS', font=fit(d, 'PERGUNTAS', 640, 92), fill='#FFFFFF', anchor='lm')
    d.rounded_rectangle((40, 420, 790, 560), 24, fill='#E0453A')
    d.text((415, 465), 'INICIANTE', font=font(60), fill='#FFFFFF', anchor='mm')
    d.text((415, 525), 'OU TÉCNICO?', font=font(60), fill='#FFD21F', anchor='mm')
    d.polygon([(800, 490), (860, 450), (860, 530)], fill='#E0453A')
    cap.save(os.path.join(outdir, 'capa.jpg'), quality=90)
    print(json.dumps({'duracao_s': round(dur(final), 1), 'capitulos': len(caps), 'mb': round(os.path.getsize(final) / 1e6, 1)}))


if __name__ == '__main__':
    main()
