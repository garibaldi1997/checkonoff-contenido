"""Gente a contraluz: cuerpos de MakeHuman (CC0) + captura de movimiento de personas reales (CMU mocap) + ropa hecha aqui.
Persona(...) arma un cuerpo vestido; .cuadro(t) da vertices en metros (x derecha, y arriba, z hacia la camara)."""
import json, os, pathlib, functools, numpy as np
from scipy.spatial.transform import Rotation as Ro
from scipy.sparse import coo_matrix, diags
MH = pathlib.Path(os.environ.get('MH', '/tmp/claude-0/s/085142455451/scratchpad/mh/makehuman-master/makehuman/data')); BVH = pathlib.Path(os.environ.get('BVH', '/tmp/claude-0/s/085142455451/scratchpad/mh/bvh'))

@functools.lru_cache(None)
def base():
    V, F, g = [], {}, None
    for l in open(MH / '3dobjs/base.obj'):
        p = l.split()
        if not p: continue
        if p[0] == 'v': V.append([float(x) for x in p[1:4]])
        elif p[0] == 'g': g = p[1]
        elif p[0] == 'f':
            q = [int(x.split('/')[0]) - 1 for x in p[1:]]; F.setdefault(g, []).extend([[q[0], q[1], q[2]]] + ([[q[0], q[2], q[3]]] if len(q) == 4 else []))
    V = np.array(V); F = {k: np.array(v) for k, v in F.items()}
    sk = json.load(open(MH / 'rigs/default.mhskel')); w = json.load(open(MH / 'rigs/default_weights.mhw'))['weights']
    B, pend = [], list(sk['bones'])
    while pend:
        for b in list(pend):
            pa = sk['bones'][b]['parent']
            if pa is None or pa in B: B.append(b); pend.remove(b)
    W = np.zeros((len(V), len(B)), np.float32)
    for b, l in w.items():
        if l: a = np.array(l); W[a[:, 0].astype(int), B.index(b)] = a[:, 1]
    W /= np.maximum(W.sum(1, keepdims=True), 1e-6)
    return V, F, sk, B, [B.index(sk['bones'][b]['parent']) if sk['bones'][b]['parent'] else -1 for b in B], W
@functools.lru_cache(None)
def objetivo(n):
    p = MH / 'targets' / (n + '.target'); a = np.array([[float(x) for x in l.split()] for l in open(p) if l.strip() and l[0] != '#']).reshape(-1, 4); return a[:, 0].astype(int), a[:, 1:]

def cuerpo(sexo, edad, musc, peso, alto, extra=()):
    """sexo 0 mujer..1 hombre; edad 0 joven..1 mayor; musc, peso, alto de -1 a 1"""
    V = base()[0].copy()
    def pon(n, k):
        if abs(k) > 1e-3: i, d = objetivo(n); V[i] += d * k
    S = {'female': 1 - sexo, 'male': sexo}; A = {'young': 1 - edad, 'old': edad}
    M = {'minmuscle': max(0, -musc), 'averagemuscle': 1 - abs(musc), 'maxmuscle': max(0, musc)}; P = {'minweight': max(0, -peso), 'averageweight': 1 - abs(peso), 'maxweight': max(0, peso)}
    for s, a in S.items():
        for e, b in A.items():
            for r in ('caucasian', 'asian'): pon(f'macrodetails/{r}-{s}-{e}', a * b * .5)
            for m, c in M.items():
                for p, d in P.items(): pon(f'macrodetails/universal-{s}-{e}-{m}-{p}', a * b * c * d); pon(f'macrodetails/height/{s}-{e}-{m}-{p}-' + ('maxheight' if alto > 0 else 'minheight'), a * b * c * d * abs(alto))
    for n, k in extra: pon(n, k)
    return V * .1

def lee_bvh(n):
    L = open(BVH / f'{n}.bvh').read().split('\n'); J, O, P, C, pila = [], [], [], [], []; i = 0
    while 'MOTION' not in L[i]:
        p = L[i].split()
        if p and p[0] in ('ROOT', 'JOINT', 'End'): pila.append(len(J)); J.append(p[1] if p[0] != 'End' else J[pila[-2]] + '_fin'); P.append(pila[-2] if len(pila) > 1 else -1); O.append([0, 0, 0]); C.append(0)
        elif p and p[0] == 'OFFSET': O[pila[-1]] = [float(x) for x in p[1:4]]
        elif p and p[0] == 'CHANNELS': C[pila[-1]] = int(p[1])
        elif p and p[0] == '}': pila.pop()
        i += 1
    D = np.array([[float(x) for x in l.split()] for l in L[i + 3:] if l.strip()]); D = np.vstack([D[:1], D[1::4]])  # T + 30 cps
    O = np.array(O); n = len(D); G = [None] * len(J); X = [None] * len(J); c = 0
    for k in range(len(J)):
        if C[k] == 6: loc = D[:, :3]; c += 3
        if C[k]: R = Ro.from_euler('ZYX', D[:, c:c + 3], degrees=True); c += 3
        else: R = Ro.identity(n)
        if P[k] < 0: G[k] = R; X[k] = loc
        else: G[k] = G[P[k]] * R; X[k] = X[P[k]] + G[P[k]].apply(np.tile(O[k], (n, 1)))
    return J, {j: G[k][1:] * G[k][0].inv() for k, j in enumerate(J)}, {j: X[k] for k, j in enumerate(J)}
