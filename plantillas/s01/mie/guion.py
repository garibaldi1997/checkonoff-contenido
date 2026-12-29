"""Tiempos y posiciones: lo comparten el dibujo 3D, los letreros y el sonido. Todo sale de tiempos.json (la voz manda)."""
import json, math, sys, pathlib
D = json.load(open(pathlib.Path(sys.argv[1]) / 'tiempos.json')); F = D['frases']; DUR = D['dur']; FPS = 30
P = lambda k, i=0: F[k]['w'][i]['t']; FI = lambda k: F[k]['f']
R, SEP, ALTO, ASA = .9, 2.35, 1.42, .6  # radio de la boca, separacion entre lugares, alto del vaso, rumbo del asa
cl = lambda x: min(1, max(0, x)); sm = lambda x: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(cl(x)); lerp = lambda a, b, u: a + (b - a) * u
sube_ = lambda t, a: 1 - (1 - cl((t - a) / .34)) ** 3; baja_ = lambda t, a: cl((t - a) / .24) ** 2.2
# --- levantadas: (vaso, sube, baja). El primero ya esta arriba en el cuadro 0
b0 = P('ojo', 7) - .30
D1_ = .95; r1, k1 = P('toca', 3) - .22, P('cambio', 4) - .10
a2 = max(P('ama', 0) - .30, k1 + D1_ + .32); k2 = max(P('ama', 1) + .30, a2 + .34)
s3, k3 = FI('pulgar') + .10, P('es', 0) + .02
D1, D2, D3 = .95, .85, 1.05
LEV = [('rojo', -9, b0), ('rojo', r1, k1 + D1 + .22), ('azul', k1 - .34, k1 + D1 + .04), ('azul', a2, k2 + D2 + .20), ('amarillo', k2 - .36, k2 + D2 + .04),
       ('amarillo', s3, k3 + D3 + .20), ('rojo', s3 + .10, k3 + D3 + .04)]
REVE = P('rojo', 0) - .24; LEV.append(('rojo', REVE, 1e9))
LLAVE = [(k1, D1, -SEP, 0, 1.05), (k2, D2, 0, SEP, 1.05), (k3, D3, SEP, -SEP, 1.48)]
# --- los cuatro cambios de lugar aprobados: quien va por delante, quien por atras
TC = FI('es') + .62; dc = [.86, .82, .78, .78]; esp = .06; CAM = []; t = max(TC, k3 + D3 + .62)
orden = ['rojo', 'azul', 'amarillo']; ORDENES = [list(orden)]
for (i, j), d in zip(((0, 1), (1, 2), (0, 2), (0, 1)), dc):
    CAM.append((t, d, orden[i], orden[j], i, j)); orden[i], orden[j] = orden[j], orden[i]; ORDENES.append(list(orden)); t += d + esp
assert ORDENES[-1] == ['amarillo', 'rojo', 'azul'], ORDENES
QUIETO = t; X = [-SEP, 0, SEP]
CIERRE = P('fin', 0) - .55; VOLTEA = P('fin', 5) - .12; RA, RB = FI('q2') - .10, REVE - .04
def vaso(c, t):
    """x, y, z, inclinacion (hacia atras) del vaso c en el segundo t"""
    i = ['rojo', 'azul', 'amarillo'].index(c); x, y = X[i], 0
    for t0, d, a, b, p, q in CAM:
        if c not in (a, b) or t < t0: continue
        u = sm((t - t0) / d) if t < t0 + d else 1; m, h = (X[p] + X[q]) / 2, (X[q] - X[p]) / 2; th = math.pi * u; av = 1.56 if q - p == 1 else 2.2 if c == a else 2.15
        if c == a: x, y = m - h * math.cos(th), -av * math.sin(th)   # el de la izquierda pasa por delante
        else: x, y = m + h * math.cos(th), av * math.sin(th)
    u = 0
    for v, s, b in LEV:
        if v == c and t >= s: u = (1 if s < 0 else sube_(t, s)) * (1 - baja_(t, b))
    s = u * .05 * math.sin(t * 5.2) + (.16 * math.exp(-t * 1.6) * math.sin(t * 9) if c == 'rojo' and t < 2 else 0)
    return x, y + .78 * u, 1.5 * u + s, .62 * u + s * .5
