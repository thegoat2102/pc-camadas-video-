#!/usr/bin/env python3
"""Personagem 2D do PC em Camadas: desenhado em vetor, com esqueleto, boca sincronizada com as palavras
e gestos ligados ao que está sendo dito. A escala muda: às vezes gigante na tela (para a pessoa parar),
às vezes pequenininho perto da peça. Direção do Diogo, 31/12.

Uso:
  python3 tools/personagem2d.py ENTRADA.mp4 SAIDA.mp4 --palavras words.json [--alvo 540,1000]
words.json: [[palavra, início_s, fim_s], ...]  (o voz_eleven.py já gera; ou faster-whisper)

Regras dos gestos (pelas palavras):
- começo do vídeo: GIGANTE, falando com as mãos (abaixo do título)
- curto/queima/perigo/explode/estraga/frita...: GIGANTE de susto
- parafuso/placa/peça/cooler/memória/processador/fonte...: pequeno, apontando a peça
- legenda/descrição/comenta/link: médio, apontando para baixo
- inscreve/segue/curte: médio, joinha
- resto: pequeno explicando com as mãos; depois da metade atravessa a tela andando
- fim: comemorando
"""
import json, math, os, subprocess, sys, unicodedata
import numpy as np
import cairo

FPS = 30
OUT = (0.106, 0.114, 0.133)          # contorno
PELE = (0.957, 0.780, 0.631); PELE2 = (0.90, 0.69, 0.55)
MOLETOM = (0.137, 0.149, 0.180); MOLETOM2 = (0.20, 0.215, 0.255)
CALCA = (0.165, 0.176, 0.208); BRANCO = (0.97, 0.97, 0.97)
SOLA = (0.60, 0.63, 0.66); CABELO = (0.231, 0.141, 0.086)
FONE = (0.91, 0.925, 0.945); AZUL = (0.184, 0.502, 0.929)
IRIS = (0.29, 0.17, 0.10); BOCA = (0.42, 0.10, 0.12); LINGUA = (0.86, 0.42, 0.45)

SUSTO = {'curto', 'queima', 'queimar', 'queimou', 'explode', 'explodir', 'perigo', 'perigoso', 'estraga', 'estragar', 'frita', 'fritar', 'morre', 'morrer', 'trava', 'travar', 'cuidado', 'nunca'}
PECA = {'parafuso', 'parafusinho', 'parafuzinho', 'placa', 'peca', 'cooler', 'memoria', 'ram', 'processador', 'cpu', 'gpu', 'fonte', 'ssd', 'hd', 'cabo', 'pasta', 'gabinete', 'ventoinha', 'dissipador', 'slot', 'pente', 'chip'}
BAIXO = {'legenda', 'descricao', 'comenta', 'comentario', 'comentarios', 'link', 'numero'}
JOINHA = {'inscreve', 'segue', 'curte', 'inscrito', 'inscreva', 'siga'}
VIS = {'a': 'A', 'á': 'A', 'à': 'A', 'â': 'A', 'ã': 'A', 'e': 'E', 'é': 'E', 'ê': 'E', 'i': 'I', 'í': 'I', 'y': 'I',
       'o': 'O', 'ó': 'O', 'ô': 'O', 'õ': 'O', 'u': 'U', 'ú': 'U', 'm': 'MBP', 'b': 'MBP', 'p': 'MBP', 'f': 'FV', 'v': 'FV'}
FORMA = {'X': (34, 4), 'MBP': (40, 2), 'C': (46, 18), 'A': (62, 54), 'E': (72, 30), 'I': (70, 20), 'O': (44, 48), 'U': (30, 32), 'FV': (58, 20)}

ESCALA = {'gigante': (1.75, 2620), 'medio': (0.78, 1840), 'pequeno': (0.36, 1700)}


def norm(w):
    w = ''.join(c for c in unicodedata.normalize('NFD', w.lower()) if unicodedata.category(c) != 'Mn')
    return ''.join(c for c in w if c.isalpha())


def visemas(words, n):
    v = ['X'] * n
    for w, a, b in words:
        letras = [c for c in w.lower() if c.isalpha()]
        if not letras:
            continue
        pesos = [1.6 if VIS.get(c, 'C') in 'AEIOU' else 0.8 for c in letras]
        tot = sum(pesos); t = a
        for c, p in zip(letras, pesos):
            d = (b - a) * p / tot
            for f in range(int(t * FPS), min(n, int((t + d) * FPS) + 1)):
                v[f] = VIS.get(c, 'C')
            t += d
    return v


