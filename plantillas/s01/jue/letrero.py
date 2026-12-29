"""El letrero pintado a mano, sin sol ni sombra (eso lo pone Blender).  python letrero.py <tx>"""
import sys, pathlib, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = pathlib.Path(__file__).resolve().parent; r = np.random.default_rng(3); W, H = 1400, 1000; I = Image.new('RGB', (W, H), (238, 234, 222)); d = ImageDraw.Draw(I)
f = lambda s: ImageFont.truetype(str(A / 'fuentes/PermanentMarker.ttf'), s)
def linea(t, s, y, giro=0., c=(24, 26, 38)):
    F = f(s); w = F.getlength(t); L = Image.new('L', (W, int(s * 1.7))); ImageDraw.Draw(L).text((W / 2 - w / 2, s * .2), t, font=F, fill=255); L = L.rotate(giro, Image.BICUBIC); I.paste(Image.new('RGB', L.size, c), (0, int(y)), L)
linea('NO SIRVE', 255, 20, .8); linea('EL TIMBRE', 238, 285, -.5); d.line((190, 640, 1215, 628), fill=(24, 26, 38), width=13); linea('TOQUE FUERTE', 158, 690, .6)
a = np.asarray(I).astype(np.float32); n = np.asarray(Image.fromarray((r.random((25, 35)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255; m = np.asarray(Image.fromarray((r.random((250, 350)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
osc = (a.mean(2) < 120)[..., None]; a = a * (.93 + .09 * n[..., None]) ; a = np.where(osc, a + 26 * (m[..., None] > .66), a)  # tinta gastada
yy = np.linspace(0, 1, H)[:, None, None]; a *= 1 - .10 * yy * n[..., None]; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)).save(sys.argv[1] + '/letrero.png')
