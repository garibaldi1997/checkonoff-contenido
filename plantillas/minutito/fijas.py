"""Tomas sin persona: relojes, mandil colgado (tela simulada), recibos y pizarron del cierre.
python fijas.py <p3d> tela            -> colgado.npz
python fijas.py <p3d> <t3r|t4r|t5|t6|t7> <caja|placa|mandil> <f0> <f1> <paso> <salida>    (placa = un cuadro completo; mandil = solo la franja donde se mueve la tela)"""
import sys, pathlib, os; P3, TOMA = sys.argv[1:3]; RES = sys.argv[3:]; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'personas3d')); sys.argv = [sys.argv[0], P3, 'a', 'x']
import toma2 as T; from cocina import *; from reloj import reloj; import time
NU, NV, PRE, N5, N6 = 57, 76, 60, 144, 138; GAN = np.array([1.45, 1.925, 1.74]); NT = N5 + N6
def patron():
    v = np.linspace(0, 1, NV); w = np.where(v < .30, .145 + (.40 - .145) * np.clip((v - .04) / .26, 0, 1) ** 1.6, .40 + .03 * (v - .30)); u = np.linspace(-1, 1, NU); X = w[:, None] * u[None]; return np.stack([X, np.zeros_like(X), np.repeat(-.86 * v[:, None], NU, 1)], -1)
def esquina(f):
    """lo acaban de colgar: el gancho recibe el tiron y el mandil se mece; luego casi quieto"""
    t = max(f, 0) / 30; return np.array([.050 * np.exp(-t * 1.25) * np.cos(t * 5.4) , -.022 * np.exp(-t * 1.5) * abs(np.cos(t * 2.7)), 0])
def tela():
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 30; S.frame_start = 1 - PRE; S.frame_end = NT; X = patron(); V = X + GAN + [0, 0, -.13]; V[..., 1] -= .012 * (1 + np.sin(X[..., 0] * 30)) ; F = [(i * NU + j, i * NU + j + 1, (i + 1) * NU + j + 1, (i + 1) * NU + j) for i in range(NV - 1) for j in range(NU - 1)]; o = malla('mandil', V.reshape(-1, 3), F)
    g = o.vertex_groups.new(name='pin'); iz = [i * NU + j for i in range(2) for j in range(3)]; de = [i * NU + NU - 1 - j for i in range(2) for j in range(3)]; g.add(iz + de, 1., 'REPLACE'); o.shape_key_add(name='Basis'); B = V.reshape(-1, 3)
    for k, e in (('jx', (1, 0, 0)), ('jy', (0, 1, 0))): q = o.shape_key_add(name=k); q.slider_min = -1; W = B.copy(); W[iz + de] += np.array(e); q.data.foreach_set('co', W.ravel())
    q = o.shape_key_add(name='junta'); W = B.copy(); W[iz, 0] += .062; W[de, 0] -= .062; q.data.foreach_set('co', W.ravel()); K = o.data.shape_keys.key_blocks
    for f in range(1 - PRE, NT + 1):
        e = esquina(f - 1); K['jx'].value = e[0]; K['jy'].value = e[1]; K['junta'].value = min((f + PRE) / 22, 1); [K[k].keyframe_insert('value', frame=f) for k in ('jx', 'jy', 'junta')]
    pa = malla('pared', [(0, 1.945, 0), (3, 1.945, 0), (3, 1.945, 3), (0, 1.945, 3)], [(0, 1, 2, 3)]); pa.modifiers.new('c', 'COLLISION'); pa.collision.thickness_outer = .004; pa.collision.cloth_friction = 12
    bpy.ops.object.effector_add(type='WIND', location=(.8, .6, 1.2), rotation=(-1.2, .5, 0)); w = bpy.context.object.field; w.noise = 2.5
    for f, s in ((1 - PRE, 0), (0, 0), (8, 55), (70, 30), (N5, 26), (NT, 30)): w.strength = s; w.keyframe_insert('strength', frame=f)
    t = o.modifiers.new('tela', 'CLOTH'); s = t.settings; s.quality = 9; s.mass = .32; s.tension_stiffness = s.compression_stiffness = 30; s.shear_stiffness = 12; s.bending_stiffness = .8; s.air_damping = 1.; s.tension_damping = s.compression_damping = 10; s.vertex_group_mass = 'pin'; z = t.collision_settings; z.distance_min = .004; z.collision_quality = 3; z.use_self_collision = True; z.self_distance_min = .003; t.point_cache.frame_start = 1 - PRE; t.point_cache.frame_end = NT; R = []
    for f in range(1 - PRE, NT + 1):
        S.frame_set(f); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a = np.empty(len(e.data.vertices) * 3); e.data.vertices.foreach_get('co', a); R.append(a.reshape(-1, 3))
    R = np.array(R); iw = int(.31 * (NV - 1)); C = []
    for j, s in ((0, -1), (NU - 1, 1)):  # las dos cintas de la cintura, cuerda con gravedad
        NR = 34; L = .46 / (NR - 1); A0 = R[:, iw * NU + j]; X = A0[0] + np.arange(NR)[:, None] * L * np.array([s * .3, -.05, -.95]); Xa = X.copy(); q = []
        for f in range(len(R)):
            for k in range(8):
                v = np.clip((X - Xa) * .99, -.02, .02); Xa = X.copy(); X = X + v + np.array([0, 0, -9.8]) / 240 ** 2; p = A0[f] * (k + 1) / 8 + A0[max(f - 1, 0)] * (7 - k) / 8
                for _ in range(24):
                    for o_ in (0, 1): d = X[1:] - X[:-1]; n = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; e = d * (1 - L / n) * .5; X[:-1][o_::2] += e[o_::2]; X[1:][o_::2] -= e[o_::2]
                    X[0] = p; X[:, 1] = np.minimum(X[:, 1], 1.938)
            q.append(X.copy())
        C.append(np.array(q)[PRE:])
    R = R[PRE:]; np.savez_compressed(f'{P3}/colgado.npz', v=R.astype(np.float32), c=np.array(C, np.float32)); print('colgado', R.shape, 'mov mm/cuadro', [(np.linalg.norm(np.diff(R[a:b], axis=0), axis=2).mean() * 1000).round(2) for a, b in ((0, 30), (60, 90), (150, 250))])