def llave(t):
    x, y, r, v = -SEP, 0, 0, 0
    for t0, d, a, b, dip in LLAVE:
        if t >= t0: u = sm((t - t0) / d); x, y, r = lerp(a, b, u), -dip * math.sin(math.pi * u) ** (.8 if dip < 1.2 else .55), .30 * math.sin(2 * math.pi * u) * (1 if b > a else -1)
    if t < 1.3: r += .22 * math.sin(t * 11) * math.exp(-t * 2.4)
    if CAM[0][0] < t < CIERRE: x, y = vaso('rojo', t)[:2]; y = 0 if t > QUIETO else y  # viaja escondida en el rojo
    if t >= CIERRE: x, y = 0, 0
    if t > VOLTEA: v = sm((t - VOLTEA) / .52)
    return x, y, r, v
def reloj(t):
    """y del reloj de arena y cuanto ha caido (0-1); None si no sale"""
    if t < RA - .5 or t > REVE + .5: return None
    return -3.35 - 3.0 * (1 - sube_(t, RA - .42)) - 3.6 * sm((t - REVE + .02) / .42), cl((t - RA) / (RB - RA))
TOMA = lambda t: 'cerca' if t >= CIERRE else 'mesa'
hu = lambda c, t: X[ORDENES[sum(t >= z[0] + z[1] for z in CAM)].index(c)]
ES = P('grupo', 2) + .12; CU = P('cubre', 0) - .16; PU = P('pulgar', 4) - .08; VA = CAM[0][0] - .38; CH = P('sabe', 0) - .10; MU = P('carne', 1) - .06
EV = dict(baja=[(b + .22, c, hu(c, b), 1) for c, s, b in LEV if b < 1e6], sube=[(s, c, hu(c, s)) for c, s, b in LEV if s > 0], llave=[(a, d, x, y) for a, d, x, y, _ in LLAVE], cambios=[(a, d) for a, d, *_ in CAM],
          carta=[ES + .16, CU + .16, PU + .16, CH + .18, CH + .40, CH + .62, MU + .42], vuela=[VA, MU], arena=(RA, RB), reve=REVE, voltea=VOLTEA, marca=FI('fin') + .12, cierre=CIERRE)
if __name__ == '__main__':  # revision numerica: ningun vaso atraviesa a otro (boca, asa) y el rojo acaba en medio
    AS = [(q * math.cos(ASA + e), q * math.sin(ASA + e)) for q, e in ((1.29, 0), (1.27, .07), (1.27, -.07), (1.1, .08), (1.1, -.08))]
    peor = [9, 0, '']; asa = [9, 0, '']; fuera = (0, 0, '')
    for k in range(int(DUR * 240)):
        t = k / 240
        if t >= CIERRE: break
        V = {c: vaso(c, t) for c in ('rojo', 'azul', 'amarillo')}
        for a in V:
            for b in V:
                if a == b or abs(V[a][2] - V[b][2]) > 1.3: continue
                d = math.dist(V[a][:2], V[b][:2]) - 2 * R; e = min(math.dist((V[a][0] + p, V[a][1] + q), V[b][:2]) for p, q in AS) - .83
                if d < peor[0]: peor = [d, t, a + '/' + b]
                if e < asa[0]: asa = [e, t, a + '/' + b]
        x, y, r, _ = llave(t)
        for c in V:  # la llave (0.78 de radio) solo puede tocar un vaso que este arriba
            dd = math.dist((x, y), V[c][:2])
            if V[c][2] < .1 and .28 < dd < R + .62: fuera = max(fuera, (round(R + .62 - dd, 2), round(t, 2), c))
    print('hueco minimo entre bocas', peor, '| asa', asa, '| llave dentro de la pared', fuera)
    print('ordenes', ORDENES, 'final x rojo', vaso('rojo', QUIETO)[0], 'llave', llave(QUIETO)); print({k: v for k, v in EV.items()})
