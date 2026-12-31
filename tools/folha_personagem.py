#!/usr/bin/env python3
"""Folha de modelo do personagem 2D (4,5 cabeças, curvas, contrapposto) para aprovação do Diogo.
Uso: python3 tools/folha_personagem.py SAIDA.png
"""
import math, sys, os
import cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from personagem2d import (suave, pinta, OUT, PELE, PELE_S, MOL, MOL_S, MOL_L, BRANCO, CINZA, CALCA, CALCA_S,
                          CAB, CAB_S, CAB_L, FONE, FONE_S, ALMOF, AZUL, IRIS, BOCA, LINGUA, DENTE)

H = 200  # 1 cabeça


def curva(p0, c, p1, n=16):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]) for t in [i / (n - 1) for i in range(n)]]


def membro_curvo(ctx, a, b, c, w0, w1, cor, sombra):
    """Membro com cotovelo/joelho SUAVE: contorno que segue uma curva a->b->c e afina de w0 para w1."""
    pts = curva(a, (2 * b[0] - (a[0] + c[0]) / 2, 2 * b[1] - (a[1] + c[1]) / 2), c, 24)
    esq, dir_ = [], []
    for i, p in enumerate(pts):
        q = pts[min(i + 1, len(pts) - 1)]; r = pts[max(i - 1, 0)]
        dx, dy = q[0] - r[0], q[1] - r[1]; L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L; w = w0 + (w1 - w0) * i / (len(pts) - 1)
        esq.append((p[0] + nx * w, p[1] + ny * w)); dir_.append((p[0] - nx * w, p[1] - ny * w))
    ctx.new_path(); ctx.move_to(*esq[0])
    for p in esq[1:]:
        ctx.line_to(*p)
    ang = math.atan2(pts[-1][1] - pts[-2][1], pts[-1][0] - pts[-2][0])
    ctx.arc(pts[-1][0], pts[-1][1], w1, ang - math.pi / 2, ang + math.pi / 2)
    for p in reversed(dir_):
        ctx.line_to(*p)
    ctx.close_path(); pinta(ctx, cor, 5, sombra)
    return pts


def mao_luva(ctx, pulso, ang, tipo='aberta', lado=1):
    """Mão de desenho com 4 dedos (polegar + 3), grande, dedos encostados."""
    ctx.save(); ctx.translate(*pulso); ctx.rotate(ang - math.pi / 2); ctx.scale(lado * 1.0, 1.0)
    if tipo == 'aberta':
        for k, (x, L, a) in enumerate(((-15, 50, -0.16), (0, 58, -0.02), (15, 52, 0.12))):
            ctx.save(); ctx.translate(x, 34); ctx.rotate(a)
            suave(ctx, [(-8, 0), (-8.5, L * .55), (-6, L), (0, L + 4), (6, L), (8.5, L * .55), (8, 0)]); pinta(ctx, PELE, 4.5, PELE_S); ctx.restore()
        ctx.save(); ctx.translate(-24, 22); ctx.rotate(0.95)
        suave(ctx, [(-8, 0), (-8, 24), (-4, 36), (4, 36), (8, 24), (8, 0)]); pinta(ctx, PELE, 4.5, PELE_S); ctx.restore()
        suave(ctx, [(-26, 0), (26, 0), (28, 26), (22, 44), (-22, 44), (-29, 24)]); pinta(ctx, PELE, 5, PELE_S)
    else:  # relaxada: dedos curvados
        suave(ctx, [(-24, 0), (24, 0), (28, 34), (18, 64), (-6, 70), (-26, 50)]); pinta(ctx, PELE, 5, PELE_S)
        ctx.set_source_rgb(*OUT); ctx.set_line_width(3.5)
        for k in range(2):
            ctx.move_to(-2 + k * 12, 46); ctx.curve_to(0 + k * 12, 56, 6 + k * 12, 62, 10 + k * 12, 64); ctx.stroke()
        ctx.save(); ctx.translate(-24, 16); ctx.rotate(0.55)
        suave(ctx, [(-8, 0), (-8, 22), (0, 32), (8, 22), (8, 0)]); pinta(ctx, PELE, 4.5, PELE_S); ctx.restore()
    ctx.restore()


