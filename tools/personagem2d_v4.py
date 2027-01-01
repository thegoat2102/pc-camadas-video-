#!/usr/bin/env python3
"""Personagem 2D v4 animado (desenho da folha aprovada em 31/12: 4,5 cabeças, casaco aberto, camiseta
branca com divisas, fone gamer). Boca pelas palavras, gestos pelo que é dito, escala gigante/médio/pequeno,
braços e pernas com IK e cotovelo/joelho suave, tudo em mola.

Uso: python3 tools/personagem2d_v4.py ENTRADA.mp4 SAIDA.mp4 --palavras words.json [--alvo 540,1000]
"""
import json, math, os, subprocess, sys
import cairo, numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from personagem2d import roteiro, visemas, Mola, ESCALA, FORMA, ik, suave, pinta, FPS
from personagem2d import MOL, MOL_S, MOL_L, BRANCO, CINZA, CALCA, CALCA_S, PELE, PELE_S, OUT
import folha_personagem as F
import perfil_v4 as PF

OE, OD = (-122, -680), (122, -680)


def corpo(ctx, P):
    pel, omb, lean = P['pel'], P['omb'], P['lean']
    qe = (-56 * math.cos(pel), -390 + 56 * math.sin(pel)); qd = (56 * math.cos(pel), -390 - 56 * math.sin(pel))
    for q, pe, lado in ((qe, P['pe_e'], -1), (qd, P['pe_d'], 1)):
        tor = (pe[0], pe[1] - 40)
        joe, _ = ik(q, tor, 176, 172, lado)
        F.membro_curvo(ctx, q, joe, tor, 44, 30, CALCA, CALCA_S)
        x, y = pe[0] + lado * 10, pe[1]
        suave(ctx, [(x - 50, y - 6), (x - 42, y - 46), (x - 4, y - 58), (x + 38, y - 46), (x + 54, y - 8), (x, y + 2)]); pinta(ctx, BRANCO, 5, CINZA)
        ctx.new_path(); ctx.rectangle(x - 54, y - 12, 110, 16); pinta(ctx, CINZA, 4)
        ctx.set_source_rgb(*OUT); ctx.set_line_width(3)
        for k in range(3):
            ctx.move_to(x - 14, y - 46 + k * 10); ctx.line_to(x + 14, y - 46 + k * 10); ctx.stroke()
    ctx.save(); ctx.translate(lean, 0); ctx.translate(0, -560); ctx.rotate(omb); ctx.translate(0, 560)
    bracos = {}
    for k, om, lado in (('e', (OE[0] + 6, OE[1] + 14), -1), ('d', (OD[0] - 6, OD[1] + 14), 1)):
        alvo = (P['mao_' + k][0] - lean, P['mao_' + k][1])
        if P.get('joinha') and k == 'd':
            cot = (214, -560); pul = alvo
        elif P.get('explica'):  # falando com as mãos: cotovelo junto do corpo, um pouco para fora; antebraço vem para frente
            cot = (lado * 204, -556 + (P['mao_' + k][1] + 600) * 0.3); pul = alvo
        else:
            cot, pul = ik(om, alvo, 160, 150, lado)  # cotovelo sempre para FORA (nunca entra na barriga)
        F.membro_curvo(ctx, om, ((om[0] + cot[0]) / 2 + lado * 6, (om[1] + cot[1]) / 2), cot, 33, 29, MOL, MOL_S)
        bracos[k] = (cot, pul, lado)
    # capuz, camiseta, casaco aberto
    suave(ctx, [(-92, -716), (0, -736), (92, -716), (66, -680), (-66, -680)]); pinta(ctx, MOL_S, 5)
    suave(ctx, [(-58, -694), (0, -676), (58, -694), (70, -560), (74, -404), (0, -396), (-74, -404), (-70, -560)]); pinta(ctx, BRANCO, 5, CINZA)
    ctx.new_path(); ctx.arc(0, -694, 26, 0, math.pi); ctx.set_source_rgb(*CINZA); ctx.set_line_width(5); ctx.stroke()
    ctx.new_path(); ctx.set_source_rgb(*MOL); ctx.set_line_width(11); ctx.set_line_join(cairo.LINE_JOIN_MITER)
    for k in range(3):
        y = -612 + k * 28; ctx.move_to(-34, y); ctx.line_to(0, y + 22); ctx.line_to(34, y); ctx.stroke()
    for lado in (-1, 1):
        suave(ctx, [(lado * 46, -706), (lado * 100, -702), (lado * 136, -686), (lado * 152, -650), (lado * 150, -604), (lado * 120, -470), (lado * 116, -402),
                    (lado * 62, -396), (lado * 54, -470), (lado * 50, -600)]); pinta(ctx, MOL, 6, MOL_S)
        ctx.new_path(); ctx.move_to(lado * 116, -426); ctx.line_to(lado * 62, -420); ctx.line_to(lado * 62, -398); ctx.line_to(lado * 116, -402); ctx.close_path(); pinta(ctx, MOL_L, 4)
        ctx.new_path(); ctx.set_source_rgb(*BRANCO); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(lado * 50, -690); ctx.curve_to(lado * 48, -600, lado * 54, -500, lado * 60, -430); ctx.stroke()
        ctx.set_source_rgb(*OUT); ctx.set_line_width(4); ctx.move_to(lado * 78, -520); ctx.line_to(lado * 104, -470); ctx.stroke()
        ctx.set_source_rgb(*BRANCO); ctx.set_line_width(5); ctx.move_to(lado * 40, -700); ctx.curve_to(lado * 40, -680, lado * 44, -650, lado * 46 + P['cordao'] * lado, -630); ctx.stroke()
    # pescoço e cabeça
    ctx.new_path(); ctx.rectangle(-22, -716, 44, 36); pinta(ctx, PELE, 5, PELE_S)
    F.cabeca(ctx, lean * 0.2, -804, P['expr'], P['inclina'], P['visema'], P['pisca'], P['olhar'])
    # antebraços e mãos na frente do casaco
    for k in ('e', 'd'):
        cot, pul, lado = bracos[k]
        F.membro_curvo(ctx, cot, ((cot[0] + pul[0]) / 2 + lado * 5, (cot[1] + pul[1]) / 2 + 4), pul, 29, 25, MOL, MOL_S)
        ang = math.atan2(pul[1] - cot[1], pul[0] - cot[0]); tipo = P['tipo_' + k]
        if tipo == 'joinha':
            ang = -math.pi / 2
        if tipo == 'palma':
            ang = -math.pi / 2 + lado * 0.45; tipo = 'aberta'
        F.mao_luva(ctx, (pul[0] + 4 * math.cos(ang), pul[1] + 4 * math.sin(ang)), ang, tipo, lado)
    ctx.restore()