def roteiro(words, dur, alvo):
    """Lista de (t0, t1, escala, gesto, x) a partir das palavras."""
    cues = []
    if words:
        fim_gancho = words[min(1, len(words) - 1)][2]
        cues.append([0, max(1.0, fim_gancho), 'gigante', 'explicar', 540])
    for w, a, b in words:
        k = norm(w)
        if k in SUSTO:
            cues.append([a - 0.15, b + 0.6, 'gigante', 'susto', 540])
        elif k in BAIXO:
            cues.append([a - 0.1, b + 0.9, 'medio', 'baixo', 300])
        elif k in JOINHA:
            cues.append([a - 0.1, b + 0.9, 'medio', 'joinha', 760])
        elif k in PECA:
            cues.append([a - 0.1, b + 1.2, 'pequeno', 'apontar', 250])
    cues.sort(key=lambda c: c[0])
    lin = []; t = 0.0; lado = 250; andou = False
    fim_fala = words[-1][2] if words else dur
    for c in cues:
        c[0] = max(c[0], t)
        if c[0] > t + 0.05:
            lin.append([t, c[0], 'pequeno', 'explicar', lado])
        if c[1] > c[0]:
            lin.append(c); t = c[1]
            if c[2] == 'pequeno':
                lado = c[4]
    if t < fim_fala:
        lin.append([t, fim_fala, 'pequeno', 'explicar', lado])
    lin.append([fim_fala, dur + 1, 'pequeno', 'comemorar', lado])
    # atravessa a tela: no primeiro trecho "explicar" de pelo menos 1,6 s depois da metade
    for c in lin:
        if not andou and c[3] == 'explicar' and c[0] >= dur * 0.45 and c[1] - c[0] >= 1.6:
            outro = 830 if c[4] < 540 else 250
            c[3] = 'andar'; c.append(outro); andou = True
    # o lado depois de andar
    x = 250
    for c in lin:
        if c[3] == 'andar':
            x = c[5]
        elif c[2] == 'pequeno':
            c[4] = x if c[3] != 'apontar' or c[4] == 250 else c[4]
            x = c[4]
    return lin


class Mola:
    """Valor que segue o alvo como mola (movimento contínuo, com leve passada do ponto)."""
    def __init__(self, v, k=90.0, z=0.72):
        self.v = v; self.vel = 0.0; self.k = k; self.c = 2 * z * math.sqrt(k)

    def passo(self, alvo, dt=1 / FPS):
        for _ in range(4):
            a = self.k * (alvo - self.v) - self.c * self.vel
            self.vel += a * dt / 4; self.v += self.vel * dt / 4
        return self.v


def seg(ctx, p0, p1, w, cor):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(*p0); ctx.line_to(*p1)
    ctx.set_source_rgb(*OUT); ctx.set_line_width(w + 14); ctx.stroke_preserve()
    ctx.set_source_rgb(*cor); ctx.set_line_width(w); ctx.stroke()


def forma(ctx, cor, lw=7):
    ctx.set_source_rgb(*cor); ctx.fill_preserve(); ctx.set_source_rgb(*OUT); ctx.set_line_width(lw); ctx.stroke()


def braco(ctx, ombro, a, b, lado, mao='aberta'):
    L1, L2 = 150, 140
    cot = (ombro[0] + L1 * math.sin(a), ombro[1] + L1 * math.cos(a))
    pun = (cot[0] + L2 * math.sin(a + b), cot[1] + L2 * math.cos(a + b))
    seg(ctx, ombro, cot, 58, MOLETOM); seg(ctx, cot, pun, 52, MOLETOM)
    # listra branca da manga
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgb(*BRANCO); ctx.set_line_width(9)
    off = 14 * lado
    ctx.move_to(ombro[0] + off * math.cos(a), ombro[1] - off * math.sin(a)); ctx.line_to(cot[0] + off * math.cos(a), cot[1] - off * math.sin(a)); ctx.stroke()
    # mão
    ang = a + b; hx, hy = pun[0] + 26 * math.sin(ang), pun[1] + 26 * math.cos(ang)
    if mao == 'aponta':
        seg(ctx, (hx, hy), (hx + 52 * math.sin(ang), hy + 52 * math.cos(ang)), 16, PELE)
    if mao == 'joinha':
        seg(ctx, (hx, hy), (hx + 4 * math.sin(ang) * 0, hy - 58), 18, PELE)
    ctx.arc(hx, hy, 33, 0, 2 * math.pi); forma(ctx, PELE)
    return pun


