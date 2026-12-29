"""Texturas: sobre de la carta y ticket. python papeles.py <salida>"""
import sys, pathlib, numpy as np
from PIL import Image, ImageDraw, ImageFont
AQ = pathlib.Path(__file__).resolve().parent; T = pathlib.Path(sys.argv[1]); K = lambda s, w=700: ImageFont.truetype(str(AQ / f'fuentes/Kalam-{w}.ttf'), s)
def papel(w, h, c, s=1): r = np.random.default_rng(s); n = r.normal(size=(h, w, 1)) * 2.2 + np.array(Image.fromarray((r.random((h // 60 + 2, w // 60 + 2)) * 255).astype('uint8')).resize((w, h), 3))[..., None] / 255 * 5; return Image.fromarray(np.clip(np.array(c) + n - 3, 0, 255).astype('uint8'))
W, H = 1240, 1860; I = papel(W, H, (250, 246, 236)); d = ImageDraw.Draw(I); tinta = (28, 52, 92)
# borde de correo hecho con crayon: rojo, morado, mostaza
d.text((W / 2, 330), 'Para: los Reyes', font=K(150, 400), fill=tinta, anchor='mm')
d.text((W / 2, 520), 'De:', font=K(170, 400), fill=tinta, anchor='mm'); d.text((W / 2, 735), 'Nómina', font=K(330), fill=(190, 38, 28), anchor='mm')
for i in range(26):
    x = i * 50 - 10; d.polygon([(x, 0), (x + 30, 0), (x + 5, 60), (x - 25, 60)], fill=[(196, 52, 38), (112, 58, 140), (222, 160, 40)][i % 3])
I.save(T / 'sobre.png')
W, H = 980, 1950; I = papel(W, H, (252, 251, 246), 2); d = ImageDraw.Draw(I); n = (38, 42, 48); r = (190, 38, 28); g = (150, 150, 150)
# arriba queda libre: ahi reel.py pega el logo oficial (marca/logo-checkonoff.png) con sus colores exactos
d.text((W / 2, 545), 'Entradas, 6 de enero', font=K(92, 400), fill=n, anchor='mm')
for i, h in enumerate(('3:07', '3:08', '3:09')): d.text((W / 2, 685 + i * 137), h + ' a. m.', font=K(142), fill=n, anchor='mm')
d.line([(50, 1058), (W - 50, 1058)], fill=g, width=4); d.text((W / 2, 1150), 'Los tres checaron.', font=K(109), fill=r, anchor='mm')
I.save(T / 'ticket.png')
