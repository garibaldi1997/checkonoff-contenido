"""Recibos de nomina de utileria: sin nombres, sin montos. python recibo.py <salida.png>"""
import sys, pathlib, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = pathlib.Path(__file__).resolve().parent; F = lambda s: ImageFont.truetype(str(A / 'fuentes/Gabarito-600.ttf'), s); W, H = 1000, 1290; I = Image.new('RGB', (W, H), (247, 244, 236)); d = ImageDraw.Draw(I); T = (38, 40, 48)
d.rectangle((60, 60, W - 60, 190), fill=(44, 62, 88)); d.text((W / 2, 126), 'RECIBO DE NÓMINA', font=F(82), fill=(250, 248, 240), anchor='mm')
for i, (a, b) in enumerate((('Semana', '6 días'), ('Hora de salida', '6:00'), ('Horas extra', '2 h 30'))):
    y = 300 + i * 190; d.text((80, y), a, font=F(78), fill=T, anchor='lm'); d.text((W - 80, y), b, font=F(86), fill=T, anchor='rm'); d.line((70, y + 88, W - 70, y + 88), fill=(150, 150, 150), width=3)
d.line((300, 1130, 700, 1130), fill=T, width=4); d.text((W / 2, 1175), 'Firma', font=F(54), fill=(90, 92, 100), anchor='mm')
for k in range(4): d.rounded_rectangle((80, 900 + k * 40, 80 + (560, 430, 620, 300)[k], 914 + k * 40), 7, fill=(205, 204, 200))
c = Image.new('L', (W, H), 0); q = ImageDraw.Draw(c); th = np.linspace(-.4, 6.5, 120); pts = [(790 + (182 + 9 * t) * np.cos(t) * .98, 682 + (74 + 3 * t) * np.sin(t)) for t in th]; q.line(pts, fill=255, width=11, joint='curve'); I.paste((196, 30, 34), (0, 0), c.filter(ImageFilter.GaussianBlur(1))); I.save(sys.argv[1])
