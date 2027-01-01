"""Arma 'El minutito'. python reel.py <p3d> <trabajo> <salida.mp4> [logo]. Usa la toma terminada (carpeta toma/<id>_0001.png) o, si no existe, su caja gris fija."""
import sys, json, pathlib, subprocess, os, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = pathlib.Path(__file__).resolve().parent; P3, TR, SAL = sys.argv[1:4]; J = json.load(open(f'{TR}/tiempos.json')); T = J['tomas']; D = J['dur']; W, H, FPS = 1080, 1920, 30
F = lambda n, s: ImageFont.truetype(str(A / f'fuentes/{n}.ttf'), s); SU, TI = 'Gabarito-600', 'YoungSerif-400'; CREMA, GUINDA, MAIZ = (250, 241, 224), (110, 24, 34), (246, 196, 104)
SUBS = [('e1', 'e', ['¿Me ayudas con una', 'charolita?', 'Es un minutito.'], (0, 4, 5)), ('a1', 'a', ['...Va.'], (0,)), ('e2', 'e', ['Y esa ollita,', 'ya que estás ahí.'], (0, 3)), ('a2', 'a', ['¿Ahora sí?'], (0,)), ('e3', 'e', ['Ahora sí.', 'Descansa.'], (0, 2)), ('e4', 'e', ['Oye, ¿y estas', 'horas extra?'], (0, 3)), ('a3', 'a', ['Los minutitos, jefe.'], (0,))]
fr = {x['id']: x for x in J['frases']}; L = []
GR = [('e1',), ('a1',), ('e2',), ('a2', 'e3'), ('e4', 'a3')]  # renglones que conviven en pantalla
for g in GR:
    R = [(r, q, fr[k]['w'][i]['t'] - .06) for k, q, rs, ix in SUBS if k in g for r, i in zip(rs, ix)]; fin = fr[g[-1]]['t'] + fr[g[-1]]['d'] + .55; L.append((R, R[0][2], fin))
tk = list(T); ini = list(T.values()) + [D]
def texto(I, xy, s, f, c, anc='la', sombra=170):
    S = Image.new('L', I.size, 0); ImageDraw.Draw(S).text(xy, s, font=f, fill=sombra, anchor=anc); S = S.filter(ImageFilter.GaussianBlur(9)); I.paste((18, 8, 6), (0, 0), S.point(lambda v: min(int(v * 1.5), 205))); ImageDraw.Draw(I).text(xy, s, font=f, fill=c, anchor=anc)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VI = (1 - .30 * np.clip(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H * .45) / (H * .68)) ** 2, 0, 1) ** 1.5)[..., None]; rg = np.random.default_rng(0)
def acaba(B):
    """mismo acabado que compone.py: brillo de las luces, orillas oscuras, contraste y grano"""
    G = (B.astype(np.float32) / 255) ** 2.2; br = np.clip(G - .62, 0, 1); G = (G + .30 * cv2.GaussianBlur(br, (0, 0), 28) + .16 * cv2.GaussianBlur(br, (0, 0), 7)) * VI; x = np.clip(G, 0, 1) ** (1 / 2.2); x = x + (x - .5) * .05 * (1 - abs(2 * x - 1)); g = cv2.GaussianBlur(rg.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .7)[..., None]; return np.clip((x + g * .016 * (1 - .6 * x)) * 255, 0, 255).astype(np.uint8)
CORTE = dict(t5=(.38, .94, .0, .70, 'm5', 1), t6=(.44, .88, .54, 1., 'm6', 30)); PLACA = {}
def fija(k, u, n):
    """placa de un solo render, con la franja del mandil en movimiento y un acercamiento muy lento"""
    if k not in PLACA: PLACA[k] = cv2.imread(f"{P3}/fx/{k}_{30 if k == 't6' else 1:04d}.png").astype(np.float32)
    B = PLACA[k]
    if k in CORTE:
        x0, x1, y0, y1, c, _ = CORTE[k]; q = cv2.imread(f'{P3}/fx/{c}_{n + 1:04d}.png').astype(np.float32); X0, X1, Y0, Y1 = round(x0 * W), round(x1 * W), round((1 - y1) * H), round((1 - y0) * H); q = cv2.resize(q, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_CUBIC); q = q + (.45 if k == 't5' else .1) * (q - cv2.GaussianBlur(q, (0, 0), 1.3)); m = np.ones(q.shape[:2], np.float32); f = 26
        m *= np.clip(np.minimum(np.arange(X1 - X0), np.arange(X1 - X0)[::-1]) / f, 0, 1)[None]; a = np.arange(Y1 - Y0); v = np.ones(len(a)); v = np.minimum(v, a / f) if Y0 > 0 else v; v = np.minimum(v, a[::-1] / f) if Y1 < H else v; m = (m * v[:, None])[..., None]; B = B.copy(); B[Y0:Y1, X0:X1] = B[Y0:Y1, X0:X1] * (1 - m) + q * m
    if k != 't7': z = 1 + .022 * u; B = cv2.warpAffine(B, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * .42 * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return acaba(np.clip(B, 0, 255))
def base(k, u, n):
    p = f'{P3}/toma/{k}_{n + 1:04d}.png'
    if not os.path.exists(p) and os.path.exists(f'{P3}/toma/{k}_0001.png'): p = max(str(x) for x in pathlib.Path(f'{P3}/toma').glob(k + '_*.png'))
    return cv2.imread(p) if os.path.exists(p) else fija(k, u, n)
LG = Image.open(sys.argv[4] if len(sys.argv) > 4 else A.parents[1] / 'marca/logo-checkonoff.png').convert('RGBA'); LG = LG.crop(LG.getbbox()); LG = LG.resize((310, round(310 * LG.height / LG.width)), Image.LANCZOS); print('logo', LG.size)
def gis(I, xy, s, f, c, av, sem):
    """letra de gis: se come con la textura del pizarron y se escribe de izquierda a derecha"""
    M = Image.new('L', I.size, 0); ImageDraw.Draw(M).text(xy, s, font=f, fill=255, anchor='mm'); b = M.getbbox(); m = np.asarray(M.filter(ImageFilter.GaussianBlur(.8)), np.float32) / 255; r = np.random.default_rng(sem); g = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.1); g = g / g.std(); g2 = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 9, sigmaY=3); g2 = g2 / g2.std(); m = m * np.clip(.86 + .17 * g + .10 * g2, .25, 1); co = b[0] + (b[2] - b[0] + 30) * av; m = m * np.clip((co - np.arange(W)) / 14, 0, 1)[None]; h = cv2.GaussianBlur(m, (0, 0), 7) * .10; B = np.asarray(I, np.float32); m = np.clip(m + h, 0, 1)[..., None]; return Image.fromarray(np.clip(B * (1 - m) + np.array(c, np.float32) * m, 0, 255).astype(np.uint8))