def cabeca(ctx, cx, cy, expr='neutro', inc=0.0):
    """Cabeça de 1 unidade (H=200): topo cy-100, queixo cy+100. Ovo com maxilar macio."""
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(inc)
    # cabelo de trás
    suave(ctx, [(-92, -10), (-100, -64), (-74, -110), (0, -126), (74, -110), (100, -64), (92, -10), (86, 30), (-86, 30)]); pinta(ctx, CAB_S, 5)
    # orelha (atrás do fone, só a ponta de baixo aparece)
    # rosto
    suave(ctx, [(0, -100), (56, -94), (82, -62), (88, -14), (84, 30), (70, 62), (42, 90), (0, 100), (-42, 90), (-70, 62), (-84, 30), (-88, -14), (-82, -62), (-56, -94)])
    pinta(ctx, PELE, 5.5, PELE_S)
    # sobrancelhas
    sob = {'feliz': -4, 'susto': -14, 'pensando': -6, 'preocupado': 0}.get(expr, 0)
    for lado in (-1, 1):
        ex = lado * 38
        incl = {'preocupado': -0.22, 'pensando': 0.18 if lado > 0 else -0.05}.get(expr, 0.06) * lado
        ctx.save(); ctx.translate(ex, -34 + sob); ctx.rotate(incl)
        suave(ctx, [(-22, 3), (-8, -6), (14, -6), (24, 0), (12, 2), (-10, 6)]); pinta(ctx, CAB, 3.5); ctx.restore()
    # olhos: amendoados, pálpebra, brilho; a 45% da cabeça (y = +10)
    for lado in (-1, 1):
        ex, ey = lado * 36, 10
        ab = {'feliz': 0.55, 'susto': 1.25, 'pensando': 0.8}.get(expr, 1.0)
        ctx.save(); ctx.translate(ex, ey)
        ctx.new_path(); ctx.move_to(-18, 2); ctx.curve_to(-12, -16 * ab, 12, -16 * ab, 19, -1); ctx.curve_to(12, 11 * ab, -10, 11 * ab, -18, 2); ctx.close_path()
        ctx.set_source_rgb(*BRANCO); ctx.fill_preserve(); ctx.save(); ctx.clip()
        ox = 3 if expr == 'pensando' else 0; oy = -5 if expr == 'pensando' else 0
        ctx.new_path(); ctx.arc(ox, -1 + oy, 11, 0, 2 * math.pi); ctx.set_source_rgb(*IRIS); ctx.fill()
        ctx.arc(ox, -1 + oy, 5.5, 0, 2 * math.pi); ctx.set_source_rgb(*OUT); ctx.fill()
        ctx.arc(ox - 4, -6 + oy, 3.2, 0, 2 * math.pi); ctx.set_source_rgb(*BRANCO); ctx.fill()
        ctx.restore()
        ctx.new_path(); ctx.move_to(-20, 3); ctx.curve_to(-12, -18 * ab, 12, -18 * ab, 21, -2)
        ctx.set_source_rgb(*OUT); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.restore()
    # nariz
    ctx.new_path(); ctx.set_source_rgb(*PELE_S); ctx.set_line_width(4.5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(4, 22); ctx.curve_to(10, 38, 8, 44, -2, 46); ctx.stroke()
    # bochechas
    for lado in (-1, 1):
        ctx.arc(lado * 52, 46, 14, 0, 2 * math.pi); ctx.set_source_rgba(0.93, 0.48, 0.45, 0.22); ctx.fill()
    # boca
    ctx.new_path(); ctx.set_source_rgb(*OUT); ctx.set_line_width(5)
    if expr in ('neutro', 'pensando', 'preocupado'):
        cur = {'neutro': 6, 'pensando': -2, 'preocupado': -5}[expr]
        ctx.move_to(-16, 66); ctx.curve_to(-6, 66 + cur, 8, 66 + cur, 18, 64 - (4 if expr == 'pensando' else 0)); ctx.stroke()
    else:
        w, h = (40, 22) if expr == 'feliz' else (22, 26)
        ctx.move_to(-w / 2, 62)
        if expr == 'feliz':
            ctx.curve_to(-w / 4, 60, w / 4, 60, w / 2, 62); ctx.curve_to(w / 3, 62 + h, -w / 3, 62 + h, -w / 2, 62)
        else:
            ctx.curve_to(-w / 2, 62 - h * .4, w / 2, 62 - h * .4, w / 2, 62); ctx.curve_to(w / 2, 62 + h * .8, -w / 2, 62 + h * .8, -w / 2, 62)
        ctx.close_path(); ctx.set_source_rgb(*BOCA); ctx.fill_preserve(); ctx.save(); ctx.clip_preserve()
        ctx.new_path(); ctx.rectangle(-w, 56, 2 * w, 9); ctx.set_source_rgb(*DENTE); ctx.fill()
        ctx.arc(0, 62 + h, w * .35, 0, 2 * math.pi); ctx.set_source_rgb(*LINGUA); ctx.fill(); ctx.restore()
        ctx.set_source_rgb(*OUT); ctx.set_line_width(4.5); ctx.stroke()
    # cabelo da frente: mechas espetadas com volume, caindo um pouco para a direita
    tufos = [(-90, -30), (-104, -86), (-84, -128), (-60, -150), (-58, -172), (-30, -150), (-16, -190), (6, -156), (30, -186), (40, -150), (70, -168), (78, -130),
             (106, -112), (96, -74), (102, -34), (82, -54), (74, -84), (58, -66), (44, -96), (24, -60), (8, -92), (-12, -58), (-28, -90), (-46, -56), (-62, -84), (-74, -46)]
    ctx.new_path(); ctx.move_to(*tufos[0])
    for i in range(1, len(tufos)):
        a, b = tufos[i - 1], tufos[i]
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        ctx.curve_to(a[0] + (b[0] - a[0]) * .3, a[1] + (b[1] - a[1]) * .3 - 4, mx, my - 4, b[0], b[1])
    ctx.close_path(); pinta(ctx, CAB, 5.5, CAB_S)
    ctx.new_path(); ctx.set_source_rgb(*CAB_L); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for a, c, b in (((-50, -136), (-44, -118), (-34, -98)), ((-6, -160), (0, -134), (4, -110)), ((38, -158), (40, -136), (36, -114)), ((70, -140), (70, -120), (64, -102))):
        ctx.move_to(*a); ctx.curve_to(*c, *c, *b); ctx.stroke()
    # fone: arco com almofada + conchas + microfone
    ctx.new_path(); ctx.arc(0, -16, 116, math.pi * 1.06, math.pi * 1.94)
    ctx.set_line_cap(cairo.LINE_CAP_BUTT); ctx.set_source_rgb(*OUT); ctx.set_line_width(30); ctx.stroke_preserve()
    ctx.set_source_rgb(*ALMOF); ctx.set_line_width(20); ctx.stroke_preserve(); ctx.set_source_rgb(*FONE); ctx.set_line_width(9); ctx.stroke()
    for lado in (-1, 1):
        ctx.save(); ctx.translate(lado * 98, 6); ctx.rotate(lado * 0.06)
        suave(ctx, [(-15, -44), (15, -44), (22, -18), (22, 22), (15, 46), (-15, 46), (-22, 22), (-22, -18)]); pinta(ctx, ALMOF, 5)
        ctx.save(); ctx.translate(lado * 9, 0)
        suave(ctx, [(-14, -40), (14, -40), (21, -16), (21, 18), (14, 42), (-14, 42), (-21, 18), (-21, -16)]); pinta(ctx, FONE, 5, FONE_S)
        ctx.new_path(); ctx.arc(0, 1, 11, 0, 2 * math.pi); ctx.set_source_rgb(*AZUL); ctx.set_line_width(5); ctx.stroke()
        ctx.restore(); ctx.restore()
    ctx.new_path(); ctx.move_to(-104, 40); ctx.curve_to(-100, 80, -70, 90, -38, 80)
    ctx.set_source_rgb(*OUT); ctx.set_line_width(10); ctx.stroke_preserve(); ctx.set_source_rgb(*ALMOF); ctx.set_line_width(5); ctx.stroke()
    ctx.new_path(); ctx.save(); ctx.translate(-32, 79); ctx.scale(10, 8); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); pinta(ctx, ALMOF, 4)
    ctx.restore()


