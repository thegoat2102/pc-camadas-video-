#!/usr/bin/env python3
"""Personagem 2D do PC em Camadas (versão 2): desenhado em vetor com sombra de desenho animado,
proporção de adolescente (não "bolinha"), mãos com dedos, fone gamer de verdade, cabelo com volume,
olhos amendoados com pálpebra. Braços e pernas com IK (cotovelo e joelho dobram sozinhos), tudo
em mola: o movimento faz curva e assenta, sem pulo.
Boca pelas palavras (letra a letra); gestos pelo que é dito; escala gigante/médio/pequeno.

Uso:
  python3 tools/personagem2d.py ENTRADA.mp4 SAIDA.mp4 --palavras words.json [--alvo 540,1000]
words.json: [[palavra, início_s, fim_s], ...]  (voz_eleven.py já gera; ou faster-whisper)

Gestos pelas palavras:
- começo: GIGANTE (abaixo do título) falando com as mãos
- curto/queima/perigo/explode/estraga/frita/trava/cuidado/nunca: GIGANTE de susto
- parafuso/placa/peça/cooler/memória/processador/fonte...: pequeno, apontando a peça
- legenda/descrição/comenta/link/número: médio, apontando para baixo
- inscreve/segue/curte: médio, joinha
- resto: pequeno explicando; depois da metade atravessa a tela andando; fim: comemora
"""
import json, math, os, subprocess, sys, unicodedata
import cairo
import numpy as np
import cv2

FPS = 30


def rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


OUT = rgb('15171c')
PELE, PELE_S = rgb('f1c19d'), rgb('d99c78')
MOL, MOL_S, MOL_L = rgb('24272f'), rgb('181a20'), rgb('343843')
BRANCO, CINZA = rgb('f4f5f7'), rgb('b9bec7')
CALCA, CALCA_S = rgb('2b2e36'), rgb('1e2026')
CAB, CAB_S, CAB_L = rgb('3a2416'), rgb('26170e'), rgb('5a3a24')
FONE, FONE_S, ALMOF, AZUL = rgb('eef1f5'), rgb('c4cad3'), rgb('2a2d33'), rgb('2f80ed')
IRIS, BOCA, LINGUA, DENTE = rgb('5a3420'), rgb('5b1a1f'), rgb('d9707a'), rgb('fbfbfb')

SUSTO = {'curto', 'queima', 'queimar', 'queimou', 'explode', 'explodir', 'perigo', 'perigoso', 'estraga', 'estragar', 'frita', 'fritar', 'morre', 'morrer', 'trava', 'travar', 'cuidado', 'nunca'}
PECA = {'parafuso', 'parafusinho', 'parafuzinho', 'placa', 'peca', 'cooler', 'memoria', 'ram', 'processador', 'cpu', 'gpu', 'fonte', 'ssd', 'hd', 'cabo', 'pasta', 'gabinete', 'ventoinha', 'dissipador', 'slot', 'pente', 'chip'}
BAIXO = {'legenda', 'descricao', 'comenta', 'comentario', 'comentarios', 'link', 'numero'}
JOINHA = {'inscreve', 'segue', 'curte', 'inscrito', 'inscreva', 'siga'}
VIS = {'a': 'A', 'á': 'A', 'à': 'A', 'â': 'A', 'ã': 'A', 'e': 'E', 'é': 'E', 'ê': 'E', 'i': 'I', 'í': 'I', 'y': 'I',
       'o': 'O', 'ó': 'O', 'ô': 'O', 'õ': 'O', 'u': 'U', 'ú': 'U', 'm': 'MBP', 'b': 'MBP', 'p': 'MBP', 'f': 'FV', 'v': 'FV'}
FORMA = {'X': (40, 3), 'MBP': (36, 1), 'C': (38, 12), 'A': (44, 34), 'E': (50, 18), 'I': (50, 11), 'O': (30, 30), 'U': (22, 22), 'FV': (42, 12)}
ESCALA = {'gigante': (1.7, 2760), 'medio': (0.85, 1850), 'pequeno': (0.40, 1700)}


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


