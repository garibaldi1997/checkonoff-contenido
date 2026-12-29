"""Arma "Con sueter": placas de escena.py + perro real + sombra del tecnico + interfaz + subtitulos.  python reel.py <trabajo> [t1 t2 ...]
<trabajo> trae tiempos.json, mezcla.wav, tomas/ y tx/. Con segundos saca hoja.jpg; sin ellos, reel.mp4.
OTRA FOTO DE PERRO: pasala por perro.py y ajusta OJOS y CUELLO de abajo."""
import json, os, sys, pathlib, subprocess, functools, multiprocessing as mp, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQ = pathlib.Path(__file__).resolve().parent; R = AQ.parents[2]; w = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(R / 'plantillas/s53b/mie')); cv2.setNumThreads(1); PR = bool(os.environ.get('PRUEBA'))
D = json.load(open(w / 'tiempos.json')); E = dict(D['ev']); F = {x['id']: x for x in D['frases']}; FPS = 30; W, H = 1080, 1920
s01 = lambda t, a, b: (lambda u: u * u * (3 - 2 * u))(min(max((t - a) / (b - a), 0), 1)); lin = lambda t, a, b: min(max((t - a) / (b - a), 0), 1); fin = lambda k: F[k]['t'] + F[k]['d']; pal = lambda k, i: F[k]['w'][i]['t']
def grado(I):
    """el sol de enero: mas contraste y color que lo que entrega AgX"""
    l = I @ np.array([.114, .587, .299], np.float32); I = l[..., None] + (I - l[..., None]) * 1.22; I = np.clip(I, 0, 1); I = I * I * (3 - 2 * I) * .42 + I * .58; return np.clip(I * np.array([.985, 1.005, 1.022], np.float32) * 1.03, 0, 1).astype(np.float32)
@functools.lru_cache(12)
def placa(n, tam=(W, H), g=True):
    I = cv2.imread(str(w / f'tomas/{n}.png'), cv2.IMREAD_COLOR)
    if I is None: assert PR, n; I = np.full((1920, 1080, 3), 128, np.uint8)
    I = I.astype(np.float32) / 255
    if tam and (I.shape[1], I.shape[0]) != tam: I = cv2.resize(I, tam, interpolation=cv2.INTER_CUBIC)
    return grado(I) if g else I
@functools.lru_cache(4)
def hueco(n, tam=(W, H)):
    I = cv2.imread(str(w / f'tomas/{n}_h.png'), 0)
    if I is None: assert PR; return np.zeros(tam[::-1], np.float32)
    I = cv2.medianBlur(I, 5).astype(np.float32) / 255; return cv2.resize(I, tam, interpolation=cv2.INTER_CUBIC).clip(0, 1) if tam else I
info = functools.lru_cache(None)(lambda n: json.load(open(w / f'tomas/{n}.json')))
def encuadra(I, z, cx=540., cy=960., px=540., py=960., g=0.):
    c, n = np.cos(np.radians(g)) * z, np.sin(np.radians(g)) * z; T = np.float32([[c, -n, px - c * cx + n * cy], [n, c, py - n * cx - c * cy]]); return cv2.warpAffine(I, T, (W, H), flags=cv2.INTER_CUBIC if z > 1.02 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), T
Yg, Xg = np.mgrid[0:H, 0:W].astype(np.float32)
@functools.lru_cache(6)
def matamask(n):
    I = placa(n); b, g, r = I[..., 0], I[..., 1], I[..., 2]; m = ((r - g > .22) & (b - g > .03)).astype(np.float32); return np.clip(cv2.GaussianBlur(m, (0, 0), 16) * 1.5, 0, 1)
