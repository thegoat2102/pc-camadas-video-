#!/usr/bin/env python3
"""Personagem 2D v4 PRESO AO CHÃO da cena 3D (bancada). Usa a MESMA câmera do vídeo (spec.json + voices/L.json,
mesmas contas do short.js/engine.js): os pés ficam num ponto da mesa, o tamanho segue o zoom e a profundidade,
ele anda pela linha do chão (de perfil, na diagonal da cena), sombra deitada no plano da mesa, contorno fino
escuro e tom da cena. Gigante só como primeiro plano (gancho e susto).

Uso: python3 tools/personagem_cena3d.py PASTA_DO_SHORT ENTRADA.mp4 SAIDA.mp4 [--altura-mundo 3.0]
PASTA_DO_SHORT tem spec.json, voices/L.json e voices/words.json.
"""
import json, math, os, subprocess, sys
import cairo, numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from personagem2d import visemas, Mola, FORMA, FPS, norm, SUSTO, PECA, BAIXO, JOINHA
import personagem2d_v4 as V
import perfil_v4 as PF

W, H = 1080, 1920
C30, S30 = math.cos(math.pi / 6), 0.5


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def seg(t, a, b):
    return clamp((t - a) / (b - a))


def eio(t):
    t = clamp(t); return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2


class Cena:
    def __init__(self, pasta):
        self.spec = json.load(open(os.path.join(pasta, 'spec.json')))
        L = json.load(open(os.path.join(pasta, 'voices', 'L.json'))); self.DUR = L.pop('DUR'); self.L = L
        self.ids = sorted(L, key=lambda k: L[k])
        b = self.spec.get('bancada', {}); self.persp = b.get('persp', 16); self.zm = b.get('zMesa', -2.6)

    def at(self, t):
        k = 0
        while k < len(self.ids) - 1 and t >= self.L[self.ids[k + 1]] - .25:
            k += 1
        i = self.ids[k]; return i, k, t - self.L[i]

    def cam(self, t):
        C = self.spec['cam']; d = C.get('def', [4, 6, 5, 40]); tg = lambda i: C.get(i, d)
        i, k, lt = self.at(t); a = tg(self.ids[max(0, k - 1)]); b = tg(i); f = eio(seg(lt, -.25, .9)) if k else 1
        x, y, z = (a[j] + (b[j] - a[j]) * f for j in range(3)); kk = math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * f)
        tl = (a[4] if len(a) > 4 else 1) + ((b[4] if len(b) > 4 else 1) - (a[4] if len(a) > 4 else 1)) * f
        if k == 0:
            p = eio(seg(t, 0, 2.0)); o = C.get('open', b)
            x, y, z = (o[j] + (b[j] - o[j]) * p for j in range(3)); kk = math.exp(math.log(o[3]) + (math.log(b[3]) - math.log(o[3])) * p)
            tl = (o[4] if len(o) > 4 else 1) + ((b[4] if len(b) > 4 else 1) - (o[4] if len(o) > 4 else 1)) * p
        za = (a[5] if len(a) > 5 else 0) * max(0.0, t - self.L[self.ids[max(0, k - 1)]]) if k else 0
        zb = (b[5] if len(b) > 5 else 0) * max(0.0, lt)
        kk *= math.exp(math.log(1 + za) * (1 - f) + math.log(1 + zb) * f) if k else (1 + zb)
        kk *= 1 + .02 * math.sin(t * .5)
        return {'x': x, 'y': y, 'z': z - (880 - H / 2) / kk, 'k': kk, 'tilt': tl}  # setCam(iso, c, 880)

    def P(self, c, x, y, z):
        X, Y = x - c['x'], y - c['y']; k = c['k']
        f = self.persp / max(self.persp * .25, self.persp - ((X + Y) * .62 + (z - c['z']) * .5)) if self.persp else 1
        return (W / 2 + (X - Y) * C30 * k * f, H / 2 + ((X + Y) * S30 * c.get('tilt', 1) - (z - c['z'])) * k * f), k * f

    def unP(self, c, sx, sy, z):
        """Ponto da mesa que cai no pixel (sx, sy): Newton com derivada numérica (aguenta a perspectiva)."""
        k = c['k']; u = (sx - W / 2) / (C30 * k); v = (sy - H / 2) / k + (z - c['z'])
        x, y = v + u / 2 + c['x'], v - u / 2 + c['y']
        for _ in range(30):
            (px, py), _ = self.P(c, x, y, z); ex, ey = sx - px, sy - py
            if abs(ex) + abs(ey) < 0.5:
                break
            (ax, ay), _ = self.P(c, x + 1e-3, y, z); (bx, by), _ = self.P(c, x, y + 1e-3, z)
            j11, j21, j12, j22 = (ax - px) / 1e-3, (ay - py) / 1e-3, (bx - px) / 1e-3, (by - py) / 1e-3
            det = j11 * j22 - j12 * j21
            if abs(det) < 1e-9:
                break
            dx = (ex * j22 - ey * j12) / det; dy = (j11 * ey - j21 * ex) / det
            x += 0.7 * dx; y += 0.7 * dy
        return x, y