def roteiro(words, dur):
    cues = []
    if words:
        cues.append([0, max(1.0, words[min(1, len(words) - 1)][2]), 'gigante', 'explicar', 540])
    for w, a, b in words:
        k = norm(w)
        if k in SUSTO:
            cues.append([a - 0.15, b + 0.6, 'gigante', 'susto', 540])
        elif k in BAIXO:
            cues.append([a - 0.1, b + 0.4, 'medio', 'baixo', 300])
        elif k in JOINHA:
            cues.append([a - 0.1, b + 0.6, 'medio', 'joinha', 760])
        elif k in PECA:
            cues.append([a - 0.1, b + 1.2, 'pequeno', 'apontar', 250])
    cues.sort(key=lambda c: c[0])
    lin = []; t = 0.0
    fim_fala = words[-1][2] if words else dur
    gancho_fim = cues[0][1] if cues and cues[0][2] == 'gigante' and cues[0][0] == 0 else 0
    for c in cues:
        c[0] = max(0.0, c[0])
        if c is not cues[0] and c[0] < gancho_fim:  # o gancho gigante do começo não é cortado
            c[0] = gancho_fim
        if lin and lin[-1][1] > c[0]:  # o gesto novo entra na hora da palavra e corta o anterior
            lin[-1][1] = c[0]
            if lin[-1][1] - lin[-1][0] < 0.25:
                lin.pop()
        t = lin[-1][1] if lin else 0.0
        if c[0] > t + 0.05:
            lin.append([t, c[0], 'pequeno', 'explicar', 250])
        if c[1] > c[0]:
            lin.append(c); t = c[1]
    if t < fim_fala:
        lin.append([t, fim_fala, 'pequeno', 'explicar', 250])
    lin.append([fim_fala, dur + 1, 'pequeno', 'comemorar', 250])
    andou = False; x = 250
    for c in lin:
        if not andou and c[3] == 'explicar' and c[0] >= dur * 0.45 and c[1] - c[0] >= 1.6:
            c[3] = 'andar'; c.append(830 if x < 540 else 250); andou = True
            if c[1] - c[0] > 2.4:  # anda em ~2,2 s e depois volta a explicar do outro lado
                resto = [c[0] + 2.2, c[1], 'pequeno', 'explicar', c[5]]; c[1] = c[0] + 2.2
                lin.insert(lin.index(c) + 1, resto)
        if c[3] == 'andar':
            c[4] = x; x = c[5]
        elif c[2] == 'pequeno':
            c[4] = x
    return lin


class Mola:
    def __init__(self, v, k=90.0, z=0.72):
        self.v = v; self.vel = 0.0; self.k = k; self.c = 2 * z * math.sqrt(k)

    def passo(self, alvo, dt=1 / FPS):
        for _ in range(4):
            a = self.k * (alvo - self.v) - self.c * self.vel
            self.vel += a * dt / 4; self.v += self.vel * dt / 4
        return self.v


# ---------- desenho ----------
def caminho(ctx, pts, fechado=True):
    ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if fechado:
        ctx.close_path()


def suave(ctx, pts):
    """Curva fechada suave (Catmull-Rom) pelos pontos."""
    n = len(pts); ctx.new_path(); ctx.move_to(*pts[0])
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        ctx.curve_to(*c1, *c2, *p2)
    ctx.close_path()


def pinta(ctx, cor, lw=5, sombra=None):
    """Preenche; sombra em meia-lua na borda direita (não corta o rosto ao meio); contorno."""
    cam = ctx.copy_path()
    ctx.set_source_rgb(*cor); ctx.fill_preserve()
    if sombra:
        x0, y0, x1, y1 = ctx.path_extents(); w = x1 - x0
        ctx.save(); ctx.clip()
        ctx.set_source_rgb(*sombra); ctx.paint()
        ctx.translate(-w * 0.14, -w * 0.04); ctx.new_path(); ctx.append_path(cam); ctx.set_source_rgb(*cor); ctx.fill()
        ctx.restore()
        ctx.new_path(); ctx.append_path(cam)
    ctx.set_source_rgb(*OUT); ctx.set_line_width(lw); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()


