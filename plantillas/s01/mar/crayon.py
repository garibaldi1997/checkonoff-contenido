"""Crayola sobre papel de color: los trazos dejan ver el grano del papel y tiemblan poquito."""
import numpy as np, cv2, pathlib
from PIL import Image, ImageDraw, ImageFont
AQ = pathlib.Path(__file__).resolve().parent; W, H = 1080, 1920
F = {}
def fu(s, w=700):
    if (s, w) not in F: F[s, w] = ImageFont.truetype(str(AQ / f'fuentes/Kalam-{w}.ttf'), s)
    return F[s, w]
_r = np.random.default_rng(3)
def _ruido(s, a=1.): n = _r.normal(size=(int(H / s) + 2, int(W / s) + 2)).astype(np.float32); n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC); return n / n.std() * a
GR = _ruido(2.2) * .6 + _ruido(4.5) * .55 + _ruido(1) * .25; GR = (GR - GR.min()) / np.ptp(GR); FIB = _ruido(1, .5) + _ruido(3, .6) + _ruido(40, .5)
_y, _x = np.mgrid[0:H, 0:W].astype(np.float32); TMB = [(_x + _ruido(26, 1.5), _y + _ruido(26, 1.5)) for _ in range(3)]
ROJO, MORADO, MOSTAZA, BLANCO, VERDE, TINTA = (205, 48, 38), (124, 62, 158), (238, 172, 38), (250, 246, 236), (62, 128, 92), (38, 44, 74)
DURAZNO, PETROLEO, CREMA, LILA = (250, 200, 170), (28, 104, 118), (250, 240, 218), (104, 74, 146)
def papel(c): return np.clip(np.array(c, np.float32) + FIB[..., None] * 3.6 - np.clip(((_x - 540) / 900) ** 2 + ((_y - 900) / 1500) ** 2, 0, 1)[..., None] * 16, 0, 255)
class Dibujo:
    def __init__(s, t): s.L, s.t = [], t
    def _m(s, c):
        if not s.L or s.L[-1][0] != c: s.L.append((c, np.zeros((H, W), np.uint8)))
        return s.L[-1][1]
    def trazo(s, P, w, c, a=0., d=0.):
        """P puntos; aparece desde el segundo a y tarda d en dibujarse"""
        k = 1. if d <= 0 and s.t >= a else (s.t - a) / d if d > 0 else 0
        if k <= 0: return
        P = np.array(P, np.float32)
        if k < 1: q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = q[-1] * k; n = int(np.searchsorted(q, L)); n = max(1, n); u = (L - q[n - 1]) / max(q[n] - q[n - 1], 1e-6); P = np.vstack([P[:n], P[n - 1] + (P[n] - P[n - 1]) * u])
        cv2.polylines(s._m(c), [np.round(P * 16).astype(np.int32)], False, 255, w, cv2.LINE_AA, 4)
    def raya(s, x0, y0, x1, y1, w, c, a=0., d=0., paso=17, inc=.35, sem=1):  # relleno a rayones dentro de una caja
        r = np.random.default_rng(sem); P = []; y = y0; i = 0
        while y < y1: P.append((x0 + r.uniform(-5, 9), y + r.uniform(-3, 3)) if i % 2 == 0 else (x1 + r.uniform(-9, 5), y - inc * 20 + r.uniform(-3, 3))); y += paso * .55; i += 1
        s.trazo(P, w, c, a, d)
    def disco(s, cx, cy, R, w, c, a=0., d=0., paso=16, sem=1, g=.5):
        r = np.random.default_rng(sem); P = []; i = 0
        for v in np.arange(-R + 6, R - 4, paso * .55): h = np.sqrt(max(R * R - v * v, 0)) + r.uniform(-5, 4); q = np.array([-h if i % 2 else h, v]); P.append((cx + q[0] * np.cos(g) - q[1] * np.sin(g), cy + q[0] * np.sin(g) + q[1] * np.cos(g))); i += 1
        s.trazo(P, w, c, a, d)
    def texto(s, x, y, tx, tam, c, a=0., d=0., anc='mm', w=700, gordo=2, ang=0):
        k = 1. if d <= 0 and s.t >= a else np.clip((s.t - a) / d, 0, 1) if d > 0 else 0
        if k <= 0: return
        f = fu(tam, w); I = Image.new('L', (W, H), 0); g = ImageDraw.Draw(I); g.text((x, y), tx, font=f, fill=255, anchor=anc, stroke_width=gordo); b = g.textbbox((x, y), tx, font=f, anchor=anc, stroke_width=gordo); m = np.array(I)
        if k < 1: e = int(b[0] + (b[2] - b[0]) * k); m[:, e:] = 0
        if ang: m = cv2.warpAffine(m, cv2.getRotationMatrix2D((x, y), ang, 1), (W, H))
        q = s._m(c); np.maximum(q, m, out=q)
    def sobre(s, B, v):
        """B papel (float); v numero de temblor"""
        for c, m in s.L:
            x, y, w, h = cv2.boundingRect(m)
            if w == 0: continue
            x0, y0, x1, y1 = max(x - 8, 0), max(y - 8, 0), min(x + w + 8, W), min(y + h + 8, H); M = cv2.remap(m, TMB[v % 3][0][y0:y1, x0:x1], TMB[v % 3][1][y0:y1, x0:x1], cv2.INTER_LINEAR).astype(np.float32) / 255; g = GR[y0:y1, x0:x1]
            k = np.clip((M * 1.18 - .30 - g * .82) * 5.5 + 1.15, 0, 1) * np.clip(M * 3, 0, 1); k = k * (.80 + .2 * np.clip(1.5 - g * 1.6, 0, 1)); sh = 1.04 - .16 * g; q = B[y0:y1, x0:x1]; B[y0:y1, x0:x1] = q * (1 - k[..., None]) + np.array(c, np.float32) * sh[..., None] * k[..., None]
        return B
circ = lambda cx, cy, r, a0=-1.7, v=6.6, n=60, e=1.: [(cx + r * np.cos(a0 + v * u) * (1 + .012 * np.sin(5 * u)), cy + e * r * np.sin(a0 + v * u) * (1 + .015 * np.cos(4 * u))) for u in np.linspace(0, 1, n)]
def caja(x, y, w, h, s=0): r = np.random.default_rng(int(x * 7 + y + s)); j = lambda: r.uniform(-4, 4); return [(x + j(), y + j()), (x + w + j(), y + j()), (x + w + j(), y + h + j()), (x + j(), y + h + j()), (x + j() * .5, y - 6)]
