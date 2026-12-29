"""Placas, hoja de firmas, servilleta y cartelas del museo. python texturas.py <salida>"""
import sys, pathlib, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import splprep, splev
from scipy.ndimage import gaussian_filter as gf
AQ = pathlib.Path(__file__).resolve().parent; O = pathlib.Path(sys.argv[1]); O.mkdir(parents=True, exist_ok=True); rg = np.random.default_rng(8)
F = lambda n, s: ImageFont.truetype(str(AQ / 'fuentes' / (n + '.ttf')), s)
def ruido(h, w, s, k=1): a = gf(rg.normal(size=(h // k + 1, w // k + 1)), s / k); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC); return (a - a.mean()) / a.std()
# --- placas: mascara de letra (blanco = grabado)
def placa(n, w, h, renglones, px=60):
    """w,h en cm; renglones = [(texto, fuente, alto en cm, y en cm desde arriba, x0 o None=centrado)]"""
    I = Image.new('L', (int(w * px), int(h * px)), 0); d = ImageDraw.Draw(I)
    for t, f, a, y, x in renglones:
        if t[:1] == '_': d.rectangle([x * px, y * px, (x + float(t[1:])) * px, (y + a) * px], fill=255); continue
        fo = F(f, int(a * px)); d.text((w * px / 2 if x is None else x * px, y * px), t, font=fo, fill=255, anchor='ms' if x is None else 'ls')
    I.save(O / f'{n}.png')
placa('p1', 15, 5, [('Pluma con estambre', 'Jost-500', 1.62, 2.45, None), ('Siglo XXI', 'Jost-400', 1.25, 4.05, None)], 110)
placa('p2', 17, 5, [('Libreta de asistencia', 'Jost-500', 1.62, 2.45, None), ('Recuperada', 'Jost-400', 1.25, 4.05, None)], 100)
placa('p3', 17, 5, [('Recado en servilleta', 'Jost-500', 1.62, 2.45, None), ('Técnica: pluma y café', 'Jost-400', 1.25, 4.05, None)], 100)
placa('p4', 30, 17, [('Donación de:', 'Jost-500', 3.0, 4.6, 2.2), ('_25.6', '', .09, 8.1, 2.2), ('Recibimos libretas', 'Jost-400', 2.55, 11.7, 2.2), ('de lunes a sábado.', 'Jost-400', 2.55, 14.9, 2.2)], 66)
placa('muro', 200, 60, [('Museo de la', 'Jost-500', 28, 24, None), ('Asistencia', 'Jost-500', 28, 52, None)], 10)
C = Image.new('RGB', (1500, 900), (244, 241, 234)); d = ImageDraw.Draw(C); d.text((110, 390), 'Libreta:', font=F('Jost-500', 250), fill=(34, 34, 36), anchor='ls'); d.text((110, 690), 'no localizada', font=F('Jost-400', 210), fill=(34, 34, 36), anchor='ls'); C.save(O / 'cartela.png')
# --- hoja: nueve renglones, una sola mano
W, H = 2560, 3360; S = 160  # 16 x 21 cm, 160 px por cm
base = np.ones((H, W, 3)) * (.945, .925, .865); base *= (1 + .012 * ruido(H, W, 260, 8) + .010 * ruido(H, W, 1.2))[..., None]
tinta = np.zeros((H, W), np.float32)
G = np.array([(0, .15), (.10, .62), (.30, 1.0), (.40, .78), (.24, .30), (.10, -.02), (.02, .30), (.30, .52), (.50, .42), (.55, .16), (.64, .40), (.70, .14), (.80, .40), (.87, .12), (.97, .50), (1.06, .98), (1.15, .80), (1.06, .22), (1.03, -.34), (.90, -.42), (1.02, .02), (1.32, .30), (1.44, .16), (1.55, .28), (1.72, .22), (1.98, .42), (1.55, .02), (.70, -.16), (.18, -.20), (.60, -.30), (1.72, -.10), (2.12, .06)])
def firma(x, y, a, sem):
    r = np.random.default_rng(sem); p = G + r.normal(0, .017, G.shape); p[:, 0] += .05 * (p[:, 1]) * r.normal(); th = r.normal(0, .022); p = p @ np.array([[np.cos(th), np.sin(th)], [-np.sin(th), np.cos(th)]]) * (1 + r.normal(0, .025))
    tck, _ = splprep(p.T, s=0, k=3); u = np.linspace(0, 1, 2600); X, Y = splev(u, tck); v = np.hypot(np.gradient(X), np.gradient(Y)); v = gf(v / v.mean(), 12); g = np.clip(8.6 - 2.3 * v, 4.2, 9) * (1 + .1 * gf(r.normal(size=2600), 30) * 6)
    trazo(x + np.array(X) * a, y - np.array(Y) * a * .43, g * 1.18)
def trazo(X, Y, g):
    P = np.stack([X, Y], 1); q = 16
    for i in range(len(P) - 1): cv2.line(tinta, tuple(int(c) for c in np.round(P[i] * q)), tuple(int(c) for c in np.round(P[i + 1] * q)), 1., max(1, int(round(g[i]))), cv2.LINE_AA, 4)
def letra(t, x, y, fo, giro=0, dst=None):
    I = Image.new('L', (W, H), 0); ImageDraw.Draw(I).text((x, y), t, font=fo, fill=255, anchor='ls'); a = np.asarray(I, np.float32) / 255
    if giro: a = cv2.warpAffine(a, cv2.getRotationMatrix2D((float(x), float(y)), float(giro), 1), (W, H))
    return a
Y0, DY = 640, 292; imp = np.zeros((H, W), np.float32); fo = F('GochiHand', 176)
for i in range(10): cv2.line(imp, (215, Y0 + i * DY), (W, Y0 + i * DY), .75, 5, cv2.LINE_AA)
for x in (870, 1310): cv2.line(imp, (x, 380), (x, Y0 + 9 * DY), .75, 5, cv2.LINE_AA)
for t, x in (('Turno', 265), ('Entrada', 910), ('Firma', 1700)): imp = np.maximum(imp, letra(t, x, 575, F('Jost-500', 106)))
for i in range(9):
    y = Y0 + (i + 1) * DY; r = np.random.default_rng(100 + i); tinta = np.maximum(tinta, letra(f'Turno {i + 1}', 262 + r.integers(-10, 16), y - 74 + r.integers(-8, 8), fo, r.normal(0, .8))); tinta = np.maximum(tinta, letra('8:00', 925 + r.integers(-10, 16), y - 74 + r.integers(-8, 8), fo, r.normal(0, .8))); firma(1392 + r.integers(-10, 14), y - 104, 475, 40 + i)
tinta = np.clip(tinta, 0, 1); ray = np.clip(.90 + .10 * ruido(H, W, 1.6) + .05 * ruido(H, W, 30, 4), .45, 1); al = (gf(tinta, .9) * ray)[..., None]
ai = (gf(imp, .7) * .62)[..., None]; hoja = base * (1 - ai) + np.array((.30, .36, .42)) * ai
# huella de bota: la libreta anduvo por el piso
hu = np.zeros((H, W), np.float32); cx = 0
for k in range(12):
    a = 118 * (1.0 - .16 * np.cos(k / 11 * 2 * np.pi)) * (1 if k not in (7,) else 0); yy = k * 74
    if a: cv2.polylines(hu, [np.int32([(1200 - a, 1000 + yy), (1200, 1000 + yy - 46), (1200 + a, 1000 + yy)])], False, 1., 30, cv2.LINE_AA)
hu = cv2.warpAffine(hu, cv2.getRotationMatrix2D((1200, 1400), 34, 1.45) + np.array([[0, 0, 560], [0, 0, 1240]]), (W, H)); hu = gf(hu, 5) * np.clip(.55 + .5 * ruido(H, W, 24, 4) + .25 * ruido(H, W, 5), 0, 1.2)
hoja *= 1 - np.clip(hu, 0, 1)[..., None] * np.array((.16, .20, .27)); man = np.clip(ruido(H, W, 90, 4) - 1.3, 0, 1)[..., None]; hoja *= 1 - man * np.array((.05, .08, .13))
hoja = hoja * (1 - al) + np.array((.045, .085, .36)) * al
bo = np.ones((H, W)); yy, xx = np.mgrid[:H, :W]; e = np.minimum(np.minimum(W - xx, yy), H - yy); hoja *= (1 - .12 * np.exp(-e / 40.))[..., None] * np.array(1.)
Image.fromarray(np.uint8(np.clip(hoja, 0, 1) * 255)).save(O / 'hoja.png')
# --- servilleta 16.5 cm
N = 2640; s = np.ones((N, N, 3)) * (.965, .958, .94); s *= (1 + .010 * ruido(N, N, 1.6) + .008 * ruido(N, N, 14, 2))[..., None]
rel = np.zeros((N, N), np.float32)
for i in range(0, N, 40):  # orilla grabada
    for q in range(3):
        c = 70 + q * 44; j = i + (q % 2) * 20
        for p in ((j, c), (j, N - c), (c, j), (N - c, j)): cv2.circle(rel, p, 11, 1., -1, cv2.LINE_AA)
yy, xx = np.mgrid[:N, :N].astype(np.float32); an = np.arctan2(yy - 2010, xx - 1980); R = np.hypot(xx - 1980, (yy - 2010) * 1.02) + 7 * np.sin(an * 2 + 1) + 4 * np.sin(5 * an); f = np.clip(.62 + .38 * np.sin(an * 1 + .7) + .22 * np.sin(3 * an), .12, 1.1)
tex = np.clip(1 + .25 * ruido(N, N, 16, 2), .4, 1.6); anillo = (np.exp(-((R - 500) / 13) ** 2) * .85 + np.where(R < 500, np.exp(-(500 - R) / 46.) * .38, 0)) * f * tex + np.where(R < 497, .055, 0) * tex
for x, y, a in ((1130, 2330, 52), (1010, 2440, 24), (1230, 2470, 15), (2430, 1290, 20)): rr = np.hypot(xx - x, (yy - y) * 1.06) + a * .05 * np.sin(2 * np.arctan2(yy - y, xx - x) + a); anillo += np.clip((a - rr) / 5, 0, 1) * .30 + np.exp(-((rr - a) / 4.) ** 2) * .4
s *= 1 - np.clip(anillo, 0, 1)[..., None] * np.array((.38, .62, .86)); W, H = N, N; tinta = np.zeros((N, N), np.float32)
z = np.maximum.reduce([letra(t, x, y, F('HomemadeApple', 372), g) for t, x, y, g in (('Llegué a', 250, 720, 2.), ('las 8,', 380, 1190, 1.4), ('luego le', 270, 1690, 2.4), ('explico', 380, 2170, 1.2))]); z = cv2.dilate(z, cv2.getStructuringElement(2, (13, 13)))
a = (gf(z, 1.8) * np.clip(.93 + .07 * ruido(N, N, 2.4) + .05 * ruido(N, N, 30, 4), .5, 1))[..., None]; Image.fromarray(np.uint8(np.clip(s * (1 - a) + np.array((.05, .07, .24)) * a, 0, 1) * 255)).save(O / 'servilleta.png')
Image.fromarray(np.uint8(gf(rel, 3) * 255)).save(O / 'relieve.png')