def membro(ctx, p0, p1, w0, w1, cor, sombra):
    """Segmento de braço/perna: traço grosso de ponta redonda, contorno e faixa de sombra no lado direito."""
    w = (w0 + w1)
    ctx.new_path(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(*p0); ctx.line_to(*p1)
    ctx.set_source_rgb(*OUT); ctx.set_line_width(w + 10); ctx.stroke_preserve()
    ctx.set_source_rgb(*cor); ctx.set_line_width(w); ctx.stroke()
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    if nx < 0:
        nx, ny = -nx, -ny
    o = w * 0.3
    ctx.new_path(); ctx.move_to(p0[0] + nx * o, p0[1] + ny * o); ctx.line_to(p1[0] + nx * o, p1[1] + ny * o)
    ctx.set_source_rgb(*sombra); ctx.set_line_width(w * 0.36); ctx.stroke()


def ik(base, alvo, L1, L2, lado, baixo=False):
    """Duas articulações; o cotovelo/joelho fica sempre do lado de FORA do corpo."""
    dx, dy = alvo[0] - base[0], alvo[1] - base[1]; d = max(1e-3, min(math.hypot(dx, dy), L1 + L2 - 1e-3))
    th = math.atan2(dy, dx); a = math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
    m1 = (base[0] + L1 * math.cos(th + a), base[1] + L1 * math.sin(th + a))
    m2 = (base[0] + L1 * math.cos(th - a), base[1] + L1 * math.sin(th - a))
    if baixo:
        meio = m1 if m1[1] >= m2[1] else m2
    else:
        meio = m1 if m1[0] * lado >= m2[0] * lado else m2
    fim = (base[0] + d * math.cos(th), base[1] + d * math.sin(th))
    return meio, fim


def mao(ctx, pulso, ang, tipo, lado):
    """ang: direção do antebraço (rad). lado -1 = mão da esquerda da tela."""
    ctx.save(); ctx.translate(*pulso)
    if tipo == 'joinha':
        ctx.rotate(-math.pi / 2)
    elif tipo == 'palma':  # mão aberta com os dedos para cima (falando com as mãos)
        ctx.rotate(math.pi + lado * 0.45); tipo = 'aberta'
    else:
        ctx.rotate(ang - math.pi / 2)
    ctx.scale(lado, 1)
    if tipo == 'aberta':
        for k, a in enumerate((-0.42, -0.14, 0.14, 0.40)):
            L = (42, 52, 50, 40)[k]
            ctx.save(); ctx.translate(-13 + k * 9, 36); ctx.rotate(a)
            suave(ctx, [(-6, 0), (-6, L * 0.6), (-4, L), (4, L), (6, L * 0.6), (6, 0)]); pinta(ctx, PELE, 4); ctx.restore()
        ctx.save(); ctx.translate(-20, 14); ctx.rotate(0.9); suave(ctx, [(-7, 0), (-7, 22), (0, 30), (7, 22), (7, 0)]); pinta(ctx, PELE, 4); ctx.restore()
        suave(ctx, [(-22, 4), (22, 4), (24, 40), (0, 46), (-24, 40)]); pinta(ctx, PELE, 4.5, PELE_S)
    elif tipo == 'aponta':
        ctx.save(); ctx.translate(-4, 38); suave(ctx, [(-7, 0), (-7, 40), (-4, 56), (4, 56), (7, 40), (7, 0)]); pinta(ctx, PELE, 4); ctx.restore()
        suave(ctx, [(-22, 4), (20, 4), (24, 34), (10, 46), (-14, 46), (-26, 30)]); pinta(ctx, PELE, 4.5, PELE_S)
        ctx.set_source_rgb(*OUT); ctx.set_line_width(3)
        for x in (4, 13):
            ctx.move_to(x, 30); ctx.line_to(x, 44); ctx.stroke()
        ctx.save(); ctx.translate(-22, 18); ctx.rotate(0.5); suave(ctx, [(-6, 0), (-6, 18), (6, 18), (6, 0)]); pinta(ctx, PELE, 4); ctx.restore()
    else:  # punho / joinha
        suave(ctx, [(-22, 4), (22, 4), (26, 34), (12, 48), (-12, 48), (-26, 34)]); pinta(ctx, PELE, 4.5, PELE_S)
        ctx.set_source_rgb(*OUT); ctx.set_line_width(3)
        for x in (-10, 1, 12):
            ctx.move_to(x, 30); ctx.line_to(x, 46); ctx.stroke()
        if tipo == 'joinha':
            ctx.save(); ctx.translate(-20, 10); ctx.rotate(-2.6); suave(ctx, [(-8, 0), (-8, 34), (0, 42), (8, 34), (8, 0)]); pinta(ctx, PELE, 4); ctx.restore()
    ctx.restore()


def braco(ctx, ombro, alvo, lado, tipo):
    cot, pul = ik(ombro, alvo, 185, 170, lado, baixo=alvo[1] > ombro[1] - 60)
    membro(ctx, ombro, cot, 36, 31, MOL, MOL_S)
    membro(ctx, cot, pul, 31, 27, MOL, MOL_S)
    for p0, p1 in ((ombro, cot), (cot, pul)):  # listra branca no lado de fora da manga
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L * lado, dx / L * lado
        o = 22; ctx.new_path(); ctx.set_source_rgb(*BRANCO); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_BUTT)
        ctx.move_to(p0[0] - nx * o, p0[1] - ny * o); ctx.line_to(p1[0] - nx * o, p1[1] - ny * o); ctx.stroke()
    ang = math.atan2(pul[1] - cot[1], pul[0] - cot[0])
    ctx.save(); ctx.translate(*pul); ctx.rotate(ang); ctx.new_path(); ctx.rectangle(-12, -29, 16, 58); pinta(ctx, MOL_L, 4); ctx.restore()
    mao(ctx, (pul[0] + 6 * math.cos(ang), pul[1] + 6 * math.sin(ang)), ang, tipo, lado)


