#!/usr/bin/env python3
"""Personagem do canal nos vídeos verticais (1080x1920): avatar no canto e/ou PAUSA no meio.

Uso:
  python3 tools/personagem.py ENTRADA.mp4 SAIDA.mp4 [--avatar] [--pausa SEGUNDOS] [--plataforma instagram|tiktok|youtube]
                              [--skill CAMINHO_DA_SKILL_videos-animados]

--avatar   o personagem fica no canto de baixo à direita, trocando de pose a cada ~4 s.
--pausa T  em T segundos o vídeo congela, o personagem aparece grande e pede para seguir/inscrever (fala curta),
           e o vídeo volta do mesmo ponto. Use T logo depois da primeira revelação e antes da resposta final.
As poses ficam em assets/personagem/*.png (personagem aprovado pelo Diogo em 30/12/2026).
"""
import glob, json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
POSES = os.path.join(AQUI, '..', 'assets', 'personagem')
FONT = os.path.join(AQUI, '..', 'modelo-quiz', 'fonts', 'Inter-Bold.otf')
VOZ = 'witty-fox-8958__design-voice-65875397'
ENC = ['-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30',
       '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2']
CICLO = ['apontando', 'pensando', 'surpreso', 'placa', 'apontando', 'confiante']
FALA = {'instagram': ('Pera! Você ainda não segue? Curte e segue pra mais. Voltando!', 'CURTE E SEGUE!'),
        'tiktok': ('Pera! Você ainda não segue? Curte e segue pra mais. Voltando!', 'CURTE E SEGUE!'),
        'youtube': ('Pera! Você ainda não é inscrito? Curte e se inscreve. Voltando!', 'CURTE E SE INSCREVE!')}


def run(cmd):
    r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit('ERRO: ' + ' '.join(cmd[:4]) + '\n' + r.stderr[-1500:])
    return r.stdout


def dur(p):
    return float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).strip())


def pose(nome, altura):
    im = Image.open(os.path.join(POSES, nome + '.png')).convert('RGBA')
    return im.resize((int(im.width * altura / im.height), altura))


def avatar(src, out, tmp):
    """Overlay das poses no canto, trocando a cada 4 s, com um leve balanço."""
    D = dur(src); n = max(1, int(D // 4) + 1)
    ins, chain, last = [], [], '0:v'
    for k in range(n):
        nome = 'comemorando' if k == n - 1 else CICLO[k % len(CICLO)]
        p = os.path.join(tmp, f'av_{nome}.png')
        if not os.path.exists(p):
            pose(nome, 460).save(p)
        ins += ['-i', p]
        a, b = k * 4, min(D, (k + 1) * 4)
        chain.append(f"[{last}][{k + 1}:v]overlay=x=W-w-24:y=1180+8*sin(t*3):enable='between(t,{a},{b})'[o{k}]")
        last = f'o{k}'
    run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', src] + ins +
        ['-filter_complex', ';'.join(chain), '-map', f'[{last}]', '-map', '0:a?'] + ENC + [out])


def pausa(base, original, T, out, plataforma, skill, tmp):
    """Congela em T: quadro do vídeo escurecido + personagem grande + balão; depois continua."""
    fala, chamada = FALA[plataforma]
    json.dump([{'id': 'p1', 'text': '[say excitedly, like interrupting a friend] ' + fala}], open(os.path.join(tmp, 'p.json'), 'w'), ensure_ascii=False)
    vdir = os.path.join(tmp, 'pv')
    run(['python3', os.path.join(skill, 'estilos', 'voz_eleven.py'), os.path.join(tmp, 'p.json'), vdir, '--voz', VOZ, '--velocidade', '1.15'])
    wav = os.path.join(vdir, 'p1.wav'); d = dur(wav) + 0.5
    fr = os.path.join(tmp, 'fr.png')
    run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-ss', str(T), '-i', original, '-frames:v', '1', fr])
    bg = ImageEnhance.Brightness(Image.open(fr).convert('RGB')).enhance(.45).convert('RGBA')
    bg.alpha_composite(pose('apontando', 840), (40, 860))
    g = ImageDraw.Draw(bg); f1, f2, f3 = ImageFont.truetype(FONT, 64), ImageFont.truetype(FONT, 80), ImageFont.truetype(FONT, 44)
    g.rounded_rectangle((60, 300, 1020, 760), 48, fill='#FFFDF7')
    g.polygon([(300, 760), (420, 760), (330, 880)], fill='#FFFDF7')
    g.text((540, 420), 'PERA AÍ!', font=f2, fill='#E0453A', anchor='mm')
    g.text((540, 540), 'VOCÊ AINDA NÃO SEGUE?' if plataforma != 'youtube' else 'AINDA NÃO É INSCRITO?', font=f1, fill='#1E2127', anchor='mm')
    g.text((540, 660), chamada, font=f1, fill='#2E7BEA', anchor='mm')
    g.rounded_rectangle((330, 120, 750, 210), 45, fill='#FFD21F')
    g.text((540, 165), '❚❚ PAUSADO', font=f3, fill='#1E2127', anchor='mm')
    still = os.path.join(tmp, 'still.png'); bg.convert('RGB').save(still)
    a, p, b = (os.path.join(tmp, x) for x in ('a.mp4', 'p.mp4', 'b.mp4'))
    run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', base, '-t', str(T)] + ENC + [a])
    run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-framerate', '30', '-i', still, '-i', wav, '-filter_complex',
         '[0:v]format=yuv420p,loop=-1:1,trim=duration=%.3f[v];[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,apad,atrim=0:%.3f[a]' % (d, d),
         '-map', '[v]', '-map', '[a]'] + ENC + [p])
    run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-ss', str(T), '-i', base] + ENC + [b])
    lst = os.path.join(tmp, 'l.txt'); open(lst, 'w').write(''.join(f"file '{x}'\n" for x in (a, p, b)))
    run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', out])


def main():
    src, out = sys.argv[1], sys.argv[2]; args = sys.argv[3:]
    plataforma = args[args.index('--plataforma') + 1] if '--plataforma' in args else 'instagram'
    skill = args[args.index('--skill') + 1] if '--skill' in args else (glob.glob('/root/.claude/skills/**/videos-animados', recursive=True) or [''])[0]
    tmp = tempfile.mkdtemp(prefix='personagem_')
    base = src
    if '--avatar' in args:
        base = os.path.join(tmp, 'avatar.mp4'); avatar(src, base, tmp)
    if '--pausa' in args:
        T = float(args[args.index('--pausa') + 1])
        pausa(base, src, T, out + '.tmp.mp4', plataforma, skill, tmp)
    else:
        run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', base, '-c', 'copy', '-movflags', '+faststart', out + '.tmp.mp4'])
    os.replace(out + '.tmp.mp4', out)
    print(json.dumps({'saida': out, 'duracao_s': round(dur(out), 1)}))


if __name__ == '__main__':
    main()
