"""Bota de trabajo hecha con distancias (SDF) y cubos marchantes. Unidades: 1 = 10 cm. x = punta, y = lado, z = arriba.
malla() -> V, F, zona (0 piel, 1 puntera/talon, 2 lengueta y cuello, 3 suela, 4 vira) y la funcion de superficie para pegar agujetas."""
import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
CAMPOS = {}  # por vertice; donde cruzan por cero cambia el material (orilla lisa, sin dientes)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def elip(P, c, r):
    q = [(P[i] - c[i]) / r[i] for i in range(3)]; k = np.sqrt(sum(v * v for v in q)); g = np.sqrt(sum((v / r[i]) ** 2 for i, v in enumerate(q))); return k * (k - 1) / np.maximum(g, 1e-6)
def cania(P, dr=0):  # tubo de la bota: elipse que sube y se va un poco atras
    x, y, z = P; cx = -.36 - .05 * (z - 1.2) - .05 * sm(z, 1.6, 2.4); rx = .66 + .10 * sm(z, 1.5, 2.4) + .10 * sm(1.3 - z, 0, .9) + dr; ry = .47 + .09 * sm(z, 1.3, 2.4) + dr
    q = np.sqrt(((x - cx) / rx) ** 2 + (y / ry) ** 2); return (q - 1) * np.minimum(rx, ry)
def ancho(x): return .40 + .15 * sm(x, -.2, .95) - .02 * sm(x, 1.2, 1.9)  # medio ancho de la suela
def planta(x, y, m=0):  # contorno de la suela
    yc = -.05 * sm(x, .3, 1.6); a = np.abs(y - yc) - ancho(x) - m; b = np.hypot(np.maximum(x - 1.42, 0), np.abs(y - yc) * .98) - .53 - m; c = np.hypot(np.maximum(-.50 - x, 0), y - yc) - .40 - m
    return np.where(x > 1.42, b, np.where(x < -.50, c, a))
def zonas(x, y, z):
    pun = sm(x - .18 * (np.abs(y) / .5) ** 2 * -1 - .10 * z, 1.10, 1.125); tal = sm(-x + .20 * np.clip(z - .5, 0, 9) * -1.1, .52, .545) * sm(1.32 - z, 0, .02)
    fx = .86 - .40 * sm(z, .85, 1.5) - .06 * z  # linea del frente
    hu = .15 + .03 * z; len_ = sm(hu - np.abs(y), 0, .015) * sm(z, .80, .84) * sm(x, -.15, -.1) * sm(1.0 - .25 * np.abs(y) - x, 0, .02); oj = sm(.40 + .03 * z - np.abs(y), 0, .02) * sm(1.08 - x, 0, .02) * sm(z, .72, .74) * sm(x, -.10 + .1 * (1.4 - z), -.08 + .1 * (1.4 - z)) * (1 - len_)
    cue = sm(z, 2.02, 2.04); return pun, tal, len_, oj, cue
def malla(h=.0135):
    ax = [np.arange(-1.25, 2.2, h), np.arange(-.85, .85, h), np.arange(-.02, 2.62, h)]; x, y, z = P = np.meshgrid(*ax, indexing='ij'); P = (x, y, z)
    d = np.maximum(cania(P), .5 - z)
    pie = elip(P, (-.42, 0, .52), (.60, .47, .62)); pie = smin(pie, elip(P, (.25, 0, .62), (.72, .47, .55)), .25); pie = smin(pie, elip(P, (.72, -.02, .50), (.70, .52, .47)), .22); pie = smin(pie, elip(P, (1.30, -.05, .47), (.62, .53, .43)), .2)
    d = smin(d, pie, .30); d = smax(d, .22 - z, .04); d = smax(d, planta(x, y, -.015) - .25 * sm(z, .5, 1.1), .06)
    pun, tal, len_, oj, cue = zonas(x, y, z)
    arr = sum(np.sin((x + .35 * z - c) * 34 + 2.2 * np.sin(y * 4 + c)) * np.exp(-((x + .15 * z - c) / .10) ** 2) for c in (.66, .92)) * .010 * sm(z, .45, .7); arr = arr + .011 * np.sin(z * 17 + 2.4 * np.sin(np.arctan2(y, x + .36) * 1.5 + z)) * np.exp(-((z - 1.22) / .20) ** 2) * (1 - oj)
    d = d - .026 * pun * (z < .95) - .022 * tal - .020 * oj + .030 * len_ - arr * (1 - pun) - .012 * np.sin(5 * x + 3 * z) * np.sin(4 * z + 6 * y) * .5
    d = d - .05 * np.exp(-((z - 2.27) / .13) ** 2) * (1 - len_) - .03 * np.exp(-((z - 2.09) / .05) ** 2) * (1 - len_)  # cuello acolchado
    borde = 2.40 + .10 * sm(np.abs(y), .3, .0) * sm(x, 0, .25) - .05 * sm(x, .2, -.9); d = smax(d, z - borde, .09)
    d = smax(d, -np.maximum(cania(P, -.115), .55 - z), .05)
    up = d.copy()
    # suela: vira, media suela y tacon con dibujo
    su = np.maximum(planta(x, y, .045), np.maximum(z - .30, .17 - z)); vi = smax(planta(x, y, .062), np.maximum(z - .262, .222 - z), .015)
    lug = np.abs(((x * 5.2) % 1) - .5) * 1.0; hond = .17 * ((x > .28) | (x < -.22)); bajo = np.maximum(planta(x, y, .03 - .055 * (lug < .13)), np.maximum(z - .2, (.10 + .07 * sm(x, 1.2, 1.95)) * (x > .28) - z)); bajo = np.where((x > -.22) & (x < .28), np.maximum(planta(x, y, -.02), np.maximum(z - .2, .12 - z)), bajo); bajo = np.maximum(bajo, -z)
    s = np.minimum(smin(su, bajo, .02), vi); D = np.minimum(d, s)
    V, F, _, _ = marching_cubes(np.pad(D, 1, constant_values=1), 0, spacing=(h,) * 3); V = V - h + [a[0] for a in ax]; F = F[:, ::-1]
    g = lambda G, Q: map_coordinates(G, [(Q[:, i] - ax[i][0]) / h for i in range(3)], order=1, mode='nearest')
    pz = zonas(*V.T); CAMPOS.update(piel2=np.maximum(np.maximum(pz[0], pz[1]), pz[3]) - .5, cuello=np.maximum(pz[2] - .5, (V[:, 2] - 2.03) * 40).clip(-1, 1), suela=((g(up, V) - g(s, V)) * 40).clip(-1, 1)); zo = np.zeros(len(V)); zo[(pz[0] > .5) | (pz[1] > .5) | (pz[3] > .5)] = 1; zo[(pz[2] > .5) | (V[:, 2] > 2.03)] = 2; dentro = cania(V.T) < -.075; zo[dentro & (V[:, 2] > .6)] = 5; zo[g(s, V) < g(up, V)] = 3; zo[(zo == 3) & (np.abs(V[:, 2] - .242) < .024)] = 4
    def sup(o, r):  # rayo desde afuera hasta la piel
        o = np.array(o, float); r = np.array(r, float) / np.linalg.norm(r)
        for _ in range(400):
            v = g(up, o[None])[0]
            if v < .004: break
            o = o + r * max(v * .5, .004)
        return o
    return V, F, zo, sup
