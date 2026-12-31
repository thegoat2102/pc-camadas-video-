#!/usr/bin/env python3
"""Personagem NARRANDO: boca abre e fecha com a voz, corpo balança, braço mexe, pose troca nas pausas da fala.

Uso: python3 tools/avatar_fala.py ENTRADA.mp4 SAIDA.mp4 [--altura 480] [--x DIREITA] [--base Y_DOS_PES]
Chamado por tools/personagem.py --avatar. Sem IA de imagem, sem custo: a boca é desenhada por cima do rosto
(o rosto original é limpo com inpaint e a boca nova abre de acordo com o volume da voz em cada quadro).
"""
import math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
POSES = os.path.join(AQUI, '..', 'assets', 'personagem')
FPS = 30
# boca: (esquerda, centro, direita) da linha da boca fechada; limpar: retângulo do inpaint
BOCA = {
    'apontando': dict(L=(238, 213), C=(266, 220), R=(298, 212), limpar=(232, 206, 303, 234)),
    'confiante': dict(L=(100, 206), C=(127, 209), R=(160, 197), limpar=(96, 194, 164, 214)),
    'pensando': dict(L=(110, 222), C=(130, 225), R=(166, 214), limpar=(106, 210, 170, 230)),
    'placa': dict(L=(150, 197), C=(178, 204), R=(211, 191), limpar=(138, 186, 216, 210)),
    'surpreso': dict(L=(145, 222), C=(165, 227), R=(185, 222), limpar=(142, 208, 188, 241)),
}
# braço que mexe: polígono do braço, pivô no ombro, amplitude (graus)
BRACO = {
    'apontando': dict(poly=[(0, 170), (190, 205), (196, 300), (0, 290)], pivo=(200, 262), amp=6.0),
    'comemorando': dict(poly=[(0, 0), (100, 0), (150, 140), (178, 240), (120, 262), (55, 150), (0, 120)], pivo=(160, 236), amp=9.0),
}
CICLO = ['apontando', 'confiante', 'pensando', 'placa', 'apontando', 'surpreso']


def quad(p0, p1, p2, n=24):
    """Curva quadrática que PASSA por p1 no meio."""
    c = (2 * p1[0] - (p0[0] + p2[0]) / 2, 2 * p1[1] - (p0[1] + p2[1]) / 2)
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]


def limpa(nome):
    im = Image.open(os.path.join(POSES, nome + '.png')).convert('RGBA')
    if nome not in BOCA:
        return im
    a = np.array(im); x0, y0, x1, y1 = BOCA[nome]['limpar']
    m = np.zeros(a.shape[:2], np.uint8); cv2.ellipse(m, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, 255, -1)
    rgb = cv2.inpaint(np.ascontiguousarray(a[..., :3]), m, 7, cv2.INPAINT_TELEA)
    rgb = np.where(m[..., None] > 0, cv2.GaussianBlur(rgb, (5, 5), 0), a[..., :3])
    a[..., :3] = rgb
    return Image.fromarray(a, 'RGBA')