def boca(ctx, cx, cy, w, h, forma_nome):
    if h < 6:
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgb(*OUT); ctx.set_line_width(7)
        cur = 10 if forma_nome == 'X' else 3
        ctx.move_to(cx - w / 2, cy); ctx.curve_to(cx - w / 4, cy + cur, cx + w / 4, cy + cur, cx + w / 2, cy); ctx.stroke(); return
    ctx.save(); ctx.translate(cx, cy + h * 0.15); ctx.scale(w / 2, h / 2)
    ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgb(*BOCA); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    ctx.set_source_rgb(*BRANCO); ctx.rectangle(cx - w, cy + h * 0.15 - h / 2 - 2, 2 * w, min(14, h * 0.32)); ctx.fill()
    if forma_nome in ('A', 'O'):
        ctx.set_source_rgb(*LINGUA); ctx.arc(cx, cy + h * 0.15 + h * 0.42, w * 0.32, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    ctx.save(); ctx.translate(cx, cy + h * 0.15); ctx.scale(w / 2, h / 2); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgb(*OUT); ctx.set_line_width(6); ctx.stroke()


def personagem(ctx, P):
    """Desenha no espaço local: pés em (0,0), cabeça no topo (~ -1060)."""
    t = P['t']; resp = 1 + 0.012 * math.sin(t * 2.4)
    ctx.save(); ctx.scale(1, resp)
    # pernas
    for lado, ang in ((-1, P['perna_e']), (1, P['perna_d'])):
        quad = (lado * 55, -430)
        joe = (quad[0] + 215 * math.sin(ang), quad[1] + 215 * math.cos(ang))
        pe = (joe[0] + 0 * math.sin(ang * 0.3), joe[1] + 195)
        if P['andando']:
            pe = (joe[0] - 40 * math.sin(ang), joe[1] + 195 * math.cos(ang * 0.6))
        seg(ctx, quad, joe, 74, CALCA); seg(ctx, joe, pe, 68, CALCA)
        ctx.save(); ctx.translate(pe[0] + lado * 14, pe[1] + 8)
        ctx.new_path(); ctx.save(); ctx.scale(70, 34); ctx.arc(0, 0, 1, math.pi, 2 * math.pi); ctx.restore(); ctx.close_path(); forma(ctx, BRANCO)
        ctx.rectangle(-72, -2, 144, 16); forma(ctx, SOLA, 5)
        ctx.restore()
    # tronco (moletom)
    ctx.new_path()
    ctx.move_to(-100, -735); ctx.curve_to(-150, -720, -152, -690, -150, -640)
    ctx.line_to(-132, -440); ctx.curve_to(-130, -405, -100, -400, 0, -400)
    ctx.curve_to(100, -400, 130, -405, 132, -440); ctx.line_to(150, -640)
    ctx.curve_to(152, -690, 150, -720, 100, -735); ctx.close_path(); forma(ctx, MOLETOM, 8)
    ctx.rectangle(-132, -470, 264, 30); ctx.set_source_rgb(*MOLETOM2); ctx.fill()
    ctx.set_source_rgb(*BRANCO); ctx.set_line_width(11); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for k in range(3):  # logo de divisas
        y = -640 + k * 30; ctx.move_to(-42, y); ctx.line_to(0, y + 26); ctx.line_to(42, y); ctx.stroke()
    ctx.set_line_width(6)
    for sx in (-24, 24):
        ctx.move_to(sx, -728); ctx.line_to(sx + sx * 0.1, -668); ctx.stroke()
    # braços
    ombro_e, ombro_d = (-138, -700), (138, -700)
    ordem = [('e', ombro_e, -1), ('d', ombro_d, 1)]
    if P['frente'] == 'e':
        ordem = ordem[::-1]
    for nome, om, lado in ordem:
        braco(ctx, om, P['a_' + nome], P['b_' + nome], lado, P['mao_' + nome])
    # cabeça
    ctx.save(); ctx.translate(0, -735); ctx.rotate(P['inclina']); ctx.translate(0, 735)
    hc = (0, -880)
    ctx.arc(hc[0], hc[1] + 90, 40, 0, 2 * math.pi); ctx.set_source_rgb(*PELE2); ctx.fill()  # pescoço
    ctx.new_path(); ctx.save(); ctx.translate(*hc); ctx.scale(168, 160); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); forma(ctx, PELE, 8)
    # cabelo
    ctx.new_path(); ctx.move_to(-168, -880)
    ctx.curve_to(-180, -1060, 180, -1075, 168, -880)
    for k, (x, y) in enumerate([(130, -955), (95, -925), (55, -965), (15, -930), (-30, -968), (-70, -928), (-115, -960), (-150, -905)]):
        ctx.line_to(x, y)
    ctx.close_path(); forma(ctx, CABELO, 8)
    # fone
    ctx.new_path(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.arc(0, -880, 192, math.pi * 1.08, math.pi * 1.92); ctx.set_source_rgb(*OUT); ctx.set_line_width(36); ctx.stroke_preserve()
    ctx.set_source_rgb(*FONE); ctx.set_line_width(22); ctx.stroke()
    for lado in (-1, 1):
        ctx.new_path(); ctx.save(); ctx.translate(lado * 178, -872); ctx.scale(44, 70); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); forma(ctx, FONE, 8)
        ctx.new_path(); ctx.save(); ctx.translate(lado * 178, -872); ctx.scale(26, 46); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.set_source_rgb(*AZUL); ctx.set_line_width(8); ctx.stroke()
    ctx.set_source_rgb(*OUT); ctx.set_line_width(12); ctx.move_to(-176, -820); ctx.curve_to(-170, -770, -120, -760, -78, -778); ctx.stroke()
    ctx.arc(-74, -778, 11, 0, 2 * math.pi); ctx.set_source_rgb(*OUT); ctx.fill()
    # olhos
    pisca = P['pisca']
    for lado in (-1, 1):
        ex, ey = lado * 62, -885
        ctx.new_path(); ctx.save(); ctx.translate(ex, ey); ctx.scale(31, 40 * max(0.08, 1 - pisca)); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); forma(ctx, BRANCO, 6)
        if pisca < 0.6:
            ctx.arc(ex + P['olhar'] * 9, ey + 4, 19, 0, 2 * math.pi); ctx.set_source_rgb(*IRIS); ctx.fill()
            ctx.arc(ex + P['olhar'] * 9 - 6, ey - 4, 6, 0, 2 * math.pi); ctx.set_source_rgb(*BRANCO); ctx.fill()
        ctx.set_source_rgb(*CABELO); ctx.set_line_width(11); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        sob = P['sobrancelha']
        ctx.move_to(ex - 28, ey - 58 - sob - lado * 3); ctx.line_to(ex + 28, ey - 58 - sob + lado * 3); ctx.stroke()
    ctx.arc(-110, -820, 22, 0, 2 * math.pi); ctx.set_source_rgba(0.95, 0.5, 0.5, 0.25); ctx.fill()
    ctx.arc(110, -820, 22, 0, 2 * math.pi); ctx.fill()
    boca(ctx, 0, -800, P['boca_w'], P['boca_h'], P['boca'])
    ctx.restore()
    ctx.restore()