def alvos(gesto, t, falando, alvo_local):
    sw = math.sin(t * 9)
    if gesto == 'explicar':
        b = 16 * math.sin(t * 8.5) if falando else 0; b2 = 14 * math.sin(t * 6.1 + 1.3) if falando else 0
        if int(t / 1.7) % 2 == 0:  # assimétrico: uma mão explica, a outra descansa (troca a cada 1,7 s)
            return (-262, -630 + b), (170, -420 + 4 * math.sin(t * 2)), 'palma', 'relaxada'
        return (-150, -412 + 4 * math.sin(t * 2)), (282, -598 + b2), 'relaxada', 'palma'
    if gesto == 'susto':
        return (-214, -860), (236, -930), 'aberta', 'aberta'
    if gesto == 'comemorar':
        p = 40 * math.sin(t * 10)
        return (-210, -720 + p * 0.3), (180, -1010 - p), 'punho', 'punho'
    if gesto == 'joinha':
        return (-160, -392), (236, -720 + 8 * math.sin(t * 6)), 'relaxada', 'joinha'
    if gesto == 'andar':
        return (-162 + 26 * sw, -396), (162 + 26 * sw, -396), 'relaxada', 'relaxada'
    if gesto in ('apontar', 'baixo'):
        tx, ty = alvo_local
        lado = 'd' if tx >= 0 else 'e'
        om = OD if lado == 'd' else OE
        d = math.hypot(tx - om[0], ty - om[1]) or 1; r = 296
        m = (om[0] + (tx - om[0]) / d * r, om[1] + (ty - om[1]) / d * r)
        cint = (-140, -450) if lado == 'd' else (140, -450)
        return (cint, m, 'punho', 'aponta') if lado == 'd' else (m, cint, 'aponta', 'punho')
    return (-160, -392 + 3 * math.sin(t * 2)), (160, -392 + 3 * math.sin(t * 2 + 1)), 'relaxada', 'relaxada'


