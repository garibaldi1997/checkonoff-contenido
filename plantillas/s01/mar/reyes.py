"""Sombras de los tres Reyes y del camello, en coordenadas de la pared (x, z; 1 = 10 cm).
Los cuerpos son de MakeHuman (CC0) y caminan con captura de movimiento real (CMU), con el codigo de plantillas/s53b/mie/gente.py. Coronas, barbas, tunicas y capas se dibujan encima.
sombra(t, ...) -> mapa 0..1 (1 = tapa la luz)."""
import sys, pathlib, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 's53b' / 'mie'))
from gente import *
X0, Z1, E = -10., 26., 40; GW, GH = 24 * E, 26 * E   # mapa: x de -10 a 14, z de 26 a 0
ESC = 7.7  # decimetros de pared por metro de persona
def px(x, z): return np.stack([(np.asarray(x) - X0) * E, (Z1 - np.asarray(z)) * E], -1)
def pol(m, x, z, v=1.): cv2.fillPoly(m, [np.round(px(x, z) * 16).astype(np.int32)], v, cv2.LINE_AA, 4)
def cat(P, n=10):
    P = np.array(P, float); Q = np.vstack([P[-1], P, P[0], P[1]]); o = []
    for i in range(1, len(P) + 1):
        for u in np.linspace(0, 1, n, False): o.append(.5 * (2 * Q[i] + (Q[i + 1] - Q[i - 1]) * u + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * u * u + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * u ** 3))
    return np.array(o)
def _rey(i):
    s = [dict(musc=.2, peso=.35, alto=.10), dict(musc=.1, peso=.0, alto=.22), dict(musc=.1, peso=.65, alto=.0)][i]
    q = Persona(1, [.75, .45, .6][i], s['musc'], s['peso'], s['alto'], 'sueter', 'corto', (), sem=i + 3)
    lleva = [brazo('L', (.12, -.97, .06), (-.55, .42, .74), 1., giro=.4), brazo('R', (.12, -.97, .02), (-.55, .34, .78), 1., giro=.4)]; q.dedo = {'L': .9, 'R': .9}; return q, lleva
