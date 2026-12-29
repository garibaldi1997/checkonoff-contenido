"""Telas, pantalla del celular y etiqueta (dibujadas aqui).  python texturas.py <carpeta>"""
import sys, pathlib, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
A = pathlib.Path(__file__).resolve().parent; S = pathlib.Path(sys.argv[1]); S.mkdir(exist_ok=True, parents=True)
fu = lambda n, t: ImageFont.truetype(str(A / f'fuentes/{n}.ttf'), t)
def ruido(h, w, e, s): r = np.random.default_rng(s); return cv2.resize(cv2.GaussianBlur(r.standard_normal((max(h // e, 4), max(w // e, 4))).astype(np.float32), (0, 0), 1), (w, h), interpolation=cv2.INTER_CUBIC)
W, H = 1000, 1400  # u,v del mandil: u 0..1 a lo ancho (se ensancha en la falda), v 0..1 a lo largo
def tela(n, base, raya, tipo, s):
    I = np.ones((H, W, 3), np.float32) * np.array(base, np.float32); x = np.arange(W)[None] / W; y = np.arange(H)[:, None] / H
    if tipo == 'rayas': m = ((x * 15) % 1 < .30).astype(np.float32); I = I * (1 - m[..., None]) + np.array(raya) * m[..., None] * np.ones((H, 1, 1))
    if tipo == 'franja': m = (((y > .86) & (y < .90)) | ((y > .915) & (y < .925))).astype(np.float32) * np.ones((1, W)); I = I * (1 - m[..., None]) + np.array(raya) * m[..., None]
    if tipo == 'fina': m = ((x * 42) % 1 < .22).astype(np.float32) * .8; I = I * (1 - m[..., None]) + np.array(raya) * m[..., None] * np.ones((H, 1, 1))
    b = np.minimum(np.minimum(x, 1 - x) * .5 * np.ones((H, 1)), np.minimum(y, 1 - y) * .74 * np.ones((1, W)))  # metros a la orilla
    I *= (1 - .16 * np.exp(-((b - .012) / .0016) ** 2) - .10 * np.exp(-((b - .013) / .004) ** 2))[..., None]  # dobladillo con costura
    I *= (1 + .035 * ruido(H, W, 40, s) + .02 * ruido(H, W, 4, s + 1))[..., None]
    h = np.clip(ruido(H, W, 60, s + 2) * 1.6 - .15 + .8 * np.exp(-(((x - .5) / .28) ** 2 + ((y - .52) / .16) ** 2)) - .45, 0, .75) * np.clip(ruido(H, W, 6, s + 3) * .8 + .75, 0, 1)  # harina a la altura de la mesa
    I = I * (1 - h[..., None] * .8) + np.array((.97, .96, .93)) * h[..., None] * .8; cv2.imwrite(str(S / f'tela{n}.png'), (np.clip(I, 0, 1)[..., ::-1] * 255).astype(np.uint8))
mant, bl, moz, agu = (.98, .80, .38), (.95, .93, .88), (.90, .62, .16), (.16, .45, .45)
for i, a in enumerate(((mant, bl, 'liso'), (bl, moz, 'rayas'), (moz, bl, 'franja'), ((.93, .68, .22), bl, 'fina'), (mant, bl, 'rayas'))): tela(i, *a, 10 * i + 3)
# celular: solo hora y dos mensajes, diseño propio
w, h = 720, 1480; I = Image.new('RGB', (w, h), (20, 58, 62)); d = ImageDraw.Draw(I)
d.text((w / 2, 190), '11:00', font=fu('Rubik-Medium', 236), fill=(255, 250, 236), anchor='mm'); d.text((w / 2, 336), 'p. m.', font=fu('Rubik-Medium', 96), fill=(255, 214, 120), anchor='mm')
d.rounded_rectangle((36, 420, 600, 676), 46, fill=(246, 243, 234)); d.text((76, 440), '¿Me da esa\nsemana?', font=fu('Rubik-Medium', 94), fill=(20, 58, 62), spacing=8)
d.rounded_rectangle((170, 704, 684, 846), 46, fill=(255, 206, 96)); d.text((427, 773), 'Sí, tú vete', font=fu('Rubik-Medium', 94), fill=(60, 38, 6), anchor='mm'); I.save(S / 'celular.png')
# etiqueta de carton
w, h = 1500, 869; I = np.ones((h, w, 3), np.float32) * np.array((.985, .955, .87)); I *= (1 + .012 * ruido(h, w, 50, 1) + .012 * ruido(h, w, 2, 2))[..., None]; I = Image.fromarray((np.clip(I, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(I); osc = (6, 62, 66)
d.rounded_rectangle((30, 30, w - 30, h - 30), 40, outline=(20, 110, 112), width=7)
d.text((w / 2, 215), '¿Quién más salió', font=fu('Shrikhand', 134), fill=osc, anchor='mm'); d.text((w / 2, 395), 'esa semana?', font=fu('Shrikhand', 134), fill=osc, anchor='mm')
d.line((200, 520, w - 200, 520), fill=(20, 110, 112), width=5)
d.text((w / 2, 592), 'CheckONOFF', font=fu('Rubik-Bold', 100), fill=(196, 84, 20), anchor='mm'); d.text((w / 2, 690), 'las vacaciones de todos', font=fu('Rubik-Medium', 92), fill=osc, anchor='mm'); d.text((w / 2, 785), 'en un calendario', font=fu('Rubik-Medium', 92), fill=osc, anchor='mm'); print(d.textlength('¿Quién más salió', font=fu('Shrikhand', 134)), d.textlength('las vacaciones de todos', font=fu('Rubik-Medium', 92))); I.save(S / 'etiqueta.png')