def flores(I): m = ((I[..., 2] - I[..., 1] > .22) & (I[..., 0] - I[..., 1] > .03)).astype(np.float32); return np.clip(cv2.GaussianBlur(m, (0, 0), 16) * 1.5, 0, 1)
def viento(I, n, t, a=5.):
    m = matamask(n) if n else flores(I); v = a * (.65 + .35 * np.sin(1.1 * t + 1)); dx = v * m * (np.sin(2.3 * t + Yg * .006 + Xg * .003) + .45 * np.sin(5.1 * t + Yg * .017 + 1)); dy = v * .45 * m * np.sin(2.9 * t + Xg * .010); return cv2.remap(I, Xg + dx.astype(np.float32), Yg + dy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
# ---- sombra del tecnico, proyectada con el mismo sol de la escena
SOL = np.array([.40, .84, -.60]); SOL /= np.linalg.norm(SOL)
@functools.lru_cache(None)
def tecnico():
    from gente import Persona; q = Persona(1, .30, .15, .12, .15, 'camisa', 'gorra', ('mochila2',), sem=3); q.anima('07_01', 0, 0, 0, ciclo=True, reps=9, vel=.92); return q
def sombra(t, n='A'):
    from pinta import tri
    q = tecnico(); P = q.cuadro(max(t, 0) + 1.); x0 = q.cuadro(1.)[:, 0].mean(); X = np.stack([P[:, 0] - x0 - 2.70, -.60 - P[:, 2], P[:, 1]], 1); k = (.155 - X[:, 1]) / SOL[1]; Q = X + k[:, None] * SOL; k0 = (0 - X[:, 1]) / SOL[1]; Q0 = X + k0[:, None] * SOL; m = Q0[:, 0] > .55; Q[m] = Q0[m]
    p = Q[:, 2] < 0; kz = -X[:, 2] / SOL[2]; Qz = X + kz[:, None] * SOL; Q[p] = Qz[p]; c = info(n)['cam']; M = np.array(c['M']); V = Q @ M[:3, :3].T + M[:3, 3]; x = 540 + c['f'] * V[:, 0] / -V[:, 2]; y = 960 - c['f'] * V[:, 1] / -V[:, 2]
    zb = np.full((H, W), -1e9, np.float32); ib = np.full((H, W), -1, np.int32); tri(x.astype(np.float32), y.astype(np.float32), np.zeros(len(x), np.float32), q.F, zb, ib, np.zeros_like(zb), np.zeros_like(zb)); return cv2.GaussianBlur(cv2.morphologyEx((ib >= 0).astype(np.float32), cv2.MORPH_CLOSE, np.ones((5, 5))), (0, 0), 2.6)
# ---- el perro: foto real que respira, ladea la cabeza y parpadea
@functools.lru_cache(2)
def pq(n): I = cv2.imread(str(w / f'../tx/{n}.png') if not (w / f'tx/{n}.png').exists() else str(w / f'tx/{n}.png'), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; I[..., :3] *= I[..., 3:]; return I
OJOS = ((909, 469), (1153, 456)); CUELLO = (926, 846)
def perro(tam, esc, x, y, t, cabeza=0., parp=0., capa='perro', giro=0., orejas=0., jad=1., sq=1.):
    """regresa RGBA premultiplicado de tamaño tam=(w,h); (x, y) = donde caen las patas (centro) en pixeles; esc = escala de la foto"""
    S = pq(capa); Wd, Hd = tam; yy, xx = np.mgrid[0:Hd, 0:Wd].astype(np.float32); ax, ay = 900., 2470.; c, n = np.cos(np.radians(-giro)), np.sin(np.radians(-giro)); u, v = (xx - x) / esc, (yy - y) / esc / sq; X = c * u - n * v + ax; Y = n * u + c * v + ay
    k = np.clip((Y - 690) / 190, 0, 1); k = 1 - k * k * (3 - 2 * k); an = np.radians(-cabeza) * k; dx, dy = X - CUELLO[0], Y - CUELLO[1]; X2 = CUELLO[0] + np.cos(an) * dx - np.sin(an) * dy; Y2 = CUELLO[1] + np.sin(an) * dx + np.cos(an) * dy
    o = np.clip((Y2 - 300) / 420, 0, 1) * k * np.clip((np.abs(X2 - 990) - 190) / 140, 0, 1); X2 = X2 + orejas * o; X2 = X2 + (X2 - 830) * .006 * jad * np.sin(2 * np.pi * 1.7 * t) * np.clip(1 - np.abs(Y - 1350) / 700, 0, 1)
    if parp > 0:
        for ex, ey in OJOS: d = np.clip(1.25 - np.hypot((X2 - ex) / 74, (Y2 - ey) / 56), 0, .4) / .4; Y2 = Y2 - 78 * parp * d
    I = cv2.remap(S, X2.astype(np.float32), Y2.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)); return I
def pega(B, I, m=1., luz=1.): a = I[..., 3:] * m; return B * (1 - a) + I[..., :3] * luz * m
PATAS = ((219, 2232, .8), (450, 2430, 1.), (813, 2206, .8), (1240, 2462, 1.))
def pisa(B, x, y, esc, m, k=.85, giro=0.):
    """sombra de contacto: una mancha apretada bajo cada pata y otra mas abierta"""
    c, n = np.cos(np.radians(giro)), np.sin(np.radians(giro)); S = np.zeros(B.shape[:2], np.float32); h, l = S.shape
    for a, b, f in PATAS:
        u, v = (a - 900) * esc, (b - 2470) * esc; px, py = x + c * u - n * v, y + n * u + c * v; r = int(420 * esc) + 4; x0, y0, x1, y1 = max(int(px) - r, 0), max(int(py) - r, 0), min(int(px) + r, l), min(int(py) + r, h)
        if x1 <= x0 or y1 <= y0: continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); g = lambda rx, ry, dx=0: np.exp(-(((xx - px - dx * esc) / (rx * esc)) ** 2 + ((yy - py) / (ry * esc)) ** 2) ** 1.3); q = np.maximum(f * g(125, 34), .62 * f * g(210, 62, 35)); S[y0:y1, x0:x1] = np.maximum(S[y0:y1, x0:x1], q)
    return B * (1 - (S * k * m)[..., None] * np.array([1., .98, .95], np.float32))
def parpadeo(t, T): return max([max(0., 1 - abs(t - a) / .075) for a in T] + [0.])
def manch(B, x, y, rx, ry, k, m=1.): d = np.exp(-(((Xg[:B.shape[0], :B.shape[1]] - x) / rx) ** 2 + ((Yg[:B.shape[0], :B.shape[1]] - y) / ry) ** 2)); return B * (1 - (k * d * m)[..., None])
# ---- letra
fu = functools.lru_cache(None)(lambda n, s: ImageFont.truetype(str(AQ / f'fuentes/{n}.ttf'), s))
TINTA = (10, 46, 38)
@functools.lru_cache(None)
def banda(tx, q, s=56):
    f = fu('Atkinson-Bold', s); a = f.getlength(tx); m = 20; I = Image.new('RGBA', (int(a) + 2 * m, int(s * 1.42))); d = ImageDraw.Draw(I); d.rectangle((0, 0, *I.size), fill=(8, 38, 32, 226)); d.text((m, s * 1.05), tx, font=f, fill=(255, 250, 236) if q == 'c' else (255, 214, 120), anchor='ls'); A = np.asarray(I).astype(np.float32) / 255; return A[..., 2::-1], A[..., 3:]
def sub(I, l, q, y=1400, s=56):
    """renglones pegados a la izquierda y abajo, como dialogo de libro"""
    h = int(s * 1.42)
    for i, tx in enumerate(l): C, A = banda(tx, q, s); y0 = y - (len(l) - i) * (h - 1); assert 70 + C.shape[1] <= 952, tx; I[y0:y0 + C.shape[0], 70:70 + C.shape[1]] = I[y0:y0 + C.shape[0], 70:70 + C.shape[1]] * (1 - A) + C * A
