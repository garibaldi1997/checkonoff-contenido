"""Materiales físicos: papel, corcho, tinta de plumón, plumón 3D, cinta, nota, bola de papel. Todo con semilla."""
import json, pathlib, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQ = pathlib.Path(__file__).resolve().parent
S = 1.8                                   # px de textura por unidad (unidad = px final a zoom 1)
LUZ = np.array([-.46, -.62, 1.0], np.float32); LUZ /= np.linalg.norm(LUZ)
f32 = np.float32
def rng(s): return np.random.default_rng(s)
def ruido(h, w, esc, sem, oct=3):
    r = rng(sem); o = np.zeros((h, w), f32); a = 1; tot = 0
    for k in range(oct):
        e = max(1., esc / 2 ** k); g = r.normal(size=(int(h / e) + 4, int(w / e) + 4)).astype(f32)
        o += a * cv2.resize(g, None, fx=e, fy=e, interpolation=cv2.INTER_CUBIC)[:h, :w] if e > 1 else a * g[:h, :w]
        tot += a * a; a *= .55
    return o / tot ** .5
def grad(H):
    return cv2.Sobel(H, cv2.CV_32F, 1, 0, ksize=3, scale=1 / 8), cv2.Sobel(H, cv2.CV_32F, 0, 1, ksize=3, scale=1 / 8)
def sombra_h(H, k=1.):
    """Luz difusa relativa (1 = plano) de un mapa de alturas en px."""
    gx, gy = grad(H); n = 1 / np.sqrt(1 + (gx * k) ** 2 + (gy * k) ** 2)
    return np.clip((-gx * k * LUZ[0] - gy * k * LUZ[1] + LUZ[2]) * n, 0, None) / LUZ[2]
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s) if s > .3 else a
def rgb(*c): return (np.array(c, f32) / 255) ** 2.2     # todo se calcula en luz lineal

def fuente(neg, px): return ImageFont.truetype(str(AQ / f'LiberationMono-{"Bold" if neg else "Regular"}.ttf'), int(px))
def imprimir(h, w, textos, lineas=(), sem=5, falla=.5):
    """Tóner de impresora de oficina: bordes con mordida y negros disparejos."""
    im = Image.new('L', (w, h)); d = ImageDraw.Draw(im)
    for x, y, px, neg, t in textos: d.text((x * S, y * S), t, font=fuente(neg, px * S), fill=255, anchor='ls')
    for x0, y0, x1, y1, g in lineas: d.line([x0 * S, y0 * S, x1 * S, y1 * S], fill=190, width=max(1, int(g * S)))
    m = blur(np.asarray(im, f32) / 255, .9); g = ruido(h, w, 2.2, sem, 2)
    m = ss(.36, .64, m + g * .055); m *= .975 + .025 * ruido(h, w, 60, sem + 1, 2).clip(-1, 1) - falla * .16 * (ruido(h, w, 3, sem + 2, 1) > 1.9)
    return m.clip(0, 1)

def papel(h, w, tono, sem, grano=1.):
    """Reflectancia y altura fina de un papel bond."""
    fib = np.zeros((h, w), f32); r = rng(sem)
    for _ in range(int(h * w / 2600)):
        x, y, a, l = r.uniform(0, w), r.uniform(0, h), r.uniform(0, 6.28), r.uniform(8, 34)
        p = np.array([[x, y], [x + np.cos(a) * l * .5 + r.normal() * 3, y + np.sin(a) * l * .5 + r.normal() * 3], [x + np.cos(a) * l, y + np.sin(a) * l]])
        cv2.polylines(fib, [np.int32(p * 16)], False, float(r.uniform(-1, 1)), 1, cv2.LINE_AA, 4)
    alt = ruido(h, w, 3.2, sem + 1, 3) * .16 + blur(fib, .7) * .3 + ruido(h, w, 26, sem + 3, 2) * .5
    mancha = 1 + .012 * ruido(h, w, 240, sem + 2, 3) + .012 * fib * grano
    return np.array(tono, f32)[None, None] * mancha[..., None], alt * grano

