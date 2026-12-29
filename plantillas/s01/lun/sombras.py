"""Sombras de los dos sobre el azulejo: cuerpos MakeHuman (CC0) con captura de movimiento CMU (gente.py del reel del 30/12).
actua(quien, t, E) -> mascara 0..1 de 1920x1080 en el encuadre abierto (toma A)."""
import sys, pathlib, functools, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 's53b/mie'))
from gente import *
from pinta import Cam, raster
CAM_ = Cam(1080 / 560, 0, 1000, 1.2, 40.)
s01 = lambda t, a, b: float(np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1)))
JARRA = ((.80, -.62, -.22), (-.80, -.62, .12)); TEL = ((.86, -.58, .12), (-.50, .90, .05)); CABEZA = ((.80, .50, .10), (-.92, .42, -.08)); ABRE = ((.42, -.86, .25), (.62, .30, .60)); BAJO = ((.16, -.98, .02), (.05, -.98, .22))
def mz(l): # l = [(peso, pose)...] mezcla de poses
    w = sum(p for p, _ in l); return [tuple(sum(p * np.array(q[k]) for p, q in l) / w) for k in (0, 1)]
def capa(l, plan):
    """plan = [(t, pose)]: pasa de una pose a otra en 0.45 s"""
    def en(t):
        o = np.array(plan[0][1], float)
        for (a, p) in plan[1:]: k = s01(t, a, a + .42); o = o * (1 - k) + np.array(p, float) * k
        return o
    return brazo(l, lambda t: tuple(en(t)[0]), lambda t: tuple(en(t)[1]), 1.)
@functools.lru_cache(None)
def elenco(E):
    E = dict(E); f = {k: E[k] for k in E}
    el = Persona(1, .62, .1, .62, .10, 'camisa', 'corto', (), sem=2); ella = Persona(0, .45, 0, .22, .16, 'camisa', 'chongo', (), sem=8)
    j, h, hij, ab = E['corteJ'], E['f_d6'], E['f_d7'], E['f_d5']
    # el: llega, manos a la cintura; "¿que todos la misma semana?" abre las manos; hace como que habla por telefono; "hijole": manos a la cabeza
    cR = capa('R', [(0, BAJO), (E['f_d1'] + 1.25, JARRA), (ab + .55, ABRE), (E['f_e7'] + .3, JARRA), (h + .30, TEL), (E['f_e8'] + .75, BAJO), (hij - .25, CABEZA), (E['f_e9'] + .85, BAJO)]); cL = capa('L', [(0, BAJO), (E['f_d1'] + 1.35, JARRA), (ab + .62, ABRE), (E['f_e7'] + .4, JARRA), (hij - .18, CABEZA), (E['f_e9'] + .95, BAJO)])
    cab = mirada(lambda t: -8 * s01(t, h, h + .4) + 8 * s01(t, hij - .3, hij), lambda t: 16 * s01(t, hij, hij + .5))
    el.anima('77_02', 0, 0, -78, vel=.8, fase=10, capas=[cR, cL, cab])
    eR = capa('R', [(0, BAJO), (E['f_e7'] + .15, ((.40, -.88, .28), (.10, .45, .88))), (E['f_e7'] + 1.7, ABRE), (E['f_e7'] + 2.9, BAJO), (E['f_e8'] - .05, ((.30, -.92, .30), (-.05, .80, .62))), (E['f_e8'] + 1.6, BAJO)])
    eL = capa('L', [(0, BAJO)])  # el brazo de adentro abajo: si no, parece que se dan la mano
    no = lambda t: (17 * np.sin(2 * np.pi * 2.1 * (t - E['f_e8'])) * np.exp(-max(t - E['f_e8'], 0) / .8) if t > E['f_e8'] else 0)
    ella.anima('139_02', 0, 0, -112, vel=.7, fase=20, capas=[eR, eL, mirada(no)]); return el, ella
def sombra(quien, t, E, x, y=0., esc=1., giro=0.):
    """x: centro en pixeles; esc: tamaño; regresa mascara"""
    q = elenco(tuple(sorted(E.items())))[quien]; P = q.cuadro(t).copy(); c = CAM_; P[:, 0] -= q.x0; r = raster(c, P, q.F, np.zeros_like(P), q.C, 1); M = np.zeros((1920, 1080), np.float32)
    if r is None: return M
    y0, x0, a = r[:3]; M[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a[:1920 - y0, :1080 - x0]; T = np.float32([[esc, 0, x - 540 * esc], [0, esc, y + 1000 * (1 - esc)]]); M = cv2.morphologyEx(M, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); return cv2.warpAffine(M, T, (1080, 1920), flags=cv2.INTER_LINEAR)
if __name__ == '__main__':
    import json; D = json.load(open(sys.argv[1])); E = dict(D['ev']); E.update({'f_' + x['id']: x['t'] for x in D['frases']}); o = []
    for t in [4., E['f_d5'] + 1.3, E['f_e7'] + 1, E['f_e7'] + 2.5, E['f_d6'] + 1.1, E['f_e8'] + .6, E['f_d7'] + .4]: m = np.maximum(sombra(0, t, E, 800, 0), sombra(1, t, E, 270, 0)); o.append(cv2.resize(255 - m * 200, (270, 480), interpolation=cv2.INTER_AREA))
    cv2.imwrite(sys.argv[2], np.hstack(o))