MAPA = {'root': 'Hips', 'pelvis': 'Hips', 'spine05': 'LowerBack', 'spine04': 'LowerBack', 'spine03': 'Spine', 'spine02': 'Spine', 'spine01': 'Spine1', 'breast': 'Spine1', 'neck01': 'Neck', 'neck02': 'Neck1', 'neck03': 'Neck1', 'head': 'Head',
        'clavicle': '*Shoulder', 'shoulder01': '*Shoulder', 'upperarm': '*Arm', 'lowerarm': '*ForeArm', 'wrist': '*Hand', 'upperleg': '*UpLeg', 'lowerleg': '*Leg', 'foot': '*Foot', 'toe': '*ToeBase'}
CLAVES = ['Hips', 'LowerBack', 'Spine', 'Spine1', 'Neck', 'Neck1', 'Head'] + [s + x for s in ('Left', 'Right') for x in ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase')]
def endereza(Q, d):
    """la conversion BVH deja las rodillas algo dobladas y el tobillo atras de la cadera: se quita ese sesgo constante"""
    k = {c: i for i, c in enumerate(CLAVES)}; Q = Q.copy(); g = lambda c: Ro.from_quat(Q[:, k[c]]); fr = g('Hips').apply([0, 0, 1]); fr[:, 1] = 0; fr /= np.linalg.norm(fr, axis=1, keepdims=True); eje = np.cross([0, 1, 0], fr)  # eje lateral: girar + lleva lo de abajo hacia atras
    an = lambda v: np.arctan2((v * fr).sum(1), -v[:, 1])
    for S in ('Left', 'Right'):
        m, p = g(S + 'UpLeg').apply(d[S + 'UpLeg']), g(S + 'Leg').apply(d[S + 'Leg']); fl = an(m) - an(p); q = max(np.percentile(fl, 6) - .05, -.05); R = Ro.from_rotvec(-eje * q); Q[:, k[S + 'Leg']] = (R * g(S + 'Leg')).as_quat(); Q[:, k[S + 'Foot']] = Ro.from_rotvec(-eje * q * .35).__mul__(g(S + 'Foot')).as_quat()
    e = np.mean([an(g(S + a).apply(d[S + a])).mean() for S in ('Left', 'Right') for a in ('UpLeg', 'Leg')]); e = np.clip(e + .02, -.25, .25); R = Ro.from_rotvec(eje * e)
    for S in ('Left', 'Right'):
        for a in ('UpLeg', 'Leg'): Q[:, k[S + a]] = (R * g(S + a)).as_quat()
    return Q
@functools.lru_cache(None)
def clip(n, a=0, b=None, ciclo=False, reps=6):
    """giros globales (T, 23, 4) respecto a la pose T, cadera (T, 3) en unidades de pierna=1, direcciones T, orientado para avanzar a +x si camina"""
    J, G, X = lee_bvh(n); Q = np.stack([G[k].as_quat() for k in CLAVES], 1)[a:b]; H = X['Hips'][1:][a:b].copy()
    T0 = {k: X[k][0] for k in X}; pierna = np.linalg.norm(T0['LeftUpLeg'] - T0['LeftLeg']) + np.linalg.norm(T0['LeftLeg'] - T0['LeftFoot']); H /= pierna
    d = {}
    for s in ('Left', 'Right'):
        for p, q in (('Arm', 'ForeArm'), ('ForeArm', 'Hand'), ('UpLeg', 'Leg'), ('Leg', 'Foot')): v = T0[s + q] - T0[s + p]; d[s + p] = v / np.linalg.norm(v)
    Q = endereza(Q, d)
    if ciclo:  # busca un ciclo de paso limpio y lo repite con fundido
        n_ = len(Q); m = None
        for i in range(4, n_ - 34, 2):
            for j in range(i + 26, min(i + 46, n_ - 8)):
                e = sum(1 - np.abs((Q[i + k] * Q[j + k]).sum(-1)).mean() for k in (-3, 0, 3, 6)) + abs((H[j, 1] - H[i, 1])) * .5 + 9 * (np.hypot(H[j, 0] - H[i, 0], H[j, 2] - H[i, 2]) < .85) + .3 * abs(Ro.from_quat(Q[j, 0]).apply([0, 0, 1]) @ [1, 0, 0] - Ro.from_quat(Q[i, 0]).apply([0, 0, 1]) @ [1, 0, 0])
                if m is None or e < m[0]: m = (e, i, j)
        _, i, j = m; q, h = Q[i:j].copy(), H[i:j].copy(); K = 8; paso = H[j] - H[i]; paso[1] = 0
        for k in range(K):  # el final se funde con lo que venia antes del inicio
            w = (k + 1) / (K + 1); a_ = Q[j - K + k]; b_ = Q[max(i - K + k, 0)]; sg = np.sign((a_ * b_).sum(-1, keepdims=True)); z = a_ * (1 - w) + b_ * sg * w; q[-K + k] = z / np.linalg.norm(z, axis=-1, keepdims=True)
        # deriva lineal de altura fuera
        h[:, 1] -= np.linspace(0, H[j, 1] - H[i, 1], j - i); Q = np.concatenate([q] * reps); H = np.concatenate([h + paso * r for r in range(reps)])
    v = H[-1] - H[0]
    if np.hypot(v[0], v[2]) > .8:  # camina: que avance hacia +x
        R = Ro.from_euler('y', np.arctan2(v[2], v[0])); H = R.apply(H)
    else: # de pie: que vea a +x
        f = Ro.from_quat(Q[:, 0]).apply([0, 0, 1]).mean(0); R = Ro.from_euler('y', np.arctan2(f[2], f[0]))
    Q = (R * Ro.from_quat(Q.reshape(-1, 4))).as_quat().reshape(Q.shape); H = H - H[:1] * [1, 0, 1]
    return Q, H, d

def suaviza(V, F, n, it, k=.5, fijo=None):
    i = np.concatenate([F[:, 0], F[:, 1], F[:, 2]]); j = np.concatenate([F[:, 1], F[:, 2], F[:, 0]]); A = coo_matrix((np.ones(len(i)), (i, j)), (n, n)).tocsr(); A = ((A + A.T) > 0).astype(float); L = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    for _ in range(it): V = V + (L @ V - V) * (k if fijo is None else k * fijo[:, None])
    return V
def normales(V, F):
    c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3): N[:, 0] += np.bincount(F[:, k], c[:, 0], len(V)); N[:, 1] += np.bincount(F[:, k], c[:, 1], len(V)); N[:, 2] += np.bincount(F[:, k], c[:, 2], len(V))
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
def ruido(P, s, k): 
    r = np.random.default_rng(s); o = 0
    for _ in range(5): o = o + np.sin(P @ (r.normal(size=3) * k) + r.uniform(0, 6.28))
    return o / 5