def perna(ctx, quadril, pe, lado):
    joe, tor = ik(quadril, (pe[0], pe[1] - 34), 230, 222, lado)
    membro(ctx, quadril, joe, 46, 38, CALCA, CALCA_S)
    membro(ctx, joe, tor, 38, 32, CALCA, CALCA_S)
    ctx.new_path(); ctx.set_source_rgb(*OUT); ctx.set_line_width(3)
    ctx.move_to(joe[0] - 30, joe[1] + 4); ctx.curve_to(joe[0] - 10, joe[1] + 12, joe[0] + 10, joe[1] + 12, joe[0] + 30, joe[1] + 4); ctx.stroke()
    x, y = tor[0] + lado * 8, pe[1]
    suave(ctx, [(x - 44, y - 6), (x - 36, y - 40), (x, y - 50), (x + 36, y - 40), (x + 46, y - 6), (x, y + 2)]); pinta(ctx, BRANCO, 5, CINZA)
    ctx.new_path(); ctx.rectangle(x - 48, y - 10, 96, 16); pinta(ctx, CINZA, 4)
    ctx.set_source_rgb(*OUT); ctx.set_line_width(3)
    for k in range(3):
        ctx.move_to(x - 14, y - 40 + k * 9); ctx.line_to(x + 14, y - 40 + k * 9); ctx.stroke()


def tronco(ctx, P):
    oe, od = P['ombro_e'], P['ombro_d']; ql = P['lean']
    suave(ctx, [(-96 + ql, -790), (0 + ql, -812), (96 + ql, -790), (70 + ql, -746), (-70 + ql, -746)]); pinta(ctx, MOL_S, 5)  # capuz
    pts = [(oe[0] - 8, oe[1] - 8), (-70 + ql, -780), (70 + ql, -780), (od[0] + 8, od[1] - 8), (od[0] + 18, od[1] + 60),
           (150, -480), (142, -436), (0, -426), (-142, -436), (-150, -480), (oe[0] - 18, oe[1] + 60)]
    suave(ctx, pts); pinta(ctx, MOL, 6, MOL_S)
    ctx.new_path(); ctx.rectangle(-146, -478, 292, 36); pinta(ctx, MOL_L, 4)  # barra canelada
    caminho(ctx, [(-78, -560), (78, -560), (96, -486), (-96, -486)]); pinta(ctx, MOL_S, 4)  # bolso canguru
    ctx.new_path(); ctx.set_source_rgb(*BRANCO); ctx.set_line_width(13); ctx.set_line_join(cairo.LINE_JOIN_MITER); ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    for k in range(3):
        y = -690 + k * 32; ctx.move_to(-46 + ql * .5, y); ctx.line_to(ql * .5, y + 28); ctx.line_to(46 + ql * .5, y); ctx.stroke()
    ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx in (-26, 26):
        ctx.set_source_rgb(*BRANCO); ctx.move_to(sx + ql, -770); ctx.line_to(sx + ql + sx * 0.08, -712); ctx.stroke()
        ctx.set_source_rgb(*CINZA); ctx.rectangle(sx + ql + sx * 0.08 - 4, -712, 8, 14); ctx.fill()


