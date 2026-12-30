#!/usr/bin/env python3
"""Episódio do dia: junta os quizzes do dia num vídeo longo deitado (1920x1080).

Uso:
  python3 tools/episodio.py episodio.json SAIDA_DIR [--skill CAMINHO_DA_SKILL_videos-animados]

episodio.json:
{
  "titulo_capa": ["QUIZ COMPLETO", "15 PERGUNTAS"],
  "intro_falada": "texto da abertura",
  "quizzes": [
    {"arquivo": "videos/97-quiz-x.mp4", "capitulo": "Quiz 1: Windows, pasta e monitor",
     "nivel": "NORMAL", "pontos": ["frase curta 1", "frase curta 2", "frase curta 3"],
     "aprofundar_falada": "explicação mais funda das 3 respostas (20 a 45 s de fala)"}
  ],
  "fim_falado": "fechamento pedindo inscrição e avisando que amanhã às 21h tem mais"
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


def still(png, audio, out, extra=0.8):
    d = dur(audio) + extra
    run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-framerate', '30', '-i', png, '-i', audio,
         '-filter_complex', '[0:v]format=yuv420p,loop=-1:1,trim=duration=%.3f[v];[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,apad,atrim=0:%.3f[a]' % (d, d),
         '-map', '[v]', '-map', '[a]'] + ENC + [out + '.tmp.mp4'])
    os.replace(out + '.tmp.mp4', out)
    return d


def main():
    spec_path, outdir = sys.argv[1], sys.argv[2]
    skill = sys.argv[sys.argv.index('--skill') + 1] if '--skill' in sys.argv else (glob.glob('/root/.claude/skills/**/videos-animados', recursive=True) or [''])[0]
    E = json.load(open(spec_path)); Q = E['quizzes']; n = len(Q)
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
    segs, caps, t = [], [], 0.0

    # 2. abertura
    bg = fundo(frames[0]); d = ImageDraw.Draw(bg)
    t1, t2 = E.get('titulo_capa', ['QUIZ COMPLETO', f'{3 * n} PERGUNTAS'])
    d.text((W // 2, 380), t1, font=fit(d, t1, 1600, 170), fill='#FFD21F', anchor='mm')
    d.text((W // 2, 560), t2, font=fit(d, t2, 1500, 120), fill='#FFFFFF', anchor='mm')
    d.text((W // 2, 720), 'PAUSA, RESPONDE E CONTA OS PONTOS', font=fit(d, 'x' * 34, 1400, 56), fill='#9FB4D9', anchor='mm')
    d.text((W // 2, 960), 'PC EM CAMADAS', font=font(44), fill='#FFFFFF', anchor='mm')
    bg.save(os.path.join(tmp, 'intro.png'))
    segs.append(os.path.join(tmp, 's00.mp4')); caps.append((t, 'Abertura'))
    t += still(os.path.join(tmp, 'intro.png'), os.path.join(vdir, 'intro.wav'), segs[-1])

    for i, q in enumerate(Q):
        # 3. o quiz, em pé no meio da tela
        bg = fundo(frames[i]); d = ImageDraw.Draw(bg)
        card(d, 70, 300, 520, 480, '#1E2127')
        d.text((330, 400), f'QUIZ {i + 1}/{n}', font=font(76), fill='#FFD21F', anchor='mm')
        d.text((330, 500), q.get('nivel', ''), font=fit(d, q.get('nivel', ''), 460, 54), fill='#FFFFFF', anchor='mm')
        d.text((330, 640), 'PAUSA E', font=font(48), fill='#9FB4D9', anchor='mm')
        d.text((330, 700), 'RESPONDE', font=font(48), fill='#9FB4D9', anchor='mm')
        card(d, 1330, 300, 520, 480, '#1E2127')
        d.text((1590, 430), 'ACERTOU', font=font(64), fill='#FFFFFF', anchor='mm')
        d.text((1590, 520), 'QUANTAS?', font=font(64), fill='#FFD21F', anchor='mm')
        d.text((1590, 660), 'COMENTA', font=font(48), fill='#9FB4D9', anchor='mm')
        d.text((1590, 720), 'O NÚMERO', font=font(48), fill='#9FB4D9', anchor='mm')
        bg.save(os.path.join(tmp, f'q{i}.png'))
        out = os.path.join(tmp, f's{i + 1:02d}a.mp4'); qd = dur(q['arquivo'])
        run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-loop', '1', '-framerate', '30', '-i', os.path.join(tmp, f'q{i}.png'), '-i', q['arquivo'],
             '-filter_complex', '[1:v]scale=608:1080,fps=30[q];[0:v][q]overlay=656:0:shortest=1,format=yuv420p[v];[1:a]aresample=48000[a]',
             '-map', '[v]', '-map', '[a]', '-t', '%.3f' % qd] + ENC + [out + '.tmp.mp4'])
        os.replace(out + '.tmp.mp4', out)
        segs.append(out); caps.append((t, q['capitulo'])); t += dur(out)

        # 4. aprofundando
        bg = fundo(frames[i]); d = ImageDraw.Draw(bg)
        d.text((W // 2, 150), f'APROFUNDANDO O QUIZ {i + 1}', font=font(80), fill='#FFD21F', anchor='mm')
        for k, p in enumerate(q['pontos'][:3]):
            y = 290 + k * 230
            card(d, 160, y, 1600, 190)
            d.ellipse((200, y + 45, 300, y + 145), fill='#1E2127')
            d.text((250, y + 95), str(k + 1), font=font(60), fill='#FFD21F', anchor='mm')
            d.text((340, y + 95), p, font=fit(d, p, 1380, 58), fill='#1E2127', anchor='lm')
        bg.save(os.path.join(tmp, f'a{i}.png'))
        out = os.path.join(tmp, f's{i + 1:02d}b.mp4')
        segs.append(out); caps.append((t, f'Aprofundando o quiz {i + 1}'))
        t += still(os.path.join(tmp, f'a{i}.png'), os.path.join(vdir, f'a{i + 1}.wav'), out)

    # 5. fechamento
    bg = fundo(frames[-1]); d = ImageDraw.Draw(bg)
    d.text((W // 2, 400), 'QUANTAS VOCÊ ACERTOU?', font=fit(d, 'QUANTAS VOCÊ ACERTOU?', 1600, 120), fill='#FFFFFF', anchor='mm')
    d.text((W // 2, 560), f'DE {3 * n}: COMENTA O NÚMERO', font=fit(d, 'x' * 22, 1500, 90), fill='#FFD21F', anchor='mm')
    card(d, 460, 720, 1000, 130, '#FFD21F', 65)
    d.text((W // 2, 785), 'TODO DIA ÀS 21H TEM MAIS', font=font(64), fill='#1E2127', anchor='mm')
    bg.save(os.path.join(tmp, 'fim.png'))
    segs.append(os.path.join(tmp, 's99.mp4')); caps.append((t, 'Fechamento'))
    t += still(os.path.join(tmp, 'fim.png'), os.path.join(vdir, 'fim.wav'), segs[-1], 1.5)

    # 6. junta (mesmos parâmetros em tudo: concat sem recodificar)
    lst = os.path.join(tmp, 'lista.txt')
    open(lst, 'w').write(''.join(f"file '{os.path.abspath(s)}'\n" for s in segs))
    final = os.path.join(outdir, 'episodio.mp4')
    run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', final + '.tmp.mp4'])
    os.replace(final + '.tmp.mp4', final)

    # 7. capítulos e capa
    fmt = lambda s: '%02d:%02d' % (int(s) // 60, int(s) % 60)
    open(os.path.join(outdir, 'capitulos.txt'), 'w').write('\n'.join(f'{fmt(s)} {c}' for s, c in caps) + '\n')
    cap = fundo(frames[0], 1280, 720); d = ImageDraw.Draw(cap)
    q0 = frame(Q[0]['arquivo'], min(dur(Q[0]['arquivo']) * .45, 40), os.path.join(tmp, 'capa_q.jpg'))
    q0 = q0.resize((int(q0.width * 680 / q0.height), 680))
    cap.paste(q0, (1280 - q0.width - 40, 20))
    d.text((60, 190), t1, font=fit(d, t1, 760, 110), fill='#FFD21F', anchor='lm')
    d.text((60, 330), t2, font=fit(d, t2, 760, 96), fill='#FFFFFF', anchor='lm')
    d.text((60, 470), 'ACERTA QUANTAS?', font=fit(d, 'ACERTA QUANTAS?', 760, 80), fill='#FFFFFF', anchor='lm')
    cap.save(os.path.join(outdir, 'capa.jpg'), quality=90)
    print(json.dumps({'duracao_s': round(dur(final), 1), 'capitulos': len(caps), 'mb': round(os.path.getsize(final) / 1e6, 1)}))


if __name__ == '__main__':
    main()