def esfera(c, r, nu=28, nv=18, corte=None):
    u = np.linspace(0, 2 * np.pi, nu, False); v = np.linspace(0, np.pi if corte is None else corte, nv); P = np.array([[np.sin(b) * np.sin(a), np.cos(b), np.sin(b) * np.cos(a)] for b in v for a in u]) * r + c
    return P, malla(nv, nu)
def malla(nv, nu): return np.array([t for i in range(nv - 1) for j in range(nu) for t in ([i * nu + j, (i + 1) * nu + j, i * nu + (j + 1) % nu], [i * nu + (j + 1) % nu, (i + 1) * nu + j, (i + 1) * nu + (j + 1) % nu])])
def tubo(P, r, nu=12):
    P = np.array(P, float); r = np.broadcast_to(r, (len(P),)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); a = np.cross(T, [.13, .31, .94]); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(T, a); u = np.linspace(0, 2 * np.pi, nu, False)
    return (P[:, None] + (a[:, None] * np.cos(u)[None, :, None] + b[:, None] * np.sin(u)[None, :, None]) * r[:, None, None]).reshape(-1, 3), malla(len(P), nu)
def caja(c, s, e=4., n=20):  # superelipsoide: caja de esquinas suaves
    P, F = esfera(np.zeros(3), 1., n * 2, n); P = np.sign(P) * np.abs(P) ** (2 / e); return P * np.array(s) / 2 + c, F

