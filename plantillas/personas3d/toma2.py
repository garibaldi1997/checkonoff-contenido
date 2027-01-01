"""Toma 2 de 'El minutito'. python toma2.py <p3d> <sub a|b> <modo caja|boceto|final|tela> <f0> <f1> <paso> [salida]
a = escucha, respira y se vuelve a amarrar el mandil (retrato, 75 mm). b = saca la charola entre vapor (50 mm).
La tela se simula una vez (modo tela) y queda en tela_<sub>.npz; los demas modos la leen."""
import sys, time; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from cocina import *; import captura as K
from scipy.interpolate import PchipInterpolator as PI
P3, SUB, MODO = sys.argv[1:4]; F0, F1, PASO = map(int, sys.argv[4:7]) if len(sys.argv) > 6 else (1, 1, 1); SAL = sys.argv[7] if len(sys.argv) > 7 else f'{P3}/pr/{SUB}_{MODO}'
ENV = __import__('os').environ; N = dict(a=108, b=108).get(SUB, 60); PREPARA = CREA = CADA = None; FLOJO = lambda t: 0.;  # ganchos para otras tomas (ver minutito/actos.py)
PASE = ENV.get('PASE', ''); PRE = 40; fps = 30; CAJA = MODO == 'caja'
def kf(t, *k): k = np.array(k, float); return PI(k[:, 0], k[:, 1])(np.clip(t, k[0, 0], k[-1, 0]))
Rz = lambda g: K.Ro.from_euler('z', np.radians(g)).as_matrix(); Rx = lambda g: K.Ro.from_euler('x', np.radians(g)).as_matrix(); Ry = lambda g: K.Ro.from_euler('y', np.radians(g)).as_matrix()
CAD = np.array([0, 0, -.012]); PIES = {'L': (np.array([.125, .035, .100]), 9), 'R': (np.array([-.115, .085, .100]), -12)}
def charola_mat(t):
    y = kf(t, (0, -.70), (.35, -.70), (1.5, -.42), (2.2, -.355), (3.8, -.35)); z = kf(t, (0, .962), (.35, .972), (.9, .995), (1.7, 1.03), (2.6, 1.045), (3.8, 1.04))
    return Matrix.Translation((kf(t, (0, 0), (1.6, .0), (3.0, .03), (3.8, .035)), y, z)) @ Matrix.Rotation(np.radians(kf(t, (0, 0), (1.5, 0), (2.8, 9), (3.8, 11))), 4, 'Z') @ Matrix.Rotation(np.radians(kf(t, (0, 0), (.5, 2), (1.5, -1.5), (2.4, 0), (3.8, 0))), 4, 'X')
