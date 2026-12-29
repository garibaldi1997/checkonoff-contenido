"""Arma cada cuadro. python escena.py <salida> [t1 t2 ...]   (sin tiempos: los 12 cuadros por segundo completos)"""
import os, sys, pathlib, hashlib, pickle, multiprocessing as mp, numpy as np, cv2
from materia import *; from guion import *
W, H, SS = 1080, 1920, 1.5; HW, HH = 900, 1120; HX, HY = 90, 385      # hoja en el tablero
BX, BY = -120, -140; BW, BH = 1320, 2240                             # tablero
FOTO_REAL = None   # <- ruta de una foto (jpg vertical) del equipo o de una mano: entra impresa y clavada abajo a la derecha del tablero
MANO_REAL = None   # <- recorte PNG de una mano real con la punta del plumón en (0,0) del recorte; se pega sobre el plumón
C = {}
def M(sx, sy, ang=0, px=0, py=0, esc=1., ex=None):
    """textura (px S) -> tablero (unidades): pivote px,py (unidades) que cae en sx,sy"""
    k = esc / (ex or S); a = np.deg2rad(ang); R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); m = np.eye(3); m[:2, :2] = R * k
    m[:2, 2] = [sx, sy] - R @ (np.array([px, py]) * esc); return m
def pegar(im, spr, m, a=1.):
    h, w = spr['rgb'].shape[:2]; q = np.array([[0, 0, 1], [w, 0, 1], [w, h, 1], [0, h, 1]], float) @ m.T; q = q[:, :2] / q[:, 2:]
    x0, y0 = np.maximum(0, np.floor(q.min(0)) - 1).astype(int); x1, y1 = np.minimum([im.shape[1], im.shape[0]], np.ceil(q.max(0)) + 2).astype(int)
    if x1 <= x0 or y1 <= y0: return
    m = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]]) @ m; tam = (int(x1 - x0), int(y1 - y0))
    A = cv2.warpPerspective(spr['a'], m, tam, flags=cv2.INTER_LINEAR); A = (A if A.ndim == 3 else A[..., None]) * a
    R = cv2.warpPerspective(spr['rgb'], m, tam, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - A) + R * A
def oscurecer(im, som, m, k=.6):
    h, w = som.shape; q = np.array([[0, 0, 1], [w, 0, 1], [w, h, 1], [0, h, 1]], float) @ m.T; q = q[:, :2] / q[:, 2:]
    x0, y0 = np.maximum(0, np.floor(q.min(0)) - 1).astype(int); x1, y1 = np.minimum([im.shape[1], im.shape[0]], np.ceil(q.max(0)) + 2).astype(int)
    if x1 <= x0 or y1 <= y0: return
    m = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]]) @ m; A = cv2.warpPerspective(som, m, (int(x1 - x0), int(y1 - y0)))[..., None] * k
    im[y0:y1, x0:x1] *= 1 - A * np.array([.92, .97, 1.], f32)          # la sombra jala tantito a cálido
def sombra_papel(im, V, w, h, m, alt, base=3., k=.62):
    """Sombra de una hoja con las esquinas levantadas alt=[si,sd,id,ii] (unidades)."""
    P = np.array([[0, 0, 1], [w * S, 0, 1], [w * S, h * S, 1], [0, h * S, 1]], float) @ m.T; P = P[:, :2]; L = -LUZ[:2] / LUZ[2]; esc = 0.5
    for sua, kk, f in ((2.5, k * .55, 1.), (11, k * .6, 1.6)):
        Q = np.array([p + L * (base * f + a * 1.05) for p, a in zip(P, alt)]); pts = []
        for i in range(4):
            a, b = Q[i], Q[(i + 1) % 4]; e = (b - a); c0 = P[i] + L * base * f; c1 = P[(i + 1) % 4] + L * base * f
            for t in np.linspace(0, 1, 24, endpoint=False):              # sólo la esquina se separa; el centro toca
                recto = c0 + (c1 - c0) * t; g = max(0, 1 - t / .34) ** 2; g2 = max(0, 1 - (1 - t) / .34) ** 2
                pts.append(recto + (a - c0) * g + (b - c1) * g2)
        pts = np.c_[np.array(pts), np.ones(len(pts))] @ V.T; pts = pts[:, :2] / pts[:, 2:] * esc
        q = np.zeros((int(im.shape[0] * esc), int(im.shape[1] * esc)), f32); cv2.fillPoly(q, [np.int32(pts * 16)], 1., cv2.LINE_AA, 4)
        q = cv2.resize(blur(q, sua * SS * esc), (im.shape[1], im.shape[0])); im *= 1 - q[..., None] * kk

