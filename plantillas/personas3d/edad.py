"""Le pone edad (40 y tantos) a la cara: pasa las lineas finas de piel de otra cabeza del mismo banco, dibuja pliegues y saca un mapa de relieve.
python edad.py <rb> <salida>  -> cara_color.png, cara_altura.png (2048)"""
import sys, numpy as np, cv2
from PIL import Image
lee = lambda p: np.asarray(Image.open(p).convert('RGB'))[..., ::-1].astype(np.float32)
from scipy.interpolate import RBFInterpolator
rb, out = sys.argv[1:3]; A = lee(f'{rb}/Female_Adult_11/f011_head_color.tga'); B = lee(f'{rb}/Female_Adult_06/f202_head_color.tga'); k = 1 / .95
a = np.array([(285, 462), (398, 462), (560, 462), (678, 462), (270, 408), (430, 400), (525, 400), (690, 408), (400, 590), (552, 590), (478, 600), (385, 695), (570, 695), (478, 655), (478, 728), (478, 200), (100, 500), (856, 500), (150, 800), (806, 800)]) * k + [520, 100]
b = np.array([(290, 270), (395, 270), (562, 270), (665, 270), (272, 215), (435, 212), (520, 212), (692, 228), (405, 400), (550, 400), (478, 415), (378, 505), (570, 505), (478, 468), (478, 543), (478, 50), (110, 310), (846, 310), (160, 610), (796, 610)]) * k + [520, 300]
x0, y0, x1, y1 = 560, 230, 1490, 1120; yy, xx = np.mgrid[y0:y1:6, x0:x1:6]; m = RBFInterpolator(a, b, kernel='thin_plate_spline', smoothing=4)(np.stack([xx.ravel(), yy.ravel()], 1).astype(float)).reshape(*xx.shape, 2).astype(np.float32); m = cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC)
Wb = cv2.remap(B, m[..., 0], m[..., 1], cv2.INTER_CUBIC); l = Wb.mean(2); det = l / (cv2.GaussianBlur(l, (0, 0), 16) + 1); det = np.clip(det, .72, 1.25)
M = np.zeros(det.shape, np.float32); P = lambda q: (np.array(q) * k + [520, 100] - [x0, y0]).astype(np.int32); cv2.ellipse(M, tuple(map(int, P((478, 500)))), (345, 395), 0, 0, 360, 1., -1)
for c, r in (((342, 455), (92, 34)), ((619, 455), (92, 34)), ((350, 392), (112, 36)), ((608, 392), (112, 36)), ((478, 592), (100, 32)), ((478, 692), (120, 52))): cv2.ellipse(M, tuple(map(int, P(c))), (int(r[0] * k), int(r[1] * k)), 0, 0, 360, 0., -1)
M = cv2.GaussianBlur(M, (0, 0), 9)
# pliegues: surco de la nariz a la boca, ojeras, entrecejo, patas de gallo y comisuras (en coordenadas de la foto)
H = np.zeros(A.shape[:2], np.float32)
def linea(pts, g, f):
    t = np.zeros_like(H); q = (np.array(pts) * k + [520, 100]); s = np.linspace(0, 1, len(q)); u = np.linspace(0, 1, 60); c = np.stack([np.interp(u, s, q[:, i]) for i in (0, 1)], 1); c = cv2.GaussianBlur(c.astype(np.float32), (1, 0), sigmaX=.1, sigmaY=4) if False else c
    for i in range(59): cv2.line(t, tuple(int(v * 8) for v in c[i]), tuple(int(v * 8) for v in c[i + 1]), float(np.sin(np.pi * (i + 1) / 60) ** .6), max(int(g), 1), cv2.LINE_8, 3)
    t = cv2.GaussianBlur(t, (0, 0), g * .9); H[:] += t / max(t.max(), 1e-6) * f
