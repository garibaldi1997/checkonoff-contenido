"""Tiempos del reel. Todo (imagen y sonido) sale de aquí."""
import numpy as np
from materia import numero, escribir, curva, densificar, AZUL, ROJO, NUM
FPS = 12; DUR = 26.75
# (archivo de voz, desde, hasta en el archivo, segundo en el reel)
VOZ = [('01', .05, .96, .05), ('01', 1.13, 1.78, 1.12), ('02', .04, 1.2, 1.98), ('11', .04, 2.6, 3.72), ('11', 3.08, 4.15, 6.45),
       ('04', .04, 1.0, 7.72), ('04', 1.06, 1.8, 9.02), ('05', .04, 1.2, 10.05), ('06', .04, .95, 11.75), ('06', 1.55, 2.25, 12.85), ('06', 2.9, 4.05, 13.7),
       ('07', .04, 1.25, 15.15), ('08', .04, 1.85, 16.5), ('08', 2.44, 3.35, 18.4), ('09', .04, .5, 20.45), ('09', .68, 1.45, 20.95), ('10', .04, .75, 21.75), ('10', 1.4, 2.3, 22.5)]
FILAS = ['LUNES', 'MARTES', 'MIÉRCOLES', 'JUEVES', 'VIERNES', 'SÁBADO']; Y0, DY = 452, 80
def fila(i): return Y0 + i * DY                                    # renglón de cada día
# trazos: (t0, t1, capa, puntos, radio, color)
T = []
def poner(capa, trazos, t0, t1, r, color, aire=.12):
    L = [np.hypot(*np.diff(p, axis=0).T).sum() for p in trazos]; hueco = [aire * np.mean(L)] * (len(L) - 1) + [0]; tot = sum(L) + sum(hueco); t = t0
    for p, l, h in zip(trazos, L, hueco):
        T.append((t, t + l / tot * (t1 - t0), capa, p, r, color)); t += (l + h) / tot * (t1 - t0)
poner('hoja', [curva([(34, 300), (140, 262), (270, 226), (428, 190)])], -1, -.5, 9, ROJO)
poner('hoja', [curva([(44, 196), (150, 226), (290, 268), (432, 312)])], -.3, .25, 9, ROJO)
poner('hoja', numero('4', 520, 160, 158, 112, 2) + numero('6', 650, 156, 164, 112, 3), 1.95, 2.95, 9, AZUL)
poner('hoja', numero('h', 790, 208, 110, 92, 4), 3.0, 3.25, 7.5, AZUL)
poner('hoja', escribir('máximo 2027', 556, 120, 52, 6, ancho=304)[0], 3.4, 4.08, 3.6, AZUL)
for i in range(5): poner('hoja', numero('v', 598 + (i * 37 % 13), fila(i) - 42 + (i * 29 % 7), 42, 70, 10 + i), 4.5 + i * .4, 4.5 + i * .4 + .28, 7, AZUL)
poner('hoja', [curva([(396, fila(5) + 4), (440, fila(5) - 15), (502, fila(5) - 38)])], 8.3, 8.55, 7, ROJO)
poner('hoja', numero('6', 592, fila(5) - 46, 58, 44, 20) + numero('h', 656, fila(5) - 36, 48, 42, 21), 9.0, 9.75, 7, AZUL)
poner('hoja', [curva([(516, 350), (640, 339), (770, 345), (884, 332)]), curva([(560, 366), (700, 357), (846, 353)])], 10.1, 10.75, 6.5, AZUL)
poner('hoja', escribir('Mismo sueldo', 78, 998, 72, 5, ancho=392)[0], 11.75, 13.1, 4.9, AZUL)
poner('hoja', [curva([(440, 916), (300, 893), (140, 902), (44, 942), (40, 1002), (120, 1036), (290, 1040), (440, 1018), (492, 972), (462, 922), (400, 898), (350, 893)])], 13.7, 14.35, 5.6, ROJO)
_n = escribir('¿Y si no?', 30, 82, 56, 31, ancho=240)[0]
poner('nota', _n, 15.35, 16.2, 4.6, AZUL)
poner('nota', escribir('+2 h extra', 26, 166, 64, 32, ancho=292)[0], 16.5, 17.3, 5, ROJO); poner('nota', escribir('por persona', 28, 230, 52, 33, ancho=284)[0], 17.4, 18.2, 4.4, ROJO)
poner('nota', escribir('DOBLES', 40, 312, 66, 34, ancho=262)[0], 18.4, 19.1, 5.6, ROJO)
T.sort(key=lambda q: q[0])
NOTA = (15.05, 20.5)                                               # aparece, se arranca
CINTAS = [21.75, 22.17, 22.59, 22.92]; ENDEREZA = 21.5; CAPTURA = 23.75; SELLO = 23.35; LOGO = (772, 1414, 296)   # centro x, y y ancho de la calcomanía con el logo (tablero)
# cámara: (t, cx, cy, zoom, giro°, perspectiva)
CAM = [(-1, 540, 880, 1.12, -.5, 5e-5), (4.05, 540, 880, 1.12, -.5, 5e-5), (4.4, 536, 1060, 1.18, .5, 3e-5), (9.75, 536, 1060, 1.18, .5, 3e-5), (10.08, 545, 900, 1.07, -.4, 4e-5), (11.2, 545, 900, 1.07, -.4, 4e-5),
       (11.7, 530, 1210, 1.18, -.4, 3e-5), (14.8, 530, 1210, 1.18, -.4, 3e-5), (15.15, 556, 1240, 1.06, .3, 2e-5), (21.1, 556, 1240, 1.06, .3, 2e-5), (21.6, 540, 1042, .885, 0, 0), (99, 540, 1042, .885, 0, 0)]