POSE = {  # (a_e, b_e, a_d, b_d)
    'parado': (-0.12, -0.12, 0.12, 0.12),
    'explicar': (-0.55, 2.75, 0.55, -2.75),
    'susto': (-2.55, -0.55, 2.55, 0.55),
    'comemorar': (-2.75, -0.2, 2.75, 0.2),
    'joinha': (-0.12, -0.12, 0.95, -2.35),
    'andar': (-0.12, -0.12, 0.12, 0.12),
}


def main():
    src, out = sys.argv[1], sys.argv[2]; a = sys.argv[3:]
    words = json.load(open(a[a.index('--palavras') + 1]))
    alvo = tuple(int(v) for v in a[a.index('--alvo') + 1].split(',')) if '--alvo' in a else (540, 1000)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    n = int(dur * FPS)
    vis = visemas(words, n)
    lin = roteiro(words, dur, alvo)
    json.dump(lin, open(out + '.roteiro.json', 'w'))
    M = {k: Mola(v, 140, 0.7) for k, v in zip(['a_e', 'b_e', 'a_d', 'b_d'], POSE['parado'])}
    S = Mola(ESCALA['gigante'][0], 60, 0.62); Y = Mola(ESCALA['gigante'][1], 60, 0.62); X = Mola(540, 40, 0.8)
    BW = Mola(34, 900, 0.8); BH = Mola(4, 900, 0.8); INC = Mola(0, 60, 0.6)
    W, H = 1080, 1920
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', 'pipe:0',
                             '-filter_complex', '[0:v][1:v]overlay=0:0:shortest=1[v]', '-map', '[v]', '-map', '0:a?',
                             '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'copy', out + '.tmp.mp4'], stdin=subprocess.PIPE)
    ultimo_inicio = -1
    for i in range(n):
        t = i / FPS
        c = next((c for c in lin if c[0] <= t < c[1]), lin[-1])
        esc, gesto = c[2], c[3]
        s_alvo, y_alvo = ESCALA[esc]
        if esc == 'pequeno':
            if gesto == 'andar':
                u = min(1, (t - c[0]) / (c[1] - c[0])); x_alvo = c[4] + (c[5] - c[4]) * (u * u * (3 - 2 * u))
            else:
                x_alvo = c[4]
        elif esc == 'medio':
            x_alvo = c[4]
        else:
            x_alvo = 540
        s = S.passo(s_alvo); y = Y.passo(y_alvo); x = X.passo(x_alvo) if esc != 'pequeno' or gesto != 'andar' else X.passo(x_alvo)
        # pose dos braços
        falando = vis[i] not in ('X',)
        inicio_palavra = any(abs(t - w[1]) < 1 / FPS for w in words)
        if gesto in ('apontar', 'baixo'):
            tx, ty = (alvo if gesto == 'apontar' else (x + 200, y + 400))
            # ombro que aponta: o do lado do alvo
            lado = 'd' if tx >= x else 'e'
            om = (x + (138 if lado == 'd' else -138) * s, y - 700 * s)
            ang = math.atan2(tx - om[0], ty - om[1])
            alvo_p = dict(zip(['a_e', 'b_e', 'a_d', 'b_d'], POSE['parado']))
            alvo_p['a_' + lado] = ang; alvo_p['b_' + lado] = 0.08 if lado == 'd' else -0.08
            outro = 'e' if lado == 'd' else 'd'
            alvo_p['a_' + outro] = -0.75 if outro == 'e' else 0.75; alvo_p['b_' + outro] = 1.9 if outro == 'e' else -1.9  # mão na cintura
            maos = {lado: 'aponta', outro: 'aberta'}; frente = lado
        else:
            alvo_p = dict(zip(['a_e', 'b_e', 'a_d', 'b_d'], POSE.get(gesto, POSE['parado'])))
            maos = {'e': 'aberta', 'd': 'joinha' if gesto == 'joinha' else 'aberta'}; frente = 'd'
            if gesto == 'explicar' and falando:  # mãos acompanham as sílabas
                bat = 0.28 * math.sin(t * 9.0)
                alvo_p['b_e'] += bat; alvo_p['b_d'] -= bat
            if gesto == 'comemorar':
                p = 0.35 * math.sin(t * 10)
                alvo_p['a_e'] += p; alvo_p['a_d'] -= p
            if gesto == 'andar':
                sw = 0.45 * math.sin(t * 9)
                alvo_p['a_e'] = -0.1 + sw; alvo_p['a_d'] = 0.1 + sw
        if inicio_palavra and gesto in ('explicar', 'joinha'):
            M['b_d'].vel -= 4; M['b_e'].vel += 4
        P = {k: M[k].passo(alvo_p[k]) for k in M}
        bw, bh = FORMA[vis[i]]
        P['boca_w'] = BW.passo(bw); P['boca_h'] = BH.passo(bh); P['boca'] = vis[i]
        P['mao_e'], P['mao_d'] = maos['e'], maos['d']; P['frente'] = frente
        P['t'] = t; P['inclina'] = INC.passo((0.06 * math.sin(t * 3.1) if falando else 0.0) + (0.08 if gesto == 'susto' else 0))
        P['pisca'] = 1.0 if (i % 95) in (0, 1, 2) else 0.0
        P['olhar'] = 1 if (gesto == 'apontar' and alvo[0] > x) else (-1 if gesto == 'apontar' else 0)
        P['sobrancelha'] = 18 if gesto == 'susto' else (6 if falando else 0)
        P['andando'] = gesto == 'andar'
        if P['andando']:
            sw = 0.38 * math.sin(t * 9); P['perna_e'] = sw; P['perna_d'] = -sw; y -= abs(math.sin(t * 9)) * 14 * s
        else:
            P['perna_e'] = -0.05; P['perna_d'] = 0.05
        if gesto == 'susto':
            y -= 30 * s * max(0, math.sin((t - c[0]) * 12)) * math.exp(-(t - c[0]) * 3)
        surf_ctx = cairo.Context(surf)
        surf_ctx.set_operator(cairo.OPERATOR_CLEAR); surf_ctx.paint(); surf_ctx.set_operator(cairo.OPERATOR_OVER)
        # sombra
        surf_ctx.save(); surf_ctx.translate(x, y); surf_ctx.scale(s * 190, s * 26); surf_ctx.arc(0, 0, 1, 0, 2 * math.pi); surf_ctx.restore()
        surf_ctx.set_source_rgba(0, 0, 0, 0.28); surf_ctx.fill()
        surf_ctx.translate(x, y); surf_ctx.scale(s, s)
        personagem(surf_ctx, P)
        surf.flush()
        proc.stdin.write(bytes(surf.get_data()))
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit('ffmpeg falhou')
    os.replace(out + '.tmp.mp4', out)
    print(out)


if __name__ == '__main__':
    main()