class Persona:
    def __init__(s, sexo=1, edad=.2, musc=0, peso=0, alto=0, ropa='chamarra', pelo='corto', carga=(), col=((.20, .23, .15), (.12, .13, .12)), extra=(), sem=1, holgura=1.):
        V0, F0, sk, B, PA, W = base(); V = cuerpo(sexo, edad, musc, peso, alto, extra); s.B, s.PA = B, PA; piso = V[F0['body']].reshape(-1, 3)[:, 1].min(); V[:, 1] -= piso
        jn = sk['joints']; Jt = {k: V[v].mean(0) for k, v in jn.items()}; s.H0 = np.array([Jt[sk['bones'][b]['head']] for b in B]); s.T0 = np.array([Jt[sk['bones'][b]['tail']] for b in B]); s.V0 = V; ix = {b: i for i, b in enumerate(B)}; s.ix = ix
        s.pierna = np.linalg.norm(s.H0[ix['upperleg01.L']] - s.H0[ix['lowerleg01.L']]) + np.linalg.norm(s.H0[ix['lowerleg01.L']] - s.H0[ix['foot.L']]); s.cad = s.H0[ix['root']].copy(); s.altura = V[F0['body']].reshape(-1, 3)[:, 1].max()
        cintura = s.H0[ix['spine05']][1]; tob = s.H0[ix['foot.L']][1]; ycue = s.H0[ix['neck01']][1]; ch = s.H0[ix['head']]; ct = s.T0[ix['head']]
        partes = []  # (V, F, W o hueso, color)
        Fb = F0['body']; cb = V[Fb].mean(1); mano = W[:, [i for i, b in enumerate(B) if 'wrist' in b or 'finger' in b or 'metac' in b]].sum(1); pie = W[:, [i for i, b in enumerate(B) if 'foot' in b or 'toe' in b]].sum(1); cab = W[:, [i for i, b in enumerate(B) if b.startswith(('head', 'neck')) or not any(x in b for x in ('spine', 'arm', 'leg', 'root', 'pelvis', 'clav', 'should', 'breast', 'wrist', 'finger', 'metac', 'foot', 'toe'))]].sum(1)
        piel = (.30, .22, .16); m = (mano[Fb].min(1) > .3) | (cab[Fb].min(1) > .2); s._ag(partes, V, Fb[m], W, piel)
        N = normales(V, Fb)
        brazo = W[:, [i for i, b in enumerate(B) if 'arm' in b]].sum(1)
        # pantalon: el cuerpo de la cintura al tobillo, alisado y con caida recta
        mp = (cb[:, 1] < cintura + .05) & (mano[Fb].max(1) < .05) & (brazo[Fb].max(1) < .3) & (cb[:, 1] > tob * .55); U = np.unique(Fb[mp]); P = V.copy(); P = suaviza(P, Fb[mp], len(P), 14); y = P[:, 1]; h = np.clip((cintura - y) / (cintura - tob), 0, 1)
        P = P + N * (.012 + .016 * h * holgura + .010 * np.clip(ruido(V * [1, .6, 1], sem, 24), -1, 1) * (h ** .5))[:, None]; P = suaviza(P, Fb[mp], len(P), 3); s._ag(partes, P, Fb[mp], W, col[1])
        # zapatos: pie alisado, sin dedos, con suela
        for l in 'LR':
            mz = (pie[Fb].min(1) > .35) & ((cb[:, 0] > 0) == (l == 'L')); Z = V.copy(); Z = suaviza(Z, Fb[mz], len(Z), 10); Nz = normales(Z, Fb[mz]); Z = Z + Nz * .011; bz = np.unique(Fb[mz]); f = s.H0[ix['foot.' + l]]; Z[bz, 1] = np.maximum(Z[bz, 1], .012); zt = Z[bz, 2]; punta = zt.max()
            Z[bz, 2] += np.clip((zt - f[2]) / (punta - f[2]), 0, 1) * .012; s._ag(partes, Z, Fb[mz], W, (.10, .09, .07))
            q = Z[bz]; q = q[q[:, 1] < .05]; from_ = q[:, [0, 2]]; from scipy.spatial import ConvexHull; ch_ = from_[ConvexHull(from_).vertices]; c = ch_.mean(0); ch_ = c + (ch_ - c) * 1.03; k = len(ch_); a = np.c_[ch_[:, 0], np.full(k, .030), ch_[:, 1]]; b = np.c_[ch_[:, 0], np.full(k, -.004), ch_[:, 1]]; S = np.vstack([a, b, b.mean(0)]); FS = [[i, (i + 1) % k, k + i] for i in range(k)] + [[(i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)] + [[k + i, k + (i + 1) % k, 2 * k] for i in range(k)]
            D = ((S[:, None] - V[bz][None]) ** 2).sum(-1).argmin(1); s._ag2(partes, S, np.array(FS), W[bz][D], (.30, .29, .25))
        # parte de arriba
        larga = {'chamarra': .03, 'sueter': .0, 'camisa': -.03, 'chaleco': .02, 'abrigo': .34, 'gorro': .03}[ropa]; g = {'chamarra': .026, 'sueter': .017, 'camisa': .012, 'chaleco': .015, 'abrigo': .026, 'gorro': .024}[ropa]
        ma = (cb[:, 1] > cintura - .10 - larga) & (cb[:, 1] < ycue + .035) & (mano[Fb].max(1) < .6) & (cab[Fb].max(1) < .75); A = suaviza(V.copy(), Fb[ma], len(V), 16); NA = normales(A, Fb[ma]); y = A[:, 1]; tor = 1 - np.clip(brazo * 1.5, 0, 1); hem = np.clip((cintura + .10 - y) / .2, 0, 1) * tor
        A = A + NA * (g * holgura + .007 * ruido(V, sem + 5, 30) * 1.4 + .022 * hem)[:, None]; A = suaviza(A, Fb[ma], len(V), 2)
        if ropa == 'abrigo':  # faldon: falda abierta a media pierna, sigue a la cadera y un poco a los muslos
            u = np.linspace(0, 2 * np.pi, 40, False); niv = np.linspace(0, 1, 9); yy = cintura + .03 - niv * .52; cr = V[F0['body']].reshape(-1, 3); cr = cr[(abs(cr[:, 1] - cintura + .1) < .03) & (abs(cr[:, 0]) < .3)]; rx, rz = np.ptp(cr[:, 0]) / 2 + .03, np.ptp(cr[:, 2]) / 2 + .03; cz = (cr[:, 2].max() + cr[:, 2].min()) / 2
            K = np.array([[np.sin(a) * rx * (1 + .22 * n_) * (1 + .03 * n_ * np.sin(6 * a + sem)), yv, cz + np.cos(a) * rz * (1 + .35 * n_) * (1 + .03 * n_ * np.sin(6 * a + sem))] for n_, yv in zip(niv, yy) for a in u]); WK = np.zeros((len(K), len(B)), np.float32); nn = np.repeat(niv, 40); lado = np.clip(K[:, 0] / rx * .5 + .5, 0, 1); WK[:, ix['root']] = 1 - .55 * nn; WK[:, ix['upperleg02.L']] = .55 * nn * lado; WK[:, ix['upperleg02.R']] = .55 * nn * (1 - lado); s._ag2(partes, K, malla(9, 40), WK, col[0])
        s._ag(partes, A, Fb[ma], W, col[0])
        # cuello de la prenda
        cu = s.H0[ix['neck01']]; r = .068 + .012 * sexo + .012 * max(peso, 0)
        if ropa in ('chamarra', 'abrigo', 'camisa', 'chaleco'): P_, F_ = tubo([cu + [0, -.03, .0], cu + [0, .012, .004], cu + [0, .045, .012]], [r * 1.25, r * 1.08, r * 1.02], 24); s._ag2(partes, P_, F_, 'neck01', col[0])
        if ropa == 'gorro': P_, F_ = esfera(cu + [0, .02, -.055], np.array([.105, .055, .075])); s._ag2(partes, P_, F_, 'spine01', col[0])
        # pelo y cabeza
        hv = V[np.unique(Fb[cab[Fb].min(1) > .9])]; hv = hv[hv[:, 1] > ch[1] + .02]; top = hv[:, 1].max(); an = np.ptp(hv[:, 0][hv[:, 1] > top - .12]) / 2; zc = (hv[hv[:, 1] > top - .10][:, 2].max() + hv[hv[:, 1] > top - .10][:, 2].min()) / 2; pr = np.ptp(hv[hv[:, 1] > top - .10][:, 2]) / 2; C = np.array([0, top - .105, zc]); pc = (.055, .045, .035); s.cabeza = C
        def crin(sub, esc=1., corte=2.0, col_=pc, rug=.006):  # casco de pelo pegado al craneo
            u = np.linspace(0, 2 * np.pi, 48, False); v = np.linspace(0, 1, 24); co = np.interp(np.abs(np.where(u > np.pi, u - 2 * np.pi, u)), [0, .7, 1.15, 1.5, 1.9, 2.4, np.pi], [1.12, 1.18, 1.62, 1.5, 2.0, 2.25, 2.3]) * corte / 1.9
            P_ = np.array([[np.sin(w * k) * np.sin(z), np.cos(w * k), np.sin(w * k) * np.cos(z)] for w in v for z, k in zip(u, co)]); F_ = malla(24, 48); g = np.repeat(np.clip((1 - v) * 3.2, 0, 1) ** .6, 48)[:, None]  # el borde se mete al craneo
            q = P_ * (np.array([an - .002, .098, pr - .002]) + g * np.array([.016, sub + .006, .016])) * esc; q[:, 1] = np.where(P_[:, 1] < 0, q[:, 1] * .8, q[:, 1]); q += P_ * g * (ruido(P_, sem + 9, 9)[:, None] * rug); s._ag2(partes, q + C + [0, .004, -.004], F_, 'head', col_)
        if pelo in ('corto', 'cola', 'chongo', 'largo', 'copete', 'chino'): crin({'corto': .014, 'copete': .022, 'chino': .035}.get(pelo, .016), 1.12 if pelo == 'chino' else 1., 1.85 if pelo in ('corto', 'copete') else 1.95, rug=.016 if pelo == 'chino' else .005)
        if pelo == 'copete': P_, F_ = esfera(C + [.012, .092, pr * .55], np.array([an * .8, .034, .058])); s._ag2(partes, P_, F_, 'head', pc)
        if pelo == 'chongo': P_, F_ = esfera(C + [0, -.012, -pr * 1.18], np.array([.044, .042, .038])); P_ += ruido(P_, 3, 60)[:, None] * .004; s._ag2(partes, P_, F_, 'head', pc)
        s.cola = None
        if pelo == 'cola': s.cola = len(partes); a = C + [0, .045, -pr * .95]; P_, F_ = tubo([a + [0, 0, .02], a + [0, .022, -.03], a + [0, .0, -.068], a + [0, -.06, -.088], a + [0, -.13, -.092], a + [0, -.20, -.078], a + [0, -.25, -.06]], [.012, .022, .030, .034, .031, .022, .005], 14); s._ag2(partes, P_, F_, 'head', pc); s.colaO = a
        if pelo == 'largo':
            u = np.linspace(.62, 2 * np.pi - .62, 30); niv = np.linspace(0, 1, 12); K = np.array([[np.sin(a) * (an + .018 + .016 * n_), C[1] + .06 - .30 * n_, zc + np.cos(a) * (pr + .018 + .008 * n_) - .012 * n_] for n_ in niv for a in u]); F_ = np.array([t for i in range(11) for j in range(29) for t in ([i * 30 + j, (i + 1) * 30 + j, i * 30 + j + 1], [i * 30 + j + 1, (i + 1) * 30 + j, (i + 1) * 30 + j + 1])]); WK = np.zeros((len(K), len(B)), np.float32); nn = np.repeat(niv, 30); WK[:, ix['head']] = 1 - .5 * nn; WK[:, ix['neck01']] = .5 * nn; K += ruido(K * [1, .2, 1], sem, 70)[:, None] * .005; s._ag2(partes, K, F_, WK, pc)
        if pelo in ('gorra', 'casco'):
            crin(.004, .98, 1.9); cc = (.24, .17, .06) if pelo == 'casco' else tuple(np.array(col[0]) * .8)
            r_ = np.array([an + .022, .125, pr + .024]) if pelo == 'casco' else np.array([an + .016, .108, pr + .018]); P_, F_ = esfera(np.zeros(3), 1., 40, 14, 1.55); s._ag2(partes, P_ * r_ + C + [0, .012, 0], F_, 'head', cc)
            u = np.linspace(-1.25, 1.25, 24) if pelo == 'gorra' else np.linspace(-np.pi, np.pi, 48); l = .072 if pelo == 'gorra' else .030; ri = np.c_[np.sin(u) * r_[0], np.zeros(len(u)), np.cos(u) * r_[2]]; f = np.cos(u * (1.25 if pelo == 'gorra' else .5)).clip(.0, 1) if pelo == 'gorra' else .45 + .55 * np.cos(u / 2) ** 2; re = ri + np.c_[np.sin(u) * l * f * .5, -.020 * f, np.cos(u) * l * f + (l * f * .3 if pelo == 'gorra' else 0)]; k = len(u); K = np.vstack([ri, re, ri + [0, .008, 0], re + [0, .008, 0]]) + C + [0, .014, 0]; F_ = np.array([t for o in (0, 2 * k) for i in range(k - 1) for t in ([o + i, o + k + i, o + i + 1], [o + i + 1, o + k + i, o + k + i + 1])] + [t for i in range(k - 1) for t in ([k + i, 3 * k + i, k + i + 1], [k + i + 1, 3 * k + i, 3 * k + i + 1])]); s._ag2(partes, K, F_, 'head', cc)
        # lo que cargan
        es = s.H0[ix['spine02']]; bk = V[np.unique(Fb[ma])]; zb = bk[(abs(bk[:, 1] - es[1]) < .12) & (abs(bk[:, 0]) < .1)][:, 2].min(); hom = s.H0[ix['upperarm01.L']]
        for q in carga:
            if q.startswith('mochila'):
                cm = {'mochila': (.32, .22, .08), 'mochila2': (.14, .18, .14), 'mochila3': (.25, .12, .08)}[q]; t = {'mochila': 1., 'mochila2': 1.12, 'mochila3': .85}[q]; P_, F_ = caja(np.array([0, es[1] - .03, zb - .095 * t]), (.29 * t, .43 * t, .17 * t), 3.4); P_[:, 2] -= .03 * np.clip((es[1] - P_[:, 1]) / .2, -1, 1); P_ += ruido(P_, 2, 25)[:, None] * .007; s._ag2(partes, P_, F_, 'spine02', cm)
                P_, F_ = caja(np.array([0, es[1] - .11, zb - .195 * t]), (.21 * t, .20 * t, .07), 3.4); s._ag2(partes, P_, F_, 'spine02', tuple(np.array(cm) * .8)); P_, F_ = tubo([[-.03, es[1] + .17 * t, zb - .06], [-.025, es[1] + .215 * t, zb - .06], [.025, es[1] + .215 * t, zb - .06], [.03, es[1] + .17 * t, zb - .06]], .007, 8); s._ag2(partes, P_, F_, 'spine02', cm)
                zf = bk[(abs(bk[:, 1] - hom[1] + .08) < .05) & (abs(bk[:, 0]) < .14)][:, 2].max()
                for g_ in (-1, 1): P_, F_ = tubo([[g_ * .10, es[1] + .15, zb - .03], [g_ * .115, hom[1] + .05, (zb + zf) / 2 - .02], [g_ * .12, hom[1] - .02, zf + .015], [g_ * .125, hom[1] - .16, zf + .035], [g_ * .15, hom[1] - .30, zf + .005], [g_ * .14, hom[1] - .40, zb - .02]], .017, 8); s._ag2(partes, P_, F_, 'spine02', cm)
            if q == 'cruzada': zf = bk[(abs(bk[:, 1] - hom[1] + .08) < .05) & (abs(bk[:, 0]) < .14)][:, 2].max(); cx = .20 + .03 * max(peso, 0); P_, F_ = caja(np.array([-cx - .05, cintura - .10, .0]), (.10, .25, .32), 4); s._ag2(partes, P_, F_, 'root', (.22, .15, .08)); P_, F_ = tubo([[-cx - .04, cintura + .02, .08], [-.05, hom[1] - .20, zf + .035], [.10, hom[1] + .02, zf - .02], [.115, hom[1] + .055, (zb + zf) / 2], [.05, hom[1] - .10, zb - .02], [-cx - .03, cintura + .02, -.09]], .013, 8); s._ag2(partes, P_, F_, 'spine03', (.2, .14, .08))
            if q == 'recibo':
                s.recibo = len(partes); w_, h_ = .235, .31; g_ = 13; u = np.linspace(-.5, .5, g_); K = np.array([[a * w_, b * h_, .012 * np.cos(a * 3) - .010 * b * b] for b in u for a in u]); F_ = np.array([t for i in range(g_ - 1) for j in range(g_ - 1) for t in ([i * g_ + j, i * g_ + j + 1, (i + 1) * g_ + j], [i * g_ + j + 1, (i + 1) * g_ + j + 1, (i + 1) * g_ + j])]); V_, F2, C_ = [K], [F_], [np.tile((2.3, 2.0, 1.45), (len(K), 1))]; n_ = len(K); r_ = np.random.default_rng(4)
                for i in range(11):  # renglones impresos, por las dos caras
                    y_ = .118 - i * .0215; 
                    for x0_, l_ in ((-.095, .05 + .05 * r_.random()), (.045, .05)) if i else ((-.095, .12), (.05, .045)):
                        for z_ in (-.004, .004): V_.append(np.array([[x0_, y_, z_], [x0_ + l_, y_, z_], [x0_ + l_, y_ + (.010 if i else .016), z_], [x0_, y_ + (.010 if i else .016), z_]]) + [0, 0, .010]); F2.append(np.array([[0, 1, 2], [0, 2, 3]]) + n_); C_.append(np.tile((.10, .10, .08), (4, 1))); n_ += 4
                s._ag2(partes, np.vstack(V_), np.vstack(F2), 'root', np.vstack(C_))
            if q in ('cafe.R', 'cafe.L', 'termo.L', 'lonchera.L', 'lonchera.R', 'papel.R'):
                l = q[-1]; m1 = s.T0[ix['metacarpal2.' + l]] if 'metacarpal2.' + l in ix else s.H0[ix['wrist.' + l]]; mu = s.H0[ix['wrist.' + l]]; s.agarre = getattr(s, 'agarre', {}); s.agarre[q] = (len(partes), l)
                if q[:4] == 'cafe': u = np.linspace(0, 2 * np.pi, 24, False); niv = [(0, .001), (0, .027), (.10, .038), (.10, .041), (.107, .041), (.112, .036), (.118, .035), (.118, .001)]; K = np.array([[np.cos(a) * r, y_, np.sin(a) * r] for y_, r in niv for a in u]); s._ag2(partes, K, malla(8, 24), 'mano', (.42, .36, .26))
                if q[:5] == 'termo': K, F_ = tubo([[0, -.10, 0], [0, .11, 0], [0, .115, 0], [0, .16, 0]], [.036, .036, .026, .026], 20); s._ag2(partes, K, F_, 'mano', (.16, .2, .18))
                if q[:8] == 'lonchera': K, F_ = caja(np.array([0, -.19, 0]), (.13, .20, .26), 5); K2, F2 = tubo([[0, -.10, -.08], [0, -.01, -.045], [0, 0, 0], [0, -.01, .045], [0, -.10, .08]], .009, 8); s._ag2(partes, np.vstack([K, K2]), np.vstack([F_, F2 + len(K)]), 'mano', (.28, .2, .1))
        s.partes = partes; s._junta()
        s.A = s._alinea()
    def _ag(s, L, V, F, W, c): u, i = np.unique(F, return_inverse=True); L.append((V[u], i.reshape(F.shape), W[u], c))
    def _ag2(s, L, V, F, W, c):
        if isinstance(W, str): b = W; W = np.zeros((len(V), len(s.B)), np.float32); W[:, s.ix['wrist.R' if b == 'mano' else b]] = 1
        L.append((np.asarray(V, float), F, W, c))
    def _junta(s):
        n = 0; V, F, W, C = [], [], [], []; s.tramo = []
        for v, f, w, c in s.partes: V.append(v); F.append(f + n); W.append(w); C.append(np.array(c, np.float32) if np.ndim(c) == 2 else np.tile(np.array(c, np.float32), (len(v), 1))); s.tramo.append((n, n + len(v))); n += len(v)
        s.V, s.F, s.C = np.vstack(V), np.vstack(F).astype(np.int32), np.vstack(C); W = np.vstack(W); s.K = np.argsort(-W, 1)[:, :4]; s.Kw = np.take_along_axis(W, s.K, 1); s.Kw /= s.Kw.sum(1, keepdims=True)
    def _alinea(s):
        ix = s.ix; A = {}
        for l, S in (('L', 'Left'), ('R', 'Right')):
            for a, b, k in (('upperarm01', 'lowerarm01', 'Arm'), ('lowerarm01', 'wrist', 'ForeArm'), ('upperleg01', 'lowerleg01', 'UpLeg'), ('lowerleg01', 'foot', 'Leg')): v = s.H0[ix[f'{b}.{l}']] - s.H0[ix[f'{a}.{l}']]; A[S + k] = v / np.linalg.norm(v)
        return A
    def anima(s, nombre, x0=0, z0=-.8, rumbo=0., a=0, b=None, ciclo=False, reps=6, vel=1., fase=0., capas=(), esc=1.):
        """rumbo en grados: 0 va hacia +x, 180 hacia -x, 90 se aleja; capas = funciones (t, giros globales dict) -> modifica"""
        Q, H, d = clip(nombre, a, b, ciclo, reps); R = Ro.from_euler('y', rumbo, degrees=True); s.Q = (R * Ro.from_quat(Q.reshape(-1, 4))).as_quat().reshape(Q.shape); s.Hc = R.apply(H) * s.pierna; s.x0, s.z0, s.vel, s.fase, s.capas, s.R = x0, z0, vel, fase, capas, R
        s.mapa = []; 
        for b_ in s.B:
            l = {'L': 'Left', 'R': 'Right'}.get(b_[-1], ''); n = b_.split('.')[0]; k = next((v for q, v in MAPA.items() if n.startswith(q)), None)
            if k is None: k = '*Hand' if ('finger' in n or 'metac' in n) else 'Head'
            s.mapa.append(CLAVES.index(k.replace('*', l)))
        s.Al = []
        for k in CLAVES:
            if k in d and k in s.A: s.Al.append(Ro.align_vectors([d[k]], [s.A[k]])[0].as_quat())
            else: s.Al.append([0, 0, 0, 1.])
        for S in ('Left', 'Right'): s.Al[CLAVES.index(S + 'Hand')] = s.Al[CLAVES.index(S + 'ForeArm')]
        s.Al = Ro.from_quat(np.array(s.Al)); s.dy = None
        ys = np.array([s._piso(i) for i in range(0, len(s.Q), 3)]); from scipy.ndimage import minimum_filter1d, gaussian_filter1d; e = gaussian_filter1d(minimum_filter1d(ys, 5, mode='nearest'), 2.5, mode='nearest'); s.dy = np.interp(np.arange(len(s.Q)), np.arange(0, len(s.Q), 3), e); return s
    def _pose(s, t):
        f = np.clip(t * 30 * s.vel + s.fase, 0, len(s.Q) - 1.001); i = int(f); w = f - i; a, b = s.Q[i], s.Q[i + 1]; b = b * np.where((a * b).sum(-1, keepdims=True) < 0, -1, 1); q = a * (1 - w) + b * w; q /= np.linalg.norm(q, axis=-1, keepdims=True); h = s.Hc[i] * (1 - w) + s.Hc[i + 1] * w; G = Ro.from_quat(q) * s.Al
        return G, h, (0 if s.dy is None else s.dy[i] * (1 - w) + s.dy[i + 1] * w)
    def _huesos(s, G, h):
        q = G.as_quat()[s.mapa]
        M = Ro.from_quat(q).as_matrix(); X = np.zeros((len(s.B), 3)); X[0] = [h[0], h[1], h[2]]
        for i in range(1, len(s.B)): p = s.PA[i]; X[i] = X[p] + M[p] @ (s.H0[i] - s.H0[p])
        return M, X
    def _piso(s, i):
        G, h, _ = s._pose((i - s.fase) / 30 / s.vel); M, X = s._huesos(G, h); m = 9
        for l in 'LR':
            for b, P in ((f'foot.{l}', [[0, -s.H0[s.ix[f'foot.{l}']][1], -.05], [0, -s.H0[s.ix[f'foot.{l}']][1], .09]]), (f'toe1-1.{l}', [[0, -s.H0[s.ix[f'toe1-1.{l}']][1], .05]])):
                k = s.ix[b]
                for p in P: m = min(m, (X[k] + M[k] @ np.array(p))[1])
        return m
    def cuadro(s, t):
        G, h, dy = s._pose(t); s.dedo = getattr(s, 'dedo', {'L': .55, 'R': .55}); ctx = dict(G={k: G[i] for i, k in enumerate(CLAVES)}, R=s.R)
        for c in s.capas: c(t, ctx, s)
        G = Ro.concatenate([ctx['G'][k] for k in CLAVES]); M, X = s._huesos(G, h)
        for l in 'LR':  # dedos relajados: se curvan hacia la palma
            for f_ in range(1, 6):
                for k in range(1, 4):
                    b = f'finger{f_}-{k}.{l}'
                    if b not in s.ix: continue
                    i = s.ix[b]; p = s.PA[i]; X[i] = X[p] + M[p] @ (s.H0[i] - s.H0[p]); e = s.dedo[l] * (.35 if f_ == 1 else 1) * (.7 if k == 1 else 1)
                    v = s.T0[i] - s.H0[i]; v = v / np.linalg.norm(v); pal = s._palma(l); eje = np.cross(v, pal); eje /= np.linalg.norm(eje); M[i] = M[p] @ Ro.from_rotvec(eje * e).as_matrix()
        off = np.array([s.x0, -dy, s.z0]); X = X + off; s.X, s.M = X, M; V = s.V; T = X - np.einsum('bij,bj->bi', M, s.H0); P = np.zeros_like(V)
        for k in range(4): b = s.K[:, k]; P += s.Kw[:, k:k + 1] * (np.einsum('nij,nj->ni', M[b], V) + T[b])
        for q, (i, l) in getattr(s, 'agarre', {}).items():  # cosas en la mano: siguen la mano pero cuelgan a plomo
            a, b = s.tramo[i]; mu = X[s.ix['wrist.' + l]]; k = s.ix['finger3-1.' + l]; p = X[k] * .75 + mu * .25 + M[s.ix['wrist.' + l]] @ s._palma(l) * (.045 if q[:4] in ('cafe', 'term') else .03); g = ctx['G']['Hips'].as_rotvec(); f = ctx['G']['Hips'].apply([0, 0, 1]); an = np.arctan2(f[0], f[2]); L = Ro.from_euler('y', an).as_matrix(); P[a:b] = s.partes[i][0] @ L.T @ Ro.from_euler('z', getattr(s, 'ladeo', 0)).as_matrix().T + p + ([0, -.045, 0] if q[:4] == 'cafe' else [0, 0, 0])
        if s.cola is not None:  # la cola de caballo se atrasa
            a, b = s.tramo[s.cola]; v = P[a:b]; o = v[:14].mean(0); r = np.clip((o[1] - v[:, 1] + .03) / .25, 0, 1); lag = .022 * np.sin(t * 30 * s.vel / 5.2 + s.fase); P[a:b] += np.c_[lag * r, 0 * r, .4 * lag * r]
        if getattr(s, 'post', None): s.post(t, P, ctx)
        return P
    def _palma(s, l):
        i = s.ix; a = s.H0[i['finger2-1.' + l]] - s.H0[i['wrist.' + l]]; b = s.H0[i['finger5-1.' + l]] - s.H0[i['wrist.' + l]]; n = np.cross(a, b) if l == 'R' else np.cross(b, a); n /= np.linalg.norm(n); return n if n[1] < 0 or abs(n[1]) < .2 and n[2] < 0 else -n

# --- capas: lo que se le agrega a la captura -----------------------------------------------------------------------------
suave = lambda t, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((t - a) / max(b - a, 1e-6), 0, 1))
def _mezcla(a, b, w):
    p, q = a.as_quat(), b.as_quat(); q = -q if (p * q).sum() < 0 else q; r = p * (1 - w) + q * w; return Ro.from_quat(r / np.linalg.norm(r))