sale = lambda t, a, d=.18: float(np.clip((t - a) / d, 0, 1))
VELO = {}
def velo(I, caja, o=.50):
    """sombra amplia detras de las letras: se leen sobre la filipina y el azulejo claro"""
    if caja not in VELO: m = np.zeros((H // 8, W // 8), np.float32); x0, y0, x1, y1 = [c // 8 for c in caja]; m[max(y0, 0):y1, max(x0, 0):x1] = 1; VELO[caja] = cv2.resize(cv2.GaussianBlur(m, (0, 0), 5.5, borderType=cv2.BORDER_REPLICATE), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return Image.fromarray((np.asarray(I, np.float32) * (1 - o * VELO[caja] * np.array([.90, .96, 1.], np.float32))).astype(np.uint8))
def cuadro(n):
    t = n / FPS; i = max(j for j in range(len(tk)) if ini[j] <= t + 1e-6); k = tk[i]; u = (t - ini[i]) / (ini[i + 1] - ini[i]); B = base(k, u, n - round(ini[i] * FPS))
    if k == 't5': o = sale(t, T['t5'] + 3.32, .12); B = np.clip(B * (1 - o * np.array([.52, .62, .70])), 0, 255).astype(np.uint8)  # apaga la luz
    I = Image.fromarray(B[..., ::-1].copy())
    if k == 't1': texto(I, (70, 300), 'Salida: 6:00', F(TI, 104), CREMA)
    if k == 't5':
        a = T['t5'] + .9; b = T['t5'] + 2.55
        if t >= a: I = velo(I, (0, 270, W, 400 if t < b else 520), .55); f = F(TI, 78); texto(I, (70, 300), 'El minutito: ', f, CREMA); texto(I, (70 + f.getlength('El minutito: '), 300), '25 minutos.', f, MAIZ)
        if t >= b: f = F(TI, 78); texto(I, (70, 420), '6 días = ', f, CREMA); texto(I, (70 + f.getlength('6 días = '), 420), '2 horas y media', f, MAIZ)
    if k == 't7':
        for j, r in enumerate(('¿A qué hora', 'salió de', 'verdad?')):
            av = sale(t, T['t7'] + .12 + j * .36, .36)
            if av > 0: I = gis(I, (540, 490 + j * 168), r, F(TI, 138), CREMA if j < 2 else MAIZ, av, j)
        I.paste(LG, (540 - LG.width // 2, 1233 - LG.height // 2), LG)
    for R, a, b in L:
        if a <= t < b and k != 't7' and b - ini[i] > .35:  # sin restos de subtitulo despues de un corte
            V = [r for r in R if t >= r[2]]; y = 1404 if k != 't6' else 880; w_ = max(F(SU, 66).getlength(r[0]) for r in V) if V else 0; I = velo(I, (30, y - 66 - 82 * (len(V) - 1), int(100 + w_), y + 26)) if V else I  # en t6 los recibos quedan libres
            for j, (s, q, t0) in enumerate(reversed(V)): texto(I, (70, y - j * 82), s, F(SU, 66), CREMA if q == 'a' else MAIZ, 'ls')
    return I
if __name__ == '__main__':
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', f'{TR}/mezcla.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', str(D), '-movflags', '+faststart', SAL], stdin=subprocess.PIPE)
    for n in range(round(D * FPS)): p.stdin.write(cuadro(n).tobytes())
    p.stdin.close(); sys.exit(p.wait())