@functools.lru_cache(None)
def pintado(lineas, s, f='Atkinson-Bold', col=TINTA, al='l', inter=1.08):
    F_ = fu(f, s); L = [F_.getlength(x) for x in lineas]; ww, hh = int(max(L)) + 8, int(s * inter * len(lineas) + s * .35); I = Image.new('L', (ww, hh)); d = ImageDraw.Draw(I)
    for i, x in enumerate(lineas): d.text((4 if al == 'l' else ww / 2 - L[i] / 2, s * .92 + i * s * inter), x, font=F_, fill=255, anchor='ls')
    return np.asarray(I).astype(np.float32) / 255, np.array(col[::-1], np.float32) / 255
def rotula(I, lineas, s, x, y, k=1., **o):
    """pintura sobre la pared: deja ver un poco la sombra y el relieve de abajo"""
    A, c = pintado(lineas, s, **o); y, x = int(y), int(x); R_ = I[y:y + A.shape[0], x:x + A.shape[1]]; l = R_.mean(2, keepdims=True); a = (A * k * .94)[..., None]; I[y:y + A.shape[0], x:x + A.shape[1]] = R_ * (1 - a) + c * (.72 + .4 * l) * a
# ---- interfaz propia de la checada
def rr(d, c, r, f, **k): d.rounded_rectangle(c, r, fill=f, **k)
CW, CH = 1180, 1250
@functools.lru_cache(4)
def ui_lista():
    I = Image.new('RGB', (CW, CH + 420), (247, 245, 238)); d = ImageDraw.Draw(I); T = lambda x, y, t, s, c=TINTA, b='Bold': d.text((x, y), t, font=fu(f'Atkinson-{b}', s), fill=c, anchor='ls')
    T(92, 118, 'Visitas del jueves', 66); T(92, 180, '7 de enero', 46, (96, 116, 108), 'Regular')
    for i, h in enumerate(('8:15', '9:20', '10:42', '12:05', '13:30', '15:10', '16:25')):
        y = 226 + i * 158; rr(d, (82, y, 1120, y + 138), 18, (255, 255, 255), outline=(222, 226, 218), width=2); T(116, y + 90, h, 66); T(360, y + 86, f'Visita {i + 1}', 48, (60, 84, 76), 'Regular'); rr(d, (690, y + 38, 900, y + 100), 31, (214, 240, 224)); d.text((795, y + 84), 'Con foto', font=fu('Atkinson-Bold', 44), fill=(16, 104, 72), anchor='ms')
    return np.asarray(I)[..., ::-1].astype(np.float32) / 255
@functools.lru_cache(2)
def ui_detalle():
    I = Image.new('RGB', (CW, CH), (247, 245, 238)); d = ImageDraw.Draw(I); T = lambda x, y, t, s, c=TINTA, b='Bold': d.text((x, y), t, font=fu(f'Atkinson-{b}', s), fill=c, anchor='ls'); T(92, 118, 'Visita 3', 66); T(92, 180, 'jueves 7 de enero', 46, (96, 116, 108), 'Regular')
    T(88, 356, '10:42', 146); rr(d, (92, 396, 478, 470), 37, (214, 240, 224)); d.text((285, 450), 'En el domicilio', font=fu('Atkinson-Bold', 48), fill=(16, 104, 72), anchor='ms')
    M = Image.new('RGB', (386, 560), (233, 230, 219)); m = ImageDraw.Draw(M)  # mapa de una colonia inventada
    for p, a in (([(-20, 130), (420, 60)], 34), ([(-20, 360), (420, 300)], 34), ([(70, -20), (150, 600)], 34), ([(290, -20), (350, 600)], 26), ([(-20, 520), (420, 470)], 24)): m.line(p, fill=(255, 255, 255), width=a)
    m.polygon([(170, 390), (300, 374), (318, 462), (182, 486)], fill=(196, 222, 178)); [m.polygon(q, fill=(219, 214, 200)) for q in ([(118, 150), (190, 138), (205, 210), (128, 222)], [(210, 135), (276, 126), (288, 196), (222, 206)], [(136, 246), (208, 235), (216, 300), (145, 311)])]
    I.paste(M, (92, 500)); d.rounded_rectangle((90, 498, 480, 1062), 14, outline=(206, 210, 200), width=4); rr(d, (512, 226, 952, 815), 10, (210, 210, 204)); T(512, 872, 'Foto de la visita', 46, (60, 84, 76), 'Regular'); return np.asarray(I)[..., ::-1].astype(np.float32) / 255
FOTO = np.float32([[518, 232], [946, 232], [946, 803], [518, 803]]); PIN = (92 + 252, 500 + 232)
def persp(I, q, tam=(W, H)): h, a = I.shape[:2]; return cv2.warpPerspective(I, cv2.getPerspectiveTransform(np.float32([[0, 0], [a, 0], [a, h], [0, h]]), np.float32(q)), tam, flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT)
def flecha(I, x, y):
    P = np.array([(0, 0), (0, 58), (14, 46), (24, 68), (35, 63), (25, 42), (43, 42)], float) * 1.15 + [x, y]; cv2.fillPoly(I, [((P + [4, 6]) * 16).astype(np.int32)], (.55, .55, .55), cv2.LINE_AA, 4); cv2.fillPoly(I, [(P * 16).astype(np.int32)], (.07, .08, .06), cv2.LINE_AA, 4); cv2.polylines(I, [(P * 16).astype(np.int32)], True, (1, 1, 1), 3, cv2.LINE_AA, 4)
# ---- la foto de la checada (misma camara a dos resoluciones)
def con_perro_foto(B, esc, ox, oy, H_, t=0.):
    """pone al perro en el hueco; esc = pixeles de B por pixel de la toma F"""
    j = info('F'); a, b, c = [np.array(q) for q in j['hueco']]; px = np.linalg.norm(c - b) / .5 * esc; x = (a[0] * .36 + b[0] * .64 - ox) * esc; y = (a[1] * .36 + b[1] * .64 + 8 - oy) * esc; h, l = B.shape[:2]; g = -4.7
    I = chico('perro', px * .52 / 2540); return pega(pisa(manch2(B, x, y, px * .20, px * .05, .35, H_), x, y, px * .52 / 2540, H_, giro=g), perro_f(I, (l, h), px * .52 / 2540, x, y, giro=g, cabeza=-3), cv2.GaussianBlur(H_, (0, 0), .8)[..., None], np.array([1.0, .97, .95]) * .93)
