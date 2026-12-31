"""Vista de PERFIL do personagem v4 (andando de lado). Espaço local: pés em y=0, olhando para +x."""
import math
import cairo
from personagem2d import suave, pinta, ik, OUT, PELE, PELE_S, MOL, MOL_S, MOL_L, BRANCO, CINZA, CALCA, CALCA_S
from personagem2d import CAB, CAB_S, CAB_L, FONE, FONE_S, ALMOF, AZUL, IRIS, BOCA, DENTE
import folha_personagem as F

LONGE = 0.72  # escurece o lado de longe


def esc(c, k=LONGE):
    return tuple(v * k for v in c)


def tenis(ctx, tor, ang, longe):
    ctx.save(); ctx.translate(*tor); ctx.rotate(ang)
    c, cs = (esc(BRANCO, .85), esc(CINZA, .85)) if longe else (BRANCO, CINZA)
    suave(ctx, [(-34, -6), (-30, -40), (10, -46), (46, -30), (84, -14), (88, 6), (-34, 8)]); pinta(ctx, c, 5, cs)
    ctx.new_path(); ctx.move_to(-38, 4); ctx.line_to(92, 4); ctx.line_to(90, 18); ctx.line_to(-36, 18); ctx.close_path(); pinta(ctx, cs, 4)
    ctx.set_source_rgb(*OUT); ctx.set_line_width(3)
    for k in range(3):
        ctx.move_to(8 + k * 12, -40 + k * 4); ctx.line_to(14 + k * 12, -26 + k * 4); ctx.stroke()
    ctx.restore()


def perna(ctx, quadril, a, b, longe):
    L1, L2 = 182, 176
    joe = (quadril[0] + L1 * math.sin(a), quadril[1] + L1 * math.cos(a))
    tor = (joe[0] + L2 * math.sin(a + b), joe[1] + L2 * math.cos(a + b))
    cor, sc = (esc(CALCA), esc(CALCA_S)) if longe else (CALCA, CALCA_S)
    F.membro_curvo(ctx, quadril, joe, tor, 42, 30, cor, sc)
    tenis(ctx, (tor[0] + 4, tor[1] + 34), -0.25 * max(0, -a) + 0.1 * max(0, a), longe)
    return tor


def braco(ctx, ombro, a, longe, visema_falando=False):
    L1, L2 = 160, 150
    b = -0.35 - 0.25 * max(0, a)  # cotovelo dobra um pouco para frente
    cot = (ombro[0] + L1 * math.sin(a), ombro[1] + L1 * math.cos(a))
    pul = (cot[0] + L2 * math.sin(a - b), cot[1] + L2 * math.cos(a - b))
    cor, sc = (esc(MOL), esc(MOL_S)) if longe else (MOL, MOL_S)
    F.membro_curvo(ctx, ombro, ((ombro[0] + cot[0]) / 2, (ombro[1] + cot[1]) / 2), cot, 32, 28, cor, sc)
    F.membro_curvo(ctx, cot, ((cot[0] + pul[0]) / 2, (cot[1] + pul[1]) / 2), pul, 28, 24, cor, sc)
    ang = math.atan2(pul[1] - cot[1], pul[0] - cot[0])
    F.mao_luva(ctx, (pul[0] + 4 * math.cos(ang), pul[1] + 4 * math.sin(ang)), ang, 'relaxada', 1)