CL = ['16_15', '07_04', '113_25']
class Rey:
    def __init__(s, i):
        s.i = i; s.a, ll = _rey(i); s.cae = 0.; s.a.anima(CL[i], 0, 0, 0, ciclo=True, reps=12, vel=1., fase=7 * i + 4, capas=ll + [mirada(lambda t: 0., lambda t: s.cae)])
        s.ca = s.a.ix['head']; s.lag = 0
    def puntos(s, fa, cae):  # fa: segundos caminados; cae: grados que baja la vista
        s.cae = cae; P = s.a.cuadro(fa); o = [s.a.X[0][0], 0, 0]; return P - o, s.a.M[s.ca].copy(), s.a.X[s.ca] - o, s.a.cabeza - s.a.H0[s.ca], s.a.X[s.a.ix['spine01']] - o, s.a.X[s.a.ix['lowerarm01.R']] - o, s.a.X[s.a.ix['wrist.R']] - o
    def dibuja(s, m, fa, x, w, vel):
        P, M, H, k, e, co, mu_ = s.puntos(fa, 15 * w); F = s.a.F; z = ESC; q = px(x + P[:, 0] * z, P[:, 1] * z); tri = np.round(q[F] * 16).astype(np.int32)
        b_, c_ = (tri[:, 1] - tri[:, 0]).astype(float), (tri[:, 2] - tri[:, 0]).astype(float); a = b_[:, 0] * c_[:, 1] - b_[:, 1] * c_[:, 0]
        for r in tri[np.abs(a) > 60]: cv2.fillConvexPoly(m, r, 1., cv2.LINE_8, 4)
        f = lambda X, Y: (x + np.asarray(X) * z, np.asarray(Y) * z)
        i = s.i; ph = 2 * np.pi * fa * .92; vai = (1 - w) * .03 * np.sin(ph + i) ; atr = .10 * vel
        ex, ey = e[0], e[1]; alt = ey + .06; ba = [.30, .24, .36][i]  # capa por la espalda y tunica al frente
        cx, cy = f([ex + .03, ex - .10, ex - .19 - .1 * atr, ex - .25 - .6 * atr, ex - .30 - 1.3 * atr + vai, ex - .34 - 2.2 * atr + 1.5 * vai, ex - .42 - 3.2 * atr + 2 * vai, ex + .20 + vai, ex + .23 + vai, ex + .16 + ba * .25, ex + .13 + ba * .2, ex + .11], [alt + .05, alt + .03, alt - .10, alt - .40, alt - .75, alt - 1.05, 0, 0, alt - .95, alt - .62, alt - .36, alt - .12]); C = cat(np.stack([cx, cy], 1)); pol(m, C[:, 0], C[:, 1])
        d_ = (mu_ - co)[:2]; mg = np.array([co[:2] + [-.05, .05], mu_[:2] + [0, .045], mu_[:2] + [.01, -.04], mu_[:2] + [-.05 + vai, -.22], co[:2] + d_ * .3 + [-.02 + vai, -.27], co[:2] + [-.06, -.12]]); C = cat(mg); pol(m, *f(C[:, 0], C[:, 1]))  # manga ancha
        # cabeza: corona, barba (en el marco de la cabeza)
        def ca(p): p = (M @ (np.atleast_2d(p) + k).T).T + H; return x + p[:, 0] * z, p[:, 1] * z
        u = np.linspace(0, 2 * np.pi, 49)
        bar = [np.array([[0, -.035, .070], [0, -.055, .105], [0, -.12, .118], [0, -.20, .10], [0, -.245, .075], [0, -.20, .035], [0, -.10, .0]]), np.array([[0, -.045, .075], [0, -.07, .108], [0, -.12, .105], [0, -.155, .085], [0, -.12, .04], [0, -.09, .0]]), np.array([[0, -.035, .065], [0, -.05, .112], [0, -.11, .135], [0, -.17, .12], [0, -.19, .07], [0, -.13, .0]])][i]; B = cat(bar, 6); pol(m, *ca(B))
        def banda(r0, r1, h0, h1):
            A = np.stack([np.sin(u) * r0[0], np.full(49, h0), np.cos(u) * r0[1]], 1); D_ = np.stack([np.sin(u) * r1[0], np.full(49, h1), np.cos(u) * r1[1]], 1); xx, zz = ca(np.vstack([A, D_])); h = cv2.convexHull(px(xx, zz).astype(np.float32)); cv2.fillPoly(m, [np.round(h * 16).astype(np.int32)], 1., cv2.LINE_AA, 4)
        def bola(p, r): xx, zz = ca(p); c = px(xx, zz)[0]; cv2.circle(m, tuple(np.round(c * 16).astype(int).tolist()), int(r * z * E * 16), 1., -1, cv2.LINE_AA, 4)
        if i == 0:  # corona alta de picos
            banda((.098, .118), (.104, .124), .045, .105)
            for j in range(8):
                g = j * np.pi / 4 + .2; c = np.array([np.sin(g) * .104, 0, np.cos(g) * .124]); d = np.array([np.cos(g) * .104, 0, -np.sin(g) * .124]) * .40; tp = c * 1.14 + [0, .235, 0]; pol(m, *ca(np.array([c - d + [0, .10, 0], tp, c + d + [0, .10, 0]]))); bola(tp, .013)
        if i == 1:  # turbante con corona chica y pluma
            pol(m, *ca(cat(np.array([[0, .012, .125], [0, .06, .172], [0, .125, .170], [0, .185, .10], [0, .20, -.02], [0, .175, -.13], [0, .09, -.185], [0, .0, -.165], [0, -.045, -.10]]), 8))); banda((.09, .10), (.10, .11), .185, .212)
            for j in range(7): g = j * 2 * np.pi / 7; c = np.array([np.sin(g) * .10, 0, np.cos(g) * .11]); d = np.array([np.cos(g) * .10, 0, -np.sin(g) * .11]) * .44; tp = c * 1.1 + [0, .278, 0]; pol(m, *ca(np.array([c - d + [0, .208, 0], tp, c + d + [0, .208, 0]])))
            fl = .012 * np.sin(ph); pol(m, *ca(cat(np.array([[0, .10, .135], [0, .20, .150], [0, .30, .125 + fl], [0, .365, .055 + 2 * fl], [0, .33, .045 + 2 * fl], [0, .27, .092 + fl], [0, .19, .122]]), 8)))
        if i == 2:  # corona cerrada con arcos y remate
            banda((.102, .122), (.108, .128), .045, .10)
            for g in (0, np.pi / 3, 2 * np.pi / 3):
                a_ = np.linspace(-1, 1, 21); arr = np.stack([np.sin(g) * .112 * a_, .10 + .115 * (1 - np.abs(a_) ** 2.6), np.cos(g) * .135 * a_], 1); xx, zz = ca(arr); cv2.polylines(m, [np.round(px(xx, zz) * 16).astype(np.int32)], False, 1., 6, cv2.LINE_AA, 4)
            bola([0, .235, 0], .020); pol(m, *ca(np.array([[0, .24, -.007], [0, .30, -.007], [0, .30, .007], [0, .24, .007]]))); pol(m, *ca(np.array([[0, .268, -.024], [0, .282, -.024], [0, .282, .024], [0, .268, .024]])))
            for j in range(8): g = j * np.pi / 4; bola([np.sin(g) * .110, .108, np.cos(g) * .130], .012)
        # regalo entre las manos
        gx, gy = mu_[0] + .085, mu_[1] + .045
        if i == 0: R_ = [(-.09, .0), (.10, .0), (.10, .10), (.105, .10), (.10, .135), (.06, .165), (-.05, .165), (-.09, .135), (-.095, .10), (-.09, .10)]
        elif i == 1: R_ = [(-.035, 0), (.045, 0), (.05, .02), (.02, .035), (.075, .075), (.08, .12), (.045, .165), (.03, .175), (.045, .20), (.012, .225), (.012, .25), (-.002, .25), (-.002, .225), (-.035, .20), (-.02, .175), (-.035, .165), (-.07, .12), (-.065, .075), (-.01, .035), (-.04, .02)]
        else: R_ = [(-.05, 0), (.06, 0), (.03, .02), (.02, .05), (.075, .075), (.085, .13), (.06, .17), (.015, .20), (.008, .22), (-.003, .20), (-.05, .17), (-.075, .13), (-.065, .075), (-.01, .05), (-.02, .02)]
        R_ = np.array(R_); pol(m, *f(gx + R_[:, 0], gy + .01 + R_[:, 1]))