def corpo(ctx, x0, pose='contrapposto'):
    """Corpo inteiro de 4,5 cabeças, pés em y=0 (local). x0 = centro."""
    ctx.save(); ctx.translate(x0, 0)
    cp = pose == 'contrapposto'
    pel = math.radians(4 if cp else 0); omb = math.radians(-3 if cp else 0)
    quad_y = -390
    qe = (-56 * math.cos(pel), quad_y + 56 * math.sin(pel)); qd = (56 * math.cos(pel), quad_y - 56 * math.sin(pel))
    # pernas (perna esquerda da tela = apoio, reta; direita relaxada, joelho dobra para dentro)
    pe_e, pe_d = (-62, 0), (74, -6) if cp else (64, 0)
    joe_e = (-64, -200); joe_d = (40, -196) if cp else (60, -200)
    for q, j, p in ((qe, joe_e, pe_e), (qd, joe_d, pe_d)):
        membro_curvo(ctx, q, j, (p[0], p[1] - 40), 44, 30, CALCA, CALCA_S)
    for p, lado in ((pe_e, -1), (pe_d, 1)):
        x, y = p[0] + lado * 10, p[1]
        suave(ctx, [(x - 50, y - 6), (x - 42, y - 46), (x - 4, y - 58), (x + 38, y - 46), (x + 54, y - 8), (x, y + 2)]); pinta(ctx, BRANCO, 5, CINZA)
        ctx.new_path(); ctx.rectangle(x - 54, y - 12, 110, 16); pinta(ctx, CINZA, 4)
        ctx.set_source_rgb(*OUT); ctx.set_line_width(3)
        for k in range(3):
            ctx.move_to(x - 14, y - 46 + k * 10); ctx.line_to(x + 14, y - 46 + k * 10); ctx.stroke()
    # tronco: moletom largo, ombros inclinados ao contrário do quadril
    ctx.save(); ctx.translate(0, -560); ctx.rotate(omb); ctx.translate(0, 560)
    oe, od = (-138, -650), (138, -650)
    # braço de trás (esquerdo da tela, relaxado)
    membro_curvo(ctx, (oe[0] + 14, oe[1] + 12), (-170, -560), (-176, -500), 36, 31, MOL, MOL_S)
    membro_curvo(ctx, (-176, -500), (-176, -430), (-168, -362), 31, 26, MOL, MOL_S)
    ang = math.atan2(-362 + 500, -168 + 176)
    mao_luva(ctx, (-166, -352), math.pi / 2 + 0.08, 'relaxada', -1)
    suave(ctx, [(-98, -706), (0, -726), (98, -706), (70, -664), (-70, -664)]); pinta(ctx, MOL_S, 5)  # capuz
    suave(ctx, [(-150, -640), (-92, -690), (92, -690), (150, -640), (154, -560), (128, -420), (130, -392), (0, -380), (-130, -392), (-128, -420), (-154, -560)])
    pinta(ctx, MOL, 6, MOL_S)
    ctx.new_path(); ctx.move_to(-130, -420); ctx.curve_to(-60, -414, 60, -414, 130, -420); ctx.line_to(130, -394); ctx.curve_to(60, -386, -60, -386, -130, -394); ctx.close_path(); pinta(ctx, MOL_L, 4)
    suave(ctx, [(-74, -492), (74, -492), (90, -428), (-90, -428)]); pinta(ctx, MOL_S, 4)  # bolso canguru
    ctx.new_path(); ctx.set_source_rgb(*BRANCO); ctx.set_line_width(12); ctx.set_line_join(cairo.LINE_JOIN_MITER)
    for k in range(3):
        y = -620 + k * 30; ctx.move_to(-42, y); ctx.line_to(0, y + 26); ctx.line_to(42, y); ctx.stroke()
    ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx in (-24, 24):
        ctx.set_source_rgb(*BRANCO); ctx.move_to(sx, -690); ctx.curve_to(sx, -670, sx + sx * .1, -650, sx + sx * .12, -632); ctx.stroke()
        ctx.set_source_rgb(*CINZA); ctx.rectangle(sx + sx * .12 - 4, -632, 8, 14); ctx.fill()
    # pescoço + cabeça (cabeça levemente inclinada para o lado do braço que fala)
    ctx.new_path(); ctx.rectangle(-23, -712, 46, 40); pinta(ctx, PELE, 5, PELE_S)
    cabeca(ctx, 0, -800 - 4, 'feliz' if cp else 'neutro', math.radians(-4 if cp else 0))
    # braço da frente (direito da tela): explicando, mão aberta na altura do peito, cotovelo suave para baixo e para fora
    if cp:
        om, cot, pul = (od[0] - 10, od[1] + 12), (190, -478), (132, -566)
        membro_curvo(ctx, om, ((om[0] + cot[0]) / 2 + 12, (om[1] + cot[1]) / 2), cot, 36, 31, MOL, MOL_S)
        membro_curvo(ctx, cot, ((cot[0] + pul[0]) / 2 + 8, (cot[1] + pul[1]) / 2 + 6), pul, 31, 26, MOL, MOL_S)
        mao_luva(ctx, (pul[0] - 8, pul[1] - 10), math.atan2(pul[1] - cot[1], pul[0] - cot[0]) - 0.35, 'aberta', 1)
    else:
        membro_curvo(ctx, (od[0] - 14, od[1] + 12), (170, -560), (176, -500), 36, 31, MOL, MOL_S)
        membro_curvo(ctx, (176, -500), (176, -430), (168, -362), 31, 26, MOL, MOL_S)
        mao_luva(ctx, (166, -352), math.pi / 2 - 0.08, 'relaxada', 1)
    ctx.restore()
    ctx.restore()