def cabeca_perfil(ctx, cx, cy, P):
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(P.get('inclina', 0) * 0.5)
    suave(ctx, [(-70, -40), (-60, -88), (-20, -116), (30, -108), (74, -70), (82, -20), (80, 20), (92, 40), (80, 52), (78, 74), (60, 92), (20, 100), (-20, 86), (-56, 50), (-74, 10)])
    pinta(ctx, PELE, 5.5, PELE_S)
    # cabelo para cima e para trás
    tufos = [(-80, 0), (-92, -60), (-70, -112), (-60, -150), (-36, -122), (-10, -176), (6, -130), (36, -168), (40, -124), (78, -142), (72, -104), (96, -92), (78, -70),
             (60, -84), (40, -64), (22, -92), (2, -66), (-16, -92), (-36, -58), (-52, -40)]
    ctx.new_path(); ctx.move_to(*tufos[0])
    for i in range(1, len(tufos)):
        a, b = tufos[i - 1], tufos[i]
        ctx.curve_to(a[0] + (b[0] - a[0]) * .3, a[1] + (b[1] - a[1]) * .3 - 4, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 4, b[0], b[1])
    ctx.close_path(); pinta(ctx, CAB, 5.5, CAB_S)
    # sobrancelha + olho (amendoado, de lado)
    ctx.save(); ctx.translate(52, -30); suave(ctx, [(-16, 2), (0, -6), (18, -2), (16, 3), (-2, 4)]); pinta(ctx, CAB, 3.5); ctx.restore()
    ab = max(0.06, 1 - P.get('pisca', 0))
    ctx.save(); ctx.translate(54, 8)
    ctx.new_path(); ctx.move_to(-12, 0); ctx.curve_to(-6, -14 * ab, 10, -14 * ab, 14, 0); ctx.curve_to(8, 9 * ab, -6, 9 * ab, -12, 0); ctx.close_path()
    ctx.set_source_rgb(*BRANCO); ctx.fill_preserve(); ctx.save(); ctx.clip()
    ctx.new_path(); ctx.arc(5, -1, 9, 0, 2 * math.pi); ctx.set_source_rgb(*IRIS); ctx.fill(); ctx.arc(6, -1, 4.5, 0, 2 * math.pi); ctx.set_source_rgb(*OUT); ctx.fill()
    ctx.arc(3, -5, 2.5, 0, 2 * math.pi); ctx.set_source_rgb(*BRANCO); ctx.fill(); ctx.restore()
    ctx.new_path(); ctx.move_to(-13, 1); ctx.curve_to(-6, -16 * ab, 10, -16 * ab, 15, 0); ctx.set_source_rgb(*OUT); ctx.set_line_width(4.5); ctx.stroke()
    ctx.restore()
    # boca de lado (abre com o visema)
    bw, bh, nome = P['visema']
    ctx.new_path()
    if bh < 5:
        ctx.set_source_rgb(*OUT); ctx.set_line_width(4.5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.move_to(62, 66); ctx.line_to(80, 64); ctx.stroke()
    else:
        h = bh * 0.8; ctx.move_to(56, 64); ctx.curve_to(66, 64 - h * .3, 80, 62 - h * .3, 84, 62); ctx.curve_to(82, 62 + h * .7, 66, 64 + h * .7, 56, 64); ctx.close_path()
        ctx.set_source_rgb(*BOCA); ctx.fill_preserve(); ctx.set_source_rgb(*OUT); ctx.set_line_width(4); ctx.stroke()
    # fone: concha do lado (grande), arco por cima, microfone até a boca
    ctx.new_path(); ctx.save(); ctx.translate(-8, -10); ctx.scale(52, 60); ctx.arc(0, 0, 1, math.pi * 1.25, math.pi * 1.75); ctx.restore()
    ctx.set_line_cap(cairo.LINE_CAP_BUTT); ctx.set_source_rgb(*OUT); ctx.set_line_width(28); ctx.stroke_preserve(); ctx.set_source_rgb(*ALMOF); ctx.set_line_width(18); ctx.stroke()
    ctx.new_path(); ctx.arc(-8, 20, 118, math.pi * 1.36, math.pi * 1.60)
    ctx.set_source_rgb(*OUT); ctx.set_line_width(30); ctx.stroke_preserve(); ctx.set_source_rgb(*ALMOF); ctx.set_line_width(20); ctx.stroke_preserve(); ctx.set_source_rgb(*FONE); ctx.set_line_width(9); ctx.stroke()
    ctx.new_path(); ctx.save(); ctx.translate(-24, 0); ctx.scale(38, 46); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); pinta(ctx, FONE, 5, FONE_S)
    ctx.new_path(); ctx.arc(-24, 0, 17, 0, 2 * math.pi); ctx.set_source_rgb(*AZUL); ctx.set_line_width(7); ctx.stroke()
    ctx.new_path(); ctx.move_to(0, 36); ctx.curve_to(24, 76, 50, 82, 62, 78); ctx.set_source_rgb(*OUT); ctx.set_line_width(10); ctx.stroke_preserve(); ctx.set_source_rgb(*ALMOF); ctx.set_line_width(5); ctx.stroke()
    ctx.new_path(); ctx.save(); ctx.translate(66, 78); ctx.scale(10, 8); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); pinta(ctx, ALMOF, 4)
    ctx.restore()


def corpo_perfil(ctx, P, fase):
    """fase: ângulo do ciclo de passada (rad). Uma passada = pi."""
    A = 0.42
    s = math.sin(fase)
    quad = (0, -390)
    # perna de longe (fase + pi), braço de longe (oposto à perna de longe)
    aL = A * math.sin(fase + math.pi); bL = -0.95 * max(0, math.sin(fase + math.pi + math.pi / 2)) - 0.08
    aP = A * s; bP = -0.95 * max(0, math.sin(fase + math.pi / 2)) - 0.08
    braco(ctx, (-6, -672), 0.75 * math.sin(fase), True)
    perna(ctx, quad, aL, bL, True)
    # tronco de perfil: casaco com a camiseta aparecendo na frente
    suave(ctx, [(-34, -716), (-60, -724), (-70, -696), (-40, -680)]); pinta(ctx, MOL_S, 5)  # capuz
    suave(ctx, [(30, -700), (58, -660), (62, -520), (66, -410), (40, -398), (36, -560)]); pinta(ctx, BRANCO, 5, CINZA)
    suave(ctx, [(-40, -712), (24, -712), (44, -680), (46, -600), (44, -470), (48, -404), (-52, -398), (-60, -470), (-66, -600), (-62, -684)]); pinta(ctx, MOL, 6, MOL_S)
    ctx.new_path(); ctx.set_source_rgb(*BRANCO); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(38, -690); ctx.curve_to(42, -600, 42, -500, 46, -420); ctx.stroke()
    ctx.new_path(); ctx.move_to(-58, -428); ctx.line_to(48, -428); ctx.line_to(48, -404); ctx.line_to(-56, -400); ctx.close_path(); pinta(ctx, MOL_L, 4)
    ctx.new_path(); ctx.rectangle(-10, -724, 40, 36); pinta(ctx, PELE, 5, PELE_S)  # pescoço
    perna(ctx, quad, aP, bP, False)
    cabeca_perfil(ctx, 4, -806, P)
    braco(ctx, (-4, -668), 0.75 * math.sin(fase + math.pi), False)
