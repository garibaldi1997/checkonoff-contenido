"""Camaras de cada toma (cm). Las usan escena.py (dibujo) y reel.py (movimiento cuadro por cuadro).
cam(toma, u) -> posicion, objetivo, px por radian (distancia focal en px de 1080 de ancho)"""
import numpy as np
s = lambda u: u * u * (3 - 2 * u)
L = lambda a, b, k: tuple(np.array(a, float) * (1 - k) + np.array(b, float) * k)
out = lambda u: 1 - (1 - u) ** 2.2
# toma: (inicio, fin, funcion de avance, f)
C = {
 'pluma': (((-12, -80, 14), (.0, 0, 4.9)), ((4, -72, 12), (.2, 0, 5.1)), lambda u: u, 3780, 3780),
 'mordida': (((-4.5, -30, 28), (3.3, 0, 14.9)), ((2.5, -25, 24.5), (2.7, 0, 14.4)), lambda u: u, 3500, 3500),
 'hilo': (((4, -27, 15), (4.4, 0, 6.2)), ((34.0, -27, 22), (34.4, .5, -1.6)), lambda u: .5 * s(u) + .5 * u, 2700, 2700),
 'vacia': (((33, -28, 26), (35.6, 1.4, -.2)), ((37, -26, 23), (36.0, 1.4, -.2)), lambda u: out(u), 2700, 2700),
 'libreta': (((-24, -84, 24), (0, 4, 8.4)), ((-9, -74, 22), (0, 4, 9.0)), lambda u: out(u), 3150, 3150),
 'renglon': (((9, -26, 29.5), (2.9, 4, 17.5)), ((6, -30, 18.5), (2.4, 2, 8.9)), lambda u: s(u), 3000, 3000),
 'firmas': (((3, -58, 37), (0.4, 4, 9.9)), ((-2, -55, 34.5), (0.2, 4, 10.1)), lambda u: out(u), 3200, 3200),
 'marco':   (((22, -108, 16), (0, 2, 13.5)), ((6, -96, 17), (0, 2, 14.5)), lambda u: out(u), 3000, 3000),
 'recado':  (((-7, -52, 25), (0, 2, 19.4)), ((3, -47, 23), (0, 2, 19.2)), lambda u: u, 2900, 2900),
 'expertos': (((-14, -150, 34), (0, 20, 21)), ((8, -150, 34), (0, 20, 21)), lambda u: u, 2650, 2650),
 'sala':    (((-26, -560, 110), (6, 0, 38)), ((0, -330, 72), (3, 0, 16)), lambda u: .4 * u + .6 * s(u), 2650, 2000),
 'cojin': (((-24, -70, 62), (0, -1, -2.2)), ((5, -62, 53), (0, -1, -2.2)), lambda u: u, 2750, 2750),
 'placa': (((13, -92, -8), (0, -10, -22)), ((0, -88, -15), (0, -10, -22.8)), lambda u: out(u), 1980, 1980),
}
def cam(n, u):
    a, b, fn, f0, f1 = C[n]; k = fn(min(max(u, 0), 1)); return np.array(L(a[0], b[0], k)), np.array(L(a[1], b[1], k)), f0 * (1 - k) + f1 * k
def ejes(p, q):
    f = q - p; f = f / np.linalg.norm(f); r = np.cross(f, (0, 0, 1.)); r /= np.linalg.norm(r); return r, np.cross(r, f), f