def main():
    out = sys.argv[1]
    W, Hh = 2400, 1500
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, Hh); ctx = cairo.Context(s)
    ctx.set_source_rgb(0.96, 0.95, 0.92); ctx.paint()
    base = 1150
    # linhas-guia em cabeças
    ctx.set_line_width(2)
    for k in range(0, 6):
        y = base - k * H
        ctx.set_source_rgba(0.2, 0.4, 0.8, 0.35); ctx.move_to(60, y); ctx.line_to(1300, y); ctx.stroke()
        ctx.set_source_rgb(0.2, 0.3, 0.6); ctx.select_font_face('DejaVu Sans', 0, 1); ctx.set_font_size(26)
        ctx.move_to(70, y - 8); ctx.show_text(f'{k}')
    ctx.set_source_rgba(0.85, 0.2, 0.2, 0.5); ctx.move_to(60, base - 4.5 * H); ctx.line_to(1300, base - 4.5 * H); ctx.stroke()
    for x0, pose, nome in ((420, 'reto', 'FRENTE (medidas)'), (950, 'contrapposto', 'POSE (contrapposto)')):
        ctx.save(); ctx.translate(0, base); corpo(ctx, x0, pose); ctx.restore()
        ctx.set_source_rgb(*OUT); ctx.set_font_size(34); ctx.move_to(x0 - 150, base + 70); ctx.show_text(nome)
    ctx.set_font_size(30); ctx.move_to(70, base + 140); ctx.show_text('4,5 cabeças de altura. Cabeça = 1 (linhas azuis). Curvas, sem quina.')
    # expressões
    exprs = ['neutro', 'feliz', 'pensando', 'preocupado', 'susto']
    for i, e in enumerate(exprs):
        cx = 1520 + (i % 3) * 300; cy = 330 + (i // 3) * 420
        cabeca(ctx, cx, cy, e)
        ctx.set_source_rgb(*OUT); ctx.set_font_size(30); ctx.move_to(cx - 70, cy + 170); ctx.show_text(e.upper())
    ctx.set_font_size(40); ctx.move_to(1420, 1360); ctx.show_text('PC EM CAMADAS · personagem 2D v3')
    s.write_to_png(out); print(out)


if __name__ == '__main__':
    main()