def main():
    pasta, src, out = sys.argv[1], sys.argv[2], sys.argv[3]; a = sys.argv[4:]
    HW = float(a[a.index('--altura-mundo') + 1]) if '--altura-mundo' in a else 3.0
    cena = Cena(pasta)
    wj = json.load(open(os.path.join(pasta, 'voices', 'words.json')))
    words = sorted([[w, cena.L[i] + s0, cena.L[i] + s1] for i, ws in wj.items() for w, s0, s1 in ws], key=lambda w: w[1])
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    n = int(dur * FPS); vis = visemas(words, n)
    # ponto do pé de cada fala: canto de baixo da cena com a câmera já assentada (acompanha a mesa, não a tela)
    pisos = cena.spec.get('pisos', [[cena.zm, -2.5, 21.5, 9.8, 16.5]])  # [z, x0, x1, y0, y1]: onde ele pode pisar
    pe = {}
    for j, i in enumerate(cena.ids):
        c = cena.cam(max(cena.L[i] + 1.2, 2.1)); lado = 250 if j % 2 == 0 else 830
        best = None
        for z, x0, x1, y0, y1 in pisos:
            for qx in np.linspace(x0, x1, 61):
                for qy in np.linspace(y0, y1, 31):
                    (ux, uy), kf = cena.P(c, qx, qy, z)
                    if 110 < ux < 970 and 700 < uy < cena.spec.get('pe_max', 1680) and kf * HW * 0.9 < uy - 260:
                        d = abs(ux - lado) + abs(uy - cena.spec.get('pe_y', 1600)) * 0.6
                        if best is None or d < best[0]:
                            best = (d, qx, qy, z)
        pe[i] = best[1:] if best else None
        if i in cena.spec.get('pe', {}):
            pe[i] = tuple(cena.spec['pe'][i]) if cena.spec['pe'][i] is not None else None  # None = primeiro plano (pés fora da tela, mais perto da câmera)
    # gestos pelas palavras (absolutos), gigante no gancho e no susto
    gest = []
    if words:
        gest.append([0, max(1.2, words[min(1, len(words) - 1)][2]), 'gigante', 'explicar'])
    for w, s0, s1 in words:
        k = norm(w)
        if k in SUSTO:
            gest.append([s0 - .1, s1 + .6, 'gigante', 'susto'])
        elif k in PECA or k in BAIXO or k in JOINHA or k in {'cabo', 'cabos', 'plugue', 'pinos'}:
            gest.append([s0 - .1, s1 + .9, 'chao', 'joinha' if k in JOINHA else 'apontar'])
    gest.sort(key=lambda g: g[0])
    fim_fala = words[-1][2] if words else dur

    def gesto_em(t):
        g = None
        for c in gest:
            if c[0] <= t < c[1]:
                g = c
        if g:
            return g[2], g[3], g[0]
        return ('chao', 'comemorar', fim_fala) if t >= fim_fala else ('chao', 'explicar', 0)
    S = Mola(1.25, 55, 0.62); Y = Mola(2500, 55, 0.62); X = Mola(300, 45, 0.8)
    MX = {k: Mola(v, 110, 0.6) for k, v in (('ex', -160), ('ey', -392), ('dx', 160), ('dy', -392))}
    BW = Mola(40, 900, 0.85); BH = Mola(3, 900, 0.85); INC = Mola(0, 50, 0.6); LEAN = Mola(0, 40, 0.7); OLH = Mola(0, 60, 0.8)
    PEL = Mola(0, 40, 0.7); OMB = Mola(0, 40, 0.7)
    inicios = [w[1] for w in words]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', 'pipe:0',
                             '-filter_complex', '[0:v][1:v]overlay=0:0:shortest=1[v]', '-map', '[v]', '-map', '0:a?',
                             '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'copy', out + '.tmp.mp4'], stdin=subprocess.PIPE)
    placa = None
    if cena.spec.get('placa'):  # peças da placa: as que ficam NA FRENTE do Bob cobrem ele (profundidade de verdade)
        placa = json.load(open(os.path.join(pasta, cena.spec['placa'])))
    tele = set(cena.spec.get('teleporte', []))  # falas em que o Bob ESTALA O DEDO e se teletransporta (máx. 1-2 por vídeo)
    cosmico = cena.spec.get('cosmico', True)
    tele_de = None; fid_ant = None
    ult_frente = -9; ult_grande = 0.0; primeiro = next(v for v in pe.values() if v); pos = list(pe[cena.ids[0]] or primeiro); andando = None
    for i in range(n):
        t = i / FPS; c = cena.cam(t); fid, fk, lt = cena.at(t)
        alvo_pe = pe[fid]
        if fid != fid_ant:
            tele_de = tuple(pos) if (fid in tele and alvo_pe is not None) else None; fid_ant = fid
            if fid in cena.spec.get('aparece', []) and alvo_pe is not None:  # a câmera teletransportou: ele já está lá
                pos = list(alvo_pe); andando = None
        tp = None  # fase do teleporte: ('sai', u) no ponto velho, ('entra', u) no ponto novo
        if tele_de is not None and lt < 0.6:
            if lt < 0.34:
                pos = list(tele_de); andando = None; tp = ('estalo', lt / 0.22) if lt < 0.22 else ('sai', (lt - 0.22) / 0.12)
            else:
                pos = list(alvo_pe); andando = None; tp = ('entra', (lt - 0.34) / 0.26)
        frente = alvo_pe is None
        if frente:
            alvo_pe = tuple(pos); ult_frente = t
        elif t - ult_frente < 1 / FPS + 1e-6:  # saiu do primeiro plano: já aparece no ponto novo (sem andar fora da tela)
            pos = list(alvo_pe); andando = None
        pulo_mundo = 0.0
        if tp is None and (math.hypot(alvo_pe[0] - pos[0], alvo_pe[1] - pos[1]) > 0.05 or abs(alvo_pe[2] - pos[2]) > 0.01):  # vai até o ponto da fala nova
            if andando is None or andando[1] != alvo_pe:
                andando = (tuple(pos), alvo_pe, t)
            a0, a1, t0 = andando; L = math.hypot(a1[0] - a0[0], a1[1] - a0[1])
            if abs(a1[2] - a0[2]) > 0.01:  # outro piso (mesa -> topo do gabinete): PULO em arco
                u = clamp((t - t0) / 0.8); pulo_mundo = 4 * (abs(a1[2] - a0[2]) * 0.5 + 1.5) * u * (1 - u)
                pos = [a0[0] + (a1[0] - a0[0]) * u, a0[1] + (a1[1] - a0[1]) * u, a0[2] + (a1[2] - a0[2]) * eio(u)]
                andar = False; dist = 0
            else:
                vel = 3.2  # unidades/s
                u = clamp((t - t0) * vel / max(L, 1e-3)); pos = [a0[0] + (a1[0] - a0[0]) * u, a0[1] + (a1[1] - a0[1]) * u, a0[2]]
                andar = u < 1; dist = u * L
        else:
            andar = False; andando = None; dist = 0
        (fx, fy), kf = cena.P(c, pos[0], pos[1], pos[2] + pulo_mundo)
        esc, gesto, g0 = gesto_em(t)
        if tp is not None:
            esc, gesto = 'chao', ('joinha' if tp[0] in ('estalo', 'sai') else 'explicar')
        if esc == 'gigante' or frente:
            ult_grande = t
        if andar:
            esc, gesto = 'chao', 'andar'
        if esc == 'gigante' or (frente and esc == 'chao'):
            esc = 'gigante' if esc == 'gigante' else 'frente'
        if esc == 'gigante':  # no terço de baixo e de lado: não tapa a peça nem a legenda tapa o rosto
            s_alvo, y_alvo, x_alvo = 1.25, 2500, 300
        elif esc == 'frente':
            s_alvo, y_alvo, x_alvo = 0.8, 2060, 250
        else:
            s_alvo, y_alvo, x_alvo = kf * HW / 1000.0, fy, fx
        if esc in ('gigante', 'frente') or t - ult_grande < 0.5:  # transição em mola só ao sair do primeiro plano; no chão fica PRESO
            s = S.passo(s_alvo); y = Y.passo(y_alvo); x = X.passo(x_alvo)
        else:  # no chão: preso exatamente ao ponto da mesa
            S.v, Y.v, X.v = s_alvo, y_alvo, x_alvo; S.vel = Y.vel = X.vel = 0; s, y, x = s_alvo, y_alvo, x_alvo
        falando = vis[i] != 'X'
        al3 = cena.spec.get('alvos', {}).get(fid)
        tela_alvo = cena.P(c, *al3)[0] if al3 else (540, 880)
        alvo_local = ((tela_alvo[0] - x) / s, (tela_alvo[1] - y) / s / 0.9)
        me, md, te, td = V.alvos(gesto, t, falando, alvo_local)
        if any(0 <= t - w0 < 1 / FPS for w0 in inicios) and gesto == 'explicar':
            MX['ey'].vel -= 240; MX['dy'].vel -= 240
        P = {'t': t}
        P['mao_e'] = (MX['ex'].passo(me[0]), MX['ey'].passo(me[1])); P['mao_d'] = (MX['dx'].passo(md[0]), MX['dy'].passo(md[1]))
        P['tipo_e'], P['tipo_d'] = te, td; P['explica'] = gesto == 'explicar'; P['joinha'] = gesto == 'joinha'
        P['lean'] = LEAN.passo(14 if td == 'aponta' else (-14 if te == 'aponta' else 0))
        cp = gesto in ('explicar', 'apontar', 'joinha')
        P['pel'] = PEL.passo(math.radians(4) if cp else 0); P['omb'] = OMB.passo(math.radians(-3) if cp else 0)
        ant = [w0 for w0 in inicios if w0 <= t]
        nod = 0.05 * math.exp(-(t - ant[-1]) * 8) if ant and falando else 0
        P['inclina'] = INC.passo(0.05 * math.sin(t * 2.7) * (1 if falando else 0.3) + nod + (-0.06 if cp else 0))
        P['pisca'] = {0: 0.5, 1: 1.0, 2: 1.0, 3: 0.5}.get(i % 97, 0.0) if gesto != 'susto' else 0.0
        P['olhar'] = OLH.passo(1 if (gesto == 'apontar' and tela_alvo[0] > x) else (-1 if gesto == 'apontar' else 0))
        P['expr'] = {'susto': 'susto', 'comemorar': 'feliz'}.get(gesto, 'neutro')
        bw, bh = FORMA[vis[i]]
        if gesto == 'susto':
            bw, bh = FORMA['O'][0] * 1.1, FORMA['O'][1] * 1.3
        P['visema'] = (BW.passo(bw * 0.9), BH.passo(bh * 0.9), vis[i]); P['cordao'] = 3 * math.sin(t * 4)
        P['pe_e'], P['pe_d'] = ((-62, 0), (78, -4)) if cp else ((-62, 0), (62, 0))
        chao_y = y  # a sombra fica no chão (antes do balanço e do pulo)
        pulo = 0
        if gesto == 'andar':
            fase = math.pi * dist / (0.29 * HW)
            pulo = (1 - abs(math.sin(fase))) * 12 * s
        if gesto == 'comemorar':
            pulo = 26 * s * max(0, math.sin((t - g0) * 7))
        if gesto == 'susto':
            pulo = 40 * s * max(0, math.sin((t - g0) * 12)) * math.exp(-(t - g0) * 3)
        ctx = cairo.Context(surf); ctx.set_operator(cairo.OPERATOR_CLEAR); ctx.paint(); ctx.set_operator(cairo.OPERATOR_OVER)
        if esc not in ('gigante', 'frente'):  # sombra DEITADA no plano da mesa (projetada pela mesma câmera), um pouco para a direita/baixo
            esc_sombra = (1 - clamp(pulo / max(1, 200 * s))) * (1 - clamp(pulo_mundo / 4)) if t - ult_grande >= 0.75 else 0.0
            for raio, alfa in ((0.40 * HW / 3, 0.26), (0.22 * HW / 3, 0.5)):
                pts = [cena.P(c, pos[0] + raio * esc_sombra * (0.2 + 1.35 * math.cos(q)), pos[1] + raio * esc_sombra * 0.9 * math.sin(q) - raio * 0.1, pos[2])[0] for q in np.linspace(0, 2 * math.pi, 28)]
                ctx.new_path(); ctx.move_to(*pts[0])
                for p in pts[1:]:
                    ctx.line_to(*p)
                ctx.close_path(); ctx.set_source_rgba(0, 0, 0, alfa * esc_sombra); ctx.fill()
        fx_tp, fy_tp = 1.0, 1.0
        if tp is not None:
            if tp[0] == 'estalo' and tp[1] > 0.6:  # faísca do estalo na mão de cima
                hx, hy = x + 236 * s * 0.9, y - 760 * s
                ctx.set_source_rgba(0.95, 0.76, 0.19, 1); ctx.set_line_width(max(2, 5 * s)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                for q in range(6):
                    an = q * math.pi / 3 + 0.3; r0, r1 = 40 * s, (40 + 70 * (tp[1] - 0.6) / 0.4) * s
                    ctx.move_to(hx + math.cos(an) * r0, hy + math.sin(an) * r0); ctx.line_to(hx + math.cos(an) * r1, hy + math.sin(an) * r1)
                ctx.stroke()
            u = clamp(tp[1])
            if tp[0] in ('sai', 'entra'):
                rr = (60 + 260 * (u if tp[0] == 'sai' else 1 - u * 0.4)) * s * 1.2
                ctx.save(); ctx.translate(x, y - 380 * s); ctx.scale(1, 0.55 + 0.45 * (1 - c.get('tilt', 1)) if c.get('tilt', 1) < 1 else 0.55)
                ctx.arc(0, 0, rr, 0, 2 * math.pi); ctx.restore()
                ctx.set_source_rgba(0.95, 0.76, 0.19, 0.9 * (1 - u) if tp[0] == 'sai' else 0.9 * (1 - u)); ctx.set_line_width(max(5, 26 * s * (1 - u) + 6)); ctx.stroke()
            if tp[0] == 'sai':
                fx_tp, fy_tp = 1 + 0.6 * u, max(0.02, 1 - u)
            elif tp[0] == 'entra':
                k = clamp(u / 0.5); fx_tp = 1.6 - 0.6 * k if u < 0.5 else 1 - 0.08 * math.sin((u - 0.5) / 0.5 * math.pi)
                fy_tp = 0.02 + 1.13 * k if u < 0.5 else 1.15 - 0.15 * (u - 0.5) / 0.5
        if esc not in ('gigante', 'frente') and t - ult_grande < 0.75:  # pousando (mola): sombra colada aos pés na tela
            ctx.save(); ctx.translate(x + 10 * s, y + 4 * s); ctx.scale(1, 0.4)
            for rr, aa in ((250 * s, 0.35), (150 * s, 0.6)):
                ctx.new_path(); ctx.arc(0, 0, rr, 0, 2 * math.pi); ctx.set_source_rgba(0, 0, 0, aa); ctx.fill()
            ctx.restore()
        ctx.translate(x, y - pulo); ctx.scale(fx_tp, fy_tp); ctx.scale(s, s * (0.9 + 0.1 * (1 - c.get('tilt', 1))) * (1 + 0.015 * math.sin(t * 2.3)))  # visto um pouco de cima
        if gesto == 'andar':
            dirx = 1 if (andando and andando[1][0] - andando[0][0] - (andando[1][1] - andando[0][1]) >= 0) else -1
            ctx.scale(dirx, 1); PF.corpo_perfil(ctx, P, math.pi * dist / (0.29 * HW))
        else:
            V.corpo(ctx, P)
        surf.flush()
        A = np.ndarray((H, W, 4), np.uint8, buffer=surf.get_data()).astype(np.float32)
        # tom da cena (multiplica e tira um pouco de saturação) e contorno fino escuro; leve desfoque quando pequeno
        cols = np.where(A[..., 3].max(axis=0) > 0)[0]
        if len(cols) > 1:
            g = np.ones(W, np.float32); x0b, x1b = cols[0], cols[-1]
            g[x0b:x1b + 1] = np.linspace(1.06, 0.76, x1b - x0b + 1)
            A[..., :3] *= g[None, :, None]
        cinza = A[..., :3].mean(axis=2, keepdims=True)
        A[..., :3] = (A[..., :3] * 0.9 + cinza * 0.1) * np.array([0.88, 0.92, 0.95], np.float32)  # BGR
        if esc not in ('gigante', 'frente'):
            A = cv2.GaussianBlur(A, (3, 3), 0.6)
        if placa is not None and esc not in ('gigante', 'frente') and fid in cena.spec.get('placa_falas', cena.ids):
            mask = np.zeros((H, W), np.uint8); BXp, BYp, TOPp = placa['BX'], placa['BY'], placa['TOP']
            bx, by = pos[0] - BXp, pos[1] - BYp
            for q in placa['caixas']:
                x1, y1 = q['x'] + q['lx'], q['y'] + q['ly']
                if not (bx < x1 and by < y1):  # só a peça mais perto da câmera que o Bob
                    continue
                z0 = TOPp + q.get('z', 0)
                pts = [cena.P(c, BXp + xx, BYp + yy, zz)[0] for xx in (q['x'], x1) for yy in (q['y'], y1) for zz in (z0, z0 + q['h'])]
                hull = cv2.convexHull(np.array(pts, np.float32).astype(np.int32))
                cv2.fillConvexPoly(mask, hull, 255)
            if mask.any():
                A[..., 3] *= (1 - mask.astype(np.float32) / 255)
        al = A[..., 3]
        borda = cv2.dilate(al, np.ones((3, 3), np.uint8)) if esc not in ('gigante', 'frente') else al
        A[..., 3] = np.maximum(al, borda * 0.85)
        if cosmico and esc not in ('gigante',) and A[..., 3].max() > 0:  # Bob é um ser cósmico: brilho fino ciano no contorno
            gl = cv2.GaussianBlur(cv2.dilate(A[..., 3], np.ones((5, 5), np.uint8)), (0, 0), 5 + 4 * s) * (0.55 + 0.1 * math.sin(t * 3))
            fora = A[..., 3] < 8
            A[..., 0][fora] = 255; A[..., 1][fora] = 232; A[..., 2][fora] = 150  # BGR (#96E8FF)
            A[..., 3] = np.where(fora, gl, A[..., 3])
        proc.stdin.write(np.clip(A, 0, 255).astype(np.uint8).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit('ffmpeg falhou')
    os.replace(out + '.tmp.mp4', out); print(out)


if __name__ == '__main__':
    main()
