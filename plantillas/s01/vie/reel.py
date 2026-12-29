"""Arma el museo. python reel.py <trabajo> [t1 t2 ...]   (con segundos: hoja.jpg; sin ellos: reel.mp4)   ESC=.5 para prueba chica
<trabajo>: tiempos.json, mezcla.wav, tomas/<toma>_<u>.exr y _pos.exr. Entre dos dibujos de Blender la camara se mueve cuadro por cuadro
reproyectando cada pixel con su posicion en el mundo. Las luces que barren, truenan o se apagan tambien se calculan sobre esa posicion.
MANO REAL (dejando una libreta en el cojin): va en la toma 'cojin'; cambia sus EXR o pon el video entre E['cojin'] y E['placa']."""
import json, os, sys, pathlib, subprocess, functools, multiprocessing as mp, numpy as np, cv2, numba as nb, OpenEXR
from PIL import Image, ImageDraw, ImageFont
AQ = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(AQ)); from camaras import cam, ejes; from revelado import revela
w = pathlib.Path(sys.argv[1]).resolve(); D = json.load(open(w / 'tiempos.json')); E, F = D['ev'], D['fr']; cv2.setNumThreads(1); FPS = 30; W, H = 1080, 1920; TM = os.environ.get('TOMAS', 'tomas')
ORD = ['pluma', 'mordida', 'hilo', 'vacia', 'libreta', 'renglon', 'firmas', 'marco', 'recado', 'expertos', 'sala', 'cojin', 'placa']; INI = [0] + [E[k] for k in ORD[1:]] + [E['fin']]
s01 = lambda t, a, b: (lambda u: u * u * (3 - 2 * u))(min(max((t - a) / (b - a), 0), 1))
@functools.lru_cache(4)
def llave(n, u):
    b = w / TM / f'{n}_{u}'; I = OpenEXR.File(str(b) + '.exr', separate_channels=False).channels()['RGB'].pixels.astype(np.float32); c = [q for q in OpenEXR.File(str(b) + '_pos.exr', separate_channels=True).parts if 'Position' in q.name()][0].channels; P = np.stack([c['ViewLayer.Position.' + q].pixels for q in 'XYZ'], 2).astype(np.float32)
    h, a = I.shape[:2]; p, q, f = cam(n, float(u)); r, up, fw = ejes(p, q); Z = (P - p.astype(np.float32)) @ fw.astype(np.float32); Z = np.where((np.abs(P).sum(2) < 1e-6) | (Z < 1), 3000, Z).astype(np.float32); R = max(2, round(10 * a / 1080)); Zm = cv2.erode(Z, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * R + 1, 2 * R + 1))); Z = np.where(Zm < .93 * Z, Zm, Z)  # la orilla suave de cada objeto viaja con el objeto
    return I, Z, (p, r, up, fw, f * a / 1080)
@functools.lru_cache(None)
def us(n): return sorted({f.name[len(n) + 1:-4] for f in (w / TM).glob(f'{n}_[0-9.]*.exr') if 'pos' not in f.name}, key=float)
@nb.njit(cache=True, fastmath=True)
def riega(Z, A, B, h, w, Zt):  # profundidad de la llave vista desde la camara nueva
    pa, ra, ua, wa, fa = A; pb, rb, ub, wb, fb = B; H0, W0 = Z.shape
    for y in range(H0):
        for x in range(W0):
            z = Z[y, x]; cx = (x + .5 - W0 / 2) / fa * z; cy = (H0 / 2 - y - .5) / fa * z; dx = pa + ra * cx + ua * cy + wa * z - pb; zz = (dx * wb).sum()
            if zz < 1: continue
            X = (dx * rb).sum() / zz * fb + w / 2 - .5; Y = h / 2 - (dx * ub).sum() / zz * fb - .5; i, j = int(np.floor(X)), int(np.floor(Y))
            for q in (0, 1):
                for p in (0, 1):
                    if 0 <= i + p < w and 0 <= j + q < h and zz < Zt[j + q, i + p]: Zt[j + q, i + p] = zz