# ---------- tinta ----------
AZUL, ROJO = np.array([4.6, 2.9, .62], f32), np.array([.36, 4.3, 3.6], f32)    # absorción (Beer-Lambert)
def densificar(P, paso=1.5):
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    if d[-1] == 0: return P
    t = np.linspace(0, d[-1], max(2, int(d[-1] / paso))); return np.c_[np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])]
def curva(P, n=16):
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = Q[i - 1:i + 3]
        o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return densificar(np.vstack(o + [P[-1:]]))
class Tinta:
    """Capa de tinta sobre un papel; cada trazo deposita densidad y los cruces se oscurecen."""
    def __init__(s, h, w, sem):
        s.h, s.w = h, w; s.fibra = ruido(h, w, 2.4, sem, 2); s.onda = ruido(h, w, 22, sem + 1, 2); s.veta = ruido(h, w, 5, sem + 2, 2)
        s.A = np.zeros((h, w, 3), f32)
    def deposito(s, P, r, avance=1.):
        """P en unidades, r radio en unidades. Regresa (rebanada, densidad)."""
        P = P[:max(2, int(len(P) * avance))] * S; r = r * S; m = int(r * 2 + 8)
        x0, y0 = np.maximum(0, np.floor(P.min(0) - m)).astype(int); x1, y1 = np.ceil(P.max(0) + m).astype(int); x1, y1 = min(s.w, x1), min(s.h, y1)
        if x1 - x0 < 2 or y1 - y0 < 2: return None
        q = np.full((y1 - y0, x1 - x0), 255, np.uint8); cv2.polylines(q, [np.int32((P - [x0, y0]) * 16)], False, 0, 1, cv2.LINE_8, 4)
        d = cv2.distanceTransform(q, cv2.DIST_L2, 5); sl = (slice(y0, y1), slice(x0, x1))
        rr = r * (1 + .05 * s.onda[sl]) + .75 * s.fibra[sl]                 # el borde se corre por la fibra
        base = ss(1.1, -1.1, d - rr)
        borde = np.exp(-((rr - d - 1.6) / (r * .16 + 1)) ** 2)              # la tinta se acumula en la orilla
        D = base * (.74 + .34 * borde + .05 * s.veta[sl] - .07 * (s.fibra[sl] > 1.55))
        for e, k in ((P[0], .3), (P[-1], .22)):                             # la punta se detiene y mancha
            yy, xx = np.ogrid[y0:y1, x0:x1]; dd = np.hypot(xx - e[0], yy - e[1]); D += base * k * ss(r * 1.15, r * .2, dd)
        return sl, D
    def aplicar(s, A, P, r, color, avance=1., fresca=0.):
        z = s.deposito(P, r, avance)
        if z: A[z[0]] += z[1][..., None] * color * (1 + .12 * fresca)

# ---------- letra a mano ----------
_G = json.load(open(AQ / 'trazos.json'))
NUM = {'4': [[(.56, 0), (.4, .26), (.06, .66), (.42, .655), (.95, .62)], [(.68, .33), (.66, .7), (.63, 1.04)]],
       '6': [[(.74, .0), (.44, .2), (.17, .55), (.14, .82), (.36, 1.0), (.66, .93), (.78, .73), (.62, .55), (.36, .6), (.2, .78)]],
       'h': [[(.16, -.02), (.13, .5), (.1, 1.0)], [(.12, .72), (.3, .5), (.48, .54), (.52, .75), (.52, 1.0)]],
       'v': [[(0, .52), (.12, .68), (.3, 1.0), (.55, .5), (1.0, -.08)]]}
def numero(c, x, y, alto, ancho=None, sem=0):
    r = rng(sem); w = ancho or alto * .72
    return [curva([(x + a * w + r.normal() * alto * .008, y + b * alto + r.normal() * alto * .008) for a, b in t]) for t in NUM[c]]
def escribir(t, x, y, alto, sem=0, junta=.92, ancho=None):
    """Texto con trazos de una línea; y = renglón. Cada letra se mueve tantito."""
    r = rng(sem); k = alto / 700; o = []; ap = ancho / (sum(_G[c][0] for c in t) * k * junta) if ancho else 1.   # letra más apretada, no encimada
    for ch in t:
        av, tr = _G[ch]; dy, g = r.normal() * alto * .025, r.normal() * .035; kk = k * (1 + r.normal() * .03)
        for s in tr:
            s = np.array(s); o.append(densificar(np.c_[x + (s[:, 0] * ap + s[:, 1] * (.07 + g)) * kk, y + dy - s[:, 1] * kk], .6))
        x += av * k * junta * ap
    return [q for q in o if q is not None and len(q) > 1], x