def camello(m, x, z, baja, masca=0., t=0.):
    """perfil de cabeza y cuello que entra por la izquierda viendo a la derecha; baja 0..1 agacha la cabeza"""
    a = np.radians(10 - 52 * baja); Rm = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); c = np.array([x, z]); T = lambda P: P @ Rm.T + c
    cab = np.array([[-.95, .05], [-.92, .52], [-.55, .74], [-.12, .72], [.12, .60], [.55, .50], [1.10, .47], [1.55, .50], [1.88, .40], [2.04, .16], [2.02, -.10], [1.88, -.22], [1.72, -.16], [1.80, -.34 - masca], [1.72, -.52 - masca], [1.45, -.50 - masca], [1.05, -.36 - masca * .5], [.60, -.36], [.10, -.52], [-.40, -.70], [-.85, -.55]])
    ore = np.array([[-.70, .60], [-.98, .80], [-1.05, 1.06], [-.86, 1.10], [-.62, .90], [-.50, .72]]); cop = np.array([[-.75, .55], [-.62, .92], [-.42, .84], [-.28, 1.00], [-.10, .82], [.05, .84], [.02, .60]])
    for P in (cab, ore, cop): Q = cat(T(P), 8); pol(m, Q[:, 0], Q[:, 1])
    n0, n1 = T(np.array([[-.80, .42], [-.15, -.55]])); g = np.linspace(0, 1, 40)[:, None]; be = lambda p, q, r, s: (1 - g) ** 3 * p + 3 * g * (1 - g) ** 2 * q + 3 * g * g * (1 - g) * r + g ** 3 * s
    hb = 2.6 * baja  # al agacharse el cuello viene de arriba
    A = be(n0, n0 + [-1.0, -.7 + .9 * baja], np.array([x - 3.2, z - 2.6 + hb]), np.array([x - 6.5, z - .6 + hb])); B_ = be(np.array([x - 6.5, z - 3.6 + hb * .6]), np.array([x - 2.6, z - 4.6 + hb]), n1 + [-.55, -1.7 + .9 * baja], n1); Q = np.vstack([A, B_]); pol(m, Q[:, 0], Q[:, 1])
    for i, k in enumerate((6, 13, 20, 27, 33)):  # borlas del arnes
        p = B_[k]; v = .10 * np.sin(t * 5 + i); q = p + [v, -.52]; cv2.line(m, tuple(px(*p).astype(int).tolist()), tuple(px(*q).astype(int).tolist()), 1., 5, cv2.LINE_AA); pol(m, q[0] + np.array([-.07, .07, .17 + v * .4, -.17 + v * .4]), q[1] + np.array([.10, .10, -.36, -.36])); cv2.circle(m, tuple(px(q[0], q[1] + .06).astype(int).tolist()), 6, 1., -1, cv2.LINE_AA)