def boca(ctx, cx, cy, w, h, forma_nome):
    if h < 5:
        ctx.new_path(); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgb(*OUT); ctx.set_line_width(5)
        cur = 7 if forma_nome == 'X' else 1
        ctx.move_to(cx - w / 2, cy - 2); ctx.curve_to(cx - w / 5, cy + cur, cx + w / 5, cy + cur, cx + w / 2, cy - 3); ctx.stroke()
        return
    top = cy - h * 0.35; bot = cy + h * 0.65
    ctx.new_path(); ctx.move_to(cx - w / 2, cy)
    ctx.curve_to(cx - w / 3, top, cx + w / 3, top, cx + w / 2, cy)
    ctx.curve_to(cx + w / 3, bot, cx - w / 3, bot, cx - w / 2, cy); ctx.close_path()
    ctx.set_source_rgb(*BOCA); ctx.fill_preserve(); ctx.save(); ctx.clip_preserve()
    ctx.new_path(); ctx.rectangle(cx - w, top - 4, 2 * w, min(9, h * 0.3) + 4); ctx.set_source_rgb(*DENTE); ctx.fill()
    if forma_nome in ('A', 'O', 'E'):
        ctx.arc(cx, bot + 2, w * 0.3, 0, 2 * math.pi); ctx.set_source_rgb(*LINGUA); ctx.fill()
    ctx.restore()
    ctx.new_path(); ctx.move_to(cx - w / 2, cy)
    ctx.curve_to(cx - w / 3, top, cx + w / 3, top, cx + w / 2, cy)
    ctx.curve_to(cx + w / 3, bot, cx - w / 3, bot, cx - w / 2, cy); ctx.close_path()
    ctx.set_source_rgb(*OUT); ctx.set_line_width(4.5); ctx.stroke()


