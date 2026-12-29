"""Hule de flores y esmaltes de los vasos (dibujo propio). python texturas.py  -> tex/*.png"""
import cv2, numpy as np, math, pathlib
from PIL import Image, ImageDraw, ImageFont
A = pathlib.Path(__file__).resolve().parent; T = A / 'tex'; T.mkdir(exist_ok=True); rg = np.random.default_rng(6)
bgr = lambda h: tuple(int(h[i:i + 2], 16) for i in (4, 2, 0))
AA = cv2.LINE_AA
# ---------- hule: mosaico de 1024 que se repite
n = 1024; h = np.zeros((n, n, 3), np.uint8); h[:] = bgr('A9D13A')
for i in range(0, n, 64):  # cuadrito tenue
    if (i // 64) % 2 == 0: h[i:i + 64] = (h[i:i + 64] * .955).astype(np.uint8)
for i in range(0, n, 64):
    if (i // 64) % 2 == 0: h[:, i:i + 64] = (h[:, i:i + 64] * .955).astype(np.uint8)
def rep(fn, x, y):
    for dx in (-n, 0, n):
        for dy in (-n, 0, n): fn(x + dx, y + dy)
def hoja(x, y, a, L, c):
    P = [(x + math.cos(a) * L * u - math.sin(a) * w, y + math.sin(a) * L * u + math.cos(a) * w) for u, w in [(k / 14, .2 * L * math.sin(math.pi * k / 14) ** .8) for k in range(15)] + [(k / 14, -.2 * L * math.sin(math.pi * k / 14) ** .8) for k in range(14, -1, -1)]]
    cv2.fillPoly(h, [np.round(np.array(P) * 16).astype(np.int32)], bgr(c), AA, 4)
    cv2.line(h, (int(x), int(y)), (int(x + math.cos(a) * L * .85), int(y + math.sin(a) * L * .85)), bgr('C9E37A'), 2, AA)
def flor(x, y, r, a, c1, c2):
    for k in range(4): hoja(x + r * .5 * math.cos(a + .5 + k * 1.57), y + r * .5 * math.sin(a + .5 + k * 1.57), a + .5 + k * 1.57, r * 1.15, '4E9A2E' if k % 2 else '6DB233')
    for R, cc in ((1, c1), (.66, c2)):
        for k in range(5 if R == 1 else 5):
            b = a + k * 2 * math.pi / 5 + (0 if R == 1 else .63); cx, cy = x + r * R * .52 * math.cos(b), y + r * R * .52 * math.sin(b)
            cv2.ellipse(h, (int(cx * 16), int(cy * 16)), (int(r * R * .46 * 16), int(r * R * .38 * 16)), math.degrees(b), 0, 360, bgr(cc), -1, AA, 4)
            cv2.ellipse(h, (int(cx * 16), int(cy * 16)), (int(r * R * .46 * 16), int(r * R * .38 * 16)), math.degrees(b), -50, 50, bgr('FFFFFF' if c1 != 'FFFDF2' else 'F6C9DC'), 2, AA, 4)
    cv2.circle(h, (int(x), int(y)), int(r * .2), bgr('FFD21F'), -1, AA); cv2.circle(h, (int(x), int(y)), int(r * .1), bgr('E98A00'), -1, AA)
for x, y, r, a, c1, c2 in ((190, 200, 96, .2, 'F0409A', 'E0127C'), (700, 150, 62, .9, 'FFFDF2', 'FBE3EE'), (480, 480, 74, 1.3, 'FFFDF2', 'FBE3EE'), (850, 560, 100, .5, 'F0409A', 'E0127C'), (180, 740, 66, .1, 'FFFDF2', 'FBE3EE'), (560, 860, 90, 1.0, 'F0409A', 'E0127C')): rep(lambda X, Y: flor(X, Y, r, a, c1, c2), x, y)
for x, y in ((440, 180), (960, 330), (330, 580), (700, 690), (380, 960), (900, 890), (60, 480)): rep(lambda X, Y: (hoja(X, Y, .6, 44, '6DB233'), hoja(X, Y, 2.7, 44, '4E9A2E'), cv2.circle(h, (int(X), int(Y)), 13, bgr('F0409A'), -1, AA), cv2.circle(h, (int(X), int(Y)), 5, bgr('FFD21F'), -1, AA)), x, y)
cv2.imwrite(str(T / 'hule.png'), h)
# ---------- esmaltes: pared (u = vuelta, v = de la boca a la base) y tapa
def esmalte(nom, base, orilla='17233F'):
    W, H = 3072, 768; m = np.zeros((H, W, 3), np.uint8); m[:] = bgr(base); d = np.zeros((768, 768, 3), np.uint8); d[:] = bgr(base)
    if nom == 'azul':
        for j in range(5):
            for i in range(20): cv2.circle(m, (int((i + .5 * (j % 2)) * W / 20 + 40), 95 + j * 150), 36, bgr('FFFFFF'), -1, AA)
        cv2.circle(d, (384, 384), 44, bgr('FFFFFF'), -1, AA)
        for R, k in ((165, 6), (295, 11)):
            for i in range(k): cv2.circle(d, (int(384 + R * math.cos(i * 2 * math.pi / k)), int(384 + R * math.sin(i * 2 * math.pi / k))), 44, bgr('FFFFFF'), -1, AA)
    if nom == 'amarillo':
        cv2.rectangle(m, (0, 285), (W, 475), bgr('17233F'), -1); cv2.circle(d, (384, 384), 235, bgr('17233F'), 74, AA)
    im = np.zeros_like(m)
    cv2.rectangle(m, (0, H - 34), (W, H), bgr(orilla), -1)  # orilla (v=0 es la boca)
    for _ in range(26):  # despostilladas
        x = int(rg.integers(0, W)); cv2.ellipse(m, (x, H - 34), (int(rg.integers(5, 26)), int(rg.integers(3, 13))), 0, 0, 360, bgr(orilla), -1, AA)
    cv2.imwrite(str(T / f'{nom}.png'), m); cv2.imwrite(str(T / f'{nom}_t.png'), d)
esmalte('rojo', 'D8121C'); esmalte('azul', '1450C8'); esmalte('amarillo', 'FFC400')
# ---------- etiqueta de la llave, dos caras
def et(nom, L):
    W, H = 1200, 700; i = Image.new('RGB', (W, H), '#FFF6DC'); g = ImageDraw.Draw(i); g.rounded_rectangle((26, 26, W - 27, H - 27), 60, outline='#E0127C', width=16)
    for t, f, s, x, y, c, an in L: g.text((x, y), t, font=ImageFont.truetype(str(A / 'fuentes' / f), s), fill=c, anchor=an)
    a = np.array(i).astype(float); a *= 1 - .02 * cv2.GaussianBlur(rg.standard_normal((H, W)), (0, 0), 3)[..., None] * 3; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(T / f'{nom}.png'); return g
et('frente', [('SÁB', 'bungee-latin-400-normal.ttf', 440, 600, 366, '#17233F', 'mm')])
et('atras', [('Sábado, 8:00', 'rubik-latin-700-normal.ttf', 158, 600, 230, '#17233F', 'mm'), ('Abre:', 'rubik-latin-700-normal.ttf', 158, 110, 510, '#17233F', 'ls')])
i = Image.open(T / 'atras.png'); g = ImageDraw.Draw(i); g.line((560, 508, 1085, 508), fill='#17233F', width=13); i.save(T / 'atras.png')