def mandil():
    Z = np.load(f'{P3}/colgado.npz'); V, C = Z['v'], Z['c']; X = patron(); m = pbr('mezclilla', f'{P3}/ph/denim_fabric_04', 3.2, (.42, .47, .55), bump=1.3); F = [(i * NU + j, i * NU + j + 1, (i + 1) * NU + j + 1, (i + 1) * NU + j) for i in range(NV - 1) for j in range(NU - 1)]; o = malla('mandil', V[0], F, m, X[..., [0, 2]].reshape(-1, 2)); g = o.modifiers.new('g', 'SOLIDIFY'); g.thickness = .0018; g = o.modifiers.new('s', 'SUBSURF'); g.render_levels = 1; cin = []; NR = C.shape[2]
    for k in range(2): c = malla('cinta', np.zeros((NR * 2, 3)), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(NR - 1)], m, [(a, i * .014) for i in range(NR) for a in (0, .03)], False); g = c.modifiers.new('g', 'SOLIDIFY'); g.thickness = .0022; cin.append(c)
    cu = malla('cuello', np.zeros((48, 3)), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(23)], m, [(a, i * .016) for i in range(24) for a in (0, .024)], False); g = cu.modifiers.new('g', 'SOLIDIFY'); g.thickness = .0022
    def pon(i):
        i = int(np.clip(i, 0, len(V) - 1)); o.data.vertices.foreach_set('co', V[i].ravel()); o.data.update()
        for k, c in enumerate(cin): P = C[k, i]; c.data.vertices.foreach_set('co', np.stack([P - [.015, 0, 0], P + [.015, .002, 0]], 1).ravel().astype(np.float32)); c.data.update()
        a, b = V[i][1], V[i][NU - 2]; u = np.linspace(0, 1, 24)[:, None]; h = GAN + [0, -.022, .004]; P = np.where(u < .5, a + (h - a) * np.clip(u * 2, 0, 1), h + (b - h) * np.clip(u * 2 - 1, 0, 1)); P[:, 2] -= .004 * np.abs(u[:, 0] - .5) * 0; W = np.stack([P + [-.010, 0, -.003], P + [.010, 0, .003]], 1) if False else np.stack([P - [0, 0, .012], P + [0, -.003, .012]], 1); cu.data.vertices.foreach_set('co', W.ravel().astype(np.float32)); cu.data.update()
    return pon