def boca(im, nome, o):
    """Desenha a boca com abertura o (0 = fechada, 1 = bem aberta), supersample 4x."""
    b = BOCA[nome]; S = 4
    L, C, R = b['L'], b['C'], b['R']; w = R[0] - L[0]
    x0, y0 = L[0] - 6, min(L[1], R[1]) - 8; x1, y1 = R[0] + 6, C[1] + int(0.42 * w) + 8
    lay = Image.new('RGBA', ((x1 - x0) * S, (y1 - y0) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    P = lambda pts: [((x - x0) * S, (y - y0) * S) for x, y in pts]
    up = quad(L, C, R)
    if o < 0.06:
        d.line(P(up), fill=(118, 52, 44, 255), width=int(2.4 * S), joint='curve')
    else:
        H = o * 0.36 * w
        Lb, Rb = (L[0] + 0.06 * w, L[1] + 0.2 * H), (R[0] - 0.06 * w, R[1] + 0.2 * H)
        lo = quad(Lb, (C[0], C[1] + H), Rb)
        poly = P(up) + P(lo[::-1])
        d.polygon(poly, fill=(66, 18, 22, 255))
        mask = Image.new('L', lay.size, 0); ImageDraw.Draw(mask).polygon(poly, fill=255)
        det = Image.new('RGBA', lay.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(det)
        th = max(2.0, min(0.32 * H, 5.0))
        dd.polygon(P(up) + P([(x, y + th) for x, y in up[::-1]]), fill=(246, 240, 234, 255))
        tw, tht = 0.5 * w, 0.5 * H
        dd.ellipse([((C[0] - tw / 2) - x0) * S, ((C[1] + H - tht) - y0) * S, ((C[0] + tw / 2) - x0) * S, ((C[1] + H + tht * .4) - y0) * S], fill=(196, 86, 92, 255))
        lay.paste(det, (0, 0), Image.fromarray(np.minimum(np.array(mask), np.array(det.split()[3]))))
        d.line(P(up), fill=(118, 52, 44, 255), width=int(2.0 * S), joint='curve')
        d.line(P(lo), fill=(170, 84, 74, 230), width=int(2.0 * S), joint='curve')
    lay = lay.resize((x1 - x0, y1 - y0), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.35))
    out = im.copy(); out.alpha_composite(lay, (x0, y0)); return out


def braco(im, nome, ang):
    if nome not in BRACO or abs(ang) < 0.05:
        return im
    b = BRACO[nome]
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(b['poly'], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.2))
    arm = Image.new('RGBA', im.size, (0, 0, 0, 0)); arm.paste(im, (0, 0), m)
    a = np.array(im); a[..., 3] = (a[..., 3] * (1 - np.array(m) / 255.0)).astype(np.uint8)
    corpo = Image.fromarray(a, 'RGBA')
    arm = arm.rotate(ang, resample=Image.BICUBIC, center=b['pivo'])
    out = Image.new('RGBA', im.size, (0, 0, 0, 0)); out.alpha_composite(arm); out.alpha_composite(corpo)
    return out


def volume(video, n):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', video, '-vn', '-ac', '1', '-ar', '16000',
                          '-af', 'highpass=f=250,lowpass=f=3500', '-f', 's16le', '-'], capture_output=True).stdout
    s = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0; hop = 16000 // FPS
    s = np.pad(s, (0, max(0, (n + 1) * hop - len(s))))
    r = np.array([np.sqrt(np.mean(s[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    db = 20 * np.log10(r + 1e-9); lo, hi = np.percentile(db, 20), np.percentile(db, 95)
    v = np.clip((db - lo - 4) / max(hi - lo - 4, 1e-3), 0, 1) ** 0.8
    o = np.zeros(n); cur = 0.0
    for i in range(n):  # abre rápido, fecha um pouco mais devagar; tremidinha de sílaba
        tgt = v[i] * (0.75 + 0.25 * math.sin(i * 2.1))
        cur += (tgt - cur) * (0.75 if tgt > cur else 0.5); o[i] = cur
    return o, v


def main():
    src, out = sys.argv[1], sys.argv[2]; a = sys.argv[3:]
    card = '--card' in a
    alt = int(a[a.index('--altura') + 1]) if '--altura' in a else (780 if card else 480)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    n = int(dur * FPS)
    o, v = volume(src, n)
    # troca de pose nas pausas (>= 0,2 s de silêncio) com no mínimo 3 s entre trocas; últimos 2,5 s = comemorando
    trocas, sil, ult = [0], 0, 0
    for i in range(n):
        sil = sil + 1 if v[i] < 0.08 else 0
        if sil == 6 and i - ult >= 3 * FPS and i < n - 3 * FPS:
            trocas.append(i); ult = i
    fim = max(0, n - int(2.5 * FPS))
    poses = {k: limpa(k) for k in set(CICLO + ['comemorando'])}
    if card:  # "câmera do narrador": cartão no canto, personagem do joelho pra cima, boca maior na tela
        W, H = 460, 600; X, Y = 1080 - W - 18, 1660 - H
        fundo = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(fundo)
        for yy in range(H):
            c = int(30 + 22 * yy / H); g.line([(0, yy), (W, yy)], fill=(c, c + 3, c + 10, 238))
        clip = Image.new('L', (W, H), 0); ImageDraw.Draw(clip).rounded_rectangle((0, 0, W - 1, H - 1), 40, fill=255)
        borda = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(borda).rounded_rectangle((3, 3, W - 4, H - 4), 38, outline=(255, 210, 31, 255), width=7)
    else:
        W, H = int(alt * 1.25), int(alt * 1.12); X, Y = 1080 - W + int(W * .12), 1660 - H
    proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', 'pipe:0',
                             '-filter_complex', f'[0:v][1:v]overlay=x={X}:y={Y}:shortest=1[v]', '-map', '[v]', '-map', '0:a?',
                             '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'copy', out + '.tmp.mp4'], stdin=subprocess.PIPE)
    seg = 0; prev = None; congela = None
    for i in range(n):
        if seg + 1 < len(trocas) and i >= trocas[seg + 1]:
            seg += 1
        nome = 'comemorando' if i >= fim else CICLO[seg % len(CICLO)]
        ini = fim if nome == 'comemorando' else trocas[seg]
        k = i - ini; t = i / FPS
        im = poses[nome]
        if nome in BOCA:
            im = boca(im, nome, float(o[i]))
        ang = BRACO.get(nome, {}).get('amp', 0) * (math.sin(t * (7.0 if nome == 'comemorando' else 2.4)) * 0.6 + o[i] * 0.6)
        im = braco(im, nome, ang)
        # corpo: entra com "pop", balança, respira e acena a cabeça com a voz
        pop = 1 + 0.08 * math.exp(-k / 3.0) * math.cos(k * 0.9) if k < 12 else 1.0
        esc = alt / im.height * pop
        im = im.resize((max(1, int(im.width * esc)), max(1, int(im.height * esc * (1 + 0.012 * math.sin(t * 2.3))))), Image.BICUBIC)
        im = im.rotate(2.2 * math.sin(t * 1.4) + 1.5 * o[i] * math.sin(t * 5), resample=Image.BICUBIC, expand=True, center=(im.width / 2, im.height))
        can = fundo.copy() if card else Image.new('RGBA', (W, H), (0, 0, 0, 0))
        pe = int(alt * 0.30) if card else 0
        can.alpha_composite(im, (int(W / 2 - im.width / 2 + (25 if card else 0)), int(H - im.height + pe - 6 * o[i])))
        if card:
            can.putalpha(Image.fromarray(np.minimum(np.array(can.split()[3]), np.array(clip)))); can.alpha_composite(borda)
        if k == 0:
            congela = prev
        if congela is not None and k < 5:
            can = Image.blend(congela, can, (k + 1) / 5)
        proc.stdin.write(can.tobytes())
        prev = can
    proc.stdin.close(); rc = proc.wait()
    if rc != 0:
        sys.exit('ffmpeg falhou')
    os.replace(out + '.tmp.mp4', out)
    print(out)


if __name__ == '__main__':
    main()