@nb.njit(cache=True, fastmath=True)
def busca(Zt, B, A, Z, mx, my, V):  # donde cae cada pixel nuevo en la llave, y si la llave lo ve
    pa, ra, ua, wa, fa = A; pb, rb, ub, wb, fb = B; h, w = Zt.shape; H0, W0 = Z.shape
    for y in range(h):
        for x in range(w):
            z = Zt[y, x]; cx = (x + .5 - w / 2) / fb * z; cy = (h / 2 - y - .5) / fb * z; d = pb + rb * cx + ub * cy + wb * z - pa; zz = (d * wa).sum(); X = (d * ra).sum() / zz * fa + W0 / 2 - .5; Y = H0 / 2 - (d * ua).sum() / zz * fa - .5; mx[y, x] = X; my[y, x] = Y; i, j = int(round(X)), int(round(Y)); V[y, x] = 0.
            if 0 <= i < W0 and 0 <= j < H0:
                e = min(abs(Z[max(j - 1, 0), i] - zz), abs(Z[min(j + 1, H0 - 1), i] - zz), abs(Z[j, i] - zz), abs(Z[j, max(i - 1, 0)] - zz), abs(Z[j, min(i + 1, W0 - 1)] - zz)) / zz; V[y, x] = 1. if e < .012 else 0.