# ---------- plumón en 3D (marcha de rayos, una sola vez) ----------
LB, ESC = 560., 1.5                        # largo del plumón, px por unidad del sprite
def perfil(s):
    return np.interp(s, [0, 5, 16, 17, 40, 41, 52, 78, 90, 440, 441, 452, 453, 548, 558, 560], [4.2, 6.6, 7.6, 10.5, 13.5, 17, 19, 29, 31.5, 31.5, 30, 30, 33.5, 33, 29, 25])
def plumon(color, giro, elev, rotulo):
    a = np.array([np.cos(elev) * np.cos(giro), np.cos(elev) * np.sin(giro), np.sin(elev)], f32)
    n0, n1 = -70, 800; N = int((n1 - n0) * ESC); g = (np.arange(N) / ESC + n0).astype(f32); X, Y = np.meshgrid(g, g)
    def sdf(x, y, z):
        s = x * a[0] + y * a[1] + z * a[2]; q = np.sqrt(np.maximum(1e-6, x * x + y * y + z * z - s * s))
        return np.maximum((q - perfil(np.clip(s, 0, LB))) * .82, np.maximum(-s, s - LB)), s
    Z = np.full_like(X, LB * a[2] + 40); viva = np.ones_like(X, bool)
    for _ in range(110):
        d, _s = sdf(X[viva], Y[viva], Z[viva]); Z[viva] -= d.astype(f32); idx = viva.copy(); viva[idx] = (d > .15) & (Z[viva] > -5)
        if not viva.any(): break
    d, s = sdf(X, Y, Z); m = (d < 1.2) & (Z > -4)
    e = .8; nx = sdf(X + e, Y, Z)[0] - sdf(X - e, Y, Z)[0]; ny = sdf(X, Y + e, Z)[0] - sdf(X, Y - e, Z)[0]; nz = sdf(X, Y, Z + e)[0] - sdf(X, Y, Z - e)[0]
    n = np.dstack([nx, ny, nz]); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-6
    # etiqueta pintada alrededor del cuerpo
    u = np.cross(a, [0, 0, 1]); u /= np.linalg.norm(u); v = np.cross(u, a); ang = np.arctan2(X * u[0] + Y * u[1] + Z * u[2], X * v[0] + Y * v[1] + Z * v[2])
    et = Image.new('L', (1400, 420)); ImageDraw.Draw(et).text((700, 210), rotulo, font=fuente(True, 118), fill=255, anchor='mm'); et = np.asarray(et, f32) / 255
    tx = cv2.remap(et, (1400 * (s - 100) / 330).astype(f32), (210 - ang * 31.5 * 4.2).astype(f32), cv2.INTER_LINEAR)
    C = np.array(color, f32); alb = np.ones(X.shape + (3,), f32) * rgb(238, 236, 230)
    alb = alb * (1 - tx[..., None]) + C * tx[..., None]
    for lo, hi, c in ((-1, 17, C * .55), (17, 41, rgb(34, 34, 36)), (41, 88, rgb(226, 224, 218)), (88, 97, C), (428, 441, C), (441, 453, rgb(30, 30, 32)), (453, 561, C)): alb[(s >= lo) & (s < hi)] = c
    dif = np.clip(n @ LUZ, 0, 1); H = LUZ + np.array([0, 0, 1], f32); H /= np.linalg.norm(H); nh = np.clip(n @ H, 0, 1)
    brillo = np.where(s < 17, .03, .5) * (nh ** 90) + np.where(s < 17, 0, .10) * nh ** 14
    reb = .22 + .13 * np.clip(-n[..., 2] + .4, 0, 1) + .10 * n[..., 2].clip(0, 1)
    col = alb * (dif * .95 + reb)[..., None] * [1.0, .97, .92] + brillo[..., None]
    A = blur(m.astype(f32), .7)[..., None]
    # sombra en el papel, más suave conforme el cuerpo se aleja
    T = np.full_like(X, 2.); luz = np.ones_like(X)
    for _ in range(70):
        d, _s = sdf(X + LUZ[0] * T, Y + LUZ[1] * T, LUZ[2] * T); luz = np.minimum(luz, .5 + .5 * d / (T * .075 + .6)); T += np.clip(d, 1.5, 22)
    som = 1 - ss(0, 1, luz)
    return dict(rgb=np.where(m[..., None], col, 0).astype(f32), a=A.astype(f32), som=blur(som.astype(f32), 1.2), o=-n0 * ESC)

