"""Une placa + persona + vapor. python compone.py <p3d> <a|b> <prefijo persona> <prefijo vapor|-> <placa.png> <salida> [f0 f1 paso]
La placa se corrige por la rotacion de la camara (homografia exacta, la camara no se traslada)."""
import sys, cv2, numpy as np, os
P, S, per, vap, pla, out = sys.argv[1:7]; z = np.load(f'{P}/cam_{S}.npz'); R = z['R']; mm = float(z['mm']); W, H = 1080, 1920; f = mm / 36 * H; K = np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1]]); B = cv2.imread(pla)[..., :3].astype(np.float32); hb, wb = B.shape[:2]; fb = mm / 36 / 1.2 * hb; Kb = np.array([[fb, 0, wb / 2], [0, fb, hb / 2], [0, 0, 1]]); F = np.diag([1, -1, -1.]); R0 = R[min(66, len(R) - 1)]
a, b, p = map(int, sys.argv[7:10]) if len(sys.argv) > 7 else (1, len(R), 1); rg = np.random.default_rng(0); yy, xx = np.mgrid[0:H, 0:W]; vi = 1 - .30 * np.clip((((xx - W / 2) / (W * .75)) ** 2 + ((yy - H * .45) / (H * .68)) ** 2), 0, 1)[..., None] ** 1.5
lin = lambda x: (x / 255) ** 2.2
def capa(f_): q = cv2.imread(f_, -1).astype(np.float32); a = q[..., 3:] / 255; q = np.clip(cv2.resize(np.dstack([q[..., :3] * a, a * 255]), (W, H), interpolation=cv2.INTER_CUBIC), 0, 255); b = q[..., 3:] / 255; return np.dstack([np.clip(q[..., :3] / np.maximum(b, 2e-2), 0, 255), q[..., 3:]])
rampa = np.clip((np.arange(H) / H - .44) / .08, 0, 1)[:, None, None].astype(np.float32)
if S in 'ad': rampa[:] = 1  # retrato a 75 mm: toda la silueta esta fuera de foco
def orilla(q):
    """quita el grano del borde desenfocado (en b solo hombros y brazos, para no ablandar el pelo)"""
    a = q[..., 3:] / 255; m = cv2.GaussianBlur(np.dstack([q[..., :3] * a, a]), (0, 0), 3.0 if S in 'ad' else 1.6); b = m[..., 3:]; w = rampa * np.clip(cv2.dilate(((a > .03) & (a < .97)).astype(np.float32), np.ones((7, 7)))[..., None], 0, 1); return q[..., :3] * (1 - w) + w * m[..., :3] / np.maximum(b, 1e-3), a * (1 - w) + b * w
def vapor(i):
    m = w = 0  # el vapor puede venir un cuadro si y uno no: se promedia en el tiempo
    for d, k in ((-2, 1), (-1, 2), (0, 3), (1, 2), (2, 1)):
        x = cv2.imread(f'{vap}_{i + d:04d}.png', -1) if os.path.exists(f'{vap}_{i + d:04d}.png') else None
        if x is not None: x = x.astype(np.float32); m = m + k * np.dstack([x[..., :3] * x[..., 3:] / 255, x[..., 3:]]); w += k
    m = m / w; m = cv2.GaussianBlur(m, (0, 0), 2.0); return cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC)
SO = os.environ.get('SOMBRA')  # <franja.png>,x0,y1,cuadro_inicio,cuadro_fin: cociente de la placa con y sin la sombra de la olla
if SO:
    n, x0, y1, i0, i1 = SO.split(','); q = cv2.imread(n)[..., :3].astype(np.float32); X, Y = round(float(x0) * wb), round((1 - float(y1)) * hb); h, w = q.shape[:2]; g = lambda x: cv2.GaussianBlur(lin(x), (0, 0), 4); r = np.clip((g(q) + .002) / (g(B[Y:Y + h, X:X + w]) + .002), .1, 1.6); o = lambda m: np.clip(np.minimum(np.arange(m), np.arange(m)[::-1]) / 60, 0, 1); m = (o(h)[:, None] * o(w)[None])[..., None]; RA = np.ones((hb, wb, 3), np.float32); RA[Y:Y + h, X:X + w] = 1 + (r - 1) * m; B0 = B
for i in range(a, b + 1, p):
    if SO: u = np.clip((i - int(i0)) / (int(i1) - int(i0)), 0, 1); B = B0 * (1 + (RA - 1) * u * u * (3 - 2 * u)) ** (1 / 2.2)
    Rr = F @ R0.T @ R[i - 1] @ F; M = Kb @ Rr @ np.linalg.inv(K); G = lin(cv2.warpPerspective(B, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)); q = capa(f'{per}_{i:04d}.png'); c, al = orilla(q); c = np.clip(c + .55 * (c - cv2.GaussianBlur(c, (0, 0), 1.3)), 0, 255); G = G * (1 - al) + lin(c) * al
    if vap != '-': v = vapor(i); av = np.clip(v[..., 3:] / 255 * 1.0, 0, 1); G = G * (1 - av * .8) + lin(np.clip(v[..., :3] / np.maximum(av * 1, 1e-3), 0, 255)) * av * 1.25
    br = np.clip(G - .62, 0, 1); G = G + .30 * cv2.GaussianBlur(br, (0, 0), 28) + .16 * cv2.GaussianBlur(br, (0, 0), 7); G = G * vi; x = np.clip(G, 0, 1) ** (1 / 2.2); x = x + (x - .5) * .05 * (1 - abs(2 * x - 1)); g = cv2.GaussianBlur(rg.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .7)[..., None]; x = x + g * .016 * (1 - .6 * x); cv2.imwrite(f'{out}_{i:04d}.png', np.clip(x * 255, 0, 255).astype(np.uint8))
