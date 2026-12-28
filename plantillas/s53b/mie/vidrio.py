"""El vidrio esmerilado y lo que se ve detras: amanecer, puerta, sombras largas, gente. Todo en luz lineal."""
import numpy as np, cv2
from pinta import Cam, raster, bor
from gente import normales
H, W = 1920, 1080
rng = np.random.default_rng(30); _g = rng.standard_normal((H + 200, W + 200)).astype(np.float32); GRANO = cv2.GaussianBlur(_g, (0, 0), .8); GRANO /= GRANO.std(); JX = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 1.1); JX /= JX.std(); JY = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 1.1); JY /= JY.std()
NUBE = cv2.resize(cv2.GaussianBlur(rng.standard_normal((96, 54)).astype(np.float32), (0, 0), 2.2), (W, H), interpolation=cv2.INTER_CUBIC); NUBE /= NUBE.std()
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def lin(c): return np.array(c, np.float32) ** 2.2
CIELO, HOR, SUELO, SOL = np.array([.40, .43, .33]), np.array([.93, .62, .27]), np.array([.40, .29, .15]), np.array([1.25, .86, .40])
def mezc(a, b, w): return a + (b - a) * w
def amanecer(cam, sol, luz, puerta):
    """fondo a baja resolucion: patio, techo, postes y la puerta que se abre"""
    q = 8; h, w = H // q, W // q; y, x = np.mgrid[0:h, 0:w].astype(np.float32) * q + q / 2
    k = cam.s * cam.D / (cam.D + 5); X = (x - W / 2) / k + cam.cx; Y = (cam.yh - y) / k + cam.E
    a = np.clip((Y - .1) / 3.0, 0, 1)[..., None] ** .8; I = HOR * (1 - a) + CIELO * a; g = np.clip((.05 - Y) / .5, 0, 1)[..., None]; I = I * (1 - g) + SUELO * g * 1.0 + 0
    I = I + SOL * (np.exp(-(((X - sol) / 1.5) ** 2 + ((Y - 1.15) / 1.15) ** 2)) * .85)[..., None]
    for px, an, os in ((-4.6, .22, .5), (-2.2, .12, .6), (.35, .12, .62), (3.1, .22, .5)): I *= (1 - (1 - os) * (np.abs(X - px) < an))[..., None]  # postes del patio
    I *= (1 - .42 * (Y > 2.75))[..., None]  # techo
    # puerta: hoja que gira, a 3.4 m
    if puerta is not None:
        x0, ancho, ab = puerta; k = cam.s * cam.D / (cam.D + 3.4); X = (x - W / 2) / k + cam.cx; Y = (cam.yh - y) / k + cam.E; e = ancho * (1 - .82 * ab); d = (X > x0) & (X < x0 + ancho) & (Y < 2.35) & (Y > 0); hoja = d & (X > x0 + ancho - e); I[d & ~hoja] *= 1.45; I[hoja] *= .50; I[(d & (np.abs(X - (x0 + ancho - e)) < .07))] *= .3; m = (np.abs(X - x0) < .07) | (np.abs(X - x0 - ancho) < .07); I[m & (Y < 2.42)] *= .5
    I = I * luz; return cv2.resize(cv2.GaussianBlur(I.astype(np.float32), (0, 0), max(1.5, .17 * cam.s / q)), (W, H), interpolation=cv2.INTER_CUBIC)