def tapa(num, den, Zt, Fd=None):  # lo que ninguna llave ve se rellena con vecinos de su misma profundidad (paredes y mesas lisas), nunca con el objeto de enfrente
    ok = den > 2e-4; I = (num / np.maximum(den, 1e-9)[..., None]).astype(np.float32); O = I.copy(); z = np.log(Zt); liso = Fd is not None; bien = ok
    if liso: R = max(2, round(12 * Zt.shape[1] / 1080)); fd = Zt > .93 * cv2.erode(Fd, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * R + 1, 2 * R + 1))); bien = ok & ~(fd & (np.abs(Zt / Fd - 1) > .07)); z = np.where(fd & ~ok, np.log(Fd), z)  # junto a la orilla de la mesa manda la geometria
    q = np.floor(z / .3)
    for c in np.unique(q[~ok]):
        hi = (c + 1) * .3; m = ~ok & (q == c); p = np.where(bien & (z > hi - .36) & (z < hi + .06), np.exp((z - hi) * 10), 0).astype(np.float32); ke = max(3, int(11 * Zt.shape[1] / 1080)) if liso and hi > np.log(130) else 3; p2 = cv2.erode(p, np.ones((ke, ke), np.uint8)); p = p2 if p2.sum() > 50 else p; pI, pk = [I * p[..., None]], [p]
        while min(pk[-1].shape) > 4: sz = (pk[-1].shape[1] // 2, pk[-1].shape[0] // 2); pI.append(cv2.resize(pI[-1], sz, interpolation=cv2.INTER_AREA)); pk.append(cv2.resize(pk[-1], sz, interpolation=cv2.INTER_AREA))
        x = pI[-1] / np.maximum(pk[-1], 1e-20)[..., None]
        for a, k in zip(pI[-2::-1], pk[-2::-1]): x = cv2.resize(x, (k.shape[1], k.shape[0]), interpolation=cv2.INTER_LINEAR); e = 1e-7; x = (a + x * e) / (k + e)[..., None]
        O[m] = x[m]
    return O
MES = dict(pluma=(-17, 48, -11, 25, 130), libreta=(-23, 23, -13, 28, 130), marco=(-24, 24, -14, 26, 110), expertos=(-24, 24, -14, 26, 70), cojin=(-23, 23, -20, 20, 130)); MES.update(mordida=MES['pluma'], hilo=MES['pluma'], vacia=MES['pluma'], renglon=MES['libreta'], firmas=MES['libreta'], recado=MES['marco'], placa=MES['cojin'])
def fondo(n, p, r, up, fw, f, h, a):  # distancia a la mesa o a la pared, por geometria
    x0, x1, y0, y1, yp = MES[n]; y, x = np.mgrid[:h, :a]; d = r * ((x + .5 - a / 2) / f)[..., None] + up * ((h / 2 - y - .5) / f)[..., None] + fw; Z = (yp - p[1]) / d[..., 1]; Z = np.where(Z > 0, Z, 1e9)
    with np.errstate(divide='ignore', invalid='ignore'):
        t = -p[2] / d[..., 2]; X, Y = p[0] + d[..., 0] * t, p[1] + d[..., 1] * t; Z = np.where((t > 0) & (X > x0) & (X < x1) & (Y > y0) & (Y < y1) & (t < Z), t, Z)
        t = (y0 - p[1]) / d[..., 1]; X, V = p[0] + d[..., 0] * t, p[2] + d[..., 2] * t; Z = np.where((t > 0) & (X > x0) & (X < x1) & (V < 0) & (t < Z), t, Z)
    return Z.astype(np.float32)
def vista(n, u, esc):
    """imagen lineal y posicion en el mundo desde la camara exacta de este cuadro"""
    h, a = int(H * esc), int(W * esc); L = us(n); v = [float(x) for x in L]; i = max(0, min(np.searchsorted(v, u) - 1, len(v) - 2)); ks = [L[i], L[i + 1]] if len(L) > 1 else [L[0]]; k = min(max((u - v[i]) / (v[i + 1] - v[i]), 0), 1) if len(L) > 1 else 0
    ex = [x for x in L if abs(float(x) - u) < 2e-5]
    if ex and esc == 1 and n != 'sala':  # este cuadro ya esta dibujado tal cual: no se calcula nada
        I, Z, (p, r, up, fw, f) = llave(n, ex[0]); y, x = np.mgrid[:h, :a].astype(np.float32); return I, (p + r * ((x + .5 - a / 2) / f * Z)[..., None] + up * ((h / 2 - y - .5) / f * Z)[..., None] + fw * Z[..., None]).astype(np.float32)
    p, q, f = cam(n, u); r, up, fw = ejes(p, q); B = (p, r, up, fw, f * esc); Zt = np.full((h, a), 1e9, np.float32); K = [llave(n, x) for x in ks]
    for j in ([0, 1] if k < .5 else [1, 0])[:len(K)]:
        Zk = np.full((h, a), 1e9, np.float32); riega(K[j][1], K[j][2], B, h, a, Zk)
        if Zt.min() > 1e8: Zt, j0 = Zk, j; continue
        mx, my, V = (np.empty((h, a), np.float32) for _ in range(3)); busca(np.minimum(Zk, 1e6).astype(np.float32), B, K[j0][2], K[j0][1], mx, my, V); H0, W0 = K[j0][1].shape; e = 14 * W0 / 1080; fu = (mx < e) | (my < e) | (mx > W0 - e) | (my > H0 - e)  # lo cercano que la otra llave ya no alcanza a encuadrar
        Zt = np.where((Zt > 1e8) | ((Zk < .95 * Zt) & fu), Zk, Zt)
    m = Zt > 1e8
    if n != 'sala' and m.any(): Zt = np.where(m, fondo(n, p, r, up, fw, f * esc, h, a), Zt); m = Zt > 1e8
    while m.any():
        Zd = np.where(m, 0, Zt); Zd = cv2.dilate(Zd, np.ones((3, 3), np.uint8)); Zt = np.where(m & (Zd > 0), Zd, Zt); m2 = Zt > 1e8
        if m2.sum() == m.sum(): Zt[m2] = 3000; break
        m = m2
    Zt = cv2.medianBlur(Zt, 3); num = np.zeros((h, a, 3), np.float32); den = np.zeros((h, a), np.float32); mx, my, V = (np.empty((h, a), np.float32) for _ in range(3))
    for (I, Z, A), g in zip(K, ([1 - k, k] if len(K) > 1 else [1])):
        busca(Zt, B, A, Z, mx, my, V); c = np.maximum(cv2.remap(I, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0); g = (g + .0005) * cv2.erode(V, np.ones((3, 3), np.uint8)) + 1e-7 * V; num += c * g[..., None]; den += g
    Zc = Zt
    if n == 'sala': R = max(2, round(10 * esc)); Zc = cv2.dilate(Zt, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * R + 1, 2 * R + 1)))  # silueta real, para que las luces no dejen borde
    y, x = np.mgrid[:h, :a].astype(np.float32); cx = (x + .5 - a / 2) / (f * esc) * Zc; cy = (h / 2 - y - .5) / (f * esc) * Zc; P = p.astype(np.float32) + r.astype(np.float32) * cx[..., None] + up.astype(np.float32) * cy[..., None] + fw.astype(np.float32) * Zc[..., None]; return tapa(num, den, Zt, None if n == 'sala' else fondo(n, p, r, up, fw, f * esc, h, a)).astype(np.float32), P