def esquinas(h, w, alt, radio):
    yy, xx = np.mgrid[0:h, 0:w].astype(f32); o = np.zeros((h, w), f32)
    for (cx, cy), a in zip(((0, 0), (w, 0), (w, h), (0, h)), alt):
        if a > .1:
            d = (np.abs(xx - cx) + np.abs(yy - cy) * .92); o += a * S * np.clip(1 - d / (radio * S), 0, 1) ** 2.2
    return o

def preparar():
    p = pathlib.Path(sys.argv[1]).resolve() / 'materiales.pkl'
    if p.exists(): C.update(pickle.load(open(p, 'rb'))); return
    h, w = int(HH * S), int(HW * S); K = {}
    base, alt = papel(h, w, [.86, .845, .80], 21); yy, xx = np.mgrid[0:h, 0:w].astype(f32)
    # doblada en cuatro: así llegó a la pared
    dx, dy = np.abs(xx - w * .497 - ruido(h, w, 300, 40, 1) * 2), np.abs(yy - h * .502 - ruido(h, w, 300, 41, 1) * 2)
    alt = alt + -1.1 * np.exp(-dx / 2.4) - 1.1 * np.exp(-dy / 2.4) + np.clip(1 - dx / (90 * S), 0, 1) ** 2 * 3.2 - np.clip(1 - dy / (110 * S), 0, 1) ** 2 * 4.2 + ruido(h, w, 330, 42, 2) * 5
    K['alt'] = alt.astype(f32); base *= (1 + .10 * np.exp(-dx / 1.6) + .10 * np.exp(-dy / 1.6))[..., None]
    tx = [(58, 118, 62, True, 'TURNO DE DÍA'), (60, 166, 40, False, 'Total a la semana'), (52, 312, 182, True, '48'), (288, 312, 182, True, 'h')]; li = [(56, 384, 844, 384, 2.2)]
    for i, d in enumerate(FILAS): tx += [(60, fila(i), 52, False, d), (400, fila(i), 52, True, '8'), (446, fila(i), 52, True, 'h')]; li.append((56, fila(i) + 24, 844, fila(i) + 24, 1.1))
    ton = imprimir(h, w, tx, li); K['hoja'] = (base * (1 - ton[..., None] * .955) + ton[..., None] * .008).astype(f32); K['toner'] = ton
    n = int(340 * S); nb, na = papel(n, n, rgb(250, 214, 84), 61, .8); K['nota'] = nb.astype(f32); K['nalt'] = na
    K['pl'] = {}
    for j, (c, nom) in enumerate(((rgb(24, 66, 170), 'azul'), (rgb(204, 34, 40), 'rojo'))):
        for v in range(3): K['pl'][nom, v] = plumon(c, np.deg2rad(47 + (v - 1) * 2.6), np.deg2rad(49 + (v - 1) * 1.5), 'PERMANENTE')
    K['cintas'] = [cinta(168, 50, 100 + 20 * i) for i in range(4)]
    tr, fin = escribir('Tómale captura', 40, 64, 54, 77, 1.0); K['captura'] = cinta(fin + 34, 84, 300, (tr, 5.2, AZUL)); K['cap_w'] = fin + 46
    K['tach'] = {k: tachuela(c) for k, c in (('roja', rgb(214, 40, 38)), ('azul', rgb(36, 84, 190)), ('hueso', rgb(232, 224, 204)))}
    # ---- tablero: corcho + lo que ya estaba clavado
    k = 1.5; cor = corcho(int(BH * k), int(BW * k)); V = np.array([[k, 0, -BX * k], [0, k, -BY * k], [0, 0, 1.]])
    def hojita(w_, h_, textos, lineas, x, y, ang, tono, sem, alza, extra=None):
        hh, ww = int(h_ * S), int(w_ * S); b, a = papel(hh, ww, tono, sem); t = imprimir(hh, ww, textos, lineas, sem + 9); a = a + ruido(hh, ww, 200, sem + 4, 2) * 5 + esquinas(hh, ww, alza, 120); r_ = b * (1 - t[..., None] * .95)
        if extra:
            T_ = Tinta(hh, ww, sem + 5)
            for P, rr, co in extra: T_.aplicar(T_.A, P, rr, co)
            r_ = r_ * np.exp(-T_.A)
        m = M(x, y, ang); sombra_papel(cor, V, w_, h_, m, alza); pegar(cor, dict(rgb=(r_ * sombra_h(a, .8)[..., None]).astype(f32), a=np.ones((hh, ww, 1), f32)), V @ m)
    def clavo(x, y, c): m = V @ M(x, y, 0, 60, 60); oscurecer(cor, K['tach'][c]['som'], m, .55); pegar(cor, K['tach'][c], m)
    hojita(400, 104, [(66, 78, 74, True, 'AVISOS')], [], 338, 96, 1.1, [.80, .80, .78], 71, [4, 14, 10, 6]); clavo(360, 116, 'hueso'); clavo(716, 124, 'hueso')
    dias = [(38 + 62 * j, 122, 30, True, d) for j, d in enumerate('LMMJVSD')]; q = []
    for d in range(1, 32): c_, f_ = (d + 3) % 7, (d + 3) // 7; q.append((38 + 62 * c_ - (9 if d > 9 else 0), 176 + 52 * f_, 32, False, str(d)))
    cal = curva([(330, 150), (302, 140), (276, 158), (276, 186), (304, 196), (334, 180), (332, 154), (308, 142)])
    hojita(480, 440, [(38, 70, 54, True, 'ENERO 2027')] + dias + q, [(34, 86, 446, 86, 2)], 70, 1580, -2.4, [.82, .81, .76], 81, [6, 5, 22, 16], [(cal, 5, ROJO)]); clavo(492, 1592, 'azul')
    if FOTO_REAL:
        f = (np.asarray(Image.open(FOTO_REAL).convert('RGB').resize((int(330 * S), int(410 * S))), f32) / 255) ** 2.2; g = np.ones((int(450 * S), int(360 * S), 3), f32) * .86; g[int(15 * S):int(15 * S) + f.shape[0], int(15 * S):int(15 * S) + f.shape[1]] = f
        m = M(640, 1560, 3); sombra_papel(cor, V, 360, 450, m, [4, 8, 14, 8]); pegar(cor, dict(rgb=g, a=np.ones(g.shape[:2] + (1,), f32)), V @ m); clavo(820, 1580, 'roja')
    else:
        hojita(330, 330, [(34, 76, 40, True, 'ROL DE'), (34, 122, 40, True, 'LIMPIEZA'), (34, 184, 30, False, 'lun  almacén'), (34, 226, 30, False, 'mié  comedor'), (34, 268, 30, False, 'vie  patio')], [(30, 140, 300, 140, 2)], 662, 1622, 3.2, [.70, .78, .84], 91, [5, 9, 26, 10]); clavo(836, 1644, 'hueso')
    for x, y, c in ((132, 214, 'roja'), (944, 300, 'azul'), (590, 1700, 'roja')): clavo(x, y, c)
    K['cor'] = cor.astype(f32); K['corV'] = np.linalg.inv(V)
    # luz de ventana: dos franjas suaves y caída hacia abajo
    hh, ww = BH // 4, BW // 4; yy, xx = np.mgrid[0:hh, 0:ww].astype(f32) * 4; q = xx * .80 + yy * .60; v = np.zeros((hh, ww), f32)
    for a, b in ((-500, 520), (610, 1190), (1280, 1830)): v += ss(a, a + 90, q) * ss(b + 90, b, q)
    K['ven'] = (v * (1 - .22 * ss(700, 2300, yy + xx * .3))).astype(f32); C.update(K); pickle.dump(K, open(p, 'wb'), 4)