def cabeca(ctx, P):
    hx, hy = P['cabeca']
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(P['inclina'])
    ctx.new_path(); ctx.rectangle(-30, 60, 60, 60); pinta(ctx, PELE, 5, PELE_S)  # pescoço
    ctx.new_path(); ctx.rectangle(-28, 60, 56, 16); ctx.set_source_rgba(*PELE_S, 0.9); ctx.fill()
    suave(ctx, [(-92, -20), (-96, -70), (-60, -118), (0, -132), (60, -118), (96, -70), (92, -20), (80, 20), (-80, 20)]); pinta(ctx, CAB_S, 5)  # cabelo de trás
    suave(ctx, [(0, -118), (62, -104), (82, -60), (82, -10), (74, 32), (52, 64), (22, 84), (0, 88), (-22, 84), (-52, 64), (-74, 32), (-82, -10), (-82, -60), (-62, -104)])
    pinta(ctx, PELE, 5.5, PELE_S)  # rosto com maxilar
    mechas = [(-88, -30), (-96, -88), (-70, -132), (-40, -160), (-20, -142), (2, -176), (24, -150), (52, -170), (66, -138), (98, -126), (92, -84), (96, -40),
              (80, -66), (70, -92), (50, -72), (34, -104), (12, -70), (-6, -98), (-26, -66), (-46, -96), (-62, -60), (-76, -78)]
    caminho(ctx, mechas); pinta(ctx, CAB, 5.5, CAB_S)
    ctx.new_path(); ctx.set_source_rgb(*CAB_L); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for a, b in (((-40, -140), (-22, -108)), ((4, -158), (10, -116)), ((44, -150), (40, -112))):
        ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
    sob = P['sobrancelha']
    for lado in (-1, 1):
        ex = lado * 36
        caminho(ctx, [(ex - lado * 22, -52 - sob), (ex + lado * 20, -58 - sob - (6 if P['susto'] else 0)), (ex + lado * 22, -50 - sob), (ex - lado * 20, -44 - sob)])
        pinta(ctx, CAB, 3)
    ab = max(0.05, 1 - P['pisca'])
    for lado in (-1, 1):
        ex, ey = lado * 36, -20
        ctx.save(); ctx.translate(ex, ey)
        ctx.new_path(); ctx.move_to(-21, 0); ctx.curve_to(-12, -17 * ab, 12, -17 * ab, 21, -2); ctx.curve_to(12, 10 * ab, -12, 10 * ab, -21, 0); ctx.close_path()
        ctx.set_source_rgb(*BRANCO); ctx.fill_preserve(); ctx.save(); ctx.clip()
        ox = P['olhar'] * 6
        ctx.new_path(); ctx.arc(ox, -2, 11, 0, 2 * math.pi); ctx.set_source_rgb(*IRIS); ctx.fill()
        ctx.arc(ox, -2, 5.5, 0, 2 * math.pi); ctx.set_source_rgb(*OUT); ctx.fill()
        ctx.arc(ox - 4, -6, 3, 0, 2 * math.pi); ctx.set_source_rgb(*BRANCO); ctx.fill()
        ctx.restore()
        ctx.new_path(); ctx.move_to(-23, 1); ctx.curve_to(-12, -19 * ab, 12, -19 * ab, 23, -3)
        ctx.set_source_rgb(*OUT); ctx.set_line_width(5.5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.restore()
    ctx.new_path(); ctx.set_source_rgb(*PELE_S); ctx.set_line_width(4); ctx.move_to(2, -6); ctx.line_to(8, 18); ctx.line_to(-2, 22); ctx.stroke()  # nariz
    boca(ctx, 0, 46, P['boca_w'], P['boca_h'], P['boca'])
    ctx.new_path(); ctx.arc(0, -36, 110, math.pi * 1.07, math.pi * 1.93)  # arco do fone
    ctx.set_line_cap(cairo.LINE_CAP_BUTT); ctx.set_source_rgb(*OUT); ctx.set_line_width(34); ctx.stroke_preserve()
    ctx.set_source_rgb(*ALMOF); ctx.set_line_width(24); ctx.stroke_preserve(); ctx.set_source_rgb(*FONE); ctx.set_line_width(12); ctx.stroke()
    for lado in (-1, 1):
        ctx.save(); ctx.translate(lado * 94, -16); ctx.rotate(lado * 0.08)
        suave(ctx, [(-18, -46), (18, -46), (26, -20), (26, 22), (18, 46), (-18, 46), (-26, 22), (-26, -20)]); pinta(ctx, ALMOF, 5)
        ctx.save(); ctx.translate(lado * 10, 0)
        suave(ctx, [(-16, -42), (16, -42), (24, -18), (24, 18), (16, 42), (-16, 42), (-24, 18), (-24, -18)]); pinta(ctx, FONE, 5, FONE_S)
        ctx.new_path(); ctx.arc(0, 0, 13, 0, 2 * math.pi); ctx.set_source_rgb(*AZUL); ctx.set_line_width(6); ctx.stroke()
        ctx.restore(); ctx.restore()
    ctx.new_path(); ctx.move_to(-104, 18); ctx.curve_to(-100, 62, -70, 74, -36, 62)  # microfone
    ctx.set_source_rgb(*OUT); ctx.set_line_width(11); ctx.stroke_preserve(); ctx.set_source_rgb(*ALMOF); ctx.set_line_width(6); ctx.stroke()
    ctx.new_path(); ctx.arc(-32, 60, 9, 0, 2 * math.pi); pinta(ctx, ALMOF, 4)
    ctx.restore()


def personagem(ctx, P):
    resp = 1 + 0.01 * math.sin(P['t'] * 2.3)
    ctx.save(); ctx.scale(1, resp)
    perna(ctx, (-62, -470), P['pe_e'], -1); perna(ctx, (62, -470), P['pe_d'], 1)
    for k in [k for k in ('e', 'd') if k != P['frente']]:
        braco(ctx, P['ombro_' + k], P['mao_' + k], -1 if k == 'e' else 1, P['tipo_' + k])
    tronco(ctx, P)
    cabeca(ctx, P)
    k = P['frente']
    braco(ctx, P['ombro_' + k], P['mao_' + k], -1 if k == 'e' else 1, P['tipo_' + k])
    ctx.restore()


def alvos(gesto, t, falando, alvo_local):
    """Alvos das mãos no espaço local (pés em 0,0) para cada gesto."""
    sw = math.sin(t * 9)
    if gesto == 'explicar':
        b = 18 * math.sin(t * 8.5) if falando else 0
        return (-250, -640 + b), (250, -640 - b), 'palma', 'palma'
    if gesto == 'susto':
        return (-150, -1010), (150, -1010), 'aberta', 'aberta'
    if gesto == 'comemorar':
        p = 40 * math.sin(t * 10)
        return (-190, -1060 + p), (190, -1060 - p), 'punho', 'punho'
    if gesto == 'joinha':
        return (-185, -420), (95, -660 + 10 * math.sin(t * 6)), 'aberta', 'joinha'
    if gesto == 'andar':
        return (-175 + 30 * sw, -420), (175 + 30 * sw, -420), 'aberta', 'aberta'
    if gesto in ('apontar', 'baixo'):
        tx, ty = alvo_local
        lado = 'd' if tx >= 0 else 'e'
        om = (138 if lado == 'd' else -138, -735)
        d = math.hypot(tx - om[0], ty - om[1]) or 1; r = 330
        m = (om[0] + (tx - om[0]) / d * r, om[1] + (ty - om[1]) / d * r)
        cint = (-150, -500) if lado == 'd' else (150, -500)
        return (cint, m, 'punho', 'aponta') if lado == 'd' else (m, cint, 'aponta', 'punho')
    return (-180, -410 + 4 * math.sin(t * 2)), (180, -410 + 4 * math.sin(t * 2 + 1)), 'aberta', 'aberta'


def main():
    src, out = sys.argv[1], sys.argv[2]; a = sys.argv[3:]
    words = json.load(open(a[a.index('--palavras') + 1]))
    alvo = tuple(int(v) for v in a[a.index('--alvo') + 1].split(',')) if '--alvo' in a else (540, 1000)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    n = int(dur * FPS)
    vis = visemas(words, n); lin = roteiro(words, dur)
    json.dump(lin, open(out + '.roteiro.json', 'w'))
    S = Mola(ESCALA['gigante'][0], 55, 0.62); Y = Mola(ESCALA['gigante'][1], 55, 0.62); X = Mola(540, 45, 0.8)
    MX = {k: Mola(v, 120, 0.62) for k, v in (('ex', -180), ('ey', -410), ('dx', 180), ('dy', -410))}
    BW = Mola(40, 900, 0.85); BH = Mola(3, 900, 0.85); INC = Mola(0, 50, 0.6); LEAN = Mola(0, 40, 0.7); OLH = Mola(0, 60, 0.8)
    inicios = sorted(w[1] for w in words)
    W, H = 1080, 1920
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', 'pipe:0',
                             '-filter_complex', '[0:v][1:v]overlay=0:0:shortest=1[v]', '-map', '[v]', '-map', '0:a?',
                             '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'copy', out + '.tmp.mp4'], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        c = next((c for c in lin if c[0] <= t < c[1]), lin[-1])
        esc, gesto = c[2], c[3]
        s_alvo, y_alvo = ESCALA[esc]
        if gesto == 'andar':
            u = min(1, (t - c[0]) / (c[1] - c[0])); x_alvo = c[4] + (c[5] - c[4]) * (u * u * (3 - 2 * u))
        else:
            x_alvo = c[4] if esc != 'gigante' else 540
        s = S.passo(s_alvo); y = Y.passo(y_alvo); x = X.passo(x_alvo)
        falando = vis[i] != 'X'
        alvo_local = ((alvo[0] - x) / s, (alvo[1] - y) / s) if gesto == 'apontar' else (220, 40)
        me, md, te, td = alvos(gesto, t, falando, alvo_local)
        if any(0 <= t - w0 < 1 / FPS for w0 in inicios) and gesto == 'explicar':  # toque das mãos no começo de cada palavra
            MX['ey'].vel -= 260; MX['dy'].vel -= 260
        P = {'t': t}
        P['mao_e'] = (MX['ex'].passo(me[0]), MX['ey'].passo(me[1])); P['mao_d'] = (MX['dx'].passo(md[0]), MX['dy'].passo(md[1]))
        P['tipo_e'], P['tipo_d'] = te, td
        P['frente'] = 'e' if te == 'aponta' else 'd'
        lean = LEAN.passo(18 if td == 'aponta' else (-18 if te == 'aponta' else 0)); P['lean'] = lean
        lift = 10 if gesto in ('susto', 'comemorar') else 0
        P['ombro_e'] = (-138 + lean, -735 - lift); P['ombro_d'] = (138 + lean, -735 - lift)
        ant = [w0 for w0 in inicios if w0 <= t]
        nod = 0.05 * math.exp(-(t - ant[-1]) * 8) if ant and falando else 0
        P['inclina'] = INC.passo(0.05 * math.sin(t * 2.7) * (1 if falando else 0.3) + nod + (0.06 if gesto == 'susto' else 0))
        P['cabeca'] = (lean * 1.2, -900)
        P['pisca'] = {0: 0.5, 1: 1.0, 2: 1.0, 3: 0.5}.get(i % 97, 0.0) if gesto != 'susto' else 0.0
        P['olhar'] = OLH.passo(1 if (gesto == 'apontar' and alvo[0] > x) else (-1 if gesto == 'apontar' else 0))
        P['sobrancelha'] = 14 if gesto == 'susto' else (4 if falando else 0); P['susto'] = gesto == 'susto'
        bw, bh = FORMA[vis[i]]
        if gesto == 'susto' and not falando:
            bw, bh = FORMA['O']
        P['boca_w'] = BW.passo(bw); P['boca_h'] = BH.passo(bh); P['boca'] = vis[i]
        if gesto == 'andar':
            ph = t * 9
            P['pe_e'] = (-78, -max(0, math.sin(ph)) * 46); P['pe_d'] = (78, -max(0, -math.sin(ph)) * 46)
            y -= abs(math.cos(ph)) * 12 * s
        else:
            P['pe_e'], P['pe_d'] = (-80, 0), (80, 0)
        if gesto == 'susto':
            y -= 40 * s * max(0, math.sin((t - c[0]) * 12)) * math.exp(-(t - c[0]) * 3)
        ctx = cairo.Context(surf)
        ctx.set_operator(cairo.OPERATOR_CLEAR); ctx.paint(); ctx.set_operator(cairo.OPERATOR_OVER)
        ctx.save(); ctx.translate(x, y); ctx.scale(s * 170, s * 24); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 0.30); ctx.fill()
        ctx.translate(x, y); ctx.scale(s, s)
        personagem(ctx, P)
        surf.flush()
        A = np.ndarray((H, W, 4), np.uint8, buffer=surf.get_data())
        al = A[..., 3]; r = max(5, int(7 * min(1.0, s * 1.6)))
        borda = cv2.dilate(al, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
        borda = cv2.GaussianBlur(borda, (3, 3), 0).astype(np.float32) / 255 * 0.92
        a = al.astype(np.float32) / 255
        fr = np.empty_like(A)
        for ch in range(3):  # contorno branco de "adesivo" atrás do personagem (contraste em cena escura)
            fr[..., ch] = np.clip(A[..., ch] + 255 * borda * (1 - a), 0, 255)
        fr[..., 3] = np.clip((a + borda * (1 - a)) * 255, 0, 255)
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit('ffmpeg falhou')
    os.replace(out + '.tmp.mp4', out)
    print(out)


if __name__ == '__main__':
    main()