Fo = lambda n, s: ImageFont.truetype(str(AQ / 'fuentes' / (n + '.ttf')), int(s))
@functools.lru_cache(None)
def ficha(id_, esc):
    x = F[id_]; tx, k = x['tx'], x['k']; S = 2 * esc; fo = Fo('Jost-500', 53 * S); fn = Fo('Jost-500', 58 * S); lin = tx.split('\n'); an = max(fo.getlength(l) for l in lin); mi = 100 * S if k else 0; wd, hg = int(an + mi + 64 * S), int(len(lin) * 66 * S + 44 * S); I = Image.new('RGB', (wd, hg), (247, 245, 240)); d = ImageDraw.Draw(I)
    if k: d.rectangle([0, 0, 84 * S, hg], fill=(33, 34, 37)); d.text((42 * S, hg / 2 + 20 * S), str(k), font=fn, fill=(222, 178, 98), anchor='ms')
    for i, l in enumerate(lin): d.text(((116 if k else 32) * S, (66 * i + 72) * S), l, font=fo, fill=(26, 27, 30), anchor='ls')
    return np.asarray(I.resize((wd // 2, hg // 2), Image.LANCZOS), np.float32) / 255
def pega(B, I, x, y, a=1.): h, w_ = I.shape[:2]; B[y:y + h, x:x + w_] = B[y:y + h, x:x + w_] * (1 - a) + I * a
@functools.lru_cache(1)
def logo(): I = Image.open(AQ.parents[2] / 'marca/logo-checkonoff.png').convert('RGBA'); return np.asarray(I, np.float32) / 255
PZ = {1: (-50, 330), 2: (-85, 140), 3: (95, 150), 4: (20, 0)}
def cuadro(t, esc=1.):
    i = max(j for j in range(len(ORD)) if t >= INI[j] - 1e-6); n = ORD[i]; a, b = INI[i], INI[i + 1]; b = E['logo'] if n == 'placa' else b; u = min((t - a) / (b - a), 1); A, P = vista(n, u, esc); ex = 1.
    if n == 'pluma': ex = .92 + .10 * s01(t, .0, .5)
    if n == 'libreta':
        d = t - E['foco']; ex = .06 if d < 0 else (1.3 if d < .04 else .4 if d < .085 else .4 + .75 * s01(d, .085, .20))
    if n in ('renglon', 'firmas'):
        c, s = np.cos(np.radians(32)), np.sin(np.radians(32)); v = (P[..., 1] + 1.2) * s + (P[..., 2] - 6.2) * c; fila = (21 - v - 4.0) / 1.825; hoja = (np.abs(P[..., 0]) < 8.6) & (v > .1) & (v < 21.3)  # fila 0 = Turno 1
        if n == 'renglon': q = -1.0 + 9.4 * s01(t, a, b + .1); g = np.exp(-(np.abs(fila - .5 - q) / 1.05) ** 4); lz = .30 + .85 * g
        else:
            k = sum(t >= x for x in E['cuenta']); T = s01(t, E['cuenta'][-1] + .12, E['cuenta'][-1] + .42); lz = np.where(fila < 0, .45, np.where(fila < k, .92, .26)).astype(np.float32); act = np.clip(1 - (t - E['cuenta'][max(k, 1) - 1]) / .3, 0, 1) if k else 0; lz = lz + np.where((fila >= k - 1) & (fila < k), .25 * act, 0); lz = lz * (1 - T) + T
        lz = np.where(hoja, lz, .45 if n == 'renglon' else .45 + .55 * T).astype(np.float32); A = A * cv2.GaussianBlur(lz, (0, 0), 7 * esc)[..., None]
    if n == 'expertos':
        from expertos import sombra, PX
        M = sombra(t - a + 2, E['reloj'] - a + 2); p, q, f = cam(n, u); r, up, fw = ejes(p, q); h, a_ = A.shape[:2]; y, x = np.mgrid[:h, :a_]; d = r * ((x + .5 - a_ / 2) / f / esc)[..., None] + up * ((h / 2 - y - .5) / f / esc)[..., None] + fw; Q = p + d * ((70 - p[1]) / d[..., 1])[..., None]; X = (Q[..., 0] + 80) * PX; Y = (110 - Q[..., 2]) * PX
        R = max(2, round(10 * esc)); ob = cv2.erode((P[..., 1] < 62).astype(np.float32), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * R + 1, 2 * R + 1))); m = cv2.remap(M, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR) * (1 - cv2.GaussianBlur(ob, (0, 0), 1.)); A = A * (1 - .74 * m[..., None])
    if n == 'sala':
        ex = 1.5
        g = {k: np.exp(-(((P[..., 0] - x) / 62) ** 2 + ((P[..., 1] - y + 10) / 58) ** 2)) + 1e-9 for k, (x, y) in PZ.items()}; pared = np.clip((P[..., 1] - 440) / 60, 0, 1); ap = [1 - s01(t, q, q + .10) for q in E['apaga']]; on = {1: .10 + .90 * ap[0], 2: .10 + .90 * ap[1], 3: .10 + .90 * ap[2], 4: 1.}; f = sum(g[k] * on[k] for k in g) / sum(g.values()); f = cv2.GaussianBlur(f.astype(np.float32), (0, 0), 1.2 * esc) * (1 - pared) + pared * (.22 + .78 * ap[0]); A = A * f[..., None].astype(np.float32)
    if n in ('hilo', 'vacia'): ex = .70
    if n == 'cojin': ex = .85 + .15 * s01(t, a, a + .5)
    I = revela(A, ex).astype(np.float32); h, w_ = I.shape[:2]; y, x = np.mgrid[:h, :w_]; I *= (1 - .16 * (((x / w_ - .5) * 1.5) ** 2 + (y / h - .5) ** 2) ** 1.0 * 1.6)[..., None]
    I += (np.random.default_rng(int(round(t * FPS))).normal(0, .009, (h, w_, 1)) * (1 - .5 * I)).astype(np.float32)
    for j, (id_, z) in enumerate(F.items()):
        sig = list(F.values())[j + 1]['t'] - .06 if j + 1 < len(F) else 1e9; fin = min(z['f'] + .55, sig, next((q for q in INI if q > z['f'] + .02), 1e9))
        if id_ in ('05', '07', '08'): continue  # ya lo dicen la placa y la servilleta
        if z['t'] - .06 <= t < fin:
            C = ficha(id_, esc); al = min(1, (t - z['t'] + .06 + 1 / FPS) / .12); pega(I, C, int(70 * esc), int((1412 - (1 - al) * 10) * esc) - C.shape[0], al)
    if n == 'placa':  # patrocinador de la sala: logo oficial a su tamaño original, 319 px, quieto
        al = s01(t, E['logo'], E['logo'] + .16); G = logo(); fo = Fo('Jost-500', 46 * esc); L_ = Image.new('L', (w_, int(80 * esc)), 0); ImageDraw.Draw(L_).text((w_ / 2 - 30 * esc, 55 * esc), 'Sala patrocinada por', font=fo, fill=255, anchor='ms'); m = np.asarray(L_, np.float32)[..., None] / 255 * al; y0 = int(1020 * esc); I[y0:y0 + m.shape[0]] = I[y0:y0 + m.shape[0]] * (1 - m) + .11 * m
        if esc != 1: G = cv2.resize(G, None, fx=esc, fy=esc, interpolation=cv2.INTER_AREA)
        gh, gw = G.shape[:2]; y0, x0 = int(1108 * esc), int(510 * esc) - gw // 2; m = G[..., 3:] * al; I[y0:y0 + gh, x0:x0 + gw] = I[y0:y0 + gh, x0:x0 + gw] * (1 - m) + G[..., :3] * m
    return np.uint8(np.clip(I, 0, 1) * 255 + .5)
def tramo(a):
    n0, n1, sal = a; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{int(W * ESC)}x{int(H * ESC)}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-threads', '1', '-preset', 'medium', '-crf', '19', '-maxrate', '13M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', sal], stdin=subprocess.PIPE)
    for k in range(n0, n1): p.stdin.write(cuadro(k / FPS, ESC).tobytes())
    p.stdin.close(); p.wait(); return sal
if __name__ == '__main__':
    ESC = float(os.environ.get('ESC', 1)); ts = [float(x) for x in sys.argv[2:]]
    if ts:
        for t in ts: Image.fromarray(cuadro(t, ESC)).save(w / f'c_{t:06.2f}.png')
    else:
        N = int(round(E['fin'] * FPS)); lim = [0, N // 2, N]; os.makedirs(w / 'partes', exist_ok=True); J = [(lim[i], lim[i + 1], str(w / f'partes/p{i}.mp4')) for i in range(2)]
        with mp.get_context('fork').Pool(2) as Q: R = Q.map(tramo, J, 1)
        open(w / 'partes/l.txt', 'w').write(''.join(f"file '{x}'\n" for x in R)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(w / 'partes/l.txt'), '-i', str(w / 'mezcla.wav'), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(w / 'reel.mp4')], check=True)