def main():
    src, out = sys.argv[1], sys.argv[2]; a = sys.argv[3:]
    words = json.load(open(a[a.index('--palavras') + 1]))
    alvo = tuple(int(v) for v in a[a.index('--alvo') + 1].split(',')) if '--alvo' in a else (540, 1000)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    n = int(dur * FPS); vis = visemas(words, n); lin = roteiro(words, dur)
    ESC = {'gigante': (1.5, 2520), 'medio': (0.85, 1820), 'pequeno': (0.38, 1700)}
    S = Mola(ESC['gigante'][0], 55, 0.62); Y = Mola(ESC['gigante'][1], 55, 0.62); X = Mola(540, 45, 0.8)
    MX = {k: Mola(v, 110, 0.6) for k, v in (('ex', -160), ('ey', -392), ('dx', 160), ('dy', -392))}
    BW = Mola(40, 900, 0.85); BH = Mola(3, 900, 0.85); INC = Mola(0, 50, 0.6); LEAN = Mola(0, 40, 0.7); OLH = Mola(0, 60, 0.8)
    PEL = Mola(0, 40, 0.7); OMB = Mola(0, 40, 0.7)
    inicios = sorted(w[1] for w in words)
    W, H = 1080, 1920
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', 'pipe:0',
                             '-filter_complex', '[0:v][1:v]overlay=0:0:shortest=1[v]', '-map', '[v]', '-map', '0:a?',
                             '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'copy', out + '.tmp.mp4'], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        c = next((c for c in lin if c[0] <= t < c[1]), lin[-1]); esc, gesto = c[2], c[3]
        s_alvo, y_alvo = ESC[esc]
        if gesto == 'andar':
            u = min(1, (t - c[0]) / (c[1] - c[0])); x_alvo = c[4] + (c[5] - c[4]) * (u * u * (3 - 2 * u))
        else:
            x_alvo = c[4] if esc != 'gigante' else 540
        s = S.passo(s_alvo); y = Y.passo(y_alvo); x = X.passo(x_alvo)
        falando = vis[i] != 'X'
        alvo_local = ((alvo[0] - x) / s, (alvo[1] - y) / s) if gesto == 'apontar' else (230, 60)
        me, md, te, td = alvos(gesto, t, falando, alvo_local)
        if any(0 <= t - w0 < 1 / FPS for w0 in inicios) and gesto == 'explicar':
            MX['ey'].vel -= 240; MX['dy'].vel -= 240
        P = {'t': t}
        P['mao_e'] = (MX['ex'].passo(me[0]), MX['ey'].passo(me[1])); P['mao_d'] = (MX['dx'].passo(md[0]), MX['dy'].passo(md[1]))
        P['tipo_e'], P['tipo_d'] = te, td
        P['explica'] = gesto == 'explicar'; P['joinha'] = gesto == 'joinha'
        P['lean'] = LEAN.passo(14 if td == 'aponta' else (-14 if te == 'aponta' else 0))
        cp = gesto in ('explicar', 'apontar', 'joinha', 'baixo')
        P['pel'] = PEL.passo(math.radians(4) if cp else 0); P['omb'] = OMB.passo(math.radians(-3) if cp else 0)
        ant = [w0 for w0 in inicios if w0 <= t]
        nod = 0.05 * math.exp(-(t - ant[-1]) * 8) if ant and falando else 0
        P['inclina'] = INC.passo(0.05 * math.sin(t * 2.7) * (1 if falando else 0.3) + nod + (-0.06 if cp else 0))
        P['pisca'] = {0: 0.5, 1: 1.0, 2: 1.0, 3: 0.5}.get(i % 97, 0.0) if gesto != 'susto' else 0.0
        P['olhar'] = OLH.passo(1 if (gesto == 'apontar' and alvo[0] > x) else (-1 if gesto == 'apontar' else 0))
        P['expr'] = {'susto': 'susto', 'comemorar': 'feliz'}.get(gesto, 'neutro')
        bw, bh = FORMA[vis[i]]
        if gesto == 'susto':
            bw, bh = FORMA['O'][0] * 1.1, FORMA['O'][1] * 1.3
        P['visema'] = (BW.passo(bw * 0.9), BH.passo(bh * 0.9), vis[i])
        P['cordao'] = 3 * math.sin(t * 4)
        if gesto == 'andar':
            ph = t * 9
            fase = math.pi * abs(x - c[4]) / max(1e-3, s) / 290.0
            y -= (1 - abs(math.sin(fase))) * 12 * s; P['pe_e'], P['pe_d'] = (-62, 0), (62, 0)
        else:
            P['pe_e'], P['pe_d'] = ((-62, 0), (78, -4)) if cp else ((-62, 0), (62, 0))
        if gesto == 'comemorar':
            y -= 26 * s * max(0, math.sin((t - c[0]) * 7))
        if gesto == 'susto':
            y -= 40 * s * max(0, math.sin((t - c[0]) * 12)) * math.exp(-(t - c[0]) * 3)
        ctx = cairo.Context(surf); ctx.set_operator(cairo.OPERATOR_CLEAR); ctx.paint(); ctx.set_operator(cairo.OPERATOR_OVER)
        ctx.save(); ctx.translate(x, y); ctx.scale(s * 150, s * 22); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 0.30); ctx.fill()
        ctx.translate(x, y); ctx.scale(s, s * (1 + 0.008 * math.sin(t * 2.3)))
        if gesto == 'andar':  # anda DE LADO (perfil), virado para onde vai
            dirx = 1 if c[5] >= c[4] else -1
            fase = math.pi * abs(x - c[4]) / max(1e-3, s) / 290.0
            ctx.scale(dirx, 1); PF.corpo_perfil(ctx, P, fase)
        else:
            corpo(ctx, P)
        surf.flush()
        A = np.ndarray((H, W, 4), np.uint8, buffer=surf.get_data())
        al = A[..., 3]; r = max(5, int(7 * min(1.0, s * 1.6)))
        borda = cv2.dilate(al, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
        borda = cv2.GaussianBlur(borda, (3, 3), 0).astype(np.float32) / 255 * 0.92
        af = al.astype(np.float32) / 255; fr = np.empty_like(A)
        for ch in range(3):
            fr[..., ch] = np.clip(A[..., ch] + 255 * borda * (1 - af), 0, 255)
        fr[..., 3] = np.clip((af + borda * (1 - af)) * 255, 0, 255)
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit('ffmpeg falhou')
    os.replace(out + '.tmp.mp4', out); print(out)


if __name__ == '__main__':
    main()
