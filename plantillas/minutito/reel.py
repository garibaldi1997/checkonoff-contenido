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
cache = {}
def base(k, u, n):
    p = f'{P3}/toma/{k}_{n + 1:04d}.png'
    if not os.path.exists(p) and os.path.exists(f'{P3}/toma/{k}_0001.png'): p = max(str(x) for x in pathlib.Path(f'{P3}/toma').glob(k + '_*.png'))
    if os.path.exists(p): return cv2.imread(p)
    if k == 't7': k = 't6'
    q = f'{P3}/caja/caja_{k}.png'
    if k not in cache: cache[k] = cv2.resize(cv2.imread(q), (W, H), interpolation=cv2.INTER_CUBIC)
    z = 1 + .035 * u; M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]); return cv2.warpAffine(cache[k], M, (W, H), borderMode=cv2.BORDER_REPLICATE)
LG = Image.open(sys.argv[4] if len(sys.argv) > 4 else A.parents[1] / 'marca/logo-checkonoff.png').convert('RGBA'); LG = LG.crop(LG.getbbox()); LG = LG.resize((320, round(320 * LG.height / LG.width)), Image.LANCZOS)
sale = lambda t, a, d=.18: float(np.clip((t - a) / d, 0, 1))
def cuadro(n):
    t = n / FPS; i = max(j for j in range(len(tk)) if ini[j] <= t + 1e-6); k = tk[i]; u = (t - ini[i]) / (ini[i + 1] - ini[i]); B = base(k, u, n - round(ini[i] * FPS))
    if k == 't7': B = (cv2.GaussianBlur(B, (0, 0), 22) * .30 + np.array(GUINDA[::-1]) * .62).clip(0, 255).astype(np.uint8)
    I = Image.fromarray(B[..., ::-1].copy())
    if k == 't1': texto(I, (70, 300), 'Salida: 6:00', F(TI, 132), CREMA)
    if k == 't5':
        a = T['t5'] + .9; b = T['t5'] + 2.55
        if t >= a: texto(I, (70, 300), 'El minutito:', F(TI, 96), CREMA); texto(I, (70, 408), '25 minutos.', F(TI, 132), MAIZ)
        if t >= b: texto(I, (70, 590), '6 días = 2 horas y media', F(TI, 74), CREMA)
    if k == 't7':
        d = ImageDraw.Draw(I); f = F(TI, 118)
        for j, r in enumerate(('¿A qué hora', 'salió de', 'verdad?')): d.text((90, 560 + j * 136), r, font=f, fill=CREMA if j < 2 else MAIZ)
        if t >= D - 2.25: d.rounded_rectangle((90, 1090, 90 + 320 + 72, 1090 + LG.height + 64), 26, fill=(255, 255, 255)); I.paste(LG, (126, 1122), LG)
    for R, a, b in L:
        if a <= t < b:
            V = [r for r in R if t >= r[2]]; y = 1404
            for j, (s, q, t0) in enumerate(reversed(V)): texto(I, (70, y - j * 82), s, F(SU, 66), CREMA if q == 'a' else MAIZ, 'ls')
    return I
if __name__ == '__main__':
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', f'{TR}/mezcla.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', str(D), '-movflags', '+faststart', SAL], stdin=subprocess.PIPE)
    for n in range(round(D * FPS)): p.stdin.write(cuadro(n).tobytes())
    p.stdin.close(); sys.exit(p.wait())
