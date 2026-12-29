"""Dos expertos esperando, en sombra: cuerpos MakeHuman (CC0) con captura de movimiento CMU (gente.py del reel del 30/12).
sombra(t, reloj) -> mascara 0..1 sobre la pared, x de -80 a 80 cm, z de -20 a 110 cm, 8 px por cm"""
import sys, pathlib, functools, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 's53b/mie'))
from gente import *
from pinta import Cam, raster
PX = 8; W_, H_ = 160 * PX, 130 * PX; C_ = Cam(1.6, 0, 1000, 1.2, 40., W_, 2000)
s01 = lambda t, a, b: (lambda u: u * u * (3 - 2 * u))(float(np.clip((t - a) / (b - a), 0, 1)))
BAJO = ((.16, -.98, .02), (.05, -.98, .22)); BARBA = ((.18, -.90, .40), (-.42, .74, .50)); CRUZ = ((.22, -.93, .22), (-.86, .10, .50)); HORA = ((.30, -.62, .62), (-.70, .52, .42))
def va(plan):
    def en(t, k):
        o = np.array(plan[0][1][k], float)
        for a, p in plan[1:]: q = s01(t, a, a + .5); o = o * (1 - q) + np.array(p[k], float) * q
        return tuple(o)
    return lambda t: en(t, 0), lambda t: en(t, 1)
@functools.lru_cache(1)
def elenco(reloj):
    a = Persona(1, .60, .1, .35, .10, 'camisa', 'corto', (), sem=2); b = Persona(0, .48, 0, .15, .10, 'camisa', 'chongo', (), sem=8)
    a.anima('77_02', 0, 0, -28, vel=.8, fase=10, capas=[brazo('R', *va([(0, BARBA)]), 1.), brazo('L', *va([(0, CRUZ)]), 1.), mirada(lambda t: 6 * np.sin(1.1 * t), lambda t: 4 + 5 * np.sin(2.6 * t))])
    b.anima('139_02', 0, 0, -152, vel=.7, fase=20, capas=[brazo('R', *va([(0, CRUZ), (reloj, HORA)]), 1.), brazo('L', *va([(0, CRUZ), (reloj, BAJO)]), 1.), mirada(lambda t: 0., lambda t: 4 + 22 * s01(t, reloj + .1, reloj + .55))]); return a, b
def sombra(t, reloj):
    M = np.zeros((H_, W_), np.float32)
    for p, x, top, e in zip(elenco(round(reloj, 3)), (-34, 34), (82, 75), (1.0, 1.0)):
        Q = p.cuadro(t).copy(); m = Q[:, 0].mean(); p.m0 = getattr(p, 'm0', m); Q[:, 0] -= p.x0 + .85 * (m - p.m0) + p.m0 * 0; r = raster(C_, Q, p.F, np.zeros_like(Q), p.C, 1)
        if r is None: continue
        y0, x0, a = r[:3]; I = np.zeros((2000, W_), np.float32); a = a[:2000 - y0, :W_ - x0]; I[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a
        yt = C_.yh - (p.altura - 1.2) * C_.s; I = cv2.morphologyEx(I, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); M = np.maximum(M, cv2.warpAffine(I, np.float32([[e, 0, (80 + x) * PX - W_ / 2 * e], [0, e, (110 - top) * PX - yt * e]]), (W_, H_)))
    return cv2.GaussianBlur(M, (0, 0), 1.1 * PX)
if __name__ == '__main__': cv2.imwrite(sys.argv[1], np.hstack([255 - sombra(t, 1.8) * 200 for t in (.3, 1.6, 2.5)]))
