"""Arma el reel "Somos tres" con las tomas de escena.py, las sombras y el texto.  python reel.py <trabajo> [t1 t2 ...]
<trabajo>: tiempos.json, mezcla.wav, tomas/ (ver tomas.sh). Con segundos saca hoja.jpg; sin ellos, reel.mp4.
FOTO REAL (manos de panadero amasando, 8.2 a 11.1 s): cambia tomas/M.png por la foto a 1080x1920 y quita la secuencia 'rueda'."""
import json, os, sys, pathlib, subprocess, functools, multiprocessing as mp, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQ = pathlib.Path(__file__).resolve().parent; w = pathlib.Path(sys.argv[1]).resolve(); sys.argv = sys.argv[:1] + sys.argv[2:]; sys.path.insert(0, str(AQ)); cv2.setNumThreads(1)
D = json.load(open(w / 'tiempos.json')); E = dict(D['ev']); F = {x['id']: x for x in D['frases']}; E.update({'f_' + k: v['t'] for k, v in F.items()}); FPS = 30; W, H = 1080, 1920
s01 = lambda t, a, b: (lambda u: u * u * (3 - 2 * u))(min(max((t - a) / (b - a), 0), 1)); lin = lambda t, a, b: min(max((t - a) / (b - a), 0), 1)
@functools.lru_cache(14)
def placa(n): I = cv2.imread(str(w / f'tomas/{n}.png'), cv2.IMREAD_COLOR); assert I is not None, n; return I.astype(np.float32) / 255
@functools.lru_cache(4)
def par(a, b): A = placa(a); return A, cv2.resize(placa(b), (A.shape[1], A.shape[0]), interpolation=cv2.INTER_CUBIC)
@functools.lru_cache(6)
def hoja(n): I = cv2.imread(str(w / f'tomas/{n}.png'), cv2.IMREAD_COLOR); return None if I is None else I.astype(np.float32) / 255
CAJ = json.load(open(AQ / 'cajas.json'))
def pega(B, toma, seq, t, t0, borde=14):
    """pone el recorte de una secuencia sobre su toma; antes de empezar no hace nada, al terminar se queda en el ultimo cuadro"""
    n0, n1, (x0, y0, x1, y1) = CAJ[seq]; n = int(round((t - t0) * FPS))
    if n < n0: return B
    I = hoja(f'{toma}-{seq}-{min(n, n1 - 1):03d}')
    if I is None and os.environ.get('PRUEBA'): return B
    k = B.shape[1] / W; I = cv2.resize(I, (int(round((x1 - x0) * k)), int(round((y1 - y0) * k))), interpolation=cv2.INTER_CUBIC); x, y = int(round(x0 * k)), int(round(y0 * k)); h, a = I.shape[:2]; h, a = min(h, B.shape[0] - y), min(a, B.shape[1] - x); I = I[:h, :a]
    M = np.ones((h, a), np.float32); g = np.linspace(0, 1, borde)
    if x > 2: M[:, :borde] *= g
    if y > 2: M[:borde] *= g[:, None]
    if x + a < B.shape[1] - 2: M[:, -borde:] *= g[::-1]
    if y + h < B.shape[0] - 2: M[-borde:] *= g[::-1, None]
    B = B.copy(); B[y:y + h, x:x + a] = B[y:y + h, x:x + a] * (1 - M[..., None]) + I * M[..., None]; return B