def calcomania():
    """marca/logo-checkonoff.png tal cual, sobre una calcomanía blanca de esquinas redondas."""
    if 'cal' not in C:
        L = np.asarray(Image.open(AQ.parents[2] / 'marca' / 'logo-checkonoff.png').convert('RGBA'), f32) / 255; lh, lw = L.shape[:2]; ex = lw / LOGO[2]; p = int(12 * ex); h, w = lh + 2 * p, lw + 2 * p
        g = np.full((h, w, 3), .975, f32); a = L[..., 3:]; g[p:p + lh, p:p + lw] = g[p:p + lh, p:p + lw] * (1 - a) + L[..., :3] * a
        m = Image.new('L', (w * 4, h * 4)); ImageDraw.Draw(m).rounded_rectangle([4, 4, w * 4 - 5, h * 4 - 5], int(20 * ex * 4), fill=255); m = np.asarray(m.resize((w, h), Image.LANCZOS), f32)[..., None] / 255
        C['cal'] = dict(rgb=g, a=m, ex=ex, w=w / ex, h=h / ex)
    return C['cal']
def azar(f, k): return int(hashlib.md5(f'{f}-{k}'.encode()).hexdigest()[:8], 16) / 2 ** 32 - .5
def camara(t):
    i = max(j for j in range(len(CAM)) if CAM[j][0] <= t); a, b = np.array(CAM[i]), np.array(CAM[min(i + 1, len(CAM) - 1)])
    u = 0 if b[0] <= a[0] else ss(0, 1, (t - a[0]) / (b[0] - a[0])); return a[1:] + (b[1:] - a[1:]) * u