for s in (-1, 1):
    X = lambda x: 478 + s * (x - 478)
    linea([(X(556), 575), (X(578), 605), (X(594), 645), (X(598), 690)], 7, .72); linea([(X(576), 700), (X(584), 725), (X(580), 750)], 4, .6); linea([(X(556), 478), (X(590), 502), (X(630), 502), (X(668), 484)], 5, .55); linea([(X(560), 492), (X(590), 518), (X(628), 522)], 4, .35)
    for d, e in ((-14, .2), (0, .25), (13, .2)): linea([(X(690), 462 + d * .3), (X(715), 462 + d), (X(738), 464 + d * 1.9)], 2.2, e)
    linea([(X(492), 388), (X(494), 412), (X(490), 432)], 3, .5)
for y in (262, 300, 335): linea([(330, y + 12), (400, y + 3), (478, y), (556, y + 4), (626, y + 12)], 3, .35)
C = A.copy(); R = C[y0:y1, x0:x1]; R *= 1 + (det[..., None] - 1) * M[..., None] * .85
oj = np.zeros_like(H)
for c in ((342, 496), (614, 496)): cv2.ellipse(oj, tuple(map(int, np.array(c) * k + [520, 100])), (72, 24), 0, 0, 360, 1., -1)
oj = cv2.GaussianBlur(oj, (0, 0), 13); hc = np.clip(H, 0, 1)[..., None]; C *= 1 - hc * np.array([.34, .27, .17]); C *= 1 - oj[..., None] * np.array([.16, .20, .16])
# cejas un poco mas pobladas
ce = np.zeros_like(H)
for c in ((350, 388), (608, 388)): cv2.ellipse(ce, tuple(map(int, np.array(c) * k + [520, 100])), (84, 17), 0, 0, 360, 1., -1)
r = np.random.default_rng(2); pe = np.zeros_like(H); ys, xs = np.nonzero(cv2.GaussianBlur(ce, (0, 0), 3) > .5)
for i in r.integers(0, len(ys), 900): 
    s = 1 if xs[i] > 478 * k + 520 else -1; an = np.radians(-32 + r.normal(0, 14)); L = r.uniform(9, 18); cv2.line(pe, (int(xs[i]), int(ys[i])), (int(xs[i] + s * L * np.cos(an)), int(ys[i] + L * np.sin(an))), float(r.uniform(.3, .8)), 1, cv2.LINE_8)
pe = cv2.GaussianBlur(pe, (0, 0), .7); C = C * (1 - .62 * pe[..., None]) + np.array([20, 24, 30]) * .62 * pe[..., None]
# canas
sat = A.max(2); pelo = (cv2.GaussianBlur(sat, (0, 0), 9) < 75); pelo[1180:] = 0; ys, xs = np.nonzero(pelo); ca = np.zeros_like(H)
for i in r.integers(0, len(ys), 420): s = 1 if xs[i] > 1024 else -1; L = r.uniform(40, 130); an = np.radians(-35 + r.normal(0, 9)); cv2.line(ca, (int(xs[i]), int(ys[i])), (int(xs[i] + s * L * np.cos(an)), int(ys[i] + L * np.sin(an))), float(r.uniform(.15, .5)), 1, cv2.LINE_8)
ca = cv2.GaussianBlur(ca, (0, 0), .6) * pelo; C = C * (1 - ca[..., None]) + np.array([150, 155, 160]) * ca[..., None]
am = ((C[..., 2] - C[..., 0]) > 55) & (C[..., 2] > 70) & (np.arange(2048)[:, None] < 205); am = cv2.dilate(am.astype(np.float32), np.ones((9, 9))); am[212:] = 0; am = cv2.GaussianBlur(am, (0, 0), 4)[..., None]; C *= 1 - am * .86  # la liga amarilla, oscura
cv2.imwrite(f'{out}/cara_color.png', np.clip(C, 0, 255).astype(np.uint8))
h = np.full(H.shape, .5, np.float32); h[y0:y1, x0:x1] += (det - 1) * M * .75; h -= np.clip(H, 0, 1.2) * .33; cv2.imwrite(f'{out}/cara_altura.png', (np.clip(h, 0, 1) * 65535).astype(np.uint16))