def manch2(B, x, y, rx, ry, k, m): h, l = B.shape[:2]; yy, xx = np.mgrid[0:h, 0:l].astype(np.float32); return B * (1 - (k * np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2)) * m)[..., None])
@functools.lru_cache(6)
def chico(capa, esc):
    """foto prefiltrada: se achica con AREA a 1.6 veces la escala final para que no centellee"""
    S = pq(capa); k = min(1., esc * 1.6); return cv2.resize(S, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < .98 else S
def perro_f(S, tam, esc, x, y, **o):
    global pq; k = S.shape[1] / 1460.; viejo = cv2.remap
    def rm(_, X, Y, *a, **b): return viejo(S, (X + .5) * k - .5, (Y + .5) * k - .5, *a, **b)
    cv2.remap = rm
    try: return perro(tam, esc, x, y, o.pop('t', 0.), **o)
    finally: cv2.remap = viejo
@functools.lru_cache(1)
def fotoF(): B = brazo(placa('F', (1440, 1920)), 1.).copy(); B = con_perro_foto(B, 1., 0, 0, hueco('F', (1440, 1920))); return cv2.addWeighted(B, 1.25, cv2.GaussianBlur(B, (0, 0), 1.6), -.25, 0).clip(0, 1)
GX, GY = .22 * 1440, .16 * 1920
@functools.lru_cache(1)
def fotoG():
    I = brazo(placa('G', None), 1.8); k = I.shape[1] / (.78 * 1440) if not PR or (w / 'tomas/G.png').exists() else None
    if k is None: return fotoF(), 1., 0., 0.
    B = con_perro_foto(I.copy(), k, GX, GY, hueco('G', None)); return B, k, GX, GY
def ventana(cx, cy, ww):
    hh = ww * H / W; x0, y0 = cx - ww / 2, cy - hh / 2
    if x0 >= GX and y0 >= GY and x0 + ww <= 1440 and y0 + hh <= 1536: B, k, ox, oy = fotoG()
    else: B, k, ox, oy = fotoF(), 1., 0., 0.
    z = W / (ww * k); return cv2.warpAffine(B, np.float32([[z, 0, -(x0 - ox) * k * z], [0, z, -(y0 - oy) * k * z]]), (W, H), flags=cv2.INTER_CUBIC if z > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
# ---- la rama que tapa el letrero: se mece desde donde nace; la punta llega tarde
@functools.lru_cache(1)
def rama_():
    I = cv2.imread(str(w / 'tomas/Hr.png'), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; C = grado(I[..., :3].copy()); return np.dstack([C * I[..., 3:], I[..., 3]]), cv2.GaussianBlur(I[..., 3], (0, 0), 4)
def giro_rama(t):
    t = np.asarray(t, np.float32); k = np.clip((t - .02) / .62, 0, 1); k = k * k * (3 - 2 * k); d = np.maximum(t - .60, 0); return 50 * k + 9 * np.exp(-d / .38) * np.sin(7.5 * d) + (1.3 + 1.2 * k) * np.sin(5.3 * t) + .8 * np.sin(11 * t + 1)
def toma_h(t):
    B = placa('Hm').copy(); L, S = rama_(); px, py = info('H')['pivote']; e = L.shape[1] / 1728.; f = giro_rama(t - np.arange(0, 2400, 4) * .00013)
    def capa(dx, dy, src, extra=0.):
        X, Y = Xg - dx - px, Yg - dy - py; rr_ = np.hypot(X, Y); a = np.radians(np.interp(rr_, np.arange(0, 2400, 4), f).astype(np.float32) + .9 * np.sin(6.5 * t + Xg * .013 + Yg * .009)); c, n = np.cos(a), np.sin(a); x = c * X - n * Y + px; y = n * X + c * Y + py
        return cv2.remap(src, ((x + 324) * e).astype(np.float32), ((y + 576) * e).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    so = capa(135, 205, S); l = B.mean(2); so = so * np.clip((l - .30) / .35, 0, 1); B = B * (1 - so[..., None] * np.array([.38, .50, .45], np.float32)); I = capa(0, 0, L); return B * (1 - I[..., 3:]) + I[..., :3]
# ---- petalos que lleva el aire
PE = np.random.default_rng(12).uniform(0, 1, (9, 6))
def hoja(I, x, y, r, g, vx, vy, comba, col):
    """petalo de bugambilia: hoja con punta, combada, que gira en el aire; cada mitad agarra distinta luz"""
    s = np.linspace(0, 1, 13); an = .62 * np.sin(np.pi * s ** .75) ** .8; R0 = int(r * 1.6) + 3; x0, y0 = int(x) - R0, int(y) - R0
    if x0 < 0 or y0 < 0 or x0 + 2 * R0 > W or y0 + 2 * R0 > H: return
    ca, sa, cb, sb, cg, sg = np.cos(vx), np.sin(vx), np.cos(vy) * .55, np.sin(vy) * .55, np.cos(g), np.sin(g); cb = np.sqrt(1 - sb * sb); A = np.zeros((8 * R0, 8 * R0), np.uint8); C = np.zeros((8 * R0, 8 * R0, 3), np.float32)
    def pr(v): X = 2 * s - 1; Y = v * an; Z = comba * (X * X - .4) + .55 * np.abs(Y); Y, Z = Y * ca - Z * sa, Y * sa + Z * ca; X, Z = X * cb + Z * sb, -X * sb + Z * cb; return np.stack([X * cg - Y * sg, X * sg + Y * cg], 1) * r * 4 + [(x - x0) * 4, (y - y0) * 4]
    M = pr(0.)
    for v in (-1., 1.):
        P = np.vstack([M, pr(v * .55)[::-1]]).astype(np.int32); Q = np.vstack([pr(v * .55), pr(v)[::-1]]).astype(np.int32); l = np.clip(.88 + .30 * np.sin(vx + v * .75), .55, 1.2)
        for p, f in ((P, .92), (Q, 1.06)): cv2.fillPoly(A, [p], 255); cv2.polylines(A, [p], True, 255, 3); cv2.fillPoly(C, [p], tuple(float(q) for q in col * l * f)); cv2.polylines(C, [p], True, tuple(float(q) for q in col * l * f), 3)
    a = A.astype(np.float32) / 255; C = cv2.resize(C * a[..., None], (2 * R0, 2 * R0), interpolation=cv2.INTER_AREA); a = cv2.resize(a, (2 * R0, 2 * R0), interpolation=cv2.INTER_AREA)[..., None]; T = I[y0:y0 + 2 * R0, x0:x0 + 2 * R0]; T[:] = T * (1 - a) + C
def petalos(I, t, n=6, esc=1.):
    for a, b, c, d, e, f in PE[:n]:
        u = (t * (.13 + .07 * a) + b) % 1.25 - .12; x = (1.05 - .55 * u + .10 * np.sin(5 * u + 6 * c)) * W - 260 * d; y = (u * 1.05) * H * .9 + 120 * e; g = 4 * t * (e - .5) + 6 * f; r = (11 + 9 * c) * esc; hoja(I, x, y, r * 1.1, g, 2.6 * t * (.6 + d) + 6 * e, 1.7 * t * (.5 + a) + 6 * b, .35 + .5 * f, np.array([.50 + .1 * a, .13, .96 + .1 * c]))
# ---- subtitulos: (renglones, quien, entra, sale)
p_ = lambda k, i: pal(k, i) - .05
TX = [(['—Oye, el cliente dice…'], 'c', -1, p_('c1', 4)), (['que esperó tres horas'], 'c', p_('c1', 4), p_('c1', 8)), (['y que nadie llegó.'], 'c', p_('c1', 8), F['t1']['t'] - .02), (['—¿Cómo que nadie?'], 't', p_('t1', 0), p_('t1', 3)), (['—¿Cómo que nadie?', 'Sí llegué.'], 't', p_('t1', 3), E['corteB']), (['A las diez cuarenta y dos.'], 't', E['corteB'], F['c2']['t'] - .03), (['—Pues dice', 'que nunca tocaste.'], 'c', p_('c2', 0), F['t2']['t'] - .10),
      (['—¡Cuatro veces', 'toqué el timbre!'], 't', p_('t2', 0), E['corteD'] - .25), (['Hasta me ladró un perro.'], 't', p_('t3', 0), F['c3']['t'] - .05), (['—¿Perro? ¿Cuál perro?'], 'c', p_('c3', 0), F['t4']['t'] - .05), (['—Uno café.'], 't', p_('t4', 0), p_('t4', 2)), (['—Uno café.', 'Con suéter.'], 't', p_('t4', 2), F['c4']['t'] - .25),
      (['—¿Con… suéter?'], 'c', p_('c4', 0), F['t5']['t'] - .05), (['—Sí. Rojo.'], 't', p_('t5', 0), E['corteE']), (['—A ver, déjame', 'abrir tu checada.'], 'c', p_('c5', 0), F['c6']['t'] - .15), (['Diez cuarenta y dos…'], 'c', p_('c6', 0), p_('c6', 4)), (['sí es el domicilio…'], 'c', p_('c6', 4), p_('c6', 8)), (['y en la foto…'], 'c', p_('c6', 8), F['c7']['t'] - .05),
      (['¡Ay, sí trae suéter!'], 'c', p_('c7', 0), E['risaf']), (['Oye, ¿y ese letrero?'], 'c', p_('c8', 0), p_('c8', 4)), (['El de atrás de la planta.'], 'c', p_('c8', 4), F['t6']['t'] - .05), (['—¿Cuál letrero?'], 't', p_('t6', 0), fin('t6') + .35), (['—«No sirve el timbre».'], 'c', p_('c9', 0), E['corteI'])]
BO = [E['b1'], E['b2'], E['b3'], E['b4']]
@functools.lru_cache(1)
def sombreada(): return placa('As') * .35 + placa('A') * np.array([.54, .50, .46], np.float32) * .65  # rebote del piso: sin esto la sombra sale azul marino
@functools.lru_cache(5)
def guante_liso(n):
    """el tejido del guante hacia anillos (curvas de nivel): se alisa sin tocar orillas y se le pone punto fino"""
    I = placa(n) ** 1.22; L = I
    for _ in range(3): L = cv2.bilateralFilter(L, 0, .075, 9)
    m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [np.int32([(560, 860), (800, 850), (1080, 960), (1080, 1560), (800, 1440), (730, 1330), (740, 1180), (590, 1000)])], 1.); m = cv2.GaussianBlur(m, (0, 0), 8) * np.clip((I.min(2) - .42) / .12, 0, 1); m = cv2.GaussianBlur(m, (0, 0), 1.5)
    r = np.random.default_rng(4).normal(0, 1, (H, W)).astype(np.float32); r = cv2.GaussianBlur(r, (0, 0), 1.3) - cv2.GaussianBlur(r, (0, 0), 3.2); r /= r.std(); return I * (1 - m[..., None]) + (L * (1 + .012 * r[..., None])) * m[..., None]
def dedo(e): return guante_liso(f'C{2 + int(round(4 * e))}')  # posturas renderizadas; un fundido dejaria el dedo transparente
def brazo(I, k):  # el hombro va pegado a la lente: fuera de foco y un poco mas oscuro
    m = ((I[..., 0] - I[..., 2] > .10) & (I[..., 0] > I[..., 1] * 1.12)).astype(np.uint8); h, w_ = m.shape; m[:int(h * .5)] = 0; m[:, int(w_ * .42):] = 0
    n, L, S, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)))
    if n < 2: return I
    m = (L == 1 + np.argmax(S[1:, 4])).astype(np.float32); m = cv2.dilate(m, np.ones((5, 5))); s_ = 7 * k; b = cv2.GaussianBlur(I * m[..., None], (0, 0), s_) / (cv2.GaussianBlur(m, (0, 0), s_)[..., None] + 1e-3); a = cv2.GaussianBlur(m, (0, 0), s_ * .8)[..., None]; return I * (1 - a) + b * .84 * a