_R = None
def sombra(t, ev):
    """t en segundos; ev: para = cuando se detiene el primero, vel = dm/s"""
    global _R
    if _R is None: _R = [Rey(i) for i in range(3)]
    m = np.zeros((GH, GW), np.float32); fin = [4.75, .75, -3.35]; v = ev.get('vel', 3.6); fr = .8
    for i, r in enumerate(_R):
        d = ev['para'] + i * .22 - t; q = (v * d * d / (2 * fr) if d < fr else v * (d - fr / 2)) if d > 0 else 0; x = fin[i] - q; w = float(suave(-d, -.35, .45)); ve = float(np.clip(d / fr, 0, 1))
        fa = 6.0 - q / v * .80 + (.05 * np.sin(-d * 1.9) * w)  # los pasos van con lo que avanza
        if x > -13: r.dibuja(m, fa, x, w * ev.get('inclina', 1), ve)
    return np.clip(m, 0, 1)
def sombra_camello(t, ev, cx, cz, s=.8):
    """entra por la izquierda, baja al vaso (cx, cz = punta del hocico al beber) y levanta la cabeza"""
    m = np.zeros((GH, GW), np.float32); k = t - ev['bebe']; e = float(suave(k, -.95, -.30)); b = float(suave(k, -.22, .36) * (1 - suave(k, 1.6, 2.2))); tr = np.sin(k * 24) * (.3 < k < 1.3)
    camello(m, 0, 13, b, .06 + .05 * tr, k); a = np.radians(10 - 52 * b); R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); h = R @ np.array([1.95, -.25]) + [0, 13]  # hocico
    X = cx - 3.2 * (1 - e) + 1.1 * (1 - b) * e; Z = cz + 2.7 * (1 - b); o, d = px(*h), px(X, Z); return np.clip(cv2.warpAffine(m, np.float32([[s, 0, d[0] - s * o[0]], [0, s, d[1] - s * o[1]]]), (GW, GH)), 0, 1)
if __name__ == '__main__':
    ev = dict(para=2.9, bebe=1.); O = [sombra(float(x), ev)[4 * E:19 * E, 3 * E:20 * E] for x in sys.argv[2:]] + [sombra_camello(x, ev, -1.55, 8.75)[4 * E:19 * E, 4 * E:15 * E] for x in (.5, .9, 1.6)]
    cv2.imwrite(sys.argv[1], (255 - np.hstack(O) * 255).astype('uint8'))
