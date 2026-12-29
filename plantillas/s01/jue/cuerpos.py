"""Mallas de gente para escena.py: el tecnico (gorra, camisa, mochila) y su mano con guante.  python cuerpos.py <tx>
Cuerpos MakeHuman (CC0) y postura de captura CMU, por medio de plantillas/s53b/mie/gente.py."""
import sys, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 's53b/mie')); from gente import *
sal = pathlib.Path(sys.argv[1])
def tecnico(carga=()): return Persona(1, .30, .15, .12, .15, 'camisa', 'gorra', carga, col=((.13, .19, .30), (.10, .10, .11)), sem=3)
def mano(curva, sep=(0, 0, 0, 0, 0), l='R', infla=.0042):
    """curva[dedo 1..5] = giros de sus tres falanges (rad, hacia la palma). Regresa malla en marco propio:
    origen muneca; x hacia el pulgar, y hacia los dedos, z hacia la palma"""
    V0, F0, sk, B, PA, W = base(); V = cuerpo(1, .3, .2, .05, .1); jn = sk['joints']; J = {k: V[v].mean(0) for k, v in jn.items()}; H = np.array([J[sk['bones'][b]['head']] for b in B]); T = np.array([J[sk['bones'][b]['tail']] for b in B]); ix = {b: i for i, b in enumerate(B)}
    w = ix['wrist.' + l]; g = lambda n: H[ix[f'{n}.{l}']]; f = g('finger3-1') - H[w]; f /= np.linalg.norm(f); a, b = g('finger2-1') - H[w], g('finger5-1') - H[w]; n = np.cross(a, b); n /= np.linalg.norm(n)
    if n[1] > 0: n = -n  # palma hacia abajo en pose T
    lado = g('finger2-1') - g('finger5-1'); lado -= f * (lado @ f); lado /= np.linalg.norm(lado); dors = -n
    M = np.tile(np.eye(3), (len(B), 1, 1)); X = H.copy()
    for d in range(1, 6):
        for k in range(1, 4):
            i = ix[f'finger{d}-{k}.{l}']; p = PA[i]; X[i] = X[p] + M[p] @ (H[i] - H[p]); v = T[i] - H[i]; v /= np.linalg.norm(v); eje = np.cross(v, n if d > 1 else (n * .55 - lado * .85)); eje /= np.linalg.norm(eje); R = Ro.from_rotvec(eje * curva[d - 1][k - 1])
            if k == 1 and sep[d - 1]: R = Ro.from_rotvec(dors * sep[d - 1]) * R
            M[i] = M[p] @ R.as_matrix()
    t = X - np.einsum('bij,bj->bi', M, H); ws = W; P = np.einsum('vb,bij,vj->vi', ws, M, V) + ws @ t
    Fb = F0['body']; q = ws[:, [i for i, b_ in enumerate(B) if b_.endswith('.' + l) and ('wrist' in b_ or 'finger' in b_ or 'metac' in b_)]].sum(1); br = ws[:, [i for i, b_ in enumerate(B) if b_.endswith('.' + l) and 'lowerarm' in b_]].sum(1)
    m = (q + br)[Fb].min(1) > .55; FF = Fb[m]; P = suaviza(P, FF, len(P), 3, .5); N = normales(P, FF); P = P + N * infla * (.4 + .6 * np.clip(q * 1.5, 0, 1))[:, None]; P = suaviza(P, FF, len(P), 2, .5)
    u, inv = np.unique(FF, return_inverse=True); Q = (P[u] - H[w]) @ np.stack([lado, f, -dors], 1); piel = np.clip(q[u], 0, 1)
    Nr = normales(V, FF) @ n; pu = ws[:, [i for i, b_ in enumerate(B) if b_.endswith('-3.' + l) and 'finger' in b_]].sum(1); hule = np.clip(Nr * 1.4 + .32, 0, 1) + np.clip(pu * 1.3 - .25, 0, 1); hule = suaviza(np.c_[hule, hule, hule], FF, len(P), 4)[:, 0]; return Q, inv.reshape(-1, 3), piel, np.clip(hule[u], 0, 1)
if __name__ == '__main__':
    R = 1.0
    dedo = mano([(.5, .5, .5), (.05, .12, .10), (1.15, 1.35, .8), (1.25, 1.4, .8), (1.3, 1.4, .8)]); agarra = mano([(.10, .30, .35), (.42, .62, .42), (.46, .66, .45), (.50, .68, .45), (.55, .70, .45)], (0, 0, 0, 0, 0))
    q = tecnico(); q.anima('77_02', 0, 0, 0, vel=.8, fase=10, capas=[brazo('R', (.35, -.6, .7), (-.1, .35, .9), 1.), mirada(lambda t: 0, lambda t: 4)]); P = q.cuadro(1.).copy()
    np.savez(sal / 'gente.npz', dV=dedo[0], dF=dedo[1], dP=dedo[2], dH=dedo[3], aH=agarra[3], aV=agarra[0], aF=agarra[1], aP=agarra[2], tV=P, tF=q.F, tC=q.C, tr=np.array(q.tramo)); print(dedo[0].min(0), dedo[0].max(0), P.min(0), P.max(0), len(q.F), q.tramo)