def cuadro(fr):
    t = fr / FPS; cx, cy, z, g, per = camara(t); j = lambda k, a: azar(fr, k) * 2 * a; quieto = t > CAPTURA + .3
    if not quieto: cx += j('x', .9); cy += j('y', .9); g += j('g', .035)
    a = np.deg2rad(g); V = np.array([[SS, 0, W / 2 * SS], [0, SS, H / 2 * SS], [0, 0, 1.]]) @ np.array([[1, 0, 0], [0, 1, 0], [0, -per, 1.]]) @ np.array([[np.cos(a) * z, -np.sin(a) * z, 0], [np.sin(a) * z, np.cos(a) * z, 0], [0, 0, 1.]]) @ np.array([[1, 0, -cx], [0, 1, -cy], [0, 0, 1.]])
    im = cv2.warpPerspective(C['cor'], V @ C['corV'], (int(W * SS), int(H * SS)), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    # ---- hoja: el plumón la mueve tantito y las esquinas respiran hasta que llega la cinta
    act = [q for q in T if q[0] <= t < q[1]]; u = ss(ENDEREZA, ENDEREZA + .28, t); empuja = .10 if act and act[0][2] == 'hoja' else .02
    ang = (-1.5 + j('ha', empuja)) * (1 - u); hx, hy = (j('hx', .7) if act else 0) * (1 - u), 0
    alza = np.array([20, 30, 58, 40.]) + (0 if u == 1 else np.array([j(f'e{i}', 5) for i in range(4)]))
    for i, tc in enumerate(CINTAS): alza[i] = 3 if t >= tc + 1 / FPS else alza[i]
    if quieto: alza[:] = 3
    mh = M(HX + HW / 2 + hx, HY + 26, ang, HW / 2, 26); h, w = C['alt'].shape
    A = tinta(t, 'hoja', h, w); alt = C['alt'] + esquinas(h, w, alza, 230); L = sombra_h(blur(alt, .8), .95)
    # la tinta mojada brilla un momento
    col = C['hoja'] * np.exp(-A)
    sombra_papel(im, V, HW, HH, mh, alza); pegar(im, dict(rgb=(col * L[..., None]).astype(f32), a=np.ones((h, w, 1), f32)), V @ mh)
    def clavo(x, y, c): m = V @ M(x, y, 0, 60, 60); oscurecer(im, C['tach'][c]['som'], m, .55); pegar(im, C['tach'][c], m)
    clavo(540, HY + 24, 'roja')
    # ---- nota amarilla: llega, se escribe, se arranca y se hace bola
    a0, a1 = NOTA; nx, ny = 596, 1254
    if a0 <= t < a1:
        n = C['nota'].shape[0]; k = round((t - a0) * FPS); al = [90, 24, 0][min(k, 2)]; An = tinta(t, 'nota', n, n); alz = [2, 2, 34 + j('na', 4), 26 + j('nb', 4)]
        ha = C['nalt'] + esquinas(n, n, alz, 210); c = C['nota'] * np.exp(-An) * sombra_h(blur(ha, .8), .9)[..., None]
        m = M(nx + 170, ny, 2.2 + j('ng', .12) + al * .06, 170, 0, 1 + al * .002); sombra_papel(im, V, 340, 340, m, alz, 2.5 + al); pegar(im, dict(rgb=c.astype(f32), a=np.ones((n, n, 1), f32)), V @ m)
    elif a1 <= t < a1 + 1.0:
        k = round((t - a1) * FPS); n = C['nota'].shape[0]; tex = C['nota'] * np.exp(-tinta(a1, 'nota', n, n)); et = min(3, k // 2); c = arrugar(tex, et, 400 + k)
        tam = [1.0, 1.0, .92, .86, .78, .74][min(k, 5)]; v_ = max(0, k - 6); x, y = nx + 170 - k * 3 + j('bx', 5) + v_ * 95, ny + 160 - k * 5 + j('by', 5) - v_ * 20 + v_ ** 2 * 62; al = [10, 22, 34, 44, 50, 54][min(k, 5)] + v_ * 16
        m = M(x, y, [4, 9, -6, 14, 31, 58][min(k, 5)] + v_ * 47, 170, 170, tam * (1 + v_ * .06)); L_ = -LUZ[:2] / LUZ[2] * al; ms = M(x + L_[0], y + L_[1], [4, 9, -6, 14, 31, 58][min(k, 5)] + v_ * 47, 170, 170, tam * 1.03)
        oscurecer(im, blur(c['a'][..., 0] if c['a'].ndim == 3 else c['a'], al * .32 * S), V @ ms, .62); pegar(im, c, V @ m)
    # ---- cintas
    for i, tc in enumerate(CINTAS):
        if t < tc: continue
        al = 60 if t < tc + 1 / FPS - 1e-6 else 0; x, y = ((HX + 22, HY + 22), (HX + HW - 22, HY + 24), (HX + HW - 20, HY + HH - 22), (HX + 22, HY + HH - 24))[i]; gi = (-43, 44, -46, 42)[i]; ci = C['cintas'][i]
        oscurecer(im, blur(ci['a'][..., 0], (1.5 + al * .2) * S), V @ M(x + 2 + al * .46, y + 2.6 + al * .62, gi, 90, 31, 1 + al * .003), .42); pegar(im, ci, V @ M(x, y, gi, 90, 31, 1 + al * .003), 1)
    if t >= CAPTURA:
        k = round((t - CAPTURA) * FPS); al = [50, 0][min(k, 1)]; c = C['captura']; cw = C['cap_w']; e = (1 + al * .003) * 1.0
        oscurecer(im, blur(c['a'][..., 0], (1.8 + al * .2) * S), V @ M(540 + 3 + al * .46, 330 + 3.5 + al * .62, -1.6, cw / 2, 48, e), .5); pegar(im, c, V @ M(540, 330, -1.6, cw / 2, 48, e))
    # ---- calcomanía con el logo oficial: aquí su sombra; el logo entra después del revelado para no alterar sus colores
    cal = None
    if t >= SELLO:
        al = 60 if t < SELLO + 1 / FPS - 1e-6 else 0; c = calcomania(); e = 1 + al * .002; cal = (c, 1 if al else 0, e)
        oscurecer(im, blur(c['a'][..., 0], (1.6 + al * .2) * c['ex']), V @ M(LOGO[0] + 2 + al * .46, LOGO[1] + 2.8 + al * .62, 2, c['w'] / 2, c['h'] / 2, e, c['ex']), .5)
    # ---- plumón
    q = plumon_en(t)
    if q:
        capa, p, colr, alto = q; m0 = mh if capa == 'hoja' else M(nx + 170, ny, 2.2, 170, 0); p = m0 @ np.array([p[0] * S, p[1] * S, 1]); s = C['pl']['azul' if colr is AZUL else 'rojo', int((azar(fr // 2, 'pose') + .5) * 2.999)]; e = 1.0
        p = p[:2] + [j('px', .8), j('py', .8)]; o = s['o'] / ESC; L_ = -LUZ[:2] / LUZ[2] * alto
        oscurecer(im, blur(s['som'], alto * .16 * ESC), V @ M(p[0] + L_[0], p[1] + L_[1], 0, o, o, e, ESC), .60); pegar(im, s, V @ M(p[0], p[1], 0, o, o, e, ESC))
        # MANO_REAL: pegar(im, sprite_mano, V @ M(p[0], p[1], 0, ox, oy)) va aquí, encima del plumón
    # ---- luz de la ventana, revelado
    v = cv2.warpPerspective(C['ven'], V @ np.array([[4, 0, BX + j('vx', 1.5)], [0, 4, BY], [0, 0, 1.]]), (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REPLICATE)[..., None]
    im = im * (np.array([.70, .735, .80], f32) * (1 - v) + np.array([1.13, 1.07, .955], f32) * v)
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
    if z > 1.03:                                                    # poca profundidad, como cámara cerca de la pared
        b1 = blur(im, 3.2); yy = np.abs(np.arange(H, dtype=f32) / H - .44)[:, None, None]; k = ss(.34, .56, yy) * min(1, (z - 1.03) / .1); im = im * (1 - k) + b1 * k
    yy, xx = np.mgrid[0:H, 0:W].astype(f32); vi = 1 - .20 * ss(.55, 1.15, np.hypot((xx / W - .5) * 1.1, (yy / H - .47) * 1.25) * 1.35)
    im = im * vi[..., None] * (1 + (0 if quieto else j('exp', .011))) * 1.05
    im = np.clip(im, 0, None); im = im * (1 + im / 2.6) / (1 + im / 1.12) * 1.36        # curva suave de película
    o = np.clip(im, 0, 1) ** (1 / 2.2)
    if cal: c, _, e = cal; pegar(o, c, np.diag([1 / SS, 1 / SS, 1]) @ V @ M(LOGO[0], LOGO[1], 2, c['w'] / 2, c['h'] / 2, e, c['ex']))
    o = o + rng(fr + 7).normal(size=(H, W, 1)).astype(f32) * .010
    return (o.clip(0, 1) * 255 + .5).astype(np.uint8)
def tinta(t, capa, h, w):
    """Lo terminado se guarda; sólo el trazo vivo se recalcula."""
    k = C.setdefault(('T', capa), dict(T=Tinta(h, w, 9 if capa == 'hoja' else 19), n=0, A=np.zeros((h, w, 3), f32))); hechos = [i for i, q in enumerate(T) if q[2] == capa and q[1] <= t]
    if len(hechos) < k['n']: k['n'] = 0; k['A'][:] = 0
    for i in hechos[k['n']:]: k['T'].aplicar(k['A'], T[i][3], T[i][4], T[i][5])
    k['n'] = len(hechos); viva = [q for q in T if q[2] == capa and q[0] <= t < q[1]]
    if not viva: return k['A']
    A = k['A'].copy()
    for q in viva: k['T'].aplicar(A, q[3], q[4], q[5], max(.04, (t + 1 / FPS - q[0]) / (q[1] - q[0])) if t + 1 / FPS < q[1] else 1., 1.)
    return A
def plumon_en(t):
    """(capa, punta, color, altura) o None. La punta va donde termina el trazo de este cuadro."""
    for q in T:
        if q[0] <= t < q[1]: P = q[3]; return q[2], P[min(len(P) - 1, int(len(P) * min(1, (t + 1 / FPS - q[0]) / (q[1] - q[0]))))], q[5], 0
    pre = [q for q in T if q[1] <= t]; post = [q for q in T if q[0] > t]; a = pre[-1] if pre else None; b = post[0] if post else None
    if a and b and a[2] == b[2] and a[5] is b[5] and b[0] - a[1] < .8:
        u = (t - a[1]) / (b[0] - a[1]); return a[2], a[3][-1] * (1 - u) + b[3][0] * u, a[5], 26 * np.sin(np.pi * u) + 4
    if b and b[0] - t < .26: k = (b[0] - t) / .26; return b[2], b[3][0] + np.array([190, 210]) * k, b[5], 20 + 90 * k   # entra a saltos
    if a and t - a[1] < .3 and a[1] > 0: k = (t - a[1]) / .3; return a[2], a[3][-1] + np.array([330, 360]) * k, a[5], 16 + 120 * k
    return None
def obrero(a):
    cv2.setNumThreads(1); preparar(); sal, L = a
    for n, f in L: cv2.imwrite(f'{sal}/f{n:05d}.png', cuadro(f)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1])
if __name__ == '__main__':
    sal = pathlib.Path(sys.argv[1]).resolve(); sal.mkdir(parents=True, exist_ok=True); ts = [float(x) for x in sys.argv[2:]]; preparar(); C.clear()
    d = sal / ('prueba' if ts else 'cuadros'); d.mkdir(exist_ok=True); [x.unlink() for x in d.glob('*.png')]
    L = list(enumerate([round(x * FPS) for x in ts] if ts else range(int(DUR * FPS)))); N = int(os.environ.get('PROC', 4)); k = -(-len(L) // N)
    with mp.get_context('spawn').Pool(N) as po: po.map(obrero, [(str(d), L[i * k:(i + 1) * k]) for i in range(N)])
    print('cuadros', len(L))