# ---------- corcho ----------
def corcho(h, w, sem=11):
    r = rng(sem); im = np.ones((h, w, 3), f32) * rgb(176, 126, 78); alt = np.zeros((h, w), f32)
    pal = [rgb(*c) for c in ((196, 146, 94), (182, 130, 80), (164, 112, 66), (208, 160, 108), (146, 96, 54), (190, 138, 86), (216, 172, 122), (112, 68, 38))]; pr = [.2, .2, .17, .14, .1, .12, .05, .02]
    n = int(h * w / 105)
    xs, ys, rs, cs, zs = r.uniform(0, w, n), r.uniform(0, h, n), r.gamma(3.2, 1.75, n) + 2, r.choice(8, n, p=pr), r.uniform(-1, 1, n)
    for i in np.argsort(-rs):
        k = r.integers(5, 9); an = np.sort(r.uniform(0, 6.28, k)); ra = rs[i] * r.uniform(.65, 1.2, k); p = np.c_[xs[i] + np.cos(an) * ra * 1.15, ys[i] + np.sin(an) * ra]
        q = [np.int32(p * 16)]; cv2.fillPoly(im, q, (pal[cs[i]] * r.uniform(.86, 1.14)).tolist(), cv2.LINE_AA, 4); cv2.fillPoly(alt, q, float(zs[i] + (cs[i] == 7) * -2.2), cv2.LINE_AA, 4)
    alt = blur(alt, 1.1) + ruido(h, w, 2.5, sem + 1, 2) * .28 + ruido(h, w, 120, sem + 2, 2) * 2
    return blur(im, .6) * (1 + .05 * ruido(h, w, 420, sem + 3, 2))[..., None] * (sombra_h(alt, 1.25) ** 1.15)[..., None]