def escena(cam, gente, t, sol=.6, luz=1., puerta=None, nitido=(.10, .30), piso=True, gotas=None, niebla=1., f0=.0045, f1=.0125, soldir=(.10, 1.9)):
    """gente: lista de (Persona, tiempo propio). Regresa (vidrio HxWx3, sombra del piso HxW)"""
    I = amanecer(cam, sol, luz, puerta); C = I.copy(); L = []; som = np.zeros((H // 4, W // 4), np.float32); cs = Cam(1, 0, 0); cs.__dict__.update(cam.__dict__); cs.s = cam.s / 4; cs.yh = cam.yh / 4; cs.w, cs.h = W // 4, H // 4
    from pinta import tri
    for p, tp in gente:
        P = p.cuadro(tp); x, y = cam.p(P)
        z = P[:, 2].mean()
        S = np.c_[P[:, 0] + (P[:, 1]) * soldir[0] * -np.sign(sol + .001), np.zeros(len(P)), np.minimum(P[:, 2] + P[:, 1] * soldir[1], cam.D * .62)]; sx, sy = cs.p(S); fz = np.full(som.shape, -9., np.float32); fi = np.full(som.shape, -1, np.int32); u = np.zeros_like(som); v = np.zeros_like(som)
        if sx.max() > 0 and sx.min() < W // 4: tri(sx.astype(np.float32), sy.astype(np.float32), np.zeros(len(P), np.float32), p.F, fz, fi, u, v); som = np.maximum(som, (fi >= 0) * np.float32(1 / (1 + .10 * abs(z))))
        if x.max() < -60 or x.min() > W + 60: continue
        L.append((z, p, P))
    som = cv2.resize(cv2.GaussianBlur(som, (0, 0), 1.6), (W, H), interpolation=cv2.INTER_LINEAR); som2 = cv2.GaussianBlur(som, (0, 0), 9)
    yv = cam.yh + cam.E * cam.s; ks = np.clip((YY - (cam.yh + cam.E * cam.s * cam.D / (cam.D + 3.8))) / 30, 0, 1); I *= (1 - .50 * som2 * ks)[..., None]; C *= (1 - .50 * som * ks)[..., None]
    for z, p, P in sorted(L, key=lambda a: a[0]):
        N = normales(P, p.F); r = raster(cam, P, p.F, N, p.C)
        if r is None: continue
        y0, x0, a, n, k, zb = r; d = max(-z - .12, .03); nz = np.abs(n[..., 2]); borde = np.clip(1 - nz, 0, 1) ** 2.6; ar = .5 + .5 * np.clip(n[..., 1], 0, 1)
        col = k * (.11 + .13 * ar[..., None]) * np.array([.9, 1., .8]) + (borde * (.20 + .25 * np.clip(n[..., 1], 0, 1)))[..., None] * SOL * (.25 + .9 * k ** .5) * luz * .55
        vel = 1 - np.exp(-(.02 + .13 * d) * niebla); M = 60; a = cv2.copyMakeBorder(a, M, M, M, M, cv2.BORDER_REPLICATE); col = cv2.copyMakeBorder(col.astype(np.float32), M, M, M, M, cv2.BORDER_REPLICATE) * a[..., None]; ya, xa = y0 - M, x0 - M
        for J, sg, vl in ((I, cam.s * (f0 + f1 * d), vel), (C, .55 + .6 * d, vel * .5)):
            A = bor(a, sg); K = bor(col, sg); ys, xs = max(ya, 0), max(xa, 0); ye, xe = min(ya + a.shape[0], H), min(xa + a.shape[1], W); A = A[ys - ya:ye - ya, xs - xa:xe - xa, None].clip(0, 1); K = K[ys - ya:ye - ya, xs - xa:xe - xa]; g = J[ys:ye, xs:xe]; g[:] = g * (1 - A * (1 - vl)) + K * (1 - vl)
    # esmerilado: refraccion fina + grano + humedad
    e = cam.s / 432; F = cv2.remap(I, XX + JX * .55 * e, YY + JY * .55 * e, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); F = F * (1 + .030 * GRANO[:H, :W] + .020 * NUBE)[..., None]; F = F * .95 + F.mean((0, 1)) * .055
    ya, yb = cam.yh - (nitido[1] - cam.E) * cam.s, cam.yh - (nitido[0] - cam.E) * cam.s; m = np.clip((YY - ya) / 2.5 + .5, 0, 1); C = C * .93
    if gotas is not None: q = gotas(cam, t); m2 = q[0]; F = F * (1 - m2[..., None]) + (C * .55 + F * .45) * m2[..., None]; F = F * (1 + q[1][..., None])
    O = F * (1 - m[..., None]) + C * m[..., None]; O *= (1 + .10 * np.exp(-((YY - ya) / 2.2) ** 2))[..., None]
    return O, np.where(YY > yv, som, 0)
class Gotas:
    """condensacion: gotas quietas y unas cuantas que escurren y dejan rastro"""
    def __init__(s, n=260, nr=5, sem=1): r = np.random.default_rng(sem); s.q = np.c_[r.uniform(-2.2, 2.2, n), r.uniform(.35, 2.15, n), r.uniform(.0012, .0042, n) * r.uniform(.6, 1.4, n)]; s.r = np.c_[r.uniform(-1.2, 1.2, nr), r.uniform(1.5, 2.15, nr), r.uniform(.05, .16, nr), r.uniform(0, 6, nr)]
    def __call__(s, cam, t):
        m = np.zeros((H, W), np.float32); b = np.zeros((H, W), np.float32); X = lambda x: W / 2 + (x - cam.cx) * cam.s; Y = lambda y: cam.yh - (y - cam.E) * cam.s
        def g(x, y, r):
            c = (int(X(x) * 8), int(Y(y) * 8)); R = r * cam.s
            if -20 < c[0] / 8 < W + 20 and -20 < c[1] / 8 < H + 20 and R > .8: cv2.circle(m, c, int(R * 8), .8, -1, cv2.LINE_AA, 3); cv2.circle(b, (c[0], c[1] + int(R * 3)), int(R * 4.6), .30, -1, cv2.LINE_AA, 3); cv2.circle(b, (c[0], c[1] - int(R * 5)), int(R * 3.4), -.32, -1, cv2.LINE_AA, 3)
        for x, y, r in s.q: g(x, y, r)
        for x, y0, v, f in s.r:
            L = np.linspace(0, 1, 40); y = y0 - v * (t + 3 + .5 * np.sin(1.7 * t + f)); ys = y0 - (y0 - y) * L; xs = x + .004 * np.sin(ys * 23 + f) + .003 * np.sin(ys * 61); P = np.stack([X(xs), Y(ys)], 1); cv2.polylines(m, [(P * 8).astype(np.int32)], False, .55, max(1, int(.0042 * cam.s)), cv2.LINE_AA, 3); g(xs[-1], y, .0052)
        return cv2.GaussianBlur(m, (0, 0), .7), cv2.GaussianBlur(b, (0, 0), .8)