def cuadro(c, clip, H, i):
    """giros y posiciones del cuadro i: captura + capa de actuacion + IK"""
    t = i / fps; n = len(clip['Pelvis']); D = {}
    if SUB == 'a': j = int(np.clip(70 + i * 1.0, 0, n - 1))
    else: j = int(np.clip(20 + i * 1.0, 0, n - 1))
    for h in clip: D[h] = clip[h][j].copy()
    cad = CAD + (H[j] - H[0]) * .6
    if SUB == 'a':
        yaw = kf(t, (0, 30), (1.0, 33), (1.6, 27), (2.5, -34), (3.2, -40), (3.8, -38)); cab = kf(t, (0, 2), (1.1, 0), (1.5, 6), (2.4, 30), (3.1, 35), (3.8, 33)); res = kf(t, (0, 0), (.75, .2), (1.35, 1), (2.05, -.35), (2.9, .1), (3.8, 0)); torso = kf(t, (0, 3), (1.4, 2), (2.6, -8), (3.8, -10))
        for h, k in (('Spine', .3), ('Spine1', .6), ('Spine2', 1.)): D[h] = Rz(torso * k) @ Rx(-res * 1.6 * k) @ D[h]
        base = D['Spine2']; D['Neck'] = Rz(yaw * .4) @ base @ Rx(4 + cab * .25); D['Head'] = Rz(yaw) @ Rx(cab) @ Ry(kf(t, (0, 4), (1.4, 5), (2.4, -4), (3.8, -3))) @ K.Ro.from_matrix(clip['Head'][j] @ clip['Head'][max(70, 0)].T).as_matrix()
        for l, s in (('L', 1), ('R', -1)): D[f'{l} Clavicle'] = D['Spine2'] @ Ry(-s * (1.5 + res * 3.0)) @ Rz(-s * 6)
    else:
        lean = kf(t, (0, 27), (.5, 28), (1.7, 9), (2.6, 4), (3.8, 3)); mira = kf(t, (0, 30), (1.2, 27), (2.2, 24), (3.0, 20), (3.8, 20)); yaw = kf(t, (0, 0), (1.6, 3), (2.6, 14), (3.8, 20))
        for h, k in (('Pelvis', .45), ('Spine', .7), ('Spine1', .9), ('Spine2', 1.)): D[h] = Rz(yaw * k * .5) @ Rx(lean * k) @ D[h]
        D['Neck'] = Rz(yaw * .7) @ Rx((lean + mira) * .55) @ np.eye(3); D['Head'] = Rz(yaw) @ Rx(mira) @ Ry(kf(t, (0, 0), (2.4, -5), (3.8, -7))) @ (clip['Head'][j] @ clip['Head'][20].T)
        cad = cad + [0, kf(t, (0, -.03), (.5, -.03), (1.8, .03), (3.8, .03)), 0]
        for l, s in (('L', 1), ('R', -1)): D[f'{l} Clavicle'] = D['Spine2'] @ Rz(-s * kf(t, (0, 12), (1.6, 3), (3.8, 2)))
    for l in 'LR': D.pop(f'{l} Foot', None); [D.pop(f'{l} {h}', None) for h in ('UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf')]; D.update({f'{l} {h}': np.eye(3) for h in ('UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf')}); D[f'{l} Foot'] = Rz(PIES[l][1])
    P = c.fk(D, cad)
    for l in 'LR': c.ik(D, P, f'{l} Thigh', f'{l} Calf', f'{l} Foot', PIES[l][0], Rz(PIES[l][1]) @ [0, -1, .05])
    ch = None
    if SUB == 'a':
        nudo = 1 if 1.7 < t < 3.5 else 0; jala = kf(t, (0, 0), (1.9, 0), (2.5, 1), (3.0, .35), (3.4, .9), (3.8, .3))
        for l, s in (('L', 1), ('R', -1)):
            o = .012 * np.sin(t * 7 + s) * kf(t, (0, 0), (1.6, 0), (2, 1), (3.3, 1), (3.8, .2)); m = D['Pelvis'] @ np.array([s * (.075 + .075 * jala + o), .185 + .03 * jala, .11 + o]) + P['Pelvis']; D[f'{l} Hand'] = D['Pelvis'] @ c.mano(l, np.array([-s * .75, .25, -.35]), np.array([s * .1, -.9, -.3])); c.ik(D, P, f'{l} UpperArm', f'{l} Forearm', f'{l} Hand', m, D['Spine2'] @ np.array([s * .9, .55, -.1])); c.dedos(D, l, [.5, .6, .7, .7], .5)
    else:
        ch = charola_mat(t); M = np.array(ch)
        for l, s in (('L', 1), ('R', -1)):
            R3 = M[:3, :3]; m = M[:3, :3] @ np.array([s * .262, .150, -.040]) + M[:3, 3]; D[f'{l} Hand'] = R3 @ c.mano(l, np.array([-s * .42, -.90, .06]), np.array([-s * .30, .05, .95])); c.ik(D, P, f'{l} UpperArm', f'{l} Forearm', f'{l} Hand', m, np.array([s * .75, .45, -.6])); c.dedos(D, l, [.16, .17, .2, .24], .95)
    return D, c.fk2(D, cad, P) if hasattr(c, 'fk2') else c.fk(D, cad), ch
