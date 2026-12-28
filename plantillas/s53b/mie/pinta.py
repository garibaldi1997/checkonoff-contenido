"""Pinta la gente: triangulos con profundidad y normales (numba), luz a contraluz y vidrio esmerilado (mas lejos del vidrio = mas borroso)."""
import numpy as np, cv2, numba as nb
class Cam:
    """camara a D metros del vidrio (z=0); el cuadro mide W metros de ancho en el plano del vidrio; yh = renglon de la altura de ojos E"""
    def __init__(s, W, cx=0., yh=900., E=1.35, D=5., w=1080, h=1920): s.s = w / W; s.cx, s.yh, s.E, s.D, s.w, s.h = cx, yh, E, D, w, h
    def p(s, P): k = s.s * s.D / (s.D - P[..., 2]); return s.w / 2 + (P[..., 0] - s.cx) * k, s.yh - (P[..., 1] - s.E) * k
@nb.njit(cache=True, fastmath=True)
def tri(X, Y, Z, F, zb, ib, b0, b1):
    h, w = zb.shape
    for f in range(len(F)):
        a, b, c = F[f]; x0, y0, x1, y1, x2, y2 = X[a], Y[a], X[b], Y[b], X[c], Y[c]
        d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(d) < 1e-9: continue
        lx, hx = max(int(np.ceil(min(x0, x1, x2) - .5)), 0), min(int(np.floor(max(x0, x1, x2) + .5)), w - 1); ly, hy = max(int(np.ceil(min(y0, y1, y2) - .5)), 0), min(int(np.floor(max(y0, y1, y2) + .5)), h - 1)
        for y in range(ly, hy + 1):
            for x in range(lx, hx + 1):
                u = ((x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)) / d; v = ((x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)) / d
                if u >= -1e-6 and v >= -1e-6 and u + v <= 1.000001:
                    z = Z[a] + u * (Z[b] - Z[a]) + v * (Z[c] - Z[a])
                    if z > zb[y, x]: zb[y, x] = z; ib[y, x] = f; b0[y, x] = u; b1[y, x] = v
def raster(cam, P, F, N, C, ss=1):
    """regresa (y0, x0, alfa, normal, color, z) recortado"""
    x, y = cam.p(P); x, y = x * ss, y * ss; a, b, c, d = int(max(x.min() - 2, 0)), int(max(y.min() - 2, 0)), int(min(x.max() + 3, cam.w * ss)), int(min(y.max() + 3, cam.h * ss))
    if c - a < 2 or d - b < 2: return None
    a -= a % ss; b -= b % ss; c += -c % ss; d += -d % ss; zb = np.full((d - b, c - a), -1e9, np.float32); ib = np.full(zb.shape, -1, np.int32); u = np.zeros_like(zb); v = np.zeros_like(zb); tri((x - a).astype(np.float32), (y - b).astype(np.float32), P[:, 2].astype(np.float32), F, zb, ib, u, v)
    m = ib >= 0; f = F[ib[m]]; U, V = u[m][:, None], v[m][:, None]; n = np.zeros(zb.shape + (3,), np.float32); k = np.zeros_like(n); n[m] = N[f[:, 0]] * (1 - U - V) + N[f[:, 1]] * U + N[f[:, 2]] * V; k[m] = C[f[:, 0]]
    zb[~m] = 0; return b // ss, a // ss, m.astype(np.float32), n, k, zb
def bor(I, s):
    """gauss rapido: si es grande, se hace a menor tamaño"""
    if s < .35: return I
    q = 1
    while s / q > 5: q *= 2
    if q == 1: return cv2.GaussianBlur(I, (0, 0), s, borderType=cv2.BORDER_REPLICATE)
    h, w = I.shape[:2]; J = cv2.resize(I, (max(w // q, 1), max(h // q, 1)), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(J, (0, 0), s / q, borderType=cv2.BORDER_REPLICATE), (w, h), interpolation=cv2.INTER_CUBIC)
