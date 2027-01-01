"""Las demas tomas de 'El minutito' en caja gris. python tomas.py <p3d> <salida>   (toma 2 vive en personas3d/toma2.py)"""
import sys, pathlib; P3, SAL = sys.argv[1:3]; SOLO = sys.argv[3:]; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'personas3d')); sys.argv = [sys.argv[0], P3, 'a', 'caja']
import toma2 as T; from cocina import *; import captura as K
T.CAJA = True; X0, Y0 = .98, 1.95
def reloj(h, m, pos=(X0, Y0, 1.86)):
    N = trae(f'{P3}/ph', 'wall_clock', pos, ancho=.34); bpy.context.view_layer.update(); ce = next(o for o in N if o.name.startswith('wall_clock') and 'hand' not in o.name); W = np.array(ce.matrix_world); c = W[:3, 3]
    for o in N:
        g = {'minute': m * 6 - 57.5, 'hours': (h % 12 + m / 60) * 30 + 54.5, 'second': 130}; k = next((k for k in g if k in o.name), None)
        if k: o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(np.radians(g[k]), 4, 'Y') @ Matrix.Translation(-Vector(c)) @ o.matrix_world
def colgado(pos):
    """mandil colgado de un gancho: pliegues que salen del cuello"""
    u = np.linspace(-1, 1, 61); v = np.linspace(0, 1, 70); V = [(pos[0] + a * (.05 + .17 * min(b * 1.8, 1) ** .7 - .03 * b), pos[1] - .035 - .028 * abs(np.sin(a * 7 + .6)) * min(b * 3, 1) - .01 * np.cos(a * 13 + b * 2), pos[2] - .10 - .80 * b - .05 * abs(a) * (1 - b)) for b in v for a in u]; F = [(i * 61 + j, i * 61 + j + 1, (i + 1) * 61 + j + 1, (i + 1) * 61 + j) for i in range(69) for j in range(60)]; m = pbr('mezclilla', f'{P3}/ph/denim_fabric_04', 3.2, (.42, .47, .55)); o = malla('mandil_c', V, F, m, [(a * .3, b * .8) for b in v for a in u])
    L = [(pos[0] + s * (.05 - .047 * t), pos[1] - .04, pos[2] - .12 + .12 * t) for s in (-1, 1) for t in np.linspace(0, 1, 9)]; 
    for s in (0, 9): malla('cinta_c', [(x + d, y, z) for x, y, z in L[s:s + 9] for d in (-.011, .011)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)], m)
    caja('gancho', (pos[0], pos[1] - .03, pos[2]), (.018, .07, .018), metal()); return o
def persona(i, yaw=0, pos=(0, 0, 0), cab=None, brazos=None):
    Q = cocinera(f'{P3}/rb', f'{P3}/tx', f'{P3}/ph', pelo=False); A = Q['A']; c = K.Cuerpo(A); clip, H = c.clip('79_14', 0, 184, k=9); D, P, _ = T.cuadro(c, clip, H, i)
    if cab: R = T.Rz(cab); D['Head'] = R @ D['Head']; D['Neck'] = T.Rz(cab * .4) @ D['Neck']; P = c.fk(D, P['Pelvis'] - c.X['Pelvis'])
    if brazos:
        for l, s in (('L', 1), ('R', -1)): D[f'{l} Hand'] = c.mano(l, np.array([-s * .35, -.9, -.1]), np.array([-s * .8, .3, -.4])); c.ik(D, P, f'{l} UpperArm', f'{l} Forearm', f'{l} Hand', np.array([s * .17, *brazos]), np.array([s * .8, .5, -.5])); c.dedos(D, l, .45)
        P = c.fk(D, P['Pelvis'] - c.X['Pelvis'])
    c.claves([(D, P)], 1); G = Matrix.Translation(pos) @ Matrix.Rotation(np.radians(yaw), 4, 'Z')
    for o in [o for o in bpy.data.objects if o.parent is None and o.name.startswith(('Bip01', 'mandil', 'cuello', 'cintura', 'paliacate'))]: o.matrix_world = G @ o.matrix_world
    return Q
def papeles(c):
    m = material('papel')[0]; r = np.random.default_rng(1); caja('mostrador', (c[0], c[1], c[2] - .03), (1.0, .5, .05), metal('inox_h', eje=0))
    for i in range(5): a = r.normal(0, .25); x, y = c[0] + r.normal(0, .07), c[1] + r.normal(0, .04); e = np.array([[-.108, -.14], [.108, -.14], [.108, .14], [-.108, .14]]) @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]); malla('hoja', [(x + p[0], y + p[1], c[2] + .002 + .0015 * i) for p in e], [(0, 1, 2, 3)], m, liso=False)
V = dict(
    t1=lambda: (reloj(6, 0), persona(4, -150, (.50, .95, 0)), ((.95, -.95, 1.52), (.72, 1.9, 1.56), 50)),
    t3r=lambda: (reloj(6, 12), None, ((1.15, .75, 1.80), (X0, Y0, 1.84), 75)), t3c=lambda: (None, persona(30, 0, (0, 0, 0), 14), ((.10, -1.35, 1.58), (.02, 0, 1.50), 80)),
    t4r=lambda: (reloj(6, 25), None, ((1.15, .75, 1.80), (X0, Y0, 1.84), 75)), t4c=lambda: (None, persona(40, 90, (-1.25, .35, 0), 25, (-.42, 1.10)), ((.55, .95, 1.62), (-1.2, .35, 1.28), 50)),
    t5=lambda: (None, colgado((1.45, 1.99, 1.72)), ((1.25, -.35, 1.45), (1.28, 1.95, 1.48), 50)), t6=lambda: (colgado((1.45, 1.99, 1.72)), papeles((1.20, .75, .98)), ((1.25, -.30, 1.62), (1.28, 1.2, 1.18), 45)))
for k, fn in V.items():
    if SOLO and k not in SOLO: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); r = fn(); S = bpy.context.scene; cocina(f'{P3}/ph', horno=False); T.luces(S); camara(*r[-1]); motor(14, 1080, 1920, 35, ruido=.08); S.cycles.max_bounces = 4; Q = next((x for x in r if isinstance(x, dict)), None)
    if Q is None:
        g = material('gris')[0]; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.36, .36, .37, 1); cl = material('claro')[0]; cl.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.55, .55, .56, 1)
        for o in bpy.data.objects:
            if o.type == 'MESH' and not any(s.material and ('cielo' in s.material.name or 'clock' in s.material.name) for s in o.material_slots):
                for s in o.material_slots: s.material = cl if o.name.startswith(('mandil', 'cinta', 'hoja')) else g
    else:
        re = {o.name: [s.material for s in o.material_slots] for o in bpy.data.objects if o.type == 'MESH' and 'clock' in o.name}; T.gris(Q, [])
        for n, ms in re.items(): [setattr(s, 'material', m) for s, m in zip(bpy.data.objects[n].material_slots, ms)]
    S.render.filepath = f'{SAL}/caja_{k}.png'; S.frame_set(1); bpy.ops.render.render(write_still=True); print('TOMA', k, flush=True)
