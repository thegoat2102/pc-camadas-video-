#!/usr/bin/env python3
"""Personagem PEQUENO, de corpo inteiro, andando DENTRO da cena e explicando (visão do Diogo, 31/12).

Uso: python3 tools/personagem_cena.py ENTRADA.mp4 SAIDA.mp4 [--altura 300] [--chao 1680]

Ele entra andando pela esquerda, para do lado da peça, aponta e gesticula enquanto a voz fala,
atravessa a tela no meio do vídeo (vídeos de mais de 9 s), aponta de novo e comemora no fim.
Ele é menor que a peça e nunca cobre a tela: altura padrão 300 px num vídeo de 1920.
Quadros: assets/personagem/cena/ (folha de poses do Orion, 31/12), com âncora nos pés.
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
CENA = os.path.join(AQUI, '..', 'assets', 'personagem', 'cena')
FPS = 30
sys.path.insert(0, AQUI)
from avatar_fala import volume  # noqa: E402
import cv2  # noqa: E402


def canvas(im, fx, W, H):
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); c.alpha_composite(im, (int(W / 2 - fx), H - im.height)); return np.array(c).astype(np.float32)


def meio(A, B, t):
    """Quadro intermediário entre A e B (RGBA float) por fluxo óptico nos dois sentidos."""
    ga = cv2.cvtColor(A[..., :3].astype(np.uint8), cv2.COLOR_RGB2GRAY) * (A[..., 3] > 20)
    gb = cv2.cvtColor(B[..., :3].astype(np.uint8), cv2.COLOR_RGB2GRAY) * (B[..., 3] > 20)
    fab = cv2.calcOpticalFlowFarneback(ga.astype(np.uint8), gb.astype(np.uint8), None, 0.5, 4, 21, 4, 7, 1.5, 0)
    fba = cv2.calcOpticalFlowFarneback(gb.astype(np.uint8), ga.astype(np.uint8), None, 0.5, 4, 21, 4, 7, 1.5, 0)
    h, w = ga.shape; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    wa = cv2.remap(A, gx + t * fba[..., 0], gy + t * fba[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    wb = cv2.remap(B, gx + (1 - t) * fab[..., 0], gy + (1 - t) * fab[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return wa * (1 - t) + wb * t


def sequencia(keys, entre, laco=False):
    seq = []
    pares = list(zip(keys, keys[1:] + ([keys[0]] if laco else [])))
    for A, B in pares:
        seq.append(A)
        for j in range(1, entre + 1):
            seq.append(meio(A, B, j / (entre + 1)))
    if not laco:
        seq.append(keys[-1])
    return [Image.fromarray(np.clip(q, 0, 255).astype(np.uint8), 'RGBA') for q in seq]

FALA_1 = ['apontar_esq', 'maos', 'contando', 'polegar', 'pensando']
FALA_2 = ['apontar_dir', 'maos', 'acenar', 'contando', 'polegar']


def main():
    src, out = sys.argv[1], sys.argv[2]; a = sys.argv[3:]
    alt = int(a[a.index('--altura') + 1]) if '--altura' in a else 300
    chao = int(a[a.index('--chao') + 1]) if '--chao' in a else 1680
    meta = json.load(open(os.path.join(CENA, 'quadros.json')))
    esc = alt / 420.0
    Q = {}
    for k, fs in meta.items():
        Q[k] = []
        for m in fs:
            im = Image.open(os.path.join(CENA, m['arq'])).convert('RGBA')
            im = im.resize((max(1, int(im.width * esc)), max(1, int(im.height * esc))), Image.LANCZOS)
            Q[k].append((im, int(m['pe_x'] * esc)))
    Q['andar'] = Q['andar'][:4]
    # tudo no mesmo canvas, pés no mesmo ponto, e com quadros intermediários (30 quadros/s, sem "pulo")
    CW, CH = int(alt * 1.25), int(alt * 1.12)
    S = {}
    for k, fr in Q.items():
        keys = [canvas(im, fx, CW, CH) for im, fx in fr]
        S[k] = sequencia(keys, 5, laco=True) if k == 'andar' else (sequencia(keys, 3) if len(keys) > 1 else [Image.fromarray(keys[0].astype(np.uint8), 'RGBA')])
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    n = int(dur * FPS)
    o, v = volume(src, n)

    # roteiro de movimento: (início, fim, ação, x0, x1, gesto)
    X1, X2 = 230, 840
    t_in = min(1.4, dur * 0.15)
    plano = [(0, t_in, 'andar', -alt * 0.4, X1, None)]
    t = t_in; fim = max(t_in + 1.0, dur - 1.6)
    meio = dur * 0.5 if dur > 9 else None
    i_g = 0; lado = 1
    while t < fim:
        if meio and lado == 1 and t >= meio:
            tw = 2.0; plano.append((t, t + tw, 'andar', X1, X2, None)); t += tw; lado = 2; i_g = 0; continue
        lista = FALA_1 if lado == 1 else FALA_2
        d = min(2.4, fim - t)
        if meio and lado == 1 and t + d > meio:
            d = max(0.6, meio - t)
        x = X1 if lado == 1 else X2
        plano.append((t, t + d, 'gesto', x, x, lista[i_g % len(lista)])); t += d; i_g += 1
    xf = X1 if lado == 1 else X2
    plano.append((fim, dur + 1, 'gesto', xf, xf, 'comemorar'))

    sombra = Image.new('RGBA', (int(alt * 0.55), int(alt * 0.09)), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).ellipse((0, 0, sombra.width - 1, sombra.height - 1), fill=(0, 0, 0, 95))
    sombra = sombra.filter(ImageFilter.GaussianBlur(alt * 0.02))

    proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1080x1920', '-r', str(FPS), '-i', 'pipe:0',
                             '-filter_complex', '[0:v][1:v]overlay=0:0:shortest=1[v]', '-map', '[v]', '-map', '0:a?',
                             '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'copy', out + '.tmp.mp4'], stdin=subprocess.PIPE)
    ant = None; ant_seg = -1
    for i in range(n):
        tt = i / FPS
        s = next(k for k, p in enumerate(plano) if p[0] <= tt < p[1] or k == len(plano) - 1)
        t0, t1, acao, x0, x1, g = plano[s]
        k = int((tt - t0) * FPS)
        if acao == 'andar':
            u = min(1.0, (tt - t0) / max(t1 - t0, 1e-3))
            x = x0 + (x1 - x0) * (u * u * (3 - 2 * u))
            seq = S['andar']; im = seq[k % len(seq)]
            dy = -int(alt * 0.012 * abs(math.sin(k * math.pi * 2 / (len(seq) / 2))))
        else:
            seq = S[g]; x = x0; ent = len(seq) - 1
            if k <= ent:
                j = k
            else:  # segura o gesto; com voz, vai e volta suave entre os 2 últimos quadros-chave (fala com as mãos)
                span = min(4, ent)
                ph = (k - ent) / 9.0
                amp = 1.0 if v[i] > 0.12 else 0.0
                j = ent - int(round(span * amp * (0.5 - 0.5 * math.cos(ph * math.pi))))
            im = seq[j]
            dy = -int(3 * o[i]) + int(alt * 0.006 * math.sin(tt * 2.2))
        fx = im.width / 2
        can = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
        can.alpha_composite(sombra, (int(x - sombra.width / 2), int(chao - sombra.height / 2)))
        can.alpha_composite(im, (int(x - fx), int(chao - im.height + dy)))
        if s != ant_seg and ant is not None:
            congela = ant; ant_seg = s; kk = 0
        elif s != ant_seg:
            congela = None; ant_seg = s; kk = 0
        if congela is not None and kk < 6:
            can = Image.blend(congela, can, (kk + 1) / 7)
        kk += 1
        proc.stdin.write(can.tobytes()); ant = can
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit('ffmpeg falhou')
    os.replace(out + '.tmp.mp4', out)
    print(out)


if __name__ == '__main__':
    main()