def detalles_pared():
    md = pbr('madera', f'{P3}/ph/wood_table_worn', 1.6, (.75, .62, .5)); cr = metal('gancho', (.55, .50, .42), .3); caja('riel', (1.33, 1.935, 1.765), (.86, .022, .085), md, .005)
    for x in (1.02, 1.235, 1.45, 1.665): caja('g1', (x, 1.915, 1.75), (.014, .030, .014), cr, .004); caja('g2', (x, 1.898, 1.762), (.014, .008, .036), cr, .003)
    w = material('placa')[0]; w.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.72, .69, .60, 1); caja('apagador', (.99, 1.944, 1.28), (.075, .010, .118), w, .004); caja('apagador2', (.99, 1.938, 1.283), (.020, .014, .038), w, .003)
def recibos(c):
    Ib = metal('inox_m', eje=0); caja('mostrador', (c[0], c[1] + .05, c[2] - .03), (1.7, .72, .05), Ib); m, t, b = material('recibo'); im = nodo(t, 'ShaderNodeTexImage', image=img(f'{P3}/tx/recibo.png')); t.links.new(im.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .75; r = np.random.default_rng(4)
    for k, (x, y, a) in enumerate(((-.125, .045, 15), (.125, .055, -14), (.03, .075, -4), (.0, -.015, 3))):
        n = 15; u, v = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(-.5, .5, n)); q = np.radians(a); X = u * .20; Y = v * .258; z = .0015 + k * .0034 + .0035 * np.clip(np.abs(u) * 2 - .55, 0, 1) ** 2 * (v > -.3) * r.uniform(.3, 1.) + .002 * np.sin(3 * u + k); V = np.stack([c[0] + x + X * np.cos(q) - Y * np.sin(q), c[1] + y + X * np.sin(q) + Y * np.cos(q), c[2] + z], -1).reshape(-1, 3); o = malla('recibo', V, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)], m, np.stack([u + .5, v + .5], -1).reshape(-1, 2))
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=.0042, depth=.145, location=(c[0] + .135, c[1] - .07, c[2] + .016), rotation=(np.pi / 2, 0, -.5)); l = material('pluma')[0]; l.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.55, .03, .03, 1); l.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .25; bpy.context.object.data.materials.append(l)
def pizarron(c, w=.80, h=1.06):
    md = pbr('marco_p', f'{P3}/ph/wood_table_worn', 1.4, (.80, .62, .46)); m, t, b = material('pizarra'); L = t.links.new; tc = nodo(t, 'ShaderNodeTexCoord'); mp = nodo(t, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.2, 1, 5); mp.inputs['Rotation'].default_value = (0, .7, 0); L(tc.outputs['Object'], mp.inputs[0]); n = nodo(t, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.5; n.inputs['Detail'].default_value = 7; n.inputs['Roughness'].default_value = .65; L(mp.outputs[0], n.inputs[0]); cr = nodo(t, 'ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position, e[0].color = .35, (.012, .026, .022, 1); e[1].position, e[1].color = .80, (.060, .085, .076, 1); L(n.outputs[0], cr.inputs[0]); L(cr.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .82
    x, y, z = c; caja('pizarra', (x, y - .012, z), (w, .016, h), m, 0); g = .045
    for p, s in (((x, y - .018, z + h / 2 + g / 2), (w + 2 * g, .036, g)), ((x, y - .018, z - h / 2 - g / 2), (w + 2 * g, .036, g)), ((x - w / 2 - g / 2, y - .018, z), (g, .036, h)), ((x + w / 2 + g / 2, y - .018, z), (g, .036, h))): caja('marco_p', p, s, md, .006)
    l = material('ceramica')[0]; q = l.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (.86, .85, .82, 1); q.inputs['Roughness'].default_value = .18; caja('placa_logo', PL[0], PL[1], l, .010)
PL = ((1.36, 1.915, 1.255), (.335, .014, .335)); CAM = dict(t3r=((1.10, .62, 1.98), (.98, 1.95, 2.005), 60, 4), t4r=((1.10, .62, 1.98), (.98, 1.95, 2.005), 60, 4), t5=((1.30, -.55, 1.45), (1.30, 1.95, 1.455), 50, 2.8), t6=((1.27, -.02, 1.66), (1.285, .985, 1.045), 41, 3.2), t7=((1.36, -.46, 1.50), (1.36, 1.95, 1.50), 50, 2.8)); FOCO = dict(t6=(1.27, .84, 1.0), t7=(1.36, 1.93, 1.5), t5=(1.45, 1.90, 1.3))
def main():
    modo, f0, f1, pa, sal = RES[0], *map(int, RES[1:4]), RES[4]; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; cocina(f'{P3}/ph', horno=False); pon = None
    if TOMA in ('t3r', 't4r'): reloj(P3, 6, 12 if TOMA == 't3r' else 25)
    if TOMA in ('t5', 't6'): detalles_pared(); pon = mandil()
    if TOMA == 't6': recibos((1.27, .86, .98))
    if TOMA == 't7':
        pizarron((1.36, 1.95, 1.545)); Ib = metal('inox_m', eje=0); caja('mostrador', (1.5, 1.68, .80), (1.9, .52, .05), Ib)
        for n, p, h, g in (('brass_pot_01', (1.77, 1.66, .825), .19, 30), ('wooden_bowl_01', (1.00, 1.62, .825), .09, 0), ('yellow_onion', (1.24, 1.58, .825), .07, 20), ('food_lime_01', (1.33, 1.55, .825), .05, 0)): trae(f'{P3}/ph', n, p, h, g)
        g = np.random.default_rng(2)
        for x, y, z in ((.97, 1.60, .875), (1.04, 1.64, .880), (1.00, 1.57, .885)): b = bolillo('bolillo', g); b.location = (x, y, z); b.rotation_euler = (0, 0, g.uniform(0, 3))
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; dia = TOMA in ('t6', 't7'); b.inputs[0].default_value = (.62, .70, .80, 1) if dia else (.35, .42, .55, 1); b.inputs[1].default_value = .42 if dia else .22; f = Vector((1.3, 1.5, 1.4))
    if TOMA in ('t3r', 't4r'): area((-1.6, -.2, 2.1), (1, 1.95, 1.8), .6, 85, (1, .62, .36)); area((1.9, -.6, 2.6), (1, 1.95, 1.8), .7, 34, (1, .84, .66))
    if TOMA == 't5': area((-1.9, .15, 2.0), f, .5, 120, (1, .55, .28)); area((2.1, -.4, 2.6), f, .6, 30, (1, .84, .66))
    if TOMA == 't6': area((-1.2, .1, 2.3), (1.3, 1.0, 1.0), .9, 62, (1, .93, .82)); area((2.3, .2, 2.4), f, .8, 22, (.80, .90, 1))
    if TOMA == 't7': area((-.6, -.2, 2.5), (1.36, 1.95, 1.4), .8, 80, (1, .86, .68)); area((2.6, .4, 2.2), (1.36, 1.95, 1.4), .8, 20, (1, .76, .52))
    camara(*CAM[TOMA], FOCO.get(TOMA)); E = os.environ; motor(int(E.get('SPP', 16)), 1080, 1920, int(E.get('ESC', 35)), ruido=.03 if modo != 'caja' else .1); cy = S.cycles; cy.max_bounces = 5; S.render.image_settings.color_mode = 'RGB'
    if 'CORTE' in E: b_ = [float(x) for x in E['CORTE'].split(',')]; R_ = S.render; R_.use_border = True; R_.use_crop_to_border = True; R_.border_min_x, R_.border_max_x, R_.border_min_y, R_.border_max_y = b_
    for i in range(f0, f1 + 1, pa):
        p = f'{sal}_{i:04d}.png'
        if os.path.exists(p) and modo == 'mandil': continue
        t0 = time.time(); pon and pon(i - 1 + (N5 if TOMA == 't6' else 0)); S.render.filepath = p; bpy.ops.render.render(write_still=True); print('CUADRO', TOMA, i, round(time.time() - t0, 1), flush=True)
if __name__ == '__main__': tela() if TOMA == 'tela' else main()
