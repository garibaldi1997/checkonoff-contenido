"""python reel.py <trabajo> [t1 t2 ...]   <trabajo> trae tiempos.json, mezcla.wav y placas/. Con tiempos saca hoja.jpg; sin ellos, reel.mp4.
python reel.py <trabajo> pasos  -> pasos.json para sonido.py
FOTO REAL: si un dia hay foto o video con licencia de la entrada, se cambia el resultado de vidrio.escena() en cuadro() por ese cuadro (en luz lineal, 1080x1920)."""
import json, os, pathlib, subprocess, sys, shutil, multiprocessing as mp, numpy as np, cv2
cv2.setNumThreads(1)
from PIL import Image, ImageDraw, ImageFont
AQ = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
from reparto import *; from vidrio import *
FPS = 30; T = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None; J = json.load(open(T / 'tiempos.json')); E, FR = J['ev'], J['frases']; CAMS = json.load(open(AQ / 'camaras.json'))
s01 = lambda t, a, b: float(suave(t, a, b))
# ---------- placas
_pl = {}
def placa(n):
    if n == 'C2':  # C con el letrero ya volteado
        if n not in _pl: q = placa('C_180'); P = placa('C').copy(); y0, x0 = 2112 - round(.765 * 2112), round(.26 * 1188); P[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = q; _pl[n] = P
        return _pl[n]
    if n not in _pl: I = cv2.imread(str(T / f'placas/{n}.png'), cv2.IMREAD_UNCHANGED)[..., :3][..., ::-1].astype(np.float32) / 65535; _pl[n] = I ** 2.2
    return _pl[n]
_mk = {}
def mascara(n, I, c):
    if n not in _mk:
        l = (I ** (1 / 2.2)).mean(-1); m = np.clip((l - .42) / .26, 0, 1); s = 1080 / c['W']; e = c.get('E', 1.35); y = np.arange(2112); Y = e + (c['yh'] - 960 - (y - 1056)) / s; m[(Y > 2.235) | (Y < .075)] = 0; _mk[n] = m
    return _mk[n]
def arma(toma, t, z, dx, dy, gente, luz=1., pl=None, letrero=None, **k):
    c = CAMS[toma]; cam = Cam(c['W'] / z, 0, 960 + (c['yh'] - 960) * z + dy, c.get('E', 1.35), c['D']); cam.cx = c['cx'] - dx / cam.s
    V, som = escena(cam, gente, t, luz=luz, **k); P = placa(pl or toma)
    if letrero is not None and letrero > 0: P = P.copy(); q = letrero_en(letrero); y0 = 2112 - round(.75 * 2112); x0 = round(.26 * 1188); P[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = q
    M = np.float32([[z, 0, 540 - 594 * z + dx], [0, z, 960 - 1056 * z + dy]]); B = cv2.warpAffine(P, M, (W, H), flags=cv2.INTER_LINEAR if z < 1.3 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); m = cv2.warpAffine(mascara(toma, P if pl is None else placa(pl), c), M, (W, H), flags=cv2.INTER_LINEAR)
    # piso: brillo de lo que pasa en el vidrio + sombras largas de la gente
    yl = int(cam.yh + cam.E * cam.s); L = V @ np.float32([.3, .55, .15])
    if yl < H - 4:
        n = H - yl; a = L[max(yl - n, 0):yl][::-1]; a = cv2.resize(a, (W // 8, max(n // 8, 1)), interpolation=cv2.INTER_AREA); a = cv2.resize(cv2.GaussianBlur(a, (0, 0), 2.2, sigmaY=5, borderType=cv2.BORDER_REPLICATE), (W, n)); g = np.clip(a / .62, .25, 1.7); d = np.linspace(0, 1, n)[:, None] ** .5; B[yl:] *= ((.35 + .65 * g) * (1 - .50 * som[yl:] * (1 - .35 * d)))[..., None]
    B *= (.45 + .55 * luz) if toma != 'D' else 1; V = V * (1 - .0 * m[..., None]); O = B * (1 - m[..., None]) + V * m[..., None]
    b = cv2.resize(np.clip(V * m[..., None] - .35, 0, None), (W // 8, H // 8), interpolation=cv2.INTER_AREA); O += cv2.resize(cv2.GaussianBlur(b, (0, 0), 9), (W, H)) * .16
    return O, cam
GI = [0, 14, 34, 58, 86, 112, 136, 158, 180]
def letrero_en(g):
    """0..158 gira la tarjeta (Blender); de 158 a 180 resbala y se esconde tras el letrero"""
    if g < 147: i = int(np.argmin([abs(g - x) for x in GI])); return placa(f'D_{min(GI[i], 158):03d}')
    a, b = placa('D_158'), placa('D_180'); p = float(np.clip((g - 147) / 33, 0, 1)) ** 1.5; m = (np.abs(a - b).max(-1) > .02).astype(np.float32); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15))); m = cv2.GaussianBlur(m, (0, 0), .8); f = np.where(m.sum(1) > 60)[0]; h = f.max() + 1; d = int(p * (h - f.min() + 2)); o = b.copy()
    if d < h: q = m[:h - d, :, None]; o[d:h] = b[d:h] * (1 - q) + a[:h - d] * q
    return o
# ---------- letras
def fu(n, s): return ImageFont.truetype({'m': str(AQ / 'fuentes/Marcellus.ttf'), 'j': '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf', 'b': str(AQ / 'fuentes/BarlowCondensed-600.ttf'), 'jb': '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf'}[n], s)
CREMA, OCRE = (250, 243, 224), (231, 178, 84)
class Letras:
    def __init__(s): s.L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); s.S = Image.new('L', (W, H), 0); s.d, s.ds = ImageDraw.Draw(s.L), ImageDraw.Draw(s.S)
    def t(s, x, y, tx, f, c=CREMA, a=1., sombra=1., anc='ls'):
        if a <= 0: return
        s.d.text((x, y), tx, font=f, fill=(*c, int(255 * a)), anchor=anc)
        if sombra: s.ds.text((x, y + 2), tx, font=f, fill=int(255 * a * sombra), anchor=anc)
    def sobre(s, O):
        l = np.asarray(s.L).astype(np.float32) / 255; b = cv2.GaussianBlur(np.asarray(s.S).astype(np.float32) / 255, (0, 0), 14) ; b = np.clip(b * 1.7, 0, 1)[..., None] * .55; O = O * (1 - b); a = l[..., 3:]; return O * (1 - a) + l[..., :3] * a
SUB = dict(entra=['Entra el primero.'], camina=['Camina sin prisa.'], saluda=['Saluda.'], nadie=['Nadie le dice nada.'], demas=['Los demás toman nota.'], dia2=['Al día siguiente,', 'ya son cuatro.'], cafe=['Uno trae café.'], veinte=['Una semana después, los veinte', 'llegan a las siete diez.'], punt=['Muy puntuales.'], diez=['Diez minutos, veinte personas.'], dias=['En veinte días de trabajo:', 'sesenta y seis horas.'], jefe=['El jefe las busca en la nómina.'], ahi=['Ahí no sale nada.'], asi=['Y así, sin que nadie lo decidiera,', 'las siete diez se volvieron las siete.'])
ORD = list(FR)
def subtitulo(l, t):
    for i, k in enumerate(ORD):
        if k not in SUB: continue
        a = FR[k]['t'] - .06; b = min(FR[k]['t'] + FR[k]['d'] + .42, FR[ORD[i + 1]]['t'] - .10) if i + 1 < len(ORD) else E['fin'] + .02
        c = [x[1] for x in TOMAS if x[1] > FR[k]['t'] + FR[k]['d'] - .04]; b = min(b, c[0]) if c else b  # no se queda encimado en la toma que sigue
        if a <= t < b:
            q = min(1, (t - a) / .13) * min(1, (b - t) / .1); n = len(SUB[k]); f = fu('m', 56)
            for j, r in enumerate(SUB[k]):
                r2 = q if j == 0 else q * s01(t, tj(k, r) - .08, tj(k, r) + .08); l.t(78, 1392 - (n - 1 - j) * 72, r, f, a=r2)
def tj(k, r):
    p = r.split()[0].strip(',.:').lower(); v = [x[1] for x in FR[k]['w'] if x[0].lower() == p]; return v[-1] if k in ('veinte',) or p == 'las' and k == 'asi' and False else (v[0] if v else FR[k]['t'])
# ---------- reparto por toma (se arma una vez por proceso)
G_ = {}
def cap_saludo(t0): 
    w = lambda t: s01(t, t0, t0 + .32) * (1 - s01(t, t0 + 1.15, t0 + 1.6)); o = lambda t: .42 * np.sin(2 * np.pi * 2.3 * (t - t0))
    return [brazo('L', (.62, .05, .30), lambda t: (.18 + o(t), .95, .18), w, giro=-.2), mirada(lambda t: 38 * s01(t, t0 - .1, t0 + .3) * (1 - s01(t, t0 + 1.2, t0 + 1.7)))]
def monta():
    if G_: return
    g = G_
    # A1: el primero viene de la puerta hacia el vidrio; dos ya estan
    g['A'] = [(camina(0, .74, -2.45, -103, fase=6, vel=.76), 0.), (parado(2, -1.03, -.42, -12, '77_02', capas=[mirada(lambda t: -10 + 14 * s01(t, .5, 1.2))]), 0.), (parado(3, -.42, -.95, 8, '139_02', fase=20, capas=[mirada(lambda t: -22 * s01(t, .7, 1.4))]), 0.)]
    g['B'] = [(camina(0, .74, -.30, 180, fase=10, vel=.86), -E['B']), (parado(3, -.46, -1.5, 20, '77_02', fase=40), 0.)]
    g['C'] = [(camina(0, .70, -.36, 180, fase=3, vel=.62, capas=cap_saludo(E['saludo'] - E['C'])), -E['C']), (parado(2, -.62, -1.7, 0, '77_02', fase=30), 0.)]
    tv = E['voltean'] - E['D']; k = lambda a, b, c, d=0.: mirada(lambda t: a * s01(t, .15 + d, 1.3 + d) + (b - a) * s01(t, tv + d, tv + .35 + d), lambda t: -c * s01(t, tv + d, tv + .35 + d))
    g['D'] = [(camina(0, .35, -.95, 180, fase=22, vel=.95), -E['D']), (parado(2, -.03, -.34, 4, '77_02', fase=10, capas=[k(-150 * .55, -26, 24)]), -E['D']), (parado(3, .58, -.46, 176, '139_02', fase=60, capas=[k(-14, 34, 27, .08)]), -E['D']), (parado(5, -.42, -.62, -28, '113_21', fase=60, capas=[k(-58, 6, 13, .15)]), -E['D'])]
    g['E'] = [(camina(0, .72, -.62, 180, fase=15, vel=.86), -E['dia2']), (camina(1, 1.02, -.34, 180, fase=5, vel=.92), -E['dia2']), (camina(4, 1.36, -1.0, 182, fase=25, vel=.84), -E['dia2']), (camina(5, 1.98, -.50, 180, fase=0, vel=.92), -E['dia2'])]
    ts = E['cafe'] and (E['cafe'] * 0 + .62); sw = lambda t: s01(t, ts, ts + .34) * (1 - s01(t, ts + .86, ts + 1.25)); mx = lambda a, b: (lambda t: tuple(np.array(a) + (np.array(b) - np.array(a)) * sw(t)))
    g['F'] = [(camina(1, .60, -.30, 180, fase=9, vel=.60, carga=('cafe.R',), capas=[brazo('R', mx((.18, -.95, .12), (.30, -.62, .62)), mx((-.12, .12, .95), (-.42, .82, .30)), 1., giro=-1.35), mirada(lambda t: 0., lambda t: -9 * sw(t))]), -E['cafe']), (camina(4, 1.35, -1.25, 180, fase=20, vel=.9), -E['cafe'])]
    r = np.random.default_rng(12); g['G'] = []; g['H'] = []; g['T'] = []; ord_ = [0, 1, 2, 4, 3, 5, 8, 6, 7, 9, 13, 10, 11, 12, 14, 15, 16, 17, 18, 19]
    for n, i in enumerate(ord_):
        f = n % 4; z = (-.40, -1.15, -1.95, -2.9)[f] + r.uniform(-.12, .12); x = -1.35 + (n // 4) * 1.02 + f * .26 + r.uniform(-.14, .14); g['G'].append((camina(i, x + 1.0, z, 180 + r.uniform(-2, 2), fase=r.uniform(0, 30), vel=r.uniform(.95, 1.12)), -E['veinte']))
        f2 = (0, 1, 2, 3)[n % 4]; z = (-.42, -1.2, -2.0, -2.8)[f2] + r.uniform(-.1, .1); x = (-1.50 + (n // 4) * .63 + (0, .32, .10, .42)[f2]) * (1 + .11 * f2) + r.uniform(-.07, .07); ru = [-20, 200, -60, 170, -95, 10, 225, -75][(n * 3 + f2) % 8] + r.uniform(-12, 12); tm = FR['punt']['t'] - E['pos'] + r.uniform(-.03, .05) + .02
        w = (lambda tm: lambda t: s01(t, tm, tm + .28) * (1 - s01(t, tm + 1.25, tm + 1.75)))(tm); l = 'R' if any(q.endswith('.L') for q in R[i][7]) else 'L'
        g['H'].append((parado(i, x, z, ru, ('77_02', '139_02', '113_21')[n % 3], fase=r.uniform(0, 60), capas=[brazo(l, (.30, -.62, .55), (-.78, .50, .42), w, giro=.6), mirada(lambda t, w=w, s=(1 if l == 'L' else -1): 12 * s * w(t), lambda t, w=w: 20 * w(t))]), -E['pos']))
        g['T'].append((n, i))
    g['H2'] = [(camina(i, 1.9 + (n * 1.07 % 14.5) - 1.5, (-.45, -1.2, -2.0, -2.9)[n % 4], 180, fase=n * 7 % 30, vel=2.0, reps=16), -E['dias']) for n, i in enumerate(ord_[:14])]
    # el jefe con el recibo
    q = Persona(1, .6, .05, .65, .1, 'camisa', 'corto', ('recibo',), ((.30, .29, .22), P1), sem=40, holgura=1.1); ta = E['ahi'] - E['jefe']; manos = lambda t: s01(t, ta + .75, ta + 1.1)
    q.anima('77_02', .06, -.40, -50, a=10, b=200, vel=.9, capas=[brazo('L', (.16, -.86, .42), (-.05, .38, .92), 1., giro=.5), brazo('R', lambda t: tuple(np.array((.16, -.86, .42)) * (1 - manos(t)) + np.array((.80, .28, .30)) * manos(t)), lambda t: tuple(np.array((-.05, .38, .92)) * (1 - manos(t)) + np.array((-.62, .74, -.12)) * manos(t)), 1., giro=.5), mirada(lambda t: 7 * np.sin(1.9 * t) * (1 - manos(t)), lambda t: 16 + 5 * np.sin(3.1 * t) - 12 * manos(t))])
    def pon(t, P, c, q=q):
        a, b = q.tramo[q.recibo]; il, ir = q.ix['finger3-1.L'], q.ix['finger3-1.R']; f = c['G']['Spine1'].apply([0, 0, 1]); an = np.arctan2(f[0], f[2]); Y = Ro.from_euler('y', an); pl = q.X[il]; lat = Y.apply([1, 0, 0]); O = pl - lat * .125 + Y.apply([0, .115, .045]) + np.array([0, .012 * np.sin(2.3 * t), 0]); vu = 180 * s01(t, 1.15, 1.6) + 180 * s01(t, ta - .15, ta + .30) + 10 * np.sin(1.3 * t); K = Ro.from_euler('YX', [vu, -22], degrees=True).apply(q.partes[q.recibo][0]); P[a:b] = Y.apply(K) + O
    q.post = pon; g['I'] = [(q, -E['jefe']), (parado(14, -1.0, -2.6, 0, '77_02'), 0.)]
    g['J'] = [(camina(i, -.75 + n * .62 + (n % 3) * .1, (-.36, -.95, -1.7)[n % 3], 180, fase=n * 11 % 30, vel=.95), -E['letrero']) for n, i in enumerate([10, 6, 2, 9, 11, 4, 14, 13, 8, 5, 7, 12])]
    g['K'] = [(persona(19).anima('35_17', 2.75, -.75, 180, ciclo=True, reps=9, vel=.82), -E['fin'])]
E.setdefault('pos', FR['punt']['t'] - .45)
TOMAS = [('A', 0), ('B', E['B']), ('C', E['C']), ('D', E['D']), ('E', E['dia2']), ('F', E['cafe']), ('G', E['veinte']), ('H', E['pos']), ('H2', E['dias'] if 'dias' in E else FR['dias']['t'] - .15), ('I', E['jefe']), ('J', E['letrero']), ('K', E['fin'])]; E['dias'] = TOMAS[8][1]
GOT = None; MARCAS = {}
def tiemblo(t, a=1.): return a * (2.6 * np.sin(1.3 * t) + 1.7 * np.sin(2.9 * t + 1)), a * (2.2 * np.sin(1.1 * t + 2) + 1.5 * np.sin(3.3 * t))
def corchetes(l, p, cam, P, a, tx):
    x, y = cam.p(P); x0, x1, y0, y1 = max(x.min() - 20, 72), min(x.max() + 20, 948), max(y.min() - 26, 640), min(y.max() + 8, 1560); k = 34
    if x1 - x0 < 90: return
    for u, v, su, sv in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        if v < 1420: l.d.line([(u + su * k, v), (u, v), (u, v + sv * k)], fill=(*CREMA, int(235 * a)), width=4)
    f = fu('jb', 34); w = f.getlength(tx); xt = min(max(x0, 72), 948 - w - 24); l.d.rectangle([xt, y0 - 56, xt + w + 24, y0 - 8], fill=(24, 27, 15, int(225 * a))); l.d.text((xt + 12, y0 - 19), tx, font=f, fill=(*CREMA, int(255 * a)), anchor='ls')
def hojas(O, t, c):
    """plantas desenfocadas junto a la camara: el documentalista escondido"""
    m = np.zeros((H // 8, W // 8), np.float32); b = np.zeros_like(m)
    for i, (x, y, an, l) in enumerate(((1130, 1690, 205, 620), (1120, 1900, 230, 560), (1000, 2010, 255, 520), (1150, 1420, 178, 430), (-60, 1960, -38, 430), (60, 2040, -65, 380))):
        s = 1 if x > 500 else -1; ab = c * (260 + 40 * i) * s; a = np.radians(an + 2.6 * np.sin(1.25 * t + i * 1.7) + 1.3 * np.sin(2.7 * t + i) - s * c * 16); u = np.linspace(0, 1, 26); an_ = .20 * l * np.sin(np.pi * u ** .72) * (1 - .25 * u); cv = .30 * np.sin(1.2 * t + i) * .12 + .22 * s; ax = a + cv * u; X = x - ab * 1.0 + np.cumsum(np.cos(ax)) * l / 26 ; Y = y + c * 60 * 0 + np.cumsum(np.sin(ax)) * l / 26
        X = x - ab + (X - (x - ab)); n = np.c_[-np.sin(ax), np.cos(ax)]; q = np.r_[np.c_[X, Y] + n * an_[:, None], (np.c_[X, Y] - n * an_[:, None])[::-1]] / 8; cv2.fillPoly(m, [(q * 16).astype(np.int32)], 1., cv2.LINE_AA, 4); q2 = np.r_[np.c_[X, Y] + n * an_[:, None], np.c_[X, Y] + n * an_[:, None] * .72] / 8; cv2.polylines(b, [((np.c_[X, Y] + n * an_[:, None]) / 8 * 16).astype(np.int32)], False, 1., 1, cv2.LINE_AA, 4)
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 2.6), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)[..., None]; b = cv2.resize(cv2.GaussianBlur(b, (0, 0), 2.2), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)[..., None]
    return O * (1 - m * .96) + m * np.float32([.020, .028, .011]) + b * np.float32([.10, .11, .035])
def segundero(O, c, z, dx, dy, t):
    s = 1080 / c['W'] * z; kk = c['D'] / (c['D'] - .045); f = lambda x, y: (540 + (x - c['cx']) * s * kk + dx, 960 + (c['yh'] - 960) * z - (y - 1.35) * s * kk + dy); n = np.floor(t + .5); w = t + .5 - n; an = np.radians((n + 38) * 6 + 6 * (np.exp(-w * 26) * np.cos(w * 60) * .35 - (0 if w > 0 else 0))); p = f(.55 - .04 * np.sin(an), 2.655 - .04 * np.cos(an)); q = f(.55 + .185 * np.sin(an), 2.655 + .185 * np.cos(an)); M = np.zeros((H, W), np.uint8); g = max(1, round(.0042 * s)); cv2.line(M, *[tuple(int(v * 16) for v in r) for r in (p, q)], 255, g, cv2.LINE_AA, 4); cv2.circle(M, tuple(int(v * 16) for v in f(.55, 2.655)), int(.008 * s * 16), 255, -1, cv2.LINE_AA, 4)
    y0, y1, x0, x1 = [int(v) for v in (max(f(0, 2.95)[1], 0), f(0, 2.35)[1], f(.25, 0)[0], min(f(.86, 0)[0], W))]; m = (M[y0:y1, x0:x1] / np.float32(255))[..., None]; O[y0:y1, x0:x1] = O[y0:y1, x0:x1] * (1 - m) + np.float32([.36, .13, .02]) * m
def _logo(w=300):
    I = Image.open(AQ.parents[2] / 'marca/logo-checkonoff.png').convert('RGBA'); return np.asarray(I.convert('RGBa').resize((w, round(I.height * w / I.width)), Image.LANCZOS), np.float32) / 255
LOGO = _logo()  # alfa premultiplicada
def cuadro(t):
    global GOT; monta(); GOT = GOT or Gotas(); n, t0 = [x for x in TOMAS if t >= x[1] - 1e-6][-1]; u = t - t0; g = [(p, max(t + o, 0) if o else t) for p, o in G_[n]]; dx, dy = tiemblo(t); l = Letras(); toma = {'A': 'A', 'B': 'P', 'C': 'M', 'D': 'A', 'E': 'A', 'F': 'M', 'G': 'C', 'H': 'C', 'H2': 'C', 'I': 'M', 'J': 'D', 'K': 'C'}[n]; k = dict(gotas=GOT, sol=.75, luz=1.); z = 1.; sub = True; foco = 0
    if n == 'A': z = 1.02 + .035 * u; k.update(sol=.95, puerta=(.72, 1.15, s01(t, .05, 1.0)), luz=.80 + .22 * s01(t, .05, 1.1))
    if n == 'B': z = 1.02 + .02 * u; k.update(sol=.5, luz=1.05)
    if n == 'C': z = 1.03 + .03 * u; k.update(sol=.45, luz=1.0)
    if n == 'D': z = 1.10 + .030 * u; dy += 18; k.update(sol=.35, puerta=(.72, 1.15, .1))
    if n == 'E': z = 1.03 + .02 * u; k.update(sol=1.05, luz=.95 + .1 * s01(u, 0, .5), puerta=(.72, 1.15, .95 - .3 * s01(u, 1.2, 2.2)))
    if n == 'F': z = 1.06 + .03 * u; k.update(sol=.65, luz=1.05)
    if n == 'G': z = 1.02 + .012 * u; k.update(sol=1.35, luz=.95 + .1 * s01(u, 0, .5), puerta=(1.2, 1.2, .95))
    if n == 'H': z = 1.06 + .012 * u + .30 * (1 - s01(t, FR['diez']['t'] - .62, FR['diez']['t'] - .02)); k.update(sol=.9, luz=1.02)
    if n == 'H2': z = 1.05 + .02 * u; w_ = u / 2.6; k.update(sol=1.9 - 3.6 * ((w_ * 2.0) % 1), luz=.92 + .16 * np.sin(2 * np.pi * w_ * 2.0 - 1.2))
    if n == 'I': z = 1.24 + .022 * u; dy += 150; k.update(sol=-.35, luz=.92)
    if n == 'J': z = 1.02 + .012 * u; k.update(sol=.55, luz=1.0)
    if n == 'K': z = 1.03 + .008 * u; k.update(sol=.2, luz=1.0)
    gi = None
    if n == 'J': gi = 147 * float(np.clip((t - E['giro']) / .27, 0, 1)) ** 1.35 + 33 * float(np.clip((t - E['giro'] - .27) / .17, 0, 1)); gi -= 0; q = t - E['giro'] - .44; gi = gi if q < 0 else 180; dy += 0 if q < 0 else 6 * np.exp(-q * 14) * np.cos(q * 70)
    if n == 'H2': O = 0; cam = None; sb = (0, .5 / FPS)
    else: sb = (0,)
    for x in sb: o, cam = arma(toma, t + x, z, dx, dy, [(p, tp + x) for p, tp in g], pl='C2' if n == 'K' else None, letrero=gi, **k); O = o / len(sb) + (0 if x == 0 else O)
    if toma in 'ACD' and n not in ('H2',): segundero(O, CAMS[toma], z, dx, dy, t)
    if n == 'F':  # vapor del cafe, apenas
        p, tp = g[0]; a, b = p.tramo[p.agarre['cafe.R'][0]]; P = p.cuadro(tp)[a:b]; x, y = cam.p(P); v = np.zeros((H // 4, W // 4), np.float32)
        for i in range(26): r = (i / 26 + t * .55) % 1; cv2.circle(v, (int((x.mean() + 26 * np.sin(5 * r + 2.2 * t + i % 3) * r + 40 * r) / 4), int((y.min() - 210 * r) / 4)), int(3 + 9 * r), float(.55 * (1 - r) * min(r * 6, 1)), -1)
        O += cv2.resize(cv2.GaussianBlur(v, (0, 0), 5), (W, H))[..., None] * np.float32([.55, .50, .38])
    ab = {'A': 1.75 * (1 - s01(t, -.35, .95)) , 'D': .0, 'G': .0}.get(n)
    if ab is not None: O = hojas(O, t, ab if n == 'A' else 0.)
    # revelado: contraste suave, sombras olivo, viñeta, grano
    O = np.clip(O, 0, None); O = O * 1.12; O = O * (1 + O / 4.) / (1 + O * .62); O = np.clip(O * 1.22, 0, 1) ** (1 / 2.2); O = O + (.5 - np.abs(O - .5)) * (O - .5) * .42; r2 = ((XX - 540) / 760) ** 2 + ((YY - 900) / 1250) ** 2; O *= (1 - .20 * np.clip(r2, 0, 1.4))[..., None]; lu = O.mean(-1, keepdims=True); O = lu + (O - lu) * .90 + np.float32([-.006, .004, -.010]) * (1 - lu)
    s = int(t * FPS + .5); gx = np.random.default_rng(s).integers(0, 200, 2); O += GRANO[gx[0]:gx[0] + H, gx[1]:gx[1] + W, None] * .009
    # sombra para leer abajo a la izquierda
    q = np.clip((YY - 1080) / 230, 0, 1) * np.clip(1.25 - XX / 1500, .3, 1); q = q * q * (3 - 2 * q) if False else q; f_ = {'G': .35, 'H': .35, 'H2': .35, 'K': .55}.get(n, .62); O *= (1 - f_ * q)[..., None]
    # rotulos
    if n == 'A':
        p, tp = g[0]; corchetes(l, p, cam, p.cuadro(tp), s01(t, .45, .7) * (1 - s01(t, 2.6, 2.8)), '7:10'); a = 1 - s01(t, 1.55, 1.72); l.t(72, 1306, '7:10 a. m.', fu('b', 178), a=a); l.t(78, 1386, 'Así se van 66 horas al mes', fu('m', 60), a=a)
    if n == 'E':
        for j, (p, tp) in enumerate(g):
            P = p.cuadro(tp); x, y = cam.p(P); a = s01(u, .30 + .26 * j, .42 + .26 * j); f = fu('jb', 34); xt = x[P[:, 1] > P[:, 1].max() - .2].mean() - 45
            if 72 < xt < 850: l.d.rectangle([xt - 10, y.min() - 72, xt + 92, y.min() - 24], fill=(24, 27, 15, int(225 * a))); l.d.text((xt, y.min() - 35), '7:10', font=f, fill=(*CREMA, int(255 * a)), anchor='ls')
    if n == 'H':
        t1 = FR['diez']['t'] + .05; tot = 0
        if not MARCAS:  # una marca por persona, acomodadas para que no se encimen
            ocup = []
            cam = Cam(CAMS['C']['W'] / 1.08, 0, 960 + (868 - 960) * 1.08, 1.35, 6.)
            for p, tp in sorted(g, key=lambda q: -q[0].z0):
                p.cuadro(t1 + .6 - E['pos']); h = p.X[p.ix['head']]; x, y = cam.p(np.array([[h[0], h[1] + .27, h[2]]])); x, y = float(np.clip(x[0], 108, 912)), float(y[0]); m = None
                for yy in np.r_[np.arange(y, 640, -6), np.arange(y, y + 60, 6)]:
                    for d in (0, 18, -18, 36, -36, 60, -60, 90, -90, 130, -130):
                        if m is None and 108 <= x + d <= 912 and all(abs(x + d - a) > 74 or abs(yy - b) > 46 for a, b in ocup): m = (x + d, yy)
                    if m: break
                m = m or (x, 690); ocup.append(m); MARCAS[p.i] = m
        for j, (p, tp) in enumerate(sorted(g, key=lambda q: q[0].x0)):
            v = t1 + j * .072
            if t < v: continue
            tot += 10; e = s01(t, v, v + .12); f = fu('jb', 32); x, yy = MARCAS[p.i]; x += 0; yy += 12 * (1 - e)
            l.d.rounded_rectangle([x - 34, yy - 33, x + 34, yy + 7], 6, fill=(24, 27, 15, int(235 * e))); l.d.text((x, yy), '+10', font=f, fill=(*OCRE, int(255 * e)), anchor='ms')
        if tot: l.t(78, 1306, f'{tot // 60} h {tot % 60:02d} min al día', fu('b', 104), OCRE)
    if n == 'H2':
        y0, y1 = 626, 1212; e = s01(u, 0, .16); l.d.rounded_rectangle([72, y0, 948, y1], 10, fill=(23, 26, 14, int(238 * e))); l.d.rounded_rectangle([84, y0 + 12, 936, y1 - 12], 5, outline=(*OCRE, int(120 * e)), width=2); f = fu('j', 46); fb = fu('jb', 46); v = np.clip((t - FR['dias']['w'][1][1]) / 1.55, 0, 1); d = int(1 + 19 * v + 1e-6); l.d.text((118, y0 + 72), 'FICHA DE CAMPO', font=fu('jb', 38), fill=(*OCRE, int(255 * e)), anchor='ls'); l.d.text((902, y0 + 72), 'ejemplo', font=fu('j', 38), fill=(*OCRE, int(255 * e)), anchor='rs')
        for j, (a, b) in enumerate((('Personas:', '20'), ('Retraso:', '10 min'), ('Días de trabajo:', f'{d}'))): yy = y0 + 152 + j * 70; l.d.text((118, yy), a, font=f, fill=(*CREMA, int(255 * e)), anchor='ls'); l.d.text((902, yy), b, font=fb, fill=(*CREMA, int(255 * e)), anchor='rs')
        l.d.line([(118, y0 + 326), (902, y0 + 326)], fill=(*OCRE, int(150 * e)), width=2); hs = d * 200 // 60; l.d.text((118, y0 + 384), 'Total:', font=f, fill=(*CREMA, int(255 * e)), anchor='ls'); l.d.text((510, y0 + 526), f'{hs} h al mes' if d == 20 else f'{hs} h', font=fu('b', 176), fill=(*(OCRE if d == 20 else CREMA), int(255 * e)), anchor='ms')
    if n == 'I':
        a = s01(u, .35, .6); b = s01(t, FR['ahi']['w'][2][1], FR['ahi']['w'][2][1] + .15); f = fu('j', 48); l.d.rectangle([72, 1186, 72 + 736, 1260], fill=(24, 27, 15, int(225 * a))); l.d.text((90, 1239), 'Retardos en el recibo:' , font=f, fill=(*CREMA, int(255 * a)), anchor='ls'); l.d.text((788, 1239), '?' if b < .5 else '0', font=fu('jb', 52), fill=(*OCRE, int(255 * a)), anchor='rs')
    if n == 'K':
        f = fu('m', 112)
        for j, q in enumerate(('¿A qué hora son', 'tus siete?')): l.t(78, 1172 + j * 116, q, f, a=s01(u, .02 + .16 * j, .2 + .16 * j))
        l.t(80, 1372, 'Ves el primer retardo el mismo día', fu('m', 48), CREMA, s01(u, .70, .95))
    else: subtitulo(l, t)
    O = np.clip(l.sobre(O), 0, 1)
    if n == 'K':  # logo oficial, fijo, en el vidrio de en medio cuando ya paso quien corre
        a = s01(u, 1.38, 1.48); g_ = LOGO[..., 3:] * a; y, x = 742, 394; h, w = LOGO.shape[:2]; O[y:y + h, x:x + w] = O[y:y + h, x:x + w] * (1 - g_) + LOGO[..., :3] * a
    return (np.clip(O, 0, 1) * 255 + .5).astype(np.uint8)
def pasos():
    monta(); L = []
    for n, vol in (('A', .55), ('B', 1.2), ('C', .6), ('D', .5), ('E', .8), ('F', .5), ('G', .35), ('H2', .22), ('J', .4), ('K', 1.)):
        i = [x[0] for x in TOMAS].index(n); a = TOMAS[i][1]; b = TOMAS[i + 1][1] if i + 1 < len(TOMAS) else E['dur']; ts = np.arange(a, b, 1 / 30)
        for j, (p, o) in enumerate(G_[n]):
            if np.abs(p.Hc[-1] - p.Hc[0]).max() < 1.: continue
            d = p.R.apply([1, 0, 0]); X = []
            for t in ts: G, h, _ = p._pose(max(t + o, 0)); M, x = p._huesos(G, h); X.append([(x[p.ix[f'foot.{l}']] - x[0]) @ d for l in 'LR'] + [abs(x[0][0] + p.x0)])
            X = np.array(X)
            for l in (0, 1):
                for q in range(1, len(X) - 1):
                    if X[q, l] > X[q - 1, l] and X[q, l] >= X[q + 1, l] and X[q, l] > .12: L.append([round(float(ts[q] + .05), 3), round(vol * float(np.exp(-max(X[q, 2] - .5, 0) * .8)) * (1 if p.z0 > -1.4 else .5), 3), (p.i * 37 % 100) / 100 if hasattr(p, 'i') else .5])
    json.dump(L, open(T / 'pasos.json', 'w')); print(len(L), 'pasos')
def tanda(a):
    ini, fr = a
    for i, t in ini:
        cv2.imwrite(f'{fr}/f{i:05d}.jpg', cuadro(t)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 96])
if __name__ == '__main__':
    if sys.argv[2:] == ['pasos']: pasos(); sys.exit()
    N = int(os.environ.get('N', 4)); pr = [float(x) for x in sys.argv[2:]]; fr = T / ('prueba' if pr else 'frames'); shutil.rmtree(fr, ignore_errors=True); fr.mkdir(); L = list(enumerate(pr or [i / FPS for i in range(int(E['dur'] * FPS))])); monta()
    with mp.get_context('fork').Pool(N) as po: po.map(tanda, [([q], str(fr)) for q in L], chunksize=1 if pr else 6)
    if pr:
        c = int(os.environ.get('COL', 6)); w = int(os.environ.get('ANCHO', 324)); h = w * 16 // 9; I = Image.new('RGB', (w * c, h * ((len(pr) + c - 1) // c))); [I.paste(Image.open(fr / f'f{i:05d}.jpg').resize((w, h), Image.LANCZOS), (i % c * w, i // c * h)) for i in range(len(pr))]; I.save(T / 'hoja.jpg', quality=90); sys.exit()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', str(fr / 'f%05d.jpg'), '-i', str(T / 'mezcla.wav'), '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-crf', '20', '-maxrate', '11M', '-bufsize', '22M', '-preset', 'slow', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-movflags', '+faststart', '-shortest', str(T / 'reel.mp4')], check=True); print('ok', len(L) / FPS)
