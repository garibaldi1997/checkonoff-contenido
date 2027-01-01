"""Actuacion de las demas tomas con persona. python actos.py <p3d> <c|d|e> <modo> <f0> <f1> <paso> [salida]  (mismos modos y pases que toma2.py)
c = 6:00, de espaldas, se desamarra el mandil. d = 6:12, oye y voltea. e = 6:25, de espaldas deja la olla.
Ella siempre esta en el origen viendo a -y; la cocina, las luces y la camara se acomodan a su alrededor."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'personas3d'))
import toma2 as T; from toma2 import *; from reloj import reloj
DUR = dict(c=123, d=56, e=100); T.N = N = DUR[SUB]
POS, YAW = dict(c=((.34, .80, 0), 163), d=((0, 0, 0), 0), e=((-1.20, .56, 0), -90))[SUB]
G = Matrix.Translation(POS) @ Matrix.Rotation(np.radians(YAW), 4, 'Z')
CAM = dict(c=((.62, -2.02, 1.22), (.48, .9, 1.13), 43, 5.6), d=((1.24, -.52, 1.60), (.02, -.085, 1.475), 70, 2.0), e=((.42, 1.27, 1.66), (-1.42, .60, 1.20), 46, 2.0))[SUB]
mano_ = lambda a, b, w: K.Ro.from_rotvec(K.Ro.from_matrix(a @ b.T).as_rotvec() * (1 - w)).as_matrix() @ b
def olla_mat(t): return Matrix.Translation((-.13, kf(t, (0, -.44), (.9, -.56), (3.4, -.56)), kf(t, (0, 1.06), (.35, 1.05), (.95, .902), (3.4, .902)))) @ Matrix.Rotation(np.radians(kf(t, (0, 3), (.9, 0), (3.4, 0))), 4, 'X')
def cuadro(c, clip, H, i):
    t = i / fps; n = len(clip['Pelvis']); D = {}; j = int(np.clip(dict(c=100, d=60, e=25)[SUB] + i * .6, 0, n - 1))
    for h in clip: D[h] = clip[h][j].copy()
    cad = CAD + (H[j] - H[0]) * .5; res = 0
    if SUB == 'c': yaw = kf(t, (0, 0), (1.5, 2), (2.1, -6), (2.7, -24), (4.1, -27)); cab = kf(t, (0, 18), (1.3, 16), (2.2, 4), (2.9, 2), (3.5, 10), (4.1, 12)); torso = kf(t, (0, 2), (1.2, -2), (2.3, -3), (2.9, -8), (4.1, -9)); lean = kf(t, (0, 2), (1.2, 4), (2.2, 0), (4.1, 1)); res = kf(t, (0, 0), (2.6, .1), (3.1, 1), (3.8, -.5), (4.1, -.3)); rol = kf(t, (0, 0), (2.9, 3), (4.1, 3))
    if SUB == 'd': yaw = kf(t, (0, 12), (.30, 14), (.75, 33), (1.85, 37)); cab = kf(t, (0, 26), (.3, 24), (.8, 3), (1.85, 2)); torso = kf(t, (0, 4), (.5, 5), (1.0, 13), (1.85, 15)); lean = kf(t, (0, 5), (.9, 2), (1.85, 1)); res = kf(t, (0, 0), (.8, .1), (1.25, .9), (1.85, -.1)); rol = kf(t, (0, 2), (.8, -3), (1.85, -5))
    if SUB == 'e': yaw = kf(t, (0, -8), (1.2, -6), (1.75, 24), (2.6, 26), (3.4, 18)); cab = kf(t, (0, 22), (.9, 30), (1.4, 20), (1.8, 4), (3.4, 5)); torso = kf(t, (0, -14), (1.2, -12), (2.0, 4), (3.4, 5)); lean = kf(t, (0, 8), (.9, 17), (1.5, 7), (2.2, 2), (3.4, 2)); res = kf(t, (0, 0), (2.5, .2), (3.0, .9), (3.4, .1)); rol = kf(t, (0, 0), (1.8, 4), (3.4, 2))
    for h, k in (('Pelvis', .35), ('Spine', .6), ('Spine1', .85), ('Spine2', 1.)): D[h] = Rz(torso * k) @ Rx(lean * k - res * 1.4 * k) @ K.Ro.from_rotvec(K.Ro.from_matrix(clip[h][j]).as_rotvec() * .6).as_matrix()
    D['Neck'] = Rz(torso + (yaw - torso) * .4) @ Rx(lean + cab * .4 + 4); D['Head'] = Rz(yaw) @ Rx(cab) @ Ry(rol) @ (clip['Head'][j] @ clip['Head'][60].T if SUB != 'c' else np.eye(3))
    for l, s in (('L', 1), ('R', -1)): D[f'{l} Clavicle'] = D['Spine2'] @ Ry(-s * (1 + res * 3.)) @ Rz(-s * (kf(t, (0, -10), (1.1, -12), (2, -4), (4, -3)) if SUB == 'c' else 5))
    for l in 'LR': [D.pop(f'{l} {h}', None) for h in ('Foot', 'UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf')]; D.update({f'{l} {h}': np.eye(3) for h in ('UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf')}); D[f'{l} Foot'] = Rz(PIES[l][1])
    P = c.fk(D, cad)
    for l in 'LR': c.ik(D, P, f'{l} Thigh', f'{l} Calf', f'{l} Foot', PIES[l][0], Rz(PIES[l][1]) @ [0, -1, .05])
    ch = None; cu = lambda p: P['Spine'] + D['Spine'] @ (np.asarray(p, float) - c.X['Spine'])
    for l, s in (('L', 1), ('R', -1)):
        if SUB == 'c':
            x = kf(t, (0, .055), (.45, .065), (1.1, .185), (1.35, .225), (1.9, .325), (4.1, .335)); y = kf(t, (0, .205), (.45, .215), (1.1, .285), (1.4, .27), (1.95, .10), (4.1, .075)); z = kf(t, (0, 1.10), (.45, 1.10), (1.1, 1.085), (1.95, 1.02), (2.9, 1.02), (3.6, .985), (4.1, .98)); m = cu([s * x, y, z + .004 * np.sin(t * 9 + s) * (t < 1.1)]); w = float(kf(t, (0, 0), (1.1, .1), (1.9, 1), (4.1, 1)))
            a = D['Spine'] @ c.mano(l, np.array([-s * .62, .10, -.55]), np.array([s * .1, -.9, -.3])); b = D['Spine'] @ c.mano(l, np.array([s * .10, -.62, -.72]), np.array([-s * .95, -.1, .1])); D[f'{l} Hand'] = mano_(a, b, w); c.ik(D, P, f'{l} UpperArm', f'{l} Forearm', f'{l} Hand', m, D['Spine2'] @ np.array([s * .85, .60, -.2])); c.dedos(D, l, [.62, .78, .85, .9], .35)
        if SUB == 'd': D[f'{l} Hand'] = c.mano(l, np.array([-s * .4, -.85, -.2]), np.array([-s * .5, .1, -.8])); c.ik(D, P, f'{l} UpperArm', f'{l} Forearm', f'{l} Hand', np.array([s * .16, -.27, 1.03]), np.array([s * .8, .4, -.5])); c.dedos(D, l, .4)
        if SUB == 'e':
            M = np.array(olla_mat(t)); g = M[:3, :3] @ np.array([s * .196, .052, .140]) + M[:3, 3]; f = cu([s * .265, -.13, .93]); w = float(kf(t, (0, 0), (1.15, 0), (1.9, 1), (3.4, 1))); arco = np.array([s * .05, 0, .07]) * np.sin(np.pi * w); a = c.mano(l, np.array([-s * .36, -.74, -.56]), np.array([-s * .90, .30, .18])); b = c.mano(l, np.array([s * .05, -.30, -.95]), np.array([-s * .95, .1, .1])); D[f'{l} Hand'] = mano_(a, b, w); c.ik(D, P, f'{l} UpperArm', f'{l} Forearm', f'{l} Hand', g * (1 - w) + f * w + arco, np.array([s * .45, .60, -.75])); c.dedos(D, l, [.46 - .16 * w, .50 - .16 * w, .54 - .12 * w, .58 - .1 * w], .4 - .1 * w)
    return D, c.fk(D, cad), olla_mat(t) if SUB == 'e' else None
def cara(H, i):
    t = i / fps; p = lambda *q: sum(np.exp(-((t - a) / .055) ** 2) for a in q); g = {'AU_11_NasolabialDeepener': .25, 'AU_41_LidDroop': .35}
    if SUB == 'd':
        b = np.clip(p(.42, 1.38), 0, 1); e = kf(t, (0, .7), (.3, .6), (.62, .08), (1.85, .05)); lado = kf(t, (0, 0), (.25, .15), (.5, .55), (.95, .3), (1.85, .22)); g.update({'AK_03_BrowInnerUp': kf(t, (0, .05), (.7, .35), (1.2, .30), (1.85, .15)), 'AU_04_BrowLowerer': kf(t, (0, .1), (1.2, .08), (1.85, .15)), 'AK_36_MouthPressLeft': kf(t, (0, .1), (1.0, .15), (1.6, .55), (1.85, .5)), 'AK_37_MouthPressRight': kf(t, (0, .1), (1.0, .15), (1.6, .6), (1.85, .55)), 'AU_15_LipCornerDepressor': kf(t, (0, .05), (1.5, .18), (1.85, .18))})
    else: b, e, lado = p(1.2, 2.8), .3, 0
    g.update({'AK_09_EyeBlinkLeft': b, 'AK_10_EyeBlinkRight': b, 'AK_11_EyeLookDownLeft': e, 'AK_12_EyeLookDownRight': e, 'AU_61_EyesTurnLeft': max(lado, 0), 'AU_62_EyesTurnRight': max(-lado, 0)}); return g
def cams(S): camara(*CAM[:4], CAM[3] and tuple(POS[:2]) + (1.5,))
def luces(S):
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.35, .42, .55, 1); b.inputs[1].default_value = .20; f = Vector(POS) + Vector((0, 0, 1.4)); area((-2.1, .06, 1.9), f, .9, 62, (1, .55, .28))
    if SUB == 'c': area((1.7, -1.5, 2.4), f, .9, 52, (1, .84, .66)); area((-1.3, -1.9, 1.6), f, 1.3, 14, (.55, .70, 1))
    if SUB == 'd': area((1.5, -1.9, 2.1), f, .8, 40, (1, .84, .66)); area((.9, 1.2, 2.2), f, .5, 24, (1, .78, .55)); area((-.4, -1.6, 1.3), f, 1., 5, (.55, .70, 1))
    if SUB == 'e': area((.9, .2, 2.5), f, .7, 34, (1, .84, .66)); area((-.6, 1.5, 2.4), f, .5, 16, (1, .8, .58))
    for x in (-1.5, -.2, 1.0): area((x, 1.5, 2.6), (x, 1.9, 1.3), .35, 16, (1, .76, .48))
def mueve(C):
    C.rotation_mode = 'XYZ'; r0 = np.array(C.rotation_euler); g = np.random.default_rng(dict(c=3, d=5, e=6)[SUB]); fa = g.uniform(0, 6.28, (3, 3)); fr_ = np.array([.23, .51, 1.07]); am = np.array([.0022, .0011, .0004]) * .9
    for i in range(N): t = i / fps; e = (am[None] * np.sin(2 * np.pi * fr_[None] * t + fa)).sum(1); C.rotation_euler = r0 + [e[0], 0, e[2]]; C.keyframe_insert('rotation_euler', frame=i + 1)
def enfoca(C, c, fr):
    for i, f in enumerate(fr):
        o = f[1]['Head'] + f[0]['Head'] @ (np.array([.02, -.060, 1.612] if SUB == 'd' else [.03, .06, 1.60]) - c.X['Head']); bpy.context.scene.frame_set(i + 1); Mw = np.array(C.matrix_world); C.data.dof.focus_distance = float((Mw[:3, 3] - o) @ Mw[:3, 2]) - .004; C.data.dof.keyframe_insert('focus_distance', frame=i + 1)
def prepara(S, fondo):
    nu = set()
    if SUB == 'c': a = set(bpy.data.objects); reloj(P3, 6, 0); nu = set(bpy.data.objects) - a
    if SUB == 'e':
        for o in fondo:
            w = o.matrix_world.translation
            if o.name.startswith(('pot_enamel_01_e', 'brass_pot_01_e', 'wooden_bowl_01_e', 'yellow_onion_e')) and w.x < -1.6 and w.y < 1.2: o.matrix_world = Matrix.Translation((0, -.46 if w.y < .5 else .26, 0)) @ o.matrix_world
    if SUB == 'c':  # repisa de arriba despejada para el letrero
        for o in fondo:
            if o.type == 'EMPTY' and o.matrix_world.translation.z > 1.8 and o.matrix_world.translation.x > -1.1: o.matrix_world = Matrix.Translation((-1.9, 0, 0)) @ o.matrix_world
    Gi = G.inverted(); bpy.context.view_layer.update()
    for o in [o for o in (fondo | nu | {S.camera} | {o for o in bpy.data.objects if o.type == 'LIGHT'}) if o.parent is None]: o.matrix_world = Gi @ o.matrix_world
    bpy.context.view_layer.update(); return nu
ASA, ASAZ = .165, .13
CINTAS = {}
def crea(Q, c, fr, clip, H):
    """cintas del mandil: cuerda con gravedad, presa en la orilla del mandil y en la mano; en e, el mono ya hecho. Y la olla"""
    ce = Q['cintura']; V = coords(ce); mid = (V[0::2] + V[1::2]) / 2; n = len(mid); ce.hide_render = SUB == 'c'; ca = np.zeros(3); NR = 46; mt = ce.data.materials[0]; cen = mid[n // 2]
    def malla_(nom): u = np.linspace(0, 1, NR); o = malla(nom, np.zeros((NR * 2, 3)), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(NR - 1)], mt, [(a, q * .7) for q in u for a in (0, .03)], False); x = o.modifiers.new('g', 'SOLIDIFY'); x.thickness = .0022; return o
    def ancho(X, an, D): T_ = np.gradient(X, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True) + 1e-9; fu = X - (X[:, 2:] * [0, 0, 1] + np.array([0, .0, 0])); fu[:, 2] = 0; fu[:, 1] -= .0; W_ = np.cross(fu, T_); W_ /= np.linalg.norm(W_, axis=1, keepdims=True) + 1e-9; [W_.__setitem__(k, W_[k] * np.sign(W_[k] @ W_[k - 1] + 1e-9)) for k in range(1, len(W_))]; return np.stack([X - W_ * an / 2, X + W_ * an / 2], 1).reshape(-1, 3)
    tr = lambda f, p: f[1]['Spine'] + (np.asarray(p, float) - c.X['Spine']) @ f[0]['Spine'].T
    half = {'L': mid[:n // 2 + 1], 'R': mid[n // 2:][::-1]} if mid[0, 0] > 0 else {'R': mid[:n // 2 + 1], 'L': mid[n // 2:][::-1]}
    if SUB in 'ce':
        for l, s in (('L', 1), ('R', -1)):
            pa = half[l]; lb = np.linalg.norm(np.diff(pa, axis=0), axis=1).sum(); Ltot = lb + .34; seg = Ltot / (NR - 1); kb = int(round(lb / seg)); q = np.linspace(0, 1, kb + 1); be = np.stack([np.interp(q, np.linspace(0, 1, len(pa)), pa[:, a]) for a in range(3)], 1); X = np.concatenate([be, be[-1] + np.array([s * .010, .012, 0]) + np.arange(1, NR - kb)[:, None] * seg * np.array([s * .42, .10, -.90])]); Xa = X.copy(); out = []; sm = 8; tu = 1.12; h_ = NR - 9
            for i in range(-30 * sm, N * sm):
                k = max(i, 0) / sm; f = fr[min(int(k), N - 1)]; f2 = fr[min(int(k) + 1, N - 1)]; w = k - int(k); t = max(i, 0) / sm / fps; loc = lambda p: (np.asarray(p) - c.X['Spine']); Bt = tr(f, be) * (1 - w) + tr(f2, be) * w
                v = (X - Xa) * .985; Xa = X.copy(); X = X + np.clip(v, -.02, .02) + np.array([0, 0, -9.8]) * (1 / fps / sm) ** 2
                man = None
                if SUB == 'c': h, nn = c.pal[l]; man = sum((g[1][f'{l} Hand'] + g[0][f'{l} Hand'] @ (h * .092 + nn * .026)) * z for g, z in ((f, 1 - w), (f2, w)))
                for _ in range(26):
                    d = np.diff(X, axis=0); L_ = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; e = d * (1 - seg / L_) * .5
                    for o_ in (0, 1): d = X[1:] - X[:-1]; L_ = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; e = d * (1 - seg / L_) * .5; X[:-1][o_::2] += e[o_::2]; X[1:][o_::2] -= e[o_::2]
                    if t < tu or SUB == 'e': X[:kb + 1] = Bt
                    else: X[0] = Bt[0]
                    if man is not None: X[h_] = man
                    ctr = np.array([f[1]['Spine'][0], f[1]['Spine'][1] + .028]); r2 = ((X[:, 0] - ctr[0]) / .168) ** 2 + ((X[:, 1] - ctr[1]) / (cen[1] - .030)) ** 2; dd = (r2 < 1) & (np.arange(NR) > (kb if t < tu or SUB == 'e' else 2)); X[dd, :2] = ctr + (X[dd, :2] - ctr) / np.sqrt(r2[dd, None])
                if i >= 0 and i % sm == 0: out.append(ancho(X, .03, None))
            CINTAS[malla_('cinta_' + l)] = np.array(out)
        # mono: dos orejas y el nudo
        for s in (-1, 1):
            u = np.linspace(0, 1, NR); out = []
            for i, f in enumerate(fr):
                t = i / fps; z = 1. if SUB == 'e' else float(kf(t, (0, 1), (.35, .95), (1.02, .06), (4.1, .0))); a = np.stack([s * (.004 + .078 * z * np.sin(np.pi * u)), cen[1] + .010 + .017 * z * np.sin(2 * np.pi * u) + .016 * np.sin(np.pi * u), cen[2] + .004 - .034 * z * np.sin(np.pi * u) ** 2], 1); b = ancho(tr(f, a), .029 * max(z, .02), None); out.append(b if t < 1.12 or SUB == 'e' else b * 0 + tr(f, cen + [0, -.05, 0])); 
            CINTAS[malla_('oreja')] = np.array(out)
        th = np.linspace(0, 2 * np.pi, 20, endpoint=False); ph = np.linspace(.1, 3.04, 12); V0 = np.array([cen + [.014 * np.sin(p) * np.cos(a), .010 + .009 * np.sin(p) * np.sin(a), .004 + .017 * np.cos(p)] for p in ph for a in th]); o = malla('nudo_m', V0, [(i * 20 + j, i * 20 + (j + 1) % 20, (i + 1) * 20 + (j + 1) % 20, (i + 1) * 20 + j) for i in range(11) for j in range(20)], mt); CINTAS[o] = np.array([tr(f, V0) if i / fps < 1.12 or SUB == 'e' else V0 * 0 + tr(f, cen + [0, -.05, 0]) for i, f in enumerate(fr)])
    if SUB != 'e': return None, []
    e = bpy.data.objects.new('olla', None); bpy.context.collection.objects.link(e); a = set(bpy.data.objects); ob = trae(f'{P3}/ph', 'pot_enamel_01', (0, 0, 0), .20, 0); bpy.context.view_layer.update(); P = np.array([(o.matrix_world @ Vector(q))[:] for o in ob for q in o.bound_box]); print('olla', P.min(0).round(3), P.max(0).round(3))
    for o in set(bpy.data.objects) - a:
        if o.parent is None: o.parent = e
    return e, ob
def cada(i):
    for o, V in CINTAS.items(): o.data.vertices.foreach_set('co', V[i - 1].reshape(-1)); o.data.update()
T.cuadro, T.cara, T.cams, T.luces, T.mueve, T.enfoca, T.PREPARA, T.CREA, T.CADA = cuadro, cara, cams, luces, mueve, enfoca, prepara, crea, cada
T.FLOJO = (lambda t: kf(t, (0, 0), (1.1, 0), (1.7, .8), (2.1, 1), (9, 1))) if SUB == 'c' else (lambda t: 0.)
if __name__ == '__main__': T.main()