# ---------- cinta de papel ----------
def cinta(largo, ancho, sem, texto=None):
    h, w = int((ancho + 12) * S), int((largo + 12) * S); r = rng(sem); b = 6 * S; yy, xx = np.mgrid[0:h, 0:w].astype(f32)
    def orilla(s): return (ruido(h, 4, 5, s, 3)[:, 1] * 2.6 + ruido(h, 4, 30, s + 1, 1)[:, 1] * 3 + np.abs(((np.arange(h) / 5.5) % 2) - 1) * 3.2)[:, None]
    A = ss(-.8, .8, np.minimum(np.minimum(xx - b - orilla(sem), w - b - orilla(sem + 7) - xx), np.minimum(yy - b, h - b - yy)))
    crepe = ruido(h, w // 9 + 9, 3.2, sem + 3, 2); crepe = cv2.resize(ruido(h // 14 + 4, w, 2.6, sem + 3, 2), (w, h), interpolation=cv2.INTER_CUBIC) * .55 + ruido(h, w, 3, sem + 4, 2) * .16
    burb = ss(.5, 1.6, ruido(h, w, 34, sem + 5, 2)) * 2.2
    luz = sombra_h(crepe + burb, 1.0)
    col = rgb(226, 203, 150) * (1 + .04 * ruido(h, w, 40, sem + 6, 2))[..., None]
    if texto:
        T = Tinta(h, w, sem + 9)
        for p in texto[0]: T.aplicar(T.A, p + [6, 6], texto[1], texto[2])
        col = col * np.exp(-T.A)
    return dict(rgb=(col * luz[..., None]).astype(f32), a=A[..., None].astype(f32) * (.93 if texto else .86))

# ---------- papel arrugado ----------
def arrugar(tex, etapa, sem):
    """tex: nota (RGB lineal, cuadrada). etapa 0..3: de medio doblada a bola."""
    n = tex.shape[0]; r = rng(sem); yy, xx = np.mgrid[0:n, 0:n].astype(f32); u, v = (xx - n / 2) / (n / 2), (yy - n / 2) / (n / 2)
    dob = [7, 16, 30, 38][etapa]; H = np.zeros((n, n), f32); wx, wy = ruido(n, n, 110, sem + 1, 3) * .13, ruido(n, n, 110, sem + 2, 3) * .13; desX = np.zeros_like(H); desY = np.zeros_like(H)
    for i in range(dob):
        a = r.uniform(0, 6.28); f = r.uniform(.6, 4.2); q = (u + wx) * np.cos(a) + (v + wy) * np.sin(a); t = np.abs(((q * f + r.uniform(0, 2)) % 2) - 1)
        H += t / f * r.uniform(.4, 1); desX += np.cos(a) * (t - .5) / f; desY += np.sin(a) * (t - .5) / f
    H /= dob ** .5; k = [.03, .07, .11, .14][etapa]
    R = [.97, .86, .74, .62][etapa]; an = np.arctan2(v, u); lob = sum(r.uniform(.5, 1) * a_ * np.abs(np.cos(j * an / 2 + r.uniform(0, 6.28))) for j, a_ in ((2, .05), (3, .05), (6, .035), (11, .022), (17, .014))) * [.5, 1.1, 1, .9][etapa]
    cuad = np.maximum(np.abs(u), np.abs(v)); red = np.hypot(u, v); mz = [0, .35, .8, 1][etapa]; D = cuad * (1 - mz) + red * mz - lob
    alfa = ss(R + .012, R - .012, D); esf = np.sqrt(np.clip(1 - (D / R) ** 2, 0, 1)) * [.02, .12, .30, .42][etapa]
    alt = (H * [.2, .42, .62, .72][etapa] + esf) * n / 2; z = 1 / R * [1, 1.02, 1.1, 1.2][etapa]
    mx = ((u * z + desX * k * 1.3) * n / 2 + n / 2).astype(f32); my = ((v * z + desY * k * 1.3) * n / 2 + n / 2).astype(f32)
    c = cv2.remap(tex, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    luz = sombra_h(blur(alt, 1.0), .85); oc = 1 - .35 * ss(R * .7, R, D) * mz
    return dict(rgb=(c * (np.clip(luz, .12, 1.45) * oc)[..., None]).astype(f32), a=alfa[..., None].astype(f32))

# ---------- tachuela ----------
def tachuela(color, sem=0):
    n = int(120 * S); yy, xx = np.mgrid[0:n, 0:n].astype(f32); x, y = xx / S - 60, yy / S - 60
    col = np.zeros((n, n, 3), f32); A = np.zeros((n, n), f32); C = np.array(color, f32)
    def disco(cx, cy, r, abom, oscuro=1.):
        nonlocal col, A
        d = np.hypot(x - cx, y - cy); m = ss(r + .5, r - .5, d); k = np.clip(d / r, 0, 1); inc = abom * k ** 3; nx, ny = (x - cx) / (d + 1e-3) * inc, (y - cy) / (d + 1e-3) * inc; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, .05, 1))
        dif = np.clip(nx * LUZ[0] + ny * LUZ[1] + nz * LUZ[2], 0, 1); h = LUZ + [0, 0, 1]; h = h / np.linalg.norm(h); nh = np.clip(nx * h[0] + ny * h[1] + nz * h[2], 0, 1)
        c = C * (.3 + .85 * dif)[..., None] * oscuro + (.55 * nh ** 60)[..., None]; col = col * (1 - m[..., None]) + c * m[..., None]; A = np.maximum(A, m)
    disco(4, 5, 21, .9, .75); disco(-1, -1, 13, .7, .55); disco(-3, -4, 18, .75)
    s = np.zeros((n, n), f32); cv2.ellipse(s, (int((60 + 20) * S), int((60 + 27) * S)), (int(30 * S), int(18 * S)), 52, 0, 360, 1, -1, cv2.LINE_AA)
    return dict(rgb=col, a=A[..., None], som=blur(s, 5 * S))
