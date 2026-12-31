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

FALA_1 = ['apontar_dir', 'explicando', 'contando', 'joinha', 'explicando']
FALA_2 = ['apontar_esq', 'explicando', 'joinha', 'contando', 'explicando']


def main():
    src, out = sys.argv[1], sys.argv[2]; a = sys.argv[3:]
    alt = int(a[a.index('--altura') + 1]) if '--altura' in a else 300
    chao = int(a[a.index('--chao') + 1]) if '--chao' in a else 1680
    ANIM = os.path.join(AQUI, '..', 'assets', 'personagem', 'anim')
    meta = json.load(open(os.path.join(ANIM, 'quadros.json')))
    esc = alt / 330.0
    S = {}
    CW, CH = int(alt * 1.0), int(alt * 1.06)
    for k, m in meta.items():
        keys = []
        for q in range(1, m['n'] + 1):
            im = Image.open(os.path.join(ANIM, k, f'{q:02d}.png')).convert('RGBA')
            im = im.resize((max(1, int(im.width * esc)), max(1, int(im.height * esc))), Image.LANCZOS)
            keys.append(canvas(im, m['pe_x'] * esc, CW, CH))
        if k.startswith('andar') or k == 'parado':
            S[k] = sequencia(keys, 1, laco=True)  # 30 desenhados -> 60 quadros, em ciclo
        else:
            # gesto: usa o maior trecho sem "pulo" de pose (IoU da silhueta >= 0,8) e toca indo e voltando
            iou = [((a[..., 3] > 40) & (b[..., 3] > 40)).sum() / max(1, ((a[..., 3] > 40) | (b[..., 3] > 40)).sum()) for a, b in zip(keys, keys[1:])]
            best, cur, ini = (0, 0), 0, 0
            for q, v_ in enumerate(iou):
                if v_ >= 0.8:
                    cur += 1
                    if cur > best[1] - best[0]:
                        best = (ini, ini + cur)
                else:
                    cur = 0; ini = q + 1
            ida = sequencia(keys[best[0]:best[1] + 1], 1)
            S[k] = ida + ida[-2:0:-1]
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    n = int(dur * FPS)
    o, v = volume(src, n)

    # roteiro de movimento: (início, fim, ação, x0, x1, gesto)
    X1, X2 = 230, 840
    t_in = min(1.4, dur * 0.15)
    plano = [(0, t_in, 'andar', -alt * 0.4, X1, None)]
    t = t_in; fim = max(t_in + 1.0, dur - 2.0)
    meio = dur * 0.5 if dur > 9 else None
    i_g = 0; lado = 1
    while t < fim:
        if meio and lado == 1 and t >= meio:
            tw = 2.0; plano.append((t, t + tw, 'andar', X1, X2, None)); t += tw; lado = 2; i_g = 0; continue
        lista = FALA_1 if lado == 1 else FALA_2
        d = min(2.0, fim - t)
        if meio and lado == 1 and t + d > meio:
            d = max(0.6, meio - t)
        x = X1 if lado == 1 else X2
        plano.append((t, t + d, 'gesto', x, x, lista[i_g % len(lista)])); t += d; i_g += 1
    xf = X1 if lado == 1 else X2
    plano.append((fim, dur + 1, 'gesto', xf, xf, 'comemorando'))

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
            x = x0 + (x1 - x0) * u
            seq = S['andar_dir']; im = seq[k % len(seq)]; dy = 0
        else:
            seq = S[g]; x = x0
            im = seq[k % len(seq)]; dy = 0
        fx = im.width / 2
        can = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
        can.alpha_composite(sombra, (int(x - sombra.width / 2), int(chao - sombra.height / 2)))
        if k < 5:  # troca de movimento: corte seco com um leve "estica e encolhe" (sem fantasma)
            q = 1 + 0.05 * math.cos(k * math.pi / 4) * (1 - k / 5)
            im = im.resize((int(im.width / q), int(im.height * q)), Image.BICUBIC); fx = im.width / 2
        can.alpha_composite(im, (int(x - fx), int(chao - im.height + dy)))
        if s != ant_seg and ant is not None:
            congela = ant; ant_seg = s; kk = 0
        elif s != ant_seg:
            congela = None; ant_seg = s; kk = 0
        kk += 1
        proc.stdin.write(can.tobytes()); ant = can
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit('ffmpeg falhou')
    os.replace(out + '.tmp.mp4', out)
    print(out)


if __name__ == '__main__':
    main()