def encuadra(I, z, cx=540., cy=960., px=540., py=960.):
    """z: acercamiento; (cx, cy) de la toma cae en (px, py) de la pantalla"""
    k = I.shape[1] / W; s = z / k; T = np.float32([[s, 0, px - cx * z], [0, s, py - cy * z]]); return cv2.warpAffine(I, T, (W, H), flags=cv2.INTER_AREA if s < .7 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
# ---- la gente: solo su sombra
def sombrea(sol, som, t, quien):
    from sombras import sombra
    M = np.zeros((H, W), np.float32)
    for q, x, y in quien: M = np.maximum(M, sombra(q, t, E, x, y, 1.18))
    M = cv2.GaussianBlur(M, (0, 0), 5.5); k = sol.shape[1] / W; M = cv2.resize(M, (sol.shape[1], sol.shape[0]), interpolation=cv2.INTER_LINEAR)[..., None] * .90; return sol * (1 - M) + som * M
# ---- texto: tarjetas de charola, ella a la izquierda (blanca), el a la derecha (mantequilla)
fu = functools.lru_cache(None)(lambda n, s: ImageFont.truetype(str(AQ / f'fuentes/{n}.ttf'), s))
@functools.lru_cache(None)
def tarjeta(tx, q, s=54, f='Rubik-Medium'):
    b = fu(f, s).getbbox(tx, anchor='ls'); a = fu(f, s).getlength(tx); m = int(s * .52); ww, hh = int(a) + 2 * m, int(s * 1.62); I = Image.new('RGBA', (ww + 60, hh + 60)); d = ImageDraw.Draw(I); d.rounded_rectangle((30, 30, 30 + ww, 30 + hh), 16, fill=(255, 252, 243, 255) if q == 'e' else (255, 205, 92, 255)); d.text((30 + m, 30 + hh * .5 + s * .35), tx, font=fu(f, s), fill=(9, 66, 70) if q == 'e' else (72, 34, 6), anchor='ls')
    A = np.asarray(I).astype(np.float32) / 255; return A[..., 2::-1], A[..., 3], ww, hh
def pon_tarjeta(I, tx, q, t, t0, y, s=54, f='Rubik-Medium', x=None):
    C, A, ww, hh = tarjeta(tx, q, s, f); u = (t - t0) / .16; z = 1 if u >= 1 else .86 + .14 * (1 - (1 - max(u, 0)) ** 3) + .03 * np.sin(np.pi * max(u, 0)); op = min(1, max(u, 0) * 2.2 + .25)
    cx = (70 + ww / 2 if q == 'e' else 950 - ww / 2) if x is None else x; g = np.radians(-.7 if q == 'e' else .7); c, n = np.cos(g) * z, np.sin(g) * z; ox, oy = ww / 2 + 30, hh / 2 + 30; T = np.float32([[c, -n, cx - c * ox + n * oy], [n, c, y + hh / 2 - n * ox - c * oy]])
    Y0, Y1 = max(int(y - 40), 0), min(int(y + hh + 60), H); T2 = T.copy(); T2[1, 2] -= Y0; a = cv2.warpAffine(A, T2, (W, Y1 - Y0), flags=cv2.INTER_LINEAR) * op; col = cv2.warpAffine(C, T2, (W, Y1 - Y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); T2[0, 2] += 5; T2[1, 2] += 9; so = cv2.GaussianBlur(cv2.warpAffine(A, T2, (W, Y1 - Y0)), (0, 0), 7) * .42 * op
    R = I[Y0:Y1] * (1 - so[..., None]); I[Y0:Y1] = R * (1 - a[..., None]) + col * a[..., None]
L1, L2 = 292, 392; p_ = lambda k, i: F[k]['w'][i]['t'] - .04; fin = lambda k: F[k]['t'] + F[k]['d']
# (texto, quien, entra, sale, renglon)
TX = [('Buenos días, jefe.', 'e', p_('e1', 0), p_('e1', 3), 1322), ('Hoy somos tres.', 'e', p_('e1', 3), E['f_d1'] - .06, 1322),
      ('¿Tres? ¿Y los otros cinco?', 'd', p_('d1', 0), p_('d2', 0) + 0, L2), ('Pues… de vacaciones.', 'e', p_('e2', 0), p_('d2', 2), L1), ('¿Los cinco?', 'd', p_('d2', 0), p_('d2', 2), L2), ('¿Quién les dio permiso?', 'd', p_('d2', 2), E['corteMesa'], L2),
      ('¿Cómo que yo?', 'd', p_('d3', 0), p_('d3', 3), L2 + 90), ('¿A qué hora?', 'd', p_('d3', 3), E['corteP'], L2 + 90),
      ('Bueno, a dos, en la posada.', 'e', p_('e4', 0), E['corteT'], L1), ('A otra, por WhatsApp,', 'e', p_('e5', 0), p_('e5', 4), L1), ('a las once de la noche.', 'e', p_('e5', 4), E['corteQ'], L1), ('Ah, caray.', 'd', p_('d4', 0), E['corteQ'], L2),
      ('Y a los otros dos, en el pasillo.', 'e', p_('e6', 0), E['corteJ'], 1326),
      ('Pero no les dije que se fueran', 'd', p_('d5', 0), p_('d5', 7), L2), ('todos la misma semana.', 'd', p_('d5', 7), p_('e7', 7), L2), ('Es que cada quien pidió la suya.', 'e', p_('e7', 0), p_('e7', 7), L1), ('Nadie sabía de los demás.', 'e', p_('e7', 7), E['f_d6'] - .2, L1),
      ('Oiga, ¿y si les hablamos?', 'd', p_('d6', 0), p_('e8', 3), L2), ('No.', 'e', p_('e8', 0), p_('e8', 1), L1), ('Esas vacaciones ya son de ellos.', 'e', p_('e8', 1), E['f_d7'] - .1, L1),
      ('Híjole… ¿y las roscas de Reyes?', 'd', p_('d7', 0), p_('d7', 6), L2), ('¿Quién las va a amasar?', 'd', p_('d7', 6), E['corteM'] - .55, L2),
      ('¿Usted qué talla es…', 'e', p_('e9', 0), E['toma'] + .55, L1), ('de mandil?', 'e', p_('e9', 4), E['toma'] + .55, L2)]
MOTAS = np.random.default_rng(8).uniform(0, 1, (70, 7))
def motas(I, t, g=1.):
    for a, b, c, d, e, f, h in MOTAS:
        x = (a * W + 26 * (d - .5) * t * 2 + 14 * np.sin(t * (.6 + e) + 6 * f)) % W; y = (b * H + (6 + 16 * c) * t + 10 * np.sin(t * .8 + 6 * h)) % H; r = 1.3 + 2.6 * c * c; v = g * (.16 + .30 * e) * (.55 + .45 * np.sin(t * (1 + f) + 6 * a)); R = int(r * 3) + 2; X, Y = int(x), int(y)
        if X < R or Y < R or X > W - R - 1 or Y > H - R - 1: continue
        yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; m = np.exp(-(((xx - x + X) ** 2 + (yy - y + Y) ** 2) / (r * r)))[..., None] * v; q = I[Y - R:Y + R + 1, X - R:X + R + 1]; q += (np.array([.86, .95, 1.]) - q) * np.clip(m, 0, 1)
C1 = E['f_d1'] - .07; CS = p_('e7', 7) - .06; CV = E['f_d6'] - .16
GX, GY = 525, 1000
def cuadro(t):
    if t < C1:  # la cortina sube y el sol trepa por el muro
        so, sm = par('AL', 'ALs'); k = so.shape[1] / W; y = np.arange(so.shape[0]) / k; b = 455 - 640 * s01(t + .32, 0, 2.0); m = 1 / (1 + np.exp(-(y - b) / 11)); 
        for i in range(1, 7): m = np.maximum(m, (.34 - .045 * i) * np.exp(-((y - (b - 46 * i)) / 7.) ** 2))  # rendijas de la cortina
        m = m[:, None, None].astype(np.float32); I = encuadra(sm * 1.10 * (1 - m) + so * m, 1.0 + .035 * s01(t, .2, C1 + .5), 540, 860, 540, 860)
    elif t < E['corteMesa']:
        q = [(1, 288, 5)]; en = E['entra']; u = lin(t, C1 - .1, C1 + 1.35); x = 1230 - 525 * (1 - (1 - u) ** 1.7); q.append((0, x, 0 + 7 * abs(np.sin(np.pi * 2.1 * (t - C1))) * (1 - u))); I = encuadra(sombrea(*par('A0', 'A0s'), t, q), 1.07 + .07 * lin(t, C1, E['corteMesa']), GX, GY, 540, 1010)
    elif t < E['corteP']: B = pega(placa('M'), 'M', 'rueda', t, E['rueda']); I = encuadra(B, 1.0 + .055 * lin(t, E['corteMesa'], E['corteP']), 520, 1150, 520, 1150)
    elif t < E['corteT']: B = pega(pega(placa('P'), 'P', 'p0', t, E['jarro1'] - .4), 'P', 'p1', t, E['jarro2'] - .4); I = encuadra(B, 1.0 + .05 * lin(t, E['corteP'], E['corteT']), 540, 1000, 540, 1000)
    elif t < E['corteQ']: B = pega(placa('T'), 'T', 'p2', t, E['tel'] - .4); u = lin(t, E['tel'] + .40, E['tel'] + .56); B = placa('T2') if u >= 1 else B * (1 - u) + placa('T2') * u; I = encuadra(B, 1.0 + .10 * s01(t, E['tel'], E['corteQ'] + .4), 560, 900, 560, 900)
    elif t < E['corteJ']: B = pega(pega(placa('Q'), 'Q', 'p3', t, E['papel1'] - .4), 'Q', 'p4', t, E['papel2'] - .4); I = encuadra(B, 1.0 + .04 * lin(t, E['corteQ'], E['corteJ']), 540, 1000, 540, 1000)
    elif t < CS: x0 = 900 - 195 * s01(t, E['corteJ'] - .5, E['corteJ'] + .7); I = encuadra(sombrea(*par('AJ', 'AJs'), t, [(1, 288, 5), (0, x0, 0)]), 1.08 + .03 * lin(t, E['corteJ'], CS), GX, GY, 540, 1010)
    elif t < CV: u = s01(t, CS - .15, CV + .1); I = encuadra(placa('AJ'), 1.95, 285 + 520 * u, 800, 540, 960)  # de bolsa en bolsa: nadie sabia de los demas
    elif t < E['corteC']: I = encuadra(sombrea(*par('AJ', 'AJs'), t, [(1, 288, 5), (0, 705, 0)]), 1.12 + .05 * lin(t, CV, E['corteC']), GX, GY, 540, 1010)
    elif t < E['corteM']: I = encuadra(placa('C'), 1.0 + .13 * s01(t, E['corteC'] - .5, E['corteM'] + .3), 540, 1010, 540, 990)
    else:
        B = placa('AJ'); tt = E['toma'] - .62
        if t < tt: B = sombrea(*par('AJ', 'AJs'), t, [(0, 705 + 640 * lin(t, tt - .95, tt) ** 1.4, 6 * abs(np.sin(np.pi * 2.1 * t)) * (t > tt - .95))])  # el se queda pensando y va por el mandil
        if t >= E['etiqueta']: B = pega(placa('AZ'), 'A', 'etiqueta', t, E['etiqueta'])
        elif t >= tt: B = pega(B, 'A', 'toma', t, tt)
        v = s01(t, E['etiqueta'] - .1, E['etiqueta'] + .8); I = encuadra(B, 1.07 + .07 * s01(t, E['corteM'] - .6, tt + .2) - .08 * v, 525 + 41 * v, GY, 540, 1010 - 90 * v)
    I = np.clip(I, 0, 1)
    motas(I, t, .5 if t < C1 else 1.)
    I[...] = np.clip((I - .5) * 1.05 + .505, 0, 1)
    if E['f_e3'] - .03 <= t < E['corteP']: pon_tarjeta(I, 'Usted.', 'e', t, E['f_e3'] - .03, 300, 104, 'Rubik-Bold')
    for tx, q, a, b, y in TX:
        if a <= t < b:
            if y in (L1, L2):  # como un chat: lo nuevo entra siempre abajo y empuja hacia arriba lo anterior
                n = [a2 for _, _, a2, _, y2 in TX if y2 in (L1, L2) and a < a2 < b]; y = L2 + (L1 - L2) * (s01(t, min(n), min(n) + .14) if n else 0)
            pon_tarjeta(I, tx, q, t, a, y)
    r = np.random.default_rng(int(round(t * FPS)) + 77); I += r.normal(0, .008, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
    if t >= E['etiqueta'] + .82: pon_logo(I, t - E['etiqueta'] - .82)
    return (np.clip(I, 0, 1) * 255 + .5).astype(np.uint8)
@functools.lru_cache(None)
def logo():
    """logo oficial completo (marca/logo-checkonoff.png), 290 px de ancho, sobre una placa blanca"""
    L = Image.open(AQ.parents[2] / 'marca/logo-checkonoff.png').convert('RGBA'); an = 290; L = L.resize((an, round(an * L.height / L.width)), Image.LANCZOS); a, h = an + 36, L.height + 32
    I = Image.new('RGBA', (a, h)); ImageDraw.Draw(I).rounded_rectangle((0, 0, a - 1, h - 1), 20, fill=(255, 253, 247, 255)); I.alpha_composite(L, (18, 16)); d = ImageDraw.Draw(I); [d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(150, 152, 148, 255), outline=(96, 98, 96, 255)) for x in (16, a - 17) for y in (16, h - 17)]; A = np.asarray(I).astype(np.float32) / 255; return A[..., 2::-1], A[..., 3]
def pon_logo(I, u):
    C, A = logo(); h, a = A.shape; x, y = 651 - a // 2, 562; k = min(u / .2, 1); S = np.zeros((h + 80, a + 80), np.float32); S[48:48 + h, 46:46 + a] = A; S = cv2.GaussianBlur(S, (0, 0), 9)[..., None] * .5 * k; q = I[y - 40:y + h + 40, x - 40:x + a + 40]; q *= 1 - S
    q = I[y:y + h, x:x + a]; m = A[..., None] * k; q[...] = q * (1 - m) + C * m
def tanda(a):
    i0, i1, p = a; ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-', '-c:v', 'libx264', '-threads', '1', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-bf', '0', str(p)], stdin=subprocess.PIPE)
    for i in range(i0, i1): ff.stdin.write(cuadro(i / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print(i1, flush=True); return p
def chica(t): I = cuadro(t); cv2.imwrite(str(w / f'c_{t:05.2f}.jpg'), I, [1, 92]) if os.environ.get('GRANDE') else None; return cv2.resize(I, (270, 480), interpolation=cv2.INTER_AREA)
if __name__ == '__main__':
    pr = [float(x) for x in sys.argv[1:]]; N = int(round(E['dur'] * FPS))
    if pr:
        with mp.Pool(2) as po: L = po.map(chica, pr, 1)
        while len(L) % 7: L.append(np.zeros_like(L[0]))
        cv2.imwrite(str(w / 'hoja.jpg'), np.vstack([np.hstack(L[i:i + 7]) for i in range(0, len(L), 7)]), [1, 90]); sys.exit()
    P = 90; T = [(i, min(i + P, N), w / f'p{i:05d}.mp4') for i in range(0, N, P)]
    with mp.Pool(2, maxtasksperchild=4) as po: L = po.map(tanda, T, 1)
    (w / 'l.txt').write_text(''.join(f"file '{p}'\n" for p in L)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(w / 'l.txt'), '-i', str(w / 'mezcla.wav'), '-c:v', 'libx264', '-threads', '2', '-profile:v', 'high', '-crf', '18', '-maxrate', '10M', '-bufsize', '16M', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-t', str(E['dur']), str(w / 'reel.mp4')], check=True); [p.unlink() for p in L]; print('ok', N / FPS)