def cara(H, i):
    t = i / fps; g = {'AU_11_NasolabialDeepener': .25, 'AU_41_LidDroop': .38, 'AK_27_MouthClose': 0}; p = lambda *q: sum(np.exp(-((t - a) / .055) ** 2) for a in q)
    if SUB == 'a':
        b = np.clip(p(.42, 1.52) + kf(t, (0, 0), (2.0, 0), (2.25, 1), (2.5, .15), (3.8, .15)), 0, 1); lado = kf(t, (0, .35), (.9, .45), (1.3, .15), (2.1, -.2), (3.8, -.15)); ab = kf(t, (0, 0), (1.2, 0), (1.6, .45), (2.4, .62), (3.8, .5)); g.update({'AK_03_BrowInnerUp': kf(t, (0, .2), (.6, .35), (1.4, .25), (2.0, .1), (3.8, .1)), 'AU_04_BrowLowerer': kf(t, (0, .06), (1.5, .2), (2.2, .0), (3.8, .04)), 'AK_36_MouthPressLeft': kf(t, (0, 0), (1.5, .1), (2.1, .5), (3.8, .35)), 'AK_37_MouthPressRight': kf(t, (0, 0), (1.5, .1), (2.1, .6), (3.8, .35)), 'AU_15_LipCornerDepressor': kf(t, (0, .1), (1.6, .22), (3.8, .15)), 'AK_50_NoseSneerLeft': kf(t, (0, 0), (1.2, .12), (1.7, 0)), 'AK_51_NoseSneerRight': kf(t, (0, 0), (1.2, .12), (1.7, 0))})
    else:
        b = np.clip(p(1.05, 2.75), 0, 1); lado = 0; ab = .55; e = kf(t, (0, .2), (1.2, .5), (2.4, .35), (3.8, .25)); g.update({'AK_19_EyeSquintLeft': e, 'AK_20_EyeSquintRight': e, 'AU_24_LipPressor': kf(t, (0, .5), (1.4, .4), (2.4, .1), (3.8, .1)), 'AU_04_BrowLowerer': kf(t, (0, .3), (1.4, .35), (2.6, .05), (3.8, .05)), 'AK_06_CheekPuff': kf(t, (0, 0), (2.0, 0), (2.35, .25), (2.8, 0))})
    g.update({'AK_09_EyeBlinkLeft': b, 'AK_10_EyeBlinkRight': b, 'AK_11_EyeLookDownLeft': ab, 'AK_12_EyeLookDownRight': ab, 'AU_61_EyesTurnLeft': max(lado, 0), 'AU_62_EyesTurnRight': max(-lado, 0)}); return g
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); Q = cocinera(f'{P3}/rb', f'{P3}/tx', f'{P3}/ph', pelo=MODO in ('final', 'boceto'), sub=2); A = Q['A']; c = K.Cuerpo(A); S = bpy.context.scene; S.render.fps = fps; S.frame_start = 1 - PRE; S.frame_end = N
    clip, H = c.clip('79_14', 0, 184, k=9); fr = [cuadro(c, clip, H, i) for i in range(N)]; rep = ({h: np.eye(3) for h in c.n}, None)
    D0 = fr[0][0]; X = []
    for i in range(PRE):  # de la pose de reposo a la primera pose, para que la tela asiente
        w = np.clip(i / (PRE * .6), 0, 1); w = w * w * (3 - 2 * w); D = {h: K.Ro.from_rotvec(K.Ro.from_matrix(D0[h]).as_rotvec() * w).as_matrix() for h in c.n}; X.append((D, c.fk(D, fr[0][1]['Pelvis'] * w + c.X['Pelvis'] * (1 - w) - c.X['Pelvis'])))
    c.claves(X + [f[:2] for f in fr], 1 - PRE)
    pies = np.array([[f[1][f'{l} Foot'] for l in 'LR'] for f in fr]); man = max(np.linalg.norm(f[1]['L Hand'] - f[1]['L Forearm']) for f in fr); print('pies, desplazamiento max mm', (np.ptp(pies, 0).max() * 1000).round(3))
    for k in cara(0, 0):
        kb = Q['cabeza'].data.shape_keys.key_blocks.get(k)
        if kb is None: print('falta', k); continue
        kb.slider_min = 0
        for i in range(N): kb.value = float(np.clip(cara(0, i)[k], 0, 1)); kb.keyframe_insert('value', frame=i + 1)
    m = Q['mandil']; fk_ = m.data.shape_keys.key_blocks['flojo']
    for i in range(1 - PRE, N + 1): fk_.value = float(kf(i / fps, (-2, .0), (-1.2, 1), (1.9, 1), (2.45, .12), (3.0, .2), (3.35, 0), (4, 0))) if SUB == 'a' else float(FLOJO(i / fps)); fk_.keyframe_insert('value', frame=i)
    npz = f'{P3}/tela_{SUB}.npz'
    if MODO == 'tela':
        bpy.context.view_layer.update(); S.frame_set(1 - PRE)
        for o in list(bpy.data.objects):
            if o.name.startswith(('pelo', 'paliacate')): bpy.data.objects.remove(o)
        B = maniqui(A, Q['cuerpo'], coords(Q['cuerpo'])); B.modifiers.new('col', 'COLLISION'); B.collision.thickness_outer = .005; B.collision.cloth_friction = 8; t = m.modifiers.new('tela', 'CLOTH'); s = t.settings; s.quality = 9; s.mass = .32; s.tension_stiffness = s.compression_stiffness = 30; s.shear_stiffness = 12; s.bending_stiffness = .9; s.air_damping = 1.2; s.tension_damping = s.compression_damping = 12; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.; z = t.collision_settings; z.distance_min = .004; z.collision_quality = 3; z.use_self_collision = True; z.self_distance_min = .003; t.point_cache.frame_start = 1 - PRE; t.point_cache.frame_end = N; V = []; t0 = time.time()
        for i in range(1 - PRE, N + 1):
            S.frame_set(i); e = m.evaluated_get(bpy.context.evaluated_depsgraph_get())
            if i >= 1: a = np.empty(len(e.data.vertices) * 3); e.data.vertices.foreach_get('co', a); V.append(a.reshape(-1, 3))
        V = np.array(V); np.savez_compressed(npz, v=V.astype(np.float32)); print('tela', V.shape, 'mov medio mm/cuadro', np.linalg.norm(np.diff(V, axis=0), axis=2).mean() * 1000, 'max', np.linalg.norm(np.diff(V, axis=0), axis=2).max() * 1000, time.time() - t0, 's'); return
    TE = np.load(npz)['v']; m.shape_key_clear(); m.modifiers.clear(); m.animation_data_clear(); g = m.modifiers.new('g', 'SOLIDIFY'); g.thickness = .0018; g = m.modifiers.new('s', 'SUBSURF'); g.levels = 1; g.render_levels = 1; ch, piezas = charola(f'{P3}/ph') if SUB == 'b' else (None, [])
    ya = set(bpy.data.objects); cocina(f'{P3}/ph', horno=SUB == 'b'); fondo = set(bpy.data.objects) - ya; luces(S); cams(S); fondo |= set(PREPARA(S, fondo) or ()) if PREPARA else set(); ch, piezas = CREA(Q, c, fr, clip, H) if CREA else (ch, piezas); mueve(S.camera); enfoca(S.camera, c, fr); aprieta(Q); pase(S, Q, ch, piezas, fondo)
    motor(dict(caja=16, boceto=20, final=int(ENV.get('SPP', 24))).get(MODO, 20), 1080, 1920, int(__import__('os').environ.get('ESC', 100 if MODO == 'final' else 45)), ruido=.03 if MODO == 'final' else .08)
    if 'CORTE' in ENV: b_ = [float(x) for x in ENV['CORTE'].split(',')]; R_ = S.render; R_.use_border = True; R_.use_crop_to_border = False; R_.border_min_x, R_.border_max_x, R_.border_min_y, R_.border_max_y = b_  # solo una franja del cuadro
    cy = S.cycles; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.volume_step_rate = 2.; cy.volume_max_steps = 96
    if CAJA: gris(Q, piezas)
    extra = globals().get('EXTRA'); 
    for i in sorted(range(F0, F1 + 1, PASO), key=lambda i: ((i - F0) // PASO % 6 not in (0,), i)):  # primero uno de cada 6, para ver el movimiento pronto
        if MODO == 'final' and __import__('os').path.exists(f'{SAL}{PASE}_{i:04d}.png'): continue
        t0 = time.time(); S.frame_set(i); m.data.vertices.foreach_set('co', TE[i - 1].reshape(-1)); m.data.update()
        vapor(i) if SUB == 'b' else None
        if ch: ch.matrix_world = fr[i - 1][2]
        if CADA: CADA(i)
        S.render.filepath = f'{SAL}{PASE}_{i:04d}.png'; bpy.ops.render.render(write_still=True); print('CUADRO', i, round(time.time() - t0, 1), 's', flush=True)
def cams(S):
    if SUB == 'a': camara((.62, -1.28, 1.56), (.01, .0, 1.455), 75, 2.0, (.035, -.06, 1.60))
    else: camara((1.95, -1.22, 1.52), (.0, -.19, 1.235), 56, 1.8, (.06, -.12, 1.50))
def mueve(C):
    """camara en mano muy leve; en a acompana el giro de la cabeza"""
    C.rotation_mode = 'XYZ'; r0 = np.array(C.rotation_euler); g = np.random.default_rng(8); fa = g.uniform(0, 6.28, (3, 3)); fr_ = np.array([.23, .51, 1.07]); am = np.array([.0022, .0011, .0004]) * (1 if SUB == 'a' else 1.2)
    for i in range(N):
        t = i / fps; e = (am[None] * np.sin(2 * np.pi * fr_[None] * t + fa)).sum(1); pan = np.radians(kf(t, (0, 0), (1.5, 0), (2.7, 3.1), (3.8, 3.2))) if SUB == 'a' else np.radians(kf(t, (0, 1.2), (3.8, -.6))); C.rotation_euler = r0 + [e[0], e[1] * .5, e[2] + pan]; C.keyframe_insert('rotation_euler', frame=i + 1)
def enfoca(C, c, fr):
    """el foco sigue los ojos, como lo haria el foquista"""
    C.data.dof.focus_object = None; eje = None
    for i, f in enumerate(fr):
        o = f[1]['Head'] + f[0]['Head'] @ (np.array([.02, -.060, 1.612]) - c.X['Head']); bpy.context.scene.frame_set(i + 1); Mw = np.array(C.matrix_world); C.data.dof.focus_distance = float((Mw[:3, 3] - o) @ Mw[:3, 2]) - .004; C.data.dof.keyframe_insert('focus_distance', frame=i + 1)
def pase(S, Q, ch, piezas, fondo):
    """PASE=fondo: placa quieta y mas ancha, sin persona. PASE=persona: solo ella (y la charola) con transparencia. PASE=vapor: solo el volumen"""
    if not PASE: return
    C = S.camera; np.savez(f'{P3}/cam_{SUB}.npz', R=np.array([(S.frame_set(i), np.array(C.matrix_world)[:3, :3])[1] for i in range(1, N + 1)]), mm=C.data.lens)
    ob = [o for o in bpy.data.objects if o.type in ('MESH', 'CURVES')]; fondo = {o.name for o in fondo}
    if PASE == 'fondo':
        for o in ob: o.hide_render = o.name not in fondo
        if 'SOMBRA' in ENV:  # la olla no se ve, pero deja su sombra y su reflejo en la barra
            for o in ob:
                q = o
                while q.parent: q = q.parent
                if q.name == 'olla' and o.name not in fondo: o.hide_render = False; o.visible_camera = False
        if SUB == 'b': area((1.9, -1.9, 1.9), (.46, -.97, .75), .6, 16, (1, .86, .70))  # para que se lea el costado del horno
        S.frame_set(min(67, N)); C.data.sensor_height *= 1.2; S.render.resolution_x = int(1080 * 1.5); S.render.resolution_y = int(1920 * 1.2); return
    S.render.film_transparent = True
    for o in ob:
        if o.name in fondo or PASE == 'vapor':
            if o.name.startswith('h_') or PASE == 'vapor' and o.name not in fondo: o.is_holdout = True
            else: o.visible_camera = False
def aprieta(Q):
    """mete 1 cm la filipina donde la tapa el mandil, para que ni el lazo ni los botones lo atraviesen"""
    B = Q['cuerpo']; V = coords(B); q = (V[:, 1] < -.02) & (abs(V[:, 0]) < .17) & (V[:, 2] > .5) & (V[:, 2] < 1.27); w = np.clip((.17 - abs(V[:, 0])) / .04, 0, 1) * np.clip((1.27 - V[:, 2]) / .05, 0, 1) * q
    V[:, 1] += .020 * w; W = np.linalg.inv(np.array(B.matrix_world)); B.data.vertices.foreach_set('co', (V @ W[:3, :3].T + W[:3, 3]).ravel())
def luces(S):
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.35, .42, .55, 1); b.inputs[1].default_value = .20
    f = Vector((0, 0, 1.45)); area((-2.1, .06, 1.9), f, .9, 62, (1, .55, .28))  # sol bajo por la ventana, contraluz
    if SUB == 'a': area((1.5, -1.0, 2.2), f, .7, 34, (1, .84, .66)); area((-1.2, -1.9, 1.5), f, 1.2, 7, (.55, .70, 1)); area((-.3, 1.3, 2.4), f, .5, 22, (1, .8, .58))
    else: area((1.2, -2.2, 2.3), f, .8, 30, (1, .86, .70)); area((-.3, 1.3, 2.4), f, .5, 30, (1, .8, .58)); area((0, -.95, 1.2), (0, .1, 1.35), .5, 9, (1, .42, .14))
    for x in (-1.5, -.2): area((x, 1.5, 2.6), (x, 1.9, 1.3), .35, 16, (1, .76, .48))
def vapor(i):
    """volumen OpenVDB del cuadro i (simulado con vapor.py)"""
    if CAJA or 'VAPOR' not in ENV or PASE in ('persona', 'fondo'): return
    f = [f"{__import__('os').environ['VAPOR']}/v_{i:04d}.vdb"]
    for o in [o for o in bpy.data.objects if o.type == 'VOLUME']: v = o.data; bpy.data.objects.remove(o); bpy.data.volumes.remove(v)
    v = bpy.data.volumes.new('vapor'); v.filepath = f[0]; o = bpy.data.objects.new('vapor', v); bpy.context.collection.objects.link(o); m = bpy.data.materials.get('vapor')
    if not m:
        m = bpy.data.materials.new('vapor'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); a = nodo(t, 'ShaderNodeAttribute'); a.attribute_name = 'density'; k = nodo(t, 'ShaderNodeMath', operation='MULTIPLY'); k.inputs[1].default_value = float(ENV.get('DENS', 24)); t.links.new(a.outputs['Fac'], k.inputs[0]); s_ = nodo(t, 'ShaderNodeVolumeScatter'); s_.inputs['Color'].default_value = (.97, .97, .97, 1); s_.inputs['Anisotropy'].default_value = .45; t.links.new(k.outputs[0], s_.inputs['Density']); u = nodo(t, 'ShaderNodeOutputMaterial'); t.links.new(s_.outputs[0], u.inputs['Volume'])
    v.materials.append(m)
def gris(Q, piezas):
    """caja gris: todo de un color, la persona azul, sin pelo ni relieve"""
    def liso(n, c): m, t, b = material(n); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .8; return m
    g, a, o_ = liso('gris', (.36, .36, .37)), liso('azul', (.16, .30, .55)), liso('claro', (.55, .55, .56)); per = {Q[k].name for k in ('cabeza', 'cuerpo', 'paliacate')}; man = {Q[k].name for k in ('mandil', 'cuello', 'cintura')}
    for o in bpy.data.objects:
        if o.type == 'MESH' and not any(s.material and 'cielo' in s.material.name for s in o.material_slots): 
            for s in o.material_slots: s.material = a if o.name in per else o_ if o.name in man else g
        if o.type == 'MESH' and o.name in per: [setattr(x, 'render_levels', 0) for x in o.modifiers if x.type == 'SUBSURF']
    c = bpy.context.scene.camera.data; c.dof.use_dof = False
if __name__ == '__main__': main()