def _marco(u, f, l, giro=0.):
    u = np.array(u, float); f = np.array(f, float); u /= np.linalg.norm(u); f /= np.linalg.norm(f); h = np.cross(u, f); h /= np.linalg.norm(h); ex = np.array([1., 0, 0]) if l == 'L' else np.array([-1., 0, 0]); ey = np.array([0, -1., 0]) if l == 'L' else np.array([0, 1., 0])
    def r(d, tw): A = np.stack([ex, ey, np.cross(ex, ey)], 1); B = np.stack([d, h, np.cross(d, h)], 1); return Ro.from_rotvec(d * tw) * Ro.from_matrix(B @ A.T)
    return r(u, 0), r(f, giro * .5), r(f, giro)
def brazo(l, u, f, w, giro=0., muneca=None):
    """u, f: direccion de brazo y antebrazo en el marco del cuerpo (afuera, arriba, adelante); pueden ser funciones de t"""
    S = {'L': 'Left', 'R': 'Right'}[l]; sg = 1 if l == 'L' else -1
    def c(t, X, s):
        k = w(t) if callable(w) else w
        if k <= 0: return
        g = X['G']['Spine1'].apply([0, 0, 1]); Y = Ro.from_euler('y', np.arctan2(g[0], g[2])); a = np.array(u(t) if callable(u) else u, float) * [sg, 1, 1]; b = np.array(f(t) if callable(f) else f, float) * [sg, 1, 1]; R = _marco(Y.apply(a), Y.apply(b), l, giro * sg)
        for n, r in zip(('Arm', 'ForeArm', 'Hand'), R):
            if n == 'Hand' and muneca is not None: r = Y * Ro.from_euler('xyz', np.array(muneca(t) if callable(muneca) else muneca) * [1, sg, sg]) * Y.inv() * r
            X['G'][S + n] = _mezcla(X['G'][S + n], r * s.Al[CLAVES.index(S + n)], k)
    return c
def mirada(yaw, pitch=lambda t: 0.):
    """gira cabeza, cuello y un poco el pecho; yaw en grados respecto a donde venia viendo"""
    def c(t, X, s):
        y, p = np.radians(yaw(t)), np.radians(pitch(t))
        for n, q in (('Head', 1.), ('Neck1', .62), ('Neck', .32), ('Spine1', .14), ('LeftShoulder', .12), ('RightShoulder', .12)):
            f = X['G'][n].apply([0, 0, 1]); lat = np.cross([0, 1, 0], f); lat /= np.linalg.norm(lat); X['G'][n] = Ro.from_rotvec(np.array([0, 1, 0]) * y * q) * Ro.from_rotvec(lat * p * q) * X['G'][n]
    return c