def estado_dedo(t):
    e = 0.
    for i, b in enumerate(BO):
        ap = .44 if i == 3 else .13
        if t >= b - .08: e = s01(t, b - .08, b + .005) - s01(t, b + ap - .02, b + ap + .10)
    return e
def cuadro(t):
    if t < E['corteB']:
        so = placa('A'); sm = sombreada(); I = so
        if t > E['llega'] - .6: M = sombra(t - E['llega'] + .55)[..., None] * .96; I = so * (1 - M) + sm * M
        I = viento(I, 'A', t, 6.); I, _ = encuadra(I, 1.015 + .075 * s01(t, -.6, E['corteB'] + .8), 540, 900, 540, 900); petalos(I, t + 2.)
        k = 1 - s01(t, F['t1']['t'] - .02, F['t1']['t'] + .22)
        if k > 0: rotula(I, ('Esperó 3 horas.', 'Nadie llegó.'), 84, 72, 286, k, inter=1.0)
    elif t < E['corteC']:
        q = np.float32(info('B')['cel']); B = placa('B').copy(); a, h = 420, 890; U = np.zeros((h, a, 3), np.float32); reg = E['corteB'] + .55; I2 = Image.new('RGB', (a, h), (247, 245, 238)); d = ImageDraw.Draw(I2); d.text((a / 2, 250), '10:42', font=fu('Atkinson-Bold', 142), fill=TINTA, anchor='ms'); d.text((a / 2, 320), 'jueves 7', font=fu('Atkinson-Regular', 56), fill=(96, 116, 108), anchor='ms')
        k = t >= reg; ap = lin(t, reg - .10, reg); rr(d, (34 + 6 * ap, 640 + 4 * ap, a - 34 - 6 * ap, 780 - 4 * ap), 34, (20, 122, 84) if not k else (214, 240, 224)); d.text((a / 2, 730), 'Checar' if not k else 'Listo', font=fu('Atkinson-Bold', 66), fill=(255, 255, 255) if not k else (16, 104, 72), anchor='ms')
        cx, cy = a / 2, 480; r = 66 * (1 if not k else 1 + .16 * np.exp(-(t - reg) / .08)); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(225, 226, 218) if not k else (26, 150, 104))
        if k: v = lin(t, reg + .02, reg + .20); P = [(cx - 30, cy + 2), (cx - 8, cy + 25), (cx + 34, cy - 24)]; d.line(P[:2] if v < .4 else P[:2] + [tuple(np.array(P[1]) + (np.array(P[2]) - P[1]) * (v - .4) / .6)], fill=(255, 255, 255), width=14, joint='curve')
        else: d.ellipse((cx - 16, cy - 28, cx + 16, cy + 4), fill=(20, 122, 84)); d.polygon([(cx - 14, cy - 4), (cx + 14, cy - 4), (cx, cy + 32)], fill=(20, 122, 84))
        U = np.asarray(I2)[..., ::-1].astype(np.float32) / 255; m = persp(np.ones((h, a, 1), np.float32), q); m = m[..., None] if m.ndim == 2 else m; L = persp(U, q); B = B * (1 - m) + L * .93 + m * (.045 * (1 - Yg / H))[..., None]; c = q.mean(0); s = np.sin; z = 1.30 + .16 * s01(t, E['corteB'] - .3, E['corteC'] + .5)
        ax, ay = c[0], c[1] + 60; qx = np.clip(540, W - (W - ax) * z + 14, ax * z - 14); qy = np.clip(880, H - (H - ay) * z + 14, ay * z - 14); I, _ = encuadra(B, z, ax + 4 * s(2.1 * t), ay + 5 * s(1.7 * t + 1), qx, qy, .35 * s(1.3 * t))
    elif t < E['corteD']:
        e = estado_dedo(t); B = dedo(round(e, 2)); z = 1.02 + .10 * s01(t, BO[3] + .1, E['corteD'] + .3); g = sum(np.exp(-((t - x) / .035) ** 2) for x in BO); I, _ = encuadra(B, z, 500, 900, 500 + 1.5 * g, 900 + 3 * g)
    elif t < E['corteE']:
        B = placa('D'); Hm = hueco('D'); j = info('D'); f_ = j['cam']['f']; y0 = j['suelo'][0][1]; px = f_ / 1.52; esc = px * .64 / 2540; x0 = 500; u = t - E['corteD']; L = t - E['ladra']; L2 = t - E['ladra2']; la = sum(np.exp(-max(q, 0) / .13) * s01(q, -.05, .02) for q in (L, L2) if q > -.05)
        B = pisa(manch(B, x0, y0 + 4, px * .20, px * .028, .35, Hm), x0, y0 + 6, esc, Hm, .92); pata = 10 * max(0, np.sin(2 * np.pi * 2.6 * (t - fin('t4')))) if fin('t4') + .1 < t < fin('t4') + .9 else 0
        I0 = perro_f(chico('perro', esc), (W, H), esc, x0, y0 + 6 - pata, t=t); som = np.clip((Yg - (y0 - px * .17)) / (px * .17), 0, 1); luz = (.68 + .28 * som)[..., None] * np.array([.90, .97, 1.02])
        B = pega(B, I0, Hm[..., None], luz)
        baja = s01(u, -.06, .16) * .66 + .34 * s01(t, F['c3']['t'] - .15, F['c3']['t'] + .35) - .32 * s01(t, F['t5']['t'] - .1, F['t5']['t'] + .4); olf = np.sin(2 * np.pi * 3.7 * t) * (6 if L > .8 else 2); men = y0 - px * (.185 - .118 * baja) + olf - 26 * la  # menton sobre el piso
        gi = -5 + 9 * s01(t, F['c4']['t'] - .3, F['c4']['t'] + .1) - 3 * la; es = esc * .90; I1 = perro_f(chico('cabeza', es), (W, H), es, x0 + 30, men + (2470 - 800) * es, giro=0, cabeza=gi, orejas=16 * np.sin(2 * np.pi * 1.9 * t) + 40 * la, parp=parpadeo(t, (F['t4']['t'] + .5, F['c4']['t'] + .35, F['t5']['t'] + .55)))
        so = cv2.GaussianBlur(np.roll(I1[..., 3], (26, -10), (0, 1)), (0, 0), 16) * Hm; B = B * (1 - .64 * so[..., None] * (Yg < y0 + 6)[..., None]); B = pega(B, I1, Hm[..., None], luz * 1.14); ym = y0 - px * .085
        if t < F['c3']['t'] - .06: z, xm, yq = 1.22 + .05 * lin(t, E['corteD'], F['c3']['t']), 540, 990
        elif t < fin('t4') + .30: z, xm, yq = 1.62 + .05 * lin(t, F['c3']['t'], fin('t4')), 560, 940
        elif t < F['t5']['t'] - .06: z, xm, yq = 2.15 + .12 * lin(t, fin('t4'), F['t5']['t']), 585, 960
        else: z, xm, yq = 1.36, 540, 960
        I, _ = encuadra(B, z, xm, ym, float(np.clip(540, W - (W - xm) * z + 6, xm * z - 6)), max(yq, H - (H - ym) * z + 6))
        if la > .05: I, _ = encuadra(I, 1.004, 540, 960, 540 + 4 * la * np.sin(60 * t), 960 + 5 * la * np.cos(47 * t))
    elif t < E['f_foto']:
        q = np.float32(info('E')['pantalla']); C = t - E['corteE']
        if t < E['detalle']:
            sc = 150 * s01(C, .26, .72); U = ui_lista()[int(sc):int(sc) + CH].copy(); yf = 226 + 2 * 158 - int(sc); k = s01(t, E['clic'] - .45, E['clic'] - .30) * (1 + .9 * s01(t, E['clic'], E['clic'] + .04)); R_ = U[yf + 3:yf + 135, 85:1117]; R_ -= np.array([.10, .02, .12], np.float32) * k * .8; x = 980 - 560 * s01(C, .75, E['clic'] - E['corteE'] - .18); y = 760 - (760 - yf - 84) * s01(C, .75, E['clic'] - E['corteE'] - .18); flecha(U, x, y)
        else:
            U = ui_detalle().copy(); v = t - E['detalle']; r = 1. + .35 * np.exp(-v / .10) * np.cos(14 * v); px, py = PIN; ha = s01(t, pal('c6', 4) - .1, pal('c6', 4) + .2); on = (t - pal('c6', 4)) % .9 / .9 if t > pal('c6', 4) else 0
            O = U.copy(); cv2.circle(O, (px, py), int(56 + 40 * on * ha), (.45, .72, .30), -1, cv2.LINE_AA); U = U * .62 + O * .38; cv2.fillPoly(U, [np.int32([(px - 27 * r, py - 48 * r), (px + 27 * r, py - 48 * r), (px, py)])], (.33, .48, .08), cv2.LINE_AA); cv2.circle(U, (px, int(py - 58 * r)), int(30 * r), (.33, .48, .08), -1, cv2.LINE_AA); cv2.circle(U, (px, int(py - 58 * r)), int(12 * r), (1, 1, 1), -1, cv2.LINE_AA)
            h1 = s01(t, F['c6']['t'] - .08, F['c6']['t'] + .15) * (1 - s01(t, pal('c6', 4) - .1, pal('c6', 4) + .1))
            if h1 > 0: O = U.copy(); cv2.rectangle(O, (80, 226), (480, 378), (.35, .85, 1.), -1); U = np.minimum(U, O * h1 + (1 - h1))
            flecha(U, 420 + 280 * s01(t, pal('c6', 5), E['zoom']), 700 - 190 * s01(t, pal('c6', 5), E['zoom']))
        B = placa('E'); m = persp(np.ones((CH, CW, 3), np.float32), q); B = B * (1 - m) + persp(U, q) * .96 + B * m * .5; HM = cv2.getPerspectiveTransform(np.float32([[0, 0], [CW, 0], [CW, CH], [0, CH]]), q); fo = cv2.perspectiveTransform(FOTO[None], HM)[0]
        u = s01(t, E['zoom'], E['f_foto']); V0 = np.float32([[0, 0], [W, 0], [W, H], [0, H]]); ww = VF[2]; hh = ww * H / W; z1 = 1440 / ww * W; x0 = -(VF[0] - ww / 2) / ww * W; y0 = -(VF[1] - hh / 2) / hh * H; meta = np.float32([[x0, y0], [x0 + z1, y0], [x0 + z1, y0 + 1920 / hh * H], [x0, y0 + 1920 / hh * H]])
        a0 = np.linalg.norm(fo[1] - fo[0]); k = np.exp(np.log(z1 / a0) * u); kk = (k - 1) / (z1 / a0 - 1) if z1 != a0 else u; fin_ = np.float32([fo[i] * (1 - kk) + meta[i] * kk for i in range(4)]) if u > 0 else fo; ki = 1.0 + .03 * lin(t, E['corteE'], E['zoom'])
        TH = cv2.getPerspectiveTransform(np.float32(fo), fin_); I = cv2.warpPerspective(B, TH, (W, H), flags=cv2.INTER_LINEAR) if u > 0 else B
        if t >= E['detalle']: Fq = fotoF(); T2 = cv2.getPerspectiveTransform(np.float32([[0, 0], [1440, 0], [1440, 1920], [0, 1920]]), fin_); s_ = np.linalg.norm(fin_[1] - fin_[0]) / 1440; Fq2 = cv2.resize(Fq, None, fx=max(s_, .3), fy=max(s_, .3), interpolation=cv2.INTER_AREA) if s_ < .7 else Fq; mm = persp(np.ones((960, 720, 3), np.float32), fin_); I = I * (1 - mm) + persp(Fq2, fin_) * mm
        if u == 0: I, _ = encuadra(I, ki, 520, 700, 520, 700)
    elif t < E['corteH']:
        a = s01(t, F['c7']['t'] - .35, F['c7']['t'] + .55); b = s01(t, E['viaje'], E['viaje'] + 1.55); P0, P1, P2 = VF, VP, VL; v = [P0[i] * (1 - a) + P1[i] * a for i in range(3)]; v = [v[i] * (1 - b) + P2[i] * b for i in range(3)]; v[2] *= 1 + .10 * np.sin(np.pi * b) - .24 * s01(t, F['c7']['t'] + .3, E['viaje'] + .2) * (1 - b); v[2] = min(v[2], 1536 * W / H - 2); I = ventana(*v); aire = s01(t, E['viaje'] + .95, E['viaje'] + 1.6)
        if aire > 0: I = viento(I, None, t, 8. * aire)
    elif t < E['corteI']:
        I, _ = encuadra(toma_h(t - E['abre']), 1.0 + .07 * s01(t, E['abre'] + .6, E['corteI'] + .3), *LET, *LET)
    else:
        B = placa('I'); Hm = hueco('I'); j = info('I'); px = j['cam']['f'] / 3.5; esc = px * .62 / 2540; (xa, ya), (xb, yb) = j['hueco'][:2]; v = t - E['asoma']; en = 1 - (1 - lin(v, 0, .42)) ** 3; La = t - E['ladra3']; la = np.exp(-max(La, 0) / .12) * s01(La, -.05, .02); x = (xa + xb) / 2 + 24 + (1 - en) * 330; y = ya + 10 - 16 * abs(np.sin(np.pi * lin(v, 0, .42) * 2)) * (1 - lin(v, .3, .42)) - 9 * la
        B = pisa(manch(B, x, ya + 6, px * .17, px * .030, .35, Hm), x, ya + 10, esc, Hm); ca = 10 * s01(v, 1.25, 1.55) - 6 * la - 4 * np.sin(np.pi * lin(v, .1, .6)); I0 = perro_f(chico('perro', esc), (W, H), esc, x, y, t=t, cabeza=ca, orejas=70 * np.exp(-max(v - .3, 0) / .22) * np.sin(13 * v) + 45 * la + 6 * np.sin(3 * t), parp=parpadeo(v, (.62, 2.1, 2.24)))
        B = pega(B, I0, Hm[..., None], np.array([1.0, .97, .95]) * .96); I = B.astype(np.float32).copy()
        rotula(I, ('Los dos decían', 'la verdad.'), 72, 70, YT, s01(t, E['titulo'], E['titulo'] + .25))
        k = s01(t, E['logo'], E['logo'] + .22)
        if k > 0:
            L = cv2.imread(str(R / 'marca/logo-checkonoff.png'), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; y, x = YT + 200, 160
            if k < 1: L = L.copy(); L[..., 3] *= k; y += int(round(14 * (1 - k)))
            R_ = I[y:y + L.shape[0], x:x + L.shape[1]]; I[y:y + L.shape[0], x:x + L.shape[1]] = R_ * (1 - L[..., 3:]) + L[..., :3] * L[..., 3:]; rotula(I, ('hora, lugar y foto',), 50, 112, YT + 508, k)
        petalos(I, t, 4)
    I = np.clip(I, 0, 1).astype(np.float32)
    for l, q, a, b in TX:
        if a <= t < b: sub(I, l, q)
    r = np.random.default_rng(int(round(t * FPS)) + 77); I += r.normal(0, .006, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1); return (np.clip(I, 0, 1) * 255 + .5).astype(np.uint8)
E['f_foto'] = E['zoom'] + .80; VF = (690., 1010., 1010.); VP = (628., 1162., 400.); VL = (1236., 668., 400.); YT = 560; LET = (530, 880)
def tanda(a):
    i0, i1, p = a; ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-', '-c:v', 'libx264', '-threads', '1', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-bf', '0', str(p)], stdin=subprocess.PIPE)
    for i in range(i0, i1): ff.stdin.write(cuadro(i / FPS).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; print(i1, flush=True); return p
def chica(t):
    I = cuadro(t)
    if os.environ.get('GRANDE'): cv2.imwrite(str(w / f'c_{t:05.2f}.jpg'), I, [1, 92])
    return cv2.resize(I, (270, 480), interpolation=cv2.INTER_AREA)
if __name__ == '__main__':
    pr = [float(x) for x in sys.argv[2:]]; N = int(round(E['dur'] * FPS))
    if pr:
        with mp.Pool(2) as po: L = po.map(chica, pr, 1)
        while len(L) % 7: L.append(np.zeros_like(L[0]))
        cv2.imwrite(str(w / 'hoja.jpg'), np.vstack([np.hstack(L[i:i + 7]) for i in range(0, len(L), 7)]), [1, 90]); sys.exit()
    P = 60; T = [(i, min(i + P, N), w / f'p{i:05d}.mp4') for i in range(0, N, P)]
    with mp.Pool(2, maxtasksperchild=3) as po: L = po.map(tanda, T, 1)
    (w / 'l.txt').write_text(''.join(f"file '{p}'\n" for p in L)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(w / 'l.txt'), '-i', str(w / 'mezcla.wav'), '-c:v', 'libx264', '-threads', '2', '-profile:v', 'high', '-crf', '18', '-maxrate', '11M', '-bufsize', '16M', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-t', str(E['dur']), str(w / 'reel.mp4')], check=True); [p.unlink() for p in L]; print('ok', N / FPS)
